<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode`
본 카드(꼴): [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 이 논문의 계산은 분자 DFT이지 DEM이 아니다.
쪽 표기: p.는 본문 PDF 쪽. p.1은 그래픽 표지(쪽수 없는 서지·하이라이트), p.2–15는 Joule 1350–1363(인쇄 쪽 = PDF 쪽 + 1348). SI p.는 Sup1(22쪽)의 PDF 쪽. Sup2(2쪽)는 표준 보고 체크리스트.
표지: [인쇄] = 본문·표·캡션·그림에 글자로 인쇄된 값; [판독] = 첨부 크롭의 눈금 사이를 눈으로 보간한 근삿값(눈금·오차 병기); [카드 산술] = 출처 값으로 한 계산(식 병기); [미확인] = 받은 본문·SI에서 확인할 수 없는 양. '저자 해석'과 '카드 판정'은 측정값이 아님.
첨부로 본 크롭(20): fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png, fig_S6.png, fig_S7.png, fig_S8.png, fig_S9.png, fig_S10.png, fig_S11.png, fig_S12.png, fig_S13.png, fig_S14.png, fig_S15.png.
안 본 크롭(5): tab_S1.png–tab_S5.png. 표 값은 각각 Sup1 PDF p.17–21의 표 글에서 읽었다(표 크롭 판독 아님). 추출기 경고의 S3·S11·S12·S14·S15는 실제 SI 해당 쪽과 첨부 크롭에 모두 있다. 작성 모델은 손 크롭·다시 자르기를 하지 않았다 — 받은 크롭 가운데 SI 그림 S3·S11·S12·S14·S15는 Claude 조수 손 크롭, 본문 그림 2·3·5·SI 그림 S8은 Claude 조수가 다시 자른 것(figures.json 기록) [메인 세션 대조 2026-11-30].
-->
# 건식 흑연 음극의 PTFE는 잘 붙지만 첫 리튬화 때 약 1.2 V에서 환원된다 — 무불소 염 대조로 PTFE 유래 LiF를 가려냈고, 흑연의 PEO 피복으로 환원 신호와 파우치 초기 손실을 줄였다; 액체 LIB의 기전 근거이지 ASSB의 Li 소모 계수는 아니다 — Wei et al. (Joule 2024)

> slug `wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode` · DOI `10.1016/j.joule.2024.01.028` · type `실험 (액체 LIB 흑연 반전지·NM75 이층 파우치·Li/Li 막 대조) + 분자 DFT` · PDF `44e180fc-97._Removing_electrochemical_constraints_on_polytetrafluoroethylene_as_dry-process_binder_for_high-loading_graphite_anodes.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Removing electrochemical constraints on polytetrafluoroethylene as dry-process binder for high-loading graphite anodes
> **저자 · 소속**: Ziqi Wei¹²³, Dewen Kong⁴, Lijiao Quan¹², Jiarong He¹², Jingyuan Liu⁴, Ziyuan Tang¹², Si Chen⁴, Qinqin Cai¹², Ruiqin Zhang³*, Haijing Liu⁴*, Kang Xu⁵*, Lidan Xing¹²*, Weishan Li¹². ¹School of Chemistry, South China Normal University; ²National and Local Joint Engineering Research Center of MPTES in High Energy and Safety LIBs, Engineering Research Center of MTEES (Ministry of Education), Research Center of BMET (Guangdong Province), and Key Laboratory of ETESPG (GHEI), South China Normal University, Guangzhou 510006, China; ³Department of Physics, City University of Hong Kong, 999077 Hong Kong SAR, China; ⁴Battery Materials and Systems Research Laboratory, General Motors Global Research & Development, Shanghai 201206, China; ⁵SolidEnergy Systems Corporation, Woburn, MA 01801, USA. Wei·Kong 동등 기여, *교신, Xing lead contact. *Joule* **8**, 1350–1363 (2024), DOI `10.1016/j.joule.2024.01.028` (서지 p.1, 전 저자 p.2, 소속·각주 p.3).
> **이웃 카드 (링크만)**: [`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode`](lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode.md) · [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md)
> **절대값 전이**: 안 된다 — 탄산염 액체·흑연에서의 환원 신호, 표면 화학종, 셀 효율이다. 고체전해질 복합체에서의 반응 전위·반응량·접촉 전도도·압밀 물성을 재지 않았다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**음극 쪽 PTFE를 단지 ‘섬유상 결착재’로 그리면 놓치는 것이 있다.** 흑연과 전자적으로 연결된 PTFE는 흑연의 주된 Li 삽입에 앞서 환원될 수 있고, 떨어져 나온 F는 Li를 LiF로 묶는다. 이 논문의 가장 좋은 증거는 낮은 초기 효율 자체가 아니라 **불소를 함유하지 않은 염으로 바꾼 뒤에도 PTFE 전극에서 나타난 LiF**다.

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 기계적 결착이 좋으면 저전위에서도 안정한가? | 아니다. 같은 흑연 부하에서 PTFE 건식 시트는 접고 펴도 유지되고 PVDF 습식 시트는 박리된다. 그러나 첫 리튬화의 약 1.2 V 신호는 PTFE 쪽에 있고, 대표 초기 쿨롱 효율(ICE)은 PTFE 69.5%, PVDF 90.5%다. | [인쇄] p.4–5, Fig. 1A–B, Fig. S2–S3; C/20, 25°C |
| Li 소모가 염 분해가 아닌 **바인더 반응**에서도 생기는가? | LiPF₆ 계에서는 LiF만 보고 구별할 수 없다. LiClO₄/EC:EMC에서 E-graphite를 1.0 V까지 분극해도 F 1s에 LiF와 부분 수소화 사슬에 해당하는 성분이 함께 남는다. | [인쇄] p.6–7, Fig. 3D–E; 1 M, EC:EMC = 3:7 질량비(p.11) |
| 줄일 방법이 있는가? | PTFE를 바꾸는 대신 **흑연을 먼저** PEO로 피복했다. 시험한 배합 중 1.25 wt%에서 반전지 대표 ICE 90.9%; 파우치 대표 ICE 47.09% → 83.66%. 코팅 후에도 환원 생성물은 검출된다. | [인쇄] p.8–10, Fig. 5B–F, Fig. S13, Table S1–S2 |
| ASSB 음극 또는 압밀 모델에 쓸 숫자가 있는가? | 옮길 것은 ‘전자 접촉 여부에 따라 바인더 반응이 달라질 수 있다’는 검증 가설이다. 고체전해질 내 Li 손실, 압력별 기공, 접촉당 전류나 탈압 회복량은 없다. | [카드 판정] p.11–14의 실험·계산 범위 |

⛔ **한정어:** 1.2 V는 여기서 관측한 **액체 반전지의 약값**(vs. Li/Li⁺)이지 PVDF와의 전위차가 아니다. `1 − ICE`는 **셀 전체**의 초기 비가역 분율이지 PTFE 분해율이나 LiF 수율이 아니다. **258.7 Wh/kg는 수명 시험한 이층 파우치의 실측 에너지밀도가 아니라 대형 적층 형식의 계산값**이다(Fig. S1, Table S5).

## 0-1. ★ 고른 의도 대조

N-97의 ‘왜’: “건식 공정 · 열화 — PTFE 환원 전위 > PVDF (ASSB 음극 PTFE 의 Li 소모 근거 후보) · 음극 쪽 PTFE 열화와 대책 (§8-3)”.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 측정 조건 |
|---|---|---|
| 건식 공정에서의 PTFE 열화 | **채움** | 흑연/CNT/PTFE = 97.7/0.8/1.5 wt%인 E-graphite. 제조 시 자유지지 필름을 열간 롤링하고 집전체에 적층했다. 이후 전해액을 채운 셀에서 시험했다. 신품 SEM의 연결망, 사이클 후 손상 형상과 XPS 변화를 구분할 수 있다([인쇄] p.4–7, 11–13, Fig. 1, Fig. 3, Fig. S6–S7). 건조 분말이 보관 중 자발적으로 분해됐다는 실험이 아니다. |
| PTFE 환원 전위 > PVDF | **일부 — 상대적 환원 취약성은 채움, 두 전위의 정량 비교는 없음** | 같은 부하의 Li/흑연, 25°C, C/20에서 E에 약 1.2 V 신호, V에는 대응 피크가 없다(Fig. 1B, Fig. S3). 짧은 분자 모델의 LUMO는 PTFE −0.278, PVDF −0.137 eV이고 전자 부착 시 에너지 변화도 PTFE가 더 음수다([인쇄] p.5–6, Fig. 2, Fig. S4–S5). **PVDF의 환원 개시 전위나 두 개시 전위의 차이는 [미확인].** |
| ASSB 음극 PTFE의 Li 소모 근거 후보 | **일부 — 화학 경로의 근거, ASSB 직접 실증은 없음** | 무불소 염에서도 LiF가 생긴 결과는 PTFE의 F가 가역 Li 재고를 소모할 수 있다는 근거다([인쇄] p.7, Fig. 3D–E). 액체 용매가 H 공급원이 되는 경로를 포함한다. 황화물·건조 고체 계면에서의 H 공급원, LiF 양, 전위별 Li 수지는 [미확인]. |
| 음극 쪽 PTFE 열화와 대책 | **채움 — 억제이지 제거가 아님** | 1.25 wt% PEO, TEM 한 위치 21.44 nm. 사이클 후 선택한 두 C 1s 성분 중 생성물 신호 몫이 E 69% → TE 37%. 파우치의 첫 비가역 분율 52.91% → 16.34%([인쇄] p.2, 9–10, Fig. 5B,D,F). 시험은 25°C, 파우치는 9 psi 고정구 하중 하(p.13). 기공·진밀도·탈압 조건 기준 결과가 아니다. |
| 가리킨 카드와 대조 | **서지 일치; 2차 인용 해석은 대조 보류** | 제공된 b24 L372의 저자 이니셜·저널·권·쪽과 b27 L421의 제목은 p.1–2와 맞는다. 이 두 줄 전후의 주장·수치는 제공되지 않았다. ‘PVDF 개시 전위 측정’이나 ‘ASSB 실증’이라고 그 카드들이 썼다고 단정하지 않는다. |

