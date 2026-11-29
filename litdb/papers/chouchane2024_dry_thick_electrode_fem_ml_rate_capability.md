<!-- digest 2026-11-29 · OpenAI API (3 순위 DEM 카드 기준) · slug `chouchane2024_dry_thick_electrode_fem_ml_rate_capability`
본 카드의 꼴 = [E] chaudhuri2006_cohesive_mixing_tumbling_blender_bond_number_rotation_speed. 후보 N-107 · 정독 176.
쪽 표기: 본문 PDF p.1–7 = 인쇄 1480–1486 (인쇄 쪽 = 1479 + PDF 쪽). SI p.1–13은 보충 PDF의 쪽 순서. 서지는 본문 첫 쪽과 머리글, 소속은 본문 p.6 및 SI p.1, 참고문헌은 받은 참고문헌 쪽의 글 층 기준(해당 쪽의 별도 렌더는 없음).
[인쇄] = 본문·SI·표·캡션·그림 글자. [판독] = 첨부 크롭에서 가까운 눈금 사이를 눈으로 보간한 근삿값(오차는 판독 폭이지 표본 오차가 아님). [카드 산술] = 출처 값과 식으로 계산. [미확인] = 받은 본문+SI에 명시되지 않음. 저장소 파일을 못 본 사정은 ‘API 대조 보류’로 따로 표시.
첨부로 본 크롭 10: fig_1.png, fig_2.png, fig_3.png, fig_4.png, fig_5.png, fig_S1.png, fig_S2.png, fig_S3.png, fig_S4.png, fig_S5.png.
첨부 안 된 크롭 5: sch_1.png(본문 p.2 Scheme 1, 순서·스케일은 해당 쪽과 캡션), tab_S1.png, tab_S2.png, tab_S3.png, tab_S3b.png(SI p.8–11 Table S1–S3, 값·단위는 PDF 표의 인쇄 글자). 이 다섯 PNG 자체를 본 것으로 세지 않는다.
손 크롭·다시 자른 것 없음(크롭은 실행기 몫). 저장소 안내 PDF·소스·파일 목록은 첨부되지 않아 repo 크롭 및 figures.json 항목을 만들지 않음. -->

# 건식 NMC811 후막의 미세구조에서 입자별 방전 이용률을 읽는 FEM–랜덤 포레스트 — 전해액 경로 굴곡도와 입자 부피가 큰 설명력을 보이고, 저이용 집전체 쪽에만 분쇄 입자를 섞자 1C 비용량이 계산에서 11%, 반쪽전지에서 약 125% 증가했다 · 압밀·탈압 모델이 아닌 STEP4 율 특성 선례 — Chouchane et al. (ACS Energy Letters, 2024)

> slug `chouchane2024_dry_thick_electrode_fem_ml_rate_capability` · DOI `10.1021/acsenergylett.4c00203` · type `3D 확률적 전극 생성 + 전기화학 FEM + 입자별 랜덤 포레스트 회귀·SHAP + 건식 이층 전극 실험` · PDF `4d332887-107._Improved_rate_capability_for_dry_thick_electrodes_through_finite_elements_method_and_machine_learning_coupling.pdf` · digested `2026-11-29` · status 🟡 (메인 세션 대조 전)
> 작성: OpenAI API (모델 gpt-6.2-astra · 추론 xhigh) · 2026-11-29 · 메인 세션 대조 전
>
> **원제**: Improved Rate Capability for Dry Thick Electrodes through Finite Elements Method and Machine Learning Coupling
> **저자 · 소속**: Mehdi Chouchane (Pritzker School of Molecular Engineering, University of Chicago), Weiliang Yao · Ashley Cronk (Materials Science and Engineering, University of California San Diego), Minghao Zhang* (Department of NanoEngineering, University of California San Diego), Ying Shirley Meng* (Pritzker School of Molecular Engineering, University of Chicago; Department of NanoEngineering, University of California San Diego). *교신. *ACS Energy Letters* **9**, 1480–1486 (2024) · DOI `10.1021/acsenergylett.4c00203` [인쇄 본문 p.1·6, SI p.1].
> **이웃 카드 (링크만)**: [`kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode`](kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode.md) · [`comparison_vs_ours_DEM`](../comparison_vs_ours_DEM.md)
> **절대값 전이**: 안 된다 — 액체 전해액을 넣은 NMC811/VGCF/PTFE 전극의 방전이다. 전해액 속 굴곡도·입자 이용률·율 성능은 LPSCl의 소성, 고체 접촉면의 이온전도, 가압 중 기공률 또는 탈압 뒤 회복량과 다른 양이다.

## 0. 결론 먼저 — 우리에게 왜 필요한가

**건식 후막 FEM+ML의 정본으로 읽을 이유는, 전극 하나에서 용량 값 하나만 얻는 대신 입자마다 기하와 방전 상태를 짝지어 대리 모델을 만들고, 그 모델이 지목한 위치를 바꾼 설계를 실제 셀에서 시험했기 때문이다.**

| 우리 질문 | 이 논문이 주는 것 | 표지 · 쪽 |
|---|---|---|
| 적은 수의 비싼 FEM에서 학습 표본을 어떻게 얻나? | 확률 전극 10개 → 경계 입자를 뺀 NMC 입자 2,076개 → 각 입자의 전극 방전심도(DOD) 25·50·75·100% 시점 → 관측 8,304개. 독립 전극이 8,304개인 것은 아니다. | [인쇄] 본문 p.2 Scheme 1, SI p.2 |
| 무엇을 빨리 예측하나? | 입자 부피·전해액 접촉면적·두께 위치·탄소-바인더 영역(CBD) 접촉면적·입자 깊이까지의 전해액 굴곡도 → **그 시점의 입자 평균 SOD**. FEM 대비 평균 오차 0.042, 평균 상대오차 7.3%. FEM 수 시간 ↔ 예측 약 1분. | [인쇄] 본문 p.2–3 Fig. 1 |
| 왜 집전체 쪽을 바꿨나? | 분리막에서 안으로 갈수록 이온 경로의 굴곡도가 대체로 높고 NMC 이용률이 낮다. 큰 입자군의 SOD 분포도 낮은 쪽에 있다. 이용률이 낮은 집전체 쪽 층의 **NMC 중** 25 wt%를 분쇄 NMC로 대체하고 분리막 쪽은 그대로 두었다. | [인쇄] 본문 p.3–4 Fig. 2·3 |
| 율 특성에서 무엇이 검증됐나? | 약 8 mAh/cm²의 Li 반쪽전지, 충전 C/5 고정. 단층 → 이층 평균 방전 비용량: C/2에서 135 → 168, 1C에서 38 → 86 mAh/g<sub>NMC</sub>. 같은 방향의 개선은 FEM에서도 나왔으나 **1C 개선 폭은 FEM +11%**다. | [인쇄] 본문 p.4–5 Fig. 3·4, SI p.11 Table S3 |
| 가압·탈압 비교 문서에는 어디에 넣나? | 형상이 이미 주어진 다음의 **구조 → 수송·이용률 → 설계 검증**에 놓는다. 논문 속 ‘dry’는 무용매 전극 **제조**를 뜻한다. | [인쇄] SI p.1–2, 본문 p.2·4–5 |

⛔ 롤을 써서 시편을 만들었다는 사실은 롤 압력을 풀었을 때의 입자 역학을 풀었다는 뜻이 아니다. 이 논문에는 DEM 접촉 법칙, MPM, 압력–기공 곡선, 하중 분담 또는 탈압 곡선이 없다. 또한 **7.3%는 FEM의 입자 SOD에 대한 오차**이지 실험 비용량에 대한 오차가 아니다.

## 0-1. ★ 고른 의도 대조

후보 표 N-107의 의도: 건식 후막 FEM + ML — `comparison_vs_ours_DEM.md`가 “확보 1순위 정본 (papers/ 미보유)”으로 지목했지만 가압·탈압과 거리가 있어 다섯에 넣지 않았던 문헌. 출처 꼬리는 `[b23 · kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode · L392]`와 `[L3 · comparison_vs_ours_DEM · 묶음 L125]`다.

