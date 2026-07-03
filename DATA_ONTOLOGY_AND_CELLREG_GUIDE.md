# 데이터 구조와 CellReg 인덱스 가이드

이 문서는 iNAV 2026 poster 프로젝트에서 어떤 데이터가 최종 분석에 사용되었고, CellReg 인덱스를 어떻게 해석해야 하는지 정리한 기준 문서다. 나중에 ontology, methods, provenance 문서로 옮길 때 이 파일을 출발점으로 사용한다.

## 최종 분석 기준

현재 포스터의 neural 분석 기준은 다음 조합이다.

- aligned dataset: `aligned_datasets_ps100/`
- suite2p parameter set: `ps100`
- CellReg input/output: `cellreg/CellRegPrepV2_Curated_ps100/`
- poster working analysis: `analysis_session_20260625_123420_5f0c873e/`

`aligned_datasets/`와 `cellreg/subjects/`는 원본 추적과 이전 빌드 확인에는 유용하지만, 최종 포스터 neural figure의 기본 입력으로 쓰지 않는다.

## aligned dataset 구조

세션 단위 데이터는 다음 구조를 따른다.

```text
aligned_datasets_ps100/
  SUBJECT/
    DATE/
      SCAN_ID/
        qc.json
        schema.json
        sources.json
        tables/
```

각 세션 폴더의 의미:

- `qc.json`: 세션 단위 품질 확인 결과.
- `schema.json`: 테이블과 필드 구조.
- `sources.json`: 원본 파일 또는 DB query 출처.
- `tables/`: behavior, pose, neural 등 분석에 쓰는 정렬 테이블.

`source_files.csv`가 있는 경우에는 원본 파일 또는 DB query를 사람이 빠르게 확인하기 위한 표다. 예를 들어 `db_event_query` 행은 파일 경로가 아니라 DataJoint/DB query 출처를 뜻한다.

## CellReg 폴더 구조

최종 CellReg 경로는 다음과 같다.

```text
cellreg/CellRegPrepV2_Curated_ps100/
  BATCH_LABEL/
    manifest.tsv
    batch_info.json
    footprints/
    avgimg/
    centroids/
    suite2p_meta/
    cellreg_output/
```

주요 파일:

- `manifest.tsv`: CellReg에 넣은 session 순서, scan_id, session_id, curated cell 수, per-session mapping 파일 위치.
- `batch_info.json`: batch label, pair type, session metadata.
- `suite2p_meta/cell_idx__*.npy`: curated CellReg input row를 원래 suite2p/aligned ROI index로 되돌리는 핵심 mapping.
- `cellreg_output/cellRegistered_*.mat`: CellReg 결과.

## 가장 중요한 인덱스 규칙

CellReg 결과의 cell number는 원본 aligned ROI index가 아니다.

CellReg는 curated input footprint matrix의 row를 기준으로 cell을 추적한다. 이 row는 full suite2p ROI table에서 일부 cell만 골라 만든 curated subset의 위치다. 따라서 CellReg 결과를 full aligned ROI table에 직접 indexing하면 잘못된 cell을 읽을 수 있다.

항상 아래 순서를 따른다.

```text
CellReg session position
  -> zero-based curated row position
  -> suite2p_meta/cell_idx__SESSION.npy
  -> full aligned ps100 ROI index
```

실무 규칙:

- MATLAB/CellReg 출력은 1-based일 수 있으므로 Python에서 사용할 때는 먼저 `-1`을 적용한다.
- 그 다음 `cell_idx__*.npy[curated_row]`로 full ROI index를 얻는다.
- full ROI index를 얻은 뒤에만 aligned dataset의 neural table, tuning table, ROI metadata를 조회한다.

## 예시

예: `ROS-2172__scan9FYDY13E+scan9FYEJDJ6__lr`

- session 1: `scan9FYDY13E`
- session 2: `scan9FYEJDJ6`
- mapping files:
  - `suite2p_meta/cell_idx__01__scan9FYDY13E__curated.npy`
  - `suite2p_meta/cell_idx__02__scan9FYEJDJ6__curated.npy`

CellReg에서 session 1의 어떤 matched cell이 `k`번째 curated row로 주어졌다면:

```text
full_roi_index = cell_idx__01__scan9FYDY13E__curated.npy[k]
```

CellReg 값이 1-based index라면:

```text
k = cellreg_index - 1
full_roi_index = cell_idx[k]
```

## pair naming

현재 batch label은 다음 약어를 사용한다.

- `lr`: learning to recall, 같은 cycle 내 same-goal 비교.
- `ll`: learning to learning, 다른 cycle 사이 비교.
- `rr`: recall to recall, 다른 cycle 사이 비교.
- `multi`: 여러 세션을 한 번에 등록한 reference batch.

포스터 문구에서는 공간이 충분하면 약어 대신 다음처럼 쓴다.

- same-goal within-cycle sessions
- different-goal across-cycle sessions
- longitudinally matched cells

## 해석상 주의

- 현재 learning-recall imaging dataset은 remembered-goal navigation과 longitudinal tracking을 보여준다.
- 이 dataset만으로 true goal updating을 직접 분리했다고 쓰지 않는다.
- goal updating은 검증 중인 within-day same-goal vs changed-goal protocol의 질문으로 둔다.
- nested cell-session 구조를 무시한 cell-level 통계는 descriptive로만 쓴다.
- CellReg match quality, HD-like status, MVL threshold, session role을 함께 보고 해석한다.

## 나중에 ontology로 옮길 항목

- subject: `ROS-1938`, `ROS-2172`
- session: date, scan_id, session_id, role, goal_port, cycle
- aligned dataset: paramset, source DB/file, QC status
- ROI: full ROI index, curated CellReg row, iscell status
- CellReg match: batch label, session order, P_same, match status
- tuning: PD, MVL, occupancy coverage, epoch definition
- figure provenance: script, input folders, config version, manual edits
