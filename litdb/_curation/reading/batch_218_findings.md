# batch 218 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-179)

대상: `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` · N-179 (후보 표 밖 · 1저자 12-18 둘째 묶음 4 번 B4 직접 업로드 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청 · wishlist 12 행 · fitzhugh2021 · wang2022 카드의 '원전 찾기') · 본문 11 쪽 + SI 24 쪽
서지: Fan Wu, William Fitzhugh, Luhan Ye, Jiaxu Ning, Xin Li, *Advanced sulfide solid electrolyte by core-shell structural design*, *Nat. Commun.* **9**, 4037 (2018) · DOI 10.1038/s41467-018-06123-2

SE · DFT 축 논문이다 — 실험 (합성 · CV · 전지) + DFT 구속 열역학. DEM · MPM · FEM 0 (입자 집단 · 압착 · 접촉 없음 · '셸' 은 한 입자의 껍질). 본문 쪽 = 인쇄 쪽 · SI 는 인쇄 번호가 없어 PDF 쪽.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (펠릿 0.6 ton / 0.316 cm² ≈ 186 MPa [카드 산술] 한 조건 · 밀도 · 기공 숫자 0 — 카드 §3-4)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (탄성 숫자는 a-Si 쌍축 탄성률 ~140 · 셸 ~75 · 코어 20–30 GPa 의 인용 · 추정뿐 · p.8 — 측정 아님)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음 (LTO 복합양극 전지는 있으나 가압 · 기공 숫자 0)

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | σ 는 1 MPa 한 압력에서만 · 저자: '더 높은 압력이면 더 높은 σ (ref 27) — 우리는 걸지 않았다' → 적층압-σ 곡선 0 (doux2020 · wishlist 의 인용 기대와 다름) | p.5–6 · SI Fig. 10 캡션 · `txt_p6_pressure_not_applied.png` · `txt_SIp11_impedance_1MPa.png` | [인쇄] | 같은 조성 25 mS cm⁻¹ (ref 13) 의 1/8 [카드 산술]
- [j] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 외부 압력을 건 계산은 LGPS 0 · 1 · 10 · 20 GPa 만 (GPa 범위 · 전지 적층압 MPa 범위와 3 자리 차) | SI Fig. 15–16 · SI 표 2 | [인쇄] | 10 GPa 캡션 값 ↔ 그림 어긋남 (카드 §11 ②)

## k — DEM의 한계

- [k] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` (Wu et al., 2018, *Nat. Commun.*) | **말 없음** (DEM 을 쓰지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가

- [l] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` (Wu et al., 2018, *Nat. Commun.*) | **말 없음** (소성 · 항복 다루지 않음 · 셸은 탄성으로만) | — | — | —

## m — 받아들일 통찰

- [m] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 구속 ESW 판정 꼴의 첫 원전 = 이 논문 식 (1) ε_RXN · 식 (9) \|Δφ\|/V > K_eff ε_RXN (양변 × V = 우리 `constrained_esw.py` 의 '구동력 + K_eff ΔV' [카드 산술]) → 방법 문장 원전 표기를 Wu 2018 + Gil-González 2022 로 (값은 안 옮김) | p.2 · p.7 · SI p.23–24 · `eq_1.png` · `eq_9.png` · `eq_S18.png` | [인쇄] · [카드 산술] | 우리 주석은 'Fitzhugh Eq.1' — tools/ 고침은 1저자 결정
- [m] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 'K_eff ≈ 20 GPa' 는 이 논문에 없다 — GPa 값 전수 140 · 75 · 20–30 (탄성률) · β_shell 3×10⁻² · 10⁻¹ GPa⁻¹ → K_eff ≤ 33 · ≤ 10 GPa 상한뿐 (β_SE 값 없음) | p.8 · p.9 · Fig. 6b · `txt_p8_amorphous_si_beta_shell.png` | [인쇄] · [카드 산술] | wang2022 의 'ref 13' 인용은 뒷받침 안 됨
- [m] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 포장 효율 η (식 (10)) 는 우리 쪽에 없는 민감도 축 — η 75 % 면 창이 5 V 까지 열림 | p.7 · Fig. 6c · `eq_10.png` | [인쇄] · [판독] | 우리는 η = 1 꼴 [추정] · 위치만
- [m] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 산화 시작 (onset) 은 7 조 모두 ≈ 3.1 V 로 같고 차이는 분해 전류 크기 (적분 0.25–188 VA g⁻¹) → onset 하나로 순위 매기면 놓치는 차이가 있다 | Fig. 3f · SI 표 1 · p.5 | [인쇄] | 계가 다름 (LSPS-Cl ↔ argyrodite) · 우리 값 안 섞음
- [m] `wu2018_core_shell_lsps_cl_mechanical_constriction_esw` | 원문 '계산 창 0.7–3.1 V (β_shell 3×10⁻²)' 의 아래 가장자리는 그림상 ≈ 0.2–0.3 V → 실험 창과 같은 숫자를 계산이 재현했다고 인용하지 않는다 | p.8 · Fig. 6b · `fig_6.png` | [판독] | 300 dpi 두 번 읽음

