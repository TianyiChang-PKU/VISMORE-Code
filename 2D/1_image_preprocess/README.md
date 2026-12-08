# 1. Image preprocessing for sections

| Code | Input | Output |
| --- | --- | --- |
| `01_scan_focal_stacks.py [RUN_ID]` | `inputs/2D/raw_images/<RUN_ID>/cyc_*/` containing raw TIFF z-planes and `finish.txt` | `results/2D/<RUN_ID>/focal_stacked/cyc_<cycle>_<channel>/FocalStack_<tile>.tif` |
| `02_process_after_stacking.py` | Focal stacks, `results/2D/<RUN_ID>/TileInfo.mat` and MATLAB components | Background-correction, resampling and registration intermediates plus stitched images in `stitched/` |

Set the same `RUN_ID` for both scripts and later stages. The first script retains its acquisition-completion polling behavior; the default wait interval is 300 seconds and timeout is 10800 seconds. It is not required when starting from already processed data.

Install MATLAB/its matching Python Engine and the external focal-stack, CIDRE and MIST implementations. Python wrappers live in `../support/lib/`; external implementations and licenses are not bundled. Expected locations are `external/fstack/fstack_write.m`, `external/CIDRE/` (including `cidre_silent.m`, `cidre.m`, support folders and minFunc components), and `external/MIST-MATLAB/` (including `stitch_silent.m` and `src/`).

Two original decisions need author verification: `resize_batch` consumes `focal_stacked` after CIDRE writes `background_corrected`; the stitch calls use 28 × 22 despite reading tile geometry. Those branches were not silently changed. The output channel names must be explicitly mapped to before-/after-UV identities in stage 2's `CHANNEL_FILES` configuration. This release no longer copies its own script into the dataset or deletes intermediate correction/resampling directories after running.
