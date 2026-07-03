"""Show the four-session location of the row-8 HD drift example."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
OUT = GROUP / "four_session_examples"
OUT.mkdir(parents=True, exist_ok=True)

CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
CELLREG_DIR = (
    PROJECT
    / "cellreg"
    / "CellRegPrepV2_Curated_ps100"
    / "ROS-2172__scan9FYDY13E+scan9FYEJDJ6+scan9FYF7CZS+scan9FYFQA0R__multi"
)
CELLREG_FILE = sorted(CELLREG_DIR.rglob("cellRegistered_*.mat"))[-1]
SCANS = ["scan9FYDY13E", "scan9FYEJDJ6", "scan9FYF7CZS", "scan9FYFQA0R"]
SESSION_LABELS = ["day 1 | learning", "day 2 | recall", "day 3 | learning", "day 4 | recall"]
REGISTRY_ROW = 8
COLORS = ["#0072B2", "#56B4E9", "#D55E00", "#E69F00"]
HIGHLIGHT = "#F0E442"
EDGE = "#111111"
CONTEXT = "#F0E442"

FS = 14
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS,
    "legend.fontsize": 12,
    "axes.linewidth": CFG["style"]["linewidth_axis"],
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_registry() -> dict:
    with h5py.File(CELLREG_FILE, "r") as h5:
        g = h5["cell_registered_struct"]
        index_map = np.asarray(g["cell_to_index_map"], int).T
        centroids = np.asarray(g["registered_cells_centroids"], float).T
        refs = g["spatial_footprints_corrected"]
        footprints = [np.asarray(h5[refs[0, i]], float) for i in range(len(SCANS))]
        p_refs = g["p_same_registered_pairs"]
        p_same_all = [np.asarray(h5[p_refs[0, i]], float) for i in range(len(index_map))]
    return {
        "index_map": index_map,
        "centroids": centroids,
        "footprints": footprints,
        "p_same_all": p_same_all,
        "p_same": p_same_all[REGISTRY_ROW],
    }


def load_cell_idx_maps() -> list[np.ndarray]:
    maps = []
    for session_i, scan in enumerate(SCANS, start=1):
        hits = sorted((CELLREG_DIR / "suite2p_meta").glob(f"cell_idx__{session_i:02d}__{scan}__curated.npy"))
        if len(hits) != 1:
            raise RuntimeError(f"Expected one cell_idx for {scan}; found {len(hits)}")
        maps.append(np.load(hits[0]).astype(int))
    return maps


def projection(stack: np.ndarray) -> np.ndarray:
    image = np.max(stack, axis=2)
    positive = image[image > 0]
    scale = float(np.percentile(positive, 99.5)) if len(positive) else 1.0
    return np.sqrt(np.clip(image / max(scale, 1e-12), 0, 1))


def contour_cell(ax: plt.Axes, cell: np.ndarray, color: str, linewidth: float, alpha: float, zorder: int) -> None:
    peak = float(np.nanmax(cell))
    if not np.isfinite(peak) or peak <= 0:
        return
    ax.contour(cell, levels=[0.30 * peak], colors=[color], linewidths=linewidth, alpha=alpha, zorder=zorder)


def min_pairwise_p_same(p_matrix: np.ndarray) -> float:
    values = p_matrix[np.triu_indices(len(SCANS), 1)]
    values = values[np.isfinite(values)]
    return float(np.min(values)) if len(values) else np.nan


def make_matching_quality_figure(reg: dict, present_all: np.ndarray) -> dict:
    index_map = reg["index_map"]
    present = index_map > 0
    curated_counts = present.sum(axis=0)
    pair_counts = present.T.astype(int) @ present.astype(int)
    pair_retention = pair_counts / np.minimum.outer(curated_counts, curated_counts)
    min_p = np.array([min_pairwise_p_same(reg["p_same_all"][row]) for row in present_all], float)
    row8_min_p = min_pairwise_p_same(reg["p_same"])
    row8_pairs = reg["p_same"][np.triu_indices(len(SCANS), 1)]

    fig, axes = plt.subplots(1, 4, figsize=(14.4, 4.1), gridspec_kw={"width_ratios": [1.05, 1.0, 1.0, 1.05]})

    ax = axes[0]
    bins = np.linspace(0.90, 1.0, 21)
    ax.hist(min_p[np.isfinite(min_p)], bins=bins, color="#BDBDBD", edgecolor="white", linewidth=0.8)
    ax.axvline(row8_min_p, color=HIGHLIGHT, lw=3.0)
    ax.axvline(0.95, color="#111111", lw=1.5, ls="--")
    ax.set_title("all-four identities\nminimum P_same", fontsize=FS)
    ax.set_xlabel("minimum P_same")
    ax.set_ylabel("identity count")
    ax.spines[["top", "right"]].set_visible(False)

    ax = axes[1]
    matrix = reg["p_same"].copy()
    im = ax.imshow(matrix, cmap="viridis", vmin=0.90, vmax=1.0)
    for i in range(len(SCANS)):
        for j in range(len(SCANS)):
            if i == j:
                label = "-"
            else:
                label = f"{matrix[i, j]:.3f}"
            ax.text(j, i, label, ha="center", va="center", fontsize=10, color="white" if np.isfinite(matrix[i, j]) and matrix[i, j] < 0.975 else "black")
    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticklabels([f"d{i+1}" for i in range(4)])
    ax.set_yticklabels([f"d{i+1}" for i in range(4)])
    ax.set_title("row 8\npairwise P_same", fontsize=FS)
    for spine in ax.spines.values():
        spine.set_visible(False)

    ax = axes[2]
    im2 = ax.imshow(pair_retention, cmap="Blues", vmin=0, vmax=1)
    for i in range(len(SCANS)):
        for j in range(len(SCANS)):
            ax.text(j, i, f"{pair_counts[i, j]}\n{100*pair_retention[i, j]:.0f}%", ha="center", va="center", fontsize=10, color="white" if pair_retention[i, j] > 0.70 else "black")
    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticklabels([f"d{i+1}" for i in range(4)])
    ax.set_yticklabels([f"d{i+1}" for i in range(4)])
    ax.set_title("pairwise matched\nidentities", fontsize=FS)
    for spine in ax.spines.values():
        spine.set_visible(False)

    ax = axes[3]
    exact_counts = np.array([((present.sum(axis=1)) == k).sum() for k in range(1, 5)], int)
    bars = ax.bar(np.arange(1, 5), exact_counts, color=["#DDDDDD", "#C7E6F5", "#7DBFE0", HIGHLIGHT], edgecolor="none")
    ax.bar_label(bars, labels=[str(v) for v in exact_counts], padding=3, fontsize=11)
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xlabel("sessions present")
    ax.set_ylabel("identity count")
    ax.set_title("registry\npersistence", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)

    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.20, top=0.80, wspace=0.50)
    stem = "fig_f5_6_roi8_four_session_matching_quality_ps100"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "cellreg_file": str(CELLREG_FILE),
        "suite2p_parameter_set": "ps100",
        "registry_row_zero_based": REGISTRY_ROW,
        "row8_minimum_pairwise_p_same": row8_min_p,
        "row8_pairwise_p_same_values": [float(v) for v in row8_pairs if np.isfinite(v)],
        "n_present_all_four": int(len(present_all)),
        "n_present_all_four_minimum_p_same_ge_095": int(np.sum(min_p >= 0.95)),
        "all_four_minimum_pairwise_p_same": min_p.tolist(),
        "pairwise_matched_counts": pair_counts.tolist(),
        "pairwise_retention_fraction_of_smaller_session": pair_retention.tolist(),
        "exact_sessions_present_counts": {str(k): int(v) for k, v in zip(range(1, 5), exact_counts)},
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# Registry row 8 matching quality\n\n"
        "Companion CellReg quality panel for the row 8 four-session example. The highlighted row 8 identity has its minimum six-pair `P_same` shown against the distribution for all four-session identities.\n",
        encoding="utf-8",
    )
    return payload


def main() -> None:
    reg = load_registry()
    cell_idx_maps = load_cell_idx_maps()
    index_map = reg["index_map"]
    filtered = [int(index_map[REGISTRY_ROW, i] - 1) for i in range(len(SCANS))]
    original_rois = [int(cell_idx_maps[i][filtered[i]]) for i in range(len(SCANS))]

    present_all = np.flatnonzero((index_map > 0).sum(axis=1) == len(SCANS))
    context_rows = [
        int(row) for row in present_all
        if row != REGISTRY_ROW and np.all(index_map[row, :] > 0)
    ]

    fig, axes = plt.subplots(1, 4, figsize=(14.4, 4.1))
    for session_i, ax in enumerate(axes):
        stack = reg["footprints"][session_i]
        ax.imshow(projection(stack), cmap="gray", origin="upper", vmin=0, vmax=1)

        for row in context_rows:
            roi = int(index_map[row, session_i] - 1)
            contour_cell(ax, stack[:, :, roi], color=CONTEXT, linewidth=0.75, alpha=0.55, zorder=2)

        selected_filtered = filtered[session_i]
        contour_cell(ax, stack[:, :, selected_filtered], color=EDGE, linewidth=5.2, alpha=1.0, zorder=5)
        contour_cell(ax, stack[:, :, selected_filtered], color=HIGHLIGHT, linewidth=3.2, alpha=1.0, zorder=6)

        ax.set_title(f"{SESSION_LABELS[session_i]}\nroi {original_rois[session_i]:04d}", fontsize=FS)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    handles = [
        Line2D([0], [0], color=CONTEXT, lw=1.2, alpha=0.65, label="other four-session identities"),
        Line2D([0], [0], color=HIGHLIGHT, lw=4.0, label="row 8 example"),
    ]
    fig.legend(handles=handles, frameon=False, loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle("Registry row 8 footprint across four ps100 sessions", fontsize=FS, y=0.98)
    fig.subplots_adjust(left=0.02, right=0.995, bottom=0.16, top=0.82, wspace=0.05)

    stem = "fig_f5_6_roi8_four_session_footprint_overlay_ps100"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "cellreg_file": str(CELLREG_FILE),
        "suite2p_parameter_set": "ps100",
        "critical_mapping": "CellReg 1-based filtered index -> suite2p_meta cell_idx -> original aligned-database ROI index",
        "registry_row_zero_based": REGISTRY_ROW,
        "filtered_indices_zero_based": filtered,
        "original_roi_indices_zero_based": original_rois,
        "p_same_registered_pairs": reg["p_same"].tolist(),
        "registered_centroid_xy": reg["centroids"][REGISTRY_ROW].tolist(),
        "context_contours": "other identities present in all four sessions, shown as thin yellow contours",
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# Registry row 8 footprint overlay\n\n"
        "Companion footprint panel for the four-session HD drift example. The selected registered identity is shown as a bold contour in each session. "
        "ROI labels are original aligned-database ROI indices after mapping through the curated `cell_idx` arrays.\n",
        encoding="utf-8",
    )
    print(f"Saved {stem} to {OUT}")
    print(json.dumps(payload, indent=2))
    quality_payload = make_matching_quality_figure(reg, present_all)
    print(f"Saved {quality_payload['figure_id']} to {OUT}")


if __name__ == "__main__":
    main()
