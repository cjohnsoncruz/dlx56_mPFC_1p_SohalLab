# Results layout

Saved plotting inputs remain in [data](../data/). Use [results_paths.py](results_paths.py) for new outputs. Paths below start at the repository root. Git ignores generated results except for the placeholder.

| Output | Directory |
|---|---|
| Main panels | `results/figures/main/fig_N/<date>/` |
| Supplements | `results/figures/supplementary/supp_fig_N/<date>/` |
| Reviewer figures | `results/figures/reviewer_responses/revision_fig_N/<date>/` |
| Second copies grouped by date | `results/figures/date_sorted_figures/<date>/` |
| Individual test CSVs and text | `results/statistical_analysis/individual_tests/` |
| Consolidated CSVs and Excel workbooks | `results/statistical_analysis/consolidated_figure_tables/` |
| Ensemble runs | `results/preprocessing/ensemble_detection/` with `spike_activity/`, `dff_activity/` and `permutation_controls/` |
| Session processing | `results/preprocessing/` with `trial_timeseries/`, `shuffles/`, `enrichment/`, `diagnostics/` and `umap/` |
| Decoder runs, comparisons and autoencoders | `results/classification/` with `svm_decoding/`, `ccgp_comparisons/` and `autoencoder/` |
| New main-panel datasets | `results/rebuilt_datasets/` with `trial_timeseries/`, `svm/` and `autoencoder/`. See [rebuild commands](REBUILD.md). |
| Runner outputs | `results/executed_notebooks/` |
| Run and shuffle logs | `results/run_logs/` |

The local migration inventory at `results/run_logs/results_inventory.csv` maps all 8,379 original files to their new paths. It records byte sizes at migration time and flags metadata files whose paths were updated. It excludes the inventory itself and future runs.

Existing run names and both figure collections are preserved. The figure helper uses YYYY-MM-DD folders for new plots. New decoder and ensemble run folders include the time. The filenames retain the date conventions used by downstream readers.

The two decoder records in `data/SVM decoding results/` and historical decoder CSVs use paths relative to the repository root. Use `notebook_setup.recorded_path` when reading them. Run and shuffle logs retain their original absolute path format. The shuffle loader resolves the portion below `results/` in the current checkout.

## Archived comparisons

Two historical inputs were absent before the move. The December 7 entry in the shuffle log identifies a 5,000-shuffle dF/F run. The separate 10,000-shuffle run has its own record. The comparison notebooks keep these protocols distinct.

| Optional setting | Original input |
|---|---|
| `DLX_DEC07_DFF_5000` | Directory containing `shuffled_dfs_5000_per_subject/` and `dff_postoutcome_python_ensembles_5000_shuff_07-Dec-2025_.parquet` |
| `DLX_DEC04_TRIALS` | File `python-made_trial_timeseries_raster_2025-12-04 15.parquet` |

The settings accept absolute paths to the original inputs if available. These comparisons are independent of the four revision plotting notebooks. Historical logs, model weights and diagnostic files in `results/` are local artifacts and are outside the Git checkout.
