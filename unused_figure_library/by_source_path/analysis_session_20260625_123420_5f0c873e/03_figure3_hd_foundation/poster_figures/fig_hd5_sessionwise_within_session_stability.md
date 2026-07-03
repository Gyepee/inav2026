# Session-wise within-session stability

## What each symbol means

- Each colored point is one **cell-session observation**, jittered only horizontally within its own session.
- The black diamond is that session's median absolute PD difference; the vertical black bar is its interquartile range.
- The dashed line is the median of the session medians, giving each session equal weight; it is descriptive only.
- `n` is the number of curated, full-session MVL-selected cell-session observations in that session.
- `bins≥` is the minimum number of 6° angular bins meeting the ≥50-frame occupancy criterion in both compared segments.

## Cell terminology and inclusion

Cells are restricted to the visually curated ps100 iscell set and full-session occupancy-normalized MVL ≥0.3. They are therefore called **exploratory MVL-selected HD-like candidates**, not definitively classified HD cells, because a calibrated locomotion-speed gate and Rayleigh/time-shift-shuffle validation are still pending.

## Interpretation

This figure can answer whether the observed stability distribution differs descriptively among sessions with different learning/recall roles and goal ports. It does not by itself test a task-role or goal-port effect: cells are nested within sessions and subjects, the design is unbalanced, and some behavioral epochs have lower directional coverage.

## Temporal split-half

| Session | Role | Goal | n | Median | IQR | Min valid bins |
|---|---|---:|---:|---:|---:|---:|
| scan9FSABQM4 | learning | 3 | 41 | 14.9° | 9.8–18.0° | 60/60 |
| scan9FSAVDQZ | recall | 3 | 40 | 5.6° | 2.4–9.6° | 60/60 |
| scan9FY9XM9H | learning | 8 | 49 | 10.8° | 2.7–19.4° | 56/60 |
| scan9FYAG8VR | recall | 8 | 52 | 7.7° | 3.8–13.4° | 60/60 |
| scan9FYDY13E | learning | 1 | 39 | 5.8° | 3.5–9.0° | 60/60 |
| scan9FYEJDJ6 | recall | 1 | 57 | 7.3° | 2.5–20.4° | 60/60 |
| scan9FYF7CZS | learning | 3 | 65 | 9.5° | 4.7–20.9° | 59/60 |
| scan9FYFQA0R | recall | 3 | 69 | 5.4° | 3.7–13.7° | 59/60 |

## Search vs goal-directed navigation

| Session | Role | Goal | n | Median | IQR | Min valid bins |
|---|---|---:|---:|---:|---:|---:|
| scan9FSABQM4 | learning | 3 | 41 | 10.1° | 5.0–16.5° | 52/60 |
| scan9FSAVDQZ | recall | 3 | 40 | 6.3° | 3.5–11.2° | 60/60 |
| scan9FY9XM9H | learning | 8 | 49 | 30.0° | 11.6–46.1° | 38/60 |
| scan9FYAG8VR | recall | 8 | 52 | 8.0° | 5.2–19.1° | 56/60 |
| scan9FYDY13E | learning | 1 | 39 | 9.9° | 3.8–14.1° | 50/60 |
| scan9FYEJDJ6 | recall | 1 | 57 | 8.5° | 2.7–19.1° | 60/60 |
| scan9FYF7CZS | learning | 3 | 65 | 33.6° | 7.8–65.6° | 36/60 |
| scan9FYFQA0R | recall | 3 | 69 | 18.0° | 7.3–68.1° | 38/60 |

