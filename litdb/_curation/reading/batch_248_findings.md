# batch 248 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · 후보 표 N-190)

대상: `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` · N-190 (1저자 12-18 업로드 C2 · 파일 이름 'C1.' 이지만 지난주 C1 과 다른 논문 · 정식본으로 카드 · 프리프린트 차이 · DaRUS 자료 상태 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 정식본 24 쪽 · SI 없음
서지: Yongliang Ou, Yuji Ikeda, Lena Scholz, Sergiy Divinski, Felix Fritzen, Blazej Grabowski, *Atomistic modeling of bulk and grain boundary diffusion in solid electrolyte Li6PS5Cl using machine-learning interatomic potentials*, *Phys. Rev. Materials* 8, 115407 (2024) · DOI 10.1103/PhysRevMaterials.8.115407

DFT → MTP MLIP → MD 확산 논문이다 — DEM · MPM · FEM 역학 계산 0 · 압력 0 · 실험 0 (문헌 소환만).  쪽 = 인쇄 쪽 (PDF 1:1).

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

이 배치에 없음 (원자 규모 3D 주기 셀)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음 (원자 → 연속체 넘김은 Wiener 경계 해석식뿐 · 저자가 다음 연구로 미룸 p.17 — 후속 = `ou2026_microstructural_multiscale_fast_ion_transport`)

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `ou2024_…` (Ou · Ikeda · … · Grabowski 2024 PRM) | 저자가 남긴 일: 미세구조를 명시한 연속체 계산 · 전위 · 미세 기공 · 압력이 입계 확산에 주는 효과 ("the effect of pressure on GB diffusivity [96]") — 계산 0 | p.17 | [인쇄] | 압력 효과는 목록만 (값 0)

## k — DEM의 한계

이 배치에 없음 (DEM 0)

## l — 소성변형이 왜 어려운가

이 배치에 없음

## m — 받아들일 통찰

- [m] `ou2024_…` | 확산계수는 온도마다 MSD 지수 α (3–5 ns 창 · 0.9–1.1) 로 정상 확산을 먼저 판정하고, 그 밖 온도는 D 를 내지 않으며 300 K 값은 외삽이라고 적는다 — 흐름 밖: 우리 MLIP-MD 확산 보고 규약 (단 고정 문턱의 거짓 탈락 주의) | p.4 · p.14 · Fig. 10b | `txt_p4_msd_window_alpha.png` · `txt_p14_normal_diffusion_T.png`
- [m] `ou2024_…` | MLIP 크기 (MTP 레벨) 를 RMSE 가 아니라 목표량 (D) 의 표준편차로 고르고, 원천을 시간 (A) · 모델 변수 (B) · 학습 셋 (C) 로 나눈다 — 흐름 밖: 우리 MLIP 미세조정 · 모델 선택 | p.6 · Fig. 4 | [인쇄 · 판독]
- [m] `ou2024_…` | 입계 D 는 GB 영역 MSD 대신 쌍결정 셀 전체 D_eff 를 Hart 식으로 분해하고, GB 폭 δ 민감도 그림을 같이 낸다 — 흐름 밖: GB 축 (§J-19) 계산을 하게 되면 | 식 5–7 · Fig. 12 | [인쇄]
- [m] `ou2024_…` | Wiener 경계는 성분 D 비 < 10² 에서만 유효 (Chen–Schuh) — 단계 7: 다상 수송을 산술 · 조화 평균으로 묶을 때 적용 범위 점검 | p.20 · `txt_p20_wiener_low_contrast.png` | [인쇄] · 이 논문 Fig. 13b 는 조건 밖 (184)

## n — 논문 에이전트 후보

- [n] M. Sadowski and K. Albe, Grain boundary transport in the argyrodite-type Li6PS5Br solid electrolyte: Influence of misorientation and anion disorder on Li ion mobility, Adv. Mater. Inter. 2400423 (2024) | GB 축 · Li₆PS₅Br GB AIMD 독립 근거 (m · J-19) | 참고 [13] | litdb 카드 없음 (sadowski · ls/grep 0)
- [n] J. Lee, S. Ju, S. Hwang, J. You, J. Jung, Y. Kang, and S. Han, Disorder-dependent Li diffusion in Li6PS5Cl investigated by machine-learning potential, ACS Appl. Mater. Interfaces 16, 46442 (2024) | 무질서 비율별 MLIP 확산 — 이 논문이 50 % 하나만 한 빈칸 | 참고 [15] · 표 I | 카드 없음
- [n] R. Schlenker et al., Structure and diffusion pathways in Li6PS5Cl argyrodite from neutron diffraction, pair-distribution function analysis, and NMR, Chem. Mater. 32, 8420 (2020) | Λ_Cl 원전 실험 · 입도 < 1.5 µm | 참고 [8] · Table VI | 카드 없음
- [n] Y. Chen and C. A. Schuh, Diffusion on grain boundary networks: Percolation theory and effective medium approximations, Acta Mater. 54, 4709 (2006) | 단계 7 다상 수송 근사 (Wiener 저대비 조건) 원전 | 참고 [92] | 카드 없음

## 카드 문제

- `ou2026_microstructural_multiscale_fast_ion_transport` L55 · L273 · L334 · L790 — "GB 폭 2.5 nm (ref 22 승계)" 는 이 논문 값이 아니다 (GB 마다 16.7 · 28.8 · 26.5 Å · 가우스 6σ). 어닐-퀜치 · 무질서 생성 · Λ_Cl 승계는 맞음. 남의 카드라 고치지 않음.
- `ou2026_microstructural_multiscale_fast_ion_transport` L660 · L709 · L1118 — 'Λ_Cl 원래 유도 미확인' 은 이 카드로 풀림 (Table VI Schlenker 2020 · 298 K · σ 3.4 · D 0.25 → 21.808×10⁻³ Li/Å³ · 재계산 21.80).
- `phuthi2026_mlip_ssb_perspective` L78 '> 5 ns' — 원문은 5 ns. L93 '10 nm · ≈0.28 eV' 의 0.28 은 Σ3(1¯12) · Σ5 두 GB 만 (Σ3(¯111) 360–369 meV).
- `adeli2019_halide_substitution_boosting_argyrodite` L58 은 x = 0 의 4c Cl 61.5 % 를 Kraft 측정값으로 적음 ↔ 이 논문 Table V 주 b 는 Adeli 시료의 무질서로 적음 — 원전 대조 필요 (확인만).
- 원문 쪽 문제 12 건 (DaRUS GB 셀 면내 a 10.246 Å · 초과 부피 기준 · 학습 셋 수 · 참고문헌 [22] ↔ [9] 뒤바뀜 · 'MLIP 연구 없음' ↔ 표 I · 300 K 외삽 표지 · '7 배' · Wiener 조건 · Fig. 4a 단조 · Li 에너지 단위 · 맞춤 가중치 · 사전학습 횟수) 은 카드 §10 에 적었다. SI 누락 없음.
