"""Build compact behavioral-epoch QC panels matching the HD7 panel size."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import CFG, MVL_THRESHOLD, FS, LW
from make_hd_poster_figures import OUTDIR, session_metadata

C_BLUE = "#0072b2"
C_ORANGE = "#e06c00"
C_MVL = "#6f6f6f"
C_GRAY_REF = "#DDDDDD"
ROLE_COLORS = {"learning": C_BLUE, "recall": C_ORANGE}


def save_panel(fig: plt.Figure, stem: str, payload: dict, md: str) -> None:
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)
    payload = {
        **payload,
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")


def style_compact_axis(ax: plt.Axes) -> None:
    ax.spines[["top", "right"]].set_visible(False)


def make_epoch_mvl_qc(df: pd.DataFrame, csv_path: Path) -> None:
    x = df["mvl_a"].to_numpy(float)
    y = df["mvl_b"].to_numpy(float)
    lim = float(max(0.6, np.nanmax([x, y]) * 1.08))

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    ax.scatter(x, y, s=22, color=C_MVL, alpha=0.45, edgecolors="white", linewidths=0.4)
    ax.plot([0, lim], [0, lim], color=C_GRAY_REF, lw=LW, ls="--")
    ax.axvline(MVL_THRESHOLD, color=C_GRAY_REF, lw=1.0, ls="--")
    ax.axhline(MVL_THRESHOLD, color=C_GRAY_REF, lw=1.0, ls="--")
    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("search mvl")
    ax.set_ylabel("goal-nav mvl")
    ax.set_title("epoch tuning-strength qc", fontsize=FS)
    style_compact_axis(ax)
    fig.subplots_adjust(left=0.22, right=0.96, bottom=0.18, top=0.90)

    stem = "fig_hd8_epoch_mvl_qc"
    payload = {
        "data_source": str(csv_path),
        "point_unit": "cell-session observation",
        "n_cell_session_observations": int(len(df)),
        "mvl_threshold_reference": float(MVL_THRESHOLD),
        "median_search_mvl": float(np.nanmedian(x)),
        "median_goal_navigation_mvl": float(np.nanmedian(y)),
        "median_abs_delta_mvl": float(np.nanmedian(np.abs(x - y))),
        "display_color": C_MVL,
        "interpretation": "A companion to split-half MVL QC, testing whether tuning strength is retained across behavioral epochs.",
    }
    md = f"""# fig_hd8_epoch_mvl_qc

This compact QC panel compares occupancy-normalized MVL between search and goal-navigation frames.

Each point is one cell-session observation from the same inclusion set as the within-session stability panel. The diagonal marks equal search and goal-navigation MVL. Dashed threshold lines mark MVL >= {MVL_THRESHOLD:.2f} as a reference only because inclusion used full-session MVL.
"""
    save_panel(fig, stem, payload, md)


def make_epoch_pd_coverage_qc(df: pd.DataFrame, csv_path: Path) -> None:
    infos = {scan: session_metadata(scan) for scan in sorted(df["scan"].unique())}
    colors = df["scan"].map(lambda scan: ROLE_COLORS[infos[scan]["role"]]).to_numpy()
    min_valid_bins = df[["valid_bins_a", "valid_bins_b"]].min(axis=1).to_numpy(float)
    y = df["abs_delta_pd_deg"].to_numpy(float)
    rng = np.random.default_rng(20260625)
    x = np.clip(min_valid_bins + rng.uniform(-0.28, 0.28, len(min_valid_bins)), 0, 60)

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    ax.scatter(x, y, s=22, c=colors, alpha=0.52, edgecolors="white", linewidths=0.4)
    ax.axhline(90, color=C_GRAY_REF, lw=LW, ls="--")
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 180)
    ax.set_xlabel("min valid bins (of 60)")
    ax.set_ylabel("search-goal pd diff")
    ax.set_title("epoch pd vs coverage", fontsize=FS)
    ax.scatter([], [], s=28, color=C_BLUE, alpha=0.65, label="Learning")
    ax.scatter([], [], s=28, color=C_ORANGE, alpha=0.65, label="Recall")
    ax.plot([], [], color=C_GRAY_REF, lw=LW, ls="--", label="90 deg")
    ax.legend(frameon=False, loc="upper left", fontsize=9, handlelength=1.5, borderpad=0.2, labelspacing=0.35)
    style_compact_axis(ax)
    fig.subplots_adjust(left=0.22, right=0.96, bottom=0.18, top=0.90)

    stem = "fig_hd9_epoch_pd_coverage_qc"
    payload = {
        "data_source": str(csv_path),
        "point_unit": "cell-session observation",
        "n_cell_session_observations": int(len(df)),
        "x_axis": "minimum of search and goal-navigation valid angular bins out of 60",
        "role_colors": ROLE_COLORS,
        "median_abs_delta_pd_deg": float(np.nanmedian(y)),
        "median_min_valid_bins": float(np.nanmedian(min_valid_bins)),
        "n_observations_above_90_deg": int(np.sum(y > 90)),
        "interpretation": "Large search-goal PD differences are shown against epoch angular coverage, helping distinguish true epoch-specific remapping from lower-coverage instability.",
    }
    md = """# fig_hd9_epoch_pd_coverage_qc

This compact QC panel asks whether large search-versus-goal-navigation PD differences cluster in observations with weaker behavioral-epoch angular coverage.

Each point is one cell-session observation. The x-axis is the smaller of the two valid-bin counts for search and goal-navigation tuning curves, out of 60 angular bins. Colors encode whether the source session was learning or recall.
"""
    save_panel(fig, stem, payload, md)


def main() -> None:
    csv_path = OUTDIR / "fig_hd4_epoch_cells.csv"
    df = pd.read_csv(csv_path)
    make_epoch_mvl_qc(df, csv_path)
    make_epoch_pd_coverage_qc(df, csv_path)
    print("Saved fig_hd8_epoch_mvl_qc and fig_hd9_epoch_pd_coverage_qc")


if __name__ == "__main__":
    main()
