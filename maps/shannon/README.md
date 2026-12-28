# Global topsoil bacterial Shannon diversity

The primary [0.1° centre prediction](Shannon_direct_0p1.tif?raw=true) estimates local Shannon diversity at 10,000 bacterial 16S V4 reads. Values use natural logarithms (nats). The maps use WGS 84 (EPSG:4326), with the upper left corner at (−180°, 90°). Mask −9999 in prediction layers. Zero is a valid measurement.

![Predicted bacterial Shannon diversity at 0.1 degree cell centres](Shannon_direct_0p1.png)

| Product | Interpretation | Valid cells | NoData cells |
|---|---|---:|---:|
| [0.1° centre](Shannon_direct_0p1.tif?raw=true) | Full model evaluated at each grid centre | 1,329,357 | 5,150,643 |
| [0.01° fine grid](fine/) | Full model evaluated at each fine-grid centre. Reassemble the parts below. | 133,050,234 | 514,949,766 |
| [0.1° area mean](Shannon_area_mean_0p1.tif?raw=true) | Mean local Shannon diversity over valid 0.01° cells | 1,431,457 | 5,048,543 |

Pair the [area mean](Shannon_area_mean_0p1.png) with [its coverage raster](Shannon_area_support_0p1.tif?raw=true). Band 1 is the supported fraction (0–1) and band 2 is the supported area in m². Both are zero when the block has no supported fine cells. We used WGS 84 ellipsoidal cell areas to weight each aligned 10 × 10 block. The mean describes local diversity across supported area. Calculating the diversity of a pooled community would require joint ASV counts.

Use each product's own mask. The two 0.1° maps overlap in 1,329,356 cells. The area mean covers 102,101 additional cells and the centre map covers one additional cell. The 0.1° grids are 3,600 × 1,800 and the fine grid is 36,000 × 18,000. The centre and fine predictions use Float32. The area mean and coverage use Float64.

## Restore the fine grid

The repository stores the original fine-grid GeoTIFF in 11 ordered binary parts. Keep the [manifest](fine.json), [checksums](SHA256SUMS.txt), [restore script](restore.py) and [fine directory](fine/) together. From the repository root, use Python 3.9 or later. No additional libraries are required.

```sh
python maps/shannon/restore.py --output rasters
python maps/shannon/restore.py --verify-only
```

The first command reconstructs and checks `rasters/Shannon_0p01.tif` (389,913,674 bytes). The second verifies all four rasters from the repository files without writing a copy.

## Spatial validation

We used nested spatial cross-validation with five outer folds of 20° blocks and four inner folds. The following statistics pool all 3,634 held-out predictions. RMSE and MAE are in nats.

| Model | R² | RMSE | MAE |
|---|---:|---:|---:|
| **Mapped ensemble** | **0.1961** | **0.5726** | **0.4036** |
| Geographically weighted random forest | 0.1510 | 0.5884 | 0.4184 |
| TabPFN | 0.1736 | 0.5805 | 0.4213 |
| Spatial GAM | 0.1681 | 0.5825 | 0.4079 |

[Response and model](../../model/#shannon-diversity) · [Mapping covariates and sources](../../model/#mapping-covariates) · [Full and fold-specific parameters](parameters.csv) · [Pooled and individual fold scores](spatial_scores.csv)

## Interpretation and reuse

The ensemble combines geographically weighted random forest, TabPFN and a spatial generalized additive model fitted to Shannon diversity. The masks coincide with their corresponding richness grids. The [0.1° centre applicability and DI layers](../../applicability/direct_0p1/) are shared by both full-data centre predictions. The ten-fold refit variability layers describe richness only.

The source cropland fraction exceeds one in 395 valid fine cells and three direct 0.1° cells. An unusual precipitation pattern of 0.1 mm in each calendar month occurs in 5,782 valid fine cells and 54 direct 0.1° cells. We retained the original predictions because the sources assign valid numerical codes. Both values lie outside the corresponding training ranges. Interpret predictions at these sites with care.

These files postdate the v1.0.0 richness archive. Cite the Git commit used and the [source studies](../../metadata/project_citations.csv). See the [usage notice](../../NOTICE.md) and [source credits](../../metadata/SOURCES.md).
