# Prompt For Next Agent - Figure 1b Footprint Registration And Matching QC Appendix

You are working in:

`C:\Users\mini2\Documents\iNAV_2026_poster`

Create a reviewer-facing appendix figure for Figure 1b:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours\lr_hd_footprints_ros2172_goal3.svg`

The goal is to explain the matched-footprint contour panel well enough that no manual rearrangement or caption rewriting is needed after generation.

## Required Inputs To Inspect First

- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours\lr_hd_footprints_ros2172_goal3.json`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours\lr_hd_footprints_ros2172_goal3.md`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours\appendix_source_figures\appendix_source_manifest.json`
- `analysis_session_20260625_123420_5f0c873e\05_figure5_across_session_organization\scripts\make_lr_hd_footprint_maps.py`
- `cellreg\CellRegPrepV2_Curated_ps100\ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr\cellreg_output\cellRegistered_20260414_121317.mat`
- `cellreg\CellRegPrepV2_Curated_ps100\ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr\cellreg_output\aligned_data_struct.mat`
- `cellreg\CellRegPrepV2_Curated_ps100\ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr\suite2p_meta\cell_idx__01__scan9FYF7CZS__curated.npy`
- `cellreg\CellRegPrepV2_Curated_ps100\ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr\suite2p_meta\cell_idx__02__scan9FYFQA0R__curated.npy`

Use the copied source references in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours\appendix_source_figures`

## Target Pair Metadata

Use these values from the existing JSON:

- Subject: `ROS-2172`
- Goal port: 3
- Pair label: `ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr`
- Learning scan: `scan9FYF7CZS`
- Recall scan: `scan9FYFQA0R`
- Matched HD-like in either session: 68
- HD-like in both sessions: 35
- Learning-only HD-like: 16
- Recall-only HD-like: 17
- HD-like threshold: MVL >= 0.3
- Visual category rule: color encodes HD-like status across learning/recall, not CellReg `P_same`.

## Create A New Appendix Figure

Filename stem:

`fig_appx_footprint_registration_matching_qc`

Save all outputs in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_b_matched_footprint_contours`

Required outputs:

- `fig_appx_footprint_registration_matching_qc.svg`
- `fig_appx_footprint_registration_matching_qc.png`
- `fig_appx_footprint_registration_matching_qc.md`
- `fig_appx_footprint_registration_matching_qc.json`

## Layout Requirements

Design the figure so it is usable without manual editing.

- Use a landscape layout with enough bottom margin for an embedded caption.
- Use panel letters A-E.
- Keep panel titles short.
- Avoid text overlapping plots, legends, colorbars, or caption.
- Use constrained axes sizes and consistent spacing.
- Put legends outside image-heavy axes or in reserved legend boxes.
- Export at a size where all labels are readable in an appendix PDF.
- After generating, visually check the SVG/PNG dimensions and update layout if labels or caption collide.

## Caption Requirement

Include a concise caption as text at the bottom of the figure itself. Do not put placeholder prose. The caption must explicitly refer to panel letters, for example:

`A, CellReg maps curated iscell footprints from learning and recall sessions into a common coordinate system. B, The target ROS-2172 goal-3 pair shows matched HD-like identities colored by tuning-status category. C, Category counts show 35 identities HD-like in both sessions, 16 learning-only, and 17 recall-only. D, CellReg QC indicates registration quality for the target pair. E, The mapping from CellReg filtered indices through cell_idx.npy to original ROI IDs preserves the source-data identity used for tuning analyses.`

Adapt the wording to match the final panels and actual computed QC values. Keep it short enough to fit.

## Suggested Panels

Panel A: Registration Pipeline

- Draw a clear pipeline:
  `curated Suite2p iscell footprints -> CellReg alignment -> common registered coordinates -> matched identity table -> original ROI mapping for tuning`
- Include the critical mapping:
  `CellReg filtered/curated index -> cell_idx.npy -> original aligned-database ROI`
