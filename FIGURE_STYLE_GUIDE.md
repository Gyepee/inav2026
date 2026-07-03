# iNAV 2026 포스터 피겨 스타일 가이드

이 문서는 포스터 최종본에 사용하는 공통 피겨 스타일 기준이다. 수치 파라미터는 가능하면 `analysis_config.json`에서 읽고, 수동 편집한 SVG도 아래 규칙을 맞춘다.

## 기본 원칙

- 배경은 흰색, 그리드 없음, 그림자/그라디언트 없음.
- 폰트는 Arial을 기본으로 사용한다. 환경에 없으면 Liberation Sans 또는 DejaVu Sans를 대체로 쓴다.
- SVG는 텍스트가 편집 가능해야 하므로 `svg.fonttype = "none"`을 유지한다.
- 포스터에서 너무 긴 설명을 피하고, 그래프 안 텍스트는 짧은 라벨만 둔다.
- 피겨 그룹 설명은 본문/레전드에서 `(Left)`, `(Center)`, `(Right)` 형식으로 통일한다.
- 실제 포스터에 넣는 패널은 `.svg`, 검토용은 `.png`, provenance는 `.json`과 `.md`로 남긴다.

## 글자 크기와 선

- 기본 글자: 18 pt.
- 작은 라벨: 14 pt까지 허용. 단, 포스터 본문에서 직접 읽어야 하는 핵심 텍스트는 18 pt 권장.
- 패널 제목 또는 subject label: 14-18 pt, bold 가능.
- 축 선: 1.5 pt.
- 일반 선: 2.0 pt.
- 평균/강조 선: 3.0-3.5 pt.
- tick 길이: 4 pt.
- tick 두께: 1.5 pt.

## 색상

행동 결과와 연결되는 task role 색상은 고정한다.

- cue-guided learning / learning: `#0072b2` blue.
- cue-absent recall / recall: `#e06c00` orange.
- matched HD-like in both sessions: blue 계열.
- HD-like in only one session: neutral gray.
- not HD-like / background matched cells: very light gray.
- reference line, identity line, zero line: light gray.

주의: epoch 비교(search vs goal navigation)는 learning/recall과 의미가 다르므로, 파랑/주황 role color를 남용하지 않는다. 단, 사용자가 포스터 맥락상 learning/recall과 같은 색 체계를 의도한 경우에는 레전드에서 의미를 명확히 적는다.

## 축과 라벨

- top/right spine은 끈다.
- y축은 특별한 이유가 없으면 0에서 시작한다.
- 각도 단위는 `deg` 또는 `°` 중 피겨 내부 일관성을 유지한다.
- 세션 비교 축은 날짜 대신 `session 1`, `session 2`처럼 중립적으로 쓴다.
- `earlier`, `later` 같은 표현은 다른 조건처럼 읽힐 수 있으므로 피한다.
- `same-goal`은 cycle 내 비교, `different-goal` 또는 `changed-goal`은 cycle 밖 또는 goal이 바뀐 비교임을 레전드에서 설명한다.

## 포스터에서 선호하는 패널 구성

- Figure 3 HD foundation: 왼쪽 예시 세포, 중앙 within-session PD stability, 오른쪽 MVL QC/distribution.
- Figure 5 longitudinal result: 왼쪽 footprint contour 예시, 중앙 stable PD alignment, 오른쪽 outlier rotation + context.
- Future plan / goal update: 검증 중인 within-day same-goal vs changed-goal design schematic.

## 문구 스타일

- 본문은 짧게, 레전드는 그림에 없는 정보만 보충한다.
- 숫자가 피겨 안에 이미 있으면 레전드에서 반복하지 않는다.
- 유의성 검정이 nested cell-session 구조를 충분히 반영하지 않으면 `significant` 대신 `modest`, `broader`, `descriptive`처럼 보수적으로 쓴다.
- Figure 5는 `across-session`보다 `longitudinal`을 우선 사용한다.
- goal updating은 현재 imaging 결과로 직접 주장하지 않는다. 현재 데이터는 learned-goal recall과 longitudinal readout을 제공하고, goal updating은 검증 중인 future/current protocol의 질문으로 둔다.
