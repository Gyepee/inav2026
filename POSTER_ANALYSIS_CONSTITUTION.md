# iNAV 2026 Poster Analysis Constitution

**Status:** active project constitution  
**Established:** 2026-06-24  
**Current analysis session:** `analysis_session_20260624_194732_e637e774`

이 문서는 포스터 분석과 피겨 제작의 최상위 기준이다. 이후 계획이 바뀌면 기존 내용을 조용히 덮어쓰지 않고, 변경 이유와 날짜를 Change log에 남긴다.

## 1. Scientific scope and language

### Central question

> How are gRSC representations maintained or reorganized between cue-guided learning and cue-absent recall?

### Terminology

- 포스터에서는 `memory-guided` 대신 **cue-absent**를 사용한다.
- 조건명은 가능하면 **Cue-guided learning**과 **Cue-absent recall**로 쓴다.
- `cue-absent`는 실험 조작을 관찰적으로 기술하며 기억 기제를 선결하지 않는다.
- 기존 learning–recall 데이터는 같은 goal에 대한 cue availability 비교이다. 이 데이터만으로 `goal updating`의 인과효과를 주장하지 않는다.
- 새로운 same-goal/changed-goal within-day protocol은 별도의 ongoing/future experiment로 구분한다.

### Current safe behavioral statement

> Mice retained a strong preference for the learned goal during cue-absent recall, with variable costs in first-choice accuracy and latency.

이 문장은 관찰을 요약하며 “memory was fully intact” 같은 강한 결론을 피한다.

### Neural-signal terminology policy

- `spike`, `spike event`, `inferred event rate`는 poster label/legend에서 사용하지 않는다.
- HDF5 dataset 이름이 `spike_rate`이더라도 표시 용어는 **deconvolved calcium-activity amplitude**로 쓴다.
- Trajectory marker는 **local high-activity peak**라고 부른다.
- Polar tuning y-variable은 **occupancy-normalized deconvolved activity (a.u.)**로 쓴다.
- Marker size는 **within-cell relative deconvolved-activity amplitude**라고 설명한다.
- HD color legend는 세로 colorbar 대신 **cyclic color wheel**을 사용하며 polar tuning과 동일하게 0°를 위쪽, 양의 각도를 시계방향으로 표시한다.
- Methods/provenance에서는 source dataset 이름 `neural.h5/spike_rate`를 그대로 기록하되, electrophysiological spikes가 아님을 명시한다.

## 2. Data validity tiers

### Green: quantitative use allowed

- `aligned_datasets_ps100/`의 corrected event alignment, revised DLC alignment, Suite2p paramset 100, curation 1을 이용해 현재 analysis session에서 재계산한 결과
- `cellreg/CellRegPrepV2_Curated_ps100/`의 visually curated CellReg inputs/results와 `cell_idx.npy` 원본 ROI 역매핑을 사용한 결과
- `aligned_datasets/`에서 수정된 port mapping과 event alignment를 이용해 다시 계산한 결과
- `figures_post_debug_20260624_134804/`의 행동 결과와 그 이후 constitution-compliant 분석
- 분석 세션 폴더 안에 script, JSON, figure, figure-specific MD가 모두 있는 결과

### Amber: visual/design reference only

- `figures_20260623/`
- `figures_legacy_pre_review_20260623/`
- 이전 polar plot, CellReg overlay, PD scatter의 레이아웃과 색상 문법

### Red: current poster claim에 사용 금지

- 이전 전처리에 기반한 `7.5° vs 36°`, `n = 20 vs 22`
- `15.8%`, `653 HD cells` 등 구 MVL/정렬 파이프라인의 집계값
- 수정 데이터로 재현되지 않은 “same HD neurons maintained…” 문장

## 3. Reproducible analysis-session workflow

모든 새 분석 라운드는 다음 형식의 새 폴더를 만든다.

`analysis_session_YYYYMMDD_HHMMSS_<8-char-hash>/`

- timestamp는 생성 시각이다.
- hash는 session 이름과 목적을 구분하는 collision-resistant 식별자다.
- 과거 session은 수정하지 않고 새 session을 만든다.
- 각 group 안에 사용한 script를 복사해 동결한다.
- figure 하나마다 같은 stem의 `.svg`, `.png`, `.json`, `.md`를 둔다.

권장 구조:

