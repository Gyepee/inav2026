# Prompt For Next Agent - Figure 1a Selection And Occupancy-Bias Appendix

You are working in:

`C:\Users\mini2\Documents\iNAV_2026_poster`

Create one or more appendix figures explaining the Figure 1a example HD-cell panel:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells\fig_hd_qc_cue_absent_ranks05_to10.svg`

The reviewer-facing goal is to answer:

1. Why were these example cells selected?
2. Are they consecutive MVL-ranked candidates or cherry-picked?
3. Could biased head-direction occupancy explain the tuning?
4. Do the same actual poster cells show stable tuning across search vs goal-navigation epochs?
5. What exactly do the colored trajectory dots represent?

## Required Inputs To Inspect First

- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells\fig_hd_qc_cue_absent_ranks05_to10.json`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells\fig_hd_qc_cue_absent_ranks05_to10.md`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells\appendix_source_figures\appendix_source_manifest.json`
- `analysis_session_20260625_123420_5f0c873e\03_figure3_hd_foundation\scripts\make_hd_poster_figures.py`
- `analysis_session_20260625_123420_5f0c873e\03_figure3_hd_foundation\scripts\make_hd_method_explanations.py`
- If needed, compare older source script:
  `analysis_session_20260624_194732_e637e774\03_figure3_hd_foundation\scripts\make_hd_additional_qc.py`

## Existing Source Figures Already Copied

The folder below contains copied source bundles that can be used as appendix references:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells\appendix_source_figures`

- `angular_occupancy_qc`: all-session angular occupancy QC.
- `event_marker_method_explanation`: explains deconvolved calcium-activity marker dots.
- `existing_top5_behavioral_epochs_reference`: existing search-vs-goal plot for rank 1-5. Use as reference only; the poster panel uses rank 5-10, so a new actual-used-cells version is needed.
- `smoothing_display_qc`: smoothing/display QC reference.

## Actual Poster Cells

Use the exact cells from the poster panel:

- scan: `scan9FYEJDJ6`
- data source: `aligned_datasets_ps100\ROS-2172\2026-01-27\scan9FYEJDJ6`
- rank 5: `roi_0060`, MVL 0.692, PD 64.24 deg, valid bins 60/60
- rank 6: `roi_0059`, MVL 0.691, PD 144.59 deg, valid bins 60/60
- rank 7: `roi_0033`, MVL 0.689, PD 186.83 deg, valid bins 60/60
- rank 8: `roi_0068`, MVL 0.678, PD 248.69 deg, valid bins 60/60
- rank 9: `roi_0054`, MVL 0.677, PD 47.13 deg, valid bins 60/60
- rank 10: `roi_0038`, MVL 0.622, PD 89.75 deg, valid bins 60/60

The appendix must explicitly say that these are consecutive rank 5-10 cells by occupancy-normalized full-session MVL, not individually hand-picked cells.

## Create Figure 1: Selection And Epoch Stability

Filename stem:

`fig_appx_hd_ranks05_to10_selection_epoch_stability`

Save `.svg`, `.png`, `.md`, and `.json` in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\panel_a_example_hd_cells`

## Layout And Caption Requirements

Design each figure for direct appendix use without manual rearrangement.

- Use panel letters exactly once each and keep the visual reading order consistent with the letters.
- Reserve a bottom caption band.
- Put a concise caption at the bottom of the figure itself.
- The caption must reference panel letters, for example `A, ... B, ... C, ...`.
- Avoid text overlap, clipped labels, duplicated panel letters, and legends sitting on data.
- After saving PNG/SVG, visually inspect the exported file and update layout if anything is clipped or crowded.

Suggested layout:

Panel A: Selection flow

- Show a compact flow:
  `curated ps100 iscell ROIs -> occupancy-normalized full-session MVL ranking -> consecutive ranks 5-10 shown in poster`
- Include a small table listing rank, ROI, MVL, PD, valid bins, selected-event count.
- State why rank 5-10 were used if inferable from context: they continue the same top-ranked sequence and include the overlap rank 5 handoff from the original top-five panel. Do not invent aesthetic reasons.

