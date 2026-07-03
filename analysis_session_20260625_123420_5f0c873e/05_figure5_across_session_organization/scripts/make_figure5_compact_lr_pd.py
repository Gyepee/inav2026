"""Compact across-session PD organization panel."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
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
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])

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


def shifted_line(ax, shift: float) -> None:
    x = np.linspace(0, 360, 721)
    y = (x + shift) % 360
    y[np.flatnonzero(np.abs(np.diff(y)) > 180) + 1] = np.nan
    ax.plot(x, y, color=C_SHIFT, alpha=0.42, lw=LW, ls="-", zorder=1)


def pair_short_label(pair: pd.Series, animal_ids: dict[str, str], goal_ids: dict[str, int]) -> str:
    return f"{animal_ids[pair['subject']]} g{goal_ids[pair['pair_label']]}"


def narrative_label(pair: pd.Series, animal_ids: dict[str, str]) -> str:
    label = animal_ids[pair["subject"]]
    scan_1 = pair["scan_1"]
    scan_2 = pair["scan_2"]
    if pair["pair_type"] == "lr" and scan_1 == "scan9FYF7CZS":
        return f"stable lr | {label} g3"
    if pair["pair_type"] == "ll":
        return f"learning-learning | {label} g1-g3"
    if pair["pair_type"] == "rr":
        return f"recall-recall | {label} g1-g3"
    if pair["pair_type"] == "lr" and pair["subject"] == "ROS-1938":
        return f"outlier lr | {label} g3"
    if pair["pair_type"] == "lr" and scan_1 == "scan9FY9XM9H":
        return f"moderate lr | {label} g8"
    if pair["pair_type"] == "lr" and scan_1 == "scan9FYDY13E":
        return f"stable lr | {label} g1"
    return f"{pair['pair_type']} | {label}"


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    narrative_order = [
        "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr",
        "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll",
        "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
        "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
    ]
    use = pairs[pairs["pair_label"].isin(narrative_order)].copy()
    use["display_order"] = use["pair_label"].map({label: i for i, label in enumerate(narrative_order)})
    use = use.sort_values("display_order")
    animal_ids = {subject: f"a{i + 1}" for i, subject in enumerate(sorted(use["subject"].unique()))}

    goal_lookup = {}
    for _, pair in use.iterrows():
        if pair["subject"] == "ROS-1938":
            goal_lookup[pair["pair_label"]] = 3
        elif pair["scan_1"] == "scan9FY9XM9H":
            goal_lookup[pair["pair_label"]] = 8
        elif pair["scan_1"] == "scan9FYDY13E":
            goal_lookup[pair["pair_label"]] = 1
        elif pair["scan_1"] == "scan9FYF7CZS":
            goal_lookup[pair["pair_label"]] = 3
        else:
            goal_lookup[pair["pair_label"]] = -1

    fig, axes = plt.subplots(2, 2, figsize=(7.1, 6.6), sharex=True, sharey=True)
    axes = axes.ravel()
    rows = []
    for ax, (_, pair) in zip(axes, use.iterrows()):
        data = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_both"]].copy()
        high = int(data["high_confidence_p_same"].sum())
        ax.plot([0, 360], [0, 360], color=C_REF, alpha=0.55, lw=1.2, ls=":", zorder=0)
        shifted_line(ax, float(pair["mean_delta_pd_all_deg"]))
        ax.scatter(
            data["pd_deg_1"], data["pd_deg_2"],
            s=42, color=C_POINT, alpha=0.84,
            edgecolors="white", linewidths=0.55, zorder=2,
        )
        ax.set_xlim(0, 360)
        ax.set_ylim(0, 360)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([0, 180, 360])
        ax.set_yticks([0, 180, 360])
        ax.set_yticklabels(["0", "180", ""])
        ax.spines[["top", "right"]].set_visible(False)
        label = narrative_label(pair, animal_ids)
        ax.set_title(
            f"{label}\n"
            f"shift {float(pair['mean_delta_pd_all_deg']):+.0f} deg | "
            f"r {float(pair['resultant_R_all']):.2f} | n {int(pair['n_exploratory_hd_both'])}",
            fontsize=13,
            linespacing=0.88,
            pad=6,
        )
        rows.append({
            "pair_label": pair["pair_label"],
            "short_label": label,
            "subject": pair["subject"],
            "scan_learning": pair["scan_1"],
            "scan_recall": pair["scan_2"],
            "goal_port": int(goal_lookup.get(pair["pair_label"], -1)),
            "pair_type": pair["pair_type"],
            "n_hd_like_both": int(pair["n_exploratory_hd_both"]),
            "n_high_confidence_p_same_ge_095": high,
            "mean_delta_pd_deg": float(pair["mean_delta_pd_all_deg"]),
            "resultant_R": float(pair["resultant_R_all"]),
            "median_abs_delta_pd_deg": float(pair["median_abs_delta_pd_all_deg"]),
        })

    for ax in axes:
        ax.tick_params(labelsize=FS_SMALL, pad=2)
    axes[2].set_xlabel("session 1 pd (deg)")
    axes[3].set_xlabel("session 1 pd (deg)")
    axes[0].set_ylabel("session 2 pd (deg)")
    axes[2].set_ylabel("session 2 pd (deg)")
    fig.text(0.50, 0.035, "dotted: no shift | solid: pair mean shift", ha="center", fontsize=12)
    fig.subplots_adjust(left=0.11, right=0.985, bottom=0.13, top=0.925, hspace=0.47, wspace=0.17)

    stem = "fig_f5_compact_across_session_pd_organization"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "sample_unit": "cellreg matched cell nested within session pair",
        "inclusion": "exploratory MVL >= 0.3 in both sessions; selected LL/RR/LR examples",
        "display": {
            "point_color": C_POINT,
            "mean_shift_line_color": C_SHIFT,
            "mean_shift_line_alpha": 0.42,
            "no_shift_line_color": C_REF,
            "no_shift_line_alpha": 0.55,
            "short_labels": "animal id and goal port only",
        },
        "pairs": rows,
        "interpretation": "across-session organization is mostly near-stable across selected stable LR, LL, and RR examples, with one coherent LR outlier shown last",
        "limitations": [
            "exploratory HD-like definition based on MVL threshold",
            "no calibrated locomotion-speed gate or shuffle validation",
            "cells are nested within session pairs",
        ],
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md_rows = [
        "| pair | n | mean delta pd | R | median abs delta pd | high-confidence matches |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        md_rows.append(
            f"| {row['short_label']} | {row['n_hd_like_both']} | {row['mean_delta_pd_deg']:+.1f} deg | "
            f"{row['resultant_R']:.3f} | {row['median_abs_delta_pd_deg']:.1f} deg | "
            f"{row['n_high_confidence_p_same_ge_095']} |"
        )
    md = """# fig_f5_compact_across_session_pd_organization

Compact poster version of across-session PD alignment. Each point is one matched cell that is exploratory HD-like in both sessions. The dotted gray diagonal marks no PD shift; the transparent solid gray line marks the circular mean shift for that pair. The last panel is the coherent LR outlier.

""" + "\n".join(md_rows) + "\n"
    (OUT / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
