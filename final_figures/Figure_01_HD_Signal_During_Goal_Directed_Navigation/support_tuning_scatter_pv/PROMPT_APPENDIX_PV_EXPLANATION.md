# Prompt For Next Agent - PV Calculation Appendix Figure

You are working in:

`C:\Users\mini2\Documents\iNAV_2026_poster`

Create an appendix figure that explains and documents the population-vector (PV) calculation used in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_tuning_scatter_pv\fig_f5_4_three_row_tuning_scatter_pv_panel_top_min_mvl.svg`

The goal is not just to make another result panel. The goal is to make a reviewer-facing methods/QC appendix figure that answers: "What exactly is the PV matrix, which cells go into it, how is it normalized, and why is it not just a restatement of PD stability?"

## Required Inputs To Inspect First

- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_tuning_scatter_pv\fig_f5_4_three_row_tuning_scatter_pv_panel_top_min_mvl.json`
- `final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_tuning_scatter_pv\fig_f5_4_three_row_tuning_scatter_pv_panel_top_min_mvl.md`
- `analysis_session_20260625_123420_5f0c873e\05_figure5_across_session_organization\scripts\make_figure5_three_row_tuning_scatter_pv_panel.py`
- The upstream JSON listed as `source_examples_json` inside the figure JSON.

## Core PV Definition To Show

Use the existing metadata as the source of truth:

- Cell set: high-confidence matched cells that are HD-like in both sessions for each session pair.
- Mapping: CellReg 1-based curated/iscell-filtered position maps through `cell_idx.npy` to `original_roi_*`; tuning/PV curves are computed from `original_roi_*`, not from `filtered_index_*`.
- Tuning curve: smoothed angular tuning curve per cell.
- Normalization: each cell's tuning curve is peak-normalized within each session before building the PV.
- PV at one angular bin: vector of normalized activity/tuning values across the matched HD-like cell population at that angular bin.
- PV matrix pixel: Pearson correlation between the session-1 PV at angular bin i and the session-2 PV at angular bin j.
- Shuffle test: for each shuffle, circularly shift every matched cell's session-2 tuning curve by an independently sampled random angle-bin offset; compare observed mean PV correlation along the fitted PV shift line to shuffled statistics.

## Make A New Appendix Figure

Create a new figure named:

`fig_appx_pv_calculation_recipe.svg`

Also save:

- `fig_appx_pv_calculation_recipe.png`
- `fig_appx_pv_calculation_recipe.md`
- `fig_appx_pv_calculation_recipe.json`

Save all outputs in:

`final_figures\Figure_01_HD_Signal_During_Goal_Directed_Navigation\support_tuning_scatter_pv`

## Layout And Caption Requirements

Design the figure for direct appendix use without manual rearrangement.

- Use a landscape layout and reserve enough right margin so the Panel A flow diagram is not clipped.
- Use panel letters A-E exactly once each.
- Reserve a bottom caption band.
- Put a concise caption at the bottom of the figure itself.
- The caption must reference panel letters, for example `A, ... B, ... C, ... D, ... E, ...`.
- Avoid text overlap, clipped labels, duplicated panel letters, and legends sitting on data.
- After saving PNG/SVG, visually inspect the exported file and update layout if anything is clipped or crowded.

## Suggested Figure Layout

Make a compact but explanatory multi-panel figure, suitable for an appendix.

Panel A: Data Flow

- Show the pipeline:
  `CellReg matched rows -> original_roi_* lookup -> matched HD-like-in-both cells -> smoothed tuning curves -> peak-normalized tuning matrix -> PV correlation matrix`
- Include a small warning callout that PV uses `original_roi_*`, not `filtered_index_*`.

Panel B: Tuning Matrix Construction

- For one representative pair, show two heatmaps:
  session 1 cells x angular bins and session 2 cells x angular bins.
- Rows are matched cells, columns are angular bins.
- Values should be peak-normalized within cell and session.
- Sort cells by session-1 preferred direction so the diagonal/shift structure is visually interpretable.

Panel C: PV Matrix Calculation

- Show a schematic or actual example of how one pixel is computed:
  correlation between column i of session 1 tuning matrix and column j of session 2 tuning matrix.
- Then show the full PV correlation matrix.
- Overlay the fitted PV shift line and annotate:
  `PV shift`, `peak correlation`, `mean correlation along shift line`, `n cells`.

Panel D: Shuffle/Null Control

- Show the circular-shift shuffle distribution for the representative pair.
- Mark the observed shift-line mean correlation.
- Annotate shuffle method and p-value.

Panel E: Three-Pair Summary

- Summarize the three rows from the existing figure JSON in a small table or dot plot:
  row label, n HD-like cells, mean delta PD, PD resultant R, PV shift, PV resultant R, peak correlation, shift-line mean correlation, shuffle p-value.
- This panel should make clear that the displayed representative pair is one of three and that the result is not single-example cherry-picking.

## Exact Values From Existing Metadata

Use these values unless the regenerated script computes identical replacements from source data:

1. `Subject 2 | same goal | 1 day apart`
   - pair: `ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr`
   - n HD-like both: 18
   - mean delta PD: 5.28 deg
   - PD resultant R: 0.969
   - PV shift: 4.31 deg
   - PV resultant R: 0.992
   - peak correlation: 0.987
   - shift-line mean correlation: 0.887
   - shuffle p: 0.000999

2. `Subject 2 | different goals | 2 days apart`
   - pair: `ROS-2172__scan9FYEJDJ6+scan9FYFQA0R__rr`
   - n HD-like both: 33
   - mean delta PD: -11.68 deg
   - PD resultant R: 0.797
   - PV shift: -17.60 deg
   - PV resultant R: 0.993
   - peak correlation: 0.913
   - shift-line mean correlation: 0.736
   - shuffle p: 0.000999

3. `Subject 1 | same goal | 1 day apart`
   - pair: `ROS-1938__scan9FSABQM4+scan9FSAVDQZ__lr`
   - n HD-like both: 18
   - mean delta PD: 132.04 deg
   - PD resultant R: 0.976
   - PV shift: 134.55 deg
   - PV resultant R: 0.976
   - peak correlation: 0.978
   - shift-line mean correlation: 0.863
   - shuffle p: 0.000999

## Reviewer Questions This Figure Must Answer

- Which cells are used in the PV calculation?
- What does one PV vector represent?
- What exactly does one matrix pixel represent?
- How were tuning curves normalized?
- Why does the PV shift relate to, but not duplicate, the PD shift?
- Does the result survive a circular-shift null test?
- Are the three displayed rows representative across session-pair contexts?

## Style Requirements

- Use the existing poster figure style as much as possible.
- Keep labels concise and reviewer-facing.
- Avoid decorative graphics. This is a methods/QC appendix figure.
- Use clear panel letters A-E.
- Use readable axis labels:
  `Session 1 angle bin`, `Session 2 angle bin`, `Matched HD-like cells`, `Peak-normalized tuning`, `PV correlation`.
- Put the key formula in plain text:
  `PVcorr(i,j) = corr(cells at angle i in session 1, cells at angle j in session 2)`

## Deliverable Metadata

The new `.json` should include:

- source script path
- source figure JSON path
- representative pair used for Panels B-D
- cell inclusion rule
- ROI mapping rule
- tuning normalization rule
- PV matrix definition
- shuffle method
- all summary values shown in Panel E

The new `.md` should briefly explain the figure in 1-2 paragraphs and list the files/scripts used.
