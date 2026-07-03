# iNAV 2026 Poster: Figure Build Plan

Date: 2026-06-21  
Poster file: `/home/jisooj/Workspace/iNAV_poster_2026.svg`

## Current poster flow

Current intended story:

1. **Intro**
2. **Task design**
3. **MINI2P via Microprism**
4. **Longitudinal representation of gRSC during goal-directed navigation**
   - explain the repeated two-day same-goal cycle
   - show cue-guided learning vs memory-guided recall
   - introduce HD-tuned cells as the first longitudinal readout
   - then show stability / coherent shift / reorganization-style results

The poster should feel like a polished, paper-style story rather than a methods dump. The task platform and imaging method are there to support the main result: **gRSC representations can be tracked longitudinally during goal-directed navigation, and HD tuning provides an initial readout for stability/reorganization.**

## Current SVG status

The SVG already contains:

- submitted abstract title:
  - **Stability of Spatial and Non-Spatial Representations in Granular Retrosplenial Cortex Across Learning, Navigation, and Goal Updating**
- updated Intro text
- updated Task design text
- updated MINI2P via Microprism text
- initial two-day same-goal navigation pair text

The SVG still contains old 2024 poster remnants that should be removed or replaced later:

- `GAD2-IRES-Cre`
- old `CA1` / `AAV-GCaMP8s in CA1` context
- old microprism caption mentioning GAD-Cre / axons
- old trial labels that may need cleaning: `searchingtrigger zone`, `searchingreward port`, etc.
- old headings such as `METHOD:` and possibly `Conclusion and Future Plans` if they no longer fit the layout

## Nature figure preparation guide

**Official specifications:** https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/

Key requirements extracted from the guide:
- Font: Arial only (sans-serif)
- for Poster Making - figure text 18 pt (body text will be 28)
- Text must remain **editable** — do not outline fonts → use `svg.fonttype: "none"` in matplotlib
- Color space: RGB
- **Line weights: 0.25–1 pt** (matplotlib `lw` 0.25–1.0)
- Forbidden: grid lines, drop shadows, gradients, patterns, colored text, decorative elements
- Required in data plots: axis lines, tick marks, labeled axes with units
- Use color-blind accessible palette (Nature official):
  - Blue: `#0072b2`
  - Vermillion: `#d55e00`
  - Sky blue: `#56b4e9`
  - Orange: `#e69f00`
  - Bluish green: `#009e73`
  - Yellow: `#f0e442`
  - Reddish purple: `#cc79a7`
- **Figure format: each figure is an independent SVG** — poster에 자유롭게 배치 가능하도록
- **Provenance: 각 SVG와 함께 companion `.json` 메타데이터 파일 저장** (아래 규격 참고)

## Figure provenance / metadata 규격

각 SVG 파일 생성 시 동일 경로에 `<figname>.json` 파일을 함께 저장한다.

```json
{
  "figure_id": "fig_hd_tuning_examples",
  "description": "HD-tuned gRSC cell examples — polar tuning curves for stable and coherently shifted pairs",
  "output_svg": "/home/jisooj/Workspace/fig_hd_tuning_examples.svg",
  "generated_by": "/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/preliminary_hd_structure/make_inav_fig4_hd_tuning.py",
  "generated_at": "2026-06-21T...",
  "data_sources": [
    ".../AcrossDayTuningDecomposition/20260428/220850.../csv/per_cell_tuning_curves.csv",
    ".../AcrossDayTuningDecomposition/20260428/220850.../csv/per_cell_decomposition.csv"
  ],
  "key_parameters": {
    "pairs_shown": ["scan9FYF7CZS__scan9FYFQA0R", "scan9FSABQM4__scan9FSAVDQZ"],
    "n_cells_stable": 34,
    "n_cells_shifted": 18
  },
  "style": {
    "font": "Arial",
    "colors": {"session1": "#0072b2", "session2": "#d55e00"},
    "svg_fonttype": "none"
  },
  "poster_notes": "2-group layout: stable alignment left, coherent shift right. No suptitle."
}
```

