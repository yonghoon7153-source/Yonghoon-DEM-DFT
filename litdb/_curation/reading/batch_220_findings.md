# batch 220 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-181)

대상: `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` · N-181 (후보 표 밖 · 1저자 12-18 직접 업로드 · 요청 *"dft, dem 잘 분류해서"* · *"정식본이니까 차이 보고 이걸로 해"*) · 정식본 본문 13 쪽 (그림 1–8 · 표 없음) + SI 30 쪽 (그림 S1–S17 · Additional Notes · Methods) · 수락 원고 35 쪽 (대조용).
서지: Seung-Won Yoo, David O. Scanlon, Hee Jung Park, Yong-Seok Choi, *Resolving conflicting interpretations of ionic conductivity in halogen-doped Li7P3S11 solid electrolytes: atomistic insights from Li and polyhedral dynamics*, *J. Mater. Chem. A* 14 (2026) 18878–18890. DOI `10.1039/d5ta10403c`.

분류 한 줄: DFT + MLIP-MD (SE · DFT 축) · 실험 · DEM · MPM · FEM 없음 · 압력 · 기공 · 입자 · 기계 물성 0 건 ⇒ DEM 질문 a–l 은 비거나 '말 없음'.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 — 압력 · 변형 조건이 원문 전수에 없다 (MD 는 NVT · 격자는 300 K 평형에서 고정).

## k — DEM의 한계를 직접 말했는가

말 없음 — Yoo et al., *J. Mater. Chem. A* 14 (2026) 18878 (DOI 10.1039/d5ta10403c) · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Yoo et al., *J. Mater. Chem. A* 14 (2026) 18878 · 입자 · 소성 · 큰 변형을 다루지 않는다.

## m — 받아들일 통찰

