"""Additional smoothing QC and compact selected-cell gallery for scan9FYEJDJ6."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from make_hd_candidate_gallery import (
    HD_CMAP,
    add_hd_color_wheel,
    curated_roi_indices,
    marker_sizes,
    select_peak_events,
)
from make_hd_poster_figures import (
    FS,
    FS_SUPTITLE,
    FS_TITLE,
    LW,
    LW_THICK,
    TARGET_SCAN,
    load_session,
    norm_curve,
    rayleigh_weighted,
    save_figure,
    scan_dir_for,
    style_polar,
    target_top5,
)


SELECTED_ROIS = [59, 54]
LOCAL_PATH_LW = 0.55
LOCAL_POLAR_LW = 1.8
LOCAL_DOT_MIN = 3.0
LOCAL_DOT_MAX = 18.0


def all_ranked(sess):
    _, metrics = target_top5(sess)
    ranking = [
        int(i)
        for i in sorted(
            curated_roi_indices(sess["scan_dir"].name),
            key=lambda i: np.nan_to_num(metrics[i]["mvl"], nan=-np.inf),
            reverse=True,
        )
    ]
    return ranking, metrics


def close_curve(x, y):
    return np.r_[x, x[0]], np.r_[y, y[0]]


def scaled_marker_sizes(amplitudes):
    sizes, amp_lo, amp_hi = marker_sizes(amplitudes)
    if len(sizes) == 0:
        return sizes, amp_lo, amp_hi
    z = (sizes - np.nanmin(sizes)) / max(float(np.nanmax(sizes) - np.nanmin(sizes)), 1e-12)
    return LOCAL_DOT_MIN + (LOCAL_DOT_MAX - LOCAL_DOT_MIN) * z, amp_lo, amp_hi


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
        axes[0, col].set_title(f"Cell {col + 1} | {sess['names'][roi]}\nMVL {m['mvl']:.2f}", fontsize=FS_TITLE, pad=18)
        axes[1, col].set_title("sigma=1 bin (6 deg)", fontsize=FS_TITLE, pad=18)
        finite = np.isfinite(m["rate_raw"])
        if finite.any():
            rms = float(np.sqrt(np.mean((norm_curve(m["rate_raw"])[finite] - norm_curve(m["rate_smooth"])[finite]) ** 2)))
        else:
            rms = np.nan
        rows.append({
            "rank": col + 1,
            "roi_index": roi,
            "cell_name": sess["names"][roi],
            "mvl": m["mvl"],
            "pd_deg": m["pd_deg"],
            "normalized_curve_rms_change": rms,
            "n_valid_bins": m["n_valid_bins"],
        })
    fig.text(0.012, 0.67, "Unsmoothed\nsigma=0", ha="left", va="center", fontsize=FS, weight="bold")
    fig.text(0.012, 0.26, "Poster policy\nsigma=1", ha="left", va="center", fontsize=FS, weight="bold")
    fig.suptitle("Smoothing QC for cue-absent top-five directional candidates", fontsize=FS_SUPTITLE, y=0.98)
    fig.text(0.5, 0.91, f"{TARGET_SCAN} | identical occupancy-normalized amplitudes; only display smoothing differs", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.06, top=0.78, hspace=0.52, wspace=0.34)
    md = """# Smoothing QC: sigma=0 versus sigma=1