| 의도의 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| 건식 후막 FEM + ML | **채움** | NMC811:VGCF:PTFE = 93:5:2 wt%, 30 × 30 × 150 µm³ 형상의 3D 방전 FEM과 랜덤 포레스트. 실험도 건식 혼합·성막·열 캘린더링, 셀에는 액체 전해액 사용 [인쇄 본문 p.2, SI p.1–2]. |
| 대리 모델·설계 → 구조 ML 예측의 선례 | **대리 모델은 채움, 설계 → 구조 ML은 일부** | 저자들의 **구조 생성기는 확률적 MATLAB 배치 알고리즘**이다. ML이 학습한 사상은 그 구조의 관측량 → FEM 입자 SOD. SHAP 해석 → 사람이 이층을 제안 → 새 FEM·실험으로 확인한다 [인쇄 본문 p.2–5 Scheme 1, Fig. 1–4]. |
| STEP4 율 특성에 쓸 입력·출력·표본·검증 | **채움** | §3-1 표. 한 방전율(1C)의 네 DOD로 만든 학습 자료와 C/10–1C 실험 율 시험을 분리한다 [인쇄 SI p.1–2]. |
| 가압·탈압과 거리가 있어 압밀 근거 다섯에서는 제외 | **채움** | 60 °C 캘린더링 실험은 있으나 압력, 누른 채/뺀 뒤 짝측정, 진밀도 기준은 [미확인]. Table S3의 기공률은 제조 전극의 비교값이다 [인쇄 SI p.1·11]. |
| 저자 공개 자료의 실체·재현 설정 | **일부** | 본문 Data Availability Statement의 URL과 [F] 사본 주소가 일치한다 [인쇄 본문 p.6]. 본문·SI로 생성 절차와 RF의 보고 설정은 확인했다. 두 안내 PDF와 코드는 이번 입력에 없어 구현 기본값·본문과의 차이는 대조 보류. |
| “확보 1순위 정본”·2차 인용의 일치 | **선정 기록과 서지의 범위에서 채움** | 받은 L392 인용의 저자 순서·제목·학술지·권·쪽·해는 첫 쪽과 일치. L125의 ‘순위’는 논문 주장이 아니라 큐레이션 기록이다. 두 문서의 미첨부 줄과 정본 보유 상태: **정본 확인 못 함 (API)**. 메인 세션 확인: 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI · 제목) [메인 세션 대조 2026-11-30]. |

## 1. 한 줄 요약

비슷한 두께·로딩의 전극을 통째로 회귀하지 않고 **라벨 붙인 실제 형상의 입자**를 관측 단위로 삼으면, 후막의 어느 깊이에서 어떤 입자가 덜 쓰이는지 찾고, 그 층만 바꾸어 고율 방전 개선의 방향을 시험할 수 있다. 단, 같은 전극에서 나온 많은 입자 행이 새 전극에 대한 검증을 대신하지는 않는다.

## 2. 메타

| 저자 | 저널 / 년 | DOI | 소재 | 연구 유형 |
|---|---|---|---|---|
| Mehdi Chouchane, Weiliang Yao, Ashley Cronk, Minghao Zhang*, Ying Shirley Meng* | *ACS Energy Lett.* **9**, 1480–1486 (2024) | `10.1021/acsenergylett.4c00203` | LiNi₀.₈Mn₀.₁Co₀.₁O₂(NMC811) 후막 양극, VGCF, PTFE, 액체 전해액, Li 금속 상대전극 | Letter · 확률 미세구조·전기화학 FEM·설명 가능한 ML·건식 이층 반쪽전지 실험 |

- [인쇄 본문 p.1] 접수 2024-01-19 · 수정 03-05 · 승인 03-07 · 발행 03-12. 제목은 PDF 문서 정보의 `nz4c00203 1..7`이 아니라 첫 쪽의 원제다.
- [인쇄 본문 p.6] 교신 `miz016@eng.ucsd.edu`, `shirleymeng@uchicago.edu`. NMC811 공급 LG Chem, PTFE 공급 Chemours. 저자 신고 경쟁 이해관계 없음.
- SI: `a338cf24-107._Sup_Improved_rate_capability_for_dry_thick_electrodes_through_finite_elements_method_and_machine_learning_coupling.pdf` — 제조·측정·계산 방법, Fig. S1–S5, Table S1–S3 및 참고문헌. SI 표지의 *Machine-Learning* 표기와 구분해 서지에는 본문 제목을 썼다.

## 3. 핵심 수치

### 3-1. 구조 관측량 → 입자 표적 → 전극 율 특성: 어느 수준에서 무엇을 검증했나

| 수준 | 입력 | 출력 | 표본 수·조건 | 검증·오차·한계 |
|---|---|---|---|---|
| 설계 → 구조 | PFIB 실입자 형상 라이브러리, 전극 상자, 목표 NMC량, 섬유상 CBD; 이층은 층별 입도 조성 | 개별 NMC에 라벨을 붙인 3D 구조 | 30 × 30 × 150 µm³, 평균 입자 지름 7 µm; 서로 다른 전극 10개 [인쇄 SI p.2] | 방전 비용량의 **전극 간** 표준편차 약 8 mAh/g<sub>NMC</sub> [인쇄 SI p.2]. 저자의 대표체적 선택 근거이지, 횡단면 크기를 바꾼 수렴 시험은 아니다. |
| 구조 → FEM | 라벨 메시, 각 상/경계의 전기화학식, 완전 탈리튬 초기상태 | 1C에서 입자별 평균 리튬화 정도(SOD), 공간 분포 및 전극 방전 결과 | 약 200만 사면체, 8 mA/cm², 종지 3.0 V [인쇄 SI p.2]; 전류 표기는 §11 참조 | FEM을 RF의 교사로 썼다. 개별 입자의 실제 리튬 농도를 측정해 라벨로 쓴 것이 아니다. |
| 구조 인자 → RF | ① NMC 부피 ② 전해액과 닿는 활성 표면적 ③ 두께 위치(집전체 = 0) ④ CBD 접촉 표면적 ⑤ 분리막 평면부터 입자 평면까지 전해액 경로의 tortuosity factor(TauFactor) [인쇄 본문 p.2–3] | **주어진 DOD에서 개별 입자의 평균 SOD**. 직접 표적은 C-rate, 셀 전압, 비용량 또는 입자 내부 복셀장이 아니다. | 경계 제외 전극당 약 200입자, 합 2,076입자 × DOD 25·50·75·100% = 8,304 관측 [인쇄 SI p.2] | 10%를 검증 자료로 두고, 나무·분기 수 탐색에는 10-fold. scikit-learn RF, 나무 500개, 원문 표현 “a maximum number of 4 branches per tree” [인쇄 SI p.2]. 이것을 확인 없이 `max_depth=4`로 번역하지 않는다. |
| RF ↔ FEM | 검증 자료의 같은 입자·시점 | x = FEM SOD, y = ML SOD | Fig. 1A의 점 하나 = 한 DOD의 한 입자 [인쇄 본문 p.2] | “average error” 0.042, 평균 상대오차 7.3%(각 절대오차/FEM SOD). 학습 1시간 미만, 예측 약 1분, FEM 한 회 수 시간; 저자가 보고한 예측 시간 차수 약 10² [인쇄 본문 p.2–3]. 전극별 분리 여부는 [미확인]. |
| 해석 → 설계 → FEM | 분리막 쪽 절반을 **공유**하는 단층/이층 짝; 집전체 쪽 NMC 중 pristine 75 wt% + 분쇄 모사 25 wt% | 1C 종지 시 두께별 SOD 차이, 방전용량 | 설계 대조쌍 [인쇄 본문 p.4 Fig. 3] | 이층 방전용량 +11%, 이득 대부분이 바꾼 층에 위치. 전체 개발 자료에서 독립된 몇 개의 설계쌍으로 반복했는지는 [미확인]. |
| 설계 → 실험 율 특성 | 표준 단층/이층의 Li 반쪽전지, 층 순서를 뒤집은 대조 | mAh/g<sub>NMC</sub>, 전압–방전용량 곡선, 전극 체적용량 | pristine·이층 각 3셀, 약 8 mAh/cm², 일정 C/5 충전, 가변 방전 [인쇄 본문 p.4–5 Fig. 4, SI p.1 Fig. S4] | 이층이 C/2·1C에서 우세. **설계 방향에 대한 실험 검증**이지 RF의 입자별 오차를 실험에서 독립 측정한 것이 아니다. |

DOD는 **전극 방전의 시점**, SOD는 **입자의 이용 상태**다. 원문이 열거한 기하 특징 다섯에 DOD를 어떻게 합쳤는지(시점별 모델인지, 시점 열을 함께 넣었는지)는 본문·SI로 확정할 수 없다. 마찬가지로 “new data set”(본문 p.2)과 “10% as the validation dataset”(SI p.2)은 확인되지만 **미학습 전극 전체를 남겼다**는 문장은 없다.

### 3-2. 고율 성능의 분모: 공칭 면적 로딩, 실제 방전량, 전극 부피

아래 인쇄값은 SI p.11 Table S3의 `This Work` 행과 본문 p.5 Fig. 4B·5. 전압 창 3–4.3 V, 두께 150 µm, NMC 93 wt% [인쇄 Table S3]. 체적 환산에서 분모는 **전극 두께**이지 집전체·분리막·Li를 합한 셀 두께가 아니다.

| 설계 | 기공률 · NMC 로딩 · 표의 공칭 면적용량 [인쇄] | 방전율 · 비용량 [인쇄] | 실제 면적 방전량 → 전극 체적용량 [카드 산술] |
|---|---|---|---|
| pristine | 30% · 42.25 mg/cm² · 8.45 mAh/cm² | C/2 · 135 mAh/g | 135 × 0.04225 = 5.704 mAh/cm²; ÷ 0.015 cm ≈ 380 Ah/L |
| 이층 | 28.8% · 40.03 mg/cm² · 8.06 mAh/cm² | C/2 · 168 mAh/g | 168 × 0.04003 = 6.725 mAh/cm²; ÷ 0.015 ≈ 448 Ah/L. 본문 요약은 **약 450 Ah/L** [인쇄 p.5–6]. |
| pristine | 같은 행 조건 | 1C · 38 mAh/g | 38 × 0.04225 = 1.606 mAh/cm²; ÷ 0.015 ≈ 107 Ah/L |
| 이층 | 같은 행 조건 | 1C · 86 mAh/g | 86 × 0.04003 = 3.443 mAh/cm²; ÷ 0.015 ≈ 230 Ah/L |