이 json 파일은 각 스크립트 끝에서 자동 생성된다.

## Overall visual style: Nature-style figure direction

Use a clean, restrained style:

- white background
- minimal outlines
- thin but visible strokes
- limited color palette
- avoid 3D effects, heavy shadows, gradients, decorative icons
- all plots should look like they could sit in a Nature/Neuron/Cell figure

Recommended palette:

- black / dark gray: core outlines and text
- light gray: context/background elements
- blue: cue-guided learning / goal A / session 1
- orange: memory-guided recall or changed goal / goal B, depending on panel
- muted purple or teal: matched ROIs / example cells if needed

Typography:

- use one sans-serif font throughout, e.g. Arial/Helvetica-like
- panel titles short and bold
- axis labels concise
- avoid long figure captions inside the figure
- use small callouts rather than paragraphs inside figure panels

Plot conventions:

- export as SVG whenever possible
- use consistent line widths
- use consistent session colors
- avoid rainbow colormaps unless there is a real circular variable
- for head direction, circular color wheel is acceptable but keep it subtle

## Figure priority for today

### Must make today

1. **Figure 1: Task platform schematic**
2. **Figure 2: MINI2P via Microprism schematic / imaging access panel**
3. **Figure 3: Two-day same-goal navigation cycle schematic**
4. **Figure 4: HD-tuned gRSC cell examples**
5. **Figure 5: Across-session HD alignment examples**

### Nice if time

6. **Figure 6: Summary metric strip**
   - same-goal / changed-goal or pair-level summary
   - must be cautious and descriptive, not overclaimed

## Panel 1. Intro

### Current text

> Successful navigation requires neural computations that are stable enough to guide behavior while flexibly adjusting actions toward changing goals. The gRSC integrates spatial and non-spatial information relevant for navigation, but it remains unclear how this activity is maintained or reorganized across learning, navigation, and goal updating. Here, we use head-direction tuning as an initial longitudinal readout and as a foundation for future analyses of broader task variables.

### Figure requirement

No dedicated intro figure is necessary. The task schematic immediately below can serve as the first visual anchor.

### Notes

Keep this section text-only unless there is extra space. Do not add a brain/cartoon schematic unless the poster feels visually empty.

## Panel 2. Task design

### Current / proposed title

**Experimental Design**

Possible better title:

> **Flexible eight-port navigation task**

or:

> **Automated eight-port arena for goal-directed navigation**

### Current text

> Mice navigated in an automated circular arena with eight LED reward ports, overhead tracking, auditory cues, and projected floor trigger zones. Each trial began at a randomly positioned trigger zone, after which the mouse selected the currently assigned rewarded goal. Independent LED and reward control allowed cue availability and goal assignment to vary across sessions, supporting both cue-guided learning / memory-guided recall cycles and within-day goal-updating schedules.

This text is good and should stay close to this.

### Figure 1: Task platform schematic

Purpose:

Show that this is not just an arena, but a flexible automated task environment where cue availability and goal assignment can be controlled.

Required elements:

- circular arena
- eight ports
- LED at each port
- currently assigned rewarded goal
- randomly positioned trigger zone projected onto the arena floor
- mouse trajectory from trigger zone to goal port
- overhead camera
- projector / beamer
- speaker / auditory cue, if visually clean
- reward / lick port indication

Suggested layout:

```text
small side/exploded schematic:
camera
projector/beamer
speaker
        ↓
top-view arena:
8 LED ports + random trigger zone + trajectory
```

Labels to include:

- `overhead tracking`
- `projected trigger zone`
- `8 LED reward ports`
- `assigned rewarded goal`
- `free navigation`

Avoid:

- too many arrows
- cartoonish equipment
- old text fragments from the 2024 poster

### Figure 1 caption-style label

> Independently controlled LEDs and rewards allow cue availability and goal assignment to vary across sessions.

## Panel 3. MINI2P via Microprism

### Current title

