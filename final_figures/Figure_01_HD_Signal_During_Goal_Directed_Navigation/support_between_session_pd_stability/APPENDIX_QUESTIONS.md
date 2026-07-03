# Appendix Questions - Between-Session PD Stability

## What This Panel Supports

Matched HD-like cells의 preferred direction (PD)이 session 사이에서 얼마나 유지되거나 coherent하게 회전하는지 정량화하는 보조 근거입니다.

## Current Inclusion Rule

- Between-session cells: high-confidence CellReg matched identities.
- `P_same >= 0.95`.
- `MVL >= 0.30` in both sessions.
- PD difference is circular.
- Globally excluded scans: `scan9FYB58IO`, `scan9FYBLF7K` because the ROS-2172 goal-4 cycle was behavior-ineligible and affected by user-reported cable damage.

## Key Numbers

- Split-half reference median of session medians: 7.49 deg abs delta PD.
- Between-session median of pair medians: 16.47 deg abs delta PD.
- Goal-3 ROS-2172 learning-recall pair: n=33, median abs delta PD 7.42 deg.
- ROS-1938 goal-3 pair shows a large coherent rotation: n=11, median abs delta PD 127.87 deg.

## Likely Reviewer Questions

- Was PD difference computed using circular statistics?
- Is a large absolute PD difference random instability or coherent population rotation?
- Are all matched cells included, or only HD-like cells in both sessions?
- Does the result depend on the `P_same >= 0.95` CellReg confidence cutoff?
- Does low MVL or outlier cells drive the summary?
- Are session-pair observations independent, or nested within animal/session/pair?

## Appendix Material To Add

- Circular signed delta-PD histograms or rose plots per pair.
- Split-half reference versus between-session matched-cell comparison.
- Pair-level summary table with n, days apart, pair type, median, and IQR.
- `P_same` sensitivity or confidence check.
- Clear bottom caption using panel letters.

## Files To Inspect

- `fig_hd13_between_session_stability_summary.md`
- `fig_hd13_between_session_stability_summary.json`
- `fig_hd13_between_session_stability_summary_cells.csv`
- `appendix_source_data\appendix_source_data_manifest.json`
- `PROMPT_APPENDIX_PD_STABILITY_QC.md`
