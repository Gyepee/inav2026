"""Find and visualize four-session registered HD-like cells with changing PD."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
OUT = GROUP / "four_session_examples"
OUT.mkdir(parents=True, exist_ok=True)

FIG3_SCRIPTS = PROJECT / "analysis_session_20260625_123420_5f0c873e" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3_SCRIPTS))

from make_hd_candidate_gallery import MVL_THRESHOLD, tuning_metrics  # noqa: E402
from make_hd_poster_figures import load_session, scan_dir_for, norm_curve, style_polar  # noqa: E402


CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
CELLREG_DIR = (
    PROJECT
    / "cellreg"
    / "CellRegPrepV2_Curated_ps100"
    / "ROS-2172__scan9FYDY13E+scan9FYEJDJ6+scan9FYF7CZS+scan9FYFQA0R__multi"
)
CELLREG_FILE = sorted(CELLREG_DIR.rglob("cellRegistered_*.mat"))[-1]
SCANS = ["scan9FYDY13E", "scan9FYEJDJ6", "scan9FYF7CZS", "scan9FYFQA0R"]
SESSION_LABELS = ["day 1", "day 2", "day 3", "day 4"]
ROLE_LABELS = ["learning", "recall", "learning", "recall"]
COLORS = ["#0072B2", "#56B4E9", "#D55E00", "#E69F00"]
P_SAME_THRESHOLD = 0.95
N_EXAMPLES = 4

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS,
    "legend.fontsize": FS_SMALL,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def wrap180(value: float) -> float:
    return float((value + 180.0) % 360.0 - 180.0)


def circ_abs(a: float, b: float) -> float:
    return abs(wrap180(a - b)) if np.isfinite(a) and np.isfinite(b) else np.nan


def circular_resultant(pd_deg: np.ndarray) -> float:
    good = np.isfinite(pd_deg)
    if good.sum() == 0:
        return np.nan
    return float(abs(np.mean(np.exp(1j * np.deg2rad(pd_deg[good])))))


def max_pairwise_delta(pd_deg: np.ndarray) -> float:
    vals = [circ_abs(a, b) for i, a in enumerate(pd_deg) for b in pd_deg[i + 1 :]]
    vals = [v for v in vals if np.isfinite(v)]
    return float(max(vals)) if vals else np.nan


def signed_successive_deltas(pd_deg: np.ndarray) -> list[float]:
    return [wrap180(pd_deg[i + 1] - pd_deg[i]) for i in range(len(pd_deg) - 1)]


def load_registry() -> tuple[np.ndarray, list[np.ndarray]]:
    with h5py.File(CELLREG_FILE, "r") as h5:
        g = h5["cell_registered_struct"]
        index_map = np.asarray(g["cell_to_index_map"], int).T
        refs = g["p_same_registered_pairs"]
        p_same = [np.asarray(h5[refs[0, i]], float) for i in range(len(index_map))]
    return index_map, p_same


def min_pairwise_p_same(p_matrix: np.ndarray) -> float:
    values = p_matrix[np.triu_indices(len(SCANS), 1)]
    values = values[np.isfinite(values)]
    return float(np.min(values)) if len(values) else np.nan


def load_cell_idx_maps() -> list[np.ndarray]:
    maps = []
    for session_i, scan in enumerate(SCANS, start=1):
        hits = sorted((CELLREG_DIR / "suite2p_meta").glob(f"cell_idx__{session_i:02d}__{scan}__curated.npy"))
        if len(hits) != 1:
            raise RuntimeError(f"Expected one cell_idx for {scan}; found {len(hits)}")
        maps.append(np.load(hits[0]).astype(int))
    return maps


def load_all_session_metrics() -> tuple[list[dict], list[list[dict]]]:
    sessions = []
    metrics = []
    for scan in SCANS:
        session = load_session(scan_dir_for(scan))
        sessions.append(session)
        metrics.append([
            tuning_metrics(session["hd"], session["spike_rate"][:, roi], session["dt"])
            for roi in range(session["spike_rate"].shape[1])
        ])
    return sessions, metrics


def build_candidate_table() -> tuple[pd.DataFrame, list[dict], list[list[dict]]]:
    index_map, p_same_mats = load_registry()
    cell_idx_maps = load_cell_idx_maps()
    sessions, all_metrics = load_all_session_metrics()
    rows = []

    present_all = np.flatnonzero((index_map > 0).sum(axis=1) == len(SCANS))
    for registry_row in present_all:
        min_p = min_pairwise_p_same(p_same_mats[registry_row])
        filtered = [int(index_map[registry_row, i] - 1) for i in range(len(SCANS))]
        rois = [int(cell_idx_maps[i][filtered[i]]) for i in range(len(SCANS))]
        metrics = [all_metrics[i][rois[i]] for i in range(len(SCANS))]
        mvls = np.array([m["mvl"] for m in metrics], float)
        pds = np.array([m["pd_deg"] for m in metrics], float)
        hd_all = bool(np.all(np.isfinite(mvls) & (mvls >= MVL_THRESHOLD)))
        if not (np.isfinite(min_p) and min_p >= P_SAME_THRESHOLD and hd_all):
            continue

        successive = signed_successive_deltas(pds)
        rows.append({
            "registry_row_zero_based": int(registry_row),
            "filtered_indices_zero_based": json.dumps(filtered),
            "original_roi_indices_zero_based": json.dumps(rois),
            "cell_names": json.dumps([sessions[i]["names"][rois[i]] for i in range(len(SCANS))]),
            "minimum_pairwise_p_same": min_p,
            "mvl_values": json.dumps([float(v) for v in mvls]),
            "pd_deg_values": json.dumps([float(v) for v in pds]),
            "successive_delta_pd_deg": json.dumps([float(v) for v in successive]),
            "max_pairwise_abs_delta_pd_deg": max_pairwise_delta(pds),
            "pd_resultant_R_across_sessions": circular_resultant(pds),
            "min_mvl": float(np.nanmin(mvls)),
            "mean_mvl": float(np.nanmean(mvls)),
            "drift_score": float(max_pairwise_delta(pds) * (1.0 - circular_resultant(pds))),
        })

    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values(
            ["drift_score", "max_pairwise_abs_delta_pd_deg", "min_mvl", "minimum_pairwise_p_same"],
            ascending=[False, False, False, False],
        ).reset_index(drop=True)
    return df, sessions, all_metrics


def closed_curve(metric: dict) -> tuple[np.ndarray, np.ndarray]:
    x = metric["centers"]
    y = norm_curve(metric["rate_smooth"])
    return np.r_[x, x[0]], np.r_[y, y[0]]


def draw_example_row(axes: np.ndarray, row: pd.Series, sessions: list[dict], all_metrics: list[list[dict]]) -> dict:
    rois = json.loads(row["original_roi_indices_zero_based"])
    mvls = json.loads(row["mvl_values"])
    pds = json.loads(row["pd_deg_values"])
    deltas = json.loads(row["successive_delta_pd_deg"])
    registry_row = int(row["registry_row_zero_based"])

    for session_i, ax in enumerate(axes):
        metric = all_metrics[session_i][int(rois[session_i])]
        x, y = closed_curve(metric)
        ax.plot(x, y, color=COLORS[session_i], lw=LW_THICK)
        pd_rad = np.deg2rad(float(pds[session_i]))
        ax.plot([pd_rad, pd_rad], [0, 1.0], color=COLORS[session_i], lw=LW, alpha=0.75)
        style_polar(ax)
        ax.set_title(
            f"{SESSION_LABELS[session_i]} | {ROLE_LABELS[session_i]}\n"
            f"roi {int(rois[session_i]):04d}\n"
            f"MVL {mvls[session_i]:.2f} | PD {pds[session_i]:.0f} deg",
            fontsize=FS_SMALL,
            pad=10,
        )

    axes[0].text(
        -0.48,
        0.50,
        f"row {registry_row}\nR={float(row['pd_resultant_R_across_sessions']):.2f}\n"
        f"max Δ={float(row['max_pairwise_abs_delta_pd_deg']):.0f} deg",
        transform=axes[0].transAxes,
        rotation=90,
        ha="center",
        va="center",
        fontsize=FS,
        weight="bold",
    )

    return {
        "registry_row_zero_based": registry_row,
        "original_roi_indices_zero_based": rois,
        "mvl_values": mvls,
        "pd_deg_values": pds,
        "successive_delta_pd_deg": deltas,
        "minimum_pairwise_p_same": float(row["minimum_pairwise_p_same"]),
        "max_pairwise_abs_delta_pd_deg": float(row["max_pairwise_abs_delta_pd_deg"]),
        "pd_resultant_R_across_sessions": float(row["pd_resultant_R_across_sessions"]),
        "drift_score": float(row["drift_score"]),
    }


def make_figure(candidates: pd.DataFrame, sessions: list[dict], all_metrics: list[list[dict]]) -> None:
    selected = candidates.head(N_EXAMPLES).copy()
    fig, axes = plt.subplots(
        len(selected),
        len(SCANS),
        figsize=(12.8, 3.35 * max(len(selected), 1)),
        subplot_kw={"projection": "polar"},
    )
    if len(selected) == 1:
        axes = axes[np.newaxis, :]

    records = []
    for row_i, (_, row) in enumerate(selected.iterrows()):
        records.append(draw_example_row(axes[row_i, :], row, sessions, all_metrics))

    fig.suptitle("Four-session HD-like registered cells | ps100", fontsize=FS, y=0.992)
    fig.subplots_adjust(left=0.10, right=0.99, bottom=0.035, top=0.88, hspace=0.86, wspace=0.30)

    stem = "fig_f5_6_four_session_hd_drift_examples_ps100"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "cellreg_file": str(CELLREG_FILE),
        "suite2p_parameter_set": "ps100",
        "selection": (
            "present in all four sessions, minimum pairwise P_same >= 0.95, "
            f"MVL >= {MVL_THRESHOLD:.2f} in all sessions, ranked by PD drift score"
        ),
        "sessions": SCANS,
        "n_candidates": int(len(candidates)),
        "examples": records,
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# Four-session HD drift examples\n\n"
        "Candidate cells are four-session CellReg identities from the ps100 curated multi-session registry. "
        "Rows show cells that remain above the exploratory MVL threshold in all four sessions but whose preferred direction changes across days.\n",
        encoding="utf-8",
    )


def main() -> None:
    candidates, sessions, all_metrics = build_candidate_table()
    candidates.to_csv(OUT / "four_session_hd_drift_candidates_ps100.csv", index=False)
    make_figure(candidates, sessions, all_metrics)
    print(f"Saved {len(candidates)} candidates and figure to {OUT}")
    if len(candidates):
        cols = [
            "registry_row_zero_based",
            "original_roi_indices_zero_based",
            "minimum_pairwise_p_same",
            "mvl_values",
            "pd_deg_values",
            "successive_delta_pd_deg",
            "max_pairwise_abs_delta_pd_deg",
            "pd_resultant_R_across_sessions",
            "drift_score",
        ]
        print(candidates.head(N_EXAMPLES)[cols].to_string(index=False))


if __name__ == "__main__":
    main()
