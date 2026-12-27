# 배치 386 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-27 · 듀엣2 · N-302)

카드 = `harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem` (원문 = 본문 PDF 12 쪽 · Fig. 1–15 · 식 1–12 · 각주 2 · 표 없음 · 보충 자료 · 부록 · 영상을 부르지 않음 · 크롭 47 = 그림 15 + 식 12 + 근거 문단 20 · 판독 원자료 `digitized.csv` 1307 행).
서지 (k · l 인용용) = Harthong B., Jérier J.-F., Richefeu V., Chareyre B., Dorémus P., Imbault D., Donzé F.-V., *Contact impingement in packings of elastic–plastic spheres, application to powder compaction*, Int. J. Mech. Sci. 61, 32–43 (2012), DOI 10.1016/j.ijmecsci.2012.04.013.
⚠ 재료 = **납 물성의 같은 크기 구 (3D · 굳음 있음)** · 황화물 · 활물질 · 실험 없음. 배수는 모두 그림 판독과 카드 산술이다. 쪽 = 인쇄 쪽 (PDF 쪽 + 31).

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (납).

## b — 탈압 되돌아옴
이 배치에 없음 (단조 재하만 · 접촉식의 탄성 제하 강성은 물리 값보다 낮춘 값 · p.36).

## c — 항복 · 경도 · 크리프
- [c] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem | 입자 재료 (입력): E 10,000 MPa · ν 0.435 · σ = 20.5 ε^(1/4.16) MPa | p.33 · 식 1 · 2 (카드 §4-A) | [본문] | 납 · 처음 항복값과 경도 없음
- [c] 같은 카드 | 외톨이 접촉의 평균 압력 ÷ σ0 (완전 소성 m ∞): h/R 0 · 0.1 · 0.2 · 0.5 · 1 에서 2.70 · 2.29 · 2.01 · 1.51 · 1.22 (닮음 접촉식은 3.0 으로 일정). 굳는 납 (m 4.16) 은 1.1–1.2 로 거의 평평 | Fig. 11b · p.39 (카드 §4-F) | [판독 ±0.02] | 이웃 접촉이 없는 상태 · h = 겹침 전체

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (한 재료 · 같은 크기).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem | 접촉 하나의 힘에서 독립 ↔ 간섭의 경계는 0.85 가 아니라 **0.7** — 단순 입방 격자의 힘이 외톨이 접촉과 갈라지는 자리 등방 h/R ≈ 0.18 (D 0.695) · 다이 ≈ 0.50 (0.698) + 32 구 단면의 소성 변형 띠 | p.40 · Fig. 13 · 14a (카드 §0 · §4-B) | [본문] | 기준 (몇 %) 이 적혀 있지 않음 · 32 구에서 고른 접촉 하나는 0.70 에서 1.04 배뿐이고 [판독] 저자는 0.8 위에서 뚜렷이 는다고 적음 (p.38) · 앞 논문 (`harthong2009_…`) 은 같은 꼴의 곡선을 ≈ 0.15 · ≈ 0.35 (D 0.66 · 0.63) 로 읽음 (카드 §14-1)
- [e] 같은 카드 | 같은 h/R 에서 격자 ÷ 외톨이의 힘 (MPFEM 끼리): D 0.70 · 0.80 · 0.85 · 0.90 = 등방 1.23 · 1.55 · 1.77 · 2.1, 다이 1.13 · 1.32 · 1.47 · 1.7. 32 구 등방에서 고른 접촉 하나 1.04 · 1.27 · 1.44 · 1.7. 10–20 % 벌어지는 D 는 격자 0.66–0.75, 그 접촉 하나 0.72–0.78 (낮은 밀도의 0.94 를 1 로 다시 잡으면 0.70–0.75) | Fig. 7 · 10 · 14 (카드 §4-C) | [판독] · [카드 산술 ±0.04] | 납 · 같은 크기 · 원문은 배수를 적지 않음
- [e] 같은 카드 | 닮음 접촉식 (Storåkers) DEM 의 **평균 벽 응력**은 약 0.85 까지 맞는다 (같은 쪽에서 0.9 라고도 적음). 세 벽 평균 DEM ÷ MPFEM = 1.16 (0.70) · 1.05 (0.80) · 0.96 (0.85) · 0.80 (0.90) · 0.57 (0.95) | p.36 · 38 · 41 · Fig. 6 (카드 §4-D) | 한계는 [본문] · 비는 [판독 · 카드 산술 · 0.80 아래 ±10–15 %] | 32 구 · 다이 · 마찰 0.1 · 대표 시료 아님 (p.36)
- [e] 같은 카드 | 평균이 맞는 저자의 까닭: ① 식이 접촉마다 크게도 작게도 주어 평균으로만 맞음 (p.38) ② 0.85 라는 한계는 큰 눌림에서 식이 힘을 크게 주는 탓이라고 적음 (p.41). 접촉 간섭과 상쇄한다는 말은 단순 입방 격자 (Fig. 14) 를 두고 한 것 (p.40). 닮음 접촉식 DEM 의 국소 정보는 0.5–0.6 에서도 믿을 것이 못 됨 (p.38) | p.38 · 40–41 (카드 §6-4 · §7) | [본문] | 두 몫을 벽 응력에서 가른 셈은 없음 · 식 ÷ MPFEM 이 D 0.85 에서 격자 등방 2.03 ÷ 1.77 = 1.14, 격자 다이 1.65, 32 구에서 고른 접촉 하나 1.39 [판독 · 카드 산술]
- [e] 같은 카드 | 간섭이 없는 외톨이 접촉에서도 닮음 접촉식은 h/R 0.1 부근부터 벗어난다 (힘의 비 0.1 · 0.2 · 0.5 에서 납 1.5 · 1.8 · 2.4). 32 구의 평균 h/R 은 D 0.8 에서 0.21 (등방) · 0.25 (다이), 최대 0.42 · 0.73 | p.38–39 · 41 · Fig. 10 (카드 §4-E · §4-F) | 한계와 눌림은 [본문] · 비는 [판독 · 카드 산술] | 처음 D 0.48 이라 더 빽빽하게 시작한 충전과는 같은 D 의 눌림이 다름
- [e] 같은 카드 | 대안 = 국소 고체 분율을 넣은 식 (S1(h) + S2(ρ_ij) · FE 에서 맞춘 숫자 열 개 + 기준 밀도 0.52) · 견준 끝 벽 응력 0.95 · 접촉 하나 0.98 | p.35–36 · 식 6–10 (카드 §5-2 · §4-G) | [본문] | 같은 크기 · 같은 재료의 구 전용 · Z 벽은 0.95 에서 응력 +26 % · 밀도로는 0.02 이름 [판독]

