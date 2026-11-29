<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `gyulai2023_dry_electrode_calender_powder_premixing_homogeneity`
본 카드 (꼴) = chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed.md. 이 논문은 DEM 계산이 아니라 혼합·전단·롤 성형·셀 시험을 이은 실험이다.
쪽 표기: 본문 PDF p.1–13 = 인쇄 5122–5134 (인쇄 쪽 = 5121 + PDF 쪽); SI p.1–6 = S-1–S-6.
[인쇄] = 본문·표·캡션·그림 안 글자. [판독] = 첨부 크롭의 눈금과 점·선 중심을 눈으로 대조한 근삿값(방법·오차는 해당 표 머리). [판독 · 쪽 그림 (크롭 아님)] = SI PDF 쪽 영상에서 읽음. [카드 산술] = 출처 값으로 식에 따라 계산. [미확인] = 받은 본문·SI에서 찾지 못함. 저자 해석과 카드 제안은 측정값이 아니다.
첨부로 본 크롭: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_6.png, fig_7.png, fig_8.png, fig_9.png, fig_10.png, fig_11.png.
첨부 안 되어 별도 크롭으로 안 본 것: fig_S1.png–fig_S8.png (SI 캡션·쪽 영상으로 확인, S8 수치는 쪽 그림 판독); tab_1.png, tab_2.png (본문 p.3·10 표의 글로 읽음). 손 크롭·다시 자른 것 없음. -->

# 예비 혼합에서 첨가제 덩어리를 깨는 것과 활물질 표면에 고르게 재분배하는 것은 다르다 — NMC622 건식 양극에서 둘 다 이룬 혼합물은 고하중 내부마찰이 낮고 자립막 성형 창이 넓으며 3C 용량이 가장 높지만, 중간 혼합물은 분말 비저항이 낮아져도 전극 균열과 낮은 초기 용량이 남는다 — Gyulai · ACS Applied Energy Materials · 2023

