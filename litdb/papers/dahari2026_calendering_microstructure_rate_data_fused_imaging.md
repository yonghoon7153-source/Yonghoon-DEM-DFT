<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) — API 한 번 호출로 썼다. 파일 저장 · git · 공유 표 (INDEX · comparison_vs_ours · properties · talks) 는 메인 세션이 맡는다.
     그림 크롭은 11 장이다 (본문 그림 10 + 본문 표 1 = tab_2). 모두 실행기 도구 (tools/litdb/extract_figures.py) 가 잘랐고, 손 크롭은 없다.
     추출기 경고: Table 1 (p.12) 은 '번호 공백 · p12 영역 없음' 으로 크롭이 없다. PDF 글 층과 p.12 쪽 그림으로 읽었다. 표가 맞고, 놓친 그림은 아니다.
       → ✅ 메인 세션 12-06: tab_1 을 손으로 잘랐다 (표 + 아래 캡션 · figures.json manual_crop).
     첨부로 본 그림 10 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_6 · fig_7 · fig_8 · fig_9 · fig_10.
       정량 그림 (Fig. 3 · 4 · 6 · 7 · 8 · 9 · 10) 은 패널마다 가장 가까운 두 축 눈금 사이를 화소로 보간해 판독했다 (scratchpad 계산 · 저장 안 함).
     안 본 그림: tab_2.png (표이므로 값은 PDF 글 층 p.19 와 쪽 그림으로 읽었다).
       SI (Supplementary Information — SI 그림 1–3 · Section A.3 · 3D 다물리 절 "Microstructure, interfacial resistance, and rate capability of 3D electrodes") 는 받지 못했다. ⚠ 12-06 밤 1저자 확인: ChemRxiv v1 페이지에 부속 (Supplementary) 파일이 없다 — 본문 PDF 26 쪽에도 SI 쪽이 없다 (크롭 = 4–21 쪽 본문 그림뿐) ⇒ SI 는 아직 공개되지 않았다. 이 카드의 [미확인 · SI] 표지는 그대로 두고, v2 또는 정식 출판 때 다시 확인한다.
       그 값은 모두 [미확인] 이다.
     쪽 표기: 이 digest 의 p.N 은 PDF 쪽이다. PDF p.1 = ChemRxiv 표지 (인쇄 번호 없음) · PDF p.2 = 원고 첫 쪽 (인쇄 번호 없음) · PDF p.3–26 = 인쇄 쪽 2–25 (인쇄 = PDF − 1).
       크롭 목록의 'p4' · 'p13' 같은 표기도 PDF 쪽이다.
     우리 값은 [D] (our_dft_baseline.md) 에 있는 것만 계 간 상대 비교로 언급한다. DEM · MPM · COMSOL 수치는 [D] 에 없어서 싣지 않는다. -->

# Can Electrode Microstructure Explain Rate Performance? Linking Calendering to Cell Behaviour via Data-Fused 3D Imaging and Electrochemical Modelling — Dahari, Courtier et al. (ChemRxiv preprint, 2026)

