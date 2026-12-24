<!-- digest 초판 2026-12-24 (듀엣2 litdb-curator · N-259 · 정독 343).
     ① PDF = 본문 8 쪽 (출판본 Letter · 인쇄 쪽 12876–12883 = PDF 쪽 1–8) + SI 52 쪽 (방법 p.2–7 · 그림 S1–S36 = SI p.8–43 · 표 S1–S4 = SI p.44–47 · Note 1–3 = SI p.48–50 · 참고문헌 p.51–52). 쪽 표기 = PDF 쪽 ("p.n" = 본문 · "SI p.n" = SI).
     ② 크롭 66 장 = 그림과 표 45 (본문 그림 5 · SI 그림 36 · SI 표 4 — 도구 크롭에 캡션이 없어 45 장 전부 캡션까지 다시 자름 · 표 S1 은 아래 빈 칸 · 쪽 옆 다운로드 띠를 빼려고 좁힘) + 식 1 (SI 식 1–5 묶음) + 근거 문단 20. 전부 열어 봄.
     ③ 표지: [본문] 원문 · SI 에 인쇄된 값 · [판독] 그림에서 읽은 값 (figure-read ≈) · [카드 산술] 식을 밝힌 재계산 · [카드 해석] 이 카드의 읽기 · [다른 카드] litdb 정본 다른 카드의 값 (slug 병기) · [미확인] 본문 8 쪽 + SI 52 쪽 전수에 없음.
     ④ 공개 저장소라 우리 계산값 · 진행 중인 계산 설계의 숫자는 싣지 않았다. Ag–C 맥락은 공개 카드 (`kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` 등) 가 적은 범위로만 가리킨다.
     ⑤ 도구가 띄운 '끝 번호 f6–f24' 경고 = SI 의 띄어 쓴 참조 ('Figure S 20-26') 를 본문 그림 번호로 읽은 오탐 — 본문 그림은 1–5 뿐 (figures.json missing_labels_note). -->

# Superionic Surface Li-Ion Transport in Carbonaceous Materials — Zhou, Wang, Wu, Qi, Wan … Wang, Ong, Yao, Liu (*Nano Letters* **2025**, 25, 12876–12883)

> slug `zhou2025_superionic_surface_li_transport_lithiated_ketjen_black_carbon` · DOI `10.1021/acs.nanolett.5c02729` · type `mixed` (실험: 7Li NMR · Raman · XPS · cryo-EELS · DC 대칭셀 · CCD · 단면 SEM · 전지 + DFT CI-NEB 보조) · PDF 본문 8 쪽 (그림 5 · 참고문헌 50) + SI 52 쪽 (그림 S1–S36 · 표 S1–S4 · Note 1–3) · digested `2026-12-24` · status ✅ · N-259 · 태그 **[외부 · SE·DFT 축 (음극 계면 · 탄소 중간층 · 혼합 전도체) · 리튬화 Ketjen black (KB) 표면 Li 수송 · Li₆PS₅Cl · ⛔ 전도도는 다공 압분체의 유효값 · ⛔ KB 의 두께 의존 저항은 셀 전체 91 Ω 중 ≈1 Ω]**

> elements: Li, C, O
> methods: DFT, VASP, optPBE-vdW, CI-NEB, NEB, 7Li NMR, 2D-EXSY, Raman, XPS, EELS, cryo-TEM, BET, DC polarization, EIS, CCD, SEM, EDS

> 대조 문서: `comparison_vs_ours.md` Ref key `[Zhou25SurfLi]` · §E 행 / `INDEX.md` 🌱 Li 금속 음극 절 `liang2026_…` 행 아래.

> 🔗 **관련 카드**: `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` (**이 논문 ref 25 · SI 표 S4 의 'Ag/C 13.6 mA cm⁻²'**) · `spencerjolly2023_ag_graphite_interlayer_operando_xrd` (ref 27 · Ag–흑연 층 구조 변화) · `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` (Ag–C + 다공 CNF 층 · [우리 그룹]) · `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` (Ag:C 층의 Li 확산 · GITT) · `xie2024_agc_buffer_layer_lithiation_delithiation_mechanism` · `metzler2025_ag_particle_distribution_carbon_interlayer_anode_free` · `kim2026_agc_anodeless_lowtemp_pouch` · `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` (Bi–C 층 · LiC₆ 표면 · 맞닿은 면 NEB) · `kamaya2011_lgps_lithium_superionic_conductor` (ref 38 · 비교 대상 LGPS) · `cronk2026_lis_positive_electrode_geometry_fem` (KB 다른 등급 EC-600JD 를 씀 — 이 논문은 EC-300J).

> **저자 (p.1 · SI p.1)**: **Jianbin Zhou** · **Shen Wang** · **Chaoshan Wu** · **Ji Qi** · **Hongli Wan** (다섯 공동 1 저자 — *"These authors contribute equally"* SI p.1 · p.7) · Shen Lai · Tsz Wai Ko · Zhaohui Liang · Shijie Feng · Ke Zhou · Nimrod Harpak · Mengchen Liu · Zeyu Hui · Paulina J. Ai · Haodong Liu · Wenlin Yan · Yang Ha · Min-Jae Kim · Kent Griffith · **Chunsheng Wang\*** · **Shyue Ping Ong\*** · **Yan Yao\*** · **Ping Liu\*** — UC San Diego (화학·나노공학 · 화학·생화학) · University of Houston · University of Maryland · Advanced Light Source (LBNL) · The Bishop's School (La Jolla).
>
> **서지 (p.1)**: *Nano Lett.* 2025, **25** (34), 12876−12883 (호 34 는 내려받기 경로 '25/34/12876' 에서) · Letter · 접수 2025-05-21 · 수정 08-11 · 승인 08-12 · 공개 08-15 · 자금 ARPA-E DE-AR0000781 (p.7) · 이해 충돌 없음 신고. 1저자가 준 파일 이름의 제목과 원문 제목이 같다 — 서지 차이 없음.

---

## 0. 먼저 알 것

**한 문장**: 비표면적이 큰 카본블랙 Ketjen black (KB · BET 729.2 m² g⁻¹) 을 Li 금속과 > 100 °C 에서 리튬화하면, 덩어리로는 Li 를 거의 받지 않으면서 (가역 용량 ≈ 37 mAh g⁻¹ [판독 `Fig. S4` a]) 표면에 '부분 전하 Li\*' (XPS Li 1s 54.8 eV · NMR 6.5 ppm) 가 생기고, Li/C/LPSCl/C/Li 대칭셀의 DC 저항에서 두께를 바꿔 뺀 이온 전도도가 **25 °C 18.1 mS cm⁻¹** (100 °C 69.6) 로 나온다 — 저자는 이것을 "LiC₆ 판 위 Li\* 의 낮은 이동 장벽 (CI-NEB · 덮임 1/24 에서 0.222–0.226 · 1/12 에서 0.149–0.160 eV)" 으로 설명하고, 같은 KB 를 Li | LPSCl 사이 중간층 (CCD 2.4 → 32.0 mA cm⁻² · 25 → 100 °C) 과 MCMB 흑연 음극의 고체전해질 대신 넣는 혼합 전도체로 쓴다 (p.1–6).

| 묻는 것 | 원문의 답 | 이 카드의 판정 |
|---|---|---|
| 리튬화 탄소의 표면 Li 이동이 빠른가 | Li-KB 18.1 · Li-SP 1.2 · Li-Gr 0.043 mS cm⁻¹ (25 °C · `Table S3`) — 면적 순서와 같다 | **순서는 근거가 있다** (세 탄소의 두께 의존 기울기가 0.5 · 7.6 · 212 Ω / 60 µm · `Fig. S11` [판독]). **KB 의 절대값은 약하다** — 두께 60 → 180 µm 에 셀 저항이 90.94 → 91.94 Ω (1 Ω · 1.1 %) 만 변하고 기울기가 한 자리 유효숫자 (0.5) 다 (§8 ②) |
| 활성화 에너지 0.17 eV 가 표면 길을 보여 주나 | "CI-NEB 예측과 잘 맞는다" (p.3) | **부분적으로만.** 같은 `Table S3` 로 셈하면 Li-Gr 0.165 · Li-SP 0.147 · Li-KB 0.173 eV (ln σ 대 1/T 직선 · [카드 산술]) — KB 고유의 값은 아니지만, 세 탄소 모두 덩어리 LiC₆ 장벽 (0.44 eV) 과 멀어 '층간이 아닌 길로 간다' 는 저자 가설과 어긋나지 않는다. σ₂₅ ÷ BET 도 0.021–0.025 mS cm⁻¹ / (m² g⁻¹) 로 거의 일정하다 [카드 산술]. 약점은 어느 덮임의 장벽과 견준 것인지 없고 KB 기울기 · Gr 전압의 신뢰가 낮다는 점이다 (§8 ① ②) |
| 표면 장벽의 덮임 의존 | 1/54 → 1/12 로 갈수록 낮아진다 (`Fig. 2` c) | 그림은 연속 감소가 아니라 **1/24 (2 × 2) 와 1/18 (1 × 3) 사이 한 계단** (≈0.22 → ≈0.15–0.16 eV [판독]) — 계단은 판의 짧은 변이 단위칸 하나 (na = 1) 로 줄어드는 자리와 겹친다. 덮임 효과와 같은 Li\* 의 주기 상 (image) 효과를 가르지 못한다 (§8 ③) |
| 중간층으로서 | Li 는 C \| Li 쪽에 쌓인다 (CCD 아래 · 단면 SEM) · KB 60 °C 1.0 mA cm⁻² 1000 h | 채움 (ex-situ SEM · 셀 수 [미확인]) |
| 혼합 전도체로서 (MCMB) | MCMB + 리튬화 KB 10 wt% · 300 사이클 ≈ 85 % · CE > 99.6 % | '≈ 85 %' 의 기준 사이클이 없다 — `Fig. 5` c 판독으로는 초기 (≈5 번째) ≈265 → 300 번째 ≈198 mAh g⁻¹ (≈75 % · [판독]) · NMC811 전지의 85 % 는 2–5 번째 골 기준으로만 재현 (§8 ⑫) |

