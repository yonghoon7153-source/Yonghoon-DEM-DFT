# 배치 379 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-295)

카드 = `baranowski2016_li3ps4_nanoindentation_ultrasonic_modulus_porous_pellet` (원문 = 본문 7 쪽 · SI 7 쪽 · Fig. 1–6 · S1–S7 · Table 1 · S1 · 식 (1)–(6) · (S1)–(S4) · 참고문헌 28 · 크롭 43 · 판독 원자료 `digitized.csv`).
서지 (k · l 인용용) = Baranowski L. L., Heveran C. M., Ferguson V. L., Stoldt C. R., ACS Appl. Mater. Interfaces 8, 29573–29579 (2016), *Multi-Scale Mechanical Behavior of the Li3PS4 Solid-Phase Electrolyte*, DOI 10.1021/acsami.6b06612.
⚠ 재료 = 결정질 β-Li₃PS₄ 냉간 가압 펠릿.  Li₆PS₅Cl 이 아니다.

---

## a — 순수 SE 압력별 기공
- [a] baranowski2016_li3ps4_nanoindentation_ultrasonic_modulus_porous_pellet | 74 · 148 · 296 MPa (1 · 2 · 4 톤 ÷ 지름 13 mm) · 120 초 → 상대밀도 58 · 67 · 80 % (초음파 펠릿 59.1–62.2 · 65.9–67.3 · 83.4–85.3 %) → 기공 42 · 33 · 20 % | p.2 · Table S1 (카드 §3-1) | [본문] · MPa 와 기공은 [카드 산술] | 질량 기준 · 분모 1.87 g/cm³ (결정 구조) · **뺀 뒤 · 다이 밖** · D50 6.4 µm · LPSCl 아님 · 누른 채의 값 없음

## b — 탈압 되돌아옴
- [b] 같은 카드 | 압입을 뺀 뒤 남은 깊이 ÷ 최대 깊이 0.78–0.85 (80 % 펠릿 · 500 nm · 30 초 유지 · 곡선 넷) · 0.70–0.73 (초록 그림의 곡선 하나 · 시료 설명 없음) | Fig. 3b · 초록 그림 (카드 §4-B) | [판독] · [카드 산술] | 입자 규모의 압입 · 펠릿의 되돌아옴 아님 · 제하의 끝점을 어디로 잡느냐로 0.03–0.05 가 갈림

## c — 항복 · 경도 · 크리프
- [c] 같은 카드 | 압입 영률 4.53 ± 1.20 · 8.74 ± 1.56 · 12.07 ± 2.36 GPa (58 · 67 · 80 %) · 초음파 체적탄성률 3.49 ± 0.63 · 5.01 ± 0.06 · 9.80 ± 0.61 GPa = 영률 4.40 · 6.31 · 12.35 | Table 1 (카드 §4-A) | [본문] · 영률 환산은 [카드 산술] | ν 0.29 는 계산값 · 횡파를 재지 않음 · 초록의 "bulk 10–12" 는 두 양을 이은 범위로 읽힘 (저자는 유래를 적지 않음)
- [c] 같은 카드 | 경도 · 항복 **원문에 없음** · Oliver–Pharr 로 어림하면 봉우리 힘 기준 0.32–0.55 · 유지 끝 0.25–0.42 GPa (Fig. 3b) | 카드 §4-D | [카드 산술] | 이상 Berkovich 넓이 · 기공 20 % 급 펠릿 · 인용값 아님
- [c] 같은 카드 | 깊이 500 nm 를 묶고 30 초에 누르는 힘 −18 · −27 · −22 · −24 % | Fig. 3b (카드 §4-C) | [판독] | 하나는 끝이 가려져 어림 · 광유가 빠지는 몫과 가르지 못함 · 응력 지수로 바꾸면 ≈16–26 [카드 산술 · 전제 미확인]
- [c] 같은 카드 | EEPA λp 0.70 의 출처로 인용되지만 원문에 그 수도 정의도 없음 · 0.70 을 주는 셈이 적어도 넷 (초록 그림의 깊이비 · Fig. 3b 깊이비의 1.5 제곱 · 1.5 제곱 강성의 1 − k₁/k₂ · 부하 끝과 제하 처음 기울기의 비) 이라 고르지 않음 · 깊이비 0.70 은 끝점이 기준선일 때, LPSCl 0.642 와 같은 1 % 규칙이면 0.73 | 카드 §4-B | [카드 산술] | 인용한 논문 둘이 계산법을 적지 않음

## d — 단단한 입자의 하중 몫
- 이 배치에 없음.