> slug `dahari2026_calendering_microstructure_rate_data_fused_imaging` · DOI `10.26434/chemrxiv.15013086/v1` · type `exp + 영상 기반 수송 계산 (TauFactor 2) + 연속체 (DFN/P2D · PyBaMM + PyBOP 맞춤) + 탐색용 3D 다물리 (SI) · 원자 단위 계산 0` · PDF `litdb/inbox/dem_api_20261206/9. Can Electrode Microstructure Explain Rate Performance Linking Calendering to Cell Behaviour via Data-Fused 3D Imaging and Electrochemical Modelling.pdf` (26 쪽 = ChemRxiv 표지 1 + 원고 25 · SI 받지 못함) · digested `2026-12-06` · status ✅ · 태그 **[외부]** · **동료 심사 전 preprint**
> elements: Li, Ni, Mn, Co, O, C
> methods: —  (해당 없음. 목록 기법 0 · 실험 = Xe PFIB-SEM (kintsugi Pt 충전) · micro-XCT · 정전류 율 시험 · 영상 계산 = GAN 데이터 융합 · SAMBA / Weka 분할 · ImageRep 대표성 · TauFactor 2 (tortuosity · 유효 전도도 · 경사 기반 표면적) · SNOW 유역 분할 · 연속체 = DFN (PyBaMM) + PyBOP 매개변수 맞춤 · 3D 다물리 (ARTISTIC INNOV · SI) · DFT · MD 0)
> 작성: Claude API (모델 [가림] · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 (반입 조수가 원문 PDF 와 [인쇄] 값 약 75 개를 대조 · 다름 0 · 카드 산술 표본 다시 셈 = 같음 · 고친 곳 = 배치 README)

> **저자** (원고 쪽 p.2 번호 기준): Amir Dahari\*† (1) · Nicola E. Courtier\* (2, 5) · Teo Lombardo (4) · Bartłomiej Winiarski (3) · Simon Daubner (1) · Emmanuel Yerumoh (4) · David A. Howey (2, 5) · Alejandro A. Franco (4) · Samuel J. Cooper (1).
> - 소속: 1 = Dyson School of Design Engineering, Imperial College London · 2 = Department of Engineering Science, University of Oxford · 3 = Thermo Fisher Scientific (Brno, Czech Republic) · 4 = LRCS, UMR CNRS 7314, Université de Picardie Jules Verne (Amiens) · 5 = Faraday Institution (Harwell).
> - \* = "These authors contributed equally." · † = 연락 메일 세 개 (adamirdahari@gmail.com · alejandro.franco@u-picardie.fr · samuel.cooper@imperial.ac.uk). '교신' 표지는 따로 없다 (p.2 각주).
> - ChemRxiv 표지 (p.1) 는 소속 번호를 다르게 매긴다 (3 = Faraday Institution · 5 = Thermo Fisher). §14 에 적었다.
> - 'Authorship' 절은 제목만 있고 비어 있다 (p.24). 이해충돌: "The authors declare no competing interests." (p.24).
>
> **판**: 표지는 "Posted on 30 November 2026 — CC-BY 4.0 — This is a preprint and has not been peer reviewed. Data may be preliminary." (p.1), 원고 날짜는 "November 29, 2026" (p.2) 이다. 게재처는 [미확인].
>
> **자금** (p.24):
> - Imperial President's Scholarship (AD)
> - Faraday Institution FIRG095 (NEC)
> - DFG Project number 578806410 (S.D.)
> - EU Horizon 2020 ERC "ARTISTIC" (772873) (AAF)
> - Ampere SAS CIFRE PhD fellowship (CIFRE agreement No.2024/1213 · ANRT) (AAF · EY)
> - RS2E 전지 시제품 라인 (Amiens) — 전극 시료를 만든 곳
> - Institut Universitaire de France (AAF)
> - EPSRC Open Plus Fellowship "AIMS-Deep" (UKRI4070) (SJC)
>
> **자료 · 코드** (p.24): "The data used to support these result is available at Zenodo." 라고만 하고 링크 · DOI 는 없다 ([미확인]). 코드는 "Code will be available on GitHub (link to be added on acceptance)." 이고, PyBaMM · PyBOP 저장소 주소만 인쇄되어 있다.
>
> **Jeff Sakamoto 는 저자가 아니다** (참고문헌 36 편에도 없다).
>
> **계보** (참고문헌 그대로 · 같은 그룹 도구 사슬):
> - kintsugi 영상 = Cooper, Roberts, Liu, Winiarski, *J. Electrochem. Soc.* 169(7):070512, 2022 [8]
> - ImageRep = Dahari, Docherty, Kench, Cooper, *Adv. Sci.* 12(34):e14149, 2025 [9]
> - 2D–3D 데이터 융합 GAN = Dahari, Kench, Squires, Cooper, *Adv. Energy Mater.* 13(2):2202407, 2023 [10]
> - SAMBA = Docherty et al., arXiv:2312.04197 [12]
> - SliceGAN = Kench & Cooper, *Nat. Mach. Intell.* 3:299–305, 2021 [18]
> - TauFactor 2 = Kench, Squires, Cooper, *JOSS* 8(88):5358, 2023 [19]
> - 생성 AI 미세구조 최적화 (CBD 10 % 규칙의 출처) = Kench et al., *Matter* 7(12):4260–4269, 2024 [20]
> - 경사 기반 표면적 = Daubner & Nestler, *J. Electrochem. Soc.* 171(12):120514, 2024 [11]
> - PyBOP = Planden et al., *JOSS* 10(116):7874, 2025 [30] → `planden2025_pybop_battery_model_parameterisation_design_optimisation` (2026-12-21)
>
> 🎤 관련 발표: 확인하지 못했다. 이번 실행은 `litdb/talks/*` 인입 대기열을 볼 수 없으니 메인 세션이 확인한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

**목적**: 캘린더링 → 미세구조 → 율 특성을 '데이터 융합 3D 영상 + 전기화학 모델' 로 잇는 방법을 우리 압축 침대 (DEM · MPM) · tortuosity (기하 · 수송 구분) · COMSOL 입력과 대조한다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 영상 — 장비 | **PFIB-SEM**: Thermo Scientific Helios G5 TriBeam (Xe 플라스마). BSE 신호를 retractable Concentric Backscatter (CBS) 검출기로 받고 5 keV · 1.6 nA, 단면은 전자빔에 수직이다. **micro-XCT**: Thermo Scientific HeliScan micro-CT Mk2 (2 mm collar). 시편은 1015 nm 펨토초 레이저로 1.2 mm 디스크를 잘라 만들었고, 네 조건 디스크를 내경 1.5 mm 유리관에 함께 쌓아 **한 번에** 찍었다. XCT 관전압 · 투영 수 · 노출 · Pt 증착 조건은 "provided in the Supplementary Information" 이라 받지 못했다. | [인쇄 p.6–7] · XCT · kintsugi 세부 [미확인 · SI] |
| ① 영상 — 해상도 | SEM 화소 **65.2 nm** · XCT 복셀 **610 nm** | [인쇄 p.16 · p.6] · 해상도 비 [카드 산술 610/65.2 = 9.36] |
| ① 영상 — 시야 · 시료 수 | 디스크마다 폭 700 µm 트렌치 (Xe 2.5 µA · 30 keV) 를 파고, 길이 ≈200 µm 단면에 kintsugi 를 적용했다. 조건당 단면 5 개를 모았고 실제 쓴 영상은 4 · 4 · 4 · 5 장이다. SEM 영상 높이는 1300 · 1224 · 1124 · 900 화소다. | [인쇄 p.7 · Fig. 4 캡션 p.14 · p.14] · 높이 [카드 산술 ×65.2 nm = 84.8 · 79.8 · 73.3 · 58.7 µm] |
| ① 영상 — 융합 | GAN 데이터 융합 (ref 10) 을 **조건마다 따로 학습**했다. 생성 부피는 "retained the XCT-derived active-material scaffold while adding SEM-derived pore and carbon-binder morphology" (p.9). 생성 입방체는 변 424 복셀 (≈28 µm) 이고 조건당 50 개 (유효 변 ≈1500 복셀 ≈100 µm) 다. 망 구조 · 학습 조건은 본문에 없다. | [인쇄 p.8–9] · 망 [미확인] · 생성 복셀 [카드 산술 28 µm/424 = 66 nm ≈ SEM 화소] |
| ① 영상 — 분할 | **SEM**: SAMBA Segment, 성긴 사람 표지로 3 상 (기공 · AM · CBD) 분할. 분할 전 대비 정규화를 했고 **조건별 분류기**를 썼다 ("a single classifier applied across all calendering conditions produced poorer segmentation performance", p.8). **XCT**: Fiji 3D Weka 로 2 상 (AM / 기공+CBD). | [인쇄 p.7–8] |
| ② 지표 — 정의 | **φ** (SEM 3 상 분할) · **두께** (SEM, XCT 와 대조) · **τ** (TauFactor 2 다상 풀이, CBD 에 기공 이온 전도도의 10 % 부여) · **a_s** = (A_AM–pore + 0.5 A_AM–CBD)/V (경사 기반, Eq. 1) · **σ_eff** (NMC 0.001 S/m · CBD 760 S/m × 10 %) · **R** (XCT SNOW 유역 · 부피 가중 등가 반경) · 구형도 · 원형도 4πA/P² | [인쇄 p.9–10 · Eq. (1)] |
| ② 지표 — 값 | Table 2 (Cal0 → Cal30): AM 0.377 → 0.562 · 기공 0.476 → 0.181 · CBD 0.147 → 0.257 · 두께 90.9 → 61.2 µm · τ 1.67 → 2.73 · σ_eff 6.60 → 27.06 S m⁻¹ · R 5.87 → 5.10 µm · a_s 0.885 → 1.956 µm⁻¹. ⚠ **a_s · σ_eff (· τ) 는 Fig. 6 · Fig. 8 · Table 1 이 쓰는 값과 묶음이 다르다** (§14 ①). | [인쇄 Table 2 p.19] · [판독 Fig. 6 · Fig. 8] |
| ② tortuosity — 기하 vs 수송 | 논문의 τ 는 TauFactor 2 의 **정상 확산 (유속) 풀이**에서 얻은 tortuosity factor 이고 경로 길이 (기하) tortuosity 가 아니다. 아래-해상도 CBD 나노기공을 10 % 전도상으로 넣었다. "The reported electrolyte tortuosity therefore reflects both the resolved pore geometry and an assumed sub-resolution contribution from the nanoporous CBD." (p.10). 계산 방향 (두께 방향인지) · 경계 조건 · τ 정의식에 쓴 ε 는 본문에 없다. 분리막 'τ_sep ≈ 4.1' 은 1/ε^1.5 (MacMullin 꼴) 값이다. Bruggeman 대비 영상 τ 는 1.24–1.52 배다. | [인쇄 p.9–10 · Table 1] · 방향 · ε 정의 [미확인] · [카드 산술 0.39^−1.5 = 4.11 · 0.39^−0.5 = 1.60 · §5.6] |
| ② 탄소 결합제 상 (CBD) | 3 상 중 하나이고, kintsugi Pt 로 기공과 구분했다. "approximately 50% nanoporous" (수은 다공도 ref 27) 로 가정해 표면적 · 이온 · 전자 계산에 모두 반영했다. 분율은 0.147 → 0.257 이다. | [인쇄 p.9 · Table 2] · CBD 면적당 부피 비보존 [카드 산술 §5.8] |
| ③ 모델 — 차원 | **DFN (P2D: 두께 방향 1D + 입자 반경 방향)**, NMC–Li 금속 반쪽 전지, PyBaMM v26.4.3 · PyBOP v26.10. 주변 온도 298.15 K 만 적혀 있고 열 모델 여부는 없다. | [인쇄 p.9 · Table 1] · 열 모델 [미확인] |
| ③ 모델 — 입력 | Table 1 의 네 부류: 미세구조 7 (두께 · 면적 · φ_AM · ε (CBD 의 50 % 포함) · τ · R · σ_eff) · 실험 3 · 공유 10 (전해질 4 물성은 ref 23 함수) · 맞춤 5 (OCP · β · D_s · m⁺ · R_s) | [인쇄 Table 1 p.12] |
| ③ 모델 — 보정 | Cal30 Rep1 로 D_s 와 m⁺ 를 맞추고 이때 R_s = 0 으로 고정했다 (ref 4 방식). β 는 셀별 C/50 용량으로 정했다. 나머지 7 셀은 **R_s 하나만** PyBOP 으로 맞췄다. 비용은 8 율의 시간 가중 평균 절대 전압 오차다 (Eq. 4–5). | [인쇄 p.9–11] · 최적화 알고리즘 [미확인] |
| ③ 3D | ARTISTIC INNOV 로 조건당 ≈28 µm 부피 1 개를 3D 다물리 풀이했다. "indicative" 로만 내놓았고 수치는 SI 에 있다. | [인쇄 p.9 · p.23] · 값 [미확인 · SI] |
| ④ 결론 — 어디까지 설명하나 | "The model therefore demonstrates consistency between the measured microstructural trends and the electrochemical response, rather than unique prediction of performance from microscopy alone." (p.23). 영상 지표는 모두 **단조**인데 성능은 **비단조** (Cal10 최저) 다. 이 비단조는 맞춘 R_s 가 흡수했다. 고체상 옴 손실은 작고 (Fig. 10), 방전 끝 급락은 재현하지 못했으며 전해질 수송 제한 영역에는 도달하지 않았다. | [인쇄 p.19–23] · [판독 Fig. 8 · 9 · 10] |
| ⑤ 공개 데이터 · 코드 | Zenodo (링크 없음) · 논문 코드는 "link to be added on acceptance" · 공개 도구는 PyBaMM (github.com/pybamm-team/pybamm) · PyBOP (github.com/pybop-team/PyBOP) | [인쇄 p.24] · Zenodo 주소 [미확인] |
| ⑥ 우리 압축 침대 (DEM · MPM) 와 맞출 것 | **공정**: 2 롤 지름 25 cm · 롤 60 °C · 0.54 m/min · 간극으로 밀도 제어. **선하중 · 압력 · 간극 값 · 조성 wt% 는 원문에 없다.** **입력**: 입경 분포 (Fig. 7a: 등가 반경 ≈1.5–15 µm, 부피 가중 평균 5.92 µm) · 구형도 0.86–0.90. **검증 표적**: 조건별 두께 · φ (Table 2). AM 면적당 부피는 보존된다 (34.3–35.0 µm). | [인쇄 p.6 · Fig. 7 · Table 2] · 하중 · 조성 [미확인] · [카드 산술 §3a] |
| ⑦ COMSOL 입력 | Table 1 전체 (전해질 κ 1.182 S/m · D_e 2.905×10⁻¹⁰ m²/s · t⁺ 0.325 · TDF 2.201 · c₀ 1000 mol/m³ · D_s 1.607×10⁻¹³ m²/s · m⁺ 2.586×10⁻⁶ A m⁻² (m³ mol⁻¹)^1.5 · c_theor 48 237 mol/m³ · β 0.588 · 분리막 25 µm / 0.39) + OCP Eq. (3). 단위는 PyBaMM 관례다. | [인쇄 Table 1 · Eq. 3] |

---

## 1. 한 줄 요약

**질문 · 설계**: NMC111 다공 양극을 네 단계 (목표 두께 감소 0 · 10 · 20 · 30 %) 로 캘린더링했다. kintsugi PFIB-SEM (65 nm) 과 micro-XCT (610 nm) 를 GAN 으로 융합해 대표성 있는 3D 3 상 미세구조를 만들고, 거기서 뽑은 φ · τ · σ_eff · a_s · R 을 DFN 에 고정 입력으로 넣었다.

**모델 결과**: 셀마다 **직렬 저항 R_s 하나만** 맞추고도 8 셀의 방전 곡선을 대체로 재현했다.

**한계**: 성능의 비단조 (약하게 누른 Cal10 이 가장 나쁨) 는 단조로 변하는 영상 지표가 아니라 **맞춘 R_s 가 흡수**했다. 저자들도 이 일치는 "consistency" 이지 "unique prediction" 이 아니라고 스스로 못 박는다.

**우리 쪽 경고**: 본문 Table 2 와 그림 (Fig. 6 · 8) · Table 1 의 미세구조 값 묶음이 서로 어긋난다 (§14).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Dahari, Courtier (공동 1 저자) · Lombardo · Winiarski · Daubner · Yerumoh · Howey · Franco · Cooper | ChemRxiv preprint (2026-11-30 게시 · 원고 2026-11-29) · 동료 심사 전 | 10.26434/chemrxiv.15013086/v1 | LiNi₁/₃Mn₁/₃Co₁/₃O₂ (NMC111) + Super C65 + PVdF · 1.0 M LiPF₆ EC:DMC (1:1 wt) · Li 금속 반쪽 전지 · wt% [미확인] | 실험 (제조 · 율 시험 · 영상) + 영상 계산 + DFN 맞춤 |

**동기**:
- 캘린더링은 체적 에너지 밀도와 기계 일체성을 높인다. 동시에 "porosity, tortuosity, particle contacts, and interfacial impedances" 를 바꾸며, 율 특성을 좋게도 나쁘게도 만든다 (p.2, ref 1 · 15 · 16 · 36).
- 고율에 중요한 지표 (전해질 유효 수송 · 전자 침투) 는 나노 특징과 상 연결성에 민감한데, 이것을 잘 재기 어렵다 (p.3).
- XCT 는 시야는 넓지만 CBD 를 못 가르고 (ref 29), FIB-SEM 은 해상도는 되지만 부피가 작고 pore-back 인공물이 있다 (ref 8) (p.3).

**질문**: "how far calendering-induced changes in cathode performance can be interpreted using microscopy-derived microstructural information" (p.4). 목표는 캘린더링 효과를 보이는 것 자체가 아니다. "to assess how much explanatory constraint can be obtained from image-derived microstructure" (p.5) 가 목표다.

**설계상 핵심**:
- (i) 표현력 있는 영상: kintsugi + XCT + 융합 + ImageRep.
- (ii) 맞춤 자유도 제한: 공유 매개변수는 한 셀에서만 보정하고, 셀별로는 R_s 하나만 맞춘다.
- (iii) 불일치를 분석의 대상으로 둔다: "Missing physics? · Segmentation limits? · Unresolved microstructure? · Model assumptions? · Limited representativity?" (Fig. 1 오른쪽 아래 상자).

---

## 3. 핵심 수치 총정리 ★

### 3a. 전극 · 공정 · 두께 · 하중

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 활물질 | NMC111 (Umicore) · ρ = 4.653 g cm⁻³ · 제품명 · 입도 등급 없음 | [인쇄 p.6] · 등급 [미확인] |
| 도전재 / 결착제 / 용매 | C-NERGY™ Super C65 (IMERYS, ρ 1.834) · Solef™ PVdF (Solvay, ρ 1.791) · NMP (BASF, ρ 1.028) g cm⁻³ | [인쇄 p.6] |
| 조성 | **원문에 없음** — wt% · 부피 % 모두 없다. Fig. 3 범례의 접두 '90' (예: 90Cal10_R1) 의 뜻도 원문에 없다. | [미확인] |
| 슬러리 | 고형분 총량 ∼65 g · Dispermat CV3-PLUS 고전단 혼합 2 h · 25 ± 1 °C (수냉) · 고형분율 · 회전수 없음 | [인쇄 p.6] · 고형분율 · rpm [미확인] |
| 도포 · 건조 | comma-gap (People & Technology PDL-250) · 22 µm Al 집전체 · comma gap 300 µm · 0.3 m/min · 길이 1 m 오븐 두 개 (80 °C → 95 °C) | [인쇄 p.6] |
| 캘린더링 | BPN250 (People & Technology, Korea) · 2 롤 지름 25 cm · "electrode density was controlled by adjusting the gap" · 0.54 m/min · 롤 60 °C | [인쇄 p.6] · 선하중 · 압력 · 간극 값 · 통과 횟수 [미확인] |
| 조건 이름 | Cal0 · Cal10 · Cal20 · Cal30 = **목표** 두께 감소 % ("intended calendering setting rather than the compression measured", p.6) | [인쇄 p.6] |
| 두께 (SEM) | 90.9 · 85.0 · 77.7 · 61.2 µm (Table 1 의 Cal0 = 90.89 µm) | [인쇄 p.16 · Table 2 · Table 1] |
| 두께 (XCT) | 91.45 · 86.18 · 78.95 · 61.95 µm. SEM 과의 차 < 1.3 µm ("around 2 XCT pixels thicker") | [인쇄 p.16] · 차 [카드 산술 0.55 · 1.18 · 1.25 · 0.75 µm = 0.9–2.0 복셀] |
| 두께 감소율 | 세 벌이 인쇄되어 있다 — p.6: 6.5 · 14.1 · 32.6 % / p.16: 6.9 · 14.5 · 32.6 % / Fig. 8 x 축 눈금: 6.5 · 14.5 · 32.7 | [인쇄] · SEM 두께로 [카드 산술 (90.9−L)/90.9 = 6.49 · 14.52 · 32.67 %] → Fig. 8 눈금과만 맞는다 (§14) |
| 하중 | 15.53 ± 0.17 mg cm⁻² (평균 ± 표준편차, "c. 1%") | [인쇄 p.12] |
| 하중의 정체 | NMC 하중으로 보인다: [카드 산술] 15.53 mg cm⁻² × 1.327 cm² × 170 mAh g⁻¹ = 3.503 mAh = Table 1 'Nominal cell capacity 3.504 ± 0.042 mA h' | [인쇄 Table 1 · p.6] |
| 전극 면적 | 1.327 cm² (CR2032 · 반쪽) | [인쇄 p.6] · [카드 산술 지름 13.0 mm] |
| AM 등가 두께 (질량) | [카드 산술] 15.53 mg cm⁻² ÷ 4.653 g cm⁻³ = 33.4 µm | — |
| AM 등가 두께 (영상 φ×L) | [카드 산술] 0.377×90.9 = 34.27 · 0.409×85.0 = 34.77 · 0.450×77.7 = 34.97 · 0.562×61.2 = 34.39 µm → **±1 % 안에서 보존**된다. 원문 p.18 의 "active-material volume per unit electrode area remains similar" 와 맞는다. | Table 2 |
| 질량 수지 φ_AM | [카드 산술] 33.38/L = 0.367 · 0.393 · 0.430 · 0.545. SEM φ 보다 0.010–0.020 낮다. Cal0 · Cal10 은 ImageRep 95 % CI 안이고, Cal20 · Cal30 은 CI 하한 (0.435 · 0.550) 바로 밖이다. | 가정: 모든 시료 하중 = 15.53 |

### 3b. 영상 · 대표성

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| XCT 상분율 상대 95 % CI 반폭 | 0.8 · 1.0 · 0.9 · 1.4 % (C0 · C10 · C20 · C30) | [인쇄 p.12] |
| SEM AM 상대 95 % CI 반폭 (최종 영상 묶음) | 4.82 · 4.10 · 3.38 · 2.32 % → 절대 ±0.018 · ±0.017 · ±0.015 · ±0.013 | [인쇄 p.13] |
| SEM AM 95 % 구간 | [0.359, 0.395] · [0.393, 0.426] · [0.435, 0.465] · [0.550, 0.576] | [인쇄 p.13] |
| 단일 SEM 영상 CI 반폭 | ≈12.1 · ≈7.4 · ≈7.15 · ≈5.3 % | [판독 Fig. 4b · 눈금 0/5/10 % 보간 · ±0.2 %] |
| 목표 | SEM 추가 촬영 판단에는 5 % (Fig. 4b 점선), 생성 부피 수 결정에는 3 % (p.8) | [인쇄] |
| SEM 영상 높이 | 1300 · 1224 · 1124 · 900 화소 (FOV "−31%") | [인쇄 p.13 · Fig. 4c0 제목] · [카드 산술 900/1300 = 0.692] |
| 특성 길이 CLS | 70.3 → 46.0 화소 ("−35%") | [인쇄 p.13 · Fig. 4c1] · [카드 산술 ×65.2 nm = 4.58 → 3.00 µm · 46.0/70.3 = 0.654] |
| CLS 중간 조건 | Cal10 ≈4.05 µm · Cal20 ≈3.47 µm | [판독 Fig. 4c1 · 눈금 3/4/5 µm 보간 · ±0.05 µm] |
| 유효 독립 표본 Area/CLS² | ≈2660 · ≈3390 · ≈4110 · ≈5560 (제목 "+103%") | [판독 Fig. 4c2 · 눈금 1000 간격 · ±50] · 비 [카드 산술 (5×900)/(4×1300) × (70.3/46.0)² = 2.02 → +102 %] |
| 단조 증가 확률 | P(φ_Cal0 < φ_Cal10 < φ_Cal20 < φ_Cal30) = 0.995 | [인쇄 p.14] · 유도는 SI Section A.3 [미확인] · 가우스 근사로 [카드 산술 Φ(2.62) × Φ(3.45) ≈ 0.9956 × 0.9997 = 0.995] |
| 생성 부피 | 변 424 복셀 (≈28 µm) × 50 개/조건 · 유효 변 ≈1500 복셀 (≈100 µm) | [인쇄 p.8] · [카드 산술 424 × 50^(1/3) = 1562 복셀 · ×65.2 nm = 102 µm] |

### 3c. 미세구조 지표 — 두 값 묶음을 가른다 (★)

| 지표 | Cal0 | Cal10 | Cal20 | Cal30 | 출처 |
|---|---|---|---|---|---|
| AM 분율 (Table 2) | 0.377 | 0.409 | 0.450 | 0.562 | [인쇄 Table 2 p.19] |
| AM 분율 (본문 · Fig. 4a) | 0.377 | 0.410 | 0.450 | 0.563 | [인쇄 p.13 · Fig. 4a 범례] |
| 기공 분율 | 0.476 | 0.394 | 0.329 | 0.181 | [인쇄 Table 2] |
| CBD 분율 | 0.147 | 0.197 | 0.221 | 0.257 | [인쇄 Table 2] (세 상 합 = 1.000 [카드 산술]) |
| DFN ε (기공 + CBD 의 50 %) | **0.5495** | 0.4925 | 0.4395 | 0.3095 | Cal0 [인쇄 Table 1] · 나머지 [카드 산술 기공 + 0.5×CBD] · Fig. 8 좌 다공도 비 0.91 · 0.80 · 0.57 [판독] 과 맞음 |
| 두께 (µm) | 90.9 | 85.0 | 77.7 | 61.2 | [인쇄 Table 2] |
| τ (Table 2 · 본문 p.17) | 1.67 | 1.91 | 2.22 | 2.73 | [인쇄] — Table 1 의 Cal0 = **1.7011** |
| σ_eff (S m⁻¹) (Table 2 · 본문 p.16) | 6.60 | 8.30 | 19.87 | 27.06 | [인쇄] — Table 1 의 Cal0 = **4.6008** |
| σ_eff 앙상블 평균 (Fig. 6b) | ≈4.2 | ≈7.3 | ≈16.6 | ≈28.4 | [판독 Fig. 6b · 눈금 10 S/m 간격 보간 · ±0.5] |
| a_s (µm⁻¹) (Table 2) | 0.885 | 1.289 | 1.775 | 1.956 | [인쇄 Table 2] · 본문 p.15 "approximately 0.9 … to 2 µm⁻¹ … as shown in Figure 6" |
| a_s 앙상블 평균 (Fig. 6a) | ≈0.60 | ≈0.745 | ≈0.855 | ≈0.895 | [판독 Fig. 6a · 눈금 0.2 간격 보간 · ±0.01] |
| 입자 반경 R (Table 2 · DFN 입력이라 함) | 5.87 | 5.51 | 5.27 | 5.10 | [인쇄 Table 2] (Table 1 Cal0 5.87) |
| R̄_vol (XCT · 본문 p.18 · Fig. 7a) | 5.92 | 5.55 | 5.36 | 5.09 | [인쇄 p.18 · Fig. 7a 범례] |
| S̄_vol 구형도 (XCT) | 0.90 | 0.90 | 0.86 | 0.86 | [인쇄 p.18 · Fig. 7b] |
| R̄_area (SEM 2D) | 3.75 | 3.67 | 3.26 | 3.34 | [인쇄 p.18 · Fig. 7c] |
| C̄_area 원형도 (SEM) | 0.60 | 0.53 | 0.52 | 0.49 | [인쇄 Fig. 7d] (본문 p.18 은 0.60 → 0.49 만) |
| a_s 로 역산한 등가 반경 3φ/a_s (Table 2 묶음) | ≈1.25 (1.28) | 0.95 | 0.76 | ≈0.85 (0.86) | 끝값 [인쇄 p.17] · 괄호와 중간 둘 [카드 산술] → **Cal20 이 최소라 단조가 아니다** |

**두 묶음 판정** ([카드 산술] · 자세한 것은 §14 ①):
- Fig. 8 좌의 정규화 값을 보면 σ_eff 는 ≈1.69 · 3.64 · 6.16, a_s 는 ≈1.24 · 1.42 · 1.50 이다 [판독].
- 이 값에 Table 1 의 Cal0 (σ = 4.6008) 를 곱하면 σ ≈ 7.8 · 16.8 · 28.3 S/m 이 되어 **Fig. 6b 평균과 맞는다**. a_s 비 역시 Fig. 6a 평균 비 (0.745/0.60 = 1.24 · 1.425 · 1.49) 와 맞는다.
- Table 2 의 비 (σ: 1.26 · 3.01 · 4.10 · a_s: 1.46 · 2.01 · 2.21) 와는 맞지 않는다.
- ⇒ **(B) 묶음 = Table 1 · Fig. 6 · Fig. 8 / (A) 묶음 = Table 2 · 본문 p.15–17**.
- DFN 이 실제 쓴 반응속도 비 (Fig. 8 우) 는 (B) 로만 재현된다 (§5.9).

### 3d. 전기화학 (율 특성 · Fig. 3)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 정상 (nominal) 비용량 | ≈170 mA h g⁻¹ (전류 설정 기준) | [인쇄 p.6] |
| C/50 방전 (화성) 비용량 | ≈148–152 mAh g⁻¹ (네 조건 모두) | [판독 Fig. 3 왼쪽 · C/10 묶음 왼쪽 첫 점 · 눈금 20 간격 보간 · ±1.5] |
| Cal30 Rep1 C/50 용량 | 3.108 mA h | [인쇄 p.10] · [카드 산술 ÷ (15.53 × 1.327 mg) = 150.8 mAh g⁻¹] |
| 1C 까지 상대 용량 | 네 조건 거의 같다: C/10 ≈0.96 · C/5 ≈0.94 · C/2 ≈0.905 · 1C ≈0.87 | [판독 Fig. 3 가운데 · ±0.01] |
| 2C 상대 용량 | Cal0 · Cal20 · Cal30 ≈0.82 · Cal10 ≈0.79 | [판독 · ±0.01] |
| 5C 상대 용량 | Cal0 ≈0.43–0.45 · Cal10 ≈0.41 · Cal20 ≈0.54–0.56 · Cal30 ≈0.56–0.585 | [판독 · ±0.01] |
| 10C 상대 용량 | Cal0 ≈0.02 · Cal10 ≈0.01 · Cal20 ≈0.07 · Cal30 ≈0.18 | [판독 · ±0.01] |
| 체적 용량 C/50 | ≈258 · ≈271 · ≈299 · ≈385 mAh cm⁻³ | [판독 Fig. 3 오른쪽 · 눈금 50 간격 · ±3] · Cal30/Cal0 = 1.49 ≈ 두께 비 90.9/61.2 = 1.485 [카드 산술] |
| 체적 용량 10C | ≈5 · ≈2 · ≈22 · ≈68 mAh cm⁻³ | [판독 · ±3] |

### 3e. 모델 매개변수 (Table 1 + 셀별 맞춤)

| 부류 | 매개변수 | 값 (Cal0 대표) | 표지 |
|---|---|---|---|
| 미세구조 | 두께 · 면적 · φ_AM · ε (CBD 50 % 포함) · τ · R · σ | 90.89 µm · 1.327 cm² · 0.377 · 0.5495 · 1.7011 · 5.87 µm · 4.6008 S m⁻¹ | [인쇄 Table 1 p.12] |
| 실험 | 주변 온도 · 전압창 · 정상 용량 | 298.15 K · 3.2–4.2 V · 3.504 ± 0.042 mA h | [인쇄] |
| 공유 | c_theor | 48 237 mol m⁻³ (본문 p.11: 48.24 mol/L) | [인쇄] · 역산 분자량 [카드 산술 4653/48237 = 96.46 g mol⁻¹] · 이론 비용량 [카드 산술 48 237 × 96 485 / 4653 = 1.000×10⁶ C/kg = 277.8 mAh g⁻¹] |
| 공유 | 분리막 두께 · 다공도 · Bruggeman | 25 µm · 0.39 · 1.5 ("i.e. τ_sep ≈ 4.1") | [인쇄] · §14 ⑧ |
| 공유 | 전해질 κ · D_e · c₀ · t⁺ · TDF (ref 23 함수의 초기값) | 1.182 S m⁻¹ · 2.905×10⁻¹⁰ m² s⁻¹ · 1000 mol m⁻³ · 0.325 · 2.201 | [인쇄 · 소환값 ref 23] |
| 공유 | Li 금속 반응속도 (ref 35) | 3.5×10⁻⁸ "F (A m⁻²) (mol m⁻³)" (단위 표기 원문 그대로) | [인쇄] · 단위 해석 [미확인] |
| 맞춤 (Cal30 Rep1) | OCP · D_s · m⁺ | Eq. (3) · 1.607×10⁻¹³ m² s⁻¹ · 2.586×10⁻⁶ A m⁻² (m³ mol⁻¹)^1.5 | [인쇄] |
| 셀별 | β (C/50 용량) | 0.588 (Cal0 두 셀 평균) | [인쇄] |
| 셀별 | R_s (PyBOP) | 16.08 Ω (Cal0 두 셀 평균) | [인쇄] · 면적 저항 [카드 산술 16.08 × 1.327 = 21.3 Ω cm²] · 1C 강하 [카드 산술 3.504 mA × 16.08 Ω = 56 mV] · 10C 강하 [카드 산술 0.56 V] |
| 셀별 (조건 평균) | R_s 정규화 | Cal10 ≈1.09 · Cal20 ≈0.765 · Cal30 ≈0.19 → ≈17.6 · ≈12.3 · ≈3.1 Ω | [판독 Fig. 8 우 · 눈금 0.2 간격 · ±0.01] → [카드 산술 × 16.08] |
| 셀별 (조건 평균) | β 정규화 | ≈0.975 · ≈0.97 · ≈1.00 → ≈0.573 · 0.570 · 0.590 | [판독] → [카드 산술 × 0.588] |
| 유도 | 입자 반응속도 m⁺_ideal 정규화 | ≈1.067 · ≈1.065 · ≈0.863 | [판독 Fig. 8 우] |
| 유도 | 고체 확산 시간 R²/D_s | Cal0 (5.87 µm) 214 s · Cal30 (5.10 µm) 162 s | [카드 산술] — 10C 방전 (≈360 s) 과 같은 자릿수 |
| 유도 | OCP 양 끝 | U(0.0981) ≈ 4.19 V · U(0.9918) ≈ 3.20 V | [카드 산술 Eq. 3] → 화학량 창 9.81–99.18 % 가 전압창 3.2–4.2 V 와 맞는다 |
| 유도 | β 의 뜻 | β = 0.588 이면 Q_C/50(Cal0) ≈ 0.588 × 0.8937 × F φ A L c_theor ≈ 3.09 mAh ≈ 150 mAh g⁻¹ (평균 하중) | [카드 산술] — Fig. 3 의 C/50 점 (≈148–152) 과 맞는다. 'AM 의 41 % 가 닿지 않는다' 는 뜻이 **아니다** (이론 277.8 mAh g⁻¹ 대비 실용 용량 비가 섞인 정규화 상수). |

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

- NMC 고유 전자 전도도 **0.001 S/m** — ref 5 (Y.-H. Chen et al., *J. Electrochem. Soc.* 154(10):A978–A986, 2007) [인쇄 p.9]
- CBD 고유 전도도 **760 S/m** — ref 20 (Kench et al., *Matter* 2024) [인쇄 p.9]
- CBD 내부 다공도 **0.5** — ref 27 수은 다공도 (Maxharraj et al., *Energy Technology* 14(1):e202501273, 2026). 여기에 "arbitrary tortuosity factor of five" 를 더해 CBD 복셀 유효값 = 고유값의 **10 %** 로 잡았다 [인쇄 p.9] · [카드 산술 0.5/5 = 0.1 · 760 × 0.1 = 76 S/m]
- 전해질 물성 함수 — ref 23 (Landesfeind & Gasteiger, *J. Electrochem. Soc.* 166(14):A3079, 2019). ref 23 의 어느 용매계 식을 썼는지는 원문에 없다 [미확인]
- Li 금속 반응속도 — ref 35 (Xu et al., *J. Electrochem. Soc.* 166(14):A3456–A3463, 2019)
- OCP 함수 꼴과 화학량 창 — ref 28 (Mohtat et al., *J. Electrochem. Soc.* 167(11):110561, 2020)
- 보정 셀 R_s = 0 고정 — ref 4 (C.-H. Chen et al., *J. Electrochem. Soc.* 167(8):080534, 2020)
- PyBOP 설계 최적화로 1C 면적 용량 "more than 20%" 향상 (실험 검증 전) — ref 16 (Jackowska et al., *J. Power Sources* 663:238881, 2026) [인쇄 p.3]
- 약한 캘린더링은 저항률을 올리고 강한 압축은 경로를 되살린다 — ref 34 (Westphal et al., *J. Energy Storage* 11:76–85, 2017). 근거 서술은 SI 에 있다 [인쇄 p.16 · SI 미확인]

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 전극 제조 (p.6)
- 고형분을 soft blender 로 먼저 섞고 NMP 를 넣어 "desired solid content" 를 맞췄다. 고형분율 값은 [미확인].
- 고형분 ∼65 g 을 Dispermat CV3-PLUS 로 2 h, 25 ± 1 °C (수냉 용기) 에서 섞었다.
- comma-gap 도포 (PDL-250): 22 µm Al 집전체 · gap 300 µm · 0.3 m/min · 건조 오븐 두 개 (각 1 m · 80 °C, 95 °C).
- 캘린더링: BPN250 · 롤 지름 25 cm · **간극으로 밀도 제어** · 0.54 m/min · 롤 60 °C. Fig. 1 은 "4 different calendaring pressures" 라 적지만 방법은 간극 제어다 (§14). 실제 선하중 · 압력 · 간극 · 통과 횟수는 [미확인].
- **조성 (wt%) 은 [미확인]**. 그래서 질량으로부터 CBD 고체 부피를 계산할 수 없다.

### 4b. 셀 (p.6)
- CR2032 반쪽 전지 · 작업 전극 1.327 cm² · Li 금속 상대 전극 · Celgard 분리막 (등급 [미확인] · 모델은 25 µm · 다공도 0.39 사용).
- 1.0 M LiPF₆ in EC:DMC (1:1 wt.) ≈100 µL (과잉 전해질).
- Ar 글러브박스 (Braun), H₂O · O₂ < 0.1 ppm.
- 조건마다 독립 조립 셀 두 개 (Rep1 · Rep2). "rather than repeated cycles of the same cell" (p.6).

### 4c. 전기화학 시험 (p.6 · Table 1)
- 전류는 정상 170 mA h g⁻¹ × 셀별 활물질 하중으로 정했다.
- 화성: 휴지 → C/50 충전 → C/50 방전 → C/10 충전.
- 측정: C/10 · C/5 · C/2 · 1C · 2C · 5C · 10C 를 **율마다 세 번** 방전한다. 각 방전 뒤 15 min 휴지 → C/10 충전 → 15 min 휴지.
- 전압창 3.2–4.2 V · 주변 298.15 K (Table 1).
- 충전 끝 CV 유지 여부 · 사이클러 기종은 [미확인].
- Fig. 3 은 10C 뒤 'C/10' 회복 묶음 (점 두 개) 을 보이는데, 본문 절차에는 이 단계가 없다.

### 4d. 영상 (p.6–7)
**시편**:
- PFIB 로 집전체 쪽에 "C0" 같은 수백 µm 표식을 새겨 광학과 XCT 양쪽에서 보이게 했다.
- 1015 nm 펨토초 레이저 원형 패터닝으로 지름 1.2 mm 디스크를 잘랐다. 작은 시편이라 기하 배율이 커져 XCT 복셀 610 nm 를 얻었다.

**XCT**:
- 디스크 네 장을 내경 1.5 mm 유리관에 쌓았다. 셀룰로스 마개와 외경 1 mm 둘째 유리관 사이에 고정하고 HeliScan Mk2 에 2 mm collar 로 올렸다.
- 배치는 SI 그림 2 에 있다 [미확인].

**SEM**:
- 디스크를 Cu 테이프와 은 페이스트로 45° 기운 stub 위 모서리에 붙였다 (지름의 ≈1/4 이 밖으로 나오게).
- Al 집전체를 위로 두었다 (식별과 매끄러운 단면을 위해).
- 5 keV · 1.6 nA · BSE (CBS) · 단면은 빔에 수직.

**밀링**:
- 폭 700 µm 단면을 Xe 2.5 µA · 30 keV 로 팠다. 앞 단계 취급에 노출되지 않은 영역에 닿기 위해서다.
- 길이 ≈200 µm 단면에 PFIB kintsugi (ref 8: in situ Pt 증착으로 기공을 채움) 를 적용했다.
- 조건당 kintsugi 단면 5 개를 "spaced far enough apart to avoid overlapping information" 로 모았다.

### 4e. 분할 (p.7–8 · Fig. 2)
**XCT**:
- Fiji 3D Weka 로 AM / (기공+CBD) 2 상 분할. "lack sufficient contrast to distinguish between the CBD and pore phases" (p.7).
- 단순 임계값은 잡음 때문에 "visibly poorer" 였다.
- XCT 는 "approximate three-dimensional active-material scaffold" 로만 쓴다 (p.8).

**SEM**:
- SAMBA Segment (웹 앱 · 성긴 사람 표지) 로 3 상 분할. 분할 전 대비 정규화를 했다.
- 조건마다 분류기 하나를 썼다. 여러 영상의 잘린 영역을 이어 붙인 '훈련 영상 하나' 에 표지를 달고, 그 분류기를 그 조건의 모든 영상에 적용했다.
- 단순 임계값은 "the same greyscale intensity value can correspond to all three different phases" 라서 실패했다 (p.8).

### 4f. 대표성 (p.8)
- ImageRep (ref 9) 으로 **AM 상만** 분석했다 (두 영상 모두에서 가장 확실히 분할되는 상이라서).
- 생성 부피에도 배치 모드로 적용했다. 50 개면 AM 분율의 상대 95 % CI 반폭이 3 % 아래로 내려간다.
- τ · σ 같은 수송량은 ImageRep 을 쓰지 않았다. 50 개 앙상블 평균을 보고하고, 평균의 표준오차로 수렴을 봤다.
- **표준오차 수치는 본문 · Table 2 어디에도 없다** [미확인].

### 4g. 데이터 융합 (p.8–9 · Fig. 5)
- 방법은 ref 10 (Dahari 2023, GAN) 을 따른다. 조건마다 모델을 따로 학습했다.
- XCT 가 장거리 배열 (AM 골격) 을, SEM 이 고해상도 3 상 형상 (기공 · CBD) 을 준다.
- 생성기 · 판별기 구조, 손실, 학습 화소 창, 학습 시간은 [미확인].

### 4h. 지표 추출 (p.9–10)
**공통**: TauFactor 2 (ref 19) 를 썼다. 메모리 제약으로 큰 재구성 하나 대신 변 424 복셀 입방체 50 개를 조건마다 분석했다 (p.9).

**표면적**:
- 경사 기반 방법 (ref 11) 을 썼다. "simple voxel face-counting approaches … substantially overestimate surface area" (p.9).
- Eq. (1): a_s = (A_AM–pore + 0.5 A_AM–CBD)/V.

**전자 전도도**:
- TauFactor 2 다상 풀이를 썼다. 기공 = 절연, NMC 0.001 S/m, CBD 760 S/m 의 10 %.
- "The same intrinsic phase conductivities were used for all calendering conditions, so changes in the calculated effective conductivity arise only from differences in the reconstructed geometry." (p.9).

**이온 (tortuosity)**:
- TauFactor 2 다상 풀이로 액상의 tortuosity factor 를 구했다. CBD 는 기공 이온 전도도의 10 % 로 두었다 (p.10).
- Bruggeman 은 쓰지 않았다 (Tjaden ref 33 비판).
- 풀이 방향 · 경계 조건 · τ 정의에 쓴 ε 는 [미확인].

**입자**:
- XCT: SNOW 기반 유역 분할 (ref 14). 부피 등가 반경을 부피 가중하고 구형도를 구했다.
- SEM: 2D SNOW. 면적 등가 반경을 면적 가중하고 원형도 4πA/P² 를 구했다.
- 경계에 닿는 영역은 버렸다.
- XCT 부피 가중 반경을 DFN 특성 반경으로 썼다.
- Saltykov 입체 보정은 민감도용으로만 SI 그림 3 에 있다 [미확인]. "the materials were observed to be quite irregular" (p.10).

### 4i. DFN (p.9–12)
- **모델**: PyBaMM v26.4.3 의 NMC–Li 반쪽 전지 DFN (ref 16 · 26) 이다.
- **매개변수 네 부류**: 미세구조 (조건별) · 실험 · 공유 (고정) · 맞춤.
- **보정 · 전이**:
  - ① Cal30 Rep1 에서 D_s 와 m⁺ 를 맞춘다. R_s = 0 으로 고정한다 ("to avoid an underdetermined split between series and charge-transfer losses", p.9).
  - ② 나머지 7 셀은 D_s 와 m⁺ 를 고정하고 R_s 만 맞춘다.
  - ③ β 는 셀별 C/50 방전량에서 c_s^max = β c_s^theor 로 정한다.
- **표면적 보정**:
  - 이상적 구는 a_s^ideal = 3φ_AM/R (Eq. 2) 이다.
  - 모델 반응속도를 m⁺_ideal = a_s m⁺ R / (3φ_AM) 로 바꿔, 영상 a_s 를 넣되 기준 반응속도는 하나로 둔다 (p.10).
- **OCP** Eq. (3): U(x) = 4.3365 − 1.6563x + 1.6327x² − 2.0846x³ + 3.4979x⁴ − 2.1703x⁵ − 0.5623×10⁻⁴ exp(109.843x − 100.163).
  - Cal30 Rep1 C/50 방전에 맞췄고 휴지 구간은 뺐다.
  - 화학량 범위 9.81–99.18 % 는 ref 28 에서 유도했고, C/50 용량 3.108 mA h 에 대응한다.
- **비용 함수**: 8 율 (C/50 · C/10 · C/5 · C/2 · 1C · 2C · 5C · 10C) + 다음 휴지의 첫 전압 점. 율마다 시간 간격 가중 평균 절대 오차를 내고 8 로 나눈다 (Eq. 4–5).
  - [카드 산술] Eq. 5 의 가중치 합 = 1 + N_r 이라 가중 평균이 제대로 정규화되어 있다.
- **미상**: 율마다 세 번 방전 중 어느 것을 맞췄는지, 최적화 알고리즘 (PyBOP 은 경사 하강 · 입자 군집 · Monte Carlo 등을 지원한다고만 함, p.3), 이산화 격자 수는 [미확인].

### 4j. 3D 다물리 (p.9 · p.23)
- ARTISTIC project 의 INNOV 메싱 도구 (ref 7) 로 융합 재구성을 풀었다. 조건당 ≈28 µm 부피 하나다.
- 목적은 접촉 저항에 대한 캘린더링 영향이다. "the volumes investigated were not representative and so the results should be treated as indicative" (p.9).
- 설정 · 수치는 SI 에 있다 [미확인].

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 율 특성 — 비단조 (`Fig. 3` · p.12–13)

판독 방법: 축 눈금 두 개 사이를 화소로 보간했다. 왼쪽 ±1.5 mAh g⁻¹ · 가운데 ±0.01 · 오른쪽 ±3 mAh cm⁻³.

**왼쪽 패널 (비방전 용량, mAh g_NMC⁻¹, 셀별 · 율당 3 점)**

| 율 | 90Cal30 R1 / R2 | 90Cal20 R1 / R2 | 90NC (=Cal0) R1 / R2 | 90Cal10 R1 / R2 |
|---|---|---|---|---|
| C/50 (첫 점) | ≈152 / ≈150 | ≈148–150 | ≈150 | ≈150 |
| C/10 | ≈145–147 | ≈142–144 | ≈143–145 | ≈143–145 |
| 1C | ≈132–134 | ≈128–130 | ≈130–131 | ≈128–130 |
| 2C | ≈125–126 | ≈121–124 | ≈121–124 | ≈118–119 (두 셀 모두 최저) |
| 5C | ≈98–99 / ≈72–78 | ≈72–75 / ≈88–92 | ≈69–72 / ≈60–61 | ≈65–67 / ≈57–59 |
| 10C | ≈38–39 / ≈15–16 | ≈4–5 / ≈16–17 | ≈2–3 / ≈1 | ≈0–1 / ≈0–1 |
| 회복 C/10 | ≈146–147 | ≈142–144 | ≈143–145 | ≈143–145 |

- **반복 셀 차가 조건 차만큼 크다.** Cal30 R1 과 R2 의 차는 10C 에서 ≈23 mAh g⁻¹, 5C 에서 ≈22–26 mAh g⁻¹ 이다.
- 5C 에서 Cal20 R2 (≈90) 가 Cal30 R2 (≈75) 보다 높다. 조건 순서가 셀마다 같지 않다.
- 저자도 이 점을 인정한다: "For some quantities, the difference between repeats is comparable to the difference between neighbouring calendering conditions." (p.22).

**가운데 패널 (C/50 로 정규화한 두 셀 평균)**: C/50 = 1.0 · C/10 ≈0.96 · C/5 ≈0.94 · C/2 ≈0.905 · 1C ≈0.87 (네 조건 겹침). 2C 부터 갈라진다:

| 율 | Cal0 | Cal10 | Cal20 | Cal30 |
|---|---|---|---|---|
| 2C | ≈0.82 | ≈0.79 | ≈0.82 | ≈0.82 |
| 5C | ≈0.43–0.45 | ≈0.41 | ≈0.54–0.56 | ≈0.56–0.585 |
| 10C | ≈0.02 | ≈0.01 | ≈0.07 | ≈0.18 |

**오른쪽 패널 (체적 용량 mAh cm⁻³ · SEM 두께 기준)**:

| 율 | Cal0 | Cal10 | Cal20 | Cal30 |
|---|---|---|---|---|
| C/50 | ≈258 | ≈271 | ≈299 | ≈385 |
| C/10 | ≈247 | ≈260 | ≈288 | ≈370 |
| 1C | ≈225 | ≈235 | ≈258 | ≈336 |
| 2C | ≈212 | ≈215 | ≈245 | ≈317 |
| 5C | ≈111–116 | ≈110–114 | ≈161–166 | ≈217–225 |
| 10C | ≈5 | ≈2 | ≈22 | ≈68 |

체적 순서는 모든 율에서 Cal30 > Cal20 > Cal10 ≳ Cal0 이다. 다만 5C · 10C 에서는 Cal10 ≈ Cal0 이다.

**원문 서술 (관측)**: "The normalised capacities are similar across conditions up to 1C. From 2C onwards, both Cal10 cells exhibit lower capacities than the other conditions; at 5C and 10C, Cal10 also performs slightly worse than the uncalendered electrodes. In contrast, Cal20 and Cal30 retain higher capacities at high rates, with Cal30 showing the highest capacity retention." (p.12). 판독과 맞는다. 다만 'Cal10 < Cal0' 은 평균에서만 성립하고 셀 하나씩 보면 겹친다 (Cal10 R1 ≈65–67 > NC R2 ≈60–61, 5C).

**저자 해석**: "These observations challenge a simple picture in which increasing compaction consistently improves rate capability until the point at which ionic transport becomes limiting." (p.13).

### 5.2 대표성 (`Fig. 4` · p.12–15)

- **XCT**: 반폭 0.8–1.4 % 라 "statistically representative" 다. 다만 "the absolute phase fraction remains affected by segmentation uncertainty" (p.12).
- **(a)** ImageRep 예측 분포의 봉우리 밀도는 ≈43 · ≈46.5 · ≈51.5 · ≈60 이고, 중심은 0.377 · 0.410 · 0.450 · 0.563 이다 [판독 · 눈금 10 간격 · ±1]. CI 반폭으로부터 가우스 봉우리를 계산하면 43.4 · 46.5 · 51.4 · 60.1 이 나와 그림과 맞는다 [카드 산술 1/(σ√2π) · σ = 반폭/1.96]. Cal0 과 Cal10 꼬리가 0.39–0.40 에서 조금 겹친다.
- **(b)** 단일 영상의 반폭은 ≈12.1 · ≈7.4 · ≈7.15 · ≈5.3 % [판독] 로 모두 5 % 목표 위다. 최종 묶음은 4.82 · 4.10 · 3.38 · 2.32 % [인쇄 p.13] 로 모두 목표 아래다.
- **(c0)** 영상 높이 ≈85 · ≈80 · ≈73 · ≈59 µm [판독 · 눈금 20 µm · ±1] 는 1300 · 1224 · 1124 · 900 화소 × 65.2 nm 와 맞는다.
- **(c1)** CLS ≈4.6 · ≈4.05 · ≈3.47 · ≈3.0 µm [판독].
- **(c2)** Area/CLS² ≈2660 · 3390 · 4110 · 5560 [판독].
- **해석**: 저자는 "the characteristic length scale decreases from 70.3 to 46.0 pixels, suggesting that long-range structural correlations become shorter as particles are brought closer together during calendering. This reduction in correlation length outweighs the reduction in image size." (p.13) 라고 해석한다. 이것은 **추론**이다. CLS 는 상분율 분산 모형의 맞춤 매개변수이고, '입자가 가까워짐' 은 직접 잰 것이 아니다.
- 저자는 "This suggests that the measured values provide accurate estimates of the true material phase fractions within the reported confidence bounds." (p.15) 라고도 쓴다. 그러나 ImageRep 은 **표본 크기 불확도만** 다룬다. 분할 불확도 (조건별 분류기) 는 이 구간 밖이다 (§10).

### 5.3 데이터 융합 재구성 (`Fig. 5` · p.15–16)

- **그림 구성**: 위 줄은 입력 (왼쪽: 고해상 SEM 하위 영역 · 오른쪽: SEM + 저해상 XCT 단면, 계단 화소가 보인다), 아래 줄은 3D 출력의 단면이다. 노란 사각형은 "local training window size" 로, 출력 폭의 ≈1/15 정도다 [판독 · 정성 · 물리 크기 미확인].
- **보이는 것 (정성)**: SliceGAN 출력은 AM 덩어리가 이어 붙어 커다란 비정형 덩어리가 된다. 융합 출력은 둥근 입자 윤곽이 XCT 배열을 따라 또렷이 떨어져 있다.
- **저자 주장**: SliceGAN 은 "generates realistic local SEM-like texture, but has no information about the larger-scale particle arrangement or long-range spatial correlations beyond that window" (p.16).
- SI 그림 1 은 생성 부피가 SEM 의 상분율 추세 (기공 ↓ · AM ↑ · CBD 는 "more moderately" ↑) 를 재현한다고 한다 [미확인 · SI]. Fig. 6 의 생성 부피 앙상블 평균 AM 은 ≈0.36 · 0.39 · 0.43 · 0.56 [판독] 으로, SEM (0.377 · 0.409 · 0.450 · 0.562) 보다 Cal0–Cal20 에서 ≈0.02 낮다.
- 정량 비교 (SliceGAN 대 융합의 τ · σ 차) 는 본문에 없다. 우월성 주장은 **정성 그림 하나**에 기댄다.

### 5.4 두께 · 접근 가능 표면적 (`Fig. 6a` · p.16–17)

**두께**: SEM 90.9 · 85.0 · 77.7 · 61.2 µm, XCT 91.45 · 86.18 · 78.95 · 61.95 µm (§3a).

**a_s**:
- 본문은 "from approximately 0.9 µm⁻¹ for Cal0 to 2 µm⁻¹ for Cal30, as shown in Figure 6" (p.15) 라고 한다.
- 그러나 **Fig. 6a 의 세로축은 0.4–1.1 µm⁻¹** 이고, 앙상블 평균은 Cal0 ≈0.60 · Cal10 ≈0.745 · Cal20 ≈0.855 · Cal30 ≈0.895 다 [판독 · 눈금 0.2 간격 · ±0.01] (§14 ①).

**점선 기준선** (Cal0 등가 반경으로 a_s = 3φ/R):
- (0.237, 0.40) 에서 (0.683, 1.145) 를 지나고 기울기는 ≈1.67 µm⁻¹ 다 [판독].
- 평균점 위치 (x 판독 0.360 · 0.392 · 0.433 · 0.560):
  - Cal0 = 선 위 (구성상).
  - Cal10 = 선보다 ≈+0.08 위.
  - Cal20 = ≈+0.13 위.
  - **Cal30 = 선 위가 아니라 ≈0.05 아래** [판독 · 화소 거리 · ±0.02].
- ⇒ 캡션 "The measured increase in a_s exceeds this phase-fraction-only baseline" 은 이 그림에서 **Cal10 · Cal20 에만** 맞는다.

**흩어짐 (개별 28 µm 입방체)** [판독]:
- Cal0: x 0.24–0.61, y 0.43–0.70
- Cal10: x 0.28–0.58, y 0.55–0.84
- Cal20: x 0.30–0.60, y 0.64–0.99
- Cal30: x 0.50–0.68, y 0.76–1.00
- 입방체마다 AM 분율이 ±0.1–0.2 흔들린다. 개별 입방체가 대표성이 없다는 원문 서술 (p.8) 이 그림으로 보인다.

**등가 반경**: "ranging from approximately 1.25 µm for Cal0 to 0.85 µm for Cal30" (p.17). Table 2 묶음으로 [카드 산술] 1.28 · 0.95 · 0.76 · 0.86 µm 이라 Cal20 이 최소다. 저자는 유역 반경 (5–6 µm) 과 직접 비교하지 말라고 한다 — 유역 분할은 평활 · 봉우리 억제 · 최소 크기 거름이 필요하기 때문이다 (p.17).

**저자 해석 (인과 낮음)**: "Possible contributions captured in the microstructure include particle cracking and deviations from spherical particle geometry introduced during calendering." (p.17).

### 5.5 전자 전도도 (`Fig. 6b` · p.16–17)

- **본문 (p.16)**: "increased from 6.60 S m⁻¹ for Cal0 to 8.30 S m⁻¹, 19.87 S m⁻¹, and 27.06 S m⁻¹".
- **Fig. 6b 앙상블 평균**: ≈4.2 · ≈7.3 · ≈16.6 · ≈28.4 S m⁻¹ [판독 · 눈금 10 간격 · ±0.5]. Table 1 Cal0 4.6008 과 가깝다 (§14 ①).
- **개별 입방체 흩어짐** [판독]:
  - Cal0: ≈0.5–9 S/m
  - Cal10: ≈1–18 S/m
  - Cal20: ≈1–55 S/m (x ≈0.30 에 50–55 두 점)
  - Cal30: ≈2–66 S/m. 입방체 AM 분율이 낮을수록 (x ≈0.48–0.52) σ 가 높다 (47–66). 분율이 높으면 (x ≈0.60–0.68) 2–15 다 → **조건 안에서 AM 분율과 음의 상관**이 있다. 입방체의 국소 CBD 양이 σ 를 정한다는 뜻으로 읽힌다 (판독 기반 해석).
- **절대값의 성격**: "The absolute conductivity values also depend strongly on the intrinsic conductivity assigned to the CBD." (p.16). 접촉 저항은 이미지로 해상되지 않는다. 그래서 σ_eff 는 "geometry-informed descriptor of the reconstructed solid network rather than a direct measurement of all electronic losses" (p.17) 다.
- **Cal10 과의 관계**: Cal10 에서 σ_eff 는 **오른다** (Fig. 8 좌 ≈1.69 배 [판독]). 영상 지표만으로는 Cal10 의 성능 저하가 나오지 않는다.

### 5.6 전해질 tortuosity (p.17 · Table 2) — 기하 vs 수송

- **값**: 1.67 → 1.91 → 2.22 → 2.73 (Table 2 · p.17). Table 1 의 Cal0 = 1.7011 이다.
- **성격**: TauFactor 다상 정상 확산 풀이에서 나온 **수송 tortuosity factor** 다. 아래-해상도 CBD 나노기공 수송을 기공의 10 % 로 포함한다. "The absolute values therefore depend partly on this assumed sub-resolution contribution, but the monotonic increase is primarily driven by the reconstructed 3D pore geometry." (p.17).
- **Bruggeman 대비** [카드 산술 τ_B = ε^(−0.5), 즉 b = 1.5 에 해당]:

| | Cal0 | Cal10 | Cal20 | Cal30 |
|---|---|---|---|---|
| ε = 기공 + 0.5 CBD | 0.5495 | 0.4925 | 0.4395 | 0.3095 |
| τ_B | 1.349 | 1.425 | 1.508 | 1.798 |
| 영상 τ / τ_B | 1.24 | 1.34 | 1.47 | 1.52 |
| (ε = 기공만 쓸 때 τ_B) | 1.449 | 1.593 | 1.743 | 2.350 |

  압축할수록 Bruggeman 과의 차가 24 % → 52 % 로 커진다. 다만 TauFactor τ 정의에 쓴 ε 가 원문에 없어 어느 행과 비교해야 하는지 [미확인] 이다.
- **유효 수송** [카드 산술 · DFN 이 ε/τ 를 썼다고 가정 — 원문에 사상 방식 없음]:
  - ε/τ = 0.329 · 0.258 · 0.198 · 0.113 (Cal0 → Cal30, −66 %)
  - κ_eff = 1.182 × ε/τ ≈ 0.389 · 0.305 · 0.234 · 0.134 S/m
  - MacMullin τ/ε = 3.04 · 3.88 · 5.05 · 8.82
- **두께 확산 시간** [카드 산술] L²/(D_e ε/τ) = 86 · 96 · 105 · 114 s. 두께가 줄어 (L² ×0.453) τ 증가 (ε/τ ×0.345) 를 상당 부분 상쇄해 +32 % 에 그친다. 저자의 "no clear transition to electrolyte-transport-limited behaviour" (p.22) 와 맞는 산술이다.
- **분리막**: "Separator Bruggeman exponent 1.5 (i.e. τ_sep ≈ 4.1)" 이다. 0.39^−1.5 = 4.11 은 MacMullin 수이고, tortuosity factor 로는 0.39^−0.5 = 1.60 이다 [카드 산술]. **같은 표 안에서 τ 의 정의가 섞여 있다** (§14 ⑧).
- **미상**: 풀이 방향 (두께 방향 / 면 방향 / 평균), 입방체 경계 조건, 입방체를 두께 어디에서 뽑았는지 [미확인].

### 5.7 입자 크기 · 모양 (`Fig. 7` · p.17–18)

**(a) XCT 부피 가중 등가 반경 히스토그램** (세로축 눈금 없음 = 상대 빈도) [판독 · 막대 간격 ≈0.75 µm · ±0.3 µm]:
- 범위 ≈1.5–15 µm, 최빈 ≈4–5 µm.
- **Cal0 (파랑) 만 12–15 µm 꼬리 막대**가 있다. Cal30 (빨강 가는 막대) 은 ≈11 µm 위가 거의 없다.
- 평균 R̄_vol = 5.92 · 5.55 · 5.36 · 5.09 µm [인쇄 범례].

**(b) 구형도**:
- 범위 ≈0.72–1.0, Cal0 · Cal10 최빈 ≈0.92, Cal20 · Cal30 최빈 ≈0.87 [판독 ±0.02].
- 1.0 바로 위에 아주 낮은 주황 막대가 보인다 [판독 · 확대 없음]. 연속체에서 구형도 > 1 은 불가능하므로, 보이는 대로라면 복셀 이산화 인공물이다.
- 평균 0.90 · 0.90 · 0.86 · 0.86 [인쇄].

**(c) SEM 2D 등가 반경**:
- 범위 0–12 µm, **최빈 ≈0.9 µm** (작은 조각이 매우 많다) [판독].
- Cal0 는 6–7 µm 와 ≈11.6 µm 막대가 더 높다.
- 평균 3.75 · 3.67 · 3.26 · 3.34 µm [인쇄]. Cal30 > Cal20 이라 단조가 아니다.

**(d) 원형도**:
- 범위 0.2–1.0, Cal0 최빈 ≈0.6 (막대가 가장 높고 0.65–0.72 도 높음), Cal10–30 최빈 ≈0.5–0.55 [판독].
- 평균 0.60 · 0.53 · 0.52 · 0.49 [인쇄].

**(e)**: Cal30 SEM 분할과 SNOW 표지 영역을 한 장에 이어 보인다 (축척 10 µm). 큰 둥근 입자 사이에 수 µm 이하 조각이 많다.

**저자 해석**: "Both analyses indicate a decrease in equivalent particle size and a reduction in particle sphericity with calendering. This is consistent with particle cracking during compression. The interpretation remains cautious because watershed partitioning, segmentation, particle contacts, and two-dimensional sectioning can also affect the distributions." (p.18). 균열은 **관측이 아니라 '부합'** 이다.

### 5.8 지표 신뢰 위계 · Table 2 (p.18–19)

**위계** (p.18): ① 두께 · 상분율 = "most directly measured" → ② a_s · τ = "intermediate" → ③ σ_eff = "less directly constrained by the images". "descriptors with different levels of uncertainty should not be interpreted as equally direct measurements of the electrode." (p.18).

**Table 2** 는 §3c 에 정리했다. 질량 · 부피 보존 대조 [카드 산술 · φ × L = 면적당 등가 두께]:

| 상 | Cal0 | Cal10 | Cal20 | Cal30 | 판정 |
|---|---|---|---|---|---|
| AM (µm) | 34.27 | 34.77 | 34.97 | 34.39 | 보존 (±1 %) |
| CBD (µm) | 13.36 | 16.75 | 17.17 | 15.73 | **비보존 (+25 % → +18 %)** |
| 기공 (µm) | 43.27 | 33.49 | 25.56 | 11.08 | 압축분 |
| CBD/AM 부피비 | 0.39 | 0.48 | 0.49 | 0.46 | 상승 |

- 조성이 같은데 CBD 상 부피 (내부 나노기공 포함) 가 면적당 늘었다.
- 이것은 CBD 압축이라는 저자 해석 ("consistent with compression of the binder-containing, internally nanoporous CBD", p.16) 과 방향이 맞지 않는다. 조건별 분류기의 분할 기준 차이도 한 가지 가능한 원인이다 (우리 추론).
- 상대 증가로 보면 CBD 는 ×1.75, AM 은 ×1.49 다. "more moderately than the active-material fraction" 은 절대 증분 (0.110 vs 0.185) 으로만 성립한다 (§14 ⑥).

### 5.9 미세구조 · 맞춤 매개변수 추세 (`Fig. 8` · p.19–20)

판독 방법: 눈금 1 간격 (좌) 과 0.2 간격 (우) 사이를 보간했다. ±0.03 (좌) · ±0.01 (우).

**좌 (Cal0 = 1, x = 두께 감소 0.0 · 6.5 · 14.5 · 32.7 %)**:

| 계열 | 6.5 | 14.5 | 32.7 | Table 2 로 계산한 비 [카드 산술] |
|---|---|---|---|---|
| AM 부피 분율 | ≈1.09 | ≈1.19 | ≈1.46 | 1.085 · 1.194 · 1.491 ✓ |
| 다공도 | ≈0.91 | ≈0.80 | ≈0.57 | 0.896 · 0.800 · 0.563 ✓ (ε = 기공 + 0.5 CBD) |
| 전해질 tortuosity | ≈1.20 | ≈1.24 | ≈1.53 | 1.144 · 1.329 · 1.635 ✗ (표지 겹침 · 확신 낮음) |
| 전극 전도도 | ≈1.69 | ≈3.64 | ≈6.16 | 1.258 · 3.011 · 4.100 ✗ / Table 1 기준 (÷4.6008) 1.80 · 4.32 · 5.88 △ / Fig. 6b 평균과 ✓ |
| 입자 반경 | ≈0.95 | ≈0.91 | ≈0.875 | 0.939 · 0.898 · 0.869 ✓ |
| 표면적 밀도 | ≈1.24 | ≈1.42 | ≈1.50 | 1.457 · 2.006 · 2.210 ✗ / Fig. 6a 평균 비 1.24 · 1.425 · 1.49 ✓ |

**우 (Cal0 = 1)**:
- 접근 가능 분율 ≈0.975 · 0.97 · 1.00
- 입자 반응속도 ≈1.067 · 1.065 · 0.863
- 직렬 저항 ≈1.09 · 0.765 · 0.19

**반응속도 비로 입력 묶음 가리기** [카드 산술 m⁺_ideal ∝ a_s R / φ_AM]:
- Table 2 의 a_s 를 쓰면 1.26 · 1.51 · 1.29 → Fig. 8 우와 **맞지 않는다**.
- Fig. 6a 평균 비 (1.242 · 1.425 · 1.492) 를 쓰면 1.075 · 1.072 · 0.870 → **맞는다**.
- ⇒ DFN 이 쓴 표면적은 Table 2 가 아니라 Fig. 6 묶음으로 보인다 (추론).

**저자 서술 (관측 · 해석 구분)**:
- 관측: "The active-material fraction increases while the electrode thickness decreases such that these effects largely compensate" (p.18).
- 해석 (인과 부정): "the large relative conductivity increase should not be interpreted as the dominant cause of the performance improvement, because the voltage-component decomposition indicates that the corresponding solid-phase ohmic loss remains small" (p.19–20).
- 해석 (가설): "This non-monotonic response may reflect blockage at the top surface and disruption of existing electronic conduction pathways during mild calendering, followed by improved connectivity and reduced contact resistance at greater compaction. However, the rate-capability data and fitted resistance values do not uniquely establish this mechanism" (p.20).

**우리 읽기**:
- 영상에서 나온 여섯 계열은 **모두 단조**다. Cal10 이 6.5 % 에서 두드러지는 것은 **맞춘 R_s 하나 (≈1.09)** 뿐이다. 비단조 설명의 짐은 전부 R_s 가 진다.
- Cal30 평균 R_s 0.19 에는 Rep1 의 고정값 0 이 들어 있다 ("Cell-specific quantities are averaged over two repeat cells", Fig. 8 캡션). [카드 산술] Cal30 Rep2 ≈ 2 × 3.06 ≈ 6.1 Ω 으로 추정된다 (평균에 0 이 포함됐다는 가정).
- 반응속도는 Cal30 에서 가장 낮다 (0.863). 그런데 Cal30 이 가장 좋다 → 표면적 증가로 개선을 설명하는 경로는 이 모델 안에서 작동하지 않는다.

### 5.10 모델–실험 비교 (`Fig. 9` · `Fig. 10` · p.20–21)

**Fig. 9 — 패널 표지**: 왼쪽 'Cal30 Rep1', 오른쪽 'Cal0 Rep1'. 실선 = 실험, 점선 = DFN. 아래 패널은 절대 오차다. 가중 오차는 왼쪽 **18.4 mV**, 오른쪽 **27.2 mV** [인쇄 그림 안 글자].

판독 방법: 눈금 0.5 mAh · 0.2 V 사이 보간 · ±0.02 mAh · ±0.02 V.

| 율 | 왼쪽: 실험 끝 용량 (mAh) · 끝 무렵 최대 오차 (V) | 오른쪽: 실험 끝 용량 · 최대 오차 |
|---|---|---|
| 0.02C | ≈3.09 · ≈0.07 | ≈3.10 · ≈0.05 |
| 0.1C | ≈2.96 · ≈0.41 | ≈2.98 · ≈0.41 |
| 0.2C | ≈2.89 · ≈0.41 | ≈2.91 · ≈0.41 |
| 0.5C | ≈2.78 · ≈0.41 | ≈2.82 · ≈0.44 |
| 1C | ≈2.70 · ≈0.35 | ≈2.69 · ≈0.41 |
| 2C | ≈2.55 · ≈0.27 | ≈2.54 · ≈0.39 |
| 5C | ≈1.49 · ≈0.08 | ≈2.01 · ≈0.29 |
| 10C | ≈0.09 (시작 직후 ≈3.3 V 로 떨어짐) · — | ≈0.80 · ≈0.23 |

**관측**:
- 모델 점선은 실험 실선이 3.2 V 로 수직 낙하하는 지점에서 아직 ≈3.3–3.56 V 다. 1C 모델 끝 ≈3.55 V, 5C 왼쪽 ≈3.28 · 오른쪽 ≈3.48 V [판독].
- 오차는 방전 대부분에서 수 mV–수십 mV 이고, **끝 무렵에 0.25–0.44 V 로 치솟는다**.
- 원문: "consistently underestimates the onset of the abrupt voltage drop observed experimentally near the end of discharge. Allowing additional electrochemical parameters to vary did not resolve this discrepancy" (p.20).
- 저자 가설: 단일 입자 크기 → 다입자 DFN (Kirk et al., ref 21) 을 제안한다.

**⚠ 표지 어긋남 의심 (§14 ③)** — 끝 용량을 Fig. 3 의 R1 값과 대조했다 [카드 산술 · 평균 하중 20.61 mg 가정]:
- 왼쪽 'Cal30 Rep1' 의 5C ≈1.49 mAh (≈72 mAh g⁻¹) · 10C ≈0.09 mAh (≈4 mAh g⁻¹) 는 Fig. 3 의 **90NC_R1** (≈69–72 · ≈2–3) 과 맞는다.
- 오른쪽 'Cal0 Rep1' 의 ≈2.01 mAh (≈98) · ≈0.80 mAh (≈39) 는 **90Cal30_R1** (≈98–99 · ≈38–39) 과 맞는다.
- 10C 첫 전압 강하도 왼쪽 ≈0.9 V, 오른쪽 ≈0.2 V 다. R_s = 0 인 보정 셀이 오른쪽일 때 자연스럽다.

**Fig. 10 — 1C 방전과 휴지의 전압 성분 분해** (판독: 눈금 0.2 V · 0.2 h 보간 · ±0.01 V · ±0.01 h):

| | 왼쪽 'Cal30 Rep1' | 오른쪽 'Cal0 Rep1' |
|---|---|---|
| 시작 전압 | ≈4.13 V | ≈4.07 V |
| 0.4 h 전압 | ≈3.76 V | ≈3.71 V |
| 0.4 h 총 과전압 (OCP 띠 위 끝 − 전압) | ≈0.055 V | ≈0.10 V |
| 0.8 h 전압 | ≈3.58 V | ≈3.52 V |
| 3.2 V 도달 | ≈0.863 h | ≈0.859 h |
| 휴지 전압 | ≈3.42 V | ≈3.47 V |
| 'Series resistance' (파랑) 띠 | 보이지 않음 (R_s = 0 과 맞음) | ≈0.056 V |
| 가장 두꺼운 나머지 띠 | 'Electrode reaction overpotential' (갈색) ≈0.03–0.04 V · 'Electrolyte concentration' (분홍) ≈0.01–0.02 V | 같음 |
| 'Ohmic electrode overpotential' (하늘색) | 띠가 보이지 않을 만큼 얇음 | 같음 |

- 오른쪽 파랑 띠 ≈0.056 V 는 [카드 산술] 3.504 mA × 16.08 Ω = 56 mV 와 맞는다.
- 저자: "Figure 10 shows that the solid-phase ohmic contribution is small relative to the larger kinetic and concentration-related voltage losses." (p.19).
- [카드 산술 · 우리 확인] 두께 방향 전자 저항 L/(σ A) 는 Cal0 6.60 S/m 로 0.10 Ω, 4.60 S/m 로 0.15 Ω 이다. 이온 저항 L/(κ_eff A) 는 Cal0 1.76 Ω, Cal30 3.44 Ω 이다. 둘 다 R_s 16 Ω 보다 한두 자릿수 작다 → **R_s 의 정체는 영상 지표 밖**에 있다.

**식별성 (저자)**: "In the approximately linear regime of Butler–Volmer kinetics, charge-transfer overpotential can also behave as an effective resistance. The two contributions can therefore compensate for one another" (p.19).

**결과 문장**: "The most pronounced change therefore occurs between Cal10 and Cal20 rather than as a smooth, equal improvement at every calendering step." (p.20).

### 5.11 해석과 한계 (§3.7 · p.21–22) — 저자 스스로의 비판

- **R_s 의 정체**: 뭉친 항이다. "unresolved electronic contacts, local particle connectivity, wetting, electrolyte access, and other heterogeneities" 를 흡수할 수 있다.
- **민감도 · 귀무 시험 없음**: "One important limitation is that the microstructural inputs were not subjected to a full electrochemical sensitivity analysis." 저자는 미세구조를 모든 조건에 같게 고정하고 R_s 만 맞춰 보는 시험을 제안한다.
- **SEM 추가 촬영 효과 미검증**: 단일 영상만 썼을 때의 하류 영향을 시험하지 않았다.
- **율 제한 영역 미도달**: "The experiments may also not reach a regime in which the measured microstructure strongly controls the voltage response." 기공망 붕괴까지 가는 계열 (ref 20 · 31) 이 더 강한 시험이다.
- **반복 수**: 조건당 셀 2 개.
- **독립 측정 부재**: EIS · 집전체 접촉 저항을 따로 재면 식별성이 오른다. "Without such measurements, the fitted resistance is best interpreted as an effective fast-resistance term." (p.22).
- **표면적**: 가장 불확실한 지표 중 하나다. 그런데도 "the observed increase in accessible surface area with calendering is robust to the choice of surface-area calculation method" (p.22) 라고 하는데, 다른 추정기의 결과는 본문에 없다 [미확인].
- **값의 층위**: "measured, derived, and fitted quantities" 를 구분하고 R_s 는 "least directly tied to one physical feature" (p.23) 다.

### 5.12 3D 다물리 (§3.8 · p.23)

- 조건당 ≈28 µm 부피 하나다. "(i.e., less than one third of the electrode thickness)" 라고 하는데, Cal30 (61.2 µm) 에서는 46 % 다 [카드 산술 · §14 ⑦].
- 정성 결과: "increased calendering was associated with lower calculated interfacial resistance, improved electronic connectivity, and greater recovered discharge capacity" · "do not reproduce the experimental deterioration at Cal10".
- 집전체 계면을 생성 부피의 임의 평면으로 둔 문제도 저자가 인정한다.
- 수치는 SI [미확인].

### 5.13 결론 (§4 · p.23–24)

- "Calendering improved reconstructed electronic connectivity while increasing electrolyte tortuosity."
- "Lower fitted resistance after sufficient compaction was consistent with the improved high-rate performance of Cal20 and Cal30 (algining with the indicative results of the 3D resolve simulations)."
- Cal10 에 대해서는 "suggestive of more complex interactions, such as blockage of the top surface, that warrant further investigation."
- 기여: "a rigorous, open-source foundation for image-informed battery modelling". 그러나 논문 코드는 아직 공개 전이다 (p.24).

---

## 6. 기전 종합 — **측정한 것 · 계산한 것 · 맞춘 것 · 추론한 것**

| 주장 | 층위 | 근거 · 원문 낱말 |
|---|---|---|
| 두께 ↓ (90.9 → 61.2 µm) | 측정 | SEM · XCT 일치 < 1.3 µm (p.16) |
| φ_AM ↑ 단조 (0.377 → 0.562) | 측정 + 통계 | SEM 분할 · ImageRep · P = 0.995 (p.14) |
| 기공 ↓ · CBD 분율 ↑ | 측정 (분할 의존) | Table 2 · CBD 면적당 부피는 비보존 [카드 산술 §5.8] |
| AM 면적당 부피 보존 | 측정 → 산술 | 34.3–35.0 µm [카드 산술] · "largely compensate" (p.18) |
| τ ↑ (1.67 → 2.73) | 계산 (CBD 10 % 가정) | "primarily driven by the reconstructed 3D pore geometry" (p.17) |
| σ_eff ↑ | 계산 (CBD 760 S/m × 10 % · 접촉 저항 0) | "geometry-informed descriptor" (p.17) |
| a_s ↑ (밀도화 이상) | 계산 (경사 기반 · AM–CBD 의 0.5) | Fig. 6a 에서 Cal30 은 기준선 위가 아님 [판독] |
| 입자 균열 · 변형 | **추론** | "consistent with particle cracking" (p.18) · "Possible contributions … include particle cracking" (p.17) |
| CBD 압축 | **추론** | "consistent with compression of the … CBD" (p.16) — Table 2 산술과 긴장 |
| 고율 개선 (Cal20 · Cal30) = 낮은 R_s | **맞춤** (R_s) | "consistent with" (p.19) · 동일성 없음 |
| Cal10 저하 = 윗면 막힘 · 도전 경로 끊김 | **가설** | "may reflect" (p.20) · 근거는 ref 34 (SI) · 직접 측정 0 |
| σ_eff 증가는 주원인이 아님 | 모델 분해 | Fig. 10 · "should not be interpreted as the dominant cause" (p.19–20) |
| 끝 무렵 급락 불일치 = 입자 크기 분포 무시 | **가설** | "One possible limitation" (p.20) |
| 전해질 수송 제한 영역 미도달 | 저자 판단 | "no clear transition" (p.22) · [카드 산술] L²/D_eff 86 → 114 s |
| CBD 10 % 전도 | 가정 | "This is attributed to an internal porosity of 0.5 … together with an arbitrary tortuosity factor of five." (p.9) |

**한 문장 종합**: 영상이 단단히 정한 것은 두께 · 상분율 · (상대적) 수송 추세다. 율 특성의 비단조와 절대 손실 크기는 영상 밖의 뭉친 R_s 가 맡았다. "explain" 의 범위는 '모순이 없음' 까지다.

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 계 · 척도 | NMC111 + C65 + PVdF 다공 양극 · 액체 1 M LiPF₆ EC:DMC · Li 반쪽 · 전극 미세구조 (µm) | comp1 = Li₆PS₅Cl · modelc = Li₅.₄PS₄.₄Cl₁.₆ 결정 bulk (원자) | 다른 물질 · 다른 척도. **수치 직접 비교 대상 없음**. 이 논문은 '방법 원전' 성격이다. |
| A · 이온 수송 | 액체 κ 1.182 S m⁻¹ (소환 ref 23) × 전극 ε/τ ([카드 산술] 0.329 → 0.113) · τ 1.67–2.73 | Ea 0.224 (modelc) / 0.253 eV (comp1) · D(600 K) 7.90 / 3.09 ×10⁻⁶ cm²/s — **MLIP-MD** (UMA-s-1p1), 단일 궤적 | 우리 값 = 고체 bulk 확산 (600 K). 이 논문 = 액체의 전극 기하 유효화. SSB 복합 양극의 '유효 이온 전도 = bulk σ_SE × ε_SE/τ_SE' 사슬에서 앞 항이 우리, 뒤 항이 이 논문 방식이다. 우리는 RT σ 를 [D] 에 갖고 있지 않아 곱을 만들 수 없다. |
| C · 기계 | 기계 물성 0. 캘린더링은 간극 제어이고 선하중은 [미확인]. 균열은 구형도 · 원형도 · a_s 로 '추정' 만 했다. | E_VRH 22.06 / 27.66 GPa (relaxed-ion) · B₀ 26.23 / 21.71 GPa (BM3) · PBE | 비교할 짝 없음. DEM 압축 침대에 SE 입자를 넣을 때 우리 C_ij 가 입력 후보다 (functional · relaxed-ion 명시). NMC · CBD 의 기계 물성은 이 논문에 없다. |
| D · 전자 | σ_NMC 0.001 · σ_CBD 760 S m⁻¹ (소환) → σ_eff 4.6–28 S m⁻¹ (두 묶음) | gap 2.066 / 2.099 eV (PBE · fixed-occ nscf · 'wide-gap' 수준만) | 우리 gap 은 SSB 복합 양극 영상 풀이에서 SE 상을 **전자 절연상**으로 두는 정성 근거다 (논문의 '기공 = 절연' 자리). 절대 gap 비교는 하지 않는다. |
| B · 산화 | 전압창 3.2–4.2 V vs Li/Li⁺ (액체 반쪽) | 산화 onset 2.256 V (**층① 분해 onset** · grand-potential · S-limited · comp1 = modelc) | 4.2 V 상한은 우리 층① onset 보다 높다. 이 양극을 SE 로 옮기면 계면 분해가 생기고, 그 저항이 이 논문의 R_s 같은 뭉친 항에 섞여 들어갈 것이다 (우리 추론 · 이 논문엔 SE 없음). 층② (골격 유지 탈리튬화) 값은 우리에게 없다. |
| DEM · MPM 압축 침대 | 두께 · φ · 입경 분포 · 구형도 (Table 2 · Fig. 7) | [D] 에 값 없음 | 검증 표적만 가져온다 (§12) |
| tortuosity (기하 · 수송) | TauFactor 유속 τ · Bruggeman 대비 +24–52 % [카드 산술] · 분리막 τ_sep 4.1 은 MacMullin | [D] 에 값 없음 | 정의 · ε 기준 · 방향을 맞춘 뒤에만 비교한다 (§12 ②) |
| COMSOL 입력 | Table 1 | [D] 에 값 없음 | 단위 관례 (PyBaMM) 를 확인한 뒤 옮긴다 |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)

