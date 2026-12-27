# 배치 384 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-300)

카드 = `storakers1999_viscoplastic_compaction_composite_powders_constraint_factor` (원문 = 출판본 PDF 31 쪽 · Fig. 1–13 · 표 없음 · 식 1–88 · 보충 자료 · 부록을 부르지 않음 · 크롭 68 = 그림 13 + 식 37 + 근거 문단 18 · 판독 원자료 314 행).
서지 (k · l 인용용) = Storåkers B., Fleck N. A., McMeeking R. M., *The viscoplastic compaction of composite powders*, Journal of the Mechanics and Physics of Solids 47, 785–815 (1999), DOI 10.1016/S0022-5096(98)00076-3.
⚠ 재료 = **이름 없는 강체–점소성 구** · 황화물 · 활물질 없음 · 3D 이론. 응력은 재료 세기 σ1 로 나눈 값이다. 쪽 = 인쇄 쪽 (785 = PDF 1 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 아니다). 완전 소성 구의 압력 ↔ 상대밀도 (0.64–0.80) 는 카드 §4-A · 4-B 와 csv 에 있다.

## b — 탈압 되돌아옴
이 배치에 없음. *"…is sensitive to the details of the elastic response, and is beyond the scope of the present study"* (p.813 · [본문]).

## c — 항복 · 경도 · 크리프
- [c] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 굳음도 속도도 없으면 접촉 압력 = 3σ0 · 넓이 πa² = 2πc²R0h (c² 1.43) | 식 8 · 9 · 14 (카드 §3-1) | [카드 산술] | 작은 눌림의 닮음식 · 이웃 카드의 기준은 a/R0 ≈0.16 까지
- [c] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 두 재료 접촉의 세기 σ0^(−q) = σ1^(−q) + σ2^(−q), q = 1/(M + N) → 굳음이 없으면 무른 쪽의 세기 | 식 11 (카드 §5-1) | [본문] · 극한은 [카드 산술] | 두 재료의 M · N 이 같아야 함
- 크리프: 지수 N 0.1 · 0.3 의 곡선뿐이고 재료 값은 없다 (Fig. 5 · 7 · 11–13).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | **하중 몫은 계산하지 않는다**: *"all junctions transmit the same force at all particulate contacts in a given direction n"* 이라고 놓고 시작 (F12 = F22 = F11) | p.808 (카드 §0) | [본문] | 전제이지 결과가 아님 · 저자는 균질 분말의 소성 눌림에서 *"the load carried by each contact is relatively uniform"* 이라고 봄 (p.812)
- [d] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 구속 인자 K = 1/(1 − f2²) = 1.04 · 1.19 (같은 크기 · 강체 · f2 0.2 · 0.4 · 굳음 없음), 굳음 0.2–0.4 면 1.09–1.14 · 1.31–1.43 ↔ 이웃 DEM 1.3 · 1.8 (등방 · 마찰 0.1 · D 0.80–0.85) | 식 84 · 88 (카드 §4-D) | [카드 산술] | 같은 변형 · 같은 처음 밀도 · D 0.64–0.80
- [d] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 같은 힘이면 AM–AM 접촉의 몫 = φ2²/[(φ2 + φ1ρ²)(φ2 + φ1ρ)] → 고체 중 AM 0.735 · 크기비 12–4 에서 0.004–0.06 ↔ 우리 DEM 0.675 (300 MPa · 같은 조성) | 식 70 · 71 에서 (카드 §4-E) | [카드 산술] | 원문에 없는 셈 · 배위수 식 71 의 어림을 지남 · 고르게 나눈 몫은 아니다 (이때 AM 입자의 평균 응력은 SE 의 1/ρ)
- [d] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 저자의 한계: 단단한 입자 무리가 무른 입자를 가리는 일과 이어짐의 문턱을 담지 못한다 · 붙은 같은 크기 구의 문턱 0.32 인용 | p.811 · 812 | [본문] | 우리 AM 과 바로 견주지 않는다 (크기비가 다르다): 큰 AM 쪽 문턱 후보는 고체 기준 0.285–0.48 이라 80 wt% (0.61) 부터 그 위다 (비교 문서 [BL91] 덩이)

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 접촉끼리 독립이라는 전제는 80 % 에 닿기 전에 흔들린다 (*"the deformation zones for each junction begin to influence each other"*) · 대안은 Stage I 과 II 를 80–90 % 에서 잇는 것 | p.813 | [본문] | 이어 붙일 Stage II 모형은 아직 없다고 적음 · 맞춘 값 0
- [e] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 이 이론의 눌림은 D 0.65 에서 a/R0 0.24, 0.80 에서 0.91 로 닮음식의 기준 (≈0.16) 을 일찍 넘는다 | 식 14 · 41 (카드 §4-F) | [카드 산술] | 기준은 이웃 카드 `mesarovicfleck2000_…` 의 값

## f — MPM 접촉 · 해상도
이 배치에 없음. 단위 시험에 댈 닫힌 식만 있다 (c 의 첫 줄).