중복: 메인 기록은 DOI grep 0건, `wei2024*` 없음, 쪽수로 찾은 두 곳은 인용이라고 한다. 이 호출에서는 **정본 확인 못 함 (API)**. N-97의 후속 처리 기록은 제공되지 않았다.

## 1. 한 줄 요약

접힘·침지에는 견디는 PTFE 흑연 전극이 첫 리튬화에는 취약하다는 것을 저자들은 **전압 → 분자 계산 → 염 교체·무통전 대조 → 전위별 분광 → 흑연 피복 후 재시험** 순서로 보였다. 이 사슬은 반응의 *존재와 방향*을 지지하지만, 초기 손실 중 바인더가 직접 소비한 Li의 *양*까지 정하지는 않는다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Ziqi Wei · Dewen Kong · Lijiao Quan · Jiarong He · Jingyuan Liu · Ziyuan Tang · Si Chen · Qinqin Cai · Ruiqin Zhang · Haijing Liu · Kang Xu · Lidan Xing · Weishan Li | *Joule* 8, 1350–1363, May 15, 2024 | `10.1016/j.joule.2024.01.028` | graphite, PTFE, PVDF, PEO, LiNi₀.₇₅Mn₀.₂₅O₂(NM75), Li metal, EC/EMC 액체 전해액 | 원저: 전극 제조·셀 시험·표면분석·분자 DFT |

[인쇄] p.1–3, 14: 접수 2023-11-17, 수정 2023-12-14, 승인 2024-01-30, 온라인 출판 2024-02-26. 권·쪽·DOI는 표지에도 있으나 표지 저자란은 생략형이다. 전 저자는 논문 첫 학술지 쪽(p.2) 및 Sup1 p.1로 대조했다. Sup1은 실험·계산 보충 그림·표, Sup2는 Kang Xu 명의의 보고 항목 확인서이지 별도 셀 데이터가 아니다.

## 3. 핵심 수치

### 3-1. 비교한 전극이 무엇인가

| 표기 | 배합·제조 | 비교가 성립하는 범위 |
|---|---|---|
| V-graphite | [인쇄] p.12: 흑연/CNT/PVDF = 95/1/4 wt%, NMP 슬러리, Cu에 doctor blade | [인쇄] p.4, 12: 기전 연구에서 E와 같은 면용량 5.2 mAh/cm², 흑연 부하 15.43 mg/cm²(p.4). **바인더만 바꾼 동일 공정이 아니다.** |
| E-graphite | [인쇄] p.12: 흑연/CNT/PTFE = 97.7/0.8/1.5 wt%, 무피복 흑연, 건식 필름 | V보다 바인더가 적어도 접힘 및 전해액 24 h 침지 후 필름이 남는다([인쇄] p.4, Fig. 1A, Fig. S2). 박리강도를 수치로 잰 것은 아니다. |
| TE-graphite | [인쇄] p.12: CNT/SP/PTFE를 각각 1 wt%로 고정한 계열. 흑연:PEO 질량 배합 97:0, 96.5:0.5, 95.75:1.25, 95:2. 대표 TE는 95.75/1.25. | Fig. S11의 ‘0 wt% PEO’라는 표기만으로 모든 무피복 비교군을 E 배합과 동일시할 수 없다. E와 대표 TE 사이에는 **PTFE 양과 도전재도** 달라진다. |
| NM75 양극 | [인쇄] p.12, Table S3–S4: NM75/SP/KB/PTFE = 96/1/1/2 wt% | 양극도 PTFE 건식 필름. 이 논문이 전위별 환원을 추적한 대상은 **음극**이다. PEO는 고체전해질 벌크가 아니라 흑연 표면층이다. |

### 3-2. 첫 사이클: 대표 곡선과 반복 평균을 분리

반전지는 Table S1의 열 이름을 유지했다. 이 표에서 `Discharge`는 흑연 리튬화, `Charge`는 되돌려 꺼낸 용량이다. 따라서 반전지 ICE는 `Charge/Discharge`이고, 양극을 포함한 파우치에서는 `Discharge/Charge`다. 본문이 흑연의 첫 리튬화를 “initial charging”이라 부르는 곳도 있어 방향을 전극 반응으로 읽어야 한다.

| 반전지 | 첫 Charge 평균 (mAh/g) | 첫 Discharge 평균 (mAh/g) | ICE 개별 셀 (%) | ICE 평균 (%) |
|---|---:|---:|---|---:|
| V | 347.42 | 385.07 | 90.49 / 90.14 / 90.04 | 90.22 |
| E | 324.20 | 456.49 | 69.54 / 70.46 / 73.16 | 71.05 |
| PEO 0.5 wt% | 347.77 | 407.20 | 86.01 / 85.94 / 84.26 | 85.40 |
| TE, PEO 1.25 wt% | 351.45 | 386.73 | 90.89 / 90.95 / 90.79 | 90.88 |
| PEO 2 wt% | 347.00 | 379.36 | 91.75 / 91.52 / 91.15 | 91.47 |

전 행 [인쇄] Table S1(SI p.17); 첫 사이클 C/20, 25°C(Fig. 1B, Fig. 5C, p.13). Fig. 1B와 Fig. 5C에 인쇄된 **대표** ICE는 V 90.5%, E 69.5%, TE 90.9%. [카드 산술] Fig. 1B의 V−E 차는 `90.5−69.5 = 21.0%p`(‘상대적으로 21% 감소’와 다름). Table S1의 평균으로는 `90.22−71.05 = 19.17%p`.

| 파우치 | 첫 Charge, 셀별 (mAh) | 첫 Discharge, 셀별 (mAh) | ICE, 셀별 (%) | 평균 Charge / Discharge (mAh); 평균 ICE |
|---|---|---|---|---|
| NM75/E | 303.02 / 308.60 / 296.88 | 146.80 / **145.32** / 140.07 | 48.45 / **47.09** / 47.18 | 302.83 / 144.06; 47.57% |
| NM75/TE | 317.22 / 318.45 / 319.75 | 264.25 / **266.43** / 267.07 | 83.30 / **83.66** / 83.53 | 318.47 / 265.91; 83.50% |

전 행 [인쇄] Table S2(SI p.18). 굵은 값 = 본문 p.10과 일치하는 각 군 두 번째 셀. [카드 산술] 대표 ICE 증가 `83.66−47.09 = 36.57%p`; 평균끼리 `83.50−47.57 = 35.93%p`. 초기 비가역 분율 **52.91% → 16.34%** 자체는 [인쇄] p.2의 대표값이다. p.9 Fig. 5F의 대표 formation CE는 E **47.09 / 95.53 / 96.82%**, TE **83.66 / 99.9 / 99.85%** [인쇄]. 후속 CE가 높아져도 첫 사이클에 잃은 용량이 돌아왔다는 뜻은 아니다.

**Li 수지의 상한 검사.** [카드 산술] Table S1 평균으로 E의 첫 비가역량 `456.49−324.20 = 132.29 mAh/g`, V는 `385.07−347.42 = 37.65 mAh/g`, E−V는 `94.64 mAh/g`이다. 비교를 위해 **반복단위 CF₂의 모든 F가 각 1전자·1Li의 LiF로 간다**고 가정하면, 이 경로만의 최대 전하량은 `2F상수/[3.6 M(CF₂)] ≈ 1,072 mAh/g_PTFE`(패러데이 상수와 몰질량은 단위 환산). p.12 E 배합에서는 `1,072 × 1.5/97.7 ≈ 16.5 mAh/g_흑연`, 전극 전질량 기준이면 `1,072 × 0.015 ≈ 16.1 mAh/g_전극`이다. 이는 **측정한 소모량이 아닌 완전 탈불소화 상한**이다. 표의 큰 셀 손실 차를 PTFE의 F가 LiF가 된 전하량과 일대일로 같게 놓을 수 없다. 이 검사는 PTFE가 다른 계면반응이나 이용률 변화의 **원인**일 가능성을 배제하지 않는다.

### 3-3. 왜 PTFE 쪽인가 — 계산, 대조 실험, 전위 순서

| 근거 | 결과 | 말할 수 있는 범위 |
|---|---|---|
| 궤도·전자 부착 | [인쇄] Fig. 2A(p.5), 순서 PTFE / PVDF / EC / EMC: LUMO **−0.278 / −0.137 / −0.206 / −0.204 eV**, HOMO **−9.783 / −9.537 / −8.730 / −8.406 eV**. Fig. 2B–C: 저자의 부호 정의로 첫 전자 부착 `E_EA` **−235.5**(PTFE), **−71.5 kJ/mol**(PVDF). | PTFE의 전자 수용이 더 유리하다는 계산 근거. 더 낮은 HOMO는 산화 안정성 쪽의 저자 해석. **궤도 eV를 vs. Li 전극전위 V로 환산한 결과가 아니다.** |
| 결합 절단·종결 | [인쇄] Fig. 2C: 환원 PTFE의 분리되는 F까지 **2.825 Å**. LiF 결합 `E_b = −92.4 kJ/mol`; 다음 F 이탈과 전자 부착 `E_EA = −370 kJ/mol`; H 종결 `E_b = −441 kJ/mol`. Fig. S5: 비교 PVDF의 C–F 예는 **1.388 → 1.400**, **1.376 → 1.381 Å**, C–C 예는 **1.515 → 1.508 Å**. | 저자 제안: C–F 절단 → F⁻와 Li⁺ 결합; 남은 사슬은 추가 환원 또는 H 포획으로 불연속 –CF₂– 및 –CH₂– 환경을 만든다. 값들은 반응 분기의 **에너지**이지 속도 상수나 활성화 장벽이 아니다. ‘PVDF-like’이지 PTFE 전량이 PVDF로 바뀐 것이 아니다. |
| 무통전·염 교체 | [인쇄] p.6–7, Fig. 3, Fig. S6–S7: 침지만 한 E에는 PTFE C 1s 특성 피크 이동 없음. LiPF₆ 전해액을 **1 M LiClO₄**로 바꾸고 **1.0 V**로 내린 E에도 CHF–CF₂·CH₂–CF₂·LiF 신호. Li/Li 대칭셀에서 꺼낸 PTFE 막에서도 연속 CF₂ 신호가 약해진다. | 전류를 흘린 계면의 변화와 단순 침지를 가르고, LiPF₆라는 경쟁 F 공급원을 제거했다. 불소염이 있는 시편의 LiF를 전부 PTFE에 배정하지 않는다. |
| 전위별 표면 C 1s | [인쇄] p.8, 13, Fig. 4, Fig. S9: 별도 반전지를 **2.0 / 1.5 / 1.0 / 0.5 V**로 가져가 각각 **3 h** 유지. 위 두 전위와 달리 아래 두 전위에 부분 수소화 성분. 선택한 두 피크 중 CH₂–CF₂–CH₂ 면적 몫 **45% → 65%**, 연속 CF₂ 몫 **55% → 35%**(1.0 → 0.5 V). | 첫 약 1.2 V 사건 뒤에도 반응이 진행됨을 지지. 실시간 단일 시편 추적이 아니고 **표면 피크 면적** 비교다. 벌크 PTFE 질량 전환율은 아니다. |
| FTIR | [인쇄] SI p.9, Fig. S8: PTFE의 C–F 비대칭·대칭 신축 **1219·1155 cm⁻¹**와 C–F 굽힘 **504 cm⁻¹**·흔들림(wagging) **635 cm⁻¹** 대역이 약해진다 [메인 세션 대조 2026-11-30]. 사이클 후 E에 순수 PTFE에서 보이지 않던 CH₂ 대역(PVDF 기준 **3026·2983 cm⁻¹**, wagging **1400–1463 cm⁻¹**). | XPS와 별개로 부분 수소화 해석을 보강한다. H가 정확히 어느 분자에서 왔는지를 추적한 실험은 없다. |

