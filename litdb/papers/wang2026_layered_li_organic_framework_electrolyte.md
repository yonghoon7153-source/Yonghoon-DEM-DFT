<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) — 단일 호출. 공유 파일 (INDEX · comparison · properties · talk) 과 git 은 메인 세션이 처리한다.
     그림 크롭 54 장 (본문 그림 4 + SI 그림 47 + SI 표 3) · 모두 도구 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 0 장이다.
     첨부로 본 크롭 6 장: fig_1 · fig_2 · fig_3 · fig_S2 · fig_S5 · fig_S6. 패널마다 판독했다 (§5).
     안 본 크롭 48 장:
       · 쪽 그림으로 봄 (크롭 아님) · 수치 판독함: Fig. 4 (p.1150) · S7 · S8 · S9 · S10 · S11 · S13 · S17 (그림 안 표) · S22 · S24 · S25 · S26 · S28 · S29 · S30 · S32 · S33 · S34 · S36 · S39 · S40 · S41 · S49
         → 이 값은 '[판독 · 쪽 그림]' 으로 적었다. 쪽 전체 그림이라 크롭보다 해상도가 낮으므로 오차를 넓게 잡았다.
       · 캡션 · 글로만 읽음 (쪽 그림은 받았으나 수치 판독 안 함 · 정성 서술만): Fig. S1 · S3 (그림 안 결정 치수 글자만) · S4 · S12 · S14 · S15 · S16 · S18 · S19 · S20 · S21 · S23 · S27 · S31 · S35 · S37 · S38 · S42 · S43 · S44 · S45 · S46 · S47 · S48
     Table S1–S3 는 PDF 글 층으로 읽었다 (크롭은 대조하지 않음).
     추출기 경고: Fig. S13 (SI p.29) · Fig. S22 (SI p.38) 은 크롭이 없다. 쪽 그림에는 그래프가 실제로 있으므로 메인 세션이 manual_crop 해야 한다.
     쪽 표기:
       · 본문 PDF p.1–6 = 인쇄 1146–1151 (Science 394, 3 Dec 2026) · PDF p.7 = Editor's summary (인쇄 쪽 없음). 본문 인용은 인쇄 쪽 'p.1147' 꼴로 적는다.
       · SI PDF 79 쪽에는 인쇄 쪽 번호가 없고 줄 번호만 있다 → 'SI p.N' = PDF 쪽.
       · SI 배치: p.2–6 = 방법 · p.7–16 = Note 1–8 · p.17–65 = Fig. S1–S49 · p.66–68 = Table S1–S3 · p.69–79 = 참고문헌 1–102.
     글 층 주의: SI 줄 번호가 숫자에 붙어 나온다.
       · 'cm−220' = 'cm−2' + 줄 20 · 'Å−15' = 'Å−1' + 줄 5 · '10−615 eV' = '10−6 eV' + 줄 15
       · 쪽 그림으로 인쇄 글자를 확인한 뒤 적었다.
       · Editor's summary 의 'LiCoO#' 는 아래첨자 2 가 깨진 것이다 (인용하지 않음).
     우리 값은 our_dft_baseline 에 있는 것만 계 간 상대 비교로 썼다. -->

# A layered crystalline lithium–organic-framework electrolyte for all-solid-state batteries — Wang et al. (*Science* **394**, 1146 (2026))

> slug `wang2026_layered_li_organic_framework_electrolyte` · DOI `10.1126/science.aei8355` · type `mixed — exp + DFT (VASP PBE-D3) + AIMD + NEB · MLIP 0` · PDF `litdb/inbox/batch_20261206/7. A layered crystalline lithium–organic-framework electrolyte for all- solid- state batteries.pdf` (본문 7 쪽) + `litdb/inbox/batch_20261206/7. Sup) A layered crystalline lithium–organic-framework electrolyte for all- solid- state batteries.pdf` (SI 79 쪽) · digested `2026-12-06` · status ✅ (메인 세션 대조 전)
> elements: Li, B, F, O, N, C, Co
> methods: DFT, AIMD, NEB, XPS, Raman, ESW  (ESW 는 실험 LSV · 부동 시험이며 계산 창이 아니다 · 목록 밖 실험: SCXRD · 방사광 in situ XRD · PDF(G(r)) · ⁶Li ssNMR · EIS/DRT · DSC/TGA · HRTEM/HAADF-STEM/GPA · XANES/EXAFS · TOF-SIMS · SEM/EDS)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 — 로컬 PDF 글 숫자 (인쇄 표지 줄) 89/90 · 남은 하나 = `Fig. S8` NEB 그래프 판독 (3.1 · 3.2 eV · 미확인) · 본문 PDF 는 그림만 200 dpi 로 줄인 사본 (글 층 같음 · 원본 sha256 3b6b53c864586813) · 뜻 (해석) 대조는 안 했다 (기계 숫자 대조 + 그림 크롭 표본만)

> **저자**: Xudong Wang (1)† · Byungwook Kang (2, 3)† · Chanwoong Park (2, 3)† · Diancheng Chen (4)† · Zhiwei Fang (1) · Zhe Huang (1) · Shiqi Liu (5) · Sheng Xu (6) · Hanjun Wang (1) · Xu Chen (1) · Mingdeng Wei (1) · Yuxin Tang (7) · Haijun Yu (5) · Yang Sun (4)\* · Haoshen Zhou (6)\* · Kisuk Kang (2, 3, 8, 9)\* · Songyan Bai (1)\*. † = 공동 1 저자 · \* = 교신 [인쇄 p.1146].
> **소속**:
> 1 = Fuzhou University (Fujian Key Lab of Electrochemical Energy Storage Materials)
> 2 = Seoul National University MSE (Research Institute of Advanced Materials)
> 3 = SNU Institute for Rechargeable Battery Innovation
> 4 = Sun Yat-sen University School of Materials (Shenzhen)
> 5 = Beijing University of Technology
> 6 = Nanjing University
> 7 = Qingyuan Innovation Laboratory (Quanzhou)
> 8 = IBS Center for Nanoparticle Research (SNU)
> 9 = SNU Institute of Engineering Research
> **기여** [인쇄 p.1151]: Software = B.K., D.C. · Formal analysis = B.K., D.C. → 계산 담당은 SNU (Kang 그룹) 와 SYSU (Sun) 다.
> 이해충돌 없음 · 자료 = "All data are available in the main text or the supplementary materials." (CIF 기탁 번호는 적혀 있지 않음 [미확인]).
> **일정**: 접수 2026-05-13 · 수락 2026-09-23 · 게재 *Science* 394 (6828), 2026-12-03 [인쇄 p.1151 · PDF p.7].
> **자금**: NRF RS-2023-00261543 · KETEP/MCEE RS-2026-25550687 · IBS-R006-A2 · NSFC 92372201 · 22275036 · 22675060 · 22479166 · Samsung Electronics · LOTTE Energy Materials.
> **시설**: 방사광 SPring-8 (과제 2025B1651 · 2025B1470) · SSRF BL13SSW (XANES). LiCoO₂ 는 Xiamen Tungsten 이 공급했다.
> **Jeff Sakamoto 는 저자가 아니다** (참고문헌 1–102 에도 이름이 없다 · 참고문헌 쪽 그림으로 확인).
> 🎤 관련 발표: 확인하지 못했다. talks 인입 대기열을 볼 수 없으므로 메인 세션이 grep 한다.
> **계보 (원문이 인용한 선행)**:
> · 결정 용매화물 전해질: ref 14 (Dou 2025 *Energy Storage Mater.* 82, 104591) · ref 15 (Prakash 2023 *Nat. Mater.* 22, 627–635) · ref 18 (Zhang · Andreev · Bruce 2007 *Angew.* 46, 2848–2850) · ref 24 (Tanaka 2020 *Nano Lett.* 20, 8200–8204) · ref 27 (Fall 2019 *Chem. Mater.* 31, 8850–8863)
> · 같은 그룹의 리뷰: ref 22 (Huang … Bai, Kang 2025 *Adv. Energy Mater.* 15, e02809)
> · NEB 셀 크기 근거: ref 65 (B. Kang … K. Kang 2025 *Energ. Environ. Sci.* 18, 2330–2341)
> · 이 카드들이 litdb 에 있는지는 메인 세션이 INDEX 와 대조한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

읽는 목적 (실행 목록): 층상 결정 Li–유기 골격 전해질에서 다음을 가져온다.
- 전도 기구 — Li 자리 · 경로 · 활성화 에너지 · 측정법 · 온도 범위.
- 무기 황화물 (LPSCl) 대비 지표 — 전도도 · 전기화학 창 · 계면 안정성 · 기계 성질.
- 계산 부분 — 설정 · 셀 크기 · 시간 길이, 그리고 우리 MLIP-MD · DFT 로 재현할 수 있는 양인지.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Li 자리** (결정 자리 · 배위) | **결정**: 단사정 P2₁/m · Li15 한 자리 (x 0.8096(15), y 0.250000, z 1.0298(14), occ 1.0, U_iso 0.032765 Å²) · 거울면 y = ¼ 위 · LiDFOB 층 안.<br>**배위 (본문)**: 팔면체 = DFOB 3 개의 O·F + ADN 2 개의 N.<br>**배위 (우리 산술, 좌표 → 거리)**: Li–N5 2.11 Å ×2 · Li–O4 2.19 Å ×2 (한 DFOB 의 카보닐 O 둘) · Li–F1 2.14 Å · Li–F2 2.50 Å (긴 접촉).<br>**DFT 정렬 모형**: d(Li–F) 2.05 Å · CN_eff 5. 무질서 모형: 2.52 Å · CN_eff 4 / 3.63 Å · CN_eff 4. | [인쇄 Table S2 · SI p.67] · [인쇄 p.1146–1147 · Fig. 1D] · [카드 산술 · §3a 식] · [인쇄 Fig. S23 캡션 · SI p.39] |
| **경로** | **pristine**: LiDFOB 층 안 2D 경로다. 최소 에너지 경로가 두 DFOB 의 O·O·F 삼각면 ("O–O–F gate", 면적 3.72 Å²) 을 지난다.<br>**무질서**: DFOB 회전이 mode I (dynamic gate opening, 면적 4.398 Å²) 또는 mode II (static gate widening, 삼각면 → 사각면) 를 만든다.<br>**AIMD 확률밀도**: 500 K 에서 LiDFOB 층 안 2D 연결망이 보이고 ADN 층에는 밀도가 없다.<br>**기구 이름**: "anion-mediated" 릴레이 ("Grotthuss-like" + "vehicular").<br>**원문에 없음**: 도약 길이 · 빈자리/틈새 설정 · 층간 (b 방향) 경로. | [인쇄 p.1147 · Fig. 2A–D · Fig. S9 · S11 캡션 · S12] · [판독 Fig. 2D 크롭 — 노란 등면이 두 LiDFOB 층에만 있음] · [미확인] |
| **활성화 에너지** | **NEB pristine**: 본문 ">1 eV", S8 캡션 "~3 eV". 판독하면 주황 ≈3.1 · 빨강 ≈3.2 eV.<br>**NEB 무질서**: mode I ≈0.8 eV · mode II ≈1.2 eV · d-ADN-LiDFOB 경로 0.28 eV.<br>**AIMD Arrhenius**: 0.274 ± 0.025 eV (ln σT 맞춤 · 오차 = 기울기 표준오차).<br>**실험 (막)**: 0.339 eV (ln σ 맞춤). σT 꼴로 바꾸면 ≈0.365 eV.<br>**원문에 없음**: pristine 실험 Ea · pellet Ea. | [인쇄 p.1147 · S8 캡션 SI p.24] · [판독 · 쪽 그림 S8C · S9B · S11 · y 눈금 0.5 eV · ±0.1 eV] · [인쇄 그림 안 글자 Fig. 2E] · [인쇄 p.1148 · S13] · [인쇄 p.1148 · S25] · [카드 산술 §3b] · [미확인] |
| **측정법** | **EIS**: BioLogic VSP-300 · 0.1 Hz–7 MHz · 10 mV · (R1‖Q1)+Q2 로 EC-Lab 맞춤 · SUS 막힘 전극 · "after cooling the cell to 25 °C".<br>**pristine**: 삼축 프레스 셀 SUS\|ADN-LiDFOB\|SUS (두께 · 면적 [미확인]).<br>**d- pellet**: PEEK 몰드 · 분말 ~100 mg · 하중 0.01–3 t · 보고값 800 μm · 0.7854 cm² · 1.249 MPa (= 0.01 t 하중).<br>**d- 막**: GF/A 함침 · 513 μm · 2.0106 cm² · 0.8 MPa · 코인셀.<br>**Arrhenius**: 온도 제어 · 평형 시간 [미확인]. | [인쇄 SI p.2–3] · [인쇄 S7 · S24 캡션] · [카드 산술 · §3b] · [미확인] |
| **온도 범위** | **실험 Arrhenius**: 268–353 K (축 라벨 1/268–1/353 = −5–80 °C).<br>**AIMD**: 목표 500–1000 K. 점은 500 · 700 · 800 · 1000 K. RT σ 는 300 K 로 외삽했다 (캡션이 "beyond the simulated temperature range" 라고 밝힘).<br>**녹는점**: DSC 표지 85.2 °C · DTA ≈85 °C. → **AIMD 전 구간이 녹는점 (≈358 K) 위다.** | [인쇄 그림 안 축 라벨 · 쪽 그림 S25] · [인쇄 SI p.4] · [판독 · 쪽 그림 S13 · x 눈금 0.2 · ±0.02] · [인쇄 S13 캡션 SI p.29] · [인쇄 그림 안 글자 · 쪽 그림 S26A] |
| **LPSCl 대비 — 전도도** | d- pellet 2.26 × 10⁻⁴ · 막 4.56 × 10⁻⁴ S cm⁻¹ (25 °C) · AIMD 외삽 1.21 × 10⁻³ S cm⁻¹. 원문은 LLZO 3 × 10⁻⁴ (ref 35) 하고만 비교한다. **LPSCl σ 는 원문에 없다.** Table S3 에는 LPSCl 셀 (Li-In · 20 MPa · 4.3 V · 85 %/332 와 85 %/165 사이클) 만 있다. | [인쇄 p.1148] · [인쇄 Table S3 · SI p.68] |
| **LPSCl 대비 — 전기화학 창** | LSV 결과 "0 to 5.1 volts". 조건: 산화 OCV → 6 V · 환원 OCV → −0.2 V · 0.1 mV s⁻¹. 부동 시험 Li‖SUS: 4.9 · 5.0 · 5.1 V 각 48 h, 정상 전류 < 0.5 μA cm⁻². Li‖LCO 부동: < 5 μA cm⁻² (4.9 V 까지). onset 판정 기준 · LSV 작업 전극 [미확인]. **계산 창 (HOMO/LUMO · grand potential) 은 원문에 없다** → 우리 LPSCl 열역학 창과 같은 축이 아니다 (§7). | [인쇄 p.1146 · p.1149 · SI p.3 · S29 · S30 캡션] |
| **LPSCl 대비 — 계면 안정성** | **Li 금속 쪽**:<br>· CE 99.31 % (Li‖Cu · PNNL 법) vs 포화 액체 90.52 %<br>· Li‖Li 0.1 mA cm⁻² 에서 >3000 h (d- 셀 삽입 그림에 ≈3029 h 'Short-circuit' 표지) · 0.8 mA cm⁻² 에서 ≈1500 h · 1 mA cm⁻² 에서 ≈1065 h 단락<br>· SEI = LiF + Li₃N (XPS) · ~2 μm (500 h) vs 액체 ~10 μm (100 h)<br>· R_ct 116 → 103 Ω<br>**양극 쪽**: CEI 2–3 nm vs ≤8 nm · Co–N≡C · 용융 함침으로 bulk 저항 110.8 → 49.3 Ω.<br>**LPSCl 와 같은 조건 비교는 원문에 없다.** | [인쇄 p.1149 · S32–S38 캡션] · [판독 Fig. 3H 크롭 삽입 · ±1 h] · [판독 · 쪽 그림 S33 · S34] · [인쇄 SI Note 6 · S42 캡션] |
| **LPSCl 대비 — 기계 성질** | **탄성률 · 경도 · 파괴인성 · 크리프 값은 원문에 없다.**<br>정성 근거: 꼬고 말 수 있는 막 (Fig. 3B) · 85 °C 에서 녹아 용융 함침이 됨 · "susceptibility of the MOF to compression-induced damage" · 0.8 MPa (코인) · 82.3 kPa (파우치) 에서 작동.<br>비교 표: 무기 SSE 셀 20–150 MPa (Fig. 4J · Table S3 · 문헌 소환값).<br>상대온도 (우리 산술): 25 °C 작동 시 T/T_m ≈ 298/358 = 0.83. | [인쇄 p.1148 · p.1149 · p.1151 · Fig. 4H 그림 안 글자 · Table S3] · [카드 산술] |
| **계산 설정** | **정적 DFT**: VASP 5.4.4 · PBE · PAW · Grimme D3 (refs 58 · 59; 감쇠 형태는 명시 없음) · 520 eV · Γ 중심 MP 2×2×2 (2×1×2 초격자) · SCF 10⁻⁶ eV · 힘 < 0.02 eV Å⁻¹ · 격자 + 원자 완전 이완 · ISMEAR = 0 · σ 0.05 eV · 비자성.<br>**AIMD**: 400 eV · Γ 1×1×1 · NVT Nosé–Hoover · 1 fs · 100 K 에서 목표 온도로 승온 · 평형 120 ps · 생산 400–1200 ps · "Minimal positional constraints were applied to the ADN layer" · MSD → D · Nernst–Einstein · pymatgen DiffusionAnalyzer.<br>**NEB**: 12 이미지 (끝점 2 + 중간 10) · 이미지 힘 < 0.1 eV Å⁻¹ · climbing image 여부 [미확인]. | [인쇄 SI p.3–5] |
| **셀 크기 · 시간 길이** | 2×1×2 초격자 208 원자 (단위격자 52 원자 = 26 원자/f.u. × Z 2). NEB 초격자 길이 a 12.24 Å · c 12.83 Å. AIMD 최대 120 + 1200 ps = 1.32 ns/온도 (온도별 실제 길이 [미확인]). | [인쇄 SI p.4–5] · [카드 산술] |
| **MLIP** | **원문에 없다** (MLIP 를 쓰지 않았다). | — |
| **우리 MLIP-MD · DFT 로 재현 가능한가** | **가능**: Table S2 좌표로 52 원자 셀 → 208 원자 초격자를 만들 수 있고 (H 좌표 포함), 다음을 계산할 수 있다 — DFOB 회전 에너지 (S10) · pristine/회전 NEB · XRD 모의 (S17 · S18) · CN_eff.<br>**조건부**: AIMD Ea 를 똑같이 재현하려면 다음이 원문에 없다 — d- 모형의 회전 개수 · ADN 구속 방식 · 빈자리/전하 설정 [미확인]. 우리 MLIP (UMA-s-1p1 omat) 를 쓰려면 이런 유기 분자결정 (H · 층간 vdW) 에 맞는지 DFT 힘 대조가 먼저다.<br>**우리가 더 잘할 수 있는 것**: 녹는점 아래 (300–360 K) 에서 직접 긴 궤적을 돌리면 외삽이 필요 없다. | §7c · §8 |

---

## 1. 한 줄 요약

**무엇을 했나**: LiDFOB 를 adiponitrile (ADN) 에 용해 한계 (1.79 mol kg⁻¹) 를 넘겨 섞고, 가열 → 냉각해 1:1 결정 용매화물 ADN-LiDFOB 를 얻었다. 이 결정은 LiDFOB 층과 ADN 층이 b 축으로 번갈아 쌓인 P2₁/m 층상 "Li-MOF" 다.

**pristine 의 문제**: 순수 결정의 σ 는 2.38 × 10⁻⁷ S cm⁻¹ 로 낮다. 계산상 Li 는 DFOB 의 O–O–F 삼각 병목을 지나야 하고, NEB 장벽은 ~3 eV 다.

**해법**: 80 °C · 20 분 후열로 DFOB 회전 무질서를 넣는다 ("d-ADN-LiDFOB"). 이렇게 만든 재료의 σ 는 2.26 × 10⁻⁴ (pellet) · 4.56 × 10⁻⁴ S cm⁻¹ (유리섬유 함침막, Ea 0.339 eV) 다. AIMD (PBE-D3, 500–1000 K, 208 원자) 는 Ea 0.274 ± 0.025 eV · σ₃₀₀ 1.21 × 10⁻³ S cm⁻¹ (외삽) 를 준다.

**전지 결과**: LSV 창 0–5.1 V · Li‖Li >3000 h · 용융 함침 Li‖LiCoO₂ 셀이 4.6 V · 2C · 0.8 MPa 에서 ~5900 사이클 뒤 ~80 % 를 유지했다.

