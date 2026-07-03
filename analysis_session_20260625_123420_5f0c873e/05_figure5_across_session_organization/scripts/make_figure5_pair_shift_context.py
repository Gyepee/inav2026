"""Compact pair-level shift context for Figure 5."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))

PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"

C_OUTLIER = "#0072b2"
C_POINT = "#6f6f6f"
C_LINE = "#bdbdbd"
C_BAND = "#efefef"

FS = int(CFG["style"]["fontsize"])
FS_SMALL = int(CFG["style"]["fontsize_small"])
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
    "ytick.major.size": 0,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "svg.fonttype": CFG["style"]["svg_fonttype"],
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def pair_label(pair: pd.Series) -> str:
    if pair["pair_label"] == "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr":
        return "stable lr a2 g3"
    if pair["pair_label"] == "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr":
        return "stable lr a2 g1"
    if pair["pair_type"] == "ll":
        return "learning-learning a2"
    if pair["pair_type"] == "rr":
        return "recall-recall a2"
    if pair["pair_label"] == "ROS-2172__scan9FY9XM9H+scan9FYAG8VR__lr":
        return "moderate lr a2 g8"
    if pair["subject"] == "ROS-1938":
        return "outlier lr a1 g3"
    return str(pair["pair_label"])


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    order = [
        "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr",
        "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr",
        "ROS-2172__scan9FYDY13E+scan9FYF7CZS__ll",
        "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
        "ROS-2172__scan9FY9XM9H+scan9FYAG8VR__lr",
        "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
    ]
    pairs = pairs[pairs["pair_label"].isin(order)].copy()
    pairs["display_order"] = pairs["pair_label"].map({label: i for i, label in enumerate(order)})
    pairs = pairs.sort_values("display_order")

    y = list(range(len(pairs), 0, -1))
    labels = [pair_label(row) for _, row in pairs.iterrows()]
    x = pairs["mean_delta_pd_all_deg"].to_numpy(float)

    fig, ax = plt.subplots(figsize=(4.6, 2.8))
    ax.axvspan(-20, 20, color=C_BAND, zorder=0)
    ax.axvline(0, color=C_LINE, lw=LW, ls=":", zorder=1)
    ax.hlines(y, 0, x, color=C_LINE, lw=1.4, alpha=0.72, zorder=1)

    rows = []
    for yi, (_, row) in zip(y, pairs.iterrows()):
        is_outlier = row["subject"] == "ROS-1938"
        color = C_OUTLIER if is_outlier else C_POINT
        ax.scatter(
            row["mean_delta_pd_all_deg"], yi,
            s=72, color=color, alpha=0.92,
            edgecolors="white", linewidths=0.7, zorder=3,
        )
        ax.text(
            198, yi,
            f"r {row['resultant_R_all']:.2f} | n {int(row['n_exploratory_hd_both'])}",
            ha="right", va="center", fontsize=8.8, color="#333333",
        )
        rows.append({
            "pair_label": row["pair_label"],
            "short_label": pair_label(row),
            "pair_type": row["pair_type"],
            "mean_delta_pd_deg": float(row["mean_delta_pd_all_deg"]),
            "resultant_R": float(row["resultant_R_all"]),
            "n_hd_like_both": int(row["n_exploratory_hd_both"]),
            "highlighted_outlier": bool(is_outlier),
        })

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    for tick in ax.get_yticklabels():
        tick.set_fontsize(9.5)
    ax.set_xlim(-45, 202)
    ax.set_xticks([-40, 0, 40, 80, 120, 160])
    ax.set_xlabel("pair mean pd shift (deg)", fontsize=10, labelpad=4)
    ax.set_title("pair-level shift context", fontsize=11, pad=4)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", pad=4)
    ax.tick_params(axis="x", labelsize=9.5, pad=2)
    fig.text(0.50, 0.030, "gray band: within +/-20 deg", ha="center", va="bottom", fontsize=8, color="#555555")
    fig.subplots_adjust(left=0.29, right=0.985, bottom=0.30, top=0.86)

    stem = "fig_f5_2_ps100_pair_rotation_coherence"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "sample_unit": "session pair",
        "plot_type": "compact horizontal pair mean PD shift context",
        "marker_encoding": "identical marker size for all pairs; blue highlights the coherent LR outlier",
        "pairs": rows,
        "interpretation": "most selected pairs cluster near zero mean PD shift; the ROS-1938 LR pair is a coherent large-shift outlier",
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md_rows = [
        "| pair | shift | r | n |",
        "|---|---:|---:|---:|",
    ]
    for row in rows:
        md_rows.append(f"| {row['short_label']} | {row['mean_delta_pd_deg']:+.1f} deg | {row['resultant_R']:.3f} | {row['n_hd_like_both']} |")
    md = """# fig_f5_2_ps100_pair_rotation_coherence

Compact pair-level context for the Figure 5 scatter panels. Each marker is one session pair. Marker size is fixed; the blue marker highlights the coherent LR outlier. Horizontal position is the circular mean cell-wise PD shift, with the gray band marking +/-20 deg around zero.

""" + "\n".join(md_rows) + "\n"
    (OUT / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
