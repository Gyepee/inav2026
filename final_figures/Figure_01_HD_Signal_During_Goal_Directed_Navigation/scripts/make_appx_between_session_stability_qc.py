"""Create appendix QC figures for between-session PD and MVL stability."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D


PROJECT = Path(__file__).resolve().parents[3]
FIG_ROOT = PROJECT / "final_figures" / "Figure_01_HD_Signal_During_Goal_Directed_Navigation"
MVL_DIR = FIG_ROOT / "support_between_session_mvl_stability"
PD_DIR = FIG_ROOT / "support_between_session_pd_stability"

MVL_JSON = MVL_DIR / "fig_hd14_between_session_mvl_stability_summary.json"
MVL_CSV = MVL_DIR / "fig_hd14_between_session_mvl_stability_summary_cells.csv"
PD_JSON = PD_DIR / "fig_hd13_between_session_stability_summary.json"
PD_CSV = PD_DIR / "fig_hd13_between_session_stability_summary_cells.csv"

SPLIT_CSV = MVL_DIR / "appendix_source_data" / "fig_hd4_split_half_cells.csv"
PER_CELL_CSV = MVL_DIR / "appendix_source_data" / "ps100_curated_per_cell.csv"
PAIR_SUMMARY_CSV = MVL_DIR / "appendix_source_data" / "ps100_curated_pair_summary.csv"

FS = 10
FS_TITLE = 13
LW = 1.2
LW_THICK = 2.0
MVL_THRESHOLD = 0.30
P_SAME_THRESHOLD = 0.95
COLORS = {"lr": "#6f6f6f", "ll": "#0072B2", "rr": "#e06c00"}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
    "font.size": FS,
    "axes.titlesize": FS_TITLE,
    "axes.labelsize": FS,
    "xtick.labelsize": FS - 1,
    "ytick.labelsize": FS - 1,
    "legend.fontsize": FS - 1,
    "svg.fonttype": "none",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def signed_circular_delta_deg(pd1: np.ndarray, pd2: np.ndarray) -> np.ndarray:
    return ((pd2 - pd1 + 180.0) % 360.0) - 180.0


def abs_circular_delta_deg(pd1: np.ndarray, pd2: np.ndarray) -> np.ndarray:
    return np.abs(signed_circular_delta_deg(pd1, pd2))


def summarize(values: np.ndarray) -> dict:
    values = np.asarray(values, float)
    values = values[np.isfinite(values)]
    q25, med, q75 = np.quantile(values, [0.25, 0.50, 0.75])
    return {"n": int(len(values)), "median": float(med), "q25": float(q25), "q75": float(q75)}


def pair_short_label(pair: dict) -> str:
    if pair["goal_port_1"] == pair["goal_port_2"]:
        goal = f"g{pair['goal_port_1']}"
    else:
        goal = f"g{pair['goal_port_1']}-g{pair['goal_port_2']}"
    return f"{pair['subject'].replace('ROS-', 'R')}\n{goal} {pair['pair_type'].upper()}"


def draw_pipeline(ax, title: str, boxes: list[str], note: str) -> None:
    ax.axis("off")
    ax.set_title(title, loc="left", weight="bold")
    xs = np.linspace(0.08, 0.92, len(boxes))
    for x, box in zip(xs, boxes):
        ax.text(x, 0.62, box, ha="center", va="center", fontsize=8.5, weight="bold",
                bbox={"boxstyle": "round,pad=0.28", "fc": "white", "ec": "#333333", "lw": 1.0})
    for x0, x1 in zip(xs[:-1], xs[1:]):
        ax.annotate("", xy=(x1 - 0.07, 0.62), xytext=(x0 + 0.07, 0.62), arrowprops={"arrowstyle": "->", "lw": 1.2})
    ax.text(0.03, 0.14, note, fontsize=9, color="#555555", va="top")


def draw_mvl_schematic(ax) -> None:
    theta = np.linspace(0, 2 * np.pi, 200)
    r = 0.45 + 0.35 * np.exp(2.1 * np.cos(theta - 0.8))
    r = r / np.max(r)
    ax.plot(np.r_[theta, theta[0]], np.r_[r, r[0]], color="#0072B2", lw=LW_THICK)
    ax.arrow(0, 0, 0.52 * np.cos(0.8), 0.52 * np.sin(0.8), width=0.01, color="#333333")
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("MVL = strength\nPD = angle", fontsize=9)


def draw_circular_schematic(ax) -> None:
    theta = np.linspace(0, 2 * np.pi, 240)
    ax.plot(theta, np.ones_like(theta), color="#BBBBBB", lw=LW)
    a1 = np.deg2rad(35)
    a2 = np.deg2rad(145)
    for a, color, label in [(a1, "#0072B2", "PD1"), (a2, "#e06c00", "PD2")]:
        ax.arrow(a, 0, 0, 0.88, width=0.018, color=color, length_includes_head=True)
        ax.text(a, 1.20, label, ha="center", fontsize=9, color=color)
    arc = np.linspace(a1, a2, 50)
    ax.plot(arc, np.full_like(arc, 0.65), color="#333333", lw=LW_THICK)
    ax.text(np.mean(arc), 0.48, "signed delta\nabs(delta)", ha="center", fontsize=8)
    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks([])
    ax.set_yticks([])


def draw_split_between(ax, split_values: np.ndarray, between_df: pd.DataFrame, value_col: str, y_label: str,
                       ref: float, ylim: tuple[float, float], title: str) -> None:
    rng = np.random.default_rng(20260703)
    ax.set_title(title, loc="left", weight="bold")
    ax.scatter(0 + rng.uniform(-0.18, 0.18, len(split_values)), split_values, s=13, color="#999999", alpha=0.35, linewidths=0)
    for i, (_pair, sub) in enumerate(between_df.groupby("pair_label"), start=1):
        color = COLORS.get(str(sub["pair_type"].iloc[0]), "#555555")
        y = sub[value_col].to_numpy(float)
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(y)), y, s=22, color=color, alpha=0.62, linewidths=0)
    med_split = np.nanmedian(split_values)
    ax.scatter(0, med_split, s=70, marker="D", color="black", edgecolors="white", zorder=4)
    pair_order = list(between_df.groupby("pair_label").groups)
    for i, pair in enumerate(pair_order, start=1):
        y = between_df.loc[between_df["pair_label"] == pair, value_col].to_numpy(float)
        q25, med, q75 = np.quantile(y, [0.25, 0.5, 0.75])
        ax.vlines(i, q25, q75, color="black", lw=LW_THICK, zorder=3)
        ax.scatter(i, med, s=70, marker="D", color="black", edgecolors="white", zorder=4)
    ax.axhline(ref, color="#555555", ls="--", lw=LW, label="split-half median of session medians")
    labels = ["split"] + [f"p{i}" for i in range(1, len(pair_order) + 1)]
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_ylabel(y_label)
    ax.set_ylim(*ylim)
    ax.spines[["top", "right"]].set_visible(False)


def draw_pair_summary_table(ax, pairs: list[dict], metric_key: str) -> list[dict]:
    ax.axis("off")
    ax.set_title("D  Pair summary", loc="left", weight="bold")
    rows = []
    for i, p in enumerate(pairs, start=1):
        rows.append({
            "pair": f"p{i}",
            "label": pair_short_label(p).replace("\n", " "),
            "days": p["days_apart"],
            "n": p["n_high_confidence_hd_matched_cells"],
            "median": p[metric_key],
            "iqr": f"{p[metric_key.replace('median', 'q25')]:.2f}-{p[metric_key.replace('median', 'q75')]:.2f}",
        })
    cell_text = [[r["pair"], r["label"], r["days"], r["n"], f"{r['median']:.3f}" if "mvl" in metric_key else f"{r['median']:.1f}", r["iqr"]] for r in rows]
    tbl = ax.table(cellText=cell_text, colLabels=["pair", "sessions", "days", "n", "median", "IQR"], cellLoc="center", colLoc="center", bbox=[0, 0, 1, 0.88])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.5)
    for (row, _col), cell in tbl.get_celld().items():
        cell.set_linewidth(0.5)
        cell.set_edgecolor("#CCCCCC")
        if row == 0:
            cell.set_facecolor("#F2F2F2")
            cell.set_text_props(weight="bold")
    return rows


def save_bundle(fig, outdir: Path, stem: str, payload: dict, md: str) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(outdir / f"{stem}.svg", bbox_inches="tight")
    fig.savefig(outdir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    payload.update({
        "figure_id": stem,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_script_path": str(Path(__file__).resolve()),
    })
    (outdir / f"{stem}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (outdir / f"{stem}.md").write_text(md, encoding="utf-8")


def make_mvl() -> None:
    meta = load_json(MVL_JSON)
    cells = pd.read_csv(MVL_CSV)
    per_cell = pd.read_csv(PER_CELL_CSV)
    split = pd.read_csv(SPLIT_CSV)
    split["abs_delta_mvl"] = np.abs(split["mvl_b"] - split["mvl_a"])
    pairs = meta["between_session"]["pairs"]
    split_ref = float(meta["split_half"]["median_of_session_medians_abs_delta_mvl"])

    fig = plt.figure(figsize=(18.5, 11.8))
    gs = fig.add_gridspec(4, 12, height_ratios=[0.95, 2.25, 1.55, 0.55], hspace=0.60, wspace=0.65)
    ax_a = fig.add_subplot(gs[0, 0:5])
    ax_mvl = fig.add_subplot(gs[0, 5:7], projection="polar")
    ax_b = fig.add_subplot(gs[0:2, 7:12])
    ax_c = fig.add_subplot(gs[1, 0:7])
    ax_d = fig.add_subplot(gs[2, 0:6])
    ax_e1 = fig.add_subplot(gs[2, 6:9])
    ax_e2 = fig.add_subplot(gs[2, 9:12])
    ax_caption = fig.add_subplot(gs[3, :])

    draw_pipeline(
        ax_a,
        "A  Inclusion and MVL",
        ["occupancy-normalized\nHD tuning", "MVL", "CellReg matched\nidentities", "P_same >= 0.95", "MVL >= 0.30\nin both"],
        "MVL summarizes tuning strength, not preferred direction. Between-session unit is a high-confidence matched identity.",
    )
    draw_mvl_schematic(ax_mvl)

    ax_b.set_title("B  Session 1 vs session 2 MVL", loc="left", weight="bold")
    for pair, sub in cells.groupby("pair_label"):
        ax_b.scatter(sub["mvl_1"], sub["mvl_2"], s=28, alpha=0.78, color=COLORS.get(sub["pair_type"].iloc[0], "#555555"), label=sub["pair_type"].iloc[0].upper())
    ax_b.plot([0, 0.85], [0, 0.85], color="#333333", lw=LW, label="identity")
    ax_b.axvline(MVL_THRESHOLD, color="#777777", ls="--", lw=LW)
    ax_b.axhline(MVL_THRESHOLD, color="#777777", ls="--", lw=LW)
    ax_b.set_xlabel("session 1 MVL")
    ax_b.set_ylabel("session 2 MVL")
    ax_b.set_xlim(0.25, 0.85)
    ax_b.set_ylim(0.25, 0.85)
    ax_b.set_aspect("equal", adjustable="box")
    ax_b.spines[["top", "right"]].set_visible(False)
    ax_b.text(0.04, 0.92, f"n={len(cells)}\nmedian |delta MVL|={np.nanmedian(cells['abs_delta_mvl']):.3f}", transform=ax_b.transAxes, fontsize=9)

    draw_split_between(ax_c, split["abs_delta_mvl"].to_numpy(float), cells, "abs_delta_mvl", "abs delta MVL", split_ref, (0, 0.55), "C  Split-half vs between-session")
    ax_c.legend(frameon=False, loc="upper right", fontsize=8)
    draw_pair_summary_table(ax_d, pairs, "median_abs_delta_mvl")

    thresholds = [0.25, 0.30, 0.35, 0.40]
    sens = []
    for thr in thresholds:
        inc = per_cell[(per_cell["high_confidence_p_same"].astype(bool)) & (per_cell["mvl_1"] >= thr) & (per_cell["mvl_2"] >= thr)].copy()
        inc["abs_delta_mvl"] = np.abs(inc["mvl_2"] - inc["mvl_1"])
        pair_meds = inc.groupby("pair_label")["abs_delta_mvl"].median()
        sens.append({"threshold": thr, "n": int(len(inc)), "median_of_pair_medians": float(pair_meds.median()) if len(pair_meds) else np.nan})
    ax_e1.set_title("E  Threshold sensitivity", loc="left", weight="bold")
    ax_e1.plot([s["threshold"] for s in sens], [s["median_of_pair_medians"] for s in sens], marker="o", color="#0072B2", lw=LW_THICK)
    for s in sens:
        ax_e1.text(s["threshold"], s["median_of_pair_medians"] + 0.012, f"n={s['n']}", ha="center", fontsize=8)
    ax_e1.axvline(0.30, color="#777777", ls="--", lw=LW)
    ax_e1.set_xlabel("MVL cutoff in both sessions")
    ax_e1.set_ylabel("median of pair medians")
    ax_e1.set_ylim(0, max(0.22, np.nanmax([s["median_of_pair_medians"] for s in sens]) + 0.05))
    ax_e1.spines[["top", "right"]].set_visible(False)

    outliers = cells.sort_values("abs_delta_mvl", ascending=False).head(6)
    ax_e2.axis("off")
    ax_e2.set_title("Largest MVL changes", loc="left", weight="bold")
    tbl = ax_e2.table(
        cellText=[[r["subject"], r["pair_type"], int(r["original_roi_1"]), int(r["original_roi_2"]), f"{r['mvl_1']:.2f}", f"{r['mvl_2']:.2f}", f"{r['abs_delta_mvl']:.2f}"] for _, r in outliers.iterrows()],
        colLabels=["subj", "type", "roi1", "roi2", "mvl1", "mvl2", "abs d"],
        cellLoc="center", colLoc="center", bbox=[0, 0, 1, 0.82],
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8)

    caption = (
        "A, MVL summarizes occupancy-normalized HD tuning strength and inclusion requires CellReg P_same >= 0.95 plus MVL >= 0.30 in both sessions. "
        "B, Session-1 versus session-2 MVL is shown relative to identity and threshold lines. "
        "C, Between-session MVL changes are compared with the split-half reference. "
        "D, Pair summaries show sample size, interval, and median abs delta MVL. "
        "E, Threshold and outlier checks assess dependence on the MVL cutoff."
    )
    ax_caption.axis("off")
    ax_caption.text(0.01, 0.55, caption, fontsize=9.2, va="center", wrap=True)
    fig.suptitle("Between-session MVL stability appendix", fontsize=18, y=0.985)
    fig.subplots_adjust(left=0.045, right=0.985, top=0.925, bottom=0.055)

    stem = "fig_appx_mvl_stability_threshold_qc"
    md = """# Between-session MVL stability threshold QC

