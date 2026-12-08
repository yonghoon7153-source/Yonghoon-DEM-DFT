---
title: "SDCP 원고 v13 · SI 인용 점검 — DFT · DEM 부분 (2026-12-08)"
date: 2026-12-08
updated: 2026-12-08
tags: [sdcp, manuscript, citation-check, dft, dem]
status: 진행
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: empirical
evidenceScope: single-source
---


# SDCP 원고 v13 · SI 인용 점검 — DFT · DEM 부분 (2026-12-08)

- 요청: 사용자 12-08 *"sdcp 이것들 논문 출처 잘 맞는지 다시 확실하게 검토해줘 · DEM 섹션에서도 교차로 같이할거야"* · 범위 *"우리 DEM, DFT 부분"* — DEM 세션이 교차 점검할 수 있게 이 문서만으로 읽히도록 썼다.
- 입력: `Manuscript_Wiley_v13.docx` (sha256 `7fe43e985fd2f11e384b4de207004c0162eaef06ffb6e86ddb443862c4d7d4b1`) · `Supporting_Information_v13.docx` (sha256 `3d9418ca689b23514cec841b47dc0d3498fcef743b2327e636b010792aac7d0d`) — 원고 파일 · 텍스트 추출본은 저장소에 두지 않는다. ¶ = 추출본 (pandoc) 의 문단 번호.
- 만든 길: 서지 = Crossref REST (DOI 17) · arXiv API ([S3]) · 뒷받침 = litdb digest 줄 인용. 서브에이전트가 표를 쓰고, 메인이 digest 줄 10 개 (kang2025 :248 · :251 · han2025 :226 · hong2026 :115 · :121 · zhang2026 :893 · ohno2020 :5 · :170 · uma2026 :5 · open_items :3238) 와 원고 두 곳 (SI Table S1 Source 칸 'Ref. S1' · 'Ref. S2' · ¶63 의 [42] = DEM → MPM 문장 · [43] = 0.15 µm 껍질 세기 문장) 을 직접 대조했다 — 다 일치.
- 제외 (사용자 12-08 *"이건 괜찮아"*): 흡착에너지 값 (−0.96 / −0.79 eV · 인용 위험 원장 HOLD) · 'QE 대 실제 계산 코드' 질문.
- 못 쓴 길: OpenAlex · reference-lookup 서버는 이 환경에서 막혔다 (프록시 403).

## 1. 결론

- 고유 18 편 (본문 10 + SI 10 − 중복 2: [58] = [S4] · [60] = [S8]) 모두 실재하고 서지가 맞다 (Crossref 17 · arXiv 1).
- 뒷받침: 뒷받침 13 · 부분 4 ([19] · [42] · [43] · [58]) · 찾지 못함 0 · 미확인 1 ([56] · PDF 없음).
- 먼저 고칠 것: SI Table S1 Source 칸 회귀 · ¶63 의 [42] · [43] 자리.
- 판정 말: 뒷받침 = digest 인용 · 수치가 문장을 받침 / 부분 = 일부만 / 찾지 못함 = 근거 없음 / 미확인 = 원문 없음. 방법 이름 인용 (QE · PBE · D3 · LIGGGHTS · UMA) 은 정체 확인으로 뒷받침.

## 2. 항목별 표

경로는 저장소 기준 · 같은 칸의 `:줄` 은 그 칸 첫 파일.

