# batch 225 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 키 N-186)

대상: `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` · N-186 (후보 표 밖 · 1저자 12-18 직접 업로드 A3 · 요청 *"dft, dem 잘 분류해서"* · *"sup 같은거 누락됐다 싶으면 얘기해줘"*) · 본문 12 쪽 (그림 1–5 · 표 없음 · Methodology 있음) + SI 15 쪽 (표 S1–S5 · 그림 S1–S14).
서지: Yanhao Deng, Yan Li, Gopalakrishnan Sai Gautam, Bonan Zhu, Zeyu Deng, *Accelerating the discovery of disordered multi-component solid-state electrolytes using machine learning interatomic potentials*, *J. Mater. Chem. A* (2025, Advance Article · 온라인 2025-09-05 · 권 · 쪽 [미확인]). DOI `10.1039/d5ta05321h`.

분류 한 줄: MLIP 방법 (MACE-MP-0a 미세조정 · SCAN 라벨) + MLIP-MD 벌크 수송 (SE · DFT 축) · 실험 · DEM · MPM · FEM 없음 · 압력 · 기공 · 입자 0 건 ⇒ DEM 질문 a–l 은 비거나 '말 없음'.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 — 응력은 MLIP 검증 RMSE (0.3–0.4 meV/Å³ ≈ 0.05–0.06 GPa [카드 산술]) 로만 나오고 기계 물성은 시험하지 않았다 (카드 §10-24).

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음 — 면 투영 D (n = 2 · SI Fig. S11 · Table S5) 는 3D 궤적을 면에 사영한 비교용 양이고 저자도 *"그 면의 경로 전체 확산이 아니다"* 라 적는다 (본문 p.8). 차원 전이 논의 아님.

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 — 압력 · 변형 조건이 원문에 없다 (MD 는 NVT · 훈련 자료의 ±3 % 무작위 변형은 응력 범위를 넓히려는 것).

## k — DEM의 한계를 직접 말했는가

말 없음 — Deng et al., *J. Mater. Chem. A* (2025) (DOI 10.1039/d5ta05321h) · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Deng et al., *J. Mater. Chem. A* (2025) · 입자 · 소성 · 큰 변형을 다루지 않는다. (카드 §11: 이 논문의 "연화" = uMLIP 에너지 면 곡률 과소 (Ea 0.15 eV 낮음) 로, 우리 DEM 18 배 연화와 다른 개념 — 섞지 않는다.)

## m — 받아들일 통찰

- [m] `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` | **흐름 밖: MLIP 미세조정 자료 설계:** 조성마다 배열 열거 → uMLIP E_hull → 볼츠만 가중 (800 K) 으로 고르되 최저 구조 강제 포함 → uMLIP 800 K MD 15 ps 에서 30 장 → ±3 % 무작위 변형 → 상위 범함수 (SCAN) 단일점 · 계마다 약 2500. 왜: 우리 UMA 를 modelc · 도핑 셀에 미세조정할 때 자료 고르는 꼴의 출발점. | 카드 §4 · §8 ① / p.2–3 · Fig. 1 · `txt_p2_boltzmann_selection_800k` · `txt_p3_training_md_800k_30frames_2500_strain_scan` | [인쇄] | 흔드는 MD 가 연화된 PBE 모델이라 장벽 영역이 덜 뽑힐 수 있음 (카드 §10-19) · 능동 단계 없음
- [m] `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` | **흐름 밖: 훈련 크기 수렴을 RMSE 와 물성 둘로 보고:** NaSICON 에서 Ea 는 50 장부터 실험과 0.02 eV 안이었고 RMSE 는 2500 까지 계속 줄었다 — "물성이 수렴하는 크기" 와 "RMSE 가 수렴하는 크기" 가 다르다. 왜: 우리 MLIP 벤치 보고에 Ea · D 수렴 곡선을 함께 싣는 근거. | 카드 §3-1 · §8 ② / Fig. 2b · 2d · SI Table S1 | [인쇄 · 판독] | 검증 RMSE 값이 본문 · 그림 · Table S2 에서 다름 (카드 §10-8)
- [m] `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` | **흐름 밖: MD 붕괴 점검:** 처음부터 학습한 모델은 검증 RMSE 가 미세조정과 크게 다르지 않아도 (LPGSO 0.9 대 0.6 meV/atom) MD 에서 Li–Li 0.7 Å 쌍을 만들었다 → 짧은 고온 MD 의 동종 원자 g(r) 을 판정 항목으로. 왜: RMSE 만으로 MD 안정성을 판정하지 않는 규칙의 실례. | 카드 §3-2 · §8 ③ / SI Table S2 · Fig. S6–S7 · SI p.7–8 | [인쇄 · 판독] | 자료 크기 ≈ 2500 · 한 계 (Li4GeO4 800 K) 사례
- [m] `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` | **결과 전 대조 항목 (고온 순위 외삽):** 800 K σ 순위는 Ea 0.05 eV 차이로 300 K 에서 3.3 배 바뀐다 [카드 산술]. 이 논문의 최고 조성 (0.62 S/cm) 은 2 · 3 등과 7–15 % 차이 · 단일 궤적이고, 300 K 로 외삽하면 표 · 그림 어느 Ea 로도 최고가 아니다 [카드 산술]. 왜: 우리 MLIP-MD 600–1000 K 순위 서술에 외삽 온도 · Ea 차 · 궤적 수를 붙이는 근거 (`HZ-sigma-ratio-non-citable` · `HZ-singleseed-sigma-1p33x` 와 같은 꼴). | 카드 §10-4 · §8 ④ / p.7 · SI Fig. S9 · Table S3 | [판독 · 카드 산술] | 외삽은 논문이 하지 않은 것 (상전이 · 무질서 변화 무시)

