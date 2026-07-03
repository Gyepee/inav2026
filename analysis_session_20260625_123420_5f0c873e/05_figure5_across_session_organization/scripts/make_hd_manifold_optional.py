"""Optional HD-population Isomap analysis adapted from ManifoldSweeper.ipynb."""
from __future__ import annotations

import heapq
import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
FIG3 = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3))
from make_hd_candidate_gallery import DATA_ROOT, derive_hd, add_hd_color_wheel, HD_CMAP  # noqa: E402

OUT = GROUP / "manifold_optional"
OUT.mkdir(parents=True, exist_ok=True)
PAIR_CSV = GROUP / "ps100_curated_pair_summary.csv"
CELL_CSV = GROUP / "ps100_curated_per_cell.csv"
REFERENCE_NOTEBOOK = Path(r"C:\Users\mini2\Documents\gRSC_Navigator\5_analysis\manifold\archive\ManifoldSweeper.ipynb")
CFG = json.loads((PROJECT / "analysis_config.json").read_text(encoding="utf-8"))
FS = int(CFG["style"]["fontsize"])
FS_TITLE, FS_SUPER = FS + 2, FS + 6

SIGMA_S = 0.10
BIN_S = 0.12
KEEP_QUANTILE = 0.60
N_NEIGHBORS_MAIN = 20
NN_SWEEP = [8, 15, 20, 25, 30, 35, 40]
MAX_POINTS = 600
N_SHUFFLES = 200
RNG_SEED = 20260624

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


def scan_dir(scan: str) -> Path:
    hits = [p.parent.parent for p in DATA_ROOT.rglob("arrays/neural.h5") if p.parent.parent.name == scan]
    if len(hits) != 1:
        raise RuntimeError(f"Expected one aligned ps100 dataset for {scan}; found {len(hits)}")
    return hits[0]


def gaussian_kernel(sigma_frames: float) -> np.ndarray:
    radius = max(1, int(np.ceil(4 * sigma_frames)))
    x = np.arange(-radius, radius + 1, dtype=float)
    kernel = np.exp(-0.5 * (x / sigma_frames) ** 2)
    return kernel / kernel.sum()


def smooth_columns(values: np.ndarray, sigma_frames: float) -> np.ndarray:
    if sigma_frames <= 0:
        return values.copy()
    kernel = gaussian_kernel(sigma_frames)
    return np.column_stack([np.convolve(values[:, i], kernel, mode="same") for i in range(values.shape[1])])


def load_and_preprocess(scan: str, roi_indices: np.ndarray) -> dict:
    directory = scan_dir(scan)
    pose = pd.read_csv(directory / "tables" / "pose.csv.gz")
    hd, _ = derive_hd(pose)
    with h5py.File(directory / "arrays" / "neural.h5", "r") as h5:
        time_s = np.asarray(h5["time_s"], float)
        signal = np.asarray(h5["spike_rate"], float)[:, roi_indices]
    valid = np.isfinite(hd) & np.isfinite(time_s) & np.all(np.isfinite(signal), axis=1)
    signal = signal[valid]
    angle = hd[valid]
    time_s = time_s[valid]
    dt = float(np.median(np.diff(time_s)))
    signal = smooth_columns(signal, SIGMA_S / dt)
    signal = (signal - signal.mean(axis=0)) / (signal.std(axis=0) + 1e-12)
    signal = np.maximum(signal, 0)
    frames_per_bin = max(int(np.round(BIN_S / dt)), 1)
    n_bins = len(signal) // frames_per_bin
    signal = signal[:n_bins * frames_per_bin].reshape(n_bins, frames_per_bin, -1).mean(axis=1)
    angle_frames = angle[:n_bins * frames_per_bin].reshape(n_bins, frames_per_bin)
    angle_binned = np.angle(np.mean(np.exp(1j * angle_frames), axis=1))
    norm = np.linalg.norm(signal, axis=1)
    keep = norm > np.quantile(norm, KEEP_QUANTILE)
    kept_indices = np.flatnonzero(keep)
    rng = np.random.default_rng(RNG_SEED)
    if len(kept_indices) > MAX_POINTS:
        kept_indices = np.sort(rng.choice(kept_indices, size=MAX_POINTS, replace=False))
    return {
        "X": signal[kept_indices],
        "angle": angle_binned[kept_indices],
        "angle_all_bins": angle_binned,
        "selected_bin_indices": kept_indices,
        "dt": dt,
        "frames_per_bin": frames_per_bin,
        "n_bins_before_keep": int(n_bins),
        "n_bins_above_norm_quantile": int(keep.sum()),
        "n_points": int(len(kept_indices)),
    }


