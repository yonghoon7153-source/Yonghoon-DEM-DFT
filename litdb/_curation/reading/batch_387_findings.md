# 배치 387 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-303)

카드 = `thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution` (원문 = 본문 PDF 8 쪽 · Fig. 1–12 · 식 1–41 · 표 없음 · 보충 자료와 부록을 부르지 않음 · 크롭 49 = 그림 12 + 식 21 + 근거 문단 16 · 판독 원자료 `digitized.csv` 268 행).
서지 (k · l 인용용) = Thornton C., Cummins S. J., Cleary P. W., *On elastic-plastic normal contact force models, with and without adhesion*, Powder Technol. 315 (2017) 339–346, DOI 10.1016/j.powtec.2017.04.008.
⚠ 재료 = **이름 없는 탄성–완전 소성 구 하나 ↔ 벽** · 황화물, 활물질, 압밀 없음.  쪽 = 인쇄 쪽 (339–346).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
- [b] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution | 압밀체의 되돌아옴은 없음. 접촉 하나: 남은 겹침 α₀ = (1 − k₁/k₂)α_max (식 28) · 비 Hertz 제하의 되돌아온 깊이 2p_y a*/E* (식 8) | p.341 · 343 (카드 §2) | [본문] | 완전 소성 · 구 하나
- [b] 같은 카드 | 최대 겹침 240 µm 에서 남은 겹침 Hertz 87 ↔ 비 Hertz 99 µm (되돌아온 깊이 −8 %, 깊은 극한 −15 %, 반발계수로는 −1.5 %) | Fig. 4 (카드 §4-3) | [판독] · [카드 산술] | 재료와 크기 미기재 · 유한요소의 남은 겹침과 견준 그림 없음
- [b] 같은 카드 | 되돌아오는 몫 ∝ 겹침^(−1/2) 이 e_n ∝ V^(−1/4) 와 같은 말 | 카드 §4-1 | [카드 산술] | 당기는 힘과 감쇠 없는 직선 이력에서만 등식

## c — 항복 · 경도 · 크리프
- [c] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution | 접촉 가운데 압력 1.6Y 에서 항복 시작 · 2.4Y 위에서 평평해짐 · 한계 접촉 압력 p_y ≈ 2.5Y (잘라 낸 Hertz 의 천장) | p.340 · 346 (카드 §2) | [본문] | 경도 (평균 압력 2.8–3Y) 와 다른 양 · 인용한 유한요소의 평평한 값은 2.8Y 까지 오름 [판독 Fig. 1]

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution | 견준 식 열둘의 누름 · 뺌 · 점착 · 떨어지는 겹침 · 저자의 판정 | 카드 §3-4 표 | [본문] | 잣대는 반발계수 하나 · 맞춘 값 0
- [e] 같은 카드 | 겹침 0 까지 붙어 가는 식 (Luding 2005 · 2008, EEPA) 은 완전 소성 구에 쓰지 말라는 의견 | p.345–346 | [본문] | *"In our opinion"* · 다른 재료에는 보정과 확인을 거쳐 쓸 수 있다는 유보 · 처음 인력 F₀ 이 없으면 V → 0 에서 e_n → 1 이 되어 느린 붙음도 못 그린다 (p.345)
- [e] 같은 카드 | 붙는 조건은 속도가 아니라 k₂/k₁ = 2 + k₁/k_c (감쇠와 F₀ 0). 이 입력 (k̂₂/k₁ 2.5) 에 상한을 두면 e_n 은 0.5 로 머물고, 비가 더 크면 상한이 있어도 붙음 | Fig. 10 · 11 · 식 33 (카드 §4-4) | [판독] · [카드 산술] | k₁, k_c 는 비로 되살림 (p.344 의 예와 같음) · 두 그림의 입력이 같다고 놓음 · F₀ 은 원문에 없음
- [e] 같은 카드 | 같은 항복에서 누를 때의 강성이 Martin 2003 ÷ 식 40 = 3.4 배 | 카드 §4-8 | [카드 산술 · `martin2003_…` 의 식] | 원문은 *"higher"* 라고만 적음

## f — MPM 접촉 · 해상도
이 배치에 없음 (시간 해상도만: 충돌 하나에 300 단계 · p.344).

## g — 2D → 3D
이 배치에 없음.

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 적은 한계 (가압 · 탈압)
- [j] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution | √α 꼴이 큰 변형 (우리 평균 겹침이 드는 것으로 보이는 쪽) 에서도 맞는다는 근거가 없고, 원문은 그 단계의 반발계수 지수를 −1/2 로 적음 | 카드 §4-2 | [본문 p.340] · [카드 해석] | 직선 이력으로 옮긴 어림
- [j] 같은 카드 | 세 조건 (√α · α > 0 에서 떨어짐 · 크기 의존 k₁) 을 모두 갖춘 조각 직선 식은 시험되지 않음 | 카드 §3-4 | [본문 확인] | —

