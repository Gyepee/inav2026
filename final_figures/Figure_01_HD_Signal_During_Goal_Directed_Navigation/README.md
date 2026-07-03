# Figure 1 - HD Signal During Goal-Directed Navigation

이 폴더는 실제 iNAV 2026 포스터에 사용한 Figure 1 관련 피겨와 추적 파일을 모은 최종 패키지입니다.

## Poster Panels

- `panel_a_example_hd_cells`: Figure 1a, cue-absent goal-directed navigation 중 HD-like cell 예시.
- `panel_b_matched_footprint_contours`: Figure 1b, session day 간 matched HD cell footprint contour.

## Supporting Panels For Appendix

- `support_between_session_pd_stability`: session 간 preferred direction 안정성 요약.
- `support_between_session_mvl_stability`: session 간 MVL/HD strength 안정성 요약.
- `support_tuning_scatter_pv`: matched cells의 tuning scatter 및 population-vector 관련 보조 패널.

## Provenance

- 각 서브폴더에는 원본 `.svg`와 함께 동일 basename의 `.png`, `.md`, `.json`, 필요 시 `.csv`를 같이 복사했습니다.
- `source_manifest.json`에는 원본 상대 경로와 복사 위치가 기록되어 있습니다.
- 원본 분석 세션 폴더는 수정하지 않았습니다.

## Appendix Agent Handoff

다음 에이전트는 각 서브폴더의 `APPENDIX_QUESTIONS.md`를 먼저 읽고, 기존 `.md/.json/.csv`에서 수치와 방법 정보를 확인한 뒤 부록 패널 또는 보충 설명을 만들면 됩니다.
