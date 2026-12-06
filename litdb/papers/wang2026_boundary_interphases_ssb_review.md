<!-- digest 2026-12-06 · Claude API (litdb-curator 절차) · 배치 20261206 #8 · API 한 번 호출 (파일 · 도구 · git 없음 · 공유 파일은 메인 세션이 합친다).
     그림 크롭 15 장 (본문 그림 11 = fig_1–fig_11 · 본문 표 4 = tab_1–tab_4 · SI 없음) · 전부 도구 (extract_figures.py) · 손 크롭 없음.
     첨부로 본 그림 (크롭을 직접 봄): fig_1 · fig_2 · fig_4 — 3 장. 패널마다 판독했다 (§5.1 · §5.2 · §5.4).
     안 본 그림 (크롭이 첨부되지 않음 · 크기 상한 6 MB): fig_3 · fig_5 · fig_6 · fig_7 · fig_8 · fig_9 · fig_10 · fig_11 — 8 장.
       이 그림들의 값은 ① 본문 글 · 캡션 (PDF 글 층) 에서 읽었다. ② 그림 안에 인쇄된 숫자 · 축 일부는 본문 PDF 의 쪽 그림 (document 블록 · 저해상도) 으로 읽고
       '‡ = 쪽 그림으로 봄 (크롭 아님)' 표지를 붙였다. ‡ 값은 해상도 때문에 자릿수를 잘못 읽었을 수 있다 — 크롭으로 다시 대조할 것.
     표 tab_1–tab_4 = PDF 글 층으로 읽었다 (크롭 이미지는 보지 않음). Table 2 · 본문 p.10 의 'Li OCl 3' 는 글 층이 깨진 것이다 → 쪽 그림에서 Li₃OCl 로 확인했다.
     쪽 표기: PDF 쪽 = 인쇄 쪽 ('N of 39') 1:1 · 본문 p.1–33 · 참고문헌 p.33–39 (195 편). Zone.Identifier = 다운로드 메타데이터 (내용 아님).
     우리 값은 our_dft_baseline.md ([D]) 에 있는 것만 쓴다 · W_ad 값은 [D] 에 없어 싣지 않는다 (위치만 적음). -->

# Boundary Interphases in Solid-State Batteries: From Structural Defects to Design Elements — Wang et al. (*Adv. Energy Mater.* **2026**, e71878)

> slug `wang2026_boundary_interphases_ssb_review` · DOI `10.1002/aenm.71878` · type `review (자체 계산 · 자체 실험 0 · 인용 사례 정리 + 정량 기술자 표 3 개)` · PDF `litdb/inbox/batch_20261206/8. Boundary Interphases in Solid‐State Batteries From Structural Defects to Design Elements.pdf` (39 pp = 1–39 of 39 · SI 없음) · digested `2026-12-06` · status ✅ (메인 세션 대조 전) · 태그 **[외부]**
> elements: Li, O, S, P, Cl, Br, F, La, Zr, Ta, Y, Ga, Al, Nb, Ti, In, Se, Si, Ni, Co, Mn, Mg, Na
> methods: —  (해당 없음 — 리뷰다. 자체 계산 · 측정은 0 이다. 인용한 연구의 기법은 DFT (γ-surface · 제1원리 GB 에너지 · 결함 상태) · MD · phase-field 역모델 · J-integral 파괴역학 · mesoscale 시뮬 · HAADF-STEM · STEM-EELS · KPFM · PF-TUNA · EIS · EBSD · 4D-STEM · XPS · Raman · ⁷Li NMR/MRI · 나노압입 · disk compact tension)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-06 · 메인 세션 대조 2026-12-06 — 로컬 PDF 글 숫자 (인쇄 표지 줄) 40/44 · 나머지 넷 = 그림 글자 (`Fig. 4c` 20.2 · 19.1 · 13.9 % · `Fig. 4d` Σ5 {310} — 크롭으로 확인) · 뜻 (해석) 대조는 안 했다 (기계 숫자 대조 + 그림 크롭 표본만)

> **저자**: Yuhao Wang (1) · Yang Shao-Horn\* (2, 3) · Ju Li\* (3, 4) · Weiran Zhang\* (1) — 소속은 다음과 같다. 1 = School of Electrical and Electronic Engineering, Nanyang Technological University, Singapore · 2 = Department of Mechanical Engineering, MIT · 3 = Department of Materials Science and Engineering, MIT · 4 = Department of Nuclear Science and Engineering, MIT. 교신 저자는 셋이다 (shaohorn@mit.edu · liju@mit.edu · weiran.zhang@ntu.edu.sg · p.1).
> 접수 2026-08-04 · 수정 2026-10-23 · 수락 2026-11-17 · *Advanced Energy Materials* 2026; 0:e71878 · REVIEW · 키워드: electro-mechanical \| grain boundary interphase \| grain boundary \| solid-state batteries (p.1).
> © 2026 Wiley-VCH GmbH · "All rights reserved, including rights for text and data mining and training of artificial intelligence technologies or similar technologies." (p.1) — OA 아님. 그림 재사용은 원 출판사 허락 대상이다.
> 기여 (p.33): Y. Wang = investigation · original draft / Shao-Horn = original draft · review & editing / J. Li = original draft · investigation · review & editing / W. Zhang = review & editing · original draft · conceptualization · funding acquisition · supervision · investigation. 사사: W. Z. Nanyang Assistant Professorship Start-up Grant. 이해충돌 없음. 자료는 "available from the corresponding author upon reasonable request".
> Jeff Sakamoto 는 저자가 아니다. 참고문헌 [95] (Sharafi … J. Sakamoto, *J. Mater. Chem. A* 5, 21491 (2017)) 의 공저자로만 나온다.
> 자기 인용 후보 (이름만 일치 · 동일인 여부 [미확인]): [59] W. Zhang et al. *Nat. Mater.* 24, 414 (2025) · [74] Y. Liu, W. Zhang, … *Nat. Nanotechnol.* 21, 1288 (2026) · [178] W. Zhang et al. *Nat. Energy* 9, 386 (2024) · [35] V. Raj, Y. Wang, … · [84] Y. Wang et al. · [60] Y. Wang et al. · [15] [16] [27] [40] [153] (J. Li). 리뷰의 '대표 기능성 BI' 사례 중 둘 ([59] DPF-LPSCl · [74] LYO garnet) 이 여기에 든다.
> 🎤 관련 발표: [미확인] — 이번 실행은 talks 인입 대기열을 볼 수 없다. 메인 세션이 `grep -l "논문 에이전트 인입 대기열" litdb/talks/*.md` 로 확인한다.
> **표지 약속**: [인쇄] = 본문 · 표 · 캡션 · 그림 안 글자로 인쇄된 값 · [판독] = 그림에서 눈금으로 읽은 값 (오차를 같이 적음) · [카드 산술] = 내가 계산한 값 (식을 같이 적음) · [미확인] = 원문에 없음 · ‡ = 쪽 그림으로 봄 (크롭 아님 · 저해상도). 숫자는 모두 **인용 연구의 소환값**이다 — 이 리뷰가 잰 것은 하나도 없다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1. 분류** — 고체전지의 경계 · 상간 (결정립계 · 이종 계면 · SEI · CEI) 을 어떻게 나누나 | ① **정의**: BI 는 서로 구별되는 영역 (결정립 · 입자 · 처음엔 따로 있던 고체 부품) 사이 경계에 붙은 **유한 폭 상간**이다. 구조 · 조성 · 수송 · 전기화학 · 기계 성질이 이웃 영역과 다르다. ② **기원 축**: GBI (결정립 충돌 · 결정학적 불연속) / PBI (처음엔 따로 있던 입자가 혼합 · 압축 · 소결 · 사이클 중에 맞닿아 생김). ③ **상태 축**: reaction-product BI · metal BI · void BI 이며, 기원과 무관하게 GBI 에도 PBI 에도 생긴다. 균열 = void/vapor BI · Li 덴드라이트 = metal BI · 부반응 산물 = reaction-product BI. ④ **역할 축**: detrimental ↔ functional. ⑤ **위치 축** (`Table 1`): GBI in cathode / anode / SE · PBI CAM\|SE · PBI anode\|SE — 5 종 × 2 역할. ⑥ **기존 개념과의 관계**: GB core · space-charge layer · 전극\|전해질 상간을 "encompasses, but is not synonymous with". SEI · CEI 는 전극과 SE 사이에 생기면 **PBI 틀에 든다**. complexion (두께가 열역학적으로 자기제한되는 막) 보다 넓은 개념이다. ⑦ **PBI → GBI 전환 기준**: 원래 입자 표면이 사라지고 분해 가능한 misorientation · 경계면 · 전위 배열 · 재구성 영역이 생기면 GBI 다. neck 성장만으로는 전환이 아니다. 같은 방위로 합쳐지면 PBI 는 GBI 가 되지 않고 사라진다. 판별 수단은 국소 영상 + 방위 · 회절 맵이다. ⑧ **무음극 셀**: 처음의 집전체\|SE 접촉이 PBI 다. 첫 충전 때 집전체\|Li · Li\|SE PBI 가 새로 생긴다. ⑨ '얼마나 두꺼우면 BI 인가' 의 **수치 임계 · 최소 성질 대비**는 **원문에 없음**. | ① p.2 [인쇄] · ② p.2 · p.5 · ③ p.1 · p.2 · ④ p.2 · p.24 · ⑤ `Table 1` p.4 · ⑥ p.2 · p.5 · ⑦ p.7 · ⑧ p.26–28 · `Fig. 1` (본 그림) · `Fig. 2a,e` (본 그림) |
| **Q2. 검증 기준** — 무엇을 재야 'BI' 이고 'functional' 인가 | ① **정량 기술자 세 묶음**. 구조 · 결함 = boundary excess energy · interphase width · excess free volume · defect energetics · segregation · space-charge potential / 수송 = 기하 정규화 cross-boundary σ · BI/grain σ 비 · Ea (전자 쪽은 steady-state σₑ · 국소 BI/grain 전류 대비 · 전자 Ea) / 기계 = BI/grain 탄성률 비 · BI fracture energy (J m⁻²) · 입계 파괴 비율 · 균열 편향각 · 파단 변형 · 에너지 흡수 (J m⁻³) · K₁c (MPa m^1/2). **단위를 섞지 말라**고 명시한다. ② **해석 규칙**: EIS 원호 크기만으로 BI 고유 전도도를 추론하지 않는다 · 정전위 · 밴드갭 변화는 전자 흐름을 직접 재지 않는다 · PF-TUNA 국소 전류는 절대 BI 전도도가 아니다 · 등가회로는 실제 미세구조로 제약한다 (C 가 bulk ~10⁻¹¹ F · BI ~10⁻⁸ F 로 갈림). ③ **BI 고유 효과 판정**: 편석 · 경계상이 벌크 개질과 따로 효과를 낸다는 **boundary-resolved 증거**가 필요하다 (입경 의존 분석 + 기하 정규화 GB 전도도, 또는 공간 분해 수송). ④ **증거 수준** (`Table 3`): Direct/single-boundary · Direct/local · Local/spatially resolved · Indirect/ensemble-derived · Sample-level · Cell-scale · Multiscale. ⑤ **인공물**: 빔 조사 · 진공 · FIB 가 O 손실 · Li 재분포 · 비정질화를 일으킨다 → 저선량 · 극저온 · 불활성 이송. 앙상블 측정은 소수의 활성 BI 를 가린다. ⑥ **functional 판정**: 조성 · 형성 경로가 아니라 "그 자리에 필요한 기능에 대한 효과" 로 정한다 — separator 는 빠른 이온 + 전자 누설 · 파괴 억제 / 양극은 이온 접근 · 기계 접촉 유지 + 부반응 제한 · 변형 수용 / 음극은 flux 균일 · 접촉 유지 · void · filament 억제. ⑦ `Table 2` 값은 "representative benchmarks rather than universal properties". ⑧ functional 을 가르는 **정량 문턱** (예: Γ 비가 얼마 이상이면 기능성) 은 **원문에 없음**. | ① p.10 · ② p.10 · p.24 · ③ p.28 · ④ `Table 3` p.23 · ⑤ p.21 · p.24 · ⑥ p.24 · ⑦ p.12 [인쇄] |
| **Q3. '구조 결함 → 설계 요소' 주장의 근거** — 계산 · 실험 구분 | **리뷰 자체의 새 계산 · 실험은 0 이고, 문헌 선정 방법도 적혀 있지 않다.** 설계 요소로 바꿀 수 있다는 근거는 거의 다 **실험 사례**다. LiGaO₂ 편석 [55] · 비정질 ZrO₂ BI (K₁c 1.15 → 1.27) [35] · La-Y-O BI (CCD 0.74 → 2.76 · σ 0.77 → 0.98 mS cm⁻¹) [74] · LiAlO₂-LLCZN (σₑ 3.59 → 1.01 × 10⁻⁸ · CCD 0.40 → 0.75) [109] · PEGDME-LPSCl (σₑ 26× ↓) [105] · DPF-LPSCl (CE 99.7 % · CCD > 3.4) [59] · LPSCF-LiF (85 %/350 cyc) [179] · Li₃BO₃-LLZTO [175] · UHS 할로겐 편석 [29] · Ag⁺-LLZO [34] · Li-Na [119] · LiMgLa [165] · LiMg(110) [162] · PEO-Ag [168]. **계산 근거**는 주로 '결함' 쪽 특성화와 기전 그림이다. GB 에너지 [44, 70, 71] · Σ3/Σ5 Ea [44] · MD 비정질화 응력–변형 [56] · MD 공동 분율–Li 편석 [56] · GB 국소 탄성 ~50 % ↓ [54] · Σ5(120) V_Li 상대 형성에너지 −1.06 eV [73] · LLZO GB 결함 상태 [105, 106] · phase-field 역모델 [88] · J-integral [129] · mesoscale [133, 134] · 증착 시뮬 [168 · "simulated rather than experimental"]. 계산이 '설계' 쪽을 직접 받친 경우는 MD 비정질 GB (파단 변형 ~15 %) [56] 하나다. **BI 효과와 벌크 효과를 갈라 낸 사례는 리뷰가 명시하지 않는다** — 대표 사례 DPF 에서 리뷰 스스로 "the individual contribution of each region remains unresolved" 라고 쓴다. | 사례 수치 p.2 · p.10 · p.15 · p.17 · p.26 · p.28–31 · `Table 4` [인쇄] · 판정은 §6 · §10 |
| **Q4. 계산 사례의 모델 크기 · 방법 · 한계** | **모델 크기 (원자 수 · 셀 치수) · 범함수 · 포텐셜 · k-mesh · ecut 는 인용 계산 어느 것에도 적혀 있지 않다 → 원문에 없음.** 방법 이름만 나온다: "DFT calculations based on the γ-surface approach and MD simulations using simulated annealing" (Fe-Si Σ9 · **비전지**) · "First-principles calculations" (GB 에너지 · LLZO 과잉 전자 국재) · "Molecular dynamics simulations" (LLZO Li 편석 · You et al.) · "atomistic simulations" (탄성 연화) · "phase-field inverse modeling" · "Fracture-mechanics analysis" (J-integral) · "mesoscale simulations" · "Time-dependent simulations". **그림에서 읽은 크기 단서**: `Fig. 2b` Σ5(120) LLZO 모델 — 거리 눈금 x = 0 · 7.5 Å · 15 Å [인쇄], GB 상자 폭 ≈ 15 Å · 모델 법선 방향 폭 ≈ 45 Å [판독 ±4 Å]. `Fig. 6b` 탄성상수가 셀 분율 z ≈ 0 · 0.5 · 1.0 에서 떨어진다 → 주기 쌍결정 (GB 2 개) 으로 보인다 ‡. `Fig. 4d` Arrhenius 범위 1000/T = 1.0–3.5 K⁻¹ (≈ 1000–286 K) [판독]. `Fig. 4e` MD 인장 0–20 % 변형 · 응력 GPa 단위. `Fig. 4f` phase-field 변수 격자 = 입사각 10–90° × 에너지 비 1–7. **리뷰가 밝힌 한계**: `Fig. 3a–c` · `Fig. 6a` 는 비전지 계 · CaF₂–BaF₂ · LiI–Al₂O₃ 는 "do not involve BIs" · `Table 2` 는 조성 · 경계 구조 · 온도 · 방법 특정값이다 · 원자 분해 측정은 소수 경계만 표본으로 삼는다 · 원자 단위 기술자를 mesoscale · 연속체로 넘기는 일이 남은 과제다. | p.7 · p.9 · p.10 · p.12 · p.15 · p.16 · p.19 · p.20 · p.24 · p.26 · p.28 [인쇄] · `Fig. 2b` (본 그림 · 판독) · `Fig. 4d–f` (본 그림) · `Fig. 6b` ‡ |
| **Q5. 우리 W_ad · SEI · CEI · GB 계산을 이 분류 어디에 놓나** | 리뷰에는 W_ad · work of separation 이 **한 번도 나오지 않는다** ('adhesion' 은 p.23 측정 가능 성질 목록 · p.25 코팅 요건에서 정성적으로만). 배치는 원문 정의로 판단한다 (§7b). ① **W_ad (평평한 slab 계면)** → PBI (anode\|SE · 무음극 초기 CC\|SE) 의 "제작이 정한 첫 상태" (p.7). 기계 기술자 'BI fracture energy (J m⁻²)' 의 **무두께 · 무소성 이상 하한**에 해당한다. 리뷰의 Γ_GB/Γ_grain (0.20–0.33) 은 phase-field 역산 유효값이므로 같은 J m⁻² 라도 다른 양이다. ② **SEI (환원 쪽 grand-potential)** → reaction-product PBI · anode\|SE (`Table 1` 5 행). 리뷰가 기능성 PBI 의 조건으로 꼽는 "thermodynamic reaction driving forces combined with kinetic self-limitation" 중 **열역학 반쪽만** 준다. ③ **CEI (산화 onset)** → reaction-product PBI · CAM\|SE (`Table 1` 4 행: "Chemical-potential mismatch and SE instability drive interdiffusion and oxidative decomposition"). ④ **GB** → GBI in SE (`Table 1` 3 행). 기술자는 boundary excess energy · ΔEa · V_Li 편석 · 국소 탄성 · gap 내 상태. ⚠ 압착 sulfide 입자 접촉은 리뷰 기준 (p.7) 으로 **GBI 가 아니라 PBI** 다. ⑤ 우리 bulk Ea · D · C_ij · gap → 모든 'BI-to-grain-interior' 비의 **분모 (grain interior)**. | p.2 · p.4 · p.7 · p.10 · p.23 · p.25 · p.26–28 [인쇄] · 우리 값은 [D] (§7) |

---

## 1. 한 줄 요약

고체전지 안의 모든 내부 경계 (결정립계 · 입자 접촉 · 전극\|SE 계면 · SEI · CEI) 를 **'유한 폭으로 진화하는 경계 상간 (BI)'** 하나로 묶자는 개념 리뷰다. 분류 틀은 기원 (GBI/PBI) × 상태 (반응물 · 금속 · 공극) × 역할 (해로운/기능성) × 위치다. 여기에 정량 기술자 표 (`Table 2`) · 분석법–증거 수준 표 (`Table 3`) · 설계 사례의 시험 조건 표 (`Table 4`) 를 붙여, 해로운 BI 를 기능성 BI 로 바꾸는 것이 설계 원리라고 주장한다. 근거는 거의 다 **인용한 실험 사례 (특히 garnet LLZO)** 이고, 계산은 결함 특성화 (GB 에너지 · Ea · 연화 · 결함 상태) 에 머문다. 인용 계산의 모델 크기 · 방법은 하나도 적혀 있지 않다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 (주요 사례) | 연구유형 |
|---|---|---|---|---|
| Y. Wang · Y. Shao-Horn · J. Li · W. Zhang (NTU · MIT) | *Adv. Energy Mater.* 2026, e71878 (39 pp) | 10.1002/aenm.71878 | LLZO 계 (Ta · Al · Nb · Y · Ga 도핑) · LLTO · LATP · LSTZ · Li₆PS₅Cl (LPSCl) · Li₁₀GeP₂S₁₂ · β-Li₃PS₄ · Li₃OCl · Li₂OHCl · Li₃InCl₆ · NCM · NCA · Si · Se · S · LiMg · LiMgLa | review (자체 계산 · 실험 0) |

**동기** (p.1–2): 고체전해질의 이온전도도가 액체에 다가섰는데도 SSB 는 여전히 높은 적층압이 필요하고, Li 침투 · 단락 · 기계 신뢰성 · 제조 · 대형화가 막혀 있다. 저자는 이를 "solid materials contain a hierarchy of structural heterogeneities" 와, 액체 전지처럼 바깥 계면 하나가 아니라 **벌크 전체에 퍼진 내부 계면**에서 원인을 찾는다 (p.2).

**질문**: 내부 경계를 정적인 기하 불연속이 아닌 동역학으로 진화하는 상간으로 보면, (a) 형성 · 이질성 (§2) · (b) 수송 · 기계 기능 (§3) · (c) 열화 · 파괴 경로 (§4) · (d) 분석법 (§5) · (e) 설계 전략 (§6) 을 하나의 틀로 설명할 수 있는가 — 이 질문으로 리뷰가 짜여 있다 (p.5).

**구성** (쪽): 1 Introduction (p.1–5 · `Fig. 1` · `Table 1`) → 2 Formation and Physicochemical Characteristics (p.5–12 · `Fig. 2`–`Fig. 4` · `Table 2`) → 3 Functional Properties (p.12–17 · `Fig. 5` · `Fig. 6`) → 4 BI-Mediated Degradation (p.17–21 · `Fig. 7`) → 5 Advanced Characterization (p.21–24 · `Fig. 8` · `Table 3`) → 6 Design Strategies (p.24–31 · `Fig. 9`–`Fig. 11` · `Table 4`) → 7 Outlook (p.31–33) → 참고문헌 195 편 (p.33–39).

---

## 3. 핵심 수치 총정리 ★

> 모두 **인용 연구의 소환값**이다. 물질 · 조건 · 방법이 행마다 다르므로 행끼리 비교하지 않는다. 우리 값 ([D]) 은 여기 섞지 않는다 (§7).

### 3a. 구조 · 결함 · 정전기 기술자

