"""Create ps100 curated Figure 5 poster panels."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
FIG3 = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))

from make_hd_poster_figures import load_session, scan_dir_for, closed, style_polar  # noqa: E402
from make_hd_candidate_gallery import tuning_metrics  # noqa: E402

CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
FS = int(CFG["style"]["fontsize"])
FS_TITLE, FS_SUPER = FS + 2, FS + 6
LW, LW_THICK = float(CFG["style"]["linewidth_normal"]), float(CFG["style"]["linewidth_thick"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS_TITLE,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "xtick.direction": "out",
    "ytick.direction": "out",
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"
COLORS = ["#CC79A7", "#E69F00", "#0072B2", "#009E73"]
LR_COLOR = "#0072B2"
ALIGNMENT_MARKER_SIZE = 72


def save(fig, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "minimum_font_size_pt": FS,
    })
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(md, encoding="utf-8")


def shifted_line(ax, shift: float, color: str) -> None:
    x = np.linspace(0, 360, 721)
    y = (x + shift) % 360
    y[np.flatnonzero(np.abs(np.diff(y)) > 180) + 1] = np.nan
    ax.plot(x, y, color=color, lw=LW_THICK, ls="--")


def make_alignment(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    use = pairs[(pairs["pair_type"] == "lr") & (pairs["memory_interpretation_eligible"].astype(str) == "True")]
    fig, axes = plt.subplots(1, 4, figsize=(25, 7.2), sharex=True, sharey=True)
    rows = []
    for ax, (_, pair) in zip(axes, use.iterrows()):
        data = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_both"]]
        high = data[data["high_confidence_p_same"]]
        lower = data[~data["high_confidence_p_same"]]
        ax.plot([0, 360], [0, 360], color="#777777", lw=LW, ls=":")
        shifted_line(ax, float(pair["mean_delta_pd_all_deg"]), LR_COLOR)
        ax.scatter(lower["pd_deg_1"], lower["pd_deg_2"], s=ALIGNMENT_MARKER_SIZE, color=LR_COLOR, alpha=0.28, linewidths=0)
        ax.scatter(high["pd_deg_1"], high["pd_deg_2"], s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.90, edgecolors="black", linewidths=1.1)
        ax.set_xlim(0, 360); ax.set_ylim(0, 360); ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([0, 90, 180, 270, 360]); ax.set_yticks([0, 90, 180, 270, 360])
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(
            f"{pair['subject']} | {pair['scan_1']} → {pair['scan_2']}\n"
            f"mean ΔPD {pair['mean_delta_pd_all_deg']:+.1f}° | R {pair['resultant_R_all']:.2f}\n"
            f"n(both HD-like)={len(data)} | n(P_same≥0.95)={len(high)}",
            pad=16,
        )
        rows.append(pair.to_dict())
    axes[0].set_ylabel("PD, cue-absent recall (°)")
    for ax in axes: ax.set_xlabel("PD, cue-guided learning (°)")
    axes[0].scatter([], [], s=ALIGNMENT_MARKER_SIZE, color=LR_COLOR, alpha=0.28, linewidths=0, label="P_same <0.95")
    axes[0].scatter([], [], s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.90, edgecolors="black", linewidths=1.1, label="P_same ≥0.95")
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("Matched gRSC HD representations range from stable alignment to coherent rotation", fontsize=FS_SUPER, y=0.99)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.15, top=0.77, wspace=0.28)
    md = """# Learning–recall PD alignment across curated ps100 pairs

Each dot is one curated CellReg match that meets exploratory MVL≥0.3 in both sessions; this panel does not plot the either-session HD-like set. All learning–recall pairs use the same blue marker color and identical marker area. Black outlines and higher opacity mark `P_same≥0.95`; translucent outline-free dots mark `P_same<0.95`. Panel titles report both the total HD-like-in-both count and the high-confidence subset count. Dotted lines show no PD change and blue dashed lines show the pair's circular mean shift. The four panels are session-pair replicates, while cells are nested observations.

