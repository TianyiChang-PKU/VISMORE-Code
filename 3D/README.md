# VISMORE 3D slice workflow

Use the numbered folders in order, with segmentation and vessel extraction as parallel consumers of the processed images. Within each folder, the README defines the notebook order and exact input/output files.

| Folder | Responsibility |
| --- | --- |
| [1_image_preprocess](1_image_preprocess/) | Convert, correct, register and stitch volumetric images. |
| [2_signal_extraction_and_decoding](2_signal_extraction_and_decoding/) | Detect signal spots, assemble intensity measurements and decode gene identities. |
| [3_segmentation](3_segmentation/) | Prepare cytoplasm/DAPI inputs, segment cells and export the global cell-label mask. |
| [4_vessel_extraction](4_vessel_extraction/) | Process one retained batch, producing vessel masks, graphs and coordinate exports. |
| [5_rna_assignment](5_rna_assignment/) | Assign RNA spots to cell IDs and produce counts, cell centroids and voxel volumes. |
| [6_cell_annotation](6_cell_annotation/) | Run the hierarchical cell classification and combine the final labels. |
| [7_niche](7_niche/) | Compute neighborhood composition, identify modules, annotate fine niches and combine their labels. |

The package uses **slice** for 3D tissue. Array axes and existing data-schema field names retain their technical meaning. Vascular analysis and niches require compatible physical coordinates; slice reconstruction, anatomical mapping and curated annotation inputs remain explicit input boundaries where they are not produced by the retained notebooks.

The repository supplies code only. Final processed data will be distributed through [Zenodo as described here](../docs/DATA_AVAILABILITY.md); no example data are included.
