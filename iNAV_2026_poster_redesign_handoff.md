# Handoff: iNAV 2026 Poster Redesign

## Current poster direction

The poster should preserve the submitted iNAV abstract topic, but avoid overclaiming the original stability result. The strongest current framing is:

> gRSC contains trackable head-direction representations whose organization can persist, rotate coherently, or reorganize across task conditions. Existing learning–recall data establish the analysis framework, and the new same-goal versus changed-goal protocol will test whether these representational changes relate to true goal updating.

Recommended title:

> **Stability and Reorganization of gRSC Representations Across Learning, Navigation, and Goal Updating**

This keeps the spirit of the submitted abstract while making “stability” a question/axis of analysis rather than a settled conclusion.

## Overall poster spine

```text
Question
→ task design
→ existing learning–recall dataset
→ analysis foundations/results A–C
→ limitation of learning–recall design
→ new goal-updating protocol
→ interim behavior
→ future imaging
```

The key strategic choice is to use the existing learning–recall dataset not as proof of goal updating, but as the foundation for quantifying:

1. within-session HD reliability,
2. longitudinal cell tracking,
3. across-session HD alignment/reorganization.

These same analyses will also be required for the future goal-updating imaging experiment, so they remain highly relevant.

## Panel 1. Introduction / Question

### Panel title

**How stable are gRSC navigation representations across changing task demands?**

### Text

The granular retrosplenial cortex contributes to spatial navigation and memory and contains neurons tuned to head direction. However, it remains unclear whether gRSC representations remain stable across learning and recall, or reorganize when cue conditions and goals change.

Here, we combine longitudinal Mini2P calcium imaging with goal-directed navigation to ask how gRSC representations are preserved, shifted, or reorganized across task conditions.

### Needed figure

- gRSC brain schematic
- simple conceptual diagram: HD / cue / goal / behavior inputs into gRSC
- cartoon of three possible outcomes: stable, coherent shift, reorganized

## Panel 2. Task design

### Panel title

**Eight-port navigation task for cue-guided and memory-guided goal selection**

### Text

Mice navigated in a circular arena with eight reward ports. Each trial began when the mouse entered a projected trigger zone, after which it navigated to the currently rewarded port. Visual LED cues were used to instruct the rewarded goal, while cue-absent trials tested memory-guided navigation.

### Needed figure

Reuse the existing arena schematic if possible.

Include:

- circular arena
- eight reward ports
- projected trigger zone
- LED-cued rewarded port
- mouse trajectory
- lick/reward outcome
- trial flow: trigger → navigate → port choice → reward/error

This arena figure can remain one of the anchor figures for the poster.

## Panel 3. Existing learning–recall dataset

### Panel title

**Original learning–recall paradigm provides longitudinal gRSC imaging data**

### Text

In the original dataset, mice alternated between cue-guided learning and cue-absent recall of the same rewarded location. Goal locations were reassigned across cycles, and gRSC neurons were recorded longitudinally using prism-based Mini2P imaging.

This dataset does not isolate true goal updating, but provides a baseline for quantifying HD tuning, longitudinal tracking, and representational stability across cue and memory conditions.

### Needed figure

Learning–recall timeline:

```text
Learning: LED-cued goal A
↓
Recall: cue-absent navigation to same goal A
↓
Next cycle: new goal location
```

Also include:

- Mini2P / prism icon
- FOV or longitudinal recording icon
- cue condition labels

## Panel 4. A — Within-session HD reliability

### Panel title

**A. HD tuning is quantified against within-session reliability**

### Text

To interpret across-session changes, we first assessed whether HD tuning was reliable within individual sessions. Split-session analyses provide a baseline for distinguishing stable tuning from noise or sampling variability.

### Needed figure

- example HD polar tuning curve
- first-half vs second-half tuning curve
- split-half ΔPD distribution
- tuning reliability / MVL / HD score

### Poster claim

> Reliable within-session tuning provides the baseline for interpreting longitudinal changes.

This is needed for both the existing learning–recall dataset and future goal-updating imaging.

## Panel 5. B — Longitudinal cell tracking

### Panel title

**B. Prism-based Mini2P imaging enables longitudinal tracking of gRSC neurons**

### Text

Matched fields of view and ROI registration allowed candidate gRSC neurons to be followed across learning and recall sessions. This enables cell-wise comparison of tuning strength, preferred direction, and HD identity across task conditions.

### Needed figure

- FOV session 1
- FOV session 2
- matched ROI overlay
- example matched cells
- number of matched cells/session pairs

### Poster claim

> The same gRSC neurons can be tracked across sessions, allowing cell-wise tests of representational stability and reorganization.

## Panel 6. C — Across-session HD alignment / reorganization

### Panel title

**C. Tracked HD representations can remain aligned or reorganize across session pairs**

### Text

