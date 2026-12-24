# Global topsoil bacterial richness at 10,000 reads

**Bingyue Yu** · [Model](model/) · [Baselines](baselines/) · [Validation](validation/) · [Sample metadata](metadata/) · [Source credits](metadata/SOURCES.md)

The maps estimate how many distinct bacterial 16S V4 amplicon sequence variants (ASVs) would be detected in 10,000 bacterial reads from a local topsoil sample. The study covers 12,499 samples from 160 projects. Averaging within project and 0.1° cell gives 3,634 equally weighted observations in 3,562 geographic cells.

![Global predictions of expected bacterial ASV richness at 0.01 degrees](docs/richness.png)

## How well do the maps predict held-out observations?

| Model | Spatial 5-fold R² | kNNDM 5-fold R² | Random 10-fold R² | Mean R² across 100 random holdouts |
|:---|---:|---:|---:|---:|
| **Ensemble** | **0.2167** | **0.2291** | 0.4247 | 0.4297 |
| Geographically weighted RF | 0.1894 | 0.1774 | 0.4161 | 0.4198 |
| TabPFN | 0.1819 | 0.2149 | 0.4409 | 0.4464 |
| Spatial GAM | 0.1261 | 0.1794 | 0.3059 | 0.3132 |
| Random forest (RF17) | 0.1237 | 0.1674 | 0.3344 | 0.3404 |
| Inverse distance weighting | 0.0733 | 0.1585 | 0.3935 | 0.4023 |
| Local ordinary kriging | 0.0804 | 0.1520 | 0.4085 | 0.4141 |

The ensemble had the highest pooled R² of these seven models under both geographic designs. Under 20° spatial blocking, the root mean squared error was 495.57 ASVs. The scores apply to study-cell means. Historical model comparisons used these folds, and some projects span folds. Random splits allow neighbouring sites on opposite sides of a split.

See [all R² values](validation/R2.csv) for the components, kNNDM ten-fold baselines, training fits and out-of-bag diagnostics. [Full metrics](validation/scores.csv) include RMSE, MAE, bias and variability across splits. Recompute the table from the published fold statistics with `python validation/recompute.py`.

## Environmental applicability

The [ensemble input domain](applicability/) covers 93.01% of supported area under spatial five-fold calibration and 91.90% under kNNDM. The map uses the 75 nonconstant columns among the 83 distinct environmental inputs. Both layers share the prediction mask.

## How the maps were built

We combined geographically weighted random forest (33.97%), TabPFN (46.15%) and a spatial generalized additive model (19.88%). We estimated the weights from out-of-fold predictions. The deployed GAM retains precipitation and omits the precipitation-to-potential-evapotranspiration ratio. Training pooled sequencing protocols. The 0.01° spacing describes the prediction grid. Environmental measurements and site observations have different spatial supports.

The [model code](model/) and [baseline code](baselines/) take prepared training and query tables. The release includes the data needed to check the response aggregation, model weights and scores. Refitting also requires separately sourced covariates, locations and the TabPFN checkpoint.

See [rights and attribution](NOTICE.md) before reuse. This repository does not grant a general open licence.
