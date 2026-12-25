"""Aggregate direct 0.1-degree predictions and cross-check the released rasters.

python maps/tenfold/aggregate.py --output rasters/rebuilt
python maps/tenfold/aggregate.py --verify
"""
import argparse
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from pyproj import Geod
import rasterio
from rasterio.transform import from_origin

HERE = Path(__file__).resolve().parent
NODATA = -9999.0
STEMS = ("Random10_predictions", "Random10_mean", "Random10_SD", "Random10_CV_percent")
FINE = ["Ensemble_direct_0p1.tif"] + [s + "_0p1.tif" for s in STEMS]
COARSE = ["Ensemble_from_0p1_0p5.tif"] + [s + "_0p5.tif" for s in STEMS]


def row_areas():
    """Square metres per 0.1 degree cell bounded by parallels and meridians."""
    ell = Geod(ellps="WGS84")
    e = np.sqrt(ell.es)
    s = np.sin(np.deg2rad(90.0 - 0.1 * np.arange(1801)))
    primitive = ell.a**2 * (1 - ell.es) * (
        s / (2 * (1 - ell.es * s**2)) + np.arctanh(e * s) / (2 * e)
    )
    return (-np.diff(primitive) * np.deg2rad(0.1))[:, None]


def block_sum(values):
    return values.reshape(360, 5, 720, 5).sum(axis=(1, 3), dtype=np.float64)


def read_inputs():
    """Require a single valid mask, aligned source grids and ordered folds."""
    mask = None
    for name, count in zip(FINE[:2], (1, 10)):
        with rasterio.open(HERE / "0p1" / name) as ds:
            if (ds.shape != (1800, 3600) or ds.count != count or ds.nodata != NODATA
                    or ds.crs.to_epsg() != 4326
                    or ds.transform != from_origin(-180, 90, 0.1, 0.1)):
                raise ValueError(f"Unexpected grid or band count in {name}")
            for i in ds.indexes:
                if count == 10 and ds.tags(i).get("fold") != str(i):
                    raise ValueError(f"Unexpected fold in band {i}")
                x = ds.read(i)
                if mask is None:
                    mask = x != NODATA
                if (not np.isfinite(x).all() or not np.array_equal(mask, x != NODATA)
                        or not np.array_equal(mask, ds.read_masks(i) != 0)):
                    raise ValueError(f"Invalid value or inconsistent mask in {name} band {i}")
                yield x, mask


def aggregate():
    """Each centre represents its complete 0.1 degree footprint if supported."""
    areas = row_areas()
    predictions = []
    for x, valid in read_inputs():
        if not predictions:
            weights = areas * valid
            support = block_sum(weights)
            full = areas.reshape(360, 5).sum(axis=1)[:, None] * 5
            fraction = support / full
            fraction[block_sum(valid) == 25] = 1.0
            ok = support > 0
        numerator = block_sum(x * weights)
        predictions.append(numerator[ok] / support[ok])

    main, folds = predictions[0], np.stack(predictions[1:])
    mean = folds.mean(axis=0)
    sd = folds.std(axis=0, ddof=1)
    if np.any(mean <= 0):
        raise ValueError("Check zero or negative ten-fold means before computing CV")

    def layer(data):
        result = np.full(ok.shape, NODATA)
        result[ok] = data
        return result

    return ([layer(main), fraction, support], [layer(v) for v in folds],
            [layer(mean)], [layer(sd)], [layer(100 * sd / mean)])


def write(folder):
    folder.mkdir(exist_ok=True, parents=True)
    if any((folder / f).exists() for f in COARSE):
        raise FileExistsError("Use a new output directory")
    for j, bands in enumerate(aggregate()):
        with rasterio.open(HERE / "0p1" / FINE[j]) as src, rasterio.open(
                folder / COARSE[j], "w", driver="GTiff", width=720, height=360,
                count=len(bands), crs="EPSG:4326", transform=from_origin(-180, 90, 0.5, 0.5),
                nodata=NODATA, dtype="float64", tiled=True, blockxsize=256,
                blockysize=256, compress="deflate", predictor=3, interleave="band") as dst:
            tags = src.tags()
            tags.update(collection="tenfold_0p5_from_direct_0p1",
                        support="WGS84 valid-area mean of 5 x 5 direct 0.1 degree predictions",
                        aggregation="Aggregate each fit separately before ten-fold statistics",
                        source="Ensemble_direct_0p1.tif" if j == 0 else FINE[1])
            dst.update_tags(**tags)
            for i, raster in enumerate(bands, 1):
                dst.write(raster, i)
                if j == 0 and i > 1:
                    desc, unit = (("supported_fraction", "1"), ("supported_area", "m2"))[i - 2]
                else:
                    desc, unit = src.descriptions[i - 1], src.units[i - 1]
                    if src.tags(i):
                        dst.update_tags(i, **src.tags(i))
                dst.set_band_description(i, desc)
                dst.set_band_unit(i, unit)


def verify():
    hashes = (HERE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    expected = {"0p1/" + n for n in FINE} | {"0p5/" + n for n in COARSE}
    if {line.split()[1] for line in hashes} != expected:
        raise ValueError("Unexpected checksum manifest")
    for line in hashes:
        digest, name = line.split()
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")

    with TemporaryDirectory() as tmp:
        write(Path(tmp))
        for name in COARSE:
            with rasterio.open(HERE / "0p5" / name) as src, rasterio.open(Path(tmp) / name) as ref:
                if (src.crs, src.transform, src.nodata, src.descriptions, src.units) != (
                        ref.crs, ref.transform, ref.nodata, ref.descriptions, ref.units):
                    raise ValueError(f"Metadata mismatch for {name}")
                for i in ref.indexes:
                    np.testing.assert_array_equal(src.read_masks(i), ref.read_masks(i))
                    np.testing.assert_allclose(src.read(i), ref.read(i), rtol=1e-10, atol=1e-9)
    print("Verified 10 file hashes and rebuilt all 16 coarse bands.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify()
    else:
        write(args.output)
