<!-- digest 2026-12-07 · Claude API (litdb-curator 절차) · 한 번의 호출. 공유 파일 (INDEX · comparison · properties · talks · git) 은 메인 세션이 합친다.
     크롭 24 장 = 그림 21 (본문 Fig. 1–4 4 장 + SI 17 장) + 표 3 (tab_S1–S3). 전부 실행기 도구 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 없다.
     첨부로 본 그림 21 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_S1 · fig_S1_p5 · fig_S3 · fig_S5 · fig_S5_p6 · fig_S7 · fig_S9 · fig_S9_p7 · fig_S11 · fig_S13 · fig_S13_p8 · fig_S15 · fig_S17 · fig_S17_p9 · fig_S19 · fig_S21 · fig_S22.
     ⚠ SI 크롭 17 장 가운데 15 장은 SI 한 쪽의 그림 두 개를 한 장에 담았다. 위 가장자리 (그림 제목 · 축 배수 ×10ⁿ · 일부 정점) 는 잘려 있다. 파일 이름과 실제 내용의 대응:
       fig_S1 = S3+S4 · fig_S1_p5 = fig_S3 = S1+S2 · fig_S5 = fig_S7 = S5+S6 · fig_S5_p6 = S7+S8 · fig_S9_p7 = fig_S11 = S9+S10 · fig_S9 = S11+S12 ·
       fig_S13_p8 = fig_S15 = S13+S14 · fig_S13 = S15+S16 · fig_S17_p9 = fig_S19 = S17+S18 · fig_S17 = S19+S20 · fig_S21 = S21 · fig_S22 = S22.
       → 이름과 내용이 어긋나는 파일은 fig_S1 · fig_S3 · fig_S7 · fig_S9 · fig_S11 · fig_S13 · fig_S15 · fig_S17 · fig_S19 이다 (웹앱의 Fig. S3 링크가 S1+S2 를 띄운다 — 메인 세션이 재배치할 것).
       → SI Figure S1–S22 22 개는 모두 어느 한 크롭에 들어 있다. 추출기의 '번호 공백' 경고 (S2 · S4 · S6 · S8 · S10 · S12 …) 는 두 그림이 한 장에 든 데서 생긴 오탐이다.
       축 배수와 잘린 정점 (S1 · S6 · S7 · S9 · S10 · S13 · S20) 은 SI 쪽 그림에서 읽었다 = '쪽 그림으로 봄 (크롭 아님)'.
     안 본 것: tab_S1 · tab_S2 · tab_S3 (첨부 안 됨). Table S1–S3 값은 SI PDF 글 층으로 읽고, SI 쪽 그림 (SI p.2–4) 으로 위첨자 · 기호를 대조했다.
     글 층 깨짐은 쪽 그림으로 확인했다: '~' → 'B' · '√m' → 'ffiffiffiffimp' · ν → 'n' · μ → 'm' · π → 'p' · φ → 'f' · σ → 's' · Γ → 'G' · 10⁻⁶ · 10⁻² 의 '−' 빠짐 · Table S1/S2 의 참고문헌 위첨자가 숫자 끝에 붙음 (예 '0.272' = 0.27 + SI ref 2).
     쪽 표기: 본문 PDF p.1–10 = 인쇄 p.825–834 (Mater. Horiz. 9). 이 digest 는 인쇄 쪽 (p.825 …) 으로 적는다. SI PDF 12 쪽에는 인쇄 쪽 번호가 없어 'SI p.1–12' 로 적는다.
     본문 참고문헌 번호 (ref n) 와 SI 참고문헌 번호 (SI ref n) 는 서로 다른 목록이다. Table S1 · S2 의 위첨자는 SI 목록 번호다.
     우리 수치 (W · γ · 탄성 · 전도도) 는 싣지 않았다 — 위치만 적었다. -->

# Estimating the lower-limit of fracture toughness from ideal-strength calculations — Borgsmiller, Agne et al. (*Mater. Horiz.* **2022**, 9, 825–834)

> slug `borgsmiller2022_lower_limit_fracture_toughness_ideal_strength` · DOI `10.1039/d1mh01831k` · type `DFT (이상 강도 — TiC · TiN 직접 계산 + 슬랩 표면 에너지 5 계) + 문헌 DFT 곡선 재적분 (15 계) + 문헌 실측 K 대조 · 실험 0` · PDF `litdb/inbox/batch_fracture/5. Estimating the lower-limit of fracture toughness from ideal-strength calculations.pdf` (본문 10 pp = 825–834) + SI `litdb/inbox/batch_fracture/5. Sup) Estimating the lower-limit of fracture toughness from ideal-strength calculations.pdf` (12 pp · Note S1 · S2 · Table S1–S3 · Figure S1–S22) · digested `2026-12-07` · status ✅ · 태그 **[외부]** · 분류 🔨 취성 파괴 · 벽개 · 입계 분리 (W_ad DEM-DFT 갈래)
> elements: Ti, C, N, Si, Ge, W, Bi, Te, Co, Sb, Pb, S, Se, Sn, Ni, La, Ca, Mg, Zn, In
> methods: DFT, elastic  (목록 밖 기법: 이상 강도 응력–변형 · 적분 응력–변위법 · 슬랩 표면 에너지 2γ_s · 문헌 실측 K 대조 / NEB · AIMD · MLIP · DOS 등은 0)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 19/19 · 뜻 대조는 안 함

> **저자**: Leah Borgsmiller (a, ‡) · Matthias T. Agne (a, ‡, \*) · James P. Male (a) · Shashwat Anand (a) · Guodong Li (b, c) · Sergey I. Morozov (d) · G. Jeffrey Snyder (a, \*)
> 소속: a = Northwestern University, Materials Science and Engineering, Evanston, IL 60208, USA · b = Wuhan University of Technology, State Key Laboratory of Advanced Technology for Materials Synthesis and Processing · c = Wuhan University of Technology, Hubei Key Laboratory of Theory and Application of Advanced Materials Mechanics, School of Science · d = South Ural State University, Department of Physics of Nanoscale Systems, Chelyabinsk.
> ‡ = 공동 1 저자 ("Contributed equally") · \* 교신 = M. T. Agne · G. J. Snyder (p.825).
> 기여 (p.831): "MTA and GJS conceived the project. LB conducted the study. MTA and LB drafted the manuscript. GL and SIM performed DFT calculations." · 이해충돌 없음.
> 접수 2021-11-11 · 승인 2021-12-02 · 온라인 2021-12-16 · Communication · ESI 있음.
> 자금 (p.831): PPG graduate fellowship (MTA) · U.S. Dept. of Commerce NIST award 70NANB19H005 (CHiMaD) · NSF DMREF #1729487 · Act 211 Government of the Russian Federation No. 02.A03.21.0011 · South Ural State University Supercomputer Simulation Laboratory · NSF GRFP DGE-1842165.
> Jeff Sakamoto 는 저자가 아니다.
> **계보 (원문 안에서만)**: 문헌 곡선 대부분은 공저자 G. Li · G. J. Snyder 의 선행 이상 강도 논문에서 왔다 (본문 ref 30 TiNiSn · 31 Pb 칼코겐 · 32 SnSe · 33 Bi2Te3 나노쌍정 · 34 · 43 CoSb3 · 35 InSb · 36 La3Te4 · 37 Zintl). Si · Ge · W 곡선은 Roundy · Krenn · Cohen 계열에서 왔다 (ref 38 · 40 · 42).
> 🎤 관련 발표: 확인 못 함 (`litdb/talks/*` 대기열 grep 은 메인 세션이 한다).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 식 | **식 (1)** K_Ic² = G_Ic·E/(1−ν²) = φσ_f²a_c — 모드 I · 평면 변형. Griffith 의 타원 균열에서는 φ = π, G_Ic = 2γ_s.<br>**식 (2)** K_IIc² = 2G_IIc·μ/(1−ν) — 모드 II · Rice. G_IIc 는 "the unstable stacking energy corresponding to the nucleation of a full dislocation" 이다.<br>**식 (3)** G = ∫_equilibrium^failure σ·dl — "integral stress–displacement method".<br>**Fig. 1** 왼쪽: G ~ ∫_i^f dE(ε)/A(ε).<br>**SI Note S1**: 변위 = 변형 × 'relevant lattice parameter' (= 당김 방향의 단위 셀 길이). 입방 <100> → a, BCC <111> → (√3/2)a.<br>**SI Note S2**: γ = (E_slab − N·E_bulk)/(2A). | [인쇄] p.826 식 (1)(2) · p.827 식 (3) · Fig. 1 · SI p.1 Note S1 · SI p.3 Note S2 |
| ② 방향 선택 | '가장 약한 결정 방향' 곡선 하나만 적분해 하한으로 삼는다: "By using the ideal strength of the weakest crystallographic direction to estimate G, our method provides a lower-limit value" (p.827).<br>TiC · TiN 은 **(100)/⟨011⟩ 전단 하나만** 계산했다 (p.827). 다른 방향과 비교한 자료는 원문에 없다.<br>문헌 계는 원 논문의 방향을 그대로 썼다 (Table S2 셋째 열 — §3a).<br>'가장 약함' 의 판정 기준 (이상 강도 최소 · G 최소 · K 최소 중 무엇인가) 은 원문에 없다. W 는 모드 II 가 G 는 크고 K 는 작다 (§10-2). | [인쇄] p.827 · p.829 · Table S2 · [미확인] 판정 기준 · 다른 방향 비교 |
| ③ 계산 설정 | VASP · PBE · PAW · ecut 500 eV · 전자 수렴 1×10⁻⁶ eV · 힘 수렴 1×10⁻² eV Å⁻¹ · Γ 중심 Monkhorst–Pack, 간격 2π×1/40 Å⁻¹.<br>준정적 하중 설정은 "similar to our previous calculations on thermoelectric materials" (ref 30–32).<br>적분은 MATLAB interpolant 를 쓰고, 큰 변위 쪽은 선형 회귀로 외삽했다.<br>슈퍼셀 · 원자 수 · 변형 간격 · 다른 응력 성분 이완 여부 · 스핀 → 원문에 없음.<br>문헌 곡선 15 계의 계산 설정 → 원문에 없음. | [인쇄] p.827 · SI Note S1 · [미확인] 나머지 · 변형 간격 ≈0.02 는 Fig. 2a [판독] |
| ④ 단결정 실측과의 대조 표 | Fig. 3a (Bi2Te3 · Si · W · TiC) + Table S2.<br>단결정 · 방향 실측: Bi2Te3 (0001) 0.042 · Si <111> 0.83 / 0.95, <110> 0.91 · TiC 단결정 전 방향 범위 1.5–3.6 · W <100> 6.2 (RT) / 2.4 (70 K) · Ge <111> 0.72–0.74 MPa√m.<br>계산 K 는 §3a, 실측은 §3c, 둘의 비는 §3d 에 나눠 적었다 (부류 분리). | [인쇄] Table S2 · p.829–830 · Fig. 3a [판독 대조] |
| ⑤ 표면 에너지 2γ 와의 차이 (이완 · 응력 경로) | **Table S3** (2γ_s / G_int, J/m²): CoSb3 (100) 2.36 / 1.38 · TiNiSn (111) 5.14 / 4.31 · PbTe (100) 0.31 / 1.27 · TiC (100) 3.22 / 8.35 · TiN (100) 2.44 / 6.69.<br>비 G_int/2γ_s = 0.58–4.1 이고 방향이 일정하지 않다.<br>원문 해석: 슬랩은 "for a relaxed structure and does not probe the continuous deformation of the material during fracture" (p.831). Griffith 근사는 "valid when surfaces are made via thermodynamically reversible processes" (p.826). 원인은 "further investigation is needed" 로 남겼다 (p.831).<br>⚠ CoSb3 · TiC · TiN 의 G_int 는 전단 (모드 II) 값이다. 표면 생성 (모드 I) 2γ 와 같은 짝이 아니다. | [인쇄] Table S3 · Note S2 · p.826 · p.831 · [카드 산술] 비 (§3e) |
| ⑥ torii2025 (LPSCl 응력–변형 DFT) 에 바로 적용? | **원문에 없음** — LPSCl · 아지로다이트 · 무질서 결정이 없다. 대상 17 계는 모두 정렬된 화학량론 결정이다.<br>torii2025 의 내용은 이 요청에 없으므로, 그 논문이 무엇을 주는지는 [미확인].<br>원문 기준으로 적용에 필요한 것:<br>(i) 파괴 (응력 0 복귀 또는 결합 불연속) 까지 이어진 곡선<br>(ii) 모드 · 방향<br>(iii) 당김 방향 셀 길이 L<br>(iv) E · μ · ν<br>(v) 여러 방향 가운데 최약이라는 근거<br>걸리는 점: G ∝ L 규약 의존 (§10-1) · 무질서 · Li 소성 ("Molecular dynamics calculations may be more appropriate than DFT to probe fracture behavior at this length scale" p.829) · 0 K. | 원문에 없음 (LPSCl) · 조건 = p.826–827 · SI Note S1 · 판단 = 이 digest §7c |
| (분류 규율) | 이 논문의 계산 G_int · K_lim 은 '이상 강도 응력 경로 적분' 부류다. DFT/MLIP 의 이완 슬래브 2γ_s · W_sep · W_ad (Table S3 윗줄 부류) 와도, 실측 G_c · K_IC 와도 다르다. 이 digest 의 표는 값마다 부류 표지를 달고, 부류가 다른 값을 같은 줄에 두지 않는다. 부류 사이의 비는 §3d · §3e 에 따로 둔다. | — |

**부류 표지 (이 digest 전체)**

- [계산·σ_ideal] DFT 이상 강도 (GPa)
- [계산·G_int] 이상 강도 곡선의 응력–변위 적분 (J/m²)
- [계산·K_lim] G_int 와 탄성 입력으로 식 (1)/(2) 를 푼 값 (MPa√m)
- [계산·2γ_s] 이완 슬래브 표면 에너지 × 2 (J/m²)
- [입력·탄성] E · μ · ν — 출처가 섞여 있다 (Materials Project · 문헌)
- [실측·SC] 단결정 또는 방향 지정 실측 K_IC
- [실측·PC] 다결정 · 박막 실측 K_IC
- 실측값은 모두 문헌에서 모은 것이다 — 이 논문이 잰 것 아님.

---

## 1. 한 줄 요약

완전 결정의 '가장 약한 방향' DFT 이상 응력–변형 곡선을 '변형 × 셀 길이' 로 응력–변위 곡선으로 바꾸고, 그 면적을 파괴 에너지 G 로 본다. 이 G 를 Griffith–Irwin (모드 I) · Rice (모드 II) 식에 넣으면 K_IC 의 하한이 된다는 제안이다.

