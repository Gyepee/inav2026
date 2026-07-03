# Figure 1a appendix: selection and epoch stability

This appendix explains why the Figure 1a example cells were selected. The displayed cells are consecutive rank 5-10 cells by occupancy-normalized full-session MVL among curated ps100 iscell ROIs from `scan9FYEJDJ6`, not individually hand-picked examples. Rank 5 intentionally overlaps the earlier top-five reference panel as a handoff point.

Search is `trial_start_time_s <= t < trigger_time_s`; goal-directed navigation is `trigger_time_s <= t <= reward_time_s`. The same actual poster cells are recomputed in both epochs.

Trajectory circles mark local high-activity peaks in the deconvolved calcium trace, selected at or above the within-cell 97th percentile with at least 4 imaging frames between peaks. Marker size is a within-cell relative amplitude display transform and is not an absolute spike count.

These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.
