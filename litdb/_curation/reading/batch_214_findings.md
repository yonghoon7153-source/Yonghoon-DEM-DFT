# batch 214 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · N-175)

대상: `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` · N-175 (후보 표 밖 · 1저자 12-18 직접 업로드 · 논문 21 · 요청 *"dft, dem 잘 분류해서"*) · 본문 45 쪽 (PDF 쪽 = 인쇄 쪽 + 1) · **SI 미업로드** (본문이 그림 S1–S21 · Supplementary Note 1–4 를 가리킨다 — 1저자에게 알림).
서지: Luca Schuster, Johannes Hubl, René Rekers, Felix Schug, Sahin Cangaz, Pascal Dippell, Daniel Wagner, Johannes Westphal, Anugraha Mohan, Johannes Schubert, Sascha Kremer, Marcus Rohnke, Holger Althues, Christian Heiliger, Anja Bielefeld, Janis K. Eckhardt, Jürgen Janek, *Cold and Warm Isostatic Pressing of Li6PS5Cl Separators – Microstructure, Porosity and their Influence on Dendrite Growth*, ChemRxiv 2026-12-10 · DOI 10.26434/chemrxiv.15013741/v1 · CC BY-NC-ND 4.0 · 동료 심사 전.

분류 한 줄: 실험 + 2D 전기 RC 망 EIS 시뮬레이션 · **DFT 0 · DEM 0 · MPM / FEM 0** · DEM · MPM 축 (압밀 / 기공 · 전달) 의 실험 대조 점 → `comparison_vs_ours_DEM.md` A · B 절에 문단, SE-DFT 비교표 행 없음.

## a — 순수 SE의 압력별 기공 곡선

- [a] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | CIP 등방 5 점: ρ_rel 73.5 · 76.5 · 79.4 · 82.6 · 85.1 % (≈133 · 200 · 267 · 333 · 400 MPa · 45 분) → 기공 26.5 → 14.9 % · 300 MPa 보간 19.0 % [카드 산술] · 측정 = 기하 밀도 (뺀 뒤 · 연마 뒤 · 저자: 과소평가) · 분모 = XRD 결정밀도 1.87 g/cm³ (S14) | Fig 3b · p.10 · p.31 · `fig_3.png` · `txt_p10_sigma_density_pellet.png` · `txt_p31_density_method_187.png` | [판독] (끝점 73 → 85 % 인쇄) | 등방 · 뺀 뒤 · 기하 · 1.87 분모 — 랩 표준 (1.64 · 10–13 %) 옆에 판정 없이만 · 같은 겉보기 밀도 ÷1.64 = 7.6 % @300 MPa [카드 산술]
- [a] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | 기공 구조: 연결 기공 분율 90 → 55 % (130 → 400 MPa · 그림 3g ≈0.59) · 중앙 기공 0.5 → 0.1 µm · 이방성 감소 | p.10 · Fig 3g–h · `txt_p10_pore_connectivity_90_55.png` | [인쇄] · 그림은 [판독] | SEM 2D → SliceGAN 생성 3D · 두 압력 · 해상도 25 → 50 nm 에서 연결성 크게 감소 (S4 · `txt_p11_resolution_caution.png`)
- [a] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | WIP 500 MPa: ρ_rel ≈82.5 · 82 · 85.5 % (25 · 40 · 80 °C) | Fig 7b · `fig_7.png` | [판독] | 저자: CIP 와 장치가 달라 밀도 직접 비교 금지 (p.23)
- [a] 바인더 시트 (같은 논문): ρ_rel ≈75 → 83 % (130 → 400 MPa) · 본문은 "75 → 85 %" | Fig 6b · p.20 · `txt_p20_sheet_failure.png` | [판독] · 인쇄와 어긋남 | PIB · 함량 [미확인]

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음 — 감압 속도만 (CIP 10–20 s · WIP ≈100 MPa 계단 5 분 · p.31 · `txt_p31_cip_wip_conditions.png`) · 되돌아옴 · 누른 채 값 없음.

## c — 항복·경도·크리프와 환산

- [c] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | Li 만: Eq 1 띠에 Li Vickers 경도 2–8 MPa (인용 가정) · Li 크리프로 인한 추가 치밀화를 피하려 조립 등방 5 분 < SE 치밀화 45 분 | Fig 1 캡션 p.8 · p.8–9 · `eq_1_constriction_resistance.png` | [인쇄] | SE 항복 · 경도 · 크리프 값 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음 (분리막만 · AM 없음)

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

