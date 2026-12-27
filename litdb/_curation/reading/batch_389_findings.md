# 배치 389 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-305)

카드 = `so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation` (원문 = 본문 14 쪽 + SI 4 쪽 + 영상 1 · Fig. 1–7 · S1–S3 · Table 1 · 2 · S1 · 식 1–23 · 크롭 50 = 그림 10 + 패널 확대 3 + 표 3 + 식 13 + 근거 문단 20 + 영상 정지 화면 1 · 판독 원자료 `digitized.csv` 607 행).
서지 (k · l 인용용) = So M., Yano T., Permatasari A., Nguyen V. L., Inoue G., *Role of Pressure and Expansion on the Degradation in Solid-State Silicon Batteries: Implementing Electrochemistry in Particle Dynamics*, Adv. Funct. Mater. 35 (2025) 2423877, DOI 10.1002/adfm.202423877.
⚠ 재료 = **Si 음극 + LPS 유리** · LPSCl 도 NCM 도 아니다.  접촉 넓이 · 용량 · 손상의 수는 본문에 없어 모두 그림 판독이다.  "가둠" = 처음 적층압을 건 뒤 부피를 고정함 (압력은 저절로 변함).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (상대밀도 · 기공의 수가 없다 · *relative density* 는 p.9 의 낱말 둘뿐).

## b — 탈압 되돌아옴
- [b] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation | 330 MPa 로 만든 뒤 적층압 150 · 50 · 15 MPa 에서 시작한 접촉 넓이 1 : 0.74 : 0.52 | Fig. 3a (카드 §3-1 · §4-B) | [판독 ±3–4 %] · [카드 산술] | 압력을 내린 길 (다 뺐다가 다시 걸었는지) 이 적혀 있지 않음 · Si + LPS
- [b] 같은 카드 | 방전으로 줄 때 압력은 처음 값보다 낮아진다: 15 → 8 · 50 → 21 · 150 → 37 MPa (부피 고정) | Fig. 2a (카드 §4-A) | [판독 ±3 MPa] | Si 가 줄어든 결과이지 벽을 뗀 것이 아님
- [b] 같은 카드 | 이 접촉식에서 접촉 하나를 정상 상태까지 눌렀다 다 풀 때 되돌아오는 겹침 50–66 % (겹침이 지름의 30–8 %) | 식 14–20 (카드 §5-4) | [카드 산술 · 같은 크기 LPS 구 둘 · E 23 · ν 0.19 · H 1.9 GPa] | 원문은 이 몫을 적지 않음 · 압분체 두께의 되돌아옴이 아님 · 앞 식 (ref 29 · ⅔·H·πRh_ov · E 24 · ν 0.3 · 압밀 곡선과 견줌) 으로는 21–40 %

## c — 항복 · 경도 · 크리프
- [c] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation | 입력: LPS E 23 · H 1.9 GPa · ν 0.19 / 아세틸렌 블랙 E 15 · H 0.30 · ν 0.20 / Si E 92 → Li 쪽 5, H 5 → 0.8 GPa · ν 0.32 | Table 1 (카드 §3-1) | [본문] | 잰 값이 아님 · Li 쪽 H 0.8 은 경도 자료에 맞춘 값 · LPS 의 H 와 ν 는 표가 가리킨 ref 38 에서 확인되지 않음 (우리 카드 기준 · 카드 §14-6)
- [c] 같은 카드 | 경도 → 항복 σ_y = H/3 는 떨어질 때의 문턱에만 쓰고, 누를 때의 문턱은 H 그대로다 | 식 19 · p.13 (카드 §3-1 · §5-3) | [본문] | 크리프 없음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (하중 몫 · 입자 응력의 수가 없다).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation | 대안 = 평형 겹침 h_eq 접촉식: F = k_n(h_ov − h_eq) · 누를 때 문턱 min(H)·A · 떨어질 때 min(H/3)·A (융착된 짝만) · A = max(πRh_ov, 2π·1.45·R·h_eq) | 식 14–20 · p.13 (카드 §5-3 · §5-4) | [본문] | 전극 수준에서 맞춘 인자는 없으나 압밀 곡선과 견준 자료도 이 논문에 없음 (앞 식은 ref 27–29 에서 견줌) · 겹친 부피를 지키는 항은 적혀 있지 않음
- [e] 같은 카드 | 1.45 는 닮음 풀이의 c² 자리에 들어 있다 (a² = 2c²R₀h) | 식 20 ↔ Storåkers 1997 카드 (카드 §5-4) | [카드 해석] | 닮음 풀이는 전체 겹침에, 식 20 은 소성 몫 h_eq 에 곱함 · 코드는 확인 못 함
- [e] 같은 카드 | 충전 끝 단면에서 Si 부피의 일부 (3–15 % · 산포가 커 크기는 쓰지 않음) 가 겹침 속에 들어간 것으로 보인다 | Fig. 1 단면 (카드 §4-G) | [판독 · 단면 하나] · [카드 산술] | 단면의 넓이를 부피로 읽은 어림

## f — MPM 접촉 · 해상도
이 배치에 없음 (MPM 아님).

