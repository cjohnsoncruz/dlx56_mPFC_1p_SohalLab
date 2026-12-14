"""Rebuild the post-outcome spike table for the revised paper, without running Jupyter."""
import argparse
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import h5py
import numpy as np
import pandas as pd
import yaml

from preprocess_functions import trial_detection as td
from notebook_setup import readable_path

CODE = Path(__file__).resolve().parent
DATA = CODE.parent / "data"
REGENERATION = DATA / "Processed dataset regeneration inputs"
ENRICHMENT = REGENERATION / "Saved enrichment results"
REVISION_FLAGS = readable_path(ENRICHMENT / "WT_CLNZ_complexTACO- neurons_activity by task phase_30-Jan-2026.xls")
TRIAL_EXPORT = readable_path(REGENERATION / "MATLAB trial activity exports" / "post_outcome_WT_CLNZ_neurons_trial activity timeseries data_30-Jan-2026_timeseries.csv")
REFERENCE = DATA / "matlab-made_trial_timeseries_normalized_2026-01-31 17.parquet"
STAGES = ["Early_IA_Error", "Early_IA_Correct", "Late_IA",
          "Early_RS_Error", "Early_RS_Correct", "Late_RS"]
PVALUES = ["pvalue_post_outcome_" + s for s in STAGES]
GROUPS = {"HET1": "Het VEH", "HET2": "Het CLNZ", "HET3": "Het postCLNZ",
          "WT1": "WT VEH", "WT2": "WT CLNZ"}
BINS = [f"-{i/4}s to -{(i-1)/4}s" for i in range(20, 0, -1)]
BINS += [f"{i/4}s to {(i+1)/4}s" for i in range(60)]


def load_enrichment(path):
    table = pd.read_excel(path, na_values=[-99, "-99"]).replace(-99, np.nan)
    table["neuron_ID"] = table["name"] + "-" + table["neuron_ID"].astype(str)
    table.rename(columns={**{"post_outcome_" + s: s for s in STAGES},
                          "Var1_1": "Run_end_time", "Var1_2": "num_shuffles"}, inplace=True)
    if not table["num_shuffles"].eq(10000).all() or not table["Var1_3"].eq(95).all():
        raise ValueError("Expected the 10,000-shuffle, 95th percentile spike export")
    return table[STAGES + PVALUES + ["neuron_ID", "Run_end_time", "num_shuffles"]]


def bin_frames(meta, frames):
    # Preserve v12's 101 pre + 300 post columns and its partial-bin convention.
    if frames.shape != (len(meta), 401):
        raise ValueError(f"Unexpected frame matrix {frames.shape}")
    values = frames[:, :400].reshape(-1, 80, 5).mean(axis=2)
    values[:, -1] = (values[:, -1] + frames[:, -1]) / 2
    return pd.concat([meta.reset_index(drop=True), pd.DataFrame(values, columns=BINS)], axis=1)


def read_trials(path):
    columns = [f"-f_{i}" for i in range(101, 0, -1)] + [f"f_{i}" for i in range(1, 301)]
    metadata = ["task_phase_vec", "IA_RS_vec", "corr_err_vec", "trial_num",
                "neuron_ID", "section", "name"]
    parts = []
    for df in pd.read_csv(path, usecols=metadata + columns, chunksize=5000, dtype={"task_phase_vec": str}):
        df = df[df.task_phase_vec.isin(STAGES)]
        if len(df):
            parts.append(bin_frames(df[metadata], df[columns].to_numpy()))
    return pd.concat(parts, ignore_index=True)


def session_trials(name, labels, raster):
    cfg = SimpleNamespace(task_phase_names=STAGES, early_criteria_value=5)
    masks = td.build_phase_masks(labels, cfg)
    rs, errors = td.get_inRS_isError(labels)
    stages = td.get_trial_stage_map(masks, STAGES, len(rs))
    _, starts, _ = td.return_trial_num_at_frame(labels)
    windows, parts = [], []
    n = raster.shape[1]
    for i, (start, end) in enumerate(zip(starts - 1, np.r_[starts[1:] - 1, len(labels)])):
        low = 9 if rs[i] else 2
        trial = labels[start:end]
        pre = start + np.flatnonzero((trial >= low) & (trial <= low+2))[-101:]
        post = start + np.flatnonzero((trial >= low+2) & (trial <= low+5))[:300]
        if len(pre) != 101 or len(post) != 300:
            raise ValueError(f"Incomplete window for {name}, trial {i+1}")
        windows.append(post)
        if not stages[i+1]:
            continue
        meta = pd.DataFrame(dict(task_phase_vec=stages[i+1], IA_RS_vec="RS" if rs[i] else "IA",
                                 corr_err_vec="Error" if errors[i] else "Correct", trial_num=i+1,
                                 neuron_ID=np.arange(1, n+1), section="post_outcome", name=name))
        parts.append(bin_frames(meta, raster[np.r_[pre, post]].T))
    return pd.concat(parts, ignore_index=True), masks, np.array(windows)