**주의**:
- 기구 증거 (XRD 세기 역전 · Raman · NMR) 는 상관이다.
- AIMD 는 전 구간이 녹는점 위에서 ADN 층을 구속한 채 돌렸다.
- 계산값과 실험값의 "close agreement" 는 σ 2.65 배 · Ea 규약이 다른 비교다.
- 우리 LPSCl 과 같은 축으로 비교할 수 있는 값은 사실상 Ea 하나뿐이다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| X. Wang · B. Kang · C. Park · D. Chen 외 (교신 Y. Sun · H. Zhou · K. Kang · S. Bai) | *Science* 394, 1146 (2026) | 10.1126/science.aei8355 | ADN-LiDFOB 1:1 결정 용매화물. 셀 내용 Li₂B₂F₄O₈N₄C₁₆H₁₆ (Z = 2 f.u. = LiBF₂(C₂O₄)·NC(CH₂)₄CN) | 실험 (합성 · 구조 · 전기화학 · 셀) + DFT/AIMD/NEB |

**동기** [인쇄 p.1146]:
- 무기 고체전해질은 ~10 MPa 급 외압 없이는 접촉이 불안정하다 (Fig. 1A).
- 유연한 대안들도 한계가 있다. 점탄성 유리는 조성 · 공정이 까다롭고, 결정 용매화물은 전기화학 · 구조 안정성이 부족하다.
- 염 농도를 용해 한계 너머로 올리면 "discrete solvation structures into an extended coordination framework" 로 바뀌지 않을까?

**목표의 성격**: SI Note 1 은 이렇게 말한다 — "The objective of this study was therefore not to discover a particular material or crystal structure, but to explore whether this largely unexamined compositional regime could reveal fundamentally different classes of crystalline salt-solvent coordination assemblies." [인쇄 SI p.7].

**용매 선택 (ADN)** [인쇄 SI p.7–8]: acetonitrile (AN) 은 휘발성 · 낮은 끓는점 때문에 과포화 조성을 다룰 수 없었다. ADN 은 저휘발 · 고비점이고 두 자리 (ditopic) 니트릴이다.

**염 선별** (Table S1, 정성 선별):
- LiBOB: 용해도가 낮고 석출 경향이 강하다.
- LiPF₆: 녹는점 >180 °C.
- LiBF₄: 녹는점 >150 °C · Li 와 부반응.
- LiFSI: 산화에 약하다.
- → LiDFOB 를 골랐다.

**질문 사슬** (SI Note 3 · p.10–11):
1. 연속 Li 층이 있는데도 σ 가 왜 낮은가?
2. AIMD/NEB 로 병목을 찾는다 → DFOB 배열이 만든 O–O–F 삼각면이다.
3. 회전 에너지가 작으니 열로 접근할 수 있을 것이다.
4. 밀링 (mechanochemical) 은 Li-MOF 를 무너뜨리므로, 열처리로 무질서를 넣는다.
5. XRD · Raman · NMR · σ 로 확인한다.

---

## 3. 핵심 수치 총정리 ★

### 3a. 구조 · 조성 (결정학)

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| 용해 한계 (25 °C) | 1.79 mol kg⁻¹ LiDFOB in ADN | [인쇄 p.1147 · 그림 안 글자 Fig. 1B] |
| 열처리 대상 혼합 | >4 mol kg⁻¹ | [인쇄 p.1147] |
| 결정 조성 | ADN:LiDFOB = 1:1 (molar ratio) = 9.25 m (그림) · "~9 mol kg⁻¹" (Note 1) | [인쇄 그림 안 글자 Fig. 1B] · [인쇄 SI p.8] |
| 1:1 몰랄 검산 | 1 / 0.10814 kg = 9.25 mol kg⁻¹ (ADN 몰질량 108.14 g mol⁻¹ · 표준 원자량, 원문 밖 상수) | [카드 산술] |
| 합성 혼합 몰랄 | 8.0 mmol / (17.6 mmol × 108.14 g mol⁻¹ = 1.903 g) = 4.20 mol kg⁻¹ → ">4 mol kg⁻¹" 와 맞는다. LiDFOB 1.15 g / 143.77 g mol⁻¹ = 8.00 mmol ✓ | [카드 산술 · 원료값 인쇄 SI p.2] |
| 공간군 · 격자 (Rietveld) | 단사정 P2₁/m · a = 6.209(10) Å · b = 15.710(2) Å · c = 6.269(9) Å · α = γ = 90° · β = 113.331(3)° · V = 561.503 Å³ | [인쇄 Table S2 · Fig. 1E 그림 안 글자 (a · b · c)] |
| 부피 검산 | a·b·c·sinβ = 6.209 × 15.710 × 6.269 × 0.91818 = 561.5 Å³ ✓ | [카드 산술] |
| 원자 수 | f.u. (LiBF₂C₂O₄·C₆H₈N₂) = 26 원자 · 셀 Z = 2 → 52 원자 · 2×1×2 → 208 원자 (SI 의 "208 atoms" 와 같다) | [카드 산술] |
| 결정 밀도 | 2 × 251.91 g mol⁻¹ / (N_A × 561.503 Å³) = **1.490 g cm⁻³** | [카드 산술 · 몰질량은 표준 원자량] |
| Li 수밀도 | 2 / 561.503 Å³ = 3.56 × 10²¹ cm⁻³ | [카드 산술] |
| 층 간격 | LiDFOB 층 사이 = b/2 = 7.855 Å (Li 가 y = ¼, ¾ 거울면) | [카드 산술] |
| 층 안 Li–Li 최근접 | 6.21 Å (a) · 6.27 Å (c) · 6.86 Å (\|a+c\|) | [카드 산술 · Table S2] |
| 층 사이 Li–Li | ≈8.25 Å | [카드 산술 · (−x, ¾, −z) 대칭 자리] |
| Li 배위 (결정 좌표) | Li–N5 2.105 Å ×2 · Li–O4 2.191 Å ×2 · Li–F1 2.143 Å · Li–F2 2.496 Å | [카드 산술 · 단사정 거리식 d² = (aΔx + cΔz cosβ)² + (bΔy)² + (cΔz sinβ)²] |
| 분자 안 결합 검산 | B–F2 1.376 Å · B–F1 1.391 Å · B–O3 1.503 Å — S6 의 "B-O (1.51 Å)" 와 맞는다 | [카드 산술] |
| SCXRD 결정 크기 | 0.1–0.2 mm 를 골랐다 · 평균 0.14 × 0.07 mm² · 그림 안 치수 122 × 72 · 197 × 57 · 170 × 48 · 96 × 71 · 94 × 83 · 128 × 92 μm | [인쇄 SI p.9] · [인쇄 그림 안 글자 · 쪽 그림 Fig. S3] |
| d-spacing 검산 (λ 0.4963587 Å) | (020) 7.855 Å → 2θ 3.62° · (120) 4.614 Å → 6.17° · (12-1) 4.343 Å → 6.55° · (13-1) 3.694 Å → 7.70° · **(101) 3.428 Å → 8.30°** | [카드 산술 · 단사정 1/d² 식] — 원문 S17 표의 2θ: 6.17 · 6.55 · 7.68 · **8.15** → (101) 만 0.15° 어긋난다 (§14) |
| Cu Kα 환산 | (020) 11.26° · (120) 19.24° · (12-1) 20.43° | [카드 산술] → Fig. 2G 의 11.2° · 분홍 띠 ≈19.3° · 초록 띠 ≈20.6° 와 맞다 [판독 Fig. 2G 크롭 · x 눈금 1° · ±0.2°] |

### 3b. 이온 전도 — 실험

| 양 | 값 | 조건 | 표지 · 위치 |
|---|---|---|---|
| σ pristine ADN-LiDFOB | **2.38 × 10⁻⁷ S cm⁻¹** | 25 °C · SUS\|ADN-LiDFOB\|SUS 삼축 프레스 셀 · 두께/면적 [미확인] | [인쇄 p.1147 · Fig. S7 캡션 SI p.23] |
| Fig. S7 반원 | 저주파 극소 Re(Z) ≈ 4.6 × 10⁵ Ω · 꼭대기 −Im ≈ 2.2 × 10⁵ Ω · 그 뒤 막힘 전극 꼬리 | | [판독 · 쪽 그림 S7 · 눈금 1 × 10⁵ Ω · ±0.2 × 10⁵] |
| σ d- pellet | **2.26 × 10⁻⁴ S cm⁻¹** | 25 °C · stacked cell · 800 μm · 0.7854 cm² · 1.249 MPa | [인쇄 p.1148 · S24 캡션 SI p.40] |
| pellet 저항 검산 | R = L/(σA) = 0.080 / (2.26 × 10⁻⁴ × 0.7854) = 451 Ω | | [카드 산술] · 그림 극소 ≈460 Ω [판독 · 쪽 그림 S24A · 눈금 400 Ω · ±20 Ω] ✓ |
| pellet 압력의 정체 | 0.01 t × 9.807 m s⁻² / 0.7854 cm² = 1.249 MPa → **하중 범위 (0.01–3 t) 의 최솟값**. 3 t 는 375 MPa | | [카드 산술 · 하중 범위 인쇄 SI p.2] |
| pellet 밀도 산술 | ~100 mg / (0.7854 cm² × 0.080 cm) = 1.59 g cm⁻³ = 결정 밀도의 **107 %** | | [카드 산술] → §14 원문 내부 불일치 후보 |
| σ d- 막 | **4.56 × 10⁻⁴ S cm⁻¹** | 25 °C · 코인셀 · 513 μm · 2.0106 cm² (∅16 mm) · 0.8 MPa · GF/A 함침 · 90 °C 용융 | [인쇄 p.1148 · S24 캡션] |
| 막 저항 검산 | 0.0513 / (4.56 × 10⁻⁴ × 2.0106) = 56 Ω | | [카드 산술] · 그림 절편 ≈55 Ω [판독 · 쪽 그림 S24B · ±5 Ω] ✓ |
| Ea 실험 | **0.339 eV** | ln σ = −Ea/k_B · 1/T + ln σ₀ | [인쇄 p.1148 · S25 캡션 SI p.41] |
| Arrhenius 온도 | 1/353 … 1/268 K⁻¹ (80 → −5 °C) | 두 계열 (진한 · 연한 주황) · 계열 뜻 [미확인] | [인쇄 그림 안 축 라벨 · 쪽 그림 S25] |
| S25 양 끝 | ≈5.5 × 10⁻³ S cm⁻¹ (353 K) · ≈1.3 × 10⁻⁴ (268 K) · 298 K 두 점 ≈5–7 × 10⁻⁴ | | [판독 · 쪽 그림 S25 · 로그 눈금 · ±30 %] |
| 양 끝 기울기 | ln(5.5e-3/1.3e-4) · k_B / (1/268 − 1/353) = 3.745 × 8.617 × 10⁻⁵ / 8.985 × 10⁻⁴ ≈ 0.36 eV (0.339 와 판독 오차 안) | | [카드 산술 · 판독값] |
| Ea 를 σT 규약으로 | 0.339 + k_B × 304.7 K (1/T 중점) = **≈0.365 eV** | AIMD (S13) 는 ln σT 규약이다 | [카드 산술] |
| 증가 배수 | 막/pristine = 1916 배 (10^3.28) · pellet/pristine = 950 배 (10^2.98) | 원문: "nearly three orders of magnitude" | [카드 산술] |
| 액체 대조 σ | 1 M LiDFOB/ADN 2.07 × 10⁻³ · 포화 액체 1.18 × 10⁻³ S cm⁻¹ (25 °C) | | [인쇄 그림 안 글자 · 쪽 그림 S28] |
| 막 vs 포화 액체 | 포화 액체가 막보다 2.6 배 높다 | | [카드 산술] |

### 3c. 이온 전도 — 계산 (DFT · AIMD · NEB)

| 양 | 값 | 조건 | 표지 · 위치 |
|---|---|---|---|
| pristine NEB 장벽 | 본문 ">1 eV" · S8 캡션 "~3 eV" | 2×1×2 · 208 원자 · PBE-D3 · 경로 2 개 (주황 · 빨강) | [인쇄 p.1147 · S8 캡션] |
| pristine NEB 곡선 | 주황: 최대 ≈3.1 eV @ 이미지 4 · 빨강: 최대 ≈3.2 eV @ 이미지 7 · 이미지 1 ≈1.05 · 2 ≈1.6 · 3 ≈2.5 · 끝 (11) ≈0.1 eV | | [판독 · 쪽 그림 S8C · y 눈금 0.5 eV · ±0.1] |
| 최소 에너지 경로 (S9) | 최대 ≈3.1 eV @ 이미지 4 (TS) · 이미지 5–7 ≈2.8–2.95 평탄 · 8 ≈2.5 · 9 ≈1.7 · 10 ≈1.05 · 11 ≈0 | IS 0 · pre-TS 3 · TS 4 · post-TS 5 · late 8 · FS 11 | [판독 · 쪽 그림 S9B · ±0.1] · [인쇄 S9 캡션] |
| O–O–F 면적 | 3.72 Å² (pristine) → 4.398 Å² (mode I) = +18 % | | [인쇄 S11 캡션 SI p.27] · [카드 산술 4.398/3.72 = 1.182] |
| Li–F 거리 (S11) | 1.303 Å → 1.49 Å | 정의 없음 | [인쇄 S11 캡션] → §14 (물리적으로 의심) |
| mode I NEB | 최대 ≈0.8 eV @ 이미지 5 · 이미지 4 ≈0.7 · 6 ≈0.6 · 9 ≈0.0 · 11 ≈0.08 | "dynamic gate opening" | [판독 · 쪽 그림 S11 · ±0.1] |
| mode II NEB | 최대 ≈1.2 eV @ 이미지 4 · 5 ≈1.15 · 6–7 ≈1.0 · 9 ≈0.25 · 11 ≈0.08 | "static gate widening" | [판독 · 쪽 그림 S11 · ±0.1] |
| 본문 비율 진술 | "roughly one-quarter" (mode I) · "about one-third" (mode II) | | [인쇄 p.1147] — 판독 비 0.8/3.1 = 0.26 · 1.2/3.1 = 0.39 [카드 산술] |
| d-ADN NEB (Fig. 2E) | **0.28 eV** | 이미지: 0 → 0 · 1 ≈30 · 2 ≈165 · 3 ≈262 · **4 ≈288 (최대)** · 5 ≈257 · 6 ≈178 · 7 ≈175 · 8 ≈207 (둘째 언덕) · 9 ≈95 · 10 ≈60 · 11 ≈42 meV | [인쇄 그림 안 글자 Fig. 2E] · [판독 Fig. 2E 크롭 · y 눈금 200 meV · ±10 meV] |
| DFOB 회전 에너지 | "~150 meV per DFOB" (본문) · S10C: 부분 회전 ≈0.15–0.20 · 집단 기울임 ≈0.41 · 정렬 0 eV/f.u. · 캡션 "~5 meV per atom" | 0 K · f_rot = N_reoriented/4 per layer | [인쇄 p.1147 · S10 캡션] · [판독 · 쪽 그림 S10C · y 눈금 0.1 · ±0.02] |
| 정규화 검산 | 0.15 eV/f.u. ÷ 26 원자 = 5.8 meV/atom → 캡션 "~5 meV/atom" 은 **셀 전체를 f.u. 로 나눈 값** 과 맞는다 | 회전한 DFOB 하나당 비용은 f_rot 에 따라 0.15–1.2 eV 로 달라진다 (§14) | [카드 산술] |
| Boltzmann 인자 (0.15 eV) | 353 K: e^(−4.93) = 7.2 × 10⁻³ · 298 K: e^(−5.84) = 2.9 × 10⁻³ | | [카드 산술] |
| AIMD Ea (d-) | **0.274 ± 0.025 eV** | ln(σT) 맞춤 · ± = 기울기 표준오차 ("not a 95% confidence interval") | [인쇄 p.1148 · 그림 안 글자 S13] |
| AIMD σ₃₀₀ | **1.21 × 10⁻³ S cm⁻¹** | 300 K 외삽 · "beyond the simulated temperature range" | [인쇄 · S13 캡션] |
| S13 점 | 1000/T ≈ 1.0 · 1.25 · 1.43 · 2.0 (1000 · 800 · 700 · 500 K) · ln(σT) ≈ 6.35 · 5.5 · 5.3 · 3.1 · 오차 막대 ±0.15–0.25 | | [판독 · 쪽 그림 S13 · y 눈금 1 · ±0.1] |
| 기울기 검산 | 0.274 eV / (k_B × 1000) = 3.18 per (1000/T). 500 → 1000 K 판독 차는 3.25 ✓ | | [카드 산술] |
| 외삽 폭 | 500 K → 300 K: Δ(1000/T) = 1.33 → σT 가 69 배 줄어든다 | | [카드 산술] |
| D 환산 (원문에 D 인쇄 없음) | 600 K: ≈1.0 × 10⁻⁵ cm² s⁻¹ · 300 K (σ₃₀₀ 로): ≈5.5 × 10⁻⁸ cm² s⁻¹ | 가정: n = 전 Li (3.56 × 10²¹ cm⁻³) · Haven 비 1 · 식 D = σk_BT/(nq²) | [카드 산술 · S13 판독 맞춤선 사용] — 원문 값 아님 |
| 계산 vs 실험 | σ: 1.21 × 10⁻³ / 4.56 × 10⁻⁴ = 2.65 배 · Ea: 0.274 vs 0.339 (규약 맞추면 0.365) → 차 0.065 (0.091) eV | 원문: "close agreement" | [카드 산술] |
| AIMD 셀 vs 실험 격자 | NEB 초격자 a 12.24 / c 12.83 Å vs 2a = 12.418 / 2c = 12.538 Å → PBE-D3 이완 격자 a −1.4 % · c +2.3 % | 원문은 이완 격자를 따로 적지 않았다 | [인쇄 SI p.5] · [카드 산술] |
| CN_eff (S23) | 정렬: d_Li–F 2.05 Å · CN_eff 5 / 무질서: 2.52 Å · 4 / 회전 무질서: 3.63 Å · 4 | Li–X (X = O, N, F) 거리로 셈 | [인쇄 S23 캡션 SI p.39] |

### 3d. 전기화학 창 · Li 금속 계면

| 양 | 값 | 조건 | 표지 · 위치 |
|---|---|---|---|
| 창 (본문) | **0 to 5.1 V** vs Li/Li⁺ | LSV 0.1 mV s⁻¹ | [인쇄 p.1146 · p.1149] |
| 산화 onset | d- 5.1 V · 1 M 과 포화 액체 "4.4 V for both" | onset 판정 기준 [미확인] | [인쇄 p.1149 · 그림 안 글자 Fig. 3F (4.4 V · 5.1 V)] |
| Fig. 3F 곡선 | 1 M: ≈4.7 V 부터 오름 · ≈5.3 V 봉우리 · 5.45 V 에서 90 μA cm⁻² 초과 / 포화: ≈5.0 V 부터 · ≈5.55 V 봉우리 ≈75 / d-: ≈5.4 V 까지 평평 · 5.75 V 에서 ≈30 μA cm⁻² / x 축 ≈5.8 V 에서 끝남 | | [판독 Fig. 3F 크롭 · x 눈금 1 V · ±0.1 V · y 눈금 45 μA cm⁻²] |
| 부동 Li‖SUS | 4.9 · 5.0 · 5.1 V 각 48 h. d- 정상 전류 < 0.5 μA cm⁻² (판독 ≈0.15–0.3) / 포화 액체 ≈30 h 에 최대 ≈140 → 5.0 V 시작 ≈110 → 150 h 에 ≈20 μA cm⁻² | 앞단 LSV 0.1 mV s⁻¹ (OCV → 4.9 V) | [인쇄 S29 캡션] · [판독 · 쪽 그림 S29 · ±10 %] |
| 부동 Li‖LCO | 4.3 V 까지 0.1C 충전 → 4.4–5.0 V 단계 유지. d- "< 5 μA cm⁻²" (4.9 V 까지) / 포화 "approximately 50–70 μA cm⁻²" (4.9 · 5.0 V) | | [인쇄 S30 캡션] |
| S30 판독 | d-: 4.4–4.9 V 구간이 점선 10 μA cm⁻² 아래 · **5.0 V 단계는 점선 위 ≈12 → ≈10 μA cm⁻²** / 포화: 4.8 V ≈15–20 · 4.9 V ≈30–50 · 5.0 V ≈60–72 | 단계당 ≈10 h | [판독 · 쪽 그림 S30 · ±3 μA cm⁻²] |
| CV (Fig. 3G) | −0.2 → 4.9 V · 0.1 mV s⁻¹ · 3 사이클이 겹친다. 석출 −180 μA cm⁻² @ −0.2 V · 산화 (stripping) 봉우리 ≈150 μA cm⁻² @ ≈0.1 V · 0.5 V 위로는 삽입 그림 ±4 μA cm⁻² 안에서 평평 | | [인쇄 SI p.3] · [판독 Fig. 3G 크롭 · ±10 μA cm⁻²] |
| 포화 액체 CV (S31) | 석출 ≈ −900 · 산화 봉우리 ≈ +1700 μA cm⁻² · 저전위에서 들쭉날쭉 · 4.1–4.9 V 삽입 그림에서 ≈4 μA cm⁻² 까지 오름 | | [판독 · 쪽 그림 S31] |
| CE (Li‖Cu) | **99.31 %** (d-) vs 90.52 % (포화) | PNNL 법 (ref 51) · 전류 · 용량 [미확인] · 전체 ≈200 h | [인쇄 p.1149 · S32] |
| Li‖Li 0.1 mA cm⁻² · 0.1 mAh cm⁻² | d- ">3000 hours without short-circuiting" · 삽입 그림 2001–2003 h ±≈0.017 V · 3028–3030 h 에 **'Short-circuit' 화살표 (≈3029 h)** / 포화 액체 ≈302.5 h 단락 | | [인쇄 p.1149] · [판독 Fig. 3H 크롭 삽입 · ±0.5 h · ±0.003 V] |
| Li‖Li 0.8 mA cm⁻² · 0.8 mAh cm⁻² | 포화 "after 180 hours" 단락 (삽입 ≈185 h) · d- "as high as 1500 hours" (삽입 ≈1502 h 'Short-circuit') · 601–603 h ±≈0.07 V · 1501 h ±≈0.12 V | 용융 함침 후 | [인쇄 S33 캡션] · [판독 · 쪽 그림 S33] |
| Li‖Li 1 mA cm⁻² · 1 mAh cm⁻² | 포화 "after 50 hours" · d- "as high as 1000 hours" (삽입 1063–1069 h 'Short-circuit', x 축 ≈1070 h) · 501–507 h ±≈0.07 V · ≈1065 h ±≈0.15–0.18 V | | [인쇄 S34 캡션] · [판독 · 쪽 그림 S34] |
| 저항 산술 (막 ~500 μm 가정) | bulk ASR = 0.05 / 4.56 × 10⁻⁴ = 110 Ω cm² → 0.1 mA cm⁻² 에서 11 mV · 0.8 에서 88 mV · 1 에서 110 mV (판독 ≈17 · ≈70 · ≈70–80 mV — 같은 자릿수) | Li‖Li 막 두께 [미확인] | [카드 산술] |
| R_ct (Li‖Li, 0.1 mA cm⁻²) | d- 116 → 103 Ω · 포화 103 → 277 Ω | 0 · 6 · 20 · 50 · 100 h | [인쇄 S36 캡션] |
| SEI 두께 | 포화 ~10 μm (0.2 mA cm⁻², 100 h · O · F 풍부) · d- ~2 μm (0.2 mA cm⁻², **500 h** · N · F · O 풍부) | 순환 시간이 다르다 | [인쇄 S37 · S38 캡션] |
| SEI 성분 | 포화: C=N–R · B–F 우세 / d-: LiF · Li₃N | Li‖Li 50 h · 0.2 mA cm⁻² | [인쇄 S35 캡션 · Note 7] |