역사적 비교도 구분한다. [인쇄] p.3, 5: 이전 설명은 흑연 삽입 전위 약 **0.02 V**에서 비정질 탄소와 LiF로 분해된다는 것이었다(refs. 29–31). 여기서는 훨씬 앞선 약 **1.2 V** 사건과 남은 부분 수소화 사슬을 보였다. 약 **1.55 V**에서 작동하는 Li₄Ti₅O₁₂에 PTFE를 쓸 수 있었다는 설명은 선행문헌(ref. 28)에 대한 해석이지 이 논문의 LTO 측정은 아니다.

### 3-4. PEO는 왜 중간 함량을 골랐나

| PEO 함량 | TEM 국소 막 두께 | 계면저항 `R_f + R_ct` | 판정 |
|---|---|---:|---|
| 0 wt% | 피복 없음 | 20.94 Ω | 저항 기준선 |
| 0.5 wt% | 3.853, 4.333 nm | 22.05 Ω | 얇고 불균일하다는 저자 판독 |
| 1.25 wt% | 21.44 nm | 23.38 Ω | 관찰 시야에서 얇고 연속적. ICE와 가역 용량·저항 간 절충 |
| 2 wt% | 114.1, 158.7, 138.7 nm | 29.45 Ω | 가장 높은 평균 ICE지만 과두께·저항 증가, 활물질 희석 |

함량·TEM 표기 [인쇄] p.9–10, Fig. 5B, Fig. S10(삽입도 흑연 (002) 간격 0.34 또는 0.35 nm는 **막 두께가 아님**). 저항 [인쇄] Fig. S11, Li/흑연 반전지 0.05 C의 세 번째 사이클, 등가회로 피팅. [카드 산술] 1.25 → 2 wt%에서 `91.47−90.88 = 0.59%p`의 평균 ICE 추가 이득에 대해 저항 `29.45−23.38 = 6.07 Ω` 증가, 되꺼낸 평균 용량 `351.45−347.00 = 4.45 mAh/g` 감소(Table S1). **‘최적’은 시험 배합과 지표에 조건부**다. 코팅 후 대표 반전지에서 초기 PTFE 환원 턱은 사라지지만, Fig. 5D의 사이클 후 표면은 여전히 생성물 37% / 연속 CF₂ 63%다(무피복 69% / 31%, [인쇄] Fig. 5D). ‘피크 소실’과 ‘반응 제로’는 같은 판정이 아니다.

### 3-5. 실제 파우치와 에너지밀도 계산의 분모

| 셀 | 양극: 부하 / 압착밀도 / 면용량 | 음극: 부하 / 압착밀도 / 면용량 | N/P; 공칭 용량 |
|---|---|---|---|
| NM75/TE, 실험 이층 | 27.97 mg/cm² / 3.0 g/cm³ / 4.8 mAh/cm² | 16.42 mg/cm² / 1.4 g/cm³ / 5.2 mAh/cm² | 1.08; 약 220 mAh |
| NM75/E, 실험 이층 | 28.7 mg/cm² / 3.0 g/cm³ / 4.9 mAh/cm² | 15.8 mg/cm² / 1.4 g/cm³ / 5.1 mAh/cm² | 1.04; 약 224 mAh |

[인쇄] Table S3–S4(SI p.19–20), 면용량과 N/P는 C/20 기준. `press density`는 전극층의 압착밀도이지 재료 진밀도가 아니다. [카드 산술] 부하를 한 면 복합층 질량으로 읽으면 두께 추정 `t(µm)=10 × 부하(mg/cm²)/압착밀도(g/cm³)`: TE 셀 양/음극 약 **93/117 µm**, E 셀 약 **96/113 µm**. 집전체 제외 추정이지 하중 중 실측 두께가 아니다.

- **실제 수명·급속충전:** [인쇄] p.9–10, 13, Fig. 5G,I. NM75/TE 이층에서 3 C 충전 시 약 20 min에 SOC 80%; 장기 시험은 **급속충전이 아닌 C/3**, 25°C, 2.7–4.2 V, 고정구 9 psi에서 저자 보고 **1,700 사이클 후 87.3%**. **기준 용량은 넷째 사이클 방전량**(Fig. S15 캡션). 장기 곡선은 군당 두 셀, Table S2의 초기 반복은 군당 세 셀로 다르다.
- **별도 설계 계산:** [인쇄] Fig. S1, Table S5(SI p.2, 21). GM BEV3 형식 명목 100 Ah급 적층 파우치; 입력 양/음극 부하 **26.09/15.74 mg/cm²**, 밀도 **3.0/1.4 g/cm³**, 치수 **537×103 / 540×106 mm**, **18/19층**, Al/Cu **12/8 µm**, 분리막 **20 µm**, 파우치 **150 µm**. 계산 셀 **95.6 Ah, 348.8 Wh, 1348.13 g, 598.88 mL** → **258.7 Wh/kg, 582.4 Wh/L** [인쇄]. [카드 산술] 산식 `348.8 Wh/1.34813 kg = 258.73 Wh/kg`, `348.8 Wh/0.59888 L = 582.42 Wh/L` — 산식 자체는 SI p.2·p.21에 인쇄돼 있지 않다 [메인 세션 대조 2026-11-30]. 대형 셀 수명시험이나 이층 실험 셀의 질량·부피 실측으로 대체할 수 없다.

## 4. ★ 방법

### 4-1. 분말부터 셀까지

| 공정 | 재료·장치·경계 조건 | 원문 위치 |
|---|---|---|
| 흑연 전처리 | BTR X5-1B 흑연, PEO 분자량 2,000,000(Sigma Aldrich). 탈이온수에 PEO 4 wt% 용액, 흑연과 30 min 교반, 120°C 건조 후 피복 분말. 용액 농도 4 wt%와 전극 내 1.25 wt%는 분모가 다르다. | [인쇄] Fig. 5A(p.9), p.12. “The graphite was blended with the aqueous PEO solution at a specific mass ratio and then the dispersion was dried to obtain the PEO-coated graphite.” |
| 건식 필름 | PTFE = Chemours Teflon PTFE 601 X; SP = Timcal; CNT = Cnano. 배합별 혼합, 선속도 20 m/s, 냉각 재킷으로 15°C 미만에서 30 min → 원문 표기 Brabury mixer, 80°C에서 20 min → 100°C 열간 롤, ‘60-ton pressure’로 자유지지 필름 → 전도성 접착제가 미리 도포된 Cu에 120°C 적층 → 45°C 캘린더, 목표 압착밀도까지 → 펀칭. 흑연 전극 120°C 진공 건조. | [인쇄] p.12. “Pressing the admixture in a hot rolling machine at 100°C under 60-ton pressure to form a free-standing electrode film.” 두 번째 믹서 속도는 “at given speed”라고만 한다. 롤 접촉면적이 없어 ton을 응력으로 바꿀 수 없다. |
| 습식 비교 | V는 PVDF/NMP 흑연 슬러리를 고속 혼합하고 Cu에 도포. | [인쇄] p.12. “The slurry was coated on copper (Cu) through a doctor blade.” |
| 전해액과 반전지 | 배터리급 EC, EMC, LiPF₆ 등, MBRAUN Ar 글러브박스 O₂·수분 각각 0.1 ppm 미만. 2032 반전지: 전극 원판 Ø14 mm, Li Ø16 mm, 분리막 Ø19 mm(원문 표기 ‘Celard-2325’ — Celgard 2325로 보임) 두께 **25 µm**·4.549 mg, 셀당 전해액 **120 µl**; 음극 집전체 Cu **8 µm** [인쇄] p.12 [메인 세션 대조 2026-11-30]. 기전 측정은 기본 1 M LiPF₆/EC:EMC(3:7 w/w), F 기원 대조만 1 M LiClO₄/같은 용매. Li/Li 대칭셀에는 공급받은 PTFE 막 사용. | [인쇄] p.11–13, Fig. 3. 단위는 p.12 쪽 렌더로 확인(글 층 추출이 µ를 m로 깨뜨림 — 원문 문제 아님) [메인 세션 대조 2026-11-30]. |
| 이층 파우치 | 양면 흑연 1장을 단면 NM75 2장 사이에 놓고 분리막으로 분리. 양극 50×55 mm, 음극 52×57 mm. Celgard EH2010 두께 **20 µm**, 60 mm (H) × 305 mm (L), 질량 204.409 mg [인쇄] p.13 [메인 세션 대조 2026-11-30]. 이슬점 **−45 °C** 건조실에서 캘린더(‘press to 3.0 g/cm³, under 60 ton’ [인쇄] p.12 [메인 세션 대조 2026-11-30])·펀칭·적층·탭 접합·예비 봉합·건조·주액·formation·탈기·최종 봉합·선별. 파우치당 전해액 4 g, 기본 탄산염/LiPF₆에 1% VC 추가. | [인쇄] p.11–13, Fig. 5I. “1 M LiPF6 dissolved in EC/EMC (3:7, w/w), and +1% VC was used as electrolytes in all pouch cells.” |
| 시험 중 하중 | 절연된 강판 2장, 실리콘 고무 스페이서 1장, 나사 4개로 formation 및 수명 시험 도중 9 psi. [카드 산술] `9 psi × 0.006895 MPa/psi ≈ 0.062 MPa`. | [인쇄] p.13. 제조 롤 하중과 다른 값이며, 이 하중을 제거한 뒤의 치수·기공 측정은 없다. |

