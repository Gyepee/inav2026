"""Create poster-ready occupancy QC and deconvolved-activity marker explanation figures."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import (
    PROJECT_ROOT, DATA_ROOT, N_BINS, MIN_OCC_FRAMES, POSE_LIKELIHOOD,
    EVENT_Q, MIN_SEP_FRAMES, S_MIN, S_MAX, SIZE_GAMMA,
    derive_hd, select_peak_events, marker_sizes, decode_names,
    curated_roi_indices, tuning_metrics,
    add_hd_color_wheel, HD_CMAP, FS, FS_TITLE, FS_SUPTITLE, LW, LW_THICK,
)

OUTDIR = Path(__file__).resolve().parents[1] / "method_explanations"
OUTDIR.mkdir(parents=True, exist_ok=True)
EXAMPLE_SCAN = "scan9FYEJDJ6"
EXAMPLE_SELECTION_RULE = "highest full-session amplitude-based MVL among curated iscell ROIs"


def find_scan(scan: str) -> Path:
    hits = [p.parent.parent for p in DATA_ROOT.rglob("arrays/neural.h5") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one corrected dataset for {scan}, found {len(hits)}")
    return hits[0]


def save_bundle(fig, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
    })
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")


def make_occupancy_figure() -> None:
    rows = []
    for h5_path in sorted(DATA_ROOT.rglob("arrays/neural.h5")):
        scan_dir = h5_path.parent.parent
        pose = pd.read_csv(scan_dir / "tables" / "pose.csv.gz")
        hd, valid = derive_hd(pose)
        with h5py.File(h5_path, "r") as h5:
            time_s = np.asarray(h5["time_s"], float)
        dt = float(np.median(np.diff(time_s)))
        edges = np.linspace(-np.pi, np.pi, N_BINS + 1)
        idx = np.clip(np.digitize(hd[valid], edges) - 1, 0, N_BINS - 1)
        counts = np.bincount(idx, minlength=N_BINS)
        rows.append({
            "scan": scan_dir.name,
            "subject": scan_dir.parents[1].name,
            "occupancy_frames": counts,
            "occupancy_s": counts * dt,
            "fraction_bins_passing": float(np.mean(counts >= MIN_OCC_FRAMES)),
            "n_valid_hd_frames": int(valid.sum()),
            "dt_s": dt,
        })
    mat = np.vstack([r["occupancy_s"] for r in rows])
    pass_frac = np.array([r["fraction_bins_passing"] for r in rows]) * 100
    positive = mat[mat > 0]
    fig = plt.figure(figsize=(16.5, 9.0))
    gs = fig.add_gridspec(1, 2, width_ratios=[5.5, 1.1], wspace=0.18)
    ax = fig.add_subplot(gs[0, 0])
    im = ax.imshow(
        np.ma.masked_less_equal(mat, 0), aspect="auto", cmap="viridis",
        norm=LogNorm(vmin=max(float(np.percentile(positive, 2)), 0.05), vmax=float(np.percentile(positive, 98))),
        extent=[-180, 180, len(rows) - 0.5, -0.5],
    )
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("Head direction bin center (deg)")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["scan"] for r in rows], fontsize=FS)
    ax.set_title("Angular occupancy across corrected imaging sessions")
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
    cb.ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    cb.update_ticks()
    cb.set_label("Occupancy per 6° bin (s; log scale)")

    axb = fig.add_subplot(gs[0, 1])
    ypos = np.arange(len(rows))
    axb.barh(ypos, pass_frac, color="#4C78A8", height=0.65)
    axb.set_ylim(len(rows) - 0.5, -0.5)
    axb.set_xlim(0, 100)
    axb.set_xticks([0, 50, 100])
    axb.set_yticks([])
    axb.set_xlabel("Bins ≥50\nframes (%)")
    axb.set_title("Coverage", fontsize=FS_TITLE)
    fig.subplots_adjust(left=0.16, right=0.95, bottom=0.15, top=0.88)

    payload = {
        "data_root": str(DATA_ROOT),
        "n_sessions": len(rows),
        "angular_bin_deg": 360 / N_BINS,
        "minimum_occupancy_frames": MIN_OCC_FRAMES,
        "pose_likelihood_threshold": POSE_LIKELIHOOD,
        "speed_filter": None,
        "sessions": [
            {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r.items()}
            for r in rows
        ],
    }
    md = f"""# Angular occupancy QC

