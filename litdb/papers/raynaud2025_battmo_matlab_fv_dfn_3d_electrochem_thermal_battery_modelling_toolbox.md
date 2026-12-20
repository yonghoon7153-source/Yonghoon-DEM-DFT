<!-- digest 표준 양식 (paper-level STANDALONE).  본 = taufactor_tortuosity_factor_tomography_tool.md (소프트웨어 · 방법 TOOL 카드 — "경쟁자 아님 / 도구" 틀) + quach2025_mpm_dem_double_scale_inertial_cohesive_column_collapse.md (듀엣 머리 · §0-A 나눔 · §0-1 의도 대조 · 절별 결과 · 원문 문제 · Q&A · 짧은 원문 꼴).
     원문 = arXiv 프리프린트 v2 (arXiv:2512.17933v2 [physics.comp-ph] · 2026-06-11 · 7 쪽 = 본문 5 쪽 + 참고문헌 2 쪽 · 쪽 = 인쇄 1–7 = PDF 1–7 · 어긋남 없음) · SI 없음 (본문에 보충 자료 언급 없음 · 문서 · 예제는 웹 주소 둘만 가리킴 — 열지 않음).
     DFT / DEM 나눔 (1저자 12-18 "dft, dem 잘 분류해서 써줭"): **DFT = 없음** · **DEM = 없음** · 이 논문은 **소프트웨어 논문** (연속체 셀 모델 도구 · DFN 바탕 유한체적) — F1 PyBOP (N-193) 과 같은 분류를 쓴다 (§0-A).
     값 표지: [인쇄] = 본문 · 그림 안 인쇄 글자 · [판독] = 그림에서 눈으로 읽은 값 (방법 병기) · [카드 산술] = 이 카드가 계산 (식 병기) ·
     [카드 추론] = 원문에 말이 없어 카드가 읽은 뜻 · [우리] = 리포 기록 (판정 없음) · [미확인] = 원문 7 쪽 전수에 없음.  본문은 글자 층 (PyMuPDF) + 80 · 300 · 400 · 500 dpi 렌더로 전부 읽었다.
     크롭: 도구 그림 2 (그대로 · 잘림 없음) · 번호 없는 표 1 (손) · 본문 16 (손) · 식 0 (원문에 식이 하나도 없다) · 전부 눈으로 확인 (`viewed: true`) · 다시 자른 것 17 (첫 손 크롭이 이웃 문단 글자 윗부분 · 표 괘선을 물어 여백을 고쳐 다시 자름). -->
# BattMo — MATLAB 유한체적 DFN 바탕 전지 셀 모델 도구 (P2D · P3D · 3D 코인 · 파우치 · 젤리롤 형상 라이브러리 · 전기화학-열 완전 결합 · 자동미분 + 수반 (adjoint) 기울기로 보정 · 설계 최적화 · 계산 그래프 모델 구조 · JSON + BattINFO 입력) — 소프트웨어 소개 7 쪽 · 식 0 · 검증 · 성능 숫자 0 · DFT 0 · DEM 0 (SINTEF · arXiv 2512.17933v2)

> slug `raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox` · DOI `n/a (arXiv:2512.17933v2 · 학술지 DOI 없음)` · type `tool (continuum cell-model software · MATLAB finite-volume DFN/P2D/P3D/3D cells · electrochemical–thermal · AD + adjoint calibration · computational-graph models · arXiv preprint · no SI)` · PDF `F2_BattMo_2512.17933v2.pdf` (= 업로드 `F2. Preprint BattMo - Battery Modelling Toolbox.pdf` · `2512.17933v2.pdf` · 같은 md5 `65ff6779…2117`) · digested 2026-12-21 · status ✅
>
> **원제**: *BattMo - Battery Modelling Toolbox* (p.1)
> **저자 · 소속 (p.1)**: Xavier Raynaud*¹ · Halvor Møll Nilsen¹ · August Johansson¹ · Eibar Flores² · Lorena Hendrix² · Francesca Watson¹ · Sridevi Krishnamurthi² · Olav Møyner¹ · Simon Clark² — ¹ SINTEF Digital, Dept. of Mathematics and Cybernetics, Norway · ² SINTEF Industry, Dept. of Sustainable Energy Technology, Norway (* 교신) [인쇄 p.1]
> **서지**: arXiv:**2512.17933v2** [physics.comp-ph] · **11 Jun 2026** (v2 날짜 · 왼쪽 여백 인쇄 p.1) · 학술지 · 권 · 쪽 · DOI **없음** (프리프린트) · v1 날짜는 PDF 에 없음 [미확인] — arXiv 번호 앞 네 자리 2512 = 2025-12 첫 등록으로 읽어 slug 해를 2025 로 했다 [카드 추론 · 번호 관례].  글 꼴 (Statement of need · State of the field · Software design · Research impact statement · AI usage disclosure) 은 소프트웨어 학술지 투고 꼴이지만 **어느 학술지인지 원문이 안 밝힌다** [미확인].
> **코드 · 판**: BattMo (MATLAB) — **판 번호 · 라이선스 · 저장소 보존 DOI 를 원문이 안 적는다** [미확인] · 문서 · 예제 목록 웹 주소 둘 (p.4 · `txt_p4_examples.png`) — **열지 않았다** (1저자가 주면 판 · 라이선스를 대조).
> **연구비 (p.5)**: EU IntelLiGent (101069765) · HYDRA (875527) · BIG-MAP (957189) · BATMAX (101104013) · DigiBatt (101103997) [인쇄].
> **짝 카드**: F1 PyBOP (Planden 외 2025 JOSS · N-193 · 카드 [`planden2025_pybop_battery_model_parameterisation_design_optimisation`](planden2025_pybop_battery_model_parameterisation_design_optimisation.md)) — 이 논문 ref [14] 로 인용되고 §2 에서 "PyBaMM 의 보정 · 최적화는 외부 패키지 PyBOP" 로 대비된다.
> **그림 · 크롭**: `litdb/figures/raynaud2025_battmo_matlab_fv_dfn_3d_electrochem_thermal_battery_modelling_toolbox/` 19 장 (그림 2 · 표 1 · 문단 16) · 전부 눈으로 확인.

---

## 0. 결론 먼저 — 우리 질문에 대한 답

