# 배치 376 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-292)

카드 = `martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem` (원문 = 출판본 PDF 27 쪽 · Fig. 1–10 · 표 없음 · 식 1–41 · 보충 자료 · 부록 · 영상을 부르지 않음 · 그림 크롭 61 = 그림 10 + 식 32 + 근거 문단 19 · 판독 원자료 608 행).
서지 (k · l 인용용) = Martin C. L., *Elasticity, fracture and yielding of cold compacted metal powders*, Journal of the Mechanics and Physics of Solids 52, 1691–1717 (2004), DOI 10.1016/j.jmps.2004.03.004.
⚠ 재료 = **이름 없는 완전 소성 구** (E0 · Σ0 · R · w 의 값이 원문에 없다) · 황화물 · 활물질 없음 · 3D DEM.  결과 숫자는 거의 다 그림 판독이다.  쪽 = 인쇄 쪽 (1691 = PDF 1 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 아니다).  다이로 누른 완전 소성 구의 축 · 옆 응력 ↔ 상대밀도는 카드 §4-F · csv 의 Fig5 에 있다.

## b — 탈압 되돌아옴
- [b] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 빼기 시작의 유효 영률 E/E0 = 0.181 · 0.259 · 0.295 · 0.340 · 0.376 · 0.398 (다이 DEM) · 0.113 · 0.164 · 0.203 · 0.241 · 0.286 · 0.323 (등방 DEM) (누른 채 D0 0.70 · 0.75 · 0.80 · 0.85 · 0.90 · 0.95) | Fig. 3 (카드 §4-A) | [판독 ±0.003] | 되돌아옴 % 가 아니라 처음 기울기 · 더 빼면 비선형 (p.1701) · 크게 줄 것이라는 말은 저자의 예상 (p.1715)
- [b] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | E 는 입자의 항복 Σ0 와 무관하고 E0 와 Di/D0 로 정해진다 | 식 27 · p.1701 | [본문] | 완전 소성 넓이식 전제
- [b] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 잰 방법 = 옆을 묶고 축만 조금 풀어 δσ33 · δσ11 을 등방 Hooke 로 바꿈 · 그림에서 푼 폭은 축 응력의 20–38 % (ε ≈0.3 %) | p.1702–1703 · Fig. 5 (카드 §4-F) | [본문] · 폭은 [판독] | 다이 압밀체의 방향성을 무시한 한 수
- [b] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 되돌아옴의 크기는 다루지 않는다 (*"this aspect will not be treated further here"*) | p.1693 | [본문] | 식 24 는 앞 논문 식 19 와 같다

## c — 항복 · 경도 · 크리프
- [c] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 접촉 압력 = 3Σ0 (경화 없음) · 압밀체를 다시 누르면 등방은 누른 압력을 거의 되살리고 다이는 축 응력이 7 · 9 · 7 % 낮은 데서 항복 (D0 0.70 · 0.80 · 0.90) | p.1694 · p.1712–1714 · Fig. 10 (카드 §4-E) | [본문] (9 %) · 나머지 [판독 · 0.70 은 ±4 %p] | 0.01 % 어긋남으로 정한 값 · 입자의 항복 · 경도 숫자 없음
- 크리프: 없음.

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (한 가지 입자).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 접촉끼리 부딪힘은 D0 0.85 부터일 수 있고 (0.95 까지의 결과는 *"for sake of completeness"*), 대안은 내지 않는다 | p.1715 | [본문] | 맞춘 값 0 (w 는 가정)

## f — MPM 접촉 · 해상도
이 배치에 없음.  접촉 하나의 단위 시험에 쓸 이력 규칙 (떨어짐 · 다시 닿음) 은 카드 §5-2.

## g — 2D → 3D
- [g] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 2D 계산 (Redanz & Fleck 2001) 은 항복면의 등방 꼭짓점이 둥글어지는데 이 3D 계산은 뚜렷이 그렇지 않다 (D0 0.70 만 조금) | p.1714 | [본문] | 항복면 모양에 대한 말

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 강성은 뺄 때 처음 한 점이고 뒤로 갈수록 크게 줄 것으로 저자가 내다봄 (자료 없음) · 다시 누를 때의 이력은 실제보다 크게 나왔을 것 (전단 탄성 · 맞물림 · 접촉 간섭이 빠짐) · 변형 쏠림 없음 | p.1715 (카드 §6 · §15) | [본문] | 저자의 말
- [j] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | 철 가루 축 인장은 밀도 0.73 → ≈0.9 에서 실험 ≈10 배 ↔ DEM ≈1.7 배 커진다 (크기는 DEM 의 0.23–1.4 배로 자릿수가 맞음) · 밀도와 무관한 w 를 바꿔도 기울기는 그대로 | Fig. 9 (카드 §4-D · §14-1) | [판독 · 카드 산술] | 밀도는 χ̄ 에서 되짚음

