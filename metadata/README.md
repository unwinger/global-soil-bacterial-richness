# Training records and citations

The map estimates the expected number of bacterial amplicon sequence variants (ASVs) in 10,000 retained reads. The sample and study-cell tables preserve all 12,499 training soils and 3,634 study cells across 160 source projects. Different projects can contribute separate observations in the same 0.1° cell. The observations span 3,562 distinct geographic cells.

## Join the records

| File | Rows | Key and contents |
| --- | ---: | --- |
| [Samples](samples.csv) | 12,499 | One soil per `sample_id`. Use `library_or_run` for the contributing source records. |
| [Study cells](study_cells.csv) | 3,634 | Join on `id0` for the cell mean, number of samples and held-out folds. IDs have gaps. |
| [Protocols](protocols.csv) | 306 | Join on `protocol_id` and `project` for recorded laboratory and sequencing information. |
| [Projects](projects.csv) | 160 | Join on `project` for archive links, source keys and attribution evidence. |
| [Dictionary](dictionary.csv) | | Definitions of the fields in these tables and the two reference tables. |

Read the CSVs as UTF-8. Import identifiers as text. Multiple run or BioSample identifiers in a field are separated by commas. The 13,575 distinct run or library identifiers include records from INSDC, GSA, MG-RAST and Figshare. BioSample accessions can repeat across different soils and are absent for 57 samples. Empty fields denote information unavailable in the source workbook. Preserve reported depth descriptions and their units. Sampling year is available for only a subset.

Average `richness_10000` over soils within each `id0` to recover the response used for fitting and evaluation. Give each study cell equal weight. The two profiles for SAMN27677739 contributed equally after separate rarefaction. Full-depth counts for that soil were pooled. The release IDs in `sample_id` follow the sample order of the 24 December 2026 workbook. This extract omits exact positions, free-text site identifiers, calendar dates and unrelated diversity endpoints. It supports aggregation and fold checks. Spatial refitting also requires location data.

## Cite the source studies

Start with [recommended citations by project](project_citations.csv) and retain the sequence accession and source link. As of 24 December 2026, 131 projects had a verified article link, nine had related literature with an unresolved link and 20 were attributed to archives or other sources. An article can describe only part of a project. Cite the source record for the 29 projects without a confirmed article link.

- [Journal references](references.csv) lists 129 distinct linked papers. [Other sources](other_sources.csv) records supporting documents, datasets and further evidence.
- [Review of 63 projects](review_63.csv) gives the evidence, URLs and prior decisions for projects rechecked in December. The other 97 retained their earlier attributions.
- [RIS bibliography](Citations.ris) contains 129 journal and 63 ENA records. Use the records corresponding to the material reused.
- [Source credits and terms](SOURCES.md) identifies source-specific conditions and the transformations used here.

