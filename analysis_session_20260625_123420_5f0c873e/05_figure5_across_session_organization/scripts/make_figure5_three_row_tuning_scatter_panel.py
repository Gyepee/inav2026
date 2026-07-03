"""Build a 3-row matched tuning + PD scatter Figure 5 panel."""
from __future__ import annotations

import json
import sys
import argparse
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
FIG3 = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))

from make_hd_candidate_gallery import tuning_metrics  # noqa: E402
from make_hd_poster_figures import closed, load_session, scan_dir_for  # noqa: E402


CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])

C_SESSION_1 = "#0072B2"
C_SESSION_2 = "#D55E00"
C_BOTH = "#5a8cb5"
C_EITHER = "#9e9e9e"
C_NON_HD = "#e8e8e8"
C_ROT = "#4d4d4d"
C_DIAG = "#bdbdbd"

ROWS = [
    {
        "pair_label": "ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr",
        "row_label": "Subject 2 | same goal | 1 day apart",
        "detail": "stable alignment",
    },
    {
        "pair_label": "ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr",
        "row_label": "Subject 2 | different goals | 2 days apart",
        "detail": "changed-goal alignment",
    },
    {
        "pair_label": "ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr",
        "row_label": "Subject 1 | same goal | 1 day apart",
        "detail": "coherent rotation",
    },
]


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


def shifted_line(ax: plt.Axes, shift: float) -> None:
    xs = np.linspace(0, 360, 721)
    ys = (xs + shift) % 360
    jumps = np.where(np.abs(np.diff(ys)) > 180)[0] + 1
    for seg in np.split(np.column_stack([xs, ys]), jumps):
        ax.plot(seg[:, 0], seg[:, 1], color=C_ROT, lw=LW, ls="--", alpha=0.82, zorder=4)


def style_small_polar(ax: plt.Axes) -> None:
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0, 90, 180, 270]))
    ax.set_xticklabels(["0", "90", "180", "270"], fontsize=FS_SMALL)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.05)
    ax.grid(color="#d9d9d9", lw=0.8)


def metrics_for(scan: str, roi: int, cache: dict[str, dict]) -> dict:
    if scan not in cache:
        cache[scan] = load_session(scan_dir_for(scan))
    session = cache[scan]
    return tuning_metrics(session["hd"], session["spike_rate"][:, roi], session["dt"])


def draw_polar_example(ax: plt.Axes, cell: pd.Series, session_cache: dict[str, dict]) -> dict:
    # Critical CellReg mapping note:
    # CellReg indices address the curated/iscell-filtered footprint stack. A previous
    # version accidentally plotted filtered_index_* directly as aligned ROI indices,
    # which can draw the wrong cell. Always plot using original_roi_* after the
    # CellReg -> cell_idx.npy -> full aligned ROI mapping computed upstream.
    m1 = metrics_for(cell["scan_1"], int(cell["original_roi_1"]), session_cache)
    m2 = metrics_for(cell["scan_2"], int(cell["original_roi_2"]), session_cache)
    x1, y1 = closed(m1)
    x2, y2 = closed(m2)
    ax.plot(x1, y1, color=C_SESSION_1, lw=LW_THICK)
    ax.plot(x2, y2, color=C_SESSION_2, lw=LW_THICK)
    style_small_polar(ax)
    ax.set_title(
        f"ΔPD {cell['delta_pd_deg']:+.1f} deg\n"
        f"MVL {cell['mvl_1']:.2f}->{cell['mvl_2']:.2f}",
        fontsize=FS_SMALL,
        pad=10,
    )
    return {
        "cellreg_registered_row": int(cell["cellreg_registered_row"]),
        "filtered_index_1": int(cell["filtered_index_1"]),
        "filtered_index_2": int(cell["filtered_index_2"]),
        "original_roi_1": int(cell["original_roi_1"]),
        "original_roi_2": int(cell["original_roi_2"]),
        "cell_name_1": str(cell["cell_name_1"]),
        "cell_name_2": str(cell["cell_name_2"]),
        "delta_pd_deg": float(cell["delta_pd_deg"]),
        "mvl_1": float(cell["mvl_1"]),
        "mvl_2": float(cell["mvl_2"]),
        "p_same": float(cell["p_same"]),
        "target_error_deg": float(cell["target_error_deg"]),
    }


