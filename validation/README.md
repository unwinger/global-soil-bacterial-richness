# Validation at the study-cell scale

[Summary](scores.csv) · [R² matrix](R2.csv) · [Fold and repeat statistics](folds.csv) · [Ensemble weights](weights.csv) · [Interpolation parameters](interpolation.csv)

We averaged expected richness at 10,000 bacterial reads within each study and 0.1° cell. The 12,499 samples give 3,634 equally weighted study-cells from 160 projects in 3,562 geographic cells. Scores describe study-cell prediction. They do not measure error in the 0.01° pixels or in area-weighted means. The training and prediction inputs use different land-cover and elevation values where field corrections apply.

## Validation designs

- **spatial5** groups sites in 20° blocks. **knndm5** and **knndm10** use previously assigned nearest-neighbour distance matching folds, restricted to the same study-cells. The distance target was inherited from the earlier mapping domain. The ten-fold design covers the three baselines only.
- Each geographic split keeps identical locations and geographic cells together. In spatial5 and knndm5, 35 and 38 projects respectively span folds. Earlier model selection used these folds, so the scores describe internal comparisons and do not establish accuracy on independent surveys.
- **random10** shuffles rows with seed 0. **holdout** uses seeds 0–99, each withholding 364 rows. Nearby locations and observations from a single study can occur on both sides. Each holdout score receives equal weight.
- **fit** measures training fit. Interpolation returns the training mean at each observed location. **oob** and **oob_grid** use only trees that omitted each training row, with training and raster covariates respectively. These diagnostics apply only to RF17.

## Models and pairing

The ensemble combines geographically weighted random forest (GRF), TabPFN and the revised spatial GAM with 18 predictor groups, excluding precipitation divided by potential evapotranspiration. The two-model comparison uses GRF and TabPFN. Each outer split estimates mixture weights on its training rows using inner spatial and distance-matched folds. Row 1 under fit gives the deployment weights. The outer five-fold test sets and observed values match across methods. Interpolation tunes parameters within training sets. Its inner partition differs from the ensemble for the first four knndm5 folds.

RF17 uses 17 predictor groups (66 columns). IDW uses inverse distance weighting. LocalOK uses local ordinary kriging. Both interpolate training means at unique locations. The full-data map settings selected by spatial five-fold errors are 64 neighbours and power 2 for IDW and 64 neighbours for LocalOK. Both choices reach the largest neighbourhood tested. Other variogram families and RF hyperparameter or seed sensitivity were not evaluated in this comparison.

## Recompute the scores

Run `python validation/recompute.py` from the repository root with Python 3.9 or later. No additional packages are needed. The script checks fold scores, pooled summaries and the R² matrix against the published sufficient statistics. It does not refit models or require coordinates, individual predictions or model weights.

In `folds.csv`, `split` is a one-based fold number, a holdout seed, or 1 for a single diagnostic. For observed richness y and error e = prediction − y, the sums are Σy, Σy², Σe, Σ|e| and Σe². Predictive R² = 1 − Σe² / (Σy² − (Σy)² / n). RMSE = √(Σe² / n), MAE = Σ|e| / n and bias = Σe / n, all in ASVs. Negative R² values are retained.

Cross-validation scores pool all folds before scoring. A fold uses its own observed mean. For holdout, all four metrics are arithmetic means of the 100 repeat scores and n gives the size of one test set. The SD columns describe sample standard deviations across splits. Blank cells indicate unavailable comparisons or undefined single-split dispersion.

