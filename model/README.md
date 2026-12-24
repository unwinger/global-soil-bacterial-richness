# Building the richness ensemble

The response is the expected number of bacterial amplicon sequence variants (ASVs) in 10,000 reads sampled without replacement. For a sample with N bacterial reads and ASV counts nᵢ, sum 1 − C(N − nᵢ, 10000) / C(N, 10000) across ASVs. A numerator with fewer than 10,000 available reads is zero. The analysis used a common 150 bp V4 segment, DADA2 denoising, chimera removal and SILVA 144 classification. The model averages sample estimates within each project and 0.1° cell. Each of the 3,634 study-cells has equal weight. The model pools protocols without specifying a sequencing platform at prediction time.

## Check the released model

Run from the repository root with NumPy and pandas.

```sh
python model/test_ensemble.py -v
```

The test recovers the [deployment weights](deployment.csv) from [aggregate residual cross-products](loss_moments.csv). For each validation design, the six entries are the unique elements of EᵀE divided by the observed sum of squared deviations from the mean. Columns of E are prediction errors for GRF, TabPFN and GAM. The diagonal equals 1 − R². These summaries preserve the squared error of every convex blend. The test factors each matrix to check the original two-stage optimization using algebraic test vectors, without recovering observations or locations.

## Fit on prepared tables

[ensemble.py](ensemble.py) fits the component models and predicts one query table in input order. It starts with prepared numeric tables. The user supplies those tables, spatial splits for validation, and an authorized local TabPFN checkpoint. The scripts do not extract covariates from remote rasters, reconstruct reads or orchestrate global tiles.

- **Training CSV** — one row per study-cell with a unique `id0`, `observed` in ASVs, `latitude` and `longitude` in WGS 84 degrees, and the predictors in [features.json](features.json). Coordinates are study-cell means. Preserve the source row order. The JSON specifies column names and order for each arm. The union contains 83 columns.
- **Query CSV** — the same coordinate fields and predictor names, with optional `id0` for mapping and required disjoint IDs for validation. Query coordinates are pixel centres for mapping or held-out study-cell coordinates for validation. Training uses field-corrected elevation and land cover where available. Held-out rows use raster values. The reported validation uses point soil inputs at 250 m and the mapping grid samples soil layers at about 1 km.
- **Support** — mask declared missing data and undefined derived inputs upstream. Submit only supported rows. Preserve valid zeros and signed values. The scripts reject nonfinite entries. Numeric sentinel values need the source masks.
- **Output CSV** — predicted ASVs in `grf`, `tab`, `gam` and the weighted mean `trio` for the full model. Single-arm calls use only that arm's fields. Output filenames must be new.

```sh
python model/ensemble.py predict train.csv query.csv forest.csv --arm grf
python model/ensemble.py predict train.csv query.csv additive.csv --arm gam
python model/ensemble.py predict train.csv query.csv predictions.csv --checkpoint tabpfn-v3.5-20260909.safetensors
```

The reference setup used Python 3.10.20, NumPy 2.2.6, pandas 2.3.3, SciPy 1.15.3 and scikit-learn 1.7.2. GAM uses R 4.4.2 with mgcv 1.9-1. Set `--rscript` if Rscript is outside PATH. TabPFN uses tabpfn 10.3.0, torch 2.11.0+cu128 and CUDA. The loader verifies SHA-256 against the reference checkpoint and uses offline mode. Changes in software or hardware can affect numerical results.

## Models

**Geographically weighted random forest (GRF).** The nearest distinct training location on the sphere supplies the local forest. Its bandwidth h is the haversine distance to the 256th nearest distinct training location, counting the centre. Each training row at distance d receives weight max(0, 1 − (d/h)²)². The model uses 23 predictor groups (72 columns), 500 trees, the square root feature rule, at least five rows per leaf, unlimited depth and seed 0.

**TabPFN.** The regressor uses 32 predictor groups (81 columns) with the v3.5 checkpoint and seed 0. During mapping it caches the training context and predicts batches of up to 1,024 rows. Validation uses the standard prediction path.

**Spatial GAM.** The [Gaussian additive model](gam.R) uses an identity link, 17 univariate smooths, a ridge penalty on 50 land-cover columns, and a spherical smooth of latitude and longitude with basis dimension 50. Estimation uses REML with term selection. The revised 18-group model retains precipitation and omits the precipitation-to-potential-evapotranspiration ratio. GRF and TabPFN retain the ratio.

## Validation and blending

For each outer split, keep the test rows out of both model fitting and weight estimation. Within the training partition, construct separate four-fold spatial and nearest-neighbour distance matching predictions. Run each inner fit with `--validation` and label its held-out predictions with the design key `spatial5` or `knndm5` for the corresponding family. Combine these rows into a CSV with `cv,id0,observed,grf,tab,gam` and exactly one prediction per training ID per design. Supply the resulting weights to the outer fit.

```sh
python model/ensemble.py weights inner_oof.csv fold_weights.csv
python model/ensemble.py predict outer_train.csv outer_test.csv held_out.csv --validation --weights fold_weights.csv --checkpoint tabpfn-v3.5-20260909.safetensors
```

The first optimization mixes GRF and TabPFN. The second mixes their prediction with GAM. At each stage, compute both designs' pooled R² curves as the mixture share varies from 0 to 1. Choose the share that minimizes the larger loss from each design's own maximum R². Break ties by the smaller total loss and then the smaller share. The final map uses both complete five-fold prediction sets for weight estimation. Validation uses the [fold-specific weights](../validation/weights.csv). Earlier model selection used the geographic folds, and projects can span multiple folds. See the [validation notes](../validation/README.md) for interpretation.

To replay an archived outer fold, select its single row by `cv` and `split` from [weights.csv](../validation/weights.csv). Rename `w_grf,w_tab,w_gam` to `grf,tab,gam` in the one-row CSV for `--weights`. Use deployment.csv only for full-data mapping.
