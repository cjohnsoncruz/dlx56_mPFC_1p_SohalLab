# Datasets for main Figures 1–6

The December 2026 revision uses **seven files in `data/`** for the plots below. The SVM notebook also uses **four score tables and one run record in `results/`**. These 12 files total 449 MB. To run the notebooks in order without skipping unrelated reads, include the extras below.

[Downloadable file inventory](main_figure_datasets.csv) · Paths start at the repository root. The CSV includes the notebook, read cell, purpose, size, Parquet row count and SHA-256 for each file. Cell numbers count all notebook cells from zero, including Markdown.

## Seven inputs in `data/`

| File | Main panels | Use |
|---|---|---|
| `2024_Dlx Inscopix_Task Performance.xlsx` | 1K–M | Per-mouse trials to criterion, genotype and treatment day. Joins to error types on Mouse ID. |
| `Inscopix Mice Rules and Error types by session.xlsx` | 1M | Perseverative errors by session. Merged before plotting all three behavior panels. |
| `13_4_WT_RS2.mat` | 1I | EXTRACT spatial weights of accepted, deduplicated cells for the example field of view. |
| `13_4_WT_RS2_spike_plot.mat` | 2A | Example calcium traces, time vector and event ticks. |
| `matlab-made_trial_timeseries_normalized_2026-01-31 17.parquet` | 2C–F, 5A–B, 6A–B | Trial activity and enrichment for heatmaps, cell fractions, t-SNE and ensemble overlap. Also loaded in SVM and autoencoder setup. |
| `Autoencoder_latent_space_21_Feb_2026_500Sample.parquet` | 5F–G, 6E–F | Latent coordinates and labels, 500 samples per comparison, ensemble and group. Also selects ensembles for the index plots. |
| `NN 1000 bootstrap_ DB index results_24_Jun_2025.parquet` | 5H, 6G | Davies–Bouldin index, 1,000 model runs per comparison, ensemble and group. |

**Autoencoder inputs.** Cell 8 loads the June 2025 table with 1,000 runs per comparison, ensemble and genotype-treatment group. Cell 9 assigns those scores to `score_df` for the Davies–Bouldin plots in 5H and 6G. The latent scatter plots use the February 2026 embeddings.

## SVM scores and run record

All five files below are in `results/figure_5_prep_mid_decoding figures_15_Feb_2026/`. The 1,000-run May 2025 tables in `data/` belong to the earlier analysis. The revision uses 10,000 runs and includes a label-permuted reference.

| File | Main panels | Use |
|---|---|---|
| `Decoder- Out of Distribution - run version record.csv` | 3B–C, 4B–C, 5C–D, 6C–D | Selects the latest run per decoding type. The loader reads the run_output_filename column. |
| `Decode (Out of Distrib) 10000 pseudopop post_outcome_activity 16_Feb_2026.parquet` | 3B–C, 4B–C | Cross-condition generalization scores and classification counts. |
| `Decode (LABEL PERMUTE- Out of Distrib) 10000 pseudopop post_outcome_activity 15_Feb_2026.parquet` | 3B–C, 4B–C | Label-permuted scores and counts for the null bands. |
| `Decode enrich_unit 10000 pseudopop post_outcome_activity 15_Feb_2026.parquet` | 5C, 6C | Within-condition SVM scores averaged over folds for each pseudopopulation. |
| `Timebin 12_window Decoding- 10000_bootstrap post_outcome_activity 15_Feb_2026.parquet` | 5D, 6D | Time-window SVM accuracy relative to outcome. |

## Additional files read by the notebooks

- **Run through the main panels in order** — include the 12 files above and these three extra reads (15 files, 452 MB total). The first is in `data/`. The last two are in the same February results folder as the main scores. The SVM loader automatically reads all selected decoding types.

| File | Main panels | Use |
|---|---|---|
| `Task Stage Trial count per Subject.csv` | — | Trial counts in the additional summary section before the example imaging panels. |
| `Decode (Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 22_Mar_2026.parquet` | — | Whole-population scores loaded automatically with the main decoder scores. |
| `Decode (PERMUTED Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 22_Mar_2026.parquet` | — | Whole-population label-permuted scores loaded automatically with the main decoder scores. |

- **Run all four notebooks through their final cells** — also include the four files below (19 files, 461 MB total). The SVM notebook switches to `results/figure_5_prep_mid_decoding figures_post_outcome_activity_25_Mar_2026/` in the later revision section. These files are only used there.

| File | Main panels | Use |
|---|---|---|
| `Decoder- Out of Distribution - run version record.csv` | — | Second run record for the revision analyses after the main plots. |
| `Decode (Activity Match CCGP) 1000 iter post_outcome_activity 25_Mar_2026.parquet` | — | Activity-matched CCGP for the later revision section. |
| `Decode (Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 25_Mar_2026.parquet` | — | Whole-population CCGP for the later revision section. |
| `Decode (PERMUTED Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 25_Mar_2026.parquet` | — | Whole-population label-permuted CCGP for the later revision section. |

## Where the main panels are saved

Panel letters follow *Full Revision Manuscript Text v5*, including the field of view in 1I and the traces in 2A. Some notebook headings and output folders retain earlier numbering. The links point to existing examples of the exported SVGs.

