# Mapping bacterial richness and Shannon diversity

[Environmental covariates](#mapping-covariates) · [Shannon methods](#shannon-diversity) · [Richness methods](#richness) · [Baselines](../baselines/) · [Data credits](../metadata/SOURCES.md)

## Mapping covariates

The richness and Shannon ensembles draw on the same **34 environmental covariates**. Each component uses a subset. The RF17 richness baseline uses the seven soil properties, six annual climate and seasonality measures, mean NDVI, elevation, cropland fraction and land cover. The two interpolation baselines use geographic distances and observations. They share the ensemble prediction mask.

| Group | Environmental covariates | Data and references |
|---|---|---|
| Soil properties (7) | Bulk density (g cm⁻³), cation exchange capacity (cmol<sub>c</sub> kg⁻¹), total nitrogen and organic carbon (g kg⁻¹), pH in water, sand and clay (%) | [SoilGrids 2.0](https://isric.org/explore/soilgrids), [Poggio et al. (2021)](https://doi.org/10.5194/soil-7-217-2021). Thickness-weighted means over available 0–5, 5–15 and 15–30 cm layers. Mapping used 1 km layers and the site data used 250 m layers. |
| Annual climate and seasonality (6) | Mean annual air temperature (°C), annual precipitation (mm), annual precipitation divided by annual reference evapotranspiration, mean vapour pressure deficit (kPa), temperature seasonality (BIO4), precipitation seasonality (BIO15) | [TerraClimate v1.1](https://www.climatologylab.org/terraclimate.html), monthly normals for 1991–2020 at 1/24°. The original dataset is described by [Abatzoglou et al. (2018)](https://doi.org/10.1038/sdata.2017.191). |
| Seasonal precipitation (4) | Precipitation in the driest month (BIO14), driest quarter (BIO17), warmest quarter (BIO18) and coldest quarter (BIO19), all in mm | Derived from the same [TerraClimate normals](https://www.climatologylab.org/terraclimate.html). Quarters span three consecutive months and may cross December. |
| Soil temperature (4) | Mean diurnal range (SBIO2), temperature seasonality (SBIO4), maximum temperature of the warmest month (SBIO5) and minimum temperature of the coldest month (SBIO6) | [van den Hoogen et al., SoilTemp v2](https://doi.org/10.5281/zenodo.7134169), [Lembrechts et al. (2022)](https://doi.org/10.1111/gcb.16060). The 0–5 cm layers use 30″ cells and a 1979–2013 CHELSA air-temperature baseline. Temperatures are in °C, with SBIO4 expressed as SD × 100. |
| Soil hydraulics (1) | Saturated hydraulic conductivity, log₁₀ of the value in cm day⁻¹ | [Zhang and Schaap, Harvard Dataverse](https://doi.org/10.7910/DVN/UI5LCE/4OO0GF), [Zhang et al. (2018)](https://doi.org/10.1029/2018WR023539). Mean layer at 0–5 cm, 30″. |
| Soil salinity (1) | Electrical conductivity of the saturated soil extract (ECe, dS m⁻¹) | [Wang (2025), v2.0](https://doi.org/10.5281/zenodo.16430116). Mean of available annual layers for 2001–2020 at 30″, with source scale factor 0.001. |
| Water availability (2) | Climatic soil water content (m³ m⁻³) and mean interval between effective rainfall events (days) | Two separate 0.1° sources. [Bickel and Or (2021)](https://doi.org/10.5281/zenodo.5078258) supplied water content. The DRY variable comes from the [Bickel et al. (2019) archive](https://doi.org/10.5281/zenodo.3366252) and [study](https://doi.org/10.1038/s41598-019-48571-w). |
| Vegetation greenness (3) | Mean, range and standard deviation of the normalized difference vegetation index (NDVI) | [Didan, MODIS Terra MOD13A3.061](https://doi.org/10.5067/MODIS/MOD13A3.061), 1 km, 2010–2020. Average available years within each calendar month, then calculate the mean, range and population SD across available months. |
| Vegetation productivity (1) | Annual net primary production (kg C m⁻² yr⁻¹) | [Running and Zhao, MODIS Terra MOD17A3HGF.061](https://doi.org/10.5067/MODIS/MOD17A3HGF.061), 500 m. Equal weight for available years from 2010 to 2020. |
| Terrain (3) | Elevation (m), slope (degrees) and signed mean curvature (m⁻¹) | [WorldClim v2.1 elevation](https://www.worldclim.org/data/worldclim21.html), [Fick and Hijmans (2017)](https://doi.org/10.1002/joc.5086). Slope and curvature use a quadratic surface fitted over complete 3 × 3 neighbourhoods of the 30″ DEM with WGS 84 ground distances. |
| Land use (1) | Cropland fraction | [Peng, Zhang and Liu (2026), HLUH-5km v1.0](https://doi.org/10.5281/zenodo.18812020). The 2020 layer at 0.05°. |
| Land cover (1) | Land Cover Classification System class | [Copernicus Climate Change Service and UCLouvain](https://cds.climate.copernicus.eu/datasets/satellite-land-cover?tab=overview), [2020 v2.1.1 mirror](https://doi.org/10.5281/zenodo.21085632). Annual land cover at 300 m. |

Latitude and longitude locate observations and grid centres. GRF uses them to define neighbourhoods and the spatial GAM uses them in a spherical smooth. The environmental layers span different periods. We sampled them on their native grids without matching each soil sample to its collection year.

**Climate calculations.** Monthly temperature is the midpoint of the minimum and maximum temperature normals. BIO4 is 100 times the sample SD of monthly temperature. For BIO15 we added 1 mm to each monthly precipitation normal, then divided 100 times the sample SD by the mean absolute value. Tied quarters use the earliest starting month.

**Source-specific processing.** We set negative finite SBIO2 values to zero. For NPP we assigned zero to annual MODIS codes 32762, 32764 and 32765 (built-up land, snow or ice, and barren or sparsely vegetated land). For missing hydraulic conductivity, a native cell received −2 on the log₁₀ scale only if its centre had land-cover code 220 or the NPP snow and ice code in all 11 years. These are project processing choices. Source masks apply elsewhere, and a valid zero is retained.

**Extrapolation.** A few source cells have cropland fractions above one or precipitation of exactly 0.1 mm in each month. They retain their source values. See the [map checks](../maps/shannon/#interpretation-and-reuse) for counts. The maps are model predictions and inherit shared environmental inputs. Associations with those inputs in subsequent analyses can reflect how the maps were constructed.

## Shannon diversity

For each of 12,500 bacterial ASV count profiles, we drew 10,000 reads without replacement and calculated H = −Σ pᵢ ln pᵢ over the observed ASVs. Here pᵢ is the proportion of reads for ASV i in that draw. We repeated this procedure 1,000 times from the original profile and averaged the resulting indices in nats. One soil sample contributed two libraries, which we averaged after separate rarefaction. We gave the 12,499 soil samples equal weight within each project and 0.1° cell, then gave the resulting 3,634 observations equal weight in model fitting.

The full Shannon model combines GRF (23.89%), TabPFN (33.38%) and a spatial GAM (42.73%). GRF used 512 neighbouring locations. The GAM used a spherical smooth with basis dimension 25 and a quasi-binomial logit link after dividing H by ln(10,000). We returned its predictions to nats before blending. In each training set we chose the GRF and GAM configurations by pooled spatial R², fitted a convex combination of GRF and TabPFN by least squares and then combined it with the GAM by the same criterion.

We held out five sets of 20° spatial blocks. For each outer fold we used four inner spatial folds to select configurations and estimate weights. For the final maps we selected configurations and weights from the five-fold predictions using all observations. See [Shannon parameters](../maps/shannon/parameters.csv), [validation scores](../maps/shannon/spatial_scores.csv) and [map downloads](../maps/shannon/). The implementation and fitting commands below apply to richness.

## Richness

The response is the expected number of bacterial amplicon sequence variants (ASVs) in 10,000 reads sampled without replacement. For a sample with N bacterial reads and ASV counts nᵢ, sum 1 − C(N − nᵢ, 10000) / C(N, 10000) across ASVs. A numerator with fewer than 10,000 available reads is zero. The analysis used a common 150 bp V4 segment, DADA2 denoising, chimera removal and SILVA 144 classification. The model averages sample estimates within each project and 0.1° cell. Each of the 3,634 study-cells has equal weight. The model pools protocols without specifying a sequencing platform at prediction time.

### Check the released richness model

Run from the repository root with NumPy and pandas.

```sh
python model/test_ensemble.py -v
```

The test recovers the [deployment weights](deployment.csv) from [aggregate residual cross-products](loss_moments.csv). For each validation design, the six entries are the unique elements of EᵀE divided by the observed sum of squared deviations from the mean. Columns of E are prediction errors for GRF, TabPFN and GAM. The diagonal equals 1 − R². These summaries preserve the squared error of every convex blend. The test factors each matrix to check the original two-stage optimization using algebraic test vectors, without recovering observations or locations.

### Fit on prepared tables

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

### Models

**Geographically weighted random forest (GRF).** The nearest distinct training location on the sphere supplies the local forest. Its bandwidth h is the haversine distance to the 256th nearest distinct training location, counting the centre. Each training row at distance d receives weight max(0, 1 − (d/h)²)². The model uses 23 predictor groups (72 columns), 500 trees, the square root feature rule, at least five rows per leaf, unlimited depth and seed 0.

**TabPFN.** The regressor uses 32 predictor groups (81 columns) with the v3.5 checkpoint and seed 0. During mapping it caches the training context and predicts batches of up to 1,024 rows. Validation uses the standard prediction path.

**Spatial GAM.** The [Gaussian additive model](gam.R) uses an identity link, 17 univariate smooths, a ridge penalty on 50 land-cover columns, and a spherical smooth of latitude and longitude with basis dimension 50. Estimation uses REML with term selection. The revised 18-group model retains precipitation and omits the precipitation-to-potential-evapotranspiration ratio. GRF and TabPFN retain the ratio.

### Validation and blending

For each outer split, keep the test rows out of both model fitting and weight estimation. Within the training partition, construct separate four-fold spatial and nearest-neighbour distance matching predictions. Run each inner fit with `--validation` and label its held-out predictions with the design key `spatial5` or `knndm5` for the corresponding family. Combine these rows into a CSV with `cv,id0,observed,grf,tab,gam` and exactly one prediction per training ID per design. Supply the resulting weights to the outer fit.

```sh
python model/ensemble.py weights inner_oof.csv fold_weights.csv
python model/ensemble.py predict outer_train.csv outer_test.csv held_out.csv --validation --weights fold_weights.csv --checkpoint tabpfn-v3.5-20260909.safetensors
```

The first optimization mixes GRF and TabPFN. The second mixes their prediction with GAM. At each stage, compute both designs' pooled R² curves as the mixture share varies from 0 to 1. Choose the share that minimizes the larger loss from each design's own maximum R². Break ties by the smaller total loss and then the smaller share. The final map uses both complete five-fold prediction sets for weight estimation. Validation uses the [fold-specific weights](../validation/weights.csv). Earlier model selection used the geographic folds, and projects can span multiple folds. See the [validation notes](../validation/README.md) for interpretation.

To replay an archived outer fold, select its single row by `cv` and `split` from [weights.csv](../validation/weights.csv). Rename `w_grf,w_tab,w_gam` to `grf,tab,gam` in the one-row CSV for `--weights`. Use deployment.csv only for full-data mapping.
