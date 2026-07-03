# Deconvolved calcium-activity marker explanation

## Purpose

This figure explains how the trajectory dots are derived. They are not directly recorded electrophysiological action potentials.

## A. Event selection

The source is the corrected `neural.h5/spike_rate` deconvolved calcium-activity amplitude trace. A displayed point must be a local maximum at or above the within-cell 97th percentile, with at least 4 imaging frames between selected peaks.

In plain language, the trajectory markers use **selected peak amplitudes**. Peak locations are detected first; their amplitudes are then normalized only for marker-size visualization and are plotted with a nonlinear square-root scaling. This display transformation does not redefine the neural signal used by the default continuous-amplitude tuning curve or MVL calculation.

## B. Marker area

For selected peaks, amplitudes are normalized within that cell using the 5th–95th percentile range. Values are clipped to 0–1, square-root compressed (`gamma=0.5`), then mapped to 3–90 pt². Size therefore communicates relative deconvolved-activity amplitude within one cell; it is not an absolute spike count and should not be compared quantitatively between cells.

```text
lo, hi = 5th and 95th percentiles of all selected-event amplitudes in the cell
u = clip((amplitude - lo) / (hi - lo), 0, 1)
marker_area = 3 + (90 - 3) * sqrt(u)  [pt²]
```

The trace-window panel and the trajectory panel both use the same p05/p95 bounds computed from all selected events in the current cell. Thus the display curve is fixed in dimensionless relative-amplitude space (0 = cell p05, 1 = cell p95), even when Suite2p changes the raw amplitude scale.

## Example-cell selection

The example is selected anew from the current dataset: **highest full-session amplitude-based MVL among curated iscell ROIs**. A fixed ROI index is not reused across Suite2p parameter sets because re-extraction does not preserve ROI identity.

## C. Position and color

Marker position is the tracked body-middle coordinate at the selected frame. Marker color is instantaneous neck→nose head direction. The cyclic color wheel uses the same convention as the polar tuning plot: 0° at the top and angles increasing clockwise. Markers have no outline.

## Poster legend

> Circles mark local high-activity peaks in the deconvolved calcium trace (≥97th percentile; ≥4-frame separation). Marker area scales with within-cell deconvolved-activity amplitude after 5th–95th percentile normalization and square-root compression; color indicates instantaneous head direction. Markers are shown without outlines.
