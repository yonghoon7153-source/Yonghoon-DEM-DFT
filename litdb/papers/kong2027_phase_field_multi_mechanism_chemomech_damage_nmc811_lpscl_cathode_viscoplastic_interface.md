<!-- digest 표준 양식 확장 (paper-level STANDALONE · 듀엣 세션 · N-211 · 정독 출력 batch_262 · 비교 열쇠 [Kong27PF] (comparison_vs_ours_DEM §C · §F · §I-43)).
     본 = taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md (같은 계열 — COMSOL 2D phase-field · NMC811/Li₆PS₅Cl · 이 논문의 ref [25] · 절 번호 · 식 크롭 꼴 · 깊이) + hu2027_stochastic_…_stress_degradation.md (듀엣 꼴 · §0-1 DFT/DEM 분류 · 원문 문제 절 · Q&A).
     원문 = 출판본 (J. Energy Storage 188 (2027) 126287 · 17 쪽 · © Elsevier · 보충 자료 없음 — 부록 A · B · C 가 본문 p.14–16 안에 있다 · 자료는 "available on request").
     쪽 표기 = PDF 쪽 = 인쇄 쪽 번호 (p.1–17 · 참고문헌 p.16–17).  크롭 파일 이름의 pN 과 figures.json 의 page 도 같은 번호다.
     기호: 원문의 phase-field 손상 d · 길이 l_c · 계면 확산 길이 l_i · 계면 장 φ (그림 2 · 3 · 4 는 η 로 그림) · 손상 구동 에너지 ψ⁺ · 이력 H · 𝓗.  SOC = (0.99 − θ)/(0.99 − 0.25) (θ = NMC 평균 Li 자리 점유 · p.7).
     값 표지: [인쇄] = 본문 · 표 · 그림 안 글자 · [판독] = 그림에서 읽은 값 (재현 = litdb/figures/<slug>/digitized.csv 12 428 행 — Fig. 6–8 · 11 · 13 · 15 · 16 · B1(b) · C1 은 벡터 경로라 꼭짓점 좌표를 그대로 읽고 축은 주눈금 표시선 위치로 보정 · 인쇄값 20 여 개와 대조해 ±0.02 단위 안 · Fig. 3(a) 는 박힌 래스터 955 × 953 px 의 색 분류) ·
     [카드 산술] = 인쇄 · 판독 값으로 이 카드가 계산한 값 (식 병기) · [카드 해석] = 원문에 말이 없어 카드가 읽은 뜻 · [다른 카드] = 정본의 다른 카드에 적힌 값 (slug 병기) · [우리] = 우리 쪽 값 (litdb/_curation/COMMON.md · CLAUDE.md 출처) · [미확인] = 본문 17 쪽 전수에 없음.
     원문 17 쪽을 글자 층 추출 + 그림 16 + 부록 그림 2 + 표 4 전부를 렌더해 읽었다.  DFT · AIMD · MLIP · DEM · MPM · 입자 압밀 계산은 이 논문에 없다 — 주어진 2D 단면 위의 연속체 유한요소 (탄성 NMC · 점소성 SE + phase-field 손상) 와 180° 박리 시험 하나다. -->
# 건식 공정 NMC811 / Li₆PS₅Cl 다공 복합 양극의 다중 기구 화학-기계 손상 — 2D 평면 변형 COMSOL phase-field (AT-2 · l_c 0.1 µm) + Chaboche 꼴 과응력 점소성 SE 매트릭스 + 계면 G_c 를 180° 박리로 잰 값 (NMC/SE 0.96 · 분리막 0.65 · 집전체 0.48 J m⁻²) · 30 × 30 µm² 양극 단면 · NMC 원 26 개 · 공극 9.73 % (면적) · 적층압 10 MPa 고정 · 첫 사이클 1C/2C/3C CC-CV 뿐 — 2.4 V 에서 NMC/SE 계면 길이의 66.6 / 59.2 / 52.1 % 가 갈라지고 접촉 손실이 방전 용량을 8.49 / 11.06 / 11.00 %p 깎는다 · 모델 검증 실험 0 — Kong · X. Hu · H. Hu (J. Energy Storage 2027)

> slug `kong2027_phase_field_multi_mechanism_chemomech_damage_nmc811_lpscl_cathode_viscoplastic_interface` · DOI `10.1016/j.est.2026.126287` · type `FEM (2D plane-strain continuum multiphysics · COMSOL Multiphysics · AT-2 phase-field fracture + Chaboche-type overstress viscoplastic SE matrix + Butler–Volmer with binary contact indicator · segregated BDF solver · ≈0.30–0.40 M triangles) + 180° peel test — DEM · MPM · DFT 없음` · PDF `K3. Phase-field analysis of multi-mechanism chemo-mechanical damage in dry-processed sulfide solid-state battery cathodes.pdf` (17 쪽 · 보충 자료 없음) · digested `2026-12-21` · status ✅
>
> **저자**: **Detao Kong** ᵃ'ᵇ · **Xiao Hu\*** ᶜ · **Hongjiu Hu\*\*** ᵃ'ᵇ — ᵃ Shanghai Institute of Applied Mathematics and Mechanics, School of Mechanics and Engineering Science, Shanghai University · ᵇ Shanghai Key Laboratory of Mechanics in Energy Engineering · ᶜ Independent Researcher — \* 교신 · \*\* 교신 (주소 = 상하이대) · *J. Energy Storage* **188** (2027) **126287** · 접수 2026-06-06 · 수정 2026-12-02 · 수락 2026-12-05 · 온라인 2026-12-13 · © 2026 Elsevier (TDM · AI 학습 권리 유보 표기) · 연구비 NSFC 12272213 · 11872235 · 자료 = *"Data will be made available on request."* (p.16) · ⚠ 전자우편 표기가 이름과 엇갈려 인쇄됨 (§10 ①)
> **이웃 카드 (링크만)**: 이 논문이 딛고 선 · 견준 카드 = [`taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode`](taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md) (ref [25] · 같은 계열 · **본 카드**) · [`bucci2017_chemomech_failure_assb_cycling_czm`](bucci2017_chemomech_failure_assb_cycling_czm.md) (ref [16]) · [`song2025_porous_argyrodite_modulus_fracture_toughness`](song2025_porous_argyrodite_modulus_fracture_toughness.md) (ref [35] = SE G_c 6.15 의 출처) · [`koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) (ref [14] = Ω_Li) · [`koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate`](koerver2017_capacity_fade_ssb_interphase_chemomechanics_ncm811_thiophosphate.md) (ref [7] = Fig. 1c SEM) · [`lee2025_corolling_dryprocess_lpscl_ptfe`](lee2025_corolling_dryprocess_lpscl_ptfe.md) (ref [6] = Fig. 1b SEM) · [`bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode`](bielefeld2022_li_kinetics_morphology_voids_fem_composite_cathode.md) (ref [39] = 접촉 표시 a(d) 의 근거) · [`trevisanello2021_sc_pc_ncm_cracking_diffusion`](trevisanello2021_sc_pc_ncm_cracking_diffusion.md) (ref [10]) · [`shi2020_assb_cathode_contact_loss_fib_sem_tomography`](shi2020_assb_cathode_contact_loss_fib_sem_tomography.md) (ref [13]) · [`sakuda2013_sulfide_mechanical_property`](sakuda2013_sulfide_mechanical_property.md) (ref [17]) · [`mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation`](mcgrogan2017_compliant_brittle_li2s_p2s5_glass_nanoindentation.md) (ref [18]) · [`sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile`](sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile.md) (ref [33] Han 2025 을 2 차 인용 — NMC811 G 0.46–0.69 J m⁻²).  오늘 같은 묶음 = [`hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation`](hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation.md) (I2) · [`nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode`](nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode.md) (I3) · [`moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure`](moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure.md) (B2) · [`liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) (B1).
> **판독 원자료**: `litdb/figures/kong2027_…/digitized.csv` (12 428 행 — 벡터 꼭짓점 · 축 보정 = 주눈금 표시선) · 그림 크롭 **77 장** (도구 19 = Fig. 1–16 그대로 + Table 1–3 **다시 자름** (도구가 쪽 전체를 잘랐다) · 손 크롭 58 = 부록 표 A1 · 그림 B1 · C1 (도구가 부록 캡션을 못 잡음) · **식 36 = 식 (1)–(35) + (B.1) 하나씩** · 근거 문단 19) — `figures.json`.

---

## 0. 결론 먼저 — 이 논문을 어디에 쓰나

**한 문장**: NMC811 원 26 개 (등가 지름 4.1–5.1 µm [판독]) 가 Li₆PS₅Cl '복합 SE' 매트릭스에 박힌 **30 µm 두께 양극 2D 단면** (위 5 µm 분리막 · 아래 5 µm 집전체 · 면적 NMC 49.27 / SE 41.00 / 공극 9.73 % [인쇄]) 에 **적층압 10 MPa** 를 걸고, NMC 는 탄성 + 화학 고유 변형, SE 는 **Chaboche 꼴 과응력 점소성 (σ_y0 = σ_ref 670 MPa · A_vp 6 × 10⁻⁴ s⁻¹ · n 20)**, 균열은 **AT-2 phase-field** (NMC 몸체 0.50 · SE 몸체 6.15 · NMC/SE 계면 0.96 · 분리막 계면 0.65 · 집전체 계면 0.48 J m⁻²) 로 두고, NMC/SE 계면에서 **d > 0.95 인 마디는 Butler–Volmer 전류를 0 으로** 끄게 한 뒤 첫 사이클 (CC 4.2 V → CV 0.01C → CC 2.4 V) 을 1C · 2C · 3C 로 풀었다.  결과: 계면 균열 길이의 **절반 넘게가 CV 유지 중에 생기고** (1C 57 · 2C 62 · 3C 67 % [판독 · 카드 산술]), 2.4 V 에서 갈라진 계면은 **250.21 / 222.12 / 195.60 µm (전체 375.46 µm 의 66.6 / 59.2 / 52.1 %)** [인쇄] · NMC 몸체 균열 면적은 반대로 **2.13 / 4.69 / 7.68 %** 로 속도와 함께 늘고 · 같은 계를 '접촉 손실 없음' 으로 다시 풀면 방전 용량이 **+8.49 / +11.06 / +11.00 %p** · SOC 0.46 전압이 **+94 / +124 / +124 mV** [인쇄].

**DFT 는 없다 · DEM 도 없다.**  우리에게 쓸모는 ① **LPSCl 매트릭스를 점소성으로 둔 사이클 손상 모델의 한 벌 식 (식 14–17 · 30)** — 소성을 넣은 이 계열 첫 사례지만, 값으로 셈하면 **소성이 거의 안 흐른다** (ṗ = 10⁻⁵ s⁻¹ 에 σ_vm ≈ 1.2 GPa 필요 ↔ AT-2 인장 강도 ≈ 0.43 GPa [카드 산술 · §3-14]) ② **계면 G_c 를 '박리 시험' 으로 잰 첫 숫자 셋** — 단, 무엇과 무엇이 떨어진 박리인지가 그림 B1(a) 로는 복합 양극 층 안 박리이고, 식 (B.1) 2F/w 는 저자 스스로 *"rather than a universal interface property"* 라고 한정 (§3-12) ③ **"접촉 손실 → 남은 면적의 전류 밀도 ↑ → 분극 ↑" 를 쌍 계산 (켬/끔) 으로 분리한 설계** — 우리 접촉 원장의 '떨어진 접촉' 효과를 결과 전에 견줄 틀 (§8) ④ **반례 · 함정**: SE 균열 · NMC 몸체 균열은 확산 · 이온 전도에 **아무 영향이 없게 짜여 있다** (*"NMC diffusivity and the ionic and electronic conductivities are independent of damage"* p.5) — 속도가 높을수록 늘어나는 입자 내부 균열은 전압에 안 들어간다.

