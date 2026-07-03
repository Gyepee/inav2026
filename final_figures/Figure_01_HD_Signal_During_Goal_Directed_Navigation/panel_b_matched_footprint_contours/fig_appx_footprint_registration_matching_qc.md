# Figure 1b appendix: footprint registration and matching QC

This appendix explains how the matched-footprint contour panel is built and audited for the target pair `ROS-2172__scan9FYF7CZS+scan9FYFQA0R__lr`.

Panel A shows the registration and identity-mapping pipeline. Panel B recreates the target learning-recall footprint map in CellReg-corrected/common coordinates. Panel C reports the HD-like status counts and MVL >= 0.3 context. Panel D reports CellReg P_same as registration QC. Panel E audits representative filtered indices against original aligned-database ROI IDs.

Target counts: 68 matched identities were HD-like in either session; 35 were HD-like in both sessions, 16 were learning-only, and 17 were recall-only. Color encodes whether a matched identity met the exploratory HD-like MVL threshold in both sessions, learning only, or recall only; it does not encode CellReg P_same.

Footprint contours are shown after CellReg alignment in a common registered coordinate system. Matched identities were then linked back to the aligned-database ROI IDs through the curated Suite2p cell_idx mapping before joining with HD tuning metrics.

CellReg P_same is a model-based registration certainty, not a biological identity proof. The appendix therefore reports it as QC rather than using it as a categorical label.