⛔ **한정어 (떼지 말 것)**: ① 18.1 mS cm⁻¹ 은 **다공 압분체의 기하 면적 기준 유효 이온 전도도** (탄소 4–5 mg · ≈60 µm · 360 MPa 로 SE 와 함께 누름) 다 — 표면 Li 의 고유 이동도도, 덩어리 고체전해질 값도 아니다 ② DFT 장벽은 **완전한 LiC₆(001) 4 층 판 위 Li 원자 하나** 의 값이다 — KB 는 결정 LiC₆ 가 아니다 (Raman 변화 없음 · p.2) ③ 'Li/C ratio on surface' 는 판 맨 위 탄소 수 당 Li\* 하나라는 **셀 크기 이름**이다 — 실험의 표면 Li 농도와 이어 놓지 않았다.
⇒ **절대값 전이: 0 건** (우리 계로). 전이되는 것은 **DFT 설정 꼴 (판 · 진공 · 경로 둘 · 덮임 이름 붙이는 법)** 과 **"두께를 바꿔 계면을 뺀 DC 저항" 측정의 꼴 · 그 감도 문제** 다.

---

## 1. 한 줄 요약
리튬화된 고면적 카본블랙 (Li-KB) 의 표면 Li\* 이동을 DC 대칭셀로 재어 25 °C 18.1 mS cm⁻¹ 를 보고하고, LiC₆ 표면 NEB 장벽 (0.15–0.25 eV) 으로 설명한 뒤, Li | LPSCl 중간층 (CCD 최대 32 mA cm⁻² · 100 °C) 과 MCMB 음극의 고체전해질 대체물로 쓴 Letter.

## 2. 메타 · 동기 · 질문
| 저자 | 저널/년 | DOI | 재료 | 연구유형 |
|---|---|---|---|---|
| Zhou · Wang · Wu · Qi · Wan (공동 1) … Wang\* · Ong\* · Yao\* · Liu\* | *Nano Lett.* 25 (2025) 12876 | 10.1021/acs.nanolett.5c02729 | 탄소 여섯 종 (Gr · MCMB · CB · SP · MWCNTs · KB) + Li 금속 · Li₆PS₅Cl (LPSCl) · Li₃YCl₆ (LYC) · NMC811 · NCA622 | 실험 주 + DFT (VASP · optPBE-vdW · CI-NEB) |

- **동기 (p.1–2)**: 탄소의 Li 수송은 지금까지 덩어리 (층간) 확산으로만 이해됐다. 표면 이동은 (i) 전지용 탄소가 부반응을 줄이려 면적이 작고 (ii) 액체 전해질의 SEI 가 표면을 덮어 관측이 안 돼 거의 연구되지 않았다. 고체 전지는 SEI 가 없어 관측 무대가 된다. 기술적으로는 Li | SE 사이 탄소 중간층 (ref 25 · 27 = Ag–C · ref 26 = 흑연 중간층 Ye & Li 2021) 이 "덩어리 리튬 흡수는 적고 수송은 빠른" 탄소를 요구하고, Li 금속 전위에서 열역학적으로 안정한 혼합 전도체 (MIEC) 가 필요하다.
- **질문**: 탄소 구조 · 면적에 따라 Li 의 화학 상태와 이동이 어떻게 다른가 → 표면 Li 가 빠르면 중간층 · MIEC 로 쓸 수 있는가.

## 3. 재료와 셀

### 3a. 탄소 여섯 종 (`Table S1` · p.2 · `txt_p2_six_carbons_bet`) [본문]
| 탄소 | BET (m² g⁻¹) | 입자 | 제품 / 공급사 | 2 번째 사이클 가역 용량 (10 mA g⁻¹ · 0–2.0 V) |
|---|---|---|---|---|
| 흑연 Gr | 2.0 | 5–10 µm | Lib-CMSG / MTI | ≈220 mAh g⁻¹ [판독 `Fig. S4` a] |
| MCMB | 2.2 | 1–50 µm | Lib-MCMB / MTI | [미확인] (그림에 없음) |
| 카본블랙 CB | 29.1 | 50–70 nm | Monarch-570 / LeroChem | [미확인] |
| Super P (SP) | 57.5 | 30–40 nm | Lib-SP / MTI | ≈125 [판독] |
| MWCNTs | 208.3 | 지름 10–20 nm · 길이 5–15 µm | C2150 / TCI | ≈83 [판독] |
| Ketjen black (KB) | 729.2 | ≈30 nm | EC-300J / Nouryon | ≈37 [판독] |

- BET: N₂ 흡착 · Anton Paar Quantachrome autosorbIQ · 80 °C 8 h 진공 탈기 (SI p.3 에 260 °C 6 h 라는 둘째 탈기 문장도 있다 — 어느 것이 실제인지 [미확인]). `Fig. S1`: KB 는 저압 흡착이 크고 0.45–0.9 상대압에 이력 고리 (미세 + 중간 기공) · Gr · MCMB 는 < 4.5 cm³ g⁻¹ [판독].
- p.2: "Their lithiated forms are labeled as Li-Gr, Li-MCMB, Li-SP, Li-MWCNTs, and Li-KB" — 여섯 탄소에 이름표 다섯 (Li-CB 빠짐 · §8 ⑩). 저자는 면적과 결정 구조가 둘 다 영향을 줄 수 있음을 인정하고 "면적이 전도도를, 결정 구조가 삽입 용량을 주로 정한다" 고 한다 (p.2) — 둘을 따로 바꾼 시료는 없다 (MWCNT 한 종으로 면적을 넓게 못 바꿔서라고 함).

### 3b. 리튬화 · 셀 (SI p.2 · p.4–5 · `txt_si_p2_prelithiation` · `txt_si_p4_symmetric_cell`) [본문]
| 항목 | 값 |
|---|---|
| 분말 리튬화 (분광 시료) | 탄소 10 mg cm⁻² 를 Li 박 4 mg cm⁻² 위에 ≈50 kPa 로 눌러 Ar 글러브박스에서 > 100 °C · 8 h → 긁어 모음 |
| 대칭셀 Li/C/LPSCl/C/Li | LPSCl 200 mg · Swagelok · Ti 전극 지름 1/2 inch · ≈30 MPa 예비 성형 → 탄소 4–5 mg 를 양쪽에 · ≈360 MPa → Li 두 장을 ≈30 MPa 로 붙임 → 시험 전 100 °C 3 h 가열 · 자연 냉각 (탄소를 완전히 리튬화) |
| 시험 압력 (운전 중 적층압) | **[미확인]** (본문 · SI 어디에도 없음) |
| CCD 시험 | 전류 단계마다 2 번 충방전 · "each current pause is applied for 30 min" · 0.1 → 50 mA cm⁻² (p.4) · LAND · EIS = BioLogic VMP300 · 0.01 Hz–7 MHz |
| 탄소 층 두께 | ≈60 µm (기본) · 전도도 산출에 ≈60 · 120 · 180 µm (`Fig. S11`) |
| 전지 NMC811/LPSCl/KB@MWCNTs/Li | LPSCl 200 MPa 펠릿 → 양극 (NMC811 : LPSCl : CNF = 60 : 40 : 3 · 손 혼합) 200 MPa → KB@MWCNTs 막을 반대쪽에 400 MPa → Li 박 · NMC811 ≈4.0 mg cm⁻² |
| 전지 NCA622/LYC/KB@MWCNTs/Li | 같은 방법 · LYC 전해질 · NCA622 ≈5.0 mg cm⁻² |
| KB@MWCNTs 막 | KB 70 mg + NMP 21 mL 팁 초음파 1 h → MWCNT 30 mg (NMP 4 mg/mL 분산) → Thinky 30 min → 감압 여과 → 250 °C 3 h → 떼어 냄 → 5 % H₂/Ar 800 °C 3 h · KB : MWCNTs = 7 : 3 · 1.5 mg cm⁻² · ≈11 µm (`Fig. S32` b [판독 11.13 µm]) |
| MCMB 음극 | MCMB : KB = 9 : 1 (질량) · 손 혼합 (SI p.2 = 30 min 갈기 · SI p.5 = 막자 20 min · 두 문장이 다름) · Li/KB/LPSCl/MCMB@KB · MCMB ≈10 mg cm⁻² · KB 를 살리려 Cu 위 얇은 Li (0.3 mAh "cm⁻¹" 표기 · cm⁻² 의 오타로 보임 [카드 해석]) 를 음극에 붙임 · 100 °C > 3 h 뒤 60 °C · MCMB@LPSCl 은 같은 비율 · Li 활성화만 없음 |

