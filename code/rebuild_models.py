"""Local, offline regeneration of the four SVM tables and two autoencoder tables."""
import argparse
import ast
import itertools
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn import model_selection, svm
from sklearn.metrics import davies_bouldin_score

import notebook_setup
from rebuild_trials import CODE, LEGACY_TRIALS, REFERENCE, STAGES

notebook_setup.setup()
from matrix_resample_utils import fast_pack_data_local, resample_into_class_matrix

# Use named comparisons, independent of the first session's order in the input.
IA, IE, LI, RS, RE, LR = ("Early_IA_Correct", "Early_IA_Error", "Late_IA",
                          "Early_RS_Correct", "Early_RS_Error", "Late_RS")
PAIRS = [(IA, IE), (IA, RS), (IE, RE), (RS, RE), (LI, LR), (IA, LI), (RS, LR), (LI, RS)]
TRAIN = [(IA, RS), (IE, RE), (IA, IE), (RS, RE)]
TEST = [TRAIN[i] for i in (1, 0, 3, 2)]
NN_PAIRS = [(IA, RS), (IE, RE), (LI, RS), (IA, LI)]


def activity_store(path):
    """One cell x concatenated trial-frame matrix per ensemble, stage, group and mouse."""
    t = pd.read_parquet(path)
    cell = "unique_ID" if "unique_ID" in t else "neuron_ID"
    subject = "name" if "name" in t else "subject_name"
    frames = [key for key in t if " to " in key]
    if len(frames) != 72:
        raise ValueError(f"Expected 72 bins in {path}")
    groups = sorted(t.geno_day.unique())
    store = {e: {s: {g: {} for g in groups} for s in STAGES} for e in STAGES}
    for (g, mouse, stage), df in t.groupby(["geno_day", subject, "task_phase_vec"], observed=True):
        if df.trial_num.nunique() <= 1:
            continue
        activity = pd.concat([trial.set_index(cell)[frames] for _, trial in
                              df.groupby("trial_num", sort=False)], axis=1)
        if activity.isna().any().any():
            raise ValueError(f"Incomplete trial matrix for {mouse}, {stage}")
        membership = df.drop_duplicates(cell).set_index(cell)
        for ensemble in STAGES:
            chosen = activity.loc[membership[ensemble].eq(1)]
            if len(chosen):
                store[ensemble][stage][g][mouse] = chosen
    return store, frames, groups


def decoder_functions():
    """Load just the named definitions in v9, without running any notebook cells."""
    source = CODE / "revisions_linear_classifiers_v9_keep_zero_act_cells.ipynb"
    nb = json.loads(source.read_text(encoding="utf-8"))
    names = {"run_N_stage_pair_decoders", "run_N_decoder_out_of_distribution",
             "run_SVM_on_timebins_N_bootstrap", "get_test_precision_recall_acc",
             "mean_class_cosine_sim", "get_start_ends_of_sliced_range"}
    namespace = dict(globals(), k_folds=4, test_size=0.25, reg_penalty="l2")
    for cell in nb["cells"]:
        text = "".join(cell["source"])
        if cell["cell_type"] != "code" or not any("def " + name + "(" in text for name in names):
            continue
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef) and node.name in names:
                exec(compile(ast.Module([node], type_ignores=[]), str(source), "exec"), namespace)
                names.remove(node.name)
    if names:
        raise ValueError(f"Missing decoder functions in {source}: {names}")
    return namespace


def scores(func, kind, store, frames, runs):
    if kind == "in_distribution":
        df, _ = func["run_N_stage_pair_decoders"](store, PAIRS, 400, 0.25, 4, runs)
    elif kind == "timebin_decoding":
        df = func["run_SVM_on_timebins_N_bootstrap"](store, PAIRS, frames, 400, 12, runs)
        df["bin_start_str"] = df.bin_start_str.str.split(" to ").str[0]
        df["bin_end_str"] = df.bin_end_str.str.split(" to ").str[1]
        df["bin_name"] = df.bin_start_str + " to " + df.bin_end_str
    else:
        df, _ = func["run_N_decoder_out_of_distribution"](
            store, TRAIN, TEST, 400, 0.25, 4, kind.endswith("permuted"), runs, save_weights=False)
        df["train_on"] = df.class_0_train + "_" + df.class_1_train
        df["test_on"] = df.class_0_test + "_" + df.class_1_test
        return df
    df["classes decoded"] = df.class_0 + "_v_" + df.class_1
    return df.rename(columns={"class_0": "Phase1", "class_1": "Phase2"})


