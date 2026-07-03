"""Map matched learning–recall HD-like status categories onto corrected footprints."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
FIG3 = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))
from make_hd_poster_figures import load_session, scan_dir_for  # noqa: E402

OUT = GROUP / "footprint_maps"
OUT.mkdir(parents=True, exist_ok=True)
PAIR_CSV = GROUP / "ps100_curated_pair_summary.csv"
CELL_CSV = GROUP / "ps100_curated_per_cell.csv"
CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
FS = int(CFG["style"]["fontsize"])
FS_TITLE, FS_SUPER = FS + 2, FS + 6
COLORS = {"both": "#0072B2", "learning_only": "#E69F00", "recall_only": "#CC79A7"}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS_TITLE,
    "legend.fontsize": FS,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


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


def projection(stack: np.ndarray) -> np.ndarray:
    image = np.max(stack, axis=2)
    positive = image[image > 0]
    scale = float(np.percentile(positive, 99.5)) if len(positive) else 1.0
    return np.sqrt(np.clip(image / max(scale, 1e-12), 0, 1))


def load_pair_footprints(path: Path) -> list[np.ndarray]:
    with h5py.File(path, "r") as h5:
        refs = h5["cell_registered_struct/spatial_footprints_corrected"]
        return [np.asarray(h5[refs[0, i]], float) for i in range(2)]


def category(row: pd.Series) -> str:
    if bool(row["exploratory_hd_1"]) and bool(row["exploratory_hd_2"]):
        return "both"
    if bool(row["exploratory_hd_1"]):
        return "learning_only"
    return "recall_only"


def draw_pair(axes, pair: pd.Series, cells: pd.DataFrame) -> dict:
    data = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_either"]].copy()
    data["status_category"] = data.apply(category, axis=1)
    stacks = load_pair_footprints(Path(pair["cellreg_result"]))
    counts = data["status_category"].value_counts().to_dict()
    for session, ax in enumerate(axes):
        ax.imshow(projection(stacks[session]), cmap="gray", origin="upper", vmin=0, vmax=1)
        for _, cell in data.iterrows():
            cat = cell["status_category"]
            filtered = int(cell[f"filtered_index_{session + 1}"])
            footprint = stacks[session][:, :, filtered]
            threshold = 0.30 * float(np.max(footprint))
            if threshold > 0:
                ax.contour(
                    footprint,
                    levels=[threshold],
                    colors=[COLORS[cat]],
                    linewidths=1.0,
                    linestyles="solid",
                )
        scan = pair[f"scan_{session + 1}"]
        role = "Cue-guided learning" if session == 0 else "Cue-absent recall"
        n_hd = int(data[f"exploratory_hd_{session + 1}"].sum())
        ax.set_title(f"{role}\n{scan} · n(HD-like)={n_hd}")
        ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values(): spine.set_visible(False)
    goal = int(load_session(scan_dir_for(str(pair["scan_1"]))) ["tc"]["goal_port"].iloc[0])
    axes[0].text(
        1.05, -0.10,
        f"Both: {counts.get('both', 0)}   |   Learning only: {counts.get('learning_only', 0)}   |   Recall only: {counts.get('recall_only', 0)}",
        transform=axes[0].transAxes, ha="center", va="top", fontsize=FS,
    )
    return {
        "subject": pair["subject"],
        "goal_port": goal,
        "pair_label": pair["pair_label"],
        "scan_learning": pair["scan_1"],
        "scan_recall": pair["scan_2"],
        "n_matched_hd_like_either": int(len(data)),
        "n_both_hd_like": int(counts.get("both", 0)),
        "n_learning_only_hd_like": int(counts.get("learning_only", 0)),
        "n_recall_only_hd_like": int(counts.get("recall_only", 0)),
        "cells": data[[
            "filtered_index_1", "filtered_index_2", "original_roi_1", "original_roi_2",
            "mvl_1", "mvl_2", "exploratory_hd_1", "exploratory_hd_2", "status_category",
        ]].to_dict(orient="records"),
    }


def legend_handles() -> list[Line2D]:
    return [
        Line2D([0], [0], color=COLORS["both"], lw=2.2, label="HD-like in both"),
        Line2D([0], [0], color=COLORS["learning_only"], lw=2.2, label="Learning only"),
        Line2D([0], [0], color=COLORS["recall_only"], lw=2.2, label="Recall only"),
    ]


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    use = pairs[(pairs["pair_type"] == "lr") & (pairs["memory_interpretation_eligible"].astype(str) == "True")].copy()
    records = []
    fig, axes = plt.subplots(2, 4, figsize=(29, 14))
    for pair_number, (_, pair) in enumerate(use.iterrows()):
        row = pair_number // 2
        col = (pair_number % 2) * 2
        record = draw_pair(axes[row, col:col + 2], pair, cells)
        records.append(record)
        axes[row, col].text(-0.08, 1.18, f"{record['subject']} · Goal {record['goal_port']}", transform=axes[row, col].transAxes, fontsize=FS_TITLE, weight="bold")

        pair_fig, pair_axes = plt.subplots(1, 2, figsize=(15, 7.5))
        pair_record = draw_pair(pair_axes, pair, cells)
        pair_fig.suptitle(f"{pair_record['subject']} · Goal {pair_record['goal_port']} | matched HD-like footprint map", fontsize=FS_SUPER, y=0.99)
        pair_fig.legend(handles=legend_handles(), frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01))
        pair_fig.subplots_adjust(left=0.03, right=0.98, bottom=0.23, top=0.80, wspace=0.10)
        stem = f"lr_hd_footprints_{pair_record['subject'].replace('-', '').lower()}_goal{pair_record['goal_port']}"
        pair_md = """# Matched HD-like footprint map

All contours are solid. Colors encode whether the matched identity is HD-like in both sessions, learning only, or recall only. Learning-only and recall-only identities are outlined in both panels so their registered counterparts remain visible. CellReg `P_same` is not used as a visual category. Counts are printed below the paired panels rather than inside the footprint image.
"""
        save(pair_fig, stem, {"pair": pair_record, "hd_like_threshold": "MVL >= 0.3", "p_same_visual_encoding": False}, pair_md)

    fig.suptitle("Spatial distribution of matched HD-like cells across learning–recall pairs", fontsize=FS_SUPER, y=0.99)
    fig.legend(handles=legend_handles(), frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01))
    fig.subplots_adjust(left=0.04, right=0.99, bottom=0.12, top=0.88, hspace=0.48, wspace=0.10)
    md = """# Learning–recall matched HD-like footprint maps

Four behavior-eligible learning–recall pairs are shown; the excluded ROS-2172 goal-4 cycle is absent. Backgrounds are display-normalized CellReg-corrected footprint projections. All contours are solid, and category counts are printed below each pair. Learning-only and recall-only identities are outlined in both panels so their registered spatial counterparts remain visible.

- Blue: HD-like in both sessions.
- Orange: HD-like in learning only.
- Purple: HD-like in recall only.

These are exploratory HD-like categories, not definitive HD classifications, because speed-gated and shuffle/Rayleigh validation remain pending. The figure localizes matched cells but does not test anatomical clustering.
"""
    save(fig, "fig_f5_0_lr_pair_hd_like_footprint_maps", {
        "sample_unit": "curated CellReg match that is exploratory HD-like in either session",
        "hd_like_threshold": "occupancy-normalized MVL >= 0.3",
        "p_same_visual_encoding": False,
        "pairs": records,
    }, md)
    print(f"Saved learning–recall HD-like footprint maps to {OUT}")


if __name__ == "__main__":
    main()