This appendix explains the MVL-stability panel. MVL is the occupancy-normalized HD tuning-strength measure used for exploratory HD-like selection. Included between-session cells are high-confidence CellReg identities with `P_same >= 0.95` and `MVL >= 0.30` in both sessions.

Panels A-E show the inclusion rule, MVL scatter, split-half reference comparison, pair summary, and threshold/outlier sensitivity. Limitations remain exploratory MVL-only HD definition, no calibrated speed gate, no Rayleigh/time-shift-shuffle criterion, and nested observations.
"""
    save_bundle(fig, MVL_DIR, stem, {
        "source_figure_json_path": str(MVL_JSON.resolve()),
        "source_figure_csv_path": str(MVL_CSV.resolve()),
        "source_data_paths": {"split_half": str(SPLIT_CSV.resolve()), "per_cell": str(PER_CELL_CSV.resolve()), "pair_summary": str(PAIR_SUMMARY_CSV.resolve())},
        "inclusion_rule": "P_same >= 0.95 and MVL >= 0.30 in both sessions",
        "mvl_definition": "occupancy-normalized head-direction tuning strength",
        "split_half_reference_median_of_session_medians_abs_delta_mvl": split_ref,
        "pair_summary_values_shown": pairs,
        "threshold_sensitivity_values_attempted": sens,
        "outlier_table": outliers.to_dict(orient="records"),
        "bottom_caption_text": caption,
        "limitations": meta["limitations"],
    }, md)


def make_pd() -> None:
    meta = load_json(PD_JSON)
    cells = pd.read_csv(PD_CSV)
    split = pd.read_csv(SPLIT_CSV)
    pairs = meta["between_session"]["pairs"]
    split_ref = float(meta["split_half"]["median_of_session_medians_abs_delta_pd_deg"])
    cells["signed_delta_pd_deg_recomputed"] = signed_circular_delta_deg(cells["pd_deg_1"].to_numpy(float), cells["pd_deg_2"].to_numpy(float))
    cells["abs_delta_pd_deg_recomputed"] = abs_circular_delta_deg(cells["pd_deg_1"].to_numpy(float), cells["pd_deg_2"].to_numpy(float))

    fig = plt.figure(figsize=(18.5, 11.8))
    gs = fig.add_gridspec(4, 12, height_ratios=[0.95, 2.15, 1.65, 0.55], hspace=0.62, wspace=0.65)
    ax_a = fig.add_subplot(gs[0, 0:5])
    ax_circle = fig.add_subplot(gs[0, 5:7], projection="polar")
    ax_b = fig.add_subplot(gs[0:2, 7:12])
    ax_c = fig.add_subplot(gs[1, 0:7])
    ax_d = fig.add_subplot(gs[2, 0:6])
    ax_e1 = fig.add_subplot(gs[2, 6:9])
    ax_e2 = fig.add_subplot(gs[2, 9:12])
    ax_caption = fig.add_subplot(gs[3, :])

    draw_pipeline(
        ax_a,
        "A  Inclusion and circular PD",
        ["CellReg matched\nidentities", "P_same >= 0.95", "MVL >= 0.30\nin both", "signed circular\ndelta PD", "absolute\n|delta PD|"],
        "Signed delta = ((PD2 - PD1 + 180) mod 360) - 180; absolute delta is its magnitude.",
    )
    draw_circular_schematic(ax_circle)

    draw_split_between(ax_b, split["abs_delta_pd_deg"].to_numpy(float), cells, "abs_delta_pd_deg", "abs delta PD (deg)", split_ref, (0, 180), "B  Split-half vs between-session")
    ax_b.legend(frameon=False, loc="upper right", fontsize=8)

    ax_c.set_title("C  Signed circular delta by pair", loc="left", weight="bold")
    bins = np.linspace(-180, 180, 37)
    offsets = np.arange(len(pairs))
    for i, p in enumerate(pairs):
        sub = cells[cells["pair_label"] == p["pair_label"]]
        counts, edges = np.histogram(sub["signed_delta_pd_deg_recomputed"], bins=bins)
        centers = (edges[:-1] + edges[1:]) / 2
        counts = counts / max(1, counts.max()) * 0.36
        ax_c.barh(np.full_like(centers, i) + counts / 2, np.diff(edges), height=counts, left=edges[:-1], color=COLORS.get(p["pair_type"], "#555555"), alpha=0.65)
        med_signed = np.angle(np.mean(np.exp(1j * np.deg2rad(sub["signed_delta_pd_deg_recomputed"])))) * 180 / np.pi
        ax_c.plot([med_signed, med_signed], [i - 0.34, i + 0.34], color="black", lw=LW_THICK)
    ax_c.axvline(0, color="#555555", lw=LW, ls="--")
    ax_c.set_xlim(-180, 180)
    ax_c.set_yticks(offsets)
    ax_c.set_yticklabels([f"p{i+1}" for i in range(len(pairs))])
    ax_c.set_xlabel("signed delta PD (deg)")
    ax_c.set_ylabel("pair")
    ax_c.spines[["top", "right"]].set_visible(False)
    ax_c.text(0.02, 0.93, "black marks circular mean signed shift", transform=ax_c.transAxes, fontsize=8)

    draw_pair_summary_table(ax_d, pairs, "median_abs_delta_pd_deg")

    ax_e1.set_title("E  P_same sensitivity", loc="left", weight="bold")
    sens = []
    thresholds = [0.95, 0.975, 0.99]
    for thr in thresholds:
        inc = cells[cells["p_same"] >= thr]
        pair_meds = inc.groupby("pair_label")["abs_delta_pd_deg"].median()
        sens.append({"p_same_threshold": thr, "n": int(len(inc)), "median_of_pair_medians_abs_delta_pd_deg": float(pair_meds.median()) if len(pair_meds) else np.nan})
    ax_e1.plot([s["p_same_threshold"] for s in sens], [s["median_of_pair_medians_abs_delta_pd_deg"] for s in sens], marker="o", color="#0072B2", lw=LW_THICK)
    for s in sens:
        ax_e1.text(s["p_same_threshold"], s["median_of_pair_medians_abs_delta_pd_deg"] + 3, f"n={s['n']}", ha="center", fontsize=8)
    ax_e1.set_xlabel("P_same cutoff")
    ax_e1.set_ylabel("median of pair medians (deg)")
    ax_e1.set_ylim(0, max(55, np.nanmax([s["median_of_pair_medians_abs_delta_pd_deg"] for s in sens]) + 12))
    ax_e1.spines[["top", "right"]].set_visible(False)

    ax_e2.set_title("abs delta PD vs P_same", loc="left", weight="bold")
    ax_e2.scatter(cells["p_same"], cells["abs_delta_pd_deg"], s=20, color="#6f6f6f", alpha=0.55, linewidths=0)
    ax_e2.axvline(0.95, color="#555555", ls="--", lw=LW)
    ax_e2.set_xlabel("P_same")
    ax_e2.set_ylabel("abs delta PD (deg)")
    ax_e2.set_xlim(0.94, 1.001)
    ax_e2.set_ylim(0, 180)
    ax_e2.spines[["top", "right"]].set_visible(False)

    caption = (
        "A, PD changes are computed as circular differences after restricting to CellReg identities with P_same >= 0.95 and MVL >= 0.30 in both sessions. "
        "B, Between-session matched-cell PD differences are shown against the split-half reference. "
        "C, Signed circular distributions distinguish coherent rotations from random dispersion. "
        "D, Pair summaries show sample size, interval, and median abs delta PD. "
        "E, P_same sensitivity checks whether the conclusion depends on registration confidence."
    )
    ax_caption.axis("off")
    ax_caption.text(0.01, 0.55, caption, fontsize=9.2, va="center", wrap=True)
    fig.suptitle("Between-session PD stability appendix", fontsize=18, y=0.985)
    fig.subplots_adjust(left=0.045, right=0.985, top=0.925, bottom=0.055)

    stem = "fig_appx_pd_stability_circular_stats_qc"
    md = """# Between-session PD circular statistics QC