**MINI2P via Microprism**

### Current text

> A chronically implanted microprism provides optical access to the dorsal granular retrosplenial cortex during freely moving behavior. MINI2P calcium imaging through the prism allows gRSC activity to be recorded repeatedly across learning and recall sessions.

This is good.

### Figure 2: Microprism / imaging access panel

Purpose:

Show where and how gRSC was imaged, and make the longitudinal recording logic credible.

Required elements:

1. **Implant schematic**
   - headbar
   - microprism
   - target: dorsal gRSC
   - MINI2P objective/access direction

2. **Example FOV**
   - mean fluorescence image or representative imaging plane
   - ROI outlines if available
   - scale bar if possible

3. **Repeated access / matched field idea**
   - either same FOV across sessions
   - or simple overlay showing matched ROIs

If space is limited, combine 2 and 3:

```text
microprism schematic → example gRSC FOV with ROI overlay
```

### Text or labels inside figure

- `chronic microprism`
- `gRSC`
- `MINI2P`
- `repeated FOV access`
- `matched ROIs`

### Remove / avoid

- old CA1-specific labels
- `GAD2-IRES-Cre`
- `AAV-GCaMP8s in CA1`
- hippocampal axon language
- anything implying the current poster is about hippocampal/thalamic input manipulation

### Figure 2 caption-style label

> Chronic prism access enabled repeated gRSC calcium imaging during freely moving navigation.

## Panel 4. Longitudinal representation of gRSC during goal-directed navigation

This is the next major content block. It should first explain the schedule used for the currently available imaging data, then immediately show that HD-tuned cells were observed.

### Better title options

Current conceptual title:

> **Longitudinal representation of gRSC during goal-directed navigation**

Possible polished titles:

1. **Longitudinal gRSC imaging across cue-guided learning and memory-guided recall**
2. **Two-day same-goal navigation cycles reveal HD-tuned gRSC neurons**
3. **Tracking gRSC representations across cue-guided and memory-guided navigation**

Recommended title:

> **Tracking gRSC representations across cue-guided and memory-guided navigation**

This avoids making the panel sound HD-only while allowing HD to be the first readout.

### Proposed text for this panel

Use this text or a shortened version:

> We recorded gRSC activity during repeated two-day same-goal navigation cycles. Day 1 used an LED cue to instruct a newly assigned rewarded port, whereas Day 2 tested memory-guided navigation to the same port without visual guidance. During these goal-directed sessions, a subset of gRSC neurons showed head-direction tuning, providing an initial readout for longitudinal representational stability and reorganization.

Shorter version:

> gRSC activity was recorded during repeated two-day same-goal navigation cycles. Day 1 used an LED cue to instruct a newly assigned goal, whereas Day 2 tested memory-guided navigation to the same goal without visual guidance. A subset of gRSC neurons showed HD tuning, providing an initial longitudinal readout of representational stability and reorganization.

### Figure 3: Two-day same-goal cycle schematic

Purpose:

Avoid the ambiguous internal phrase “learning–recall” by explicitly showing:

- cue-guided learning
- memory-guided recall
- same goal within pair
- new goal across cycles

Required elements:

```text
Cycle n
Day 1: cue-guided learning of goal A
Day 2: memory-guided recall of goal A

Cycle n+1
Day 1: cue-guided learning of goal B
Day 2: memory-guided recall of goal B
```

Important labels:

- `same goal within 2-day pair`
- `new goal across cycles`
- `LED cue on`
- `no visual guidance`
- `Mini2P recording`

Visual encoding:

- goal A: blue
- goal B: orange
- cue on: small LED glow / icon
- cue absent: gray/no LED icon
- same-goal pair: bracket connecting Day 1 and Day 2

Avoid:

- using only the label `learning → recall`
- making it look like the goal updates within the two-day pair
- implying this design directly isolates within-day goal updating

### Figure 3 caption-style label

> Within each two-day pair, the goal stayed constant; across cycles, a new goal was assigned.