Panel B: Behavioral epoch definitions

- Show timeline schematic:
  `trial start -> trigger-zone entry = search`
  `trigger-zone entry -> reward = goal-directed navigation`
- Use existing definitions:
  `search: trial_start_time_s <= t < trigger_time_s`
  `goal_navigation: trigger_time_s <= t <= reward_time_s`

Panel C: Same actual cells across epochs

- For each of the six poster cells, plot search and goal-navigation polar tuning curves side by side or overlaid.
- Report search MVL, goal-navigation MVL, search PD, goal-navigation PD, absolute delta PD, and valid bins for each epoch.
- This must be recomputed for the actual rank 5-10 cells, not copied from `fig_hd3_cue_absent_top5_behavioral_epochs`, because that existing figure only covers rank 1-5.

Panel D: Summary

- Show a small scatter or bar plot of `abs_delta_pd_deg` for all six cells.
- Mark whether each cell has 60/60 valid bins in both epochs.
- Add a bottom caption that explains Panels A-D and states that these are exact poster cells, not new hand-picked examples.

## Create Figure 2: Occupancy Bias QC

Filename stem:

`fig_appx_hd_ranks05_to10_occupancy_bias_qc`

Save `.svg`, `.png`, `.md`, and `.json` in the same folder.

Suggested layout:

Panel A: Session-level occupancy

- Show head-direction occupancy across 60 bins for `scan9FYEJDJ6`.
- Make clear that the actual poster session has 60/60 angular bins meeting the 50-frame criterion.

Panel B: Cell-level tuning versus occupancy

- For each of the six poster cells, show:
  1. occupancy by head-direction bin
  2. raw/binwise deconvolved activity integral if available
  3. occupancy-normalized tuning curve
- The visual message should be: tuning is computed as activity per occupied time, not raw time-spent-facing-a-direction.

Panel C: Occupancy-control summary

- Add a table with rank, ROI, MVL, PD, valid bins, minimum occupancy frames, and any available occupancy range or coefficient of variation across bins.
- If feasible, compute correlation between occupancy per bin and normalized tuning per bin for each cell. Present this as QC, but do not overclaim if it is descriptive only.

Panel D: Display smoothing note

- State that display curves may be smoothed/interpolated for visual continuity, but MVL/PD are computed from observed occupancy-normalized bin weights with low-occupancy bins excluded.
- Add a bottom caption that explains Panels A-D and explicitly says that all six displayed cells have 60/60 valid angular bins in the source session.

## Optional Figure 3: Statistical Null

If the required data are available and implementation time allows, create:

`fig_appx_hd_ranks05_to10_shuffle_null_qc`

For each actual poster cell, run a circular time-shift or head-direction label shuffle test appropriate to the existing codebase. Show observed MVL versus null distribution and report empirical p-values. If this cannot be done robustly, leave it as a clearly marked TODO in the `.md` rather than fabricating statistics.

## Methods Text To Use

Use this language, adapted as needed:

`HD tuning was computed from occupancy-normalized deconvolved calcium activity across 60 head-direction bins. A bin was considered sufficiently sampled when it had at least 50 imaging frames. The displayed rank 5-10 example cells all had 60/60 valid bins in the source session, reducing concern that a missing-angle occupancy gap created the tuning profile.`

For marker dots:

`Trajectory circles mark local high-activity peaks in the deconvolved calcium trace, selected at or above the within-cell 97th percentile with at least 4 imaging frames between peaks. Marker size is a within-cell relative amplitude display transform and is not an absolute spike count.`

## Deliverable Metadata

Each new `.json` should include:

- generated script path
- source data path
- source poster figure JSON path
- exact selected cells and ranks
- angular bin count
- minimum occupancy criterion
- epoch definitions
- whether all bins pass the occupancy criterion
- smoothing/display rule
- any limitations or pending validations

Each new `.md` should briefly explain what the appendix figure answers and should explicitly state the current limitation:

`These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.`