**옮기지 않는 것**: 수치 전부 — 2D · 한 단면 · 첫 사이클 · 계산 검증 실험 0 · l_c 하나 바꾸면 2C 방전 용량 57.01 → 64.13 % (+7.12 %p · 접촉 손실 효과 11.06 %p 와 같은 자릿수) [인쇄 부록 A].  ⇒ **절대값 전이: 안 된다.**  E_SE 29 GPa · σ_y0 670 MPa 는 우리 DEM (E_eff 1.35 GPa) · MPM (E 1.53 · σ_y 0.30 GPa) [우리] 옆에 '같은 물성' 으로 놓지 않는다 (§7-4).

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| ① 무엇을 · 몇 차원 · 어떤 격자 | **2D 평면 변형** · 30 × 40 µm RVE (양극 30 × 30 + 분리막 5 + 집전체 5) · COMSOL · 기본 격자 **303 432 삼각형** (계면 최대 변 0.05 µm · 몸체 0.15 µm) · 세분 401 024 (0.04 · 0.12 µm) · 분리 풀이 3 묶음 · BDF 시간 적분 · 계산 시간 [미확인] | [인쇄] p.6 · p.14 |
| ② 지배 방정식 · 구성식 · 파괴 · 계면 · 경계 | 식 **(1)–(35)** + (B.1) — AT-2 (3) · 계면 장 φ 의 차폐 확산 (5) · G_c 섞기 (4)(7) · 손상된 등방 탄성 (12) · 부피–편차 인장 구동 (13) · Chaboche 꼴 과응력 (14)–(17) · 2D 면내 화학 변형 (18) · Fick (20) · Ohm (21)(24) · BV + 접촉 표시 a(d) (26) · 이력 (28)(29) · SE 소성 항 (30) · phase-field (31) · 적층압 (33) · 손상 지표 (34)(35) | [인쇄] p.3–6 · §4-1 |
| ③ 재료 값 표 | Table 2 (23 행 · §3-2 전사) — NMC E 175.27 GPa · ν 0.30 · Ω 1.8 × 10⁻⁶ m³ mol⁻¹ · c_max 51 554 · G_c 0.50 / SE E 29 GPa · σ_y0 670 MPa · κ 0.7 S m⁻¹ · G_c 6.15 / 계면 0.96 / l_c = l_i 0.10 µm · k 10⁻⁵ · d_crit 0.95 · i₀,ref 2.4 A m⁻² | [인쇄] p.2 Table 2 |
| ④ 적층압 효과 | **10 MPa 한 값** (위 경계 균일 압력 · 아래 고정 · 옆 대칭) — 압력을 바꾼 계산 0 · 압력 효과 서술 0 | [인쇄] p.6 · Fig. 3(a) |
| ⑤ 공극 효과 | 공극 9.73 % (면적 · 도형 노랑 [판독 색 분류 8.5 % + 윤곽]) 를 견인력 없는 구멍으로 둠 · 공극을 바꾼 계산 0 | [인쇄] p.6 |
| ⑥ 계면 분리 · 균열 (R2 · R7) | 분리 = d 의 띠 (계면 φ 띠 위 G_c 0.96) · d > 0.95 → 반응 0 (이진) · 틈 · 미끄럼 · 재접촉 · 마찰 없음 · NMC 몸체 · SE 몸체 균열도 같은 d 장 | [인쇄] p.3–6 |
| ⑦ 검증 실험 | **없음** — 전압 곡선의 끝 급강하 모양이 다른 두 논문 (ref [41] · [43]) 의 실험 곡선에도 보인다는 정성 한 문장 (p.10) · 박리 시험은 입력 값용 | [인쇄] p.10 · p.15 |
| ⑧ DEM 한계 문장 | **말 없음** (낱말 *DEM · discrete* 0 회) | 원문 전수 |
| ⑨ 소성 · 큰 변형 | SE 매트릭스 **작은 변형 점소성** (경화 없음 · 손상이 항복을 g(d) 로 깎음) · NMC 탄성 · 큰 변형 없음 · 입자 모양 변화 = 화학 고유 변형뿐 | [인쇄] p.4 |
| ⑩ 2D ↔ 3D | **2D 이유 · 2D 인공물 서술 없음** — *"The two-dimensional constitutive law prescribes equal in-plane chemical strains and zero out-of-plane chemical strain."* (p.4) · *"the idealized two-dimensional RVE … is not a geometrically resolved reconstruction of the experimental electrode"* (p.6) | [인쇄] p.4 · p.6 |
| ⑪ 탈압 | **다루지 않음** — 압력 일정 · 출발 = 무손상 · 성형 잔류 응력 없음 (*"no prescribed manufacturing residual stress"* p.6) | [인쇄] p.6 |

⛔ **한정어 (떼지 말 것)**: ① **2D 평면 변형 · 한 단면 · 한 사이클** ② **검증 실험 0** — 박리 시험 3 개 (입력) 뿐, 이 전극의 전압 · 용량 실측 없음 ③ 결과는 **l_c 0.10 µm 에 묶임** (0.15 µm 에서 2C 방전 균열 길이 233.72 → 170.27 µm · 용량 +7.12 %p · 부록 A) ④ SE · NMC 몸체 손상은 **수송에 영향 0** (반응 면적으로만 결합) ⑤ LiNbO₃ 피복은 **저항 0 · 부반응 0 인 이상 경계** ⑥ RVE 면적 분율은 실험 질량비 (70 : 22 : 5 : 3) 와 **따로 정함** · 탄소 · PTFE 없음 ⑦ 재료 값 출처가 섞임 — SE G_c 6.15 는 **E 4.7 GPa 다공 펠릿** 에서 나온 값인데 모델 E_SE 는 29 GPa (§3-14 ②) · κ_SE 0.7 **S m⁻¹** 는 본 카드 Taghikhani 의 0.7 **mS cm⁻¹** 와 10 배 (§10 ⑦) ⑧ **그림 6(b) 는 그림 7(b) 와 같은 곡선** (벡터 404 점 일치 · §10 ②) — 탈리튬 SE 손상 곡선은 실제로 실리지 않았다.

## 0-1. ★ DFT / DEM 분류 (사용자 요청 *"dft, dem 잘 분류해서 써줭"*)

| 분류 | 이 논문에 있는 것 | 우리 쪽 자리 | 판정 |
|---|---|---|---|
| **DFT · AIMD · MLIP** | **없음** — 계산 0 · 원자 단위 값도 쓰지 않음 (E_NMC 175.27 GPa 는 Taghikhani 2024 연속체 논문 경유 · ref [30]) | — | `comparison_vs_ours.md` 에 행 없음 |
| **연속체 FEM (주)** | 2D 평면 변형 · 작은 변형 · NMC 탄성 + 화학 고유 변형 (18) · SE 과응력 점소성 (14–17) · AT-2 phase-field (31) · 하이브리드 꼴 (구동만 인장 분리 · 강성은 전부 깎음 · 식 12 ↔ 13) · COMSOL · BDF · 분리 풀이 [인쇄 p.3–6] | DEM 축 (복합 양극 사이클 역학) · INDEX_DEM '화학-기계 열화 · 계면' | ✅ DEM 트랙 카드 (값은 소환값) |
| **전기화학 (주)** | NMC Fick 확산 (D 일정) · SE 단일 이온 Ohm · NMC 전자 Ohm · BV (농도 의존 i₀(c) · 식 없음) · 접촉 표시 a(d) (0.95 문턱 · 이진) [인쇄 p.4–5] | 흐름 밖: 접촉 원장 → 반응 면적 결합의 대조 틀 | ⚠ i₀(c) · U(c) 함수 원문 부재 |
| **실험 (부)** | 건식 막 (LPSCl : PTFE 97 : 3 · 10 000 rpm 3 분 · 60 °C 열간 5 회 압연 500 → 100 µm 간극) · 양극 70 : 22 : 5 : 3 · 3 층 함께 압연 · 180° 박리 (폭 25 mm · 10 mm/min · 반복 5) [인쇄 p.15] | I 축 (G_c 부류 · 박리) | ⚠ 박리 산포 · 층 두께 [미확인] |
| **DEM 과 닿는 것 (부)** | 입자 = 원 26 개 고정 기하 (등가 지름 중앙 4.6 µm [판독]) · 적층압 10 MPa (운전) · 공극 9.73 % (면적) · NMC 화학 변형 | `comparison_vs_ours_DEM.md` §C 블록 + §F 한 줄 + §I 한 줄 | ⚠ **DEM 입력으로 쓰지 않는다** (§7) |
| **DEM · MPM 입자 계산** | 없다 · DEM 한계 문장 없음 (정독 k = 말 없음) | — | — |

## 0-2. ★ 고른 의도 대조

고른 의도 = 사용자 12-21 업로드 (파일 이름 "2." · 묶음 K3 · 같은 메시지의 K2 FACTO-ACKS2 는 다른 에이전트) + 프로토콜의 DFT / DEM 나눠 쓰기 + *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* + 코디네이터 지시 (연속체 / phase-field 양극 손상 모델을 DEM 축에 맞게 분류 · 오늘 관련 카드 I2 Hu 2027 · I3 Nadernia · B2 Moradi · B1 Liu/Bruce 와 대조 · 남의 카드는 고치지 않고 어긋남 보고) (S8 후보 표 행 없음 · 사용자가 직접 올린 편).

| 의도의 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| 건식 황화물 양극의 다중 기구 화학-기계 손상 모델 | **채움 (모델) · 일부 ('건식')** | 입자 균열 · SE 균열 · NMC/SE 계면 · 분리막 / 집전체 계면을 한 d 장으로 (p.3) · 그러나 '건식' 은 **박리 G_c 세 값과 서론 · 부록 B 의 제조 서술뿐** — RVE 는 실험 전극의 재구성이 아니고 (p.6) PTFE 섬유 · 탄소는 모델에 없다 |
| DFT 를 가려 적는다 | **없음** | 계산 0 |
| DEM 을 가려 적는다 — 입자 접촉 | **없음 (아님)** | NMC–SE 는 처음부터 붙은 연속체 · NMC–NMC 접점 없음 (원 사이 SE 띠) · 재접촉 규칙 0 |
| DEM — 스택압 | **일부** | 10 MPa 한 값 (식 33) · 압력 변수 · 탈압 0 |
| DEM — 균열 | **채움** | 계면 · NMC 몸체 · SE 몸체 · 두 거시 계면 (Figs. 5 · 9–15) — 단 d 장 하나 (혼합 모드 · 계면 열림 틈 없음) |
| I2 Hu 2027 · I3 Nadernia · B1 · B2 와 대조 | **채움 (방향만)** | §7-3 표 — B1 · B2 의 압력 축에 답 없음 (한 압력) · Hu 와는 '계면 손상 → 반응' 결합 꼴이 다르다 (Hu = 전위 도약을 (1 − D) 로 깎음 ↔ 이 논문 = i₀ 앞 이진 a(d)) |
| SI 누락 확인 | **SI 없음 (원문이 말하지 않음 · 부록 A–C 는 본문 안)** — 대신 **모델 입력이 빠졌다** | i₀(c) 함수 · U(c) 곡선 출처 · 분리막 / 집전체 층 물성 · 전위 경계 조건 · 단일 입자 시험의 압력 · 박리 5 회 산포 · 시간 간격 · 계산 시간 [미확인] → 원 모델이 있다면 ref [38] (Zhang · X. Hu · Yang · Yao 2019 EFM 다상 phase-field) 와 Vadhva 2023 Table 1 (ref [34]) — **1저자에게 요청할 것** (§12) |

⇒ **의도 대조 결과: 일부** — 다중 기구 phase-field 손상 · 점소성 SE · 박리 G_c 는 채움, '건식' 은 입력 G_c 셋에만 걸려 있고, 접촉 · 압력 축은 없음 (한 압력), 검증 실험 없음.

---

## 1. 한 줄 요약

Taghikhani 2025 (본 카드) 와 같은 COMSOL 2D phase-field 복합 양극 모델에 **SE 점소성 · 두 거시 계면 (분리막 · 집전체) · 박리로 잰 계면 G_c · 접촉 손실 켬/끔 쌍 계산** 을 더한 판이다 — 충전 끝 CV 유지에서 계면이 크게 갈라지고, 그 손실이 남은 계면의 전류 밀도를 2–3 배로 올려 방전 분극과 용량 손실을 낸다는 사슬을 첫 사이클 세 속도로 보였다.  모델 검증은 없고 결과는 l_c 에 민감하다 (부록 A).

## 2. 메타

| 항목 | 내용 |
|---|---|
| 저자 · 소속 | Detao Kong (상하이대 역학 · 상하이 응용수학역학연구소) · Xiao Hu (Independent Researcher · 교신) · Hongjiu Hu (상하이대 · 교신) |
| 학술지 | *Journal of Energy Storage* 188 (2027) 126287 · DOI 10.1016/j.est.2026.126287 · 2352-152X · 접수 2026-06-06 → 수정 2026-12-02 → 수락 2026-12-05 → 온라인 2026-12-13 |
| 원제 | *Phase-field analysis of multi-mechanism chemo-mechanical damage in dry-processed sulfide solid-state battery cathodes* · 키워드 *Phase-field model · Multiscale damage · Dry-processed · Composite cathode · Interfacial fracture* |
| 분량 · 구성 | 17 쪽 (본문 p.1–14 · 부록 A–C p.14–16 · 참고문헌 p.16–17 · 47 편) · 그림 16 + 부록 그림 B1 · C1 · 표 1–3 + A1 · 번호 붙은 식 35 + (B.1) · 보충 자료 없음 |
| 절 | 1 Introduction / 2 Theoretical framework (2.1 phase-field · 2.2 화학-기계 구성식 [2.2.1 탄성 · 2.2.2 점소성 · 2.2.3 화학 팽창] · 2.3 전기화학 수송 [2.3.1–2.3.4] · 2.4 균열 진화 · 결합 · 2.5 수치 구현 [2.5.1 경계 · 초기 · 2.5.2 이산화 · 풀이]) / 3 Results (3.1 단일 입자 · 3.2 전압 · 용량 · SOC · 3.3 계면 손상 [3.3.1 분리막 · 집전체 · 3.3.2 NMC/SE] · 3.4 몸체 손상 [3.4.1 충전 · 3.4.2 방전] · 3.5 접촉 손실 효과) / 4 Conclusion / App. A 격자 · 길이 민감도 · App. B 건식 제조 · 박리 · App. C 초기 결함 |
| 저자 기여 (p.14) | Kong = 초고 · 소프트웨어 · 검증 · 가시화 · 자료 / X. Hu = 개념 · 방법 / H. Hu = 감독 · 연구비 · 방법 · 개념 |
| 1저자 메모와의 대조 | 코디네이터 메모 "Kong, X. Hu, H. Hu · J Energy Storage 188 (2027) 126287 · 17 pp · no SI" — **원문과 같다** (DOI 원문 p.1 에서 채움) |
| 그룹 맥락 | 계면 장 φ (식 4–5) 는 ref [38] *P. Zhang, X. Hu, S. Yang, W. Yao, Modelling progressive failure in multi-phase materials using a phase field method, Eng. Fract. Mech. 209 (2019) 105–124* 의 꼴 — 공저자 X. Hu 의 앞선 방법 [카드 해석 · 이름이 같다는 것만 확인] |

## 3. 핵심 수치 · 절별 결과 (★ 전부 쪽 · 표지 병기)

### 3-1. ★ 계산 영역 · 미세구조 (p.6 · Fig. 3 · `fig_3.png` · `txt_p6_rve_26_particles_area_fractions_vs_mass_ratio.png`)

