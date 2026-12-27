# 배치 371 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-287)

카드 = `nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction` (원문 = 출판본 PDF 14 쪽 · Fig. 1–11 · 식 1–29 · 표 없음 · 참고문헌 59 · 보충 자료를 부르지 않음 · 크롭 60 = 그림 11 + 식 30 + 근거 문단 19 · 판독 원자료 `digitized.csv`).
서지 (k · l 인용용) = Nezamabadi S., Radjai F., *Explicit total Lagrangian material point method with implicit frictional-contact model for soft granular materials*, Granular Matter 26 (2024) 67, DOI 10.1007/s10035-024-01438-y.
⚠ 재료 = **이름 없는 탄성 원판** · 2D · 소성 없음 · 하중을 내리는 계산 없음.  쪽 = PDF 쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (탄성 원판의 2D 넓이 분율 Φ 뿐이다).

## b — 탈압 되돌아옴
이 배치에 없음 (위 벽이 내려가기만 한다).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (입력 탄성계수뿐).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | 재밍점 Φ_j 0.816 · 0.808 · 0.799 · 0.796 · 0.795 (μ_s 0 · 0.1 · 0.3 · 0.5 · 0.7) | Fig. 9a 안쪽 (카드 §4-D) | [판독] | 정의 = 평균 변위 비가 0.5 아래로 떨어지는 Φ · 2D · 단단한 입자 없음 · 벽 속도 하나

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (점접촉 힘 법칙을 쓰지 않는다).

## f — MPM 접촉 · 해상도
- [f] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | **거는 곳**: 공통 격자 마디가 아니라 겉면 물질점끼리 · 지름 = 물질점 평균 간격인 단단한 원판 · 접촉 강성 없음 | p.4 (카드 §5-2 · §5-3) | [본문] | 짝을 고르는 거리 · 틈의 식 없음
- [f] 같은 카드 | **법선**: 이웃한 겉면 물질점 둘을 이은 선에 수직 · 짝의 법선 = 둘의 차 | Fig. 1b · p.4 | [본문] | 3D 에서 이웃을 고르는 법 없음
- [f] 같은 카드 | **놓는 규칙**: 상대 법선 속도가 양이면 힘 0 | 식 10 · p.4 | [본문] | 떼는 시험 없음
- [f] 같은 카드 | **해상도 (접촉 하나)**: E*_o 1.40 · 1.44 · 1.46 · 1.50 MPa (ζ 0.025 · 0.030 · 0.035 · 0.040) → 직선으로 ζ 0 에서 1.25 | Fig. 5b (카드 §4-B · §4-C) | [판독 · 본문] | 견준 식 17 이 직선식 · 2D 탄성 평면변형의 해는 그 0.58–0.79 배 (원문은 plane stress 라 적음 · 그러면 0.46–0.63) [카드 산술]
- [f] 같은 카드 | **해상도 (압밀)**: ζ 0.10 · 0.11 · 0.13 · 0.15 에서 σ/E (Φ 0.975) 0.147 · 0.147 · 0.155 · 0.164 | Fig. 8a (카드 §4-C) | [판독] | 접촉 시험보다 3–4 배 거친 쪽만 봄
- [f] 같은 카드 | **수치 오차**: 기하 오차 *"below 5%"* · 알갱이 넓이가 Φ 0.98 에서 응력으로 설명되는 것보다 약 2 % 더 줄어 있음 | p.4 · 카드 §4-D | [본문 · 카드 산술] | 겹침인지 확인할 자료 없음
- [f] 같은 카드 | **비용**: 양해법끼리 총 라그랑주가 갱신 라그랑주보다 약 두 배 빠름 | p.6 | [본문] | 암시적 판과 견주지 않음 (p.12) · 시간의 절대값 없음

## g — 2D → 3D
- [g] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | 3D 로 넓히기는 *"straightforward"* 라는 말뿐이고 계산이 없다 | p.12 (카드 §11) | [본문] | 2D 값을 옮기는 데 대한 말 없음