‘solvent-free’는 **전극 필름 성형 단계**를 가리킨다. PEO 전처리는 수용액을 사용하며, 완성 셀도 액체 전해액을 사용한다. Cu에 전도성 접착층이 있으므로 이 논문은 primer-free 집전체의 접착 대조도 아니다.

### 4-2. 시험·분석·계산 절차

- **전기화학:** [인쇄] p.13. LAND CT2001A로 반전지 25°C, 0.005–2.0 V, 처음 C/20 세 사이클 후 C/3(흑연 C-rate 기준 340 mAh/g). Li/Li–PTFE 막은 도금/박리 **1.226 mA/cm², 1.226 mAh/cm²**. 파우치는 Maccor 4000와 WVC 온도 챔버; 첫 CCCV 충전 C/20 → 4.2 V 유지, C/100에서 종료; C/5로 2.7 V까지 방전. 다음 두 사이클 C/5, 이후 C/3 충전(4.2 V, C/20 taper)·C/3 방전(2.7 V). 급속충전 방법 범위 1–4 C, Fig. 5G 제시 계열은 1·2·3 C; 급속시험 뒤 방전은 C/5. EIS는 Metrohm Autolab PGSTAT302N, 100 kHz–0.1 Hz, 진폭 10 mV.
- **표면 분석:** [인쇄] p.13–14. Ar에서 해체, 흑연 음극은 DEC로 세 번 세척. PTFE 막은 잔류 ‘dead lithium’ 때문에 **공기 중에서 서서히 산화시킨 후** XPS. 흑연의 전위별 XPS는 0.05 C로 지정 전위에 도달, 그 전위에서 3 h 유지 후 분석하는 pseudo-in situ 방식. SEM FEI-quanta-FEG-250, SEM/EDX F 맵; XPS ESCALAB 250, 단색 Al Kα(여기 에너지 **1,468.6 eV** [인쇄] p.13 — 쪽 렌더에서도 같은 글자라 추출 문제가 아니다 · Al Kα 표준값 1486.6 eV의 원문 오기로 보임 [메인 세션 대조 2026-11-30]); FTIR Bruker Tensor 27; TEM FEI Talos F200X. 단면 TEM의 두께와 SEM 표면 시야가 전체 입자군의 피복률 분포는 아니다.
- **분자 DFT:** [인쇄] p.14. Gaussian 16, B3LYP/6-311++G(d), 중성 PVDF·PTFE 모델 및 라디칼 음이온 기하 최적화와 같은 수준의 진동수 분석. PCM에 *아세톤 유전상수* 20.5 사용(실험 EC/EMC 분자를 명시적으로 배치한 전극 모델이 아님). 전자친화 에너지 `E_EA`, 결합 에너지 `E_b` 계산법은 선행연구 refs. 44–46을 가리킨다. Fig. S4는 사슬 길이를 바꾼 민감도 시험. 전극전위나 ICE에 맞춰 DFT 매개변수를 피팅했다는 보고는 없다. 전위·XPS·FTIR와의 **종류·경향 대조**이지 기하→정량 수명 예측이 아니다.
- **계산 정보의 범위:** 입자군 운동방정식, 접촉법칙, 마찰, 시간 스텝, MPM 격자/FE 요소, 기공 연산자, 헥켈 피팅은 없다. EIS 등가회로의 저항 피팅과 분자 최적화를 압밀 모델 보정으로 세지 않는다. DFT 계산 시간·하드웨어·전체 입력 파일 [미확인].

### 4-3. 이 묶음의 네 질문

| 질문 | 이 논문의 실제 답 · 원문 경계 |
|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말하는가? | **아니오.** 그런 원문 문장이 없다. 계산의 범위를 명시한 문장은 “All theoretical calculations were conducted on the Gaussian 16 software package.” (p.14)이다. DEM 한계의 인용문으로 쓸 수 없다. |
| (ii) 입자 소성·큰 변형이 어려운 이유, 우회와 비용은? | **다루지 않는다.** “The geometric structures of PVDF and PTFE and their corresponding radical anions were executed using the B3LYP method and 6-311++G (d) basis set.” (p.14). 분자 기하를 최적화한 것이며 입자 소성 유동을 근사한 게 아니다. 롤링은 실험이다. |
| (iii) 2D/3D 및 전이? | 실물 시트·입체 셀과 분자 최적화 구조를 다루고 SEM·TEM은 제한된 시야를 보여 준다. “Transmission electron microscopy (TEM, FEI Talos F200X, America) was employed to characterize the morphological features of the PEO layer on graphite particles.” (p.14). 2D 또는 3D **입자 압밀 계산**, 2D→3D 환산, 3D 피복 계측은 없다. |
| (iv) 압력을 뺄 때? | **아니오.** “NM75/graphite pouch cells were compressed under a pressure at 9 psi during formation and cycle life testing processes using a test fixture including two pieces insulated steel plates, one piece of silicon rubber as the spacer, and four screws.” (p.13). 운전 중 누른 시험이다. 전기화학적 방전이나 시트 접기/펴기가 기계적 탈압 곡선은 아니다. |

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | A 접힘, B 첫 반전지 전압, C–D 신품 SEM/F 맵, E–J 사이클 후 망·확대 시야 | 결착과 저전위 안정성을 분리한다. SEM의 끊어진 모양만으로 C–F 결합 절단을 판정하지 않는다. |
| Fig. 2 · `fig_2.png` | A 네 물질 궤도, B PVDF + 전자, C PTFE + 전자 및 세 분기 | 에너지·전극전위·반응속도를 구분한다. |
| Fig. 3 · `fig_3.png` | A–C Li/Li–PTFE 막과 XPS 기준물, D–E LiClO₄ 반전지와 F 1s | LiF의 바인더 기원에 가장 중요한 대조. |
| Fig. 4 · `fig_4.png` | A 첫 리튬화 곡선과 정지 전위, B 같은 전위별 C 1s | 첫 턱의 전위와 이후 표면 반응 진행을 구분한다. |
| Fig. 5 · `fig_5.png` | A–B 피복·두께, C 반전지, D 피크 면적, E/H 신품·사이클 후 SEM, F formation, G 급속충전, I 파우치 수명·구조 | 피복부터 셀 성능까지의 근거를 연결하되 관측량의 분모를 유지한다. |
| Fig. S1 · `fig_S1.png` | 음극 면용량에 따른 계산 GED·VED, 양쪽 y축 | 대형 셀 설계 계산의 출처. |
| Fig. S2 · `fig_S2.png` | 전해액 침지 후 Cu에서 떨어진 V와 붙어 있는 E | 무통전 기계적 부착의 정성 대조. |
| Fig. S3 · `fig_S3.png` | E·V 첫 리튬화 dQ/dV | 약 1.2 V 사건이 E에만 분명하다. |
| Fig. S4 · `fig_S4.png` | PTFE·PVDF 사슬 길이별 LUMO | 짧은 모델을 썼을 때도 순서가 뒤집히는지 점검. |
| Fig. S5 · `fig_S5.png` | 전자 부착 전후 PVDF 결합 길이 | PTFE에서의 F 이탈에 대응하는 계산 대조. |
| Fig. S6 · `fig_S6.png` | 신품·사이클 후 V/E의 C 1s·F 1s | LiPF₆에서 LiF 단독 검출이 불충분함을 보인다. |
| Fig. S7 · `fig_S7.png` | 침지만 한 E의 C 1s | 무통전 화학 변화와 전기화학 반응을 구별. |
| Fig. S8 · `fig_S8.png` | 순수 바인더·사이클 후 전극의 FTIR | C–F 감소와 CH₂ 환경 출현의 독립적 확인. |
| Fig. S9 · `fig_S9.png` | 두 전위에서 생성물/잔존 PTFE 피크 면적 몫 | 전위 의존성; 질량분율 대용 금지. |
| Fig. S10 · `fig_S10.png` | 저함량·고함량 PEO의 국소 TEM 두께 | ‘코팅 있음’만이 아니라 두께·균일성을 본다. |
| Fig. S11 · `fig_S11.png` | A Nyquist·등가회로, B 피복량별 피팅 저항 | 전자 차단의 이득과 계면저항 비용을 함께 기록. |
| Fig. S12 · `fig_S12.png` | 실험 파우치의 초기 CE 이력 | 반전지 곡선으로 잘못 옮기지 않는다. |
| Fig. S13 · `fig_S13.png` | TE 신품/사이클 후 C 1s·F 1s | 피복 후에도 반응 생성물은 있다. |
| Fig. S14 · `fig_S14.png` | 파우치 첫 충·방전 전압 대 절대용량 | 늘어난 것은 특히 *되돌려 받은* 용량이다. |
| Fig. S15 · `fig_S15.png` | 넷째 사이클 기준 유지율; 색 범례가 본문과 불일치 | 기준 용량은 캡션, 셀 군 식별은 Fig. 5I·본문과 대조. |

## 6. Post-processing ★

### 6-1. 곡선을 어떻게 읽었나