- **같은 연구 안의 비용량 비교**: 전류밀도 약 4 및 8 mA/cm²에서 이층은 단층보다 각각 약 25%, 125% 높다 [인쇄 본문 p.2·5]. 저율에서는 이층 우위가 아니다. 본문이 보고한 이층 셀 범위(최대−최소)는 C/10 약 7, 1C 약 54 mAh/g<sub>NMC</sub> [인쇄 p.5]. 오차 막대는 표준편차가 아니다.
- **문헌과의 체적용량 비교**: 초록의 “40% higher volumetric capacity”(p.1), 본문 “almost twice”(p.5), 결론의 비슷한 로딩·방전율 대비 “twice”(p.6)는 비교 기준을 함께 써야 한다. **450 Ah/L가 1C 값이라거나 pristine 대비 40%라는 뜻은 아니다.** Table S3로 같은 조건을 골라 검산한 결과는 §11.
- **이온 경로와 입자 크기**: Fig. 2A의 저자 순위는 전해액 굴곡도 > 입자 크기(특징 정의는 부피) > 두께 위치 > 활성 표면적 > CBD 접촉. 굴곡도가 낮고, 작고, 분리막에 가깝고, 전해액 및 CBD 접촉 면적이 클수록 SOD에 유리한 경향이다 [인쇄 본문 p.3 Fig. 2]. **저 굴곡도가 1순위인데 실험은 입도부터 바꿨다.** 저자들은 레이저 가공의 기계적 건전성·규모 확대 문제를 들고, 조작하기 쉬운 두 번째 특징을 골랐다 [인쇄 p.4].

## 4. ★ 방법

### 4-1. 실험 장치와 시편: 단층, 표준 이층, 영상 대비용 이층을 분리

| 공정 | 재료·장치·조건 | 무엇을 비교할 수 있는가 |
|---|---|---|
| 분말 → 자립막 | NMC811(LG Chem), vapor grown carbon fibers/VGCF(Sigma Aldrich), PTFE(Chemours)를 93:5:2 질량비로 1800 RPM, 5분 혼합. 100 °C로 미리 가열한 막자사발에서 약 10분 손으로 갈아 자립막 제조 [인쇄 SI p.1]. | 용매 건조가 없는 시편이다. PTFE 섬유화도나 섬유의 인장력은 측정량이 아니다. |
| 단층 성형·라미네이션 | 100 °C 핫플레이트 위 강판에서 **스테인리스 원통형 다이**로 약 180 µm까지 편다. 60 °C 열 캘린더링으로 20 µm 두께 에칭 Al박(Tob New Energy)에 붙인다. 목표 면적 로딩 8 mAh/cm² [인쇄 SI p.1]. | 약 180 µm는 중간 성막 치수; 완성 전극의 Table S3 두께는 150 µm [인쇄 SI p.11]. 원통형 다이의 지름이나 압력은 보고하지 않았다. |
| 표준 이층 | pristine 막과 혼합 막을 병행 제조. 혼합 막의 **93 wt%인 NMC 성분 안에서** pristine:ball-milled = 75:25 wt%. Retsch 유성 볼밀, 300 RPM, 1 h. 각 약 180 µm 막에서 한 변 2.54 cm 정사각형을 잘라 겹치고 열판 위에서 **합쳐 약 180 µm**까지 굴림(허용 오차 10%). 혼합층이 Al박과 맞닿게 최종 열 캘린더링 [인쇄 SI p.1, 본문 p.4]. | 전극 전체의 25 wt%를 간 것이 아니다. 분쇄분이 더 많아지면 막의 기계적 성질이 빨리 나빠져 이 비율을 골랐다는 것이 저자의 설명이다. 강도 시험값은 없다. |
| 영상용 강조 시편 | Fig. 4A 하층은 분쇄 NMC와 PTFE를 두 배로 한 별도 시편, NMC:VGCF:PTFE = 93:3:4 wt%. 회색조 기반 MATLAB 분할; NMC 파랑, VGCF+PTFE 보라, 공극 검정, 집전체 회색, 눈금 15 µm [인쇄 본문 p.4–5]. | 이 단면을 표준 조성 셀의 정량 피복률·기공률로 쓰지 않는다. 표준 pristine/이층 단면은 Fig. S5, 눈금 20 µm [인쇄 SI p.7]. |
| 분말·단면 영상 | 분말은 FEI Apreo SEM, 5 kV·0.1 nA. 단면은 FEI Scios Dual Beam FIB/SEM, 전자빔 5 kV·0.1 nA, Ga 이온빔 30 kV, 패턴 밀링 3 nA·단면 청소 0.1 nA [인쇄 SI p.2]. | Fig. S2의 3 µm 눈금에서 분쇄 전 이차입자와 분쇄 후 작은 조각의 형태를 비교한다. 확률 생성용 PFIB 라이브러리는 SI ref. 1에서 가져온 것으로 이 단면 사진과 구별한다. |
| 전지 조립·시험 | 600 µm Li박, Celgard 2325, 1 M LiPF₆/EC:EMC = 3:7 질량비 전해액 50 µL, 상온. Neware Battery Test System에서 10 mA를 넘는 전류가 가능한 채널. C/20 형성 후 C/10, C/5, C/2, 1C 방전, 충전은 C/5 고정 [인쇄 SI p.1]. | 고율 **방전** 시험이다. 대칭 고율 충·방전 또는 고율 충전 수명과 등치할 수 없다. |

### 4-2. 구조 생성 → 메시 → 전기화학 해석

1. **입자의 모양과 위치**. PFIB에서 추출한 실제 NMC 형상으로 빈 상자를 채운다. 기존 NMC의 평균 z가 가장 낮은 x,y 자리에 입자를 떨어뜨려 상단까지 채우고, 경계에는 잘린 입자를 추가해 목표 NMC량을 맞춘다. 이어 NMC 주위로 휠 수 있는 섬유를 추가한다. VGCF와 PTFE는 계산 부담 때문에 CBD 하나로 합친다 [인쇄 SI p.2]. 중력 접촉력으로 평형을 푸는 DEM 침강이나 롤 통과 계산으로 설명되지 않는다.
2. **메시와 경계**. Iso2Mesh(MATLAB)로 약 200만 사면체 → COMSOL Multiphysics **5.6**(SI p.2, 참조 4) → 완전 탈리튬 상태에서 1C 방전, 3.0 V에서 종료. 메시가 개별 입자 라벨을 유지해 MATLAB–COMSOL LiveLink로 관측량을 뽑는다 [인쇄 SI p.2]. 이층 모사에서 분쇄분은 같은 이차입자를 “shrunk by a factor of 6”로 축소해 대체한다 [인쇄 본문 p.4]. 실제 일차입자 분포의 직접 메시가 아니며, 이 문구만으로 부피를 6으로 나눴는지까지 단정하지 않는다.
3. **전기화학식**. Table S1(SI p.8 · 식 번호 없음)의 인쇄 항목은 Li 도금·박리 반응, Li측 전해질 플럭스 경계, 전해질 물질수지, 전하수지, 집전체 경계다. Li 반응은 \(J_{\rm Li}=i_{00}(C_l/C_0)^{\alpha_a}[\exp(\alpha_a\eta F/RT)-\exp(-\alpha_c\eta F/RT)]\). 전해질 수지의 저장항은 \(\partial(\varepsilon C_{\rm el})/\partial t\), 플럭스 항에 \(D_{\rm el}^{eff}\nabla C_{\rm el}\)와 \(t_+J_{\rm el}/F\)가 들어간다. 표에는 \(D_l^{eff}=D_l\varepsilon,\ \sigma_{\rm el}^{eff}=\sigma_{\rm el}\varepsilon,\ k_{D{\rm el}}=2RT\sigma_{\rm el}^{eff}/[F(1+t_+)]\)로 인쇄되어 있다. TauFactor로 산출한 **ML 특징**을 이 표의 계수에 임의로 다시 곱하거나 나누지 않는다. 이 표는 역학 접촉식도, NMC의 모든 구성식·계수 목록도 아니다.
4. **표의 계수**. [인쇄 SI p.9 Table S2] Li박 \(\alpha_a=\alpha_c=0.5\); \(\sigma_{\rm CC}=10\) S/m, \(\sigma_l=1.81\times10^{-1}\) S/m; \(C_0=C_{\rm el,moy}=1000\) mol/m³; \(D_{\rm el}=4.58\times10^{-12}\) m²/s; \(F=96485\) C/mol; \(i_{00}=10^{-3}F\) A/m²; \(R=8.314\) J/(mol K); \(T_{\rm ref}=298\) K; \(t_+=0.99\). \(J_{\rm CC}=0.2\) mA/cm²와 1C 운전문은 따로 기록한다(§11). \(\Phi_{\rm CC},\Phi_{\rm el},C_{\rm el}\)은 변수로 나열되어 있으며 빈 값 칸을 상수 0으로 읽지 않는다.
5. **학습과 설계 선택**. RF를 FEM 표적에 맞춘다(§3-1). SHAP은 특징을 알게 되었을 때 예측값이 기준 예측에서 어느 쪽으로 변하는지를 입자별로 배분한다. SI p.2–3은 부피만 알 때와 활성면적까지 알 때의 예로 설명하고 트리용 효율적 계산을 인용한다. 검증 자료에 대한 SHAP 분포 → 집전체 쪽 저이용 영역 선택 → 상층 형상은 공유한 FEM 대조 → 셀 실험 및 층 순서를 뒤집은 대조. **압력이나 재료 항복세기를 학습한 과정은 없다.**