- [e] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | 전기 접촉만: Li|SE 수축 저항 Eq 1 (단일 원형 접촉점 · 강체 SE) 보다 실측이 낮다 → 여러 접촉점에 흐름이 나뉨 · F^−0.5 는 고압에서만, 저압은 F^−1 (ref 36 Zhang 2020) | p.7 · Fig 1b | [인쇄] · 점은 [판독] | 역학 접촉 법칙 아님 · 띠 면적 정의 [미확인] (인쇄 매개변수로 재현 안 됨 · 카드 산술)

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음 — MPM 없음.  해상도 교훈만 (영상 복셀 25 ↔ 50 nm 에서 기공 연결성 · 이방성이 크게 바뀜 · p.11).

## g — 2D→3D 전이

- [g] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | 2D 전기 망 시뮬이 3D 실험과 절대값이 안 맞는 첫 이유로 *"the additional degree of freedom for ion transport in the experimental three-dimensional system"* 를 든다 · 130 ↔ 400 MPa 임피던스 비 시뮬 1.93 ↔ 실험 σ 비 2.90 [카드 산술] → 2D 가 변화 폭을 줄여 냄 | p.14 · Fig 4d · `txt_p15_sim_limits.png` | [인쇄] · 비는 [판독 · 카드 산술] | 수송 시뮬 · 역학 아님 · 패시베이션 · 미세 기공도 빠짐

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음

## i — 복합 양극의 압력별 기공

이 배치에 없음 (분리막 · 바인더 시트만)

## j — 가압·탈압 계산과 닿는 저자 명시 한계

