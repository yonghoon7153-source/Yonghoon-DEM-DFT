# 배치 353 정독 근거 (새 카드 1 장 · 원문에서 직접 · 2026-12-24 · 듀엣2 · N-269)

카드 = `audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface` (원문 = 출판본 PDF 14 쪽 · Fig. 1–9 · Table 1 · 식 1–9 · 보충 자료 · 부록 · 영상을 부르지 않음 · 그림 크롭 39 = 그림 9 + 표 1 + 식 9 + 근거 문단 20 · 판독 원자료 684 행).
서지 (k · l 인용용) = Audry N., Harthong B., Imbault D., *The mesoscale mechanics of compacted ductile powders under shear and tensile loads*, J. Mech. Phys. Solids 192, 105807 (2024), DOI 10.1016/j.jmps.2024.105807.
⚠ 재료 = **납 물성의 모형 구** (E 10 GPa · 처음 항복 5 MPa) · 황화물 · 활물질 없음 · 3D 입자별 유한요소.  강도 숫자는 본문에 인쇄돼 있지 않아 모두 그림 판독이다.  쪽 = PDF 쪽 = 인쇄 쪽.

---

## a — 순수 SE 압력별 기공
이 배치에 없음 (황화물이 아니다).  납의 상대밀도 ↔ 누른 응력 열 점은 카드 §4-B 에 있다.

## b — 탈압 되돌아옴
- [b] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | 등방으로 상대밀도 0.91 까지 눌렀다 평균 응력 0 까지 빼면 부피 +0.26 % (γ 10) · 부피당 접촉 면적 Γ −1.3 % (γ 10) · −2.4 % (γ 1) | Fig. 3 · 4a (카드 §3-1 · §4-D) | [카드 산술 · 판독] | 납은 E/σ₀ 가 2000 이라 탄성 회복이 거의 없다 · 저자는 되돌아온 양을 보고하지 않았다 · 부피와 Γ 는 빼기 끝점에서 다시 거는 길에서 읽었다 · 기공으로는 9.0 → 9.2 %
- [b] 같은 카드 | 부착이 없으면 다 뺐을 때 접촉 면적이 0 까지 준다 (*"contact areas decrease down to zero in the case of full unloading"*) · 부착이 있으면 남는다 | p.9 (카드 §6-5 · §11) | [본문] | 부착 없는 계산의 숫자는 없다
- [b] 같은 카드 | 빼기를 변위로 정해 주어 끝점이 0 이 아니다: 평균 응력 −4.3 MPa (본문은 *"close to zero"*) | p.4 · Fig. 4a (카드 §14-4) | [판독] · 문장은 [본문] | 탈압 뒤 상태로 쓰지 말고 평균 응력 0 을 지나는 곳을 쓴다

## c — 항복 · 경도 · 크리프
- [c] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | 납 입자 (입력): 처음 항복 5.0 MPa · σ_y = 5.0 + 15.5 ε_p^0.35 MPa · E 10,000 MPa · ν 0.435 · 점성은 일부러 뺐다 | Table 1 · 식 3 · p.4 (카드 §4-A) | [본문] | Chen 외 2007 의 납 시료 값을 옮긴 것
- [c] 같은 카드 | 일축 항복과 잇는 환산: 돌기 끝 평균 응력 p₀ = 3σ₀ (*"assuming perfect plasticity"*) | p.4 (카드 §3-1) | [본문] | 입자 몸통은 경화하는데 돌기는 경화하지 않게 두었다
- [c] 같은 카드 | 압분체의 일축 압축 항복 (γ 10): 다이 1.00 → 7.13 MPa (상대밀도 0.67 → 0.89) · 등방 1.15 → 7.81 MPa (0.70 → 0.95) | Fig. 8b (카드 §4-B) | [판독 ±0.015] | 뺀 뒤 다시 누른 값 · γ 1 이면 등방 0.91 에서 ≈1.4 ± 0.3 (γ 10 은 5.68)

## d — 단단한 입자 · 무른 입자 하중 몫 · 재밍
이 배치에 없음 (한 재료).