```text
analysis_session_.../
├── SESSION_MANIFEST.md
├── 00_quality_control/
├── 01_figure1_manual_schematics/
├── 02_figure2_behavior/
│   ├── scripts/
│   ├── fig_*.svg
│   ├── fig_*.png
│   ├── fig_*.json
│   └── fig_*.md
├── 03_figure3_hd_foundation/
├── 04_figure4_longitudinal_registration/
└── 05_figure5_across_session_organization/
```

### Required provenance in each JSON

- figure ID and generation time
- exact script path
- data root and included scan IDs
- exclusions and reasons
- parameter values
- sample unit: trials, sessions, cells, or session pairs
- plotted summary values

### Required contents in each figure MD

1. 질문
2. 피겨가 보여주는 관찰
3. 계산 방법과 sample unit
4. 포함/제외 기준
5. 안전한 해석
6. 주장하지 않는 것
7. 개선 방향과 다음 질문
8. 연결된 SVG/PNG/JSON/script

## 4. Work division

- **Figure 1:** 사용자가 schematic SVG를 수동 제작한다.
- **Figure 2–5:** 에이전트가 데이터 QC, 분석, script 보존, figure 생성, JSON/MD provenance를 지원한다.
- 사용자가 제공할 trajectory/spike-location script는 Figure 3 session에 원본 또는 동결 사본으로 포함한다.

## 5. Figure groups

### Poster-wide visual style

- 모든 데이터 피겨의 축, tick, 범례, 주석을 포함한 **최소 글자 크기는 18 pt**로 한다.
- 패널 제목은 20 pt, 전체 피겨 제목은 24 pt를 기본값으로 사용한다.
- 18 pt 적용으로 다중 패널이 겹치면 글자를 줄이지 않고 캔버스와 패널 간격을 늘린다.
- 흰색 배경, 바깥쪽 tick, 불필요한 grid 없음, 위·오른쪽 Cartesian spine 제거를 기본으로 한다.
- 본 비교선은 2.5 pt, 보조선은 1.5 pt를 기본으로 하며 SVG와 300 dpi PNG를 함께 저장한다.
- 조건 비교 색상은 적록색각이상에서도 구분되는 Okabe–Ito 계열을 우선 사용한다.

### Figure 1 — Task and experimental logic

사용자 제작 schematic. 포함 권장 요소:

- 8-port arena, LED cue, trigger zone, trajectory, reward
- Cue-guided learning → Cue-absent recall
- same learned goal임을 시각적으로 고정
- Mini2P–microprism gRSC recording

### Figure 2 — Behavior establishes task engagement and cue-absent goal preference

현재 A–D 패널을 유지한다.

- A: learning의 goal-centered port-visit profile
- B: cue-absent recall의 goal-centered port-visit profile
- C: paired first-choice accuracy
- D: paired first-choice latency

#### Definitions

Goal-centered port offset:

```text
offset = ((visited_port - goal_port) mod 8)
offset > 4이면 offset = offset - 8
```

Session-level port preference:

```text
P(offset=k) = 100 × N(port visits at offset k) / N(all included port visits)
```

First-choice accuracy:

```text
Accuracy_session = 100 × N(first visited port = goal) / N(completed evaluable trials)
```

First-choice latency:

```text
Latency_trial = t(first port entry after trigger-zone entry) - t(trigger-zone entry)
Latency_session = median(Latency_trial)
```

#### Display rule

- percentage y-axes start at 0%.
- accuracy 패널은 0–100% 전체 범위를 보여 확대에 의한 인상 왜곡을 피한다.
- gray line은 같은 subject/goal cycle의 learning–recall pair다.
- 평균선은 descriptive summary이며 작은 n에서 유의성 주장을 대신하지 않는다.

#### Current observation

- goal-centered preference는 cue-guided learning과 cue-absent recall 모두에서 높다.
- cue-absent recall에서 일부 session은 accuracy 감소 또는 latency 증가를 보인다.
- port visits, first choice, latency는 서로 다른 행동 측면이며 동일한 지표처럼 합치지 않는다.

### Figure 3 — Corrected HD analysis foundation

목표는 across-session 결론 전에 corrected alignment에서 HD tuning을 신뢰성 있게 측정할 수 있음을 보이는 것이다.

#### A. Arena path and event locations

- 실제 x–y trajectory를 회색으로 표시한다.
- calcium event 또는 deconvolved event 위치를 색/점으로 표시한다.
- 가능하면 점 색을 instantaneous head direction으로 코딩한다.
- occupancy가 특정 위치에 치우쳐 방향 tuning처럼 보이는지 점검한다.
- place-related firing 가능성을 배제한다고 단정하지 않고, 위치와 방향 sampling을 함께 공개한다.

