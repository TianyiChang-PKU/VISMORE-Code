# 5. Cell annotation

Run `annotate_cells.ipynb` using `results/2D/<RUN_ID>/visualization/expression_matrix_cellpose.csv`. The matrix must use stable cell IDs in the first column and nonnegative gene counts in the remaining columns.

The retained route uppercases gene names; applies min_genes=1, min_counts=10, max_counts=200 and min_cells=1; normalizes/log-transforms; regresses total counts; scales; runs PCA with 24 components, 50-neighbor UMAP and Leiden resolution 4; then applies the original curated fine-cell-type dictionary. This dictionary is section-specific and must be reviewed for a different dataset. The final labels always came from `adata`; the removed small-cluster `adata_tmp` branch only produced secondary files/figures and did not feed the original final annotation.

Outputs under `cell_typing/` are:

- `cell_annotations_vismore.csv`: `cell_id`, `leiden_cluster`, `type_fine`, `type_fine_number`.
- `adata_vismore.h5ad`: final annotated AnnData, including the source raw-count snapshot and processed representation.

One final UMAP and count summaries remain for inspection. Full gene-panel figures, custom dotplot orders, subsampling for figure generation and alternate plots were removed. No downstream cell projection is embedded in this stage. No data are bundled; the author's final processed-data Zenodo record will be linked after publication.