### 3e. 양극 · 셀 성능

| 양 | 값 | 조건 | 표지 · 위치 |
|---|---|---|---|
| 상한 전압별 용량 | 4.2 → 4.9 V 에서 **132.2 → ~250 mA·h g⁻¹** · "without a noticeable reduction in CE" · 중간 단계는 0.1 V 당 ≈15–20 mA·h g⁻¹ 로 거의 고르게 증가 | 0.2C · 용융 함침 | [인쇄 p.1150 · Fig. 4A] · [판독 · 쪽 그림 Fig. 4A · ±10] |
| 4.6 V 장기 | "6000 cycles even at 2C with an average CE of ~99.98%" · 초록 "~80% capacity after 5900 cycles" · Table S3 85 %/4501 · 판독 시작 ≈175 → 6000 사이클 ≈145 mA·h g⁻¹ | 2C · 3.0–4.6 V · 0.8 MPa · RT | [인쇄 p.1146 · p.1150 · Table S3] · [판독 · 쪽 그림 Fig. 4B · ±10] |
| 4.9 V 장기 | "retained 80% capacity across 650 cycles" · Table S3 85 %/504 · 판독 ≈200 → ≈165 | 2C · 3.0–4.9 V | [인쇄 p.1150 · Table S3] · [판독 · 쪽 그림 Fig. 4D] |
| 4.5 · 4.7 · 4.8 V | 4.5: 7210 사이클 80.0 % · CE 99.99 % / 4.7: 3900 · 80.0 % · 99.97 % / 4.8: 1680 · 80.3 % · 99.95 %. Table S3 85 % 시점: 6070 · 3039 · 1361 | 2C | [인쇄 S39–S41 캡션 · Table S3] |
| 포화 액체 대조 | 4.5 V 570 사이클 (80.6 %) · 4.7 V 320 (80.1 %) · 4.8 V 170 (80.1 %) · 4.6 · 4.9 V 는 그림에서 수백 사이클 안에 붕괴 | 같은 2C | [인쇄 S39–S41 캡션] · [판독 · 쪽 그림 Fig. 4B · D] |
| 감쇠 선형성 검산 | 85 % 시점에서 선형 외삽한 80 % 시점: 4.6 V 6001 (보고 5900) · 4.7 V 4052 (3900) · 4.8 V 1815 (1680) · 4.9 V 672 (650) · 4.5 V 8093 (7210) → 보고값이 조금 빠르다 = 감쇠가 약간 가속된다. 서로 모순은 없다 | | [카드 산술] |
| 속도 | 228 (0.5C) → 156.6 mA·h g⁻¹ (10C) = ~69 % (검산 156.6/228 = 0.687 ✓) · 다시 1C 로 ≈210 | 3.0–4.9 V · **전해질 30 μm** | [인쇄 p.1150 · SI p.3] · [판독 · 쪽 그림 Fig. 4F] |
| 파우치 | 1.6 mA·h cm⁻² · ~80 % / 200 사이클 · 0.5C · 3.0–4.9 V · **8.23 × 10⁻² MPa (= 82.3 kPa)** · LCO 7.05 mg cm⁻² · Li 50 μm · 75 Wh kg⁻¹ · N/P 6.6 | 압력 = pressure-sensitive resistor sensor | [인쇄 p.1151 · SI p.3 · 그림 안 글자 Fig. 4H] |
| 파우치 검산 | 1.6 / 7.05 = 227 mA·h g⁻¹ → 0.5C 의 228 과 맞는다 (7.05 는 활물질 로딩으로 보인다) | | [카드 산술] |
| 코인셀 면용량 | 1.6 mg cm⁻² × ≈250 mA·h g⁻¹ ≈ 0.40 mA·h cm⁻² (4.9 V · 0.2C) | 1C 의 정의 [미확인] | [카드 산술] |
| LFP | 93.3 % · CE 99.97 % · 800 사이클 · 2C · 2.8–4.0 V · "capacity loss of 3.8 mAh g⁻¹ … from the 5th to the 800th cycle" · 판독 ≈120–125 mA·h g⁻¹ 로 평탄 | | [인쇄 p.1151 · S49 캡션] · [판독 · 쪽 그림 S49B] → 기준 사이클 혼용 (§14) |
| CEI | 포화 "up to 8 nm" · d- "2-3 nm" | LCO 50 사이클 · 1C · 3.0–4.9 V | [인쇄 S42 캡션 · p.1150] |
| 용융 함침 전후 bulk 저항 | **110.8 → 49.3 Ω** | Li\|d-\|LCO | [인쇄 SI Note 6 p.14] |
| 외압 비교 (Fig. 4J · Table S3) | 이 연구 0.8 MPa vs 문헌 20 · 20 · 70 · 125 · 125 · 150 · 20 · 50 · 100 MPa | | [인쇄 Table S3] |

### 3f. 열 · 분광 · 구조 진단

| 양 | 값 | 표지 · 위치 |
|---|---|---|
| 녹는점 | DSC 표지 85.2 °C (승온 흡열 시작부) · 흡열 봉우리 ≈97 °C · 냉각 결정화 (발열) ≈43 °C · DTA 흡열 "approximately 85 °C" | [인쇄 그림 안 글자 · 쪽 그림 S26A] · [판독 · 쪽 그림 S26A · ±3 °C] · [인쇄 S26 캡션] |
| 열무게 | "negligible thermal weight loss before 160 °C" · 둘째 흡열 ≈290 °C · 400 °C 잔량 ≈20 % | [인쇄 S26 캡션] · [판독 · 쪽 그림 S26B · ±3 %] |
| 잔량 검산 | ADN 질량분율 108.14/251.91 = 42.9 % → ADN 만 날아가면 잔량 57 % 여야 한다. 판독 ≈20 % → LiDFOB 분해분이 더 있다 | [카드 산술] |
| in situ XRD | 30 → 85 °C · 5 °C 간격 · 2 K min⁻¹ · 온도당 1 분 유지 + 30 초 노출 · 85 °C 는 도달 후 1 분 · 2.5 분에 두 번 측정 · 봉우리 위치 유지 · (120)/(12-1) 세기 역전 | [인쇄 S14 캡션 · p.1148] |
| Raman (S5) | 자유 ADN C≡N 2249 cm⁻¹ · Li 배위 ADN 2270–2275 · ADN-LiDFOB 와 d- 는 2274 단일 봉우리 · DFOB C=O "asymmetric" 1766 → 1770 · "symmetric" 1804 → 1797 | [인쇄 S5 캡션] |
| Raman (S21) | 활성화 후 줄어드는 띠: F–B–F torsion 358 · F–B–F out-of-phase bend 382 · B–F scissoring 632 · B–F stretching 861 · C–C symmetric stretch 1446 cm⁻¹ | [인쇄 S21 캡션] |
| ⁶Li NMR (S22) | −0.95 ppm 단일선 → −0.96 · −0.81 ppm 두 줄로 갈라지며 넓어짐 · MAS 7 kHz · 4 mm · LiCl 기준 | [인쇄 S22 캡션 · 그림 안 글자 · SI p.5] |
| PDF (S6) | "~1.25 Å" (C≡N 1.2) · "~1.5 Å" (B–O 1.51 · C–C 1.53) · "~2.3 Å" (O···O 2.28) | [인쇄 S6 캡션] |
| 구조인자 분해 (S17) | §5.4 표 | [인쇄 · 그림 안 표 · 쪽 그림 S17] |

### 3g. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

- LLZO σ 3 × 10⁻⁴ S cm⁻¹ (ref 35, Murugan 2007 *Angew.* 46, 7778–7781) [인쇄 p.1148].
- Table S3 의 무기 SSE + LCO 셀 9 건 (refs 42–50) [인쇄 SI p.68]:

| 음극 | 전해질 | 상한 전압 | 85 %/사이클 | 온도 | 외압 | ref |
|---|---|---|---|---|---|---|
| Li-In | Li₆PS₅Cl (인산처리 LCO) | 4.3 V | 85 %/332 | RT | 20 MPa | 42 |
| Li-In | Li₆PS₅Cl (H₂ 처리 LCO) | 4.3 V | 85 %/165 | RT | 20 MPa | 43 |
| Li-In | Li₁₀GeP₂S₁₂ | 4.2 V | 85 %/10 | "/" | 70 MPa | 44 |
| Li-In | Li₂ZrCl₆ | 4.2 V | 85 %/170 | RT | 125 MPa | 45 |
| Li-In | Li₃₋ₓY₁₋ₓHfₓCl₆ | 4.2 V | 85 %/30 | 30 °C | 125 MPa | 46 |
| Li-In | Li₂ZrCl₅.₆F₀.₄ | 4.32 V | 85 %/37 | 30 °C | 150 MPa | 47 |
| Li | β-Li₃N + Li₃YCl₆ + Li₃InCl₆ | 4.2 V | 85 %/3450 | RT | 20 MPa | 48 |
| Li-In | Li₁₀GeP₂S₁₂ + Li₂.₅Yb₀.₅Zr₀.₅Cl₆ | 4.5 V | 85 %/35 | RT | 50 MPa | 49 |
| Li-In | Li₆PS₅Cl + Li₂.₃ZrCl₆.₁F₀.₂ | 4.8 V | 85 %/66 | 30 °C | 100 MPa | 50 |

- 표에 활물질 로딩 · C 율 칸이 없다 → 벤치마크 비교가 공정한지 판단할 수 없다 (§10).

---

## 4. 재료 & 방법 — 같은 실험을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 재료 [인쇄 SI p.2]

| 재료 | 공급처 · 등급 | 비고 |
|---|---|---|
| LiDFOB | K.F. 99.9 % · Sigma-Aldrich 99.9 % | |
| ADN | Alfa 99 % · Sigma-Aldrich 99 % | |
| NMP | Sigma-Aldrich 99.5 % | |
| 유리섬유 | Whatman GF/A, 0.26 mm | |
| 셀룰로스 막 | Toray, 30 μm | |
| LiCoO₂ | Xiamen Tungsten | 등급 · 입자 크기 · 도핑 [미확인] |
| LiFePO₄ | Canrd | |
| Li 박 | Canrd 또는 Wellcos | 두께 (파우치 외) [미확인] |
| Al 박 | Canrd, 25 μm | |
| SUS 집전체 | LK Lab Korea | |
| PVDF · Super P | TEDIA | |

모든 시약은 추가 정제 없이 썼다.

### 4b. 합성 · 무질서화 · 막

| 단계 | 조건 | 표지 · 위치 |
|---|---|---|
| 분위기 (공통) | Ar 글러브박스 · O₂ < 0.1 ppm · H₂O < 0.1 ppm | [인쇄 SI p.2] |
| ADN-LiDFOB (pristine) | ① LiDFOB 1.15 g (8.0 mmol) + ADN 2 mL (17.6 mmol) → 90 °C 에서 완전히 녹임 ② 자연 냉각 ~50 °C 에서 결정 석출 ③ 여과 ④ 디에틸에터로 5 회 세척 ⑤ 진공 건조 ("loose, completely dry powder") | [인쇄 SI p.2] |
| d-ADN-LiDFOB | 10 분 분쇄 → "repeatedly heated at 80 °C for 20 minutes (or directly heated up to 90 °C until molten)" → 상온 냉각. 반복 횟수 [미확인] · 냉각 속도 [미확인] | [인쇄 SI p.2 · p.1148 ("80°C for 20 min")] |
| 막 | ① 기재 (GF/A 또는 셀룰로스) 를 진공 90 °C · 24 h 건조 ② d- 분말 1.0 g 을 20 mL 바이알에서 90 °C 로 녹임 ("homogeneous, viscous melt") ③ 기재를 완전히 담금 ④ 넘친 액을 긁어냄 ⑤ 굳기 전에 성형 가능 ⑥ 자연 냉각 | [인쇄 SI p.2 · Fig. S1] |
| 결정 (SCXRD 용) | 90 °C 가열 용액을 자연 냉각 · 모액에 담근 채 편광 현미경 (LWT690LPT) 으로 확인 | [인쇄 SI p.9 · S3 캡션] |

### 4c. 셀 조립 [인쇄 SI p.3]

**양극**:
- 활물질 : Super P : PVDF = **8 : 1 : 1** (질량) · NMP 슬러리 · Al 박에 코팅
- 로딩 **1.6 mg cm⁻²**
- 양극 두께 · 밀도 · 압착 조건 [미확인]

**코인셀**:
- CR2032
- d- 두께: 전지 사이클용 **~500 μm** · 속도 시험용 **30 μm**
- 전극 면적 [미확인] · 외압 0.8 MPa 의 측정 방법 [미확인]

**용융 함침**:
- 막을 90 °C 로 가열 ("plastic, molten state")
- Li 음극과 압착된 양극에 빠르게 붙임
- 셀을 **90 °C 에서 4 h** 유지
- Li‖Li · Li‖Cu · Li‖SUS 셀도 비슷한 절차로 만들었다.

**파우치**:
- 상용 LCO 7.05 mg cm⁻² · Li 50 μm · 75 Wh kg⁻¹ · N/P 6.6
- 외압 8.23 × 10⁻² MPa (pressure-sensitive resistor sensor, ref 53)

**액체 대조**:
- 포화 액체 = **1.7 M** LiDFOB in ADN ("saturated at 25 °C") + GF/A · Li 음극
- 몰농도 (M) 이므로 용해 한계 1.79 mol kg⁻¹ (몰랄) 과 단위가 다르다. 용액 밀도가 없어 환산할 수 없다.

**시험 장비**: LAND · 25 °C (고체 · 액체 셀 모두).

### 4d. 전기화학 측정 [인쇄 SI p.2–3]

**EIS**:
- BioLogic VSP-300 · 0.1 Hz–7 MHz · 진폭 10 mV
- 등가회로 (R1‖Q1) + Q2 · EC-Lab 으로 맞춤

**pellet**:
- PEEK 몰드 · 분말 ~100 mg
- 하중 0.01–3 t 에서 측정 ("to minimize the contribution of residual voids") — 보고값은 1.249 MPa (= 0.01 t)

**막 EIS**:
- 유리섬유 막이 다공 지지체 역할 ("suppress extrusion of the molten electrolyte under pressure")
- SUS 집전체 사이 · 코인셀
- "All EIS measurements were performed after cooling the cell to 25 °C"

**LSV · CV**:
- BioLogic 다채널
- LSV: OCV → 6 V · OCV → −0.2 V
- CV: −0.2–4.9 V
- 주사 속도 모두 0.1 mV s⁻¹
- 작업 전극 [미확인] (S29 · S30 은 Li‖SUS · Li‖LCO)

**CE**: PNNL protocol (ref 51 Adams 2018 *Adv. Energy Mater.* 8, 1702097) 의 평균값. 조건 [미확인].

**DRT**: DRT tools (ref 52 Lu 2022 *Joule* 6, 1172–1198).

**부동 시험**:
- Li‖SUS: 4.9 · 5.0 · 5.1 V 각 48 h
- Li‖LCO: 4.3 V 까지 0.1C 충전 → 4.4–5.0 V 단계 유지

### 4e. 구조 · 분광 분석 [인쇄 SI p.5–6]

| 기법 | 장비 · 조건 |
|---|---|
| in situ XRD | SPring-8 BL02B2 · λ = 0.4963587 Å · 0.5 mm 붕규산 모세관 (밀봉) · 2 K min⁻¹ · 온도당 1.5 분 |
| ex situ XRD | Bruker · Cu Kα 1.5406 Å · 기밀 홀더 |
| Raman | Bruker SENTERRA II · 633 nm · 유리판 사이 밀봉 |
| PDF | SPring-8 BL04B2 · 분석 ref 66 · 모의 ADDIE (ORNL) |
| SCXRD | Bruker APEX II · Mo Kα 0.71073 Å · 175(2) K · SHELXT/Olex2 · F² 전행렬 최소제곱 · Li 는 차 Fourier + BVS 로 배정 · H 는 riding |
| ⁶Li MAS NMR | Bruker AVANCE III · 4 mm · 7 kHz · LiCl 기준 · Teflon 밀봉 |
| TGA | STA449 · 25–400 °C · N₂ · 10 K min⁻¹ |
| DSC | DSC 214 Polyma · 10 K min⁻¹ |
| SEM/EDS | Thermo Quattro S · 진공 이송 |
| HAADF-STEM | Titan G2 60-300 · 300 kV · Super-X |
| FIB | Helios G4 FX |
| XAS (Co K) | SSRF BL13SSW · Athena |
| XPS | Escalab Xi⁺ · Al Kα 1486.6 eV · C 1s 284.8 eV 보정 · 진공 연결 |
| TOF-SIMS | ION-TOF M6 · Bi₃⁺ 30 kV (100 × 100 μm²) · Cs⁺ 1 kV 식각 (400 × 400 μm²) |

### 4f. 계산 → §8

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 농도 지도 · 결정 (`Fig. 1` · `Fig. S1`–`S6` · `Table S1`–`S2` · Note 1–2 · p.1146–1147)

**`Fig. 1A`** (크롭으로 봄 · 개념도). 네 가지 과제가 그려져 있다.
- 양극 계면 void · 외압 계기판 (빨강 = "Max.", Li-MOF 는 0 근처) · 0–5 V 창 막대 (Cathode · Li-MOF · Li) · 확장성.
- **확장성 패널의 롤투롤 그림** (Substrate → Li-MOF Melting → Casting → Cooling → Solid electrolyte membrane) 은 **개념도다.** 원문에서 실제로 보인 것은 칼날 도포 (blading) · 자르기 (`Fig. S1`) 와 사진 (`Fig. 3B`) 뿐이다.

**`Fig. 1B`** (크롭으로 봄). 농도 축은 Pure ADN → 1 m … 5 m 에서 끊기고 → 9 m 로 이어진다.
- 인쇄 표지: "Solubility limit (25 °C)" 1.79 m · "ADN:LiDFOB=1:1 (molar ratio)" 9.25 m.
- 가운데 상자 "Super-saturated LiDFOB in ADN" (≈3–4 m 위치) 에 "Thermally induced solubility" → "Cooling induced crystallization" 화살표가 붙어 있다.
- 사진: 1 m 은 투명 액체 · 결정은 흰 분말.
- 9.25 m 은 1:1 몰비에서 나오는 값과 정확히 같다 [카드 산술 §3a].

