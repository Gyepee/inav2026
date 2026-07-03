"""Analyze four-session persistent HD-like cells and pairwise PV structure."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
OUT = GROUP / "four_session_examples"
OUT.mkdir(parents=True, exist_ok=True)

FIG3 = PROJECT / "analysis_session_20260625_123420_5f0c873e" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))

from make_hd_candidate_gallery import MVL_THRESHOLD, tuning_metrics  # noqa: E402
from make_hd_poster_figures import load_session, scan_dir_for  # noqa: E402


CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
CELLREG_DIR = (
    PROJECT
    / "cellreg"
    / "CellRegPrepV2_Curated_ps100"
    / "ROS-2172__scan9FYDY13E+scan9FYEJDJ6+scan9FYF7CZS+scan9FYFQA0R__multi"
)
CELLREG_FILE = sorted(CELLREG_DIR.rglob("cellRegistered_*.mat"))[-1]
SCANS = ["scan9FYDY13E", "scan9FYEJDJ6", "scan9FYF7CZS", "scan9FYFQA0R"]
DAY_LABELS = ["day 1", "day 2", "day 3", "day 4"]
ROLE_LABELS = ["learning", "recall", "learning", "recall"]
P_SAME_HIGH_CONF = 0.95

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "xtick.labelsize": FS_SMALL,
    "ytick.labelsize": FS_SMALL,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "svg.fonttype": CFG["style"]["svg_fonttype"],
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def min_pairwise_p_same(p_matrix: np.ndarray) -> float:
    values = p_matrix[np.triu_indices(len(SCANS), 1)]
    values = values[np.isfinite(values)]
    return float(np.min(values)) if len(values) else np.nan


def load_registry() -> dict:
    with h5py.File(CELLREG_FILE, "r") as h5:
        g = h5["cell_registered_struct"]
        index_map = np.asarray(g["cell_to_index_map"], int).T
        p_refs = g["p_same_registered_pairs"]
        p_same = [np.asarray(h5[p_refs[0, i]], float) for i in range(len(index_map))]
    return {"index_map": index_map, "p_same": p_same}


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


def normalize_curve(values: np.ndarray) -> np.ndarray:
    v = np.asarray(values, float)
    vmax = np.nanmax(v) if np.isfinite(v).any() else np.nan
    return v / vmax if np.isfinite(vmax) and vmax > 0 else v


def corrcoef_pair(a: np.ndarray, b: np.ndarray) -> float:
    good = np.isfinite(a) & np.isfinite(b)
    if good.sum() < 3:
        return np.nan
    av = a[good]
    bv = b[good]
    if np.nanstd(av) <= 1e-12 or np.nanstd(bv) <= 1e-12:
        return np.nan
    return float(np.corrcoef(av, bv)[0, 1])


def pv_matrix(arr1: np.ndarray, arr2: np.ndarray) -> np.ndarray:
    n_bins = arr1.shape[1]
    matrix = np.full((n_bins, n_bins), np.nan)
    for i in range(n_bins):
        for j in range(n_bins):
            matrix[j, i] = corrcoef_pair(arr1[:, i], arr2[:, j])
    return matrix


def pv_shift_from_matrix(matrix: np.ndarray) -> tuple[float, float]:
    n_bins = matrix.shape[0]
    centers = np.linspace(0, 360, n_bins, endpoint=False)
    best_j = np.nanargmax(np.where(np.isfinite(matrix), matrix, -np.inf), axis=0)
    deltas = ((centers[best_j] - centers + 180.0) % 360.0) - 180.0
    weights = np.nanmax(matrix, axis=0)
    good = np.isfinite(deltas) & np.isfinite(weights) & (weights > 0)
    if not good.any():
        return np.nan, np.nan
    z = np.sum(weights[good] * np.exp(1j * np.deg2rad(deltas[good]))) / np.sum(weights[good])
    return float(np.degrees(np.angle(z))), float(abs(z))


def build_cell_table(reg: dict, cell_idx_maps: list[np.ndarray], all_metrics: list[list[dict]]) -> pd.DataFrame:
    rows = []
    index_map = reg["index_map"]
    present_all = np.flatnonzero((index_map > 0).sum(axis=1) == len(SCANS))
    for registry_row in present_all:
        filtered = [int(index_map[registry_row, i] - 1) for i in range(len(SCANS))]
        rois = [int(cell_idx_maps[i][filtered[i]]) for i in range(len(SCANS))]
        metrics = [all_metrics[i][rois[i]] for i in range(len(SCANS))]
        mvls = np.array([m["mvl"] for m in metrics], float)
        pds = np.array([m["pd_deg"] for m in metrics], float)
        min_p = min_pairwise_p_same(reg["p_same"][registry_row])
        record = {
            "registry_row_zero_based": int(registry_row),
            "minimum_pairwise_p_same": min_p,
            "high_confidence_min_p_same_ge_095": bool(np.isfinite(min_p) and min_p >= P_SAME_HIGH_CONF),
            "hd_like_all_four": bool(np.all(np.isfinite(mvls) & (mvls >= MVL_THRESHOLD))),
            "min_mvl": float(np.nanmin(mvls)),
            "mean_mvl": float(np.nanmean(mvls)),
        }
        for i in range(len(SCANS)):
            record[f"filtered_index_day{i+1}_zero_based"] = filtered[i]
            record[f"original_roi_day{i+1}_zero_based"] = rois[i]
            record[f"mvl_day{i+1}"] = float(mvls[i])
            record[f"pd_day{i+1}_deg"] = float(pds[i])
        rows.append(record)
    return pd.DataFrame(rows)


def curves_for_cells(cells: pd.DataFrame, all_metrics: list[list[dict]]) -> dict[int, np.ndarray]:
    curves = {}
    for session_i in range(len(SCANS)):
        session_curves = []
        for _, row in cells.iterrows():
            roi = int(row[f"original_roi_day{session_i+1}_zero_based"])
            session_curves.append(normalize_curve(np.asarray(all_metrics[session_i][roi]["rate_smooth"], float)))
        curves[session_i] = np.vstack(session_curves)
    return curves


def pairwise_pv(curves: dict[int, np.ndarray]) -> tuple[list[dict], dict[tuple[int, int], np.ndarray]]:
    records = []
    matrices = {}
    for i in range(len(SCANS)):
        for j in range(i + 1, len(SCANS)):
            matrix = pv_matrix(curves[i], curves[j])
            shift, resultant = pv_shift_from_matrix(matrix)
            matrices[(i, j)] = matrix
            records.append({
                "session_1": DAY_LABELS[i],
                "session_2": DAY_LABELS[j],
                "session_1_index": i + 1,
                "session_2_index": j + 1,
                "n_cells": int(curves[i].shape[0]),
                "pv_shift_deg": shift,
                "pv_resultant_R": resultant,
                "peak_correlation": float(np.nanmax(matrix)),
                "matrix_min": float(np.nanmin(matrix)),
                "matrix_max": float(np.nanmax(matrix)),
            })
    return records, matrices


def draw_summary_panel(ax: plt.Axes, cells: pd.DataFrame) -> None:
    values = [
        len(cells),
        int(cells["hd_like_all_four"].sum()),
        int((cells["hd_like_all_four"] & cells["high_confidence_min_p_same_ge_095"]).sum()),
    ]
    labels = ["all-four\nregistered", "HD-like\nall four", "HD-like +\nP_same>=0.95"]
    colors = ["#BDBDBD", "#F0E442", "#0072B2"]
    bars = ax.bar(np.arange(len(values)), values, color=colors, edgecolor="none")
    ax.bar_label(bars, labels=[str(v) for v in values], padding=3, fontsize=FS_SMALL)
    ax.set_xticks(np.arange(len(values)))
    ax.set_xticklabels(labels)
    ax.set_ylabel("identity count")
    ax.set_title("persistent HD-like cells", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)


def draw_minp_panel(ax: plt.Axes, cells: pd.DataFrame) -> None:
    hd = cells[cells["hd_like_all_four"]]
    bins = np.linspace(0, 1, 21)
    ax.hist(cells["minimum_pairwise_p_same"], bins=bins, color="#D9D9D9", edgecolor="white", linewidth=0.8, label="all-four")
    ax.hist(hd["minimum_pairwise_p_same"], bins=bins, color="#F0E442", edgecolor="white", linewidth=0.8, label="HD all four")
    ax.axvline(P_SAME_HIGH_CONF, color="#111111", lw=1.5, ls="--")
    ax.set_xlabel("minimum P_same")
    ax.set_ylabel("identity count")
    ax.set_title("registration certainty", fontsize=FS)
    ax.legend(frameon=False, fontsize=FS_SMALL)
    ax.spines[["top", "right"]].set_visible(False)


def draw_pair_summary_matrix(ax: plt.Axes, records: list[dict], key: str, title: str, cmap: str, vmin: float, vmax: float, fmt: str) -> None:
    mat = np.full((len(SCANS), len(SCANS)), np.nan)
    for rec in records:
        i = int(rec["session_1_index"]) - 1
        j = int(rec["session_2_index"]) - 1
        mat[i, j] = rec[key]
        mat[j, i] = rec[key]
    im = ax.imshow(mat, cmap=cmap, vmin=vmin, vmax=vmax)
    for i in range(len(SCANS)):
        for j in range(len(SCANS)):
            label = "-" if i == j else fmt.format(mat[i, j])
            ax.text(j, i, label, ha="center", va="center", fontsize=FS_SMALL)
    ax.set_xticks(range(len(SCANS)))
    ax.set_yticks(range(len(SCANS)))
    ax.set_xticklabels([f"d{i+1}" for i in range(len(SCANS))])
    ax.set_yticklabels([f"d{i+1}" for i in range(len(SCANS))])
    ax.set_title(title, fontsize=FS)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return im


def draw_pv_heatmap(ax: plt.Axes, matrix: np.ndarray, rec: dict) -> None:
    ax.imshow(matrix, origin="lower", extent=[0, 360, 0, 360], cmap="RdBu_r", vmin=-1, vmax=1, interpolation="nearest", aspect="equal")
    ax.plot([0, 360], [0, 360], color="#BDBDBD", lw=1.0, ls=":")
    shift = float(rec["pv_shift_deg"])
    xs = np.linspace(0, 360, 721)
    ys = (xs + shift) % 360
    jumps = np.where(np.abs(np.diff(ys)) > 180)[0] + 1
    for seg in np.split(np.column_stack([xs, ys]), jumps):
        ax.plot(seg[:, 0], seg[:, 1], color="#4D4D4D", lw=LW, ls="--")
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_xticks([0, 180, 360])
    ax.set_yticks([0, 180, 360])
    ax.set_xlabel("session 1 angle (deg)", fontsize=FS_SMALL)
    ax.set_ylabel("session 2 angle (deg)", fontsize=FS_SMALL)
    ax.set_title(
        f"{rec['session_1']} to {rec['session_2']}\n"
        f"shift {rec['pv_shift_deg']:+.1f} deg | R {rec['pv_resultant_R']:.2f}",
        fontsize=FS_SMALL,
        pad=6,
    )
    ax.spines[["top", "right"]].set_visible(False)


def make_figure(cells: pd.DataFrame, pv_records: list[dict], pv_matrices: dict[tuple[int, int], np.ndarray]) -> None:
    fig = plt.figure(figsize=(14.4, 10.2))
    gs = gridspec.GridSpec(3, 4, figure=fig, height_ratios=[0.9, 1.0, 1.0], wspace=0.42, hspace=0.62)

    draw_summary_panel(fig.add_subplot(gs[0, 0]), cells)
    draw_minp_panel(fig.add_subplot(gs[0, 1]), cells)
    draw_pair_summary_matrix(fig.add_subplot(gs[0, 2]), pv_records, "pv_shift_deg", "PV shift", "PiYG", -180, 180, "{:+.0f}")
    draw_pair_summary_matrix(fig.add_subplot(gs[0, 3]), pv_records, "pv_resultant_R", "PV coherence", "Blues", 0, 1, "{:.2f}")

    pair_slots = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    for slot_i, pair in enumerate(pair_slots):
        row = 1 + slot_i // 3
        col = slot_i % 3
        ax = fig.add_subplot(gs[row, col])
        rec = next(r for r in pv_records if int(r["session_1_index"]) - 1 == pair[0] and int(r["session_2_index"]) - 1 == pair[1])
        draw_pv_heatmap(ax, pv_matrices[pair], rec)

    ax_note = fig.add_subplot(gs[1:, 3])
    ax_note.axis("off")
    hd_count = int(cells["hd_like_all_four"].sum())
    high_count = int((cells["hd_like_all_four"] & cells["high_confidence_min_p_same_ge_095"]).sum())
    note = (
        f"PV population\n\n"
        f"{hd_count} identities are\n"
        f"HD-like in all 4 sessions\n"
        f"(MVL >= {MVL_THRESHOLD:.2f}).\n\n"
        f"{high_count} of these also pass\n"
        f"minimum pairwise\n"
        f"P_same >= {P_SAME_HIGH_CONF:.2f}.\n\n"
        "PV matrices use the\n"
        "12-cell exploratory set."
    )
    ax_note.text(0.02, 0.98, note, ha="left", va="top", fontsize=FS)

    fig.subplots_adjust(left=0.07, right=0.98, top=0.95, bottom=0.07)
    stem = "fig_f5_6_four_session_hd_persistent_pv_ps100"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    reg = load_registry()
    cell_idx_maps = load_cell_idx_maps()
    sessions, all_metrics = load_all_session_metrics()
    cells = build_cell_table(reg, cell_idx_maps, all_metrics)
    hd_cells = cells[cells["hd_like_all_four"]].copy()
    hd_cells = hd_cells.sort_values(["min_mvl", "minimum_pairwise_p_same"], ascending=[False, False]).reset_index(drop=True)
    hd_cells.to_csv(OUT / "four_session_hd_persistent_cells_ps100.csv", index=False)

    curves = curves_for_cells(hd_cells, all_metrics)
    pv_records, pv_matrices = pairwise_pv(curves)
    make_figure(cells, pv_records, pv_matrices)

    stem = "fig_f5_6_four_session_hd_persistent_pv_ps100"
    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "cellreg_file": str(CELLREG_FILE),
        "suite2p_parameter_set": "ps100",
        "critical_mapping": "CellReg 1-based filtered index -> suite2p_meta cell_idx -> original aligned-database ROI index",
        "mvl_threshold": MVL_THRESHOLD,
        "minimum_pairwise_p_same_high_confidence_threshold": P_SAME_HIGH_CONF,
        "n_present_all_four": int(len(cells)),
        "n_hd_like_all_four": int(len(hd_cells)),
        "n_hd_like_all_four_minimum_p_same_ge_095": int((hd_cells["minimum_pairwise_p_same"] >= P_SAME_HIGH_CONF).sum()),
        "persistent_hd_cells_csv": str(OUT / "four_session_hd_persistent_cells_ps100.csv"),
        "persistent_hd_cells": hd_cells.to_dict(orient="records"),
        "population_vector_analysis": {
            "cell_population": "all identities present in all four sessions and MVL >= threshold in all four sessions",
            "n_cells": int(len(hd_cells)),
            "curve_preprocessing": "smoothed tuning curves are peak-normalized within each cell/session before PV correlation",
            "pairwise_results": pv_records,
        },
        "sessions": [{"day": DAY_LABELS[i], "role": ROLE_LABELS[i], "scan": SCANS[i]} for i in range(len(SCANS))],
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# Four-session persistent HD-like cells and PV analysis\n\n"
        "Counts four-session registered identities that remain exploratory HD-like across all four ps100 sessions, then computes pairwise population-vector correlations from that persistent HD-like set.\n",
        encoding="utf-8",
    )
    print(f"Saved {stem} to {OUT}")
    print(f"all-four registered: {len(cells)}")
    print(f"HD-like all four: {len(hd_cells)}")
    print(f"HD-like all four and min P_same >= 0.95: {(hd_cells['minimum_pairwise_p_same'] >= P_SAME_HIGH_CONF).sum()}")


if __name__ == "__main__":
    main()