> slug `gyulai2023_dry_electrode_calender_powder_premixing_homogeneity` · DOI `10.1021/acsaem.2c03755` · type `실험 — 건식 단계 혼합 / 분말 비저항·링 전단 / 차속 열간 2롤 성형·라미네이션 / SEM·EDS / Li 반쪽전지·흑연 완전전지` · PDF `71c50c8f-103._Dry_electrode_manufacturing_in_a_calender_the_role_of_powder_premixing_for_electrode_quality_and_electrochemical_performance.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Dry Electrode Manufacturing in a Calender: The Role of Powder Premixing for Electrode Quality and Electrochemical Performance
> **저자 · 소속**: Andreas Gyulai\*, Werner Bauer, and Helmut Ehrenberg — Karlsruhe Institute of Technology KIT, Institute for Applied Materials (IAM), 76344 Eggenstein-Leopoldshafen, Germany (\*교신; 이름·순서 p.1, 소속 p.11 및 SI S-1). *ACS Applied Energy Materials* **6** (10), 5122–5134 (2023), DOI `10.1021/acsaem.2c03755`.
> **이웃 카드 (링크만)**: [`kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation`](kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation.md) · [`nam2026_dpe_microstructure_review`](nam2026_dpe_microstructure_review.md)
> **절대값 전이**: 안 된다 — 용융 가능한 PVDF·탄소를 넣어 뜨거운 차속 롤에서 만든 액체전해액용 다공질 양극이다. 분말층의 벌크 마찰은 입자쌍 마찰이 아니며, 롤 선하중은 금형 압력이 아니다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**혼합 품질은 ‘덩어리가 얼마나 깨졌나’와 ‘깨진 첨가제가 어느 입자 접점에 놓였나’를 따로 보아야 한다.** 중간 강도 혼합물(MIM)은 약한 혼합물(LIM)보다 훨씬 잘 통전하지만, 바인더가 부족한 구역이 남아 저율 용량은 오히려 작다. 강한 혼합물(HIM)에서야 낮은 분말 비저항·넓은 성형 창·높은 저율 및 고율 용량이 함께 나타난다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 예비 혼합의 효과를 롤에 넣기 **전**에 구별할 수 있나? | 같은 배합에서 LIM → MIM → HIM의 압축 분말 비저항은 **1793 → 226 → 135 Ω·cm**. SEM에서 LIM은 덩어리가 남고, MIM은 일부 표면에 몰리며, HIM은 여러 활물질 표면에 작은 첨가제가 분포한다. | [인쇄] p.4–5, Fig. 2; SI S-2–S-4 |
| 잘 섞으면 늘 마찰이 작아지나? | 아니다. 실온 벌크 전단에서 HIM의 내부마찰계수는 5 kPa에서 약 **0.97**로 세 혼합물 중 가장 크고, 150 kPa에서는 약 **0.70**으로 가장 작다. 균일하게 놓인 PVDF가 고하중 접점에서 전단을 돕는다는 것이 저자 해석이다. | 압력 [인쇄], 계수 [판독] p.4–6, Fig. 3; 판독 폭 §3 |
| 롤 품질을 무엇으로 보았나? | 자립막의 성립 여부, 가공 **중** 길이별 롤 간극, 나온 시트의 두께를 별개로 쟀다. Fig. 4 기호대로 세면 성공 조건이 **8 / 10 / 11개**(각 12조건)다. 뒤 본문의 LIM 한 조건과 충돌한다. | [카드 산술] p.6, Fig. 4; p.6–7, Fig. 5–6, §11 |
| 품질 변화가 셀까지 이어지나? | Li 대비 C/20에서 LIM / MIM / HIM / NMP = **160 / 145 / 169 / 169**, 3C에서 **40 / 58 / 70 / 49 mAh/g**. MIM과 LIM의 순위가 뒤집힌다. | [인쇄] p.9–10, Fig. 10 |
| 어느 모델에 유용한가? | 접촉망 수송 쪽에는 **같은 조성·다른 접촉 배치**의 실험 대조가 있다. 입자 소성 형상·응력장·Heckel·탈압 곡선은 없다. | p.2–11, Fig. 2, 7–11, Table 2 |

⛔ 3C 차이를 필라멘트 하나의 효과로 읽지 않는다. 두께·로딩·공극률도 달라졌고, 건식과 습식의 집전체 전처리도 다르다. 전극 단면의 균열은 **활물질 입자 자체의 파괴율**이 아니다.

## 0-1. ★ 고른 의도 대조

후보 표 N-103의 의도: *건식 공정 · 믹싱 — “예비 혼합 → 캘린더 품질” · nam2026_dpe_microstructure_review 가 인용 (ref 112)*.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 건식 공정 · 믹싱 | **채움** | NMC622 / PVDF / CB / 전도성 흑연 = **93.5 / 3 / 2.5 / 1 wt%** 고정. 투입 순서·단계당 시간은 같고 행성 믹서 공전 속도를 달리했다. 용매를 쓰지 않는 것은 건식군이며 NMP군은 대조군이다. [인쇄] p.3, Table 1 |
| 예비 혼합 → 캘린더 품질 | **채움** | 성형 전 SEM·하중하 비저항·실온 링 전단 → **180 °C, 230 N/mm** 롤에서 자립막·동적 간극 → 성형 후 두께, 라미네이션 후 단면·셀. 시험 전극의 LIM / MIM / HIM 두께 **86.9 / 81.7 / 72.1 µm**, 공극률 **0.35 / 0.34 / 0.30**. 진밀도 기준이나 하중하 공극 측정은 제시하지 않는다. [인쇄] p.3–10, Fig. 2–8, Table 2 |
| `nam2026…`가 ref 112로 인용; `kim2026…`에도 서지가 있음 | **인용 경로는 제공된 후보 표 기록** | b01 L274·L532, b17 L424의 대상 서지는 이 원문의 저자·제목·연도·쪽과 일치한다. 이 줄들의 실제 본문·2차 인용 수치는 제공되지 않았다. **2023년 원문으로 후속 리뷰의 인용 번호나 수치 전재까지 확인했다고 하지 않는다.** |

중복 상태: 메인 세션 기록은 DOI grep 0건, `gyulai*` 없음, 성명 검색은 두 카드의 인용뿐이며 N-103 후속 처리 줄 없음. **정본 확인 못 함 (API)**. 메인 세션 확인: 정본 papers/에 중복 카드 없음(파일 목록 · DOI · ‘Gyulai’ — 인용 카드만) [메인 세션 대조 2026-11-30].

## 1. 한 줄 요약

탄소를 풀어 놓으면 전자 통로가 개선되지만 그것만으로 자립막의 결속이 보장되지는 않는다. 이 배합에서는 PVDF까지 활물질 접점에 재분배한 분말이 차속 롤에서 더 많은 조건으로 성형되고, 가장 얇은 건식 시험 전극과 가장 높은 3C 비용량을 냈다(p.5–11, Fig. 2–11).

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Andreas Gyulai\*, Werner Bauer, Helmut Ehrenberg | *ACS Appl. Energy Mater.* **6**, 5122–5134 (2023); 호 10은 p.1 다운로드 경로 `/6/10/5122/` 및 후보 서지와 일치 | `10.1021/acsaem.2c03755` | LiNi₀.₆Mn₀.₂Co₀.₂O₂ 양극, PVDF, CB, 흑연; 건식과 동일 조성 NMP 대조 | 실제 3차원 분말·시트 실험, 2차원 SEM/EDS 단면, 전기화학; 입자 계산 아님 |

[인쇄] p.1 제목·Cite This·DOI: 접수 2022-11-28, 승인 2023-03-17, 출판 2023-05-05. SI도 동일 제목·저자(S-1). 서지 메모의 `ae2c03755 1..13`은 논문 제목이 아니다.

## 3. 핵심 수치

### 3-1. 입력은 혼합 강도, 중간 결과는 분말의 배치와 통전성

아래 rpm은 **공전** 속도다. 첫 단계에 AM(활물질)과 바인더를 함께 넣고, 다음 두 단계에서 각각 CB, 흑연을 앞의 혼합물에 **누적** 첨가한다. 각 단계 1 min, 자전 속도는 공전의 절반이다([인쇄] p.3, Table 1).

| 배합 | AM + PVDF → CB 추가 → 흑연 추가 (rpm) [인쇄] | 롤 투입 전 SEM (Fig. 2a–c, SI S-2–S-4) | 누른 분말층 비저항 (Ω·cm) [인쇄] p.5 |
|---|---:|---|---:|
| LIM | 500 → 500 → 500 | 활물질의 고유 표면이 드러나고 그 옆에 큰 첨가제 덩어리가 남는다. 덩어리 *위치*가 섞인 것과 덩어리가 *해체*된 것은 다르다. | 1793 |
| MIM | 700 → 1000 → 500 | 잘게 풀린 첨가제가 있는 입자와 거의 없는 입자가 한 시야에 공존한다. | 226 |
| HIM | 1500 → 2000 → 1500 | 여러 AM 표면에 미세한 첨가제가 분포한다. 저자도 표면의 대부분이지 전부를 덮지는 않는다고 적는다. | 135 |

- Fig. 2d 조건: **2 g**, 지름 **24 mm**, 법선력 **80 N**, 혼합물별 독립 시험 **5회** [인쇄 p.3–5]. `80/[π(0.024/2)²] ≈ 176.8 kPa`로 본문 인쇄 압력과 일치한다. 비저항비 LIM/HIM = `1793/135 ≈ 13.3` [카드 산술]. **전극 완제품의 관통 비저항이 아니다.**
- Fig. 2d 오차막대는 표준편차. [판독, p.4] y 주눈금 500 Ω·cm 기준, 막대 위아래 끝과 평균의 거리: LIM 약 **±530**(판독 오차 약 30–50), MIM·HIM은 각각 대략 **±20–35 Ω·cm**(작은 막대 판독 오차 약 10–15). LIM의 반복 간 산포가 특히 크다.
- SI S-6, Fig. S8은 **평균을 다시 낸 그림이 아니라 DC 응답 확인**이다. [판독 · 쪽 그림 (크롭 아님)] 아래 패널 x 주눈금 200 mV, 대략 50–650 mV 사이에서 전류가 LIM 약 **0.4→4.6**, MIM **6→75**, HIM **20→255 mA**로 거의 직선 증가한다(양끝 판독 오차 각각 약 0.2 / 2 / 6 mA). 오른쪽 y축의 빨간 비저항점은 대략 **2750 / 200 / 75 Ω·cm** 부근으로 거의 수평이다(각 축 주눈금 500 / 20 / 20, 오차 약 60 / 5 / 4 Ω·cm). Fig. 2d의 다섯 번 평균과 순서는 같고 절대값은 같지 않다. SI S-1은 균질성의 SEM 판정을 정성·주관적이라고 명시한다.

### 3-2. 고르게 섞인 PVDF의 마찰 효과는 하중에 따라 부호가 달라진다

Fig. 3, p.5. 법선응력 설정·실온은 [인쇄] p.4–6. 아래 계수는 [판독]: y 주눈금 0.1, 각 색 점 중심을 직선 눈금 사이에서 읽음, 약 ±0.01. **ring shear의 벌크 내부마찰**이다.

| 법선응력 | LIM | MIM | HIM | 순수 NMC622 |
|---:|---:|---:|---:|---:|
| 5 kPa | 0.89 | 0.91 | 0.97 | 0.93 |
| 50 kPa | 0.82 | 0.81 | 0.77 | 0.62 |
| 150 kPa | 0.76 | 0.79 | 0.70 | 0.59 |

**관측:** 모든 계열이 하중 증가에 따라 하강한다. HIM은 낮은 하중에서 혼합물 중 최대, 높은 두 하중에서 혼합물 중 최소다. 그러나 그 두 하중에서 **순수 NMC622보다 낮은 것은 아니다**.  
**저자 해석(p.5–6):** 저하중에서는 표면 응집·맞물림이 중요하고, 고하중에서는 거친 CB가 더하는 기계 마찰에 비해 접점에 놓인 PVDF가 전단되기 쉬워 윤활 역할이 두드러진다. PVDF 융점 약 **165 °C**는 롤 설정 **180 °C**보다 낮으므로 롤에서는 효과가 더 클 것으로 **기대**했다[인쇄 p.6]. 고온에서 같은 계수나 용융 점도를 측정한 것이 아니다.

### 3-3. 자립막 성형 지도 — 속도비의 분모와 실패 조건

빠른 롤의 표면 속도를 \(u_1\), 느린 롤의 속력을 \(u_2\)라 하면 상대속도 표시는 **\(100u_2/u_1\)**이다. 예를 들어 **5 m/min, 30%는 느린 롤 1.5 m/min** [인쇄 p.3]. ‘두 롤의 속도 차가 30%’가 아니다. 같은 \(u_1\)에서는 10%일 때 차속이 가장 크다.

Fig. 4, p.6 [판독]: 각 시험 좌표에서 ■=형성, ▽=불가를 읽었다. 이산 기호 판독으로 좌표 보간 오차는 없으며, 음영 내부 전체가 시험된 것은 아니다. 각 칸은 **형성된 속도비**.

| 빠른 롤 (m/min) | LIM | MIM | HIM |
|---:|---|---|---|
| 0.1 | 10% | 10, 20% | 10, 20, 30% |
| 1 | 10, 20, 30% | 10, 20, 30% | 10, 20, 30% |
| 3 | 10, 20% | 10, 20, 30% | 10, 20, 30% |
| 5 | 10, 20% | 10, 20% | 10, 20% |
| [카드 산술] 성공 기호 합 / 시험 좌표 수 | (1+3+2+2)/12 = **8/12** | (2+3+3+2)/12 = **10/12** | (3+3+3+2)/12 = **11/12** |

**공통 실패점**은 5 m/min·30%다. 저자는 무가압 수동 중력 공급에서 nip 재충전이 고르지 않아 시트에 구멍·공백이 난다고 해석한다(p.6). 모든 실패를 바인더 부족 탓으로 돌릴 수 없다. 반대로 LIM 5 m/min·10%는 그림과 본문의 성공/실패 기록이 엇갈린다(§11).

### 3-4. 가공 중 간극 프로파일과 가공 후 시트 두께

**Fig. 5는 HIM, 10 g 공급에서 길이별 롤 간극**이다[인쇄 p.6–7]. 간극의 최대치만 보면 같은 질량으로 얼마나 긴 시트가 나왔는지 놓친다. [판독] 아래는 선 중심·곡선 끝 기준. y 주눈금 50 µm, 오차 약 ±5–10 µm; x 주눈금 (a) 200, (b) 100 mm, 위치 오차 약 ±10–25 mm.

| 패널·고정값 | 변량 | 초반·최대 또는 평탄부 | 끝 길이·끝 간극 |
|---|---|---|---|
| Fig. 5a, 1 m/min | 10% | 약 80에서 시작, 100–500 mm 구간 대체로 115–125 µm; 후반에 낮아지며 짧은 돌기 하나 | 약 975 mm · 85 µm |
| 같은 패널 | 20% | 약 80에서 상승, 150–210 mm 부근 약 155–160 µm; 이후 하강 | 약 465 mm · 85 µm |
| 같은 패널 | 30% | 약 80에서 빠르게 상승, 90–120 mm 부근 약 195 µm; 약 220–240 mm에서 20% 곡선 아래로 | 약 315 mm · 85 µm |
| Fig. 5b, 20% | 0.1 m/min | 초반 요동이 크고 약 50 mm에서 **265 µm**까지 솟은 뒤 약 150 µm로 급락 | 약 475 mm · 80 µm |
| 같은 패널 | 1 m/min | 약 80에서 약 155–160 µm까지 상승 후 하강 | 약 465 mm · 85 µm |
| 같은 패널 | 3 m/min | 약 80에서 올라 중간부 약 120–125 µm | 약 525 mm · 80 µm |
| 같은 패널 | 5 m/min | 약 80에서 올라 약 105–110 µm; 가장 낮고 긴 평탄 구간 | 약 620 mm · 80 µm |

**Fig. 6은 측정 가능한 시트 두께**다. [판독 p.7] 빠른 롤 순서 **0.1 / 1 / 3 / 5 m/min**; y 주눈금 60 µm, 표지 중심 판독 약 ±3–6 µm. `—`는 독립적으로 읽을 점이 없음이지 두께 0이 아니다.

| 속도비 | LIM 두께 (µm) | MIM 두께 (µm) | HIM 두께 (µm) |
|---|---|---|---|
| 10%, Fig. 6a | 약 86 / 93 / 91 / 겹침 또는 미표시 | 약 117 / 98 / 97 / 83 | 약 **225** / 80 / 80 / 80 |
| 20%, Fig. 6b | — / 122 / 118 / 91 | 약 139 / 117 / 114 / 96 | 약 **116** / 106 / 94 / 82 |
| 30%, Fig. 6c | — / 275 / — / — | — / 198 / 118 / — | 약 268 / 177 / 103 / — |

[인쇄 p.6–7] 저자는 5 m/min·10%에서 세 혼합물이 **약 80 µm**로 접근한다고 적었다가 LIM의 실패도 서술한다. **보다 분명한 예외**는 HIM 0.1 m/min·10%다. 같은 절대속도에서 전단이 더 약할 20%보다 훨씬 두껍다. 저자에 따르면 재현되었지만 원인은 찾지 못했다. 간극과 시트 두께의 차이를 탄성 되돌아옴으로 역산할 수 없다.

### 3-5. 성형 후 단면과 시험 전극의 질량·공극

- **SEM, Fig. 7, p.8**(눈금 2 µm [인쇄]): LIM에는 첨가제 밀집부와 빈 곳, MIM에는 더 작은 응집체와 드문 필라멘트, HIM에는 AM 사이를 가로지르는 필라멘트 묶음이 보인다. 저자는 열간 전단으로 전단면을 따라 PVDF가 늘어나며, 수십 nm에서 µm급 묶음까지 있고 CB가 부착한다고 해석한다(p.7). NMP 단면에는 첨가제로 채워진 공간과 비어 있는 큰 공극이 공존한다. **혼합 직후 PTFE 섬유화를 보여 주는 그림이 아니다.**
- **EDS, Fig. 8, p.9**(눈금 10 µm [인쇄]): LIM에서 C가 강하고 F는 약한 덩어리와 두 신호가 모두 약한 공간이 보인다. MIM은 큰 C 집중부가 작아지지만 빈 구간이 남는다. HIM은 C·F가 더 많은 AM 외곽을 따라간다. NMP는 F가 비교적 고르지만 C가 약한 구역이 남는다(p.8–9). C 단독은 CB 전용 표지가 아니다(PVDF·흑연도 C를 포함); 상대적 F 신호 및 SEM과 같이 본 해석이다.
- **SI S-5–S-6 쪽 영상**에서 Fig. S4의 LIM 국부 밀집, Fig. S5의 MIM 벌크를 가로지르는 벌어진 틈, Fig. S6의 HIM 입자 사이 필라멘트, Fig. S7의 NMP 단면을 더 넓은 시야로 볼 수 있다. **관측**은 MIM 전극의 균열이다. 바인더 결핍 → 낮은 응집력 → 캘린더 응력으로 균열 → CBD(carbon binder domain)와 일부 AM의 전기적 단절은 **저자의 기전 설명**(p.9–10)이지, 단절 AM 질량을 따로 잰 결과가 아니다.

**시험 전극** [인쇄 p.10, Table 2, 캡션 전극 종류당 5셀 평균]. 공극률은 무차원 분율, 로딩은 **AM만**의 면적질량이다.

| 전극 | 두께 (µm) | 공극률 | AM 로딩 (mg/cm²) |
|---|---:|---:|---:|
| LIM | 86.9 ± 6.7 | 0.35 ± 0.02 | 22.3 ± 1.3 |
| MIM | 81.7 ± 1.4 | 0.34 ± 0.01 | 21.4 ± 0.8 |
| HIM | 72.1 ± 4.4 | 0.30 ± 0.02 | 20.1 ± 1.2 |
| NMP-based | 63.5 ± 0.1 | 0.30 ± 0.01 | 17.5 ± 0.1 |

HIM은 **건식 중** 가장 얇고 조밀하다. NMP는 더 얇고 로딩이 작으며, HIM과 **표시 정밀도에서 같은 평균 공극률**이다. Fig. 6의 자립 시트, Fig. 5의 간극, Table 2의 셀용 전극을 한 두께 데이터셋으로 합치지 않는다.

### 3-6. CV — 피크 위치와 피크 높이는 다른 관측량이다

Fig. 9, p.10; 해석 p.8. 저속에서 Ni 산화환원 피크 약 **3.73 V**는 [인쇄]; 고전압 쪽 어깨를 Ni²⁺/Ni³⁺와 Ni³⁺/Ni⁴⁺ 두 단계로 해석한다. 아래는 [판독]: 곡선의 위·아래 극값 중심을 읽음. x 주눈금 0.2 V, 약 ±0.01–0.02 V. 전류 주눈금 (a) 0.5, (b) 2 mA, 판독 오차 약 ±0.04, ±0.2 mA. **y축은 mA이지 mA/g가 아니다.**

| 계열 | Fig. 9a, 0.017 mV/s: 산화 / 환원 전류 (mA) | Fig. 9b, 0.17 mV/s: 산화 (V, mA) / 환원 (V, mA) |
|---|---|---|
| LIM | 약 +1.15 / −0.70 | (3.93, +6.7) / (3.58–3.59, −4.5) |
| MIM | 약 +1.29 / −0.76 | (3.90, +7.9) / (3.60–3.61, −5.4) |
| HIM | 약 +1.18 / −0.72 | (3.91, +7.6) / (3.60, −4.9) |
| NMP | 약 +1.09 / −0.66 | (3.88–3.89, +6.6) / (3.60, −4.5) |

(a) 네 곡선 모두 저전압 끝에서는 거의 0, 환원 극값은 약 3.70–3.71 V에 모인다. (b)는 피크가 넓어지고 산화·환원 전위가 벌어진다. LIM 산화 피크가 오른쪽으로 밀리고, MIM과 HIM은 LIM·NMP보다 피크 전류가 크다. **덜 균질하면 언제나 과전압이 낮다**는 일반식은 이 그림에 맞지 않는다. MIM의 전기 경로 개선과 MIM의 낮은 초기 용량은 양립한다.

### 3-7. Li 대비 rate 시험 — 시작 용량과 고율 잔존율을 분리

C/20 및 3C 대표 비용량은 §0의 **본문 인쇄값**이 우선이다. 아래는 Fig. 10, p.10의 **각 구간 내 변화** [판독]; 순서는 LIM / MIM / HIM / NMP. 색 점 중심의 구간 첫쪽→끝쪽, y 주눈금 50 mAh/g, x 주눈금 10 cycle, y 오차 약 ±2–4 mAh/g(겹치는 점은 범위로 표시).

| 구간 [인쇄 p.4, Fig. 10] | 방전 비용량 특징 (mAh/g) |
|---|---|
| C/20 → C/10 | C/20에서 HIM·NMP가 위, MIM이 아래. C/10 끝은 약 **155 / 142 / 165 / 162**. 특히 MIM 음영이 넓다. |
| 첫 C/2 | 약 **131→127 / 128→125 / 149→145 / 149→146**. HIM과 NMP는 거의 겹친다. |
| 1C | 약 **108→104 / 115→111 / 132→127 / 132→128**. MIM이 LIM보다 높아진다. |
| 2C | 약 **82→77 / 96→91 / 110→104 / 99→89**. MIM·NMP 순위가 접근·교차한다. |
| 3C | 약 **42→40 / 61→55 / 74→68 / 51→48**. 본문 대표값은 **40 / 58 / 70 / 49** [인쇄 p.10]; 모든 점이 그 값이라는 뜻이 아니다. |
| C/2 복귀 | 약 **123 / 121 / 139 / 140** 부근으로 다시 올라와 비교적 평탄. 고율에서의 용량 감소 전체가 비가역 손실은 아니다. |

[카드 산술, p.9–10 인쇄 대표값] 3C/C/20 = LIM `40/160 ≈ 25%`, MIM `58/145 ≈ 40%`, HIM `70/169 ≈ 41%`, NMP `49/169 ≈ 29%`. **절대 3C 용량은 HIM이 최고이나 시작값으로 나눈 유지율은 MIM과 HIM이 가깝다.** 저자도 탄소 탈응집이 이 둘의 rate 능력에 크게 작용한 것으로 해석한다. NMP의 열세는 건식용 CB:PVDF 비를 그대로 쓴 비교라는 한정이 붙는다. 건식 각 5셀, NMP 2셀 평균[인쇄 Fig. 10 캡션]; Table 2의 시편 수와 구별한다.

### 3-8. 흑연 대비 장수명 — 초기 순위보다 감소량에 주목

[인쇄 p.4·11, Fig. 11] 별도 흑연 완전전지, 건식 각 **2셀 평균**, NMP **1셀**. 1C 대칭 **49회 + C/20 1회** 반복, CCCV 종료전류 C/20, **800 cycle**. rate 시험의 1C 충전 종료전류 C/2보다 더 깊이 충전하므로 두 시험의 1C 절대값을 붙이지 않는다.

| 계열 | 저자가 적은 시작값 / 약 800회 손실 (mAh/g) [인쇄 p.11] | Fig. 11의 통상 1C 궤적: 초반 → 약 400 → 말기 (mAh/g) [판독] |
|---|---|---|
| LIM | 120 / 14 | 약 120 → 109 → 105–106 |
| MIM | 149 / 15 | 약 144–146 → 130 → 122–124 |
| HIM | 145 / 18 | 약 148–150 → 137 → 129–131 |
| NMP | 143 / 36 | 약 143 → 123–125 → 104–108 |

[판독 p.11] y 주눈금 50 mAh/g, x 주눈금 200 cycle; 시작부 겹침·선 폭을 고려해 y 약 ±2–4, x 약 ±10 cycle. 정기적인 위쪽 돌기는 저율 검사점이라 통상 1C 선에서 제외했다(예: HIM 검사점 약 160에서 말기 약 142 mAh/g). NMP는 처음엔 건식 상위군에 가깝지만 말기에는 LIM과 비슷해진다. **건식끼리의 감소가 비슷하다**는 관측은 있으나, 필라멘트가 장수명 열화를 막았다거나 PVDF를 용해한 것이 NMP의 추가 열화를 일으켰다는 증거는 아니다. 시작값의 MIM/HIM 순서는 본문과 그림이 어긋난다(§11).

## 4. ★ 방법

### 4-1. 시편·장치·경계조건

| 작업 | 원문 조건 [인쇄] | 무엇을 통제·측정했는가 |
|---|---|---|
| 재료·집전체 (p.3) | HED NMC622 (BASF), KYNAR HSV900 PVDF (Arkema), Super C65 및 KS6L (Imerys). 건식은 **17 µm** precoated Al (En’Safe, Armor; sub-micron 바인더·도전 탄소층). 습식은 primer 없는 Al. 질량분율 §0-1. | 건식 라미네이션의 접착·전기 접촉을 primer가 돕는다. 두 공정의 집전체까지 같지는 않다. |
| 건식 혼합 (p.3, Table 1) | Thinky ARV-310 행성 믹서, 단계·rpm·시간 §3-1. 흑연은 마지막에 첨가. | 저자는 판상 흑연을 전단 보조 및 장거리 전도 경로 성분으로 설명한다. 흑연만 바꾼 대조는 없다. |
| 자립 시트 (p.2–3, Fig. 1) | GK-300 L (Saueressig), 롤 지름 **200 mm**, **180 °C**, 선하중 **230 N/mm**, 평균 공급 폭 **80 mm**. 수동 wedge가 최소 간극 **80 µm** 이하로 닫힘을 막는다. 반대 회전, 차속 조건 §3-3; 매 혼합물·조건에 **10 g** 수직 수동 공급. 시트 약 **100 mm 폭 × 500 mm 길이**. | 중력·롤 표면 마찰로 공급. 최소 간극은 고정 두께 명령이 아니다. 재료압이 유압을 이기면 가동 롤이 물러나 간극이 열린다. |
| 라미네이션 (p.3) | 자립막에서 **14 mm** 디스크를 펀칭해 precoated Al에 두 번째 패스로 붙임. 온도·선하중 유지, 양 롤 **0.1 m/min** 동속, 최소 간극은 Al + 전극 두께 합보다 **3 µm** 작게 설정. | 첫 차속 성형과 두 번째 동속 접합을 구분. |
| NMP 대조 (p.3) | 같은 Thinky에서 PVDF/NMP 용액+CB → AM+흑연 → **15 min** 추가 균질화·NMP 점증, 고형분 **70 wt%**. KTF-S (Matthis)로 plain Al에 **0.2 m/min** 코팅, **80·120 °C** 두 건조 단계, GKL400으로 공극률 약 **30%**까지 압연. | 습식은 먼저 다공질 층을 만들고 뒤에 조밀화; 건식은 분말에서 막을 **형성**하는 것이 첫 패스 목적이다. |
| 분말 비저항 (p.3–5, Fig. 2d, Fig. S8) | 절연 고분자 실린더 안 **2 g**, 구리 피스톤 상하 접촉, **24 mm·80 N**, ZwickiLine으로 가압. 누른 층 높이와 피스톤 사이 저항(Fluke8842A), 독립 **5회**. DC 분극의 선형성 확인. | 하중을 유지한 분말층 측정. 실린더 내벽 마찰시험이나 탈압시험이 아니다. 높이의 개별 수치는 미제시. |
| 분말 유변학 (p.4–6, Fig. 3) | Jenike/Schulze 계열 자동 ring shear cell **RST-01**, **실온**, 압밀응력 **5·50·150 kPa**. 각 조건에서 법선하중을 바꾸어 yield locus 반복 측정 → effective flow curve의 각 → 내부마찰각·계수. | 선행 압밀 조건과 전단 응답을 통해 얻는 벌크 유효계수. 전단 셀의 개별 접촉력이나 롤–분말 벽마찰은 측정하지 않았다. |
| SEM·EDS (p.3; SI S-1) | Zeiss Supra 55 FE-SEM. EDS Ultim Extreme SDD (Oxford Instruments) **4 kV**. 단면은 EM TIC3X (Leica), Ar 이온 **6.5 kV, 3 mA**로 가공. | 분말은 여러 시야·배율, 전극은 라미네이션 후 단면. 면적 피복률·3D 연결성의 수치 분할은 없음. |

**롤 영역의 의미**(Fig. 1, p.2): \(u_1\geq u_2\). feed zone(\(\alpha_F\))에서 입자–롤 마찰이 분말을 물려 넣고 차속이 층 내 전단을 만든다. nip zone(\(\alpha_N\))에서는 압축이 지배한다. 저자는 얇고 다공성인 자립막에는 전단 영역을 늘리고, 필요한 결속만 얻는 수준으로 압축 영역을 줄이는 설계를 제안한다. 영역각, 국부압력 \(P_M\), 유압 \(P_H\)의 수치 실측은 없다. [카드 산술 p.3] 선하중에 평균 공급 폭을 곱하면 `230 N/mm × 80 mm = 18.4 kN` 상당의 **힘**일 뿐, 접촉 호 길이·압력 분포 없이 MPa가 되지 않는다.

### 4-2. 전기화학 시험의 분모·시간표

- [인쇄 p.4] 셀용 전극 지름 **12 mm**, 진공 **80 °C·24 h** 건조(VDL23). Ar 글러브박스 MB 200B, CR2032, Whatman GF/C 유리섬유 분리막 지름 **16.5 mm**, LP30 **200 µL**, Li 디스크 두께 **1.5 mm**. MSK-110으로 **51.7 bar** 크림핑 후 **24 h** 휴지. **크림핑 압력은 분말 성형 압력이 아니다.** 전해액의 질량당 환산은 §11.
- [인쇄 p.4] MPG2, **25 °C·3.0–4.2 V**, NMC622 기준 **175 mAh/g**로 C-rate 설정. 형성 **0.05C 2회**, **0.1C 3회**, 이어 방전 **0.5C, 1C, 2C, 3C, 0.5C** 각 10회. 1C까지 충·방전 대칭, 그보다 높은 방전율에서는 충전은 1C. 0.5C 이상 CCCV 충전 종료전류는 해당 충전율의 **50%**.
- [인쇄 p.4] 흑연 상대극은 **1:1.2 balanced**, 먼저 rate 시험 후 §3-8 장수명 일정. Li 상대 rate 시험의 셀 수와 다르다.
- [인쇄 p.4] CV는 같은 전압 창·온도에서 **6 h** 휴지 후 **0.017 mV/s 2회, 0.034 mV/s 3회**, 이어 **0.17, 0.68, 3.4 mV/s**에서 각 10회. 각 step response의 **마지막 50%**로 전류를 산출. Fig. 9에는 이 중 두 scan rate만 실렸다.

### 4-3. DEM·MPM 자료로 읽을 때의 네 질문

| 질문 | 원문 문장·위치 | 판정 |
|---|---|---|
| (i) 강체 구·점접촉 DEM 한계를 직접 말하는가? | “Additionally, the pressure buildup in solid particulate systems is generally inhomogeneous due to the multitude of point contacts, leading to electrodes with very inhomogeneous thickness and density profiles.” (p.2) | **아니다.** 실제 분말의 불균일한 압력 전달 설명이다. DEM의 허용 겹침·독립접촉 근사의 파탄 밀도를 논한 문장이 아니다. |
| (ii) 입자 소성·큰 변형 계산의 어려움과 우회·비용은? | “The calculation of the friction conditions and the resulting feed and nip zone angles can be approximated using numerical methods and simplifications … but often lack the precision due to the multitude of parameters, which are difficult to quantify.” (p.2, 중간 참고번호 생략) | 마찰·영역각에 들어가는 매개변수의 식별 난점만 언급. **입자 소성 계산은 하지 않았다.** 계산 접촉법칙·연화·피팅 수·격자·입자 수·시간·비용 없음. |
| (iii) 차원과 전이는? | “Cross sections of the electrodes were prepared with an ion-beam mill” (p.3); “Determination of mixture homogeneity is done qualitatively, thus it is subjective.” (SI S-1) | 실물 벌크·시트에서 얻은 2D 단면이다. 2D 계산도 2D→3D 환산·검증도 없다. |
| (iv) 압력을 뺄 때를 측정했는가? | “The height of the compressed powder bulk was recorded” (p.3–4); “the absolute values of these quantities can be significantly different; therefore, both have to be considered individually.” (p.6, 간극과 전극 두께) | **아니다.** 누른 분말의 높이, 롤 통과 중 간극, 이후 시트 두께를 구별했다. 같은 시편점의 제하 하중–변위·잔류 압흔·회복량은 없다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | p.2 수직 공급, 두 롤의 표면속도, feed/nip 각도 정의 | 고정 최소 간극과 하중으로 열린 실제 간극 구별 |
| Fig. 2 · `fig_2.png` | p.4 혼합 후 SEM 및 압축 분말층 비저항·반복 산포 | 덩어리 해체와 입자별 재분배를 전기 측정에 연결 |
| Fig. 3 · `fig_3.png` | p.5 실온 법선응력별 벌크 전단계수, 순수 AM 포함 | 하중에 따라 혼합물 마찰 순서가 역전되는 대조 |
| Fig. 4 · `fig_4.png` | p.6 속도 쌍별 자립막 성공·실패 | 두께가 없는 실패점까지 성형 창에 포함 |
| Fig. 5 · `fig_5.png` | p.7 HIM의 길이별 가동 간극, 속도비/절대속도 별도 변화 | 일정 질량 공급에서 과도 피크와 시트 길이 분리 |
| Fig. 6 · `fig_6.png` | p.7 성형 시트 두께, 세 속도비 | 평균 추세 외에 저속 HIM의 두꺼운 예외 보존 |
| Fig. 7 · `fig_7.png` | p.8 라미네이션 후 SEM, 응집체·빈틈·필라멘트 | 단면 형상 근거와 균열의 원인 추론 분리 |
| Fig. 8 · `fig_8.png` | p.9 같은 계열의 C·F 단면 EDS | 탄소 집중과 바인더 분포를 각각 검사 |
| Fig. 9 · `fig_9.png` | p.10 저속·고속 CV | 피크 분리와 절대 전류를 구분 |
| Fig. 10 · `fig_10.png` | p.10 Li 상대 rate별 방전 비용량·산포 | 저율 AM 이용률과 고율 유지율 분리 |
| Fig. 11 · `fig_11.png` | p.11 흑연 상대 장수명, 중간 저율 검사점 | 초기값·통상 1C 손실·셀 수 따로 보고 |

## 6. Post-processing ★

1. **상태별 관측량을 보존한다.** 혼합 직후 SEM은 첨가제가 *어디 있는지*를 보여 준다. 전도성은 동일 하중에서 높이를 기록한 분말층의 값이다. 기하 환산 관계는 `ρ = R·A/h`([카드 정리], p.3–4 측정 기하; 번호식 없음). SI의 I–V 직선성은 옴성 측정의 점검이지 다섯 반복 평균 그 자체가 아니다.
2. **분말 유동과 시트의 결속을 별도로 본다.** Fig. 3은 벌크 전단 지표, Fig. 4는 집어서 쓸 수 있는 자립막 형성 여부다. Fig. 5는 막을 얻지 못해도 원리상 기록 가능한 간극이다. 실패점에 두께 0을 대입하면 Fig. 6에서 성형성이 나쁜 혼합물이 더 ‘얇은’ 것처럼 보인다.
3. **단면 판독은 세 질문으로 한다.** (가) 큰 C 집중부가 남았나, (나) F 신호가 없는 입자 사이 공간이 남았나, (다) 필라멘트가 입자 간극을 가로지르나. F가 고른 NMP에도 C 부족부가 있다. 반대로 HIM의 더 고른 첨가제 분포도 모든 AM이 연속 절연막으로 덮였다는 뜻은 아니다(Fig. 7–8).
4. **셀 응답은 세 분모로 나눈다.** 비용량은 AM 질량당, Table 2의 로딩은 면적당 AM 질량, CV는 셀 절대 전류다. 고율 성능은 §3-7처럼 절대 용량과 `Q₃C/Q_C/20`를 함께 제시한다. 장수명은 저율 검사점을 같은 1C 점으로 평균하지 않는다.
5. **확인 가능한 인과의 끝:** 같은 배합에서 혼합 프로토콜과 결과가 함께 변한 것은 확인된다. 마찰 저하의 분자 기전, 고립된 AM의 양, 전자·이온 저항의 분담, 필라멘트가 열화에 미친 독립 기여는 분리 측정하지 않았다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 비교할 논문 쪽 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 혼합 종료 후 전자 통로 | 1793 / 226 / 135 Ω·cm [인쇄 p.5, Fig. 2d]; 80 N, Ø24 mm, **누른 채**, 전자 도전재 포함 분말 |
| 유동의 하중 의존성 | HIM 약 0.97 → 0.77 → 0.70 [판독 p.5, Fig. 3; 오차 §3-2]; **실온 벌크** |
| 롤 경계·검사 시점 | 230 N/mm, 180 °C, 최소 80 µm [인쇄 p.3]; **가공 중** 간극 Fig. 5, **형성 후** 두께 Fig. 6, 셀용 전극 Table 2 |
| 최종 구조와 수송 결과 | HIM 공극률 0.30 ± 0.02, AM 20.1 ± 1.2 mg/cm², 3C 70 mAh/g [인쇄 p.10, Table 2, Fig. 10]; 액체전해액용 복합 전극 |

후보 비교는 **실험 관측량의 층위**에 한한다. 접촉망·퍼콜레이션에 민감한 전기 실험은 있지만 입자별 네트워크 계산은 없고, 입자 형상 유동·응력장·Heckel 양쪽 모델 결과도 없다.

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

우리 기준(지시서 [B], **이 논문의 값 아님**): 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**는 고정 랩 기준이다. DEM의 **18배 연화, \(E_\mathrm{eff}=1.35\) GPa**, Heckel \(P_y=138\) MPa와 MPM의 **\(E=1.53\) GPa, \(\sigma_y=0.30\) GPa, \(\nu=0.49\)**에 대응하는 물성·압밀 곡선은 여기 없다. 연화된 DEM 영률은 재배열·입계 미끄럼·미세 파괴 등 빠진 기전을 합친 유효값이지 PVDF나 AM의 영률이 아니다. **DEM과 MPM은 각각 실험에만 맞춘다.** 두 모델의 일치는 교차검증, 차이는 모델 한계의 정량이며, 이 논문에 맞춰 어느 한쪽의 상수를 바꾸지 않는다.

| 이름 | 주는 것 · 쓸 자리 | 못 주는 것 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | **측정 상태와 분모 사전 지정**: 분말은 하중하, 간극은 성형 중, 공극률은 셀용 전극 상태로 분리. 두께만이 아니라 자립막 성립 여부도 별도 응답으로 정한다(p.6, Fig. 4–6, Table 2). | 공극 연산자·진밀도 기준·허용 오차는 공급하지 않는다. |
| 단계 5 | 복합 압축의 **출발 배치**에 대한 간접 근거. 같은 조성에서 ‘큰 덩어리’, ‘분산되었으나 일부 입자에 편중’, ‘여러 입자에 재분배’를 별도 초기 상태로 대조할 이유가 있다(Fig. 2, Fig. S1–S3). | AM+SE 압력별 기공·AM 하중 몫·재밍은 없다. |
| 단계 6 · R4 | **잘못된 대조 방지**: Fig. 5의 간극과 Fig. 6의 두께 차이를 탈압량으로 쓰지 않는다. | 제하 경로·스프링백 시험 없음. |
| 단계 7 · 후보 D0 | DEM 분업 중 **접촉망 수송·퍼콜레이션**에 해당하는 외부 실험의 꼴: 접점 배치가 다른 분말을 동일 법선력에서 비교하고, 단면 화학 지도와 함께 해석(Fig. 2, 7–8, Fig. S8). | 전자 비저항이지 SE 이온전도도가 아니다. 접촉망 자체, Furnas dip, 힘 사슬·입자 파괴는 풀지 않았다. |
| U2 · R2 | **검증값의 종류 구별**에만 씀: Fig. 3은 벌크 내부마찰, Fig. 1의 공급은 롤–입자 마찰에도 의존한다. | 경사면 접촉쌍 시험·미끄럼/분리 법칙·벽 계수는 없다. |
| 흐름 밖: 건식 믹싱·전극 품질 | 탄소의 전기적 연결과 바인더에 의한 기계적 연결이 동시에 최적화되지 않는 **MIM 반례**. 저율·고율 순위 역전을 예비 혼합 평가에 포함(Fig. 2·10, Fig. S5). | PTFE/NCA 과립 또는 황화물의 같은 기전을 확정하지 못한다. |
| **직접 근거 없음:** 단계 1–4; 후보 A′-0·A·A′·B·C·C′·M0; U0·U1·U3–U6; R1·R3·R5–R7 | 없음. MPM 분업인 입자 소성 형상·부피 보존 공극 채움·변형률·응력장도, 두 모델 공통 대상인 압력별 기공·Heckel도 없다. | 열간 PVDF 필라멘트의 영상은 SE 소성 계산이나 AM 파괴 기준이 아니다. |

## 9. 적용 인사이트

1. **혼합 종료 판정을 두 개로 나눈다.** 분말 SEM에서 ‘남은 큰 덩어리’와 ‘첨가제가 거의 없는 AM 입자’를 별도로 기록한다. MIM처럼 첫 지표는 좋아지고 둘째는 개선되지 않을 수 있다. 정량화할 경우 시야·배율·집계 규칙을 먼저 정한다. 원 논문은 정성 판정이다.
2. **분말 전기시험과 시트 결속 시험을 짝지어 둔다.** 고정 압력에서 비저항이 낮아졌다고 합격시키지 말고, 같은 배치에서 자립막 실패와 단면 균열을 확인한다. 근거는 LIM→MIM의 비저항 감소와 C/20 용량 감소가 동시에 나타난 것이다.
3. **롤 시험표의 독립 열을 정한다.** `빠른 롤 속도 / 느린 롤 속도 / 공급 방식·질량 / 가공 중 간극 대 길이 / 형성 성공 / 나온 두께`를 나눈다. 공통 실패점과 HIM 저속 이상점을 지워 만든 단조 회귀는 공급 한계와 재료 한계를 혼동한다.
4. **rate 비교에는 시작값을 붙인다.** 절대 3C 용량만 쓰면 HIM과 MIM의 차이 전부를 수송 차이로 읽게 된다. `Q_C/20`, `Q₃C`, 둘의 비, 두께·로딩·공극률을 같은 행에 둔다.

## 10. 인용 가능 문장

아래 영문은 원문 인용이다. 짧게 발췌한 것은 해당 문장의 일부이며, 해석의 강도를 바꾸지 않는다.

| 위치 | 원문 | 인용할 때의 용도 |
|---|---|---|
| p.2 | “The nip zone, defined by the angle αN, is the region of the calender gap where purely compaction takes place.” | 저자의 영역 정의 |
| p.2 | “Therefore, the calender gap width resulting during stationary compaction depends on the frictional and shear behavior of the material system and is not a preset process parameter.” | 가동 간극의 의미 |
| p.3 | “In the first step, only AM and binder were mixed.” | 단계별 순서 |
| p.3 | “For the next step, CB was admixed, and in the last mixing step, conductive graphite was further added.” | 누적 첨가 |
| p.3 | “A minimum gap width of 80 μm between the two rolls was ensured by a manual wedge, blocking further gap narrowing.” | 최소 간극만 고정 |
| p.4 | “The measurement was repeated five times for each powder mixture.” | 분말 비저항 반복 |
| SI S-1 | “Determination of mixture homogeneity is done qualitatively, thus it is subjective.” | SEM 판정 한계 |
| p.5 | “The MIM is an intermediate between the LIM and HIM, where the additive particles are partially deagglomerated but not homogeneously redistributed over the AM surface.” | 탈응집 ≠ 재분배 |
| p.5 | “The additives are fixated on and cover the majority but not all of the AM surface” | HIM도 완전 피복 아님 |
| p.5 | “Now, the homogeneously distributed PVDF acts as a lubricant between the AM particles since the PVDF has the ability to shear under a given shear force.” | 윤활의 저자 해석 |
| p.6 | “It has to be noted that the friction measurements were done at room temperature due to the limitations of the equipment.” | 온도 외삽 한계 |
| p.6 | “In the liquid state, the force needed to shear the PVDF is expected to be significantly lower than in the solid state” | 용융 상태는 기대·해석 |
| p.6 | “Additionally, the gap width can be measured even when no self-supported film could be formed” | 실패 시에도 가능한 관측 |
| p.6 | “The LIM is able to form an electrode for the smallest range of process parameters.” | 성형 창 |
| p.6 | “none of the mixtures was able to form an electrode at 5 m/min and 30% relative speed of the slower roll.” | 공통 실패 |
| p.7 | “This result was completely reproducible, canceling out the possibility of a measurement error, but no sufficient explanation for this behavior was yet found, thus remaining as the object of further investigation.” | HIM 저속 두께 예외 |
| p.7 | “The filaments were formed by shearing during calendering; thus, they mainly stretch in a direction parallel to the established shear planes.” | 저자의 생성 기전 |
| p.8 | “its final effects on cycling performance are not well investigated yet.” | 필라멘트 효과 단정 금지 |
| p.8 | “The distributions of the CB and PVDF are linked in a way that PVDF is detected where CB agglomerations are found, but not necessarily vice versa.” | NMP에서 두 지도의 비대칭 |
| p.10 | “After crack formation, small segments of the electrode are poorly connected or even disconnected from the carbon binder domain, resulting in a loss of active material.” | 균열 뒤 AM 비활성화에 대한 저자 설명 |
| p.10 | “The HIM has the best C-rate capability with a high initial capacity as well as the highest capacity at 3C with 70 mAh/g.” | 절대 비용량 순위 |
| p.10 | “the ratio of CB and PVDF in the selected material composition is optimized for the dry manufacturing” | 대조 배합의 제한 |
| p.11 | “Potentially, the dissolution of the PVDF is disadvantageous compared to the melting of the binder in terms of long-life cycling behavior.” | 장수명 차이에 대한 **가설** |

## 11. 주의/한계

**원문 내부 불일치 및 수치 점검**

| 쟁점 | 대조 결과와 카드 처리 |
|---|---|
| LIM, 5 m/min·10%의 형성 여부 | Fig. 4a의 검은 사각형과 p.6의 “all three mixtures” 약 80 µm 설명은 성공, p.7은 “inability of the LIM to form electrodes at 5 m/min and 10%”로 실패라고 한다. Fig. 6a의 이 위치에서 LIM 두께를 독립 판독하기도 어렵다. **지도 집계 8/12**는 Fig. 4 기준; p.7 문장을 적용하면 `8−1=7`, 즉 **7/12** [카드 산술]. LIM 0.1 m/min·20%의 실패는 서로 일치한다. |
| NMP 공극률과 HIM | p.10 산문은 NMP가 더 높다고 하나 Table 2는 **0.30 ± 0.01 대 0.30 ± 0.02** [인쇄]. 표시 평균 차 `0.30−0.30=0.00` [카드 산술]. 반올림 전 차이는 알 수 없다. |
| 전해액 µL/mg의 분모 | p.4 [인쇄] **200 µL**, “thus approximately 18–20 μL/mg”. Ø12 mm와 Table 2 로딩으로 AM 기준 환산하면 `A=π(0.6 cm)²=1.131 cm²`; LIM / MIM / HIM / NMP의 `200/(A·m_AM,area)` = **7.93 / 8.26 / 8.80 / 10.11 µL/mg_AM** [카드 산술]. 원문 수치가 요구하는 질량은 `200/(18–20) ≈ 10–11.1 mg`; 분모를 설명하지 않아 그대로 재현되지 않는다. |
| 장수명 MIM/HIM 순서 | p.11 인쇄: 시작 MIM **149**, HIM **145**, 손실 MIM **15**, HIM **18 mAh/g**. 그대로 빼면 말기 **134 대 127** [카드 산술]. Fig. 11 범례대로 읽으면 대부분 HIM 파랑이 MIM 빨강보다 위이고, 말기 약 **130 대 123**(HIM 대 MIM) [판독 §3-8]. 시작값을 임의로 맞바꾸지 않는다. |
| Fig. 7a 상자 색 | 캡션은 LIM 비균질부가 *green*, 첨부 그림의 상자는 **빨강**이다. NMP(d)는 녹색, 필라멘트(b,c)는 노랑. 위치·패널로 식별한다. |
| Fig. 10 음영의 물리량 | 캡션은 “standard deviation of the discharge currents”, y축은 **discharge capacity, mAh/g** [인쇄]. 산포 음영은 보이나 이를 전류 단위 또는 별도 통계량으로 환산하지 않는다. Fig. 10 NMP 2셀과 Table 2의 ‘종류당 5셀’은 서로 다른 표본 설명이다. |
| Fig. S8 축·대표값 | 캡션은 상단 “potential steps”, 상단 세 y축 글자는 **Current in mA**다. 전위를 계단으로 주었을 때의 전류 표시로 읽는다. 아래 비저항 약 **2750/200/75** [판독 · 쪽 그림 (크롭 아님), S-6] ≠ 본문 다섯 반복 평균 **1793/226/135 Ω·cm** [인쇄 p.5]. SI가 같은 평균이라는 설명은 없다. |
| 초록의 과전압 서술 | 초록은 불완전 균질화·CB aggregates의 장거리 연결로 낮은 과전압을 설명한다. p.8·Fig. 9에서는 **LIM**이 약간 더 높은 과전압이고, p.10은 **MIM 대 LIM** 개선을 CB 탈응집으로 설명한다. 응집이 클수록 좋다는 뜻으로 인용하지 않는다. |

**비교 전에 구별할 조건**

- p.3의 시트 크기·질량은 근사 생산치다. [카드 산술] 10 g을 손실 없이 `10 cm × 50 cm`에 균일 분배하면 AM 로딩은 `10,000×0.935/500 = 18.7 mg/cm²`; Table 2의 건식 국부 디스크 평균은 **20.1–22.3 mg/cm²** [인쇄 p.10]. 속도별 길이도 Fig. 5에서 달라진다. **동일 시트 전면 평균이라고 가정해야만** 생기는 차이여서 질량보존 위반으로 확정하지 않는다.
- 공극률·로딩·두께·primer·CBD 분포가 함께 변한다. NMP를 모든 슬러리 공정의 최적 대조라고 할 수 없다. 특히 Fig. 11 NMP 1셀로 열화 기전을 분리하기 어렵다.
- 수동 배치 공급·최소 간극 제한이 있는 롤 실험이다. 벽 마찰이나 고온 고분자 전단 강도를 따로 재지 않았다. ‘고르게 섞을수록 모든 속도에서 얇다’도, ‘고르게 섞을수록 장수명 손실이 작다’도 성립하지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

아래는 **이 논문의 참고문헌 표기**(p.12–13)이며, 본 카드는 해당 원 논문들의 결과를 검증하지 않았다.

- (18) Meyer, C.; Weyhe, M.; Haselrieder, W.; Kwade, A. Heated Calendering of Cathodes for Lithium-Ion Batteries with Varied Carbon Black and Binder Contents. *Energy Technol.* 2020, 8, 1900175. — 열간 캘린더에서 CB·바인더 **함량** 효과와 이 논문의 **분포** 효과를 구별할 대조.
- (19) Lee, R. S.; Schwartz, E. G. An analysis of roll pressure distribution in powder rolling. *Int. J. Powder Metall.* 1967, 3, 83–91. — Fig. 1의 물림·압력 분포 해석이 성립하는 조건 확인.
- (34) Schulze, D. Flow properties of bulk solids. In *Powders and Bulk Solids: Behavior, Characterization, Storage and Flow*; Schulze, D., Ed.; Springer Berlin Heidelberg: Berlin, Heidelberg, 2008, 35–74. — ring shear에서 yield locus를 유효 내부마찰로 읽는 원전(도서 장).
- (42) Heubner, C.; Nickol, A.; Seeba, J.; Reuber, S.; Junker, N.; Wolter, M.; Schneider, M.; Michaelis, A. Understanding thickness and porosity effects on the electrochemical performance of LiNi₀.₆Co₀.₂Mn₀.₂O₂-based cathodes for high energy Li-ion batteries. *J. Power Sources* 2019, 419, 119–126. — 두께·공극 효과와 전자 도전재 효과를 분리할 대조.

## 13. [미확인] 목록

- 혼합기 용기 치수·충전 높이·혼합 에너지/토크·단계별 분말 온도, 입자별 피복률·첨가제 응집체 크기 분포.
- 롤 재질·조도·실제 벽 마찰 시편/계수, 롤 접촉 호 길이·국부 nip 압력·실측 영역각, 고온 내부마찰 및 분말의 위치별 온도.
- 분말층의 초기·압축 높이 개별값, 전단 셀 시료 높이·세부 치수·항복궤적 원자료, Table 2 공극률의 진밀도·산출법과 시편별 성형 속도 대응표.
- Fig. 4의 경계점별 반복 수·성형 성공의 정량 강도 문턱, 필라멘트 정량 분포·시트 인장/박리 강도·균열 체적률·전기적으로 단절된 AM 질량.
- DEM/MPM 계산, 2D→3D 전이, 탈압 회복, SE 이온전도도, 압력별 기공 곡선. LIM 상충 조건의 정오 및 µL/mg의 실제 분모.

## 🔗 관련 카드

- [`kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation`](kim2026_pregranulation_ptfe_dry_nca_cathode_crack_delithiation.md) — 후보 근거 b17 L424. 건식 전극 균열을 견줄 때 여기의 **PVDF/NMC622 전극 벌크 균열**과 구분한다.
- [`nam2026_dpe_microstructure_review`](nam2026_dpe_microstructure_review.md) — 후보 근거 b01 L274·L532, 후보 표에 ref 112로 기록. 리뷰의 ‘예비 혼합 → 품질’을 뒷받침하는 1차 실험.
- 같은 저자·같은 해 별도 카드 · 중복: 정본 papers/에 없음(파일 목록 · DOI · ‘Gyulai’ 검색 — kim2026_pregranulation · nam2026 · tao2023의 인용만) [메인 세션 대조 2026-11-30]. 제공된 두 인용 꼬리로 특정된 이웃 카드 오류는 없다.
- [`tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode`](tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode.md) — 이 논문을 [22]로 인용: 건식 공정에서 혼합의 역할 — 그 논문 ‘첫 보고’ 주장의 비교 대상(혼합 정도 → PTFE 건식 양극 품질) [메인 세션 연결 2026-11-30]
- [`horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties`](horst2025_am_morphology_ptfe_fibrillation_dry_electrode_powder_properties.md) — 같은 건식 혼합에서 AM 형상에 따라 PTFE 섬유화·응집·자유 입자가 달라진다 — 분말 혼합 상태를 성형 품질과 잇는 PTFE 쪽 짝(참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`diener2022_roll_gap_springback_calendering`](diener2022_roll_gap_springback_calendering.md) — 롤 간극을 직접 재서 본 NMC622 양극의 순간 탄성 회복 — 이 논문의 ‘가공 중 간극 ≠ 나온 두께 · 탈압량’ 주의의 짝(참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`asylbekov2023_cb_fragmentation_pbe_dem_dry_mixing`](asylbekov2023_cb_fragmentation_pbe_dem_dry_mixing.md) — 건식 고강도 혼합 중 카본블랙 응집체 파쇄를 DEM 응력 + PBE로 — LIM → HIM 덩어리 해체의 모델 쪽 짝(참고문헌 밖) [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug gyulai2023_dry_electrode_calender_powder_premixing_homogeneity · 카드 약 280줄
크롭: 첨부로 본 11 / 별도 크롭으로 안 본 10 (SI는 쪽 영상, 표는 PDF 글) · 손/재크롭 0
INDEX_DEM 절 제안: 흐름 밖 — 건식 전극 예비 혼합·분말 유동·캘린더 품질 (실험)
서지: queue의 ae2c03755 1..13은 내부 표제; 원제·세 저자 복원, DOI·권·쪽은 후보 서지와 일치
핵심: 비저항 1793/226/135 Ω·cm; Fig. 4 성공 8/10/11개; HIM 대 NMP 3C 70 대 49 mAh/g
카드 문제: LIM 5 m/min·10%, NMP 공극률, 장수명 순서, 전해액 질량 환산, 일부 캡션·축 불일치; 이웃 카드 오류는 확인되지 않음
남은 [미확인]: 고온 내부마찰·국부 nip 압력·공극률 진밀도 기준
못 한 것: 정본 중복/이웃 카드 대조·파일/그림/인덱스 변경·커밋 및 push (API)
comparison_vs_ours_DEM: 같은 배합 다른 재분배의 하중하 전자 비저항 대조; 열간 롤 간극을 탈압량으로 쓰지 않음
남의 카드에 넣을 🔗 관련 카드 줄: [Gyulai 2023](gyulai2023_dry_electrode_calender_powder_premixing_homogeneity.md) — PVDF/NMC622 예비 혼합에서 자립막 성형 창·전극 균열·rate까지
의도 대조: 채움 (후속 리뷰의 인용 번호는 후보 기록)
-->