**`Fig. 1C`·`1D`** (크롭으로 봄).
- b 축으로 LiDFOB 층 (노랑) / ADN 층 (청록) 이 번갈아 있다.
- D 는 LiDFOB 층 안 Li 팔면체의 2D 배열이다.
- 원문: "In the LiDFOB layer, each lithium ion adopted an octahedral coordination environment comprising O and F donors from three DFOB anions and N donors from two ADN molecules (Fig. 1D)." (p.1146–1147)
- Table S2 좌표로 계산한 거리 [카드 산술 §3a]: Li–N 2.11 ×2 · Li–O4 2.19 ×2 · Li–F1 2.14 · **Li–F2 2.50 Å**. 다섯 개는 짧고 하나는 길다 → 찌그러진 팔면체다. 이 결과는 S23 의 정렬 DFT 모형 "CN_eff = 5" 와 맞는다. 긴 Li–F2 를 셈에서 뺀 결과로 읽힌다 (S23 은 2.52 Å 를 "weakly coordinated … at the boundary" 라고 부른다).

**`Fig. 1E`** (크롭 · 두 패널).
- 위: 실험 방사광 (λ 0.496 Å) · 그림 안 글자 a = 6.209(10) · c = 6.269(9) · b = 15.710(2) Å [인쇄].
- 아래: CIF 모의.
- [판독 · 세로축 a.u. 눈금 없음 · 최대 봉우리 대비 높이 · ±0.05]:
  - **실험**: 최대 ≈3.6° (= (020), §3a 검산 3.62°) 1.00 · ≈6.2° (120) ≈0.58 · ≈6.55° (12-1) ≈0.36 · ≈7.7° ≈0.31 · ≈8.15° ≈0.37 · ≈8.35° ≈0.28 · ≈8.65° ≈0.22 · ≈10.55° ≈0.24 · ≈4.8° ≈0.08.
  - **모의**: 3.6° 1.00 · 6.2° ≈0.69 · 6.55° ≈0.29 · 7.7° ≈0.20 · 8.15° ≈0.36 · 8.35° ≈0.31 · 4.8° ≈0.15.
  - **관측**: I(12-1)/I(120) 가 실험 ≈0.62 · 모의 ≈0.42 다. 상온 실험 패턴이 이미 모의보다 (12-1) 쪽으로 기울어 있다 (`Fig. 2F` 30 °C 와 같은 경향). 원문은 "agree well" 이라고만 썼다.

**`Fig. S2`** (크롭 · 세 패널).
- ADN-LiDFOB: 최대 ≈3.6° · 그다음 ≈6.2 · 6.55 · 7.7 · 8.15 · 8.35 · 8.65 · 10.55° 에 봉우리 · 4.8–5.5° 와 12–13° 에 작은 봉우리.
- LiDFOB 원료: **최대 ≈6.85°** (그 옆 ≈6.7° 작은 봉우리) · ≈9.05° · ≈10.25–10.35° (겹봉우리) · ≈10.9° · ≈12.8°.
- ADN (액체): ≈6.9° 를 중심으로 넓은 언덕 하나.
- [판독 · x 눈금 2.5° (작은 눈금 1.25°) · ±0.1°].
- **관측**: ADN-LiDFOB 패턴에 LiDFOB 최대 반사 (≈6.85°) 가 없다 → 원료 염이 남지 않았다는 주장과 맞다. 9.05 · 10.3° 근처는 두 상이 겹쳐 판별에 쓸 수 없다.

**`Fig. S3`** (캡션 + 그림 안 치수 글자): 결정 투명 · 원기둥형 · 0.1 mm 급 (§3a).

**`Fig. S4`** (캡션만): 차전하밀도 그림이다. ADN-LiDFOB 는 Li–음이온 직접 결합이다. 비교 대상인 Li(FSA)(SN)₂ (ref 24) · (ADN)₂LiPF₆ (ref 15) · Li(GLN)₂BF₄ (ref 14) 는 Li 가 중성 분자에만 배위된다. 정량값은 없다.

**`Fig. S5`** (크롭 · Raman 1750–3020 cm⁻¹) [판독 · x 눈금 300 cm⁻¹ (작은 눈금 100) · ±15 cm⁻¹]:
- **ADN**: ≈2250 (C≡N, 인쇄 2249) · ≈2940 (최대 C–H) · ≈2880 · ≈2970 어깨.
- **포화 액체**: ≈2250 주봉 + ≈2275 어깨 (배위 ADN · 인쇄 2270–2275) · 1800–2200 에 기울어진 바탕 (형광으로 보임 · 원문 언급 없음).
- **LiDFOB**: ≈1770 · ≈1805 두 작은 봉우리 · 나머지는 평평.
- **ADN-LiDFOB**: ≈1770 · ≈1800 · **≈2275 단일 C≡N** · ≈2950 날카로운 최대 + ≈2975 · ≈2880.
- **d-ADN-LiDFOB**: ADN-LiDFOB 와 위치가 같다.
- **관측**: 결정 두 시료에 2249 자유 ADN 봉우리가 없다 → "absence of residual free ADN" [인쇄 S5 캡션] 과 맞다.

**`Fig. S6`** (크롭 · G(r) 두 패널) [판독 · x 눈금 1 Å (작은 눈금 0.25) · ±0.05 Å · 세로 a.u.]:
- **측정 (상온)**: 극소 ≈0.97 · ≈1.25 어깨 · ≈1.47 극대 · ≈1.75 극소 · ≈1.9 작은 극대 · ≈2.0 극소 · **≈2.33 최대** · ≈2.65 극소 · ≈3.45 극대 · ≈3.75 극소 · ≈3.95 · ≈4.38 극대 · ≈4.9 극소.
- **모의 (CIF · ADDIE)**: ≈0.9 극소 · ≈1.25–1.45 평평한 쌍봉 · ≈1.9 극소 · ≈2.38 극대 · ≈2.8 극소 · **≈3.5 최대** · ≈3.75 극소 · ≈3.9 어깨 · ≈4.42 극대 · ≈4.9 극소.
- **관측**: 봉우리 위치는 대부분 0.05 Å 안에서 맞다. 그러나 **상대 세기가 다르다** — 측정은 2.33 Å, 모의는 3.5 Å 가 최대다. 측정의 1.9 Å 작은 극대는 모의에 없다. 원문 표현은 "consistent" (정성 일치) 다.

**`Table S1`**: 정성 선별 (§2). 원문: "These observations are based on preliminary qualitative screening under the processing conditions used in this study." [인쇄 SI p.66]

### 5.2 pristine 의 느린 전도 (`Fig. S7`–`S9` · Note 3 · p.1147)

- **관측**: σ = 2.38 × 10⁻⁷ S cm⁻¹ [인쇄]. `Fig. S7` 에는 반원 하나 + 막힘 꼬리가 보인다 (§3b 판독). 원문은 "Contrary to this expectation, however, the measured ionic conductivity was unexpectedly low despite the apparently continuous lithium coordination network." [인쇄 SI p.10]
- **AIMD (pristine, 500 K)** (`Fig. S8A` · 캡션): "lithium ions remain strongly localized near their crystallographic sites, exhibiting no appreciable long-range hopping."
- **NEB** (`Fig. S8B`·`C` · `Fig. S9`): 두 경로 모두 장벽 ~3 eV (판독 3.1 · 3.2 eV). TS (이미지 4) 에서 Li 가 두 O + 한 F 삼각면을 지난다. 원문: "illustrating that lithium-ion migration proceeds through a highly constricted O-O-F gate with limited local structural flexibility." [인쇄 S9 캡션]
- **산술 긴장 (§10 · §14)**: 장벽 3 eV 라면 상온 볼츠만 인자는 exp(−3.0/0.0257) ≈ 10⁻⁵¹ 이다 [카드 산술]. 따라서 측정된 2.4 × 10⁻⁷ S cm⁻¹ 는 이 bulk 경로로는 설명되지 않는다. 결함 · 입계 · 표면 등 다른 경로가 pristine σ 를 정했을 것이다. 본문의 "This low conductivity is consistent with … AIMD … and NEB" 는 정성 수준의 진술이다.

### 5.3 회전 무질서 계산 (`Fig. 2A`–`E` · `Fig. S10`–`S13` · p.1147–1148)

**`Fig. 2A`–`C`** (크롭으로 봄). LiDFOB 한 층 (Li 4 개, a–c 평행사변형 = 2×1×2 의 한 층) 을 그렸다.
- A: pristine 경로. Li 가 점선 화살표를 따라 O–O–F 병목을 지난다. 아래 삽입은 "Constricted O-O-F gate" (빨간 ✕).
- B: 회전한 DFOB (파랑).
- C: 800 K 무질서 모형 등면 (P = P_max/1024 [인쇄 캡션]). 노란 통로가 층 안을 가로질러 이어진다. 삽입 그림: "Gate-opening (mode I)" — 삼각면 꼭짓점이 바깥으로 이동 / "Gate-widening (mode II)" — 사각면.

**`Fig. S10`** (쪽 그림).
- 정렬 · "Collectively tilted" · 부분 회전 (f_rot 0.25 · 0.50 · 0.75 · 1.00 per layer).
- 에너지 [판독]: 정렬 0 · 기울임 ≈0.41 · 부분 회전 ≈0.15–0.20 eV/f.u. (× 표지 6 개 정도가 몰려 있다).
- 본문: "First-principles calculations showed that configurations involving local DFOB rotation lie only ~150 meV per DFOB above the pristine structure at 0 K, indicating that such rotational disorder is thermally accessible (Fig. 2B and fig. S10)." (p.1147)
- 정규화 문제 → §14.

**`Fig. S11`** (쪽 그림): mode I 최대 ≈0.8 eV (이미지 5) · mode II 최대 ≈1.2 eV (이미지 4) · pristine ≈3.1 eV (§3c). 원문: "NEB calculations indicate that a single DFOB rotation reduces the activation barrier to roughly one-quarter along an alternative pathway by local structural flexibility and to about one-third of the pristine value by widening the bottleneck (fig. S11)." (p.1147)

**`Fig. 2D`** (크롭으로 봄): d-ADN-LiDFOB 500 K 등면.
- **관측**: 노란 등면이 두 LiDFOB 층 안에서 a–c 평면으로 연속된 판을 이룬다. 그 사이 ADN 층 (청록 판 표시) 에는 밀도가 없다 → **층간 (b 방향) 전도는 이 궤적에서 안 보인다.**
- 원문: "AIMD simulations of disordered ADN-LiDFOB (d-ADN-LiDFOB) further revealed continuous lithium-ion motion through a well-percolated two-dimensional pathway (Fig. 2D)." (p.1147)

**`Fig. S12`** (캡션만): Δt ≈ 0.2 ps 간격 9 장 (0–1.6 ps). Li 이동이 DFOB⁻ 재배향과 동시에 일어난다. 원문 해석: "During migration, local rotations of DFOB anions allow a lithium ion to be transiently coordinated by neighboring anions and subsequently transferred between them." (p.1147)

**`Fig. 2E`** (크롭 · NEB) [판독 §3c]:
- 최대 ≈288 meV 는 이미지 4 다 (그림 안 "0.28 eV").
- 이미지 6–7 에 ≈175 meV 의 얕은 골, 이미지 8 에 ≈207 meV 둘째 언덕이 있다.
- 끝점 (이미지 11) 은 시작점보다 ≈42 meV 높다 → 비대칭 경로다. 끝점이 같은 자리가 아니라는 뜻이다.
- 계열 이름: "Anion-mediated lithium migration".

**`Fig. S13`** (쪽 그림 · 크롭 없음).
- 점 4 개 (500 · 700 · 800 · 1000 K) 에 오차 막대 ±0.15–0.25 (ln 단위) [판독].
- 점선 맞춤 → Ea 0.274 ± 0.025 eV · σ₃₀₀ 1.21 × 10⁻³ [인쇄 그림 안 글자].
- 오차는 He et al. (ref 90) 방법으로 구했다.
- 원문: "The uncertainty in Ea is the standard error of the fitted slope, and not a 95% confidence interval. σ300 is obtained by extrapolating the fit to 300 K, beyond the simulated temperature range." [인쇄 SI p.29]
- **관측**: 700 K 점이 맞춤선 위로 ≈0.15 정도 떠 있다. 점 4 개 · 자유도 2 인 맞춤이다.

### 5.4 열 무질서의 실험 증거 (`Fig. 2F`·`G` · `Fig. S14`–`S23` · Note 4–5 · p.1148)

**`Fig. 2F`** (크롭 · 6 계열 · λ 0.496 Å · 3–10°).
- 아래부터 순서: pristine 모의 · 30 · 60 · 80 · 85 °C · d- 모의. 분홍 띠 = (120) ≈6.2° · 초록 띠 = (12-1) ≈6.55°.
- [판독 · 세로 a.u. · 각 계열 최대 (≈3.6°) 대비 · 비율 ±0.2]:

| 계열 | I(120) | I(12-1) | I(12-1)/I(120) |
|---|---|---|---|
| pristine 모의 | ≈0.65 | ≈0.25 | ≈0.4 |
| 30 °C | ≈0.5 | ≈0.3 | ≈0.6 |
| 60 °C | ≈0.45 | ≈0.4 | ≈0.9 |
| 80 °C | ≈0.5 | ≈0.45 | ≈0.9 |
| **85 °C** | ≈0.35 | ≈0.5 | **≈1.4** |
| d- 모의 | ≈0.3 | ≈0.4 | ≈1.3 |

- **관측**:
  - 역전 (비 > 1) 이 이 그림에서는 **85 °C 계열에서만** 분명하다. 60 · 80 °C 는 거의 같은 높이다.
  - 3.6° 봉우리 위치는 모든 계열에서 같다.
  - **원문이 다루지 않은 변화**: ≈8.15° 와 ≈8.3–8.35° 쌍에서 30 °C 는 8.15 > 8.35 인데, 80 · 85 °C 는 ≈8.3° 쪽이 더 커진다 [판독 ±0.1 상대]. S15 의 (101) "decrease" 와 함께 볼 대목이다. §3a 검산에서 (101) 은 8.30° 로 나와 지수 배정이 맞는지도 확인이 필요하다 (§14).
- 원문: "Such intensity evolution is characteristic of local structural rearrangement, analogous to the well-known (003)/(104) intensity ratio for assessing Li–Ni disorder in layered LiNiO2 (32)." (p.1148)

**`Fig. S14`·`S15`** (캡션).
- 30–85 °C · 5 °C 간격 13 패턴.
- 원문: "the (020) peak remains largely unchanged, whereas the (120), (13-1), and (101) reflections show progressive intensity decreases, and the (12-1) reflection shows an increase upon heating. These reflection-dependent intensity changes become evident systematically near 60 °C and 80 °C." [인쇄 SI p.31]

**`Fig. S16`·`S17`** (S17 그림 안 표를 쪽 그림으로 읽음 · 그림 안 글자 = [인쇄]). 식은 I ∝ \|F_ADN + F_LiDFOB\|².

| 반사 | 2θ (λ 0.496) | F_ADN | F_LiDFOB | F_total | C_ADN % | C_LiDFOB % | C_int % | 무질서 시 |
|---|---|---|---|---|---|---|---|---|
| (120) | 6.17 | 11.237 + 0.001i | 45.050 + 0.014i | 56.287 + 0.014i | 3.986 | 64.058 | 31.957 | decrease |
| (12-1) | 6.55 | −42.006 − 0.006i | 1.876 + 0.004i | −40.129 − 0.002i | 109.571 | 0.219 | −9.790 | increase |
| (13-1) | 7.68 | −14.466 − 0.003i | −28.787 − 0.017i | −43.253 − 0.020i | 11.186 | 44.295 | 44.519 | decrease |
| (101) | 8.15 | 39.277 + 0.008i | 44.335 + 0.010i | 83.612 + 0.019i | 22.067 | 28.116 | 49.817 | decrease |

- **검산 [카드 산술]**: 네 줄 모두 F_ADN + F_LiDFOB = F_total 이다. C 는 \|F_i\|²/\|F_tot\|² 와 2F_ADN·F_LiDFOB/\|F_tot\|² 로 재현되고 (예: (120) 11.237²/56.287² = 3.99 %), 합은 100 % 다.
- **한계 산술 [카드 산술]**: LiDFOB 층 기여가 완전히 사라지는 극한 (F_LiDFOB → 0) 을 잡으면:
  - (120) 세기: 56.287² → 11.237² = **−96 %**
  - (12-1) 세기: 40.129² → 42.006² = **+9.6 %**
  - → 역전은 주로 **(120) 이 약해져서** 생긴다. (12-1) 의 실제 증가 폭은 이 단순 모형에서 10 % 안팎이다. 위상이 바뀌는 경우는 이 극한에 들어 있지 않다.
- 원문 결론: "Consequently, disordering of the DFOB anions selectively weakens the (120) reflection while simultaneously increasing the relative intensity of the (12-1) reflection, consistent with the experimentally observed temperature-dependent intensity inversion." [인쇄 SI p.12]

**`Fig. S18`** (캡션).
- 모형: Li–B 축 둘레로 회전 · n_rot/N = 0/4 · 2/4 · 3/4.
- 대응: 실험 25 · 75 · 85 °C 와 정렬 · 부분 · 고무질서 모의를 나란히 놓았다.
- 원문: "identifying DFOB anion rotation as the origin of the peak redistribution (fig. S18)." (p.1148)
- **정량 무질서 분율 (Rietveld 점유) 은 원문에 없다.**

**`Fig. 2G`** (크롭 · Cu · 25 °C · 10–31°) [판독 · x 눈금 5° (작은 1°) · ±0.2°].
- 공통 봉우리: ≈11.2 (최대 · d- 계열은 패널 위로 잘림) · ≈15.0 · ≈17.2 · ≈19.3 (120) · ≈20.6 (12-1) · ≈22.6 · ≈24.1 · ≈25.6 · ≈26.3 · ≈27.1 · ≈28.8 · ≈30.8.
- I(12-1)/I(120): pristine ≈0.6 · d- ≈1.3 [±0.2].
- 위치 이동은 판독 오차 안이다.
- 원문: "Notably, ex situ XRD at room temperature showed retention of both the layered framework and characteristic intensity inversion, confirming that mild postheating produces a preserved disordered state" (p.1148).

**`Fig. S19`·`S20`** (캡션). d- 를 40 · 60 · 80 °C 에서 48 h, 80 °C 에서 10 분–48 h 유지한 뒤 상온 XRD 를 찍었다. 역전이 유지되고 LiDFOB 반사는 나오지 않았다. 원문: "No recovery of the intense (120) reflection characteristic of ordered ADN-LiDFOB was observed, and no additional reflections attributable to LiDFOB salt emerged." [인쇄 SI p.13]

**`Fig. S21`** (캡션). B–F 띠 (358 · 382 · 632 · 861) 와 C–C 1446 cm⁻¹ 의 상대 세기가 줄었다. 위치는 그대로다. 해석: "rotational disordering perturbs the periodic LiDFOB arrangement by disrupting long-range order, thereby reducing coherent scattering" [인쇄 SI p.37] — §10 에서 다른 설명을 따진다.

**`Fig. S22`** (쪽 그림 · 크롭 없음). −0.95 ppm 이 −0.96 · −0.81 ppm 으로 갈라진다 [인쇄 그림 안 글자]. 갈라진 폭은 0.15 ppm 이다 [카드 산술]. 해석: 아래장 (downfield) 이동 = 배위수 감소.

**`Fig. S23`** (캡션): CN_eff 5 → 4 (§3c).

### 5.5 σ 실험 (`Fig. S24`·`S25`·`S28` · p.1148)

- **관측**: pellet σ 2.26 × 10⁻⁴ · 막 σ 4.56 × 10⁻⁴ · Ea 0.339 eV. 산술 검산은 §3b.
- 원문: "Further enhancement of the ionic conductivity through full densification proved challenging, likely because of the susceptibility of the MOF to compression-induced damage." (p.1148)
- **하중 의존 σ 값은 원문에 없다.** 하중 범위는 0.01–3 t 인데 보고값은 최저 하중 (1.249 MPa) 이다. 더 높은 하중에서 σ 가 어떻게 됐는지 숫자는 없다.
- **막 σ 의 성격**: 90 °C 로 녹인 뒤 굳은 것이다. 유리섬유가 들어간 복합체의 겉보기 σ 이고 (513 μm · 2.0106 cm² 전체 기하로 셈), 섬유 부피 분율 · 굴곡도 보정은 없다. 513 μm 은 GF/A 공칭 두께 0.26 mm 의 ≈2 배다 [카드 산술]. 겹 수 · 표면 용융층은 원문에 없다.
- `Fig. S24A` (쪽 그림): 고주파 쪽은 7 MHz 에서 잘려 Re ≈180 Ω · −Im ≈210 Ω 에서 시작한다. 반원 아래쪽 반만 보이고 극소 ≈460 Ω 이다.
- `Fig. S24B`: 반원 없이 ≈55 Ω 에서 수직 꼬리가 올라간다 [판독].
- `Fig. S25`: §3b. 두 계열 (진한 · 연한 주황) 이 1/298–1/353 구간에서 ≈30 % 안에서 엇갈린다. 승온 · 강온 여부는 원문에 없다.
- 원문: "This result is in close agreement with that predicted by AIMD simulations of the disordered model." (p.1148) → 2.65 배 · 0.065–0.091 eV 차이 (§3c).

