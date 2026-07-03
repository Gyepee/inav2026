# Figure 2D — First-choice latency

## 질문과 관찰

Trigger-zone entry 후 첫 port entry까지 걸리는 시간은 두 조건에서 어떻게 관찰되는가? Session-median latency의 pair 평균은 cue-guided learning **2.89 s**, cue-absent recall **4.20 s**다. 다섯 pairs에서 증가하고 한 pair에서 감소한다.

## 계산과 sample unit

`Latency_trial = t(first port entry) − t(trigger-zone entry)`. Session 내 trial latency의 median을 사용하며 colored bar는 session medians의 arithmetic mean이다. Sample unit은 session pair다.

## 포함 및 제외

- accuracy와 동일한 6 analyzed pairs
- ROS-2172 goal=4 pair는 learning accuracy <60%로 memory eligibility 기준 미달
- timeout, missing trigger, extreme latency 처리는 Step 0에서 audit한다.

## 안전한 해석과 한계

Cue-absent recall에서 latency가 더 긴 경향이 관찰되지만 pair 간 변이가 있다. 기억 탐색만의 효과 또는 확정된 condition effect라고 주장하지 않는다.

## 다음 질문

- path length와 speed를 통제해도 pattern이 남는가?
- correct first-choice trials만 보면 어떠한가?
- latency distribution과 timeout censoring은 어떠한가?

## 파일

`fig_b3_latency.svg/.png/.json`; `scripts/make_fig_b3_latency.py`