| 기술자 | 값 | 물질 · 조건 | 출처 | 표지 · 위치 |
|---|---|---|---|---|
| GB 형성에너지 (서술 범위) | "several tenths to approximately 1 J m⁻²" · 표면에너지보다 "substantially lower" | Li₃OCl · Li₂OHCl · Li₃PS₄ · Li₃InCl₆ · LLTO · 제1원리 | [44, 45, 70] | [인쇄 p.5] · 표면에너지 값은 [미확인] |
| Σ3 · Σ5 GB 형성에너지 | **0.25–0.63 J m⁻²** | Li₃OCl · Li₂OHCl · β-Li₃PS₄ · Li₃InCl₆ 묶음 ("Pooled range … not a material-specific range") | [44] | [인쇄 p.10 · `Table 2` p.13] |
| LLTO 모델 GB 5 개 | **0.30–1.26 J m⁻²** | 계산 | [71] | [인쇄 p.10 · `Table 2`] |
| LLZO 저지수 GB | ≈ 0.60–0.63 J m⁻² | 계산 | [44, 70, 71] 중 어느 것인지 [미확인] | [인쇄 p.10] · `Table 2` 에 없음 |
| LATP 비정질 입계막 폭 | ≈ 5–20 nm | | [30] | [인쇄 p.9] |
| Al-LLZO BI 폭 (KPFM · 형상) | ≈ 30–40 nm | Li₆.₂₅Al₀.₂₅La₃Zr₂O₁₂ ([31] 제목) | [31] | [인쇄 p.9] |
| LLZO GB infusion 비정질 상간 | ≈ 5–10 nm | | [32] | [인쇄 p.9] |
| GBI/PBI 폭 (해로운 · 산화물 SE) | "Approximately 5–40 nm in representative oxide SEs" | | [28, 31, 44–46] | [인쇄 `Table 1` p.4] |
| 기능성 BI 폭 (LPSCl 예) | "approximately 20 nm in the LPSCl example" · p.32 "uniform ∼20 nm amorphous LixPyOzFi interphase" | DPF 처리 sulfide 입자 표면 (압축 후 PBI 망) | [59] | [인쇄 `Table 1` · p.32] |
| LLTO 경계 영역 폭 | **40 nm** — "not the reconstructed-core width" | Li 재분포 범위 | [28] | [인쇄 p.10 · p.21 · `Table 2`] |
| LLTO 정규화 Li-K EELS 세기 | grain interior **8.07 %** → 경계 중심 근처 "above 16 %" → ~40 nm 에 걸쳐 회복 | 경계 코어는 Li 고갈 · 인접 SCL 은 Li 부화 (3c interstitial) | [28] | [인쇄 p.10 · p.21 · p.28] · `Fig. 3h` 그림 글자 18.87 · 8.07 [인쇄 ‡] |
| LSTZ GB EELS 감소 | Sr ≈ 26 % · Ta ≈ 11 % · Zr ≈ 7 % | Li₀.₃₇₅Sr₀.₄₃₇₅Ta₀.₇₅Zr₀.₂₅O₃ ([86] 제목) | [86] | [인쇄 p.10] |
| Ta-LLZO 전기적 GB 폭 | **5.24 ± 3.81 nm** | "for the studied specimen" | [73] | [인쇄 p.10 · p.24 · `Table 2`] · `Fig. 4b` 그림 글자 "5.24 nm" (293 K 점) |
| Ta-LLZO 공간전하 전위 | ≈ **−0.15 V** · `Fig. 4b` 절댓값 \|φ(0)\| = 0.150 V (293 K) | | [73] | [인쇄 p.10 · `Table 2` · `Fig. 4b`] |
| Σ5(120) GB 의 V_Li 상대 형성에너지 | "as low as **−1.06 eV**" | 계산 | [73] | [인쇄 p.10] |
| 개별 BI 의 Li K-edge 신호 결손 | **14.8 % ± 4.66 %** · `Fig. 4c` 네 GB = 20.2 · 19.1 · 13.9 · 7.10 % | Ta-LLZO · 55–67 eV 적분 | [73] | [인쇄 p.10 · `Fig. 4c`] · 평균 대조는 §14 |
| MD LLZO 공동 분율 → GB 내 Li 수 | Li cavity fraction ≈ 0.47 → 0.62 일 때 Li 원자 ≈ 34 → 63 | You et al. MD | [56] | [인쇄 p.10] |
| Σ5(120) 모델 거리 눈금 | x = 0 · 7.5 Å · 15 Å | Ta-LLZO 모델 | [73] | [인쇄 `Fig. 2b` 그림 글자] · GB 상자 ≈ 15 Å · 모델 폭 ≈ 45 Å [판독 ±4 Å] |

### 3b. 이온 수송

| 기술자 | 값 | 조건 | 출처 | 표지 · 위치 |
|---|---|---|---|---|
| Ta-LLZO 기하 정규화 cross-boundary σ | **2.15 × 10⁻⁵ S cm⁻¹** | 20 °C | [73] | [인쇄 p.10] |
| Ta-LLZO grain-interior σ | **6.96 × 10⁻⁴ S cm⁻¹** | 20 °C | [73] | [인쇄 p.10] |
| BI/bulk σ 비 | "approximately one-thirtieth" (p.10) · **≈ 0.031** (`Table 2`) · `Fig. 4b` "30×" | | [73] | [인쇄] · [카드 산술] 2.15e-5 / 6.96e-4 = 0.0309 · 역수 32.4 |
| Ea grain / BI | **0.418 ± 0.003 / 0.433 ± 0.004 eV** · `Fig. 4b` 0.418(3) · 0.433(4) eV | 233–293 K | [73] | [인쇄 p.10 · `Table 2` · `Fig. 4b`] |
| ΔEa 0.015 eV 가 설명하는 σ 차 | "approximately 1.8-fold" (전지수 인자가 같다고 가정) | 293 K | 리뷰 산술 | [인쇄 p.10] · [카드 산술] exp(0.015 / (8.617e-5 × 293)) = exp(0.594) = **1.81** ✓ · 남는 인자 32.4 / 1.81 ≈ **17.9** |
| Li₃OCl Ea (bulk / Σ3 / Σ5) | **0.25 / 0.46 / 0.43 eV** · `Fig. 4d` 범례 Σ3 {112} · Σ5 {310} | 계산 모델 GB | [44] | [인쇄 p.10 · `Table 2` · `Fig. 4d`] |
| β-Li₃PS₄ Ea (bulk / Σ3 / Σ5) | **0.22 / 0.25 / 0.29 eV** · Σ3 {121} · Σ5 {210} | 계산 | [44] | [인쇄 `Fig. 4d` 범례] |
| Li₃InCl₆ Ea (bulk / Σ3 / Σ5) | **0.27 / 0.30 / 0.34 eV** · Σ3 {112} · Σ5 {310} | 계산 | [44] | [인쇄 `Fig. 4d` 범례] |
| sulfide · halide GB − bulk ΔEa | "only approximately **0.03–0.07 eV**" | β-Li₃PS₄ · Li₃InCl₆ 묶음 | [44] | [인쇄 p.10 · `Table 2`] · [카드 산술] 범례로 0.03 · 0.07 / 0.03 · 0.07 ✓ · Li₃OCl 은 0.21 · 0.18 |
| 자기조직 나노결정 sulfide σ | 최대 **13.2 mS cm⁻¹** · RT | 조성 [미확인] ([84] 제목 = glass ceramics) | [84] | [인쇄 p.12] |
| LiI · Li₂ZnI₄ – 나노다공 Al₂O₃ | σ 증가 "three to four orders of magnitude" | 모델계 ("do not involve BIs") | [93, 94] | [인쇄 p.12] |
| LLZTO + Li₃BO₃ | **3.25 × 10⁻⁴ → 5.47 × 10⁻⁴ S cm⁻¹** | 온도 [미확인] | [175] | [인쇄 p.28/30] · [카드 산술] ×1.68 |
| LYO garnet (La-Y-O GBI) | **0.77 × 10⁻³ → 0.98 × 10⁻³ S cm⁻¹** | 25 °C | [74] | [인쇄 p.30] · [카드 산술] ×1.27 |
| PEO → PEO-Ag 경사 SEI | i₀ **0.51 → 1.41 mA cm⁻²** · Li⁺ D **4.2 × 10⁻¹² → 13.1 × 10⁻¹² m² s⁻¹** | 고분자 전해질계 (`Fig. 10` 캡션 p.28) | [168] | [인쇄 p.26] · [카드 산술] ×2.76 · ×3.12 |

### 3c. 전자 수송

| 기술자 | 값 | 조건 | 출처 | 표지 · 위치 |
|---|---|---|---|---|
| Nb-LLZO 시편 전자전도도 | **7.2 × 10⁻⁸ → 1.3 × 10⁻⁶ S cm⁻¹** | Li 와 오래 접촉한 뒤 · PF-TUNA 로 BI 를 따라 전류가 우선 증가 (절대 BI 값으로는 환산 안 함) | [89] | [인쇄 p.10 · `Table 2`] · [카드 산술] ×18.1 |
| LLCZN → LiAlO₂-LLCZN σₑ | **3.59 × 10⁻⁸ → 1.01 × 10⁻⁸ S cm⁻¹** | 정전위 응답 · Li₇La₂.₇₅Ca₀.₂₅Zr₁.₇₅Nb₀.₂₅O₁₂ | [109] | [인쇄 p.15] · [카드 산술] 3.55× ↓ · `Fig. 5h` 삽입 1 V 정상전류 2.87 × 10⁻⁷ A · 8.88 × 10⁻⁸ A [인쇄 ‡ · 자릿수 확인 필요] |
| LPSCl + PEGDME (입자 경계 채움) | **5.79 × 10⁻⁸ → 2.2 × 10⁻⁹ S cm⁻¹** ("approximately 26-fold") | `Fig. 5i` 막대 57.9 · 13.8 · 5.0 · 2.2 (×10⁻⁹) = LPSCl · 2.5 %- · 5 %- · 10 %-LPSCl | [105] | [인쇄 p.15] · `Fig. 5i` [인쇄 ‡] · [카드 산술] 57.9 / 2.2 = 26.3 ✓ · % 기준 (wt/vol) [미확인] |
| LLZO GB 밴드갭 | 조사한 GB 의 약 절반이 ≈ **1–3 eV** 로 줄어듦 | 방법 [미확인] | [108] | [인쇄 p.19] |

### 3d. 기계

| 기술자 | 값 | 조건 | 출처 | 표지 · 위치 |
|---|---|---|---|---|
| MD LLZO 인장 — 결정질 GB | 변형 10 % 이전에 응력 급락 · 최대 ≈ 5.0 GPa at ≈ 7.8 % | MD | [56] | [인쇄 p.10] · `Fig. 4e` [판독 ±0.2 GPa · ±0.3 %] |
| MD LLZO 인장 — 비정질 GB | ≈ 15 % 변형까지 견딤 · "slightly lower peak stress" (≈ 4.5 GPa) | MD | [56] | [인쇄 p.10] · `Fig. 4e` [판독] |
| LLZTO 파괴에너지 비 | BI ≈ grain 의 1/3–1/5 · **Γ_GB/Γ_grain ≈ 0.20–0.33** | 균열 경로 통계 + phase-field 역모델 | [88] | [인쇄 p.12 · `Table 2`] |
| Li 증착 유도 파괴 | 입내 파괴 ≈ **20 % ± 1 %** · 입계 균열의 ≈ 75 % 가 편향각 > 40° | | [88] | [인쇄 p.12] |
| 2 축 압축 하 균열 | ≈ **330 MPa** 에서 균열 방위가 수평 ± 10° 안으로 갇힘 · 고립 Li 는 BI 교차점 · 기공에 생김 | | [90] | [인쇄 p.12 · p.19–20] |
| GB 국소 탄성률 | 벌크 대비 "nearly 50 %" 감소 · `Fig. 6b` "50% reduction at GB" | atomistic · 물질은 리뷰에 [미확인] | [54] | [인쇄 p.16 · `Fig. 6b` ‡] · 벌크 ≈ 40 GPa · GB ≈ 20 GPa [판독 ‡ ±3 GPa] |
| Li-Zn/Li₃N/CNTs 복합박 | 에너지 흡수 **1.3 × 10⁶ J m⁻³** · 순수 Li 의 ≈ 12 배 | 인장 응력–변형 곡선 아래 면적 (파단까지) | [118] | [인쇄 p.17] · [카드 산술] 순수 Li ≈ 1.3e6 / 12 ≈ 1.1 × 10⁵ J m⁻³ (원문에 인쇄 안 됨) |
| LLZTO → ZrO₂-LLZTO K₁c | ≈ **1.15 → 1.27 MPa m^1/2** | disk compact tension | [35] (+[56] 같이 인용) | [인쇄 p.30] · [카드 산술] +10.4 % |
| LYO garnet 압입 파괴인성 | ∼ **4.3 MPa m^1/2** | nanoindentation (baseline 값 [미확인]) | [74] | [인쇄 p.30] |
| Ag⁺-LLZO 균열 개시 하중 | F_Ag 300 °C = 27 ± 3.1 mN · F_uncoated = 5.7 ± 1.5 mN | cube-corner 압입 (in situ SEM) | [34] | [인쇄 ‡ `Fig. 6c` · 자릿수 확인 필요] |
| 균열 편향 전후 최대 응력 | 0.45 GPa → 0.337 GPa | phase-field | [88] | [인쇄 `Fig. 4f` 그림 글자] · [카드 산술] 25 % ↓ |
| 합금 음극 부피 변화 | "exceeding 100%–300%" | | [39, 142–144] | [인쇄 p.20] |

### 3e. 설계 사례의 전기화학 (`Table 4` + 본문 · 조건까지)

| 사례 | 셀 | 결과 | T | 적층압 | 프로토콜 | 출처 · 위치 |
|---|---|---|---|---|---|---|
| LiAlO₂ GB (LLCZN) | Li\|LLCZN\|Li ; Li\|LLCZN@LAO\|Li | CCD **0.40 / 0.75 mA cm⁻²** | RT | **Not reported** | 계단 ≈ 0.05 mA cm⁻² · 반주기 0.5 h | [109] · `Table 4` · p.15 [인쇄] |
| La-Y-O GBI | Li\|LLZTO\|Li ; Li\|LLYZTO-1.0 wt.% YSZ\|Li | CCD **0.74 / 2.76 mA cm⁻²** | 30 °C | 1 MPa | ≈ 0.1 mA cm⁻² · 반주기 0.5 h | [74] · `Table 4` · p.30 |
| DPF (LiF-LixPyOzFi BI) | Li(1% Mg)\|DPF-LPSCl\|Li(1% Mg) | CCD **> 3.4 mA cm⁻²** · Li plating/stripping CE ≈ 99.7 % (1000 cyc) vs 처리 안 한 LPSCl ≈ 97 % · 곧 단락 | RT | 2.5 MPa | 0.1 mA cm⁻² 증분 · 1 h 증착 + 1 h 박리 | [59] · `Table 4` · p.30 · `Fig. 11e` CE = 99.7 % [인쇄 ‡] |
| DPF 풀셀 | NCA\|DPF-LPSCl\|Li(1% Mg) | **7.1 mAh cm⁻²** · ≈ 600 cyc (`Table 4`: > 600) · CE > 99.9 % · cyc 350 에서 ≈ 70 % 유지 | 30 °C | 2.5 MPa | 0.1 C · 2.7–4.2 V | [59] · `Table 4` · p.30 · `Fig. 11e` "Initial CE, 83%" [인쇄 ‡] |
| LPSCF-LiF (Li₅.₄PS₄.₄Cl₁.₄F₀.₂-0.2LiF) | Ni83\|LPSCF-LiF\|Li 파우치 | **3.0 mAh cm⁻²** · **350 cyc 후 85 %** · formation 뒤 20 MPa 를 잠시 다시 가해 접촉을 회복 | 60 °C | 2.5 MPa | 0.2 C 3 회 → 1 C | [179] · `Table 4` · p.30–31 · `Fig. 11f` 85 % [인쇄 ‡] |
| LPSCF-LiF 고로딩 | Ni83\|LPSCF-LiF\|Li 파우치 | **409 Wh kg⁻¹** · 5.4 mAh cm⁻² · 질량 = SE + Li 금속 + 양극 재료 ("rather than the complete packaged pouch-cell mass") | 60 °C | 2.5 MPa | 0.2 C · 2.8–4.6 V | [179] · `Table 4` · p.31 |
| (110) LiMg | Li₃InCl₆ 계 전고체 셀 | CCD **2.5 mA cm⁻²** | [미확인] | [미확인] | [미확인] | [162] · p.26 |
| LiMg → LiMgLa | LLZTO 계 | CCD/용량 **1.2 / 0.6 → 2.2 / 1.1 mA cm⁻² / mAh cm⁻²** | [미확인] | [미확인] | [카드 산술] 0.6 / 1.2 = 1.1 / 2.2 = 0.5 h → 반주기 0.5 h 로 보임 | [165] · p.26 |
| SC-83 + LiNbO₃ | LPSCl 계 · Li₄Ti₅O₁₂ 음극 | **200 cyc 후 93.3 %** · CE 99.9 % ± 0.1 % | 45 °C | [미확인] | C/5 | [155] · p.25 · `Fig. 9c` [인쇄 ‡] |
| 다결정 vs 단결정 NCM811 (LPSCl 침투) | Li-Ag 음극 | 다결정이 율속 용량 ↑ · 방전 용량 ↑ · GITT 분극 ↓ | 55 °C | [미확인] | | [156] · p.26 · `Fig. 9e–g` ‡ |
| Si/LPSCl 복합 음극 | In/InLi\|LPSCl\|Si/LPSCl | **100 cyc 후 ≈ 21.6 %** | [미확인] | [미확인] | 0.1 C | [43] · p.21 · `Fig. 7l` [인쇄 ‡] |
| 불소화 할로겐화물 · sulfide (음이온 교환) | Li-rich 산화물 양극 | 5.0 V 까지 안정 사이클 | | | | [180] · p.31 |
| LPSCl · LGPS 전기화학 창 | — | "**∼1.1 to 2.2 V**" | | | 방법 [미확인] | [79] · p.7 |
| 양성자 세라믹 셀 산 처리 | — | 350 °C 까지 효율 운전 | | | | [194] · p.32 |

### 3f. 기타 사례 수치

| 항목 | 값 | 출처 · 위치 |
|---|---|---|
| UHS 혼합 조건 (S · Se/LPSCl/C) | 2000 rpm · 5 h | [29] · `Fig. 2` · `Fig. 11` 캡션 p.6 · p.30 [인쇄] |
| LLYZTO 조성 | Li₆.₇₂La₃.₀₀Y₀.₂₂Zr₁.₂₈Ta₀.₅₀O₁₂ + 1.0 wt.% YSZ | [74] · `Fig. 2` 캡션 p.6 [인쇄] · [카드 산술] 전하 6.72 + 9 + 0.66 + 5.12 + 2.5 = 24.0 = O₁₂ ✓ |
| LYO garnet 박막 | **150 µm 두께 · 5.29 cm²** 소결막 → Li\|LiCoO₂ 파우치 | [74] · p.30 · [카드 산술] 부피 = 0.015 cm × 5.29 cm² = 0.079 cm³ |
| EIS 커패시턴스 (Ta-LLZO · 3 R-Q) | bulk ~10⁻¹¹ F · BI ~10⁻⁸ F | [73] · p.24 |
| Ni-rich 양극 용량 손실 분해 (Ni 80 · 85 · 90 · 95 mol%) | 표면 반응 66.9 · 45.9 · 39.3 · 31.9 % / isolation 20.5 · 36.6 · 40.2 · 40.6 % / detachment 12.6 · 17.5 · 20.5 · 27.5 % | [76] · `Fig. 7i` [인쇄 ‡] · [카드 산술] 행마다 합 100.0 ✓ · 총 손실 막대 ≈ 15 · 25 · 31 · 38 % [판독 ‡ ±2] |
| carbon-free Si 음극 | micro-Si 99.9 wt.% · 전해질 없음 | [47] · p.28 |
| LiMg 열분석 | 2 °C/min · T_s = 215.5 °C · T_l = 207.6 °C · ΔT = 7.9 °C | [162] · `Fig. 10a` [인쇄 ‡] · [카드 산술] 215.5 − 207.6 = 7.9 ✓ |
| ⁷Li MRI 시험 전류 | 0.1 mA cm⁻² | [131] · `Fig. 7f` [인쇄 ‡] |

---

## 4. 재료 & 방법 — 리뷰의 방법 · 인용 사례의 조건 ★

### 4a. 리뷰 자체

- **문헌 검색 · 선정 기준 · 기간 · 자료 추출 방법**: 원문에 없음. 체계적 리뷰 (PRISMA 등) 가 아니다. 사례를 서술로 골랐다.
- **참고문헌**: 195 편. 가장 오래된 것은 [93] Liang 1973 (*J. Electrochem. Soc.* 120, 1289) 이다. 2026 년 문헌이 약 38 편이다 ([카드 산술] 참고문헌 쪽을 세어 봄 · ±2).
- **새 자료 · 계산 · 재분석**: 없다. `Table 2` 는 인용값 모음이고 `Table 4` 는 인용 시험 조건 모음이다. 본문 산술은 한 곳뿐이다 (p.10 · ΔEa 0.015 eV → 1.8 배).
- **그림**: 11 개 그림이 모두 인용 그림의 재수록이다 ("Reproduced with permission" · "under the CC BY licence"). `Fig. 1` · `Fig. 2a,e` · `Fig. 9a` · `Fig. 11a` 의 도식만 저자 작성으로 보인다 (출처 표기 없음).

### 4b. 인용 사례의 재료 · 공정 · 측정 조건 (원문이 적은 것만)

| 사례 | 재료 · 조성 | 공정 | 측정 조건 | 출처 · 위치 |
|---|---|---|---|---|
| LLYZTO La-Y-O GBI | Li₆.₇₂La₃.₀₀Y₀.₂₂Zr₁.₂₈Ta₀.₅₀O₁₂ + 1.0 wt.% YSZ | 소성 (annealing) → GB 에 Y 편석 · La · O 재분포 → 나노 La-Y-O 상간 | in situ heating TEM (pristine / annealed · 눈금 100 nm) · CCD 30 °C · 1 MPa · 0.1 mA cm⁻² · 반주기 0.5 h · σ 25 °C · 압입 K₁c | [74] · p.6 · p.30 · `Table 4` |
| S/LPSCl/C · Se/LPSCl/C · Se/LPSBr/C | 황 또는 셀레늄 + 탄소 + 아지로다이트 | **2000 rpm · 5 h** 초고속 혼합 (국소 가열 · 전단이 편석을 일으킨다고 "proposed") | HAADF · EDS 맵 · 선분석 · EELS · HRTEM · FFT · 회절 · 분광 | [29] · p.6–9 · p.30–31 |
| Ta-LLZO | 조성 [미확인] | [미확인] | KPFM (CPD · 전기장) · 233–293 K Arrhenius EIS (3 R-Q · 기하 정규화) · Li K-edge EELS (55–67 eV 적분) | [73] · p.10 · p.11 · p.24 |
| LiAlO₂-LLCZN | Li₇La₂.₇₅Ca₀.₂₅Zr₁.₇₅Nb₀.₂₅O₁₂ | LiAlO₂ GB 개질 | 정전위 (1 V 삽입) · 정상전류 대 전압 · CCD RT · 0.05 mA cm⁻² · 1 h 계단 (0.5 + 0.5 h) · 적층압 미보고 | [109] · p.15 · `Table 4` |
| PEGDME-LPSCl | LPSCl + PEGDME 0 / 2.5 / 5 / 10 % (기준 [미확인]) | 입자 경계 채움 | 전자전도도 | [105] · p.15 · `Fig. 5i` ‡ |
| DPF-LPSCl | LPSCl + 환원성 친전자체 diphosphoryl fluoride | 실온 접촉 → 입자 표면에서 전기화학 환원 → LiF-LixPyOzFi (≈ 20 nm · 비정질) → 압축하면 PBI 망 | CCD RT · 2.5 MPa · 0.1 mA cm⁻² · 1 h/1 h · Li(1% Mg) 전극 · 풀셀 NCA 7.1 mAh cm⁻² · 0.1 C · 30 °C · 2.7–4.2 V | [59] · p.3 · p.30 · p.32 · `Table 4` |
| LPSCF-LiF | Li₅.₄PS₄.₄Cl₁.₄F₀.₂-0.2LiF (core–shell) | bulk-to-interface 불소화 · F 자발 확산 | Ni83 파우치 · 60 °C · 2.5 MPa (formation 뒤 20 MPa 를 잠시) · 3.0 / 5.4 mAh cm⁻² | [179] · p.30–31 · `Table 4` |
| ZrO₂-LLZTO | LLZTO + ZrO₂ (함량은 본문 [미확인] · `Fig. 11d` 범례 '4 wt% ZrO₂-LLZTO' 로 보임 ‡) | 소결 (온도 [미확인]) | disk compact tension K₁c | [35] · p.30 |
| LLZTO/Li₃BO₃ | Li₃BO₃ 저융점 보조제 | 소결 중 젖음 → 붕산염 입계상 | σ · 소결 온도 · 밀도 ([176, 177]) | [175] · p.28–30 |
| (110) LiMg | LiMg 합금 | 용융 소둔 + 제어 냉각 (`Fig. 10a` 4 단계 · 0–15 h ‡) | XRD 5 영역 · EBSD · Li₃InCl₆ 셀 CCD | [162] · p.26 · p.27 |
| LiMgLa | Li + Mg-La 접종제 | 용융 Li 에 첨가 → 결정립 미세화 | CCD/용량 | [165] · p.26 |
| PC-85 vs SC-83 NCM | 다결정 / 준단결정 NCM · LiNbO₃ 코팅 | — | LPSCl 계 · Li₄Ti₅O₁₂ 음극 · C/5 · 45 °C · 단면 STEM | [155] · p.25 |
| NCM811 침투 | 다결정 / 단결정 NCM811 + LPSCl 침투 | 침투 공정 | Li-Ag 음극 · 55 °C · 율속 · GITT | [156] · p.25–26 |
| Si/LPSCl | Si + LPSCl (3D 접촉) · 2D 접촉 · PPC PBI | — | In/InLi 대극 · 0.1 C · 100 cyc · 단면 SEM | [43] · p.21 · p.28 |
| PEO / PEO-K / PEO-Ag | 고분자 전해질 · LiAg-LiF/Li₃N 경사 SEI | in situ 형성 | Tafel · i₀ · D · LSV · 시간 의존 시뮬 | [168] · p.26 · p.28 |

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 서론 · 정의 · 분류 (p.1–5 · `Fig. 1` · `Table 1`)

