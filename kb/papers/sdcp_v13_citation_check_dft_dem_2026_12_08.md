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
- ⏩ **범위 (사용자 12-08 · 사용자는 이 원고의 1저자가 아니다)**: reference 가 붙은 문장에 맞는지만 판정한다 — *'reference가 맞냐 안맞냐만 얘기혀'* · *'이런 츳코미 말고'* (VGCF 지름 'Measured' 를 '제조사 값' 으로 바꾸라 한 지적에 — 잰 값이라 Measured 로 적었다).
  원고 고칠 꼴 · 원고 서술 (측정 · 가정 표기 · 숫자 · 방법 문구) 지적 · 결정 질문은 내지 않는다. **판정 정본 = §7** — §1–§6 은 그 전 기록이다 (§2 의 '부분' 넷 · §3 의 고칠 꼴 · §6 대조).

## 1. 결론

- ⏩ 12-08 사용자 범위로 다시 판정 (§7): **안 맞음 4** ([42] · [43] · [18] 서지 · [56] — ⏩ 12-08 PDF 로 판정) · **반만 맞음 2** (SI Table S1 'Ref. S1' · 'Ref. S2') · **확인 못 함 0** · 나머지 맞음 · 인용이 안 달린 자리는 판정 대상이 아니라 뺐다. 아래 줄들은 첫 판 기록이다.
- ⏹ **12-08 닫음** (사용자 *'sdcp는 우선 닫고 나중에 또 오면 봐보자'*) — 재개 = 원고 새 판이 오면 · 마지막 상태 = §8 끝 (인계본 노란 칠 6 곳 다 맞게 들어감 · SI Table S1 S1 · S2 칸 그대로).
- 고유 18 편 (본문 10 + SI 10 − 중복 2: [58] = [S4] · [60] = [S8]) 모두 실재하고 서지가 맞다 (Crossref 18 — [S3] 은 12-08 DEM 대조 때 NeurIPS 학회판 레코드를 찾았다 · §6).
- 뒷받침: 뒷받침 11 · 부분 6 ([19] · [42] · [43] · [58] · [S5] · [S7]) · 찾지 못함 0 · 미확인 1 ([56] · PDF 없음). ⏩ 12-08 DEM 대조로 [S5] · [S7] 을 '뒷받침' 에서 '부분' 으로 고쳤다 (첫 판이 틀렸다 · §6).
- 먼저 고칠 것: SI Table S1 Source 칸 회귀 · ¶63 의 [42] · [43] 자리 · SI Table S2 의 [S5] · [S7] 표지.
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
| [S3] SI 표기 *Adv. Neural Inf. Process. Syst.* 2025, 38, 143528 | SI Table S1 배치 탐색 · UMA-s-1p1 | ✅ Crossref 학회판 (DOI 10.52202/085713-4310 · 38, 143528–143564) · 18 명 · 순서 = 원고 순서 (… Cohen, Das, Sahoo, Rizvi …) — arXiv v2 만 순서가 다르다 (⏩ 12-08 정정 · 첫 판은 'Crossref 없음 · 게재처 미확인' 이라 적었다) | 뒷받침 (정체) | `litdb/papers/uma2026_family_of_universal_models_for_atoms.md:5` 저자 순 "… Taco Cohen, Abhishek Das, Ammar Rizvi, Sushree Jagriti Sahoo …" · `:26` UMA-S-1.1 (= uma-s-1p1) · `:49` 저널 게재본 아님 | — (§3-6 철회) |
| [S5] *J. Power Sources* 2026, 681, 240276 | SI Table S2 NCM811 E 140 GPa | ✅ 4 명 일치 | 부분 — 140 은 원문에 없다 (⏩ 12-08 정정 · 첫 판 '138 반올림 · 뒷받침' 은 틀렸다) | `litdb/papers/sedlatschek2026_nmc811_grain_boundary_strength_micro_tensile.md:23` 나노압입 29 회 · 138 GPa · SD 24 GPa · `:25` ν 0.32 가정 · `:27` 2차입자 단면 = 다결정 · `:28` lithiated NMC · `:74` 미세인장 평균 165 · SD 7 GPa (n = 3) · `:345` ⛔ *"140 GPa (Sedlatschek 2026)"* 로 쓰지 말 것 · `litdb/comparison_vs_ours.md:1503` 쓸 꼴 | §3-8 |
| [S6] *J. Power Sources* 2018, 393, 75 | SI Table S2 NCM811 σ_e 4.1 × 10⁻³ S cm⁻¹ | ✅ 5 명 일치 | 뒷받침 (값 그대로) | `litdb/papers/wang2018_lco_nmc_electronic_ionic_conductivity_vs_ni.md:21` NMC811 20 °C ∼4.1 × 10⁻³ S cm⁻¹ · `:23` SPS 치밀 펠릿 · 충방전 이력 없음 · `:24` DC 분극 · `:33` 상대밀도 > 98 % | — |
| [S7] *Nat. Commun.* 2026, 17, 3298 | SI Table S2 LPSCl ν (DEM contact) 0.3 | ✅ 19 명 일치 | 부분 — 출처 없는 남의 FEM 입력을 출처 값처럼 (Source 칸 "Ref. S7" 만) (⏩ 12-08 정정) | `litdb/papers/cronk2026_lis_positive_electrode_geometry_fem.md:220` ν_SE 0.3 · `:15` 그 0.3 은 FEM 입력값 (출처 표기 없음) — 측정값으로 인용하지 않는다 · `:309` 그들이 인용한 Deng 2016 은 ν = 0.37 | §3-9 |
| [S9] *ACS Nano* 2008, 2, 1230 | SI Table S2 VGCF E 100 GPa "Assumed (Ref. S9)" | ✅ 3 명 일치 | 뒷받침 (가정값이 측정 범위 안) | `litdb/papers/lawrence2008_single_vgcnf_elastic_modulus_morphology.md:27` 탄성률 6–207 GPa · `:28` 17 가닥 · `:32` 중앙값 55 · ≤ 100 GPa 14/17 (DERIVED) · `:33` D ≤ 200 nm 9 가닥 23–207 (중앙 81) · `:36` Pyrograf III · 등급 미기재 | 선택 (§4 · 범위 병기) |
| [S10] *Carbon* 2001, 39, 1287 | SI Table S2 VGCF 단섬유 σ 1.0 × 10⁴ S cm⁻¹ | ✅ 7 명 일치 | 뒷받침 (흑연화 조건) | `litdb/papers/endo2001_vgcf_basic_properties_battery_applications.md:83` 흑연화 s-VGCF 1 × 10⁻⁴ Ω cm · `:24` 흑연화 = HTT 2800 °C · `:25` 탄화 (HTT 1200 °C) 1 × 10⁻³ Ω cm · `:26` four-point | 선택 (§4) |