[카드 산술] 탄소 4–5 mg 를 1/2 inch (1.267 cm²) 에 ≈60 µm 로 펴면 겉보기 밀도 0.53–0.66 g cm⁻³ — KB 라면 기공이 큰 압분체다. 다만 같은 질량 · 같은 ≈60 µm 를 흑연에 적용하면 흑연 진밀도 (≈2.26 g cm⁻³ · 일반값 [카드 해석]) 대비 기공률 ≈70–77 % 가 되어 360 MPa 로 누른 흑연으로는 어색하다 → 탄소마다 실제 두께는 달랐을 것으로 보이며, 탄소별 두께 · 밀도는 [미확인].

### 3c. 분석 장비 (SI p.2–4) [본문]
| 측정 | 장비 · 조건 |
|---|---|
| 고체 NMR | Bruker 400 MHz (9.4 T) · 7Li 155.506 MHz · 1.6 mm Phoenix 탐침 · MAS 15 kHz (Li-KB · Li-Gr) · 5 kHz (Li-SP) · π/2 펄스 7Li 2.15 µs · T₁ = 포화 회복 · 273–343 K · 2D-EXSY 혼합 1–100 ms · 기준 1 M LiCl (D₂O) 0 ppm |
| SEM · 단면 | FEI Apreo (5 kV · 0.1 nA) · Ar 이온 단면 연마 JEOL IB-19520CCP (4 kV · ≈25 µm h⁻¹ · ±30° 흔듦) · Axia ChemiSEM · 공기 차단 용기 |
| cryo-STEM · EELS | 300 kV FEI Titan Krios G3 · Gatan BioContinuum 1067HD · K3 · 80 K · 전류 68–135 pA · 화소당 0.1 s · 저배율 ≈0.1 e Å⁻² · 고배율 ≈13 e Å⁻² |
| BET | Anton Paar Quantachrome autosorbIQ · N₂ |
| XRD | Bruker D2-Phaser · Cu Kα · 10–80° · 리튬화 시간 경과 XRD (탄소 10 mg cm⁻² / Li 50 µm · Kapton · 2 시간마다 10–30°) — 결과 그림은 SI 에 없음 [미확인] |
| Raman | Renishaw inVia · 532 nm · 10 % · ×50 · 100–2000 cm⁻¹ |
| XPS | Kratos AXIS Supra · 단색 Al Kα · 10⁻⁸ Torr · 글러브박스 직결 · Ar 클러스터 (10 keV · 1000 원자) 240 s 식각 · C 1s 284.6 eV · CasaXPS |

## 4. 화학 상태 — Li\* 는 무엇인가 (p.2–3 · `Fig. 1` · `Fig. S2`–`S5`)

| 측정 | Li-Gr | Li-SP | Li-KB | 근거 |
|---|---|---|---|---|
| 7Li MAS NMR (9.4 T · 155.506 MHz · 1 M LiCl 0 ppm) | 43 ppm 하나 (LiC₆) | 22.3 ppm 하나 | **6.5 · 1.3 ppm 둘** | [본문] p.2 · `Fig. 1` a · `txt_p2_nmr_shifts` |
| 변온 NMR (273–343 K) | — | — | 6.5 ppm: FWHM ≈1065 → ≈615 Hz · T₁ ≈0.83 → ≈0.26 s (빠른 운동) · 1.3 ppm: FWHM ≈1100–1160 Hz 거의 일정 · T₁ ≈1.30 → ≈0.95 s | [판독] `Fig. S3` b–d |
| 7Li–7Li 2D-EXSY (혼합 100 ms · 실온) | — | — | 두 봉우리 사이 교환 없음 → 서로 다른 두 Li 환경 | [본문] p.2 · `Fig. S3` e |
| Raman (532 nm · 10 %) | D · G 사라짐 · ≈900 cm⁻¹ C–C 고리 숨쉬기 · ≈1100 cm⁻¹ Li₂CO₃ C–O | D · G 약간 줄어듦 (≈900 cm⁻¹ 도 보임 [판독]) | **변화 없음** (MWCNTs 는 SP 보다 작은 변화) | [본문] p.2 · `Fig. 1` b · 덩어리 반응성 Gr > SP > MWCNTs > KB |
| XPS Li 1s (Al Kα · C 1s 284.6 eV 보정 · CasaXPS) | Li\* 없음 | Li\* 작음 | **Li\* 54.8 eV 가장 큼** | [본문] p.2 · `Fig. 1` c · Li 금속 53.8 eV 보다 높고 LiC₆ 보다 낮음 (LiC₆ 성분 ≈55.8 eV [판독]) |
| cryo-EELS Li K-edge (300 kV Titan Krios · 80 K) | 표면 · 덩어리 ≈57.5 eV | — | ≈56.2 eV · 표면 신호가 덩어리보다 훨씬 강함 | [본문] SI p.48 Note 1 · `Fig. S5` (그림의 점선 = ≈57.0 · ≈55.4 eV [판독] — Note 값과 ≈0.5–0.8 eV 차) · Li 금속 54.5 eV |

- 저자 해석 (p.2): Li\* = 금속과 LiC₆ 사이의 부분 전하 Li 로 "이전에 관측되지 않은" 표면 종 · 면적이 가장 크고 가역 삽입 용량이 가장 작은 KB 에 가장 많다.
- [카드 해석] XPS 맞춤은 Li-KB 에도 LiC₆ 성분을 Li\* 와 비슷한 크기로 넣는다 (`Fig. 1` c) — Raman 이 "덩어리 반응 없음" 이라 한 것과 어떻게 맞는지는 본문에 없다. 또 NMR 의 두 봉우리 중 어느 것이 XPS 의 Li\* 인지 직접 잇지 않았다 (6.5 ppm 이 움직이는 쪽이라는 것뿐).

## 5. DFT — 표면 대 덩어리 장벽 (p.3 · SI p.6–7 · `Fig. 2` a–c · `Fig. S6`–`S8` · `Table S2`)

### 5a. 설정 (SI p.6–7 · `txt_si_p6_dft_settings` · `txt_si_p7_slab_neb_setup`) ★ [본문]
| 항목 | 값 |
|---|---|
| 코드 | VASP · 입력 준비 · 후처리 = pymatgen |
| 범함수 | **optPBE-vdW** (vdW-DF 계열) — "알칼리 GIC 에너지 · 구조에 가장 알맞다" (ref 8 = Wang · Selbach · Grande 2014 RSC Adv.) |
| PAW | C_h (2s 2p) · Li_sv (1s 2s) |
| 차단 에너지 | **910 eV** (이완 · NEB 모두) |
| 퍼짐 | 2 차 Methfessel–Paxton σ = 0.01 eV |
| k | "density of the k-grid in the reciprocal space was at least 100/Å⁻³" (단위 표기가 모호 — 역공간 밀도인지 역원자 수인지 [미확인]) |
| 스핀 | 켬 |
| 수렴 | 이완: 전자 10⁻⁵ eV · 힘 0.02 eV/Å · NEB: 전자 10⁻⁵ eV · 힘 **0.05 eV/Å** |
| 덩어리 | MP LiC₆ (P6/mmm · mp-1001581 · hull 위 0.002 eV/atom) → 2 × 2 × 2 = Li₈C₄₈ → Li 하나 빼서 **Li₇C₄₈** (빈자리) |
| 판 | (001) · 진공 ≥ **20 Å** · 탄소 **4 층** · Li\* 하나를 맨 위 Li 층 Li 바로 위 3.69 Å (층간 거리) 에 둠 · na × nb × 4 = 1 × 2 · 1 × 3 · 2 × 2 · 2 × 3 · 2 × 4 · 3 × 3 → 'surface Li/C' 1/12 · 1/18 · 1/24 · 1/36 · 1/48 · 1/54 (2 × 2 × 4 = Li₁₃C₉₆) |
| 고정 원자층 · 쌍극자 보정 · 판 두께 수렴 | **[미확인]** (적혀 있지 않음) |
| 경로 | 경로 1: Li 자리 → Li 자리 (탄소 둘 위를 지남) · 중간 그림 7 장 / 경로 2: Li 자리 → 탄소 고리 중심 위 (C–C 결합 위를 지남) · 중간 그림 5 장 · 위에서 보면 덩어리 · 판에서 같은 경로 |
| 결함 모형 | 맨 위 탄소 하나 위 1.5 Å 에 O (카보닐 · Li₁₂C₉₆O) · 맨 위 탄소 하나 뺌 (빈자리 · Li₁₂C₉₅) · `Fig. S6` |

### 5b. 결과 [본문 · 판독]
| 모형 | 경로 1 | 경로 2 | 출처 |
|---|---|---|---|
| 덩어리 Li₇C₄₈ (빈자리) | ≈0.453 (봉우리가 1.6–2.8 Å 에 걸친 평평한 고원) | ≈0.436 · **끝점이 ≈0.21 eV 높다** (고리 중심 위가 준안정 자리) | 본문 "0.436–0.453 eV" · `Fig. 2` b [판독] |
| 판 Li₁₃C₉₆ (1/24) | ≈0.226 (평평한 고원) | ≈0.222 · 끝점 ≈0.025 | 본문 "0.222–0.226" · `Fig. 2` b |
| 1/54 · 1/48 · 1/36 | ≈0.249 · ≈0.250 · ≈0.243 | ≈0.247 · ≈0.235 · ≈0.240 | `Fig. 2` c [판독] |
| 1/18 · 1/12 | ≈0.165 · ≈0.160 | ≈0.149 · ≈0.149 | 본문 1/12 "0.149–0.160" · `Fig. 2` c |
| 빈자리 판 (Li 하나가 빈자리에 갇힘) | 세 경로 **270 · 331 · 268 meV** (그림 안 글자) | — | SI p.49 · `Fig. S8` |