def pairwise_distances(X: np.ndarray) -> np.ndarray:
    squared = np.sum(X * X, axis=1)
    d2 = squared[:, None] + squared[None, :] - 2 * X @ X.T
    return np.sqrt(np.maximum(d2, 0))


def knn_adjacency(distance: np.ndarray, k: int) -> list[list[tuple[int, float]]]:
    n = len(distance)
    k = min(int(k), n - 1)
    indices = np.argpartition(distance, kth=k, axis=1)[:, :k + 1]
    edge_maps = [dict() for _ in range(n)]
    for i in range(n):
        for j in indices[i]:
            j = int(j); weight = float(distance[i, j])
            if j == i:
                continue
            edge_maps[i][j] = min(edge_maps[i].get(j, np.inf), weight)
            edge_maps[j][i] = min(edge_maps[j].get(i, np.inf), weight)
    return [[(j, w) for j, w in edges.items()] for edges in edge_maps]


def largest_component(adjacency: list[list[tuple[int, float]]]) -> np.ndarray:
    n = len(adjacency); seen = np.zeros(n, bool); components = []
    for start in range(n):
        if seen[start]:
            continue
        stack = [start]; seen[start] = True; current = []
        while stack:
            node = stack.pop(); current.append(node)
            for neighbor, _ in adjacency[node]:
                if not seen[neighbor]:
                    seen[neighbor] = True; stack.append(neighbor)
        components.append(current)
    return np.asarray(max(components, key=len), int)


def all_pairs_shortest_paths(adjacency: list[list[tuple[int, float]]]) -> np.ndarray:
    n = len(adjacency); result = np.full((n, n), np.inf, float)
    for source in range(n):
        dist = result[source]; dist[source] = 0.0; queue = [(0.0, source)]
        while queue:
            current_distance, node = heapq.heappop(queue)
            if current_distance != dist[node]:
                continue
            for neighbor, weight in adjacency[node]:
                candidate = current_distance + weight
                if candidate < dist[neighbor]:
                    dist[neighbor] = candidate
                    heapq.heappush(queue, (candidate, neighbor))
    return result


def classical_mds(geodesic: np.ndarray) -> np.ndarray:
    d2 = geodesic ** 2
    gram = -0.5 * (d2 - d2.mean(axis=1, keepdims=True) - d2.mean(axis=0, keepdims=True) + d2.mean())
    eigenvalues, eigenvectors = np.linalg.eigh(gram)
    order = np.argsort(eigenvalues)[::-1][:2]
    values = np.maximum(eigenvalues[order], 0)
    return eigenvectors[:, order] * np.sqrt(values)[None, :]


def circular_alignment(theta: np.ndarray, angle: np.ndarray) -> dict:
    candidates = []
    for sign in (1.0, -1.0):
        signed = sign * theta
        offset = float(np.angle(np.mean(np.exp(1j * (angle - signed)))))
        aligned = np.angle(np.exp(1j * (signed + offset)))
        difference = np.angle(np.exp(1j * (angle - aligned)))
        candidates.append({
            "aligned": aligned,
            "mae_deg": float(np.mean(np.abs(difference)) * 180 / np.pi),
            "resultant_R": float(np.abs(np.mean(np.exp(1j * difference)))),
            "used_flip": bool(sign < 0),
            "offset_rad": offset,
        })
    return min(candidates, key=lambda item: item["mae_deg"])


