<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) · 단일 호출. 파일 · git · 공유 표 (INDEX · comparison_vs_ours · properties · talks) 는 건드리지 않았다. 이 일은 메인 세션이 하고, 넘길 내용은 맨 끝 '끝 보고' 에 적었다.
     그림 크롭 10 장 (본문 그림 9 · 본문 표 1) · 전부 실행기 (tools/litdb/extract_figures.py) 가 자름 · 손 크롭 0 · SI 없음. 부속 'Zone.Identifier' 는 윈도 내려받기 표지 파일이라 논문 내용이 아니며, 받지 않았다.
     첨부 크롭으로 직접 본 그림 2 장: Fig. 1 (p.3) · Fig. 2 (p.4).
     안 본 크롭 8 장: Fig. 3 (p.5) · Fig. 4 (p.7) · Fig. 5 (p.9) · Fig. 6 (p.11) · Fig. 7 (p.13) · Fig. 8 (p.15) · Fig. 9 (p.16). 크기 상한 6 MB 를 넘어 첨부되지 않았다.
       이 그림들의 값은 두 경로로 읽었다. ① 본문 · 캡션 글 층 → [인쇄]. ② 본문 PDF (document 블록) 쪽 그림의 그림 안 글자 · 곡선 → '쪽 그림으로 봄 (크롭 아님)' 표지.
       쪽 그림 해상도 탓에 작은 글자 · 등고선 숫자 · 범례 일부는 [미확인] 으로 남겼다.
     Table 1 (tab_1, p.17) 은 PDF 글 층이 정본이다 (크롭은 열지 않음).
     쪽 표기: PDF 쪽 = 인쇄 쪽 ('1 of 24' … '24 of 24', 1:1) · 본문 p.1–19 · 참고문헌 p.19–24 (146 편). 참고문헌의 권 · 쪽 · 연도는 글 층에서 옮겨 쪽 그림 p.19–24 와 대조했고, 차이는 찾지 못했다.
     이 편은 Mini Review 다. 모든 물성 수치는 인용 원전의 값을 리뷰가 옮긴 것 (소환값의 소환) 이다. 인용 원전 자체는 이번 호출에서 못 봤다.
     우리 W_ad · SEI 계산 값은 [D] 기준선에 없어서 싣지 않는다 (잣대만 정리했다). -->

# Advanced Characterization Techniques for Understanding Failure Mechanisms and Guiding Materials Design in Garnet‐Type Solid‐State Batteries — Wang et al. (*Rare Metals* **2026**, 45, e70746)

> slug `wang2026_garnet_ssb_failure_characterization_review` · DOI `10.1002/rar2.70746` · type `review (Mini Review · 저자 직접 실험 0 · 직접 계산 0 · 인용 그림 9 장 + 비교표 1)` · PDF `litdb/inbox/batch_20261206/1. Advanced Characterization Techniques for Understanding Failure Mechanisms and Guiding Materials Design in Garnet‐Type Solid‐State Batteries.pdf` (24 pp = e70746 (1–24 of 24) · SI 없음) · digested `2026-12-06` · status ✅ (메인 세션 대조 전) · 태그 **[외부]**
> elements: Li, La, Zr, O, Al, Ta, Nb, Ga, C, Co, Ni, Mn, In, F, S
> methods: DFT, DOS, PDOS, ESW, XPS  (리뷰라서 저자가 직접 한 기법은 0 · 목록 기법 가운데 인용 원전이 쓴 것만 적음 · 목록 밖 기법 = APXPS/NAP-XPS · APXAS (AEY/TEY) · EELS · HAADF/ABF-STEM · HRTEM-FFT · cryo-TEM/cryo-FIB · KPFM · AFM · ToF-SIMS · synchrotron XCT · XRF 단층 · operando XRD · NDP · ⁷Li NMR/MRI (CSI) · 음향 투과 · 접촉각 · EIS/DRT · DC 분극 · GW · 열역학 ΔG 지도 · Raman (표 · 서론에서 이름만))
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 — 로컬 PDF 글 숫자 (인쇄 표지 줄) 43/43 · 뜻 (해석) 대조는 안 했다 (기계 숫자 대조 + 그림 크롭 표본만)

> **저자**: Yan‐Feng Wang (1) · Song‐Ze Li (1) · Xiao‐Man Chen (1) · Ji‐Jun Lu\* (1) · Feng‐Shuo Xi (1) · Kui‐Xian Wei\* (1) · Wen‐Hui Ma (2) · Rong Deng (3) · Shao‐Yuan Li\* (1)
> - 1 = Faculty of Metallurgical and Energy Engineering, Key Laboratory of Complex Nonferrous Metal Resources Clean Utilization, Kunming University of Science and Technology
> - 2 = School of Engineering, Yunnan University
> - 3 = School of Photovoltaic and Renewable Energy Engineering, University of New South Wales
> - 교신 (\*) = Ji‐Jun Lu (jjlu@kust.edu.cn) · Kui‐Xian Wei · Shao‐Yuan Li (p.1)
>
> **출판**: 접수 2026‐04‐21 · 수정 2026‐09‐01 · 수락 2026‐09‐04 (p.1) · *Rare Metals* 2026; 45:e70746 · 11 호 (쪽 옆 내려받기 표지 '18677185, 2026, 11').
> - OA CC BY (p.1) · 자료 = "Data sharing is not applicable" (p.19) · 이해충돌 없음 (p.19).
> - 자금 = NSFC 52522410 · 52474440 · 52274408 · Yunnan 202402AF080005 · 202501CF070168 · 202201AW070014 · Xingdian yfgrc202405 · CZ22621801 · 202201BF07001‐018 · FWCYBSPY2024036 (p.19).
>
> **기여 (p.19)**:
> - Wang = conceptualization · investigation · writing – original draft
> - Lu · S.‐Y. Li = conceptualization · investigation · writing – review and editing
> - Deng = conceptualization · methodology · writing – review and editing
> - Song‐Ze Li = investigation · visualization / Chen = visualization
> - Xi · Wei · Ma = project administration
>
> Jeff Sakamoto 는 저자가 아니다. 참고문헌 [97] 에 'J. Sakamoto' 로만 나온다.
>
> **같은 주제의 선행 리뷰 (원문이 인용)**:
> - [2] Wu et al., *Energy Storage Materials* 82 (2025) 104672 — LLZO 특성 분석 기법 리뷰
> - [115] Wang et al., *Small* 22 (2026) e13300 — garnet 덴드라이트 리뷰
> - [20] Nomura & Yamamoto, *Adv. Energy Mater.* 13 (2023) 2203883 — **황화물** SSB 특성 분석 리뷰. 이 편의 황화물 쪽 짝이지만 원문은 인용만 한다.
>
> 🎤 관련 발표: [미확인]. talks 인입 대기열을 이번 호출에서 볼 수 없었다 — 메인 세션이 확인한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

