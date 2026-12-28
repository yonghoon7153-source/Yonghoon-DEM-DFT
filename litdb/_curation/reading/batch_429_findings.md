# 배치 429 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-345)

카드 = `hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd` (원문 = 출판사 PDF 8 쪽 + SI 12 쪽 · Fig. 1–5 · S1–S8 · Table S1 · 식 1–3 · S1–S4 · 크롭 44 = 그림 13 + 표 1 + 확대 4 + 식 6 + 근거 문단 20 · digitized.csv 449 행 · 공개 원자료에서 q 지도 · 용량을 셈하고 임피던스를 읽음).
서지 = Hartel J., Ketter L., Schlautmann E., Šimon E., Végsö K., Ayyanusamy P., Bernges T., Siffalovic P., Zeier W. G., *On the Role of Reaction Current Distribution to Attain Competitive Solid-State Batteries*, Angew. Chem. Int. Ed. 65 (2026) e2890151, DOI 10.1002/anie.2890151.
⚠ 같은 1저자의 `hartel2024_transition_metal_substitution_argyrodite_structure_transport` 와 다른 논문이다. SOC 는 얻은 용량 (54 · 63 mAh/g) 으로 나눈 비율이다. 전도도는 374 MPa 로 누르고 뺀 뒤 60 MPa 를 다시 건 채의 값이고, operando 양극은 50 MPa 로 눌렀다. Li5.5 = Li₅.₅PS₄.₅Cl₁.₅. 쪽 = PDF 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (순수 SE 는 374 MPa 의 전도도 2.5(1) · 7.8(1) mS/cm 뿐 · 기공 · 진밀도 없음).

## b — 탈압 되돌아옴
이 배치에 없음 (만든 뒤 60 MPa 를 다시 건 상태에서만 잼).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (탄성계수 22 GPa (SE) · 150 GPa (NCM) 는 Deng 외 2015 · Kim 외 2016 의 인용 · SI p.S10).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (저항망은 3D 100³ 복셀 · δ 는 1D).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd | 인쇄된 기공 없음. 374 MPa 셀의 무게와 두께 (약 110 · 130 · 150 µm) 로 어림하면 약 16–18 % (진밀도 NCM 4.78 · SE 1.64 g/cm³) 또는 20–22 % (SE 1.86) | p.4 · SI p.S4 · 카드 §4-G | [카드 산술] | 두께가 "approximately" 이고 재는 법 없음 (±3 %p 넘게 흔들림) · 인용 대상 아님

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd | 유효 전도도는 374 MPa 로 누른 펠릿, 회절은 50 MPa 로 누른 양극이라 회절 셀의 δ 를 알 수 없다 | SI p.S4–S5 · 카드 §14 | [본문] + [카드 해석] | 50 MPa 양극의 전도도는 재지 않음
- [j] hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd | SE 격자 변형이 한 회 뒤 처음으로 되돌아온다 (Δε/ε₀ 눈금 −0.3–0.5) | Fig. S8 · SI p.S10–S11 | [본문] | 처음 변형 ε₀ 의 값이 없어 응력으로 못 바꿈 · 틈과 균열은 보지 못함

## k — DEM 의 한계
- [k] hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd (Hartel 외 2026, Angew. Chem. Int. Ed. 65, e2890151) | 말 없음 (DEM 언급 없음)

## l — 소성변형이 왜 어려운가
- [l] hartel2026_reaction_current_distribution_high_loading_ncm83_argyrodite_operando_hexrd (Hartel 외 2026, Angew. Chem. Int. Ed. 65, e2890151) | 말 없음