- 대상: TiC · TiN 을 자체 PBE 로 계산하고 (이상 전단 강도 32.5 · 29.8 GPa → K 2.12 · 1.98 MPa√m), 문헌 곡선 15 계를 더했다.
- 결과: 단결정 실측과 같은 자릿수다 (Si 0.82 vs 0.83–0.95).
- 걸리는 점 (§10):
  - G 가 셀 길이 규약에 비례한다.
  - 하한이 깨지는 계가 있다 (TiC 단결정 1.5 < 2.12 · Ge 0.72–0.74 < 0.80).
  - 이완 슬래브 2γ_s 와 0.58–4.1 배 어긋난다.
  - 외삽 몫이 큰 곡선이 있다 (PbS ≈39 % [판독]).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Borgsmiller · Agne (공동 1) · Male · Anand · G. Li · Morozov · Snyder | *Mater. Horiz.* 9, 825–834 (2022) · Communication | 10.1039/d1mh01831k | 17 계: Bi2Te3 · CaMg2Sb2 · CaZn2Sb2 · CoSb3 · Ge · InSb · La3Te4 · Mg3Sb2 · PbS · PbSe · PbTe · Si · SnSe · TiC · TiN · TiNiSn · W (Table S1) | DFT 이상 강도 (자체 2 계) + 문헌 DFT 곡선 재적분 (15 계) + 문헌 실측 대조 |

**동기 (원문)**
- 반도체 · 에너지 재료는 파괴 인성이 낮아 응력 환경에서 쓰기 어렵다. 그런데 측정이 어렵고 보고값도 드물다: "reported fracture toughness values can be sparse, and well-defined methods to benchmark fracture toughness improvements are lacking" (p.825).
- 그래서 하한을 세워 두면 공학적으로 쓸모가 있다: "establishing a lower-limit for fracture toughness has wide-spread engineering utility" (p.825).
- G 는 실험으로 직접 얻을 수 없다: "experimental determination of the fracture energy G is not directly possible" (p.827). 계산은 결합을 직접 보니 G 를 낼 수 있다는 것이 출발점이다.

**기존 방식과의 차이**
- 다른 모형 (ref 16–20) 은 Griffith 근사 G = 2γ_s 와 슬랩 γ_s 계산 (Boettger 법 ref 14 · 15) 을 쓴다 (p.826).
- 이 논문은 "we do not use the Griffith approximation" 이라 쓰고, 이상 강도 곡선의 적분으로 G 를 낸다 (p.826).
- New concepts 상자는 비가역 과정을 담겠다고 말한다: "it aims to capture thermodynamically irreversible processes" (p.825).

**질문 · 답**
- 질문: DFT 이상 강도 곡선 적분으로 얻은 G 가 실측 K_IC 의 하한 노릇을 하는가?
- 답 (원문 주장): 단결정과는 "good agreement" 이고 (Fig. 3), 다결정에는 하한으로 작동한다 (Fig. 4).
- 예외: W 는 0 K 계산이라 실온 실측보다 훨씬 낮다 (Fig. 3b).

---

## 3. 핵심 수치 총정리 ★

템플릿 축 가운데 이온전도 σ · Ea · ESW · 전자구조 (gap) 는 이 논문에 없다. 아래는 기계 (파괴) 축뿐이다.

### 3a. 계산 — G_int · K_lim (Table S1 21 행 전부 · 방향은 Table S2 · SI 캡션)

부류: G_int = [계산·G_int] · K_lim = [계산·K_lim]. 사슬은 곡선 → G_int → K_lim 이다. 모든 값은 0 K 완전 결정이고, 곡선 출처는 '이 논문' 이 아니면 문헌 DFT 다.

G 열은 Table S1 에 단위가 인쇄되어 있지 않다. Table S3 의 J/m² 표기와 §3f 의 SI 곡선 재적분 (J/m³ × m) 으로 J/m² 임을 확인했다.

| 재료 | 모드 | 면 · 방향 | 곡선 출처 (SI 그림 · SI ref) | G_int (J/m²) | K_lim (MPa√m) |
|---|---|---|---|---|---|
| Bi2Te3 | II | (001)<502> | S1 · SI 1 (Li PRL 2017) | 0.02 | 0.02 |
| CaMg2Sb2 | II | (001)<100> | S2 · SI 3 | 0.40 | 0.17 |
| CaZn2Sb2 | II | (001)<100> | S3 · SI 3 | 0.30 | 0.13 |
| CoSb3 | II | (001)<100> | S4 · SI 4 | 1.38 | 0.46 |
| CoSb3 | I | <100> | S5 · SI 35 | 2.04 | 0.56 |
| Ge | I | <111> | S6 · SI 36 (Roundy & Cohen) | 3.95 | 0.80 |
| InSb | II | (111)<11-2> | S8 · SI 6 | 1.07 | 0.24 |
| La3Te4 | II | (001)<100> | S7 · SI 7 | 0.07 | 0.07 |
| Mg3Sb2 | II | <100> (면 미기재) | S9 · SI 3 | 0.18 | 0.10 |
| PbS | II | (001)<100> | S10 · SI 8 | 2.29 | 0.43 |
| PbSe | II | (001)<100> | S11 · SI 8 | 1.44 | 0.33 |
| PbTe | II | (001)<100> | S12 · SI 8 | 0.82 | 0.23 |
| PbTe | I | <100> | S13 · SI 8 | 1.27 | 0.28 |
| Si | I | <111> | S14 · SI 36 | 3.81 | 0.82 |
| SnSe | II | (100)<001> | S15 · SI 10 | 0.03 | 0.04 |
| **TiC** | II | (100)<011> | Fig. 2 · S16 · **이 논문** | 9.94 (Table S3 = 8.35 · §14) | **2.12** |
| **TiN** | II | (100)<011> | Fig. 2 · S17 · **이 논문** | 8.26 (Table S3 = 6.69 · §14) | **1.98** |
| TiNiSn | II | (111)<110> | S18 · SI 11 | 2.12 | 0.63 |
| TiNiSn | I | <111> | S19 · SI 11 | 4.31 | 0.90 |
| W | II | (110)<111> | S20 · SI 37 (Roundy et al.) | 1.85 | 0.91 |
| W | I | <100> (S21 캡션은 (110)<111> · §14) | S21 · SI 38 (Krenn et al.) | 1.70 | 1.00 |

모든 값은 [인쇄] Table S1 (SI p.2) · Table S2 (SI p.3) 다.

**K_lim 재계산** [카드 산술] — Table S1 의 G · E · μ · ν 를 그대로 넣었다.

- TiC (식 2): √(2×9.94×176×10⁹ / 0.78) = 2.118×10⁶ Pa√m → 2.12 ✓. Table S3 의 8.35 를 넣으면 1.94 가 되어 인쇄 K 와 맞지 않는다.
- TiN (식 2): √(2×8.26×180×10⁹ / 0.76) = 1.978×10⁶ → 1.98 ✓. 6.69 를 넣으면 1.78.
- Si (식 1): √(3.81×169×10⁹ / (1−0.2²)) = 0.819×10⁶ → 0.82 ✓. ν = 0.22 로 읽어도 0.82.
- W I (식 1): √(1.70×540×10⁹ / (1−0.28²)) = 0.998×10⁶ → 1.00 ✓.
- W II (식 2): √(2×1.85×161×10⁹ / 0.72) = 0.910×10⁶ → 0.91 ✓.
- Bi2Te3 (식 2): √(2×0.02×11×10⁹ / 0.73) = 0.0246×10⁶ → 0.025 (인쇄 0.02 는 소수 둘째 자리 반올림).
- 나머지 행도 PbS 를 빼면 인쇄값과 맞는다. PbS 는 √(2×2.29×30×10⁹/0.72) = 0.437 → 0.44 인데 인쇄는 0.43 이다 (반올림 수준 차이).

**이상 강도** [계산·σ_ideal] · [인쇄] p.827 · (100)/⟨011⟩ 전단 · PBE:

- TiC **32.5 GPa**
- TiN **29.8 GPa**
- 정점 변형: TiC ≈0.28–0.30 · TiN ≈0.20–0.22 [판독 Fig. 2a · ±0.02]
- 나머지 계의 σ_max 는 SI 곡선 판독값만 있다 → §3f.

### 3b. 입력 — 탄성 · 격자 (Table S1 · [입력·탄성])

캡션: "The elastic properties (E, μ, and ν) are isotropic values unless otherwise noted by a crystallographic direction in parenthesis." (SI p.2). 괄호 안은 SI 참고문헌 번호다 (위첨자를 글 층과 쪽 그림으로 갈랐다).

| 재료 | 격자 (Å) | E (GPa) | μ (GPa) | ν |
|---|---|---|---|---|
| Bi2Te3 | a=4.47, c=31.15 (1) | 15 (2) | 11 (2) | 0.27 (2) |
| CaMg2Sb2 | a=4.69, c=7.59 (3) | 69 (3) | 28 (3) | 0.22 (3) |
| CaZn2Sb2 | a=4.50, b=7.51 (3) | 52 (3) | 20 (3) | 0.30 (3) |
| CoSb3 | a=9.048 (4) | 145 (4) | 59 (4) | 0.23 (4) |
| Ge | a=4.075 (2) | 155 (<111>) (5) | 45 (2) | 0.19 (2) |
| InSb | a=6.648 (6) | 49 (6) | 19 (6) | 0.28 (6) |
| La3Te4 | a=9.686 (7) | 64 (7) | 25 (7) | 0.29 (7) |
| Mg3Sb2 | a=4.59, c=7.27 (3) | 48 (3) | 18 (3) | 0.31 (3) |
| PbS | a=5.994 (8) | 77 (8) | 30 (8) | 0.27 (8) |
| PbSe | a=6.207 (8) | 70 (8) | 28 (8) | 0.26 (8) |
| PbTe | a=6.56 (8) | 60 (8) | 24 (8) | 0.24 (8) |
| Si | a=3.686 (2) | 169 (<111>) (9) | 61 (2) | 0.2 (2) |
| SnSe | a=11.790, b=4.219, c=4.524 (10) | 41 (10) | 17 (10) | 0.21 (10) |
| TiC | a=4.3372 (마지막 '2' 가 위첨자인지 [미확인]) | 429 (출처 없음) | 176 (2) | 0.22 |
| TiN | a=4.2551 (같은 [미확인]) | 437 (출처 없음) | 180 (2) | 0.24 |
| TiNiSn | a=5.912 (11) | 172 (11) | 67 (11) | 0.28 (11) |
| W | a=3.17 (12) | 540 (<100>) (13) | 161 (<110>{100}) (12) | 0.28 (14) |

- **출처가 섞여 있다**:
  - SI ref 2 = Materials Project (Jain et al. APL Mater. 2013)
  - SI ref 5 = Ge 구조 설계 기술 보고서 (Salem et al.)
  - SI ref 9 = Si MEMS 학회 발표 (Kim, Cho & Muller)
  - SI ref 13 = Lazar & Podloucky PRB 78 (2008)
  - TiC · TiN 의 E 와 ν 에는 출처 표시가 없다 (자체 계산인지 [미확인]).
  - → K_lim 은 'DFT G_int × 출처가 섞인 탄성 입력' 이다 (§10-4).
- TiC ν = 0.22 는 K 재계산으로 확인했다. ν = 0.2 를 넣으면 2.09 가 되어 인쇄 2.12 와 맞지 않는다 [카드 산술].

### 3c. 실측 K_IC — 문헌에서 모은 값 (Table S2 · 본문 · 이 논문이 잰 것 아님)

모든 값은 [인쇄] Table S2 (SI p.3) 다. 본문 쪽이 함께 적힌 행은 p.829–831 에도 인쇄되어 있다.

| 재료 | 부류 | 실측 K (MPa√m) | 시료 · 방향 | 출처 (SI ref → 본문 ref) | 방법 · 비고 |
|---|---|---|---|---|---|
| Bi2Te3 | [실측·SC] | 0.042 ± 0.016 (본문 p.830) · Table S2 는 ±0.16 (§14) | (0001) | SI 15 → 47 (Lamuta, Nano Res. 2016) | 압입 (논문 제목) |
| Bi2Te3 | [실측·PC] | 0.6–0.7 | 다결정 | SI 16 → 53 (Shu, AFM 2019) | — |
| CoSb3 | [실측·PC] | 1.7 | 다결정 | SI 17 → 55 (Ravi, AIP 2008) | — |
| CoSb3 | [실측·PC] | 0.51 ± 0.06 | 다결정 | SI 18 → 56 (Eilertsen, JALCOM 2013) | — |
| CoSb3 | [실측·PC] | 0.82 ± 0.11 | 다결정 | SI 18 → 56 | — |
| Ge | [실측·SC] (Table S2 '<111>') · Fig. 4 범례는 'Polycrystalline' (§14) | 0.72–0.74 | <111> | SI 5 → 58 (Salem, Tech. Rep.) | — |
| La3Te4 | [실측·PC] | 0.68–0.71 | 다결정 | SI 19 → 54 (Ma, J. Mater. Sci. 2014) | — |
| PbS | [실측·PC] | 0.75 ± 0.04 | 다결정 | SI 8 → 31 (Li, ACS AMI 2017) | — |
| PbSe | [실측·PC] | 0.67 ± 0.05 | 다결정 | SI 8 → 31 | — |
| PbTe | [실측·PC] | 0.59 ± 0.02 | 다결정 | SI 8 → 31 | — |
| Si | [실측·SC] | 0.83 | <111> | SI 20 → 48 (Ericson, MSE 1988) | "determined by different methods" (p.830) |
| Si | [실측·SC] | 0.95 | <111> | SI 20 → 48 | 〃 |
| Si | [실측·SC] | 0.91 ± 0.09 | <110> | SI 21 → 49 (Yasutake, J. Mater. Sci. 1986) | 〃 · {111} · {110} 벽개면 (p.830) |
| SnSe | [실측·PC] | 0.76 ± 0.05 | 다결정 | SI 22 → 52 (Tyagi, RSC Adv. 2016) | — |
| SnSe | [실측·PC] | 4.0–4.2 | 다결정 | SI 23 → 51 (Ma C., 2019) | — |
| SnSe | [실측·PC] | 0.272–0.32 | 다결정 | SI 24 → 61 (Fu, Nano Energy) | — |
| TiC | [실측·PC] | 3.1–3.6 | 다결정 | SI 25 → 22 (Ono & Ueki) | 본문 "around 3.6" (p.830, ref 22 · 23) |
| TiC | [실측·SC] | 1.5–3.6 | "Range for all single crystal directions" | SI 26 → 23 (Maerky, TiC0.96) | Vickers 압입 · [100] 균열 · (001) 면 ~1.5 · 다른 방향 ~3.6 · 불확도 ~30 % (p.829) |
| TiC | [실측·PC] | ~7 | 합금 · 나노구조 | 본문 ref 64 · 69 | p.830 |
| TiN | [실측·PC (박막)] | 2.9 ± 0.1 | 다결정 (박막) | SI 27 → 24 (Buchinger, Mater. Des. 2020) | 본문 "about 2.3–2.9" (p.830) |
| TiN | [실측·PC (박막)] | 2.33 ± 0.5 | 다결정 (나노결정 박막) | SI 28 → 25 (Hu, J. Mater. Res. 2016) | — |
| TiNiSn | [실측·PC] | 1.86 | 다결정 | SI 29 → 57 (Everhart, Heliyon 2019) | — |
| W | [실측·SC] | 6.2 | <100> · RT | SI 30 → 50 (Gumbsch, Science 1998) | Fig. 3b 의 RT 점은 ≈8.7 [판독] · §14 |
| W | [실측·SC] | 2.4 | <100> · 70 K | SI 30 → 50 | Fig. 3b 의 70 K 점은 ≈3.6 [판독] · §14 |
| W | [실측·PC] | 5.1 | 다결정 | SI 31 → 59 (Gludovatz 2010) | — |
| W | [실측·PC] | 12.6 | 다결정 | SI 32 → 60 (Margevicius 1999) | — |