### 5.6 열 거동 · 용융 (`Fig. S26`·`S27` · p.1148–1149)

- **관측 (`Fig. S26`)**: DSC 승온 흡열 (표지 85.2 °C · 봉우리 ≈97 °C) · 냉각 결정화 ≈43 °C → **과냉 ≈40 °C** [판독 · 카드 산술]. 냉각 때 2 °C 에 나타나는 ADN 봉우리는 없다 → "complete removal of residual ADN" (d- 에 대해).
- TG: 160 °C 까지 무손실 · 240–290 °C 에서 급감 · 400 °C 잔량 ≈20 % (§3f 잔량 검산 → LiDFOB 분해도 섞여 있다).
- 원문: "Another distinct endothermic peak occurs around 290 °C, mainly due to the evaporation of ADN decomposed from d-ADN-LiDFOB." [인쇄 SI p.42]
- **`Fig. S27`** (캡션): 1 회 · 3 회 녹임/굳힘 뒤에도 XRD 패턴과 (120)/(12-1) 띠가 유지된다.
- **산술 맥락**:
  - d- 활성화 80 °C 는 녹는점 표지 85.2 °C 보다 5 °C 낮다.
  - AIMD 최저 온도 500 K (227 °C) 는 녹는점 위이고, TG 무손실 상한 160 °C 위다. 1000 K (727 °C) 는 ADN 증발 흡열 (≈290 °C) 보다 훨씬 위다 [카드 산술 · 원문 온도끼리 비교].

### 5.7 용융 함침 (`Fig. 3A`–`E` · Note 6 · p.1149)

**`Fig. 3A`** (크롭 · 개념도): 전 = 양극 입자 사이 void · Li 쪽 void / 후 = d- 가 채움.

**`Fig. 3B`** (크롭 · 사진): 원판 · 비틀린 띠 · 말린 막 · 사각 막. 원문: "which can be mechanically twisted or shaped before solidification" (p.1149) — 굳기 **전** 성형이라는 점에 주의.

**`Fig. 3C`·`D`** (크롭 · SEM 단면 · 축척 20 μm · 삽입 5 μm / 2 μm): 함침 전에는 입자 사이 빈틈이 보이고, 후에는 매끈한 기질이 입자를 감싼다. 양극 두께 · 공극률 정량은 없다.

**`Fig. 3E`** (크롭 · 두 패널) [판독 · x 눈금 120 Ω (작은 40) · ±8 Ω · DRT y 눈금 60 Ω · ±8]:
- **Nyquist**:
  - 전: 고주파 절편 ≈112 Ω (인쇄 110.8) · 납작한 호가 ≈320 Ω 까지 · 꼬리가 Z′ ≈390 Ω 에서 −Z″ 240 도달.
  - 후: 절편 ≈48 Ω (인쇄 49.3) · 호가 ≈240 Ω 까지 · 꼬리가 Z′ ≈300 Ω 에서 240 도달.
- **DRT 봉우리 (τ · 전 → 후)**:
  - τ₁ ≈1 × 10⁻⁶ s · ≈20 → ≈18
  - τ₂ ≈1 × 10⁻⁵ s · ≈12 → ≈10
  - τ₃ ≈8 × 10⁻⁵ s · ≈30 → ≈18
  - τ₄ ≈6 × 10⁻⁴ s · ≈65 → ≈48
  - τ₅ ≈7 × 10⁻³ s · ≈250 → ≈190
- 배정 [인쇄 SI Note 6]: τ₁ 집전체 접촉 · τ₂ 입자 내부 접촉 · τ₃ Li\|d- 계면 · τ₄ Li\|d- 전하 이동 · τ₅ 양극\|d- 전하 이동.
- **산술**: 막 ~500 μm · σ 4.56 × 10⁻⁴ · 면적 2.0106 cm² 로 가정하면 bulk = 0.05/(4.56 × 10⁻⁴ × 2.0106) = 54.5 Ω → 함침 후 49.3 Ω 과 같은 수준이다 [카드 산술 · 셀 면적 [미확인]].

### 5.8 창 · Li 금속 계면 (`Fig. 3F`–`H` · `Fig. S29`–`S38` · Note 7 · p.1149)

**`Fig. 3F`** (크롭) [§3d 판독].
- 원문: "The oxidation onset of d-ADN-LiDFOB was 5.1 V (versus Li/Li+), compared with 4.4 V for both the typical and saturated liquid electrolytes, as verified with potentiostatic floating tests (figs. S29 and S30)." (p.1149)
- **관측**: 그림에서 두 액체 곡선은 0.3 V 가까이 떨어져 오른다 (1 M ≈4.7 V · 포화 ≈5.0 V). "4.4 V for both" 가 어떤 전류 기준인지 원문에 없다.
- 환원 쪽: 0–1.7 V 에서 d- 전류는 ≈−2 μA cm⁻², 액체는 ≈−5 μA cm⁻² 에 작은 굴곡이 있다. 0 V 아래에서는 셋 다 급격히 석출된다.

**`Fig. 3G`** (크롭): "reversible lithium plating and stripping can occur near 0 V (versus Li/Li+) without detectable side reactions (Fig. 3G)" (p.1149).

**`Fig. 3H`** (크롭) [판독].
- 주 패널: d- 전압 띠 ±≈0.03 V 가 3000 h 넘게 이어진다. 포화 액체는 ≈300 h 에서 끝난다.
- 삽입 그림:
  - 302–304 h: 포화 액체 ±0.015 V 사각파 · ≈302.5 h 'Short-circuit'.
  - 2001–2003 h: d- ±0.017 V.
  - **3028–3030 h: d- 사각파 중간 (≈3029 h) 에 'Short-circuit' 화살표.**
- 반주기는 1 h (0.1 mA cm⁻² · 0.1 mAh cm⁻²) [카드 산술].

**`Fig. S29`·`S30`** (쪽 그림): §3d.

**`Fig. S31`–`S34`** (쪽 그림 · §3d).

**`Fig. S35`** (캡션 + 쪽 그림 정성). 원문은 d- SEI 가 "primarily composed of inorganic LiF and Li3N" 이라고 한다. 쪽 그림에서 d- 의 N 1s (`Fig. S35F`) 에도 'C=N–R' 표지가 맨 위에 붙어 있다. 그래서 'primarily' 는 F 1s 의 LiF 우세에 기대는 것으로 읽힌다 [판독 · 정성 · 성분 면적 미판독].

**`Fig. S36`–`S38`** (캡션): R_ct 와 SEI 두께는 §3d. **두 SEM 의 순환 시간이 다르다** (포화 100 h vs d- 500 h).

### 5.9 Li‖LCO · LFP · 파우치 · 벤치마크 (`Fig. 4` · `Fig. S39`–`S49` · `Table S3` · Note 8 · p.1150–1151)

**`Fig. 4`** (쪽 그림 · 크롭 미첨부): 판독은 §3e.
- 4G 는 0.5C–10C 충방전 곡선이다. 10C 에서 방전 평탄이 ≈3.7 V 근처로 내려간다 [판독 · 쪽 그림 · ±0.1 V].
- 4I 는 상한 전압 vs 85 % 시점 사이클 (Table S3 값) 이다.
- 4J 는 외압 막대그래프다.

**`Fig. S39`–`S41`** (쪽 그림 + 캡션). 시작 방전 용량 [판독 ±10 mA·h g⁻¹]:
- 4.5 V ≈155 → 7000 사이클 ≈122
- 4.7 V ≈185 → 4000 ≈140
- 4.8 V ≈195 → 2000 ≈148
- 4.5 V 에서 ≈122/155 = 79 % → 캡션 80.0 % (7210 사이클) 과 판독 오차 안에서 맞다 [카드 산술].

**CEI**:
- `Fig. S42`: 2–3 nm vs ≤8 nm.
- `Fig. S43`·`S44`: d- 쪽 GPA 변형 고름 vs 포화 쪽 국부 변형 · 전위 · 암염상.
- `Fig. S45`: d- 쪽 LiF · Co–N≡C · 포화 쪽 B–F · Li–B–O.
- `Fig. S46`: TOF-SIMS 조각 LiF₂⁻ · CN⁻ · BF₂⁻ · BO⁻ · BF₂O⁻ · CoCN⁻ · BO₂⁻ · CoO⁻.

**`Fig. S47`·`S48`** (캡션): XANES 흡수단이 d- 에서 더 낮은 에너지로 이동한다. EXAFS ≈1.4 Å (Co–O/Co–N) 봉우리가 4.9 V 충전 뒤 "anomalous increase" 한다. 원문 스스로 "though detailed structural origin requires further investigation" [인쇄 SI p.16] 이라고 적었다.

**`Fig. S49`**: LFP · §3e.

**`Table S3`**: §3g. 원문: "Benchmarking against literature data highlights the functional capability of d-ADN-LiDFOB to operate at high voltages under low external pressures (Fig. 4, I and J) and underscores further investigation into the origins of its effective stress accommodation (40, 41)." (p.1151)

### 5.10 Supplementary Note 요지

| Note | 쪽 | 내용 |
|---|---|---|
| 1 | SI p.7–8 | 용해 한계 너머 영역을 탐색한 동기 · AN 대신 ADN 을 고른 이유 · 염 선별 |
| 2 | SI p.9 | SCXRD 절차 (§4e) |
| 3 | SI p.10–11 | 질문 사슬 (§2). 원문: "However, it cannot be readily applied to Li-MOFs because their soft, solvent-coordinated frameworks are susceptible to solvent loss or structural collapse under high-energy milling." |
| 4 | SI p.12 | 구조인자 분해 (§5.4) |
| 5 | SI p.13 | 무질서 지속성 (S19 · S20) |
| 6 | SI p.14 | 용융 함침 EIS/DRT (§5.7) |
| 7 | SI p.15 | Li 계면 XPS · EIS · EDS. 원문: "the presence of abundant organic R−C=N species detected at the interface of lithium metal indicates the undesired polymerized dinitriles (80)" |
| 8 | SI p.16 | Co–N 배위 · EXAFS |

---

## 6. 기전 종합 — 관측 · 저자 해석 · 인과 주장 가르기 (★ 읽기축: 전도 기구)

| 관측 (측정 · 계산이 직접 준 것) | 저자 해석 · 인과 표현 (원문 그대로) | 다른 설명 · 원문이 배제했나 |
|---|---|---|
| pristine σ 2.38 × 10⁻⁷ · 80 °C/20 분 뒤 2.26 × 10⁻⁴ (pellet) | "we unlocked fast conduction by means of engineering local disorder, guided by ab initio calculations" (p.1146) | 80 °C 는 녹는점 표지보다 5 °C 낮다. 부분 용융 · 입계 재결정 · 입자 소결 (접촉 개선) 도 σ 를 올릴 수 있다. **가열 온도별 σ 계열 · 무정형 분율 정량 · 같은 밀도에서의 pristine/d- 비교가 없다** → 배제되지 않았다 |
| NEB pristine ~3 eV · O–O–F 삼각면 통과 | "identifying the anion arrangement as the migration bottleneck" (p.1147) | 계산 안에서는 일관된다. 그러나 측정된 pristine σ (10⁻⁷) 는 3 eV 경로로 설명되지 않는다 (§5.2). 실제 pristine 전도의 출처는 다루지 않았다 |
| DFOB 회전 배열 +0.15–0.20 eV/f.u. (0 K) | "indicating that such rotational disorder is thermally accessible" (p.1147) | 회전한 음이온 하나당 비용이 정규화에 따라 0.15–1.2 eV 다 (§14). 0.15 eV 라도 353 K 평형 점유는 < 1 % 다 [카드 산술]. 냉각 뒤 무질서가 "preserved" 되는 것은 **평형이 아니라 동역학적 갇힘 (준안정)** 을 뜻한다. 원문은 이 구분을 하지 않는다 |
| 회전 1 개가 장벽을 ≈0.8 / ≈1.2 eV 로 낮춤 (NEB) | "a single DFOB rotation reduces the activation barrier …" (p.1147) | mode I 은 "dynamic gate opening" 인데 정적 NEB 로 쟀다. 동적 효과를 정적 장벽으로 나타낸 것이므로 개념 수준이다 |
| AIMD 500–1000 K · Li 확률밀도가 층 안 2D 로 이어짐 · Li 이동과 DFOB 재배향이 동시 (S12) | "anion-mediated migration enables relay-like transfer … reminiscent of Grotthuss-like structural diffusion … while retaining a vehicular component" (p.1147–1148) | 녹는점 위 온도에서 ADN 층을 구속한 채 돌렸다 (§8). 상온 기구와 같다는 근거는 "no melting … or bond breaking" 관찰뿐이다 |
| AIMD Ea 0.274 · σ₃₀₀ 1.21 × 10⁻³ vs 실험 0.339 · 4.56 × 10⁻⁴ | "This result is in close agreement with that predicted by AIMD simulations of the disordered model." (p.1148) | σ 차 2.65 배 · Ea 규약이 다르다 (σT vs σ · 맞추면 차 0.09 eV). 실험 막은 유리섬유 복합체다 |
| (120)/(12-1) 세기 역전 (in situ · ex situ · 48 h 유지) | "identifying DFOB anion rotation as the origin of the peak redistribution (fig. S18)" (p.1148) | 구조인자 분해는 단일 모형 계산이다. 무질서 분율은 정량하지 않았다 (Rietveld 점유 없음). (12-1) 증가 폭은 단순 극한에서 ~10 % 다 [카드 산술]. 결정립 배향 (texture) 효과 점검은 원문에 없다 |
| Raman B–F · C–C 띠 상대 세기 감소 | "rotational disordering perturbs the periodic LiDFOB arrangement … thereby reducing coherent scattering" (SI p.37) | 마이크로 Raman 은 결정 배향 · 편광에 민감하다. 배향 평균 · 여러 지점 측정은 원문에 없다 |
| ⁶Li NMR 갈라짐 (0.15 ppm) | "indicates a reduced lithium-ion coordination number and increased heterogeneity" (SI p.38) | 정성적이다. 정량 (적분비 = 자리 분율) 은 원문에 없다 |
| Li‖Li 3000 h · CE 99.31 % · LiF/Li₃N SEI | "Their synergistic effects create a chemical environment that promotes electrochemical compatibility" (SI p.15) | 상관이다. 대조군이 니트릴 중합이 심한 포화 ADN 액체뿐이다. 0.8 · 1 mA cm⁻² 에서는 결국 단락했다 |
| CEI 2–3 nm · Co–N≡C · XANES 이동 | "DFOB-derived inorganic species and nitrile-mediated Co coordination passivate the LiCoO2 surface and suppress high-valent Co reactivity" (p.1151) · "thus directly enabling the observed high-rate cycling performance" (S42 캡션) | 'directly enabling' 은 인과 단정이다. 근거는 상관 관찰 (HRTEM · XPS · XANES) 뿐이다. 저자도 Note 8 에서 "requires further investigation" 이라고 적었다 |
| 0.8 MPa · 82.3 kPa 에서 셀이 작동 | "underscores further investigation into the origins of its effective stress accommodation" (p.1151) | 기계 시험 (탄성률 · 크리프) 이 없다. 상대온도 T/T_m ≈ 0.83 [카드 산술] 이 소성 · 크리프를 시사하지만 **측정은 없다** |

**요지**: 계산 사슬 (병목 → 회전 → 장벽 하락 → 2D 연결) 과 실험 사슬 (가열 → XRD 역전 → σ ×10³) 이 **같은 모형을 공유한다는 것은 보였다.** 그러나 **"무질서가 σ 를 올렸다"** 는 인과는 다른 미세구조 변화를 배제하는 대조 실험이 없는 상관이다.

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 (comp1 = Li₆PS₅Cl / modelc = Li₅.₄PS₄.₄Cl₁.₆) | 차이 / 이유 |
|---|---|---|---|
| 재료 축 | 유기–무기 결정 용매화물 (Li-MOF) · 2D Li 층 · 녹는점 85 °C | 아지로다이트 황화물 · 3D | **재료 계열이 다르다.** 수치 비교는 상대적 자리 매김으로만 쓴다 |
| 계산 Ea | **0.274 ± 0.025 eV** — AIMD (PBE-D3) · 500–1000 K 4 점 · ln σT · ± = 기울기 표준오차 · ADN 구속 | 0.253 (comp1) · 0.224 (modelc) eV — **MLIP-MD** (UMA-s-1p1) · 온도당 단일 궤적 · 멀티시드는 modelc 0.197 ± 0.032 | 같은 0.2–0.3 eV 띠다. 다만 ① 힘 계산 축이 다르다 (AIMD vs MLIP-MD) ② 오차의 뜻이 다르다 (기울기 SE vs 시드 산포) ③ 이 논문의 온도창은 전부 녹는점 위다. **'둘 다 AIMD' 식 직접 비교 금지 (기준선 규칙).** 이 띠 일치를 서로의 검증 근거로 쓰지 않는다 |
| 실험 Ea | 0.339 eV (ln σ · 막 · 268–353 K) · σT 꼴로 ≈0.365 | 우리 실험 없음 | — |
| D | **인쇄값 없음.** 우리 환산 ≈1 × 10⁻⁵ cm² s⁻¹ (600 K) · 가정: n = 전 Li · Haven 1 · S13 판독 맞춤 | D(600 K) 3.09 × 10⁻⁶ (comp1) · 7.90 × 10⁻⁶ (modelc) cm² s⁻¹ | 자릿수만 비슷하다 (×1.3–3). 이 논문 쪽 값이 우리 산술이고 가정 의존이므로 **인용 금지 · 감각용** |
| RT σ | 실험 2.26–4.56 × 10⁻⁴ · AIMD 외삽 1.21 × 10⁻³ S cm⁻¹ | 기준선 표에 RT σ 없음 | 비교 불가. LPSCl σ 도 이 논문에 없다 |
| 산화 창 | LSV **5.1 V** (동역학 onset · 판정 기준 미기재) · 부동 시험 | grand-potential **2.256 V** (층① 분해 onset · S²⁻-limited · 열역학) | **같은 축이 아니다.** 동역학 측정 vs 0 K 열역학 · 재료도 다르다. 표에 나란히 두지 않는다 (comparison 의 B 축 규칙) |
| 환원 쪽 | CV 에서 0 V 근처 가역 석출/박리 ("without detectable side reactions") · SEI = LiF/Li₃N | 환원 한계 1.717 V (열역학 · LPSCl 은 Li 와 열역학적으로 불안정) | 축이 다르다. 이 논문은 계산 환원 한계를 내지 않았다 |
| 기계 | **값 없음** (정성: 꼬임 · 용융 성형 · 압축 손상) | E_VRH 22.06 / 27.66 GPa · B₀ 26.23 / 21.71 GPa | 비교 불가. 이 논문의 '기계적 이점' 은 녹는점이 낮아서 (T/T_m ≈ 0.83 · 우리 산술) 생기는 공정 · 소성 측면이다 |
| 전자구조 | **gap · DOS 없음** · S4 차전하밀도 (정성) | gap 2.066 / 2.099 eV (PBE) | 비교 불가 |
| 결합 분석 | 없음 (ICOHP · Bader 없음) · CN_eff (거리 기준) | ICOHP(Li–Cl) −1.86 / −2.10 | 방법 다름 |
| 무질서 처리 | 손으로 만든 DFOB 회전 배열 (f_rot 0.25–1.00 · n_rot/N 0–3/4) · 배열마다 1 개 · SQS/열거 없음 | 기준선 표에 기법 설명 없음 · "무질서 배열 · k-mesh 로 ±0.2–0.3 eV 흔들림" 주의 | 둘 다 배열 수가 적다. 이 논문의 AIMD d- 모형이 어떤 배열인지 [미확인] |
| vdW | D3 (분자결정에 필수) | 기준선 표에 vdW 표기 없음 | 이 계를 우리가 계산하려면 D3 가 필요하다 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)

1. **값 층**: 우리 LPSCl 과 같은 축 · 같은 단위로 겹치는 양은 **계산 Ea 하나**다. 그마저 방법 (AIMD vs MLIP-MD) · 온도창 · 오차 정의가 다르다. "같은 0.2–0.3 eV 띠" 이상으로 쓰지 않는다.
2. **창 층**: 이 논문의 "0–5.1 V" 는 LSV 동역학 창이다. 우리 1.717–2.256 V (열역학 · LPSCl) 와 **같은 문장에 놓지 않는다.**
3. **방법 층 (가장 쓸모 있음)**:
   - ① 녹는점 위 AIMD + 구속 → 상온 외삽은 '같은 기구' 가정에 기댄다.
   - ② Arrhenius 규약 (σT vs σ) 이 섞이면 Ea 가 ≈k_BT (~0.026 eV) 어긋난다.
   - ③ Ea 의 ± 가 기울기 SE 인지 시드 산포인지 밝혀야 한다.
   - → 셋 다 우리 MLIP-MD 보고에 그대로 적용된다.