| 참고 | 쓰인 곳 | 실재 · 서지 (Crossref) | 뒷받침 | 근거 (digest:줄) | 고칠 것 |
|---|---|---|---|---|---|
| [19] *Adv. Mater.* 2025, 37, 2416872 | ¶53 술폰산 H–표면 O 1.83 Å (H-bond) · PTFE 2.54 Å "vdW 지배" ([19,28]) | ✅ 권 · 쪽 · 저자 10 명 일치 | 부분 — PTFE 약흡착 대비만 · H-bond · "vdW 지배" 못 받침 | `litdb/papers/kang2025_bollard_anchored_binder_dry_electrode.md:52` PAA-grafted Na-CMC 가 NMC622 표면에 Na⁺ 매개 화학흡착 (−2.24 eV) · `:108` 이온성 ≫ 극성 쌍극자 (−0.37) ≫ vdW (−0.09 eV) · `:55` DFT 가 아니라 범용 NNP (PFP v3.0.0) · `:248` 분산 포함 여부 미상 · `:251` "이 −0.09 를 PTFE 의 vdW 흡착 세기로 인용하지 않는다" · 'hydrogen' · '수소' 0 건 | §3-4 |
| [28] *Adv. Mater.* 2025, 37, 2506266 | 같은 문장 | ✅ 10 명 일치 | 뒷받침 — H-bond 절 | `litdb/papers/han2025_icep_binder_ultrahigh_loading_ncm811.md:226–228` "…primarily due to robust hydrogen bonding between the sulfonate group and surface oxygen atoms" · `:93` CASTEP · GGA-PBE · TS vdW · U (Ni 6.0 …) · `:452` NCM811 (001) · `:400–401` 수소결합의 정량 근거 (결합거리 · 전하이동 · 결합차수) 없음 · 대조 고분자 PVDF (`:86`) | H-bond 절 바로 뒤로 · PTFE · vdW 근거로는 못 씀 |
| [42] *Energy Storage Mater.* 2026, 86, 104930 | ¶63 "DEM 으로 3D 미세구조 → MPM 소성 압밀" | ✅ 7 명 일치 | 부분 — 같은 소재계 3D 디지털트윈 · DEM · MPM 없음 | `litdb/papers/hong2026_sulfide_cathode_binder_digitaltwin.md:115` 전부 GrainGeo (GeoDict 2024) object-based stochastic generation · `:121–122` ConductoDict · Finite Volume Method · 상 · 하면 전위차 1 V · `:24–26` LPSCl + NCM · PTFE (dry) 대 NBR (wet) | §3-2 |
| [43] *Nat. Energy* 2026, 11, 490 | ¶63 "AM 입자마다 0.15 µm 껍질 안의 서로 다른 도전 개체 수" | ✅ (429 뒤 재시도) 11, 490–502 · 17 명 일치 | 부분 — 입자별 껍질 세기 없음 | `litdb/papers/zhang2026_dryprocess_electrode_architecture_cell_level.md:893` NMC–CBD 접촉 = MATLAB 4-이웃 · CBD 와 직접 접한 NMC 화소 / 전체 NMC 표면 · `:265` 접촉분율 수치 n/a (SI Fig 22) · `:121` 최대 연결 클러스터 = 이 논문의 중심 descriptor · `:124` 배위수는 거리 분포 · `:33` 액체 전해질 LIB (황화물 ASSB 아님) | §3-3 |
| [55] *J. Phys.: Condens. Matter* 2009, 21, 395502 | ¶101 Quantum ESPRESSO ([55,56]) | ✅ 33 명 일치 | 뒷받침 (정체) | PDF 없음 — Crossref 만 | SI Table S1 에도 (§3-1) |
| [56] *Phys. Rev. B* 2011, 84, 045115 | ¶101 U = 6.2 eV (Ni 3d) | ✅ 7 명 일치 | 미확인 — PDF 없음 | `kb/open_items.md:3234–3237` Ni U = 6.2 · O-group 네 값이 MP 파라미터 세트 그대로 (Jain 2011 의 U 표는 안 읽음) · `:3238` Table S1 Source 를 `Ref. S3, S4` 로 채웠다 (S4 = Jain 2011) · `:3239` 방법론 조상 Wang–Maxisch–Ceder *PRB* 73, 195107 (2006) | §3-1 · §3-7 |
| [57] *Prog. Comput. Fluid Dyn.* 2012, 12, 140 | ¶107 LIGGGHTS | ✅ 5 명 일치 | 뒷받침 (정체) | PDF 없음 — Crossref 만 | — |
| [58] = [S4] *ACS Energy Lett.* 2020, 5, 910 | ¶107 "cold-pressed LPSCl 펠릿의 전형 공극 ≈ 10 %" · SI Table S2 캡션 | ✅ 23 명 일치 | 부분 — 범위 안 · "≈ 10 % 전형" 문장 없음 · 본문 미확인 | `litdb/papers/ohno2020_interlab_ionic_conductivity_argyrodite.md:5` 본문 미확인 (SI 만 digest) · `:169` 랩별 상대밀도 79–95 % (공극 5–21 %) · `:170` 성형압 275–441 MPa 6 랩 86.7 ± 5.3 % ⇒ 공극 13.3 ± 5.3 % (DERIVED) | §3-5 |
| [59] *J. Electrochem. Soc.* 2016, 163, A67 | ¶107 보정 접촉 탄성률은 유효값 · 치밀 LPSCl 고유값 아님 | ✅ 5 명 일치 (온라인 2015 · 인쇄 2016) | 뒷받침 | `litdb/papers/deng2016_elastic_superionic_electrolytes_dft.md:37` 23 종에 Li₆PS₅Cl/Br/I · `:106` Li₆PS₅Cl B · G · E · ν · G/B = 28.7 · 8.1 · 22.1 GPa · 0.37 · 0.28 (열 머리 `:80`) · `:32` VASP/PBEsol · `:27` 24g 만 점유한 완전 질서 모델 | 선택 (§4) |
| [60] = [S8] *J. Power Sources* 2026, 661, 238682 | ¶111 이온망 보정 표적 (복합양극 EIS) · SI Table S2 LPSCl σ_ion 7.41 × 10⁻⁴ "Calibrated (Ref. S8)" | ✅ 6 명 일치 (DOI 접미 2025 · 권 661 = 2026) | 뒷받침 | `litdb/papers/bazzoun2026_dem_fem_rnm_ionic.md:18` σ_eff,ion (exp) 0.137 / 0.101 / 0.065 mS/cm · f_CAM 70/75/80 wt% · 400 MPa · full-blocking EIS · `:13` Li₆PS₅Cl + NMC811 + CNF + PTFE · `:106` 70 wt% 0.123 / 0.135 / 0.153 → 0.137 · `:19` bulk LPSCl 1.02 mS/cm | 선택 (§4) |
| [S1] *Phys. Rev. Lett.* 1996, 77, 3865 | SI Table S1 "Quantum ESPRESSO; PBE → Ref. S1" | ✅ 3 명 일치 | 뒷받침 (PBE 몫만) | PDF 없음 | QE 출처 빠짐 (§3-1) |
| [S2] *J. Chem. Phys.* 2010, 132, 154104 | SI Table S1 "Grimme D3; 6.2 eV → Ref. S2" | ✅ 4 명 일치 | 뒷받침 (D3 몫만) | PDF 없음 | U 출처 빠짐 (§3-1) |
| [S3] SI 표기 *Adv. Neural Inf. Process. Syst.* 2025, 38, 143528 | SI Table S1 배치 탐색 · UMA-s-1p1 | Crossref 대상 아님 · arXiv 2506.23971 실재 (v1 2025-06-30 · v2 2026-03-04) · 제목 · 18 명 일치 · 저자 순서 다름 · journal-ref 없음 → 게재처 미확인 | 뒷받침 (정체) | `litdb/papers/uma2026_family_of_universal_models_for_atoms.md:5` 저자 순 "… Taco Cohen, Abhishek Das, Ammar Rizvi, Sushree Jagriti Sahoo …" · `:26` UMA-S-1.1 (= uma-s-1p1) · `:49` 저널 게재본 아님 | §3-6 |
| [S5] *J. Power Sources* 2026, 681, 240276 | SI Table S2 NCM811 E 140 GPa | ✅ 4 명 일치 | 뒷받침 (138 반올림 · SD 안) | `litdb/papers/sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile.md:23` 나노압입 29 회 · 138 GPa · SD 24 GPa · `:25` ν 0.32 가정 · `:27` 2차입자 단면 = 다결정 · `:28` lithiated NMC · `:74` 미세인장 평균 165 · SD 7 GPa (n = 3) | 선택 (§4) |
| [S6] *J. Power Sources* 2018, 393, 75 | SI Table S2 NCM811 σ_e 4.1 × 10⁻³ S cm⁻¹ | ✅ 5 명 일치 | 뒷받침 (값 그대로) | `litdb/papers/wang2018_lco_nmc_electronic_ionic_conductivity_vs_ni.md:21` NMC811 20 °C ∼4.1 × 10⁻³ S cm⁻¹ · `:23` SPS 치밀 펠릿 · 충방전 이력 없음 · `:24` DC 분극 · `:33` 상대밀도 > 98 % | — |
| [S7] *Nat. Commun.* 2026, 17, 3298 | SI Table S2 LPSCl ν (DEM contact) 0.3 | ✅ 19 명 일치 | 뒷받침 (값 있음 · 그쪽도 가정 입력) | `litdb/papers/cronk2026_lis_positive_electrode_geometry_fem.md:220` ν_SE 0.3 · `:15` 그 0.3 은 FEM 입력값 (출처 표기 없음) · `:309` 그들이 인용한 Deng 2016 은 ν = 0.37 | 선택 (§4) |
| [S9] *ACS Nano* 2008, 2, 1230 | SI Table S2 VGCF E 100 GPa "Assumed (Ref. S9)" | ✅ 3 명 일치 | 뒷받침 (가정값이 측정 범위 안) | `litdb/papers/lawrence2008_single_vgcnf_elastic_modulus_morphology.md:27` 탄성률 6–207 GPa · `:28` 17 가닥 · `:32` 중앙값 55 · ≤ 100 GPa 14/17 (DERIVED) · `:33` D ≤ 200 nm 9 가닥 23–207 (중앙 81) · `:36` Pyrograf III · 등급 미기재 | — |
| [S10] *Carbon* 2001, 39, 1287 | SI Table S2 VGCF 단섬유 σ 1.0 × 10⁴ S cm⁻¹ | ✅ 7 명 일치 | 뒷받침 (흑연화 조건) | `litdb/papers/endo2001_vgcf_basic_properties_battery_applications.md:83` 흑연화 s-VGCF 1 × 10⁻⁴ Ω cm · `:24` 흑연화 = HTT 2800 °C · `:25` 탄화 (HTT 1200 °C) 1 × 10⁻³ Ω cm · `:26` four-point | 선택 (§4) |