- Table S2 에 실측이 없는 계: CaMg2Sb2 · CaZn2Sb2 · InSb · Mg3Sb2. 이 4 계는 Table S1 에만 있다.
- 측정 방법은 TiC (Vickers) 와 Si ("different methods") 만 원문에 적혀 있다. 나머지는 [미확인].
- 원문은 실측 오차에 대해 이렇게 말한다: "Many of these measurements have an associated error upwards of 30% or more" (p.831).

### 3d. 부류 간 비 — 하한 판정용

[카드 산술] 이다. 비 = 실측 K (§3c) / 계산 K_lim (§3a). 이 비는 같은 양의 비교가 아니라 '하한이 지켜졌나' 를 보는 숫자다. 비 < 1 이면 하한 위반이다.

| 재료 · 실측 부류 | 비 (실측/계산) | 식 | 판정 |
|---|---|---|---|
| Bi2Te3 · SC | 1.7 (반올림 전 계산 K 기준) · 2.1 (인쇄 0.02 기준) | 0.042/0.0246 · 0.042/0.02 | 하한 지켜짐. 실측 하단 0.026 ≈ 계산 |
| Si · SC <111> | 1.01 · 1.16 | 0.83/0.82 · 0.95/0.82 | 거의 같다 |
| Si · SC <110> | 1.11 | 0.91/0.82 | 〃 |
| TiC · SC (범위) | 0.71–1.70 | 1.5/2.12 – 3.6/2.12 | **하단 (1.5) 에서 하한 위반** — 원문은 ~30 % 오차 안이라 본다 |
| Ge · Table S2 '<111>' | 0.90–0.93 | 0.72/0.80 – 0.74/0.80 | **하한 위반** (Fig. 4 에서도 대각선 아래 · §5.5) |
| W · SC RT | 6.2 (모드 I) · 6.8 (모드 II) | 6.2/1.00 · 6.2/0.91 | 하한이지만 '예측' 은 아님 |
| W · SC 70 K | 2.4 · 2.6 | 2.4/1.00 · 2.4/0.91 | 〃 |
| CoSb3 · PC | 0.91 (모드 I 0.56 대비) · 1.11 (모드 II 0.46 대비) | 0.51/0.56 · 0.51/0.46 | 짝짓는 모드에 따라 위반 · 비위반 |
| CoSb3 · PC | 1.46 · 3.0 (모드 I 대비) | 0.82/0.56 · 1.7/0.56 | 하한 |
| SnSe · PC | 6.8–105 | 0.272/0.04 – 4.2/0.04 | 하한 (두 자릿수까지 벌어짐) |
| La3Te4 · PC | ≈10 | 0.68–0.71/0.07 | 하한 |
| Bi2Te3 · PC | 30–35 | 0.6–0.7/0.02 | 하한 (원문 "~10×" p.831 은 둥근 표현) |
| PbS · PbSe · PbTe · PC | 1.7 · 2.0 · 2.1–2.6 | 0.75/0.43 · 0.67/0.33 · 0.59/0.28–0.23 | 하한 |
| TiC · PC | 1.5–1.7 | 3.1–3.6/2.12 | 하한 |
| TiN · PC (박막) | 1.18 · 1.46 | 2.33/1.98 · 2.9/1.98 | 하한 (2.33 의 오차 하단 1.83 < 1.98) |
| TiNiSn · PC | 2.1 · 3.0 | 1.86/0.90 · 1.86/0.63 | 하한 |
| W · PC | 5.1 · 12.6 | 5.1/1.00 · 12.6/1.00 | 하한 |

### 3e. 슬랩 2γ_s 와 적분 G_int (Table S3 · 부류가 달라 줄을 나눔)

모든 값은 [인쇄] Table S3 (SI p.4) 이고, 단위는 J/m² 다. 슬랩 설정은 Note S2 를 따른다 (진공 10 Å · 표면 원자 완전 이완 · SI p.3).

| 재료 · 면 | 부류 | 값 (J/m²) | 비고 |
|---|---|---|---|
| CoSb3 (100) | [계산·2γ_s] | 2.36 | 이완 슬래브 |
| CoSb3 (100) | [계산·G_int] | 1.38 | = Table S1 의 **모드 II** (001)<100> 전단값 |
| TiNiSn (111) | [계산·2γ_s] | 5.14 | — |
| TiNiSn (111) | [계산·G_int] | 4.31 | = Table S1 모드 I <111> 인장값 (같은 짝) |
| PbTe (100) | [계산·2γ_s] | 0.31 | — |
| PbTe (100) | [계산·G_int] | 1.27 | = Table S1 모드 I <100> 인장값 (같은 짝) |
| TiC (100) | [계산·2γ_s] | 3.22 | — |
| TiC (100) | [계산·G_int] | 8.35 | Table S1 은 9.94 (전단 · §14) |
| TiN (100) | [계산·2γ_s] | 2.44 | — |
| TiN (100) | [계산·G_int] | 6.69 | Table S1 은 8.26 (전단 · §14) |

비 G_int / 2γ_s [카드 산술]:

- CoSb3 0.58 · TiNiSn 0.84 · PbTe 4.10 · TiC 2.59 · TiN 2.74.
- 같은 모드 짝 (인장 vs 표면) 은 TiNiSn · PbTe 둘뿐이다. 그 둘조차 0.84 와 4.10 으로 방향이 반대다.
- CoSb3 의 모드 I 값 (2.04) 을 짝으로 쓰면 비는 0.86 이 된다.

### 3f. SI 곡선 판독 재적분 — 인쇄 G 검산

판독 방법:

- 크롭에서 가장 가까운 두 눈금 사이를 선형 보간해 자료점을 읽었다. 축 배수와 잘린 정점은 SI 쪽 그림에서 읽었다 (★ 표시).
- 면적은 사다리꼴 합으로 구했다. 붉은 외삽선은 SI 캡션대로 마지막 자료점과 응력 0 끝점을 잇는 직선으로 넣었다.
- 판독 오차는 자료점이 촘촘한 곡선에서 G ±5 %, 꼬리가 길거나 자료점이 드문 곡선에서 ±10 % 다.
- 변위는 Å (= 10⁻¹⁰ m) 로 적는다. 1 Å × 1 GPa = 0.1 J/m².

| 그림 | 계 · 모드 | σ_max ≈ (Pa) | 정점 변위 ≈ (Å) | 끝 처리 | 판독 G ≈ (J/m²) | 인쇄 G (Table S1) | 붉은 외삽 몫 ≈ |
|---|---|---|---|---|---|---|---|
| S1 | Bi2Te3 II | 1.62×10⁸ ★ | 0.73–0.87 | 자료 (1.48, 0.85×10⁸) → 외삽 1.9 | 0.019 | 0.02 | 9 % |
| S2 | CaMg2Sb2 II | 4.09×10⁹ | 1.03 | (1.43, 1.71×10⁹) → 1.58 | 0.40 | 0.40 | 3 % |
| S3 | CaZn2Sb2 II | 4.0×10⁹ | 1.15–1.24 | 자료점 0 at 1.37 | 0.30 | 0.30 | 0 |
| S4 | CoSb3 II | 7.15×10⁹ | 1.9–2.0 | (2.7, 3.7×10⁹) → 자료점 0 at 3.0 | 1.4 | 1.38 | 0 |
| S5 | CoSb3 I | 12.8×10⁹ | 2.06 | 자료점 0 at 2.55 | 2.0 | 2.04 | 0 |
| S6 | Ge I | 14.6×10⁹ ★ | 0.7–0.8 | 곡선이 −1.4 Å 에서 시작 · 7 Å 에서도 0.7×10⁹ (0 에 안 닿음) | 4.9 (−1.4 Å 부터) / 3.9 (0 부터) | 3.95 | — |
| S7 | La3Te4 II | 9.9×10⁸ ★ | 0.59 | (0.79, 6.65×10⁸) → 1.29 | 0.068 | 0.07 | 25 % |
| S8 | InSb II | 2.43×10⁹ | 3.0–3.3 | (5.85, 0.98×10⁹) → 보간선 0 at 6.0 | 1.06 | 1.07 | ≈1 % (보간 꼬리) |
| S9 | Mg3Sb2 II | 1.98×10⁹ ★ | 0.11 (x 축 10⁻¹¹ m) | (0.131, 1.86×10⁹) → 0.06×10⁹ at 0.136 | 0.18 | 0.18 | 0 |
| S10 | PbS II | 7.05×10⁹ ★ | 2.3 | (3.15, 5.9×10⁹) → 6.15 | 2.25 | 2.29 | **39 %** |
| S11 | PbSe II | 5.15×10⁹ | 2.0 | (3.53, 3.32×10⁹) → 5.0 | 1.43 | 1.44 | 17 % |
| S12 | PbTe II | 3.46×10⁹ | 1.85 | (3.6, 0.95×10⁹) → 4.35 | 0.80 | 0.82 | 4 % |
| S13 | PbTe I | 5.55×10⁹ ★ | 0.95 | (4.35, 0.53×10⁹) → 5.15 | 1.16 | 1.27 | 2 % |
| S14 | Si I | 2.17×10¹⁰ | 1.17 | (2.65, 0.51×10¹⁰) → 2.95 | 3.7 | 3.81 | 2 % |
| S15 | SnSe II | 5.92×10⁸ | 0.37 | 톱니 꼬리 → 0.05×10⁸ at 1.05 | 0.030 | 0.03 | 0 (첫 급락 0.41 Å 뒤 면적이 48 %) |
| S16 | TiC II | 3.25×10¹⁰ | 1.5–1.75 | (5.22, 0.88×10¹⁰) → 자료점 0 at 5.27 | 9.6 | 9.94 (S3: 8.35) | 0 |
| S17 | TiN II | 2.97×10¹⁰ | 1.25 | 마지막 (5.9, 0.12×10¹⁰) (0 에 안 닿음) | 8.0 | 8.26 (S3: 6.69) | 0 |
| S18 | TiNiSn II | 10.5×10⁹ | 1.9–2.0 | (2.8, 3.85×10⁹) → 2.88 | 2.1 | 2.12 | 1 % |
| S19 | TiNiSn I | 2.07×10¹⁰ | 2.65 | (3.03, 0.4×10¹⁰) → 3.05 | 4.2 | 4.31 | <1 % |
| S20 | W II | 1.79×10¹⁰ ★ | 0.8–1.08 | (1.66, 0.70×10¹⁰) · 선 끝 (1.8, 0.31×10¹⁰) (0 에 안 닿음) | **2.2** | **1.85** | — |
| S21 | W I | 3.06×10¹⁰ | 0.45 | 자료점 0 at 0.86 | 1.7 | 1.70 | 0 |
| S22 | Bi2Te3 나노쌍정 <501> | 6.01×10⁸ | 3.82 | (5.5, 2.13×10⁸) → 수직 붉은 선으로 0 | 0.18 | 인쇄 없음 | 수직 절단 |

판독 대조로 드러난 것:

- **대부분 맞다.** 21 개 가운데 18 개가 ±10 % 안이다.
- **TiC · TiN 은 Table S1 값 쪽을 지지한다.** Table S3 값 (8.35 · 6.69) 과는 16–19 % 어긋난다.
- **W 전단 (S20)** 은 판독 적분 ≈2.2 (마지막 자료점까지 2.17) 로 인쇄 1.85 보다 ≈+18 % 크다. 판독 근거라 확정은 아니다 (§14).
- **Ge (S6)** 는 '변위 0 부터' 적분하면 3.9 로 인쇄 3.95 와 맞는다. 곡선 시작점 (−1.4 Å) 부터면 4.9 다. 원점 처리가 원문에 설명되어 있지 않다.
- **나노쌍정 (S22)**: G_twin/G_pristine ≈ 0.18/0.019 ≈ 9.5 → K 비 ≈ √9.5 ≈ 3.1. 원문의 "2–4 fold" 안이다 [카드 산술].

---

## 4. 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 대상 · 곡선 출처

- 자체 DFT 는 **TiC · TiN** 두 계뿐이다 (p.827). 고른 이유: "their mechanical properties are of interest for practical applications and their fracture behavior is relatively well characterized experimentally and computationally".
- 나머지 15 계 (19 곡선) 는 문헌 이상 강도 곡선이다: "the ideal stress–strain curves for the other compounds can be found elsewhere.30–42" (p.827). 그림별 출처는 §3a 표.
- 시료 합성 · 측정은 없다. 실측은 모두 문헌값이다 (§3c).
- 재료 제조사 · 등급 · 입자 크기 → 해당 없음 (계산 논문). 실측 문헌의 시료 조건 → [미확인].

### 4b. DFT 설정 (자체 TiC · TiN · p.827)

- 코드: VASP (판본 [미확인])
- 범함수: PBE · PAW (ref 27–29) · vdW [미확인] (언급 없음)
- 평면파 cutoff: 500 eV — "gave good convergence for the total energies"
- 수렴: 전자 1×10⁻⁶ eV · 힘 1×10⁻² eV Å⁻¹ (구조 최적화)
- k 점: "Γ-centered Monkhorst–Pack scheme with a fine resolution of 2π × 1/40 Å⁻¹"
- 하중: "The detailed quasi-static mechanical loading setup of TiC and TiN is similar to our previous calculations on thermoelectric materials.30–32"
- 슈퍼셀 · 원자 수 · 변형 간격 · 각 변형 단계의 원자 · 다른 셀 성분 이완 · 스핀 · DFT+U → [미확인]
- 변형 간격은 Fig. 2a 자료점으로 보아 ≈0.02 다 [판독].

### 4c. 하중 조건

- TiC · TiN: "shear stresses were applied to TiC and TiN along the (100)/⟨011⟩ slip system resulting in mode II fracture" (p.827).
- 문헌 계: Table S2 의 면 · 방향 (§3a). 인장 → 모드 I, 전단 → 모드 II.
- 온도: 0 K 정적 — "representative of 0 K conditions for a perfect single crystal" (p.829).

