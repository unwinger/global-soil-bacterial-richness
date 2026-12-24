"""Assemble two area-of-applicability (AOA) calibrations on the richness grid.

Run: python aggregate.py TILES OUTPUT RICHNESS_0P01_TIF

Each of 2,592 row-major files (0000.npz through 2591.npz) contains 'a',
a uint8 array (2, 500, 500) in spatial5, knndm5 order. Both bands share
the valid cells of richness band 1. Codes are 0 outside, 1 inside and 255
unavailable. The 0.1 and 0.5 degree rasters give fractions of valid area,
each derived directly from the 0.01 degree cells. Their NoData is -9999.

The CSV compares the two calibrations in km² and percentage points (pp).
Overlap and disagreement always refer to native cells, with no coarse
thresholding. AOA measures environmental similarity, not prediction error.
"""

import argparse
import csv
import hashlib
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from pyproj import Geod
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import Window

HEIGHT, WIDTH = 18000, 36000
TILE = 500
STEP = 0.01
SCALES = {1: "0p01", 10: "0p1", 50: "0p5"}
BANDS = ("spatial5", "knndm5")
FILL = -9999.0
CSV_NAME = "area_by_scale.csv"


def row_areas():
    """Area (m²) of one WGS84 longitude-latitude cell in each native row."""
    ell = Geod(ellps="WGS84")
    e = np.sqrt(ell.es)
    s = np.sin(np.deg2rad(90.0 - np.arange(HEIGHT + 1) * STEP))
    primitive = ell.a**2 * (1 - ell.es) * (
        s / (2 * (1 - ell.es * s**2)) + np.arctanh(e * s) / (2 * e)
    )
    return (-np.diff(primitive) * np.deg2rad(STEP))[:, None]


