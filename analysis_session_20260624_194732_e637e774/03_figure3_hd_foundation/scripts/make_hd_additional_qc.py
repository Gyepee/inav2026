"""Additional smoothing QC and ranks 5–10 gallery for scan9FYEJDJ6."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt

from make_hd_candidate_gallery import plot_cell, curated_roi_indices
from make_hd_poster_figures import (
    TARGET_SCAN, load_session, scan_dir_for, target_top5, norm_curve,
    style_polar, save_figure, FS, FS_TITLE, FS_SUPTITLE, LW, LW_THICK,
)


def all_ranked(sess):
    _, metrics = target_top5(sess)
    ranking = [int(i) for i in sorted(
        curated_roi_indices(sess["scan_dir"].name),
        key=lambda i: np.nan_to_num(metrics[i]["mvl"], nan=-np.inf),
        reverse=True,
    )]
    return ranking, metrics


def close_curve(x, y):
    return np.r_[x, x[0]], np.r_[y, y[0]]


def make_smoothing_qc(sess, ranking, metrics):
    rois = ranking[:5]
    fig, axes = plt.subplots(2, 5, figsize=(27, 13), subplot_kw={"projection": "polar"})
    rows = []
    for col, roi in enumerate(rois):
        m = metrics[roi]
        x0, y0 = close_curve(m["centers"], norm_curve(m["rate_raw"]))
        x1, y1 = close_curve(m["centers"], norm_curve(m["rate_smooth"]))
        axes[0, col].plot(x0, y0, color="#555555", lw=LW)
        axes[1, col].plot(x1, y1, color="#0072B2", lw=LW_THICK)
        for ax in axes[:, col]:
            style_polar(ax)
        axes[0, col].set_title(f"Cell {col+1} | {sess['names'][roi]}\nMVL {m['mvl']:.2f}", fontsize=FS_TITLE, pad=18)
        axes[1, col].set_title(f"σ=1 bin (6°)", fontsize=FS_TITLE, pad=18)
        finite = np.isfinite(m["rate_raw"])
        if finite.any():
            rms = float(np.sqrt(np.mean((norm_curve(m["rate_raw"])[finite] - norm_curve(m["rate_smooth"])[finite]) ** 2)))
        else:
            rms = np.nan
        rows.append({"rank": col + 1, "roi_index": roi, "cell_name": sess["names"][roi], "mvl": m["mvl"], "pd_deg": m["pd_deg"], "normalized_curve_rms_change": rms, "n_valid_bins": m["n_valid_bins"]})
    fig.text(0.012, 0.67, "Unsmoothed\nσ=0", ha="left", va="center", fontsize=FS, weight="bold")
    fig.text(0.012, 0.26, "Poster policy\nσ=1", ha="left", va="center", fontsize=FS, weight="bold")
    fig.suptitle("Smoothing QC for cue-absent top-five directional candidates", fontsize=FS_SUPTITLE, y=0.98)
    fig.text(0.5, 0.91, f"{TARGET_SCAN} | identical occupancy-normalized amplitudes; only display smoothing differs", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.06, top=0.78, hspace=0.52, wspace=0.34)
    md = """# Smoothing QC: σ=0 versus σ=1

The same five corrected-data tuning curves are shown without smoothing and with the poster-wide circular Gaussian σ=1 bin (6°). Curves are peak-normalized for shape comparison. MVL and PD are computed from unsmoothed observed-bin weights, so smoothing does not change candidate ranking or reported MVL/PD. The target session has all 60 angular bins above the occupancy threshold; no display interpolation is needed here.
"""
    save_figure(fig, "fig_hd_qc_sigma0_vs_sigma1_top5", {"data_source": str(sess["scan_dir"]), "scan": TARGET_SCAN, "comparison": ["sigma_0", "sigma_1_bin_6deg"], "cells": rows}, md)


def make_rank5_to10(sess, ranking, metrics):
    selected = ranking[4:10]
    fig = plt.figure(figsize=(32, 12))
    gs = fig.add_gridspec(2, 6, height_ratios=[1.05, 1.0], hspace=0.42, wspace=0.52)
    rows = []
    for col, roi in enumerate(selected):
        rank = col + 5
        ax_path = fig.add_subplot(gs[0, col])
        ax_polar = fig.add_subplot(gs[1, col], projection="polar")
        event_meta = plot_cell(ax_path, ax_polar, sess["pose"], sess["hd"], sess["spike_rate"][:, roi], metrics[roi], "")
        ax_path.set_title(f"Rank {rank} | {sess['names'][roi]}\n{event_meta['n_events']} high-activity peaks", fontsize=FS_TITLE, weight="bold")
        ax_polar.set_title(f"MVL {metrics[roi]['mvl']:.2f} | PD {metrics[roi]['pd_deg']:.0f}°", fontsize=FS_TITLE, pad=18)
        rows.append({"rank": rank, "roi_index": roi, "cell_name": sess["names"][roi], "mvl": metrics[roi]["mvl"], "pd_deg": metrics[roi]["pd_deg"], "n_valid_bins": metrics[roi]["n_valid_bins"], **event_meta})
    fig.suptitle("Additional cue-absent directional candidates: MVL ranks 5–10", fontsize=FS_SUPTITLE, y=0.99)
    fig.text(0.5, 0.945, f"{sess['subject']} | {TARGET_SCAN} | corrected dataset | σ=1 bin", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.025, right=0.98, bottom=0.06, top=0.88)
    md = """# Additional candidate gallery: MVL ranks 5–10

Six cells ranked 5th through 10th by occupancy-normalized full-session MVL in `scan9FYEJDJ6`. The fifth-ranked cell intentionally overlaps the original top-five panel so the two galleries have a visible handoff point. These are exploratory candidates pending the same speed, Rayleigh/shuffle, split-half, and behavioral-epoch validation as the top-five set.
"""
    save_figure(fig, "fig_hd_qc_cue_absent_ranks05_to10", {"data_source": str(sess["scan_dir"]), "scan": TARGET_SCAN, "cells": rows}, md)


def main():
    sess = load_session(scan_dir_for(TARGET_SCAN))
    ranking, metrics = all_ranked(sess)
    make_smoothing_qc(sess, ranking, metrics)
    make_rank5_to10(sess, ranking, metrics)
    print("Saved smoothing QC and ranks 5–10 gallery")


if __name__ == "__main__":
    main()
