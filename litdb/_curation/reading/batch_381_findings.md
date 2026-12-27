# 배치 381 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-297)

카드 = `yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell` (원문 = 출판본 PDF 10 쪽 + SI 12 쪽 · Fig. 1–6 · S1–S9 · Table 1–2 · S1–S2 · 번호 붙은 식 없음 · 크롭 35 = 그림 · 표 19 + 그래픽 초록 1 + 부분 확대 2 + 근거 문단 13 · 판독 원자료 291 행).
서지 = Yamamoto M., Terauchi Y., Sakuda A., Kato A., Takahashi M., *Effects of volume variations under different compressive pressures on the performance and microstructure of all-solid-state batteries*, J. Power Sources 473 (2020) 228595, DOI 10.1016/j.jpowsour.2020.228595.
⚠ 재료 = 75Li₂S·25P₂S₅ 유리 · NMC111 · Si · 흑연 (LPSCl 아님).  75 · 50 MPa 는 만든 압력이 아니라 나사 틀로 옮겨 다시 조인 압력이다 (사이에 풀린 것으로 읽음 · 원문 말 없음).  쪽 = 본문 p.1–10 · SI p.S1–S12.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (만든 압력 하나 · 밀도 보고 없음).  겉보기 1.82 g/cm³ 는 80 mg · 560 µm 로 셈한 값이고 두께를 누른 채 쟀는지 모른다 (카드 §4-A · [카드 산술]).

## b — 탈압 되돌아옴
- [b] yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell | 두께 · 부피 되돌아옴 없음.  330 MPa 뒤 나사 틀로 옮겨 다시 조인 (사이에 풀린 것으로 읽음) SE 펠릿의 저항만: 330 MPa 건 채의 2.31 (25 MPa) · 1.26 (51) · 0.98–1.00 배 (70–80) | Fig. S4 · 카드 §4-A | [판독 + 카드 산술] | LPS 유리 · 펠릿 하나 · 50 MPa 의 손실은 저자의 읽기 (SE 입자 접촉 · 얇은 전지 SE 층과의 견줌 p.6) 가 대체로 서고 (두 셀의 전극 접촉이 같다고 놓음), 25–42 MPa 는 전극 접촉이 섞였는지 열려 있음 (카드 §4-B)

## c — 항복 · 경도 · 크리프
이 배치에 없음 (인용: SE E ≈24 GPa · Si 90 → 40 GPa 아래 · p.2 · p.7–8 · [본문]).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (NMC 58 vol% 는 빈틈을 뺀 고체 비 · Table S1).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell | 충방전 중 압력은 *"slightly increased and decreased"* 뿐이고 값이 없다 | p.3 · 카드 §7-1 | [본문] | 틀의 강성도 없음
- [j] yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell | 단면은 압력을 푼 뒤의 것이라 틈이 풀릴 때 벌어졌을 수 있다 | 카드 §15 | [카드 해석] | 사진 한 장씩

## k — DEM 의 한계
- [k] yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell (Yamamoto 2020, J. Power Sources 473, 228595) | 말 없음 (실험 논문)

## l — 소성변형이 왜 어려운가
- [l] yamamoto2020_operating_pressure_volume_variation_si_graphite_nmc_full_cell (Yamamoto 2020, J. Power Sources 473, 228595) | 어려운 까닭은 말 없음.  관찰로만: *"Repeated expansions and contractions induce plastic deformation of the LixSi and SE, especially under high external pressures"* | p.8 · Fig. 6 | [본문] | Si 음극층 · 정성

## m — 받아들일 통찰
- [m] 탈압 계산을 0 MPa 에서 끝내지 않고 운전 압력을 다시 거는 단계까지 낸다 · 단계 6 · 7 · 근거 = 실제 셀은 풀린 뒤 다시 조여 쓰고, 저항이 다시 건 압력에 따라 2.3 → 1.0 배로 변한다 (Fig. S4 · 카드 §10-3)
- [m] 압력 ↔ 저항 자료를 견줄 때 전극 (맨 금속인가 탄소층인가) 을 먼저 적는다 · 단계 7 · 후보 A′-0 · 근거 = 25 MPa 에서 남는 몫이 이 논문 0.43 · 맨 Ti 0.56 · 탄소층 0.80 (카드 §4-B · [카드 산술] · 분모 330 ↔ 70 MPa 로 다름)
- [m] 처음 값이 다른 두 조건은 배수보다 늘어난 양으로 견준다 · 흐름 밖: 열화 원장 · 근거 = R_NMC/SE 배수는 75 MPa 가 크고 늘어난 양은 75 MPa 가 작다 (카드 §4-D · [판독 + 카드 산술])

## n — 논문 에이전트 후보
- [n] M. Yamamoto, Y. Terauchi, A. Sakuda, M. Takahashi, Slurry mixing for fabricating silicon-composite electrodes in all-solid-state batteries with high areal capacity and cycling stability, J. Power Sources 402 (2018) 506–512 (원문 ref 20) | j · m — 수직 균열이 같은 자리에서 열리고 닫힌다는 말의 원전 | 카드 없음 확인
- [n] D.M. Piper, T.A. Yersak, S.-H. Lee, Effect of compressive stress on electrochemical performance of silicon anodes, J. Electrochem. Soc. 160 (2013) A77–A81 (원문 ref 21) | 흐름 밖: 운전 압력 150 · 230 MPa | 카드 없음 확인
- [n] M. Yamamoto, Y. Terauchi, A. Sakuda, M. Takahashi, Binder-free sheet-type all-solid-state batteries with enhanced rate capabilities and high energy densities, Sci. Rep. 8 (2018) Art. No. 1212 (원문 ref 27) | i — 바인더를 날린 시트의 압밀 공정 | 카드 없음 확인

## 카드 문제
- `kalnaus2023_ssb_critical_role_of_mechanics_stress_relief_review` §3-8 · 인사이트 6 · 인용 문장: 총설은 외부 압력이 양극 안에 국소 고전단을 만들어 균열을 낸다는 말의 근거로 이 논문을 든다.  카드는 총설의 문장을 바르게 옮겼다.  다만 이 논문에는 *shear* 라는 낱말도 응력 값도 없고, 압력에 따라 균열이 달라진 관찰은 Si 음극층의 것이다.
- `kalnaus2023_…` (68 · 379 행) · `benhadjali2026_oneway_…` (179 행) 의 "카드 없음" 과 407 행의 "Yamamoto 없음 (wishlist 에 있음)" 은 이제 이 카드가 있다.
