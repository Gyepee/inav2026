"""Compare temporal split-half and cross-day HD stability on a shared y-axis."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FIG3_DIR = HERE.parent
OUTDIR = FIG3_DIR / "poster_figures"
PROJECT = FIG3_DIR.parents[1]
FIG5_DIR = PROJECT / "analysis_session_20260625_123420_5f0c873e" / "05_figure5_across_session_organization"
CELL_CSV = FIG5_DIR / "ps100_curated_per_cell.csv"
PAIR_CSV = FIG5_DIR / "ps100_curated_pair_summary.csv"
SPLIT_CSV = OUTDIR / "fig_hd4_split_half_cells.csv"

sys.path.insert(0, str(HERE))
from make_hd_poster_figures import (  # noqa: E402
    CFG,
    MVL_THRESHOLD,
    C_BLUE,
    C_ORANGE,
    C_GRAY_REF,
    GLOBAL_EXCLUDED_SCANS,
    LW,
    LW_THICK,
    FS,
    session_metadata,
)

STEM = "fig_hd13_between_session_stability_summary"
P_SAME_THRESHOLD = 0.95


def wrap_abs_deg(delta: np.ndarray) -> np.ndarray:
    return np.abs((delta + 180.0) % 360.0 - 180.0)


def summarize(values: np.ndarray) -> dict:
    q25, med, q75 = np.quantile(values, [0.25, 0.50, 0.75])
    return {"n": int(len(values)), "median": float(med), "q25": float(q25), "q75": float(q75)}


def subject_layout(items: list, subject_getter, subjects: list[str]) -> tuple[dict[str, tuple[int, int]], list[float]]:
    spans: dict[str, tuple[int, int]] = {}
    for subject in subjects:
        xs = [i for i, item in enumerate(items) if subject_getter(item) == subject]
        if xs:
            spans[subject] = (min(xs), max(xs))
    boundaries = []
    for left, right in zip(subjects[:-1], subjects[1:]):
        if left in spans and right in spans:
            boundaries.append((spans[left][1] + spans[right][0]) / 2)
    return spans, boundaries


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
    split = pd.read_csv(SPLIT_CSV)
    cells = pd.read_csv(CELL_CSV)
    pairs = pd.read_csv(PAIR_CSV)

    cells = cells[
        (cells["exploratory_hd_both"].astype(bool))
        & (cells["high_confidence_p_same"].astype(bool))
        & np.isfinite(cells["delta_pd_deg"].astype(float))
    ].copy()
    cells["abs_delta_pd_deg"] = wrap_abs_deg(cells["delta_pd_deg"].astype(float).to_numpy())

    pair_order = pairs[pairs["pair_label"].isin(cells["pair_label"].unique())].copy()
    pair_order["sort_subject"] = pair_order["subject"].map({"ROS-1938": 1, "ROS-2172": 2}).fillna(99)
    pair_order = pair_order.sort_values(["sort_subject", "scan_1", "scan_2"]).reset_index(drop=True)

    split_scans = sorted(split["scan"].unique().tolist())
    all_scans = sorted(set(split_scans) | set(pair_order["scan_1"]) | set(pair_order["scan_2"]))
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

    split_order = sorted(split_scans, key=lambda scan: (infos[scan]["subject"], infos[scan]["date"]))
    pair_order["display_label"] = pair_order.apply(lambda r: pair_tick_label(r, infos, cycle_ids), axis=1)
    pair_order["subject_id"] = pair_order["subject"].map(subject_ids)

    split_spans, split_boundaries = subject_layout(split_order, lambda scan: infos[scan]["subject"], subjects)
    pair_records = [row for _, row in pair_order.iterrows()]
    pair_spans, pair_boundaries = subject_layout(pair_records, lambda row: row["subject"], subjects)

    rng = np.random.default_rng(20260629)
    fig, axes = plt.subplots(1, 2, figsize=(14.4, 4.0), sharey=True)
    split_ax, between_ax = axes

    split_role_colors = {"learning": C_BLUE, "recall": C_ORANGE}
    split_summaries = []
    split_medians = []
    for boundary in split_boundaries:
        split_ax.axvline(boundary, color="#BBBBBB", lw=LW, zorder=1)
    for x, scan in enumerate(split_order):
        sub = split[split["scan"] == scan]
        y = sub["abs_delta_pd_deg"].astype(float).to_numpy()
        info = infos[scan]
        color = split_role_colors[info["role"]]
        split_ax.scatter(x + rng.uniform(-0.23, 0.23, len(y)), y, s=30, color=color, alpha=0.55, linewidths=0, zorder=2)
        stats = summarize(y)
        split_ax.vlines(x, stats["q25"], stats["q75"], color="black", lw=LW_THICK, zorder=3)
        split_ax.scatter(x, stats["median"], s=105, marker="D", color="black", edgecolors="white", linewidths=1.0, zorder=4)
        split_medians.append(stats["median"])
        split_summaries.append({
            "scan": scan,
            "subject": info["subject"],
            "subject_label": f"Subject {subject_ids[info['subject']]}",
            "role": info["role"],
            "goal_port": int(info["goal_port"]),
            "cycle": int(cycle_ids[(info["subject"], info["goal_port"])]),
            "n_cell_session_observations": stats["n"],
            "median_abs_delta_pd_deg": stats["median"],
            "q25_abs_delta_pd_deg": stats["q25"],
            "q75_abs_delta_pd_deg": stats["q75"],
        })
    split_half_reference = float(np.median(split_medians))
    split_ax.axhline(split_half_reference, color=C_GRAY_REF, ls="--", lw=LW, zorder=1)
    for subject, (x0, _x1) in split_spans.items():
        split_ax.text(x0 - 0.42, 170, f"Subject {subject_ids[subject]}", ha="left", va="top", fontsize=CFG["style"]["fontsize_small"])

    pair_colors = {"lr": "#6f6f6f", "rr": C_ORANGE, "ll": C_BLUE}
    between_summaries = []
    between_medians = []
    for boundary in pair_boundaries:
        between_ax.axvline(boundary, color="#BBBBBB", lw=LW, zorder=1)
    for x, row in pair_order.iterrows():
        sub = cells[cells["pair_label"] == row["pair_label"]]
        y = sub["abs_delta_pd_deg"].astype(float).to_numpy()
        color = pair_colors.get(row["pair_type"], "#555555")
        between_ax.scatter(x + rng.uniform(-0.23, 0.23, len(y)), y, s=30, color=color, alpha=0.55, linewidths=0, zorder=2)
        stats = summarize(y)
        between_ax.vlines(x, stats["q25"], stats["q75"], color="black", lw=LW_THICK, zorder=3)
        between_ax.scatter(x, stats["median"], s=105, marker="D", color="black", edgecolors="white", linewidths=1.0, zorder=4)
        between_medians.append(stats["median"])
        info1 = infos[row["scan_1"]]
        info2 = infos[row["scan_2"]]
        between_summaries.append({
            "pair_label": row["pair_label"],
            "display_label": row["display_label"],
            "subject": row["subject"],
            "subject_label": f"Subject {int(row['subject_id'])}",
            "pair_type": row["pair_type"],
            "scan_1": row["scan_1"],
            "scan_2": row["scan_2"],
            "role_1": info1["role"],
            "role_2": info2["role"],
            "goal_port_1": int(info1["goal_port"]),
            "goal_port_2": int(info2["goal_port"]),
            "cycle_1": int(cycle_ids[(info1["subject"], info1["goal_port"])]),
            "cycle_2": int(cycle_ids[(info2["subject"], info2["goal_port"])]),
            "days_apart": int((pd.Timestamp(info2["date"]) - pd.Timestamp(info1["date"])).days),
            "n_high_confidence_hd_matched_cells": stats["n"],
            "median_abs_delta_pd_deg": stats["median"],
            "q25_abs_delta_pd_deg": stats["q25"],
            "q75_abs_delta_pd_deg": stats["q75"],
        })
    between_ax.axhline(split_half_reference, color=C_GRAY_REF, ls="--", lw=LW, zorder=1)
    for subject, (x0, _x1) in pair_spans.items():
        between_ax.text(x0 - 0.42, 170, f"Subject {subject_ids[subject]}", ha="left", va="top", fontsize=CFG["style"]["fontsize_small"])

    for ax in axes:
        ax.set_ylim(0, 180)
        ax.set_yticks([0, 45, 90, 135, 180])
        ax.spines[["top", "right"]].set_visible(False)

    split_ax.set_title("temporal split-half", fontsize=FS)
    split_ax.set_ylabel("absolute pd difference (deg)")
    split_ax.set_xlim(-0.55, len(split_order) - 0.45)
    split_ax.set_xticks(range(len(split_order)))
    split_ax.set_xticklabels([str(cycle_ids[(infos[scan]["subject"], infos[scan]["goal_port"])]) for scan in split_order], fontsize=CFG["style"]["fontsize_small"])
    split_ax.set_xlabel("cycle")

    between_ax.set_title(r"between-session |$\Delta$PD|", fontsize=FS)
    between_ax.set_xlim(-0.55, len(pair_order) - 0.45)
    between_ax.set_xticks(range(len(pair_order)))
    between_ax.set_xticklabels(pair_order["display_label"], fontsize=CFG["style"]["fontsize_small"])
    between_ax.set_xlabel("matched session pair")

    split_ax.scatter([], [], s=30, color=split_role_colors["learning"], alpha=0.65, label="Learning-session cells")
    split_ax.scatter([], [], s=30, color=split_role_colors["recall"], alpha=0.65, label="Recall-session cells")
    split_ax.scatter([], [], s=105, marker="D", color="black", label="median; bar = iqr")
    split_ax.plot([], [], color=C_GRAY_REF, ls="--", lw=LW, label="median of group medians")
    split_ax.legend(frameon=False, loc="upper right", fontsize=CFG["style"]["fontsize_small"])

    between_ax.scatter([], [], s=30, color=pair_colors["lr"], alpha=0.65, label="Learning-recall")
    between_ax.scatter([], [], s=30, color=pair_colors["rr"], alpha=0.65, label="Recall-recall")
    between_ax.scatter([], [], s=30, color=pair_colors["ll"], alpha=0.65, label="Learning-learning")
    between_ax.plot([], [], color=C_GRAY_REF, ls="--", lw=LW, label="split-half median")
    between_ax.legend(frameon=False, loc="upper right", fontsize=CFG["style"]["fontsize_small"])

    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.22, top=0.86, wspace=0.18)

    payload = {
        "figure_id": STEM,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_sources": {
            "split_half_cells": str(SPLIT_CSV),
            "per_cell": str(CELL_CSV),
            "pair_summary": str(PAIR_CSV),
        },
        "mvl_threshold": MVL_THRESHOLD,
        "p_same_threshold": P_SAME_THRESHOLD,
        "between_session_inclusion": "matched cells with MVL >= 0.30 in both sessions and pairwise P_same >= 0.95",
        "globally_excluded_scans": GLOBAL_EXCLUDED_SCANS,
        "split_half": {
            "point_unit": "HD-like cell-session observation",
            "median_of_session_medians_abs_delta_pd_deg": float(np.median(split_medians)),
            "sessions": split_summaries,
        },
        "between_session": {
            "point_unit": "high-confidence CellReg matched identity, HD-like in both sessions",
            "split_half_reference_median_abs_delta_pd_deg": split_half_reference,
            "median_of_pair_medians_abs_delta_pd_deg": float(np.median(between_medians)),
            "pairs": between_summaries,
        },
        "role_colors": {"split_half": split_role_colors, "between_session": pair_colors},
        "limitations": [
            "Exploratory MVL-only HD definition",
            "No calibrated speed gate or Rayleigh/shuffle criterion",
            "Cell observations are nested within session/pair, subject, and CellReg run",
        ],
    }

    OUTDIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTDIR / f"{STEM}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{STEM}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)
    (OUTDIR / f"{STEM}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{STEM}.md").write_text(
        "# temporal versus between-session stability summary\n\n"
        "Companion panel to `fig_hd4_within_session_stability_summary`. "
        "The left panel reuses temporal split-half cell-session observations; the right panel shows cross-day matched cells on the same y-axis. "
        "Between-session points are curated ps100 CellReg identities with `P_same >= 0.95` and `MVL >= 0.30` in both sessions.\n",
        encoding="utf-8",
    )
    cells.to_csv(OUTDIR / f"{STEM}_cells.csv", index=False)
    print(f"Saved {STEM} to {OUTDIR}")
    print(f"split sessions: {len(split_order)}")
    print(f"between-session pairs: {len(pair_order)}")
    print(f"between-session cells: {len(cells)}")


if __name__ == "__main__":
    main()
