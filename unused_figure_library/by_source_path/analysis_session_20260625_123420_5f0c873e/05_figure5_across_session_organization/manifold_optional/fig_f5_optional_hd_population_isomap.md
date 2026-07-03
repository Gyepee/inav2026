# Optional HD-population manifold figure

## Method

Adapted from `C:\Users\mini2\Documents\gRSC_Navigator\5_analysis\manifold\archive\ManifoldSweeper.ipynb` using the corrected ps100 aligned data and the same matched HD-like-in-both cells used for Figure 5. Deconvolved calcium-activity amplitudes are smoothed (`sigma=0.10 s`), binned (`0.12 s`), z-scored per cell, rectified, and restricted to population-norm bins above quantile 0.60. At most 600 bins are sampled reproducibly. Two-dimensional Isomap uses the notebook's prespecified `n_neighbors=20`; the neighbor sweep is a sensitivity analysis and is not used to choose the displayed result.

Isomap is fit without head-direction labels. Labels are used afterward to color points and compute circular alignment (`R`, angular MAE) plus a circular time-shift shuffle test. Radial CV is a descriptive circularity measure, not a topological proof of a ring.

## Interpretation boundary

Independent embeddings have arbitrary rotation/reflection. This figure can support preserved ring-like HD population geometry, but it cannot establish the absolute ~132° reference-frame rotation; that claim comes from matched-cell PD shifts. The figure should remain optional unless the structure and metrics are robust across the fixed neighbor sweep.
