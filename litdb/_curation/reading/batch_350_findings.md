# 배치 350 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-24 · 듀엣2 · N-266)

카드 = `tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact` (원문 = 본문 20 쪽 (인쇄 쪽 = PDF 쪽) · Fig. 1–11 · 식 (1)–(63) · 부록 A · B · 표 없음 · SI 와 영상은 원문이 부르지 않는다 · 크롭 51 = 그림 11 (10 장은 캡션까지 다시 자름 · Fig. 5 는 손 크롭) + 식 22 + 근거 문단 18 · 판독 820 행).
서지 (k · l 인용용) = Tupek M., Koester J., Mosby M., *A momentum preserving frictional contact algorithm based on affine particle-in-cell grid transfers*, arXiv:2108.02259v1 [cs.CE], 2021 (DOI 10.48550/arXiv.2108.02259).
⚠ 재료 = **단위 없는 탄성체** (압축성 Neo-Hookean · 소성 없음).  물체 내부는 유한요소이고 격자는 접촉에만 쓴다.  "입자" 는 물질점이 아니라 **경계 절점**이다.  1D 분석은 선형 꼴 함수, 3D 계산은 2차 B-spline 이다.

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
- [b] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **없음** — 누르는 시험도 빼는 시험도 없다 (*unload* · *pressure* 0 회).  가장 가까운 것은 충돌 뒤의 떨어짐 (Fig. 4 · N = 1) 이고, 분리는 응력이 아니라 속도 변화의 부호 (Δv·n > 0) 로 가른다 | 본문 전수 · p.9 (카드 §10-④) | [본문 확인] | 오래 눌린 뒤 빼는 경우의 근거로 쓰지 않는다

## c — 항복 · 경도 · 크리프
이 배치에 없음 (탄성만).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음.

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (접촉 법칙도 접촉 강성도 쓰지 않는다.  수치 매개변수는 격자비 · τ · N).

## f — MPM 접촉 · 해상도
- [f] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **틀**: 물체 내부는 유한요소로 풀고, 경계 절점의 {v, B} 만 공용 배경 격자에 보냈다 되받는 연산 H 로 보정 가속도 (1/τ)(H − I)(V + τA) 를 더한다.  접촉 짝 탐색 · 접촉 강성 · 물체별 속도장이 없다 | p.1 · p.2 · 식 (29) (카드 §4-1 – 4-4) | [본문] | 변형을 격자에서 얻지 않는다 → 우리 MLS-MPM 과 다른 자리
- [f] 같은 카드 | **접촉 판정과 틈**: 두 입자가 같은 배경 절점에 값을 뿌리면 이어진다 (축마다 4 절점이라 많아야 4 칸 = 8h).  상대의 자리는 모르고 틈은 재지 않는다 | p.4 · p.11 · 식 (62) (§4-7) | [본문 · 카드 산술] | 법선은 절점에 붙은 경계 면의 바깥 법선을 면적 가중 (p.9) — 표면 메시가 있어야 한다
- [f] 같은 카드 | **붙는 틈**: APIC *"essentially zero visible gap/overlap"* ↔ PIC *"a significant offset distance, proportional to the background grid size"* | p.6–7 · Fig. 2 ↔ 3 (§3-5) | [본문 · 눈 판정] | 카드가 그림에서 재면 앞면끼리의 어긋남이 APIC 는 마지막 컷에서 한 화소 (약 0.01 단위) 안, PIC 는 fine 에서 약 1.6 칸 [판독 · 카드 산술] (coarse 와 medium 은 처음의 기운 틈이 거의 그대로 남은 값이라 격자가 정한 틈으로 쓰지 않는다 → 비례를 볼 점은 fine 하나) · 투영된 거리라 겹침은 보이지 않는다
- [f] 같은 카드 | **떨어짐과 마찰**: 당기는 속도 변화 (와 Coulomb 한계를 넘는 접선 몫) 만 골라 같은 전달을 N 번 더 건다.  모든 결과가 N = 0 또는 1 · 수렴 미분석 | p.7–10 (§4-5 · 4-6) | [본문] | 운동량은 정확히, 분리 조건은 어림으로 지킨다 (N = 1 에서 모드에 따라 그 속도 크기의 최대 25 % 남음 [카드 산술])
- [f] 같은 카드 | **해상도 규칙**: 배경 격자 ≈ 요소 변의 2 배 (두 블록) · 경사면은 0.5 배.  *"If the background grid size is too small, it is possible for particles to pass each other"* | p.7 · p.12 · p.16 (§3-1 · 4-7) | [본문] | 지름당 셀 수의 규칙은 없다 (알갱이가 없다)
- [f] 같은 카드 | **해상도와 소산**: 변당 요소 3 · 6 · 12 · 24 · 48 개에서 에너지 손실 APIC N = 0 은 38 · 55 · 35 · 19 · 10 %, N = 1 은 53 · 64 · 50 · 23 · 13 %.  변당 6 개에서는 APIC 가 PIC 보다 더 잃는다 (N = 0 은 3 개도) | Fig. 9 (§3-2) | [판독 · 카드 산술] | 빠른 충돌 (속도 ÷ P 파 속도 0.16) 이라 준정적 압축의 기준이 아니다 · B 의 운동 에너지를 뺀 값 (각주 3)
- [f] 같은 카드 | **수치 오차를 본 방법**: 각운동량 z 와 총 에너지의 이력 · 경사면 변위 ↔ 강체 해석해 (APIC · h 0.25 의 끝 오차 +0.5 · +1.0 · +1.9 %) | Fig. 8 · 9 · 11 (§3-2 · 3-3 · 3-6) | [본문 · 판독] | 틈 · 접촉 압력 · 접촉 넓이는 재지 않았다