## k — DEM 의 한계
- [k] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution (Thornton 외 2017, Powder Technol. 315, 339) | *"This behaviour is complex and in order to model it using DEM, we ignore the elastoplastic and finite deformation phases."* | p.340 | [본문] | 고밀도 · 다접촉에 대해서는 말 없음
- [k] 같은 카드 | *"Using the existing piece-wise linear models in the literature to simulate elastic-perfectly plastic interactions will result in an incorrect velocity dependence of the normal coefficient of restitution"* | p.342 | [본문] | 완전 소성 구

## l — 소성이 어려운 까닭과 우회
- [l] thornton2017_elastic_plastic_normal_contact_models_adhesion_restitution (Thornton 외 2017) | 변형이 탄성 → 탄소성 → 완전 소성 → 큰 변형의 네 단계를 거친다 → 우회 = 두 단계만 남기고 압력을 p_y 에서 자름 | p.340 | [본문] | 맞춘 값 0 · 확인은 인용한 유한요소의 압력 분포
- [l] 같은 카드 | 뺄 때의 강성이 커지면 시간 간격이 준다 → Luding 은 강성에 상한을 둠 | p.344 | [본문] | 상한을 두면 깊은 접촉에서 되돌아오는 몫이 일정해짐 [카드 산술]

## m — 받아들일 통찰
- [m] 탈압 계산의 접촉 법칙을 되돌아온 깊이 ↔ 최대 겹침의 지수로 가린다 (일정한 이력 비 1 · √α 꼴 0.5) | 단계 6 · R4 | 카드 §11-1 (식 13 · 39)
- [m] 접촉을 셀 때 "겹침 > 0" 과 "힘 > 0" 을 따로 적고, 당기는 가지를 끈 경우를 한 번 더 잰다 | 단계 0 · 6 · D0 | 카드 §7-1 · §11-3 (p.343)
- [m] 구 하나를 벽에 던져 식 33 과 맞추면 k₁ · k₂ · k_c 가 뜻대로 들어갔는지 확인된다 | U5 | 카드 §11-4

## n — 논문 에이전트 후보
- [n] C.Y. Wu, L.Y. Li, C. Thornton, Rebound behaviour of spheres for plastic impacts, Int. J. Impact Eng. 28 (2003) 929–946. | e · l — 큰 변형 단계의 지수 −1/2 와 뺄 때의 유한요소 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- [n] A. Singh, V. Magnanimo, S. Luding, A contact model for sticking of adhesive meso-particles, Phys. Rev. E (2015) (arXiv:1603.03720v2). | e — k₂ 의 깊이 의존을 실험에 맞추는 일반 꼴 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- [n] C. Thornton, Coefficient of restitution for collinear collisions of elastic-perfectly plastic spheres, Trans. ASME J. Appl. Mech. 64 (1997) 383–386. | c · e — p_y 의 원 정의 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- [n] J. Tomas, Adhesion of ultrafine particles—a micromechanical approach, Chem. Eng. Sci. 62 (2007) 1997–2010. | e — 눌린 이력에 따라 느는 떼는 힘 | papers/ 파일 없음 · wishlist 에는 다른 Tomas 논문만 → 카드 없음
- (이미 목록에 있음) Mesarovic & Johnson 2000 · Olsson & Larsson 2013 = wishlist · Walton & Braun 1986 = 내려받기 불가로 제외됨.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 인용할 때 쓰임이 바뀜 1 (빠른 충돌의 붙음은 상한을 푼 식과 고른 입력의 값 · 저자의 결론은 그대로) · 값을 옮길 때 조심 6 · 오타 수준 2.
- `thorntonning1998_adhesive_elastoplastic_contact` L23 · 76 · 251 · 312 · 366 은 p_y ≈ 1.6σ_y 로 적는다.  이 논문 (같은 제1저자) 은 1.6Y 를 처음 항복의 가운데 압력으로, 한계 접촉 압력은 p_y ≈ 2.5Y 로 적는다 (p.340 · 346).  1998 원문은 다시 보지 않았다.
- `vuquoc1999_…` 과 비교 문서의 "Thornton (1997) 의 압력 캡 1.61σ_Y" 는 Vu-Quoc 쪽의 값이다.  2.5Y 로 셈하면 힘의 비 51–56 % 가 77–83 % 가 된다 [카드 산술 · 카드 §4-8].
- `yano2023_…` L546 · `yano2024_…` L497 의 "Thornton 2017 — 카드 없음" 은 이 카드가 올라가면 옛말이 된다.