아래 [판독]은 첨부 래스터의 표시선 중심을 주 눈금 사이에서 눈으로 보간한 값이다. 오차는 **읽기 폭**이지 반복 표준편차가 아니다. 셀 끝점·피크 면적·막 두께·저항처럼 수치가 이미 글자로 주어진 곳은 [인쇄]를 우선한다. 임의단위 스펙트럼은 수직 축에 공통 눈금이 없으므로 **에너지 위치·피크의 출현과 소실**만 읽었다.

| 판독 대상 | 특징점과 계열별 차이 | 눈금 · 오차 |
|---|---|---|
| Fig. 1B, Fig. 5C: 첫 전압–비용량 | [판독] E는 Q≈0에서 급락한 뒤 Q≈25–35 mAh/g에서 약 0.5 V, Q≈100에서 약 0.13 V, 이후 긴 저전위 구간. V·TE는 같은 0.5 V를 더 작은 Q(대략 10–20 mAh/g)에서 지나며 높은 전위의 E형 턱이 두드러지지 않는다. 되꺼내는 가지의 끝 급상승은 세 경우 모두 대략 320–355 mAh/g 부근. [인쇄] 대표 ICE와 표의 개별 셀 값은 §3-2. | Q 주눈금 100 mAh/g, V 0.5 V; 완만한 곳 ±0.05 V, Q ±10 mAh/g, 수직 가지의 정밀 비교는 피함. |
| Fig. S3: 첫 dQ/dV | [판독] E 검정은 1.5 V 부근에서 거의 0, 1.2 V 눈금 바로 왼쪽 **약 1.17 V**에서 음의 극값 **약 −700 mAh/(g·V)**, 1.1 V 부근 꼬리를 지나 0.9 V 부근에서 다시 0에 가깝다. V 빨강은 이 구간 거의 수평. [인쇄] 본문 귀속 전위는 **약 1.2 V**(p.4). | 전위 주눈금 0.3 V, dQ/dV 500; 피크 위치 ±0.02 V, 깊이 ±70. 이 구간에서 V의 좁은 피크를 읽을 수 없다는 뜻이지 PVDF 환원 전위가 0이라는 뜻이 아니다. |
| Fig. 4A: 전위 선정 | [인쇄] 2.0·1.5·1.0·0.5 V에서 별도 채취, 점선 1.2 V. [판독] 2.0 및 1.5 V 지점은 Q≈0에 몰리고, 1.0 V는 Q≈10–20, 0.5 V는 ≈30–40, Q≈100에서 약 0.15 V, Q≈400에서 0.1 V 미만. | Q 주눈금 150 mAh/g, 전위 0.5 V; ±10–15 mAh/g, ±0.05 V. XPS를 1.2 V 정중앙에서 채취한 것이 아니다. |
| Fig. S4: 사슬 길이 | [판독] 표시된 단위 수 4/6/8/10/12/14/16/18에서 PTFE LUMO 약 −0.28/−0.71/−1.03/−1.23/−1.36/−1.44/−1.50/−1.55 eV; PVDF 약 −0.14/−0.35/−0.42/−0.46/−0.50/−0.52/−0.55/−0.56 eV. 전 구간 PTFE가 낮고 두 계열 모두 뒤로 갈수록 기울기가 작아진다. | 가로 2단위, 세로 0.2 eV; 표식 중앙 ±0.02 eV. 무한사슬 극한값을 피팅한 결과가 아니다. |
| Fig. S11A: EIS 복소평면 | [판독] 네 계열 모두 실수축 약 2–3 Ω에서 출발. 0/0.5/1.25/2 wt%의 첫 넓은 봉우리 `(Z′,−Z″)`는 대략 (14,5)/(16,6)/(16,6)/(22,8.5) Ω, 그 뒤 골은 (21,3)/(23,3.5)/(25,4)/(32,5.5) Ω. 이후 모두 우상향 꼬리. [인쇄] B의 정량값은 §3-4; 회로는 `R_s, R_f‖CPE1, R_ct‖CPE2, W_o`를 표시한다. | 양축 주눈금 10 Ω, x ±2 Ω, y ±1 Ω. 골의 x좌표를 `R_ct`로 읽지 않음. |
| Fig. 5G: SOC–시간 | [인쇄] 3 C, 약 20 min에 80%(p.10). [판독] 0에서 출발, 20 min에서 1/2 C는 각각 약 30/60%; 40 min에서 1/2/3 C는 약 60/93/96%; 60 min에서 약 90/99/99%. 마지막 100% 근방은 1 C 약 90–95 min, 2·3 C 약 65–75 min로 초반보다 계열 차가 작다. | 20 min, 20% 눈금, ±2–3 min·±3%p. CCCV이므로 명목 C-rate × 시간으로 SOC를 정하지 않는다. |
| Fig. 5I: 장기 방전용량 | [판독] 무피복 검정/회색은 formation 뒤 약 120–140 mAh 범위에서 출발, 약 200회에서 약 100/115 mAh, 약 410회 끝에서 약 90/108 mAh. 코팅 파랑/빨강은 formation 뒤 약 255/260 mAh, 1,000회 무렵 약 230–240 mAh, 약 1,700회 끝에서 약 220/227 mAh. 초반부터 절대용량이 서로 다르다. [인쇄] 대표 첫 방전량은 Table S2. | 200사이클, 50 mAh 눈금; ±10–20사이클, ±4–6 mAh. 짧은 곡선 끝을 양 군 공통 수명 판정 시점으로 해석하지 않는다. |
| Fig. S12: 첫 20사이클 CE | [인쇄] 초회·대표 2–3회 값은 Table S2·Fig. 5F(§3-2). [판독] 검정/회색은 2회 약 95–96%, 3회 약 97%, 4회부터 거의 100%; 파랑/빨강은 2회부터 거의 100%에 겹치고 10회와 20회에도 근접한다. 초기 차가 전 구간 같은 크기로 지속되는 그림이 아니다. | 가로 5사이클, 세로 10%p 눈금; 겹친 선의 ±0.5–1%p 차는 분리하기 어렵다. |
| Fig. S14: 첫 formation | [판독] 무피복 충전 가지는 Q≈10–20 mAh에서 약 3.05 V, 100 mAh 부근 약 3.47 V(곡선 화소 디지털화 — 전압 눈금 2.0–4.0 V, 0.25 V = 69 px · Q 0/50/100 mAh = 235/393/551 px · 원래 3.4 V) [메인 세션 대조 2026-11-30], 끝에서 4.2 V; TE는 약 35 mAh에서 이미 3.5 V, 100 mAh 부근 약 3.65 V. 방전 두 곡선은 4.2 V 부근에서 출발해 약 100 mAh에서 3.6–3.8 V에 있으나 무피복 가지가 먼저 꺾여 2.7 V에 닿는다. [인쇄] 두 번째 셀의 첫 충전 끝 308.60/318.45 mAh, 방전 끝 145.32/266.43 mAh(Table S2). | 50 mAh, 0.5 V 눈금; ±5–10 mAh, ±0.05 V. 캡션의 C/20은 첫 충전, 방전은 p.13에서 C/5. |
| Fig. S15: 넷째 사이클 정규화 | [판독] 4회 기준 부근을 모두 100%로 둔다. 짧은 두 곡선(회색/검정)은 약 200회에 약 82/85%, 약 410회 끝에서 약 76/81%; 약 360회에서 일시적으로 약 68/72%까지 떨어진 점이 보인다. 긴 두 곡선(파랑/빨강)은 1,000회 부근 약 90–92%, 끝에서 약 86–87%. 셀 군은 이 그림의 범례가 아니라 Fig. 5I와 p.10으로 식별한다(§11). | 200사이클·10%p 눈금, ±15사이클·±1%p. 87.3%는 [인쇄] p.10, 정밀 끝점 판독값이 아님. |
| Fig. S1: 부하와 설계 에너지밀도 | [판독] x≈1.1/2.2/3.3/8.8 mAh/cm²에서 왼쪽 GED 약 185/227/245/268 Wh/kg(두 번째 점 = 표식 중심 화소 디지털화 — 왼쪽 축 눈금 180–300 Wh/kg 일곱 개, 20 Wh/kg = 136.5 px · x 0 = 왼쪽 축선 · 표식 간격 1.1 mAh/cm² = 118 px → x 2.20 · GED 227.3 Wh/kg · 원래 2.3/221, ±2 밖) [메인 세션 대조 2026-11-30], 오른쪽 VED 약 405/505/550/605 Wh/L. 두 곡선 모두 증가하되 고부하에서 기울기가 작아진다. [인쇄] 별 표식 5.2 mAh/cm²에서 258.7 Wh/kg·582.4 Wh/L. | 주눈금 x 1 mAh/cm², 왼쪽 20 Wh/kg, 오른쪽 100 Wh/L; 약 ±0.1, ±2, ±7. 실험 분산을 나타내는 곡선 아님. |

### 6-2. 분광 패널의 판독과 분모

