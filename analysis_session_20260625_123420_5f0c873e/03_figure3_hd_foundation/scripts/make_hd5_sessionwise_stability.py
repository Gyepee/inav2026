"""Plot within-session PD stability separately for each session and task context."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import DATA_ROOT, FS, FS_TITLE, FS_SUPTITLE, LW, LW_THICK
from make_hd_poster_figures import OUTDIR, save_figure


ROLE_COLORS = {"learning": "#0072B2", "recall": "#D55E00"}


def session_metadata(scan: str) -> dict:
    hits = [p for p in DATA_ROOT.rglob("tables/trial_context.csv.gz") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one trial_context table for {scan}; found {len(hits)}")
    path = hits[0]
    tc = pd.read_csv(path)
    scan_dir = path.parent.parent
    return {
        "scan": scan,
        "subject": scan_dir.parents[1].name,
        "date": scan_dir.parent.name,
        "role": str(tc["session_role"].iloc[0]),
        "goal_port": int(tc["goal_port"].iloc[0]),
    }


def summarize(df: pd.DataFrame, info: dict) -> dict:
    y = df["abs_delta_pd_deg"].to_numpy(float)
    min_bins = df[["valid_bins_a", "valid_bins_b"]].min(axis=1).to_numpy(int)
    return {
        **info,
        "n_hd_like_cell_session_observations": int(len(df)),
        "median_abs_delta_pd_deg": float(np.median(y)),
        "q25_abs_delta_pd_deg": float(np.quantile(y, 0.25)),
        "q75_abs_delta_pd_deg": float(np.quantile(y, 0.75)),
        "minimum_valid_angular_bins": int(np.min(min_bins)),
        "median_minimum_valid_angular_bins": float(np.median(min_bins)),
    }


def main() -> None:
    split = pd.read_csv(OUTDIR / "fig_hd4_split_half_cells.csv")
    epoch = pd.read_csv(OUTDIR / "fig_hd4_epoch_cells.csv")
    scans = sorted(set(split["scan"]) | set(epoch["scan"]))
    infos = {scan: session_metadata(scan) for scan in scans}
    order = sorted(scans, key=lambda scan: (infos[scan]["subject"], infos[scan]["date"]))

    fig, axes = plt.subplots(1, 2, figsize=(27, 11), sharey=True)
    rng = np.random.default_rng(20260624)
    payload_panels = {}
    md_tables = []
    for ax, df, key, title in [
        (axes[0], split, "temporal_split_half", "Temporal split-half"),
        (axes[1], epoch, "behavioral_epoch", "Search vs goal-directed navigation"),
    ]:
        summaries = []
        for x, scan in enumerate(order):
            sub = df[df["scan"] == scan]
            if sub.empty:
                continue
            info = infos[scan]
            y = sub["abs_delta_pd_deg"].to_numpy(float)
            jitter = rng.uniform(-0.23, 0.23, len(y))
            color = ROLE_COLORS[info["role"]]
            ax.scatter(x + jitter, y, s=28, color=color, alpha=0.30, linewidths=0, zorder=2)
            q25, med, q75 = np.quantile(y, [0.25, 0.50, 0.75])
            ax.vlines(x, q25, q75, color="black", lw=LW_THICK, zorder=3)
            ax.scatter(x, med, s=105, marker="D", color="black", edgecolors="white", linewidths=1.0, zorder=4)
            summaries.append(summarize(sub, info))
        overall = float(np.median([s["median_abs_delta_pd_deg"] for s in summaries]))
        ax.axhline(overall, color="#666666", ls="--", lw=LW, zorder=1)
        ax.text(len(order) - 0.55, overall + 5, f"median of session medians {overall:.1f}°", ha="right", fontsize=FS)
        ax.set_xlim(-0.55, len(order) - 0.45)
        ax.set_ylim(0, 180)
        ax.set_xticks(range(len(order)))
        labels = []
        for scan in order:
            info = infos[scan]
            sub = df[df["scan"] == scan]
            min_bins = int(sub[["valid_bins_a", "valid_bins_b"]].min(axis=1).min())
            role = "L" if info["role"] == "learning" else "R"
            labels.append(f"{info['subject'].replace('ROS-', '')} {role}·G{info['goal_port']}\n{info['date'][5:]}\nn{len(sub)} · b{min_bins}")
        ax.set_xticklabels(labels, fontsize=FS, rotation=35, ha="right", rotation_mode="anchor")
        ax.set_title(title, fontsize=FS_TITLE)
        ax.set_xlabel("Session (subject · task role · goal port · date)")
        ax.spines[["top", "right"]].set_visible(False)
        payload_panels[key] = {
            "median_of_session_medians_abs_delta_pd_deg": overall,
            "sessions": summaries,
        }
        table = ["| Session | Role | Goal | n | Median | IQR | Min valid bins |", "|---|---|---:|---:|---:|---:|---:|"]
        for s in summaries:
            table.append(
                f"| {s['scan']} | {s['role']} | {s['goal_port']} | {s['n_hd_like_cell_session_observations']} | "
                f"{s['median_abs_delta_pd_deg']:.1f}° | {s['q25_abs_delta_pd_deg']:.1f}–{s['q75_abs_delta_pd_deg']:.1f}° | "
                f"{s['minimum_valid_angular_bins']}/60 |"
            )
        md_tables.append((title, "\n".join(table)))

    axes[0].set_ylabel("Absolute preferred-direction difference (°)")
    legend = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=ROLE_COLORS["learning"], markersize=10, label="Learning-session cells"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=ROLE_COLORS["recall"], markersize=10, label="Recall-session cells"),
        Line2D([0], [0], marker="D", color="black", markerfacecolor="black", markersize=9, label="Session median; vertical bar = IQR"),
    ]
    axes[1].legend(handles=legend, frameon=False, loc="upper right", fontsize=FS)
    fig.suptitle("Session-wise stability of exploratory MVL-selected HD-like candidates", fontsize=FS_SUPTITLE, y=0.99)
    fig.text(0.5, 0.935, "Each dot is one cell-session observation; sessions are not pooled along the x-axis", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.34, top=0.83, wspace=0.14)

    md = """# Session-wise within-session stability