- 비: 1/24 표면 ÷ 덩어리 ≈ 0.50 ("almost half" · p.3) · 1/12 최저 ÷ 덩어리 최고 = 0.149 / 0.453 = 0.33 ("approximately one-third" · p.2) [카드 산술].
- 결합 에너지 (`Table S2` · eV · 정의 · 부호 · 기준 [미확인]): 깨끗한 LiC₆ (Li₁₂C₉₆) 자리 1 · 2 = 0.856 · 0.821 · 카보닐 (Li₁₂C₉₆O) 3.187 · 3.163 · 3.160 · 3.177 · 빈자리 (Li₁₂C₉₅) 2.971 · 3.152 · 1.993 · 1.734 → 저자: 결함 근처가 3–4 배 세게 (≈3 eV) Li 를 잡아 가둔다 → **사전 리튬화가 필요한 이유** (SI p.49 · `txt_si_p49_defect_barriers`).
- `Fig. S8` [판독]: 경로 1 · 2 는 비대칭 — 그림 봉우리는 ≈205 · ≈268 meV 이고 끝점이 출발점보다 ≈62–65 meV 낮다 → 라벨 270 · 331 = 봉우리 + 끝점 낮아짐 = **낮은 쪽 (끝점) 에서 잰 되돌아오는 장벽**. 경로 3 은 대칭 (268 · 끝 0).
- 저자 결론 (p.3): 결함이 있어도 표면 확산이 덩어리보다 훨씬 쉽다 · 1/12 장벽이 LGPS 활성화 에너지 0.21–0.24 eV (ref 38 · 39) 보다 낮다.

## 6. 전도도 — DC 법 (p.3 · SI p.5–6 · `Fig. 2` d–e · `Fig. S9`–`S11` · `Table S3`)

### 6a. 방법 (SI p.5–6 · `txt_si_p5_dc_method_rationale` · `eq_si_p6_dc_conductivity_1_5`) ★
- EIS (전자 차단층 사이 MIEC · 저주파 한계) 는 반도체 이하 전자 전도도에서만 쓸 수 있고 리튬화 탄소는 너무 전자 전도가 커서 안 된다 → EIS 차이가 없었는데 (`Fig. S9` d) CCD 시험의 과전압은 크게 달랐다 → DC 법.
- 전제 셋 (SI p.5): ① CCD 아래 전류에서는 Li 가 C | SE 가 아니라 Li | C 에 쌓인다 (단면 SEM · `Fig. 3` · `Fig. S20`–`S26`) → Li 이온이 탄소 층을 지난다 ② 정전류에서 안정된 전압을 쓴다 (전류 단계 30 min · ⚠ Li-Gr 은 30 min 끝까지 오르는 중이라 이 전제가 깨진다 · §8 ⑯) ③ 두께를 바꿔 두께와 상관없는 계면 저항을 뺀다.
- 식 (SI p.6): R₀ = 2R_i + R_e + 2R_c (식 1 · 전자 저항 무시) · R_c = t / (σ_c S) (식 3) → **σ_c = 2 / (S · dR₀/dt)** (식 5) · t ≈60–180 µm · "계면 SEI 저항을 빼지 않으면 표면 Li⁺ 이동도를 크게 낮춰 잡는다" · 탄소의 덩어리 Li 농도는 Li 전위에서 변하지 않지만 큰 전류에서는 표면 Li\* 농도가 변할 수 있다 (SI p.6).

### 6b. 결과
| T (°C) | Li-KB | Li-SP | Li-Gr | 출처 |
|---|---|---|---|---|
| 25 | **18.1** | 1.2 | 4.3 × 10⁻² | `Table S3` (mS cm⁻¹) [본문] |
| 40 | 25.8 | 1.6 | 5.7 × 10⁻² | |
| 60 | 41.1 | 2.6 | 6.7 × 10⁻² | |
| 80 | 53.2 | 3.2 | 1.1 × 10⁻¹ | |
| 100 | 69.6 | 3.6 | 1.6 × 10⁻¹ | |
| Ea (원문) | **0.17 eV** | — | — | p.3 |
| Ea (같은 표 · ln σ 대 1/T) | 0.173 (r² 0.992) | 0.147 (0.965) | 0.165 (0.963) | [카드 산술] |
| Ea (ln σT 대 1/T) | 0.201 | 0.175 | 0.193 | [카드 산술] |

- 기울기 원자료 (`Fig. S11` · 25 °C · 그림 안 맞춤식 · x = 두께 ÷ 60 µm): KB **y = 0.5x + 90.43** (점 90.94 · 91.42 · 91.94 Ω) · SP 7.6x + 88.03 · Gr 212.16x + 92.25 · 다른 온도의 KB 기울기 0.35 · 0.22 · 0.17 · 0.13 Ω [판독 · 그림 글자].
- 표 재현 [카드 산술]: σ_c = 2 × 0.006 cm / (S × 기울기). S = 1/2 inch 원 (1.267 cm²) 이면 KB 18.9 · SP 1.25 · Gr 0.0446 mS cm⁻¹ (표보다 4.7 % 큼) · S = 1.327 cm² (지름 13 mm 원) 이면 15 점이 모두 `Table S3` 와 맞는다 (KB 18.08 · 25.83 · 41.09 · 53.18 · 69.54) → 표는 Ø 13 mm 면적으로 셈한 것으로 보인다 (방법의 1/2 inch 와 다름 · §8 ⑨).
- KB 층 하나의 60 µm 이온 저항 = 0.25 Ω · 셀 R₀ ≈91 Ω 의 0.55 % (2 × 0.25 / 91) · Gr 은 같은 두께에 ≈106 Ω [카드 산술]. 25 °C 절편 90.43 Ω − LPSCl 펠릿 ≈84 Ω [판독 `Fig. S10` d] → 2R_i ≈6 Ω [카드 산술].
- 비 [카드 산술]: Li-KB ÷ Li-SP = 15.1 · 16.1 · 15.8 · 16.6 · 19.3 (25–100 °C) — 본문 "10×" · Li-KB ÷ Li-Gr = 421 · 453 · 613 · 484 · 435 — 본문 "almost 10³×".
- `Fig. 2` e: 25 °C 에서 Li-KB ≈1.8 × 10⁻² S cm⁻¹ 가 LGPS (≈1.2 × 10⁻²) · Li₇P₃S₁₁ 등보다 위에 그려짐 [판독] — 저자 "가장 높다" (p.3). 고체전해질은 순수 이온 전도체 · Li-KB 는 MIEC 유효값이라 같은 축에 두는 것 자체가 다른 양의 비교다 [카드 해석].

## 7. 중간층 · 전지 (p.4–6 · `Fig. 3`–`5` · `Fig. S12`–`S36` · `Table S4`)

### 7a. CCD (Li/C/LPSCl/C/Li · 단계마다 2 사이클 · `Fig. 3` a · `Fig. S12`–`S17`)
| 탄소 | 25 °C | 40 | 60 | 80 | 100 (mA cm⁻²) |
|---|---|---|---|---|---|
| KB | **2.4** | 3.2 | 8.0 | 16.0 | **32.0** |
| MWCNTs | 1.6 | 2.4 | 4.8 | 8 | 13 |
| SP | 1.6 | 2.4 | 4.8 | 8.0 | 8.0 |
| CB | 0.8 | 1.3 | 3.2 | 4.8 | 8.0 |
| MCMB | 0.5 | 0.6 | 1.3 | 1.6 | 1.6 |
| Gr | 0.5 | 0.6 | 0.8 | 0.8 | 0.8 |
KB 2.4 · 32.0 [본문 p.4] (⚠ `Fig. 3` a 의 25 °C 별표는 ≈1.6 [판독] — 1.6 이면 MWCNTs · SP 와 같다 · §8 ⑰) · 나머지는 각 그림 f 막대 [판독]. 같은 온도에서 면적과 CCD 가 양의 상관 (p.4). `Table S4` · `Fig. S18`: KB 32.0 mA cm⁻² (100 °C) 를 문헌 13 편과 비교 — Ag/C (SI ref 23 = Lee 2020 · 본문 ref 25) LPSCl 13.6 mA cm⁻² 포함 · 비교 문헌의 온도 · 용량 조건은 표에 없음.