def window(i, factor):
    row, col = divmod(i, WIDTH // TILE)
    n = TILE // factor
    return Window(col * n, row * n, n, n)


def filename(k):
    return f"AOA_{SCALES[k]}.tif"


def transform(k):
    return from_origin(-180, 90, STEP * k, STEP * k)


def check_grid(ds, k, bands, nodata):
    if (ds.shape != (HEIGHT // k, WIDTH // k) or ds.count != bands
            or ds.crs is None or ds.crs.to_epsg() != 4326
            or ds.transform != transform(k) or ds.nodata != nodata):
        raise ValueError(f"Unexpected grid, band count or NoData for {Path(ds.name).name}")


def open_output(folder, k):
    ds = rasterio.open(
        folder / filename(k), "w", driver="GTiff", count=2,
        dtype="uint8" if k == 1 else "float64", nodata=255 if k == 1 else FILL,
        width=WIDTH // k, height=HEIGHT // k, crs="EPSG:4326",
        transform=transform(k), tiled=True, blockxsize=256, blockysize=256,
        compress="deflate", predictor=2 if k == 1 else 3,
    )
    ds.update_tags(
        AREA_OR_POINT="Area", model="Global soil bacterial richness ensemble",
        aggregation="Native indicator" if k == 1 else
        "Inside area / valid area from 0.01 degree cells on the WGS84 ellipsoid",
    )
    for band, label in enumerate(BANDS, 1):
        ds.set_band_description(band, label)
        ds.set_band_unit(band, "1")
        ds.update_tags(band, calibration=label, meaning=(
            "1 inside, 0 outside" if k == 1 else "Fraction of valid area inside"
        ))
    return ds


def read_tile(path, i, ref):
    with np.load(path, allow_pickle=False) as pack:
        a = pack["a"]
        if "i" in pack and pack["i"].item() != i:
            raise ValueError(f"Wrong tile index in {path.name}")
    if a.dtype != np.uint8 or a.shape != (2, TILE, TILE):
        raise ValueError(f"Wrong dtype or shape in {path.name}")
    if np.any((a > 1) & (a != 255)):
        raise ValueError(f"Invalid AOA code in {path.name}")
    win = window(i, 1)
    richness = ref.read(1, window=win)
    valid = richness != ref.nodata
    if not np.isfinite(richness).all() or not np.array_equal(
            valid, ref.read_masks(1, window=win) != 0):
        raise ValueError(f"Unexpected richness values or mask at tile {i}")
    if np.any((a != 255) != valid):
        raise ValueError(f"AOA support differs from richness at tile {i}")
    return a


def cell_sum(array, k):
    """Use the same contiguous k-by-k reduction as the richness product."""
    n = TILE // k
    blocks = array.reshape(n, k, n, k).transpose(0, 2, 1, 3)
    return np.ascontiguousarray(blocks).reshape(n, n, k*k).sum(-1, dtype=np.float64)


def fractions(a, area, k):
    result = np.full((2, TILE // k, TILE // k), FILL, dtype=np.float64)
    valid = a[0] != 255
    if valid.any():
        weight = cell_sum(area * valid, k)
        for j in range(2):
            inside = cell_sum(area * (a[j] == 1), k)
            np.divide(inside, weight, out=result[j], where=weight > 0)
    return result


def write_tiles(files, folder, source, area):
    digests = []
    with ExitStack() as stack:
        ref = stack.enter_context(rasterio.open(source))
        if ref.count not in (1, 3):
            raise ValueError("Use the single-band fine map or original three-band product")
        check_grid(ref, 1, ref.count, FILL)
        outputs = {k: stack.enter_context(open_output(folder, k)) for k in SCALES}
        for i, path in enumerate(files):
            a = read_tile(path, i, ref)
            digests.append(hashlib.sha256(a.tobytes()).digest())
            r = window(i, 1).row_off
            for k, dst in outputs.items():
                values = a if k == 1 else fractions(a, area[r:r+TILE], k)
                dst.write(values, window=window(i, k))
            if (i + 1) % 144 == 0:
                print(f"Wrote {i+1}/{len(files)} tiles", flush=True)
    return digests


def verify(folder, digests, area):
    """Reread all windows, then use an independent reduction for coarse cells."""
    counts = dict.fromkeys(SCALES, 0)
    totals = {k: np.zeros(3) for k in SCALES}  # valid, spatial5, knndm5
    joint = np.zeros(4)  # 00, 01, 10, 11 on the shared native support
    with ExitStack() as stack:
        src = {k: stack.enter_context(rasterio.open(folder / filename(k))) for k in SCALES}
        for k, ds in src.items():
            check_grid(ds, k, 2, 255 if k == 1 else FILL)
            dtype = "uint8" if k == 1 else "float64"
            if ds.dtypes != (dtype, dtype) or ds.descriptions != BANDS:
                raise ValueError(f"Incorrect bands in {filename(k)}")
        for i, digest in enumerate(digests):
            w = window(i, 1)
            a = src[1].read(window=w)
            if hashlib.sha256(a.tobytes()).digest() != digest:
                raise ValueError(f"Native AOA readback mismatch at tile {i}")
            ok = a[0] != 255
            counts[1] += int(ok.sum())
            weights = area[w.row_off:w.row_off+TILE]
            if ok.any():
                code = 2 * a[0] + a[1]
                for index in range(4):
                    joint[index] += (weights * (ok & (code == index))).sum()
                totals[1][0] += (weights * ok).sum()
                for j in range(2):
                    totals[1][j+1] += (weights * (a[j] == 1)).sum()
            for k in (10, 50):
                v = src[k].read(window=window(i, k))
                if not ok.any():
                    if np.any(v != FILL):
                        raise ValueError(f"Unexpected data in empty tile {i}, factor {k}")
                    continue
                shape = (TILE // k, k, TILE // k, k)
                valid = (weights * ok).reshape(shape).sum(axis=(1, 3))
                mask = valid > 0
                counts[k] += int(mask.sum())
                totals[k][0] += valid.sum()
                if np.any((v != FILL) != mask) or not np.isfinite(v).all():
                    raise ValueError(f"Invalid coarse coverage at tile {i}, factor {k}")
                for j in range(2):
                    part = v[j][mask]
                    if np.any((part < 0) | (part > 1)):
                        raise ValueError(f"Fraction out of range at tile {i}, factor {k}")
                    inside = (weights * (a[j] == 1)).reshape(shape).sum(axis=(1, 3))
                    np.testing.assert_allclose(part, inside[mask] / valid[mask],
                                               atol=2e-14, rtol=0)
                    totals[k][j+1] += (part * valid[mask]).sum()
            if (i + 1) % 144 == 0:
                print(f"Checked {i+1}/{len(digests)} tiles", flush=True)
    if counts[1] == 0:
        raise ValueError("Empty prediction support")
    derived = [joint.sum(), joint[2] + joint[3], joint[1] + joint[3]]
    np.testing.assert_allclose(derived, totals[1], rtol=1e-12, atol=1)
    rows = []
    for k in SCALES:
        np.testing.assert_allclose(totals[k], totals[1], rtol=1e-12, atol=1)
        valid, spatial, knn = totals[k] / 1e6
        row = dict(resolution_deg=k * STEP, valid_cells=counts[k],
                   NoData_cells=HEIGHT * WIDTH // (k*k) - counts[k], valid_km2=valid)
        for label, inside in zip(BANDS, (spatial, knn)):
            row[f"{label}_inside_km2"] = inside
            row[f"{label}_outside_km2"] = valid - inside
            row[f"{label}_inside_share"] = inside / valid
        row.update(knndm5_minus_spatial5_km2=knn-spatial,
                   knndm5_minus_spatial5_pp=100 * (knn-spatial) / valid,
                   both_inside_km2=joint[3] / 1e6, spatial5_only_km2=joint[2] / 1e6,
                   knndm5_only_km2=joint[1] / 1e6, both_outside_km2=joint[0] / 1e6)
        rows.append(row)
    return rows


def assemble(tiles, output, source):
    files = [tiles / f"{i:04d}.npz" for i in range((HEIGHT // TILE) * (WIDTH // TILE))]
    for f in files:
        if not f.is_file():
            raise FileNotFoundError(f)
    output.mkdir(parents=True, exist_ok=True)
    targets = [filename(k) for k in SCALES] + [CSV_NAME]
    for name in targets:
        if (output / name).exists():
            raise FileExistsError(f"Choose a fresh output directory to protect {name}")
    areas = row_areas()
    with TemporaryDirectory(dir=output) as tmp, rasterio.Env(GDAL_CACHEMAX=256*1024**2):
        stage = Path(tmp)
        digests = write_tiles(files, stage, source, areas)
        rows = verify(stage, digests, areas)
        with (stage / CSV_NAME).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        for name in targets:
            (stage / name).rename(output / name)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tiles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("richness_0p01", type=Path)
    args = parser.parse_args()
    for summary in assemble(args.tiles, args.output, args.richness_0p01):
        print(summary)

