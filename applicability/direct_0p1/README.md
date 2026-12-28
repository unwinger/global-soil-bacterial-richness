# Environmental applicability at 0.1° cell centres

[Download the two-band classification](AOA_direct_0p1.tif?raw=true) · [Download the dissimilarity index](DI_direct_0p1.tif?raw=true) · [Counts and areas](area_and_counts.csv) · [中文说明](README.zh-CN.md)

Use these layers with the full-data **[richness](../../maps/tenfold/0p1/Ensemble_direct_0p1.tif?raw=true)** and **[Shannon](../../maps/shannon/Shannon_direct_0p1.tif?raw=true)** predictions at 0.1° cell centres. Both models use the same training environments, set of mapping covariates and grid locations. The calculation uses neither response values nor ensemble weights.

## Reading the files

Both GeoTIFFs use WGS 84 (EPSG:4326) with 3,600 columns and 1,800 rows. The upper left corner is (−180°, 90°). Both masks match the two predictions exactly, with 1,329,357 supported centres and 5,150,643 NoData cells.

- **AOA** is the area of applicability. Band 1 is the primary classification. Band 2 uses an alternative calibration. In both UInt8 bands, 1 means inside, 0 means outside, and 255 means NoData. To select the primary domain, keep cells where band 1 equals 1.
- **DI** is the unitless environmental dissimilarity index. Larger values indicate greater distance to the nearest training environment. Both classifications use the same Float64 DI band. Mask −9999.

| AOA band | Five-fold calibration | Inside when DI ≤ | Centres inside | Share of centres | Share of area |
|---|---|---:|---:|---:|---:|
| 1 | 20° spatial blocks | 0.528882826301371 | 1,214,465 | 91.357% | 93.024% |
| 2 | k-nearest-neighbour distance matching (kNNDM) | 0.5026548660173793 | 1,198,743 | 90.175% | 91.901% |

Area percentages assign the centre's class to the entire cell and use WGS 84 ellipsoidal areas. The denominator is 122,584,054.17 km², including the full footprint of coastal cells with supported centres. For fractions of supported fine-grid area inside the domain, use the [separate v1.0.0 area layers](../README.md#fine-grid-and-area-averages).

![Environmental applicability at 0.1° centres under both calibrations](AOA_direct_0p1.png)

[Figure caption and credits](caption_EN.txt) · [PDF](AOA_direct_0p1.pdf) · [SVG](AOA_direct_0p1.svg)

## Calculation and checks

We used the [original calibration](../README.md#calibration) and evaluated the [covariates](../../model/#mapping-covariates) directly at each centre. We standardized the 75 nonconstant input columns with [training means and sample standard deviations](../standardization.csv) and gave them equal weight. DI divides the distance to the nearest of the 3,634 training records by their mean pairwise distance (11.148074932024825). Each threshold comes from [cross-fold training distances](../training_DI.csv). Environmental similarity alone cannot quantify local prediction error.

The median DI is 0.2606. The maximum, 1,050.6368 at 76.45° N, 25.35° W, reflects an exceptionally small annual reference evapotranspiration of 0.1 mm. All 12 months carried valid source codes. The original value remains in the raster and both bands classify the centre as outside. See the [source check](max_DI_check.json).

[Verification](verified.json) · [Input checks](input_checks.json) · [SHA-256 checksums](SHA256SUMS.txt). The field `masks_sha256` records hashes of the complete prediction TIFFs used to check the masks. The files in this directory postdate the v1.0.0 archive. Cite the Git commit used.