## g — 2D → 3D
이 배치에 없음 (3D 뿐).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor | 상대밀도 0.8 위 · 탄성 되돌아옴 · 단단한 골격의 하중 · 구가 아닌 입자와 넓은 입도는 모두 범위 밖 | p.811–813 (카드 §15) | [본문] | 저자의 말

## k — DEM 의 한계
- [k] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor (Storåkers · Fleck · McMeeking 1999, J. Mech. Phys. Solids 47, 785) | DEM 에 대한 말은 없음. 접촉 독립 전제: *"before the density is reached, the deformation zones for each junction begin to influence each other and the level of constrain is affected (Akisanya et al., 1994)"* | p.813 | [본문] | 앞 문장의 80 % 를 가리킴 · 근거는 인용

## l — 소성변형이 왜 어려운가
- [l] storakers1999_viscoplastic_compaction_composite_powders_constraint_factor (Storåkers · Fleck · McMeeking 1999, J. Mech. Phys. Solids 47, 785) | 어렵다는 말은 없음. 우회 = 접촉 하나의 닮음식 + 아핀 운동 · 이 논문에서 새로 맞춘 값 0 · 견준 자료는 균질 분말의 앞선 것뿐 | p.787 · p.790–791 · p.803 | [본문] | 계산 비용 숫자 없음

## m — 받아들일 통찰
- [m] 하중 몫 옆에 같은 조성 · 지름에서 접촉마다 힘이 같을 때의 몫을 적는다. 입력이 조성과 지름뿐이라 덤프마다 바로 셈한다. 고르게 나눈 몫은 아니므로 AM 이 제 몫보다 더 지는지는 입자 응력으로 센 상별 몫 ÷ 고체 중 AM 부피 분율로 본다 | 단계 0 · R1 | 식 70 · 71 (카드 §4-E · [카드 산술])
- [m] 하중이 갈리는 까닭을 단단함이나 마찰로 적기 전에 AM 의 강성만 SE 와 같게 한 짝과 마찰만 0 으로 한 짝을 둔다 (같은 크기의 이웃 DEM 은 마찰이 없으면 힘 비 1.0–1.3 이지만, 크기가 4–9 배 다르면 강성이 같은 탄성 구를 마찰 없이 다져도 굵은–굵은 접촉의 몫이 같은 힘일 때의 약 5–100 배다 [카드 산술]) | 단계 5 · R2 | p.808 의 가정 ↔ `martinbouvard2003_…` · `sufian2021_…` 카드 (카드 §7)
- [m] 함정: 탄성이 없는 이 모형도 굳음과 속도가 없고 모든 접촉이 눌리기만 하면 선형 탄성처럼 보인다 (겉보기 영률 7.8σ1D0 · 푸아송비 0.25) → 곧은 압밀 곡선은 탄성의 증거가 아니다 | 후보 D0 · 단계 6 | 식 38 · p.795
- [m] 함정: f 는 개수 분율이다. 크기비 4 · 부피 분율 0.735 를 그대로 넣으면 AM–AM 몫이 0.06 대신 0.90 이 된다 | 단계 0 | p.808 · 812 (카드 §14-5 · [카드 산술])

## n — 논문 에이전트 후보
- [n] Turner, C.D., Ashby, M.F., 1995a · b. The cold isostatic pressing of composite powders I. Experimental investigations using model powders · II. Modelling of the initial stage of densification, to be published. | 부분 배위수 식 71 · 72 의 원전이자 섞은 분말의 등방 실험 (d) · 서지 일부만 | papers/ 에 카드 없음 확인
- [n] Jagota, A., Scherer, G.W., 1995. Viscosities and sintering rates of composite packing of spheres. Journal of the Americal Ceramics Society 78, 521–528. | 단단한 입자가 이어지는 문턱 0.32 (붙은 구) 의 원전 (d) | papers/ 에 카드 없음 확인
- [n] Bouvard, D., 1993. Acta Metallurgica et Materialia 41, 1413–1420. | 같은 힘 가정을 섞은 분말에 먼저 쓴 모형 (d) · 원문 목록의 제목은 다른 논문과 똑같이 인쇄돼 믿을 수 없음 | papers/ 에 카드 없음 확인
- [n] Larsson, P.-L., Biwa, S., Storåkers, B., 1996. Analysis of cold and hot isostatic compaction of spherical particles. Acta Materialia 44, 3655–3666. | 탄성에서 소성으로 넘어가는 밀도 1 % 의 근거 · 구리 · 주석 · 납 실험 대조 (c · e) | papers/ 에 카드 없음 확인
- [n] Akisanya, A.R., Cocks, A.C.F., Fleck N A., 1997. The yield behaviour of metal powders. Int. J. Mech. Sci. 39(12), 1315–1324. | 구리 가루의 삼축 항복면 = M0 의 대조 자료 | papers/ 에 카드 없음 확인

## 카드 문제
없음 (이 카드 안의 문제). 이웃 카드에서 본 것은 부모에게 따로 넘긴다.