[F] 의 읽는 목적은 다음과 같다.
- 계면 · 덴드라이트 파손을 읽는 측정 기법과 판단 기준.
- 기법마다 무엇을 직접 보고 무엇을 추론하는지 · 공간 · 시간 분해능 · 시료 손상 · 조작 조건.
- 우리 W_ad · SEI (Li 금속 쪽) 계산을 실험 관측과 맞댈 잣대.
- garnet 결론 가운데 LPSCl 로 옮길 수 있는 것과 없는 것.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1** 계면 · 덴드라이트 파손을 읽는 기법 목록 | 리뷰가 다룬 기법은 약 25 종이다. Table 1 은 그중 11 종을 '범주' 로 비교한다. 영역별 목록은 표 아래에 적었다. 기법별 직접 관측 · 추론 정리는 §0a. | [인쇄] Table 1 (p.17) · 본문 §2–§4 (p.4–17) · Fig. 2 (p.4 · 크롭으로 봄) |
| **Q2** 기법마다 직접 보는 것 vs 추론 | 원문은 이 구분을 표로 주지 않고 문장 속에서만 드러낸다. 가장 분명한 곳은 다음 셋이다. ① **XCT 는 Li 를 못 본다.** 'X‑ray transparent' 영역이 커진 것을 Li 석출 · 기공 확장으로 'attributed' 한다 (p.10). ② **NDP 는 Li 깊이 분포를 직접 본다.** 그러나 '전자 전도가 원인' 이라는 결론은 LiPON (전자 절연체) 과 대조해서 낸 추론이다 (p.12). ③ **접촉각 · W_ad → 'lithiophilic / lithiophobic'** 은 해석이다. 실험값 95° 를 'lithiophilic' 으로 부른다 (p.6 · §10). | [인쇄] p.6 · p.10 · p.12 / 기법별 구분은 §0a (우리 정리) |
| **Q3** 공간 · 시간 분해능 | Table 1 은 범주만 준다. 그림에서 읽히는 실제 눈금은 표 아래에 적었다. | [인쇄] Table 1 · Fig. 3 캡션 · [인쇄 · 쪽 그림] Fig. 4A · Fig. 6A · Fig. 7B · Fig. 9H |
| **Q4** 시료 손상 | Table 1 과 본문의 손상 언급은 표 아래에 적었다. X‑선 (XPS · XAS · XCT) 조사 손상 · 중성자 조사 · AFM 탐침 손상은 **원문에 없음**. | [인쇄] Table 1 (p.17) · p.12 · p.18 · 참고문헌 [144] |
| **Q5** 조작 조건 (in situ / operando / post‑mortem) | 원문은 세 용어를 **정의하지 않는다**. 사례별 분류는 표 아래에 적었다. **Table 1 의 라벨은 본문 · 그림과 세 곳에서 어긋난다** (§14 #9). | [인쇄] p.5 · p.6 · p.8 · p.12–13 · p.15 · 캡션 Fig. 3 · 6 · 7 · 9 · Table 1 |
| **Q6** 우리 W_ad 계산과 맞댈 잣대 | DFT · 실험 · 형성에너지 값과 원문에 없는 것은 표 아래에 적었다. 원문 숫자로 역산한 γ_Li ≈ 0.42 J m⁻² (§0b). | [인쇄] p.6 · Fig. 3G–H · [인쇄 · 쪽 그림] Fig. 3I–J · Fig. 8B · 8E · [카드 산술] §0b |
| **Q7** 우리 SEI (Li 금속 쪽) 계산과 맞댈 잣대 | 다섯 가지 잣대가 있다 (표 아래). 모두 **LLZO 한정**이다. LPSCl | Li SEI 의 산물 (Li₂S · Li₃P · LiCl 등) 은 **원문에 없음**. | [인쇄] p.6 · p.8 · p.10 · Fig. 4A–F · Fig. 5A · 5B · 5G–I |
| **Q8** garnet 결론 중 LPSCl 로 옮길 수 있는 것 | 원문은 황화물을 서론 한 줄로만 다룬다: "Sulfides exhibit excellent ionic conductivity (~ 10−2 S cm−1) but generally suffer from poor chemical stability" (p.2). 옮길 수 있는 것은 **물질과 무관한 틀**뿐이다 (목록은 표 아래). | §0d · [인쇄] p.2 · p.6 · p.10 · p.12 · p.14 · [판독 · 쪽 그림] Fig. 7C |
| **Q9** 옮길 수 없는 것 | 수치 전부와 LLZO 고유 화학이다 (목록은 표 아래). 근거: 우리 LPSCl 환원 한계 1.717 V ([D]) 와 LLZO 의 ~0.05 V (Fig. 5A) 는 Li 금속에 대한 구동력 자체가 다르다. 따라서 'garnet 은 Li 에 거의 안정' 이라는 전제가 LPSCl 에서는 성립하지 않는다. | §0d · §7 |

**Q1 — 영역별 기법 목록**
- **표면**: APXPS · APXAS (AEY/TEY) · NAP‑XPS · XPS 정밀 스펙트럼 · 접촉각 · AFM · ToF‑SIMS
- **원자 · 나노**: in situ TEM · HAADF/ABF‑STEM · EELS (O K, Li K) · HRTEM+FFT/IFFT · cryo‑TEM · cryo‑FIB · 4D‑STEM (전망)
- **3D · 벌크**: synchrotron XCT · in situ XRCT · XRF 단층 · operando XRD
- **Li 분포**: operando NDP · ⁷Li NMR/MRI (CSI)
- **역학**: operando 미세탐침 SEM + FIB 단면 · 음향 투과 · 압밀 시험
- **전기**: KPFM · EIS/DRT · CCD · DC 분극
- **계산**: DFT (W_ad · 계면 형성에너지 · 평면평균 정전위 · DOS/PDOS · 전하차) · GW · 열역학 ΔG 지도 · 제1원리 전압 곡선

**Q3 — 분해능**
- Table 1 의 공간 분해능 범주: **Atomic** = TEM/STEM‑EELS · cryo‑FIB/TEM · DFT / **nm** = APXPS · AFM/KPFM · ToF‑SIMS / **µm** = Raman · XRD · NDP · XCT · NMR/MRI.
- 'Temporal resolution' 열은 초 단위 값이 아니라 'Ex situ / Operando' 범주다. **수치 시간 분해능은 원문에 없음.**
- 그림에서 읽히는 실제 눈금:
  - EELS 선주사 **3 nm/step** (Fig. 4A)
  - NAP‑XPS 정보 깊이 **~15 nm** (Fig. 3 캡션)
  - NDP 깊이 축 **0–16 µm** · 시점 **0 / 10,440 / 17,640 / 28,800 s** (Fig. 7B)
  - XCT 부분 부피 **50 / 300 / 500** (단위 불일치 §14)
  - 음향 · 전압 시계열은 **h 단위** (Fig. 7H–I)
  - DRT 휴지 시간 **0–12 h** · 계면 저항 **0–70 h** (Fig. 9H · 9J)

**Q4 — 시료 손상 언급**
- Table 1: TEM 계열 'Beam damage' · cryo‑FIB/TEM 'Preserves fragile structures' (단 'Complex preparation') · ToF‑SIMS 'Partially destructive' · Raman · XCT 'Nondestructive' · NMR/MRI 'Noninvasive'.
- 본문 ①: cryo‑FIB 가 박편 가공 중 "lithium redistribution and ion‐beam‐induced artifacts" 를 억제한다 (p.12).
- 본문 ②: **전자빔 조사로 Li 배출을 일부러 일으킨다** (p.12 · Fig. 6J). 탐침이 현상을 만든다는 뜻이다.
- 본문 ③: cryo‑EM 은 "beam‐sensitive interfacial structures" 를 보존한다 (p.18).
- 참고문헌 [144] 의 제목은 FIB 손상 정량이지만 본문 설명은 4D‑STEM 소개뿐이다.

**Q5 — 조작 조건별 사례**
- **operando**: APXPS/NAP‑XPS (기체 · 가열 중) · NDP (도금 중) · XRD (충전 중) · KPFM (300 mV 바이어스) · 미세탐침 SEM · 음향 투과 (도금 중)
- **in situ**: TEM (Li 접촉) · XRCT [114] · 전자빔 조사 SEM
- **ex situ / post‑mortem**: XCT (pristine vs failed) · SEM 파단면 (Fig. 9B 'Post‑mortem SEM') · XPS Zr 3d (fresh vs discharged) · ⁷Li CSI (Fig. 7J 캡션 'Ex situ') · HRTEM (소결 뒤)
- Table 1 이 어긋나는 세 곳: XCT · AFM/KPFM · Raman 을 'Ex situ' 로 적었지만, 본문 · Fig. 2 는 각각 in situ XRCT · operando KPFM · Operando Raman 이다.

**Q6 — W_ad 잣대의 원문 값**
- **DFT** ([62]): Li(001)\|Li₂CO₃(001) W_ad 0.09 J m⁻² · θ ~142° / Li(001)\|LiCF₃SO₃(001) 0.97 J m⁻² · θ → 0°.
- **실험** ([63]): 용융 Li 접촉각 Li₂CO₃ 위 146° · LLZO 위 95° · R_int ~2 Ω cm².
- **계면 형성에너지** ([128] · 부호 정의가 반대): In\|Li₂CO₃ −0.01 · In\|LLZTO −0.26 · LiInF₄\|LLZTO −1.11 J m⁻².
- **거칠기** ([130]): RMS 1.92 vs 39.5 nm 가 겉보기 젖음을 바꾼다.
- **원문에 없는 것**: W_ad → θ 변환식 · 쓴 γ_Li · 계산 조건 · 실험 온도.

**Q7 — SEI 잣대 다섯 가지**
- ① **상간 두께**: t‑LLZO ~6 nm (in situ TEM). EELS 가 3 nm/step 이라 두께 분해 한계는 ≈ 3 nm 다 [카드 산술: 단계 폭 = 분해 하한].
- ② **화학 상태**: Zr 3d 저결합에너지 성분 (부분 환원 · Fig. 5B).
- ③ **판정 기준**: "electronically insulating yet Li‐ion conductive → passivating / finite electronic conductivity → interphase thickening" (p.6).
- ④ **전자 구조 기전**: Li 삽입 → midgap 준위 → CBM 하강 → 전자 주입 환원 (DFT [67] · p.6). 도펀트 d 궤도 국재 준위가 Li E_F 아래에 놓인다 (GW · p.10).
- ⑤ **열역학 창**: 환원 ~0.05 V · Zr 금속 0.004 V (Fig. 5A).

**Q8 — LPSCl 로 옮길 수 있는 틀**
- 상간 부동태 판정 기준
- '기공 연결성 > 기공률'
- Weibull 통계로 결함 지배를 판정하는 방법
- 표면 화학 · 거칠기가 겉보기 젖음을 지배한다는 점
- 전자 누설 → 내부 핵생성. **Fig. 7C 에 Li₃PS₄ 곡선이 있다**: 100 °C 에서 LLZO 다음으로 크게 증가한다. 본문은 이 곡선을 언급하지 않는다.
- 분석법: 계면 에너지 준위 정렬 · DRT

**Q9 — 옮길 수 없는 것**
- **수치**: CCD 0.5–1.5 mA cm⁻² · 계산 창 0.05–2.91 V · 6 nm · 열 세정 400–500 °C · 공소결 600–>1000 °C.
- **LLZO 고유 화학**: Li₂CO₃/LiOH 표면층 · Zr⁴⁺ 환원 · 입방 → 정방 상전이 · Ta/Nb d 준위 · 양극과의 고온 상호확산.

### 0a. 기법 매트릭스 — 직접 관측 · 추론 · 분해능 · 조건 · 손상 (원문만 · 비면 [미확인])

열 설명: 직접 관측량 = 신호로 나오는 것. 추론 = 그 신호로 원문 (또는 인용 저자) 이 내린 해석. 공간 · 시간 = Table 1 범주 + 그림 눈금.

| # | 기법 (원전 · 그림) | 직접 관측량 | 추론 (원문 말) | 공간 · 시간 | 조건 | 손상 · 한계 (원문) |
|---|---|---|---|---|---|---|
| 1 | APXPS · APXAS (AEY/TEY) ([59] · Fig. 3A–D) | O 1s 결합에너지 성분 (CO₂(g) · H₂O(g) · H₂O(a) · CO₃²⁻ · OH⁻ · O (lattice)) · O K‑edge 흡수 (AEY · TEY) | "carbonation is largely confined to the near‐surface region" · 반응은 "governed by surface thermodynamics" (p.5) | nm · Operando (Table 1) | H₂O 압력 UHV → 1E‑6 → 1E‑4 → 1E‑2 → 0.5 mbar · H₂O+CO₂ 0.5 mbar ([인쇄 · 쪽 그림] Fig. 3A) | "Shallow probing depth" (Table 1). AEY 와 TEY 의 깊이 민감도 차이는 원문이 설명하지 않는다. |
| 2 | NAP‑XPS 가열 ([60] · Fig. 3E) · O₂ 분위기 NAP‑XPS ([61] · Fig. 3F) | 표면 조성 % (Li₂CO₃ · LiOH · LLZTO) vs 온도 · O 1s · C 1s · Li 1s · Zr 3d | "thermal cleaning window (400°C–500°C)" · 오염은 "largely thermally reversible" (p.5–6) | ~15 nm 깊이 (Fig. 3 캡션) · 시간 = 온도 프로그램 | 600 °C 까지 가열 · 2 h 휴지 · 냉각 ([인쇄 · 쪽 그림] Fig. 3E). 25 °C 진공 → 110 · 250 · 350 · 400 °C O₂ → 400 °C O₂ 1 h → 110 °C O₂ post HT (Fig. 3F) | 보정 = adventitious C 1s 284.8 eV (p.5) |
| 3 | 용융 Li 접촉각 ([63] · Fig. 3I–J) | 거시 접촉각 146° (Li₂CO₃) · 95° (LLZO) ([인쇄 · 쪽 그림 글자]) | "lithiophobic → lithiophilic" · "interfacial resistance is dominated by surface chemical states rather than bulk limitations" (p.6) | 거시 (mm) · ex situ | 용융 Li. 온도는 [미확인]. | [미확인]. 95° 를 lithiophilic 으로 부른 문제는 §10. |
| 4 | DFT W_ad ([62] · Fig. 3G–H) · 계면 형성에너지 ([128] · Fig. 8B) | 계산값 (관측 아님): W_ad 0.09 / 0.97 J m⁻² · E_f −0.01 / −0.26 / −1.11 J m⁻² | θ ~142° · "approaching 0°" (p.6) · In 은 Li₂CO₃ 를 적시고 In · LiInF₄ 는 "garnetophilic" (p.14) | Atomic · 'Ex situ' (Table 1 DFT 행) | 면 = Li(001) \| Li₂CO₃(001) · Li(001) \| LiCF₃SO₃(001). 함수 · 코드 · 슬랩 두께는 [미확인]. | "Limited time/length scales" (Table 1) |
| 5 | in situ TEM · HAADF‑STEM · EELS O K ([66] · Fig. 4A–C) | Z‑대비 상 · O K‑edge pre‑edge · 미세구조 (위치별 3 nm 간격) | 정방 LLZO 층 ~6 nm 형성 → "interfacial reduction and phase transformation" (p.6) | Atomic · Ex situ (Table 1 범주) — 실제로는 in situ 접촉 (본문) | Li 금속 접촉 · 선주사 3 nm/step · 0 nm 기준 = 계면 ([인쇄 · 쪽 그림] Fig. 4A) | "Beam damage" (Table 1) |
| 6 | DFT 정전위 · 준위 정렬 ([67] · Fig. 4D–F) · GW · DOS · 전하차 ([67] · Fig. 5G–I) | 계산값: 평면평균 정전위 · CBM/VBM vs Li E_F · PDOS (O p · Ta d · La f) | Li 삽입 → midgap 준위 → CBM 하강 → 환원 (p.6) · 도펀트 국재 준위가 Li E_F 아래면 "intrinsic susceptibility to electron injection‐driven reduction" (p.10) | Atomic | Nb x = 0.75, y = x (Fig. 5G) · Ta x = 0.25, y = x (Fig. 5H) | 원문 한계 서술 없음 |
| 7 | HRTEM + FFT/IFFT ([68] · Fig. 4G–J) | 격자무늬 · FFT · IFFT 결함 표시 (붉은 원) | LaNiO₃‑유사 · NiO‑유사 상 · 결함 분포 | Atomic · ex situ | 소결 뒤 LLZO/NCM 복합체 | 본문은 이 그림을 [88] 로 돌린다 — 캡션은 [68] (§14) |
| 8 | operando XRD (003) ([69] · Fig. 4K) | 반사 위치 vs 시간 (0–10 h) · NCM111 → NCM851005 | Ni 증가 → 이동 증가 → "greater lattice strain and reduced structural stability" (p.8) | µm · Operando | 충전 중. 액체 전해질 NCM 논문이며 LLZO 계가 아니다 (참고문헌 [69] 제목). | "Limited chemical sensitivity" (Table 1) |
| 9 | 열역학 ΔG 지도 ([70] · Fig. 4L) | 계산값: ΔG (kJ mol⁻¹) vs T (300–700 °C) · P (10⁻⁵–10⁰ bar) | O₂ · 비활성 = 안정 · H₂O, 특히 CO₂ = 자발 반응 (p.8) | — | P_O₂ in air · P_H₂O for 2 wt% H₂O · P_CO₂ in air ([인쇄 · 쪽 그림]) | 본문은 "in situ XRD" 증거라 쓰지만 그림은 ΔG 계산이다 (§14) |
| 10 | 제1원리 전압 곡선 ([90] · Fig. 5A) | 계산값: 산화 2.91 · 3.30 V · 환원 0.05 V · Zr 0.004 V | 창이 0–6 V 보다 좁고 "kinetically constrained" (p.8) | — | 상평형 사슬 | 본문 출처 [75] ↔ 캡션 [90] (§14) |
| 11 | XPS Zr 3d ([90] · Fig. 5B) | fresh vs discharged 의 Zr 3d 성분 · 'Zr 3d₅/₂ (Zr₃O)' 성분 ([인쇄 · 쪽 그림]) | 부분 Zr 환원 → "surface reconstruction and local reduction ... even while the bulk crystal structure remains largely preserved" (p.9) | nm (표면) · ex situ | 방전 조건 [미확인] | — |
| 12 | HAADF/ABF‑STEM + EELS Li‑K ([91] · Fig. 5C–F) | I_Li‑K (% of I_La‑N4,5) vs GB core 거리: 16.87 → 8.07 ([인쇄 · 쪽 그림]) | "Li‐excess space‐charge regions can also form" (p.10) · Li 가 침입형 · 준안정 자리 점유 | Atomic · ex situ | [110] 정대축 (Fig. 5C 표지) | "Beam damage" (Table 1 · TEM 행) |
| 13 | synchrotron XCT ([100] · Fig. 6A–B) | 'X‑ray transparent' 부피 vs 영역 크기 (pristine vs failed) | 증가분을 Li 석출 + 기공 확장으로 "attributed" · "pore connectivity, rather than overall porosity alone" (p.10) | µm · Ex situ (Table 1 · 'No nanoscale detail') | 1150 °C 소결 시편 (캡션) | **Li 와 기공을 구분 못 함** — 원문 문장 p.10 |
| 14 | HAADF‑STEM 평면 결함 ([101] · Fig. 6C–E) | APB 상 · 1/2 <110> 병진 · 간격 ~20–50 nm | 부분 전위 미끄럼 기원 → "may act as stress concentration sites" (p.11) | Atomic · ex situ | — | **참고문헌 [101] 은 LLTO (페로브스카이트)** — garnet 이 아니다 (§14) |
| 15 | cryo‑TEM (+ cryo‑FIB) ([98] · Fig. 6F–H · p.12) | 연마면 밑 미세균열 (평행 · 쐐기형) | 균열이 "pre‐exist ... rather than being solely introduced during surface processing" (p.11) | Atomic · Ex situ (Table 1) | 연마 LLZTO · Pt 보호층 (Fig. 6F 표지) | cryo‑FIB 가 Li 재분포 · 이온빔 허상을 억제 (p.12) · "Complex preparation" (Table 1) |
| 16 | operando KPFM + 전자빔 SEM ([102] · Fig. 6I–J) | CPD 지도 (바이어스 300 mV) · 0 s / 400 s 전자빔 조사 뒤 SEM 형상 | GB 쪽 Li 축적이 "originates from the migration of Li ions ... coupled with the fast lithium transport along GB pathways" (p.12) | nm · 'Ex situ' (Table 1) ↔ 캡션 'Operando KPFM' | 바이어스 300 mV · 전자빔 400 s ([인쇄 · 쪽 그림] '0S' · '400S') | **전자빔이 Li 배출의 구동력** (p.12) — 전기화학 도금과 같은 현상인지는 원문 검토 없음 |
| 17 | operando NDP ([47] · Fig. 7A–C) | Li 농도 깊이 분포 (0–16 µm) · 정규화 NDP 계수 vs 정규화 시간 | "parasitic electronic conduction ... enables the reduction of Li⁺ within the electrolyte interior" (p.12) · 'inside out' 성장 | µm · Operando | Li/LLZO/Cu · 25 · 60 · 100 °C (Fig. 7C 범례) · ³H/⁴He 반응 입자 표지 (Fig. 7A) | "Limited spatial resolution" (Table 1) · 보정 = "instrument calibration and standardization" (p.12) |
| 18 | operando 미세탐침 SEM + FIB 단면 + Weibull ([103] · Fig. 7D–G) | Li 침입 형상 · 폭 30 nm 균열 (Fig. 7F 글자) · 침입 시작 누적 분포 | "defect‐controlled brittle fracture" (p.12) | nm–µm · operando | 접촉력 0.1±0.03 mN · 5±3 mN · 5 mN two‑step ([인쇄 · 쪽 그림] Fig. 7G) | [미확인] |
| 19 | in situ XRCT ([114] · 본문만) | 표면 근처 박리 → 횡균열 전파 | Li 침투가 "intrinsically coupled with mechanically driven crack formation" (p.12) | µm · in situ (본문) ↔ Table 1 'Ex situ' | [미확인] | — |
| 20 | operando 음향 투과 + ⁷Li NMR/MRI (CSI) ([113] · Fig. 7H–J) | 음향 진폭 · 셀 전압 · ⁷Li 화학적 이동 vs 깊이 Z (mm) | 진폭 증가 = Li 소성변형 · 접촉 개선 · 진폭 급감 = "onset of mechanical failure" (p.13) | µm · 'Ex situ/Operando' (Table 1) · CSI 는 'Ex situ' (캡션) | 적층압 13 MPa (p.13) · 0.2 mA cm⁻² (캡션) / '0.2 mA' (그림 글자) | "Low spatial resolution" (Table 1) |
| 21 | 광학 · AFM · XCT ([130] · Fig. 8E–F) · STEM‑EDS ([129] · Fig. 8D) · XPS F 1s · S 2p ([62] · Fig. 8H) | RMS 거칠기 1.92 / 39.5 nm · Li/전해질 계면 단층 단면 · C · O · Ga 지도 · LiCF₃SO₃ · LiF · C‑SOₓ 성분 | 거칠기도 젖음을 지배 · Li₂CO₃–LM 혼합 · 친Li 상간 형성 확인 (p.14) | nm (AFM) · µm (XCT) · ex situ | — | AFM "Surface‐only" · XCT "No nanoscale detail" (Table 1) |
| 22 | XRF 단층 + 파단면 SEM ([117] · Fig. 9A–B) | La · Ta · Zr 3D 농도 지도 · 파단면 형상 | ZrO₂ 의 GB 편석 → 전자 전도 감소 → 입계 덴드라이트 억제 (p.15) | µm · post‑mortem | TaC 보조 소결 | 캡션 문장이 두 사진을 모두 ZrO₂‑LLZTO 로 읽히게 쓴다 (§14) |
| 23 | 압밀 시험 ([134] · Fig. 9C–D) | 압력 vs 정규화 비체적 · SEM | 무질서 → 변형성 → 저온에서도 치밀 (p.15) | — | 최대 하중 ≈ 1000 MPa ([판독 · 쪽 그림]) | 그림의 536.5 · 359.8 MPa 가 무엇인지는 [미확인] |
| 24 | DC 분극 · 전도도 비교 ([135] · Fig. 9E–G) | 2 V 정전압 정규화 전류 · Li⁺ / 전자 전도도 · 3 층 단면 | MIEC 골격이 전류를 고르게 분산 → CCD 100 mA cm⁻² (p.16) | — | 정전압 2 V (캡션) | — |
| 25 | EIS + DRT ([136] · Fig. 9H–J) | Nyquist (0–12 h) · τ 분포 지도 · 계면 저항 vs 시간 (0–70 h) | "suppressed interfacial degradation and more homogeneous lithium plating/stripping" (p.17) | 시간 = h | **휴지 (rest) 60 °C** (캡션). 본문은 'throughout cycling' 이라 쓴다 (§14) | — |
| 26 | ToF‑SIMS · Raman mapping · 4D‑STEM · ML | Table 1 · 전망에서만 다룸 | ToF‑SIMS "Element distribution" · Raman "Bonding, phase, and stress" · 4D‑STEM "strain, lattice rotation, and electrostatic potential" (p.18) | nm / µm | — | ToF‑SIMS "Partially destructive" · Raman "Limited depth" (Table 1) |

### 0b. 우리 W_ad 계산을 실험과 맞댈 잣대 (원문 값으로만)

1. **같은 문헌 안의 W_ad ↔ θ 정합성.** 원문 ([62] 인용) 이 준 값은 W_ad 0.09 J m⁻² · θ ~142° 다 (p.6 · [인쇄]).
   - Young–Dupré (W_ad = γ_Li (1 + cos θ)) 를 쓰면 γ_Li = 0.09 / (1 + cos 142°) = 0.09 / (1 − 0.788) = **0.42 J m⁻²** 다 [카드 산술].
   - 같은 γ 로 Li/LiCF₃SO₃ 를 보면 0.97 J m⁻² ≥ 2γ_Li = 0.85 J m⁻² 이므로 cos θ ≥ 1 → θ = 0° 다 [카드 산술]. 원문의 "approaching 0°" 와 맞는다.
   - 원문은 변환식 · γ_Li 를 적지 않았다 [미확인]. → **우리가 W_ad 를 θ 로 바꿔 실험과 비교할 때는 γ_Li 출처를 반드시 밝힌다.**
2. **계산 θ 와 실험 θ 는 같은 양이 아니다.** 계산 쪽은 0 K 고체 Li(001) 와 완전한 (001) 면 ([62] · 그림 표지) 이다. 실험 쪽은 **용융 Li** 액적 (Fig. 3 캡션 'molten metallic Li' · [63]) 이고 온도는 [미확인] 이다.
   - Li₂CO₃ 위 계산 142° 와 실험 146° 는 4° 차이다 [카드 산술]. 그러나 출처 ([62] vs [63]) · 상태 (고체 vs 용융) · 표면 (이상면 vs 실제 오염층) 이 다르다. **일치로 쓰지 않는다.**
3. **거칠기가 겉보기 젖음을 바꾼다.** RMS 1.92 nm 와 39.5 nm (Fig. 8E · [인쇄 · 쪽 그림]) 는 20.6 배 차이다 [카드 산술]. 이 차이만으로 Li₂CO₃ 를 지우지 않고도 젖음이 달라진다 ([130] · p.14).
   - → 실험 접촉각을 우리 평면 W_ad 와 맞대려면 **RMS 거칠기가 nm 수준인 시편**의 값만 쓴다.
   - 거칠기 보정식 (Wenzel 등) 은 원문에 없다.
4. **W_ad 와 형성에너지를 섞지 않는다.** [62] 의 W_ad 는 클수록 접착이 강한 양수 정의다. [128] 의 계면 형성에너지 E_f 는 음수일수록 유리한 정의다 (Fig. 8B: −0.01 · −0.26 · −1.11 J m⁻²). 부호 · 기준 상태가 다르므로 한 축에 놓지 않는다.
5. **낮은 W_ad 가 언제나 나쁜 것은 아니다.** Chen [128] 은 "the native Li2CO3 layer can act as a lithiophobic interlayer to suppress dendrites" 라고 보고한다 (p.14 · Fig. 8A: 'Lithiophobic Li₂CO₃: Li dendrite suppression' / 'Lithiophilic Li‑In‑F: Interfacial resistance reduction').
   - → W_ad 해석은 축을 나눠 말한다: **젖음 · 계면 저항 축** vs **덴드라이트 억제 축**.
6. **기능 대리 지표.** Li₂CO₃ 를 제거한 LLZO 는 R_int ~2 Ω cm² 다 (p.6 · [63]). 우리 W_ad 가 "젖음이 좋다" 고 말하려면 R_int 같은 측정이 함께 있어야 한다. 원문도 접촉각 · R_int 를 한 문장으로 묶는다.

### 0c. 우리 SEI (Li 금속 쪽) 계산을 실험과 맞댈 잣대

1. **두께 분해 한계.** 상간 두께는 EELS 선주사 3 nm/step 으로 정해졌다 (Fig. 4A).
   - Fig. 4B 에서 빨강 (상간) 으로 칠해진 칸은 0–3 · 3–6 nm 둘이고, 6 nm 부터 초록 (c‑LLZO) 이다 [판독 · 쪽 그림 · 색 구분].
   - 즉 "~6 nm" 는 ±3 nm 단위의 값이다. 우리 계산 상간이 3 nm 보다 얇으면 이런 실험으로는 **구분되지 않는 영역**이라고 표기한다.
2. **상 판정은 '지문 대조' 다.** 상간 정체 (정방 LLZO) 는 O K‑edge pre‑edge 모양을 c‑LLZO · t‑LLZO 기준 스펙트럼과 대조해서 얻었다 (Fig. 4C · p.6). 우리 계산이 새 상간 상을 예측하면 비교할 '지문' (예: 계산 O/S K‑edge) 이 있어야 실험과 맞댈 수 있다.
3. **부동태 판정 기준 (p.6) — 계산으로 바로 쓸 수 있는 형식이다.**
   - "When the interphase is electronically insulating yet Li‐ion conductive, it can act as a passivating layer that stabilizes the interface. In contrast, when it possesses finite electronic conductivity, continuous electron transfer may drive further decomposition, leading to interphase thickening and increased interfacial resistance."
   - → 우리 SEI 후보 상마다 **gap · Li 이온 장벽** 두 축을 함께 낸다.
4. **에너지 준위 정렬 (Park [67]).** 이상적 종단은 처음에는 전자 유출을 막는다. 그러나 Li 가 삽입되면 midgap 준위가 생겨 CBM 이 내려간다 (p.6).
   - 도핑 LLZO 에서는 GW 로 국재 준위 · CBM 이 Li E_F 아래에 놓일 수 있다 (p.10).
   - 판정식은 원문 표기로 "E*F > E*empty" (p.10) 다. 아래첨자 글꼴이 깨진 채 찍혀 기호 정확형은 [미확인] 이다.
   - → 우리 Li/LPSCl 계면 계산도 **Li 삽입 전후 CBM vs Li E_F** 를 비교하는 같은 틀로 볼 수 있다. PBE gap 과소평가 때문에 GW · 혼성 함수 보정 문제가 그대로 따라온다 ([D] '비교 시 주의').
5. **열역학 vs 속도론.** 원문은 "cannot be evaluated solely based on thermodynamic decomposition potentials but must also consider kinetic constraints" 라고 쓴다 (p.8). 이는 우리 [D] 의 층① (분해 onset) / 층② 구분과 같은 방향의 경고다.
6. **LPSCl 고유 SEI 는 원문에 없다.** 원문의 Li 쪽 상간은 전부 LLZO 의 이야기다 (t‑LLZO · Zr 환원 · Li₂O/La₂O₃/Zr 아산화물). 황화물 SEI 조성 · 두께 · 전자 성질은 **원문에 없음**이다.

### 0d. garnet → LPSCl 옮김 판정표 (원문 근거 / 우리 판단 구분)

'판정' 열은 우리 판단이다. 원문 밖 지식을 쓴 곳은 '원문 밖' 이라 적었다.

| garnet 쪽 결론 | 원문 근거 | 판정 | 이유 |
|---|---|---|---|
| 상간이 전자 절연 + Li⁺ 전도면 부동태 · 전자 전도가 있으면 계속 두꺼워짐 | p.6 | **옮김 (틀)** | 물질과 무관한 판정식이다. 값은 LPSCl SEI 상으로 새로 계산해야 한다. |
| Li 접촉 시 ~6 nm 정방 상간 · Zr 부분 환원 | p.6 · p.8–9 · Fig. 4A–C · 5B | **옮기지 않음** | LLZO 고유 화학이다. LLZO 환원 한계 ~0.05 V (Fig. 5A) vs 우리 LPSCl 1.717 V ([D]) — LPSCl 은 Li 에 대해 열역학 구동력이 훨씬 크다. |
| 전기화학 창은 열역학 값만으로 못 정함 (속도론 제약) | p.8 | **옮김 (틀)** | 우리 [D] 의 층①/층② 구분과 같은 방향이다. 수치 (0.05–2.91 V) 는 옮기지 않는다. |
| Li 삽입 → midgap → CBM 하강 → 환원 | p.6 · Fig. 4D–F | **옮김 (분석법) · 결론은 옮기지 않음** | Li/LPSCl 계면에 같은 정렬 분석을 할 수 있다. LLZO 결론을 LPSCl 결론으로 쓰지 않는다. |
| 도펀트 (Ta · Nb) d 궤도 국재 준위 | p.10 · Fig. 5G–I | **옮기지 않음** | 우리 comp1 · modelc 는 무도핑이다. 도핑하면 새로 계산한다. |
| SCL 이 Li 과잉일 수도 있음 (GB) | p.10 · Fig. 5C–F | **조건부** | 소결 산화물 GB 의 원자상 관측이다. 황화물 GB 의 SCL 은 원문에 없다. |
| 전자 누설 → 내부 Li 핵생성 ('inside out') | p.12 · Fig. 7A–C | **옮김 (부분)** | **Fig. 7C 에 Li₃PS₄ (황화물) 곡선이 있고, 100 °C 에서 정규화 계수가 ≈1.13 까지 오른다** [판독 · 쪽 그림 · ±0.02]. 본문은 LiPON 만 언급한다. LPSCl 자체 자료는 없다. |
| 기공 연결성이 기공률보다 중요 | p.10 · Fig. 6A–B | **옮김 (틀)** | 기하 · 역학 일반이다. LPSCl 은 냉간 압착 펠릿이라 기공 구조가 다르다 (원문 밖). |
| Li 침입 = Weibull · 결함 지배 취성 파괴 | p.12 · Fig. 7G | **조건부** | 통계 판정 방법은 옮길 수 있다. LPSCl 은 더 연하다 (우리 E_VRH 22–28 GPa · [D]). LLZO 탄성률 · 파괴인성 값은 원문에 없어 비교 불가. |
| GB 가 Li 우선 축적 자리 | p.12 · Fig. 6I–J | **조건부** | 소결 GB vs 압착 입자 경계다 (원문 밖). 원문의 관측은 전자빔으로 유도한 배출이다 (§0a #16). |
| 표면 Li₂CO₃/LiOH 가 젖음 · R_int 지배 | p.5–6 · Fig. 3 | **틀만 옮김** | '표면 화학 상태가 계면 저항을 지배' 라는 틀은 옮긴다. 황화물의 공기 반응 산물은 **원문에 없음**. |
| 거칠기가 겉보기 젖음 지배 | p.14 · Fig. 8E | **옮김 (틀)** | 기하 효과다. |
| 열 세정 창 400–500 °C | p.5 · Fig. 3E | **옮기지 않음** | 황화물 열처리 근거가 원문에 없다. |
| 양극 공소결 비호환 (600 · 700 · >1000 °C) | p.6–8 | **옮기지 않음** | 고온 공소결 공정에 한정된다. 황화물 공정은 원문에 없다. |
| CCD 0.5–1.5 mA cm⁻² (RT) | p.12 | **옮기지 않음** | LLZO 수치다. |
| 적층압 13 MPa 에서 Li 소성변형 → 접촉 개선 · 음향 진폭 급감 = 기계 파손 시작 | p.13 · Fig. 7H–I | **옮김 (측정법)** | 수치는 옮기지 않는다. |
| DRT 로 계면 저항 성장 추적 | p.17 · Fig. 9H–J | **옮김 (측정법)** | 원 실험이 휴지 (rest) 실험이라는 점 (§14) 을 같이 적는다. |

---

## 1. 한 줄 요약

garnet (LLZO) 고체전해질의 파손을 네 축으로 나눈다: **표면 오염 → Li/양극 계면 화학 · 전기화학 불안정 → 공간전하 · 전자 누설 → 기공 · 균열 · GB 를 따라가는 전기‑화학‑기계 Li 침투**. 그리고 각 축을 드러낸 측정 기법 (APXPS · in situ TEM/EELS · NDP · XCT · cryo‑TEM · KPFM · NMR/MRI · DRT 등) 의 대표 사례를 인용 그림 9 장과 비교표 1 장으로 모은 미니리뷰다.

새 데이터 · 정량 상관은 없다. 출처 표기 오류 (본문 ↔ 캡션 ↔ 참고문헌) 가 여러 곳 있어서, 인용할 때는 원전을 다시 확인해야 한다.

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Y.‐F. Wang · … · S.‐Y. Li (KUST · Yunnan U · UNSW) | *Rare Metals* 45, e70746 (2026 · 11 호) | 10.1002/rar2.70746 | Li₇La₃Zr₂O₁₂ 계 (Al · Ta · Nb · Ga · Ga/Sc 치환 · LLZTO) · Li₂CO₃/LiOH · LCO · NCM · LiCF₃SO₃ · In/LiInF₄ · ZrO₂‑LLZTO · a‑LLZTO · MIEC garnet (Nd/Cr/Ce/Nb‑LGPZ) | Mini Review |

**동기 (p.1–2)**
- Li 금속 음극의 이론 용량은 3860 mAh g⁻¹ · 전위는 −3.04 V vs SHE 다 [인쇄 p.1–2].
- LLZO 는 "the most balanced overall properties" 를 가진다 [인쇄 p.2]. 그러나 강성 · 계면 접촉 불량 · 부반응 · SCL · Li₂CO₃ 오염 · 상호확산 때문에 실용화가 늦다 [인쇄 p.2].
- 파손 경로는 "buried solid–solid interfaces" 에 묶여 동적으로 변한다. 그래서 ex situ 기법으로는 관찰 · 분리가 어렵다 [인쇄 p.2].

**질문**: 고급 특성 분석이 (a) 파손 기원을 어떻게 드러냈고, (b) 그 이해가 설계 (표면 화학 조절 · 미세구조 공학) 를 어떻게 이끌었으며, (c) 전기화학 측정으로 어떻게 검증되는가 (p.3–4 · 'closed‐loop framework').

**구성 (원문 절)**
- §1 서론 (Fig. 1 · Fig. 2)
- §2 Interfacial Instability
  - 2.1 Chemical: 2.1.1 Air · 2.1.2 Li Anode · 2.1.3 Cathode (Fig. 3 · Fig. 4)
  - 2.2 Electrochemical (Fig. 5)
- §3 Chemo‑Mechanical Coupling and Lithium Penetration: 3.1 Microstructural Heterogeneity (Fig. 6) · 3.2 Electro‑Chemo‑Mechanical Degradation (Fig. 7)
- §4 Design Strategies: 4.1 Surface Chemical Regulation (Fig. 8) · 4.2 Microstructure Engineering (Fig. 9A–G) · 4.3 Electrochemical Performance Verification (Fig. 9H–J · Table 1)
- §5 Conclusions and Perspectives (전망 5 개)

**문헌 선정 기준 · 검색 방법**: **원문에 없음** [미확인]. 체계적 문헌고찰 형식이 아니다.

## 3. 핵심 수치 총정리 ★

모든 값은 인용 원전의 값을 리뷰가 옮긴 **소환값**이다. 우리 값과 섞지 않는다.

### 3a. 서론 · 전해질 일반

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| 흑연 이론 용량 | 372 mAh g⁻¹ | [인쇄] p.1 | — |
| Li 금속 이론 용량 | 3860 mAh g⁻¹ | [인쇄] p.1–2 | [5] (참고문헌 [5] 제목은 NaSICON 열전도 — §14) |
| Li 전위 | −3.04 V vs SHE | [인쇄] p.2 | [5] |
| 황화물 σ | ~10⁻² S cm⁻¹ | [인쇄] p.2 | [16] |
| 할로겐화물 σ | ~10⁻³ S cm⁻¹ | [인쇄] p.2 | [17, 18] |
| 고분자 σ | ~10⁻⁵ S cm⁻¹ | [인쇄] p.2 | [12, 19, 20] |
| LLZO σ | 0.1–1 mS cm⁻¹ (= 10⁻⁴–10⁻³ S cm⁻¹ [카드 산술]) | [인쇄] p.2 | [22] |
| LLZO 전기화학 창 (통용값) | 0–6 V vs Li⁺/Li | [인쇄] p.2 | [23] |
| 도핑 · 엔트로피 공학 뒤 σ (상온) | ~10⁻³ S cm⁻¹ | [인쇄] p.2 | [31–35] |
| 치환 원소 예 | Al · Ta · Nb · Sm · Y | [인쇄] p.2 | [26–28] |
| Vardar: LLZO 위 LCO 박막 | ~20 nm (실험실 XRD 로는 안 보이고 synchrotron XRD 로 보임) · 소둔 뒤 Li₂CO₃ · La₂Zr₂O₇ · LaCoO₃ | [인쇄] p.2 | [46] |

### 3b. 표면 오염 · 젖음 · 접착 (§2.1.1 · Fig. 3)

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| 열 세정 창 | 400–500 °C (Li₂CO₃ · LiOH 분해) | [인쇄] p.5 · Fig. 3E | [60] |
| 정보 깊이 | ~15 nm | [인쇄] Fig. 3 캡션 (E) | [60] |
| 결합에너지 보정 | adventitious C 1s 284.8 eV | [인쇄] p.5 | — |
| 가열 프로그램 | 100 → 600 °C 가열 · '2h Rest' · 600 → 100 °C 냉각 | [인쇄 · 쪽 그림 글자] Fig. 3E | [60] |
| 표면 LLZTO 분율 (회색 영역 윗선) | 가열 시작 100 °C ≈ 20 % → 600 °C · 휴지 ≈ 80 % → 냉각 끝 100 °C ≈ 45 % | [판독 · 쪽 그림 · 0–100 % 눈금 20 % 간격 사이 보간 · ±10 %] | [60] |
| LiOH 띠 | 가열 ≈ 450 °C 부터 냉각 ≈ 450 °C 까지 · 두께 최대 ≈ 10–15 % | [판독 · 쪽 그림 · ±50 °C · ±5 %] | [60] |
| APXPS H₂O 압력 단계 | UHV RT · 1E‑6 · 1E‑4 · 1E‑2 · 0.5 mbar · UHV · 0.5 mbar H₂O+CO₂ · UHV | [인쇄 · 쪽 그림 글자] Fig. 3A | [59] |
| O 1s 성분 표지 | CO₂(g) · H₂O(g) · H₂O(a) · CO₃²⁻ · OH⁻ · O (lattice) | [인쇄 · 쪽 그림 글자] Fig. 3A | [59] |
| O₂ 분위기 단계 | 25 °C Vacuum · 110 · 250 · 350 · 400 °C O₂ · 400 °C O₂ 1h · 110 °C O₂ post HT | [인쇄 · 쪽 그림 글자] Fig. 3F | [61] |
| **W_ad Li(001)\|Li₂CO₃(001)** | **0.09 J m⁻²** · θ ~142° | [인쇄] p.6 · Fig. 3G | [62] (DFT) |
| **W_ad Li(001)\|LiCF₃SO₃(001)** | **0.97 J m⁻²** · θ → 0° ('complete wetting') | [인쇄] p.6 · Fig. 3H | [62] (DFT) |
| 원문 숫자에 맞는 γ_Li | ≈ 0.42 J m⁻² | [카드 산술] 0.09 / (1 + cos 142°) · 원문은 적지 않음 | — |
| 용융 Li 접촉각 · Li₂CO₃ 위 | 146° ('High‑resistance interface') | [인쇄 · 쪽 그림 글자] Fig. 3I | [63] |
| 용융 Li 접촉각 · LLZO 위 | 95° ('Low‑resistance interface') | [인쇄 · 쪽 그림 글자] Fig. 3J | [63] |
| Li₂CO₃ 제거 뒤 계면 저항 | ~2 Ω cm² (중간층 없이) | [인쇄] p.6 | [63] |
| 용융 Li 온도 · 측정 분위기 | — | [미확인] | — |

### 3c. Li 계면 · 전기화학 안정성 (§2.1.2 · §2.2 · Fig. 4A–F · Fig. 5)

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| **t‑LLZO 상간 두께** | **~6 nm** (Li/c‑Li₇₋₃ₓAlₓLa₃Zr₂O₁₂) | [인쇄] p.6 | [66] |
| EELS 선주사 | 3 nm / step · '0‑nm position' = 계면 | [인쇄 · 쪽 그림 글자] Fig. 4A | [66] |
| EELS 칸 | −3–0 nm (파랑 · Li) · 0–3 · 3–6 nm (빨강) · 6–9 … 21–24 nm (초록) | [인쇄 · 쪽 그림 글자 · 색 판독] Fig. 4B | [66] |
| 정전위 (E) | ⟨V_Li⟩ = 3.1±0.3 eV · ⟨V_LLZO⟩ = −4.6±0.2 eV · ΔV_LLZO = −7.6 eV · ΔV_Li = +2.6 eV | [인쇄 · 쪽 그림 글자] Fig. 4E | [67] |
| 정전위 (F) | ⟨V_Li⟩ = 3.1±0.3 eV · ⟨V_LLZO⟩ = −4.7±0.1 eV · ΔV_LLZO = −7.7 eV · ΔV_Li = +2.2 eV | [인쇄 · 쪽 그림 글자] Fig. 4F | [67] |
| 정전위 축 | Z 0–30+ Å · −10–6 eV | [인쇄 · 쪽 그림 눈금] Fig. 4E–F | [67] |
| **계산 산화 onset** | **~2.91 V** → Li₂O₂ + Li₆Zr₂O₇ + La₂O₃ | [인쇄] p.8 · [인쇄 · 쪽 그림 글자] Fig. 5A '2.91 V' | 본문 [75] / 캡션 [90] (§14) |
| O₂ 발생 | > 3.3 V (Li₂O₂ 산화) · 그림 '3.30 V' | [인쇄] p.8 · Fig. 5A | 〃 |
| 2.91–3.30 V 사이 중간 표지 | 붉은 글자 하나가 겹쳐 있음 | [미확인] (쪽 그림 해상도) | 〃 |
| **계산 환원 한계** | **~0.05 V** → Li₂O + La₂O₃ + Zr 아산화물 | [인쇄] p.8 · Fig. 5A '0.05 V' | 〃 |
| Zr 금속 환원 | 0.004 V ('Zr₃O (reduced to Zr at 0.004 V)') | [인쇄 · 쪽 그림 글자] Fig. 5A | 〃 |
| 계산 창 폭 | 2.86 V | [카드 산술] 2.91 − 0.05 | — |
| 축 | 0–4 V vs Li/Li⁺ · 0–500 mAh g⁻¹ | [인쇄 · 쪽 그림 눈금] Fig. 5A | — |
| Zr 3d (방전 뒤) | 저결합에너지 성분 'Zr 3d₅/₂ (Zr₃O)' 추가 · 축 189–174 eV | [인쇄 · 쪽 그림 글자] Fig. 5B | [90] |
| SCL Li‑K 세기 | GB core 가장자리 16.87 → bulk 8.07 (% of I_La‑N4,5) | [인쇄 · 쪽 그림 글자] Fig. 5E | [91] |
| 비 | 2.09 배 | [카드 산술] 16.87 / 8.07 | — |
| SCL 폭 | ≈ 40 nm (SCL/Bulk 경계 점선) | [판독 · 쪽 그림 · 30–50 nm 눈금 사이 보간 · ±3 nm] Fig. 5E | [91] |
| GW/DFT 정렬 숫자 | −0.85 eV · −0.54 eV · +0.18 eV · +0.45 eV · 3.11 eV · +4.82 eV | [인쇄 · 쪽 그림 글자] Fig. 5G | [67] |
| 위 숫자의 준위 배정 | CBM_DFT · CBM_GW · VBM_DFT · VBM_GW · Li E_F 표지는 있으나 숫자별 대응은 본문 설명 없음 | [미확인] | — |
| 도핑 모형 | Nb x = 0.75, y = x (Fig. 5G) · Ta x = 0.25, y = x (Fig. 5H) · 본문 'Ta‐ and Nb‐doped LLZO with x = 0.75' | [인쇄] 캡션 · p.10 | [67] |
| Ga 자리 | 저농도 = 사면체 Li 24d · Sc 가 많은 Ga/Sc 이중치환 = 일부 팔면체 96h 로 이동 → Li 퍼콜레이션 방해 | [인쇄] p.6 | [74] |
| 이차상 | La₂Zr₂O₇ · LiGaO₂ | [인쇄] p.6 | [75–77] |

### 3d. 양극 계면 (§2.1.3 · Fig. 4G–L)

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| 산화물 치밀화 공소결 온도 | > 1000 °C | [인쇄] p.6 | [78, 79] |
| LCO + 'Al‐doped' LLZO 소둔 | 700 °C → 저항성 t‑LLZO (Al 이 LCO 로 확산) | [인쇄] p.8 (참고문헌 [80] 제목은 Ta 치환 — §14) | [80] |
| LCO/Ta‑LLZO 분말 소결 | 600 °C → La₂Zr₂O₇ · LaCoO₃ (XRD) | [인쇄] p.8 | [81] |
| LCO · NCM / LLZO | 700 °C → Co · La · Zr 상호확산 · t‑LLZO · 가열 없이 접촉 → > 3.0 V vs Li⁺/Li 비가역 분해 | [인쇄] p.8 | [88] (그림은 [68] — §14) |
| Li‑rich LNM vs NMC811 / Ga‑LLZO | Li‑rich LNM 이 더 강하게 반응해 비전도 상간이 더 많음 | [인쇄] p.8 | [87] |
| operando XRD 계열 | NCM111 · 523 · 622 · 721 · 811 · 851005 · 0–10 h | [인쇄 · 쪽 그림 글자] Fig. 4K | [69] |
| ΔG 지도 — O₂ | 등고선 120 · 160 · 200 · 240 · 280 · 320 · 360 (모두 양) | [인쇄 · 쪽 그림 글자] Fig. 4L 1 번째 | [70] |
| ΔG — 비활성 (기체 없음) | 등고선 48 · 44 · 40 · 36 · 32 (양 · **세로선**) | [인쇄 · 쪽 그림 글자] Fig. 4L 2 번째 | [70] |
| ΔG — H₂O | 등고선 −80 · 0 · 80 · 160 · 240 (그림 안에서 부호가 바뀜) · 'P_H₂O for 2 wt% H₂O' | [인쇄 · 쪽 그림 글자] Fig. 4L 3 번째 | [70] |
| ΔG — CO₂ | 등고선 −400 · −320 · −240 · −160 · −80 · 0 · 'P_CO₂ in air' | [인쇄 · 쪽 그림 글자] Fig. 4L 4 번째 | [70] |
| 색막대 · 축 | ΔG −400–400 kJ mol⁻¹ · T 300–700 °C · P_O₂ 10⁻⁵–10⁰ bar | [인쇄 · 쪽 그림 눈금] Fig. 4L | [70] |
| 본문 요약 | H₂O, 특히 CO₂ 에서 300–700 °C 에 걸쳐 ΔG < 0 | [인쇄] p.8 | [70] |

정합성 확인 두 가지.
- 비활성 패널의 등고선이 세로선이다. 기체가 없는 반응이면 ΔG 가 압력과 무관하니 그래야 한다 → 판독이 맞는다.
- Fig. 4L 아래 반응식 네 개 가운데 앞의 세 식 (2O₂ → 4Li₂O₂ · 기체 없음 → 4Li₂O · 4H₂O → 8LiOH, 각각 + LaCoO₃ + La₂Zr₂O₇) 은 쪽 그림 글자대로 Li 8 = 7 + 1 · O · La · Zr · Co 균형이 맞는다 [카드 산술].
- CO₂ 식의 Li₂CO₃ 계수는 쪽 그림 글자로 확인하지 못했다 [미확인]. 질량 보존상 **4Li₂CO₃** 여야 한다 [카드 산술: Li 8 · C 4 · O 12 + 2 + 8 = 22 = 4×3 + 3 + 7].
- H₂O 패널은 0 등고선이 그림 안을 지난다 (저온 · 고압 쪽이 음). 그러니 "넓은 온도 범위에서 음" 은 CO₂ 패널에 더 맞고, H₂O 는 조건부다. 교차 온도는 [미확인].

### 3e. 미세구조 · 기계 · Li 침투 (§3 · Fig. 6 · Fig. 7)

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| 평면 결함 (APB) 간격 | ~20–50 nm · (001) 투영 · 1/2 <110> 병진 + 계면 원자층 1 개 | [인쇄] p.11 | [101] (참고문헌은 LLTO — §14) |
| XCT 부분 부피 | 그림 '50 µm · 300 µm · 500 µm' (축척 25 · 150 · 250 µm) ↔ 캡션 '(50, 300, and 500 μm³)' | [인쇄 · 쪽 그림 글자] Fig. 6A · [인쇄] 캡션 | [100] |
| 시편 소결 온도 | 1150 °C | [인쇄] Fig. 6 캡션 (B) | [100] |
| X‑선 투명 부피 (누적) — failed | 0.1 µm ≈ 3.1×10⁷ µm³ → 2 µm ≈ 2.3×10⁷ → 10 µm ≈ 0.3×10⁷ → ~30 µm ≈ 0 | [판독 · 쪽 그림 · y 1×10⁷ 눈금 보간 ±0.2×10⁷ · x 로그 ±0.1 decade] Fig. 6B | [100] |
| 〃 — pristine | 0.1 µm ≈ 1.7×10⁷ µm³ → ~2 µm 까지 평탄 → 5 µm ≈ 0.5×10⁷ → 10–20 µm ≈ 0 | [판독 · 쪽 그림 · 같은 오차] Fig. 6B | [100] |
| failed / pristine (가장 작은 크기 칸) | ≈ 1.8 배 | [카드 산술] 3.1 / 1.7 (판독값 · ±0.2) | — |
| KPFM 바이어스 | 300 mV | [인쇄] Fig. 6 캡션 (I) | [102] |
| 전자빔 조사 시간 | 0 s · 400 s | [인쇄 · 쪽 그림 글자] Fig. 6J '0S' · '400S' | [102] |
| **LLZO CCD (상온)** | **0.5–1.5 mA cm⁻²** | [인쇄] p.12 | [108, 109] |
| 액체 전해질 CCD | 4–10 mA cm⁻² (LLZO 의 2.7–20 배 [카드 산술: 4/1.5 · 10/0.5]) | [인쇄] p.12 | [110] |
| NDP 시점 | 0 · 10,440 · 17,640 · 28,800 s | [인쇄 · 쪽 그림 글자] Fig. 7B | [47] |
| NDP 깊이 축 | 16 → 0 µm (Bulk 16–~8 µm · Surface ~8–0 µm 띠) | [인쇄 · 쪽 그림 눈금 · 띠 경계 판독] Fig. 7B | [47] |
| NDP Li 농도 크기 | 축 글자를 '×10²²' 로 읽으면 정점이 금속 Li 원자 밀도 (≈ 4.6×10²² cm⁻³ · 물리 상수 · 원문 밖 · 확인용) 의 약 10 배가 되어 맞지 않는다 | **[미확인]** (쪽 그림에서 글자 확인 못 함 · 산술에 안 씀) | [47] |
| NDP 정규화 계수 (t/t₀ = 1) | LLZO‑100 °C ≈ 1.19–1.20 · Li₃PS₄‑100 °C ≈ 1.12–1.13 · LLZO‑60 °C ≈ 1.03–1.04 · Li₃PS₄‑60 °C ≈ 1.02–1.03 · Li₃PS₄‑25 °C · LLZO‑25 °C · LiPON‑25 °C ≈ 1.00–1.01 | [판독 · 쪽 그림 · 1.00–1.20 눈금 0.05 간격 보간 · ±0.01–0.02] Fig. 7C | [47] |
| LLZO‑100 °C 상승 시작 | t/t₀ ≈ 0.35–0.45 | [판독 · 쪽 그림 · ±0.05] | [47] |
| 침입 균열 폭 | 30 nm | [인쇄 · 쪽 그림 글자] Fig. 7F | [103] |
| 접촉력 | 0.1±0.03 mN · 5±3 mN · '5 mN two‑step contact' | [인쇄 · 쪽 그림 글자] Fig. 7G | [103] |
| Weibull (파랑 상자) | d₀ = 10 ± 1.7 µm · k = 1.2 ± 0.2 | [인쇄 · 쪽 그림 글자] Fig. 7G | [103] |
| Weibull (주황 상자) | d₀ = 4.7 ± 0.45 µm · k = 1.7 ± 0.3 | [인쇄 · 쪽 그림 글자] Fig. 7G | [103] |
| 색 ↔ 접촉력 대응 | 파랑 = 0.1 mN · 주황 = 5 mN (범례 색 대조) | [판독 · 쪽 그림] | — |
| d₀ 비 | 2.1 배 (힘이 크면 특성 크기가 작다) | [카드 산술] 10 / 4.7 | — |
| Weibull 축 | Ln(Ln(1/(1−P_f))) −5–1 · Ln[d_fail (m)] −15 – −11 | [인쇄 · 쪽 그림 눈금] Fig. 7G | [103] |
| 적층압 (음향 실험) | 13 MPa | [인쇄] p.13 | [113] |
| 음향 진폭 급감 | ~164 h | [인쇄] p.13 | [113] |
| 전기화학 단락 | ~169 h · 0.2 mA cm⁻² (캡션) · 그림 글자 '0.2 mA' | [인쇄] Fig. 7 캡션 (H) · [인쇄 · 쪽 그림 글자] | [113] |
| 도금 전압 평탄 | ≈ 0.04 V · ≈ 10 h – ≈ 150 h | [판독 · 쪽 그림 · 0.01 V 눈금 보간 ±0.003 V · ±5 h] Fig. 7H | [113] |
| 단락 직전 | ≈ 0.06 V 로 올랐다가 0 근처로 떨어짐 (이후 'OCV') | [판독 · 쪽 그림 · ±0.005 V] Fig. 7H–I | [113] |
| 확대 그림의 사건 순서 | 진폭 (빨강) 급감 ≈ 165 h (전압이 한 단 오르는 시점) → 전압 붕괴 ≈ 169 h | [판독 · 쪽 그림 · 160–175 h 눈금 5 h 간격 보간 · ±1 h] Fig. 7I | [113] |
| ⁷Li CSI | 금속 Li 신호 ≈ 240–270 ppm (전해질 깊이 Z 안 · 점선 상자) · LLZO 신호 ≈ 0–20 ppm | [판독 · 쪽 그림 · 300–0 ppm 눈금 100 ppm 간격 · ±10 ppm] Fig. 7J | [113] |

### 3f. 설계 전략 · 검증 (§4 · Fig. 8 · Fig. 9)

| 항목 | 값 | 표지 · 위치 | 인용 |
|---|---|---|---|
| 계면 형성에너지 | In\|Li₂CO₃ −0.01 · In\|LLZTO −0.26 · LiInF₄\|LLZTO −1.11 J m⁻² | [인쇄] p.14 · Fig. 8B | [128] (DFT) |
| RMS 거칠기 | 'LLZTO‑S' 1.92 nm · 'Li₂CO₃‑S' 39.5 nm (z 눈금 ±25 nm · ±250 nm) | [인쇄 · 쪽 그림 글자] Fig. 8E | [130] |
| 거칠기 비 | 20.6 배 | [카드 산술] 39.5 / 1.92 | — |
| 얇은 Li 음극 | "down to 0.78 μm" | [인쇄] 참고문헌 [62] 제목 (본문엔 수치 없음) | [62] |
| XPS F 1s | LiCF₃SO₃ 주 성분 ≈ 688–689 eV · LiF 작은 성분 ≈ 685 eV | [판독 · 쪽 그림 · 690–685 eV 눈금 · ±0.5 eV] Fig. 8H | [62] |
| XPS S 2p | LiCF₃SO₃ ≈ 169–170 eV · C‑SOₓ 성분 | [판독 · 쪽 그림 · 175–165 eV 눈금 · ±1 eV · 거칠음] Fig. 8H | [62] |
| 압밀 곡선 글자 | 536.5 MPa · 359.8 MPa | [인쇄 · 쪽 그림 글자] Fig. 9C · **뜻은 본문 · 캡션에 없음 [미확인]** | [134] |
| 압밀 최대 하중 | ≈ 1000 MPa | [판독 · 쪽 그림 · 0–1200 MPa 눈금 200 간격 · ±50] Fig. 9C | [134] |
| 정규화 비체적 축 | 0.8–2.4 | [인쇄 · 쪽 그림 눈금] Fig. 9C | [134] |
| **MIEC 3D garnet CCD** | **up to 100 mA cm⁻²** · 60 mA cm⁻² 안정 도금/탈리 | [인쇄] p.16 | [135] |
| DC 분극 | 정전압 2 V | [인쇄] Fig. 9 캡션 (E) | [135] |
| 정규화 전류 | Ta‑LLZ ≈ 2×10⁻⁶ · MIEC 4 종 (Nd/Cr/Ce/Nb‑LGPZ) ≈ 10⁻² 대 (0.005–0.05) mA cm⁻² | [판독 · 쪽 그림 · 로그 눈금 ±0.3 decade] Fig. 9E | [135] |
| 전도도 비교 | Li⁺ ≈ 10⁻⁴ S cm⁻¹ (다섯 시료 모두) · 전자: Ta‑LLZ ≈ 10⁻⁹ · MIEC ≈ 10⁻⁶–10⁻⁵ S cm⁻¹ | [판독 · 쪽 그림 · 로그 눈금 ±0.5 decade] Fig. 9F | [135] |
| EIS/DRT 조건 | Li/LLZO‑S₀.₀₅F₀.₂₀/Li · **휴지 (rest) 60 °C** · 0–12 h | [인쇄] Fig. 9 캡션 (H–J) · [인쇄 · 쪽 그림] 색막대 | [136] |
| DRT 주 봉우리 | τ ≈ 10⁻⁴ s (가장 강함) · 둘째 ≈ 10¹ s | [판독 · 쪽 그림 · 로그 눈금 ±0.3 decade] Fig. 9I | [136] |
| 저항 증가율 — 'LLZO‑S₀.₀₅F₀.₂₀' (파랑) | K₁ = 10.61 Ω/h · K₂ = 1.23 Ω/h | [인쇄 · 쪽 그림 글자] Fig. 9J | [136] |
| 저항 증가율 — 'LLZSOF‑0.15' (빨강) | K₁ = 3.82 Ω/h · K₂ = 0.31 Ω/h | [인쇄 · 쪽 그림 글자] Fig. 9J | [136] |
| 계면 저항 (파랑) | ≈ 95 Ω (시작) → ≈ 150 Ω (~6 h 꺾임) → ≈ 230 Ω (70 h) | [판독 · 쪽 그림 · 50 Ω 눈금 보간 ±10 Ω] Fig. 9J | [136] |
| 계면 저항 (빨강) | ≈ 85 Ω (시작) → ≈ 105 Ω (~5 h 꺾임) → ≈ 130 Ω (70 h) | [판독 · 쪽 그림 · ±10 Ω] Fig. 9J | [136] |
| 판독 ↔ 기울기 정합 | 파랑 1.23 × 60 h ≈ 74 Ω (판독 ≈ 80) · 빨강 0.31 × 60 h ≈ 19 Ω (판독 ≈ 25) | [카드 산술] | — |
| K 비 | K₁ 2.8 배 · K₂ 4.0 배 (파랑 / 빨강) | [카드 산술] 10.61/3.82 · 1.23/0.31 | — |

## 4. 방법 — 리뷰의 범위 · 인용 실험 조건 ★

### 4a. 리뷰 자체의 방법

- 저자가 직접 실험하거나 계산한 것은 0 이다. 그림 9 장은 모두 인용 원전에서 "Reproduced with permission" 으로 가져왔다 (Fig. 3–9 캡션). 단 **Fig. 1 · Fig. 2 는 출처 표기가 없다** (자체 도식으로 보이지만 Fig. 2 의 기법 삽화는 출처가 있어야 할 그림이다 — §10).
- 참고문헌 146 편 [인쇄 p.19–24] · 가장 오래된 것 2007 ([25] Murugan) · 2026 년 문헌 다수.
- 문헌 검색 · 선정 기준 · 포함/제외 규칙은 **원문에 없음** [미확인].
- 자료 공개: "Data sharing is not applicable to this article as no datasets were generated or analyzed during the current study." (p.19).

### 4b. 인용 실험의 재료 · 조성 · 공정 · 측정 조건 (원문에 적힌 만큼)

| 원전 | 재료 · 조성 | 공정 | 측정 조건 | 제조사 · 등급 · 입자 크기 |
|---|---|---|---|---|
| [59] Zhang 2024 | LLZO | — | H₂O 1E‑6–0.5 mbar · H₂O+CO₂ 0.5 mbar · APXPS/APXAS (AEY · TEY) | [미확인] |
| [60] Siniscalchi 2024 | LLZTO | 600 °C 까지 가열 · 2 h 휴지 | NAP‑XPS · ~15 nm | [미확인] |
| [61] Wang 2024 | garnet | — | O₂ 분위기 · 25–400 °C · 400 °C 1 h | [미확인] |
| [62] Ji 2024 | LLZTO · TfOH 처리 → LiCF₃SO₃ + LiF | 용융 Li → 긁어 얇게 (Fig. 8G) | DFT W_ad · SEM · EDS · XPS | [미확인] |
| [63] Sharafi 2017 | LLZO · Li₂CO₃ | — | 용융 Li 접촉각 · 온도 [미확인] | [미확인] |
| [66] Ma 2016 | c‑Li₇₋₃ₓAlₓLa₃Zr₂O₁₂ | Li 접촉 (in situ) | HAADF‑STEM · EELS 3 nm/step | [미확인] |
| [67] Park 2025 | LLZO · Ta/Nb‑LLZO (x = 0.25 · 0.75 · y = x) | — | DFT · GW (함수 · 코드 [미확인]) | — |
| [68] Demuth 2023 | LLZO‑NCM 복합 양극 | 소결 온도 변화 (값 [미확인]) | HRTEM · FFT · IFFT | [미확인] |
| [69] de Biasi 2017 | NCM111 … NCM851005 | — | operando XRD (003) · 0–10 h 충전 | [미확인] |
| [70] Kim 2022 | LLZO + LiCoO₂ | — | 열역학 ΔG · 300–700 °C · P 10⁻⁵–10⁰ bar | — |
| [80] Ye 2023 | LCO + LLZO (본문 'Al‐doped' · 제목 Li₆.₆La₃Zr₁.₆Ta₀.₄O₁₂) | 700 °C 소둔 | — | [미확인] |
| [81] Zhang 2018 | LCO/Ta‑LLZO 분말 | 600 °C 소결 | XRD | [미확인] |
| [88] Park 2016 | LCO · NCM / LLZO | 700 °C | HRTEM · IFFT · > 3.0 V | [미확인] |
| [90] Han 2016 | LLZO (· LGPS) | — | 제1원리 전압 곡선 · XPS Zr 3d (fresh vs discharged) | [미확인] |
| [91] Gu 2023 | 리튬 이온 전도 고체전해질 (GB) | — | HAADF/ABF‑STEM · EELS Li‑K | [미확인] |
| [98] Dai 2022 | 연마 LLZTO | 연마 | cryo‑TEM | [미확인] |
| [100] Shen 2018 | LLZO | 1150 °C 소결 | synchrotron XCT (pristine vs failed) | [미확인] |
| [101] Zhang 2022 | (본문 'garnet' · 제목 LLTO) | — | HAADF‑STEM [001] | [미확인] |
| [102] Zhu 2023 | Li₆.₂₅Al₀.₂₅La₃Zr₂O₁₂ (참고문헌 제목) | — | operando KPFM 300 mV · 전자빔 0–400 s SEM | [미확인] |
| [47] Han 2019 | LLZO · Li₃PS₄ · LiPON (Li/LLZO/Cu) | — | operando NDP · 25 · 60 · 100 °C | [미확인] |
| [103] McConohy 2023 | garnet (LLZO) | — | 미세탐침 SEM · 0.1±0.03 · 5±3 mN · FIB 단면 | [미확인] |
| [113] Chang 2021 | Li/LLZO | 적층압 13 MPa | 0.2 mA cm⁻² · 음향 투과 · ⁷Li CSI (ex situ) | [미확인] |
| [117] Raj 2026 | ZrO₂‑LLZTO vs LLZTO | TaC 보조 소결 → 비정질 ZrO₂ GB 석출 | XRF 단층 · 파단면 SEM | [미확인] |
| [128] Chen 2023 | LLZTO · Li₂CO₃ · Li‑In‑F | — | DFT E_f | [미확인] |
| [129] Meng 2020 | garnet · Li₂CO₃ · 액체금속 (Ga₂O₃ 껍질) | LM 칠하기 | TEM · STEM · EDS (C · O · Ga) | [미확인] |
| [130] Zhang 2025 | LLZTO · Li₂CO₃ 펠릿 | 연마 | 광학 · AFM · XCT | [미확인] |
| [134] Kwon 2025 | a‑LLZTO vs c‑LLZTO | 기계화학 활성화 · 무소결 | 압밀 곡선 · SEM | [미확인] |
| [135] Alexander 2023 | Ta‑LLZ · Nd/Cr/Ce/Nb‑LGPZ (MIEC) | 다공‑치밀‑다공 3 층 | DC 2 V · 전도도 · SEM | [미확인] |
| [136] Zhang 2026 | LLZO‑S₀.₀₅F₀.₂₀ · LLZSOF‑0.15 | — | EIS · DRT · 휴지 60 °C · 0–70 h | [미확인] |

압력 · 두께 · 면적 등 위 표에 없는 공정 변수는 모두 [미확인] 이다. 원문이 적지 않았다.

## 5. 결과 — 절별 상세 (그림 포함)

### 5.1 서론 · 다중 척도 파손 도식 (`Fig. 1` · p.3 · **크롭으로 봄**)

**Fig. 1** 은 정량 축이 없는 도식이다. 네 줄 (Atomic · Nano · Micro · Device Scale) 이 파란 아래 화살표로 이어지고, 줄마다 원인 → 결과 사슬 문장이 찍혀 있다 [인쇄 · 크롭].

- **Atomic**
  - 왼쪽: ZrO₆ 다면체가 표시된 garnet 단위포 (축 a · b · c).
  - 오른쪽: 2D 격자 (주황 · 파랑 원) 위에 Vacancy · Substitutional larger atom (큰 초록 원) · "Schotty defect" · "Frenkle defect" · Interstitial (작은 빨강 원) · Substitutional smaller atom.
  - 사슬: "Defects and lattice distortion → non‑uniform Li⁺ transport → local current concentration".
  - 철자 'Schotty' (Schottky) · 'Frenkle' (Frenkel) 는 원문 그림의 오기로 보인다. 글자는 크롭에서 분명하다.
- **Nano**
  - 육각 결정립 가장자리에 Li₂CO₃ (주황 구) · Impurity phase (파랑 구) · Li⁺ accumulation (초록 구) · 초록 Li filament 가 핵생성하는 모양.
  - 사슬: "Impurity phase → high interfacial resistance → Li⁺ enrichment → lithium filament nucleation".
- **Micro**
  - Crack · Current constriction · Stress concentration (빨강 화살표 두 개) · Pore/void · Li penetration (초록 줄기).
  - 사슬: "Pores & cracks → stress concentration & current constriction → crack propagation → Li penetration along cracks".
- **Device**
  - Cathode / SSE / Anode 사이를 초록 Li 줄기가 관통하고, 양 끝 빨간 타원에 'Internal short circuit'.
  - 사슬: "Lithium dendrite penetration → internal short circuit → impedance growth, capacity fading".

이 사슬들은 **저자의 해석 도식**이다. 캡션 ("A multiscale failure mechanism in garnet‐type SSEs.") 과 그림에 근거 문헌 표기가 없다. 특히 Nano 줄의 'Li⁺ enrichment → filament nucleation' 은 본문 어느 인용 실험과도 직접 이어지지 않는다 (§6).

### 5.2 기법 개관 바퀴 (`Fig. 2` · p.4 · **크롭으로 봄**)

**구조**
- 가운데에 세 갈래 고리가 있다: Chemical Instability (주황) · Electrochemical Instability (파랑) · Chemo‑Mechanical (초록). 고리 중심에는 garnet 전해질 / Li / 활물질 · 전자 전도체 · 이온 전도체 도식이 있다.
- 안쪽 원에 파손 항목 9 개가 있다 [인쇄 · 크롭]:
  - Space‑charge layer (Li⁺/e⁻ 층 · 'ΔV' · 'SCL')
  - High intergranular resistance (두 입자 사이 Li⁺ 경로에 빨간 ×)
  - Voids ('Contact loss')
  - Li penetration ('Li filaments')
  - Electron leakage (e⁻ · Li⁰)
  - Microstructural heterogeneity ('Griffith flaw' · 'Pores')
  - Surface contamination (Li₂CO₃ · 'Gap')
  - Cathode incompatibility ('Interdiffusion phase')
  - Anode incompatibility ('t‑LLZO')
- 바깥 고리 11 칸은 기법 이름과 작은 삽화다. 시계 방향으로 읽는다.

**바깥 고리 삽화 판독** (모두 크롭에서 직접 읽음 · 삽화가 작아 판독 오차가 큼)

| 칸 | 그림 안 글자 [인쇄 · 크롭] | 곡선 특징 [판독 · 크롭] | 주제가 garnet SSB 인가 |
|---|---|---|---|
| In situ NDP | Counts 2000–14000 · Time (h) ~10–30 · Voltage (mV) −100–100 · '200 µA/cm²' · '400 µA/cm²' | 파랑 계수가 주기적으로 오르내림. 400 µA/cm² 구간 뒤에 빨강 전압이 위로 튐 (정성) | 그럴 수 있음 (원전 불명) |
| Cryo‑EM | '50 nm' · '5 nm' · 'LLZO' (오른쪽 상 위) | — | 그렇다 (LLZO 표지) |
| XAS | Energy (eV) 7100–7200 · XANES (a.u.) 0–1.6 · 범례 Fe foil · FeO · FeOOH · 촉매로 보이는 시료 1 개 (작은 글자) · wavelet 'FeO' · R (Å) 0–4 · k (Å⁻¹) 0–12 | 흡수단 상승 ≈ 7110–7125 eV · white line 최대 ≈ 7130 eV (≈ 1.3–1.4 a.u.) · 끝 7200 eV ≈ 1.0 · wavelet 최대 k ≈ 6–7 Å⁻¹ · R ≈ 2.5–3 Å (±5 eV · ±0.1 a.u. · ±1 Å⁻¹ · ±0.3 Å) | **아니다** (Fe 화합물) |
| NMR MRI | 'Bulk Li intensity' 0.2–0.6 · '⁷Li Chemical Shift (ppm)' 220–300 | 빨강 띠 ≈ 255–265 ppm 이 시간축을 따라 거의 일정 (±5 ppm) | 그렇다 (⁷Li 금속 이동 영역) |
| AFM | Mapping · Height · Elasticity · Adhesion · '2.0 µm' · '10 MPa' · '3.0 nN' · '500 nm' | — | 불명 |
| Operando X‑ray tomography | O‑ring · Screw · Steel rod · Lithium · SSEs · Graphite foil · PEEK (셀 도식) + 3D 재구성 | — | 그렇다 (SSE 셀) |
| EELS (칸 이름) | Intensity (a.u.) · 'Etching thickness (nm)' 0–100 · 범례 LiF₂⁻ · LiO⁻ · LiCO₃⁻ | 세 곡선 모두 ≈ 20–30 nm 에서 최대 (청록 LiF₂⁻ 가 가장 큼) · 그 뒤 감소 (±10 nm · 거칠음) | 음이온 2 차 이온 깊이 분포 = **ToF‑SIMS 형식**이다. 칸 이름 'EELS' 와 맞지 않는다. |
| TOF‑SIMS | X · Y · Z 축 3D 입방체 | — | 불명 |
| Neutron | 등고선 + 선 그림 · 축 숫자 360 · 720 · 1080 · 1440 · 1800 · 2160 · 작은 상 표지 글자 | 판독 불확실 [미확인] | 불명 |
| HAADF‑STEM | 'Percentage (%)' 0–100 · 'Cu/ZSM‑5 Si/Al ratio' 12.5 · 50 · 100 · mono‑Cu 82 / 59 / 40 · multi‑Cu 18 / 41 / 60 | 각 막대 합 = 100 [카드 산술] | **아니다** (제올라이트 Cu 촉매) |
| Operando Raman | 'Raman wavenumber (cm⁻¹)' 500–2000 · 'Time (×10³ s)' · LP 57 · EC · EMC · EMC · IPA | — | **아니다** (액체 전해질 용매) |

**관찰.** 바깥 고리 11 칸 가운데 적어도 3 칸 (XAS · HAADF‑STEM · Operando Raman) 은 garnet 이나 고체전해질과 무관한 계 (Fe 화합물 · Cu/ZSM‑5 · 액체 카보네이트 용매) 의 그림이다. 1 칸 (EELS) 은 기법 이름과 삽화가 맞지 않아 보인다. 캡션 ("An overview of advanced characterization techniques in promoting mechanism understanding for garnet‐type LSSBs.") 에 출처가 하나도 없다 → §10 · §14.

### 5.3 공기 반응 · 젖음 (§2.1.1 · `Fig. 3` · p.4–6 · 쪽 그림으로 봄)

**APXPS · APXAS (Fig. 3A–D)**
- Fig. 3A 는 O 1s (540–526 eV) 를 H₂O 압력 단계별로 쌓았다. 0.5 mbar 단계에서 높은 결합에너지 쪽 (≈ 536–538 eV) 에 기체상 성분 (CO₂(g) · H₂O(g)) 이 나타난다 [판독 · 쪽 그림 · ±1 eV].
- Fig. 3B 는 Step 1 → 3 의 표면 도식이다: Li₂CO₃ · surface C · LiOH 가 LLZO 위에 쌓인다.
- Fig. 3C (AEY) · Fig. 3D (TEY) 는 O K‑edge (526–542 eV) 를 같은 단계로 보여준다. TEY 맨 위 (H₂O+CO₂ 뒤 UHV) 곡선에 ≈ 533–535 eV 의 날카로운 봉우리가 두드러진다 [판독 · 쪽 그림 · ±1 eV]. 이 봉우리의 귀속은 원문에 없다.
- 원문 해석: 탄산화는 표면 근처에 갇히고 깊이에 따라 조성이 다른 상간을 만든다 (p.5). AEY · TEY 는 반응이 "spatially limited and governed by surface thermodynamics" 임을 "further confirm" 한다 (p.5).

**NAP‑XPS (Fig. 3E–F)**
- Fig. 3E: 가열 400–500 °C 에서 LLZTO 분율이 급증하고 600 °C · 2 h 휴지에서 ≈ 80 % 가 된다. 냉각하면 다시 줄어 ≈ 45 % 가 된다 [판독 · §3b]. 원문은 이를 "reversible evolution ... dynamic equilibrium between formation and removal processes, which is highly sensitive to trace moisture and CO2" 로 읽는다 (p.6).
- 냉각 중 오염이 되돌아오는 것은 원전 [60] 제목 ("Removal and Reoccurrence ... Under Glovebox Conditions") 과 맞는다.
- Fig. 3F: O₂ 분위기에서 C 1s 의 'Surface Organics' 가 250 °C 부근에서 사라진다 ('Combustion of carbon species in O₂' 표지 · [인쇄 · 쪽 그림 글자]). 400 °C O₂ 1 h 뒤 O 1s 의 LLZO 격자 성분 (빨강) 이 주가 된다 [판독 · 쪽 그림].
- 원문 결론: "controlled annealing as a practical strategy to restore intrinsic LLZO surface chemistry before cell assembly" (p.6).

**W_ad · 접촉각 (Fig. 3G–J)**
- DFT 결과 (§3b): Li/Li₂CO₃ 0.09 J m⁻² · 142° / Li/LiCF₃SO₃ 0.97 J m⁻² · 0°.
- 실험 접촉각: 용융 Li 가 Li₂CO₃ 위 146° · LLZO 위 95° 다.
- 원문은 Fig. 3I,J 가 "establishes the direct link between surface chemistry and electrochemical performance" 라고 쓴다 (p.6). 그러나 그림 자체는 접촉각뿐이다. R_int ~2 Ω cm² 는 그림에 없는 본문 수치다.

### 5.4 Li 음극 쪽 불안정 · 도핑 (§2.1.2 · `Fig. 4A–F` · p.6–7)

**in situ TEM · EELS (Fig. 4A–C)**
- Fig. 4A 는 c‑LLZO/Li 계면 HAADF 상이다 (50 nm 축척). 빨간 화살표가 'EELS line scan (3 nm / step)' 방향을 표시한다.
- Fig. 4B 는 O K (520–560 eV) 를 위치별로 쌓았다. −3–0 nm (Li 쪽) 는 거의 평탄하다. 0–6 nm 두 칸은 빨강이고, 6 nm 부터 초록이다. 두 점선 (≈ 535 · 540 eV 부근 · [판독 · 쪽 그림 · ±2 eV]) 이 봉우리 위치 변화를 짚는다.
- Fig. 4C 는 c‑LLZO (회색) · t‑LLZO (파랑) · Interfacial layer (빨강) 기준 스펙트럼 비교다 (530–550 eV).
- 원문 결론: ~6 nm 정방층은 "confined to the immediate interface region, consistent with the formation of a passivation layer that can temporarily impede further reaction" (p.6). Zr⁴⁺ 부분 환원 · Li 함유 분해 산물과도 연결한다 (p.6).

**DFT 계면 (Fig. 4D–F · [67])**
- Fig. 4D 는 Bulk LLZO → Interface → Bulk Li 의 준위 정렬 도식이다: CBM · VBM · E_F · 'shift' · 'alignment'.
- Fig. 4E,F 는 평면평균 정전위 곡선이다 (수치는 §3c).
- 원문 해석: 정방 · 산소 과잉 입방 종단은 처음에는 전자 유출을 막는다. 그러나 Li 가 삽입되면 midgap 준위가 생겨 CBM 이 내려가고 환원 분해가 일어난다. "even ideal interfaces are prone to chemical failure under cycling" (p.6).

**판정 기준과 도핑**
- 원문의 판정 기준: 상간이 전자 절연이면 부동태, 전자 전도가 있으면 계속 두꺼워진다 (p.6 · §0c).
- 도핑 (p.6): Ta · Nb · Al · Ga 치환은 입방상을 안정화하고 Li 공공 · 점유를 조절한다 [73].
- Ga³⁺ 는 저농도에서 사면체 24d 를 점유한다. Sc 가 많은 Ga/Sc 이중치환에서는 일부가 팔면체 96h 로 옮겨 Li 퍼콜레이션을 방해한다 [74].
- 도펀트 편석 · 이차상 (La₂Zr₂O₇ · LiGaO₂) 은 GB 저항을 키운다 [75–77].

### 5.5 양극 쪽 비호환 (§2.1.3 · `Fig. 4G–L` · p.6–8)

**공정 온도와 반응**
- 고온 공소결 (> 1000 °C) 은 치밀화에 필요하지만 계면 비호환을 키운다 [78, 79].
- LCO + LLZO 700 °C → t‑LLZO [80] · LCO/Ta‑LLZO 600 °C → La₂Zr₂O₇ · LaCoO₃ [81] · Li‑rich LNM 이 NMC811 보다 Ga‑LLZO 와 더 잘 반응한다 [87].

**HRTEM (Fig. 4G–J)**
- Fig. 4G: LLZO (초록 칠) · 사이층 (청록) · NCM layered (빨강) 영역과 FFT 삽화 1–4 (10 nm 축척).
- Fig. 4H: NCM 층상 구조 · LaNiO₃‑유사 (파랑) · NiO‑유사 (회색) 상 도식 (500 nm 축척 TEM 삽화).
- Fig. 4I–J: LLZO/NCM 계면 HRTEM (10 nm) 과 IFFT (5 nm) 의 결함 (빨간 원 약 10 개 · [판독 · 쪽 그림 · 개수 ±2]).
- 본문은 이 그림을 Park [88] 의 LCO/NCM 결과로 서술한다. 캡션은 Demuth [68] (Matter 2023) 이다 (§14).

**operando XRD (Fig. 4K)**
- NCM 6 종의 반사 위치 시계열 (0–10 h). Ni 가 많을수록 노란 띠가 충전 후반에 더 크게 휜다 [판독 · 쪽 그림 · 정성].
- 원문: "as the Ni content increases, the peak shifts become larger, reflecting greater lattice strain and reduced structural stability" (p.8).
- 원전 [69] 은 LLZO 계면 실험이 아니다. 그러니 "interplay between cathode composition, lattice instability, and interfacial chemical compatibility with LLZO" (p.8) 는 저자의 연결이다.

**ΔG 지도 (Fig. 4L)**
- 수치 · 정합성은 §3d.
- 원문 결론: H₂O · CO₂ 가 있으면 LiOH · Li₂CO₃ 가 "lithium sinks" 로 작용해 LLZO/양극을 탈리튬화하고 La₂Zr₂O₇ · LaCoO₃ 를 만든다 (p.8).

**고전압 · 종합**
- 고전압 운전 (NCM811 · 고전압 LCO) 은 격자 왜곡 · 산소 방출 · 표면 재구성 → 전이금속 이동 · 상호확산을 가속한다 (p.8 · [73]).
- 원문의 연결 고리: 화학적 불균일이 "provides the basis for subsequent space‐charge formation and transport heterogeneity" (p.8).

### 5.6 전기화학 불안정 · SCL · 전자 구조 (§2.2 · `Fig. 5` · p.8–10)

**계산 전압 곡선 (Fig. 5A)**
- 0–4 V 전압 축에 LLZO 의 안정창 (주황 영역 · 'Stability window' 양방향 화살표) 이 있다. 위쪽에 2.91 · 3.30 V 산화 단계, 아래쪽에 0.05 V 환원 단계가 표시된다.
- 오른쪽 'Phase equilibria' 상자: La₂Zr₂O₇ · O₂ · La₂O₃ / Li₆Zr₂O₇ · Li₂O₂ / LLZO / Zr₃O (reduced to Zr at 0.004 V) · Li₂O · La₂O₃ [인쇄 · 쪽 그림 글자].
- 원문: LLZO 는 Li 에 대해 "not strictly thermodynamically stable" 하지만 환원 전위가 Li 석출 전위에 가까워 벌크 분해 구동력이 작다 (p.8 · [92]).

**XPS Zr 3d (Fig. 5B)**
- Fresh 는 Zr 3d₃/₂ · 3d₅/₂ 두 쌍이다. 방전 뒤에는 낮은 결합에너지 쪽 (≈ 178–179 eV · [판독 · 쪽 그림 · ±1 eV]) 에 'Zr 3d₅/₂ (Zr₃O)' 성분이 추가된다.
- 원문: 계면 전자 주입이 표면 재구성 · 국부 환원을 일으키지만 벌크 구조는 대체로 유지된다 (p.9).

**SCL (Fig. 5C–F · [91])**
- Fig. 5C: GB core 를 낀 HAADF (2 nm · [1‑10] 정대축 표지). Fig. 5D: 누적 세기 분포 (0–20 눈금 · GB core 점선 ≈ 10–11).
- Fig. 5E: I_Li‑K 가 GB core 가장자리 16.87 % 에서 bulk 8.07 % 로 지수형으로 줄고, ≈ 40 nm 에서 bulk 와 만난다 (§3c).
- Fig. 5F: ABF 확대상. 결합각 숫자들이 찍혀 있으나 쪽 그림 해상도로는 일부만 보인다 → [미확인]. 색막대는 0–5.0.
- 원문: 고전적 SCL (Li⁺ 결핍) 그림은 "primarily derived from indirect experimental observations and simplified electrostatic approximations" 이다. 실제로는 Li 과잉 SCL 도 생길 수 있다 (p.10).

**GW · DOS · 전하차 (Fig. 5G–I · [67])**
- Fig. 5G: 정렬 숫자 (§3c).
- Fig. 5H: Total DOS · O(p) · Ta(d) · La(f) · 'localized' 화살표 (gap 안 · 0 eV 부근). x 축 이름이 'Binding energy (eV)' (−4–4) 다.
- Fig. 5I: Li (노랑) · La (파랑) · Zr (초록) · Ta (자홍) · O (빨강) 초격자. Ta 주위에 청록 등치면이 있다.
- 원문: 과잉 Li 는 도펀트 d 궤도에 전자를 국재시켜 midgap 준위를 만든다. "dopant engineering primarily modulates electronic localization and redox energetics rather than fundamentally eliminating interfacial instability" (p.10).

**기계 결합 (p.10)**
- 원문 사슬: 비균일 Li 석출 → 강성 구속 아래 국부 부피 팽창 · 응력 집중 → "Once the local stress exceeds the fracture toughness of LLZO, crack initiation and propagation provide preferential pathways for lithium penetration."
- LLZO 파괴인성 값은 [미확인] (원문에 없음).

### 5.7 미세구조 불균일 (§3.1 · `Fig. 6` · p.10–12)

**기공 (Fig. 6A–B · Shen [100])**
- Fig. 6A: 부분 부피 '50 · 300 · 500 µm' 의 3D 재구성 (빨강 · 자홍 · 노랑).
- Fig. 6B: 누적 'X‑ray transparent volume' 이 failed 시편에서 전 크기 범위에 걸쳐 pristine 보다 크다 (≈ 1.8 배 · §3e).
- 원문 해석 ① Li 는 X‑선에 투명하므로 증가분을 Li 석출 + 기공 기계적 확장으로 "attributed" 한다.
- 원문 해석 ② "pore connectivity, rather than overall porosity alone" 이 핵심이다 (p.10).
- 원문 해석 ③ Porz [99]: 기공 안 Li 석출이 더 쉽고, 부피 팽창 → 응력 → 균열 → 관통 (p.10).

**평면 결함 (Fig. 6C–E)**
- Fig. 6C: 저배율 STEM · [001] · (1‑10) 표지 · 50 nm. Fig. 6D: 원자 분해 HAADF (1 nm). Fig. 6E: 미끄럼면 원자 모형.
- 원문은 이를 garnet 의 APB 로 서술한다. 참고문헌 [101] 은 LLTO 논문이다 (§14).

**미세균열 (Fig. 6F–H · Dai [98])**
- Fig. 6F: Pt 보호층 아래 LLZTO 에 사선 · 평행 균열 두 개 (200 nm). Fig. 6G: 표면 영역 고분해 (3 nm). Fig. 6H: 균열 내부 고분해 (3 nm).
- 원문 결론: 연마 전부터 있던 균열이고, 순환 중 Li 가 균열에 들어가 "intensify local stress and promote crack opening" 한다 (p.11–12).
- cryo‑FIB 가 박편 가공 허상을 억제한다는 일반 서술이 이어진다 (p.12).

**GB 와 Li 배출 (Fig. 6I–J · Zhu [102])**
- Fig. 6I: 지형 (색막대 0–1.2 · 'CE Li side (300 mV)' 표지) · CPD (색막대 1.7–2.9) 지도. 단위 글자는 [미확인]. 흰 점선이 GB 다.
- Fig. 6J: 0 s · 400 s 전자빔 조사 뒤 SEM (10 µm · 300 nm). 400 s 확대상에서 초록 점선 (GB) 을 따라 Li 입자가 맺힌다.
- 원문: GB 의 "mass–area density" 가 IG 보다 유의하게 높다 (p.12). 수치는 원문에 없다.

**양극 쪽 정리 (p.12)**
- LCO · NMC 는 고온 소결 · 순환에서 비호환이 크다 [87, 104, 105]. LFP 는 인산 골격 덕분에 비교적 낫지만 Fe 확산은 남는다 · 분석 기법 = TEM · XPS · XAS · TOF‑SIMS [106].

### 5.8 전기‑화학‑기계 파손 (§3.2 · `Fig. 7` · p.12–14)

**CCD**
- LLZO 상온 0.5–1.5 mA cm⁻² vs 액체 4–10 mA cm⁻² (p.12).

**NDP (Fig. 7A–C · Han [47])**
- Fig. 7A: NDP 진공 챔버 · Al 거치틀 · 빔 모니터 · 중성자 구경 · 가열 소자 · 정전위기 · ³H/⁴He 입자 도식.
- Fig. 7B: 시간이 지나면서 표면 쪽 (깊이 ≈ 1–2 µm) Li 농도 봉우리가 커진다 (0 → 10,440 → 17,640 → 28,800 s) · 'Plating' 화살표 [판독 · 쪽 그림 · 정성]. 절대 농도는 [미확인] (§3e).
- Fig. 7C: LLZO‑100 °C 가 가장 크게 오르고 (≈ 1.20), Li₃PS₄‑100 °C 가 다음이다 (≈ 1.13). 25 °C 와 LiPON 은 평탄하다.
- 원문: "lithium was observed to nucleate and grow directly inside LLZO, whereas no such behavior occurred in electronically insulating LiPON" (p.12) → 'inside out' 성장. **Li₃PS₄ 곡선은 본문에 언급이 없다.**

**미세탐침 SEM (Fig. 7D–G · McConohy [103])**
- Fig. 7D: 빨강 = 침입 전 Li · 주황 = Li 침입 (50 µm). Fig. 7E: 위에서 본 상 (10 µm). Fig. 7F: FIB 단면 — 표면 Li 아래 폭 30 nm 균열 (1 µm).
- Fig. 7G: 두 Weibull 직선. 파랑 (0.1 mN) 은 d₀ 10 µm · k 1.2, 주황 (5 mN) 은 d₀ 4.7 µm · k 1.7 이다.
- 원문: "lithium intrusion follows a Weibull‐type distribution, indicating defect‐controlled brittle fracture" (p.12).

**XRCT (본문만)**
- [114]: 표면 근처 박리 → 횡균열 전파 → 단락 (p.12).

**음향 + NMR/MRI (Fig. 7H–J · Chang [113])**
- 13 MPa 아래에서 도금하면 음향 진폭이 계속 커진다. 원문은 이를 Li 소성변형 · 접촉 개선으로 읽는다 (p.13). 이 진폭 그림은 본문이 가리키는 Fig. 7H 에 없다 — 7H 는 전압 곡선이다 (§14).
- Fig. 7H: 0.2 mA 정전류에서 ≈ 0.04 V 평탄이 이어지다 단락 직전 ≈ 0.06 V 로 오른다.
- Fig. 7I: 진폭 급감 ≈ 165 h → 전압 붕괴 ≈ 169 h.
- Fig. 7J: 'Plated Li / LLZO / Stripped Li' 층 표지. LLZO 깊이 범위 (점선 상자) 안에 ≈ 250 ppm 의 금속 Li 신호가 있다 → 전해질 안 Li.

**종합 (p.13)**
- 원문: 전자 누설 · 내부 핵생성 쪽과 응력 · 박리 · 균열 쪽 연구가 갈리지만, 최근 연구는 둘이 "strongly interconnected" 라고 본다. 새 결함 · 균열이 전류를 모아 "self‐reinforcing degradation pathway" 를 만든다.

**무음극 garnet (p.14)**
- 저온: 느린 이동 → 핵생성 과전압 ↑ → 국부 석출. 고온: 반응 · Li 손실 · 도펀트 재분배. 고전압: 산화 분해 · 전이금속 이동 · SCL 축적.
- 결과: 공극 · 접촉 손실 · dead Li · 균열 보조 침투 [118–120]. 수치는 없다.

### 5.9 표면 화학 조절 (§4.1 · `Fig. 8` · p.14–15)

**처리 방법 목록**
- 열처리 [121, 122] · 산 처리 [123, 124] · 기계 연마 [125] · 플라즈마 · 인공 중간층 [126, 127].
- 검증 수단: XPS · 접촉각 · 임피던스 · 장기 순환 (p.14).

**Li₂CO₃ 를 살리는 길 (Fig. 8A–B · Chen [128])**
- Fig. 8A: LLZTO (노랑) 위 lithiophobic Li₂CO₃ (파랑) 와 Li‑In‑F 복합 (회색).
- Fig. 8B: 세 계면 모형과 E_f (§3f).
- 원문: Li₂CO₃ 를 덴드라이트 억제용 소Li 층으로 그대로 쓴다.

**액체금속 (Fig. 8C–D · Meng [129])**
- 연속 Li₂CO₃ 와 LM 으로 끊긴 Li₂CO₃ 의 Li⁺ 경로 비교 도식 · TEM (50 nm) · STEM (200 nm · 0.5 µm) · EDS C · O · Ga 지도.
- 원문: Ga₂O₃ 껍질 일부가 Li₂CO₃ 망에 섞이고 탄산염과 LM 의 분포가 비슷하다 → Li₂CO₃ 를 "functional component" 로 바꾼다.

**거칠기 (Fig. 8E–F · Zhang [130])**
- Fig. 8E: 'LLZTO‑S' (RMS 1.92 nm) · 'Li₂CO₃‑S' (39.5 nm) AFM 3D 와 광학 사진. Fig. 8F: Li/LLZTO‑S · Li/Li₂CO₃‑S 계면 XCT 단면 (1 mm).
- 원문: 연마로 매끄럽게 하면 Li₂CO₃ 를 남긴 채 용융 Li 가 적신다.
- 그림 표지의 '‑S' 뜻은 원문에 설명이 없다 [미확인].

**TfOH 처리 (Fig. 8G–H · Ji [62])**
- TfOH‑LLZTO 위 용융 Li → 긁어 얇은 Li 를 만든다. 친Li 층은 LiCF₃SO₃ + LiF 다. XPS F 1s · S 2p 는 §3f.

### 5.10 미세구조 공학 (§4.2 · `Fig. 9A–G` · p.14–16)

**ZrO₂‑LLZTO (Fig. 9A–B · Raj [117])**
- Fig. 9A: 입자의 La · Ta · Zr XRF 단층 지도 (2 µm · 상대 농도 색막대).
- Fig. 9B: 왼쪽 = 매끈한 결정립을 가로지르는 균열, 오른쪽 = 입계를 따라 파인 손상. 원문 본문은 기준 LLZTO = 입계 · ZrO₂‑LLZTO = 입내라고 쓴다 (p.15).
- 원문 기전: ZrO₂ 가 GB 에 편석해 기공률을 줄이고 계면 전자 전도를 낮춘다 → GB 덴드라이트 핵생성을 억제한다.

**a‑LLZTO (Fig. 9C–D · Kwon [134])**
- Fig. 9C: c‑LLZTO (연청록) · a‑LLZTO (파랑) 의 반복 압축 곡선. 글자 '536.5 MPa' · '359.8 MPa' 가 있다.
- Fig. 9D: c‑LLZTO 는 큰 결정립 사이에 기공이 있고, a‑LLZTO 는 더 치밀하다 (5 µm · 1 µm).
- 원문: "disorder‐driven deformability" → 저온 공정에서도 고온 소결과 비슷한 성능.

**MIEC 3 층 (Fig. 9E–G · Alexander [135])**
- Fig. 9E: Ta‑LLZ 의 정규화 전류는 ≈ 10⁻⁶ 이고 MIEC 는 4 자리 크다.
- Fig. 9F: Li⁺ 전도도는 비슷한데 전자 전도도는 3–4 자리 차이다.
- Fig. 9G: 다공‑치밀 ('Dense' 노란 점선 사이)‑다공 단면 (25 µm · 5 µm).
- 원문: CCD 100 mA cm⁻² · 60 mA cm⁻² 안정 (p.16).

### 5.11 전기화학 검증 · 비교표 (§4.3 · `Fig. 9H–J` · `Table 1` · p.16–18)

**EIS · DRT (Fig. 9H–J · [136])**
- Fig. 9H: 휴지 0–12 h 동안 Nyquist 반원이 차례로 쌓인다 (파랑 → 빨강).
- Fig. 9I: τ ≈ 10⁻⁴ s 주 봉우리와 ≈ 10¹ s 둘째 봉우리가 시간축을 따라 이어진다.
- Fig. 9J: 두 시료의 계면 저항이 두 기울기 (K₁ → K₂) 로 증가한다.
- 원문 해석: "optimized electrolyte exhibits significantly slower interfacial resistance growth ... than the reference sample" · 기준 시료는 "progressively intensified relaxation features" (p.17). 그러나 기준 시료의 DRT 지도는 그림에 없다. 실험은 휴지 실험이다 (§14).

**Table 1 (p.17 · 글 층 정본)**

| 기법 | 공간 | 시간 | 측정량 | 장점 | 한계 | 참고 |
|---|---|---|---|---|---|---|
| TEM/HRTEM/STEM‑EELS | Atomic | Ex situ | Composition, valence, and defects | High chemical sensitivity | Beam damage | [91] |
| Cryo‑FIB/Cryo‑TEM | Atomic | Ex situ | Atomic structure and microcracks | Preserves fragile structures | Complex preparation | [138] |
| APXPS/NAP‑XPS | nm | Operando | Dynamic surface reactions | Operando surface chemistry | Shallow probing depth | [60] |
| AFM/KPFM | nm | Ex situ | Morphology and surface potential | Nanoscale heterogeneity | Surface‐only | [139] |
| ToF‑SIMS | nm | Ex situ | Element distribution | High sensitivity | Partially destructive | [95] |
| Raman mapping | μm | Ex situ | Bonding, phase, and stress | Nondestructive | Limited depth | [140] |
| Synchrotron/Operando XRD | μm | Operando | Phase evolution | High penetration and phase identification | Limited chemical sensitivity | [69] |
| Neutron/NDP | μm | Operando | Li distribution | Li‐sensitive | Limited spatial resolution | [141] |
| XCT | μm | Ex situ | 3D pores and cracks | Nondestructive | No nanoscale detail | [130] |
| NMR/MRI | μm | Ex situ/Operando | Li environments, and 3D distribution | Noninvasive | Low spatial resolution | [113] |
| DFT | Atomic | Ex situ | Electronic structure, Li migration, and interfacial energetics | Atomistic mechanism insight | Limited time/length scales | [67] |

표의 문제점 (§10 · §14):
- 분해능 열에 숫자가 없다.
- '시간 분해능' 열이 실제로는 조작 조건 범주다.
- 일부 대표 참고문헌이 garnet 실험이 아니다: [69] = 액체 NCM · [139] = 액체 전해질 FSI SEI · [141] = 리뷰.

### 5.12 결론 · 전망 (§5 · p.18–19)

**결론 세 줄 (p.18)**
- (i) 계면 불안정은 "chemically and electronically coupled process" 다.
- (ii) 화학 · 전기화학 파손은 열역학 구동력 · 계면 전자 주입 · 결함 매개 국재의 상호작용이다.
- (iii) Li 침투는 "coupled electro‐chemo‐mechanical failure process rather than pure dendrite growth" 다.

**전망 다섯 개**
- ① cryo‑EM · 4D‑STEM
- ② ML: 한계로 "insufficient high‐quality datasets, inconsistent characterization protocols, and the lack of physically interpretable models" 를 든다.
- ③ 진짜 통합 다중 모드 플랫폼
- ④ 실제 조건 (적층압 · 전류 · 온도 · 동적 도금/탈리) 에서 매몰 계면 측정
- ⑤ AI 역설계

## 6. 기전 종합 — 측정한 것 · 추론한 것

| 주장 (원문 · 쪽) | 관측 (무엇을 · 누가) | 해석 · 인과 (원문 말) | 근거 강도 (우리 판단) |
|---|---|---|---|
| 표면 오염은 표면에 갇히고 열로 되돌릴 수 있다 (p.5–6) | APXPS · APXAS · NAP‑XPS 의 성분 변화 ([59–61]) | "confirm that gas‐induced reactions are spatially limited and governed by surface thermodynamics" | 표면 분광 직접 관측이라 강하다. '열역학 지배' 는 해석이다. |
| 계면 저항은 표면 화학 상태가 지배한다 (p.6) | 접촉각 146° → 95° · R_int ~2 Ω cm² ([63]) · DFT W_ad ([62]) | "confirming that interfacial resistance is dominated by surface chemical states rather than bulk limitations" · Fig. 3I,J "establishes the direct link" | 서로 다른 두 원전 (DFT · 실험) 을 이어 붙였다. 'confirming' 은 과강하다. 95° 는 90° 를 넘는다 (§10). |
| Li 와 접촉하면 얇은 부동태 상간 (p.6) | EELS O K 지문 · ~6 nm ([66]) | "consistent with the formation of a passivation layer that can temporarily impede further reaction" | 상 판정은 직접이다. '부동태' 는 해석 ('consistent with'). |
| Li 삽입 → midgap → 환원 (p.6 · p.10) | DFT · GW 계산 ([67]) | "enabling electron‐induced reductive decomposition" · "intrinsic susceptibility" | 계산 예측이다. 실험 대조는 리뷰 안에 없다. |
| 창은 0–6 V 보다 좁다 (p.8) | 제1원리 상평형 계산 ([90] · 본문은 [75]) | "kinetically constrained" | 계산 (열역학) 이다. '속도론 제약' 은 해석. |
| SCL 이 Li 과잉일 수 있다 (p.10) | EELS Li‑K 세기 비 2.09 배 · ≈ 40 nm ([91]) | "Li‐excess space‐charge regions can also form" | EELS 로 Li 를 정량한 것은 La‑N4,5 대비 상대값이다. 한 GB 의 관측. |
| 기공 안 Li → 확장 (p.10) | X‑선 투명 부피 증가 ([100]) | "is attributed to lithium deposition and mechanical enlargement" | **Li 자체를 보지 못한 추론**이다 (원문도 인정). |
| GB 쪽 Li 축적 (p.12) | 전자빔 조사 뒤 SEM · KPFM ([102]) | "originates from the migration of Li ions ... coupled with the fast lithium transport along GB pathways" | 'originates from' 은 인과 단정이다. 구동은 **전자빔**이다. |
| 전자 전도 → 내부 핵생성 (p.2 · p.12) | NDP 의 Li 증가 · LiPON 대조 ([47]) | "high electronic conductivity, rather than ionic conductivity, primarily drives dendrite formation" (p.2) | 'primarily drives' 는 원전 [47] 제목 ("High Electronic Conductivity as the Origin ...") 과 같은 수준의 강한 주장이다. Li₃PS₄ 비교는 리뷰가 빼먹었다. |
| Li 침입 = 결함 지배 취성 파괴 (p.12) | Weibull 직선 · 30 nm 균열 ([103]) | "indicating defect‐controlled brittle fracture" | 통계 형식으로 지지된다. |
| 음향 감쇠 = 기계 파손 시작 (p.13) | 진폭 급감 ~164 h ([113]) | "suggested the onset of mechanical failure" | 'suggested' 로 적절히 약하게 썼다. |
| 결함 · 균열 → 전류 집중 → 자기 강화 (p.13) | 여러 원전의 종합 | "forming a self‐reinforcing degradation pathway" | 종합 해석이다 (단일 관측 없음). |
| ZrO₂ GB → 전자 전도 ↓ → 입계 덴드라이트 ↓ (p.15) | XRF 지도 · 파단면 형상 ([117]) | "which helps limit Li dendrite nucleation at grain boundaries" | 전자 전도 측정값은 리뷰에 없다. |
| 최적 전해질 = 균일 도금/탈리 (p.17) | 휴지 중 EIS/DRT ([136]) | "directly verify that the optimized interface effectively suppresses interfacial polarization and promotes homogeneous lithium plating/stripping" | **도금/탈리를 하지 않은 휴지 실험**이다. 'directly verify' 는 과강하다 (§14 #10). |
| Fig. 1 의 Nano 사슬 'Li⁺ enrichment → filament nucleation' | 없음 (도식) | — | 근거 문헌이 표시되지 않은 저자 도식이다. |

## 7. 우리 DFT 대비 ★ (`../our_dft_baseline.md` · [D])

### 7a. 항목별 대조

| 항목 | 이 논문 (인용값) | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 환원 한계 | LLZO ~0.05 V · Zr 금속 0.004 V (Fig. 5A · 계산 · [90]/[75]) | LPSCl 1.717 V (환원 한계 · grand‑potential) | **다른 물질 · 다른 계산** (상 집합 · 데이터 판본 [미확인]). 절대값은 비교하지 않는다. 다만 크기 차이 자체가 핵심이다. LLZO 는 Li 에 대한 열역학 구동력이 작아 얇은 부동태 상간 (~6 nm) 으로 버티는 계이고, LPSCl 은 Li 와 반응하는 구동력이 훨씬 커서 SEI 가 반드시 생긴다. → garnet 의 'Li 안정' 결론을 옮기지 않는다. |
| 산화 onset | LLZO ~2.91 V (Li₂O₂ 생성 포함) · 3.30 V (O₂) | comp1 · modelc 2.256 V (층① · S²⁻‑limited) | 산물 집합 (과산화물 포함 여부) 에 따라 값이 크게 달라질 수 있다. 원전 방법은 [미확인]. 둘 다 '통용 창보다 좁다' 는 방향만 같다. |
| 창 폭 | 2.86 V [카드 산술] | 0.539 V | 물질이 다르다. 순위 비교로만 쓴다. |
| 열역학 vs 속도론 | "cannot be evaluated solely based on thermodynamic decomposition potentials" (p.8) | 층① (분해 onset) / 층② (골격 유지 탈리튬화) 구분 · 층② 값 없음 | **같은 방향의 경고**다. 우리 창도 '하한만 있고 상한이 없다' 는 [D] 서술과 맞는다. |
| 밴드갭 | Fig. 5G 의 '3.11 eV' (DFT · Nb 도핑 계면 모형) 와 GW 쪽 '+4.82 eV' · 준위 배정 [미확인] | 2.066 / 2.099 eV (PBE · fixed‑occ nscf) | 물질 · 도핑 · 함수가 모두 다르다. [67] 이 GW 로 정렬을 보정한 점은 우리 PBE gap 과소평가 (~1 eV · [D]) 문제와 같은 축이다. **값은 비교하지 않는다.** |
| W_ad | Li/Li₂CO₃ 0.09 · Li/LiCF₃SO₃ 0.97 J m⁻² (DFT · [62]) | [D] 에 W_ad 값 없음 | 비교 수치 없음 — 메인 세션이 우리 원장 값으로 채운다. 잣대는 §0b. |
| 계면 형성에너지 | −0.01 · −0.26 · −1.11 J m⁻² ([128]) | — | W_ad 와 부호 정의가 반대다. 섞지 않는다. |
| SEI (Li 쪽) | t‑LLZO ~6 nm · Zr 환원 · midgap 기전 | [D] 에 SEI 계산 값 없음 | 잣대만 (§0c). |
| 탄성 · 파괴 | 'intrinsic rigidity' · 'fracture toughness' (값 없음) | E_VRH 22.06 / 27.66 GPa · B₀ 26.23 / 21.71 GPa | garnet 쪽 값이 원문에 없어 비교 불가. |
| 이온 전도 | LLZO 0.1–1 mS cm⁻¹ · 도핑 ~10⁻³ S cm⁻¹ (실험 · 상온) | Ea 0.253 / 0.224 eV · D(600 K) 3.09 / 7.90 ×10⁻⁶ cm² s⁻¹ (**MLIP‑MD** · 단일 궤적) | 양 (σ_RT 실험 vs D_600K 계산) 이 달라 비교하지 않는다. |
| 전자 누설 | NDP: LLZO > Li₃PS₄ > LiPON (100 °C · Fig. 7C 판독) | 전자 전도 · 결함 준위 계산 없음 (gap 만) | 우리 계산의 빈칸이다 (§7c). |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)

1. **틀 층위 (옮김).** 상간 부동태 판정 (전자 절연 + Li⁺ 전도) · 열역학 창과 속도론 제약 분리 · W_ad ↔ 접촉각 변환 시 γ_Li 명시 · 기공 연결성 · Weibull 통계. 이 리뷰에서 LPSCl 연구로 가져올 것은 이 정도다.
2. **값 층위 (옮기지 않음).** 이 편의 수치는 전부 LLZO (와 인용 원전 조건) 의 값이다. LPSCl 과 겹치는 값은 서론의 '황화물 σ ~10⁻² S cm⁻¹' 하나뿐이다.
3. **측정법 층위 (옮김).** LPSCl 셀에도 그대로 걸 수 있는 측정 설계는 다음 다섯 가지다.
   - EELS 지문 대조로 상간 상을 판정한다.
   - NDP 로 Li 깊이 분포를 본다. 이때 LiPON 같은 전자 절연 대조군이 필수다.
   - 음향 투과로 접촉 개선 시점과 기계 파손 시작 시점을 잡는다.
   - Weibull 선형화로 결함 지배 여부를 판정한다.
   - DRT 로 계면 과정을 시간 상수별로 분리한다.
   - 단, 황화물의 공기 민감성과 전자빔 · X‑선 조사 손상은 원문이 다루지 않는다 (원문에 없음). 따라서 LPSCl 에 적용할 때 새로 검토해야 한다.
4. **황화물 직접 근거는 하나뿐이다.** Fig. 7C 의 Li₃PS₄ NDP 곡선이다 (100 °C · t/t₀ = 1 에서 ≈ 1.13 · [판독 · 쪽 그림]).
   - 본문은 이 곡선을 언급하지 않는다. LPSCl 자체 자료는 0 이다.
   - → 'garnet 리뷰에 따르면 LPSCl 도 …' 꼴의 문장은 쓰지 않는다.
5. **우리 W_ad · SEI 값은 이 편과 수치로 맞대지 않는다.** 맞대는 것은 잣대다 (§0b · §0c).
   - [62] 의 DFT 설정은 [미확인] 이다. 그래서 우리 W_ad 가 0.09 · 0.97 J m⁻² 사이 어디에 있느냐는 '순위' 로만 말한다.
   - 그 경우에도 같은 γ_Li 로 θ 를 낼 때만 말한다.

### 7c. 우리가 계산으로 답할 수 있는 이 리뷰의 '추정' · 공백 (제안 · 계산 안 함)

| 리뷰의 추정 · 공백 (원문 위치) | 우리가 할 수 있는 계산 | 산출물 | 맞댈 원문 잣대 |
|---|---|---|---|
| 상간이 전자 절연 + Li⁺ 전도면 부동태라는 판정 (p.6) — LPSCl 쪽 상간은 원문에 없음 | [D] 의 첫 환원 평탄 산물 (Li₂S · LiCl · P) 과 그 밖의 후보 상마다 gap (PBE + 보정 표기) 과 Li 이동 장벽을 함께 계산 | 상별 (gap, E_m) 쌍 | p.6 판정식 · EELS 3 nm 분해 하한 (Fig. 4A) |
| Li 삽입 → midgap → CBM 하강 → 환원 (p.6 · Fig. 4D–F · [67]) | Li/LPSCl 계면 슬랩에서 Li 삽입 전후의 평면평균 정전위와 CBM/VBM vs Li E_F 정렬 | 정렬도 · ΔV | Fig. 4E–F 의 ⟨V⟩ · ΔV 표기 형식 (값은 비교하지 않음) |
| 전자 누설 → 내부 핵생성 (p.12 · Fig. 7C) | LPSCl 점결함 (공공 · 반자리 — 종류는 우리가 정함) 의 gap 내 준위 위치 | 결함 준위 vs Li E_F | Fig. 7C 의 정성 순위 (LLZO > Li₃PS₄ > LiPON · 100 °C) |
| W_ad ↔ θ 변환에 쓴 γ_Li 가 적혀 있지 않음 (p.6) | 우리 Li(001) 표면에너지로 γ_Li 를 명시하고 W_ad → θ 변환 | γ_Li · θ_계산 | 원문 숫자에서 역산한 γ_Li ≈ 0.42 J m⁻² (§0b) 와의 차이를 표기 |
| '기공 연결성 > 기공률' (p.10) | DEM · 연속체 미세구조에서 퍼콜레이션 지표를 기공률과 따로 출력 | 연결 기공 분율 · 최대 연결 군집 | Fig. 6B 의 크기 분포 형식 |
| 침입 = Weibull 취성 파괴 (p.12 · Fig. 7G) | 시뮬레이션 결함 크기 분포 → 파괴 시작 크기의 누적 분포 | d₀ · k | Fig. 7G 의 d₀ · k 표기 (값은 garnet 것이라 비교하지 않음) |

## 8. DFT / 계산 방법 ★

이 리뷰는 **자체 계산이 0** 이다. 아래는 인용 원전의 계산을 리뷰가 적은 만큼만 옮긴 것이다.

- **code / version**: 모든 원전에서 원문에 없음 [미확인].
- **functional + vdW**: 원문에 없음 [미확인]. [67] 은 "DFT and GW calculations" 라고만 적었다 (Fig. 5 캡션 G).
- **pseudo / PAW · k‑points · ecut · supercell · nat**: 원문에 없음 [미확인].
  - Fig. 5I 의 Ta 도핑 초격자는 쪽 그림으로 원자 수십 개 규모가 보인다. 정확한 원자 수는 [미확인].
- **DFT+U**: 원문에 없음.
- **AIMD · MLIP**: 원문에 없음. ML 은 전망 (§5 ii · p.18–19) 에서 특성 분석 자료 해석용으로만 나온다.
- **무질서 처리**: 원문에 없음.
  - LLZO 의 Li 부분 점유와 [67] 의 도펀트 배치 방법 (x = 0.25 · 0.75, y = x) 이 어떻게 정해졌는지 [미확인].
- **원전별 계산 내용 (리뷰가 준 것)**:

| 원전 | 계산 | 리뷰가 준 설정 | 리뷰가 준 결과 |
|---|---|---|---|
| [62] Ji 2024 | W_ad · 이론 접촉각 | Li(001) \| Li₂CO₃(001) · Li(001) \| LiCF₃SO₃(001) (그림 표지) | 0.09 · 0.97 J m⁻² · 142° · ~0° |
| [67] Park 2025 (JACS 147, 39080) | 계면 준위 정렬 · 평면평균 정전위 · GW 보정 · DOS/PDOS · 전하차 | 정방 · 산소 과잉 입방 종단 (p.6) · Nb x = 0.75 · Ta x = 0.25 (y = x) | Fig. 4E–F 의 ⟨V⟩ · ΔV · Fig. 5G 정렬 숫자 · Ta d 국재 준위 |
| [128] Chen 2023 | 계면 형성에너지 | In \| Li₂CO₃ · In \| LLZTO · LiInF₄ \| LLZTO | −0.01 · −0.26 · −1.11 J m⁻² |
| [90] Han 2016 (본문은 [75]) | 제1원리 상평형 전압 곡선 | 리튬화 · 탈리튬화 | 0.05 · 2.91 · 3.30 V · Zr 0.004 V |
| [70] Kim 2022 | 반응 ΔG(T, P) 지도 | 300–700 °C · 10⁻⁵–10⁰ bar · 기체 4 종 | 등고선 (§3d) |
| [92] Gao 2020 · [94] Swift & Qi 2019 · [41, 42] Yu & Siegel | 본문 인용만 (그림 없음) | — | 표면 의존 Li 안정성 · SCL 제1원리 · GB 전도 · GB 연화 (참고문헌 제목 기준) |

- **Table 1 의 DFT 행**: "Atomic · Ex situ · Electronic structure, Li migration, and interfacial energetics · Atomistic mechanism insight · Limited time/length scales" (p.17).
  - '시간 분해능' 열에 계산을 'Ex situ' 로 적은 것은 범주가 맞지 않는다 (§14 #9 와 같은 계열의 문제).

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리가 참고할 점 |
|---|---|---|
| 1 | **크롭으로 봄.** 원자 → 나노 → 마이크로 → 소자 척도로 이어지는 파손 사슬 도식 (결함 → 불균일 Li⁺ 수송 / 불순물상 → Li⁺ 농축 → 필라멘트 / 기공 · 균열 → 응력 · 전류 집중 → 균열 침투 / 관통 → 단락). 출처 표기 없음 · 'Schotty' · 'Frenkle' 오기. | 발표용 척도 사슬 틀. 나노 줄의 'Li⁺ enrichment → filament nucleation' 은 근거 문헌이 없으니 인용하지 않는다. |
| 2 | **크롭으로 봄.** 세 불안정 축 (화학 · 전기화학 · 화학‑기계) × 파손 9 항목 × 기법 11 칸의 바퀴. 출처 없음. XAS (Fe) · HAADF‑STEM (Cu/ZSM‑5) · Operando Raman (액체 용매) 칸은 garnet 과 무관. 'EELS' 칸 삽화는 ToF‑SIMS 깊이 분포 형식. | 파손 항목 분류표로만 쓴다. 삽화는 garnet 자료로 인용 금지 (§14 #12). |
| 3A–D | 쪽 그림으로 봄. APXPS O 1s (H₂O 압력 단계) · 표면 단계 도식 · O K‑edge AEY/TEY ([59]). | 표면 오염의 '깊이 갇힘' 을 분광으로 판정한 예. 우리 표면 모형 (오염층 두께) 의 실험 기준. |
| 3E–F | 쪽 그림으로 봄. 가열 · 휴지 · 냉각 중 표면 조성 % ([60] · ~15 nm) · O₂ 분위기 O 1s/C 1s/Li 1s/Zr 3d ([61]). 400–500 °C 세정 창 · 냉각 시 재오염. | '오염 재발' — 실험 계면이 깨끗한 면이라고 가정하지 말 것. |
| 3G–J | 쪽 그림으로 봄. DFT W_ad (Li/Li₂CO₃ 0.09 · Li/LiCF₃SO₃ 0.97 J m⁻² · [62]) · 용융 Li 접촉각 146° · 95° ([63]). | **W_ad 잣대의 핵심 그림.** γ_Li ≈ 0.42 J m⁻² 역산 (§0b) · 계산 θ 와 실험 θ 를 섞지 않는다. |
| 4A–C | 쪽 그림으로 봄. c‑LLZO/Li HAADF · EELS O K 선주사 3 nm/step · c/t‑LLZO · 상간 기준 스펙트럼 ([66]). 상간 ~6 nm. | 상간 두께의 실험 분해 하한 ≈ 3 nm · 상 판정 = 지문 대조. 우리 SEI 두께 보고 시 기준. |
| 4D–F | 쪽 그림으로 봄. Li/LLZO 준위 정렬 도식 · 평면평균 정전위 (⟨V_Li⟩ 3.1±0.3 · ⟨V_LLZO⟩ −4.6/−4.7 eV) ([67]). | Li/LPSCl 계면 정렬 계산의 표기 형식 (⟨V⟩ · ΔV). |
| 4G–J | 쪽 그림으로 봄. LLZO/NCM HRTEM · FFT · IFFT 결함 · LaNiO₃‑유사 · NiO‑유사 상 (캡션 [68] · 본문 [88] — 어긋남). | 양극 계면 — 우리 축 밖. 출처 어긋남만 기록. |
| 4K | 쪽 그림으로 봄. NCM111–851005 의 operando XRD 시계열 ([69] · 액체 전해질 NCM 연구). | LLZO 와 무관한 원전. 인용 안 함. |
| 4L | 쪽 그림으로 봄. LLZO + LCO 반응 ΔG(T, P) 지도 4 장 (O₂ · 없음 · H₂O · CO₂) ([70]). 본문은 'in situ XRD' 라고 서술. | 계산 지도와 실험 서술이 섞인 예 (§14 #3). 등고선 정합 확인은 §3d. |
| 5A | 쪽 그림으로 봄. LLZO 제1원리 전압 곡선 · 창 0.05–2.91 V · 3.30 V O₂ · Zr 0.004 V (캡션 [90] · 본문 [75]). | 우리 ESW 와 물질이 다르다. 'Li 에 대한 구동력 차이' 의 정성 근거로만 쓴다 (§7a). |
| 5B | 쪽 그림으로 봄. Zr 3d fresh vs discharged — 'Zr 3d₅/₂ (Zr₃O)' 성분 추가 ([90]). | 표면 국부 환원 · 벌크 유지의 실험 형식. |
| 5C–F | 쪽 그림으로 봄. GB core HAADF · 누적 세기 · I_Li‑K 16.87 → 8.07 % (≈ 40 nm) · ABF 결합각 ([91]). | 'Li 과잉 SCL' — 연속체 SCL 모형 (Li 결핍) 가정에 대한 반례. 황화물 GB 로는 옮기지 않는다. |
| 5G–I | 쪽 그림으로 봄. Nb‑LLZO 정렬 (DFT · GW 숫자) · Ta‑LLZO DOS 국재 준위 · 전하차 ([67]). | PBE gap 보정 (GW) 이 정렬 판정을 바꿀 수 있다는 예 — 우리 [D] '비교 시 주의' 와 같은 축. |
| 6A–B | 쪽 그림으로 봄. XCT 부분 부피 3 개 · X‑선 투명 부피 크기 분포 pristine vs failed (failed ≈ 1.8 배 · [100]). 단위 어긋남 (§14 #5). | 'Li 를 못 보는 XCT' — 해석이 추론임을 명시하는 예. 기공 연결성 지표. |
| 6C–E | 쪽 그림으로 봄. 평면 결함 STEM · APB HAADF · 미끄럼 모형 ([101] · 참고문헌은 LLTO). | garnet 근거로 쓰지 않는다 (§14 #4). |
| 6F–H | 쪽 그림으로 봄. 연마 LLZTO 밑 미세균열 cryo‑TEM ([98]). | '균열이 처음부터 있다' — 침투 모형의 초기 결함 분포 근거. |
| 6I–J | 쪽 그림으로 봄. KPFM 지형 · CPD (300 mV) · 전자빔 0/400 s 뒤 GB Li 배출 SEM ([102]). | 탐침이 현상을 일으킨 실험 — 전기화학 도금과 같다고 보지 않는다. |
| 7A–C | 쪽 그림으로 봄. NDP 장치 · Li 깊이 분포 (0–28,800 s) · 정규화 계수 vs 시간 (LLZO · Li₃PS₄ · LiPON · 25/60/100 °C) ([47]). | **황화물 곡선이 있는 유일한 그림** (Li₃PS₄‑100 °C ≈ 1.13 · 판독). 전자 누설 계산 (§7c) 의 정성 대조군. |
| 7D–G | 쪽 그림으로 봄. 미세탐침 Li 침입 · 30 nm 균열 · Weibull (0.1 mN: d₀ 10 µm · k 1.2 / 5 mN: d₀ 4.7 µm · k 1.7) ([103]). | 침투 통계 형식 (d₀ · k). DEM · FEM 결함 통계와 맞댈 표기. |
| 7H–J | 쪽 그림으로 봄. 0.2 mA 도금 전압 (≈ 0.04 V 평탄 · ~169 h 단락) · 진폭 급감 ≈ 165 h · ⁷Li CSI (≈ 250 ppm 금속 Li 가 전해질 깊이 안) ([113] · 13 MPa). | 적층압 · 접촉 · 파손 시점을 비파괴로 잡는 측정 설계. |
| 8A–B | 쪽 그림으로 봄. 소Li Li₂CO₃ (덴드라이트 억제) vs 친Li Li‑In‑F (저항 감소) 도식 · E_f −0.01/−0.26/−1.11 J m⁻² ([128]). | W_ad 를 '젖음 축' 과 '덴드라이트 축' 으로 나눠 해석할 근거. E_f 와 W_ad 를 섞지 않는다. |
| 8C–D | 쪽 그림으로 봄. 연속 vs 끊긴 Li₂CO₃ 도식 · TEM/STEM · EDS C/O/Ga ([129]). | 우리 축 밖 (공정). |
| 8E–F | 쪽 그림으로 봄. AFM RMS 1.92 vs 39.5 nm · 계면 XCT 단면 ([130]). | 실험 접촉각과 평면 W_ad 를 맞댈 때 거칠기 조건 (nm 수준) 의 근거. |
| 8G–H | 쪽 그림으로 봄. TfOH 처리 → 용융 Li → 긁기 · XPS F 1s (LiCF₃SO₃ · LiF) · S 2p (LiCF₃SO₃ · C‑SOₓ) ([62]). | Fig. 3H 의 LiCF₃SO₃ 계면이 실제로 만들어졌다는 분광 확인. |
| 9A–B | 쪽 그림으로 봄. ZrO₂‑LLZTO vs LLZTO XRF 단층 (La · Ta · Zr) · 파단면 (입내 vs 입계) ([117]). 캡션 문구 어긋남 (§14 #11). | GB 전자 전도 차단 전략 — 전자 전도 값 자체는 리뷰에 없다. |
| 9C–D | 쪽 그림으로 봄. c‑ vs a‑LLZTO 압밀 곡선 (최대 ≈ 1000 MPa · 글자 536.5 · 359.8 MPa 의 뜻은 [미확인]) · SEM ([134]). | 압밀 곡선 형식 — 우리 DEM 압밀과 같은 축이지만 물질이 다르다. |
| 9E–G | 쪽 그림으로 봄. 2 V DC 분극 정규화 전류 · Li⁺/전자 전도도 비교 · 3 층 단면 ([135]). | MIEC 골격의 전자 전도 3–4 자리 차이 (판독). CCD 100 mA cm⁻² 는 구조 의존 값 — 일반화 금지. |
| 9H–J | 쪽 그림으로 봄. 60 °C **휴지** 중 EIS (0–12 h) · DRT 지도 · 계면 저항 (K₁/K₂) ([136]). | DRT 측정 형식. 휴지 실험을 '순환 검증' 으로 옮기지 않는다 (§14 #10). |
| Table 1 | 글 층으로 읽음. 기법 11 종 × 공간 · 시간 범주 · 측정량 · 장점 · 한계 · 대표 참고문헌. | 기법 선택표의 뼈대. 숫자 분해능이 없어서 §0a 매트릭스로 보강했다. |

## 10. 비판 — 이 논문의 약한 곳 ★

1. **새 자료 · 정량 상관이 없다.** 리뷰는 'closed‐loop framework of defect identification, targeted optimization, and performance validation' 과 'quantitative structure–property relationships' 를 내세운다 (p.4 · p.14 · p.17).
   - 그러나 구조 기술자 (기공률 · GB 화학 · 상간 두께) 와 전지 지표 (σ · R_int · CCD) 를 잇는 표나 회귀는 한 줄도 없다.
   - p.17 의 "can be directly correlated" 는 가능성 서술일 뿐이다.
2. **출처 표기 오류가 많다** (§14 #1–#8 · #13 · #16).
   - 본문 ↔ 캡션 출처 어긋남 2 곳 (Fig. 4G–J · Fig. 5A).
   - 그림 · 원전 주제 불일치 (Fig. 6C–E = LLTO).
   - 서론 인용 번호 어긋남 ([4] · [5] · [48] · [49]).
   - 같은 DOI 를 다른 저자로 두 번 실음 ([99] · [107]).
   - → **이 리뷰를 수치 출처로 인용하지 않는다.** 원전을 다시 확인해야 한다.
3. **Fig. 1 · Fig. 2 에 출처가 없다.** Fig. 2 바깥 고리 11 칸 중 적어도 3 칸은 garnet 은 물론 고체전해질과도 무관한 계의 그림이다 (§5.2).
   - 'garnet‐type LSSBs 의 기법 개관' 이라는 캡션과 맞지 않는다.
   - 재사용 허가 표기 (Fig. 3–9 에는 있음) 도 없다.
4. **'lithiophilic' 판정이 관례와 어긋난다.** 실험 접촉각 95° (Fig. 3J) 를 본문은 "converts LLZO from lithiophobic to lithiophilic" 이라 쓴다 (p.6).
   - 젖음 판정의 통상 기준 (θ < 90°) 으로는 95° 도 비젖음 쪽이다 (원문 밖 일반 관례).
   - 원문이 보여주는 것은 '146° → 95° 로 젖음이 좋아졌다' 까지다.
5. **과강한 인과 동사가 있다.**
   - "confirming that interfacial resistance is dominated by surface chemical states" (p.6): 다른 원전의 DFT · 실험을 이어 붙인 결론이다.
   - "directly verify ... homogeneous lithium plating/stripping" (p.17): 휴지 실험이다.
   - "originates from the migration of Li ions" (p.12): 전자빔으로 구동한 실험이다.
   - §6 표에 관측과 해석을 갈라 두었다.
6. **기법 비교표가 정성적이다.** Table 1 에 공간 · 시간 분해능 숫자가 없다. '시간 분해능' 열은 실제로 조작 조건 범주다. 세 행의 라벨은 본문과도 어긋난다 (§14 #9).
   - 대표 참고문헌 일부는 garnet 실험이 아니다: [69] 액체 NCM · [139] 액체 전해질 FSI SEI · [141] 리뷰.
7. **시료 손상 논의가 TEM 과 cryo 에 그친다.** X‑선 (XPS · XAS · XCT) 조사 손상 · 중성자 조사 · AFM 탐침 손상은 원문에 없다.
   - 정작 전자빔이 Li 배출을 일으킨 실험 (Fig. 6J) 의 손상 · 허상 문제는 다루지 않는다.
8. **황화물 비교가 비어 있다.** 원전 그림 (Fig. 7C) 에 Li₃PS₄ 가 LLZO 다음으로 큰 증가를 보이는데도 본문은 LiPON 만 언급한다.
   - 서론의 '황화물 = 화학 안정성 나쁨' 한 줄 외에 비교가 없다.
   - 같은 학술지 생태계의 황화물 특성 분석 리뷰 [20] 도 인용만 한다.
9. **텍스트 안의 모순.** p.12 는 LLZO 를 "excellent chemical stability against Li" 라고 쓰고, p.6 은 Li 와 접촉하면 환원 · 상전이가 일어난다고 쓴다.
   - p.2 · p.18 은 "wide electrochemical windows" (0–6 V) 를, p.8 은 0.05–2.91 V 를 말한다.
   - 리뷰 스스로 갱신한 결론 (좁은 창 · 계면 환원) 을 결론절에서 다시 뒤집는다.
10. **무음극 garnet 단락 (p.14) 은 수치 · 그림 · 원전 사례가 없는 나열이다.**
11. **기법 → 설계 연결이 사후적이다.** §4 의 설계 사례 (ZrO₂‑GB · a‑LLZTO · MIEC · Li₂CO₃ 활용) 가 §2–§3 의 어느 특성 분석 발견에서 '유도' 되었는지 원전 수준의 인과 고리는 제시되지 않는다.
    - 'characterization‑guided' 는 리뷰의 틀 짜기다.

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**인용 원전의 분석 (리뷰가 보여준 것)**

| 분석 | 원전 · 그림 | 수치화 · 기록 방식 (원문에 보이는 만큼) | 도구 |
|---|---|---|---|
| XPS 성분 분리 · 결합에너지 보정 | [59–61] · Fig. 3A · 3F | adventitious C 1s 284.8 eV 기준 (p.5) · 성분별 채색 적분 | [미확인] |
| 표면 조성 % vs 온도 | [60] · Fig. 3E | 층별 누적 영역 그래프 (Li₂CO₃ · LiOH · LLZTO) | [미확인] |
| W_ad → 이론 θ | [62] · Fig. 3G–H | W_ad · θ 를 함께 표기. 변환식 · γ_Li 는 원문에 없음 (역산 §0b) | [미확인] |
| EELS 선주사 · 지문 대조 | [66] · Fig. 4A–C · [91] · Fig. 5E | 3 nm 칸별 O K 스펙트럼 · I_Li‑K 를 I_La‑N4,5 대비 % 로 정규화 · 지수형 맞춤 (빨강 곡선) | [미확인] |
| 평면평균 정전위 · 정렬 | [67] · Fig. 4E–F · 5G | ⟨V⟩ ± 오차 · ΔV 표기 | [미확인] |
| FFT · IFFT 결함 표시 | [68] · Fig. 4G–J | IFFT 상에 붉은 원으로 결함 표시 | [미확인] |
| ΔG(T, P) 등고선 | [70] · Fig. 4L | 색막대 ±400 kJ mol⁻¹ · 대기 분압선 겹침 | [미확인] |
| XCT 영역 크기 분포 | [100] · Fig. 6B | 'X‑ray transparent' 영역의 누적 부피 vs 크기 (로그 x) | [미확인] |
| NDP 신호 → Li 농도 | [47] · Fig. 7B–C | "instrument calibration and standardization procedures" (p.12) · 정규화 계수 vs t/t₀ | [미확인] |
| Weibull 선형화 | [103] · Fig. 7G | Ln(Ln(1/(1−P_f))) vs Ln d_fail · d₀ · k ± 오차 | [미확인] |
| 음향 진폭 정규화 | [113] · Fig. 7I | 축 이름 'Amplitude (\|A\|²/\|A₀\|²)' — 쪽 그림 글자, 정확한 형식은 [미확인] | [미확인] |
| DRT | [136] · Fig. 9I | τ 분포를 시간축으로 쌓은 등고선 지도 | [미확인] |
| 저항 증가율 두 구간 선형 맞춤 | [136] · Fig. 9J | K₁ · K₂ (Ω/h) 점선 맞춤 | [미확인] |

**우리 판독 방법 (이번 digest)**
- 크롭으로 직접 본 것은 Fig. 1 · Fig. 2 뿐이다. 둘 다 정량 축이 거의 없는 도식이다. Fig. 2 삽화의 축 · 범례 글자는 크롭에서 읽었다.
- Fig. 3–9 는 document 블록의 쪽 그림 (래스터) 으로 읽었다.
  - 선형축은 가장 가까운 두 눈금을 보간했다. 로그축은 decade 안에서 위치로 읽었다.
  - 오차는 각 값 옆에 적었다 (보통 눈금 간격의 1/4–1/2).
  - 확대 · 화소 판독은 못 했다. 그래서 작은 글자 (Fig. 5A 중간 전압 표지 · Fig. 5F 결합각 · Fig. 6I 색막대 단위 · Fig. 7B 농도 축 지수 · Fig. 4L CO₂ 식 계수) 는 [미확인] 으로 남겼다.
- 판독값의 자기 정합은 두 곳에서 확인했다 (§3d 등고선 · 반응식 균형 · §3f 저항 판독 ↔ 기울기).
- 기록 방식: 판독은 모두 '[판독 · 쪽 그림 · 눈금 · ±오차]' 로, 그림 안 인쇄 글자는 '[인쇄 · 쪽 그림 글자]' 로 표기했다.

## 12. 적용 인사이트 ★

- ① **W_ad 를 실험과 맞대는 규칙 세 개.** 이 리뷰에서 바로 가져갈 수 있는 것이다.
  - (a) θ 로 바꿀 때 γ_Li 를 명시한다. 원문 숫자에 맞는 값은 ≈ 0.42 J m⁻² [카드 산술] 이다.
  - (b) 계산 θ (0 K · 고체 · 이상면) 와 실험 θ (용융 · 실제 표면) 를 같은 양으로 쓰지 않는다.
  - (c) 실험 접촉각은 RMS 거칠기가 nm 수준인 값만 쓴다 (Fig. 8E 의 20.6 배 차이).
- ② **W_ad 결론은 축을 나눠 쓴다.** 낮은 W_ad (소Li) 는 젖음 · 저항 축에서는 나쁘지만, 덴드라이트 억제 축에서는 쓸모가 있을 수 있다 (Fig. 8A · [128]).
  - 'W_ad 가 크면 좋다' 를 한 문장 결론으로 쓰지 않는다. 우리 [D] 의 'Cl‑rich 산화 안정' 처럼 **축 이름을 붙인다**.
- ③ **SEI 계산 산출물을 '부동태 판정식' 형식으로 낸다.** 후보 상마다 (gap · Li 이동 장벽) 쌍을 낸다 (p.6). 두께를 주장하면 실험 분해 하한 (≈ 3 nm · Fig. 4A) 과 비교해 '측정 가능 영역인가' 를 함께 적는다.
- ④ **garnet 의 'Li 에 거의 안정' 전제는 LPSCl 에 옮기지 않는다.** LLZO 의 계산 환원 한계 ~0.05 V (Fig. 5A) 와 우리 LPSCl 1.717 V ([D]) 의 차이가 이유다.
  - 그래서 LLZO 리뷰의 '얇은 부동태 상간으로 버틴다' 서사는 LPSCl 에서 '두꺼운 SEI 가 생기고 그 성질이 관건' 서사로 바뀐다. 옮길 것은 판정 틀뿐이다.
- ⑤ **전자 누설 축이 우리 계산의 빈칸이다.** 원문은 전자 전도를 덴드라이트의 주요인으로 보는 원전 [47] 을 크게 다룬다. 그 그림에 Li₃PS₄ 곡선도 있다.
  - 우리는 gap 만 있고 결함 준위 · 전자 전도 계산은 없다 → §7c 제안.
- ⑥ **실험 측정을 고를 때 쓸 선택표.** Li 분포는 NDP (LiPON 대조군 필수) · 접촉 · 파손 시점은 음향 투과 · 상간 상은 EELS 지문 · 기공 연결성은 XCT (Li 는 못 봄) · 계면 과정 분리는 DRT.
  - 협업 실험과 계산을 맞댈 때 '이 측정은 무엇을 직접 보고 무엇을 추론하나' 를 §0a 로 확인한다.

## 13. 인용 가능 문장 (영문 원문 · 쪽)

**핵심 주장**
1. "Garnet‐type solid‐state electrolytes (SSEs) are widely regarded as key materials for high‐energy lithium‐ion solid‐state batteries (LSSBs), owing to their compatibility with lithium metal anodes and high‐voltage cathodes." (p.1)
2. "Importantly, these degradation pathways are intrinsically associated with buried solid–solid interfaces and evolve dynamically during electrochemical cycling, making them difficult to directly observe or decouple using conventional ex situ characterization techniques." (p.2)
3. "Lithium penetration in garnet SSEs is a coupled electro‐chemo‐mechanical failure process rather than pure dendrite growth." (p.18)
4. "The newly created defects and cracks then further concentrate current and accelerate lithium growth, forming a self‐reinforcing degradation pathway." (p.13)
5. "Sulfides exhibit excellent ionic conductivity (~ 10−2 S cm−1) but generally suffer from poor chemical stability [16]" (p.2)

**표면 · 젖음 · W_ad**
6. "APXPS and APXAS measurements (Figure 3A,B) reveal that carbonation is largely confined to the near‐surface region, forming a chemically heterogeneous interphase with depth‐dependent composition rather than triggering bulk structural failure." (p.5)
7. "The reversible evolution of surface chemistry highlights the dynamic equilibrium between formation and removal processes, which is highly sensitive to trace moisture and CO2." (p.6)
8. "The Li/Li2CO3 interface exhibits an ultralow work of adhesion (0.09 J m−2) and a large contact angle (~ 142°), confirming the intrinsically lithiophobic nature of carbonate‐contaminated surfaces." (p.6)
9. "The improved wetting enables efficient Li+ transfer and yields ultra‐low interfacial resistance (~ 2 Ω cm2) without interlayers, confirming that interfacial resistance is dominated by surface chemical states rather than bulk limitations." (p.6) — ⚠ 'confirming' 은 과강하다 (§10 #5).
10. "Chen et al. [128] demonstrated that the native Li2CO3 layer can act as a lithiophobic interlayer to suppress dendrites (Figure 8A)." (p.14)
11. "Zhang et al. [130] further revealed, through combined optical imaging and AFM characterization, that the poor wettability of Li on garnet electrolytes is not solely governed by the presence of surface Li2CO3 but is also strongly influenced by surface roughness." (p.14)

**Li 계면 · 상간 · 전기화학 안정성**
12. "Notably, the transformation is confined to the immediate interface region, consistent with the formation of a passivation layer that can temporarily impede further reaction." (p.6)
13. "When the interphase is electronically insulating yet Li‐ion conductive, it can act as a passivating layer that stabilizes the interface. In contrast, when it possesses finite electronic conductivity, continuous electron transfer may drive further decomposition, leading to interphase thickening and increased interfacial resistance." (p.6)
14. "Therefore, the electrochemical stability of LLZO cannot be evaluated solely based on thermodynamic decomposition potentials but must also consider kinetic constraints such as interfacial electron transport, defect formation, and reaction passivation [89]." (p.8)
15. "First‐principles calculations (Figure 5A) indicate that the electrochemical stability window of LLZO is narrower than the commonly reported 0–6 V window and is kinetically constrained [75]." (p.8) — ⚠ 그림 출처는 캡션상 [90] (§14 #2).
16. "Although LLZO is not strictly thermodynamically stable against lithium metal, its reduction potential is close to the lithium plating potential, resulting in a limited thermodynamic driving force for bulk phase decomposition [92]." (p.8)
17. "However, this classical picture is primarily derived from indirect experimental observations and simplified electrostatic approximations that neglect atomic‐scale structural complexity." (p.10)
18. "These results suggest that dopant engineering primarily modulates electronic localization and redox energetics rather than fundamentally eliminating interfacial instability." (p.10)

**미세구조 · 침투 · 측정 해석**
19. "Because metallic lithium is largely transparent to high‐energy X‐rays, the observed expansion of pore regions is attributed to lithium deposition and mechanical enlargement of the pore space." (p.10)
20. "These observations highlight that pore connectivity, rather than overall porosity alone, plays a critical role in governing lithium filament propagation and internal short‐circuit formation." (p.10)
21. "These observations indicate that such cracks can pre‐exist within the electrolyte microstructure rather than being solely introduced during surface processing." (p.11)
22. "Cryo‐FIB effectively suppresses lithium redistribution and ion‐beam‐induced artifacts during lamella fabrication, thereby preserving the native interfacial structure and improving the reliability of subsequent cryo‐EM characterization of buried interphases and lithium filaments [103]." (p.12)
23. "Once the local stress exceeds the fracture toughness of LLZO, crack initiation and propagation provide preferential pathways for lithium penetration." (p.10)
24. "The critical current density (CCD) of LLZO at room temperature is typically 0.5–1.5 mA cm−2 [108, 109], significantly lower than that of liquid electrolytes (4–10 mA cm−2) [110]" (p.12)
25. "As shown in Figure 7A–C, lithium was observed to nucleate and grow directly inside LLZO, whereas no such behavior occurred in electronically insulating LiPON." (p.12)
26. "Their results suggest that high electronic conductivity, rather than ionic conductivity, primarily drives dendrite formation, highlighting the need to reduce electronic conductivity for safe operation." (p.2)
27. "Statistical analysis further showed that lithium intrusion follows a Weibull‐type distribution, indicating defect‐controlled brittle fracture." (p.12)
28. "A sudden attenuation in acoustic amplitude at ~ 164 h (Figure 7I) suggested the onset of mechanical failure" (p.13)

**설계 · 검증 (인용 시 주의)**
29. "Post‐mortem SEM (Figure 9B) analysis shows that Li dendrites propagate along grain boundaries in baseline LLZTO but transgranularly in ZrO2‐LLZTO, avoiding ZrO2‐filled boundaries." (p.15)
30. "These operando observations directly verify that the optimized interface effectively suppresses interfacial polarization and promotes homogeneous lithium plating/stripping." (p.17) — ⚠ 원 실험은 휴지 60 °C (§14 #10).

**한계 · 전망**
31. "Deeper insights into the microstructure and mechanisms of SSEs are still limited by spatial and temporal resolution, making it difficult to elucidate the evolution of buried interfaces." (p.1)
32. "Nevertheless, the practical implementation of ML in SSE research remains limited by several factors, including insufficient high‐quality datasets, inconsistent characterization protocols, and the lack of physically interpretable models." (p.18–19)
33. "For garnet SSEs, interfacial evolution is strongly influenced by stack pressure, current density, temperature, and dynamic Li plating/stripping processes, which govern lithium transport, grain‐boundary degradation, and filament growth." (p.19)

**랩 표기 초안 (우리 문서용 · 원전 직접 인용 권장)**
- "A garnet review (Wang et al., *Rare Metals* 2026) frames interphase stability by a two‑criterion test — electronically insulating yet Li‑ion conductive — which we apply to candidate LPSCl|Li interphases." (틀 인용 · 수치 없음)
- "DFT work of adhesion values for Li|Li₂CO₃ (0.09 J m⁻²) and Li|LiCF₃SO₃ (0.97 J m⁻²) are those of Ji et al. (ref. 62 in Wang 2026); we compare only rank, not magnitude, because computational settings are not reported in the review." (원전 [62] 확인 뒤 사용)

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (확인한 산술 · 근거 포함)

1. **Fig. 4G–J 출처: 본문 [88] ↔ 캡션 [68].**
   - 본문 (p.8) 은 "Park et al. [88] used HRTEM and inverse FFT (Figure 4G–J)" 라고 쓴다.
   - 캡션은 "Reproduced with permission from Ref. [68]. Copyright 2023, Cell Press." 이고, [68] 은 Demuth et al., *Matter* 6 (2023) — LLZO‑NCM 복합 양극 소결 TEM 이다.
   - [88] 은 Park et al., *Chem. Mater.* 28 (2016) — LCO/LLZO 계면이다.
   - 그림 (G) 은 'LLZO/NCM interface' 다. 따라서 그림은 [68] 의 것이고, 본문의 700 °C · Co/La/Zr 상호확산 · > 3.0 V 서술은 [88] 의 것으로 보인다 (추정).
2. **Fig. 5A 출처: 본문 [75] ↔ 캡션 [90].**
   - 본문 (p.8) 은 "First‐principles calculations (Figure 5A) ... [75]" 라고 쓴다. [75] 는 Thangadurai et al., *J. Phys. Chem. Lett.* 6 (2015) — garnet 산화물 개관이다.
   - 캡션 (A, B) 은 "Ref. [90]. Copyright 2016, Wiley‐VCH" 이고, [90] 은 Han et al., *Adv. Energy Mater.* 6 (2016) "Electrochemical Stability of Li10GeP2S12 and Li7La3Zr2O12" 이다.
   - 계산 창 수치 (0.05 · 2.91 · 3.30 V) 를 인용할 때는 [90] 을 확인한다.
3. **Fig. 4L: 본문 'in situ XRD' ↔ 그림 = ΔG 계산 지도.**
   - 본문 (p.8) 은 "Kim et al. [70] employed in situ XRD to provide complementary evidence ... (Figure 4L)" 라고 쓴다.
   - 캡션 (L) 은 "Gibbs free energy of LLZO and fully lithiated LiCoO2 under different gas environments" 이고, 그림은 T–P_O₂ 평면의 ΔG 등고선 4 장이다 (§3d).
   - 실험 XRD 자료는 그림에 없다.
4. **Fig. 6C–E: 본문 'garnet' ↔ 참고문헌 [101] = LLTO.**
   - 본문 (p.10–11) 은 "Zhang et al. [101] utilized HAADF‐STEM to observe periodically distributed planar defects in garnet electrolytes" 라고 쓴다.
   - [101] 의 제목은 "Atomic Defect Mediated Li‐Ion Diffusion in a Lithium Lanthanum Titanate Solid‐State Electrolyte" (*ACS Nano* 16 (2022)) 이다. 페로브스카이트 LLTO 이지 garnet 이 아니다.
   - Fig. 6 캡션도 "Atomic‐scale planar defects in ceramic grains" 라고만 쓴다.
5. **Fig. 6A 부분 부피 단위: 그림 'µm' ↔ 캡션 'μm³'.**
   - 그림 표지는 '50 µm · 300 µm · 500 µm' 이고 축척 막대는 25 · 150 · 250 µm 이다.
   - 캡션은 "(50, 300, and 500 μm3)" 이다.
   - 500 µm³ 정육면체의 변은 500^(1/3) = 7.9 µm 이다 [카드 산술]. 250 µm 축척 막대와 맞지 않는다.
   - 따라서 50 · 300 · 500 은 **변 길이 (µm)** 로 읽어야 한다. 부피로는 1.25×10⁵ · 2.7×10⁷ · 1.25×10⁸ µm³ 이다 [카드 산술].
6. **Fig. 7H: 본문 '음향 진폭 증가 (Figure 7H)' ↔ 그림 = 전압 곡선만.**
   - 본문 (p.13) 은 "the acoustic transmission amplitude continuously increased during lithium plating (Figure 7H)" 라고 쓴다.
   - Fig. 7H 는 검은 전압 곡선 하나뿐이다 (캡션 "Voltage profile showing increasing overpotential and electrochemical shorting at ~ 169 h"). 진폭 (빨강) 은 Fig. 7I 에만 있다.
   - 본문 '~164 h' (진폭 급감) 와 캡션 '~169 h' (단락) 는 서로 다른 사건이다. 판독 (Fig. 7I: 진폭 급감 ≈ 165 h → 전압 붕괴 ≈ 169 h) 과 맞으므로 이것은 불일치가 아니다.
7. **서론 인용 번호가 내용과 맞지 않는다.**
   - Li 금속 3860 mAh g⁻¹ · −3.04 V 에 [5] 를 붙였는데, [5] 는 "Low Thermal Conductivity and Lattice Anharmonicity of NaSICON‐Type Solid Electrolyte Na3Zr2Si2PO12" 다 (p.1–2).
   - 에너지 밀도 · 수명 요구에 붙은 [4] 는 할로겐화물 **나트륨** 전지 논문이다.
   - p.2 의 "neutron scattering [48]" 에서 [48] 은 PAN/LLZTO **synchrotron imaging** 이고, "cryogenic electron microscopy [49]" 에서 [49] 는 **operando NDP** 다. 내용상 한 칸씩 밀린 것으로 보인다 (추정).
8. **[80] 도펀트: 본문 'Al‐doped LLZO · Al diffusion' ↔ 참고문헌 제목 Ta 치환.**
   - 본문 (p.8) 은 "annealing LiCoO2 (LCO) with Al‐doped LLZO at 700°C forms a resistive tetragonal LLZO phase due to Al diffusion from LLZO into LCO" 라고 쓴다.
   - [80] 의 제목은 "Aqueous Processing of LiCoO2‐Li6.6La3Zr1.6Ta0.4O12 Composite Cathode" 다.
9. **Table 1 의 조작 조건 라벨이 본문 · 그림과 세 곳에서 어긋난다.**
   - XCT 'Ex situ' ↔ 본문 "In situ X‐ray computed tomography (XRCT) studies [114]" (p.12) · Fig. 2 'Operando X‑ray tomography'.
   - AFM/KPFM 'Ex situ' ↔ 본문 "operando Kelvin probe force microscopy (KPFM)" (p.12) · Fig. 6 캡션 "(I) Operando KPFM".
   - Raman mapping 'Ex situ' ↔ Fig. 2 'Operando Raman'.
   - 덧붙여 DFT 행의 'Ex situ' 는 범주가 맞지 않는다 (§8).
10. **Fig. 9H–J: 캡션 '휴지 (rest) 60 °C' ↔ 본문 '순환 중 · 도금/탈리 균일성 직접 검증'.**
    - 캡션은 "(H) EIS spectra of Li/LLZO‐S0.05F0.20/Li symmetric cells measured after different rest times at 60°C ... (J) Evolution of the interfacial resistance as a function of rest time at 60°C" 다.
    - 본문 (p.17) 은 "remains nearly unchanged throughout cycling" · "directly verify that the optimized interface ... promotes homogeneous lithium plating/stripping" 이라 쓴다.
    - 또 본문이 대비하는 "reference sample develops progressively intensified relaxation features" 의 DRT 지도는 그림에 없다. Fig. 9I 는 'LLZO‑S₀.₀₅F₀.₂₀' 하나뿐이다.
    - Fig. 9J 의 두 시료 중 저항 증가가 느린 쪽은 'LLZSOF‑0.15' (빨강 · K₁ 3.82 · K₂ 0.31 Ω/h) 다. DRT 지도에 실린 'LLZO‑S₀.₀₅F₀.₂₀' (파랑 · K₁ 10.61 · K₂ 1.23 Ω/h) 가 더 빠르다.
    - 그러면 본문의 '최적 전해질' 이 어느 시료인지 그림만으로는 판정되지 않는다 [미확인].
11. **Fig. 9B 캡션 문구.** 캡션은 "SEM images of fractured cross‐sections of the ZrO2‐LLZTO compact showing transgranular (left) and intergranular (right) dendrite propagation" 이라 두 사진을 모두 ZrO₂‑LLZTO 로 읽히게 쓴다.
    - 본문 (p.15) 은 기준 LLZTO = 입계 · ZrO₂‑LLZTO = 입내라고 쓴다. 오른쪽 사진은 기준 LLZTO 로 읽는 것이 본문과 맞는다 (추정).
12. **Fig. 2 에 출처가 없고, 삽화 일부가 garnet 과 무관하다** (§5.2). XAS = Fe 화합물 (Fe foil · FeO · FeOOH 범례) · HAADF‑STEM = Cu/ZSM‑5 · Operando Raman = LP57 · EC · EMC · IPA 액체.
    - 'EELS' 칸 삽화는 'Etching thickness (nm)' 축의 LiF₂⁻ · LiO⁻ · LiCO₃⁻ 깊이 분포다. 음이온 2 차 이온 표기라 ToF‑SIMS 형식이다.
13. **같은 논문이 두 번, 다른 저자로 실렸다.** [99] (L. Porz et al.) 와 [107] (D. Rettenwander) 이 같은 제목 계열 · 같은 권호 · 같은 DOI (10.1002/aenm.201701003 · *Adv. Energy Mater.* 7, no. 20 (2017): 1701003) 다.
    - [107] 의 단독 저자 표기는 오류로 보인다. 쪽 그림 p.23 에서 글자를 대조했다.
14. **Li 안정성 서술 모순.** p.12 "LLZO is widely considered one of the most promising SEs for LSSBs because of its excellent chemical stability against Li [25]" ↔ p.6 "it undergoes interfacial reduction upon contact with Li, forming a passivation interphase".
15. **전기화학 창 서술 모순.** p.2 "wide electrochemical operation window of 0–6 V" · p.18 "wide electrochemical windows" ↔ p.8 계산 0.05–2.91 V (창 폭 2.86 V [카드 산술]).
16. **주제가 맞지 않아 보이는 문장 인용 두 곳.**
    - p.12 의 cryo‑FIB 일반 서술에 [103] (McConohy · 미세탐침 기계 조절) 을 붙였다.
    - p.13 의 operando NMR 일반 서술에 [98] (Dai · cryo‑EM) 을 붙였다.
    - 원전을 못 봐서 판정은 보류한다 [미확인].
17. **전류 단위.** Fig. 7 캡션 (H) '0.2 mA cm−2' ↔ 그림 글자 '0.2 mA' (전류 · 면적 [미확인]).
18. **Fig. 1 철자.** 'Schotty defect' · 'Frenkle defect' (크롭 글자 · Schottky · Frenkel 의 오기로 보임).
19. **p.5 기법 이름 문장이 깨져 있다.** "Using ambient‐pressure X‐ray and ambient pressure X‐ray absorption spectroscopies (APXPS) and ambient‐pressure X‐ray absorption spectroscopy (APXAS)" — APXPS 를 흡수 분광으로 부른 셈이다.
20. **캡션 Copyright 연도와 참고문헌 권호 연도가 여러 곳에서 다르다.**
    - Fig. 7 (D–G) 2022 ↔ [103] 2023 · Fig. 7 (H–J) 2022 ↔ [113] 2021 · Fig. 8 (E, F) 2024 ↔ [130] 2025.
    - Fig. 9 (A, B) 2025 ↔ [117] 2026 · (E–G) 2022 ↔ [135] 2023 · (H–J) 2025 ↔ [136] 2026.
    - 대부분 온라인 선공개 연도 차이일 수 있다. [113] (2021 권호 · 캡션 2022) 만 방향이 반대다. 오류로 단정하지 않는다.
21. **Fig. 4L 네 번째 반응식 (CO₂) 의 Li₂CO₃ 계수**는 쪽 그림 해상도로 확인하지 못했다 [미확인]. 질량 보존으로는 4Li₂CO₃ 여야 한다 (§3d 산술).
22. **Fig. 7B 의 Li 농도 축 지수**는 [미확인] (§3e) — 산술에 쓰지 않았다.
23. **Fig. 5H 의 x 축 이름이 'Binding energy (eV)' 다** (DOS 그림 · 0 = 점선). 에너지 기준이 무엇인지 [미확인].

### 14b. 인용 규율

- **이 리뷰를 수치의 1 차 출처로 인용하지 않는다.** 모든 수치는 원전 번호와 함께 '리뷰 경유' 로만 적고, 원고 · 보고서에서는 원전을 직접 인용한다. 특히 #1 · #2 · #4 · #7 · #8 · #13 은 원전 번호부터 다시 확인한다.
- **'0–6 V' 는 '통용값' 으로만 쓴다.** 리뷰 안에서도 계산값 (0.05–2.91 V) 과 충돌한다.
- **95° 를 'lithiophilic' 으로 옮기지 않는다.** '146° → 95°, 젖음 개선' 까지만 쓴다.
- **W_ad 0.09 J m⁻² (DFT · [62]) 와 접촉각 146° (실험 · [63]) 의 '일치' 를 쓰지 않는다** (§0b-2).
- **W_ad 와 계면 형성에너지 E_f ([128]) 를 한 축에 놓지 않는다.**
- **Fig. 9H–J 를 '순환 중 검증' 으로 옮기지 않는다** (휴지 실험).
- **Fig. 2 삽화 · Fig. 6C–E 를 garnet 자료로 인용하지 않는다.**
- **Fig. 7C 의 Li₃PS₄ 값은 리뷰 그림의 판독값이다.** 원전 [47] 확인 전에는 '정성 순위' 로만 쓴다. LPSCl 로 일반화하지 않는다.
- **CCD 100 mA cm⁻² ([135]) 는 3D MIEC 구조의 값이다.** 'garnet CCD' 로 일반화하지 않는다. 전류 밀도의 면적 정의는 [미확인].
- **우리 값과는 [D] 에 있는 것만, 계 간 상대 비교로만 맞댄다** (§7). W_ad · SEI 의 우리 값은 [D] 에 없어 싣지 않았다.

## 15. 기법 용어 미니사전

(정의는 일반 정의 · 원문 밖. 원문 쓰임은 괄호 안에 적었다.)

| 용어 | 뜻 | 이 리뷰에서 |
|---|---|---|
| APXPS / NAP‑XPS | 기체 분위기 (mbar 대) 에서 측정하는 X‑선 광전자 분광. 표면 수 nm 의 화학 상태를 본다. | LLZO 의 H₂O/CO₂ 반응 · 열 세정 (Fig. 3A · 3E–F) |
| APXAS · AEY / TEY | 기체 분위기 X‑선 흡수 분광. AEY (Auger 전자 수율) 가 TEY (전체 전자 수율) 보다 더 얕은 깊이에 민감하다. | O K‑edge (Fig. 3C–D) |
| EELS (O K · Li K) | 투과 전자의 에너지 손실 분광. 흡수단 모양 (pre‑edge 등) 으로 국소 결합 · 상을 판정한다. | 상간 판정 (Fig. 4B–C) · SCL Li 정량 (Fig. 5E) |
| HAADF / ABF‑STEM | 고각 환형 암시야 (Z 대비) / 환형 명시야 (가벼운 원소 Li · O 가 보임) 주사투과 전자현미경. | Fig. 4A · 5C · 5F · 6C–D |
| FFT / IFFT | 고분해 상의 푸리에 변환 / 역변환. 격자 · 결함을 분리해 보인다. | Fig. 4G–J |
| cryo‑TEM / cryo‑FIB | 저온에서 박편 가공 · 관찰. 빔 손상 · Li 재분포를 줄인다. | Fig. 6F–H · p.12 |
| 4D‑STEM | 주사 위치마다 회절 패턴 전체를 기록. 변형 · 회전 · 전위 지도. | 전망 (p.18) |
| XCT / XRCT | X‑선 컴퓨터 단층. Li 는 X‑선에 거의 투명하다. | Fig. 6A–B · [114] |
| XRF 단층 | 형광 X‑선 원소 단층. | Fig. 9A |
| NDP | 중성자 깊이 분석. ⁶Li(n,α)³H 반응 입자 에너지로 Li 깊이 분포를 얻는다. | Fig. 7A–C |
| ⁷Li NMR / MRI · CSI | ⁷Li 화학적 이동으로 환경 구분 (금속 Li ≈ 250 ppm 대). CSI = 화학적 이동 영상. | Fig. 7J · Fig. 2 |
| 음향 투과 | 셀을 통과한 초음파 진폭으로 접촉 · 박리를 비파괴 추적. | Fig. 7I |
| KPFM · CPD | Kelvin 탐침 힘 현미경 · 접촉 전위차 지도. | Fig. 6I |
| EIS · DRT | 임피던스 분광 · 이완 시간 분포. 겹친 반원을 시간 상수별로 분리한다. | Fig. 9H–J |
| CCD | 임계 전류 밀도. 단락 없이 도금/탈리 가능한 최대 전류 밀도. | 0.5–1.5 mA cm⁻² (p.12) · 100 mA cm⁻² (p.16) |
| SCL | 공간전하층. 이종 계면에서 이동 전하 재분배로 생기는 층. | p.10 · Fig. 5C–F (Li 과잉 사례) |
| APB | 반위상 경계. 격자가 반 주기 어긋난 면 결함. | Fig. 6D (원전은 LLTO) |
| W_ad · Young–Dupré | 접착일 (계면을 떼는 데 드는 단위 면적당 일). W_ad = γ_L (1 + cos θ). | Fig. 3G–H · §0b |
| 계면 형성에너지 E_f | 계면 생성의 에너지 변화. 음수일수록 유리 (W_ad 와 부호 관례가 반대). | Fig. 8B |
| lithiophilic / lithiophobic | Li 가 잘 적신다 / 잘 안 적신다. 통상 θ < 90° / > 90°. | p.6 · p.14 (95° 사용은 §10) |
| Weibull 분포 | 약한 고리 파괴 통계. k (형상 계수) · d₀ (척도). | Fig. 7G |
| MIEC | 이온 · 전자 혼합 전도체. | Fig. 9E–G |
| GW | 다체 섭동 준입자 보정. DFT 밴드갭 · 준위 위치를 보정한다. | Fig. 5G |
| midgap 준위 | 밴드갭 안의 국재 전자 준위. | p.6 · p.10 · Fig. 5H |
| t‑LLZO / c‑LLZO | 정방 (저전도) / 입방 (고전도) LLZO. | Fig. 4 · p.6 · p.8 |

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인 세션이 반영)

이번 호출에서는 litdb INDEX · 다른 digest 를 볼 수 없었다. 아래는 메인 세션이 grep 으로 확인할 **후보**다.

- **이 편이 인용한 문헌 중 litdb 카드일 수 있는 것** (원문 참고문헌 표기 그대로):
  - [8] Y. G. Lee et al., *Nature Energy* 5, no. 4 (2020): 299–308 (Ag‑C 복합 음극) — [C] 예시에 같은 주제의 카드 이름이 보인다. 같은 논문인지는 메인 세션이 확인한다.
  - [47] F. Han et al., *Nature Energy* 4 (2019) 187–196 (NDP · 전자 전도) — 이 편 Fig. 7A–C 의 원전 · Li₃PS₄ 곡선 확인 대상.
  - [53] T. Krauskopf et al., *Chem. Rev.* 120 (2020) 7745–7794.
  - [62] W. Ji et al., *Nat. Commun.* 15 (2024) 9920 — W_ad 0.09 · 0.97 J m⁻² 의 원전. **W_ad 축의 1 순위 확인 대상.**
  - [63] A. Sharafi et al., *Chem. Mater.* 29 (2017) 7961–7968 — 접촉각 146° · 95° · ~2 Ω cm².
  - [67] J. Park et al., *J. Am. Chem. Soc.* 147 (2025) 39080–39092 — 계면 준위 정렬 · GW.
  - [90] F. Han et al., *Adv. Energy Mater.* 6 (2016) 1501590 — LGPS · LLZO 전기화학 안정성. 우리 ESW 축과 같은 방법 계열일 수 있다.
  - [97] E. J. Cheng, A. Sharafi, J. Sakamoto, *Electrochim. Acta* 223 (2017) 85–91 — Sakamoto 공저. 해당 카드가 있으면 그쪽에 PI 배지가 붙는다. 이 편은 저자가 아니므로 배지를 달지 않는다.
  - [99] L. Porz et al., *Adv. Energy Mater.* 7 (2017) 1701003 — [107] 과 같은 DOI 의 중복 표기 (§14 #13).
  - [103] G. McConohy et al., *Nature Energy* 8 (2023) 241–250 · [113] W. Chang et al., *Nat. Commun.* 12 (2021) 6369 · [143] Y. W. Zhang et al., *Nature* 652 (2026) 912–918.
  - [20] Y. Nomura, K. Yamamoto, *Adv. Energy Mater.* 13 (2023) 2203883 — 황화물 SSB 특성 분석 리뷰. **LPSCl 쪽 짝 리뷰로 digest 후보.**
- **해당 카드가 있으면 돌려줄 말**:
  - [62] 카드: 이 리뷰는 W_ad 를 θ ~142° · ~0° 와 함께 옮겼다. 원문 숫자에 맞는 γ_Li 는 ≈ 0.42 J m⁻² [카드 산술] 이다. 원전에 실제 쓴 γ_Li · 변환식이 있는지 확인을 요청한다.
  - [47] 카드: 이 리뷰는 Li₃PS₄ 곡선을 그림에만 싣고 본문에서 뺐다. 원전의 황화물 결과를 카드에 명시해 두면 LPSCl 축에서 쓸 수 있다.
  - [90] 카드: 이 리뷰는 같은 그림 (LLZO 전압 곡선) 을 본문에서 [75] 로 잘못 돌렸다. 인용 경로를 추적할 때 주의한다.
- **이 편을 인용한 litdb 카드**: [미확인] (이번 호출에서 검색 불가).

<!-- 끝 보고
slug: wang2026_garnet_ssb_failure_characterization_review
크롭 10 장 (본 것 2 / 안 본 것 8): 본 것 = fig_1 · fig_2 (첨부 크롭). 안 본 것 = fig_3–fig_9 (6 MB 상한으로 미첨부) · tab_1 (표 · PDF 글 층으로 읽음). 안 본 그림 7 장은 document 블록의 쪽 그림으로 읽었다 ('쪽 그림으로 봄 (크롭 아님)' 표지). 확대 · 화소 판독은 못 했다.
핵심 값 (모두 소환값):
  · DFT W_ad Li|Li₂CO₃ 0.09 · Li|LiCF₃SO₃ 0.97 J m⁻² ([62] · p.6 · Fig. 3G–H) · 원문 숫자에서 역산한 γ_Li ≈ 0.42 J m⁻² [카드 산술]
  · Li 접촉 상간 t‑LLZO ~6 nm (EELS 3 nm/step · [66] · Fig. 4A–B)
  · LLZO 계산 창 0.05–2.91 V (Fig. 5A · 캡션 [90]) · LLZO 상온 CCD 0.5–1.5 mA cm⁻² (p.12)
원문 내부 불일치 (§14a 23 건 중 주요):
  · 본문 ↔ 캡션 출처 Fig. 4G–J ([88] vs [68]) · Fig. 5A ([75] vs [90])
  · Fig. 4L 'in situ XRD' vs ΔG 계산
  · [101] = LLTO 인데 garnet APB 로 서술
  · Fig. 6A µm vs µm³ (500^(1/3) = 7.9 µm ≠ 250 µm 축척)
  · Fig. 7H 에 진폭 곡선 없음
  · 서론 [4] · [5] · [48] · [49] 내용 불일치
  · [80] Al vs Ta
  · Table 1 'Ex situ' 3 곳 (XCT · KPFM · Raman) 이 본문 · 그림과 충돌
  · Fig. 9H–J 휴지 실험인데 '순환 중 직접 검증' 이라 서술
  · [99] · [107] 같은 DOI 다른 저자
  · 95° 를 lithiophilic 으로 부름
  · Fig. 2 출처 없음 · 비garnet 삽화 3 칸
남은 [미확인]:
  · [62] W_ad 의 DFT 설정과 W_ad → θ 변환에 쓴 γ_Li
  · Fig. 7B NDP 농도 축 지수 · Fig. 4L CO₂ 식 Li₂CO₃ 계수 · Fig. 5G 숫자의 준위 배정
  · Fig. 9J '최적 전해질' 이 어느 시료인지
  · 용융 Li 접촉각 측정 온도
못 한 것:
  · 원전 (인용 논문) 대조
  · fig_3–fig_9 크롭 직접 열람 · 확대 판독
  · INDEX · comparison_vs_ours · properties · talks 갱신과 git (메인 세션 몫)
  · talks 인입 대기열 확인
INDEX 행 제안: | wang2026_garnet_ssb_failure_characterization_review | garnet (LLZO) SSB 파손 × 특성 분석 기법 미니리뷰 — 기법별 직접 관측/추론 매트릭스 · W_ad·SEI 잣대 · garnet→LPSCl 옮김 판정 (Rare Metals 45, e70746, 2026) | review | LLZO (Li₂CO₃·LCO·NCM) | ✅ | [외부] · 출처 오류 다수 — 원전 인용 필수 |
comparison_vs_ours 에 넣을 점: 물성 4 축 표에는 넣지 않는다 (리뷰 · 소환값의 소환). '🔧 방법 원전' 블록으로 둔다.
  · (B 축 · 정성만) LLZO 계산 환원 한계 ~0.05 V vs 우리 LPSCl 1.717 V → garnet 의 'Li 에 거의 안정' 전제를 LPSCl 에 옮기지 않는다는 근거
  · (W_ad) γ_Li 명시 · 계산 θ ≠ 용융 Li 실험 θ · 거칠기 nm 조건 · W_ad 와 E_f 를 섞지 않음 · '젖음 축 vs 덴드라이트 축' 분리 (Fig. 8A)
  · (SEI) 부동태 판정식 (전자 절연 + Li⁺ 전도 · p.6) · EELS 두께 분해 하한 ≈ 3 nm
  · (D 축) Li 삽입 전후 계면 CBM vs Li E_F 정렬 · GW 보정 필요 (Fig. 4D–F · 5G)
  · (전자 누설) NDP Fig. 7C 의 Li₃PS₄ 정성 순위 — 우리 결함 준위 계산의 빈칸
-->