## Figure 4. HD-tuned gRSC cell examples

This figure should sit near the two-day cycle schematic, either within the same large panel or immediately below it.

### Purpose

Show the first concrete result:

> During goal-directed navigation, a subset of gRSC neurons showed head-direction tuning.

### Required elements

- 2–4 example HD-tuned cells
- polar tuning curves
- preferred direction marker
- optionally show learning and recall curves for the same cell if clean
- optionally show the calcium activity / event rate binned by head direction

### Strong figure option

For each example cell:

```text
Cell ID / ROI
Learning polar tuning curve
Recall polar tuning curve
preferred direction marker
MVL or HD score
```

If paired examples are too busy, use:

```text
Example gRSC HD cells from navigation sessions
```

with 3 polar plots.

### Possible text next to figure

> A subset of gRSC neurons showed directionally tuned activity during goal-directed navigation.

or:

> HD tuning was used as the first longitudinal readout of gRSC representational structure.

### Existing candidate assets

Ready-made / near-ready figures:

- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/ProposalHDTwoFigure/20260519/234728__proposal_hd_two_figure__220850/figures/proposal_01_hd_tuning_examples_same_goal_pairs.svg`
- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/ProposalHDTwoFigure/20260519/234728__proposal_hd_two_figure__220850/figures/proposal_combined_hd_tuning_and_pd_alignment_copy_ready.svg`

Recommendation:

Use these as source/reference, but remake or restyle if needed for a more Nature-like appearance.

## Figure 5. Across-session HD alignment examples

This is the key result figure for the available learning/memory-guided navigation data.

### Purpose

Show that matched HD representations are not simply “stable” or “unstable.” They can show:

1. near-stable preferred-direction alignment,
2. coherent population-level angular shift,
3. possibly heterogeneous or less coherent reorganization.

### Safe main claim

> Tracked gRSC HD representations can remain organized across sessions, but their absolute alignment is not uniformly stable.

### Recommended panel title

> **Tracked HD representations can remain aligned or shift coherently across sessions**

Alternative:

> **Across-session HD alignment reveals stable and coherently shifted patterns**

### Required visual elements

For each representative pair:

- scatter plot of preferred direction in session 1 vs session 2
- no-shift diagonal
- shifted diagonal or angular offset annotation if applicable
- circular mean ΔPD
- resultant R
- n matched still-HD cells

Recommended examples:

1. **near-stable same-goal pair**
   - `scan9FYDY13E__scan9FYEJDJ6`
   - still-HD: circ mean around +5.37°, R around 0.97, mean abs around 10.84°, n = 18

2. **near-stable same-goal pair**
   - `scan9FYF7CZS__scan9FYFQA0R`
   - still-HD: circ mean around -3.30°, R around 0.97, mean abs around 10.66°, n = 34

3. **coherent rotation pair**
   - `scan9FSABQM4__scan9FSAVDQZ`
   - same-goal, different animal
   - still-HD: circ mean around 132.21°, R around 0.98, mean abs around 132.10°, n = 18

Important limitation:

- These example pairs are not a controlled between-animal comparison.
- Present as examples of possible matched-pair patterns, not as proof of a general mechanism.

### Existing candidate assets

- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/ProposalHDTwoFigure/20260519/234728__proposal_hd_two_figure__220850/figures/proposal_02_population_pd_alignment_same_goal_pairs.svg`
- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/PreliminaryHDStructure/20260519/211544__preliminary_hd_structure__220850/figures/population_preferred_direction_comparison.svg`
- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/PreliminaryHDStructure/20260519/211544__preliminary_hd_structure__220850/figures/example_hd_tuning_curves_matched_sessions.svg`
- `/home/jisooj/Workspace/gRSC_Navigator/5_analysis/hd_pairing/results/PreliminaryHDStructure/20260519/211544__preliminary_hd_structure__220850/figures/hd_tuning_strength_and_shape_preserved.svg`

### Suggested figure design

```text
left: matched tuning examples
right: PD alignment scatter plots

