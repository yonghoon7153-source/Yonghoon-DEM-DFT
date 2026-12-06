<!-- digest 표준 양식 (paper-level STANDALONE) — 2026-12-06 · Claude API (litdb-curator 절차) · 단일 호출 · 공유 파일 (INDEX · comparison · properties · talk · 커밋) 은 메인 세션이 합친다.
     그림 크롭은 72 장이다. 그림이 59 장 (본문 3 장 = fig_1 · fig_2 · fig_4, SI 56 장 = fig_S1–S56), 표가 13 장 (tab_S1–S13) 이다. 전부 실행기 도구 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 없다.
     첨부로 본 크롭은 8 장이다.
       · fig_1: 패널 f 만 잘렸다.
       · fig_2: a–i 가 들어 있으나 a 위쪽과 c · f · i 오른쪽이 잘렸다.
       · fig_4: c–g 만 있고 a,b 는 없다.
       · fig_S1 · fig_S2 · fig_S3 · fig_S4 · fig_S5.
     안 본 크롭은 64 장이다.
       · fig_S6–S56 (51 장): 크기 상한으로 첨부되지 않았다. 이 그림의 값은 document 블록의 쪽 그림으로 읽었고 [판독·쪽그림] 으로 표시한다 (크롭 아님).
       · tab_S1–S13 (13 장): PDF 글 층으로 읽었다.
       · 그림 안에 인쇄된 숫자는 글 층과 대조해 [인쇄] 로 적는다.
     크롭이 아예 없는 본문 그림은 Fig. 3 (p.5) 과 Fig. 5 (p.8) 이다. 추출기 경고는 'p5 · p8 영역 없음' 이었다. 두 그림은 쪽 그림으로 읽었다 (크롭 아님). Fig. 1a–e · 1g 와 Fig. 4a,b 도 쪽 그림으로 읽었다.
       → ✅ 메인 세션 12-06: 본문 그림 다섯 장을 다시 잘랐다 — fig_1 · fig_2 · fig_4 = 위에 적힌 대로 일부만 잘린 도구 크롭 → 캡션 위 그림 전체 (본문 폭) · fig_3 · fig_5 = 손 크롭으로 새로 넣음 (figures.json manual_crop). 이 카드의 판독 (쪽 그림 · 옛 크롭 기준) 은 그대로 두었다.
     부속 Sup2 (.zip) 와 Sup3 (.txt) 는 이 요청에 붙지 않아 보지 못했다. GitHub 코드 저장소도 보지 못했다.
     쪽 표기는 다음과 같다.
       · 본문 p.N = 본문 PDF 쪽 (1–12 · 인쇄 쪽 번호 없음).
       · SI p.N = SI PDF 쪽 (1–68). SI 인쇄 쪽 = PDF 쪽 − 1 이다 (예: Table S8 = SI p.8 = 인쇄 7).
     우리 값은 [D] (our_dft_baseline) 에서만 가져왔다. 우리 DEM 수치는 [D] 에 없어 싣지 않는다. -->

# Diagnosing and overcoming performance limits of composite electrodes in all-solid-state batteries through particle-packing theory — Nam, Shim et al. (*Nature Energy* **2026**)