## g — 2D → 3D
이 배치에 없음 (3D 계산 · 2D 에 대한 말 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음 (음극 · 기공의 수 없음).

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation | *"The pressure in a real battery is likely to fall somewhere between these two boundary conditions"* (가둠과 일정 압력) | p.5 (카드 §13) | [본문] | 어디쯤인지는 말 없음
- [j] 같은 카드 | Li–In 박과 셀 틀의 변형 · 떨어짐을 넣지 않았다 | p.10 (카드 §4-C · §14-1) | [본문] | 견준 실험에서 대극이 줄어 팽창을 상쇄한다는 것 (Yamamoto p.3 · 셀 부피 비 0.999 는 용량에서 셈한 값) 은 이 논문이 말하지 않음
- [j] 같은 카드 | 연성 파괴만 있고 취성 파괴는 없다: *"does not account for brittle fracture mechanics"* | p.10 (카드 §12) | [본문] | 저자는 Li 이 적은 Si 에서 중요하다고 적음

## k — DEM 의 한계 (서지: So 등, Adv. Funct. Mater. 35 (2025) 2423877)
- [k] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation (So 등 2025, Adv. Funct. Mater. 35, 2423877) | 비용: *"the model's inherent complexity and substantial computational demands render it unsuitable for such extensive simulations, which would require several months to complete"* (100–1000 회 사이클을 두고 한 말) | p.10 (카드 §12) | [본문] | 실제로 돌린 5 회의 시간 · 입자 수는 없음
- [k] 같은 카드 | 구 · 점접촉 · 조밀한 영역의 한계는 말 없음.  DEM 의 장점 (미끄러짐 · 덩이의 깨짐) 은 적는다 | p.2 · p.3 (카드 §12) | [본문] | —

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation (So 등 2025) | 어려운 까닭은 말 없음.  우회 = *"introducing an equilibrium particle overlap distance, which increased with the previous history of applied stress"* | p.2 (카드 §12) | [본문] | 전극 수준의 검증은 전압 곡선과 용량 하나

## m — 받아들일 통찰
- [m] so2025_si_anode_assb_electrochemical_dem_fabrication_stack_pressure_degradation | **적층압은 "처음 값" 과 "그 뒤 값" 을 나눠 적는다.**  부피를 고정한 계산에서 처음 50 MPa 가 880 까지 올랐다가 21 MPa 로 내려간다.  우리 쪽 = 단계 0 · 단계 6 | Fig. 2a (카드 §4-A · §13) | [판독] · [카드 해석] | 벽이 꼼짝 않는 상자의 값 · 압력을 잰 실험과 견주지 않음
- [m] 같은 카드 | **되돌아옴은 접촉식 입력의 출력이다.**  접촉 하나에서 이 식은 겹침의 50–66 %, 같은 그룹의 앞 식 (ref 29) 은 21–40 %, 우리 이력 비 5 는 20 % 를 돌려준다.  우리 쪽 = 단계 6 · 후보 C′ · 후보 D0 | 식 14–20 (카드 §5-4 · §10) | [카드 산술] | 어느 쪽이 LPSCl 에 맞는지는 이 자료로 못 정함
- [m] 같은 카드 | **접촉 넓이의 차를 성능의 차로 바로 옮기지 않는다.**  성형 330 → 1000 MPa 에서 넓이 +35–53 % 인데 용량은 +2–3 % 다.  우리 쪽 = 단계 7 | Fig. 3b · 4e (카드 §4-C) | [판독] · [카드 산술] | 응력 과전압이 이득을 지운다는 것은 저자의 풀이 · 조건마다 계산 하나
- [m] 같은 카드 | **손상은 "제조가 만든 몫 + 사이클이 더한 몫" 으로 나눈다.**  5 회 뒤 성형 100 ↔ 1000 MPa 의 차 0.118 가운데 0.098 이 사이클 앞에 있다.  우리 쪽 = 조건 R7 | Fig. 5b (카드 §4-D · §14-2) | [판독 ±0.003] · [카드 산술] | 손상 = Si 덩이의 융착 결합이 끊긴 개수 몫

## n — 논문 에이전트 후보
- [n] M. So, S. Yano, A. Permatasari, T. D. Pham, K. Park, G. Inoue, J. Power Sources 2022, 546, 231956. (원문 목록 그대로 · 제목 없음) | e · 후보 C′ — 일정 압력에서 Si 팽창을 넣은 바로 앞 논문 (원문 ref 31) | papers/ 파일 없음 · wishlist "231956" 0 건 → 카드 없음
- [n] G. Bucci, T. Swamy, S. Bishop, B. W. Sheldon, Y.-M. Chiang, W. C. Carter, J. Electrochem. Soc. 2017, 164, A645. (원문 목록 그대로 · 제목 없음) | 응력 과전압이 충전 용량을 묶는다는 앞선 결과 (원문 ref 35) | papers/ 의 bucci 두 편은 다른 논문 · wishlist 에 이 서지 0 건 → 카드 없음
- [n] (낮음) B. Hertzberg, J. Benson, G. Yushin, Electrochem. Commun. 2011, 13, 818. (원문 목록 그대로 · 제목 없음) | c — Li 양에 따른 Si 의 E · H 실측 (원문 ref 18 · Fig. 7b · c 의 점) | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- (이미 목록에 있음) Piper · Yersak · Lee (원문 ref 34) = wishlist.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 10 항목 + 오타 · 낱말 넷: 결론의 범위가 바뀜 2 (가둠의 압력은 압력을 잰 실험과 견주지 않았고 견준 셀은 모델과 조건이 다름 · 성형압 사이의 손상 차는 대부분 사이클 앞에 있음) · 값을 옮길 때 조심 8.
- `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` 참고문헌 표 [38] 의 "카드 없음" 은 이 카드가 올라가면 옛말이 된다.