- 이 논문으로 말할 수 있는 것은 **방법 수준**이다:
  - 영상 기반 τ 가 Bruggeman 보다 크고, 그 차가 압축과 함께 커진다는 산술.
  - 대표성을 표본 수로 정량하는 방식.
  - 맞춤 자유도를 하나로 묶는 보정 설계.
- 우리 원자 단위 값 (Ea · D · gap · E · B₀ · onset) 과 맞다/틀리다를 말할 근거는 **없다**. 'comparison_vs_ours' 물성 4 축 표에 넣지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)

- (DEM) 약한 압축 (≈6.5 %) 에서 도전 경로가 재배열로 끊겼다가 강한 압축에서 다시 이어지는가. 저자 가설 "disruption of existing electronic conduction pathways during mild calendering" 을 입자 접촉망의 침투 지표로 시험할 수 있다.
- (DEM) 면적당 AM 부피 보존과 CBD 부피 변화 — CBD 를 압축성 상으로 넣어 Table 2 의 CBD 비보존을 재현하는지.
- (영상 수송) 같은 입방체에서 기하 tortuosity 와 유속 tortuosity 를 둘 다 내서 차를 정량.

---

## 8. 계산 방법 ★ (DFT 없음 — 영상 계산 · 연속체)

- **code / version**:
  - PyBaMM v26.4.3 (ref 32) · PyBOP v26.10 (ref 30)
  - TauFactor 2 (ref 19 · "GPU accelerated python tool" — 참고문헌 제목)
  - SAMBA Segment (ref 12) · Fiji 3D Weka (ref 2) · ImageRep (ref 9)
  - 데이터 융합 GAN (ref 10) · SNOW 유역 (ref 14) · INNOV (ref 7)
