# Environmental area of applicability

Use the [0.1° cell-centre classification and dissimilarity index](direct_0p1/) with the direct richness and Shannon maps. Both bands classify individual centres.

## Fine grid and area averages

The table below covers the original v1.0.0 layers. The two coarser grids report the fraction of supported fine-grid area inside the domain.

Use band 1 for the primary 20° spatial five-fold calibration. Band 2 shows the sensitivity to five-fold k-nearest-neighbour distance matching (kNNDM). Each band uses the same environmental distances and a different threshold.

| WGS 84 grid | Valid cells | NoData cells | Values |
|---|---:|---:|---|
| [0.01°](AOA_0p01.tif) | 133,050,234 | 514,949,766 | 1 inside, 0 outside, 255 NoData |
| [0.1°](AOA_0p1.tif) | 1,431,457 | 5,048,543 | Fraction of supported area inside, −9999 NoData |
| [0.5°](AOA_0p5.tif) | 63,092 | 196,108 | Fraction of supported area inside, −9999 NoData |

Of 122,610,638 km² with a prediction, **93.014%** fall inside the primary domain and **91.897%** inside the sensitivity domain. Both classify 112,675,134 km² as inside and 8,565,049 km² as outside. The primary domain alone includes an additional 1,370,455 km². [Area totals and overlap](area_by_scale.csv) use the WGS 84 ellipsoid. Each coarse grid aggregates the original fine grid directly.

## Calibration

The environmental space is the union of the [deployed predictors](../model/features.json) across GRF, TabPFN and the revised spatial GAM. The 83 columns include each distinct model input once. Of these, 75 have nonzero sample variance. We weight these standardized columns equally. [Means and standard deviations](standardization.csv) come from the 3,634 study-cells, with the same field corrections for training and raster inputs for mapping as in the fitted models. Eight constant columns contribute zero distance.

Following the [CAST area-of-applicability framework](https://hannameyer.github.io/CAST/reference/aoa.html), divide each row's Euclidean distance to its nearest neighbour outside its fold by the mean pairwise distance across training rows (11.148075). The upper threshold is the smaller of the maximum cross-fold dissimilarity index (DI) and the upper quartile plus 1.5 times the interquartile range. For a grid point use the nearest of all training rows and include the point when its DI is at or below the threshold.

| Calibration | DI threshold | Training rows above threshold | Fine cells inside |
|---|---:|---:|---:|
| Spatial five-fold | 0.528883 | 189 | 121,526,816 |
| kNNDM five-fold | 0.502655 | 179 | 119,960,219 |

The two calibration distributions differ because they exclude different neighbours. See [training DI](training_DI.csv) and [full precision thresholds](calibration.json). The diagnostic measures environmental similarity. It omits geographic distance, spatial effects and model importance weights. Correlated predictors and multiple columns encoding land cover can contribute repeatedly. Environmental similarity alone does not establish accuracy at a particular location. The sensitivity comparison changes the folds only.

## Implementation and checks

[distance.py](distance.py) calibrates from a finite training matrix in the order of standardization.csv and a list of the two fold vectors. Pass the returned mean, scale, standardized reference and the two thresholds multiplied by mean pairwise distance to `Applicability`. For each 500 × 500 tile, `classify` accepts its finite predictor rows and their zero-based row-major indices. The grid uses the original land-cover encoding. The algorithm groups equal classes, applies distance bounds and computes exact distances for unresolved cases. Direct searches across all columns checked 34,938 grid points.

[aggregate.py](aggregate.py) consumes the resulting 2,592 two-band tile arrays, checks coverage against band 1 of the fine richness raster, writes the three scales and reads them back. The two coarse grids were independently checked for agreement with fine-cell areas. Zero denotes a valid outside-domain point or fraction. The files retain predictions on both sides of the boundary.
