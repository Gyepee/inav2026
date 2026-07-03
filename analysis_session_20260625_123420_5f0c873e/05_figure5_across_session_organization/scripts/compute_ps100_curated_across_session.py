"""Compute ps100 curated pairwise CellReg/HD summaries for Figure 5."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import h5py
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
GROUP_DIR = HERE.parent
PROJECT = GROUP_DIR.parents[1]
CELLREG_ROOT = PROJECT / "cellreg" / "CellRegPrepV2_Curated_ps100"
FIG3_SCRIPTS = PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "scripts"
sys.path.insert(0, str(FIG3_SCRIPTS))

from make_hd_poster_figures import load_session, scan_dir_for  # noqa: E402
from make_hd_candidate_gallery import tuning_metrics, MVL_THRESHOLD  # noqa: E402

P_SAME_THRESHOLD = 0.95
DATA_QUALITY_EXCLUDED_SCANS = {
    "scan9FYB58IO": "ROS-2172 goal-4 learning; behavior ineligible and user-reported cable damage during imaging",
    "scan9FYBLF7K": "ROS-2172 goal-4 recall; entire affected goal-4 cycle excluded",
}


def wrap180(value: float) -> float:
    return float((value + 180.0) % 360.0 - 180.0)


def circular_summary(values: np.ndarray) -> tuple[float, float]:
    z = np.mean(np.exp(1j * np.deg2rad(values)))
    return float(np.degrees(np.angle(z))), float(np.abs(z))


def load_cellreg(result: Path) -> tuple[np.ndarray, np.ndarray]:
    with h5py.File(result, "r") as h5:
        struct = h5["cell_registered_struct"]
        index_map = np.asarray(struct["cell_to_index_map"], int).T
        refs = struct["p_same_registered_pairs"]
        p_same = np.full(len(index_map), np.nan)
        for row in range(len(index_map)):
            ref = refs[0, row]
            if ref:
                matrix = np.asarray(h5[ref], float)
                if matrix.shape == (2, 2):
                    p_same[row] = matrix[0, 1]
    return index_map, p_same


def session_maps(pair_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    files1 = sorted((pair_dir / "suite2p_meta").glob("cell_idx__01*.npy"))
    files2 = sorted((pair_dir / "suite2p_meta").glob("cell_idx__02*.npy"))
    if len(files1) != 1 or len(files2) != 1:
        raise RuntimeError(f"Expected one curated cell_idx file per session: {pair_dir}")
    return np.load(files1[0]).astype(int), np.load(files2[0]).astype(int)


SESSION_CACHE: dict[str, tuple[dict, list[dict]]] = {}


def session_metrics(scan: str) -> tuple[dict, list[dict]]:
    if scan not in SESSION_CACHE:
        session = load_session(scan_dir_for(scan))
        metrics = [
            tuning_metrics(session["hd"], session["spike_rate"][:, roi], session["dt"])
            for roi in range(session["spike_rate"].shape[1])
        ]
        SESSION_CACHE[scan] = session, metrics
    return SESSION_CACHE[scan]


def summarize(rows: list[dict], high_confidence_only: bool) -> dict:
    selected = [
        row for row in rows
        if row["exploratory_hd_both"]
        and np.isfinite(row["delta_pd_deg"])
        and (row["high_confidence_p_same"] if high_confidence_only else True)
    ]
    if len(selected) >= 2:
        delta = np.array([row["delta_pd_deg"] for row in selected], float)
        mean_rotation, resultant = circular_summary(delta)
        median_abs = float(np.median(np.abs(delta)))
    else:
        mean_rotation = resultant = median_abs = np.nan
    return {
        "n": len(selected),
        "circular_mean_delta_pd_deg": mean_rotation,
        "resultant_R": resultant,
        "median_abs_delta_pd_deg": median_abs,
    }


def main() -> None:
    pair_rows: list[dict] = []
    cell_rows: list[dict] = []
    excluded_pairs: list[dict] = []

    for pair_dir in sorted(path for path in CELLREG_ROOT.iterdir() if path.is_dir()):
        info_path = pair_dir / "batch_info.json"
        if not info_path.exists():
            continue
        info = json.loads(info_path.read_text(encoding="utf-8"))
        if int(info["n_sessions"]) != 2:
            continue
        result_files = sorted(pair_dir.rglob("cellRegistered_*.mat"))
        if not result_files:
            continue

        sessions = info["sessions"]
        scan1, scan2 = sessions[0]["scan_id"], sessions[1]["scan_id"]
        subject = sessions[0]["subject"]
        pair_type = info["pair_type"]
        affected = sorted({scan1, scan2} & set(DATA_QUALITY_EXCLUDED_SCANS))
        if affected:
            excluded_pairs.append({
                "pair_label": info["batch_label"],
                "affected_scans": affected,
                "reasons": {scan: DATA_QUALITY_EXCLUDED_SCANS[scan] for scan in affected},
            })
            continue
        manifest = pd.read_csv(pair_dir / "manifest.tsv", sep="\t")
        curation_status_1 = str(manifest.iloc[0]["curation_status"])
        curation_status_2 = str(manifest.iloc[1]["curation_status"])
        index_map, p_same = load_cellreg(result_files[-1])
        cell_idx1, cell_idx2 = session_maps(pair_dir)
        session1, metrics1 = session_metrics(scan1)
        session2, metrics2 = session_metrics(scan2)

        matched_rows = np.flatnonzero((index_map[:, 0] > 0) & (index_map[:, 1] > 0))
        current_rows: list[dict] = []
        for registered_row in matched_rows:
            filtered1 = int(index_map[registered_row, 0] - 1)
            filtered2 = int(index_map[registered_row, 1] - 1)
            roi1 = int(cell_idx1[filtered1])
            roi2 = int(cell_idx2[filtered2])
            if roi1 >= len(metrics1) or roi2 >= len(metrics2):
                raise IndexError(f"Mapped ROI outside aligned neural matrix: {pair_dir}")
            m1, m2 = metrics1[roi1], metrics2[roi2]
            hd1 = bool(np.isfinite(m1["mvl"]) and m1["mvl"] >= MVL_THRESHOLD)
            hd2 = bool(np.isfinite(m2["mvl"]) and m2["mvl"] >= MVL_THRESHOLD)
            delta = wrap180(m2["pd_deg"] - m1["pd_deg"]) if np.isfinite(m1["pd_deg"]) and np.isfinite(m2["pd_deg"]) else np.nan
            row = {
                "subject": subject,
                "pair_label": info["batch_label"],
                "pair_type": pair_type,
                "scan_1": scan1,
                "scan_2": scan2,
                "cellreg_registered_row": int(registered_row),
                "filtered_index_1": filtered1,
                "filtered_index_2": filtered2,
                "original_roi_1": roi1,
                "original_roi_2": roi2,
                "cell_name_1": session1["names"][roi1],
                "cell_name_2": session2["names"][roi2],
                "p_same": float(p_same[registered_row]),
                "high_confidence_p_same": bool(np.isfinite(p_same[registered_row]) and p_same[registered_row] >= P_SAME_THRESHOLD),
                "mvl_1": m1["mvl"],
                "mvl_2": m2["mvl"],
                "pd_deg_1": m1["pd_deg"],
                "pd_deg_2": m2["pd_deg"],
                "n_valid_bins_1": m1["n_valid_bins"],
                "n_valid_bins_2": m2["n_valid_bins"],
                "exploratory_hd_1": hd1,
                "exploratory_hd_2": hd2,
                "exploratory_hd_either": hd1 or hd2,
                "exploratory_hd_both": hd1 and hd2,
                "delta_pd_deg": delta,
                "abs_delta_pd_deg": abs(delta) if np.isfinite(delta) else np.nan,
            }
            current_rows.append(row)
            cell_rows.append(row)

        all_summary = summarize(current_rows, high_confidence_only=False)
        p95_summary = summarize(current_rows, high_confidence_only=True)
        pair_rows.append({
            "subject": subject,
            "pair_label": info["batch_label"],
            "pair_type": pair_type,
            "pair_notes": info.get("pair_notes", ""),
            "scan_1": scan1,
            "scan_2": scan2,
            "curation_status_1": curation_status_1,
            "curation_status_2": curation_status_2,
            "all_sessions_curated": curation_status_1 == "curated" and curation_status_2 == "curated",
            "memory_interpretation_eligible": (
                "not_applicable" if pair_type != "lr"
                else True
            ),
            "n_curated_cells_1": len(cell_idx1),
            "n_curated_cells_2": len(cell_idx2),
            "n_pairwise_matched": len(current_rows),
            "n_p_same_ge_095": int(sum(row["high_confidence_p_same"] for row in current_rows)),
            "n_exploratory_hd_either": int(sum(row["exploratory_hd_either"] for row in current_rows)),
            "n_exploratory_hd_both": all_summary["n"],
            "mean_delta_pd_all_deg": all_summary["circular_mean_delta_pd_deg"],
            "resultant_R_all": all_summary["resultant_R"],
            "median_abs_delta_pd_all_deg": all_summary["median_abs_delta_pd_deg"],
            "n_exploratory_hd_both_p095": p95_summary["n"],
            "mean_delta_pd_p095_deg": p95_summary["circular_mean_delta_pd_deg"],
            "resultant_R_p095": p95_summary["resultant_R"],
            "median_abs_delta_pd_p095_deg": p95_summary["median_abs_delta_pd_deg"],
            "cellreg_result": str(result_files[-1]),
        })

    pairs = pd.DataFrame(pair_rows)
    cells = pd.DataFrame(cell_rows)
    pairs.to_csv(GROUP_DIR / "ps100_curated_pair_summary.csv", index=False)
    cells.to_csv(GROUP_DIR / "ps100_curated_per_cell.csv", index=False)
    payload = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "aligned_data": str(PROJECT / "aligned_datasets_ps100"),
        "cellreg_root": str(CELLREG_ROOT),
        "critical_mapping": "CellReg 1-based curated position -> cell_idx.npy -> full aligned ps100 ROI index",
        "mvl_threshold": MVL_THRESHOLD,
        "p_same_sensitivity_threshold": P_SAME_THRESHOLD,
        "n_pairwise_results": len(pairs),
        "data_quality_excluded_scans": DATA_QUALITY_EXCLUDED_SCANS,
        "excluded_pairs": excluded_pairs,
        "limitations": [
            "MVL-only exploratory HD definition",
            "No calibrated speed gate or shuffle validation",
            "Pairwise rows are nested within session pairs",
        ],
    }
    (GROUP_DIR / "ps100_curated_analysis_summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(pairs.to_string(index=False))


if __name__ == "__main__":
    main()
