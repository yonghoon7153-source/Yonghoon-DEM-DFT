# batch 231 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · N-192)

대상: `quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse` · N-192 (후보 표 밖 · 1저자 12-18 업로드 E1 · DFT / DEM 나눠 쓰기 · SI 누락 보고 요청) · 4 쪽 (인쇄 쪽 = PDF 쪽 · SI 없음)
서지: Viet Anh Quach, Olivier Ozenda, Guillaume Chambon, Gaël Combe, Vincent Richefeu, *Exploring inertial effects in the flow of granular media: double-scale approach MPM×DEM*, EPJ Web of Conferences **340**, 09021 (2025) · Powders & Grains 2025 · DOI 10.1051/epjconf/202534009021

2D MPM 물질점마다 3D 3 주기 DEM 셀을 다는 계층 결합 방법 단편이다 — DFT 0 · 압축 · 탈압 0 · 재료는 응집 '눈 같은' 입자 · 예제 = 중력 기둥 붕괴 하나. 값은 하나도 우리 쪽으로 옮기지 않는다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 점접촉 법칙 자체의 한계는 안 말함 · 대신 '셀이 큰 전단으로 일그러져 최소 치수 ≈ 입경이 되면 CHCL 응답이 대표성을 잃어 계산을 멈췄다' (덩어리가 다 서기 전) · 대안 = modular transformation (미래 과제) | p.3 §4 · p.4 §5 | [인쇄] | 계층 균질화의 한계 · 입자 접촉의 한계가 아님

## f — MPM 접촉·강체 결합·해상도

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 강체 벽 ↔ 물질점 (원판) 을 DEM 꼴 탄성 · 마찰 접촉으로 풀어 그 힘을 MPM 외력으로 · 격자 넘김 불안정 → 3 차 B-spline (GIMP 대신) · MUSL · FLIP–PIC 섞기 · 임계 걸음 = CFL · 물질점 겹침 · 강체 상호작용 기준의 최소 · MPM 격자 크기 의존은 미해결 | p.1 §2 · p.4 | [인쇄] | 계수 · 격자 간격 · FLIP 비 0 · 식 없음
- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 척도 사이 걸음 맞춤: Δt^MPM = Σδt · δt ≤ Δt^MPM/Q_n · Δt^MPM = Q_h d_min/|ḣ_p|_sup (한 MPM 걸음에 셀이 d_min 의 Q_h 배 넘게 안 움직이게) | p.2 식 (3)(4) | [인쇄] | 식 (3) 인쇄 꼴 δt = Q_t π √(k_n/m_min) 은 차원이 s⁻¹ (√(m/k) 로 읽어야 · 카드 §10-2) · Q 값 0

## g — 2D → 3D 경고·증거

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 거시 MPM = 2D · 미시 DEM 셀 = 3D 3 주기 (h 9 자유도) — 2D 속도 기울기를 3D 셀에 거는 면 밖 처리 안 적음 · 2D↔3D 비교 0 | p.1–2 | [인쇄] · [미확인] | 증거 아님 · 빈 곳만

## h — DEM → FE · MPM 넘김 선례

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 계층 (FE²-꼴) 넘김: 매 MPM 걸음 셀을 ḣ = ∇v·h 로 아핀 변형 → Love–Weber + 운동 응력 (식 2 · \|det h_p\| 로 나눔) 을 물질점 응력으로 · 밀도 = 셀 부피 따라 · 요동 응력은 마지막 Q_σΔt^MPM 선형 회귀 끝값 (정적 안정 아님) · 두 척도 모두 관성 (FEM×DEM 은 거시 관성 흔히 무시) | p.2 §3 · 그림 2 · 3 · p.4 | [인쇄] | 한 번 인계 (우리 scaffold · PyCompact) 와 다른 꼴 · 분할 결합 (Singer 2022) 과도 다름 · 척도 분리 필요

## i — 복합양극의 압력별 기공

이 배치에 없음