- **functional / vdW / pseudo / k-points / ecut / DFT+U**: 해당 없음 (원자 단위 계산 0).
- **AIMD / MLIP**: 해당 없음.
- **'무질서 처리' 에 해당하는 것**: 미세구조 무작위성은 **생성 부피 앙상블** (조건당 424³ 복셀 × 50) 의 평균으로 처리했다. 평균 표준오차는 계산했다고 하나 수치는 미보고 [미확인].
- **연속체**:
  - DFN (P2D) Li 반쪽 전지, 8 율 동시 맞춤 + 휴지 첫 점.
  - Cal30 Rep1 보정 (D_s · m⁺ · R_s = 0) → 7 셀 R_s 하나씩.
  - 셀별 β 는 C/50 용량에서.
  - 표면적 보정 m⁺_ideal = a_s m⁺ R/(3φ).
  - OCP Eq. (3).
- **특이사항**:
  - (i) CBD 에 전자 · 이온 모두 '고유값 × 10 %' 를 주고, 표면적에는 AM–CBD 계면의 50 % 를 포함했다.
  - (ii) 조건별 분할 분류기 · 조건별 융합 모델.
  - (iii) 3D 다물리는 대표성 없는 부피 하나.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1 | 작업 흐름 도식. ① 셀 조립 · 영상 (롤 압연 · "4 different calendaring pressures") · 데이터 융합 (2D SEM 고해상 + 3D XCT 넓은 FoV) · 생성 · 추출 (상분율 · 입경 분포 · 전자 전도도 · "Electrolyte diffusivity") → ② 제약 DFN (PyBaMM) → ③ PyBOP 맞춤 · 불일치 분석. 그 안의 방전 곡선은 **도식**이다 (Cal30 이 가장 먼저 떨어지는 모양으로 그려져 Fig. 3 의 고율 결과와 반대). | 우리 DEM → 수송 → COMSOL 사슬 도식의 원형. 도식 곡선을 데이터로 오인하지 않는다. |