**한 문장**: SINTEF 가 저류층 모사 도구 MRST 위에 세운 **MATLAB 유한체적 전지 셀 모델 도구** BattMo 의 소개문이다 — 바탕 모델은 **DFN** (Doyle–Fuller–Newman) 이고 그 위에 **전기화학-열 완전 결합 · SEI 성장 (Safari · Bolay) · 도금 · Si/흑연 복합 · Si 팽윤** 을 얹으며, 형상은 **코인 · 다층 파우치 · 젤리롤 원통 3D + P2D/P3D 용 1D/2D 격자**를 매개변수로 만든다; 소프트웨어 쪽 새로움은 ① 모델을 **계산 그래프** (변수 = 마디 · 함수 관계 = 방향 가지) 로 짜서 부분 모델을 그대로 두고 결합 모델만 새로 만드는 구조 (그림 2) 와 ② **자동미분 + 수반 계산**으로 모든 매개변수에 대한 목적 함수 기울기를 얻어 **기울기 기반 보정 · 설계 최적화**를 하는 것이다 (p.1–2 · p.4).

**우리에게 한 줄**: 값은 하나도 안 옮긴다 (원문에 재료 값 · 계산 결과 · 성능 숫자 · 식이 하나도 없다) — 가져올 것은 **위치**다: 우리 STEP4 (전기화학 시간전개 자체 코드 + PyBaMM 대조 [우리 · `REPORT_TO_COWORK.md:377`]) 와 M5 / T8 (P2D 파라미터 export [우리 · `kb/CODES.md:76` · `kb/open_items.md` M5]) 의 **두 번째 연속체 셀 모델 후보**이자 **입력 꼴 (JSON 스키마 + BattINFO 온톨로지)** 의 한 표준 후보 — 단 BattMo 는 **액체 전해질 DFN** 바탕이고 원문에 **전고체 (고체 전해질 · 입자 접촉 · 적층압) 말이 0 회**라서 우리 계 (LPSCl + NCM 복합 양극) 에 바로 쓸 수 있다는 근거는 원문에 없다.

### 0-A. ★ DFT / DEM 나눔 (1저자 요청) — 소프트웨어 논문 분류

| 축 | 이 논문에 있나 | 내용 | 표지 · 쪽 |
|---|---|---|---|
| **DFT** (전자 구조 · 원자 계산) | **없음** | 원자 · 전자 계산 0 회 · 재료 값 0 개 (재료 이름만: 기능 목록의 '재료 데이터베이스 NMC · NCA · LFP · LNMO · SiGr · 전해질') | 원문 낱말 셈 (DFT · first-principles · ab initio · atom 0 회) · [인쇄] p.2 |
| **DEM** (입자 계산) | **없음** | 입자 하나하나를 푸는 계산 0 회 · 입자는 DFN 의 '대표 구 입자 안 고체 확산' (그림 2 SolidDiffusion 마디) 으로만 | 원문 낱말 셈 (DEM · discrete element · particle packing 0 회) · [판독] 그림 2 |
| **연속체 셀 모델 (소프트웨어)** | **전부** | DFN 바탕 · 유한체적 · 완전 암시 시간 · 전기화학-열 결합 · 1D/2D/3D 형상 · 자동미분 · 수반 · 기울기 보정 · 설계 최적화 | [인쇄] p.1–2 · p.4 |

→ **분류 = 소프트웨어 논문 (도구) · DFT 0 · DEM 0.**  DFT 표 (`INDEX.md` · `comparison_vs_ours.md`) 에는 넣지 않는다 (재료 · 원자 값 0).  색인은 생성 인덱스 `INDEX_DEM.md` (type `tool …` → DEM · 연속체 · 도구 트랙 · TauFactor · Eizenhammer 2026 · Tabakovic 2026 과 같은 자리) 에 자동으로 들고, `comparison_vs_ours_DEM.md` §F (우리가 아직 못 하는 것 / 흡수할 것) 에 '값 전이 0 · 위치만' 한 블록.  F1 PyBOP 카드 (`planden2025_pybop_battery_model_parameterisation_design_optimisation` · N-193) 와 대조한 결과: **같다** (DFT 0 · DEM 0 · 도구 · INDEX_DEM '기타' · §F) — 2026-12-20 점검.
→ **소프트웨어 논문 분류 규칙 (F1 · F2 공통으로 굳힘)**: ① 원자 계산 · 원자 값이 있으면 DFT 트랙 (MLIP · MD 도구 = `yoo2026_jet_mlips_…` 처럼 §J 블록) ② 그 밖의 연속체 · 셀 · 미세구조 도구는 type 을 `tool (…)` 로 시작해 DEM · 연속체 트랙 + `comparison_vs_ours_DEM.md` §F ③ 두 트랙 모두 '값 전이 0 · 위치 · 절차만' ④ 판 번호 · 라이선스 · 검증 숫자가 원문에 없으면 [미확인] 으로 적고 링크는 열지 않는다.

## 0-1. ★ 고른 의도 대조

1저자 업로드 (F2 · 후보 표 행 없음 · 12-18 직접 업로드 · F1 PyBOP 과 한 묶음) · 요청 = "DFT / DEM 잘 분류해서" · 조정 세션 메모 = "소프트웨어 논문 · F1 과 같은 분류" · 관례상 [DEM 우선] 묶음의 네 항목 (CURATOR_BRIEF 2-5) 도 본다.

| 의도 문장 | 원문이 채우나 | 위치 · 값 · 조건 |
|---|---|---|
| DFT / DEM 나눠 쓰기 | **채움** | §0-A — DFT 0 · DEM 0 · 연속체 셀 모델 도구 |
| 소프트웨어 논문으로 F1 PyBOP 과 같은 분류 | **채움** (이 카드 쪽) | §0-A — F1 카드와 대조 끝 · 같음 (2026-12-20) · 원문 안에서 PyBOP 은 ref [14] 로 '외부 보정 패키지' 로 나온다 (p.2) |
| (i) DEM (단단한 구 · 점접촉) 의 한계를 말한 문장 | **없음** | DEM 이 원문에 안 나온다 |
| (ii) 입자 소성 · 큰 변형을 넣기 어려운 이유와 우회 · 비용 | **없음** | 기계 모델은 'Si 팽윤 모델' 한 줄 (기능 목록 · p.2) 뿐 · 설명 · 식 · 참고문헌 0 |
| (iii) 2D / 3D 와 전이에 대한 말 | **일부** | 셀 형상 차원만: *"supporting fully 3D geometry"* (p.1) · *"1D and 2D grids for P2D and P3D models can also be generated"* (p.2) · PyBaMM 은 2D · 3D 가 *"just recently (2025)"* (p.2) — 입자 · 미세구조 차원 말은 0 |
| (iv) 압력을 뺄 때의 거동 | **없음** | 압력 · 적층압 · 하중 0 회 |

