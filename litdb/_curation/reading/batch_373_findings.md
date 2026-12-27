# 배치 373 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-289)

카드 = `khala2023_dry_powder_coating_regime_map_stokes_bond_dem` (원문 = 출판본 PDF 15 쪽 · Fig. 1–23 · Table 1 · 2 · A1 · 식 1–14 · 부르는 보충 그림 없음 · 크롭 58 = 그림 23 + 표 3 + 식 14 + 근거 문단 18 · 판독 원자료 539 행).
서지 = Khala M., Hare C., Karde V., Heng J.Y.Y., *A regime map for dry powder coating: the influence of material properties and process parameters*, Front. Chem. Eng. 5, 1301386 (2023), DOI 10.3389/fceng.2023.1301386.
⚠ 재료 = 유리구 물성 + α-유당 표면 에너지의 mm 구 · 황화물 · 활물질 없음 · 3D · 누르는 단계 없음 · 실험 없음.  쪽 = 인쇄 쪽 (= PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (누르지 않는다).

## c — 항복 · 경도 · 크리프
이 배치에 없음.  입력 영률 0.05 GPa (입자) 만 있다 (Table 1 · 고른 까닭은 적혀 있지 않음).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (JKR 탄성 점착 접촉 · 한계를 말하지 않음).

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
말 없음 (3D 계산).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] khala2023_dry_powder_coating_regime_map_stokes_bond_dem | 압밀 앞 단계 (섞기) 만 다룬다 · 손님이 뭉개져 붙는 코팅은 계산에 없다 (끝까지 구) | 카드 §8 · §10 | [카드 해석] | 우리 SE 코팅은 무른 입자가 눌려 붙는 쪽

## k — DEM 의 한계
- [k] khala2023_dry_powder_coating_regime_map_stokes_bond_dem (Khala 2023, Front. Chem. Eng. 5, 1301386) | 접촉 모델의 한계는 말 없음.  작은 손님의 계산 비용만: *"whilst preventing such small guests that the simulations become prohibitively computationally expensive"* · 모양: *"the validity of the map for highly non-spherical particles remains untested"* | p.3 · p.13 (카드 §10) | [본문] | 입자 수 · 계산 시간은 적혀 있지 않음

## l — 소성변형이 왜 어려운가
이 배치에 없음 (소성 말 없음).

## m — 받아들일 통찰
- [m] 섞은 평균 본드 수를 쓸 때는 항마다의 몫을 함께 적는다 · 흐름 밖: 믹서 DEM 의 축 고르기 · 근거 = 조화평균 본드 수는 주인–주인 항이 99 % 이상이라, 표면 에너지가 하나인 이 설계로는 손님–주인 점착과 주인–주인 점착의 몫을 가를 수 없다 (저자의 풀이 "손님–주인 힘이 약하다" 와 어긋나지는 않음 · 카드 §4-2 · [카드 산술])
- [m] 피복은 넣은 양으로 나누고 (식 3 · 4) 주인마다의 표준편차를 무작위 폭 1/√N 과 견준다 · 흐름 밖: 믹서 판독의 관측량 · 근거 = Fig. 3 의 폭 0.86 ↔ 무작위 0.22 (카드 §9-5 · [판독 · 카드 산술])
- [m] 두 주인에 닿은 손님을 두 번 세면 평균 SACnorm 이 1 을 넘는다 · 단계 0 (세는 법) · 근거 = Fig. 2B 의 1.09 (카드 §8 · [판독 · 카드 해석])
- [m] 영률을 낮추면 떼는 힘 (본드 수) 은 그대로여도 떼는 일은 E^(−2/3) 로 커진다 · 후보 D0 (연화 영률) · 근거 = 식 1 · 6 (카드 §6 · [카드 산술])

## n — 논문 에이전트 후보
- [n] Khala, M. J., Hare, C., Wu, C.-Y., Venugopal, N., Murtagh, M. J., and Freeman, T. (2021). Density and size-induced mixing and segregation in the FT4 powder rheometer: an experimental and numerical investigation. Powder Technol. 390, 126–142. doi:10.1016/j.powtec.2021.05.027 | m · 변형 스토크스 수의 원 정의 (카드 §4-3) | 카드 없음
- [n] Tamadondar, M. R., de Martín, L., Thalberg, K., Björn, I. N., and Rasmuson, A. (2018). The influence of particle interfacial energies and mixing energy on the mixture quality of the dry-coating process. Powder Technol. 338, 313–324. doi:10.1016/j.powtec.2018.07.022 | m · 응집 ÷ 접착 비를 축으로 둔 앞선 지도 | 카드 없음
- [n] Fulchini, F., Zafar, U., Hare, C., Ghadiri, M., Tantawy, H., Ahmadian, H., et al. (2017). Relationship between surface area coverage of flow-aids and flowability of cohesive particles. Powder Technol. 322, 417–427. doi:10.1016/J.POWTEC.2017.09.013 | m · 피복 10–20 % 의 근거 | 카드 없음
- [n] Deng, X., Zheng, K., and Davé, R. N. (2018). Discrete element method based analysis of mixing and collision dynamics in adhesive mixing process. Chem. Eng. Sci. 190, 220–231. doi:10.1016/j.ces.2018.06.043 | m · 점착 혼합의 충돌 DEM | 카드 없음

## 카드 문제
- 고칠 곳 없음 (연 줄에서만 봤다).
- 견줄 때 알 것: `capece2015_…` 의 겉넓이 분율은 밀도를 넣고 (질량 분율 ÷ (밀도 × d32)), 이 논문 Fig. 20B 의 값은 밀도를 뺀 셈과 맞는다.  두 논문의 조화평균 본드 수를 견주려면 규칙과 점착력 식 (돌기 200 nm ↔ 매끈한 구 JKR) 을 먼저 맞춘다.