This appendix explains the PD-stability panel. PD changes are computed as circular differences, with included between-session cells restricted to high-confidence CellReg identities with `P_same >= 0.95` and `MVL >= 0.30` in both sessions.

Panels A-E show the inclusion rule and circular formula, split-half comparison, signed pair-level circular distributions, pair summary, and P_same sensitivity. Limitations remain exploratory MVL-only HD definition, no calibrated speed gate, no Rayleigh/time-shift-shuffle criterion, and nested observations.
"""
    save_bundle(fig, PD_DIR, stem, {
        "source_figure_json_path": str(PD_JSON.resolve()),
        "source_figure_csv_path": str(PD_CSV.resolve()),
        "source_data_paths": {"split_half": str(SPLIT_CSV.resolve()), "per_cell": str(PER_CELL_CSV.resolve()), "pair_summary": str(PAIR_SUMMARY_CSV.resolve())},
        "inclusion_rule": "P_same >= 0.95 and MVL >= 0.30 in both sessions",
        "circular_difference_formula": "signed_delta_deg = ((pd2 - pd1 + 180) % 360) - 180; abs_delta = abs(signed_delta)",
        "split_half_reference_median_of_session_medians_abs_delta_pd_deg": split_ref,
        "pair_summary_values_shown": pairs,
        "sensitivity_thresholds_attempted": sens,
        "bottom_caption_text": caption,
        "limitations": meta["limitations"],
    }, md)


def main() -> None:
    make_mvl()
    make_pd()
    print("Saved between-session MVL and PD appendix QC figures.")


if __name__ == "__main__":
    main()