### 7b. 장기 · 형태
- 60 °C · 1.0 mA cm⁻²: KB · SP 중간층 1000 h 단락 없음 · Gr 은 0.4 mA cm⁻² 에서 16 h 뒤 단락 (p.4 · `Fig. 3` b — 그림 캡션에 온도 없음) · KB 셀 EIS 1000 h 동안 거의 그대로 (`Fig. S19` · 절편 ≈16 → ≈20 Ω [판독]).
- 단면 SEM (40 °C · Ar 이온 연마 4 kV · `Fig. 3` c–k · `Fig. S20`–`S26`): Gr (0.2 mA cm⁻² · 2 mAh cm⁻²) 은 LPSCl | Gr 사이에 Li 가 조금 쌓임 → 수지상 시작점 · SP · KB (1.0 mA cm⁻² · 5 mAh cm⁻²) 는 모든 Li 가 중간층 아래 (C | Li) 에 치밀하게 · 두 쪽 Li 두께 차 ≈50 µm = 5 mAh cm⁻² 의 기대값 (p.4) · 판독 두께 차 Gr 19 · SP 50 · KB 50 µm [판독 `Fig. S21`–`S26`].
- 벗김 쪽 (Note 3 · SI p.50): Gr | Li 에 빈 곳 (void) · SP · KB 는 5 mAh cm⁻² 뒤에도 없음 → 큰 면적이 접촉을 넓히고 빠른 이온 수송이 계면으로 Li 를 빨리 보낸다 (저자 설명).
- CCD 위 (`Fig. S27`–`S31` · 40 °C · SP 6 · KB 10 mA cm⁻²): Li 가 SE | 중간층 사이에 수지상으로 쌓임 → 저자 규칙: "중간층을 지나는 수송 저항이 (탄소 위 대 Li 위) 핵생성 에너지 차보다 커지면 Li 는 SE | 중간층에 쌓인다" (p.6).

### 7c. KB@MWCNTs 막 · 전지 (p.6 · `Fig. 4` · `Fig. S32`–`S34`)
- 막 CCD 8.0 mA cm⁻² (60 °C) = 순수 KB 와 같음 → MWCNT 는 기계적 일체성만 (p.6). [카드 산술] 막 겉보기 밀도 1.5 mg cm⁻² ÷ 11 µm = 1.36 g cm⁻³ — 순수 KB 압분체 (≈0.53–0.66) 보다 두 배 넘게 치밀하고 ≈5 배 얇은데 CCD 가 같다.
- NMC811 | LPSCl | KB@MWCNTs | Li (60 °C · 200 mA g⁻¹ · 2.7–4.1 V [판독]): 300 사이클 ≈85 % (p.6) · 첫 방전 ≈118 · 50 번째 ≈130 · 300 번째 ≈90 mAh g⁻¹ [판독 `Fig. 4` a–b] · 중간층 없는 셀은 100 mA g⁻¹ 첫 충전에서 단락 · 20 mA g⁻¹ 에서도 21 번째에 단락 (`Fig. S33`).
- NCA622 | LYC | KB@MWCNTs | Li (60 °C · 200 mA g⁻¹): 50 사이클 단락 없음 · 첫 방전 ≈135 → 50 번째 ≈82 mAh g⁻¹ [판독 `Fig. 4` c] · 대조 셀은 50 mA g⁻¹ 에서 5 번째에 단락. Li/KB/LYC/KB/Li 0.2 mA cm⁻² · 60 °C > 1000 h (진폭 ≈±0.08 → ≈±0.32 V 로 서서히 큼 [판독 `Fig. S34`]).

### 7d. MCMB + 리튬화 KB (p.6 · `Fig. 5` · `Fig. S35` · `Fig. S36`)
- 60 °C · 37–1110 mA g⁻¹: MCMB@KB 가 MCMB · MCMB@LPSCl 보다 율속이 높음 · 1110 mA g⁻¹ 에서 ≈35 mAh g⁻¹ (나머지 둘 ≈0) [판독 `Fig. 5` a].
- 74 mA g⁻¹ 300 사이클: MCMB@KB ≈85 % · 평균 CE > 99.6 % (p.6) · MCMB 87 번째 · MCMB@LPSCl 212 번째에 단락 · MCMB@LPSCl 의 CE 가 더 낮음 (`Fig. 5` d).
- 사전 리튬화 (`Fig. S36` · Note 2): 첫 CE 48.9 → **86.8 %** · 용량 · CE 모두 나아짐 → 결함 (≈3 eV 결합) 이 가두는 Li 를 채우고 표면 전도에 필요한 Li 농도를 준다 (p.6 · SI p.49).

### 7e. 저자의 기전 — 고리마다 잰 것과 추론한 것
| 고리 | 원문의 말 | 잰 것 | 추론 · 빈 곳 |
|---|---|---|---|
| ① 고면적 · 저결정 탄소는 덩어리로 Li 를 덜 받는다 | p.2 | Raman 무변화 (KB) · 가역 용량 ≈37 ↔ 220 mAh g⁻¹ (KB ↔ Gr · `Fig. S4` a) | 면적과 결정성을 따로 바꾸지 않음 |
| ② 그 대신 표면에 부분 전하 Li\* 가 생긴다 | p.2 · Note 1 | XPS 54.8 eV · EELS 56.2 eV · NMR 6.5 ppm (움직임) | 세 신호가 같은 종인지 잇지 않음 (§4) · 표면 Li 양 없음 |
| ③ 표면 Li\* 는 장벽이 낮다 | p.3 | CI-NEB (완전 LiC₆ 판 · Li 하나) | KB 표면과 다른 모형 · 덮임 의존은 셀 크기와 섞임 (§8 ③) |
| ④ 그래서 층의 이온 전도도가 높다 | p.3 | DC 두께 기울기 (KB 0.5 Ω / 60 µm) | 절대값 감도 약함 (§8 ②) · Ea 는 층간 길 (0.44 eV) 과는 갈리나 탄소끼리는 구분 안 됨 (§8 ①) |
| ⑤ 높은 전도도가 Li 를 C \| Li 에 쌓게 하고 CCD 를 올린다 | p.4–6 | 단면 SEM (CCD 아래 · 위) · CCD 대 온도 · 탄소 | 정성 · 셀 수 [미확인] · 핵생성 에너지 차는 재지 않음 |
| ⑥ 결함이 Li 를 가두므로 사전 리튬화가 필요하다 | SI p.49 | 첫 CE 48.9 → 86.8 % · DFT 결합 ≈3 eV | 결함 밀도 측정 없음 |

## 8. 원문 문제 (본문 ↔ 그림 ↔ SI ↔ 표)