| 패널 | 계열별 특징 | 판정 경계 |
|---|---|---|
| Fig. 3B–C, Fig. S6A–B | [인쇄] p.6: C 1s의 흑연 sp² 284.5 eV, CF₂–CH₂–CF₂ **또는 C–O** 286.4, PVDF형 CH₂–CF₂–CH₂ 290.9, PTFE 연속 CF₂ 292.58 eV. F 1s는 PVDF형 688–688.8, PTFE 689.67–689.9, LiF 685.5 eV. [판독] PVDF 분말과 V에서는 PVDF형 위치가 유지되고, 신품 PTFE 막은 높은 결합에너지 쪽 단일 주봉, 사이클 후 막은 PTFE와 PVDF형 위치에 어깨/분리 성분이 함께 있다. S6의 신품 E와 달리 사이클 후 E에 약 291 eV 성분이 보이고, **사이클 후 V에도** 약한 LiF 성분이 보인다. | C·F 가로 주눈금 2 eV, 성분 중심 판독 약 ±0.2–0.3 eV. 세로 절대 감도 없음. p.7의 ‘PVDF-like’는 C·F 각각의 국소 결합환경 해석이다. |
| Fig. 3E | [판독] LiClO₄, 1.0 V: F 1s 피팅의 큰 연속 CF₂ 성분 ≈690.0 eV, 인접 CHF–CF₂ ≈689.5, 작은 CH₂–CF₂ ≈688.6, 멀리 떨어진 낮은 LiF 성분(위 p.6 배정). | 2 eV 눈금, ±0.2–0.3 eV. **큰 LiF 피크라서가 아니라 다른 F 공급원을 뺐기 때문에** 의미가 있다. 이 그림에서 LiF 질량을 적분할 수 없다. |
| Fig. 4B, Fig. S7 | [판독] Fig. 4의 2.0·1.5 V에서는 높은 에너지 쪽 ≈293 eV PTFE 성분과 ≈284–286 eV 탄소·산소 성분이 있으나 ≈291 eV 생성물 어깨는 뚜렷하지 않다. 1.0 V에서 어깨가 생기고 0.5 V에서 커진다. 무통전 S7에서는 ≈293 eV PTFE, ≈287 eV C–O, ≈285 및 284.5 eV 탄소 성분은 보이나 ≈291 eV 생성물 주봉은 없다. | 2 eV 눈금, ±0.2–0.4 eV. 286 eV대만으로 H 치환을 단정하면 탄산염 유래 C–O와 겹친다. |
| Fig. S8 | [인쇄] SI p.9: 순수 PVDF의 CH₂ 신축 이중선과 1400–1463 cm⁻¹ 대역, 순수 PTFE의 1219·1155 cm⁻¹ 강한 쌍을 기준으로 한다. 사이클 후 wagging 부근 1437 cm⁻¹ 표기는 **V 칸에만** 있고(E 칸은 같은 부근에 골만 있고 숫자 없음) [메인 세션 대조 2026-11-30], CF₂/CH₂ 쪽 특징은 V 858, E 864 cm⁻¹로 표시. E에서는 순수 PTFE의 강한 신축 쌍이 약해진다. | 파수(cm⁻¹) 단절 축. 투과율은 a.u.이고 곡선이 상하로 분리되어 있어 높이 비율을 수소화 분율로 계산하지 않는다. |
| Fig. S13A–B | [판독] 신품 TE의 C 1s에는 높은 에너지 쪽 ≈293 eV, C–O ≈286–287 eV, 강한 흑연 피크 ≈284.5 eV; 사이클 후 여러 CHF/CH₂ 관련 피팅 성분이 나타난다. 신품 F 1s는 ≈690 eV 중심, 사이클 후 ≈690·689·688·687 eV 부근의 겹친 성분과 ≈685.5 eV LiF 성분이 분리된다. [판독] 사이클 후 F 1s에서는 LiF 성분(그림 안 표지 ‘LiF’ [인쇄] SI p.14)이 피팅 성분 가운데 **가장 높다**(채움 높이 ≈170 px 대 다음 ≈690.2 eV 성분 ≈120 px, 약 1.4배 — 캡션·본문에는 이 비교가 없다) [메인 세션 대조 2026-11-30]. | 각 2 eV 눈금, ±0.3 eV. 이 그림은 **LiPF₆** 계이므로 LiF 세기를 바인더 잔존량으로 환산하지 않는다. |
| Fig. S9 대 Fig. 5D | [인쇄] 두 그림 모두 `A(부분 수소화 CF₂)/[A(부분 수소화 CF₂)+A(연속 CF₂)]`로 읽히는 누적 막대다. **S9은 같은 E 배합 전극을 전위별 다른 반전지(1.0·0.5 V)에서** 비교(45 → 65%; [인쇄] p.13 “charging the half-coin cells … until the voltage reached 2.0, 1.5, 1.0, and 0.5 V, respectively” — §3-3·§6-1의 ‘별도’와 같음) [메인 세션 대조 2026-11-30], **5D는 사이클 후 전극을 바꿈**(E 69 → TE 37%). | 막대 합 100%는 **선택한 두 성분끼리**의 정규화다. 전체 C 1s, 전체 F, 전극 질량을 분모로 하지 않는다. |

형상 근거: [인쇄] Fig. 1C,E의 스케일 바 5 µm, G–J 500 nm, Fig. 5E,H 4 µm. 신품 E에서 흑연 사이를 잇는 가는 구조와 그 영역의 F 맵, 사이클 후 E에서 끊기거나 구멍 난 망, TE에서 사이클 후에도 입자 사이에 남은 섬유를 볼 수 있다. 이는 **선택 시야의 정성 관찰**이다. EDX로 F의 화학상태를, SEM으로 분자 사슬 절단율이나 3D 접촉 면적을 측정한 것이 아니다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 논문 쪽 대조 항목 | 값 · 조건 · 원문 위치 |
|---|---|
| 기계적 접촉과 전기화학적 노출 | 접힘·침지 후 시트 부착은 Fig. 1A·Fig. S2의 정성 관찰. 그와 별개로 25°C 첫 C/20에서 약 1.2 V 환원([인쇄] p.4, Fig. S3). 접촉력·접촉면적 데이터는 없다. |
| 계면막이 있는 흑연의 수송·반응 | 국소 막 21.44 nm(1.25 wt%); 무피복·1.25·2 wt%의 반전지 계면저항 20.94·23.38·29.45 Ω([인쇄] Fig. 5B, Fig. S11, 세 번째 저율 사이클). 단일 접점 또는 막 고유 저항 아님. |
| 공정과 측정 상태 | [인쇄] p.12, Table S3–S4: 100°C 열간 롤 60 ton 표기, 전극 압착밀도 양극 3.0 / 음극 1.4 g/cm³. [인쇄] p.13: 파우치 formation·수명은 9 psi 하중 **중**. 탈압 기공·입자 변형률·Heckel 곡선은 없음. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**비교 원칙:** 우리 랩 기준은 순수 SE 기공률 **10–13%**, LPSCl 진밀도 **1.64 g/cm³**로 고정한다([B] 기준; 이 논문 값 아님). 이 논문의 흑연 전극 압착밀도 **1.4 g/cm³**([인쇄] Table S3–S4)는 재료도, 밀도의 정의도 다르다. 이를 랩 진밀도에 나누어 기공률을 만들지 않는다. 우리 DEM의 **18배 연화, E_eff 1.35 GPa, Heckel P_y 138 MPa**와 MPM의 **E 1.53 GPa, σ_y 0.30 GPa, ν 0.49**는 [B]의 모델 기준이다. DEM 연화는 재배열·입계 미끄럼·미세 파괴 등 빠진 입상 기전을 묶은 유효값이지 문헌 영률이 아니다. 여기에는 이에 대응하는 측정 영률·항복·압밀 항복압이 **없다**.

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 사용할 자리 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 지표의 분모와 관찰 상태를 먼저 정하는 선례. 같은 ‘손실’이라도 첫 ICE, 표면 피크 몫, 넷째 사이클 기준 유지율은 분모가 다르다(Fig. 5D,F,I, Fig. S15). | 기공 연산자는 없다. 수송·열화 후처리에서 **기하 접촉분율 / 전자적으로 노출된 분율 / 분광 피크 면적 몫**을 별도 열로 사전 정의하는 데 쓴다. |
| 단계 7 · 후보 D0의 접촉망 후처리 | 같은 흑연–바인더 인접이라도 막이 전자 전달을 제한하면 환원은 줄고 두꺼운 막은 계면저항을 높인다(Fig. 5C–D, Fig. S10–S11). ‘닿음’과 ‘전자 전달 가능’을 별도 속성으로 둔 두 가설을 비교할 근거다. | DEM 접촉·퍼콜레이션·충전·힘 사슬·파괴를 계산한 논문은 아니다. 흑연–PTFE의 저항 숫자를 NCM–LPSCl 접점 전도도로 쓰지 않는다. |
| 흐름 밖: §8-3 음극 PTFE 열화·대책 | 전해액 염을 바꿔 생성물의 F 기원을 분리하고, 무통전 시편을 붙여 전기화학적 노출 효과를 구분했다(Fig. 3D–E, Fig. S7). 피복 대책은 ICE만이 아니라 되꺼낸 용량과 EIS까지 함께 평가했다(Table S1, Fig. S11). | **액체 LIB에서의 외부 근거**로 인용. 건식 ASSB에서는 전자 접근성·H 공급원·다른 F 공급원·압력 이력을 별도로 검증해야 한다. |
| 단계 1–6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | **해당 근거 없음.** | 메모리·속도장·입자별 접촉·해상도·순수 SE 및 복합체 압밀·탈압, 단위시험, 하중 분담·미끄럼·경계 기억·단일 보정값·형상 변형·AM 파괴를 제공하지 않는다. |

분업에서 이 논문이 가진 것은 **실물 전극의 계면 화학·국소 형상·셀 수준 수송 응답**이다. MPM의 입자 소성 형상 변화·부피 보존 공극 채움·변형률·응력장도, 두 모델 공통의 압력별 기공·Heckel도 없다. DEM과 MPM은 **각자 실험에만** 맞추고 서로에게 맞추지 않는다. 일치는 교차검증, 차이는 놓친 기전 또는 모델 한계의 정량이다. 여기 수치는 어느 모델의 보정 표적도 아니다.

## 9. 적용 인사이트

1. **§8-3의 Li 소모 근거는 Fig. 3D–E로 건다.** 전위를 내렸을 때의 LiF 검출, F 없는 염, PTFE가 유일한 명시적 F 공급원이라는 세 조건을 같이 쓴다. LiPF₆ 셀의 LiF 피크나 낮은 ICE만으로 귀속하지 않는다.
2. **접촉망에 ‘피복된 접촉’을 따로 표시한다.** 단계 7에서 기하학적 인접 면적과 전자가 바인더에 도달할 수 있는 면적을 분리해 비교한다. 전자적으로 막혔다고 Li⁺ 경로까지 동시에 끊는 규칙은 이 논문의 설계 취지와 반대다. 수송 계수는 우리 계의 실험이 필요하다.
3. **코팅량 선정 기준을 결과 전에 고정한다.** 피복 두께/불균일성(TEM), 첫 가역 용량, ICE, `R_f+R_ct`를 함께 기록한다. Fig. S11·Table S1처럼 ICE 하나만 최대화하면 가장 두꺼운 층을 잘못 고를 수 있다. 동일 PTFE·도전재·N/P 대조를 따로 두면 이 논문의 배합 혼입도 줄일 수 있다.
4. **세 가지 성능 주장을 세 줄로 나눈다.** 실제 이층 파우치의 수명, 같은 형식의 급속충전, 대형 셀 설계 계산은 서로 다른 시험/분모다. 장기 시험마다 기준 사이클과 유지 하중도 붙인다(Fig. 5G,I, Fig. S1, Fig. S15, Table S5).