## e — 점접촉 법칙의 한계와 대안
- [e] 같은 카드 | EEPA (지수 1.5) 의 남은 겹침 비 = λp^(2/3) 라 깊이비 0.70 을 λp 로 그대로 넣으면 0.79 가 남음 · 재현하려면 0.59 | 카드 §4-B | [카드 산술] | 정의는 `yano2024_…` 식 (4) · (6)

## f — MPM 접촉 · 해상도
- 이 배치에 없음.

## g — 2D → 3D
- 이 배치에 없음.

## h — DEM → FE · MPM
- 이 배치에 없음.

## i — 복합 양극 압력별 기공
- 이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] 같은 카드 | 표면 균열은 냉간 가압 때문이고 다른 치밀화 방법으로 피할 수 있을지 모른다 · 파괴 인성과 피로는 앞으로의 일 | p.6 | [본문] | —

## k — DEM 의 한계
- [k] 같은 카드 (Baranowski 외, ACS Appl. Mater. Interfaces 2016) | 말 없음 (DEM 을 다루지 않음) | 전문 | [본문] | —

## l — 소성변형이 왜 어려운가
- [l] 같은 카드 (Baranowski 외, ACS Appl. Mater. Interfaces 8, 29573, 2016) | 어려움을 말하지 않음.  재료가 *"a nonlinear response (e.g., plastic deformation and visco/poro-elasticity)"* 를 보인다는 문장뿐 | p.3 | [본문] | 계산 · 우회 · 맞춘 값 없음

## m — 받아들일 통찰
- [m] 같은 카드 | 압입 곡선을 접촉 이력 입력으로 옮길 때는 제하 끝점의 정의 (힘 0 · 기준선 · 봉우리의 1 %) 를 적고 여러 곡선의 폭을 함께 적는다 | U3 · 단계 0 | 끝점과 곡선 선택만으로 0.70–0.85 (카드 §4-B)
- [m] 같은 카드 | 문헌의 "모듈러스" 를 받을 때 영률인지 체적탄성률인지 식까지 확인한다 (이 논문은 한 축에 둘을 찍었다) | 흐름 밖: 문헌 물성 표 | Table 1 · Fig. 5b (카드 §4-A)
- [m] 같은 카드 | 깊이 유지 압입은 변위를 묶은 이완 자료를 덤으로 준다 → LPSCl 압입을 하면 하중 유지와 깊이 유지를 둘 다 넣는다 | 유지 시험의 설계 | Fig. 3b (카드 §4-C)

## n — 논문 에이전트 후보
- [n] Homma, K.; Yonemura, M.; Kobayashi, T.; Nagao, M.; Hirayama, M.; Kanno, R. Crystal Structure and Phase Transitions of the Lithium Ion Conductor Li3PS4. Solid State Ionics 2011, 182, 53−58. (원문 ref 17) | a · 진밀도 1.87 의 원전 | papers/ 에 카드 없음
- [n] Liu, Z.; Fu, W.; Payzant, E. A.; Yu, X.; Wu, Z.; Dudney, N. J.; Kiggans, J.; Hong, K.; Rondinone, A. J.; Liang, C. Anomalous High Ionic Conductivity of Nanoporous β-Li3PS4. J. Am. Chem. Soc. 2013, 135, 975−978. (ref 3) | a · 가루가 처음부터 잔알인지 | 카드 없음
- [n] Phani, K.; Niyogi, S. K. Elastic Modulus-Porosity Relationship for Si3N4. J. Mater. Sci. Lett. 1987, 6, 511−515. (ref 23) | c · 기공 보정 식의 원전 | 카드 없음

## 카드 문제
- `song2025_porous_argyrodite_modulus_fracture_toughness` L87 | 영률 열의 초음파 3.49 / 5.01 / 9.80 은 체적탄성률이다 (영률 4.40 / 6.31 / 12.35).
- `kim2025_halogen_rich_argyrodite_42_compositions_elastic_modulus_map` L267 | 같은 값을 E 로 옮김 · 실제 상대밀도는 60.2 · 66.8 · 84.2 % 라 밀도 1 %p 마다의 기울기가 달라진다.
- `choi2018_fibsem_3d_composite_cathode_microstructure_tpb_pore_decomposition` L143 · L335 | "B ≈20 GPa" 는 이 논문의 값이 아니라 이 논문이 인용한 Sakuda 의 값이다.
- `tian2019_se_electronic_mechanical_descriptors_dendrite` L112 · L1075 | G 6 은 영률을 체적탄성률로 보고 바꾼 위 끝으로 읽힌다 (고치면 4.7–4.8 GPa).