## 3. 먼저 고칠 것 (우선순위 순)

⏹ **12-08 사용자 범위 밖** — 고칠 꼴은 내지 않는다 (기록으로만 둔다 · 판정은 §7). §3-11 (PTFE 길이 'assumed') · §3-13 · §3-14 · §3-15 는 reference 판정이 아니라서 철회한다.

1. **SI Table S1 Source 칸 회귀** ('Code / functional' · 'Dispersion / Hubbard U' 줄) — [S1] = PBE 만 (QE = 본문 [55] · SI 목록에 없음) · [S2] = D3 만 (U 출처 Jain 2011 = 본문 [56] 빠짐). 08-23 에 U 출처를 Jain 2011 로 채운 기록이 있다 (`kb/open_items.md:3238`). 고칠 꼴: **"Ref. 55, S1"** · **"Ref. S2, 56"** (또는 QE · Jain 을 SI 목록에 더함).
2. **¶63 [42]** — DEM · MPM 이 없는 논문이다. (a) [42] 를 수송 모사 문장 (¶65 이온 전류 분포 · ¶111 "potential difference of 1 V") 으로 옮기거나 (b) 그 자리에 두려면 역할을 밝힌다 — 예 "…; microstructure-resolved transport simulations of this type have been applied to dry- and wet-processed sulfide cathodes.[42]". DEM 단계는 [57] 에 [60] 을 더한다 (같은 소재계 LIGGGHTS DEM 선례 · `litdb/papers/bazzoun2026_dem_fem_rnm_ionic.md:13` · `:27`). MPM 원전은 새로 (litdb 후보 `sulsky1994_mpm_particle_method_history_dependent_materials` · `nezamabadi2022_mpm_cd_plastic_particle_compaction` — 이 문장 뒷받침은 안 봄).
3. **¶63 [43]** — 입자별 0.15 µm 껍질 세기가 없다. 가까운 것 = NMC–CBD 접촉분율 (2D 화소 4-이웃 · 수치 미보고) 과 CBD 최대 연결 클러스터. 고칠 꼴: 껍질 세기는 우리 정의로 인용 없이 두고, [43] 은 ¶111 CA coverage 정의 또는 ¶65 CA coverage 문장으로 옮긴다. [43] 은 액체 전해질 LIB · CBD 단일상이라 개념 인용 ("analogous to") 으로.
4. **¶53 [19,28] 나누기** — [28] 은 "consistent with hydrogen-bond formation" 바로 뒤. [19] 는 PFP NNP · NMC622 · PAA-grafted Na-CMC 이고 PTFE dimer −0.09 eV 의 분산 포함 여부가 미상 → "dominated by van der Waals interactions" 을 못 받친다. 고칠 꼴: "vdW 지배" 는 우리 계산 근거로 말하거나 "weaker, non-specific interaction" 으로 낮추고, [19] 는 "PTFE 가 극성 · 이온성 기보다 약하게 붙는다" 대비 자리에만.
5. **[58] / [S4] "≈ 10 % typical"** — SI 표 상대밀도 79–95 % (공극 5–21 %) · 6 랩 공극 13.3 ± 5.3 % (DERIVED) 안에 우리 ~10 % 가 들지만 "전형 ≈ 10 %" 문장은 SI 에 없고 본문은 못 읽었다. 고칠 꼴 (⏩ 12-08 다듬음): "…reproduced a porosity of approximately 10%, within the range reported for Li₆PS₅Cl pellets cold-pressed at 275–441 MPa (relative densities of 81–95%).[58]" · SI Table S2 캡션도 같게. 10 % 는 모델이 맞춘 목표값 (¶107 · 캡션) 이라 숫자는 그대로 두고 'typical' 만 범위로 바꾼다 — DEM 안 '≈10–15 %' 는 목표값을 바꿔 적게 된다 (§6).
6. ~~**[S3]** 저자 순서~~ — **철회 (12-08 DEM 대조)**: Crossref 학회판 (DOI 10.52202/085713-4310) 의 순서가 원고와 같다 (… Cohen, Das, Sahoo, Rizvi …) · arXiv v2 만 Rizvi 가 앞이다. 게재처 *Adv. Neural Inf. Process. Syst.* 2025, 38, 143528 도 맞다. 고칠 것 없음 (DOI 를 붙이는 건 선택).
7. **[56]** — Jain 2011 PDF 로 U 표의 Ni 6.2 eV 를 확인한다 (지금은 MP 세트 일치만). 없으면 Wang–Maxisch–Ceder 2006 쪽 (`kb/open_items.md:3239`). ⏩ 12-08 단서: Han 2025 는 같은 Jain 2011 을 인용하며 Ni 6.0 · Co 3.4 · Mn 3.9 eV 를 썼다 (`litdb/papers/han2025_icep_binder_ultrahigh_loading_ncm811.md:199`) → 'Jain 2011 = Ni 6.2' 가 보장되지 않는다 · 6.2 = MP 관례 (`litdb/papers/park2026_mattergen_fluoride_ion_electrolyte.md:138`). MP 문서 · OpenAlex 는 이 세션 네트워크에서 막혔다 — 답은 PDF 의 U 표다.
8. **[S5] NCM811 E "140 GPa — Ref. S5"** (12-08 DEM 대조 · 첫 판 정정) — 140 은 원문에 없고 카드 `:345` 가 그 꼴을 금지한다. 쓸 꼴은 장부에 이미 있다 (`litdb/comparison_vs_ours.md:1503`, 09-25): 값 **"140 (model input)"** · 근거 **"measured 138 ± 24 GPa (nanoindentation, n = 29), Ref. S5"**. 09-25 CL-90 결정 (140 유지 · 실재 출처) 과 부딪히지 않는다 — 같은 날 장부가 표기법을 정했다. v13 Table S2 에는 ν_AM 행이 없다 (옛 0.25 오귀속 문제는 v13 에 없음).
9. **[S7] LPSCl ν (DEM contact) 0.3 "Ref. S7"** (12-08 DEM 대조 · 첫 판 정정) → **"Assumed (same value as the FEM input of Ref. S7)"**. Cronk 의 0.3 도 출처 없는 입력이다 (카드 `:15`). DFT ν 0.37 ([59]) 병기는 선택.
10. **[18] 저자 넷 빠짐** (범위 밖 · DEM 발견 · Crossref 10.1039/D5EE03240G 로 확인) — 원고 16 명 · 원문 20 명: S.-K. Jung, M. De Volder, T.-H. Kim, G. Song 을 더한다 (뒤 둘 교신 · `litdb/papers/lee2025_dual_fibrous_ptfe_dry_electrode.md:55`).
11. **SI Table S2 캡션 PTFE 기하** (DEM 발견) — 길이 분포 (평균 40 µm · CV 0.40 · 12–120 µm) 에 출처가 없다 → "assumed" 를 적는다. 지름 0.25 µm 은 [18] Fig S2c 의 rope 평균 0.248 µm 이 받친다 (`lee2025_dual_fibrous_ptfe_dry_electrode.md:20` · 두 섬유 집단 중 굵은 쪽) → "PTFE ropes" 로 한정해 인용.
12. **MPM 원전 없음** (§3-2 보강) — Crossref 로 확인한 후보: Sulsky, Chen, Schreyer, *Comput. Methods Appl. Mech. Eng.* **1994**, *118*, 179 (DOI 10.1016/0045-7825(94)90112-0 · 카드에는 DOI 미확인으로 적혀 있다) + 우리 MPM 이 MLS-MPM 이면 Hu et al., *ACM Trans. Graph.* **2018**, *37*, 150 (DOI 10.1145/3197517.3201293 · 그래픽스 논문이라 방법 원전으로만 · `litdb/papers/hu2018_mls_mpm_cpic_two_way_rigid_coupling.md:5`). MLS-MPM 인지는 DEM 쪽 코드 기준 (이 가지엔 MPM 코드가 없다). `nezamabadi2022` 는 응용 선례 (선택).
13. **본문 방법 인용** (DEM 발견) — ¶101 은 PBE · D3 · 기계학습 퍼텐셜을 이름만 쓰고 [55,56] 만 단다 · UMA 는 이름도 없다. 08-23 교수님 지시 (*"대표적인거 한두개만 앞부분에"* · `docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md:165–170`) 로 정한 것이라 바꿀지는 사용자 판단 — 최소안: [55] · [56] 자리를 나누고 MLIP 이름 (UMA) 을 적는다. SI Table S1 의 QE 는 SI 목록에 없다 (§3-1).
14. **D3 감쇠형** (DEM 발견) — "Grimme D3" 만 적혀 있다. zero damping 은 두 단계 다 맞다 (이완: `db/inputs/sdcp_v2/slab_relax/relax.in:25` 에 dftd3 키 없음 → QE 기본 판 3 = zero damping · 단일점: `db/properties/sdcp_c12_v41_eads_ungated_2026_09_21.json:124` ZeroDampingParam(atm=False) 재현). 세 체 항 (ATM) 은 이완 단계만 켜짐 (`D-2026-09-23-qe-d3-threebody-labeling` active) → "D3 (zero damping)" 은 지금 적고, 단계별 세 체 항 문장은 코드 확정 (사용자가 뺀 1 번) 뒤에.
15. **값 둘 (사용자)** — SDCP σ_e: SI Table S2 256.1 "Measured" (본문 ¶49: 248.2 Ω sq⁻¹ · 157.3 nm → 256.1 · 산수 맞음) ↔ 계산 입력 256.6 (DEM 기록: 206.2 Ω sq⁻¹ · 189 nm · 산수 맞음 · 기록 파일은 DEM 가지라 이 가지에서 못 봄) · 차 0.2 %. 캡션이 "used for the simulations" 라 표에는 계산이 쓴 값이 맞다. VGCF 지름 0.15 µm "Measured": 잰 기록이 없다 (DEM: 코드 주석 = 제조사 공칭).
- 한 줄 (인용 위험 원장 · 인용 자리와 별개): `HZ-sdcp-sulfonate-mechanism` (CONDITIONAL) 의 처방은 *'기전 문장을 쓰지 않는다 · C-12 가 회수되면 그 DFT 로 판정한다'* 다. ¶53 의 H-bond (1.83 Å) · 'vdW 지배' 문장이 그 기전 문장이고, 1.83 Å 는 MLIP 기하다 (¶105 · DFT 는 고정 기하 단일점). C-12 는 09-30 에 닫혔고 E_ads 는 HOLD 라 그 조건은 아직 안 찼다. 값 (HOLD) 은 제외 범위 (사용자 12-08) 이고, 이 문장을 원고에 둘지는 사용자 판단이다.

