# batch 217 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-178)

대상: `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` · N-178 (후보 표 밖 · 1저자 12-18 둘째 묶음 3 번 B3 직접 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청 · wishlist L18) · 본문 4 쪽 · SI 없음
서지: Atsushi Sakuda, Akitoshi Hayashi, Yorinobu Takigawa, Kenji Higashi, Masahiro Tatsumisago, *Evaluation of elastic modulus of Li₂S–P₂S₅ glassy solid electrolyte by ultrasonic sound velocity measurement and compression test*, *J. Ceram. Soc. Jpn.* 121 [11], 946–949 (2013) · DOI 10.2109/jcersj2.121.946

실험 논문이다 — DEM · MPM · FEM 역학 계산 0 · DFT 0. 쪽은 인쇄 쪽 (p.946–949 = PDF 1–4 쪽).

## a — 순수 SE의 압력별 기공 곡선

- [a] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 75Li₂S·25P₂S₅ 유리 상온 180 / 360 MPa ρ 1.45 / 1.68 g cm⁻³ · 80Li₂S 상온 360 / 540 MPa 1.66 / 1.73 · 열간 (100–190 °C · 360 MPa) 1.86–1.89 · 상대 밀도 (분모 = 같은 조성 열간 ρ) 77.1 · 89.4 · 89.7 · 93.5 % | 표 1 p.947 · `tab_1.png` · `txt_p2_results_ranges_densities.png` | [인쇄] · 상대 밀도 [카드 산술] | 압력 점 둘 (곡선 아님) · 기하 밀도 · 분모가 진밀도 아님 · 유리 LPS (LPSCl 아님)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 (탈압 · 두께 되돌아옴 측정 0 · 압축 곡선도 부하만 — 카드 §4)

## c — 항복·경도·크리프와 환산

- [c] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 초음파 E · G · ν 표 (Li₂S–P₂S₅ 12 행 · E 8.8–25 · G 3.4–9.5 GPa · ν 0.27–0.33) · 식 G = ρV_S² · ν · E = 2G(1+ν) · 재계산으로 K 6.8–21.5 · M 11.4–34.2 GPa | 표 1 · 식 p.947 · `eq_01_03_ultrasonic_g_nu_e.png` | [인쇄] · K · M [카드 산술] | 항복 · 경도 · 크리프 값 0 · 동적 탄성
- [c] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 75Li₂S 열간 막대 압축: 130 MPa 아래 직선 기울기 ≈17 GPa (판독 17.8) · 130–200 MPa 15.0 GPa · 파괴 ≈178 MPa · *"small degree of plastic deformation occurs before fracture"* | p.948 · 그림 2 · `txt_p3_compression_test.png` | [인쇄] · [판독] | 무릎 ≠ 항복 세기 · 변형률 측정법 · 파괴 강도 숫자 [미확인]

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 (닿는 숫자만: 실측 ν 0.3 대 ↔ 우리 MPM ν 0.49 — 카드 §7-2)

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (순수 SE 펠릿만)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 압밀체 E 는 밀도에 따라 2.6 배 (8.8 → 23 GPa) 바뀌지만 압력 점이 180 · 360 · 540 MPa 셋뿐이고 같은 조성 연속 사다리는 75Li₂S 하나 | 표 1 p.947 | [인쇄] | 진밀도 기공률 · 탈압 뒤 측정 아님
- [j] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 저자: 소성 기울기 변화의 원인은 *"Further studies should be needed to clarify the details."* | p.948 · `txt_p3_compression_test.png` | [인쇄] | —

## k — DEM의 한계

- [k] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` (Sakuda et al., 2013, *J. Ceram. Soc. Jpn.*) | **말 없음** (DEM 을 쓰지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가

- [l] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` (Sakuda et al., 2013, *J. Ceram. Soc. Jpn.*) | **말 없음** (계산 없음) · 실험 정성만: 130 MPa 위 기울기 완만 = 작은 소성 · *"would relate to the high mechanical processability"* | p.948 | [인쇄] | —

## m — 받아들일 통찰

