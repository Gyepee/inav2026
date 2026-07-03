# Appendix Questions - Figure 1a Example HD Cells

## What This Panel Supports

Goal-directed navigation 중 cue-absent 조건에서도 개별 세포가 head-direction tuning을 보인다는 대표 예시입니다.

## Current Selection Rule

이 패널은 `scan9FYEJDJ6`에서 occupancy-normalized full-session MVL 기준 rank 5-10 세포를 보여줍니다. Rank 5는 기존 top-five panel과 이어지는 overlap cell이고, rank 6-10은 같은 기준으로 이어지는 후보입니다.

Current metadata:

- Dataset: `aligned_datasets_ps100\ROS-2172\2026-01-27\scan9FYEJDJ6`
- Cells: `roi_0060`, `roi_0059`, `roi_0033`, `roi_0068`, `roi_0054`, `roi_0038`
- Angular bins: 60 bins, 6 degrees per bin
- Minimum occupancy criterion: 50 imaging frames per bin
- All displayed cells have `n_valid_bins = 60`
- MVL range: 0.622-0.692
- These remain exploratory MVL-selected HD-like candidates unless speed-gated Rayleigh/time-shift-shuffle validation is added.

## Likely Reviewer Questions

- Why rank 5-10 instead of rank 1-5?
- Are these examples cherry-picked, or are they consecutive MVL-ranked candidates?
- Could uneven head-direction occupancy create an artificial tuning curve?
- Are the same cells stable between search and goal-navigation behavioral epochs?
- How are trajectory dots defined from calcium data?
- Does display smoothing create or sharpen the apparent directional tuning?
- HD signal이 goal bearing, allocentric heading, movement direction 중 무엇과 가장 가깝게 정의되었는가?
- Trial 수, angular bin occupancy, smoothing, minimum activity threshold는 무엇인가?

## Existing Appendix Sources Already Copied

See `appendix_source_figures/`.

- `angular_occupancy_qc`: existing head-direction occupancy coverage QC.
- `event_marker_method_explanation`: explains trajectory dots from deconvolved calcium-activity local peaks.
- `existing_top5_behavioral_epochs_reference`: existing search-vs-goal panel for rank 1-5; only rank 5 overlaps with the actual poster rank 5-10 panel.
- `smoothing_display_qc`: shows display smoothing comparison for the top-five set.

## Appendix Material To Add

- A new rank 5-10-specific behavioral-epoch panel: same actual poster cells, search vs goal-navigation tuning, with per-cell valid-bin counts.
- A new rank 5-10-specific occupancy-bias panel: occupancy polar/histogram beside occupancy-normalized tuning for the same cells.
- A short selection-flow panel: curated iscell ROIs -> full-session occupancy-normalized MVL ranking -> consecutive rank 5-10 examples.
- Optional null/statistical QC: Rayleigh or circular time-shift shuffle for each displayed cell.

## Files To Inspect

- `fig_hd_qc_cue_absent_ranks05_to10.md`
- `fig_hd_qc_cue_absent_ranks05_to10.json`
- `appendix_source_figures\appendix_source_manifest.json`
- `PROMPT_APPENDIX_HD_EXAMPLE_SELECTION_AND_OCCUPANCY.md`
