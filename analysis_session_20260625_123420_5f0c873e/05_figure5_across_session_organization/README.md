# Figure 5 - longitudinal HD-like organization

이 폴더는 longitudinal CellReg matching을 이용해 gRSC HD-like cell의 preferred direction alignment를 세션 사이에서 비교한 결과를 담는다.

## 입력 기준

- Neural tuning input: `../../aligned_datasets_ps100/`
- CellReg input/output: `../../cellreg/CellRegPrepV2_Curated_ps100/`
- 공통 파라미터: `../../analysis_config.json`
- 인덱스 규칙: `../../DATA_ONTOLOGY_AND_CELLREG_GUIDE.md`

## 핵심 인덱스 규칙

CellReg 결과의 번호는 full aligned ROI index가 아니다.

항상 다음 순서를 따른다.

```text
CellReg output index
  -> curated row position
  -> suite2p_meta/cell_idx__*.npy
  -> full aligned ps100 ROI index
```

직접 CellReg index로 aligned ROI table을 조회하지 않는다.

## 포스터에서 쓰는 패널

현재 포스터용으로 가장 적합한 파일:

- `fig_f5_stable_pd_alignment_examples.svg`
- `fig_f5_outlier_pd_alignment_with_context.svg`
- footprint contour panel은 사용자가 수동 편집한 버전을 사용하며, 원본 후보는 `footprint_maps/`에 있다.

이 패널의 의도:

- 왼쪽: longitudinally matched HD-like footprint contour 예시.
- 중앙: Subject 2에서 same-goal within-cycle 및 different-goal across-cycle 비교 모두 PD alignment가 대체로 유지되는 예.
- 오른쪽: Subject 1에서 same-goal within-cycle pair 하나가 coherent population-level rotation을 보이는 예와 pair-level context.

## 레전드 권장 문구

짧은 버전:

> Longitudinal HD-like Cell Alignment. (Left) Longitudinally matched HD-like footprint contours. (Center) Stable longitudinal PD alignment in Subject 2 across same-goal within-cycle and different-goal across-cycle comparisons. (Right) Exceptional coherent rotation in Subject 1, shown with pair-level delta PD context.

숫자는 피겨 위에 표시되어 있으면 레전드에서 반복하지 않는다.

## 해석 boundary

- 이 결과는 longitudinal matching과 PD alignment readout을 보여준다.
- `across-session organization`보다 `longitudinal HD-like organization`이라고 부르는 것이 현재 포스터 framing에 맞다.
- stable alignment가 주된 패턴이지만, coherent rotation outlier도 있다.
- 이 결과만으로 true goal updating을 직접 분리했다고 해석하지 않는다.
- same-goal은 cycle 내 비교, different-goal은 cycle 밖 goal이 다른 비교로 설명한다.

## reference 또는 폐기 후보

아래 파일들은 분석 이력 또는 appendix로는 유용하지만 main poster 후보는 아니다.

- `fig_f5_1*`
- `fig_f5_2*`
- `fig_f5_3*`
- `fig_f5_compact_*`
- `fig_f5_square_*`
- `fig_f5_4_three_row_tuning_scatter_panel*`
- `manifold_optional/`

폐기 여부는 `../../CLEANUP_REVIEW.md`를 먼저 확인한다.