- [m] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 'SE E ≈ 20 GPa · ν 0.3' 을 인용할 때 행을 적는다 — 치밀 75Li₂S 23 GPa · ν 0.32 · 상온 360 MPa 15 · 0.30 · Porz 'G 8.3' = 70Li₂S 240 °C 행 · du2022 / famprikis2019 의 '≈20 GPa' 사슬의 끝 = 이 논문 결론 *"about 20 GPa"* | 표 1 p.947 · 결론 p.948 · `txt_p3_conclusion.png` | [인쇄] | 유리 LPS
- [m] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 우리 E_eff 1.35 GPa 연화 비의 분모를 밝힌다 — 23 이면 17.0× · Sci. Rep. 24 면 17.8× · 상온 압밀체 15 면 11.1× · 압밀체도 치밀체의 0.64–0.68 배라 연화는 '기공 때문' 으로 설명 안 됨 | 표 1 · 카드 §7-2 | [카드 산술] · [카드 해석] | —
- [m] `sakuda2013_jcsj_li2s_p2s5_glass_youngs_modulus_ultrasonic_compression` | 같은 시편 동적 (초음파) 23 ↔ 준정적 (압축) ≈17 GPa — 방법이 다른 E 를 한 표에 둘 때 방법 칸을 둔다 | p.948 · 그림 2 | [인쇄] · [판독] | 저자는 '비슷' 이라 함

## n — 논문 에이전트 후보

- [n] H. Kitaura, A. Hayashi, T. Ohtomo, S. Hama, M. Tatsumisago, *J. Mater. Chem.* 21, 118–124 (2011) | 유리 전이 근처 열간 가압으로 치밀 황화물 유리 펠릿 — 이 논문 시편의 원전 | 참고 16 | litdb 카드 없음 (인용만)
- [n] R. K. Sistla, M. Seshasayee, *J. Non-Cryst. Solids* 349, 54–59 (2004) | 용융 급랭 50Li₂S·50P₂S₅ 유리 밀도 (치밀 판정 분모) | 참고 17 | 카드 없음
- [n] A. Makishima, J. D. Mackenzie, *J. Non-Cryst. Solids* 12, 35–45 (1973) | 유리 E 를 결합 해리 에너지 · 충전 밀도로 어림하는 모형 | 참고 21 | 카드 없음 (인용만)
- [n] E. G. Herbert, W. E. Tenhaeff, N. J. Dudney, G. M. Pharr, *Thin Solid Films* 520, 413–418 (2011) | LiPON 박막 나노압입 E · H | 참고 7 | 카드 없음 (인용만)
- [n] I. A. Sokolov et al., *Glass Phys. Chem.* 29, 282–290 (2003) | Li₂O–P₂O₅ 유리 E 50 GPa | 참고 6 | 카드 없음

## 카드 문제

다른 카드의 2 차 인용 넷을 원전으로 확인했다 (남의 카드는 고치지 않음 · 이 카드 §0-2 에 적음):
- `porz2017_li_metal_penetration_inorganic_se` — "LPS G 8.3 GPa [49] · 어느 LPS 인지 원문에 없음" → 풀림: 이 논문 표 1 의 70Li₂S·30P₂S₅ 240 °C · 360 MPa 행 (E 22 · ν 0.31) 한 줄뿐.
- `mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation` · `benhadjali2026_oneway_chemomech_stress_stack_pressure_3d_assb_cathode` — "ν 0.3 (Sakuda JCSJ)" → 일부: 원문은 0.27–0.33 범위 · 0.30 은 75Li₂S 상온 360 MPa 한 행.
- `comparison_vs_ours_DEM.md` BenHadjAli26OW 블록 "SE E 18.5 GPa · ν 0.3 — McGrogan + Sakuda 2013 JCSJ" → 18.5 는 이 논문에 없음 (McGrogan 측정값) · ν 쪽만 이 논문.
- `sakuda2013_sulfide_mechanical_property` (Sci. Rep.) — 75Li₂S·25P₂S₅ 24 GPa ↔ 이 논문 표 1 은 23 (190 °C) · 22 (유리-세라믹) — 다른 논문이라 고치지 않음 · 우리 'real-bulk 22–24' 앵커 범위 안.
원문 쪽 어긋남 (50Li₂S E 인쇄 18 ↔ 재계산 17.5 · 압축 17 ↔ 초음파 23 '비슷' · 초록 '상온 14–17' 은 360 MPa 만 · 열간 '약 200 °C' ↔ 표 100–240 °C) 은 카드 §11 에 적었다. SI 누락 없음 (언급 0).