## 3. 먼저 고칠 것 (우선순위 순)

1. **SI Table S1 Source 칸 회귀** ('Code / functional' · 'Dispersion / Hubbard U' 줄) — [S1] = PBE 만 (QE = 본문 [55] · SI 목록에 없음) · [S2] = D3 만 (U 출처 Jain 2011 = 본문 [56] 빠짐). 08-23 에 U 출처를 Jain 2011 로 채운 기록이 있다 (`kb/open_items.md:3238`). 고칠 꼴: **"Ref. 55, S1"** · **"Ref. S2, 56"** (또는 QE · Jain 을 SI 목록에 더함).
2. **¶63 [42]** — DEM · MPM 이 없는 논문이다. (a) [42] 를 수송 모사 문장 (¶65 이온 전류 분포 · ¶111 "potential difference of 1 V") 으로 옮기거나 (b) 그 자리에 두려면 역할을 밝힌다 — 예 "…; microstructure-resolved transport simulations of this type have been applied to dry- and wet-processed sulfide cathodes.[42]". DEM 단계는 [57] 에 [60] 을 더한다 (같은 소재계 LIGGGHTS DEM 선례 · `litdb/papers/bazzoun2026_dem_fem_rnm_ionic.md:13` · `:27`). MPM 원전은 새로 (litdb 후보 `sulsky1994_mpm_particle_method_history_dependent_materials` · `nezamabadi2022_mpm_cd_plastic_particle_compaction` — 이 문장 뒷받침은 안 봄).
3. **¶63 [43]** — 입자별 0.15 µm 껍질 세기가 없다. 가까운 것 = NMC–CBD 접촉분율 (2D 화소 4-이웃 · 수치 미보고) 과 CBD 최대 연결 클러스터. 고칠 꼴: 껍질 세기는 우리 정의로 인용 없이 두고, [43] 은 ¶111 CA coverage 정의 또는 ¶65 CA coverage 문장으로 옮긴다. [43] 은 액체 전해질 LIB · CBD 단일상이라 개념 인용 ("analogous to") 으로.
4. **¶53 [19,28] 나누기** — [28] 은 "consistent with hydrogen-bond formation" 바로 뒤. [19] 는 PFP NNP · NMC622 · PAA-grafted Na-CMC 이고 PTFE dimer −0.09 eV 의 분산 포함 여부가 미상 → "dominated by van der Waals interactions" 을 못 받친다. 고칠 꼴: "vdW 지배" 는 우리 계산 근거로 말하거나 "weaker, non-specific interaction" 으로 낮추고, [19] 는 "PTFE 가 극성 · 이온성 기보다 약하게 붙는다" 대비 자리에만.
5. **[58] / [S4] "≈ 10 % typical"** — SI 표 상대밀도 79–95 % (공극 5–21 %) · 6 랩 공극 13.3 ± 5.3 % (DERIVED) 안에 우리 ~10 % 가 들지만 "전형 ≈ 10 %" 문장은 SI 에 없고 본문은 못 읽었다. 고칠 꼴: "…approximately 10%, within the range reported for cold-pressed LPSCl pellets (relative densities of ~80–95%).[58]" · SI Table S2 캡션도 같게.
6. **[S3]** — 저자 순서 "A. Das, S. J. Sahoo, A. Rizvi" → **"A. Das, A. Rizvi, S. J. Sahoo"** (arXiv 기준 · 게재본 순서는 못 봄). 게재처 "*Adv. Neural Inf. Process. Syst.* 2025, 38, 143528" 확인 — 안 되면 arXiv:2506.23971 로.
7. **[56]** — Jain 2011 PDF 로 U 표의 Ni 6.2 eV 를 확인한다 (지금은 MP 세트 일치만). 없으면 Wang–Maxisch–Ceder 2006 쪽 (`kb/open_items.md:3239`).
- 한 줄 (인용 위험 원장 · 인용 자리와 별개): `HZ-sdcp-sulfonate-mechanism` (CONDITIONAL) 의 처방은 *'기전 문장을 쓰지 않는다 · C-12 가 회수되면 그 DFT 로 판정한다'* 다. ¶53 의 H-bond (1.83 Å) · 'vdW 지배' 문장이 그 기전 문장이고, 1.83 Å 는 MLIP 기하다 (¶105 · DFT 는 고정 기하 단일점). C-12 는 09-30 에 닫혔고 E_ads 는 HOLD 라 그 조건은 아직 안 찼다. 값 (HOLD) 은 제외 범위 (사용자 12-08) 이고, 이 문장을 원고에 둘지는 사용자 판단이다.