Across matched learning–recall session pairs, HD preferred directions were not uniformly stable. Some pairs showed preserved alignment, whereas others showed coherent population-level shifts or more heterogeneous changes. Therefore, stability should be evaluated using both absolute preferred-direction change and population-level coherence.

### Needed figure

Show three representative session-pair outcomes if possible:

1. Stable pair
   - PD session 1 vs session 2
   - small circular mean ΔPD
   - high resultant R

2. Coherent rotation pair
   - shifted diagonal
   - large circular mean ΔPD
   - high resultant R

3. Heterogeneous/reorganized pair
   - scattered changes
   - lower resultant R

Useful metrics to display:

- `|ΔPD|`
- circular mean `ΔPD`
- resultant `R`
- HD maintained / not maintained
- MVL change
- behavioral accuracy

### Poster claim

> gRSC HD representations can remain organized across sessions, but absolute preferred direction is not uniformly stable.

This is the main updated result framing.

## Panel 7. Limitation / transition to goal updating

### Panel title

**Learning–recall data motivate, but do not isolate, goal updating**

### Text

The original learning–recall paradigm compared cue-guided and cue-absent navigation to the same goal. Although goal locations changed across cycles, the design was not optimized to isolate within-day updating to a newly assigned goal. Therefore, neural changes in this dataset cannot yet be interpreted as goal-update-specific.

### Needed figure

Small schematic:

```text
Original:
Learning A → Recall A
Next cycle B → Recall B

Missing comparison:
Same-day A → A versus A → B
```

### Poster claim

> A controlled same-goal versus changed-goal design is needed to separate goal updating from session drift, cue condition, and time-within-day effects.

## Panel 8. New goal-updating protocol + interim behavior

### Panel title

**New same-goal versus changed-goal protocol tests goal updating directly**

### Text

We are now validating a within-day protocol that matches session number, cue timing, rest intervals, and time-within-day structure across same-goal and changed-goal days. Same-goal days test retention of an instructed goal, whereas changed-goal days test updating from an initial to a newly instructed rewarded port.

Preliminary behavior-only sessions show that mice can retain the initial goal and shift toward the updated goal after a transient post-switch cost. This provides the behavioral basis for future longitudinal gRSC imaging during true goal updating.

### Needed figure

Design timeline:

```text
Same-goal day:
S1 cue A → uncued A | S2 uncued A | S3 cue A → uncued A | S4 uncued A

Changed-goal day:
S1 cue A → uncued A | S2 uncued A | S3 cue B → uncued B | S4 uncued B
```

Interim behavior plot:

- x-axis: Sessions 1–4
- y-axis: first-choice accuracy
- color or grouping: same-goal vs changed-goal / initial vs updated goal
- overlay or second panel: previous-goal choices in S3/S4
- include completed trials if space allows

### Poster claim

> Behavioral validation supports the feasibility of testing whether gRSC representations are preserved, rotated, or reorganized during true goal updating.

Use cautious wording: “behavioral validation ongoing” or “initial validation supports feasibility,” not “fully validated” unless later data support that.

## Final conclusion box

### Panel title

**Working model**

### Text

Existing learning–recall imaging establishes the analysis framework for measuring gRSC HD reliability, longitudinal tracking, and across-session alignment. Preliminary results suggest that gRSC HD representations can be stable in some session pairs but can also rotate coherently or reorganize. The new same-goal versus changed-goal protocol will test whether such changes are linked to goal updating and how they relate to behavioral flexibility.

Short version:

> gRSC contains trackable HD representations whose organization can persist, rotate, or reorganize across task conditions. Ongoing goal-update experiments will test how these representational changes relate to flexible navigation behavior.

## Recommended 3-column layout

```text
LEFT
1. Introduction / question
2. Eight-port task
3. Existing learning–recall dataset

MIDDLE
4. A. Within-session HD reliability
5. B. Longitudinal tracking
6. C. Across-session alignment / reorganization

RIGHT
7. Limitation of learning–recall design
8. New same-goal vs changed-goal protocol
9. Interim behavior + future imaging
10. Working model
```

## Key wording constraints

Safe:

- “tracked HD representations”
- “some session pairs showed stable alignment”
- “some session pairs showed coherent population-level shifts”
- “absolute preferred direction was not uniformly stable”
- “learning–recall data motivate, but do not isolate, goal updating”
- “behavioral validation supports feasibility”

Avoid:

- “gRSC HD representations are stable across learning, recall, and goal updating”
- “goal updating caused HD remapping”
- “gRSC encodes the updated goal location”
- “learning versus recall caused coherent shifts”
- “fully validated goal-update protocol,” unless later data justify it

## Relationship to submitted abstract

The submitted abstract title was:

> Stability of Spatial and Non-Spatial Representations in Granular Retrosplenial Cortex Across Learning, Navigation, and Goal Updating

The poster can remain close to this by using:

> Stability and Reorganization of gRSC Representations Across Learning, Navigation, and Goal Updating

This preserves continuity with the accepted abstract while making the updated interpretation more honest and flexible.
