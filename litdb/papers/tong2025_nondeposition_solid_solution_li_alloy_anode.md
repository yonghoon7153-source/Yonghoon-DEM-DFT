<!-- digest 2026-11-30 · OpenAI API (litdb-curator 절차)
     크롭 23장 = 본문 그림 5 + SI 그림 18 + 표 0. 첨부로 본 그림: Fig. 1–5, Fig. S1–S18 전부. 안 본 그림: 없음. 손 크롭 없음.
     쪽 표기: 본문 PDF p.1–8 = 인쇄 p.6207–6214. SI는 별도 PDF p.1–25(이하 SI p.); p.1 표지, p.2–4 방법, p.5 문헌, p.6–25 그림. SI p.18·20에는 제공된 글 층에 과학 본문이 없다.
     [인쇄]는 논문에 적힌 값, [판독]은 첨부 크롭 눈금 보간, [카드 산술]은 식을 명시한 환산. 우리 점착 에너지 수치는 싣지 않는다. -->

# A Nondeposition Solid-Solution Li Alloy Anode for Solid-State Batteries — Tong et al. (*ACS Energy Letters* **2025**, 10, 6207–6214)

> slug `tong2025_nondeposition_solid_solution_li_alloy_anode` · DOI `10.1021/acsenergylett.5c02665` · type `mixed` (합금·전지 실험 + DFT/AIMD 계면 모형) · PDF `litdb/inbox/c6. A_Nondeposition_Solid-Solution_Li_Alloy_Anode_for_Solid-State_Batteries.pdf` + `litdb/inbox/c6. Sup) A_Nondeposition_Solid-Solution_Li_Alloy_Anode_for_Solid-State_Batteries.pdf` · digested `2026-11-30` · status ✅
> elements: Li, Ga, P, S, Cl, Co, O, In, Al, Ge, Si
> methods: DFT, AIMD, XPS, Raman
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-30 · 메인 세션 대조 2026-11-30 (로컬 PDF 글 층 — a 6.6 → 6.8 Å · 5 MPa 일치 · D_Li · 그림 판독은 대조 안 함)

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **어떤 합금을 쓰는가?** | 금속 Li에 소량 Ga를 넣은 복합 음극이 아니다. **Li:Ga = 1:1 몰비**로 미리 만든 LiGa가 활물질이다. Li와 Ga 각 0.5 mol을 200 °C에서 2 h 가열·냉각한 잉곳에는 Ga·LiGa·Li가 함께 보인다. Ar에서 ZrO₂ 용기·볼로 400 rpm, 15 min 밀링한 뒤 단상 분말을 얻어 바인더·도전재 없이 압착했다. Fig. 1b의 **Ga → LiGa → Li₂Ga** 축은 Ga 출발 반쪽전지의 조성·용량 좌표이지 세 조성을 섞었다는 뜻이 아니다. | [인쇄] SI p.2; 본문 p.6208–6211, Fig. 1b, Fig. 2a–g. 질량비 환산은 §3a. |
| **어느 상에서 어떻게 저장하고, 어디서 석출로 넘어가는가?** | 저자가 정련한 출발상은 ordered cubic **Fd-3m**(원문 `FD-3m`), \(R_{\rm wp}=9.41\%\). Ga부터 합금화할 때의 두 상 구간을 건너뛰고 LiGa의 사면체 틈에 Li를 더 받는다는 해석이다. 리튬화 중 (111)·(220) 피크가 약해지며 저각으로 연속 이동한다. GITT 전위는 약 0.2 V vs Li⁺/Li에서 0 V 부근으로 내려가고 **약 35–36 h 이후 그림 자체가 ‘Depositing Region’**이다. 단상으로 취급한 구간과 모든 이용률에서의 무석출은 다른 주장이다. 정확한 고용한계 조성·자리별 점유율은 **원문에 없음**. | [인쇄] p.6208, 6210–6211, Fig. 1b, Fig. 3a–c, Fig. S4–S5. [판독] Fig. 3c의 경계선, 30–40 h 눈금 사이 ±1 h. |
| **Li는 얼마나 빨리 이동하는가?** | LiGa 전극 GITT로 \(D_{\rm Li}=\frac{4L^2}{\pi\tau}(\Delta E_s/\Delta E_\tau)^2=\mathbf{3\times10^{-8}}\ \mathrm{cm^2\,s^{-1}}\). **합금의 전기화학적 유효 확산계수**이지 LPSC의 자기확산계수나 AIMD 결과가 아니다. Fig. S18b는 압력을 가하면 낮아지는 전기저항률 곡선으로, **5.9 MPa에서 0.078**, 인쇄 단위 `ohm cm⁻¹`. 통상 저항률 단위와 다르다. 이온전도도, 전달수, 활성화에너지, GITT에 넣은 \(L,\tau\) 개별값은 **원문에 없음**. | [인쇄] Fig. S18a,b, SI p.25; Fig. 3c, p.6210–6211. 단위·환산 제한 §10. |
| **부피 변화는 얼마인가?** | 본문 격자상수 **6.6 → 6.8 Å**. 입방 단위셀로 환산하면 선팽창 약 **3.0%**, 체적팽창 약 **9.4%**. 전극 전체가 그만큼 부풀었다는 실측은 없다. Fig. 3b 오른쪽 축에서 읽는 시작점은 본문과도 다르다. **280–1090 μm는 서로 다른 질량으로 만든 펠릿의 초기 두께 범위**이지 한 펠릿의 사이클 팽창이 아니다. | [인쇄] p.6211; Fig. 2h, p.6209. [카드 산술] \(6.8/6.6-1\), \((6.8/6.6)^3-1\). [판독] Fig. 3b 대조 §5.2·§10. 전극의 충·방전 \(\Delta V/V\)는 [미확인]. |
| **얼마나 눌러야 하는가?** | **성형**: LiGa·LPSC·LIC 펠릿은 지름 10 mm 봉 사이에서 3 tons. **셀 조립**: 대칭·반쪽·완전전지를 5 MPa로 누른 뒤 Swagelok에 조립. **적층압 비교**: 0 MPa(soft contact)에서는 200 h 전 단락, 5·10·20 MPa에서는 모두 200 h 이상 안정. 저자는 무가압에서 격자 리튬화 부족과 Li 석출을 *가능한 원인*으로 든다. 5 MPa가 보편적 임계압이라는 자료도, 6000 h 동안 압력을 실측한 이력도 없다. | [인쇄] SI p.2–3, Fig. S17a,b 및 설명(SI p.24). [판독] 0 MPa 전압 붕괴 약 175 ± 5 h. [카드 산술] 3 metric ton-force라고 가정할 때 성형 공칭압 약 375 MPa(§4). |
| **합금 구동력은 무엇이며 W_ad 보고서 §7에 무엇을 쓸 수 있는가?** | Li 금속을 표면에 새로 만드는 경로와, 이미 있는 LiGa 격자 안으로 Li를 넣는 경로가 경쟁한다. Li 기준 **양의 삽입 전위**는 평형에 가까운 조성에서 합금 내 Li 화학퍼텐셜이 금속보다 낮다는 근거다. 예를 들어 0.2 V를 평형값으로 간주하면 그 조성에서 금속 → 합금 이동은 약 **−0.2 eV/추가 Li**이다. 고용이 진행되어 전위가 0 V에 접근하면 이 열역학적 이점도 작아진다. **이는 벌크 합금화의 부분 자유에너지이지 계면을 떼는 일 \(W_{\rm ad}\)가 아니다.** LiGa 형성에너지, 혼합엔탈피, 흡착에너지, 핵생성 장벽, 접착·박리 에너지는 **원문에 없음**. | [인쇄] p.6207–6208, 6211, Fig. 1b, Fig. 3b–d. [카드 산술] \(\mu_{\rm Li}^{\rm alloy}-\mu_{\rm Li}^{\rm metal}=-F E_{\rm eq}\approx-19.3\ \mathrm{kJ\,mol^{-1}_{Li}}\) at 0.2 V; 논문 DFT 값 아님. [미확인] \(W_{\rm ad}\), J m⁻². |
| **계산 함수·셀·값은?** | **CASTEP, LDA/CA-PZ**, norm-conserving pseudopotentials, 평면파 500 eV, Γ점, conjugate gradient·Pulay mixing. **LiGa(111)/Li₆PS₅Cl(111)** 정적 접촉 계면, 개회로 해석. NVT·Nosé, 총 1 ps·step 50 fs. 온도 **300/450/600 K**(본문·그림) 대 **300/450/650 K**(SI 방법). 볼 수 있는 출력은 원자배치, 약 **2 Å**의 P–S RDF 띠, 모의 XRD이다. 계면 원자수·격자벡터·면적·종단·S/Cl 배열, 정량 반응/접착 에너지는 **원문에 없음**. | [인쇄] SI p.3–4; p.6212–6213, Fig. 5e, Fig. S8–S16. [카드 산술] \(1000/50=20\) step(방법 표기 그대로일 때). |

## 1. 한 줄 요약

**LiGa를 미리 단상으로 만들고 합금이 Li를 더 받아들일 수 있는 구간에서 구동하면, Li₆PS₅Cl(LPSC)과 맞닿은 면에 금속 Li를 반복 석출시키지 않고 전하를 저장할 수 있다.** 가장 강한 근거는 리튬화 중 회절 피크의 연속 이동과 가압한 LiGa 대칭전지의 장기 구동이다. 반대로 Fig. 3c의 석출 구간과 Fig. S17의 무가압 단락은 이 기전을 **조성·접촉·전류에 조건부인 저장 방식**으로 한정한다.

