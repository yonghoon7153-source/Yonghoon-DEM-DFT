# 배치 365 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-281)

카드 = `nairn2020_mpm_contact_logistic_regression_normal_separation_xpic` (원문 = 출판본 PDF 17 쪽 · Fig. 1–7 · 식 1–57 · 표 없음 · 참고문헌 31 · 보충 자료를 부르지 않음 · 크롭 84 = 그림 7 + 식 57 + 근거 문단 20 · 판독 원자료 2986 행).
서지 (k · l 인용용) = Nairn J.A., Hammerquist C.C., Smith G.D., *New material point method contact algorithms for improved accuracy, large-deformation problems, and proper null-space filtering*, Comput. Methods Appl. Mech. Engrg. 362 (2020) 112859, DOI 10.1016/j.cma.2020.112859.
⚠ 재료 = **탄성 블록 · 탄성 타원 · 니켈** · 2D · 소성 압밀 없음 · 하중을 내리는 계산 없음.  쪽 = PDF 쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (기공을 보고하지 않는다.  Fig. 6A 의 고체 넓이 몫 0.52 는 2D 판독이다).

## b — 탈압 되돌아옴
이 배치에 없음 (하중을 내리는 단계가 없다).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (입력 탄성계수뿐.  니켈의 소성 값은 원문이 적지 않았다 · p.14).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (알갱이 한 종류).

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (점접촉 힘 법칙을 쓰지 않는다).

## f — MPM 접촉 · 해상도
- [f] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | **법선**: 노드 둘레 물질점 (2D 약 16 · 3D 약 64) 을 두 무리로 가르는 면을 로지스틱 회귀로 찾음 · 무게 1 · 벌점 1e-7(Δx)² · 수렴 1e-5 · 최대 15 번 | p.7 · p.16 (카드 §5-3) | [본문] | 한쪽 점이 몇 개뿐이면 나쁘다고 적음
- [f] 같은 카드 | **틈**: 두 물질에서 가장 튀어나온 물질점의 겉 사이 거리 · 겉은 변형된 타원체 반지름 (식 25) | p.7–8 (카드 §5-4) | [본문] | 전단이 크면 겉을 작게 잡음 (카드 §14-7 [카드 산술])
- [f] 같은 카드 | **판정**: 다가옴 그리고 틈 < 0.  틈만 보면 타원 압축에서 나빴음 | p.5 · p.14 (카드 §0) | [본문] | 틈만 본 계산의 그림 · 수 없음
- [f] 같은 카드 | **닿는 때의 남은 틈** (칸 · 격자선 위 / 칸 가운데): 속도만 0.93 / 1.43 · CP 0.92 0.28 / 0.41 · CP 0.8 0.07 / 0.31 · DF 0.01 / 0.28 · LR 0.00 / 0.01 | Fig. 2B (카드 §4-B) | [판독 → 카드 산술] | 평평한 면 · GIMP · 응력 −0.5 MPa 기준
- [f] 같은 카드 | **굽은 겉면의 닿는 때**: 원문에 없음.  물질점을 놓는 법 (격자 줄 ↔ 겉면을 따라) 에 달려 우리 배치로 재야 한다 | 카드 §4-F | [카드 산술 · 해석] | 2D · 변형 전 · 판정만 셈
- [f] 같은 카드 | **20 % 단축의 응력 오차**: LR 1 % 안 · CP 0.8 14 % 까지 · DF 4 % 안팎 (끝 12.5) | p.13 · Fig. 5 (카드 §4-C) | [본문 · 판독] | 정답 = 같은 격자의 단일 물질 계산
- [f] 같은 카드 | **알갱이 압축**: 타원 30 개 (약 18 × 12 칸) 75 % · DF 84 · CP 80 ↔ LR 105 GPa | p.14 · Fig. 6 (카드 §4-D) | [본문 · 판독] | 탄성 · 100 m/s · 정답 없음
- [f] 같은 카드 | **셋 이상 노드**: 나머지를 묶는 어림 추천 · 누른 끝에 접촉 노드의 대략 10–25 % (받침 1.0–1.5 칸과 세는 법에 따라 갈림) | p.11 · p.14 [본문] · Fig. 6C [판독] (카드 §4-D · §5-7) | [본문 · 판독] | 운동량 오차의 크기 없음
- [f] 같은 카드 | **비용**: 다른 다물질 방법보다 약 +55 % | p.14 | [본문] | 한 속도장 대비가 아니다 · 시간 절대값 없음

