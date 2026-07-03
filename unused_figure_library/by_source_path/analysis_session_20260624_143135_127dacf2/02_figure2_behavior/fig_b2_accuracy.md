# Figure 2C — First-choice accuracy

## 질문과 관찰

첫 port choice가 goal과 일치하는 비율은 두 조건에서 어떻게 관찰되는가? 분석된 6 pairs의 mean은 cue-guided learning **96.4%**, cue-absent recall **86.9%**다. 네 pairs는 높은 accuracy를 유지하고 두 pairs는 recall에서 69.2%와 65.8%를 보인다.

## 계산과 sample unit

`Accuracy_session = 100 × mean(first_choice_correct)`. 회색 선은 같은 subject/goal의 learning–recall pair다. Trial 수는 JSON에 보고하지만 plotted unit은 session pair다. y-axis는 0–100% 전체 범위를 보여준다.

## 포함 및 제외

- 2 subjects, 6 analyzed pairs
- Learning accuracy ≥60%인 cycle만 memory-eligible로 포함
- ROS-2172 goal=4 pair는 learning criterion 미달로 제외
- Eligible learning 이후 recall accuracy가 60% 미만인 두 pairs는 결과 variability이므로 그대로 포함

## 안전한 해석과 한계

분석된 pairs의 cue-absent recall accuracy는 전반적으로 높지만 variability가 크다. Cue removal이 차이의 유일한 원인이거나 paired difference가 유의하다고 주장하지 않는다.

## 다음 질문

- Transparency용으로 7번째 failed-learning pair를 표시하면 descriptive result는 어떤가?
- subject-level summary와 binomial uncertainty는 어떤가?
- trial count와 motivation이 낮은 두 recall sessions를 설명하는가?

## 파일

`fig_b2_accuracy.svg/.png/.json`; `scripts/make_fig_b2_accuracy.py`