## 1. 한 줄 요약

MRST (MATLAB Reservoir Simulation Toolbox) 의 격자 · 비선형 풀이 · 유한체적 · 완전 암시 시간 적분 위에 DFN 전지 모델을 계산 그래프로 짠 MATLAB 도구 — 매개변수형 3D 셀 형상 · 전기화학-열 결합 · SEI · 복합 전극 · 자동미분과 수반 기울기를 한 틀에 넣었다고 소개하는 7 쪽 소프트웨어 글이고, 결과 · 검증 · 성능 숫자는 하나도 싣지 않았다.

## 2. 메타

| 항목 | 값 | 표지 |
|---|---|---|
| 종류 | 소프트웨어 소개 (프리프린트 · 7 쪽 · 본문 5 쪽 · 그림 2 · 번호 없는 표 1 · 식 0 · 참고문헌 20) | [인쇄] |
| 언어 · 바탕 | MATLAB (기본 라이선스로 충분 · 추가 도구상자 불필요) · Octave 호환을 '시도' · MRST 위 [12] | [인쇄] p.2 |
| 선형 풀이 | AMGCL (오픈소스 C++ 대수 다중격자 [7]) 전처리기 **권장** (필수 아님) · 다중 스레드 | [인쇄] p.2 |
| 이산화 | 저차 유한체적 · 완전 암시 시간 이산화 (MRST 제공) | [인쇄] p.2 |
| 바탕 모델 | DFN [8] (Doyle · Fuller · Newman 1993) | [인쇄] p.1 |
| 결합 | 전기화학-열 **완전 결합** | [인쇄] p.1 · p.2 |
| 열화 | SEI (Safari [15] · Bolay [3] 모델) · 도금 [10] (Hein 외) | [인쇄] p.2 |
| 재료 · 전극 | 복합 (Si + 흑연) · Si 팽윤 · 재료 DB: NMC · NCA · LFP · LNMO · SiGr · 전해질 | [인쇄] p.1–2 |
| 형상 | 코인 · 젤리롤 · 다층 파우치 (탭 배치 여럿) · 매개변수형 · P2D/P3D 용 1D/2D 격자 | [인쇄] p.2 |
| 운전 | CC · CV · CCCV · 시계열 | [인쇄] p.2 |
| 미분 | 자동미분 · 수반 계산 → 목적 함수의 모든 매개변수 기울기 | [인쇄] p.1 |
| 입력 | JSON 스키마 · BattINFO 온톨로지 · FAIR [20] | [인쇄] p.1 |
| 전지 밖 | 알칼리 막 전해조 · 양성자 세라믹 막 모델 | [인쇄] p.2 |
| 가족 | BattMo (MATLAB · 이 글) · BattMo.jl (Julia) · PyBattMo (BattMo.jl 의 Python 감싸개) · BattMoApp (BattMo.jl 위 웹앱) | [인쇄] p.5 표 |
| 숫자로 안 적힌 것 | 판 번호 · 라이선스 · 셀 수 · 격자 크기 · 계산 시간 · 정확도 · 다른 코드 · 실험과의 대조 · 보정 사례의 매개변수 수 · 목적 함수 · 최적화 알고리즘 이름 | [미확인] |
| 검증 | **없음** — 예제가 *"documented and tested"* 라는 말뿐 (p.4) · 그림 · 표 · 숫자 0 | [인쇄] · [카드 추론] |

## 3. 방법 ★ (소프트웨어 설계 · 원문이 말한 만큼만)

### 3-1. 모델 · 물리 (p.1 · `txt_p1_abstract_fv_dfn.png` · `txt_p1_abstract_dfn_thermal_sei_composite.png`)

- *"a flexible finite volume continuum modelling framework in MATLAB® [18] for simulating the performance of electro-chemical cells"* · *"even considering 3D designs such as cylindrical and prismatic cells"* [인쇄 p.1].
- *"The Doyle-Fuller-Newman (DFN) [8] approach is used as a base model. We include fully coupled thermal simulations."* [인쇄 p.1].
- DFN 식 (전해질 농도 · 전위 · 고체 전위 · 입자 안 확산 · Butler–Volmer 계면 속도) · 열 식 (열원 항 · 경계) · SEI · 도금 식은 **원문에 하나도 없다** — 이름과 참고문헌만 [미확인].
- 그림 2 의 마디 이름에서 읽히는 DFN 활물질 부분 모델의 짜임 [판독 · 300 dpi 크롭 + 쪽 렌더 두 번]: 계면 (Interface) 쪽 = 전극 표면 농도 · 전극 전위 · 전해질 농도 · 전해질 전위 · 온도 → 평형 전위 OCP0 · 온도 계수 dUdT → OCP → 과전압 eta · 교환 전류 j0 → 삽입 플럭스 intercalationFlux; 고체 확산 (SolidDiffusion) 쪽 = c · cSurface · T · D (확산 계수) · flux → 부피 원천 Rvol · massSource · massAccum · massCons (질량 보존 식) · solidDiffusionEq (고체 확산 식) · cAverage.
  - T → Interface.T · SolidDiffusion.T (온도가 계면과 확산 계수 둘 다로 들어감) · SolidDiffusion.T → D (온도 의존 확산 계수로 읽힘 [카드 추론 · 식 없음]) · OCP0 · dUdT · T → OCP (OCP = OCP0 + (T − T_ref)·dUdT 꼴로 읽힘 [카드 추론 · 식 없음]).
  - 마디 23 개 [판독 · 셈 두 번].

### 3-2. 수치 · 바탕 코드 (p.2 · `txt_p2_design_mrst_octave_amgcl.png`)

