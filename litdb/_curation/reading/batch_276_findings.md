# batch 276 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-22 · 후보 표 N-212)

대상: `hua2027_vibration_jet_fluidized_bed_high_intensity_dry_mixing_lfp_li3incl6_cathode` · N-212 (1저자 12-22 업로드 · 읽기 노트 1 절 · 고강도 믹서 ↔ 진동 제트 유동층) · 본문 12 쪽 + SI 4 쪽
서지: Zhi Cheng Hua, Finn Frankenberg, Maximilian Kissel, Jürgen Janek, Stefan Heinrich, Arno Kwade, *Scalable dry processing of solid-state battery cathode composites via high-intensity mixing and assisted fluidized beds*, Powder Technology 485 (2027) 123155 · DOI 10.1016/j.powtec.2026.123155

실험만의 논문이다 — DFT · DEM · MPM · FEM 계산 0.  SE = 할라이드 (Li3InCl6) · AM = LFP.  쪽 = PDF 쪽 = 인쇄 쪽 · SI 쪽 = SI PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (말만: 할라이드 SE 영률은 이론 연구 한 편 [45] 뿐이라 *"therefore not known"* · p.2)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

- [g] hua2027_vibration_jet_fluidized_bed_high_intensity_dry_mixing_lfp_li3incl6_cathode (Hua · Frankenberg · Kissel · Janek · Heinrich · Kwade 2027 Powder Technol. 485, 123155) | 후방산란 SEM 2D 화상에서 LIC 영역 넓이 등가 지름 (식 2) → 부피 가중 (식 3) · 2D 자른 면 → 3D 지름 보정 없음 · 저자는 해상도로 가는 LIC 를 놓친다고만 적음 · 예시 이진 화상의 LIC 넓이 몫 ≈14 % ↔ 조성으로 셈한 고체 부피 몫 ≈45 % | 카드 §3-2 · §10-3 · p.4–6 · 그림 5a | [인쇄] · [판독] · [카드 산술 · 밀도는 다른 카드] | 할라이드 · 그 화상의 시료 미기재

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (380 MPa 펠릿의 기공률 · 두께 없음 · 3.45 MPa 가루 겉보기 밀도 1.36–1.67 g/cm³ 만 [판독 그림 6c · d])

## j — 카드가 스스로 적은 한계 (가압 · 탈압과 닿는 것)

- [j] 같은 카드 | 원문: 가루 전도도는 *"an indirect measurement performed on compacted pellets"* · 3D FIB-SEM 이 필요하다 · 다른 재료계는 응력 세기를 다시 보정해야 한다 (p.11) | 카드 §0 · §10-1 | [인쇄] | 가압 · 탈압 자체는 다루지 않음

## k — DEM 의 한계

말 없음 — Hua · Frankenberg · Kissel · Janek · Heinrich · Kwade 2027 Powder Technol. 485, 123155 는 DEM 을 쓰지 않았고 DEM 한계를 말하지 않는다.  앞 논문 DEM 의 결론만 옮긴다: 응력 세기는 날개 충돌에서 가장 크고 틈 밖에서 가장 작다 (p.4 [26]).

## l — 소성 변형이 왜 어려운가

말 없음 (재료 말만: 황화물은 *"high ductility and lower Young's moduli"* · 산화물은 *"significantly harder and more brittle"* → 필요한 응력 세기가 재료마다 다르다 · p.2).

## m — 받아들일 통찰