> slug `nam2026_particle_packing_theory_assb_composite_electrode` · DOI `10.1038/s41560-026-02168-6` · type `exp + 연속체 (2D DEM-PBD 충전 + 기하 채움 · Porespy FD tortuosity · COMSOL 2D 미세구조 분해 전기화학 FE) + ML 영상 분할 (YOLOv11x + SAHI + SAM 3) · 원자 단위 계산 0` · PDF `litdb/inbox/dem_api_20261206/3. Diagnosing and overcoming performance limits of composite electrodes in all-solid-state batteries through particle-packing theory.pdf` (본문 12 pp) + `litdb/inbox/dem_api_20261206/3. Sup) Diagnosing … particle-packing theory.pdf` (SI 68 pp · Table S1–S13 · Note S1–S4 · Fig. S1–S56 · SI 참고문헌 S1–S27) · digested `2026-12-06` · status ✅ · 태그 **[외부]**
> elements: Li, Ni, Co, Mn, O, P, S, Cl
> methods: XPS  (목록 밖 — 2D DEM (Position-Based Dynamics · 충격량 충돌) · 기하 채움 · Porespy FD tortuosity · NetworkX 측지 경로 · COMSOL 2D 미세구조 분해 전기화학 모형 + 과전압 분해 · YOLOv11x/SAHI/SAM 3 분할 · 단면 SEM · XRD · PSA · 3D XRM · EIS · DC 분극 · 원자 단위 계산 0)
> 작성: Claude API (모델 [가림] · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 (반입 조수가 원문 PDF · SI 와 [인쇄] 값 약 75 개를 대조 · 다름 0 · 카드 산술 표본 다시 셈 = 같음 · 고친 곳 = 배치 README)

> **저자**: Seung Woo Nam (1,4) · Yejin Shim (1,2,4) · Dongkyu Lee (1) · Geung-Jong Lee (2) · Jeyun Yeom (1) · Eunhyuk Choi (1) · Jeong A. Gu (3) · KyungSu Kim (2) · Junho Song (2) · Seung Ho Choi\* (2) · Woosuk Cho\* (2) · Dong-Joo Yoo\* (1) (본문 p.1).
> - 소속: 1 = School of Mechanical Engineering, Korea University · 2 = Advanced Batteries Research Center, Korea Electronics Technology Institute (KETI) · 3 = Material Development Division, L&F Co. Ltd. (Daegu) · 4 = 공동 1저자.
> - 교신: sh.choi@keti.re.kr · cho4153@keti.re.kr · djyoo@korea.ac.kr.
> - 일정: 접수 2026-02-09 · 수락 2026-10-15 · 온라인 **2026-12-03**. 온라인 날짜는 쪽 그림에서 읽었다 (p.1). 글 층에는 'xx xx xxxx' 로 깨져 있다.
> - 판권: OA CC BY-NC-ND 4.0 (p.12).
> - 동료 심사: Dongsheng Ren · Ying Shirley Meng · Eric Kazyak. 심사 보고서는 공개되어 있다고 원문이 적었다 (p.11).
> - 자금: NST GTL24013-000 · KEIT RS-2024-00437260 (MOTIE) · NRF RS-2025-02216546 (D.-J.Y.). 이해충돌 없음 (p.11).
> - 기여 (p.11): D.-J.Y.·W.C.·S.H.C. 기획 · S.W.N. 모델링 · Y.S.·J.A.G. 실험 · D.L.·G.-J.L. 분석.
> - 재료 제공: 양극재는 L&F, 고체전해질은 POSCO-JK Solid Solution 이 제공했다 (Acknowledgements).
> - 코드: https://github.com/NamSeungWoo-ABSL-KoreaUniversity/ASSB-Microstructure-Analysis (p.10 · 이 실행에서 열어 보지 못함).
> - 데이터: "available within the paper and Supplementary Information files" (p.10).
> - Jeff Sakamoto 는 저자가 아니다.
>
> **계보 (원문 참고문헌으로만)**
> - ref 26 = Nam, S. W. et al. *ACS Appl. Energy Mater.* 8, 6876–6888 (2025). 제1저자가 같은 복합 양극 불균일성 리뷰다.
> - 이름이 같은 공저자의 선행 연구가 두 편 있다. ref 10 = Lee, D. et al. *Joule* 9, 102046 (2025) 와 ref 37 = Lee, G.-J. et al. *ACS Energy Lett* 9, 3807–3814 (2024) 이다. ref 37 은 이 논문의 Li–Si 보호층 출처다. 두 편 모두 저자가 동일인인지는 [미확인] 이다.
> - 같은 문제 계열의 연속체 선행으로 ref 8 · 9 (Naik · Vishnugopi · Mukherjee) 가 있다.
> - 충전 이론 출처로 ref 22 (Wong & Kwan, *Powder Technol.* 268, 357–367, 2014) · ref 28–31 을 인용한다.
> - [D] 에 이름이 보이는 litdb 카드는 ref 36 = Schwietert *Nat. Mater.* 19, 428–435 (2020) → `schwietert2020_redox_activity_vs_electrochemical_stability` 하나다. 나머지 인용 문헌의 카드 유무는 이 실행에서 확인하지 못했다 (INDEX 를 보지 못함).
> - 참고문헌 숫자 (권 · 쪽 · 연도) 는 p.10–11 쪽 그림과 대조했다.
>
> 🎤 관련 발표: 이 실행에서 `litdb/talks/*` 를 보지 못했다 — 메인 세션이 대기열을 확인한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

이 카드는 "입자 충전 이론으로 전고체 복합 양극의 성능 한계를 진단 · 극복한 방법을 우리 DEM 결과와 대조" 하려고 읽는다. 우리 DEM 결과는 기공 ↔ AM 함량의 Furnas dip, 크기비, SE 퍼콜레이션, 이온 경로 수송 tortuosity, 접촉 수다.

값 표지는 다음 다섯 가지다.

| 표지 | 뜻 |
|---|---|
| [인쇄] | 본문 · 표 · 캡션 · 그림 안 글자로 인쇄된 값 |
| [판독] | 첨부 크롭에서 읽은 값 (방법 · 오차를 같이 적음) |
| [판독·쪽그림] | 크롭 없이 document 쪽 그림에서 읽은 값 (크롭 아님) |
| [카드 산술] | 이 카드가 인쇄 · 판독 값으로 계산한 값 (식을 같이 적음) |
| [미확인] | 받은 원문 (본문 + SI) 전체에 없는 값 |

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **① 충전 이론 — 식** | **해석적 충전 모형의 식 · 계수는 원문에 없다** (Furnas · Aim–Toufar · CPM · Kwan 3-parameter 의 wall/loosening/wedging 계수 모두 없음). 'wall effect · wedging effect · loosening effect' 는 도식 (Fig. 4a,b) 과 문장으로만 쓰였다. 실제 설계 도구는 2D DEM (PBD) + 기하 채움 + Porespy FD tortuosity 다. "particle-packing theory" 는 개념 틀 · 인용 (ref 22–24 · 28–31) 수준이다. | 본문 p.6 · Fig. 4a,b [판독·쪽그림] · SI Note 4 (SI p.21–22) |
| ① DEM 식 · 가정 | **식**: Eq. 28 v(t+Δt)=v(t)+gΔt · Eq. 29 x 갱신 · Eq. 30 J_n = −(1+e)(v_rel·n)/(1/m_i+1/m_j) · Eq. 31 \|J_t\| ≤ μ\|J_n\|<br>**계수**: e = **0.02** · μ = **0.05** · g = **9.81 × 10⁻⁴ μm μs⁻²** (= 981 m s⁻² ≈ 100 g₀ [카드 산술]) · "elevated … to accelerate the settling process and simulate high-compaction forces"<br>**영역 · 초기화**: 2D 200 μm × 200 μm · RSA 무겹침 초기 배치 · 운동에너지가 소산되면 정지<br>**이후 처리**: micro-gap 주입 (형태학 opening 매개변수 ε) → DEM 의 SE 입자 제거 → 1 μm SE 기하 채움 (목표 void < 3 %) · SE–CAM 겹침 ≤ 90 % · SE–SE 겹침 ≤ 98 % (SE 입자 면적 기준) · Boolean 차 | [인쇄] SI p.21–22 (Eq. 28–31) |
| ① 입력 | **크기** (정수 μm): D_large 8–10 (Fig. 4d) · 4–10 (Fig. 4c 색축) · D_small 4–9 · D_SE = 1 (고정) · 군마다 단분산 원판으로 읽힌다 ("two types of Cathode Active Materials (D_Large, D_Small) and fixed fine Solid Electrolytes")<br>**분율**: 작은 AM 분율 10–90 % (10 % 간격) · AM 92 wt% (+90 · 94 wt% Fig. S34)<br>**밀도 · 부피 분율**: SE 밀도 1.4–3.0 g cm⁻³ 쓸기 · wt%→vol% 변환 (Table S11, 예: SE 1.8 → AM 81.18 / SE 18.82 vol%) · 공정 밀도 AM 4.8 · SE 1.82 g cm⁻³ (Note S1)<br>**입도 분포**: PSD 는 DEM 에 쓰지 않는다 [미확인 — 단분산 여부를 명시한 문장은 없다] | [판독] Fig. 4c–f · [인쇄] Table S11 (SI p.10) · Note S1 (SI p.13) |
| ① 출력 | **packing density (%)**: 정의가 모호하다 — §14 불일치 ⑭<br>**τ (w/ void)**: 2D FD, Eq. 10 τ = ε_SE·D_bulk/D_eff<br>**접촉 수 · 배위수 · AM–SE 접촉 면적**: DEM 출력으로는 **원문에 없음**<br>**SE 퍼콜레이션 분율 · 연결 성분**: **원문에 없음** | SI Note 2 · 4 |
| ① 매개변수 출처 | e · μ · g 의 출처 · 보정 근거는 원문에 없다. Δt · 입자 질량 (밀도) · 입자 수 · 정지 기준 · ε 값은 [미확인] 이다. | SI p.21–22 |
| **② 진단 지표** | 상분율 (Eq. 7) · AM coverage R_cov (Eq. 8) · SE · void 절편 길이 (Eq. 9) · 2D τ w/ · w/o void (Eq. 10) · 3D 모형 τ · σ_eff · 실측 σ_eff (DC 분극 Eq. 1) · 전자 전도도 (Eq. 2) · 과전압 분해 (Eq. 19–27) · CC 충전 끝 C_CAM/C_max 지도 · 두께 방향 농도 단면 | 본문 p.9–10 · SI Note 2–3 |
| ② 실측 — 로딩 | 22.6 (Fig. 2) · 37.7 (Fig. 5b,c,f · Fig. S10 · S38–S41 · S51) · 52.7 (Fig. 5d) · 15.1 (Fig. 5e) · 28.3 (파우치) mg cm⁻² | [인쇄] Table S13 |
| ② 실측 — 압력 | 성형 500 MPa · SE 층 70 MPa · 운전 ≈ 60 (10 N m) / 7 (2 N m) / 4 MPa (파우치) · WIP 80 °C 500 MPa 10 min | [인쇄] p.9 |
| ② 실측 — 전도도 | SE-1 2.0 (30 °C) / 5.4 (60 °C) mS cm⁻¹ · 복합 σ_eff ≈ 0.147 / 0.034 / 0.007 mS cm⁻¹ (76/84/92 wt% · 30 °C) · LPSCl\|C65 전자 2.67 mS cm⁻¹ (60 °C) | [인쇄] Fig. S8 · Table S10 · [판독·쪽그림] Fig. S14b |
| ② 실측 — 용량 · 율 | §3d | — |
| **③ 설계** | 큰 AM **9 μm** (AM-9, D50 9.3 μm — 본문 p.6 은 9.4) **70 %** + 작은 AM **4 μm** (AM-4, D50 4.3 μm) **30 %** (AM 내 wt%) + SE **1 μm** · AM:SE = **92:8 wt%** (탄소 없음)<br>**창**: 1.75 < D_large/D_small · 20 wt% < f_small < 40 wt%<br>**근거**: Fig. 4c–g 2D DEM<br>**실증**: τ 19.0 → 8.5 · 전극 밀도 3.38 → 3.49 g cm⁻³ · void 9.4 → 5.4 % · 1.5 C 187.2 mAh g⁻¹ (AM-4 ≈ 70 [판독·쪽그림]) | [인쇄] p.6 · Table S8 · [판독] Fig. 4 |
| **④ 미세구조 분석** | **단면**: JEOL JSM-IT200 SEM · JEOL IB-19520CCP 냉각 단면 연마 5 kV 1 h<br>**분할 모델**: YOLOv11x (Roboflow 주석 · 72/22/17 영상 · 100 epochs · 640 px · batch 4 · 증강 ×5 → 369 장) + SAHI (overlap 0.4) → 상자 프롬프트 → SAM 3<br>**지표**: Eq. 7–10 · Porespy FD · NetworkX 측지 경로<br>**검증**: Table S7 (CAM IoU 0.937 · SE 0.767 · void 0.638) · 영역 n = 10 / 14<br>**자료**: 코드는 GitHub 에 있다. SI 부속 zip · txt 는 받지 못했다. | [인쇄] p.9–10 · SI p.14–16 · Table S7 |
| **⑤ 우리 DEM 대조 표** | §3a (조성 · 기하 · 충전 · τ 의 조건-값-단위) · §7c (대조 틀). **우리 DEM 값은 [D] 에 없다** — 메인 세션이 채운다. | — |

---

## 1. 한 줄 요약

AM 92 wt% 를 넘는 황화물 복합 양극에서는 AM 입자 사이 목 (neck) 에 기공이 쌓여 SE 망이 끊긴다. 이것이 한계라는 것을 SEM 디지털 트윈 · 2D 전기화학 모형으로 진단했다. 92 wt% 단일 4 μm AM 의 2D τ 는 19.0 이고, 기공을 지우면 4.2 다. 3 C 과전압의 67.9 % 가 양극 내 이온 수송이다.

처방은 2D DEM 화면으로 고른 9 μm + 4 μm (70:30) "삼봉 (trimodal)" 조합이다. τ 를 8.5 로, void 를 5.4 % 로 낮췄고, 60 °C 에서 10.3 mAh cm⁻² (0.1 C · 52.7 mg cm⁻²) 를 냈다.

**우리 DEM 에 가장 중요한 사실**은 따로 있다. 저자들의 DEM 은 void 를 3 % 미만으로 강제로 채워 '목 막힘 기공' 자체를 모형에서 지운다. 그래서 DEM 의 τ 순위 (단일 4 μm ≈ 6.5 < 삼봉 ≈ 9.3) 는 실험 SEM 의 τ 순위 (19.0 > 8.5) 와 거꾸로다. 설계는 "충전 밀도 > 90 %" 기준으로 성립했다 (§10 ①).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| S. W. Nam, Y. Shim (공동 1저자) … S. H. Choi\*, W. Cho\*, D.-J. Yoo\* | *Nature Energy* 2026 (온라인 2026-12-03) | 10.1038/s41560-026-02168-6 | **양극**: 다결정 LiNi0.9Co0.05Mn0.05O2 (NCM955, L&F) AM-4 (D50 4.3 μm) · AM-9 (D50 9.3 μm)<br>**전해질**: Li6PS5Cl (LPSCl, POSCO-JK, D50 1.0 μm = SE-1) · 분리막용 LPSCl 3.0 μm<br>**탄소 · 결착**: Super C65 · PTFE 0.5 wt% (건식 후막)<br>**음극**: Li–In · LTO (Li4Ti5O12) · Li–Si 보호 Li 금속 | 실험 + 2D DEM + 2D 미세구조 전기화학 FE + ML 분할 |

**동기** (p.1–2)
- 대부분의 복합 양극은 AM 70–80 wt% 에 머문다 (Table S1–S3).
- 황화물 SE 는 밀도가 낮아 (~1.82 g cm⁻³ · p.1) 부피 에너지를 깎는다.
- 기존 처방에는 한계가 있다. SE 미세화 (ref 10–12), AM 위 SE 코팅 (ref 13–14), 조성 경사 (ref 15–17), 양극재 이봉 (ref 18–21) 이 그것이다. 이들은 "do not fundamentally resolve the trade-off between dense particle packing and continuous ion transport" (p.2) 라고 원문은 쓴다.

**질문**
- AM > 90 wt% 에서 무엇이 율 성능을 죽이는가? 기공 · 퍼콜레이션인가, 반응 속도인가?
- 그것을 입자 크기 조합으로 풀 수 있는가?

---

## 3. 핵심 수치 총정리 ★

### 3a. 조성 · 기하 · 충전 — 우리 DEM 대조용 (★ 읽는 목적 ⑤)

**표 A — 조성**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| 공칭 조성 (NCM:SE:SC) | 76:22.5:1.5 · 84:15:1 · 92:8 (탄소 없음) · 삼봉 92:8 (AM-9:AM-4 = 7:3) | wt% | [인쇄] p.9 |
| 공정 밀도 | NCM955 4.8 · Li6PS5Cl 1.82 | g cm⁻³ | [인쇄] SI p.13 (Note S1) |
| 부피 분율 (고체 기준 · 탄소는 SE 로 셈) | 76 wt% → AM 54.6 / SE 45.4 · 84 → 66.6 / 33.4 · 92 → **81.3 / 18.7** | vol% | [카드 산술] v_i = (w_i/ρ_i)/Σ(w/ρ) |
| DEM SE 밀도 쓸기 (92 wt% · 70:30) | 3.0 → 87.79/12.21 vol% · 1.8 → **81.18/18.82** · 1.4 → 77.03/22.97 | vol% | [인쇄] Table S11 |

**표 B — 입자 크기**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| 입자 D50 | AM-4 4.3 (SEM · PSA) · AM-9 9.3 (Methods · Fig. S35) / 9.4 (본문 p.6) · SE-1 1.0 · 분리막 LPSCl 3.0 | μm | [인쇄] p.2, 6, 9 · Fig. S7, S8, S35 |
| 크기비 AM/SE | AM-4/SE-1 = 4.3 · AM-9/SE-1 = 9.3 · DEM 은 4/1 · 9/1 | — | [카드 산술] |
| 크기비 AM/AM (채택) | 9.3/4.3 = 2.16 · DEM 9/4 = 2.25 | — | [카드 산술] |

**표 C — DEM 설정**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| DEM 영역 | 2D 200 × 200 (= 40,000 μm²) | μm | [인쇄] SI p.21 · Fig. S33 캡션 |
| DEM 반복 | 선택 조합만 10 회 (Fig. S33) · 화면 점 (Fig. 4) 회수 | — | [인쇄] SI p.50 · 화면 회수 [미확인] |
| DEM SE 채움 목표 | void < 3 % · 겹침 SE–CAM ≤ 90 % · SE–SE ≤ 98 % | % | [인쇄] SI p.22 |

**표 D — DEM 결과 (92 wt%)**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| 충전 밀도 — 채택 삼봉 (9 μm 70 % + 4 μm 30 % · SE 1.8) | 90.04 | % | [인쇄] Table S11 |
| 충전 밀도 · τ — 채택 삼봉 (Fig. S33 10 회 평균) | 90.0 · τ ≈ 9.3 | % · — | [판독·쪽그림] Fig. S33 (±0.05 % · ±0.5) |
| DEM 단일 크기 AM–SE 7 점 | (87.0, 6.5) · (88.2, 7.9) · (89.3, 8.8) · (89.9, 12.1) · (90.35, 13.8) · (91.05, 15.0) · (91.5, 20.0) — 충전 밀도 ↑ ↔ τ ↑ | (%, —) | [판독] Fig. 4g (±0.05 % · ±0.5) · 크기 표지 없음 |
| 위 7 점의 10 회 평균 | (87.0, 6.8) · (88.2, 7.6) · (89.1, 8.8) · (89.85, 11.0) · (90.47, 13.4) · (91.03, 14.5) · (91.3, 16.7) | (%, —) | [판독·쪽그림] Fig. S33 |
| 작은 AM 분율 쓸기 (큰 10 μm) | 10 % 90.95 · 30 % 90.25 · 40 % 89.85 · 90 % 87.3 — **단조 감소, 내부 극대 없음** | % | [판독] Fig. 4e (±0.1) |
| SE 부피 ↑ → 충전 밀도 | 12.21 vol% 88.83 → 18.82 vol% 90.04 → 22.97 vol% 90.30 — **단조 증가** | % | [인쇄] Table S11 |
| AM wt% (단일 4 μm 추정점) | 90 wt% 87.3 · 92 wt% 87.0 · 94 wt% 86.3 | % | [판독·쪽그림] Fig. S34a,c · [판독] Fig. 4g (표지 'AM-4' 는 Fig. S34c 에만) |

**표 E — 실험 미세구조 (SEM 2D) 와 밀도**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| SEM void (2D 면적) 76/84/92(AM-4)/삼봉 | 5.4±0.8 · 8.4±0.7 · 9.4±1.1 · 5.4±1.0 | % | [인쇄] Table S8 |
| SEM τ (2D) w/ void | 2.6±0.3 · 4.2±1.0 · **19.0±3.8** · **8.5±1.1** | — | [인쇄] Table S8 |
| SEM τ (2D) w/o void (기공 지움) | 2.1±0.2 · 2.4±0.2 · **4.2±0.7** · **6.0±1.3** | — | [인쇄] Table S8 |
| 3D 모형 τ 76/84/92 | ≈1.4 · ≈1.85 · ≈13.0 | — | [판독] Fig. S4 (±0.2 · ±0.5) |
| 측정 전극 밀도 76/84/92(AM-4)/92(삼봉) | 2.77 · 3.05 · 3.38 · 3.49 | g cm⁻³ | [인쇄] Fig. S56 캡션 · p.6 |
| 이론 (무기공) 밀도 | 3.446 · 3.804 · 4.244 · 4.244 | g cm⁻³ | [카드 산술] Note S1 Eq. 2 |
| 상대 밀도 → 기공 | 0.804 · 0.802 · 0.796 · 0.822 → 19.6 · 19.8 · 20.4 · 17.8 % (**SEM void 의 2–4 배** · §14 ⑥) | — | [카드 산술] |

**표 F — 실측 전도도와 접촉 · 수송 지표**

| 조건 | 값 | 단위 | 표지 · 위치 |
|---|---|---|---|
| 실측 σ_eff (30 °C) 76/84/92 | ≈0.147 · ≈0.034 · ≈0.007 | mS cm⁻¹ | [판독·쪽그림] Fig. S14b, S6 (±0.003) |
| 3D 모형 σ_eff 76/84/92 | ≈0.18 · ≈0.07 · ≈0.004 | mS cm⁻¹ | [판독·쪽그림] Fig. S6 (±0.005) |
| 실험에서 거꾸로 낸 수송 τ (ε_SE·σ_SE/σ_eff · σ_SE 2.0 mS cm⁻¹ 30 °C · ε = Table S8 SE 면적) | 76 ≈ 6.1 · 84 ≈ 18.7 · 92 ≈ 47 (σ_eff ±0.002 이면 36–65) — 2D 영상 τ 의 2.3–4.5 배 | — | [카드 산술] (원문은 하지 않음) |
| AM coverage 평균 (구간 중앙값) 76/84/92/삼봉 | ≈ 90 · 87 · 73 · **70** % · coverage 0–10 % 입자 비율: 0.4 · 0.9 · 8.3 · 3.7 % | % | [카드 산술] 구간값 [인쇄] Fig. 2h · Fig. S43b |
| SE 절편 < 1 μm 비율 76/84/92/삼봉 | 61.6 · 76.7 · 91.2 · 81.1 | % | [인쇄] Fig. 2i · Fig. S43c |
| void 절편 < 0.5 μm 비율 76/84/92/삼봉 | 94.1 · 79.6 · 73.3 · 84.2 | % | [인쇄] Fig. S13 · Fig. S43d |
| 접촉 수 · 배위수 | — | — | **원문에 없음** |

### 3b. 진단 — AM 분율 76/84/92 wt% (AM-4 + SE-1 · 22.6 mg cm⁻² · Li–In · 60 °C · 60 MPa)

| 물성 | 76 wt% | 84 wt% | 92 wt% | 표지 · 위치 |
|---|---|---|---|---|
| 1 C 정의 (전류밀도) | 3.6 | 4.0 | 4.4 mA cm⁻² | [인쇄] Table S13 · 1 C = 210 mAh g⁻¹ [인쇄] Fig. 2b |
| 5 C / 0.1 C 용량 유지 | 78.6 % | 75.2 % | **12.9 %** | [인쇄] p.2 |
| 5 C 용량 | 177.0 | 172.1 | ≈25 mAh g⁻¹ | [인쇄] p.2 · 92 는 [판독] Fig. 2a (±5) |
| 0.1 C 용량 (거꾸로 계산) | 225.2 | 228.9 | — | [카드 산술] 177.0/0.786 · 172.1/0.752 |
| 3 C 방전 용량 | ≈190 | ≈197 | ≈45 mAh g⁻¹ | [판독·쪽그림] Fig. 2c (±5) |
| 상분율 AM / SE / void | 49.8 / 44.8 / 5.4 | 59.8 / 31.8 / 8.4 | 74.4 / 16.3 / 9.4 % | [인쇄] Table S8 (n = 10/10/14) |
| τ w/ void → w/o void | 2.6 → 2.1 | 4.2 → 2.4 | 19.0 → 4.2 | [인쇄] Table S8 |
| 3 C 과전압 (실제 / 이상) | 겹침 | 겹침 | **0.62 V / 0.35 V** | [인쇄] Fig. 3j · Fig. S30, S31 |
| cathode ionic 기여 (실제 / 이상) | — | — | **67.9 % / 22.2 %** (= 0.42 / 0.078 V [카드 산술]) | [인쇄] p.6 · Fig. 3j |

### 3c. 설계 화면 (2D DEM · 92 wt% · SE 1 μm)

| 결과 | 값 | 표지 · 위치 |
|---|---|---|
| 임계 기준 | packing density > 90 % · τ < 10 | [인쇄] Fig. 4 캡션 |
| 크기 창 | D_large/D_small > 1.75 ("exceptionally low" τ) | [인쇄] p.6 |
| 분율 창 | 20 wt% < f_small < 40 wt% | [인쇄] p.6 |
| 충전 밀도 > 90 % 조건 | 작은 AM < 40 % (큰 9–10 μm 에서만 성립) | [인쇄] p.6 · [판독] Fig. 4e |
| 저 τ 조합 | 큰 8–10 μm + 작은 4–5 μm | [인쇄] p.6 · [판독] Fig. 4d |
| 채택 조합 | 9 μm 70 % + 4 μm 30 % + 1 μm SE | [인쇄] p.6 |
| 90 · 94 wt% 확장 | "applicable" (본문). 94 wt% 에서는 채택 조합 (89.2 %, τ ≈ 11.3) 과 '이상' 조합 (89.3–89.6 %, τ 10.3–12.6) 이 **둘 다 기준 미달** | [인쇄] p.6 · [판독·쪽그림] Fig. S34c |

### 3d. 전기화학 (삼봉 92 wt% · 주로 60 °C)

| 조건 | 값 | 표지 · 위치 |
|---|---|---|
| 37.7 mg cm⁻², 1 C / 1.5 C | 195.2 / 187.2 mAh g⁻¹ (AM-4 bimodal ≈125 / ≈70) | [인쇄] p.6 · AM-4 [판독·쪽그림] Fig. 5b (±5) |
| 1.5 C 전류밀도 | 10.93 (Table S3) / 10.95 (Fig. 5c) mA cm⁻² | [인쇄] |
| 52.7 mg cm⁻², 0.1 C (1.02 mA cm⁻²) | **211.8 mAh g⁻¹ · 10.3 mAh cm⁻²** | [인쇄] Table S1 · 본문은 "210 mAh g⁻¹" |
| 52.7 mg cm⁻², 0.3 C (3.06 mA cm⁻²) | 202.4 mAh g⁻¹ · 9.8 (9.82) mAh cm⁻² · 100 사이클 87.5 % | [인쇄] Table S1, S3 · p.6 |
| LTO · 15.1 mg cm⁻² · 3 C (8.7 mA cm⁻²) | 2,000 사이클 80.5 % · "areal capacity 2.9 mAh cm⁻²" (명목값 · 실제 3 C 방전 ≈150 mAh g⁻¹ → ≈2.1 mAh cm⁻²) | [인쇄] p.7 · [판독·쪽그림] Fig. 5e · [카드 산술] §14 ③ |
| LTO · 37.7 mg cm⁻² · 1 C (7.3 mA cm⁻²) | 300 사이클 86.6 % | [인쇄] p.7 · Fig. S51 |
| Li–Si 보호 Li · 7 MPa · 37.7 · 2.2 mA cm⁻² | 203.8 mAh g⁻¹ · 7.06 mAh cm⁻² · 50 사이클 안정 | [인쇄] Table S3 · Fig. 5f |
| 파우치 (LTO) · 4 MPa · 28.3 mg cm⁻² · 2.7 mA cm⁻² | 첫 방전 185.0 mAh g⁻¹ · 100 사이클 후 2번째 사이클 대비 87.3 % | [인쇄] p.8 |
| 30 °C · 37.7 | 0.73 mA cm⁻² 194.5 mAh g⁻¹ (6.75 mAh cm⁻²) · 3.64 mA cm⁻² 155.1 (5.38) · 1.5 C ≈45 mAh g⁻¹ | [인쇄] Table S2 · [판독·쪽그림] Fig. S40 |
| 부피 에너지 (0.1 C) 76 / 84 / 92 삼봉 | 1,818.7 / 2,248.7 / 2,740.1 Wh L⁻¹ | [인쇄] Table S12 |
| 무게 에너지 (0.1 C) 76 / 84 / 92 삼봉 | 656.6 / 737.3 / 785.1 Wh kg⁻¹ | [인쇄] Table S12 |
| 이론 상한 (Note S1, 76→92 wt%) | 599→725 Wh kg⁻¹ · 2,062→3,075 Wh L⁻¹ | [인쇄] Fig. 1a · Table S4 |

### 3e. 모형 매개변수 (Table S10 · 60 °C)

| 매개변수 | 값 | 출처 (원문 분류) |
|---|---|---|
| 분리막 이온 전도도 (3 μm LPSCl) | 9 mS cm⁻¹ | measured 60 °C |
| LPSCl\|C65 혼합 영역 전자 전도도 | 2.67 mS cm⁻¹ | measured 60 °C (Fig. S16) |
| LPSCl\|C65 혼합 영역 이온 전도도 | 5 mS cm⁻¹ | measured 60 °C |
| NCM955 Li 확산계수 | 3.5 × 10⁻¹⁵ m² s⁻¹ | SI ref S17–S19 · 민감도 보정 (Fig. S25–S27) |
| 양극 AM/SE 교환 전류 | 2 A m⁻² | SI ref S18, S20 · 보정 (Fig. S22–S24) |
| 초기 / 최대 Li 농도 | 49,559 / 50,060 mol m⁻³ (초기 SOL = 0.990 [카드 산술]) | calculated / 계산 후 보정 |
| 음극 교환 전류 | 100 A m⁻² | assumed |
| In–Li 평형 전위 | 0.62 V | SI Note 3 Eq. 24 |
| 온도 | 333.15 K | fixed |
| σ_CAM (NCM 전자) · α_a · α_c · OCV 원자료 | **원문에 없음** (OCV 는 그림만 · Fig. S17) | [미확인] |

[카드 산술 · 표준 원자량] c_max 를 대조했다. LiNi0.9Co0.05Mn0.05O2 의 M ≈ 97.46 g mol⁻¹ 이므로 4.8 × 10⁶ g m⁻³ / 97.46 = 49,250 mol m⁻³ 이다. 인쇄값 50,060 보다 1.6 % 작다 ("subsequently calibrated").

이론 용량 F/(3.6 M) ≈ 275 mAh g⁻¹ 에 Fig. S17 OCV 의 최소 정규화 농도 ≈0.18 [판독·쪽그림] 를 적용하면, 최대 이용 ≈ 0.82 × 275 ≈ 225 mAh g⁻¹ 이다. 0.1 C 실측 225–229 와 맞는다.

### 3f. 문헌 비교값 (소환값 — 이 논문이 잰 것 아님 · Table S1–S3)

| 출처 | AM wt% | 조건 | 용량 · 비고 |
|---|---|---|---|
| ref [14] (Kim, Y. J. 2024) | 92 | 55 °C · 0.60 mA cm⁻² | 140.0 mAh g⁻¹ · 1.40 mAh cm⁻² — Table S1 에서 유일한 92 wt% 선행 |
| ref [48] | 90 | 60 °C · 60 MPa · 1.30 mA cm⁻² | 167.7 mAh g⁻¹ · 6.00 mAh cm⁻² |
| ref [35] / S11 | 80 | 60 °C · 4 MPa · 2.88 mA cm⁻² | 211.0 mAh g⁻¹ · 7.10 mAh cm⁻² |
| S15 | 70 | 55 °C · 3.0 mA cm⁻² · 70.9 mg cm⁻² | 125.0 mAh g⁻¹ · 6.2 mAh cm⁻² |

전체 비교는 Table S1 (14 편) · S2 (상온 8 편 · S1–S8) · S3 (고온 8 편 · S9–S16) 에 있다. 모두 [인쇄] SI p.3–4 다.

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 재료 · 혼합 (p.9)
- **양극재**: 다결정 NCM955 (L&F) AM-4 4.3 μm · AM-9 9.3 μm. XRD 가 pristine NCM955 와 일치한다 (Fig. S7, S35).
- **고체전해질 · 탄소**: SE = Li6PS5Cl (POSCO-JK) SE-1 1 μm. 탄소 = Super C65 (제조사 표기 없음 [미확인]).
- **혼합**: ZrO2 볼과 vortex mixer 로 15 min. 볼 크기 · 볼:분말 비는 [미확인] 이다.
- **삼봉**: AM 92 wt% 고정. 큰 (9 μm) : 작은 (4 μm) = 7:3 (wt).
- **건식 후막**: 삼봉에 PTFE 0.5 wt% (Daikin) 를 넣고 혼합 · 반죽했다. 이 PTFE 전극이 어느 셀에 쓰였는지는 [미확인] 이다. SI Note 3 은 "the pellet-type cathodes used for the model validation were prepared without binder" 라고 쓴다.
- **LTO 음극**: LTO (Sigma-Aldrich) 60 : LPSCl 38 : Super C 2 wt%, 같은 vortex 15 min.

### 4b. 셀 (p.9)
- **환경**: 건조실 이슬점 < −50 °C.
- **Li–In 반쪽셀**
  - SE 층: LPSCl (평균 3.0 μm) 150 mg 을 13 mm PEEK 몰드에 넣고 일축 70 MPa.
  - 양극: 복합 분말을 올려 500 MPa.
  - 음극 · 집전체: 반대쪽 Li–In 박. 양극 쪽 10 μm Al 박, 음극 쪽 10 μm SUS 박.
  - 체결: 볼트 3 개 · 10 N m ≈ 60 MPa.
- **저압 셀**
  - 양극 복합 50 mg (= 37.7 mg cm⁻² [카드 산술] 50/1.326).
  - 반대쪽에 SUS 위 nSi 보호층을 두고 500 MPa 로 누른다. SUS 를 떼고 Li 금속을 올린다.
  - 체결 2 N m ≈ 7 MPa.
- **LTO 풀셀**
  - LPSCl 150 mg 70 MPa → 삼봉 20 mg (= 15.1 mg cm⁻² [카드 산술]) + LTO 복합 45 mg → 함께 500 MPa.
  - 집전체: 탄소 코팅 Al / SUS. N/P ≈ 1.1.
- **파우치**
  - 자립 LPSCl 막: butyl butyrate 습식 캐스팅. LPSCl : 결착제 = 97:3 wt%. 결착제는 원문에 "butadiene rubber binder (Mn ~ 250,000, NBR, Kumho Petrochemical)" 로 적혀 있다.
  - 막 성형: PTFE 필름 위 캐스팅 → 80 °C 2 h 건조 → 박리.
  - 크기: 양극 20 × 20 · LPSCl 24 × 24 · LTO 22 × 22 mm.
  - 진공 밀봉 후 WIP: 80 °C · 50 MPa min⁻¹ 로 500 MPa 까지 → 10 min 유지.
  - 운전: SUS 판 + 볼트 4 개 · 4 MPa.
- **셀 수**: "The cell-test data presented in the main figures are from individual cells." (p.9). 재현은 Fig. S50 에 있다.
- **면적**: 몰드 면적 1.326 cm² (Eq. 1–2). 13 mm 지름이면 π(0.65)² = 1.327 cm² 로 일치한다 [카드 산술].

### 4c. 전기화학 (p.9 · Table S13)
- **장비 · 전처리**: WBCS3000 (Wonatech). 4 h 휴지 → 0.1 C 형성 1 사이클.
- **전압 창**: Li–In 1.9–3.7 V · Li 2.5–4.3 V · LTO 0.4–2.8 V. Table S13 은 Fig. S51 · S55 의 LTO 창을 "0.4-2.8 / 0.4-2.9" 로 적었다.
- **온도 · 방식**: 오븐 30 또는 60 °C. "CC–CV charging and CC discharging modes were employed for all measurements" (p.9).
- **율 시험**
  - 22.6 mg cm⁻²: 0.5 → 1 → 3 → 5 C, 각 5 사이클 (본문 서술). Fig. 2a 에는 앞 0.1 C · 끝 0.5 C 가 더 있다.
  - 37.7 mg cm⁻²: 0.3 · 0.5 · 1 · 1.5 C, 각 3 사이클.
- **장기**: LTO 3 C (8.7 mA cm⁻²).
- **EIS**: 7 MHz–0.1 Hz · 10 mV.
- **C-rate 정의**: 1 C 는 조성 · 로딩마다 다르다 (Table S13).
  - 22.6 mg cm⁻²: 3.6 / 4.0 / 4.4 mA cm⁻² (76/84/92).
  - 37.7 mg cm⁻²: 6.0 / 6.6 / 7.3.
  - 검산: 1 C = 로딩 × w_AM × 210 mAh g⁻¹ 로 모두 맞는다 (예: 22.6 × 0.76 × 0.210 = 3.607) [카드 산술].

### 4d. 분석 (p.9–10)
- **분말 관찰**: FE-SEM Zeiss Gemini 460, 15 kV.
- **단면**
  - 장비: JEOL JSM-IT200 + EDS (건조실). 냉각 단면 연마기 JEOL IB-19520CCP, 5 kV · 1 h (모든 양극 동일).
  - 영역 크기 · 배율 · 화소 크기: [미확인].
- **XPS**: VG Multilab ESCA 220i (건조실 내).
- **PSA**: Microtrac S3500. CAM 20 mg 을 IPA 에 넣고 30 °C 에서 5 min 초음파.
- **XRD**: PANalytical, 자작 폴리이미드 밀봉 홀더.
- **3D XRM**: Bruker SKYSCAN 2214 CMOS. voxel 0.3 μm · 70 kV · 110 μA · 시료당 ≈16 h. Avizo 로 0.3–1.5 μm 기공만 분할했다. **다공도 수치는 원문에 없음.**
- **이온 전도도 (복합)**
  - DC 분극: 200 μA 정전류 · 30 °C. 셀 = SUS\|Li\|LPSCl\|양극 복합\|LPSCl\|Li\|SUS.
  - Eq. 1: σ_cathode = L / [(R × A) − (2 L_SE × ρ_SE)]. ρ_SE 는 SUS\|LPSCl\|SUS EIS 로 구했다.
  - 각 층 두께 L · L_SE 값은 [미확인] 이다.
- **전자 전도도**
  - Al\|LPSCl–C65\|Al, 60 °C. 인가 ±5, ±10, ±30, ±50, ±100, ±150, ±200, ±250, ±300 mV.
  - 정상 전류의 I–V 기울기로 R 을 구한다. Eq. 2: σ_e = L/(R A).
  - 시료는 LPSCl:C65 = 15:1 wt% (Fig. S16 캡션). 두께 [미확인].

### 4e. 영상 AI 분할 (SI Note 2 · SI p.14–16)
- **학습 데이터**: YOLOv11x 를 Roboflow 주석으로 미세조정했다. 100 epochs · 640 px · batch 4. 원 데이터는 학습 72 / 검증 22 / 시험 17 장이다.
- **증강**: 학습 예당 5 출력 (좌우 · 상하 뒤집기 · 회전 · 밝기 · 노출 ±5 %) → "expanded the training set to 369 images".
- **추론**: SAHI (patch overlap 0.4) → YOLO 상자 → SAM 3 프롬프트 → 마스크 → 상 지도.
- **주석 클래스**: CAM (파랑) · void (청록) 상자 (Fig. S2). SE 는 나머지로 남는 것으로 읽힌다. SE 클래스를 따로 만들었는지는 [미확인] 이다.
- **계산 환경**: Ubuntu 24.04 · RTX 3050 · PyTorch 2.5.1 · CUDA 12.4.
- **지표 식**
  - Eq. 7 상분율 = ΣA_mask/A_total × 100.
  - Eq. 8 R_cov = (1 − L_CAM/Void / L_total) × 100.
  - Eq. 9 L_i = L_total/N_i (가로 · 세로 격자선 절편).
  - Eq. 10 τ = ε_SE·D_bulk/D_eff (Porespy FD · ∇²C = 0 · X · Y 축 각각). 표에 실린 τ 가 어느 축인지는 [미확인] 이다.
- **보조 처리**
  - "a minute morphological dilation was optionally applied to guarantee percolation pathways in the 2D plane". 언제 적용했는지는 [미확인] 이다.
  - 골격화 + NetworkX 로 측지 경로를 구했다. 측지 결과 수치는 원문에 없다.
- **검증**: 수동 분할 대비 지표 (Table S7) · 대표 비교 (Fig. S12).

### 4f. DEM + 구조 생성 (SI Note 4 · SI p.21–22) — §0 ① 참조
- **구현**: Python + Numba (물리), Shapely · Porespy (기하).
- **단계**
  1. 큰 AM · 작은 AM · SE (1 μm) 를 RSA 로 무겹침 배치한다.
  2. PBD 2D DEM 으로 침강시킨다 (Eq. 28–31).
  3. 역학 평형에서 "packing density (solid volume fraction) of the CAM skeleton" 을 정량한다.
  4. micro-gap 주입 (침식 · opening, ε) 으로 "unphysical percolation blockage by CAM point contacts" 를 막는다.
  5. DEM 단계의 SE 입자를 지운다.
  6. 1 μm SE 를 틈에 반복 채워 void < 3 % 를 만든다.
  7. SE–CAM 겹침 ≤ 90 % 를 허용하고 Boolean 차로 정리한다. SE–SE 겹침 ≤ 98 % 를 허용한다.
  8. Porespy FD 로 τ 를 계산한다.
- **명시된 한계**: "does not explicitly solve the pressure-dependent mechanical deformation of sulfide SE particles".
- **3D 구조 생성 (Fig. S3 · S5 · S6)**: Note 4 는 2D 만 서술한다. 3D 모형의 생성법은 **원문에 없음** [미확인].

### 4g. 전기화학 모형 (SI Note 3 · SI p.17–20)
- **도구 · 영역**: COMSOL Multiphysics, 2D. 판본은 [미확인]. 영역은 음극 · SE 분리막 · 양극 집전체 · 복합 양극 (CAM · SE · void) 이다.
- **형상**: SEM 분할 지도를 사내 Python 으로 형상화했다. 두께 방향 거울 대칭으로 늘린 뒤 로딩에 맞게 잘랐다.
- **물리**
  - 단일 이온 전도 · SE 농도 구배 무시 · 옴 법칙 (Eq. 11–14).
  - SE 영역은 LPSCl\|C65 혼합 전도 영역으로 둔다. 탄소는 따로 분해하지 않았다.
  - Butler–Volmer (Eq. 15) · η = φ_CAM − φ_SE − E_eq (Eq. 16) · Fick (Eq. 18) · 상수 확산계수.
- **경계 조건**: 양극 집전체에 정전류, 음극 외곽 접지, 나머지는 절연.
- **과전압 분해**: 전자 (Eq. 19–20) · 이온 (Eq. 21) · 분리막 (Eq. 22) · 전하 이동 (Eq. 23–24, In–Li 0.62 V) · 확산 (Eq. 25) 으로 나눈다. 합 (Eq. 26) 이 단자 과전압 (Eq. 27) 과 맞는다고 원문은 쓴다.

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 동기 — 이론 에너지 밀도 (`Fig. 1a` · `Table S4` · Note S1 · p.2)
- **관측 [인쇄 Fig. 1a]**: 무게 에너지 599 · 630 · 662 · 693 · 725 Wh kg⁻¹, 부피 에너지 2,062 · 2,278 · 2,516 · 2,780 · 3,075 Wh L⁻¹ (76:24 → 92:8).
- **가정**: 완전 치밀, AM 210 mAh g⁻¹ 완전 이용, 평균 3.75 V, ρ_AM 4.8 · ρ_SE 1.82. "The electrode is assumed to be fully dense with no void volume." (SI p.13).
- **검산 [카드 산술]**: 복합 밀도 3.446 → 4.244, 부피 용량 550.0 · 820.0 mAh cm⁻³ 를 재현했다.
- **표의 문제**: Table S4 의 "Current density (mAh cm⁻²)" 열 (8.4 · 8.6 · 9.3 · 9.7 · 10.2) 은 이름 · 단위가 맞지 않는다. 값은 52.7 mg cm⁻² 로딩의 면적 용량과 맞고, 80 wt% 칸만 어긋난다 (§14 ④).

### 5.2 진단 틀 (`Fig. 1b–g` · p.2)
- **Fig. 1b [쪽그림 · 도식]**: 84:16 은 SE 이온 경로 (파랑 선) 가 연속이다. 92:8 은 ✗ 표시로 끊긴다 — "High tortuosity · Heterogeneous reaction".
- **Fig. 1c–e [쪽그림]**: 92 wt% 단면 SEM (5 μm 눈금) → 분할 (AM 회색 · SE 노랑 · void 빨강) → 상별 분리 + 'SE (ideal)' (기공을 SE 로 바꾼 것).
- **Fig. 1f [판독 · 크롭]**: **눈금 숫자가 없는 개념 그림**이다. 정량 판독값은 없다.
  - 'Actual (w/ void)' 지도는 아래 (SE 쪽) 1–2 줄을 빼면 거의 모든 입자가 C_CAM/C_max ≈ 1 (진빨강) 이다.
  - 'Ideal' 지도는 입자 속은 빨강, 가장자리는 노랑–초록이다. 작은 입자는 초록이다.
  - 전압 곡선: 회색 (w/ void) 충전선은 x 범위의 약 1/4 에서 상한에 닿고, 방전선은 약 1/3 에서 끝난다. 파랑 (w/o void) 은 약 95 % 까지 간다.
- **Fig. 1g [쪽그림 · 도식]**: 축 숫자 없이 bimodal (초록) · trimodal (회색) · ideal (주황) 점과 두 임계선을 그렸다. Fig. 4g 에서는 ideal 이 파랑, 우리 조합이 주황 별이라 색 약속이 다르다.
- **2D DEM 의 역할 (저자 명시)**: "The 2D DEM simulations were employed as a computationally efficient design-screening tool to compare the relative packing characteristics and SE-percolation tendencies across the design space, rather than to predict absolute 3D porosity or tortuosity values" (p.2).

### 5.3 AM 분율과 율 성능 (`Fig. 2a–c` · `Fig. S9` · `Fig. S10` · p.2–3)

**Fig. 2a [판독 · 크롭 · y 0–250 · 눈금 50 · ±5 mAh g⁻¹ · 채운 점 = 방전]**

| 구간 | 76 wt% | 84 wt% | 92 wt% |
|---|---|---|---|
| 0.1 C | ≈228 | ≈228 | ≈228 (첫 충전 열린 점 ≈238) |
| 0.5 C | ≈215 | ≈218 | ≈195 |
| 1 C | ≈207 | ≈211 | ≈150 → 138 (5 사이클 동안 감소) |
| 3 C | ≈188 | ≈193 | ≈50 |
| 5 C | ≈177 | ≈170 | ≈25 → 22 |
| 0.5 C 복귀 | ≈212 | ≈218 | ≈183 → ≈125 |

- **교차점**: 5 C 에서 76 > 84 로 순위가 바뀐다.
- **92 wt% 의 복귀 구간 [판독 ±8]**: 5 사이클 동안 ≈183 → ≈125 로 계속 떨어진다. 고율 뒤 비가역 손상으로 보이나 **본문은 이 점을 논하지 않는다.**

**Fig. 2b [판독 · 크롭 · 0.1 C · 22.6 mg cm⁻² · 1 C = 210 mAh g⁻¹ 인쇄]**
- 세 곡선의 방전 끝 (≈1.9 V): 76 ≈226 · 84 ≈229 · 92 ≈228 mAh g⁻¹.
- 충전 시작은 모두 ≈2.9 V.
- 92 wt% 충전 곡선은 50–150 mAh g⁻¹ 에서 다른 둘보다 ≈0.05 V 높다. 방전은 150–200 mAh g⁻¹ 에서 ≈0.05 V 낮다 (±0.03 V).

**Fig. 2c [판독 · 크롭 왼쪽 + 쪽그림 · 3 C]**
- 92 wt% 충전은 ≈10–30 mAh g⁻¹ 안에 3.7 V 에 닿고 CV 로 이어진다. 방전은 ≈45 mAh g⁻¹ (±5) 에서 1.9 V 다.
- 76 / 84 방전 끝은 ≈190 / ≈197 [판독·쪽그림].
- 원문: "the overpotential of the 92 wt% AM electrode increased substantially and the electrode delivered negligible capacity" (p.2).

**Fig. S9 [판독·쪽그림 · 2 번째 사이클 방전 · ±5]**

| C-rate | 76 | 84 | 92 |
|---|---|---|---|
| 0.5 C | ≈214 | ≈220 | ≈195 |
| 1 C | ≈205 | ≈211 | ≈150 |
| 5 C | ≈178 | ≈172 | ≈25 |

**Fig. S10 [판독·쪽그림 · 37.7 mg cm⁻² · CC 만]**
- 1 C: 76 ≈182 · 84 ≈168. 2 C: 76 ≈150 · 84 ≈120 (±5).
- 본문은 "the reversible capacities of the 76 wt% AM electrode were higher than those of the 84 wt% AM electrode at 1 C and 2 C" 라고 쓴다 (p.3).

**저자 해석**: 0.1 C 를 "pseudo-thermodynamic condition" 으로 보고, 92 wt% 의 3 C 손실은 "severe kinetic limitations" 라고 해석한다 (p.2).

**[카드 산술] 같은 C-rate 의 부담 차이**: 같은 C-rate 라도 92 wt% 는 면적 전류가 76 wt% 의 4.4/3.6 = 1.22 배이고, AM 면적 로딩도 20.8 vs 17.2 mg cm⁻² 다. AM 분율 효과와 면적 부하 효과가 섞인다 (§10 ⑥).

### 5.4 디지털 트윈 — 미세구조 지표 (`Fig. 2d–i` · `Fig. S11–S13` · `Table S6–S9` · p.3)

**Fig. 2d–f [판독 · 크롭 · 10 μm 눈금]**
- 76 wt%: 노란 SE 기질이 연속이고 빨간 void 는 0.2–1 μm 점들이다.
- 84 wt%: AM 사이 목에 빨간 덩어리 (≈1–2 μm) 가 늘어난다.
- 92 wt% (f · 크롭은 SEM 만, 트윈은 쪽그림): AM 이 맞닿고 SE 는 조각나며 빨간 void 가 목에 모인다.
- 원문: "the fraction of voids progressively rises as the AM fraction increases by increasingly accumulating between neighbouring AM particles—a phenomenon known as interparticle necking." (p.3).

**Fig. 2g [인쇄 = Table S8 · 크롭에서 막대 · 오차 막대 확인]**
- 상분율은 §3b 표에 있다.
- 고체 기준으로 정규화한 AM 분율은 52.6 / 65.3 / 82.1 / 80.3 % 다. 공칭 54.6 / 66.6 / 81.3 / 81.3 vol% 와 ±2 %p 안에서 맞는다 [카드 산술]. 분할이 조성을 잘 되찾는다.
- Table S6 은 같은 상분율을 밀도 (4.8/1.82) 로 wt% 로 되돌린다: 74.6/25.4 · 83.2/16.8 · 92.4/7.6 · 91.3/8.7 [인쇄]. 검산 74×4.8 / (74×4.8 + 16×1.82) = 92.4 % [카드 산술].

**Fig. 2h AM coverage [인쇄 · 10 % 구간 · 합 100.0 확인]**

| 조성 | 구간 분포 (0–10 → 90–100 %) | 평균 [카드 산술] |
|---|---|---|
| 76 | 0.4 (0–10) · 0.2 · 0.7 · 1.8 · 6.1 · 21.2 · **69.6** (90–100) | ≈90 % |
| 84 | 0.9 · 0.2 · 0.8 · 0.7 · 1.6 · 5.1 · 8.2 · 28.9 · **53.6** | ≈87 % |
| 92 | **8.3** (0–10) · 1.0 · 1.1 · 1.4 · 2.7 · 4.7 · 8.8 · 19.1 · 22.5 · **30.4** | ≈73 % |

- 92 wt% 입자의 8.3 % 는 둘레의 90 % 이상이 void 와 닿는다 (거의 고립).
- 원문: "the active material becomes less accessible to ions at higher loadings" (p.3).

**Fig. 2i SE 절편 [인쇄 · 1 μm 구간]**

| 조성 | 구간 분포 | 평균 [카드 산술 · 구간 중앙값] |
|---|---|---|
| 76 | 61.6 · 23.4 · 8.6 · 3.6 (합 97.2 · 나머지 ≈2.8 % 는 > 4 μm 미표기) | ≈1.1 μm |
| 84 | 76.7 · 17.0 · 4.6 · 1.2 | — |
| 92 | **91.2** · 7.3 · 1.3 · 0.2 | ≈0.6 μm |

- 원문: "The shortened SE intercept length indicates fragmentation of the SE matrix and the loss of continuous ionic percolation pathways." (p.3).

**Fig. S13 void 절편 [인쇄 · 0.5 μm 구간]**: 76: 94.1 · 5.6 · 0.2 / 84: 79.6 · 17.5 · 2.4 · 0.4 / 92: 73.3 · 19.4 · 5.2 · 1.5 · 0.4 · 0.1. 큰 void 가 늘어난다.

**Table S9 [인쇄]**
- 분석 입자 수: 1,108 / 1,147 / 1,551 / 766. SE 절편 수: 108,371 / 117,693 / 142,057 / 34,775. void 절편 수: 55,442 / 62,201 / 76,564 / 19,165.
- [카드 산술] 영역당 SE 절편은 삼봉이 3,478 개, 92 AM-4 가 10,147 개로 2.9 배 차이다. 영역 배율 · 격자 간격이 같았는지 [미확인] 이다.

**Fig. S11 [쪽그림]**: 세 배율 (10 · 10 · 5 μm 눈금) 의 단면이다. 92 wt% 에서 검은 틈이 뚜렷하다.

**Fig. S12 [쪽그림]**: 수동 ↔ AI 분할이 정성적으로 비슷하다. 수치 비교는 Table S7 에 있다.

**탄소 주석 (저자)**: "introducing conductive carbon inevitably reduces the already limited SE fraction, potentially compromising SE percolation and accelerating oxidative decomposition of the sulfide SE." (p.4). 그래서 92 wt% 에는 탄소가 없다.

### 5.5 Tortuosity · 유효 이온 전도도 (`Fig. 3a,b` · `Fig. S3–S6` · `Fig. S14` · p.2, 4)

**Fig. 3b [인쇄 = Table S8]**
- 원문: "The tortuosity of the actual electrodes increased markedly with increasing AM fractions, from 2.6 at 76 wt% to 19 at 92 wt%, whereas that of the ideal electrodes was consistently lower and reached 4.2 even at 92 wt% AM." (p.4).
- 92 wt% 의 실제/이상 비는 19.0/4.2 = 4.5 배다. 76 wt% 에서는 1.24 배 [카드 산술].

**Fig. S3 [판독 · 크롭]**
- a–c: 3D 모형 입방체. AM 은 진회색 **완전 구**, SE 는 연노랑이다.
- d–f: 가상 단면 3 장씩, 5 μm 눈금. 한 장의 폭은 ≈25 μm (±3 · 눈금막대 ≈ 폭의 1/5) 다.
  - d (76): SE 가 연속 기질이다.
  - e (84): SE 가 1 μm 원판 덩어리로 AM 사이를 잇는다.
  - f (92): SE 가 1–4 개짜리 원판 무리로 흩어지고, 검은 void 가 AM 접점에 생긴다.
- g–i: 실제 SEM.
- **3D 모형의 생성법은 원문 어디에도 없다** [미확인].

**Fig. S4 [판독 · 크롭 · 좌 2D · 우 3D · 눈금 5 · ±0.2 (작은 값) / ±0.5 (92)]**

| 조성 | 2D (= Table S8 [인쇄]) | 3D [판독] | 3D/2D [카드 산술] |
|---|---|---|---|
| 76 | 2.6 | ≈1.4 | 0.54 |
| 84 | 4.2 | ≈1.85 | 0.44 |
| 92 | 19.0 | ≈13.0 | 0.68 |

- 92/76 비는 2D 7.3 배, 3D ≈9.3 배다. 3D 가 절대값은 낮지만 **92 wt% 급등은 3D 에서 더 가파르다.**
- 크롭 왼쪽 아래의 'z' 글자는 SI p.25 쪽 그림에도 보인다. 원문 조판 잔여로 보이며 의미는 없다.

**Fig. S5 [판독 · 크롭 · 전위 색 눈금 0.00–3.00 V 인쇄]**
- 인가 전위차는 본문에 숫자가 없다. 색 눈금 끝값으로 보아 3 V 로 추정한다.
- a (76): 윗면 진파랑 (0 V) → 아랫면 빨강 (3 V) 으로 층층이 매끈한 기울기다.
- b (84): 같은 기울기다. 아랫면 빨강 영역은 좁아지고 측면 SE 가 노랑–초록 반점으로 보인다.
- c (92): 면 대부분이 AM (회색) 이다. SE 는 군데군데 청록 (≈0.6 V) · 초록 (≈1.5 V) · 연두 무리로 끊겨 보이고, 아래 오른쪽 모서리에만 빨강이 있다. 연속 기울기가 보이지 않는다.

**Fig. S6 · S14 [판독·쪽그림 · y 0–0.25 / 0–0.20 · ±0.003–0.005]**

| 조성 | 실측 σ_eff | 3D 모형 σ_eff | 모형/실측 [카드 산술] |
|---|---|---|---|
| 76 | ≈0.147 | ≈0.18 | 1.2 |
| 84 | ≈0.034 | ≈0.07 | **2.1** |
| 92 | ≈0.007 | ≈0.004 | 0.6 |

- 단위 mS cm⁻¹ · 30 °C 다.
- Fig. S14a: 200 μA 에서 전압 ≈0.05 / 0.13 / 0.40 V.
- 원문: "The digital-twin analysis was validated by comparing effective ionic conductivities calculated from the 3D structures with those measured experimentally" (p.2). 그러나 84 wt% 에서 2 배 차이가 난다 (§10 ④).

**[카드 산술] 실측에서 거꾸로 낸 수송 τ**: τ_exp = ε_SE·σ_SE/σ_eff, σ_SE = 2.0 mS cm⁻¹ (Fig. S8 · 30 °C), ε 는 Table S8 SE 면적.
- 결과: 76 ≈ 6.1 · 84 ≈ 18.7 · 92 ≈ 47 (36–65).
- 2D 영상 τ 의 2.3–4.5 배다. 1 μm SE 사이의 입계 · 접촉 저항, 탄소 포함 (76 · 84), 면적→부피 근사가 모두 들어간 값이다. 원문은 이 산술을 하지 않는다.

### 5.6 전기화학 모형 · 과전압 분해 (`Fig. 3c–j` · `Fig. S15–S31` · p.4–6)

**모형 충실도 (`Fig. S15`) [판독·쪽그림 · CC 충전 구간 · ±10 mAh g⁻¹]**
- 76 · 84 wt% 는 모든 율에서 시뮬 (점선) 과 실험 (실선) 이 10 이내로 겹친다.
- 92 wt%:
  - 0.1 C: 실험 ≈238 · 시뮬 ≈225.
  - 0.5 C: 실험 ≈155 · 시뮬 ≈150.
  - **1 C: 실험 ≈72 · 시뮬 ≈110.** 시뮬이 CC 용량을 ≈50 % 과대 추정한다.
  - 3 · 5 C: 둘 다 < 30.
- 저자는 "close agreement" 라고 쓴다 (p.4).

**Fig. 3c (84 wt%) [판독·쪽그림 · CC 충전 끝 용량 · ±10]**
- 실제: 5 C ≈130 · 3 C ≈160 · 1 C ≈200 · 0.5 C ≈210 · 0.1 C ≈220.
- 이상: 거의 같다.
- 원문: "the polarization of the actual and ideal morphologies overlaps across the entire range of rates from 0.1 C to 5 C" (p.4).
- **Fig. S28 (76 wt%)**: 5 C ≈140 · 3 C ≈175 · 1 C ≈210, 실제 = 이상.

**Fig. 3d (92 wt%) [판독·쪽그림 · ±10]**

| C-rate | 실제 (w/ void) | 이상 (w/o void) |
|---|---|---|
| 5 C | ≈8 | ≈115–135 |
| 3 C | ≈20 | ≈155–175 |
| 1 C | ≈118 | ≈200 |
| 0.5 C | ≈150 | ≈210 |
| 0.1 C | ≈205 | ≈215–222 |

**Fig. 3e–g [쪽그림 · C_CAM/C_max 0–1]**
- 76 · 84 wt%: 실제 · 이상 모두 입자 대부분이 청록–초록 (≈0.3–0.5) 이다.
- **92 wt% 실제**: Al 쪽 2/3 이상이 진빨강 (≈1 · 탈리튬 안 됨) 이고 SE 쪽 아래만 노랑–초록이다. 이상은 고르게 초록–노랑이다.

**Fig. S29 [판독·쪽그림 · 두께 방향 5 조각 · ±0.03]**
- 조각 번호의 방향은 원문에 정의가 없다 [미확인]. Fig. 3g 와 맞추면 1 = Al 쪽, 5 = SE 쪽으로 읽힌다.
- 76 · 84: 모든 율에서 평탄하고 실제 = 이상이다. 3 C ≈0.37–0.39, 5 C ≈0.50–0.54.
- 92 실제:
  - 0.5 C: 0.65 → 0.56 → 0.36 → 0.35 → 0.22.
  - 1 C: 0.77 → 0.69 → 0.50 → 0.48 → 0.29.
  - 3 C: 0.97 → 0.94 → 0.88 → 0.84 → 0.64.
  - 5 C: 0.99 → 0.99 → 0.98 → 0.96 → 0.88.
- 92 이상: 1 C 0.31 → 0.22 · 3 C 0.59 → 0.41 · 5 C 0.77 → 0.58.

**Fig. 3h,i [판독·쪽그림 · 3 C 충전 · 92 wt% · ±0.03 V]**
- h (실제): x 0–≈33 mAh g⁻¹. 전체 과전압 ≈0.60 → 최소 ≈0.50 (x≈3) → ≈0.73 (끝). 그중 cathode ionic (주황) 이 ≈0.28 → ≈0.50 으로 커진다.
- i (이상): x 0–≈135. 전체 ≈0.45 → 최소 ≈0.33 → ≈0.42. cathode ionic 은 ≈0.08–0.10 으로 평탄하다.

**Fig. 3j [인쇄 · 원 그래프]**
- 실제 0.62 V: cathode ionic 67.9 % · separator ionic 17.5 % · 나머지 3.0 · 6.6 · 5.1 %.
- 이상 0.35 V: separator ionic 30.7 % · cathode diffusion 24.0 % · cathode ionic 22.2 % · 나머지 11.2 · 8.9 · 2.9 %.
- 대응 근거: 67.9 · 22.2 는 본문 인쇄다. 17.5 · 30.7 (보라) 와 24.0 (하늘) 의 대응은 색 판독이다. 3.0 · 6.6 · 5.1 · 11.2 · 8.9 · 2.9 를 전하 이동 · 확산에 어떻게 대응시키는지는 색 판독 불확실 [판독·쪽그림] 이다.
- **[카드 산술] 절대값**
  - 분리막 이온: 0.175 × 0.62 = **0.109 V** vs 0.307 × 0.35 = **0.107 V**. 두 경우가 같다 (분리막은 같으므로 정합).
  - 양극 이온: 0.421 → 0.078 V.
  - 확산: 0.032 → 0.084 V. 이상 쪽이 더 깊게 충전되기 때문이다.
- 주의: 실제는 0–33, 이상은 0–135 mAh g⁻¹ 구간의 평균으로 읽힌다. 평균 구간이 다르다.
- 원문: "For the actual electrode, the dominant contributor is the overpotential related to cathode ionic transport (67.9%), whereas this contribution is substantially suppressed to 22.2% in the ideal case." (p.6).

**민감도 (`Fig. S18–S27`) [판독·쪽그림]**
- **전자 전도도 1–50 mS cm⁻¹ (Fig. S18–S21)**: 전압 곡선과 분해가 거의 변하지 않는다. 92 wt% 의 전체 과전압은 ≈0.55 → 0.73 V 다.
  - 원문: "revealed negligible changes in the simulated voltage profiles (Supplementary Fig. 18), further confirming that the electrode polarization is governed primarily by ionic transport through the SE network" (p.6).
- **교환 전류 1–3 A m⁻² (Fig. S22–S24)**: 76 · 84 는 전체 ≈0.22–0.30 V 다. 92 의 3 C 충전 끝 용량은 ≈31 (1 A m⁻²) → ≈36 (3 A m⁻²) mAh g⁻¹ 로 움직인다.
- **D_AM 2.5–4.5 × 10⁻¹⁵ m² s⁻¹ (Fig. S25–S27)**: 92 wt% 실제의 3 C 충전 끝 용량이 ≈27 → ≈32 → ≈34 (기준) → ≈41 → ≈42 mAh g⁻¹ 로 움직인다 (x축 끝 판독 · ±2). D 가 ±29 % 변할 때 용량이 약 −20 / +23 % 변한다. 저자는 이 움직임을 논하지 않는다 (§10 ⑤).

**76 · 84 의 분해 (Fig. S30, S31)**: 실제 = 이상, 전체 ≈0.22–0.30 V. 분리막 이온 (보라 ≈0.08–0.10) 과 양극 확산 (하늘 ≈0.05–0.12) 이 주이고, 양극 이온은 ≈0.02 다.

**결론 문장 (저자)**: "A direct comparison of the overpotential components (Fig. 3j) confirms void-induced loss of the SE percolation, rather than the intrinsic reaction kinetics, to be the primary limiting factor at ultrahigh AM fractions." (p.6).

### 5.7 DEM 역설계 (`Fig. 4` · `Fig. S32–S34` · `Table S11` · p.6)

**Fig. 4a,b [쪽그림 · 도식]**
- 이봉 (작은 AM + SE): 빨간 점선 원이 'Wedging effect', 노란 점선 사각이 'Wall effect' 다. 누르면 "High tortuosity and low packing density", 경로에 ✗ 가 붙는다.
- 삼봉: 하늘 점선 원 'Loosening effect' (큰 AM 사이 작은 AM). 누르면 "Low tortuosity and high packing density" 가 된다. Al 집전체 → SE 층 방향이 표시돼 있다.
- 원문: "In bimodal systems with an AM comprising single-sized (small) particles and fine SE particles, dense packing is intrinsically prevented by wall and wedging effects (Fig. 4a)." (p.6) · "promotes 'neck opening' between large neighbouring AM particles, suppresses neck-blocking void formation during pressing and facilitates more uniform particle rearrangement across the electrode" (p.6).
- **이 세 효과는 정의 · 계수 · 측정 없이 도식뿐이다.** 원문의 'loosening' 이 인용한 ref 22 · 31 의 정의와 같은 뜻인지 [미확인] 이다.

**Fig. 4c [판독 · 크롭 · y 87–92 · 눈금 1 % · ±0.1 % · 색 = 큰 AM 크기]**

| 작은 AM | 범위 | 비고 |
|---|---|---|
| 4 μm | 87.1–91.0 | 파랑 (큰 4–5 μm) 87.1–88.1 · 주황 (큰 9–10) 90–91.0 |
| 5 μm | 88.1–91.0 | |
| 6 μm | 89.1–91.1 | |
| 7 μm | 89.6–91.3 | |
| 8 μm | 90.1–91.3 | |
| 9 μm | 90.7–91.0 | |

- 최대는 ≈91.3 % (작은 7–8 μm).
- **추세: 두 크기 모두 커질수록 충전 밀도가 오른다.**
- 원문의 "a secondary AM particle population with a size similar to that of the primary AM population would lower the achievable packing density" 는 작은 크기끼리 (4–6 μm) 조합에서만 보인다. 큰 10 + 작은 9 처럼 비슷한 큰 크기는 ≈91 % 로 높다.

**Fig. 4d [판독 · 크롭 · y 5–30 · 눈금 5 · ±0.5 · 색 = 작은 AM 크기]**
- 큰 8 μm: 주황 (작은 4–6) 군집 6.6–12.5 · 연하늘 (작은 7) 15.2 · 살구 20.0.
- 큰 9 μm: 6.2–12.5 · 연하늘 14–18 · 22.5 (최대).
- 큰 10 μm: 6.7–12 · 파랑 (작은 8–9) 13–20.4.
- 최소 ≈6.2 (큰 9). 크기가 비슷한 (파랑 · 연하늘) 조합일수록 τ 가 높다.

**Fig. 4e [판독 · 크롭 · 작은 4 μm 분율 10–90 % · ±0.1 %]**

| 큰 AM | 10 % | 20 % | 30 % | 40 % | 90 % |
|---|---|---|---|---|---|
| 10 μm | 90.95 | 90.68 | 90.25 | **89.85** | 87.3 |
| 9 μm | 90.7 | 90.45 | **90.05** | 89.45 | 87.45 |
| 8 μm | 90.15 | 90.0 | 89.65 | — | 87.6 |
| 7 μm | 89.4 | — | — | — | — |
| 6 μm | 88.7 | — | — | — | — |
| 5 μm | ≈87.9 (평탄) | | | | 87.1 |

- 모든 계열이 **분율이 늘수록 단조 감소**하고, 90 % 에서 ≈87.1–87.6 (≈단일 4 μm) 으로 모인다.
- **내부 극대 (Furnas 형 최적 혼합) 는 10–90 % 범위에 없다.**
- "> 90 % once the fraction of small AM particles is less than 40%" 는 큰 9–10 μm 에서만 성립한다. 채택점 (9 μm, 30 %) 은 ≈90.05 로 기준선 위에 걸쳐 있다.

**Fig. 4f [판독 · 크롭 · y 5–25 · ±0.5 · 색 = 작은 AM 분율 90→10 %]**
- D_L/D_S < 1.75 구간 (1.11–1.67): 10.0–22.5. 최대 22.5 는 1.29 (9/7) 의 10 % 점이다.
- D_L/D_S > 1.75 구간:
  - 1.8: ≈9.3 / 10.8 / 11.3.
  - 2.0: ≈8.3 / 10.2 / 10.5 / 10.9 / 12.2.
  - 2.25: 30 % ≈8.6 · 20 % ≈10.7 · 10 % ≈11.6.
  - 2.5: 30 % ≈8.6 · 20 % ≈10.0 · 10 % ≈10.8.
- 1.75 위에서 **τ < 10 을 만족하는 점은 모두 30 % (연주황) 계열**이다. 10 · 20 % 는 10.0–12.2 다.
- 1.75 와 1.8 사이에는 표본이 없다. 7/4 = 1.75 점은 보이지 않는다.
- 원문은 "When the size ratio … is above 1.75, the tortuosity is exceptionally low because of the maximized loosening effect." 라고 쓴다 (p.6). 그러나 1.75 위의 값 범위 (8.3–12.2) 는 아래 범위 (10–22.5) 의 아래쪽과 겹친다.

**Fig. 4g [판독 · 크롭 · x 87–92 · y 0–25 · ±0.05 % · ±0.5]**
- 회색 (큰–작은–SE) 구름: (87.1, 6.8) 에서 (91.3, 11–22.5) 로 오른쪽 위로 퍼진다. 90 % 를 넘으면 τ 가 10–22 로 흩어진다.
- 초록 (단일 크기 AM–SE) 7 점: §3a 표 D. **충전 밀도와 τ 가 함께 오르는 교환 관계 (trade-off) 다.**
- 파랑 'Ideal' 3 점: ≈(90.07, 9.2) · (90.25, 8.7) · (90.35, 8.3).
- 주황 별 '우리 조합': ≈(90.0, 9.3).
- 기준선은 90 % · 10, 글자 "D_Large/D_Small > 1.75 · 20% < Small AM < 40%" [인쇄].
- [카드 산술 · 판독] 같은 충전 밀도 ≈90 % 에서 단일 크기 점은 τ ≈12, 삼봉 별은 ≈9.3 이다. **2D DEM 안에서 삼봉의 이득은 τ 약 20–25 % 감소다.**

**Fig. S32 [쪽그림]**
- a (AM-4 & SE-1) · b (AM-9 & AM-4 & SE-1) 의 대표 충전이다. 회색 AM 원판 · 노란 SE 원판 · 빨간 void 가 a 에서 더 흩어져 보인다.
- 눈금막대가 없다. 한 변에 AM 원판이 ≈15–17 개 (4 μm 라면 ≈70–80 μm 상당) 들어 있다. 200 μm 영역의 일부를 보인 것인지 [미확인] 이다.

**Fig. S33 [판독·쪽그림 · 10 회 평균 · 오차 막대 = SD]**
- 우리 조합 ≈(90.03, 9.3). 파랑 ≈(90.23, 9.6) · (90.25, 9.3) · (90.47, 9.5).
- 단일 크기 7 점은 §3a. 오차는 가로 ≈±0.1 % · 세로 ≈±1.
- 원문은 이것으로 "robustness and reproducibility of the trimodal design" 을 말한다.

**Fig. S34 [판독·쪽그림]**
- (a) 90 wt%
  - 단일 크기: (87.3, 6.2) · (88.4, 6.8) · (89.25, 7.4) · (90.05, 9.5) · (90.5, 11.0) · (91.3, 13.5) · (91.55, 15.0).
  - ideal: (90.3, 7.2) · (90.4, 8.4) · (90.65, 8.5). 별 (90.15, 7.3).
- (c) 94 wt%
  - AM-4 (86.3, 7.6) · AM-5 (87.15, 10.5) · AM-6 (88.0, 13.3) · AM-7 (88.8, 15.7).
  - ideal (89.3, 12.6) · (89.5, 11.3) · (89.6, 10.3). 별 **(89.2, 11.3)**.
- **94 wt% 에서는 어떤 조합도 > 90 % · < 10 을 동시에 만족하지 않는다.**
- (b,d) 충전 그림: 회색 AM · 주황 SE · 분홍 void. 눈금이 없다.

**Table S11 [인쇄]**: SE 밀도를 3.0 → 1.4 g cm⁻³ 로 바꿔 SE 부피를 12.21 → 22.97 vol% 로 늘리면, 충전 밀도가 88.83 → 88.86 → 89.10 → 89.46 → 89.60 → 89.80 → 90.04 → 90.23 → 90.30 % 로 단조 증가한다.

**채택**: "we selected a trimodal system comprising large AM particles (9 μm, 70%) for combination with smaller AM particles (4 μm, 30%) and fine SE particles (1 μm)" (p.6).

### 5.8 삼봉 실증 — 미세구조 · 율 (`Fig. 5a–c` · `Fig. S35–S47` · p.6)

**Fig. 5a [인쇄 = Table S8 + 본문 · 쪽그림으로 막대 확인]**
- τ (실제/이상): AM-4 19.0/4.2 → 삼봉 8.5/6.0.
- 밀도: 3.38 → 3.49 g cm⁻³ (오른쪽 축 3.3–3.6 · 밀도 오차 막대 없음).
- **삼봉의 이상 τ 6.0 은 AM-4 의 이상 τ 4.2 보다 크다.** 기공이 없을 때의 SE 형상은 오히려 AM-4 가 덜 구불구불하다. 삼봉의 이득은 void 감소 (9.4 → 5.4 %) 에서 온다 (§6).

**Fig. S36 [쪽그림]**: 70:30 단면과 트윈 (10 μm 눈금). void (분홍) 가 Fig. 2f 보다 적다.

**Fig. S37 [쪽그림 · 50 μm 눈금]**: XRM 3D 재구성과 기공 분포다. 삼봉의 청록 점이 더 성글다. **다공도 수치는 없다.**

**Fig. S43 [인쇄 · 쪽그림]**
- a: 상분율은 Table S8. 범례가 'AM-9 & AM-9' 로 오기돼 있다.
- b coverage 삼봉: 3.7 · 1.2 · 2.5 · 3.9 · 6.3 · 11.6 · 16.4 · 15.9 · 12.1 · 26.4. 평균은 ≈70 % [카드 산술] 로 AM-4 의 ≈73 % 보다 낮다. 0–10 % 구간만 8.3 → 3.7 로 준다.
- c SE 절편 삼봉: 81.1 · 13.6 · 3.7 · 1.1 · 0.4.
- d void 절편 삼봉: 84.2 · 12.4 · 2.5 · 0.6 · 0.2.
- 본문은 coverage 평균이 오르지 않았다는 점을 다루지 않는다.

**Fig. 5b [판독·쪽그림 · 60 °C · 37.7 mg cm⁻² · ±5]**

| 구간 | AM-4 bimodal | 삼봉 |
|---|---|---|
| 0.1 C | ≈232 | ≈222 |
| 0.3 C | ≈222 | ≈215 |
| 0.5 C | ≈200 | ≈205 |
| 1.0 C | **≈125 → 118** | **≈195** (= 195.2 [인쇄]) |
| 1.5 C | **≈70 → 68** | **≈187** (= 187.2 [인쇄]) |
| 0.5 C 복귀 | ≈193 | ≈200 |

**Fig. 5c [판독·쪽그림]**
- 0.1 C 방전 끝: AM-4 ≈235 · 삼봉 ≈220.
- 1.5 C 방전 끝: AM-4 ≈70 · 삼봉 ≈187.
- 1.5 C 충전: AM-4 는 ≈25 에서 3.7 V 에 닿고 CV 로 ≈100 까지 간다. 삼봉은 ≈140 에서 닿고 CV 로 ≈185 까지 간다.
- 그림 안 글자 "10.95 mA cm⁻² (1.5 C)" [인쇄].

**Fig. S39 (AM-9 bimodal 대조) [판독·쪽그림 · ±5]**

| C-rate | AM-4 | AM-9 | 삼봉 |
|---|---|---|---|
| 0.1 C | ≈235 | ≈210 | ≈222 |
| 0.3 C | ≈222 | ≈197 | ≈210 |
| 0.5 C | ≈205 | ≈185 | ≈205 |
| 1 C | ≈120 | ≈170 | ≈195 |
| 1.5 C | ≈68 | **≈158** | **≈187** |

- **0.3 C 이하에서는 AM-4 이봉이 삼봉보다 용량이 크다.** 삼봉은 1 C 이상에서만 이긴다.
- AM-9 이봉 대비 1.5 C 이득은 ≈18 % 다 [카드 산술 187/158].
- **AM-9 이봉의 τ · void · 밀도는 보고되지 않았다** [미확인].

**Fig. S38 (큰:작은 비) [판독·쪽그림 · 37.7 · ±5]**

| C-rate | 80:20 | 70:30 | 60:40 | 50:50 |
|---|---|---|---|---|
| 1.0 C | ≈184 | ≈193 | ≈184 | ≈193 |
| 1.5 C | ≈172 | **≈186** | ≈173 | ≈168 → 162 |

- 창 밖의 50:50 은 1 C 까지 70:30 과 같고, 1.5 C 에서만 떨어진다.

**Fig. S40, S41 (30 °C) [판독·쪽그림]**

| C-rate | AM-4 | 삼봉 |
|---|---|---|
| 0.1 C | ≈160 | ≈195 |
| 0.3 C | ≈65 | ≈178 |
| 0.5 C | ≈33 | ≈158 |
| 1 C | ≈15 | ≈83 → 78 |
| 1.5 C | ≈10 | **≈45** |

- 원문: "the high-rate performance of the trimodal electrode remained superior (even at 30 °C)" (p.6). 상대 우위는 맞지만 절대값은 낮다.

**Fig. S42 EIS [판독·쪽그림]**
- 초기: AM-4 는 ≈18 Ω 절편 뒤 ≈20–35 Ω 반원이 있다. 삼봉은 ≈17 Ω 절편에 반원이 거의 없다.
- 30 사이클 후: AM-4 는 호가 ≈300 Ω (꼭지 −Z″ ≈78 Ω at Z′ ≈200) 까지 간다. 삼봉은 ≈120 Ω (꼭지 ≈22) 까지다.
- 등가회로 R1–(R2‖CPE2)–(R3‖CPE3) 를 그렸으나 **맞춤값은 없다.**

**Fig. S44, S45 (1.5 C 농도) [판독·쪽그림 · ±0.03]**
- AM-4 지도는 거의 전부 빨강이다. 삼봉은 청록 바탕에 큰 입자 속만 빨강이다.
- 두께 단면 (조각 1 → 5)

| C-rate | AM-4 | 삼봉 |
|---|---|---|
| 0.1 C | 0.31 → 0.19 | ≈0.20 평탄 |
| 0.5 C | 0.84 → 0.29 | 0.32 → 0.25 |
| 1 C | 0.97 → 0.51 | 0.48 → 0.36 |
| 1.5 C | 0.99 → 0.68 | 0.61 → 0.45 |

**Fig. S46, S47 [판독·쪽그림]**
- S46: 삼봉은 시뮬 · 실험이 0.1–1.5 C 에서 겹친다.
- S47 (1.5 C): AM-4 는 x 0–≈22, 전체 ≈0.55 → 0.77 V, 주황 (양극 이온) ≈0.37 → 0.62 다. 삼봉은 x 0–≈130, 전체 ≈0.33 → 0.45, 양극 이온 ≈0.10 으로 평탄하고 확산 (하늘) 이 커진다.
- 원문: "the markedly reduced overpotential of the trimodal electrode could be attributed to enhanced cathode ionic conductivity" (p.6).

### 5.9 수명 · 저압 · 파우치 · XPS (`Fig. 5d–f` · `Fig. S48–S55` · p.6–8)

**Fig. 5d (Li–In · 52.7 · 3.06 mA cm⁻² = 0.3 C) [판독·쪽그림]**: ≈202 → ≈177 mAh g⁻¹ (100 사이클) 로 87.5 % [인쇄]. 오른쪽 축 면적 용량은 ≈9.8 → ≈8.6 mAh cm⁻² [카드 산술 52.7 × 0.92 × 0.177].

**Fig. S48 [판독·쪽그림]**: 1st 0.1 C ≈212 · 2nd ≈203 · 10th ≈202 · 50th ≈195 · 100th ≈177.

**Fig. 5e (LTO · 15.1 · 3 C) [판독·쪽그림 · 왼축 0–250 · ±5]**
- 형성 사이클 충전 ≈245 / 방전 ≈225.
- 3 C 방전 ≈155 (2번째 사이클) → ≈125 (2,000번째). CE ≈100 % (오른축 80–105).
- 0.805 × 155 = 125 로 정합한다 [카드 산술].
- 원문: "the trimodal cathode retains a remarkable 80.5% of its capacity even after 2,000 cycles with an areal capacity of 2.9 mAh cm−2" (p.7). **2.9 는 명목값이다** (§14 ③).

**Fig. S49 [판독·쪽그림]**: 1st 0.1 C ≈225 · 2nd 3 C ≈155 · 100th ≈153 · 500th ≈147 · 1000th ≈140.

**Fig. S50 [판독·쪽그림]**
- (a) 셀 3 개의 율 곡선이 ±5 안에서 겹친다.
- (b) 3 C 사이클 비교는 **250 사이클까지만** 있다. 셀 3 개 모두 ≈150–155 다.
- 원문은 "Two independently assembled cells" 라고 쓴다. Cell-1 이 본문 그림의 셀이고, 그 외 2 개다.

**Fig. S51, S52 (LTO · 37.7 · 1 C 7.3 mA cm⁻²) [판독·쪽그림]**
- S51: ≈175 → ≈152 (300 사이클) 로 86.6 % [인쇄]. 오른축 ≈6.1 → ≈5.3 mAh cm⁻².
- S52: 1st 0.1 C ≈208 · 2nd 1 C ≈177 · 50th ≈167 · 100th ≈165.

**Fig. 5f · Fig. S54 (Li–Si 보호 Li · 7 MPa · 2.2 mA cm⁻²) [판독·쪽그림]**
- 첫 방전 ≈213 → 0.3 C ≈203 (2nd) · 200 (10th) · 193 (50th). 창 2.5–4.3 V.
- 원문: "indicating that the optimized packing architecture effectively preserves the interfacial integrity and ion-transport continuity during repeated cycling" (p.7–8). **이 해석을 뒷받침하는 미세구조 측정은 없다.**

**Fig. S55 (파우치) [판독·쪽그림 · ±5]**
- 초기 점 ≈200 (열린) · ≈185 · ≈172 이 있고, 2–3번째 사이클 ≈157 → 100번째 ≈137 이다.
- 87.3 % 는 2번째 사이클 대비다. 첫 방전 185.0 대비로는 ≈74 % [카드 산술 137/185].
- CE 는 초기 ≈92–95 % 에서 ≈100 % 로 오른다.

**Fig. S53 XPS [쪽그림 · 정성]**
- S 2p: 초기 PS₄³⁻ + 약한 P₂Sₓ → 30 사이클 후 Li₂Sₙ · P₂Sₓ · Li₂S 성분 → 300 사이클 후 Li₂Sₙ 비중 증가.
- P 2p: 30 · 300 사이클에 phosphates · P₂Sₓ 성분.
- Ni 2p: Ni²⁺/Ni³⁺ 비 변화가 눈에 띄지 않는다.
- **성분 비율 수치는 없다.**
- 원문: "the argyrodite framework remained largely intact, as evidenced by the preserved PS4 3‒ species" (p.7).

### 5.10 벤치마크 · 에너지-출력 (`Fig. 5g` · `Table S1–S3` · `Table S12` · `Fig. S56` · p.8)

**Fig. 5g [인쇄 그림 안 글자 + Table S1]**
- This work: 212 · 202 · 195 mAh g⁻¹, 10.3 · 9.8 · 6.7 mAh cm⁻² (92 wt%).
- 색은 전류밀도 (0.2–4.0 mA cm⁻²), 원 반칠은 온도 구분이다.
- 10.3 은 0.1 C (1.02 mA cm⁻²) 값이다. 그러나 ≈3 mA cm⁻² 에서도 9.8 로, 문헌 최고 ref 35 의 7.1 (2.88 mA cm⁻²) 보다 높다 [인쇄 Table S1 대조].

**Table S12 · Fig. S56 [인쇄]**
- 92 wt% 삼봉의 0.1 C 무게 에너지는 785.1 Wh kg⁻¹ 로, Note S1 의 "이론" 724.5 를 넘는다 (§14 ⑱).
- 92 삼봉의 3 C · 5 C 행 (571.1 · 499.6 Wh kg⁻¹) 은 어느 로딩 · 온도의 시험에서 왔는지 원문에 없다 [미확인]. Fig. 5b · S38–S41 은 1.5 C 까지만 있다.
- 부피 에너지는 측정 밀도 2.77 / 3.05 / 3.49 g cm⁻³ 로 계산했고, Li–In 셀 평균 전압에 0.62 V 를 더했다 (Fig. S56 캡션).

---

## 6. 기전 종합 — 측정한 것 · 추론한 것 (관측 ↔ 저자 해석 · 인과 주장)

| # | 관측 (측정 · 계산 결과) | 저자 해석 · 인과 말 (원문 그대로) | 이 카드의 판정 |
|---|---|---|---|
| 1 | AM 76→92 wt% 에서 SEM void 5.4 → 9.4 % · SE 절편 단축 · coverage 0–10 % 입자 0.4 → 8.3 % (Table S8 · Fig. 2h,i) | "interparticle necking" (p.3) — void 가 이웃 AM 사이에 쌓인다 | 관측은 충실하다. 다만 void 분할 IoU 0.638 이 가장 약하다 (Table S7). |
| 2 | 2D τ 19.0 (w/ void) vs 4.2 (w/o void) at 92 wt% · 실측 σ_eff 21 배 감소 (76→92) | "The role of the void-induced loss of SE percolation in limiting ionic transport at high AM fractions is therefore critical." (p.4) | '기공 지움' 은 SE 를 void 자리에 채운 가상 실험이다. SE 부피 분율 자체가 늘어난 효과와 연결성 효과가 섞인다. |
| 3 | 3 C 과전압 중 cathode ionic 67.9 % (실제) vs 22.2 % (이상) · 전자 전도도 1–50 mS cm⁻¹ 무관 | "**confirms** void-induced loss of the SE percolation, rather than the intrinsic reaction kinetics, to be the primary limiting factor" (p.6) | 모형 안에서는 정합한다 (분리막 절대값 0.11 V 일치). 그러나 1 C 92 wt% 에서 시뮬이 CC 용량을 ≈50 % 과대 추정하고 (Fig. S15c), D_AM 민감도가 작지 않다 (Fig. S27). 'confirms' 는 모형 의존이다. |
| 4 | 2D DEM: 큰 9–10 + 작은 4 μm, 작은 분율 ≤ 30 % 에서 충전 밀도 ≥ 90 % · τ < 10 (Fig. 4) | "because of the **maximized loosening effect**" (p.6) | loosening 은 측정되지 않았다. DEM 은 void < 3 % 로 채워 '목 막힘 기공' 을 모형화하지 않는다. τ 값은 void 없는 기하의 τ 다. |
| 5 | 실험: 삼봉 void 5.4 % · τ 8.5 · 밀도 3.49 (vs 9.4 % · 19.0 · 3.38) · XRM '기공 적음' (수치 없음) | "This **supports the proposed explanation** that the introduction of a secondary AM population mitigates neck-blocking frustration" (p.6) | void 감소는 측정됐다. 그러나 '목 열림' 기전은 직접 보지 않았다. 이상 τ 는 삼봉 6.0 > AM-4 4.2 이므로 기하 자체의 이득은 없다. |
| 6 | 삼봉 1.5 C 과전압 감소 · 양극 이온 기여 감소 (Fig. S47) | "**could be attributed to** enhanced cathode ionic conductivity" (p.6) | 정합한다. 삼봉 셀의 실측 σ_eff 는 원문에 없다 (Fig. S14 는 76/84/92 AM-4 만). |
| 7 | Li–In · LTO · Li (7 MPa) · 파우치 (4 MPa) 모두 사이클 진행 | "the electrochemical advantages of the trimodal design **originate from** optimization of the intrinsic cathode microstructure, rather than from a specific anode configuration" (p.8) | 음극 바꾸기 대조는 삼봉만 했다. AM-4 이봉을 같은 음극들로 돌린 대조가 없어 '미세구조 기원' 을 분리하지 못한다. |
| 8 | XPS P₂Sₓ · Li₂Sₙ 증가 · PS₄³⁻ 유지 (정성) | "**indicating** solid electrolyte oxidation" · "framework remained largely intact" (p.7) | 정량이 없다. 이봉과의 비교도 없다. |

**한 줄 기전 (이 카드의 정리)**: 92 wt% 에서 1 μm SE 8 wt% 는 4 μm AM 의 틈을 다 채우지 못한다. 성형 (500 MPa) 뒤 AM 목에 기공이 남아 SE 망이 조각난다. 9 μm 입자를 섞으면 같은 SE 로도 기공이 줄어든다 (측정). 그 이유가 '목 열림' 이라는 것은 도식 · 2D DEM 으로 뒷받침한 가설이고 직접 관측은 아니다.

---

## 7. 우리 DFT · DEM 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| SE 물질 | Li6PS5Cl (POSCO-JK · D50 1.0 μm) · σ 2.0 / 5.4 mS cm⁻¹ (30 / 60 °C) [인쇄 Fig. S8] · 분리막 3 μm LPSCl 9 mS cm⁻¹ (60 °C) [인쇄 Table S10] | comp1 = Li₆PS₅Cl · D(600 K) 3.09 × 10⁻⁶ cm² s⁻¹ · Ea 0.253 eV (**MLIP-MD** UMA-s-1p1 · 단일 궤적) | 양이 다르고 (σ vs D) 온도도 다르다 (30/60 °C vs 600 K). **직접 비교 금지.** |
| Cl 함량 효과 (계 간 상대) | 화학양론 LPSCl 만 | modelc (Cl-rich) D 2.6 배 · Ea 0.224 eV | [카드 산술 · 가정: σ ∝ D 를 같은 T 로 옮김] 92 wt% AM-4 σ_eff 0.007 × 2.6 ≈ 0.018 mS cm⁻¹ 로, 84 wt% 의 0.034 에도 못 미친다. **이 영역에서는 미세구조 (τ ≈ 19–47) 가 SE 고유 전도의 2.6 배 차보다 크다.** |
| 산화 (축 ① 분해 onset) | Li–In 창 1.9–3.7 V = **≈2.52–4.32 V vs Li** [카드 산술 +0.62 V · SI Note 3] · 30 사이클 후 XPS P₂Sₓ · Li₂Sₙ (정성) | onset 2.256 V (S²⁻-limited · Li₃PS₄ + LiCl + S) · 다음 단계 2.385 V (P₂S₇ + S) | 운전 전위가 우리 onset 보다 높으니 SE 산화 산물이 나오는 것과 **정성적으로 모순이 없다.** XPS 의 'P₂Sₓ' 는 화학양론을 정하지 않으므로 우리 P₂S₇ 단계와 같은 상이라고 단정하지 않는다. 수치 대조가 아니다. |
| 기계 | SE 변형을 풀지 않음 · SE–CAM 90 % / SE–SE 98 % 겹침 규칙으로 대신 (SI p.22) | comp1 B₀ 26.23 GPa · E_VRH 22.06 GPa (relaxed-ion) | 우리 C_ij · B₀ 는 저자가 "would require coupling … with a mechanical model for sulfide SE deformation" 라 한 압력 분해 모형의 **탄성 입력 후보**다. 소성 · 입계 미끄럼은 별도다. |
| 전자 | LPSCl\|C65 (15:1) 복합 σ_e 2.67 mS cm⁻¹ (60 °C) · 92 wt% 는 탄소 없음 | gap 2.066 eV (PBE · wide-gap) | 비교 축 아님. SE 자체는 절연체 수준이므로 92 wt% 의 전자 경로는 NCM 에 의존한다. σ_CAM 은 원문에 없다. |
| DEM | 2D PBD 충전 + 기하 채움 (§0 ①) | **우리 DEM 값은 [D] 에 없음** | 메인 세션이 우리 DEM 원장과 §7c 표로 맞춘다. |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **① 전달 축 (이온 · 복합 수준)**: 이 논문의 τ 는 2D SEM 영상의 FD τ (Eq. 10 tortuosity factor) 다. 3D 모형 τ 는 그 0.44–0.68 배이고, 실측 σ_eff 에서 거꾸로 낸 τ 는 2.3–4.5 배다 [카드 산술]. **우리 DEM 의 수송 τ 와 대조할 때 셋 중 어느 τ 인지를 반드시 이름 붙인다.**
- **② 충전 축**: 이 논문의 'packing density' 는 2D 원판의 값 (87–92 %) 이고 정의도 모호하다 (§14 ⑭). 3D 구 충전 분율과 숫자로 비교하지 않는다. **추세만** 비교한다 (작은 분율 ↑ → 단조 감소 · SE 부피 ↑ → 단조 증가 · 단일 크기에서 크기 ↑ → 충전 ↑ · τ ↑).
- **③ 기공 축**: 실험 void 는 2D SEM 5.4–9.4 % 이고, 측정 밀도에서 낸 기공은 ≈18–20 % 다. 둘이 맞지 않는다. 우리 DEM 기공과 대조할 기준은 **둘 다 적는다.**

### 7c. 우리 DEM 과 같은 조성 · 크기비로 맞출 표 (메인 세션이 '우리' 열을 채운다)

| 비교 축 | 이 논문 조건 | 이 논문 값 | 우리 DEM 값 |
|---|---|---|---|
| 기공 ↔ AM 함량 (실험) | AM-4/SE-1 · 76/84/92 wt% · 500 MPa 성형 | SEM void 5.4 / 8.4 / 9.4 % · 밀도 기공 19.6 / 19.8 / 20.4 % [카드 산술] | [D] 에 없음 |
| 충전 ↔ AM 함량 (2D DEM) | 단일 4 μm + 1 μm SE · 90/92/94 wt% | 87.3 / 87.0 / 86.3 % [판독] | [D] 에 없음 |
| 충전 ↔ 미세 분율 (2D DEM) | 큰 10 + 작은 4 μm · 작은 분율 10–90 % | 90.95 → 87.3 % 단조 감소 (Furnas 형 극대 없음) | [D] 에 없음 |
| 충전 ↔ SE 부피 (2D DEM) | 9/4/1 μm · 70:30 · SE 12.2–23.0 vol% | 88.83 → 90.30 % | [D] 에 없음 |
| 크기비 AM/AM | 1.11–2.5 | τ < 10 은 ≥ 1.8 · 30 % 에서만 [판독 Fig. 4f] | [D] 에 없음 |
| 크기비 AM/SE | 4 · 9 (DEM) / 4.3 · 9.3 (실험) | — | [D] 에 없음 |
| SE 퍼콜레이션 | SE 절편 < 1 μm 비율 61.6 → 91.2 % · 3D 전위장 연속성 (Fig. S5 정성) | 퍼콜레이션 분율 수치 없음 | [D] 에 없음 |
| 수송 τ (같은 92 wt% 두 전극) | AM-4 vs 9+4 (70:30) | SEM 2D 19.0 vs 8.5 · 2D DEM ≈6.5 vs ≈9.3 (**순위 반대**) | [D] 에 없음 |
| 접촉 수 | — | 원문에 없음 (대용 = AM coverage 평균 90 / 87 / 73 / 70 %) | [D] 에 없음 |

---

## 8. DFT / 계산 방법 ★

- **DFT · AIMD · MLIP**: **없음** (n/a). code · functional · PAW · k-points · ecut · DFT+U · 무질서 처리 모두 해당 없다.
- **DEM**
  - 구현: 사내 Python (Numba · Shapely · Porespy). 2D, PBD.
  - 접촉: 충격량 충돌 (e 0.02 · μ 0.05) · 중력 9.81 × 10⁻⁴ μm μs⁻² (≈100 g₀) · RSA 초기화.
  - 영역 · 반복: 200 × 200 μm · 선택 조합 10 회 반복.
  - **[미확인]**: Δt · 입자 밀도/질량 · 입자 수 · 회전 자유도 · 정지 기준 · micro-gap ε · 화면 점 반복 수.
- **미세구조 생성**: 기하 채움 1 μm SE · void < 3 % · 겹침 90 % / 98 %. 3D 구조 생성법은 [미확인].
- **수송**: Porespy FD 정상 확산 (Laplace) · τ = ε D_bulk/D_eff · X · Y 축 · 선택적 미세 팽창 (dilation) · NetworkX 측지 경로.
- **전기화학**: COMSOL 2D (판본 [미확인]) · 미세구조 분해 · Butler–Volmer · Fick (상수 D) · 단일 이온 SE · 과전압 5 성분 분해. 매개변수는 Table S10. σ_CAM · α 는 [미확인].
- **영상**: YOLOv11x + SAHI + SAM 3 (§4e).
- **특이사항**
  - 2D 결과를 "relative" 비교용으로만 쓰겠다고 저자가 명시했다 (p.2 · SI p.15).
  - 2D 영역 두께를 거울 대칭 확장으로 로딩에 맞췄다.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1a | AM 76→92 wt% 이론 무게 · 부피 에너지 막대 (599→725 Wh kg⁻¹ · 2,062→3,075 Wh L⁻¹) | 고 AM 동기의 수치. 완전 치밀 가정임을 같이 인용한다. |
| 1b | 84:16 vs 92:8 이봉 도식 (이온 경로 끊김) | 개념 그림. 우리 DEM 퍼콜레이션 설명에 대응한다. |
| 1c–e | 92 wt% 단면 SEM → AI 분할 → 상 분리 + 'ideal SE' | '기공 → SE 치환' 가상 실험 방식을 참고한다. |
| 1f | 실제 vs 이상 C_CAM/C_max 지도 · 개념 전압 곡선 (눈금 없음 · 크롭 봄) | 정량값 없음. 도식으로만 쓴다. |
| 1g | 충전 밀도–τ 설계 공간 개념도 | Fig. 4g 의 요약판이다. 색 약속이 다르다. |
| 2a | 76/84/92 wt% 율 시험 (0.1–5 C · 60 °C · 22.6 mg cm⁻²) — 92 wt% 1 C ≈150 · 5 C ≈25 (크롭 봄) | 고 AM 율 붕괴의 기준 곡선. 면적 전류가 조성마다 다름에 주의한다. |
| 2b,c | 0.1 C · 3 C 전압 곡선 | 저율에서는 세 조성이 같은 용량 (≈228), 고율에서 92 wt% 만 붕괴한다. |
| 2d–f | 76/84/92 단면 + 디지털 트윈 | 우리 DEM 단면과 시각 대조용. void 가 목에 모이는 모습. |
| 2g | 상분율 막대 (Table S8 값) | 기공 ↔ AM 함량 실측 기준점이다. |
| 2h | AM coverage 분포 (인쇄 구간값) | 접촉 지표의 대용. 정의 문제 (§14 ⑦) 에 주의한다. |
| 2i | SE 절편 길이 분포 | SE 조각화 지표. 우리 퍼콜레이션 클러스터 크기와 비교 후보다. |
| 3a | 실제 SE · SE+void · 이상 SE 분할 | 기공 치환 실험의 그림. |
| 3b | τ 실제 / 이상 막대 (2.6 / 4.2 / 19.0 vs 2.1 / 2.4 / 4.2) | 2D 영상 τ 기준. 우리 수송 τ 와 정의를 맞춰야 한다. |
| 3c,d | 84 / 92 wt% 실제 vs 이상 시뮬 전압 (0.1–5 C) | 92 wt% 에서만 기공 효과가 크다. |
| 3e–g | 3 C 충전 끝 Li 농도 지도 | 이용률 불균일의 그림 근거. |
| 3h–j | 3 C 과전압 분해 · 원 그래프 (67.9 % → 22.2 %) | 수송 τ 가 성능에 미치는 몫을 보이는 지표 틀. |
| 4a,b | 이봉 (wall · wedging) vs 삼봉 (loosening) 도식 | 충전 이론 용어는 개념뿐이다. 계수 없음. |
| 4c | 작은 AM 크기별 충전 밀도 (87.1–91.3 % · 크롭 봄) | 2D 충전 밀도가 AM 크기와 함께 오르는 추세를 우리 3D 와 비교한다. |
| 4d | 큰 AM 크기별 τ (6.2–22.5) | 크기비가 작으면 (비슷한 크기) τ 가 높다. |
| 4e | 작은 4 μm 분율 쓸기 충전 밀도 (단조 감소) | **Furnas dip 대조 핵심.** 2D 에서 내부 극대가 없다. |
| 4f | D_L/D_S 별 τ (1.75 선) | 크기비 창. τ < 10 은 30 % 계열뿐이다. |
| 4g | 설계 공간 (단일 크기 trade-off · 삼봉 별 (90.0, 9.3)) | 우리 DEM 결과를 같은 축 (충전 vs τ) 에 겹쳐 그릴 틀. |
| 5a | τ · 전극 밀도 (AM-4 vs 삼봉) | 실험 τ 19.0→8.5 · 밀도 3.38→3.49 · 이상 τ 는 반대 순위 (4.2 < 6.0). |
| 5b,c | 37.7 mg cm⁻² 율 · 전압 (60 °C) | 1.5 C 187 vs ≈70 — 설계 효과의 전기화학 증거. |
| 5d–f | Li–In (52.7) · LTO (2,000 사이클) · Li 7 MPa 수명 | 수명 데이터. 2.9 mAh cm⁻² 는 명목값이다. |
| 5g | 문헌 대비 용량 · 면적 용량 (Table S1) | 벤치마크. 온도 · 전류 혼재. |
| S1 | 기존 분할 vs YOLO 상자 프롬프트 + SAM 3 흐름 (크롭 봄) | 우리 SEM 분할 파이프라인 후보. |
| S2 | YOLO 학습 주석 예시 3 종 (파랑 CAM · 청록 void 상자 · 크롭 봄) | SE 는 나머지 클래스로 읽힌다. 탄소 · 기공 혼동 가능. |
| S3 | 3D 모형 (구) · 가상 단면 · SEM 대조 (크롭 봄) | 3D 생성법이 없어 재현 불가. 시각 대조만. |
| S4 | 2D vs 3D τ (92 wt%: 19.0 vs ≈13.0 · 크롭 봄) | 2D→3D 환산 비 0.44–0.68. 우리 3D τ 와 비교할 다리다. |
| S5 | 3D SE 전위장 (0–3 V 색 · 크롭 봄) | 92 wt% 의 SE 단절을 시각화. 우리 3D 퍼콜레이션 그림 양식. |
| S6 | 실측 vs 3D 모형 σ_eff | 84 wt% 2 배 차 → '검증' 은 약하다. |
| S7, S35 | AM-4 · AM-9 SEM · PSA · XRD (D50 4.3 · 9.3 μm) | 우리 DEM 크기 분포 입력 후보 (PSA 그림만 · 원자료 없음). |
| S8 | SE-1 SEM · PSA · XRD · Nyquist (σ 2.0 / 5.4 mS cm⁻¹) | SE 고유 σ 기준값. |
| S9, S10 | 2번째 사이클 전압 · CC 만 율 시험 | 보조 전기화학. |
| S11, S12 | 단면 SEM 3 배율 · 수동 vs AI 분할 | 분할 신뢰도의 정성 근거. |
| S13 | void 절편 분포 | 기공 크기 지표. 우리 기공 크기와 비교한다. |
| S14 | DC 분극 전압 · σ_eff (0.147 / 0.034 / 0.007) | 실험 수송 τ 를 역산하는 근거 (§5.5). |
| S15 | 시뮬 vs 실험 CC 충전 곡선 | 92 wt% 1 C 과대 추정 (≈110 vs ≈72). |
| S16, S17 | LPSCl\|C65 I–V (R ≈17 Ω) · NCM OCV 곡선 | 모형 입력. 두께 없음. |
| S18 | 전자 전도도 1–50 mS cm⁻¹ 민감도 전압 | 전자 경로가 무관하다는 근거. |
| S19–S21 | 전자 전도도별 과전압 분해 (76/84/92 · 3 C) | 동일. |
| S22–S24 | 교환 전류별 과전압 분해 | 92 wt% 충전 끝 용량 ≈31→36. |
| S25–S27 | D_AM 별 과전압 분해 | 92 wt% 충전 끝 용량 ≈27→42 — 민감도가 작지 않다. |
| S28 | 76 wt% 실제 vs 이상 시뮬 전압 | 저 AM 에서는 기공 효과가 없다. |
| S29 | 두께 방향 농도 단면 (76/84/92) | 이용률 구배의 수치. |
| S30, S31 | 76 · 84 wt% 과전압 분해 (실제 = 이상) | 저 AM 에서는 분리막 · 확산이 지배한다. |
| S32 | DEM 대표 충전 그림 (눈금 없음) | 우리 DEM 그림과 형식 대조. |
| S33 | DEM 10 회 반복 평균 (충전 · τ) | 반복 분산 (±0.1 % · ±1) 기준. |
| S34 | 90 · 94 wt% DEM 화면 (94 wt% 기준 미달) | AM 함량 의존 3 점. 단일 4 μm 충전이 AM ↑ 에 따라 감소한다. |
| S36 | 삼봉 단면 + 트윈 | 시각 대조. |
| S37 | XRM 3D 기공 (수치 없음) | 정량값 없음. |
| S38 | 큰:작은 비 80:20–50:50 율 | 창 경계의 실험 검증은 약하다. |
| S39 | AM-9 이봉 율 · 세 전극 전압 | 0.3 C 이하에서는 AM-4 가 낫다. 1.5 C 에서 AM-9 158 vs 삼봉 187. |
| S40, S41 | 30 °C 율 · 전압 | 30 °C 1.5 C ≈45 mAh g⁻¹. |
| S42 | EIS (맞춤값 없음) | 정성. |
| S43 | 삼봉 vs AM-4 상분율 · coverage · 절편 | 삼봉 coverage 평균 ≈70 % (오르지 않음). |
| S44, S45 | 1.5 C 농도 지도 · 단면 | 삼봉 이용률이 균일해진다. |
| S46, S47 | 시뮬 vs 실험 · 1.5 C 과전압 분해 | 양극 이온 몫 감소. |
| S48–S52 | 각 음극 · 조건 전압 곡선 · 재현 (250 사이클) · 37.7 mg cm⁻² LTO 300 사이클 | 수명 세부. |
| S53 | XPS S 2p · P 2p · Ni 2p (초기 · 30 · 300 사이클) | 정성 산화 산물. 우리 ESW 축 ① 과 정성만 대조한다. |
| S54, S55 | Li 7 MPa 전압 · 파우치 4 MPa 사이클 | 저압 운전 사례. |
| S56 | Ragone (무게 · 부피) | 측정 밀도 2.77 / 3.05 / 3.49. |
| Table S1–S3 | 문헌 비교 (온도 · 압력 · 로딩) | 소환값. 섞지 않는다. |
| Table S4 | 이론 에너지 밀도 표 | 'Current density' 열 오기. |
| Table S5 | 영상 기법 비교 (FIB-SEM · μCT · nano-CT · TEM · 단면 SEM) | 방법 선택 근거. |
| Table S6 | 상분율 → wt% 변환 | 분할 검산 (±1 wt%). |
| Table S7 | 분할 지표 (void IoU 0.638) | 핵심 상의 정확도가 가장 낮다. |
| Table S8 | 상분율 · τ 평균 ± SD | **우리 DEM 대조의 1차 기준 표.** |
| Table S9 | 입자 · 절편 수 | 통계 규모. |
| Table S10 | 전기화학 모형 매개변수 | 모형 재현 입력. |
| Table S11 | SE 밀도별 DEM 충전 (88.83–90.30 %) | 미세 부피 ↑ → 충전 ↑ 추세. |
| Table S12 | 에너지 · 출력 밀도 (0.1–5 C) | 92 삼봉 3 · 5 C 출처 [미확인]. |
| Table S13 | 셀 조건 총괄 (로딩 · 압력 · 1 C 정의) | 전류밀도 산술의 근거. |

---

## 10. 비판 — 이 논문의 약한 곳 ★

**① DEM 의 τ 순위가 실험과 거꾸로다.**
- 같은 두 92 wt% 전극에서 2D DEM 은 단일 4 μm ≈(87.0 %, τ ≈6.5) 와 삼봉 ≈(90.0 %, τ ≈9.3) 를 준다 [판독 Fig. 4g · Fig. S33]. 실험 SEM 은 19.0 vs 8.5 다 [인쇄 Table S8].
- 원인은 DEM 이 SE 를 void < 3 % 까지 채워 "neck-blocking void" 를 모형에서 없앤 데 있다. SI 원문도 "Since the void fraction varies with particle size combinations in reality, comparing electrodes with varying void fraction would make it difficult to isolate the geometric effect … We therefore decoupled the influence of varying void fraction from the tortuosity analysis." (SI p.22) 라고 쓴다.
- 따라서 **이 설계는 DEM τ 가 아니라 "충전 밀도 > 90 %" 기준 하나로 실험 성공과 이어진다.** 충전 밀도가 높으면 성형 뒤 기공이 적다는 고리는 검증되지 않은 가설이다.
- 실험 이상 τ 도 같은 방향이다. 기공 없는 기하는 AM-4 (4.2) 가 삼봉 (6.0) 보다 낫다.

**② '충전 이론' 은 개념뿐이다.**
- wall · wedging · loosening 효과를 정량한 식 · 계수가 없다.
- 2D 원판 DEM 의 절대 충전 밀도 (87–92 %) 는 3D 와 비교할 수 없다고 저자도 말한다.
- 기준 90 % · τ 10 은 2D 모형 고유의 임의 기준이다. 채택점은 기준선 위에 있다 (90.04 % · Table S11).

**③ 설계 창의 해상도가 낮다.**
- 분율 표본이 10 % 간격이라 열린 구간 (20, 40) 안의 표본은 30 % 하나뿐이다.
- 크기비 1.75 는 1.67 과 1.8 사이 빈 곳에 그은 선이다.
- 1.75 위에서도 10 · 20 % 계열은 τ > 10 이다 (Fig. 4f).
- 실험 (Fig. S38) 에서 창 밖 50:50 은 1 C 까지 70:30 과 같다.
- "applicable to extended AM fractions of 90 and 94 wt%" (p.6) 이라 했지만 94 wt% 에서는 기준을 만족하는 조합이 없다 (Fig. S34c).

**④ 검증이 약하다.**
- 3D 모형 σ_eff 가 84 wt% 에서 실측의 2 배다 (Fig. S6). 그 3D 모형의 생성법도 원문에 없다.
- 분할의 void IoU 는 0.638 (recall 0.761) 로, 논증의 중심 상이 가장 부정확하다 (Table S7). SE 는 나머지 클래스라 void 누락이 SE 로 들어간다.
- XRM 다공도 · EIS 맞춤값 · XPS 성분비는 수치 없이 "lower" · "intact" 라고만 썼다.

**⑤ 전기화학 모형의 '확정' 이 모형에 의존한다.**
- 92 wt% 1 C CC 용량을 ≈50 % 과대 추정한다 (Fig. S15c).
- 92 wt% 3 C 충전 끝 용량이 D_AM ±29 % 에 ±20 % 정도 움직인다 (Fig. S27). 그런데도 "confirms … rather than the intrinsic reaction kinetics" 라고 단정했다.
- σ_CAM · α 가 보고되지 않았다.
- 탄소 없는 92 wt% 에 LPSCl\|C65 혼합 영역 물성 (전자 2.67 · 이온 5 mS cm⁻¹) 을 그대로 썼는지 불분명하다.

**⑥ 비교 조건이 섞였다.**
- Fig. 2 는 복합 로딩 22.6 mg cm⁻² 를 고정했다. 그래서 같은 C-rate 에서 92 wt% 의 면적 전류가 76 wt% 의 1.22 배이고, AM 로딩 · 두께도 다르다.
- 76 · 84 는 탄소를 포함하고 92 는 탄소가 없다.
- Table S12 와 Fig. S56 은 92 '삼봉' 을 76 · 84 'AM-4' 와 비교한다.

**⑦ 헤드라인 수치의 조건이 유리하다.**
- 10.3 mAh cm⁻² 는 0.1 C · 60 °C · 60 MPa · 52.7 mg cm⁻² 값이다.
- 2,000 사이클의 "2.9 mAh cm⁻²" 는 명목 용량이다 (실제 3 C 방전 ≈2.1).
- 2,000 사이클은 셀 하나이고, 재현은 250 사이클까지다 (Fig. S50b).
- 30 °C 에서는 1.5 C ≈45 mAh g⁻¹ 이다.

**⑧ 대조 실험이 빠졌다.**
- AM-9 이봉의 τ · void · 밀도가 없다. AM-9 이봉은 1.5 C 158 로 이미 AM-4 의 2 배를 넘는다. 따라서 '삼봉 고유 효과' 는 AM-9 대비 ≈18 % 다.
- 음극 바꾸기 (Li–In · LTO · Li · 파우치) 는 삼봉만 했다. "originate from optimization of the intrinsic cathode microstructure" 를 분리하는 대조가 없다.

**⑨ 밀도와 영상이 서로 맞지 않는다.**
- 측정 전극 밀도가 뜻하는 기공은 ≈18–20 % 이고 SEM void 는 5.4–9.4 % 다 (§14 ⑥).
- 어느 쪽이 실제 다공도인지, 차이가 입자 내부 기공 · 두께 측정 · 밀도 가정 중 무엇에서 오는지 원문이 다루지 않는다.

**⑩ 계수의 근거가 없다.** e = 0.02 · μ = 0.05 · 100 g₀ 중력의 근거와, 이 값들에 대한 충전 밀도 민감도가 없다. NCM–LPSCl 마찰을 반영했는지도 알 수 없다.

---

## 11. Post-processing — 논문이 쓴 분석 · 이 카드가 한 판독

### 11a. 논문이 쓴 후처리 (도구 · 수치화 · 기록 방식)

| 무엇 | 도구 | 수치화 · 기록 | 위치 |
|---|---|---|---|
| 단면 3 상 분할 | YOLOv11x (Ultralytics) + SAHI + SAM 3 · PyTorch 2.5.1 · Roboflow 주석 | 상 지도 → 상분율 평균 ± SD (영역 n = 10 / 14) · wt% 역환산 | SI Note 2 · Table S6–S9 |
| 분할 검증 | 수동 분할 대비 | IoU · Dice · Precision · Recall 을 상별로 기록 | Table S7 · Fig. S12 |
| AM coverage | 입자 둘레 화소 연결성 (Eq. 8) | 입자별 값 → 10 % 구간 상대빈도 히스토그램 (구간값 인쇄) | Fig. 2h · Fig. S43b |
| 절편 길이 | 가로 · 세로 격자선 line intercept (Eq. 9) | SE 1 μm 구간 · void 0.5 μm 구간 히스토그램 · 절편 총수 | Fig. 2i · Fig. S13 · Table S9 |
| tortuosity | Porespy FD (Laplace · Eq. 10) · 선택적 미세 팽창 | 평균 ± SD (X · Y 축 중 무엇인지 [미확인]) | Table S8 · Fig. 3b · Fig. 5a |
| 측지 경로 | 골격화 + NetworkX | **수치 없음** (검증에 썼다고만 함) | SI p.16 |
| 3D 유효 전도 | 3D 정상 전위장 (도구 [미확인]) | σ_eff 막대 · 전위 색 지도 | Fig. S5 · S6 |
| 3D 기공 | Avizo (XRM voxel 0.3 μm · 0.3–1.5 μm 기공) | 3D 점 분포 그림뿐 · **다공도 수치 없음** | Fig. S37 |
| 전기화학 모형 | COMSOL 2D (Eq. 11–27) | 전압 곡선 · C_CAM/C_max 지도 · 5 조각 평균 단면 · 과전압 누적 면적 그림 · 원 그래프 (%) | Fig. 3 · S15–S31 · S44–S47 |
| DEM 화면 | 사내 Python (Numba · Shapely · Porespy) | 충전 밀도–τ 산점도 · 선택 조합 10 회 평균 ± SD | Fig. 4c–g · S33 · S34 · Table S11 |
| EIS | 등가회로 R1–(R2‖CPE2)–(R3‖CPE3) | 그림만 · **맞춤값 없음** | Fig. S42 |
| XPS | 피크 분해 | 그림만 · **성분비 없음** | Fig. S53 |
| 에너지 · 출력 | Ragone | 표 (Table S12) | Fig. S56 |

### 11b. 이 카드가 한 판독 · 산술 (이 응답 안에서만 · 저장 안 함)

**판독 방법**
- 첨부 크롭 (Fig. 1f · 2 · 4c–g · S1–S5) 과 document 쪽 그림 (나머지) 에서 읽었다.
- 가장 가까운 두 눈금 사이를 선형 보간했다. 로그 축 (Fig. S7c · S8b · S56) 에서는 값을 읽지 않았다.
- 오차는 각 값 옆에 적었다. 대체로 막대 · 점은 눈금 간격의 1/10–1/5, 곡선 끝점은 ±5 mAh g⁻¹ 이다.
- 그림 안에 인쇄된 숫자 (Fig. 2h,i · Fig. 3j · Fig. S13 · Fig. S43 구간값) 는 글 층과 대조해 [인쇄] 로 적었다.

**[카드 산술] 검산 목록**

1. **C-rate 정의 (Table S13)**: 1 C = 로딩 × w_AM × 210 mAh g⁻¹ 이 모든 행에서 맞는다.
   - 22.6 × 0.76 × 0.210 = 3.607 → 3.6 mA cm⁻².
   - 52.7 × 0.92 × 0.210 × 0.3 = 3.055 → 3.06 mA cm⁻².
   - 15.1 × 0.92 × 0.210 × 3 = 8.752 → 8.7 mA cm⁻².
   - 37.7 × 0.92 × 0.210 × 0.3 = 2.185 → 2.2 mA cm⁻².
   - 28.3 × 0.92 × 0.210 × 0.5 = 2.734 → 2.7 mA cm⁻².
2. **로딩 ↔ 몰드 투입량 (A = 1.326 cm²)**: 22.6 → 30.0 mg · 37.7 → 50.0 mg (Methods 50 mg) · 52.7 → 69.9 mg · 15.1 ← 20 mg (Methods). 실험 로딩은 30 / 50 / 70 / 20 mg 투입으로 정해진 값이다.
3. **면적 용량 (Table S1–S3)**: 로딩 × 0.92 × 비용량이 모든 'This work' 행에서 맞는다.
   - 52.7 × 0.92 × 0.2118 = 10.27 → 10.3.
   - 37.7 × 0.92 × 0.1945 = 6.746 → 6.75.
   - 37.7 × 0.92 × 0.1872 = 6.493 → 6.49.
4. **전극 두께 추정 (로딩 / 측정 밀도 · 같은 밀도 가정)**
   - 22.6 mg cm⁻²: 76 wt% 81.6 μm · 84 wt% 74.1 μm · 92 wt% AM-4 66.9 μm.
   - 삼봉: 37.7 → 108 μm · 52.7 → 151 μm · 15.1 → 43 μm.
   - 원문은 두께를 보고하지 않는다 [미확인].
5. **분리막 옴 강하 대조**
   - 분리막: LPSCl 150 mg ÷ (1.82 g cm⁻³ × 1.326 cm²) = 0.0622 cm (치밀 가정). 실제 밀도 [미확인].
   - 92 wt% 3 C 전류 13.2 mA cm⁻² × 0.0622 cm / 9 mS cm⁻¹ = **0.091 V**. 모형 분해의 분리막 몫 0.109 V (§5.6) 와 같은 자릿수다 (비 1.19).
   - 76 wt% 3 C (10.8 mA cm⁻²): 0.075 V. Fig. S30 보라 띠 ≈0.08–0.10 V [판독·쪽그림] 와 같은 자릿수다.
   - 모형의 분리막 두께는 원문에 없다 [미확인].
6. **전자 전도도 시료 두께 (Fig. S16)**
   - +300 mV 에서 ≈17.5 mA [판독·쪽그림 ±0.5 mA] → R ≈ 17.1 Ω.
   - Eq. 2 를 거꾸로 쓰면 L = σ_e R A = 2.67 × 10⁻³ × 17.1 × 1.326 ≈ 0.061 cm (≈0.6 mm).
   - 원문에 두께 없음 · 크기는 그럴듯하다.
7. **SE-1 Nyquist (Fig. S8d)**: 실수축 절편은 30 °C ≈122 Ω · 60 °C ≈45 Ω [판독·쪽그림 ±3 Ω]. 비 2.7 이 σ 비 5.4/2.0 = 2.7 과 맞는다. 시료 두께 · 면적은 [미확인].
8. **Table S12 자기정합**
   - 출력 = 0.1 C × 210 × w_AM × V_avg. 76 wt%: 0.1 × 210 × 0.76 × 3.838 = 61.25 → 61.3. 92 wt% 5 C: 5 × 210 × 0.92 × 3.547 = 3,426.4 ✓.
   - 부피값 = 무게값 × 측정 밀도. 785.1 × 3.49 = 2,740.0 ✓ · 656.6 × 2.77 = 1,818.8 ✓.
   - 92 wt% 0.1 C 무게 에너지를 거꾸로 풀면 AM 비용량 785.1 / (0.92 × 3.843) = 222 mAh g⁻¹ 이다.
9. **Table S7 분할 지표**: Dice = 2PR/(P+R) 는 세 상 모두 맞는다 (SE: 2 × 0.855 × 0.864 / 1.719 = 0.859). IoU = Dice/(2 − Dice) 는 CAM 0.936 · void 0.637 로 맞고, SE 는 0.753 으로 인쇄값 0.767 과 다르다 (§14 ⑧).
10. **실험 역산 수송 τ · coverage 평균 · SE 절편 평균 · c_max**: §3a · §3e · §5.4 · §5.5 에 식과 같이 적었다.

---

## 12. 적용 인사이트 ★ (우리 DEM · DFT 작업에 어떻게)

**① 우리 DEM 의 검증 표적을 이 논문의 '실험' 표에서 가져온다 — DEM 표에서가 아니다.**
- Table S8 (2D SEM void 5.4 / 8.4 / 9.4 / 5.4 % · τ 2.6 / 4.2 / 19.0 / 8.5) 과 Fig. S4 3D τ (≈1.4 / 1.85 / 13.0 [판독]) 는 실제 성형 전극 값이다.
- 조건은 AM:SE 입경비 4.3:1 · 92 wt% = 81.3 vol% [카드 산술] · 500 MPa 성형이다.
- 이 논문의 2D DEM 은 void 를 < 3 % 로 강제로 채운다. 그래서 '목 막힘 기공' 을 예측하지 못하고, τ 순위도 실험과 거꾸로다 (§10 ①).
- **우리 DEM 이 기공을 출력으로 남긴다면, 이 논문이 비워 둔 칸 (기공 ↔ AM 함량 ↔ τ 를 한 모형에서) 을 직접 채운다.**

**② Furnas dip 대조는 '추세' 로만 한다.**
- 이 논문의 2D 화면 (Fig. 4e) 은 작은 AM 분율 10–90 % 에서 충전 밀도가 **단조 감소** 하고 내부 극대가 없다.
- SE 부피 분율을 늘리면 충전 밀도가 **단조 증가** 한다 (Table S11).
- 우리 3D 곡선에 극대가 보이면 먼저 세 차이를 갈라야 한다: (a) 2D 원판 vs 3D 구, (b) 'packing density' 정의 (§14 ⑭), (c) 미세 분율 표본이 10 % 간격이라 극대가 표본 사이에 숨을 가능성.
- 절대값 (87–92 %) 은 비교하지 않는다.

**③ τ 를 비교할 때 이름을 붙인다.**
- 이 논문에는 τ 가 셋 있다: 2D 영상 FD τ (Table S8), 3D 모형 τ (Fig. S4, 2D 의 0.44–0.68 배), 실측 σ_eff 역산 τ (2D 의 2.3–4.5 배 [카드 산술]).
- 우리 3D DEM 의 수송 τ 는 1 차로 Fig. S4 3D 값과 맞추고, 실측 역산 τ 는 입계 저항이 들어간 상한으로 둔다.

**④ 접촉 수는 이 논문에 없다.**
- AM coverage (Eq. 8) 는 'void 와 닿지 않은 둘레' 다. AM–AM 접촉을 SE 접촉으로 센다 (§14 ⑦).
- 우리 DEM 의 AM–SE 접촉 수 · 배위수 · 접촉 면적은 이 결함을 보완하는 독립 지표가 된다.
- 특히 삼봉의 coverage 평균 (≈70 %) 이 AM-4 (≈73 %) 보다 낮은 이유를 우리 접촉 통계로 설명할 수 있는지 볼 가치가 있다.

**⑤ SE 화학 vs 미세구조의 크기 비교 (우리 DFT 축 A)**
- 우리 modelc (Cl-rich) 의 D 는 comp1 의 2.6 배다 ([D] · MLIP-MD · 600 K · 단일 궤적).
- 이 논문의 76 → 92 wt% σ_eff 는 21 배 떨어진다 (30 °C 실측).
- 단위 · 온도 · 방법이 다르므로 수치 비교가 아니라 **차수 비교** 다. 92 wt% 영역에서는 미세구조가 1 차이고 SE 고유 전도는 2 차라는 정성 결론만 쓴다.

**⑥ 저자가 명시한 결손 = 우리 기계 축이 들어갈 자리 (축 C)**
- 원문: "does not explicitly solve the pressure-dependent mechanical deformation of sulfide SE particles" (SI p.22).
- 우리 Li₆PS₅Cl B₀ 26.23 · E_VRH 22.06 GPa (relaxed-ion · [D]) 는 압력 분해 DEM 의 탄성 입력 후보다.
- 500 MPa 성형의 소성 · 입계 미끄럼은 DFT 탄성으로 설명되지 않는다. 그 한계를 같이 적는다.

**⑦ 분할 파이프라인은 차용 후보다.**
- YOLOv11x + SAHI + SAM 3 이고, 코드는 GitHub 에 공개되어 있다 (이 실행에서 열지 못함).
- void IoU 0.638 이라는 한계도 같이 가져온다. 기공이 핵심 결과인 우리 비교에서는 기공 분할 정확도가 병목이다.

**⑧ 재현 조건 묶음 (우리 DEM 입력 · 실험 짝 맞추기용)**
- 성형 500 MPa · 운전 ≈60 MPa (10 N m) · 60 °C.
- 22.6 mg cm⁻² (30 mg / 1.326 cm²) · 추정 두께 67–82 μm [카드 산술].
- SE-1 D50 1.0 μm · AM-4 4.3 μm · AM-9 9.3 μm (PSA 그림만 · 원자료 없음).
- DEM 계수 e 0.02 · μ 0.05 · g ≈ 100 g₀.
- 이 논문의 DEM 영역 200 μm 는 9 μm 입자 지름의 ≈22 배다 [카드 산술]. 우리 영역 크기를 정할 때 같은 기준으로 보고한다.

**가장 날카로운 셋**
1. **이 논문의 DEM 은 '기공' 을 지운 모형이다.** 그래서 같은 두 전극에서 DEM τ 순위 (단일 4 μm < 삼봉) 가 실험 τ 순위 (19.0 > 8.5) 와 거꾸로다. 설계는 '충전 밀도 > 90 %' 하나로 실험과 이어졌다. 우리 DEM 이 기공을 직접 내면 이 논문이 가설로 남긴 고리 (충전 밀도 ↑ → 성형 뒤 기공 ↓) 를 시험할 수 있다.
2. **2D 화면에는 Furnas 형 극대가 없다.** 작은 AM 분율이 늘면 충전 밀도는 단조 감소하고, SE 부피가 늘면 단조 증가한다. 우리 3D 곡선과 '모양' 이 다르면 정의 · 차원 차이부터 의심한다.
3. **92 wt% 에서는 미세구조가 SE 화학보다 크다.** σ_eff 는 21 배 떨어지고 τ 는 영상 19 · 역산 ≈47 이다. 우리 Cl-rich 의 D 이득 (2.6 배) 은 이 영역의 성능을 바꾸지 못한다 (차수 비교 · 축 A).

---

## 13. 인용 가능 문장

### 13a. 원문 그대로 (영어 · 쪽 표기 · 본문 p. = 본문 PDF 쪽 · SI p. = SI PDF 쪽)

1. "we identify intrinsic performance limits arising from packing frustration and ionic percolation loss at active-material fractions above 90 wt%." (본문 p.1 · 초록)
2. "the AM content of most reported composite electrodes is limited to 70–80 wt% to ensure sufficient ionic percolation, constraining the achievable energy density." (p.1)
3. "they do not fundamentally resolve the trade-off between dense particle packing and continuous ion transport." (p.2)
4. "Specifically, small AM particles lead to highly tortuous SE networks due to increased void formation, which severely impedes ionic transport; conversely, large AM particles partially alleviate SE tortuosity by suppressing void formation but render Li+ diffusion within the AM the dominant kinetic bottleneck." (p.2)
5. "The 2D DEM simulations were employed as a computationally efficient design-screening tool to compare the relative packing characteristics and SE-percolation tendencies across the design space, rather than to predict absolute 3D porosity or tortuosity values" (p.2)
6. "The digital-twin analysis was validated by comparing effective ionic conductivities calculated from the 3D structures with those measured experimentally" (p.2)
7. "whereas the capacity retention with 92 wt% AM was markedly lower at 12.9%." (p.2)
8. "reveal that the fraction of voids progressively rises as the AM fraction increases by increasingly accumulating between neighbouring AM particles—a phenomenon known as interparticle necking." (p.3)
9. "The shortened SE intercept length indicates fragmentation of the SE matrix and the loss of continuous ionic percolation pathways." (p.3)
10. "introducing conductive carbon inevitably reduces the already limited SE fraction, potentially compromising SE percolation and accelerating oxidative decomposition of the sulfide SE." (p.4)
11. "The tortuosity of the actual electrodes increased markedly with increasing AM fractions, from 2.6 at 76 wt% to 19 at 92 wt%, whereas that of the ideal electrodes was consistently lower and reached 4.2 even at 92 wt% AM." (p.4)
12. "For the actual electrode, the dominant contributor is the overpotential related to cathode ionic transport (67.9%), whereas this contribution is substantially suppressed to 22.2% in the ideal case." (p.6)
13. "A direct comparison of the overpotential components (Fig. 3j) confirms void-induced loss of the SE percolation, rather than the intrinsic reaction kinetics, to be the primary limiting factor at ultrahigh AM fractions." (p.6)
14. "In bimodal systems with an AM comprising single-sized (small) particles and fine SE particles, dense packing is intrinsically prevented by wall and wedging effects (Fig. 4a)." (p.6)
15. "promotes 'neck opening' between large neighbouring AM particles, suppresses neck-blocking void formation during pressing and facilitates more uniform particle rearrangement across the electrode" (p.6)
16. "showed that the packing density exceeds 90% once the fraction of small AM particles is less than 40%, indicating a threshold for high densification." (p.6)
17. "When the size ratio between the two AM populations (Dlarge / Dsmall) is above 1.75, the tortuosity is exceptionally low because of the maximized loosening effect." (p.6)
18. "The benefits of the trimodal design diminish and the design progressively converges towards bimodal-like packing behaviour when the two AM particle sizes become too similar or when the fraction of either particle population becomes overly dominant." (p.6)
19. "The calculated ionic tortuosity of the 4-μm bimodal system, based on the reconstructed electrode geometries (Fig. 5a), was markedly higher (19.0) than that of the optimized trimodal system (8.5), which approaches the ideal value." (p.6)
20. "The corresponding measured electrode densities of the bimodal and trimodal systems were 3.38 and 3.49 g cm−3, respectively." (p.6)
21. "the markedly reduced overpotential of the trimodal electrode could be attributed to enhanced cathode ionic conductivity." (p.6)
22. "the trimodal cathode retains a remarkable 80.5% of its capacity even after 2,000 cycles with an areal capacity of 2.9 mAh cm−2" (p.7)
23. "the electrochemical advantages of the trimodal design originate from optimization of the intrinsic cathode microstructure, rather than from a specific anode configuration." (p.8)
24. "we identified packing frustration, void formation and neck blocking as the dominant microstructural origins of the performance degradation associated with high AM fractions." (p.8 · 결론)
25. "The cell-test data presented in the main figures are from individual cells." (p.9)
26. "The electrode is assumed to be fully dense with no void volume." (SI p.13 · Note 1)
27. "Because a cross-section does not uniquely determine the complete 3D topology, these descriptors were used to compare relative composition-dependent changes rather than absolute 3D connectivity." (SI p.15 · Note 2)
28. "Because the unresolved carbon volume was included in the SE-containing domain, the pure Li6PS5Cl phase fraction may be slightly overestimated, and the calculated tortuosity may be slightly underestimated for the 76 and 84 wt% AM electrodes." (SI p.16 · Note 2)
29. "Therefore, a constant literature-informed fitted diffusivity was consistently applied to all electrode geometries." (SI p.18 · Note 3)
30. "under an elevated gravitational field (g = 9.81 × 10−4 μm/μs2) to accelerate the settling process and simulate high-compaction forces" (SI p.21 · Note 4)
31. "We therefore decoupled the influence of varying void fraction from the tortuosity analysis." (SI p.22 · Note 4)
32. "The present framework does not explicitly solve the pressure-dependent mechanical deformation of sulfide SE particles." (SI p.22 · Note 4)
33. "A fully pressure-resolved prediction would require coupling the present framework with a mechanical model for sulfide SE deformation and contact evolution during compaction." (SI p.22 · Note 4)

### 13b. 우리 쪽 방어 가능한 한 줄 (영문 초안 · 원고 · 덱용 · 랩 표기)

- "In Li6PS5Cl-based composite cathodes with 92 wt% NCM, the 2D image-based SE tortuosity rises to 19.0 versus 2.6 at 76 wt%, and void-filled (idealized) microstructures bring it back to 4.2 (Nam et al., Nat. Energy 2026, Supplementary Table 8)."
- "Their 2D DEM screening fills voids to <3% by construction; its tortuosity ranking therefore does not reproduce the experimental ranking, and the trimodal design is linked to experiment through the packing-density criterion (>90%) rather than through the DEM tortuosity."
- "Within their 2D screening, packing density decreases monotonically with the small-AM fraction (10–90%) and increases with SE volume fraction; no interior packing maximum is reported."
- "At 92 wt% AM, the measured effective ionic conductivity falls ~21-fold relative to 76 wt% (≈0.147 → ≈0.007 mS cm−1, 30 °C), a microstructural penalty larger than composition-level differences in intrinsic Li+ transport of the electrolyte." (차수 비교로만 · 우리 MLIP-MD 값과 같은 식에 넣지 않는다)

---

## 14. 주의 / 한계 (인용 규율 · 원문 내부 불일치)

### 14a. 인용 규율 (over-claim 방지)

- **헤드라인 조건을 같이 적는다.**
  - 10.3 mAh cm⁻² = 52.7 mg cm⁻² · **0.1 C 형성 사이클** · 60 °C · ≈60 MPa (Table S1 · Fig. S48).
  - 2,000 사이클 80.5 % = LTO · 15.1 mg cm⁻² · 3 C · 60 °C · **셀 하나**.
  - "2.9 mAh cm⁻²" 는 명목 용량이다.
- **2D DEM 의 'packing density' (87–92 %) 를 3D 충전 분율 · 실제 전극 밀도와 숫자로 비교하지 않는다.** 저자도 "rather than to predict absolute 3D porosity or tortuosity values" 라 했다 (p.2).
- **τ 는 세 종류다** (2D 영상 · 3D 모형 · 실측 역산). 출처를 붙인다.
- **"particle-packing theory" 를 정량 모형으로 인용하지 않는다.** 식 · 계수 없는 개념 틀이다.
- **'neck opening' · 'loosening effect' 는 관측이 아니라 해석이다.** 관측은 void 9.4 → 5.4 % · τ 19.0 → 8.5 · 밀도 3.38 → 3.49 g cm⁻³ 다.
- **30 °C 성능은 따로 적는다**: 37.7 mg cm⁻² 삼봉 1.5 C ≈45 mAh g⁻¹ [판독·쪽그림 Fig. S40].
- **문헌 비교값 (Table S1–S3) 은 소환값이다.** 온도 · 압력 · 전류가 섞여 있다.
- **우리 값과 섞지 않는다.** 이 논문의 SE σ (30 / 60 °C 실측) 와 우리 D · Ea (MLIP-MD · 600 K) 는 같은 식에 넣지 않는다. 산화 축 대조는 정성 (운전 전위 > 우리 onset) 만 쓴다.

### 14b. 원문 내부 불일치 (확인한 산술과 같이)

1. **① AM-9 입경**: 본문 p.6 "9.4 μm (denoted as AM-9; Supplementary Fig. 35)" 이지만, Methods p.9 와 Fig. S35 캡션은 "9.3 µm" 이다.
2. **② 대표 비용량과 10.3 mAh cm⁻² 의 사이클**
   - 본문 (p.2 · p.8) 의 "210 mAh g⁻¹" 은 Table S1 의 211.8 이다.
   - 10.3 = 52.7 × 0.92 × 0.2118 = 10.27 [카드 산술] 이다. 전류 1.02 mA cm⁻² = 0.1 C (52.7 × 0.92 × 0.021 = 1.018) 로, Table S13 의 Fig. 5d 조건 (0.3 C · 3.06 mA cm⁻²) 이 아니라 형성 사이클이다 (Fig. S48 1st 0.1 C ≈212 [판독·쪽그림]).
   - 초록은 이 조건을 밝히지 않는다.
3. **③ "2.9 mAh cm⁻²" (초록 · p.7)**
   - 명목값 15.1 × 0.92 × 0.210 = 2.92 와 맞는다.
   - Fig. 5e 의 3 C 방전 ≈150–155 mAh g⁻¹ [판독·쪽그림] 로는 15.1 × 0.92 × 0.155 ≈ 2.15, 2,000 사이클 뒤 ≈125 로는 ≈1.74 mAh cm⁻² 다 [카드 산술].
4. **④ Table S4 'Current density (mAh cm⁻²)' 행 (SI p.5)**
   - 이름과 단위가 맞지 않는다 (전류밀도인데 mAh cm⁻²).
   - 값 8.4 · 8.6 · 9.3 · 9.7 · 10.2 는 52.7 mg cm⁻² × w_AM × 0.210 = 8.41 · **8.85** · 9.30 · 9.74 · 10.18 과 80 wt% 칸만 빼고 맞는다 (8.6 ≠ 8.85).
   - Note S1 의 계산식 어디에도 이 행이 쓰이지 않는다.
5. **⑤ 30 °C 시험의 운전 압력**: Table S2 (SI p.4) 'This work' 두 행은 External pressure **30 MPa** 다. 같은 시험 (SI Fig. 40 · 30 °C · 37.7 mg cm⁻²) 을 Table S13 (SI p.12) 은 **60 MPa** 로 적었고, Methods 는 10 N m ≈ 60 MPa 다.
6. **⑥ 측정 전극 밀도 ↔ SEM void**
   - 무기공 밀도 (Note S1 식 · 4.8 / 1.82) 는 3.446 / 3.804 / 4.244 g cm⁻³ 다.
   - 측정 2.77 / 3.05 / 3.38 / 3.49 g cm⁻³ (Fig. S56 캡션 · p.6) 와의 비는 0.804 / 0.802 / 0.796 / 0.822 다. 기공으로 환산하면 **19.6 / 19.8 / 20.4 / 17.8 %** [카드 산술].
   - SEM void 5.4 / 8.4 / 9.4 / 5.4 % (Table S8) 의 2–4 배다.
   - 76 wt% 는 SEM void 가 가장 작은데 밀도 기공은 84 wt% 와 같다. 순위도 일부 어긋난다.
   - 원문은 이 차이를 다루지 않는다 (입자 내부 기공 · 두께 측정 · 탄소 밀도 등 원인 [미확인]).
7. **⑦ AM coverage 정의**
   - 글은 "percentage of the perimeter in contact with the solid electrolyte" (SI p.15) 다.
   - 식 Eq. 8 은 R_cov = (1 − L_CAM/Void / L_total) × 100 으로 void 접촉만 뺀다. AM–AM 접촉 둘레 (와 영상 가장자리) 가 'SE 접촉' 으로 세어진다.
   - AM 이 맞닿는 92 wt% 에서 SE coverage 를 과대평가하는 방향이다.
8. **⑧ Table S7 SE 의 IoU**
   - Dice = 2PR/(P+R) 는 세 상 모두 맞는다.
   - IoU = Dice/(2 − Dice) 는 CAM (0.936 vs 0.937) · void (0.637 vs 0.638) 에서 맞는다. SE 는 0.859/1.141 = **0.753** 으로 인쇄값 0.767 과 0.014 다르다 [카드 산술].
   - 영상별 평균 방식 차이일 수 있으나 원문에 설명이 없다.
9. **⑨ Eq. 1 단위**: "LSE and ρSE is the thickness (µm) and resistivity (Ω cm)" (p.10) 다. 그대로 넣으면 2L_SE × ρ_SE 가 μm·Ω·cm 가 되어 R × A (Ω cm²) 에서 뺄 수 없다. Eq. 2 는 L 을 cm 로 적었다. 실제 계산 단위는 [미확인].
10. **⑩ Fig. 4e 문장 ↔ 그림**
    - 문장 "packing density exceeds 90% once the fraction of small AM particles is less than 40%" (p.6) 는 큰 AM 9–10 μm 계열에서만 성립한다.
    - 큰 8 μm 는 ≤ 20 %, 큰 4–7 μm 는 어느 분율에서도 90 % 미만이다 [판독 Fig. 4e].
11. **⑪ Fig. 4c 문장 ↔ 그림**
    - 문장: "a secondary AM particle population with a size similar to that of the primary AM population would lower the achievable packing density" (p.6).
    - 그림은 작은 7–9 μm 와 큰 8–10 μm (비슷한 크기) 조합이 ≈90–91.3 % 로 가장 높다 [판독 Fig. 4c].
    - 문장은 작은 크기끼리 (4–6 μm) 조합에서만 보인다.
12. **⑫ 1.75 문턱**
    - 1.67 (5/3 · 10/6) 과 1.8 (9/5) 사이에 표본이 없다.
    - 1.75 위 τ (8.3–12.2) 는 아래 τ (10.0–22.5) 의 아래쪽과 겹친다.
    - 1.75 위에서 τ < 10 인 점은 30 % 계열뿐이다 [판독 Fig. 4f].
    - "exceptionally low" 는 그림과 맞지 않는다.
13. **⑬ "applicable to extended AM fractions of 90 and 94 wt%" (p.6)**: Fig. S34c (94 wt%) 에서는 채택 조합 ≈(89.2 %, 11.3) 도 '이상' 조합 (89.3–89.6 %, 10.3–12.6) 도 기준 (> 90 % · < 10) 을 만족하지 않는다 [판독·쪽그림].
14. **⑭ 'packing density' 정의**
    - Note 4 는 "the packing density (solid volume fraction) of the CAM skeleton" (SI p.21) 이라 쓴다.
    - 그런데 Table S11 에서 SE 부피가 늘수록 값이 오른다 (88.83 → 90.30 %). DEM 단계에 SE 입자가 들어 있으므로 (AM + SE) 고체 분율로 읽힌다.
    - 최종 구조는 void < 3 % 로 채워 고체 분율이 > 97 % 이므로 87–92 % 와 다르다.
    - 2D 면적 분율을 'volume fraction' 이라 불렀다. 어느 양인지 원문만으로 확정할 수 없다.
15. **⑮ 결착제 유무**: Note 3 은 "the pellet-type cathodes used for the model validation were prepared without binder" (SI p.17) 다. Methods 는 "Thick cathodes with trimodal system prepared using a dry process … 0.5 wt% PTFE" (p.9) 다. 어느 그림의 셀이 PTFE 전극인지 원문에 없다.
16. **⑯ 파우치 첫 사이클**
    - 본문 "initial discharge capacity of 185.0 mAh g−1 at a current density of 2.7 mA cm−2" (p.8) 이다. Methods 는 "모든 셀 0.1 C 형성 1 사이클" (p.9) 이다. 185.0 이 어느 전류의 사이클인지 맞지 않을 수 있다.
    - Fig. S55 에서 2번째 사이클은 ≈157 로 15 % 떨어진다 [판독·쪽그림].
    - 87.3 % 는 2번째 사이클 기준이다. 첫 방전 기준으로는 ≈74 % 다 [카드 산술 137/185].
17. **⑰ 범례 · 색 약속**
    - Fig. 1g (bimodal 초록 · trimodal 회색 · ideal 주황) 와 Fig. 4g (단일 크기 초록 · 삼봉 회색 · ideal 파랑 · 우리 조합 주황 별) 의 색 약속이 다르다.
    - Fig. S43a 범례는 'AM-9 & AM-9' 로 오기돼 있다 (캡션은 AM-9 & AM-4).
18. **⑱ '이론 상한' < 실측**
    - Note S1 · Table S4 의 92 wt% 이론 무게 에너지 724.5 Wh kg⁻¹ ("establish the performance limits") 를 Table S12 의 92 wt% 삼봉 0.1 C 실측 785.1 Wh kg⁻¹ 이 넘는다.
    - 원인 [카드 산술]: 이론은 Q_AM 210 mAh g⁻¹ · 3.75 V 를 썼다. 실측은 ≈222 mAh g⁻¹ · 3.843 V (Li–In 값 + 0.62 V) 다. '상한' 이라는 말과 맞지 않는다.
19. **⑲ 같은 문헌의 연도**: 본문 ref 41 "Kim, D. et al. … Adv. Energy Mater. 14, 2302596 (2023)" (p.11) 과 SI ref S3 "… Adv. Energy Mater. 14, 2302596 (2024)" (SI p.67) 의 연도가 다르다. 쪽 그림으로 두 곳을 대조했다. 어느 쪽이 맞는지는 판단하지 않는다.
20. **⑳ 결착제 이름**: "butadiene rubber binder (Mn ~ 250,000, NBR, Kumho Petrochemical)" (p.9) — 'butadiene rubber' 와 'NBR' 이 한 구절에 같이 있다.
21. **㉑ Table S12 의 92 wt% 3 C · 5 C 행**: 출처 시험이 없다. 삼봉 전극의 율 시험 (Fig. 5b · S38–S41) 은 1.5 C 까지다. Table S13 에도 삼봉 3 · 5 C 율 시험 행이 없다.
22. **㉒ 2D DEM 의 단서로 인용한 그림**: 본문 p.2 는 2D DEM 의 한계 ("rather than to predict absolute 3D porosity or tortuosity values") 근거로 Supplementary Figs. 3 and 4 를 든다. 그러나 두 그림은 **SEM 영상 2D τ vs 3D 모형 τ** 비교이고 DEM 결과가 아니다.
23. **㉓ 율 시험 순서**: Methods 는 "sequentially increased from 0.5 C to 1 C, 3 C and 5 C, with each C-rate maintained for five consecutive cycles" (p.9) 라 쓴다. Fig. 2a 는 앞에 0.1 C (≈2 사이클), 끝에 0.5 C 복귀 (5 사이클) 가 더 있다. 92 wt% 의 복귀 구간 용량 감소 (≈183 → 125) 는 본문에 없다.

### 14c. 원문이 스스로 밝힌 한계 (그대로 옮김)
- 2D 단면 지표는 3D 위상을 정하지 않는다 → 상대 비교용 (SI p.15).
- 76 · 84 wt% 에서는 탄소가 SE 영역에 들어가 τ 가 약간 과소추정될 수 있다 (SI p.16).
- 상수 확산계수를 썼다 (SOC 의존 무시 · SI p.18).
- DEM 은 SE 압력 변형을 풀지 않는다 → 절대 충전 밀도 · τ 에 영향 (SI p.22).

---

## 15. 기법 용어 미니사전

| 용어 | 이 논문에서의 뜻 (원문 정의가 없으면 '일반 용어' 로 표시) |
|---|---|
| tortuosity factor τ | Eq. 10 τ = ε_SE·D_bulk/D_eff. SE 상만 남긴 영상에서 Laplace 식을 FD 로 풀어 구한다 (Porespy). 기하적 경로 길이비가 아니라 **유효 수송 감소율에서 부피 분율을 뺀 값** 이다. |
| w/ void · w/o void (actual · ideal) | 분할 영상 그대로 (실제) vs **void 화소를 SE 로 바꾼 가상 구조** (이상). |
| digital twin | 단면 SEM 을 분할한 상 지도와, 그것을 형상으로 바꾼 2D 모형 영역. |
| AM coverage R_cov | Eq. 8. 입자 둘레 중 void 와 닿지 않은 비율 (§14 ⑦). |
| line intercept (절편 길이) | 격자선이 같은 상을 연속으로 지나는 길이 (Eq. 9). SE 가 짧으면 조각화로 해석한다. |
| packing density (DEM) | 2D DEM 정지 상태의 고체 분율. 정의 모호 (§14 ⑭). |
| wall · wedging · loosening effect | 입자 충전 이론의 개념 (원문 인용 ref 22 · 31). 이 논문에서는 도식 (Fig. 4a,b) 뿐이고 계수 · 정의식은 없다. 일반 용어로는 큰 입자 · 벽 근처에서 작은 입자의 충전이 흐트러지는 것 (wall), 작은 입자가 큰 입자 사이에 끼어 간격을 벌리는 것 (wedging), 큰 입자가 작은 입자 무리를 성글게 하는 것 (loosening) 을 가리킨다. |
| neck blocking / neck opening | 원문 용어. AM 입자 사이 목 (좁은 틈) 이 막혀 기공이 남는 것 / 큰 입자를 섞어 목이 열리는 것. |
| Furnas dip (일반 용어 · 원문에 없음) | 이봉 · 다봉 혼합에서 작은 입자 분율에 따라 공극률이 최소 (충전 밀도 최대) 를 보이는 현상. 이 카드의 대조 축 이름. |
| PBD (Position-Based Dynamics) | 원문의 DEM 이름. 서술된 식은 중력 속도 갱신 + 충격량 충돌 (Eq. 28–31) 이다. 위치 투영 단계는 서술이 없다. |
| RSA (Random Sequential Adsorption) | 겹치지 않게 무작위로 하나씩 놓는 초기 배치법. |
| 반발 계수 e · 마찰 μ | 충돌 뒤 상대 법선 속도 비율 (0.02) · 접선 충격량 상한 비 (0.05). |
| geometric infilling | DEM 뒤 1 μm SE 원판을 틈에 반복 배치해 void < 3 % 를 만드는 단계. 겹침 허용 90 % / 98 %. |
| SAHI | 고해상 영상을 겹치는 조각 (overlap 0.4) 으로 잘라 작은 물체 검출을 돕는 추론법. |
| SAM 3 | 상자 프롬프트를 받아 마스크를 그리는 분할 기초 모델. |
| 과전압 분해 | 단자 과전압을 전자 · 이온 (양극 · 분리막) · 전하 이동 · 확산 몫으로 나누는 것 (Eq. 19–27). |
| DC 분극 (이온 전도도) | Li\|LPSCl\|복합\|LPSCl\|Li 대칭 셀에 정전류 200 μA 를 흘리고 분리막 몫을 빼는 법 (Eq. 1). |
| WIP | 온간 등방 가압 (80 °C · 500 MPa · 10 min). 파우치 성형에 썼다. |
| N/P | 음극/양극 용량비 (LTO 풀셀 ≈1.1). |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- **`schwietert2020_redox_activity_vs_electrochemical_stability` (원문 ref 36)**
  - 이 논문은 ref 36 을 ref 35 와 함께 다음 문장에만 쓴다: "After 300 cycles, the amount of Li2Sn-related species increased, indicating gradual interfacial evolution during extended cycling35,36." (p.7).
  - 근거는 XPS S 2p 의 Li₂Sₙ 성분 증가 (정성 · Fig. S53) 다. 전위 수치 (2.24 V 등) 는 인용하지 않는다.
  - 운전 창은 Li–In 1.9–3.7 V (≈2.52–4.32 V vs Li [카드 산술 +0.62 V]) 다.
- **ref 33 (Tan 2019) · ref 34 (Walther 2020)**: "X-ray photoelectron spectroscopy showed the formation of P2Sx and Li2Sn species after 30 cycles, indicating solid electrolyte oxidation33,34" (p.7). litdb 카드 유무는 이 실행에서 확인하지 못했다.
- **충전 · 미세구조 계열 (ref 6 Shi 2020 · ref 8 · 9 Naik · ref 11 Schlautmann 2023 · ref 25 Sharma 2025 · ref 22 · 31 Kwan · Wong)**: 이 논문은 이들을 서론의 배경 인용으로만 쓴다. 수치를 가져다 쓰지 않는다. 카드가 있으면 "Nam 2026 이 2D DEM 역설계 + SEM 디지털 트윈으로 92 wt% 를 다룸 · 해석적 충전 모형 계수는 쓰지 않음" 을 역참조로 달 수 있다. 카드 존재는 메인 세션이 INDEX 로 확인한다.
- **ref 26 (Nam 2025 리뷰 · 같은 제1저자)**: 카드가 있으면 이 논문이 그 리뷰의 '불균일성 진단' 을 실증한 후속이라는 계보를 단다.

<!-- 끝 보고
slug: nam2026_particle_packing_theory_assb_composite_electrode
크롭 72 장 (본 것 8 / 안 본 것 64)
  · 본 것: fig_1 (f 만) · fig_2 · fig_4 (c–g) · fig_S1–S5.
  · 안 본 것: fig_S6–S56 51 장 (크기 상한 · document 쪽 그림으로 읽고 [판독·쪽그림] 으로 표시) · tab_S1–S13 13 장 (PDF 글 층).
  · Fig. 3 · Fig. 5 는 크롭이 없다 (추출기 경고 p5 · p8) → 쪽 그림으로 읽었다.
핵심 값
  · 92 wt% (AM-4 + SE-1) 2D τ 19.0±3.8 → 삼봉 (9+4 μm 70:30) 8.5±1.1. void 9.4 → 5.4 %. 밀도 3.38 → 3.49 g cm⁻³ (Table S8 · p.6).
  · 3 C 과전압 0.62 V 중 cathode ionic 67.9 % (기공 지우면 0.35 V · 22.2 %) (Fig. 3j).
  · 2D DEM 채택점 ≈(90.0 %, τ ≈9.3) · Table S11 90.04 %. 단일 4 μm 92 wt% ≈(87.0 %, τ ≈6.5) [판독] → DEM τ 순위가 실험과 반대.
  · 10.3 mAh cm⁻² = 52.7 mg cm⁻² · 0.1 C 형성 사이클 · 60 °C.
원문 내부 불일치: 23 건 (§14b)
  · 대표: Table S2 30 MPa vs Table S13 60 MPa.
  · Table S4 'Current density (mAh cm⁻²)' 열 이름 · 80 wt% 값 (8.6 vs 8.85).
  · 측정 밀도 기공 ≈18–20 % vs SEM void 5.4–9.4 %.
  · Eq. 8 coverage 가 AM–AM 접촉을 SE 로 셈.
  · Table S7 SE IoU 0.767 vs Dice 역산 0.753.
  · 이론 724.5 < 실측 785.1 Wh kg⁻¹.
  · ref 41 (2023) vs SI S3 (2024).
  · AM-9 9.4 vs 9.3 μm.
  · '2.9 mAh cm⁻²' 명목값 (실제 ≈2.1).
남은 [미확인]
  · DEM Δt · 입자 질량 · 입자 수 · micro-gap ε · 화면 점 반복 수.
  · 3D 모형 (Fig. S3–S6) 생성법.
  · XRM 다공도 · EIS 맞춤값 · XPS 성분비 수치.
  · σ_CAM · α_a/α_c · 전극 · 분리막 두께.
  · 'packing density' 정의.
못 한 것
  · fig_S6–S56 크롭은 첨부되지 않아 쪽 그림 판독만 했다 (해상도 한계 · 오차 큼).
  · 부속 Sup2 (.zip) · Sup3 (.txt) · GitHub 코드를 보지 못했다.
  · INDEX · comparison · properties · talk 대기열 · 커밋은 하지 않았다 (메인 세션).
  · 다른 litdb 카드 대조를 하지 못했다.
INDEX 행 제안: | nam2026_particle_packing_theory_assb_composite_electrode | Nam · Shim … Choi · Cho · Yoo, Nat. Energy 2026 | NCM955 / Li6PS5Cl 92 wt% 복합 양극 · SEM 디지털 트윈 (YOLOv11+SAM 3) · 2D DEM 역설계 삼봉 9+4 μm (70:30) · τ 19.0→8.5 · 10.3 mAh cm⁻² (0.1 C · 60 °C) · DEM 은 void <3 % 채움 (τ 순위 실험과 반대) | exp + 2D DEM + COMSOL | ✅ |
comparison_vs_ours 에 넣을 점
  · 축 A (이온): 92 wt% 에서 실측 σ_eff ≈21 배 감소 (76→92 · 30 °C) · τ 2D 19 / 3D ≈13 / 역산 ≈47 → 고 AM 영역은 미세구조가 1 차. 우리 modelc/comp1 D 비 2.6 배 (MLIP-MD 600 K) 와는 차수 비교만.
  · 축 C (기계): 저자 명시 결손 = 황화물 SE 압력 변형 미해결 → 우리 C_ij · B₀ (relaxed-ion) 가 압력 분해 DEM 의 탄성 입력 후보 (소성 제외).
  · 축 B① (산화): Li–In 1.9–3.7 V (≈2.5–4.3 V vs Li) 운전에서 XPS P₂Sₓ · Li₂Sₙ (정성) — 우리 onset 2.256 V 보다 높은 전위라 정성적 모순 없음 · 수치 대조 아님.
  · DEM 방법 원전 블록 (🔧): 2D PBD + 기하 채움 · e 0.02 · μ 0.05 · g ≈100 g₀ · 작은 분율 10–90 % 단조 감소 (Furnas 극대 없음) · SE 부피 ↑ → 충전 ↑.
-->
