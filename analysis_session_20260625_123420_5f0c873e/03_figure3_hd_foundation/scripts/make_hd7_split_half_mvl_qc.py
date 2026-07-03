"""Build a compact split-half MVL consistency QC panel."""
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
from make_hd_poster_figures import OUTDIR

C_MVL = "#6f6f6f"
C_GRAY_REF = "#DDDDDD"


def main() -> None:
    csv_path = OUTDIR / "fig_hd4_split_half_cells.csv"
    df = pd.read_csv(csv_path)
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
    ax.set_xlabel("first-half mvl")
    ax.set_ylabel("second-half mvl")
    ax.set_title("split-half tuning-strength qc", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)
    fig.subplots_adjust(left=0.22, right=0.96, bottom=0.18, top=0.90)

    stem = "fig_hd7_split_half_mvl_qc"
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_source": str(csv_path),
        "point_unit": "cell-session observation",
        "n_cell_session_observations": int(len(df)),
        "mvl_threshold_reference": float(MVL_THRESHOLD),
        "median_first_half_mvl": float(np.nanmedian(x)),
        "median_second_half_mvl": float(np.nanmedian(y)),
        "median_abs_delta_mvl": float(np.nanmedian(np.abs(x - y))),
        "display_color": C_MVL,
        "interpretation": "MVL is a tuning-strength QC measure; PD split-half consistency remains the primary stability metric.",
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = f"""# fig_hd7_split_half_mvl_qc

This compact QC panel checks whether tuning strength is retained across session halves.

Each point is one cell-session observation from the same inclusion set as the PD stability panel. The diagonal marks equal first-half and second-half MVL. The dashed threshold lines mark MVL >= {MVL_THRESHOLD:.2f}, shown as a reference only because inclusion used full-session MVL.
"""
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
