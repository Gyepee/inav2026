# scan9FYF7CZS__rank01__roi0121

## 질문과 관찰

Corrected aligned dataset에서 높은 directional concentration을 보이는 exploratory HD candidate인가? 이 cell의 occupancy-normalized tuning-bin MVL은 **0.758**, preferred direction은 **161.2°**다. SpatialTuningExplorerV4 방식의 secondary framewise-signal MVL은 **0.713**다.

## 데이터와 계산

- Session: `scan9FYF7CZS` (ROS-2172, learning)
- Cell: `neuron_121` / ROI column 121
- Valid pose frames: 6561
- Occupancy criterion을 통과한 angular bins: 51/60
- Corrected inputs: `pose.csv.gz`, `frame_events.csv.gz`, `neural.h5/spike_rate`
- HD = `atan2(nose_y-neck_y, nose_x-neck_x)`
- Tuning = angular-bin deconvolved activity integral / angular occupancy time

## High-activity peak markers

점은 전기생리 spike가 아니라 deconvolved calcium-activity amplitude trace의 local high-activity peak다. Cell trace의 97th percentile 이상이며 peak 간 최소 4 frames를 둔다. Marker area는 이 cell의 선택된 peak amplitude 5–95% 범위를 3–90 pt²로 정규화하고 square-root compression을 적용했다. 따라서 크기는 cell 내부 상대값이며 absolute spike count나 cell 간 amplitude 비교가 아니다. 색은 peak 당시 head direction이다.

## 해석 한계

이 gallery는 candidate selection용이다. Arena pixel→cm calibration이 없어 3 cm/s speed gate를 적용하지 않았고 Rayleigh/shuffle, split-half, Search-vs-Goal-directed-navigation stability도 아직 통과 조건에 포함하지 않았다. 최종 HD classification이나 poster 대표 cell 확정으로 해석하지 않는다.

## 다음 검증

- 3 cm/s gate 적용 후 MVL/PD 재계산
- Rayleigh 또는 circular time-shift shuffle
- split-half tuning stability
- Search vs Goal-directed navigation epoch stability
- event count와 directional occupancy visual audit