- **영역** [인쇄 p.6]: *"The two-dimensional representative volume element (RVE) in Fig. 3(a) measures 30 μm by 40 μm. A 30 μm composite cathode lies between the separator and current collector, each nominally 5 μm thick. The cathode contains 26 NMC particle domains embedded in a connected sulfide matrix with explicit pores. NMC, composite SE, and pores occupy 49.27%, 41.00%, and 9.73% of the cathode cross-section, respectively. The NMC/SE reaction interface consists of 108 segments with a combined initial length of 375.46 μm."*  집전체 · 분리막 위치 = y 5 · 35 µm (p.3).  Fig. 3(a) 는 분리막 (위 · 분홍) 에 p_ext 10 MPa 화살표 · 집전체 (아래 · 청회색) 아래 고정 삼각형 · 옆면 대칭 화살표.
- **실험 전극과의 관계** [인쇄 p.6]: *"These mass fractions are distinct from the area fractions assigned to the idealized two-dimensional RVE. The present RVE represents the coupled damage mechanisms and is not a geometrically resolved reconstruction of the experimental electrode."*
- **입자 크기** [판독 · Fig. 3(a) 박힌 래스터 955 × 953 px · 양극 30 µm = 568 px → 18.9 px µm⁻¹ · 회색 연결 성분]: NMC **26 개** (인쇄와 같음) · 등가 원 지름 **4.12–5.05 µm · 중앙 4.61 µm** (검은 윤곽 빼고 읽어 조금 작다) · [카드 산술] 계면 길이 375.46 µm 를 원 26 개 둘레로 보면 평균 지름 375.46/(26π) = **4.60 µm** · NMC 면적 0.4927 × 900 = 443.4 µm² 에서 RMS 지름 **4.66 µm** → 원들이 서로 거의 안 닿는다 (Fig. 3(b) 의 η 띠도 원마다 따로).  NMC811 2 차 입자로는 작은 편이고, 크기 분포는 거의 단분산 (4.1–5.1 µm).
- **상 면적** [판독 · 색 분류 · 경계 윤곽 3.7 % · 기타 3.7 % 제외 전]: 회색 NMC 48.8 · 연어색 SE 35.3 · 노랑 공극 8.5 % → 윤곽 · 기타 빼고 다시 나누면 52.8 / 38.1 / 9.2 % — 인쇄 49.27 / 41.00 / 9.73 과 같은 자릿수.  공극은 노랑 비정형 조각 (Fig. 3(a)) · 옆 경계에 닿은 공극도 있다.
- **질량비 ↔ 면적비** [카드 산술 · ρ 가정: NMC 4.77 g cm⁻³ (본 카드 Taghikhani Table 1 · Bielefeld) · LPSCl 1.64 (랩 표준 진밀도) · 탄소 2.0 · PTFE 2.2 (가정)]: 70 : 22 : 5 : 3 wt → 고체 부피 NMC **45.9 %** · SE 42.0 · 탄소 7.8 · PTFE 4.3 % ↔ RVE 고체 중 NMC **54.6 %** (49.27/(49.27 + 41.00)) — RVE 가 NMC 를 실험보다 ≈9 %p 더 담는다.  저자도 *"distinct"* 라고만 적었다.

### 3-2. ★ 재료 값 표 — Table 2 "Model parameters." 전사 (p.2 · `tab_2.png`) + 출처 점검

| 매개변수 (원문 표기 · 인용) | 기호 | 값 | 단위 | 출처 점검 (이 카드) |
|---|---|---|---|---|
| Faraday constant | F | 96 485.33 | C mol⁻¹ | — |
| Temperature | T | 293.15 | K | 본 카드 Taghikhani 300 K |
| Gas constant | R | 8.314 | J mol⁻¹ K⁻¹ | — |
| Charge transfer coefficients | α_a, α_c | 0.5, 0.5 | – | — |
| Phase-field and interface lengths | l_c, l_i | **0.10, 0.10** | µm | 근거 문장 없음 · 부록 A 에서 0.15 와만 비교 · 본 카드 Taghikhani ℓ₀ 와 같은 값 |
| Residual stiffness | k | 10⁻⁵ | – | — |
| **NMC/SE fracture energy** | G_c,AP−SE | **0.96** | J m⁻² | **180° 박리 (부록 B)** — 시험 배치는 §3-12 |
| NMC Young's modulus [30] | E_AP | **175.27** | GPa | ref [30] = Taghikhani 2024 (평면 변형 ↔ 평면 응력 논문) · 본 카드와 같은 값 |
| NMC and composite SE Poisson ratio | υ | **0.30** | – | 두 상에 같은 값 · 출처 없음 · 본 카드 LPSC 0.37 |
| NMC diffusivity [31] | D_p | **7 × 10⁻¹⁵** | m² s⁻¹ | ⚠ ref [31] = **LiMn₀.₄Fe₀.₆PO₄** 합성 비교 논문 (J. Ind. Eng. Chem. 66 (2018) 94) — NMC 값의 출처로 맞지 않는다 (§10 ⑥) |
| NMC electronic conductivity | κ_AP | 100 | S m⁻¹ | 출처 없음 · 본 카드 Taghikhani K_ed 100 S m⁻¹ 와 같다 |
| NMC partial molar volume [14] | Ω_Li | **1.8 × 10⁻⁶** | m³ mol⁻¹ | ref [14] = Koerver 2018 — [다른 카드 `koerver2018_…` L133] 그림 2b NCM-811 V̄m ≈2 cm³ mol⁻¹ (x 0.9–0.6) → 6.0 (0.35) → 20.1 (0.24) [그 카드 판독] → **1.8 은 저탈리튬 구간 값을 전 구간에 쓴 것** (§3-14 ④) · ⚠ 그림 2b 는 화학식 하나당으로는 ≈1/3 로 보여 (`koerver2018_…` §3-3) 이 판정은 다시 볼 자리 |
| NMC maximum lithium concentration [32] | c_max | 51 554 | mol m⁻³ | ref [32] = Mele 2020 · 본 카드 Taghikhani 와 같다 |
| NMC bulk fracture energy [33] | G_c,AP | **0.50** | J m⁻² | ref [33] = Han 2025 Exp. Mech. 평판 펀치 · [다른 카드 `sedlatschek2026_…` L144] 의 2 차 인용 "NMC811 · 172.8–210.6 MPa · G 추정 0.46–0.69 J m⁻²" 와 같은 범위 · 본 카드 Taghikhani NMC 2.5 의 1/5 |
| Composite SE Young's modulus [34] | E_SE | **29** | GPa | ref [34] = **Vadhva 2023 ACS AMI 15, 42470 (Si 음극 SSB 논문)** Table 1 [미확인 · 카드 없음] · 본 카드 LPSC 22.1 (DFT) · [다른 카드 `lee2025_heckel_…`] 나노압입 27.6 · [다른 카드 `song2025_porous_…`] 다공 펠릿 굽힘 4.7 ± 1.1 |
| Composite SE intact yield / reference stress [34] | σ_y0, σ_ref | **670** | MPa | 본문 p.4: *"estimated as one-third of the measured hardness"* → 경도 ≈2.0 GPa [카드 산술] — 누구의 경도인지 · [34] 의 표 값인지 문장 둘이 다르게 말한다 (§10 ⑤) · [다른 카드 `lee2025_heckel_…` L119] LPSCl H 1.41 GPa → H/3 ≈0.47 GPa |
| Composite SE viscoplastic rate coefficient [34] | A_vp | 6 × 10⁻⁴ | s⁻¹ | [미확인 · Vadhva 원문 없음] |
| Composite SE viscoplastic stress exponent [34] | n_vp | 20 | – | [미확인] |
| Sulfide ionic conductivity | κ_SE | **0.7** | S m⁻¹ | 출처 없음 · = 7 mS cm⁻¹ · 본 카드 Taghikhani LPSC 0.7 **mS cm⁻¹** (= 0.07 S m⁻¹) 와 숫자는 같고 단위가 10 배 (§10 ⑦) |
| Composite SE bulk fracture energy [35] | G_c,SE | **6.15** | J m⁻² | ref [35] = Song 2025 · [다른 카드 `song2025_porous_…` L19 · L45] K_Ic 0.17 · **E 4.7 GPa** 에서 K²/E (평면 응력) = 6.15 — 모델 E_SE 29 GPa 와 짝이 안 맞는다 (§3-14 ②) |
| Reference exchange current density | i₀,ref | 2.4 | A m⁻² | 출처 없음 · i₀(c) 함수꼴 [미확인] |
| Crack threshold | d_crit | 0.95 | – | 근거 없음 (a(d) 와 f_A · f_L 의 문턱) |

- 표에 **없는 것** [미확인]: 분리막 (5 µm) · 집전체 (5 µm) 층의 E · ν · G_c (그 경계의 G_c 0.65 · 0.48 만 본문 p.3 · p.6) · U(c) 곡선 출처 (*"the NMC811 open-circuit potential curve"* p.5 · 인용 [40] 은 압력 리뷰) · i₀(c) 꼴 · 전위 기준 (상대극 경계) · 시간 간격 · 계산 시간 · 손상 점성 (*"no explicit damage-rate term"* p.6).
- 본 카드 Taghikhani 와 겹치는 값: E_NMC 175.27 · c_max 51 554 · κ_AP 100 · l 0.1 µm · κ 0.7 (단위 다름) — 같은 계열 표를 이어받은 흔적 [카드 해석].

### 3-3. ★ 수치 구현 (p.6 · p.14 · `txt_p6_mesh_lc_li_01_edge_005_015_bdf.png` · `tab_A1.png`)

- COMSOL Multiphysics · 고정 격자 위 phase-field · 계면 장 φ 는 기하마다 한 번 (식 5) [인쇄 p.3].
- 격자 [인쇄 p.6 · p.14]: 계면 최대 변 **0.05 µm** · 몸체 요소 크기 **0.15 µm** · 삼각형 **303 432** (기본) / 401 024 (세분: 0.04 · 0.12 µm).  [카드 산술] 몸체 h/l_c = **1.5** (기본) · 1.2 (세분) — 균열이 계면 띠를 벗어나 NMC · SE 몸체로 들어가는 곳 (Fig. 12 · 14 의 띠) 은 l_c 보다 굵은 요소 위에 있다 [카드 해석 · 흔히 쓰는 h ≤ l/2 류 지침은 원문에 없다].
- 시간 적분 = BDF · 단계마다 분리 풀이 세 묶음 (① 전위 + NMC 농도 ② 손상 ③ 변위 + 국소 점소성 갱신) · 계면 플럭스 8 차 경계 구적 · 적응 시간 간격으로 2.4 V 를 찾음 (오차 0.00354 · 0.00345 · 0.00301 mV) [인쇄 p.6].
- 점소성 갱신 = 적분점마다 후진 오일러 (식 17 · 끝 시점 응력 · 손상 사용) [인쇄 p.4].
- 이력 장 H = 갱신마다 최댓값 (식 29) · H₀ = 0 [인쇄 p.5].

### 3-4. ★ 경계 · 하중 · 사이클 규약 (p.6 · `txt_p6_stack_10mpa_cccv_protocol_1c.png` · `txt_p6_intact_start_no_residual_stress.png`)

- 역학: 아래 u = 0 · 옆 대칭 (법선 변위 0) · 위 σn = −p_ext n (식 33) · **p_ext = 10 MPa** · 공극면 견인 0 [인쇄 p.6].
- 전기화학: CC 4.2 V → CV (0.01C 까지) → 같은 속도 CC 방전 2.4 V · **1C = 모든 NMC Li 자리 이론 전하 / 3600 s** · 세 속도 같은 CV 끝 조건 [인쇄 p.6].
- 출발: NMC 평균 점유 0.99 · d = 0 · 역학 초기화에 적층압 포함 · *"Using an initially intact microstructure with no prescribed manufacturing residual stress gives all three rates the same mechanical starting point. Residual stresses or flaws introduced by calendering and stacking could alter crack initiation and subsequent contact loss"* (p.6).
- [카드 산술] 1C 전류 밀도 (계면 평균): c_max F × NMC 면적 / (3600 s × 계면 길이) = 51 554 × 96 485 × 443.4 µm² / (3600 × 375.46 µm) = **1.63 A m⁻²** (i₀,ref 2.4 의 0.68 배) · 3C = 4.90 A m⁻².

### 3-5. ★ 절별 결과 ① — §3.1 단일 입자 시험 (p.7–8 · Fig. 4–7)

- 기하 [인쇄 p.7 · `fig_4.png`]: 지름 **5 µm** NMC 원 · 6 µm 정사각 SE · 아래 고정 · 옆 대칭 · 위 변에 균일 몰 유속 (1C = 이론 Li 를 1 시간에) · 전해질 쪽 준정적 · 선형 계면 전도도 F i₀,ref/(RT) · 점유 0.02 안에서 선형으로 반응 줄임 · 탈리튬 0.99 · 리튬화 0.25 에서 따로 출발 (무응력).  ⚠ Fig. 4(a) 위 변에 초록 하중 화살표가 있는데 본문은 압력을 말하지 않는다 [미확인 · §10 ⑫].
- 끝 상태 [인쇄 p.7 · `fig_5.png`]: 평균 점유 탈리튬 **0.466** · 리튬화 **0.728** · 입자 반지름 안쪽 80 % 안의 최대 d: 탈리튬 **0.24 / 1.00 / 1.00** · 리튬화 **0.19 / 0.39 / 1.00** (1C / 2C / 3C) · 3C 는 두 방향 다 계면 근처에서 안으로 균열 · 2C 는 탈리튬만.  [판독 Fig. 5] 1C 는 계면 둘레 띠가 위 · 아래 극에서 끊긴 두 반원 · 2C 탈리튬은 아래쪽에서 안으로 한 줄 · 3C 리튬화는 Y 자로 가로지름.
- 평균 손상 [인쇄 p.8 · Fig. 6 · 7]: 셋이 함께 닿는 마지막 상태에서 NMC **0.226 / 0.276 / 0.345** (탈리튬) · **0.196 / 0.222 / 0.357** (리튬화) — [판독 digitized] 탈리튬 SOC 0.708 에서 0.2258 · 0.2762 · 0.3446 · 리튬화 0.354 에서 0.1965 · 0.222 · 0.3572 (인쇄 재현).  SE 는 속도에 덜 민감 · 3C 가 늦게 가장 낮다 · 계면 S_d 는 중간 SOC 에서 급증해 두 상을 넘고 3C 가 먼저 오르다 1C · 2C 에 추월 [인쇄].
- ⚠ **Fig. 6(b) (탈리튬 SE) = Fig. 7(b) (리튬화 SE) 와 같은 곡선** — x 축이 6(a) · 6(c) 와 반대 (1.0 → 0) · 벡터 점 404 개가 정규화 좌표에서 모두 겹친다 (중앙 최근접 거리 0 · 대조 6(a) ↔ 7(a) = 0.069) [판독 · §10 ②].  본문의 "SE 는 3C 가 늦게 가장 낮다" 는 탈리튬 쪽 근거 그림이 없는 셈.

