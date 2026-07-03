# Angular occupancy QC

## What is the occupancy criterion?

For each 6° head-direction bin, occupancy is the amount of valid tracked time spent facing that direction. The current criterion requires at least **50 imaging frames per bin**. A bin below this threshold is insufficiently sampled; it is not interpreted as zero neural activity.

## Figure

- Left: occupancy seconds for all 12 corrected neural-complete sessions.
- Right: percentage of 60 angular bins meeting the ≥50-frame criterion.
- Pose frames require nose, neck, and body-middle likelihood ≥0.6.
- No locomotion-speed gate is applied in this exploratory QC because pixel-to-cm calibration is unavailable.

## Poster use

Show this QC once. Individual HD-cell panels do not need a repeated occupancy subplot. Their display curve may interpolate undersampled bins for visual continuity, while MVL/PD calculations continue to exclude those bins.