- **정의** (p.2): "For the purposes of this review, a BI is defined as a finite-width interphase spatially associated with a boundary between identifiable adjoining material domains, including grains, particles, or initially discrete solid components, and exhibiting structural, compositional, transport, electrochemical, mechanical, or other physicochemical properties distinct from those of the adjoining domains."
- **동역학 지배** (p.2): 두께 · 조성 · 물리 상태는 평형 열역학뿐 아니라 "synthesis, processing history, mechanical loading, electrochemical conditions, and time" 에 달렸다 [33–37].
- **두 분류축의 관계** (p.2): "These evolution-based descriptions complement the origin-based classification of GBIs and PBIs." 이온 차단 · 전자 누설 · Li filament · 응력 집중 · 파괴는 독립된 열화 모드가 아니라 "coupled outcomes of BI evolution" 이라는 것이 저자 해석이다.
- **대부분 해롭지만 본질적으로 해롭지는 않다** (p.2). 기능성 예로 Ga 첨가 → LLZO GB 의 LiGaO₂ BI (GB 밀도 ↓ · Li⁺ 전도 · 공기 안정 · Li 호환 ↑) [55], 비정질 ZrO₂-rich BI (전자 축적 · 입계 Li 침투 억제 · 치밀화 · 입계 → 입내 파괴 전환) [35] 을 든다.
- p.3: 공극이 많은 BI 는 Li 축적 → metal BI 로 가고, LLZO 의 lithiophobic 불화 BI 는 내부 Li 증착 · 균열을 억제한다 [60]. sulfide 에서는 환원성 친전자체 화학으로 LiF-LixPyOzFi BI 를 만들어 Li\|SE 계면과 SE 벌크 내부 계면을 함께 안정화하고, RT · 2.5 MPa 운전을 했다 [59].
- **유비** (p.3): BI 이해가 SSB 에 갖는 무게를 액체 전지의 용매화 · SEI 에 견준다.

**`Fig. 1` (크롭 · 본 그림 · 정량 축 없음)**:
- 위: 셀 단면 도식이다. 위쪽 회색 판 (집전체) → 양극 입자 (파랑) + SSE (흰 · 회색) 혼합층 → SSE 층 → 음극 입자 (갈색) + SSE 혼합층 → 아래 주황 판. 범례는 Cathode · Anode · SSE. **음극이 Li 박이 아니라 입자형 복합 음극으로 그려져 있다.**
- 확대 6 개: "GBIs in cathode" (구형 2 차 입자 표면의 노란 망) · "GBIs in anode" (갈색 판의 다결정 망) · "GBIs in SSE" (육각 망) · "PBIs between cathode and SSE" · "PBIs between anode and SSE" (입자 둘레 노란 띠). 캡션은 'six representative BIs' 이지만 그림에 그려진 확대 상자는 5 개다. 여섯째 "PBIs between solid electrolyte particles" 는 캡션에만 있다 (그림에서 확인 [미확인] · 'GBIs in SSE' 육각 망이 그 둘을 함께 나타낼 수 있음).
- 아래 점선 상자 "Detrimental BIs → Functional BIs". 해로운 쪽은 Li⁺ 이동이 붉은 X 로 막힌 "Ion blocking interphase (undesirable reaction-product BIs)" · 흰 쐐기 "Cracks (void BIs)" · 노란 쐐기 "Li dendrite (metal BIs)" 다. 기능성 쪽은 "Promote ion conduction" (양방향 화살표) · "Stress relieving" (전위 기호 ⊥ 무리) · "Dendrite-suppressing" (초록 쐐기 · 아래 혹) 이다. 맨 아래 "Chemical / Transport / Mechanical".

**`Table 1` (p.4 · PDF 글로 읽음)** — 5 개 BI 종 × 역할:

| BI 종 | 역할 | 대표 기원 | 폭 · 공간 진화 | 수송 신호 | 기계 신호 | 공학 수단 |
|---|---|---|---|---|---|---|
| GBI · 양극 | 해로움 | 결정학 불일치 · 편석 · 재구성 · 변형 유도 균열 [42, 48] | 나노 GBI → 큰 균열 | Li⁺ 수송 단절 · 임피던스 ↑ | 응력 집중 · 입계 파괴 | 입경 · 방위 제어 · 고경각 GB 감소 |
| | 기능성 | 경계 우선 편석 · 젖음 [24] | 얇은 경계상 · 계 의존 | Li⁺ 수송 유지 · 분극 ↓ | 결합 · 균열 억제 | GB 코팅 · 침투 · 반응 젖음 [23, 24] |
| GBI · 음극 | 해로움 | 결정립 의존 확산 · 핵생성 · 리튬화 → 국소 금속 축적 · 공극 [26, 49] | 증착 · 박리 중 동적 | 국소 flux · 불균일 핵생성 | 공극 · 피로 · 소성 불안정 | 고에너지 GB 감소 · 증착 조건 |
| | 기능성 | 일부 GB 의 낮은 이동 장벽 · 높은 원자 이동도 → 빠른 측면 금속 수송 [26] | 동적 · 계 의존 | 균일 금속 수송 · 증착 | 제어된 경계를 따라 변형 수용 | 집합조직 · 입경 · 압연 · 소둔 · 경계 화학 · 운전 조건 [26] |
| GBI/PBI · SE | 해로움 | 과잉 계면 에너지 · 격자 재구성 · 결함 편석 · 불완전 치밀화 → 저항 · 전자 활성 영역 [28, 31, 44–46] | **≈ 5–40 nm (대표 산화물 SE)** | 높은 이온 저항 · 전자 누설 가능 | 균열 개시 · Li-filament 경로 | 화학량 · 도핑 · 소결 · 치밀화 · 반응 첨가제 · 부동태 |
| | 기능성 | 유리한 편석 에너지 · 국소 자기제한 반응 [35, 55, 58, 59] | 나노 · **LPSCl 예 ≈ 20 nm** | Li⁺ 수송 ↑ 또는 전자 차단 · 부동태 | 치밀화 · 균열 편향 · Li 성장 억제 | 경계 도핑 · 비정질화 · in situ 부동태 |
| PBI · 양극\|SE | 해로움 | 화학 퍼텐셜 불일치 · SE 불안정 → 상호확산 · 산화 분해 [23, 38] | 처음 나노 → 사이클로 두꺼워짐 | 이온 차단 · 전자 누설 · 저항 ↑ | 박리 · 접촉 손실 | 직접 반응 억제 · CAM\|SE 접촉 안정화 |
| | 기능성 | 유리한 계면 편석 · 제한된 반응 [29] | 얇음 · 국소 · 자기제한 | Li⁺ 수송 · 양극 이용률 ↑ | 부피 변화로 인한 접촉 손실 ↓ | 코팅 · 계면층 · 계면 조성 · 혼합 · 접촉 제어 [23, 29] |
| PBI · 음극\|SE | 해로움 | 환원 불안정 · 화학–기계 불일치 → 반응층 성장 · 박리 공극 · 균열 [21, 43, 47] | 반응층 성장 · 동적 틈 | 전류 수축 · 분극 · 경로 손실 | 공극 · 박리 · 균열 · 접촉 손실 | 압력 · 접촉 기하 · 반응 제어 |
| | 기능성 | **열역학 반응 구동력 + 동역학 자기제한 → 얇고 이온 투과 · 유연한 PBI** [12, 57] | 얇음 · 등각 · 계 의존 | 균일 Li⁺ flux · 경로 보존 | 접촉 유지 · 변형 수용 | 계면층 화학 · 압력 · 접촉 기하 · 유연 완충 · 바인더 [21, 43, 47] |

### 5.2 형성 (§2.1 · p.5–7 · `Fig. 2`)

- p.5: BI 틀은 complexion 개념 ([30] · 두께가 열역학적으로 자기제한되는 막) 보다 넓다.
- **GBI 형성** (`Fig. 2a`): 질서 격자 → 결정립 충돌 (방위차 θ) → 원자 재구성 (보라 띠) → GBI 형성 (붉은 띠 · 다른 원자종) 의 4 단계 도식이다. "Because lattice continuity cannot be maintained across the interface, GBIs are formed" [69].
- **GB 형성에너지** (p.5): 제1원리로 여러 tenths ~ ≈ 1 J m⁻² 이고 표면에너지보다 훨씬 낮다. 이것이 다결정에 GB 가 흔한 이유라고 쓴다 (저자 인과 서술 · 표면에너지 값은 없음).
- **`Fig. 2b` (크롭 · 본 그림)**: "Bulk \| Σ5(120) GB \| Bulk" 머리띠와 다면체 구조 (파랑 다면체 · 녹색 · 붉은 원자) 다. 아래에 거리 눈금 **x = 0 · 7.5 Å · 15 Å** [인쇄 그림 글자]. 점선 상자 (GB 영역) 는 x ≈ −7.5 ~ +7.5 Å = **폭 ≈ 15 Å** [판독 · 7.5 Å 눈금 간격으로 환산 · ±3 Å]. 모델은 법선 방향으로 ≈ ±22 Å = **≈ 45 Å** [판독 ±4 Å · 투영 그림이라 깊이 방향 크기는 모름]. 원자 수 · 셀 높이 · 주기 경계 처리는 [미확인]. "the boundary core exhibits a locally reconstructed atomic configuration that differs markedly from the surrounding grain interiors" (p.5).
- **동역학** (p.5): 알루미나 (비전지 모델계) 에서 준안정 경계 구조 사이의 이동이 직접 관찰됐다 [36]. 온도 · 유지 시간 · 승온/냉각 속도 · 분위기 · 도펀트가 GB 진화를 바꾼다.
- **`Fig. 2c,d` (크롭 · 본 그림)**: 단일 결정립 (c) 과 다결정립 (d) 도식 (주황 코어 · 파랑 테두리 = LYO 상간) 이 있다. TEM 은 Pristine / Annealed 쌍이다. (c) annealed 에서 입자 아래 가장자리에 "LYO interphase" 화살표, (d) annealed 에서 "Tight connected interface" (점선 타원 2 곳 · pristine 의 "Interface 1/2") 가 보인다. 눈금 막대 **100 nm** [인쇄]. 입자 크기는 ≈ 300–500 nm [판독 · 눈금 막대 대비 ±100 nm]. 상간 두께는 해상도로 읽을 수 없다 [미확인]. 본문 (p.6): Y 부화 + La · O 재분포 → 국소 계면 반응으로 나노 La-Y-O 상간이 생긴다. "providing direct spatial evidence of boundary-localized phase formation" [74].
- **PBI 형성** (`Fig. 2e` 크롭 · 본 그림): 떨어진 입자 (녹 · 6 개) → "Particle contact" → "Interfacial reaction" (입자 둘레 노란 반응층 · 흰 틈 남음) → "Formation of PBI" (틈 없는 다각형 + 노란 경계 망) 의 도식이다.
- **같은 입자 사이 (sulfide SE)** (p.7): 압력 보조 치밀화 → 완전한 결정립 성장 없이 접촉 neck 에서 국소 변형 · 재구성 → PBI [75, 76]. **PBI → GBI 전환 기준**은 Q1 ⑦ 참조.
- **다른 입자 사이** (p.7): 전기화학 퍼텐셜이 다르면 Li⁺ 가 한쪽으로 옮아가 Li 결핍 공간전하 BI 를 남긴다 [78]. 그 구동력이 계면 반응 · 국소 상변태까지 갈 수 있다. 예로 "sulfide electrolytes such as Li6PS5Cl (LPSCl) and Li10GeP2S12 have a narrow electrochemical stability window (∼1.1 to 2.2 V) [79]" + LiNi₁₋ₓ₋ᵧCoₓMnᵧO₂ (> 3 V) 와 붙이면 산화 분해 BI 가 생긴다 [38].
- **`Fig. 2f` (크롭 · 본 그림)**: HAADF 입자 (지름 ≈ 1.8–2 µm [판독 · 500 nm 막대 대비 ±0.2 µm]) 에 상자 #4 (중앙) · #5 · #6 (가장자리) 가 있다. EDS 맵을 보면 **Cl (청록) 은 입자 테두리에 고리로 모이고**, P (녹) · S (주황) 는 입자 전체에 퍼져 있다.
- **`Fig. 2g` (크롭 · 본 그림 · 정량)**: 위 S + Cl 겹친 맵 띠의 양 끝이 청록, 가운데가 주황이다. 아래는 원자 분율 (at%) 0–100 대 위치 (nm · 눈금 400 · 800 · 1200 · 1600 · 범위 ≈ 100–1800 nm) 그래프다. **범례가 없어 선 색 ↔ 원소 대응은 [미확인]**. 붉은 선이 맵의 청록 (Cl) 띠와 같은 자리에서 오르므로 Cl 로 보이지만 확인할 수 없다. 판독 (±5 at% · ±20 nm):
  - 녹색 실선: 왼쪽 끝 ≈ 40 → x ≈ 400 nm 에서 ≈ 65 → 내부 70–75 → 최대 ≈ 78 (x ≈ 1550) → 오른쪽 끝 ≈ 45–50.
  - 붉은 실선: **왼쪽 끝 최대 ≈ 60 (x ≈ 130)** → x ≈ 400 에서 ≈ 15–20 → 내부 ≈ 12–15 → x ≈ 1550 부터 오름 → **≈ 40–45 (x ≈ 1750)**.
  - 파란 실선: 내부 ≈ 10 · 왼쪽 끝 ≈ 15–20.
  - 회색 점선: 왼쪽 끝 ≈ 25 → 내부 ≈ 65–70 → 오른쪽 끝 ≈ 30–35.
  - 수직 점선 4 개: x ≈ 130 · 390 · 1550 · 1720 nm. 점선의 뜻은 캡션에 없다 [미확인]. 점선 쌍 사이를 가장자리 부화 구간으로 보면 왼쪽 ≈ 260 nm · 오른쪽 ≈ 170 nm 다 [카드 산술 · 판독값 차]. → `Table 1` 이 BI 를 'nanoscale' 이라 부르는 것과 달리, 이 EDS 선분석에서 Cl 부화 가장자리는 **10² nm 규모**로 보인다 (EDS 프로브 퍼짐 · 투영 두께가 섞인 값일 수 있음).
- **제작이 첫 상태를 정한다** (p.7): "Fabrication establishes the boundary state present before the first cycle." 압축 중 틈은 닫혀 고–고 접촉이 되거나 공극을 품은 경계로 남는다. 펠릿의 옛 입자 접촉에 남은 기공 = 공정 유래 void BI = 나중의 내부 Li 증착 자리다.

### 5.3 이질성 (§2.2 · p.7–10 · `Fig. 3` — 크롭 안 봄 · ‡)

- **구조** (p.7–9): `Fig. 3a,b` 는 Fe-Si 규소강 Σ9 GB (**비전지**) 를 γ-surface/DFT 와 simulated-annealing/MD 로 예측한 구조다 [81]. `Fig. 3c` 는 Au 나노조립체 (**비전지 전기촉매**) 의 Σ3 · Σ9/(221) · Σ27/(552) GB HAADF 다 [52]. 원문이 직접 밝힌다: "Although the model systems shown in Figure 3a,b are not battery materials, they provide a general atomistic illustration of boundary reconstruction."
- 다양한 폭: LATP 비정질 입계막 ≈ 5–20 nm [30] · Al-LLZO KPFM BI ≈ 30–40 nm [31] · LLZO GB infusion ≈ 5–10 nm [32].
- **화학** (p.9–10): `Fig. 3d,e` 는 Se + C + LPSCl 초고속 혼합 → Cl 편석 · Se 입자 위 LiCl 부화층이다. HAADF-STEM · EELS 가 Cl 부화를, HRTEM · FFT 가 결정질 LiCl 과 Se 의 공존을 보인다 [29]. `Fig. 3e` 그림 글자 ‡: "LiCl (111) ~2.91 Å" · "Se (100) ~3.78 Å" · LiCl [110] 확대에서 2.96 Å (111) · 2.53 Å (002) · Se [212] 확대에서 3.01 Å (101) · 2.18 Å · FFT 각 71° · 54°. 같은 LiCl (111) 이 개관에서는 ~2.91 Å, 확대에서는 2.96 Å 로 찍혀 있다 (그림 안 차이 · ‡ 해상도 한계로 단정하지 않음).
- `Fig. 3f` 는 Al-HCGB-Li 의 EBSD · EDS 로 Al 이 BI 에 우선 편석함을 보인다 [82]. 눈금 50 µm ‡.
- MD (LLZO GB): 자유부피가 큰 BI 는 Li 를 모으고 조밀한 경계는 Li 가 고갈된다 (ref 표기 없음 · 같은 단락의 [84] 또는 [56] 로 보임 [미확인]).
- **`Fig. 3g,h` ‡**: LLTO GB HAADF (2 nm 눈금) + 정규화 Li-K 세기 대 GB 코어로부터의 거리 (−10 ~ 50 nm). 그림 글자 **18.87** (붉은 점선 · 최대) · **8.07** (파란 점선 · bulk) · 구역 'GB core' · 'SCL' · 'Bulk' (SCL ↔ Bulk 경계 ≈ 40 nm) [인쇄 ‡]. 축 라벨은 I_Li-K (% of I_La-N4,5) 로 읽힌다 [‡ · 확인 필요]. 본문은 "above 16%" 라고 쓴다 (p.10 · p.21). 그림의 최대 표시 18.87 은 본문에 인쇄되지 않았다.
- 정량화 요구 (p.9): "Such chemical heterogeneity should be evaluated through the magnitude and spatial extent of elemental enrichment or depletion." — 정규화 EDS/EELS · APT · 원자 단위 시뮬로 재구성 코어 · 편석 영역 · 인접 SCL 을 가른다.
- LSTZ: GB 에서 Sr · Ta · Zr 신호가 각각 ≈ 26 · 11 · 7 % 감소 [86].

### 5.4 정량 기술자 (§2.3 · p.10–12 · `Fig. 4` 크롭 · 본 그림 · `Table 2`)

- **틀** (p.10): 평균 입경 · GB 밀도 같은 미세구조 척도만으로는 부족하다. 실험 측정 가능 [73, 74, 87] · 계산 가능 [44, 56] · 물리적 의미 [28, 84, 88] 를 갖춘 기술자가 필요하다. 묶음은 구조 · 결함 / 수송 / 기계다.
- **경계 에너지** (p.10): Σ3 · Σ5 GB in Li₃OCl · Li₂OHCl · β-Li₃PS₄ · Li₃InCl₆ = 0.25–0.63 J m⁻² · LLTO 다섯 모델 0.30–1.26 · LLZO 저지수 ≈ 0.60–0.63 [44, 70, 71].
- **자유부피** (p.10): You et al. MD 에서 Li 공동 분율 ≈ 0.47 → 0.62 일 때 GB 영역 Li 원자 수 ≈ 34 → 63 이다. 원문은 이를 "directly demonstrating the relationship between free volume and Li segregation" 이라 쓰는데, MD 상관이다 [56].
- **Chu et al. (Ta-LLZO)** (p.10): 전기적 GB 폭 5.24 ± 3.81 nm · 내부 전위 ≈ −0.15 V · Σ5(120) GB 의 V_Li 상대 형성에너지 −1.06 eV · Li K-edge 로 BI 의 Li 신호가 14.8 % ± 4.66 % 낮다. 해석: "Li depletion at the boundary center corresponds to the accumulation of negatively charged Li vacancies, which generates a negative boundary potential and redistributes mobile defects in the adjacent space-charge region." [73]

**`Fig. 4a` (크롭 · 본 그림)**:
- 도식: 탐침이 Grain → GB 로 이동하고, GB 쪽 막대에 음전하 ⊖ 3 개가 있다. CPD_GB 대 CPD_Grain.
- Topography 색 막대 **0 – 0.70 µm** [인쇄]. 시야에 결정립 ≈ 5–6 개 (밝은 둥근 언덕 · 어두운 골 = GB) [판독]. 눈금 막대 길이 글자는 없다 [미확인].
- CPD 색 막대 **−0.35 ~ −0.08 V** [인쇄]. 결정립 내부는 주황 · 노랑 (≈ −0.15 ~ −0.10 V), GB 를 따라 남색 띠 (≈ −0.30 ~ −0.35 V), 흰 점 몇 개 (≈ −0.08 V) [판독 · 색 단계 환산 ±0.05 V]. → GB 가 더 음이다. 본문 '음의 경계 전위' 와 같은 방향이다.
- Electric field 색 막대 **0 – 3.70 MV m⁻¹** [인쇄]. 대부분 파랑 (≲ 1 MV m⁻¹), 초록 줄 (≈ 1.5–2 MV m⁻¹) 이 망처럼 퍼져 있고, 붉은 점 2–3 개 (≈ 3.5 MV m⁻¹) [판독 ±0.5].
- [카드 산술] 0.15 V 가 전기적 폭 5.24 nm 에 걸쳐 떨어진다고 거칠게 놓으면 평균장 ≈ 0.15 / 5.24e-9 ≈ 2.9 × 10⁷ V m⁻¹ = **29 MV m⁻¹** 다. KPFM 맵 최대 3.7 MV m⁻¹ 의 ≈ 8 배다. KPFM 횡분해능이 나노 규모 장을 평균으로 뭉갠다고 읽는 것이 자연스럽다 (선형 강하 가정 · 내 해석).