### 4-3. 이 묶음의 네 질문 — 원문이 말하는 것의 경계

| 질문 | 원문 문장·위치 | 판정 |
|---|---|---|
| (i) 단단한 구·점접촉 DEM의 한계를 직접 말했나? | “The NMC811 particles used were extracted from PFIB data to have realistic shapes.” [SI p.2, 뒤의 참고문헌 번호 생략] | **말 없음.** 실형상 선택은 사실이나 DEM 한계의 증거 문장은 아니다. 신뢰 가능한 겹침·상대밀도 상한도 없다. |
| (ii) 입자 소성·큰 변형이 왜 어렵고 어떻게 우회했나? | “Due to the associated computational cost, it was impossible to use primary particles instead of secondary ones for the ball-milled particles to mimic the experiment (see Figure S2).” [본문 p.4] | 이 비용은 **작은 입자 형상 해상**의 비용이다. 소성 유동·다접촉·가공경화의 비용으로 바꾸어 인용할 수 없다. 계산상 우회는 고정된 이차입자 형상의 축소와 CBD 통합이다. |
| (iii) 차원과 전이? | “Electrodes (30x30x150 µm³) were stochastically generated in MATLAB.” [SI p.2, 단위 활자 정규화] | 3D 체적에서의 수송 FEM. 2D–3D 변환, 변환 오차 또는 2D 캘린더링 근사에 관한 말 없음. |
| (iv) 압력을 뺄 때? | “The bi-layer film was lastly hot calendared in the same manner as the pristine case, putting the layer with the mixed NMC811 in contact with the Al foil.” [SI p.1] | 제조 후 전극을 영상화·방전했으나, 하중 이력·롤 이탈 전후 두께·잔류 변형·회복률을 재지 않았다. |

## 저자 공개 코드 · 자료

**주소는 확인됐고 구현은 아직 대조되지 않았다.** 본문 p.6 Data Availability Statement의 `https://github.com/LESCOpenAccess/Codes-and-Data`는 [F]에서 1저자가 준 주소와 같다. [F] 메인 세션 기록: `/home/user/lescopenaccess/codes-and-data`, 커밋 `13cc4b1`, 2024-02-27, 105파일, 22 MB. 이는 사본에 관한 인계 기록이지 이 호출이 파일을 열어 확인한 결과가 아니다.

| 사본 경로([F]의 인계 목록) | 원문으로 지금 확인되는 내용 | 파일 자체를 봐야 확정되는 내용 |
|---|---|---|
| `COMSOL/COMSOL_Guidelines.pdf`, COMSOL 템플릿 | 논문은 메시 수입, 입자 라벨·관측량 추출, 정전류 방전, LiveLink 사용을 보고한다(SI p.2). | **안내 PDF 요지·쪽·그림 대조 보류**. 경계 선택, 템플릿 전류와 논문 1C 조건의 관계는 확인되지 않았다. `.mph`는 열람 대상에서 제외. |
| `Codes/Scripts_Guidelines.pdf`, `Codes/MATLAB/*.m` | 논문에서 식별 가능한 생성 입력은 입자 라이브러리, 상자 치수, 목표 AM량, 섬유상 CBD와 층별 분쇄분이다. 논문 실행 조건은 §3-1·4-2. 출력은 라벨 구조, 메시·입자별 후처리 관측량이다. | **안내 PDF 요지·그림, 함수 이름·인수·단위·기본값 대조 보류**. 상자 30 × 30 × 150 µm³와 조성 93:5:2는 논문 조건이지 `.m`의 초기 대입문을 확인한 기본값이 아니다. |
| `Codes/RandomForestAlgorithm_SHAP.py` | SI p.2의 scikit-learn RF, 다섯 기하 특징, 입자 SOD 표적, 500 trees·최대 “4 branches per tree”, 10% 검증·10-fold 탐색. SHAP 쓰임은 Fig. 2의 입자별 기여 방향·크기 해석. | 실제 열 이름·전처리·DOD 인코딩, split 그룹/시드, `max_depth`/`max_leaf_nodes` 등 실제 인자, SHAP 계산에 사용한 집합·클래스, SI와의 차이는 **소스 정적 대조 보류**. |
| `DATA/` (`.mat`, `.pkl`) | [F]에서 알려준 확장자뿐. | 개별 이름·크기·명명 규칙 목록 미첨부. 개수나 배열 내용을 추정하지 않는다. |

**본문과 저장소가 다른 점:** 주소에는 차이가 없다. 값·구현의 차이는 현재 **판정할 수 없다**. 두 안내 PDF는 첨부되지 않아 요지를 읽은 것으로 쓰지 않고, 저장소 그림을 본문 그림으로 대체하지 않았다. 후속 대조는 읽기 전용 텍스트·안내 PDF·파일 메타데이터에 한하며 코드 실행, unpickle, 해당 폴더 내 인터프리터 실행·쓰기 또는 저장소 파일 커밋 없음. 안내 그림을 확보할 경우에만 실행기가 `repo_*.png`에 경로·쪽·커밋 `13cc4b1`을 출처로 붙일 자리다.

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 · `fig_1.png` | A 입자×시점의 FEM/ML 산점도. B·C는 3 V 종지 FEM/ML의 입자 평균을 공통 내부 구배 가정으로 표시 [본문 p.2–3]. | 예측 대상과 시각화를 분리. 고SOD 과소예측 점도 남긴다. |
| Fig. 2 · `fig_2.png` | A SHAP, B 집전체→분리막의 굴곡도와 슬라이스 평균 SOD, C 집전체측 절반의 부피군별 SOD 분포 [본문 p.3]. | 경로 길이·깊이·입도를 함께 기록하고 동일 원인으로 중복 해석하지 않는다. |
| Fig. 3 · `fig_3.png` | A 단층, B 상층을 공유하는 이층, C 단층−이층 SOD 차이 [본문 p.4]. | 어느 층의 설계 변경이 전극 차이를 만드는지 공간적으로 대조. |
| Fig. 4 · `fig_4.png` | A 강조 조성 단면, B 평균과 최솟값·최댓값, C 각 셀의 방전곡선 범위와 평균 [본문 p.5]. | 시편 구분, 실험 산포, 방전율별 단층/이층 비교. |
| Fig. 5 · `fig_5.png` | 로딩–비용량 문헌 비교. 원 = C/2, 삼각형 = 1C, 면적 기호 크기 = NMC 질량 로딩, 색 = 전극 체적용량 [본문 p.5]. | 로딩·율·두께·충전 조건을 맞춰 문헌과 비교. |
| Fig. S1 · `fig_S1.png` | 입자 크기군별 표면 전류밀도 정규분포 적합 [SI p.3]. | 작은 입자의 이용률 이점과 탄소 접속의 불리함을 구별. |
| Fig. S2 · `fig_S2.png` | pristine/볼밀 후 NMC811 분말 SEM, 3 µm 눈금 [SI p.4]. | 분쇄 모사용 축소 이차입자와 실제 분쇄 형상이 다른 근거. |
| Fig. S3 · `fig_S3.png` | 이층과 역이층의 1C 종지 전해액 Li⁺ 농도장. 위·아래 층의 색 범위가 다름 [SI p.5]. | 층 순서가 이온 농도 구배에 미치는 영향과 색 막대 확인. |
| Fig. S4 · `fig_S4.png` | 이층/역이층의 일정 C/5 충전 후 율별 방전 비용량 [SI p.6]. | ‘입자를 작게’와 ‘작은 입자를 어느 쪽에’를 분리하는 대조. |
| Fig. S5 · `fig_S5.png` | 표준 단층과 이층의 단면 SEM, 20 µm 눈금 [SI p.7]. | Fig. 4A 강조 시료와 분리. 단면 하나로 층별 3D 기공률을 역산하지 않는다. |

## 6. Post-processing ★

### 6-1. 입자 라벨·깊이·통계의 단위

- 경계의 잘린 입자는 구조를 채우는 데는 쓰지만 ML 입자 표본에서는 뺀다 [인쇄 SI p.2]. 입자×DOD가 Fig. 1A의 점, 두께 슬라이스가 Fig. 2B의 평균 단위, 집전체측 절반의 입자 크기군이 Fig. 2C의 분포 단위다 [인쇄 본문 p.2–3]. Fig. 2C의 적합 밀도 높이는 입자 개수가 아니다.
- TauFactor 특징은 전극 하나에 붙인 단일 굴곡도가 아니라 **분리막부터 그 입자가 있는 평면까지**의 전해액 경로 값이다 [인쇄 본문 p.2]. 집전체 기준 위치와 상관될 수 있다. SHAP 순위는 이 자료에서의 RF 예측 기여이지 입도 또는 굴곡도만 독립적으로 바꾼 인과 실험이 아니다.
- Fig. 1B·C의 내부 색은 **FEM과 ML 양쪽에 같은 방식으로 가정한 상대 구배**다. 모델이 입자 내부 중심–표면 구배를 학습한 것이 아니다 [인쇄 본문 p.2 캡션·p.3]. Fig. 3C는 \( {\rm SOD}_{pristine}-{\rm SOD}_{bilayer}\); **음수가 이층의 개선**이다 [인쇄 Fig. 3].
- Fig. 4B의 막대는 셀 평균, 수염은 최대·최소. Fig. 4C의 음영은 각 율에서 용량이 가장 큰 셀과 작은 셀의 곡선 사이, 파선은 평균 곡선 [인쇄 본문 p.5 캡션]. 극단 곡선의 띠를 신뢰구간으로 해석하지 않는다. 구조도·SEM이 용량 중앙값 셀에서 왔는지는 [미확인].