## f — MPM 접촉 · 해상도
- [f] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem | (MPM 아님 · 입자별 유한요소) 구마다 2 차 사면체 2600 요소 · 벌점 접촉 · 접촉 넓이의 계단은 메시가 모자라서라고 적음 (힘에 대한 말은 아님) | p.33 · 39 (카드 §5-1) | [본문] | 수렴 시험 없음

## g — 2D → 3D
말 없음 (MPFEM 이 2D 에서 먼저 나왔다고만 · p.33).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
이 배치에 없음 (DEM 으로 만든 처음 배치를 MPFEM 과 DEM 이 함께 씀 · p.34).

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem | 32 구는 대표 시료가 아니고 주기 경계가 없어 모서리 효과가 크다 | p.36 · 41 (카드 §15) | [본문] | —
- [j] 같은 카드 | 접선 · 회전의 식이 단순해 입자의 움직임은 맞지 않을 수 있고, 치우친 하중에서 두 방법이 맞는지는 열린 물음이다 | p.36 · 42 (카드 §6) | [본문] | —

## k — DEM 의 한계 (서지: Harthong et al., Int. J. Mech. Sci. 61, 32–43 (2012))
- [k] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem (Harthong 외 2012, Int. J. Mech. Sci. 61, 32) | *"contact impingement cannot be neglected at a relative density as low as 0.7 if a local, contact-scale analysis is aimed for (such as density distribution for instance)"* | p.32 (카드 §11) | [본문] | 국소 · 접촉 하나의 이야기
- [k] 같은 카드 (같은 서지) | *"This seems to indicate that the limit between independent and interacting contacts should be 0.7 rather than 0.85 as commonly assumed."* | p.40 (카드 §11) | [본문] | 단순 입방 격자의 힘과 32 구 단면 그림이 근거 · 바로 다음 문단이 격자의 상쇄를, p.41 이 평균 응력의 0.85 를 적음 — 떼어 인용하지 않는다
- [k] 같은 카드 (같은 서지) | *"Storåkers's model thus leads to valuable predictions for the average stresses at the macroscopic scale, but not for the local contact forces, as Fig. 7 shows."* | p.41 (카드 §11) | [본문] | —
- [k] 같은 카드 (같은 서지) | *"local information such as for example, distribution of relative density, should not be expected to be reliable for relative densities as low as 0.5 or 0.6"* | p.38 (카드 §4-B) | [본문] | 닮음 접촉식 DEM 에 대한 말

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem (Harthong 외 2012, Int. J. Mech. Sci. 61, 32) | *"the deformation of the particles can no longer be considered as localized, and the contact zones cannot be supposed independent"* | p.34 (카드 §11) | [본문] | 높은 밀도에서
- [l] 같은 카드 | 우회 = 겹침에 국소 고체 분율 (Voronoi 셀) 하나를 더한 접촉식 · 맞춘 숫자 열 개 (FE 단순 입방) · 비용 숫자 없음 | p.35–36 (카드 §5-2 · §11) | [본문] | MPFEM 은 현실적인 입자 수에 너무 비싸다고만 적음 (p.33)