## 4. 형식 · 선택 사항

- 본문 Methods 에 PBE · D3 · UMA (MLIP 사전 탐색) 인용이 없다 — 2026-08-23 결정 (*"대표적인거 한두개만"*) 에 따른 선택. 선택: [55] 를 "Quantum ESPRESSO" 바로 뒤, [56] 을 "U = 6.2 eV" 뒤로 나누면 [55,56] 이 PBE · D3 까지 덮는 것처럼 안 읽힌다.
- 방법 원전 없는 곳 (선택): MPM · Hookean 접촉 + 히스테리시스 · DFT+U 형식 (Dudarev) · LiNiO₂ (104) 를 표면 모형으로 고른 근거. SI Table S2 MPM continuum E 1.53 GPa · ν 0.49 는 "Assumed" 에 출처 없음.
- [S7] → §3-9 로 올렸다 (12-08 · '선택' 이 아니다 — 카드 `:15` 가 측정값 인용을 막는다). 참고 [59] ν 0.37 · [60] 물성표 ν_SE 0.37.
- [S8] 칸 7.41 × 10⁻⁴ S cm⁻¹ 은 우리 맞춤값 (S8 에 없음 · S8 bulk 펠릿 1.02 mS cm⁻¹) → 각주에 표적 "0.137 mS cm⁻¹ (NMC811 70 wt%, EIS)". 조건 차: 그쪽 400 MPa · CNF:PTFE 2:0.3 / 우리 70:27:3 + 바인더 1.0 wt% · DEM 300 MPa.
- [59] 본문에 "(≈ 22 GPa)" 를 넣으면 보정 접촉 탄성률 1.35 GPa (SI Table S2 "DEM contact") 와의 대비가 보인다.
- [S5] → §3-8 로 올렸다 (12-08 정정 · 첫 판의 '138 반올림 · 한정어 선택' 은 틀렸다 — 카드 `:345` 가 '140 GPa (Sedlatschek)' 꼴을 금지한다). [S9] 선택 "Assumed (single VGCNF bending moduli 6–207 GPa, Ref. S9)" (DEM 안과 같음). [S10] 흑연화 섬유 값 (탄화는 10³ S cm⁻¹) — "graphitized" 선택.
- [S3] "T. S. Cohen" — arXiv 는 "Taco Cohen".
- 중복 [58] = [S4] · [60] = [S8] 는 정상 (SI 목록 따로). [59] 2015/2016 · [60] DOI 2025 / 권 2026 · [55] 성 비교 경고 (표기 차) — 문제 없음.