**`Fig. 4b` (크롭 · 본 그림 · 3 패널)**:
- 왼쪽: ln(σT) (S cm⁻¹ K) 대 1,000/T (3.4–4.3 K⁻¹). 점 7 개는 1000/T ≈ 3.41 · 3.53 · 3.66 · 3.80 · 3.95 · 4.12 · 4.29 = 293 → 233 K (10 K 간격) 다 [카드 산술 1000/T].
  - Bulk: ≈ −1.6 (3.41) → −2.2 → −2.8 → −3.5 → −4.2 → −5.0 → ≈ −5.8 (4.29) [판독 ±0.1].
  - Specific GB: ≈ −5.0 (3.41) → −5.7 → −6.3 → −7.0 → −7.8 → −8.6 → ≈ −9.4 (4.29) [판독 ±0.1].
  - 293 K 에서 두 선 사이 화살표 "30×" [인쇄]. 기울기 글자 0.418(3) eV · 0.433(4) eV [인쇄].
  - [카드 산술] 판독 기울기: bulk −4.2 / 0.88 = −4.77 → Ea = 4.77 × 1000 × 8.617e-5 = 0.41 eV · GB −4.4 / 0.88 = −5.0 → 0.43 eV. 판독 오차 안에서 인쇄값과 맞다.
  - [카드 산술] 293 K 본문값으로 되돌리면 ln(6.96e-4 × 293) = ln 0.204 = −1.59 ✓ · ln(2.15e-5 × 293) = ln 6.30e-3 = −5.07 ✓. 그림 · 본문 · `Table 2` 가 서로 맞다. 차 3.48 → e^3.48 = 32.4 ≈ "30×".
- 가운데 "Electric GB width" δ_gb (nm) 대 T (K): 233 K ≈ 6.5 · 243 ≈ 6.5 · 253 ≈ 6.15 · 263 ≈ 5.9 · 273 ≈ 5.5 · 283 ≈ 5.15 · 293 ≈ 5.05 [판독 ±0.1 nm] → **온도가 오를수록 단조 감소**. 마지막 점을 가리키는 글자 "**5.24 nm**" [인쇄]. 293 K 점의 눈금 위치 (≈ 5.05) 와 글자 (5.24) 사이에 ≈ 0.2 nm 차가 보이나, 판독 오차와 겹쳐 단정하지 않는다. 본문의 ± 3.81 nm 는 그림에 없다.
- 오른쪽 "Absolute SC potential": 왼쪽 축 \|φ(0)\| (V) 0.12–0.16 의 채운 육각형은 ≈ 0.123 (233 K) → 0.128 → 0.133 → 0.138 → 0.142 → 0.146 → **0.150 V (293 K · 인쇄)** 로 단조 증가한다. 오른쪽 축 \|φ(0)\|/T (mV K⁻¹) 0.51–0.53 의 빈 육각형은 ≈ 0.528 (233) → 0.512 (293) 로 단조 감소한다 [판독 ±0.002 V · ±0.002 mV K⁻¹].
  - [카드 산술] 0.150 / 293 = 0.512 mV K⁻¹ ✓ · 0.123 / 233 = 0.528 ✓. 두 계열이 같은 자료의 두 표현임을 확인했다.

**`Fig. 4c` (크롭 · 본 그림)**: Li K-edge EELS 4 패널 (GB 1–4) 이다. 세로축은 Intensity (a.u.), 가로축은 Energy loss (eV) (눈금 60 · 80 · 범위 ≈ 55–85 eV). 옅은 곡선 = Bulk · 짙은 곡선 = GB.
- 최대 표시 (역삼각형) 는 모두 ≈ 58–62 eV 에 있다. GB 2 의 bulk 는 역삼각형 2 개 (≈ 58 · 61 eV), GB 4 의 GB 곡선은 삼각형 (Δ) 표시다 [판독 ±1 eV].
- 인쇄: "20.2% less Li⁺" (GB 1) · "19.1%" (GB 2) · "13.9%" (GB 3) · "7.10%" (GB 4).
- GB 1→4 로 bulk–GB 간극이 좁아진다. GB 4 에서는 ≈ 60 eV 근처에서 두 곡선이 거의 겹친다 [판독].
- 오른쪽 위 삽입에 ⊕ · Li⁺ 띠 도식.
- [카드 산술] 네 값 평균 = 60.3 / 4 = **15.1 %** · 표본 표준편차 = **6.0 %**. 본문 14.8 % ± 4.66 % 와 다르다 → §14.

**`Fig. 4d` (크롭 · 본 그림 · 3 패널)**: log[σ (S cm⁻¹)] 대 1000/T (1.0–3.5 K⁻¹). 계산값 [44] 이다 (방법 [미확인] · 범례 Ea 인쇄).
- **Li₃OCl** (세로 −6.5 ~ −1.5): 세 선이 1000/T ≈ 1.2–1.3 · log ≈ −1.5 근처에서 모인다. 1000/T = 3.5 에서 bulk ≈ −3.9 · Σ5 {310} ≈ −5.9 · Σ3 {112} ≈ −6.4 [판독 ±0.3]. 기울기 차가 커서 RT 쪽에서 GB 가 2 자릿수 이상 낮다.
  - [카드 산술] 전지수 인자가 같다고 하면 300 K 에서 Σ3: exp(0.21 / 0.02585) ≈ 3.4 × 10³ 배 · Σ5: exp(0.18 / 0.02585) ≈ 1.1 × 10³ 배.
- **Li₃PS₄** (세로 −3 ~ 1): 세 선이 1000/T = 1.0 · log ≈ +0.3 에서 거의 한 점이다. 3.5 에서 bulk ≈ −2.0 · Σ3 {121} ≈ −2.4 · Σ5 {210} ≈ −2.8 [판독 ±0.2]. → RT 근처 GB/bulk ≈ 10^−0.4 ~ 10^−0.8 = 0.4 ~ 0.16 [카드 산술 · 판독 기반].
  - [카드 산술] ΔEa 0.03 · 0.07 eV → 300 K 에서 3.2 · 15 배.
- **Li₃InCl₆** (세로 −4 ~ 0): 1000/T ≈ 1.0–1.5 에서는 **Σ3 · Σ5 선이 bulk 위에 있다 (GB 가 더 빠름)**. ≈ 1.5–1.7 에서 교차한다. 3.5 에서 bulk ≈ −2.95 · Σ3 {112} ≈ −3.2 · Σ5 {310} ≈ −3.6 [판독 ±0.2]. 고온에서 GB 가 더 빠른 교차는 본문에 서술되지 않은 그림만의 특징이다.
  - [카드 산술] 인쇄 Ea 로 기울기 −Ea / (k ln10 × 1000) = −Ea / 0.1984 를 구하면 Li₃PS₄ bulk −1.11/단위 → 1.0 에서 +0.3 이면 3.5 에서 −2.5. Li₃InCl₆ bulk −1.36/단위 → +0.1 에서 −3.3. 판독 (−2.0 · −2.95) 과 0.3–0.5 차다. 축이 log σ 인지 log σT 인지에 따른 차일 수 있다 (축 라벨은 log σ [인쇄]).

**`Fig. 4e` (크롭 · 본 그림)**: Stress (GPa) 0–6 대 Strain (%) 0–20.
- LLZO-GB (주황): 0 에서 거의 선형으로 올라 4 % 에서 ≈ 3.8 GPa → **최대 ≈ 5.0 GPa at ≈ 7.8 %** → 급락해 ≈ 9.5 % 에서 ≈ 1.0 → ≈ 11–12 % 이후 ≈ 0.1 [판독 ±0.2 GPa · ±0.3 %]. 삽입 스냅샷에 중앙 균열 (흰 틈) 이 보인다.
- LLZO-Amorphous (파랑): 4 % 에서 ≈ 3.0 → 7 % 에서 ≈ 4.2 → 7–14.5 % 에 걸쳐 4.3–4.5 고원 (최대 ≈ 4.5 at ≈ 12.5 %) → ≈ 15 % 에서 꺾여 ≈ 17 % 에서 ≈ 1.0 → 20 % 에서 ≈ 0.3 [판독]. 삽입 스냅샷은 틈 없이 고르게 흩어진 무늬다.
- 초기 기울기는 GB 가 더 가파르다 (2.5 % 에서 ≈ 2.8 vs ≈ 2.0 GPa [판독]).
- [카드 산술 · 판독 기반 · ±20 %] 곡선 아래 면적 ≈ GB 0.3 GJ m⁻³ · 비정질 0.55 GJ m⁻³ → 비정질이 ≈ 1.8 배.
- 본문 (p.10): "a rapid stress drop before the tensile strain reaches 10%" · "can sustain approximately 15% tensile strain" · "slightly lower peak stress" 와 판독이 맞다. ⚠ 응력이 GPa 단위인 MD 이상 강도다. 실험 파괴강도와 같은 척도가 아니다 (§10).

**`Fig. 4f` (크롭 · 본 그림)**:
- 왼쪽 위상도: 세로 "Ratio of bulk to grain boundary fracture energy" 1–7 · 가로 "Incident angles of dendrite relative to grain boundary (°)" 10–90.
  - 회색 · 검은 점 격자 = 시뮬 조건 (입사각 ≈ 6 단계 × 비 7 단계 [판독 · 열 수 ±1]). 왼쪽 위 파란 영역 = "Intergranular", 오른쪽 아래 붉은 영역 = "Transgranular".
  - 점선 경계는 ≈ (45°, 1) → (≈ 88°, ≈ 6.5) [판독 ±3° · ±0.3].
  - 실험점 둘: **파랑 ≈ (52°, 3.3)** 수평 오차 ≈ ±5° → 경계 왼쪽 (입계) · **붉은 ≈ (87°, 4.9)** 수평 오차 ≈ 77–97° → 경계 오른쪽 (입내) [판독].
  - [카드 산술] 비 3.3 · 4.9 → Γ_GB/Γ_grain ≈ 0.30 · 0.20. `Table 2` 의 0.20–0.33 과 같은 범위다.
- 오른쪽 응력 맵 2 장 (색 막대 0–0.4 GPa): 위 = GB 에 다가가는 균열 끝 "**Max Stress = 0.45 GPa**", 아래 = GB 를 따라 꺾인 뒤 "**Max Stress = 0.337 GPa**" [인쇄]. [카드 산술] 0.337 / 0.45 = 0.75 → 편향 후 균열 끝 응력 25 % 감소.
- 본문 (p.12): 입내 파괴 ≈ 20 % ± 1 % · 입계 균열의 ≈ 75 % 가 편향 > 40° [88].

- 2 축 압축 (p.12): ≈ 330 MPa 에서 균열 방위가 수평 ± 10° 에 갇히고, 고립 내부 Li 는 BI 교차점 · 기공에 생긴다 [90].
- **원문의 단서** (p.12): "The reported values are specific to the investigated composition, boundary structure, processing condition, temperature, measurement or simulation method and should therefore be regarded as representative benchmarks rather than universal properties of an electrolyte family."

**`Table 2` (p.13 · PDF 글)** — 11 행. 경계 과잉에너지 (LLTO [71] · 묶음 [44]) · 경계 영역 폭 (LLTO 40 nm [28]) · 전기적 경계 폭 (Ta-LLZO 5.24 ± 3.81 nm) · 공간전하 전위 (−0.15 V) · BI/bulk σ 비 (≈ 0.031 at 20 °C) · Ea (Ta-LLZO 0.433 ± 0.004 / 0.418 ± 0.003) · Ea (Li₃OCl ≈ 0.43–0.46 GB / ≈ 0.25 bulk) · ΔEa (β-Li₃PS₄ · Li₃InCl₆ ≈ 0.03–0.07 eV) · 전자 수송 (Nb-LLZO 1.3 × 10⁻⁶ S cm⁻¹ · "did not provide an absolute local BI conductivity") · 파괴에너지 비 (LLZTO Γ_GB/Γ_grain ≈ 0.20–0.33). **sulfide 를 다룬 행은 ΔEa 묶음 하나뿐이고, 아지로다이트 (Li₆PS₅Cl) 를 다룬 행은 없다.**

### 5.5 수송 (§3.1 · p.12–16 · `Fig. 5` 크롭 안 봄 · ‡)

- **이온 수송** (p.12): BI 수송 제한은 재구성 코어 · 인접 공간전하층 · 둘 다에서 올 수 있다. `Fig. 5a` 는 Galvani 전위 Φ 의 두 시나리오 도식이다 [23].
- 계면 밀도 효과: CaF₂–BaF₂ 초격자는 계면 밀도 ↑ → σ ↑ (`Fig. 5b`) [87, 92] · 나노다공 Al₂O₃ + LiI · Li₂ZnI₄ 는 3–4 자릿수 증가 (`Fig. 5c`) [93, 94]. 원문은 이 모델계들이 "do not involve BIs" 라고 단서를 단다.
- **물질 의존** (p.12): 산화물 (LLTO [95]) 은 GB 가 훨씬 느리다. 대조로 "sulfide electrolytes often display much weaker BI resistance because the local atomic environments near the interface remain similar to those of the bulk phase". 할로겐화물도 정전기 교란이 작다 [96].
- 기능성 이온 BI: 자기조직 나노결정 sulfide 13.2 mS cm⁻¹ [84] · LLZTO 의 Li₂CO₃ BI → lithiophilic Li₂ZrO₃ BI (근거 ref 표기 없음) 또는 PEGMA-co-UPyMA 고분자 상간 [98].
- **이종 입자 BI** (p.12–15): 두꺼운 전극에서 BI 저항이 쌓여 농도 분극 · 활물질 저이용이 생긴다. `Fig. 5d` NCM\|LPSCl 산화 BI [99] · 합금 복합 음극 [50, 100] · Zhao et al. 질소 결핍 sulfide + SiO₂ 볼밀 → 비정질 Li-Si-N-O 고전도 상 → 연속 이온망 [101].
- **전자 수송** (p.15): 위치에 따라 요구가 다르다 — separator 안에서는 억제, 변환 양극 안에서는 제어된 혼합전도가 유리하다. BI 는 밴드갭을 단순히 바꾸기보다 gap 안에 국재 결함 상태를 만든다 [70]. Li₂CO₃ [102] · LiCl [103] · LiF [104] 같은 전자 절연상은 연속 전자 경로를 끊는다.
- LLZO: 과잉 전자가 BI 의 특정 배위 환경에 국재한다 [105]. `Fig. 5e` 는 Σ3(112) GB 에서 상태가 CBM 쪽으로 이동함을 보인다고 쓴다 [106] (캡션은 'partial charge densities' → §14). `Fig. 5f` 전자 전달 모델 [107]: 큰 분극에서 전자가 경계를 따라 모여 Li⁺ 와 반응 → 전해질 안 Li 핵생성 → 연속 filament → 단락 [108, 109].
- LiAlO₂-LLCZN: σₑ 3.59 → 1.01 × 10⁻⁸ S cm⁻¹ · 고분극에서 정상전류의 비선형 증가 억제 · CCD 0.40 → 0.75 mA cm⁻² (`Fig. 5g,h`) [109]. `Fig. 5h` ‡: 정상전류 (10⁻⁸ A) 대 E (0–1.2 V) 가 LLCZN 에서 ≈ 0.8 V 이후 급증하고, 삽입 1 V 정전위 응답의 글자는 2.87 × 10⁻⁷ A · 8.88 × 10⁻⁸ A 다 (자릿수 확인 필요).
- PEGDME-LPSCl: σₑ 5.79 × 10⁻⁸ → 2.2 × 10⁻⁹ (≈ 26×) (`Fig. 5i` ‡ 막대 57.9 · 13.8 · 5.0 · 2.2). 원문: "These results directly demonstrate that BI electronic conductivity can be regulated over more than one order of magnitude, although excessive insulating-phase loading may also reduce ionic conductivity." 이온전도도 감소 값은 [미확인].
- 이종 접촉의 전자 (p.15): Li et al. EC-AFM + KPFM 에서 LiNbO₃ 코팅 NCM 은 전자 누설 ↓ · 부반응 ↓, 탄소 첨가는 분해를 가속한다 [111]. Biao et al. Li₂CO₃ (음극 쪽에서 LiCx 로 환원 가능) → LiAlO₂ infusion + F 도핑 [58] · GaCl₃/InCl₃ 처리 LPSCl → LiCl 부화 BI 가 전자 터널링을 억제 [113] · 양극 Li₂CO₃ 피복 제어 [114].
- p.16: 복합 전극에서는 전자전도를 제어한 BI 가 도전 탄소 의존을 줄일 수 있다.

### 5.6 기계 (§3.2 · p.16–17 · `Fig. 6` 크롭 안 봄 · ‡)

- `Fig. 6a`: Au 전기촉매 (**비전지**) 4D-STEM ε_xx · ε_yy 맵 (색 ±5 % ‡) [52].
- Hall-Petch (금속 다결정 · 비전지) [116]. 고에너지 BI · 삼중점 = 응력 집중 · 균열 개시 · 정합 쌍정 = 안정.
- **연화** (p.16): "atomistic simulations revealed that the local elastic modulus at certain BIs can decrease by nearly 50% compared with the bulk phase [54]". `Fig. 6b` ‡: 탄성상수 (GPa) 대 셀 안 분율 위치 z (0–1). 내부 ≈ 38–44 GPa · z ≈ 0 · ≈ 0.5 (파란 점선) · ≈ 1.0 에서 ≈ 20 GPa 로 떨어짐 · 글자 "50% reduction at GB". **어느 물질인지 리뷰 본문 · 캡션 모두 밝히지 않는다** [미확인].
- 옥시할라이드는 garnet 보다 탄성률이 훨씬 낮아 낮은 적층압에서도 등각 접촉을 만든다 [117].
- **강화** (p.17): Ag⁺ 표면 개질 LLZO → 압입 균열 개시 하중 ↑ (`Fig. 6c,d`) [34] · Li-Zn/Li₃N/CNTs 에너지 흡수 1.3 × 10⁶ J m⁻³ (≈ 12× 순수 Li) [118] · 결함 공학 할로겐화물 [18].
- **자기조절** (p.17): Yoon et al. 은 Li 음극에 전기화학적으로 불활성인 Na 를 넣었다. Na 함유 BI 가 박리 중 이동 · 축적 · 소성 변형하고, 낮은 항복강도로 계면을 따라 재분포해 국소 응력 집중을 균질화 → 공극 억제 · 저압 접촉 유지 (`Fig. 6e–g` · I_App = 0.5 mA cm⁻² · t = 2 min · Na 크기 w/L = 0.3) [119]. Shen et al. GaInSn 액체 합금 계면 [57].

### 5.7 열화 · 파괴 (§4 · p.17–21 · `Fig. 7` 크롭 안 봄 · ‡)

- **화학 · 전기화학 불안정** (p.17–19): LLZO → LiOH → Li₂CO₃ 가 BI 에 생김 [121] · Li 결핍상 · Li₂CO₃ 가 BI 를 따라 농축 (`Fig. 7a`) [97]. 복합 양극의 CAM–SE–탄소 상간 (`Fig. 7b`) [23]: sulfide + 고전압 양극 → 황 함유종 · 인산염 · 할로겐 부화 분해 산물 [126] · 탄소가 전자 전달을 도와 분해를 가속한다. Si 복합 음극도 리튬화 중 SE 분해 [127] · XRD · XPS 로 탄소 포함 음극의 분해가 더 크다 [47]. 일부 산물은 부동태화하지만 계속 자라면 활성 성분을 소모하고 전하 전달 저항을 키운다 [128].
- **Li 침투 · 단락** (p.19–20):
  - (i) 전극에 이어진 기존 결함 (기공 · 공극 · 미세균열) 을 Li 가 채운다 → 정수압 → Li 는 점소성 고체이므로 쐐기처럼 열고 균열이 진전한다 (`Fig. 7c`) [129]. "Rather than penetrating through an initially intact electrolyte, the growing Li filament therefore advances by filling and mechanically opening pre-existing defects."
  - `Fig. 7d` J-integral: 덴드라이트 길이 · 전류 밀도 ↑ → J ↑ · 적층압 0 → 7 MPa → J ↑ [129]. ‡ 판독: 점선 문턱 J ≈ 15 N m⁻¹ · 길이 축 (50–150 µm) 에서 문턱 교차 ≈ 115–120 µm · 0 · 1 · 7 MPa 곡선은 거의 겹치고 7 MPa 가 약간 위다 [판독 ‡ ±3 N m⁻¹ · ±10 µm]. 전류 축 (log₁₀ i · −1 ~ 1) 에서 −1 일 때 J ≈ 10–12, 문턱 교차 ≈ log 0.3–0.5 [판독 ‡]. → 그림에서 압력 효과는 길이 · 전류 효과보다 작아 보인다.
  - (ii) 박리 → 공극 BI: Li 제거 속도가 Li 수송 · 크리프 보충보다 빠르면 공공이 모여 계면이 분리된다 [120, 130] → 실접촉 면적 ↓ · 전류 집중. **적층압의 비단조성**: "Stack pressure therefore has a non-monotonic role." · "The appropriate stack pressure is consequently a system-dependent operating window rather than a value that should be universally maximized."
  - (iii) 내부 핵생성: Liu et al. 은 LLZO GB 의 약 절반이 ≈ 1–3 eV 로 줄어든 밴드갭을 갖는다고 보고했다 [108]. ⁷Li MRI: 단락 전 고립 금속 Li → 단락 시 연속 망 (`Fig. 7e`) · 깊이 분해에서 계면 근처의 빠른 축적과 깊은 곳의 지연 형성 (`Fig. 7f` · 0.1 mA cm⁻² ‡) → 개시 · 얕은 진전 · 깊은 진전 · 단락의 4 단계 [131]. Cui et al. 2 축 압축으로 조기 단락을 막으면 고립 Li 가 GB 교차점 · 기공에 생김 → "confirming BI-associated defects as intrinsic nucleation sites" [90]. Cryo-EM: Li 진전에 전해질 분해 · 상변태가 따르고, 국소 취화로 고유 강도보다 훨씬 낮은 응력에서 균열이 진전한다 [132].
- **전기–화학–기계 결합 파괴** (p.20–21): 수송 이질성 → 기계 이질성 (`Fig. 7g` mesoscale · 덜 전도성인 GB) [133] → 균열 → 균열 끝 장 강화 → Li 증착 → 응력 ↑ 로 이어지는 자기강화 고리다. "Consequently, electrochemical reactions and mechanical damage become mutually reinforcing processes rather than independent failure mechanisms, with both processes frequently initiating and interacting within BIs." 약한 결합 BI = 입계 파괴 (`Fig. 7h`) [134] · 강한 GBI = 입내로 전환 [88]. 얇고 넓은 산화물 막 제조의 장애다 [136].
- 양극: 이방 팽창 → 1 차 입자 경계를 따라 균열 (`Fig. 7i`) [76]. ‡ 손실 분해 (표면 반응 · isolation · detachment) 는 §3f 표에 정리했다. NCM622\|LPSCl 의 불균일 반응 → 불균일 기공 · 접촉 손실 · LiDFP 코팅으로 균일화 (`Fig. 7j`) [48].
- 합금 음극: Si/LPSCl 에서 리튬화 팽창이 전극을 치밀화하고, 탈리튬화 수축이 3D Si/LPSCl BI 에 서브마이크론 균열을 만든다 (`Fig. 7k`). 100 cyc 후 ≈ 21.6 % 유지 (`Fig. 7l`) [43]. 원문: "These observations demonstrate that chemical interphase growth, mechanical cracking, and transport degradation evolve cooperatively at BIs rather than as independent processes."