사용자가 기존 계산 script를 제공하면 입력 정의, coordinate units, event threshold를 먼저 audit한다.

#### A1. Candidate-gallery generation

한 개의 예시를 먼저 고르지 않는다. Neural-complete session마다 exploratory MVL 상위 2–3개 HD candidate를 일괄 생성하고, 개별 SVG/PNG/JSON/MD와 session gallery를 보존한다. 이후 다음을 함께 보고 main-poster 4–5 cells를 선택한다.

- 서로 다른 session/subject를 대표하는가
- trajectory와 head-direction sampling이 충분한가
- polar tuning이 한두 outlier event에 의해 만들어지지 않았는가
- marker가 한 위치에만 몰리지 않는가
- split-half 및 behavioral-epoch stability를 통과하는가

나머지 candidate figures는 질문 대응용 appendix gallery로 유지한다.

Gallery ranking의 primary MVL은 기존 poster classification과 일치하도록 occupancy-normalized angular-bin tuning rate의 resultant를 사용한다. SpatialTuningExplorerV4의 framewise inferred-activity-weighted MVL도 secondary QC 값으로 저장한다. 두 정의의 차이가 크면 angular occupancy/event sampling 영향을 점검한다.

#### A2. Calcium-event marker definition

Trajectory plot의 점은 전기생리학적 single spike가 아니다. `neural.h5/spike_rate`에 저장된 deconvolved calcium-activity amplitude의 local high-activity peak다.

Exploratory browser와 동일한 기본 선택:

```text
threshold = cell spike_rate의 97th percentile
event = local maximum ≥ threshold
minimum separation = 4 imaging frames
```

Marker area는 해당 cell에서 선택된 event amplitude의 상대적 크기를 표현한다.

```text
lo, hi = event amplitude의 5th, 95th percentile
z = clip((amplitude - lo) / (hi - lo), 0, 1)^0.5
marker_area = 3 + (90 - 3) × z   [pt²]
```

이 식은 **연속형 marker-area 정책**으로 고정한다. `lo`와 `hi`는 각 cell의 전체 session에서 선택된 모든 event로 한 번만 계산하며, trajectory와 trace-window를 포함한 모든 패널에서 같은 값을 재사용한다. Suite2p parameter set이 바뀌면 ROI identity와 raw amplitude scale은 달라질 수 있지만, 이 상대 정규화 식 자체는 바꾸지 않는다.

제곱근 변환은 큰 calcium transient가 그림을 압도하지 않게 동적 범위를 압축한다. Marker size는 cell 내부의 상대적 deconvolved-activity amplitude이며, absolute spike count·burst size·세포 간 firing amplitude 비교로 해석하지 않는다. Marker color는 peak 당시 nose→neck head direction을 표시한다.

Legend 초안:

> Circles mark local high-activity peaks in the deconvolved calcium trace (≥97th percentile; ≥4-frame separation). Marker area scales with within-cell deconvolved-activity amplitude after 5th–95th percentile normalization and square-root compression; color indicates instantaneous head direction. Markers are drawn without outlines.

#### B. Event-rate circular tuning curve란 무엇인가

마우스가 바라본 방향을 각도 bin으로 나누고, 각 방향에서 발생한 neural event 수를 그 방향에서 보낸 시간으로 나눈다.

방향 bin `θ`의 event rate:

```text
r(θ) = N_events(θ) / occupancy_time(θ)   [events/s]
```

단순 event count가 아니라 occupancy-normalized rate를 써야 자주 바라본 방향이 과대평가되지 않는다. 0–360°가 원형 변수이므로 첫 bin과 마지막 bin이 이웃이 되도록 circular smoothing을 적용한다. Polar plot에서 각도는 head direction, 반지름은 `r(θ)`이다. 한 방향으로 뾰족할수록 강한 HD tuning 후보이다.

기본 파라미터는 `analysis_config.json`을 따른다.

- angular bin: 6°
- minimum speed: 3 cm/s
- minimum occupancy: 50 frames/bin
- smoothing: **circular Gaussian σ = 1 angular bin (6°)**

`σ = 1`은 전체 포스터 HD tuning curve의 고정 정책이다. `σ = 2` 또는 다른 값으로 생성된 tuning figure는 같은 session 내에서 재생성해야 하며 최종 피겨와 혼용하지 않는다. Smoothing은 display/tuning-rate curve에만 적용하고 MVL/PD의 observed-bin weights를 인위적으로 확장하지 않는다.

