# iNAV 2026 Poster — Working Rules

## 데이터 소스 규칙

**수정 허용:** `iNAV_2026_poster/` 폴더 내부만

**읽기 전용 (절대 수정 금지):**
- `/home/jisooj/Workspace/LabGraph/` — 참조만
- `/home/jisooj/Workspace/gRSC_Navigator/` — 참조만
- `/datajoint-data/` — 읽기 전용 raw data

## aligned_datasets

경로: `iNAV_2026_poster/aligned_datasets/`

포트 이벤트는 `roselab_event.Event` DB에서 직접 추출 (`build_aligned_datasets.py`).
- `PA1_PortN` → arena port `N+4`
- `PortN` → arena port `N`
- goal_port는 DB dominant port로 결정 (`_resolve_goal_port`). YAML `reward_port`는 일부 세션에서 PA1 adapter 번호를 잘못 기록 (ROS-1938 goal=6 페어 YAML에 2로 기재됨).
- bundle PKL의 `port_in_*` 컬럼은 절대 신뢰 금지. 이 aligned_datasets를 사용할 것.

빌드 커맨드:
```
conda run -n datajoint python3 build_aligned_datasets.py --subject ROS-2172 --paramset 102 --overwrite
conda run -n datajoint python3 build_aligned_datasets.py --subject ROS-1938 --paramset 101 --overwrite
```

## 데이터 정확성 검증 (2026-06-24)

`roselab_event.Event` DB와 aligned_datasets 포트 카운트 비교 결과 — **완전 일치 확인됨**.

검증 세션: `scan9FY9XM9H` (ROS-2172, 2026-01-19, goal=8)

| Arena port | DB (`bpod_PA1_PortNIn` → N+4, `bpod_PortNIn` → N) | aligned_datasets |
|---|---|---|
| 1 | 14 | 14 |
| 2 | 14 | 14 |
| 3 | 26 | 26 |
| 4 | 18 | 18 |
| 6 | 11 | 11 |
| 7 | 12 | 12 |
| 8 | 260 | 260 |

이 데이터를 기반으로 한 분석 결과의 포트 카운트 정확성 책임은 이 검증 기록에 있음.

## 세션 구성

| Subject | Session | Date | Role | Goal (arena port) | Acc | N |
|---------|---------|------|------|-------------------|-----|---|
| ROS-2172 | scan9FY9XM9H | 2026-01-19 | learning | 8 | 92.9% | 28 |
| ROS-2172 | scan9FYAG8VR | 2026-01-20 | recall | 8 | 65.8% | 38 |
| ROS-2172 | scan9FYB58IO | 2026-01-21 | learning | 4 | — | — | ← **EXCLUDED** (acc<60%) |
| ROS-2172 | scan9FYBLF7K | 2026-01-22 | recall | 4 | — | — | ← **EXCLUDED** |
| ROS-2172 | scan9FYDY13E | 2026-01-26 | learning | 1 | 93.3% | 45 |
| ROS-2172 | scan9FYEJDJ6 | 2026-01-27 | recall | 1 | 91.3% | 46 |
| ROS-2172 | scan9FYF7CZS | 2026-01-28 | learning | 3 | 95.9% | 49 |
| ROS-2172 | scan9FYFQA0R | 2026-01-29 | recall | 3 | 97.7% | 44 |
| ROS-1938 | scan9FS66FGT | 2025-01-15 | learning | 5 | 100.0% | 32 |
| ROS-1938 | scan9FS6OJZZ | 2025-01-16 | recall | 5 | 69.2% | 13 | ← outlier (n<20, 큐가이드 100%라 포함) |
| ROS-1938 | scan9FSABQM4 | 2025-01-22 | learning | 3 | 98.0% | 51 |
| ROS-1938 | scan9FSAVDQZ | 2025-01-23 | recall | 3 | 97.6% | 41 |
| ROS-1938 | scan9FSEFUQ4 | 2025-01-29 | learning | 6 | 98.4% | 61 | ← YAML엔 2로 기재 (PA1_Port2→arena 6) |
| ROS-1938 | scan9FSF1ME6 | 2025-01-30 | recall | 6 | 100.0% | 23 |

분석에 사용하는 6 페어 (goal=4 ROS-2172 제외):
- ROS-2172: goal=8, goal=1, goal=3
- ROS-1938: goal=5, goal=3, goal=6

scan9FS66FGT/scan9FS6OJZZ는 imaging 데이터 없음 (behavior-only, `build_from_db.py`로 빌드).

## 피겨 폴더 규칙

- 새 피겨 작업마다 `figures_<label>_YYYYMMDD_HHMMSS/` 폴더 생성
- 스크립트는 그 안의 `scripts/` 에 저장
- SVG + PNG + JSON (provenance) 세트로 출력

## 스타일 / 파라미터

`analysis_config.json` 를 항상 읽어 사용. 하드코딩 금지.

- Font: Arial (fallback: Liberation Sans)
- svg_fonttype: none (텍스트 편집 가능하게)
- Color: Nature CB-safe palette (`#0072b2` blue, `#e69f00` orange, etc.)