## e — 점접촉 법칙의 큰 변형 한계와 대안
- [e] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | DEM 은 노드 하나가 단단한 입자라 *"moderate relative densities"* 까지였다고 적고, 고밀도로 넓힌 DEM 으로 Harthong 2009 · Persson & Frenning 2015 · Garner 2018 · Giannis 2021 · Zunker & Kamrin 2024 를 든다 | p.2 (카드 §11) | [본문] | 깨지는 밀도의 숫자 없음 · 대안끼리 견준 자료와 맞춘 값의 수 없음

## f — MPM 접촉 · 해상도
이 배치에 없음 — MPM 은 서론에서 형제 방법으로 이름만 든다 (Nezamabadi 외 · Vu 외 · p.2).  메시가 충분하다는 근거도 앞 논문으로 미뤘다 (p.3).

## g — 2D → 3D
말 없음 (처음부터 3D · 카드 §11).

## h — DEM 에서 FE · MPM 으로 넘긴 선례
- [h] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | DEM (YADE) 으로 만든 무작위 배치 346 입자를 유한요소 (ABAQUS) 로 넘겨 누르기 전체를 유한요소로 푼다 | p.3 (카드 §5-1) | [본문] | 넘긴 때의 상대밀도는 적혀 있지 않다 (변형률로 되짚으면 ≈0.55 [카드 산술 · 카드 §4-I])

## i — 복합 양극 압력별 기공
이 배치에 없음.

## j — 카드가 스스로 적은 한계 중 가압 · 탈압과 닿는 것
- [j] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | 접촉 면적의 합 Γ 는 탄성 변형에 크게 흔들려 **부착이 있는 접촉에서만 뜻이 서고**, 접촉면의 방향을 담지 못한다 — 저자가 든 두 약점.  한계에 닿기 전까지의 분리 신호 (≈0.5–1.8 %) 가 탄성 변동 (1.3–2.4 %) 과 같은 크기다 | p.6 · p.9 (카드 §4-D · §6-5) | [본문] · 크기는 [카드 산술] | 등방 0.91 한 상태
- [j] 같은 카드 | 접촉이 떨어질 때 쓰는 에너지를 셈에서 뺐다 (*"neglected for practical reasons"*) → 인장 · 큰 전단에서는 항복 기준이 걸리지 않는다 | p.5–6 (카드 §5-6) | [본문] | 항복면과 한계면이 다른 기준으로 그려져 있다
- [j] 같은 카드 | 명시 동역학의 잡음 때문에 응력 · 변형률 증분이 *"very inaccurate"* 해서 2 차 일로 안정성을 판정하지 못했다 | p.10 (카드 §6-6) | [본문] | —
- [j] 같은 카드 | 둘레 입자의 변위를 정해 주는 속 입자 50 개 시료 · 시료를 바꾼 되풀이 미기재 → 균열이 한곳에 모이는 파괴와 흩어짐을 모른다 | p.3–4 (카드 §14-10 · §15) | 앞은 [본문] · 뒤는 [카드 해석] | 입자 수의 근거는 Audry 외 2023 으로 미뤘다

## k — DEM 의 한계 (서지: Audry et al., J. Mech. Phys. Solids 192, 105807 (2024))
- [k] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface (Audry, Harthong, Imbault 2024, J. Mech. Phys. Solids 192, 105807) | *"The limitation of DEM stands in its intrinsic discretisation principle, i.e., a node represents an individual element which therefore remains rigid. As a result, the above-cited studies were limited to powder compaction up to moderate relative densities, in which particles remained more or less intact, i.e., with limited deformation and without breakage."* | p.2 (카드 §11) | [본문] | 밀도의 숫자가 없다 · 바로 다음 문장에서 그 한계가 *"was extended since then"* 이라 적는다 → 이 문장만 떼어 "DEM 은 고밀도를 못 한다" 로 옮기지 않는다