def draw_scatter(ax: plt.Axes, pair: pd.Series, cells: pd.DataFrame, show_ylabel: bool) -> None:
    sub = cells[cells["pair_label"] == pair["pair_label"]].copy()
    hd_both = sub[sub["exploratory_hd_both"] == True]
    hd_either = sub[(sub["exploratory_hd_either"] == True) & (sub["exploratory_hd_both"] != True)]
    non_hd = sub[sub["exploratory_hd_either"] != True]

    ax.scatter(non_hd["pd_deg_1"], non_hd["pd_deg_2"], s=11, color=C_NON_HD, edgecolors="none", alpha=0.42, zorder=1, rasterized=True)
    ax.scatter(hd_either["pd_deg_1"], hd_either["pd_deg_2"], s=24, color=C_EITHER, edgecolors="white", linewidths=0.35, alpha=0.72, zorder=2)
    ax.scatter(hd_both["pd_deg_1"], hd_both["pd_deg_2"], s=48, color=C_BOTH, edgecolors="white", linewidths=0.55, alpha=0.96, zorder=3)
    ax.plot([0, 360], [0, 360], color=C_DIAG, lw=1.0, ls=":", zorder=0)
    shifted_line(ax, float(pair["mean_delta_pd_all_deg"]))

    ax.set_xlim(0, 360)
    ax.set_ylim(0, 360)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([0, 90, 180, 270, 360])
    ax.set_yticks([0, 90, 180, 270, 360])
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlabel("session 1 PD (deg)", fontsize=FS)
    ax.set_ylabel("session 2 PD (deg)" if show_ylabel else "", fontsize=FS)
    ax.set_title(
        f"mean ΔPD {pair['mean_delta_pd_all_deg']:+.1f} deg | "
        f"R {pair['resultant_R_all']:.2f} | n {int(pair['n_exploratory_hd_both'])}",
        fontsize=FS,
        pad=8,
    )


def angular_error_deg(values: pd.Series, target_deg: float) -> pd.Series:
    return ((values - target_deg + 180.0) % 360.0 - 180.0).abs()