### 6-2. 크롭에서 읽은 특징점

아래는 **[판독]**이라고 표시한 경우에만 눈금 보간값이다. 본문·표에 인쇄된 평균이나 조건은 그림에서 다시 재지 않았다.

**Fig. 1A–C (본문 p.2).** A의 x·y SOD 눈금 간격 0.2; 점 중심 보간 오차 각 축 약 ±0.01–0.02 [판독]. 낮은 쪽에 (FEM, ML) ≈ (0.18, 0.31), 중간 위쪽에 ≈ (0.53, 0.74), 높은 쪽 아래에 ≈ (0.95, 0.70)의 점이 보인다. 대부분이 대각선을 따르지만 FEM ≈ 1 부근에도 ML ≈ 0.8인 입자가 있어 종지 근처의 국소 오차가 모두 작지는 않다. 검은 선은 일치선, 색 막대 눈금은 오차 −0.2, 0, +0.2 [인쇄 Fig. 1A]. B·C는 분리막이 오른쪽, SOD 색 눈금 0.4–1, 길이 눈금 20 µm [인쇄 Fig. 1]. 전체 경향이 닮은 것과 개별 입자 내 분포를 검증한 것은 다르다.

**Fig. 2A (본문 p.3).** x축 −0.1·0·+0.1·+0.2 눈금 사이에서 보이는 점구름의 좌·우 끝을 보간했다(겹친 점 포함, 약 ±0.01 SHAP) [판독]. 굴곡도 ≈ −0.13…+0.20, 입자 크기 ≈ −0.07…+0.09, 두께 위치 ≈ −0.05…+0.12, 활성 표면적 ≈ −0.11…+0.05, CBD 접촉 ≈ −0.07…+0.03. 높은 굴곡도·큰 입자색은 주로 음의 기여, 낮은 활성면적·낮은 접촉도 음의 꼬리에 있다. 저자의 순위는 **표시된 순서**로 인용하며 단 하나의 극단점을 중요도로 쓰지 않는다.

**Fig. 2B·C (본문 p.3).**
- B [판독]: 상대 깊이 눈금 0.2, 왼쪽 굴곡도 0.25, 오른쪽 SOD 0.1; 깊이 ±0.02, 굴곡도 ±0.03, SOD ±0.01. (깊이; 굴곡도, SOD)는 집전체에서 ≈ (0; 1.91, 0.79), 집전체 쪽 봉우리 ≈ (0.16; 1.94, 0.86), 중간 ≈ (0.55; 1.89, 0.89), 분리막 직전 ≈ (0.95; 1.58, 0.96), 분리막에서 ≈ (1; 1.20, 0.98). **두 선이 화면에서 만나는 지점은 두 물리량이 같은 지점이 아니다**(이중 y축).
- C [판독]: SOD 0.1, 확률밀도 2 a.u. 눈금; 봉우리 (SOD, 밀도)는 큰 입자 ≈ (0.67, 6.1), 중간 ≈ (0.70, 6.6), 작은 입자 ≈ (0.71, 4.5), 오차 약 ±0.01·±0.2 a.u. 작은 군은 오른쪽으로 이동하는 동시에 폭이 넓어 높은 이용률을 일률 보장하지 않는다. 전자망에 모든 작은 입자를 연결하기 어렵다는 것은 **저자의 해석**(본문 p.3)이다.

**Fig. 3A–C (본문 p.4).** A·B 색은 SOD 0–1, 길이 눈금 20 µm [인쇄]. 점선 오른쪽 동일 구조와 왼쪽 혼합 구조를 구별한다. C [판독]: 상대 깊이 0·0.33·0.66·분리막, 차이 눈금 0.1; 깊이 ±0.02, 차이 ±0.01. 깊이 ≈ 0.04에서 −0.16, ≈ 0.17에서 잠깐 +0.02, ≈ 0.24에서 −0.18, 중간 경계 직전 ≈ 0.47에서 −0.19. 공유한 오른쪽 층에서도 ≈ 0.70에서 약 −0.05까지 내려가나 분리막 끝에서는 거의 0이다. **이득이 주로 왼쪽**이지 오른쪽의 방전 상태를 고정한 계산은 아니다.

**Fig. 4B·C (본문 p.5).**
- B [판독]: 50 mAh/g 눈금, 낮은 율의 막대 꼭대기 약 ±2 mAh/g. C/10 단층/이층 ≈ 197/190, C/5 ≈ 189/185 mAh/g. C/2·1C의 평균은 §3-2의 [인쇄]값. C/2의 최저–최고는 단층 ≈ 99–169, 이층 ≈ 156–177 mAh/g, 1C에서는 단층 ≈ 19–69, 이층 ≈ 56–111 mAh/g(수염 끝 ±3 mAh/g) [판독]. 저율은 서로 가깝고 C/2부터 평균 순서가 뒤집힌다.
- C [판독]: 좌·우 패널 각각의 가로축 눈금 0·100·200 mAh/g, 전압 눈금 3.0·3.4·3.8·4.2 V. 저율 곡선은 약 4.2 V 부근에서 시작해 100 mAh/g에서 대략 3.8 V를 지나고 마지막에 가파르게 떨어진다(전압 약 ±0.05 V). 3.0 V 절단점에서 좁은 저율 띠(단층 C/10 ≈ 196–200, C/5 ≈ 187–192; 이층 C/10 ≈ 186–194, C/5 ≈ 182–188 mAh/g; 가로 보간 ±3 mAh/g)와 위 B에서 읽은 넓은 C/2·1C 범위가 대조된다. 특히 단층 1C 곡선 전부가 약 70 mAh/g 이전에 끊기는 반면 이층 1C의 용량이 큰 셀은 100 mAh/g를 넘는다. 일정 전압에서의 분극과 종지에서의 용량을 별도 관측량으로 취급한다.

**Fig. 5 (본문 p.5, SI p.10–11 Table S3).** 로딩 눈금 2 mAh/cm², 비용량 눈금 60 mAh/g. 파선 `Literature Limit`를 보간하면 로딩 4·8·12에서 각각 약 200·129·58 mAh/g(±4 mAh/g) [판독]. 이는 수송의 이론 상한이 아니다. 굵은 원 둘은 표에서 (8.06, 168), (8.45, 135), 굵은 삼각형은 (8.06, 86), (8.45, 38) [인쇄 Table S3]; 약 8의 로딩에서 이층 **C/2 원은 파선 위**, 이층 **1C 삼각형은 아래**다. 색 막대의 100·275·450은 Ah/L이고 흰색은 캡션상 체적값 미계산 [인쇄 Fig. 5]; 일부 흰 기호는 Table S3에 두께가 있다(§11).

**Fig. S1 (SI p.3).** 표면 전류밀도 눈금 5 A/m², 확률밀도 눈금 0.1 a.u. 적합곡선 봉우리 (전류밀도, 밀도)는 작은 군 ≈ (2.3, 0.38), 중간 ≈ (2.6, 0.30), 큰 군 ≈ (3.0, 0.27); 오차 약 ±0.2 A/m²·±0.01 a.u. [판독]. 5 A/m²에서 작은·중간·큰 군 높이는 각각 약 0.02·0.05·0.10 a.u.(±0.02) [판독]. 이는 **표면당** 전류밀도 분포다. 작은 입자의 높은 비표면적이나 입자 평균 SOD와 동일한 양이 아니다.

**Fig. S2·S3 (SI p.4–5).** S2에서 같은 3 µm 스케일로 볼 때 볼밀 뒤에는 원래 둥근 이차입자 집합체보다 훨씬 작은 조각이 보인다 [인쇄 캡션·정성 관찰]. S3의 각 절반 높이는 75 µm, 가로 표시는 30 µm [인쇄]. S3A 위층 색 눈금은 0.5 × 10³ mol/m³ 간격: 분리막 쪽 면은 정상 이층에서 대략 (1.7–2.0) × 10³, 역이층의 붉은 부분은 약 3 × 10³, 더 깊은 푸른 부분은 약 1 × 10³ 이하(국소 색 보간 약 ±0.2 × 10³) [판독]. S3B 아래층은 **다른 눈금**, 250–750 mol/m³, 눈금 간격 50 [인쇄]. 정상 이층은 따뜻한 색 약 650–750에서 차가운 부분 약 300–400으로, 역이층은 약 600–650에서 약 400–450으로 보인다(국소 색 보간 ±50 mol/m³) [판독]. 면 평균은 인쇄되지 않았다. 역이층의 강한 위층 구배가 두드러지며 모든 아래층 국소 구배까지 역이층이 크다고 읽지 않는다.

