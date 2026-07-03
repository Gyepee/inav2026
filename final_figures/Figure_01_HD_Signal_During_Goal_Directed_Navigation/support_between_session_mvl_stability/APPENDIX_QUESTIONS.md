# Appendix Questions - Between-Session MVL Stability

## What This Panel Supports

Matched HD-like cells에서 head-direction tuning strength, 즉 MVL이 session 사이에서 얼마나 유지되는지 보여주는 보조 근거입니다.

## Current Inclusion Rule

- Between-session cells: high-confidence CellReg matched identities.
- `P_same >= 0.95`.
- `MVL >= 0.30` in both sessions.
- MVL is occupancy-normalized HD tuning strength.
- Globally excluded scans: `scan9FYB58IO`, `scan9FYBLF7K` because the ROS-2172 goal-4 cycle was behavior-ineligible and affected by user-reported cable damage.

## Key Numbers

- Split-half reference median of session medians: 0.0538 abs delta MVL.
- Between-session median of pair medians: 0.0880 abs delta MVL.
- Goal-3 ROS-2172 learning-recall pair: n=33, median abs delta MVL 0.0690.
- Largest pair-level median in current summary: ROS-1938 goal-3 learning-recall pair, n=11, median abs delta MVL 0.1517.

## Likely Reviewer Questions

- Was MVL computed from occupancy-normalized tuning?
- Is MVL stability just activity-rate stability?
- Does the result depend on the `MVL >= 0.30` threshold?
- Are cells close to the MVL cutoff driving the conclusion?
- Is MVL change related to PD rotation, or are they separate properties?
- Are session-pair observations independent, or nested within animal/session/pair?

## Appendix Material To Add

- Session-1 versus session-2 MVL scatter with identity line and threshold lines.
- Split-half reference versus between-session matched-cell comparison.
- Pair-level summary table with n, days apart, pair type, median, and IQR.
- Threshold/outlier sensitivity using `min(mvl_1, mvl_2)` or alternate MVL cutoffs.
- Optional `abs_delta_mvl` versus `abs_delta_pd_deg` inset.
- Clear bottom caption using panel letters.

## Files To Inspect

- `fig_hd14_between_session_mvl_stability_summary.md`
- `fig_hd14_between_session_mvl_stability_summary.json`
- `fig_hd14_between_session_mvl_stability_summary_cells.csv`
- `appendix_source_data\appendix_source_data_manifest.json`
- `PROMPT_APPENDIX_MVL_STABILITY_QC.md`