### 5.8 분석법 (§5 · p.21–24 · `Fig. 8` 크롭 안 봄 · `Table 3`)

- 분석법 묶음 (`Fig. 8`): (a) 영상 — OM (그래핀 GB · 비전지 [145]) · SEM/BSE (HLPO@NMC811 [146]) · TEM/HR-TEM/STEM (2D 촉매 · 비전지 [61]) · AFM/ECAFM/KPFM/ESM [31, 153] / (b) 회절 — EBSD (Li-Mg 합금 [148]) · ND (Li₃InCl₆/Li₆InCl₆CoO₄ 로 읽힘 ‡) · SXRD [63] / (c) 분광 — EDS · EELS (La 부족 · 부화 모식 [91]) · ssNMR · XPS/SIMS · EIS (마이크로 접촉 [152] · LLZO 20 °C 나이퀴스트 [73]).
- 영상 (p.21): X-선 단층촬영은 나노 BI 자체를 분해하지 못하지만 BI 를 따라 진화하는 3D 균열 · 기공 · 금속 filament 를 재구성한다 [147]. 인공물 경고 (p.21): "Because beam irradiation, vacuum exposure, and focused-ion-beam preparation can induce oxygen loss, lithium redistribution, or amorphization, low-dose imaging, cryogenic protocols, and inert transfer are essential to suppress artifacts."
- 회절 (p.21–23): EBSD (μm) · 4D-STEM · 나노 회절 (nm) [149]. 비정질 BI 는 Bragg 회절이 약하므로 전자회절 · HRTEM · 총산란 · PDF + EDS · EELS · XAS · ssNMR 로 본다 [150]. operando XRD · 방사광 · 중성자 [63, 110].
- 분광 (p.23–24): EELS 로 재구성 BI 를 편석 · SCL 과 가른다 [91] · Raman 으로 국소 응력 · 무질서 [151] · 나노압입 · AFM · Brillouin 으로 탄성률 · 경도 · **adhesion** · XPS/SIMS · ssNMR/MRI [131]. EIS: 3 R-Q 로 grain · GB · Li\|LLZO 를 가르고, C 가 bulk ~10⁻¹¹ F · BI ~10⁻⁸ F 로 배정을 받친다 [73]. "However, because bulk spectroscopy and impedance measurements are ensemble averaged, signals from a small population of highly active BIs may be masked; spatially resolved imaging and structural analysis are therefore required for interpretation."
- **척도 연결 문제** (p.24): 원자 분해 측정은 nm 시야의 소수 경계만 보고, 셀 성능은 이질적 3D BI 망의 통계 응답이다 (수 시간 · 수백 사이클). 분해능을 올리면 시야 · 화학 민감도 · 통계 대표성 · operando 호환이 줄어든다. 처방은 통계적 측정 · 척도 간 상관 추적 · 원자 단위 기술자를 mesoscale · 연속체 모델로 넘기는 것이고, 그 모델을 단층촬영 · NMR/MRI · EIS · 셀 측정으로 검증한다.
- 기술자 중심 워크플로 (p.24): TEM/STEM → 폭 · 변위 · 배위 · 4D-STEM → 변형 텐서 · 격자 회전 · EDS/EELS/APT → 편석 · 농도 구배 · 가수 · EBSD → misorientation · 특성 · 밀도 · AFM/KPFM/압입 → 국소 기계 · 전위 · EIS → 경계 저항 · 활성화 장벽 · X-선 단층 → 3D 기공 · 균열 부피 분율 · 연결성.

**`Table 3` (p.23 · PDF 글)** — BI 측면 · 기법 · 관측량 · 대상 · **증거 수준**:

| BI 측면 | 기법 | 관측량 | 대상 | 증거 수준 |
|---|---|---|---|---|
| 원자 구조 | HAADF-STEM | GB 중심의 원자 배열 · 국소 재구성 | LLTO GB [28] | Direct / single-boundary imaging |
| 국소 화학 | STEM-EELS | Li-K 세기 프로필 · 국소 화학 · 전자 변화 | LLTO [28] · Ta-LLZO [73] | Direct/local spectroscopy |
| 국소 정전기 | operando KPFM | Li 증착 중 grain–경계 전위 대비 | Al-LLZO [31] | Local/spatially resolved electrostatic mapping |
| 경계 수송 | 온도 의존 EIS + 회로 + 경계 기하 정규화 | GB 저항 · 유효 비이온전도도 | Ta-LLZO [73] | Indirect/ensemble-derived boundary response |
| 기계 | 압입 | 파괴인성 | La-Y-O-LLZTO [74] | Sample-level/BI-containing specimen |
| 내부 금속 Li | tracer-exchange ssNMR · in situ ⁷Li MRI | 금속 Li 형성 · 분포 · 공간 진화 | Li\|LLZO\|Li [131] | Cell-scale/BI-associated evolution |
| 응력 + 반응 | operando 복굴절 현미경 · cryo-STEM | 국소 응력 · 전해질 분해 | garnet Li 침투 [132] | Multiscale/BI-related failure |

→ 7 행이 모두 **산화물 (garnet · LLTO)** 이다. sulfide 사례는 0 이다.

### 5.9 설계 전략 (§6 · p.24–31 · `Fig. 9`–`Fig. 11` 크롭 안 봄 · ‡ · `Table 4`)

- **판정 원리** (p.24): "Whether a BI is functional or detrimental is determined by its effects on the functions required at its specific location rather than solely by its composition or formation pathway." 해로운 BI 는 "introduces or amplifies a dominant source of performance loss".
- **양극** (§6.1 · p.24–26):
  - sulfide 전고체 NCM 에서 GB 균열 틈으로는 SE 가 들어가지 못해 이온 수송이 막힌다. 균열 GB 를 따라 양이온 혼합 · 암염형 영역이 생긴다 [154].
  - 단결정화 · GB 융합 도식 (`Fig. 9a`). Payandeh et al. PC-85 는 사이클 전에도 일부 균열이 있고 사이클 뒤 크게 파쇄된다. SC-83 은 대체로 온전하다 (`Fig. 9b` · 눈금 500 nm ‡). 그러나 SC 도 CAM\|SE 부반응은 막지 못한다. LiNbO₃ 코팅 SC-83 은 C/5 · 45 °C 에서 200 cyc 후 93.3 % · CE 99.9 % ± 0.1 % (`Fig. 9c`) [155].
  - 코팅 요건 (p.25): 등각 피복 + 충분한 Li 전도 + 전자 누설 제한 + **adhesion 유지**. "incomplete coverage leaves reactive contacts, whereas excessive thickness adds ionic resistance" [141].
  - Sung et al. LPSCl 침투 (`Fig. 9d` 단면 SEM · Ni · S · P · Cl 맵 · 10 µm ‡). 다결정이 율속 · 방전 용량 · GITT 분극에서 앞선다 (`Fig. 9e–g` · 55 °C) [156]. ‡ 판독 (`Fig. 9e` · 축 0–250 mAh g⁻¹ · ±15): Poly ≈ 195 (0.1C) → ≈ 115 (2C) · Single ≈ 175 (0.1C) → ≈ 35 (2C) · 0.1C 로 돌아오면 Poly ≈ 165 · Single ≈ 140. `Fig. 9f`: 방전 끝 용량 Poly ≈ 180 · Single ≈ 145 [판독 ‡ ±10].
  - "Rather than simply eliminating GBs, modern cathode BI engineering increasingly seeks to transform them into multifunctional interphases …" (p.26).
- **음극** (§6.2 · p.26–28):
  - 금속 음극 GB = 빠른 확산 · 핵생성 경로이자 부반응 · 공극 · 소성 불안정 · 덴드라이트의 시작점 [157, 158]. 증착 · 조대화 · 재결정으로 계속 진화하고, 박리 공극이 경계를 따라 번진다 [159, 160].
  - (110) LiMg 용융 소둔 (`Fig. 10a–c` · XRD 5 영역 · EBSD 100 µm ‡) → Li 원자 확산 용이 · Li₃InCl₆ 셀 CCD 2.5 mA cm⁻² [162] · 단결정 Li [163] · Al-In 박의 LiIn 망 (LPSCl 셀) [164].
  - LiMgLa 결정립 미세화 → Li 자기확산 ↑ · 박리 공극 억제 · CCD/용량 1.2/0.6 → 2.2/1.1 (`Fig. 10d`) [165] · Li₀.₈Al 대 LGPS [166] · Li-In/Sn 대 LPSCl 접촉 유지 [167].
  - 인공 BI (`Fig. 10e–h`): "An ideal BI should combine high Li diffusivity, low electronic conductivity, sufficient fracture strain, and good interfacial adaptability". PEO-Ag 경사 SEI 로 i₀ 0.51 → 1.41 mA cm⁻² · D 4.2 → 13.1 × 10⁻¹² m² s⁻¹ [168]. `Fig. 10h` 는 "simulated rather than experimental cell data" (캡션 p.28).
  - 동적 조절 (p.26): 펄스 전류 · 온도 · 적층압 · 증착 용량 [66].
  - **무음극 셀** (p.26–28): "the initial current-collector|solid-electrolyte contact constitutes a PBI [24]" → 첫 충전에 CC\|Li · Li\|SE PBI 생성 → 박리 시 계면 분리 · void BI → 잉여 Li 가 없으므로 불균일 핵생성 · 불완전 박리 · 고립 Li 가 곧 Li 재고 손실이다 [24, 169]. 처방: lithiophilic 집전체 · 계면층 · 두께 변화 중 등각 접촉 · "sufficient but not excessive stack pressure" [119, 120, 129].
  - 복합 합금 음극 (p.28): Tan et al. carbon-free 99.9 wt.% micro-Si (Si/LixSi 가 전자 수송) → Si\|SE 반응 면적 축소 [47] · Huo et al. 3D Si\|LPSCl (분산 이온 접근 + 큰 반응 면적 · 균열) 대 2D (반응 면적 ↓ · 탈리튬화 공극) · 얇은 PPC PBI 로 접촉 유지 [43] · Whiteley et al. Si-in-Sn 혼합전도 기지 [143].
- **고체전해질** (§6.3 · p.28–31):
  - 조성 · 결함 공학 (`Fig. 11a`). **BI 고유 효과 판정 기준** (p.28, Q2 ③). LLTO: 재구성 코어는 Li 고갈, 인접 SCL 은 Li 부화 (3c 틈새) (`Fig. 11b`) [28]. → "the high boundary resistance should not be simply attributed to carrier depletion within the space-charge layer; rather, the principal challenge is to restore Li occupancy and accessible migration sites within the grain-boundary core". 그 원리로 LiGaO₂ 를 LLZO BI 에 넣었다 [55].
  - 기계 · 공정성 (p.28–30): 반응 첨가제 → 소결 중 GB 기능상 석출 · 표면막 소둔 → 근표면 · GB 불균일 도핑 [174]. Li₃BO₃ 젖음 → 비정질 붕산 BI → σ 3.25 → 5.47 × 10⁻⁴ S cm⁻¹ (`Fig. 11c` · 50 µm ‡) [175] · 소결 온도 ↓ · 밀도 ↑ [176, 177]. ZrO₂ BI → 기공 ↓ · 전자 포획 ↓ · 입계 → 입내 파괴 · K₁c 1.15 → 1.27 MPa m^1/2 (disk compact tension · `Fig. 11d`) [35, 56]. `Fig. 11d` ‡: 하중 (N) 대 변위 (mm) 두 곡선 · 최대 하중 둘 다 ≈ 28–30 N · 파단 변위 ≈ 0.18 · ≈ 0.33 mm. 범례 색 ↔ 시료 대응과 도식의 소결 조건 글자는 해상도로 확인하지 못했다 [미확인].
  - **다기능 BI** (p.30): LYO garnet — 압입 파괴인성 ∼ 4.3 MPa m^1/2 · CCD 0.74 → 2.76 mA cm⁻² (30 °C · 1 MPa) · σ (25 °C) 0.77 → 0.98 × 10⁻³ S cm⁻¹ · 낮은 전자전도 유지 · **150 µm · 5.29 cm² 소결막 → Li\|LiCoO₂ 파우치** [74]. 공기 노출 Li₂CO₃ [58, 102] · 압축이 남긴 입자 간 틈 = void BI · 잔류 기공 ↔ 낮은 파괴저항 [35].
  - 벌크 안 기능성 BI (p.30): 단일상 고분자 전해질에서 내부 상경계를 없애 Li 침투를 억제했다 [178]. 요건은 "ionically conductive, electronically insulating, chemically self-limiting, and mechanically stable" 이다. **DPF** → 얇은 비정질 LiF-LixPyOzFi BI (`Fig. 11e`) — CE ≈ 99.7 % (1000 cyc) vs 처리 안 한 LPSCl ≈ 97 % · 곧 단락 · CCD > 3.4 mA cm⁻² (RT · ≈ 2.5 MPa) · 풀셀 ≈ 600 cyc · 7.1 mAh cm⁻² · 0.1 C · 30 °C · 2.5 MPa · CE > 99.9 % · cyc 350 에서 ≈ 70 % [59]. "…although the individual contribution of each region remains unresolved." **LPSCF-LiF** (Li₅.₄PS₄.₄Cl₁.₄F₀.₂-0.2LiF) — 양극 · Li 계면 · "internal GBs" 동시 안정화 · 3.0 mAh cm⁻² 파우치 350 cyc 85 % · 5.4 mAh cm⁻² 409 Wh kg⁻¹ [179]. 원문: "In both cases, 2.5 MPa represents a system-specific low-pressure operating condition enabled by the stabilized interphases, rather than a universal optimum stack pressure."
  - `Fig. 11e` 도식 ‡: "Electrophile, DPF (3.15 V)" 로 읽힌다. LPSC · NMC 옆 전위 글자는 해상도로 확인하지 못했다 [미확인].
  - 전극\|SE 기능성 PBI (p.31): "In this context, reaction-derived BIs are not intrinsically detrimental; their function depends on whether they remain spatially confined or self-limiting and whether their properties match the local electrochemical requirements." TiS₂ → 비정질 Li-Ti-P-S 혼합전도 BI (황 전극\|SE · `Fig. 11g`) [170] · 음이온 교환 불소화 할로겐화물 · sulfide → LiF 부화 자기제한 상간 → Li-rich 산화물 5.0 V [180] · UHS 혼합 → LPSCl · LPSBr 의 할로겐 편석 → 리튬 할로겐화물 부화 상간 → "nearly complete active-material utilization" (값 [미확인] · `Fig. 11h` Cl/P · Br/P 비 막대는 ‡ 해상도로 읽지 못함) [29].

**`Table 4` (p.31 · PDF 글)** — §3e 표에 모두 옮겼다. 표 제목 "Test conditions and reporting bases" 가 말하듯 CCD 사례마다 온도 (RT · 30 °C) · 적층압 (미보고 · 1 · 2.5 MPa) · 계단 (0.05 · 0.1 mA cm⁻²) · 반주기 (0.5 · 1 h) · 전극 (Li · Li(1% Mg)) 이 다르다. **CCD 끼리 직접 비교할 수 없다.**

### 5.10 전망 (§7 · p.31–33)

- "we propose that BIs should instead be considered independent design targets" (p.31). SEI · CEI 공학이 액체 전지 설계를 바꿨듯 BI 공학이 고체 전기화학계의 기본 설계 원리가 될 것이라고 한다 [182–185].
- 과제 1 — **묻혀 있음 · 3D 망** (p.32): Li⁺ 가 BI 를 거듭 건넌다. 이온 수송을 끊지 않는 초박 · 균일 · 연속 BI 가 필요하다. "Conventional coating strategies are often ineffective because they cannot uniformly penetrate interconnected grain-boundary networks and may instead introduce transport-blocking layers [188–190]." → 자기제한 · in situ 전략이 필요하다 (예: 환원성 친전자체 ∼ 20 nm LixPyOzFi → 압축 후 기능성 PBI 망 [59]).
- 과제 2 — BI 화학별 Li⁺ 수송 이해 (SEI 연구 유비) [20, 56] · BI 기계 성질 [74].
- 과제 3 — 분석: 묻힌 계면 [24] · 수 nm 크기 대 입자 · 전극 규모 영향 [191] · operando · 비파괴.
- "conventional trial-and-error approaches alone are unlikely to establish predictive design principles [192]" → ML + 다중 모드 분석 + 제1원리 + 다중 척도 시뮬.
- **예측 설계의 다섯 과제** (p.32): ① 구조 · 화학 · 이온 · 전자 · 기계 성질과 부품별 성능의 정량 관계 ② 화학 · 공정 → 초기 조성 · 구조 · 분포 예측 ③ 결합 구동력 아래 진화 예측 (기능성 → 해로움 전환 조건) ④ 개별 BI → 이질 망 → 셀 성능 · 파괴 연결 ⑤ 목표 기능 → 조성 · 상간 화학 · 제조 조건의 역설계.
- SSB 밖으로: 양성자 세라믹 셀의 산 처리가 계면 저항을 낮춰 350 °C 까지 운전 [194] · 연료전지 · 전해조 [195].

---

## 6. 기전 종합 — 관측 · 계산 · 저자 해석 가르기 (읽는 목적 Q3)

| 주장 | 근거 종류 | 원문 표현 (쪽) | 판정 |
|---|---|---|---|
| GB 가 흔한 것은 GB 에너지가 표면에너지보다 낮기 때문이다 | 계산 (GB 에너지) + 저자 인과 | "These values are substantially lower than the corresponding surface energies, explaining the ubiquitous presence of GBs" (p.5) | 표면에너지 값이 없다. 인과는 열역학 상식 수준이고, 리뷰 안에서는 검증되지 않는다 |
| GB 는 Y 편석 → La-Y-O 상간으로 진화한다 | 실험 (in situ TEM) | "providing direct spatial evidence of boundary-localized phase formation" (p.6) | 관측. `Fig. 2c,d` 로 상간 존재는 보이나 두께는 읽을 수 없다 |
| UHS 혼합이 국소 가열 · 전단으로 Cl 을 편석시킨다 | 실험 (EDS · EELS · HRTEM) + 제안된 기전 | "Localized heating and shear during mixing were proposed to drive this segregation" (p.9) | 관측 = LiCl 부화 · 기전 = 제안 (저자가 hedge 함) |
| 자유부피 ↔ Li 편석 | MD 상관 | "directly demonstrating the relationship between free volume and Li segregation" (p.10) | 계산 상관을 'directly demonstrating' 으로 과장했다 |
| Ta-LLZO 전도도 결손의 대부분은 Ea 가 아니라 캐리어 재분포 때문이다 | 실험값 + 리뷰 산술 + 해석 | "indicating that the much larger conductivity deficit also arises from space-charge-induced carrier redistribution and a reduced local population of mobile Li vacancies" (p.10) | 산술은 맞다 (1.81 · 남는 17.9 배 [카드 산술]). '캐리어 재분포' 는 해석이다 — 남는 인자에는 경로 기하 · 전지수 인자도 섞인다 |
| sulfide · 할로겐화물 BI 는 약한 차단이다 | 계산 [44] (β-Li₃PS₄ · Li₃InCl₆) | "comparatively weaker transport resistance in sulfide and halide BIs" (p.10) · "because the local atomic environments near the interface remain similar to those of the bulk phase" (p.12) | 계산 관측 + 저자 인과 설명. 아지로다이트 값은 없다 |
| PEGDME 가 BI 전자전도도를 조절한다 | 실험 (펠릿 σₑ) | "These results directly demonstrate that BI electronic conductivity can be regulated" (p.15) | 잰 것은 펠릿 σₑ 다. 'BI' 전자전도도라는 귀속은 해석이다 (리뷰 자신의 p.10 규칙 '국소 전류 ≠ 절대 BI 값' 과 결이 같은 문제) |
| LLZO GB 결함 상태가 CBM 쪽으로 이동해 전자 수송을 돕는다 | 계산 [105, 106] | "the partial density of states … exhibits defect states shifted toward the conduction-band minimum" (p.15) | 계산 관측. 그림은 charge density 다 (§14) |
| GB 국소 탄성 ~50 % ↓ → 변형 국재 | 계산 [54] | "atomistic simulations revealed …" (p.16) | 물질 미기재. 계산 관측 + 기능 해석 |
| Na BI 가 낮은 항복강도로 응력을 균질화한다 | 실험 + 모델 [119] | "Owing to its lower yield strength, Na redistributes along the interface and homogenizes local stress concentrations" (p.17) | 인과 서술. 리뷰 안 근거는 `Fig. 6f,g` (모델) |
| 적층압 증가가 Li 가 찬 균열을 더 민다 | 파괴역학 FE [129] | "Increasing the applied stack pressure from 0 to 7 MPa further raises the J-integral" (p.19) | 계산 관측. ‡ 그림에서 압력 효과는 작다 |
| BI 결함이 고유 핵생성 자리다 | 실험 (2 축 압축) [90] | "confirming BI-associated defects as intrinsic nucleation sites" (p.19–20) | 관측이지만 'intrinsic' 은 일반화다 (garnet 한 계) |
| 전기화학 반응 · 기계 손상이 BI 에서 서로 강화한다 | 여러 사례 종합 | "mutually reinforcing processes rather than independent failure mechanisms" (p.20) | 해석 (종합 틀) |
| Si/LPSCl 에서 상간 성장 · 균열 · 수송 열화가 협동 진화한다 | 실험 [43] | "These observations demonstrate …" (p.21) | 관측 + 'demonstrate' 강조 |
| 기능성 BI 가 성능을 올린다 (DPF · LPSCF · LYO · ZrO₂ · LiAlO₂ …) | 실험 | — (p.28–31) | 관측은 '처리 → 성능' 이다. **BI 가 원인이라는 공간 분해 증거**는 리뷰가 사례마다 제시하지 않고, DPF 는 스스로 "unresolved" 라 쓴다 |
| BI 공학이 SEI 공학처럼 근본 설계 원리가 될 것이다 | 전망 | "rational BI engineering is poised to become a fundamental design principle" (p.32) | 주장 (예측) |

**요약 (Q3)**: '결함 → 설계 요소' 의 **존재 증명**은 실험 사례들이 한다 — 처리를 하면 성능 · 성질이 좋아지고, 경계에 새 상 · 편석이 보인다. **계산은 결함 쪽 정량화**와 **기전 도식**을 맡는다. 리뷰 자신이 세운 판정 기준 (p.28 boundary-resolved 증거) 을 인용 사례에 하나씩 적용해 보이지는 않는다.

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조 (문헌 값 = 소환값 · 우리 값 = [D] · 계 간 상대 비교로만)

