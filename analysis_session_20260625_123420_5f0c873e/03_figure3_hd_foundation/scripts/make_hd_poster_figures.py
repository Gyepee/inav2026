"""Build the planned Figure 3 poster set from corrected aligned datasets."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import make_hd_candidate_gallery as hd_gallery
from make_hd_candidate_gallery import (
    DATA_ROOT, CFG, N_BINS, MVL_THRESHOLD, SIGMA_BINS, MIN_OCC_FRAMES,
    derive_hd, decode_names, tuning_metrics, plot_cell, select_peak_events,
    FS, FS_TITLE, FS_SUPTITLE, LW, LW_THICK, curated_roi_indices,
)

C_BLUE = "#0072b2"
C_ORANGE = "#e06c00"
C_GREEN = "#009e73"
C_RED = "#d55e00"
C_GRAY_REF = "#DDDDDD"

OUTDIR = Path(__file__).resolve().parents[1] / "poster_figures"
OUTDIR.mkdir(parents=True, exist_ok=True)
TARGET_SCAN = "scan9FYEJDJ6"
TOP_N = 5
HD1_FONT_SIZE = 14
HD1_SIGMA_BINS = 0.0
GLOBAL_EXCLUDED_SCANS = {
    "scan9FYB58IO": "ROS-2172 goal-4 learning; behavior ineligible and user-reported cable damage during imaging",
    "scan9FYBLF7K": "ROS-2172 goal-4 recall; entire affected goal-4 cycle excluded",
}


def scan_dir_for(scan: str) -> Path:
    hits = [p.parent.parent for p in DATA_ROOT.rglob("arrays/neural.h5") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one corrected dataset for {scan}; found {len(hits)}")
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
    if len(time_s) != len(pose) or spike_rate.shape[0] != len(pose):
        raise RuntimeError(f"Frame mismatch: {scan_dir.name}")
    return {
        "scan_dir": scan_dir, "pose": pose, "trials": trials, "tc": tc,
        "hd": hd, "pose_valid": pose_valid, "time_s": time_s,
        "spike_rate": spike_rate, "names": names,
        "dt": float(np.median(np.diff(time_s))),
        "subject": scan_dir.parents[1].name,
        "role": str(tc["session_role"].iloc[0]),
    }


def build_epoch_masks(time_s: np.ndarray, trials: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, dict]:
    """Search = trial start to trigger; goal navigation = trigger to reward."""
    search = np.zeros(len(time_s), bool)
    goal_nav = np.zeros(len(time_s), bool)
    n_search = n_goal = 0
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
        return np.nan
    return float(abs((a - b + 180) % 360 - 180))


def norm_curve(values: np.ndarray) -> np.ndarray:
    v = np.asarray(values, float)
    vmax = np.nanmax(v) if np.isfinite(v).any() else np.nan
    return v / vmax if np.isfinite(vmax) and vmax > 0 else v


def rayleigh_weighted(hd: np.ndarray, signal: np.ndarray) -> dict:
    """Weighted Rayleigh test for non-uniform activity over head direction."""
    valid = np.isfinite(hd) & np.isfinite(signal)
    angles = hd[valid]
    weights = np.clip(signal[valid], 0, None)
    positive = weights > 0
    angles = angles[positive]
    weights = weights[positive]
    if len(angles) == 0 or weights.sum() <= 0:
        return {"rayleigh_r": np.nan, "rayleigh_z": np.nan, "rayleigh_p": np.nan, "rayleigh_n_eff": 0.0}
    r = float(np.abs(np.sum(weights * np.exp(1j * angles)) / weights.sum()))
    n_eff = float(weights.sum() ** 2 / np.sum(weights ** 2))
    z = float(n_eff * r * r)
    resultant = n_eff * r
    p = float(np.exp(np.sqrt(1 + 4 * n_eff + 4 * (n_eff * n_eff - resultant * resultant)) - (1 + 2 * n_eff)))
    return {"rayleigh_r": r, "rayleigh_z": z, "rayleigh_p": min(max(p, 0.0), 1.0), "rayleigh_n_eff": n_eff}


def format_p(p: float) -> str:
    if not np.isfinite(p):
        return "p=nan"
    if p < 1e-4:
        return "p<1e-4"
    if p < 1e-3:
        return f"p={p:.1e}"
    return f"p={p:.3f}"


def expand_axis(ax, scale: float = 1.1) -> None:
    pos = ax.get_position()
    cx = pos.x0 + pos.width / 2
    cy = pos.y0 + pos.height / 2
    width = pos.width * scale
    height = pos.height * scale
    ax.set_position([cx - width / 2, cy - height / 2, width, height])


def closed(metrics: dict) -> tuple[np.ndarray, np.ndarray]:
    x = metrics["centers"]
    y = norm_curve(metrics["rate_smooth"])
    return np.r_[x, x[0]], np.r_[y, y[0]]


def style_polar(ax) -> None:
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0]))
    ax.set_xticklabels(["0"], fontsize=FS)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.05)


def save_figure(fig, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)
    analysis_overrides = payload.pop("_analysis_config_overrides", {})
    style_overrides = payload.pop("_display_style_overrides", {})
    analysis_config = {
        "angular_bins": N_BINS,
        "smoothing_sigma_bins": SIGMA_BINS,
        "minimum_occupancy_frames": MIN_OCC_FRAMES,
        "mvl_threshold": MVL_THRESHOLD,
    }
    analysis_config.update(analysis_overrides)
    display_style = {
        "minimum_font_size_pt": FS,
        "panel_title_font_size_pt": FS_TITLE,
        "figure_title_font_size_pt": FS_SUPTITLE,
        "font_family": CFG["style"]["font"],
        "axis_linewidth_pt": CFG["style"]["linewidth_axis"],
        "normal_linewidth_pt": LW,
        "thick_linewidth_pt": LW_THICK,
        "background": "white",
        "grid": False,
    }
    display_style.update(style_overrides)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "analysis_config": analysis_config,
        "display_style": display_style,
    })
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")


def target_top5(sess: dict) -> tuple[list[int], list[dict]]:
    metrics = [tuning_metrics(sess["hd"], sess["spike_rate"][:, i], sess["dt"])
               for i in range(sess["spike_rate"].shape[1])]
    curated = curated_roi_indices(sess["scan_dir"].name)
    if len(curated) == 0:
        raise RuntimeError(f"No curated ps100 ROI map for {sess['scan_dir'].name}")
    ranking = [int(i) for i in sorted(curated, key=lambda i: np.nan_to_num(metrics[i]["mvl"], nan=-np.inf), reverse=True)]
    return ranking[:TOP_N], metrics


def make_top5_examples(sess: dict, rois: list[int], metrics: list[dict]) -> None:
    original_sigma = hd_gallery.SIGMA_BINS
    original_fs = hd_gallery.FS
    hd_gallery.SIGMA_BINS = HD1_SIGMA_BINS
    hd_gallery.FS = HD1_FONT_SIZE
    metrics = [tuning_metrics(sess["hd"], sess["spike_rate"][:, i], sess["dt"])
               for i in range(sess["spike_rate"].shape[1])]
    fig = plt.figure(figsize=(12, 6.2))
    gs = fig.add_gridspec(2, TOP_N, height_ratios=[0.70, 0.42], hspace=0.50, wspace=0.72)
    rows = []
    for col, roi in enumerate(rois):
        ax_path = fig.add_subplot(gs[0, col])
        ax_polar = fig.add_subplot(gs[1, col], projection="polar")
        signal = sess["spike_rate"][:, roi]
        event_meta = plot_cell(ax_path, ax_polar, sess["pose"], sess["hd"], signal, metrics[roi], "")
        rayleigh = rayleigh_weighted(sess["hd"], signal)
        ax_path.set_title(f"example cell {col+1}\n{event_meta['n_events']} peaks", fontsize=HD1_FONT_SIZE, weight="bold")
        ax_polar.set_title(
            f"mvl {metrics[roi]['mvl']:.2f} | pd {metrics[roi]['pd_deg']:.0f} deg\n"
            f"rayleigh z={rayleigh['rayleigh_z']:.1f}, {format_p(rayleigh['rayleigh_p'])}",
            fontsize=HD1_FONT_SIZE, pad=10,
        )
        ax_polar.tick_params(labelsize=HD1_FONT_SIZE)
        expand_axis(ax_polar, 1.1)
        rows.append({
            "rank": col + 1, "roi_index": roi, "cell_name": sess["names"][roi],
            "display_label": f"example cell {col + 1}",
            "mvl": metrics[roi]["mvl"], "pd_deg": metrics[roi]["pd_deg"],
            "n_valid_bins": metrics[roi]["n_valid_bins"], **rayleigh, **event_meta,
        })
    fig.suptitle("representative gRSC directional tuning during cue-absent recall", fontsize=HD1_FONT_SIZE, y=0.985)
    fig.text(0.5, 0.925, f"corrected dataset | {sess['subject']} | {TARGET_SCAN} | top five exploratory mvl candidates", ha="center", fontsize=HD1_FONT_SIZE)
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.08, top=0.82)
    stem = "fig_hd1_cue_absent_top5_examples"
    md = f"""# Cue-absent recall: top five directional candidates