## What is the occupancy criterion?

For each 6° head-direction bin, occupancy is the amount of valid tracked time spent facing that direction. The current criterion requires at least **{MIN_OCC_FRAMES} imaging frames per bin**. A bin below this threshold is insufficiently sampled; it is not interpreted as zero neural activity.

## Figure

- Left: occupancy seconds for all {len(rows)} corrected neural-complete sessions.
- Right: percentage of 60 angular bins meeting the ≥{MIN_OCC_FRAMES}-frame criterion.
- Pose frames require nose, neck, and body-middle likelihood ≥{POSE_LIKELIHOOD}.
- No locomotion-speed gate is applied in this exploratory QC because pixel-to-cm calibration is unavailable.

## Poster use

Show this QC once. Individual HD-cell panels do not need a repeated occupancy subplot. Their display curve may interpolate undersampled bins for visual continuity, while MVL/PD calculations continue to exclude those bins.
"""
    save_bundle(fig, "fig_hd0_angular_occupancy_qc", payload, md)


def densest_window(time_s: np.ndarray, event_idx: np.ndarray, width_s: float = 45.0) -> tuple[float, float]:
    event_t = time_s[event_idx]
    if len(event_t) == 0:
        return float(time_s[0]), float(min(time_s[-1], time_s[0] + width_s))
    best_start, best_n = float(time_s[0]), -1
    for t in event_t:
        n = int(np.sum((event_t >= t) & (event_t <= t + width_s)))
        if n > best_n:
            best_start, best_n = float(t), n
    return best_start, min(float(time_s[-1]), best_start + width_s)


def sizes_from_fixed_bounds(amplitudes: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Use bounds computed from every selected event in the current cell."""
    a = np.clip(np.asarray(amplitudes, float), 0, None)
    relative = np.clip((a - lo) / max(hi - lo, 1e-12), 0, 1)
    return S_MIN + (S_MAX - S_MIN) * relative ** SIZE_GAMMA


