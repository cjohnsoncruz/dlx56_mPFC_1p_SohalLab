# Datasets for main Figures 1–6

**To generate figures from saved results, use the [15 plotting inputs](main_figure_datasets.csv)** marked `read_through_main_panels=yes`. **To regenerate the processed data from scratch, use the [35 session objects](rebuild_datasets.csv)** marked `from_scratch=yes`. The two workflows overlap only when you go on to plot the rebuilt results.

| Goal | Files to supply | What the workflow does |
|---|---:|---|
| Plot the main panels from saved results | 15 | Reads saved trial and model results, two workbooks, two example MAT files and a trial-count CSV. |
| Rebuild both trial tables and model results from scratch | 35 | Uses session rasters and frame labels. Recomputes enrichment with fresh shuffles. |
| Rebuild with the original enrichment (default) | 37 | Uses the same 35 sessions plus two enrichment spreadsheets. Skips shuffling. |
| Rebuild from MATLAB exports | 3 | Uses one trial CSV and the two enrichment spreadsheets. Skips session extraction and shuffling. |

Choose one rebuild route. **To plot afterwards, add five unchanged files** to that route. A complete run from scratch through the main panels therefore starts with **40 files**. See [how rebuilt tables feed the notebooks](#plotting-after-a-rebuild) and the [rebuild commands](REBUILD.md).

## Plotting from saved results

Twelve files supply the plots or select their inputs. The notebooks also read a trial-count CSV and two whole-population score tables before the main plots finish.

All saved inputs are under `data/`. The SVM columns count both the score tables and their CSV run records.

| Coverage | Directly in `data/` | Main figure decoding | Supplementary decoding | Total files | Size |
|---|---:|---:|---:|---:|---:|
| Main plot inputs and run record | 7 | 5 | 0 | **12** | 449.1 MB |
| Run in order through the main panels | 8 | 7 | 0 | **15** | 452.0 MB |
| Run all four plotting notebooks to the end | 8 | 7 | 4 | **19** | 461.0 MB |

All 19 files were present locally on December 16, 2026. The rows are cumulative. Sizes use decimal MB.

**Getting the saved inputs**

The repository rules allow 16 files in regular Git and one in Git LFS. Install Git LFS and run `git lfs pull` for the 196 MB within-condition score table. Supply the January 2026 trial table and February 2026 latent embeddings separately. The [rebuild guide](REBUILD.md) describes how to generate new results.

[CSV inventory](main_figure_datasets.csv) · Filter `storage` to `external` for the two separately supplied files. The storage column reflects the repository rules. The `in_git_commit` column is a historical snapshot at `e1463c1`, before the 11 SVM inputs were moved. Filter `main_plot_input` or `read_through_main_panels` to `yes` for the first or second row above. Paths start at the repository root. Cell numbers start at zero and include Markdown. The CSV records local byte sizes, Parquet row counts and SHA-256 checksums.

### Seven direct inputs at the top level of `data/`

| File | Main panels | Storage | Use |
|---|---|---|---|
| `2024_Dlx Inscopix_Task Performance.xlsx` | 1K–M | Git | Per-mouse trials to criterion, genotype and treatment day. Joins to error types on Mouse ID. |
| `Inscopix Mice Rules and Error types by session.xlsx` | 1M | Git | Perseverative errors by session. Merged before plotting all three behavior panels. |
| `13_4_WT_RS2.mat` | 1I | Git | EXTRACT spatial weights of accepted, deduplicated cells for the example field of view. |
| `13_4_WT_RS2_spike_plot.mat` | 2A | Git | Example calcium traces, time vector and event ticks. |
| `matlab-made_trial_timeseries_normalized_2026-01-31 17.parquet` | 2C–F, 5A–B, 6A–B | external | Trial activity and enrichment for heatmaps, cell fractions, t-SNE and ensemble overlap. Also loaded in SVM and autoencoder setup. |
| `Autoencoder_latent_space_21_Feb_2026_500Sample.parquet` | 5F–G, 6E–F | external | Latent coordinates and labels, 500 samples per comparison, ensemble and group. Also selects ensembles for the index plots. |
| `NN 1000 bootstrap_ DB index results_24_Jun_2025.parquet` | 5H, 6G | Git | Davies–Bouldin index, 1,000 model runs per comparison, ensemble and group. |

The autoencoder notebook uses only the 1,000-run bootstrap file. Cell 8 loads the June 2025 table with 1,000 runs per comparison, ensemble and genotype-treatment group. Cell 9 assigns those scores to `score_df` for the Davies–Bouldin plots in 5H and 6G. The latent scatter plots use the February 2026 embeddings.

### SVM scores and run record

All five files below are in `data/SVM decoding results/Main figure decoding/`. The 1,000-run May 2025 tables in `data/` belong to the earlier analysis. The revision uses 10,000 runs and includes a label-permuted reference.

| File | Main panels | Storage | Use |
|---|---|---|---|
| `Decoder- Out of Distribution - run version record.csv` | 3B–C, 4B–C, 5C–D, 6C–D | Git | Selects the latest run per decoding type. The loader reads the run_output_filename column. |
| `Decode (Out of Distrib) 10000 pseudopop post_outcome_activity 16_Feb_2026.parquet` | 3B–C, 4B–C | Git | Cross-condition generalization scores and classification counts. |
| `Decode (LABEL PERMUTE- Out of Distrib) 10000 pseudopop post_outcome_activity 15_Feb_2026.parquet` | 3B–C, 4B–C | Git | Label-permuted scores and counts for the null bands. |
| `Decode enrich_unit 10000 pseudopop post_outcome_activity 15_Feb_2026.parquet` | 5C, 6C | Git LFS | Within-condition SVM scores averaged over folds for each pseudopopulation. |
| `Timebin 12_window Decoding- 10000_bootstrap post_outcome_activity 15_Feb_2026.parquet` | 5D, 6D | Git | Time-window SVM accuracy relative to outcome. |

### Additional files read by the notebooks

- **Run through the main panels in order** — include the 12 files above and these three extra files (15 files, 452.0 MB total). The first is in `data/`. The last two are in `data/SVM decoding results/Main figure decoding/` alongside the main scores. The SVM loader automatically reads all selected decoding types.

| File | Main panels | Storage | Use |
|---|---|---|---|
| `Task Stage Trial count per Subject.csv` | — | Git | Trial counts in the additional summary section before the example imaging panels. |
| `Decode (Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 22_Mar_2026.parquet` | — | Git | Whole-population scores loaded automatically with the main decoder scores. |
| `Decode (PERMUTED Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 22_Mar_2026.parquet` | — | Git | Whole-population label-permuted scores loaded automatically with the main decoder scores. |

- **Run all four notebooks through their final cells** — also include the four files below (19 files, 461.0 MB total). The SVM notebook switches to `data/SVM decoding results/Supplementary decoding/` in the later revision section. These files are only used there.

| File | Main panels | Storage | Use |
|---|---|---|---|
| `Decoder- Out of Distribution - run version record.csv` | — | Git | Second run record for the revision analyses after the main plots. |
| `Decode (Activity Match CCGP) 1000 iter post_outcome_activity 25_Mar_2026.parquet` | — | Git | Activity-matched CCGP for the later revision section. |
| `Decode (Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 25_Mar_2026.parquet` | — | Git | Whole-population CCGP for the later revision section. |
| `Decode (PERMUTED Out of Distrib Whole Pop) 1000 pseudopop post_outcome_activity 25_Mar_2026.parquet` | — | Git | Whole-population label-permuted CCGP for the later revision section. |

## Regenerating the processed data

[Rebuild inventory](rebuild_datasets.csv) · All 38 source files are under `data/Processed dataset regeneration inputs/`, grouped into `MATLAB session objects/` (35 files), `Saved enrichment results/` (2 files) and `MATLAB trial activity exports/` (1 file). Filter one route column to `yes`. For a single trial table, also filter `revision_trials` or `legacy_trials` to `yes`. Paths are relative to the repository root. Sizes and SHA-256 checksums describe the local source files.

| Route column | Revision alone | Legacy alone | Both, counting shared files once | Combined size |
|---|---:|---:|---:|---:|
| `from_scratch` | 35 | 35 | 35 | 4.627 GB |
| `saved_enrichment` | 36 | 36 | 37 | 4.635 GB |
| `matlab_exports` | 2 | 2 | 3 | 176.5 MB |

The session objects are the earliest inputs supported by this repository. They contain spike rasters and frame labels already extracted from recordings. The two example MAT files for Figures 1I and 2A serve a different purpose.

- The **revision trial table** supplies the ensemble plots, the four SVM analyses and the autoencoder embeddings. The saved-enrichment routes use the January 2026 enrichment spreadsheet.
- The **legacy trial table** supplies the 1,000-run Davies–Bouldin analysis. Its saved enrichment comes from the December 2024 spreadsheet. The 10,000-run autoencoder dataset is unused in every route.
- The two saved trial Parquets are optional comparison targets for `--verify`. You can also train models directly from them. The rebuild creates both tables when starting from source data.

**Fresh checkout.** The 35 session objects, January enrichment spreadsheet and trial CSV are outside commit `9efbf4d`. The December spreadsheet was in `data/` at that commit and now lives in `data/Processed dataset regeneration inputs/Saved enrichment results/`. The column `path_in_9efbf4d` gives the former path where available. A blank means the file needs to be supplied separately for routes that use it.

[Files outside the saved figure run](data_excluded_from_main_figure_run.csv) · Of 231 files under the organized data subfolders, 38 are source files for at least one route, one is the saved legacy trial table, and 192 are outside these workflows. The 171 files in `data/Supplementary analysis datasets/` are outside the main rebuild.

## Plotting after a rebuild

The [plotting inventory](main_figure_datasets.csv) maps every saved file to its role in the rebuilt main-panel run. The `rebuilt_path` column follows the example paths in the [rebuild guide](REBUILD.md).

| `after_main_rebuild` | Files | How the main notebooks use them |
|---|---:|---|
| `reuse` | 5 | Keep both behavior workbooks, `13_4_WT_RS2.mat`, `13_4_WT_RS2_spike_plot.mat` and `Task Stage Trial count per Subject.csv`. All five are in Git. |
| `generated` | 8 | Read the new revision trial table, embeddings, Davies–Bouldin scores, four SVM score tables and their run record. |
| `unused` | 6 | The rebuilt SVM record omits two March 22 whole-population reads. Four March 25 files belong to later sections only. |

This gives **13 plotting inputs** after a rebuild. The generated legacy trial table is an intermediate for model training. The published score tables remain necessary to reproduce the exact published model values. Fresh shuffles and model fits can change results.

## Where the main panels are saved

Panel letters follow *Full Revision Manuscript Text v5*, including the field of view in 1I and the traces in 2A. Some notebook headings and output folders retain earlier numbering. The links point to existing examples of the exported SVGs.

| Notebook in `code/` | Plot cells | Example SVGs by manuscript panel |
|---|---|---|
| [Revisions- Figure 1, 2 Plots v1.ipynb](Revisions-%20Figure%201%2C%202%20Plots%20v1.ipynb) | 10, 20, 24, 26 | [1K–M behavior](../results/figures/main/fig_1/18_Jun_2026/IA_RS%20division_Dlx%20Inscopix%20Behavior%20by%20Genotype_18_Jun_2026.svg), [1I field of view](../results/figures/main/fig_2/18_Jun_2026/Sample%20FOV_EXTRACT%20detected%20ROIs_18_Jun_2026.svg), [2A traces](../results/figures/main/fig_1/18_Jun_2026/Cell%20subset-%20calcium%20trace%20example%20%28spike%20vs%20dff%29%2060sec_18_Jun_2026.svg) |
| [Revisions- Figure 2, 5-7, Sup Fig 1-2 Ensembles v2.ipynb](Revisions-%20Figure%202%2C%205-7%2C%20Sup%20Fig%201-2%20Ensembles%20v2.ipynb) | 54, 57, 60, 83, 87, 90–92 | [2C heatmap](../results/figures/main/fig_2/12_Aug_2026/one_row_cell%20stage-activity%20sorted%20heatmap_12_Aug_2026.svg), [2D–E enrichment](../results/figures/main/fig_2/12_Aug_2026/Figure%202F%20%26%20G-%20%23%20enriched%20stage%20%26%20%25%20enriched%20by%20stage_%20barplot_12_Aug_2026.svg), [2F t-SNE](../results/figures/main/fig_2/12_Aug_2026/all%20summary%20TSNE-%20t-SNE%20ens%20mean%20act%20in%20task%20stage_12_Aug_2026.svg), [5A](../results/figures/main/fig_5/12_Aug_2026/Ensemble%20cell%20overlap%20by%20geno%20for%20Early_IA_Error_Early_RS_Error_12_Aug_2026.svg), [5B](../results/figures/main/fig_5/12_Aug_2026/Early_IA_Error_Early_RS_Error%20proportion%20overlap_12_Aug_2026.svg), [6A](../results/figures/main/fig_6/12_Aug_2026/Ensemble%20cell%20overlap%20by%20geno%20for%20Early_IA_Correct_Early_RS_Correct_12_Aug_2026.svg), [6B](../results/figures/main/fig_6/12_Aug_2026/Early_IA_Correct_Early_RS_Correct%20proportion%20overlap_12_Aug_2026.svg) |
| [Revisions- Fig 3-7 & Sup Fig 2 SVM v5_activity_match.ipynb](Revisions-%20Fig%203-7%20%26%20Sup%20Fig%202%20SVM%20v5_activity_match.ipynb) | 59, 71, 61, 73 | [3B](../results/figures/main/fig_3/03_Jul_2026/null_CCGP-%20Train%20on%20IA%20trials%2C%20Test%20on%20RS%20trials_Early%20stage%20ens_%20_03_Jul_2026.svg), [3C](../results/figures/main/fig_3/03_Jul_2026/null_CCG%20uni-class%20pred-%20Train%20IA%20test%20RS%20-%20Early_RS_Correct%20ensemble_03_Jul_2026.svg), [4B](../results/figures/main/fig_4/03_Jul_2026/null%20CCGP%20%28early%20ens%29%20train_correct_test_error_03_Jul_2026.svg), [4C](../results/figures/main/fig_4/03_Jul_2026/null_%20CCG%20uni-class%20pred-%20Train%20Correct%20test%20Error-%20Early_IA_Correct%20ensemble_03_Jul_2026.svg) |
| Same SVM notebook | 31, 34, 36, 39 | [5C](../results/figures/main/fig_5/03_Jul_2026/5C_SVM%20classifier%20accuracy%20Early_IA_Error_v_Early_RS_Error%20by%20ensemble_03_Jul_2026.svg), [5D](../results/figures/main/fig_5/03_Jul_2026/5D_Early%20RS%20Error%20ensemble%20time-based%20classification%20of%20Early%20IA%20Error%20v%20Early%20RS%20Error_03_Jul_2026.svg), [6C](../results/figures/main/fig_6/03_Jul_2026/6C_SVM%20classifier%20accuracy%20Early_IA_Correct_v_Early_RS_Correct%20by%20ensemble_03_Jul_2026.svg), [6D](../results/figures/main/fig_6/03_Jul_2026/6D_Early%20RS%20Correct%20ensemble%20time-based%20classification%20of%20Early%20IA%20Correct%20v%20Early%20RS%20Correct_03_Jul_2026.svg) |
| [Revisions- Figure 5-7 NN Figures v2.ipynb](Revisions-%20Figure%205-7%20NN%20Figures%20v2.ipynb) | 20, 22, 24, 13, 16, 18 | [5F–H error trials](../results/figures/main/fig_5/26_May_2026/5_FGH_Combined_Latent_space_and_DB_index_Early_IA_Error_v_Early_RS_Error_26_May_2026.svg), [6E–G correct trials](../results/figures/main/fig_6/26_May_2026/6_EFG_Combined_Latent_space_and_DB_index_Early_IA_Correct_v_Early_RS_Correct_26_May_2026.svg) |

## Reproduction notes

- From the repository root, run `python code/main.py --check` to check the 15 saved inputs, or add `--full` for all 19. Remove `--check` to run the four revision notebooks. See the [rebuild guide](REBUILD.md) for source data, model training and how to select regenerated results.
- Both decoder CSVs use repository-relative paths. The notebooks read the latest scores beside each record. Prior scores and optional weights live under `results/classification/svm_decoding/`. The SHA-256 checksums for the two CSVs reflect the path changes. See the [results layout](RESULTS.md) for details.
- Figure 1D-G reports Cho et al. (2020) behavior and synchrony. The notebooks contain no corresponding plotting input. This inventory also excludes the histology image in 1H, separately assembled diagrams, reviewer-only workflows and the separate `Canon Paper Notebooks/` workflow.
- All 19 local checksums match the inventory. Verification included the input cells and save paths. Full notebook execution and figure rendering remain unverified.
