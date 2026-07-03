# Additional HD cells: Rayleigh-only significance

## Question

Which next five non-overlapping cells pass a single conventional HD-direction significance test?

## Observation

- Cell 6: `roi_0092` (ROI 92), MVL=0.413, Rayleigh p=1.735e-76, BH-FDR q=7.355e-75, split-half r=0.883.
- Cell 7: `roi_0193` (ROI 193), MVL=0.429, Rayleigh p=4.565e-63, BH-FDR q=1.383e-61, split-half r=0.802.
- Cell 8: `roi_0122` (ROI 122), MVL=0.597, Rayleigh p=8.936e-62, BH-FDR q=2.368e-60, split-half r=0.813.
- Cell 9: `roi_0038` (ROI 38), MVL=0.622, Rayleigh p=1.720e-57, BH-FDR q=4.052e-56, split-half r=0.891.
- Cell 10: `roi_0040` (ROI 40), MVL=0.456, Rayleigh p=5.077e-56, BH-FDR q=1.076e-54, split-half r=0.757.

## Calculation and sample unit

The sole inferential test is a one-sample Rayleigh test of head-direction angles at the cell's local high-activity peaks. P-values are BH-FDR corrected across all 212 curated cells in `scan9FYEJDJ6`. MVL, split-half correlation, and peak rate are retained as effect-size, reproducibility, and activity-quality criteria—not additional significance tests. The sample unit is one curated cell-session observation.

## Inclusion and exclusion

Required: curated ps100 ROI, MVL ≥ 0.3, Rayleigh q < 0.05, split-half r ≥ 0.3, and peak rate ≥ 0.05 Hz. The original top-MVL five and the preceding five validated examples were excluded before ranking.

## Safe interpretation

These are additional HD cells under the stated operational definition, with each cell's corrected Rayleigh significance printed directly on the polar panel.

## Not claimed

Rayleigh significance alone does not prove direction-only coding or eliminate position and state covariates. No calibrated 3 cm/s filter was available.

## Improvement

A conditional direction-versus-position model would be the next stronger analysis if pure directional selectivity is required.

## Linked outputs

- `fig_hd1_cue_absent_rayleigh_next5.svg`
- `fig_hd1_cue_absent_rayleigh_next5.png`
- `fig_hd1_cue_absent_rayleigh_next5.json`
- `fig_hd1_cue_absent_rayleigh_next5_all_curated_cells.csv`
- `../scripts/make_rayleigh_next5.py`
