# 프로젝트 정리 검토표

이 문서는 실제 삭제 전 검토용이다. 현재는 어떤 파일도 삭제하지 않고, 최종 사용 후보 / 보관 / 폐기 후보를 명확히 나눈다.

## 최종 기준 폴더

아래는 포스터 최종본을 만들 때 우선 참조할 폴더다.

| 경로 | 상태 | 이유 |
|---|---|---|
| `analysis_session_20260625_123420_5f0c873e/` | 유지 | 현재 포스터 working session |
| `aligned_datasets_ps100/` | 유지 | 최종 neural 분석 입력 |
| `cellreg/CellRegPrepV2_Curated_ps100/` | 유지 | 최종 curated CellReg 입력/결과 |
| `SelectedResultPanels/1_recordingscheduleandbehavioralresult/` | 유지 | 현재 behavior result panel source |
| `poster/` | 유지 | 실제 포스터 레이아웃 작업 위치 |
| `communications/` | 유지 | 한국어 설명과 handoff reference |

## 루트 문서

| 파일 | 상태 | 메모 |
|---|---|---|
| `DATA_ONTOLOGY_AND_CELLREG_GUIDE.md` | 유지 | 데이터 구조와 CellReg index 기준 |
| `FIGURE_STYLE_GUIDE.md` | 유지 | 최종 스타일 기준 |
| `POSTER_ANALYSIS_CONSTITUTION.md` | 유지 | 분석 claim boundary |
| `iNAV_2026_poster_redesign_handoff.md` | 유지 | proposal/section direction |
| `iNAV_2026_today_figure_plan.md` | 보관 | 작업 이력과 이전 계획 |
| `iNAV_2026_submitted_abstract.md` | 보관 | 제출 abstract 원문 |
| `analysis_config.json` | 유지 | 공통 분석 파라미터 |

## 최종 포스터 피겨 후보

### Figure 2 behavior

- `SelectedResultPanels/1_recordingscheduleandbehavioralresult/fig_b_comparison.svg`
- `SelectedResultPanels/1_recordingscheduleandbehavioralresult/fig_b1_profiles.svg`

### Figure 3 HD foundation

- `analysis_session_20260625_123420_5f0c873e/03_figure3_hd_foundation/poster_figures/fig_hd1_cue_absent_top5_examples.svg`
- `analysis_session_20260625_123420_5f0c873e/03_figure3_hd_foundation/poster_figures/fig_hd2_cue_absent_top5_split_half.svg`
- `analysis_session_20260625_123420_5f0c873e/03_figure3_hd_foundation/poster_figures/fig_hd4_within_session_stability_summary.svg`
- `analysis_session_20260625_123420_5f0c873e/03_figure3_hd_foundation/poster_figures/fig_hd7_split_half_mvl_qc.svg`
- `analysis_session_20260625_123420_5f0c873e/03_figure3_hd_foundation/poster_figures/fig_hd12_epoch_mvl_violin.svg`

### Figure 4 registration

- `analysis_session_20260625_123420_5f0c873e/04_figure4_longitudinal_registration/poster_figures/fig_f4_compact_four_day_registry.svg`
- `analysis_session_20260625_123420_5f0c873e/04_figure4_longitudinal_registration/poster_figures/fig_f4_1_four_day_registered_fov.svg`
- `analysis_session_20260625_123420_5f0c873e/04_figure4_longitudinal_registration/poster_figures/fig_f4_2_four_day_registration_summary.svg`

### Figure 5 longitudinal HD-like organization

- `analysis_session_20260625_123420_5f0c873e/05_figure5_across_session_organization/fig_f5_stable_pd_alignment_examples.svg`
- `analysis_session_20260625_123420_5f0c873e/05_figure5_across_session_organization/fig_f5_outlier_pd_alignment_with_context.svg`
- footprint contour panel: user-edited source, likely derived from `05_figure5_across_session_organization/footprint_maps/`

## 보관하지만 포스터 직접 사용 금지

아래는 provenance나 비교에는 유용하지만, 최종 포스터 figure source로 쓰지 않는 것이 좋다.

