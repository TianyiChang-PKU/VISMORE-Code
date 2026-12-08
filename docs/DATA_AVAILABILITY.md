# Data availability

This repository is a code-only release. It contains no example dataset, raw microscopy images or final experimental measurements.

Final processed VISMORE data will be deposited on **Zenodo**. The record URL and DOI have not been supplied for this revision and are therefore not guessed here. The data license will be specified with the Zenodo record; the MIT code license does not set the license of the deposited data.

## Using final data

Start at the stage supported by the files in the Zenodo record. For example, a cell-by-gene matrix can support cell annotation when matching metadata and annotation rules are available. Annotated cell coordinates can support niche analysis when the required coordinate calibration, neighborhood features and module-specific mappings are also available.

Final processed data do not replace raw images, registration transforms, model weights or other intermediate inputs required to rerun upstream image processing. Each stage's README identifies its prerequisites. Do not assume that downloading final data alone enables every upstream notebook.

No data directory is included in this release. Configure local input locations in the first notebook cell or script header. Repository-relative paths beginning with `inputs/`, `data/` or `results/` are working-location conventions; create/populate them only for the stages being run. Generated files are excluded from Git.