## m — 받아들일 통찰
- [m] δ 는 회로를 닫는 순간의 값이라 전극끼리의 차례와 먼저 반응하는 쪽 (ε/δ) 까지만 쓰고, σ 의 출처 · 압력 상태 · σ₀ · 두께 · 전류 · 전달 계수를 함께 적는다 · 단계 7 · 근거 = 차례는 충전 뒤쪽의 회절 (셀 하나씩) 과 용량이 받친다. 처음 분포의 크기는 이 자료로 시험되지 않았다 (카드 §4-C). δ 가 20.6–23 으로 비슷한 조건들의 용량은 율과 이력에 따라 16–95 mAh/g 로 갈린다 (저자도 δ 로 용량 값을 셈하지는 않음 · 율 시험의 회차와 율의 짝은 카드의 풀이 · 카드 §4-E)
- [m] 순수 상의 값만 넣은 저항망은 SE 가 끊기기 시작하는 조성에서 이온 쪽을 24–27 배 높게 낸다 · 단계 7 · 흐름 밖: 접촉망 수송 계산의 점검 · 근거 = `Fig4.csv` (NCM 60 vol%) ↔ Fig. S4a · Fig. 2 캡션 (58 : 42) · 카드 §4-D
- [m] 정규화한 SOC 를 견줄 때 분모를 이론 용량에 대어 적는다 · 단계 0 · 흐름 밖: 두께 방향 반응 계산의 대조 · 근거 = SOC 100 % 가 이론의 27 · 31 % (Fig. S6 · 카드 §3-5)
- [m] 두께 방향 q 지도 (공개 csv) 를 시간에 따른 반응 계산의 대조 자료로 쓴다. SOC 30 % 아래와 Li5.5 셀의 x < 80 µm 는 뺀다 · 흐름 밖: 두께 방향 반응 · 근거 = 맞춤의 아래 한계로 보이는 칸과 약한 회절 세기 (카드 §4-F)

## n — 논문 에이전트 후보
- [n] J. S. Newman and C. W. Tobias, "Theoretical Analysis of Current Distribution in Porous Electrodes," Journal of the Electrochemical Society 109 (1962): 1183 (원문 ref 25) | m: δ 의 원래 식과 과전압이 작은 구간 | 카드 없음 확인
- [n] T. Bernges, L. Ketter, B. Helm, M. A. Kraft, K. A. See, and W. G. Zeier, "Transport Characterization of Solid-State Li2FeS2 Cathodes From a Porous Electrode Theory Perspective," EES Batteries 1 (2025): 172–184 (원문 ref 24) | m: 전고체에 댄 앞선 논문 | 카드 없음 확인
- [n] A. L. Davis, V. Goel, D. W. Liao, et al., "Rate Limitations in Composite Solid-State Battery Electrodes: Revealing Heterogeneity With Operando Microscopy," ACS Energy Letters 6 (2021): 2993–3003 (원문 ref 15) | 흐름 밖: 반응이 몰리는 곳의 영상 | 카드 없음 확인
- [n] R. Bradbury, G. F. Dewald, M. A. Kraft, et al., "Visualizing Reaction Fronts and Transport Limitations in Solid-State Li—S Batteries Via Operando Neutron Imaging," Advanced Energy Materials 13 (2023): 2203426 (원문 ref 13) | 흐름 밖: 움직이는 반응대 | 카드 없음 확인
- [n] Y. Rudel, M. A. Kraft, L. Ketter, and W. G. Zeier, "Exploring the Temperature and Composition Dependence of the Ionic Transport in Solid-State Battery Composites," PRX Energy 3 (2024): 033004 (원문 ref 33) | 흐름 밖: 조성마다 유효 이온 전도도 | 카드 없음 확인

## 카드 문제
- `yun2026_thick_cathode_kinetic_bottleneck_hybrid_catholyte_lzc_lpsc16` 391 줄과 `batch_209_findings.md` 65 줄: 이 논문을 "δ 식을 황화물 복합양극에 옮긴 원전" 이라 적는다. 원문 p.2 는 전고체에 옮길 수 있다는 말에 Bradbury 외 2023 · Bernges 외 2025 를 들고 처음이라고 적지 않는다. 65 줄의 "카드 없음" 은 낡았다.
- 이 카드의 원문에서 어긋나는 곳은 카드 §14 (결론이 바뀌는 것 없음 · 값을 옮길 때 조심 아홉 · 오타 수준 여섯).
