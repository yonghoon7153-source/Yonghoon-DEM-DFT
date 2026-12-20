# batch 224 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-21 · N-185)

대상: `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` · N-185 (후보 표 밖 · 1저자 12-18 직접 업로드 A2 · 'dft, dem 잘 분류해서' · SI 누락 보고 요청 · 브리프: 정식본으로 · 프리프린트 차이 · 'less than 3%' 를 문제로) · 본문 7 쪽 + SI 11 쪽 + mmc2 CIF 1 · arXiv:2403.14116v1 대조
서지: Zicun Li, Jianxing Huang, Xinguo Ren, Jinbin Li, Ruijuan Xiao, Hong Li, *Mechanistic insights into temperature effects for ionic conductivity in Li6PS5Cl*, *J. Power Sources* 640 (2025) 236632 · DOI 10.1016/j.jpowsour.2025.236632

이론 계산 논문이다 (DFT 학습 자료 + Deep Potential MD) — DEM · MPM · FEM 0 · 실험 0.  압력 = NpT 0 bar (격자 잡기) 와 정적 DFT 응력 두 점뿐.  PDF 쪽 = 인쇄 쪽 (본문 · SI 모두).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음 (기공 없는 단결정 주기 셀 · 진공 슬랩)

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (DFT 정적 응력 두 점 23.54 / 9.60 kBar (10.130 / 10.230 Å) 이 함의하는 체적 계수 ≈47 GPa [카드 산술 · 원자 이완 없는 응력으로 보임 · 카드 §3c · §10-5] — 항복 · 경도 없음)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 경고·증거

이 배치에 없음 (3D 셀 · 슬랩. 다만 슬랩은 z 이동이 막힌 계인데 D = MSD/(2dΔt) 에 d = 3 을 그대로 썼는지 [미확인] — 카드 §8c)

## h — DEM → FE · MPM 넘김 선례

이 배치에 없음

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [j] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | 격자 1 % (10.130 ↔ 10.230 Å) 가 정적 DFT 응력 1.39 GPa 차 — 우리 압밀 300 MPa 의 ≈5 배 · 저자의 '응력 조절로 저온 σ 를 바꾼다' 제안을 펠릿 압력으로 옮기면 크기가 안 맞음 | 카드 §11-1 / p3 · `txt_p3_stress_23p54_9p60_kbar.png` | [인쇄] · [카드 산술] | 원자 이완 · 부호 규약 [미확인] · 질서 셀
- [j] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | 저자 한계: *"the bond breaking is not sufficiently considered in current surface model because it is simplified by cutting between the Li layer and the PS4 layer without breaking any P-S bond. The bonding and merging of different surfaces to form interface are still complex processes that need to investigate in the future work."* — 입자 접촉면 · 입계는 다루지 않음 | 카드 §0 · §11-1 / p5 · `txt_p5_bond_breaking_caveat.png` | [인쇄] | 진공 자유 표면만

## k — DEM의 한계

- [k] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` (Li et al., 2025, *J. Power Sources*) | **말 없음** (DEM 을 쓰지 않는다) | — | [인쇄] | —

## l — 소성변형이 왜 어려운가

- [l] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` (Li et al., 2025, *J. Power Sources*) | **말 없음** (소성 · 전위 계산 없음) | — | [인쇄] | —

## m — 받아들일 통찰

- [m] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | **MLIP 로 NpT 열팽창을 넣기 전에 0 응력 격자를 DFT 와 대조하라** — 이 논문 MLIP 100 K 격자 10.04 Å [판독 `Fig. S4`] 가 자기 DFT 0 응력 ≈10.30 Å [카드 산술: 23.54 · 9.60 kBar 선형 내삽 · EOS 판독 10.18–10.34] 보다 2.5 % 작아, '저온 격자 수축 → D ↓' 효과의 크기가 퍼텐셜 압력 오차일 수 있음 (비리얼 RMSE 미보고) | 흐름 밖: 우리 MLIP-MD 열팽창 · 셀 크기 규약 / 카드 §10-5 · §14-1 · p3 · SI `Fig. S1b` · `Fig. S4` | [인쇄] · [판독] · [카드 산술] | 판정은 못 함 (원문에 비리얼 없음)
- [m] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | **보고 D · MSD 그림 · σ 를 한 줄로 교차 검산** — `Fig. 2` MSD 기울기 D 가 `Fig. 1` 같은 계 D 의 1/10–1/13 · σ₃₀₀ 인쇄값 (2.20×10⁻³ · 2.16×10⁻⁴ S/cm) 이 자기 Arrhenius 직선 + Nernst–Einstein 로 재현 안 됨 (8.9×10⁻⁵ · 2.5×10⁻⁶) | 흐름 밖: 우리 MLIP-MD 보고 규약 / 카드 §10-2 · §10-7 · `Fig. 1` (p3) · `Fig. 2` (p4) | [판독] · [카드 산술] | 원인 [미확인]
- [m] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | **슬랩 '표면이 빠르다' 는 안쪽 영역 D 가 벌크 모델 D 와 같은지부터** — SI `Table S4` 표면 / 안쪽 비 600 K 1.011 인데 슬랩 전체 ÷ 벌크 모델 5.9 배 (`Fig. 4b`) → 안쪽도 2.7 배 빠름 | 흐름 밖: LPSCl 표면 · 입계 MLIP 계산 점검 / 단계 7 결과 전 대조 / 카드 §10-6 · SI p10 | [인쇄] · [판독 → 카드 산술] | 진공 슬랩 · 질서 셀
- [m] `li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd` | 저온 홉 통계표 꼴 (t_init · N_a · N_t · t_res · `Table 1`) — 우리 '홉 수' 판정축 보고 칸 이름 참고 · 600 K 아래에서 cage 사이 이동 Li 수가 192 에서 2 (400 K) 로 줄어 Arrhenius 맞춤 점이 사건 수 부족 구간에 들어감 | 흐름 밖: 우리 MLIP-MD 보고 규약 / 카드 §3c · `Table 1` (p5) | [인쇄] | 격자 표기 없음 (고정 10.279 로 보임)