### 3-6. ★ 절별 결과 ② — §3.2 전압 · 용량 · SOC (p.8–10 · Fig. 8 · Table 3)

| 속도 | CV 진입 (s) | CV 끝 [판독] | 방전 시간 (s) | 충전 (% 이론) | 3.5 V 까지 방전 | 2.4 V 까지 방전 | CE 3.5 V | CE 2.4 V |
|---|---|---|---|---|---|---|---|---|
| 1C | **2263** | 4953 s | **2294** | 73.83 | 53.69 | **63.72** | 72.72 | 86.31 |
| 2C | **1011** | 3765 | **1050** | 73.86 | 43.53 | **58.35** | 58.93 | 78.99 |
| 3C | **615** | 3124 | **668** | 73.88 | 37.67 | **55.63** | 50.98 | 75.29 |

[인쇄 p.8 · p.10 · Table 3 · `tab_3.png`] · [판독 digitized: 4.2 V 시작 2263 · 1011 · 615 s · 끝 7248 · 4815 · 3792 s → 방전 2295 · 1050 · 668 s (인쇄 재현) · Fig. 8(d) 3.5 V 교차 53.68 · 43.51 · 37.67 % (재현)].

- [카드 산술] CC 구간 충전 = 2263/3600 · 2 × 1011/3600 · 3 × 615/3600 = **62.86 · 56.17 · 51.25 %** → CV 가 **10.97 · 17.69 · 22.63 %p** 를 더함 · CV 유지 2690 · 2754 · 2509 s [판독] · CC 끝 SOC = 0.849 · 0.759 · 0.693 (Fig. 11 · 13 의 실선 끝 [판독] 0.850 · 0.759 · 0.692 와 같다 → SOC 정의 확인).
- 방전 용량 = 시간 × 속도 (2294/3600 = 63.72 % ✓) — 방전은 끝 급강하 전까지 거의 다 쓴다.  3.5 → 2.4 V 로 낮추면 **+10.04 · +14.82 · +17.96 %p** [인쇄 · 산술 10.03 · 14.82 · 17.96].
- 1C 끝: 3.4 → 2.4 V 가 ≈73 s · 2.03 % (= 73/3600 ✓) · 끝에서 Li 자리 **11.11 % 비어 있음** · 3.5 → 2.4 V 동안 접촉 분율 변화 ≤ **0.019 %p** — 끝 급강하는 접촉이 아니라 표면 공석 부족 (*"a low concentration of vacancies at the reacting surfaces"*) [인쇄 p.10 · `txt_p10_end_discharge_vacancy_contact_0019pp.png`].
- 실험 대조 = 정성 한 문장 (LiNbO₃ 피복 NMC811/LPSCl/Li [41] · 건식 NMC811/LPSCl/In 1C [43] 에도 끝 급강하 · Li–In 1.8 V ≈ Li 2.42 V [44]) [인쇄 p.10].
- [카드 산술] 이론 용량을 mAh g⁻¹ 로: c_max/ρ = 51 554/4.77 (ρ 가정) → 289.7 mAh g⁻¹ → 1C 충전 73.83 % ≈ 214 · 2.4 V 방전 63.72 % ≈ 185 mAh g⁻¹ (참고만).

### 3-7. 절별 결과 ③ — §3.3.1 분리막 · 집전체 계면 (p.10–11 · Fig. 9 · 10)

- 충전 중 다섯 SOC (0.197 · 0.395 · 0.592 · 0.789 · 0.986 = 점유 0.844 → 0.260) [인쇄]: 두 계면 다 봉우리가 SOC 0.197–0.592 에서 빨리 크고 그 뒤 거의 그대로 · 길이 평균은 계속 증가.
- **분리막 쪽 최대 = 옆 경계 x = 0 µm** 근처 · **집전체 쪽 최대 = x = 23.40 µm** · 분리막 쪽이 봉우리 · 평균 모두 큼 · SOC 0.986 분리막 봉우리 **0.1255 / 0.1135 / 0.0956** (1C / 2C / 3C) · 집전체 봉우리 **0.0556–0.0583** (2C 최대) · 마지막 상태 길이 평균은 속도와 함께 감소 [인쇄 p.10–11].
- 봉우리가 대칭 경계 (x = 0) 위에 있다 — 대칭 조건이 만든 인공 집중일 수 있다 [카드 해석 · 원문 말 없음].  Fig. 9 · 10 은 3D 원근 그림이라 값은 본문 숫자만 쓴다 ([판독] 안 함).
- 이 손상 값 (≤ 0.13) 은 d_crit 0.95 에 한참 못 미친다 → **두 거시 계면은 이 계산에서 갈라지지 않았다** [카드 해석].

### 3-8. ★ 절별 결과 ④ — §3.3.2 NMC/SE 계면 (p.11 · Fig. 11 · `txt_p11_discharge_interface_rate_cracked_lengths.png`)

| 양 | 1C | 2C | 3C | 표지 |
|---|---|---|---|---|
| CC 끝 f_L (충전) | 0.273 (본문 27.50 %) | 0.212 | 0.159 (본문 16.09 %) | [판독] · [인쇄 p.11] |
| 충전 끝 (SOC ≈1) S_d · f_L | 0.816 · 0.630 | 0.789 · 0.559 | 0.754 · 0.480 | [판독] |
| CV 중 생긴 몫 (f_L) | **57 %** | **62 %** | **67 %** | [카드 산술 · (0.630 − 0.273)/0.630 …] · 본문 *"more than half"* |
| SOC 0.459 충전 S_d · f_L | 0.289 · 4.00 % | (0.296 · 3.0 % [판독]) | 0.300 · 2.06 % | [인쇄] |
| SOC 0.459 방전 S_d · f_L | 0.838 · 66.61 % | (0.809 · 59.15 % [판독]) | 0.778 · 52.10 % | [인쇄] |
| 2.4 V 갈라진 길이 (µm) | **250.21** | **222.12** | **195.60** | [인쇄] (÷ 375.46 = 66.64 · 59.16 · 52.10 %) |
| 방전 중 증가 | S_d ≈ +0.02 · f_L +3.3–4.1 %p | | | [인쇄] · [판독 +3.7 · +3.3 · +4.0] |

- f_L 은 SOC ≈0.4 까지 0 근처 → 그 뒤 증가 · 초반엔 높은 속도의 S_d 가 크지만 CV 에서 곡선이 엇갈려 충전 끝엔 1C 가 최대 · 3C 최소 [인쇄].
- **해석의 빈 곳**: 높은 속도가 계면을 덜 깨는 기전 설명은 *"This difference reflects the interfacial damage accumulated during the preceding charge, particularly during the constant-voltage hold."* 한 문장뿐 — CV 진입 SOC 가 속도마다 달라 (0.85 · 0.76 · 0.69) '같은 SOC' 비교가 CC 와 CV 를 섞는다 [카드 해석 · §10 ⑨].

### 3-9. ★ 절별 결과 ⑤ — §3.4 몸체 손상 (p.11–12 · Fig. 12–15)

- **CC 충전 끝** (4.2 V · Fig. 12) [인쇄 p.11]: 평균 점유 **0.361 / 0.428 / 0.477** · 높은 속도일수록 입자 안쪽 Li 가 남고 입자마다 차이 큼 · 인장 응력이 계면 일부 (주변 SE 가 수축을 구속하는 곳) 에 집중 · NMC 균열 면적 **1.58 → 5.08 %** · 계면 균열 길이 **27.50 → 16.09 %** (1C → 3C).  [판독 Fig. 12] 제1 주응력 색 눈금 −150 … 750 MPa · NMC 테두리 띠가 노랑-빨강 (≈ 400–700 MPa 영역) · 공극은 흰 구멍.
- 같은 SOC 0.730 (충전) NMC f_A **1.42 · 3.08 · 5.73 %** [인쇄] · [판독 0.0142 · 0.0308 · 0.0574].
- SE (Fig. 13b · d) [인쇄 p.12]: 초반 곡선 붙음 · 3C 가 대체로 적음 · 충전 끝 SE f_A **2.85 · 2.36 · 1.82 %** ([판독] 0.0285 · 0.0236 · 0.0182) · ⇒ 속도가 NMC 와 SE 균열을 **반대로** 움직인다.
- [판독 Fig. 13 충전 끝 V_d] NMC 0.229 · 0.287 · 0.351 · SE 0.171 · 0.154 · 0.139.
- **2.4 V 방전 끝** (Fig. 14) [인쇄 p.12]: 평균 점유 **0.8889 · 0.8348 · 0.8075** · 1C 는 많은 입자가 거의 다 리튬화 · 2C · 3C 는 한 입자 안에 Li 많은 곳 / 적은 곳 공존 (반응 가능한 계면에서만 들어가서 — [판독 Fig. 14] 입자 안 색이 한쪽에서 다른 쪽으로 기울어짐) · 응력은 충전 끝보다 약함 · 균열 띠가 3C 에서 입자를 가로지름 · NMC f_A **2.13 · 4.69 · 7.68 %**.
- 방전 중 변화 (Fig. 15) [인쇄 p.12]: V_d 증가 < 0.004 · f_A < 0.15 %p · **몸체 손상은 거의 다 충전 때 생김** · SOC 0.459 에서 NMC f_A **2.12 · 4.69 · 7.67 %** · SE **2.97 · 2.47 · 1.96 %** ([판독] 0.0213 · 0.0469 · 0.0767 · 0.0297 · 0.0247 · 0.0196).
- ⚠ 이 몸체 균열은 **전압에 들어가지 않는다** — D_p · κ_SE · κ_AP 가 손상과 무관 (p.5) → NMC 균열 면적이 3.6 배 (1C → 3C) 늘어도 확산 · 전도는 그대로이고, 전압 차이는 반응 면적 (계면) 으로만 온다 [인쇄 p.5 · 카드 해석].

### 3-10. ★ 절별 결과 ⑥ — §3.5 접촉 손실의 효과 (p.13–14 · Fig. 16 · `txt_p14_contact_loss_voltage_capacity_penalty.png`)

- 설계 [인쇄 p.13]: 같은 초기장 · 매개변수 · 규약으로 두 번 — ① d > 0.95 마디 전류 0 (feedback on) ② 기하 계면 전부 반응 (off) · 두 경우 모두 변위 · 점소성 · 손상은 푼다 · 점유 한계는 같다.
- 결과 [인쇄 p.14 · Fig. 16(d) 표]:

| 속도 | 방전 SOC 0.459 (점유 0.65) 남은 반응 면적 | 평균 패러데이 전류 밀도 배수 | ΔV (off − on) | 2.4 V 용량 손실 ΔQ | [판독] off 곡선 끝 · ΔV |
|---|---|---|---|---|---|
| 1C | **33.39 %** | ≈3.0 | **94 mV** | **8.49 %p** | 72.21 % · 95.7 mV |
| 2C | **40.85 %** | 2.45 | ≈124 mV | **11.06 %p** | 69.41 % · 125.5 mV |
| 3C | **47.90 %** | 2.09 | ≈124 mV | **11.00 %p** | 66.64 % · 125.0 mV |

- 1C 대조 (off) 는 2.400436 V 에서 용량을 읽음 (0.436 mV 위) [인쇄].  [카드 산술] 배수 = 1/0.3339 · 1/0.4085 · 1/0.479 = 2.995 · 2.448 · 2.088 ✓ · 1C 대조의 CE = 72.21/73.83 = 97.8 % (대조의 충전 용량은 인쇄 안 됨 — 같다고 가정).
- [카드 산술 · BV 대칭 · i₀ = i₀,ref 고정 가정 · i₀(c) 꼴 [미확인]] 활성화 과전압만: 1C 16.9 → 45.3 mV (+28) · 3C 45.3 → 75.9 mV (+31) → ΔV 94 · 124 mV 의 **≈30 %** 만 전하 이동 몫, 나머지는 수송 · 농도 분극 (저자: *"combined effects of charge-transfer and transport polarization"*).
- 결론 4 의 상대값 [인쇄 p.14]: 3C 가 1C 보다 3.90 % 낮은 전압 ([판독 산술] 3.4797/3.6203 = −3.88 %) · 접촉 손실 −2.54 % (1C) · −3.45 % (3C) ([판독] −2.58 · −3.47 %) · 용량 손실 11.75 · 16.5 % (= 8.49/72.21 · 11.00/66.63 ✓ [카드 산술]).

### 3-11. 절별 결과 ⑦ — 부록 A 격자 · l_c 민감도 (p.14–15 · Table A1 · `tab_A1.png` · `txt_p14_appendix_a_mesh_lc_sensitivity_capacity.png`)

| 비교 (2C · SOC 0.459) | 단계 | 전압 (V) | ΔV (mV) | 갈라진 길이 (µm) | Δ (µm) |
|---|---|---|---|---|---|
| 기본 → 세분 격자 | 충전 | 3.8996 → 3.8997 | +0.15 | 11.48 → 12.38 | +0.90 |
| 기본 → 세분 격자 | 방전 | 3.5339 → 3.5189 | −14.93 | 222.09 → 233.72 | +11.63 |
| l_c 0.10 → 0.15 µm (세분) | 충전 | 3.8997 → 3.8994 | −0.29 | 12.38 → 10.52 | −1.86 |
| l_c 0.10 → 0.15 µm (세분) | 방전 | 3.5189 → 3.5965 | **+77.54** | 233.72 → 170.27 | **−63.45** |

[인쇄 Table A1] · NMC 평균 손상 최대 차: 격자 0.0061 · l_c 0.1093 (NMC) · 0.0326 (SE) · 2.4 V 방전 용량 **58.35 (기본) · 57.01 (세분) · 64.13 % (세분 + l_c 0.15)** [인쇄 p.14–15] · 본문 값 = 기본 격자 · l_c 0.10.  [카드 산술] 격자만으로 1.34 %p · l_c 로 **7.12 %p** — §3.5 의 접촉 손실 효과 11.06 %p 와 같은 자릿수 · Table A1 방전 2C 기본 3.5339 V 는 Fig. 8(d) 판독 3.5337 V 와 같다 (판독 검증).

