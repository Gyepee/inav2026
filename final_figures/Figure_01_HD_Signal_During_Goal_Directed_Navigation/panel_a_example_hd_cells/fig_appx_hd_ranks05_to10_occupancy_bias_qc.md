# Figure 1a appendix: occupancy-bias QC

This appendix checks whether biased head-direction occupancy could explain the rank 5-10 example-cell tuning. The session-level occupancy panel shows that `scan9FYEJDJ6` has all 60/60 angular bins above the 50-frame criterion.

For each actual poster cell, the figure compares occupancy, raw/binwise deconvolved activity integral, and occupancy-normalized tuning. The visual message is that tuning is computed as activity per occupied time rather than raw time spent facing a direction.

HD tuning was computed from occupancy-normalized deconvolved calcium activity across 60 head-direction bins. A bin was considered sufficiently sampled when it had at least 50 imaging frames. The displayed rank 5-10 example cells all had 60/60 valid bins in the source session, reducing concern that a missing-angle occupancy gap created the tuning profile.

Display curves may be smoothed/interpolated for visual continuity, but MVL/PD are computed from observed occupancy-normalized bin weights with low-occupancy bins excluded.

These examples are best described as exploratory MVL-selected HD-like candidates until speed-gated Rayleigh or time-shift-shuffle validation is added.