This poster panel shows the top five occupancy-normalized MVL candidates from `{TARGET_SCAN}`. This cue-absent recall session was chosen because all 60 angular bins meet the ≥{MIN_OCC_FRAMES}-frame occupancy criterion.

The trajectory dots are local high-activity peaks in the deconvolved calcium-activity trace. Dot area represents within-cell relative amplitude; color is instantaneous HD using a cyclic wheel with 0° at the top and clockwise-positive angles. Polar curves show occupancy-normalized deconvolved activity. Display-only interpolation bridges undersampled bins, although this target session has complete criterion-level coverage.

These remain exploratory examples pending speed-calibrated, Rayleigh/shuffle, split-half, and behavioral-epoch validation.
"""
    save_figure(fig, stem, {
        "data_source": str(sess["scan_dir"]),
        "scan": TARGET_SCAN,
        "cells": rows,
        "hd1_display_overrides": {
            "font_size_pt": HD1_FONT_SIZE,
            "smoothing_sigma_bins": HD1_SIGMA_BINS,
            "polar_axis_scale_factor": 1.1,
            "cell_label_style": "example cell number only; ROI names hidden from visible figure text",
        },
        "_analysis_config_overrides": {"smoothing_sigma_bins": HD1_SIGMA_BINS},
        "_display_style_overrides": {
            "minimum_font_size_pt": HD1_FONT_SIZE,
            "panel_title_font_size_pt": HD1_FONT_SIZE,
            "figure_title_font_size_pt": HD1_FONT_SIZE,
        },
    }, md)
    hd_gallery.SIGMA_BINS = original_sigma
    hd_gallery.FS = original_fs


def make_top5_split_half(sess: dict, rois: list[int]) -> list[dict]:
    midpoint = (sess["time_s"][0] + sess["time_s"][-1]) / 2
    first = sess["time_s"] < midpoint
    second = sess["time_s"] >= midpoint
    fig, axes = plt.subplots(1, TOP_N, figsize=(11, 4.5), subplot_kw={"projection": "polar"})
    rows = []
    for rank, (ax, roi) in enumerate(zip(axes, rois), start=1):
        m1 = tuning_metrics(np.where(first, sess["hd"], np.nan), sess["spike_rate"][:, roi], sess["dt"])
        m2 = tuning_metrics(np.where(second, sess["hd"], np.nan), sess["spike_rate"][:, roi], sess["dt"])
        x1, y1 = closed(m1); x2, y2 = closed(m2)
        ax.plot(x1, y1, color=C_BLUE, lw=LW_THICK, label="first half")
        ax.plot(x2, y2, color=C_RED, lw=LW_THICK, label="second half")
        style_polar(ax)
        delta = circ_abs_deg(m1["pd_deg"], m2["pd_deg"])
        ax.set_title(f"cell {rank} | delta pd {delta:.1f} deg\nmvl {m1['mvl']:.2f} to {m2['mvl']:.2f}", fontsize=FS_TITLE, pad=22)
        rows.append({"rank": rank, "roi_index": roi, "cell_name": sess["names"][roi], "first": {"mvl": m1["mvl"], "pd_deg": m1["pd_deg"]}, "second": {"mvl": m2["mvl"], "pd_deg": m2["pd_deg"]}, "abs_delta_pd_deg": delta})
    axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, -0.46), frameon=False, fontsize=FS)
    fig.suptitle("directional tuning across session halves", fontsize=FS_SUPTITLE, y=0.98)
    fig.subplots_adjust(left=0.03, right=0.98, bottom=0.24, top=0.70, wspace=0.42)
    stem = "fig_hd2_cue_absent_top5_split_half"
    md = "# Top-five split-half stability\n\nFirst and second temporal halves are recomputed independently. Curves are peak-normalized for shape comparison only; MVL and PD use unnormalized observed-bin amplitudes. This tests temporal reproducibility, not behavioral-state invariance.\n"
    save_figure(fig, stem, {"data_source": str(sess["scan_dir"]), "split_midpoint_s": midpoint, "cells": rows}, md)
    return rows


def make_top5_epochs(sess: dict, rois: list[int]) -> list[dict]:
    search, goal_nav, definitions = build_epoch_masks(sess["time_s"], sess["trials"])
    fig, axes = plt.subplots(1, TOP_N, figsize=(11, 4.5), subplot_kw={"projection": "polar"})
    rows = []
    for rank, (ax, roi) in enumerate(zip(axes, rois), start=1):
        ms = tuning_metrics(np.where(search, sess["hd"], np.nan), sess["spike_rate"][:, roi], sess["dt"])
        mg = tuning_metrics(np.where(goal_nav, sess["hd"], np.nan), sess["spike_rate"][:, roi], sess["dt"])
        xs, ys = closed(ms); xg, yg = closed(mg)
        ax.plot(xs, ys, color=C_BLUE, lw=LW_THICK, label="search")
        ax.plot(xg, yg, color=C_ORANGE, lw=LW_THICK, label="goal navigation")
        style_polar(ax)
        delta = circ_abs_deg(ms["pd_deg"], mg["pd_deg"])
        ax.set_title(f"cell {rank} | delta pd {delta:.1f} deg\nmvl {ms['mvl']:.2f} to {mg['mvl']:.2f}", fontsize=FS_TITLE, pad=22)
        rows.append({"rank": rank, "roi_index": roi, "cell_name": sess["names"][roi], "search": {"mvl": ms["mvl"], "pd_deg": ms["pd_deg"], "n_valid_bins": ms["n_valid_bins"]}, "goal_navigation": {"mvl": mg["mvl"], "pd_deg": mg["pd_deg"], "n_valid_bins": mg["n_valid_bins"]}, "abs_delta_pd_deg": delta})
    axes[0].legend(loc="lower center", bbox_to_anchor=(0.5, -0.46), frameon=False, fontsize=FS)
    fig.suptitle("directional tuning across behavioral epochs", fontsize=FS_SUPTITLE, y=0.98)
    fig.subplots_adjust(left=0.03, right=0.98, bottom=0.24, top=0.70, wspace=0.42)
    stem = "fig_hd3_cue_absent_top5_behavioral_epochs"
    md = "# Top-five behavioral-epoch stability\n\nSearch is trial start to trigger-zone entry; Goal-directed navigation is trigger-zone entry to reward. Curves are peak-normalized for display only. Epochs with inadequate angular occupancy remain provisional and are reported by valid-bin counts in JSON.\n"
    save_figure(fig, stem, {"data_source": str(sess["scan_dir"]), "epoch_definitions": definitions, "cells": rows}, md)
    return rows


def make_top5_signal_comparison(sess: dict, rois: list[int]) -> None:
    modes = [
        ("continuous amplitude", "all nonnegative deconvolved-activity frames", C_BLUE),
        ("peak amplitude", "only selected local peaks retain their amplitude", C_RED),
        ("peak occurrence", "selected local peaks are coded as 1", C_GREEN),
    ]
    fig, axes = plt.subplots(3, TOP_N, figsize=(11, 8.4), subplot_kw={"projection": "polar"})
    rows = []
    for col, roi in enumerate(rois):
        raw = np.clip(sess["spike_rate"][:, roi], 0, None)
        peak_mask, threshold = select_peak_events(raw, np.isfinite(sess["hd"]))
        signals = [raw, raw * peak_mask.astype(float), peak_mask.astype(float)]
        row_meta = {"rank": col + 1, "roi_index": roi, "cell_name": sess["names"][roi], "peak_threshold": threshold, "n_selected_peaks": int(peak_mask.sum()), "modes": {}}
        for row, ((label, description, color), signal) in enumerate(zip(modes, signals)):
            m = tuning_metrics(sess["hd"], signal, sess["dt"])
            x, y = closed(m)
            axes[row, col].plot(x, y, color=color, lw=LW_THICK)
            axes[row, col].fill(x, y, color=color, alpha=0.12)
            style_polar(axes[row, col])
            axes[row, col].set_title(f"cell {col+1}\nmvl {m['mvl']:.2f} | pd {m['pd_deg']:.0f} deg", fontsize=FS_TITLE, pad=18)
            row_meta["modes"][label] = {"description": description, "mvl": m["mvl"], "pd_deg": m["pd_deg"], "n_valid_bins": m["n_valid_bins"]}
        rows.append(row_meta)
    row_y = [0.73, 0.45, 0.17]
    for y, (label, _, _) in zip(row_y, modes):
        fig.text(0.012, y, label.replace(" ", "\n"), ha="left", va="center", fontsize=FS, weight="bold")
    fig.suptitle("how neural-signal definition changes hd tuning", fontsize=FS_SUPTITLE, y=0.985)
    fig.text(0.5, 0.95, f"{TARGET_SCAN} | same top-five cells | identical pose, occupancy bins, and σ={SIGMA_BINS:g} smoothing", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.04, top=0.86, hspace=0.52, wspace=0.35)
    stem = "fig_hd3b_top5_signal_definition_comparison"
    md = """# HD tuning under three neural-signal definitions

