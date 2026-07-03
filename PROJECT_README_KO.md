# iNAV 2026 포스터 프로젝트 안내

이 파일은 프로젝트를 다시 열었을 때 가장 먼저 보는 안내서다.

## 먼저 볼 문서

1. `PROJECT_README_KO.md`: 현재 위치와 작업 순서.
2. `CLEANUP_REVIEW.md`: 보존/폐기 후보 목록.
3. `DATA_ONTOLOGY_AND_CELLREG_GUIDE.md`: 데이터 구조와 CellReg index 규칙.
4. `FIGURE_STYLE_GUIDE.md`: 포스터 피겨 스타일 기준.
5. `analysis_session_20260625_123420_5f0c873e/SESSION_MANIFEST.md`: 최종 analysis session manifest.

## 최종 작업 기준

현재 포스터 작업의 중심은 다음 폴더다.

```text
analysis_session_20260625_123420_5f0c873e/
```

최종 neural 분석 입력은 다음 폴더를 기준으로 한다.

```text
aligned_datasets_ps100/
cellreg/CellRegPrepV2_Curated_ps100/
```

behavior result panel은 현재 아래 폴더의 산출물을 사용한다.

```text
SelectedResultPanels/1_recordingscheduleandbehavioralresult/
```

## 가장 중요한 주의점

- CellReg index를 full ROI table에 직접 넣지 않는다.
- 항상 `suite2p_meta/cell_idx__*.npy`를 통해 full ROI index로 변환한다.
- `aligned_datasets/`는 이전 aligned bundle이므로 최종 neural claim의 기본 입력으로 쓰지 않는다.
- `figures_20260623`, `figures_post_debug_*`, `figures_legacy_pre_review_20260623`는 legacy/debug output이다.
- 오래된 피겨는 삭제하지 말고 먼저 `CLEANUP_REVIEW.md` 기준으로 검토한다.

## 현재 포스터 claim boundary

현재 데이터로 말할 수 있는 것:

- gRSC에서 learned-goal navigation 중 HD-like cell을 관찰했다.
- HD-like tuning은 세션 내에서 대체로 안정적이다.
- longitudinally matched cell에서 PD alignment가 보존되는 예와 coherent rotation 예가 있다.
- 현재 데이터는 true goal updating을 직접 분리하지 않는다.

현재/향후 질문:

- goal location이 실제로 바뀔 때 gRSC representation이 보존, 회전, 또는 재조직되는가?
- 이를 위해 within-day same-goal vs changed-goal design을 검증 중이다.

## 포스터 문구 원칙

- Figure 5는 `longitudinal`이라고 부른다.
- `across-session reorganization`을 일반 결론처럼 쓰지 않는다.
- `same-goal`은 cycle 내, `changed-goal` 또는 `different-goal`은 goal이 달라진 비교임을 명확히 한다.
- 숫자가 피겨 안에 있으면 레전드에서 반복하지 않는다.
- 통계가 nested 구조를 반영하지 않으면 descriptive로 표현한다.
