# batch 211 — 정독 질문 a–n 의 근거 (한 편 · 2026-12-18 · N-172)

대상: `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` · N-172 (후보 표 밖 · 1저자 12-18 직접 업로드 · 논문 13 · 요청 *"dft, dem 잘 분류해서 써줭"*) · 본문 16 쪽 · SI 없음 (언급도 없음)
서지: X. Cao, Y. Wu, F. Zhong, D. Liang, L. Li, *CFD-DEM Modeling, Characterization, and Structural Optimization of Particle Dynamics in a Liquid-solid High-shear Disperser*, *J. Appl. Fluid Mech.* 20(2) 408–423 (2027). DOI `10.47176/jafm.20.2.4808`

DFT 0 · DEM 전부 (CFD-DEM 2 방향 · 습식 슬러리 분산) — 압축 · 탈압 · 소성 장면이 없어 a–j 대부분이 비어 있다.

## a — 순수 SE의 압력별 기공 곡선

이 배치에 없음

## b — 탈압 때 되돌아오는 양과 측정법

이 배치에 없음

## c — 항복·경도·크리프와 환산

이 배치에 없음

## d — 단단한 입자와 무른 입자의 하중 분담·재밍

이 배치에 없음

## e — 큰 변형에서 점접촉 법칙이 깨지는 범위와 대안

이 배치에 없음 (Hertz–Mindlin 탄성 구 · 묽은 흐름 · 고체 분율 ~1e-5 [카드 산술])

## f — MPM 접촉·강체 결합·해상도

이 배치에 없음

## g — 2D→3D 전이

이 배치에 없음 (3D 하나)

## h — DEM에서 FE·MPM으로 넘긴 선례

이 배치에 없음 (DEM ↔ CFD 결합만)

## i — 복합 양극의 압력별 기공

이 배치에 없음

## j — 가압·탈압 계산과 닿는 저자 명시 한계

이 배치에 없음 (가압 · 탈압 없음 · 저자 한계 절 §4.2 는 k 에)

## k — DEM의 한계를 직접 말했는가

- [k] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (Cao 2027 *J. Appl. Fluid Mech.* 20(2) 408–423 · doi 10.47176/jafm.20.2.4808) | *"This diameter is not the true particle size but an equivalent parameter that effectively captures migration, residence, and flow interactions across different operating conditions."* | p.411–412 · `txt_p4_numerical_diameter.png` · `txt_p5_equivalent_parameter.png` | [인쇄] | 습식 슬러리 · 묽은 흐름 · 0.5 mm 탄성 구
- [k] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (같은 서지) | *"The numerical particle diameters, substantially larger than practical LFP powder sizes, do not represent primary particles or agglomerates. … The study constitutes a particle‑size sensitivity analysis, not a coarse‑graining or scale‑up method, and therefore excludes agglomerate porosity, internal structure, and breakup (Leszczyński, 2023)."* | p.416 · `txt_p9_sensitivity_not_coarse_graining.png` | [인쇄] | 입경 비교는 개수 고정 (질량 d³ 교락 · 카드 §3-5)
- [k] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (같은 서지) | *"The particle model uses spherical discrete elements with diameters of 0.3–2.0 mm for sensitivity analysis of inertia effects, not as physical representations of LFP primary particles or agglomerates. The model omits agglomerate porosity, cohesion, deformation, and breakup. Results therefore describe relative transport and retention, not practical dispersion quality."* | p.420 §4.2 (2) · `txt_p13_limitations_2_3.png` | [인쇄] | —
- [k] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (같은 서지) | 유체–입자 힘은 항력만 · *"neglected"* 압력 구배 · 가상 질량 · Saffman 은 *"may affect particle trajectories in regions with strong velocity gradients or near walls"* | p.412 · p.420 §4.2 (3) · `txt_p5_drag_only.png` | [인쇄] | —
- [k] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (같은 서지) | *"Other quantities, including local pressure distribution, particle transport behavior, wall shear stress, torque, and power consumption, were not independently validated because corresponding experimental measurements were unavailable."* | p.413 · `txt_p6_validation_limits.png` | [인쇄] | 검증 = 입자 없는 물 유량 800–1200 r/min 세 점