## 5. 범위 밖 · 확인 못 한 것

- 제외 (사용자 12-08): 흡착에너지 값 · QE 대 실제 계산 코드.
- 안 본 것: ¶67 [41] · [7] · [44] · 같은 참고의 다른 자리 ([19] ¶37 · [28] ¶39 · ¶47).
- 원문 없이 정체만: [55] · [56] · [57] · [S1] · [S2].
- [58] 본문 (digest 가 SI 만) · ~~[S3] 게재처~~ → 12-08 Crossref 학회판 확인 (§6).
- MP 문서 (docs.materialsproject.org) · OpenAlex 는 이 세션 네트워크에서 막혔다 (12-08) — [56] 의 U 표는 PDF 로만 본다.
- U 값 적합성 (U 민감도 4 대 6.2 미실시 · `kb/open_items.md:3241–3242`) — 인용 점검 밖.
- [43] SI Fig 22 접촉분율 수치는 논문에 없다 · [19] PTFE −0.09 eV 의 분산 포함 여부는 논문이 안 밝혔다 · 우리 VGCF 흑연화 등급은 안 봤다.

## 6. DEM 세션 교차 대조 (12-08)

- 받은 것: DEM 세션의 같은 범위 검토 (md · csv · sha256 앞 16 자리 `5f096ed93bbbf2aa` · `cfca711e09866580` · 사용자 전달 12-08). DEM 세션은 그 파일을 저장소 밖에 둔다 — 여기엔 대조 결과만 적는다.
- 범위: DEM 목록 2–10 (사용자가 1 번 = DFT 값의 코드 · 지위를 뺐다 · 12-08). 엇갈린 칸은 원문 카드 · Crossref · 우리 기록으로 다시 봤다.

| DEM # | 항목 | DEM | 이 보고서 첫 판 | 다시 본 근거 | 처분 |
|---|---|---|---|---|---|
| 2 | [42] · MPM 원전 | 고칠 것 | 같음 | hong2026 `:115` · `:121–122` · 원고에 MPM 인용 0 · Sulsky 1994 · Hu 2018 Crossref ✓ | 일치 → §3-2 · §3-12 |
| 3 | Ni U 6.2 출처 | 확인 못함 | 미확인 | han2025 `:199` (Jain 2011 인용 · Ni 6.0) · park2026 `:138` (6.2 = MP 관례) · MP 문서 막힘 | 일치 (미확인) → §3-7 · PDF 필요 |
| 4 | [43] 셸 세기 | 고칠 것 | 같음 | zhang2026 `:893` · `:265` | 일치 → §3-3 |
| 5 | [S5] 140 GPa | 고칠 것 | 뒷받침 (반올림) | sedlatschek `:345` 금지 · `litdb/comparison_vs_ours.md:1503` 쓸 꼴 | **DEM 맞음 · 첫 판 정정** → §3-8 |
| 6 | [S7] ν 0.3 | 고칠 것 | 뒷받침 (선택) | cronk `:15` 측정값 인용 금지 · Table S2 Source 칸 "Ref. S7" 만 | **DEM 맞음 · 첫 판 정정** → §3-9 |
| 7 | [58] / [S4] ~10 % | 고칠 것 · '≈10–15 %' | 고칠 것 · 10 % 유지 + 범위 | ohno `:170` (6 랩 81–95 % · 공극 13.3 ± 5.3 %) · ¶107 · 캡션의 10 % = 보정 목표값 | 고칠 것은 일치 · **꼴이 엇갈림** → 권고 = 10 % 유지 + DEM 의 정확한 범위 (§3-5) · 사용자 |
| 8 | PTFE 길이 · [18] | 고칠 것 | 안 봄 (범위 밖) | Crossref [18] 20 명 ✓ · 원고 16 명 · lee2025 `:20` (rope 0.248 µm) | DEM 발견 확인 → §3-10 · §3-11 |
| 9 | 방법 인용 · D3 감쇠 | 고칠 것 | §4 선택 (08-23 지시) | ¶101 · 08-23 지시 · `relax.in:25` · c12 v41 `:124` · `D-2026-09-23-qe-d3-threebody-labeling` | 사실은 일치 · 08-23 지시가 있어 사용자 판단 → §3-13 · §3-14 |
| 10 | σ_e 256.1 / 256.6 · VGCF Ø | 사용자 | 안 봄 | 두 산수 다 맞음 · 기록 파일은 DEM 가지 | 사용자 → §3-15 |
| (md 11) | [S9] 100 GPa | 고칠 것 (경미) | 뒷받침 · 없음 | lawrence `:27` · `:33` | 이미 "Assumed" 라 선택으로 둠 (§4) |
| (md 12) | [19] | 고칠 것 | 같음 (§3-4) | kang2025 `:207` (PFP · DFT 아님) | 일치 |
| (md 15) | σ_ion 유효값 각주 | 고칠 것 | §4 [S8] 각주 선택 | — | 선택 |
| — | [S3] 저자 순서 | 맞음 | 고칠 것 (arXiv 순서) | Crossref 학회판 순서 = 원고 순서 | **첫 판 철회** (§3-6) |

## 7. 판정만 (12-08 · 사용자 범위 · 정본)

판정 말: 맞음 · 반만 맞음 (한 칸에 묶인 둘 중 하나만) · 안 맞음 · 확인 못 함 (원문 없음) · 대상 없음 (인용이 안 달린 자리). 번호는 DEM 세션 목록 (§6).