- [m] 같은 카드 | **비에너지의 경계를 적는다** — 믹서 = ∫(P − P0)dt/m (빈 장치 동력 뺌) · 유동층 = 제트 등엔트로피 일 (압축기 뺌) · DEM 이 내는 충돌 소산은 또 다른 양 → 경계가 다르면 '몇 배' 를 말하지 않는다 | 자리: 흐름 밖: 믹싱 (믹서 DEM 의 에너지 보고 꼴) | 근거 p.10 식 4 · 5 · 카드 §3-6 (식 5 로 그림 9 를 0.7 % 안에서 재현)
- [m] 같은 카드 | **혼합 시간 ≠ 응력 수** — 40 m/s 에서 60 min 에너지의 ≈66 % 가 첫 5 min (≈209 W) 에 들어가고 5–30 min 은 ≈16–27 W · 30–60 min 은 거의 0 (≈1.7 W · 벽 부착과 방향이 맞음 [카드 해석]) → 시간 축 대신 순 동력 적분으로 견준다 | 자리: 흐름 밖: 믹싱 | 근거 그림 9 [판독] · p.10 · 카드 §3-6 [카드 산술]
- [m] 같은 카드 | **끝 성능이 같아도 상태는 다를 수 있다** — 용량 ≈110 인 두 시료의 전자 전도도가 ≈5 배 다르고, LIC x50 가 비슷한 두 시료의 용량이 2 배 다르다 → 혼합 상태는 두 양 이상으로 판정 | 자리: 단계 0 (판정 기준) · 흐름 밖: 실험과의 대조 | 근거 그림 7 · 8 [판독] · 카드 §3-5
- [m] 같은 카드 | **SE 출발 입도 = 혼합 뒤 입도** — 원료의 수십 µm 덩어리가 혼합으로 2–3 µm 대로 준다 (할라이드 · 방향만) | 자리: 단계 5 | 근거 p.5 · 그림 5

## n — 논문 에이전트 후보

(원문 참고문헌 목록에는 제목이 없다 — 서지 일부만)

- [n] Z.C. Hua, F. Frankenberg, M. Kissel, J. Janek, A. Kwade, S. Heinrich, Powder Technol. 458 (2025) 120906 · 10.1016/j.powtec.2025.120906 | 같은 유동층의 5 cm 판 · 제트 320 m/s 의 출처 (이 논문 ref 25) | papers/ 에 '120906' 없음 (2026-12-22)
- [n] A. Kwade, Chem. Eng. Technol. 26 (2) (2003) 199–205 · 10.1002/ceat.200390029 | 응력 세기 · 응력 수 · 에너지 전달 계수 ν 의 원전 (ref 38 · 식 4) — 믹서 DEM 의 에너지 정의 | papers/ 에 'ceat.200390029' 없음
- [n] A. Kwade, Powder Technol. 105 (1–3) (1999) 382–388 · 10.1016/S0032-5910(99)00162-X | '응력 세기가 문턱보다 낮으면 시간을 늘려도 부서지지 않는다' 의 근거 (ref 40 · p.9) | papers/ 에 '00162' 없음
- [n] H. Bockholt, W. Haselrieder, A. Kwade, Powder Technol. 297 (2016) 266–274 · 10.1016/j.powtec.2016.04.011 | 고강도 건식 혼합의 CB 해응집 ↔ 겉보기 밀도 (ref 37) | papers/ 에 카드 없음 (tao2023 카드가 언급만)
- [n] N. Kühn, F. Frankenberg, A. Kwade, C. Schilde, J. Colloid Interface Sci. 680 (Pt A) (2025) 696–713 · 10.1016/j.jcis.2024.10.187 | 가는 입자의 점착 힘 (ref 11) — 점착 입력 후보 | papers/ 에 'jcis.2024.10.187' 없음

## 카드 문제

- 원문 문제 (카드 §10): 이온 퍼콜레이션 향상은 용량에서 추론 (이온 전도도 없음) · 끝값 전도도 숫자가 빠진 채 인쇄 (p.6–7 두 곳) · 표 1 머리 단위 [cm] ↔ 값 mm · 그림 S3 캡션 = 그림 S2 의 복사 · 본문 'continuous increase' ↔ 20 m/s 용량 61 → 46 [판독] · '110 after 60 min' ↔ 그림 105 · 20 m/s 30 min 'roughly 1000' ↔ 그림 ≈1410 kJ/kg · x10 'about 2 µm' ↔ 그림 ≈1 · 비에너지 경계가 장치마다 다름 · 정전압 유지 단계가 방법 절에 없음 · 혼합 뒤 조성 미확인
- 다른 카드와의 어긋남: `frankenberg2024_dem_high_intensity_mixer_assb` 카드의 셀 스택 압력 ≈25 MPa ↔ 이 논문 ≈80 MPa (같은 믹서 용량 자료로 보이는데 압력이 다르다 — 앞 논문 원문 확인 필요 · 고치지 않음) · `kissel2026_…` 의 같은 믹서 60 min 비에너지 38.1 MJ/kg ↔ 이 논문 ≈6.3 MJ/kg (재료 · 배치 다름)
- 읽기 노트와의 어긋남: 노트는 SEM 을 '펠릿 단면' 이라 적었으나 원문에는 '펠릿' 뿐 (p.4)