## l — 소성변형이 왜 어려운가 (서지: 같은 논문)
- [l] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface (Audry, Harthong, Imbault 2024, J. Mech. Phys. Solids 192, 105807) | 까닭 = 비용: *"In general, the MPFEM provides a wealth of information but its computational cost is high. However, it is naturally suitable for multi-domain parallelisation."* · 공정 모델로 쓰면 *"it would currently require unreasonable computational power"* | p.2 (카드 §11) | [본문] | 시간 · 요소 수의 숫자 없음
- [l] 같은 카드 | 우회 = 입자마다 유한요소로 직접 풀되 346 입자로 줄이고, 납의 점성을 빼고, 분리 소산은 셈에서 뺐다.  맞춘 값 0 (γ 는 가정한 하한 · 상한) · 부착 법칙의 실험 검증은 이 논문에 없다 | p.3–6 (카드 §5 · §11) | [본문] | 철 분말과는 *"in a very qualitative and cautious way"* 비교만 (p.10)

## m — 받아들일 통찰
- [m] audry2024_mpfem_compacted_ductile_powder_shear_tensile_yield_surface | **제작압별 결합 세기는 접촉이 겪은 최대 법선 응력 하나로 넘긴다.**  α = σ_max/(p₀ + σ_max) 로 떼는 일을 무게 주고, 떨어지면 α 를 0 으로 되돌린다 → 접촉마다 기억할 값은 최대 응력 하나다.  우리 쪽 = 후보 D0 · 후보 A′ · 조건 R3 | 식 4 · p.4 · p.5 (카드 §5-4 · §12) | [본문] · 쓰임은 [카드 해석] | p₀ 를 3σ_y (0.90 GPa) 로 두느냐 Heckel P_y (138 MPa) 로 두느냐에 따라 300 → 600 MPa 의 증가가 1.6 배 ↔ 1.2 배로 갈린다 [카드 산술] · 저자는 낮은 밀도의 부착에는 이 식만으로 모자랐다고 읽는다 (p.10 · 카드 §14-14) · 구 접촉으로 옮긴 검증은 없다
- [m] 같은 카드 | **법선 부착의 세기는 누른 끝 응력에 거의 안 보인다.**  γ 를 10 배 바꿔도 등방으로 상대밀도 0.91 까지 누른 끝 응력은 1 % 만 다르고, 일축 압축은 ≈4 배 · 일축 인장은 ≈14 배 벌어진다 → 접촉 표현을 견주는 시험에는 뺀 뒤 다시 당기는 팔이 하나 있어야 한다.  우리 쪽 = 단계 3 · 단계 4 · 결과 전 대조 항목 (순서만) | Fig. 3 · 8b (카드 §4-C · §10-3) | [판독] | 납 · 등방 0.91 한 상태 · 마찰 0.1 고정이라 미끄럼을 막았을 때의 차이는 모른다
- [m] 같은 카드 | **빼기의 끝을 (평균 응력, 편차 응력) 로 적는다.**  변위로 빼면 평균 응력이 0 을 지나 인장으로 넘어간다 (이 논문의 끝점 −4.3 MPa = 인장 정점의 3 분의 2).  강도는 "변형을 정해 걸고, 정점이 있으면 정점, 없으면 평탄부" 로 결과 전에 정의한다.  우리 쪽 = 단계 6 · U3 · 단계 0 | p.4 · p.9 · Fig. 4 (카드 §12 · §14-4) | [본문] · [판독] | —
- [m] 같은 카드 | **접촉 면적의 합이 아니라 떨어진 접촉의 면적과 방향을 센다.**  합 (Γ) 은 한계에 닿기 전까지 탄성 변동에 묻히고, 같은 Γ 에서도 γ 에 따라 등방 인장 한계가 0.44 ↔ 6.45 MPa 로 갈린다.  우리 쪽 = 단계 6 · 단계 7 (접촉 지표) | Fig. 3 (카드 §4-D · §12) | [카드 해석] | 탄성 회복이 큰 LPSCl 에서는 더 묻힐 것이라는 말은 추론이다