### 3-12. ★ 절별 결과 ⑧ — 부록 B 건식 제조 · 180° 박리 (p.15–16 · Fig. B1 · 식 B.1 · `fig_B1.png` · `txt_p15_peel_eq_b1_effective_not_universal.png`)

- 막 [인쇄 p.15]: LPSCl (>99.9 %) : PTFE (F-104 · Mw 600 000) = **97 : 3** 막자 → 고전단 믹서 **10 000 rpm 3 분** (섬유화) → **60 °C 열간 압연 · 1.0 m/min · 5 회 · 간극 500 → 100 µm** · 양극 = NMC : LPSCl : 카본블랙 : PTFE **70 : 22 : 5 : 3** 같은 공정 · 전 과정 Ar 글러브박스.
- 박리 [인쇄 p.15]: SE 막 · 양극 · Al 박을 쌓아 **함께 압연** → 폭 w **25 mm** 띠 · 한 면을 양면 테이프로 금속판에 · 다른 면 180° · **10 mm/min** · 정상 구간 힘 F_c · **G_c = 2F_c/w** (B.1) · 각 배치 **반복 5** (산포 인쇄 없음).
- 결과 [인쇄 p.15]: **Γ_AP–SE 0.96 · Γ_ES–CC 0.65 · Γ_CC–AC 0.48 J m⁻²**.  [판독 Fig. B1(b) 점선 평균 · 카드 산술 ×2/25 mm] 초록 (AP–SE) 12.58 mN → **1.006** · 빨강 (ES–CC) 8.02 mN → **0.642** · 파랑 (CC–AC) 5.93 mN → **0.475 J m⁻²** — 뒤 둘은 인쇄와 같고 AP–SE 만 ≈5 % 높다 (대표 곡선 하나 ↔ 다섯 평균일 수 있음 [카드 해석]).
- ★ **무엇이 떨어졌나** [판독 Fig. B1(a)]: 왼쪽 배치는 금속판–접착–**복합 양극 (검정)**–테이프 이고 Γ_AP-SE 화살표가 양극 층을 가리킨다 → '입자–SE 계면' 이 아니라 **복합 양극 층의 박리 (층 안 또는 층–접착 사이)** 를 잰 것으로 읽힌다 [카드 해석].  저자도: *"Its use here concerns the effective response of the tested heterogeneous configurations, rather than a universal interface property. … For the active-particle/SE interface, transferring the test-level effective separation resistance to the particle-scale damage description is a modeling approximation."* (p.15) · 모드 II · 혼합 모드 시험 없음 → 스칼라 G_c 하나 (p.15–16).

### 3-13. 절별 결과 ⑨ — 부록 C 초기 결함 하나 (p.16 · Fig. C1 · `fig_C1.png`)

- 1C · 계면 박리 **4 µm** (안쪽 입자 둘레 ¼ · 반지름 2.48 µm · 중심 (16.05, 17.70) µm · 호 중점 −30°) · 이력 장 하한 = 120 × G_c/(2l_c) 를 호 위에 (Borden 2012 [47]) · 처음 갈라진 길이 **4.03 µm (1.07 %)** [인쇄 p.16].
- 결과 [인쇄]: 충전 중 최대 차 4.76 %p (접촉) · 5.83 %p (새 균열) · SOC 0.459 충전 접촉 96.00 ↔ 94.61 % · 방전 33.39 ↔ **35.06 %** · 새 균열 66.61 ↔ 63.87 % · 2.4 V 접촉 33.36 ↔ 35.04 % · 용량 63.72 ↔ **62.87 %** (−0.85 %p) · *"This result applies to one flaw at 1C."* · [판독 digitized] 같은 값 재현 (0.9601 · 0.9459 · 0.3342 · 0.3506 · 0.6661 · 0.6386).
- **결함이 있으면 접촉은 오히려 더 남는다** (35.06 > 33.39 %) — 그런데 용량은 0.85 %p 적다 · 기전 서술 없음 [카드 해석 · 원문 말 없음].

### 3-14. [카드 산술] 묶음 (원문에 없는 값 — 식 병기)

1. **AT-2 1D 균질 강도** σ_c = (9/16)√(E G_c/(3 l_c)): NMC (175.27 GPa · 0.50) **304 MPa** · SE (29 GPa · 6.15) **434 MPa** · 계면 (0.96) SE 쪽 171 · NMC 쪽 421 MPa · l_c 0.15 µm 면 × 0.816 — 길이 척도가 곧 강도 (comparison_vs_ours_DEM §F 의 [Taghikhani25] 줄 ④ 와 같은 논점) · 평면 변형 · 하이브리드 분리로 실제 문턱은 달라짐.
2. **SE G_c 짝 안 맞음**: Song 2025 의 6.15 = K_Ic² / E (K 0.17 MPa·m^½ · **E 4.7 GPa**) [다른 카드]. 모델 E_SE 29 GPa 와 짝지으면 K_Ic = √(6.15 × 29 × 10⁹) = **0.42 MPa·m^½** (측정 0.17 의 2.5 배) · 거꾸로 K 0.17 · E 29 GPa 면 G_c = **1.0 J m⁻²** — 계면 0.96 과 같은 자릿수가 되어 SE 몸체가 훨씬 쉽게 깨질 것 [카드 해석].
3. **점소성이 흐르는 응력**: ṗ = A_vp (f_vp/σ_ref)^20 · 무손상 → ṗ 10⁻⁵ · 10⁻⁶ s⁻¹ 에 f/σ_ref = 0.815 · 0.726 → **σ_vm ≈ 1.22 · 1.16 GPa** · f = 0.1 σ_y0 면 ṗ = 6 × 10⁻²⁴ s⁻¹.  즉 SE 는 von Mises 1.1 GPa 아래에서 사실상 탄성이고, 그 전에 인장 강도 (≈ 0.43 GPa · 1) 로 깨진다 — 소성은 손상 띠 (g(d) σ_y0 → 0 이지만 σ_ref 는 670 고정이라 여전히 느림) 와 순수 전단 · 압축 집중에서만 [카드 해석].  원문에 소성 변형률 p 의 장 · 크기 · '탄성만' 대조 계산이 없다 (§10 ⑩).
4. **화학 변형 크기**: Ω c_max / 3 = 1.8 × 10⁻⁶ × 51 554 / 3 = **3.09 %** (점유 1 당 면내 선변형) → 0.99 → 0.25 창 2.29 % · 면적 4.6 % · 3D 부피 환산 6.9 % — Koerver 2018 XRD NCM-811 −6.5 % (x ≈ 0.15) [다른 카드 L9] 와 총량은 비슷하나 실제는 x < 0.4 에서 몰리는데 (같은 카드 L133) 이 모델은 선형으로 고르게 준다 · CC 끝 (점유 0.361 · 1C) 면내 1.95 %.
5. **전류 밀도 · 과전압**: §3-4 · §3-10 (1C 1.63 A m⁻² · 활성화 몫 ≈30 %).
6. **용량 단위**: §3-6 (289.7 mAh g⁻¹ · ρ 가정).
7. **부피 분율**: §3-1 (질량비 → 고체 부피 NMC 45.9 % ↔ RVE 54.6 %).
8. **결론 숫자 반올림**: 결론 2 '261 %' = (7.67 − 2.12)/2.12 = **261.8 %** · 결론 3 '43.0 %' = 47.90/33.39 − 1 = **43.5 %** (§10 ⑧).

### 3-15. ★ 저자가 적은 한계 (원문 문장)

- *"Residual stresses or flaws introduced by calendering and stacking could alter crack initiation and subsequent contact loss (Appendix C examines one initial NMC/SE interfacial flaw)."* (p.6)
- *"The present RVE represents the coupled damage mechanisms and is not a geometrically resolved reconstruction of the experimental electrode."* (p.6)
- *"If coating defects expose the sulfide at 4.2 V, oxidation products can add interfacial resistance and redistribute the reaction current."* (p.5)
- *"Its use here concerns the effective response of the tested heterogeneous configurations, rather than a universal interface property."* (p.15)
- *"Independent Mode-II characterization and systematic testing under controlled mixed-mode loading would require dedicated experimental configurations."* (p.15)
- *"This result applies to one flaw at 1C. Other flaw locations, a larger initial defect population, or manufacturing residual stresses could alter the contact and capacity response."* (p.16)
- 쓰지 않은 한계: 2D · 첫 사이클 하나 · 검증 실험 없음 · l_c 선택 근거 · 손상과 무관한 수송 · 압력 한 값.

## 4. ★ 방법 — 식 번호별 · 차원 점검 · 입자 처리

### 4-1. ★ 식 (1)–(35) · (B.1) — 하나씩 (크롭 = `eq_NN_….png` · 400 dpi)

| 식 | 내용 | 차원 점검 (이 카드) | 크롭 |
|---|---|---|---|
| (1) | Ψ^f = ∫_Γ G_c dΓ | [J m⁻²][m²] = J ✓ (3D 기준) | `eq_01_…` |
| (2) | Ψ^f ≈ ∫_Ω G_c γ dΩ (Bourdin 2000) | γ [m⁻¹] → J ✓ | `eq_02_…` |
| (3) | γ = d²/(2l_c) + (l_c/2)\|∇d\|² (AT-2) | 두 항 m⁻¹ ✓ | `eq_03_…` |
| (4) | G_c^loc = [1 − (1 − φ)²] G_c,interface + (1 − φ)² G_c,bulk | 가중치 합 1 ✓ · φ = 1 → 계면값 | `eq_04_…` |
| (5) | −l_i²∇²φ + φ = 0 · φ\|Γ = 1 | 무차원 ✓ · 다른 경계 법선 유속 0 | `eq_05_…` |
| (6) | w_cc = exp(−\|y − y_cc\|/l_i) · w_es 같은 꼴 | 무차원 ✓ · y_cc 5 · y_es 35 µm | `eq_06_…` |
| (7) | G_c = (1 − w_cc)(1 − w_es)G_c^loc + w_cc G_c,cc + (1 − w_cc) w_es G_c,es | 가중치 합 = 1 ✓ [카드 산술 전개] | `eq_07_…` |
| (8) | ε = ½(∇u + ∇uᵀ) | 무차원 ✓ (작은 변형) | `eq_08_…` |
| (9) | ε = ε_e + ε_c (NMC) | ✓ | `eq_09_…` |
| (10) | ε = ε_e + **ε_p** (SE) | ✓ · ⚠ 기호: 본문 · 식 16–17 은 ε^vp (§10 ④) | `eq_10_…` |
| (11) | E(d) = g(d)E₀ · g = (1 − d*)² + k · d* = min[1, max(0, d)] | ✓ | `eq_11_…` |
| (12) | ∇·σ = 0 · σ = g(d)[K tr(ε^e) I + 2μ ε^e_dev] | Pa ✓ · ⚠ **압축 부피 강성도 g(d) 로 깎음** (구동만 인장 분리 · 13) — 깨진 띠가 압축에서도 무름 (적층압 10 MPa 아래 겹침 가능 · 접촉 규칙 없음) [카드 해석] | `eq_12_…` |
| (13) | ψ⁺ = (K/2)⟨tr ε^e⟩₊² + μ ε^e_dev : ε^e_dev | J m⁻³ ✓ · 정수압 압축 구동 0 | `eq_13_…` |
| (14) | s = σ − ⅓tr(σ)I · σ_vm = √(3/2 s:s) · f_vp = σ_vm − g(d)σ_y0 | Pa ✓ | `eq_14_…` |
| (15) | ṗ = A_vp ⟨f_vp/σ_ref⟩₊^n · σ_ref = σ_y0 | s⁻¹ ✓ | `eq_15_…` |
| (16) | ε̇^vp = (3/2) ṗ s/σ_vm · ṗ = √(2/3 ε̇^vp : ε̇^vp) | s⁻¹ ✓ · 부피 보존 흐름 | `eq_16_…` |
| (17) | 후진 오일러 ε^vp_{j+1} = ε^vp_j + Δt ε̇^vp_{j+1} | ✓ | `eq_17_…` |
| (18) | ε^ch = Ω_Li (c − c₀)/3 (e_x⊗e_x + e_y⊗e_y) | [m³ mol⁻¹][mol m⁻³] = 무차원 ✓ · 면 밖 0 (2D 규칙) | `eq_18_…` |
| (19) | ∂c/∂t + ∇·J_AP = 0 | mol m⁻³ s⁻¹ ✓ | `eq_19_…` |
| (20) | J_AP = −D_p ∇c | mol m⁻² s⁻¹ ✓ · D 상수 · 응력 항 없음 | `eq_20_…` |
| (21) | i_SE = −κ_SE ∇φ_SE | A m⁻² ✓ · ⚠ φ 기호가 식 4–5 계면 장과 겹침 | `eq_21_…` |
| (22) | ∇·i_SE = 0 | ✓ | `eq_22_…` |
| (23) | J_SE = i_SE/F | mol m⁻² s⁻¹ ✓ | `eq_23_…` |
| (24) | i_AP = −κ_AP ∇φ_AP | ✓ | `eq_24_…` |
| (25) | ∇·i_AP = 0 | ✓ | `eq_25_…` |
| (26) | j_BV = a(d) i₀(c)[exp(α_aFη/RT) − exp(−α_cFη/RT)] · η = φ_AP − φ_SE − U(c) | A m⁻² ✓ · 지수 무차원 ✓ · a(d) = 1 (d ≤ 0.95) / 0 · i₀(c) 꼴 [미확인] · 응력 항 없음 (본 카드 Taghikhani 식 40 과 다름) | `eq_26_…` |
| (27) | J_in = −j_BV/F | ✓ | `eq_27_…` |
| (28) | H(t) = max ψ⁺(τ), 0 ≤ τ ≤ t | J m⁻³ ✓ | `eq_28_…` |
| (29) | H_j = max(H_{j−1}, ψ⁺_j) · H₀ = 0 | ✓ | `eq_29_…` |
| (30) | 𝓗_AP = H · 𝓗_SE = H + g(d)σ_y0 p | [Pa][−] = J m⁻³ ✓ · ⚠ 둘째 항은 소성 일의 근사 (σ_y × p) 이고 **현재 g(d)** 를 써서 d 가 커지면 줄어든다 (단조 아님) [카드 해석] | `eq_30_…` |
| (31) | −∇·(G_c l_c ∇d) + G_c d/l_c = 2(1 − d)𝓗 | 세 항 J m⁻³ ✓ · (3) + g = (1 − d)² 의 변분과 일관 ✓ (k 무시) | `eq_31_…` |
| (32) | n·(G_c l_c ∇d) = 0 · d(x, 0) = 0 | ✓ | `eq_32_…` |
| (33) | σn = −p_ext n | Pa ✓ · 10 MPa | `eq_33_…` |
| (34) | V_d = (1/A)∫d dA · S_d = (1/L)∫d ds | 무차원 ✓ | `eq_34_…` |
| (35) | f_A · f_L = 1(d > 0.95) 의 평균 | 무차원 ✓ | `eq_35_…` |
| (B.1) | G_c = 2F_c/w | [N]/[m] = J m⁻² ✓ · 180° 얇은 막 박리 (Kendall 1975 의 기하 일 항 · 막 신장 · 소성 · 박리 각 소산 무시) | `eq_B1_…` |