**Fig. S4·S5 (SI p.6–7).** S4의 50 mAh/g 눈금으로 읽은 **역이층** 평균은 C/10 ≈ 191, C/5 ≈ 182, C/2 ≈ 145, 1C ≈ 43 mAh/g(±2–3); 1C 수염 약 20–65 [판독]. **정상 이층**은 낮은 두 율 ≈ 190·185 [판독], 높은 두 율 168·86 [인쇄 본문 p.5]. S4에서 정상 이층 1C 수염 끝은 약 62–117 mAh/g(±3) [판독]로 Fig. 4B의 끝과 정확히 겹치지 않는다. 같은 평균과 비슷한 폭이더라도 같은 개별 셀의 같은 극값이라고 합치지 않는다. S5는 표준 시편의 FIB/SEM 단면 비교: 입자 단면과 빈 공간이 보이나 분할된 체적이나 층별 피복 면적 수치는 없다.

## 7. 우리 DEM+MPM 대비 → `our_dem_baseline.md` · `comparison_vs_ours_DEM.md` (자리표시 — 메인 세션이 채운다)

| 이 논문 쪽 비교 항목 | 값 · 원문 위치 · 조건 |
|---|---|
| 형상·상 | 30 × 30 × 150 µm³, PFIB NMC811 실형상, VGCF+PTFE 단일 CBD, 전해액 기공 [인쇄 본문 p.2, SI p.2]. |
| 제조 전극의 기공률 | 단층 30%, 이층 28.8%, 두께 각 150 µm [인쇄 SI p.11 Table S3]. 압력·진밀도·하중 상태별 측정 프로토콜 [미확인]. |
| 수송·이용률 | 분리막→각 입자 깊이의 전해액 굴곡도, 활성면·CBD 접촉면, 입자별 SOD. 고정 구조에서 1C 방전 [인쇄 본문 p.2–3]. |
| 설계 검증 크기 | 집전체측 NMC 안의 분쇄분 25 wt%; FEM 1C +11%, 실험 1C 38 → 86 mAh/g<sub>NMC</sub> [인쇄 본문 p.4–5]. |
| 역학 | 제조 시 가열·롤링은 있으나 힘 사슬·접촉 퍼콜레이션 임계값·Heckel·입자 소성장·탈압 회복량은 없음 [본문 p.2–5, SI p.1–2]. |

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나

**STEP4 율 특성**은 이 카드의 *흐름 밖 활용* 명칭이다. 정독 지시서의 **단계 4(순수 SE 압밀·항복 맞춤)**와 서로 다르다. 이 카드는 단계 7과 그 다음 율 검증에 가장 직접적으로 쓰인다.

| 이름 | 이 논문이 주는 것 | 못 주는 것 · 우리 쪽에서의 사용 조건 |
|---|---|---|
| 단계 0 · 결과 전 대조 항목 | 입자·슬라이스·전극 평균의 분모, 잘린 입자의 포함/제외, 두께 원점, 실제/공칭 용량을 결과 전에 고정할 예. Fig. 3C처럼 차이의 부호도 먼저 정할 수 있다. | 기공 판정 임곗값이나 진밀도 측정법은 주지 않는다. Table S3의 완성 전극 기공률로 가압 중 기공을 판정하지 않는다. |
| 단계 5 → 단계 7 | 압밀 해석이 **끝난 구조**에 AM 라벨을 남겨 깊이, 크기, 이온상과의 접촉면, 전자상과의 접촉면을 추출할 자리. 분리막 방향에서 잰 경로 저항과 입자 이용률의 공간 대조를 제안할 수 있다(Scheme 1, Fig. 2–3). | 단계 5의 하중·변위를 계산한 선례가 아니다. 액체 기공 경로 대신 고체 SE의 연결과 AM–SE 계면을 별도로 정의해야 한다. CBD 접촉면도 힘을 전달하는 접촉 수와 다르다. |
| 후보 D0 · DEM/MPM 분업 | DEM 쪽 접촉망 수송·퍼콜레이션 결과와 **연결하기 좋은 출력 형식**(입자 ID별 표)을 준다. | 저자 계산은 DEM이 아니다. DEM 몫의 충전/Furnas dip·힘 사슬·파괴, MPM 몫의 입자 소성 형상·부피 보존 공극 채움·응력/변형률 장 모두 없음. 양쪽 공통의 기공은 완성 시료 표 값만 있고 Heckel은 없다. |
| 랩 기준·각 모델에 견줄 자리 | 문헌 쪽 수치는 Table S3의 NMC811 복합전극 기공률 30/28.8% [인쇄 SI p.11]로만 둔다. | **우리 기준([B], 논문 값 아님):** 순수 SE 300 MPa 기공률 10–13%, LPSCl 진밀도 1.64 g/cm³는 고정. DEM 18배 연화·\(E_{\rm eff}=1.35\) GPa·Heckel \(P_y=138\) MPa; MPM \(E=1.53\) GPa·\(\sigma_y=0.30\) GPa·\(\nu=0.49\). 논문에 대응 역학값이 없다. 연화 영률은 재배열·입계 미끄럼·미세 파괴를 포함한 **유효값**이지 물성이 아니다. |
| 흐름 밖: 설계 → 구조 → STEP4 율 특성 | 설계 → 구조 생성과 구조 → RF 성능 예측을 **두 사상으로 분리**. 새 설계는 평균 SOD 예측만으로 확정하지 않고 공유 상층 FEM·뒤집은 층 실험으로 방향을 시험한다 [본문 p.2–5, SI Fig. S3·S4]. | 학습·검증 단위를 전극 ID로 분리하는 것은 **우리의 추가 요건**이다. 논문이 이를 시행했다거나 7.3%를 새 조성·새 압력에 보장했다는 뜻이 아니다. |
| 직접 근거 없음: 단계 1·2·3·4·6; 후보 A′-0·A·A′·B·C·C′·M0; U0–U6; R1–R7 | 없음. 전기화학 FEM의 개별 입자 라벨은 입자별 **역학** FE 접촉(후보 B)이나 SE 경계 기억(R3)이 아니다. | 장 수·메모리, 마찰·분리·다물체 단위 시험, SE 항복/형상 변화, AM 하중 분담·파괴, 탈압과 단일 역학값 보정에 쓸 자료가 없다. |

우리 DEM과 MPM은 **각각 실험에만** 맞춘다. 두 계산이 맞으면 교차검증이고 어긋나면 모델 한계의 정량이다. 위 문헌 결과의 역할은 양쪽 중 하나를 다른 쪽 또는 타 재료 수치에 맞추는 것이 아니라, **계산 전 정한 구조·수송 관측량으로 결과를 나란히 보는 것**이다.

## 9. 적용 인사이트

1. **구조 ID를 먼저 만든다.** `전극 ID / 입자 ID / 경계 절단 여부 / 두께 좌표 / DOD / 입자 평균 SOD`를 분리 저장한다. 같은 전극의 입자와 같은 입자의 여러 DOD를 한 검증 그룹으로 묶으면, 미학습 전극에서의 성능과 기존 전극 내부 보간 성능을 따로 보고할 수 있다. 근거: SI p.2의 2,076 × 4 표본 구조.
2. **설계 변경은 반대쪽 절반을 공유한 짝으로 시험한다.** 단층/이층 전체 용량과 함께 깊이별 차이를 그려, 바꾼 층에서 이득이 나는지와 그대로 둔 층에 영향이 번지는지를 본다. 이어 층 순서를 뒤집어 재료 구성과 위치 효과를 가른다(Fig. 3C, Fig. S3·S4).
3. **설명력이 큰 특징과 조작하기 좋은 공정변수를 구분한다.** 저자들이 직접 조작한 것은 굴곡도 자체가 아니라 **특정 층의 입도 구성**이다. 우리도 구조 예측기의 출력, 수송 대리 모델의 입력, 실제 공정 조작변수를 서로 다른 열로 둔다(Fig. 2와 본문 p.4).
4. **외부 검증은 같은 분모로 한다.** 같은 C-rate라도 충전율, 공칭 로딩, 실제 면적 방전량, 활물질 질량, 전극 두께, 셀별 최솟값·최댓값을 함께 보존한다. 그래야 전극당 450 Ah/L와 1C 비용량 개선을 한 수치로 합치는 오류를 피한다(Fig. 4–5, Table S3).

## 10. 인용 가능 문장

아래는 **무엇을 뒷받침하는지**를 붙인 원문 발췌다. 수치는 해당 쪽의 [인쇄]값이다.