| 2 | Cal0 의 SEM (Pt 로 채운 기공이 밝음 · 성긴 표지: 분홍 기공 · 초록 AM · 노랑 CBD → 분할: 검정 기공 · 회색 AM · 흰 CBD · 축척 20 µm / 2 µm) 과 XCT (판 · 축척 200 µm → 단면 20 µm · 2 상). XCT 분할에 고리 모양 AM 입자가 몇 개 보인다 [판독 · 정성]. | kintsugi 에서는 기공이 밝고 분할 색은 반대다 — 표시 관례 주의. XCT 만으로는 CBD 를 못 가른다는 시각 증거. |
| 3 | 셀별 비용량 (왼쪽) · C/50 정규화 평균 (가운데) · 체적 용량 (오른쪽), C/10–10C + 회복 C/10. 1C 까지 겹치고 2C 부터 Cal10 최저, 10C 상대 용량 Cal30 ≈0.18 vs Cal0 ≈0.02 [판독]. | 율 시험 표 꼴 (반복 셀을 따로 표시) 을 따른다. 반복 셀 차 (10C Cal30 R1 ≈39 vs R2 ≈16 mAh g⁻¹) 가 조건 차와 같은 크기 → 우리도 n = 2 결론은 추세로만. |
| 4 | ImageRep: (a) AM 분율 분포 (봉우리 ≈43–60) · (b) 단일 영상 vs 최종 묶음 CI 반폭 (5 % 목표) · (c0) 영상 높이 −31 % · (c1) CLS −35 % · (c2) 유효 독립 표본 +103 %. | DEM 상자 · 영상 크기의 대표성을 '특성 길이' 로 정량하는 틀. 압축할수록 CLS 가 줄어 같은 크기가 더 대표적이 된다는 점은 우리 압축 침대 상자 크기 결정에 쓸 만하다. |
| 5 | SliceGAN (SEM 만) vs 데이터 융합 (SEM + XCT) 단면 비교 · 노란 사각 = 국소 학습 창. | 국소 통계만 맞춘 생성 구조는 장거리 배열이 틀릴 수 있다 → 우리 DEM 패킹의 장거리 상관도 검증 대상. 정량 비교는 없다. |
| 6a,b | (a) 접근 가능 표면적 vs AM 분율 (개별 입방체 + 평균 · 점선 = 분율만 기준선) — 평균 ≈0.60 · 0.745 · 0.855 · 0.895 µm⁻¹, Cal30 은 기준선 위가 아님 [판독]. (b) 유효 전자 전도도 — 평균 ≈4.2 · 7.3 · 16.6 · 28.4 S m⁻¹, Cal30 입방체 2–66 S m⁻¹ [판독]. | ⚠ Table 2 · 본문 값과 묶음이 다르다 (§14 ①). 28 µm 입방체 하나의 수송량이 얼마나 흔들리는지 보여주는 그림 — 우리 RVE 판단의 경고 사례. |
| 7a–e | XCT 부피 가중 반경 (R̄_vol 5.92 → 5.09 µm) · 구형도 (0.90 → 0.86) · SEM 면적 가중 반경 (3.75 → 3.34 µm, 최빈 ≈0.9 µm) · 원형도 (0.60 → 0.49) · Cal30 SNOW 표지 예. | DEM 입경 분포 입력 후보 (XCT 부피 가중 · 1.5–15 µm). 2D 와 3D 반경을 섞지 않는다. 구형도가 1 을 넘는 막대 = 이산화 인공물 주의. |
| 8 | 좌: 영상 입력 6 계열 (Cal0 = 1) — 전도도 ≈6.2 배 · 표면적 ≈1.5 배 · τ ≈1.5 배 · 다공도 ≈0.57 · 반경 ≈0.875. 우: β ≈1 · 반응속도 ≈1.07 → 0.86 · R_s ≈1.09 → 0.19. | 영상 지표는 모두 단조이고 R_s 만 비단조 — '설명' 의 짐이 어디 있는지 한눈에 보인다. 반응속도 비로 실제 쓴 입력 묶음을 역추적할 수 있다 (§5.9). |
| 9 | 'Cal30 Rep1' (왼쪽) · 'Cal0 Rep1' (오른쪽) 방전 맞춤 (0.02C–10C) · 절대 오차 · 가중 오차 18.4 / 27.2 mV. 끝 무렵 오차 0.25–0.44 V. | DFN 이 끝 무렵 급락을 놓치는 전형. ⚠ 패널 표지가 Fig. 3 의 R1 값과 엇갈린다 (§14 ③). COMSOL 검증에서 '가중 평균 오차' 만 보고하면 끝 무렵 실패가 가려진다. |
| 10 | 1C 방전 + 휴지의 전압 성분 분해 (OCP · 입자 농도 · Li 금속 반응 · 전극 반응 · 전해질 농도 · 옴 (전해질 · Li · 전극) · 직렬 저항). 오른쪽 직렬 저항 띠 ≈0.056 V, 전극 옴 띠는 보이지 않음 [판독]. | 성분 분해 그림 형식을 우리 COMSOL 후처리에 그대로 쓸 수 있다. 전자 전도도 개선이 성능에 거의 안 걸리는 근거 그림. |
| Table 1 | DFN 매개변수 (미세구조 · 실험 · 공유 · 맞춤) — Cal0 대표값. | COMSOL 입력 목록의 틀. ⚠ τ 1.7011 · σ 4.6008 이 Table 2 와 다르다. |
| Table 2 | 조건별 미세구조 입력 8 행 (φ 3 상 · 두께 · τ · σ_eff · R · a_s). | DEM · 수송 검증 표적. a_s · σ_eff 는 그림 값과 다르니 어느 묶음을 인용하는지 밝힌다. |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **'Microstructure-derived model inputs' (Table 2) 가 실제 모델 입력과 다르다.** a_s · σ_eff (· τ) 의 값 묶음이 Table 2 · 본문과 Table 1 · Fig. 6 · Fig. 8 사이에서 어긋난다. Fig. 8 우의 반응속도 비는 그림 묶음으로만 재현된다 (§5.9). 논문의 중심 주장이 "image-derived inputs" 인데, 어느 값이 들어갔는지가 원문 안에서 갈린다.
2. **비단조의 설명을 R_s 가 다 떠안는다.** 영상 지표 6 계열은 모두 단조다 (Fig. 8 좌). Cal10 저하는 맞춘 R_s 로만 나타나고, 저자 가설 (윗면 막힘 · 경로 끊김) 은 직접 측정이 0 이다. "captures the broad discharge behaviour" 라는 초록 표현은 사실상 'R_s 하나로 맞출 수 있었다' 는 뜻이다.
3. **귀무 시험 부재.** 저자 스스로 제안한 '미세구조를 고정하고 R_s 만 맞추기' 를 하지 않았다 (p.21). 그래서 영상 입력이 맞춤 품질에 얼마나 기여했는지 알 수 없다.
4. **Cal30 R_s 의 낮음은 일부가 설계 산물이다.** Rep1 을 0 으로 고정했고 조건 평균에 그 0 이 들어간다 (Fig. 8 캡션). [카드 산술] Cal30 Rep2 ≈6 Ω 로 추정되어, Cal20 평균 (≈12 Ω) 과의 차는 그림이 보이는 것보다 작다.
5. **R_s 크기의 정체가 불명이다.** 16 Ω (≈21 Ω cm²) 은 영상에서 나온 전자 (≈0.1 Ω) · 이온 (≈1.8 Ω) 두께 방향 저항보다 한두 자릿수 크다 [카드 산술]. EIS 가 없어 분리막 · Li 계면 · 집전체 접촉 중 어디인지 가를 수 없다.
6. **Fig. 9 패널 표지 의심** (§14 ③). 보정 셀 (가중 오차가 더 낮아야 할 것) 이 어느 쪽인지조차 판독상 흔들린다.
7. **대표성 주장의 범위.** ImageRep 은 표본 크기 불확도만 다룬다. "accurate estimates of the true material phase fractions" (p.15) 는 분할 불확도 (조건별 분류기 · 조건별 융합 모델) 를 덮지 않는다. CBD 면적당 부피가 압축과 함께 +25 % 늘어난 것 [카드 산술] 은 분할 기준이 조건마다 달랐을 가능성과도 맞는다.
8. **수송량 불확도 미보고.** 평균의 표준오차를 계산했다고 하나 수치가 없다. Fig. 6b 의 입방체 흩어짐 (Cal30 2–66 S m⁻¹) 은 28 µm 입방체 하나의 수송량이 대표성과 거리가 멀다는 것을 보인다.
9. **tortuosity 정의 정보 부족 · 정의 혼용.** 방향 · 경계 조건 · ε 기준이 없다. 같은 표 안에서 분리막 'τ' 는 MacMullin 수다 (§14 ⑧).
10. **CBD 가정의 임의성.** "arbitrary tortuosity factor of five" (p.9) 로 정한 10 % 가 σ_eff 절대값과 τ 일부를 정한다. 저자도 절대값은 믿지 말라고 한다.
11. **표면적 결론의 근거 부족.** Fig. 6a 에서 Cal30 평균은 기준선 위가 아니다 [판독]. "robust to the choice of surface-area calculation method" (p.22) 의 대안 추정기 결과는 본문에 없다.
12. **균열은 관측이 아니라 추론이다.** 반경 ↓ · 구형도 ↓ · 원형도 ↓ 는 유역 분할 · 2D 단면 효과와 섞인다 (저자 인정, p.18). 균열을 직접 세거나 보인 영상 정량은 없다.
13. **공정 재현 정보 부족.** 조성 wt% · 슬러리 고형분율 · 롤 선하중 · 간극 값이 없다. '목표 %' 조건 이름은 실제 감소율과 다르고, 그 실제 감소율도 세 벌이다 (§14 ②).
14. **3D 다물리의 결론 연결이 과하다.** 대표성 없는 부피 하나의 결과를 결론에서 "aligning with" 으로 인용했다 (p.23).
15. **'open-source foundation' 주장 vs 코드 미공개.** 논문 코드는 수락 후, Zenodo 는 링크가 없다 (p.24).
16. **동료 심사 전 preprint** — "Data may be preliminary" (p.1).

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문**:
- TauFactor 2 다상 풀이로 τ · σ_eff, 경사 기반으로 a_s 를 구했다 (Eq. 1).
- ImageRep (2 점 상관 → CLS → 상분율 CI · 배치 모드) · 꼬리 확률 곱으로 단조 확률 (SI A.3) 을 냈다.
- SNOW 유역 (3D · 2D) 으로 부피 / 면적 가중 분포 · 구형도 · 원형도를 얻었다. Saltykov 보정은 SI 다.
- PyBOP 시간 가중 MAE (Eq. 4–5) · PyBaMM 전압 성분 분해 (Fig. 10).
- 기록 방식: 조건별 앙상블 평균 (Table 2) · Cal0 기준 정규화 (Fig. 8) · 산점 + 평균 (Fig. 6).

