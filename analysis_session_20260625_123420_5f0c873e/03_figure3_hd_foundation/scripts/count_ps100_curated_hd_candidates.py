"""Count exploratory MVL>=0.3 candidates within each supplied curated ps100 set."""
from pathlib import Path

import numpy as np
import pandas as pd

from make_hd_candidate_gallery import DATA_ROOT, MVL_THRESHOLD, curated_roi_indices, tuning_metrics
from make_hd_poster_figures import load_session

OUT = Path(__file__).resolve().parents[1]
rows = []
for h5_path in sorted(DATA_ROOT.rglob("arrays/neural.h5")):
    session = load_session(h5_path.parent.parent)
    curated = curated_roi_indices(session["scan_dir"].name)
    if len(curated) == 0:
        rows.append({"subject": session["subject"], "scan": session["scan_dir"].name, "n_curated_cells": np.nan, "n_mvl_ge_0_3": np.nan, "status": "missing_curated_cell_idx"})
        continue
    mvl = np.array([
        tuning_metrics(session["hd"], session["spike_rate"][:, int(roi)], session["dt"])["mvl"]
        for roi in curated
    ])
    rows.append({
        "subject": session["subject"], "scan": session["scan_dir"].name,
        "n_curated_cells": len(curated), "n_mvl_ge_0_3": int(np.sum(mvl >= MVL_THRESHOLD)),
        "fraction_mvl_ge_0_3": float(np.mean(mvl >= MVL_THRESHOLD)), "status": "complete",
    })
table = pd.DataFrame(rows)
table.to_csv(OUT / "ps100_curated_hd_candidate_counts.csv", index=False)
print(table.to_string(index=False))

