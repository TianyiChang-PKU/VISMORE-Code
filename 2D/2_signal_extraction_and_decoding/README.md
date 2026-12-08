# 2. Signal extraction and VISMORE gene decoding

Run `01_extract_signals.py`, then `02_decode_genes.ipynb`. Both use `results/2D/<RUN_ID>/`.

| Code | Input | Output |
| --- | --- | --- |
| `01_extract_signals.py` | Eight YX signal images in `stitched/`, selected by the explicit `CHANNEL_FILES` mapping | `readout/tmp/intensity_all.csv` and working detection/intensity intermediates |
| `02_decode_genes.ipynb` | Intensity table; `readout/barcode_table_255.csv`, `barcode_table_threshold_0410.csv` and `barcode_table.csv` | `mapped_genes_vismore.csv`, `mapped_genes_with_trust_labels.csv`, `mapped_genes_trusted_only.csv` plus intermediate decoding tables, all in `readout/` |

`CHANNEL_FILES` keys describe the four optical channels before and after UV; map their values to actual stitched filenames. Apply the same identity mapping in the segmentation preparation notebook. The decoder expects `Y`, `X`, `Channel` and `R_1`, `Ye_1`, `G_1`, `B_1`, `R_2`, `Ye_2`, `G_2`, `B_2` columns and the extractor's CSV index. Barcode tables use the original `barcode`, `Gene` and `threshold` schema. The final trusted table uses lowercase `y`, `x`, `Gene` and trust/cluster fields.

The decoder retains crosstalk correction, scaling, threshold base calls, reference vectors, projection scores, weighted-Hamming acceptance, the Gal-specific rule, per-gene deduplication and DBSCAN trust filtering. Barcode score tuning, image spot dumps, gene-count figures and alternate final exports are removed. One intensity-ratio histogram remains for quick inspection.

Scientific settings remain inherited from the source: rescue is broader than one `N`; DBSCAN uses 0.1625 µm/pixel, eps=6 µm, min_samples=60 and the original excluded-gene selection. The cluster join uses coordinates as in the source; duplicate coordinates across genes can multiply join rows and should be checked on the target data. `support/remove_duplicate_vismore_reads.py` uses radius 2 in its input units and was recovered from the supplied extraction function, not from the missing historical helper module.

No raw or example dataset is bundled. Final processed data will be deposited separately on Zenodo; raw inputs and barcode calibration still remain necessary to rerun this stage.

The extraction script also preserves the source block-boundary logic: block positions are zero-based, but the border tests use 1 and the block count. Images smaller than the 500-pixel overlap can produce a zero block count. Validate the intended border retention on the target section before changing these source rules; they were not silently corrected during this main-workflow refactor.