4. **기계 층**: 이 논문은 '압력이 필요 없음' 을 기계 물성 없이 셀 결과로만 주장한다. 우리 C_ij/E_VRH 축과는 연결할 숫자가 없다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)

| 이 논문의 추정 · 공백 | 우리가 할 수 있는 계산 | 준비물 · 위험 |
|---|---|---|
| 상온 σ 외삽 (500 → 300 K) | MLIP-MD 를 300–360 K (녹는점 아래) 에서 ns 단위로 직접 돌린다 → 외삽 없이 D · σ | UMA omat 헤드가 이 계 (H · 유기 분자 · 층간 vdW) 에 맞는지 **먼저 PBE-D3 힘 · 응력 대조** (수십 배열) |
| ADN 층 구속의 영향 | 구속 있음/없음 · NVT/NPT 를 비교 → 녹는점 위에서 구조가 유지되는지 | 원문의 구속 방식 [미확인] → 우리 정의로 재현 |
| 회전 에너지 정규화 | 회전 DFOB 하나당 ΔE 를 f_rot · 배열 여럿에서 정적 DFT 로 계산 | Table S2 → 208 원자 · PBE-D3 · 520 eV · 2×2×2 k |
| pristine σ 의 출처 | Li 빈자리 · 틈새 · 표면 경로의 NEB (빈자리 설정을 명시) | 전하 보상 방식을 정해야 한다 |
| XRD 역전 ↔ 무질서 분율 | pymatgen XRD 모의로 f_rot vs I(12-1)/I(120) 곡선을 만들고 실험 비 (≈0.6 → ≈1.3 · 우리 판독) 와 대조 | 구조인자 표 (S17) 재현으로 시작 |
| 층간 전도 | b 방향 MSD 성분 분리 · 결정립 배향 효과 추정 | MLIP-MD 궤적 |
| 열역학 창 | grand-potential 창은 분자결정 상 (ADN · LiDFOB 분해물) 이 MP 에 없어 바로 하기 어렵다 → HOMO/LUMO 나 고정 조성 계산으로 대체할지 판단 | 우리 ESW 축과 정의가 달라진다 — 표기 주의 |

---

## 8. DFT / 계산 방법 ★

**code / version**: VASP 5.4.4 (ref 54) [인쇄 SI p.3].

**functional + vdW**: PBE (ref 55) + **Grimme D3** (refs 58 · 59). ref 59 는 감쇠 함수 논문 (Grimme · Ehrlich · Goerigk 2011 *J. Comput. Chem.* 32, 1456–1465) 이므로 BJ 감쇠일 수 있다. **본문에 감쇠 형태 명시는 없다 [미확인].**

**pseudo**: PAW (refs 56 · 57) · 원자별 PAW 판본 · 원자가 [미확인].

**ecut**:
- 정적 · NEB: 520 eV
- AIMD: 400 eV

**k-points**:
- 2×1×2 초격자 정적 · NEB: Γ 중심 MP 2×2×2
- AIMD: Γ 1×1×1

**초격자 / nat**:
- 2×1×2 · **208 원자** (Li 8 · B 8 · F 16 · O 32 · C 64 · H 64 · N 16 [카드 산술: 26 원자/f.u. × 8])
- NEB 초격자 길이 a 12.24 Å · c 12.83 Å
- 원문: "The resulting barriers were confirmed to be insensitive to further cell enlargement." — 자료는 없다 [미확인].

**수렴 · 이완**:
- SCF 1 × 10⁻⁶ eV
- 힘 < 0.02 eV Å⁻¹ · "full relaxation of both lattice parameters and atomic coordinates unless otherwise specified"
- ISMEAR = 0 · σ = 0.05 eV
- 비자성

**DFT+U**: 없음 (Co 계산 없음).

**AIMD**:
- 2×1×2 · 208 원자 · NVT · Nosé–Hoover (refs 60 · 61) · Δt 1 fs
- 100 K → 목표 온도 (500–1000 K) 로 승온 (승온 시간 [미확인])
- 평형 **120 ps** · 생산 **400–1200 ps** ("adjusted to ensure convergence of the calculated diffusion coefficient" · 온도별 길이 [미확인])
- "Minimal positional constraints were applied to the ADN layer" (어느 원자를 어떻게 구속했는지 [미확인])
- H 질량 처리 [미확인]
- 온도 점: 500 · 700 · 800 · 1000 K [판독 S13] · 그림용 궤적은 2C = 800 K, 2D = 500 K
- 원문: "Throughout all AIMD simulations, no melting of the crystalline framework or intramolecular bond breaking within the ADN or LiDFOB units was observed."

**MSD → D → σ**:
- D = MSD / (2dt) · 선형 구간 (구간 [미확인]) · d = 확산 차원 (2D 를 썼는지 [미확인])
- Nernst–Einstein σ = nq²D/(k_BT) · n = 이동 이온 부피 밀도 (전 Li 를 넣었는지 [미확인])
- Arrhenius: σT = σ₀ exp(−Ea/k_BT) · 300 K 외삽
- 오차: He et al. (ref 90)
- 도구: pymatgen DiffusionAnalyzer (ref 62)

**NEB**:
- refs 63 · 64 (Henkelman improved tangent)
- 12 이미지 (끝점 2 + 중간 10) · 끝점 완전 이완 (0.02 eV Å⁻¹) · 이미지 힘 < 0.1 eV Å⁻¹ · SCF 10⁻⁶ eV
- climbing image 여부 [미확인]
- 빈자리 · 틈새 설정 · 전하 보상 [미확인] — S9A IS 에서 목표 자리가 점선 원 (빈 자리) 으로 그려져 있다 [판독 · 쪽 그림]
- d- 경로 NEB (`Fig. 2E`) 의 배열 (회전 개수) [미확인]

**MLIP**: 없음.

**무질서 처리**:
- 손으로 만든 배열: DFOB 를 Li–B 축 둘레로 회전 (S18 캡션)
- f_rot = N_reoriented/4 per layer (S10) · n_rot/N = 0/4 · 2/4 · 3/4 (S18) · "collectively tilted" 1 개
- 배열당 에너지는 1 점씩이다. SQS · 배열 열거 · 배열 평균은 없다. S10C 의 × 표지 ≈6 개가 각각 어떤 f_rot 인지는 그림만으로 짝지을 수 없다 [판독 · 쪽 그림 S10].
- AIMD 와 `Fig. 2E` NEB 에 쓴 d- 모형이 어떤 배열 (회전 개수 · 위치) 인지 [미확인].

**특이사항 · 튜닝 (재현할 때 걸리는 곳)**:

| 항목 | 원문 | 영향 · 우리 산술 |
|---|---|---|
| AIMD 온도창 | 500–1000 K [인쇄 SI p.4] | 녹는점 (DSC 85.2 °C ≈ 358 K) 보다 142–642 K 높다. TG 무손실 상한 (160 °C ≈ 433 K) 도 넘는다 [카드 산술]. 골격 유지는 ADN 구속과 "no melting" 관찰에 기댄다 |
| NVT 셀 | 어느 격자 (실험 · PBE-D3 이완) 를 썼는지 [미확인] | 고온에서 열팽창을 반영하지 않는다 → 내부 압력이 생길 수 있다. 압력값은 원문에 없다 |
| ecut | AIMD 400 eV · 정적 520 eV | NVT 라 Pulay 응력이 셀을 바꾸지는 않는다. 400 eV 힘 정확도 점검은 원문에 없다 [미확인] |
| 시간 간격 vs C–H | Δt 1 fs · H 64 개 · H 질량 처리 언급 없음 | C–H 신축 ≈2950 cm⁻¹ (S5 판독) → 주기 = 1/(c·ν̃) = 1/(2.998 × 10¹⁰ × 2950) = 11.3 fs → 주기당 ≈11 스텝 [카드 산술]. 통상 하한 근처다 |
| 궤적 길이 | 생산 400–1200 ps | 208 원자 AIMD 로는 긴 편이다. 온도별 길이 · 계산 비용은 원문에 없다 |
| 오차 | He et al. (ref 90) | 이동 이온 수 · 총 변위에서 나온 통계 오차다. 배열 (무질서 배치) 간 산포는 들어 있지 않다 |
| Arrhenius 규약 | AIMD = ln(σT) · 실험 = ln σ | 같은 자료라도 Ea 가 ≈k_B·T̄ 만큼 갈린다 (실험 구간에서 ≈0.026 eV · §3b) |
| NEB 끝점 | 빈자리/틈새 정의 [미확인] | S9A IS 에서 목표 자리가 점선 원으로 그려져 있다 [판독 · 쪽 그림 S9] → 빈자리 도약으로 읽히지만 전하 보상 방식은 적혀 있지 않다 |

**우리 재현 가능성 정리** (§0 마지막 행 상세):

| 양 | 원문 값 | 우리 도구 | 판정 |
|---|---|---|---|
| 결정 구조 | Table S2 (H 포함 좌표) | pymatgen → 52 원자 POSCAR → 2×1×2 208 원자 | **가능** |
| DFOB 회전 에너지 | ≈0.15–0.20 eV/f.u. (S10C 판독) | 정적 DFT · PBE-D3 | **가능** (우리 설정에 D3 를 넣어야 한다) |
| pristine NEB ~3 eV | S8 · S9 | VASP NEB | **가능** · 끝점 정의는 우리가 정해 명시해야 한다 |
| mode I/II NEB | ≈0.8 · ≈1.2 eV (S11 판독) | VASP NEB | 회전 배열이 [미확인] → **조건부** |
| AIMD Ea 0.274 | S13 | MLIP-MD (UMA-s-1p1) | **조건부** — ① 이 유기 분자결정에 대한 MLIP 힘 · 응력 검증 ② d- 배열 · ADN 구속 정의 [미확인] |
| 녹는점 아래 σ | 원문에 없음 (외삽뿐) | MLIP-MD 300–360 K · ns | 우리가 **새로 줄 수 있는 값** |
| XRD 세기비 | (120)/(12-1) 역전 · S17 표 | pymatgen XRDCalculator · 구조인자 분해 | **가능** — S17 표 재현으로 검증부터 |
| 실험 σ (pellet · 막) | 2.26 · 4.56 × 10⁻⁴ | — | **불가** (미세구조 · 복합체) |
| 창 5.1 V | LSV | grand-potential | **같은 축 불가** (분자결정 상이 MP 에 없다 · 동역학 vs 열역학) |
| 기계 (C_ij) | **원문에 없음** | 우리 elastic 흐름 | 계산은 가능하나 대조할 원문 값이 없다 → 새 정보 (층간 D3 필수) |

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1A | (크롭 봄) SSB 과제 네 가지 개념도 · 외압 계기판 (Li-MOF ≈0) · 0–5 V 창 막대 · 롤투롤 확장성 그림 | 롤투롤은 **개념도**다 — 시연은 칼날 도포 · 사진뿐 (`Fig. S1` · `Fig. 3B`). 인용할 때 '공정 시연' 으로 쓰지 않는다 |
| 1B | (크롭 봄) LiDFOB/ADN 농도 지도 · 용해 한계 1.79 m · 1:1 결정 9.25 m · 가열 용해 → 냉각 결정화 | 9.25 m 은 1:1 몰비에서 나오는 값과 같다 (§3a). 상도 (상평형도) 는 아니다 |
| 1C,D | (크롭 봄) b 축 LiDFOB/ADN 교대 층 · LiDFOB 층 안 Li 팔면체 2D 배열 | Table S2 로 재구성 가능. 좌표 거리로는 5 짧은 + 1 긴 (Li–F2 2.50 Å) 배위다 (§3a) |
| 1E | (크롭 봄) 방사광 XRD (λ 0.496 Å) vs CIF 모의 · a b c 인쇄 | 상온 실험 I(12-1)/I(120) ≈0.62 vs 모의 ≈0.42 [판독] — '무질서 이전' 시료가 이미 기울어 있다 |
| 2A–C | (크롭 봄) pristine O–O–F 병목 · 회전 DFOB · 800 K 무질서 등면 · mode I (gate-opening) · mode II (gate-widening) | 병목을 면적 (3.72 → 4.398 Å²) 으로 수치화한 방식은 우리 NEB 보고에도 쓸 만하다 |
| 2D | (크롭 봄) d- 500 K Li 확률밀도 · LiDFOB 층 안 2D 판 · ADN 층에 밀도 없음 | 층간 전도가 없다 → 다결정 σ 는 결정립 배향 · 연결이 정할 것이다 (원문 논의 없음) |
| 2E | (크롭 봄) d- NEB · 최대 0.28 eV (이미지 4) · 둘째 언덕 ≈207 meV (이미지 8) · 끝점 +≈42 meV | 끝점이 시작점과 다른 에너지 → 비대칭 경로다. 대칭 경로 점검의 반례로 기록 |
| 2F | (크롭 봄) in situ XRD 30 · 60 · 80 · 85 °C + pristine/d- 모의 | 비 (12-1)/(120) 역전은 이 그림에서 85 °C 에서만 분명 · ≈8.15/8.3° 쌍 변화는 원문이 다루지 않음 (§5.4) |
| 2G | (크롭 봄) ex situ Cu Kα XRD · pristine vs d- (25 °C) | 비 ≈0.6 → ≈1.3 [판독]. 위치 이동 없음 |
| 3A,B | (크롭 봄) 용융 함침 개념도 · 막 사진 (원판 · 비틂 · 말림 · 사각) | 성형은 '굳기 전' 이다 — 굳은 막의 굽힘 · 인성 시험이 아니다 |
| 3C,D | (크롭 봄) LCO 양극 단면 SEM · 함침 전 빈틈 · 후 기질이 감쌈 | 공극률 · 두께 정량 없음 |
| 3E | (크롭 봄) Nyquist (bulk 110.8 → 49.3 Ω) + DRT 다섯 봉우리 | DRT 배정은 문헌 근거 (refs 76–79) · 정량 저항 분해 표는 없다 |
| 3F | (크롭 봄) LSV — 1 M · 포화 액체 · d- (0.1 mV s⁻¹) | onset 기준이 적혀 있지 않다. 그림에서 두 액체는 ≈4.7 · ≈5.0 V 에서 오른다 (§3d) |
| 3G | (크롭 봄) d- CV −0.2–4.9 V · 3 사이클 겹침 · 삽입 ±4 μA cm⁻² | 0.5 V 위 평평 — 환원 쪽 부반응 정량 (전하) 은 없다 |
| 3H | (크롭 봄) Li‖Li 0.1 mA cm⁻² · 0.1 mAh cm⁻² · d- >3000 h · 포화 ≈302 h | **d- 삽입 그림 3028–3030 h 에 'Short-circuit' 화살표** — 3000 h 는 '단락 전까지' 다 |
| 4A | (쪽 그림 판독 · 크롭 미첨부) 0.2C 상한 4.2–4.9 V 충방전 · 132.2 → ~250 mA·h g⁻¹ | 4.9 V ~250 mA·h g⁻¹ ≈ 이론 273.8 의 91 % (§10) |
| 4B,C | (쪽 그림) 2C 3.0–4.6 V 장기 · ≈175 → ≈145 mA·h g⁻¹ · 6000 사이클 | Table S3 85 %/4501 · 초록 80 %/5900 |
| 4D,E | (쪽 그림) 2C 3.0–4.9 V · ≈200 → ≈165 · 650 사이클 80 % | |
| 4F,G | (쪽 그림) 속도 0.5C–10C · 228 → 156.6 mA·h g⁻¹ · 전해질 30 μm | 속도 시험만 30 μm (다른 시험은 ~500 μm) |
| 4H | (쪽 그림) 파우치 0.5C · 1.6 mA·h cm⁻² · 82.3 kPa · ~80 %/200 사이클 | 그림 안 'Loading: 7.05 mg cm⁻²' · 'External pressure: 82.3 kPa' [인쇄] |
| 4I,J | (쪽 그림) 상한 전압 vs 85 % 사이클 · 외압 막대 (Table S3) | 비교 셀의 로딩 · C 율 칸이 없다 (§10) |
| S1 | (캡션) 합성 → 가열 활성화 → 칼날 도포 → 냉각 → 자르기 도식 | |
| S2 | (크롭 봄) ADN-LiDFOB vs LiDFOB · ADN XRD | 원료 LiDFOB 최대 반사 ≈6.85° 가 결정 패턴에 없다 [판독] |
| S3 | (그림 안 치수 글자) 단결정 사진 · 48–197 μm | |
| S4 | (캡션) 차전하밀도 · Li–음이온 직접 결합 vs 다른 결정 용매화물 | 정량값 없음 |
| S5 | (크롭 봄) Raman 1750–3020 cm⁻¹ · 결정 C≡N 2274 단일 · 자유 ADN 2249 없음 | |
| S6 | (크롭 봄) 측정 vs 모의 G(r) | 위치 일치 · 상대 세기 불일치 (측정 최대 2.33 Å · 모의 최대 3.5 Å) |
| S7 | (쪽 그림 판독) pristine Nyquist · 반원 극소 ≈4.6 × 10⁵ Ω | 두께 · 면적이 없어 σ 재계산 불가 |
| S8 | (쪽 그림 판독) pristine 500 K 등면 (국소화) + NEB 두 경로 ≈3.1 · ≈3.2 eV | 측정 pristine σ 와 산술 충돌 (§5.2) |
| S9 | (쪽 그림 판독) 최소 에너지 경로 스냅숏 · TS 이미지 4 · O–O–F 병목 | |
| S10 | (쪽 그림 판독) 회전 배열 · 상대 에너지 (부분 회전 ≈0.15–0.20 · 기울임 ≈0.41 eV/f.u.) | 정규화 모호 (§14) |
| S11 | (쪽 그림 판독) NEB pristine/mode I/mode II · 면적 3.72 → 4.398 Å² | Li–F "1.303 Å" 는 물리적으로 의심 (§14) |
| S12 | (캡션) 0.2 ps 간격 궤적 스냅숏 | 정량 상관 (Li 도약 ↔ 회전) 분석은 없다 |
| S13 | (쪽 그림 판독 · **크롭 없음**) AIMD Arrhenius 4 점 · Ea 0.274 ± 0.025 · σ₃₀₀ 1.21 × 10⁻³ | 메인 세션 manual_crop 대상 |
| S14 | (캡션) in situ XRD 30–85 °C 13 패턴 | |
| S15 | (캡션) 지수 배정 · 반사별 열지도 | (101) 2θ 배정 확인 필요 (§14) |
| S16 | (캡션) (120) · (12-1) · (13-1) · (101) 면 그림 | |
| S17 | (쪽 그림 · 그림 안 표 읽음) 구조인자 분해 표 | F 합 · C 백분율 검산 통과 · 극한 산술은 §5.4 |
| S18 | (캡션) 무질서 모형 (n_rot/N 0 · 2/4 · 3/4) XRD vs 25 · 75 · 85 °C | 무질서 분율 정량 없음 |
| S19,S20 | (캡션) 40–80 °C 48 h · 80 °C 10 분–48 h 뒤 상온 XRD · 역전 유지 | 동역학적 갇힘 (준안정) 근거 |
| S21 | (캡션) Raman B–F · C–C 띠 세기 감소 | 배향 효과 배제 없음 |
| S22 | (쪽 그림 · **크롭 없음**) ⁶Li NMR −0.95 → −0.96 · −0.81 ppm | 메인 세션 manual_crop 대상 · 적분비 정량 없음 |
| S23 | (캡션) d(Li–F) 2.05 · 2.52 · 3.63 Å · CN_eff 5 · 4 · 4 | |
| S24 | (쪽 그림 판독) d- pellet (≈460 Ω) · 막 (≈55 Ω) Nyquist | 기하 검산 통과 · pellet 밀도 107 % (§14) |
| S25 | (쪽 그림 판독) 실험 Arrhenius 268–353 K · Ea 0.339 eV | ln σ 규약 · 두 계열 의미 미기재 |
| S26 | (쪽 그림 판독) DSC (85.2 °C 표지 · 과냉 ≈40 °C) · TG/DTA | AIMD 온도창과 대비 (§5.6) |
| S27 | (캡션) 1 회 · 3 회 녹임/굳힘 뒤 XRD | |
| S28 | (쪽 그림) 1 M 2.07 × 10⁻³ · 포화 1.18 × 10⁻³ S cm⁻¹ | |
| S29 | (쪽 그림 판독) Li‖SUS 부동 4.9–5.1 V 각 48 h | d- < 0.5 μA cm⁻² |
| S30 | (쪽 그림 판독) Li‖LCO 부동 4.4–5.0 V | 그림 눈금으로는 '< 5' 와 '< 10 μA cm⁻²' 를 구분할 수 없다 (§14) |
| S31 | (쪽 그림 대략 판독) 포화 액체 CV · 들쭉날쭉한 저전위 전류 | |
| S32 | (쪽 그림) Li‖Cu CE 99.31 % vs 90.52 % | 조건 (전류 · 용량) 미기재 |
| S33,S34 | (쪽 그림 판독) Li‖Li 0.8 · 1 mA cm⁻² · d- ≈1502 · ≈1065 h 단락 | 임계 전류 · 수명이 전류에 강하게 의존 |
| S35 | (캡션 · 정성) Li 표면 XPS · 포화 C=N–R vs d- LiF/Li₃N | d- N 1s 에도 C=N–R 표지가 있다 |
| S36 | (쪽 그림) Li‖Li EIS · R_ct 116 → 103 Ω vs 103 → 277 Ω | 중간 시점 (6 · 20 h) 호는 0 h 보다 컸다 [판독 · 쪽 그림 · ±15 Ω] |
| S37,S38 | (캡션) SEI 단면 SEM/EDS · ~10 μm (100 h) vs ~2 μm (500 h) | 순환 시간이 다른 비교 |
| S39–S41 | (쪽 그림 판독) Li‖LCO 4.5 · 4.7 · 4.8 V 장기 | §3e |
| S42 | (캡션) HRTEM CEI ≤8 nm vs 2–3 nm | 'directly enabling' 인과 표현 (§6) |
| S43,S44 | (캡션) HAADF-STEM · GPA 변형 지도 | 50 사이클 시점만 |
| S45 | (캡션) LCO 표면 XPS · LiF · Co–N≡C | |
| S46 | (캡션) TOF-SIMS 3D · LiF₂⁻ · CoCN⁻ 등 | |
| S47,S48 | (캡션) Co K XANES · EXAFS ≈1.4 Å 봉우리 증가 | 저자도 "requires further investigation" |
| S49 | (쪽 그림 판독) Li‖LFP 2C · 800 사이클 93.3 % | 기준 사이클 혼용 (§14) |
| Table S1 | 염 선별 (LiBOB · LiPF₆ · LiBF₄ · LiFSI) | 정성 |
| Table S2 | 결정학 자료 · 원자 좌표 · U_iso | 우리 계산의 출발 구조 |
| Table S3 | LCO + 무기 SSE 벤치마크 9 건 + 이 연구 5 전압 | 로딩 · C 율 없음 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **AIMD 온도창 전체가 녹는점 위다.** 500–1000 K 는 녹는점 (≈358 K) · TG 무손실 상한 (≈433 K) 을 모두 넘는다. 골격 유지는 "Minimal positional constraints were applied to the ADN layer" 에 기댄다. 그래서 "the underlying ion-transport mechanism remains essentially unchanged from room temperature to elevated temperatures" [인쇄 SI p.4] 는 **구속된 계에서 결합이 끊기지 않았다는 관찰** 에서 나온 추론이다. 녹는점 아래 직접 계산은 없다.
2. **"close agreement" 의 폭.** σ 2.65 배 · Ea 0.065 eV (규약을 맞추면 ≈0.091 eV) 차이다 (§3c). 실험 σ 는 유리섬유 복합 막의 겉보기 값이고, 계산은 단결정 2D 층의 등방 평균이다 (d 차원 [미확인]). 둘을 같은 양으로 놓을 근거가 없다.
3. **pristine σ 의 출처가 비어 있다.** 3 eV 장벽이라면 상온 볼츠만 인자는 ≈10⁻⁵¹ 이다 [카드 산술]. 측정된 2.38 × 10⁻⁷ S cm⁻¹ 는 이 bulk 경로로 설명되지 않는다. 입계 · 표면 · 결함 · 잔류 액상 같은 다른 경로가 pristine σ 를 정했을 수 있다. 그렇다면 d- 의 σ 상승도 같은 '다른 경로' 의 변화일 가능성이 남는다.
4. **무질서 → σ 인과가 분리되지 않았다.** 활성화 80 °C 는 녹는 흡열 표지 (85.2 °C) 보다 5 °C 낮고, "or directly heated up to 90 °C until molten" 도 같은 이름 (d-) 으로 부른다 [인쇄 SI p.2]. 부분 용융 · 재결정 · 입자 소결로 인한 접촉 개선을 배제하는 대조가 없다. 없는 것: 가열 온도별 σ 계열 · 같은 밀도 pellet 의 pristine vs d- · 무정형 분율 정량.
5. **무질서 분율을 정량하지 않았다.** XRD 역전 · Raman 감쇠 · NMR 갈라짐은 모두 정성이다. Rietveld 점유 · NMR 적분비 · f_rot 추정치가 없다. 구조인자 단순 극한에서 (12-1) 증가는 ~10 % 에 그친다 (§5.4) — 역전은 주로 (120) 감쇠에서 온다.
6. **회전 에너지 정규화가 모호하다** (§14 ①). '쉽게 접근 가능' 이라는 결론은 0.15 eV 를 회전 하나당 비용으로 읽을 때만 강하다. 0.15 eV 라도 353 K 평형 점유는 < 1 % 다 [카드 산술]. 따라서 '보존된 무질서' 는 평형이 아닌 동역학적 갇힘인데, 원문은 이 구분을 하지 않는다.
7. **실험 Ea 는 막 하나에서만 나왔다.** pristine · pellet Ea 가 없다. 그래서 '장벽이 낮아졌다' 를 실험으로 직접 보인 비교가 없다. σ 증가만 있다.
8. **pellet 밀도 산술이 이론 밀도를 넘는다** (§14 ④).
9. **창 판정 기준이 없다.** LSV onset 의 전류 기준 · 작업 전극이 적혀 있지 않다. 그림의 액체 두 곡선은 0.3 V 가까이 떨어져 있는데 본문은 "4.4 V for both" 다. '0 V' 쪽 하한은 CV (−0.2 V 까지) 의 석출/박리로 정한 것이고, 환원 분해 전하 정량은 없다.
10. **기계 주장에 기계 측정이 없다.** '압력이 필요 없음' · '응력 수용' 의 근거는 셀 결과와 사진뿐이다. 탄성률 · 경도 · 크리프 · 굽힘 시험이 없다. 저자도 "underscores further investigation into the origins of its effective stress accommodation" 이라고 한다.
11. **벤치마크 (Table S3 · Fig. 4I,J) 가 같은 조건이 아니다.**
    - 이 연구 양극 로딩 1.6 mg cm⁻² (4.9 V 에서 ≈0.40 mA·h cm⁻² [카드 산술]) 이다. 비교 셀의 로딩 · C 율 칸은 없다.
    - 음극도 다르다 (Li vs Li-In 대부분).
    - 전해질 두께 ~500 μm 는 무기 SSE 셀과 질량 · 에너지 밀도 기준이 다르다. 파우치 에너지 밀도 75 Wh kg⁻¹ [인쇄 SI p.3].
    - 무기 SSE 의 20–150 MPa 는 대개 '제작 + 운전' 압력이고, 0.8 MPa 는 운전 압력이다 — 정의 비교는 원문에 없다.
