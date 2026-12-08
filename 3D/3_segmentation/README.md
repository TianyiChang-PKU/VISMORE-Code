# 3D slice cell segmentation

This stage produces a full cell-ID mask. Run the two notebooks in order with the same `SLICE_ID` as image preprocessing.

| Notebook | Input | Output under `results/3D/<SLICE_ID>/registered_stitched/` |
| --- | --- | --- |
| `01_prepare_cellpose_tiles.ipynb` | Eight aligned signal volumes plus `cyc_2_DAPI_stitched.tif`, all ZYX and the same shape | Per-channel 800×800 XY tiles with 200-pixel overlap; filtered cytoplasm tiles; paired `dual_channel_3d_tiles/` and original-grid crop metadata |
| `02_segment_cells.ipynb` | Paired tiles and `cyc_2_DAPI_stitched_tiles/cyc_2_DAPI_stitched_cut_info.csv` | Tile masks in `cellpose_masks_dual_channel/`, then globally reconciled `full_stitched_3d.tif` |

The paired array axes are **CZYX**, channels `[cytoplasm, DAPI]`. XY is downsampled by two exactly once during pairing; Z is unchanged. The selected batch does not downsample it again. The retained cyto3 settings include diameter 50, channels `[1,2]`, cell probability −1, flow threshold 0, anisotropy 1, 3D mode and minimum size 120. Confirm these source parameters and actual model weights for the intended data. Cellpose 4 ignores the legacy `model_type` request; this notebook requires Cellpose 3 rather than silently selecting a different model.

Mask stitching retains the mutually best overlap-matching algorithm. Its tile stride, overlap and seam crop match the 800/200 preparation settings. Background is label zero; other labels identify cells across tiles. The full mask retains the padded field dimensions.

Single-tile experiments, alternate sample presets and duplicate centroid/volume exports were removed. **Stage 5** measures centroids and writes counts from this mask, so this stage does not independently report a conflicting physical cell volume.

At the source calibration, the mask grid has XY spacing 0.354 µm and Z spacing 0.7 µm. Stage 5 maps native RNA XY coordinates into the mask by dividing by two. No images or model weights are bundled; see [data availability](../../docs/DATA_AVAILABILITY.md).