## What each symbol means

- Each colored point is one **cell-session observation**, jittered only horizontally within its own session.
- The black diamond is that session's median absolute PD difference; the vertical black bar is its interquartile range.
- The dashed line is the median of the session medians, giving each session equal weight; it is descriptive only.
- `n` is the number of curated, full-session MVL-selected cell-session observations in that session.
- `bins≥` is the minimum number of 6° angular bins meeting the ≥50-frame occupancy criterion in both compared segments.

## Cell terminology and inclusion

Cells are restricted to the visually curated ps100 iscell set and full-session occupancy-normalized MVL ≥0.3. They are therefore called **exploratory MVL-selected HD-like candidates**, not definitively classified HD cells, because a calibrated locomotion-speed gate and Rayleigh/time-shift-shuffle validation are still pending.

## Interpretation

This figure can answer whether the observed stability distribution differs descriptively among sessions with different learning/recall roles and goal ports. It does not by itself test a task-role or goal-port effect: cells are nested within sessions and subjects, the design is unbalanced, and some behavioral epochs have lower directional coverage.

"""
    for heading, table in md_tables:
        md += f"## {heading}\n\n{table}\n\n"
    save_figure(
        fig,
        "fig_hd5_sessionwise_within_session_stability",
        {
            "data_root": str(DATA_ROOT),
            "candidate_label": "exploratory MVL-selected HD-like candidates",
            "inclusion": "curated ps100 iscell and full-session occupancy-normalized MVL >= 0.3",
            "point_unit": "cell-session observation",
            "session_summary": "median and IQR",
            "panels": payload_panels,
            "limitations": [
                "No calibrated locomotion-speed gate",
                "No Rayleigh or circular time-shift shuffle criterion",
                "Cells nested within sessions and subjects",
                "Unbalanced task-role and goal-port design",
            ],
        },
        md,
    )
    print("Saved fig_hd5_sessionwise_within_session_stability")


if __name__ == "__main__":
    main()