## 2. 메타 / 동기 / 질문

| 저자 | 저널·서지 | 계·유형 |
|---|---|---|
| Zhaoming Tong, Shuhao Wang, Xinqi Wei, Yanpeng Guo, Haoyue Liang, Xingguo Zhong, Xizheng Liu, Tianyou Zhai, **Huiqiao Li**(교신) | *ACS Energy Lett.* **10**, 6207–6214 (2025), Letter. DOI `10.1021/acsenergylett.5c02665`. [인쇄] p.6207: 접수 2025-08-20, 수정 09-24, 수락 11-06, 출판 11-14. | 주계 LiGa/Li₆PS₅Cl; 대조 Li 금속, Li₃.₄Si, 개념 비교 LiIn. LiCoO₂ 완전전지 및 Li₃InCl₆·LAGP·PEO 대칭전지. 합성·구조·전기화학 + 계면 AIMD. |

Huazhong University of Science and Technology 및 Jianghan University 연구. 저자는 competing financial interest가 없다고 명시하며, 기초 데이터는 합리적인 요청 시 교신저자로부터 받을 수 있다고 한다([인쇄] p.6213; 소속 SI p.1). 외부 원자료를 받은 것은 아니다.

**설계 질문.** Li 금속은 낮은 전위와 높은 용량을 주지만 stripping 때 빈틈, plating 때 불균일한 금속·응력·전해질 환원면을 만들 수 있다. 반대로 흑연은 격자 내 저장이지만 용량이 제한되고, 여러 합금은 금속 Li 석출을 피하더라도 다단 상전이와 팽창을 겪는다. 저자가 소환하는 비교 용량은 흑연 **372**, Li 금속 **3860 mAh g⁻¹**([인쇄] p.6207; 이 연구에서 측정한 값 아님). 제안은 **Ga 원소에서 매번 다상 반응을 시작하지 말고, LiGa부터 출발해 낮지만 0 V보다 높은 전위에서 고용시키자**는 것이다. Fig. 1a의 비용·성형성·용량·기전은 선택 기준이지 비용이나 셀 에너지밀도를 측정한 결과가 아니다.

## 3. 핵심 수치 총정리

### 3a. 합금·펠릿·용량의 기준 질량

- **배합:** [인쇄] Li:Ga = 1:1 mol, SI p.2. [카드 산술] 공칭 LiGa의 Li는 \(6.94/(6.94+69.72)\approx9.1\) wt%, Ga는 약 90.9 wt%. 부피분율이나 실제 조성 분석 오차는 [미확인].
- **용량 기준:** [인쇄] Fig. 1b의 축은 Ga 0, LiGa 385, Li₂Ga 770 mAh g⁻¹. [카드 산술] Ga 1 mol당 전자 1 mol이면 \(26.80\ {\rm Ah}/69.72\ {\rm g}\approx384\ {\rm mAh\,g^{-1}_{Ga}}\); **초기 LiGa 질량당** 추가 Li 하나는 \(26.80/76.66\approx350\ {\rm mAh\,g^{-1}_{LiGa}}\). 770을 완성 LiGa 음극의 가역 비용량으로 인용하지 않는다.
- **형태:** [인쇄] 잉곳 균열 약 100–200 μm(SI p.6, Fig. S1 설명), 밀링 분말 약 10–20 μm(본문 p.6209), 약 10–30 μm(SI p.7, Fig. S2 설명). 냉각만 한 잉곳의 다상 XRD와 분말의 단상 XRD는 서로 다른 시료다.

| LiGa 질량 [인쇄] | 초기 두께 [인쇄] | 밀도 막대 [판독] | 가용 총용량 Fig. 2i | 탈리튬 종점 Fig. S3 [판독] |
|---:|---:|---:|---:|---:|
| 80 mg | 280 μm | ≈95% | 27.0 mAh [인쇄, 본문·SI 설명] | ≈21 mAh |
| 100 mg | 380 μm | ≈93% | ≈31 mAh [판독] | ≈30 mAh |
| 120 mg | 470 μm | ≈92% | ≈36 mAh [판독] | ≈37 mAh |
| 160 mg | 670 μm | ≈85% | ≈45 mAh [판독] | ≈42–43 mAh |
| 240 mg | 1090 μm | ≈71% | 62.4 mAh [인쇄, 본문·SI 설명] | ≈62 mAh |

근거: Fig. 2h,i, p.6209–6210; Fig. S3a–e, SI p.8. [판독] 막대는 20% 눈금에서 ±1–2%p, Fig. 2i는 20 mAh 눈금에서 점 중심 ±1 mAh, Fig. S3는 1 V 부근의 수직 종단을 20 mAh 눈금으로 보간해 ±1 mAh. [인쇄] 본문은 밀도 71% 이상, 면적용량 **34–79 mAh cm⁻²**라고 한다(p.6208–6209). [카드 산술] Ø10 mm의 \(A=\pi(0.5\ {\rm cm})^2=0.7854\ {\rm cm^2}\); \(27.0/A=34.4,\ 62.4/A=79.5\ {\rm mAh\,cm^{-2}}\). **저장 가능한 두꺼운 펠릿 총량**과 장수명 시험의 **반주기당 통과량**은 다르다.

### 3b. 셀별 결과 — 최고전류와 최장수명은 서로 다른 시험

| 셀·비교 | 조건과 결과 | 근거 |
|---|---|---|
| LiGa \| LPSC \| Li, 전위·구조 | 시작 약 0.2 V vs Li⁺/Li, 리튬화에 따라 0 V 접근. 단면을 비교한 전류밀도 0.1, 0.2, 0.5, 1.0 mA cm⁻²; 전극 쪽 Ga/O 분포와 치밀한 경계. | [인쇄] p.6210–6211, Fig. 3b–d. O는 Li 직접 검출이 아님. |
| LiGa \| LPSC \| LiGa, 전류 계단 | **7.1 mA cm⁻²에서 약 689 mV 분극**으로 구동. 저자 표현 CCD “exceeding 7.1”; 관측상 **견딘 전류의 하한**. Li \| LPSC \| Li의 저자 보고 CCD **0.9 mA cm⁻²**. | [인쇄] p.6207–6208, 6211, Fig. 3e₂,f₂. |
| 같은 계, 장시간 | **0.1 mA cm⁻²·0.1 mAh cm⁻²**에서 LiGa **6000 h 이상**, 분극 **140 mV**. Li 금속 대조는 초록에 **450 h**. | [인쇄] p.6207, 6212, Fig. 5a; 대조 곡선 종점 판독은 §5.4. [카드 산술] 반주기 \(Q/j=1\) h. |
| LiCoO₂ \| LPSC \| LiGa | LiGa 약 **3.9 mAh, 61 μm**, 양극 약 **2.8 mAh, 176 μm**, **N/P 1.4**, LiCoO₂ **25.0 mg cm⁻²**. [카드 산술] \(3.9/2.8=1.39\). | [인쇄] p.6211–6212, Fig. 4a,d,e. 두꺼운 펠릿 시리즈와 별도. |
| 완전전지 율속·임피던스 | **3.0–4.2 V**, 약 **0.35 → 7.13 mA cm⁻²**(약 0.1 → 2.0 C), 본문 면적용량 약 **3.5 → 0.9 mAh cm⁻²**, 저전류 복귀 시 **3.4 mAh cm⁻²**. 완전전지 임피던스 LiGa **약 130 Ω**, Li **약 550 Ω**. | [인쇄] p.6211–6212, Fig. 4b–d. \(1\,{\rm C}\) 기준 용량 140 mAh g⁻¹. 최고율속 그림과 환산 차이 §10. |
| 완전전지 수명 | LiGa: **0.2 C, 0.71 mA cm⁻²**, 240 cycle에서 **2.6 mAh cm⁻²**. Li 대조: 본문은 **0.1 C에서 1.1 mAh cm⁻²**, Fig. S6 안에는 **0.35 mA cm⁻²**, SI 설명은 **0.2 C, 0.71 mA cm⁻², 60 mAh g⁻¹**. | [인쇄] p.6212, Fig. 4e, Fig. S6 및 SI p.11 설명. 동일 전류의 정량 개선율로 쓰지 않는다. |
| 다른 고체전해질 | Li₃InCl₆(LIC), Li₁.₅Al₀.₅Ge₁.₅(PO₄)₃(LAGP), PEO 전해질에서 **0.1 mA cm⁻²·0.1 mAh cm⁻²** 비교. 각 계에서 LiGa 전압 이력이 Li보다 오래 지속. | [인쇄] p.6212–6213, Fig. 5f–h. 시간창 실독 §5.4; 세 계가 모두 6000 h라는 뜻이 아니다. |

### 3c. 있는 물성과 없는 물성

