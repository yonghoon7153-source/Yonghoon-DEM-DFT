# 배치 385 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-301)

카드 = `procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density` (원문 = 본문 PDF 29 쪽 · Fig. 1–13 · 식 1–7 · 각주 3 · 표 없음 · 보충 자료 · 부록 · 영상을 부르지 않음 · 크롭 40 = 그림 13 + 식 7 + 근거 문단 20 · 판독 원자료 `digitized.csv` 1289 행).
서지 (k · l 인용용) = Procopio A. T., Zavaliangos A., *Simulation of multi-axial compaction of granular media from loose to high relative densities*, J. Mech. Phys. Solids 53, 1523–1551 (2005), DOI 10.1016/j.jmps.2005.02.007.
⚠ 재료 = **이름 없는 탄소성 원판 (2D · E/σ_Y 100)** · 황화물 · 활물질 없음.  누른 응력의 숫자는 본문에 없어 모두 그림 판독이다.  쪽 = PDF 쪽 (인쇄 쪽 = 1522 + PDF 쪽).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 아니다 · 2D).

## b — 탈압 되돌아옴
이 배치에 없음 (단조롭게 누르기만 함 · unload · springback · recover · eject 검색 0 건).

## c — 항복 · 경도 · 크리프
- [c] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density | 입자 재료 (입력): E/σ_Y 100 · ν 0.3 · 경화와 속도 의존 없음 | p.9 (카드 §4-A) | [본문] | E 와 σ_Y 의 절대값 없음 · 경도와 크리프 없음
- [c] 같은 카드 | 접촉의 최대 압력 2.97σ_Y (Prandtl · 평평한 누름) 와 전단 한계 σ_Y/√3 에서 마찰의 이론 한계 μ* = 0.194 | p.9 (카드 §3-1) | [본문] | 완전 소성 접촉일 때의 셈 · 이 결과에서도 D 0.82–0.85 에서는 μ 0.3 의 응력이 0.192 보다 1.1–2.4 배 높음 [판독 Fig. 4 · 카드 §14-9]
- [c] 같은 카드 | 규칙 배열에서 E/σ_Y 100 의 응력 ÷ 1000 의 응력 = 0.39 · 0.61 · 0.75 · 0.87 (D 0.79 · 0.80 · 0.81 · 0.82) · 0.83 위는 0.94–0.99 | Fig. 3 (카드 §3-1 · §14-13) | [판독] · [카드 산술] | 본문은 탄성이 *"does not play a major role"* (p.11)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (한 재료).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density | 닮음 접촉식은 δ/R ≤ 0.025 까지만 맞고 (Mesarovic & Fleck 2000 인용), 그래서 이 식을 쓴 모델은 2-D 상대밀도 0.8–0.85 아래에 묶인다 | p.6 (카드 §4-A) | [본문] | 결론 절은 D ≤ 0.85 (p.25)
- [e] 같은 카드 | 같은 밀도 (0.83 · 0.84 · 0.85) 의 축 응력이 닮음 접촉식 DEM (마찰 ∞ · 회전 허용) 에서 입자별 유한요소 (마찰 0.3) 의 등방 1.7 · 1.9 · 1.9 배, 다이 2.2 · 2.3 · 2.3 배 | Fig. 4 (카드 §4-B) | [판독 ±0.005σ_Y] · [카드 산술] | 처음 밀도 (0.814 ↔ 0.78) · 탄성 (없음 ↔ E/σ_Y 100) · 마찰 · 경계 · 배치를 만든 법이 함께 다름 → 마찰이 있는 짝의 방향만 (마찰 0 짝은 굳기 시작하는 밀도가 달라 세지 않음 · 카드 §7-2) · 원문은 배수를 적지 않음
- [e] 같은 카드 | 저자가 든 까닭 둘: 접촉식의 좁은 범위 · 입자가 옆으로 움직여도 접촉 힘이 그대로인 것 | p.11 (카드 §6-3 · §7-2) | [본문] | 첫 까닭은 *"One reason"* 이라 적고 같은 쪽 끝과 결론 절은 단정 (카드 §7-1) · 몫을 가른 계산은 없음 · 첫 까닭의 크기는 D 0.85 의 평균 눌림에서 1.2–1.3 배 [카드 산술 · Fig. 1c 점선의 가로축 뜻을 맞춘 값 · 카드 §14-4]
- [e] 같은 카드 | 같은 DEM 에서 회전을 막으면 응력이 등방 1.09–1.11 배 · 다이 1.29–1.36 배 (마찰 ∞ · D 0.82–0.85) | Fig. 4a · 4b (카드 §4-B) | [판독] · [카드 산술] | 2D · 원전 (Redanz & Fleck 2001) 카드 없음

