# Rebuilding the main figure data

Run these commands from the repository root. To plot the existing results, follow the [saved dataset inventory](MAIN_FIGURE_DATASETS.md). To rebuild trial and model tables, use Python 3.10 and install `python -m pip install -r code/requirements-rebuild.txt`. This includes the plotting requirements, Excel reader and PyTorch. PyArrow 18.1.0 was used to read the historical Parquet files.

## Check paths without running analyses

```sh
python code/main.py --check
python code/main.py --check --full
python code/rebuild_trials.py --check
python code/rebuild_trials.py --legacy --check
python code/rebuild_trials.py --source objects --check
python code/rebuild_trials.py --source objects --legacy --check
python code/rebuild_trials.py --source exports --check
python code/rebuild_trials.py --source exports --legacy --check
```

The first two commands check the four revision notebooks, their stopping points and the latest scores selected by each decoder record. They expect 15 and 19 saved inputs respectively. Seven SVM files live in `data/SVM decoding results/Main figure decoding/`. Full runs also read four files from `data/SVM decoding results/Supplementary decoding/`. Use `git lfs pull` to retrieve the within-condition Parquet if the checkout contains a pointer. The remaining commands check alternative trial inputs independently. Each check reads paths or metadata only. Add `--verify` to a trial check to require the reference Parquet as well.

## Source files

Use the [file-by-file rebuild inventory](rebuild_datasets.csv) to select one route. The counts below include both the revision and legacy trial tables. They exclude the optional verification references.

| `rebuild_trials.py` option | CSV filter | Starting files | Fresh shuffles |
|---|---|---:|---|
| `--source objects` | `from_scratch=yes` | 35 | Yes |
| `--source objects-with-saved-enrichment` (default) | `saved_enrichment=yes` | 37 | No |
| `--source exports` | `matlab_exports=yes` | 3 | No |