| 물성 | 원문이 실제로 제공한 것 |
|---|---|
| Li 수송 | [인쇄] \(D_{\rm Li}=3\times10^{-8}\ {\rm cm^2\,s^{-1}}\), **LiGa의 GITT**, Fig. S18a. LPSC 벌크 \(D\), \(\sigma_{\rm ion}\), \(E_a\), LiGa 조성별 \(D(x)\), tracer \(D\)는 [미확인]. |
| 전자 수송 | [인쇄] Fig. S18b 압력 의존 “Resistivity”; 수치·단위 문제 §0·§10. “dual conductivity”는 저자의 기능적 설명으로, 이온·전자 부분전도도를 각각 절대 측정한 표는 없다. |
| 기계 | [인쇄] 격자상수 변화, 펠릿 두께·밀도, 적층압 비교. \(E,B,G,C_{ij}\), 항복강도 수치, 전극 operando 팽창, 잔류응력, 접촉면적 분율은 [미확인]. |
| 안정성·전자구조 | 계면 시간 이력·XPS·모의 RDF/XRD는 있음. LPSC 환원/산화 onset, grand-potential 평형창, LiGa/LPSC 반응 자유에너지, DOS·gap·VBM/CBM은 [미확인]. **완전전지의 4.2 V cutoff는 전해질의 산화 onset이 아니다.** |

## 4. 재료 & 방법 — 재현에 필요한 조건

**합금.** [인쇄] SI p.2, p.6208–6209: stainless steel crucible, Li·Ga 각 0.5 mol, 200 °C·2 h, 냉각. 본문은 용융 Li에 Ga를 넣고 냉각한 잉곳이 미반응 원소를 포함한다고 기술한다. 액체 표면장력 차이(Ga 최대 700, Li 380 mN m⁻¹)는 저자가 문헌에서 가져온 설명이지 이 잉곳에서 측정한 값이 아니다(p.6208). ZrO₂ pot/balls로 400 rpm·15 min, Ar 분위기. 분말을 Ø10 mm stainless steel rods 사이에서 3 tons 냉간 성형. Li/Ga 순도·제조사, 볼/분말 질량비, 실제 밀링 온도, 유지압 시간, 탈형 후 두께 측정 하중은 [미확인].

**전해질.** [인쇄] SI p.2:

- Li₆PS₅Cl, Li₃InCl₆, LAGP 분말은 Shenzhen Kejing Star Company 구매. LPSC와 LIC는 각각 Ø10 mm 봉에서 3 tons 냉간 성형. 전해질 분말 입도·등급·실측 벌크밀도·각 전해질 이온전도도는 [미확인].
- LAGP는 graphite die/paper에 넣고 진공 SPS, **50 MPa**, 승온 **50 °C min⁻¹**, **900 °C·5 min**, 냉각 **10 °C min⁻¹**, 이후 사포 연마로 잔류 흑연 제거. 이 압력은 **소결압**이다.
- PEO(Aladdin, MW 600 000)와 LiTFSI, 원문 몰비 **16:1**, acetonitrile에서 밤새 교반, Teflon에 도포, **25 °C** 건조 후 **60 °C·24 h** 진공 건조. 몰비 기호를 EO:Li로 따로 정의하지는 않는다. 막 두께·시험 시 온도는 [미확인].

**전지 제작.** [인쇄] SI p.3: 대칭전지는 양쪽 전극을 SSE 양면에, 반쪽전지는 LiGa와 Li foil을 서로 반대편에 붙인다. LiCoO₂:LPSC:VGCF(Kelude Co., Ltd) **질량비 1:1:0.1**, 수분간 손 분쇄 후 양극을 Ø10 mm 봉에서 3 tons 냉간 성형. LPSC 양면에 양극과 LiGa를 붙이고, 샌드위치에 **5 MPa**를 가한 뒤 Swagelok에 조립. [카드 산술] 양극 혼합물 내 질량분율 \(1/2.1:1/2.1:0.1/2.1\) = 약 **47.6:47.6:4.8 wt%**. 25 mg cm⁻²는 혼합물 전체가 아니라 **LiCoO₂** 로딩이다(Fig. 4d,e). LiGa 음극 쪽에는 별도 바인더·도전재가 없다(p.6211). 전극 간 접착층·보호층을 새로 코팅하지 않았다. 각 Li foil 두께, Swagelok에서의 압력 완화·유지 방식, 충방전 온도는 [미확인].

**힘과 압력.** [카드 산술, SI p.2–3] \(3000\,{\rm kg}\times9.81\,{\rm m\,s^{-2}}/[\pi(0.005\,{\rm m})^2]\simeq375\,{\rm MPa}\)는 *3 tons를 metric ton-force로 보고 전 면적에 균일 분포시킨* 성형 공칭압이다. 논문이 보고한 5 MPa 셀 조립압, Fig. S17의 stack pressure, Fig. S18b에서 분말/전극 저항률을 읽은 압력은 서로 다른 조건이다.

**측정.** [인쇄] SI p.2–3: Land system 충방전; EIS Solartron SI 1260·SI 1287, **10 MHz–0.1 Hz, AC 10 mV**. FEI Quanta650 SEM/EDS; XPS AXIS-ULTRA DLD-600W, C 1s **284.6 eV** 기준. Li 관련 시료 Ar glovebox 준비·밀폐 이송. Raman은 Alpha 300 RAS(WITec), 633 nm 여기로 방법에 적혀 있으나 이 자료에는 Raman 스펙트럼·피크 해석이 없다. XRD/Rietveld·in situ XRD·GITT 사용은 본문과 그림에서 확인된다. 회절 파장·정련 소프트웨어, GITT pulse/rest 세부표, EIS 등가회로·분리된 계면저항, 반복셀 수·산포는 [미확인].

## 5. 결과 — 그림의 관측값과 저자 해석

아래 [판독]은 첨부 크롭의 인접 눈금 사이에서 선·점 중심을 보간한 근삿값이다. 사진 스케일바를 입도분포나 계면 두께의 정밀 측정치로 바꾸지 않았다.

### 5.1 Ga 출발 반응, 밀링 전후, 성형·탈리튬 — Fig. 1–2, Fig. S1–S5

**Fig. 1a,b (p.6208).** a는 정성 비교다. LiIn의 높은 전위·낮은 용량과 Li의 0 V·높은 용량 사이에 LiGa를 놓고 “Appropriate potential (0.2 V)”를 표시한다. b는 **Ga \| LPSC \| Li**의 전압–용량이다. [판독] 전압 0.2 V 눈금, 아래 Ga/LiGa/Li₂Ga 좌표로 보간하면 Ga 쪽에서 약 **0.79 V**, 약 **100 mAh g⁻¹**에서 첫 급락, **0.56–0.58 V** 구간을 지나 385 mAh g⁻¹ 근처에서 다시 급락한다. LiGa를 지난 약 **410 mAh g⁻¹** 부근에서 **0.05 V 안팎**, Li₂Ga 쪽 말단에서 **0 V 부근**(전압 ±0.02–0.03 V, 용량 ±15–25 mAh g⁻¹). 따라서 논문의 “0.2 V”는 전 구간의 수평 plateau가 아니다. [인쇄] 삽화의 Ga는 **40 °C 액체**로 연속막이 안 되고 **20 °C 고체**로 판이 깨진다. 본문 설명은 융점 29 °C, 액체 예를 30 °C로 든다. 오른쪽 “Energy Density via Cathodes (%)” 축은 별도 완전전지 에너지밀도 실측 곡선이 아니다.

**Fig. 2a–g (p.6209), Fig. S1–S2.** [판독] 2θ 20° 눈금 기준, 잉곳에는 약 **31°, 45–46°, 58°, 64°** 부근 등에 여러 표지가 있고, 밀링 후 가장 큰 선은 약 **25°, 42°, 49°**로 바뀐다(±1°). [인쇄] 잉곳에는 Ga·LiGa·Li, 분말에는 LiGa 참조 `00-003-0961`을 붙였다. 잉곳 단면/표면은 갈라지고 Ga 맵이 불균일하며, 분말과 다시 누른 펠릿의 Ga 맵은 더 균일하다. Fig. S1의 100 μm 바와 Fig. S2의 25 μm 바는 각각 거친 균열과 미세화된 입자의 길이 척도다. **EDS의 두 번째 맵은 O**이며 Li 정량 맵이 아니다. 관측은 “밀링 후 XRD·입자 규모 조성이 균질해졌다”까지이고, “모든 원자가 균일 혼합”은 저자 해석이다.

**Fig. 2h–j, Fig. S3.** 질량별 두께·밀도·용량은 §3a 표. Fig. 2j에서 [인쇄] 같은 80 mg 비교의 선행 용량 표지는 **27 mAh**, 되돌려 얻는 표지는 **LiGa 20 mAh, Li₃.₄Si 12 mAh**이다. [판독] 두 리튬화 선은 초기 약 0.3 V에서 각각 0 V 부근으로 내려가고, 역방향에서는 약 0.15–0.2 V부터 올라 **1.0 V** 근처에서 끝난다(0.5 V 눈금, ±0.04 V). 비교 포인트는 20 → 12 mAh로 *한 LiGa 펠릿이 감쇠했다*는 것이 아니라 **동일 질량에서 소재별 회수량이 다르다**는 것이다.

Fig. S3a–e는 각각 한 개의 탈리튬 곡선이다. [판독] 0–0.5–1.0 V 눈금 기준, 시작전압은 질량 순으로 대략 **0.17, 0.22, 0.22, 0.22, 0.22 V**(±0.03 V). 약 **18, 28, 34, 40, 58–60 mAh**에서 완만한 상승이 가팔라져 §3a의 종점에 이른다(20 mAh 눈금, 꺾임 ±2 mAh). Fig. S3a의 80 mg 종점은 Fig. 2i/설명의 27보다 Fig. 2j의 회수량 20에 가깝다. 서로 다른 곡선에 같은 용량 정의를 소급하지 않는다.

