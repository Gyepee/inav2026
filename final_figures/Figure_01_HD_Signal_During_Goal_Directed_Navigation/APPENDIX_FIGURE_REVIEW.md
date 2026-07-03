# Appendix Figure Review

Generated appendix figures checked in this pass.

## Panel A - Selection And Epoch Stability

File:

- `panel_a_example_hd_cells/fig_appx_hd_ranks05_to10_selection_epoch_stability.png`

Assessment:

- Content is scientifically useful: it clearly states that the displayed cells are consecutive rank 5-10 MVL-ranked cells and recomputes the same actual cells across search and goal-navigation epochs.
- Layout polish applied: panel letters now run A-E without duplication, the legend no longer overlaps the polar titles, and a bottom caption references Panels A-E.

## Panel A - Occupancy-Bias QC

File:

- `panel_a_example_hd_cells/fig_appx_hd_ranks05_to10_occupancy_bias_qc.png`

Assessment:

- Content is strong for the likely occupancy-bias question: it shows 60/60 valid bins and compares occupancy, raw/binwise activity integral, and occupancy-normalized tuning for the actual rank 5-10 cells.
- Layout polish applied: the Panel B heading was shortened to avoid overlap with the cell-level subplot titles, and a bottom caption references Panels A-D.

## Support Tuning Scatter PV - PV Calculation Recipe

File:

- `support_tuning_scatter_pv/fig_appx_pv_calculation_recipe.png`

Assessment:

- Content is strong: the figure explains inclusion, original ROI mapping, peak normalization, PV matrix pixels, shuffle null, and three-pair summary.
- Layout polish applied: Panel A flow boxes were shifted/shrunk to avoid clipping, and a bottom caption keyed to Panels A-E was added.

## Panel B - Footprint Registration And Matching QC

File:

- `panel_b_matched_footprint_contours/fig_appx_footprint_registration_matching_qc.png`

Assessment:

- Content is strong: it shows the registration pipeline, target pair footprint map, category counts, MVL context, CellReg QC, and mapping audit.
- The new bottom-caption rule is implemented, and panel letters A-E are used once each.
- Layout polish applied: the caption band was expanded and the legend was moved away from the methods text.

## Prompt Policy Going Forward

New prompts should ask the agent to:

- design the figure so no manual rearrangement is needed,
- reserve bottom margin for a concise embedded caption,
- write the caption at the bottom of the figure itself,
- reference panel letters in the caption,
- check the exported PNG/SVG for clipped text, duplicated panel letters, and label/caption collisions.
