# 배치 372 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-288)

카드 = `sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric` (원문 = ASCE 출판본 14 쪽 · Fig. 1–17 · Table 1 · 식 (1)–(15) · 보충 자료를 부르지 않음 · 크롭 52 = 그림 17 + 표 1 + 식 15 + 근거 문단 19 · 판독 원자료 2106 행).
서지 (k · l 인용용) = Sufian A., Artigaut M., Shire T., O'Sullivan C., *Influence of Fabric on Stress Distribution in Gap-Graded Soil*, J. Geotech. Geoenviron. Eng. 147(5) (2021) 04021016, DOI 10.1061/(ASCE)GT.1943-5606.0002487.
⚠ 강성이 같은 탄성 구 · 100 kPa · 흙이다 (LPSCl · NCM 아님).  f_c = 가는 입자 (≤ 0.5 mm) 의 고체 중 부피 분율 · χ = 최대 ÷ 최소 지름 · α_p = 평균 응력 가운데 가는 입자의 몫 · β^cc · β^fc · β^ff = 굵은–굵은 · 가는–굵은 · 가는–가는 접촉의 몫 · e = 간극비 (빈틈 ÷ 고체).  쪽 = PDF 쪽 = 인쇄 04021016-쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (순수 SE 없음 · 두 크기 구의 누른 채 간극비 0.198–0.466 @ 100 kPa 뿐 · Fig. 2(a) [판독]).

## b — 탈압 되돌아옴
이 배치에 없음 (압력을 빼는 단계가 없다).

## c — 항복 · 경도 · 크리프
이 배치에 없음 (입력 탄성값 G 29 GPa · ν 0.2 뿐 · p.3).

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
- [d] sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric | 하중 몫의 정의 둘: α_σ = σ^f/σ (입자 응력 = 접촉력 × (접촉점 − 중심) ÷ 입자 부피) · β_σ^k = σ^k/σ (접촉력 × 가지 벡터를 접촉 종류별로) | 식 (1)–(4) p.5 · 식 (12)–(14) p.9 (카드 §3-0 · §5) | [본문] | 두 상의 강성이 같다
- [d] 같은 카드 | α_p (빽빽함 · 처음) f_c 0.18 → 0.45: χ 5.7 0.071 → 0.527 · 8.0 0.019 → 0.542 · 14.3 0.005 → 0.560.  전단 5 % 뒤 0.059 → 0.442 · 0.021 → 0.450 · 0.006 → 0.546 | Fig. 5 (카드 §4-A) | [판독 ±0.002] | 조건마다 한 번
- [d] 같은 카드 | 두 정의는 α_p = β^ff + w β^fc 로 이어진다.  w = 0.193–0.197 · 0.149–0.153 · 0.087–0.098 (χ 5.7 · 8.0 · 14.3 · f_c 0.30–0.45) ≈ 가는 쪽 지름 ÷ 두 지름의 합 | Fig. 6 · 13 (카드 §4-B) | [카드 산술 · 판독값] | 원문에 없는 식 · 구에서 정확
- [d] 같은 카드 | 같은 시료에서 굵은 쪽 몫이 세는 법에 따라 갈린다: χ 14.3 · f_c 0.35 · 빽빽함 · 처음 0.10 (β^cc) · 0.37 (섞인 접촉을 반씩) · 0.60 (1 − α_p) | 카드 §4-C | [카드 산술 · 판독값] | 반씩 = 우리 상별 virial 의 셈법으로 보이는 것 (`du2025_…` 카드 §7-2 의 풀이 · 우리 한 덤프의 숫자와 맞음 · 스크립트는 열지 않음)
- [d] 같은 카드 | 분율로 나눈 비 α_p ÷ f_c (실제 분율) 는 빽빽하고 f_c ≥ 0.30 인 처음 상태에서 1.07–1.18, 전단 뒤에는 χ 14.3 · f_c 0.45 (1.15) 를 빼고 1 아래.  성긴 시료는 χ 14.3 · f_c 0.45 만 1 을 넘는다 | 카드 §4-D | [카드 산술 · 판독값] | 강성비 1
- [d] 같은 카드 | 저자는 이 자료가 하나로 정해진 문턱 분율을 받치지 않는다고 결론짓는다 (그대로 선다).  빽빽한 χ 14.3 은 처음 상태에서만 f_c 0.25 → 0.30 에 α_p 0.044 → 0.345 로 뛴다 (전단 뒤에는 0.009 → 0.118 → 0.279 로 완만하다) | p.5 · p.12 · Fig. 5(a) (카드 §14-2) | [본문] · [판독] | f_c 다섯 점

## e — 점접촉 법칙의 큰 변형 한계와 대안
이 배치에 없음 (탄성 Hertz–Mindlin · p/G ≈3.4 × 10⁻⁶ [카드 산술]).

## f — MPM 접촉 · 해상도
이 배치에 없음.

## g — 2D → 3D
이 배치에 없음 (3D 계산 · 2D 에 대한 말 없음).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음.

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric | 한 방향 압밀 · 소성 · 강성이 다른 두 상 · 탈압이 없다 → 값은 옮기지 않고 정의와 점검만 옮긴다 | 카드 §0-C · §15 | [카드 해석] | —