Pair 1: near-stable alignment
Pair 2: coherent rotation
```

If there is space:

```text
bottom strip: schematic interpretation
stable alignment | coherent rotation | heterogeneous reorganization
```

### Text next to figure

> Across matched two-day pairs, HD preferred directions were not uniformly stable. Some pairs showed near-preserved alignment, whereas others showed coherent population-level angular shifts despite measurable HD tuning in both sessions.

### Avoid

Do not use the submitted abstract numbers as a headline:

- avoid: `7.5° vs 36°`
- avoid: “HD neurons maintained preferred direction across learning, recall, and goal updating”
- avoid: “goal change causes remapping”

## Optional Figure 6. Summary metric strip

Only include if the panel does not become too busy.

### Purpose

Provide a compact quantitative overview without overclaiming.

### Possible content

- small table or dot plot:
  - pair key
  - goal relation
  - n still-HD
  - circular mean ΔPD
  - resultant R
  - mean absolute ΔPD
  - descriptive pattern

### Safer summary text

> Alignment patterns varied across pairs, motivating analyses that combine absolute ΔPD with population-shift coherence.

### Existing audit numbers

From `/home/jisooj/Workspace/gRSC_Navigator/ABSTRACT_VERIFICATION_REPORT.md`:

- exported run: 9 matched session pairs, 244 matched cells
- same-goal examples include both stable alignment and coherent rotation
- ROS-2172 still-HD pooled medians:
  - same-goal: 11.61°, n = 76 cells
  - changed-goal: 21.32°, n = 68 cells
- pair-level inference is limited; cells are nested within pairs/animals

### Caution

If shown, label these as descriptive/preliminary. Do not frame the pooled-cell p-value as the main statistical evidence.

## Suggested poster section text after current setup

### Section heading

> **Tracking gRSC representations across cue-guided and memory-guided navigation**

### Body text

> gRSC activity was recorded during repeated two-day same-goal navigation cycles. Day 1 used an LED cue to instruct a newly assigned goal, whereas Day 2 tested memory-guided navigation to the same goal without visual guidance. A subset of gRSC neurons showed HD tuning, providing an initial longitudinal readout of representational stability and reorganization.

### Result text near HD examples

> A subset of gRSC neurons showed directionally tuned activity during goal-directed navigation.

### Result text near alignment examples

> Across matched two-day pairs, HD preferred directions were not uniformly stable: some pairs showed near-preserved alignment, whereas others showed coherent population-level angular shifts.

### Cautious interpretation box

> These data establish a longitudinal readout of gRSC directional structure, but do not yet isolate within-day goal updating.

This interpretation should connect later to the goal-updating protocol section.

## Later section bridge to goal updating

After the learning/memory-guided navigation results, add a transition:

> The two-day same-goal design tracks representations across cue-guided learning and memory-guided recall. To test goal updating directly, we are extending the same task platform to a within-day same-goal versus changed-goal design.

Then show:

```text
Same-goal day:
S1 cue A → uncued A | S2 uncued A | S3 cue A → uncued A | S4 uncued A

