"""Shared paths for outputs. Published inputs are kept separately under data/."""
from datetime import datetime
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

FIGURES = RESULTS / "figures"
MAIN_FIGURES = FIGURES / "main"
SUPPLEMENTARY_FIGURES = FIGURES / "supplementary"
REVIEWER_FIGURES = FIGURES / "reviewer_responses"
DATE_SORTED = FIGURES / "date_sorted_figures"

STATISTICS = RESULTS / "statistical_analysis"
TESTS = STATISTICS / "individual_tests"
TABLES = STATISTICS / "consolidated_figure_tables"

PREPROCESSING = RESULTS / "preprocessing"
TRIALS = PREPROCESSING / "trial_timeseries"
DIAGNOSTICS = PREPROCESSING / "diagnostics"
ENSEMBLES = PREPROCESSING / "ensemble_detection"
SPIKES = ENSEMBLES / "spike_activity"
DFF = ENSEMBLES / "dff_activity"
PERMUTATIONS = ENSEMBLES / "permutation_controls"

CLASSIFICATION = RESULTS / "classification"
SVM = CLASSIFICATION / "svm_decoding"
CCGP = CLASSIFICATION / "ccgp_comparisons"
AUTOENCODER = CLASSIFICATION / "autoencoder"

REBUILT = RESULTS / "rebuilt_datasets"
EXECUTED = RESULTS / "executed_notebooks"
LOGS = RESULTS / "run_logs"


def io_path(path):
    """Allow long Windows paths, including folders used to look up long filenames."""
    path = Path(path)
    if os.name != "nt" or str(path).startswith("\\\\?\\"):
        return path
    absolute = os.path.abspath(path)
    if absolute.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + absolute[2:])
    return Path("\\\\?\\" + absolute)


def ensure(folder):
    folder = Path(folder)
    io_path(folder).mkdir(parents=True, exist_ok=True)
    return folder


def setup_preprocessing(results):
    """Create output parents for a fresh clone or a custom config.yaml root."""
    for name in ("raw_data", "shuffles", "enrichment", "trial_timeseries", "umap", "diagnostics"):
        ensure(Path(results) / "preprocessing" / name)
    ensure(Path(results) / "run_logs")


def ensemble_dir(results, data_type):
    if "permute" in data_type:
        group = "permutation_controls"
    elif "dff" in data_type:
        group = "dff_activity"
    else:
        group = "spike_activity"
    return Path(results) / "preprocessing" / "ensemble_detection" / group


def run_stamp():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


def shuffle_folder(value, results=RESULTS):
    """Resolve a recorded shuffle directory in the current checkout."""
    recorded = str(value).replace("\\", "/")
    if "/results/" in recorded:
        recorded = recorded.rsplit("/results/", 1)[1]
    return io_path(Path(results) / recorded.removeprefix("results/"))


def december_dff_run():
    """Optional archived 5,000-shuffle comparison, distinct from the 10,000 run."""
    default = DFF / "dff_baseline_zscore_norm_ensemble_detection_07-Dec-2025_5000 shuffles"
    return io_path(os.getenv("DLX_DEC07_DFF_5000") or default)


def december_trials():
    """Reference used by the archived December comparison notebooks."""
    default = TRIALS / "python-made_trial_timeseries_raster_2025-12-04 15.parquet"
    return io_path(os.getenv("DLX_DEC04_TRIALS") or default)
