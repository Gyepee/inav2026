"""Notebook-faithful optional Isomap using each session's full curated HD-like subset."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


HERE = Path(__file__).resolve().parent
BASE_SCRIPT = HERE / "make_hd_manifold_optional.py"
SPEC = importlib.util.spec_from_file_location("manifold_base", BASE_SCRIPT)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)
POPULATION_CSV = BASE.PROJECT / "analysis_session_20260624_194732_e637e774" / "03_figure3_hd_foundation" / "poster_figures" / "fig_hd4_split_half_cells.csv"


def main() -> None:
    table = pd.read_csv(POPULATION_CSV)
    sessions = [
        ("Coherent-rotation pair", "Cue-guided learning", "scan9FSABQM4"),
        ("Coherent-rotation pair", "Cue-absent recall", "scan9FSAVDQZ"),
        ("Stable-alignment pair", "Cue-guided learning", "scan9FYF7CZS"),
        ("Stable-alignment pair", "Cue-absent recall", "scan9FYFQA0R"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(17, 16))
    records = []
    for ax, (case, role, scan) in zip(axes.ravel(), sessions):
        rois = table.loc[table["scan"] == scan, "roi_index"].to_numpy(int)
        preprocessed = BASE.load_and_preprocess(scan, rois)
        result = BASE.isomap_embedding(preprocessed, BASE.N_NEIGHBORS_MAIN)
        embedding = result["embedding"]
        ax.scatter(embedding[:, 0], embedding[:, 1], c=result["angle"], cmap=BASE.HD_CMAP, vmin=-3.141592653589793, vmax=3.141592653589793, s=24, alpha=0.68, edgecolors="none")
        ax.set_aspect("equal", adjustable="box"); ax.set_xticks([]); ax.set_yticks([])
        for spine in ax.spines.values(): spine.set_visible(False)
        ax.set_title(
            f"{case} | {role}\n{scan} · n={len(rois)} session HD-like cells\n"
            f"R={result['resultant_R']:.2f} · MAE={result['mae_deg']:.1f}° · shuffle p={result['shuffle_p']:.3f} · radial CV={result['radial_cv']:.2f}",
            fontsize=BASE.FS_TITLE, pad=16,
        )
        BASE.add_hd_color_wheel(ax, bounds=(0.78, 0.66, 0.20, 0.20))
        records.append({
            "case": case, "role": role, "scan": scan, "n_cells": int(len(rois)),
            **{k: v for k, v in result.items() if k not in {"embedding", "angle", "component_indices"}},
        })
    fig.suptitle("Optional | Isomap using each session's full curated HD-like subset", fontsize=BASE.FS_SUPER, y=0.99)
    fig.text(0.5, 0.035, "This reproduces the notebook's session-wise HD-subset logic; cell membership can differ between learning and recall.", ha="center", fontsize=BASE.FS)
    fig.subplots_adjust(left=0.04, right=0.98, bottom=0.08, top=0.88, hspace=0.38, wspace=0.18)
    md = f"""# Optional session-wise HD-subset Isomap

This version follows the original `{BASE.REFERENCE_NOTEBOOK}` more closely by embedding every curated exploratory HD-like cell in each session, rather than restricting both sessions to the same matched HD-like-in-both identities. The fixed preprocessing and `n_neighbors={BASE.N_NEIGHBORS_MAIN}` are identical to the matched-cell companion figure.

All four embeddings show significant post hoc HD ordering under circular time-shift tests, but session-wise cell membership differs. Independent embedding axes are arbitrary, and the visible shapes are not uniformly closed rings. This figure is therefore recommended for appendix/Q&A use as evidence of HD-organized low-dimensional population geometry, not as proof of preserved ring topology or absolute reference-frame rotation.
"""
    BASE.save(fig, "fig_f5_optional_hd_population_isomap_all_session_hd_like", {
        "reference_notebook": str(BASE.REFERENCE_NOTEBOOK),
        "cell_inclusion": "all curated session cells with occupancy-normalized MVL >= 0.3",
        "n_neighbors": BASE.N_NEIGHBORS_MAIN,
        "results": records,
        "placement_recommendation": "appendix_or_QA",
    }, md)
    print(f"Saved session-wise optional manifold figure to {BASE.OUT}")


if __name__ == "__main__":
    main()
