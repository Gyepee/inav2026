"""Show search and goal-navigation MVL distributions with violin + box plots."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from make_hd_candidate_gallery import CFG, FS, LW
from make_hd_poster_figures import OUTDIR

C_SEARCH = "#7f00ff"
C_GOAL = "#00a676"
C_GRAY_REF = "#DDDDDD"


def paired_sign_flip_pvalue(delta: np.ndarray, n_perm: int = 20000) -> float:
    rng = np.random.default_rng(20260625)
    delta = delta[np.isfinite(delta)]
    observed = abs(float(np.mean(delta)))
    signs = rng.choice([-1.0, 1.0], size=(n_perm, len(delta)))
    null = np.abs((signs * delta).mean(axis=1))
    return float((np.sum(null >= observed) + 1) / (n_perm + 1))


def main() -> None:
    csv_path = OUTDIR / "fig_hd4_epoch_cells.csv"
    df = pd.read_csv(csv_path)
    search = df["mvl_a"].to_numpy(float)
    goal = df["mvl_b"].to_numpy(float)
    delta = goal - search

    fig, ax = plt.subplots(figsize=(3.8, 3.8))
    parts = ax.violinplot([search, goal], positions=[0, 1], widths=0.62, showmeans=False, showmedians=False, showextrema=False)
    for body, color in zip(parts["bodies"], [C_SEARCH, C_GOAL]):
        body.set_facecolor(color)
        body.set_edgecolor("none")
        body.set_alpha(0.28)

    box = ax.boxplot(
        [search, goal],
        positions=[0, 1],
        widths=0.26,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "black", "linewidth": 2.0},
        boxprops={"facecolor": "white", "edgecolor": "black", "linewidth": 1.4},
        whiskerprops={"color": "black", "linewidth": 1.2},
        capprops={"color": "black", "linewidth": 1.2},
    )
    for patch, color in zip(box["boxes"], [C_SEARCH, C_GOAL]):
        patch.set_facecolor(color)
        patch.set_alpha(0.45)

    rng = np.random.default_rng(20260625)
    idx = rng.choice(len(df), size=min(140, len(df)), replace=False)
    for i in idx:
        ax.plot([0, 1], [search[i], goal[i]], color="#BBBBBB", alpha=0.14, lw=0.6, zorder=0)

    search_med = float(np.nanmedian(search))
    goal_med = float(np.nanmedian(goal))
    p_perm = paired_sign_flip_pvalue(delta)
    n_goal_higher = int(np.sum(delta > 0))
    ax.text(0.5, 0.94, f"median gain {goal_med - search_med:.3f}", ha="center", va="top", fontsize=CFG["style"]["fontsize_small"])
    ax.axhline(0.3, color=C_GRAY_REF, lw=LW, ls="--", zorder=0)
    ax.set_xlim(-0.55, 1.55)
    ax.set_ylim(0, 1.0)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["search", "goal-nav"])
    ax.set_ylabel("epoch mvl")
    ax.set_title("mvl distribution shift", fontsize=FS)
    ax.spines[["top", "right"]].set_visible(False)
    fig.subplots_adjust(left=0.24, right=0.98, bottom=0.18, top=0.88)

    stem = "fig_hd12_epoch_mvl_violin"
    fig.savefig(OUTDIR / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(OUTDIR / f"{stem}.png", dpi=int(CFG["style"]["figure_dpi"]), bbox_inches="tight")
    plt.close(fig)

    payload = {
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "generated_by": str(Path(__file__).resolve()),
        "data_source": str(csv_path),
        "point_unit": "cell-session observation; paired within observation and nested within sessions/subjects",
        "n_cell_session_observations": int(len(df)),
        "search_mvl": {
            "median": search_med,
            "q25": float(np.nanquantile(search, 0.25)),
            "q75": float(np.nanquantile(search, 0.75)),
        },
        "goal_navigation_mvl": {
            "median": goal_med,
            "q25": float(np.nanquantile(goal, 0.25)),
            "q75": float(np.nanquantile(goal, 0.75)),
        },
        "paired_delta_goal_minus_search_mvl": {
            "median": float(np.nanmedian(delta)),
            "mean": float(np.nanmean(delta)),
            "q25": float(np.nanquantile(delta, 0.25)),
            "q75": float(np.nanquantile(delta, 0.75)),
            "n_goal_higher": n_goal_higher,
            "fraction_goal_higher": float(np.mean(delta > 0)),
            "paired_sign_flip_p_value_mean_delta": p_perm,
        },
        "display_note": "The p-value treats cell-session observations as paired but does not model nesting; use as descriptive QC, not the final inferential test.",
    }
    (OUTDIR / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    md = f"""# fig_hd12_epoch_mvl_violin

This panel shows the distribution shift in occupancy-normalized MVL from pre-trigger search to goal navigation.

Each distribution contains the same {len(df)} paired cell-session observations used in the epoch MVL analysis. Violin width shows the distribution, and the internal box marks median and IQR. Faint gray lines show a random subset of paired observations for visual continuity.

Summary:
- search median MVL: {search_med:.3f}
- goal-navigation median MVL: {goal_med:.3f}
- paired median gain: {np.nanmedian(delta):.3f}
- goal-navigation higher in {n_goal_higher}/{len(df)} observations ({np.mean(delta > 0) * 100:.1f}%)
"""
    (OUTDIR / f"{stem}.md").write_text(md, encoding="utf-8")
    print(f"Saved {stem}")


if __name__ == "__main__":
    main()
