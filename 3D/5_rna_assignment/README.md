# 3D slice RNA assignment

`01_assign_rna.ipynb` assigns trusted decoded spots to cell labels and exports the cell-by-gene matrix plus spatial metadata. It contains no RNA-volume regression or downstream spatial plotting.

Configure `SLICE_ID` in the first cell. Inputs beneath `results/3D/<SLICE_ID>/`:

- `decoding/mapped_genes_trusted_only.csv`, with `Gene,z,y,x` in the native aligned image grid.
- `registered_stitched/full_stitched_3d.tif`, an integer ZYX mask with zero background and XY downsampled by two.

The retained mapping divides RNA X/Y by two and keeps Z unchanged before mask lookup. It discards points outside the mask or on background. The notebook then counts assigned spots by cell/gene and calculates centroids and voxel counts from the mask.

| Output in `assignment/` | Content |
| --- | --- |
| `rna_with_cell.csv` | Assigned input spots with `assign-x/y/z`, `cell_index` and assignment flag |
| `expression_matrix_cellpose.csv` | Raw cell-by-gene counts, cell IDs in the first/index column; no coordinate columns |
| `cell_centroids.csv` | `cell_id`, `centroid_z/y/x` in µm at the configured source calibration, plus `volume_voxels` |
| `expression_matrix_with_coords.csv` | Counts joined to centroid positions and voxel counts |

The coordinate calibration retained from the source is native XY 0.177 µm and Z 0.7 µm: the half-resolution mask therefore has XY 0.354 µm and Z 0.7 µm. `volume_voxels` is a voxel count, not a physical-volume measurement. Cell IDs are local to a slice; stage 6 prefixes/merges slice identities and reads the pure expression matrix, not the coordinate-augmented table.

No data are bundled. Final Zenodo data can enter at the downstream stage supported by its included files; [data availability](../../docs/DATA_AVAILABILITY.md) does not imply that raw-image processing inputs are included.
