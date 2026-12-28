# Source credits and reuse

The [project citation table](project_citations.csv) identifies the submitting teams, articles or primary deposits. This collection reports derived sample statistics, study-cell averages and model-validation assignments. Source archives retain their own terms. Repository licensing does not grant rights to third-party data, weights, publications or controlled supplements.

## Soil sources

| Archive | Training soils | Attribution and provenance |
| --- | ---: | --- |
| [INSDC](https://www.insdc.org/about-insdc/) | 12,442 | Preserve the study, run and source attribution. See [NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/) for third-party rights. |
| [MG-RAST](https://www.mg-rast.org/legal.html) | 39 | Credit MG-RAST and [Rocha et al. (2021)](https://doi.org/10.3389/fmicb.2021.657508), project mgp94905. |
| Figshare | 16 | [Delgado-Baquerizo et al. (2021)](https://doi.org/10.1126/sciadv.abg5809). Credit the authors of the [primary data](https://doi.org/10.6084/m9.figshare.9913808.v6), [supporting table](https://doi.org/10.6084/m9.figshare.12930986.v4) and [geographic record](https://doi.org/10.6084/m9.figshare.22107971.v1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The analysis harmonized the region, computed richness and aggregated by project and cell. |
| [GSA](https://ngdc.cncb.ac.cn/gsa/browse/CRA007787) | 2 | See [Tang et al. (2023)](https://doi.org/10.1093/femsec/fiad117), CRA007787 and [NGDC policies](https://ngdc.cncb.ac.cn/policies). |

The study used a 150 bp V4 segment, DADA2 and [SILVA release 144](https://www.arb-silva.de/silva-license-information/). Other source records include [LUCAS](https://doi.org/10.1038/s41467-023-37937-4), [the African survey](https://doi.org/10.1186/s40168-022-01297-w), [Dryad](https://doi.org/10.5061/dryad.0k6djhb4z), [ESS-DIVE](https://doi.org/10.21952/WTR/1573029) and [Gobbi et al.](https://doi.org/10.1038/s42003-022-03202-5). Follow [Qiita attribution guidance](https://qiita.ucsd.edu/static/doc/html/faq.html) for resources obtained there. Request separately licensed materials such as [ESDAC supporting tables](https://esdac.jrc.ec.europa.eu/content/soil-biodiversity-dna-bacteria-and-fungi) directly from their custodians.

## Mapping inputs and models

The [methods](../model/#mapping-covariates) list all 34 environmental covariates used across richness and Shannon mapping, with source periods, units and references. Consult each version's original terms before reuse.

- Terrain derivatives use elevation from [WorldClim](https://www.worldclim.org/about.html). The source DEM and covariate stacks are excluded.
- See [SoilGrids](https://isric.org/explore/soilgrids), [Bickel CWC](https://doi.org/10.5281/zenodo.5078258), [HLUH](https://doi.org/10.5281/zenodo.18812020), [SBIO](https://doi.org/10.5281/zenodo.7134169) and [ECe](https://doi.org/10.5281/zenodo.16430116) for authors, versions and CC BY 4.0 credits. The [land-cover mirror](https://doi.org/10.5281/zenodo.21085632) derives from [C3S land cover](https://cds.climate.copernicus.eu/datasets/satellite-land-cover?tab=overview).
- Additional sources include [TerraClimate](https://developers.google.com/earth-engine/datasets/catalog/IDAHO_EPSCOR_TERRACLIMATE), [Ksat](https://doi.org/10.7910/DVN/UI5LCE/4OO0GF), [MODIS NDVI MOD13A3.061](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13A3), [MODIS NPP MOD17A3HGF.061](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD17A3HGF) and the [Bickel DRY source package](https://doi.org/10.5281/zenodo.3366252).
- The ensemble uses TabPFN 3.5. Read the [model licence](https://huggingface.co/Prior-Labs/tabpfn_3_5/blob/main/LICENSE), including its provisions on outputs, noncommercial research, production and competing models. Obtain the weights and any additional rights directly from the provider.

