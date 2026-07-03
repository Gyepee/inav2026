# Prompt For Next Agent - Between-Session PD Stability Appendix

You are working in:

`C:\Users\mini2\Documents\iNAV_2026_poster`

Create a reviewer-facing appendix figure explaining the between-session preferred-direction (PD) stability panel:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_pd_stability\fig_hd13_between_session_stability_summary.svg`

The goal is to answer how PD differences were computed, which matched cells were included, how between-session PD changes compare with within-session split-half stability, and whether large rotations are coherent session-pair effects rather than random single-cell outliers.

## Required Inputs To Inspect First

- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_pd_stability\fig_hd13_between_session_stability_summary.json`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_pd_stability\fig_hd13_between_session_stability_summary_cells.csv`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_pd_stability\appendix_source_data\appendix_source_data_manifest.json`
- `analysis_session_20260625_123420_5f0c873e\03_figure3_hd_foundation\scripts\make_hd13_between_session_stability.py`
- The copied source CSVs in `appendix_source_data`.

## Core Definitions To Preserve

- PD difference must be circular: compute signed angular difference on the circle and absolute circular difference in degrees.
- Inclusion rule: high-confidence CellReg matched identities with `P_same >= 0.95` and `MVL >= 0.30` in both sessions.
- Within-session reference: temporal split-half HD-like cell-session observations.
- Between-session unit: high-confidence CellReg matched identity, HD-like in both sessions.
- Globally excluded scans: `scan9FYB58IO` and `scan9FYBLF7K`, the ROS-2172 goal-4 cycle affected by behavior ineligibility/cable damage.
- Limitations: exploratory MVL-only HD definition; no calibrated speed gate or Rayleigh/time-shift-shuffle criterion yet; observations are nested within session/pair/subject/CellReg run.

## Important Values To Show

Use the metadata unless recomputed identically:

- Split-half reference median of session medians, abs delta PD: 7.49 deg.
- Between-session median of pair medians, abs delta PD: 16.47 deg.
- Pair summaries:
  - ROS-1938 goal 3 L-R, 1 day, n=11, median abs delta PD 127.87 deg.
  - ROS-2172 goal 8 L-R, 1 day, n=11, median abs delta PD 40.38 deg.
  - ROS-2172 goal 1 L-R, 1 day, n=12, median abs delta PD 8.65 deg.
  - ROS-2172 goal 1 to goal 3 L-L, 2 days, n=14, median abs delta PD 14.96 deg.
  - ROS-2172 goal 1 to goal 3 R-R, 2 days, n=30, median abs delta PD 17.97 deg.
  - ROS-2172 goal 3 L-R, 1 day, n=33, median abs delta PD 7.42 deg.

## Create A New Appendix Figure

Filename stem:

`fig_appx_pd_stability_circular_stats_qc`

Save `.svg`, `.png`, `.md`, and `.json` in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_between_session_pd_stability`

## Layout Requirements

Design the figure for direct appendix use without manual rearrangement.

- Use a landscape layout.
- Use panel letters A-E exactly once each.
- Reserve a bottom caption band.
- Put a concise caption at the bottom of the figure itself, and reference panel letters.
- Avoid text overlap, clipped labels, duplicated panel letters, and legends sitting on data.
- After saving PNG/SVG, inspect dimensions and update layout if anything is clipped or crowded.

## Suggested Panels

Panel A: Inclusion And Circular PD Difference

- Show a compact pipeline:
  `CellReg matched identities -> P_same >= 0.95 -> MVL >= 0.30 in both sessions -> circular PD difference`
- Include a small circular-angle schematic explaining signed delta PD and absolute delta PD.

Panel B: Split-Half Reference Versus Between-Session PD Differences

- Replot the core comparison with jittered points and pair/session medians.
- Keep within-session split-half and between-session matched-cell observations on the same y-axis.
- Mark the split-half reference median of session medians at 7.49 deg.

Panel C: Pair-Level Circular Histograms

- Show per-pair histograms or rose plots of signed delta PD.
- This is important because a coherent rotation can look like large absolute instability but still be organized.
- Highlight the ROS-1938 coherent rotation case separately from near-zero stable pairs.

Panel D: Pair Summary Table Or Dot Plot

- Show each pair's n, days apart, pair type, median abs delta PD, IQR, and whether same goal or different goal.
- Use compact labels that do not require manual editing.

Panel E: Sensitivity / Confidence Check

- Plot abs delta PD versus `P_same` or show the distribution for included cells if `p_same` is available in the CSV.
- If feasible, add a small check comparing all included cells to stricter `P_same` thresholds such as 0.975 or 0.99.
- If not feasible, explain in the `.md` that current sensitivity is limited to the stored `P_same >= 0.95` inclusion rule.

## Caption Requirement

Embed a bottom caption similar to:

`A, PD changes are computed as circular differences after restricting to CellReg identities with P_same >= 0.95 and MVL >= 0.30 in both sessions. B, Between-session matched-cell PD differences are shown against the split-half reference. C, Signed circular distributions distinguish coherent rotations from random dispersion. D, Pair summaries show sample size, interval, and median abs delta PD. E, P_same/QC sensitivity checks whether the conclusion depends on registration confidence.`

Adapt this to the final panels and actual computed values.

## Deliverable Metadata

The `.json` should include:

- source script path
- source figure JSON and CSV paths
- inclusion rule
- circular difference formula/implementation
- split-half reference value
- pair summary values shown
- sensitivity thresholds attempted
- bottom caption text
- limitations

The `.md` should briefly state what each panel answers and clearly name the exploratory limitations.
