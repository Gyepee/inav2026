"""Square, poster-friendly across-session PD organization panel."""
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

C_POINT = "#0072b2"
C_SHIFT = "#4d4d4d"
C_REF = "#BDBDBD"
FS = int(CFG["style"]["fontsize"])
FS_SMALL = int(CFG["style"]["fontsize_small"])
TITLE_FS = 14
LW = float(CFG["style"]["linewidth_normal"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS_SMALL,
    "xtick.labelsize": FS_SMALL,
    "ytick.labelsize": FS_SMALL,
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


PAIR_ORDER = [
    "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr",
    "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll",
    "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
    "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
]


GOAL_LABELS = {
    "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr": "goal 3",
    "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll": "goals 1 to 3",
    "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr": "goals 1 to 3",
    "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr": "goal 3",
}


CONTEXT_LABELS = {
    "lr": "Learning -> recall",
    "ll": "Learning sessions",
    "rr": "Recall sessions",
}


GOAL_CONTEXT_LABELS = {
    "lr": "same goal, within cycle",
    "ll": "different goals, across cycles",
    "rr": "different goals, across cycles",
}


def shifted_line(ax: plt.Axes, shift: float) -> None:
    x = np.linspace(0, 360, 721)
    y = (x + shift) % 360
    y[np.flatnonzero(np.abs(np.diff(y)) > 180) + 1] = np.nan
    ax.plot(x, y, color=C_SHIFT, alpha=0.42, lw=LW, ls="-", zorder=1)


def subject_labels(subjects: list[str]) -> dict[str, str]:
    return {subject: f"Subject {i + 1}" for i, subject in enumerate(sorted(set(subjects)))}


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    use = pairs[pairs["pair_label"].isin(PAIR_ORDER)].copy()
    use["display_order"] = use["pair_label"].map({label: i for i, label in enumerate(PAIR_ORDER)})
    use = use.sort_values("display_order")
    subjects = subject_labels(use["subject"].tolist())

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 7.2), sharex=True, sharey=True)
    axes = axes.ravel()
    rows = []
    for ax, (_, pair) in zip(axes, use.iterrows()):
        pair_label = pair["pair_label"]
        data = cells[(cells["pair_label"] == pair_label) & cells["exploratory_hd_both"]].copy()
        high = int(data["high_confidence_p_same"].sum())
        mean_shift = float(pair["mean_delta_pd_all_deg"])
        n_hd = int(pair["n_exploratory_hd_both"])
        resultant = float(pair["resultant_R_all"])

        ax.plot([0, 360], [0, 360], color=C_REF, alpha=0.55, lw=1.2, ls=":", zorder=0)
        shifted_line(ax, mean_shift)
        ax.scatter(
            data["pd_deg_1"], data["pd_deg_2"],
            s=35, color=C_POINT, alpha=0.84,
            edgecolors="white", linewidths=0.5, zorder=2,
        )
        ax.set_xlim(0, 360)
        ax.set_ylim(0, 360)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([0, 180, 360])
        ax.set_yticks([0, 180, 360])
        ax.set_yticklabels(["0", "180", ""])
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(
            f"{subjects[pair['subject']]}: {GOAL_CONTEXT_LABELS[pair['pair_type']]}\n"
            f"{CONTEXT_LABELS[pair['pair_type']]} | {GOAL_LABELS[pair_label]}\n"
            f"shift {mean_shift:+.0f} deg | R {resultant:.2f} | n {n_hd}",
            fontsize=TITLE_FS,
            linespacing=0.92,
            pad=5,
        )
        rows.append({
            "pair_label": pair_label,
            "subject": pair["subject"],
            "subject_label": subjects[pair["subject"]],
            "context_label": CONTEXT_LABELS[pair["pair_type"]],
            "goal_context_label": GOAL_CONTEXT_LABELS[pair["pair_type"]],
            "goal_label": GOAL_LABELS[pair_label],
            "pair_type": pair["pair_type"],
            "n_hd_like_both": n_hd,
            "n_high_confidence_p_same_ge_095": high,
            "mean_delta_pd_deg": mean_shift,
            "resultant_R": resultant,
            "median_abs_delta_pd_deg": float(pair["median_abs_delta_pd_all_deg"]),
        })

    for ax in axes:
        ax.tick_params(labelsize=FS_SMALL, pad=2)
    axes[2].set_xlabel("session 1 PD (deg)")
    axes[3].set_xlabel("session 1 PD (deg)")
    axes[0].set_ylabel("session 2 PD (deg)")
    axes[2].set_ylabel("session 2 PD (deg)")

    handles = [
        mlines.Line2D([0], [0], marker="o", color="none", markerfacecolor=C_POINT, markeredgecolor="white", markersize=7, label="matched HD-like cell"),
        mlines.Line2D([0], [0], color=C_REF, alpha=0.75, lw=1.4, ls=":", label="no PD shift"),
        mlines.Line2D([0], [0], color=C_SHIFT, alpha=0.50, lw=LW, label="pair mean PD shift"),
    ]
    fig.legend(handles=handles, frameon=False, loc="lower center", ncol=3, fontsize=12, bbox_to_anchor=(0.5, 0.01))
    fig.subplots_adjust(left=0.12, right=0.985, bottom=0.14, top=0.89, hspace=0.68, wspace=0.18)

    stem = "fig_f5_square_across_session_pd_organization"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "sample_unit": "CellReg matched cell nested within session pair",
        "inclusion": "exploratory MVL >= 0.3 in both sessions; selected LR, LL, and RR examples",
        "display": {
            "figure_size_in": [7.2, 7.2],
            "panel_title_font_size_pt": TITLE_FS,
            "point_color": C_POINT,
            "mean_shift_line_color": C_SHIFT,
            "no_shift_line_color": C_REF,
            "labels": "Subject labels and behavioral-context labels are written out; LR/LL/RR abbreviations are omitted from visible text.",
        },
        "pairs": rows,
        "interpretation": "Selected examples show near-stable across-session PD organization in most comparisons and one coherent learning-to-recall rotation in Subject 1.",
        "limitations": [
            "exploratory HD-like definition based on MVL threshold",
            "no calibrated locomotion-speed gate or shuffle validation",
            "cells are nested within session pairs",
        ],
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = """# fig_f5_square_across_session_pd_organization

Square poster version of across-session PD organization. Each point is one CellReg matched cell that is exploratory HD-like in both sessions. The dotted gray diagonal marks no PD shift; the solid gray line marks the circular mean shift for that pair. Panel text uses explicit subject and behavioral-context labels instead of abbreviated LR/LL/RR labels.
"""
    (OUT / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
