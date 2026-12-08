# 3D slice signal extraction and VISMORE decoding

This folder converts aligned eight-channel images into trusted decoded RNA coordinates. Configure the same `SLICE_ID` used in image preprocessing, then run 01, 02 and 03.

| Notebook | Input | Output |
| --- | --- | --- |
| `01_extract_spots.ipynb` | `results/3D/<SLICE_ID>/B-spline/aligned_tiles/cyc_<round>_<channel>_tiles/tile_NNNN.tif` for the eight signal channels | Per-tile `NNNN_integrated_matched.csv` intensity tables in `aligned_tiles/` |
| `02_decode_vismore.ipynb` | Those tables, shared `cut_info.csv`, `barcode_table_255.csv` and biological-panel `barcode_table.csv` configured in the first cell | `decoding/mapped_genes_vismore.csv` |
| `03_filter_decoded_spots.ipynb` | The decoded table | `decoding/mapped_genes_trusted_only.csv` and `mapped_genes_with_trust_labels.csv` |

RNA outputs use `z`, `y`, `x`, `Gene`; coordinates are in the native aligned image grid. The panel tables require the original `barcode`/`Gene` schema as consumed by notebook 02. Per-tile intensities are renamed to `G_1/G_2`, `R_1/R_2`, `B_1/B_2`, and `Ye_1/Ye_2` before decoding. Tile IDs are obtained from `cut_info.csv`, not a fixed limit of 240.

The retained calling rule requires agreement between threshold-called and projection-called barcodes and a projection confidence ratio greater than 1.02. The source's channel scaling, base thresholds, reference-vector construction and same-gene deduplication are retained. The imported `remove_duplicate_vismore_reads` helper is shared with 2D; it was recovered from an existing source function and has radius 2 in supplied coordinate units, without anisotropic voxel scaling. Historical equivalence to the missing original module still requires review.

The retained DBSCAN branch uses its actual top-three-gene exclusions plus a fixed source exclusion list, native XY spacing 0.177 µm, Z spacing 0.7 µm, epsilon 5 µm and minimum 150 reads. It removes non-dominant-gene spots inside clusters while retaining the excluded-gene spots. Different sample masks, overexposure maps, density-volume rendering and alternative filters were removed. The source merges cluster labels by coordinates; duplicated coordinates can multiply rows during that join and remain an identified source limitation.

Stage 5 RNA assignment reads `mapped_genes_trusted_only.csv`. Raw/intermediate inputs and the barcode tables are not bundled. Final processed data will be provided through [Zenodo](../../docs/DATA_AVAILABILITY.md); the record link is not invented here.
