"""
Centralized notebook setup for path robustness.
Usage in notebooks (first cell):
    # Optional: for live reloads
    %load_ext autoreload
    %autoreload 2
    import notebook_setup
    notebook_setup.setup()
This will:
- Add "Function .py Storage" to sys.path
- Add "Function .py Storage/plot_posthoc_test/src" to sys.path
"""
from __future__ import annotations
import os
import sys
from typing import Dict

def _add_path(path: str) -> bool:
    if os.path.isdir(path) and path not in sys.path:
        sys.path.append(path)
        return True
    return False

def setup() -> Dict[str, str]:
    """Add project-local paths to sys.path for robust imports.
    Returns a dict of important resolved paths for convenience/logging.
    """
    here = os.path.dirname(os.path.abspath(__file__))

    func_storage = os.path.join(here, 'Function .py Storage')
    plot_posthoc_src = os.path.join(func_storage, 'plot_posthoc_test', 'src')

    added_func = _add_path(func_storage)
    added_posthoc = _add_path(plot_posthoc_src)

    return {
        'repo_root': here,
        'function_py_storage': func_storage,
        'plot_posthoc_src': plot_posthoc_src,
        'added_function_py_storage': str(added_func),
        'added_plot_posthoc_src': str(added_posthoc),
    }

if __name__ == '__main__':
    info = setup()
    print('Notebook setup complete:')
    for k, v in info.items():
        print(f'  {k}: {v}')

# Local notebooks use the checkout containing this module. A result CSV may
# instead contain an absolute Windows path from the original workstation.
from pathlib import Path
import results_paths as paths

CODE = Path(__file__).resolve().parent
ROOT = CODE.parent
RESULTS = paths.RESULTS
SVM_ROOT = ROOT / "data" / "SVM decoding results"
SVM_MAIN = SVM_ROOT / "Main figure decoding"
SVM_SUPPLEMENTARY = SVM_ROOT / "Supplementary decoding"


def readable_path(path):
    """Support the nested MATLAB export filenames on Windows without registry edits."""
    path = Path(path)
    if os.name == "nt" and not str(path).startswith("\\\\?\\"):
        name = os.path.abspath(path)
        if len(name) >= 248:
            return Path("\\\\?\\UNC\\" + name[2:] if name.startswith("\\\\") else "\\\\?\\" + name)
    return path


def recorded_path(value, folder=None):
    """Rebase a recorded filename without rewriting the original run record."""
    parts = str(value).replace("\\", "/").split("/")
    if folder is not None:
        # Decoder scores live alongside their record, including regenerated runs.
        candidate = readable_path(Path(folder) / parts[-1])
        if candidate.is_file():
            return candidate
    for parent in ("data", "results"):
        if parent in parts:
            child = Path(*parts[parts.index(parent)+1:])
            candidate = readable_path(ROOT / parent / child)
            if candidate.exists():
                return candidate
            if parent == "data" and child.name == "matlab-made_trial_timeseries_normalized_2026-01-31 17.parquet":
                return ROOT / "data" / child.name
            if parent == "data" and child.name == "Dlx56_Normalized Trial Calcium Timeseries_20_Jun_2025.parquet":
                return ROOT / "data" / "Previous paper analysis datasets" / child.name
    return readable_path(value)


def input_path(variable, default):
    """Opt in to regenerated inputs without overwriting the paper's files."""
    return readable_path(os.environ.get(variable) or default)