def select_examples(
    row_cells: pd.DataFrame,
    target_delta_deg: float,
    rank_offset: int = 0,
    min_mvl_display: float = 0.0,
    selection_mode: str = "near_shiftline",
) -> pd.DataFrame:
    data = row_cells[row_cells["exploratory_hd_both"] & row_cells["high_confidence_p_same"]].copy()
    data["min_mvl"] = data[["mvl_1", "mvl_2"]].min(axis=1)
    data = data[data["min_mvl"] >= min_mvl_display].copy()
    data["target_error_deg"] = angular_error_deg(data["delta_pd_deg"], target_delta_deg)
    if selection_mode == "top_min_mvl":
        ranked = data.sort_values(
            ["min_mvl", "p_same"],
            ascending=[False, False],
        )
    else:
        ranked = data.sort_values(
            ["target_error_deg", "min_mvl", "p_same"],
            ascending=[True, False, False],
        )
    return ranked.iloc[rank_offset:rank_offset + 3]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rank-offset", type=int, default=0, help="Skip this many ranked candidate examples per row.")
    parser.add_argument("--min-mvl-display", type=float, default=0.0, help="Display-only minimum MVL in both sessions.")
    parser.add_argument(
        "--selection-mode",
        choices=["near_shiftline", "top_min_mvl"],
        default="near_shiftline",
        help="Example ranking rule.",
    )
    parser.add_argument("--stem-suffix", default="", help="Suffix appended to the output file stem.")
    args = parser.parse_args()

    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    session_cache: dict[str, dict] = {}

    fig = plt.figure(figsize=(16.0, 12.0))
    gs = gridspec.GridSpec(
        3, 4,
        figure=fig,
        width_ratios=[1.0, 1.0, 1.0, 1.08],
        height_ratios=[1.0, 1.0, 1.0],
        wspace=0.42,
        hspace=0.62,
    )

    payload_rows = []
    for r, spec in enumerate(ROWS):
        pair = pairs[pairs["pair_label"] == spec["pair_label"]].iloc[0]
        row_cells = cells[cells["pair_label"] == spec["pair_label"]]
        examples = select_examples(
            row_cells,
            float(pair["mean_delta_pd_all_deg"]),
            args.rank_offset,
            args.min_mvl_display,
            args.selection_mode,
        )
        example_records = []

        for c, (_, cell) in enumerate(examples.iterrows()):
            ax = fig.add_subplot(gs[r, c], projection="polar")
            example_records.append(draw_polar_example(ax, cell, session_cache))
            if c == 0:
                ax.text(
                    -0.30, 0.50,
                    f"{spec['row_label']}\n{spec['detail']}",
                    transform=ax.transAxes,
                    rotation=90,
                    ha="center",
                    va="center",
                    fontsize=FS,
                    weight="bold",
                )

        ax_scatter = fig.add_subplot(gs[r, 3])
        draw_scatter(ax_scatter, pair, cells, show_ylabel=True)

        payload_rows.append({
            **spec,
            "pair_label": spec["pair_label"],
            "scan_1": str(pair["scan_1"]),
            "scan_2": str(pair["scan_2"]),
            "mean_delta_pd_deg": float(pair["mean_delta_pd_all_deg"]),
            "resultant_R": float(pair["resultant_R_all"]),
            "n_hd_like_both": int(pair["n_exploratory_hd_both"]),
            "polar_examples": example_records,
        })

    handles = [
        mlines.Line2D([0], [0], color=C_SESSION_1, lw=LW_THICK, label="session 1 tuning"),
        mlines.Line2D([0], [0], color=C_SESSION_2, lw=LW_THICK, label="session 2 tuning"),
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BOTH, markeredgecolor="white", markersize=8, label="HD-like in both"),
        mlines.Line2D([0], [0], marker="o", color="w", markerfacecolor=C_EITHER, markeredgecolor="white", markersize=6, label="HD-like in one session only"),
        mlines.Line2D([0], [0], color=C_ROT, lw=LW, ls="--", label="mean PD shift"),
        mlines.Line2D([0], [0], color=C_DIAG, lw=1.0, ls=":", label="no shift"),
    ]
    fig.legend(handles=handles, frameon=False, loc="lower center", ncol=3, fontsize=FS_SMALL, bbox_to_anchor=(0.52, 0.01))
    fig.subplots_adjust(left=0.09, right=0.985, top=0.94, bottom=0.10)

    stem = f"fig_f5_4_three_row_tuning_scatter_panel{args.stem_suffix}"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "layout": "three rows; three matched-cell polar tuning examples plus one PD alignment scatter per row",
        "critical_mapping": "CellReg 1-based curated/iscell-filtered position -> cell_idx.npy -> original_roi_* full aligned ROI; polar curves are plotted from original_roi_*, not filtered_index_*",
        "bug_note": "Earlier draft versions of this script accidentally used filtered_index_* for polar plotting, which could draw a different ROI than the selected matched cell.",
        "selection": (
            "top high-confidence HD-like-in-both matches by minimum two-session MVL"
            if args.selection_mode == "top_min_mvl"
            else "high-confidence HD-like-in-both matches closest to the pair-level mean dPD; ties favor stronger minimum MVL and P_same"
        ),
        "selection_mode": args.selection_mode,
        "rank_offset": int(args.rank_offset),
        "min_mvl_display": float(args.min_mvl_display),
        "rows": payload_rows,
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# fig_f5_4_three_row_tuning_scatter_panel\n\n"
        "Three-row panel combining matched-cell polar tuning examples and pair-level PD alignment scatters. "
        "The scatter panels omit the internal annotation box because pair-level mean dPD, R, and n are reported in the scatter title.\n",
        encoding="utf-8",
    )
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