| # | 문제 | 근거 · 위치 | 표지 |
|---|---|---|---|
| ① | **Ea 0.17 eV 하나로는 KB 고유의 길을 가려내지 못한다** — 같은 `Table S3` 에서 Li-Gr 0.165 · Li-SP 0.147 eV 가 나온다 (KB 0.173). 층간 길 (0.44 eV) 은 배제하는 쪽이라 표면 길 가설과는 맞지만, 어느 덮임의 장벽과 맞춘 것인지 적지 않았고 σ 자체의 감도가 낮다 (②) | p.3 · `Table S3` · `Fig. 2` d | [카드 산술] |
| ② | **KB 전도도의 감도** — 두께 60 → 180 µm 에 R₀ 90.94 → 91.94 Ω (차 1.00 Ω · 1.1 %) · 맞춤 기울기 0.5 (한 자리 유효숫자) · 80 °C 세 점은 직선에서 벗어남 (13.44 · 13.70 · 13.78 Ω). 기울기 0.45–0.55 이면 σ 는 16.4–20.1 mS cm⁻¹ (S 1.327 cm²). 이 폭은 기울기의 반올림만 본 것이다: 점마다의 R₀ 도 전류 셋 · 1 mV 단위 전압의 기울기라 (`Fig. S10` a) 표준 오차가 25 °C ≈ ±2.5 Ω [카드 산술] 로 두께 신호 (1.00 Ω) 보다 크다. 두께마다 셀 하나인지 · 오차 막대 · 반복 수 [미확인] | `Fig. S11` a | [판독 · 카드 산술] |
| ③ | **덮임 의존 = 셀 크기 효과일 수 있음** — 장벽이 1/24 (2 × 2) 와 1/18 (1 × 3) 사이에서 계단처럼 ≈0.06–0.07 eV 떨어지고, 1/18 · 1/12 는 둘 다 na = 1 판 (Li\* 와 그 주기 상이 a 방향으로 단위칸 하나마다 줄지음). 1/54 → 1/24 구간은 거의 평평하고 1/48 의 경로 2 가 1/36 보다 낮아 단조도 아니다. 셀 크기 수렴 시험 · 상 간 거리 · 고정층이 없다 | `Fig. 2` c · SI p.7 | [판독 · 카드 해석] |
| ④ | 'surface Li/C' 는 판 맨 위 탄소 수 당 Li\* 하나라는 셀 이름 — KB 의 실제 표면 Li 양 (XPS · NMR) 과 연결하지 않음 | SI p.7 | [카드 해석] |
| ⑤ | (원문 문제 아님) 덩어리 경로 2 의 끝점 (빈 고리 중심) 은 ≈0.21 eV 위의 준안정 자리다. 출발 자리와 이웃 빈자리에서 같은 거리에 있어 나머지 반은 앞 반의 거울상이므로, 자리 → 고리 중심 → 이웃 자리 전체 장벽도 0.436 eV 다 — 그림에는 반만 그려져 있다 | `Fig. 2` b | [판독 · 카드 해석] |
| ⑥ | 결함 판 장벽 라벨 270 · 331 은 낮은 끝점에서 잰 장벽 (그림 봉우리 ≈205 · ≈268) — 두 방향 중 큰 쪽인데 방향을 밝히지 않음 · Note 2 의 "덩어리보다 100–160 meV 낮고 깨끗한 면보다 30–90 meV 높다" 는 덩어리 0.436 과 낮은 덮임 ≈0.240 eV 를 기준으로 하면 재현된다 — 기준 덮임을 밝히지 않은 것이 문제 (빈자리 판은 Li₁₂C₉₅ = 2 × 2 × 4 · `Table S2`) | SI p.49 · `Fig. S8` | [판독 · 카드 산술] |
| ⑦ | `Table S2` 결합 에너지의 정의 · 부호 · 기준 (Li 원자 · Li 금속 · 무엇을 뺐나) 이 없다 · 식 Li₁₂C₉₆ 은 Li\* 를 뺀 판 이름 · 카보닐 O 는 손으로 1.5 Å 에 둠 | SI p.45 · p.49 | [카드 해석] |
| ⑧ | 18.1 mS cm⁻¹ 를 고체전해질 (순수 이온) 과 한 그림 · 한 문장으로 견줌 — MIEC 유효값 (다공 압분체 · 기하 면적) 과 덩어리 이온 전도도는 다른 양 | p.1 · p.3 · `Fig. 2` e | [카드 해석] |
| ⑨ | `Table S3` 는 S = 1.327 cm² (Ø 13 mm) 로 맞고, 방법은 1/2 inch (1.267 cm²) 셀이라 함 — 4.7 % 차 | SI p.4 · p.46 · `Fig. S11` | [카드 산술] |
| ⑩ | 이름 · 표기: 여섯 탄소에 리튬화 이름표 다섯 (Li-CB 빠짐 · p.2) · 저자 기여에 저자 명단에 없는 'N.S.' · 'C.S.' (p.7 · `txt_p7_author_contributions`) · 'Li-G' ↔ 'Gr' (`Table S3`) · `Fig. S9`–`S11` 캡션은 25 · 40 · 60 · 100 °C 인데 그림엔 80 °C 도 있음 · `Fig. S12` b · `S16` b 축 'mA cm⁻¹' · `Fig. S32` 오른쪽 축 이름 'Columbic efficiency' (실제 전류 밀도) · 캡션 'KN@MWCNTs' · `Fig. S33` 캡션 NCA622 ↔ 그림 'NCA' · SI p.5 '0.3 mAh cm⁻¹' · `Fig. S9` d 캡션 'high frequency' 인데 강조는 저주파 꼬리 | 위치 각각 | [본문 · 판독] |
| ⑪ | `Table S4` 가 CCD 에 mA cm⁻² 와 mAh cm⁻² (6 개: 4.0 · 5.5 · 6.5 · 12.05 · 21.65 · 100) 를 섞고 `Fig. S18` 은 그 둘을 한 축에 그림 · KB 32.0 은 100 °C 값이고 비교 문헌의 온도는 표에 없음 | SI p.25 · p.47 | [본문 · 카드 해석] |
| ⑫ | 두 '≈85 % (300 사이클)' 의 기준 사이클이 없음 — NMC811 전지는 첫 방전 ≈118 · 2–5 번째 골 ≈105 · 최고 ≈130 · 300 번째 ≈90 → 85 % 는 2–5 번째 골 (≈105) 을 기준으로 할 때만 재현되고, 첫 방전 기준 76 % · 최고 기준 69 % · MCMB@KB 는 초기 (≈5 번째) ≈265 → ≈198 (≈75 %) · 85 % 가 나오는 기준은 그림에서 못 찾음 | p.6 · `Fig. 4` a · `Fig. 5` c | [판독 · 카드 산술] |
| ⑬ | MCMB 음극 준비 서술의 작은 차이 — 본문은 KB 를 넣지 않은 MCMB 도 Li 금속에 눌렀다고 읽히나 SI 는 Li 활성화를 MCMB@KB 에만 했다고 함 · 섞는 시간 30 min 넘게 (SI p.2) ↔ 20 min (SI p.5) · 셀 적층 표기 (MCMB/LPSCl/KB/Li ↔ Li/KB/LPSCl/MCMB@KB) 는 앞뒤 순서만 다르고 같다 | p.6 · SI p.2 · p.5 | [본문] |
| ⑭ | 운전 중 적층압 · 셀 수 · 재현성 · 탄소별 실제 두께 없음 (§3b 산술: 같은 질량 · 같은 60 µm 이면 흑연이 ≈70–77 % 기공) | SI p.4 | [미확인 · 카드 산술] |
| ⑮ | `Fig. S5` 점선 (≈57.0 · ≈55.4 eV) ↔ Note 1 (57.5 · 56.2 eV) — 그림의 표시가 Note 의 흡수 에너지와 ≈0.5–0.8 eV 다름 (점선이 시작점인지 봉우리인지 밝히지 않음) | SI p.12 · p.48 | [판독] |
| ⑯ | **Li-Gr 의 전압이 안정되지 않음** — SI p.5 는 '안정된 뒤의 전압' 을 썼다고 하나 `Fig. S9` c 의 Li-Gr 은 30 min 단계 끝까지 S 자로 오른다 (25 °C · 0.5 mA: ≈28 → ≈131 mV). Gr 의 σ 와 '거의 10³ 배' 는 정상 상태 값이 아닐 수 있다 | SI p.5 · p.16 | [판독 · 카드 해석] |
| ⑰ | KB 의 25 °C CCD — 본문 p.4 · `Fig. S12` e,f 는 2.4, `Fig. 3` a 의 별표는 ≈1.6 mA cm⁻². 1.6 이면 MWCNTs · SP 와 같다 | p.4 · `Fig. 3` a · SI p.19 | [판독] |

## 9. 저자의 넓은 말과 실제 자료
| 저자의 말 | 실제 자료 | 판정 |
|---|---|---|
| "Li-KB 가 실온에서 가장 높은 이온 전도도" (p.1 · p.3) | MIEC 유효값 (§8 ⑧) · 두께 의존 1 Ω 위 (§8 ②) | 과장 — '측정법이 다른 유효값' 으로만 인용 |
| "Ea 0.17 eV 가 CI-NEB 와 잘 맞는다" (p.3) | Gr · SP 도 0.15–0.17 (§8 ①) | 층간 길 (0.44 eV) 과는 갈림 · KB 고유의 증거는 아님 |
| "표면 Li/C 가 커질수록 장벽이 낮아진다" (p.3) | 한 계단 · na = 1 과 겹침 (§8 ③) | 셀 크기 효과와 분리 안 됨 |
| "면적이 전도도 · CCD 를 지배한다" (p.2 · p.4) | 여섯 탄소의 결정성 · 덩어리 용량 · 입자 모양이 함께 바뀜 (§3a) | 상관은 있음 · 원인 분리 없음 |
| "결함이 있어도 표면이 덩어리보다 쉽다" (p.3 · SI p.49) | 빈자리 판 0.27–0.33 eV < 덩어리 0.44–0.45 eV | 채움 (단 결함 하나 · 판 하나) |
| "중간층 기능은 전해질과 무관" (p.6) | LPSCl · LYC 두 가지 | 두 사례 |

## 10. 고른 의도 대조 (1저자 메모 12-24: "Ag–C 관련된 내용 · 해당 브랜치 보면 알 듯")
1저자 말은 'Ag–C 관련' 한 줄이다. 아래 다섯은 정본 가지의 Ag–C 카드 (`kang2026_stress_regulated…` · `lee2020_…` · `park2025_…` · `xie2024_…`) 를 보고 이 카드가 세운 **추정 의도**다.

| 의도 (추정) | 판정 | 원문 위치 · 값 |
|---|---|---|
| ① Ag 없는 탄소에서 Li 가 표면으로 빠르게 지나간다는 실험 근거 | **일부** | 세 탄소의 순서 (KB > SP > Gr · 15–19 배 · 4–6 × 10² 배) 는 `Fig. S11` 기울기로 받쳐짐 · KB 절대값은 감도가 약함 (§8 ②) · 분광 (NMR · XPS · EELS) 이 표면 Li 종을 보임 (§4) |
| ② 표면 Li 이동 DFT 의 설정과 덮임별 장벽 (재현용) | **채움 (설정) · 일부 (해석)** | 설정 전부 §5a (고정층 · 쌍극자 · k 단위만 [미확인]) · 장벽 §5b · 덮임 의존은 셀 크기와 분리 안 됨 (§8 ③) |
| ③ 활성화 에너지로 표면 길과 덩어리 길을 가를 수 있나 | **일부** | 층간 길 (0.44 eV) 과는 갈리나 탄소끼리는 못 가름 (Gr 0.165 · SP 0.147 · KB 0.173 eV · §8 ①) |
| ④ Ag–C 층과 직접 비교 | **없음** | Ag 를 넣은 시료 없음 · `Table S4` 에 Ag/C 13.6 mA cm⁻² (Lee 2020 · 조건 다름) 만 · 본문 ref 25 · 27 (Ag–C) · 26 (흑연 중간층) 을 '탄소 중간층' 계열로 언급 (p.1) |
| ⑤ 탄소 종류 · 면적이 Li 석출 자리 (C \| Li 대 C \| SE) 를 정하는 조건 | **채움 (정성)** | CCD 아래 = C \| Li · CCD 위 = SE \| C (SP 6 · KB 10 mA cm⁻² · 40 °C) · 저자 규칙 "수송 저항 > 핵생성 에너지 차" (p.4–6 · `Fig. S27`–`S31`) · 면적 큰 탄소가 벗김 쪽 빈 곳을 막음 (Note 3) |

