# 배치 412 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-328)

카드 = `usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte` (원문 = 본문 24 쪽 (인쇄 p.A3403–A3426) + SI 9 쪽 · 크롭 48 = 그림 19 + 표 7 + 식 2 + 근거 문단 20 · 판독 원자료 173 행).
서지 (k · l 인용용) = Usseglio-Viretta F. L. E., Colclasure A., Mistry A. N., Claver K. P. Y., Pouraghajan F., Finegan D. P., Heenan T. M. M., Abraham D., Mukherjee P. P., Wheeler D., Shearing P., Cooper S. J., Smith K., *Resolving the Discrepancy in Tortuosity Factor Estimation for Li-Ion Battery Electrodes through Micro-Macro Modeling and Experiment*, J. Electrochem. Soc. 165 (14) (2018) A3403–A3426, DOI 10.1149/2.0731814jes.
재료 = NMC532 · 흑연 전극 14 개 (액체 전해질).  고체전해질 · 압밀 계산은 없다.  CBD = 탄소–바인더 영역 · τ = tortuosity factor (우리 tau2 자리).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (압연 전 · 뒤의 기공만 있고 하중을 적지 않았다).

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (접촉 계산 없음 · τ 풀이의 화소 민감도는 m 에 적음).

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (액체 전극의 압연 전 · 뒤 기공 · 압력 없음).

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음.

## k — DEM 의 한계
- [k] usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte | **말 없음** (DEM 을 쓰지 않는다).  거시 모형의 구 가정이 판 모양 흑연에는 *"far less than adequate"* 라는 말만 있다 (p.A3423) | 카드 §9 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte | **말 없음** (압연 뒤의 모양은 CT 로 받는다) | 카드 §9 | — | —

## m — 받아들일 통찰
- [m] usseglioviretta2018_tortuosity_factor_xct_cbd_correction_macromodel_blocking_electrolyte | **안 보이는 막는 상은 이름을 붙이고 두 끝으로 셈한다**: CT 에 안 보이는 CBD 를 겉의 막 (ω 0.01) ↔ 손가락 꼴 (ω 0.99) 로 만들어 넣어 τ 의 배수를 1.42–1.81 (NMC) · 1.35–1.60 (흑연 · 둘 다 압연 전극의 부피 몫) 의 폭으로 냈다.  단계 7 (PTFE · VGCF 를 어느 상으로 셌는지) | p.A3414–A3416 · Fig. 6 · 7 (카드 §2-4 · §7) | [본문 + 카드 해석] | 액체 전극의 배수라 값은 옮기지 않음 · CBD 의 실제 모양은 재지 않음
- [m] 같은 카드 | **τ 의 배수와 전도도의 배수를 갈라 적는다**: 막는 상은 기공도 차지하므로 1-CAL 의 유효 확산은 k 1.42–1.81 이 아니라 약 1.9–2.5 배 준다 (k × 0.499/0.368).  단계 7 의 보고 방식 | 식 1 · Table III (카드 §4-3) | [카드 산술] | CBD 를 통로가 아닌 속 찬 상으로 놓은 셈
- [m] 같은 카드 | **실험과 견줄 때는 τ 보다 N_M (= τ/ε) 을 먼저 본다**: 실험 점의 기공은 잰 값이라 배합값과 −7.6 … +5.3 %p 다르고, 견주는 법 (τ 끼리 · 같은 기공의 곡선 · N_M) 에 따라 겹치는 전극이 10 중 6 · 6 · 5 로 구성까지 바뀐다 (곡선으로 본 10 가운데 넷은 맞춤 범위 밖).  단계 0 · 7 | Fig. 4 설명문 (카드 §4-1 · §4-5) | [판독 ±0.001 + 카드 산술] | 잰 기공의 재는 법이 적혀 있지 않음
- [m] 같은 카드 | **풀이 오차를 한 번은 두 방법으로 잡는다**: 구불구불한 흑연 (5-CAL) 에서 화소를 키우면 유한차분은 4.6 → 6.2, 유한요소는 4.4–4.9 → 3.4–3.6 으로 거꾸로 간다.  단계 7 의 복셀 풀이 검산 (정해진 기하 여섯은 Table S3) | Fig. S2 (카드 §4-8) | [판독] | NMC 에서는 훨씬 작다

## n — 논문 에이전트 후보
- [n] A. N. Mistry, K. Smith, and P. P. Mukherjee, ACS Applied Materials & Interfaces, 10(7), 6317 (2018). (원문 참고 6 그대로) | m · 단계 7 — 막는 상을 ω 하나로 막 ↔ 손가락 꼴로 만들어 넣는 규칙의 원전 · 카드 §16 | papers/ 파일 없음 (`duquesnoy2020_…` · `chouchane2021_…` 가 인용만) · wishlist 에 없음
- [n] L. Zielke, T. Hutzenlaub, D. R. Wheeler, I. Manke T. Arlt, N. Paust, R. Zengerle, and S. Thiele, Advanced Energy Materials, 4, 1301617 (2014). (원문 참고 66 그대로) | m · 단계 7 — CT 골격에 CBD 를 만들어 넣은 앞선 예 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음 (2015 년 논문은 있음)
- [n] P. Pietsch, M. Ebner, F. Marone, M. Stampanoni, and V. Wood, Sustainable Energy & Fuels, 2, 598 (2018). (원문 참고 80 그대로) | m · 단계 0 — 분할 오차가 τ 로 번지는 크기 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §12 에 무게별로 적었다 (결론을 읽을 때 조심 3 · 값을 옮길 때 조심 4 · 오타 · 작은 어긋남 4).
- `ge2022_xct_initial_structure_dem_calendering_nmc333` 184 줄: 그 카드가 읽은 실험 다섯 점 (0.335, 2.47) · (0.362, 3.60) · (0.368, 2.92) · (0.474, 2.24) · (0.491, 2.07) 은 이 논문 Table III 의 **배합 기공 · 구간의 아래 끝** (3-CAL 은 0.366 · 3.69) 과 짝이 맞는다.  원문의 실험 점은 잰 기공 (0.377 · 0.290 · 0.343 · 0.510 · 0.516 [판독]) 에 찍혀 있다.
- `vajja2027_image_based_tortuosity_bayesian_regression` 227 줄의 [미확인] (결착제를 어느 상으로 분할했나): 그 카드의 기공 (36.8 % 등) 이 이 논문의 배합 기공과 같으므로, CBD 만큼 활물질을 부풀린 둘째 분할 (기공만에 맞춤) 일 수 있다 [카드 해석].  다만 압연 전극의 τ 는 그 카드 2.07–2.47, 이 논문 Fig. 3a 의 둘째 분할 2.41–3.09 [판독] 로 달라 확정하지 않는다.
- `jeon2026_xct_lbm_electrolyte_wetting_calendered_electrodes` 636 줄 · `lu2020_insitu_nanoct_calendering_microstructural_evolution` 421 줄의 "카드 없음" 은 이제 낡았다.