## k — DEM 의 한계
- [k] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem (Martin 2004, J. Mech. Phys. Solids) | *"although we have shown the model results for relative density up to 0.95 for sake of completeness, impingement between contacts may arise as early as D0 = 0.85"* | p.1715 | [본문] | 근거로 Arzt 1982 · Fleck 1995 · Sweeney & Martin 2003 을 든다
- [k] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem | *"strain localization cannot be captured with our periodic conditions"* · 전단으로 떨어지는 것과 입자 회전이 없다 | p.1715 · p.1697 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] martin2004_elasticity_fracture_yielding_cold_compacted_powder_dem (Martin 2004, J. Mech. Phys. Solids) | 경화를 넣지 못한다: *"These effects cannot be taken into account in the present formulation since we need the assumption of a constant pressure under the contact to use the model of Mesarovic and Johnson (2000)."*  우회 = 완전 소성 하중 + 탄성 제하 · χ̄ < 0.1 로 제한 · 맞춘 값 0 | p.1714 · p.1694 | [본문] | 계산 비용 숫자 없음 (4000 개)

## m — 받아들일 통찰
- [m] 끝까지 빼기 전에 축 응력의 20–30 % 만 빼고 (이 논문에서는 ε ≈0.3 %) 다시 눌러 E · ν 와 되감김을 먼저 잰다 | 단계 6 · R4 | Fig. 5 · p.1703
- [m] 떨어진 접촉은 떨어질 때의 중심 거리로 돌아오면 닿고 (저자의 가정 · 거시 응력에는 둔감하다고 적음), a0 까지 같은 곡선을 되짚은 뒤 소성으로 잇는다 | U3 · C′ | Fig. 2 · p.1695–1697
- [m] 압밀체의 항복은 "첫 소성 접촉" 이 아니라 직선에서의 어긋남으로 정한다 (첫 접촉은 아주 일찍 되살아난다) | 흐름 밖: 재하중 시험의 판정 | p.1712
- [m] 함정: 실험 점을 무차원 축에 올릴 때 넣은 E · Σ0 를 적지 않으면 크기만의 효과를 떼어 낼 수 없다 (구리 쌍의 χ̄ 비 17 ↔ 크기비 1.64) | 흐름 밖: 그림 보고 방식 | Fig. 9 (카드 §4-D · [카드 산술])

## n — 논문 에이전트 후보
- [n] German, R.M., 1977. Strength dependence on porosity for p/m compacts. Int. J. Powder Metall. Powder Technol. 13, 259–271. | 강도의 입경 · 밀도 의존 원자료 (카드 §14-2 를 풀 열쇠) | papers/ 에 카드 없음 확인
- [n] Schneider, L.C.R., Cocks, A.C.F., 2002. Experimental investigation of yield behaviour of metal powder compacts. Powder Metall. 45, 237–245. | 다이 압밀체 항복면의 실험 (M0) | papers/ 에 카드 없음 확인
- [n] Jefferson, G., Haritos, G.K., McMeeking, R.M., 2002. The elastic response of a cohesive aggregate—a discrete element model with coupled particle interaction. J. Mech. Phys. Solids 50, 2359–2575. | 붙은 압밀체의 유효 탄성 · 접촉끼리의 상호 작용 (e · 단계 6 뒤의 강성) | papers/ 에 카드 없음 확인
- [n] Fleck, N.A., 1995. On the cold compaction of powders. J. Mech. Phys. Solids 43, 1409–1431. | 하중 길에 따른 항복면 (M0) | papers/ 에 카드 없음 확인

## 카드 문제
없음.  (N-270 카드 §4-B 의 등방 빼기 기울기와 이 논문의 등방 ν 가 서로 안 맞는 것은 두 원문 사이의 일로 이 카드 §14-5 에 적었다.)
