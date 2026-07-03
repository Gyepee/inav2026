"""Plot goal-bearing tuning and rate maps for the four-session row-8 example."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
GROUP = HERE.parent
PROJECT = GROUP.parents[1]
OUT = GROUP / "four_session_examples"
OUT.mkdir(parents=True, exist_ok=True)

FIG3_SCRIPTS = PROJECT / "analysis_session_20260625_123420_5f0c873e" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3_SCRIPTS))

from make_hd_candidate_gallery import circular_smooth, MVL_THRESHOLD  # noqa: E402
from make_hd_poster_figures import load_session, scan_dir_for  # noqa: E402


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

N_BINS = int(CFG["hd_tuning"]["n_bins"])
SIGMA_BINS = float(CFG["hd_tuning"]["smoothing_kernel_bins"])
MIN_OCC_FRAMES = int(CFG["hd_tuning"]["min_occupancy_frames"])
RM_BINS = 28
RM_MIN_OCC_SEC = 0.10
RM_SMOOTH_SIGMA_BINS = 1.0
POSE_LIKELIHOOD = 0.6

FS = 14
FS_SMALL = 12
LW = float(CFG["style"]["linewidth_normal"])
LW_THICK = float(CFG["style"]["linewidth_thick"])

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


def wrap_pi(a: np.ndarray) -> np.ndarray:
    return (a + np.pi) % (2 * np.pi) - np.pi


def load_cell_idx_maps() -> list[np.ndarray]:
    maps = []
    for session_i, scan in enumerate(SCANS, start=1):
        hits = sorted((CELLREG_DIR / "suite2p_meta").glob(f"cell_idx__{session_i:02d}__{scan}__curated.npy"))
        if len(hits) != 1:
            raise RuntimeError(f"Expected one cell_idx for {scan}; found {len(hits)}")
        maps.append(np.load(hits[0]).astype(int))
    return maps


def row8_rois() -> tuple[list[int], list[int]]:
    with h5py.File(CELLREG_FILE, "r") as h5:
        index_map = np.asarray(h5["cell_registered_struct/cell_to_index_map"], int).T
    filtered = [int(index_map[REGISTRY_ROW, i] - 1) for i in range(len(SCANS))]
    cell_idx_maps = load_cell_idx_maps()
    rois = [int(cell_idx_maps[i][filtered[i]]) for i in range(len(SCANS))]
    return filtered, rois


def estimate_goal_xy(session: dict) -> tuple[float, float, int]:
    pose = session["pose"]
    trials = session["trials"]
    time_s = pose["time_s"].to_numpy(float)
    reward_times = trials["reward_time_s"].to_numpy(float)
    reward_times = reward_times[np.isfinite(reward_times)]
    xs, ys = [], []
    for t in reward_times:
        idx = int(np.nanargmin(np.abs(time_s - t)))
        if (
            np.isfinite(pose["nose_x"].iloc[idx])
            and np.isfinite(pose["nose_y"].iloc[idx])
            and float(pose["nose_likelihood"].iloc[idx]) >= 0.9
        ):
            xs.append(float(pose["nose_x"].iloc[idx]))
            ys.append(float(pose["nose_y"].iloc[idx]))
    if not xs:
        raise RuntimeError(f"No usable reward nose positions for {session['scan_dir'].name}")
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    if len(xs) >= 5:
        xlo, xhi = np.quantile(xs, [0.02, 0.98])
        ylo, yhi = np.quantile(ys, [0.02, 0.98])
        keep = (xs >= xlo) & (xs <= xhi) & (ys >= ylo) & (ys <= yhi)
        xs, ys = xs[keep], ys[keep]
    return float(np.mean(xs)), float(np.mean(ys)), int(len(xs))


def compute_goal_bearing(session: dict, goal_xy: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
    pose = session["pose"]
    dx = pose["nose_x"].to_numpy(float) - pose["neck_x"].to_numpy(float)
    dy = pose["nose_y"].to_numpy(float) - pose["neck_y"].to_numpy(float)
    hd = np.arctan2(dy, dx)
    gx = goal_xy[0] - pose["neck_x"].to_numpy(float)
    gy = goal_xy[1] - pose["neck_y"].to_numpy(float)
    goal_angle = np.arctan2(gy, gx)
    phi_raw = wrap_pi(goal_angle - hd)
    phi_plot = -phi_raw
    valid_pose = (
        np.isfinite(phi_plot)
        & (pose["nose_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
        & (pose["neck_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
        & (pose["body_middle_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
    )
    phi_plot[~valid_pose] = np.nan
    return phi_plot, valid_pose


def tuning_from_angles(angles: np.ndarray, signal: np.ndarray, dt: float) -> dict:
    valid = np.isfinite(angles) & np.isfinite(signal)
    edges = np.linspace(-np.pi, np.pi, N_BINS + 1)
    centers = (edges[:-1] + edges[1:]) / 2
    idx = np.clip(np.digitize(angles[valid], edges) - 1, 0, N_BINS - 1)
    occ_frames = np.bincount(idx, minlength=N_BINS).astype(float)
    numerator = np.bincount(idx, weights=np.clip(signal[valid], 0, None), minlength=N_BINS) * dt
    with np.errstate(divide="ignore", invalid="ignore"):
        rate = numerator / (occ_frames * dt)
    rate[occ_frames < MIN_OCC_FRAMES] = np.nan
    smooth = circular_smooth(rate, SIGMA_BINS)
    good = np.isfinite(rate)
    weights = np.clip(rate[good], 0, None)
    if weights.size == 0 or weights.sum() <= 0:
        mvl = mu = peak = np.nan
    else:
        z = np.sum(weights * np.exp(1j * centers[good])) / weights.sum()
        mvl = float(abs(z))
        mu = float(np.angle(z))
        peak = float(np.nanmax(smooth)) if np.isfinite(smooth).any() else np.nan
    vmax = np.nanmax(smooth) if np.isfinite(smooth).any() else np.nan
    normalized = smooth / vmax if np.isfinite(vmax) and vmax > 0 else smooth
    return {"centers": centers, "curve": normalized, "mvl": mvl, "mu": mu, "peak": peak, "valid_bins": int(good.sum())}


def smooth_nan_gaussian(image: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0:
        return image.copy()
    try:
        from scipy.ndimage import gaussian_filter
    except Exception:
        return image.copy()
    values = np.asarray(image, float)
    finite = np.isfinite(values)
    filled = np.where(finite, values, 0.0)
    weights = finite.astype(float)
    smooth_values = gaussian_filter(filled, sigma=sigma, mode="nearest")
    smooth_weights = gaussian_filter(weights, sigma=sigma, mode="nearest")
    with np.errstate(divide="ignore", invalid="ignore"):
        smoothed = smooth_values / smooth_weights
    smoothed[smooth_weights <= 1e-6] = np.nan
    return smoothed


def spatial_information(rm: np.ndarray, occ: np.ndarray) -> float:
    valid_bins = np.isfinite(rm) & (occ > 0)
    if not np.any(valid_bins):
        return np.nan
    p = occ[valid_bins] / np.sum(occ[valid_bins])
    r = rm[valid_bins]
    rbar = np.sum(p * r)
    if not np.isfinite(rbar) or rbar <= 0:
        return np.nan
    return float(np.nansum(p * (r / (rbar + 1e-12)) * np.log2((r + 1e-12) / (rbar + 1e-12))))


def compute_ratemap(
    x: np.ndarray,
    y: np.ndarray,
    signal: np.ndarray,
    dt: float,
    valid_mask: np.ndarray,
    extent: list[float],
) -> tuple[np.ndarray, dict]:
    valid = valid_mask & np.isfinite(x) & np.isfinite(y) & np.isfinite(signal)
    x = x[valid]
    y = y[valid]
    signal = np.clip(signal[valid], 0, None)
    if len(x) == 0:
        return np.full((RM_BINS, RM_BINS), np.nan), {"peak": np.nan, "si": np.nan, "extent": extent}
    xmin, xmax, ymin, ymax = extent
    xe = np.linspace(xmin, xmax, RM_BINS + 1)
    ye = np.linspace(ymin, ymax, RM_BINS + 1)
    xi = np.clip(np.digitize(x, xe) - 1, 0, RM_BINS - 1)
    yi = np.clip(np.digitize(y, ye) - 1, 0, RM_BINS - 1)
    occ = np.zeros((RM_BINS, RM_BINS), float)
    num = np.zeros((RM_BINS, RM_BINS), float)
    np.add.at(occ, (yi, xi), dt)
    np.add.at(num, (yi, xi), signal * dt)
    with np.errstate(divide="ignore", invalid="ignore"):
        rm = num / occ
    rm[occ < RM_MIN_OCC_SEC] = np.nan
    rm_smooth = smooth_nan_gaussian(rm, RM_SMOOTH_SIGMA_BINS)
    peak = float(np.nanmax(rm_smooth)) if np.isfinite(rm_smooth).any() else np.nan
    si = spatial_information(rm_smooth, occ)
    return rm_smooth, {
        "peak": peak,
        "si": si,
        "extent": extent,
        "n_valid_frames": int(valid.sum()),
        "gaussian_sigma_bins": RM_SMOOTH_SIGMA_BINS,
    }


def closed_curve(tuning: dict) -> tuple[np.ndarray, np.ndarray]:
    return np.r_[tuning["centers"], tuning["centers"][0]], np.r_[tuning["curve"], tuning["curve"][0]]


def style_polar(ax: plt.Axes) -> None:
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks(np.deg2rad([0]))
    ax.set_xticklabels(["0"], fontsize=FS)
    ax.set_yticks([0.5, 1.0])
    ax.set_yticklabels([])
    ax.set_ylim(0, 1.05)


def main() -> None:
    filtered, rois = row8_rois()
    sessions = [load_session(scan_dir_for(scan)) for scan in SCANS]
    all_x = np.concatenate([s["pose"]["body_middle_x"].to_numpy(float) for s in sessions])
    all_y = np.concatenate([s["pose"]["body_middle_y"].to_numpy(float) for s in sessions])
    xmin, xmax = np.nanpercentile(all_x, [0.5, 99.5])
    ymin, ymax = np.nanpercentile(all_y, [0.5, 99.5])
    pad = 0.03 * max(float(xmax - xmin), float(ymax - ymin))
    common_extent = [float(xmin - pad), float(xmax + pad), float(ymin - pad), float(ymax + pad)]

    records = []
    analyses = []
    for session_i, session in enumerate(sessions):
        roi = rois[session_i]
        signal = session["spike_rate"][:, roi]
        goal_x, goal_y, n_reward = estimate_goal_xy(session)
        phi_plot, valid_pose = compute_goal_bearing(session, (goal_x, goal_y))
        tuning = tuning_from_angles(phi_plot, signal, session["dt"])
        pose = session["pose"]
        rm, rm_meta = compute_ratemap(
            pose["body_middle_x"].to_numpy(float),
            pose["body_middle_y"].to_numpy(float),
            signal,
            session["dt"],
            valid_pose,
            common_extent,
        )
        analyses.append({"tuning": tuning, "rm": rm, "rm_meta": rm_meta, "goal_xy": (goal_x, goal_y)})
        records.append({
            "session_label": SESSION_LABELS[session_i],
            "scan": SCANS[session_i],
            "filtered_index_zero_based": filtered[session_i],
            "original_roi_zero_based": roi,
            "goal_xy": [goal_x, goal_y],
            "n_reward_positions_for_goal_estimate": n_reward,
            "goal_bearing_mvl": tuning["mvl"],
            "goal_bearing_pd_deg": float(np.degrees(tuning["mu"]) % 360) if np.isfinite(tuning["mu"]) else np.nan,
            "goal_bearing_peak": tuning["peak"],
            "ratemap_peak": rm_meta["peak"],
            "ratemap_spatial_information": rm_meta["si"],
            "ratemap_n_valid_frames": rm_meta["n_valid_frames"],
        })

    fig = plt.figure(figsize=(13.8, 7.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.0, 1.05], hspace=0.55, wspace=0.32)
    polar_axes = [fig.add_subplot(gs[0, i], projection="polar") for i in range(4)]
    map_axes = [fig.add_subplot(gs[1, i]) for i in range(4)]

    for i, ax in enumerate(polar_axes):
        tuning = analyses[i]["tuning"]
        x, y = closed_curve(tuning)
        ax.plot(x, y, color=COLORS[i], lw=LW_THICK)
        if np.isfinite(tuning["mu"]):
            ax.plot([tuning["mu"], tuning["mu"]], [0, 1.0], color=COLORS[i], lw=LW, alpha=0.75)
        style_polar(ax)
        pd_text = float(np.degrees(tuning["mu"]) % 360) if np.isfinite(tuning["mu"]) else np.nan
        ax.set_title(
            f"{SESSION_LABELS[i]}\nroi {rois[i]:04d}\nGB MVL {tuning['mvl']:.2f} | pref {pd_text:.0f} deg",
            fontsize=FS_SMALL,
            pad=10,
        )

    for i, ax in enumerate(map_axes):
        rm = analyses[i]["rm"]
        meta = analyses[i]["rm_meta"]
        extent = meta["extent"]
        im = ax.imshow(rm, origin="lower", extent=extent, cmap="viridis", interpolation="nearest", aspect="equal")
        gx, gy = analyses[i]["goal_xy"]
        ax.scatter([gx], [gy], marker="*", s=100, color="#F0E442", edgecolor="black", linewidth=0.6, zorder=4)
        ax.set_title(f"rate map\nSI {meta['si']:.2f} | peak {meta['peak']:.2f}", fontsize=FS_SMALL)
        ax.set_xlim(common_extent[0], common_extent[1])
        ax.set_ylim(common_extent[2], common_extent[3])
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.02)
        cbar.ax.tick_params(labelsize=9, length=2)

    stem = "fig_f5_6_roi8_goal_bearing_ratemap_ps100"
    fig.savefig(OUT / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "source_notebook": r"C:\Users\mini2\Documents\gRSC_Navigator\5_analysis\cell_explorer\archive\SpatialTuningExplorerV4.ipynb",
        "cellreg_file": str(CELLREG_FILE),
        "suite2p_parameter_set": "ps100",
        "registry_row_zero_based": REGISTRY_ROW,
        "critical_mapping": "CellReg 1-based filtered index -> suite2p_meta cell_idx -> original aligned-database ROI index",
        "goal_bearing_definition": "phi_plot = -(atan2(goal_y-neck_y, goal_x-neck_x) - head_direction), wrapped to [-pi, pi]",
        "goal_estimate": "mean nose position at reward_time_s frames after likelihood filtering and 2%-98% trimming",
        "ratemap": {
            "bins": RM_BINS,
            "minimum_occupancy_seconds": RM_MIN_OCC_SEC,
            "gaussian_sigma_bins": RM_SMOOTH_SIGMA_BINS,
            "spatial_information": "computed from Gaussian-smoothed rate map with unsmoothed occupancy weights",
            "common_extent_xy": common_extent,
        },
        "mvl_threshold_reference": MVL_THRESHOLD,
        "sessions": records,
    }
    (OUT / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUT / f"{stem}.md").write_text(
        "# ROI8 goal-bearing and rate-map panel\n\n"
        "Goal-bearing follows the SpatialTuningExplorerV4 convention: 0 degrees means the goal is straight ahead. "
        "ROI labels are original aligned-database ROI indices after mapping CellReg filtered indices through `cell_idx`.\n",
        encoding="utf-8",
    )
    print(f"Saved {stem} to {OUT}")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