## m — 받아들일 통찰
- [m] harthong2012_contact_impingement_elastic_plastic_spheres_high_density_dem_mpfem | **평균 (응력 · 기공) 과 국소 (접촉 힘 · 하중 몫 · 밀도 분포) 를 따로 판정한다.** 평균이 맞는 것이 국소의 근거가 되지 않는다. 우리 쪽 = 단계 0 · 후보 D0 · 조건 R1 · R5 | Fig. 6 · 7 · 14 (카드 §4-D · §12) | [카드 해석] | 크기는 납 · 닮음 접촉식의 것
- [m] 같은 카드 | **입자마다 radical Voronoi 고체 분율을 재는 진단** — 접촉 가운데 ρ_ij 0.7 · 0.85 를 넘는 몫을 설명 값으로 적는다. 우리 쪽 = 단계 0 · D0 | p.34–35 (카드 §12) | [카드 해석 · 제안] | 셀은 크기가 섞여도 정의되지만 힘을 고치는 식은 같은 크기용
- [m] 같은 카드 | **외톨이 압축 → 단순 입방 등방 → 단순 입방 다이** 의 세 힘 곡선을 단위 시험으로 쓴다. 우리 쪽 = U1 · 단계 3 | Fig. 8 · 14 (카드 §12) | [카드 해석 · 제안] | 기준 곡선은 우리 물성의 유한요소로 다시 낸다

## n — 논문 에이전트 후보
- [n] Jerier J-F, Harthong B, Richefeu V, Chareyre B, Imbault D, Donze F-V, et al. Study of cold powder compaction by using the discrete element method. Powder Technol 2011;208(2):537–41. (원문 목록 그대로) | e — 같은 32 구 · 마찰 0 의 등방과 다이 (카드 §17) | papers/ 파일 없음 · wishlist 의 "Jerier" 0 건 → 카드 없음
- [n] Harthong B, Dorémus P, Imbault D. The study of relations between loading history and yield surfaces in powder materials using discrete finite element simulations. J Mech Phys Solids 2012;60:784–801. (원문 목록 그대로) | 후보 M0 · 단계 6 — 하중 방향을 바꿀 때의 항복면 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- [n] Skrinjar O, Larsson P-L. On discrete element modelling of compaction of powders with size ratio. Comput Mater Sci 2004;31:131–46. (원문 목록 그대로) | d · e — 크기비가 있는 DEM 압밀 | papers/ 파일 없음 · wishlist 0 건 → 카드 없음
- (이미 목록에 있음) Martin, Bouvard & Shima 2003 · Frenning 2008 = wishlist.

## 카드 문제
- 카드 문제 없음 (새 카드). 원문 문제는 카드 §14 에 9 항목 + 오타 셋: 결론이 바뀜 1 (0.7 의 기준이 없고 앞 논문의 자리와 다름) · 값을 옮길 때 조심 6 · 오타 수준 2.
- `clemmer2024_bpm_elastic_grain_compaction_beyond_jamming` L348 의 "카드 없음" 은 이 카드가 올라가면 옛말이 된다.
