# Figure 5 — ps100 curated across-session organization

## Inputs and mapping

- Neural tuning: `aligned_datasets_ps100/`
- Registration: `cellreg/CellRegPrepV2_Curated_ps100/`
- Mapping: `CellReg 1-based curated position → cell_idx.npy → full aligned ps100 ROI index`

Direct CellReg-index access to the full ROI table is prohibited.

## Current learning–recall result

Eligible pairs using all visually curated matches that meet exploratory MVL≥0.3 in both sessions:

| Pair | n HD-both | mean ΔPD | R | median \|ΔPD\| |
|---|---:|---:|---:|---:|
| ROS-1938 goal 3 | 18 | +132.0° | 0.976 | 131.6° |
| ROS-2172 goal 8 | 16 | +39.6° | 0.928 | 42.4° |
| ROS-2172 goal 1 | 18 | +5.3° | 0.969 | 5.7° |
| ROS-2172 goal 3 | 35 | −3.7° | 0.969 | 7.4° |

The goal-4 learning–recall pair is retained in neural accounting but is not eligible for learned-goal memory interpretation.

## Panels

- `fig_f5_1_ps100_curated_lr_pd_alignment`: four eligible learning–recall PD scatter panels
- `fig_f5_2_ps100_pair_rotation_coherence`: session-pair circular mean shift versus resultant R
- `fig_f5_3_ps100_matched_tuning_examples`: four coherent-rotation and four stable matched-cell tuning examples

Black-outlined cells pass `P_same≥0.95`; translucent cells show the complete visually curated CellReg match set. Pair-level conclusions are reported with both scopes in CSV.

## Limitations

HD classification remains exploratory pending calibrated speed filtering, shuffle/Rayleigh validation, and a finalized within-session inclusion rule. Pair types differ in elapsed time and behavioral context, so learning–learning and recall–recall points are descriptive rather than a causal goal-change comparison.