def isomap_embedding(preprocessed: dict, n_neighbors: int) -> dict:
    euclidean = pairwise_distances(preprocessed["X"])
    adjacency = knn_adjacency(euclidean, n_neighbors)
    component = largest_component(adjacency)
    sub_index = {old: new for new, old in enumerate(component)}
    sub_adj = []
    for old in component:
        sub_adj.append([(sub_index[neighbor], weight) for neighbor, weight in adjacency[int(old)] if neighbor in sub_index])
    geodesic = all_pairs_shortest_paths(sub_adj)
    embedding = classical_mds(geodesic)
    embedding -= embedding.mean(axis=0, keepdims=True)
    angle = preprocessed["angle"][component]
    theta = np.arctan2(embedding[:, 1], embedding[:, 0])
    alignment = circular_alignment(theta, angle)
    radius = np.linalg.norm(embedding, axis=1)

    rng = np.random.default_rng(RNG_SEED + int(n_neighbors))
    observed_R = alignment["resultant_R"]
    null_R = []
    all_angles = preprocessed["angle_all_bins"]
    selected = preprocessed["selected_bin_indices"][component]
    minimum_shift = max(1, int(0.10 * len(all_angles)))
    for _ in range(N_SHUFFLES):
        shift = int(rng.integers(minimum_shift, len(all_angles) - minimum_shift))
        shifted_angle = np.roll(all_angles, shift)[selected]
        r_pos = np.abs(np.mean(np.exp(1j * (shifted_angle - theta))))
        r_neg = np.abs(np.mean(np.exp(1j * (shifted_angle + theta))))
        null_R.append(float(max(r_pos, r_neg)))
    p_shuffle = float((1 + np.sum(np.asarray(null_R) >= observed_R)) / (N_SHUFFLES + 1))
    return {
        "embedding": embedding,
        "angle": angle,
        "component_fraction": float(len(component) / len(preprocessed["X"])),
        "component_indices": component,
        "mae_deg": alignment["mae_deg"],
        "resultant_R": alignment["resultant_R"],
        "used_flip": alignment["used_flip"],
        "radial_cv": float(np.std(radius) / (np.mean(radius) + 1e-12)),
        "shuffle_p": p_shuffle,
        "null_R_q95": float(np.quantile(null_R, 0.95)),
    }


def selected_cases(pairs: pd.DataFrame) -> list[tuple[str, pd.Series]]:
    coherent = pairs[(pairs["subject"] == "ROS-1938") & (pairs["pair_type"] == "lr")].iloc[0]
    stable = pairs[(pairs["scan_1"] == "scan9FYF7CZS") & (pairs["pair_type"] == "lr")].iloc[0]
    return [("Coherent-rotation pair", coherent), ("Stable-alignment pair", stable)]