**우리 (이 digest)**:
- 크롭 10 장 모두에서 축 눈금 보간으로 판독했다 (scratchpad · 저장 안 함).
- [카드 산술] 목록:
  - 두께 감소율 · 질량 수지 φ_AM · 면적당 상 부피 보존
  - Bruggeman 대비 · ε/τ · κ_eff · L²/D_eff
  - R²/D_s · β 의 뜻 · 이론 비용량 · OCP 양 끝값
  - R_s 의 면적 저항 · IR 강하
  - 반응속도 비로 입력 묶음 역추적
  - ImageRep 가우스 봉우리 · 단조 확률
- 판독 오차는 절마다 적었다.

---

## 12. 적용 인사이트 ★

**① DEM · MPM 압축 침대의 검증 표적 (가장 직접 쓸 수 있는 것)**
- 조건별 두께 (90.9 · 85.0 · 77.7 · 61.2 µm) 와 3 상 분율 (Table 2) 을 표적으로 쓴다.
- 'AM 면적당 등가 두께 보존 (34.3–35.0 µm)' 을 질량 보존 점검으로 쓴다 [카드 산술].
- 입력 입경은 Fig. 7a (XCT 부피 가중 · 1.5–15 µm · 평균 5.92 µm · 구형도 0.90) 를 쓴다.
- 압력 · 선하중이 없으므로 **변위 (두께 감소) 제어**로 맞춰야 한다. 롤 간극 제어라는 원문 방식과도 맞는다.

**② tortuosity 를 쓸 때의 규칙**
- (a) 기하 (경로) 인지 수송 (유속, TauFactor) 인지 밝힌다.
- (b) τ 정의에 쓴 ε (기공만 / 기공 + 0.5 CBD) 를 밝힌다.
- (c) 방향을 밝힌다.
- (d) MacMullin (τ/ε) 과 tortuosity factor (τ) 를 같은 기호로 쓰지 않는다 (이 논문 Table 1 의 τ_sep 함정).
- 이 계에서 영상 τ 는 Bruggeman 보다 24–52 % 크고 압축할수록 차가 커진다 [카드 산술]. Bruggeman 기반 COMSOL 입력은 고밀도 쪽에서 이온 수송을 과대평가할 위험이 있다.

**③ 대표성 판단**
- 28 µm 입방체 하나는 σ_eff 를 1–2 자릿수 범위로 흔든다 (Fig. 6b).
- 우리 DEM 상자 · 영상 기반 수송 계산도 '앙상블 + 평균 표준오차 보고' 를 기본으로 한다.
- ImageRep 의 CLS 개념 — 압축이 상관 길이를 줄여 같은 상자가 더 대표적이 됨 — 은 상자 크기를 정하는 근거로 쓸 만하다.

**④ COMSOL 매개변수 식별성**
- 셀 하나에서 공유 매개변수를 보정하고 나머지는 하나만 맞추는 설계는 우리도 쓸 만하다.
- 그러나 R_s 가 비단조를 흡수하는 함정을 피하려면 EIS (R_s · R_ct 분리) 또는 '미세구조 고정 귀무 시험' 을 짝으로 둔다.
- '가중 평균 오차' 만 보고하면 방전 끝 무렵 0.3–0.4 V 불일치가 가려진다 (Fig. 9) → 끝 용량 오차를 따로 보고한다.