⇒ **차원은 전부 맞다** (인쇄 식 오류 0) — 기호 문제만 셋 (ε_p ↔ ε^vp · φ 두 뜻 · 그림의 η ↔ 식의 φ · 'CC' 두 뜻 §10 ④).

### 4-2. 풀이 사슬

단계마다 ① 전위 · 농도 (19)–(27) → ② 손상 (31) (이력 28–30) → ③ 변위 + 점소성 (12)–(17) (화학 변형 18 · 압력 33) — 결합은 화학 변형 (농도 → 역학) · 이력 (역학 → 손상) · g(d) (손상 → 강성 · 항복) · a(d) (손상 → 반응 면적) 넷 [인쇄 p.6].  응력 → 확산 · 응력 → 평형 전위 결합은 **없다** (본 카드 Taghikhani 식 24 · 40 과 다름).

### 4-3. 입자 처리 ★

NMC 2 차 입자 = 균질 등방 원 (*"We treat each polycrystalline NMC811 secondary particle as a homogeneous solid"* p.6) · 1 차 입자 · 입계 · 방위 없음 · 입자끼리 접점 없음 · 입자 운동 · 재배열 없음 (작은 변형) · SE = 연속 매트릭스 (입자 경계 없음) · 공극 = 고정 구멍.  ⇒ 입자 계 (DEM) 가 아니라 **주어진 단면 위의 연속체**.

### 4-4. ★ 이 묶음의 네 질문 (원문 문장과 위치)

- (i) **DEM 한계 문장**: 없음 (DEM · discrete 0 회).  선행 모델 비판은 단일 입자 · 다입자 연속체 (Bucci · Zhang · Bistri · Taghikhani · Wang) 범위 (p.1–2 · Table 1).
- (ii) **소성 · 큰 변형이 어려운 이유와 우회**: 이유 서술 없음.  우회 = SE 를 **작은 변형 점소성** (경화 없음 · Vadhva 2023 값) 으로 · 항복 = 경도 ⅓ (p.4) · 손상이 항복을 깎음 · 이력에 소성 일 근사 더함 (30).  맞춘 값 0 · 검증 0 · 소성 크기 보고 0.
- (iii) **2D ↔ 3D**: 2D 평면 변형 · 면 밖 화학 변형 0 (p.4) · 2D 이유 · 3D 전이 서술 없음.  [본 카드 Taghikhani] *"The fracture effects are exaggerated in a 2D model because the cracks propagate infinitely in the out-of-plane direction."* 와 같은 한계가 그대로 걸린다 [카드 해석].
- (iv) **탈압**: 없음 — 적층압 10 MPa 일정 · 성형 잔류 응력 0 · 성형 이력 0.

### 4-5. 기법 미니 용어집

- **AT-2**: Ambrosio–Tortorelli 2 형 — γ 에 d² 항 (문턱 없음 · 하중 시작부터 d > 0) · AT-1 (본 카드 Taghikhani) 은 d 1 차 항 + 문턱.
- **하이브리드 분리**: 구동 에너지는 인장 부분만 (13), 응력은 전부 깎음 (12) — 수렴은 쉽지만 압축 쪽 강성도 사라짐.
- **Chaboche 꼴 과응력 (Perzyna 류)**: 항복면 밖 거리 f 에 거듭제곱 ṗ ∝ f^n · 경화 · 배응력 없는 가장 단순한 판 (이 논문은 *"We neglect isotropic and kinematic hardening"* p.4).
- **접촉 표시 a(d)**: d 문턱 0.95 로 반응을 켜고 끄는 이진 함수 (Bielefeld 2022 [39] 근거로 인용).
- **feedback on / off**: 접촉 손실을 반응에 거는 / 안 거는 쌍 계산 (둘 다 역학 · 손상은 같은 식).

## 5. Figure set ★ (전부 `litdb/figures/kong2027_…/` · 다시 자른 것은 figures.json `recrop` · 손 크롭 `manual_crop`)

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | (a) Li 금속 \| 황화물 분리막 \| 복합 양극 \| Al 집전체 그림 (원 입자 · Li⁺ 화살표 · 균열 그림) (b) SE 층 / 양극 계면 SEM [6 = Lee 2025 공동 압연] (c) SE 균열 · 박리 SEM [7 = Koerver 2017] (d) NMC 입자 균열 [8 = Jones 2025 μCT] | 다른 논문 그림 재수록 — 정성 |
| Fig. 2 | 날카로운 / 퍼진 균열 · 계면 표현 (Γ · d · η) · 경계 기호 | 식 (1)–(5) 그림 |
| Fig. 3 | (a) 30 × 40 µm RVE · 10 MPa · 위 분리막 5 µm · 아래 집전체 5 µm · NMC 회색 · 공극 노랑 · 옆 대칭 (b) η 띠 (NMC 둘레 · y 5 · 35 µm 선) | §3-1 판독 · 우리 단계 7 기하 비교 |
| Fig. 4 | 단일 입자 시험 기하 (지름 5 µm / 6 µm 정사각 · 위 초록 하중 화살표) · η 띠 | §3-5 |
| Fig. 5 | 단일 입자 c/c_max · d — 탈리튬 / 리튬화 × 1C/2C/3C | §3-5 · 균열 모양 |
| Fig. 6 | 탈리튬 평균 손상 (a) NMC (b) SE ⚠ 7(b) 와 같은 곡선 (c) 계면 S_d | §3-5 · §10 ② |
| Fig. 7 | 리튬화 평균 손상 (a)(b)(c) | §3-5 |
| Fig. 8 | (a)–(c) 1C/2C/3C 전압 · SOC 대 시간 (d) 방전 전압 대 용량 (3.5 · 2.4 V 선) | §3-6 · digitized |
| Fig. 9 | 분리막 / 양극 계면 d 대 위치 (SOC 다섯 · 3D 원근) | §3-7 (판독 안 함) |
| Fig. 10 | 집전체 / 양극 계면 d 대 위치 | §3-7 |
| Fig. 11 | NMC/SE 계면 S_d · f_L — 충전 (CC 실선 · CV 점선) · 방전 | §3-8 · digitized |
| Fig. 12 | CC 충전 끝 c/c_max · 제1 주응력 (−150 … 750 MPa) · d | §3-9 |
| Fig. 13 | 충전 중 몸체 V_d · f_A (NMC · SE) | §3-9 · digitized |
| Fig. 14 | 2.4 V 방전 끝 c/c_max · 응력 · d | §3-9 |
| Fig. 15 | 방전 중 몸체 V_d · f_A (거의 평탄) | §3-9 · digitized |
| Fig. 16 | 방전 곡선 feedback on/off (a)–(c) · (d) ΔQ · ΔV 표 | §3-10 · digitized · ★ 결과 전 대조 틀 |
| Fig. B1 | (a) 180° 박리 배치 두 가지 (b) 힘–변위 (Γ_ES-CC 빨강 · Γ_CC-AC 파랑 · Γ_AP-SE 초록 · 점선 평균) | §3-12 |
| Fig. C1 | 초기 결함 · 기준 — 유효 접촉 · 새 균열 (충전 · 방전) | §3-13 |
| Table 1 | 선행 모델 비교 (입자 균열 · SE 손상 · 계면 손상 · 기하 · 구성식) | §7-2 |
| Table 2 | 모델 매개변수 | §3-2 |
| Table 3 | 첫 사이클 용량 · CE (3.5 · 2.4 V) | §3-6 |
| Table A1 | 격자 · l_c 민감도 (2C · SOC 0.459) | §3-11 |

## 6. Post-processing ★

- 손상 지표 넷 (34–35): 면적 평균 V_d · 길이 평균 S_d · 문턱 분율 f_A · f_L (d > 0.95) · 반응 면적 비 A_eff/A₀ = 1 − f_L (p.6).
- 같은 SOC 비교 (속도마다 CV 진입이 달라 '같은 점유' 로 맞춤) · 같은 색 눈금 (Fig. 12 ↔ 14).
- 쌍 계산 차이 (feedback on − off) 로 접촉 손실의 순효과를 분리 (§3.5).
- 컷오프는 수렴 상태 사이 보간 (Table A1 · 부록 C · 1C 대조 2.400436 V).
- 없는 것: 응력 통계 (평균 · 분포) · 소성 변형률 장 · 균열 개수 · 입자별 손상 · 계면 열림 · 여러 단면 · 여러 사이클.

## 7. 우리 DEM + MPM 대비 → `our_dem_baseline.md` (우리 수치는 COMMON.md · CLAUDE.md · 다른 카드 출처 병기)

### 7-1. 비교표 (모든 행에서 **차원 · 구성식 · 무엇을 계산하는지가 다르다**)

| 축 | 이 논문 | 우리 | 같은 표에? |
|---|---|---|---|
| 계산 대상 | 운전 (충방전) 중 손상 · 반응 면적 | 성형 가압 ≈300 MPa · 탈압 · 형상 · 수송 (단계 4–7) | ✗ (다른 공정 구간) |
| 차원 | 2D 평면 변형 · 30 × 30 µm 양극 | DEM 3D · MPM 2D/3D | ✗ |
| SE 탄성 | E 29 GPa · ν 0.30 | DEM E_eff 1.35 GPa (18 배 연화) · MPM E 1.53 · ν 0.49 [우리] | ✗ (연화 · 보정값) |
| SE 항복 | σ_y0 670 MPa (경도 ⅓ · 점소성 n 20) | MPM σ_y 0.30 GPa (J2) · DEM Heckel P_y 138 MPa [우리] | ✗ (§7-4) |
| 기공 | 9.73 % 면적 (고정 구멍) | 순수 SE 10–13 % (랩 기준 · 진밀도 1.64) [우리] | ✗ (복합 · 2D 면적 · 압밀 결과 아님) |
| 압력 | 운전 10 MPa 한 값 | 성형 ≈300 MPa · 탈압 | ✗ |
| 계면 | phase-field G_c 0.96 (박리) · a(d) 이진 | 접촉 원장 (접촉 단위 · 재습윤 규칙 선택) | 방향만 |
| 입자 | NMC 원 26 개 (4.1–5.1 µm) 고정 | DEM 구 (이동 · 접촉) | ✗ |

### 7-2. ★ 본 카드 Taghikhani 2025 와 값 대조 (같은 계열 · 이 논문의 ref [25])

| 항목 | Taghikhani 2025 [다른 카드] | 이 논문 | 메모 |
|---|---|---|---|
| 형식 | AT-1 · 선형 탄성 · 무압/5/40 MPa · 0.1 C 충전 | AT-2 · SE 점소성 · 10 MPa · 1/2/3C 한 사이클 | 이 논문이 소성 · 거시 계면 · 방전 · 쌍 계산 추가 |
| E_SE · ν | 22.1 GPa · 0.37 (DFT) | 29 GPa · 0.30 | |
| G_c SE | 2.785 (McGrogan 유리) | 6.15 (Song 다공 펠릿 · 짝 안 맞음 §3-14 ②) | |
| G_c NMC | 2.5 (Lim 2017) | 0.50 (Han 2025 평판 펀치) | 1/5 |
| G_c 계면 | 1.0 (가정 · 출처 없음) | 0.96 (박리 · 층 박리일 가능성 §3-12) | 거의 같은 값 |
| 길이 | ℓ₀ 0.1 µm | l_c = l_i 0.1 µm | 같음 · 둘 다 근거 없음 |
| E_NMC · c_max · κ_AP | 175.27 · 51 554 · 100 | 같음 | 같은 표 계보 |
| κ_SE | 0.7 mS cm⁻¹ | 0.7 S m⁻¹ | 10 배 (§10 ⑦) |
| 손상 → 반응 | i₀ × (1 − ξ)² (연속) | a(d) 이진 (0.95) | |
| 손상 → 수송 | 확산도 (1 − ξ)² | 없음 | |
| 응력 → 반응 · 확산 | 있음 (식 24 · 40) | 없음 | |
| 검증 | Bielefeld 2022 전압 곡선 한 벌 | 없음 | |
| Table 1 의 평가 | 이 논문은 Taghikhani 를 "입자 균열 √ · SE 손상 √ · 계면 √ · 탄성" 으로 정리 + *"neglected the interface between the electrolyte layer and the cathode active layer"* (p.2) | [다른 카드] 본 카드의 계면 G_c 는 전극–전해질 (NMC–LPSC) 계면만 · 분리막과 양극 SE 는 같은 재료 → 별도 계면 없음 — **어긋남 없음** | |

### 7-3. ★ 오늘 묶음 I2 Hu 2027 · I3 Nadernia 2026 · B1 Liu–Bruce 2023 · B2 Moradi 2025 와의 관계 (코디네이터 질문)