## g — 2D → 3D
- [g] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | 3D 는 미지수 넷 · 점 약 64 라는 말과 식의 확장뿐이고 돌린 예가 없다 | p.7 · p.16 (카드 §11) | [본문] | 전이에 대한 말 없음

## h — DEM → FE · MPM 넘김
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | 셋 이상 노드는 해상도로 없앨 수 없음 (p.11) · 묶기는 운동량을 정확히 지키지 않음 (p.11) · 접촉 노드가 많은 압축에서 비용이 큼 (p.14) | 카드 §15 | [본문] | 떼는 시험이 없다는 것은 저자의 말이 아니라 이 카드가 본문 전체에서 확인한 것

## k — DEM 의 한계
- [k] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | DEM 에 대한 말 없음 ('discrete element' 0 건) | 카드 §11 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | 소성에 대한 말 없음.  큰 압축의 어려움은 접촉에서 적는다: *"Significant errors can develop at material interfaces under large compression.  We traced these errors to inaccuracies in prior methods for calculating contact normal and material separation needed for accurate contact detection."* | p.1 (카드 §11) | [본문] | 우회 = 점 구름 + 변형된 물질점 · +55 % · 검증은 20 % 단축까지

## m — 받아들일 통찰
- [m] nairn2020_mpm_contact_logistic_regression_normal_separation_xpic | **틈 닫기 시험을 칸으로 보고한다**: 응력이 뜨는 때를 이론 시각과 견줘 남은 틈 (칸) 으로 바꾸고, 닿는 면을 격자선 위와 칸 가운데 둘 다에 둔다 | 단계 2 | Fig. 2B · 카드 §10-4 | [카드 해석]
- [m] 같은 카드 | **판 · 벽 · 구 AM 에는 회귀 없이 틈의 정의만** 쓴다 (겉면을 식으로 안다) | 후보 A′-0 | 식 24 · 25 · 카드 §10-5 | [카드 해석]
- [m] 같은 카드 | **접촉을 한 걸음에 두 번 고친다** — 완전히 붙이면 한 덩이와 같아야 한다는 기준에서 나온다 | U0 · 후보 A′ | 식 26–34 · 카드 §5-5 | [본문]
- [m] 같은 카드 | **함정**: 고정 틈 보정은 한 문제에서 +12 %, 다른 문제에서 −24 % 로 부호가 바뀌어 (모양 함수 GIMP ↔ CPDI 도 다름) 계수 하나로 되돌리려 하지 않는다 | 단계 3 | Fig. 5 · p.14 · 카드 §12 | [본문 · 카드 해석]

## n — 논문 에이전트 후보
- [n] C.C. Hammerquist, J.A. Nairn, Modeling nanoindentation using the material point method, J. Mater. Res. 33 (2018) 1369–1381. | f — DF 의 d(x) 맞춤식과 얇은 층 문제의 출처 (이 논문에 식이 없다) · 카드 §16 | 카드 없음
- [n] J. Ma, D. Wang, M.F. Randolph, A new contact algorithm in the material point method for geotechnical simulations, Int. J. Numer. Anal. Methods Geomech. 38 (11) (2014) 1197–1210. | f — 노드에서의 거리로 거는 접촉 (강체 상대) · 후보 A′-0 의 다른 꼴 · 카드 §16 | 카드 없음
- [n] C.C. Hammerquist, J.A. Nairn, A new method for material point method particle updates that reduces noise and enhances stability, Comput. Methods Appl. Mech. Engrg. 318 (2017) 724–738. | f — XPIC 원전 · 카드 §16 | 카드 없음 · 새 후보 표 105번에 있음

## 카드 문제
없음 (새 카드).  원문의 어긋남은 카드 §14 에 적었다.
