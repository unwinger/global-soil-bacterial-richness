# Global topsoil bacterial richness and Shannon diversity at 10,000 reads

**Bingyue Yu** · [v1.0.0 DOI 10.5281/zenodo.25602438](https://doi.org/10.5281/zenodo.25602438) · [Methods](model/) · [Covariates and references](model/#mapping-covariates) · [Baselines](baselines/) · [Validation](validation/) · [Sample metadata](metadata/) · [Source credits](metadata/SOURCES.md)

The richness maps estimate how many distinct bacterial 16S V4 amplicon sequence variants (ASVs) would be detected in 10,000 bacterial reads from a local topsoil sample. The study covers 12,499 samples from 160 projects. Averaging within project and 0.1° cell gives 3,634 equally weighted observations in 3,562 geographic cells.

![Global predictions of expected bacterial ASV richness at 0.01 degrees](docs/richness.png)

## Shannon diversity

The primary map predicts Shannon diversity at 0.1° cell centres in natural-log units (nats). The ensemble achieved a spatial five-fold R² of **0.1961**, RMSE of **0.5726** and MAE of **0.4036**. The fine grid and the area mean provide two additional ways to use these predictions.

[0.1° direct TIFF](maps/shannon/Shannon_direct_0p1.tif?raw=true) · [0.01° fine grid and restoration](maps/shannon/#restore-the-fine-grid) · [0.1° area mean TIFF](maps/shannon/Shannon_area_mean_0p1.tif?raw=true) · [Area coverage TIFF](maps/shannon/Shannon_area_support_0p1.tif?raw=true) · [Maps and validation](maps/shannon/) · [Shannon methods](model/#shannon-diversity)

The Shannon, ten-fold and direct applicability products postdate the v1.0.0 richness archive. Cite the Git commit used for these additions.

## Environmental applicability at 0.1° cell centres

[Download AOA](applicability/direct_0p1/AOA_direct_0p1.tif?raw=true) · [Download DI](applicability/direct_0p1/DI_direct_0p1.tif?raw=true) · [Map, thresholds and counts](applicability/direct_0p1/)

The full-data richness and Shannon maps share this environmental diagnostic. Under the primary spatial calibration, **1,214,465 of 1,329,357** supported centres lie inside the domain (91.357% of centres and 93.024% of their total area). In the AOA raster, select band 1 equal to 1 for the primary domain. Band 2 gives the kNNDM sensitivity result. Use the separate v1.0.0 coverage layers for area averages derived from the fine grid.

## Direct 0.1° richness predictions and ten-fold stability

[Band guide and reproducible 0.5° aggregation](maps/tenfold/) · [Summary statistics](maps/tenfold/summary.csv) · [SHA-256 checksums](maps/tenfold/SHA256SUMS.txt)

| Product | Direct 0.1° | Aggregated 0.5° |
|:---|---:|---:|
| Full-data ensemble | [TIFF](maps/tenfold/0p1/Ensemble_direct_0p1.tif?raw=true) | [TIFF](maps/tenfold/0p5/Ensemble_from_0p1_0p5.tif?raw=true) |
| Ten refits, bands 1–10 | [TIFF](maps/tenfold/0p1/Random10_predictions_0p1.tif?raw=true) | [TIFF](maps/tenfold/0p5/Random10_predictions_0p5.tif?raw=true) |
| Mean of ten predictions | [TIFF](maps/tenfold/0p1/Random10_mean_0p1.tif?raw=true) | [TIFF](maps/tenfold/0p5/Random10_mean_0p5.tif?raw=true) |
| Sample SD (ASVs) | [TIFF](maps/tenfold/0p1/Random10_SD_0p1.tif?raw=true) | [TIFF](maps/tenfold/0p5/Random10_SD_0p5.tif?raw=true) |
| Coefficient of variation (%) | [TIFF](maps/tenfold/0p1/Random10_CV_percent_0p1.tif?raw=true) | [TIFF](maps/tenfold/0p5/Random10_CV_percent_0p5.tif?raw=true) |

These additional maps use direct predictions at 0.1° cell centres. The 0.5° maps average each fit separately over supported area before computing the ten-fold statistics. Use band 1 of the full-data ensemble for richness. SD and CV describe sensitivity to overlapping training subsets.

## Download the v1.0.0 maps

| Product | 0.01° | 0.1° | 0.5° |
|:---|---:|---:|---:|
| Ensemble | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_richness_0p01.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_richness_0p1.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_richness_0p5.tif) |
| Random forest | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/RF17_richness_0p01.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/RF17_richness_0p1.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/RF17_richness_0p5.tif) |
| Inverse distance weighting | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/IDW_richness_0p01.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/IDW_richness_0p1.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/IDW_richness_0p5.tif) |
| Local ordinary kriging | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/LocalOK_richness_0p01.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/LocalOK_richness_0p1.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/LocalOK_richness_0p5.tif) |
| Ensemble applicability | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_AOA_0p01.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_AOA_0p1.tif) | [TIFF](https://github.com/unwinger/global-soil-bacterial-richness/releases/download/v1.0.0/Ensemble_AOA_0p5.tif) |

[Release files](https://github.com/unwinger/global-soil-bacterial-richness/releases/tag/v1.0.0) · [SHA-256 checksums](SHA256SUMS.txt) · [Grid and band guide](maps/) · [Archive restoration](scripts/restore.py)

All maps use WGS 84 (EPSG:4326). Read richness from band 1 and mask −9999. The two coarser grids are valid-area-weighted means derived directly from the 0.01° predictions. Use the numerical TIFFs for analysis. The previews use the Equal Earth projection and Natural Earth coastlines.

## How well do the richness maps predict held-out observations?

| Model | Spatial 5-fold R² | kNNDM 5-fold R² | Random 10-fold R² | Mean R² across 100 random holdouts |
|:---|---:|---:|---:|---:|
| **Ensemble** | **0.2167** | **0.2291** | 0.4247 | 0.4297 |
| Geographically weighted RF | 0.1894 | 0.1774 | 0.4161 | 0.4198 |
| TabPFN | 0.1819 | 0.2149 | 0.4409 | 0.4464 |
| Spatial GAM | 0.1261 | 0.1794 | 0.3059 | 0.3132 |
| Random forest (RF17) | 0.1237 | 0.1674 | 0.3344 | 0.3404 |
| Inverse distance weighting | 0.0733 | 0.1585 | 0.3935 | 0.4023 |
| Local ordinary kriging | 0.0804 | 0.1520 | 0.4085 | 0.4141 |

The ensemble had the highest pooled R² of these seven models under both geographic designs. Under 20° spatial blocking, the root mean squared error was 495.57 ASVs. Historical model comparisons used these folds, and some projects span folds. Random splits allow neighbouring sites on opposite sides of a split.

See [all R² values](validation/R2.csv) for the components, kNNDM ten-fold baselines, training fits and out-of-bag diagnostics. [Full metrics](validation/scores.csv) include RMSE, MAE, bias and variability across splits. Recompute the table from the published fold statistics with `python validation/recompute.py`.

## Environmental applicability of the v1.0.0 maps

The [ensemble input domain](applicability/) covers 93.01% of supported area under spatial five-fold calibration and 91.90% under kNNDM. The map uses the 75 nonconstant columns among the 83 distinct environmental inputs. Both layers share the prediction mask.

![Environmental similarity under spatial and kNNDM calibration](docs/applicability.png)

Both calibrations cover 91.90% of mapped area. Spatial calibration alone adds 1.12 percentage points. Neither covers 6.99%. Grey land lacks predictions. The percentages use unrounded ellipsoidal areas and may differ from 100% in total after rounding.

## How the richness maps were built

We combined geographically weighted random forest (33.97%), TabPFN (46.15%) and a spatial generalized additive model (19.88%). We estimated the weights from out-of-fold predictions. The deployed GAM retains precipitation and omits the precipitation-to-potential-evapotranspiration ratio. Training pooled sequencing protocols. The 0.01° spacing describes the prediction grid. Environmental measurements and site observations have different spatial supports.

The [richness model code](model/) and [baseline code](baselines/) take prepared training and query tables. Run `python scripts/check_samples.py`, `python model/test_ensemble.py` and `python validation/recompute.py` to check response aggregation, model weights and scores. Refitting also requires separately sourced covariates, locations and the TabPFN checkpoint.

## Cite the v1.0.0 release

Yu, Bingyue. *Global topsoil bacterial richness at 10,000 reads*, version 1.0.0. Zenodo. [https://doi.org/10.5281/zenodo.25602438](https://doi.org/10.5281/zenodo.25602438). [All versions](https://doi.org/10.5281/zenodo.25602437) · [Citation metadata](CITATION.cff). Please also credit the [source studies](metadata/project_citations.csv).

See [rights and attribution](NOTICE.md) before reuse. This repository does not grant a general open licence.
