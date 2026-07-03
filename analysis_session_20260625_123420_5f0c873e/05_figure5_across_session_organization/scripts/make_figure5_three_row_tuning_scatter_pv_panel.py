"""Build a 3-row matched tuning + PD scatter + PV-correlation Figure 5 panel."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
FIG3 = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))

from make_hd_candidate_gallery import tuning_metrics  # noqa: E402
from make_hd_poster_figures import closed, load_session, scan_dir_for  # noqa: E402


CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"
SOURCE_JSON = OUT / "fig_f5_4_three_row_tuning_scatter_panel_top_min_mvl.json"

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])
N_SHUFFLE = 1000
SHUFFLE_SEED = 20260629

C_SESSION_1 = "#0072B2"
C_SESSION_2 = "#D55E00"
C_BOTH = "#5a8cb5"
C_EITHER = "#9e9e9e"
C_NON_HD = "#e8e8e8"
C_ROT = "#4d4d4d"
C_DIAG = "#bdbdbd"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "xtick.major.width": CFG["style"]["tick_width"],
    "ytick.major.width": CFG["style"]["tick_width"],
    "xtick.major.size": CFG["style"]["tick_length"],
    "ytick.major.size": CFG["style"]["tick_length"],
    "xtick.direction": "out",
    "ytick.direction": "out",
    "svg.fonttype": CFG["style"]["svg_fonttype"],
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def shifted_line(ax: plt.Axes, shift: float) -> None:
    xs = np.linspace(0, 360, 721)
    ys = (xs + shift) % 360
    jumps = np.where(np.abs(np.diff(ys)) > 180)[0] + 1
    for seg in np.split(np.column_stack([xs, ys]), jumps):
        ax.plot(seg[:, 0], seg[:, 1], color=C_ROT, lw=LW, ls="--", alpha=0.82, zorder=4)


def style_small_polar(ax: plt.Axes) -> None:
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0, 180]))
    ax.set_xticklabels(["0", "180"], fontsize=FS_SMALL)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.05)
    ax.grid(color="#d9d9d9", lw=0.75)


def metrics_for(scan: str, roi: int, cache: dict[str, dict]) -> dict:
    if scan not in cache:
        cache[scan] = load_session(scan_dir_for(scan))
    session = cache[scan]
    return tuning_metrics(session["hd"], session["spike_rate"][:, roi], session["dt"])


def normalize_curve(values: np.ndarray) -> np.ndarray:
    v = np.asarray(values, float)
    vmax = np.nanmax(v) if np.isfinite(v).any() else np.nan
    return v / vmax if np.isfinite(vmax) and vmax > 0 else v


def draw_polar_example(ax: plt.Axes, cell: pd.Series, session_cache: dict[str, dict]) -> dict:
    m1 = metrics_for(cell["scan_1"], int(cell["original_roi_1"]), session_cache)
    m2 = metrics_for(cell["scan_2"], int(cell["original_roi_2"]), session_cache)
    x1, y1 = closed(m1)
    x2, y2 = closed(m2)
    ax.plot(x1, y1, color=C_SESSION_1, lw=LW_THICK)
    ax.plot(x2, y2, color=C_SESSION_2, lw=LW_THICK)
    style_small_polar(ax)
    ax.set_title(
        f"ΔPD {cell['delta_pd_deg']:+.1f} deg\n"
        f"MVL {cell['mvl_1']:.2f}->{cell['mvl_2']:.2f}",
        fontsize=FS_SMALL,
        pad=8,
    )
    return {
        "cellreg_registered_row": int(cell["cellreg_registered_row"]),
        "filtered_index_1": int(cell["filtered_index_1"]),
        "filtered_index_2": int(cell["filtered_index_2"]),
        "original_roi_1": int(cell["original_roi_1"]),
        "original_roi_2": int(cell["original_roi_2"]),
        "cell_name_1": str(cell["cell_name_1"]),
        "cell_name_2": str(cell["cell_name_2"]),
        "delta_pd_deg": float(cell["delta_pd_deg"]),
        "mvl_1": float(cell["mvl_1"]),
        "mvl_2": float(cell["mvl_2"]),
        "p_same": float(cell["p_same"]),
    }


def draw_scatter(ax: plt.Axes, pair: pd.Series, cells: pd.DataFrame, show_ylabel: bool) -> None:
    sub = cells[cells["pair_label"] == pair["pair_label"]].copy()
    hd_both = sub[sub["exploratory_hd_both"] == True]
    hd_either = sub[(sub["exploratory_hd_either"] == True) & (sub["exploratory_hd_both"] != True)]
    non_hd = sub[sub["exploratory_hd_either"] != True]

    ax.scatter(non_hd["pd_deg_1"], non_hd["pd_deg_2"], s=10, color=C_NON_HD, edgecolors="none", alpha=0.42, zorder=1, rasterized=True)
    ax.scatter(hd_either["pd_deg_1"], hd_either["pd_deg_2"], s=22, color=C_EITHER, edgecolors="white", linewidths=0.35, alpha=0.72, zorder=2)
    ax.scatter(hd_both["pd_deg_1"], hd_both["pd_deg_2"], s=42, color=C_BOTH, edgecolors="white", linewidths=0.55, alpha=0.96, zorder=3)
    ax.plot([0, 360], [0, 360], color=C_DIAG, lw=1.0, ls=":", zorder=0)
    shifted_line(ax, float(pair["mean_delta_pd_all_deg"]))

    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("session 1 PD (deg)", fontsize=FS)
    ax.set_ylabel("session 2 PD (deg)" if show_ylabel else "", fontsize=FS)
    ax.set_title(
        f"mean ΔPD {pair['mean_delta_pd_all_deg']:+.1f} deg | "
        f"R {pair['resultant_R_all']:.2f} | n {int(pair['n_exploratory_hd_both'])}",
        fontsize=FS,
        pad=8,
    )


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


def shift_line_statistic(matrix: np.ndarray, shift_deg: float) -> float:
    if not np.isfinite(shift_deg):
        return np.nan
    n_bins = matrix.shape[0]
    shift_bins = int(np.round(shift_deg / (360.0 / n_bins))) % n_bins
    values = [matrix[(i + shift_bins) % n_bins, i] for i in range(n_bins)]
    values = np.asarray(values, float)
    return float(np.nanmean(values)) if np.isfinite(values).any() else np.nan


def shift_line_statistic_from_curves(arr1: np.ndarray, arr2: np.ndarray, shift_deg: float) -> float:
    if not np.isfinite(shift_deg):
        return np.nan
    n_bins = arr1.shape[1]
    shift_bins = int(np.round(shift_deg / (360.0 / n_bins))) % n_bins
    values = [corrcoef_pair(arr1[:, i], arr2[:, (i + shift_bins) % n_bins]) for i in range(n_bins)]
    values = np.asarray(values, float)
    return float(np.nanmean(values)) if np.isfinite(values).any() else np.nan


def pv_shift_from_matrix(matrix: np.ndarray, centers_deg: np.ndarray) -> tuple[float, float]:
    best_j = np.nanargmax(np.where(np.isfinite(matrix), matrix, -np.inf), axis=0)
    deltas = ((centers_deg[best_j] - centers_deg + 180.0) % 360.0) - 180.0
    weights = np.nanmax(matrix, axis=0)
    good = np.isfinite(deltas) & np.isfinite(weights) & (weights > 0)
    if good.any():
        z = np.sum(weights[good] * np.exp(1j * np.deg2rad(deltas[good]))) / np.sum(weights[good])
        return float(np.degrees(np.angle(z))), float(abs(z))
    return np.nan, np.nan


def circular_shift_shuffle_pvalue(
    arr1: np.ndarray,
    arr2: np.ndarray,
    observed_shift_deg: float,
    observed_statistic: float,
    rng: np.random.Generator,
    n_shuffle: int = N_SHUFFLE,
) -> dict:
    if not np.isfinite(observed_shift_deg) or not np.isfinite(observed_statistic):
        return {
            "p_value": np.nan,
            "n_shuffle": int(n_shuffle),
            "observed_shift_line_mean_correlation": observed_statistic,
            "shuffle_mean": np.nan,
            "shuffle_sd": np.nan,
            "shuffle_ge_observed": 0,
        }
    n_cells, n_bins = arr2.shape
    shuffled_stats = np.full(n_shuffle, np.nan)
    for shuffle_i in range(n_shuffle):
        shifts = rng.integers(0, n_bins, size=n_cells)
        shifted = np.vstack([np.roll(arr2[cell_i], int(shifts[cell_i])) for cell_i in range(n_cells)])
        shuffled_stats[shuffle_i] = shift_line_statistic_from_curves(arr1, shifted, observed_shift_deg)
    good = np.isfinite(shuffled_stats)
    ge = int(np.sum(shuffled_stats[good] >= observed_statistic))
    p_value = float((1 + ge) / (1 + int(np.sum(good)))) if good.any() else np.nan
    return {
        "p_value": p_value,
        "n_shuffle": int(n_shuffle),
        "observed_shift_line_mean_correlation": float(observed_statistic),
        "shuffle_mean": float(np.nanmean(shuffled_stats)) if good.any() else np.nan,
        "shuffle_sd": float(np.nanstd(shuffled_stats, ddof=1)) if int(np.sum(good)) > 1 else np.nan,
        "shuffle_ge_observed": ge,
    }


def stable_seed(label: str) -> int:
    return SHUFFLE_SEED + (sum((i + 1) * ord(ch) for i, ch in enumerate(label)) % 1_000_000)


def pv_correlation(pair: pd.Series, cells: pd.DataFrame, session_cache: dict[str, dict]) -> dict:
    sub = cells[
        (cells["pair_label"] == pair["pair_label"])
        & (cells["exploratory_hd_both"] == True)
    ].copy()
    curves1 = []
    curves2 = []
    centers_deg = None
    for _, cell in sub.iterrows():
        m1 = metrics_for(cell["scan_1"], int(cell["original_roi_1"]), session_cache)
        m2 = metrics_for(cell["scan_2"], int(cell["original_roi_2"]), session_cache)
        c1 = normalize_curve(np.asarray(m1["rate_smooth"], float))
        c2 = normalize_curve(np.asarray(m2["rate_smooth"], float))
        curves1.append(c1)
        curves2.append(c2)
        if centers_deg is None:
            centers_deg = np.degrees(np.asarray(m1["centers"], float)) % 360
    if not curves1:
        return {
            "matrix": np.full((60, 60), np.nan),
            "n": 0,
            "shift_deg": np.nan,
            "resultant_R": np.nan,
            "peak_corr": np.nan,
            "shift_line_mean_correlation": np.nan,
            "shuffle": circular_shift_shuffle_pvalue(
                np.empty((0, 60)),
                np.empty((0, 60)),
                np.nan,
                np.nan,
                np.random.default_rng(SHUFFLE_SEED),
            ),
        }
    arr1 = np.vstack(curves1)
    arr2 = np.vstack(curves2)
    n_bins = arr1.shape[1]
    centers = centers_deg if centers_deg is not None else np.linspace(0, 360, n_bins, endpoint=False)
    matrix = pv_matrix(arr1, arr2)
    shift, resultant = pv_shift_from_matrix(matrix, centers)
    shift_stat = shift_line_statistic(matrix, shift)
    shuffle = circular_shift_shuffle_pvalue(
        arr1,
        arr2,
        shift,
        shift_stat,
        np.random.default_rng(stable_seed(str(pair["pair_label"]))),
    )
    return {
        "matrix": matrix,
        "n": int(len(curves1)),
        "shift_deg": shift,
        "resultant_R": resultant,
        "peak_corr": float(np.nanmax(matrix)),
        "shift_line_mean_correlation": shift_stat,
        "shuffle": shuffle,
    }


def draw_pv(ax: plt.Axes, pair: pd.Series, cells: pd.DataFrame, session_cache: dict[str, dict], show_ylabel: bool) -> dict:
    pv = pv_correlation(pair, cells, session_cache)
    im = ax.imshow(
        pv["matrix"],
        origin="lower",
        extent=[0, 360, 0, 360],
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        interpolation="nearest",
        aspect="equal",
    )
    ax.plot([0, 360], [0, 360], color=C_DIAG, lw=1.0, ls=":", zorder=3)
    shifted_line(ax, float(pair["mean_delta_pd_all_deg"]))
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("session 1 angle (deg)", fontsize=FS)
    ax.set_ylabel("session 2 angle (deg)" if show_ylabel else "", fontsize=FS)
    ax.set_title(
        f"PV corr | shift {pv['shift_deg']:+.1f} deg | "
        f"R {pv['resultant_R']:.2f} | n {pv['n']}",
        fontsize=FS,
        pad=8,
    )
    return {
        "n_cells": pv["n"],
        "pv_shift_deg": pv["shift_deg"],
        "pv_resultant_R": pv["resultant_R"],
        "peak_correlation": pv["peak_corr"],
        "shift_line_mean_correlation": pv["shift_line_mean_correlation"],
        "circular_shift_shuffle": pv["shuffle"],
        "matrix_min": float(np.nanmin(pv["matrix"])),
        "matrix_max": float(np.nanmax(pv["matrix"])),
    }


def main() -> None:
    source = json.loads(SOURCE_JSON.read_text(encoding="utf-8"))
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    session_cache: dict[str, dict] = {}

    fig = plt.figure(figsize=(18.6, 12.0))
    gs = gridspec.GridSpec(
        3,
        6,
        figure=fig,
        width_ratios=[0.86, 0.86, 0.86, 1.08, 1.08, 0.055],
        height_ratios=[1.0, 1.0, 1.0],
        wspace=0.38,
        hspace=0.62,
    )

    payload_rows = []
    for r, row in enumerate(source["rows"]):
        pair = pairs[pairs["pair_label"] == row["pair_label"]].iloc[0]
        example_records = []
        for c, example in enumerate(row["polar_examples"]):
            hit = cells[
                (cells["pair_label"] == row["pair_label"])
                & (cells["cellreg_registered_row"] == int(example["cellreg_registered_row"]))
            ]
            if len(hit) != 1:
                raise RuntimeError(f"Expected one matching example cell, found {len(hit)} for {row['pair_label']}")
            ax = fig.add_subplot(gs[r, c], projection="polar")
            example_records.append(draw_polar_example(ax, hit.iloc[0], session_cache))
            if c == 0:
                ax.text(
                    -0.36,
                    0.50,
                    f"{row['row_label']}\n{row['detail']}",
                    transform=ax.transAxes,
                    rotation=90,
                    ha="center",
                    va="center",
                    fontsize=FS,
                    weight="bold",
                )

        ax_scatter = fig.add_subplot(gs[r, 3])
        draw_scatter(ax_scatter, pair, cells, show_ylabel=True)

        ax_pv = fig.add_subplot(gs[r, 4])
        pv_record = draw_pv(ax_pv, pair, cells, session_cache, show_ylabel=True)

        payload_rows.append({
            "pair_label": row["pair_label"],
            "row_label": row["row_label"],
            "detail": row["detail"],
            "scan_1": row["scan_1"],
            "scan_2": row["scan_2"],
            "mean_delta_pd_deg": float(pair["mean_delta_pd_all_deg"]),
            "resultant_R": float(pair["resultant_R_all"]),
            "n_hd_like_both": int(pair["n_exploratory_hd_both"]),
            "polar_examples": example_records,
            "population_vector_correlation": pv_record,
        })

    cax = fig.add_subplot(gs[:, 5])
    sm = plt.cm.ScalarMappable(cmap="RdBu_r", norm=plt.Normalize(vmin=-1, vmax=1))
    sm.set_array([])
    cbar = fig.colorbar(sm, cax=cax)
    cbar.set_label("PV correlation", fontsize=FS)
    cbar.set_ticks([-1, 0, 1])
    cbar.ax.tick_params(labelsize=FS)

    handles = [
        mlines.Line2D([0], [0], color=C_SESSION_1, lw=LW_THICK, label="session 1 tuning"),
        mlines.Line2D([0], [0], color=C_SESSION_2, lw=LW_THICK, label="session 2 tuning"),
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BOTH, markeredgecolor="white", markersize=8, label="HD-like in both"),
        mlines.Line2D([0], [0], color=C_ROT, lw=LW, ls="--", label="mean PD shift"),
        mlines.Line2D([0], [0], color=C_DIAG, lw=1.0, ls=":", label="no shift"),
    ]
    fig.legend(handles=handles, frameon=False, loc="lower center", ncol=5, fontsize=FS_SMALL, bbox_to_anchor=(0.53, 0.01))
    fig.subplots_adjust(left=0.075, right=0.99, top=0.94, bottom=0.10)

    stem = "fig_f5_4_three_row_tuning_scatter_pv_panel_top_min_mvl"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "source_examples_json": str(SOURCE_JSON),
        "layout": "three rows; three matched-cell polar tuning examples, one PD alignment scatter, and one population-vector correlation matrix per row",
        "critical_mapping": "CellReg 1-based curated/iscell-filtered position -> cell_idx.npy -> original_roi_* full aligned ROI; polar/PV curves are computed from original_roi_*, not filtered_index_*",
        "population_vector_correlation": "For each pair, the same HD-like-in-both matched-cell population summarized in the PD scatter title is used. Each cell's smoothed tuning curve is peak-normalized within session; each matrix pixel is the Pearson correlation between the session-1 population vector at one angular bin and the session-2 population vector at another angular bin.",
        "population_vector_shuffle_test": {
            "method": "Within each shuffle, every matched cell's session-2 tuning curve is circularly shifted by an independently sampled random angle-bin offset. The observed statistic is the mean PV correlation along the fitted PV shift line. The p-value is (1 + number of shuffled statistics >= observed) / (1 + number of valid shuffles).",
            "n_shuffle": N_SHUFFLE,
            "seed_base": SHUFFLE_SEED,
        },
        "rows": payload_rows,
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# Three-row tuning/scatter/PV panel\n\n"
        "Five-column version of the top-min-MVL example panel. The new rightmost column shows population-vector correlation matrices computed from high-confidence matched HD-like cells in both sessions.\n",
        encoding="utf-8",
    )
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
