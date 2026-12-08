# 7. Spatial modules and niches in 3D slices

This stage converts an annotated spatial cell table into global modules and fine niche labels. It contains five sequential operations. Vessel association, enrichment heatmaps, anatomical projections and 3D rendering are outside this stage and have been removed.

## Inputs and outputs

| Order / notebook | Inputs | Outputs |
| --- | --- | --- |
| `01_global_neighborhood_clustering.ipynb` | `cells_with_coordinates.csv`, neighborhood-feature whitelist, configured slices/radius | Neighborhood count matrices and `global/global_clusters.h5ad` |
| `02_map_clusters_to_modules.ipynb` | Global clustering AnnData and the same cell table | `module_assignments_by_cell.csv`, `adata_with_modules.h5ad`, `cells_with_modules.csv` |
| `03_within_module_clustering.ipynb` | `cells_with_modules.csv`, whitelist, `MODULE_ID` | `module_N/fine_clusters.h5ad` and fine-cluster labels |
| `04_annotate_module_niches.ipynb` | Fine-clustering AnnData, the cell table and the module-specific curated map | `module_tables/Niche_Merge_Module_N.csv` |
| `05_combine_module_niches.ipynb` | `cells_with_modules.csv` and all 15 module-result CSVs | `cells_with_module_niche.csv` |

Run notebooks 03 and 04 for each intended module, with the same `MODULE_ID` in both, before combining. Each notebook has its own kernel configuration. Only Module 15's curated fine mapping was present in the supplied code; it is retained verbatim. For modules 1–14, provide a module-specific mapping CSV with `leiden` and `Niche_Merge` columns or use the already finalized per-module tables. The Module 15 mapping is never silently applied to other modules.

The shared output root is `results/3D/niche/`. All live neighborhood caches have one declared path per stage, and each writer and reader uses the same per-slice directory. Historical 42/57/71/86-pixel cache names and alternate cached branches have been removed. Only the per-slice files written during the current run are read back, so a stale CSV for an absent slice cannot contribute rows.

## Input schema and coordinate boundary

External inputs are configured under `data/3D/niche/`; no such dataset is included in the code package.

`cells_with_coordinates.csv` is indexed by stable cell IDs such as `No3_12345`. Required columns are `x`, `y`, `z`, `type_idx`, `type`, and `subtype`. `Half` is also required for the within-module AnnData metadata; `batch_name` is preserved in final module tables when present. Coordinates must be in a common, calibrated frame within each slice. The original neighbor search is performed independently by slice, using the slice prefix in the cell ID.

This table combines stage 6 cell identities with externally established spatial coordinates. Atlas alignment and whole-volume coordinate transformation remain separate boundaries: stage 7 does not manufacture those transforms from final annotation labels.

`neighborhood_features.csv` retains the original whitelist header `Gene`, but its values must be neighborhood columns such as `idx_0`, not ordinary gene symbols. A whitelist matching no features raises an error. The source's feature simplification and CSV round trip are retained; subtype-specific labels are reduced to `idx_N` in the same way as the source.

## Parameters and scientific scope

The intended method describes a 60 µm global neighborhood followed by a 40 µm neighborhood within each module, producing 15 modules and 228 niches in the study dataset. The executable source, however, uses coordinate radii **86** and **43**. Those values remain explicit as `GLOBAL_RADIUS` and `FINE_RADIUS`; this cleanup does not assert that radius 43 corresponds to 40 µm. Confirm the coordinate calibration and final intended radius before scientific reanalysis.

All neighbors are counted across the complete slice before the query-cell rows are restricted to a selected module in the configured slices, preserving the source calculation. A cell in another module can still contribute to a query cell's neighborhood. Unspecified-cell feature exclusions, fixed count filters, normalization, regression, PCA, UMAP and Leiden settings are retained. The global module mapping includes Module 16 as a sentinel/unassigned group. Final combination retains the original `16_999` label for it.

Combination requires all 15 files and checks duplicate cell IDs, foreign IDs absent from the global table, and consistency between each module file and the global module assignment. Cells excluded during neighborhood QC can remain without fine labels; the original `MODULE_NICHE` string composition is preserved. A successful file merge alone does not prove the expected biological niche count.

## Data availability and validation

This version contains code only. Final data will be distributed separately through Zenodo, without a bundled example dataset. A finalized cell/module/niche table can be inspected directly without rerunning the raw-image workflow. Recomputing the clustering requires the spatial inputs, whitelists and curated module maps described above; their inclusion in the eventual archive must not be assumed.

Syntax, declared file handoffs and retained scientific parameters were checked. Full data-dependent execution and reproduction of the reported 15-module/228-niche counts have not been performed.
