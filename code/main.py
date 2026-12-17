"""Run the revision plotting notebooks with the current Python interpreter."""
import argparse
import csv
from datetime import datetime, timedelta
import os
from pathlib import Path
import sys

from results_paths import EXECUTED
from notebook_setup import CODE, ROOT, SVM_ROOT, input_path, readable_path, recorded_path

NOTEBOOKS = {
    "Revisions- Figure 1, 2 Plots v1.ipynb": "### Supplement :",
    "Revisions- Figure 2, 5-7, Sup Fig 1-2 Ensembles v2.ipynb": "#### Figure 7A-",
    "Revisions- Fig 3-7 & Sup Fig 2 SVM v5_activity_match.ipynb": "#### Figure 4F + Null:",
    "Revisions- Figure 5-7 NN Figures v2.ipynb": "####  Figure 7H-",
}
MAIN_TYPES = {"in_distribution", "out_of_distribution", "out_of_distribution_label_permuted",
              "timebin_decoding"}


def run_time(row):
    # The February run record also has Excel-formatted minute:second values.
    end = row["run_end_time"].strip()
    if end[:4].isdigit() and end[4:5] == "-":
        return datetime.fromisoformat(end)
    minutes, seconds = end.split(":")
    return datetime.strptime(row["run_date"], "%d_%b_%Y") + timedelta(
        minutes=int(minutes), seconds=float(seconds))


def check_inputs(full=False):
    import nbformat
    paths = [CODE / name for name in NOTEBOOKS]
    for path, marker in zip(paths, NOTEBOOKS.values()):
        nb = nbformat.read(path, as_version=4)
        if not any(cell.source.strip().startswith(marker) for cell in nb.cells):
            raise ValueError(f"Could not find {marker} in {path}")
    with (CODE / "main_figure_datasets.csv").open(encoding="utf-8-sig") as f:
        entries = list(csv.DictReader(f))
    for entry in entries:
        if not full and entry["read_through_main_panels"] != "yes":
            continue
        path = ROOT / entry["repository_path"]
        if path.name.startswith("matlab-made"):
            path = input_path("DLX_TRIALS", path)
        elif path.name.startswith("NN 1000 "):
            path = input_path("DLX_DB_INDEX", path)
        elif path.name.startswith("Autoencoder_latent_space"):
            path = input_path("DLX_EMBEDDINGS", path)
        elif path.parent.parent == SVM_ROOT:
            # Resolve the same most recent rows read by the SVM notebook.
            if path.suffix != ".csv":
                continue
            main_record = entry["read_through_main_panels"] == "yes"
            if main_record:
                path = input_path("DLX_DECODER_DIR", path.parent) / path.name
            if path.is_file():
                with path.open(encoding="utf-8-sig") as f:
                    rows = list(csv.DictReader(f))
                latest = {}
                for row in rows:
                    kind = row["decoding_type"]
                    if kind not in latest or run_time(row) > run_time(latest[kind]):
                        latest[kind] = row
                if main_record and MAIN_TYPES - latest.keys():
                    raise ValueError(f"Incomplete run record {path}")
                selected = {recorded_path(row["run_output_filename"], path.parent)
                            for row in latest.values()}
                if not (main_record and os.getenv("DLX_DECODER_DIR")):
                    expected = {ROOT / e["repository_path"] for e in entries
                                if (ROOT / e["repository_path"]).parent == path.parent
                                and e["repository_path"].endswith(".parquet")}
                    if selected != {readable_path(p) for p in expected}:
                        raise ValueError(f"Latest runs in {path} differ from the inventory")
                paths.extend(selected)
        paths.append(path)
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        raise FileNotFoundError("Missing notebook inputs\n" + "\n".join(missing))
    for path in paths:
        if path.suffix == ".parquet" and path.stat().st_size < 1024:
            if path.read_bytes().startswith(b"version https://git-lfs.github.com/spec/"):
                raise ValueError(f"Git LFS pointer at {path}. Run git lfs pull before plotting.")
    print(f"Found {len(NOTEBOOKS)} revision notebooks and {len(paths)-len(NOTEBOOKS)} plotting inputs.")


def main():
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Include later revision and supplement cells")
    parser.add_argument("--check", action="store_true", help="Only verify paths")
    args = parser.parse_args()
    # The kernel changes directory to code/ after this preflight.
    for key in ("DLX_DECODER_DIR", "DLX_EMBEDDINGS", "DLX_DB_INDEX", "DLX_TRIALS"):
        if os.environ.get(key):
            os.environ[key] = str(Path(os.environ[key]).resolve())
    check_inputs(args.full)
    if args.check:
        return
    out = EXECUTED
    out.mkdir(parents=True, exist_ok=True)
    for name, marker in NOTEBOOKS.items():
        print(f"Running {name}", flush=True)
        nb = nbformat.read(CODE / name, as_version=4)
        if not args.full:
            stop = next(i for i, cell in enumerate(nb.cells) if cell.source.strip().startswith(marker))
            nb.cells = nb.cells[:stop]
        manager = KernelManager(kernel_name="python3")
        manager.kernel_spec.argv[0] = sys.executable
        client = NotebookClient(nb, km=manager, timeout=None, allow_errors=False,
                                resources={"metadata": {"path": str(CODE)}})
        client.execute(cleanup_kc=True)
        nbformat.write(nb, out / (Path(name).stem + "_executed.ipynb"))


if __name__ == "__main__":
    main()