def normalize(trials, enrichment):
    t = trials.rename(columns={"name": "subject_name"})
    bins = t[BINS]
    t = t.drop(columns=BINS)
    t["session"] = t.subject_name.str.split("_").str[3]
    t["raw_ID"] = t.neuron_ID.astype(str)
    t["neuron_ID"] = t.subject_name + "-" + t.raw_ID
    t["day"] = t.session.str[-1].astype("int32")
    t["geno"] = t.subject_name.str.split("_").str[2]
    t["geno_day"] = (t.geno + t.day.astype(str)).map(GROUPS)
    if t.geno_day.isna().any() or t.duplicated(["neuron_ID", "trial_num"]).any():
        raise ValueError("Unknown genotype/day or duplicate cell-trial key")
    t = pd.concat([t, bins], axis=1).merge(enrichment, on="neuron_ID", how="left",
                                         validate="many_to_one", sort=False)
    if t.num_shuffles.isna().any():
        raise ValueError("Missing enrichment for one or more recorded neurons")
    t["any_enrichment"] = t[STAGES].sum(axis=1)
    t["enriched_in_phase"] = (t[STAGES].to_numpy()[np.arange(len(t)),
                              pd.Index(STAGES).get_indexer(t.task_phase_vec)] == 1)
    t["normalized"] = "none"
    peak = t[BINS].max(axis=1).groupby(t.neuron_ID).transform("max")
    t["max_trial_val_all_time"] = peak
    t = t.loc[peak > 0].copy()
    t[BINS] = t[BINS].div(t.max_trial_val_all_time, axis=0)
    t["min_max_type"] = "all_frames"
    t["mean_rate_in_trial"] = t[BINS].mean(axis=1)
    t["cell_is_active_in_trial"] = t.mean_rate_in_trial > 0
    return t.drop(columns=BINS[:8])


def shuffle_enrichment(raster, masks, windows, shuffles, rng):
    """Evaluate the MATLAB post-outcome circular-shift test in bounded memory.

    The historical shift_frame_of_interest_index.m wraps to 1 + rem(i, T)
    after a one-based overflow. Hence the first overflow lands on frame 2.
    Represent that exact convention with a second copy starting at frame 2.
    """
    frames, cells = raster.shape
    if not np.all(np.diff(windows, axis=1) == 1):
        raise ValueError("Expected contiguous post-outcome windows")
    result = {}
    for stage in STAGES:
        stage_windows = windows[masks[stage]]
        if not len(stage_windows):
            result[stage] = result["pvalue_post_outcome_" + stage] = np.full(cells, np.nan)
            continue
        thresholded = np.empty(cells, dtype=np.int64)
        pvalues = np.empty(cells)
        for start in range(0, cells, 32):
            sl = slice(start, start+32)
            activity = raster[:, sl].T
            n = len(activity)
            # Per-cell prefix sums let us evaluate a shifted contiguous window
            # using two array lookups, even when it crosses the recording end.
            prefix = np.zeros((n, 2*frames), dtype=np.int32)
            np.cumsum(activity, axis=1, dtype=np.int32, out=prefix[:, 1:frames+1])
            prefix[:, frames+1:] = prefix[:, 2:frames+1] - prefix[:, 1:2] + prefix[:, frames:frames+1]
            shifts = rng.integers(1, frames, size=(n, shuffles), dtype=np.int32)
            offsets = np.arange(n)[:, None]
            totals = np.zeros_like(shifts)
            for first in stage_windows[:, 0]:
                begin = shifts + first
                totals += prefix[offsets, begin + 300] - prefix[offsets, begin]
            real = activity[:, stage_windows.ravel()].sum(axis=1)
            cutoff = np.percentile(totals, 95, axis=1, method="hazen")
            thresholded[sl] = real > cutoff
            pvalues[sl] = (totals >= real[:, None]).mean(axis=1)
        result[stage] = thresholded
        result["pvalue_post_outcome_" + stage] = pvalues
    return pd.DataFrame(result)[STAGES + PVALUES]


LEGACY_TRIALS = DATA / "Previous paper analysis datasets" / "Dlx56_Normalized Trial Calcium Timeseries_20_Jun_2025.parquet"
LEGACY_FLAGS = readable_path(ENRICHMENT / "main_datasets_complexTACO- neurons_activity by task phase_10-Dec-2024.xls")


def legacy_enrichment():
    flags = pd.read_excel(LEGACY_FLAGS).replace(-99, np.nan)
    result = pd.DataFrame({"neuron_ID": flags.name + "-" + flags.neuron_ID.astype(str)})
    for stage in STAGES:
        result[stage] = flags["post_outcome_" + stage].astype(float)
    result["num_shuffles"] = flags["Var1_2"]
    return result