## g — 2D → 3D
- [g] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | 1D 두 점 분석을 3D 로 옮길 때의 유보: *"We speculate that there is also a multi-dimensional aspect of this phenomena which is essential to explain the zero-gap sticking behavior in the 3D simulations."* · 1D B-spline 격자로는 같은 거동을 되살리기 쉽지 않아 결론이 제한될 수 있다 | p.12 (카드 §10-③ · 14-A) | [본문] | 2D 계산은 없다 (1D ↔ 3D)

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (DEM 을 쓰지 않는다).

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **불안정한 영역**: *"there are regimes in which it is still unstable. This typically manifests as the contacting objects eventually losing their repulsive contact forces, interpenetrating and falling into one another."* | p.14 (카드 §13-A) | [본문] | 경계값 없음 · 방향만 적음 (속도 ÷ 메시 크기가 클 때 · p.12) · 누름이 이어질 때의 시험 없음
- [j] 같은 카드 | **격자 틈의 오차**: *"This error can artificially stiffen the response of multiple interacting bodies, and lead to larger total volumes than physically expected."* · 격자를 줄이면 없어지지만 쓰임에 따라 큰 오차로 남을 수 있다 | p.11 (§5-4) | [본문] | 크기를 재는 식이나 값은 없다
- [j] 같은 카드 | **남은 일**: *"minimizing energy dissipation by generalizing the algorithm to work effectively even when the background grid is small relative to foreground mesh"* | p.16 (§5-7) | [본문] | 격자가 요소보다 작은 쪽은 아직 잘 듣지 않는다고 읽힌다 [카드 해석]

## k — DEM 의 한계 (서지: Tupek et al., arXiv:2108.02259, 2021)
- [k] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **말 없음** (*discrete element* · *DEM* 이 본문과 참고문헌에 없다).  대신 한 격자 속도장의 한계를 말한다: *"material bodies tend to stick at a gap which is proportional to the grid spacing; and material points tend to stick together permanently when located within the same grid cell, making material rebound and friction challenging"* | p.1 (카드 §10-①) | [본문] | DEM 한계의 인용으로 쓰지 않는다

## l — 소성변형이 왜 어려운가 (서지: 위와 같음)
- [l] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **말 없음** (*plastic* 0 회 · 탄성만).  맞춘 값도 계산 비용도 없다 | 본문 전수 (카드 §10-②) | [본문 확인] | 재료 모델이 들어갈 자리는 유한요소 쪽에 열려 있다 (p.6)

