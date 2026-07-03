"""Pair-level context for stable and coherently shifted across-session HD tuning."""
from __future__ import annotations

import json
import sys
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
FIG3 = PROJECT / "analysis_session_20260625_123420_5f0c873e" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))

from make_hd_poster_figures import session_metadata  # noqa: E402

CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"
STEM = "fig_f5_8_pair_level_pd_shift_summary"

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])
THRESHOLD_DEG = 30.0

C_LR = "#6f6f6f"
C_RR = "#e06c00"
C_LL = "#0072b2"
C_REF = "#d9d9d9"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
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


def wrap180(values: np.ndarray | float) -> np.ndarray | float:
    return (np.asarray(values) + 180.0) % 360.0 - 180.0


def pair_tick_label(row: pd.Series, infos: dict[str, dict], cycle_ids: dict[tuple[str, int], int]) -> str:
    info1 = infos[row["scan_1"]]
    info2 = infos[row["scan_2"]]
    c1 = cycle_ids[(info1["subject"], info1["goal_port"])]
    c2 = cycle_ids[(info2["subject"], info2["goal_port"])]
    if row["pair_type"] == "lr" and info1["goal_port"] == info2["goal_port"]:
        return f"{c1}\nL-R"
    if row["pair_type"] == "rr":
        return f"{c1}-{c2}\nR-R"
    if row["pair_type"] == "ll":
        return f"{c1}-{c2}\nL-L"
    return f"{c1}-{c2}"


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    cells = cells[
        (cells["exploratory_hd_both"].astype(bool))
        & (cells["high_confidence_p_same"].astype(bool))
        & np.isfinite(cells["delta_pd_deg"].astype(float))
    ].copy()

    pair_order = pairs[pairs["pair_label"].isin(cells["pair_label"].unique())].copy()
    pair_order["sort_subject"] = pair_order["subject"].map({"ROS-1938": 1, "ROS-2172": 2}).fillna(99)
    pair_order = pair_order.sort_values(["sort_subject", "scan_1", "scan_2"]).reset_index(drop=True)

    all_scans = sorted(set(pair_order["scan_1"]) | set(pair_order["scan_2"]))
    infos = {scan: session_metadata(scan) for scan in all_scans}
    subjects = sorted({infos[scan]["subject"] for scan in all_scans})
    subject_ids = {subject: i + 1 for i, subject in enumerate(subjects)}
    cycle_ids: dict[tuple[str, int], int] = {}
    cycle_counts = {subject: 0 for subject in subjects}
    for scan in sorted(all_scans, key=lambda s: (infos[s]["subject"], infos[s]["date"])):
        key = (infos[scan]["subject"], infos[scan]["goal_port"])
        if key not in cycle_ids:
            cycle_counts[infos[scan]["subject"]] += 1
            cycle_ids[key] = cycle_counts[infos[scan]["subject"]]

    colors = {"lr": C_LR, "rr": C_RR, "ll": C_LL}
    rows = []
    for _, pair in pair_order.iterrows():
        sub = cells[cells["pair_label"] == pair["pair_label"]]
        delta = sub["delta_pd_deg"].astype(float).to_numpy()
        mean_shift = float(pair["mean_delta_pd_p095_deg"])
        rows.append({
            "pair_label": pair["pair_label"],
            "subject": pair["subject"],
            "subject_label": f"Subject {subject_ids[pair['subject']]}",
            "pair_type": pair["pair_type"],
            "scan_1": pair["scan_1"],
            "scan_2": pair["scan_2"],
            "display_label": pair_tick_label(pair, infos, cycle_ids),
            "n": int(len(delta)),
            "mean_delta_pd_deg": mean_shift,
            "resultant_R": float(pair["resultant_R_p095"]),
            "median_abs_delta_pd_deg": float(np.median(np.abs(wrap180(delta)))),
            "fraction_abs_delta_le_30": float(np.mean(np.abs(wrap180(delta)) <= THRESHOLD_DEG)),
            "fraction_within_30_of_pair_shift": float(np.mean(np.abs(wrap180(delta - mean_shift)) <= THRESHOLD_DEG)),
            "days_apart": int((pd.Timestamp(infos[pair["scan_2"]]["date"]) - pd.Timestamp(infos[pair["scan_1"]]["date"])).days),
        })
    summary = pd.DataFrame(rows)

    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.8), sharex=False)
    ax_shift, ax_frac = axes
    x = np.arange(len(summary))

    subject_spans = {}
    for subject in subjects:
        xs = [i for i, row in summary.iterrows() if row["subject"] == subject]
        if xs:
            subject_spans[subject] = (min(xs), max(xs))
    for left, right in zip(subjects[:-1], subjects[1:]):
        if left in subject_spans and right in subject_spans:
            boundary = (subject_spans[left][1] + subject_spans[right][0]) / 2
            ax_shift.axvline(boundary, color="#BBBBBB", lw=LW, zorder=1)
            ax_frac.axvline(boundary, color="#BBBBBB", lw=LW, zorder=1)

    ax_shift.axhline(0, color=C_REF, lw=LW_THICK, zorder=1)
    for i, row in summary.iterrows():
        color = colors[row["pair_type"]]
        ax_shift.vlines(i, 0, row["mean_delta_pd_deg"], color=color, lw=LW_THICK, alpha=0.55, zorder=2)
        ax_shift.scatter(i, row["mean_delta_pd_deg"], s=95, color=color, edgecolors="white", linewidths=1.0, zorder=3)

    width = 0.34
    ax_frac.bar(x - width / 2, summary["fraction_abs_delta_le_30"], width=width,
                color="#bdbdbd", edgecolor="none", label="near 0°")
    ax_frac.bar(x + width / 2, summary["fraction_within_30_of_pair_shift"], width=width,
                color="#404040", edgecolor="none", label="near pair shift")

    labels = summary["display_label"].tolist()
    for ax in axes:
        ax.set_xlim(-0.55, len(summary) - 0.45)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=FS_SMALL)
        ax.spines[["top", "right"]].set_visible(False)

    ax_shift.set_title("pair mean ΔPD", fontsize=FS)
    ax_shift.set_ylabel("mean ΔPD (deg)")
    ax_shift.set_ylim(-180, 180)
    ax_shift.set_yticks([-180, -90, 0, 90, 180])

    ax_frac.set_title("cell fraction within 30°", fontsize=FS)
    ax_frac.set_ylabel("fraction of cells")
    ax_frac.set_ylim(0, 1.05)
    ax_frac.set_yticks([0, 0.5, 1.0])
    ax_frac.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.24), ncol=2, fontsize=FS_SMALL)

    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.28, top=0.86, wspace=0.36)

    for ext in ("svg", "png"):
        fig.savefig(OUT / f"{STEM}.{ext}", dpi=300 if ext == "png" else None, bbox_inches="tight")
    plt.close(fig)

    summary_csv = OUT / f"{STEM}_pairs.csv"
    summary.to_csv(summary_csv, index=False)
    payload = {
        "figure_id": STEM,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "source_pair_summary_csv": str(PAIR_CSV),
        "source_per_cell_csv": str(CELL_CSV),
        "inclusion": "HD-like in both sessions and CellReg P_same >= 0.95",
        "threshold_deg": THRESHOLD_DEG,
        "interpretation": "Near-zero fraction quantifies absolute stability; near-pair-shift fraction identifies coherent rotations rather than random instability.",
        "pair_summary_csv": str(summary_csv),
        "pairs": summary.to_dict(orient="records"),
    }
    (OUT / f"{STEM}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{STEM}.md").write_text(
        "# pair-level PD shift summary\n\n"
        "Pair-level context for the three-row example panel. The left panel shows the circular mean PD shift and resultant R for each matched session pair. "
        "The right panel separates absolute near-zero stability from coherent alignment around each pair's own mean shift.\n",
        encoding="utf-8",
    )
    print(f"Saved {STEM} to {OUT}")
    print(summary[["display_label", "n", "mean_delta_pd_deg", "resultant_R", "fraction_abs_delta_le_30", "fraction_within_30_of_pair_shift"]].to_string(index=False))


if __name__ == "__main__":
    main()
