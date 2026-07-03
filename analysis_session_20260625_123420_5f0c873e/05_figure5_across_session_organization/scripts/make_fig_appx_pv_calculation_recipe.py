"""Build an appendix methods/QC figure explaining PV-correlation calculation."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
OUT = HERE.parent
PROJECT = OUT.parents[1]
FINAL_OUT = (
    PROJECT
    / "final_figures"
    / "Figure_01_HD_Signal_During_Goal_Directed_Navigation"
    / "support_tuning_scatter_pv"
)
SOURCE_FIG_JSON = FINAL_OUT / "fig_f5_4_three_row_tuning_scatter_pv_panel_top_min_mvl.json"

sys.path.insert(0, str(HERE))
import make_figure5_three_row_tuning_scatter_pv_panel as pvmod  # noqa: E402


CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
PAIR_CSV = OUT / "ps100_curated_pair_summary.csv"
CELL_CSV = OUT / "ps100_curated_per_cell.csv"

FS = 10
FS_SMALL = 8.2
FS_TINY = 7.2
LW = 1.15
LW_THICK = 1.8

C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_DARK = "#3f3f3f"
C_MID = "#7a7a7a"
C_LIGHT = "#eeeeee"
C_WARN = "#fff4d6"
C_WARN_EDGE = "#c58a00"

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": FS,
        "axes.labelsize": FS_SMALL,
        "xtick.labelsize": FS_TINY,
        "ytick.labelsize": FS_TINY,
        "axes.linewidth": 0.8,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "svg.fonttype": CFG["style"]["svg_fonttype"],
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    }
)


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.08,
        1.06,
        label,
        transform=ax.transAxes,
        fontsize=13,
        fontweight="bold",
        ha="left",
        va="bottom",
    )


def clean_axes(ax: plt.Axes) -> None:
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def add_box(ax: plt.Axes, xy: tuple[float, float], wh: tuple[float, float], text: str, fc: str = "white") -> None:
    rect = patches.FancyBboxPatch(
        xy,
        wh[0],
        wh[1],
        boxstyle="round,pad=0.018,rounding_size=0.018",
        facecolor=fc,
        edgecolor="#777777",
        linewidth=0.8,
    )
    ax.add_patch(rect)
    ax.text(
        xy[0] + wh[0] / 2,
        xy[1] + wh[1] / 2,
        text,
        ha="center",
        va="center",
        fontsize=FS_TINY,
        color="#222222",
        linespacing=1.12,
    )


def add_arrow(ax: plt.Axes, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops=dict(arrowstyle="-|>", color="#555555", lw=0.85, shrinkA=3, shrinkB=3),
    )


def draw_data_flow(ax: plt.Axes) -> None:
    clean_axes(ax)
    panel_label(ax, "A")
    ax.set_title("Data flow and cell inclusion", loc="left", fontsize=FS, pad=4, fontweight="bold")
    xs = [0.025, 0.185, 0.345, 0.505, 0.665, 0.825]
    labels = [
        "CellReg\nmatched rows",
        "original_roi_*\nlookup",
        "HD-like in\nboth sessions",
        "Smoothed\nHD tuning",
        "Peak-normalized\nper cell/session",
        "PV correlation\nmatrix",
    ]
    for x, label in zip(xs, labels):
        add_box(ax, (x, 0.48), (0.115, 0.26), label, fc="#fbfbfb")
    for x0, x1 in zip(xs[:-1], xs[1:]):
        add_arrow(ax, (x0 + 0.115, 0.61), (x1, 0.61))
    warn = patches.FancyBboxPatch(
        (0.17, 0.15),
        0.40,
        0.18,
        boxstyle="round,pad=0.02,rounding_size=0.018",
        facecolor=C_WARN,
        edgecolor=C_WARN_EDGE,
        linewidth=0.9,
    )
    ax.add_patch(warn)
    ax.text(
        0.37,
        0.24,
        "Mapping check: PV/tuning curves use original_roi_*,\nnot filtered_index_*.",
        ha="center",
        va="center",
        fontsize=FS_TINY,
        color="#3a2a00",
    )
    ax.text(
        0.62,
        0.24,
        "PVcorr(i,j) = corr(cells at angle i in session 1,\n"
        "                    cells at angle j in session 2)",
        ha="left",
        va="center",
        fontsize=FS_TINY,
        color="#222222",
        family="monospace",
    )


def get_sorted_tuning_matrices(
    pair_label: str,
    cells: pd.DataFrame,
    session_cache: dict[str, dict],
) -> dict:
    sub = cells[(cells["pair_label"] == pair_label) & (cells["exploratory_hd_both"] == True)].copy()
    sub = sub.sort_values("pd_deg_1").reset_index(drop=True)
    curves1 = []
    curves2 = []
    centers_deg = None
    for _, cell in sub.iterrows():
        m1 = pvmod.metrics_for(cell["scan_1"], int(cell["original_roi_1"]), session_cache)
        m2 = pvmod.metrics_for(cell["scan_2"], int(cell["original_roi_2"]), session_cache)
        curves1.append(pvmod.normalize_curve(np.asarray(m1["rate_smooth"], float)))
        curves2.append(pvmod.normalize_curve(np.asarray(m2["rate_smooth"], float)))
        if centers_deg is None:
            centers_deg = np.degrees(np.asarray(m1["centers"], float)) % 360.0
    arr1 = np.vstack(curves1)
    arr2 = np.vstack(curves2)
    matrix = pvmod.pv_matrix(arr1, arr2)
    return {
        "cells": sub,
        "arr1": arr1,
        "arr2": arr2,
        "matrix": matrix,
        "centers_deg": centers_deg,
    }


def draw_tuning_matrix(ax1: plt.Axes, ax2: plt.Axes, data: dict) -> None:
    panel_label(ax1, "B")
    ax1.set_title("Tuning matrix construction", loc="left", fontsize=FS, pad=4, fontweight="bold")
    for ax, arr, title, color in [
        (ax1, data["arr1"], "Session 1", C_BLUE),
        (ax2, data["arr2"], "Session 2", C_ORANGE),
    ]:
        im = ax.imshow(arr, aspect="auto", origin="lower", cmap="viridis", vmin=0, vmax=1, interpolation="nearest")
        ax.set_xlim(-0.5, arr.shape[1] - 0.5)
        ax.set_xticks([0, 15, 30, 45, 59])
        ax.set_xticklabels(["0", "90", "180", "270", "354"])
        ax.set_yticks([0, arr.shape[0] - 1])
        ax.set_xlabel("Angle bin (deg)")
        ax.text(
            0.98,
            1.01,
            title,
            transform=ax.transAxes,
            ha="right",
            va="bottom",
            fontsize=FS_SMALL,
            color=color,
        )
        ax.spines[["top", "right"]].set_visible(False)
    ax1.set_ylabel("Matched HD-like cells\nsorted by session-1 PD")
    ax2.set_yticklabels([])
    cbar = ax2.figure.colorbar(im, ax=[ax1, ax2], fraction=0.035, pad=0.02)
    cbar.set_label("Peak-normalized tuning", fontsize=FS_TINY)
    cbar.set_ticks([0, 1])
    cbar.ax.tick_params(labelsize=FS_TINY)


def shifted_line(ax: plt.Axes, shift: float, **kwargs) -> None:
    xs = np.linspace(0, 360, 721)
    ys = (xs + shift) % 360
    jumps = np.where(np.abs(np.diff(ys)) > 180)[0] + 1
    for seg in np.split(np.column_stack([xs, ys]), jumps):
        ax.plot(seg[:, 0], seg[:, 1], **kwargs)


def draw_pv_calculation(ax_schema: plt.Axes, ax_pv: plt.Axes, data: dict, row: dict) -> None:
    clean_axes(ax_schema)
    panel_label(ax_schema, "C")
    ax_schema.set_title("PV matrix calculation", loc="left", fontsize=FS, pad=4, fontweight="bold")
    add_box(ax_schema, (0.05, 0.58), (0.32, 0.20), "Column i\nsession 1\nn-cell vector", fc="#f3f8fc")
    add_box(ax_schema, (0.05, 0.24), (0.32, 0.20), "Column j\nsession 2\nn-cell vector", fc="#fff5ed")
    add_box(ax_schema, (0.58, 0.41), (0.32, 0.20), "Pearson r\none matrix pixel", fc="#f7f7f7")
    add_arrow(ax_schema, (0.37, 0.68), (0.58, 0.52))
    add_arrow(ax_schema, (0.37, 0.34), (0.58, 0.48))
    ax_schema.text(
        0.05,
        0.06,
        "A PV vector is the activity/tuning value\nacross matched HD-like cells at one angle bin.",
        ha="left",
        va="bottom",
        fontsize=FS_TINY,
        color="#222222",
    )

    im = ax_pv.imshow(
        data["matrix"],
        origin="lower",
        extent=[0, 360, 0, 360],
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        interpolation="nearest",
        aspect="equal",
    )
    ax_pv.plot([0, 360], [0, 360], color="#bdbdbd", lw=0.8, ls=":")
    pv = row["population_vector_correlation"]
    shifted_line(ax_pv, pv["pv_shift_deg"], color=C_DARK, lw=LW_THICK, ls="--", alpha=0.9)
    ax_pv.set_xlim(0, 360)
    ax_pv.set_ylim(0, 360)
    ax_pv.set_xticks([0, 90, 180, 270, 360])
    ax_pv.set_yticks([0, 90, 180, 270, 360])
    ax_pv.set_xlabel("Session 1 angle bin")
    ax_pv.set_ylabel("Session 2 angle bin")
    ax_pv.spines[["top", "right"]].set_visible(False)
    ax_pv.set_title(
        "Full PV correlation matrix\n"
        f"PV shift {pv['pv_shift_deg']:+.1f} deg | peak r {pv['peak_correlation']:.3f} | n {pv['n_cells']}",
        fontsize=FS_SMALL,
        pad=2,
    )
    ax_pv.text(
        0.02,
        0.98,
        f"mean along shift line = {pv['shift_line_mean_correlation']:.3f}",
        transform=ax_pv.transAxes,
        ha="left",
        va="top",
        fontsize=FS_TINY,
        bbox=dict(facecolor="white", edgecolor="none", alpha=0.82, pad=2.0),
    )
    cbar = ax_pv.figure.colorbar(im, ax=ax_pv, fraction=0.046, pad=0.03)
    cbar.set_label("PV correlation", fontsize=FS_TINY)
    cbar.set_ticks([-1, 0, 1])
    cbar.ax.tick_params(labelsize=FS_TINY)


def shuffle_distribution(arr1: np.ndarray, arr2: np.ndarray, shift_deg: float, seed: int, n_shuffle: int = 1000) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n_cells, n_bins = arr2.shape
    out = np.full(n_shuffle, np.nan)
    for i in range(n_shuffle):
        offsets = rng.integers(0, n_bins, size=n_cells)
        shifted = np.vstack([np.roll(arr2[cell_i], int(offsets[cell_i])) for cell_i in range(n_cells)])
        out[i] = pvmod.shift_line_statistic_from_curves(arr1, shifted, shift_deg)
    return out


def draw_shuffle(ax: plt.Axes, shuffled: np.ndarray, row: dict) -> None:
    panel_label(ax, "D")
    ax.set_title("Circular-shift null control", loc="left", fontsize=FS, pad=4, fontweight="bold")
    pv = row["population_vector_correlation"]
    ax.hist(shuffled[np.isfinite(shuffled)], bins=30, color="#b8c7d9", edgecolor="white", linewidth=0.5)
    ax.axvline(pv["shift_line_mean_correlation"], color=C_ORANGE, lw=LW_THICK)
    ax.set_xlabel("Mean PV correlation along fitted shift line")
    ax.set_ylabel("Shuffle count")
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(
        0.98,
        0.95,
        "Shuffle: independently circularly shift\neach session-2 cell tuning curve\n"
        f"observed = {pv['shift_line_mean_correlation']:.3f}\n"
        f"p = {pv['circular_shift_shuffle']['p_value']:.6f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=FS_TINY,
        bbox=dict(facecolor="white", edgecolor="#dddddd", linewidth=0.6, pad=3.0),
    )


def draw_summary_table(ax: plt.Axes, rows: list[dict]) -> None:
    clean_axes(ax)
    panel_label(ax, "E")
    ax.set_title("Three-pair summary", loc="left", fontsize=FS, pad=4, fontweight="bold")
    headers = [
        "Context",
        "n",
        "mean dPD",
        "PD R",
        "PV shift",
        "PV R",
        "peak r",
        "shift-line r",
        "shuffle p",
    ]
    table_rows = []
    for row in rows:
        pv = row["population_vector_correlation"]
        context = (
            row["row_label"]
            .replace("Subject ", "S")
            .replace("same goal", "same")
            .replace("different goals", "diff")
            .replace("1 day apart", "1 d")
            .replace("2 days apart", "2 d")
            .replace(" | ", " | ")
        )
        table_rows.append(
            [
                context,
                f"{row['n_hd_like_both']}",
                f"{row['mean_delta_pd_deg']:+.1f}",
                f"{row['resultant_R']:.3f}",
                f"{pv['pv_shift_deg']:+.1f}",
                f"{pv['pv_resultant_R']:.3f}",
                f"{pv['peak_correlation']:.3f}",
                f"{pv['shift_line_mean_correlation']:.3f}",
                f"{pv['circular_shift_shuffle']['p_value']:.6f}",
            ]
        )
    col_widths = [0.28, 0.055, 0.09, 0.075, 0.09, 0.075, 0.075, 0.10, 0.10]
    table = ax.table(
        cellText=table_rows,
        colLabels=headers,
        colWidths=col_widths,
        cellLoc="center",
        loc="center",
        bbox=[0.01, 0.12, 0.98, 0.72],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(FS_TINY)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d0d0d0")
        cell.set_linewidth(0.5)
        if r == 0:
            cell.set_facecolor("#f0f0f0")
            cell.set_text_props(weight="bold")
        elif r == 1:
            cell.set_facecolor("#fbfbfb")
        else:
            cell.set_facecolor("white")
    ax.text(
        0.01,
        0.02,
        "PV shift summarizes population-level column-to-column similarity; PD shift summarizes per-cell preferred-direction changes.",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=FS_TINY,
        color=C_MID,
    )


def main() -> None:
    FINAL_OUT.mkdir(parents=True, exist_ok=True)
    source = json.loads(SOURCE_FIG_JSON.read_text(encoding="utf-8"))
    cells = pd.read_csv(CELL_CSV)
    _pairs = pd.read_csv(PAIR_CSV)
    session_cache: dict[str, dict] = {}

    representative = source["rows"][0]
    matrix_data = get_sorted_tuning_matrices(representative["pair_label"], cells, session_cache)
    shuffled = shuffle_distribution(
        matrix_data["arr1"],
        matrix_data["arr2"],
        representative["population_vector_correlation"]["pv_shift_deg"],
        pvmod.stable_seed(representative["pair_label"]),
        n_shuffle=representative["population_vector_correlation"]["circular_shift_shuffle"]["n_shuffle"],
    )

    fig = plt.figure(figsize=(12.4, 10.9))
    gs = gridspec.GridSpec(
        5,
        6,
        figure=fig,
        height_ratios=[0.82, 1.05, 1.0, 0.78, 0.24],
        width_ratios=[1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
        hspace=0.66,
        wspace=0.58,
    )
    ax_a = fig.add_subplot(gs[0, :])
    draw_data_flow(ax_a)

    ax_b1 = fig.add_subplot(gs[1, 0:2])
    ax_b2 = fig.add_subplot(gs[1, 2:4])
    draw_tuning_matrix(ax_b1, ax_b2, matrix_data)

    ax_d = fig.add_subplot(gs[1, 4:6])
    draw_shuffle(ax_d, shuffled, representative)

    ax_c_schema = fig.add_subplot(gs[2, 0:2])
    ax_c_pv = fig.add_subplot(gs[2, 2:4])
    draw_pv_calculation(ax_c_schema, ax_c_pv, matrix_data, representative)

    ax_note = fig.add_subplot(gs[2, 4:6])
    clean_axes(ax_note)
    ax_note.text(
        0.02,
        0.78,
        "Why PV is related to, but not a duplicate of, PD stability",
        ha="left",
        va="top",
        fontsize=FS,
        fontweight="bold",
    )
    ax_note.text(
        0.02,
        0.62,
        "PD stability asks whether each matched cell's preferred direction\n"
        "moves coherently between sessions.\n\n"
        "PV correlation asks whether the population pattern across cells\n"
        "at one angle in session 1 matches the population pattern at an\n"
        "angle in session 2.\n\n"
        "Thus the fitted PV shift should track coherent PD rotation, while\n"
        "also depending on the full normalized tuning profiles of all cells.",
        ha="left",
        va="top",
        fontsize=FS_SMALL,
        color="#222222",
        linespacing=1.25,
    )

    ax_e = fig.add_subplot(gs[3, :])
    draw_summary_table(ax_e, source["rows"])

    caption = (
        "A, Matched CellReg rows are mapped back to original ROI IDs before HD-like inclusion and peak-normalized tuning. "
        "B, Session tuning matrices are sorted by session-1 PD. C, Each PV matrix pixel is the Pearson correlation between two angle-bin population vectors. "
        "\nD, Circularly shifting session-2 tuning curves provides the null distribution. E, Pair summaries show that PV shift tracks population-level organization across the three displayed session contexts."
    )
    ax_caption = fig.add_subplot(gs[4, :])
    clean_axes(ax_caption)
    ax_caption.text(0.01, 0.72, caption, ha="left", va="center", fontsize=FS_TINY, wrap=True)

    fig.suptitle(
        "Appendix: population-vector calculation recipe",
        x=0.02,
        y=0.992,
        ha="left",
        fontsize=13,
        fontweight="bold",
    )
    fig.subplots_adjust(left=0.045, right=0.975, top=0.94, bottom=0.055)

    stem = "fig_appx_pv_calculation_recipe"
    svg_path = FINAL_OUT / f"{stem}.svg"
    png_path = FINAL_OUT / f"{stem}.png"
    fig.savefig(svg_path, bbox_inches="tight")
    fig.savefig(png_path, dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_script_path": str(Path(__file__).resolve()),
        "source_figure_json_path": str(SOURCE_FIG_JSON.resolve()),
        "source_examples_json": source.get("source_examples_json"),
        "representative_pair_used_for_panels_b_to_d": representative["pair_label"],
        "cell_inclusion_rule": "High-confidence matched cells that are HD-like in both sessions for each session pair.",
        "roi_mapping_rule": "CellReg 1-based curated/iscell-filtered position maps through cell_idx.npy to original_roi_*; tuning/PV curves are computed from original_roi_*, not filtered_index_*.",
        "tuning_normalization_rule": "Each cell's smoothed angular tuning curve is peak-normalized within each session before building the PV matrix.",
        "pv_matrix_definition": "PVcorr(i,j) is the Pearson correlation between the session-1 population vector at angular bin i and the session-2 population vector at angular bin j.",
        "shuffle_method": source["population_vector_shuffle_test"]["method"],
        "representative_shuffle_distribution": {
            "n_shuffle": int(np.isfinite(shuffled).sum()),
            "mean": float(np.nanmean(shuffled)),
            "sd": float(np.nanstd(shuffled, ddof=1)),
            "min": float(np.nanmin(shuffled)),
            "max": float(np.nanmax(shuffled)),
        },
        "summary_values_shown_in_panel_e": source["rows"],
        "bottom_caption_text_embedded_in_figure": caption,
        "outputs": {
            "svg": str(svg_path.resolve()),
            "png": str(png_path.resolve()),
            "md": str((FINAL_OUT / f"{stem}.md").resolve()),
            "json": str((FINAL_OUT / f"{stem}.json").resolve()),
        },
    }
    (FINAL_OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (FINAL_OUT / f"{stem}.md").write_text(
        "# Appendix PV calculation recipe\n\n"
        "This appendix figure documents the population-vector (PV) correlation calculation used in the "
        "three-row tuning/scatter/PV panel. Panels A-C define the matched-cell inclusion rule, the "
        "original ROI mapping, the peak-normalized tuning matrices, and the Pearson-correlation value "
        "assigned to each PV matrix pixel. Panel D shows the circular-shift null test for the representative "
        "pair, and Panel E lists the three session-pair contexts shown in the main PV panel.\n\n"
        "Files/scripts used: "
        f"`{Path(__file__).resolve()}`, "
        f"`{SOURCE_FIG_JSON.resolve()}`, "
        f"`{source.get('source_examples_json')}`, "
        f"`{PAIR_CSV.resolve()}`, and `{CELL_CSV.resolve()}`.\n",
        encoding="utf-8",
    )
    print(f"Saved {svg_path}")
    print(f"Saved {png_path}")


if __name__ == "__main__":
    main()
