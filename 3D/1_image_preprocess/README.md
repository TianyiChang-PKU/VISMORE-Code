# 3D slice image preprocessing

Run notebooks 01–06 in order, with the explicit Fiji stitching step between 05 and 06. Set the same `SLICE_ID` in each first cell. `WORK_DIR` is `results/3D/<SLICE_ID>` and raw inputs are configured under `data/3D/<SLICE_ID>/raw_image`. No data directory is included in this release.

| Notebook | Input | Output under WORK_DIR |
| --- | --- | --- |
| `01_split_ims.ipynb` | Two-round IMS acquisitions matching the configured filename globs and `(Stage N of M)` metadata | `split_tif/cyc_<round>_<channel>/Stage_N.tif` |
| `02_shading_correction.ipynb` | All nine split channel folders, including round-2 DAPI | `Background_corrected/<channel>/Stage_N.tif` and the shared illumination-field image |
| `03_resample_xyz.ipynb` | Background-corrected tiles | `Z_corrected/` for round 2, then `Resampled/<channel>/Stage_N.tif` for all nine channels |
| `04_register_two_levels.ipynb` | All resampled channels on compatible grids | Seven moving-channel `_registered` folders beneath `Resampled/`; round-2 Cy5 is fixed, DAPI shares its acquisition frame |
| `05_prepare_fiji_inputs.ipynb` | The seven registered folders plus the two reference folders | `stitching_input/<channel>/Tile_NN.tif` |
| **Fiji stitching** | Nine tile sets and acquisition tile positions | Supply `stitched/cyc_<round>_<channel>_stitched.tif` for all nine channels |
| `06_register_bspline.ipynb` | Those nine stitched ZYX volumes, sharing one shape/frame | `B-spline/aligned_tiles/<channel>_tiles/tile_NNNN.tif`, shared `cut_info.csv`, transforms, and `registered_stitched/<channel>_stitched.tif` |

Round 1 channel order in the IMS export is Cy5, TxRed, Cy3, FAM. Round 2 is DAPI, Cy5, TxRed, Cy3, FAM. Confirm this against the acquisition metadata. The first cell exposes the IMS globs; TIFF users can start at stage 02 after supplying the documented split-channel structure.

The Z-resampling function retains the source setting: expand by three planes and discard the first three. The XY targets retain the source calibration (Cy3 2045, FAM 2044, TxRed 2047, DAPI 2043 for a native 2048-pixel tile; Cy5 unchanged). Z-corrected round-2 images now feed XY correction through separate directories, avoiding the original `_resize` overwrite. The two-level registration now processes all seven required moving channels using the retained algorithm, rather than the source's two-channel selected subset. These path/execution-scope fixes should be checked against the intended acquisition calibration.

Fiji must use one shared DAPI-derived tile configuration for every channel. This repository does not include the microscope tile-position metadata or a completed Fiji transform. The Python notebook prepares filenames; it does not infer physical tile positions.

B-spline registration retains the full-tile implementation (1050-pixel tiles, 50-pixel overlap, source optimizer/grid settings, and untransformed first/last ten planes). It starts at tile zero and applies the stored Cy5 transforms to all round-1 channels. Round-2 channels remain fixed. Cropped, resume-only and restoration alternatives were removed. Missing transforms fail explicitly; aligned-volume reconstruction uses the original tile overwrite rule in overlaps and crops padding back to the recorded native shape.

Stages 2–5 consume the aligned tiles or reconstructed volumes. No final-data or example-data assets are bundled; see [data availability](../../docs/DATA_AVAILABILITY.md).
