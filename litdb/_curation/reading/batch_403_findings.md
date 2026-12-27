# batch 403 — 정독 findings (sammis1986 · 1 편)

기호: a = 구멍 반지름 · L = 균열 길이/a · λ = 옆 응력/축 응력 · S = σ1√(πa)/K_IC (규격화한 축 응력) · f_A = 구멍의 넓이 몫.

## a — 순수 SE 의 압력별 기공
이 배치에 없음

## b — 압력을 뺄 때
이 배치에 없음 (누르는 중의 균열만 다룸 · 옆에서만 눌러 가로로 갈라진 모식도 Fig. 1d 하나 · 풀이 없음)

## c — 항복 · 경도 · 크리프
- [c] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | PMMA 항복 94 MPa · E 3.5 GPa, 유리 E 69 GPa | 카드 §3-1 · p.517 | [본문] | 시험법 없음 · 우리 재료 아님

## d — 단단한 입자와 무른 입자의 하중 몫
이 배치에 없음

## e — 점접촉 법칙의 한계와 대안
이 배치에 없음

## f — MPM 의 접촉 · 해상도
이 배치에 없음. 다만 해상도 시험에 쓸 해석해가 있다 (m 참고)

## g — 2D 를 3D 로 옮길 때
- [g] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 원통 → 구: ν 0.25 에서 극의 인장 1.0 → 0.59, 문턱 S 의 최솟값 3.7 → 7.4 (흠 길이 0.18a · 0.14a 일 때 · 더 짧으면 더 큼). 3차원의 겉면 효과는 *"a scaling procedure"* 로 옮김 (판 강성 18 배 · 좌굴 하중 15 배) | 카드 §4-A · 4-B · 5-5 · p.518–519 | 0.59 · S 는 [카드 산술], 나머지 [본문] | 구의 자료는 값 하나 · ν 가 0.5 에 가까우면 구와 원통의 차가 준다 [카드 산술]

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음

## i — 복합 양극의 압력별 기공
이 배치에 없음

## j — 카드가 "아직 못 한다" 고 적은 것
- [j] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 옆 응력이 축 응력보다 커지는 상태 (다이에서 축 압력을 먼저 뺄 때) 를 식으로 풀지 않는다 (모식도 Fig. 1d 만) · 구멍 배열의 강도 이론을 저자의 배열 자료와 견주지 않았고, 그 자료로는 봉우리 높이를 가르지 못하고 곡선 꼴은 이론과 다르다 | 카드 §0 · 14-3 | [카드 해석] · [카드 산술] | 탈압 계산에는 물음만 준다

## k — DEM 의 한계
- [k] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 말 없음 (입자 계산을 다루지 않음) | 전문 | — | —

## l — 소성변형이 왜 어려운가
- [l] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 까닭은 말 없음. 소성을 탄성 이론을 자르는 선 하나 (식 8) 로 넣음. 탄성 선의 α 0.6 (맞춤값) 이 아니라 α 1 로 그려져 있다 (원문은 α 를 "near unity" 라고도 적음) (t/a 10 · 5 의 평탄선 9.03 · 7.24 ↔ α 1 의 9.06 · 7.36, α 0.6 의 9.98 · 8.66) | 카드 §5-4 · 14-4 · p.517 · Fig. 15 | [판독 · 카드 산술] | 항복 뒤의 K_I 는 셈하지 않음

## m — 받아들일 통찰
- [m] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 둥근 구멍 하나의 극 접선 응력 (원통: 옆 응력비 0 에서 먼 응력의 1 배 인장, 1/3 에서 0) 을 해상도와 자유면 처리의 점검 시험으로 | 단계 2 · U1 · 카드 §10-3 · 12 | p.514 [본문] · 시험은 [제안] | 탄성 범위에서만
- [m] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 기공 둘레 응력을 보고할 때 기공 반지름과 국소 옆 응력비를 함께 적는다: 인장은 0.5–0.7a 만에 사라지고 옆 응력비 0.2 면 원통의 문턱이 3.5 배가 된다 | 단계 0 · 카드 §4-A · 12 | Table 1 [본문] · 배수 [카드 산술] | 둥근 구멍 · 탄성
- [m] sammis1986_brittle_porous_solids_compression_crack_growth_from_pores (Sammis · Ashby 1986, Acta Metall. 34, 511–526) | 기공을 따로 그리는 모델에는 치밀체의 인성, 펠릿을 한 덩어리로 보는 모델에는 다공체의 인성을 넣는다 | R7 · 카드 §10-2 | [카드 해석] | 두 번 세기를 막는 규칙

## n — 논문 에이전트 후보
- [n] M. F. Ashby and S. D. Hallam, Acta metall. 34, 497 (1986). | 짝 논문: 작은 균열에서 자라는 균열 · 판 시험 조건 · 굽힘 실측 (이 논문 p.512 · 516 이 돌림) | papers/ 목록 · Hallam grep 0
- [n] J. N. Goodier, Trans. Am. Soc. Mech. Engrs 55, 39 (1933). | 구 기공 둘레 응력 해의 출처로 든 문헌 (p.518 · 525) — 고른 까닭이 찾던 원전 | papers/ 목록 · Goodier 카드 없음

## 카드 문제
- `cho2026_pore_network_homogeneity_powder_compacted_se_separator.md` 386 줄: 이 논문을 "다공 취성체의 압축 파괴 — 공극 ↔ 균열 기전의 고전 · 카드 없음" 이라 적음 → 설명은 맞고 "카드 없음" 만 낡음.
- `_curation/wishlist.md` 642 줄: "이 원고 공극 ↔ 응력 논리의 원전" → 틀림은 아니나, 응력 해는 Goodier 1933 에서 가져왔고 이 논문의 몫은 거기서 자라는 균열이라고 더 적어 두면 좋다.