## h — DEM → FE · MPM 넘김
- [h] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | 처음 배치를 접촉 동역학 (단단한 원판) 으로 만들어 Φ 0.70 에서 MPM 으로 넘김 | p.7 · Fig. 6a | [본문] | 넘길 때 겹침 · 속도 처리는 없음

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 스스로 적은 한계 (가압 · 탈압과 닿는 것)
- [j] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | 높은 응력에서는 접촉 자리의 곡률이 작아져 해상도를 응력에 따라 올려야 한다 (p.12) · 성능은 다루지 않았다 (p.12) · 부분 검증 (p.12) | 카드 §7 · §15 | [본문] | 탈압이 없다는 것은 이 카드가 본문 전체에서 확인한 것

## k — DEM 의 한계
- [k] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | *"in these techniques it is assumed that the particle shape and volume do not change. This assumption is obviously too simplistic for modeling soft granular materials under high load."* | p.1 (카드 §11) | [본문] | 한계가 시작되는 밀도나 변형률의 수는 없음

## l — 소성변형이 왜 어려운가
- [l] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | 소성에 대한 말 없음.  큰 변형의 우회 = 알갱이마다 총 라그랑주 MPM + 겉면 물질점 접촉 · 접촉 매개변수는 μ_s 하나 · 원판 400 개 · 물질점 약 1.0 × 10⁵ 개 [카드 산술] · 계산 시간 없음 | p.1–2 · p.7 (카드 §5 · §11) | [본문] | 탄성만

## m — 받아들일 통찰
- [m] nezamabadi2024_total_lagrangian_mpm_contact_dynamics_soft_particle_compaction | **알갱이마다 처음 배치의 작은 격자**: SE 32,832 개에 13³ 마디씩이면 384³ 격자 한 장과 비슷한 수 | 단계 1 · 후보 A′ | p.3 [본문] · 카드 §10-5 | [카드 산술]
- [m] 같은 카드 | **2D 원판 압축의 정답은 로그 식** (평면변형 · 작은 변형 · 평면응력이면 E* 자리에 E): d = F/(πE*)[2 ln(4R/a) − 1].  (π/4)E*d 에 맞추지 않는다 | U1 | 카드 §4-B | [카드 산술 · 유한요소로 확인]
- [m] 같은 카드 | **준정적 지표**: 알갱이 평균 변위 ÷ 벽 변위의 진동 주기를 2h/c 와 견주고, 벽 속도를 반으로 줄여 재배열과 가른다 | 단계 3 · U6 | Fig. 9a · 카드 §4-G | [카드 해석]
- [m] 같은 카드 | **함정**: 지름이 고정된 겉면 원판은 겉면이 두 배로 늘어나면 상대가 그 사이로 통과한다 → 소성에 쓰기 전에 고친다 | 후보 A′ · U3 | 카드 §5-3 의 ② | [카드 산술]

## n — 논문 에이전트 후보
- [n] Vaucorbeil, A., Nguyen, V.P.: Modelling contacts with a total lagrangian material point method. Comput. Methods Appl. Mech. Eng. 373, 113503 (2021) | f — 총 라그랑주 MPM 의 다른 접촉법 · 카드 §16 | 카드 없음
- [n] Nezamabadi, S., Frank, X., Delenne, J.-Y., Averseng, J., Radjai, F.: Parallel implicit contact algorithm for soft particle systems. Comput. Phys. Commun. 237, 17–25 (2019) | f · l — 병렬 절차와 비용 · 카드 §16 | 카드 없음
- [n] Vu, T.-L., Nezamabadi, S., Mora, S.: Compaction of elastic granular materials: inter-particles friction effects and plastic events. Soft Matter 16, 679–687 (2020) | d — 재밍 뒤 재배열과 마찰 · 카드 §14-3 을 가를 자료 | 카드 없음
- [n] Boudina, I., Rondet, E., Nezamabadi, S., Sharkawi, T.: Insight into tableted pellets by combining x-ray micro-computed tomography and experimental compaction. Powder Technol. 397, 117083 (2022) | f · l — 식 21 을 실험에 쓴 곳 · 카드 §16 | 카드 없음

## 카드 문제
없음 (새 카드).  원문의 어긋남은 카드 §14 에 적었다.