| | I2 `hu2027_…` | I3 `nadernia2026_…` | B1 `liu2023_…` | B2 `moradi2025_…` | 이 논문 |
|---|---|---|---|---|---|
| 종류 | 2D FEM + CZM + 확률장 + 실험 맞춤 | 실험 (건식 HEBM 공정 · EIS) | 실험 | 실험 | 2D FEM phase-field + 박리 |
| 압력 | 고정 경계 · 압력 0 변수 [다른 카드] | EIS 25 MPa [다른 카드] | 운전 0.1–50 MPa · 문턱 ≥2 MPa (부피 변화 3.8 %) [다른 카드] | 0.2–5 MPa · 응력 부호 [다른 카드] | **10 MPa 한 값** |
| 계면 손상 → 반응 | 전위 도약 (1 − D) — D ≈3 % 에서 과전압 부호 반전 [다른 카드 §5 ④] | — | 정성 (틈) | Li 쪽 공극 | i₀ 앞 이진 a(d) — Hu 의 부호 문제 없음 |
| '건식' | — | 건식 = **고에너지 볼밀 + 450 °C 피복** | — | — | 건식 = **PTFE 섬유화 + 열간 압연** (같은 낱말 · 다른 공정) |
| LiNbO₃ | — | 피복 공정 자체가 주제 · 무코팅 HEBM 첫 사이클 감소 큼 [다른 카드] | — | — | 저항 0 · 부반응 0 인 **이상 피복 가정** |
| 셋을 잇는 것 | — | — | — | — | **방향만**: "충전 수축 → 계면 열림 → 반응 면적 ↓ → 분극 ↑" 는 Hu · B1 과 같은 그림.  B1 의 '2 MPa 면 접촉 유지' 는 이 모델로 시험할 수 없다 — 깨진 띠가 압축 강성도 잃고 (식 12) 재접촉 규칙이 없어 **압력이 갈라진 계면을 다시 닫을 길이 없다** [카드 해석].  10 MPa (B1 문턱의 5 배) 에서 계면 2/3 가 끊긴다는 결과는 B1 과 같은 눈금이 아니다 (2D 균열 = 면 밖 무한 · 첫 사이클 · NMC811 부피 6.9 % ↔ Nb₂O₅ 3.8 %) |

⇒ 남의 카드에 고칠 숫자 없음 · **어긋남 0** (Nadernia 와 '건식' 뜻이 다르다는 것만 적음).

### 7-4. ★ LPSCl 물성 계보 — 이 논문 값을 어디에 놓나

- **E**: 29 (Vadhva [34] · 원문 미확인) ↔ 22.1 (DFT · deng2016 · 본 카드) ↔ 27.6 (나노압입 · lee2025_heckel) ↔ 4.7 ± 1.1 (다공 13 % 펠릿 굽힘 · song2025_porous) [다른 카드] ↔ 우리 DFT E_VRH 22.06 · DEM 1.35 · MPM 1.53 [우리].  ⇒ 29 는 **조밀 국부 (압입) 계열** 값이다 — 복합 양극의 다공 SE 매트릭스 값으로는 높다 [카드 해석].
- **σ_y**: 670 MPa (경도 ⅓) ↔ lee2025_heckel H 1.41 GPa → H/3 0.47 [다른 카드] ↔ Heckel σ_y,eff 0.10–0.13 GPa (같은 카드) ↔ 우리 MPM σ_y 0.30 GPa [우리] · palmer2026 카드가 적은 모델 LPSCl 경도 600 MPa ↔ 2 GPa 문제와 같은 부류 [다른 카드].  ⇒ 이 논문의 670 은 우리 σ_y 의 2.2 배 · Tabor ⅓ 근사 (금속 관계 · 황화물 미검증 · lee2025 카드 L119) 위의 값이라 **우리 MPM σ_y 대조 표에 넣지 않는다**.
- **G_c**: SE 6.15 (song2025 · E 4.7 짝) · 계면 0.96 · 0.65 · 0.48 (박리 · 층 박리) ↔ 본 카드 2.785 (McGrogan 유리) · 접촉 원장 Bucci 2.8 ± 1.8 [다른 카드 · comparison_DEM §I].  I 축 규약: 박리 G_c 는 **G_c 부류 (실용 박리 인성)** — W_ad 와 같은 표 금지.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (지표 · 판정 미리 적기) | ★ **손상 지표 넷 (V_d · S_d · f_A · f_L) + 문턱 0.95 를 미리 정한 꼴** · 반응 면적 = L(1 − f_L) · 쌍 계산 (on/off) 으로 효과 분리 → 우리 접촉 원장 결과 보고에 '떨어진 접촉을 반응에서 뺀 판 / 안 뺀 판' 두 줄을 결과 전에 적는 근거 | 기공 연산자 · 압밀 판정 |
| 단계 1 · 2 · 3 | 2D 한계 경고는 본 카드 Taghikhani 문장을 쓴다 (이 논문은 말 없음) | 메모리 · 해상도 규칙 · MPM |
| 단계 4 (순수 SE 압밀 · σ_y 맞춤) | **결과 전 대조 항목 (맞추는 데 쓰지 않음)**: '사이클 모델이 쓰는 LPSCl σ_y' 의 문헌 폭 = 0.30 (우리) ↔ 0.47 (H/3) ↔ 0.67 GPa (이 논문) — 우리 맞춤 σ_y 가 어디에 떨어지는지 보고만 | 압밀 곡선 · 기공 |
| 단계 5 (복합 가압) | 없음 (가압 계산 0) | — |
| 단계 6 (탈압 · 되돌아옴) | ★ **빈 입력의 명시**: *"no prescribed manufacturing residual stress … Residual stresses or flaws introduced by calendering and stacking could alter crack initiation"* (p.6) — 우리 단계 6 산출물 (잔류 응력장 · 계면 상태 · 초기 결함) 이 이 계열 모델의 출발점이라는 두 번째 사례 (첫째 = 본 카드).  부록 C 의 '초기 결함 하나 = 용량 −0.85 %p' 는 그 입력 민감도의 첫 숫자 | 탈압 계산 |
| 단계 7 (형상 · 수송) | NMC 원 26 개 · 공극 9.73 % · 계면 375.46 µm / 26 입자 · 질량비 ↔ 면적비 어긋남 (§3-1) — 우리 3D 구조에서 2D 단면을 뽑아 이런 모델에 넘길 때 **면적비 ↔ 부피비 ↔ 질량비 대조표** 를 같이 넘긴다 | 굴곡도 · 전도도 |
| 후보 D0 (현 DEM) | 없음 — DEM 은 형상 변화 없는 구, 이 논문은 형상 고정 원 (둘 다 입자 모양 불변) | — |
| 후보 A′-0 · A · A′ (MPM) | 계면 분리 '쪽' 의 연속 판 (phase-field 띠) — 그러나 깨진 띠가 압축 강성도 잃는 하이브리드 꼴은 **재접촉이 필요한 우리 R2 에는 반례** (§10 ⑪) | 미끄럼 · 마찰 · 다물체 |
| 후보 B (입자별 FE) | NMC/SE 계면 G_c 를 박리로 잡는 방법과 그 한정 (층 박리 ↔ 입자 계면) | — |
| 후보 C · C′ (큰 변형 · 탄소성 접촉 DEM) | 없음 | — |
| 후보 M0 (균질화) | 없음 | — |
| U0–U6 | U3 (단단한 구를 소성 블록에 눌렀다 떼기) 의 반대 꼴: 단일 입자 시험 (§3-5) = 원 하나 + 점소성 SE + 화학 변형 — 우리 MPM 단위 시험에 '화학 수축 하나로 계면 열기' 를 넣을 때 기하 (5 µm / 6 µm · 대칭 · 위 유속) 의 본 | 해상도 수렴 규칙 (부록 A 가 오히려 l_c 비수렴을 보임) |
| 조건 R1–R7 | R2 (분리) · R7 (AM 파괴) 를 한 d 장으로 · R4 (탈압) 없음 · R6 (SE 형상 변형) 은 작은 변형 점소성 | R3 (SE 입자 경계) · R5 (맞춤 값 하나) — 맞춤 0 |

- **흐름 밖 · 접촉 원장 → 전기화학**: ★ "접촉 손실 → 남은 면적 전류 밀도 ×(1/(1 − f_L)) → 분극" 의 산술을 그대로 쓴다 — 우리 접촉 원장의 접촉 분율이 33 % 로 떨어지면 i/i₀ 가 3 배 · 활성화 몫만 +28 mV (1C · i₀ 2.4 A m⁻²) [카드 산술 §3-10] — 나머지 70 % 는 수송 · 농도라 접촉 원장만으로는 못 맞춘다는 경고.

## 9. 적용 인사이트 (행동)

1. **SE 점소성을 넣을 때 A_vp · n 이 사실상 문턱을 정한다** — n = 20 이면 σ_vm 이 σ_y0 의 1.7–1.8 배가 되어야 10⁻⁶–10⁻⁵ s⁻¹ 가 흐른다 (§3-14 ③).  우리 MPM 에 점소성 (크리프) 를 넣는다면 '어느 응력에서 몇 s⁻¹' 를 결과 전에 적는다.  근거 = 식 (15) · Table 2.
2. **G_c 와 E 는 짝으로 옮긴다** — 문헌 G_c 를 다른 E 의 모델에 넣으면 K_Ic 가 바뀐다 (6.15 @ 4.7 GPa → K 0.42 @ 29 GPa).  접촉 원장 · 결합 법칙 입력 표에 'G_c 를 낸 E' 칸을 만든다.  근거 = §3-14 ② · song2025 카드.
3. **phase-field 를 들이면 l_c 민감도를 같은 표에 낸다** — 이 논문은 l_c 0.10 → 0.15 µm 에서 방전 균열 −27 % · 용량 +7.1 %p (§3-11).  결과 문장에 l_c 를 붙인다.
4. **'건식' 은 공정 이름이다 · 물성 이름이 아니다** — PTFE 섬유화 압연 (이 논문 · Lee 2025) ↔ HEBM (Nadernia) 를 같은 '건식' 칸에 묶지 않는다 (§7-3).
5. **사이클 계산의 CC/CV 분리 보고** — 계면 균열의 57–67 % 가 CV 유지 중 (§3-8) · 우리 사이클 ΔV 입력 (접촉 원장 `--dv-pct`) 을 쓸 때 CV 끝 상태 (최대 탈리튬) 를 따로 본다.

## 10. ★ 원문 문제 (over-claim 방지 · 원문 그대로 · 카드가 고치지 않았다)

1. **교신 전자우편이 이름과 뒤바뀜** — *"[메일 1] (X. Hu), [메일 2] (H. Hu)"* (p.1) · 주소의 이름 철자로 보면 반대 [카드 해석].
2. ★ **Fig. 6(b) = Fig. 7(b)** — 탈리튬 그림 6 의 SE 패널이 x 축 1.0 → 0 (리튬화 방향) 이고 리튬화 그림 7(b) 와 벡터 점 404 개가 모두 겹친다 (정규화 좌표 중앙 최근접 거리 0 · 끝점 1C 0.254/0.1666 · 2C 0.369/0.1569 · 3C 0.257/0.1296 같음) [판독] → 탈리튬 SE 손상 곡선은 실리지 않았다.  본문 *"its mean damage at 3C is the lowest of the three rates late in both branches"* (p.8) 의 탈리튬 근거가 없다.
3. **Table 1 의 칸 평가** — Bucci 를 'SE damage √ · 다입자' 로 정리하지만 본문은 *"cubic active particles"* 의 균열 경향 (p.1–2) — 칸 기준 설명 없음 (경미).
4. **기호 겹침** — φ = 계면 장 (식 4–5) 이자 전위 φ_SE · φ_AP (식 21 · 24) · 그림 2–4 는 계면 장을 η 로 그리는데 η 는 식 (26) 의 과전압 · 식 (10) ε_p ↔ 본문 ε^vp · Γ_ES-**CC** 의 CC = 복합 양극 ↔ G_c,**cc** 의 cc = 집전체.
5. **σ_y0 670 MPa 출처 두 말** — Table 2 는 [34] (Vadhva) 의 값으로, 본문 p.4 는 *"estimated as one-third of the measured hardness"* — 누가 잰 경도 (≈2.0 GPa [카드 산술]) 인지 · 이 논문이 쟀는지 [미확인] · 부록 B 에 경도 측정 없음.
6. **D_p 의 인용 [31]** 은 LiMn₀.₄Fe₀.₆PO₄ 합성 비교 논문 (J. Ind. Eng. Chem. 2018) — NMC811 확산도의 근거로 맞지 않는다 (서지는 원문 목록 그대로).
7. **κ_SE 0.7 S m⁻¹ (= 7 mS cm⁻¹)** — LPSCl 실온 이온 전도도로는 높고, 본 카드 Taghikhani Table 1 의 *"0.7 mS cm⁻¹"* 과 숫자가 같아 단위가 바뀐 채 옮겨졌을 가능성 [카드 해석 · 출처 표기 없음].
8. **결론 숫자 반올림** — '261 %' (산술 261.8) · '43.0 %' (산술 43.5) [카드 산술 §3-14 ⑧].
9. **속도 비교가 CC/CV 를 섞음** — CV 진입 SOC 0.85 · 0.76 · 0.69 가 달라 '같은 SOC' 의 1C 는 CC · 3C 는 CV 인 구간이 있다 · 높은 속도가 계면을 덜 깨는 기전 설명 없음 (p.11).
10. **소성 효과를 보이지 않음** — 초록 · 결론은 *"viscoplastic flow redistributes stress"* 라 하지만 p (소성 변형률) 의 장 · 크기 · 탄성만 대조가 없다 · 매개변수로는 σ_vm > 1.1 GPa 에서야 흐른다 (§3-14 ③).
11. **하이브리드 꼴의 압축 강성 손실** — 식 (12) 가 부피 강성까지 g(d) 로 깎아, 10 MPa 압축 아래 깨진 띠가 겹칠 수 있다 · 접촉 · 겹침 검사 언급 없음 [카드 해석].
12. **단일 입자 시험의 하중** — Fig. 4(a) 위 변에 초록 압력 화살표가 있으나 본문은 *"uniform molar flux on the top edge"* 만 · 압력 크기 [미확인].
13. **'건식' 과 모델의 연결이 약함** — 제목 · 초록의 dry-processed 가 모델에 들어간 곳은 박리 G_c 셋뿐 · RVE 는 실험 전극이 아니고 PTFE · 탄소 없음 (p.6).
14. **박리 시험이 무엇을 쟀나** — Γ_AP-SE 배치 (Fig. B1a) 는 복합 양극 층 박리로 보이는데 입자–SE 계면 값으로 씀 · 반복 5 회 산포 없음 · 층 두께 · 테이프 · 함께 압연 조건 [미확인] · 판독 1.006 ↔ 인쇄 0.96 (§3-12).
15. **SE 몸체 · NMC 몸체 균열이 수송에 영향 0** — 서론의 *"disrupting the critical ionic transport pathways"* (p.1) 와 모델 (p.5) 이 다르다 · '3C 가 입자 균열 3.6 배' 는 전압에 안 들어감.
16. **두 거시 계면 손상 봉우리 위치 = 대칭 경계 x = 0** — 대칭 조건 인공물 여부 검토 없음.
17. **l_c 비수렴** — 0.10 → 0.15 µm 에서 방전 균열 길이 −27 % · 용량 +7.12 %p (부록 A) · 본문 결론은 0.10 하나에 묶임 · 0.10 을 고른 근거 없음.
18. **검증 실험 없음** — 계산 전압 · 용량을 이 논문의 건식 전극 실측과 견주지 않았다 (실험은 박리뿐) · 끝 급강하 모양만 다른 논문과 정성 비교.
19. **2D 한계 서술 없음** — 본 카드 Taghikhani 는 2D 가 균열 효과를 부풀린다고 적었는데 이 논문은 그 문장도 3D 전망도 없다.