| 경로 | 이유 |
|---|---|
| `analysis_session_20260624_143135_127dacf2/` | 이전 aligned/parameter attempt; parameter-sensitivity reference |
| `analysis_session_20260624_194732_e637e774/` | ps100 중간 working session; 20260625 session이 supersedes |
| `analysis_session_20260624_214601_525da0c4/` | intermediate validation attempt |
| `analysis_session_20260624_230437_33e2a410/` | intermediate Rayleigh/HD attempt |
| `figures_fov_shift_5sess_20260624_214642/` | FOV shift debug/reference |
| `aligned_datasets/` | earlier full aligned bundle; source tracing only |
| `cellreg/subjects/` | earlier CellReg organization; final scripts should use curated ps100 |

## 폐기 후보

삭제 전에 한 번만 열어보고, 포스터/분석에 연결되지 않은 것이 확인되면 archive 또는 삭제 가능하다.

| 경로 | 폐기 후보 이유 |
|---|---|
| `figures_20260623/` | old dataset/test figures |
| `figures_20260624/` | superseded figure attempt |
| `figures_legacy_pre_review_20260623/` | pre-review legacy output |
| `figures_post_debug_20260624_130119/` | behavior debug output |
| `figures_post_debug_20260624_134804/` | behavior debug output |
| `scripts_20260623/` | old standalone scripts superseded by analysis session scripts |
| `INAV poster bak/` | backup snapshot; keep only until current poster is safely exported |

## Figure 3 내부 폐기 또는 appendix 후보

| 파일 패턴 | 권장 상태 | 이유 |
|---|---|---|
| `fig_hd_qc_*` | appendix/reference | QC용, main poster 아님 |
| `fig_hd5_sessionwise_within_session_stability` | reference | `fig_hd4`가 poster-friendly summary |
| `fig_hd6_epoch_specific_stability` | reference | 직관성이 낮아 main에서 제외 |
| `fig_hd8_epoch_mvl_qc`, `fig_hd9_epoch_pd_coverage_qc` | reference | QC/analysis support |
| `fig_hd10_goal_navigation_mvl_enrichment` | reference | session-level only; n 작음 |
| `fig_hd11_cell_epoch_mvl_delta` | reference | cell-level nested structure 주의 |
| `fig_hd12_epoch_mvl_violin` | poster candidate | distribution view로 직관적 |

## Figure 5 내부 폐기 또는 appendix 후보

| 파일 패턴 | 권장 상태 | 이유 |
|---|---|---|
| `fig_f5_stable_pd_alignment_examples` | poster candidate | 중앙 stable example |
| `fig_f5_outlier_pd_alignment_with_context` | poster candidate | 오른쪽 outlier/context |
| `fig_f5_1*`, `fig_f5_2*`, `fig_f5_3*` | reference | 이전 multi-panel analysis output |
| `fig_f5_compact_*` | draft/reference | label/style가 현재 poster plan과 다름 |
| `fig_f5_square_*` | draft/reference | current center/right split로 superseded |
| `fig_f5_4_three_row_tuning_scatter_panel*` | 폐기 후보 | 여러 variant가 같은 질문을 반복; 최종 plan에서 제외 |
| `manifold_optional/` | optional appendix | poster main claim에는 사용하지 않음 |

## 삭제 전 체크리스트

- 해당 파일이 현재 포스터 SVG에 linked 또는 embedded 되어 있지 않은가?
- 같은 basename의 `.svg`, `.png`, `.json`, `.md`가 모두 legacy인지 확인했는가?
- script가 최종 후보 피겨를 재생성하는 데 필요하지 않은가?
- CellReg 또는 aligned dataset provenance를 잃지 않는가?
- 수동 편집한 SVG라면 원본과 수동 편집 위치가 기록되어 있는가?

## 권장 정리 방식

1. 먼저 이 문서의 `폐기 후보`를 확인한다.
2. 바로 삭제하지 말고 `archive_review_YYYYMMDD/` 같은 폴더로 이동한다.
3. 포스터가 정상적으로 열리고 export되는지 확인한다.
4. 최종 제출 후 archive를 삭제하거나 외장/백업으로 옮긴다.