- [j] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | 기하 밀도가 SE 밀도를 과소평가 (최대 지름 · 두께로 원기둥 부피) | p.31 · `txt_p31_density_method_187.png` | [인쇄] | —
- [j] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | 재구성 기공의 절대값은 해상도 · 분할에 강하게 의존 — *"absolute values from the reconstructed models should be interpreted with caution"* | p.11 · `txt_p11_resolution_caution.png` | [인쇄] | —
- [j] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` (Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1) | CCD 는 압력당 셀 하나 (반복 필요) · CIP ↔ WIP 밀도 직접 비교 불가 · 펠릿 결과는 시트로 그대로 옮겨지지 않는다 | p.16 · p.23 · p.29 | [인쇄] | —

## k — DEM의 한계를 직접 말했는가

말 없음 — Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1 · 이 논문은 DEM 을 쓰지도 언급하지도 않는다.

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

말 없음 — Schuster, Hubl … Janek, *ChemRxiv* (2026) 프리프린트 · DOI 10.26434/chemrxiv.15013741/v1 · 입자 · 연속체 역학 계산 없음.  기전 낱말 (*"overpressurization, leading to embrittlement"* (일축 · ref 48) · *"nearly stress-free compaction"* (등방)) 은 실험 해석 (p.16 · `txt_p16_overpressurization.png`).

## m — 받아들일 통찰

- [m] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | **결과 전 대조 항목 (기공 분모 칸):** 기공을 적을 때 분모 (1.87 XRD ↔ 1.64) · 측정법 (기하 · 영상 · 질량) · 상태 (등방 · 뺀 뒤 ↔ 가압 중) 를 같은 줄에 — 같은 겉보기 밀도가 300 MPa 에서 19.0 % ↔ 7.6 % [카드 산술] | Fig 3b · p.31 | [판독 · 카드 산술] | 판정 아님 (랩 표준 고정)
- [m] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | **관측량: 연결 기공 분율** — 저밀도 실패 길 = 퍼콜레이션 기공 · DEM 압밀 구조에서 바로 뽑을 수 있다 (가장 큰 군집 / 전체 기공) · 계산 쪽도 격자 크기 · 분할 규칙을 같이 등록 (해상도 의존) | p.10–11 · p.16–17 | [인쇄] | 정성 · 셀 하나
- [m] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | **σ(ρ) 대조 곡선:** 펠릿 5 점 선형 (σ = 0.2206·ρ − 14.98 · R² 0.974 · 절편 ρ ≈67.9 %) — 접촉망 / 복셀 σ_eff(φ) 옆에 '등방 · 뺀 뒤 · 기하 · 1.87' 표지로 | Fig 3b | [판독 · 카드 산술] | 73.5 % 아래는 없음 (저자 전제: 70 % 아래 지수 감소)
- [m] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | **흐름 밖: 2D 수송은 변화 폭을 줄여 낸다** (1.93 ↔ 2.90) — 2D 결과를 3D 결론으로 옮기지 않는다 | Fig 4d · p.14–15 | [판독 · 카드 산술] | —

## n — 참고문헌 중 원문 확인 후보

- [n] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | (11) Diallo, M. S.; … Ceder, G. Effect of solid-electrolyte pellet density on failure of solid-state batteries. Nature communications 2024, 15, 858. — 펠릿 밀도 ↔ 실패 · litdb 없음 | 본문 참고문헌 | 서지 원문 목록 그대로 | 내용 미확인
- [n] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | (14) Shen, F.; Dixit, M. B.; Xiao, X.; Hatzell, K. B. Effect of Pore Connectivity on Li Dendrite Propagation within LLZO Electrolytes Observed with Synchrotron X-ray Tomography. ACS Energy Lett. 2018, 3, 1056–1061. — 기공 연결성 ↔ 덴드라이트 · litdb 없음 | 본문 참고문헌 | 서지 원문 목록 그대로 | 내용 미확인
- [n] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | (13) Tran, Q.-A.; Agrawal, M.; … Uni-Axial Densification of Slurry-Casted Li6PS5Cl Tapes: The Role of Particle Size Distribution and Densification Pressure. Advanced materials 2025, 37, e2501592. — LPSCl 테이프 일축 · 입도 · litdb 없음 | 본문 참고문헌 | 서지 원문 목록 그대로 | 내용 미확인 · a 후보
- [n] `schuster2026_cip_wip_lpscl_separator_pore_connectivity_dendrite` | (75) Eckhardt, J. K.; Burkhardt, S.; Zahnow, J.; Elm, M. T.; Janek, J.; Klar, P. J.; Heiliger, C. Understanding the Impact of Microstructure on Charge Transport in Polycrystalline Materials Through Impedance Modelling. J. Electrochem. Soc. 2021, 168, 90516. — 2D RC 망 모델 원전 · litdb 없음 | Methods 참고문헌 | 서지 원문 목록 그대로 | 방법 원전
- Melvin *Nat Energy* (ref 12) · Agrawal *Adv Mater* 2026 (ref 18) — 카드 §13 에 서지 (litdb 없음 · ls · grep 확인).  이미 카드 있음: ref 9 dixit2022 · 10 korjus2025 · 21 hayashi2025 · 62 thompson2026 · 63 faka2026.

## 카드 문제

- 크롭: 도구 그림 8 장 원해상도로 한 장씩 봄 · fig_4 · fig_8 은 위에 붙은 본문 한 줄 (위 135 px) 을 잘라 다시 자름 (figures.json `recrop`).  식 3 장 손 크롭 (eq_1 은 다음 줄 조각이 묻어 아래 경계 239 pt 로 줄임).  근거 문장 16 장 손 크롭 — 처음 판에 여러 줄 끝 문구가 잘린 4 장 (p16 · p17 · p15 · p23 비정질화) 을 다시 잘랐고, 마지막에 16 장을 모아 다시 봐 글자 잘림 없음을 확인.
- _sources.json: 도구가 남의 slug 그림 수를 바꿔 써서 HEAD 판으로 되돌리고 내 항목 한 줄만 넣음.
- **SI 누락**: S1–S21 · Note 1–4 (특히 S3 · S4 · S7 · S13 · S14 · S20 · S21) — 1저자에게 알림 · 카드 §12.
- 원문 문제 (카드 §3-9 · §10): 연결 기공 55 % ↔ 그림 ≈0.59 · 시트 85 % ↔ 그림 ≈83 % · CCD hard short 정의 ↔ 130 MPa 본문 · 전이 압력 200 / 250 / 300 · 두께 1 ↔ 2 mm · 시뮬 σ 3.0 < 실측 3.8 · Eq 1 띠 재현 안 됨 · 굴곡도 숫자 없음 · 'W cm' 글꼴 · 오타.
- pdf_map: inbox 파일 이름이 숫자 접두 (`21. …`) 로 시작해 두 줄 더함.
