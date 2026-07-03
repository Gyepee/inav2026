"""Build Figure 5 PD alignment panels: stable examples and outlier context."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))

PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"

C_BOTH = "#5a8cb5"
C_EITHER = "#9e9e9e"
C_NON_HD = "#e8e8e8"
C_ROT = "#4d4d4d"
C_DIAG = "#bdbdbd"
C_OUTLIER = "#0072b2"
C_PAIR = "#6f6f6f"
C_BAND = "#efefef"

FS = int(CFG["style"]["fontsize"])
FS_SMALL = int(CFG["style"]["fontsize_small"])
FS_POSTER = 14
LW = float(CFG["style"]["linewidth_normal"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS_POSTER,
    "axes.labelsize": FS_POSTER,
    "xtick.labelsize": FS_POSTER,
    "ytick.labelsize": FS_POSTER,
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


STABLE_PAIRS = [
    {
        "pair_label": "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr",
        "title": "Subject 2 | Session 1-2",
        "subtitle": "Delta PD +5.3 deg | R 0.97 | n 18",
        "xlabel": "session 1 PD (deg)",
        "ylabel": "session 2 PD (deg)",
    },
    {
        "pair_label": "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
        "title": "Subject 2 | Session 2-3",
        "subtitle": "Delta PD -11.7 deg | R 0.80 | n 33",
        "xlabel": "session 1 PD (deg)",
        "ylabel": "session 2 PD (deg)",
    },
]

OUTLIER_PAIR = {
    "pair_label": "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
    "title": "Subject 1 | Session 1-2",
    "subtitle": "Delta PD +132.0 deg | R 0.98 | n 18",
    "xlabel": "session 1 PD (deg)",
    "ylabel": "session 2 PD (deg)",
}

PAIR_CONTEXT_ORDER = [
    "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr",
    "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr",
    "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll",
    "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
    "ROS-2172__scan9FY9XM9H+scan9FYAG8VR__lr",
    "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
]

PAIR_CONTEXT_LABELS = {
    "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr": "S2 goal 3",
    "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr": "S2 goal 1",
    "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll": "S2 goals 1->3",
    "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr": "S2 goals 1->3",
    "ROS-2172__scan9FY9XM9H+scan9FYAG8VR__lr": "S2 goal 8",
    "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr": "S1 goal 3",
}

PAIR_CONTEXT_TYPES = {
    "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr": "same-goal learning-recall",
    "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr": "same-goal learning-recall",
    "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll": "different-goal learning-learning",
    "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr": "different-goal recall-recall",
    "ROS-2172__scan9FY9XM9H+scan9FYAG8VR__lr": "same-goal learning-recall",
    "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr": "same-goal learning-recall",
}


def shifted_line(ax: plt.Axes, shift: float, linestyle: str = "--") -> None:
    xs = np.linspace(0, 360, 721)
    ys = (xs + shift) % 360
    jumps = np.where(np.abs(np.diff(ys)) > 180)[0] + 1
    for seg in np.split(np.column_stack([xs, ys]), jumps):
        ax.plot(seg[:, 0], seg[:, 1], color=C_ROT, lw=LW, ls=linestyle, alpha=0.82, zorder=4)


def draw_pd_panel(ax: plt.Axes, cells: pd.DataFrame, pair: pd.Series, spec: dict, show_ylabel: bool = True) -> dict:
    sub = cells[cells["pair_label"] == spec["pair_label"]].copy()
    hd_both = sub[sub["exploratory_hd_both"] == True]
    hd_either = sub[(sub["exploratory_hd_either"] == True) & (sub["exploratory_hd_both"] != True)]
    non_hd = sub[sub["exploratory_hd_either"] != True]
    mean_shift = float(pair["mean_delta_pd_all_deg"])
    R = float(pair["resultant_R_all"])
    n_both = int(pair["n_exploratory_hd_both"])

    ax.scatter(non_hd["pd_deg_1"], non_hd["pd_deg_2"], s=14, color=C_NON_HD, edgecolors="none", alpha=0.45, zorder=1, rasterized=True)
    ax.scatter(hd_either["pd_deg_1"], hd_either["pd_deg_2"], s=30, color=C_EITHER, edgecolors="white", linewidths=0.45, alpha=0.72, zorder=2)
    ax.scatter(hd_both["pd_deg_1"], hd_both["pd_deg_2"], s=58, color=C_BOTH, edgecolors="white", linewidths=0.65, alpha=0.96, zorder=3)
    ax.plot([0, 360], [0, 360], color=C_DIAG, lw=1.1, ls=":", zorder=0)
    shifted_line(ax, mean_shift)

    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel(spec["xlabel"], fontsize=FS_POSTER)
    if show_ylabel:
        ax.set_ylabel(spec["ylabel"], fontsize=FS_POSTER)
    else:
        ax.set_ylabel("")
    ax.set_title(f"{spec['title']}\n{spec['subtitle']}", fontsize=FS_POSTER, pad=6, linespacing=0.95)
    sign = "+" if mean_shift >= 0 else ""
    ax.text(
        0.965, 0.055,
        f"R = {R:.3f}\nDelta PD = {sign}{mean_shift:.1f} deg\nn = {n_both}",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=FS_POSTER,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#cccccc", alpha=0.90),
    )
    return {
        "pair_label": spec["pair_label"],
        "title": spec["title"],
        "subtitle": spec["subtitle"],
        "n_hd_like_both": n_both,
        "n_hd_like_one_session_only": int(len(hd_either)),
        "n_non_hd_background_matches": int(len(non_hd)),
        "mean_delta_pd_deg": mean_shift,
        "resultant_R": R,
        "median_abs_delta_pd_deg": float(pair["median_abs_delta_pd_all_deg"]),
    }


def save_payload(stem: str, payload: dict, md: str) -> None:
    payload = {
        **payload,
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(md, encoding="utf-8")


def make_stable_examples(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(4.7, 8.4), sharex=True, sharey=True)
    rows = []
    for i, (ax, spec) in enumerate(zip(axes, STABLE_PAIRS)):
        pair = pairs[pairs["pair_label"] == spec["pair_label"]].iloc[0]
        rows.append(draw_pd_panel(ax, cells, pair, spec, show_ylabel=True))

    handles = [
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BOTH, markeredgecolor="white", markersize=8, label="HD-like in both sessions"),
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_EITHER, markeredgecolor="white", markersize=6, label="HD-like in one session only"),
        mlines.Line2D([0], [0], color=C_ROT, lw=LW, ls="--", label="mean PD shift"),
        mlines.Line2D([0], [0], color=C_DIAG, lw=1.1, ls=":", label="no shift"),
    ]
    fig.legend(handles=handles, frameon=False, loc="lower left", ncol=1, fontsize=FS_POSTER, bbox_to_anchor=(0.18, 0.005), handlelength=1.8)
    fig.subplots_adjust(left=0.30, right=0.95, bottom=0.29, top=0.94, hspace=0.72)
    stem = "fig_f5_stable_pd_alignment_examples"
    fig.savefig(OUT / f"{stem}.svg")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]))
    plt.close(fig)
    save_payload(
        stem,
        {
            "sample_unit": "CellReg matched cell nested within session pair",
            "shown_pairs": rows,
            "marker_encoding": {
                "blue": "HD-like in both sessions",
                "gray": "HD-like in one session only",
                "pale_gray": "matched cells that are not HD-like in either session",
            },
        },
        "# fig_f5_stable_pd_alignment_examples\n\nTwo stable across-session PD alignment examples.\n",
    )


def make_outlier_with_context(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    fig = plt.figure(figsize=(4.7, 8.4))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 0.63], hspace=0.38)
    ax_scatter = fig.add_subplot(gs[0, 0])
    ax_context = fig.add_subplot(gs[1, 0])

    pair = pairs[pairs["pair_label"] == OUTLIER_PAIR["pair_label"]].iloc[0]
    scatter_row = draw_pd_panel(ax_scatter, cells, pair, OUTLIER_PAIR, show_ylabel=True)

    context = pairs[pairs["pair_label"].isin(PAIR_CONTEXT_ORDER)].copy()
    context["display_order"] = context["pair_label"].map({label: i for i, label in enumerate(PAIR_CONTEXT_ORDER)})
    context = context.sort_values("display_order")
    y = np.arange(len(context), 0, -1)
    x = context["mean_delta_pd_all_deg"].to_numpy(float)
    ax_context.axvspan(-20, 20, color=C_BAND, zorder=0)
    ax_context.axvline(0, color=C_DIAG, lw=LW, ls=":", zorder=1)
    ax_context.hlines(y, 0, x, color=C_DIAG, lw=1.25, alpha=0.72, zorder=1)

    context_rows = []
    for yi, (_, row) in zip(y, context.iterrows()):
        is_outlier = row["pair_label"] == OUTLIER_PAIR["pair_label"]
        ax_context.scatter(
            row["mean_delta_pd_all_deg"], yi,
            s=66, color=C_OUTLIER if is_outlier else C_PAIR,
            edgecolors="white", linewidths=0.65, zorder=3,
        )
        context_rows.append({
            "pair_label": row["pair_label"],
            "label": PAIR_CONTEXT_LABELS[row["pair_label"]],
            "comparison_type": PAIR_CONTEXT_TYPES[row["pair_label"]],
            "mean_delta_pd_deg": float(row["mean_delta_pd_all_deg"]),
            "resultant_R": float(row["resultant_R_all"]),
            "n_hd_like_both": int(row["n_exploratory_hd_both"]),
            "highlighted_outlier": bool(is_outlier),
        })
    ax_context.set_yticks(y)
    ax_context.set_yticklabels([PAIR_CONTEXT_LABELS[label] for label in context["pair_label"]], fontsize=FS_POSTER)
    ax_context.set_xlim(-45, 150)
    ax_context.set_xticks([-40, 0, 40, 80, 120])
    ax_context.set_xlabel("pair mean Delta PD (deg)", fontsize=FS_POSTER)
    ax_context.set_title("Mean PD shift across matched pairs", fontsize=FS_POSTER, pad=4)
    ax_context.spines[["top", "right", "left"]].set_visible(False)
    ax_context.tick_params(axis="y", length=0, pad=4)
    ax_context.tick_params(axis="x", labelsize=FS_POSTER)
    ax_context.text(0.5, -0.32, "gray band: +/-20 deg", transform=ax_context.transAxes, ha="center", va="top", fontsize=FS_POSTER, color="#555555")
    fig.subplots_adjust(left=0.36, right=0.95, bottom=0.11, top=0.95)

    stem = "fig_f5_outlier_pd_alignment_with_context"
    fig.savefig(OUT / f"{stem}.svg")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]))
    plt.close(fig)
    save_payload(
        stem,
        {
            "sample_unit": "CellReg matched cell or session pair",
            "outlier_scatter": scatter_row,
            "pair_context": context_rows,
            "R_definition": "circular resultant length of cell-wise PD shifts; values near 1 indicate coherent shifts across matched HD-like cells",
        },
        "# fig_f5_outlier_pd_alignment_with_context\n\nOutlier across-session PD alignment example with pair-level shift context.\n",
    )


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    make_outlier_with_context(pairs, cells)
    print("Saved outlier context panel")


if __name__ == "__main__":
    main()