### 4d. 후처리 (SI Note S1 · p.827)

1. **변형 → 변위**: "multiplying the strain by the relevant lattice parameter. The relevant lattice parameter is the length of the unit cell along the crystallographic direction in which the crystal is being pulled either in tension or shear." 예: 입방 <100> → a · BCC <111> → (√3/2)a (SI p.1).
   - TiC · TiN 실제 적용 [카드 산술]: S16 끝 변위 5.27 Å ÷ Fig. 2a 파괴 변형 ≈0.86 ≈ 6.1 Å ≈ √2 × 4.337 = 6.13 Å. TiN 은 5.9 Å ÷ 0.978 = 6.03 Å ≈ √2 × 4.255 = 6.02 Å. 즉 ⟨011⟩ 전단에 **L = a√2** (관습 입방 셀의 면 대각선) 를 썼다 (§10-1).
2. **적분**: "numerical integration was performed in MATLAB using interpolant fitting between data points" (p.827). S18 에는 보간선이 자료점 위로 솟는 흔적 (≈2.65 Å) 이 보인다 [판독].
3. **외삽**: "In some cases, linear regressions were used to approximate the stress–displacement relation at the largest displacements" (p.827). SI 캡션 기준 붉은 선은 대개 "linear extrapolation of the last two data points" 다.
   - 외삽이 들어간 곡선: S1 · S2 · S7 · S11 · S12 · S13 ("last few") · S18 · S19 · S22.
   - S10 (PbS) 은 "second to last and third to last data points" 로 그었다.
4. **K**: Table S1 의 E · μ · ν 를 식 (1) (모드 I) 또는 식 (2) (모드 II) 에 넣었다 (p.828).
5. **결함 예시**: Bi2Te3 나노쌍정 곡선 (문헌 SI ref 1) 을 같은 방식으로 적분했다 (Fig. S22 · p.831).

### 4e. 슬랩 표면 에너지 (SI Note S2)

- 식: γ = (E_slab − N·E_bulk)/(2A) (SI ref 33 · 34 = Hao et al.)
- "the slab direction is surrounded by a vacuum region of 10 Å to decouple the slab. All the surface atoms are fully relaxed to optimize the surface structure." (SI p.3)
- 대상: CoSb3 (100) · TiNiSn (111) · PbTe (100) · TiC (100) · TiN (100) (Table S3).
- 슬랩 두께 · k 점 · 종단 선택 → [미확인].

### 4f. 실측 대조

- 단결정 대조는 Fig. 3a · Table S2, 다결정 대조는 Fig. 4 · Table S2.
- TiC 단결정은 Vickers 압입이고, 원문은 그 불확도를 "~30%" 로 적었다 (p.829).

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 원리 그림 (Fig. 1 · p.826)

정량 그림이 아니다 (축 단위만 있고 눈금이 없다).

- **왼쪽 패널**: "Energy / Area (J/m²)" 대 "Displacement (m)".
  - S 자 곡선을 따라 before fracture → intermediate (잘록한 막대) → after fracture (두 조각) 로 바뀐다.
  - 식 G ~ ∫_i^f dE(ε)/A(ε) 가 인쇄되어 있다.
- **오른쪽 패널**: "Stress (J/m³)" 대 "Displacement (m)".
  - 'weak direction' 의 낮은 돔, 'strong direction' 의 높은 돔, 'with defects' 의 뾰족한 봉우리 셋이 겹쳐 있다.
  - "G (J/m²) ~ Area under curve" 가 인쇄되어 있다.
- 캡션: "These defect structures may or may not increase fracture energy. For this work, we integrated under the curve for the weakest crystallographic direction, probing the lower-limit of fracture toughness."

### 5.2 TiC · TiN 이상 전단 (Fig. 2 · p.827–828 · S16 · S17)

**Fig. 2a** — 축: 전단 변형 0–1.2 · 전단 응력 −5–40 GPa (크롭으로 봄).

- **TiC (검은 사각)**
  - 첫 점 (0.02, ≈4 GPa) [판독]
  - 정점 32.5 GPa [인쇄 p.827], 정점 변형 ≈0.28 (0.26–0.30 평탄) [판독 ±0.02]
  - 그 뒤 거의 선형으로 떨어져 0.6 에서 ≈17.5 GPa, 0.76 에서 ≈7.7 GPa [판독 ±1 GPa]
  - 0.78 에서 ≈2.5 GPa 로 꺾인다 (오목점) [판독]
  - 0.86 에서 ≈9 GPa 로 다시 오른 뒤, ≈0.88 에서 선이 0 아래로 꺾여 내려간다 (파괴) [판독]
- **TiN (붉은 원)**
  - 첫 점 (0.02, ≈5 GPa) [판독]
  - 정점 29.8 GPa [인쇄], 정점 변형 ≈0.21 [판독 ±0.02]
  - 0.4 에서 ≈18.5 GPa, 0.8 에서 ≈4.5 GPa
  - 0.95 에서 ≈3 GPa, 0.98 에서 ≈1.5 GPa (오목점) [판독]
  - 1.0–1.1 에서 ≈2 GPa 로 끝난다 [판독]
- **두 곡선의 관계**
  - 초기 기울기는 TiN 이 조금 크다 (0.1 에서 TiN ≈21 · TiC ≈19 GPa).
  - 두 곡선은 변형 ≈0.18–0.19, ≈29 GPa 부근에서 엇갈린다 [판독 ±0.02 · ±1 GPa].
  - 정점 뒤에는 TiN 이 내내 아래에 있다.

**Fig. 2b** — 결합 길이 2–6 Å 대 전단 변형 0–1.2 (크롭으로 봄).

- **Ti1–C1** (검정): ≈2.15 → ≈2.03 Å 로 평탄하다가 0.9–0.98 에서 ≈2.2 Å.
- **Ti1–C2** (빨강): ≈2.18 Å 에서 꾸준히 늘어 0.78 에서 ≈4.1, 0.8 에서 ≈4.55, 0.98 에서 ≈4.82 Å (0.78–0.80 에서 뛴다).
- **Ti1–Ti2 (TiC · 파랑 세모)**: ≈3.07 → 0.78 에서 ≈4.52 Å, **0.80 에서 ≈3.75 Å 로 급락**, 0.87 까지 ≈3.78, 0.89 이후 ≈4.3 Å.
- **Ti1–N1** (초록): ≈2.1 → ≈2.0 Å 로 0.98 까지 평탄.
- **Ti1–N2** (보라): ≈2.15 → 0.95 에서 ≈4.35, **0.98 에서 ≈5.15 Å 로 도약**.
- **Ti1–Ti2 (TiN · 금색 세모)**: ≈3.02 → 0.95 에서 ≈4.8, **0.98 에서 ≈2.93 Å 로 급락**.
- 결합 길이 판독은 모두 [판독 ±0.05 Å].
- 원문은 "The discontinuity in bond length at the point of maximum strain is indicative of fracture." 라고 쓴다.
- 관측: 불연속은 응력 정점 (TiC 0.28 · TiN 0.21) 이 아니라 변형 끝 쪽에서 나온다 (TiC ≈0.78–0.80 · TiN ≈0.95–0.98). 그 자리는 Fig. 2a 의 오목점과 겹친다. 원문의 'maximum strain' = 계산한 변형의 끝이다.
- 범례에 'Ti1-Ti2' 가 두 번 있다 (TiC · TiN). 표지 모양으로만 가를 수 있다.

**Fig. 2c** — 구조 그림 (정량 아님).

- **TiC**: 전단 변형 0.276 (정점 부근 · 기울어진 사방 격자) · 0.777 (크게 기운 격자) · 0.890 (보는 방향이 바뀐 정렬 격자 · 위로 C 가 튀어나온 층).
- **TiN**: 0.209 (정점 부근) · 0.978 (고리 · 사각 고리 모양으로 끊긴 망).
- 캡션: "right before failure and at the point of failure".
- 관측: TiC 0.890 그림은 끊긴 망이 아니라 다시 정렬된 격자처럼 보인다. 원문은 "there may be energetic competition between fracture and structural phase transformations, but the energy landscape is expected to be close enough to provide a realistic estimate of the fracture energy regardless" (p.828) 라고만 적었다 (§10-7).

**S16 · S17 과의 대응** [카드 산술]

- TiC: S16 정점 3.25×10¹⁰ Pa = 32.5 GPa ✓. 변위 = 변형 × ≈6.1 Å (§4d).
- TiN: S17 끝 (5.9 Å, 1.2 GPa) = Fig. 2a 변형 0.978 의 오목점이다. 즉 TiN 은 0.978 까지만 적분했다 (Fig. 2a 의 1.0–1.1 구간 제외).

### 5.3 SI 곡선 (Fig. S1–S21 · SI p.5–10)

공통: 축 이름은 "Shear Stress (J/m³)" 또는 "Tensile Stress (J/m³)" 대 "Displacement (m)" 다. 정량 판독은 §3f 표에 모았고, 여기는 모양의 특징만 적는다.

- **S1 Bi2Te3 (001)<502>** (fig_S1_p5 · fig_S3)
  - 자료점 11 개, 0.03×10⁷ 에서 출발한다.
  - 정점은 ≈16.2×10⁷ (0.73 Å) ★, 그다음 점이 16.0 (0.87 Å) 이다.
  - 11.5 (1.32) → 8.5 (1.48) 로 내려간 뒤 붉은 선이 ≈1.9 Å 에서 0 에 닿는다.
- **S2 CaMg2Sb2 (001)<100>**: 자료점 30 개 남짓으로 매끈한 돔이다. 정점 4.09×10⁹ (1.03 Å) → 1.71×10⁹ (1.43) → 붉은 선 0 at 1.58.
- **S3 CaZn2Sb2** (fig_S1)
  - 출발 직후 0.04–0.09 Å 에서 0.17×10⁹ 두 점이 같은 높이다 (작은 계단).
  - 그 뒤 거의 선형으로 올라 4.0×10⁹ 평탄 (1.15–1.24) 에 닿는다.
  - 3.75 (1.28) · 3.33 (1.33) 을 지나 자료점 0 (1.37) 으로 수직에 가깝게 떨어진다.
- **S4 CoSb3 전단**: 정점 7.15×10⁹ (≈2.0 Å) → 6.3 (2.5) → **3.92 (2.6) 로 급락** → 3.7 (2.7) → 자료점 0 (3.0).
- **S5 CoSb3 인장** (fig_S5 · fig_S7): 오목하게 올라 정점 12.8×10⁹ (2.06 Å) → 12.5 (2.2) → 7.5 (2.35) → 1.1 (2.5) → 0 (2.55).
- **S6 Ge 인장**
  - 곡선이 −1.4 Å (0.8×10⁹) 에서 시작해 가파르게 오르고, 정점은 ≈14.6×10⁹ (0.7–0.8 Å) ★ 다.
  - 어깨 ≈12.3 (1.7) · 11.2 (2.0) 을 지나 **2.0–2.4 Å 에서 11.2 → 5.1 로 급락**한다.
  - 볼록한 긴 꼬리가 7 Å 에서 ≈0.7×10⁹ 로 남고, 가는 선은 8 Å 까지 수평으로 이어진다.
  - 음의 변위 출발은 설명이 없다.
- **S7 La3Te4**: 자료점 9 개. 정점 ≈9.9×10⁸ (0.59 Å) ★ → 8.0 (0.69) → 6.65 (0.79). 그 뒤 붉은 선이 **0.79 → 1.29 Å 를 혼자 메운다** (면적의 ≈25 %).
- **S8 InSb (111)<11-2>**: 자료점 50 개 남짓의 매끈한 넓은 돔이다. 정점 2.43–2.44×10⁹ (3.0–3.3 Å) → 0.98 (5.85) → 보간선이 수직으로 0 (6.0) 에 닿는다.
- **S9 Mg3Sb2**: x 축이 **10⁻¹¹ m** 로 다른 그림보다 열 배 작은 척도다. 정점 ≈1.98×10⁹ (≈11×10⁻¹¹ m) ★ → 1.86 (12.6–13.1) → 0.06 (13.6×10⁻¹¹ m) 로 수직 낙하.
- **S10 PbS** (fig_S9_p7 · fig_S11)
  - 거의 직선으로 올라 정점 7.05×10⁹ (2.3 Å) ★ 에 닿고, 5.9 (3.1–3.2) 까지 천천히 내려간다. 짧은 검은 선은 3.5 Å 까지 이어진다.
  - **붉은 선이 3.15 → 6.15 Å (3 Å 길이)** 를 메운다 — 면적의 ≈39 %.
- **S11 PbSe** (fig_S9)
  - 정점 5.15×10⁹ (2.0 Å) → 어깨 4.7 (2.5–2.7) → 3.85 (3.0–3.3) → 3.32 (3.53).
  - 붉은 선이 5.0 Å 까지 간다 (≈17 %).
- **S12 PbTe 전단**
  - 정점 3.46×10⁹ (1.85 Å) → 어깨 3.2 (2.2–2.3) → 0.95 (3.6).
  - 붉은 선 4.35 Å (≈4 %).
- **S13 PbTe 인장** (fig_S13_p8 · fig_S15)
  - 매우 가파르게 올라 0.95 Å 에서 정점 ≈5.55×10⁹ ★.
  - 볼록하게 떨어져 0.53 (4.35) 이 되고, 붉은 선이 5.15 Å 까지 간다.
- **S14 Si 인장 <111>**
  - 정점 2.17×10¹⁰ (1.17 Å) → 평탄 ≈2.05–2.1 (1.2–1.6) → 1.72 (1.88) → **1.47 (1.92) 로 계단 낙하**.
  - 0.51 (2.65) 까지 내려간 뒤 붉은 선 2.95 Å.
- **S15 SnSe (100)<001>** (fig_S13)
  - 정점 5.92×10⁸ (0.37 Å) → 3.42 (0.41) 로 급락 → 3.76 (0.46) → 2.1 (0.51).
  - 그 뒤 1.8–2.7×10⁸ 톱니 꼬리가 1.0 Å 까지 이어지고, 0.05 (1.05) 에서 끝난다.
  - 첫 급락 뒤 면적이 전체의 ≈48 % 다 (§10-6).
- **S16 TiC**
  - 정점 3.25×10¹⁰ (1.5–1.75 Å 평탄) 뒤 거의 선형으로 내려가 0.75 (4.55) 가 된다.
  - **0.23 (4.68) 로 꺾였다가 0.88 (5.22) 로 다시 오르고**, 자료점 0 (5.27) 에서 끝난다.
  - 이 모양은 Fig. 2a 의 0.78 오목점 · 0.86 반등과 같다.
