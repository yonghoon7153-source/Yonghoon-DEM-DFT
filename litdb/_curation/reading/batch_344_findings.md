# batch 344 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-24 · N-260)

대상: `thomas2024_li_ag_alloy_phase_stability_bain_burgers_vacancy_diffusion` · N-260 (2026-12-24 · 듀엣2) · 본문 13 쪽 + SI 3 쪽 + SI ZIP (POSCAR 26 + README)
서지: Jeremiah Thomas, Sesha Sai Behara, Anton Van der Ven, *Thermodynamic and Kinetic Properties of the Lithium−Silver System*, *Chem. Mater.* 2024, 36 (18), 8936–8948 · DOI 10.1021/acs.chemmater.4c01903

이론 (DFT + CE-MC + CI-NEB) — Li–Ag 금속 합금 벌크 · DEM 0 · MPM 0 · 실험 0. 쪽 = PDF 쪽 (인쇄 쪽 = 8935 + n).

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음 (기계 물성 값 0 — 변형 경로 에너지 (`Fig. 5`–`Fig. 7`) 는 meV/atom 에너지 면일 뿐 탄성 · 항복 상수가 아님)

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D → 3D 옮김

이 배치에 없음

## h — DEM 에서 FE · MPM 으로 넘긴 선례

이 배치에 없음

## i — 복합 양극 (AM + SE) 의 압력별 기공

이 배치에 없음

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것

이 배치에 없음 (한계는 진동 자유 에너지 · KMC · 실험 대조 · 표면 / 계면 부재 — 카드 §4e · §10)

## k — DEM 의 한계

- [k] `thomas2024_li_ag_alloy_phase_stability_bain_burgers_vacancy_diffusion` (Thomas · Behara · Van der Ven 2024 *Chem. Mater.* 36, 8936) | 말 없음 — DEM 을 쓰지 않는다 | — | — | 금속 합금 원자 계산

## l — 소성변형이 왜 어려운가

- [l] `thomas2024_li_ag_alloy_phase_stability_bain_burgers_vacancy_diffusion` (Thomas · Behara · Van der Ven 2024 *Chem. Mater.* 36, 8936) | 입자 소성이 아니라 원자 수준 이야기: Li 쪽 Li–Ag 는 Bain · Burgers 경로가 거의 평평해 (≤ 수 meV/atom) "기계 물성이 온도에 강하게 의존할 것" · "탄성 · 소성 변형 기전에 근본적 함의" (p.2 · p.4 · 결론 p.11) — 값 · 우회 없음 | 카드 §3b · §5.2 · p.2 · p.4 · p.11 | [본문] (값 없음) | Li 금속 · Li 쪽 합금의 원자 기전 — 우리 SE 입자 소성과 다른 축

## m — 받아들일 통찰

- [m] `thomas2024_li_ag_alloy_phase_stability_bain_burgers_vacancy_diffusion` | 무엇: 0 K 에너지 차가 수렴 목표 (1 meV/atom) 와 같은 자릿수인 상 (x = 0.75 의 D0₃ · D0₂₂ · HCP · 2.8 meV/atom) 은 하나만 골라 쓰지 않고 셋을 다 재서 '그 구조에서의 값' 으로 적는다 · 자리: 흐름 밖: Ag–C 층 Li–Ag 합금 계산 (구조 고르기) · 왜: p.4 · `Fig. 2` 삽도 · `Fig. 6` · 카드 §8 ①
- [m] 같은 slug | 무엇: B2 · D0₃ 처럼 부분격자가 나뉜 질서 합금에서는 Li 최근접 홉이 불안정할 수 있어 (제자리로 돌아감) 2 원자 홉 · 2NN 홉 · 다른 원자 (Ag) 의 홉을 같이 열거한다 · 자리: 흐름 밖: 합금 NEB 설계 · 왜: p.8–9 · `Fig. 11` · `Fig. 13` · 카드 §5.6 · §5.8
- [m] 같은 slug | 무엇: 장벽은 KRA 하나로 말하지 않고 공공 형성 에너지와 짝으로 (실효 Q ≈ ΔΩ + KRA) 보고한다 — D0₃ Li 의 KRA 0.05 도 Q ≈ 0.36 eV · FCC 속 Li Q ≈ 1.0 eV · 비대칭 홉은 앞뒤 장벽을 따로 적는다 · 자리: 흐름 밖: 확산 계산 보고 꼴 · 왜: 식 (1) · `Fig. 9a` · `Fig. 11a` · 카드 §3e · §3f [카드 산술]
- [m] 같은 slug | 무엇: 볼록 껍질 · 준안정 이완 구조 26 개가 SI ZIP 에 있어 Ag–C 층 계산의 출발 구조 · 격자 대조로 쓸 수 있다 (B2 a 3.173 Å · Ag 원자당 부피 × 1.79 · × 3.77 · × 6.65) · 자리: 흐름 밖: Ag–C 층 계산 셀 준비 · 부피 팽창 어림 · 왜: 카드 §3g · §3h [ZIP]