## n — 논문 에이전트 후보

- [n] W. Fitzhugh, L. Ye, X. Li, *J. Mater. Chem. A* 7, 23604 (2019) | 구속 앙상블 벌크판 — ε_RXN 의 Li · 휘발 산물 부피 회계 원전 후보 | fitzhugh2021 ref 11 | litdb 카드 없음
- [n] W. Fitzhugh, F. Wu, L. Ye, H. Su, X. Li, *Small* 15, 1901470 (2019) | 같은 그룹 LGPS 계 구속 | fitzhugh2021 ref 13 | 카드 없음
- [n] R. Xu *et al.*, *Chem. Eur. J.* 23, 13950 (2017) | 같은 조성 · '고압이면 σ 더 높음' 근거 (적층압-σ 질문 a · j) | 참고 27 | 카드 없음 (litdb `xu2017_*` 는 다른 논문)
- [n] F. Han, Y. Zhu, X. He, Y. Mo, C. Wang, *Adv. Energy Mater.* 6, 1501590 (2016) | LGPS 창 실측 | 참고 24 | 카드 없음
- [n] Y. Mo, S. P. Ong, G. Ceder, *Chem. Mater.* 24, 15 (2012) | LGPS 제일원리 | 참고 25 | 카드 없음
- [n] S. P. Ong, L. Wang, B. Kang, G. Ceder, *Chem. Mater.* 20, 1798 (2008) | Li 열린계 상도 방법 | 참고 38 | 카드 없음
- [n] M. de Jong *et al.*, *Sci. Data* 2, 150009 (2015) | MP 탄성 자료 (쌍축 탄성률 근거) | 참고 40 | 카드 없음

## 카드 문제

다른 카드가 이 논문에 돌린 것을 원문으로 확인했다 (남의 카드는 고치지 않음 · 이 카드 §8-3 에 적음):
- `wang2022_two_parameter_space_dendrite_constriction` — '황화물 K_eff^max ≈ 20 GPa (refs 7 · 8 · 10 · 13)' → ❌ 이 논문 (ref 13) 에 그 값 없음 · 가까운 문장은 '셸 탄성률이 코어와 같아도 (20–30 GPa)' (탄성률).
- `fitzhugh2021_sei_design_constrained_ensemble` — 부피 회계 원전 후보 → 🟡 ε_RXN 식은 있음 · Li · 휘발 산물 회계 없음 → [추정] 유지.
- `fitzhugh2021_sei_design_constrained_ensemble` 321 행 — '결정 LSPS (ref 12 = 이 논문) K_eff 상한 15–20 GPa 쯤' → ❌ 이 논문에 그 값 없음 (β_shell 3×10⁻² → ≤ 33 GPa 상한 [카드 산술] 이 가장 가까움).
- `doux2020_pressure_effects_sulfide_se_jmca` — '적층압 σ 효과' 근거 → 🟡 1 MPa 한 점 · 효과 측정 0.
- `kato2016_high_power_assb_lsipscl_superionic` — 같은 조성 25 mS cm⁻¹ ↔ 이 논문 3.1 mS cm⁻¹ (1/8 · 원문은 따지지 않음).
원문 쪽 어긋남 (Fig. 6b 아래 가장자리 · SI Fig. 15 캡션 10 GPa · Fig. 3 축 · 캡션 순서 · Fig. 4a 캡션 · 코어 Si '<10' ↔ 그림 12–17 at% · Young 률 ↔ 쌍축 탄성률 · SI 상호 참조 3 · SI 식 번호 건너뜀) 은 카드 §11 에 적었다. SI 누락 없음 (본문이 부르는 SI 항목 전부 있음).
