# VISMORE 2D sections

This release keeps one processing route for 2D sections. Each stage owns the inputs and outputs below; figure-production branches, alternative segmentation models and exploratory 3D notebooks have been removed. Start notebooks from inside the repository and use the same `RUN_ID` in every stage. The default `section_01` is a configuration identifier, not a bundled dataset.

No raw or example data are included. Final processed data will be distributed separately through Zenodo; the record URL/DOI should be added when available. A final-data deposit does not supply the raw-image or intermediate inputs required to rerun every upstream stage.

## Stage contracts

| Order | Entry points | Inputs | Outputs |
| --- | --- | --- | --- |
| 1 | [Image preprocessing](1_image_preprocess/README.md) | Raw image planes, cycle completion markers, tile geometry, external MATLAB tools | Registered stitched channel images |
| 2 | [Signal extraction and VISMORE decoding](2_signal_extraction_and_decoding/README.md) | Eight registered signal images; barcode panel and acceptance thresholds | Eight-channel intensity matrix; decoded coordinates and trusted RNA table |
| 3 | [Segmentation](3_segmentation/README.md) | Registered signal images and DAPI | Nuclear centroids, overlapping dual-channel tiles and Cellpose tile masks |
| Boundary | Global cytoplasm mask reconstruction | Local tile masks and tile-coordinate manifest | Globally reconciled 2D cell-label image; this code is still missing |
| 4 | [RNA assignment](4_rna_assignment/README.md) | Trusted RNA, global cell labels and nuclear centroids | Single-nucleus eligibility tables, assigned RNA and cell-by-gene counts |
| 5 | [Cell annotation](5_cell_annotation/README.md) | Cell-by-gene counts | Per-cell Leiden/fine-type table and annotated AnnData |

Working output paths are consistently `results/2D/<RUN_ID>/`. Raw input paths are `inputs/2D/raw_images/<RUN_ID>/`; neither dataset is shipped here. Only code writes output directories at runtime. Sample-specific thresholds and curated cell-type labels remain inherited from the source analysis and need review for a different section.

The stage-1 output names use acquisition-cycle labels, while stage 2 requires explicit before-/after-UV channel identities. Set `CHANNEL_FILES` at the top of the extractor and the matching `SIGNAL_FILES` in cytoplasm preparation. No cycle-to-UV correspondence is guessed. The global-mask boundary is also explicit: a set of tile-local labels is not an interchangeable substitute for a whole-section cell-ID image.

## Preserved scientific qualifications

- 2D weighted-Hamming rescue can retain certain explicit base mismatches, not only one unresolved `N`. The original decision rule is retained.
- The preprocessing source runs CIDRE but resizes focal stacks rather than its corrected output; the original branch and fixed 28 × 22 stitch geometry remain for review.
- The segmentation call requests `cyto3`, diameter 50, cell probability threshold -1, flow threshold 0 and channels `[0, 1]`. Confirm the historical model version/weights because installed Cellpose 4 ignores `model_type`.
- Source DBSCAN uses XY sampling 0.1625 µm, radius 6 µm, minimum 60 points, and excludes the seven highest-count genes plus the configured marker list. These executable settings, rather than stale comments, are retained.
- RNA assignment retains exactly-one-nucleus filtering and rounded YX mask lookup. Its removed nearest-nucleus alternative and annotation-dependent spatial projections do not participate in the final count matrix.

See the repository review/change manifest for the CYX tiling adapter, pandas compatibility fix and exact source-cell selections. Static checks do not establish full scientific reproduction.

The extraction script also preserves the source block-boundary logic: block positions are zero-based, but the border tests use 1 and the block count. Images smaller than the 500-pixel overlap can produce a zero block count. Validate the intended border retention on the target section before changing these source rules; they were not silently corrected during this main-workflow refactor.