def legacy_table(trials):
    """Reconstruct the older input used by the June 2025 Daviesâ€“Bouldin runs."""
    t = trials.rename(columns={"neuron_ID": "unique_ID", "subject_name": "name",
                               "max_trial_val_all_time": "max_trial_val"}).copy()
    t["neuron_ID"] = t.raw_ID.astype("int64")
    t["mean_rate"] = t[BINS[20:]].mean(axis=1)
    t["active_in_trial"] = t.mean_rate > 0
    return t[["task_phase_vec", "IA_RS_vec", "corr_err_vec", "trial_num", "neuron_ID",
              "name", "day", "geno", "geno_day", *BINS[8:], *STAGES, "enriched_in_phase",
              "any_enrichment", "unique_ID", "max_trial_val", "mean_rate", "active_in_trial"]]


def from_objects(cfg, seed, shuffles, saved=None):
    root = (CODE / cfg["data"]["source_dataset_location"]).resolve()
    trial_tables, enrichments = [], []
    rng = np.random.default_rng(seed)
    run_time = datetime.now().strftime("%d-%b-%Y %H:%M:%S")
    for name in sorted(cfg["subjects"]):
        path = root / f"{name}_dataset_object.mat"
        with h5py.File(readable_path(path)) as obj:
            # These 35 v7.3 files store raster and frame labels in the same
            # MATLAB object reference slots as matlab_obj_to_python.py.
            raster = obj["#refs#/i"][:]
            labels = obj["#refs#/j"][:, 0]
        if len(labels) != len(raster) or not ((raster == 0) | (raster == 1)).all():
            raise ValueError(f"Unexpected raster or label layout in {path}")
        raster = raster.astype(np.uint8)
        table, masks, windows = session_trials(name, labels, raster)
        trial_tables.append(table)
        if saved is None:
            enrichment = shuffle_enrichment(raster, masks, windows, shuffles, rng)
            enrichment["neuron_ID"] = [f"{name}-{k+1}" for k in range(raster.shape[1])]
            enrichment["Run_end_time"] = run_time
            enrichment["num_shuffles"] = shuffles
            enrichments.append(enrichment)
        print(name, len(table), flush=True)
    if saved is None:
        saved = pd.concat(enrichments, ignore_index=True)
    return normalize(pd.concat(trial_tables, ignore_index=True), saved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["objects", "exports", "objects-with-saved-enrichment"],
                        default="objects-with-saved-enrichment",
                        help="Reuse saved flags by default. Only objects computes fresh shuffles.")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--output", type=Path)
    target.add_argument("--check", action="store_true", help="Only check input paths")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--shuffles", type=int, help="Default 10000, or 1000 with --legacy")
    parser.add_argument("--legacy", action="store_true", help="Produce the DB training schema and use the older enrichment protocol")
    parser.add_argument("--verify", action="store_true", help="Compare with the published table")
    args = parser.parse_args()
    if args.shuffles is None:
        args.shuffles = 1000 if args.legacy else 10000
    elif args.source != "objects":
        parser.error("--shuffles only applies to a new shuffle calculation")
    if args.shuffles < 1:
        parser.error('--shuffles must be positive')
    if args.output and args.output.exists():
        parser.error(f"Refusing to replace {args.output}. Choose a new output file.")
    cfg = yaml.safe_load((CODE / "config.yaml").read_text(encoding="utf-8"))
    paths = []
    if args.source != "exports":
        root = (CODE / cfg["data"]["source_dataset_location"]).resolve()
        paths.extend(readable_path(root / f"{name}_dataset_object.mat") for name in cfg["subjects"])
    if args.source != "objects":
        flags = LEGACY_FLAGS if args.legacy else REVISION_FLAGS
        paths.append(flags)
    if args.source == "exports":
        trials = TRIAL_EXPORT
        paths.append(trials)
    if args.verify:
        paths.append(LEGACY_TRIALS if args.legacy else REFERENCE)
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        parser.error("Missing trial inputs\n" + "\n".join(missing))
    if args.check:
        print(f"Found {len(paths)} files for {args.source} (legacy={args.legacy}).")
        return

    saved = None
    if args.source != "objects":
        saved = legacy_enrichment() if args.legacy else load_enrichment(flags)
    if args.source == "exports":
        t = normalize(read_trials(trials), saved)
    else:
        t = from_objects(cfg, args.seed, args.shuffles, saved)
    if set(t.subject_name) != set(cfg["subjects"]):
        raise ValueError("Session list differs from config.yaml")
    print(t.neuron_ID.nunique(), "neurons")
    if args.legacy:
        t = legacy_table(t)
    print(t.shape)
    if args.verify:
        ref = pd.read_parquet(LEGACY_TRIALS if args.legacy else REFERENCE)
        pd.testing.assert_index_equal(t.columns, ref.columns)
        cols = list(t.columns)
        if saved is None:
            # A different random stream changes p-values and threshold crossings.
            cols = [k for k in cols if k not in STAGES + PVALUES +
                    ["Run_end_time", "num_shuffles", "any_enrichment", "enriched_in_phase"]]
        pd.testing.assert_frame_equal(t[cols], ref[cols], check_exact=True)
        print(f"Matched all {len(cols)} checked columns and the index exactly.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    t.to_parquet(args.output)


if __name__ == "__main__":
    main()