def make_marker_explanation() -> None:
    scan_dir = find_scan(EXAMPLE_SCAN)
    pose = pd.read_csv(scan_dir / "tables" / "pose.csv.gz")
    hd, valid_pose = derive_hd(pose)
    with h5py.File(scan_dir / "arrays" / "neural.h5", "r") as h5:
        time_s = np.asarray(h5["time_s"], float)
        spike_rate = h5["spike_rate"]
        names = decode_names(np.asarray(h5["roi_names"]))
        curated = curated_roi_indices(EXAMPLE_SCAN)
        if len(curated) == 0:
            raise RuntimeError(f"No curated iscell ROI list found for {EXAMPLE_SCAN}")
        dt = float(np.median(np.diff(time_s)))
        ranked = []
        for roi in curated:
            candidate_signal = np.asarray(spike_rate[:, int(roi)], float)
            ranked.append((tuning_metrics(hd, candidate_signal, dt)["mvl"], int(roi)))
        finite_ranked = [(mvl, roi) for mvl, roi in ranked if np.isfinite(mvl)]
        if not finite_ranked:
            raise RuntimeError(f"No finite MVL among curated ROIs for {EXAMPLE_SCAN}")
        example_mvl, example_roi = max(finite_ranked, key=lambda item: item[0])
        signal = np.asarray(spike_rate[:, example_roi], float)
    path_valid = pose[["body_middle_x", "body_middle_y"]].notna().all(axis=1).to_numpy()
    event_mask, threshold = select_peak_events(signal, valid_pose & path_valid)
    event_idx = np.flatnonzero(event_mask)
    sizes, amp_lo, amp_hi = marker_sizes(signal[event_mask])
    t0, t1 = densest_window(time_s, event_idx)
    window = (time_s >= t0) & (time_s <= t1)
    window_events = event_mask & window

    fig = plt.figure(figsize=(18.0, 11.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.25], width_ratios=[1.2, 1.0], hspace=0.50, wspace=0.32)
    ax_trace = fig.add_subplot(gs[0, :])
    ax_trace.plot(time_s[window] - t0, signal[window], color="#555555", lw=LW)
    ax_trace.axhline(threshold, color="#D55E00", ls="--", lw=LW_THICK, label=f"97th percentile threshold ({threshold:.2g})")
    win_idx = np.flatnonzero(window_events)
    win_sizes = sizes_from_fixed_bounds(signal[window_events], amp_lo, amp_hi)
    ax_trace.scatter(time_s[win_idx] - t0, signal[win_idx], s=win_sizes, c=hd[win_idx], cmap=HD_CMAP, vmin=-np.pi, vmax=np.pi, linewidths=0, edgecolors="none", zorder=3)
    ax_trace.set_xlabel("Time in example window (s)")
    ax_trace.set_ylabel("Deconvolved activity amplitude (a.u.)")
    ax_trace.set_title("A  Local high-activity peaks selected from the deconvolved calcium trace", loc="left", weight="bold")
    ax_trace.legend(frameon=False, fontsize=FS)
    ax_trace.spines[["top", "right"]].set_visible(False)

    ax_size = fig.add_subplot(gs[1, 0])
    if amp_hi is not None and amp_lo is not None:
        relative_grid = np.linspace(0, 1, 120)
        area_grid = S_MIN + (S_MAX - S_MIN) * relative_grid ** SIZE_GAMMA
        ax_size.plot(relative_grid, area_grid, color="#0072B2", lw=LW_THICK)
        sample_idx = np.linspace(0, len(relative_grid) - 1, 7).astype(int)
        ax_size.scatter(relative_grid[sample_idx], area_grid[sample_idx], s=area_grid[sample_idx], color="#56B4E9", linewidths=0, edgecolors="none")
        ax_size.axvline(0, color="#999999", ls=":", lw=LW)
        ax_size.axvline(1, color="#999999", ls=":", lw=LW)
        ax_size.text(0, S_MAX * 0.75, "cell p05", rotation=90, va="center", ha="right", fontsize=FS)
        ax_size.text(1, S_MAX * 0.75, "cell p95", rotation=90, va="center", ha="left", fontsize=FS)
    ax_size.set_xlim(-0.05, 1.05)
    ax_size.set_xlabel("Relative selected-event amplitude: (amplitude - p05) / (p95 - p05)")
    ax_size.set_ylabel("Marker area (pt²)")
    ax_size.set_title("B  Robust within-cell amplitude scaling", loc="left", weight="bold")
    ax_size.spines[["top", "right"]].set_visible(False)

    ax_pos = fig.add_subplot(gs[1, 1])
    x = pose["body_middle_x"].to_numpy(float)
    y = pose["body_middle_y"].to_numpy(float)
    ax_pos.plot(x[path_valid], y[path_valid], color="black", lw=LW, alpha=0.25)
    ax_pos.scatter(x[event_mask], y[event_mask], s=sizes, c=hd[event_mask], cmap=HD_CMAP, vmin=-np.pi, vmax=np.pi, linewidths=0, edgecolors="none")
    ax_pos.set_aspect("equal", adjustable="box")
    ax_pos.set_xticks([]); ax_pos.set_yticks([])
    ax_pos.set_title("C  Peak location, direction color, and relative amplitude", loc="left", weight="bold", fontsize=FS_TITLE)
    for spine in ax_pos.spines.values():
        spine.set_visible(False)
    add_hd_color_wheel(ax_pos, bounds=(0.92, 0.53, 0.25, 0.25))
    fig.suptitle(f"How deconvolved calcium-activity peaks are displayed | {EXAMPLE_SCAN} {names[example_roi]}", fontsize=FS_SUPTITLE, y=0.99)
    fig.subplots_adjust(left=0.09, right=0.95, bottom=0.10, top=0.91)

    payload = {
        "data_source": str(scan_dir),
        "example_scan": EXAMPLE_SCAN,
        "example_selection_rule": EXAMPLE_SELECTION_RULE,
        "example_roi_index": example_roi,
        "example_cell_name": names[example_roi],
        "example_full_session_mvl": example_mvl,
        "signal_source": "neural.h5/spike_rate (deconvolved calcium-activity amplitude)",
        "event_quantile": EVENT_Q,
        "event_threshold": threshold,
        "minimum_separation_frames": MIN_SEP_FRAMES,
        "n_selected_events": int(event_mask.sum()),
        "marker_area_pt2": [S_MIN, S_MAX],
        "amplitude_normalization_quantiles": [0.05, 0.95],
        "amplitude_p05": amp_lo,
        "amplitude_p95": amp_hi,
        "size_gamma": SIZE_GAMMA,
        "size_curve_domain": "dimensionless within-cell relative amplitude; 0=p05 and 1=p95",
        "trace_window_uses_full_cell_bounds": True,
        "marker_outline": False,
        "head_direction_legend": "cyclic color wheel; 0 degrees at top; clockwise positive",
    }
    md = f"""# Deconvolved calcium-activity marker explanation

## Purpose

This figure explains how the trajectory dots are derived. They are not directly recorded electrophysiological action potentials.

## A. Event selection

The source is the corrected `neural.h5/spike_rate` deconvolved calcium-activity amplitude trace. A displayed point must be a local maximum at or above the within-cell {EVENT_Q*100:.0f}th percentile, with at least {MIN_SEP_FRAMES} imaging frames between selected peaks.

In plain language, the trajectory markers use **selected peak amplitudes**. Peak locations are detected first; their amplitudes are then normalized only for marker-size visualization and are plotted with a nonlinear square-root scaling. This display transformation does not redefine the neural signal used by the default continuous-amplitude tuning curve or MVL calculation.

## B. Marker area

For selected peaks, amplitudes are normalized within that cell using the 5th–95th percentile range. Values are clipped to 0–1, square-root compressed (`gamma={SIZE_GAMMA}`), then mapped to {S_MIN:.0f}–{S_MAX:.0f} pt². Size therefore communicates relative deconvolved-activity amplitude within one cell; it is not an absolute spike count and should not be compared quantitatively between cells.

```text
lo, hi = 5th and 95th percentiles of all selected-event amplitudes in the cell
u = clip((amplitude - lo) / (hi - lo), 0, 1)
marker_area = 3 + (90 - 3) * sqrt(u)  [pt²]
```

The trace-window panel and the trajectory panel both use the same p05/p95 bounds computed from all selected events in the current cell. Thus the display curve is fixed in dimensionless relative-amplitude space (0 = cell p05, 1 = cell p95), even when Suite2p changes the raw amplitude scale.

## Example-cell selection

The example is selected anew from the current dataset: **{EXAMPLE_SELECTION_RULE}**. A fixed ROI index is not reused across Suite2p parameter sets because re-extraction does not preserve ROI identity.

## C. Position and color

Marker position is the tracked body-middle coordinate at the selected frame. Marker color is instantaneous neck→nose head direction. The cyclic color wheel uses the same convention as the polar tuning plot: 0° at the top and angles increasing clockwise. Markers have no outline.

## Poster legend

> Circles mark local high-activity peaks in the deconvolved calcium trace (≥97th percentile; ≥4-frame separation). Marker area scales with within-cell deconvolved-activity amplitude after 5th–95th percentile normalization and square-root compression; color indicates instantaneous head direction. Markers are shown without outlines.
"""
    save_bundle(fig, "fig_hd0_inferred_event_marker_explanation", payload, md)


def main() -> None:
    make_occupancy_figure()
    make_marker_explanation()
    print(f"Saved method explanation figures to {OUTDIR}")


if __name__ == "__main__":
    main()