**Fig. S4–S5 (SI p.9–10).** S4는 Li/Ga 두 원소의 ordered cubic 단위셀 모식도이지 리튬화 중 자리별 점유를 측정한 그림이 아니다. S5는 **계산 회절도**다. [판독] 2θ 20° 눈금에서 강한 세 피크는 **25°, 41.5°, 49°**(±0.7°), 약한 피크가 약 **60°, 66°, 75–81°**에도 있다. 가장 강한 피크를 1로 놓고 그림 높이를 비교하면 둘째 약 **0.69**, 셋째 약 **0.30**(±0.04, 임의강도). 실험 정련은 Fig. 3a에 있다.

### 5.2 단상 리튬화의 증거와 끝 — Fig. 3, Fig. S18

**Fig. 3a,b (p.6210).** Rietveld의 관측·계산 피크 위치가 대체로 겹치고 아래에 잔차와 Bragg 위치가 있다([인쇄] \(R_{\rm wp}=9.41\%\)); 대표 위치는 Fig. S5와 같은 세 피크다. in situ 패널 b에서는 용량이 증가할 때 **새로운 일련의 강한 선으로 교체되기보다는 원래 피크가 약해지며 저각으로 움직인다**. [판독] 해당 창의 1° 눈금으로 (111) 약 **25.2 → 25.0°**, (220) 약 **41.5 → 41.2°**(띠 중심 ±0.1–0.2°). 용량축 약 **50, 150, 250 mAh g⁻¹**의 가로 점선에서 전압은 대략 **0.16, 0.14, 0.11 V**, 상단에서는 약 **0.06–0.08 V**(0.1 V 눈금, ±0.02 V). 오른쪽 \(a\) 축은 **왼쪽이 큰 값**이다. 6.0–6.3–6.6–6.9 Å 눈금으로 하단 점무리는 대략 **6.2 Å**, 중간은 **6.2–6.4 Å**, 상단은 **6.7–6.8 Å**(±0.07–0.1 Å). 증가 방향은 본문과 같지만 본문 [인쇄] **6.6 → 6.8 Å**와 시작값이 맞지 않는다. §0의 체적 환산은 **본문값만** 사용했다.

**Fig. 3c,d.** [판독] GITT(0.1 V·10 h 눈금)는 초기 **0.22 V** 안팎, 10 h 부근 약 **0.07–0.10 V**, 20 h 부근 펄스 하단 **0 V 안팎/약간 아래**, 휴지 상단 **0.03–0.04 V**, 약 36 h 후 휴지 상단도 **거의 0 V**(±0.01 V, ±1 h)다. 작동 중 음전위 펄스와 휴지 전위는 구분해야 한다. 저자는 경계 전을 고용, 뒤를 석출 영역으로 명명한다.

| Fig. 3d 계열 [인쇄] | 초기 구간 최고/상단 [판독] | 단면 채취 표지 부근의 전압 [판독] | 0 V 부근 도달 용량 [판독] |
|---|---:|---:|---:|
| 0.1 mA cm⁻² | ≈0.23 V | d₁ ≈0.16 V | ≈4.1 mAh cm⁻² |
| 0.2 mA cm⁻² | ≈0.14–0.15 V | d₂ ≈0.12 V | ≈4.0–4.1 mAh cm⁻² |
| 0.5 mA cm⁻² | ≈0.10–0.11 V | d₃ ≈0.07 V | ≈4.0 mAh cm⁻² |
| 1.0 mA cm⁻² | ≈0.09 V | d₄ ≈0.04 V | ≈3.7 mAh cm⁻² |

1 mAh cm⁻²·0.1 V 눈금 보간(±0.1 mAh cm⁻², ±0.01 V). 단면 표지는 **약 2 mAh cm⁻² 전후**로 말단보다 이르다. [인쇄] d₁–d₄ SEM 바 50 μm, Ga/O 매핑. 전류를 올려도 선택된 단면에 뚜렷한 추가 금속층이 보이지 않고 경계가 유지된다. 이것이 **모든 깊이·모든 시점에서 Li⁰가 0**임을 검출한 것은 아니다.

**Fig. 3e,f.** e₁은 다상 Li@LiₓGa에 국소 석출하는 모식도, f₁은 LiGa 결정립 안으로 들어가는 모식도다. **실제 e₂ 대조 곡선의 라벨은 Li \| LPSC \| Li**이다. [판독] e₂는 초기 거의 0 V에서 출발해 약 **50 h**에는 수십–100 mV 규모, 약 **90–98 h**에는 큰 비대칭 피크와 **1 V를 넘는 방향의 전압 급등** 후 종료한다(50 h·1 V 눈금, ±3 h·0.05–0.1 V). f₂는 계단 전류에 따라 양·음 전압 진폭이 함께 커지고, 약 **50, 100, 150 h**에서 진폭이 각각 **0.1, 0.25–0.35, 0.45–0.55 V** 규모, **200 h 이후까지** 왕복 파형이 남는다(같은 눈금·오차). 정량 말단은 [인쇄] **약 689 mV at 7.1 mA cm⁻²**. 고전류에서 분극이 사라졌다는 자료가 아니다.

**Fig. S18a,b (SI p.25).** a의 전압 계열은 Fig. 3c와 같은 형태이며 GITT 식과 \(D\)가 그림 안에 인쇄돼 있다. \(L\)은 식의 유효 확산 길이, \(\tau\)는 펄스 시간, \(\Delta E_s\)와 \(\Delta E_\tau\)는 각각 준평형 전압 변화와 펄스 전압 변화다. 개별 입력과 조성별 fit은 주어지지 않는다. b는 압력 증가 초기에 급락한 뒤 완만해진다. [판독] 5 MPa·세로 0.1 눈금에서 약 **2 MPa: 0.175**, **4 MPa: 0.10**, **10 MPa: 0.055**, **20 MPa: 0.037**, **30 MPa: 0.028**(±0.003–0.006, 축 단위 그대로). 중간의 **0.078 at 5.9 MPa**는 [인쇄]. 입자 접촉이 더 좋아지는 효과와 결정 고유 전도 성분을 따로 피팅하지 않았다.

### 5.3 LiCoO₂ 완전전지 — Fig. 4, Fig. S6

**구조.** Fig. 4a에서 Ga–S–Co 맵은 차례로 음극–LPSC–양극 층 위치를 구분한다. [인쇄] SEM 바 **400 μm**, N/P = 1.4. 모식도에는 multi-step pellet press와 one-step powder press를 나란히 그렸지만, SI p.3의 실험 레시피는 성형한 펠릿을 붙여 최종 가압하는 순서다. 모든 성능점이 one-step 공정이라는 근거는 없다.

**임피던스.** Fig. 4b의 Nyquist 좌표는 Ω이지 Ω cm²가 아니다. [판독] 150 Ω 눈금으로 Li 셀은 고주파 쪽 작은 \(Z'\)에서 시작해 호의 꼭대기 \((Z',-Z'')\) 약 **(290–320, 165–185) Ω**, 오른쪽 **(610–630, 100–125) Ω** 부근까지 이어진다. LiGa 셀은 **원점 근처 → (60–80, 35–45) Ω → (145–155, 10–20) Ω** 규모(가로 ±15–20 Ω, 세로 ±10 Ω). 호의 폭이 작아진 것은 관측이지만 전 셀 임피던스를 단일 LiGa/LPSC 접촉저항으로 식별한 것은 아니다.

**율속.** Fig. 4c,d [인쇄] 전류밀도는 **0.35, 0.71, 1.78, 2.67, 3.56, 5.35, 7.13 mA cm⁻²**. [판독] c에서 3.0 V cutoff와 만나는 비용량 및 d의 각 전류 묶음은 순서대로 대략 **139–140, 135–137, 120–124, 95–98, 71–74, 43–46, 26–30 mAh g⁻¹**(c 가로 70 mAh g⁻¹, d 세로 70 mAh g⁻¹ 눈금, ±3 mAh g⁻¹). 전류를 높이면 전압곡선이 아래로 처져 cutoff를 더 일찍 만나고, 저전류 복귀 시 약 **135–137 mAh g⁻¹**로 회복한다. 양극 질량 기준을 유지해야 면적용량과 비교할 수 있다(§10).

**수명.** Fig. 4e [판독] LiGa 셀의 방전용량이 시작 **약 140**, 80 cycle **약 130**, 160 cycle **약 116–119**, 240 cycle **약 104–108 mAh g⁻¹**로 완만히 감소한다(80 mAh g⁻¹·80 cycle 눈금, ±3 mAh g⁻¹). 우측 축 쿨롱효율은 대부분 **100% 부근**(±1–2%p). Fig. S6의 Li 셀은 시작 **약 134–138**, 80 cycle **약 103–107**, 160 cycle **약 73–77**, 240 cycle **약 60–62 mAh g⁻¹**(동일 판독 오차); 효율은 역시 대부분 100% 근처다. **효율≈100%와 가용량 유지가 같은 것은 아니다.** 대조군 조건 표기 차이는 §10.

### 5.4 장수명·전해질 범위·압력 — Fig. 5, Fig. S7, Fig. S17

