# 6. Cell annotation for 3D slices

This stage assigns cell identities from slice-level cell-by-gene counts. It does not project labels onto images, reconstruct volumes, calculate vessel associations, or generate figure panels. Four notebooks form the retained annotation sequence. All paths and slice selection are configured in the first code cell.

## Inputs and outputs

| Order / notebook | Inputs | Outputs |
| --- | --- | --- |
| `01_broad_cell_groups.ipynb` | `results/3D/slice_N/assignment/expression_matrix_cellpose.csv`; gene whitelist | `adata_full_umap_Step_1.h5ad`; four named glial index tables, `idx_40.csv`, `idx_filtered.csv` |
| `02_refine_general_neurons.ipynb` | The same raw counts and whitelist; `idx_40.csv` | `adata_final_direct_leiden_Step_2B.h5ad`, `cell_clusters_Step_2B.csv`, `idx_Other_from_step2.csv` |
| `03_refine_remaining_cells.ipynb` | The same counts and whitelist; `idx_Other_from_step2.csv` | `adata_final_direct_leiden_Step_3.h5ad`, `cell_clusters_Step_3.csv` |
| `04_combine_cell_annotations.ipynb` | The preceding outputs, the external Step2A AnnData, final gene list and curated annotation rules | `cell_annotations.csv` |

Annotation outputs share `results/3D/cell_annotation/`. `SLICE_NUMBERS` defaults to the original 3–22 set; the upstream image workflow can process one slice at a time. For a completed dataset, configure the paths to the appropriate available count matrices. A single processed slice does not satisfy the default 20-slice configuration.

Additional external inputs are configured under `data/3D/cell_annotation/`; this is a path convention, not a bundled data directory:

- `barcode_Hypo_gini.csv`: `Gene` column selecting expression features for clustering.
- `barcode_Hypo_Final_Gene_List.csv`: `Gene` column selecting raw expression features for final marker validation.
- `annotation_rules.csv`: `level_col`, `cluster_id`, `general_type_Level_1`, `general_type_Level_2`, `type_idx`, `type`, `subtype`, `treshold filter`, `marker gene`, `threshold value`. The original `treshold filter` spelling is retained for compatibility.
- `adata_final_direct_leiden_Step_2A.h5ad`: the **actual Step2A result**, with stable cell IDs and `obs['leiden']`.

The supplied previous `02_cell_typing_step2` notebook selects four glial groups and identifies itself as Step2-C. Its result is not consumed by the final combination, so it is omitted from this mainline version. It has not been relabeled as Step2A. The genuine Step2A result remains an explicit external dependency checked before final combination.

## Data contract

Each count CSV has the raw integer mask ID in the first column and gene counts in the remaining columns. The code adds the original `NoN_` prefix to make cell IDs unique across slices. The `batch` values (`No_N`) and annotation column names are retained for compatibility with the curated tables; the imaged 3D objects are called **slices** throughout the documentation.

The final CSV has one row per annotated cell, indexed by the stable cell ID. Its columns include UMAP coordinates, hierarchical cluster labels, `general_type_Level_1`, `general_type_Level_2`, `type_idx`, `type`, and `subtype`. Spatial centroids and atlas/vessel metadata are separate products; this stage does not recompute or invent those fields.

## Retained scientific choices

The original fixed count filters, 99th-percentile clipping, 27-component PCA, neighbors/UMAP settings, HDBSCAN settings, Leiden resolution, curated cluster lists, marker-GMM thresholds and rare-neuron rules are retained. The four glial index exports use the same cluster IDs and labels that the original final-combination notebook already required. The broad AnnData is now saved after HDBSCAN, so the file includes the computed labels. Combining broad groups rejects duplicate, foreign or unlabeled cell IDs before applying the annotation rules.

Unused HDBSCAN branches in the Leiden-refinement notebooks, alternative Leiden/BBKNN experiments, gene-by-gene plots, volume reconstruction and annotation-dependent figure exports have been removed. Fixed-threshold QC retains the original calculations without the exploratory histogram and scatter panels. Console counts provide a basic inspection.

## Data availability and validation

No raw images, example dataset, count matrices or annotation tables are included in this code release. Final data are intended to be distributed separately through Zenodo; the repository-level data-availability statement will carry the archive link when supplied. Final published tables do not necessarily include every intermediate required to recompute annotation from counts.

The notebooks have been checked for syntax, cell dependencies and source-parameter preservation. They have not been run end to end on the complete experimental dataset or in a newly installed environment.