Changed-goal day:
S1 cue A → uncued A | S2 uncued A | S3 cue B → uncued B | S4 uncued B
```

## Today’s concrete to-do list

### 1. Clean / redraw task platform figure

Output target:

- `fig_task_platform_8port_nature_style.svg`

Must show:

- overhead camera
- beamer/projector
- circular eight-port arena
- random floor trigger zone
- LED reward ports
- assigned rewarded goal
- mouse trajectory

### 2. Clean / redraw microprism figure

Output target:

- `fig_microprism_minip2_grsc_nature_style.svg`

Must show:

- chronic microprism access to gRSC
- MINI2P imaging
- example FOV or matched ROI overlay

### 3. Make two-day same-goal cycle schematic

Output target:

- `fig_twoday_same_goal_cycle.svg`

Must show:

- Day 1: cue-guided learning of newly assigned goal A
- Day 2: memory-guided recall of same goal A
- next cycle: goal B
- same goal within pair
- new goal across cycles

### 4. Prepare HD tuning example figure

Output target:

- `fig_hd_tuning_examples.svg`

Source/reference:

- `proposal_01_hd_tuning_examples_same_goal_pairs.svg`
- `example_hd_tuning_curves_matched_sessions.svg`

Must show:

- clean polar curves
- preferred direction markers
- minimal labels

### 5. Prepare across-session PD alignment figure

Output target:

- `fig_hd_pd_alignment_examples.svg`

Source/reference:

- `proposal_02_population_pd_alignment_same_goal_pairs.svg`
- `population_preferred_direction_comparison.svg`

Must show:

- near-stable pair
- coherent shift pair
- no-shift diagonal
- shift annotation
- n, circular mean ΔPD, resultant R

### 6. Optional summary strip

Output target:

- `fig_hd_alignment_summary_strip.svg`

Only if there is time and space.

## One-line story for the middle of the poster

> Repeated two-day same-goal navigation cycles revealed trackable HD-tuned gRSC neurons whose preferred-direction alignment could be preserved or coherently shifted across sessions.

Safer version:

> Repeated two-day same-goal navigation cycles revealed trackable HD-tuned gRSC neurons, providing an initial readout of how gRSC representations are maintained or reorganized across cue-guided and memory-guided navigation.

Recommended version for poster:

> Repeated two-day same-goal navigation cycles revealed trackable HD-tuned gRSC neurons whose alignment varied across matched session pairs, from near-stable to coherently shifted.

---

## Completed figures (updated 2026-06-23)

All outputs → `iNAV_2026_poster/figures/`  
All scripts → `gRSC_Navigator/5_analysis/hd_pairing/preliminary_hd_structure/`

| File | Script | Description | Status |
|------|--------|-------------|--------|
| `fig_twoday_same_goal_cycle.svg` | `make_inav_fig3_twoday_cycle.py` | Two-day same-goal cycle schematic | ✅ Done |
| `fig_hd_tuning_examples.svg` | `make_inav_fig4_hd_tuning.py` | 4 polar HD tuning curves (2 stable + 2 coherent shift) | ✅ Done |
| `fig_hd_pd_alignment_examples.svg` | `make_inav_fig5_pd_alignment.py` | PD day1 vs day2 scatter: near-stable + coherent shift | ✅ Done |
| `fig_hd_stability_within_session.svg` | `make_inav_fig6_within_session_stability.py` | Split-half (8.5°) + epoch nav vs port_choice (9.6°) — within-session stability | ✅ Done |
| `fig_hd_mvl_conservation.svg` | `make_inav_fig7_mvl_conservation.py` | Day1 vs day2 MRL scatter, 162 cells, same/changed goal colored | ✅ Done |
| `fig_behavior_accuracy.svg` | `make_inav_fig8_behavior_accuracy.py` | First-choice accuracy strip plot: learning (95%) vs recall (94%), 6+6 sessions | ✅ Done |

### Schematics (user-made)
- `fig_task_platform.svg` — 8-port arena schematic
- `fig_microprism.svg` — microprism + MINI2P access schematic

### Key numbers for caption / text
- 162 matched HD cells across 9 session pairs (5 same-goal, 4 changed-goal)
- Across-day PD stability: near-stable pair median |ΔPD| ≈ 5°, coherent shift pair median ≈ 133°
- Within-session: split-half median |ΔPD| = 8.5° (n=495), epoch median |ΔPD| = 9.6° (n=654)
- Behavior: first-choice accuracy 95% cue-guided / 94% memory-guided (6 sessions each)
- HD cell prevalence: 653/4132 cells = 15.8%

### Epoch definitions (for figure captions)
- **Navigation epoch** = pre-trigger (mouse searching for trigger zone)
- **Port-choice epoch** = post-trigger / pre-reward (mouse navigating to reward port)
- Source: `EpochSpecificTuningDecomposition/20260428/220858__epoch_specific_tuning_decomposition`

