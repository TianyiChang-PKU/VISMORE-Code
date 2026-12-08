# Environments

Use separate environments for downstream analysis, legacy Cellpose segmentation, and image preprocessing. Do not upgrade the author's working environment in place.

## Downstream analysis

From the repository root:

```bash
conda env create -f environment.yml
conda activate vismore-analysis
python -m ipykernel install --user --name vismore-analysis --display-name "VISMORE analysis"
jupyter lab
```

`requirements/analysis.txt` records the retained main-workflow dependencies observed in the author's local `cellpose_env` on 2026-11-16 (Python 3.11.14). `environments/cellpose_env-observed-2026-11-16.json` and `.txt` record all installed distribution versions. These are current inventories, not proof of the exact environment used for the published results, and not cross-platform lockfiles. The inventory excludes machine-specific install locations.

## Legacy cyto3 segmentation

```bash
conda create -n vismore-cyto3 python=3.11 pip
conda activate vismore-cyto3
python -m pip install -r requirements/segmentation.txt
python -m ipykernel install --user --name vismore-cyto3 --display-name "VISMORE cyto3"
```

The source notebooks use `models.CellposeModel(model_type='cyto3')`. The inspected local environment currently contains **Cellpose 4.0.8**. Its installed `models.py` explicitly ignores `model_type` and defaults `pretrained_model` to `cpsam`, so the same source call can use a different model without changing the notebook text. The proposed environment pins Cellpose 3.1.1.1 to honor the requested legacy model, but it has not been validated on source images and does not prove which weights produced historical masks. Confirm the original software version and model weights. The upstream [v3 API](https://cellpose.readthedocs.io/en/v3.1.1.1/api.html) and [v4 migration notes](https://cellpose.readthedocs.io/en/latest/settings.html) provide the version context. Configure PyTorch and GPU support for the target machine using the [official PyTorch installer](https://pytorch.org/get-started/locally/). Model weights are external assets.

## Image preprocessing

```bash
conda create -n vismore-imaging python=3.11 pip
conda activate vismore-imaging
python -m pip install -r requirements/imaging.txt
python -m ipykernel install --user --name vismore-imaging --display-name "VISMORE imaging"
```

The original image-preprocessing environment is on another computer. This dependency list is inferred from imports, with conservative compatibility constraints; installation and full processing were not verified. Obtain the original machine's `conda env export --no-builds` and `python -m pip freeze` to record the preprocessing environment separately.

Depending on the selected stage, external tools include MATLAB and its matching Python Engine, focal stacking, CIDRE, MIST, Fiji/ImageJ stitching, and Imaris conversion. Python packages alone do not supply these tools or their licenses. See the stage READMEs for configured external paths. Fiji-generated tile coordinates and saved registration transforms are required inputs at the documented boundaries.

Do not combine the three requirements files into one environment without resolving their constraints. CPU/GPU availability, peak memory, and runtime depend on image size; no runtime or memory benchmark is claimed here.

## Code-only release

No example or experimental data accompany this version. Final processed data will be distributed through Zenodo; consult [data availability](DATA_AVAILABILITY.md). Static checks can run without data. Running a scientific stage requires the inputs listed in its README.

The retained segmentation entry points explicitly require Cellpose major version 3 before creating the model. This prevents version 4 from silently selecting a different model. Use the dedicated environment above; the observed local `cellpose_env` inventory is not the segmentation environment for these entry points.

Dependencies used only by removed branches (BBKNN, Plotly, pyCirclize, Seaborn and direct PyYAML imports) were removed from the stage requirement lists. The complete observed environment inventory is retained as a historical record. This selection has not been tested through a fresh installation.
