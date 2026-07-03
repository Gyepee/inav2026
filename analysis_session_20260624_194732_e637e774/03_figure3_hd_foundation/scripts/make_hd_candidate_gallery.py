"""Generate exploratory high-MVL HD-cell galleries from corrected datasets.

Logic adapted from the user's PickleBuilderGen3 and SpatialTuningExplorerGen2
notebooks. Numerical inputs are exclusively from this project's aligned_datasets.
This is candidate browsing, not final HD classification: no cm/s speed gate is
applied because pixel-to-cm calibration is not stored in the corrected export.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import h5py
import matplotlib
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = PROJECT_ROOT / "aligned_datasets_ps100"
CURATED_CELLREG_ROOT = PROJECT_ROOT / "cellreg" / "CellRegPrepV2_Curated_ps100"
OUT_ROOT = Path(__file__).resolve().parents[1] / "candidate_gallery"
INDIVIDUAL_DIR = OUT_ROOT / "individual_cells"
SESSION_DIR = OUT_ROOT / "session_galleries"
TABLE_DIR = OUT_ROOT / "tables"
for d in [INDIVIDUAL_DIR, SESSION_DIR, TABLE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

CFG = json.loads((PROJECT_ROOT / "analysis_config.json").read_text(encoding="utf-8"))
N_BINS = int(CFG["hd_tuning"]["n_bins"])
SIGMA_BINS = float(CFG["hd_tuning"]["smoothing_kernel_bins"])
MIN_OCC_FRAMES = int(CFG["hd_tuning"]["min_occupancy_frames"])
MVL_THRESHOLD = float(CFG["hd_tuning"]["hd_cell_criteria"]["min_mvl"])
POSE_LIKELIHOOD = 0.6
EVENT_Q = 0.97
MIN_SEP_FRAMES = 4
S_MIN = 3.0
S_MAX = 54.0
SIZE_GAMMA = 0.5
TOP_N_PER_SESSION = 3
HD_CMAP = "hsv"
STYLE = CFG["style"]
FS = int(STYLE["fontsize"])
FS_TITLE = FS + 2
FS_SUPTITLE = FS + 6
LW = float(STYLE["linewidth_normal"])
LW_THICK = float(STYLE["linewidth_thick"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.labelsize": FS,
    "axes.titlesize": FS_TITLE,
    "xtick.labelsize": FS,
    "ytick.labelsize": FS,
    "legend.fontsize": FS,
    "axes.linewidth": float(STYLE["linewidth_axis"]),
    "lines.linewidth": LW,
    "xtick.major.size": float(STYLE["tick_length"]),
    "ytick.major.size": float(STYLE["tick_length"]),
    "xtick.major.width": float(STYLE["tick_width"]),
    "ytick.major.width": float(STYLE["tick_width"]),
    "xtick.direction": "out",
    "ytick.direction": "out",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "svg.fonttype": "none",
})


def curated_roi_indices(scan: str) -> np.ndarray:
    """Return the visually curated iscell ROI indices supplied to ps100 CellReg."""
    hits = sorted(CURATED_CELLREG_ROOT.rglob(f"cell_idx__*__{scan}__curated.npy"))
    if not hits:
        return np.array([], dtype=int)
    arrays = [np.load(path).astype(int) for path in hits]
    if not all(np.array_equal(arrays[0], other) for other in arrays[1:]):
        raise RuntimeError(f"Inconsistent curated cell_idx copies for {scan}")
    return arrays[0]


def circular_interpolate(values: np.ndarray) -> np.ndarray:
    """Circular linear interpolation for display only; never used for MVL."""
    values = np.asarray(values, float)
    good = np.isfinite(values)
    if good.sum() == 0:
        return values.copy()
    if good.sum() == 1:
        return np.full_like(values, values[good][0])
    n = len(values)
    x = np.flatnonzero(good)
    y = values[good]
    return np.interp(np.arange(n), np.r_[x - n, x, x + n], np.r_[y, y, y])


def circular_smooth(values: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0:
        return values.copy()
    half = max(1, int(np.ceil(3 * sigma)))
    x = np.arange(-half, half + 1)
    kernel = np.exp(-(x * x) / (2 * sigma * sigma))
    kernel /= kernel.sum()
    filled = circular_interpolate(values)
    if np.all(~np.isfinite(filled)):
        return filled
    padded = np.r_[filled[-half:], filled, filled[:half]]
    return np.convolve(padded, kernel, mode="same")[half:-half]


def derive_hd(pose: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    required = [
        "nose_x", "nose_y", "nose_likelihood",
        "neck_x", "neck_y", "neck_likelihood",
        "body_middle_x", "body_middle_y", "body_middle_likelihood",
    ]
    missing = [c for c in required if c not in pose]
    if missing:
        raise ValueError(f"Missing pose columns: {missing}")
    valid = (
        pose[required].notna().all(axis=1).to_numpy()
        & (pose["nose_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
        & (pose["neck_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
        & (pose["body_middle_likelihood"].to_numpy(float) >= POSE_LIKELIHOOD)
    )
    dx = pose["nose_x"].to_numpy(float) - pose["neck_x"].to_numpy(float)
    dy = pose["nose_y"].to_numpy(float) - pose["neck_y"].to_numpy(float)
    hd = np.arctan2(dy, dx)
    hd[~valid] = np.nan
    return hd, valid


def tuning_metrics(hd: np.ndarray, signal: np.ndarray, dt: float) -> dict:
    valid = np.isfinite(hd) & np.isfinite(signal)
    edges = np.linspace(-np.pi, np.pi, N_BINS + 1)
    centers = (edges[:-1] + edges[1:]) / 2
    idx = np.clip(np.digitize(hd[valid], edges) - 1, 0, N_BINS - 1)
    occ_frames = np.bincount(idx, minlength=N_BINS).astype(float)
    numerator = np.bincount(idx, weights=np.clip(signal[valid], 0, None), minlength=N_BINS) * dt
    occupancy_s = occ_frames * dt
    with np.errstate(divide="ignore", invalid="ignore"):
        rate = numerator / occupancy_s
    rate[occ_frames < MIN_OCC_FRAMES] = np.nan
    good = np.isfinite(rate)
    weights = np.clip(rate[good], 0, None)
    if weights.size == 0 or weights.sum() <= 0:
        mvl = pd_deg = np.nan
    else:
        z = np.sum(weights * np.exp(1j * centers[good])) / weights.sum()
        mvl = float(np.abs(z))
        pd_deg = float(np.degrees(np.angle(z)) % 360)
    frame_angles = hd[valid]
    frame_weights = np.clip(signal[valid], 0, None)
    if frame_weights.size == 0 or frame_weights.sum() <= 0:
        framewise_mvl = framewise_pd_deg = np.nan
    else:
        frame_z = np.sum(frame_weights * np.exp(1j * frame_angles)) / frame_weights.sum()
        framewise_mvl = float(np.abs(frame_z))
        framewise_pd_deg = float(np.degrees(np.angle(frame_z)) % 360)
    return {
        "centers": centers,
        "rate_raw": rate,
        "rate_smooth": circular_smooth(rate, SIGMA_BINS),
        "occ_frames": occ_frames,
        "occupancy_s": occupancy_s,
        "mvl": mvl,
        "pd_deg": pd_deg,
        "framewise_signal_mvl_v4": framewise_mvl,
        "framewise_signal_pd_deg_v4": framewise_pd_deg,
        "n_valid_bins": int(good.sum()),
        "n_valid_frames": int(valid.sum()),
    }


def select_peak_events(signal: np.ndarray, valid_pose: np.ndarray) -> tuple[np.ndarray, float]:
    x = np.clip(np.asarray(signal, float), 0, None)
    finite = np.isfinite(x)
    threshold = float(np.nanquantile(x[finite], EVENT_Q)) if finite.any() else np.nan
    candidate = np.zeros(len(x), dtype=bool)
    candidate[1:-1] = (
        finite[1:-1]
        & (x[1:-1] >= x[:-2])
        & (x[1:-1] >= x[2:])
        & (x[1:-1] >= threshold)
    )
    keep = []
    last = -10**9
    for i in np.flatnonzero(candidate & valid_pose):
        if i - last >= MIN_SEP_FRAMES:
            keep.append(i)
            last = i
    mask = np.zeros(len(x), dtype=bool)
    mask[keep] = True
    return mask, threshold


def marker_sizes(amplitudes: np.ndarray) -> tuple[np.ndarray, float | None, float | None]:
    a = np.clip(np.asarray(amplitudes, float), 0, None)
    if len(a) == 0:
        return np.array([], float), None, None
    lo, hi = np.quantile(a, [0.05, 0.95])
    z = np.clip((a - lo) / max(hi - lo, 1e-12), 0, 1) ** SIZE_GAMMA
    return S_MIN + (S_MAX - S_MIN) * z, float(lo), float(hi)


def add_hd_color_wheel(parent_ax, bounds=(1.01, 0.72, 0.16, 0.16)) -> None:
    """Inset cyclic HD legend: 0° at top, angles increase clockwise."""
    wheel = parent_ax.inset_axes(bounds, projection="polar")
    edges = np.linspace(0, 2 * np.pi, 257)
    centers = (edges[:-1] + edges[1:]) / 2
    signed = (centers + np.pi) % (2 * np.pi) - np.pi
    rr = np.array([0.58, 1.0])
    values = signed[np.newaxis, :]
    wheel.pcolormesh(edges, rr, values, cmap=HD_CMAP, vmin=-np.pi, vmax=np.pi, shading="flat")
    wheel.set_theta_zero_location("N")
    wheel.set_theta_direction(-1)
    wheel.set_ylim(0, 1)
    wheel.set_yticks([])
    wheel.set_xticks(np.deg2rad([0]))
    wheel.set_xticklabels(["0"], fontsize=FS)
    wheel.tick_params(pad=2)
    wheel.spines["polar"].set_linewidth(LW)
    wheel.set_title("HD", fontsize=FS, pad=8)


def decode_names(raw: np.ndarray) -> list[str]:
    return [v.decode("utf-8") if isinstance(v, bytes) else str(v) for v in raw]


def plot_cell(ax_path, ax_polar, pose, hd, signal, metrics, title):
    x = pose["body_middle_x"].to_numpy(float)
    y = pose["body_middle_y"].to_numpy(float)
    path_valid = np.isfinite(x) & np.isfinite(y)
    ax_path.plot(x[path_valid], y[path_valid], color="black", lw=LW, alpha=0.25, zorder=1)
    event_mask, threshold = select_peak_events(signal, np.isfinite(hd) & path_valid)
    sizes, amp_lo, amp_hi = marker_sizes(signal[event_mask])
    sc = ax_path.scatter(
        x[event_mask], y[event_mask], c=hd[event_mask], cmap=HD_CMAP,
        vmin=-np.pi, vmax=np.pi, s=sizes, alpha=0.92,
        linewidths=0.0, edgecolors="none", zorder=3,
    )
    ax_path.set_aspect("equal", adjustable="box")
    ax_path.set_xticks([]); ax_path.set_yticks([])
    ax_path.set_title(f"Trajectory + high-activity peaks\nn={event_mask.sum()} peaks", fontsize=FS_TITLE)
    for spine in ax_path.spines.values():
        spine.set_visible(False)
    add_hd_color_wheel(ax_path)

    centers = metrics["centers"]
    rate = metrics["rate_smooth"]
    closed_x = np.r_[centers, centers[0]]
    closed_y = np.r_[rate, rate[0]]
    ax_polar.plot(closed_x, closed_y, color="#0072B2", lw=LW_THICK)
    ax_polar.fill(closed_x, closed_y, color="#0072B2", alpha=0.12)
    ax_polar.set_theta_zero_location("N")
    ax_polar.set_theta_direction(-1)
    ax_polar.set_xticks(np.deg2rad([0]))
    ax_polar.set_xticklabels(["0"], fontsize=FS)
    ax_polar.tick_params(axis="y", labelsize=FS)
    ax_polar.set_title(
        f"Occupancy-normalized deconvolved activity (a.u.)\nMVL={metrics['mvl']:.3f}, PD={metrics['pd_deg']:.1f}°",
        fontsize=FS_TITLE, pad=18,
    )
    return {
        "event_threshold": threshold,
        "n_events": int(event_mask.sum()),
        "event_amplitude_p05": amp_lo,
        "event_amplitude_p95": amp_hi,
    }


def write_cell_md(path: Path, meta: dict) -> None:
    text = f"""# {meta['figure_id']}