To generate figures afterwards, also keep the five [plotting inputs](main_figure_datasets.csv) marked `after_main_rebuild=reuse`. The [inventory guide](MAIN_FIGURE_DATASETS.md#plotting-after-a-rebuild) explains how the regenerated files replace the saved results.

All 38 source files live under `data/Processed dataset regeneration inputs/`. Select the files for your route from these three folders. The earliest supported starting point is the session objects with spike rasters and frame labels. Extraction from microscope movies is outside this repository.

| Subfolder | File | Used by |
|---|---|---|
| `MATLAB session objects/` | `<session>_dataset_object.mat` for each of the 35 sessions in [config.yaml](config.yaml) | Both object modes, about 4.6 GB in all |
| `Saved enrichment results/` | `WT_CLNZ_complexTACO- neurons_activity by task phase_30-Jan-2026.xls` | Saved enrichment for the revision |
| `Saved enrichment results/` | `main_datasets_complexTACO- neurons_activity by task phase_10-Dec-2024.xls` | Saved enrichment for the legacy table |
| `MATLAB trial activity exports/` | `post_outcome_WT_CLNZ_neurons_trial activity timeseries data_30-Jan-2026_timeseries.csv` | Export mode for either trial table |

The session objects, January 2026 enrichment spreadsheet and trial CSV must be supplied separately from Git. See the [source inventory](rebuild_datasets.csv) for exact paths and checksums. The 171 files in `data/Supplementary analysis datasets/` support separate analyses. The optional legacy verification table stays in `data/Previous paper analysis datasets/`.

## Rebuild the two trial tables

By default the script extracts post-outcome spike trials from the session objects and reuses saved enrichment. This preserves the original ensemble membership and runs **zero shuffles**. It uses the subject list and source directory in the YAML. The exploratory dF/F setting and the v12 dF/F notebook do not select the paper spike data.

```sh
python code/rebuild_trials.py --output results/rebuilt_datasets/trial_timeseries/trials.parquet --verify
python code/rebuild_trials.py --legacy --output results/rebuilt_datasets/trial_timeseries/legacy.parquet --verify
```

Use new output paths. Omit `--verify` if the references are unavailable. The reference tables are `data/matlab-made_trial_timeseries_normalized_2026-01-31 17.parquet` and `data/Previous paper analysis datasets/Dlx56_Normalized Trial Calcium Timeseries_20_Jun_2025.parquet`. With saved enrichment, verification compares every column and the index exactly. The local rebuild matched both references (93,253 rows, 105 and 93 columns respectively).

- Add `--source exports` to use the MATLAB trial CSV in place of the 35 objects.
- Only use `--source objects` for a new enrichment analysis from the session objects alone. This recomputes circular shifts, 10,000 per cell by default or 1,000 with `--legacy`. Use `--shuffles` and `--seed` to change those settings. The default NumPy seed is 42. Different draws can change threshold crossings. In this mode verification covers the deterministic columns and index only.

## Rebuild model outputs

Each command requires a new output directory. The defaults are expensive. Use `--runs 1` for a small SVM or Davies–Bouldin test. Keep test directories separate from figure inputs.

```sh
python code/rebuild_models.py svm --trials results/rebuilt_datasets/trial_timeseries/trials.parquet --output results/rebuilt_datasets/svm/main
python code/rebuild_models.py embeddings --trials results/rebuilt_datasets/trial_timeseries/trials.parquet --output results/rebuilt_datasets/autoencoder/embeddings
python code/rebuild_models.py db_index --trials results/rebuilt_datasets/trial_timeseries/legacy.parquet --output results/rebuilt_datasets/autoencoder/db
```

- SVM uses the v9 decoder functions for within-distribution, generalization, label-permuted generalization and time-bin scores. It writes four Parquet files plus their CSV run record to the new output directory. The example uses `results/rebuilt_datasets/svm/main/` and leaves the saved SVM inputs under `data/` untouched. The default is 10,000 runs. The supplemental whole-population and activity-matching analyses are separate.
- The embeddings use the revision trials and 500 held-out projections per condition. The Davies–Bouldin analysis uses the older trials and 1,000 runs per condition. The 10,000-run autoencoder dataset is unused.
- The local PyTorch implementation adapts `autoencoder_training.ipynb` and `autoencoder_training_cloud_run_v2_streamline.ipynb` from `lightning_autoencoder` ([license](AUTOENCODER_LICENSE.txt)). It runs locally and tracks loss per fit. Training and resampling can change scores and latent coordinates. Use the saved tables for the published values.

See the [results layout](RESULTS.md) for the output folders. Each model command creates its own new subfolder.

## Select rebuilt results

In PowerShell, set the following variables for the current session. For interactive notebooks use absolute paths. Start a fresh shell to return to the saved results.

```powershell
$env:DLX_TRIALS = (Resolve-Path results/rebuilt_datasets/trial_timeseries/trials.parquet).Path
$env:DLX_EMBEDDINGS = (Resolve-Path results/rebuilt_datasets/autoencoder/embeddings/embeddings.parquet).Path
$env:DLX_DB_INDEX = (Resolve-Path results/rebuilt_datasets/autoencoder/db/db_index.parquet).Path
$env:DLX_DECODER_DIR = (Resolve-Path results/rebuilt_datasets/svm/main).Path
python code/main.py --check
```

The main-panel check now expects 13 files. The new decoder record omits two extra whole-population reads. The original behavioral workbooks, example MAT files and trial-count CSV are still required. Run `python code/main.py` to write figures and executed notebook copies in the usual results directories. Use the published inputs for `--full`, which includes later sections and a separate March decoder record.

## Scope of verification

Local checks covered the two trial tables, the export route for the revision, the deterministic columns of a fresh enrichment calculation, one iteration of each SVM and Davies–Bouldin condition, the embedding conditions and the four plotting notebooks' input cells. Full model repetitions, complete figure rendering and the standalone MATLAB workflow remain unverified.

Some optional historical inputs are absent locally. The corresponding branches accept `DLX_OCTOBER_INPUTS`, `DLX_JAN31_DECODER_DIR`, `DLX_DFF_DECODER_DIR` and `DLX_LEGACY_SINGLE_SUBJECT`. Those branches are outside the main-panel workflow.