12. **4.9 V 고전압 주장의 구조적 근거가 짧다.** 4.9 V ~250 mA·h g⁻¹ 는 LCO 이론 용량 273.8 mA·h g⁻¹ (= F / (M_LCO × 3.6) = 96485 / (97.87 × 3.6)) 의 ≈91 % 다 [카드 산술 · 표준 상수]. 이 정도 탈리튬에서 구조가 유지된다는 근거는 50 사이클 시점의 HAADF/GPA 와 표면 분석뿐이다.
13. **SEM 비교의 순환 시간이 다르다** (포화 100 h vs d- 500 h · S37 · S38). 두께 차이 (~10 vs ~2 μm) 를 같은 시점 비교로 읽을 수 없다.
14. **Li‖Li 수명은 전류에 강하게 의존한다.** 0.1 mA cm⁻² 에서 ≈3029 h 에 단락 표지가 있고, 0.8 에서 ≈1502 h · 1 에서 ≈1065 h 에 단락했다. 본문 ">3000 hours without short-circuiting" 은 첫 조건의 '단락 전까지' 다. 임계 전류 (CCD) 측정은 없다.
15. **대조군이 약하다.** 모든 비교가 포화 ADN 액체 (니트릴 환원 중합이 심한 계) 다. 일반 탄산염 · 고체 대조는 없다.
16. **CIF 기탁이 없다** (CCDC 번호 [미확인]). Table S2 좌표는 Rietveld 결과로 적혀 있고, SCXRD (175 K) 결과와의 관계 (어느 쪽이 Table S2 인지) 가 분명하지 않다. U_iso 와 좌표 표준오차는 있다.
17. **층간 전도가 없는데** (Fig. 2D) 다결정 · 막 σ 에서 결정립 배향 · 연결 문제를 다루지 않았다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문이 쓴 분석**:

| 무엇 | 도구 · 방식 | 위치 |
|---|---|---|
| MSD → D → σ | Einstein 식 · 선형 구간 · Nernst–Einstein · Arrhenius 외삽 | [인쇄 SI p.4] |
| Li 확률밀도 등면 | pymatgen DiffusionAnalyzer (ref 62) · P = P_max/1024 | [인쇄 SI p.4 · Fig. 2C,D · S8 캡션] |
| 확산 오차 | He et al. (ref 90) → σ 오차 막대 · Ea = 기울기 표준오차 | [인쇄 S13 캡션] |
| NEB | 12 이미지 · improved tangent (ref 64) | [인쇄 SI p.5] |
| 병목 기하 | O–O–F 면적 · Li–F 거리 (정의 미기재) | [인쇄 S11 캡션] |
| CN_eff | Li–X (O · N · F) 거리 기준 (컷오프 미기재) | [인쇄 S23 캡션] |
| XRD 모의 · 구조인자 분해 | CIF → 모의 패턴 · F 를 ADN 층 + LiDFOB 층으로 나눔 (ref 75) · 도구 [미확인] | [인쇄 SI Note 4 · S17] |
| PDF 모의 | ADDIE (ORNL) | [인쇄 S6 캡션] |
| EIS 맞춤 | EC-Lab · (R1‖Q1) + Q2 | [인쇄 SI p.2] |
| DRT | DRT tools (ref 52) | [인쇄 SI p.3] |
| CE | PNNL 프로토콜 (ref 51) | [인쇄 SI p.3] |
| XAS | Athena | [인쇄 SI p.6] |
| 변형 지도 | GPA (geometric phase analysis) | [인쇄 S43 캡션] |
| SCXRD | SHELXT · Olex2 · BVS 로 Li 배정 | [인쇄 SI p.5 · p.9] |
| 수치 기록 | 그림 안 글자 (Ea · σ · 격자) · 캡션 · Table S2 · S3 · S17 그림 안 표 | — |

**우리가 한 판독 · 산술** (이 digest 안):
- **크롭 판독 6 장**: 가장 가까운 두 눈금으로 보간했다. 오차는 반눈금 수준으로 적었다 (예: Fig. 2E ±10 meV · Fig. 3F ±0.1 V · Fig. 3E ±8 Ω).
- **쪽 그림 판독 23 장**: 해상도가 낮아 오차를 넓게 잡았다 (예: S8C · S11 ±0.1 eV · S25 로그 ±30 %).
- **카드 산술**:
  - 결정학: 부피 · 밀도 · 원자 수 · 단사정 거리 · d-spacing 과 2θ
  - 조성: 몰랄 (1:1 · 합성 혼합)
  - 전도: 기하 저항 (pellet · 막) · 하중 → 압력 · Arrhenius 규약 변환 · 증가 배수 · 볼츠만 인자 · D 환산 (가정 명시)
  - 구조인자: 합 검산 · 극한
  - 셀: 사이클 선형 외삽 · 파우치 · 코인 면용량 · N/P 검산 (아래) · TG 잔량 · AIMD 시간 간격 vs C–H 주기
- **N/P 검산** [카드 산술 · Li 밀도 0.534 g cm⁻³ · 3860 mA·h g⁻¹ 는 표준 상수]: Li 50 μm = 50 × 10⁻⁴ cm × 0.534 × 3860 = 10.3 mA·h cm⁻² · LCO 7.05 mg cm⁻² × 228 mA·h g⁻¹ = 1.61 mA·h cm⁻² → N/P ≈ 6.4 (원문 6.6 과 같은 수준).

---

## 12. 적용 인사이트 ★

1. **Arrhenius 규약 · 오차 정의를 우리 보고에 고정한다.** 이 논문은 계산 (ln σT) 과 실험 (ln σ) 을 다른 규약으로 맞춘 뒤 "close agreement" 라고 썼다. 실험 구간에서 두 규약 차는 ≈k_B·T̄ ≈ 0.026 eV 다. 우리 MLIP-MD Ea (0.224–0.253 eV) 를 문헌과 대조할 때 **규약 (D · σ · σT) · 온도창 · ± 의 뜻 (기울기 SE / 시드 산포)** 을 반드시 같이 적는다. modelc 3-seed 0.197 ± 0.032 같은 산포값이 기울기 SE 보다 정직한 오차임을 보고서에서 강조할 수 있다.
2. **고온 MD → 상온 외삽은 '같은 기구' 가정을 명시해야 한다.** 이 논문은 녹는점 위에서 구속을 걸고 외삽했다. 우리 아지로다이트 계산도 고온점을 쓴다면 같은 질문 (상 변화 · 음이온 회전 · 무질서 동결) 을 받는다. 상온 근처 직접 궤적 (MLIP 가 가능하게 해 줌) 을 한두 점 넣으면 외삽 의존을 줄일 수 있다.
3. **'음이온 회전 → 병목 개방' 은 우리 무질서 축과 대응되는 개념이다.** 원문의 정량 사슬은 병목 면적 → NEB 장벽 → MD Ea 다. 우리 modelc (Cl-rich · 무질서) 에서 Ea 가 낮은 것을 설명할 때도 '병목 기하 (면적) 와 장벽' 을 짝지어 수치화하면 같은 형식의 근거가 된다. 계열이 다르므로 이 논문 값을 근거로 쓰지는 않는다.
4. **XRD 세기비를 무질서 지표로 쓰는 방식** (구조인자 층 분해 · 모의 패턴으로 세기비 vs 무질서 곡선) 은 우리 S/Cl 자리 무질서 모형의 실험 대조에도 그대로 쓸 수 있다. pymatgen XRD 모의로 바로 해 볼 수 있다. 이 논문의 약점 (분율 미정량) 을 피하려면 Rietveld 점유와 같이 써야 한다.
5. **기계 · 압력 축 메모**: 이 논문은 '압력 없이 작동' 을 녹는점이 낮은 재료 (T/T_m ≈ 0.83 · 우리 산술) 의 공정 성질로 얻었다. 탄성률 대비는 할 수 없다. 우리 C_ij · E_VRH (22–28 GPa) 축과 연결할 숫자가 없으므로, '부드러운 전해질 vs 아지로다이트' 비교 문장을 쓸 때 이 논문은 정성 사례로만 쓴다.

---

## 13. 인용 가능 문장 (영문 · 원문 그대로 + 우리 초안)

**(a) 원문 인용** — 쪽은 인쇄 쪽 (본문) · SI PDF 쪽. 괄호 안은 성격 (주장 · 방법 · 해석 · 한계).

1. "Although the layered-type pristine crystal shows limited ion transport, we unlocked fast conduction by means of engineering local disorder, guided by ab initio calculations." (p.1146 · 주장)
2. "The resulting disordered electrolyte exhibits a wide electrochemical window of 0 to 5.1 volts, supports stable lithium plating and stripping for more than 3000 hours, and inherits melt-infiltration capability, allowing intimate contact with electrodes." (p.1146 · 주장)
3. "Li||LiCoO2 solid-state cells made with this electrolyte retain ~80% capacity after 5900 cycles at a cutoff voltage of 4.6 volts under 0.8 megapascal." (p.1146 · 주장)
4. "Additionally, unstable electrolyte–electrode contact during fabrication and electrochemical cycling, particularly without external pressures reaching ~10 MPa, further limits cell performance (Fig. 1A) (10, 11)." (p.1146 · 동기)
5. "In this strongly ordered solid, we found that controlled disruption of local ionic ordering unlocks fast ion transport while preserving long-range crystallinity." (p.1146 · 주장)
6. "As shown in Fig. 1B, homogeneous solutions formed up to 1.79 mol kg−1 LiDFOB in ADN, whereas higher concentrations produced solid-rich mixtures accompanied by LiDFOB precipitation." (p.1147 · 관측)
7. "However, impedance analysis revealed a low lithium-ion conductivity of 2.38 × 10−7 S cm−1 (fig. S7)." (p.1147 · 관측)
8. "The minimum-energy pathway requires lithium ions to pass through a highly constricted triangular facet defined by O and F atoms from two DFOB anions, identifying the anion arrangement as the migration bottleneck (Fig. 2A and fig. S9)." (p.1147 · 계산 + 해석)
9. "First-principles calculations showed that configurations involving local DFOB rotation lie only ~150 meV per DFOB above the pristine structure at 0 K, indicating that such rotational disorder is thermally accessible (Fig. 2B and fig. S10)." (p.1147 · 계산 + 해석 · 정규화 주의 §14)
10. "The rotation of anions dynamically opens the O–O–F gate at the transition state (mode I) or deforms the constricted triangular facet into a rectangular facet (mode II), substantially lowering the migration barrier." (p.1147 · 해석)
11. "In this sense, the transport mechanism exhibits features reminiscent of Grotthuss-like structural diffusion (coordination-network rearrangement) (22, 28) while retaining a vehicular component through net lithium displacement (29)." (p.1147–1148 · 해석)
12. "Consistent with this mechanism, d-ADN-LiDFOB exhibits a low migration barrier of 0.28 eV (Fig. 2E), with Arrhenius analysis yielding an activation energy of 0.274 ± 0.025 eV and a room-temperature ionic conductivity of 1.21 × 10−3 S cm−1 (fig. S13)." (p.1148 · 계산값)
13. "Upon heating from 30° to 85°C, the diffraction peak positions were retained, indicating the preservation of the layered framework." (p.1148 · 관측)
14. "More detailed structure-factor analysis of ADN-LiDFOB revealed that selective disordering in the DFOB anion weakens the (120) reflection while enhancing the (12−1) reflection (figs. S15 to S17 and supplementary text 4)." (p.1148 · 해석)
15. "On the basis of these insights, we deliberately introduced disorder into ADN-LiDFOB by postheating activation at 80°C for 20 min followed by cooling to room temperature, yielding d-ADN-LiDFOB." (p.1148 · 방법)
16. "Further enhancement of the ionic conductivity through full densification proved challenging, likely because of the susceptibility of the MOF to compression-induced damage." (p.1148 · 한계)
17. "The resulting membrane-assisted d-ADN-LiDFOB reached an ionic conductivity of 4.56 × 10−4 S cm−1, with an activation barrier of 0.339 eV, representing an enhancement of nearly three orders of magnitude compared with the pristine ADN-LiDFOB (figs. S24B and S25)." (p.1148 · 측정값)
18. "This result is in close agreement with that predicted by AIMD simulations of the disordered model." (p.1148 · 해석 · §10-2 주의)
19. "The oxidation onset of d-ADN-LiDFOB was 5.1 V (versus Li/Li+), compared with 4.4 V for both the typical and saturated liquid electrolytes, as verified with potentiostatic floating tests (figs. S29 and S30)." (p.1149 · 측정값)
20. "Consistent with these results, the Li||Li symmetric cell stably cycles for more than 3000 hours without short-circuiting (Fig. 3H)." (p.1149 · 측정 · §14 주의)
21. "Increasing the upper cutoff voltage from 4.2 to 4.9 V increased the specific capacity delivered from the LiCoO2 cathode from 132.2 to ~250 mA·h g−1, without a noticeable reduction in CE." (p.1150 · 측정값)
22. "Raising the upper cutoff voltage enables improved energy density; however, this typically compromises the stability of both the electrode and electrolyte (37)." (p.1150 · 맥락)
23. "At an upper cutoff voltage of 4.9 V, the solid-state cell retained 80% capacity across 650 cycles (Fig. 4, D and E)." (p.1150 · 측정값)
24. "Collectively, these results demonstrate that DFOB-derived inorganic species and nitrile-mediated Co coordination passivate the LiCoO2 surface and suppress high-valent Co reactivity, enabling stable operation at high voltages." (p.1151 · 해석 · 인과 주장)
25. "Under a wide voltage window (3.0 to 4.9 V) and an external pressure of 8.23 × 10−2 MPa, the cells delivered an areal capacity of 1.6 mA·h cm−2 and retained ~80% of their capacity over 200 cycles at 0.5C (Fig. 4H)." (p.1151 · 측정값)
26. "Benchmarking against literature data highlights the functional capability of d-ADN-LiDFOB to operate at high voltages under low external pressures (Fig. 4, I and J) and underscores further investigation into the origins of its effective stress accommodation (40, 41)." (p.1151 · 한계 인정)
27. "Minimal positional constraints were applied to the ADN layer to prevent unphysical structural artifacts at elevated temperatures while all remaining degrees of freedom were fully relaxed." (SI p.4 · 방법)
28. "This indicates that the underlying ion-transport mechanism remains essentially unchanged from room temperature to elevated temperatures, with temperatures primarily enhancing mobility within the same crystalline framework rather than inducing a distinct high-temperature transport mode." (SI p.4 · 해석 · §10-1 주의)
29. "The resulting barriers were confirmed to be insensitive to further cell enlargement." (SI p.5 · 방법 · 자료 미제시)
30. "The uncertainty in Ea is the standard error of the fitted slope, and not a 95% confidence interval. σ300 is obtained by extrapolating the fit to 300 K, beyond the simulated temperature range." (SI p.29 · 한계 명시)
31. "The simulations revealed intrinsically sluggish lithium-ion transport, with lithium ions remaining strongly localized around their crystallographic sites and exhibiting essentially no long-range hopping." (SI p.10 · 계산 관측)
32. "Controlled heating was considered a suitable approach because thermal energy can facilitate local molecular reorientation and coordination rearrangement within the crystalline solvate without necessarily disrupting the parent framework (73, 74)." (SI p.10 · 방법 근거)
33. "Because the structure factor is a complex scattering amplitude, the contributions from the two subunits do not combine as independent intensities." (SI p.12 · 방법)
34. "These results demonstrate that the thermally induced disordered state remains preserved after prolonged heating across this temperature range, without detectable structural reordering or phase segregation." (SI p.13 · 해석)
35. "The DTA curve shows a distinct endothermic peak at approximately 85 °C, which is ascribed to melting point of d-ADN-LiDFOB." (SI p.42 · 관측)
36. "These observations are based on preliminary qualitative screening under the processing conditions used in this study." (SI p.66 · 한계)
37. "… thus directly enabling the observed high-rate cycling performance." (SI p.58 · S42 캡션 · 인과 단정)
38. "… though detailed structural origin requires further investigation." (SI p.16 · 한계 인정)

