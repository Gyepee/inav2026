# Validated cue-absent HD-cell examples

## Question

Can five cells other than the original top-MVL examples be called HD cells under an explicit, statistically controlled operational definition?

## What the figure shows

Five curated cells from `scan9FYEJDJ6` passed all prespecified criteria. The original top-five MVL ROIs (34, 52, 60, 71, 113) were excluded before selection.

- Cell 1: `roi_0054` (ROI 54), MVL=0.677, shuffle q=0.001892, peak-Rayleigh q=1.575e-27, split-half r=0.960.
- Cell 2: `roi_0068` (ROI 68), MVL=0.678, shuffle q=0.001892, peak-Rayleigh q=3.128e-44, split-half r=0.925.
- Cell 3: `roi_0059` (ROI 59), MVL=0.691, shuffle q=0.001892, peak-Rayleigh q=6.474e-73, split-half r=0.911.
- Cell 4: `roi_0033` (ROI 33), MVL=0.689, shuffle q=0.001892, peak-Rayleigh q=8.576e-105, split-half r=0.907.
- Cell 5: `roi_0090` (ROI 90), MVL=0.599, shuffle q=0.001892, peak-Rayleigh q=9.79e-30, split-half r=0.892.

## Calculation and sample unit

The tuning curve, MVL, PD, event markers, marker sizes, angular bins, occupancy criterion, and smoothing are unchanged from the source Figure 3 pipeline. The primary significance test circularly shifted each full continuous deconvolved-activity trace relative to HD 2000 times (minimum lag 60 s), preserving each trace's autocorrelation and the observed HD/occupancy sequence. Peak-angle Rayleigh tests provide a second definition-specific check. Both test families use Benjamini-Hochberg FDR across all 212 curated ROIs in this session. Split-half stability is the Pearson correlation between independently calculated first- and second-half observed-bin tuning curves.

The statistical sample unit is one curated cell-session observation. The five panels are examples from one session, not five independent animals.

## Inclusion and exclusion

Inclusion required curated ps100 identity, MVL ≥ 0.3, shuffle q < 0.05, peak-angle Rayleigh q < 0.05, split-half r ≥ 0.3, and peak rate ≥ 0.05 Hz. The old top-five MVL cells were excluded. No visual inspection entered selection; ties were resolved by the deterministic order recorded in JSON.

## Safe interpretation

These cells can be called **HD cells under the stated operational criteria** in this corrected cue-absent session. Time-shift significance rejects tuning expected from the preserved activity autocorrelation and observed directional occupancy alone; the independent peak-angle Rayleigh test and split-half criterion add convergent validation.

## What is not claimed

This does not establish pure direction-only coding, cross-session identity, or population prevalence. Pixel-to-centimetre calibration was unavailable, so the configured 3 cm/s locomotion gate could not be applied. The figure therefore does not exclude residual behavioral-state or position covariation.

## Next question

The strongest next validation is a conditional HD model controlling jointly for position and speed, followed by repetition across sessions and subjects.

## Linked outputs

- `fig_hd1_cue_absent_validated_hd_examples.svg`
- `fig_hd1_cue_absent_validated_hd_examples.png`
- `fig_hd1_cue_absent_validated_hd_examples.json`
- `fig_hd1_cue_absent_validated_hd_examples_all_curated_cells.csv`
- `../scripts/make_validated_hd_examples.py`
