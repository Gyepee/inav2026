"""Show cell-session level MVL gain during goal navigation."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import CFG, FS, LW, LW_THICK
from make_hd_poster_figures import OUTDIR, session_metadata

C_BLUE = "#0072b2"
C_ORANGE = "#e06c00"
C_GRAY_REF = "#DDDDDD"
ROLE_COLORS = {"learning": C_BLUE, "recall": C_ORANGE}


def main() -> None:
    csv_path = OUTDIR / "fig_hd4_epoch_cells.csv"
    df = pd.read_csv(csv_path)
    infos = {scan: session_metadata(scan) for scan in sorted(df["scan"].unique())}
    roles = df["scan"].map(lambda scan: infos[scan]["role"])
    colors = roles.map(ROLE_COLORS).to_numpy()
    delta = (df["mvl_b"] - df["mvl_a"]).to_numpy(float)

    rng = np.random.default_rng(20260625)
    x = rng.uniform(-0.18, 0.18, len(delta))
    session_rows = []

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    ax.scatter(x, delta, s=20, c=colors, alpha=0.45, edgecolors="white", linewidths=0.35, zorder=2)
    ax.axhline(0, color=C_GRAY_REF, lw=LW, ls="--", zorder=1)
    median_delta = float(np.nanmedian(delta))
    q25, q75 = np.nanquantile(delta, [0.25, 0.75])
    ax.vlines(0.34, q25, q75, color="black", lw=LW_THICK, zorder=3)
    ax.scatter([0.34], [median_delta], s=90, marker="D", color="black", edgecolors="white", linewidths=0.8, zorder=4)

    for i, scan in enumerate(sorted(df["scan"].unique())):
        sub = df[df["scan"] == scan]
        sub_delta = (sub["mvl_b"] - sub["mvl_a"]).to_numpy(float)
        med = float(np.nanmedian(sub_delta))
        session_rows.append({
            **infos[scan],
            "n_cell_session_observations": int(len(sub)),
            "median_goal_minus_search_mvl": med,
            "fraction_goal_higher": float(np.mean(sub_delta > 0)),
        })

    n_goal_higher = int(np.sum(delta > 0))
    frac_goal_higher = float(np.mean(delta > 0))
    ax.text(0, 0.46, f"goal > search\n{n_goal_higher}/{len(delta)} cells", ha="center", va="top", fontsize=CFG["style"]["fontsize_small"])
    ax.scatter([], [], s=28, color=C_BLUE, alpha=0.65, label="Learning")
    ax.scatter([], [], s=28, color=C_ORANGE, alpha=0.65, label="Recall")
    ax.scatter([], [], s=70, marker="D", color="black", label="median; bar = iqr")
    ax.legend(frameon=False, loc="lower left", fontsize=9, handlelength=1.2, borderpad=0.2, labelspacing=0.35)
    ax.set_xlim(-0.38, 0.52)
    ax.set_ylim(-0.55, 0.55)
    ax.set_xticks([])
    ax.set_ylabel("goal-nav mvl - search mvl")
    ax.set_title("cell-level mvl gain", fontsize=FS)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    fig.subplots_adjust(left=0.27, right=0.98, bottom=0.10, top=0.88)

    stem = "fig_hd11_cell_epoch_mvl_delta"
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_source": str(csv_path),
        "point_unit": "cell-session observation; cells are nested within sessions and subjects",
        "n_cell_session_observations": int(len(df)),
        "median_goal_minus_search_mvl": median_delta,
        "iqr_goal_minus_search_mvl": [float(q25), float(q75)],
        "n_goal_navigation_mvl_higher_than_search": n_goal_higher,
        "fraction_goal_navigation_mvl_higher_than_search": frac_goal_higher,
        "role_colors": ROLE_COLORS,
        "sessions": session_rows,
        "interpretation": "Positive values indicate stronger occupancy-normalized directional tuning during goal navigation than during pre-trigger search.",
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = f"""# fig_hd11_cell_epoch_mvl_delta

This panel shows the cell-session level distribution of goal-navigation MVL gain.

Each point is one exploratory MVL-selected cell-session observation. Positive values mean stronger occupancy-normalized directional tuning during goal navigation than during pre-trigger search. The black diamond is the pooled cell-session median and the vertical bar is the IQR; observations remain nested within sessions and subjects.

Summary:
- median goal-navigation minus search MVL: {median_delta:.3f}
- IQR: {q25:.3f} to {q75:.3f}
- goal-navigation MVL higher than search: {n_goal_higher}/{len(delta)} cell-session observations ({frac_goal_higher * 100:.1f}%)
"""
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