## 11. 인용 가능 문장 (deck / paper 용 — 표지 그대로)

- *"Using an initially intact microstructure with no prescribed manufacturing residual stress gives all three rates the same mechanical starting point. Residual stresses or flaws introduced by calendering and stacking could alter crack initiation and subsequent contact loss"* (p.6) — 단계 6 산출물이 사이클 모델의 빈 입력이라는 근거 (본 카드 Taghikhani p.9 와 짝).
- *"At each rate, more than half of the NMC/SE crack length present at discharge onset develops during the constant-voltage hold."* (p.11 · 결론 3) — 2D phase-field 모의 · l_c 0.1 µm · 첫 사이클.
- *"Comparisons between simulations with fixed and damage-dependent reaction areas show that contact loss increases the mean Faradaic current density over the remaining reactive area, raises discharge polarization, and reduces the capacity delivered before cutoff."* (p.1) — 모의 · 검증 없음 표기와 함께.
- *"Its use here concerns the effective response of the tested heterogeneous configurations, rather than a universal interface property."* (p.15) — 박리 G_c 를 인용할 때 붙일 한정어.
- ⛔ 인용 금지: 2.4 V 균열 길이 · ΔQ · ΔV 를 '실측' 처럼 · 670 MPa 를 'LPSCl 항복 강도' 로 · 0.96 을 'NMC/LPSCl 계면 파괴 에너지 실측' 으로.

## 12. [미확인] 목록 (본문 17 쪽 전수에 없음) — ⚠ 사용자에게 받을 것

- **SI 누락**: 원문이 보충 자료를 말하지 않는다 (부록 A–C 는 본문 안) → **누락 아님**.  다만 모델을 재현할 입력이 원문에 없다: ① i₀(c) 함수꼴 ② U(c) 곡선 (NMC811 OCP 출처) ③ 분리막 · 집전체 층의 E · ν (5 µm 층) ④ 전위 경계 조건 (상대극 · 기준) ⑤ 단일 입자 시험의 압력 ⑥ 시간 간격 · 계산 시간 ⑦ 박리 5 회 산포 · 층 두께.  → 저자 문의 또는 ref [34] Vadhva 2023 (ACS AMI 15, 42470 · Table 1) · ref [38] Zhang · X. Hu 2019 (EFM 209, 105) 원문이 있으면 일부 채운다.
- Vadhva 2023 Table 1 의 E 29 · A_vp 6 × 10⁻⁴ · n 20 · (경도) 값이 그대로인지 [litdb 카드 없음].
- Han 2025 (Exp. Mech.) G_c 0.50 의 원값 (sedlatschek2026 카드 2 차 인용 0.46–0.69 만 있음).
- '경도의 ⅓' 의 경도가 누구 측정인지.
- 대조 (feedback off) 계산의 충전 용량 · 충전 중 손상.
- 계면 108 마디의 정의 (원 26 개 → 108 마디 · 공극 · 이웃 접점으로 끊긴 것인지).

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄 · litdb 에 카드 없음 확인)

- [34] P. Vadhva, A.M. Boyce, A. Patel, P.R. Shearing, G. Offer, A.J.E. Rettie, Silicon-based solid-state batteries: electrochemistry and mechanics to guide design and operation, ACS Appl. Mater. Interfaces 15 (2023) 42470–42480, https://doi.org/10.1021/acsami.3c06615. — 이 논문 SE 점소성 · E 값 전부의 출처 (정독 c · l).
- [33] J. Han, R. Ghosh, F. Lin, K. Zhao, Microstructure informed mechanical properties and chemomechanical degradation of battery cathode particles, Exp. Mech. (2025), https://doi.org/10.1007/s11340-025-01222-w. — NMC811 2 차 입자 G_c 0.50 의 원전 (정독 c · R7).
- [21] T. Zhang, J. Chen, X. Yao, Resist interface delamination and electrolyte cracking in cathodes of solid-state batteries by compliant electrolytes, Eng. Fract. Mech. 315 (2025) 110821. — 단일 입자 phase-field 계면 박리 · '무르고 얇은 SE 가 박리에 강하다' (정독 e · j).
- [23] C. Yuan, J. Wu, W. Zhang, J. Xu, Decoding electrochemo-mechanical degradation in solid-state batteries: a phase-field study toward robust cathode design, Energy Storage Mater. 82 (2025) 104577. — 같은 계열 phase-field 양극 (정독 j).
- [24] D. Bistri, C.V. Di Leo, Modeling of chemo-mechanical multi-particle interactions in composite electrodes for liquid and solid-state Li-ion batteries, J. Electrochem. Soc. 168 (2021) 030515. — 다입자 결합 영역 박리 (정독 e · d) · litdb 에 본 카드 없음 (다른 카드 2 차 인용만).

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 서지 · 저자 · 소속 · 날짜 · 연구비 = PDF p.1 · p.14.  쪽 번호 = 인쇄 번호와 같음 (p.2 · p.14 확인).
- Table 2 · 3 · A1 숫자 = 글자 층 추출과 크롭 대조.  식 (1)–(35) · (B.1) = 400 dpi 크롭을 하나씩 열어 확인 (식 13 · 14 · 21 · 23 · 29 · 30 · 32 · 33 은 이웃 줄을 빼고 다시 자름).
- 판독 검증 (digitized ↔ 인쇄): Fig. 8(d) 3.5 V 교차 53.68 / 43.51 / 37.67 (인쇄 53.69 / 43.53 / 37.67) · Fig. 16 끝 63.73 / 72.21 · 58.35 / 69.41 · 55.63 / 66.64 · CV 진입 2263 / 1011 / 615 s · Table A1 3.5339 V ↔ 판독 3.5337 V · Fig. 11 · 13 · 15 · C1 의 인쇄값 14 개 ±0.001–0.003 안.
- Fig. 6(b) ↔ 7(b) 같은 곡선 = 벡터 꼭짓점 비교 (§10 ②).
- 래스터 Fig. 3(a) 색 분류 = NMC 연결 성분 26 개 (인쇄 26 과 같음).
- 다른 카드 대조: song2025_porous (6.15 · E 4.7 · K 0.17) · koerver2018 (V̄m NCM-811) · sedlatschek2026 (Han 2025 2 차 인용) · lee2025_heckel (H 1.41 · H/3 0.47) · taghikhani2025 (Table 1 전부) · hu2027 (§7-3) — **어긋남 0** (남의 카드 안 고침).

## 🔗 관련 카드

- 같은 계열 (본) — [`taghikhani2025_…`](taghikhani2025_electrochemomechanical_phase_field_fracture_assb_composite_cathode.md) · 같은 날 연속체 — [`hu2027_…`](hu2027_stochastic_gamma_random_field_czm_interface_decohesion_nmc811_lpscl_cathode_stress_degradation.md) · 압력 실험 — [`liu2023_…`](liu2023_volume_change_stack_pressure_ssb_cathode_nb2o5_lto_interfacial_delamination.md) · [`moradi2025_…`](moradi2025_cathode_chemomechanics_textured_lco_li_metal_voiding_low_stack_pressure.md) · 건식 (다른 뜻) — [`nadernia2026_…`](nadernia2026_dry_mechanochemical_linbo3_coating_hebm_ncm811_lpscl_cathode.md) · [`lee2025_corolling_dryprocess_lpscl_ptfe`](lee2025_corolling_dryprocess_lpscl_ptfe.md) · 물성 원전 — [`song2025_porous_argyrodite_modulus_fracture_toughness`](song2025_porous_argyrodite_modulus_fracture_toughness.md) · [`koerver2018_…`](koerver2018_chemomechanical_expansion_partial_molar_volume_operando_stress_ssb.md) · [`lee2025_heckel_argyrodite_powder_densification_nanoindentation`](lee2025_heckel_argyrodite_powder_densification_nanoindentation.md) · [`sedlatschek2026_…`](sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile.md).

## 🗨️ Q&A 로그 (예상 질문 · 2026-12-21 작성 시점 답)

### Q1 · 2026-12-21 · "이 논문에 DFT 나 DEM 계산이 있나?"
없다.  2D 연속체 FEM (COMSOL · phase-field · 점소성) 과 180° 박리 시험 하나.  NMC 는 고정된 원 26 개이고 입자 운동 · 접촉 · 압밀이 없다 — DEM 축 카드로 분류하되 값은 소환값 (§0-1).

### Q2 · 2026-12-21 · "SI 가 빠진 게 있나?"
원문이 SI 를 말하지 않고 부록 A–C 는 본문 안에 있다 → 누락 아님.  다만 i₀(c) · U(c) · 분리막 / 집전체 층 물성 · 전위 경계 · 박리 산포가 원문에 없어 재현은 못 한다 (§12).  Vadhva 2023 (ref [34]) 원문이 있으면 SE 값 출처를 확인할 수 있다.

### Q3 · 2026-12-21 · "SE 를 점소성으로 둔 게 결과를 바꿨나?"
원문은 보여 주지 않는다 (소성 변형률 장 · 탄성만 대조 없음).  매개변수로 셈하면 σ_vm 이 ≈1.1–1.2 GPa 를 넘어야 흐르는데 SE 인장 강도 (AT-2 · ≈0.43 GPa) 가 먼저 오므로 소성은 국소적일 것 [카드 산술 §3-14 ③].  "점소성이 응력을 재분배한다" 는 결론은 근거 그림이 없다 (§10 ⑩).

### Q4 · 2026-12-21 · "σ_y 670 MPa 를 우리 MPM σ_y 0.30 GPa 와 견줘도 되나?"
같은 표에 넣지 않는다.  670 은 '경도의 ⅓' (누구 경도인지 불명) 또는 Si 음극 SSB 논문 (Vadhva 2023) 의 표 값이고, 우리 0.30 은 압밀 맞춤 값이다.  결과 전 대조 항목으로 '문헌 폭 0.30–0.67 GPa' 만 적는다 (§7-4 · §8 단계 4).

### Q5 · 2026-12-21 · "박리로 잰 계면 G_c 0.96 을 접촉 원장에 쓸 수 있나?"
G_c 부류 (실용 박리 인성) 로만 — W_ad 와 같은 표 금지.  게다가 Fig. B1(a) 배치는 입자–SE 계면이 아니라 복합 양극 층 박리로 보이고, 저자도 *"rather than a universal interface property"* 라 했다.  자릿수 (≈1 J m⁻²) 만 Bucci 2.8 ± 1.8 · 본 카드 1.0 (가정) 옆에 '박리 · 층' 꼬리표를 달고 둔다 (§3-12).

### Q6 · 2026-12-21 · "B1 (Liu–Bruce) 의 '2 MPa 면 충분' 과 이 논문의 '10 MPa 에서도 계면 2/3 손실' 은 모순인가?"
같은 눈금이 아니다.  이 모델은 압력이 하나 (10 MPa) 뿐이고, 깨진 띠가 압축 강성도 잃으며 재접촉 규칙이 없어 압력이 계면을 다시 닫을 수 없다 · 2D 균열은 면 밖으로 무한 · 첫 사이클 · 부피 변화도 다르다 (NMC811 6.9 % ↔ Nb₂O₅ 3.8 %).  모순으로 인용하지 않는다 (§7-3).

### Q7 · 2026-12-21 · "높은 속도일수록 입자 균열은 늘고 계면 균열은 준다 — 믿을 만한가?"
모델 안에서는 일관되지만 기전 설명이 한 문장뿐이고 CV 진입 SOC 가 달라 비교가 CC/CV 를 섞는다 · l_c 0.15 µm 에서 방전 계면 균열이 27 % 줄어 크기 자체가 l_c 에 걸려 있다 · 그리고 입자 균열은 수송에 영향이 없게 짜여 있어 전압에 안 들어간다 (§10 ⑨ ⑮ ⑰).  '경향 (모의)' 으로만 인용한다.

### Q8 · 2026-12-21 · "이 논문의 쌍 계산 (feedback on/off) 을 우리가 어떻게 쓰나?"
우리 접촉 원장 결과를 보고할 때 '떨어진 접촉을 반응에서 뺀 판 · 안 뺀 판' 두 줄을 결과 전에 정해 둔다.  이 논문 숫자로는 반응 면적 33 % 에서 전류 밀도 3 배 · 활성화 과전압 +28 mV (1C) 인데 전체 차이 94 mV 의 ≈30 % 뿐 — 나머지는 수송 · 농도 분극이라 접촉 원장만으로 전압을 맞추려 하면 안 된다 (§8 흐름 밖).
