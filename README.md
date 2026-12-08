# VISMORE

Main workflows for VISMORE imaging, gene decoding and spatial analysis. **Section** refers to 2D tissue; **slice** refers to 3D tissue. Each stage has defined inputs and outputs. The notebooks retain the processing needed to produce those outputs and a small number of quality-control views.

## Workflows

| Stage | 2D sections | 3D slices |
| --- | --- | --- |
| 1 | [Image preprocessing](2D/1_image_preprocess/) | [Image preprocessing](3D/1_image_preprocess/) |
| 2 | [Signal extraction and VISMORE decoding](2D/2_signal_extraction_and_decoding/) | [Signal extraction and VISMORE decoding](3D/2_signal_extraction_and_decoding/) |
| 3 | [Segmentation](2D/3_segmentation/) | [Segmentation](3D/3_segmentation/) |
| 4 | [RNA assignment](2D/4_rna_assignment/) | [Vessel extraction](3D/4_vessel_extraction/) |
| 5 | [Cell annotation](2D/5_cell_annotation/) | [RNA assignment](3D/5_rna_assignment/) |
| 6 | — | [Cell annotation](3D/6_cell_annotation/) |
| 7 | — | [Spatial niches](3D/7_niche/) |

Segmentation and vessel extraction can run independently once their images are available. RNA assignment combines decoded RNA coordinates with segmentation masks. Cell annotation consumes the resulting expression matrix. Niche analysis additionally requires cells and vascular information in compatible spatial coordinates. See the [2D guide](2D/README.md), [3D guide](3D/README.md) and [input/output contracts](docs/INPUT_OUTPUT.md) for exact file handoffs.

## Installation and execution

Use the [stage-specific environments](docs/ENVIRONMENTS.md). The default environment is for downstream analysis:

```bash
conda env create -f environment.yml
conda activate vismore-analysis
jupyter lab
```

Start Jupyter inside this repository and keep `.vismore-root`. Set the paths and dataset parameters in the first configuration cell of each notebook, then follow its documented order using a fresh kernel. Paths resolve relative to this repository. Source-specific thresholds and annotation mappings need the corresponding input metadata.

## Data availability

**This release contains code only. No raw images, example datasets or final experimental data are bundled.** Final processed data will be distributed through Zenodo; the record URL/DOI will be added when available. See [DATA_AVAILABILITY.md](docs/DATA_AVAILABILITY.md) for how final data relate to the stages.

The code may refer to local `inputs/`, `data/` and `results/` paths. These are user-configured working locations and are not supplied dataset folders.

## Validation and provenance

Run the static repository checks with:

```bash
python -m pip install nbformat ipython
python scripts/validate_repository.py
```

These checks do not execute the scientific workflow. The [validation report](docs/VALIDATION.json), [revision record](docs/REVISION_NOTES_ZH.md) and [source manifest](docs/SOURCE_MANIFEST.csv) record this release's checks, retained functions and removals. Historical experiments and alternative plotting branches remain in the previous local version, outside this release.

## License

[MIT License](LICENSE), copyright 2026 Tianyi Chang. External software, model weights and datasets retain their own terms; see [third-party notes](docs/THIRD_PARTY.md).