| 항목 | 이 논문 (소환값) | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 이온전도 — GB 벌칙 | β-Li₃PS₄ Σ3 · Σ5: ΔEa 0.03 · 0.07 eV · Li₃InCl₆ 0.03 · 0.07 · Li₃OCl 0.21 · 0.18 (계산 [44] · `Fig. 4d`) | comp1 · modelc **bulk** Ea 0.253 · 0.224 eV (MLIP-MD UMA-s-1p1 · 온도당 단일 궤적) · GB · PBI 값 없음 | **다른 물질 · 다른 방법** — 직접 비교 금지. 우리 Ea 는 리뷰 틀의 'grain interior' 분모일 뿐이다. 참고로 우리 조성 효과 ΔEa 0.029 eV (comp1 → modelc) 는 β-Li₃PS₄ GB 벌칙의 하한 (0.03 eV) 과 같은 크기다 ([카드 산술] 300 K · 같은 전지수 인자 가정 시 둘 다 ≈ 3 배). → 실제 펠릿에서 조성 효과를 말하려면 경계 기여가 같은 크기로 겹칠 수 있음을 밝혀야 한다 |
| 전기화학 창 | LPSCl · LGPS "∼1.1 to 2.2 V" ([79] · 방법 미기재 · p.7) | 환원 한계 1.717 V · 산화 onset 2.256 V (창 0.539 V · grand-potential · GG 상 집합) | 출처 · 방법 · 상 집합이 리뷰에 없다 → **'일치' · '불일치' 를 쓰지 않는다.** 하한 1.1 vs 1.717 의 ≈ 0.6 V 차는 정의 차일 수 있다 ([D] 2026-09-22 정정 참조). 상한 2.2 vs 2.256 이 비슷한 것도 근거 없이 일치로 쓰지 않는다 ([D] 산화 한 변은 열려 있음) |
| 산화 산물 | LiCl 부화 BI (UHS 혼합 [29] · GaCl₃/InCl₃ [113]) · LiCl = 전자 절연 BI 상 [103] · sulfide 산화 → "halide-rich decomposition products" [126] | onset 반응 Li₆PS₅Cl → Li₃PS₄ + LiCl + S + 2Li⁺ + 2e⁻ (comp1) · modelc 는 1.6 LiCl | **정성적으로 같은 방향** (LiCl 이 CAM\|SE PBI 산물). 두께 · 연속성 · 전자 차단은 우리도 리뷰도 정량하지 않는다 |
| 기계 | GB 국소 탄성 ≈ 50 % ↓ ([54] · 물질 미기재) · MD LLZO 인장 GPa 단위 [56] | bulk E_VRH 22.06 · 27.66 GPa · B₀ 26.23 · 21.71 GPa (relaxed-ion · PBE) | 우리는 bulk 만 있다. GB · PBI 국소 탄성 · 파괴에너지는 없다. functional · 이완 처리가 다르면 E 가 크게 흔들린다 ([D] 주의) |
| 전자구조 | LLZO GB 약 절반이 gap ≈ 1–3 eV [108] · GB 결함 상태가 CBM 쪽 [106] | bulk PBE gap 2.066 · 2.099 eV (fixed-occ nscf) | 다른 물질 · PBE 과소평가 → 'wide-gap' 수준만 말한다. GB 국소 gap 상태는 계산하지 않았다 |
| 조성 | LPSCF = **Li₅.₄PS₄.₄Cl₁.₄F₀.₂**-0.2LiF [179] | modelc = **Li₅.₄PS₄.₄Cl₁.₆** | [카드 산술] 전하 5.4 + 5 = 10.4 = 2 × 4.4 + 1.4 + 0.2 ✓ · 할로겐 합 1.6 같음 → **modelc 에서 Cl 0.2 를 F 로 바꾼 조성**. 그 논문의 셀 성능 (85 % · 409 Wh kg⁻¹) 은 소환값이며 우리 값과 섞지 않는다 |
| 점착 (W_ad) | W_ad · work of separation 언급 0 · 'adhesion' 은 정성 (p.23 · p.25) · 파괴에너지 비 Γ_GB/Γ_grain 0.20–0.33 (LLZTO · phase-field 역산 [88]) | W_ad 계산은 있으나 [D] 에 값이 없다 → 싣지 않음 | 같은 J m⁻² 라도 **다른 양**이다 — W_ad (날카로운 이상 계면) 대 Γ (유효 파괴에너지 · 소성 · 경로 포함) 대 γ_GB (경계 과잉에너지) |

### 7b. 🔑 우리 계산을 BI 분류 어디에 놓나 (읽는 목적 Q5)

| 우리 계산 | BI 분류 (기원 × 상태 × 위치) | 원문이 그 칸에 요구하는 기술자 | 우리 계산이 주는 것 / 못 주는 것 |
|---|---|---|---|
| **W_ad** (Li\|LPSCl · 계면층\|LPSCl 등 slab) | **PBI** · anode\|SE (`Table 1` 5 행) 또는 무음극 초기 CC\|SE PBI (p.26–28) · 상태 = **반응 · 진화 전 '날카로운 접촉'** — "Fabrication establishes the boundary state present before the first cycle" (p.7) | 기계: BI fracture energy (J m⁻²) · 접촉 유지 · 박리 (Table 1 "Debonding and contact loss" / "Contact retention") | 주는 것: 이상 계면의 분리 일 (무두께 · 무소성) = 압축 · DEM 에서 틈이 닫힐지 남을지 (void BI 의 씨앗) 를 정하는 입력. 못 주는 것: 유한 폭 · 반응층 · 시간 진화 · Γ (유효 파괴에너지). 리뷰 틀로 보면 우리 W_ad 는 '기하 경계' 수준이다 — 리뷰가 '불충분' 하다고 하는 바로 그 단계다 |
| **SEI** (환원 쪽 grand-potential · 환원 한계 1.717 V) | **reaction-product PBI** · anode\|SE (`Table 1` 5 행 · 해로움: "Reduction instability … drive reaction-layer growth" / 기능성: "Thermodynamic reaction driving forces combined with kinetic self-limitation") · SEI 는 "may fall into the PBI framework" (p.2) | 이온 투과성 · 전자 차단 · 자기제한 두께 · 유연성 | 주는 것: **열역학 구동력** (어느 전위에서 · 어떤 산물). 못 주는 것: 자기제한 (동역학) · 산물층의 이온 · 전자 수송 · 기계. → 리뷰의 '기능성 PBI' 조건 중 절반만 |
| **CEI** (산화 onset 2.256 V · S-limited · 층 ①) | **reaction-product PBI** · CAM\|SE (`Table 1` 4 행: "Chemical-potential mismatch and SE instability drive interdiffusion and oxidative decomposition") · CEI 도 PBI (p.2) | 이온 차단 · 전자 누설 · 저항 성장 · 박리 (해로움) / 자기제한 · 국소 · 얇음 (기능성) | 주는 것: 분해 시작 전위 · 산물 (Li₃PS₄ · LiCl · S). 못 주는 것: 산물층이 'self-limiting' 인지 · 이온전도 · 전자전도 · 두께 성장 → 리뷰의 기능성 판정에 필요한 양 |
| **GB** ([D] 값 없음 · 계획 · 진행 여부는 메인 세션 확인) | **GBI in SE** (`Table 1` 3 행) | boundary excess energy (J m⁻²) · ΔEa · V_Li 편석 · 공간전하 · 국소 탄성 · gap 내 상태 | 우리 MLIP (UMA) 로 Σ 경계의 γ_GB · ΔEa · 국소 C_ij 를 낼 수 있다 (§7c). ⚠ **압착 아지로다이트 펠릿의 입자 접촉은 리뷰 기준 (p.7) 으로 GBI 가 아니라 PBI 다** — "A contact that remains dominated by incomplete bonding, residual surface-derived structure, or porosity, without a persistent crystallographic discontinuity, remains a PBI." Σ-GB 계산 ([44] 포함) 을 냉간 압착 펠릿 성질로 옮길 때 이 구분을 밝혀야 한다 |
| **bulk Ea · D · C_ij · gap · ICOHP** | 'grain interior' | 모든 'BI-to-grain-interior' 비 (σ 비 · 탄성률 비 · Γ 비) 의 **분모** | 분모는 우리가 이미 갖고 있다. 분자 (BI 쪽) 는 아직 없다 |

### 7c. 우리가 계산으로 답할 수 있는 이 리뷰의 빈칸 (제안 · 계산 안 함)

1. **아지로다이트 Σ3 · Σ5 GB 의 γ_GB · ΔEa** — `Table 2` 의 sulfide 자리는 β-Li₃PS₄ 묶음뿐이다. comp1 · modelc 에서 MLIP-MD 로 ΔEa 를 내면 우리 조성 효과 (0.029 eV) 와 같은 척도에서 비교할 수 있다. 멀티시드 필요 ([D]: 단일 궤적 주의).
2. **같은 계의 PBI (표면끼리 압착 접촉) vs GBI (결정학적 Σ 경계)** — 리뷰가 p.7 에 기준만 세우고 정량하지 않은 구분이다. W_sep(PBI 접촉) 대 W_sep(GB) = 2γ_s − γ_GB 비교 (γ_s 는 리뷰에 값이 없음).
3. **LiCl\|LPSCl 계면** — 리뷰가 '전자 절연 기능성 BI' 로 꼽는 LiCl ([103] · [113] · [29]) 과 우리 산화 산물이 겹친다. W_ad · 밴드 정렬 · 계면 Li 이동 장벽.
4. **F 치환 modelc** (Li₅.₄PS₄.₄Cl₁.₄F₀.₂) — [179] 조성과 같은 Li · P · S 계수. bulk Ea · C_ij · ESW 의 Cl → F 효과.
5. **GB 국소 탄성 · 파괴** — `Fig. 6b` 의 '~50 % 연화' 가 sulfide 에서도 성립하는지. DEM 의 입자 간 결합 강도 입력과 연결된다.

---

## 8. DFT / 계산 방법 ★

**리뷰 자체의 계산은 없다.** 인용 계산의 방법 정보는 아래가 전부다 (원문이 밝힌 것만).

- **code / version**: 원문에 없음 (인용 계산 전부).
- **functional + vdW**: 원문에 없음.
- **pseudo / PAW**: 원문에 없음.
- **k-points / ecut / supercell / nat**: 원문에 없음. 그림 단서만 있다 — `Fig. 2b` 법선 폭 ≈ 45 Å · GB 상자 ≈ 15 Å [판독] · `Fig. 6b` 주기 쌍결정 (z ≈ 0 · 0.5) ‡.
- **DFT+U**: 원문에 없음.
- **AIMD / MD**: "Molecular dynamics simulations of LLZO GBs" (p.9) · You et al. MD (공동 분율 · 인장 · p.10) · simulated annealing MD (Fe-Si · 비전지 · p.7). 앙상블 · 온도 · 시간 · 힘장은 원문에 없음.
- **MLIP**: 언급 없음 (p.32 의 "machine learning" 은 일반 전망).
- **무질서 처리**: 원문에 없음. LLZO · 아지로다이트처럼 Li · 음이온 무질서가 있는 계의 GB 모델을 어떻게 만들었는지 언급이 없다.
- **방법 이름만 나오는 계산 목록**:

| 계산 | 대상 | 원문 표현 | 쪽 · ref |
|---|---|---|---|
| γ-surface DFT · simulated-annealing MD | Fe-Si Σ9 (비전지) | "DFT calculations based on the γ-surface approach and molecular dynamics (MD) simulations using simulated annealing" | p.7 · [81] |
| GB 형성에너지 | Li₃OCl · Li₂OHCl · Li₃PS₄ · Li₃InCl₆ · LLTO · LLZO | "First-principles calculations" | p.5 · p.10 · [44, 45, 70, 71] |
| GB vs bulk Ea | Li₃OCl · β-Li₃PS₄ · Li₃InCl₆ | "Calculated values for representative Σ3/Σ5 boundary models" | `Table 2` · `Fig. 4d` · [44] |
| V_Li 상대 형성에너지 · 전기적 폭 | Ta-LLZO Σ5(120) | "Experiments and simulations by Chu et al." | p.10 · [73] |
| 공동 분율 · 인장 | LLZO | MD (You et al.) | p.10 · `Fig. 4e` · [56] |
| 국소 탄성 | 물질 미기재 | "atomistic simulations" | p.16 · `Fig. 6b` · [54] |
| 과잉 전자 국재 · 결함 상태 | LLZO | "First-principles calculations" | p.15 · [105, 106] |
| GB 밴드갭 1–3 eV | LLZO | "reported" (방법 미기재) | p.19 · [108] |
| 파괴에너지 역산 | LLZTO | "phase-field inverse modeling" | p.12 · `Fig. 4f` · [88] |
| J-integral | Li 찬 균열 | "Fracture-mechanics analysis" | p.19 · `Fig. 7d` · [129] |
| 국소 리튬화 · 균열 | GB 망 | "mesoscale simulations" | p.20 · `Fig. 7g,h` · [133, 134] |
| Li 증착 형상 | PEO 계 | "Time-dependent simulations" | p.26 · `Fig. 10h` · [168] |
| Na 계면 형태 형성 | Li-Na \| SSE | (모델 그림) | p.17 · `Fig. 6f,g` · [119] |

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나 · 본/안 본) | 우리 활용 |
|---|---|---|
| 1 | **본 그림 (크롭)** · 셀 단면 + BI 위치 (양극 GBI · 음극 GBI · SSE GBI · 양극\|SSE PBI · 음극\|SSE PBI) · 해로운 BI (균열 = void · 차단층 = reaction-product · 덴드라이트 = metal) → 기능성 BI (이온 전도 · 응력 완화 · 덴드라이트 억제) | 우리 W_ad · SEI · CEI · GB 계산을 위치에 매핑하는 도식 (§7b) · 발표 개념 그림 참고 |
| 2a | **본 그림** · GBI 형성 4 단계 (질서 → 충돌 θ → 재구성 → GBI) | GB 모델링 개념 |
| 2b | **본 그림** · Ta-LLZO Σ5(120) GB 구조 · 눈금 0 · 7.5 · 15 Å · GB 상자 ≈ 15 Å · 모델 ≈ 45 Å [판독] | 우리 GB 슬래브 크기의 비교 기준 (원자 수는 [미확인]) |
| 2c,d | **본 그림** · LLYZTO–1 wt% YSZ 소둔 전후 TEM · LYO 상간 · 'Tight connected interface' (100 nm) | 기능성 GBI 사례 |
| 2e | **본 그림** · PBI 형성 (분리 → 접촉 · 반응 → PBI 망) | 압착 · DEM 의 '접촉 → PBI' 개념 |
| 2f,g | **본 그림** · S/LPSCl/C UHS 혼합 입자 · Cl 테두리 부화 · EDS 선분석 (가장자리 붉은 선 ≈ 60 · 40–45 at% · 범례 없음) | 아지로다이트 PBI 에서 LiCl 형성 — 우리 산화 산물 LiCl 과 연결 |
| 3a,b | 안 봄 · Fe-Si Σ9 (비전지) DFT γ-surface vs MD 예측 구조 | 방법 예시일 뿐 |
| 3c | 안 봄 · Au 촉매 GB (비전지) | — |
| 3d,e | 안 봄 · Se/LPSCl/C 의 LiCl 부화 계면 · HRTEM/FFT (LiCl (111) · Se (100)) ‡ | LiCl\|아지로다이트 계면 계산 동기 |
| 3f | 안 봄 · Al-HCGB-Li EBSD · Al 편석 | — |
| 3g,h | 안 봄 · LLTO GB EELS · Li-K 세기 8.07 → 18.87 (그림 글자 ‡) · SCL ≈ 40 nm | '코어 고갈 + SCL 부화' 의 대표 측정 |
| 4a | **본 그림** · Ta-LLZO KPFM 형상 (0–0.70 µm) · CPD (−0.35 ~ −0.08 V · GB 가 더 음) · 전기장 (0–3.70 MV m⁻¹) | [카드 산술] 0.15 V / 5.24 nm ≈ 29 MV m⁻¹ — KPFM 은 장을 평균으로 뭉갠다 |
| 4b | **본 그림** · Arrhenius (bulk 0.418 · GB 0.433 eV · 30×) · 전기적 GB 폭 6.5 → 5.24 nm (233 → 293 K) · \|φ(0)\| 0.123 → 0.150 V | '기하 정규화 GB 전도도' 의 모범 — 우리 GB Ea 를 낼 때 같은 형식으로 |
| 4c | **본 그림** · Li K-edge EELS GB 1–4 (20.2 · 19.1 · 13.9 · 7.10 % 결손) | 평균 15.1 % vs 본문 14.8 ± 4.66 % (§14) |
| 4d | **본 그림** · Li₃OCl · β-Li₃PS₄ · Li₃InCl₆ 의 bulk vs Σ3 · Σ5 Arrhenius (계산 [44]) · Li₃InCl₆ 는 고온에서 GB 가 bulk 위 | sulfide GB 벌칙 0.03–0.07 eV — 우리 GB 계산의 1 차 비교 대상 (다른 물질) |
| 4e | **본 그림** · MD LLZO 결정질 GB (≈ 5.0 GPa at 7.8 % 후 급락) vs 비정질 (≈ 4.5 GPa · 15 % 까지) | GB 비정질화의 기계 효과 · MD 인장 프로토콜 참고 |
| 4f | **본 그림** · phase-field 입계/입내 위상도 (입사각 × Γ 비 · 실험점 (52°, 3.3) · (87°, 4.9)) · 편향 전후 0.45 → 0.337 GPa | Γ_GB/Γ_grain 0.20–0.33 — 우리 W_sep 비와 단위만 같고 정의가 다름 |
| 5a–d | 안 봄 · 공간전하 시나리오 · CaF₂–BaF₂ · LiI–Al₂O₃ (모델계) · NCM\|LPSCl 산화 BI | — |
| 5e | 안 봄 · Σ3(112) GB partial charge density (캡션) — 본문은 pDOS | GB 결함 상태 계산의 그림 형식 |
| 5f–h | 안 봄 · LLZO 전자 전달 모델 · LiAlO₂-LLCZN 정상전류 ‡ | — |
| 5i | 안 봄 · PEGDME-LPSCl σₑ 57.9 → 2.2 × 10⁻⁹ ‡ | 아지로다이트 입자 경계 전자 절연의 실험 기준 |
| 6a | 안 봄 · Au 4D-STEM 변형 (비전지) | — |
| 6b | 안 봄 · GB 국소 탄성 ≈ 40 → 20 GPa ‡ (물질 미기재) | 우리 GB 국소 C_ij 계산 형식 참고 |
| 6c,d | 안 봄 · Ag⁺-LLZO 압입 균열 개시 하중 ‡ | — |
| 6e–g | 안 봄 · Li-Na 계면 자기조절 (0.5 mA cm⁻² · w/L = 0.3) | 무음극 · 저압 계면의 기계 기전 |
| 7a,b | 안 봄 · LLZTO GB 부반응 · 복합 양극 C/SE/CAM 상간 | — |
| 7c,d | 안 봄 · Li 찬 균열 · J-integral (길이 · 전류 · 0 · 1 · 7 MPa · 문턱 ≈ 15 N m⁻¹ ‡) | 적층압 비단조성 |
| 7e,f | 안 봄 · ⁷Li MRI 내부 Li · 4 단계 (0.1 mA cm⁻²) | — |
| 7g,h | 안 봄 · mesoscale GB 리튬화 · 손상 | — |
| 7i | 안 봄 · Ni-rich 양극 균열 · 용량 손실 분해 ‡ | — |
| 7j | 안 봄 · NCM622\|LPSCl 불균일 반응 · 기공 | CEI (우리 산화 onset) 의 미세구조 결과 |
| 7k,l | 안 봄 · Si/LPSCl 균열 · 100 cyc 21.6 % | — |
| 8 | 안 봄 · 분석법 도구상자 (영상 · 회절 · 분광) | 분석 대응표 (`Table 3` 과 함께) |
| 9a–c | 안 봄 · 단결정화 · PC-85 vs SC-83 · 93.3 % (C/5 · 45 °C) | — |
| 9d–g | 안 봄 · LPSCl 침투 NCM811 · 율속 · GITT ‡ | — |
| 10a–c | 안 봄 · (110) LiMg 용융 소둔 · XRD · EBSD ‡ | — |
| 10d | 안 봄 · Li · LiMg · LiMgLa \| LLZTO 접촉 도식 | — |
| 10e–h | 안 봄 · 인공 BI · PEO/PEO-K/PEO-Ag Tafel · i₀ · D · 시뮬 (고분자계) | — |
| 11a,b | 안 봄 · 조성 · 결함 제어 · LLTO GB 코어 Li-K EELS | — |
| 11c,d | 안 봄 · LLZTO/Li₃BO₃ SEM · ZrO₂-LLZTO 하중–변위 ‡ | — |
| 11e | 안 봄 · DPF 친전자체 환원 · CE 99.7 % · 7.1 mAh cm⁻² 풀셀 ‡ | 아지로다이트 기능성 PBI 의 대표 사례 |
| 11f | 안 봄 · LPSCF-LiF 파우치 85 % (1 C · 3 mAh cm⁻² · 2.5 MPa) ‡ | modelc 의 F 치환 조성 — 조성 축 비교 후보 |
| 11g | 안 봄 · 이중상 Li-S (혼합전도 PBI) | — |
| 11h | 안 봄 · Se/LPSCl/C · Se/LPSBr/C 의 Cl/P · Br/P 비 (값 [미확인]) | 할로겐 편석 PBI |
| Table 1 | BI 5 종 × 해로움/기능성 · 기원 · 폭 · 수송 · 기계 · 공학 수단 (PDF 글) | 우리 계산 배치의 기준표 (§7b) |
| Table 2 | 정량 기술자 11 행 (경계 에너지 · 폭 · 전위 · σ 비 · Ea · σₑ · Γ 비) (PDF 글) | sulfide 행이 하나뿐 — 우리가 채울 수 있는 빈칸 |
| Table 3 | 분석법 ↔ 기술자 ↔ 증거 수준 (PDF 글) | 계산 결과에 증거 수준 표지를 붙일 때 참고 |
| Table 4 | 설계 사례의 시험 조건 (T · 압력 · 프로토콜 · 질량 기준) (PDF 글) | CCD · 셀 값을 인용할 때 조건을 같이 적는 형식 |

---

## 10. 비판 — 이 리뷰의 약한 곳 ★

1. **정의가 너무 넓어 반증 가능성이 약하다.** 거의 모든 내부 계면 · 결함 (균열 · 덴드라이트 · 반응물 · SEI · CEI · 기공) 이 BI 다. 리뷰 스스로도 경계를 일관되게 긋지 못한다. LiI\|Al₂O₃ 같은 이종 입자 접촉을 "do not involve BIs" (p.12) 라 했지만, 자기 정의 (p.2 · "initially discrete solid components") 로는 PBI 다. '유한 폭' 의 수치 문턱도 없다.
2. **증거가 산화물 (garnet LLZO) 에 치우쳤다.** `Table 2` 11 행 중 sulfide 는 묶음 1 행 (β-Li₃PS₄ ΔEa) 이다. `Table 3` 7 행은 모두 산화물이다. 아지로다이트는 기능성 설계 사례 (DPF · LPSCF · PEGDME · UHS) 에는 많이 나오지만 **정량 기술자에는 0** 이다.
3. **계산 방법 정보가 0 이다.** 범함수 · 포텐셜 · 셀 크기 · 원자 수 · 무질서 처리 · 통계 (경계 몇 개를 표본으로 삼았나) 가 하나도 없다. 계산 그림의 일부는 비전지 계 (`Fig. 3a–c` · `Fig. 6a`) 다. GB 모델링의 알려진 함정 (경계 구성 표본 · 유한 크기 · 무질서 Li 배치) 은 논하지 않는다.
4. **문헌 선정 · 가중 기준이 없고, 저자 자기 사례가 '대표 기능성 BI' 를 맡는다.** 저자 줄과 이름이 겹치는 [59] (DPF) · [74] (LYO) 가 §6.3 '다기능 BI' 의 핵심 예다. [74] 는 `Table 3` 의 유일한 기계 행이자 `Table 4` 의 CCD 행이기도 하다. 이해충돌 없음 선언은 있다. 그래도 사례 선택이 치우쳤을 가능성은 남는다 (동일인 여부 [미확인]).
5. **스스로 세운 판정 기준을 인용 사례에 적용하지 않는다.** 리뷰는 세 가지 기준을 세운다. p.28 의 'boundary-resolved 증거', p.10 의 'EIS 원호 · 국소 전류 ≠ BI 고유값', p.10 의 '정전위 · 밴드갭 변화 ≠ 전자 흐름' 이다. 그런데 사례 서술은 이 기준을 비켜 간다.
   - PEGDME 는 펠릿 σₑ 를 잰 결과인데 "BI electronic conductivity can be regulated" (p.15) 로 썼다.
   - LLZO GB 의 밴드갭 1–3 eV 에서 곧바로 "preferential pathways for electronic leakage" 를 끌어냈다 (p.19 · 밴드갭 기반 추론).
   - LPSCF 는 "internal GBs" 를 안정화했다고 쓴다 (p.30 · 공간 분해 증거 없음).
   - Li₃BO₃ 의 σ 증가 (×1.68) 는 같은 문단에서 밀도 · 소결 온도 변화와 함께 서술되는데, 둘을 갈라 내지 않는다.
