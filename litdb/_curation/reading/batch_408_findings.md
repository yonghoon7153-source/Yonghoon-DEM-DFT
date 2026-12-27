# 배치 408 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-28 · 듀엣2 · N-324)

카드 = `chen2008_fluidization_dry_coated_group_c_powders_adhesion_sac_model` (원문 = 본문 18 쪽 (인쇄 p.104–121) · SI 없음 · 크롭 69 = 그림 26 + 표 4 + 식 19 + 근거 문단 20 · 판독 원자료 232 행).
서지 (k · l 인용용) = Chen Y., Yang J., Dave R. N., Pfeffer R., *Fluidization of Coated Group C Powders*, AIChE J. 54(1) (2008) 104–121, DOI 10.1002/aic.11368.
재료 = 옥수수전분 · 알루미늄 가루와 나노 실리카.  고체전해질 · 활물질 · 압밀은 없다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음.

## c — 항복 · 경도 · 크리프
이 배치에 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (모형은 변형이 없는 단단한 구다).

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음.

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 중 가압 · 탈압과 닿는 것
이 배치에 없음 (스스로 적은 한계는 손님이 낱알로 풀렸다는 가정과 덩어리 유동화다 · p.110 · 119–120).

## k — DEM 의 한계
- [k] chen2008_fluidization_dry_coated_group_c_powders_adhesion_sac_model | **말 없음** (DEM 을 쓰지 않는다) | 카드 §10 | — | 접촉 모형 (JKR · DMT) 에 대해서는 *"the direct influence of surface roughness on the cohesion force is generally unaccounted for in all these models"* (p.106 [본문])

## l — 소성변형이 왜 어려운가
- [l] chen2008_fluidization_dry_coated_group_c_powders_adhesion_sac_model | **말 없음** | 카드 §10 | — | —

## m — 받아들일 통찰
- [m] chen2008_fluidization_dry_coated_group_c_powders_adhesion_sac_model | **점착의 거칠기 감도는 돌기 지름 하나로 흔들 수 있다**: 접촉 항이 돌기 지름에 정비례한다.  1 µm 입자에서 200 · 60 · 20 nm 의 떼는 힘 비는 1 · 0.34 · 0.12 이고, 200 nm 는 매끈한 구와 같은 힘이다 (돌기 셋이 상대의 매끈한 겉에 닿는 기하).  흐름 밖: 믹서 · 붓기 단계의 점착 | 식 10 · p.108 (카드 §8-1) | [본문 식 + 카드 산술] | 단단한 구.  무른 돌기는 눌려 힘이 이 비만큼 줄지 않을 수 있음 [카드 해석] · 이 논문은 힘을 재지 않음
- [m] 같은 카드 | **점착의 앞 계수는 접촉 수와 기하를 함께 적는다**: 피복 100 % 인 같은 상태에 손님 셋이 낀 식 (A·d/4z₀²) 과 손님–손님 하나의 식 (A·d/24z₀²) 이 함께 쓰여 6 배 갈리고, 옥수수전분 + 16 nm 의 유동화 분류가 뒤집힌다 (A 하마커 상수 · d 손님 지름 · z₀ 닿은 거리).  후보 D0 | 식 10 · 11 · 16 · 17 (카드 §4-2) | [본문 식 + 카드 산술] | 저자는 손님끼리 닿는 배열을 *"One possible configuration"* 이라 적음 · 어느 피복에서 접촉이 바뀌는지는 원문에 없음
- [m] 같은 카드 | **피복 문턱을 기하 식으로 정하지 않는다**: 식의 문턱은 0.08 % (주인 15 µm · 손님 20 nm) 인데 유동화는 약 5 % 부터다 (늘면 떨어졌다가 평평해지는 경향은 비슷함).  저자는 손님이 낱알이라는 가정을 밝히고, 덩이와 주인의 돌기 크기를 쓰는 셈이 더 정확하다고 적고 두 셈 모두 *"first order estimate"* 라 한다.  흐름 밖: 건식 코팅의 투입량 | Fig. 6 · p.115–117 · 119–120 (카드 §4-1) | [판독 + 본문] | 전분 한 가지 · 손님 한 가지의 문턱
- [m] 같은 카드 | **넣은 무게로 셈한 피복과 영상의 피복을 견주면 덜 붙은 손님을 알아챌 수 있다**: 합성 70 · 100 nm 실리카는 이론으로는 한 층 넘게 넣었는데 (약 114 · 115 %) 피복이 47.86 · 49.30 % 다.  흐름 밖: 건식 코팅 | Table 3 (카드 §4-4) | [본문 + 카드 산술] | 저자는 풀리지 않은 단단한 덩어리 탓으로 적음 · 알갱이가 이름보다 컸을 가능성은 이 자료로 가르지 못함

## n — 논문 에이전트 후보
- [n] Quintanilla MAS, Valverde JM, Castellanos A. Adhesion force between fine particles with controlled surface properties. AIChE J 2006;52:1715–1728. (원문 참고 31 그대로) | m — 덩이와 주인의 돌기 크기로 피복 문턱을 셈한 쪽 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Rabinovich YI, Adler YJ, Ata A, Singh RK, Moudgil BM. Adhesion between nanoscale rough surface I. Role of asperity geometry. J Colloid Interface Sci. 2000;232:10–16. (원문 참고 21 그대로) | m — RMS 거칠기로 적은 점착 식의 출처 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음
- [n] Massimilla L, Donsi G. Cohesive forces between particles of fluid-bed catalysts. Powder Technol. 1976;15:253–260. (원문 참고 20 그대로) | m — 돌기 크기 규약 (곡률 반지름 약 100 nm) 의 출처로 든 논문 · 카드 §16 | papers/ 파일 없음 · wishlist 에 없음

## 카드 문제
- 새 카드라 카드 문제는 없다.  원문 문제는 카드 §12 에 무게별로 적었다 (결론이 바뀜 1 · 값을 옮길 때 조심 7 · 오타 수준 4).
- `capece2015_multicomponent_granular_bond_number_cohesive_blend_flow_function` 360 줄: 이 논문을 "1 % R972 선택의 원전 — 카드 없음" 이라 적는다.  이 논문은 0.01–1.2 wt% 를 썼고 1 % 를 고르라는 문장은 없다.  "카드 없음" 은 낡았다.
- `tripathi2027_contact_models_fine_powder_adhesion_bond_number_review` 389 줄 ("앞 계수를 가를 곳 · 없음"): 이제 카드가 있고 답은 카드 §4-2 다.