Two pairs remain centered near zero, one shows a moderate ~40° shift, and ROS-1938 shows a coherent ~132° rotation. This is descriptive pending speed/shuffle and final within-session stability validation.
"""
    save(fig, "fig_f5_1_ps100_curated_lr_pd_alignment", {"sample_unit": "cell match nested within four learning-recall pairs", "inclusion": "exploratory MVL >= 0.3 in both sessions", "marker_encoding": {"shared_area_pt2": ALIGNMENT_MARKER_SIZE, "shared_color": LR_COLOR, "outline_free_translucent": "P_same < 0.95", "black_outline_high_opacity": "P_same >= 0.95"}, "pairs": rows}, md)


def make_alignment_without_confidence(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    """PD alignment with every accepted match drawn identically."""
    use = pairs[(pairs["pair_type"] == "lr") & (pairs["memory_interpretation_eligible"].astype(str) == "True")]
    fig, axes = plt.subplots(1, 4, figsize=(25, 7.2), sharex=True, sharey=True)
    rows = []
    for ax, (_, pair) in zip(axes, use.iterrows()):
        data = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_both"]]
        ax.plot([0, 360], [0, 360], color="#777777", lw=LW, ls=":")
        shifted_line(ax, float(pair["mean_delta_pd_all_deg"]), LR_COLOR)
        ax.scatter(
            data["pd_deg_1"], data["pd_deg_2"],
            s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.85,
            edgecolors="black", linewidths=0.8,
        )
        ax.set_xlim(0, 360); ax.set_ylim(0, 360); ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([0, 90, 180, 270, 360]); ax.set_yticks([0, 90, 180, 270, 360])
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(
            f"{pair['subject']} | {pair['scan_1']} → {pair['scan_2']}\n"
            f"mean ΔPD {pair['mean_delta_pd_all_deg']:+.1f}° | R {pair['resultant_R_all']:.2f}\n"
            f"n(both HD-like)={len(data)}",
            pad=16,
        )
        rows.append({**pair.to_dict(), "n_plotted": int(len(data))})
    axes[0].set_ylabel("PD, cue-absent recall (°)")
    for ax in axes:
        ax.set_xlabel("PD, cue-guided learning (°)")
    axes[0].scatter([], [], s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.85, edgecolors="black", linewidths=0.8, label="Curated match; HD-like in both")
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("Learning–recall PD alignment without CellReg-confidence stratification", fontsize=FS_SUPER, y=0.99)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.15, top=0.77, wspace=0.28)
    md = """# Learning–recall PD alignment without confidence stratification

Each point is one curated CellReg match with exploratory occupancy-normalized MVL≥0.3 in both sessions. All accepted matches are drawn with identical marker area, color, opacity, and outline; `P_same` is not used as a visual category or inclusion threshold in this version. The dotted diagonal denotes no PD change and the blue dashed line denotes the pair's circular mean ΔPD.