def main() -> None:
    pairs = pd.read_csv(PAIR_CSV); cells = pd.read_csv(CELL_CSV)
    cases = selected_cases(pairs)
    datasets = []
    for case_label, pair in cases:
        matched = cells[(cells["pair_label"] == pair["pair_label"]) & cells["exploratory_hd_both"]].copy()
        for session_number, role in [(1, "Cue-guided learning"), (2, "Cue-absent recall")]:
            scan = str(pair[f"scan_{session_number}"])
            rois = matched[f"original_roi_{session_number}"].to_numpy(int)
            datasets.append({
                "case": case_label,
                "subject": pair["subject"],
                "role": role,
                "scan": scan,
                "n_cells": int(len(rois)),
                "preprocessed": load_and_preprocess(scan, rois),
            })

    sweep_rows = []
    main_results = {}
    for dataset in datasets:
        for nn in NN_SWEEP:
            result = isomap_embedding(dataset["preprocessed"], nn)
            sweep_rows.append({
                "case": dataset["case"], "subject": dataset["subject"], "role": dataset["role"],
                "scan": dataset["scan"], "n_cells": dataset["n_cells"], "n_neighbors": nn,
                "n_points": dataset["preprocessed"]["n_points"], "mae_deg": result["mae_deg"],
                "resultant_R": result["resultant_R"], "radial_cv": result["radial_cv"],
                "shuffle_p": result["shuffle_p"], "component_fraction": result["component_fraction"],
            })
            if nn == N_NEIGHBORS_MAIN:
                main_results[dataset["scan"]] = result
    sweep = pd.DataFrame(sweep_rows)
    sweep.to_csv(OUT / "hd_manifold_neighbor_sweep.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(17, 16))
    records = []
    for ax, dataset in zip(axes.ravel(), datasets):
        result = main_results[dataset["scan"]]
        embedding = result["embedding"]
        ax.scatter(embedding[:, 0], embedding[:, 1], c=result["angle"], cmap=HD_CMAP, vmin=-np.pi, vmax=np.pi, s=24, alpha=0.68, edgecolors="none")
        ax.set_aspect("equal", adjustable="box"); ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.set_title(
            f"{dataset['case']} | {dataset['role']}\n{dataset['scan']} · n={dataset['n_cells']} matched HD-like cells\n"
            f"R={result['resultant_R']:.2f} · MAE={result['mae_deg']:.1f}° · shuffle p={result['shuffle_p']:.3f} · radial CV={result['radial_cv']:.2f}",
            fontsize=FS_TITLE, pad=16,
        )
        add_hd_color_wheel(ax, bounds=(0.78, 0.66, 0.20, 0.20))
        records.append({
            "case": dataset["case"], "subject": dataset["subject"], "role": dataset["role"],
            "scan": dataset["scan"], "n_cells": dataset["n_cells"],
            **{k: v for k, v in result.items() if k not in {"embedding", "angle", "component_indices"}},
            "preprocessing": {k: v for k, v in dataset["preprocessed"].items() if k not in {"X", "angle", "angle_all_bins", "selected_bin_indices"}},
        })
    fig.suptitle("Optional | HD-population Isomap geometry in coherent-rotation and stable pairs", fontsize=FS_SUPER, y=0.99)
    fig.text(0.5, 0.035, "Embeddings are fitted independently; HD color is used for evaluation/visualization, not for fitting. Absolute manifold orientation is not compared across sessions.", ha="center", fontsize=FS)
    fig.subplots_adjust(left=0.04, right=0.98, bottom=0.08, top=0.88, hspace=0.38, wspace=0.18)
    md = f"""# Optional HD-population manifold figure

## Method

Adapted from `{REFERENCE_NOTEBOOK}` using the corrected ps100 aligned data and the same matched HD-like-in-both cells used for Figure 5. Deconvolved calcium-activity amplitudes are smoothed (`sigma={SIGMA_S:.2f} s`), binned (`{BIN_S:.2f} s`), z-scored per cell, rectified, and restricted to population-norm bins above quantile {KEEP_QUANTILE:.2f}. At most {MAX_POINTS} bins are sampled reproducibly. Two-dimensional Isomap uses the notebook's prespecified `n_neighbors={N_NEIGHBORS_MAIN}`; the neighbor sweep is a sensitivity analysis and is not used to choose the displayed result.

Isomap is fit without head-direction labels. Labels are used afterward to color points and compute circular alignment (`R`, angular MAE) plus a circular time-shift shuffle test. Radial CV is a descriptive circularity measure, not a topological proof of a ring.

## Interpretation boundary

Independent embeddings have arbitrary rotation/reflection. This figure can support preserved ring-like HD population geometry, but it cannot establish the absolute ~132° reference-frame rotation; that claim comes from matched-cell PD shifts. The figure should remain optional unless the structure and metrics are robust across the fixed neighbor sweep.
"""
    save(fig, "fig_f5_optional_hd_population_isomap", {
        "reference_notebook": str(REFERENCE_NOTEBOOK),
        "data_root": str(DATA_ROOT),
        "signal": "continuous deconvolved calcium-activity amplitude",
        "cell_inclusion": "curated CellReg matches with occupancy-normalized MVL >= 0.3 in both sessions",
        "config": {
            "sigma_s": SIGMA_S, "bin_s": BIN_S, "zscore": "standard", "rectify": True,
            "keep_method": "population_norm_quantile", "keep_quantile": KEEP_QUANTILE,
            "n_neighbors_main": N_NEIGHBORS_MAIN, "neighbor_sweep": NN_SWEEP,
            "max_points": MAX_POINTS, "n_circular_shift_shuffles": N_SHUFFLES, "random_seed": RNG_SEED,
        },
        "results": records,
        "limitations": [
            "Independent Isomap orientation is arbitrary",
            "Radial CV is descriptive, not persistent-homology evidence",
            "Matched HD-like cells remain exploratory MVL-only classifications",
            "No calibrated locomotion-speed gate",
        ],
    }, md)

    fig_qc, ax_qc = plt.subplots(figsize=(14, 9))
    for (case, role), sub in sweep.groupby(["case", "role"]):
        ax_qc.plot(sub["n_neighbors"], sub["mae_deg"], marker="o", lw=2, label=f"{case} · {role}")
    ax_qc.axvline(N_NEIGHBORS_MAIN, color="#555555", ls="--", lw=1.5, label="Prespecified display value")
    ax_qc.set_xlabel("Isomap n_neighbors"); ax_qc.set_ylabel("Circular alignment MAE (°)")
    ax_qc.set_title("Isomap neighbor sensitivity QC", fontsize=FS_SUPER, pad=18)
    ax_qc.spines[["top", "right"]].set_visible(False); ax_qc.legend(frameon=False)
    save(fig_qc, "fig_f5_optional_hd_population_isomap_neighbor_qc", {
        "metric": "circular alignment MAE in degrees", "n_neighbors_main": N_NEIGHBORS_MAIN,
        "rows": sweep.to_dict(orient="records"),
    }, "# Isomap neighbor sensitivity\n\nThe prespecified `n_neighbors=20` result is displayed in the companion figure. This QC reveals whether HD alignment depends strongly on neighborhood size.\n")
    print(f"Saved optional manifold figures to {OUT}")


if __name__ == "__main__":
    main()