## f — MPM 접촉 · 해상도
- [f] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density | (MPM 아님 · 입자별 유한요소의 해상도) 입자당 요소 132 · 절점 169 · 표면 절점 72 · 가장 작은 요소 = 지름의 3.75 % → 요소 2700 과 접촉 힘 차가 두 입자 ±5 %, 정사각 배열 −11…+4 %, 육각 배열은 완전 치밀 가까이에서 최대 ≈ −20 % | p.6 · Fig. 1c (카드 §4-D) | 메시는 [본문] · 차는 [판독] | 접촉 힘만 견줌 · 접촉 면적과 입자 안 응력의 확인은 없음
- [f] 같은 카드 | 입자 수 100 → 1600 에서 다이 축 응력 (D 0.95) 1.11 · 1.03 · 0.99 · 0.90 · 0.86σ_Y · 800 → 1600 에서 아직 −4.7 % | Fig. 2 (카드 §4-E) | [판독] | 매끈한 벽의 효과 · 저자도 다른 양의 수렴은 보장하지 않는다고 적음 (p.8) · 이 시험의 마찰은 안 적힘
- [f] 같은 카드 | 접촉은 미리 정한 이웃 짝 (반지름 방향 3–4 지름 안) 만 살핌 · Coulomb + 전단 한계 σ_Y/√3 · 점착은 소프트웨어의 제약으로 뺌 | p.8–9 (카드 §5-5) | [본문] | 법선과 틈을 재는 법 · 접촉 알고리즘 이름은 원문에 없음

## g — 2D → 3D
말 없음.  계산 비용 때문에 2D 로 묶었다고만 적는다 (*"the computational cost restricts the analysis to 2-D problems"* p.3 · 카드 §11).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (처음 배치도 유한요소로 모았다 · p.6).

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density | 점착을 뺐다: 단조로운 누름에서는 중요하지 않을 것이라고 보지만 *"cohesion will dramatically affect the post compaction properties"* 라 적었다 | p.9 (카드 §5-5) | [본문] | 시험한 계산은 없음
- [j] 같은 카드 | 벗어난 움직임의 소용돌이 길이가 입자 열 개쯤이라 이 시료의 크기로는 통계가 모자란다 | p.21 (카드 §6-7) | [본문] | —
- [j] 같은 카드 | 거의 완전 치밀까지 가려면 요소가 찌그러지는 문제를 다시 메시로 풀어야 한다 | p.25 (카드 §5-1) | [본문] | 이 계산에 썼다는 말은 없음
- [j] 같은 카드 | 벽 효과가 주기 경계보다 크다 | p.7 (카드 §5-3) | [본문] | 크기는 입자 수 시험 (위 [f]) 으로만

## k — DEM 의 한계 (서지: Procopio & Zavaliangos, J. Mech. Phys. Solids 53, 1523–1551 (2005))
- [k] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density (Procopio & Zavaliangos 2005, J. Mech. Phys. Solids 53, 1523) | *"DEM involves simplified contact formulations which are restrictive."* · *"the interactions of neighboring contacts make the problem computational complex, and are usually ignored. As a result, analysis of DEM results should be limited to low relative densities, where such assumptions are expected to be valid (Redanz and Fleck, 2001)."* | p.3 (카드 §11) | [본문] | 회전 강성을 빼는 것도 함께 듦
- [k] 같은 카드 (같은 서지) | *"in the DEM simulations lateral motion of contacting particles with respect to the center-to-center line does not alter the level of interparticle force, despite the potential change in contacting area between particles."* | p.11 (카드 §11) | [본문] | 보기 그림 (Fig. 13) 뿐이고 크기는 재지 않음
- [k] 같은 카드 (같은 서지) | *"DEM models are limited to non-interacting contacts (D ≤ 0.85)."* | p.25 (카드 §11) | [본문] | 2-D 상대밀도

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density (Procopio & Zavaliangos 2005, J. Mech. Phys. Solids 53, 1523) | *"the strong changes in particle geometry due to plastic deformation make the stiffness components coupled and history-dependent, e.g., resistance in rotation about the contact center depends on the degree of prior contact deformation."* | p.3 (카드 §11) | [본문] | —
- [l] 같은 카드 | 우회 = 입자마다 유한요소 · 2D · 질량 키우기 · 맞춘 값 0.  비용 = 800 개 72 시간 · 1600 개 531 시간 (3.0 GHz · 메모리 2 GB PC) | Fig. 2 · 각주 3 (카드 §4-E) | 시간은 [판독] · 기계는 [본문] | 입자를 두 배로 하면 7 배