| Notebook in `code/` | Plot cells | Example SVGs by manuscript panel |
|---|---|---|
| [Revisions- Figure 1, 2 Plots v1.ipynb](Revisions-%20Figure%201%2C%202%20Plots%20v1.ipynb) | 10, 20, 24, 26 | [1K–M behavior](../results/fig_1/18_Jun_2026/IA_RS%20division_Dlx%20Inscopix%20Behavior%20by%20Genotype_18_Jun_2026.svg), [1I field of view](../results/fig_2/18_Jun_2026/Sample%20FOV_EXTRACT%20detected%20ROIs_18_Jun_2026.svg), [2A traces](../results/fig_1/18_Jun_2026/Cell%20subset-%20calcium%20trace%20example%20%28spike%20vs%20dff%29%2060sec_18_Jun_2026.svg) |
| [Revisions- Figure 2, 5-7, Sup Fig 1-2 Ensembles v2.ipynb](Revisions-%20Figure%202%2C%205-7%2C%20Sup%20Fig%201-2%20Ensembles%20v2.ipynb) | 54, 57, 60, 83, 87, 90–92 | [2C heatmap](../results/fig_2/12_Aug_2026/one_row_cell%20stage-activity%20sorted%20heatmap_12_Aug_2026.svg), [2D–E enrichment](../results/fig_2/12_Aug_2026/Figure%202F%20%26%20G-%20%23%20enriched%20stage%20%26%20%25%20enriched%20by%20stage_%20barplot_12_Aug_2026.svg), [2F t-SNE](../results/fig_2/12_Aug_2026/all%20summary%20TSNE-%20t-SNE%20ens%20mean%20act%20in%20task%20stage_12_Aug_2026.svg), [5A](../results/fig_5/12_Aug_2026/Ensemble%20cell%20overlap%20by%20geno%20for%20Early_IA_Error_Early_RS_Error_12_Aug_2026.svg), [5B](../results/fig_5/12_Aug_2026/Early_IA_Error_Early_RS_Error%20proportion%20overlap_12_Aug_2026.svg), [6A](../results/fig_6/12_Aug_2026/Ensemble%20cell%20overlap%20by%20geno%20for%20Early_IA_Correct_Early_RS_Correct_12_Aug_2026.svg), [6B](../results/fig_6/12_Aug_2026/Early_IA_Correct_Early_RS_Correct%20proportion%20overlap_12_Aug_2026.svg) |
| [Revisions- Fig 3-7 & Sup Fig 2 SVM v5_activity_match.ipynb](Revisions-%20Fig%203-7%20%26%20Sup%20Fig%202%20SVM%20v5_activity_match.ipynb) | 59, 71, 61, 73 | [3B](../results/fig_3/03_Jul_2026/null_CCGP-%20Train%20on%20IA%20trials%2C%20Test%20on%20RS%20trials_Early%20stage%20ens_%20_03_Jul_2026.svg), [3C](../results/fig_3/03_Jul_2026/null_CCG%20uni-class%20pred-%20Train%20IA%20test%20RS%20-%20Early_RS_Correct%20ensemble_03_Jul_2026.svg), [4B](../results/fig_4/03_Jul_2026/null%20CCGP%20%28early%20ens%29%20train_correct_test_error_03_Jul_2026.svg), [4C](../results/fig_4/03_Jul_2026/null_%20CCG%20uni-class%20pred-%20Train%20Correct%20test%20Error-%20Early_IA_Correct%20ensemble_03_Jul_2026.svg) |
| Same SVM notebook | 31, 34, 36, 39 | [5C](../results/fig_5/03_Jul_2026/5C_SVM%20classifier%20accuracy%20Early_IA_Error_v_Early_RS_Error%20by%20ensemble_03_Jul_2026.svg), [5D](../results/fig_5/03_Jul_2026/5D_Early%20RS%20Error%20ensemble%20time-based%20classification%20of%20Early%20IA%20Error%20v%20Early%20RS%20Error_03_Jul_2026.svg), [6C](../results/fig_6/03_Jul_2026/6C_SVM%20classifier%20accuracy%20Early_IA_Correct_v_Early_RS_Correct%20by%20ensemble_03_Jul_2026.svg), [6D](../results/fig_6/03_Jul_2026/6D_Early%20RS%20Correct%20ensemble%20time-based%20classification%20of%20Early%20IA%20Correct%20v%20Early%20RS%20Correct_03_Jul_2026.svg) |
| [Revisions- Figure 5-7 NN Figures v2.ipynb](Revisions-%20Figure%205-7%20NN%20Figures%20v2.ipynb) | 20, 22, 24, 13, 16, 18 | [5F–H error trials](../results/fig_5/26_May_2026/5_FGH_Combined_Latent_space_and_DB_index_Early_IA_Error_v_Early_RS_Error_26_May_2026.svg), [6E–G correct trials](../results/fig_6/26_May_2026/6_EFG_Combined_Latent_space_and_DB_index_Early_IA_Correct_v_Early_RS_Correct_26_May_2026.svg) |

## Reproduction notes

- These are the four revision plotting notebooks. `code/main.py` still lists older notebook names. The inventory starts from saved analysis tables, so it excludes raw preprocessing inputs, model weights and the separate `Canon Paper Notebooks/` workflow.
- On another machine, check `code/config.yaml`, the SVM notebook’s `run_record_loc` values and both records’ absolute `run_output_filename` paths. The February record also names an older, now-empty January subfolder in `run_dataset_used`. The plotting code uses this field as metadata. The current notebooks load the identically named trial file directly from `data/`. The historical file was unavailable for a byte comparison.
- Figure 1D–G reports Cho et al. (2020) behavior and synchrony. I found no corresponding plotting input in these notebooks. The list also excludes the histology image in 1H and diagrams assembled separately.
- I traced the file reads and save calls, checked the two run records against the saved notebook outputs, inspected the workbooks and MATLAB structures, and read every listed Parquet file in batches with PyArrow 18.1.0. I did not rerun the full notebooks or train models.