**(b) 우리 영문 초안 (defensible · 랩 표기)**:
- "Wang et al. (Science 2026) report a layered ADN–LiDFOB crystalline solvate whose room-temperature conductivity rises from 2.4 × 10⁻⁷ to 4.6 × 10⁻⁴ S cm⁻¹ (glass-fiber-supported membrane, Eₐ = 0.339 eV from ln σ) after an 80 °C anneal attributed to DFOB rotational disorder."
- "Their AIMD activation energy (0.274 ± 0.025 eV; slope standard error) was obtained at 500–1000 K, entirely above the electrolyte's ~85 °C melting point, with positional constraints on the ADN layer; the 300 K conductivity is an extrapolation."
- "The reported 0–5.1 V window is a kinetic LSV/floating-test window and is not comparable to thermodynamic grand-potential stability limits."
- "No elastic or creep data are reported; the low-pressure operation (0.8 MPa coin, 82 kPa pouch) is demonstrated only at the cell level."

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (산술 확인)

| # | 위치 | 내용 | 확인한 산술 | 판정 |
|---|---|---|---|---|
| ① | p.1147 ↔ Fig. S10 캡션 · 축 | 본문 "~150 meV per DFOB" · S10C 축 "eV/f.u." · 캡션 "~5 meV per atom" | 0.15 eV/f.u. ÷ 26 원자/f.u. = 5.8 meV/atom → 캡션 숫자는 **f.u. 평균** 과 맞다. 2×1×2 셀 (8 f.u.) 에서 회전 DFOB 하나의 비용은 회전 개수에 따라 0.15 × 8/N_rot = 0.15 eV (8 개 회전) – 1.2 eV (1 개 회전). 판독상 f_rot 0.25–1.00 의 점이 모두 0.15–0.20 eV/f.u. 에 몰려 있다 → 에너지가 회전 개수에 비례하지 않는다 (협동적) | 'per DFOB' 가 '회전한 DFOB 하나당' 인지 'f.u. 평균' 인지 원문 안에서 정해지지 않는다. 열 접근성 결론의 강도가 이 해석에 달려 있다 |
| ② | Fig. S11 캡션 | "elongation of the Li-F distance from 1.303 Å to 1.49 Å" | 같은 논문 안의 Li–F 값: Table S2 좌표 2.14 / 2.50 Å · S23 2.05 / 2.52 / 3.63 Å. 1.303 Å 는 이 값들보다 0.7 Å 이상 짧고, Table S2 의 B–F (1.376 · 1.391 Å) 보다도 짧다 [카드 산술] | 거리 정의 (어느 원자 쌍 · 어느 이미지) 가 적혀 있지 않다. 물리적으로 의심 · **원문 오기로 단정하지 않는다** [미확인] |
| ③ | Fig. S17 표 ↔ Table S2 격자 | (101) 2θ = 8.15° (λ 0.496 Å) | Table S2 격자 · λ 0.4963587 Å 로 (101): 1/d² = (1/a² + 1/c² − 2cosβ/(ac))/sin²β = (0.025939 + 0.025445 + 0.020352)/0.84313 = 0.085083 → d 3.428 Å → **2θ 8.30°**. 같은 식으로 (020) 3.62° · (120) 6.17° · (12-1) 6.55° · (13-1) 7.70° 는 표 (6.17 · 6.55 · 7.68) 와 맞는다. 8.15° 는 d 3.493 Å 에 해당하며 근처 정수 지수가 없다 | (101) 만 0.15° 어긋난다. 지수 배정 또는 축 설정을 확인해야 한다. Fig. 2F 의 ≈8.15/≈8.3° 쌍 해석에 걸린다 |
| ④ | SI p.2 ↔ Fig. S24A | pellet: "Approximately 100 mg" · 800 μm · 0.7854 cm² | 100 mg / (0.7854 × 0.080 cm³) = 1.59 g cm⁻³. 결정 밀도 (Table S2 · Z = 2 · 251.91 g mol⁻¹) = 1.490 g cm⁻³ → **107 %** | 질량이 ~100 mg 보다 작았거나 두께 정의가 다르다. 어느 쪽인지 원문으로 정할 수 없다 [미확인] |
| ⑤ | 초록 · p.1150 · Table S3 · Editor's summary | 4.6 V: "~80% … after 5900 cycles" · "stable cycling for 6000 cycles" · 85 %/4501 · (편집자 요약) "more than 6000 cycles" | 85 % → 80 % 선형 외삽: 4501 × 20/15 = 6001. 보고 5900 은 감쇠가 약간 가속된 것과 맞는다. 4.9 V: 504 × 20/15 = 672 vs 650 | 서로 모순은 아니다. '6000 cycles' 는 80 % 도달 이후까지 돌린 사이클 수로 읽힌다 |
| ⑥ | Fig. S49 캡션 | "capacity loss of 3.8 mAh g−1 … from the 5th to the 800th cycle, with capacity retention of 93.3% over 800 cycles" | 판독 용량 ≈123 mA·h g⁻¹ 에서 3.8 손실 = 3.1 % → 5 번째 기준 유지율 ≈96.9 %. 93.3 % 는 첫 사이클 기준이어야 맞는다 (Q₁ ≈ 128.6 · Q₅ ≈ 123.8 · Q₈₀₀ ≈ 120 이면 둘 다 성립) [카드 산술 · 판독값] | 기준 사이클이 섞여 있다. 수치 자체는 양립 가능 |
| ⑦ | p.1149 ↔ Fig. 3H 삽입 | "more than 3000 hours without short-circuiting" · 삽입 3028–3030 h 에 d- 계열 'Short-circuit' 화살표 | 단락 ≈3029 h [판독 ±0.5 h] > 3000 h | 문자 그대로는 모순이 아니지만, 3000 h 는 '수명 하한' 이 아니라 '단락 시점 직전' 이다 |
| ⑧ | p.1149 ↔ Fig. 3F | "4.4 V for both the typical and saturated liquid electrolytes" | 그림에서 1 M 은 ≈4.7 V · 포화는 ≈5.0 V 부터 눈에 띄게 오른다 [판독 ±0.1 V]. 그림 안 '4.4 V' 표지는 축 위 점선 끝에 있다 | onset 전류 기준이 적혀 있지 않아 같은 기준인지 판단할 수 없다 |
| ⑨ | Fig. S30 캡션 ↔ 그림 | d- "< 5 μA cm⁻²" (4.9 V 까지) | 그림의 점선은 10 μA cm⁻² 이고 y 눈금은 10 · 50 · 100 … 이다. d- 곡선은 4.4–4.9 V 에서 점선 아래, 5.0 V 단계에서 ≈10–12 [판독 ±3] | 그림 해상도로는 '< 5' 를 확인할 수 없다 (모순으로 단정하지 않음) |
| ⑩ | p.1148 ↔ S13 · S25 | "close agreement" (AIMD vs 실험) | σ 1.21 × 10⁻³ / 4.56 × 10⁻⁴ = 2.65 배 · Ea 0.274 (ln σT) vs 0.339 (ln σ) → σT 로 바꾸면 ≈0.365 (+k_B × 304.7 K) → 차 0.091 eV | 규약이 다른 두 값의 비교 |
| ⑪ | p.1148 | "nearly three orders of magnitude" (막 vs pristine) | 4.56 × 10⁻⁴ / 2.38 × 10⁻⁷ = 1916 = 10^3.28 · pellet 은 950 = 10^2.98 | 표현이 막 기준으로는 오히려 과소 — 모순 아님 |
| ⑫ | p.1147 ↔ S8 캡션 | pristine 장벽 ">1 eV" vs "~3 eV" | 판독 ≈3.1 · ≈3.2 eV | 모순 아님 (본문이 하한만 적음) |

**기타 단위 주의**: 포화 액체는 "1.7 M" (몰농도) 이고 용해 한계는 "1.79 mol kg⁻¹" (몰랄) 이다. 용액 밀도가 없어 두 값이 같은 상태인지 확인할 수 없다 [미확인].

### 14b. 인용 규율

- **계산 Ea 0.274 eV 를 인용할 때 붙일 조건**: AIMD (PBE-D3) · 500–1000 K (녹는점 위) · ADN 층 구속 · ± = 기울기 SE · ln σT. **우리 MLIP-MD 와 '같은 AIMD' 로 묶지 않는다.**
- **"0–5.1 V"** 는 동역학 창이다. 우리 grand-potential 창 (층①) 과 같은 문장 · 같은 표에 두지 않는다.
- **σ 값 세 개는 시료가 다르다**: pellet (2.26 × 10⁻⁴ · 1.249 MPa) · 유리섬유 막 (4.56 × 10⁻⁴) · AIMD 외삽 (1.21 × 10⁻³). 'd-ADN-LiDFOB 의 σ' 하나로 뭉뚱그리지 않는다.
- **기계 성질 · 전자구조 값은 원문에 없다** — 인용할 숫자가 없다.
- **벤치마크 (Table S3) 의 무기 SSE 수치는 소환값**이다. 이 논문이 잰 것이 아니다.
- **무질서 기구는 '모형과 일치' 수준**이다. '무질서가 σ 를 1000 배 올렸다' 를 인과로 인용하지 않는다 (§6 · §10-4).
- **D 환산값** (§3c · ≈1 × 10⁻⁵ cm² s⁻¹ @ 600 K) 은 우리 산술 (가정: 전 Li · Haven 1) 이다 — **인용 금지**.

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문 맥락) |
|---|---|
| 결정 용매화물 (crystalline solvate) | 염과 용매 분자가 정해진 화학량론으로 함께 결정을 이룬 것. 여기서는 LiDFOB : ADN = 1 : 1 |
| Li-MOF | 저자 명명. Li 이온이 골격 마디 (node) 이자 이동 이온인 배위 골격. Li 가 음이온 (DFOB) 과 직접 결합한다는 점을 MOF · 무기 SSE 와 닮았다고 본다 |
| DFOB · LiDFOB | difluoro(oxalato)borate 음이온 · 그 Li 염. B 에 F 2 개 + 옥살레이트 O 2 개 |
| ADN | adiponitrile, NC(CH₂)₄CN. 두 자리 (ditopic) 니트릴 · 저휘발 |
| O–O–F gate | Li 가 지나는 삼각면. 두 DFOB 의 O 2 개 + F 1 개 (S9 · S11). 면적 3.72 Å² |
| mode I / mode II | DFOB 회전이 병목을 여는 두 방식. I = 전이 상태에서 삼각면 꼭짓점이 비켜남 (dynamic gate opening) · II = 삼각면이 사각면으로 바뀜 (static gate widening) |
| f_rot · n_rot/N | LiDFOB 층 하나 (4 단위) 에서 회전시킨 단위의 분율 |
| CN_eff | Li–X (O · N · F) 거리로 센 유효 배위수 (컷오프 미기재) |
| Grotthuss-like / vehicular | 배위망 재배열로 전하가 릴레이되는 구조 확산 / 이온이 실제로 위치를 옮기는 운반 확산. 원문은 둘의 성격이 섞였다고 본다 |
| P = P_max/1024 | 확률밀도 등면을 그리는 문턱값 (최댓값의 1/1024) |
| Nernst–Einstein | σ = nq²D/(k_BT). 상관 (Haven 비) 을 무시한 환산 |
| He et al. 오차 | AIMD 확산계수의 통계 오차 추정법 (ref 90). 이동 이온 수 · 변위 기반 |
| 구조인자 층 분해 | F_total = F_ADN + F_LiDFOB · I ∝ \|F\|² = 자기항 + 간섭항. 반사별로 어느 층의 질서에 민감한지 판정 |
| (120)/(12-1) 역전 | 무질서 지표로 쓴 두 반사의 세기 순서 뒤바뀜. LiNiO₂ 의 (003)/(104) 비와 유비 |
| 용융 함침 (melt infiltration) | 85 °C 근처에서 녹인 전해질을 양극 공극 · 계면에 흘려 넣은 뒤 굳힘. 셀을 90 °C · 4 h 유지 |
| DRT | distribution of relaxation times. 임피던스를 시정수 τ 분포로 펼쳐 겹친 과정을 가름 |
| PNNL CE | Li‖Cu 에서 저장 Li 를 둔 채 반복 석출/박리해 평균 쿨롱 효율을 구하는 절차 (ref 51) |
| 부동 시험 (potentiostatic floating) | 일정 전압을 오래 유지하며 누설 전류로 산화 안정성을 봄 |
| CEI / SEI | 양극 / 음극 표면 분해 피막 |
| GPA | geometric phase analysis. 원자 분해 영상에서 격자 변형 지도를 얻는 법 |
| XANES 흡수단 이동 | Co K 흡수단이 낮은 에너지로 옮겨 가면 유효 산화수가 낮다는 해석 |
| P2₁/m | 단사정 공간군. 여기서 Li · B · F 가 거울면 y = ¼ 위에 놓인다 |
| T/T_m | 상대온도 (작동 온도 / 녹는점, K). 0.83 은 소성 · 크리프가 흔한 영역이라는 감각값 (원문에 측정 없음) |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이 실행에서는 litdb 의 다른 digest · INDEX 를 볼 수 없다. **이 편을 인용한 카드가 있는지** · **이 편이 인용한 문헌 가운데 litdb 카드가 있는지** 는 메인 세션이 grep 한다.
- 대조 후보 (원문 참고문헌 번호 · 서지는 원문 그대로):
  - ref 12 Dai 2023 *Nat. Energy* 8, 1221–1228 (점탄성 유리 전해질)
  - ref 13 Jung 2021 *ACS Energy Lett.* 6, 2006–2015 (pliable 할라이드)
  - ref 15 Prakash 2023 *Nat. Mater.* 22, 627–635 (공결정 고체 전해질)
  - ref 36 Xiao 2021 *Nat. Mater.* 20, 984–990 (전해질 용융 함침)
  - ref 42 Feng 2024 *Adv. Funct. Mater.* 34, 2316543 · ref 43 Zhang 2024 *Adv. Mater.* 36, e2305748 (LPSCl + LCO 셀)
  - ref 72 Wang 2015 *Nat. Mater.* 14, 1026–1031 (초이온 전도체 설계 원리)
  - ref 74 Sebti 2022 *J. Am. Chem. Soc.* 144, 5795–5811 (적층 결함과 Li 전도)
  - ref 94 Zhao 2025 *Science* 390, 199–204 (옥시할라이드 음이온 부격자)
- 이 카드들이 litdb 에 있으면 돌려줄 답:
  - ① 이 편은 ref 42 · 43 의 LPSCl 셀 값을 **벤치마크 소환값** 으로만 썼다 (20 MPa · 4.3 V · 85 %/332 · 85 %/165).
  - ② ref 36 의 '용융 함침' 개념을 유기 결정 전해질에 적용한 사례다.
- 참고: 참고문헌 ref 42 의 DOI 가 ref 41 과 같은 '10.1103/4783-dkt8' 로 인쇄되어 있다 (SI p.73 · 쪽 그림으로 확인). ref 42 는 *Adv. Funct. Mater.* 논문인데 DOI 접두가 APS (10.1103) 다 → 원문 참고문헌 쪽의 DOI 중복으로 보인다. 서지를 옮길 때 ref 42 DOI 는 쓰지 않는다.

<!-- 끝 보고
slug: wang2026_layered_li_organic_framework_electrolyte
크롭 54 장 (본 것 6 / 안 본 것 48)
  · 본 것: fig_1 · fig_2 · fig_3 · fig_S2 · fig_S5 · fig_S6
  · 안 본 48 장 중 쪽 그림으로 수치 판독: Fig. 4 · S7 · S8 · S9 · S10 · S11 · S17 · S24 · S25 · S26 · S28 · S29 · S30 · S32 · S33 · S34 · S36 · S39 · S40 · S41 · S49
  · 크롭 없는 S13 · S22 도 쪽 그림으로 읽었다
  · S31 · S36 은 쪽 그림 대략 판독 1–2 곳만 썼다 (§3d · §9)
  · 표 3 장은 PDF 글 층
핵심 값:
  · σ pristine 2.38e-7 → d- pellet 2.26e-4 · 막 4.56e-4 S/cm (25 °C) · 실험 Ea 0.339 eV (ln σ · 268–353 K)
  · AIMD PBE-D3 208 원자 500–1000 K · Ea 0.274 ± 0.025 eV (ln σT · 기울기 SE) · σ300 1.21e-3 (외삽)
  · NEB pristine ~3 eV → d- 0.28 eV
  · LSV 0–5.1 V · Li‖LCO 4.6 V 2C 0.8 MPa ~80 %/5900 사이클 · 녹는점 ≈85 °C
원문 내부 불일치 (§14a):
  ① 회전 에너지 'per DFOB' vs 'eV/f.u.' · '~5 meV/atom' 정규화 모호
  ② S11 Li–F 1.303 Å 가 원문 자신의 Li–F (2.05–3.63 Å) · B–F (1.38 Å) 보다 짧음
  ③ (101) 2θ 8.15° vs 격자 산술 8.30°
  ④ pellet 밀도 107 % (100 mg · 800 μm · 0.7854 cm² vs 결정 1.490 g/cm³)
  ⑥ LFP 유지율 기준 사이클 혼용
  ⑧ "4.4 V for both" vs Fig. 3F 곡선
  · 참고문헌 ref 42 DOI 가 ref 41 과 중복
남은 [미확인]:
  · AIMD/NEB 의 d- 무질서 배열 · ADN 구속 방식 · NVT 셀 부피 · 온도별 궤적 길이
  · D3 감쇠 형태 · NEB 끝점 (빈자리) 정의 · climbing image
  · pristine σ 측정 기하 · LSV onset 기준 · CIF 기탁 번호
못 한 것:
  · fig_4 와 SI 그림 다수는 크롭 미첨부 → 쪽 그림 저해상도 판독 (오차 넓음)
  · S13 · S22 크롭 없음 → 메인 세션 manual_crop 필요
  · INDEX · comparison · talks 대기열 · git 은 미처리 (메인 세션)
INDEX 행 제안:
  | wang2026_layered_li_organic_framework_electrolyte | Science 394, 1146 (2026) · ADN-LiDFOB 층상 결정 용매화물 'Li-MOF' · DFOB 회전 무질서로 σ 2.4e-7 → 4.6e-4 S/cm (막 · Ea 0.339 eV) · AIMD PBE-D3 208 원자 500–1000 K Ea 0.274 (녹는점 위 · ADN 구속) · LSV 0–5.1 V · Li‖LCO 4.6 V 0.8 MPa ~5900 사이클 · 기계 · 전자구조 값 없음 | ✅ |
comparison_vs_ours 에 넣을 점:
  · A 축 (이온전도): 계산 Ea 0.274 eV (AIMD · 녹는점 위 · 구속 · 기울기 SE) 는 우리 MLIP-MD 0.224–0.253 eV 와 같은 0.2–0.3 eV 띠지만 방법 · 온도창 · 오차 정의가 달라 직접 비교 금지
  · 방법 메모: Arrhenius 규약 (σT vs σ) 차 ≈k_B·T̄ 가 'close agreement' 판단을 바꾼다
  · B 축: LSV 5.1 V 는 동역학 창 → 우리 grand-potential 2.256 V 와 같은 표에 두지 않는다
  · C · D 축: 원문 값 없음 (넣지 않음)
-->
