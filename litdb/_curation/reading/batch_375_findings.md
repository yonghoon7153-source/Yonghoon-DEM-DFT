# 배치 375 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-291)

카드 = `tripathi2027_contact_models_fine_powder_adhesion_bond_number_review` (원문 = 출판본 PDF 24 쪽 · Fig. 1–15 · Table 1 · 2 · 식 2.1–4.8 (4.1 · 4.2 는 두 번) · 부르는 보충 자료 없음 · 크롭 67 = 그림 16 + 표 2 + 식 30 + 근거 문단 19 · 판독 원자료 `digitized.csv`).
서지 = Tripathi S., Owasit A., Kossor C., Bhat R., Muthancheri I., Davé R., *Contact mechanics models for surface engineering of fine powders: A review connecting particle adhesion to bulk properties through Bond number*, Powder Technology 486 (2027) 123168, DOI 10.1016/j.powtec.2026.123168.
⚠ 재료 = 제약 분말 + 나노 실리카 · 황화물 · 활물질 없음 · 리뷰 (새 실험 없음) · DEM 계산 없음 · 누르는 단계 없음.  쪽 = 인쇄 쪽 (= PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
값 없음.
- [c] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review | 항복을 넘으면 납작해짐이 남고 JKR · DMT · Maugis–Dugdale 이 서지 않는다는 문장 | p.4 · 카드 §3-1 · §10 | [본문] | 값 · 식 없음

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review | 떼는 힘 계수는 JKR–DMT 전이에서 1.5–2 (1.33 배) 안 · 바깥 힘 없이 닿은 탄성 접촉에만 | p.4 · Fig. 2 · 카드 §3-1 | [본문] | 눌린 접촉은 이력에 달렸다고만 적고 식은 없음 ([58] · [31] 인용)

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
- [g] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review | 돌기 근접 효과가 *"stronger in three-dimensional arrangements"* | p.8 · 카드 §10 | [본문] | 값 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review | 본드 수 ↔ FFC 는 압밀 전의 탄성 접촉 · 낮은 압밀 응력에만 맞다 (*"unconsolidated elastic contacts"* p.4 · *"at low consolidation stress"* p.22) | 카드 §0 · §10 | [본문] | 우리 압밀 뒤 점착에는 쓰지 못함

## k — DEM 의 한계
- [k] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review (Tripathi 2027, Powder Technol. 486, 123168) | DEM 에 대해서는 말 없음.  접촉 식 일반: *"All these models assume perfectly smooth contact surfaces and therefore overestimate adhesion for real particles"* | p.4 · 카드 §10 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] tripathi2027_contact_models_fine_powder_adhesion_bond_number_review (Tripathi 2027, Powder Technol. 486, 123168) | *"Where the yield stress is exceeded, the flattening is permanent, and the particle no longer presents its original radius of curvature at subsequent contacts."* 우회 없음 (범위 밖) · 무른 주인에 손님이 파묻힘은 *"a topic of future research"* | p.4 · p.17 · 카드 §10 | [본문] | 계산 비용 · 맞춘 값 없음

## m — 받아들일 통찰
- [m] 본드 수를 적을 때 앞 계수 (1/12 · 1/24) · D0 · z0 · 돌기 · 크기 평균 · 분모를 한 줄에 함께 적는다 · 흐름 밖: 믹서 DEM 의 점착 설계 · 근거 = 같은 주인 (20 µm) 의 매끈한 구 힘이 식 3.14 는 1042, Fig. 12a 는 525, Fig. 8 ([48] 에서 옮긴 그림) 은 260 nN · 정의 차인지 인쇄 잘못인지는 원문으로 가를 수 없음 (카드 §4-3 · [판독 + 카드 산술])
- [m] 여러 가루를 모은 이 곡선으로 FFC 에서 점착을 거꾸로 읽지 않는다 (같은 가루의 상대 비교나 우리 가루로 새로 맞춘 곡선은 따로) · 흐름 밖: SE 점착 실측 설계 · 근거 = 점착 두 배 → FFC 1.25 배 ↔ 가루 사이 흩어짐 1.28 배, 1 µm SE 는 점선의 끝 바깥, 코팅한 점은 자리를 읽은 44 가운데 21 이 띠 아래 (카드 §4-1 · §4-2 · §7-2 · [판독 + 카드 산술])
- [m] 매끈한 구 가정이 깨졌는지 BET ÷ 크기 분포로 셈한 비표면적으로 먼저 본다 · 흐름 밖: SE 분말 검사 · 근거 = p.15–16 (속 기공 · 잔알 · 뭉침도 같은 신호를 낸다는 단서 포함 · [본문])
- [m] 1 µm 입자에서는 돌기 200 nm (세 접촉) 의 힘이 매끈한 구의 절반에서 같은 값 사이다 (돌기끼리 닿으면 절반 · 상대의 매끈한 겉에 닿으면 같음) · 흐름 밖: 쌍별 점착의 거칢 가정 · 근거 = 3d/(d + D) = 1/2 (카드 §7-2 · [카드 산술])

## n — 논문 에이전트 후보
- [n] S. Tripathi, et al., Mechanistic prediction of powder flowability through bond number: model calibration and estimation of flow enhancement after dry coating, Int. J. Pharm. 697 (2026) 126902. | m · Fig. 15 의 원 자료 (크기 · 표면 에너지 · 예압 · 맞춤 식) | 카드 없음
- [n] Y. Chen, et al., Pull-off force of coated fine powders under small consolidation, Phys. Rev. E 79 (4) (2009) 041305. | e · m · 눌린 접촉의 떼는 힘 | 카드 없음
- [n] J. Tomas, Product design of cohesive powders – mechanical properties, compression and flow behavior, Chem. Eng. Technol. 27 (6) (2004) 605–618. | e · l · 납작해진 접촉의 이력 의존 점착 | 카드 없음
- [n] V. Garg, T. Deng, M.S.A. Bradley, Effects of relative humidity and temperature on particle adhesion measurements using mechanical surface energy tester and prediction of powder flow, Powder Technol. 478 (2026) 122502. | m · 습도 30–70 % 에서 부착이 준다는 근거 | 카드 없음
- [n] K.T. Kunnath, et al., Selection of silica type and amount for flowability enhancements via dry coating: contact mechanics based predictive approach, Pharm. Res. 40 (12) (2023) 2917–2933. | m · 피복 50 % 와 200 nm 가정 비판의 출처 | 카드 없음

## 카드 문제
- 고칠 곳 없음 (연 줄에서만 봤다).
- 견줄 때 알 것: `capece2015_…` 의 본드 수 (돌기 200 nm · 세 접촉) 와 이 논문 Fig. 15 의 본드 수 (매끈한 구) 는 규약이 다르다.  APAP 8.8 µm 의 4.8 × 10³ 을 Fig. 15 점선에 넣으면 FFC 5.2 로 실측 1.40 과 3.7 배 어긋난다.  앞 계수를 1/12 로 맞춘 매끈한 구 (7.1 × 10⁴) 면 2.2 라, 거칢 가정의 몫이 2.4 배, 가루 · 예압 · 흩어짐으로 남는 몫이 1.6 배다 (Fig. 15 가 1/24 라면 남는 몫 1.9 배) [카드 산술].
