# 3D slice vessel extraction — one batch

`01_extract_vessels_batch.ipynb` is the **only retained vessel batch**. It uses the numerical parameter set from the No19 source notebook. The first-cell `SLICE_ID="slice_19"` identifies its working dataset; changing that label does not recalibrate the numerical settings.

Input: `results/3D/<SLICE_ID>/registered_stitched/cyc_2_DAPI_stitched.tif`, a native-resolution aligned ZYX DAPI volume.

Run the retained cells in order:

1. Configure the slice paths.
2. Cut native DAPI into 2300×2300 XY tiles with 200-pixel overlap and write `vessel/cut_info.csv`.
3. Apply the No19 depth/intensity correction, nontissue masking, thin-vessel detection, large-structure masking and per-tile skeleton/graph construction.
4. Transform tile graphs into the shared slice grid and merge their endpoints.
5. Remove the retained seam-artifact class and export the cleaned graph and masks.
6. Export graph nodes and edges to CSV.

Outputs beneath `results/3D/<SLICE_ID>/vessel/merge_all/`:

| File | Meaning |
| --- | --- |
| `merged_all_labeled_clean.gml` | Cleaned slice-wide fine-vessel graph |
| `nodes.csv` | Node ID, `x,y,z`, radius, degree and source tile |
| `edges.csv` | Graph connectivity (`source,target`) |
| `merged_all_radius_clean.tif` | Fine-vessel radius volume |
| `merged_radius_plot_merged_clean.tif` | Fine-vessel and large-structure/cavity mask combination |

Per-tile masks/GML files and crop metadata remain under `vessel/` because graph merging reads them. A small number of processing-QC images remain; publication figures and the alternate intensity-volume reconstruction branches were removed. Other batch notebooks and the single-tile trial are absent from this release.

Node XY coordinates use the native DAPI grid downsampled by four; Z is unchanged. With the source acquisition calibration, this means 0.708 µm per XY coordinate and 0.7 µm per Z coordinate. Radius is in the downsampled graph-grid units. These are slice-local coordinates, not atlas or inter-slice reconstructed coordinates. Convert and transform cells and vessel nodes into one physical frame before downstream distances or niche analysis.

The earlier separate vessel-preparation notebook was removed: its inversion/downsampling would duplicate the retained batch's own preprocessing. No experimental data are included; see [Zenodo data availability](../../docs/DATA_AVAILABILITY.md).
