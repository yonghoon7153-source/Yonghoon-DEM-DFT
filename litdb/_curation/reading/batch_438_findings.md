# 배치 438 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-30 · 듀엣3 · N-354)

카드 = `shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial` (원문 = 출판사 PDF 22 쪽 · Fig. 1–27 · Table 1–2 · 식 1–34 · 크롭 83 = 그림 27 + 표 2 + 식 34 + 근거 문단 20 · 판독 3358 행 · SI 없음 (원문이 부르지 않음) · 공개 원자료 없음).
서지 = Shi Q., Liang W., Jin Y.-F., Yin Z.-Y., Chen X., *Numerical Investigation of Mechanical Response of Sand-Rubber Mixture by Material Point Method*, Int. J. Numer. Anal. Methods Geomech. 49 (2025) 2783–2804, DOI 10.1002/nag.4011.
⚠ 결과 숫자는 거의 모두 그림에서 읽은 것이다 (인쇄값은 입력값과 계산 조건뿐). 배치 하나 · 2D · 탄성 · 누르는 중. 쪽 = PDF 쪽 (인쇄 쪽 − 2782).

---

## a — 순수 SE 압력별 기공
이 배치에 없음.

## b — 탈압 되돌아옴
이 배치에 없음 (압력을 빼는 단계가 없다).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (재료는 neo-Hookean 탄성 하나).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 고무 0 → 50 % 에서 1D 판 힘이 86.5 → 7.1 kN (ε 0.218 · 두께 1 m 로 읽음) 으로 준다. 상별 하중 몫은 없다 | Fig. 14 | [판독 ±0.4 kN] | 섞음은 실험이나 다른 계산과 숫자로 견주지 않았고 배치가 하나다 · 비를 옮기지 않는다
- [d] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 뜬 알갱이를 뺀 배위수는 1D 끝에서 3.80–3.88 로 고무 몫 (0–50 %) 에 거의 매이지 않는다. 종류별 배위수는 무작위로 섞었을 때의 값과 접촉 수의 셈 오차 1.7 배 안에서 같다 | Fig. 17 · 25 · p.11 · p.19 | [판독] · [카드 산술] | 저자는 앞 연구 둘과 반대라고 적고 (p.11), 고무가 모래의 미끄럼을 막은 것으로 풀이한다 · 배치 하나

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 고무 알갱이 하나를 ε 12.6 % 까지 눌러 유한요소와 견줌: 힘이 1.01–1.12 배 (ε 1.5–5 %) → 0.98–0.99 배 (10.5–12.4 %) | Fig. 6 | [판독] | 지름당 물질점 ≈57 개 · 해상도를 바꾼 시험 없음 · ε 1.5 % 아래는 신호가 작아 뺐다

## f — MPM 접촉 · 해상도
- [f] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 겉면 물질점을 반지름 = 처음 간격의 절반인 원으로 보고 겹침에 스프링 힘을 준다. 구름 저항 · 접착 없음. 저자가 쓴다고 적은 것은 스프링 (식 28 · *"the linear force-displacement contact model is used"*) 이고 침투 되돌림 (식 23) 도 함께 인쇄돼 있다 | p.4–5 · 식 19–30 · Fig. 1c | [본문] | k_N 의 값 · 두께 없음 · 마찰 상한의 법선 힘은 식 23 으로 준다고 적음 · 접선 힘이 강성 × 속도 · 힘을 마디로 옮기는 식 없음
- [f] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | Hertz: 접촉 반폭이 격자 6.8 칸일 때 압력 +0.6…−2.8 %, 가장자리 한 점 +37 % | Fig. 3 | [판독] | 저자도 가장자리의 차를 해상도 탓이라 적는다 (p.5)
- [f] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 섞음 계산의 해상도: 작은 알갱이 지름당 격자 10 칸 (dx 2 mm · p.7) · 물질점 ≈38 개 (≈1170 개/알갱이) | p.7 · Fig. 16a | [본문] · [판독] | 격자 수렴 시험 없음
- [f] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | "multiple meshes" 는 초록 · 서론 · 결론의 말뿐이다. 맞닿은 알갱이의 점 사이가 격자 한 칸의 1/4 이라 그림은 격자가 나뉜 것과 맞는다 | p.1 · p.2 · p.19 · Fig. 16a | [본문] · [카드 해석] | 구현 설명 없음

## g — 2D → 3D
- [g] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 2D 원판만 풀었다고 적고 3D 는 다음 일로 둔다. 2D 값을 3D 로 옮기는 말은 없다. 2D 등가 물성 (λ̃ = 2μ̃) 은 비압축 고무의 평면응력 값이라 알갱이 넓이가 준다 (끝에서 −7 % · 이축 · 고무 50 %) | p.6 · p.20 · Fig. 22 | [본문] · [판독] · [카드 산술] | 원문은 plane strain 이라 부른다

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (처음부터 MPM. DEM 에서 온 것은 접촉 식과 막의 참고값뿐이다).

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | "biaxial shear" 는 위판을 내리고 옆 압력을 일정하게 둔 압축이다. 판을 옆으로 끄는 전단이 아니다 | p.11 · Fig. 18 | [본문] | 롤프레싱의 전단 자료가 아니다
- [j] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 축 응력까지 맞춘 등방 압밀 단계가 없다: ε 0 에서 막은 이미 휘어 있으나 (Fig. 22a) 판 힘은 0–0.4 kN 이다. 옆 압력을 판보다 먼저 거는지는 적혀 있지 않다 | p.13 · Fig. 20–23 | [본문] · [판독] | 등방 가압으로 쓰려면 판을 힘으로 모는 조절을 더해야 한다
- [j] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial | 1D 압축에는 접촉 방향의 그림이 없어 일축 ↔ 이축의 방향 차를 말할 수 없다 | 본문 전수 | [미확인] | 두 하중을 같은 채움에서 견준 것도 없다