## n — 참고문헌 중 원문 확인 후보

- [n] Y. Li, Z. Deng and C. Chen, Chem. Mater., 2024, 36, 7877–7886 (본문 ref 50) | m: 카드 §3-2. LPGSO SCAN 볼록 껍질 · Li₃.₅P₀.₅Ge₀.₅S₂O₂ −182 meV/atom · AIMD 의 원전 — 기준 계 검증이 실제로 무엇과 맞췄는지 확인. | litdb 카드 없음 (`ls papers/li2024*` = inf3 argyrodite 박막만 · "7877" grep 0)
- [n] Z. Deng, T. P. Mishra, E. Mahayoni, Q. Ma, A. J. K. Tieu, O. Guillon, J.-N. Chotard, V. Seznec, A. K. Cheetham, C. Masquelier, G. S. Gautam and P. Canepa, Nat. Commun., 2022, 13, 4470 (본문 ref 44 · SI ref 2) | m: 카드 §3-1. NaSICON 실험 σ 0.14 S/cm · Ea 0.28 eV 와 PO₄/SiO₄ 배열 효과의 원전. | litdb 카드 없음 (`grep -l "4470\|sodium-ion transport properties of mixed polyanion"` = 0)
- [n] D. Park, H. Park, Y. Lee, S.-O. Kim, H.-G. Jung, K. Y. Chung, J. H. Shim and S. Yu, ACS Appl. Mater. Interfaces, 2020, 12, 34806–34814 (본문 ref 82 · SI ref 4) | m: 카드 §10-3 · §10-18. Li₃InCl₆ AIMD Ea 0.20 eV · Li₃MX₆ 경로 둘의 원전 — AIMD 범함수 · 온도 확인. | litdb 카드 없음 (`grep -l "34806\|Lithium Chloride Superionic"` = 0)
- [n] B. Deng, Y. Choi, P. Zhong, J. Riebesell, S. Anand, Z. Li, K. Jun, K. A. Persson and G. Ceder, npj Comput. Mater., 2025, 11, 9 (본문 ref 84) | m: 카드 §7 · §11. uMLIP 계통 연화 (systematic softening) 의 원전 — 우리 UMA 판단 (§J-0b) 의 근거 문헌. | litdb 카드 없음 (문구 "systematic softening" 은 phuthi2026 · zhang2026 카드에 인용만)
- [n] X. Huang, B. Deng, P. Zhong, A. D. Kaplan, K. A. Persson and G. Ceder, Cross-functional transferability in universal machine learning interatomic potentials, arXiv:2504.05565 (2025) (본문 ref 63) | m: 카드 §4 · §8 ①. PBE 사전학습 → 상위 범함수 미세조정의 원전. | litdb 카드 없음 (`grep -l "2504.05565"` = 0)

## 카드 문제

- 원문 문제 (카드 §10 에 24 건): Table S3 Ea ↔ Fig. S9 · S11b (12 중 8 조성 0.02–0.07 eV) · Table S5 ab/ac Ea 이름 뒤바뀜 · Li₃InCl₆ 800 K σ 세 갈래 (본문 0.57 · S9 ≈ 0.49 · S10 ≈ 0.97) · 최고 조성 통계 · 300 K 외삽 순위 · 결론 "한 자릿수 낮다" ↔ 결과 "같은 자릿수" · "Pmn2₁" 일반화 (계산 없음) · Table S1 캡션 673 K ↔ σ300°C · 검증 RMSE 본문 · 그림 ↔ Table S2 · Li₄GeO₄ 이탈 온도 · 조성 집합에서 x = 0.75 빠짐 · "Table S5" → S3 · Table S4 두 행 (Li₉In₃YBr₆Cl₁₂ · Li₄InY₃Br₂₄ · 격자 복사) · 비용 그림 단위 · 2×2×2 ↔ 4×4×4 · 등치면 Å⁻³ ↔ Å⁻¹ · Fig. 3 그림 안 인용 번호 ≈ 4 밀림 · Fig. 4b 꼭짓점 바탕 · AIMD 검증 길이 · 흔드는 MD 편향 · σ 일치 해석 · 배열 하나 · "각 줄 최고" · "Li/Na-ion" · "polyanion" · 응력 RMSE ≠ 기계 물성.
- 판: 저자 연구실 공개 RSC Advance Article (권 · 쪽 없음) 으로 썼다. 권 · 쪽 판은 받은 자료에 없음.
- SI 누락: 없음 — 본문이 가리키는 Table S1–S5 · Fig. S1–S14 가 다 있다 (p.6 "Table S5" 는 S3 의 오기). 원자료는 Zenodo 15771782 (사용자 메모대로 못 받음).
- 크롭: 도구 크롭 24 (Fig. 1–5 · S1–S14 · Table S1–S5) + 손 크롭 24 (글 20 · 식 4) = 48. 다시 자른 것 9 (Table S1–S5 · Fig. S4 · S8 · S13 · S14). 손 크롭은 문장 경계 밖 글자를 흰색으로 가렸고 전부 열어 봤다 (두 단에 걸친 `txt_p7_best_br3cl3_062_ea_028` 은 위아래로 붙임).
- 카드 쓰는 중 고친 판정: Li₃InCl₆ 800 K σ 를 처음에 S9 에서 ≈ 0.57 로 적었다가, 두 패널을 확대해 다시 읽고 ≈ 0.49 로 고침 (오른 패널의 붉은 점이 Li₃YBr₆ 이었다). 그 결과 본문 0.57 은 어느 그림과도 맞지 않는다는 판정이 됐다 (카드 §10-3).

2 차 인용 대조: 이 논문을 인용하는 기존 카드는 없다 (`grep -rl "d5ta05321h\|LIYBC" papers/` = 이 카드뿐).
