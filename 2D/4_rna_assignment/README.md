# 4. Assign RNA to cells

Run `assign_rna_to_cells.ipynb` after obtaining decoded trusted reads, nuclear centroids and a globally reconciled cytoplasm mask.

| Input under `results/2D/<RUN_ID>/` | Schema |
| --- | --- |
| `readout/mapped_genes_trusted_only.csv` | `y`, `x`, `Gene` in the mask's native pixel frame |
| `stitched/full_stitched_62rows_corrected.tif` | 2D integer label image; zero background and globally unique positive cell IDs |
| `segmented/centroids_all.csv` | Headerless two-column `(Y, X)` nuclear centroids |

Coordinates are rounded and checked against image bounds. Nuclear centroids are looked up in the mask; only labels containing exactly one nucleus remain eligible. RNA spots are assigned by the same rounded-coordinate mask lookup, and only spots in eligible labels contribute counts. This is the retained source procedure; nearest-nucleus assignment and all cell-type spatial projection branches were removed.

The only output directory is `visualization/`:

- `cell_dataframe.csv` and `cells_with_nuclei.csv`: mask-label nuclear-count QC.
- `rna_with_cell.csv`: assigned RNA, including `cell_index` and `is_assigned`.
- `expression_matrix_cellpose.csv`: cell IDs in the index, genes in columns, raw RNA counts; the input to stage 5.

A simple count-distribution histogram is displayed after export. This notebook neither reads annotations nor produces cell-type images. No real or example data are bundled with the code; final processed data will be available separately on Zenodo.