- MRST [12] 가 *"meshing intricate geometries, solving large nonlinear systems of equations, visualizing the results, etc, in addition to fundamental robust, low-order finite volume methods and fully implicit time discretization"* 을 준다 [인쇄].
- *"Neither BattMo nor MRST rely on extra MATLAB® packages; the basic license is sufficient."* · Octave 호환은 *"we try to provide"* (보장 아님) [인쇄].
- AMGCL [7] 전처리기 권장 — *"for fast, multi-threaded solution of linear systems"* [인쇄] · 속도 숫자 0 [미확인].

### 3-3. 계산 그래프 모델 구조 (p.1 · p.4 · 그림 2 · `fig_2.png` · `txt_p1_abstract_graph.png` · `txt_p4_graph_model.png`)

- 모델마다 그래프: 마디 = 변수 · 방향 가지 = 함수 관계 [인쇄 p.4].
- *"A model is ready for simulation when the graph's roots are the governing variables and its leaves the governing equations."* [인쇄 p.4].
- 결합: *"Coupling two models is done by creating a new coupling model that contains both as sub-models. Their graphs become sub-graphs, and new edges are added to represent coupling mechanisms, allowing most sub-models to remain unchanged."* [인쇄 p.4].
- 그래프를 둘러보는 대화형 도구가 있다 (이름 · 사용법은 문서로 넘김) [인쇄 p.4].
- 그림 2 판독 [판독]: 뿌리 (들어오는 가지 없음) = SolidDiffusion.c · SolidDiffusion.cSurface · T · Interface.phiElectrode · Interface.cElectrolyte · Interface.phiElectrolyte (마지막 셋은 이 부분 모델 밖 — 전극 · 전해질 모델에서 결합으로 들어오는 값으로 읽힘 [카드 추론]); 잎 (나가는 가지 없음) = SolidDiffusion.massCons · SolidDiffusion.solidDiffusionEq (식) + **SolidDiffusion.cAverage (식이 아닌 출력량)** — 본문의 '잎 = 지배 식' 은 이 그림에서는 엄밀히 맞지 않는다 (§10-6).

### 3-4. 형상 라이브러리 (p.2–3 · 그림 1 · `fig_1.png` · `txt_p2_format_library.png`)

- *"We support coin cells, jelly roll cells and multi-pouch cells with different tab layouts. The geometries are parameterized and can be modified using a simple set of parameters. 1D and 2D grids for P2D and P3D models can also be generated."* [인쇄 p.2].
- 그림 1 (캡션 순서 = 왼쪽 위부터 시계 방향: 단층 파우치 → CR 2016 코인 → 30 층 파우치 → 젤리롤 원통) 판독 [판독 · 쪽 렌더 80 dpi + 코인 400 dpi · 파우치 500 dpi 두 번]:

| 칸 | 보이는 것 | 축 · 크기 [판독] |
|---|---|---|
| 왼쪽 위 · 단층 파우치 | 다섯 층 (양극 집전체 · 양극 활물질 · 분리막 · 음극 활물질 · 음극 집전체 — 범례 [인쇄 그림 안 글자]) · 양 · 음극 탭이 반대 끝으로 | 축 없음 |
| 오른쪽 위 · CR 2016 코인 | 위 = 양극 쪽 (빨강) · 아래 = 음극 쪽 (파랑) · 사이 흰 띠 (분리막) · 방사 격자 | z 0–0.6 mm · x · y 축 범위 각 ≈ 7–8 mm (x −10 ~ −2 · y ≈ −10 ~ −3) |
| 오른쪽 아래 · 30 층 파우치 | 층 쌓기 + 한쪽으로 뻗은 음극 탭 여럿 (파랑) · 반대쪽 양극 탭 (빨강) | x 0–50 · y 0–60 · z 0–≈3.4 mm · 보이는 음극 탭 ≈ 15–16 장 |
| 왼쪽 아래 · 젤리롤 원통 | 겉 원통 (회색 격자) + 확대 두 칸 (감긴 층 · 가운데 구멍 근처) | 축 없음 |

  - 코인: CR 2016 이름 (IEC 꼴 — 앞 두 자리 = 지름 mm · 뒤 두 자리 = 두께 0.1 mm → 20 mm × 1.6 mm [카드 추론 · 이름 관례]) 과 그림의 ≈ 7–8 mm × 0.6 mm 는 다르다 — 그림은 **전극 적층만** (캔 · 스페이서 · 스프링 없이) 그린 것으로 읽힘 [카드 추론] · 원문 치수 [미확인].
  - 30 층 파우치: 보이는 음극 탭 ≈ 15–16 장 ↔ '30 층' — '층' 이 단면 전극 하나를 세는지 원문이 안 밝힘 [미확인] · 두께 ≈ 3.4 mm / 30 ≈ 0.11 mm [카드 산술 · 판독값 위] (한 '층' 정의를 모르므로 물성으로 쓰지 않는다).
- 모든 그림은 **격자 (형상) 만** 보여 준다 — 계산 결과 (농도 · 전위 · 온도 장) 를 그린 그림은 원문에 하나도 없다.

### 3-5. 보정 · 최적화 (p.1 · `txt_p1_abstract_ad_adjoint.png` · `txt_p1_need_calibration.png` · `txt_p1_need_3d_users.png`)

- *"The solver in BattMo uses automatic differentiation and support adjoint computation. We can therefore compute the derivative of objective functions with respect to all parameters efficiently. Gradient-based optimization routines can be used to calibrate parameters from experimental data."* [인쇄 p.1].
- *"With an adjoint-based approach, we can effectively calibrate the models from experiments in a reasonable computational time."* [인쇄 p.1] — 사례 · 시간 · 매개변수 수 · 목적 함수 · 알고리즘 이름 0 [미확인].
- *"Design optimization can also be done on the geometry"* [인쇄 p.1] — 사례 0 [미확인].

### 3-6. ★ 입자 처리 · DEM 한계 · 소성 · 차원 · 탈압 (CURATOR_BRIEF 2-5)

- (i) DEM 한계: 해당 없음 (DEM 0) · 입자는 DFN 의 대표 구 입자 고체 확산 (그림 2) 으로만 들어온다 [판독 · 카드 추론].
- (ii) 소성 · 큰 변형: 'Si 팽윤 모델' 이름 한 줄 (p.2) · 식 · 설명 · 참고문헌 0 [미확인].
- (iii) 차원: 셀 형상 1D (P2D) · 2D (P3D) · 3D (코인 · 파우치 · 젤리롤) [인쇄 p.2] · 입자 · 미세구조 차원 말 0.
- (iv) 탈압: 없음 (압력 · 적층압 0 회).