The same five cells are recomputed using three definitions.

1. **Continuous amplitude:** occupancy-normalized deconvolved calcium-activity amplitude from every valid frame. This matches the default V4 `raw_rate` tuning mode.
2. **Peak amplitude:** local peaks selected at the within-cell 97th percentile with ≥4-frame separation; only selected frames retain their deconvolved amplitude.
3. **Peak occurrence:** the same selected peaks are coded as binary 1, so the curve reflects occupancy-normalized peak occurrence rather than amplitude.

All curves are peak-normalized for visual shape comparison only. JSON stores unnormalized MVL, PD, peak threshold, event count, and valid-bin count. This review figure allows the final poster definition to be chosen explicitly rather than implied.
"""
    save_figure(fig, stem, {"data_source": str(sess["scan_dir"]), "scan": TARGET_SCAN, "event_selection": {"quantile": 0.97, "minimum_separation_frames": 4}, "cells": rows}, md)


def make_population_summary() -> None:
    split_rows, epoch_rows = [], []
    for h5_path in sorted(DATA_ROOT.rglob("arrays/neural.h5")):
        sess = load_session(h5_path.parent.parent)
        if sess["scan_dir"].name in GLOBAL_EXCLUDED_SCANS:
            continue
        curated = curated_roi_indices(sess["scan_dir"].name)
        if len(curated) == 0:
            continue
        midpoint = (sess["time_s"][0] + sess["time_s"][-1]) / 2
        first = sess["time_s"] < midpoint
        second = ~first
        search, goal_nav, _ = build_epoch_masks(sess["time_s"], sess["trials"])
        for roi in curated:
            signal = sess["spike_rate"][:, roi]
            full = tuning_metrics(sess["hd"], signal, sess["dt"])
            if not np.isfinite(full["mvl"]) or full["mvl"] < MVL_THRESHOLD:
                continue
            m1 = tuning_metrics(np.where(first, sess["hd"], np.nan), signal, sess["dt"])
            m2 = tuning_metrics(np.where(second, sess["hd"], np.nan), signal, sess["dt"])
            if np.isfinite(m1["pd_deg"]) and np.isfinite(m2["pd_deg"]):
                split_rows.append({"scan": sess["scan_dir"].name, "roi_index": roi, "full_mvl": full["mvl"], "abs_delta_pd_deg": circ_abs_deg(m1["pd_deg"], m2["pd_deg"]), "mvl_a": m1["mvl"], "mvl_b": m2["mvl"], "valid_bins_a": m1["n_valid_bins"], "valid_bins_b": m2["n_valid_bins"]})
            ms = tuning_metrics(np.where(search, sess["hd"], np.nan), signal, sess["dt"])
            mg = tuning_metrics(np.where(goal_nav, sess["hd"], np.nan), signal, sess["dt"])
            if np.isfinite(ms["pd_deg"]) and np.isfinite(mg["pd_deg"]):
                epoch_rows.append({"scan": sess["scan_dir"].name, "roi_index": roi, "full_mvl": full["mvl"], "abs_delta_pd_deg": circ_abs_deg(ms["pd_deg"], mg["pd_deg"]), "mvl_a": ms["mvl"], "mvl_b": mg["mvl"], "valid_bins_a": ms["n_valid_bins"], "valid_bins_b": mg["n_valid_bins"]})
    split = pd.DataFrame(split_rows)
    epoch = pd.DataFrame(epoch_rows)
    split.to_csv(OUTDIR / "fig_hd4_split_half_cells.csv", index=False)
    epoch.to_csv(OUTDIR / "fig_hd4_epoch_cells.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 8), sharey=True)
    rng = np.random.default_rng(20260624)
    for ax, df, title, color in [
        (axes[0], split, "Temporal split-half", "#0072B2"),
        (axes[1], epoch, "Search vs goal navigation", "#CC79A7"),
    ]:
        y = df["abs_delta_pd_deg"].to_numpy(float)
        x = rng.normal(0, 0.045, len(y))
        ax.scatter(x, y, s=20, color=color, alpha=0.25, linewidths=0)
        session_medians = df.groupby("scan")["abs_delta_pd_deg"].median()
        sx = np.linspace(-0.11, 0.11, len(session_medians))
        ax.scatter(sx, session_medians.to_numpy(float), s=72, marker="D", color="black", edgecolors="white", linewidths=0.8, zorder=4)
        med = float(np.nanmedian(y))
        ax.hlines(med, -0.16, 0.16, color="black", lw=LW_THICK)
        ax.text(0, min(174, med + 14), f"median {med:.1f}°\n{len(y)} cell–session observations\n{len(session_medians)} sessions", ha="center", fontsize=FS)
        ax.set_xlim(-0.25, 0.25)
        ax.set_xticks([])
        ax.set_title(title)
        ax.spines[["top", "right", "bottom"]].set_visible(False)
    axes[0].set_ylabel("Absolute preferred-direction difference (°)")
    axes[0].set_ylim(0, 180)
    axes[1].scatter([], [], s=72, marker="D", color="black", label="Session median")
    axes[1].legend(frameon=False, loc="upper right")
    fig.suptitle("Within-session directional stability of exploratory MVL-selected candidates", fontsize=FS_SUPTITLE)
    fig.subplots_adjust(left=0.12, right=0.97, bottom=0.12, top=0.80, wspace=0.25)
    stem = "fig_hd4_within_session_stability_summary"
    md = "# Within-session stability summary\n\nFull-session candidates are restricted to the visually curated ps100 iscell sets supplied to CellReg and defined by occupancy-normalized MVL ≥0.3. Temporal split-half and Search-vs-Goal-directed-navigation PD differences are then recomputed independently. The ROS-2172 goal-4 learning/recall cycle (`scan9FYB58IO`, `scan9FYBLF7K`) is excluded globally because learning behavior was ineligible and the user reported cable damage during imaging. Sessions without a supplied curated map are also excluded. This remains exploratory because the 3 cm/s locomotion gate and Rayleigh/shuffle validation are pending; cell-session observations are nested within sessions/subjects.\n"
    save_figure(fig, stem, {"data_root": str(DATA_ROOT), "roi_scope": "visually curated ps100 iscell maps supplied to CellReg", "sessions_with_candidates": sorted(split["scan"].unique().tolist()), "globally_excluded_scans": GLOBAL_EXCLUDED_SCANS, "excluded_sessions_without_curated_map": ["scan9FSEFUQ4", "scan9FSF1ME6"], "split_half": {"n_cell_session_observations": len(split), "n_sessions_with_candidates": int(split["scan"].nunique()), "median_abs_delta_pd_deg": float(split["abs_delta_pd_deg"].median()), "session_medians_deg": split.groupby("scan")["abs_delta_pd_deg"].median().to_dict()}, "behavioral_epoch": {"n_cell_session_observations": len(epoch), "n_sessions_with_candidates": int(epoch["scan"].nunique()), "median_abs_delta_pd_deg": float(epoch["abs_delta_pd_deg"].median()), "session_medians_deg": epoch.groupby("scan")["abs_delta_pd_deg"].median().to_dict()}, "limitations": ["No calibrated 3 cm/s gate", "No Rayleigh/shuffle criterion", "Cell-session observations nested within sessions and subjects"]}, md)


def session_metadata(scan: str) -> dict:
    hits = [p for p in DATA_ROOT.rglob("tables/trial_context.csv.gz") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one trial_context table for {scan}; found {len(hits)}")
    tc = pd.read_csv(hits[0])
    scan_dir = hits[0].parent.parent
    return {
        "scan": scan,
        "subject": scan_dir.parents[1].name,
        "date": scan_dir.parent.name,
        "role": str(tc["session_role"].iloc[0]),
        "goal_port": int(tc["goal_port"].iloc[0]),
    }


def make_population_summary() -> None:
    split_rows, epoch_rows = [], []
    for h5_path in sorted(DATA_ROOT.rglob("arrays/neural.h5")):
        sess = load_session(h5_path.parent.parent)
        if sess["scan_dir"].name in GLOBAL_EXCLUDED_SCANS:
            continue
        curated = curated_roi_indices(sess["scan_dir"].name)
        if len(curated) == 0:
            continue
        midpoint = (sess["time_s"][0] + sess["time_s"][-1]) / 2
        first = sess["time_s"] < midpoint
        second = ~first
        search, goal_nav, _ = build_epoch_masks(sess["time_s"], sess["trials"])
        for roi in curated:
            signal = sess["spike_rate"][:, roi]
            full = tuning_metrics(sess["hd"], signal, sess["dt"])
            if not np.isfinite(full["mvl"]) or full["mvl"] < MVL_THRESHOLD:
                continue
            m1 = tuning_metrics(np.where(first, sess["hd"], np.nan), signal, sess["dt"])
            m2 = tuning_metrics(np.where(second, sess["hd"], np.nan), signal, sess["dt"])
            if np.isfinite(m1["pd_deg"]) and np.isfinite(m2["pd_deg"]):
                split_rows.append({"scan": sess["scan_dir"].name, "roi_index": roi, "full_mvl": full["mvl"], "abs_delta_pd_deg": circ_abs_deg(m1["pd_deg"], m2["pd_deg"]), "mvl_a": m1["mvl"], "mvl_b": m2["mvl"], "valid_bins_a": m1["n_valid_bins"], "valid_bins_b": m2["n_valid_bins"]})
            ms = tuning_metrics(np.where(search, sess["hd"], np.nan), signal, sess["dt"])
            mg = tuning_metrics(np.where(goal_nav, sess["hd"], np.nan), signal, sess["dt"])
            if np.isfinite(ms["pd_deg"]) and np.isfinite(mg["pd_deg"]):
                epoch_rows.append({"scan": sess["scan_dir"].name, "roi_index": roi, "full_mvl": full["mvl"], "abs_delta_pd_deg": circ_abs_deg(ms["pd_deg"], mg["pd_deg"]), "mvl_a": ms["mvl"], "mvl_b": mg["mvl"], "valid_bins_a": ms["n_valid_bins"], "valid_bins_b": mg["n_valid_bins"]})

    split = pd.DataFrame(split_rows)
    epoch = pd.DataFrame(epoch_rows)
    split.to_csv(OUTDIR / "fig_hd4_split_half_cells.csv", index=False)
    epoch.to_csv(OUTDIR / "fig_hd4_epoch_cells.csv", index=False)

    scans = sorted(set(split["scan"]) | set(epoch["scan"]))
    infos = {scan: session_metadata(scan) for scan in scans}
    order = sorted(scans, key=lambda scan: (infos[scan]["subject"], infos[scan]["date"]))

    fig, axes = plt.subplots(2, 1, figsize=(7.2, 8.0), sharex=True, sharey=True)
    rng = np.random.default_rng(20260624)
    role_colors = {"learning": C_BLUE, "recall": C_ORANGE}
    subjects = sorted({infos[scan]["subject"] for scan in order})
    subject_ids = {subject: f"Subject {i + 1}" for i, subject in enumerate(subjects)}
    cycle_ids = {}
    subject_cycle_counts = {subject: 0 for subject in subjects}
    for scan in order:
        key = (infos[scan]["subject"], infos[scan]["goal_port"])
        if key not in cycle_ids:
            subject_cycle_counts[infos[scan]["subject"]] += 1
            cycle_ids[key] = subject_cycle_counts[infos[scan]["subject"]]
    subject_spans = {}
    for subject in subjects:
        xs = [x for x, scan in enumerate(order) if infos[scan]["subject"] == subject]
        subject_spans[subject] = (min(xs), max(xs))
    subject_boundaries = []
    for left, right in zip(subjects[:-1], subjects[1:]):
        subject_boundaries.append((subject_spans[left][1] + subject_spans[right][0]) / 2)
    panel_payload = {}
    for ax, df, key, title in [
        (axes[0], split, "split_half", "temporal split-half"),
        (axes[1], epoch, "behavioral_epoch", "search vs goal navigation"),
    ]:
        summaries = []
        for boundary in subject_boundaries:
            ax.axvline(boundary, color="#BBBBBB", lw=LW, zorder=1)
        for x, scan in enumerate(order):
            sub = df[df["scan"] == scan]
            if sub.empty:
                continue
            y = sub["abs_delta_pd_deg"].to_numpy(float)
            jitter = rng.uniform(-0.23, 0.23, len(y))
            info = infos[scan]
            point_color = role_colors[info["role"]]
            ax.scatter(x + jitter, y, s=30, color=point_color, alpha=0.55, linewidths=0, zorder=2)
            q25, med, q75 = np.quantile(y, [0.25, 0.50, 0.75])
            ax.vlines(x, q25, q75, color="black", lw=LW_THICK, zorder=3)
            ax.scatter(x, med, s=105, marker="D", color="black", edgecolors="white", linewidths=1.0, zorder=4)
            summaries.append({
                **info,
                "subject_label": subject_ids[info["subject"]],
                "cycle_number_within_subject": int(cycle_ids[(info["subject"], info["goal_port"])]),
                "n_cell_session_observations": int(len(sub)),
                "median_abs_delta_pd_deg": float(med),
                "q25_abs_delta_pd_deg": float(q25),
                "q75_abs_delta_pd_deg": float(q75),
                "min_valid_bins": int(sub[["valid_bins_a", "valid_bins_b"]].min(axis=1).min()),
            })
        session_medians = [s["median_abs_delta_pd_deg"] for s in summaries]
        median_of_session_medians = float(np.median(session_medians))
        pooled_median = float(np.median(df["abs_delta_pd_deg"].to_numpy(float)))
        ax.axhline(median_of_session_medians, color=C_GRAY_REF, ls="--", lw=LW, zorder=1)
        ax.set_xlim(-0.55, len(order) - 0.45)
        ax.set_title(title, fontsize=FS)
        ax.spines[["top", "right"]].set_visible(False)
        subject_label_y = 96 if key == "split_half" else 170
        for subject, (x0, x1) in subject_spans.items():
            ax.text((x0 + x1) / 2, subject_label_y, subject_ids[subject], ha="center", va="top", fontsize=CFG["style"]["fontsize_small"])
        panel_payload[key] = {
            "point_unit": "cell-session observation",
            "pooled_cell_session_median_abs_delta_pd_deg": pooled_median,
            "median_of_session_medians_abs_delta_pd_deg": median_of_session_medians,
            "sessions": summaries,
        }

    labels = []
    for scan in order:
        info = infos[scan]
        labels.append(str(cycle_ids[(info["subject"], info["goal_port"])]))
    axes[1].set_xticks(range(len(order)))
    axes[1].set_xticklabels(labels, fontsize=CFG["style"]["fontsize_small"])
    axes[0].tick_params(axis="x", which="both", bottom=False, labelbottom=False)
    axes[0].set_ylabel("")
    axes[1].set_ylabel("")
    axes[1].set_xlabel("cycle")
    axes[0].set_ylim(0, 180)
    axes[0].scatter([], [], s=30, color=role_colors["learning"], alpha=0.65, label="Learning-session cells")
    axes[0].scatter([], [], s=30, color=role_colors["recall"], alpha=0.65, label="Recall-session cells")
    axes[0].scatter([], [], s=105, marker="D", color="black", label="session median; bar = iqr")
    axes[0].plot([], [], color=C_GRAY_REF, ls="--", lw=LW, label="median of session medians")
    axes[0].legend(frameon=False, loc="upper right", fontsize=CFG["style"]["fontsize_small"])
    fig.suptitle("within-session directional stability of exploratory mvl-selected candidates", fontsize=FS)
    fig.text(0.5, 0.925, "points are shown within session first; dashed line gives each session equal weight", ha="center", fontsize=CFG["style"]["fontsize_small"])
    fig.text(0.035, 0.49, "absolute pd difference (deg)", va="center", rotation="vertical", fontsize=FS)
    fig.subplots_adjust(left=0.16, right=0.97, bottom=0.12, top=0.84, hspace=0.26)
    stem = "fig_hd4_within_session_stability_summary"
    md = "# within-session stability summary\n\nfull-session candidates are restricted to the visually curated ps100 iscell sets supplied to CellReg and defined by occupancy-normalized MVL >=0.3. Temporal split-half and Search-vs-Goal-directed-navigation PD differences are recomputed independently. The main visual summary is session-wise because cell-session observations are nested within sessions/subjects; the median of session medians is therefore emphasized over a pooled-cell median. The ROS-2172 goal-4 learning/recall cycle (`scan9FYB58IO`, `scan9FYBLF7K`) is excluded globally because learning behavior was ineligible and the user reported cable damage during imaging. Sessions without a supplied curated map are also excluded. This remains exploratory because the 3 cm/s locomotion gate and Rayleigh/shuffle validation are pending.\n"
    save_figure(fig, stem, {"data_root": str(DATA_ROOT), "roi_scope": "visually curated ps100 iscell maps supplied to CellReg", "sessions_with_candidates": order, "subject_display_labels": subject_ids, "x_axis": "cycle number within subject; learning/recall encoded by point color", "role_colors": role_colors, "globally_excluded_scans": GLOBAL_EXCLUDED_SCANS, "excluded_sessions_without_curated_map": ["scan9FSEFUQ4", "scan9FSF1ME6"], **panel_payload, "limitations": ["No calibrated 3 cm/s gate", "No Rayleigh/shuffle criterion", "Cell-session observations nested within sessions and subjects"]}, md)


def main() -> None:
    sess = load_session(scan_dir_for(TARGET_SCAN))
    rois, metrics = target_top5(sess)
    make_top5_examples(sess, rois, metrics)
    make_top5_split_half(sess, rois)
    make_top5_epochs(sess, rois)
    make_top5_signal_comparison(sess, rois)
    make_population_summary()
    readme = f"""# Figure 3 Poster Figures

All figures use corrected aligned datasets, circular Gaussian smoothing σ={SIGMA_BINS:g} bin, and the shared 0°-up/clockwise-positive HD convention. The representative example session is `{TARGET_SCAN}` (cue-absent recall; top five exploratory MVL cells). Occupancy and marker-method figures remain in `../method_explanations/`.
"""
    (OUTDIR / "README.md").write_text(readme, encoding="utf-8")
    print(f"Saved Figure 3 poster set to {OUTDIR}")


if __name__ == "__main__":
    main()