- [m] `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | **결과 전 대조 항목 (아레니우스 라벨 단위):** 그림 속 장벽 라벨에 단위를 붙이고 기울기에서 다시 낸 Ea 와 맞는지 본다. 이 논문은 라벨 (Base 1.06 · Cl 0.51) 이 eV 라면 같은 점의 기울기 Ea (≈ 0.097 eV) 의 ≈ 11 배다 [카드 산술]. 왜: 우리 MD 아레니우스 그림 · 덱에서 같은 실수를 막는다. | 카드 §10-2 / Fig. 3a–b · 4a–b · SI Fig. S16 | [판독, 그림 안 인쇄 라벨 · 카드 산술] | 라벨이 기울기 (kK) 라는 것은 추정 [미확인]
- [m] `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | **결과 전 대조 항목 (Haven 비):** σ 를 D 로 비교할 때 Haven 비 정의 방향 (D_self/D_σ 대 역수) 을 문장에 적고, 결함 종류가 다른 계 사이에서는 H 가 같다고 가정하지 않는다. 이 논문은 C(t) 를 재고도 (X ≈ 2.3–3.0 · LiX ≈ 0.6–0.9 [판독]) "비슷하다" 고 가정했다. 왜: 우리 NE (Haven = 1) 서술의 한계를 명시하는 근거. | 카드 §10-5 / SI p.22–24 · SI Fig. S13 | [인쇄 · 판독] | C(t) 를 H 로 그대로 쓰는 것도 가정 · 우리 값은 싣지 않음 (위치만)
- [m] `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | **결과 전 대조 항목 (셀 조성):** 도핑 셀의 전하 균형을 화학식에서 먼저 셈한다. 이 논문 LiX 셀 Li7.5P3S10.5X0.5 는 화학식당 +1 남는다 [카드 산술]. 왜: 우리 Cl 도핑 · 결함 셀 서술에서 빈자리 · 틈새 · 전자 도핑을 섞지 않는다. | 카드 §10-6 / 본문 Fig. 4 캡션 · SI p.25 | [인쇄 · 카드 산술] | 캡션 화학식 오기 가능성 [미확인]
- [m] `yoo2026_halogen_doped_li7p3s11_mlmd_dopant_migration_polyhedral_dynamics` | **흐름 밖: MD 후처리 꼴:** 다면체 변환 비율 (P–S/P–X 결합으로 PS4 · P2S7 · PS3 · P3S10 분류 · 마지막 5 ps 평균) 과 RDF 첫 골로 정한 결합 끊김 컷오프는 우리 MD 분석에 붙일 수 있는 양식이다 (값이 아니라 꼴). 왜: 음이온 다면체 동역학을 MSD 밖에서 보일 도구. | 카드 §4a · §8 ② / SI p.28 · Fig. 5–6 · SI Fig. S6 | [인쇄] | 컷오프는 원소마다 RDF 에서 다시 정할 것 (이 논문은 3.0 Å 하나)

## n — 참고문헌 중 원문 확인 후보

- [n] B. Zhao, J. Wu, Z. Wang, W. Ma, Y. Shi, Y. Jiang, J. Jiang, X. Liu, Y. Xu, J. Zhang, Electrochim. Acta 390 (2021) 138849 (본문 ref 13 · DOI 는 참고문헌 목록에 없음) | m: 카드 §10-7. X 도핑 모델이 짝지은 실험 자료 (90Li7P3S11–10LiX · Cl · Br 높음) — 조성 · 합성 확인. | litdb 카드 없음 (`zhao2021_hecs_descriptors_argyrodite_activation_energy` 는 다른 논문)
- [n] L. Zhou, X. Wei, J. Zhang, X. Mei, Y. Li, C. Zheng, F. Zhang, A. Wen, B. Wang, ACS Appl. Energy Mater. 8 (2025) 473–482 (본문 ref 16) | m: 카드 §10-7. LiX 도핑 모델이 짝지은 실험 자료 (Li7.3P2.9S10.75X0.3 · I 최고). | litdb 카드 없음
- [n] B. Lee, K. J. Jun, B. Ouyang, G. Ceder, Chem. Mater. 35 (2023) 891–899 (본문 ref 42 · 본문은 "Zhao et al., 42" 로 잘못 가리킴) | m: 카드 §10-13. 본문 p.4 의 빈자리 모델 문장이 실제로 기대는 원전 확인. | litdb 카드 없음
- [n] C. Chen, S. P. Ong, A universal graph deep learning interatomic potential for the periodic table, Nat. Comput. Sci. 2 (2022) 718–728. DOI 10.1038/s43588-022-00349-3 (SI ref 13) | m: 카드 §4. M3GNet 원전 — batch 205 에서도 후보로 올림 · 아직 카드 없음. | litdb 카드 없음

## 카드 문제

- 원문 문제 (카드 §10 에 24 건): 결론 LiX 순서 ↔ 그림 (LiBr ≥ LiI) · 장벽 라벨 단위 (≈ 11 배) · Cl 36.79/36.39 (= LiCl 복사) · NE σ 10³ 배 · Haven 정의 뒤집힘 · S13 캡션 C>1 "anticorrelated" · "H 비슷" 가정 ↔ S13 · LiX 셀 전하 +1 · 농도 4.5 배 · 실험 두 갈래 짝짓기 · 이중 축 (≈ 7 배 확대) · Fig. 2 축 "eV/atom" · 원자 수 ~1000 ↔ 1,476 · hop 정의 두 가지 · Fig. 7e 8 점 등고선 · "Zhao 42" · 단일 궤적 · S16 "AIMD" · Madelung 순서 · S11b 축 P–S · I 도 682 hops · "cation-substituted" · S5 LGPS 캡션 "LPS" · 0.2 eV 문턱 (자기 인용 · /atom 빠짐) · 패널 참조 Fig. 2c,d ↔ (d),(e) · Fig. 3b/4b 순수 점 · S15 축 라벨 없음.
- 판: 정식본으로 썼고 수락 원고와 대조했다 — 숫자 · 그림 값 같음 · 문장 몇 곳 (모델 구성 · /atom · 부속) 다름 (카드 §14a).
- SI 누락: 없음 — 본문이 가리키는 Fig. S1–S17 · Notes · Methods 가 다 있다 (카드 §14).
- 크롭: 도구 그림 크롭 25 (Fig. 1–8 · S1–S17) + 손 크롭 24 (글 20 · 식 4) = 49. 손 크롭은 문장 경계 밖 글자를 흰색으로 가렸고 전부 열어 봤다. fig_S11 은 옆 그림 캡션 꼬리가 들어와 다시 잘랐다.
- 카드 쓰는 중 고친 판정: Fig. 3c–d · 4c–d 의 축은 **왼 축 = 실험 log σ (mS/cm) · 오른 축 = 계산 ln D** (처음 메모는 거꾸로 적었음).