**Fig. 5a,b (p.6212).** [인쇄] LiGa 대칭전지 장수명 조건은 반주기 0.1 mAh cm⁻²·0.1 mA cm⁻². [판독] 1100–1106 h 확대창에서는 약 **−0.10 ↔ +0.10 V**, 5500–5506 h에서는 대략 **−0.13~−0.14 ↔ +0.12~+0.13 V**(확대축 0.1 V 간격, ±0.01–0.02 V); 파형은 남고 분극은 약간 커진다. Li 대조의 회색 띠는 초기에 이미 수백 mV, 끝에서는 음방향 약 **−1 V** 규모이며, 0–1100 h 눈금의 약 1/3 위치(**약 380 ± 30 h**)에서 끊긴다. 초록의 450 h와 구분한다. Fig. 5b는 문헌 비교 **거품도**다. [판독] 가로 용량 0–4–8 mAh cm⁻², 세로 수명 로그축 \(10^2,10^3,10^4\) h. 이 연구 표지는 가로 **약 7.1 ± 0.3**, 세로 **약 (5–6)×10³ h**; 비교점에는 **약 1 mAh cm⁻²·400 h**, **약 3–4 mAh cm⁻²·1000–1200 h** 등이 있다(로그축 ±0.1 decade). 크기는 전류, 색은 “Polarization (%)”이나 정규화 분모는 [미확인]. **이 요약 거품의 x값·크기·y값이 하나의 동시 운전점은 아니다.** 6000 h 원곡선의 반주기 용량은 0.1이다.