⇒ **의도 대조 결과: 일부** — DFT 설정 · 석출 자리 조건은 채움 · 표면 수송의 실험 근거는 순서까지만 단단함 · Ea 는 '층간 길이 아님' 까지만 말해 주고 덮임 의존은 조건을 붙여야 함 · Ag 와의 직접 비교는 없음.

## 10b. 관련 카드와 나란히 (litdb 정본 카드의 값 · [다른 카드])
| 카드 | 탄소 층 | 이 논문과 닿는 값 |
|---|---|---|
| `lee2020_silver_carbon_composite_anode_all_solid_state_li_metal` | Ag–C (Ag NP + 카본블랙) | 이 논문 `Table S4` 의 'Ag/C · LPSCl · 13.6 mA cm⁻²' 의 출처 (조건은 그 카드) |
| `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` | Bi–C (Li₃Bi + LiC₆) | LiC₆ 표면 NEB ≈0.28–0.29 eV [판독 · 그 카드] ↔ 이 논문 1/24 0.222–0.226 · 1/54 ≈0.25 eV — 범함수 · 셀이 달라 순서만 견줄 것 |
| `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` | Ag:C = 1:3 | GITT 확산 계수 (층 전체의 화학 확산) — 이 논문의 DC 이온 전도도와 다른 양 |
| `kang2026_stress_regulated_li_plating_ag_c_cnf_hybrid_anode` | Ag–C + CNF | 탄소 섬유 층 위에 Li 가 쌓이는 자리 · 압력 — 이 논문은 압력을 바꾸지 않음 |

## 11. Figure set
| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | a 7Li NMR (Li-Gr 43 · Li-SP 22.3 · Li-KB 6.5 / 1.3 ppm) · b Raman (Gr 은 D · G 소멸 · KB 무변화) · c Li 1s XPS (Li\* 54.8 eV 성분 · Li 금속 53.8 점선) | 리튬화 탄소의 덩어리 / 표면 상태 판별 3 종 세트 |
| 2 | a 덩어리 Li₈C₄₈ · 판 Li₁₃C₉₆ · 경로 1 · 2 · b NEB 곡선 (덩어리 ≈0.45 · 표면 ≈0.22 eV · 덩어리 경로 2 끝점 ≈0.21) · c 덮임별 장벽 (1/24 → 1/18 계단) · d DC σ 아레니우스 (세 탄소 기울기 비슷) · e 고체전해질과 비교 | NEB 경로 정의 · 덮임 이름 · 셀 크기 효과의 예 (§8 ③) |
| 3 | a 탄소 여섯 CCD 대 온도 · b 1000 h 순환 (KB · SP 1 mA cm⁻² · Gr 0.4) · c–k 단면 SEM (Gr: SE \| Gr 에 Li · SP · KB: C \| Li 아래 치밀한 Li) | 석출 자리 판별 · CCD 대 면적 |
| 4 | a–b NMC811 \| LPSCl \| KB@MWCNTs \| Li 300 사이클 · c–d NCA622 \| LYC \| … 50 사이클 | 유지율 기준 사이클이 없는 보고의 예 (§8 ⑫) |
| 5 | a–b MCMB@KB 율속 · c–d 300 사이클 · CE (MCMB 87 · MCMB@LPSCl 212 번째 단락) | 혼합 전도체로 고체전해질 대신 |
| S1 | 여섯 탄소 N₂ 등온선 · SEM | 면적 출처 |
| S2 · S3 | 변온 7Li NMR · Li-KB 선 모양 분해 · 화학 이동 · FWHM · T₁ · 2D-EXSY | 움직이는 Li 판별 (6.5 ppm) |
| S4 | a 2 번째 충방전 (10 mA g⁻¹) · b Li-KB · Li-Gr 사진 · c XPS 전체 스펙트럼 | 덩어리 용량 순서 |
| S5 | cryo-EELS Li K-edge (진공 · 표면 · 덩어리) | 표면 Li 종 |
| S6 · S7 | 카보닐 · 빈자리 판 구조 · 결합 자리 | 결함 모형 꼴 |
| S8 | 빈자리 판 세 경로 NEB (270 · 331 · 268 meV 라벨) | 라벨 = 되돌아오는 장벽 (§8 ⑥) |
| S9 | 전류 셋 (30 min 씩) 에서 전압 대 시간 (25–100 °C) · Gr 은 끝까지 오름 · d EIS (세 탄소 거의 같음) | DC 법을 쓴 까닭 |
| S10 | 세 탄소 R₀ (KB 25 °C 90.95 Ω …) · d LPSCl 펠릿 저항 | 절편 · 전해질 몫 |
| S11 | 두께별 R₀ 와 맞춤식 (KB 0.5x + 90.43 …) | σ 산출의 원자료 · 감도 (§8 ②) |
| S12–S17 | 탄소별 CCD 시험 (25–100 °C) · f 막대 | §7a 표 |
| S18 · Table S4 | CCD 문헌 비교 (KB 32 · Ag/C 13.6 …) | 단위 섞임 (§8 ⑪) |
| S19 | KB 셀 1000 h EIS | 계면 안정 |
| S20–S26 | 40 °C 도금 · 벗김 전압 · 단면 SEM · EDX (Gr · SP · KB) | 석출 자리 · 빈 곳 |
| S27–S31 | CCD 위 (SP 6 · KB 10 mA cm⁻²) 전압 · 단면 | SE \| C 석출 조건 |
| S32 | KB@MWCNTs 막 사진 · 단면 (≈11 µm) · CCD 8.0 (60 °C) | 자립막 |
| S33 · S34 | 중간층 없는 전지 단락 · Li/KB/LYC/KB/Li 1000 h | 대조 |
| S35 · S36 | MCMB · MCMB@LPSCl 율속 곡선 · 사전 리튬화 유무 (첫 CE 48.9 ↔ 86.8 %) | 사전 리튬화 효과 |
| Table S1 | 탄소 여섯 면적 · 입자 · 제품 | §3a |
| Table S2 | 결함별 결합 에너지 | §5b |
| Table S3 | 세 탄소 σ (25–100 °C) | §6b |

근거 문단 크롭 (위에서 따로 부르지 않은 것 포함): `txt_p2_six_carbons_bet` · `txt_p2_nmr_shifts` · `txt_p2_raman_xps_li_star` · `txt_p3_cineb_barriers` · `txt_p3_dc_conductivity_ea` · `txt_p4_ccd_surface_area` · `txt_p4_cycling_sem` · `txt_p5_p6_beyond_ccd_rule` · `txt_p6_kb_mwcnt_fullcell` · `txt_p6_mcmb_kb_mixed_conductor` · `txt_p6_design_rules` · `txt_p7_author_contributions` · `txt_si_p2_prelithiation` · `txt_si_p4_symmetric_cell` · `txt_si_p5_dc_method_rationale` · `txt_si_p6_dft_settings` · `txt_si_p7_slab_neb_setup` · `txt_si_p48_eels_note` · `txt_si_p49_defect_barriers` · `txt_si_p49_prelithiation_ice` · 식 `eq_si_p6_dc_conductivity_1_5`.

## 12. 우리 연구에 쓸 점

### 12a. DFT / MLIP (탄소 면 위 Li 이동을 계산할 때)
- **설정 본보기** (§5a): optPBE-vdW · 910 eV · 4 층 판 · 진공 20 Å · Li\* 하나 · 경로 둘 (자리 → 자리 · 자리 → 고리 중심) · 중간 그림 7 · 5 장 · NEB 힘 0.05 eV/Å. 적지 않은 것 (고정층 · 쌍극자 · k 단위) 은 재현할 때 우리가 정해 밝혀야 한다.
- **덮임 이름에 셀 크기를 같이 적는다** — 이 논문의 1/24 → 1/18 계단은 na = 1 로 줄어드는 자리와 겹친다 (§8 ③). 덮임 효과를 주장하려면 같은 덮임을 다른 셀 모양 (예: 1 × 2 와 2 × 1 · 2 × 4 의 Li\* 둘) 으로 내서 갈라야 한다 [카드 해석].
- **끝점 에너지를 같이 보고한다** — 덩어리 경로 2 처럼 준안정점에서 끝나면 나머지 반이 대칭인지 밝힌다 (§8 ⑤) · 비대칭 경로 라벨이 어느 방향인지 밝힌다 (§8 ⑥).
- **활성화 에너지 대조는 대조군과 함께** — 대조군 (흑연) 과 층간 장벽을 함께 놓아야 어느 길이 배제되는지 보인다 (§8 ①). 장벽 하나와의 일치만으로는 특정 탄소의 기전을 가리지 못한다.

### 12b. 계면 · 중간층 실험 설계
- 두께를 바꿔 계면 저항을 빼는 DC 법은 **층 저항이 셀 저항의 몇 % 인지** 를 먼저 보아야 한다 — 이 논문의 KB 는 0.55 % (§6b). 두께 범위를 넓히거나 전해질을 얇게 해 층 몫을 키워야 의미 있는 기울기가 나온다 [카드 해석].
- 유지율은 기준 사이클과 함께 (§8 ⑫).
- 석출 자리 판별은 CCD 아래 · 위를 같은 탄소로 짝지어 단면을 본다 (§7b).