- **S17 TiN** (fig_S17_p9 · fig_S19): 정점 2.97×10¹⁰ (1.25 Å) 뒤 볼록하게 긴 꼬리가 이어져 0.3 (5.7) → 0.12 (5.9) 로 끝난다. 0 까지 외삽하지 않았다.
- **S18 TiNiSn 전단**
  - 정점 10.5×10⁹ (1.9–2.0 Å) → 9.05 (2.7) → 3.85 (2.8) → 붉은 선 2.88 Å.
  - 2.65 Å 부근에서 보간선이 자료점 위로 ≈9.5 까지 솟는다 (보간 인공물).
- **S19 TiNiSn 인장** (fig_S17): 오목하게 올라 정점 2.07×10¹⁰ (2.65 Å) → 1.93 (2.88) → 0.40 (3.03) → 붉은 선 3.05 Å.
- **S20 W 전단 (110)<111>**
  - 자료점이 원점 포함 7 개뿐이다: 0.8 (0.25 Å) · 1.48 (0.52) · ≈1.78 (0.8) ★ · ≈1.79 (1.08) ★ · 1.52 (1.37) · 0.70 (1.66) (단위 ×10¹⁰).
  - 선은 1.8 Å, 0.31×10¹⁰ 에서 끊긴다. 0 에 닿지 않고, 붉은 외삽도 없다.
  - 판독 적분 ≈2.2 J/m² vs 인쇄 1.85 (§14).
- **S21 W 인장** (fig_S21 · 제목까지 다 보임)
  - 0.155–0.165 Å 에서 1.90 → 1.71×10¹⁰ 작은 되꺾임이 있다.
  - 정점 3.06×10¹⁰ (0.45 Å), 대칭에 가까운 돔으로 0.04 (0.86 Å) 에서 끝난다.
  - 캡션은 "(110)<111>" 이고 Table S1/S2 는 "Mode I <100>" 이다 (§14).

### 5.4 단결정 대조 (Fig. 3 · p.829–830)

**Fig. 3a** — 로그–로그 · 두 축 모두 10⁻²–10¹ MPa m^0.5 · 대각선 아래는 회색. 판독은 로그 눈금 보간이며 오차는 ±0.05 decade.

- **Bi2Te3 (보라 원)**: (계산 ≈0.023 · 실측 ≈0.041), 오차 막대 ≈0.025–0.058. 인쇄값 0.042 ± 0.016 과 맞는다.
- **Si (주황 원 겹침)**: 계산 ≈0.83 · 실측 ≈0.85–0.95. 대각선 위 · 바로 붙어 있다.
- **TiC (자주 별)**: 계산 ≈2.2 · 실측 ≈2.65, 오차 막대 ≈1.5–3.6. 막대 아래 끝이 대각선 아래로 내려간다.
- **W (빨강 사각)**: x ≈0.97 (0.91 · 1.00 두 모드가 겹친 것으로 보임). 'W (RT)' 실측 ≈6.4 (막대 ≈4.6–8.0), 'W (70 K)' ≈2.45 (막대 ≈2.0–2.8).
- 캡션: "This plot demonstrates good agreement between single crystal experiments and calculation for all materials except for tungsten due to the temperature dependent fracture behavior in tungsten shown in panel b."

**Fig. 3b** — K_IC (MPa m^1/2) 0–30 대 온도 0–500 K · Gumbsch et al. (1998) 빨강 사각과 'This work' 검은 별. 판독 오차는 ±5 K · ±0.3 MPa√m.

| 온도 (K) | K_IC (MPa√m) [판독] |
|---|---|
| ≈70 | ≈3.6 |
| ≈296 | ≈8.7 |
| ≈355 | ≈9.8 |
| ≈378 | ≈12.7 |
| ≈400–420 | ≈14.3 · ≈15.6 (두 점) |
| ≈473 | ≈27.3 (최대) |

- 검은 별은 (0 K, ≈1.0) 에 있다 — W 모드 I 1.00 으로 보인다.
- 70 K 점에서 별까지 **점선**이 이어진다.
- 산술 [카드 산술]: 점선의 기울기는 (3.6 − 1.0)/70 ≈ 0.037 MPa√m/K 다. 바로 옆 자료 구간 (70 → 296 K) 의 기울기는 (8.7 − 3.6)/226 ≈ 0.023 이다. 이 기울기로 0 K 까지 직선으로 늘이면 3.6 − 70×0.023 ≈ 2.0 MPa√m 가 된다. 즉 '0 K 연장이 별과 맞는다' 는 점선을 별에 닿게 그린 결과다 (§10-8).
- 원문: "Extending the curve from Gumbsch et al. to 0 K agrees well with our 0 K DFT calculation" (Fig. 3 캡션). 본문은 "Our estimation for the fracture toughness of single crystal W is in better agreement with low temperature measurements extrapolated to 0 K" (p.830).
- 저자 해석: 텅스텐은 연성–취성 전이로 저온에서 인성이 크게 준다: "This phenomena is fairly common in other body-centered cubic (BCC) refractory metals, whereas other structures can be less sensitive to changes in temperature." (p.830). 이 문장은 BCC 전반에 대한 일반화이고, 근거 문헌은 ref 50 · 66 · 67 이다.
- ⚠ Fig. 3a · Table S2 의 W 70 K = 2.4 · RT = 6.2 와 Fig. 3b 의 70 K ≈3.6 · ≈296 K ≈8.7 이 같은 문헌 (Gumbsch) 인데 서로 다르다 (§14).

**본문 수치 (p.829–830)**

- TiC
  - 단결정 Vickers: "~1.5 MPa √m for a crack aligned in the [100] direction on the (001) plane, but can be as high as ~3.6 MPa √m for other crystallographic orientations" [인쇄].
  - 계산: "~2.1 MPa √m, which is in good agreement with these experiments given the uncertainty of the experimental method (~30%)" [인쇄].
  - 관측: 계산 2.12 는 가장 낮은 단결정 실측 1.5 보다 41 % 높다 [카드 산술: 2.12/1.5 = 1.41]. 원문은 이를 오차로 설명한다.
  - 원문은 혼합 모드 가능성도 적었다: "the loading conditions realized experimentally may not be strictly mode I or II, but can have mixed character" (p.829).
- Si: "our value of K = 0.82 is directly comparable to the values K = 0.83, 0.95, and 0.91 MPa √m (determined by different methods) for cracks propagating in the {111} and {110} cleavage planes" [인쇄].
- Bi2Te3: "our calculated fracture toughness (~0.02 MPa √m) corresponds to the lower bound of the experimental value for a single crystal (0.042 ± 0.016 MPa √m)" [인쇄].

### 5.5 다결정 대조 (Fig. 4 · p.830)

Fig. 4 — 로그–로그 · 세로 10⁻²–10² · 가로 10⁻²–10¹ MPa m^0.5 · 대각선 아래 회색 · 범례 17 항목. 판독 오차는 ±0.05 decade.

| 범례 항목 | 계산 x ≈ | 실측 y ≈ | 비고 |
|---|---|---|---|
| Bi2Te3 다결정 | 0.023 | 0.61 | — |
| SnSe 다결정 (세 점) | 0.037 | 3.9 · 0.73 · 0.28 | 가장 높은 점이 대각선에서 ≈2 decade 위 |
| La3Te4 다결정 | 0.069 | 0.65 | — |
| PbTe 다결정 | ≈0.25 | 0.55 | 0.23 과 0.28 사이에 찍힘 |
| PbSe 다결정 | ≈0.32 | 0.63 | — |
| PbS 다결정 | ≈0.43 | 0.71 | — |
| CoSb3 다결정 (세 점) | ≈0.50 | 1.62 · 0.75 · 0.48 | 0.46 과 0.56 사이에 찍힘 · 가장 낮은 점은 사실상 대각선 위 |
| TiNiSn 다결정 | ≈0.74 | 1.73 | 가로 막대가 0.63–0.90 을 덮는 것으로 보임 |
| **Ge 다결정 (열린 마름모)** | ≈0.79 | **≈0.70** | **대각선 아래** |
| W 다결정 (열린 사각 두 점) | ≈0.97 | ≈11.8 · ≈4.8 | — |
| W 단결정 RT · 70 K | ≈0.97 | ≈5.6 · ≈2.4 | Fig. 3a 와 같은 점 |
| TiN · TiC 무리 | ≈2.0–2.1 | ≈2.2–3.8 | TiC 단결정 막대 하단 ≈1.5 |

- 'Si – Polycrystalline' (열린 원) 은 단결정 원과 겹쳐 따로 보이지 않는다 [판독 불가]. 이 범례 항목에 대응하는 Table S2 값도 없다 (§14).
- 캡션: "these calculations serve as a lower bound for polycrystalline fracture toughness".
- 본문: "Even though experimental fracture toughness values can vary drastically for the same material, the estimated K provides a realistic lower bound for fracture toughness." (p.830).
- TiN 박막: "about 2.3–2.9 MPa √m, in good agreement with our lower-bound calculation of 1.98 MPa √m" (p.830) [인쇄].
- 저자 해석 · 인과: "Experimental values much larger than the estimated lower-limit are likely due to additional toughening mechanisms not captured by the present method, such as the effects of polycrystallinity." · "discrepancies ... can be attributed to other sample characteristics such as the grain size, or shortcomings in the measurement methods themselves" (p.830).

### 5.6 결함 (Fig. S22 · p.831)

축: Stress (원문 표기 'J/m^-3' · §14) 0–7×10⁸ 대 변위 0–6 Å. 크롭으로 봄.

- **검정 — 무결함 · 약한 <502> 방향**
  - 정점 ≈1.62×10⁸ (0.75–0.85 Å) → 0.85 (1.48) → 붉은 선 1.9 Å.
- **파랑 — 나노쌍정 · <501> 방향**
  - 0.87 (0.28) · 1.55 (0.6) · 2.08 (0.93) · 2.78 (1.25) · 3.04 (1.58) · 3.57 (1.9) · 3.87 (2.2) · 4.72 (2.5) · 4.97 (2.85) · 5.38 (3.15) · 5.69 (3.5) 로 거의 선형으로 오른다.
  - 정점 6.01 (3.82) 에 닿은 뒤 4.53 (4.17) → 2.55 (4.5) → 최소 1.6 (4.85) → 1.81 (5.15) → 2.13 (5.5) 이 된다.
  - 마지막에 **수직 붉은 선**으로 0 에 떨어진다.
  - 단위는 ×10⁸ Pa · Å 이고 모두 [판독 ±0.1×10⁸ · ±0.05 Å].
- 두 곡선은 0.6 Å 부근까지 겹치다가 갈라진다.
- 원문: "the integral stress–displacement method revealed that nanotwinning improved fracture toughness by a factor of 2–4 relative to the defect free material." (p.831). SI 캡션은 "thus we expect a 2-4 fold increase in fracture toughness".
- 판독 산술 (§3f): G 비 ≈9.5, K 비 ≈3.1 → 주장 범위 안이다.
- 단서:
  - 두 곡선은 방향이 다르다 (<502> vs <501>).
  - 쌍정 곡선의 끝은 응력 2.1×10⁸ 에서 수직으로 잘랐다. 끝점 선택이 면적을 정한다.

### 5.7 슬랩 vs 적분 (SI Note S2 · Table S3 · p.831)

- 원문: "the estimates of fracture energy G found from slab calculations of surface energy and from the integral stress–displacement method were not always in agreement" · "The surface energy found by the slab method is for a relaxed structure and does not probe the continuous deformation of the material during fracture. Thus, while further investigation is needed to understand the discrepancy between the two methods, the integral stress–displacement method (Fig. 1) has been demonstrated to quantitatively agree with single crystal measurements" (p.831).
- 관측 (§3e):
  - 비 0.58–4.1. TiC · TiN · PbTe 는 적분 > 2γ_s, CoSb3 · TiNiSn 은 적분 < 2γ_s.
  - TiNiSn 은 같은 모드 짝인데도 적분 G 가 이완 2γ_s 보다 작다. '이완된 표면이 더 낮은 에너지' 라는 원문의 해석 방향과 맞지 않는 사례다.
- 2γ_s 를 식 (1) 에 넣은 K 는 원문에 없다 [미확인].

---

## 6. 기전 종합 — 계산한 것 · 모은 것 · 추론한 것

| 층위 | 내용 | 원문 근거 |
|---|---|---|
| **이 논문이 계산** | TiC · TiN (100)/⟨011⟩ 전단 응력–변형 (Fig. 2a) · 결합 길이 (Fig. 2b) · 구조 (Fig. 2c) · 5 계 슬랩 γ_s (Table S3) | p.827 · SI Note S2 |
| **이 논문이 가공** | 문헌 곡선 19 개 + 자체 2 개 → 변위 변환 · 적분 → G_int (Table S1) → K_lim (탄성 입력은 대부분 MP · 문헌) | SI Note S1 · Table S1 |
| **모은 것** | 실측 K_IC (Table S2) — 이 논문이 잰 것 아님 | Table S2 |
| **해석 (a) 하한의 근거** | 최약 방향 + 균열 편향 · 인성화 기구 없음 + 0 K 완전 결정: "This is representative of the idealized case of fracture occurring along the weakest crystallographic plane, without crack deflection or other toughening mechanisms present. This calculation of K is thus expected to be a lower limit." | p.829 |
| **해석 (b) W 불일치** | "due to the temperature dependent fracture behavior in tungsten" — 연성–취성 전이 (인과 주장 · 문헌 근거) | Fig. 3 캡션 · p.830 |
| **해석 (c) 다결정이 높은 까닭** | "likely due to additional toughening mechanisms" · Bi2Te3 "~10× higher ... due to crack blunting and deflection at grain boundaries" (인과 주장 · 검증 계산 없음) | p.830–831 |
| **해석 (d) 결함** | 나노쌍정이 곡선 아래 면적을 키운다 → K 2–4× | p.831 · Fig. S22 |
| **해석 (e) 슬랩 차이** | 이완 vs 연속 변형 — 원인 미확정을 스스로 명시 | p.831 |
| **검증되지 않은 가정** | ① 균질 변형 곡선의 단위 면적 일 = 균열면 생성 에너지<br>② '당김 방향 셀 길이' 규약 (G ∝ L)<br>③ 균질 전단 곡선 = Rice 의 G_IIc (불안정 적층 에너지)<br>④ 파괴 판정 = 결합 불연속 · 응력 낙하<br>⑤ 출처가 다른 곡선 · 탄성의 혼합 | 이 digest §10 |

---

## 7. 우리 DFT 대비 ★★ (`../our_dft_baseline.md`)