## l — 입자 소성·큰 변형을 계산하기 어려운 이유와 우회

- [l] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` (Cao 2027 *J. Appl. Fluid Mech.* 20(2) 408–423 · doi 10.47176/jafm.20.2.4808) | 소성 · 변형을 모델에서 뺐다 — *"The model omits agglomerate porosity, cohesion, deformation, and breakup."* · 우회 = 입자 E 를 1e7 Pa 로 낮춘 탄성 구 + 접촉 계수를 Wang (2024 · 석사 논문) 의 *"equivalent parameters"* 로 · 어려운 이유는 적지 않았다 | p.412 · 표 3 · p.420 §4.2 (2) · `txt_p5_contact_parameters.png` | [인쇄] · 이유 = [미확인] | 연화 배수 · 근거 · 민감도 없음

## m — 받아들일 통찰

- [m] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` | 검증 범위 밖의 양을 '검증 안 됨' 으로 이름 붙여 적는 한계 문장 꼴 (④) | p.413 | [인쇄] | 꼴만 · 값 아님
- [m] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` | 입경 민감도에서 개수를 고정하면 넣는 질량이 d³ 로 변한다 — 우리 입경 비교는 '개수 고정' ↔ '부피 분율 고정' 을 결과 전에 정한다 | 카드 §3-5 | [카드 산술] | 반면교사
- [m] `cao2027_cfd_dem_high_shear_disperser_lfp_nmp_particle_transport` | 묽은 흐름 (고체 분율 ~1.4e-5) 에서는 DEM 접촉 계수가 결과에 거의 안 들어간다 — '등가 매개변수' 의 정당화가 계 영역에 기대고 있다 | 카드 §3-7 | [카드 산술] · [카드 추론] | 조밀 충전 (우리) 에는 안 옮긴다

## n — 참고문헌 중 원문 확인 후보

- [n] Blais, B., Lassaigne, M., Goniva, C., Fradette, L., & Bertrand, F. (2016). *J. Comput. Phys.* 318, 201–221. doi:10.1016/j.jcp.2016.05.008 — 미해상 CFD-DEM · 항력만 쓰는 근거
- [n] Leszczyński, J. S. (2023). *Nonlinear Dynamics* 111, 2591–2605. doi:10.1007/s11071-022-07973-8 — 미세 입자 DEM 민감도 (k 문장 ② 출처)
- [n] Wenzel, V., Nirschl, H., & Nötzel, D. (2015). *Energy Technol.* 3(7), 692–698. doi:10.1002/ente.201402218 — LIB 슬러리 혼합
- [n] Nguyen, D. et al. (2014). *Powder Technol.* 258, 324–330. doi:10.1016/j.powtec.2014.03.041 — 고전단 믹서 CFD
- [n] Yu, Y. et al. (2026). *Powder Technol.* 469, 121859. doi:10.1016/j.powtec.2025.121859 — CFD-DEM 응집체 파쇄
(다섯 다 litdb 에 없음 — slug · DOI 대조)

## 카드 문제

- 그림 18b 굽은 날개 583 ↔ 본문 +21.7 % (= 573 · 그림 18a 곡선 끝) [판독]
- Re = 3.19e5 (1000 r/min) 재현 안 됨 — D 0.09 m → 8.4e4 · 0.14 m → 2.0e5 · 필요한 D ≈ 0.175 m [카드 산술]
- 본문 과도 간격 Tr/100 ↔ 표 3 유체 0.0003 s 고정
- 그림 1(c) 경계 이름이 본문과 반대 (분말 입구 'Pressure Inlet' · 아래 'Velocity Inlet') · 'Pressure Oulet' 오타 [판독]
- 메쉬 독립을 ΔP 로만 판정 — 최대 속도 2.31 ↔ 4.91 M 8.2 % 차 [카드 산술]
- 입자 수송률 452 s⁻¹ 등 ↔ 개수 ÷ 0.5 s (454 …) 작은 어긋남 · 식 (5) 의 d 정의가 식에 없음 · 오타 'CFD-DEM0' · 'pi0tched'
- 공저자 소속 회사 = 인용 특허 CN202311622026.5 출원인 · 이해 상충 '없음' 선언 (나란히 적음 · 판단 없음)
