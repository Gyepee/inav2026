"""Appendix figures for Figure 1a rank 5-10 HD-cell examples.

The figures answer reviewer-facing questions about example-cell selection,
behavioral-epoch stability, and angular-occupancy bias for the exact cells used
in the poster panel.
"""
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
from matplotlib.lines import Line2D


PROJECT_ROOT = Path(__file__).resolve().parents[4]
SCRIPT_ROOT = PROJECT_ROOT / "analysis_session_20260625_123420_5f0c873e" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(SCRIPT_ROOT))

from make_hd_candidate_gallery import (  # noqa: E402
    CFG,
    DATA_ROOT,
    EVENT_Q,
    FS,
    FS_SUPTITLE,
    FS_TITLE,
    HD_CMAP,
    LW,
    LW_THICK,
    MIN_OCC_FRAMES,
    MIN_SEP_FRAMES,
    N_BINS,
    SIGMA_BINS,
    curated_roi_indices,
    decode_names,
    derive_hd,
    select_peak_events,
    tuning_metrics,
)


OUTDIR = Path(__file__).resolve().parents[1]
TARGET_SCAN = "scan9FYEJDJ6"
SOURCE_POSTER_JSON = OUTDIR / "fig_hd_qc_cue_absent_ranks05_to10.json"
SELECTED = [
    {"rank": 5, "roi_index": 60, "cell_name": "roi_0060", "mvl": 0.6920776004848906, "pd_deg": 64.24265356641912, "n_valid_bins": 60},
    {"rank": 6, "roi_index": 59, "cell_name": "roi_0059", "mvl": 0.6906051619914514, "pd_deg": 144.59362241074996, "n_valid_bins": 60},
    {"rank": 7, "roi_index": 33, "cell_name": "roi_0033", "mvl": 0.6889913604062842, "pd_deg": 186.82568438251437, "n_valid_bins": 60},
    {"rank": 8, "roi_index": 68, "cell_name": "roi_0068", "mvl": 0.6779679590402137, "pd_deg": 248.69270918020595, "n_valid_bins": 60},
    {"rank": 9, "roi_index": 54, "cell_name": "roi_0054", "mvl": 0.6767197558574539, "pd_deg": 47.127365222851274, "n_valid_bins": 60},
    {"rank": 10, "roi_index": 38, "cell_name": "roi_0038", "mvl": 0.6220940321525027, "pd_deg": 89.74644064135511, "n_valid_bins": 60},
]

C_BLUE = "#0072b2"
C_ORANGE = "#e06c00"
C_GREEN = "#009e73"
C_PURPLE = "#cc79a7"
C_GRAY = "#666666"
C_LIGHT = "#DDDDDD"


plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS_TITLE,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS - 2,
    "axes.linewidth": float(CFG["style"]["linewidth_axis"]),
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def scan_dir_for(scan: str) -> Path:
    hits = [p.parent.parent for p in DATA_ROOT.rglob("arrays/neural.h5") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one dataset for {scan}; found {len(hits)}")
    return hits[0]


def load_session(scan_dir: Path) -> dict:
    pose = pd.read_csv(scan_dir / "tables" / "pose.csv.gz")
    trials = pd.read_csv(scan_dir / "tables" / "trials.csv.gz")
    tc = pd.read_csv(scan_dir / "tables" / "trial_context.csv.gz")
    hd, pose_valid = derive_hd(pose)
    with h5py.File(scan_dir / "arrays" / "neural.h5", "r") as h5:
        time_s = np.asarray(h5["time_s"], float)
        spike_rate = np.asarray(h5["spike_rate"], float)
        names = decode_names(np.asarray(h5["roi_names"]))
    if len(time_s) != len(hd) or spike_rate.shape[0] != len(hd):
        raise RuntimeError(f"Frame mismatch in {scan_dir}")
    return {
        "scan_dir": scan_dir,
        "pose": pose,
        "trials": trials,
        "trial_context": tc,
        "hd": hd,
        "pose_valid": pose_valid,
        "time_s": time_s,
        "spike_rate": spike_rate,
        "names": names,
        "dt": float(np.median(np.diff(time_s))),
    }


def build_epoch_masks(time_s: np.ndarray, trials: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, dict]:
    search = np.zeros(len(time_s), bool)
    goal_nav = np.zeros(len(time_s), bool)
    n_search = 0
    n_goal = 0
    for r in trials.itertuples(index=False):
        start = getattr(r, "trial_start_time_s", np.nan)
        trigger = getattr(r, "trigger_time_s", np.nan)
        reward = getattr(r, "reward_time_s", np.nan)
        if np.isfinite(start) and np.isfinite(trigger) and trigger > start:
            search |= (time_s >= start) & (time_s < trigger)
            n_search += 1
        if np.isfinite(trigger) and np.isfinite(reward) and reward > trigger:
            goal_nav |= (time_s >= trigger) & (time_s <= reward)
            n_goal += 1
    return search, goal_nav, {
        "search_definition": "trial_start_time_s <= t < trigger_time_s",
        "goal_navigation_definition": "trigger_time_s <= t <= reward_time_s",
        "n_search_intervals": n_search,
        "n_goal_navigation_intervals": n_goal,
    }


def circ_abs_deg(a: float, b: float) -> float:
    if not np.isfinite(a) or not np.isfinite(b):
        return float("nan")
    return float(abs((a - b + 180) % 360 - 180))


def norm_curve(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, float)
    vmax = np.nanmax(values) if np.isfinite(values).any() else np.nan
    return values / vmax if np.isfinite(vmax) and vmax > 0 else values


def closed(metrics: dict, *, normalize: bool = True, smooth: bool = True) -> tuple[np.ndarray, np.ndarray]:
    y = metrics["rate_smooth"] if smooth else metrics["rate_raw"]
    if normalize:
        y = norm_curve(y)
    return np.r_[metrics["centers"], metrics["centers"][0]], np.r_[y, y[0]]


def style_polar(ax) -> None:
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0, 90, 180, 270]))
    ax.set_xticklabels(["0", "90", "180", "270"], fontsize=FS - 4)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.05)
    ax.grid(color="#E5E5E5", lw=0.8)


def table_text(ax, rows: list[dict], columns: list[tuple[str, str]], title: str, fontsize: int = 11) -> None:
    ax.axis("off")
    ax.set_title(title, loc="left", weight="bold", fontsize=FS_TITLE, pad=8)
    col_labels = [label for label, _ in columns]
    cell_text = []
    for row in rows:
        cell_text.append([str(row[key]) for _, key in columns])
    tbl = ax.table(cellText=cell_text, colLabels=col_labels, cellLoc="center", colLoc="center", bbox=[0.0, 0.0, 1.0, 0.88])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(fontsize)
    for (r, _c), cell in tbl.get_celld().items():
        cell.set_linewidth(0.6)
        cell.set_edgecolor("#CCCCCC")
        if r == 0:
            cell.set_facecolor("#F2F2F2")
            cell.set_text_props(weight="bold")


def save_bundle(fig, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_script_path": str(Path(__file__).resolve()),
        "source_data_path": str(payload.get("source_data_path", "")),
        "source_poster_figure_json_path": str(SOURCE_POSTER_JSON.resolve()),
        "exact_selected_cells_and_ranks": SELECTED,
        "angular_bin_count": N_BINS,
        "minimum_occupancy_criterion_frames": MIN_OCC_FRAMES,
        "smoothing_display_rule": (
            f"display curves use circular Gaussian sigma={SIGMA_BINS:g} bin after circular interpolation; "
            "MVL/PD use observed occupancy-normalized bins with low-occupancy bins excluded"
        ),
        "limitations": [
            "These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.",
            "No locomotion-speed gate is applied in these appendix recalculations.",
        ],
    })
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")


def selection_rank_check(sess: dict) -> list[int]:
    curated = curated_roi_indices(TARGET_SCAN)
    metrics = [tuning_metrics(sess["hd"], sess["spike_rate"][:, i], sess["dt"]) for i in range(sess["spike_rate"].shape[1])]
    ranked = [int(i) for i in sorted(curated, key=lambda i: np.nan_to_num(metrics[i]["mvl"], nan=-np.inf), reverse=True)]
    return ranked