This is the direct all-match descriptive panel. The confidence-stratified companion figure is retained only as a sensitivity/QC view asking whether the pair-level conclusion persists in the conservative `P_same≥0.95` subset.
"""
    save(
        fig,
        "fig_f5_1a_ps100_curated_lr_pd_alignment_all_matches",
        {
            "sample_unit": "curated matched cell that is exploratory HD-like in both sessions",
            "inclusion": "exploratory MVL >= 0.3 in both sessions; no P_same threshold",
            "marker_encoding": {
                "shared_area_pt2": ALIGNMENT_MARKER_SIZE,
                "shared_color": LR_COLOR,
                "shared_alpha": 0.85,
                "shared_outline": "black",
                "p_same_visual_stratification": False,
            },
            "pairs": rows,
        },
        md,
    )


def make_hd_status_transitions(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    """Show MVL threshold crossings for matches that are HD-like in either session."""
    use = pairs[(pairs["pair_type"] == "lr") & (pairs["memory_interpretation_eligible"].astype(str) == "True")]
    fig, axes = plt.subplots(1, 4, figsize=(25, 7.5), sharex=True, sharey=True)
    records = []
    for ax, (_, pair) in zip(axes, use.iterrows()):
        all_matches = cells[cells["pair_label"] == pair["pair_label"]]
        data = all_matches[all_matches["exploratory_hd_either"]].copy()
        high = data[data["high_confidence_p_same"]]
        lower = data[~data["high_confidence_p_same"]]
        both = data["exploratory_hd_1"] & data["exploratory_hd_2"]
        learning_only = data["exploratory_hd_1"] & ~data["exploratory_hd_2"]
        recall_only = ~data["exploratory_hd_1"] & data["exploratory_hd_2"]
        counts = {
            "both_hd_like": int(both.sum()),
            "learning_only_hd_like": int(learning_only.sum()),
            "recall_only_hd_like": int(recall_only.sum()),
            "either_hd_like_total": int(len(data)),
            "p_same_ge_095_among_either": int(len(high)),
        }

        ax.plot([0, 1], [0, 1], color="#999999", lw=LW, ls=":", zorder=1)
        ax.axvline(0.3, color="#555555", lw=LW, ls="--", zorder=1)
        ax.axhline(0.3, color="#555555", lw=LW, ls="--", zorder=1)
        ax.scatter(lower["mvl_1"], lower["mvl_2"], s=ALIGNMENT_MARKER_SIZE, color=LR_COLOR, alpha=0.28, linewidths=0, zorder=2)
        ax.scatter(high["mvl_1"], high["mvl_2"], s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.90, edgecolors="black", linewidths=1.1, zorder=3)
        label_box = {"facecolor": "white", "edgecolor": "none", "alpha": 0.78, "pad": 1.5}
        ax.text(0.34, 0.96, f"Both\nn={counts['both_hd_like']}", va="top", fontsize=FS, bbox=label_box)
        ax.text(0.02, 0.96, f"Recall only\nn={counts['recall_only_hd_like']}", va="top", fontsize=FS, bbox=label_box)
        ax.text(0.34, 0.03, f"Learning only\nn={counts['learning_only_hd_like']}", va="bottom", fontsize=FS, bbox=label_box)
        goal = int(load_session(scan_dir_for(pair["scan_1"]))["tc"]["goal_port"].iloc[0])
        ax.set_title(f"{pair['subject']} | Goal {goal}\nn(either HD-like)={len(data)}", pad=16)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([0, 0.3, 0.6, 0.9]); ax.set_yticks([0, 0.3, 0.6, 0.9])
        ax.spines[["top", "right"]].set_visible(False)
        records.append({
            "subject": pair["subject"],
            "goal_port": goal,
            "pair_label": pair["pair_label"],
            "scan_learning": pair["scan_1"],
            "scan_recall": pair["scan_2"],
            **counts,
        })

    axes[0].set_ylabel("MVL, cue-absent recall")
    for ax in axes:
        ax.set_xlabel("MVL, cue-guided learning")
    axes[0].scatter([], [], s=ALIGNMENT_MARKER_SIZE, color=LR_COLOR, alpha=0.28, linewidths=0, label="P_same <0.95")
    axes[0].scatter([], [], s=ALIGNMENT_MARKER_SIZE, facecolors=LR_COLOR, alpha=0.90, edgecolors="black", linewidths=1.1, label="P_same ≥0.95")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle("Matched-cell MVL and HD-like status across learning–recall sessions", fontsize=FS_SUPER, y=0.99)
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.21, top=0.77, wspace=0.28)

    table = [
        "| Pair | Both | Learning only | Recall only | Either total | P_same≥0.95 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in records:
        table.append(
            f"| {row['subject']} Goal {row['goal_port']} | {row['both_hd_like']} | "
            f"{row['learning_only_hd_like']} | {row['recall_only_hd_like']} | "
            f"{row['either_hd_like_total']} | {row['p_same_ge_095_among_either']} |"
        )
    md = """# Learning–recall MVL and HD-like status transitions