## 4. 결과 — 절별 (원문 순서 · 짧은 글이라 전부)

### 4-1. 초록 (p.1 · `txt_p1_abstract_*.png` 다섯)
다섯 문단 = ① MATLAB 유한체적 연속체 도구 · 여러 화학 · 3D (원통 · 각형) ② JSON 스키마 입력 · BattINFO · FAIR ③ DFN 바탕 · 열 완전 결합 · SEI · Si+흑연 복합 ④ 계층 모델 · 계산 그래프 ⑤ 자동미분 · 수반 · 기울기 보정 [인쇄].

### 4-2. §1 Statement of need (p.1 · `txt_p1_need_3d_users.png` · `txt_p1_need_calibration.png`)
새 고성능 전기화학계가 에너지 전환에 필요 · 디지털 작업 흐름이 시제품을 줄인다 → BattMo 가 **완전 3D 형상 · 식 바꾸기 · 매개변수형 형상 라이브러리 · 형상 설계 최적화**로 보탠다 · 사용자 셋 (숙련 설계자 · 연구 소프트웨어 개발자 · 입문자) · 물리 모델의 어려움 = 매개변수 보정 → 수반으로 *"reasonable computational time"* [인쇄] (숫자 0).

### 4-3. §2 State of the field (p.2 · `txt_p2_field_pybamm_pybop_cidemod.png`)
- 오픈소스 전지 모델 코드: PyBaMM [17] · cideMOD [4] · LIONSIMBA [19] · PETLion [2] [인쇄].
- PyBaMM = *"to our knowledge, the most popular option"* · 2D · 3D 는 *"just recently (2025)"* · 보정 · 최적화는 보통 **외부 패키지 PyBOP [14]** 권장 (*"although coupled tightly to PyBaMM"*) · PyBaMM 의 열화 모델 폭은 *"a great strength"* [인쇄] — 2025 · 2D/3D 주장의 참고문헌은 없다 (§10-4).
- BattMo 의 바탕 = 3D 전기화학-열 결합 + 보정 · 최적화 · 열화 = SEI (Safari [15] · Bolay [3]) + 도금 [10] [인쇄].
- cideMOD (FEniCS [1] 바탕) = 3D 를 설계부터 지원하지만 **자동미분이 없어** 복잡한 비선형계 · 설계 최적화가 더 어렵다 [인쇄] — 이 평가의 근거 인용 없음 (§10-4).
- 견줌표 · 같은 문제 계산 대조 · 속도 비교 **없음** [미확인].

### 4-4. §3 Software design (p.2 · `txt_p2_design_mrst_octave_amgcl.png`) — §3-2 에 다 적음.

### 4-5. §3.1 기능 목록 14 항목 (p.2 · `txt_p2_functionality_list.png`)
JSON 입력 + 스키마 · 형상 라이브러리 · 그래프 모델 설계 · 전기화학-열 완전 결합 · 3D 시각화 · 매개변수 보정 · 설계 최적화 · CC/CV/CCCV/시계열 · SEI 성장 · 복합 재료 · **Si 팽윤** · 재료 DB (NMC · NCA · LFP · LNMO · SiGr · 전해질 등) · **알칼리 막 전해조** · **양성자 세라믹 막** [인쇄] — 굵게 쓴 셋은 원문 다른 곳에 설명 · 참고문헌이 없다 (§10-5) · §2 의 도금 [10] 은 목록에 없다.

### 4-6. §3.2 형상 라이브러리 (p.2–3 · 그림 1) — §3-4.

### 4-7. §3.3 그래프 모델 (p.4 · 그림 2) — §3-3.

### 4-8. §3.4 예제 (p.4 · `txt_p4_examples.png`)
*"Numerous documented and tested examples"* · 화학 · 재료 · 형상을 아무렇게나 짝지을 수 있게 하려 한다 (*"We seek to be cross-compatible"*) · 예제 목록은 웹 문서와 저장소 폴더로 넘김 [인쇄] — 열지 않음 · 예제 수 [미확인].

### 4-9. §3.5 BattMo 가족 (p.4–5 · `tab_battmo_family.png`)
번호 · 캡션 없는 표 — BattMo (MATLAB · 이 글) · BattMo.jl (Julia) · PyBattMo (BattMo.jl Python 감싸개) · BattMoApp (BattMo.jl 위 웹앱) [인쇄] → **Python 에서 부르는 길은 MATLAB 판이 아니라 Julia 판을 거친다** [인쇄 표] · 두 판 사이 기능 차이 · 결과 같음 여부 [미확인].

### 4-10. §4 Research impact (p.5 · `txt_p5_research_impact.png`)
JSON 입력 · 자습서 · Julia 다리로 *"reproducible battery cell development for research and education"* · 상용 · 비상용 과제에 쓰임 (이름 없음) · 출판 [5] (Clark 외 JES 2026 · 4680 원통 셀 **유사 4 차원 격자** 전기화학-열) · [16] (Schmitt 외 2026 · 1 Ah 흑연/LNMO 셀 매개변수 · 전기화학 데이터셋 · 학술지 · DOI 없음) · EU HYDRA · BATMAX 에서 **새 LNMO 셀 · 상용 LFP · NMC 셀을 1D · 3D 로** 모델 [인쇄].

### 4-11. §5 AI 사용 공개 (p.5 · `txt_p5_ai_disclosure.png`)
개발은 AI 도구 이전에 시작 → 개발에는 아주 적게 (ChatGPT · Microsoft Copilot) · 원고 문장 다듬기에 씀 · 저자가 검토 [인쇄].

### 4-12. §6 감사 (p.5 · `txt_p5_acknowledgements.png`) — EU 과제 다섯 (메타 줄) · 문장에 오타 (§10-2).

## 5. Figure set ★ (그림 2 · 표 1 · 문단 16)