[F] 값 규율에 따라 우리 수치는 싣지 않는다 — 위치와 질적 관계만 적는다.

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| 대상 | 정렬 화학량론 결정 17 계 (열전 · 탄화물 · 질화물 · Si/Ge · W) | LPSCl comp1 · modelc (무질서 · Cl 과잉) — `litdb/our_dft_baseline.md` | 겹치는 재료 0. 물성 4 축 표에는 넣지 않는다 (방법 원전) |
| 범함수 | PBE · PAW (VASP) | 우리 기준선의 gap 줄도 PBE 로 표기 — `litdb/our_dft_baseline.md` | 같은 GGA 계열이지만 vdW · 셀 · k 점 대조는 [미확인] |
| 탄성 입력 | 등방 E · μ · ν 가 MP · 문헌 혼합. 방향 E 는 Si · Ge · W 만 | C_ij 기반 E_VRH · B₀ (relaxed-ion) — `db/properties/elastic.json` · `litdb/our_dft_baseline.md` | 우리 값으로 식 (1)/(2) 를 풀 수는 있지만 relaxed/clamped-ion · 범함수를 같이 적어야 한다 ([D] 주의 문단) |
| 이상 강도 곡선 | TiC · TiN 자체 + 문헌 | 우리 기준선 표에는 없음. torii2025 (LPSCl 응력–변형) 이 무엇을 주는지는 이 요청에 없어 [미확인] | §7c 조건 대조가 먼저 |
| 표면 에너지 | 이완 슬랩 2γ_s 5 계 (Table S3) | γ 대조 — `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | 같은 부류 (이완 슬랩) 끼리만 비교한다 |
| 점착 · 분리 | 다루지 않음 (계면 0) | W_ad — `db/properties/adhesion.json` · `kb/projects/wad_*` | 우리 W_ad 는 Table S3 윗줄 (이완 슬랩) 부류다. G_int · 실측 G_c 와 다른 부류라는 근거로 이 논문을 인용할 수 있다 |
| 무질서 | 없음 (단일 정렬 구조 · 결함은 S22 쌍정 1 례) | SQS · 배열 의존 — `litdb/our_dft_baseline.md` | 무질서 계에서 '최약 방향' · L 규약이 어떻게 되는지 원문에 없음 |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)

- (방법) "DFT 이상 강도 곡선의 적분은 K_IC 하한 추정의 한 규약이다" — 인용 가능.
- (부류) "이완 슬랩 2γ_s 와 적분 G 는 같은 계에서도 0.6–4 배 어긋난다 (Borgsmiller 2022 Table S3)". 따라서 우리 W_ad · 2γ 를 실측 G_c 처럼 쓰지 않는다.
- (한계) "이 하한은 셀 길이 규약 · 최약 방향 선택 · 0 K 를 조건으로 한다". TiC 단결정 · Ge 에서는 깨진다.

### 7c. 우리가 계산으로 답할 수 있는 것 (제안 · 계산 안 함)

1. **LPSCl K 하한** — torii2025 류 곡선이 파괴까지 이어져 있다면 계산할 수 있다.
   - 인장 곡선 (모드 I) × L → G_int.
   - 같은 범함수의 E · ν 를 짝지어 식 (1) 을 푼다.
   - L 을 원시 셀과 관습 셀 두 규약으로 같이 내서 민감도 (×2 수준 가능 · §10-1) 를 밝힌다.
2. **같은 면의 이완 슬랩 2γ_s** — Table S3 식 대조. 우리 계에서 G_int/2γ_s 비가 어디에 놓이는지 보는 데 쓴다.
3. **변형 단계별 결합 길이 추적** (Fig. 2b 방식) — 'failure' 판정 기준을 세운다. Li–S · P–S 중 무엇이 먼저 끊기나.
4. 무질서 · Li 이동이 있는 계라 MLIP-MD (원문 p.829 의 MD 권고) 로 곡선을 얻는 갈래도 있다. 이 경우 힘 계산 축이 달라지므로 라벨을 붙인다 ([D] 주의).

---

## 8. DFT / 계산 방법 ★

- **code / version**: VASP (판본 [미확인]) — 자체 TiC · TiN 과 슬랩 계산.
- **functional + vdW**: PBE (p.827) · vdW [미확인]. 문헌 곡선의 범함수 [미확인].
- **pseudo / PAW**: PAW (ref 27–29).
- **k-points / ecut / supercell / nat**: Γ 중심 MP 2π×1/40 Å⁻¹ · 500 eV · 슈퍼셀 · nat [미확인].
- **수렴**: 전자 1×10⁻⁶ eV · 힘 1×10⁻² eV Å⁻¹.
- **DFT+U**: 언급 없음 [미확인].
- **AIMD / MLIP**: 없음. MD 는 대안으로만 언급된다 (p.827 "In principle, any number of computational methods, for example those based on density functional theory (DFT) or molecular dynamics (MD), could be used." · p.829).
- **무질서 처리**: 해당 없음 (정렬 결정).
- **하중**: 준정적 전단 (100)/⟨011⟩ — 상세는 ref 30–32 에 넘겼다.
- **슬랩**: 진공 10 Å · 표면 원자 완전 이완.
- **특이사항**: 결과 K 는 DFT G 와 MP · 문헌 탄성의 혼합이다. 문헌 곡선은 출처마다 설정이 다르지만, 원문은 "small differences in the estimation of G are not expected to inhibit the practicality of using a consistent computational methodology" (p.827) 라고만 썼다.

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 적분 응력–변위법 원리. 왼쪽 에너지/면적–변위 S 곡선 (G ~ ∫dE/A), 오른쪽 약한 · 강한 방향과 결함 곡선의 면적 비교 (정량 아님) | 발표용 개념도. '면적 = G' 와 '최약 방향 = 하한' 두 가정을 한 장에 보여 준다 |
| 2a | TiC · TiN (100)/⟨011⟩ 이상 전단 응력–변형. 정점 32.5 · 29.8 GPa (변형 ≈0.28 · ≈0.21 판독). TiC 0.78 오목점 · 0.86 반등 · ≈0.88 파괴, TiN 0.98 오목점 | 우리 응력–변형 곡선을 이 모양 (정점 뒤 긴 꼬리 · 재정렬 반등) 과 대조하고, 적분 끝점을 기록하는 본보기로 쓴다 |
| 2b | 결합 길이–변형. 불연속이 TiC ≈0.78–0.80 (Ti1–Ti2 4.52 → 3.75 Å) · TiN ≈0.95–0.98 (Ti1–N2 → 5.15 · Ti1–Ti2 → 2.93 Å) | 'failure' 판정을 응력이 아닌 결합 불연속으로 세우는 방법 — LPSCl 의 P–S · Li–S 추적에 그대로 쓸 수 있다 |
| 2c | TiC 0.276 · 0.777 · 0.890, TiN 0.209 · 0.978 구조 | TiC 0.890 이 재정렬 격자로 보인다 → '파괴 vs 상전이 · 미끄럼' 구분 경고 |
| 3a | 단결정 계산 vs 실측 (Bi2Te3 · Si · TiC · W). Si 는 대각선 위, TiC 막대 하단과 W 는 대각선 아래 · 위로 벗어남 | 하한 주장을 받치는 핵심 그림이지만 표본이 4 계뿐이다 |
| 3b | W 단결정 K_IC–T (Gumbsch 1998) 와 0 K 별 (≈1.0). 점선 연장은 그린 선이다 (§5.4 산술) | 0 K 하한 vs 실온 실측의 온도 간극 사례 (우주 저온 · 열 사이클 논의) |
| 4 | 다결정 · 단결정 17 범례 vs 계산. SnSe 최대 ≈2 decade 위 · Ge 는 대각선 아래 | 다결정에서는 '하한' 이 너무 느슨해 판별력이 낮다는 근거 |
| S1–S4 | Bi2Te3 · CaMg2Sb2 · CaZn2Sb2 · CoSb3 전단 응력–변위 (G 0.02 · 0.40 · 0.30 · 1.38) | 판독 재적분으로 인쇄 G 와 맞음을 확인 (§3f) |
| S5–S8 | CoSb3 인장 · Ge 인장 (−1.4 Å 출발 · 긴 꼬리) · La3Te4 전단 (외삽 ≈25 %) · InSb 전단 | Ge 원점 · 꼬리 처리, 외삽 몫 경고 사례 |
| S9–S12 | Mg3Sb2 (10⁻¹¹ m 척도) · PbS (외삽 ≈39 %) · PbSe (≈17 %) · PbTe 전단 | '외삽은 몇 % 만 바꾼다' 는 주장의 반례 (PbS) |
| S13–S16 | PbTe 인장 · Si 인장 · SnSe 전단 (톱니 꼬리) · TiC 전단 | SnSe: 적분 끝점에 따라 G 가 ≈2 배 → 'failure' 정의 문제 |
| S17–S21 | TiN 전단 · TiNiSn 전단/인장 · W 전단 (자료점 7 개 · 판독 G ≈2.2 vs 인쇄 1.85) · W 인장 (캡션 방향 오기) | 원문 내부 불일치 근거 (§14) |
| S22 | Bi2Te3 무결함 <502> vs 나노쌍정 <501>. 판독 G 비 ≈9.5 → K ≈3.1 배 | 결함 · 입계를 넣은 셀에서도 같은 적분을 할 수 있다는 예 (끝점 수직 절단 주의) |
| Table S1 | 21 행: 모드 · K_lim · G_int (단위 미표기 = J/m²) · 격자 · E · μ · ν (출처 위첨자) | 식 (1)/(2) 입력 세트의 본보기와 출처 혼합 경고 |
| Table S2 | 계산 K · 모드 · 면/방향 vs 문헌 실측 K · 시료 방향 | 부류 분리 (§3c · §3d) 해서만 인용 |
| Table S3 | 5 계 이완 슬랩 2γ_s vs 적분 G (TiC · TiN 은 Table S1 과 다른 값) | 우리 W_ad · 2γ (이완 슬랩 부류) ≠ G_int ≠ 실측 G_c 의 근거 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **G 가 셀 길이 규약에 비례한다 (가장 큰 약점 · 우리 판단).**
   - Note S1 의 변환은 l = ε × L 이다. 그러면 G = ∫σ dl = L ∫σ dε = (부피당 에너지) × L 이 된다.
   - 균질 변형 셀에서는 변형이 한 면에 국소화되지 않는다. 그래서 L 을 두 배로 잡으면 G 도 두 배가 된다.
   - 원문은 이 문제를 다룬 문헌 (ref 46 Černý & Pokluda "On the effect of supercell size and strain localization in computational tensile tests") 을 인용하면서도 논하지 않았다.
   - 규약도 일관되지 않다 [카드 산술]. BCC <111> 은 최단 반복 길이 (√3/2)a 를 쓴다 (Note S1). 반면 TiC · TiN ⟨011⟩ 전단은 S16/S17 과 Fig. 2a 의 대응으로 보아 L ≈ a√2 (6.0–6.1 Å) 를 썼다 (§4d). 이는 FCC 격자의 ⟨011⟩ 최단 반복 a/√2 의 두 배다.
   - TiC 를 W 와 같은 규약으로 다시 내면 G ≈ 9.94/2 = 4.97 J/m², K ≈ 2.12/√2 = 1.50 MPa√m 가 된다 [카드 산술]. 결과가 규약 선택에 ×1.4 (K) 만큼 걸려 있다.
2. **'가장 약한 방향' 을 보이지 않았다.**
   - TiC · TiN 은 한 슬립계만 계산했다.
   - 판정 기준 (이상 강도 · G · K 중 무엇) 이 없다. W 는 모드 II 가 G 는 크고 (1.85 > 1.70) K 는 작다 (0.91 < 1.00).
   - 무엇을 '최약' 으로 골랐는지에 따라 하한이 달라진다.
3. **하한이 깨지는 사례가 있다.**
   - TiC 단결정 1.5 < 2.12 · Ge 0.72–0.74 < 0.80 · CoSb3 0.51 ± 0.06 < 0.56 (모드 I 와 짝지을 때).
   - 원문은 TiC 만 실측 오차 (~30 %) 로 설명하고, Ge 는 언급하지 않는다.
4. **'일관된 계산 방법' 이 아니다.**
   - 곡선은 서로 다른 그룹 · 시기 · (아마도) 설정에서 왔다 (ref 30–42).
   - 탄성은 MP · 기술 보고서 · MEMS 학회 발표 · 다른 DFT 논문에서 섞어 왔다 (§3b).
   - 그런데 원문은 "a consistent computational methodology" 라고 쓴다 (p.827).
5. **외삽 몫이 '몇 %' 가 아니다.**
   - 원문 주장: "This procedure is unlikely to affect the estimate of G by more than a few percent" (p.827) · "this error is very minimal" (SI Note S1).
   - 판독으로는 PbS 붉은 외삽이 면적의 ≈39 %, La3Te4 ≈25 %, PbSe ≈17 % 다 (§3f).
   - K ∝ √G 라 영향이 줄기는 하지만, 외삽선의 기울기 선택 (PbS 는 마지막 두 점이 아니라 2 · 3 번째 점) 이 결과를 정한다.
6. **'failure' 와 적분 끝점의 정의가 없다.**
   - SnSe 는 첫 급락 뒤 톱니 꼬리가 면적의 ≈48 % 를 차지한다.
   - Ge · TiN · PbTe 인장 곡선은 긴 꼬리가 0 에 닿지 않는다.
   - Ge 는 −1.4 Å 에서 출발하는데, 판독으로는 0 부터 적분한 값이 인쇄값과 맞는다.
   - TiN 은 Fig. 2a 의 1.0–1.1 구간을 빼고 적분했다.
7. **모드 II 의 물리.**
   - Rice 의 G_IIc 는 일반화 적층 결함 (한 면 미끄럼) 에너지 곡선의 '불안정 적층 에너지' 다.
   - 이 논문은 셀 전체의 균질 전단 곡선을 적분한다.
   - TiC 0.890 구조 (Fig. 2c) 가 재정렬 격자로 보여, '파괴' 가 아니라 미끄럼 · 상전이일 수 있다. 원문은 "energy landscape is expected to be close enough" 로 넘겼다.
8. **Fig. 3b 의 0 K 일치는 작도 결과다.**
   - 점선이 별에 닿게 그려져 있다.
   - 인접 자료 기울기로 늘이면 ≈2.0 MPa√m 가 된다 (§5.4 산술).
9. **표본이 작다.**
   - 단결정 비교는 4 계 (+ Ge) 다.
   - "across several orders-of-magnitude" 는 Bi2Te3 (0.02) 한 점이 넓혀 준 범위다.
10. **다결정 '하한' 은 판별력이 낮다.** 실측이 계산의 2 decade 위 (SnSe) 까지 있다. 아주 작은 값은 거의 무엇이든 하한이 된다.
11. **Table S3 의 짝이 맞지 않는다.**
    - CoSb3 · TiC · TiN 은 전단 G_int 를 (100) 표면 2γ_s 와 나란히 놓았다.
    - TiC · TiN 의 G_int 는 Table S1 과도 다르다 (§14).
12. **조건이 빠져 있다.** 0 K 정적이다. 영점 · 열 · 스핀 · 슈퍼셀 크기 · 셀 이완 방식이 적혀 있지 않다 [미확인].

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **논문**
  - 문헌 곡선의 변형 → 변위 변환 (Note S1)
  - MATLAB interpolant 적분
  - 선형 외삽 (붉은 선)
  - 식 (1)/(2) 로 K
  - 결합 길이 추적 (Fig. 2b)
  - 구조 그림 (Fig. 2c · 원자 시각화 도구 [미확인])
  - 슬랩 γ (Note S2)
  - 기록은 Table S1–S3 과 SI 그림 22 개 (곡선 원자료 수치표 없음 · '요청 시' 같은 자료 공개 문구 [미확인])
- **우리 (이 digest)**
  - SI 곡선 21 + 1 개의 판독 재적분 (§3f)
  - Table S1 의 K 재계산 (§3a)
  - 비 G_int/2γ_s (§3e)
  - 부류 간 비 (§3d)
  - L 규약 역산 (§4d)
  - Fig. 3b 기울기 산술 (§5.4)
  - Fig. 3a · 4 로그 좌표 판독 (§5.4 · §5.5)
  - scratchpad 는 저장하지 않았다.

---

## 12. 적용 인사이트 ★

- ① **부류 규율의 근거 문헌.** 같은 저자 · 같은 계에서 이완 슬랩 2γ_s 와 응력 경로 적분 G 가 0.58–4.1 배 어긋난다 (Table S3). 우리 W_ad · 2γ (이완 슬랩) 를 DEM 이나 원고에서 실측 G_c 대용으로 쓰지 않는다는 규율을 이 표로 받친다.
- ② **LPSCl K 하한을 내려면** 다섯 가지를 갖춘다:
  - 파괴까지 이어진 인장 곡선
  - 여러 방향 (최약 근거)
  - L 규약 명시와 두 규약 민감도
  - 같은 범함수 E · ν
  - 결합 길이로 판정한 'failure' 기준
  - 하나라도 빠지면 '이 논문 방식' 이라 부르지 않는다.
- ③ **DEM 쪽** — 이상 강도 (수십 GPa) 는 결함 없는 상한이라 입자 결합 강도로 쓸 수 없다. K 하한을 결함 크기 가정과 함께 식 (1) 로 강도에 환산하는 경로만 인용한다.
- ④ **기록 습관** — 외삽 몫 · 적분 끝점 · 원점 처리를 표에 같이 적는다. 이 논문의 약점 (PbS 39 % · Ge 원점) 을 반면교사로 삼는다.
- ⑤ **결함 효과** — 입계 · 쌍정 셀에서 같은 적분을 할 수 있다 (S22). 다만 방향 · 끝점을 무결함 곡선과 맞춰야 비교가 된다.

---

## 13. 인용 가능 문장 (원문 그대로 · 인쇄 쪽)

1. "Here, it is shown that quantum-mechanical density functional theory calculations of ideal strength, in conjunction with an integral stress-displacement method, can be used to estimate the fracture energy needed to calculate fracture toughness." (p.825)
2. "Using the fracture energy associated with the weakest crystallographic direction provides an estimation for the lower-limit of the fracture toughness of a material." (p.825)
3. "The lower-limit values are in good agreement with experimental single crystal measurements across several orders-of-magnitude of fracture toughness." (p.825)
4. "This work is distinct from other methods in that it aims to capture thermodynamically irreversible processes." (p.825, New concepts)
5. "This approximation is valid when surfaces are made via thermodynamically reversible processes, which is not necessarily the case due to the complexity of fracture (e.g. plasticity)." (p.826)
6. "The 'surface energy' relevant to fracture is the energy required to break atomic bonds and form a new surface (i.e. G/2). This is not necessarily the same surface energy as γs, which describes the excess energy due to the dangling bonds of a relaxed surface." (p.826)
7. "Fracture toughness is typically assessed by finding the critical crack length for a given applied stress. This is largely because the fracture energy, G, is difficult to obtain experimentally." (p.826)
8. "The integral under any stress–strain curve is the total mechanical energy stored in the material per unit volume (i.e. energy density)." (p.826)
9. "Alternatively, the integral of a stress–displacement curve taken up to the point of fracture has units of energy per unit area and describes the energy required to create new surfaces when the material fractures." (p.826)
10. "Here, the important idea is that fracture energy is estimated from the energy contained by the atomic bonds at the point of failure." (p.827)
11. "This expression is completely general and can be applied to obtain fracture energies along any displacement direction for any atomic structure of interest, and is named here as the integral stress–displacement method." (p.827)
12. "As fracture toughness goes as √G, small uncertainties in G have negligible consequences for the conclusions drawn from the resulting calculation of fracture toughness." (p.827)
13. "We note that these DFT calculations likely only approximate fracture behavior in that they capture the energetics of material deformation leading up to a distinct structural change (i.e. bond breaking)." (p.827–828)
14. "A pure tensile stress tends to induce cleavage between atomic planes. Shear stress tends to induce the formation of dislocations. Generally, ideal shear strengths are lower than ideal tensile strengths, reflecting the experimental evidence that dislocations govern deformation in many crystals." (p.828)
15. "In general, crack propagation will depend on the local stress state relative to crystal orientation near the crack tip. Consequently, the weakest crystallographic plane may not always be the preferential crack growth direction." (p.829)
16. "Molecular dynamics calculations may be more appropriate than DFT to probe fracture behavior at this length scale, however the formalism developed here (eqn (3)) can still be used." (p.829)
17. "While experimental results for non-defective single crystal samples loaded in a similar geometry are expected to be comparable in magnitude to the calculated values, the calculation only provides a lower-limit benchmark value for the experimental characterization of fracture toughness in polycrystalline materials." (p.829)
18. "The close agreement with single crystal data is not surprising since the DFT calculations are representative of 0 K conditions for a perfect single crystal." (p.829)
19. "Toughening mechanisms (e.g. defects) introduced at higher temperatures or polycrystalline conditions, which typically increase the effective value of G, are not taken into account and thus we would expect our calculated fracture toughness values to be at the lower bound of experimental work." (p.829)
20. "Thus, if a material does not fracture along the weakest direction it is expected that the fracture toughness would be greater." (p.829)
21. "For tungsten single crystals it was initially surprising that the calculated fracture toughness served as a lower-limit estimation of experimental values rather than a quantitative prediction." (p.830)
22. "Thus, this method of estimating the lower-limit of fracture toughness is likely to only be quantitatively predictive for single crystals under certain conditions." (p.830)
23. "Thus, in comparing calculated fracture toughness values to experimental fracture toughness values, it should be kept in mind that both are aptly estimations, each with error associated." (p.831)
24. "The surface energy found by the slab method is for a relaxed structure and does not probe the continuous deformation of the material during fracture." (p.831)
25. "Since this work relies only on first principles, it could be used to anticipate the fracture toughness of new materials, allowing for bottom-up engineering towards the development of next-generation technologies." (p.831)
   - 관측: 탄성 입력은 MP · 기술 보고서 · 학회 발표 등에서 섞어 왔다 (§3b). 'only on first principles' 라는 이 문장과 긴장이 있다 (§14a-13).
26. "However only comparisons to bulk and thin film materials were made here." (p.831)
27. "Since many of the datasets include the large strains corresponding to zero stress, many of them had to be extrapolated to that zero point. This was done by linearly extrapolating the last few data points to get an overall shape consistent with other datasets." (SI p.1, Note S1)
28. "While this linear extrapolation may introduce some error, this error is very minimal in its effect on the calculated value of fracture toughness." (SI p.1, Note S1)
   - 판독 대조: PbS 외삽 몫 ≈39 % (§3f · §10-5).

### 13b. 영문 초안 (우리 표현 · 원문 아님 · 부류 표지 포함)

- "Borgsmiller et al. (2022) estimate a lower bound of K_IC by integrating DFT ideal stress–strain curves along the weakest direction, after converting strain to displacement with a unit-cell length (0 K, perfect crystal)." — [계산·G_int] → [계산·K_lim]
- "In the same work, relaxed-slab 2γ_s and the stress-path integral G differ by a factor of 0.6–4 for five crystals (Table S3); the two quantities should not be used interchangeably, nor as a substitute for measured G_c."
- "The ideal-strength lower bound is convention-dependent (G ∝ the chosen cell length) and is violated for single-crystal TiC (1.5 vs 2.12 MPa√m) and Ge (0.72–0.74 vs 0.80 MPa√m) in the authors' own compilation (Table S2)."

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 — 확인한 산술과 같이

1. **TiC · TiN 의 G_int 가 표마다 다르다.**
   - 값: Table S1 = 9.94 · 8.26 J/m², Table S3 'G (using integral method)' = 8.35 · 6.69 J/m². 같은 이름의 같은 양이다.
   - 산술 [카드 산술]: 식 (2) 에 Table S1 값을 넣으면 √(2×9.94×176×10⁹/0.78) = 2.12 · √(2×8.26×180×10⁹/0.76) = 1.98 로, 인쇄 K 와 맞다. Table S3 값을 넣으면 1.94 · 1.78 로 맞지 않는다.
   - SI 곡선 판독 재적분 (S16 ≈9.6 · S17 ≈8.0) 도 Table S1 쪽이다.
   - 두 표의 비는 8.35/9.94 = 0.84 · 6.69/8.26 = 0.81 로 비슷하다. 다른 판본 곡선 · 다른 적분 끝점 · 다른 L 을 썼을 가능성이 있으나 원인은 [미확인].
2. **TiC 전단 방향 표기가 갈린다.**
   - p.827 은 "(100)/⟨011⟩ slip system" (TiC · TiN 공통) 이다. Table S2 는 TiC 를 "(001)<011>" 로, S16 캡션은 "(100)<011>" 로 적었다.
   - 반면 p.829 는 "From the (100)/⟨001⟩ shear result (Fig. 2)" 라고 쓴다.
   - {100} 면 표기 (001)/(100) 은 같은 족이지만, ⟨001⟩ 과 ⟨011⟩ 은 다른 방향이다.
   - §4d 의 L 역산 (≈a√2) 은 ⟨011⟩ 쪽과 맞는다.
3. **W 모드 I 의 방향이 갈린다.**
   - Table S1 · S2 는 "Mode I <100>" 이다.
   - S21 캡션은 "Tensile stress-displacement curve for W calculated from the (110)<111>stress-strain curve" 로, S20 (전단) 캡션과 같은 방향 문구다.
   - Note S1 의 변환 예시 (BCC <111> → (√3/2)a) 와 맞물려 있어, 실제 쓴 L 이 무엇인지는 [미확인].
4. **W 전단 (S20) 의 판독 G 가 인쇄 G 보다 크다** (판독 기반 · 확정 아님).
   - 자료점 7 개 (§5.3) 를 사다리꼴로 적분하면 1.66 Å 까지 2.17, 선 끝 1.8 Å 까지 2.24 J/m² 다. 인쇄 1.85 보다 +17–21 % 크다.
   - 응력 0 까지 외삽하면 차이는 더 커진다.
   - 축 배수 (×10¹⁰) 와 잘린 정점 두 점은 SI p.9 쪽 그림으로 읽었다.
   - K 로 환산하면 √(2×2.2×161×10⁹/0.72) = 0.99 vs 인쇄 0.91 [카드 산술].
5. **Bi2Te3 단결정 실측의 오차 폭이 다르다.**
   - p.830 은 "0.042 ± 0.016 MPa √m", Table S2 는 "0.042 ±0.16" 이다 (뒤 위첨자 15 는 SI ref · SI p.3 쪽 그림으로 확인).
   - Fig. 3a 의 오차 막대 ≈0.025–0.058 [판독] 은 ±0.016 쪽이다.
6. **W 단결정 실측 (Gumbsch · 본문 ref 50 = SI ref 30) 이 그림마다 다르다.**
   - Table S2 · Fig. 3a: RT 6.2 (판독 ≈6.4) · 70 K 2.4 (판독 ≈2.45).
   - Fig. 3b: ≈296 K ≈8.7 · ≈70 K ≈3.6 [판독 ±0.3].
   - 70 K 에서 1.2 MPa√m (50 %), RT 에서 2.5 MPa√m 차이로, 판독 오차를 넘는다.
   - 같은 문헌의 다른 균열계 · 다른 자료 묶음일 수 있으나 원문 설명이 없다 [미확인].
7. **Ge 실측의 시료 부류가 엇갈린다.**
   - Table S2 는 'Crystallographic Direction of Experiment' 칸에 "<111>" 을 적었다. Fig. 4 범례는 "Ge - Polycrystalline" (열린 마름모) 이다.
   - Ge 는 단결정 그림 Fig. 3a 에 없다.
   - 실측 출처 (SI ref 5 = Salem et al. 기술 보고서) 는 Table S1 의 Ge E 출처와 같다.
8. **'Si - Polycrystalline' 의 근거 행이 없다.** Fig. 4 범례에는 있으나 Table S2 에 Si 다결정 행이 없고, 그림에서도 단결정 점과 따로 구분되지 않는다 [판독 불가].
9. **Bi2Te3 '~10×' 와 표 값이 맞지 않는다.**
   - p.831 은 "can be ~10× higher than the single crystal value" 라고 쓴다.
   - Table S2 실측끼리 비를 내면 0.6/0.042 = 14.3, 0.7/0.042 = 16.7 이다 [카드 산술]. 둥근 표현이고, 표 값보다 작게 잡혔다.
10. **표 · 식 번호가 어긋난다.**
    - Note S2 는 "The calculated slab energies for CoSb3, TiNiSn, PbTe, TiC, and TiN surfaces are listed in Table S1." 라고 쓰지만, 실제로는 Table S3 에 있다.
    - Table S3 는 "G=2γs (Using Eq. 4)" 라고 쓰지만, 번호가 붙은 식 (4) 는 본문 (식 1–3) 에도 SI (Note S2 식은 무번호) 에도 없다.
11. **외삽 방식의 기술이 셋으로 갈린다.**
    - p.827 은 "linear regressions", Note S1 은 "linearly extrapolating the last few data points" 라고 쓴다.
    - SI 캡션 대부분은 "the last two data points", S10 은 "the second to last and third to last data points", S13 은 "the last few data points" 다.
    - S13 · S19 (인장) 캡션은 "to a shear stress of zero" 라는 전단 문구를 그대로 썼다.
12. **단위 표기.**
    - Table S1 의 'Estimated G' 열에 단위가 없다 (J/m² 임은 §3a 에서 확인).
    - Fig. S22 의 세로축은 "Stress (J/m^-3)" 로, 다른 SI 그림의 "J/m³" 와 다르다.
13. **'only on first principles' 와 입력 출처가 맞지 않는다.**
    - p.831 은 "relies only on first principles" 라고 쓴다.
    - 그러나 탄성 입력에는 Materials Project 외에 기술 보고서 (SI ref 5), MEMS 학회 발표 (SI ref 9), 다른 DFT 논문 (SI ref 13) 이 섞여 있다. TiC · TiN 의 E · ν 는 출처 표시가 없다.
    - 이들이 원리 계산값인지는 원문에 없다 [미확인].
14. **Table S3 의 짝짓기가 맞지 않는다.** CoSb3 (100) 칸의 G_int 1.38 은 Table S1 의 모드 II (전단) 값이다. 같은 표의 TiNiSn · PbTe 칸은 모드 I (인장) 값을 넣었다.
15. **적분 범위 처리에 설명이 없다** (불일치라기보다 미설명).
    - Ge (S6) 는 곡선이 −1.4 Å 에서 시작하는데, 0 부터 적분해야 인쇄 3.95 와 맞는다 (−1.4 Å 부터면 ≈4.9).
    - TiN 은 Fig. 2a 의 변형 1.0–1.1 구간을 적분에서 뺐다 (S17 끝 = 변형 0.978).

### 14b. 인용 규율

- **부류 표지를 늘 붙인다.** [계산·G_int] ≠ [계산·2γ_s] ≠ [실측·SC/PC]. 같은 줄 · 같은 그래프 축에 두지 않는다. 비교는 §3d · §3e 처럼 '비' 로만 한다.
- **K_lim 은 조건부 값이다.** 0 K · 완전 결정 · 그 방향 · 그 L 규약 · 그 탄성 입력 · PBE (자체 2 계) 또는 출처 미상 범함수 (문헌 15 계) 를 같이 적는다.
- **'단결정과 잘 맞는다' 를 인용할 때**는 표본 4 계 (Bi2Te3 · Si · TiC · W) 와 하한 위반 사례 (TiC 하단 1.5 · Ge) 를 같이 적는다.
- **실측 K 는 이 논문이 잰 값이 아니다.** 원 문헌 (SI ref → 본문 ref 대응, §3c) 으로 인용한다.
- **W 의 연성–취성 전이 설명은 BCC 금속 문헌 근거다.** 황화물 고체 전해질 · 산화물 코팅에 온도 의존을 옮기지 않는다.
- **이상 강도 (수십 GPa) 는 결함 없는 상한이다.** 입자 · 결합 강도 입력으로 쓰지 않는다.
- **우리 값과 섞지 않는다.** 이 논문에는 LPSCl · 아지로다이트 · 리튬 화합물이 없다. 방법 원전으로만 인용한다 (comparison 물성 4 축 표에 넣지 않음).

### 14c. 남은 [미확인]

- 자체 DFT 의 슈퍼셀 · 원자 수 · 변형 간격 (그림 판독 ≈0.02 뿐) · 다른 응력 성분 이완 방식 · 스핀.
- 문헌 곡선 15 계 (19 곡선) 의 범함수 · 셀 · 하중 설정.
- '가장 약한 방향' 의 판정 기준과 방향 비교 자료.
- TiC · TiN 의 E · ν 출처 · 격자 'a=4.3372 · 4.2551' 의 끝자리가 위첨자인지.
- 2γ_s 로 낸 K (원문에 없음) · 슬랩 두께 · 종단 · k 점.
- 실측 문헌의 측정 방법 (TiC = Vickers · Si = "different methods" 외).
- 곡선 원자료 공개 여부.

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문 안에서) | 주의 |
|---|---|---|
| 이상 강도 (ideal strength) | 결함 없는 완전 결정이 낼 수 있는 최대 응력. "found from the stress–strain behavior of a defect-free 'perfect' crystal" (p.828) | 하중 형태 · 방향에 따라 다르다. 실측 강도보다 자릿수가 크다 |
| 적분 응력–변위법 (integral stress–displacement method) | 식 (3) G = ∫σ·dl. 평형에서 failure 까지 적분한다 (p.827) | 'failure' 끝점과 변위 규약 (L) 이 결과를 정한다 (§10-1 · §10-6) |
| relevant lattice parameter | 변형 → 변위 환산 길이. "the length of the unit cell along the crystallographic direction in which the crystal is being pulled" (Note S1) | G ∝ L. 원시 셀과 관습 셀 사이에서 값이 배수로 바뀐다 |
| 파괴 에너지 G (G_Ic · G_IIc) | "the work of fracture per unit area" (p.826). 모드 II 에서는 Rice 의 불안정 적층 에너지에 대응시킨다 | 실측으로 직접 얻을 수 없다고 원문이 말한다 (p.827) |
| 파괴 인성 K_Ic · K_IIc | 식 (1) K_Ic² = G_Ic·E/(1−ν²) · 식 (2) K_IIc² = 2G_IIc·μ/(1−ν). 평면 변형 | 등방 탄성 가정. 방향 E 는 Si · Ge · W 만 |
| toughness (응력–변형 면적) | 파괴까지 응력–변형 곡선 아래 면적 = 부피당 에너지 (p.826, ref 21) | fracture toughness K 와 다른 양이다 |
| 모드 I · 모드 II | I = "tensile force acting to open the crack" · II = "shear force in the plane of the crack, parallel to the crack direction" (p.826) | 실측 하중은 혼합 모드일 수 있다 (p.829) |
| Griffith 근사 | 취성 · 타원 균열에서 φ = π · G_Ic = 2γ_s (p.826) | 가역 표면 생성일 때만 성립한다 (p.826) |
| 표면 에너지 γ_s (이완 슬랩) | Note S2: γ = (E_slab − N·E_bulk)/(2A) · 진공 10 Å · 표면 원자 완전 이완 | 원문은 '파괴에 관련된 표면 에너지 (G/2)' 와 다르다고 본다 (p.826) |
| 슬랩법 · Boettger 법 | 슬랩 계산으로 수렴된 γ_s 를 얻는 방법 (ref 14 · 15) | 이 논문은 비교용으로만 쓴다 |
| 불안정 적층 에너지 (unstable stacking energy) | Rice 가 정의한, 완전 전위 핵생성에 대응하는 에너지 (p.826) | 원래는 한 면 미끄럼 곡선의 양이다. 균질 전단 곡선 적분과 같은 양인지는 검증되지 않았다 (§10-7) |
| 벽개면 (cleavage plane) | "typically planes of high atomic density that are the first to fracture in brittle materials" (p.829) | Si {111} · {110} (p.830) |
| 연성–취성 전이 | 온도가 낮아지면 인성이 크게 주는 현상. W · BCC 내화 금속 (p.830) | 원문 근거는 금속 문헌뿐이다 |
| Vickers 압입 인성 | 압입 균열 길이로 K 를 내는 흔한 방법. 오차 30 % 이상 (p.831) | "unreliability ... for absolute values" (p.830) |
| 나노쌍정 (nanotwinning) | 쌍정 경계를 넣은 셀. Bi2Te3 에서 K 2–4 배 (S22 · p.831) | 방향 (<501> vs <502>) 과 끝점 (수직 절단) 이 다르다 |
| 준정적 하중 (quasi-static mechanical loading) | 변형을 조금씩 주고 매번 이완해 응력을 얻는 방식 (p.827 · 상세는 ref 30–32) | 이완 범위 [미확인] |
| W_sep · W_ad (우리 용어) | 이 논문에는 없다. 분리 · 점착 일 (DFT 슬랩) | 부류는 Table S3 윗줄 (이완 슬랩) 쪽이다. G_int · 실측 G_c 와 섞지 않는다 |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

이 요청에서는 다른 litdb 카드를 볼 수 없다. 아래는 메인 세션이 확인할 제안이다.

- **이 편을 인용한 litdb 카드**: 확인 못 함. 메인 세션이 `grep -l "borgsmiller2022\|d1mh01831k" litdb/papers/*.md` 로 찾는다.
- **`pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament`** (γ 대조 카드) 에 붙일 주석 후보: "이완 슬랩 2γ_s 와 응력 경로 적분 G 는 같은 계에서도 0.58–4.1 배 다르다 (Borgsmiller 2022 Table S3) — γ 를 K 로 바꿀 때 Griffith 근사의 조건 (가역 표면 생성 · p.826) 을 같이 적는다".
- **torii2025 (LPSCl 응력–변형 DFT) 카드**에 붙일 조건 목록 (§0 ⑥ · §12 ②):
  - 곡선이 파괴 (응력 0 · 결합 불연속) 까지 이어졌는가
  - 모드 · 방향 · 최약 근거
  - L 규약
  - 같은 범함수의 E · ν
  - 이 조건을 갖추기 전에는 'Borgsmiller 방식 K 하한' 으로 부르지 않는다.
- **W_ad 보고서 (`kb/projects/wad_*`) 의 부류 표지 절**: 이 논문을 '값 비교' 가 아닌 '부류 차이' 근거로 인용한다 (Table S3 · p.826 · p.831).

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | Table S3 (이완 슬랩 2γ_s vs 적분 G_int · 비 0.58–4.1) · Note S2 γ 식 · p.826 "G/2 ≠ γ_s" · p.831 "relaxed structure ... does not probe the continuous deformation" · 식 (3) | `kb/projects/wad_*` · `db/properties/adhesion.json` | W_ad 를 실측 G_c 대용으로 쓰지 않는다는 부류 규율의 근거 문헌으로만 인용한다 (값 비교 금지) |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | 식 (1) K_Ic² = G_Ic·E/(1−ν²) = φσ_f²a_c (강도 ↔ 결함 크기) · Fig. 4 (다결정에서 하한이 2 decade 까지 느슨) · p.829 균열 편향 · 인성화 기구 미포함 | `litdb/INDEX_DEM.md` · `litdb/comparison_vs_ours_DEM.md` §I | 결합 강도는 실측 K_IC 와 결함 크기 가정으로 정하고, 이 논문의 K_lim 은 '하한 검사' 용으로만 쓴다 (이상 강도 GPa 입력 금지) |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | Table S1 입력 형식 (G · E · μ · ν · 격자) · Note S1 변위 규약 · Note S2 γ 식 · Fig. 2b 결합 길이 추적 · p.827 계산 설정 | `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | LPSCl K 하한을 낼지 사용자 결정 — 낸다면 인장 곡선 · 여러 방향 · L 두 규약 · 같은 범함수 탄성을 한 묶음으로 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | 계면 계산 없음. 간접으로만 닿는다: 박막 TiN 실측 2.3–2.9 vs 계산 1.98 (p.830 · 하한 사례) · S22 (결함 · 경계가 G 를 키울 수 있음) · Table S3 (분리 에너지 부류 주의) | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | 코팅 균열을 논할 때 '이상 강도 · 슬랩 에너지 ≠ 박막 인성' 주의 문장만 가져간다 (값 인용 없음) |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | Fig. 3b (W 단결정 K_IC–T: ≈70 K ≈3.6 → ≈473 K ≈27.3 · 0 K 계산 ≈1.0) · p.829 "0 K conditions" · p.830 연성–취성 전이 (BCC 금속) | `kb/projects/space_battery_track_2026_11_29.md` | 우주 자료 아님 — '저온에서 인성이 낮아지는 금속 사례 · 0 K 계산은 저온 하한' 정도로만 참조하고, 황화물 SE 의 온도 의존으로 일반화하지 않는다 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | — | — | — |

<!-- 끝 보고
· slug: borgsmiller2022_lower_limit_fracture_toughness_ideal_strength
· 크롭 24 장 (본 것 21 / 안 본 것 3)
  - 안 본 것: tab_S1 · tab_S2 · tab_S3. SI PDF 글 층으로 읽고 SI p.2–4 쪽 그림으로 위첨자 · 기호를 대조했다.
  - SI 크롭 15 장은 그림 두 개가 한 장에 들었고, 파일 이름과 내용이 어긋나는 것이 9 장이다 (머리 주석 대응표). 축 배수 · 잘린 정점은 SI 쪽 그림으로 읽었다.
· 핵심 값
  - TiC · TiN (100)/⟨011⟩ 이상 전단 강도 32.5 · 29.8 GPa (VASP PBE · 0 K) → G_int 9.94 · 8.26 J/m² (Table S1) → K_lim 2.12 · 1.98 MPa√m
  - Si 모드 I K_lim 0.82 vs 단결정 실측 0.83 · 0.95 · 0.91
  - 이완 슬랩 2γ_s vs 적분 G_int 의 비 0.58–4.1 (Table S3 · 5 계)
· 원문 내부 불일치
  - TiC · TiN 의 G_int: Table S1 (9.94 · 8.26) ≠ Table S3 (8.35 · 6.69). K 재계산은 Table S1 쪽과 맞다.
  - TiC 방향: p.827 ⟨011⟩ ≠ p.829 ⟨001⟩
  - W 모드 I: Table S1/S2 <100> ≠ S21 캡션 (110)<111>
  - W 전단: S20 판독 G ≈2.2 vs 인쇄 1.85 (판독 기반)
  - Bi2Te3 오차: 본문 ±0.016 ≠ Table S2 ±0.16
  - Gumbsch W: Table S2 · Fig. 3a (2.4 · 6.2) ≠ Fig. 3b (≈3.6 · ≈8.7)
  - Ge 시료 부류: Table S2 <111> ≠ Fig. 4 'Polycrystalline'
  - Note S2 가 가리키는 'Table S1' 은 실제로 Table S3 · 'Eq. 4' 는 없음
  - 외삽 방식 기술 셋 (회귀 · 'last few' · 'last two')
· 남은 [미확인]
  - 자체 DFT 의 슈퍼셀 · nat · 셀 이완 방식
  - '가장 약한 방향' 판정 기준과 방향 비교
  - TiC · TiN 의 E · ν 출처 · 문헌 곡선 15 계의 계산 설정
· 못 한 것
  - 표 크롭 이미지는 보지 않았다 (글 층 + 쪽 그림 대조).
  - 문헌 원 곡선 (본문 ref 30–42) 과 대조하지 못했다.
  - torii2025 · pustorino2025 카드 내용을 보지 못해 §0 ⑥ · §7 은 조건 대조만 했다.
  - talks 대기열 grep · INDEX · comparison · properties · git 은 하지 않았다 (메인 세션 몫).
  - 크롭 파일 재배치 (이름–내용 어긋남 9 장) 를 요청한다.
· INDEX 행 제안: `borgsmiller2022_lower_limit_fracture_toughness_ideal_strength` | Borgsmiller · Agne et al., Mater. Horiz. 9, 825 (2022) | DFT 이상 강도 응력–변위 적분 → K_IC 하한 (17 계 · TiC/TiN 자체 PBE · 단결정 실측 대조) · 🔨 취성 파괴 · 벽개 · 🔧 방법 원전 · LPSCl 값 없음 | ✅
· comparison_vs_ours 에 넣을 점 (물성 4 축 표 말고 '🔧 방법 원전' 블록 · C 기계 축)
  ① 이완 슬랩 2γ_s ≠ 응력 경로 적분 G (Table S3 · 비 0.58–4.1) — W_ad · 2γ 를 실측 G_c 대용으로 쓰지 않는 부류 규율의 근거
  ② LPSCl K 하한 계산 조건 (파괴까지 이은 곡선 · 최약 방향 근거 · L 규약 두 개 · 같은 범함수 탄성) — 조건 없이 '하한' 이라 부르지 않는다
-->
