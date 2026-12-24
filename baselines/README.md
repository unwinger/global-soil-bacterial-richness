# Baseline prediction

`predict.py` refits one global random forest and two spatial interpolators. Use the same prepared training and query tables as the [richness ensemble](../model/README.md). Install NumPy, pandas, SciPy and scikit-learn. The reference environment used Python 3.10.20, NumPy 2.2.6, pandas 2.3.3, SciPy 1.15.3 and scikit-learn 1.7.2.

```sh
python baselines/predict.py train.csv query.csv baselines.csv
python baselines/predict.py train.csv query.csv idw.csv --arm IDW
python baselines/predict.py train.csv query.csv kriging.csv --arm LocalOK
python baselines/predict.py train.csv query.csv forest.csv --arm RF17
```

Supply one training row per study-cell in the original order with unique `id0`, `observed` (expected bacterial ASVs at 10,000 reads), `latitude` and `longitude` (WGS 84 degrees). Training coordinates are study-cell means. Query rows supply the same coordinate fields at pixel centres and can include `id0`. RF17 also needs the first 66 columns in the `tab` list of [features.json](../model/features.json), in both tables. Names determine column order. Training uses field-corrected elevation and land cover where available. Query predictors use raster values.

Apply source masks and remove unsupported queries upstream. The released maps share the ensemble's 83-column support, including for interpolation. This point predictor cannot infer a missing-data mask from numeric sentinels. It preserves valid zeros, rejects nonfinite inputs and writes ASV estimates in query order to a new CSV. The deployment pipeline cast estimates to float32 for the 0.01° product before direct area-weighted aggregation to both coarser grids.

## Deployment models

- **RF17** fits 500 bootstrap regression trees to 17 predictor groups (66 columns). It uses the square-root feature rule, at least five observations per leaf, unlimited depth and seed 0.
- **IDW** uses the nearest 64 locations on the sphere and inverse squared great-circle distance.
- **LocalOK** fits an exponential variogram using chord distances on a sphere with radius 6,371.0088 km. Pair sampling combines ranked neighbours with pseudorandom pairs (seed 20261210). The variogram fit weights each distance bin by pair count. The local system uses 64 neighbours and an unknown constant mean. The full fit used 3,623 distinct locations and 32,079 pairs, yielding a nugget of 135,046.63 ASV², partial sill of 188,179.72 ASV² and exponential scale of 467.84 km.

Both interpolators combine coincident training locations by taking the mean across study-cells. At a matching location they return this mean. Deployment settings minimize pooled spatial five-fold squared errors over the original candidates. IDW compared 4, 8, 16, 32 and 64 neighbours and powers 1, 2 and 3. LocalOK compared 8, 16, 32 and 64 neighbours. Both selected the largest neighbourhood tested.

## Replay a held-out split

```sh
python baselines/predict.py outer_train.csv held_out.csv fold1.csv --validation spatial5 1
```

Supply the exact training and held-out rows of the designated split, in their original order, with disjoint IDs. The option reads [previously selected settings](../validation/interpolation.csv) and refits the variogram from that training set. It checks IDs for overlap but cannot verify the original split assignment from the aggregate tables. For a new validation experiment, repeat parameter selection within each training partition. See [validation](../validation/README.md) for score definitions.

The public files contain no study locations or individual predictions. Running these commands requires separately prepared inputs. The summary verification in `validation/recompute.py` works without them.