| 그림 | 쪽 | 내용 | 파일 |
|---|---|---|---|
| Fig. 1 | p.3 | 매개변수형 형상 넷 (단층 파우치 · CR 2016 코인 · 30 층 파우치 · 젤리롤 원통) — 격자만 | `fig_1.png` (도구 크롭 그대로) |
| Fig. 2 | p.4 | 활물질 모델의 계산 그래프 (마디 23) | `fig_2.png` (도구 크롭 그대로) |
| 표 (번호 없음) | p.5 | BattMo 가족 넷 | `tab_battmo_family.png` (손) |
| 문단 16 | p.1–5 | 카드가 근거로 인용한 문단 | `txt_p1_*` · `txt_p2_*` · `txt_p4_*` · `txt_p5_*` |

## 6. 주장 ↔ 원문 증거 (소프트웨어 논문이라 결과 대신)

| 원문 주장 | 원문 안 증거 | 판정 [카드 추론] |
|---|---|---|
| *"quickly set up and solve models"* (p.1) | 없음 (시간 · 셀 수 0) | 증거 없음 |
| 3D 원통 · **각형** (p.1) | 그림 1 = 원통 (젤리롤) · 코인 · 파우치 — **각형 없음** · §3.2 목록에도 없음 | 일부 (§10-3) |
| 전기화학-열 완전 결합 (p.1–2) | 식 · 결과 그림 0 · 그림 2 에 T 마디 | 구조만 |
| 수반으로 *"reasonable computational time"* 보정 (p.1) | 사례 0 | 증거 없음 |
| 형상 설계 최적화 (p.1–2) | 사례 0 | 증거 없음 |
| *"documented and tested examples"* (p.4) | 웹 주소 둘 (안 엶) | 원문 밖 |
| HYDRA · BATMAX 에서 LNMO · LFP · NMC 1D · 3D (p.5) | 출판 [5] · [16] 이름만 | 원문 밖 |
| cideMOD 는 자동미분이 없어 어렵다 (p.2) | 인용 · 대조 0 | 저자 평가 |

## 7. 우리 대비 → `comparison_vs_ours_DEM.md` §F (2026-12-21 추가 블록 [Ray25])

### 7-1. 비교표 (값 전이 0 · 위치 · 방법만)

| 항목 | 이 논문 | 우리 [우리] | 견줄 수 있나 |
|---|---|---|---|
| 척도 | 셀 (전극 두께 방향 1D · 셀 2D/3D) · 입자 = DFN 대표 구 | DEM · MPM 입자 해상 (펠릿 · 복합 양극 미세구조) + STEP3 복셀 수송 + STEP4 전기화학 시간전개 | ⛔ 다른 척도 — **위 · 아래** 관계 |
| 전해질 | 액체 (DFN · 전해질 농도 · 전위 마디) · 원문에 고체 전해질 0 회 | 황화물 고체 전해질 LPSCl | ⛔ |
| 전기화학 셀 모델 | BattMo (MATLAB FV · AD · 수반) | STEP4 자체 코드 + PyBaMM 대조 [`REPORT_TO_COWORK.md:377`] | 방법 축 (두 번째 대조 후보) |
| 매개변수 넘김 | JSON 스키마 + BattINFO | M5 / T8 = P2D 파라미터 export (랩 P2D 데이터셋 스키마 대기 · σ 는 MLIP 상한 명시) [`kb/open_items.md` M5 · `kb/CODES.md:76`] | 꼴 후보 (§9) |
| 보정 | 자동미분 · 수반 기울기 (사례 0) | STEP4 매개변수 보정 경로 — 이 카드는 찾아보지 않았다 [미확인] | — |

### 7-2. 우리 계획에서의 자리

- 우리 계획 (DEM / MPM 으로 복합 양극을 누르고 · 빼고 · 그 구조의 수송을 재는 일) 의 **하류**: 단계 7 결과 (유효 이온 · 전자 전도 · 굴곡 · 접촉 면적) 를 셀 성능으로 넘길 때 받는 쪽의 한 후보 — 단 **원문이 전고체 DFN 을 말하지 않는다** (고체 전해질 · 입자 접촉 저항 · 적층압 0 회) [인쇄 낱말 셈].
- `kb/open_items.md` 의 '하지 않기로 한 것 — 셀 스케일 FEM (상하류 관계 유지)' 과 어긋나지 않는다: BattMo 는 우리가 만들 것이 아니라 **받는 쪽 도구** 후보다 [카드 추론].
- M5 export 의 꼴을 정할 때 'JSON 스키마 + BattINFO' 는 한 표준 후보 — 원문은 스키마 내용 · 항목 이름을 하나도 안 싣는다 (저장소 · 문서를 봐야 함 → 1저자가 주면) [미확인].

## 8. ★ 자세한 분석 — 우리 계획에 무엇을 주나 (이름마다)

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0 (판정 기준 미리) | 없음 | — |
| 단계 1 (3D 장 수 · 메모리) | 없음 (셀 격자 크기 · 메모리 숫자 0) | — |
| 단계 2–6 (MPM 준비 · 압축 · 탈압) | 없음 | — |
| 단계 7 (눌린 구조의 수송) | **하류 소비자 후보**: 유효 수송 값 → P2D/P3D/3D 셀 모델 (DFN) · JSON 입력 | 고체 전해질 DFN · 입자 접촉 저항 · 우리 값의 넣는 자리 (원문 0) |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ | 없음 | — |
| 후보 M0 (균질화) | 없음 (전극을 균질 다공체로 보는 DFN 은 *전기화학* 균질화지 압밀 구성식이 아님) | — |
| U0–U6 | 없음 | — |
| R1–R7 | 없음 (R6 · R7 = 'Si 팽윤' 이름뿐) | — |
| 결과 전 대조 항목 | 없음 (숫자 0) | — |
| 흐름 밖: STEP4 · M5 | 두 번째 연속체 셀 모델 대조 후보 (PyBaMM 다음) · JSON + BattINFO 넘김 꼴 · 수반 기울기 보정 경로 | 정확도 · 속도 · 전고체 지원 근거 |

- 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³) · 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) 과 나란히 놓을 숫자: **없음**.

## 9. 적용 인사이트 (내 연구에 어떻게)