**Fig. 5c,d와 Fig. S7.** [판독] 40 Ω 눈금으로 대칭셀 초기 Nyquist 호는 대략 \(Z'\) **20 → 45–55(꼭대기) → 80–85 Ω**, 6000 h 후 **25–30 → 50–60 → 90–100 Ω**, \(-Z''\) 최고는 둘 다 **약 15–22 Ω**(±5–8 Ω). SEM/EDS에서는 초기와 순환 후 모두 Ga가 있는 바깥층과 S가 있는 안쪽층의 경계가 보인다([인쇄] 바 500 μm). Fig. S7의 초록은 초기, 파랑은 순환 후다. [판독] 5 eV 눈금에서 Li 1s는 양쪽 모두 **약 55 eV** 주봉과 **59–60 eV** 쪽 약한 구조, Ga 3d는 **약 24–25 eV**의 넓은 봉과 **20–21 eV** 인근 약한 구조, S 2p는 **약 168–170 eV**의 주봉, **165–166 eV**에서 강도 하락, 더 낮은 결합에너지 쪽 약한 꼬리를 보인다(넓은 봉 중심 ±0.5–1 eV). 순환 후 대체로 유사한 선형이라는 것이 근거다. 세로 오프셋·임의강도 곡선이므로 원소량이나 Li₂S 부피분율을 읽을 수 없다.

**Fig. 5f–h.** [판독] 각 패널은 LiGa(하늘색)와 Li(회색)를 같은 시간축에서 비교한다.

| 전해질 | Li 대조 이력 | LiGa 이력 | 눈금·판독 한계 |
|---|---|---|---|
| LIC | 시작 수 h 내에 음방향 약 −0.3 V까지 벗어나며 곧 종료 | 시작부터 작은 수십 mV 왕복, 20·60 h를 지나 약 **65 h**까지 보임 | 20 h·0.2 V 눈금, ±1–2 h·0.02–0.04 V |
| LAGP | 초기부터 큰 양·음 진폭, 약 **30 h** 부근 종료 | 약 100, 300 h를 지나 약 **440 h**까지, 대략 ±0.15 V 정도의 띠 | 100 h·0.2 V 눈금, ±5–10 h·0.03 V |
| PEO | 초기 과도 후 왕복, 약 **190–200 h**에 회색 띠 종료 | 약 200, 400 h를 지나 약 **640 h**까지, 대략 ±0.1 V 규모 | 200 h·0.2 V 눈금, ±10 h·0.03 V |

오른쪽 끝은 **도시된 시간창**이지 반드시 LiGa 셀의 고장 시점은 아니다. 보호층 없이 Li 대조보다 오래 구동한 결과는 지지하지만, 서로 다른 전해질에 같은 반응상이 생겼거나 같은 \(W_{\rm ad}\)라는 증거는 없다.

**Fig. S17 (SI p.24).** 초기 Nyquist(a)와 정규화·세로 이동한 전압 이력(b)을 함께 봐야 한다. [판독] a에서 \(Z'\) 시작 → 첫 호 꼭대기 → 도시된 오른쪽 끝은 **0 MPa: 약 28 → 60 → 148 Ω**(약 130 Ω에 추가 어깨), **5 MPa: 29 → 51 → 98 Ω**, **10 MPa: 30 → 58 → 99 Ω**, **20 MPa: 40 → 61 → 98 Ω**(가로 20 Ω 눈금, ±3–5 Ω). 모든 저항 성분이 압력에 선형 반비례하는 것은 아니다. b에서 무가압은 초기 큰 진폭, 중간 감쇠, **약 175 ± 5 h**에 급격한 전압 붕괴를 보인다(50 h 눈금). 가압 곡선은 50·150·250 h에서도 반복되고 약 **275 ± 5 h**의 그림 끝까지 이어진다. [판독] 0.2 V 스케일바와 비교한 가압 띠의 전체 폭은 5/10/20 MPa 순서로 대략 **0.26/0.20/0.18 V**(±0.03 V); 정규화된 그림의 세로 위치를 절대 전극전위로 읽지 않는다. **단락은 관측**, “격자 속 리튬화가 부족해 석출했을 수 있다”는 **저자 가설**이다.

### 5.5 계면 계산이 실제로 보여 주는 것 — Fig. 5e, Fig. S8–S16

- **원자배치:** [인쇄] Fig. 5e는 위 LPSC(111), 아래 LiGa(111), 300 K 초기·중간·끝. Fig. S8, Fig. S9, Fig. S10은 각각 300, 450, 600 K 표지이고 **0, 0.2, 0.4, 0.6, 0.8, 1 ps** 프레임을 싣는다. 처음 층상으로 구분된 원자가 진동·재배열되고, 끝에서도 두 영역이 대체로 식별된다. 일부 원자의 투영 위치는 경계를 넘나들 수 있다. 저자 표현은 LiGa 기원 Li의 LPSC 내 상호확산이 **insignificant**라는 것이지, 통과 횟수나 확산계수를 센 결과가 아니다.
- **P–S RDF:** Fig. S11(300 K), Fig. S12(450 K), Fig. S13(600 K 표지)는 가로 \(r\)(Å), 세로 0–1 ps. [판독] 각 그림의 **초기–약 0.5 ps–1 ps** 모두 가장 밝은 띠가 대략 **2.0–2.1 Å** 부근에 있다(1 Å 눈금, 띠 중심 ±0.05–0.1 Å). 300 K에서 비교적 좁은 띠, 450 K에서도 끊기지 않는 띠, 600 K에서 위치·폭 변동이 좀 더 보이지만 약 2 Å의 근접쌍은 남는다. 3–5 Å 쪽은 훨씬 약하다. 색 강도 수치 눈금이 없어 P–S 결합 생존율을 %로 환산할 수 없다.
- **모의 회절:** Fig. S14(300 K), Fig. S15(450 K), Fig. S16(600 K 표지)는 시간별 계산 XRD다. [판독] 세 온도 모두 2θ 20–30°, 30–40°, 40–50° 눈금 사이에서 **약 23°, 26.6–27.2°, 38–40°, 43.6°** 부근의 LPSC 표지, **약 24.8°, 41°**의 LiGa 표지를 따라 세로 띠가 초기–중간–1 ps에 지속된다(±0.3–0.5°). 뚜렷한 새 강피크 군은 식별되지 않는다. 이 출력에서 소량 비정질 환원물의 검출한계나 장기 분해속도를 얻을 수는 없다.

## 6. 기전 종합 — 관측과 인과 해석을 분리

| 직접 관측 / 계산 출력 | 저자가 제안한 연결 | 이 자료로 남는 한계 |
|---|---|---|
| 잉곳의 다상 회절·불균일한 Ga 맵 → 밀링 후 LiGa 회절·더 균일한 분말/펠릿(Fig. 2) | 열·기계 에너지가 잔여 이차상을 반응시키고 입자가 맞물려 치밀화 | 표면장력 차이와 기계적 파쇄의 기여를 각각 측정하지 않음 |
| 리튬화 중 기존 피크가 연속 저각 이동, 전위가 서서히 낮아짐(Fig. 3b,c) | Li가 사면체 빈자리에 들어가 단상 고용체의 격자를 팽창시킴 | 자리 점유율·정확한 고용한계·국소 Li 금속 분율을 직접 정량하지 않음 |
| 선택된 단면의 접촉 유지, 대칭전지 EIS 변화가 작고 장수명(Fig. 3d, Fig. 5a,c,d) | 표면 Li⁰ 생성과 전해질 환원·수지상/공극 형성을 억제 | 계면 SEI의 조성·두께 이력이나 Li 석출량이 0임을 증명한 것은 아님 |
| 약 2 Å P–S 띠와 두 모상 회절이 짧은 계면 계산에서 유지(Fig. S8–S16) | LiGa에서 나온 Li가 LPSC를 크게 환원시키지 않음 | 실제 전위·전류·압력을 건 계산도, 평형 안정성 계산도 아님 |
| 가압 시 지속, 0 MPa에서 단락(Fig. S17) | 접촉을 유지해야 Li가 국소 석출 대신 격자 안으로 들어갈 수 있음 | 접촉면적 감소, 국소 전류집중, 입자 간 저항과 화학적 구동력을 분리하지 않음 |

## 7. 우리 DFT · W_ad 보고서와의 대조

| 축 | 이 논문 | 우리 기준선과 대조할 때 |
|---|---|---|
| A. 수송 | LiGa 전극 GITT의 **화학확산**. 계면 AIMD에서는 이동의 모양만 제시. | 우리 comp1→modelc에서 빨라지는 Li 수송은 **전해질 벌크 MLIP-MD/MSD**의 계 간 경향이다. 물질·온도·확산 정의·힘 모형이 달라 숫자 배율을 비교하지 않는다. |
| B. 안정성 | 주로 **음극 쪽 환원/석출의 속도와 관찰되는 계면 상태**. | 우리 두 조성의 벌크 grand-potential 산화 onset이 같다는 결과와 별개다. LiGa 작동전위로 전해질의 평형 환원 한계나 산화창을 갱신할 수 없다. |
| C. 기계·접촉 | LiGa 입방 격자의 팽창, 펠릿 성형, 실제 셀의 stack-pressure 대조. | 우리 comp1→modelc에서 \(B_0\)와 relaxed-ion \(E_{\rm VRH}\)의 변화 방향이 다른 것은 **벌크 탄성**이다. Fig. S17은 접촉 조건의 효과이지 전해질 탄성률 또는 LiGa/LPSC 계면강도의 측정이 아니다. |
| D. 전자 | LiGa 펠릿의 압력 의존 저항률, 단위 불확실. | 우리 전해질 두 조성의 유사한 PBE gap과 비교할 대상이 아니다. 합금 전극의 전자 연속성과 전해질의 전자절연성은 서로 다른 역할이다. |
| 계산 방법 | LDA/CA-PZ, Γ점, LiGa/LPSC의 특정 (111)/(111) 접촉, 짧은 NVT AIMD. | 우리 벌크 PBE·배열 의존 물성, 별도 MLIP-MD 궤적과 목적이 다르다. 본 연구에는 modelc 조성 대조가 없다. |
| W_ad 보고서 §7 | **벌크에 Li를 받아들이는 전기화학적 구동력**의 실험 사례. | \(W_{\rm ad}\)는 정해진 종단·조성·변형 조건에서 계면을 두 자유면으로 가역 분리하는 **면적당 일**이다. LiGa 전위는 Li 한 개를 더 넣는 **입자당 자유에너지**에 관계한다. 부호나 차원이 다르며 상호 대입할 수 없다. |

**보고서에 넣을 결론.** LiGa는 접촉이 양호하고 고용 여지가 남을 때, 금속 Li를 계면에 만드는 것보다 **합금 벌크에 저장하는 경쟁 경로**가 있다는 사례다. 양의 전위는 이 경로의 열역학적 방향, GITT는 합금 내 수송, 적층압 시험은 접촉의 필요성을 각각 뒷받침한다. 어느 결과도 “LiGa의 \(W_{\rm ad}\)가 Li보다 크기 때문에 수명이 늘었다”는 비교를 수행하지 않았다.

**계산 제안(논문 결과 아님).** 같은 Li 기준 상태에서 \(G({\rm Li}_{1+x}{\rm Ga})\)의 조성 기울기로 삽입전위를 계산하고, 별도로 동일 strain·종단에서 \(W_{\rm ad}=(E_{\rm slab,1}+E_{\rm slab,2}-E_{\rm joined})/A\)를 계산할 수 있다(분리되는 동등 계면 수에 맞게 면적 정규화). 전자는 **어디에 Li가 저장되기 유리한지**, 후자는 **이미 형성된 접촉이 얼마나 분리에 저항하는지**에 답한다. 조성별 결과를 모두 갖춘 뒤에야 접촉 손실과 석출 경쟁을 함께 논할 수 있다.

## 8. DFT / 계산 방법

| 항목 | 원문에서 확인한 설정 |
|---|---|
| 코드·기저·포텐셜 | [인쇄] SI p.3: **CASTEP**, plane-wave expansion, **norm-conserving pseudopotentials**. 코드 버전·pseudo 파일은 [미확인]. |
| XC·수렴 | [인쇄] SI p.3: **LDA/CA-PZ**(Ceperley–Alder, Perdew–Zunger 매개화; SI 본문 철자 `Zunder`, SI ref. [5] `Zunger`). conjugate gradient로 에너지 최소화, Pulay density mixing. 파동함수 cutoff **500 eV**; 전하밀도 cutoff·전자/힘 수렴 기준·vdW·DFT+U 설정은 [미확인]. |
| k점·계면 | [인쇄] SI p.3–4: Monkhorst–Pack 방식의 **Γ 단일점**. LiGa(111)과 LPSC(111)를 접촉시킴. 본문 p.6212는 주요 결정면을 골라 **open circuit**의 가까운 접촉에서 반응 여부를 본다고 명시. |
| 셀 재현 정보 | 면 지수 외의 셀 벡터·원자수·두 slab 두께·계면 수·진공층·고정 원자·표면 종단·격자 불일치·잔류 strain [미확인]. S/Cl 무질서에 SQS 또는 열거를 썼다는 기록도 없음. 그림의 한 배치를 통계적 무질서 평균으로 쓰지 않는다. |
| 동역학 | [인쇄] SI p.4: **NVT, Nosé thermostat, 1 ps, step 50 fs**, 300/450/**650** K. [인쇄] 본문 p.6212–6213와 Fig. S8–S16의 결과 온도는 300/450/**600** K. 입력 파일 없이는 고온값 확정 불가. [카드 산술] 방법대로면 궤적당 20 step. 표시된 프레임 간격 0.2 ps와 적분 step은 별개다. |
| 계산 결과 범위 | 계면 원자배치, 시간 분해 P–S RDF, 모의 XRD. NEB, MSD 기반 \(D\), Arrhenius \(E_a\), DOS/PDOS, 전하 분할, 결합 분석, convex hull·grand potential, \(W_{\rm ad}\), MLIP 학습은 보고하지 않는다. |

## 9. Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | a 선택 기준, b Ga 출발 전압–용량과 2상/단상 영역, Ga와 LiGa 성형 비교 | Ga 질량 기준 용량과 LiGa 출발 작동구간 분리 |
| 2 | 잉곳·분말 XRD, SEM/EDS, 성형 질량별 두께·상대밀도·총용량, Li₃.₄Si와 회수량 비교 | 단상 분말을 미리 만드는 이유; 로딩별 두께는 팽창률이 아님 |
| 3 | Rietveld, in situ XRD, GITT, 전류별 단면, 대칭셀 계단 전류 | 고용의 근거와 끝; 7.1 mA cm⁻²를 견딘 시험의 실제 분극 |
| 4 | 완전전지 층상 단면, 임피던스, 율속, 반복 충방전 | N/P·LiCoO₂ 로딩을 고정해 면적용량 검산 |
| 5 | LPSC 장수명, 성능 거품도, 전후 계면, AIMD, LIC/LAGP/PEO | 장시간 저전류와 고전류 기록 분리; 다른 SSE는 각 시간축 유지 |
| S1 | 가열 후 잉곳의 거친 파단면·균열 | 다상 분포의 형태학적 배경 |
| S2 | 밀링 분말 SEM | 입자 길이 척도; 본문과 SI 입도 범위 병기 |
| S3 | 다섯 로딩의 개별 탈리튬 곡선 | 낮은 로딩에서 Fig. 2i 요약점과 개별 종점 점검 |
| S4 | LiGa 단위셀, 두 색의 Li/Ga | ordered 출발 구조; 추가 Li 점유율은 미정 |
| S5 | LiGa 계산 XRD | Fig. 3a 관측·정련과 구별되는 참조 패턴 |
| S6 | LiCoO₂/LPSC/Li 대조 수명 | Li 셀의 용량 저하와 본문·SI 조건 불일치 |
| S7 | 6000 h 전후의 Li 1s·Ga 3d·S 2p XPS | 유사한 선형은 보조 증거, 분해량 정량 아님 |
| S8 | 300 K 계면 원자배치 시계열 | 처음과 끝에서 기원별 Li 분포 비교 |
| S9 | 450 K의 같은 계면 | 단시간 열적 교란 대조 |
| S10 | 600 K 표지의 같은 계면 | SI 방법의 650 K와 구분 |
| S11 | 300 K P–S RDF 시간맵 | 약 2 Å 국소 골격 지속 |
| S12 | 450 K P–S RDF 시간맵 | 온도 상승 후에도 근접 피크 유지 |
| S13 | 600 K 표지 P–S RDF 시간맵 | 고온에서 띠 변동과 결합 소실을 구별 |
| S14 | 300 K 모의 XRD 시간맵 | LiGa/LPSC 피크 위치 추적 |
| S15 | 450 K 모의 XRD 시간맵 | 새 강피크 군 감시, 미량 생성물 한계 |
| S16 | 600 K 표지 모의 XRD 시간맵 | 고온·짧은 관측창에서의 모상 유지 |
| S17 | 0·5·10·20 MPa에서 초기 EIS와 정규화 전압 | **무가압 예외**. 압력 조건 없는 무석출 주장을 제한 |
| S18 | LiGa GITT 확산식·값, 저항률 대 압력 | 합금 수송량의 출처; 저항률 단위 확인 필요 |

## 10. 비판 — 원문 내부 불일치와 검산

| 항목 | 대조 및 판정 |
|---|---|
| **AIMD 고온·시간 분해능** | SI p.4의 **650 K** 대 본문·Fig. S10, Fig. S13, Fig. S16의 **600 K**. 임의 교정하지 않는다. [카드 산술] 1 ps/50 fs = 20 step이므로 “분해나 Li 교환이 장기적으로 없다”는 결론을 계산만으로 내릴 수 없다. |
| **격자상수·밀도** | [인쇄] p.6211은 \(a=6.6\to6.8\) Å, [판독] Fig. 3b는 하단 약 6.2 Å에서 상단 6.7–6.8 Å. Fig. 3b 안 도식은 **4.9 → 3.1 mg cm⁻³**라고 인쇄한다. [카드 산술] Ø10 mm·Fig. 2h 질량과 두께로 본 펠릿의 겉보기 밀도만 해도 \(0.080/(0.7854\times0.028)=3.64\), \(0.240/(0.7854\times0.109)=2.80\ {\rm g\,cm^{-3}}\)이다. 그림의 mg 단위 수치를 펠릿/결정 질량밀도로 옮길 수 없다. 또한 같은 단위셀의 **총질량밀도**를 뜻한다면, Li가 추가되고 본문 체적 증가가 9.4%일 때 \(\rho_f/\rho_i\ge1/1.094\approx0.91\)이어야 하나 도식비는 \(3.1/4.9\approx0.63\)이다. **단위뿐 아니라 무엇의 밀도인지 확인이 필요**하다. |
| **80 mg 용량** | Fig. 2i와 SI p.8 설명 하단값 **27.0 mAh** 대 Fig. S3a 개별 탈리튬 종점 **약 21 ± 1 mAh**. Fig. 2j에는 **27 mAh** 선행량과 **20 mAh** 회수량을 따로 표시. 가용/주입/회수·사이클을 구별하지 않고 하나의 값으로 채택하지 않는다. |
| **Li 완전전지 대조** | p.6212: 240 cycle, **0.1 C·1.1 mAh cm⁻²**. Fig. S6 그림: **0.35 mA cm⁻²**, **25 mg cm⁻²**. SI p.11 설명: **0.2 C·0.71 mA cm⁻²·60 mAh g⁻¹**. [카드 산술] \(0.025\times60=1.50\ {\rm mAh\,cm^{-2}}\), \(1.1/0.025=44\ {\rm mAh\,g^{-1}}\); 그림 종점은 약 60에 가깝다. 두 전류와 두 용량을 뒤섞어 비교비를 만들지 않는다. |
| **최고율속 면적용량** | [인쇄] p.6212는 7.13 mA cm⁻² 쪽까지 약 **0.9 mAh cm⁻²**. [판독] Fig. 4c,d의 최고율속은 **약 26–30 mAh g⁻¹**. [카드 산술] \(0.025\times(26\text{–}30)\approx0.65\text{–}0.75\ {\rm mAh\,cm^{-2}}\); 0.9라면 36 mAh g⁻¹이어야 한다. 반면 저율속 \(0.025\times140=3.5\), 장기 \(0.025\times104=2.6\)은 본문과 맞는다. |
| **Li 대칭셀 수명·동시성** | [인쇄] 초록 대조 **450 h**, [판독] Fig. 5a 회색 띠 약 **380 ± 30 h**. 정확한 failure criterion은 [미확인]. Fig. 5b 요약 거품이 가리키는 큰 용량에서 6000 h를 달성했다고 읽으면 Fig. 5a 범례의 **0.1 mAh cm⁻²**와 충돌한다. 고전류·고용량·장수명 기록을 결합하지 않는다. |
| **저항률 단위** | Fig. S18b 축·주석 [인쇄] “Resistivity (Ohm cm⁻¹)”, **0.078 ohm cm⁻¹ at 5.9 Mpa**. 체적 비저항의 통상 단위는 Ω cm, 전도도는 S cm⁻¹이다. [카드 산술, 조건부] *만일* Ω cm였다면 \(1/0.078\approx12.8\ {\rm S\,cm^{-1}}\)이나 **저자가 보고한 전도도 값으로 등록하지 않는다**. 측정 기하 정보도 없다. |
| **본문 교차참조·캡션** | p.6210의 in situ XRD 참조는 `Figure 2b`이지만 실 패널은 Fig. 3b. p.6211의 Li 대칭셀 CCD 설명은 Fig. 3f로 연결되나 Li는 Fig. 3e₂, LiGa는 Fig. 3f₂. Fig. 5 캡션은 `(b)`를 두 번 쓰며 완전전지 SEM 설명이 들어가 있지만 실제 b는 거품도다. p.6213 결론의 장수명 대칭셀 표기도 Li–LPSC–Li인 반면, Fig. 5a의 장수명 계열은 LiGa다. |
| **시료·조립 서술** | SI p.2의 용융 “completed alloying”은 냉각 잉곳에서 Ga·Li도 보인 Fig. 2a와 구별한다. SI p.3 대칭셀 문단은 “Two LiGa electrodes” 다음에 `Li\|\|SSE\|\|Li`를 쓴다. 전극 식별에는 개별 그림 범례를 우선한다. Fig. S1–S2 캡션은 SEM, 설명에는 optical microscopy 및 미완성 괄호 문구가 남아 있어 정밀 입도통계의 방법으로 인용할 수 없다. |
| **무석출 주장의 범위** | 초록은 “fundamentally avoiding”이라 하나 Fig. 3c는 말단 석출 구간을 표시하고 SI p.24에서는 0 MPa에서 석출 *가능성*을 명시한다. 가압·부분 이용에서의 석출 억제는 근거가 있으나, 모든 SOC·속도·압력에서의 무석출이나 환원물 완전 부재는 입증하지 않는다. |

## 11. Post-processing — 어떻게 수치화했는가

- **회절:** 출발상은 Rietveld 관측/계산/차이 곡선과 Bragg 표지를 비교(Fig. 3a); 리튬화는 선택한 두 반사의 시간/용량별 2θ 이동으로 추적(Fig. 3b). 모의 단위셀 패턴(Fig. S5)과 계면 궤적으로부터의 모의 XRD(Fig. S14–S16)는 별개다.
- **확산:** 전류 펄스와 휴지 전압 변화의 비로 GITT \(D_{\rm Li}\) 계산(Fig. S18a). 궤적을 펼쳐(unwrapping) MSD 기울기를 낸 것이 아니다. 확산 길이의 선택·펄스 피팅 구간에 대한 민감도 검증은 [미확인].
- **계면:** Ga/O 또는 Ga/S/Co EDS의 공간적 구획, 단면 SEM, XPS 전후 선형, Nyquist 호의 변화로 교차 확인. 독립적인 금속 Li 정량·계면 파괴시험·depth profile·등가회로 성분표는 없다.
- **AIMD 후처리:** 기원별 Li를 색으로 구분한 snapshot, P–S 거리의 시간별 RDF, 모상 표지를 붙인 2θ–시간 맵. RDF bin 폭·평균창, XRD 방사선/선폭, 후처리 프로그램, 원자 좌표·궤적 파일은 [미확인]. CASTEP 외에 별도 시각화·분석 소프트웨어를 추정하지 않는다.
- **카드에서만 한 계산:** 몰비→질량비, 원판 면적·공칭 성형압, 격자상수→단위셀 체적, 비용량↔면적용량, 대표 전위→부분몰 자유에너지. 모두 원문 인쇄값이나 원 궤적으로부터 독립 측정한 값이 아니다.

## 12. 적용 인사이트

1. **합금 음극을 모델링할 때 먼저 저장 자리를 정한다.** Li 금속이 이미 노출된 다상 잉곳과, 추가 Li를 받을 수 있는 단상 LiGa의 경계조건은 다르다. 접착 계산에서 한쪽 slab을 Li 금속으로 잡으면 이 연구의 작동 중 LiGa/LPSC 계면을 그대로 모사한 것이 아니다.
2. **DEM에 넣을 팽창량은 층위를 표시한다.** 본문 격자상수에서 나온 약 9.4%는 특정 리튬화 구간의 **결정 단위셀 체적 변화 후보**다. 구속된 다공성 펠릿의 두께변형, 소성변형이나 입자 간 공극 충전을 합친 유효 팽창은 별도 측정이 필요하다.
3. **무가압 대조를 설계 변수로 남긴다.** Fig. S17은 형상 유지만으로는 음극이 항상 동작하지 않는다는 실험 근거다. 후속 실험에서는 같은 SOC·전류·반주기 용량에서 압력을 바꾸며 접촉면적과 금속 Li를 각각 측정해야, 접촉저하와 실제 석출을 분리할 수 있다.
4. **두 개의 양을 한 축에 놓지 않는다.** 전위 \(E(x)\)와 합금 \(D(x)\)는 공급된 Li가 내부로 들어갈 경로의 구동력·속도를 제한한다. \(W_{\rm ad}\)와 적층압은 접촉 유지에 관계하지만 서로 같지 않다. 이 논문은 앞의 경로와 압력 효과를 보여주며, 점착값을 채워 주지는 않는다.

## 13. 인용 가능 문장 — 원문 영어와 위치

아래는 원문의 주장·방법·관찰을 구분해 인용하기 위한 문장이다. 강한 표현은 저자 해석이며, 인용 시 §10의 조건을 함께 둔다.

**설계와 합성**

1. “Here, a LiGa alloy anode operating via a nondeposition mechanism through a facile thermo-mechanic synthesis technique is proposed.” (p.6208)
2. “The LiGa alloy was prepared with a 1:1 mole ratio of Li and Ga.” (SI p.2)
3. “The LiGa ingot was mechanically ball-milled under 400 rpm for 15 min in a ZrO2 pot with ZrO2 balls.” (SI p.2)
4. “All the processes were carried out under argon.” (SI p.2)
5. “The cold pressed LiGa pellets were sandwiched between two 10 mm diameter stainless steel rods and pressed at 3 tons.” (SI p.2)
6. “Thus, additional prolonged stirring or ball milling was required to drive the reaction in this work.” (p.6208)
7. “The accumulated LiGa powder can be pressed into anode pellets for customized shapes, and the loose particles form into interlocked structures, greatly reducing the porosity of the pellets.” (p.6208)

**실험 관찰과 저자 해석**

8. “As shown in Figure 2h, the thickness of the LiGa pellets increases from 280 to 1090 μm as their weight increases from 80 to 240 mg and their density is maintained above 71%.” (p.6209)
9. “In the initial lithiation stage, the characteristic peak intensity of the LiGa crystals in the pellet gradually decreased with the increasing depth of lithiation.” (p.6210)
10. “A large amount of Li atoms rapidly diffused into LiGa, associated with a gradual shift of the (111) and (220) orientations to lower angles.” (p.6210; 피크 이동에 대한 저자 해석)
11. “Meanwhile, with the phenomenon that Li atoms gradually occupy the tetrahedral gap in LiGa, the size of LiGa unit cells thus gradually expanded as the a axis increased from 6.6 to 6.8 Å.” (p.6211)
12. “At the LiGa/Li6PS5Cl interface, the LiGa anode undergoes a single-phase solid solution reaction.” (p.6211)
13. “Using a LiGa alloy anode with a stable lithium solid-solution can suppress void or dendrite formation at the LiGa/Li6PS5Cl interface.” (p.6211; 저자 해석)
14. “When the current density was reduced back to 0.35 mA·cm−2, the capacity increased back to 3.4 mAh·cm−2, evidencing excellent rate capability.” (p.6212)
15. “As impressively shown in Figure 5a, the symmetric cell using the Li6PS5Cl electrolyte with LiGa electrodes achieves an ultralong cycle life (over 6000 h) and maintains a very stable and small polarization voltage (140 mV).” (p.6212; Fig. 5a의 저전류 조건)
16. “Overall, the superior electrochemical performance of the LiGa alloy can be attributed to the integrated merits of a favorable Li intercalation mechanism and dual conductivity.” (p.6212; 저자의 인과 귀속)

**계산과 범위 제한**

17. “The electronic wave functions were obtained by the Pulay density-mixing scheme[3].” (SI p.3)
18. “The AIMD simulation adopted NVT ensemble, and temperature was controlled by Nosé thermostat[6].” (SI p.4)
19. “The simulation system is interface model of LiGa (111) and Li6PS5Cl (111), and simulated temperature is 300, 450, and 650K, while total simulated time is 1 ps with a step of 50 fs.” (SI p.4; 고온값은 결과 그림과 다름)
20. “The use of a higher temperature accelerates the possible reactions to a time scale practical for AIMD.” (p.6212)
21. “The entire system consisted of Li6PS5Cl with the (111) surface and LiGa with the (111) surface.” (p.6212)
22. “The dynamic evolution of the structure during AIMD was tracked by the radial distribution function (RDF).” (p.6213)
23. “Furthermore, even in simulations at 450 and 600 K, we observed insignificant interface decomposition (see Figures S12−S16).” (p.6213; 짧은 모의 관측창 내 결과)
24. “In Figure S17, when the stack pressure is lowered to 0 MPa, the symmetric cell can be cycled below 200 h before short-circuiting occurs.” (SI p.24)
25. “It is noteworthy that the cell might suffer in-sufficient lithiation into alloy lattice, indicating that Li deposition might occur under low stack-pressure.” (SI p.24; **might**)
26. “Similar tests were conducted at stack pressures of 5, 10, and 20 MPa, and stable cyclic behaviors were observed over 200 h.” (SI p.24)

## 14. 주의 / 한계 — 인용 규율

- **권장:** “미리 형성한 LiGa는 가압한 LiGa/LPSC 셀에서, 금속 Li 석출에 앞선 단상 고용 저장 구간을 보였다.” **피할 표현:** “LiGa에서는 석출·전해질 분해가 원천적으로 일어나지 않는다.”
- **권장:** “단계 전류에서 7.1 mA cm⁻²를 견뎠고, 별도 0.1 mA cm⁻² 시험에서 6000 h 이상 구동했다.” 반주기 용량도 함께 쓴다.
- **권장:** “LiGa의 GITT 유효 \(D\)” 및 “본문 격자상수에서 환산한 단위셀 팽창”. **피할 표현:** “LPSC의 AIMD \(D\)”, “펠릿 실측 팽창 9.4%”.
- **저항률·고온 AIMD·Li 대조 완전전지**는 SI 원자료/입력 대조 전까지 단위를 바로잡았다고 가정하거나 하나의 확정 조건으로 합치지 않는다.
- LiIn은 설계상의 비교자이며, 이 연구가 동일 규격 LiIn 셀의 수명·CCD·가격을 전부 실측한 것이 아니다. Li 기반 비교문헌의 숫자를 우리 db의 전해질 물성으로 넣지 않는다.

## 15. 기법 용어 미니사전

- **Nondeposition / solid solution:** 표면에 별도 Li⁰상을 성장시키는 대신 기존 합금 결정상 안에서 Li 함량이 연속적으로 바뀌는 저장 방식. 단상 범위를 넘으면 같은 설명이 지속될 필요가 없다.
- **GITT:** 작은 정전류 펄스와 휴지를 반복하며 동적·준평형 전위 변화로 전극의 화학확산계수를 추정한다. 전위를 직접 재지만 확산계수에는 길이·시간·확산모형이 들어간다.
- **CCD:** 단계적으로 전류를 높이는 시험의 임계전류밀도. 최고 시험점에서도 고장이 없으면 정확한 임계값이 아니라 하한을 얻는다.
- **N/P:** 음극 가용용량/양극 가용용량. 전극 질량비나 각 반주기에서 이용한 용량분율이 아니다.
- **RDF / simulated XRD:** RDF는 원자쌍의 거리 분포, 모의 XRD는 배치에서 계산한 회절 패턴이다. 국소 P–S 근접쌍과 장거리 모상 유지 여부를 서로 다른 길이 척도에서 본다.
- **합금화 구동력 / \(W_{\rm ad}\):** 전자는 Li의 화학퍼텐셜 차이(에너지/Li), 후자는 정해진 계면의 분리 일(에너지/면적). 전위–조성 곡선과 분리된 자유면·접합셀 에너지 계산은 대체 관계가 아니다.

## 16. W_ad 보고서 §7에 돌려줄 답

> Tong et al.의 LiGa/LPSC는 **접착이 강함을 측정한 사례가 아니라, 충분한 접촉에서 벌크 합금화가 계면 금속 석출과 경쟁할 수 있음을 보여 준 사례**다. 정량 근거는 Li 기준 양의 삽입 전위, LiGa 피크의 연속 저각 이동, LiGa의 GITT 확산계수 및 무가압/가압 대칭셀의 차이다. 따라서 보고서에서는 합금의 화학적 저장 구동력과 계면 접착 일을 분리하는 근거로 인용하고, \(W_{\rm ad}\) 수치 칸은 비워 둔다.

<!-- 끝 보고
slug: tong2025_nondeposition_solid_solution_li_alloy_anode
크롭 23장 (본 것 23 / 안 본 것 0; 본문 5 + SI 18, 표 0)
핵심 값: LiGa GITT D_Li = 3×10⁻⁸ cm² s⁻¹ (Fig. S18a); 본문 a = 6.6→6.8 Å (입방 셀 +9.4%, 카드 산술); 0 MPa <200 h 단락 대 5/10/20 MPa >200 h (Fig. S17).
원문 내부 불일치: AIMD 600/650 K; Fig. 3b 격자 시작값·밀도 단위/비; Fig. S18b 저항률 단위; 80 mg의 요약/개별 회수량; Li 완전전지 본문·SI 전류/종점; 최고율속 면적용량·Li 대조 수명과 그래프; 패널 교차참조·캡션·대칭셀 표기 (§10).
남은 [미확인]: LiGa/LPSC W_ad 및 조성별 합금 자유에너지; 계면 셀 원자수·종단·무질서 배열; 압력 이력과 사이클 중 전극 전체 팽창률.
못 한 것: 외부 입력·궤적·원데이터 조회, 공유 INDEX/comparison/properties/talk 대조·수정, 파일 작업·git. 메인 세션 대조 전.
INDEX 행 제안: | Tong et al., ACS Energy Lett. 2025 | ✅ 단상 LiGa의 조건부 무석출 고용 저장 — LiGa/LPSC, GITT·in situ XRD·압력 대조·(111)/(111) AIMD | tong2025_nondeposition_solid_solution_li_alloy_anode |
comparison_vs_ours: A는 합금 전극 GITT 대 전해질 벌크 MLIP-MD로 비비교; C/계면에는 적층압에 따른 접촉 유지와 결정 팽창만. W_ad 보고서 §7에는 합금화 화학퍼텐셜과 계면 분리 일의 구별을 반영하고 점착 절대값·ESW 행은 추가하지 않는다.
-->