### 12c. DEM / FEM / MPM
- 계산 없음. 탄소 압분체 밀도 (§3b 산술) 정도만 — 탄소별 두께가 없어 형상 입력으로는 못 쓴다.

## 13. 인용 가능 문장 (조건 포함)
- "리튬화한 고면적 카본블랙 (KB · 729 m² g⁻¹) 압분체는 Li/C/LPSCl/C/Li 대칭셀의 두께 의존 DC 저항에서 25 °C 유효 이온 전도도 18.1 mS cm⁻¹ 를 보였다 (Zhou et al., *Nano Lett.* 2025, 25, 12876 · `Table S3`) — 다공 압분체의 혼합 전도체 유효값이며, 그 기울기는 셀 저항 ≈91 Ω 중 ≈1 Ω 의 변화에서 나왔다."
- "같은 측정에서 전도도 순서는 Li-KB > Li-SP > Li-Gr (25 °C 18.1 · 1.2 · 0.043 mS cm⁻¹) 로 탄소의 면적 순서와 같았다."
- "optPBE-vdW CI-NEB 로 LiC₆(001) 판 위 Li 원자 하나의 장벽은 0.15–0.25 eV 로, 빈자리를 둔 덩어리 LiC₆ (0.436–0.453 eV) 보다 낮았다 (Zhou 2025 `Fig. 2`)."

## 14. 쓰면 안 되는 인용
- ❌ "활성화 에너지 0.17 eV 가 KB 표면 길만의 증거" — Gr · SP 도 0.15–0.17 eV (§8 ①).
- ❌ "Li-KB 는 LGPS 보다 높은 이온 전도체" — 측정 양이 다름 (§8 ⑧).
- ❌ "표면 Li 덮임이 커지면 장벽이 0.25 → 0.15 eV 로 낮아진다 (덮임 효과)" — 셀 크기 효과와 분리 안 됨 (§8 ③).
- ❌ "탄소 중간층 CCD 32 mA cm⁻²" 를 온도 없이 — 100 °C 값이다 (25 °C 2.4 · `Fig. 3` a 로는 ≈1.6).
- ❌ "≈85 % 유지 (300 사이클)" 를 기준 없이 (§8 ⑫).

## 15. 한계
- 셀 수 · 반복 · 오차 없음 · 운전 압력 없음 · 탄소별 두께 없음.
- DFT 는 결정 LiC₆ 판 · Li\* 하나 · 셀 크기 수렴 없음 · KB 의 실제 표면 (곡률 · 무질서 · 기공 · 산소 기) 과 거리.
- 표면 Li 의 양 (몇 % · 얼마 덮였나) 을 실험으로 세지 않음 → 18.1 mS cm⁻¹ 를 표면 이동도로 바꿀 수 없음.
- Li 금속이 100 °C 3 h 가열 동안 다공 탄소 층으로 스며들었는지 (그러면 DC 경로에 금속 Li 가 낀다) 를 배제한 자료가 없다 [카드 해석].

## 16. Q&A
- **Q. 18.1 mS cm⁻¹ 를 우리 탄소 층 이온 수송의 입력값으로 써도 되나?** A. 순서 · 크기 감각으로만. ±10 % 는 기울기 반올림만 본 최소값이고, 점 하나의 불확도가 두께 신호 (1 Ω) 보다 커 배수로 흔들릴 수 있고 (§8 ②), 압분체 밀도 · 운전 압력이 없어 다른 층으로 옮기는 근거가 없다.
- **Q. KB 는 왜 덩어리 리튬화가 적은가?** A. 원문은 고면적 · 낮은 결정성 (Raman 무변화 · 가역 용량 ≈37 mAh g⁻¹) 을 든다. 결정 구조와 면적을 따로 바꾼 실험은 없다 (§3a).
- **Q. 덮임 1/12 의 0.149 eV 는 믿을 만한가?** A. 1 × 2 판 (na = 1) 값이라 주기 상의 영향이 섞였을 수 있다. 1/24 (2 × 2) 의 0.222–0.226 eV 가 셀 효과가 덜한 쪽이다 [카드 해석 · §8 ③].
- **Q. 사전 리튬화는 왜 필요한가?** A. DFT 상 카보닐 · 빈자리가 Li 를 ≈3 eV 로 가두고 (`Table S2`), 실험에서 첫 CE 가 48.9 → 86.8 % 로 오른다 (`Fig. S36`) — 갇힐 Li 를 먼저 채우는 것.
- **Q. Ag 를 넣은 Ag–C 와의 관계는?** A. 이 논문은 Ag 없이 탄소만으로 Li 가 C | Li 에 쌓이는 조건을 보인다. Ag–C 와의 직접 비교 시료는 없고 `Table S4` 의 문헌값 하나 (13.6 mA cm⁻²) 뿐이다 (§10 ④).

## 17. 용어 풀이
| 말 | 뜻 |
|---|---|
| Li\* | 저자 이름 — 리튬화 탄소 표면의 부분 전하 Li (XPS 54.8 eV · EELS 56.2 eV) |
| MIEC | 혼합 이온–전자 전도체 |
| DC 법 | 정전류 단계의 안정 전압으로 저항을 재고 두께를 바꿔 층 저항만 뽑는 법 (SI 식 1–5) |
| CCD | 임계 전류 밀도 — 단락 없이 견디는 최대 전류 |
| 2D-EXSY | 두 NMR 봉우리 사이 Li 교환을 보는 2 차원 측정 |
| optPBE-vdW | 비국소 상관을 넣은 vdW-DF 계열 범함수 |
| surface Li/C | 판 맨 위 탄소 수 당 Li\* 하나 (셀 크기의 이름) |

## 18. 볼 참고문헌 (원문 서지 그대로 · litdb 카드 없음 확인)
- [37] Persson, K.; Sethuraman, V. A.; Hardwick, L. J.; Hinuma, Y.; Meng, Y. S.; Ven, A. D.; Srinivasan, S.; Kostecki, R.; Ceder, G. Lithium Diffusion in Graphitic Carbon. *J. Phys. Chem. Lett.* 2010, 1 (8), 1176−1180. — 덩어리 LiC₆ 장벽의 비교 기준.
- SI [8] Wang, Z., Selbach, S. M. & Grande, T. Van der Waals density functional study of the energetics of alkali metal intercalation in graphite. *RSC Adv.* 4, 3973-3983 (2014). — optPBE-vdW 를 고른 근거.
- [26] Ye, L.; Li, X. A dynamic stability design strategy for lithium metal solid state batteries. *Nature* 2021, 593 (7858), 218−222. — 흑연 중간층 (SI 표 S4 'Li/G 20.0 mA cm⁻²').
- [20] Chen, Y.; Wang, Z.; Li, X.; Yao, X.; Wang, C.; Li, Y.; Xue, W.; Yu, D.; Kim, S. Y.; Yang, F.; Kushima, A.; Zhang, G.; Huang, H.; Wu, N.; Mai, Y.; Goodenough, J. B.; Li, J. Li metal deposition and stripping in a solid-state battery via Coble creep. *Nature* 2020, 578 (7794), 251−255. — 탄소 관 안 Li 이동.
- [40] Huggins, R. A. Simple method to determine electronic and ionic components of the conductivity in mixed conductors a review. *Ionics* 2002, 8, 300−313. — MIEC 전도도 측정법.

## 19. [미확인] 목록
- 운전 중 적층압 · 셀 수 · 반복 · 오차 (SI p.4).
- 탄소별 층 두께 · 밀도 (≈60 µm 라고만).
- DFT 고정층 · 쌍극자 보정 · k 격자의 실제 값 ('100/Å⁻³' 의 뜻) · `Table S2` 결합 에너지 정의.
- BET 탈기 조건 (80 °C 8 h 와 260 °C 6 h 두 문장).
- MCMB · CB 의 가역 용량 (`Fig. S4` a 에 없음).
- NMR 두 봉우리와 XPS Li\* 의 대응.

## 20. 검토 기록
- 초판 2026-12-24 (듀엣2 · N-259 · 정독 343).
- 되돌아보기 (카드를 쓰지 않은 새 에이전트 · PDF · 카드 · 그림 폴더만 · 핵심 수치 전부 + 표본 12 + 크롭 65 장 전부): **P0/P1/P2 0/1/6 → 0/0/0**. 고친 것: §8 ⑮ 앞 절 삭제 (`Fig. S21` b 의 점선은 빈 곳이 아니라 '쌓인 Li' — `Fig. 3` d 이름표) · §8 ⑫ NMC811 85 % 가 2–5 번째 골 기준이면 재현됨을 보탬 · §0 표 칸 나뉨 (`\|`) · ref 25–27 → 25 · 27 Ag–C · 26 흑연 · 'ref 23' → SI ref 23 · 식 크롭 위아래 정리.
- 수준 비교 (본 = `yuan2026_flux_matching_coble_creep_nanoporous_bi_c_interlayer` · 같은 축 탄소 중간층 + NEB): 처진 곳 셋을 원문으로 보탬 — §3c 분석 장비 · §7e 기전 고리 (잰 것 · 추론) · 근거 문단 목록 · methods 줄. 보탠 줄은 SI p.2–4 · 본문 p.2–6 과 다시 맞춤.
