# batch 307 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · N-242)

대상: `zhang2026_contouring_li_lpscl_interface_voiding_discharge` · N-242 (1저자 12-22 업로드 · argyrodite 묶음 4 번 · "교수님께서 주신 li/lpscl 논문") · 본문 11 쪽 + SI 23 쪽 (그림 S1–S22 · 표 S1–S2)
서지: S. Zhang, B. Hu, D. L. R. Melvin, D. Spencer-Jolly, X. Gao, L. Wang, L. Yang, C. W. Monroe, P. G. Bruce, *Contouring mitigates voiding at the lithium/ceramic electrolyte interface on discharging solid-state batteries*, *Nat. Energy* **11**, 1747–1757 (2026) · DOI 10.1038/s41560-026-02172-w

실험 주 + 연속체 모형 보조. DEM 0 · MPM 0 · DFT 0. 쪽 = 저널 쪽 (PDF 쪽 = 저널 − 1746) · SI 쪽 = SI PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

- [a] zhang2026_contouring | 압력별 곡선 없음. 한 점 어림만: 일축 400 MPa 펠릿 30 mg / 지름 5 mm / ≈1 mm → 겉보기 1.53 g cm⁻³ · 얇은 셀 2.4 mg / ≈80 µm (WIP 450 MPa · 80 °C) → 1.53 g cm⁻³ | 카드 §12 · p.1755 | [카드 산술] | 두께가 'approximately' · '~' 어림값 · 진밀도 원문에 없음 · 뺀 뒤 값 → 기공률로 바꿔 쓰지 않는다
- [a] 같은 카드 | 단면 결함 분율 달걀판 13.8–14.4 % · 평면 13.7–14.9 % (FIB-SEM 다섯 구역) · 둘 다 17.9 % (XCT) | `Table S1` · `Fig. S21c,d` | [본문] | '결함' 정의 · 문턱 없음 · 2D 단면

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (틀을 뗀 뒤 무늬가 남는다는 XCT 정성 그림만 · 스프링백 측정 0).

## c — 항복·경도·크리프와 환산

- [c] zhang2026_contouring | Li 를 멱법칙 크리프 유체로 풀었으나 n · A · Q 를 적지 않음 | SI p.5 Note 1 | [미확인] | 참고 29 (*Energy Environ. Sci.* 17, 1448) 로 미룸 · SE 역학 값 0

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (연속체 모형은 처음부터 3D 한 주기 · 2D 비교 없음).

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

- [i] zhang2026_contouring | 압력별 값 없음. 한 점 어림: 양극 복합체 5.2 mg / 지름 5 mm / ≈120 µm → 2.21 g cm⁻³ (75 : 22 : 3 · WIP 450 MPa · 80 °C) | 카드 §12 · p.1755 · `Fig. 7a` | [카드 산술] | XCT 어림 두께 · 진밀도 원문에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

이 배치에 없음 (저자 한계 = 공극 예측 모형 없음 · 3D 인쇄 해상도 · 큰 셀 미확인 — 입자 가압과 무관).

## k — DEM의 한계

- [k] `zhang2026_contouring_li_lpscl_interface_voiding_discharge` (S. Zhang et al., 2026, *Nat. Energy* 11, 1747) | **말 없음** (DEM 을 쓰지도 인용하지도 않는다) | — | [본문] | —

## l — 소성변형이 왜 어려운가

- [l] `zhang2026_contouring_li_lpscl_interface_voiding_discharge` (S. Zhang et al., 2026, *Nat. Energy* 11, 1747) | **말 없음** (SE 분말의 소성 변형 계산 0 · Li 쪽만 비압축 점성 흐름) | SI p.5 | [본문] | 맞춘 값 · 검증 · 비용 미기재

## m — 받아들일 통찰