Low-occupancy bin은 zero activity가 아니라 insufficient sampling이다. Poster에서는 session-level angular occupancy QC를 한 번 제시하고 개별 cell panel에는 반복하지 않는다. 개별 polar curve의 끊김을 줄이기 위해 criterion 미달 bin은 circular linear interpolation 후 smoothing하여 **display-only line**을 그릴 수 있다. MVL/PD와 통계 계산은 interpolation 전, occupancy criterion을 통과한 observed bins만 사용한다.

#### C. Preferred direction and MVL

Occupancy-normalized tuning curve `r_k`와 bin center `θ_k`에 대해:

```text
z = Σ_k r_k exp(iθ_k) / Σ_k r_k
PD = angle(z)
MVL = |z|
```

- PD: tuning curve가 향하는 평균 방향
- MVL: 방향 집중도, 0은 균일하고 1에 가까울수록 한 방향에 집중
- 현재 primary candidate criterion은 MVL ≥ 0.3이다.
- Rayleigh test 또는 circular time-shift shuffle은 tuning이 우연/occupancy로 설명되는지를 보조 검증한다.

#### D. Within-session stability

동일 session을 시간상 first half와 second half로 나눈다.

- `|ΔPD_split| = circular absolute difference(PD_first, PD_second)`
- tuning-curve Pearson correlation `r_split`
- `|ΔMVL_split|`

split-half가 안정적인 세포를 확보해야 across-day ΔPD를 biological change로 해석할 수 있다.

#### E. Behavioral-epoch stability

Split-half와 별도로, 같은 session 안에서 서로 다른 행동 구간의 HD tuning을 비교한다. 두 검증은 서로 대체하지 않는다.

- **Split-half:** 시간이 지나도 tuning이 재현되는가?
- **Epoch comparison:** searching과 goal-directed navigation처럼 행동 상태가 달라도 tuning이 유지되는가?

기존 분석의 대표 epoch 정의는 다음과 같다.

1. **Search epoch (pre-trigger):** mouse가 trigger zone을 찾는 구간. 기존 문서의 `Navigation epoch`에 해당하지만, 포스터에서는 행동 의미가 더 명확한 `Search`를 우선 사용한다.
2. **Goal-directed navigation epoch (post-trigger, pre-reward):** trigger-zone entry 이후 rewarded port로 이동하고 선택하는 구간. 기존 문서의 `Port-choice epoch`에 해당한다.

최종 구현 전 event boundary를 corrected `behavior_events`에서 고정해야 한다. 특히 pre-trigger의 시작이 previous reward, trial start, 또는 다른 event인지 확인하고, post-trigger epoch의 끝을 first port entry, correct goal poke, 또는 reward delivery 중 하나로 사전 정의한다. Caption에는 실제 사용한 boundary를 초 단위 timestamp event 이름으로 적는다.

각 epoch `e`에서 독립적으로 occupancy-normalized tuning을 계산한다.

```text
r_e(θ) = N_events,e(θ) / occupancy_time_e(θ)
PD_e = angle(Σθ r_e(θ) exp(iθ))
MVL_e = |Σθ r_e(θ) exp(iθ)| / Σθ r_e(θ)
```

주요 비교값:

```text
|ΔPD_epoch| = circular_abs(PD_search - PD_goal_navigation)
ΔMVL_epoch = MVL_goal_navigation - MVL_search
r_epoch = corr(tuning_search, tuning_goal_navigation)
```

표시 권장안:

- 대표 cell의 Search와 Goal-directed navigation polar curves overlay
- 전체 eligible cells의 paired `|ΔPD_epoch|` 또는 PD–PD circular scatter
- epoch별 MVL paired plot
- tuning-curve correlation distribution

포함 기준은 두 epoch 모두에서 충분한 angular occupancy를 확보한 cell로 제한한다. 한 epoch에서 sampling이 부족한 cell을 “불안정”으로 분류하지 않는다. Epoch stability가 높으면 HD tuning이 특정 task phase에만 생긴 artifact가 아니라는 근거가 되지만, 위치·속도·행동 차이의 영향을 완전히 배제하지는 않는다.

### Figure 4 — Longitudinal registration and data quality

목표는 biological stability를 주장하기 전에 실제로 같은 후보 세포를 추적할 수 있음을 보이는 것이다.

#### Visual panels