| DEM # | 자리 | reference | 판정 | 근거 |
|---|---|---|---|---|
| 2 | ¶63 DEM → MPM 으로 3D 미세구조 | [42] | 안 맞음 | DEM · MPM 이 없다 — GeoDict 확률 생성 + ConductoDict 유한체적 (hong2026 `:115` · `:121–122`) · 서지는 맞다 · MPM 은 원고에 인용이 없다 (대상 없음) |
| 3 | ¶101 U = 6.2 eV (Ni 3d) | [56] | **안 맞음** (⏩ 12-08 PDF) | Jain 2011 Table I (p. 2 · *'U values used in this work for all oxide systems'*) 의 Ni = **6.0 eV** (이 논문) · 6.4 eV (Wang *et al.* 맞춤) — '6.2' 는 10 쪽 어디에도 없다 (본문 추출 검색 0 건 · 2 쪽은 그림으로 봤다) · 사용자 업로드 PDF · 같은 논문을 인용한 han2025 `:199` 의 Ni 6.0 과 같다 |
| 4 | ¶63 0.15 µm 껍질 안 도전 개체 수 | [43] | 안 맞음 | **[43] 논문에** 입자별 0.15 µm 껍질 안 개체 세기가 없다 (원고 방법 지적이 아니다 · 12-08 사용자 질문으로 문구 분명히) — 그 논문이 재는 것은 2D 화소 4-이웃 접촉분율 (CBD 와 닿은 NMC 표면 화소 비율) · CBD 최대 연결 클러스터 (zhang2026 `:893` · `:121`) |
| 5 | SI Table S2 NCM811 E 140 GPa | [S5] | 맞음 | 원문 138 ± 24 GPa (나노압입 n = 29 · sedlatschek `:23`) — 140 은 반올림 자리 |
| 6 | SI Table S2 LPSCl ν (DEM contact) 0.3 | [S7] | 맞음 | 원문 Table S6 의 ν_SE 0.3 (cronk `:220`) — 사용자 09-26 결정이 이 출처를 골랐다 (cronk `:13`) |
| 7 | ¶107 · SI Table S2 캡션 '≈ 10 % (cold-pressed 펠릿 전형)' | [58] = [S4] | 맞음 | 원문 상대밀도 79–95 % (공극 5–21 %) 범위 안 (ohno `:169` · `:170`) · 본문은 못 봤다 |
| 8 | 서지 [18] | [18] | 안 맞음 (서지) | Crossref 저자 20 명 · 원고 16 명 (S.-K. Jung · M. De Volder · T.-H. Kim · G. Song 빠짐) · 캡션의 PTFE 길이 · 지름은 인용이 없다 (대상 없음) |
| 9 | ¶101 방법 인용 · D3 감쇠형 | [55] | 맞음 (QE) | PBE · D3 · UMA 이름 · 감쇠형은 인용이 안 달린 자리 (대상 없음) |
| 10 | SI Table S2 σ_e 256.1 · VGCF 지름 0.15 µm 'Measured' | — | 대상 없음 | 잰 값 · 인용 없음 (§3-15 철회) |
| md 11 | SI Table S2 VGCF E 100 GPa 'Assumed (Ref. S9)' | [S9] | 맞음 | 원문 6–207 GPa 범위 안 (lawrence `:27`) |
| md 12 | ¶53 술폰산 H–표면 O 수소결합 · PTFE vdW | [19,28] | 맞음 | [28] 술폰산–표면 O 수소결합 (han2025 `:226`) · [19] PTFE = 사다리 맨 아래 vdW 접착 (kang2025 `:56` · `:108`) |
| md 15 | SI Table S2 LPSCl σ_ion 'Calibrated (Ref. S8)' | [S8] = [60] | 맞음 | 맞춘 표적 = S8 의 복합양극 EIS (bazzoun `:18`) |
| — | SI Table S1 'Quantum ESPRESSO; PBE' | [S1] | 반만 맞음 | S1 = PBE 논문 · QE 는 S1 이 아니다 (QE = 본문 [55]) |
| — | SI Table S1 'Grimme D3; 6.2 eV' | [S2] | 반만 맞음 | S2 = D3 논문 · U 6.2 eV 는 S2 에 없다 |
| — | 나머지 | [55] · [57] · [59] · [60] · [S3] · [S6] · [S10] | 맞음 | §2 그대로 |

- 첫 판과 달라진 것: §2 · §6 의 '부분' 넷 ([19] · [58] · [S5] · [S7]) → 맞음. 그때 '부분' 은 우리 카드의 쓰는 꼴 규칙 (sedlatschek `:345` · cronk `:15`) 과 원문의 방법 한계 ([19] 분산 포함 여부 · [58] 본문 미확인) 까지 판정에 섞었다 — 'reference 가 그 문장에 맞나' 로는 맞음이다.
  ⚠ [S7] 의 12-08 '부분' 은 사용자 09-26 결정 (Cronk 를 출처로 고름) 과도 어긋났다.
- 철회: §3-11 (PTFE 길이 'assumed') · §3-13 · §3-14 · §3-15 — reference 판정이 아니다. §3-2 · §3-3 · §3-5 · §3-8 · §3-9 · §3-12 의 고칠 꼴은 범위 밖 (기록으로만).

## 8. #2 자리 (¶63 DEM → MPM 문장) 에 litdb 가 권하는 것 (사용자 질문 12-08)

다 litdb digest 가 있고 서지는 Crossref 로 맞췄다 (12-08). 원고에 넣을지 · 어디에 넣을지는 원고 쪽 몫이다.

| 역할 | 논문 | 근거 (카드) |
|---|---|---|
| MPM (꼭) | Y. Hu, Y. Fang, Z. Ge, Z. Qu, Y. Zhu, A. Pradhana, C. Jiang, *ACM Trans. Graph.* **2018**, *37*, 150 | MLS-MPM 원전 · 우리 MPM 한 걸음 = 이 논문 §4 의 여섯 단계 (hu2018 `:18`) · 그래픽스 논문이라 방법 출처로만 |
| MPM (꼭) | D. Sulsky, Z. Chen, H. L. Schreyer, *Comput. Methods Appl. Mech. Eng.* **1994**, *118*, 179 | MPM 원전 (sulsky1994 · DOI 10.1016/0045-7825(94)90112-0 — 카드의 'DOI 미확인' 은 Crossref 로 풀림) |
| DEM (이미 목록) | [57] LIGGGHTS · [60] Bazzoun 2026 | 도구 · 같은 소재계 DEM 선례 |
| DEM (더하면 좋음) | A. M. Bazzoun, J. Piruzjam, S. Hink, L. Rubacek, A. Fill, T. Carraro, K. P. Birke, *Electrochim. Acta* **2025**, *535*, 146536 | 같은 공정 (단축 냉간가압 LPSCl + NCM811) · 같은 코드 (LIGGGHTS) 의 DEM 압밀 캘리브레이션 (bazzoun2025 `:13`–`:15`) |
| 흐름 선례 (선택) | M. Mohammadhosseinzadeh, H. Ghorbani-Menghari, J. H. Kim, *SoftwareX* **2026**, *33*, 102495 | LIGGGHTS DEM → 연속체 (MPFEM) 압축 흐름 · 넘기는 시점은 반대 (그쪽 P ≈ 0 · 우리 300 MPa 압축 뒤 · pycompact `:236`) |
| 흐름 선례 (선택) | S. Nezamabadi, M. Ghadiri, J.-Y. Delenne, F. Radjai, *Comput. Part. Mech.* **2022**, *9*, 45 | MPM 으로 소성 입자 다발 압밀 (2D · 원판 300 개 · nezamabadi2022 `:2`) |

