# Figure 2A — Goal-centered port preference during cue-guided learning

## 질문과 관찰

LED cue가 제공되는 learning session에서 port visits가 rewarded goal에 집중되는가? 분석된 6 sessions의 goal-port visit 비율은 평균 **90.7 ± 4.4% SEM**이다. 회색 선은 session, 파란 선과 band는 session mean ± SEM이다.

## 계산과 sample unit

각 port visit을 goal 기준 circular offset `-4…4`로 변환했다. `P(offset=k) = 100 × N_visits(k) / N_all_visits`. Sample unit은 session이며 visit을 독립 표본으로 취급하지 않는다.

## 포함 및 제외

- 2 subjects, 6 cue-guided learning sessions
- **Eligibility:** cue-guided learning first-choice accuracy ≥60%
- ROS-2172 goal=4 `scan9FYB58IO`가 기준 미달이므로 해당 learning–recall cycle 전체 제외
- 학습 기준 미달 cycle의 다음 날을 learned-goal memory recall로 해석하지 않는다.

## 안전한 해석과 한계

분석된 learning sessions에서 port visits는 instructed goal에 강하게 집중되었다. 모든 session이 동일하게 학습되었다거나 cue-absent recall과 동등하다고 주장하지 않는다.

## 다음 질문

- Transparency용 전체-cycle sensitivity에서 평균과 분산은 어떻게 변하는가?
- first visit만 사용해도 같은 profile인가?
- subject별 결과가 일관적인가?

## 파일

`fig_b1a_learning_preference.svg/.png/.json`; `scripts/make_fig_b1a_learning.py`
