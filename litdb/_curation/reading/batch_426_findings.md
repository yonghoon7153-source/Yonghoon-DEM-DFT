# 배치 426 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-342)

카드 = `kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells` (원문 = 본문 12 쪽 + SI 24 쪽 · 크롭 59 = 그림 27 + 식 12 + 근거 문단 20 · 표 없음).
서지 (k · l 인용용) = S. Kim, D. Kim, C. Kim, C. Hwang, W. S. Kim, H. J. Jang, J.-W. Lee, *Kinetic diagnostic framework for early-life screening of Li-ion batteries prone to Li-plating-induced deterioration in health*, Energy Storage Mater. 2027, 94, 105744, DOI 10.1016/j.ensm.2026.105744.
재료 = NCM | 흑연 · **액체 전해질** · 상용 원통형 셀 (황화물 전고체 아님).  쪽 = PDF 쪽 (논문 번호 105744 라 인쇄 쪽과 같음), SI 는 S-n.

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음.

## k — DEM 의 한계 (서지: Kim et al., Energy Storage Mater. 2027, 94, 105744)
- [k] kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells | **말 없음** | — | — | —

## m — 받아들일 통찰
- [m] kim2027_kinetic_diagnostic_li_plating_electrode_balance_cylindrical_cells | **새 진단 지표는 가장 간단한 지표 (처음 용량) 와 같은 축에 놓고, 그것을 고정해도 남는 몫을 셈한다**: SOH 10 회째와의 r 이 SER 0.75 · SEV 0.70 이고 처음 0.1C 용량은 0.91 이다 (n = 25).  그림의 점을 짝지어 셈하면 용량을 고정한 SER 의 부분 상관은 0.22 (짝을 바꾸면 0.17–0.36 · 95 % 구간 약 −0.2 ~ 0.6) 로 0 과 구별되지 않는다 (참고 셈 · 저자의 기전에서 n/p 가 작으면 용량도 함께 줄어 원인의 일부가 지워짐 · p.4).  우리 쪽 = 흐름 밖: 셀 사이 산포와 진단 지표의 평가 | Fig. 5f · 5g · S13 (카드 §3-2) | [본문] · 부분 상관은 [카드 산술 · 판독] | SOH 를 맞히는 몫만 말한다.  저자의 주장은 석출 위험을 더해 보여 준다는 보완이고, 셀마다의 석출량이 없어 그쪽은 시험되지 않았다
- [m] 같은 카드 | **저항을 SOC 를 따라 재고 셀마다의 최솟값으로 나누면 넓이의 몫이 지워진다**: 저자의 논리는 R_ct = RT/(F A i₀) 에서 A 가 일정하다는 데 기댄다.  전고체 복합 양극은 A 도 SOC 를 탈 수 있어 그대로 옮기지 않는다.  우리 쪽 = 단계 7 (저항을 실측과 견줄 때 SOC 를 맞춤) | p.6 (카드 §9-2) | [본문] · 전고체 쪽은 [카드 해석] | `kawaguchi2026_se_size_soc_dependent_cathode_resistance` 의 황화물 셀은 전하 이동 저항이 SOC 80 % 에서 1.3–1.4 배로 올랐다가 100 % 에서 되내려간다 (그 카드의 판독 ±2 Ω)
- [m] 같은 카드 | **급히 죽는 셀은 천천히 주는 셀과 따로 다룬다**: 60 회 뒤 셀이 급히 떨어지기 시작하자 r 이 0.69 → 0.32 로 무너졌고 (SER · 63 → 80 회 · 이때까지 세 셀), 다섯이 모두 떨어진 100 회에는 0.41 이다.  그 다섯은 넷이 SER 이 낮은 쪽 (25 개 가운데 17–25 위), 하나가 위쪽 (7 또는 10 위) 이다.  우리 쪽 = 흐름 밖: 단락 진단 | Fig. 5d · 5h · p.7 (카드 §3-3) | [판독 · 10 회째 SOH 로 Fig. 5f 와 짝지음 · Fig. 5d 의 색 순위와는 두 셀이 어긋남] | 저자는 내부 단락일 수 있다고 (*"potentially"*) 적고 확인하지 않았다

## n — 논문 에이전트 후보
- [n] S. Kim, H.R. Shin, W. Lee, W.S. Kim, H.J. Jang, J.-W. Lee, Tracking lithium plating-induced health degradation based on battery dynamics, Appl. Energy 409 (2026) 127491. | 흐름 밖 — 같은 그룹의 앞 논문 · 석출과 수명을 동역학으로 잇는 법 · 카드 §13 | papers/ 파일 없음
- [n] L. Xu, Y. Xiao, Y. Yang, R. Xu, Y.-X. Yao, X.-R. Chen, Z.-H. Li, C. Yan, J.-Q. Huang, In situ Li-plating diagnosis for fast-charging Li-ion batteries enabled by relaxation-time detection, Adv. Mater. 35 (2023) 2301881. | 흐름 밖 — 되돌아옴 시간으로 석출을 잡는 방법 · 카드 §13 | papers/ 파일 없음
- [n] Y. Huang, X. Lai, X. Han, Y. Yuan, D. Ren, D. Qiao, J. Zhu, Y. Zheng, L. Lu, M. Ouyang, Mechanism of lithium plating and stripping in lithium-ion batteries induced by overhang failure defects, Cell Rep. Phys. Sci. 5 (2024) 102299. | 흐름 밖 — 음극 여유의 결함과 석출을 바로 잇는 자료 · 카드 §13 | papers/ 파일 없음
- [n] R. Morasch, H.A. Gasteiger, B. Suthar, Li-ion battery active material impedance analysis I: comparison of measured NCM 111 kinetics with Butler-Volmer equation based predictions, J. Electrochem. Soc. 170 (2023) 080522. | 단계 7 — NCM 의 전하 이동 저항이 SOC 를 타는 모양 · 카드 §13 | papers/ 파일 없음 (같은 1저자의 2018 년 논문 카드는 있음)
- [n] C.R. Birkl, M.R. Roberts, E. McTurk, P.G. Bruce, D.A. Howey, Degradation diagnostics for lithium ion cells, J. Power Sources 341 (2017) 373–386. | 흐름 밖 — SOH 가 준 까닭 (Li 재고 손실 ↔ 활물질 손실) 을 가르는 틀 · 카드 §13 | papers/ 파일 없음

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드에서 연 줄 (`kawaguchi2026_…` 89 줄 · `tron2023_…` 105 줄 · `liang2026_stacking_…` 344 줄 · `kang2026_site_…` 144 줄 · `kim2025_impedance_…` 156–175 줄 · `danner2016_…` 24 줄) 에서 이 논문과 어긋나는 곳은 없다.