## 10. 인용 가능 문장

**우리 글에 쓸 문장:** “Wei 등은 액체 전해질을 사용한 고부하 건식 흑연 음극에서 약 1.2 V vs. Li/Li⁺의 초기 환원 신호를 관찰했다. 무불소 LiClO₄ 대조에서도 확인된 LiF와 전위별 C 1s 변화는 PTFE의 부분 환원·탈불소화를 지지한다. 흑연의 PEO 피복은 이 반응을 억제했으나, 이 결과로부터 전고체 음극의 Li 소모량을 직접 산출할 수는 없다.” (p.4–10, Fig. 1–5, Fig. S3, Fig. S7–S9.)

다음은 용도별 원문이다. **관찰을 서술한 문장**과 **저자가 원인을 귀속한 문장**을 구별한다.

| 성격 | 원문 | 위치 |
|---|---|---|
| 문제 설정 | “However, its use in graphite anodes is hindered by a tendency to undergo reduction at low potentials, causing substantial capacity loss.” | p.2, Summary |
| 저자의 기전·전위 주장 | “Herein, we identified an irreversible reductive of PTFE at ∼1.2 V vs. Li/Li+, involving partial substitution of F atoms with H in its carbon chain and subsequent LiF formation.” | p.2, Summary |
| 관찰된 상충 | “However, the incorporation of PTFE binder into graphite anodes results in a significant reduction in initial Coulombic efficiency of the cell (Figure 1B).” | p.4 |
| 신호의 귀속과 인과 주장 | “In comparison to V-graphite/Li half-cell, E-graphite/Li half-cell exhibits a voltage plateau during initial charging (lithiation) at approximately 1.2 V (Figures 1B and S3), which may be attributed to the reduction reaction of PTFE, which is directly responsible for a Coulombic efficiency 21% lower than that of V-graphite.” | p.4; `may be attributed`와 `directly responsible`는 같은 수준의 측정이 아님 |
| 사슬 길이 계산 관찰 | “It is observed that as the chain length increases, both polymers experience a gradual decrease in reduction stability followed by stabilization.” | p.6 |
| 계산 비교 | “By contrast, the structural change of reduced PVDF is almost negligible (Figure S5).” | p.6 |
| 저자 기전 | “The F ions generated by the reduced PTFE readily react with Li+ in the electrolyte to produce LiF, which is primarily responsible for the low initial Coulombic efficiency of E-graphite electrode.” | p.6; LiF 양으로 ICE를 닫은 수지는 없음 |
| 무통전 대조 | “No shift in the characteristic peaks of PTFE was observed during this analysis (Figure S7).” | p.6 |
| 무통전 대조 해석 | “This outcome further substantiates the proposition that alterations in PTFE are a consequence of electrochemical rather than chemical decomposition.” | p.6 |
| 대안 설명 | “However, it should be noted that the observed peak of LiF in the E-graphite (Figure S6) after cycling may potentially stem from the reduction of LiPF6-containing electrolyte.” | p.7 |
| 염 교체 해석 | “This observation also suggests that the reduction decomposition potential of PTFE is independent from the lithium salt.” | p.7; **시험한 두 염 밖으로 일반화하지 않음** |
| 전위 의존 관찰 | “Specifically, the proportion of PTFE reduction products increased from 45% at 1.0 V to 65% at 0.5 V (Figure S9), further substantiating the continuous reduction of PTFE at low electrode potential.” | p.8; proportion의 실질 분모는 두 피크 면적 |
| 중간층 선정 | “PEO, which has been investigated as a polymer electrolyte for decades, possesses all of these merits.” | p.8; 앞 문장의 요건은 환원 안정·전자 차단·Li⁺ 통과 |
| 코팅 형상 | “At a PEO content of 0.5 wt %, an uneven coating is observed on the graphite surface (Figure S10A).” | p.10 |
| 코팅 형상 | “A 1.25 wt % PEO coating achieves a thin and uniform coating (Figure 5B).” | p.10 |
| 비용·한계 | “Larger PEO coating amount, however, leads to higher interphasial resistance (Figure S11) and a decrease in the discharge capacity of the battery.” | p.10 |
| 저자 선택 | “Taking all these performance factors into account, we have identified 1.25 wt % as the optimal for PEO coating content.” | p.10 |
| 피복 후 관찰 | “In the anode half-cell, the original reduction peak corresponding to PTFE decomposition disappeared in coated TE-graphite (Figure 5C).” | p.10 |
| 급속충전 | “When charged at 3C, it reaches an state of charge (SOC) of 80% within a mere 20 min.” | p.10 |
| 시험 온도 | “For the pouch cells, all cells are charged and discharged at 25°C as well.” | p.13 |
| 측정 절차 | “Subsequently, the cells were maintained at these constant voltage states for 3 h each to reach equilibrium, before conducting XPS analysis.” | p.13 |
| 계산 용매 근사 | “The polarized continuum model (PCM) in conjunction with the dielectric constant of acetone (20.5) was adopted to consider the effect of solvent.” | p.14 |
| 계산 에너지밀도 | “The calculated GED is 258.7 Wh/kg and the VED is 582.4 Wh/L.” | SI p.2, Fig. S1 캡션 |
| 수명 분모 | “Utilizing 4th cycle discharge capacity as 100% capacity retention reference.” | SI p.16, Fig. S15 캡션 |

## 11. 주의/한계

**원문 내부 불일치 및 대조 결과**

| 쟁점 | 양쪽 근거 · 확인 | 카드 처리 |
|---|---|---|
| 에너지밀도와 실험 셀의 크기 | p.1–3의 표지·요약은 258.7 Wh/kg 파우치의 실증처럼 읽힌다. Fig. S1은 “We calculated the cell energy densities based on 100Ah pouch cells with stacking architecture”; Table S5는 95.6 Ah, 실제 Table S3–S4는 공칭 약 220/224 mAh [인쇄]. [카드 산술] `95.6 Ah/0.220 Ah ≈ 435`. | 설계 계산과 수명 실측을 한 셀의 두 성능처럼 결합하지 않는다. |
| 계산 셀의 부피 | [인쇄] Fig. S1의 외형 **580×114×9 mm**, Table S5의 부피 **598.88 mL**. [카드 산술] `580×114×9/1000 = 595.08 mL`, 차 `3.80 mL`(약 0.63%). 외형으로 나누면 `348.8/0.59508 ≈ 586.1 Wh/L`, 표 부피로는 인쇄값 582.4 Wh/L와 일치. | 외형 반올림 가능성; 원치수를 역으로 고치지 않는다. |
| 부하·대조 배합 | Fig. S1 캡션은 두 셀 모두 양/음극 4.8/5.2 mAh/cm²라 하지만 Table S4의 E 셀은 4.9/5.1. [카드 산술] `5.2/4.8 ≈ 1.08`(TE), `5.1/4.9 ≈ 1.04`(E), 각 표와 일치. p.12, Table S3–S4에서 PTFE 및 도전재 함량도 다르다. | 파우치 전체 차이를 코팅 한 변수의 인과 효과 크기로 쓰지 않는다. p.4의 *반전지* 등부하 비교와도 분리한다. |
| 피크 면적비 방향 | p.10의 서술 순서(PTFE 피크와 생성물 피크의 “area ratio”, TE가 더 낮다고 기술)를 `PTFE/생성물`로 읽으면 Fig. 5D와 반대다. [카드 산술] 이 순서라면 `31/69 ≈ 0.45 → 63/37 ≈ 1.70`으로 **증가**. **낮아진 것**은 생성물의 몫 69 → 37% [인쇄] 또는 생성물/잔존물 비다. | 항상 분자·분모와 화학종을 함께 적는다. |
| S12·S15 시료명·색 | 두 캡션 모두 TE/TE로 중복. S12 실제 범례는 NM75/E와 NM75/TE 파우치인데 p.10에서는 반전지를 설명하는 문단에서 S12를 인용한다. S15 범례는 긴 파랑·빨강을 E, 짧은 회색·검정을 TE로 표시해 Fig. 5I·p.10과 **반대**다. | S12는 파우치로 읽는다. S15는 정규화 기준에 사용하고 장기 성능의 셀 군 귀속은 Fig. 5I와 본문에 따른다. S15만으로 개별 셀 번호를 복원하지 않는다. |
| 장기 횟수와 ‘initial capacity’ | Fig. 5I·Fig. S15 내부 주기는 ‘4–1500 cycles C/3’이지만 x축·곡선은 약 1700까지, 본문 p.10–11은 1700회·87.3% [인쇄]. S15 캡션의 기준은 **4회째**. p.10에서 인용한 초기 방전량과 ICE는 Table S2의 반복 평균이 아닌 개별 셀. | ‘1700회’는 본문 보고, ‘4–1500’은 그림 주기로 둘 다 남긴다. 87.3%를 첫 formation 방전량에 곱해 끝 용량을 복원하지 않는다. |
| ‘직접 소모’와 ICE의 크기 | [카드 산술] §3-2의 평균 E−V 비가역 차 `94.64 mAh/g` 대 E의 모든 F→LiF 직접 전하 상한 `≈16.5 mAh/g_흑연`. 표면 화학종 존재만으로 두 양이 같아지지 않는다. | LiF 생성은 지지, **전체 ICE 차가 LiF 양이라는 강한 해석은 비지지**. 다른 비가역반응·이용률 및 배합·공정 차의 정량 분리는 없다. |
| 압력·단위 | [인쇄] p.12–13(쪽 렌더로 확인): 음극 Cu **8 µm**, 코인 분리막 **25 µm**·4.549 mg, 주액 **120 µl**, 파우치 분리막 **20 µm**, 건조실 이슬점 **−45 °C**. Table S5 **설계** 값 8 µm Cu·20 µm 분리막과도 같다. 처음 판의 ‘8-mm·25 mm·120 ml·20 mm·45°C’는 글 층 추출이 µ를 m로, −를 빈칸으로 깨뜨린 것이고 원문 문제가 아니다 — 그 위에 세운 분리막 부피 산술은 뺐다 [메인 세션 대조 2026-11-30]. | 제조 ‘60 ton’(열간 롤·파우치 캘린더 둘 다)은 니프 면적 없는 하중 표기다. MPa로 바꾸지 않는다. |
| 표준 보고 확인서와 실제 통계 | Sup2 p.2는 개별 용량·CE와 평균·표준편차 항목을 확인했지만 제공된 Table S1–S2에는 개별값과 평균만 있고 SD 열은 없다. Table S2 TE 방전의 인쇄 평균은 265.91 mAh; [카드 산술] 표시값으로 `(264.25+266.43+267.07)/3 = 265.9167 mAh`(통상 반올림 265.92). | 마지막 자리 반올림·원자료 자릿수 문제로 남긴다. 체크 표시를 독립적 오차 추정 또는 장기시험 3반복의 증거로 쓰지 않는다. |