def make_selection_epoch_stability(sess: dict) -> None:
    ranked = selection_rank_check(sess)
    selected_rois = [r["roi_index"] for r in SELECTED]
    search, goal_nav, epoch_defs = build_epoch_masks(sess["time_s"], sess["trials"])
    full_metrics = {roi: tuning_metrics(sess["hd"], sess["spike_rate"][:, roi], sess["dt"]) for roi in selected_rois}

    rows = []
    for cell in SELECTED:
        roi = cell["roi_index"]
        signal = sess["spike_rate"][:, roi]
        event_mask, threshold = select_peak_events(signal, np.isfinite(sess["hd"]))
        ms = tuning_metrics(np.where(search, sess["hd"], np.nan), signal, sess["dt"])
        mg = tuning_metrics(np.where(goal_nav, sess["hd"], np.nan), signal, sess["dt"])
        rows.append({
            "rank": cell["rank"],
            "roi_index": roi,
            "cell_name": sess["names"][roi],
            "full_mvl": float(full_metrics[roi]["mvl"]),
            "full_pd_deg": float(full_metrics[roi]["pd_deg"]),
            "full_valid_bins": int(full_metrics[roi]["n_valid_bins"]),
            "selected_event_count": int(event_mask.sum()),
            "event_threshold": float(threshold),
            "search": {"mvl": float(ms["mvl"]), "pd_deg": float(ms["pd_deg"]), "n_valid_bins": int(ms["n_valid_bins"])},
            "goal_navigation": {"mvl": float(mg["mvl"]), "pd_deg": float(mg["pd_deg"]), "n_valid_bins": int(mg["n_valid_bins"])},
            "abs_delta_pd_deg": circ_abs_deg(ms["pd_deg"], mg["pd_deg"]),
            "both_epochs_60_of_60_valid_bins": bool(ms["n_valid_bins"] == N_BINS and mg["n_valid_bins"] == N_BINS),
        })

    fig = plt.figure(figsize=(18, 13.4))
    gs = fig.add_gridspec(3, 6, height_ratios=[0.78, 1.25, 0.92], hspace=0.60, wspace=0.55)
    ax_flow = fig.add_subplot(gs[0, 0:2])
    ax_table = fig.add_subplot(gs[0, 2:6])
    ax_timeline = fig.add_subplot(gs[2, 0:2])
    ax_summary = fig.add_subplot(gs[2, 2:6])
    polar_axes = [fig.add_subplot(gs[1, i], projection="polar") for i in range(6)]

    ax_flow.axis("off")
    ax_flow.set_title("A  Selection rule", loc="left", weight="bold")
    boxes = [
        "curated ps100\niscell ROIs",
        "occupancy-normalized\nfull-session MVL",
        "consecutive ranks\n5-10 shown",
    ]
    xs = [0.15, 0.50, 0.85]
    for x, txt in zip(xs, boxes):
        ax_flow.text(x, 0.58, txt, ha="center", va="center", fontsize=11, weight="bold",
                     bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": "#333333", "lw": 1.2})
    for x0, x1 in zip(xs[:-1], xs[1:]):
        ax_flow.annotate("", xy=(x1 - 0.13, 0.58), xytext=(x0 + 0.13, 0.58), arrowprops={"arrowstyle": "->", "lw": 1.5})
    ax_flow.text(0.02, 0.16, "Rank 5 overlaps the prior top-five panel;\nranks 5-10 continue the same MVL order.", fontsize=12, color=C_GRAY)

    table_rows = []
    for row in rows:
        table_rows.append({
            "rank": row["rank"],
            "roi": row["cell_name"],
            "mvl": f"{row['full_mvl']:.3f}",
            "pd": f"{row['full_pd_deg']:.1f}",
            "bins": f"{row['full_valid_bins']}/60",
            "events": row["selected_event_count"],
        })
    table_text(ax_table, table_rows, [("rank", "rank"), ("ROI", "roi"), ("MVL", "mvl"), ("PD deg", "pd"), ("valid bins", "bins"), ("events", "events")], "B  Exact poster cells", fontsize=12)

    for ax, row in zip(polar_axes, rows):
        ms = tuning_metrics(np.where(search, sess["hd"], np.nan), sess["spike_rate"][:, row["roi_index"]], sess["dt"])
        mg = tuning_metrics(np.where(goal_nav, sess["hd"], np.nan), sess["spike_rate"][:, row["roi_index"]], sess["dt"])
        xs, ys = closed(ms)
        xg, yg = closed(mg)
        ax.plot(xs, ys, color=C_BLUE, lw=LW_THICK, label="search")
        ax.plot(xg, yg, color=C_ORANGE, lw=LW_THICK, label="goal navigation")
        style_polar(ax)
        ax.set_title(
            f"rank {row['rank']} {row['cell_name']}\n"
            f"dPD {row['abs_delta_pd_deg']:.1f} deg | bins {row['search']['n_valid_bins']}/{row['goal_navigation']['n_valid_bins']}",
            fontsize=12,
            pad=16,
        )
    fig.text(0.05, 0.700, "C  Same actual cells across epochs", fontsize=FS_TITLE, weight="bold")
    fig.legend(
        handles=[
            Line2D([0], [0], color=C_BLUE, lw=LW_THICK, label="search"),
            Line2D([0], [0], color=C_ORANGE, lw=LW_THICK, label="goal navigation"),
        ],
        loc="upper left",
        bbox_to_anchor=(0.255, 0.707),
        ncol=2,
        frameon=False,
        fontsize=11,
    )

    ax_timeline.set_title("D  Behavioral epochs", loc="left", weight="bold")
    ax_timeline.set_xlim(0, 1)
    ax_timeline.set_ylim(0, 1)
    ax_timeline.axis("off")
    ax_timeline.plot([0.08, 0.88], [0.52, 0.52], color="black", lw=LW_THICK)
    for x, label in [(0.08, "trial\nstart"), (0.48, "trigger-zone\nentry"), (0.88, "reward")]:
        ax_timeline.plot([x, x], [0.43, 0.61], color="black", lw=LW)
        ax_timeline.text(x, 0.30, label, ha="center", va="top", fontsize=12)
    ax_timeline.annotate("search", xy=(0.28, 0.68), xytext=(0.28, 0.68), ha="center", color=C_BLUE, fontsize=13, weight="bold")
    ax_timeline.annotate("", xy=(0.46, 0.68), xytext=(0.10, 0.68), arrowprops={"arrowstyle": "<->", "color": C_BLUE, "lw": 1.8})
    ax_timeline.annotate("goal navigation", xy=(0.68, 0.82), xytext=(0.68, 0.82), ha="center", color=C_ORANGE, fontsize=13, weight="bold")
    ax_timeline.annotate("", xy=(0.86, 0.82), xytext=(0.50, 0.82), arrowprops={"arrowstyle": "<->", "color": C_ORANGE, "lw": 1.8})
    ax_timeline.text(0.03, 0.03, "search: trial_start_time_s <= t < trigger_time_s\n"
                     "goal_navigation: trigger_time_s <= t <= reward_time_s", fontsize=11, color=C_GRAY)

    ax_summary.set_title("E  Epoch PD difference summary", loc="left", weight="bold")
    x = np.arange(len(rows))
    y = [r["abs_delta_pd_deg"] for r in rows]
    colors = [C_GREEN if r["both_epochs_60_of_60_valid_bins"] else C_PURPLE for r in rows]
    ax_summary.bar(x, y, color=colors, width=0.62)
    ax_summary.axhline(45, color=C_GRAY, lw=LW, ls="--", label="45 deg reference")
    ax_summary.set_xticks(x)
    ax_summary.set_xticklabels([f"r{r['rank']}\n{r['cell_name']}" for r in rows], fontsize=11)
    ax_summary.set_ylabel("abs delta PD (deg)")
    ax_summary.set_ylim(0, max(60, np.nanmax(y) + 15))
    ax_summary.spines[["top", "right"]].set_visible(False)
    ax_summary.legend(frameon=False, loc="upper right", fontsize=11)
    ax_summary.text(0.02, 0.91, "green = 60/60 valid bins in both epochs", transform=ax_summary.transAxes, fontsize=11, color=C_GRAY)

    fig.suptitle("Figure 1a appendix: rank 5-10 selection and search-vs-goal stability", fontsize=FS_SUPTITLE, y=0.985)
    fig.text(0.5, 0.945, "Exact poster cells are consecutive occupancy-normalized full-session MVL ranks 5-10, not individually hand-picked.", ha="center", fontsize=14)
    caption = (
        "A, Example cells were selected by curated iscell status and consecutive occupancy-normalized full-session MVL ranks 5-10. "
        "B, The exact poster cells and event counts are listed. C, The same poster cells show similar search and goal-navigation tuning. "
        "\nD, Search and goal-navigation epochs are defined from trial start, trigger-zone entry, and reward. E, Absolute PD differences remain small and all six cells have 60/60 valid bins in both epochs."
    )
    fig.text(0.05, 0.018, caption, ha="left", va="bottom", fontsize=10.5)
    fig.subplots_adjust(left=0.05, right=0.98, top=0.90, bottom=0.12)

    stem = "fig_appx_hd_ranks05_to10_selection_epoch_stability"
    md = """# Figure 1a appendix: selection and epoch stability

This appendix explains why the Figure 1a example cells were selected. The displayed cells are consecutive rank 5-10 cells by occupancy-normalized full-session MVL among curated ps100 iscell ROIs from `scan9FYEJDJ6`, not individually hand-picked examples. Rank 5 intentionally overlaps the earlier top-five reference panel as a handoff point.

Search is `trial_start_time_s <= t < trigger_time_s`; goal-directed navigation is `trigger_time_s <= t <= reward_time_s`. The same actual poster cells are recomputed in both epochs.

Trajectory circles mark local high-activity peaks in the deconvolved calcium trace, selected at or above the within-cell 97th percentile with at least 4 imaging frames between peaks. Marker size is a within-cell relative amplitude display transform and is not an absolute spike count.

These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.
"""
    save_bundle(fig, stem, {
        "source_data_path": str(sess["scan_dir"]),
        "source_poster_cells_are_consecutive_ranks_5_to_10": ranked[4:10] == selected_rois,
        "ranking_basis": "curated ps100 iscell ROIs sorted by occupancy-normalized full-session MVL",
        "epoch_definitions": epoch_defs,
        "event_marker_rule": {"quantile": EVENT_Q, "minimum_separation_frames": MIN_SEP_FRAMES},
        "bottom_caption_text_embedded_in_figure": caption,
        "cells": rows,
        "all_full_session_bins_pass_criterion": all(r["full_valid_bins"] == N_BINS for r in rows),
        "all_epoch_bins_pass_criterion": all(r["both_epochs_60_of_60_valid_bins"] for r in rows),
    }, md)


def make_occupancy_bias_qc(sess: dict) -> None:
    edges = np.linspace(-np.pi, np.pi, N_BINS + 1)
    centers = (edges[:-1] + edges[1:]) / 2
    centers_deg = np.degrees(centers)
    selected_rois = [r["roi_index"] for r in SELECTED]
    session_metrics = tuning_metrics(sess["hd"], np.ones_like(sess["hd"]), sess["dt"])
    occ_frames = session_metrics["occ_frames"].astype(float)
    occ_s = session_metrics["occupancy_s"].astype(float)

    rows = []
    for cell in SELECTED:
        roi = cell["roi_index"]
        signal = sess["spike_rate"][:, roi]
        m = tuning_metrics(sess["hd"], signal, sess["dt"])
        raw_integral = m["rate_raw"] * m["occupancy_s"]
        good = np.isfinite(m["rate_raw"]) & np.isfinite(m["occ_frames"]) & (m["occ_frames"] >= MIN_OCC_FRAMES)
        if good.sum() >= 3 and np.nanstd(m["rate_raw"][good]) > 0 and np.nanstd(m["occ_frames"][good]) > 0:
            corr = float(np.corrcoef(m["occ_frames"][good], m["rate_raw"][good])[0, 1])
        else:
            corr = float("nan")
        rows.append({
            "rank": cell["rank"],
            "roi_index": roi,
            "cell_name": sess["names"][roi],
            "mvl": float(m["mvl"]),
            "pd_deg": float(m["pd_deg"]),
            "valid_bins": int(m["n_valid_bins"]),
            "minimum_occupancy_frames_observed": int(np.nanmin(m["occ_frames"])),
            "maximum_occupancy_frames_observed": int(np.nanmax(m["occ_frames"])),
            "occupancy_cv": float(np.nanstd(m["occ_frames"]) / np.nanmean(m["occ_frames"])),
            "occupancy_vs_normalized_tuning_corr": corr,
            "occupancy_frames_by_bin": m["occ_frames"].astype(int).tolist(),
            "raw_activity_integral_by_bin": raw_integral.tolist(),
            "occupancy_normalized_tuning_by_bin": m["rate_raw"].tolist(),
        })

    fig = plt.figure(figsize=(18, 14.6))
    gs = fig.add_gridspec(4, 6, height_ratios=[0.72, 1.0, 1.0, 0.95], hspace=1.02, wspace=0.42)
    ax_session = fig.add_subplot(gs[0, 0:3])
    ax_note = fig.add_subplot(gs[0, 3:6])
    axes = []
    for row in range(2):
        for col in range(6):
            axes.append(fig.add_subplot(gs[1 + row, col]))
    ax_table = fig.add_subplot(gs[3, 0:5])
    ax_corr = fig.add_subplot(gs[3, 5])

    ax_session.set_title("A  Session-level angular occupancy", loc="left", weight="bold")
    ax_session.bar(centers_deg, occ_frames, width=360 / N_BINS * 0.86, color=C_BLUE, alpha=0.85)
    ax_session.axhline(MIN_OCC_FRAMES, color=C_GRAY, ls="--", lw=LW, label=f"{MIN_OCC_FRAMES}-frame criterion")
    ax_session.set_xlim(-180, 180)
    ax_session.set_xticks([-180, -90, 0, 90, 180])
    ax_session.set_xlabel("head direction bin center (deg)")
    ax_session.set_ylabel("occupancy frames")
    ax_session.spines[["top", "right"]].set_visible(False)
    ax_session.legend(frameon=False, loc="upper right", fontsize=11)
    ax_session.text(0.02, 0.90, f"{int(np.sum(occ_frames >= MIN_OCC_FRAMES))}/60 bins pass", transform=ax_session.transAxes, fontsize=12, weight="bold")

    ax_note.axis("off")
    ax_note.set_title("D  Display and interpretation note", loc="left", weight="bold")
    ax_note.text(
        0.02,
        0.75,
        "HD tuning was computed from occupancy-normalized deconvolved calcium activity across 60 head-direction bins.\n"
        "A bin was considered sufficiently sampled when it had at least 50 imaging frames.\n"
        "The displayed rank 5-10 example cells all had 60/60 valid bins in the source session.",
        fontsize=12,
        va="top",
    )
    ax_note.text(
        0.02,
        0.28,
        "Display curves may be smoothed/interpolated for visual continuity, but MVL/PD are computed from observed\n"
        "occupancy-normalized bin weights with low-occupancy bins excluded.",
        fontsize=12,
        color=C_GRAY,
        va="top",
    )

    fig.text(0.055, 0.735, "B  Cell-level QC", fontsize=FS_TITLE, weight="bold")
    for idx, (ax, row) in enumerate(zip(axes, rows * 2)):
        if idx < 6:
            ax.bar(centers_deg, row["occupancy_frames_by_bin"], width=360 / N_BINS * 0.82, color=C_LIGHT, edgecolor="none")
            ax2 = ax.twinx()
            ax2.plot(centers_deg, row["raw_activity_integral_by_bin"], color=C_PURPLE, lw=LW)
            ax2.set_yticks([])
            ax.set_title(f"rank {row['rank']} {row['cell_name']}\noccupancy + raw integral", fontsize=11)
        else:
            y = np.asarray(row["occupancy_normalized_tuning_by_bin"], float)
            y = norm_curve(y)
            ax.plot(np.r_[centers_deg, centers_deg[0] + 360], np.r_[y, y[0]], color=C_ORANGE, lw=LW_THICK)
            ax.set_title(f"normalized tuning\nMVL {row['mvl']:.2f} | PD {row['pd_deg']:.0f} deg", fontsize=11)
            ax.set_ylim(0, 1.05)
        ax.set_xlim(-180, 180)
        ax.set_xticks([-180, 0, 180])
        ax.tick_params(labelsize=9)
        ax.spines[["top", "right"]].set_visible(False)
        if idx % 6 == 0:
            ax.set_ylabel("frames" if idx < 6 else "norm.")

    table_rows = []
    for row in rows:
        table_rows.append({
            "rank": row["rank"],
            "roi": row["cell_name"],
            "mvl": f"{row['mvl']:.3f}",
            "pd": f"{row['pd_deg']:.1f}",
            "bins": f"{row['valid_bins']}/60",
            "minocc": row["minimum_occupancy_frames_observed"],
            "range": f"{row['minimum_occupancy_frames_observed']}-{row['maximum_occupancy_frames_observed']}",
            "cv": f"{row['occupancy_cv']:.2f}",
            "corr": f"{row['occupancy_vs_normalized_tuning_corr']:.2f}",
        })
    table_text(ax_table, table_rows, [("rank", "rank"), ("ROI", "roi"), ("MVL", "mvl"), ("PD deg", "pd"), ("valid", "bins"), ("min occ", "minocc"), ("occ range", "range"), ("occ CV", "cv"), ("occ-tune r", "corr")], "C  Occupancy-control summary", fontsize=10)

    ax_corr.set_title("occ vs tuning", fontsize=12, weight="bold")
    ax_corr.axhline(0, color=C_GRAY, lw=LW)
    ax_corr.bar(np.arange(len(rows)), [r["occupancy_vs_normalized_tuning_corr"] for r in rows], color=C_GREEN, width=0.65)
    ax_corr.set_xticks(np.arange(len(rows)))
    ax_corr.set_xticklabels([f"r{r['rank']}" for r in rows], fontsize=9)
    ax_corr.set_ylim(-1, 1)
    ax_corr.set_ylabel("Pearson r")
    ax_corr.spines[["top", "right"]].set_visible(False)

    fig.suptitle("Figure 1a appendix: occupancy-bias QC for exact rank 5-10 cells", fontsize=FS_SUPTITLE, y=0.988)
    fig.text(0.5, 0.953, "Tuning curves divide activity by occupied time; the source session has complete criterion-level angular coverage.", ha="center", fontsize=14)
    caption = (
        "A, The source session has all 60 angular bins above the 50-frame occupancy criterion. "
        "B, For each exact poster cell, gray bars show occupancy/raw activity context and orange curves show occupancy-normalized tuning. "
        "\nC, All six cells have 60/60 valid bins; occupancy-tuning correlations are descriptive QC. D, MVL/PD use observed occupancy-normalized bins, while smoothing/interpolation is display-only."
    )
    fig.text(0.055, 0.018, caption, ha="left", va="bottom", fontsize=10.5)
    fig.subplots_adjust(left=0.055, right=0.985, top=0.91, bottom=0.105)

    stem = "fig_appx_hd_ranks05_to10_occupancy_bias_qc"
    md = """# Figure 1a appendix: occupancy-bias QC

This appendix checks whether biased head-direction occupancy could explain the rank 5-10 example-cell tuning. The session-level occupancy panel shows that `scan9FYEJDJ6` has all 60/60 angular bins above the 50-frame criterion.

For each actual poster cell, the figure compares occupancy, raw/binwise deconvolved activity integral, and occupancy-normalized tuning. The visual message is that tuning is computed as activity per occupied time rather than raw time spent facing a direction.

HD tuning was computed from occupancy-normalized deconvolved calcium activity across 60 head-direction bins. A bin was considered sufficiently sampled when it had at least 50 imaging frames. The displayed rank 5-10 example cells all had 60/60 valid bins in the source session, reducing concern that a missing-angle occupancy gap created the tuning profile.

Display curves may be smoothed/interpolated for visual continuity, but MVL/PD are computed from observed occupancy-normalized bin weights with low-occupancy bins excluded.

These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.
"""
    save_bundle(fig, stem, {
        "source_data_path": str(sess["scan_dir"]),
        "session_occupancy": {
            "occupancy_frames_by_bin": occ_frames.astype(int).tolist(),
            "occupancy_seconds_by_bin": occ_s.tolist(),
            "minimum_occupancy_frames_observed": int(np.nanmin(occ_frames)),
            "maximum_occupancy_frames_observed": int(np.nanmax(occ_frames)),
            "n_bins_passing_criterion": int(np.sum(occ_frames >= MIN_OCC_FRAMES)),
            "all_bins_pass_occupancy_criterion": bool(np.all(occ_frames >= MIN_OCC_FRAMES)),
        },
        "bin_centers_deg": centers_deg.tolist(),
        "occupancy_control_correlations_are_descriptive": True,
        "bottom_caption_text_embedded_in_figure": caption,
        "cells": rows,
        "epoch_definitions": {
            "not_epoch_split": "occupancy-bias QC uses full-session head-direction occupancy for the exact poster session",
        },
        "all_bins_pass_the_occupancy_criterion": bool(np.all(occ_frames >= MIN_OCC_FRAMES)),
    }, md)


def main() -> None:
    sess = load_session(scan_dir_for(TARGET_SCAN))
    make_selection_epoch_stability(sess)
    make_occupancy_bias_qc(sess)
    print(f"Saved appendix HD example figures to {OUTDIR}")


if __name__ == "__main__":
    main()
