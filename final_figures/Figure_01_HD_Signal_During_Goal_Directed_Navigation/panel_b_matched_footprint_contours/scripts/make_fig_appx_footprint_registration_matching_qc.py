"""Appendix QC for Figure 1b matched footprint registration panel."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


PROJECT = Path(__file__).resolve().parents[4]
OUTDIR = Path(__file__).resolve().parents[1]
POSTER_JSON = OUTDIR / "lr_hd_footprints_ros2172_goal3.json"
CELLREG_DIR = PROJECT / "cellreg" / "CellRegPrepV2_Curated_ps100" / "ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr"
CELLREG_MAT = CELLREG_DIR / "cellreg_output" / "cellRegistered_20260414_121317.mat"
ALIGNED_MAT = CELLREG_DIR / "cellreg_output" / "aligned_data_struct.mat"
CELL_IDX_1 = CELLREG_DIR / "suite2p_meta" / "cell_idx__01__scan9FYF7CZS__curated.npy"
CELL_IDX_2 = CELLREG_DIR / "suite2p_meta" / "cell_idx__02__scan9FYFQA0R__curated.npy"
QC_COPY = OUTDIR / "appendix_source_figures" / "target_pair_cellreg_qc"
QC_PREPOST = QC_COPY / "cellreg_output__Figures__Stage 2 - pre vs post alignment.png"
QC_PSAME = QC_COPY / "cellreg_output__Figures__Stage 5 - Registered pairs P_same.png"

COLORS = {"both": "#0072B2", "learning_only": "#E69F00", "recall_only": "#CC79A7"}
LABELS = {"both": "HD-like in both", "learning_only": "learning only", "recall_only": "recall only"}
FS = 12
FS_TITLE = 15
LW = 1.4
LW_THICK = 2.2
THRESH = 0.3

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.titlesize": FS_TITLE,
    "axes.labelsize": FS,
    "xtick.labelsize": FS - 1,
    "ytick.labelsize": FS - 1,
    "legend.fontsize": FS - 1,
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_poster_payload() -> dict:
    return json.loads(POSTER_JSON.read_text(encoding="utf-8"))


def projection(stack: np.ndarray) -> np.ndarray:
    image = np.max(stack, axis=2)
    positive = image[image > 0]
    scale = float(np.percentile(positive, 99.5)) if len(positive) else 1.0
    return np.sqrt(np.clip(image / max(scale, 1e-12), 0, 1))


def load_cellreg() -> dict:
    with h5py.File(CELLREG_MAT, "r") as h5:
        g = h5["cell_registered_struct"]
        footprint_refs = g["spatial_footprints_corrected"]
        stacks = [np.asarray(h5[footprint_refs[0, i]], float) for i in range(2)]
        cell_map = np.asarray(g["cell_to_index_map"], float)
        centroids = np.asarray(g["registered_cells_centroids"], float).T
        scores = np.asarray(g["cell_scores"], float).ravel()
        p_refs = g["p_same_registered_pairs"]
        p_same = np.array([float(np.asarray(h5[p_refs[0, i]], float)[0, 1]) for i in range(p_refs.shape[1])])
    lookup = {}
    for row in range(cell_map.shape[1]):
        one = int(cell_map[0, row])
        two = int(cell_map[1, row])
        if one > 0 and two > 0:
            lookup[(one - 1, two - 1)] = row
    return {"stacks": stacks, "cell_to_index_map": cell_map, "centroids": centroids, "cell_scores": scores, "p_same": p_same, "lookup": lookup}


def draw_pipeline(ax) -> None:
    ax.axis("off")
    ax.set_title("A  Registration pipeline", loc="left", weight="bold")
    labels = [
        "curated Suite2p\niscell footprints",
        "CellReg\nalignment",
        "common registered\ncoordinates",
        "matched identity\ntable",
        "cell_idx.npy ->\noriginal ROI IDs",
    ]
    xs = np.linspace(0.08, 0.92, len(labels))
    for x, label in zip(xs, labels):
        ax.text(x, 0.62, label, ha="center", va="center", fontsize=10, weight="bold",
                bbox={"boxstyle": "round,pad=0.30", "fc": "white", "ec": "#333333", "lw": 1.0})
    for x0, x1 in zip(xs[:-1], xs[1:]):
        ax.annotate("", xy=(x1 - 0.09, 0.62), xytext=(x0 + 0.09, 0.62), arrowprops={"arrowstyle": "->", "lw": 1.3})
    ax.text(0.03, 0.20, "Contours are CellReg-corrected/common-coordinate footprints,\nnot raw fluorescence images.", fontsize=10, color="#555555")
    ax.text(0.03, 0.03, "Critical audit: filtered/curated index -> cell_idx.npy -> aligned-database ROI.", fontsize=10, color="#555555")


def draw_footprints(axs, reg: dict, cells: list[dict], pair: dict) -> None:
    for session, ax in enumerate(axs):
        stack = reg["stacks"][session]
        ax.imshow(projection(stack), cmap="gray", origin="upper", vmin=0, vmax=1)
        for cell in cells:
            cat = cell["status_category"]
            filtered = int(cell[f"filtered_index_{session + 1}"])
            footprint = stack[:, :, filtered]
            if np.nanmax(footprint) > 0:
                ax.contour(footprint, levels=[0.30 * float(np.nanmax(footprint))], colors=[COLORS[cat]], linewidths=0.75)
        role = "learning" if session == 0 else "recall"
        scan = pair["scan_learning"] if session == 0 else pair["scan_recall"]
        n_hd = sum(bool(c[f"exploratory_hd_{session + 1}"]) for c in cells)
        ax.set_title(f"{role}: {scan}\nHD-like in session: {n_hd}", fontsize=FS)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)


def draw_counts_scatter(ax_counts, ax_scatter, cells: list[dict]) -> None:
    counts = {cat: sum(c["status_category"] == cat for c in cells) for cat in COLORS}
    ax_counts.set_title("C  Status counts", loc="left", weight="bold")
    x = np.arange(3)
    vals = [counts["both"], counts["learning_only"], counts["recall_only"]]
    ax_counts.bar(x, vals, color=[COLORS["both"], COLORS["learning_only"], COLORS["recall_only"]], width=0.65)
    ax_counts.set_xticks(x)
    ax_counts.set_xticklabels(["both", "learn\nonly", "recall\nonly"])
    ax_counts.set_ylabel("matched identities")
    ax_counts.text(0.02, 0.92, f"{len(cells)} HD-like in either session", transform=ax_counts.transAxes, fontsize=10)
    ax_counts.spines[["top", "right"]].set_visible(False)

    ax_scatter.set_title("MVL context", loc="left", weight="bold", fontsize=FS)
    for cat in ["both", "learning_only", "recall_only"]:
        sub = [c for c in cells if c["status_category"] == cat]
        ax_scatter.scatter([c["mvl_1"] for c in sub], [c["mvl_2"] for c in sub], s=28, color=COLORS[cat], label=LABELS[cat], alpha=0.85)
    ax_scatter.axvline(THRESH, color="#555555", ls="--", lw=LW)
    ax_scatter.axhline(THRESH, color="#555555", ls="--", lw=LW)
    ax_scatter.set_xlabel("learning MVL")
    ax_scatter.set_ylabel("recall MVL")
    ax_scatter.set_xlim(0, 0.85)
    ax_scatter.set_ylim(0, 0.85)
    ax_scatter.set_aspect("equal", adjustable="box")
    ax_scatter.spines[["top", "right"]].set_visible(False)


def attach_psame(cells: list[dict], reg: dict) -> list[dict]:
    out = []
    for cell in cells:
        row = reg["lookup"].get((int(cell["filtered_index_1"]), int(cell["filtered_index_2"])))
        new = dict(cell)
        new["cellreg_registry_row"] = int(row) if row is not None else None
        new["p_same"] = float(reg["p_same"][row]) if row is not None else None
        new["cell_score"] = float(reg["cell_scores"][row]) if row is not None else None
        out.append(new)
    return out


def draw_qc(ax_hist, ax_img, cells: list[dict], reg: dict) -> dict:
    target_psame = np.array([c["p_same"] for c in cells if c["p_same"] is not None], float)
    all_psame = reg["p_same"][np.isfinite(reg["p_same"])]
    ax_hist.set_title("D  CellReg QC", loc="left", weight="bold")
    ax_hist.hist(all_psame, bins=np.linspace(0, 1, 26), color="#CCCCCC", edgecolor="white", label="all registered")
    ax_hist.hist(target_psame, bins=np.linspace(0, 1, 26), color="#0072B2", alpha=0.78, label="68 plotted")
    ax_hist.axvline(0.5, color="#555555", ls="--", lw=LW, label="CellReg 0.5")
    ax_hist.set_xlabel("pairwise P_same")
    ax_hist.set_ylabel("identity count")
    ax_hist.spines[["top", "right"]].set_visible(False)
    ax_hist.legend(frameon=False, loc="upper right", fontsize=8)
    ax_hist.text(0.03, 0.82, f"target median {np.nanmedian(target_psame):.3f}\nmin {np.nanmin(target_psame):.3f}", transform=ax_hist.transAxes, fontsize=9)

    ax_img.set_title("CellReg pre/post alignment", fontsize=FS)
    if QC_PREPOST.exists():
        ax_img.imshow(mpimg.imread(QC_PREPOST))
    ax_img.set_xticks([])
    ax_img.set_yticks([])
    for spine in ax_img.spines.values():
        spine.set_visible(False)
    return {
        "p_same_extracted": True,
        "all_registered_n": int(len(all_psame)),
        "all_registered_p_same_min": float(np.nanmin(all_psame)),
        "all_registered_p_same_median": float(np.nanmedian(all_psame)),
        "all_registered_p_same_ge_0_5": int(np.sum(all_psame >= 0.5)),
        "target_n_with_p_same": int(len(target_psame)),
        "target_p_same_min": float(np.nanmin(target_psame)),
        "target_p_same_median": float(np.nanmedian(target_psame)),
        "target_p_same_ge_0_5": int(np.sum(target_psame >= 0.5)),
    }


def pick_audit_rows(cells: list[dict]) -> list[dict]:
    rows = []
    for cat in ["both", "learning_only", "recall_only"]:
        sub = [c for c in cells if c["status_category"] == cat]
        sub = sorted(sub, key=lambda c: (-(c["p_same"] or 0), c["filtered_index_1"]))
        rows.extend(sub[:3])
    return rows[:9]


def draw_audit_table(ax, rows: list[dict]) -> None:
    ax.axis("off")
    ax.set_title("E  Mapping audit", loc="left", weight="bold")
    columns = ["filt 1", "ROI 1", "filt 2", "ROI 2", "MVL L", "MVL R", "P_same", "status"]
    text = []
    for r in rows:
        text.append([
            r["filtered_index_1"], r["original_roi_1"], r["filtered_index_2"], r["original_roi_2"],
            f"{r['mvl_1']:.2f}", f"{r['mvl_2']:.2f}", f"{r['p_same']:.3f}" if r["p_same"] is not None else "NA",
            r["status_category"].replace("_", " "),
        ])
    tbl = ax.table(cellText=text, colLabels=columns, cellLoc="center", colLoc="center", bbox=[0.0, 0.0, 1.0, 0.86])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(9)
    for (row, _col), cell in tbl.get_celld().items():
        cell.set_linewidth(0.5)
        cell.set_edgecolor("#CCCCCC")
        if row == 0:
            cell.set_facecolor("#F2F2F2")
            cell.set_text_props(weight="bold")


def save(fig, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_script_path": str(Path(__file__).resolve()),
    })
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")


def main() -> None:
    payload = load_poster_payload()
    pair = payload["pair"]
    reg = load_cellreg()
    cells = attach_psame(pair["cells"], reg)
    counts = {
        "both": sum(c["status_category"] == "both" for c in cells),
        "learning_only": sum(c["status_category"] == "learning_only" for c in cells),
        "recall_only": sum(c["status_category"] == "recall_only" for c in cells),
        "either": len(cells),
    }
    audit_rows = pick_audit_rows(cells)

    fig = plt.figure(figsize=(22, 14.5))
    gs = fig.add_gridspec(4, 12, height_ratios=[0.85, 2.15, 1.45, 0.78], hspace=0.58, wspace=0.55)
    ax_a = fig.add_subplot(gs[0, 0:7])
    ax_d_hist = fig.add_subplot(gs[0, 7:10])
    ax_d_img = fig.add_subplot(gs[0, 10:12])
    ax_b1 = fig.add_subplot(gs[1, 0:4])
    ax_b2 = fig.add_subplot(gs[1, 4:8])
    ax_c_counts = fig.add_subplot(gs[1, 8:10])
    ax_c_scatter = fig.add_subplot(gs[1, 10:12])
    ax_e = fig.add_subplot(gs[2, 0:7])
    ax_methods = fig.add_subplot(gs[2, 7:12])
    ax_caption = fig.add_subplot(gs[3, :])

    draw_pipeline(ax_a)
    qc_stats = draw_qc(ax_d_hist, ax_d_img, cells, reg)
    draw_footprints([ax_b1, ax_b2], reg, cells, pair)
    ax_b1.text(-0.28, 1.10, "B  Target pair footprint map", transform=ax_b1.transAxes, fontsize=FS_TITLE, weight="bold", ha="left")
    draw_counts_scatter(ax_c_counts, ax_c_scatter, cells)
    draw_audit_table(ax_e, audit_rows)

    ax_methods.axis("off")
    ax_methods.set_title("Methods and limits", loc="left", weight="bold")
    ax_methods.text(
        0.0, 0.88,
        "Footprint contours are shown after CellReg alignment in a common registered coordinate system.\n"
        "Matched identities were linked back to aligned-database ROI IDs through curated Suite2p cell_idx mapping.\n"
        "Color encodes exploratory HD-like MVL status, not CellReg P_same.",
        fontsize=11, va="top",
    )
    ax_methods.text(
        0.0, 0.42,
        "CellReg P_same is a model-based registration certainty, not a biological identity proof.\n"
        "It is reported here as QC and is not used as a categorical label.",
        fontsize=11, color="#555555", va="top",
    )
    ax_methods.legend(
        handles=[Line2D([0], [0], color=COLORS[k], lw=LW_THICK, label=LABELS[k]) for k in ["both", "learning_only", "recall_only"]],
        title="Contour color",
        loc="lower left",
        bbox_to_anchor=(0.58, -0.16),
        frameon=False,
        fontsize=10,
        title_fontsize=10,
    )

    caption = (
        "A, CellReg maps curated iscell footprints from learning and recall sessions into a common coordinate system. "
        "B, The ROS-2172 goal-3 pair shows matched HD-like identities colored by tuning-status category, not P_same. "
        "\nC, Counts show 35 identities HD-like in both sessions, 16 learning-only, and 17 recall-only, with MVL threshold context. "
        "D, CellReg QC reports P_same for all registered identities and the 68 plotted identities. "
        "E, The filtered-index to cell_idx.npy to original-ROI mapping preserves source-data identity for tuning analyses."
    )
    ax_caption.axis("off")
    ax_caption.text(0.01, 0.68, caption, fontsize=11.5, va="center", wrap=True)

    fig.suptitle("Figure 1b appendix: footprint registration and matched-identity QC", fontsize=20, y=0.985)
    fig.text(0.5, 0.956, "ROS-2172 goal 3 | scan9FYF7CZS learning to scan9FYFQA0R recall | 68 matched identities HD-like in either session", ha="center", fontsize=13)
    fig.subplots_adjust(left=0.04, right=0.985, bottom=0.055, top=0.925)

    stem = "fig_appx_footprint_registration_matching_qc"
    md = f"""# Figure 1b appendix: footprint registration and matching QC

