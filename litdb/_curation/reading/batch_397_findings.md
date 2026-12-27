# 배치 397 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-313)

카드 = `roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping` (원문 = 본문 10 쪽 + SI 6 쪽 · 크롭 35 = 그림 12 + 표 1 + 식 5 + 근거 문단 17).
서지 (k · l 인용용) = Roach A.M., Zhu W., Vema S., McMeeking R.M., Grey C.P., Deshpande V.S., Fleck N.A., *Void growth in the lithium anode of a solid state battery*, Eur. J. Mech. A Solids 2025, 113, 105710, DOI 10.1016/j.euromechsol.2025.105710.
재료 = Li 금속 | Ta-LLZO · 실험 + 3D 유한요소.  쪽 = 인쇄 쪽 (= PDF 쪽).  "벗기기" = Li 를 전류로 빼냄 (stripping).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (모두 누른 채 잰 값).

## c — 항복 · 경도 · 크리프
- [c] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | Li 지수 크리프 n 5 · σ₀ 1.0 MPa · ε̇₀ 10⁻³ s⁻¹.  붙은 원판 (H 358–700 µm · R/H 2–5) 을 고정 하중과 고정 속도로 눌러 마찰 언덕 식 (2) 로 풀음 | p.4 · Fig. 2 (카드 §3-1) | [본문] | 28–29 °C · 되풀이 없음 · 점마다 σ₀ 로 바꾸면 0.80–1.46 MPa [판독 + 카드 산술] · LPSCl 의 값이 아니다
- [c] 같은 카드 | `masias2019_…` 의 인장 크리프와 견주면 10⁻⁵ s⁻¹ 에서 0.40 ↔ 0.36 MPa, 10⁻³ s⁻¹ 에서 1.0 ↔ 0.73 MPa | 카드 §3-1 | [카드 산술] | 뒤의 점은 masias 자료의 범위 밖
- [c] 같은 카드 | Li 의 흐름 응력은 200 µm 아래에서 크기를 탄다 | p.3 (Stallard 2023 인용) | [본문] | 얼마나 커지는지는 이 논문에 없음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음.

## f — MPM 접촉 · 해상도
이 배치에 없음 (유한요소 · 두께로 2차 요소 20 개 · 공극 둘레 10 배 촘촘 · 메시 시험은 적지 않음 p.6 · SI p.4).

## g — 2D → 3D
- [g] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | 시험과 계산이 모두 3D 다.  가운데 단면이 가장 빨리 닫히고 끝은 거의 그대로다 | Fig. 3c (카드 §3-2) | [판독] | 가운데 단면의 넓이비는 공극 부피의 감소가 아니다

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | 유한 변형 계산은 붙은 면의 움직이는 경계 조건 때문에 어려워 작은 변형으로 처음 빠르기만 맞췄다 | p.7 (카드 §4-4) | [본문] | 큰 닫힘은 10 초의 변위를 직선으로 이은 값 (SI p.4)
- [j] 같은 카드 | 모양비 50 (전지) 은 시험하지 못했다.  식 (2) × 유한요소 배율로 셈하면 같은 압력에서 모양비 2 → 5 에 닫히는 시간이 43–75 배 길어진다 | p.3 · Fig. 5b (카드 §3-3) | [본문] · [카드 산술] | 직접 잰 짝은 모양비 2.1 ↔ 3.2 의 고정 속도 두 시험 (90 s ↔ 700 s) 뿐 · n 5 · σ₀ 1.0 · 처음 빠르기 · 크기 효과 없음 · 50 으로는 잇지 않음

## k — DEM 의 한계 (서지: Roach et al., Eur. J. Mech. A Solids 2025, 113, 105710)
- [k] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | **말 없음** | — | — | —

## l — 소성변형이 왜 어려운가
- [l] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | 입자 이야기는 없다.  연속체의 큰 변형에 대해 *"A finite strain formulation proved too challenging; in particular, it was difficult to invoke the correct moving boundary conditions along the sticking interface between the Li layer and the substrate."*  우회 = 작은 변형 + 직선 이음 | p.7 · SI p.4 (카드 §4-4) | [본문] | 맞춘 값 = 크리프의 n · σ₀ 둘 (압축 시험에) · 공극 닫힘은 따로 맞추지 않고 견줌 · 계산 시간은 적지 않음

## m — 받아들일 통찰
- [m] roach2025_void_collapse_li_llzo_creep_stack_pressure_stripping | **지켜본 빈틈이 줄어도 접촉이 살아 있다는 뜻은 아니다**: 벗기기 두 셀에서 심은 공극은 10–12 % 줄었는데 전압이 7 V 로 치솟았다.  우리 쪽 = 단계 0 · 7 (빈틈과 전류를 따로 판정) | Fig. 6 ↔ Fig. S3 (카드 §3-5) | [판독 · 카드 해석] | 전압이 오른 까닭은 원문에 없음
- [m] 같은 카드 | **압력 · 모양비 · 시간을 셋으로 적는다**: 두께 변형률로 나눈 닫힘 빠르기와 시간으로 잰 빠르기는 모양비에 대해 반대로 움직인다.  우리 쪽 = 흐름 밖: Li 음극 적층압의 서술 | 식 (2) · Fig. 5b (카드 §3-3) | [카드 산술] | 모양비 5 까지
- [m] 같은 카드 | **붙은 판 사이 원판 압축의 검산 (기울기만)**: 속도 무관 극한에서 평균 압력의 모양비 기울기 = 0.385 σ_y.  모양비가 몇이면 모양비에 매이지 않는 몫이 빠져 절대값은 낮게 나온다.  우리 쪽 = 단계 2 (판 마찰을 넣은 MPM 단위 시험) | 식 (2) 의 n → ∞ (카드 §9-4) | [카드 산술] | 얇은 원판 · 완전히 붙음 · 옆은 자유

## n — 논문 에이전트 후보
- [n] Stallard, J.C., Vema, S., Grey, C.P., Deshpande, V.S., Fleck, N.A., 2023. The strength of a constrained lithium layer. Acta Mater. 260, 119313. (원문 목록 그대로) | c — 200 µm 아래 Li 의 크기 효과 · 카드 §13 | papers/ 파일 없음
- [n] Leronni, A., Deshpande, V.S., Fleck, N.A., 2024. Size effects in a power law creeping layer under compression or shear, and implications for deformation mechanisms of lithium films. J. Mech. Phys. Solid. 183, 105505. | c — 식 (2) 의 유한요소 검증 · 카드 §13 | papers/ 파일 없음
- [n] Shishvan, S.S., Fleck, N.A., McMeeking, R.M., Deshpande, V.S., 2023b. Void growth in metal anodes in solid-state batteries: recent progress and gaps in understanding. Eur. J. Mech. Solid. 100, 104998. | 흐름 밖 — 전류 집중이 뜻을 갖는 a₀/l > 10 의 출처 · 카드 §13 | papers/ 파일 없음
- [n] Zhang, X., Wang, Q.J., Harrison, K.L., Roberts, S.A., Harris, S.J., 2020. Pressure-driven interface evolution in solid-state lithium metal batteries. Cell Rep. Phys. Sci. 1 (2), 100012. | 흐름 밖 — 10 MPa 급이 필요하다는 말의 후보 출처 · 카드 §13 | papers/ 파일 없음
- (이미 받을 목록에 있음) LePage 2019 · Fincher 2020 · Shishvan 2021 · Roy 2021.

## 카드 문제
- 이 카드 안에서 찾은 문제 없음.
- 이웃 카드: 없음 (고치지 않았다).