## m — 받아들일 통찰
- [m] tupek2021_apic_grid_transfer_momentum_preserving_frictional_contact | **틈 ÷ dx 를 재는 두 블록 시험을 U6 앞에 둔다**: 탄성 블록 둘을 다가오게 해 누르고, 평형에서 틈 ÷ dx 와 표면층 물질점의 부피비를 dx 셋으로 잰다.  우리 쪽 = 단계 0 · 단계 2 · U6 | p.11 · Fig. 2 ↔ 3 (카드 §8-2 · 11-1) | [본문 · 카드 해석] | 이 논문의 틈 0 은 내부를 격자 밖에서 푼 결과라 우리 구조에서는 따로 재야 한다
- [m] 같은 카드 | **U2 와 U5 의 조건과 목표값을 가져온다**: 두 블록 충돌 (운동 에너지 1.057×10⁸ · 각운동량 z 3.853×10⁶ 유지) 과 30° 경사면 (강체 식 · t = 0.16 에서 x −0.458 / −0.410 / −0.362) | p.12 · p.16 · Fig. 8 · 9 · 11 (§3-1 · 9-1) | [본문 · 카드 산술] | 인쇄된 조건으로 셈한 처음 값이 그림과 0.1 % 안팎으로 맞는다 · 경사면 시험에는 재료 모델 이름과 블록을 올려놓은 처음 자리가 인쇄돼 있지 않다 (§16) · 멈춰 있어야 하는 경우 (μ > tan θ) 는 따로 더해야 한다
- [m] 같은 카드 | **U0 를 "물체 하나만 두고 접촉 연산을 켜는" 시험으로 정한다**: 접촉이 없는 표면도 격자 전달을 거치며 아핀이 아닌 속도 성분이 깎인다.  진동하는 물체 하나의 에너지를 접촉 연산을 켰을 때와 껐을 때 견준다 | p.2 · p.14 (§9-3 · 11-3) | [본문 · 카드 해석] | 다른 접촉 방법에도 쓸 수 있다
- [m] 같은 카드 | **접촉 방법마다 무엇을 정확히 지키고 무엇을 어림하는지 한 줄로 적는다**: 여기서는 운동량이 정확하고 분리와 마찰이 어림이다.  우리 쪽 = 후보 A′ · B 의 비교표 | p.8–9 (§4-5 · 11-5) | [본문 · 카드 산술] | N ≥ 2 의 결과가 없어 어림의 크기는 원문에 없다

## n — 논문 에이전트 후보
- [n] Han, X., Gast, T.F., Guo, Q., Wang, S., Jiang, C., Teran, J.: A hybrid material point method for frictional contact with diverse materials. Proceedings of the ACM on Computer Graphics and Interactive Techniques 2(2), 1–24 (2019) (원문 참고 [11] 그대로) | f — 라그랑주 메시 물체의 접촉을 MPM 격자로 거는 앞선 판이자 다가올 때만 이어 주는 판정의 출처 · 후보 B · 카드 §15 | papers/ 파일 없음
- [n] Moutsanidis, G., Kamensky, D., Zhang, D.Z., Bazilevs, Y., Long, C.C.: Modeling strong discontinuities in the material point method using a single velocity field. Computer Methods in Applied Mechanics and Engineering 345, 584 – 601 (2019). DOI 10.1016/j.cma.2018.11.005 (원문 참고 [22]) | f — 속도장 하나로 미끄럼과 분리를 넣는 길 · 장을 늘리지 않는 후보 A′ 의 대안 · 카드 §15 | papers/ 파일 없음
- [n] Jiang, C., Schroeder, C., Teran, J.: An angular momentum conserving affine-particle-in-cell method. Journal of Computational Physics 338, 137 – 164 (2017) (원문 참고 [17] 그대로) | f — 각운동량 보존의 증명 · APIC 를 쓰는 우리 MPM 의 보존 성질의 원전 · 카드 §4-3 · 15 | papers/ 파일 없음
- [n] Jiang, C., Schroeder, C., Selle, A., Teran, J., Stomakhin, A.: The affine particle-in-cell method. ACM Trans. Graph. 34(4) (2015) (원문 참고 [16] 그대로) | f — APIC 의 원전 · 전달 소산 비교 · 카드 §15 | papers/ 파일 없음 (`hu2018_…` 카드가 인용)
- [n] Kamensky, D., Behzadinasab, M., Foster, J.T., Bazilevs, Y.: Peridynamic modeling of frictional contact. Journal of Peridynamics and Nonlocal Modeling (2019) (원문 참고 [18] 그대로) | f — 틈이나 겹침이 있는 채로도 각운동량을 지키는 마찰 접촉 (순위 낮음) · 카드 §15 | papers/ 파일 없음
- (이미 후보에 있음) Huang 2011 IJNME 85(4), 498–517 (원문 참고 [14] · 2026-12-24 에 찾은 논문 132 편 표의 104 번).

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §13 에 무게를 달아 적었다: **결론이 바뀜 2** (틈 0 은 재지 않은 값이고 내부를 유한요소로 푼 탄성 블록 둘의 결과 · 안정한 범위를 모름) · **값을 옮길 때 조심 9** (식 (62) 의 계수 · 식 (41) 과 (42) 의 부호와 투영 · 식 (32) 의 첨자 · 식 (49)–(51) 의 1/τ 와 부호 · 배경 격자의 비 2h ↔ 0.5h 등) · 오타 수준 7.
- 다른 카드에서 고칠 만한 곳: 이 편을 쓰며 연 이웃 카드에서는 찾지 못했다.
