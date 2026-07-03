"""Show whether HD tuning strength is higher during goal navigation."""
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

C_SEARCH = "#7f00ff"
C_GOAL = "#00a676"
C_GRAY_LINE = "#BBBBBB"


def main() -> None:
    csv_path = OUTDIR / "fig_hd4_epoch_cells.csv"
    df = pd.read_csv(csv_path)
    scans = sorted(df["scan"].unique())
    infos = {scan: session_metadata(scan) for scan in scans}
    order = sorted(scans, key=lambda scan: (infos[scan]["subject"], infos[scan]["date"]))

    session_rows = []
    for scan in order:
        sub = df[df["scan"] == scan]
        search = sub["mvl_a"].to_numpy(float)
        goal = sub["mvl_b"].to_numpy(float)
        session_rows.append({
            **infos[scan],
            "n_cell_session_observations": int(len(sub)),
            "search_median_mvl": float(np.nanmedian(search)),
            "goal_navigation_median_mvl": float(np.nanmedian(goal)),
            "search_q25_mvl": float(np.nanquantile(search, 0.25)),
            "search_q75_mvl": float(np.nanquantile(search, 0.75)),
            "goal_navigation_q25_mvl": float(np.nanquantile(goal, 0.25)),
            "goal_navigation_q75_mvl": float(np.nanquantile(goal, 0.75)),
            "median_delta_goal_minus_search_mvl": float(np.nanmedian(goal - search)),
        })
    sess_df = pd.DataFrame(session_rows)
    sess_df.to_csv(OUTDIR / "fig_hd10_goal_navigation_mvl_enrichment_session_medians.csv", index=False)

    search_overall = float(sess_df["search_median_mvl"].median())
    goal_overall = float(sess_df["goal_navigation_median_mvl"].median())
    n_goal_higher = int((sess_df["goal_navigation_median_mvl"] > sess_df["search_median_mvl"]).sum())

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    for _, row in sess_df.iterrows():
        y = [row["search_median_mvl"], row["goal_navigation_median_mvl"]]
        ax.plot([0, 1], y, color=C_GRAY_LINE, lw=LW, zorder=1)
        ax.scatter([0], [y[0]], s=55, color=C_SEARCH, edgecolors="white", linewidths=0.7, zorder=3)
        ax.scatter([1], [y[1]], s=55, color=C_GOAL, edgecolors="white", linewidths=0.7, zorder=3)

    ax.hlines(search_overall, -0.16, 0.16, color=C_SEARCH, lw=LW_THICK, zorder=4)
    ax.hlines(goal_overall, 0.84, 1.16, color=C_GOAL, lw=LW_THICK, zorder=4)
    ax.text(0.5, 0.92, f"goal higher in {n_goal_higher}/{len(sess_df)} sessions", ha="center", va="top", fontsize=CFG["style"]["fontsize_small"])
    ax.set_xlim(-0.35, 1.35)
    ax.set_ylim(0, 1.0)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["pre-trigger\nsearch", "goal\nnavigation"])
    ax.set_ylabel("epoch mvl")
    ax.set_title("goal-navigation mvl gain", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)
    fig.subplots_adjust(left=0.24, right=0.98, bottom=0.22, top=0.88)

    stem = "fig_hd10_goal_navigation_mvl_enrichment"
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_source": str(csv_path),
        "question": "is occupancy-normalized HD tuning strength higher during goal navigation than pre-trigger search?",
        "point_unit": "session median of cell-session observations",
        "n_sessions": int(len(sess_df)),
        "n_cell_session_observations": int(len(df)),
        "median_of_session_medians": {
            "search_mvl": search_overall,
            "goal_navigation_mvl": goal_overall,
            "goal_minus_search_mvl": float(goal_overall - search_overall),
        },
        "n_sessions_goal_navigation_higher_than_search": n_goal_higher,
        "sessions": session_rows,
        "interpretation": "Higher MVL means stronger directional tuning in that behavioral epoch; connected lines show paired session medians.",
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = f"""# fig_hd10_goal_navigation_mvl_enrichment

This panel directly tests whether occupancy-normalized HD tuning strength is higher during goal navigation than during pre-trigger search.

Each point is a session median across the same exploratory MVL-selected cell-session observations used for the epoch panel. Gray lines connect paired search and goal-navigation medians from the same session. Thick colored bars mark the median of session medians.

Median of session medians:
- pre-trigger search MVL: {search_overall:.3f}
- goal-navigation MVL: {goal_overall:.3f}
- goal higher in {n_goal_higher}/{len(sess_df)} sessions
"""
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