**⑤ SSB 복합 양극으로 옮길 때**
- 액체 '기공' 자리에 SE 가 들어간다.
- CBD 10 % 규칙 · AM–CBD 계면의 50 % 접근 가정은 그대로 옮길 수 없다 (SE 는 CBD 나노기공에 스며들지 않는다).
- 표면적에 해당하는 것은 AM–SE 접촉 면적이고, 이것은 DEM 접촉 통계로 직접 나온다.
- 우리 gap (wide-gap) 은 SE 를 전자 절연상으로 두는 근거다. 우리 층① 산화 onset (2.256 V) 은 4.2 V 급 양극과의 계면이 R_s 같은 항을 키울 수 있음을 시사한다 (추론 · 축 명시).

**⑥ '약한 압축의 역효과' 가설 (Cal10)**
- 약한 압축이 기존 도전망을 재배열로 끊는다는 가설 (ref 34 · SI) 은 DEM 에서 접촉망 침투 지표 (예: 전도 상 연결 성분) 를 변형률 함수로 그려 시험할 수 있다.
- 이 논문은 직접 측정이 없으니, 우리 계산이 독립 근거가 될 수 있다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽)

1. "Mild calendering reduces high-rate capacity, whereas stronger compaction improves capacity retention." (p.2, Abstract)
2. "Microstructural characterisation reveals competing changes: electronic connectivity improves while electrolyte tortuosity increases, and the resolved active-material interface area grows beyond that expected from densification alone." (p.2)
3. "The fitted resistance follows the experimental rate-capability trends, although parameter identifiability and unresolved end-of-discharge behaviour prevent unique attribution of the underlying losses." (p.2)
4. "Calendering (roll compaction) is widely employed during electrode manufacture to increase volumetric energy density and improve mechanical integrity, but it also modifies porosity, tortuosity, particle contacts, and interfacial impedances in ways that can either enhance or degrade rate capability depending on the degree of compaction and electrode design" (p.2)
5. "A long-standing challenge is that the descriptors most relevant to high-rate operation, such as effective electrolyte transport and electronic percolation, are sensitive to nanoscale features and phase connectivity that are difficult to characterise robustly." (p.3)
6. "X-ray computed tomography (XCT) provides large three-dimensional fields of view, but often struggles to resolve and segment the carbon/binder domain (CBD) with sufficient confidence" (p.3)
7. "the “kintsugi” approach fills electrode pores by in situ platinum deposition, enabling more confident separation of pore space from CBD in SEM images" (p.3)
8. "Agreement between model and experiment supports consistency with the measured structure, but does not by itself prove uniqueness because different combinations of resistance and kinetic parameters may produce similar voltage responses." (p.5)
9. "This defines a restricted inference problem in which most structural variation is prescribed by microscopy rather than absorbed into freely fitted microstructural parameters." (p.5)
10. "These labels therefore refer to the intended calendering setting rather than the compression measured after manufacturing" (p.6)
11. "Preliminary experiments showed that a single classifier applied across all calendering conditions produced poorer segmentation performance." (p.8)
12. "Each generated volume had a side length of 424 voxels, corresponding to c. 28 µm, but an individual generated volume was not representative on its own." (p.8)
13. "This analysis evaluates the stability of the generated-volume mean, but does not represent the full uncertainty associated with imaging, segmentation, data fusion, or the assumed intrinsic phase properties." (p.8)
14. "The factor of 0.5 reflects the assumption that the carbon–binder domain is approximately 50% nanoporous and therefore partially electrolyte accessible" (p.9)
15. "This is attributed to an internal porosity of 0.5 (based on mercury porosimetry measurements), together with an arbitrary tortuosity factor of five." (p.9)
16. "The resulting conductivity is therefore treated as a geometry-informed effective descriptor with the hope that it enables meaningful comparison between samples, rather than being offered as the true materials property." (p.9)
17. "the derivation of the Bruggeman correlation is not well aligned with the reality of porous electrodes and numerous studies have found its predictions to be inaccurate" (p.9)
18. "The trend with calendering is primarily informed by the reconstructed geometry, whereas the absolute values retain some dependence on the assigned CBD properties." (p.10)
19. "The series resistance of this calibration cell was fixed at zero, following the approach of Chen et al., to avoid an underdetermined split between series and charge-transfer losses." (p.9)
20. "It is therefore interpreted as an effective capacity-normalisation parameter rather than a change in the intrinsic lithium concentration of the NMC crystal structure." (p.11)
21. "These observations challenge a simple picture in which increasing compaction consistently improves rate capability until the point at which ionic transport becomes limiting." (p.13)
22. "However, the characteristic length scale decreases from 70.3 to 46.0 pixels, suggesting that long-range structural correlations become shorter as particles are brought closer together during calendering." (p.14)
23. "It therefore generates realistic local SEM-like texture, but has no information about the larger-scale particle arrangement or long-range spatial correlations beyond that window." (p.16)
24. "The measured surface area density increases substantially faster than predicted by this baseline model, indicating that calendering introduces additional accessible surface area beyond that expected from densification alone." (p.17)
25. "Effective electronic conductivity is less directly constrained by the images, because its absolute value depends strongly on the assumed intrinsic conductivity of the CBD and on unresolved electronic contacts." (p.19)
26. "However, the large relative conductivity increase should not be interpreted as the dominant cause of the performance improvement, because the voltage-component decomposition indicates that the corresponding solid-phase ohmic loss remains small compared with other contributions." (p.19–20)
27. "However, the rate-capability data and fitted resistance values do not uniquely establish this mechanism; direct resistivity or impedance measurements would be required to test this interpretation." (p.20)
28. "In the approximately linear regime of Butler–Volmer kinetics, charge-transfer overpotential can also behave as an effective resistance." (p.20)
29. "The standard DFN reproduces the overall discharge behaviour across all calendering conditions and C-rates, but consistently underestimates the onset of the abrupt voltage drop observed experimentally near the end of discharge." (p.21)
30. "If similarly good fits were obtained by adjusting the series resistance alone, this would show that the discharge data do not strongly require the calendering-dependent microstructural inputs over the tested parameter range." (p.22)
31. "Within the present calendering range, the electrolyte pathway becomes less favourable, but no clear transition to electrolyte-transport-limited behaviour is observed." (p.22)
32. "For some quantities, the difference between repeats is comparable to the difference between neighbouring calendering conditions." (p.22)
33. "Without such measurements, the fitted resistance is best interpreted as an effective fast-resistance term." (p.22)
34. "The model therefore demonstrates consistency between the measured microstructural trends and the electrochemical response, rather than unique prediction of performance from microscopy alone." (p.23)
35. "Without these steps, apparent structure–performance relationships risk reflecting sampling bias or compensating model parameters." (p.23)
36. "Code will be available on GitHub (link to be added on acceptance)." (p.24)

**랩 표기 초안 (영문 · 우리 문장)**:
- "In calendered NMC111 cathodes, image-based electrolyte tortuosity factors (TauFactor 2, including an assumed 10% sub-resolution CBD contribution) rose from 1.67 to 2.73 as electrode thickness fell from 90.9 to 61.2 µm (Dahari et al., ChemRxiv preprint 2026, Table 2)." — [인쇄 Table 2]
- "Relative to a Bruggeman estimate (b = 1.5, ε = pore + 0.5 CBD), these image-based values are ~24–52% higher, and the gap widens with compaction (our arithmetic on Dahari et al. 2026, Table 2; the porosity basis of their τ is not stated)." — [카드 산술 §5.6]
- "A DFN model constrained by image-derived descriptors reproduced the broad discharge behaviour with one fitted series resistance per cell; the non-monotonic rate response (worst at mild calendering) was carried by that fitted resistance, not by any image-derived descriptor, all of which changed monotonically (Dahari et al. 2026, Fig. 8)." — [판독 Fig. 8 · 인쇄 p.19–20]
- "The authors rank their descriptors by confidence: thickness and phase fractions are most direct; surface area and tortuosity are intermediate; effective electronic conductivity depends strongly on the assumed CBD conductivity (Dahari et al. 2026, §3.4.6)." — [인쇄 p.18]
- "Note for citation: the surface-area and electronic-conductivity values tabulated as model inputs (Table 2) differ from those plotted (Fig. 6) and normalised (Fig. 8) in the same preprint, so the table or figure used should always be named." — [§14 ①]

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (확인한 산술과 함께)

**① 미세구조 값 묶음 — (A) Table 2 · 본문 p.15–17 ↔ (B) Table 1 · Fig. 6 · Fig. 8**

σ_eff (S m⁻¹):
- (A): 6.60 · 8.30 · 19.87 · 27.06 [인쇄 Table 2 · p.16].
- (B): Table 1 Cal0 = 4.6008 [인쇄]. Fig. 6b 평균 ≈4.2 · 7.3 · 16.6 · 28.4 [판독 ±0.5].
- Fig. 8 좌의 비 ≈1.69 · 3.64 · 6.16 [판독] 에 4.6008 을 곱하면 7.78 · 16.75 · 28.34 가 되어 Fig. 6b 평균과 맞는다 [카드 산술]. (A) 의 비 1.258 · 3.011 · 4.100 과는 맞지 않는다.

a_s (µm⁻¹):
- (A): 0.885 · 1.289 · 1.775 · 1.956 [인쇄 Table 2]. 본문은 "approximately 0.9 µm⁻¹ for Cal0 to 2 µm⁻¹ for Cal30, as shown in Figure 6" (p.15) 이라고 쓴다.
- 그런데 Fig. 6a 세로축은 0.4–1.1 이고, 평균은 ≈0.60 · 0.745 · 0.855 · 0.895 다 [판독 ±0.01].
- (A)/(Fig. 6) 비는 1.48 · 1.73 · 2.08 · 2.19 다 [카드 산술]. 일정하지 않으므로 단위나 배율 하나로 설명되지 않는다.

반응속도 비로 본 판정:
- Fig. 8 우의 반응속도 비 (≈1.067 · 1.065 · 0.863) 는 (B) 묶음으로만 재현된다 (§5.9).

등가 반경으로 본 판정:
- Fig. 6a 점선의 기울기는 ≈1.67 µm⁻¹ 이고 원점을 지난다 [판독 → 카드 산술]. 이로부터 R_eq = 3/1.67 = 1.80 µm 이고, 이 값은 (B) Cal0 평균 3 × 0.36/0.60 = 1.80 µm 와 같다.
- 본문 p.17 의 "approximately 1.25 µm for Cal0" 은 (A) 로 계산한 3 × 0.377/0.885 = 1.28 µm 다.
- ⇒ 같은 쪽 안에서 서술은 (A), 그림 기준선은 (B) 를 쓴다.

τ:
- Table 2 Cal0 = 1.67, Table 1 Cal0 = 1.7011 [인쇄].
- Fig. 8 좌 τ 비 ≈1.20 · 1.24 · 1.53 [판독 · 표지 겹침이라 확신 낮음] 은 (A)/1.67 → 1.144 · 1.329 · 1.635 와도, (A)/1.7011 → 1.123 · 1.305 · 1.605 와도 맞지 않는다.

원인: [미확인]. 단일 재구성 대 앙상블, 판본 차, 다른 부피 등을 생각할 수 있으나 원문에서 가를 수 없다.

⇒ 이 논문의 a_s · σ_eff · τ 를 인용할 때는 **'Table 2 값' 인지 'Fig. 6 · 8 값' 인지 반드시 밝힌다.** DFN 이 실제 쓴 값은 (B) 로 보인다 (추론).

**② 두께 감소율 세 벌**
- p.6: "6.5%, 14.1% and 32.6%"
- p.16: "6.9%, 14.5%, and 32.6%"
- Fig. 8 x 축 눈금: 0.0 · 6.5 · 14.5 · 32.7
- SEM 두께로 계산하면 (90.9 − 85.0)/90.9 = 6.49 % · (90.9 − 77.7)/90.9 = 14.52 % · (90.9 − 61.2)/90.9 = 32.67 % 다 [카드 산술]. Fig. 8 눈금과만 모두 맞는다. p.6 은 Cal20 이, p.16 은 Cal10 이 어긋난다.

**③ Fig. 9 패널 표지 — 바뀌었을 가능성**
- 캡션 · 본문은 왼쪽 = Cal30 Rep1, 오른쪽 = Cal0 Rep1 이다.
- 왼쪽 10C 는 ≈0.09 mAh 에서 끝난다 [판독]. 평균 하중으로 환산하면 ≈4 mAh g⁻¹ 인데 (20.61 mg 가정 [카드 산술]), Fig. 3 에서 90Cal30_R1 의 10C 는 ≈38–39 mAh g⁻¹ 이고 90NC_R1 은 ≈2–3 mAh g⁻¹ 이다 [판독].
- 오른쪽 10C ≈0.80 mAh (≈39 mAh g⁻¹) 와 5C ≈2.01 mAh (≈98 mAh g⁻¹) 는 90Cal30_R1 과 맞는다.
- 10C 첫 전압 강하도 왼쪽 ≈0.9 V, 오른쪽 ≈0.2 V 다 [판독].
- 반면 Fig. 10 은 왼쪽 'Cal30 Rep1' 에 직렬 저항 띠가 없다. 이것은 R_s = 0 보정과 맞으므로, 표지가 의심되는 것은 Fig. 9 하나다.
- 판정은 판독 기반이다. 원문 오기로 단정하지 않는다. 가중 오차 18.4 / 27.2 mV 를 어느 셀에 붙여 인용할지는 보류한다.

**④ AM 분율 반올림 · 생성 부피 분율**
- Table 2 는 0.409 · 0.562 이고, 본문 p.13 과 Fig. 4a 범례는 0.410 · 0.563 이다. 차는 0.001 로 반올림 수준이다.
- 생성 부피 앙상블의 AM 평균은 ≈0.36 · 0.39 · 0.433 · 0.56 이다 [판독 Fig. 6 · ±0.005]. Cal0–Cal20 에서 SEM 값보다 ≈0.02 낮다. Cal0 (0.36) 은 SEM ImageRep 95 % 구간 [0.359, 0.395] 의 하단 끝이다.

**⑤ 입자 반경 — Table 2 ↔ XCT R̄_vol**
- Table 2 는 5.87 · 5.51 · 5.27 · 5.10 µm 이고 "Particle radius was obtained from the corresponding XCT particle analysis" 라고 적는다.
- p.18 과 Fig. 7a 의 XCT 부피 가중 평균은 5.92 · 5.55 · 5.36 · 5.09 µm 다.
- p.10 은 "The XCT-derived volume-weighted radius was used as the characteristic particle radius in the DFN model" 이라고 한다. 같은 양이라면 값이 0.01–0.09 µm 다르다.
- Fig. 8 의 반경 비 (≈0.95 · 0.91 · 0.875 [판독]) 로는 두 묶음 (0.939 · 0.898 · 0.869 대 0.938 · 0.905 · 0.860) 을 판독 오차 안에서 가를 수 없다.

**⑥ CBD — "more moderately" 와 면적당 부피**
- p.16 은 CBD 분율이 "also increases, although more moderately than the active-material fraction" 이라고 쓴다.
- 절대 증분은 CBD +0.110, AM +0.185 다. 상대로는 CBD ×1.75, AM ×1.49 로 CBD 가 더 크다 [카드 산술 Table 2].
- 면적당 CBD 등가 두께 (φ × L) 는 13.36 → 16.75 · 17.17 · 15.73 µm 다 [카드 산술]. Cal0 대비 +25 · +29 · +18 % 로, 조성이 같다면 보존되어야 할 양이 늘었다.
- 이것은 "compression of the … CBD" 해석과 방향이 맞지 않는다. 조건별 분류기 · 조건별 융합의 분할 기준 차일 가능성은 우리 추론이다. SI 그림 1 은 생성 부피 비교라서 [미확인].

**⑦ "less than one third of the electrode thickness" (p.23)**
- 28 µm/L = 0.308 · 0.329 · 0.360 · 0.458 (Cal0 → Cal30) 이다 [카드 산술].
- 1/3 미만은 Cal0 · Cal10 에서만 성립한다. Cal30 에서는 두께의 46 % 다.

**⑧ 같은 표 안의 τ 정의 혼용 (Table 1)**
- 분리막 "Bruggeman exponent 1.5 (i.e. τ_sep ≈ 4.1)": 0.39^−1.5 = 4.106 = MacMullin 수 (D/D_eff) 다. 이 정의를 쓰면 D_eff = D/τ 가 된다.
- 전극 τ = 1.7011 을 같은 정의 (D_eff = D/τ) 로 읽으면 D_eff/D = 0.588 이 되어 ε = 0.5495 보다 크다. 다공체에서 이것은 불가능하다 (D_eff/D ≤ ε) [카드 산술].
- ⇒ 전극 τ 는 tortuosity factor (D_eff = D ε/τ) 일 수밖에 없다. 분리막의 tortuosity factor 로 환산하면 0.39^−0.5 = 1.60 이다.
- PyBaMM 안에서 각각을 어떻게 사상했는지는 [미확인].

**⑨ Fig. 1 표기**
- "4 different calendaring pressures" 라고 적지만, 방법은 "The electrode density was controlled by adjusting the gap between the rolls." (p.6) 다.
- 추출 지표 아이콘 이름은 "Electrolyte diffusivity" 이고, 본문이 다루는 양은 "electrolyte tortuosity" 다.
- 'Simulated discharge curves' 도식은 Cal30 이 가장 먼저 떨어지게 그려져 있어 Fig. 3 의 고율 순서와 반대다. 도식으로 읽는다.

**⑩ 소속 번호**
- ChemRxiv 표지 (p.1) 는 3 = Faraday Institution · 5 = Thermo Fisher Scientific 이고, 표기는 Courtier 2,3 · Winiarski 5 · Howey 2,3 이다.
- 원고 쪽 (p.2) 은 5 = Faraday · 3 = Thermo Fisher 이고, 표기는 Courtier 2,5 · Winiarski 3 · Howey 2,5 다.
- 쪽마다 안에서는 일관되고, 사람 · 기관 대응은 같다.