1. **M5 / T8 넘김 꼴**: export 스키마를 정할 때 'JSON 스키마 + BattINFO' 를 후보 하나로 적어 둔다 — PyBaMM 매개변수 집합 꼴과 나란히 (원문은 스키마 내용 0 → 저장소 문서를 1저자가 주면 항목 대조) [카드 추론].
2. **STEP4 대조 후보 둘째**: 지금 STEP4 의 바깥 대조는 PyBaMM 하나 [우리]. BattMo (MATLAB · 기본 라이선스) 또는 Python 으로는 PyBattMo (Julia 판 감싸개) 를 두 번째 대조로 쓸 수 있다 — 단 **같은 DFN 을 두 코드에 넣어 같은지 본 기록이 원문에 없으니** 대조값을 '검증된 기준' 으로 부르지 않는다 [카드 추론].
3. **보정 경로**: 수반 기울기로 모든 매개변수를 한꺼번에 보정한다는 말은 사례 · 숫자가 0 이다 — 우리 STEP4 매개변수 보정을 이 근거로 계획하지 않는다 · F1 PyBOP 카드 (PyBaMM 쪽 보정) 와 짝으로 본다.
4. **전고체로 옮길 때 빈칸**: 고체 전해질 (단일 이온 전도 · 전해질 농도 변화 없음) · 입자 간 접촉 저항 · 적층압 의존 — 원문에 전부 없다 → 우리 단계 7 결과를 넣으려면 **모델을 고쳐야 할 가능성** [카드 추론 · 원문 밖 확인 필요].

## 10. 원문 안 어긋남 · 오탈자 · 빈 곳 (카드 문제 아님 · 원문 문제)

1. **본문에 인용되지 않은 참고문헌 셋**: [6] COMSOL · [11] DandeLiion · [13] MRST 2025a (본문은 MRST 를 [12] 로만 인용) [인쇄 · 본문 낱말 셈].
2. 오탈자: *"BattMo has been mainly been developed"* (p.5) · *"as well calibration and optimization"* (p.2 · as 빠짐) · *"The following software include"* (p.4) · *"uses automatic differentiation and support adjoint"* (p.1) [인쇄].
3. 초록 *"3D designs such as cylindrical and prismatic cells"* ↔ 형상 라이브러리 (§3.2) = 코인 · 젤리롤 · 다층 파우치 · 그림 1 에 **각형 없음** [인쇄 둘 다].
4. §2 의 남 평가 두 개에 근거 인용이 없다: PyBaMM 2D · 3D *"just recently (2025)"* · cideMOD 는 자동미분이 없어 *"more challenging"* [인쇄].
5. 기능 목록의 Si 팽윤 · 알칼리 막 전해조 · 양성자 세라믹 막 = 설명 · 참고문헌 0 · 반대로 §2 의 도금 [10] 은 목록에 없음 [인쇄].
6. 본문 *"ready for simulation when the graph's roots are the governing variables and its leaves the governing equations"* ↔ 그림 2 의 잎에 **SolidDiffusion.cAverage** (식이 아닌 출력) · 뿌리에 결합으로 들어오는 전해질 · 전극 변수 — 부분 모델 그림이라 생기는 차이로 읽힘 [판독 · 카드 추론].
7. **검증 · 성능 숫자 0**: *"quickly"* · *"efficiently"* · *"reasonable computational time"* · *"tested examples"* 를 받치는 숫자 · 그림 · 대조가 원문에 없다 [카드 추론 · over-claim 주의].
8. **식 0**: DFN · 열 · SEI · 도금 · Si 팽윤 · 복합 재료 식이 하나도 없다 · 어느 DFN 변형 (전해질 진한 용액 이론 · 열원 항) 인지 [미확인].
9. 그림 1: CR 2016 코인 그림의 축 범위 (≈ 7–8 mm × 0.6 mm [판독]) 가 CR 2016 이름의 치수와 다르다 — 무엇을 그렸는지 (전극 적층만?) 캡션이 안 밝힘 · 30 층 파우치의 '층' 정의 없음 (보이는 음극 탭 ≈ 15–16 [판독]).
10. 판 번호 · 라이선스 · 보존 DOI · 학술지 이름이 없다 — 재현 인용에 필요한 것 [미확인].
11. [16] Schmitt 외 2026 = 제목 · 해만 (학술지 · DOI 없음) [인쇄].

## 11. 인용 가능 문장 (deck/paper 용 · 원문 그대로)

- *"The Doyle-Fuller-Newman (DFN) [8] approach is used as a base model. We include fully coupled thermal simulations."* (p.1)
- *"The solver in BattMo uses automatic differentiation and support adjoint computation. We can therefore compute the derivative of objective functions with respect to all parameters efficiently."* (p.1)
- *"A model is ready for simulation when the graph's roots are the governing variables and its leaves the governing equations."* (p.4)
- *"Coupling two models is done by creating a new coupling model that contains both as sub-models. Their graphs become sub-graphs, and new edges are added to represent coupling mechanisms, allowing most sub-models to remain unchanged."* (p.4)
- *"Based on FEniCS [1], cideMOD by design allows for simulations in 3D, but the lack of automatic differentiation means handling complex nonlinear systems and performing design optimization is more challenging."* (p.2 · 저자 평가)

## 12. 주의 / 한계 (over-claim 방지)

- 프리프린트 · 소프트웨어 소개 · 식 · 검증 · 숫자 0 → **도구 존재와 설계 서술의 출처로만** 인용 · 정확도 · 속도 · 보정 성능의 출처로 쓰지 않는다.
- 액체 전해질 DFN — 전고체 셀에 쓸 수 있다는 근거로 쓰지 않는다.
- 재료 DB 의 재료 이름 (NMC · NCA · LFP · LNMO · SiGr) 은 **값이 아니다** · 절대값 전이 0 건.

## 13. 참고문헌 — 우리가 더 볼 것 (원문 목록 서지 그대로 + 이유 한 줄)