| 용도 | 원문 | 위치 |
|---|---|---|
| 독립 전극 수 | “Here, only 10 FEM simulations with different stochastic electrodes were needed to build a satisfactory training data set.” | 본문 p.2 |
| 학습 단위 | “This was made possible since the ML model will predict an output for individual particles, and then in each FEM simulation, each NMC811 particle is a data point.” | 본문 p.2 |
| ML 표적 | “The output of the ML algorithm is the prediction of the average SOD for individual particles at different depth of discharge (DOD).” | 본문 p.2 |
| 산점도 정의 | “In Figure 1A, each point represents a particle at a given DOD.” | 본문 p.2 |
| 시각화 가정 | “Since the ML algorithm can only predict the average value of the SOD, for both cases a uniform intraparticle gradient of concentration was assumed for plotting while keeping the proper average SOD predicted by both modeling methods.” | 본문 p.3 |
| 비용 | “This is particularly impressive since each COMSOL simulation performed in this work required several hours to compute, while the prediction time for the ML workflow is 2 orders of magnitude lower (around 1 min).” | 본문 p.3 |
| 저자의 병목 해석 | “The ionic transport through the electrolyte tortuosity is the feature with the highest range of SHAP values, with low tortuosity inducing a better NMC811 utilization.” | 본문 p.3 |
| 입도군 관측 | “Interestingly, the ‘small particles’ group has a wider distribution of SOD than the others, which can be explained by the difficulty to connect all the smaller particles to the carbon network.” | 본문 p.3, 작은 입자군 분포는 관측, 뒤 절은 해석 |
| 설계 선택 | “Therefore, this work will focus on the second most impactful feature for improving the electrochemical performance, namely, the volume of the NMC811 particles.” | 본문 p.4 |
| 막 제조 제약 | “This ratio was chosen based on the quickly degrading mechanical properties of the film with higher ball-milled particle content.” | 본문 p.4 |
| 비교 설계 | “To validate the benefit of this design, 1C discharge simulation comparison was performed between a pristine electrode and a bilayer electrode, both sharing the same top layer.” | 본문 p.4 |
| 설계 결과의 위치 | “Regarding the top layer, the two electrodes share a similar NMC811 utilization, but there is a significant improvement at the left layer of the bilayer design.” | 본문 p.4 |
| 분쇄 모사 한계 | “Due to the associated computational cost, it was impossible to use primary particles instead of secondary ones for the ball-milled particles to mimic the experiment (see Figure S2).” | 본문 p.4 |
| 강조 SEM 시편 | “The volume of ball-milled particles has been increased to enhance the visual difference between the two layers, and scanning electron microscopy images of pristine and standard bilayer electrodes are available in Figure S5.” | 본문 p.4 |
| 율별 비교 | “Similar discharge capacities are obtained at low rate until the C/2 threshold where the bilayer outperforms the pristine electrode.” | 본문 p.4–5 |
| 제조 산포에 대한 저자 귀속 | “Such variations are inherent to the manual manufacturing of thick electrodes through dry processing.” | 본문 p.5 |
| 측정 후 남은 수명 문제 | “However, to sustain a satisfactory cycling life for the bilayer electrode, surface coating of the NMC811 is crucial to avoid accentuated side reactions due to the increased surface area.” | 본문 p.5 |
| CBD 통합 | “For computational strain reasons, the VGCF and PTFE were merged into one single phase known as the Carbon Binder Domain (CBD) in the modeling field.” | SI p.2 |
| 경계 처리 | “Then cropped particles are added on the boundaries of the electrode to obtain a representative volume until reaching the desired amount of NMC811.” | SI p.2 |
| 학습 검증 | “A Random Forest Algorithm (RFA) was trained using the data points generated with the FEM simulations using 10% as the validation dataset.” | SI p.2 |
| 하이퍼파라미터 탐색 | “To identify the optimal number of trees and branches per tree, a screening with the 10-fold method was undergone.” | SI p.2 |
| 자료 공개 | “All the MATLAB/Python codes and the COMSOL template are available at https://github.com/LESCOpenAccess/Codes-and-Data.” | 본문 p.6 |

## 11. 주의/한계

### 원문 내부 불일치·검산

| 대조 위치 | 확인된 차이와 처리 |
|---|---|
| **운전 전류** — 본문 p.2·4 및 SI p.2 ↔ Table S2 | 1C 운전문은 **8 mA/cm²**, 표의 집전체 \(J_{\rm CC}\)는 **0.2 mA/cm²** [인쇄]. \(8/0.2=40\)배 [카드 산술]. 하나가 기본값이고 다른 하나가 배율 적용값인지 본문·SI에는 연결식이 없다. 어느 한쪽을 조용히 고치지 않는다. |
| **이층 공칭 면적용량** — Table S3 내부 | NMC 기준 200 mAh/g와 40.03 mg/cm²를 곱하면 \(200\times0.04003=8.006\) mAh/cm² [카드 산술], 인쇄 **8.06**과 0.054 차이. 단층은 \(200\times0.04225=8.45\)로 인쇄값과 일치. 실험의 “약 8”과 표의 정확한 숫자는 구분한다. |
| **로딩–기공률–두께** — Table S3 내부 | 같은 고상 진밀도·같은 93 wt% 조성·같은 150 µm 두께라고 가정하면 이층/단층 질량로딩 비는 \((1-0.288)/(1-0.30)=1.017\), 인쇄 로딩의 비는 \(40.03/42.25=0.947\) [카드 산술]. **동일 시편·공통 진밀도라는 가정으로는 맞지 않는다.** 시편별 치수·진밀도·평균 방법이 없어 어느 항의 차이인지 확정할 수 없다. |
| **체적용량 강조와 비교군** — 초록·본문 p.5–6 ↔ Table S3 | 초록의 +40%, 본문의 “almost twice”, 결론의 비슷한 로딩에서 “twice”를 단일 비율로 인용할 수 없다. 예: 로딩 8.06 mAh/cm²인 Singh C/2 행은 \(110\times0.052/0.0205=279\) Ah/L, 이층 C/2는 \(448/279=1.61\)배. 로딩 4.5인 Ni-rich C/2 행은 \(185\times0.0225/0.0132=315\) Ah/L로 \(448/315=1.42\)배 [카드 산술, SI p.10–11]. 이는 **비교군에 따른 예시**이지 저자가 어느 분모를 썼는지 확정한 것이 아니다. 같은 낮은 로딩의 1C 행은 \(179\times0.0225/0.0132=305\) Ah/L로 이층 1C 약 230보다 높다. **모든 로딩에서 모든 1C 선행값보다 높다**는 일반화는 표와 맞지 않는다. |
| **문헌 기호의 흰색** — Fig. 5 ↔ Table S3 | 캡션상 흰색은 체적용량을 계산할 수 없었던 점. 그러나 약 5.9·6.2 mAh/cm²의 흰 기호에 대응하는 레이저 가공 행에는 두께·질량이 있다. 예: \(150\times0.0343/0.0157\approx328\) Ah/L [카드 산술 SI p.10]. 기호색만 보고 표에도 두께가 없다고 쓰지 않는다. |
| **그림이 보여 주는 계열·범위** | Fig. 2B 캡션에는 “electrolyte and CBD”가 있으나 표시 축·계열은 전해액 굴곡도와 SOD 둘이다. CBD 굴곡도 곡선은 따로 읽을 수 없다. Fig. 4B와 Fig. S4의 정상 이층 1C 수염 끝은 약 56–111 대 62–117 mAh/g [판독 §6-2], 폭은 둘 다 약 55 [카드 산술]. 개별 값·셀 동일성은 보류한다. |
| **표의 경계 이름** | Table S1에는 “Lithium Foil – Solid Electrolyte Boundary Condition”이라고 인쇄되어 있으나, 실제 셀은 LiPF₆ 액체 전해액(SI p.1). 그 표제를 전고체 셀의 근거로 쓰지 않는다. |

### 무엇이 관측이고 무엇이 설명인가

- **계산·실험 관측:** 굴곡도와 SOD의 두께 방향 경향, 크기군별 SOD의 위치·폭, 이층/역이층의 농도장 차이, 고율 비용량 차이. **저자 해석:** 균일 VGCF 섬유망 때문에 CBD 접촉 영향이 작고, 작은 입자군 안의 편차는 전자 접속 난이도에서 오며, 분리막 근처 작은 조각 일부는 캘린더링 균열에서 왔을 가능성이 있다(본문 p.3–4). 이들 해석은 접촉망 절단 실험이나 균열의 전후 추적 결과가 아니다.
- 분쇄분을 넣으면 비활성 성분의 분포·치밀화·경로·비표면적도 함께 달라질 수 있다. **입자 크기만의 인과계수** 또는 층별 실측 굴곡도의 개선량을 추출한 연구가 아니다. Fig. 4A의 과장 조성, 표준 이층, 수치 축소 입자를 하나의 구조로 합치지 않는다.
- FEM +11%와 실험 약 +125%는 **서로 다른 검증 수준**이다. 설계의 방향은 맞지만 개선폭의 정량 일치를 주장할 수 없다. 검증 입자 행들이 전극·DOD 간 정보를 공유했는지는 불명이며, 하드웨어·분할 시드·외부 전극 단위 오차도 없다.
- 비대칭 율 시험, 작은 셀 수, 손 제조의 고율 산포, 다른 문헌의 NMC 조성·전압창·레이저 가공 차이가 남는다. 고율 **방전** 결과만으로 빠른 충전, 장수명, 팩 수준 실측 에너지 밀도, 산업 규모 생산성을 검증했다고 쓰지 않는다.

## 12. 참고문헌 — 우리가 더 볼 것

아래 서지는 이 논문의 본문 또는 SI 참고문헌 목록에서 옮겼다. 쓰임은 후속 정독 질문이지 해당 문헌을 이미 검증했다는 뜻이 아니다.