## m — 받아들일 통찰
- [m] procopio2005_mpfem_2d_multiaxial_compaction_loose_to_high_density | **두 모델을 견주기 전에 여섯 칸을 맞춘다**: 처음 밀도 · E/σ_y · 마찰 · 경계 · 밀도의 정의 (탄성 몫 · 벽 층) · 겹침 δ 의 정의.  이 논문의 2 배는 이 칸들이 다른 채 나왔다.  우리 쪽 = 단계 0 · 단계 3 · 결과 전 대조 항목 | Fig. 4 (카드 §7-2 · §12) | [카드 해석] | —
- [m] 같은 카드 | **마찰 (미끄럼) 의 차는 무작위 배치의 중간 밀도에서 보인다.**  마찰 0 ÷ 0.192 의 응력이 D 0.82–0.88 에서 0.12–0.65 배인데 0.95 에서는 0.93–0.99 배다 → 단계 3 은 끝 점이 아니라 0.82–0.90 의 곡선 전체를 견준다.  우리 쪽 = 단계 3 · 조건 R2 | Fig. 6 (카드 §4-C · §16) | [판독] · [카드 산술] | 크기가 하나인 원판이라 줄 맞춤의 몫이 섞임 · `nezamabadi2024_…` (탄성 · 크기 섞임) 도 0.90 에서 0.80, 0.95 에서 0.90 배
- [m] 같은 카드 | **DEM 에서 MPM 으로 넘기는 때를 접촉 짝이 바뀌는 비율 (1/N_C)·dZ/dD 로 정한다** (봉우리의 몇 % 아래).  우리 쪽 = 후보 A · 단계 5 | Fig. 9b · p.18–19 (카드 §12) | [카드 해석 · 제안] | 밀도 숫자는 2D 라 옮기지 않음
- [m] 같은 카드 | **끝점에 맞춘 항복 세기에 마찰이 섞이는 몫은 끝점의 밀도에 달렸다** (마찰 0 ↔ 0.192 의 차 = D 0.95 에서 1–7 %, 0.88–0.90 에서 20–49 %) → 맞추는 값이 하나면 끝점에 맞추되 마찰을 바꿔 끝점이 움직이는 폭을 함께 적고, 중간의 어긋남도 적어 둔다.  우리 쪽 = 단계 4 · 조건 R5 | Fig. 6 (카드 §4-C · §12) | [카드 해석] | 2D 값이라 우리 순수 SE 끝점 (3D 0.87–0.90) 에 그대로 대지 않음

## n — 논문 에이전트 후보
- [n] Redanz, P., Fleck, N.A., 2001. The compaction of a random distribution of metal cylinders by the discrete element method. Acta Mater. 49, 4325. (원문 목록 그대로) | e — Fig. 4 의 DEM 원전 · 처음 밀도와 접촉식의 δ 정의, 마찰 0 의 두 곡선, 회전의 몫을 확인할 자리 (카드 §14-1 · 14-4 · 14-7) | papers/ 파일 없음 · wishlist 의 "Redanz" 0 건 → 카드 없음
- [n] Xin, X.J., Jayaraman, P., Daehn, G.S., Wagoner, R.H., 2003. Investigation of yield surface of monolithic and composite powders by explicit finite element simulation. Int. J. Mech. Sci. 45 (4), 707. (원문 목록 그대로) | d · 후보 B — 한 가지 가루와 복합 가루의 항복면을 명시 유한요소로 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- [n] (낮음) Zavaliangos, A., 2003. A numerical study of the development of tensile principal stresses during die compaction. Particulate Sci. Tech. 21, 105. (원문 목록 그대로) | R7 — 누르는 동안 입자 안에 생기는 인장 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- (이미 목록에 있음) Martin, Bouvard & Shima 2003 · Fleck 1995 = wishlist · Storåkers, Fleck & McMeeking 1999 = 받을 논문 40번 (같은 날 정리).

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 13 항목 + 오타 넷: 결론이 바뀜 1 (DEM 과의 배수는 접촉 표현만 바꾼 비교가 아님) · 값을 옮길 때 조심 12.
- `harthong2009_high_density_compaction_dem_voronoi_contact_law` L494 의 "카드 없음" 은 이 카드가 올라가면 옛말이 된다.
- `martinbouvard2003_dem_composite_cold_compaction` L43 은 *"Redanz–Fleck 가 소성 시 회전기여 무시가능 확인"* 이라 옮겼는데, 이 논문 Fig. 4b 에 옮겨 그린 Redanz & Fleck 의 다이 곡선은 회전을 막으면 1.29–1.36 배 높다 [판독 · 2D · 마찰 ∞].  원전 카드가 없어 어떤 하중을 두고 한 말인지는 확인하지 못했다.
