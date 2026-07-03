# Unused Figure Library

이 폴더는 현재 포스터 Figure 1 최종 패키지에 사용하지 않은 SVG 기반 산출물을 라이브러리화한 것입니다.

## Structure

- `by_source_path/`: 원래 상대 경로를 그대로 보존한 복사본입니다.
- `library_manifest.json`: 파일별 원본 경로, 라이브러리 경로, basename, 확장자, 크기 정보.
- `library_manifest.csv`: spreadsheet에서 빠르게 훑기 위한 동일 정보 CSV.

## Notes

- `INAV poster bak` 백업 폴더와 `final_figures` 폴더는 라이브러리 대상에서 제외했습니다.
- 각 SVG는 동일 basename의 `.md`, `.json`, `.png`, `.csv` 등 추적 파일과 함께 복사했습니다.
- 원본 분석 세션 폴더는 수정하지 않았습니다.

## Suggested Use

다음 에이전트가 부록을 만들 때는 `library_manifest.csv`에서 관련 keyword를 먼저 찾고, `by_source_path` 아래의 복사본을 확인한 뒤 원본 경로를 manifest로 역추적하면 됩니다.