6. **비전지 유비가 핵심 그림을 차지한다.** 해당 그림은 `Fig. 3a–c` · `Fig. 6a` · `Fig. 5b,c` · `Fig. 8a` 일부다. 원문이 이를 밝히고는 있다. 그러나 '구조 이질성' 절 (§2.2.1) 의 원자 분해 그림 3 개 (`Fig. 3a`, `3b`, `3c`) 는 모두 비전지 계다. 전지 재료에서 나온 원자 분해 구조 근거는 `Fig. 2b` (Ta-LLZO 모델) 와 LLTO HAADF (`Fig. 3g` · `Fig. 11b`) 정도다.
7. **같은 표에 다른 양이 섞인다.** `Table 2` 의 Ea 행을 보면 Ta-LLZO 는 실측 · 기하 정규화 cross-boundary 값이고, Li₃OCl 은 Σ 모델 GB 계산값이다 (경계에 평행한 경로인지 수직 경로인지 리뷰에 없음). 'Evidence scope' 칸이 있어 정직하지만, 독자가 행끼리 비교할 위험은 남는다. 파괴인성도 DCT K₁c 1.15 / 1.27 MPa m^1/2 와 압입 ∼ 4.3 MPa m^1/2 가 같은 쪽 (p.30) 에 함께 'fracture toughness' 로 나온다. [카드 산술] 4.3 / 1.27 = 3.4 배다. 같은 garnet 계에서 3 배 넘게 벌어지는 것은 방법 차를 시사한다 (내 해석 · 원문은 측정법 이름만 밝힘).
8. **인과 · 단정 어휘가 과장됐다.** "directly demonstrating" 은 MD 상관에 쓰였다 (p.10). "directly demonstrate" 는 펠릿 σₑ 에 쓰였다 (p.15). "confirming BI-associated defects as intrinsic nucleation sites" 는 garnet 한 계 · 한 실험에 근거한다 (p.19–20). "explaining the ubiquitous presence of GBs" 는 표면에너지 값 없이 썼다 (p.5).
9. **적층압 서술과 그림이 어긋나 보인다 (‡).** p.19 는 "Increasing the applied stack pressure from 0 to 7 MPa further raises the J-integral, allowing it to exceed the critical fracture threshold of the solid electrolyte." 라고 쓴다. 그러나 `Fig. 7d` 쪽 그림에서 0 · 1 · 7 MPa 곡선은 거의 겹친다. 문턱 교차는 덴드라이트 길이 (≈ 115–120 µm) 와 전류가 정하는 것으로 보인다. 크롭으로 대조해야 한다.
10. **PBI/GBI 기준과 실제 자료가 어긋난다.** p.7 은 냉간 압착 sulfide 접촉을 PBI 로 정의한다. 그런데 sulfide 정량값은 Σ-GB 계산 ([44]) 하나뿐이다. `Table 1` 은 'GBIs/PBIs in SEs' 를 한 행으로 묶는다. 압착 아지로다이트의 PBI 기술자 (접촉 면적 분율 · 잔류 틈 · 접촉 저항 · 접촉 neck 구조) 는 0 개다.
11. **'동역학 진화' 를 정의의 핵심으로 내세우면서 시간 기술자가 없다.** 두께 성장률 · 반응 속도 상수 · 자기제한 두께 같은 진화 기술자가 `Table 2` 에 하나도 없다. 'self-limiting' 은 기능성 판정의 핵심어 (`Table 1` · p.30 · p.31) 인데 정량 기준이 없다.
12. **기능성/해로움 판정이 결과로 정의된다.** 기능성 = 필요한 기능을 유지 · 향상, 해로움 = 주된 손실을 도입 · 증폭 (p.24) 이다. 사후 판정으로는 쓸 수 있지만 사전 예측 기준은 아니다. 저자도 Outlook 에서 이를 예측 과제 ① · ③ 으로 남긴다 (p.32).
13. **옮겨 적은 수치를 리뷰만으로 확인할 수 없다.** 리뷰의 값은 모두 1 차 문헌에서 옮겼다. `Fig. 4c` 의 네 값 평균이 본문 값과 다른 것처럼 (§14 ①), 옮김 · 요약 과정의 차이를 리뷰 안에서는 가릴 수 없다.
14. **판권 제약이 있다.** OA 가 아니며, 그림 대부분이 "Reproduced with permission" 이다. 우리 발표 · 원고에 그림을 재사용하려면 1 차 출판사 허락이 필요하다.

---

## 11. Post-processing — 원문이 쓴 분석 · 우리가 한 판독

**리뷰 자체**: 새 후처리는 없다. 본문 산술은 p.10 의 한 곳뿐이다. ΔEa 0.015 eV 를 293 K · 같은 전지수 인자 가정으로 ≈ 1.8 배로 환산했다.

**인용 연구의 분석법 (원문이 밝힌 것만)**:

| 분석 | 무엇을 · 어떻게 | 출처 · 위치 |
|---|---|---|
| 기하 정규화 GB 전도도 | 온도 의존 EIS (233–293 K) · 3 R-Q 등가회로 (grain · GB · Li\|LLZO) · 커패시턴스로 배정 (bulk ~10⁻¹¹ F · BI ~10⁻⁸ F) · 전기적 GB 폭 δ_gb 로 정규화 · ln(σT) 대 1000/T Arrhenius | [73] · p.10 · p.24 · `Fig. 4b` · `Table 3` |
| Li K-edge EELS 정량 | 55–67 eV 적분 면적의 bulk/GB 비 → 'x % less Li⁺' | [73] · `Fig. 4` 캡션 p.11 |
| 정규화 Li-K 프로필 | I_Li-K 를 La 신호로 정규화 (축 라벨 ‡) · GB 코어로부터의 거리 함수 · 지수형 맞춤 (붉은 선 ‡) | [28] · `Fig. 3h` ‡ |
| KPFM | CPD 맵 → 국소 전기장 맵 · GB–grain 전위 대비 | [73] · [31] · `Fig. 4a` |
| PF-TUNA | 국소 전류 맵 (절대 BI 전도도로 환산하지 않음) | [89] · p.10 |
| phase-field 역모델 | 균열 경로 통계 (입계/입내 · 편향각) 를 시뮬 위상도와 맞춰 Γ_GB/Γ_grain 추정 | [88] · p.12 · `Fig. 4f` |
| J-integral | Li 가 찬 균열 끝 구동력 대 덴드라이트 길이 · 전류 · 적층압 · 문턱과 비교 | [129] · p.19 · `Fig. 7d` |
| MD 인장 | 결정질 vs 비정질 GB LLZO 응력–변형 (0–20 %) | [56] · `Fig. 4e` |
| Arrhenius (계산) | Σ3 · Σ5 모델 GB vs bulk log σ 대 1000/T | [44] · `Fig. 4d` |
| 용량 손실 분해 | 표면 반응 · isolation · detachment 비율 (Ni 함량별) | [76] · `Fig. 7i` ‡ |
| 깊이 분해 MRI | 층별 정규화 금속 Li 신호 대 시간 | [131] · `Fig. 7f` ‡ |

**우리가 한 판독 (이 digest)**:
- **크롭으로 본 그림** (`Fig. 1` · `Fig. 2` · `Fig. 4`): 축은 가장 가까운 두 눈금 사이를 보간했고 오차를 같이 적었다. 색 막대 맵 (`Fig. 4a`) 은 색 단계를 인쇄된 막대 끝값 사이에서 선형으로 환산했다 (±0.05 V · ±0.5 MV m⁻¹). 거리는 그림 안 눈금 막대 (`Fig. 2b` 7.5 Å · `Fig. 2c,d` 100 nm · `Fig. 2f` 500 nm) 로 환산했다.
- **[카드 산술] 점검**: `Fig. 4b` 판독 기울기 → Ea · 본문 σ → ln(σT) · \|φ\|/T · `Fig. 4c` 평균 · 표준편차 · `Fig. 4d` 범례 ΔEa · 인쇄 Ea 로 구한 기울기 대 판독 · `Fig. 4e` 곡선 아래 면적 · `Fig. 4f` 비 → Γ 비 · 응력 감소율 · LLYZTO 전하 균형 · LPSCF 전하 균형 · `Fig. 7i` 행 합.
- **쪽 그림 (‡ · 크롭 아님)** 으로 읽은 그림 안 글자 · 대략값: `Fig. 3e` · `3h` · `5h` · `5i` · `6b` · `6c` · `7d` · `7i` · `9e` · `9f` · `10a` · `11d` · `11e` · `11f`. 저해상도라 자릿수가 틀릴 수 있다 — 메인 세션이 크롭 (fig_3 · 5 · 6 · 7 · 9 · 10 · 11) 으로 다시 대조해야 한다.

---

## 12. 적용 인사이트 ★

1. **W_ad 의 자리를 BI 틀로 고정한다.** 우리 slab W_ad 는 '반응 · 진화 전 PBI (anode\|SE · 무음극 초기 CC\|SE) 의 첫 상태' 기술자다 (p.7 · p.26). 보고서에는 이 값이 `Table 2` 의 Γ_GB/Γ_grain (phase-field 역산 유효 파괴에너지) 이나 boundary excess energy γ_GB 와 **단위는 같고 정의는 다르다**고 명시한다. DEM 접촉 모델에서는 W_ad 가 '압축 뒤 틈이 닫히는가 → void BI 로 남는가' 를 정하는 입력이다.
2. **아지로다이트 GB · PBI 의 ΔEa 는 우리가 채울 수 있는 빈칸이다.** `Table 2` 의 sulfide 자리는 β-Li₃PS₄ 묶음 한 행 (0.03–0.07 eV) 이다. 우리 comp1 → modelc 조성 효과 ΔEa (0.029 eV · MLIP-MD) 는 이 GB 벌칙과 같은 크기다. 펠릿 실측의 조성 효과를 해석하려면 경계 기여를 같은 방법 (MLIP-MD · 멀티시드) 으로 내야 한다. 이때 Σ-GB (GBI) 와 압착 접촉 (PBI) 을 따로 만든다 (리뷰 p.7 기준).
3. **SEI · CEI grand-potential 결과에 표지를 단다.** 리뷰가 기능성 PBI 의 조건으로 꼽는 것은 "thermodynamic reaction driving forces combined with kinetic self-limitation" (`Table 1`) 이다. 우리 계산은 그 **열역학 반쪽**만 준다. 결과마다 '자기제한 · 산물층 수송 미평가' 를 적는다.
4. **Cl-rich 산화의 계면 축을 BI 언어로 말할 수 있다.** 우리 modelc 는 onset 이 같아도 LiCl 산물이 더 많다 (1.6 LiCl). 리뷰는 LiCl 부화 BI 를 '전자 절연 · 기능성' 사례로 여러 번 든다 ([29] · [103] · [113]). 그러므로 'Cl 은 onset 이 아니라 분해 산물 · 계면 (reaction-product PBI 의 화학) 에 작용' 이라는 우리 서술이 이 틀과 맞는다. 단, LiCl 층의 연속성 · 두께 · 전자 차단은 우리도 리뷰도 정량하지 않았다. 따라서 '기능성' 이라고 쓰지 않는다.
5. **적층압 비단조성을 그대로 가져온다.** "a system-dependent operating window rather than a value that should be universally maximized" (p.19) 와 "sufficient but not excessive stack pressure" (p.28) 는 DEM/FEM 적층압 스윕을 해석하는 틀로 쓸 수 있다. 접촉 유지와 Li 가 찬 결함의 구동력이 서로 반대로 움직인다.
6. **조성 축을 확장할 후보가 있다.** [179] 의 LPSCF = Li₅.₄PS₄.₄Cl₁.₄F₀.₂ 는 우리 modelc 에서 Cl 0.2 를 F 로 바꾼 조성이다 ([카드 산술] §7a). bulk Ea · C_ij · ESW 의 Cl → F 효과는 같은 계열 계산으로 낼 수 있다. 그 논문의 셀 성능은 소환값으로만 둔다.
7. **증거 수준 표지를 빌려 쓴다.** `Table 3` 의 'Direct/single-boundary · Indirect/ensemble-derived · Cell-scale' 같은 증거 수준 표지는 우리 계산 결과 (단일 경계 · 단일 배열 · 단일 궤적 · 멀티시드) 를 원장에 기록할 때 붙일 수 있다.

---

## 13. 인용 가능 문장

### 13a. 원문 인용 (그대로 · 쪽)

| # | 원문 | 쪽 | 갈래 |
|---|---|---|---|
| 1 | "Rather than simple geometric discontinuities, these boundaries can evolve through kinetically controlled segregation, interfacial reactions, deformation, cracking, and phase growth into variable-thickness boundary interphases (BIs)." | p.1 | 핵심 주장 |
| 2 | "For example, cracking, lithium dendrites, and side reaction products can be understood as void/vapor, metal, and reaction-product BIs, respectively." | p.1 | 분류 |
| 3 | "While most naturally formed BIs impede ion transport and promote degradation, deliberately engineered BIs can instead enable rapid ion transport together with electrochemical and mechanical stabilization." | p.1 | 핵심 주장 |
| 4 | "For the purposes of this review, a BI is defined as a finite-width interphase spatially associated with a boundary between identifiable adjoining material domains, including grains, particles, or initially discrete solid components, and exhibiting structural, compositional, transport, electrochemical, mechanical, or other physicochemical properties distinct from those of the adjoining domains." | p.2 | 정의 |
| 5 | "Because their evolution is often kinetically controlled, their thickness, composition, and physical state are governed not only by equilibrium thermodynamics, but also by synthesis, processing history, mechanical loading, electrochemical conditions, and time [33–37]." | p.2 | 정의 · 동역학 |
| 6 | "The BI framework encompasses, but is not synonymous with, established concepts such as grain-boundary cores, space-charge layers, and electrode-electrolyte interphases." | p.2 | 기존 개념과의 관계 |
| 7 | "Similarly, electrode-electrolyte interphase, including solid electrolyte interphase (SEI) and cathode electrolyte interphase (CEI) may fall into the PBI framework when formed between electrode materials and solid electrolytes." | p.2 | SEI · CEI 배치 |
| 8 | "Because BIs define the local environments for transport, reaction, and deformation, their physicochemical state—rather than the geometric boundary—often determines whether an internal boundary promotes function or failure." | p.2 | 저자 해석 |
| 9 | "Understanding and controlling BI may therefore be as important to solid-state batteries as understanding solvation chemistry and SEI formation has been to liquid-electrolyte systems." | p.3 | 전망 · 유비 |
| 10 | "The BI framework is broader than the grain-boundary complexion concept: a film-like complexion, as proposed in a previous study [30], whose thickness is thermodynamically self-limiting." | p.5 | 개념 경계 |
| 11 | "Once the original particle surfaces are eliminated and the adjoining crystalline domains become part of a consolidated polycrystalline solid separated by a resolvable misorientation, defined boundary plane, dislocation array, or reconstructed boundary region, the contact has evolved into a GBI; neck growth alone does not establish this transition." | p.7 | PBI → GBI 판정 기준 |
| 12 | "Fabrication establishes the boundary state present before the first cycle." | p.7 | 공정 |
| 13 | "In electrolyte pellets, pores retained at former particle contacts likewise constitute processing-derived void BIs and may provide sites for later internal Li deposition." | p.7 | 공정 · void BI |
| 14 | "Although the model systems shown in Figure 3a,b are not battery materials, they provide a general atomistic illustration of boundary reconstruction." | p.7 | 한계 (비전지 유비) |
| 15 | "The intrinsic conductivity of a BI should not be inferred solely from the size of the arc in an impedance spectrum." | p.10 | 방법 규칙 |
| 16 | "BIs are therefore not universally strong ion-blocking interfaces; their effects depend on local structural distortion, bonding characteristics, defect distributions, and electrostatic-potential perturbations." | p.10 | 저자 해석 |
| 17 | "These quantities should be distinguished from electrostatic-potential or bandgap variations, which do not directly measure electron flow." | p.10 | 방법 규칙 |
| 18 | "Although the local current was not converted into an absolute BI conductivity, the results provide direct evidence of BI-selective electron leakage, which may facilitate internal Li nucleation." | p.10 | 관측 + 한계 |
| 19 | "These quantities should be distinguished according to their physical definitions and units: volumetric energy absorption obtained from stress–strain curves is expressed in J m−3, fracture energy in J m−2, whereas stress-intensity-based fracture toughness K1c is expressed in MPa m1/2." | p.10 | 방법 규칙 (단위) |
| 20 | "The reported values are specific to the investigated composition, boundary structure, processing condition, temperature, measurement or simulation method and should therefore be regarded as representative benchmarks rather than universal properties of an electrolyte family." | p.12 | 한계 (`Table 2`) |
| 21 | "In contrast, sulfide electrolytes often display much weaker BI resistance because the local atomic environments near the interface remain similar to those of the bulk phase." | p.12 | 저자 인과 해석 |
| 22 | "Although these model systems do not involve BIs, they illustrate the general principle that interfacial regions can dominate ionic transport when they occupy a sufficiently large volume fraction." | p.12 | 한계 (모델계) |
| 23 | "Rather than simply altering the bandgap, BIs frequently introduce localized defect states within the forbidden gap [70]." | p.15 | 계산 관측 요약 |
| 24 | "Rather than penetrating through an initially intact electrolyte, the growing Li filament therefore advances by filling and mechanically opening pre-existing defects." | p.19 | 기전 해석 |
| 25 | "Stack pressure therefore has a non-monotonic role." / "The appropriate stack pressure is consequently a system-dependent operating window rather than a value that should be universally maximized." | p.19 | 저자 해석 |
| 26 | "Consequently, electrochemical reactions and mechanical damage become mutually reinforcing processes rather than independent failure mechanisms, with both processes frequently initiating and interacting within BIs." | p.20 | 종합 해석 |
| 27 | "Consequently, no single characterization technique can fully resolve the structure-chemistry-transport-mechanics relationships that govern BI behavior." | p.21 | 방법 한계 |
| 28 | "Because beam irradiation, vacuum exposure, and focused-ion-beam preparation can induce oxygen loss, lithium redistribution, or amorphization, low-dose imaging, cryogenic protocols, and inert transfer are essential to suppress artifacts." | p.21 | 방법 조건 |
| 29 | "However, because bulk spectroscopy and impedance measurements are ensemble averaged, signals from a small population of highly active BIs may be masked; spatially resolved imaging and structural analysis are therefore required for interpretation." | p.24 | 방법 한계 |
| 30 | "Atomic-resolution measurements generally sample only a small number of boundaries over nanometer-scale fields of view and limited observation windows, whereas material and cell performance reflects the statistical response of heterogeneous three-dimensional BI networks over hours of operation and hundreds of cycles." | p.24 | 척도 한계 |
| 31 | "Whether a BI is functional or detrimental is determined by its effects on the functions required at its specific location rather than solely by its composition or formation pathway." | p.24 | 판정 원리 |
| 32 | "To distinguish a genuine BI-specific effect from concurrent bulk modification, preferential boundary segregation or boundary-phase formation should be accompanied by boundary-resolved evidence of the associated property changes, for example through grain-size-dependent analysis with geometry-normalized boundary conductivity or spatially resolved transport measurements." | p.28 | 검증 기준 |
| 33 | "Because no excess Li reservoir is present, heterogeneous nucleation, incomplete stripping, or electrochemically isolated Li directly reduces the cyclable Li inventory and active contact area [24, 169]." | p.28 | 무음극 |
| 34 | "Therefore, the high boundary resistance should not be simply attributed to carrier depletion within the space-charge layer; rather, the principal challenge is to restore Li occupancy and accessible migration sites within the grain-boundary core while preventing structural reconstruction that excludes Li ions." | p.28 | 저자 해석 · 설계 원리 |
| 35 | "These results highlight the potential benefits of jointly engineering electrode\|SE PBIs and internal SE\|SE BIs to enable high-loading solid-state batteries operating at near-room temperature and low stack pressure, although the individual contribution of each region remains unresolved." | p.30 | 한계 (원문 스스로) |
| 36 | "In both cases, 2.5 MPa represents a system-specific low-pressure operating condition enabled by the stabilized interphases, rather than a universal optimum stack pressure." | p.31 | 한계 |
| 37 | "In this context, reaction-derived BIs are not intrinsically detrimental; their function depends on whether they remain spatially confined or self-limiting and whether their properties match the local electrochemical requirements." | p.31 | 판정 원리 |
| 38 | "Conventional coating strategies are often ineffective because they cannot uniformly penetrate interconnected grain-boundary networks and may instead introduce transport-blocking layers [188–190]." | p.32 | 과제 |
| 39 | "Given the intrinsic complexity of BIs, which continuously evolve through coupled electrochemical, chemical, and mechanical processes, conventional trial-and-error approaches alone are unlikely to establish predictive design principles [192]." | p.32 | 전망 |

### 13b. 우리 원고 · 보고서용 영문 초안 (랩 표기 · 방어 가능한 범위)

- "In the boundary-interphase (BI) taxonomy of Wang et al. (*Adv. Energy Mater.* 2026, e71878), our slab work-of-adhesion values describe an as-assembled, unreacted particle-boundary interphase (anode\|SE or current-collector\|SE); they are a dissipation-free reference for interfacial separation, not the effective fracture energy of an evolved BI."
- "Our grand-potential onsets quantify only the thermodynamic driving force for reaction-product PBIs (SEI/CEI); whether the resulting interphases are self-limiting—the criterion for a functional BI in the same framework—is not addressed by these calculations."
- "Cold-pressed argyrodite contacts are particle-boundary interphases rather than crystallographic grain boundaries by the criterion of Wang et al. (2026); Σ-boundary calculations should be transferred to pellet properties only with this caveat."
- "Calculated grain-boundary migration penalties reported for sulfide and halide conductors (≈0.03–0.07 eV for representative Σ3/Σ5 boundaries in β-Li₃PS₄ and Li₃InCl₆; Quirk & Dawson 2023, compiled in Wang et al. 2026) are of the same magnitude as the composition-driven bulk Ea change in our MLIP-MD (0.029 eV); boundary contributions therefore cannot be neglected when interpreting composition effects in pellet conductivity. (Different materials and methods — magnitude comparison only.)"
- "Wang et al. (2026) report no boundary-resolved descriptors for argyrodite Li₆PS₅Cl; the sulfide entries in their descriptor table are limited to calculated migration-barrier offsets for β-Li₃PS₄."