## n — 논문 에이전트 후보

- [n] Behara, S. S.; Thomas, J.; Van der Ven, A. Fundamental Thermodynamic, Kinetic, and Mechanical Properties of Lithium and Its Alloys. *Chem. Mater.* 2024, 36, 7370−7387. | 왜: Li 와 Li 합금 (B32 · Bain · Burgers) 의 기준값 — 이 논문 ref 32 · 카드 §16 · m 의 '평평한 경로' 를 Li 금속 쪽에서 채움 | litdb 확인: papers/ 에 behara · 7370 · "Lithium and Its Alloys" 없음
- [n] Natarajan, A. R.; der Ven, A. V. Toward an Understanding of Deformation Mechanisms in Metallic Lithium and Sodium from First-Principles. *Chem. Mater.* 2019, 31, 8222−8229. | 왜: Li 의 Bain · Burgers 장벽 ≤ 1–2 meV/atom 원전 (ref 31) — `lu2026_…` · 이 카드가 2 차 인용 | litdb 확인: papers/ 에 natarajan2019 없음
- [n] Corsi, J. S.; Ng, A. K.; Huang, Y.; Detsi, E. Impact of the Gibbs−Thomson Effect on Lithium Solubility in Silver Used as an Alloy Lithium-Ion Battery Anode. *ACS Appl. Energy Mater.* 2022, 5, 4547−4555. | 왜: 'Ag 입자 겉 B2 껍질' 해석의 근거 (ref 74 · 카드 §5.9) — Ag 입자 크기와 Li 고용 (Ag–C 층 Ag 크기 효과) | litdb 확인: papers/ 에 corsi 없음
- [n] Braga, M. H.; Dębski, A.; Terlicka, S.; Gąsior, W.; Góral, A. Experimental and ab initio study of the Ag−Li system for energy storage and high-temperature solders. *J. Alloys Compd.* 2020, 817, 152811. | 왜: 실험 + 계산 Li–Ag 상 (ref 17) — 이 논문 · Xie 2024 와 상 순서 대조 | litdb 확인: papers/ 에 braga 없음

## 카드 문제

- `palmer2026_soft_oxyhalide_garnet_hetero_electrolyte_contact_low_pressure_reservoir_free` 35 · 184 행: Li–Ag 합금 상 이름 'Li₈Ag₃' 를 'Thomas 2024 의 전압과 맞춰' 붙였다고 적는데, Thomas 2024 에는 Li₈Ag₃ 상이 없다 (γ3 = Li₈Ag₅ · 볼록 껍질 · ZIP · `Fig. 8`). 확인됨: Palmer 원문 (SI p.22 · 그림 S21 캡션) 이 Li₈Ag₃ 로 인쇄했고, 그 카드 35 · 184 행은 이제 원문 표기로 적고 원문 오기로 보인다고 표시했다 — 더 할 일 없음.
