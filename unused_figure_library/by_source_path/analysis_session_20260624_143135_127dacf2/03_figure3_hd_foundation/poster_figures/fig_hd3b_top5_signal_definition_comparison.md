# HD tuning under three neural-signal definitions

The same five cells are recomputed using three definitions.

1. **Continuous amplitude:** occupancy-normalized deconvolved calcium-activity amplitude from every valid frame. This matches the default V4 `raw_rate` tuning mode.
2. **Peak amplitude:** local peaks selected at the within-cell 97th percentile with ≥4-frame separation; only selected frames retain their deconvolved amplitude.
3. **Peak occurrence:** the same selected peaks are coded as binary 1, so the curve reflects occupancy-normalized peak occurrence rather than amplitude.

All curves are peak-normalized for visual shape comparison only. JSON stores unnormalized MVL, PD, peak threshold, event count, and valid-bin count. This review figure allows the final poster definition to be chosen explicitly rather than implied.