This panel includes every curated CellReg match that meets the exploratory MVL≥0.3 threshold in **either** learning or recall. Vertical and horizontal dashed lines mark MVL=0.3, separating cells that are HD-like in both sessions, learning only, or recall only. The diagonal dotted line marks equal MVL.

Marker area and color are identical across pairs. Black outlines and higher opacity mark `P_same≥0.95`; translucent outline-free markers indicate `P_same<0.95`. A threshold crossing does not by itself prove biological gain or loss of HD identity: MVL estimation, behavior, directional sampling, signal quality, and CellReg uncertainty can all contribute.

""" + "\n".join(table) + "\n"
    save(
        fig,
        "fig_f5_1b_ps100_curated_lr_hd_status_transitions",
        {
            "sample_unit": "curated matched cell that is exploratory HD-like in either learning or recall",
            "hd_like_threshold": "occupancy-normalized MVL >= 0.3",
            "marker_encoding": {
                "shared_area_pt2": ALIGNMENT_MARKER_SIZE,
                "shared_color": LR_COLOR,
                "outline_free_translucent": "P_same < 0.95",
                "black_outline_high_opacity": "P_same >= 0.95",
            },
            "pairs": records,
        },
        md,
    )


def make_pair_summary(pairs: pd.DataFrame) -> None:
    pairs = pairs[pairs["all_sessions_curated"].astype(str) == "True"].copy()
    fig, ax = plt.subplots(figsize=(12, 8))
    style = {"lr": ("#0072B2", "o", "Learning–recall"), "ll": ("#E69F00", "s", "Learning–learning"), "rr": ("#009E73", "^", "Recall–recall")}
    rows = []
    for _, pair in pairs.iterrows():
        color, marker, label = style[pair["pair_type"]]
        size = 55 + 8 * float(pair["n_exploratory_hd_both"])
        ax.scatter(pair["mean_delta_pd_all_deg"], pair["resultant_R_all"], s=size, color=color, marker=marker, edgecolors="black", linewidths=0.8, alpha=0.85)
        if pair["pair_type"] == "lr" and abs(pair["mean_delta_pd_all_deg"]) > 90:
            ax.annotate("ROS-1938 coherent rotation", (pair["mean_delta_pd_all_deg"], pair["resultant_R_all"]), xytext=(8, 8), textcoords="offset points", fontsize=FS)
        rows.append(pair.to_dict())
    for ptype, (color, marker, label) in style.items():
        ax.scatter([], [], s=100, color=color, marker=marker, edgecolors="black", label=label)
    ax.axvline(0, color="#777777", lw=LW, ls=":")
    ax.set_xlim(-180, 180); ax.set_ylim(0, 1.05)
    ax.set_xticks([-180, -90, 0, 90, 180])
    ax.set_xlabel("Circular mean ΔPD (°)")
    ax.set_ylabel("Population coherence, resultant R")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="lower left")
    lr = pairs[(pairs["pair_type"] == "lr") & (pairs["memory_interpretation_eligible"].astype(str) == "True")]
    summary_lines = [
        f"{row.subject}: {row.mean_delta_pd_all_deg:+.0f}°, R={row.resultant_R_all:.2f}, n={int(row.n_exploratory_hd_both)}"
        for row in lr.itertuples()
    ]
    ax.text(0.54, 0.20, "Eligible learning–recall pairs\n" + "\n".join(summary_lines), transform=ax.transAxes, ha="left", va="bottom", fontsize=FS)
    ax.set_title("Pair-level rotation and coherence", fontsize=FS_SUPER, pad=18)
    md = """# Pair-level rotation and coherence