## 질문과 관찰

Corrected aligned dataset에서 높은 directional concentration을 보이는 exploratory HD candidate인가? 이 cell의 occupancy-normalized tuning-bin MVL은 **{meta['mvl']:.3f}**, preferred direction은 **{meta['pd_deg']:.1f}°**다. SpatialTuningExplorerV4 방식의 secondary framewise-signal MVL은 **{meta['framewise_signal_mvl_v4']:.3f}**다.

## 데이터와 계산

- Session: `{meta['scan']}` ({meta['subject']}, {meta['role']})
- Cell: `{meta['cell_name']}` / ROI column {meta['roi_index']}
- Valid pose frames: {meta['n_valid_frames']}
- Occupancy criterion을 통과한 angular bins: {meta['n_valid_bins']}/{N_BINS}
- Corrected inputs: `pose.csv.gz`, `frame_events.csv.gz`, `neural.h5/spike_rate`
- HD = `atan2(nose_y-neck_y, nose_x-neck_x)`
- Tuning = angular-bin deconvolved activity integral / angular occupancy time

## High-activity peak markers

점은 전기생리 spike가 아니라 deconvolved calcium-activity amplitude trace의 local high-activity peak다. Cell trace의 {EVENT_Q*100:.0f}th percentile 이상이며 peak 간 최소 {MIN_SEP_FRAMES} frames를 둔다. Marker area는 이 cell의 선택된 peak amplitude 5–95% 범위를 {S_MIN:.0f}–{S_MAX:.0f} pt²로 정규화하고 square-root compression을 적용했다. 따라서 크기는 cell 내부 상대값이며 absolute spike count나 cell 간 amplitude 비교가 아니다. 색은 peak 당시 head direction이다.

