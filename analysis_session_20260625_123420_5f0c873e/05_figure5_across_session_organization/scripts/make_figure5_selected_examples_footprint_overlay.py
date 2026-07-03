"""Overlay selected matched tuning examples on CellReg-corrected footprints."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
OUT = GROUP / "footprint_maps"
OUT.mkdir(parents=True, exist_ok=True)

PROJECT = GROUP.parents[1]
CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
PAIR_CSV = GROUP / "ps100_curated_pair_summary.csv"
CELL_CSV = GROUP / "ps100_curated_per_cell.csv"
DEFAULT_EXAMPLES_JSON = GROUP / "fig_f5_4_three_row_tuning_scatter_panel_top_min_mvl.json"

FS = 14
FS_SMALL = 11
COLORS = {"both": "#0072B2", "session1_only": "#E69F00", "session2_only": "#CC79A7"}
HIGHLIGHT = "#f0e442"
HIGHLIGHT_EDGE = "#111111"
EXAMPLE_LABELS = ["A", "B", "C"]

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS,
    "legend.fontsize": FS_SMALL,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def projection(stack: np.ndarray) -> np.ndarray:
    image = np.max(stack, axis=2)
    positive = image[image > 0]
    scale = float(np.percentile(positive, 99.5)) if len(positive) else 1.0
    return np.sqrt(np.clip(image / max(scale, 1e-12), 0, 1))


def load_pair_footprints(path: Path) -> list[np.ndarray]:
    with h5py.File(path, "r") as h5:
        refs = h5["cell_registered_struct/spatial_footprints_corrected"]
        return [np.asarray(h5[refs[0, i]], float) for i in range(2)]


def status_category(cell: pd.Series) -> str:
    if bool(cell["exploratory_hd_1"]) and bool(cell["exploratory_hd_2"]):
        return "both"
    if bool(cell["exploratory_hd_1"]):
        return "session1_only"
    return "session2_only"


def contour_cell(
    ax: plt.Axes,
    footprint: np.ndarray,
    color: str,
    linewidth: float,
    alpha: float = 1.0,
    zorder: int = 2,
) -> tuple[float, float] | None:
    peak = float(np.nanmax(footprint))
    if not np.isfinite(peak) or peak <= 0:
        return None
    level = 0.30 * peak
    ax.contour(
        footprint,
        levels=[level],
        colors=[color],
        linewidths=linewidth,
        alpha=alpha,
        zorder=zorder,
    )
    yy, xx = np.nonzero(footprint >= level)
    if len(xx) == 0:
        y, x = np.unravel_index(int(np.nanargmax(footprint)), footprint.shape)
        return float(x), float(y)
    weights = footprint[yy, xx]
    return float(np.average(xx, weights=weights)), float(np.average(yy, weights=weights))


def selected_cells_from_panel(examples_json: Path, cells: pd.DataFrame) -> list[dict]:
    panel = json.loads(examples_json.read_text(encoding="utf-8"))
    selected = []
    for label, row in zip(EXAMPLE_LABELS, panel["rows"]):
        examples = []
        for example_i, example in enumerate(row["polar_examples"], start=1):
            hit = cells[
                (cells["pair_label"] == row["pair_label"])
                & (cells["cellreg_registered_row"] == int(example["cellreg_registered_row"]))
            ]
            if len(hit) != 1:
                raise RuntimeError(
                    f"Expected one selected cell for {row['pair_label']} row "
                    f"{example['cellreg_registered_row']}; found {len(hit)}"
                )
            examples.append({
                "example_index": example_i,
                "panel_example": example,
                "cell": hit.iloc[0].to_dict(),
            })
        selected.append({
            "label": label,
            "row_label": row["row_label"],
            "detail": row["detail"],
            "pair_label": row["pair_label"],
            "examples": examples,
        })
    return selected


def draw_pair_row(
    axes: np.ndarray,
    pair: pd.Series,
    all_cells: pd.DataFrame,
    selected: dict,
) -> dict:
    pair_cells = all_cells[(all_cells["pair_label"] == pair["pair_label"]) & all_cells["exploratory_hd_either"]].copy()
    pair_cells["status_category"] = pair_cells.apply(status_category, axis=1)
    stacks = load_pair_footprints(Path(pair["cellreg_result"]))
    selected_examples = [
        {
            "example_index": item["example_index"],
            "panel_example": item["panel_example"],
            "cell": pd.Series(item["cell"]),
        }
        for item in selected["examples"]
    ]

    for session_i, ax in enumerate(axes):
        stack = stacks[session_i]
        ax.imshow(projection(stack), cmap="gray", origin="upper", vmin=0, vmax=1)

        for _, cell in pair_cells.iterrows():
            filtered = int(cell[f"filtered_index_{session_i + 1}"])
            contour_cell(
                ax,
                stack[:, :, filtered],
                color=COLORS[cell["status_category"]],
                linewidth=1.15,
                alpha=0.70,
                zorder=2,
            )

        for item in selected_examples:
            selected_cell = item["cell"]
            selected_filtered = int(selected_cell[f"filtered_index_{session_i + 1}"])
            contour_cell(
                ax,
                stack[:, :, selected_filtered],
                color=HIGHLIGHT_EDGE,
                linewidth=5.0,
                alpha=1.0,
                zorder=5,
            )
            contour_cell(
                ax,
                stack[:, :, selected_filtered],
                color=HIGHLIGHT,
                linewidth=3.2,
                alpha=1.0,
                zorder=6,
            )

        ax.set_title(f"session {session_i + 1}\n{pair[f'scan_{session_i + 1}']}", fontsize=FS)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    axes[0].text(
        -0.08,
        0.50,
        f"{selected['label']}: {selected['row_label']}\n{selected['detail']}",
        transform=axes[0].transAxes,
        rotation=90,
        ha="center",
        va="center",
        fontsize=FS,
        weight="bold",
    )

    example_records = []
    for item in selected_examples:
        selected_cell = item["cell"]
        example_records.append({
            "example_index": int(item["example_index"]),
            "cellreg_registered_row": int(selected_cell["cellreg_registered_row"]),
            "filtered_index_1": int(selected_cell["filtered_index_1"]),
            "filtered_index_2": int(selected_cell["filtered_index_2"]),
            "original_roi_1": int(selected_cell["original_roi_1"]),
            "original_roi_2": int(selected_cell["original_roi_2"]),
            "cell_name_1": str(selected_cell["cell_name_1"]),
            "cell_name_2": str(selected_cell["cell_name_2"]),
            "p_same": float(selected_cell["p_same"]),
            "mvl_1": float(selected_cell["mvl_1"]),
            "mvl_2": float(selected_cell["mvl_2"]),
            "delta_pd_deg": float(selected_cell["delta_pd_deg"]),
            "status_category": status_category(selected_cell),
        })

    return {
        "label": selected["label"],
        "pair_label": selected["pair_label"],
        "row_label": selected["row_label"],
        "detail": selected["detail"],
        "scan_1": str(pair["scan_1"]),
        "scan_2": str(pair["scan_2"]),
        "selected_examples": example_records,
    }


def legend_handles() -> list[Line2D]:
    return [
        Line2D([0], [0], color=COLORS["both"], lw=2.0, alpha=0.60, label="HD-like in both"),
        Line2D([0], [0], color=COLORS["session1_only"], lw=2.0, alpha=0.60, label="session 1 only"),
        Line2D([0], [0], color=COLORS["session2_only"], lw=2.0, alpha=0.60, label="session 2 only"),
        Line2D([0], [0], color=HIGHLIGHT, lw=4.0, label="selected example (bold contour)"),
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--examples-json", type=Path, default=DEFAULT_EXAMPLES_JSON)
    parser.add_argument("--stem", default="fig_f5_5_selected_tuning_examples_footprint_overlay")
    args = parser.parse_args()

    pairs = pd.read_csv(PAIR_CSV)
    cells = pd.read_csv(CELL_CSV)
    selected = selected_cells_from_panel(args.examples_json, cells)

    fig, axes = plt.subplots(3, 2, figsize=(10.5, 13.0))
    records = []
    for row_i, item in enumerate(selected):
        pair = pairs[pairs["pair_label"] == item["pair_label"]].iloc[0]
        records.append(draw_pair_row(axes[row_i, :], pair, cells, item))

    fig.legend(handles=legend_handles(), frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.5, 0.015))
    fig.suptitle("Selected tuning examples localized on matched-cell footprints", fontsize=FS, y=0.985)
    fig.subplots_adjust(left=0.12, right=0.98, bottom=0.08, top=0.94, hspace=0.38, wspace=0.05)

    fig.savefig(OUT / f"{args.stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{args.stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": args.stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "examples_source_json": str(args.examples_json),
        "layout": "three session-type rows; each row highlights the three selected tuning-example cells in session 1 and session 2",
        "background": "CellReg-corrected footprint maximum projection",
        "context_contours": "all matched cells that are exploratory HD-like in either session, drawn faintly by HD-like status",
        "highlight": "black-backed thick yellow contours mark all three selected tuning examples from each row of the companion tuning panel",
        "selected_examples": records,
    }
    (OUT / f"{args.stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{args.stem}.md").write_text(
        "# Selected tuning examples on footprints\n\n"
        "Companion footprint overlay for the three-row tuning/scatter panel. Each row highlights all three selected tuning examples "
        "from that row on the CellReg-corrected session-1 and session-2 footprint projections. Faint contours show the surrounding "
        "exploratory HD-like matched-cell population for spatial context. Selected cells are marked by bold contours only, without overlaid label markers.\n",
        encoding="utf-8",
    )
    print(f"Saved {args.stem} to {OUT}")


if __name__ == "__main__":
    main()
