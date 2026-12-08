# 3. Segmentation of 2D sections

Nuclear centroid extraction and cytoplasm segmentation are complementary branches used by stage 4's single-nucleus filter. They do not generate cell-type annotations.

| Code | Input | Output |
| --- | --- | --- |
| `nuclei/segment_nuclei.py` | `stitched/cyc_1_DAPI.tif` | `segmented/centroids_all.csv`, headerless `(Y, X)` coordinates |
| `cytoplasm/01_prepare_cytoplasm_tiles.ipynb` | Eight registered YX signal images selected by `SIGNAL_FILES`, plus `DAPI_PATH` | `segmented/cytoplasm/cytoplasm_filtered.tif`, CYX dual-channel image, `dual_channel_tiles/`, `tile_coordinates.csv` |
| `cytoplasm/02_segment_cellpose.ipynb` | CYX two-channel tiles | `segmented/cytoplasm/masks/mask_row*_col*.tif` and batch summary |

All paths share `results/2D/<RUN_ID>/`. The 2D preparation notebook now uses the source's actual 2D Gaussian smoothing (sigma 1), channel average and 5 × 5 median filter, followed by DAPI stacking. An explicit CYX adapter crops 800 × 800 tiles with 200-pixel overlap and pads bottom/right edges to the original complete-tile rule. The coordinate manifest records row/column, extents and original image size. This replaces the unrelated 3D/vessel preparation previously stored in the 2D folder.

Only one Cellpose batch remains: `CellposeModel(model_type='cyto3')`, diameter 50, cell probability threshold -1, flow threshold 0, `channels=[0,1]`. Alternative nuclear/model demos, parameter sweeps and selected-tile reprocessing were removed. Each mask has tile-local IDs. **Global mask reconstruction and label reconciliation are not supplied:** stage 4 requires the independently prepared `stitched/full_stitched_62rows_corrected.tif` in the same YX frame. Do not directly stitch tile-local IDs without resolving overlaps and cropping padding.

Nuclear morphology and centroid deduplication retain source thresholds. The previous uint16 temporary-mask fix is retained. Large nuclear diagnostic TIFF blocks were removed because the contract only requires centroid coordinates.

The CYX adapter was checked with temporary synthetic arrays covering a small image, exactly one tile, and a multi-tile image. TIFF axes, zero padding, CSV extents and complete overlap coverage were verified. A stubbed Cellpose call verified filenames and the batch interface; no real segmentation inference was run, and no test dataset is included.

Before model construction, the batch checks that the installed Cellpose major version is 3. Other versions stop with a clear error, preventing Cellpose 4 from ignoring the `cyto3` request and silently running its default SAM model. Use the separate environment specified in `requirements/segmentation.txt`; this guard does not change model parameters.