## j — 카드가 적은 '아직 못 함·한계' 중 가압·탈압과 닿는 것

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 가압 · 탈압 장면 없음 · 미래 과제 = 다분산 · 비구형 · 느슨한 미세구조 (수치 안정 문제 가능) · MPM 격자 크기 의존 · 큰 전단 셀 일그러짐 | p.4 §5 | [인쇄] | 압밀과 직접 닿지 않음

## k — DEM의 한계

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 연속체 쪽: 'Traditional continuum approaches struggle to capture these effects accurately' (응집 입자의 접촉 변화 · 결합 파괴 · 미세구조 변화) · DEM 쪽: 셀 일그러짐 · 느슨한 미세구조 안정 문제 | p.1 · p.3 · p.4 | [인쇄] | 단단한 구 · 점접촉 자체 한계 문장 없음

## l — 소성변형이 왜 어려운가

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 입자 소성 없음 (강체 구) · 거시 연화는 결합 파괴 누적 (D = 1 − N_b/N_b(0)) 으로 나온다 · 속도 의존 넣기는 미래 과제 | p.1 · p.3 식 (6) | [인쇄] | 입자 소성이 왜 어려운지는 말 안 함

## m — 받아들일 통찰

- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 요동하는 DEM 응력을 한 값으로 줄이는 규칙 (마지막 구간 회귀) 과 '셀 최소 치수 ≈ 입경에서 멈춤' 같은 멈춤 기준을 결과 전에 적어 두는 꼴 — 우리 단계 0 의 선례 · 숫자는 우리 것 | p.2 · p.3 | [카드 추론] | Q_σ 값 0
- [x] quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse | 'DEM ↔ 연속체 세 꼴' 정리 (분할 · 인계 · 계층) 의 '계층' 출처 | p.1–2 | [카드 추론] | 방법 출처로만 · 성능 · 정확도 주장 출처로 쓰지 않음

## n — 논문 에이전트 후보

- [n] Gracia, Villard, Richefeu, Comput. Part. Mech. 6, 591 (2019) (원문 ref [2]) | 같은 비정상 흐름을 DEM · MPM 으로 따로 풀어 대조 · 이 논문 MPM 알고리즘 원전 | p.1 인용 | 카드 없음
- [n] Couture, Ph.D. thesis, Univ. Grenoble Alpes (2020) (ref [6]) | 결합 + 마찰 힘 법칙 식 원전 (이 논문은 식 생략) | p.2 인용 | 카드 없음
- [n] Abramian, Staron, Lagrée, J. Rheol. 64, 1227 (2020) (ref [8]) | 응집 입자 기둥 붕괴 연속 · 이산 대조 (이 논문의 정성 대조 상대) | p.3 인용 | 카드 없음
- [n] Radjaï, Voivret, in Discrete-element modeling of granular materials (Wiley-Iste 2011) pp. 181–198 (ref [5]) | 주기 셀 h 의 라그랑주 판 | p.2 인용 | 카드 없음

## 카드 문제

- 원문 안 어긋남 (카드 §10): 식 (3) 차원 (√(k_n/m_min) → s⁻¹) · 식 (1) 우변 ρσ · 그림 2 캡션 ∇u ↔ 그림 ḣ = ∇v·h · 그림 3 파랑 원 캡션 없음 · d_min 정의 없음 · 결론 'validated' ↔ 정성 대조뿐 · 제목 '관성 효과' ↔ 운동 항 크기 숫자 0.
- [판독] 값: 기둥 폭 ≈ 0.8 m (그림 4 · 5 화소 비 ≈ 0.34 · 두 번 확인) · 그림 4 색 눈금 끝값은 장 극값이 아닐 수 있음 (속도로 쓰지 않음).
- SI 누락 없음 (원문에 보충 자료 언급 없음 · 코드 저장소 [3] 만).
- 남의 카드 고칠 것 없음. 이웃 `singer2022_partitioned_mpm_dem_coupling_kratos` · `sonzogni2024_dem_rotating_roll_calendering_binder_coated_nmc811` — 링크만.