---

## 14. 주의 / 한계 (인용 규율 · 원문 내부 불일치)

### 14a. 원문 내부 불일치 (확인한 산술과 함께)

| # | 어디 ↔ 어디 | 내용 | 확인 |
|---|---|---|---|
| ① | 본문 p.10 ↔ `Fig. 4c` (본 그림) | 본문은 "approximately 14.8% ± 4.66% lower Li signals at individual BIs" 다. 그림의 네 GB 는 20.2 · 19.1 · 13.9 · 7.10 % 다. | [카드 산술] 평균 = 60.3 / 4 = **15.1 %** · 표본 표준편차 = √(107.45 / 3) = **6.0 %** (모집단 표준편차 5.2 %). 본문 값과 맞지 않는다. 1 차 문헌이 그림에 없는 GB 를 더 포함해 평균했을 수 있다 → 원문만으로 가릴 수 없다. 오기로 단정하지 않는다. |
| ② | `Fig. 1` 캡션 ↔ 그림 (본 그림) | 캡션은 "Six representative BIs … between solid electrolyte particles" 인데, 그림의 확대 상자는 5 개다 (GBI 3 · PBI 2). | 여섯째 (SE 입자 사이 PBI) 는 그림에 따로 그려져 있지 않다. 'GBIs in SSE' 육각 망이 겸한다고 볼 수도 있다 [미확인]. |
| ③ | 본문 p.15 ↔ `Fig. 5e` 캡션 | 본문은 "the partial density of states of representative GB structures exhibits defect states shifted toward the conduction-band minimum", 캡션은 "Calculated partial charge densities of bulk and Σ3(112) GB model" 이다. | 쪽 그림 ‡ 은 구조 위 등전하면 (노란 덩이) 으로 보인다. 이 그림은 pDOS 가 아니다. 본문 서술이 그림과 다른 양을 가리킨다. |
| ④ | `Fig. 5c` 캡션 출처 ↔ 그림 내용 (‡) | 캡션은 "Reproduced with permission [93]. Copyright 1973, The Electrochemical Society" 와 "ordered mesoporous alumina" 를 함께 쓴다. 쪽 그림 ‡ 에는 LiI 4.2 · 7 · 9 · 12.5 nm 와 Li₂ZnI₄ 9.6 nm 계열이 보인다. | Li₂ZnI₄–메조다공 Al₂O₃ 는 [94] (Maekawa 2008) 의 주제다 (제목). 본문 p.12 는 [93, 94] 를 같이 인용한다. 캡션 출처가 [93] 하나뿐인 것은 그림 내용과 맞지 않아 보인다 ‡ (크롭 대조 필요). |
| ⑤ | p.15 ↔ `Fig. 5i` 캡션 · 참고문헌 [105] | p.15 는 "Garnet-type LLZO … First-principles calculations revealed that excess electrons preferentially localize … [105]" 다. 그런데 `Fig. 5i` (PEGDME-LPSCl) 도 [105] 이고, [105] 제목은 "Grain Boundary Electronic Insulation for High-Performance All-Solid-State Lithium Batteries" (Yang et al., *Angew. Chem. Int. Ed.* 62, no. 5 (2023)) 다. | 제목만으로는 LLZO 제1원리 연구로 보이지 않는다. 같은 번호가 두 다른 내용에 쓰였을 가능성이 있다 → 1 차 문헌 확인 필요 (단정 안 함). |
| ⑥ | p.12 인용 번호 | "chemical conversion of the Li-deficient Li2CO3 BIs in LLZTO into either lithiophilic Li2ZrO3 BIs … or a brush-like PEGMA-co-UPyMA polymer interphase [98]" 에서 Li₂ZrO₃ 쪽에는 출처가 없다. 같은 쪽의 번호 흐름은 [95] → [96] → [84] → [98] 이고, [97] 은 p.17 에 처음 나온다. | [97] 제목 ("In-Situ Construction of Electronically Insulating and Air-Stable Ionic Conductor Layer on Electrolyte Surface and Grain Boundary …") 으로 보아, Li₂ZrO₃ 문장의 출처가 빠졌을 가능성이 있다 (추정). |
| ⑦ | 본문 p.30 ↔ `Table 4` | DPF 풀셀이 본문은 "approximately 600 cycles", `Table 4` 는 "cycling: >600 cycles" 다. | 같은 결과의 표현 차다 · 인용할 때는 "≈ 600 cycles" 로 쓴다. |
| ⑧ | p.3 · p.30 ↔ p.32 | 같은 [59] 상간을 p.3 · p.30 은 "LiF-LixPyOzFi", p.32 는 "∼20 nm amorphous LixPyOzFi interphase" 로 쓴다. | 이름이 다르다 · LiF 포함 여부를 1 차 문헌으로 확인해야 한다. |
| ⑨ | 본문 p.10 · p.21 ↔ `Fig. 3h` ‡ | 본문은 "above 16%" 다. 그림 글자는 18.87 (붉은 점선 · 맞춤선 최대) 과 8.07 이다. | 모순이 아니라 정밀도 차다 (데이터 점 ≈ 16 대 맞춤선 끝 18.87 로 보임 ‡). 그림 최댓값을 본문 값처럼 인용하지 않는다. |
| ⑩ | `Fig. 4b` 글자 ↔ 점 위치 (본 그림) | "5.24 nm" 글자가 293 K 점을 가리키는데, 판독한 점 위치는 ≈ 5.05 nm 다. | 차 ≈ 0.2 nm 로, 판독 오차 (±0.1) 의 두 배 정도다. 축 눈금 간격이 1 nm 라 단정하지 않는다. |
| ⑪ | `Fig. 4d` 인쇄 Ea ↔ 판독 기울기 (본 그림) | 인쇄 Ea 로 구한 기울기 (−Ea / 0.1984 per 1000/T 단위) 를 1000/T = 1.0 의 판독 출발점에 적용하면 3.5 에서 Li₃PS₄ bulk −2.5 · Li₃InCl₆ bulk −3.3 이다. 판독값은 −2.0 · −2.95 다. | 0.3–0.5 log 단위 차다. 축이 log σ 인지 log σT 인지, 혹은 판독 오차일 수 있다 → Ea 는 인쇄값만 쓴다. |
| ⑫ | `Table 2` · 본문 p.10 글 층 | "Li OCl 3" · "Li OHCl; 2" | PDF 글 층이 아래 첨자를 깨뜨린 것이다 (원문 오기 아님). 쪽 그림에서 Li₃OCl · Li₂OHCl 로 확인했다. |
| ⑬ | 본문 p.10 ↔ `Table 2` | LLZO 저지수 GB ≈ 0.60–0.63 J m⁻² 는 본문에만 있고 `Table 2` 에는 없다. 세 ref [44, 70, 71] 중 어느 것인지도 밝히지 않는다. | 인용할 때 출처를 특정할 수 없다 [미확인]. |
| ⑭ | `Fig. 10` 캡션 ↔ 참고문헌 [162] | 캡션은 "Copyright 2024, Wiley-VCH", [162] 는 *Adv. Funct. Mater.* 35, no. 9 (**2025**) 다. | 온라인 게재 연도와 권호 연도의 차일 수 있다 (사소함). |
| ⑮ | p.20 · p.3 오탈자 | "There, BIs have important implications" (→ 'Therefore' 로 보임) · "stablized" · p.32 "accomodate". | 의미에는 영향이 없다. |

### 14b. 인용 규율

1. **이 리뷰의 수치를 1 차 값처럼 인용하지 않는다.** 모든 값은 1 차 문헌의 소환값이다. 원고 · 발표에서는 1 차 문헌 ([73] · [44] · [88] · [59] · [179] 등) 을 직접 확인한 뒤 그쪽을 인용한다. 이 리뷰는 '틀 · 분류' 를 인용할 때만 정본이다.
2. **garnet 값을 sulfide 로 옮기지 않는다.** Ta-LLZO 의 σ 비 0.031 · 전기적 폭 5.24 nm · −0.15 V 와 LLZTO Γ 비 0.20–0.33 은 산화물 값이다. 리뷰 스스로 sulfide 의 BI 저항이 "much weaker" 라고 쓴다.
3. **CCD 를 서로 비교하지 않는다** (`Table 4`). 온도 · 적층압 (미보고 · 1 · 2.5 MPa) · 전류 계단 · 반주기 · 전극이 모두 다르다.
4. **409 Wh kg⁻¹ 는 SE + Li + 양극 재료 질량 기준이다.** 포장된 파우치 셀 전체 질량 기준이 아니다.
5. **2.5 MPa 를 '저압 운전 가능' 으로 일반화하지 않는다** (원문 p.31). LPSCF 는 formation 뒤 20 MPa 를 잠시 다시 가했다.
6. **ESW "∼1.1 to 2.2 V" ([79]) 를 우리 창 (1.717–2.256 V) 과 '일치' 또는 '불일치' 로 쓰지 않는다.** 방법 · 상 집합 · 정의가 리뷰에 없다.
7. **파괴인성 값끼리 비교하지 않는다.** DCT K₁c (1.15 / 1.27) · 압입 (∼4.3) · MD 인장강도 (GPa) · phase-field Γ 비 · 에너지 흡수 (J m⁻³) 는 서로 다른 양이다.
8. **‡ 표지 값은 저해상도 쪽 그림 판독이다.** 수치로 인용하기 전에 크롭으로 다시 확인한다.
9. **안 본 그림이 8 장이다** (fig_3 · 5 · 6 · 7 · 9 · 10 · 11 · 8). 이 그림들에 대한 서술은 본문 · 캡션 글이 정본이고, 그림 자체의 형태 판단은 하지 않았다.
10. **'functional BI' 를 우리 계산 결과에 붙이지 않는다.** 리뷰의 판정은 셀 · 부품 수준 기능 효과로 정의된다. 우리 W_ad · onset 만으로는 기능성 · 해로움을 판정할 수 없다.

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 리뷰의 쓰임) |
|---|---|
| BI (boundary interphase) | 구별되는 영역 사이 경계에 붙은 유한 폭 상간 · 이웃과 성질이 다르다 (p.2) |
| GBI / PBI | 결정립계 기원 / 처음엔 따로 있던 입자 · 부품 접촉 기원 BI. SEI · CEI 는 전극–SE 사이면 PBI 다 |
| reaction-product · metal · void BI | 상태 분류 — 부반응 산물 · Li 덴드라이트 (금속) · 균열 · 공극. GBI 에도 PBI 에도 생긴다 |
| complexion | 두께가 열역학적으로 자기제한되는 경계 '상' (GB complexion · [30]). BI 는 이보다 넓다 |
| space-charge layer (SCL) | 경계 전하 (예: V_Li 축적) 를 상쇄하려 이동 결함이 재분포한 인접 층. LLTO 는 코어가 Li 고갈 · SCL 이 Li 부화 |
| Galvani potential Φ | 상 내부 전기 퍼텐셜. `Fig. 5a` 공간전하 시나리오의 축 |
| KPFM · CPD | 탐침–시료 접촉 전위차 맵 → 국소 전위 · 전기장. 횡분해능이 나노 규모 장을 평균으로 뭉갤 수 있다 |
| PF-TUNA | peak force tunneling AFM — 국소 전류 맵 (절대 전도도는 아님) |
| 전기적 GB 폭 δ_gb | 임피던스 · 공간전하 해석에서 정한 경계의 전기적 두께 (Ta-LLZO 5.24 ± 3.81 nm). 구조적 코어 폭과 다르다 |
| 기하 정규화 (비) GB 전도도 | GB 저항을 경계 기하 (δ_gb · 입경) 로 정규화한 고유 전도도. EIS 원호 크기와 구별된다 |
| boundary excess energy γ_GB | 완전 결정 대비 경계 형성에 드는 과잉에너지 (J m⁻²) |
| Σ (CSL) 표기 | 일치 격자 경계의 역밀도. Σ3 · Σ5 · Σ9 · Σ27 · 괄호 { } · ( ) 는 경계면 |
| γ-surface | 두 결정 블록의 상대 변위에 대한 에너지 지형. 경계 구조 탐색에 쓴다 (`Fig. 3a` · 비전지) |
| phase-field 역모델 | 실험 균열 통계에 시뮬 위상도를 맞춰 Γ_GB/Γ_grain 을 역산하는 방법 |
| J-integral | 균열 끝 에너지 해방률 (N m⁻¹ = J m⁻²). 문턱과 비교해 진전 여부를 판단한다 |
| K₁c · Γ · W_ad | 응력 확대 계수 기반 파괴인성 (MPa m^1/2) · 유효 파괴에너지 (J m⁻²) · 이상 계면 분리 일 (J m⁻² · 리뷰에 없음) |
| disk compact tension | 원판 시편 인장 파괴인성 시험 (ZrO₂-LLZTO K₁c) |
| CCD | critical current density — 단락 전 최대 전류 밀도. 프로토콜 의존이 크다 |
| 4D-STEM | 주사 위치마다 회절상을 모아 변형 · 회전을 맵으로 얻는 STEM |
| Li K-edge EELS | ~55–67 eV 영역 Li 신호로 국소 Li 양을 상대 비교한다 |
| UHS mixing | ultrahigh-speed mixing (2000 rpm · 5 h) — 할로겐 편석 · LiCl 부화 PBI 를 유도 ([29]) |
| reductive electrophile (DPF) | diphosphoryl fluoride — SE 입자 표면에서 전자 · Li⁺ 를 받아 환원되며 LiF-LixPyOzFi BI 를 만든다 ([59]) |
| lithiophilic / lithiophobic | Li 와 잘 젖음 / 잘 안 젖음. 내부 Li 증착 억제에는 lithiophobic BI 를 쓴다 |
| Hall-Petch | 결정립 미세화 → 강도 증가 (금속 다결정 · 비전지 유비) |
| Coble creep | 결정립계 확산이 지배하는 크리프 (ref [120] 제목 · Li 증착/박리) |
| anode-free | 처음에 Li 저장층 없이 집전체가 SE 와 맞닿은 셀. 첫 접촉이 PBI 다 (p.26) |
| GITT | 정전류 간헐 적정 — 분극 · 확산 평가 |
| ⁷Li MRI | 금속 Li 신호의 3D · 깊이 분해 영상 (`Fig. 7e,f`) |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않는다 · 메인 세션이 반영)

- **이 리뷰를 인용한 litdb 카드**: 확인할 수 없다 (수락 2026-11-17 · 이번 실행은 INDEX · 다른 digest 를 보지 못한다).
- **이 리뷰가 인용한 1 차 문헌 중 litdb 카드 유무를 메인 세션이 확인할 것** (서지는 원문 참고문헌 그대로 · 글 층 기준 · 권 · 쪽 숫자는 원본으로 다시 대조할 것):
  - [29] J. Lee, S. Zhou, V. C. Ferrari, et al., "Halide Segregation to Boost All-Solid-State Lithium-Chalcogen Batteries," *Science* 388, no. 6748 (2025): 724–729 — 아지로다이트 LiCl 부화 PBI.
  - [44] J. A. Quirk and J. A. Dawson, "Design Principles for Grain Boundaries in Solid-State Lithium-Ion Conductors," *Advanced Energy Materials* 13, no. 32 (2023): 2301114 — sulfide · halide GB ΔEa 원전.
  - [59] W. Zhang, Z. Wang, H. Wan, et al., "Revitalizing Interphase in All-Solid-State Li Metal Batteries by Electrophile Reduction," *Nature Materials* 24, no. 3 (2025): 414–423.
  - [70] W. Xie, Z. Deng, Z. Liu, T. Famprikis, K. T. Butler, and P. Canepa, "Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes," *Advanced Energy Materials* 14, no. 17 (2024): 2304230 — 우리 전자구조 · 기계 축과 직접 겹친다.
  - [73] H. Chu, T. Defferriere, P. Nandi, et al., "Charged Grain Boundaries Limit Short-Circuit Endurance in Garnet Solid-State Battery Electrolytes," *Nature Nanotechnology* 21, no. 8 (2026): 1174–1183.
  - [88] Y. Zhang, S. Motahari, E. V. Woods, et al., "Mechanically Driven Li Dendrite Penetration in Garnet Solid Electrolyte," *Nature* 652, no. 8111 (2026): 912–918.
  - [95] A. Sharafi, C. G. Haslam, R. D. Kerns, J. Wolfenstine, and J. Sakamoto, "Controlling and Correlating the Effect of Grain Size With the Mechanical and Electrochemical Properties of Li7La3Zr2O12 Solid-State Electrolyte," *Journal of Materials Chemistry A* 5, no. 40 (2017): 21491–21504 — **Jeff Sakamoto 공저 1 차 문헌** (이 리뷰 자체는 Sakamoto 공저가 아님).
  - [119] S. G. Yoon, B. S. Vishnugopi, D. L. Nelson, et al., "Interface Morphogenesis With a Deformable Secondary Phase in Solid-State Lithium Batteries," *Science* 388, no. 6751 (2025): 1062–1068.
  - [120] Y. Chen, Z. Wang, X. Li, et al., "Li Metal Deposition and Stripping in a Solid-State Battery via Coble Creep," *Nature* 578, no. 7794 (2020): 251–255.
  - [129] Z. Ning, G. Li, D. L. R. Melvin, et al., "Dendrite Initiation and Propagation in Lithium Metal Solid-State Batteries," *Nature* 618, no. 7964 (2023): 287–293.
  - [169] S. E. Sandoval, C. G. Haslam, B. S. Vishnugopi, et al., "Electro-Chemo-Mechanics of Anode-Free Solid-State Batteries," *Nature Materials* 24, no. 5 (2025): 673–681.
  - [179] J. Sang, C. Wang, W. Yuan, et al., "Bulk-to-Interface Fluorination for Stable and Low-Pressure All-Solid-State Lithium Metal Batteries," *Nature Communications* 17, no. 1 (2026): 6441 — modelc 의 F 치환 조성.
- **카드가 있으면 돌려줄 말 (제안)**:
  - [44] 카드: 이 리뷰가 `Table 2` 에서 β-Li₃PS₄ · Li₃InCl₆ ΔEa 를 "≈0.03–0.07 eV · pooled" 로 묶어 인용했다 (Σ3 {121} 0.25 · Σ5 {210} 0.29 / bulk 0.22 eV 등 `Fig. 4d` 범례).
  - [169] · [120] · [129] · [119] 카드: 이 리뷰는 무음극 · 박리 공극 · Li 가 찬 결함을 'void BI · metal BI' 로 재분류하고, 적층압을 "sufficient but not excessive" 운전 창으로 요약했다 (p.19 · p.28).
  - [73] 카드: 리뷰의 Li K-edge 평균 (14.8 ± 4.66 %) 과 재수록 그림의 네 값 평균 (15.1 %) 이 다르다 (§14a ①). 1 차 문헌에서 확인해야 한다.

<!-- 끝 보고
slug: wang2026_boundary_interphases_ssb_review
크롭 15 장 (본 것 3 = fig_1 · fig_2 · fig_4 / 안 본 것 12 = 그림 8 장 fig_3 · 5 · 6 · 7 · 8 · 9 · 10 · 11 (크기 상한 6 MB · 일부 그림 안 글자는 쪽 그림 ‡ 로 읽음) + 표 4 장 tab_1–4 (PDF 글로 읽음))
핵심 값: ① Ta-LLZO 기하 정규화 σ_GB / σ_bulk ≈ 0.031 (2.15e-5 / 6.96e-4 S cm⁻¹ · 20 °C) · Ea 0.433 ± 0.004 / 0.418 ± 0.003 eV [73] — ΔEa 는 1.8 배만 설명 ([카드 산술] 나머지 ≈ 17.9 배) ② sulfide · halide Σ3/Σ5 GB − bulk ΔEa ≈ 0.03–0.07 eV (β-Li₃PS₄ · Li₃InCl₆ · 계산 [44]) 대 Li₃OCl 0.18–0.21 eV ③ LLZTO Γ_GB/Γ_grain ≈ 0.20–0.33 (phase-field 역산 [88])
원문 내부 불일치: ① Fig. 4c 네 값 평균 15.1 % · SD 6.0 % ↔ 본문 14.8 ± 4.66 % ② Fig. 1 캡션 'six' ↔ 확대 상자 5 개 ③ Fig. 5e 캡션 'partial charge densities' ↔ 본문 'partial density of states' ④ Fig. 5c 출처 [93] (1973) ↔ 그림의 Li₂ZnI₄ ([94] 주제 · ‡) ⑤ ref [105] 가 LLZO 제1원리 (p.15) 와 PEGDME-LPSCl (Fig. 5i) 에 같이 쓰임 (제목은 후자) ⑥ p.12 Li₂ZrO₃ 문장 출처 누락 가능 ([97] 순서) ⑦ Table 4 '>600' ↔ 본문 '≈600 cycles' ⑧ LixPyOzFi ↔ LiF-LixPyOzFi 이름 차
남은 [미확인]: 인용 계산 전부의 모델 크기 · 원자 수 · 범함수 · 포텐셜 · 무질서 처리 (원문에 없음) · Fig. 2g 선 색 ↔ 원소 (범례 없음) · Fig. 6b 의 물질 ([54]) · ‡ 값 (Fig. 3h · 5h · 5i · 6c · 7d · 7i · 9e/f · 11d/e/f) 의 크롭 재대조
못 한 것: 크롭 8 장 직접 보기 · talks 인입 대기열 grep · INDEX / comparison / properties / 다른 digest 대조 · 참고문헌 권 · 쪽 숫자의 쪽 그림 대조 (저해상도라 글 층 기준으로 옮김 · 원본 재대조 필요) · 자기 인용 저자의 동일인 확인
INDEX 행 제안: | wang2026_boundary_interphases_ssb_review | [외부] Boundary Interphases in SSBs — Y. Wang · Y. Shao-Horn · J. Li · W. Zhang (*Adv. Energy Mater.* 2026, e71878 · review) — GBI/PBI × reaction/metal/void × detrimental/functional 분류 · SEI/CEI = PBI · 정량 기술자 Table 2 (sulfide 행 1 · 아지로다이트 0) · 인용 계산 방법 정보 0 · 우리 W_ad/SEI/CEI/GB 배치 기준 | review | ✅ (메인 대조 전) |
comparison_vs_ours 에 넣을 점: (A 이온) sulfide · halide 계산 GB 벌칙 ΔEa 0.03–0.07 eV ([44] via 이 리뷰) 가 우리 comp1→modelc bulk ΔEa 0.029 eV (MLIP-MD · 단일 궤적) 와 같은 크기 → 펠릿 σ 의 조성 효과 해석에 경계 기여 겹침 주의 (다른 물질 · 방법 · 크기만 비교) · (B 산화) [79] ESW '∼1.1–2.2 V' 는 방법 미기재 → 우리 1.717–2.256 V 와 일치/불일치로 쓰지 말 것 · (C 기계) Γ_GB/Γ_grain · K₁c · W_ad 는 단위 (J m⁻²) 가 같아도 정의가 다름 — W_ad 는 '반응 전 PBI' 기술자 · 이 리뷰는 물성값 원전이 아니라 틀 · 분류 원전이므로 4 축 표보다 '🔧 방법 원전' 블록 권장
-->
