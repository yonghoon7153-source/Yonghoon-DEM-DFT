# batch 222 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · 후보 표 N-183)

대상: `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` · N-183 (후보 표 밖 · 1저자 12-18 업로드 C1 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청 · 1저자 읽기 노트 2026-12-15 는 대조 자료로만) · 85 쪽 (본문 p.1–48 · SI p.49–85 같은 파일)
서지: Jaekyun Yoo, Suyeon Ju, *Accelerating Equivariant Interatomic Potentials for Molecular Dynamics through Radial Tabulation and Kernel Fusion*, arXiv:2611.31865v1 [cond-mat.mtrl-sci] (2026-11-24 · 프리프린트 · DOI 없음)

등변 MLIP 를 GPU 에서 빠르게 돌리는 소프트웨어 방법 논문이다 — DFT 계산 0 · 입자 · 접촉 · 압착 · 기공 내용 0 · DEM · MPM · FEM 0. 질문 a–l 대부분은 이 편에 없다. 쪽: 본문 PDF 쪽 = 인쇄 쪽 · SI 인쇄 쪽 = PDF − 48.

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

## g — 2D → 3D 경고·증거

이 배치에 없음

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | 가압 · 탈압과 닿는 것 없음. 원자 수준 압력만: Li₆PS₅Cl 은 목표 온도 1 bar 등방 NPT 200 ps 뒤 부피 고정 (p.17) · 전해질 검증 MD 의 큰 양의 압력 (12,500 · 8400 bar) 은 D3 를 빼고 D3 포함 부피에서 돌린 탓 (SI S3 · p.59) | p.17 · p.59 | [인쇄] | 압착 · 적층압과 무관 (원자 정수압)

## k — DEM의 한계

- [k] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` (Yoo & Ju, 2026, arXiv) | **말 없음** (DEM 을 쓰지 않는다) | — | — | —

## l — 소성변형이 왜 어려운가

- [l] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` (Yoo & Ju, 2026, arXiv) | **말 없음** (입자 역학 없음) | — | — | —

## m — 받아들일 통찰

- [m] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | 계산 백엔드 · 정밀도 · GPU 를 바꿀 때 '같다' 의 판정을 '기존 fp32 자신의 흔들림' (fp64 대비 반올림 · 반복 호출 산포 · 떼어 본 근사 오차 · NVE 표류 · 관측량의 반복 실행 산포) 에 견준다 — 경험적 수용 척도이지 통계 검정이 아님 | §2.4 p.13–14 · `txt_p13_precision_budget.png` · `txt_p14_precision_budget.png` | [인쇄] | 우리 UMA 는 지원 밖 → 규약만 빌림
- [m] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | MD 궤적이 백엔드 사이에서 갈라지는 것 자체는 오류가 아니다 — 같은 백엔드끼리도 RMSD e 배 ≈ 110 fs (7net-nano-5.5 · FlashTP 110 · JET 109 · 혼합 115 fs) → 비교는 궤적이 아니라 관측량의 반복 산포로 | p.20 · SI S3 p.59 | [인쇄] | SevenNet 만 시험
- [m] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | NE 전도도를 낼 때 Haven 1 가정 · MSD 맞춤 창 (14 Å² 지연부터 절반 길이) · 맞춤 창 log–log 기울기 (0.80–0.88) 를 함께 적는 보고 꼴 · 결과가 측정보다 크면 그렇다고 적는다 (σ_NE 6.95 > 측정 2–5 mS/cm) | p.17–18 · p.34 · `txt_p18_ne_haven.png` · `txt_p34_ne_conductivity.png` | [인쇄] | ⛔ 값은 소환값 · 우리 결과 검증에 쓰지 않음 (1저자 읽기 노트와 같음)
- [m] `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` | 등변 GNN 합성곱의 비용 · 메모리 병목은 TP 가 아니라 반경 MLP 다 (7net-0 66,048 대 6848 FMA/간선 · W 3765 MiB @ 5632 원자) — 큰 셀이 GPU 메모리에 막힐 때의 원인 진단에 씀 | p.10–11 · Fig. 2 | [인쇄] | NequIP 계열만

## n — 논문 에이전트 후보

- [n] DP Compress (본문 ref 30 · Lu et al.) | 불변 Deep Potential 표 압축 · fp32 에서 표를 촘촘히 해도 오차가 안 준다는 주장의 원전 (이 논문은 판정 기준 차이로 해석 · p.35) | p.3–4 · p.35 인용 | litdb 카드 없음 (파일 이름 grep)
- [n] DPA4C (본문 ref 31) | 구조와 커널을 함께 설계한 등변 표 방식 | p.4 · p.37 인용 | 카드 없음
- [n] FlashTP (ref 26) · OpenEquivariance (ref 29) | TP 가속기 원전 (SevenNet · NequIP 쪽) | p.3 인용 | 카드 없음
- [n] Li₆PS₅Cl Cl/S 무질서 MD 선행: ref 54 (최대 x ≈ 0.25) · refs 55, 56 (최대 x ≈ 0.5) · 중성자 회절 무질서 ref 50 | Cl/S 무질서와 Li 확산 경향이 문헌 사이에 갈림 (§A 'Cl-rich' 축 위치) | p.34 인용 | 카드 여부 미확인 (번호만 · 저자 grep 안 함)

## 카드 문제

- 원문 안 어긋남 (카드 §10): 메모리비 large '3.7–10.7×' (본문 p.30) ↔ '3.7–11×' (Fig. 4b 반올림) · OAM M 메모리비 8.1× (전체 실행) ↔ 6.8× (단일 호출 · p.30) 는 측정 단위가 다름 · TOC '≥ 704,000 원자' (p.48) 의 모델 · 조건 [미확인] · Ea '0.29(2)' (p.33) ↔ '0.29 ± 0.02' (Table 4) 표기만 다름.
- 점도 비교 조성 어긋남: 계산 용매 EC:EMC 3:7 부피 (EC 36 wt % · SI S5 p.67) ↔ 비교 측정 1 M EC/EMC 3:7 질량 (30 wt %) — 원문은 '비교' 로만 둔다.
- SI 누락 없음 (본문이 부르는 S1–S6 · Table S1–S7 · Fig. S1–S9 · Algorithm S1–S2 전부 같은 PDF p.49–85). 원자료 · 벤치마크 입력 · 스크립트는 '요청 시' (p.38) — 파일 없음 (누락 아님).
- 남의 카드 고칠 것 없음. 이웃 `park2024_sevennet_parallel_gnn_md` 는 SevenNet 원전 (이 논문 SI ref [18]) — 링크만.