## 해석 한계

이 gallery는 candidate selection용이다. Arena pixel→cm calibration이 없어 3 cm/s speed gate를 적용하지 않았고 Rayleigh/shuffle, split-half, Search-vs-Goal-directed-navigation stability도 아직 통과 조건에 포함하지 않았다. 최종 HD classification이나 poster 대표 cell 확정으로 해석하지 않는다.

## 다음 검증

- 3 cm/s gate 적용 후 MVL/PD 재계산
- Rayleigh 또는 circular time-shift shuffle
- split-half tuning stability
- Search vs Goal-directed navigation epoch stability
- event count와 directional occupancy visual audit
"""
    path.write_text(text, encoding="utf-8")


def process_session(scan_dir: Path) -> list[dict]:
    pose = pd.read_csv(scan_dir / "tables" / "pose.csv.gz")
    tc = pd.read_csv(scan_dir / "tables" / "trial_context.csv.gz")
    hd, pose_valid = derive_hd(pose)
    with h5py.File(scan_dir / "arrays" / "neural.h5", "r") as h5:
        time_s = np.asarray(h5["time_s"], float)
        spike_rate = np.asarray(h5["spike_rate"], float)
        names = decode_names(np.asarray(h5["roi_names"]))
    if len(time_s) != len(pose) or spike_rate.shape[0] != len(pose):
        raise ValueError(f"Length mismatch in {scan_dir.name}")
    dt = float(np.median(np.diff(time_s)))
    metrics_all = [tuning_metrics(hd, spike_rate[:, i], dt) for i in range(spike_rate.shape[1])]
    ranking = sorted(
        range(len(metrics_all)),
        key=lambda i: np.nan_to_num(metrics_all[i]["mvl"], nan=-np.inf),
        reverse=True,
    )[:TOP_N_PER_SESSION]
    role = str(tc["session_role"].iloc[0])
    subject = scan_dir.parents[1].name
    rows = []

    fig_gallery = plt.figure(figsize=(8.0, 3.0 * len(ranking)))
    gs = fig_gallery.add_gridspec(len(ranking), 2, width_ratios=[1.2, 1.0], hspace=0.55, wspace=0.35)

    for rank, roi in enumerate(ranking, start=1):
        m = metrics_all[roi]
        stem = f"{scan_dir.name}__rank{rank:02d}__roi{roi:04d}"
        fig = plt.figure(figsize=(7.4, 3.3))
        gs_i = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.38)
        ax_path = fig.add_subplot(gs_i[0, 0])
        ax_polar = fig.add_subplot(gs_i[0, 1], projection="polar")
        event_meta = plot_cell(ax_path, ax_polar, pose, hd, spike_rate[:, roi], m, stem)
        fig.suptitle(f"{scan_dir.name} | {role} | {names[roi]} | exploratory rank {rank}", fontsize=11, y=0.98)
        fig.subplots_adjust(top=0.72, bottom=0.10, left=0.04, right=0.96)
        fig.savefig(INDIVIDUAL_DIR / f"{stem}.svg", bbox_inches="tight")
        fig.savefig(INDIVIDUAL_DIR / f"{stem}.png", dpi=300, bbox_inches="tight")
        plt.close(fig)

        axg_path = fig_gallery.add_subplot(gs[rank - 1, 0])
        axg_polar = fig_gallery.add_subplot(gs[rank - 1, 1], projection="polar")
        gallery_event_meta = plot_cell(axg_path, axg_polar, pose, hd, spike_rate[:, roi], m, stem)
        axg_path.set_title(f"#{rank} {names[roi]} | {gallery_event_meta['n_events']} high-activity peaks", fontsize=9, weight="bold")

        meta = {
            "figure_id": stem,
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "generated_by": str(Path(__file__).resolve()),
            "data_source": str(scan_dir),
            "subject": subject,
            "scan": scan_dir.name,
            "role": role,
            "cell_name": names[roi],
            "roi_index": int(roi),
            "rank_within_session": rank,
            "mvl": m["mvl"],
            "pd_deg": m["pd_deg"],
            "framewise_signal_mvl_v4": m["framewise_signal_mvl_v4"],
            "framewise_signal_pd_deg_v4": m["framewise_signal_pd_deg_v4"],
            "n_valid_frames": m["n_valid_frames"],
            "n_valid_bins": m["n_valid_bins"],
            "dt_s": dt,
            "candidate_passes_mvl_0_3": bool(m["mvl"] >= MVL_THRESHOLD),
            "pose_likelihood_threshold": POSE_LIKELIHOOD,
            "speed_filter": None,
            "speed_filter_reason": "Exploratory gallery; pixel-to-cm calibration unavailable",
            "event_definition": {
                "source": "deconvolved calcium-activity amplitude from spike_rate; not electrophysiological spikes",
                "selection": "local peaks above within-cell quantile",
                "quantile": EVENT_Q,
                "min_separation_frames": MIN_SEP_FRAMES,
                "marker_area_pt2": [S_MIN, S_MAX],
                "amplitude_normalization_quantiles": [0.05, 0.95],
                "size_gamma": SIZE_GAMMA,
                "head_direction_legend": "cyclic color wheel; 0 degrees at top; clockwise positive",
                **event_meta,
            },
            "tuning": {
                "n_angular_bins": N_BINS,
                "min_occupancy_frames_per_bin": MIN_OCC_FRAMES,
                "circular_smoothing_sigma_bins": SIGMA_BINS,
                "signal": "nonnegative deconvolved calcium-activity amplitude (spike_rate dataset)",
                "primary_mvl_definition": "resultant of occupancy-normalized angular-bin deconvolved activity amplitudes; used for ranking and MVL>=0.3 threshold",
                "secondary_mvl_definition": "framewise deconvolved-activity-weighted resultant reproduced from SpatialTuningExplorerV4",
                "display_curve": "low-occupancy bins are circular-linearly interpolated and smoothed for display only; MVL excludes those bins",
            },
        }
        (INDIVIDUAL_DIR / f"{stem}.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        write_cell_md(INDIVIDUAL_DIR / f"{stem}.md", meta)
        rows.append(meta)

    fig_gallery.suptitle(f"{subject} | {scan_dir.name} | {role} | top exploratory MVL candidates", fontsize=12, y=0.995)
    gallery_stem = f"{scan_dir.name}__top{TOP_N_PER_SESSION}_gallery"
    fig_gallery.savefig(SESSION_DIR / f"{gallery_stem}.svg", bbox_inches="tight")
    fig_gallery.savefig(SESSION_DIR / f"{gallery_stem}.png", dpi=250, bbox_inches="tight")
    plt.close(fig_gallery)
    gallery_meta = {
        "figure_id": gallery_stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_source": str(scan_dir),
        "subject": subject,
        "scan": scan_dir.name,
        "role": role,
        "selection": f"top {TOP_N_PER_SESSION} exploratory all-valid-frame MVL candidates within session",
        "candidate_figure_ids": [r["figure_id"] for r in rows],
        "final_hd_classification": False,
    }
    (SESSION_DIR / f"{gallery_stem}.json").write_text(json.dumps(gallery_meta, indent=2) + "\n", encoding="utf-8")
    (SESSION_DIR / f"{gallery_stem}.md").write_text(
        f"# {gallery_stem}\n\n"
        f"This gallery shows the top {TOP_N_PER_SESSION} exploratory MVL candidates in `{scan_dir.name}` ({subject}, {role}). "
        "It is intended for visual browsing and appendix preparation, not final HD classification. "
        "Each row combines the corrected arena trajectory with high-amplitude peaks in the deconvolved calcium-activity trace and an occupancy-normalized amplitude tuning curve. "
        "Marker area encodes within-cell relative deconvolved-activity amplitude after 5th–95th percentile normalization and square-root compression; marker color encodes instantaneous head direction. "
        "No 3 cm/s speed filter was applied because pixel-to-cm calibration is not stored. See the individual cell JSON/MD files for exact values and limitations.\n",
        encoding="utf-8",
    )
    return rows


def main() -> None:
    scan_dirs = sorted(p.parent.parent for p in DATA_ROOT.rglob("arrays/neural.h5"))
    all_rows = []
    for scan_dir in scan_dirs:
        print(f"Processing {scan_dir.name}")
        all_rows.extend(process_session(scan_dir))
    flat = pd.DataFrame([{k: v for k, v in r.items() if not isinstance(v, dict)} for r in all_rows])
    flat.to_csv(TABLE_DIR / "hd_candidate_gallery_summary.csv", index=False)
    manifest = {
        "gallery_id": "corrected_hd_candidate_gallery",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_root": str(DATA_ROOT),
        "n_sessions": len(scan_dirs),
        "top_n_per_session": TOP_N_PER_SESSION,
        "n_individual_figures": len(all_rows),
        "exploratory_not_final_classification": True,
        "source_logic": [
            r"C:\Users\mini2\Documents\gRSC_Navigator\3_bundle\PickleBuilderGen3.ipynb",
            r"C:\Users\mini2\Documents\gRSC_Navigator\5_analysis\cell_explorer\notebooks\SpatialTuningExplorerGen2.ipynb",
        ],
        "candidates": all_rows,
    }
    (OUT_ROOT / "gallery_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(all_rows)} cell figures across {len(scan_dirs)} sessions")


if __name__ == "__main__":
    main()