## n — 논문 에이전트 후보
- [n] Audry, N., Harthong, B., Imbault, D., 2024. Numerical modelling of contact adhesion in a random assembly of elastic–plastic particles. Int. J. Solids Struct. 295, 112826. DOI 10.1016/j.ijsolstr.2024.112826 (원문 목록 그대로) | b · m — 이 논문이 쓴 접촉 법칙의 구현 세부가 여기 있다고 적었다 (p.4).  분리할 때의 응력–틈 곡선과 떨어진 뒤 다시 누를 때의 규칙을 확인할 자리 (카드 §5-4 · §17 · §18) | papers/ 파일 없음 · "112826" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Audry, N., Harthong, B., Imbault, D., 2023. Comparison between periodic and non-periodic boundary conditions in the multi-particle finite element modelling of ductile powders. Powder Technol. DOI 10.1016/j.powtec.2023.118871 (원문 목록 그대로 · 권 · 쪽 없음) | j — 입자 수 · 경계 조건 · 응력 셈의 검증과 거기에 넣은 접촉 목록 (Γ 의 S 도 같은 목록 · p.4 · p.6) (카드 §5-1 · §14-9 · §14-10) | papers/ 파일 없음 · "118871" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Loidolt, P., Ulz, M., Khinast, J., 2019. Prediction of the anisotropic mechanical properties of compacted powders. Powder Technol. 345, 589–600. DOI 10.1016/j.powtec.2019.01.048 (원문 목록 그대로) | m — 밀도 × 응집 세기에 따른 인장 강도 (p.8 의 인용).  이 논문에 없는 γ 방향의 폭을 채울 자리 (카드 §14-2 · §17) | papers/ 파일 없음 · "2019.01.048" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Loidolt, P., Ulz, M., Khinast, J., 2018. Modeling yield properties of compacted powder using a multi-particle finite element model with cohesive contacts. Powder Technol. 336, 426–440. DOI 10.1016/j.powtec.2018.06.018 (원문 목록 그대로) | f · m — 되돌아오지 않는 변형률로 정한 항복 기준과 메시 확인 (p.3 · p.10 의 인용 · 카드 §17) | papers/ 파일 없음 · "2018.06.018" grep 0 건 (이 카드 빼고) → 카드 없음
- [n] Pullen, J., Williamson, J., 1972. On the plastic contact of rough surfaces. Proc. R. Soc. Lond. 327, 159–173. DOI 10.1098/rspa.1972.0038 (원문 목록 그대로) | m — 식 4 의 원전.  참 접촉 비가 압력에 따라 포화하는 꼴이 맞는 범위를 확인할 자리 (카드 §5-4 · §17) | papers/ 파일 없음 · "Pullen" grep 0 건 (이 카드 빼고) → 카드 없음
- (이미 후보에 있음) Martin 2003, Acta Mater. 51, 4589 · Martin 2004, J. Mech. Phys. Solids 52, 1691 = 받을 목록 9 · 31 번 → 다시 올리지 않는다.

## 카드 문제
- 카드 문제 없음 (새 카드).  원문 문제는 카드 §14 에 14 항목: 결론이 바뀜 2 (접촉 면적 → 강도의 식이 없다 · 밀도별 강도는 γ 10 하나) · 값을 옮길 때 조심 12 (상대밀도 정의식 · 빼기 끝점 · 인장 ÷ 압축의 비는 재료가 달라 견줄 수 없음 · Fig. 7b ↔ 8b 한 점 · 앞선 논문의 누른 응력 3 배 · γ 범위의 근거 · 입경 없음 · 되풀이 없음 · 한계면을 고른 기준 · Fig. 6 의 상태 · 인장 경향 차의 크기 · 낮은 밀도에서 모자란 거칠기 식) · 오타 묶음.
- 다른 카드에서 채울 수 있는 곳: `harthong2009_high_density_compaction_dem_voronoi_contact_law` 카드의 65 · 117 · 247 · 502 줄은 납 값 (σ_Y 5 · K₁ 15.5 · n₁ 0.35 · E 10 GPa · ν 0.435) 의 출처를 [미확인] · 표기 없음으로 두었다.  이 논문 p.4 는 같은 다섯 값의 출처로 Chen 외 (2007) 의 납 시료를 들고 점성만 뺐다고 적는다.