- session 1 FOV
- session 2 FOV
- 정렬 후 overlay
- matched ROI contour와 대표 matched cells
- 21일 이상 간격의 FOV match 예시는 장기 추적 가능성의 demonstration으로 사용 가능

조건이 다른 장기 session을 matching feasibility 예시로 쓸 수 있지만, 그 pair에서 tuning stability를 해석하지 않는다.

#### CellReg certainty란 무엇인가

CellReg는 두 session의 spatial footprint/centroid 유사도에 기반해 두 ROI가 같은 세포일 확률 `P_same`을 추정한다. 여기서 certainty는 생물학적 확신이 아니라 **registration match의 모형 기반 신뢰도**다.

- `P_same ≥ 0.5`: candidate match
- `P_same ≥ 0.95`: high-certainty match, 현재 config 기준
- threshold별 match 수와 footprint quality를 함께 보고한다.
- 높은 `P_same`도 ground truth는 아니므로 overlay와 centroid distance를 시각적으로 확인한다.

#### HD status categories

- `HD in either session`: session 1 또는 session 2 중 하나 이상에서 기준 통과
- `HD in both sessions`: 두 session 모두 기준 통과

두 집합을 모두 제시한다. Either-session set은 HD identity gain/loss를 볼 수 있고, both-session set은 PD/MVL 안정성 비교에 더 엄격하다.

### Figure 5 — Across-session organization, coherent rotation, and manifold

#### Core measurements

Matched cell `j`에 대해:

```text
ΔPD_j = wrap_to_180(PD_session2,j - PD_session1,j)
population mean rotation = angle(mean(exp(i ΔPD_j)))
R = |mean(exp(i ΔPD_j))|
```

- 작은 mean rotation + 큰 `R`: aligned/stable organization
- 큰 mean rotation + 큰 `R`: coherent rotation
- 작은 `R`: heterogeneous change/reorganization

큰 `|ΔPD|`만으로 remapping이라고 부르지 않는다. 여러 세포가 같은 각도로 이동하면 reference frame의 coherent rotation일 수 있다.

#### Should a ring manifold be shown?

**Yes, conditionally.** Coherent rotation이 관찰된 representative pair에서 population manifold가 두 session 모두 ring-like이고 session 간 mapping이 ring을 따라 회전한다면 매우 효과적인 보조 패널이다.

권장 검증:

- 동일한 matched-cell population과 동일한 preprocessing 사용
- session별 low-dimensional embedding에서 ring topology가 재현되는지 확인
- embedding orientation은 임의이므로 plot의 회전 자체를 neural rotation으로 해석하지 않음
- PD 또는 head-direction bin으로 manifold를 색칠해 circular ordering 확인
- Procrustes/alignment 이후 local neighborhood와 circular order 보존 평가
- 가능하면 held-out data 또는 split-half에서 ring 구조 재현

Manifold가 ring-like라는 사실은 HD population structure 보존을 지지하지만, 단독으로 absolute directional reference의 회전을 증명하지 않는다. PD shift와 manifold evidence를 함께 제시한다. outlier pair 하나뿐이면 main population conclusion이 아니라 **representative coherent-rotation case**로 라벨링한다.

## 6. Analysis order

### Step 0 — Quality control

1. behavior, tracking, neural frame의 길이와 timestamp monotonicity
2. frame/event alignment residual과 dropped/duplicated frames
3. port identity 및 goal-port mapping spot check
4. head-direction range, wrap, missingness, occupancy
5. neural ROI ordering과 CellReg index ordering 일치
6. session별 usable duration, trials, ROIs, speed/occupancy coverage
7. 행동-only session과 neural-complete session을 분리 보고
8. Learning accuracy가 60% 미만인 cycle은 learned-goal memory를 형성했다고 간주하지 않으며, primary learning–recall analysis에서 제외한다. 이 threshold와 제외 수는 figure MD/JSON/caption에 공개한다. 전체 포함 결과는 필요 시 transparency용 sensitivity analysis로만 제시한다.

QC를 통과하지 않은 session은 이유와 함께 manifest에 기록한다.

### Step 1 — Figure 2 behavior

- 최신 corrected behavior figures를 새 session에서 재생성
- percentage y-axis를 0부터 표시
- `Memory-guided`를 `Cue-absent recall`로 변경
- figure별 MD 생성

### Step 2 — Figure 3 HD foundation

- 사용자 trajectory/event-location script 수령 및 audit
- corrected aligned dataset으로 tuning 재계산
- within-session reliability 확정
- split-half temporal stability와 Search vs Goal-directed navigation epoch stability를 별도 분석

