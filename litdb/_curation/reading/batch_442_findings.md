# 배치 442 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-358)

카드 = `schreiner2023_dem_roll_section_calendering_nmc622_roll_gap` (원문 = 출판사 PDF 14 쪽 + 보충 자료 2 쪽 · Fig. 1–13 · Table 1–11 · 식 (1) · Table A1–A6 · 크롭 52 = 그림 13 + 표 17 + 식 1 + 근거 문단 21 · 판독 886 행 · 원자료는 요청하면 준다고 적힘).
서지 = Schreiner D., Lindenblatt J., Daub R., Reinhart G., *Simulation of the Calendering Process of NMC-622 Cathodes for Lithium-Ion Batteries*, Energy Technology 11 (2023, 5호) 2200442, DOI 10.1002/ente.202200442.
⚠ 롤을 굴린 계산이지만 전단 응력 · 미끄럼 · 접촉 방향 · 롤의 압력과 선하중이 숫자로 없고, 같은 침대를 평판으로 같은 두께까지 누른 짝도 없다. 되돌아온 두께는 롤 양 끝 센서로 잰 간극에 기대며, 뒤 두께를 맞힌 계산은 소성비 λp 를 롤 단계에서 0.5 로 낮춘 뒤의 것이다 (무엇에 맞췄는지 없음 · p.12). 쪽 = 논문 쪽 (= PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (SE 없는 액체 LIB 양극).

## b — 탈압 되돌아옴
- [b] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 되돌아온 두께 (뒤 − 간극): 실험 2.2–30.3 · 계산 8.1–29.9 µm (전극 64–130 µm × 간극 둘 = 12 조건). ÷ 뒤 두께 4–30 / 13–32 % · ÷ 간극 4–43 / 16–47 % · ÷ 처음 코팅 두께 5–28 / 15–29 % | Table 2 p.7 · 카드 §3-2 | [본문] · [카드 산술] | 두께는 호일 15 µm 를 넣은 값 · 실험은 조건마다 시트 한 장으로 보임 [카드 해석] · 간극은 롤 양 끝 센서 값이라 기계의 몫이 섞였을 수 있음
- [b] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 눌린 양 (처음 − 간극) 가운데 되돌아온 몫: 계산은 86 µm 이상 열 조건에서 0.52–0.57 로 거의 일정 (64 µm 둘은 0.69 · 0.63), 실험은 0.44–0.60 (64 µm 둘은 0.24 · 0.31). 접촉 하나의 몫 1 − λp = 0.5 근처라, 되돌아옴의 크기는 롤 단계에서 고른 λp 에 크게 기대는 것으로 읽힌다 | 카드 §4-A | [카드 산술] · [카드 해석] | λp 를 흔든 계산은 원문에 없음 · 몫이 일정한 것 자체는 강한 증거가 아님: λp >0.9 인 평판 계산도 압력이 0.5 MPa 로 줄 때까지 놓으면 깊이에 거의 따르지 않고 45–53 % 되돌아옴 (봉우리의 10 % 까지면 8–16 % · Fig. 3 [판독]) · 재배열과 탄성 결합의 몫도 섞임
- [b] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 되돌아오는 구간의 침대 겉면이 반지름 200 mm 원호와 0.10 µm (제곱 평균 제곱근 · 24 점) 로 겹친다 → 이 조건의 되돌아옴은 롤에 붙어 따라 올라가고 시간이 걸리는 몫이 보이지 않는다 | Fig. 7 p.7 · 카드 §4-E | [판독 · 카드 산술] | 한 조건 (97 µm · 간극 63.19) 만 그려져 있음
- [b] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 같은 재료의 나노압입 (평펀치 지름 100 µm) 에서는 봉우리의 1 % 까지 뺐을 때 눌린 깊이의 9–14 % 만 되돌아오고, 캘린더 실험에서는 44–52 % 다 (둘 다 109 µm 전극) | Fig. 10 p.10 · Table 2 · 카드 §4-A | [판독] · [카드 산술] | 경계 · 속도 · 깊이가 다르고 간극의 뜻도 달라 까닭을 가르지 못함

## c — 항복 · 경도 · 크리프
이 배치에 없음 (넣은 영률만: NMC622 0.994 · CABM 2.84 · Al 70 · 강철 210 GPa · Table 5 p.10 [본문] · NMC 가 바인더보다 무른 까닭은 없음).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 하중 몫의 숫자는 없다. NMC 가 먼저 하중을 받아 그물처럼 넘기고 탄소 · 바인더 입자의 압축력은 더 작다는 서술만 있다 | p.6 · Fig. 4 | [본문] | 색 막대 0–0.082 N · 어느 전극과 간극인지 안 적힘

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | EEPA (n = 1) + 탄성 결합은 나노압입 곡선의 기울기 변화 (깊을수록 완만해짐) 를 못 따라간다: 130 µm 전극에서 봉우리 압력의 계산 ÷ 실험 = 0.83 · 1.0 · 1.16 · 1.29 (깊이 10 · 15 · 20 · 25 µm = 코팅의 9–22 %) | Fig. 3 p.3 · p.4 | [본문] · [판독] | 처음 매개변수의 결과 · 최적화하면 줄지만 값이 전극과 깊이마다 자릿수로 흩어짐 (Table A1–A6)
- [e] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 간극을 두께로 보면 기공률이 계산 −19 % (117 µm · 간극 63.81) · −4 % (130 µm · 78.18) 다. 구가 겹쳐 사라진 부피만큼 침대가 더 얇아질 수 있었다는 뜻이다 | 카드 §4-B | [카드 산술] | 호일 15 µm 불변 · 늘어남 0 을 둔 셈 · 겹침의 크기는 원문에 없음

## f — MPM 접촉 · 해상도
이 배치에 없음 (DEM).

## g — 2D → 3D
이 배치에 없음 (3D 만 · 2D 에 대한 말 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
- [i] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | NMC622 + CABM 4.5 wt% (SE 없음). 압력이 없어 압력별 표는 못 만든다. 간극별 놓은 뒤 기공률은 실험 23–33 · 계산 26–38 % 로 셈된다 (처음 42–44 %) | Table 2 · 카드 §3-2 | [카드 산술] | 원문에는 누르기 전 기공률만 인쇄 · 진밀도 4.44 g/cm³ · 호일 15 µm 불변 · 늘어남 0 (1–2 % 늘어나면 0.7–1.4 %p 올라감)

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 전단 효과의 근거로도 반례로도 쓰지 않는다. 롤이 미끄럼 없이 구르고 (150 rad/s × 0.2 m = 30 m/s) 겉면 한 점이 닙에서 가로로 가는 거리가 0.04–0.41 µm, 세로는 12–53 µm 다 | p.12 · 카드 §4-D | [카드 산술] | v 와 ω 가 인쇄된 값 그대로이고 겉면과 입자가 미끄러지지 않을 때의 값 (0.1 % 어긋나면 세로의 9–18 % 만큼 달라짐) · 벽의 접선 힘이 0 이라는 뜻은 아님 · 접선 힘과 층 안 전단의 값은 원문에 없음
- [j] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 실험의 117 µm · 간극 63.81 은 고체가 들어갈 두께가 6.5 ± 3.1 µm 모자란다 → 양 끝에서 잰 간극이 전극의 가장 얇은 두께가 아니었을 수 있다 (표준편차의 두 배쯤 · 이만큼 벗어나는 것은 이 조건 하나). 되돌아옴의 큰 쪽 값은 상한으로만 쓴다 | 카드 §4-B | [카드 산술] | 130 µm · 78.18 은 3.4 ± 2.8 µm 로 약함 · 원문은 롤 휨과 납작해짐을 말하지 않음
- [j] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap | 뒤 두께가 맞은 것 (제곱 평균 제곱근 2.88 µm · 64 µm 를 빼면 1.98) 이 시험하는 것은 되돌아오는 몫 하나이고, 입자끼리의 힘과 구조는 가르지 못한다. 뒤 = 간극 + 0.55 × 눌린 양 이라는 식도 2.32 (1.80) µm 로 맞는다 | 카드 §4-C | [카드 산술] | 0.55 는 같은 자료에서 고른 값이라 예측이 아님 (한 조건씩 빼고 다시 맞추면 2.39 · 2.00)

## k — DEM 의 한계
- [k] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap (Schreiner 외 2023, Energy Technol. 11, 2200442) | *"This change in the slope of the curve cannot be replicated with the used EEPA and bonding model"* | p.4 | [본문] | 접촉 법칙의 한계
- [k] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap (Schreiner 외 2023, Energy Technol. 11, 2200442) | *"Instead, elastic and plastic overlaps represent the deformation of the particles at the interface of the substrate foil and the surface of the roll"* · *"This is because plastic deformation is not taken into account when specifying the particle height"* | p.12 | [본문] | 모양 대신 겹침 · 믿을 수 있는 겹침이나 상대밀도의 한계, 접촉 독립 가정은 말 없음

## l — 소성변형이 왜 어려운가
- [l] schreiner2023_dem_roll_section_calendering_nmc622_roll_gap (Schreiner 외 2023, Energy Technol. 11, 2200442) | 직접 적은 까닭은 없다. 비용으로 닿는 말: *"An elastoplastic bonding model might result in decreased plasticity ratios and therefore higher Rayleigh time steps, leading to a shorter simulation time"* · 결합 모델이 순수 탄성이라 *"an increased plasticity ratio in the EEPA is necessary"* | p.8 | [본문] | 입자 파쇄는 할 일로만 · 공정 모델 한 번에 48–72 시간 (p.13)

## m — 받아들일 통찰
- [m] 전단을 보려면 실물 롤을 그대로 그리지 말고 전단량을 정해 준다: 미끄럼 비 s = (ωR − v)/v 를 주거나 (겉면의 가로 이동이 s × 들어가는 호만큼 더해짐 · 1 % 면 22–46 µm 로 세로 12–53 µm 와 같은 크기 · 정상 구간에서 겉면이 미끄러지지 않을 때 · 실제로 전달되는 몫은 겉면 마찰이 자름) 주기 상자의 위 벽을 옆으로 민다 · 단계 5 · R2 · 근거 = 실물 크기 롤을 미끄럼 없이 굴리면 겉면의 가로 변위가 세로의 1 % 아래 (카드 §4-D · §12-2 [카드 산술])
- [m] 되돌아온 몫을 보고할 때 제하 강성비 (λp 또는 k₁/k₂) 를 두세 값으로 흔든 결과를 같이 낸다 · 단계 6 · R4 · 근거 = 이 계산은 λp 를 0.5 로 낮추고도 흔든 결과를 보이지 않았고, 되돌아온 몫이 1 − λp 근처지만 λp >0.9 인 평판 계산도 압력이 0.5 MPa 로 줄 때까지 놓으면 비슷한 몫을 냄 (카드 §4-A [카드 산술 · 판독])
- [m] 뒤 두께로 검증하기 전에 한 매개변수 식 (뒤 = 간극 + a × 눌린 양) 을 귀무 모형으로 먼저 댄다 · 단계 0 · R5 · 근거 = 카드 §4-C [카드 산술]
- [m] 간극과 (1 − ε₀)(h₀ − 호일) 을 견줘 고체가 들어갈 자리가 있는지부터 본다 · 단계 0 · 근거 = 이 논문과 `diener2022_…` 가 모두 가장 깊은 조건에서 음수가 됨 (카드 §4-B [카드 산술])
- [m] 침대 길이 ≈ 버리는 첫 구간 + 재는 구간 + 나가는 호. 반지름 200 mm · 눌린 양 12–53 µm 면 들어가고 나가는 두 호의 합만 4–8 mm 라, 깊게 누를 때는 9 mm 보다 길게 잡는다 · 단계 5 · 근거 = 다른 조건도 Fig. 7 과 같은 자리에서 쟀다면 가장 깊은 셋은 재는 구간 (1–6 mm) 이 닙과 겹침 (카드 §4-E [카드 산술])
- [m] 롤 계산은 롤 반력의 법선 · 접선 성분, 폭, 닿은 길이를 함께 남긴다 · 단계 5 · 근거 = 이 논문에는 하나도 없어 압력으로 견줄 수 없음

## n — 논문 에이전트 후보
- [n] D. Schreiner, M. Oguntke, T. Günther, G. Reinhart, Energy Technol. 2019, 7, 1900840 (원문 ref 16) | b · j — 선하중에 따른 롤의 움직임 · 간극에 기계의 몫이 섞였는지 | 카드 없음 확인
- [n] J. H. Tundermann, A. R. E. Singer, Powder Metall. 1969, 12, 219 (원문 ref 30) | b — 가루를 롤로 누를 때의 되돌아옴 (저자가 갇힌 공기의 근거로 듦) | 카드 없음 확인
- 받을 목록에 이미 있는 것: 원문 ref 27 (Schreiner 외 2021 · 처음 매개변수의 출처) · 22 (Sangrós Giménez 외 2018) · 13 (Günther 외).

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론의 세기가 바뀜 5 (롤 단계에서 고친 λp 의 근거 없음 · 초록의 나노압입 검증 · ±2.88 의 뜻과 허용치 · 간극에서 고체 부피 모자람 · 접선 힘에 숫자 없음) · 값을 옮길 때 조심 10 · 오타 수준 3 묶음.
- 다른 카드에서 본 틀린 곳: `schreiner2020_dem_calendering_lib` 이 CABM 을 "결합만 있고 입자상이 없다" 고 적는데, 이 논문은 앞 논문과 같은 방식으로 침대를 만들며 바인더를 3.4 µm 구로 둔다 (p.10–11). 같은 카드의 접촉 매개변수 줄에도 PVDF–PVDF · PVDF–NMC 짝의 λp 가 있어 서로 맞지 않는다. 앞 논문의 원문을 열어야 정해진다. `du2025_dem_fem_force_chain_collector_damage_calendering` 의 "카드 없음" (이 논문) 은 이제 낡았다.