- [8] Marc Doyle, Thomas F. Fuller, and John Newman, *Modeling of Galvanostatic Charge and Discharge of the Lithium/Polymer/Insertion Cell*, J. Electrochem. Soc. 140(6):1526–1533, 1993, doi 10.1149/1.2221597 — DFN 원전 (BattMo 바탕 모델 · 우리 STEP4 · M5 의 식 원전) · litdb 카드 없음 (12 카드가 언급만).
- [17] Valentin Sulzer, Scott G Marquis, Robert Timms, Martin Robinson, and S Jon Chapman, *Python battery mathematical modelling (pybamm)*, J. Open Res. Softw. 9(1), 2021, doi 10.5334/jors.309 — 우리 STEP4 대조 코드의 원전 · litdb 카드 없음.
- [5] Simon Clark, Xavier Raynaud, Halvor Møll Nilsen, and August Johansson, *Advanced coupled electrochemical-thermal simulations of 4680 cylindrical cells on a pseudo-four-dimensional grid*, J. Electrochem. Soc. 173(7):070503, April 2026, doi 10.1149/1945-7111/ae4896 — BattMo 를 실제 셀에 쓴 결과 · 격자 · 비용이 거기 있을 것 [카드 추론] · litdb 카드 없음.
- [4] Raul Ciria Aylagas, Clara Ganuza, Ruben Parra, Maria Yañez, and Elixabete Ayerbe, *cideMOD: An Open Source Tool for Battery Cell Inhomogeneous Performance Understanding*, J. Electrochem. Soc. 169(9), 2022, doi 10.1149/1945-7111/ac91fb — 3D 셀 모델의 다른 오픈소스 (FEniCS) · litdb 카드 없음.
- [16] Christina Schmitt, August Johansson, Xavier Raynaud, Eibar Joel Flores Cedeño, John Mugisa, Dane Sotta, Agathe Martin, Nicolas Schaeffer, Cédric Debruyne, Yvan Reynier, Simon Clark, and Dennis Kopljar, *Comprehensive parameter and electrochemical dataset for a 1 ah graphite/lnmo battery cell for physical modelling as a blueprint for data reporting in battery research*, 2026 (서지 일부만 — 학술지 · DOI 없음) — M5 export 의 '매개변수 보고 꼴' 선례 [카드 추론] · litdb 카드 없음.

## [미확인] 목록

- v1 날짜 · 학술지 · 판 번호 · 라이선스 · 보존 DOI
- DFN · 열 · SEI · 도금 · Si 팽윤 · 복합 재료의 식 · 변형
- 계산 시간 · 셀 수 · 격자 크기 · 정확도 · 다른 코드 / 실험 대조 · 보정 사례
- JSON 스키마 · BattINFO 항목 이름 · 예제 수 (웹 주소 둘 · 안 엶)
- 그림 1 코인 · 30 층 파우치의 실제 치수 · '층' 정의
- ~~F1 PyBOP 카드의 분류 (작성 중 · 이 카드를 쓸 때 정본에 없었다)~~ → 2026-12-20 대조 끝 · 같음 (§0-A)

## 원문 대조 기록 (이 카드 작성 중 직접 확인한 것 · 2026-12-21)

- 7 쪽 전부 글자 층 + 80 dpi 쪽 렌더로 읽음 · 그림 1 (코인 400 dpi · 파우치 500 dpi) · 그림 2 (300 dpi 크롭) 를 두 번씩 봄.
- [판독] 값 (코인 축 범위 · 높이 · 파우치 축 범위 · 탭 수 · 그래프 마디 수 · 뿌리 · 잎) 두 번 확인: 첫 판독 = 80 dpi 쪽 렌더 · 둘째 = 300–500 dpi 크롭.
- 쪽 번호 = 인쇄 1–7 = PDF 1–7 (어긋남 없음) · 업로드 두 파일 (`2512.17933v2.pdf` · `F2. Preprint BattMo - Battery Modelling Toolbox.pdf`) md5 같음.
- SI 누락 없음 (원문에 보충 자료 언급 없음) · 원문 속 웹 주소 (문서 · 예제 · COMSOL · Octave · MathWorks · MRST · DOI 링크) 는 열지 않음.

## 🔗 관련 카드

- [`planden2025_pybop_battery_model_parameterisation_design_optimisation`](planden2025_pybop_battery_model_parameterisation_design_optimisation.md) F1 PyBOP (N-193) — 이 논문 ref [14] · PyBaMM 쪽 보정 · 최적화 패키지 (§4-3).
- `taufactor_tortuosity_factor_tomography_tool` — 같은 '도구 카드' 꼴 (MATLAB · 소재 무관 · 경쟁자 아님).
- `tabakovic2026_mechanical_stress_eis_ica_drt_dfn` — DFN (PyBaMM) + 역학 결합 (적층압 경로) · BattMo 에 없는 기계 결합의 예.
- `eizenhammer2026_lfp_psd_halfcell_many_particle_fullcell` — 연속체 다입자 셀 모델 · DFN 대응 등가회로.
- `choi2024_digital_twin_review_echem` · `kim2024_digital_twin_acsenergyletters` · `park2020_digitaltwin_assb_foundational` — 셀 척도 모델을 쓰는 디지털 트윈 축.

## 🗨️ Q&A 로그

- **Q. DFT 인가 DEM 인가?** — 둘 다 아니다. DFN 바탕 연속체 **셀 모델 소프트웨어**다 (§0-A). 색인은 도구 · 연속체 트랙 (INDEX_DEM 생성 표) 에만 든다.
- **Q. 전고체 (LPSCl) 셀에 바로 쓸 수 있나?** — 원문에 고체 전해질 · 입자 접촉 · 적층압이 한 번도 안 나온다. 바로 쓸 수 있다는 근거는 이 글에 없다 (§9-4).
- **Q. PyBaMM 과 무엇이 다르다고 하나?** — 저자 말로는 3D 셀 · 전기화학-열 결합 · 보정 · 최적화를 처음부터 한 틀에 넣었고 (PyBaMM 은 3D 가 2025 부터 · 보정은 외부 PyBOP), 열화 모델 폭은 PyBaMM 이 낫다 (p.2). 같은 문제로 견준 숫자는 없다.
- **Q. 보정이 얼마나 빠른가?** — 숫자가 없다 (*"reasonable computational time"* 뿐 · p.1).
- **Q. Python 에서 쓸 수 있나?** — 원문 표로는 PyBattMo = **Julia 판 (BattMo.jl) 의 감싸개** 다. MATLAB 판을 Python 에서 부르는 길은 원문에 없다 (p.5).
- **Q. 우리 M5 (P2D 파라미터 export) 에 쓸 게 있나?** — 'JSON 스키마 + BattINFO' 라는 입력 꼴 하나. 스키마 항목은 원문에 없어 저장소 문서를 봐야 한다 (§9-1).
- **Q. SI 가 빠졌나?** — 아니다. 원문이 보충 자료를 말하지 않는다 (소프트웨어 소개 7 쪽).