The same five corrected-data tuning curves are shown without smoothing and with the poster-wide circular Gaussian sigma=1 bin (6 degrees). Curves are peak-normalized for shape comparison.
"""
    save_figure(
        fig,
        "fig_hd_qc_sigma0_vs_sigma1_top5",
        {"data_source": str(sess["scan_dir"]), "scan": TARGET_SCAN, "comparison": ["sigma_0", "sigma_1_bin_6deg"], "cells": rows},
        md,
    )


def make_rank5_to10(sess, ranking, metrics):
    fig = plt.figure(figsize=(12, 6.6))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.08, 1.0], hspace=0.28, wspace=0.2)
    rows = []

    for col, roi in enumerate(SELECTED_ROIS):
        m = metrics[roi]
        signal = sess["spike_rate"][:, roi]
        ax_path = fig.add_subplot(gs[0, col])
        ax_polar = fig.add_subplot(gs[1, col], projection="polar")

        x = sess["pose"]["body_middle_x"].to_numpy(float)
        y = sess["pose"]["body_middle_y"].to_numpy(float)
        path_valid = np.isfinite(x) & np.isfinite(y)
        ax_path.plot(x[path_valid], y[path_valid], color="black", lw=LOCAL_PATH_LW, alpha=0.18, zorder=1)

        event_mask, _threshold = select_peak_events(signal, np.isfinite(sess["hd"]) & path_valid)
        sizes, _amp_lo, _amp_hi = scaled_marker_sizes(signal[event_mask])
        ax_path.scatter(
            x[event_mask],
            y[event_mask],
            c=sess["hd"][event_mask],
            cmap=HD_CMAP,
            vmin=-np.pi,
            vmax=np.pi,
            s=sizes,
            alpha=0.88,
            linewidths=0.0,
            edgecolors="none",
            zorder=3,
        )
        ax_path.set_aspect("equal", adjustable="box")
        ax_path.set_xticks([])
        ax_path.set_yticks([])
        for spine in ax_path.spines.values():
            spine.set_visible(False)

        x_polar, y_polar = close_curve(m["centers"], norm_curve(m["rate_smooth"]))
        ax_polar.plot(x_polar, y_polar, color="#0072B2", lw=LOCAL_POLAR_LW)
        ax_polar.fill(x_polar, y_polar, color="#0072B2", alpha=0.10)
        style_polar(ax_polar)
        ax_polar.spines["polar"].set_linewidth(1.0)
        ax_polar.set_title(f"MVL {m['mvl']:.2f}", fontsize=FS_SUPTITLE, pad=12, weight="bold")

        rayleigh = rayleigh_weighted(sess["hd"], signal)
        rows.append({
            "panel": "left" if col == 0 else "right",
            "mvl": m["mvl"],
            "n_valid_bins": m["n_valid_bins"],
            "n_events": int(event_mask.sum()),
            "significance_test": "weighted_rayleigh_framewise_deconvolved_activity_by_head_direction",
            **rayleigh,
        })

    legend_ax = fig.add_axes([0.902, 0.56, 0.07, 0.22])
    legend_ax.set_axis_off()
    add_hd_color_wheel(legend_ax, bounds=(0.10, 0.18, 0.74, 0.74))
    legend_ax.text(0.47, 0.01, "HD", ha="center", va="top", fontsize=FS)

    fig.suptitle("Cue-absent directional examples", fontsize=FS_SUPTITLE, y=0.985)
    fig.subplots_adjust(left=0.055, right=0.875, bottom=0.085, top=0.88)
    md = """# Cue-absent directional examples

Two selected cue-absent directional examples from `scan9FYEJDJ6`. The figure displays only MVL labels and uses a shared HD color legend. JSON includes framewise weighted Rayleigh significance-test results for each displayed panel.
"""
    save_figure(
        fig,
        "fig_hd_qc_cue_absent_ranks05_to10",
        {
            "data_source": str(sess["scan_dir"]),
            "scan": TARGET_SCAN,
            "cells": rows,
            "_display_style_overrides": {
                "path_linewidth_pt": LOCAL_PATH_LW,
                "polar_linewidth_pt": LOCAL_POLAR_LW,
                "event_marker_size_range_pt2": [LOCAL_DOT_MIN, LOCAL_DOT_MAX],
            },
        },
        md,
    )


def main():
    sess = load_session(scan_dir_for(TARGET_SCAN))
    ranking, metrics = all_ranked(sess)
    make_smoothing_qc(sess, ranking, metrics)
    make_rank5_to10(sess, ranking, metrics)
    print("Saved smoothing QC and selected-cell gallery")


if __name__ == "__main__":
    main()