## 4. 형식 · 선택 사항

- 본문 Methods 에 PBE · D3 · UMA (MLIP 사전 탐색) 인용이 없다 — 2026-08-23 결정 (*"대표적인거 한두개만"*) 에 따른 선택. 선택: [55] 를 "Quantum ESPRESSO" 바로 뒤, [56] 을 "U = 6.2 eV" 뒤로 나누면 [55,56] 이 PBE · D3 까지 덮는 것처럼 안 읽힌다.
- 방법 원전 없는 곳 (선택): MPM · Hookean 접촉 + 히스테리시스 · DFT+U 형식 (Dudarev) · LiNiO₂ (104) 를 표면 모형으로 고른 근거. SI Table S2 MPM continuum E 1.53 GPa · ν 0.49 는 "Assumed" 에 출처 없음.
- [S7] "Ref. S7" → "Assumed (Ref. S7)" (VGCF E 칸과 같은 꼴). 참고 [59] ν 0.37 · [60] 물성표 ν_SE 0.37.
- [S8] 칸 7.41 × 10⁻⁴ S cm⁻¹ 은 우리 맞춤값 (S8 에 없음 · S8 bulk 펠릿 1.02 mS cm⁻¹) → 각주에 표적 "0.137 mS cm⁻¹ (NMC811 70 wt%, EIS)". 조건 차: 그쪽 400 MPa · CNF:PTFE 2:0.3 / 우리 70:27:3 + 바인더 1.0 wt% · DEM 300 MPa.
- [59] 본문에 "(≈ 22 GPa)" 를 넣으면 보정 접촉 탄성률 1.35 GPa (SI Table S2 "DEM contact") 와의 대비가 보인다.
- [S5] 140 = 나노압입 138 ± 24 반올림 (다결정 2차입자 단면 · lithiated · ν 0.32 가정 · 미세인장 165 ± 7) — 한정어 선택. [S9] 선택 "(cf. 6–207 GPa)". [S10] 흑연화 섬유 값 (탄화는 10³ S cm⁻¹) — "graphitized" 선택.
- [S3] "T. S. Cohen" — arXiv 는 "Taco Cohen".
- 중복 [58] = [S4] · [60] = [S8] 는 정상 (SI 목록 따로). [59] 2015/2016 · [60] DOI 2025 / 권 2026 · [55] 성 비교 경고 (표기 차) — 문제 없음.

## 5. 범위 밖 · 확인 못 한 것

- 제외 (사용자 12-08): 흡착에너지 값 · QE 대 실제 계산 코드.
- 안 본 것: ¶67 [41] · [7] · [44] · 같은 참고의 다른 자리 ([19] ¶37 · [28] ¶39 · ¶47).
- 원문 없이 정체만: [55] · [56] · [57] · [S1] · [S2].
- [58] 본문 (digest 가 SI 만) · [S3] 게재처 (OpenAlex 막힘 · Crossref NeurIPS 미색인 · arXiv journal-ref 없음).
- U 값 적합성 (U 민감도 4 대 6.2 미실시 · `kb/open_items.md:3241–3242`) — 인용 점검 밖.
- [43] SI Fig 22 접촉분율 수치는 논문에 없다 · [19] PTFE −0.09 eV 의 분산 포함 여부는 논문이 안 밝혔다 · 우리 VGCF 흑연화 등급은 안 봤다.