## k — DEM 의 한계 (서지: Sufian 외, J. Geotech. Geoenviron. Eng. 147(5) (2021) 04021016)
- [k] sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric | 딱딱한 구 · 점접촉의 한계는 **말 없음.**  계산량의 한계만: *"Shearing was terminated at an axial strain of approximately ε_a = 5.0% due to computational limitations associated with the large system sizes and low strain rates."* | p.3 (카드 §11) | [본문] | 최대 3,290,584 개

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric | **말 없음** (탄성 구뿐) | 전문 (카드 §11) | — | —

## m — 받아들일 통찰
- [m] sufian2021_gap_graded_dem_stress_partition_fine_coarse_fabric | **하중 몫은 AM–AM · AM–SE · SE–SE 셋을 모두 적고, 섞인 접촉을 나눈 법을 밝힌다.**  셋이 있으면 어느 정의로도 바꾼다.  우리 쪽 = 단계 0 · 조건 R1 | 식 (1) · (13) (카드 §4-B · 4-C · 10-3) | [본문] · [카드 산술] | 우리 상별 virial 은 반씩 나눈 값으로 보여 (한 덤프의 숫자로만 확인 · 스크립트는 열지 않음) 1 − α_p 로 읽지 않는다
- [m] 같은 카드 | **두 길로 센 상별 몫이 같은지 본다** (입자에 직접 더한 것 ↔ 접촉 몫 + 팔 비).  값싼 코드 회귀 시험이다.  우리 쪽 = 단계 0 · 후보 D0 | 카드 §10-5 | [카드 제안] | 구 · 접촉점까지의 팔
- [m] 같은 카드 | **입자 응력 분포의 기준선은 1 이 아니라 1 + e 다** (입자 부피로 나눈 응력을 시료 부피로 나눈 응력에 댄다).  우리 쪽 = AM · SE 입자 응력 분포 그림 | Fig. 7 · 식 (1) (2) (카드 §4-E) | [카드 산술] | —
- [m] 같은 카드 | **관례의 관성수 한 값으로 준정적을 판정하지 않는다**: *"several orders of magnitude lower than the quasi-static limit of I = 10⁻³ typically mentioned in the literature, which clearly was not appropriate for the gap-graded samples"*.  속도를 바꿔 내려는 양이 그대로인지 본다.  우리 쪽 = 단계 5 | p.2 (카드 §12-4) | [본문] | I 의 지름 · 시험 결과가 없어 10⁻⁶ 을 베끼지 않는다

## n — 논문 에이전트 후보
- [n] Minh, N., Y. Cheng, and C. Thornton. 2014. "Strong force networks in granular mixtures." Granular Matter 16 (1): 69–78. https://doi.org/10.1007/s10035-013-0455-3 (원문 목록 그대로) | d — 한 방향 압축에서 접촉 종류별 응력 몫 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] de Frias Lopez, R., J. Silfwerbrand, D. Jelagin, and B. Birgisson. 2016. "Force transmission and soil fabric of binary granular mixtures." Géotechnique 66 (7): 578–583. https://doi.org/10.1680/jgeot.14.P.199 | d — 접촉 종류별 몫 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] Shire, T., C. O'Sullivan, K. Hanley, and R. J. Fannin. 2014. "Fabric and effective stress distribution in internally unstable soils." J. Geotech. Geoenviron. Eng. 140 (12): 04014072. https://doi.org/10.1061/(ASCE)GT.1943-5606.0001184 | d — 응력 감소 계수의 정의 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] Zhou, W., W. Wu, G. Ma, T. Tat Ng, and X. Chang. 2018. "Undrained behavior of binary granular mixtures with different fines contents." Powder Technol. 340 (Dec): 139–153. https://doi.org/10.1016/j.powtec.2018.09.022 | d — 접촉 종류별 응력–힘–직물 (카드 §17) | papers/ 파일 없음 → 카드 없음
- [n] Da Cruz, F., S. Emam, M. Prochnow, J.-N. Roux, and F. Chevoir. 2005. "Rheophysics of dense granular materials: Discrete simulation of plane shear flows." Phys. Rev. E 72 (2): 021309. https://doi.org/10.1103/PhysRevE.72.021309 | m — 관성수의 정의와 준정적 한계 (카드 §12-4) | papers/ 파일 없음 → 카드 없음
- (이미 후보에 있음) Shire · O'Sullivan · Hanley 2016, Granular Matter 18, 52 = 받을 후보 목록에 있음 → 다시 올리지 않는다.

## 카드 문제
- 새 카드의 원문 문제는 카드 §14 에 있다: 결론이 바뀜 1 (Fig. 13 캡션의 윗줄과 아랫줄이 뒤바뀜) · 값을 옮길 때 조심 10 ("완만한 전이" 가 χ 14.3 빽빽한 시료의 처음 상태에 맞지 않음 등) · 오타 묶음.
- 다른 카드에서 정의를 더 적어 두면 좋을 자리 (틀린 곳이 아니다 · 고치지 않았다): `du2025_dem_fem_force_chain_collector_damage_calendering` 394 줄이 우리 상별 virial 을 "식 9 꼴" 이면서 "(a) + ½ × AM–SE 몫" 이라고 적었다.  그 카드 226 줄의 식 9 에는 1/(2V) 가 있어, r 이 두 입자의 위치라면 쌍의 몫을 ½ 씩 주는 꼴이라 두 말이 맞는다.  341 줄처럼 중심 → 접촉점의 팔로 읽으면 반지름이 같을 때만 맞는다.  원문의 r 정의 확인이 남았다.