### Step 3 — Figure 4 registration quality

- long-interval FOV example과 experimental pair를 구분
- certainty/matched-cell counts/HD-status categories

### Step 4 — Figure 5 across-session organization

- QC와 within-session 기준을 통과한 pair만 사용
- coherent rotation 사례에서만 manifold 보조 분석 고려

## 7. Dataset accounting to resolve

- 현재 corrected behavior figure는 eligibility를 통과한 6 learning–recall pairs / 12 sessions를 사용한다. 전체 export에는 7 cycles / 14 sessions가 있다.
- ROS-1938의 첫 pair(`scan9FS66FGT`, `scan9FS6OJZZ`)는 실제 imaging session이지만 사용자의 품질 평가상 imaging noise가 커 neural analysis가 불가능하다. 현재 aligned folder는 DB behavior-only 축약 export이며 원본 Mini2P timebase/neural arrays를 포함하지 않는다. 따라서 “이미징하지 않은 behavior-only session”이라고 부르지 않고 **imaging-recorded, neural-analysis unavailable**로 기록한다.
- 위 두 session의 원본 imaging timebase 일치는 현재 축약 export만으로 검증할 수 없다. 원본 timestamp source가 제공되면 별도 audit한다.
- 모든 figure caption에서 `n`의 단위와 데이터 availability를 명시한다.
- **Behavioral eligibility rule:** cue-guided learning session의 first-choice accuracy가 **≥60%**인 cycle만 learned-goal cue-absent recall 분석에 포함한다. Learning <60%이면 다음 날 behavior를 learned-goal memory 유지로 해석할 전제가 부족하므로 pair 전체를 제외한다.
- **Recall performance is not an exclusion criterion:** eligible learning 이후 cue-absent recall accuracy가 60% 미만이어도 포함한다. Recall failure/variability가 관찰 대상이므로 낮은 recall을 제외하면 결과 기반 selection이 된다.
- **Neural-use distinction:** learning <60% session도 HD tuning의 존재, within-session reliability, recording QC에는 사용할 수 있다. 다만 `successful learning → cue-absent recall of a learned goal` 비교에서는 제외하거나 `failed-learning / memory interpretation ineligible` stratum으로 분리한다.
- **ROS-2172 goal-4 cycle override:** `scan9FYB58IO`(learning)와 `scan9FYBLF7K`(recall)는 행동 기준 미달에 더해 사용자가 이미징 중 케이블 손상을 확인했으므로, 이 cycle 전체를 Figure 3 population stability와 Figure 5 across-session 분석에서도 제외한다. 이는 일반적인 learning <60% neural-use distinction보다 우선하는 데이터 품질 제외 규칙이다.
- Figure별 inclusion은 질문에 맞춰 명시한다: behavior-memory panel과 HD prevalence/QC panel이 반드시 같은 session set일 필요는 없다.

## 8. Change log

### 2026-06-24

- Constitution 최초 작성
- 포스터 용어를 `cue-absent`로 고정
- Figure 1은 사용자 수동 SVG 제작으로 확정
- Figure 2 percentage axes는 0%에서 시작하도록 결정
- Figure 3에 arena path/event locations와 tuning-curve 설명 추가
- Figure 4에 CellReg certainty 및 either/both-session HD 분류 추가
- Figure 5에 coherent rotation과 conditional ring-manifold 분석 원칙 추가
- 사용자 확인에 따라 learning accuracy ≥60%를 primary learning–recall eligibility criterion으로 명시
- 전체 poster HD angular smoothing을 circular Gaussian σ=1 bin(6°)으로 고정; σ=2 outputs superseded
- Figure 3 poster 피겨의 최소 글자 크기를 18 pt로 통일하고, 제목·축·범례·선 굵기·캔버스 간격의 poster-wide style 규칙을 추가
- 최종 neural reanalysis 입력을 `aligned_datasets_ps100/`과 `CellRegPrepV2_Curated_ps100/`으로 갱신하고 새 session `analysis_session_20260624_194732_e637e774`를 활성화
- CellReg index를 full aligned ROI table에 직접 사용하지 않고 `CellReg index → curated position → cell_idx.npy → original ROI`로 역매핑하도록 고정
- Figure 3 후보 및 population stability를 제공된 curated ps100 iscell 집합으로 제한; curated map이 없는 세션은 population 집계에서 명시적으로 제외