- **PFIB 형상 출처** — SI ref. 1 (SI p.12): Zhang, M.; Chouchane, M.; Shojaee, S. A.; Winiarski, B.; Liu, Z.; Li, L.; Pelapur, R.; Shodiev, A.; Yao, W.; Doux, J.-M.; Wang, S.; Li, Y.; Liu, C.; Lemmens, H.; Franco, A. A.; Meng, Y. S. Coupling of Multiscale Imaging Analysis and Computational Modeling for Understanding Thick Cathode Degradation Mechanisms. Joule 2023, 7 (1), 201–220. https://doi.org/10.1016/j.joule.2022.12.001.
- **제조 구조에서 CBD 위치와 성능으로** — SI ref. 5 (SI p.12): Chouchane, M.; Rucci, A.; Lombardo, T.; Ngandjong, A. C.; Franco, A. A. Lithium Ion Battery Electrodes Predicted from Manufacturing Simulations: Assessing the Impact of the Carbon-Binder Spatial Location on the Electrochemical Performance. Journal of Power Sources 2019, 444, 227285. https://doi.org/10.1016/j.jpowsour.2019.227285.
- **캘린더링 중 형상 변화 비교** — SI ref. 6 (SI p.12): Lu, X.; Daemi, S. R.; Bertei, A.; Kok, M. D. R.; O’Regan, K. B.; Rasha, L.; Park, J.; Hinds, G.; Kendrick, E.; Brett, D. J. L.; Shearing, P. R. Microstructural Evolution of Battery Electrodes During Calendering. Joule 2020, 4 (12), 2746–2768. https://doi.org/10.1016/j.joule.2020.10.010.
- **굴곡도 연산자** — 본문 ref. 18 (p.7): Cooper, S. J.; Bertei, A.; Shearing, P. R.; Kilner, J. A.; Brandon, N. P. TauFactor: An Open-Source Application for Calculating Tortuosity Factors from Tomographic Data. SoftwareX 2016, 5, 203–210.

## 13. [미확인] 목록

- 가압·탈압 이력, 법선하중·압력·롤 갭·롤 지름·롤 속도·횟수, 원통형 다이 지름, 초기 분말 충전 높이, 벽과 분말의 마찰, 탈압 직전/직후 두께. 제조 온도는 §4에 있지만 이 역학 조건은 없다.
- Table S3 기공률의 측정 연산자·진밀도 출처·같은 시편에서 두께/질량/기공률을 동시에 쟀는지, 층별 기공률. 압력 중 측정인지에 관한 기공률 프로토콜이 없다.
- 각 FEM 전극의 시드·정확한 입자 수·메시 수렴·시간 간격·솔버 허용오차·CPU/RAM, 활성입자 확산 및 반응의 완전한 매개변수 세트, Table S2 전류에서 1C로의 대응.
- 분쇄 모사 “factor of 6”의 코드상 정의, 볼밀 후 입도 분포의 수치, 섬유 굽힘·PTFE 섬유화의 실측값, 층별 실험 굴곡도와 입자별 실측 SOD.
- RF의 DOD 처리, 훈련·검증의 전극/입자 그룹 분리·시드, “4 branches”에 대응하는 실제 인자, 미학습 전극에서의 별도 오차, 첫 번째 “average error”의 명시적 수식. 실험 오차 막대의 개별 셀 원자료, 역이층 반복수와 고율 장기 수명.
- **API 대조 보류(원문에 없다는 판정과 구별):** 안내 PDF 두 개의 요지·그림, MATLAB 기본값, Python 구현, DATA 파일별 메타데이터, 구현과 논문 사이 실제 차이. 정본 카드·동저자 동년 카드·타 카드의 미첨부 줄은 **정본 확인 못 함 (API)**.

## 🔗 관련 카드

- [`kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode`](kang2026_multiscale_inverse_design_ptfe_fibrillation_dry_electrode.md) — [F] L392의 인용 서지와 첫 쪽 일치. 이 논문은 PTFE를 별도 섬유화 역학으로 풀지 않고 CBD로 통합한다.
- [`comparison_vs_ours_DEM`](../comparison_vs_ours_DEM.md) — [F] 묶음 L125의 건식 후막 FEM–ML 확보 대상으로 연결. **가압·탈압 근거가 아닌 미세구조 → 이용률·율 특성 대리 모델**로 분류할 것을 제안한다. 두 문서 자체의 다른 2차 수치 충돌 여부는 정본 확인 못 함 (API).
- 정본 papers/에 이 논문 중복 카드 없음(파일 목록 · DOI `10.1021/acsenergylett.4c00203` · 제목 · ‘Chouchane’ 검색 — 인용 카드만 있음) [메인 세션 대조 2026-11-30]
- [`danner2016_thick_electrode_3d_microstructure_resolved_simulation`](danner2016_thick_electrode_3d_microstructure_resolved_simulation.md) — 이 논문 ref 9: 후막에서 3D 디지털 트윈을 처음 쓴 예 — 전자 전도망이 전 두께에 이어져야 한다는 근거(p.1) [메인 세션 연결 2026-11-30]
- [`taufactor_tortuosity_factor_tomography_tool`](taufactor_tortuosity_factor_tomography_tool.md) — 이 논문 ref 18: RF 다섯째 특징 ‘분리막 평면 → 입자 평면 전해액 굴곡도’의 계산 도구(p.2) [메인 세션 연결 2026-11-30]
- [`heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct`](heenan2020_nmc811_calendering_defects_cycling_cracking_multiscale_xct.md) — 이 논문 ref 34: NMC811 은 분리막/캘린더 롤 쪽에서 균열이 잘 난다는 근거 — 분리막 근처 분쇄 조각에 대한 저자 해석(p.4) [메인 세션 연결 2026-11-30]
- [`zhang2023_pfib_multiscale_imaging_4d_thick_cathode`](zhang2023_pfib_multiscale_imaging_4d_thick_cathode.md) — 이 논문 SI ref 1: 확률 전극에 넣은 NMC811 실형상의 PFIB 출처(SI p.2) — 같은 그룹의 후막 PFIB-SEM + 4D 모델 [메인 세션 연결 2026-11-30]
- [`lu2020_insitu_nanoct_calendering_microstructural_evolution`](lu2020_insitu_nanoct_calendering_microstructural_evolution.md) — 이 논문 SI ref 6: FEM 전기화학 모델의 출처(refs 5–6 · SI p.2) — 그 카드는 나노 CT 안에서 누른 캘린더링 미세구조 진화 [메인 세션 연결 2026-11-30]
- [`cronk2026_lis_positive_electrode_geometry_fem`](cronk2026_lis_positive_electrode_geometry_fem.md) — 같은 그룹(Cronk · Chouchane · Meng)이 MATLAB 확률 기하 + TauFactor + FEM 골격을 전고체 Li–S 양극에 쓴 판 — 그 카드가 이 논문을 ‘함께 받을 2순위’로 적었다(이 논문의 참고문헌 밖) [메인 세션 연결 2026-11-30]
- [`qin2026_bilayer_cathode_cgmd_dem_graded_thick_electrode`](qin2026_bilayer_cathode_cgmd_dem_graded_thick_electrode.md) — 이중층 후막의 제조 이력(적층 → 캘린더링 → 스프링백)을 CGMD-DEM 으로 계산 — 이 논문이 계산하지 않은 캘린더링 중 층 경계 · 공극 경사 변화의 짝(참고문헌 밖 · 이 논문 ref 26 Shodiev 2022 를 함께 인용) [메인 세션 연결 2026-11-30]

<!-- 끝 보고
slug chouchane2024_dry_thick_electrode_fem_ml_rate_capability · 카드 약 240줄 · 첨부 크롭 본 10 / 안 본 5 · 손·재크롭 없음
INDEX_DEM 절 제안: 흐름 밖 — 건식 후막 구조·전기화학 FEM·입자별 ML 대리 모델 / 단계 7 후처리
서지: queue PDF Title은 제작 표지 nz4c00203 1..7, Author 공란; 첫 쪽 원제·다섯 저자 채택. 후보 인용·DOI 일치
핵심: 2,076입자 × 4 DOD = 8,304 관측; FEM 대비 SOD 상대오차 7.3%; 실험 1C 38 → 86 mAh/gNMC
카드 문제: 타 카드 서지 충돌은 받은 범위에서 없음. 원문 내부 전류 0.2 ↔ 8, Table S3 로딩 산술·체적 비교 기준 등 §11
남은 미확인: 전극 단위 hold-out, 4 branches의 코드 인자, 표 전류와 실제 운전 연결
못 한 것: 정본 검색·저장소 PDF/소스 정적 대조·repo 그림·파일 작업·커밋·push; 정본 확인 못 함 (API)
comparison_vs_ours_DEM: 압밀 FEM과 구별해 구조 → 입자 평균 SOD → 층별 설계 → 율 시험을 넣을 것
남의 카드 🔗 관련 카드 제안: [chouchane2024_dry_thick_electrode_fem_ml_rate_capability](chouchane2024_dry_thick_electrode_fem_ml_rate_capability.md) — NMC811 건식 후막 FEM–RF·이층 율 특성
의도 대조: 일부 (논문 의도 채움·저장소 구현 대조 보류)
-->