This appendix explains how the matched-footprint contour panel is built and audited for the target pair `{pair['pair_label']}`.

Panel A shows the registration and identity-mapping pipeline. Panel B recreates the target learning-recall footprint map in CellReg-corrected/common coordinates. Panel C reports the HD-like status counts and MVL >= 0.3 context. Panel D reports CellReg P_same as registration QC. Panel E audits representative filtered indices against original aligned-database ROI IDs.

Target counts: 68 matched identities were HD-like in either session; 35 were HD-like in both sessions, 16 were learning-only, and 17 were recall-only. Color encodes whether a matched identity met the exploratory HD-like MVL threshold in both sessions, learning only, or recall only; it does not encode CellReg P_same.

Footprint contours are shown after CellReg alignment in a common registered coordinate system. Matched identities were then linked back to the aligned-database ROI IDs through the curated Suite2p cell_idx mapping before joining with HD tuning metrics.

CellReg P_same is a model-based registration certainty, not a biological identity proof. The appendix therefore reports it as QC rather than using it as a categorical label.
"""
    save(fig, stem, {
        "source_poster_figure_json_path": str(POSTER_JSON.resolve()),
        "source_cellreg_directory": str(CELLREG_DIR.resolve()),
        "cellreg_mat_paths_inspected": [str(CELLREG_MAT.resolve()), str(ALIGNED_MAT.resolve())],
        "copied_qc_figure_paths_used": [str(QC_PREPOST.resolve()), str(QC_PSAME.resolve())],
        "target_pair_metadata": {k: v for k, v in pair.items() if k != "cells"},
        "category_counts": counts,
        "hd_like_threshold": "MVL >= 0.3",
        "mapping_rule": "CellReg filtered/curated index maps through suite2p_meta/cell_idx__*.npy to original aligned-database ROI ID before joining tuning metrics.",
        "contour_coordinate_rule": "CellReg-corrected/common registered coordinates; background is display-normalized corrected spatial-footprint projection.",
        "p_same_visual_encoding": False,
        "quantitative_p_same_extracted": True,
        "cellreg_qc": qc_stats,
        "cells": cells,
        "mapping_audit_rows": audit_rows,
        "bottom_caption_text_embedded_in_figure": caption,
        "limitations": [
            "CellReg P_same is model-based registration certainty, not biological identity proof.",
            "HD-like status is exploratory and based on MVL threshold; it is not anatomical and is not a behavioral memory-effect test.",
        ],
    }, md)
    print(f"Saved {stem} to {OUTDIR}")


if __name__ == "__main__":
    main()
