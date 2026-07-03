# Prompt For Next Agent - Between-Session MVL Stability Appendix

You are working in:

`C:\Users\mini2\Documents\iNAV_2026_poster`

Create a reviewer-facing appendix figure explaining the between-session MVL stability panel:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_mvl_stability\fig_hd14_between_session_mvl_stability_summary.svg`

The goal is to answer whether HD tuning strength is preserved across matched sessions, what cell set was included, whether the result is driven by thresholding or outliers, and how MVL stability relates to but differs from PD stability.

## Required Inputs To Inspect First

- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_mvl_stability\fig_hd14_between_session_mvl_stability_summary.json`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_mvl_stability\fig_hd14_between_session_mvl_stability_summary_cells.csv`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_mvl_stability\appendix_source_data\appendix_source_data_manifest.json`
- `analysis_session_20260625_123420_5f0c873e\03_figure3_hd_foundation\scripts\make_hd14_mvl_stability_distribution.py`
- The copied source CSVs in `appendix_source_data`.

## Core Definitions To Preserve

- MVL is the occupancy-normalized head-direction tuning strength used for exploratory HD-like selection.
- Inclusion rule: high-confidence CellReg matched identities with `P_same >= 0.95` and `MVL >= 0.30` in both sessions.
- Within-session reference: temporal split-half MVL difference for HD-like cell-session observations.
- Between-session unit: high-confidence CellReg matched identity, HD-like in both sessions.
- Globally excluded scans: `scan9FYB58IO` and `scan9FYBLF7K`, the ROS-2172 goal-4 cycle affected by behavior ineligibility/cable damage.
- Limitations: exploratory MVL-only HD definition; no calibrated speed gate or Rayleigh/time-shift-shuffle criterion yet; observations are nested within session/pair/subject/CellReg run.

## Important Values To Show

Use the metadata unless recomputed identically:

- Split-half reference median of session medians, abs delta MVL: 0.0538.
- Between-session median of pair medians, abs delta MVL: 0.0880.
- Pair summaries:
  - ROS-1938 goal 3 L-R, 1 day, n=11, median abs delta MVL 0.1517.
  - ROS-2172 goal 8 L-R, 1 day, n=11, median abs delta MVL 0.0856.
  - ROS-2172 goal 1 L-R, 1 day, n=12, median abs delta MVL 0.0559.
  - ROS-2172 goal 1 to goal 3 L-L, 2 days, n=14, median abs delta MVL 0.1348.
  - ROS-2172 goal 1 to goal 3 R-R, 2 days, n=30, median abs delta MVL 0.0905.
  - ROS-2172 goal 3 L-R, 1 day, n=33, median abs delta MVL 0.0690.

## Create A New Appendix Figure

Filename stem:

`fig_appx_mvl_stability_threshold_qc`

Save `.svg`, `.png`, `.md`, and `.json` in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_mvl_stability`

## Layout Requirements

Design the figure for direct appendix use without manual rearrangement.

- Use a landscape layout.
- Use panel letters A-E exactly once each.
- Reserve a bottom caption band.
- Put a concise caption at the bottom of the figure itself, and reference panel letters.
- Avoid text overlap, clipped labels, duplicated panel letters, and legends sitting on data.
- After saving PNG/SVG, inspect dimensions and update layout if anything is clipped or crowded.

## Suggested Panels

Panel A: Inclusion And MVL Definition

- Show a compact pipeline:
  `occupancy-normalized HD tuning -> MVL -> CellReg matched identities -> P_same >= 0.95 -> MVL >= 0.30 in both sessions`
- Include a small schematic that MVL is tuning strength, not preferred direction.

Panel B: Session 1 Versus Session 2 MVL Scatter

- Plot `mvl_1` versus `mvl_2` for included between-session cells.
- Add identity line and MVL threshold lines at 0.30.
- Color by pair type or pair label.
- Annotate n cells and median abs delta MVL.

Panel C: Split-Half Reference Versus Between-Session MVL Differences

- Replot the core comparison with jittered points and pair/session medians.
- Keep within-session split-half and between-session matched-cell observations on the same y-axis.
- Mark the split-half reference median of session medians at 0.0538.

Panel D: Pair Summary

- Show a compact dot plot or table with n, days apart, pair type, median abs delta MVL, and IQR for each pair.
- Use the exact pair metadata from the JSON.

Panel E: Threshold And Outlier Sensitivity

- Show whether conclusions depend on the `MVL >= 0.30` threshold.
- If raw matched-cell data allow it, recompute summaries for thresholds such as 0.25, 0.30, 0.35, and 0.40.
- If not feasible, show the included cells' `min(mvl_1, mvl_2)` distribution and mark the 0.30 threshold.
- Identify top absolute-MVL-change cells in a small table, but do not overinterpret them.

## Optional Companion Link To PD

If space allows, include a small inset comparing `abs_delta_mvl` versus `abs_delta_pd_deg` from the CSV.

- This answers whether changes in tuning strength are the same phenomenon as PD rotation.
- Keep it small; do not overcrowd the figure.
- If crowded, mention in the `.md` that this should be a separate combined PD/MVL appendix.

## Caption Requirement

Embed a bottom caption similar to:

`A, MVL summarizes occupancy-normalized HD tuning strength and the between-session analysis includes CellReg identities with P_same >= 0.95 and MVL >= 0.30 in both sessions. B, Session-1 versus session-2 MVL shows cell-level preservation relative to the identity line and threshold. C, Between-session MVL changes are compared with the split-half reference. D, Pair summaries show sample size, interval, and median abs delta MVL. E, Threshold/outlier checks assess whether the result depends on the MVL cutoff.`

Adapt this to the final panels and actual computed values.

## Deliverable Metadata

The `.json` should include:

- source script path
- source figure JSON and CSV paths
- inclusion rule
- MVL definition
- split-half reference value
- pair summary values shown
- threshold sensitivity values attempted
- outlier table if shown
- bottom caption text
- limitations

The `.md` should briefly state what each panel answers and clearly name the exploratory limitations.
