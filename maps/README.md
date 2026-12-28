# Numerical maps

[Shannon diversity maps and validation](shannon/) · [Shared mapping covariates and references](../model/#mapping-covariates)

## Richness in v1.0.0

For direct 0.1° predictions, their 0.5° aggregates and ten-fold stability, see the [additional product directory](tenfold/). It has a separate grid support and [checksum list](tenfold/SHA256SUMS.txt). The instructions below cover the v1.0.0 maps.

The [v1.0.0 release](https://github.com/unwinger/global-soil-bacterial-richness/releases/tag/v1.0.0) provides complete GeoTIFFs. This directory also contains all v1.0.0 numerical richness data for offline use. The two coarser scales are ordinary TIFFs. The four fine grids are split into ordered binary parts to fit GitHub's file size limit. All parts of one file must be present. The [manifest](manifest.json) gives the order, byte counts and SHA-256 digests.

## Restore from an archive

Extract a complete repository snapshot and run these commands from its root with Python 3.9 or later. No additional libraries or network access are required.

```sh
python scripts/restore.py --verify-only
python scripts/restore.py --model Ensemble --output rasters
python scripts/restore.py --output rasters
```

The second command restores the ensemble. The third restores all four methods, verifying existing files. The [three applicability rasters](../applicability/) are already complete. The [release checksums](../SHA256SUMS.txt) use the filenames of the downloadable files.

## Read the grids

All rasters use longitude and latitude in degrees (EPSG:4326). The upper left corner is (−180°, 90°). Values represent expected bacterial ASV richness under sampling without replacement at 10,000 bacterial reads. Each prediction describes a local community. A coarse cell averages local richness over supported area. It does not estimate the number of unique ASVs pooled across that region.

| Spacing | Width × height | Valid cells | NoData cells | Storage |
|---|---:|---:|---:|---|
| 0.01° | 36,000 × 18,000 | 133,050,234 | 514,949,766 | 1 band, float32 |
| 0.1° | 3,600 × 1,800 | 1,431,457 | 5,048,543 | 3 bands, float64 |
| 0.5° | 720 × 360 | 63,092 | 196,108 | 3 bands, float64 |

- **Band 1** contains expected ASV richness. Use −9999 for NoData. Zero is a valid number. The fine files preserve the original float32 predictions exactly. At this scale coverage is binary, and a valid pixel represents its full ellipsoidal area.
- **Band 2**, present at both coarser scales, contains supported area divided by full cell area. **Band 3** contains supported area in m². Both are zero when the first band is NoData.
- **Support** is identical for all four methods. The common mask requires the complete environmental inputs even for interpolation. Of 138,713,018 positions supported by the initial predictors, 5,662,784 lacked one or more additional inputs or a complete terrain neighbourhood. The remaining 133,050,234 positions cover 122,610,638 km². The mask and environmental applicability answer different questions.

Each coarser estimate equals the sum of prediction times supported area divided by total supported area in its 10 × 10 or 50 × 50 fine-cell block. Both use the native 0.01° grid directly. The WGS 84 ellipsoidal integration is implemented in [row_areas](../applicability/aggregate.py). We verified the distributed prediction values, masks, affine transforms and all published area bands against the original numerical rasters. The [applicability maps](../applicability/) preserve both sides of each domain boundary.

## Example

```python
import rasterio

with rasterio.open("rasters/Ensemble_richness_0p5.tif") as src:
    richness = src.read(1, masked=True)
    valid_area = src.read(3)
    print(richness.count(), valid_area.sum() / 1e6)
```

The expected result is 63,092 cells and approximately 122,610,638 km². See the [usage notice](../NOTICE.md) and [input credits](../metadata/SOURCES.md).