## k — DEM 의 한계
- [k] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial (Shi 외 2025, Int. J. Numer. Anal. Methods Geomech. 49, 2783) | *"the majority of DEM-based studies on SRM simply treat rubber grains as rigid particles yet with lower stiffness compared to sand grains, and cannot capture the evolving morphology of rubber grains in a realistic setting"* | p.2 | [본문] | 문헌을 든 문장 (원문 ref 15 · 16) 이고 계산으로 보인 것이 아니다

## l — 소성변형이 왜 어려운가
- [l] shi2025_mpm_sand_rubber_mixture_deformable_grains_dem_like_contact_biaxial (Shi 외 2025, Int. J. Numer. Anal. Methods Geomech. 49, 2783) | 소성은 말 없음. 큰 변형에 대해서는 유한요소의 *mesh distortion* 과 여러 물체 접촉의 비용, 입자를 묶어 만드는 DEM 의 *"prohibitively high computational costs"* 를 든다 | p.2 | [본문] | MPM 을 고르는 까닭으로 든 말

## m — 받아들일 통찰
- [m] 옆 압력은 물질점 10 겹의 탄성 막 바깥 겹에 면에 수직으로 걸고, 등방으로 쓰려면 위판도 힘으로 몬다 · 단계 2 · 근거 = p.11 · Fig. 19b [본문] · 막의 2D 영률 ÷ 옆 압력 5–15 [카드 산술] · 저자도 막의 굳기를 되풀이 시험으로 정했다고 적으므로 (p.11) 탄성 블록 하나로 막이 압력을 먹지 않는지 먼저 본다
- [m] 접촉 방향의 통계에는 접촉 수와 셈 오차 (≈1/√(2N)) 를 같이 적는다 · 단계 7 · 흐름 밖: 가압 방식 비교 · 근거 = 이 논문의 접촉 200 개 남짓으로는 0.07 아래의 차를 가를 수 없다 (값 하나 ±0.05 · 카드 §4-G [카드 산술] · 접촉이 서로 무관하다는 전제)
- [m] 종류별 배위수는 무작위 섞음의 값과 나란히 적고 남는 몫만 물성의 효과로 본다 · 단계 7 · 근거 = 카드 §4-F [카드 산술] · 크기가 다른 입자에서는 개수 몫 대신 겉넓이 몫으로 바꿔야 한다
- [m] 판과 옆 압력이 한 일 ≥ 저장된 변형 에너지를 산출물 점검에 넣는다 · 단계 0 · 근거 = 카드 §14-8 [카드 산술 · 두께를 1 m 로 읽음]

## n — 논문 에이전트 후보
- [n] H. Chen, S. Zhao, J. Zhao, and X. Zhou, "DEM-Enriched Contact Approach for Material Point Method," Computer Methods in Applied Mechanics and Engineering 404 (2023): 115814 (원문 ref 47) | f — 물질점에 DEM 접촉을 얹는 법의 구현 | 카드 없음 확인
- [n] M. Wu, Y. Fan, J. Wang, and Z. Y. Yin, "Modeling a Flexible Membrane for Triaxial Tests With Coupled FDM–DEM: Considering Realistic Particle Shape Effects," International Journal of Geomechanics 24, no. 8 (2024): 04024155 (원문 ref 60) | j — 막 끝의 고정 · 점당 넓이 | 카드 없음 확인
- [n] T. L. Vu, J. Barés, S. Mora, and S. Nezamabadi, "Numerical Simulations of the Compaction of Assemblies of Rubberlike Particles: A Quantitative Comparison With Experiments," Physical Review E 99, no. 6 (2019): 062903 (원문 ref 46) | e — 검증 (b) · (c) 의 원자료 | 카드 없음 확인
- [n] Z. Hu, Y. Shi, N. Guo, and Z. Yang, "Micromechanical Investigation of the Shear Behaviors of Sand–Rubber Mixtures Using a Multibody Meshfree Method," Granular Matter 24, no. 3 (2022): 73 (원문 ref 28) | d — 같은 섞음을 다른 방법으로 푼 자료 | 카드 없음 확인

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론이 바뀜 3 (알갱이별 격자는 이름뿐 · "더 고른 접촉 힘" 에 힘의 자료 없음 · 섞음 미검증) · 값을 옮길 때 조심 7 (막 쪽의 힘이 작다는 말의 범위 · 2D 등가 물성의 이름 · 막 끝 · 처음 채움 · 변형 에너지 · 옆 압력의 효과 문장 · 접촉 식) · 오타 수준 (그림 이름표와 캡션 · 단위 · 식 13 · 14).
- 다른 카드에서 본 틀린 곳: 이번에 연 이웃 카드에서는 찾지 못했다.
