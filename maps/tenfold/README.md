# Direct 0.1° richness and ten-fold prediction stability

Use the **full-data ensemble** for expected local bacterial ASV richness at 10,000 reads. To assess sensitivity to the training data, run each refit through the same downstream analysis, keeping the band number fixed across all cells and resolutions.

| Product | Direct 0.1° | Aggregated 0.5° |
|:---|---:|---:|
| Full-data ensemble | [TIFF](0p1/Ensemble_direct_0p1.tif?raw=true) | [TIFF](0p5/Ensemble_from_0p1_0p5.tif?raw=true) |
| Ten refits, bands 1–10 | [TIFF](0p1/Random10_predictions_0p1.tif?raw=true) | [TIFF](0p5/Random10_predictions_0p5.tif?raw=true) |
| Mean of ten predictions | [TIFF](0p1/Random10_mean_0p1.tif?raw=true) | [TIFF](0p5/Random10_mean_0p5.tif?raw=true) |
| Sample SD (ASVs) | [TIFF](0p1/Random10_SD_0p1.tif?raw=true) | [TIFF](0p5/Random10_SD_0p5.tif?raw=true) |
| Coefficient of variation (%) | [TIFF](0p1/Random10_CV_percent_0p1.tif?raw=true) | [TIFF](0p5/Random10_CV_percent_0p5.tif?raw=true) |

[File checksums](SHA256SUMS.txt) · [Cell statistics](summary.csv) · [Aggregation script](aggregate.py) · [Fold weights](../../validation/weights.csv) · [Model](../../model/) · [Rights and attribution](../../NOTICE.md)

## Choose the grid

Pair the full-data 0.1° map with the [cell-centre applicability and DI layers](../../applicability/direct_0p1/), shared with Shannon diversity. Each flag describes the centre of one 0.1° cell.

Both grids use WGS 84 (EPSG:4326), with the upper left corner at (−180°, 90°). Mask −9999 in prediction and stability bands. Zero is valid. All predictions, means, SDs and CVs share one mask at each resolution.

| Grid | Dimensions | Valid cells | NoData cells | Storage |
|---|---:|---:|---:|---|
| 0.1° | 3,600 × 1,800 | 1,329,357 | 5,150,643 | Float32 |
| 0.5° | 720 × 360 | 62,378 | 196,822 | Float64 |

**Direct 0.1°.** The first centre is at 179.95° W, 89.95° N. We used the original fine-grid extraction procedure to read the 83 model inputs at each 0.1° centre from their source rasters. We retained the source projections, terrain neighbourhood requirements, land-cover encoding and missing-data rules. Points on a geographic pixel boundary take the eastern or southern pixel. Missing inputs leave the centre unsupported.

**Aggregated 0.5°.** Each supported centre represents its 0.1° cell footprint. Within each aligned 5 × 5 block, we multiplied each supported prediction by the cell's WGS 84 ellipsoidal area, summed the products and divided by the supported area. We applied this operation separately to the full fit and each of the ten refits. This gives the area-weighted mean of local richness. It does not estimate the number of distinct ASVs in a pooled regional sample.

The full-data 0.5° TIFF contains **band 1** for richness, **band 2** for the supported fraction of the cell (0–1) and **band 3** for supported area in m². An empty block has −9999 in band 1 and zero in bands 2 and 3. Of the valid blocks, 31,246 contain all 25 centres and 31,132 have partial coverage. Of those with partial coverage, 932 have only one supported centre. The area bands describe the footprints represented by valid centres. They apply to all ten refits.

The [v1.0.0 maps](../README.md) average 0.01° predictions directly. Their masks, coverage bands and environmental applicability layers belong to that grid family. Keep the two map families separate. These additional files postdate the v1.0.0 archive. Cite the Git commit used alongside the original study and [source credits](../../metadata/SOURCES.md).

## Interpret the ten predictions

The full model uses all 3,634 study-by-cell records and the [deployment weights](../../model/deployment.csv). For random ten-fold cross-validation (seed 0), each refit omitted one fold and predicted the entire supported grid. Band *k* holds the model trained without fold *k*, with the corresponding `random10` row in [weights.csv](../../validation/weights.csv). Bands 1–10 match across both grids. The training sets overlap, so the ten maps are statistically dependent.

For each cell we calculated the arithmetic mean, sample SD (divisor 9) and CV (100 × SD / mean) across the ten predictions at that resolution. All means were positive. Computing the spread after spatial averaging preserves the way nearby predictions change together. Averaging the fine-grid SDs or CVs would lose this information.

| Grid | Median full prediction (ASVs) | Median SD (ASVs) | 95th percentile SD | Median CV | 95th percentile CV |
|---|---:|---:|---:|---:|---:|
| 0.1° | 1,073.85 | 33.55 | 81.57 | 3.24% | 7.92% |
| 0.5° | 1,080.98 | 31.68 | 82.31 | 3.07% | 7.78% |

The table weights valid cells equally. SD and CV measure sensitivity to training subsets and blend weights. They cannot establish prediction accuracy or a 95% prediction interval. The [validation scores](../../validation/) refer to held-out study-cell observations. Neither map has a separate grid-centre or area-mean validation.

## Reproduce the 0.5° maps

Run from the repository root with Python, NumPy, rasterio and pyproj. Verification checks the ten SHA-256 digests and rebuilds all 16 coarse bands in a temporary directory. To save a new set, choose an unused output directory.

```sh
python maps/tenfold/aggregate.py --verify
python maps/tenfold/aggregate.py --output rasters/rebuilt
```

The script uses the distributed Float32 full fit and ten predictions as inputs and computes the coarse products in Float64. The direct 0.1° means, SDs and CVs were calculated before Float32 storage. Recomputing them from the stored bands can introduce small rounding differences.