- [m] zhang2026_contouring | 면적비가 같은 (1.44) 세 무늬의 CCS 가 ≈4.8 · 4.2 · 1.1 mA cm⁻² 로 갈린다 → 계면 접촉을 평가할 때 '접촉 면적' 과 '물질이 옮겨 갈 거리 (크기)' 를 따로 적는다 · 흐름 밖: 접촉 손실 · 계면 저항 모형 | `Fig. 1d` · 식 (1) · 카드 §3a | [판독] · [카드 산술] | 큰 무늬는 작업극 지름 1 mm 와 얽힘
- [m] 같은 카드 | 임계값을 옮길 때 '안정 ↔ 실패' 괄호 · 용량 · 판정식을 같이 적는다 — 원문의 '열 배' 는 평면의 실패 값 (0.2) 과 무늬의 안정 값 (2) 을 견준 것이고 같은 잣대면 20 배 · 15 배다 · 흐름 밖: 문헌 대조표 규약 | p.1750–1751 · `Fig. S7b` · `Fig. S8a,b` · 카드 §10 ① | [본문] · [카드 산술] | 계단이 거칠다
- [m] 같은 카드 | 비압축 흐름 모형에서 적층압은 압력 기준만 옮긴다 → 한 압력 (7 MPa) 에서 푼 '좋은 영역' 을 저압에 그대로 쓰면 부호가 뒤집힐 수 있다. 모형 결과를 다른 압력에 쓸 때는 기준 이동을 먼저 셈한다 · 흐름 밖: Li 크리프 · 공극 모형 | `Fig. 2b,d` · 카드 §6-2 | [판독] · [카드 산술] | n = 6.56 은 masias2019 값
- [m] 같은 카드 | 그림 하나 (에너지 밀도 막대) 를 두께 합으로 되풀어 형상 기호 H 의 정의 (진폭인가 높이인가) 를 확인했다 → 문헌 형상값을 입력으로 쓰기 전에 다른 산출값으로 정의를 확인한다 · 흐름 밖: 문헌 입력 점검 | `Fig. 6` · SI p.20 · 카드 §3f · §6-3 | [판독] · [카드 산술] | —

## n — 논문 에이전트 후보

- [n] Zhang, S. et al. Influence of contouring the lithium metal/solid electrolyte interface on the critical current for dendrites. Energy Environ. Sci. 17, 1448–1456 (2024) | 이 논문 모형의 지배식 · 상수 원전이자 같은 무늬의 충전 쪽 (c · m) | 참고 29 · SI 참고 6 · 카드 §4c | 카드 없음
- [n] Wang, T. et al. Fatigue of Li metal anode in solid-state batteries. Science 388, 311–316 (2025) | 낮은 전류에서도 생기는 공극 — Li 피로 (c · m) | 참고 35 · 카드 §3b | 카드 없음
- [n] Zaman, W. et al. Temperature and pressure effects on unrecoverable voids in Li metal solid-state batteries. ACS Appl. Mater. Interfaces 15, 37401–37409 (2023) | 압력 · 온도와 회복 안 되는 공극 (m) | 참고 17 · 카드 §17 | 카드 없음
- [n] Lee, K. & Sakamoto, J. Li stripping behavior of anode-free solid-state batteries under intermittent-current discharge conditions. Adv. Energy Mater. 14, 2303571 (2024) | 간헐 (펄스) 방전의 선행 (m) | 참고 36 · 카드 §17 | 카드 없음

## 카드 문제

- 원문 안의 어긋남 (카드 §10): '열 배' 의 잣대가 다름 (평면 실패 0.2 ↔ 무늬 안정 2) · 달걀판 최대 국부 전류 3.1 (`Fig. S1b`) ↔ 골 바닥 ≤ 1.4 mA cm⁻² (`Fig. 2a`) · 모형은 7 MPa 만인데 결론은 2 · 0.1 MPa · 결함 밀도 ≈14 % (`Table S1`) ↔ 17.9 % (`Fig. S21`) · 'around 70 %' 는 0.46/0.7 = 66 % · SI Note 2 Li 38.5 µm ↔ 식 (S4) 로 37.3 µm · `Fig. S10` 압력 · 온도가 캡션에 없음.
- 다른 카드와 어긋난 곳: 없음 (대조한 것 = kasemchainan2019 §3b · spencerjolly2021 §3a 의 평면 임계 전류 — 크기 순서가 맞음). 이 논문을 2 차 인용한 카드 없음.
- 비교 단계 보강 (12-22 · kotakadi2025 · baer2026 과 견줌): 카드에 초록의 단서 (공극을 완전히 없애지는 않음 · p.1747) · WLTP 요구값 (p.1753) · baer2026 연결을 더했다. 틀린 값은 찾지 못했다.