def decode(args):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from threadpoolctl import threadpool_limits

    store, frames, _ = activity_store(args.trials)
    func = decoder_functions()
    rows = []
    # Keep the v9 weight tables out of the plotting pipeline. Stream scores
    # in batches to avoid holding millions of cross-validation splits in RAM.
    for kind in ("in_distribution", "out_of_distribution",
                 "out_of_distribution_label_permuted", "timebin_decoding"):
        path = args.output / f"{kind}.parquet"
        writer = None
        try:
            for start in range(0, args.runs, args.batch):
                runs = range(start, min(start + args.batch, args.runs))
                with threadpool_limits(limits=1):
                    df = scores(func, kind, store, frames, runs)
                df["timebin_size"] = 0.25
                df["run_end_time"] = datetime.now()
                df["dataset_folder_name"] = str(args.trials.resolve())
                table = pa.Table.from_pandas(df, preserve_index=False)
                if writer is None:
                    writer = pq.ParquetWriter(path, table.schema)
                writer.write_table(table)
                print(kind, runs.stop, "/", args.runs, flush=True)
        finally:
            if writer is not None:
                writer.close()
        rows.append(dict(decoding_type=kind, run_date=datetime.now().strftime("%d_%b_%Y"),
                         run_end_time=datetime.now().isoformat(), run_dataset_used=str(args.trials.resolve()),
                         run_output_filename=path.name, n_iterations=args.runs, data_type="post_outcome_activity"))
    pd.DataFrame(rows).to_csv(args.output / "Decoder- Out of Distribution - run version record.csv", index=False)


def fit_autoencoder(values, labels, held_out, rng):
    """CPU implementation of the two lightning_autoencoder training notebooks.

    Keep their 9-2-9 Mish network, AdamW, 50 epochs and distinct splits
    for projections and bootstrap DB scores. See AUTOENCODER_LICENSE.txt.
    """
    import torch
    from torch import nn
    order = rng.permutation(len(values))
    train, test = np.split(order, 2) if held_out else (order, order)
    x = torch.as_tensor(values, dtype=torch.float32)
    n = x.shape[1]
    encoder = nn.Sequential(nn.Linear(n, 9), nn.Mish(), nn.Dropout(0), nn.Linear(9, 2))
    model = nn.Sequential(encoder, nn.Linear(2, 9), nn.Mish(), nn.Linear(9, n))
    opt = torch.optim.AdamW(model.parameters(), lr=0.0125, weight_decay=0.01)
    history = []
    for _ in range(50):
        losses = []
        for indices in np.split(rng.permutation(train) if held_out else train, 2):
            batch = x[indices]
            loss = nn.functional.mse_loss(model(batch), batch)
            opt.zero_grad()
            loss.backward()
            opt.step()
            losses.append(loss.item())
        history.append(np.mean(losses))
    with torch.no_grad():
        return encoder(x[test]).numpy(), labels[test], history


def autoencode(args):
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    held_out = args.model == "embeddings"
    store, _, groups = activity_store(args.trials)
    records = []
    for pair in NN_PAIRS:
        for ensemble, group in itertools.product(pair, groups):
            classes = [store[ensemble][stage][group] for stage in pair]
            for run in range(1 if held_out else args.runs):
                sampled = []
                for matrices in classes:
                    draws = []
                    for df in matrices.values():
                        idx = rng.integers(df.shape[1], size=(len(df), 500))
                        draws.append(pd.DataFrame(np.take_along_axis(df.values, idx, axis=1), index=df.index))
                    sampled.append(pd.concat(draws))
                combined, y = fast_pack_data_local(*sampled, 0, 1)
                if combined.empty:
                    raise ValueError(f"No shared cells for {pair}, {ensemble}, {group}")
                z, labels, loss = fit_autoencoder(combined.values.T, np.asarray(y), held_out, rng)
                comparison = "_v_".join(pair)
                if held_out:
                    records.append(pd.DataFrame(dict(embed_1=z[:, 0], embed_2=z[:, 1],
                        labels=np.asarray(pair)[labels.astype(int)], classes_decoded=comparison,
                        geno_day=group, ensemble=ensemble, class_0=pair[0], class_1=pair[1],
                        n_frames=len(combined), num_epochs=50, mean_loss=np.mean(loss[-10:]),
                        n_cells=len(combined), dropout=0., test_on_train=False,
                        date_run=datetime.now().strftime("%d_%b_%Y"))))
                else:
                    records.append(dict(model_run=run, DB_index=davies_bouldin_score(z, labels),
                        n_epochs=50, final_loss=loss[-1], ensemble=ensemble, geno_day=group,
                        comparison=comparison, lossDelta=round(loss[0]-loss[-1], 4),
                        class_1_mean=round(sampled[0].values.mean(), 4),
                        class_2_mean=round(sampled[1].values.mean(), 4)))
            print(comparison, ensemble, group, flush=True)
    result = pd.concat(records, ignore_index=True) if held_out else pd.DataFrame(records)
    result.to_parquet(args.output / f"{args.model}.parquet")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=["svm", "embeddings", "db_index"])
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    parser.add_argument("--trials", type=Path, help="Override this model's historical input")
    parser.add_argument("--runs", type=int, help="Default 10000 SVM or 1000 DB runs per group")
    parser.add_argument("--batch", type=int, default=5, help="SVM iterations per batch")
    parser.add_argument("--seed", type=int, default=42, help="Autoencoder seed")
    args = parser.parse_args()
    if args.runs is None:
        args.runs = 10000 if args.model == "svm" else 1000
    if args.runs < 1 or args.batch < 1:
        parser.error("Runs and batch must be positive")
    if args.trials is None:
        args.trials = LEGACY_TRIALS if args.model == "db_index" else REFERENCE
    if not args.trials.is_file():
        parser.error(f"Missing input {args.trials}")
    args.output.mkdir(parents=True, exist_ok=False)
    print("Input:", args.trials, flush=True)
    if args.model == "svm":
        decode(args)
    else:
        autoencode(args)


if __name__ == "__main__":
    main()