- State that footprint contours are shown in CellReg-corrected/common coordinates, not raw fluorescence images.

Panel B: Target Pair Footprint Map

- Recreate or embed a simplified version of the target pair:
  learning `scan9FYF7CZS` and recall `scan9FYFQA0R`.
- Color categories:
  blue = HD-like in both sessions
  orange = learning-only HD-like
  purple = recall-only HD-like
- Keep learning-only and recall-only registered counterparts visible in both panels.
- Make clear that the colors describe neural HD-like status, not anatomical match certainty.

Panel C: Category Counts And MVL Context

- Show counts:
  35 both, 16 learning-only, 17 recall-only, 68 HD-like in either session.
- Add a compact MVL scatter or paired plot if feasible:
  learning MVL vs recall MVL for the 68 matched identities.
- Mark the MVL >= 0.3 threshold lines.

Panel D: CellReg Registration QC

- Use the target-pair CellReg QC sources.
- Prefer extracting quantitative `P_same` or registration certainty values from `cellRegistered_20260414_121317.mat`.
- If direct extraction is not reliable, use the copied CellReg QC PNGs and state in the `.md` that the appendix currently displays CellReg-generated QC images rather than recomputed numeric certainty.
- Useful copied files include:
  - `target_pair_cellreg_qc\cellreg_output__Figures__Stage 2 - pre vs post alignment.png`
  - `target_pair_cellreg_qc\cellreg_output__Figures__Stage 3 - registration certainty.png`
  - `target_pair_cellreg_qc\cellreg_output__Figures__Stage 5 - Registered pairs P_same.png`
  - `target_pair_cellreg_qc\cellreg_output__Figures__Stage 5 - cell scores.png`

Panel E: Mapping Audit Table

- Show a small table with representative matched identities from the target panel.
- Columns:
  `filtered_index_1`, `original_roi_1`, `filtered_index_2`, `original_roi_2`, `MVL learning`, `MVL recall`, `status_category`.
- Select 6-10 rows covering all three categories.
- This panel should answer whether filtered indices and original ROI IDs were mixed up.

## Optional Additional Figure

If one figure becomes too crowded, create a second figure:

`fig_appx_footprint_registration_matching_qc_extended`

Use it for:

- full P_same distribution
- before/after CellReg images
- all matched identity table
- comparison to the all learning-recall pairs figure

Do not squeeze unreadable content into a single page.

## Claims To Avoid

- Do not claim CellReg proves biological identity with certainty.
- Do not imply HD-like status is anatomical.
- Do not use `P_same` as the color category in the footprint map; the existing panel explicitly does not.
- Do not claim this panel tests behavioral memory effects. It localizes matched cells and supports anatomical traceability.

## Methods Text To Use

Use this wording, adapted as needed:

`Footprint contours are shown after CellReg alignment in a common registered coordinate system. Matched identities were then linked back to the aligned-database ROI IDs through the curated Suite2p cell_idx mapping before joining with HD tuning metrics. Color encodes whether a matched identity met the exploratory HD-like MVL threshold in both sessions, learning only, or recall only; it does not encode CellReg P_same.`

Add the current limitation:

`CellReg P_same is a model-based registration certainty, not a biological identity proof. The appendix therefore reports it as QC rather than using it as a categorical label.`

## Deliverable Metadata

The new `.json` should include:

- generated script path
- source poster figure JSON path
- source CellReg directory
- CellReg `.mat` paths inspected
- copied QC figure paths used
- target pair metadata
- category counts
- mapping rule
- contour coordinate rule
- whether quantitative `P_same` was extracted or CellReg QC PNGs were used
- bottom-caption text embedded in the figure

The new `.md` should:

- Briefly describe what each panel answers.
- State the exact target pair and counts.
- Explain the filtered-index to original-ROI mapping.
- State limitations and pending checks clearly.