Each symbol is one curated session pair. Horizontal position is the circular mean cell-wise ΔPD and vertical position is resultant R; marker area reflects the number of exploratory HD-both matches. Large |mean ΔPD| with high R indicates coherent rotation, not heterogeneous remapping. Pair types differ in both elapsed time and behavioral context, so this panel is descriptive rather than a causal goal-change comparison.
"""
    save(fig, "fig_f5_2_ps100_pair_rotation_coherence", {"sample_unit": "session pair", "pairs": rows}, md)


def metrics_for(scan: str, roi: int) -> dict:
    session = load_session(scan_dir_for(scan))
    return tuning_metrics(session["hd"], session["spike_rate"][:, roi], session["dt"])


def make_tuning_examples(pairs: pd.DataFrame, cells: pd.DataFrame) -> None:
    coherent = pairs[(pairs["subject"] == "ROS-1938") & (pairs["pair_type"] == "lr")].iloc[0]
    stable = pairs[(pairs["scan_1"] == "scan9FYF7CZS") & (pairs["pair_type"] == "lr")].iloc[0]
    selected_pairs = [("Coherent rotation", coherent, "#CC79A7"), ("Stable alignment", stable, "#009E73")]
    fig, axes = plt.subplots(2, 4, figsize=(24, 12), subplot_kw={"projection": "polar"})
    records = []
    for row_index, (label, pair, accent) in enumerate(selected_pairs):
        data = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_both"] & cells["high_confidence_p_same"]].copy()
        data["min_mvl"] = data[["mvl_1", "mvl_2"]].min(axis=1)
        data = data.sort_values("min_mvl", ascending=False).head(4)
        for col, (_, cell) in enumerate(data.iterrows()):
            ax = axes[row_index, col]
            m1 = metrics_for(pair["scan_1"], int(cell["original_roi_1"]))
            m2 = metrics_for(pair["scan_2"], int(cell["original_roi_2"]))
            x1, y1 = closed(m1); x2, y2 = closed(m2)
            ax.plot(x1, y1, color="#0072B2", lw=LW_THICK, label="Learning")
            ax.plot(x2, y2, color="#D55E00", lw=LW_THICK, label="Cue-absent recall")
            style_polar(ax)
            ax.set_title(f"ΔPD {cell['delta_pd_deg']:+.1f}° | P_same {cell['p_same']:.3f}\nMVL {cell['mvl_1']:.2f} → {cell['mvl_2']:.2f}", fontsize=FS_TITLE, pad=22)
            records.append(cell.to_dict())
        axes[row_index, 0].text(-0.35, 0.5, label, transform=axes[row_index, 0].transAxes, rotation=90, va="center", ha="center", fontsize=FS_TITLE, weight="bold", color=accent)
    axes[0, 0].legend(frameon=False, bbox_to_anchor=(0.5, -0.34), loc="lower center")
    fig.suptitle("Matched-cell tuning examples confirm stable and coherently rotated pair structure", fontsize=FS_SUPER, y=0.99)
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.10, top=0.82, hspace=0.62, wspace=0.45)
    md = """# Matched tuning examples

Top: four high-confidence, high-MVL matched cells from the ROS-1938 coherent-rotation pair. Bottom: four from the ROS-2172 stable pair. Curves are independently occupancy-normalized and peak-normalized for shape comparison. Examples are selected for visualization and do not replace the full pair-level statistics.
"""
    save(fig, "fig_f5_3_ps100_matched_tuning_examples", {"selection": "top four high-confidence matches by minimum two-session MVL", "cells": records}, md)


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    make_alignment(pairs, cells)
    make_alignment_without_confidence(pairs, cells)
    make_hd_status_transitions(pairs, cells)
    make_pair_summary(pairs)
    make_tuning_examples(pairs, cells)
    print(f"Saved ps100 Figure 5 panels to {OUT}")


if __name__ == "__main__":
    main()