그 밖의 한계: Fig. S7은 무통전 **흑연 전극** 대조이지 Li 금속과 접촉한 막의 모든 화학적 변화를 제거하는 대조는 아니다. 막 XPS는 공기 중 안정화 과정을 거쳤다. 피크 분해는 국소 결합환경에 대한 배정이며 라디칼의 수명·수소의 출처·LiF 몰수를 직접 측정하지 않았다. 부분 불소화 바인더의 분자 설계(p.11)는 제안이지 검증된 두 번째 대책이 아니다.

## 12. 참고문헌 — 우리가 더 볼 것

아래는 p.15 원문 참고문헌 목록의 표기이며 이 네 편의 결과를 이번 카드에서 직접 확인한 것은 아니다. 목록에 없는 DOI는 보태지 않았다.

- **[29]** Guobao, L., Rongjian, X., and Chen, L. (1996). The influence of polytetrafluorethylene reduction on the capacity loss of the carbon anode for lithium ion batteries. Solid State Ion 90, 221–225. — 초기 용량 손실과 PTFE 환원의 역사적 귀속을 원문으로 확인할 출발점.
- **[31]** Liu, W., Huang, X., Guobao, L., Wang, Z., Huang, H., Zhonghua, L., Xue, R., and Chen, L. (1997). Electrochemical and X-ray photospectroscopy studies of polytetrafluoroethylene and polyvinylidene fluoride in Li/C batteries. J. Power Sources 68, 344–347. — PTFE·PVDF의 저전위 거동을 직접 비교한 선행 분광 자료 후보.
- **[22]** Tao, R., Steinhoff, B., Sawicki, C.H., Sharma, J., Sardo, K., Bishtawi, A., Gibbs, T., and Li, J. (2023). Unraveling the impact of the degree of dry mixing on dry-processed lithium-ion battery electrodes. J. Power Sources 580, 233379(원문 p.15 렌더 · 정본 카드 `tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode`의 DOI와 같은 번호 — 원래 233579; 정본 카드 있음 → 🔗) [메인 세션 대조 2026-11-30]. — 피복뿐 아니라 출발 혼합 상태가 접촉·결착을 바꾸는지 확인할 후보.
- **[23]** Tao, R., Steinhoff, B., Uzun, K., La Riviere, B., Sardo, K., Skelly, B., Hill, R., Cheng, Y.-T., and Li, J. (2023). Correlation among porosity, mechanical properties, morphology, electronic conductivity and electrochemical kinetics of dry-processed electrodes. J. Power Sources 581, 233481.(자기 수정 문장을 원문 p.15 최종값으로 정리) [메인 세션 대조 2026-11-30] — 건식 전극의 기공·형상·전자전도 상관 대조 후보.

## 13. [미확인] 목록

- 동일 조건에서 측정한 **PVDF 환원 개시 전위**, PTFE–PVDF 개시 전위차, ASSB에서의 대응 전위·생성물·Li 재고 손실량.
- LiF 절대량, 바인더 1 g당 실제 소비된 Li, H 공급원별 기여, 유기 SEI와 바인더 환원의 정량 분리. XPS 원시 스펙트럼·피팅 제약·시편 간 분산, 피복률과 두께의 전 입자 통계, 국소 전자 터널링·Li⁺ 전도도.
- 열간 롤 지름·폭·니프 면적·갭·통과 속도·정확한 횟수, 혼합기 용적·충전 높이·두 번째 믹서 속도, 금형/벽 시편 기하·재질 및 마찰, 하중–변위 이력, 탈압 후 두께 회복. 본문은 롤 성형이며 가루 일축 금형 시험을 제시하지 않는다.
- 실제 코인셀의 Li 포일 두께·과잉 용량, 이층 수명 셀의 실측 질량 기준 GED/VED.(집전체·분리막 두께·주액 단위·이슬점 부호 항목은 p.12–13 쪽 렌더로 확정돼 뺌 — §11) [메인 세션 대조 2026-11-30]
- 사이클 후 분석 시편(Fig. 1E–J · 3B–C · 5D · 5H · S6 · S8 · S13)의 사이클 수, Li/Li PTFE 막 셀의 사이클 수·시간(p.13에는 1.226 mA/cm²·1.226 mAh/cm²만 인쇄) [메인 세션 대조 2026-11-30]
- 전극 성분 진밀도와 압력별 기공, 입자 경도·항복·크리프·파괴, 3D 접촉망 통계. DEM/MPM/입자별 FE 보정이나 상호 전이 없음.
- 동일 PTFE·도전재·N/P에 PEO만 다르게 한 파우치의 장기 대조, 장기시험 원자료와 S15 정정 범례. DFT 입력 좌표·계산 비용. p.11은 데이터에 대해 lead contact에 요청할 수 있다고만 한다.

## 🔗 관련 카드

- [`lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode`](lee2026_li_underlayer_primer_free_dry_prelithiated_thick_anode.md) — b24 L372의 서지 출처. 연결점은 건식 음극의 첫 Li 손실이며 이 논문의 해법은 사전 리튬화가 아니라 **흑연 PEO 피복**이다.
- [`schmitt2026_chemomech_stability_dry_cathode_separator_sheets`](schmitt2026_chemomech_stability_dry_cathode_separator_sheets.md) — b27 L421의 제목 출처. 건식 시트의 결착과 음극 전위에서의 환원 안정성을 구별할 때 연결한다.
- [`tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode`](tao2023_dry_mixing_degree_ptfe_fiberization_dry_nmc622_cathode.md) — 이 논문 ref [22]: 건식 혼합 정도 ↔ PTFE 섬유화 · 전극 성능 (건식 공정 선행 · p.3) [메인 세션 연결 2026-11-30]
- [`han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode`](han2024_fec_mitigates_ptfe_decomposition_dry_thick_graphite_anode.md) — 같은 반응 축 · 다른 대책: 건식 PTFE 후막 흑연 음극의 첫 리튬화 PTFE 환원 분해를 FEC 로 완화 (환원 전위 표기는 그 카드 ≈0.3–0.55 V ↔ 이 논문 약 1.2 V) [메인 세션 연결 2026-11-30]
- [`lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode`](lee2025_pvp_ptfe_binary_binder_dry_thick_graphite_anode.md) — 같은 문제 · 다른 대책: 건식 PTFE 후막 흑연 음극에 PVP 를 더한 이원 바인더로 ICE 개선 [메인 세션 연결 2026-11-30]
- [`zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode`](zhang2026_mixing_sequence_shear_speed_ptfe_fibrillation_dry_graphite_anode.md) — 건식 PTFE 흑연 음극의 혼합 순서 · 전단 속도 · 이 논문을 PTFE 전기화학 제약 문헌으로 인용 [메인 세션 연결 2026-11-30]
- [`lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer`](lee2023_dry_processed_sse_film_ptfe_fibrillation_bilayer.md) — 같은 묶음 (N-96) · ASSB 쪽 짝: 황화물 SE 막 안 PTFE 가 Li 접촉 · 저전위에서 환원 (LiF · sp² 탄소) 되어 누설 경로가 됨 [메인 세션 연결 2026-11-30]
- 제공된 서지에서 타 카드 오류는 확인되지 않았다. 같은 제1저자·같은 해 카드 및 두 인용 줄의 문맥은 **정본 확인 못 함 (API)**.

<!-- 끝 보고
slug wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode · 카드 약 300줄
크롭: 첨부로 본 20 / 안 본 5(표 글 확인) · 손 크롭·재크롭 없음(작성 모델 기준 — 받은 크롭 중 손 크롭 5 · 다시 자름 4는 Claude 조수 몫 [메인 세션 대조 2026-11-30])
INDEX_DEM 제안: 흐름 밖 §8-3 건식 공정·음극 PTFE 열화와 전자 접촉 차단
서지: 후보 행과 일치 · queue의 단독 Author는 PDF 메타데이터의 축약, 본문 저자 13명
핵심: 약 1.2 V vs. Li/Li⁺ · 무불소 염 1.0 V에서 LiF · 파우치 대표 ICE 47.09% → 83.66%
카드 문제: 원문 S15 범례 반전·S12/S15 캡션·대조 배합·실측 대 설계 에너지밀도·단위 주의(→ 단위는 글 층 추출 문제로 확인, 원문 문제 아님 [메인 세션 대조 2026-11-30]); 타 카드 오류 단정 없음
남은 미확인: PVDF 개시 전위 · ASSB의 Li 소모량 · 롤 접촉압과 탈압 거동
못 한 것: 정본 검색·파일 쓰기·INDEX/비교 문서 갱신·커밋/push(실행기·메인 세션 몫)
comparison_vs_ours_DEM: 기하 접촉과 전자적으로 노출된 접촉을 분리하는 결과 전 대조; 압밀 절대값 없음
남의 카드 🔗 제안: b24·b27 → wei2024_ptfe_dry_binder_reduction_high_loading_graphite_anode (액체 LIB 음극 PTFE 환원·PEO 대책)
의도 대조: 일부 (액체 LIB의 경로·대책은 채움, ASSB 직접 정량은 없음)
-->