- [42] 는 이 문장 대신 수송 모사 문장 (¶111 'potential difference of 1 V') 과 맞는다 (hong2026 `:121–122`).
- litdb 밖 (웹 검색 1 회 · 12-08): ASSB 양극을 DEM → MPM 으로 압밀한 2024–2026 논문은 못 찾았다. 가장 가까운 것은 학회 초록 (MP-DEM · 전극 미세구조 하중) 하나라 인용 후보로 두지 않는다.
- ⏩ 사용자 12-08 *'그냥 42를 Hu et al., ACM Trans. Graph. 2018 이거 하나로 바꾸면 안되나'* → 된다: [42] 는 원고에 ¶63 한 번만 쓰인다 (범위 인용까지 셈 · 1 곳) → 목록의 [42] 만 바꾸면 번호가 그대로다 · MPM 쪽은 맞음 (MLS-MPM 원전 · 우리 MPM = MLS-MPM · hu2018 `:18`) · DEM 쪽은 Hu 2018 에 없고 ¶107 의 [57] 이 받친다.
  · ¶107 의 MPM 설명에 [42] 를 더 달지 않는다 (사용자 12-08 *'굳이이면 이건 놔두고 · 난 최소한으로 바꾸고 싶어'*) — 인용이 없는 문장은 판정 대상이 아니라 ('대상 없음') 틀린 인용이 생기지 않는다 · 바꾸는 곳은 목록의 [42] 한 줄뿐.
  · [56] 서지는 Crossref 와 맞다 (12-08 · 저자 7 · *Phys. Rev. B* 84, 045115 · 2011 · 제목 'Formation enthalpies by mixing GGA and GGA+U calculations') — ⏩ 12-08 사용자 PDF (10 쪽 · sha256 `42c8efe8575528ac3a85a9d3d55a58469edb74dda101396fd1ab8d63fe7a6a70` · 저장소에 안 둔다) 로 판정 = **안 맞음** (Table I · Ni 6.0 · Wang 6.4 · 6.2 없음 · §7 줄 3).
    이 인용은 08-23 에 내가 원문을 안 읽고 달았다 — pymatgen MPRelaxSet 의 Ni 6.2 (08-23 MATCH) 를 보고 'MP 스킴 논문에 6.2 가 실려 있다' 고 짐작했다 (`docs/manuscripts/sdcp_dft_methods_draft_2026_08_23.md` §7 정정 · CLAUDE.md '레퍼런스는 로컬 PDF / litdb digest 기준' 위반 · 2026-07 Kim/Cui 와 같은 꼴).
    litdb 카드는 아직 없다 — 논문 에이전트는 사용자가 나중에 따로 (12-08 *'나중에 토큰 생기면 논문에이전트 별도로 내가 할게'*) · 이름에 Jain 이 든 카드 jain2026 (ML 파이프라인) 은 다른 논문.
  · ⏩ 사용자 12-08 *'그럼 수정할 논문이 뭐야'* → 권고: [56] 을 **G. C. Moore, M. K. Horton, E. Linscott, A. M. Ganose, M. Siron, D. D. O'Regan, K. A. Persson, *Phys. Rev. Mater.* 2024, *8*, 014409** 하나로 —
    ✅ **출판본으로 확인** (사용자 12-08 *'arxiv말고 정식 논문에서도 찾아'* · 저자 그룹 사이트 사본 = APS 판: PDF Creator 'Copyright 2024 American Physical Society' · 17 쪽 · 머리 'PHYSICAL REVIEW MATERIALS 8, 014409 (2024)' · sha256 decccac5d354342531dcae177ee64268d4fa8a179590d1415dcb78f62a61d56e · 저장소에 안 둔다):
    p. 014409-6 Table I *'Comparison of computed Ueff in the present work with values used by the Materials Project [29,37]'* — Ni 행 MP Ueff **6.2** eV (그 논문 계산 5.258 ± 0.773) ·
    p. 014409-8 Table II *'Reported MP [37]'* 열 — Ni-d **6.2** · 서지 Crossref 일치 (7 명 · 2024-01-29) · (arXiv v2 2022-10-27 판도 같은 값 · 참고문헌 번호만 [31,38] 로 다르다).
    · 사용자가 올린 본문 PDF 와 sha256 가 같다 (같은 파일 · 12-08) · p. 6 · p. 8 표는 페이지 그림으로 봤다 ·
      SI (10 쪽 · sha256 b14fce3b352222971bd5e9bc59f58e506837c4c856580c2d19eccd3bbd5ae43f · 저장소에 안 둔다) p. 4 §2.3 *'the MP default Ueff for Ni-d of 6.2 eV'* (글자 추출로 봤다).
    그 논문은 6.2 의 출처로 MP 문서 (출판본 [37] 'S. P. Ong, GGA+U calculations, https://docs.materialsproject.org/methodology/gga-plus-u/' · [29] = Zhou 2004 PRB 70, 235121 은 범위 5.10–6.93 만) 를 달고, 서론에 *'current default Ueff values were obtained by fitting … to experimental formation energies for a selected number of redox reactions [29,37]'* 라 쓴다
    ⇒ 6.2 의 원래 자리는 논문이 아니라 MP 문서다 (Wang 2006 방법으로 MP 설정에 맞춘 값 · Wang 2006 자체 Ni 6.4 · Jain 2011 6.0 — Jain Table I · Moore 도 Jain 2011 을 [26] 로 싣지만 MP 값 출처로는 달지 않는다).
    곁 (출판본 안 봄): Frey *et al.* *Sci. Adv.* 6, eabd1076 (2020) — arXiv 2006.01075 v1 본문에 'Materials Project … Ni (6.2 eV)' (출판본 사이트는 막혀 있다).
  · ⏩ [43] 대체 (사용자 12-08 *'그럼 어울리는 논문이 뭐야'* · *'이것도 논문만 바꾸면 되겠네'*) → **딱 맞는 논문은 못 찾았다** — litdb 전체 grep (접촉 수 · 배위수 · 차단 거리 어휘 55 파일) + 최근 2 년 발견 검색 3 회 (SciSpace 2 · 웹 2):
    입자마다 거리 껍질 안의 도전재 개체를 세는 배터리 모의 논문이 없다. 가장 가까운 것 = **D. Pinson, R. P. Zou, A. B. Yu, P. Zulli, M. J. McCarthy, *J. Phys. D: Appl. Phys.* 1998, *31*, 457** (Crossref 일치 · DOI 10.1088/0022-3727/31/4/016 · litdb `pinson1998_coordination_number_binary_sphere_mixtures`) —
    이원 구 충전의 부분 배위수 C_ls (큰 구 하나에 닿은 작은 구 수 · digest p.2 *'number of contact points per particle'* · p.3 *'partial mean coordination number'*) = 'AM 하나당 CA 접촉 수' 와 같은 종류의 양 · 0.15 µm 껍질 규칙은 없다 (강철구 실험 · 액교 자국으로 실접촉/근접접촉을 가림)
    ⇒ 바꾸면 **반만 맞음** (지금 [43] 은 안 맞음) · [43] 은 원고에 한 번 → 목록만 바꾸면 번호 그대로 (인용을 빼면 뒤 번호가 다 밀린다) · digest 기준으로 봤고 PDF 는 이번에 직접 안 봤다.
    · 사용자 12-08 *'이걸 reference로 해도 되긴 해?'* → 맞는 절반은 양의 정의뿐이다. 세는 규칙은 **반대**다: Pinson 은 실제로 닿은 것만 셌고 근접접촉은 뺐다 (digest p.3 *'the real contact results'* · 액교가 보이는 쌍을 다 세지 않는다).
      0.15 µm 껍질 세기는 닿지 않은 근접 개체까지 넣는다 ⇒ '방법 출처' 로 읽히면 안 맞고, 'AM 하나당 CA 접촉 수' 라는 양의 일반 정의로만 반만 맞는다.
    · 사용자 12-08 *'되면 ok이고'* → 양의 정의 출처로는 쓸 수 있다고 답했다 (반만 맞음 그대로) · 원고 목록을 실제로 바꾸는 것은 원고 쪽 몫이다.
    · ✅ **사용자 PDF 로 확인** (12-08 · sha256 c9838396396b21ff620d27294d331e7d8076651fb2216dab9cbb3d5ab3a43798 · 7 쪽 = IOP 표지 1 + 본문 457–462 · 저장소에 안 둔다):
      p. 457 §1 *'The coordination number, or number of contact points per particle'* (글자 추출) ·
      p. 458 (페이지 그림으로 봤다) 왼쪽 *'distinguish near from real contacts'* · *'True contacts form a ring with a clear centre of steel visible while near contacts form a continuous filled circle of shellac'* · §3 첫 줄 *'The analysis will be focused on the real contact results.'* ·
      오른쪽 *'large-to-large (C_ll), large-to-small (C_ls), small-to-large (C_sl), and small-to-small (C_ss) contacts'* · *'the so-called partial mean coordination number [22]'* ⇒ digest 인용과 같다 · 판정 그대로 (반만 맞음 · 근접접촉을 빼고 센다).
    · 사용자 12-08 *'아님 더 논문들 전방위적으로 찾아보던가'* → 넓은 검색 (에이전트 · 주제어만 · Crossref 로 DOI 확인 · 원문은 arXiv · SciSpace 본문으로 읽음 · ⚠ 메인이 PDF 로 다시 보지 않았다):
      **딱 맞는 논문 (배터리 · AM 하나당 도전재 개수 · 거리/간극 규칙) 은 여전히 없다.** 후보 다섯 = 다 **반만 맞음**:
      ① Z. Li, S. Deng, Y. Liu, J.-M. Hu, *ACS Energy Lett.* 2026, *11*, 4334 (10.1021/acsenergylett.5c04258) — 황화물 SSB 양극 TXM 2D 단면에서 NMC 입자마다 graphite · SSE · NMC 이웃 수를 센다 · 이웃 = 팽창시킨 마스크가 겹침 (폭 숫자 없음) · arXiv 2512.16085v1 Methods pp. 8–9 (저널 판 안 봄) — 양은 가장 가깝다 (배터리 · 입자마다 이웃 수) · 거리 규칙 숫자 · 섬유 · 3D 모의가 없다.
      ② I. Agnolin, J.-N. Roux, *Phys. Rev. E* 2007, *76*, 061302 (10.1103/PhysRevE.76.061302) — *'z(h) is the average number of neighbors of one sphere separated by an interstice narrower than h'* (arXiv 0705.3194v3 Sec. III F 2 p. 13) — 정의 꼴은 가장 같다 (간극 h 안의 이웃 수) · 단분산 구 · 배터리 아님.
      ③ A. Donev, S. Torquato, F. H. Stillinger, *Phys. Rev. E* 2005, *71*, 011105 — Z(l) *'the average number of particles within a gap l from a given particle'* (arXiv cond-mat/0408550v1 p. 16) · 간극이 아주 작다 (10⁻⁶–10⁻² D · 진짜 닿음 가리기용).
      ④ T. Aste, M. Saadatfar, T. J. Senden, *J. Stat. Mech.* 2006, P07010 — 중심 거리 1.02–1.10 d 문턱으로 '접촉' 을 센다 · 저자들이 *'near but do not touch'* 까지 세는 것을 결함으로 적었다 (arXiv 0709.3141v1 Sec. 3).
      ⑤ M. Zhu, J. Park, A. M. Sastry, W. Lu, *J. Electrochem. Soc.* 2014, *161*, A1247 — AM–CB 중심 거리 1.01 r₀ 문턱 (배터리) · 보고량은 AM 하나당 개수가 아니라 AM 에 붙은 CB 의 비율 (SciSpace 본문 · 쪽 번호 못 봄).
      못 연 유망 후보 (PDF 를 주면 본다): *J. Power Sources* 196, 405 (2011) 퍼콜레이션–터널링 LFP 양극 (10.1016/j.jpowsour.2010.07.048) · *Nat. Commun.* 11, 2310 (2020) 입자–탄소/바인더 떨어짐 통계 (10.1038/s41467-020-16233-5) · *ACS AMI* 12, 34919 (2020) 바인더 접착 · CBD 메조구조 (10.1021/acsami.0c08251) · *J. Electrochem. Soc.* 154, A978 (2007) 도전재 고르기 (10.1149/1.2767839) · *Batteries & Supercaps* 9, e202500937 (2026) DEM NCM622 CBD (10.1002/batt.202500937) · *J. Vac. Sci. Technol. B* 43, 052401 (2025) ASSB 입자 접촉 (10.1116/6.0004408) · ChemRxiv 2024 SSB 양극 습식 CGMD (10.26434/chemrxiv-2024-tqjmw).
      ⇒ 판정 그대로: 지금 [43] 은 안 맞음 · 어느 후보로 바꿔도 반만 맞음 · 셋 중 고르면 ① (배터리 · 입자마다 이웃 수) 또는 ② (간극 안 이웃 수 정의) · Pinson 은 '닿은 것만' 이라 정의 쪽으로는 ② 보다 멀다.
    · ✅ 사용자 12-08 *'이걸로 해도되는지'* — ① Li *et al.* 출판본 PDF (sha256 beb6a8164802e989edf4e9cb25d3a3a08caeee8c4e7654db4d873b40041214dc · 9 쪽 = 본문 4334–4342 만 · SI 없음 · 저장소에 안 둔다 · 글자 추출로 봤다):
      p. 4336 *'based on the instance segmentation map … we assign identical numbers to each object'* · *'each edge of a graph, corresponding to the interface of two neighboring objects'* · *'The edge thickness is proportional to the interface area, which is quantified by the number of overlapping pixels.'* ·
      p. 4338 *'Degree quantifies the number of neighbors for a node.'* · NMC 입자의 *'large number of SSE neighbors'* · p. 4340 *'spatial resolution of 20 nm'* (2D TXM) · 계 = NMC · SSE · *'conductive carbon (graphite)'* (p. 4335).
      본문에는 팽창 (dilation) 규칙도 거리 숫자도 없다 — 이웃 규칙 · '입자마다 NMC · SSE · graphite 이웃 수' 문장은 SI Methods 쪽이다 (본문 p. 4340 SI 목록 'Graph construction …' · 'Graph-theoretic metrics' · arXiv 2512.16085v1 에서는 에이전트가 봤다 · 폭 숫자 없음).
      ⇒ **반만 맞음** — 'AM 입자마다 서로 다른 도전재 개체를 센다' 는 맞다 (객체마다 번호 · 이웃 = 맞닿은 개체 · 입자마다 이웃 수) · '0.15 µm 껍질' 규칙은 없다 · 지금 [43] (안 맞음) 보다 낫다 · [43] 은 원고에 한 번 → 목록만 바꾸면 번호 그대로 ·
      원고 양식: [43] Z. Li, S. Deng, Y. Liu, J.-M. Hu, *ACS Energy Lett.* **2026**, *11*, 4334. (1 쪽 'Cite This: ACS Energy Lett. 2026, 11, 4334−4342' · CC-BY 4.0)
    · ✅ 사용자 12-08 SI PDF (sha256 040aa9141ba077e99dac19cd4a1d4915b0ad96594fb21b2b22058e3ed04d9e1c · 16 쪽 · 저장소에 안 둔다 · 글자 추출로 봤다) — 본문에 없던 이웃 규칙이 SI 에 있다:
      SI 1 쪽 *'a spatial resolution corresponding to a pixel size of 20 nm'* · SI 3 쪽 Graph construction *'(they are 2D virtual slices, same thereafter)'* · *'a binary mask is dilated with a 7×7 square structuring element … which expands the object by up to three pixels in all directions under the Chebyshev distance'* ·
      *'Two objects are considered adjacent if the dilated mask of one object overlaps with the binary mask of the other.'* · *'This pixel count reflects the extent of near-boundary contact rather than true geometric overlap'* ·
      SI 4 쪽 *'we also count the number of neighbors of each type, i.e., the number of NMC, SSE, and graphite neighbors, around each NMC particle'* · *'edges denote physical contacts'*.
      ⇒ **맞음** (위 '반만 맞음' 을 고친다) — ¶63 문장 *'counting the distinct conductive entities within a … shell surrounding each AM particle'* 이 그 방법 그대로다 (입자마다 · 경계에서 정한 폭 안 · 서로 다른 개체 · 접촉으로 부름) ·
      폭만 다르다 — 그쪽은 최대 3 화소 = 60 nm (체비쇼프 · 2D 단면) · 0.15 µm 는 그 논문 값이 아니다 (방법 인용으로 맞음).
    [56] 은 원고에 한 번 ([55,56] · ¶101) → 목록의 [56] 만 바꾸면 번호 그대로 · 곁: OC22 (arXiv 2206.08917 Table 18 · 부록 표) 도 Ni 6.2 를 'MP 값' 으로 싣는다.
  · ⏩ 사용자 12-08 *'마지막으로 이거 남았는데'* (SI Table S1 'Ref. S1' · 'Ref. S2' 반만 맞음) → 칸마다 논문 하나가 모자란다: S1 칸 QE = 본문 [55] (Giannozzi 2009) · S2 칸 U 6.2 = Moore 2024 (위 [56] 대체 권고와 같은 논문 · Table I Ni MP Ueff 6.2) ·
    §3-1 의 '또는 QE · Jain 을 SI 목록에 더함' 은 이제 틀리다 (Jain 2011 에 6.2 없음) · 'Ref. 55, S1' · 'Ref. S2, 56' 은 [56] 을 Moore 로 바꾼 뒤에만 맞음 (SI 목록에 새로 넣으면 등장 순서 번호라면 S3 뒤가 밀린다).
    · ⏩ 사용자 12-08 *'이건 사실 굳이 인거지?'* → 거의 그렇다 (틀린 reference 아님 · S1 = PBE · S2 = D3 맞음 · QE · U 6.2 출처는 본문 [55] · [56]) · 남는 점 = 한 칸 'Grimme D3; 6.2 eV' 라 6.2 가 S2 출처로 읽힐 수 있음 ·
      ✅ 사용자 *'그냥 이렇게 가자'* → **S1 · S2 칸 그대로** (판정은 반만 맞음 그대로 남긴다).
  · ✅ 12-08 인계본 확인 (사용자 *'노란색 색칠한 부분 잘 들어갔는지만'* · 원고 sha256 706b874277ea8a2bd8b7033d2ce54ce72ffc7ea7af9caf0f433de2cc53d8a0a5 · SI 3d9418ca689b23514cec841b47dc0d3498fcef743b2327e636b010792aac7d0d · 저장소에 안 둔다):
    원고 노란 칠 6 곳 = ¶63 두 문장 ([42] · [43] · 글자는 v13 그대로) · ¶101 [55,56] 문장 (그대로) · 목록 [18] (저자 20 · 원문 순서) · [42] Hu 2018 · [43] Li 2026 · [56] Moore 2024 → 서지 다 맞음 ·
    옛 셋 (Hong 2026 · Zhang 2026 · Jain 2011) 없음 · [42] · [43] · [56] 본문 인용 각 한 번 · 목록 60 개 번호 그대로 · 노란 칠 밖 바뀐 곳 0 (옛 v13 글자와 대조) · SI 노란 칠 없음 · 글자 v13 그대로 (S1 · S2 칸 그대로) ·
    꼴만: [42] 끝 마침표 없음 · [18] · [43] 저널 약칭 끝 마침표가 이탤릭 밖 (목록 46 개는 안쪽).