## n — 논문 에이전트 후보

- [n] A. Baktash, J.C. Reid, T. Roman, D.J. Searles, "Diffusion of lithium ions in lithium-argyrodite solid-state electrolytes," Npj Comput. Mater. 6 (1) (2020) 162 | 이 논문이 '실험' σ 범위에 넣은 계산 논문 · argyrodite Li 확산 MD 규약 · damore2022 카드도 질서 모델 출처로 가리킴 (L397) | 참고 18 | litdb 카드 없음 (papers/ ls · grep 'Baktash' 확인)
- [n] J. Huang, L. Zhang, H. Wang, J. Zhao, J. Cheng, W. E, "Deep potential generation scheme and simulation protocol for the Li10GeP2S12-type superionic conductors," J. Chem. Phys. 154 (9) (2021) 094703 | 같은 저자 (Huang) 의 황화물 DP-GEN 규약 원전 — 이 논문 방법의 바탕 · 우리 MLIP 학습 · 검증 규약 대조 (m) | 참고 22 | 카드 없음
- [n] S.-T. Kong, H.-J. Deiseroth, C. Reiner, Ö. Gün, E. Neumann, C. Ritter, D. Zahn, "Lithium argyrodites with phosphorus and arsenic: order and disorder of lithium atoms, crystal chemistry, and phase transitions," Chem. Eur. J. 16 (7) (2010) 2198–2206 | argyrodite 상전이 · Li 무질서 — 이 논문 '꺾임은 상전이가 아니다' 판정의 원전 · 저온 격자 실험 값 | 참고 48 | 카드 없음
- [n] C. Yu, L. van Eijck, S. Ganapathy, M. Wagemaker, "Synthesis, structure and electrochemical performance of the argyrodite Li6PS5Cl solid electrolyte for Li-ion solid state batteries," Electrochim. Acta 215 (2016) 93–99 | 이 논문 '실험 σ 범위' 의 실험 원전 하나 · LPSCl 합성 · 구조 | 참고 47 | 카드 없음
- [n] T.W. Heo, A. Grieder, B. Wang, M. Wood, T. Hsu, S.A. Akhade, L.F. Wan, L.-Q. Chen, N. Adelstein, B.C. Wood, "Microstructural impacts on ionic conductivity of oxide solid electrolytes from a combined atomistic-mesoscale approach," Npj Comput. Mater. 7 (1) (2021) 214 | 원자 → 중규모 (상장) 로 미세구조 (입계) 수송을 잇는 선례 — 우리 단계 7 수송 계산과 같은 축 (산화물) | 참고 17 | 카드 없음

## 카드 문제

없음 — 원문 쪽 어긋남 ('less than 3%' ↔ +5.07 % · σ₃₀₀ 재현 안 됨 · 실험 범위에 계산 논문 · 'Ea 를 400 K 로 외삽' 표현 · MLIP 격자 < 자기 DFT 0 응력 · 표면 효과 국한 안 됨 · Fig. 2 ↔ Fig. 1 10 배 · Fig. 5 판독 · 축 오기 · 질서 셀 · '꺾임은 격자뿐' 단정 · NpT 1 ↔ 2 ns · ±5 % ↔ 0.9–1.1 · (100) ↔ (001) · iter-22 · S6 10.270 ↔ 10.279 · S7 음의 시간 · SI 빨간 수정 글씨 · 검증 범위) 은 카드 §10 에 적었다. SI 누락 없음 (Table S3 에 1000 K 슬랩 셀 행만 없음).