**⑪ β 의 분류**
- Table 1 은 "Accessible fraction of active material 0.588" 을 "Fitted parameters" 에 넣었다.
- 본문은 β 를 C/50 방전량에서 '계산' 한다고 쓴다 (p.10 · Table 1 캡션 "calculated separately for each cell").

**⑫ Fig. 3 과 시험 절차**
- 범례 접두 '90' (90NC · 90Cal10 …) 의 뜻이 원문에 없다. 'NC' 가 Cal0 이라는 것도 위치로만 추정된다.
- 10C 뒤의 'C/10' 회복 묶음은 p.6 측정 절차에 없다.
- 율마다 세 번 방전 중 어느 것을 DFN 에 맞췄는지도 없다.

**⑬ XCT 두께 차 "around 2 XCT pixels thicker" (p.16)**
- 실제 차는 0.55 · 1.18 · 1.25 · 0.75 µm, 즉 0.9 · 1.9 · 2.0 · 1.2 복셀이다 [카드 산술 ÷ 0.610 µm].
- "around 2" 는 Cal10 · Cal20 에만 맞는다. "differences below 1.3 µm" 은 맞다.

**⑭ Li 금속 반응속도 단위**
- "3.5 × 10⁻⁸ F (A m⁻²) (mol m⁻³)" 로 인쇄되어 있다 (p.12 쪽 그림으로 확인).
- 교환 전류 밀도 꼴과 맞는 단위로 해석하지 못했다 [미확인]. 오기로 단정하지 않는다.

**점검했고 불일치 아님**:
- ImageRep 절대 오차와 구간 (4.82 % × 0.377 = 0.018 등 네 조건) 이 맞는다.
- 가우스 봉우리 높이가 Fig. 4a 와 맞는다.
- 단조 확률 0.995 가 재현된다.
- 하중 × 면적 × 170 = 3.503 mAh 로 정상 용량 3.504 와 맞는다.
- OCP 양 끝값이 전압창과 맞는다.
- Cal30 Rep1 의 β ≈ 0.590 이 3.108 mAh 로부터 재현된다 [카드 산술: F φ A L c_theor × 0.8937 = 5.27 mAh → 3.108/5.27 = 0.590].
- 유효 분석 변 ≈1500 복셀은 424 × 50^(1/3) = 1562 복셀이라 "approximately" 범위 안이다.

### 14b. 인용 규율
- **preprint** 다 — "This is a preprint and has not been peer reviewed. Data may be preliminary." (p.1). 인용할 때 'ChemRxiv preprint (2026-11-30, v1)' 을 붙인다.
- R_s (16.08 Ω 등) 는 **맞춘 뭉친 항**이다. '집전체 접촉 저항' · '계면 저항' 으로 인용하지 않는다 (원문 p.21 이 직접 금함).
- 입자 균열 · CBD 압축 · Cal10 윗면 막힘은 **추론 · 가설**이다. 관측으로 인용하지 않는다.
- σ_eff 절대값은 CBD 가정 (760 S/m × 10 %) 의 산물이다. 상대 추세로만 인용한다.
- τ 는 '수송 (유속) tortuosity factor · CBD 10 % 포함 · ε 기준 미상' 으로 조건을 붙인다. 기하 tortuosity 와 섞지 않는다.
- 3D 다물리 결과는 "indicative" 다 (대표성 없는 부피 하나 · 수치는 SI). 정량 근거로 쓰지 않는다.
- 율 특성 차이는 반복 셀 2 개의 평균이다. 셀 사이 차가 조건 차와 같은 크기임을 함께 적는다.
- 그림 판독값 (Fig. 3 상대 용량 · Fig. 6 평균 · Fig. 8 비 · Fig. 9 끝 용량 · Fig. 10 띠 두께) 은 [판독] 표지와 오차를 달고 옮긴다.
- σ_NMC 0.001 · σ_CBD 760 S/m · 전해질 물성 · Li 금속 반응속도는 **소환값**이다 (ref 5 · 20 · 23 · 35). 이 논문이 잰 값으로 인용하지 않는다.
- 우리 원자 단위 값 ([D]) 과 같은 표에 놓지 않는다 — 계 (NMC/액체 vs 황화물 SE) 와 척도가 다르다.
- 조성 wt% · 롤 하중이 없다. "N % calendering" 을 압력이나 밀도와 같은 뜻으로 옮기지 않는다 (목표 두께 감소 %).

### 14c. 글자 · 숫자 확인 (PDF 글 층 ↔ 쪽 그림)
- Table 1 · Eq. (3) · Eq. (4)–(5) 의 지수와 부호 (10⁻¹³ · 10⁻⁶ · (m³ mol⁻¹)^1.5 · −0.5623 × 10⁻⁴ exp(109.843x − 100.163)) 를 p.11–12 쪽 그림으로 확인했다.
- 글 층에서 깨진 글자를 쪽 그림 기준으로 바로잡았다:
  - 참고문헌 [29] "Börner" (글 층 'Bo¨rner')
  - [34] "Viöl"
  - 감사의 글 "Réseau Français"
  - 단위 "m² s⁻¹" (글 층 'm2s −1')
- 참고문헌 [25] 첫 저자는 쪽 그림에서도 "e. Lu" (소문자 e) 로 인쇄되어 있다. 원문 그대로 둔다.
- 원문 철자를 그대로 두었다: "calendaring" (Fig. 1 · p.5 · p.9 에서 'calendering' 과 섞임) · "provides principles estimate" (p.8) · "algining" · "3D resolve simulations" (p.23) · "these result" (p.24).
- §3f · 머리 메타의 참고문헌 권 · 쪽 · 번호 · 연도를 p.24–26 쪽 그림과 대조했다: [4] 167(8):080534 · [5] 154(10):A978–A986 · [8] 169(7):070512 · [9] 12(34):e14149 · [10] 13(2):2202407 · [11] 171(12):120514 · [16] 663:238881 · [18] 3:299–305 · [19] 8(88):5358 · [20] 7(12):4260–4269 · [23] 166(14):A3079 · [27] 14(1):e202501273 · [28] 167(11):110561 · [30] 10(116):7874 · [34] 11:76–85 · [35] 166(14):A3456–A3463.

---

## 15. 기법 용어 미니사전

| 용어 | 이 논문에서의 뜻 · 쓰임 |
|---|---|
| **Calendering (roll compaction)** | 두 롤 사이로 전극을 통과시켜 압축한다. 이 논문은 롤 **간극**으로 밀도를 제어했고 (60 °C · 0.54 m/min), 조건 이름은 목표 두께 감소 % 다. |
| **kintsugi (PFIB)** | FIB 단면을 내기 전에 in situ Pt 증착으로 전극 기공을 채워, BSE 영상에서 기공 (밝음) 과 CBD 를 가르는 방법 (ref 8). pore-back 인공물을 줄인다. |
| **PFIB-SEM** | Xe 플라스마 집속 이온빔 (여기서는 2.5 µA · 30 keV 로 폭 700 µm 트렌치) 과 SEM 을 한 장비에 둔 것. Ga FIB 보다 넓은 단면을 판다. |
| **micro-XCT** | X 선 단층 촬영. 이 논문은 1.2 mm 디스크로 기하 배율을 키워 복셀 610 nm 를 얻었다. AM 은 보이고 CBD 와 기공은 가르지 못한다. |
| **CBD (carbon–binder domain)** | 도전 탄소 + 결착제 (+ 나노기공) 의 혼합상. 이 논문은 '50 % 나노다공' 으로 가정해 이온 · 전자 모두 고유값의 10 %, 표면적은 AM–CBD 계면의 50 % 만큼 접근 가능하다고 둔다. |
| **SAMBA Segment** | 성긴 사람 표지로 학습하는 웹 분할 도구 (ref 12). 조건마다 분류기 하나. |
| **3D Weka Segmentation** | Fiji 의 학습형 화소 분류 (ref 2). XCT 2 상 분할에 썼다. |
| **ImageRep** | 영상 한 장의 2 점 상관에서 특성 길이 (CLS) 를 얻고, 상분율의 표본 크기 신뢰 구간을 예측하는 틀 (ref 9). Var(φ) ∝ (CLS²/A) φ(1 − φ). 분할 불확도는 다루지 않는다. |
| **CLS (characteristic length scale)** | 상분율 분산을 결정하는 상관 길이. 이 논문에서 SEM 은 70.3 → 46.0 화소 (4.58 → 3.00 µm). |
| **데이터 융합 (GAN)** | 고해상 2D (SEM 3 상) 와 저해상 3D (XCT 2 상) 를 함께 써서 고해상 3D 를 생성하는 적대 생성망 (ref 10). 조건마다 따로 학습. |
| **SliceGAN** | 2D 영상만으로 통계적으로 같은 3D 를 생성하는 GAN (ref 18). 국소 학습 창 밖의 장거리 배열을 구속하지 못한다 (Fig. 5). |
| **TauFactor 2** | GPU 기반 미세구조 분석 파이썬 도구 (ref 19). 정상 확산 풀이로 tortuosity factor 와 유효 전도도를 구하고, 다상 (상마다 다른 전도도) 을 다룬다. |
| **tortuosity factor (τ)** | D_eff = D ε/τ 로 정의되는 수송 (유속) tortuosity. 경로 길이 비 (기하 tortuosity) 와 다른 양이다. |
| **MacMullin 수 (N_M)** | N_M = D/D_eff = τ/ε. Table 1 의 분리막 'τ_sep ≈ 4.1' 이 이것이다 (0.39^−1.5). |
| **Bruggeman 관계** | D_eff = D ε^b (흔히 b = 1.5) → τ = ε^(1−b). 이 논문은 영상 τ 로 대체했다 (Tjaden ref 33 비판). |
| **경사 기반 표면적** | 복셀 경계면을 세면 표면적이 과대평가되므로 상 함수의 경사로 계면적을 추정하는 방법 (ref 11). |
| **a_s (접근 가능 표면적 밀도)** | (A_AM–pore + 0.5 A_AM–CBD)/V (Eq. 1). DFN 반응 항의 면적 밀도. |
| **SNOW 유역 분할** | ref 14 (Gostick, marker-based watershed) 방법에 기반한 입자 (영역) 분할. 평활 · 봉우리 억제 · 최소 크기 거름이 결과를 좌우한다. 약어 풀이는 원문에 없다. |
| **구형도 · 원형도** | 3D 구형도 (XCT · 부피 가중) · 2D 원형도 4πA/P² (SEM · 면적 가중). 원은 1. |
| **Saltykov 보정** | 2D 단면 크기 분포를 구형 가정으로 3D 분포로 되돌리는 입체학 보정. 이 논문은 민감도로만 썼다 (SI). |
| **DFN (Doyle–Fuller–Newman) / P2D** | 두께 방향 1D 다공 전극 + 각 위치의 구형 입자 반경 방향 확산을 푸는 연속체 전지 모델 (ref 13). |
| **PyBaMM / PyBOP** | 오픈소스 전지 모델 (ref 32) 과 그 매개변수 최적화 패키지 (ref 30). |
| **β (accessible active-material fraction)** | c_s^max = β c_s^theor 로 넣는 용량 정규화 상수. C/50 방전량에서 셀별로 계산한다. 이론 비용량 (≈278 mAh g⁻¹ [카드 산술]) 대비 실용 창 등이 섞여 있다. |
| **m⁺ (reference reaction rate)** | Butler–Volmer 교환 전류의 속도 상수. Cal30 Rep1 에서 맞춘 뒤 a_s R/(3φ) 로 조건별 보정한다. |
| **R_s (series resistance)** | 셀별로 맞춘 뭉친 직렬 저항. 옴 강하 + 선형 영역의 전하 이동 과전압 + 모델 불일치를 흡수할 수 있다. |
| **전압 성분 분해** | 모델 전압을 OCP · 농도 과전압 · 반응 과전압 · 옴 항 · 직렬 저항으로 나눠 쌓은 그림 (Fig. 10). |
| **many-particle DFN** | 입자 크기 분포를 위치마다 여러 입자로 푸는 DFN 확장 (Kirk et al., ref 21). 방전 끝 급락 불일치의 후보 해법으로 제안되었다. |
| **INNOV (ARTISTIC)** | 영상 · 생성 미세구조를 3D 전기화학 풀이용 메시로 바꾸는 도구 (ref 7). |

---

## 16. 인용 카드 · 메인 세션에 넘길 것

- **이 편을 인용한 litdb 카드 · 이 편이 인용한 litdb 카드**: 이번 실행에서는 `litdb/papers/*` 와 `INDEX.md` 를 볼 수 없어 확인하지 못했다. 메인 세션이 grep 할 후보 (참고문헌 그대로):
  - Kench & Cooper SliceGAN [18]
  - Dahari 2023 데이터 융합 [10]
  - Kench 2024 *Matter* [20]
  - Cooper 2022 kintsugi [8]
  - Dahari 2025 ImageRep [9]
  - Tjaden 2016 Bruggeman [33]
  - Zheng 2012 NMC111 캘린더링 [36]
  - Westphal 2017 저항률 [34]
  - Landesfeind & Gasteiger 2019 전해질 [23]
  - Kirk 2022 다입자 DFN [21]
- **다른 카드가 이 편을 인용한다면 돌려줄 답**:
  - (a) a_s · σ_eff 값은 Table 2 인지 Fig. 6 · 8 인지 밝힐 것 (§14 ①).
  - (b) R_s 를 접촉 저항으로 인용하지 말 것.
  - (c) τ 는 수송 tortuosity factor (CBD 10 % 포함) 이고 분리막 τ 는 MacMullin 이라는 것 (§14 ⑧).
  - (d) preprint 표지.
- **comparison_vs_ours**: 물성 4 축 표 (A 이온 · B 산화 · C 기계 · D 전자) 에는 **넣지 않는다** — 다른 계 · 다른 척도이고 우리 값과 짝이 없다. `🔧 방법 원전` 블록 후보:
  - ① 영상 수송 τ vs Bruggeman (+24–52 % · 압축할수록 커짐 · ε 기준 미상)
  - ② 대표성 = ImageRep CLS · 앙상블 평균
  - ③ 셀 하나 보정 + 셀별 R_s 하나 맞춤의 식별성 한계
- **DEM · MPM 압축 침대 표적 (properties 파일이 있으면)**: Table 2 두께 · 3 상 분율 · Fig. 7a 입경 분포 · AM 면적당 부피 보존 34.3–35.0 µm [카드 산술]. 롤 하중이 없으니 변위 제어로 맞춘다.

<!-- 끝 보고
slug: dahari2026_calendering_microstructure_rate_data_fused_imaging
크롭 11 장 (본 것 10 = fig_1–fig_10 / 안 본 것 1 = tab_2 · 표라서 PDF 글 층 p.19 로 읽음) · Table 1 은 추출기 공백 (p12 영역 없음) → 크롭 없이 PDF 글 층과 p.12 쪽 그림으로 읽음 · SI 미수령
핵심 값: τ 1.67 → 2.73 · φ_AM 0.377 → 0.562 · 두께 90.9 → 61.2 µm (Table 2) / 10C 상대 용량 Cal30 ≈0.18 vs Cal0 ≈0.02 [판독 Fig. 3] / R_s Cal0 16.08 Ω (Table 1) · Cal30 정규화 ≈0.19 [판독 Fig. 8]
원문 내부 불일치: ① a_s · σ_eff (· τ) 값 묶음 — Table 2 · 본문 (0.885 → 1.956 µm⁻¹ · 6.60 → 27.06 S/m) ↔ Fig. 6 평균 (≈0.60 → 0.895 · ≈4.2 → 28.4) · Table 1 (σ 4.6008 · τ 1.7011) · Fig. 8 비 / ② 두께 감소율 세 벌 (p.6 · p.16 · Fig. 8) / ③ Fig. 9 패널 표지가 Fig. 3 R1 값과 엇갈림 (판독) / ⑤ 입자 반경 Table 2 ↔ R̄_vol / ⑥ CBD 면적당 부피 +18–29 % (보존 위반) / ⑦ 28 µm '1/3 미만' 은 Cal0 · Cal10 만 / ⑧ Table 1 τ_sep = MacMullin, 전극 τ = tortuosity factor / 그 밖 ④ ⑨–⑭ (§14a)
남은 [미확인]: SI 전체 (XCT · kintsugi 조건 · 3D 다물리 수치 · A.3 유도 · SI 그림 1–3) · 조성 wt% · 롤 선하중/간극 · 수송량 평균 표준오차 · τ 계산 방향/ε 기준 · Zenodo 주소 · 논문 코드
못 한 것: SI 대조 · talks 인입 대기열 확인 · INDEX/comparison/properties 갱신 · git · 화소 판독은 크롭 해상도 한계 (오차는 절마다 적음)
INDEX 행 제안: | dahari2026_calendering_microstructure_rate_data_fused_imaging | [외부] · preprint · NMC111 캘린더링 4 단계 · kintsugi SEM + XCT GAN 융합 → TauFactor τ (1.67→2.73) · σ_eff · a_s → DFN (Cal30 보정 + 셀별 R_s 하나) · 비단조 율 특성은 R_s 가 흡수 · ⚠ Table 2 ↔ Fig. 6/8 값 묶음 불일치 | ✅ |
comparison_vs_ours: 물성 4 축 표에는 없음 (다른 계 · 짝 없음) · 🔧 방법 원전 블록에 'tortuosity — 영상 수송 τ vs Bruggeman +24–52 % (ε = 기공 + 0.5 CBD 가정 · 압축과 함께 증가)' · '대표성 = ImageRep CLS + 앙상블' · '셀별 R_s 하나 맞춤의 식별성 한계 (R_s ↔ 선형 BV 보상)'
-->
