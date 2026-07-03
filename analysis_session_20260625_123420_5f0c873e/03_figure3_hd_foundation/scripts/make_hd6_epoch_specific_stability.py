"""Compare search and goal-navigation stability within each epoch."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import (
    DATA_ROOT, CFG, MVL_THRESHOLD, derive_hd, decode_names, tuning_metrics,
    curated_roi_indices, FS, LW, LW_THICK,
)
from make_hd_poster_figures import GLOBAL_EXCLUDED_SCANS, build_epoch_masks, circ_abs_deg, load_session

OUTDIR = Path(__file__).resolve().parents[1] / "poster_figures"
C_SEARCH = "#7f00ff"
C_GOAL = "#00a676"
C_GRAY_LINE = "#BBBBBB"
C_GRAY_REF = "#DDDDDD"


def split_mask_by_time(time_s: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    idx = np.flatnonzero(mask)
    if len(idx) < 2:
        return np.zeros_like(mask, bool), np.zeros_like(mask, bool)
    midpoint = np.median(time_s[idx])
    early = mask & (time_s <= midpoint)
    late = mask & (time_s > midpoint)
    return early, late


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


def main() -> None:
    rows = []
    for h5_path in sorted(DATA_ROOT.rglob("arrays/neural.h5")):
        sess = load_session(h5_path.parent.parent)
        scan = sess["scan_dir"].name
        if scan in GLOBAL_EXCLUDED_SCANS:
            continue
        curated = curated_roi_indices(scan)
        if len(curated) == 0:
            continue
        search, goal_nav, definitions = build_epoch_masks(sess["time_s"], sess["trials"])
        search_a, search_b = split_mask_by_time(sess["time_s"], search)
        goal_a, goal_b = split_mask_by_time(sess["time_s"], goal_nav)
        for roi in curated:
            signal = sess["spike_rate"][:, roi]
            full = tuning_metrics(sess["hd"], signal, sess["dt"])
            if not np.isfinite(full["mvl"]) or full["mvl"] < MVL_THRESHOLD:
                continue
            ms1 = tuning_metrics(np.where(search_a, sess["hd"], np.nan), signal, sess["dt"])
            ms2 = tuning_metrics(np.where(search_b, sess["hd"], np.nan), signal, sess["dt"])
            mg1 = tuning_metrics(np.where(goal_a, sess["hd"], np.nan), signal, sess["dt"])
            mg2 = tuning_metrics(np.where(goal_b, sess["hd"], np.nan), signal, sess["dt"])
            search_delta = circ_abs_deg(ms1["pd_deg"], ms2["pd_deg"])
            goal_delta = circ_abs_deg(mg1["pd_deg"], mg2["pd_deg"])
            if np.isfinite(search_delta) and np.isfinite(goal_delta):
                rows.append({
                    "scan": scan,
                    "roi_index": int(roi),
                    "cell_name": sess["names"][roi],
                    "full_mvl": float(full["mvl"]),
                    "search_abs_delta_pd_deg": search_delta,
                    "goal_navigation_abs_delta_pd_deg": goal_delta,
                    "search_min_valid_bins": int(min(ms1["n_valid_bins"], ms2["n_valid_bins"])),
                    "goal_navigation_min_valid_bins": int(min(mg1["n_valid_bins"], mg2["n_valid_bins"])),
                })

    df = pd.DataFrame(rows)
    df.to_csv(OUTDIR / "fig_hd6_epoch_specific_stability_cells.csv", index=False)
    scans = sorted(df["scan"].unique())
    infos = {scan: session_metadata(scan) for scan in scans}
    order = sorted(scans, key=lambda scan: (infos[scan]["subject"], infos[scan]["date"]))
    session_rows = []
    for scan in order:
        sub = df[df["scan"] == scan]
        session_rows.append({
            **infos[scan],
            "n_cell_session_observations": int(len(sub)),
            "search_median_abs_delta_pd_deg": float(sub["search_abs_delta_pd_deg"].median()),
            "goal_navigation_median_abs_delta_pd_deg": float(sub["goal_navigation_abs_delta_pd_deg"].median()),
            "search_q25_abs_delta_pd_deg": float(sub["search_abs_delta_pd_deg"].quantile(0.25)),
            "search_q75_abs_delta_pd_deg": float(sub["search_abs_delta_pd_deg"].quantile(0.75)),
            "goal_navigation_q25_abs_delta_pd_deg": float(sub["goal_navigation_abs_delta_pd_deg"].quantile(0.25)),
            "goal_navigation_q75_abs_delta_pd_deg": float(sub["goal_navigation_abs_delta_pd_deg"].quantile(0.75)),
        })
    sess_df = pd.DataFrame(session_rows)
    sess_df.to_csv(OUTDIR / "fig_hd6_epoch_specific_stability_session_medians.csv", index=False)

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    for _, row in sess_df.iterrows():
        y = [row["search_median_abs_delta_pd_deg"], row["goal_navigation_median_abs_delta_pd_deg"]]
        ax.plot([0, 1], y, color=C_GRAY_LINE, lw=LW, zorder=1)
        ax.scatter([0], [y[0]], s=55, color=C_SEARCH, edgecolors="white", linewidths=0.7, zorder=3)
        ax.scatter([1], [y[1]], s=55, color=C_GOAL, edgecolors="white", linewidths=0.7, zorder=3)

    search_overall = float(sess_df["search_median_abs_delta_pd_deg"].median())
    goal_overall = float(sess_df["goal_navigation_median_abs_delta_pd_deg"].median())
    ax.hlines(search_overall, -0.16, 0.16, color=C_SEARCH, lw=LW_THICK, zorder=4)
    ax.hlines(goal_overall, 0.84, 1.16, color=C_GOAL, lw=LW_THICK, zorder=4)
    ax.axhline(45, color=C_GRAY_REF, lw=1.0, ls="--", zorder=0)
    ax.text(0.50, 47, "45 deg reference", ha="center", va="bottom", fontsize=CFG["style"]["fontsize_small"])
    ax.set_xlim(-0.35, 1.35)
    ax.set_ylim(0, 180)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["pre-trigger\nsearch", "goal\nnavigation"])
    ax.set_ylabel("within-epoch delta pd (deg)")
    ax.set_title("epoch-specific pd stability", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)
    handles = [
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_SEARCH, markersize=9, label="pre-trigger search"),
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_GOAL, markersize=9, label="goal navigation"),
    ]
    ax.legend(handles=handles, frameon=False, loc="upper left", fontsize=CFG["style"]["fontsize_small"], handletextpad=0.4)
    fig.subplots_adjust(left=0.24, right=0.98, bottom=0.22, top=0.88)

    stem = "fig_hd6_epoch_specific_stability"
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)
    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_root": str(DATA_ROOT),
        "question": "which behavioral epoch has lower within-epoch split-half PD difference?",
        "interpretation": "smaller absolute PD difference means more stable preferred direction within that epoch",
        "display_epoch_labels": {
            "search": "pre-trigger search",
            "goal_navigation": "goal navigation"
        },
        "display_colors": {
            "pre_trigger_search_neon_violet": C_SEARCH,
            "goal_navigation_shamrock_teal": C_GOAL
        },
        "epoch_definitions": definitions,
        "n_cell_session_observations": int(len(df)),
        "n_sessions": int(sess_df["scan"].nunique()),
        "median_of_session_medians": {
            "search_abs_delta_pd_deg": search_overall,
            "goal_navigation_abs_delta_pd_deg": goal_overall,
        },
        "sessions": session_rows,
        "limitations": [
            "descriptive paired-session summary",
            "cells are nested within sessions and subjects",
            "no calibrated locomotion-speed gate",
            "no Rayleigh or circular time-shift shuffle criterion",
        ],
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = f"""# fig_hd6_epoch_specific_stability

This panel answers whether search or goal navigation is more stable after conditioning within each epoch.

For each cell-session observation, search frames are split into early/late halves and goal-navigation frames are split into early/late halves. The plotted value is the session median absolute PD difference for that epoch; smaller values indicate more stable within-epoch preferred direction.

Median of session medians:
- search: {search_overall:.1f} deg
- goal navigation: {goal_overall:.1f} deg
"""
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
