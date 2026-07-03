# Appendix Questions - Figure 1b Matched Footprint Contours

## What This Panel Supports

서로 다른 session day에서 동일 세포로 매칭된 HD-like cells의 footprint contour가 CellReg-corrected coordinate system에서 추적 가능하다는 점을 보여줍니다.

## Current Panel Metadata

- Subject: `ROS-2172`
- Goal port: 3
- Pair label: `ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr`
- Learning scan: `scan9FYF7CZS`
- Recall scan: `scan9FYFQA0R`
- Matched HD-like in either session: 68
- HD-like in both sessions: 35
- Learning-only HD-like: 16
- Recall-only HD-like: 17
- HD-like threshold used in this panel: MVL >= 0.3
- Visual category does not encode CellReg `P_same`; `P_same` should be shown separately as QC.

## Likely Reviewer Questions

- 표시된 contour가 raw footprint인지, CellReg-corrected/registered footprint인지?
- CellReg identity mapping은 filtered index와 original ROI 사이에서 어떻게 연결되는가?
- Registration 전후 FOV alignment가 충분히 좋은가?
- Matched identity의 false-positive 가능성은 어떻게 평가했는가?
- `P_same` 또는 matching certainty 분포는 어떠한가?
- HD-like in both, learning-only, recall-only categories는 anatomical category인가 neural tuning category인가?
- 이 goal-3 pair가 전체 learning-recall pairs를 대표하는가?

## Existing Appendix Sources Already Copied

See `appendix_source_figures/`.

- `four_day_registered_fov_reference`: CellReg-corrected common-coordinate FOV reference.
- `four_day_registration_summary_reference`: persistence and `P_same` sensitivity reference.
- `lr_pair_hd_like_footprint_map_context`: all learning-recall footprint pair context.
- `target_pair_cellreg_qc`: direct CellReg QC PNGs, log, and manifest for the ROS-2172 goal-3 pair.

## Appendix Material To Add

- A new panel explaining the coordinate/mapping pipeline:
  CellReg identity -> filtered/curated iscell index -> `cell_idx.npy` -> original aligned-database ROI.
- A before/after registration QC panel using the target pair CellReg figures.
- A matched-cell category/count panel showing 35 both, 16 learning-only, 17 recall-only.
- A `P_same`/matching-certainty QC panel, if extractable from `cellRegistered_*.mat`; otherwise use the CellReg QC PNG and clearly state the limitation.
- A bottom caption that references panel letters and explains the figure without requiring manual caption rewriting.

## Files To Inspect

- `lr_hd_footprints_ros2172_goal3.md`
- `lr_hd_footprints_ros2172_goal3.json`
- `appendix_source_figures\appendix_source_manifest.json`
- `PROMPT_APPENDIX_FOOTPRINT_REGISTRATION_QC.md`
