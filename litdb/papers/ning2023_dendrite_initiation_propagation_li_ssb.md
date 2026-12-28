<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · API 한 번 호출 · 공유 파일 (INDEX · comparison · properties · talks · 커밋) 은 메인 세션이 합친다.
     그림 크롭 27 장: 그림 24 (본문 Fig. 1–4 = 4 · SI Fig. S1–S15 · S17–S21 = 20) + 표 3 (Table S1–S3). 전부 실행기 도구 (tools/litdb/extract_figures.py) 크롭 · 손 크롭 없음.
     첨부로 본 그림 15 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_S1 · fig_S2 · fig_S3 · fig_S4 · fig_S5 · fig_S6 · fig_S7 · fig_S8 · fig_S9 · fig_S10 · fig_S11 (축이 있는 패널은 화소 좌표로 눈금 보간 판독).
     첨부 안 된 크롭 12 장: fig_S12 · S13 · S14 · S15 · S17 · S18 · S19 · S20 · S21 (크기 상한 6 MB) · tab_S1 · tab_S2 · tab_S3.
       → SI PDF 를 document 블록 (쪽 글 + 쪽 그림) 으로 받았으므로 S12–S21 은 '쪽 그림으로 봄 (크롭 아님)' — 해상도가 낮아 판독 오차를 크게 잡았다. 표 S1–S3 은 PDF 글 층으로 읽고 쪽 그림으로 대조했다.
     크롭이 없는 그림: Fig. S16 (SI PDF p.12 맨 위 · 추출기가 '거의 백지 0.987' 로 건너뛴 번호 공백 — 실제로는 초록 마름모 4 점 산점도). 값은 캡션 [인쇄] + 쪽 그림 판독 → 메인 세션이 손 크롭 (manual_crop) 해야 한다.
     Supplementary Video 1 (Sup2 · .mp4) 은 안 봤다 — API 는 영상을 못 본다. 원문 설명은 Fig. 1 캡션 한 줄뿐 (§5.7).
     쪽 표기: 본문 PDF p.1–7 = 인쇄 287–293 → 'p.287' 꼴 인쇄 쪽 · PDF p.8–9 = 온라인 Methods · 자료 · 감사 (인쇄 쪽 번호 없음) → 'Methods (PDF p.8)'.
              SI PDF p.1 = 표지 · SI PDF p.(n+1) = SI 인쇄 쪽 n → 'SI p.n' 은 SI 인쇄 쪽 (예: Table S3 = SI p.14 = SI PDF p.15).
     우리 값 (W_ad · γ · 탄성 · 전도도 · ESW) 은 싣지 않는다 — 위치만 (§7 · 맨 끝 용훈 포메이션). -->

# Dendrite initiation and propagation in lithium metal solid-state batteries — Ning, Li, Melvin et al. (*Nature* **2023**, 618, 287–293)

> slug `ning2023_dendrite_initiation_propagation_li_ssb` · DOI `10.1038/s41586-023-05970-4` · type `exp + 연속체 (COMSOL · 라플라스 전위 + 멱법칙 크리프 Li 흐름 + 선형 탄성 J-적분) · 원자 단위 계산 0` · PDF `litdb/inbox/batch_fracture/3. Dendrite initiation and propagation in lithium metal solid-state batteries.pdf` (본문 9 pp = 인쇄 287–293 + 온라인 Methods 2 pp) + `litdb/inbox/batch_fracture/3. Sup1) Dendrite initiation and propagation in lithium metal solid-state batteries.pdf` (SI 15 pp = 표지 + SI p.1–14 · `Fig. S1`–`S21` · `Table S1`–`S3`) + `litdb/inbox/batch_fracture/3. Sup2) Dendrite initiation and propagation in lithium metal solid-state batteries.mp4` (Supplementary Video 1 · 안 봄) · digested `2026-12-07` · status ✅ (메인 세션 대조 전) · 태그 **[외부]** · 분류 🔨 취성 파괴 · 벽개 · 입계 분리
> elements: Li, P, S, Cl
> methods: —  (해당 없음 — 목록 기법 0 · 실험 = operando 방사광 XCT · plasma FIB-SEM · FIB-SIMS · 온라인 질량분석 (H₂) · in situ 나노압입 (Oliver–Pharr E · H, cube-corner LEM K_IC) · 미세 외팔보 굽힘 · 3 전극 정전류 순환 · 연속체 = COMSOL 라플라스 전위 + 멱법칙 크리프 Li 유동 + 선형 탄성 J-적분 · 나노압입 E 는 실측이라 `elastic` (DFT C_ij) 태그를 달지 않았다)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 56/56 · 뜻 대조는 안 함

> **저자**: Ziyang Ning (1, 2, †) · Guanchen Li (3, 4, 5, †) · Dominic L. R. Melvin (1, 5, †) · Yang Chen (1, 6) · Junfu Bu (1, 5) · Dominic Spencer-Jolly (1, 5) · Junliang Liu (1) · Bingkun Hu (1) · Xiangwen Gao (1, 5) · Johann Perera (1) · Chen Gong (1) · Shengda D. Pu (1) · Shengming Zhang (1) · Boyang Liu (1, 5) · Gareth O. Hartley (1, 5) · Andrew J. Bodey (7) · Richard I. Todd (1) · Patrick S. Grant (1, 5) · David E. J. Armstrong (1, 5) · T. James Marrow\* (1) · Charles W. Monroe\* (3, 5) · Peter G. Bruce\* (1, 5, 8). † = 같은 기여 (Ning · Li · Melvin). 1 = Department of Materials, University of Oxford · 2 = Fujian Science & Technology Innovation Laboratory for Energy Devices (21C Lab), Ningde · 3 = Department of Engineering Science, University of Oxford · 4 = James Watt School of Engineering, University of Glasgow · 5 = The Faraday Institution, Harwell Campus · 6 = Department of Mechanical Engineering, University of Bath · 7 = Diamond Light Source · 8 = Department of Chemistry, University of Oxford (p.287 · SI p.1).
> 접수 2022-10-02 · 수락 2023-03-17 · 온라인 2023-06-07 · *Nature* 618, 8 June 2023 (p.287). 기여: Z.N. · G.L. · D.L.R.M. = 전 부분 · 모형 = G.L. · Y.C. · C.W.M. · 감독 = C.W.M. · T.J.M. · P.G.B. (PDF p.9). 이해충돌 없음. 자료 · 코드 = '교신 저자에게 합당한 요청 시' (PDF p.9). 자금: Faraday Institution SOLBAT (FIRG007 · FIRG008 · FIRG026) · EPSRC (EP/M009521/1 · EP/M02833X/1) · Henry Royce Institute (EP/R0066X/1 · EP/S019367/1 · EP/R010145/1) · Diamond I13-2 빔타임 MG23980-1 (PDF p.9).
> 심사자: "Nature thanks Kelsey Hatzell, Chen-Zi Zhao and the other, anonymous, reviewer(s)" (PDF p.9) — Hatzell 은 litdb `park2025_li_kinetics_agc_porous_interlayer_reservoir_free` 의 교신 저자.
> Jeff Sakamoto 는 저자가 아니다 — 참고문헌 [18] (Masias … Sakamoto, J.) · [30] (Haslam, Wolfenstine & Sakamoto) · SI [2] (Masias) 에만 나온다.
> 계보: 같은 Oxford 그룹의 선행 [3] Ning *Nat. Mater.* 20, 1121–1129 (2021) ('도금이 만든 균열 시각화') · [4] Kasemchainan *Nat. Mater.* 18, 1105–1111 (2019) ('임계 탈리 전류 → 도금 시 덴드라이트') → **본 논문 (시작 ↔ 전파 분리 + 적층압)**.
> 🎤 관련 발표: 확인 못 함 — 이 호출은 `litdb/talks/*` 를 볼 수 없다 (메인 세션이 '논문 에이전트 인입 대기열' 을 grep).

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| **Q1. 덴드라이트 '시작' (기공 · 국부 입계 강도 · 전류밀도) 과 '전파' (거시 K_IC · 필라멘트 길이 · 적층압) 는 어떻게 갈리고, 근거는 무엇인가** | **결정 변수 목록 (저자 정의)**: 시작 = 국부 (미시) 입계 파괴 강도 · 기공 크기 · 기공 개체 밀도 · 전류밀도 / 전파 = 거시 파괴 인성 · 건조 균열을 부분 점유한 Li 필라멘트 길이 · 전류밀도 · 적층압 · 반주기 용량 (p.287 초록). **관측 근거**: operando XCT 에서 (a) Li 전극 가장자리 박리 (7 min 20 s) → (b) 횡균열 전파 → (c) 단락, 균열이 Li 보다 먼저 상대 전극에 닿음 (`Fig. 1a–c` · `Fig. S8`). 박리 경로는 계면에서 20–50 μm 깊이의 기존 기공을 잇는다 (`Fig. 1c`). 기공 속 Li = FIB-SIMS (`Fig. 1d`) · H₂ 지연 검출 (`Fig. 1e` · `Fig. S9`). **모형 근거**: 시작 = 기공 (R 1.5 μm) + 미세균열 (L 5 μm · a 0.3 μm) 속 Li 멱법칙 크리프 압출 압력 ΔP 가 σc 를 넘을 때 (`Fig. 2d,e`) → CCD_init ≈ 1.0 mA cm⁻². 전파 = 200 μm × 2 μm 건조 균열 속 Li 길이 l_d 에 대한 J-적분이 J_c (K_IC 로부터) 를 넘을 때 (`Fig. 3c–e`) → l_d ≈ 115 μm, i_prop 2.4 (7 MPa) / 4.2 (0 MPa) mA cm⁻². ⚠ 근거 강도: 두 단계의 '분리' 는 관측상 정성 (박리 → 횡균열 순서 · 건조 균열) + 모형상 정량이고, 시작 단계의 '기공 압력' 자체는 측정되지 않았다 (§6). | [인쇄] p.287 · p.288–290 · `Fig. 1`–`Fig. 3` · SI p.2–6 |
| **Q2. 미세 외팔보 입계 강도 · K_IC 실측과 시편 (조성 · 밀도 · 입경)** | σc = **91.1 ± 14.5 MPa** (미세 외팔보 굽힘 · 3 개 평균 · PFIB 가공 · 오각형 단면 · cube-corner 끝으로 변위 제어 2.5 nm s⁻¹ 로 파괴까지 · σc = P_f L_C y / I). 파면이 매끈 → 입계 파괴 '간접 증거 · 결정적이지 않음' (`Fig. S20`). K_IC = **0.69 ± 0.12 MPa m^½** (cube-corner 압입 · LEM 식 (1) · 압흔마다 계산 후 평균). E = **28.0 ± 1.8 GPa** · H = **921 ± 196 MPa** (Berkovich · Oliver–Pharr · 'several indents'). 모두 SEM 안 in situ (Hysitron PI 88 / TESCAN) · 기름 없이 밀폐 이송. 시편 = Li₆PS₅Cl 분말 (MSE Supplies · **D50 ≈ 10 μm**) → 5 mm 다이 **400 MPa** 일축 압축 → **300 °C 20 min** 소결 · XCT 시편과 '같은 조건' 소결. **상대 밀도 · 기공률 · 결정립 크기 = 원문에 없음.** 외팔보 치수 · 압흔 개수 · 하중 · LEM 상수 α 값 = 원문에 없음. 기공 통계 = XCT 500 × 500 × 20 μm³ 부분부피에서 3.25 μm 이상 기공의 평균 최근접 거리 **10 μm** (`Fig. S11`). | [인쇄] `Table S3` (SI p.14) · Methods (PDF p.8) · SI p.2 · p.6 · [미확인] 밀도 · 입경 · 치수 |
| **Q3. 모형 식** | 시작: 비압축 (S1) · 운동량 (S2) · 소성 변형률 속도 + 응력 (S3) · 멱법칙 의사 점성 η = K(ε̄̇/ε̄̇_ref)^(n−1) (S4) · 계면 Li 속도 u_in = κM_Li E⊥ /(Fρ_Li) (S5) · SE 라플라스 ∇²Φ = 0 · 경계 `Table S1`. 전파: 위 + 끝 메니스커스 압력 p_tip = γ/r (S6) · SE 코시 평형 ∇·σ = 0 (선형 탄성) · J-적분 (S7) · 변형 에너지 밀도 (S8) · SIF = √(JE/(1−ν²)) (번호 (S6) 중복) · 경계 `Table S2`. 실험식: LEM K_IC = α(E/H)^½ P/c^{3/2} (Methods 식 (1)) · σc = P_f L_C y / I. 가정 7 개 (정상 상태 · Li 완전 도체 · 등전위 계면 · 라플라스 · 크리프 = 점성 흐름 · 계면 속도 = 도금 속도 · SE 선형 탄성). | [인쇄] SI p.2–6 · `Table S1` · `Table S2` · Methods (PDF p.8) · 상세 §8 |
| **Q4. Li₆PS₅Cl 수치와 조건** | 기계 4 값 (`Table S3`) + ν 0.37 (Deng et al. 제일원리 소환) + κ '0.1 mS/m' (모형 입력 · Deiseroth 소환 · 결과에서 약분). 전지 (3 전극 · 도금 4.0 / 탈리 0.05 mA cm⁻² · 반주기 0.5 mAh cm⁻² · **30 °C** — 온도는 SI `Fig. S17` 캡션에만): 단락까지 0.1 MPa **170** · 7 MPa **35** · 10 MPa **26** · 28 MPa **14** · 34 MPa **11** 사이클 · 0 °C 7 MPa **17 (본문) / 16th (SI)**. 단일 도금 4 mA cm⁻² 단락 용량 0.1 / 7 / 10 / 28 MPa = **3.6 / 1.7 / 1.4 / 0.9 mAh cm⁻²** (`Fig. S16`). XCT 셀 (3.0 mA cm⁻² · 7 MPa · 2 mm Li) 단락 ≈ 2,050 s ≈ 1.7 mAh cm⁻² (판독 + 산술). 모형 출력 CCD_init ≈ 1.0 · i_prop 2.4 / 4.2 mA cm⁻². | §3 전체 |
| **Q5. Li 가 '건조 균열' 을 끝이 아니라 뒤에서 미는 기전 (쐐기 열림)** | 관측: "dry cracks that lengthen and widen on plating, in which Li fills the base but is absent from the tip" (p.289) · `Fig. S8` 녹색 Li 가 균열 앞끝보다 뒤처짐 · `Fig. 1b` 균열 폭 (iv) ≈ 2 μm (원문 치수) → (vii) ≈ 15–20 μm (판독). 모형: Li 와 닿은 균열 옆면 (파란 면) 의 도금 → 점소성 흐름 → 일부는 끝 쪽 Q_grow · 일부는 밑동으로 Q_ext 압출; 삼중선 (빨간 선) 도금은 길이를 직접 늘림 (`Fig. 3b`). 옆면 Li 압력 p(x) 가 균열면을 밀어 (`Fig. S6`) 끝의 J 를 키움 — J 는 l_d 에 초선형 (`Fig. 3c`). 적층압은 Li 출구 압력 경계로 들어가 압출을 막고 끝 쪽 흐름을 돕는다 (p.289) → 반주기마다 순 길이 증가 (`Fig. 4a,b`). | [인쇄] p.289–290 · `Fig. 3` · `Fig. S3`–`S7` · [판독] `Fig. 1b` |
| **Q6. Sup2 영상** | **안 봤다.** 원문의 영상 언급 = `Fig. 1b` 캡션 "See also Supplementary Video 1." (p.288) 한 줄뿐 — 영상의 길이 · 프레임 간격 · 내용 설명은 본문 · SI 어디에도 없다. | [미확인] 영상 내용 |
| **Q7. 분류 — 🔨 취성 파괴 · 벽개 · 입계 분리 (W_ad 갈래) 의 부류 표지** | 이 논문의 파괴 값은 **전부 실측 또는 실측에서 유도한 부류**다: σc (실측-국부) · K_IC (실측-거시) · J_c = G_c ≈ 14.7 J m⁻² (K_IC · E · ν 로 유도 · 우리 산술) · E · H (실측). **DFT 벽개 · 분리 에너지 (2γ · W_sep · W_ad) 는 원문에 0 개.** ν 0.37 만 DFT 소환값이다. γ = 0.45 J m⁻² 는 **Li 금속** 표면 에너지 (SI ref 3 소환) 로 끝 메니스커스 압력에만 쓰였다 — SE 벽개 에너지가 아니다. → §3a 표의 '부류' 칸 · §7 은 부류가 다른 값을 같은 줄에 두지 않는다. | [인쇄] `Table S3` · SI p.5–6 |
| **Q8. 우리 트랙 (용훈 포메이션)** | → 맨 끝 절 | — |

---

## 1. 한 줄 요약

소결 Li₆PS₅Cl (≈1 mm) 펠릿에서 Li 덴드라이트 파괴는 **두 개의 서로 다른 과정**이다 — **시작** 은 미세균열로 표면과 이어진 표면 아래 기공이 Li 로 차고, 계속 도금되는 Li 가 좁은 균열을 따라 느리게 (점소성) 빠져나가며 쌓인 압력이 **국부 입계 강도 (σc 91.1 MPa)** 를 넘을 때 일어나고, **전파** 는 Li 가 일부만 채운 '건조 균열' 을 **뒤에서 쐐기처럼 벌려** 거시 **K_IC (0.69 MPa m^½)** 기준을 넘을 때 일어난다; 적층압은 전파를 키워 (7 MPa 35 사이클 vs 0.1 MPa 170 사이클에서 단락) **'Li 음극을 누르면 해롭다'** 는 결론을 낸다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Ning, Li, Melvin … Marrow\*, Monroe\*, Bruce\* (Oxford) | *Nature* 618, 287–293 (2023) | 10.1038/s41586-023-05970-4 | Li \| Li₆PS₅Cl (소결) \| Li · Li 금속 전극 (초기 상태) | exp (operando XCT · FIB-SEM/SIMS · 질량분석 · 나노압입 · 미세 외팔보 · 3 전극 순환) + 연속체 (COMSOL) |

**동기 (원문)**: 기존 덴드라이트 침투 모형은 "generally focused on a single process for dendrite initiation and propagation, with Li driving the crack at its tip5–9" (p.287) — 시작과 전파를 하나로, 그리고 Li 가 균열 **끝** 에서 민다고 봤다.

**질문**: ① 시작과 전파는 같은 과정인가 · ② 시작을 정하는 재료 지표는 거시 K_IC 인가 국부 강도인가 · ③ 전파에서 Li 는 끝을 미는가 뒤를 미는가 · ④ 적층압은 시작 · 전파 · 단락까지 사이클에 어떻게 작용하는가.

**답 (저자)**: ① 다르다 · ② 시작 = 국부 (입계) 강도 + 기공 크기 · 밀도 + 전류 · ③ 뒤에서 (쐐기) · ④ 수 MPa 는 시작 전류를 바꾸지 않지만 (50 MPa 넘으면 낮춘다) 전파 · 단락은 크게 앞당긴다 (p.287).

---

## 3. 핵심 수치 총정리 ★

### 3a. 시편 · 실측 기계 물성 — 부류 표지 포함 (★ Q2 · Q7)

| 항목 | 값 | 조건 · 방법 | 부류 | 표지 · 위치 |
|---|---|---|---|---|
| 분말 | Li₆PS₅Cl · D50 ≈ 10 μm · MSE Supplies | 구매 | — | [인쇄] Methods (PDF p.8) |
| 성형 | 5 mm 스테인리스 다이 · 일축 400 MPa | Ar 글러브박스 (O₂ · H₂O < 0.1 ppm) | — | [인쇄] Methods |
| 소결 | 300 °C · 20 min → 실온 냉각 | 로 분위기는 '모든 절차를 글러브박스 안에서' 한 줄뿐 | — | [인쇄] Methods |
| 두께 | ≈ 1 mm (본문) · w = 1 mm (모형) | — | — | [인쇄] p.292 · SI p.2 |
| 상대 밀도 · 기공률 | — | — | — | **[미확인]** |
| 결정립 크기 | — (분말 D50 만) | — | — | **[미확인]** |
| 탄성 계수 E | **28.0 ± 1.8 GPa** | 나노압입 Berkovich · Oliver–Pharr · 'several indents' · 'Indentation modulus' 로 계산 (환산 E 인지 E_IT 인지 [미확인]) | 실측 (소결 다결정) | [인쇄] `Table S3` · SI p.6 · Methods |
| 경도 H | **921 ± 196 MPa** | 나노압입 | 실측 | [인쇄] `Table S3` |
| 파괴 인성 K_IC | **0.69 ± 0.12 MPa m^½** | cube-corner 압입 · LEM 식 (1) · 압흔 평균 · pile-up 최소화 확인 (`Fig. S21`) | **실측-거시 K_IC** | [인쇄] `Table S3` · SI p.6 |
| 국부 파괴 강도 σc | **91.1 ± 14.5 MPa** | 미세 외팔보 3 개 · 굽힘 표면 인장 응력 평균 | **실측-국부 σc** ('grain boundary strength' 로 부름) | [인쇄] `Table S3` · Methods |
| log₁₀σc | 7.96 | log₁₀(91.1×10⁶) = 7.9595 | (유도) | [카드 산술] · `Fig. 2d` 파선 판독 7.96 ± 0.01 과 일치 |
| 포아송 비 ν | 0.37 | Deng et al. (SI ref 4 · *J. Electrochem. Soc.* 163, A67–A74 (2015) · 제일원리 계산) | **소환-DFT** (이 논문의 유일한 DFT 값) | [인쇄] SI p.6 |
| 임계 에너지 해방률 J_c (= G_c) | **≈ 14.7 N m⁻¹ (= J m⁻²)** | J_c = K_IC²(1−ν²)/E = (0.69×10⁶)² × 0.8631 / 28×10⁹ (평면 변형) | **유도 G_c** (실측 K_IC 에서) | [카드 산술] · `Fig. 3c,d` 파선 판독 ≈ 14.8 ± 0.3 과 일치 |
| 특성 길이 ℓ_ch = (K_IC/σc)² | ≈ 57 μm | (0.69/91.1)² m = 5.74×10⁻⁵ m | 유도 (우리) | [카드 산술] |
| E/H | 30.4 | 28,000 / 921 | 유도 | [카드 산술] |
| DFT 벽개 · 분리 (2γ · W_sep · W_ad) | — | — | **DFT 부류 — 원문 0 개** | [미확인] (원문에 없음) |
| γ (Li 금속 표면 에너지) | 0.45 J m⁻² | 끝 메니스커스 압력 p_tip 용 | 소환 (SI ref 3 · Sharafi *Chem. Mater.* 29, 7961–7968 (2017)) — **SE 값 아님** | [인쇄] SI p.5 |

> ⛔ 부류 규율: J_c ≈ 14.7 J m⁻² (실측 K_IC 유도 · 소결체 · 미세구조 소산 포함) 는 DFT 2γ · W_sep (완전 결정 · 0 K · 원자 결합 끊기) 와 **같은 줄에 두지 않는다**.

### 3b. 시작 (initiation) 모형 — 입력 · 출력 (★ Q1 · Q3)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 기공 반경 R | 1.5 μm (XCT + FIB-SEM `Fig. S10`) | [인쇄] SI p.2 · `Fig. S10` 판독 기공 폭 ≈ 2.5–3 μm (눈금 1 μm ≈ 90 화소 · ±0.3 μm) |
| 미세균열 길이 L (= 기공 깊이) | 5 μm | [인쇄] SI p.2 · `Fig. 2` 캡션 · `Fig. S10` 판독 ≈ 5.5 μm (±0.5) |
| 미세균열 반경 a | 0.3 μm | [인쇄] SI p.2 · `Fig. 2` 캡션 ('a is 300 nm') |
| 전극 간 거리 w | 1 mm | [인쇄] SI p.2 |
| 기공 간 거리 d | 10 μm (XCT 평균 최근접 거리 · 반경 방향 계산 영역 = d/2) | [인쇄] SI p.2 · `Fig. S11` |
| SE 전도도 κ | **'0.1 mS/m'** (Deiseroth 2008 소환) — 글 층 · 쪽 그림 모두 이 글자. = 10⁻⁶ S cm⁻¹ 로 흔한 Li₆PS₅Cl 크기와 맞지 않으나 원문 오기로 단정하지 않는다 · 라플라스 + 오믹 경계에서 κ 는 약분되어 결과에 영향 없음 (§8) | [인쇄] SI p.2 · 크기 의문 [미확인] |
| Li 크리프 n | 0.1524 ('Maisa et al.' = 참고문헌 Masias) · 1/n = 6.56 | [인쇄] SI p.3 · [카드 산술] 1/0.1524 = 6.56 |
| ε̄̇_ref · K | 2.828×10⁻⁷ s⁻¹ · 10¹² Pa·s · 하한 전단률 10⁻⁸ s⁻¹ (수치용) | [인쇄] SI p.3 |
| 기준 유동 응력 (단순 전단) | τ = K ε̇_ref ≈ 0.28 MPa (ε̄̇ = ε̇_ref 일 때) | [카드 산술] 10¹² × 2.828×10⁻⁷ Pa |
| F · ρ_Li · M_Li | 96485 C mol⁻¹ · 534 kg m⁻³ · 7 g mol⁻¹ | [인쇄] SI p.3 |
| 도금 속도 / 1 mA cm⁻² | u_in ≈ 1.36 nm s⁻¹ ≈ 4.9 μm h⁻¹ | [카드 산술] M/(Fρ) = 1.36×10⁻¹⁰ m³ C⁻¹ × 10 A m⁻² |
| 판정 | 기공 최대 둘레 응력 = 계면 압력 = σc (기공이 계 안의 가장 큰 결함) | [인쇄] SI p.3 |
| **출력 CCD_init** | **≈ 1.0 mA cm⁻²** ('in line with typical experimental values4,23') · 실험 보고 범위 0.5–3.0 mA cm⁻² (refs 4, 23) | [인쇄] p.289 · p.291 |
| `Fig. 2d` 파선 교차 (log₁₀ i) | 1.5 μm ≈ 0.40 (≈ 2.5 mA cm⁻²) · 1.0 μm ≈ 0.55 (≈ 3.5) · 0.5 μm ≈ 0.77 (≈ 5.9) · 기공 없음 (0.3) ≈ 0.95 (≈ 9) | [판독] `Fig. 2d` · 가로 눈금 1 자릿수 = 142 화소 보간 · ±0.05 자릿수 |
| `Fig. 2e` 에서 R 1.5 μm · σc 7.96 보간 | log₁₀ i_init ≈ 0.4 (≈ 2.5 mA cm⁻²) | [카드 산술] 8.0 곡선 ≈ 0.70 − 6.56 × 0.04 (§5.3) |
| σc ± 1σ 에 대한 CCD_init 폭 | 본문 1.0 을 기준으로 ×0.32 – ×2.6 → 0.32–2.6 mA cm⁻² | [카드 산술] (76.6/91.1)^6.56 = 0.32 · (105.6/91.1)^6.56 = 2.6 |

### 3c. 전파 (propagation) 모형 — 입력 · 출력 (★ Q1 · Q5)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 건조 균열 길이 l_c | 0.2 mm (= 200 μm · `Fig. 1b (iv)` 에서) | [인쇄] SI p.4 · p.289 |
| 균열 폭 2a | 2 μm · 반구 끝 | [인쇄] SI p.4 |
| 계 길이 w · 반폭 d | 1 mm · 2 mm | [인쇄] SI p.4 |
| p_tip = γ/r · r = a/cos θ | γ 0.45 J m⁻² · 'θ = arc cos(2/3) = 151°' (산술 모순 — §14) → |p_tip| ≈ 0.30 MPa (θ = 48.2° 로 계산) 또는 ≈ 0.39 MPa (θ = 151° 로 계산 · 부호 반대) | [인쇄] SI p.5 · [카드 산술] a = 1 μm |
| SE | 선형 탄성 · E 28 GPa · ν 0.37 · K_IC 0.69 | [인쇄] SI p.6 |
| 계산 조건 | 셀 전류 3.0 mA cm⁻² · 7 MPa · 준정적 | [인쇄] p.289 |
| **임계 Li 길이 (3.0 mA cm⁻² · 7 MPa)** | **≈ 115 μm** ('half the crack length') | [인쇄] p.290 · `Fig. 3c` 교차 판독: 7 MPa ≈ 113 μm · 1 / 0 MPa ≈ 116 μm (가로 4.19 화소 μm⁻¹ · ±2 μm) |
| **i_prop (l_d 115 μm)** | **7 MPa 2.4 mA cm⁻² · 0 MPa 4.2 mA cm⁻²** | [인쇄] p.290 · `Fig. 3d` 교차 판독 log₁₀ i ≈ 0.37 / 0.62 (log₁₀ 2.4 = 0.380 · log₁₀ 4.2 = 0.623) |
| J vs i 기울기 (`Fig. 3d`, 0 MPa) | d log J / d log i ≈ 0.31 ≈ 2n (= 0.305) | [카드 산술] 판독 J(1) ≈ 9.4 → J(10) ≈ 19.0 |
| J vs l_d 지수 (`Fig. 3c`, 0 MPa) | J ∝ l_d^≈4 (75 → 125 μm 에서 2.2 → 17 N m⁻¹) | [카드 산술 · 판독] |
| 임계 길이 vs K_IC (`Fig. 3e`, l_c 200 μm · 0 MPa) | K_IC 0.75: log i_prop −0.72 → 150 μm · 0 → ≈ 133 · 1.0 → ≈ 113 / 0.50: −1.0 → ≈ 130 · 0 → ≈ 112 · 1.0 → ≈ 93 / 0.25: −1.0 → ≈ 94 · 0 → ≈ 79 · 1.0 → ≈ 67 μm | [판독] `Fig. 3e` · 세로 3.2 화소 μm⁻¹ · ±2 μm |
| 반주기 순 성장 (`Fig. 4a`, 0.5 mAh cm⁻²) | 7 MPa ≈ 5.7 μm · 1 MPa ≈ 0.6 μm · 0 MPa = 0 | [판독] `Fig. 4a` · ±0.1 μm |
| 순환 중 길이 (`Fig. 4b`) | 7 MPa 첫 봉 ≈ 106 → 둘째 ≈ 151 → 셋째 ≈ 193 → 이후 > 200 μm · 파선 ≈ 110 μm | [판독] `Fig. 4b` · ±3 μm |
| 모의 전류 · 탈리 전류 · 반주기 용량 (`Fig. 4a,b`) | — | **[미확인]** (캡션 · 본문에 없음) |

### 3d. 전지 실험 (★ Q4)

| 실험 | 조건 | 결과 | 표지 · 위치 |
|---|---|---|---|
| Operando XCT 대칭 셀 | Li (2 mm · 100 μm 두께) \| Li₆PS₅Cl \| Li · 3.0 mA cm⁻² · 3.0 mAh cm⁻² 목표 · 7 MPa (스프링 · 변환기 보정) | 단락 ≈ 2,050 ± 30 s · 직전 전압 ≈ 2.62 V → 단락 용량 ≈ 1.71 mAh cm⁻² | [판독] `Fig. 1a` · [카드 산술] 3.0 × 2050/3600 |
| 3 전극 · 0.1 MPa | 도금 4.0 / 탈리 0.05 mA cm⁻² · 반주기 0.5 mAh cm⁻² · 30 °C | **170 사이클** 에서 단락 ('fivefold') | [인쇄] p.287 · p.291 · `Fig. 4c` · 온도 = SI p.11 `Fig. S17` 캡션 |
| 3 전극 · 7 MPa | 같음 | **35 사이클** ('short-circuited during the 35th cycle') | [인쇄] p.291 · `Fig. 4d` |
| 비 | 170 / 35 = 4.86 ('fivefold') | — | [카드 산술] |
| 3 전극 · 10 / 28 / 34 MPa | 같음 | 26th / 14th / 11th 사이클 | [인쇄] SI p.10 `Fig. S14` |
| 단일 도금 4 mA cm⁻² | 0.1 / 7 / 10 / 28 MPa ('Fig. S14 와 다른 셀') | 단락까지 3.6 / 1.7 / 1.4 / 0.9 mAh cm⁻² (= 54 / 25.5 / 21 / 13.5 min) | [인쇄] SI p.11 `Fig. S16` · [카드 산술] 시간 |
| 0 °C · 7 MPa | 4.0 / 0.05 mA cm⁻² · 0.5 mAh cm⁻² | 본문 'failing after only 17 cycles' · SI 'Failure occurs on the 16th cycle' | [인쇄] p.291 ↔ SI p.11 (불일치 · §14) |
| 사이클 시간 (4.0 / 0.05 · 0.5 mAh cm⁻²) | 도금 7.5 min + 탈리 10 h ≈ 10.1 h/사이클 → 35 사이클 ≈ 15 일 · 170 사이클 ≈ 72 일 · 0 °C 16 사이클 ≈ 6.8 일 | — | [카드 산술] |
| 도금 과전압 (WE vs RE) | 0.1 MPa ≈ −29 → −22 → −17 mV (초기 → 중기 → 말기) · 7 MPa ≈ −26 → −32 mV · 0 °C ≈ −190 mV | — | [판독] `Fig. 4c,d` (±1 mV) · `Fig. S17` 쪽 그림 (±10 mV) |

### 3e. 진단 실험

| 실험 | 조건 | 결과 | 표지 · 위치 |
|---|---|---|---|
| XCT | I13-2 (Diamond) · pink beam 8–30 keV · 화소 1.625 μm · 시야 4.7 × 4.4 mm² · 100 ms × 1,801 투영 / 180° | 스캔 간격 3 min 40 s (= 220 s) · 투영 노출만 180.1 s | [인쇄] Methods · [카드 산술] 1,801 × 0.1 s |
| 박리 경로의 기존 기공 | — | 계면에서 20–50 μm | [인쇄] p.289 · `Fig. 1c` 판독 박리 조각 ≈ 100 μm 폭 × ≈ 40 μm 깊이 (±5 μm) |
| 전파 중 균열 (`Fig. 1b (iv)`) | 11 min 0 s | 'approximately 200 µm long and 2 µm wide' | [인쇄] p.289 · [판독] ≈ 190–220 μm |
| 단락 뒤 균열 폭 | (vii) 33 min 0 s | ≈ 15–20 μm | [판독] `Fig. 1b` · 1.92 μm 화소⁻¹ · ±5 μm |
| H₂ 질량분석 | 0.05 mA cm⁻² · 2.0 mAh cm⁻² 도금 뒤 · Li 연마 제거 · 과량 LiOH 수용액 | 0–≈ 20.7 min 검출 0 · 첫 상승 ≈ 20.7 min · 최대 ≈ 40.8 (×10⁻¹⁰ molar) @ ≈ 23.0 min · 끝 ≈ 25.8 min · 초기 시편 검출 0 | [판독] `Fig. 1e` · `Fig. S9b` · ±0.2 min · ±1 |
| SIMS | 0.05 mA cm⁻² · 5.0 mAh cm⁻² 단일 도금 · Xe⁺ · ⁷Li⁺ | 기공 속 Li 신호 · 색 눈금 최대 485,010 AU · 기공 지름 ≈ 1.2 μm | [인쇄] `Fig. 1d` · Methods · [판독] 눈금 2 μm ≈ 75 화소 |
| SE 속 잔류 Li (탈리 뒤) | 4 / 0.05 mA cm⁻² · 0.5 mAh cm⁻² · 1 · 3 · 5 사이클 | 0.1 MPa ≈ 10 ('undetectable') · ≈ 250 · ≈ 295 nmol / 7 MPa ≈ 965 · ≈ 1,075 · ≈ 1,225 nmol | [판독 · 쪽 그림으로 봄 (크롭 아님)] `Fig. S13` · ±20 nmol |

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

| 값 | 출처 (원문 표기 그대로) | 쓰인 곳 |
|---|---|---|
| Li 크리프 n 0.1524 · ε̄̇_ref 2.828×10⁻⁷ s⁻¹ · K 10¹² Pa·s | SI [2] Masias et al. *J. Mater. Sci.* 54, 2585–2600 (2019) (SI 글은 'Maisa et al.') · 본문 [18] · [19] Sedlatschek *Acta Mater.* 208, 116730 (2021) | (S4) |
| ν 0.37 | SI [4] Deng, Wang, Chu, Luo & Ong *J. Electrochem. Soc.* 163, A67–A74 (2015) | (S6) SIF |
| γ_Li 0.45 J m⁻² | SI [3] Sharafi et al. *Chem. Mater.* 29, 7961–7968 (2017) | (S6) p_tip |
| κ '0.1 mS/m' | SI [1] Deiseroth et al. *Angew. Chem. Int. Ed.* 47, 755–758 (2008) | 라플라스 경계 |
| 실험 CCD 0.5–3.0 mA cm⁻² | [4] Kasemchainan *Nat. Mater.* 18, 1105–1111 (2019) · [23] Liu *Nano Lett.* 20, 6660–6665 (2020) | p.289 · p.291 |
| 용융 Li '수백 mA cm⁻²' | [26] Kinzer *Matter* 4, 1947–1961 (2021) | p.291 |
| SEI < 250 nm (자기 제한) | [31] Otto *Adv. Mater. Interfaces* 9, 2102387 (2022) | p.293 |
| 문헌의 적층압 '50 MPa 넘는 값' | [10]–[12] | p.287 |

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 전해질 시편 (Methods · PDF p.8)
- 모든 절차 Ar 글러브박스 (O₂ · H₂O < 0.1 ppm) [인쇄].
- Li₆PS₅Cl 분말 D50 ≈ 10 μm · MSE Supplies [인쇄] · 순도 · 로트 [미확인].
- 5 mm 스테인리스 다이 · 일축 400 MPa [인쇄] · 압축 시간 [미확인].
- 300 °C · 20 min 소결 → 실온 냉각 [인쇄] · 승온 속도 [미확인].
- 두께 ≈ 1 mm [인쇄 p.292] · 상대 밀도 · 기공률 · 결정립 [미확인].
- 기계 시험 시편과 XCT 시편은 "sintered under identical conditions" (p.287) [인쇄].

### 4b. 셀
- **Operando XCT 셀**: Li 100 μm 두께 → 지름 2 mm 원판, 펠릿 양면에 누름 · 맞춤형 관형 셀 (기밀) · 빔라인에서 적층압 7 MPa — 일정 스프링 힘, 변환기로 측정 · 보정 [인쇄 Methods]. 전류 ≈ 94 μA (3.0 mA cm⁻² × π(0.1 cm)²) [카드 산술].
- **3 전극 셀**: 같은 면에 지름 1 mm Li 원판 2 개 (작업 WE · 기준 RE), 1 mm 폭 고분자 절연 테이프 마스크로 분리 · 반대면에 지름 5 mm Li (상대 CE) · 파우치 진공 밀봉 (≈ 10⁻³ bar) [인쇄]. "a high forming pressure was used to ensure a good Li/Li6PS5Cl contact" — **형성 압력 값 [미확인]** · 접촉 확인 = FIB-SEM `Fig. S18` [인쇄]. 7 MPa 를 파우치에 가한 방법 [미확인].
- WE 면적 7.85×10⁻³ cm² → 도금 31 μA · 탈리 0.39 μA · WE 도금 중 CE 쪽 전류밀도 = 4.0 × (1/5)² = 0.16 mA cm⁻² [카드 산술].

### 4c. 전기화학
- 정전류 · 반주기 0.5 mAh cm⁻² · 도금 4.0 mA cm⁻² · 탈리 0.05 mA cm⁻² ("to ensure no void formation at the working electrode–solid electrolyte interface") · Gamry Interface 1010 [인쇄 Methods].
- 온도: 3 전극 순환 30 °C — **SI `Fig. S17` 캡션에만** ("Figure 4d (35 cycles), which was cycled at 30°C") [인쇄 SI p.11] · 0 °C 실험 (`Fig. S17`) · XCT · 질량분석 · SIMS 온도 [미확인].
- 반복 셀 수 (조건당) [미확인] — 그림마다 곡선 · 점 1 개.

### 4d. 분석
- **XCT** (Methods): Diamond I13-2 · pink beam 8–30 keV · PCO pco.edge 5.5 sCMOS + 4× 광학 → 화소 1.625 μm · 시야 4.7 × 4.4 mm² · 500 μm LuAG 섬광체 · 노출 100 ms · 단층마다 180° 에 1,801 투영 · 실험 전체 앞뒤로 dark 50 · flat 50 · 초기 상태 → 도금 중 연속 → 도금 끝에 마지막 단층 [인쇄]. 재구성 소프트웨어 [미확인] · 기공 분할 = Avizo Fire, 2×2×2 복셀 (3.25 μm)³ 넘는 기공, 대화형 문턱값 [인쇄 `Fig. S11`].
- **온라인 질량분석**: 소결 펠릿을 Li 사이에 두고 0.05 mA cm⁻² · 2.0 mAh cm⁻² 도금 · 대조 셀 = 같은 조립 · 전류 0 · 해체 후 Li 를 4,000 방 연마지로 제거 · 밀봉 바이알 + 자석 교반기 · 탈기 LiOH 수용액 과량 주입 → SE 녹으며 Li 와 반응해 H₂ · Prima BT (Thermo Fisher) 로 '총 기체 흐름의 %' 로 정량 [인쇄]. 전극 크기 [미확인].
- **Plasma FIB-SEM**: Helios G4 PFIB DualBeam (Thermo Fisher) · ILoad 진공 이송 (공기 노출 없음) · 5 mm 초기 펠릿 단면 [인쇄].
- **SIMS**: 0.05 mA cm⁻² · 5.0 mAh cm⁻² 단일 도금한 5 mm 펠릿 · Hiden Analytical EQS 정전 사중극 SIMS · Xe⁺ 집속 빔 · ⁷Li⁺ [인쇄]. 도금 시간 = 100 h [카드 산술].

### 4e. 기계 시험 (Methods · SI)
- **나노압입**: Hysitron PI 88 · TESCAN SEM 안 in situ · 밀폐 이송 용기 (광유 등 없이) [인쇄]. E · H = Oliver–Pharr, Berkovich 압흔 여럿 [인쇄] · 압흔 수 · 하중 · 깊이 [미확인] (`Fig. S21` 높이 지도 색 눈금 ±4 μm 로 보아 깊이 수 μm — 쪽 그림 판독).
- **K_IC**: cube-corner 끝으로 파괴 · LEM 식 K_IC = α (E/H)^½ (P/c^{3/2}) (c = 'total crack length') · 압흔별 계산 후 평균 · refs 34, 35 프로토콜 · pile-up 최소 확인 (`Fig. S21`) [인쇄]. **α 값 [미확인]**.
- **미세 외팔보**: Helios G4 PFIB + ILoad · 제작은 ref 36 (Di Maio & Roberts) · cube-corner 끝 · 변위 제어 2.5 nm s⁻¹ 파괴까지 · σc = P_f L_C y / I (P_f 파괴 하중 · L_C 하중점–균열 거리 · I 단면 2 차 모멘트 · y 중립면–윗면 거리 · 오각형 보 = ref 37 Chen) · 3 개 평균 [인쇄]. 치수 [미확인] — `Fig. S20` 파면 폭 ≈ 20–25 μm (쪽 그림 판독 · 눈금 5 μm · ±30 %).

### 4f. 모형 (상세 §8)
COMSOL [인쇄 SI p.3] · 판 · 메시 · 해법 [미확인] · 시작 = 원통 좌표 (축대칭) · 전파 = 2D 평면 (SIF 식이 평면 변형꼴) [인쇄 / 우리 해석].

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 Operando XCT: 박리 → 횡균열 → 단락 (`Fig. 1a–c` · `Fig. S8` · `Fig. S12` · p.287–289)

**`Fig. 1a` (전압–시간 · 3.0 mA cm⁻² · 7 MPa)** — 판독 (가로 500 s = 142 화소 · 세로 0.5 V = 31.5 화소 · ±30 s · ±0.05 V):
| 점 | 시각 (인쇄 · `Fig. 1b` 라벨) | 전압 [판독] |
|---|---|---|
| (i) | 0 s | ≈ 0.25 V |
| (ii) | 3 min 40 s = 220 s | ≈ 1.02 V |
| (iii) | 7 min 20 s = 440 s | ≈ 1.29 V |
| (iv) | 11 min 0 s = 660 s | ≈ 1.51 V |
| (v) | 14 min 40 s = 880 s | ≈ 1.70 V |
| (vi) | 18 min 20 s = 1,100 s | ≈ 1.90 V |
| (vii) | 33 min 0 s = 1,980 s | ≈ 2.62 V (최대) |
| 단락 | ≈ 2,050 s | → 0 V 수직 낙하 |
| (viii) · (ix) | 36 min 40 s · 60 min 40 s | 0 V |
- 전압이 0.25 → 2.62 V 로 단조 상승 — 겉보기 ASR ≈ 870 Ω cm² (2.62 V / 3.0 mA cm⁻²) [카드 산술]. **원문은 이 분극의 원인을 다루지 않는다** (펠릿 이온 전도도도 원문에 없음 [미확인]). 상대 전극도 3.0 mA cm⁻² 로 탈리되므로 탈리 쪽 보이드 (저자의 ref 4 기전) 가 섞였을 가능성 — 우리 해석, 원문 근거 없음.

**`Fig. 1b` (가상 단면 · 눈금 100 μm · 패널 위 = 도금 전극 · 윗줄 바로 아래 'Stripped electrode' 라벨 = 패널 아래 가장자리)** — 판독 (1.92 μm 화소⁻¹ · ±50 μm):
- (i) 'Li edge' 노란 점선 = Li 전극 가장자리 · (iii) 7 min 20 s 가장자리에서 박리 · (iv) 11 min 균열 ≈ 190–220 μm (원문 '200 µm long and 2 µm wide') · (v) ≈ 580 μm · (vi) ≈ 850 μm (패널 아래 가장자리 근처) · (vii)–(ix) 균열이 두께 전체를 가로지르고 폭 ≈ 15–20 μm 로 넓어짐 · (vii) 중간 높이에 작은 고리 (기공으로 보임).
- 균열 앞끝 속도 (iv → v) ≈ 1.7 μm s⁻¹ · (v → vi) ≈ 1.2 μm s⁻¹ [카드 산술 · 판독 기반] — 3.0 mA cm⁻² 평면 도금 두께 속도 ≈ 0.004 μm s⁻¹ (4.9 μm h⁻¹ × 3) 의 수백 배. 균열 끝이 Li 보다 훨씬 빨리 나아간다는 원문 해석과 같은 방향 (우리 해석).
- 원문: "This process accords with our earlier studies3 in that the crack reaches the other electrode before the Li dendrite, indicated by the lack of short circuit until after step (vii) (Fig. 1a)." (p.288) — 판독상 (vi) 1,100 s 에 이미 균열이 아래 가장자리 근처 → 단락 ≈ 2,050 s 까지 ≈ 950 s 지연.
- "Li also plates on the working electrode, which thickens as a result, not just in the crack." (p.288)

**`Fig. 1c` (도금 전극 근처 확대 · 눈금 50 μm = 74 화소)** — (i) 0 s 노란 화살표 = 박리에 관여할 기공 · (ii) 3 min 40 s 노란 음영 = 앞으로 떨어질 조각 (아직 붙어 있음 · '움직임을 보이려 음영') · 붉은 화살표 = 횡균열 경로의 기공 · (iii) 7 min 20 s 조각 분리 · 붉은 양방향 화살표 (계면 아래 ≈ 75 μm · 판독) · (iv) 11 min 0 s. 조각 ≈ 100 μm 폭 × ≈ 40 μm 깊이 [판독 ±5 μm] ↔ 원문 "connects pre-existing pores 20–50 μm from the interface" [인쇄 p.289].
- 해석 (원문): "Comparing (i) and (ii) shows that the pre-existing pores enlarge as plating proceeds, suggesting that they are being filled with Li." (p.289) — 관측 = 기공 '커짐' (1.625 μm 화소 한계 근처) · 해석 = Li 로 채워짐.

**`Fig. S8` (SI p.7 · 다른 셀)** — (a) 녹색 = 균열 속 Li, 작업 전극 → 상대 전극 쪽으로 진행 · (ii) 녹색이 균열 윗부분만 · 그 아래 균열은 빈 틈 · (iii)–(iv) 녹색이 상대 전극 근처까지 · 균열 바닥에 둥근 회색 덩어리. (b) 전압–시간 판독 (가로 1000 s = 95 화소 · ±50 s · ±0.03 V): (i) t ≈ 0 · ≈ 0.08 V → 꺾임 ≈ 900 s · ≈ 0.63 V → (ii) ≈ 3,360 s · ≈ 0.99 V → (iii) ≈ 6,320 s · ≈ 1.40 V (최대) → 0 V 낙하 → (iv) ≈ 6,500 s · 0 V → 끝 ≈ 7,300 s. **이 셀의 전류밀도 · 적층압 [미확인]** — `Fig. 1` 과 단락 시각 (≈ 2,050 s vs ≈ 6,320 s) · 전압 (2.6 vs 1.4 V) 이 달라 다른 실험이다.
- 원문: "The short circuit occurs at the point at which the Li reaches the counter electrode." (p.288)

**`Fig. S12` (SI p.9 · 쪽 그림으로 봄 (크롭 아님))** — `Fig. 1b (vii)` 의 3D 렌더 · 상자 877.5 × 617.5 × 1028.625 μm (그림 글자 · 글 층은 '1028 6. 25' 로 깨져 쪽 그림으로 확인) = 540 × 380 × 633 복셀 [카드 산술 ÷ 1.625] · 도금 전극 (위) 과 탈리 전극 (아래) 사이를 잎 모양의 평면 균열이 가로지른다 (가운데 폭이 가장 넓음 · 판독) → "approximately planar crack" (p.289) 의 근거.

### 5.2 표면 아래 기공 속 Li 증거 (`Fig. 1d,e` · `Fig. S9` · `Fig. S10` · p.289)

- **`Fig. 1d`**: FIB-SEM 단면 + ⁷Li⁺ SIMS 겹침 · 눈금 2 μm · 색 0–485,010 AU [인쇄] · 기공 하나가 밝게 (지름 ≈ 1.2 μm 판독) · 기공 위아래로 세로 밝은 선이 지나가나 원문은 설명하지 않는다 (미세균열인지 가공 줄무늬인지 [미확인]). 시편 = 0.05 mA cm⁻² · 5.0 mAh cm⁻² (Methods).
- **`Fig. 1e`** = **`Fig. S9b(ii)`** (같은 자료로 보임 — 모양 · 봉우리 위치 일치 · 판독): 0 – ≈ 20.7 min 은 0 · ≈ 20.7 min 첫 상승 · 봉우리 ≈ 25 (≈ 21.5 min) · ≈ 33 (≈ 22.6 min) · 최대 ≈ 40.8 (≈ 23.0 min) · ≈ 16 (≈ 24.4 min) · ≈ 15 (≈ 25.2 min) · ≈ 25.8 min 이후 0 (단위 10⁻¹⁰ molar · 가로 5 min = 93 화소 · ±0.2 min · ±1).
- **`Fig. S9b(i)`** 초기 시편: 0–30 min 내내 0 [판독].
- **`Fig. S9a`** 모식도: Li 연마 → (대조) / 'Charge for 20 h' → Li 연마 → 펠릿 + 교반기 + 과량 LiOH → H₂ → 질량분석기. ⚠ 0.05 mA cm⁻² 로 2.0 mAh cm⁻² 는 40 h [카드 산술] — '20 h' 와 어긋난다 (§14).
- 해석 (원문): "The lag in H2 detection is consistent with Li being primarily deposited in subsurface pores." (p.289) — 지연 = 표면 근처가 아니라 안쪽 Li. 관측 (지연된 H₂) 과 해석 (기공 속 Li) 은 정합하나 **위치를 직접 재지는 않는다**.
- **`Fig. S10`** (SI p.8 · 크롭 봄): 계면 (위) → 오른쪽 가장자리를 따라 세로 미세균열 (≈ 5.5 μm) → 아래 삼각형 어두운 기공 (≈ 2.8 × 2.4 μm) [판독 · 눈금 1 μm ≈ 90 화소 · ±0.3 μm] → 모형 L 5 μm · R 1.5 μm 의 출처와 정합. 계면 바로 아래 지름 ≈ 1.5 μm 둥근 입자 모양도 보인다 (설명 없음).
- ⚠ 기공 채움 증거 (SIMS · H₂) 는 모두 **0.05 mA cm⁻² (CCD_init 의 1/20)** 에서 얻었다 — 채움 단계는 지지하지만, 3.0 mA cm⁻² 에서 기공 가압 → 파괴가 일어나는 순간은 직접 보여주지 않는다 (§10).

### 5.3 시작 모형 — 기공 채움 + 점소성 압출 (`Fig. 2` · `Fig. S1` · `Fig. S2` · `Fig. S11` · p.289 · SI p.2–4)

**모형 서술 (p.289)**: 기공 = 구형 공동 · 미세균열 = 전극면에 수직인 원통 빈 공간 · 도금 Li 가 먼저 미세균열 입구에 쌓여 균열 · 기공을 차례로 채움 (`Fig. 2a` 네 칸: 빈 기공 → 균열 일부 채움 → 잘린 그림 → 전부 녹색). "Whatever the process of pre-filling, the entire pore-crack assembly fills early on initial plating" — 이후 도금은 기공 · 균열 표면 전체에서 일어나 변형 · 압력이 쌓이고 Li 는 균열을 따라 표면으로 밀려나간다; "Because lithium metal is a viscoplastic solid, its motion along the narrow microcrack is analogous to a non-Newtonian pipe flow" · "At sufficiently high plating rates, the high pressure drop associated with this viscoplastic flow is capable of inducing electrolyte fracture." (p.289)

**`Fig. 2b`** 모식: R · 2a · L · Q_in (기공 → 균열) · Q_out (균열 → 전극) · i_pore (기공 면) · i_surf (전극면) · ΔP = P_pore − P_stack 이 L 위에 걸림. **`Fig. S1`**: Domain 1 (SE · ∇²Φ = 0) · Domain 2 (Li) · 왼쪽 Φ = Φ₁ · 오른쪽 (도금 전극 · 빨강) Φ = 0 · 빨간 선 = Li–SE 계면 · u_in 화살표 · 균열 출구 (파랑) = p_stack · 세로 d · 가로 w.

**`Fig. 2c`** SEM: 나노압입 끝이 미세 외팔보를 누름 · 눈금 10 μm.

**`Fig. 2d`** (log₁₀ ΔP [Pa] vs log₁₀ i [mA cm⁻²] · 가로 −2 ~ 2 · 세로 7.4 ~ 8.4) — 판독 (세로 0.2 = 87 화소 · ±0.01):
| 계열 | log i = −2 | log i = 0 | log i = 2 | 파선 (7.96) 교차 log i |
|---|---|---|---|---|
| 0.3 μm (청록 · 기공 없음, R = a) | ≈ 7.52 | ≈ 7.84 | ≈ 8.14 | ≈ 0.95 |
| 0.5 μm (빨강) | ≈ 7.55 | ≈ 7.87 | ≈ 8.20 | ≈ 0.77 |
| 1.0 μm (파랑) | ≈ 7.585 | ≈ 7.90 | ≈ 8.225 | ≈ 0.55 |
| 1.5 μm (주황) | ≈ 7.605 | ≈ 7.93 | ≈ 8.255 | ≈ 0.40 |
- 네 선 기울기 ≈ 0.16 (약간 위로 휨) ≈ n = 0.1524 [카드 산술] — 멱법칙 크리프의 ΔP ∝ (유량)^n 이 그대로 보인다.
- "The turquoise line in Fig. 2d represents a smooth-tipped microcrack without a larger terminal pore." · "the presence of pores and their increasing size induces a higher extrusion rate of Li at a given applied current density, and hence higher pressure, explaining why subsurface pores are the weaknesses most likely to initiate cracks." (p.289)

**`Fig. 2e`** (log₁₀ i_init vs 기공 반경 0.3–3.0 μm · σc 다섯 값) — 판독 (세로 1 = 72 화소 · ±0.05):
| log₁₀σc (Pa) | R ≈ 0.3 μm (시작) | R = 1.5 μm | R = 3.0 μm |
|---|---|---|---|
| 8.2 (빨강) | ≈ 2.0 (R ≈ 0.47 μm 부터 · 위가 축 밖) | ≈ 1.75 | ≈ 1.72 |
| 8.0 (노랑) | ≈ 1.18 | ≈ 0.70 | ≈ 0.53 |
| 7.8 (초록) | ≈ −0.11 | ≈ −0.65 | ≈ −0.81 |
| 7.6 (파랑) | ≈ −1.46 | ≈ −1.97 | ≈ −2.17 |
| 7.4 (보라) | ≈ −2.80 | ≈ −3.35 | ≈ −3.51 |
- 곡선 간격 ≈ 1.3 자릿수 / Δlog σc 0.2 → **i_init ∝ σc^≈6.5 ≈ σc^(1/n)** [카드 산술 · 1/n = 6.56] — 모형 출력이 Li 크리프 지수로 지배된다.
- 기공 반경 효과: 0.3 → 3.0 μm 에서 ≈ 0.6–0.7 자릿수 감소 후 평탄 [판독].
- 실측 σc (7.96) · R 1.5 μm: log i_init ≈ 0.70 − 6.56 × 0.04 ≈ 0.44 → **≈ 2.5–2.7 mA cm⁻²** [카드 산술] — `Fig. 2d` 주황 교차 (≈ 0.40) 와 일치하지만 **본문 '≈ 1.0 mA cm⁻²' 와 ≈ 0.4 자릿수 다르다** (§14 ⑥). σc 의 −1σ (76.6 MPa) 면 ≈ 0.8 mA cm⁻² 라 1.0 은 σc 오차 안에 있다.
- "Figure 2e shows that decreasing pore size or increasing the local fracture strength increases CCDinit." (p.289)

**`Fig. S2`** (전류밀도 분포 · 인가 1 mA cm⁻² · 열 = 기공 0.3 / 1.5 / 2.1 μm · 행 = 간격 5 / 10 / 40 μm · 색 0 (진파랑) – 1 (회백) – > 2 (진빨강)) — 판독:
- 윗줄 (5 μm): 기공 사이 전극면 쪽 진파랑 (≈ 0) · 기공 윗면에 얇은 빨간 띠 (> 2) · 위쪽 원거리 회색 (≈ 1). → "when pores are close together, i_surf falls to nearly zero and i_pore spreads the current across the hemispherical tips of the pores" (SI p.4).
- 가운데 줄 (10 μm · 모형 값): 기공 위 빨간 모자 두께 ≈ 3–4 μm · 사이 전극면 파랑.
- 아랫줄 (40 μm · 고립): 기공 둘레 진빨강 (> 2) 반경 ≈ 2–3 μm · 빨간 후광 ≈ 8 μm · 먼 전극면 연파랑 (≈ 0.6–0.8) — 고립 기공에서 장 집중이 가장 크다.
- 기하 판독: 가운데 열 기공 지름 ≈ 3.2 μm (반경 ≈ 1.6) · 오른쪽 ≈ 4.1 μm (≈ 2.05) — 캡션 1.5 · 2.1 μm 와 일치 (가로 40 μm = 440 화소 · ±0.2 μm). 왼쪽 열 = 구 없음 (0.3 μm = 균열 끝 반경).
- 장 집중 없고 기공이 멀면 i_pore = i × (균열 입구 면적 / 기공 내면) = i × a²/(4R²) ≈ 0.01 i (R 1.5 · a 0.3) [카드 산술 · 원문 서술 SI p.3–4 의 식화].

**`Fig. S11`** (SI p.8 · 크롭 봄): 500 × 500 × 20 μm³ 부분부피의 기공 수백 개 (색 = 이웃 구분) · 개수 [미확인]. 평균 최근접 거리 10 μm 가 무작위 2D 분포라면 N ≈ 625 개 [카드 산술: ⟨r⟩ = 0.5/√(N/A) · A = 2.5×10⁵ μm² · 가정] — 렌더의 밀도와 같은 크기.

### 5.4 전파 모형 — 쐐기 열림 (`Fig. 3` · `Fig. S3`–`S7` · p.289–290 · SI p.4–6)

**`Fig. 3a`** 모식: 적층압 P_stack · 균열 길이 l_c · 폭 2a · Li 길이 l_d · 셀 전류 i_surf · Q_ext (밑동 쪽 압출) · Q_p · Q_grow (끝 쪽) · d (깊이) · L (전해질 두께 — `Fig. 2b` 의 L 과 다른 뜻). **`Fig. 3b`** (끝 확대): 빨강 = 삼중선 도금 → Li 길이 직접 증가 · 파랑 = 옆면 도금 → Li 크리프 유발 · 'Dry crack' = Li 앞의 빈 틈.
**`Fig. S3`** 기하 (Domain 1 SE · Domain 2 Li · l_d · l_c · 2a · w · d) · **`Fig. S4`** 전기장 (왼쪽 Φ = Φ₁ · 오른쪽 Φ = 0 · 빨강 = Li 면 + 전극) · **`Fig. S5`** Li 크리프 (옆면 u_in(x) · 왼쪽 메니스커스 p_tip · 오른쪽 p_stack) · **`Fig. S6`** SE 응력 (왼쪽 · 오른쪽 가장자리 p_stack · 옆면 p(x) · ∇·σ = 0) · **`Fig. S7`** J-적분 경로 Γ (끝을 감싼 원 · 바깥 법선 n · x = 진행 · y = 열림).
- 우리 해석 (`Fig. S6` 경계): 적층압은 SE 의 **균열과 나란한 면** (왼쪽 · 오른쪽) 에 걸리므로 선형 탄성에서 균열을 닫지 않는다 — 적층압의 효과는 **Li 출구 압력 경계 (`Fig. S5`)** 로 들어가 균열 속 Li 압력을 끌어올리는 것뿐이다. 원문 서술과 같다: "Applied stack pressure enhances Li flow towards the crack tip and inhibits extrusion. Extrusion only occurs when the pressure induced by the plating current—which is generally non-uniform along the length of the dendrite—exceeds the stack pressure." (p.289)

**`Fig. 3c`** (J vs l_d 50–150 μm · 3.0 mA cm⁻² · 파선 J_c) — 판독 (세로 10 N m⁻¹ = 107 화소 · ±0.5 · 가로 ±2 μm):
| 계열 | 50 μm | 100 μm | 125 μm | 파선 교차 | J = 30 도달 |
|---|---|---|---|---|---|
| 7 MPa (주황) | ≈ 0.6 | ≈ 9.1 | ≈ 21 | ≈ 113 μm | ≈ 135 μm |
| 1 MPa (청록) | ≈ 0.4 | ≈ 7.6 | ≈ 17.5 | ≈ 116 μm | ≈ 140 μm |
| 0 MPa (빨강) | ≈ 0.4 | ≈ 7.3 | ≈ 17.1 | ≈ 116 μm | ≈ 140 μm |
- 파선 ≈ 14.8 N m⁻¹ = J_c 14.7 [카드 산술] 과 일치. J ∝ l_d^≈4 (0 MPa, 75–125 μm) [카드 산술].
- "As the Li dendrite grows in the crack, the strain energy release rate (J-integral) rises super-linearly with the Li dendrite length. Increasing area of Li–electrolyte contact within a dendrite increases both the flux of Li into the dendrite and the area of the electrolyte under stress from pressurized crack-filling Li (Fig. 3c)." (p.289)
- ⚠ 적층압 효과는 임계 길이에서 ≈ 3 μm (≈ 3 %) 뿐이다 [판독] — 원문 "When the stack pressure is reduced, dendrites must be longer to propagate the dry crack." (p.290) 의 크기는 작다.

**`Fig. 3d`** (J vs log₁₀ i 0–1.0 · l_d 115 μm) — 판독 (가로 1 = 418 화소):
| 계열 | log i = 0 | log i = 0.5 | log i = 1.0 | 파선 교차 log i |
|---|---|---|---|---|
| 7 MPa | ≈ 11.6 | ≈ 16.2 | ≈ 22.0 | ≈ 0.37 (원문 2.4 mA cm⁻²) |
| 1 MPa | ≈ 9.8 | ≈ 13.9 | ≈ 19.3 | ≈ 0.60 |
| 0 MPa | ≈ 9.4 | ≈ 13.5 | ≈ 18.9 | ≈ 0.62 (원문 4.2 mA cm⁻²) |
- 0 MPa 기울기 d log J / d log i ≈ 0.31 ≈ 2n [카드 산술] — 압력이 실린 균열은 J ∝ p², Li 압력은 p ∝ i^n 이므로 J ∝ i^(2n) (우리 해석 · 판독과 일치). 같은 식으로 i_prop = (J_c/J(1))^(1/2n) = (14.7/9.4)^3.27 ≈ 4.3 mA cm⁻² [카드 산술] → 원문 4.2 와 일치.
- 7 MPa 와 0 MPa 의 J 차 ≈ 2.2 (log i = 0) → ≈ 3.1 (1.0) N m⁻¹ [판독].
- 일관성: 3.0 mA cm⁻² (log 0.477) 에서 7 MPa J ≈ 15.7 > 14.7 (115 μm 에서 전파) · 0 MPa ≈ 13.3 < 14.7 (전파 안 함) → `Fig. 3c` 교차 (≈ 113 · ≈ 116 μm) 와 정합.

**`Fig. 3e`** (임계 Li 길이 vs log₁₀ i_prop · l_c 200 μm · 0 MPa · K_IC 0.25 / 0.50 / 0.75) — 판독은 §3c 표. 범례 단위가 'MPa m^−0.5' 로 인쇄 (§14 ⑤).
- 일관성 검사 [카드 산술]: J_c ∝ K_IC² → K_IC 0.25 / 0.50 / 0.75 의 J_c = 1.9 / 7.7 / 17.4 N m⁻¹. `Fig. 3c` 0 MPa 곡선이 1.9 · 7.7 에 닿는 길이 ≈ 72 · ≈ 101 μm ↔ `Fig. 3e` 의 3.0 mA cm⁻² 에서 주황 ≈ 72.5 · 초록 ≈ 102.5 μm — 두 그림이 서로 맞는다.
- **i_prop ∝ K_IC^(1/n)** [카드 산술 · 우리 해석]: 같은 l_d = 125 μm 에서 초록 (0.50) ≈ −0.76 · 보라 (0.75) ≈ 0.42 → Δ ≈ 1.18 자릿수 ↔ 1.5^6.56 = 14.3 (Δ 1.16) 과 일치. → K_IC ± 0.12 면 i_prop 가 ×0.29 – ×2.9 로 흔들린다.
- "Crack propagation can be inhibited by toughening the electrolyte21,25 (Fig. 3e), because increasing fracture toughness increases the J-integral required for crack extension." (p.290)

### 5.5 언제 단락으로 이어지나 — 적층압 · 사이클 (`Fig. 4` · `Fig. S13`–`S17` · p.290–291)

**`Fig. 4a`** (반주기 순 성장 vs 반주기 용량 0–0.5 mAh cm⁻²) — 판독 (세로 2 μm = 151 화소 · ±0.1):
| 계열 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|
| 7 MPa | ≈ 2.8 | ≈ 4.2 | ≈ 4.9 | ≈ 5.4 | ≈ 5.7 μm |
| 1 MPa | ≈ 0.28 | ≈ 0.42 | ≈ 0.52 | ≈ 0.57 | ≈ 0.61 μm |
| 0 MPa | 0 | 0 | 0 | 0 | 0 |
- 7 MPa 는 오목하게 포화 · 1 MPa 는 ≈ 1/10 · 0 MPa 는 정확히 0. "As stack pressures tend to zero, very little net propagation occurs (Fig. 4a)." (p.291)

**`Fig. 4b`** (순환 중 Li 길이 · 0–8 사이클 · 파선 ≈ 110 μm) — 판독 (세로 50 μm = 123 화소 · ±3 μm):
- 7 MPa: 시작 ≈ 12 → 봉 ≈ 106 (0.5) · 골 ≈ 18 (1) · 봉 ≈ 151 (1.5) · 골 ≈ 23 (2) · 봉 ≈ 193 (2.5) · 골 ≈ 28 (3) · 이후 봉 > 200 (축 밖) · 골 ≈ 33 / 38 / 42 / 46 (4–7) · 끝 ≈ 51 (8). 골 증가 ≈ 4.9 μm/사이클 [카드 산술] — `Fig. 4a` 7 MPa 0.3–0.5 mAh cm⁻² 값 (4.9–5.7 μm) 과 같은 크기 (모의 반주기 용량 [미확인]). 둘째 봉에서 파선을 넘는다 → "soon drives crack propagation".
- 1 MPa: 봉 ≈ 62 → 67 → 72 → 76 → 80 → 85 → 89 → 93 · 골 ≈ 9 → 13 (≈ 0.5 μm/사이클 = `Fig. 4a` 0.6 과 정합) · 8 사이클 안에 파선을 넘지 않음. 봉 증가 (≈ 4.4 μm/사이클) 가 골 증가보다 큰 것은 봉/골 비 ≈ 7 이 거의 일정 — 도금 중 성장이 길이 (옆면 면적) 에 비례하는 꼴 (우리 해석).
- 0 MPa: 봉 ≈ 57 (첫) → ≈ 60 일정 · 골 ≈ 8 일정 = 진동만.
- 저자 해석: "Stack pressure promotes Li flow towards the counter electrode and inhibits extrusion, resulting in greater net growth." (p.290)
- ⚠ 모형은 7 MPa 에서 둘째 사이클에 전파가 시작된다고 보지만 단락까지 사이클 수 (실측 35) 를 예측하지는 않는다 — "the number of cycles to short circuit depends on the capacity per half-cycle and the electrolyte thickness" (p.291).

**`Fig. 4c`** (0.1 MPa · 4.0 mA cm⁻² · 가로 = 누적 용량, 1 사이클 = 1.0 mAh cm⁻² → 170 mAh cm⁻² = 170 사이클 [카드 산술]) — 판독 (세로 10 mV = 57 화소 · 가로 20 = 168 화소 · ±1 mV · ±1):
- 첫 도금 ≈ −44 mV · 0–10 mAh cm⁻² 골 ≈ −29 · 20–100 ≈ −22 · 120–168 ≈ −17 mV (과전압이 서서히 줄어듦) · 탈리 ≈ +1–2 mV · 'Inactive dendrite propagation' 화살표 ≈ 62 → 105 · 단락 ≈ 169.5 → 이후 ≈ 0 mV 로 ≈ 175 까지.
**`Fig. 4d`** (7 MPa) — 판독:
- 첫 ≈ −34 mV · 5–15 ≈ −26 · 25–30 ≈ −32 mV (단락 전 과전압이 오히려 커짐) · '단락' 화살표 ≈ 35.6 · 직후 ≈ −5 mV 의 납작한 사이클 + −16 mV 스파이크 · **≈ 40–43 에서 −25 ~ −30 mV 도금 사이클이 ≈ 3 번 다시 나타남** → ≈ 43 이후 ≈ 0 mV 로 ≈ 50 까지. 원문은 첫 단락 뒤 회복을 언급하지 않는다 (일시 (soft) 단락 가능성 · 우리 해석).
- "A drop in voltage at the end of plating was observed in the first few cycles at both stack pressures, consistent with previous work indicating an increase in contact area as Li penetrates the electrolyte." (p.291)

**`Fig. S13`** (SI p.9 · 쪽 그림으로 봄) — SE 속 잔류 Li (nmol) · §3e 표. 0.1 MPa 1 사이클은 캡션 'undetectable' (막대 ≈ 10 nmol 로 보임 · 검출 한계 미보고). 7 MPa 는 첫 사이클부터 ≈ 965 → 이후 사이클당 ≈ 55–75 nmol 증가 [카드 산술 · 판독]. "Higher pressures and cycle numbers lead to more residual Li in the solid electrolyte after stripping." (p.291) — ⚠ 질량 보존 대조는 §14 ⑨.
**`Fig. S14`** (SI p.10 · 쪽 그림) — 단락까지 사이클 vs 적층압: (0.1 MPa → x ≈ 0 에) 170 · 7 → 35 · 10 → 26 · 28 → 14 · 34 → 11 [인쇄 캡션 · 본문]. 0.1 → 7 MPa 에서 ×1/4.9, 7 → 34 MPa 에서 ×1/3.2 [카드 산술].
**`Fig. S15`** (SI p.10 · 쪽 그림 · ±3 mV · ±0.5 mAh cm⁻²) — (a) 10 MPa: 첫 도금 ≈ −50 mV → 말기 ≈ −20 mV · 단락 ≈ 25.2 · (b) 28 MPa: ≈ −30 → ≈ −25 mV · 단락 ≈ 13.5 · (c) 34 MPa: 첫 ≈ −37 → ≈ −22 mV · 단락 ≈ 10.5 mAh cm⁻² — 캡션의 26th · 14th · 11th 와 정합.
**`Fig. S16`** (SI p.11 · 크롭 없음 · 쪽 그림으로 봄) — 단일 도금 4 mA cm⁻² 단락 용량: 0.1 MPa ≈ 3.55 (캡션 3.6) · 7 ≈ 1.67 (1.7) · 10 ≈ 1.45 (1.4) · 28 ≈ 0.88 (0.9) mAh cm⁻² — 캡션 [인쇄] 이 정본. `Fig. 1` (3.0 mA cm⁻² · 7 MPa) 의 ≈ 1.71 mAh cm⁻² [카드 산술] 와 비슷하나 전류 · 전극이 달라 같은 조건이 아니다.
**`Fig. S17`** (SI p.11 · 쪽 그림 · ±10 mV) — 0 °C · 7 MPa: 도금 ≈ −200 mV (첫) → ≈ −175 ~ −185 mV · 탈리 ≈ +10–15 mV · 단락 ≈ 16.2 mAh cm⁻² → 이후 ≈ −5 ~ 0 mV 로 ≈ 20 까지. 30 °C (`Fig. 4d`) 대비 도금 과전압 ≈ 6 배 [카드 산술 · 판독]. SI 캡션: "this is due to the limited creep of Li at low temperature." — 인과 주장이지만 모형으로 온도 의존을 계산하지는 않았다.
**`Fig. S18`** (SI p.11 · 쪽 그림): FIB-SEM 단면 · 눈금 50 μm · Li 층과 SE 사이 틈이 보이지 않는다 ("good conformal contact").
- 저자 맥락: "Kinzer et al.26 demonstrated critical currents of several hundreds of mA cm−2 when using a molten Li anode owing to the vastly improved viscoplasticity of the metal anode, as well as a lack of applied stack pressure." · "if sufficiently low current densities are used, it is possible to sustain cycling under pressures of several MPa (refs. 4,29)." (p.291)

### 5.6 함의 · 논의 (p.291–293)
- 억제 전략 둘: 시작 억제 = 국부 강도 ↑ · 기공 크기 ↓ · 고립 기공 수 ↓ / 전파 억제 = 거시 K_IC ↑ · Li 음극 압력 ↓ (p.287 · p.291–292).
- "Previous efforts have often sought to increase the critical current by raising the macroscopic fracture toughness of the electrolyte to prevent dendrite initiation. Future strategies should consider local fracture strength." (p.291)
- 압력 원천: "intercalation cathodes may produce substantial internal stresses during charge and discharge at high rates" — 전파 모형은 셀 응력이 만든 기존 균열로 Li 가 들어가는 경우도 설명한다 (p.292).
- 저압의 대가: "Low pressures can result in void formation on stripping4." · "The desirability of low pressures to suppress dendrite propagation may be incompatible with mitigating voiding" (p.292).
- 두께 외삽: 펠릿 ≈ 1 mm vs 실용 수십 μm — "Although smaller features may reduce the J-integral, other factors such as more constrained flow of Li metal within smaller features may increase it. Which wins would depend on the details of the materials and operating conditions." (p.292)
- Li 크기 효과 (ref 30, LLZO): "We have not seen evidence of this in our results" (p.293).
- SEI: Li₆PS₅Cl 는 Li 와 < 250 nm 자기 제한 SEI (ref 31) · 시작 기공은 더 깊다 → SEI 의 주 효과는 "probably confined to the density of microcracks connecting the anode with the subsurface pores" (p.293).
- 통합 관점: 전류가 충분히 낮아 Li 가 임계 길이 전에 균열을 다 채우면 Li-끝 구동 기전 (refs 5, 9) 으로 바뀔 것 → "this study offers a unified view of dendrites in ceramic electrolytes." (p.293)
- 범위 밖: "all cells contained Li metal electrodes in the pristine state. Anodeless conditions and cycling efficiencies would require a separate study." (p.291) · 산화물 SE 는 기계 성질이 달라 상황이 다를 수 있다 (p.289).

### 5.7 Supplementary Video 1 (Sup2 · 안 봄)
- 원문 언급 = `Fig. 1b` 캡션 "See also Supplementary Video 1." (p.288) 한 줄. 영상 길이 · 프레임 · 내용 설명은 본문 · SI 에 없다 [미확인]. 스캔 간격 220 s 의 연속 XCT 를 묶은 영상일 것이라는 것은 우리 추정이다.

---

## 6. 기전 종합 — **측정한 것 · 추론한 것** (★ Q1 · Q5)

| 단계 | 관측 (측정 · 그림) | 저자 해석 · 인과 주장 (원문 표현) | 우리 판정 |
|---|---|---|---|
| ① 기공 채움 | XCT 기존 기공 '커짐' (`Fig. 1c`) · SIMS 기공 속 Li (0.05 mA cm⁻² · 5.0 mAh cm⁻²) · H₂ 지연 (0.05 mA cm⁻² · 2.0 mAh cm⁻²) | "suggesting that they are being filled with Li" · "consistent with Li being primarily deposited in subsurface pores" (p.289) | 채움은 독립 증거 2 종으로 **지지** — 단 낮은 전류에서만. 기공 속 핵생성 경로 (전자 전도 · 균열 따라 흐름) 는 열어 둠 ("Whatever the process of pre-filling") |
| ② 기공 가압 → 균열 | 박리 경로가 20–50 μm 깊이 기공을 잇는다 (`Fig. 1c`) | "Fracture near subsurface pores associated with lithium flow through microcracks thus underpins the initiation process." (p.289) | 기공 **압력은 측정되지 않음** — 모형 추론. 모형 기공 (깊이 5 μm) ≠ XCT 박리 기공 (20–50 μm) · 첫 파괴는 전극 **가장자리** (장 집중 자리) |
| ③ 국부 강도가 시작을 정함 | σc 91.1 MPa (외팔보 3 개) · 파면 매끈 (`Fig. S20`) | "Such local fracture characteristics cannot be quantified accurately by standard mechanical tests" · 입계 파괴는 "indirect evidence and not conclusive" (p.289) | 모형 출력 i_init ∝ σc^6.56 (§5.3) → σc 의 ±16 % 가 CCD_init 를 ×0.3–×2.6 흔든다. '입계' 귀속은 저자도 간접이라 함 |
| ④ 건조 균열 · 쐐기 | 균열이 Li 보다 먼저 상대 전극 도달 (`Fig. 1a` · `Fig. S8`) · 균열 폭 증가 (`Fig. 1b`) · 평면 균열 (`Fig. S12`) | "suggests a wedge-opening propagation mechanism" (p.289) · "Li driving the dry crack from the rear, not the tip" (p.287) | 관측과 **정성적으로 일치** · 균열 속 Li 압력 분포 · J 는 모형값. XCT 에서 Li 와 빈 틈의 구분 기준 (녹색 분할) [미확인] |
| ⑤ 적층압 → 전파 · 단락 앞당김 | 단락 사이클 170 / 35 / 26 / 14 / 11 (0.1–34 MPa · 단조) · 단일 도금 용량 단조 감소 · 잔류 Li 7 MPa ≫ 0.1 MPa | "This demonstrates the detrimental effect of pressurizing Li anodes during charging." (p.292) | 실험 경향은 5 압력에서 일관 (조건당 셀 1 개로 보임 [미확인]). 모형 0 MPa 순성장 0 ↔ 0.1 MPa 실측 단락 (170) · 잔류 Li 증가 — 저압 쪽 실패 경로는 모형 밖 |
| ⑥ 저온 → 조기 단락 | 0 °C 16 (SI) / 17 (본문) 사이클 · 과전압 ≈ 6 배 | "low temperatures increase the resistance of Li to flow and lead to early cell failure" (p.291) | 인과 주장 · 모형은 실온 크리프 매개변수 고정 — 온도 계산 없음 (n = 1 셀) |
| ⑦ 통일 관점 | — | "Therefore, this study offers a unified view of dendrites in ceramic electrolytes." (p.293) | 저전류에서 Li-끝 기전으로 바뀐다는 부분은 **예상 ('will probably switch')** — 검증 없음 |

**한 줄 기전 (우리 정리)**: 두 문턱 모두 'Li 가 좁은 틈을 비집고 흐를 때 생기는 압력' 이 SE 의 강도 (시작: σc) 또는 인성 (전파: K_IC) 을 이기는 문제이고, Li 의 멱법칙 크리프 (n = 0.1524) 때문에 **임계 전류는 (강도 · 인성)^(1/n) = ^6.56 로 변한다** (`Fig. 2e` · `Fig. 3d,e` 판독으로 확인 · §5.3 · §5.4). 적층압은 SE 를 강하게 하지 않고 Li 출구 압력을 올려 '쐐기' 를 더 세게 만든다.

---

## 7. 우리 DFT 대비 ★★ (`../our_dft_baseline.md` · 우리 수치는 싣지 않는다 — 위치만)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| 탄성 E | 28.0 ± 1.8 GPa (나노압입 · 소결 다결정 · 기공률 미보고) [인쇄 `Table S3`] | comp1 E_VRH (DFT relaxed-ion · 완전 결정 VRH) → `our_dft_baseline.md` · `db/properties/elastic.json` | **방법이 다르다** — 소결체의 기공 · 입계 · 압입 크기 효과 vs 0 K 단결정 평균. 차이를 물성 차로 읽지 않는다 |
| ν | 0.37 (Deng et al. 제일원리 소환 · 모형 입력) [인쇄 SI p.6] | 우리 C_ij 에서 ν_VRH 계산 가능 (baseline 표에 아직 없음) | 이 논문 모형의 **유일한 DFT 값** — 우리가 독립 대조할 수 있다 (ν 는 J_c = K²(1−ν²)/E 에 (1−ν²) 로만 들어가 영향은 작다) |
| SE 벽개 · 분리 (2γ · W_sep) | **없음** | 우리 γ 대조는 `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` · db 위치 | **부류 다름** — 이 논문의 파괴 값 (σc · K_IC · J_c) 은 실측 · 유도 부류. 같은 줄 비교 금지 |
| Li \| SE 점착 W_ad · 젖음각 | 원문 W_ad 없음 · θ 'arccos(2/3) = 151°' (모순) + γ_Li 0.45 J m⁻² 만 [인쇄 SI p.5] | `db/properties/adhesion.json` · `kb/projects/wad_*` | 원문 입력에서 Young–Dupré 로 되짚으면 W_ad = γ(1 + cos θ) = 0.75 J m⁻² (θ 48.2°) 또는 0.056 J m⁻² (θ 151°) [카드 산술 · 유도 — 원문 값 아님] — 우리 W_ad 로 θ 를 정하면 p_tip 부호가 정해진다 (§7c) |
| 이온 전도 | κ '0.1 mS/m' (모형 입력 · 결과에서 약분) · 펠릿 측정값 없음 | MLIP-MD Ea · D (baseline) | 비교 대상 아님 |
| 전자 전도 · gap | 측정 없음 — 기공 속 Li 핵생성 원인으로 '어느 정도의 전자 전도' 를 refs 13, 16, 17 로 언급만 (p.289) | PBE gap (baseline · 'wide-gap' 수준만) | 우리 gap 은 PBE 과소 · 무질서 민감 — **'넓은 띠틈 절연체'** 이상 말하지 않는다. 기공 속 핵생성의 전자 공급원은 우리 벌크 계산으로 판정 불가 (입계 · 결함 상태 필요) |
| Li 와의 환원 안정 · SEI | 자기 제한 SEI < 250 nm (ref 31 소환) [인쇄 p.293] | grand-potential 환원 한계 (baseline · 2026-09-22 라벨 정정본) — Li 금속 전위보다 높다 | 방향 일치 (정성) — Li 와 닿으면 분해한다. 두께 · 자기 제한성은 우리 계산 밖 |
| 산화 · ESW | 해당 없음 | — | n/a |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **층 1 (실측 · 이 논문)**: Li₆PS₅Cl 소결체 (400 MPa · 300 °C · 20 min) 의 국부 강도 σc 91.1 ± 14.5 MPa (외팔보 3 개) · K_IC 0.69 ± 0.12 MPa m^½ (압입 LEM) · E 28.0 ± 1.8 GPa — **부류: 실측**.
- **층 2 (유도 · 우리 산술)**: J_c ≈ 14.7 J m⁻² · ℓ_ch ≈ 57 μm — **부류: 실측에서 유도** · DFT 2γ 와 다른 양.
- **층 3 (모형 · 이 논문)**: CCD_init ≈ 1.0 · i_prop 2.4 / 4.2 mA cm⁻² — 입력 (σc · K_IC · Li 크리프) 에 ^6.56 로 민감한 **모형값**.
- **층 4 (우리 DFT)**: 탄성 · γ · W_ad — 완전 결정 · 0 K. 층 1–3 과 **절대값 비교 금지**, 경향 (계 간 · 면 간 · 입계 vs 벌크 비) 으로만 잇는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
1. **ν 대조**: 우리 C_ij → ν_VRH 를 Deng 의 0.37 과 비교 (같은 DFT 부류끼리라 비교 가능).
2. **'국부 입계 강도 < 거시 인성이 시사하는 강도' 의 원자 근거**: 입계 분리 에너지 W_sep(GB) 과 벌크 벽개 2γ 의 **비** — 절대값이 아니라 비로 '입계가 약하다' 를 시험. 우리 해석: K_IC 0.69 와 기공 크기 결함 (a ≈ 1.5 μm) 이면 σ ≈ K/√(πa) ≈ 318 MPa [카드 산술 · Y = 1 가정] 인데 실측 σc 는 91 MPa → 국부 (입계) 가 거시 평균보다 약하다는 저자 해석과 같은 방향.
3. **젖음각 θ 와 p_tip 부호**: 우리 W_ad(Li | Li₆PS₅Cl) + γ_Li (둘 다 DFT 부류) → Young–Dupré θ → p_tip = γ cos θ / a 의 부호. 적층압 0 일 때 p_tip (≈ 0.3–0.4 MPa) 은 Li 압력의 유일한 다른 경계라 `Fig. 4a` 0 MPa '순성장 0' 의 근거와 바로 닿는다.
4. **기공 속 핵생성**: 입계 · 표면의 띠틈 안 상태 (우리 PDOS) 로 '어느 정도의 전자 전도' 가설을 정성 시험 — PBE 한계 명시.

---

## 8. DFT / 계산 방법 ★ (이 논문은 원자 계산이 없다 — 연속체 모형 전부)

- **code / version**: COMSOL (판 [미확인]) [인쇄 SI p.3] · 메시 · 해법 · 수렴 [미확인] · 코드 = 요청 시 (PDF p.9).
- **functional · PAW · k-점 · ecut · supercell · DFT+U · AIMD · MLIP · 무질서 처리**: **n/a** (원자 단위 계산 0). DFT 는 ν 0.37 소환뿐.
- **가정 7 개 (SI p.6)**: 1 정상 상태 · 2 Li 전극 = 완전 도체 · 등전위 · 3 Li–SE 계면 = 등전위면 · 4 SE 전류 정상 → 라플라스 · 5 Li 크리프 = 점성 흐름 · 6 계면 크리프 속도 = 계면 전류에서 계산한 도금/탈리 속도 (S5) · 7 SE = 선형 탄성.

**식 (원문 번호 그대로)**
- (S1) ρ∇·u = 0 (비압축 Li)
- (S2) ρ(u·∇)u = ∇·(−pI + τ)
- (S3) ε̇_p = ½(∇u + ∇uᵀ), τ = 2η ε̇_p
- (S4) η = K (ε̄̇/ε̄̇_ref)^(n−1), ε̄̇ = √(2 ε̇_p : ε̇_p) · n = 0.1524 · ε̄̇_ref = 2.828×10⁻⁷ s⁻¹ · K = 10¹² Pa·s · 수치 하한 10⁻⁸ s⁻¹
- (S5) u_in = κ M_Li E⊥ /(F ρ_Li) — 계면 법선 Li 속도
- SE: ∇²Φ = 0, E = −∇Φ
- (S6) p_tip = γ/r, r = a/cos θ, γ = 0.45 J m⁻², θ = 'arc cos(2/3) = 151°'
- (S6, 번호 중복) SIF = √(JE/(1−ν²)) · E = 28 GPa · ν = 0.37
- (S7) J = ∫_Γ [W(x, y) dy − t·(∂u/∂x) ds] · t = σ·n̂
- (S8) W = ∫₀^ε σ_ij dε_ij
- SE 응력 (Table S2): ∇·σ_SE = 0, σ_SE = −p_SE I + τ_SE, 'Linear elasticity'

**경계 조건**
- 시작 (`Table S1` · `Fig. S1`): Li 오른쪽 (도금 쪽 균열 출구) (−pI + τ)·n̂ = −p_stack n̂ · SE 오른쪽 (도금) Φ = 0 · 왼쪽 (탈리) Φ = Φ₁ = iL/κ · 위아래 ∂Φ = 0 (= 기공 간 거리 d 의 대칭면, 반경 d/2) · Li–SE 계면 Φ = 0, u_in (S5). 판정: 기공 최대 둘레 응력 = 계면 압력 → σc (SI p.3).
- 전파 (`Table S2` · `Fig. S4`–`S6`): Li 오른쪽 p_stack · 왼쪽 (끝) p_tip · SE 오른쪽 Φ = 0 · 왼쪽 Φ = Φ₁ = iL/κ (SI p.4 본문은 좌우를 반대로 씀 — §14 ④) · 그 밖 ∂Φ = 0 · SE 왼 · 오른쪽 σ·n̂ = −p_stack n̂ · 그 밖 자유 · 계면 σ_SE·n̂ = −p_Li + τ_Li·n̂, (σ_SE)_xy = 0. 판정: SIF ≥ K_IC (⇔ J ≥ J_c).

**우리 산술 · 해석 (원문에 없음 — 표지)**
- κ 약분: Φ₁ = iL/κ 와 u_in ∝ κE 의 곱에서 κ 가 사라진다 → 라플라스 + 오믹 경계에서 결과는 κ 와 무관 [우리 해석]. 그러므로 '0.1 mS/m' 의 크기 의문은 결과를 바꾸지 않는다.
- **멱법칙 척도 (우리 해석 · 판독으로 확인)**: 좁은 틈에서 멱법칙 유체의 압력 강하는 유량에 대해 ΔP ∝ Q^n 이고 Q ∝ i 이므로 ΔP ∝ i^n 이다. `Fig. 2d` 기울기 ≈ 0.16 은 n 0.1524 와 맞는다. 그러면 i_init ∝ σc^(1/n) = σc^6.56 이 되고, `Fig. 2e` 곡선 간격 (Δlog σc 0.2 당 ≈ 1.3 자릿수) 과 맞는다. 압력이 실린 균열은 J ∝ p² ∝ i^(2n) 이므로 `Fig. 3d` 의 ≈ 0.31 과 맞고, 따라서 i_prop ∝ J_c^(1/2n) ∝ K_IC^(1/n) 이다 (`Fig. 3e`). 두 문턱 모두 SE 강도 · 인성에 대해 **6.56 제곱** 으로 움직인다.
- **둘레 응력 = 계면 압력 판정 (SI p.3)**: 원문은 "The maximum hoop stress at the pore surface is equivalent to the pressure at the lithium-electrolyte interface before fracture" 라고 쓴다.
  - 우리 해석 (교과서 Lamé 해 · 원문에 없음): 무한 탄성체 속 구형 공동이 내압 p 를 받으면 표면 둘레 응력은 p/2 이다. 원통 구멍이면 p 이다. 원문 판정은 원통 (미세균열) 꼴에 해당한다.
  - 판정이 p/2 = σc 였다면 같은 σc 에서 임계 압력이 2 배가 된다. 그러면 i_init 은 ×2^6.56 ≈ ×94 커진다 [카드 산술]. 균열–기공 이음목의 응력 집중은 SE 응력을 풀지 않았으므로 (시작 모형에서 SE 는 전위만 푼다 · `Table S1`) 반영되지 않았다.
- **판정량이 ΔP 인가 P_pore 인가**: `Fig. 2d` 는 ΔP = P_pore − P_stack 을 σc 파선과 비교한다. SI p.3 은 'pressure at the lithium-electrolyte interface' 라고 쓴다. 적층압이 판정에 더해지는지는 [미확인] 이다 (초록의 '50 MPa 넘으면 낮춘다' 와의 관계는 §10 ⑦).
- **2D 평면 변형**: SIF = √(JE/(1−ν²)) 는 평면 변형 꼴이다. 전파 모형은 2D 이고 균열 깊이 방향은 무한으로 놓았다 [우리 해석]. 실제 균열은 잎 모양 3D 평면 균열이다 (`Fig. S12`).
- **준정적 계산**: 정해진 l_d 마다 정상 상태를 푼 것으로 보인다 [우리 해석]. `Fig. 4b` 순환 모의의 시간 적분 · 반주기 용량 · 탈리 전류는 [미확인] 이다. J 경로 독립성 · 메시 수렴 보고는 없다 [미확인].
- **Φ₁ = iL/κ 의 L**: 시작 모형에서 L 은 미세균열 길이 5 μm 이고, 전극 간 거리는 w = 1 mm 이다. 기호가 어긋난다 (§14 ⑦).

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1a | 3.0 mA cm⁻² · 7 MPa 도금 전압–시간. XCT 스캔 끝 시각 (i)–(ix) 가 점으로 찍혀 있다. ≈ 2,050 s 에 2.62 V → 0 V 로 단락 [판독] · 크롭 봄 | 단락 용량 ≈ 1.7 mAh cm⁻² [카드 산술] — 같은 조건 (`Fig. S16` 7 MPa · 4 mA cm⁻² 의 1.7) 과 겹치지만 전류가 다르다 |
| 1b | 가상 단면 (i)–(ix). (iii) 에서 가장자리가 박리되고, 횡균열이 전파한 뒤 단락에 이른다. 균열 폭은 ≈ 2 → ≈ 15–20 μm [판독] · 크롭 봄 | '균열이 Li 보다 먼저' 의 1 차 증거 · 균열 속도 ≈ 1–2 μm s⁻¹ [카드 산술] |
| 1c | 도금 전극 근처 확대. 노랑 = 박리 기공 · 빨강 = 횡균열 기공 · 조각 ≈ 100 × 40 μm [판독] · 크롭 봄 | 시작 자리 = 20–50 μm 깊이 기존 기공 (모형 5 μm 와 다름 · §10) |
| 1d | FIB-SEM + ⁷Li⁺ SIMS 겹침. 기공 속 Li 신호 (0–485,010 AU) · 크롭 봄 | 기공 채움의 직접 증거 (0.05 mA cm⁻² · 5.0 mAh cm⁻²) |
| 1e | LiOH 식각 중 H₂. ≈ 20.7 min 지연 · 최대 ≈ 40.8 ×10⁻¹⁰ molar @ ≈ 23.0 min [판독] · 크롭 봄 | 표면 아래 Li 의 간접 증거 · `Fig. S9b(ii)` 와 같은 곡선 |
| 2a,b | 시작 모식. 기공 + 미세균열이 Li 로 차고, ΔP = P_pore − P_stack 이 걸린다 · i_pore · i_surf · Q_in · Q_out · 크롭 봄 | 우리 DEM · FE 로 옮길 때의 기하 정의 (R · a · L) |
| 2c | 미세 외팔보 + 나노압입 SEM (눈금 10 μm) · 크롭 봄 | σc 실측 방식의 그림 근거 |
| 2d | log ΔP vs log i, 기공 0.3–1.5 μm. 파선 σc 7.96 과 교차 log i ≈ 0.40–0.95 [판독] · 크롭 봄 | 기울기 ≈ n → ΔP ∝ i^n 확인 · 본문 CCD_init 1.0 과 어긋남 (§14 ⑥) |
| 2e | log i_init vs 기공 반경, σc 7.4–8.2. 간격 ≈ 1.3 자릿수 / 0.2 [판독] · 크롭 봄 | i_init ∝ σc^6.56 — 강도 계산이 전류 문턱으로 번지는 '증폭기' |
| 3a,b | 전파 모식. l_c · l_d · 2a · Q_ext · Q_grow · 빨강 = 삼중선 도금 · 파랑 = 옆면 도금 → 크리프 · 크롭 봄 | '뒤에서 미는' 쐐기 기전의 정의 |
| 3c | J vs l_d (3.0 mA cm⁻²). 파선 J_c 와 교차 7 MPa ≈ 113 · 0/1 MPa ≈ 116 μm [판독] · 크롭 봄 | J_c ≈ 14.7 J m⁻² [카드 산술] 와 파선 일치 · J ∝ l_d^≈4 |
| 3d | J vs log i (l_d 115 μm). 교차 7 MPa ≈ 0.37 · 0 MPa ≈ 0.62 [판독] = 2.4 / 4.2 mA cm⁻² [인쇄] · 크롭 봄 | J ∝ i^(2n) · 적층압 효과의 정량 |
| 3e | 임계 Li 길이 vs log i_prop, K_IC 0.25–0.75 (l_c 200 μm · 0 MPa) [판독 §3c] · 크롭 봄 | i_prop ∝ K_IC^6.56 · 범례 단위 표기 오류 (§14 ⑤) |
| 4a | 반주기 순 Li 성장 vs 반주기 용량. 7 MPa ≈ 5.7 · 1 MPa ≈ 0.6 · 0 MPa 0 μm @ 0.5 mAh cm⁻² [판독] · 크롭 봄 | 적층압 → 사이클당 래칫 (ratchet) |
| 4b | 순환 중 Li 길이. 7 MPa 는 둘째 봉 ≈ 151 μm 로 파선 ≈ 110 을 넘는다 · 0 MPa 는 진동만 [판독] · 크롭 봄 | 모의 조건 [미확인] — 사이클 수 예측은 아님 |
| 4c,d | 3 전극 순환 4.0 / 0.05 mA cm⁻² · 0.5 mAh cm⁻². 0.1 MPa → 170 · 7 MPa → 35 사이클 [인쇄] · 크롭 봄 | 적층압의 해로움 실측 · 7 MPa 단락 뒤 재회복 사이클 ≈ 40–43 [판독] (본문 언급 없음) |
| S1 | 시작 모형 영역 · 경계 (Domain 1 SE · Domain 2 Li · Φ₁ · Φ = 0 · p_stack · d · w) · 크롭 봄 | FE 재현 시 경계 조건 원본 |
| S2 | 전류 분포 3 × 3 (기공 0.3 / 1.5 / 2.1 μm × 간격 5 / 10 / 40 μm · 1 mA cm⁻²) · 크롭 봄 | 기공 간격이 장 집중을 줄인다 — 이웃 기공 효과 |
| S3–S7 | 전파 모형: 기하 (S3) · 전기장 (S4) · Li 크리프 경계 (S5) · SE 응력 경계 (S6) · J 경로 Γ (S7) · 크롭 봄 | 적층압이 균열면이 아니라 Li 출구 경계로 들어감 (S6 해석 §5.4) |
| S8 | 다른 셀의 XCT. 녹색 Li 가 균열 속에서 상대 전극까지 가고, (iii) ≈ 6,320 s 에 단락 [판독] · 크롭 봄 | '단락 = Li 가 상대 전극에 닿는 순간' · 셀 조건 [미확인] |
| S9 | H₂ 질량분석 모식 + 초기 (0) vs 충전 (지연 봉우리) · 크롭 봄 | 'Charge for 20 h' vs 2.0 mAh cm⁻² @ 0.05 = 40 h (§14 ③) |
| S10 | FIB-SEM: 계면 → 미세균열 (≈ 5.5 μm) → 삼각 기공 (≈ 2.8 × 2.4 μm) [판독] · 크롭 봄 | 모형 L 5 μm · R 1.5 μm 의 출처 |
| S11 | XCT 기공 3D (500 × 500 × 20 μm³ · > 3.25 μm 기공) · 크롭 봄 | 기공 간 거리 10 μm 의 출처 · 기공 수 [미확인] |
| S12 | `Fig. 1b (vii)` 의 3D 렌더. 상자 877.5 × 617.5 × 1028.625 μm · 잎 모양 평면 균열 · 쪽 그림으로 봄 (크롭 아님) | 2D 평면 모형 가정의 근거 · 3D 와의 차이 |
| S13 | 탈리 뒤 SE 속 잔류 Li (nmol) 1 · 3 · 5 사이클, 0.1 vs 7 MPa · 쪽 그림으로 봄 | 질량 보존 의문 (§14 ⑨) |
| S14 | 단락까지 사이클 vs 적층압 (0.1 · 7 · 10 · 28 · 34 MPa → 170 · 35 · 26 · 14 · 11) · 쪽 그림으로 봄 | 압력–수명 곡선 (조건당 셀 1 개로 보임) |
| S15 | 10 · 28 · 34 MPa 전압 프로필 · 쪽 그림으로 봄 | 단락 ≈ 25.2 · 13.5 · 10.5 mAh cm⁻² [판독] 이 캡션과 정합 |
| S16 | 단일 도금 단락 용량 vs 적층압 (3.6 · 1.7 · 1.4 · 0.9 mAh cm⁻²) · **크롭 없음 (추출기 '거의 백지' 오탐)** · 쪽 그림으로 봄 | 메인 세션 손 크롭 필요 · 값은 캡션 [인쇄] |
| S17 | 0 °C · 7 MPa 순환. 도금 ≈ −190 mV · 단락 ≈ 16.2 mAh cm⁻² [판독] · 쪽 그림으로 봄 | 저온 조기 실패 · 3 전극 30 °C 의 유일한 출처 |
| S18 | Li \| SE FIB-SEM 단면 (눈금 50 μm) · 틈 없음 · 쪽 그림으로 봄 | '좋은 접촉' 주장의 근거 (형성 압력 [미확인]) |
| S19 | PFIB 외팔보 (a) 정면 · (b) 옆면 '+' 기준점 (눈금 20 μm) · 쪽 그림으로 봄 | 외팔보 형상 — 치수 숫자 없음 |
| S20 | 외팔보 파면 2 개 (눈금 5 μm) · 매끈 → 입계 파괴 '간접 증거' · 쪽 그림으로 봄 | 파면 폭 ≈ 20–25 μm [판독 · ±30 %] |
| S21 | Li₆PS₅Cl 압흔 3D 높이 지도 (색 +4 ~ −4 μm) · 쪽 그림으로 봄 | pile-up 최소 확인 |
| Table S1 | 시작 모형 지배식 · 경계 (S1–S5) · PDF 글로 읽음 | §8 |
| Table S2 | 전파 모형 지배식 · 경계 (S1–S5 + p_tip + 선형 탄성 + 계면 힘) · PDF 글로 읽음 | §8 |
| Table S3 | 실측 E 28.0 ± 1.8 GPa · H 921 ± 196 MPa · K_IC 0.69 ± 0.12 MPa m^½ · σc 91.1 ± 14.5 MPa · PDF 글로 읽음 | §3a — 이 논문의 핵심 표 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **본문 CCD_init ≈ 1.0 mA cm⁻² 와 그림이 맞지 않는다 (§14 ⑥).**
   - `Fig. 2d` 1.5 μm 교차 (≈ 2.5 mA cm⁻²) 와 `Fig. 2e` σc 7.96 보간 (≈ 2.5–2.7) 은 0.4 자릿수 높다.
   - 1.0 이 나오려면 σc ≈ 79 MPa 여야 한다 [카드 산술: Δlog i 0.44 / 6.75 자릿수당 → log σc ≈ 7.90]. 이는 σc 의 −1σ 안이다.
   - 본문은 이 차이를 설명하지 않는다. 기공 개체 밀도 · 장 집중 보정이 `Fig. 2` 곡선과 다른 입력으로 들어갔을 가능성이 있으나 [미확인] 이다.
2. **σc 는 외팔보 3 개, i_init 은 σc^6.56 에 비례한다.**
   - σc ±16 % 만으로 CCD_init 가 0.32–2.6 mA cm⁻² 로 흔들린다 [카드 산술]. '실험값 0.5–3.0 과 맞는다' 는 이 폭 안에서는 거의 자동이다.
   - '입계 강도' 라는 귀속도 저자가 스스로 "indirect evidence and not conclusive" 라 했다 (p.289).
   - 외팔보 파면 폭은 ≈ 20–25 μm [판독] 로 분말 D50 ≈ 10 μm 와 같은 크기다. 외팔보 하나가 입계 몇 개를 포함하는지 [미확인] 이다.
3. **모형 기공 ≠ 관측 기공 ≠ 관측 시작 자리.**
   - 모형 기공은 깊이 5 μm · R 1.5 μm 다 (`Fig. S10` 한 장).
   - XCT 에서 박리에 관여한 기공은 20–50 μm 깊이이고, 화소 1.625 μm 라 μm 급 기공은 겨우 보인다.
   - 첫 파괴는 Li 전극 **가장자리** 에서 났다 (`Fig. 1b (iii)`). 가장자리 장 집중은 주기 경계 1 단위 모형 (`Fig. S1`) 에 없다.
4. **기공 채움 증거는 낮은 전류에서만 나왔다.** SIMS (0.05 mA cm⁻² · 5.0 mAh cm⁻²) 와 H₂ (0.05 · 2.0) 는 CCD_init 의 1/20 전류다. 3.0 mA cm⁻² 에서 기공 가압 → 파괴 순간은 직접 보이지 않는다. 기공 압력도 측정되지 않았다.
5. **둘레 응력 판정 (SI p.3) 의 기하 근사 (§8).** 구형 공동이면 둘레 응력 = p/2 라 CCD 가 ×94 달라질 수 있다 (우리 해석). 균열–기공 이음목 응력 집중은 계산하지 않았다.
6. **Li 크리프 매개변수는 벌크 · 실온 값 (Masias) 이다.** 지름 0.6 μm 미세균열 속 Li 의 크기 효과 (ref 30) 는 "We have not seen evidence of this" 로 넘겼다 (p.293). 크리프 n 이 그대로 1/n 지수가 되므로 영향이 크다.
7. **초록의 '수 MPa 는 시작에 무관 · 50 MPa 넘으면 낮춘다' 에 그림 · 수치가 없다.**
   - 판정량이 P_pore = ΔP + P_stack 이라고 가정하면 7 MPa 에서 여유가 91.1 → 84.1 MPa 로 준다. 이때 CCD_init 은 ×0.59 [카드 산술: 10^(−6.56 × 0.035)] 로, σc 오차 안이긴 하지만 '무관' 은 아니다.
   - 같은 가정에서 50 MPa 이면 ×0.005 다 [카드 산술].
   - 판정량이 ΔP 면 적층압은 시작에 전혀 들어가지 않는다. 어느 쪽인지 원문이 밝히지 않는다.
8. **저압 쪽 실패 경로는 모형 밖이다.**
   - 모형 0 MPa 는 순성장 0 이다 (`Fig. 4a`). 그런데 0.1 MPa 셀도 170 사이클에 단락됐고, 잔류 Li 가 1 → 5 사이클에 0 → ≈ 295 nmol 로 늘었다 (`Fig. S13`).
   - 결국 단락을 만든 기전 (p_tip · 끝 기전 전환 · 다른 균열) 은 다뤄지지 않았다.
9. **탈리 전류 0.05 mA cm⁻² (도금의 1/80) 라는 비대칭 프로토콜.**
   - 사이클당 ≈ 10 h, 170 사이클 ≈ 72 일이다 [카드 산술]. 보이드를 인위적으로 막은 조건이다.
   - 저자도 "The desirability of low pressures … may be incompatible with mitigating voiding" (p.292) 라고 인정한다.
   - '저압이 수명 5 배' 는 대칭 · 실용 전류에서 검증되지 않았다.
10. **조건당 셀 1 개로 보인다** (그림마다 곡선 · 점 1 개 · 반복 수 [미확인]). 단락 사이클 170 vs 35 의 분산이 없다.
11. **실험 전류 4.0 mA cm⁻² 는 모형 i_prop 두 값 사이에 놓인다** (7 MPa 2.4 < 4.0 < 0 MPa 4.2 · l_d 115 μm). 모형과 실험이 같은 방향으로 맞아떨어지는 창 (window) 이다. 의도적 선택인지는 원문에 없다. 다른 전류에서 압력 효과가 같은 크기로 나오는지는 [미확인] 이다.
12. **XCT 셀의 큰 분극 (0.25 → 2.62 V · 겉보기 ≈ 870 Ω cm²) 을 다루지 않는다.** 상대 전극도 3.0 mA cm⁻² 로 탈리되므로 상대 전극 쪽 보이드가 섞였을 수 있다 (우리 해석). 펠릿 이온 전도도는 보고되지 않았다.
13. **시편 기술이 빈약하다.** 상대 밀도 · 기공률 · 결정립 크기 · 외팔보 치수 · 압흔 하중 · LEM α 가 모두 없다. 'K_IC 0.69' 를 다른 소결 Li₆PS₅Cl 에 옮기기 어렵다.
14. **두께 외삽.** ≈ 1 mm 펠릿을 실용 수십 μm 로 외삽하는 것은 저자도 "Which wins would depend on the details" (p.292) 라고 열어 두었다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문**
- **XCT**: 연속 단층 (스캔 간격 220 s) 을 재구성했다 (소프트웨어 [미확인]). `Fig. S11` 기공 분할은 Avizo Fire · 대화형 문턱값 · 2×2×2 복셀 초과 기공으로 했다. 기공 좌표로 X–Y 면 최근접 거리를 구해 평균 = 모형 d 10 μm 로 썼다. `Fig. S8` 녹색 Li 표시 · `Fig. S12` 3D 렌더의 분할 방법은 [미확인] 이다.
- **SIMS**: ⁷Li⁺ 강도 지도를 SEM 단면 위에 겹쳤다 (AU).
- **질량분석**: H₂ 를 '총 기체 흐름의 %' 로 정량했다고 하는데, 그림 축은 '10⁻¹⁰ molar' 다. 두 단위의 환산은 [미확인] 이다.
- **나노압입**: Oliver–Pharr (E · H) · LEM 식 (1) (K_IC · 압흔 평균) · 외팔보 보 이론 σc = P_f L_C y / I (오각형 단면 = ref 37).
- **연속체**: COMSOL · 라플라스 → 계면 법선 전기장 → u_in → 멱법칙 크리프 Li 유동 → (전파) SE 선형 탄성 → J 경로 적분 (S7) → SIF.

**우리 판독 (크롭 화소 좌표 · 저장 안 함)**
- 눈금 환산 (크롭 화소):
  - `Fig. 1a` 500 s = 142 · 0.5 V = 31.5 · `Fig. 1b` 1.92 μm 화소⁻¹ · `Fig. 1c` 50 μm = 74 · `Fig. 1e` 5 min = 93
  - `Fig. 2d` 가로 1 자릿수 = 142 · 세로 0.2 = 87 · `Fig. 2e` 세로 1 = 72
  - `Fig. 3c` 4.19 화소 μm⁻¹ · 10 N m⁻¹ = 107 · `Fig. 3d` 가로 1 = 418 · `Fig. 3e` 3.2 화소 μm⁻¹
  - `Fig. 4a` 2 μm = 151 · `Fig. 4b` 50 μm = 123 · `Fig. 4c,d` 10 mV = 57 · 20 mAh cm⁻² = 168
  - `Fig. S2` 40 μm = 440 · `Fig. S8b` 1000 s = 95 · `Fig. S10` 1 μm ≈ 90
- `Fig. S12`–`S21` 은 SI 쪽 그림 (낮은 해상도) 으로 읽었다. 판독 오차를 2–3 배 크게 잡았다 (예: `Fig. S13` ±20 nmol · `Fig. S17` ±10 mV).
- 판독값은 인쇄값이 있으면 버리고 인쇄값만 쓴다 (예: 단락 사이클 · `Fig. S16` 용량).

---

## 12. 적용 인사이트 ★

- ① **강도 · 인성 계산 → 전류 문턱의 '6.56 제곱 증폭기'.**
  - 이 모형 틀에서 SE 의 국부 강도나 K_IC 가 10 % 오르면 시작 · 전파 전류 문턱이 ×1.87 (1.1^6.56) 오른다 [카드 산술].
  - 그래서 우리 원자 계산은 절대값이 아니라 **조성 · 계면 간 상대 비** (예: Cl-rich 대 comp1 · 입계 대 벌크) 로만 이 틀에 넣어야 의미가 있다. 상대 비가 정확하면 증폭된 경향도 정확하다.
- ② **국부 (σc) 와 거시 (K_IC) 를 동시에 맞춰야 한다 (DEM).**
  - ℓ_ch = (K_IC/σc)² ≈ 57 μm 는 분말 D50 10 μm 의 ≈ 6 배다 [카드 산술].
  - bonded-particle 결합 강도를 σc 하나로만 맞추면 K_IC 가 따로 논다. 두 값을 동시 표적으로 둔다 (부류 = 실측 · 소결 400 MPa / 300 °C).
- ③ **'입계가 약하다' 를 원자 단위로 시험할 수 있다.** K_IC 0.69 와 1.5 μm 결함이면 σ ≈ 318 MPa [카드 산술 · Y = 1] 인데 실측 σc 는 91 MPa 다. 입계 W_sep 대 벌크 2γ 의 비가 이 간극을 설명하는지 볼 수 있다 (§7c ② · 비로만).
- ④ **젖음 → 끝 압력.** p_tip = γ cos θ / a 는 적층압 0 에서 Li 압력의 유일한 다른 경계다. 원문 θ 가 모순이므로 (§14 ①) 우리 W_ad · γ_Li 로 θ 를 정하면 이 모형의 저압 극한을 우리가 결정할 수 있다 (§7c ③).
- ⑤ **적층압은 '많을수록 좋다' 가 아니다.**
  - 접촉 (보이드) 과 전파 (쐐기) 사이의 트레이드오프다. 원문 근거는 p.292 와 Methods ("Poor Li–solid electrolyte contact can lead to increased critical current densities with increasing pressure").
  - 저압 운용 트랙 (우주배터리 등) 에서 이 논문은 '전파 억제' 쪽 근거다. 다만 비대칭 탈리 (0.05 mA cm⁻²) 조건이라는 단서를 반드시 붙인다.
- ⑥ **기존 균열은 어디서 왔든 Li 가 들어가면 전파한다** (p.292). 열 사이클 · 양극 팽창 균열도 같은 전파 기준 (J vs J_c) 에 들어간다 — 우리 해석이며, 원문은 열 사이클을 다루지 않았다.

---

## 13. 인용 가능 문장 (원문 그대로 · 쪽)

**13a. 원문 인용 (영문 그대로 — PDF 글 층의 'fi' 합자 깨짐 'flament' · 'fve' 는 쪽 그림으로 확인해 바로잡았다)**
1. "Here we show that initiation and propagation are separate processes." (p.287)
2. "Initiation arises from Li deposition into subsurface pores, by means of microcracks that connect the pores to the surface." (p.287)
3. "Once filled, further charging builds pressure in the pores owing to the slow extrusion of Li (viscoplastic flow) back to the surface, leading to cracking." (p.287)
4. "By contrast, dendrite propagation occurs by wedge opening, with Li driving the dry crack from the rear, not the tip." (p.287)
5. "Whereas initiation is determined by the local (microscopic) fracture strength at the grain boundaries, the pore size, pore population density and current density, propagation depends on the (macroscopic) fracture toughness of the ceramic, the length of the Li dendrite (filament) that partially occupies the dry crack, current density, stack pressure and the charge capacity accessed during each cycle." (p.287)
6. "Lower stack pressures suppress propagation, markedly extending the number of cycles before short circuit in cells in which dendrites have initiated." (p.287)
7. "Stack pressures of a few MPa do not affect the critical initiation current, but values above 50 MPa, typical in the literature10–12, lower it." (p.287)
8. "The electric field and current density enhancement previously suggested to occur in subsurface pores13 is reduced when pores are close together, which also affects critical current predictions." (p.287)
9. "Although Li filaments elongate within a dry crack during plating and shrink during stripping, stack pressure induces net filament elongation on each cycle." (p.287)
10. "Lithium plating first creates a spallation at the edge of the metal electrode, followed by the formation of a transverse crack that propagates across the electrolyte to the other electrode (Fig. 1b)." (p.287–288)
11. "Such local fracture characteristics cannot be quantified accurately by standard mechanical tests, which sample macroscopic properties averaged across several grains21." (p.289)
12. "The smoothness of the microcantilever fracture surfaces suggests intergranular fracture (see Supplementary Fig. 20), although this is indirect evidence and not conclusive." (p.289)
13. "The situation may be different for oxide solid electrolytes, which have different mechanical properties." (p.289)
14. "…the model predicts that CCDinit is approximately 1.0 mA cm−2, in line with typical experimental values4,23." (p.289)
15. "The observations of dry cracks that lengthen and widen on plating, in which Li fills the base but is absent from the tip, suggests a wedge-opening propagation mechanism." (p.289)
16. "Applied stack pressure enhances Li flow towards the crack tip and inhibits extrusion." (p.289)
17. "…the Li only needs to fill half the crack length (approximately 115 µm) before the dry crack lengthens, consistent with the wedge-opening propagation seen in Fig. 1 and our previous work3." (p.290)
18. "For a dendrite length of 115 µm and stack pressure of 7 MPa, crack propagation occurs at 2.4 mA cm−2, whereas removal of the stack pressure increases this substantially, to 4.2 mA cm−2 (Fig. 3d)." (p.290)
19. "Stack pressure has a great influence on how lithium deposition drives the growth of dry cracks." (p.290)
20. "The cell under ambient pressure achieved a fivefold increase in the number of cycles, corresponding to 170 cycles (Fig. 4c), compared with the cell under 7 MPa stack pressure, which short-circuited during the 35th cycle." (p.291)
21. "Similarly, low temperatures increase the resistance of Li to flow and lead to early cell failure…" (p.291)
22. "To focus on the fundamental understanding of dendrites, all cells contained Li metal electrodes in the pristine state. Anodeless conditions and cycling efficiencies would require a separate study." (p.291)
23. "Previous efforts have often sought to increase the critical current by raising the macroscopic fracture toughness of the electrolyte to prevent dendrite initiation. Future strategies should consider local fracture strength." (p.291)
24. "Even if dendritic crack initiation cannot be avoided, it is possible to prevent short circuit for many cycles, by suppressing crack propagation or by limiting the net growth of Li dendrites inside existing dry cracks." (p.292)
25. "The desirability of low pressures to suppress dendrite propagation may be incompatible with mitigating voiding, although of course practical cells will have to operate at low stack pressures in any case." (p.292)
26. "Although the electrolytes used in this study are approximately 1 mm, we anticipate that similar basic processes will occur in thinner electrolytes, even though the dimensions of the features involved (cracks, pores, grain size) will be smaller." (p.292)
27. "The pores in which dendrites initiate are deeper within the solid electrolyte (pores very near the surface would not build sufficient pressure to initiate dendrites)." (p.293)
28. "Therefore, the main effect of a solid electrolyte interphase is probably confined to the density of microcracks connecting the anode with the subsurface pores." (p.293)
29. "Poor Li–solid electrolyte contact can lead to increased critical current densities with increasing pressure because the contact improves with pressure." (Methods · PDF p.8)
30. "Pores closer to the surface are unlikely to build sufficient pressure as the channel length is short and those deeper into the SE will take longer to fill." (SI p.2)
31. "We do not confine our views of these cracks to be of a specific type, e.g., Griffith flaws." (SI p.2)
32. "…as the pore is the largest microstructural defect in the system considered, this pressure is equivalent to the fracture strength of a Li6PS5Cl grain boundary as determined by microcantilever bending…" (SI p.3)
33. "It is observed that the transverse crack propagates before the complete filling of lithium, hence a partially filled crack is considered." (SI p.4)
34. "Failure occurs on the 16th cycle, which is earlier than in Figure 4d (35 cycles), which was cycled at 30°C, this is due to the limited creep of Li at low temperature." (SI p.11 · `Fig. S17` 캡션)

**13b. 우리 영문 초안 (랩 표기 · 부류 표지 포함)**
- "Ning et al. (Nature 2023) separated Li dendrite failure in sintered Li₆PS₅Cl into pore-pressurization *initiation* (governed by a microcantilever local strength of 91.1 ± 14.5 MPa, n = 3) and wedge-opening *propagation* (governed by an indentation K_IC of 0.69 ± 0.12 MPa m^½); both values are experimental and are not directly comparable with DFT cleavage or separation energies."
- "In their model the critical currents scale with the strength or toughness raised to 1/n ≈ 6.6 (n = 0.1524, Li power-law creep; our reading of their Fig. 2e and 3e), so small differences in local strength translate into large differences in critical current."
- "At 4.0 mA cm⁻² plating / 0.05 mA cm⁻² stripping (0.5 mAh cm⁻², 30 °C), a three-electrode Li|Li₆PS₅Cl cell short-circuited after 35 cycles at 7 MPa versus 170 cycles at 0.1 MPa (single cells per condition)."

---

## 14. 주의 / 한계 (인용 규율)

**인용 규율**
- σc 91.1 MPa 는 **외팔보 3 개** 평균이다. '입계 강도' 라고 쓸 때는 저자의 '간접 증거' 단서를 같이 붙인다.
- E 28.0 GPa 는 **나노압입 (소결 다결정 · 기공률 미보고)** 값이다. DFT E_VRH 와 절대 비교하지 않는다.
- CCD_init ≈ 1.0 · i_prop 2.4 / 4.2 mA cm⁻² 는 **모형값** 이다. 실험값처럼 쓰지 않는다.
- '5 배 (fivefold)' = 170 / 35 = 4.86 이다 [카드 산술]. 비대칭 탈리 (0.05 mA cm⁻²) · ≈ 1 mm 펠릿 · Li 금속 초기 전극 · 30 °C · 조건당 셀 1 개라는 조건을 반드시 같이 적는다.
- 3 전극 순환 온도 30 °C 는 SI `Fig. S17` 캡션에만 있다. 본문에는 온도가 없다.
- J_c ≈ 14.7 J m⁻² · ℓ_ch ≈ 57 μm 는 **우리 산술** (실측 유도 부류) 이다. 논문 값으로 인용하지 않는다.
- PDF 글 층 깨짐을 쪽 그림으로 확인했다:
  - 'flament' · 'fve' → filament · five ('fi' 합자)
  - SI 'K = 1012 Pa·s' → 10¹² · '2.82810-7' → 2.828×10⁻⁷
  - `Fig. S12` '1028 6. 25 μm' → 1028.625 μm

**원문 내부 불일치 (확인한 산술과 함께)**
- ① **젖음각**: SI p.5 "θ = arc cos(2/3) = 151°" — arccos(2/3) = 48.19° 이고 cos 151° = −0.875 다. 어느 쪽이 계산에 쓰였는지에 따라 p_tip = γ cos θ / a 가 +0.30 MPa 또는 −0.39 MPa (a = 1 μm) 로 **부호까지 바뀐다** [카드 산술].
- ② **0 °C 실패 사이클**: 본문 p.291 "failing after only 17 cycles" ↔ SI `Fig. S17` 캡션 "Failure occurs on the 16th cycle". 쪽 그림 판독 단락 ≈ 16.2 mAh cm⁻² 는 1 사이클 = 1.0 mAh cm⁻² 로 세면 17 번째 사이클 안이다 (판독 ±0.5). 같은 방식으로 `Fig. 4d` 단락 ≈ 35.6 [판독] 은 36 번째 사이클 경계 근처라, 판독 오차 안에서 본문 '35th' 와 맞는다.
- ③ **질량분석 시편 충전 시간**: Methods · `Fig. S9` 캡션은 0.05 mA cm⁻² · 2.0 mAh cm⁻² 이므로 40 h 다 [카드 산술]. 그런데 `Fig. S9a` 모식도는 'Charge for 20 h' (= 1.0 mAh cm⁻²) 다.
- ④ **전파 모형 전위 경계 좌우**: SI p.4 본문 "Φ = 0 holds at the left (plating) electrode and Φ = Φ1 = iL/κ at the right" ↔ `Fig. S4` (왼쪽 Φ = Φ₁ · 오른쪽 Φ = 0) · `Table S2` ("Φ = 0 at the right (plating) boundary"). 본문 문장이 반대로 쓰였다.
- ⑤ **K_IC 단위**: `Fig. 3e` 범례 'MPa m^−0.5' ↔ `Table S3` · SI p.6 'MPa m^1/2'. 지수 부호가 다르다. 범례 표기 오류로 보이나 원문이 정정하지 않았다.
- ⑥ **CCD_init**: 본문 "approximately 1.0 mA cm−2" (p.289 · p.291) ↔ `Fig. 2d` 1.5 μm 곡선과 σc 파선 교차 log i ≈ 0.40 (≈ 2.5 mA cm⁻²) · `Fig. 2e` σc 7.96 · R 1.5 μm 보간 ≈ 2.5–2.7 mA cm⁻² [판독 · 카드 산술]. 0.4 자릿수 차이이고 설명이 없다 (§10 ①).
- ⑦ **Φ₁ = iL/κ 의 L**: 시작 모형 (SI p.2 · `Table S1`) 에서 L = 미세균열 길이 5 μm 이고, 전극 간 거리는 w = 1 mm 다. 균일장이라면 Φ₁ = iw/κ 여야 한다. 그대로 L 을 썼다면 먼 곳 전류가 i × L/w = i/200 이 된다 [카드 산술]. 전파 모형에서 L 은 `Fig. 3a` 의 전해질 두께 뜻이라 같은 기호가 두 뜻이다. 실제 계산에 무엇이 쓰였는지 [미확인] 이다.
- ⑧ **표기 · 기타**:
  - SI 식 번호 (S6) 가 p_tip 과 SIF 두 식에 중복된다.
  - 크리프 출처를 SI 글은 'Maisa et al.' 로, 참고문헌은 'Masias' 로 적었다.
  - SE 전도도 κ = '0.1 mS/m' (= 10⁻⁶ S cm⁻¹) 는 Li₆PS₅Cl 의 흔한 크기와 맞지 않는다. 쪽 그림도 같은 글자라 원문 오기로 단정하지는 않는다. 결과에서 약분되므로 (§8) 영향은 없다.
  - `Fig. 4b` 파선 ≈ 110 μm [판독] ↔ 본문 임계 길이 115 μm (모의 전류 [미확인]).
- ⑨ **질량 보존 (`Fig. S13`)**:
  - `Fig. 4` 와 같은 3 전극 셀 (WE 지름 1 mm · 면적 7.85×10⁻³ cm²) 이라면 반주기 0.5 mAh cm⁻² 도금량은 3.93×10⁻³ mAh = 14.1 mC → **146.6 nmol** 이다 [카드 산술: 14.1×10⁻³ C / 96,485].
  - 그런데 7 MPa 1 사이클 뒤 SE 속 잔류 Li 는 ≈ 965 nmol [판독] 로, 그 사이클 총 도금량의 ≈ 6.6 배다 — 불가능하다.
  - 지름 5 mm 전극 (반주기 ≈ 3,664 nmol) 이었다면 ≈ 26 % 로 가능하다. 캡션은 "in accord with the cells in Figure 4" 라고 전류 · 용량만 맞췄다고 적고 전극 크기는 밝히지 않는다. 셀 기하 [미확인] — 기하가 밝혀지기 전에는 `Fig. S13` 의 nmol 절대값을 인용하지 않는다.

**한계 (원문이 스스로 밝힌 것)**
- 산화물 SE 는 기계 성질이 달라 결과가 다를 수 있다 (p.289).
- 무음극 (anodeless) 조건은 범위 밖이다 (p.291).
- 두께 외삽은 열려 있다 (p.292).
- 저압의 보이드 문제가 있다 (p.292).
- Li 크기 효과 (ref 30) 증거는 보지 못했다 (p.293).

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문 맥락) |
|---|---|
| operando XCT | 전지를 돌리면서 연속으로 찍는 X 선 단층. 여기선 Diamond I13-2 · pink beam (8–30 keV 넓은 대역) · 화소 1.625 μm · 스캔 간격 220 s |
| pink beam | 단색화하지 않은 넓은 대역 방사광. 선속을 키워 시간 분해능을 올린다 |
| plasma FIB-SEM (PFIB) | Xe 플라스마 이온빔으로 단면을 깎고 SEM 으로 보는 장비. 외팔보 가공에도 쓴다 |
| SIMS | 이차 이온 질량분석. Xe⁺ 빔으로 ⁷Li⁺ 를 검출해 기공 속 Li 를 지도화한다 |
| 온라인 질량분석 (H₂) | Li 금속 + 물 → H₂. SE 를 LiOH 수용액에 녹이며 H₂ 를 실시간 측정한다. 지연 = 안쪽 Li |
| Oliver–Pharr | 압입 하중–변위 곡선의 제하 기울기로 E · H 를 구하는 방법 (Berkovich 3 면 끝) |
| cube-corner · LEM 식 | 날카로운 3 면 끝으로 압흔 모서리 균열을 내고 K_IC = α (E/H)^½ P/c^{3/2} 로 인성을 구한다 |
| 미세 외팔보 굽힘 | FIB 로 깎은 μm 크기 보를 끝에서 눌러 파괴시키고, 표면 인장 응력 σc = P_f L_C y / I 를 국부 강도로 쓴다 |
| 국부 파괴 강도 σc | 몇 개 결정립 크기에서 잰 인장 강도 (MPa). 거시 K_IC (균열 성장 저항 · MPa m^½) 와 차원 · 뜻이 다르다 |
| spallation (박리) | 전극 가장자리 아래에서 SE 조각이 떨어져 나가는 파괴 |
| 건조 균열 (dry crack) | Li 가 아직 들어가지 않은 균열 앞부분 |
| 쐐기 열림 (wedge opening) | 균열 뒤쪽을 채운 Li 의 압력이 균열면을 벌려 끝의 J 를 키우는 기전. Li 가 끝에 닿지 않아도 균열이 자란다 |
| J-적분 · G_c | 균열 끝을 감싼 경로 적분 = 변형 에너지 해방률. J ≥ J_c = K_IC²(1−ν²)/E (평면 변형) 이면 전파한다 |
| SIF (mode I) | 응력 확대 계수 K. SIF = √(JE/(1−ν²)) |
| 멱법칙 크리프 · 의사 점성 | η = K(ε̄̇/ε̄̇_ref)^(n−1). n = 0.1524 이면 강한 전단 희석 — 흐름 속도가 10 배 늘어도 응력은 10^0.15 = 1.4 배만 는다 |
| 비뉴턴 관 유동 | 좁은 미세균열 속 Li 흐름을 멱법칙 유체의 관 흐름으로 본 것 |
| CCD | 임계 전류밀도. 여기선 시작 (CCD_init) 과 전파 (i_prop) 를 구분한다 |
| 3 전극 셀 | 같은 면에 작업 · 기준 Li, 반대면에 상대 Li. 작업 전극 과전압만 본다 |
| 적층압 (stack pressure) | 셀을 누르는 외부 압력. 이 모형에서는 Li 출구 압력 경계로 들어간다 |
| 특성 길이 ℓ_ch | (K_IC/σc)². 강도 지배와 인성 지배를 가르는 결함 크기 척도 (우리 산술 ≈ 57 μm) |
| Young–Dupré | W_ad = γ_Li (1 + cos θ). 점착 일과 젖음각을 잇는 식 (§7c · 원문에 없음) |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- **확인 못 함** — 이 호출은 litdb 의 다른 digest 를 볼 수 없다. 메인 세션이 `ning2023` · `05970-4` · `Ning, Z.` · 'Dendrite initiation and propagation' 으로 grep 해서 이 편을 인용한 카드를 찾는다.
- 이 편이 인용한 문헌 중 litdb 에 카드가 있을 법한 것: [4] Kasemchainan *Nat. Mater.* 18, 1105–1111 (2019) — 형식 예시에 `kasemchainan2019_critical_stripping_current_dendrite_on_plating` 이 litdb 카드로 나온다 (같은 논문인지 메인 대조). [3] Ning *Nat. Mater.* 20, 1121–1129 (2021) 은 카드 있음 `ning2021_plating_induced_cracking_spallation_transverse_lpscl_xct` · [26] Kinzer · [30] Haslam (Sakamoto 공저) 은 카드 유무 [미확인].
- 이 편을 인용한 카드에 돌려줄 점:
  - (a) CCD_init 1.0 은 모형값이고 그림과 0.4 자릿수 어긋난다 (§14 ⑥).
  - (b) 젖음각 θ 의 산술 모순 (§14 ①).
  - (c) 3 전극 순환 온도 30 °C 는 SI 에만 있다.
  - (d) `Fig. S13` nmol 은 셀 기하가 밝혀지기 전에는 절대값 인용을 금지한다 (§14 ⑨).
  - (e) σc · K_IC · E 는 실측 부류 — DFT 값과 같은 줄에 두지 않는다.
- `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` 의 γ 대조 절에는 이 편이 **SE 표면 에너지를 주지 않는다** (γ 0.45 J m⁻² 는 Li 금속 값 · SI ref 3 소환) 는 점만 돌려준다.

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | W_ad 값 0 개. γ_Li 0.45 J m⁻² · θ 'arccos(2/3) = 151°' (모순 · §14 ①) → p_tip = γ/r (SI p.5 · (S6)) 만 있다. 계면 힘 경계 σ_SE·n̂ = −p_Li + τ_Li·n̂ (`Table S2`) | `kb/projects/wad_*` · `db/properties/adhesion.json` | 우리 W_ad(Li \| Li₆PS₅Cl) + γ_Li (둘 다 DFT 부류) 로 Young–Dupré θ 를 내서 p_tip 부호를 정하는 한 줄 계산을 제안 — 이 논문 값과 같은 줄에는 두지 않는다 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | σc 91.1 ± 14.5 MPa (외팔보 3) · K_IC 0.69 ± 0.12 MPa m^½ · E 28.0 ± 1.8 GPa · H 921 ± 196 MPa (`Table S3`) · ν 0.37 (SI p.6) · D50 ≈ 10 μm · 400 MPa / 300 °C 20 min (Methods) · 기공 간 거리 10 μm (`Fig. S11`) · ℓ_ch ≈ 57 μm [카드 산술] | `litdb/INDEX_DEM.md` · `litdb/comparison_vs_ours_DEM.md` §I | σc (결합 인장 강도) 와 K_IC (G_c ≈ 14.7 J m⁻²) 를 **동시** 보정 표적으로 등록 권고 — 실측 부류 표지 · 외팔보 3 개 · 밀도 미보고 단서를 같이 단다 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | 나노압입 E 28.0 GPa (실측 · 소결) · ν 0.37 (Deng et al. 제일원리 소환 · SI ref 4) · SE 표면 에너지 0 개 | `db/properties/elastic.json` · `litdb/our_dft_baseline.md` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | 우리 C_ij → ν_VRH 를 계산해 Deng 0.37 과 같은 DFT 부류끼리 대조 권고. E 는 부류가 달라 절대 비교 금지 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | 양극 쪽 계산 · 측정 0. "intercalation cathodes may produce substantial internal stresses during charge and discharge at high rates" (p.292) 정성 한 줄뿐 | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | 인용하지 않음 권고 (수치 0 · 양극 계면 무관) |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 0 °C · 7 MPa → 16th (SI) / 17 (본문) 사이클 vs 30 °C 35 사이클 · 도금 과전압 ≈ −190 mV vs ≈ −30 mV [판독] (`Fig. S17` · p.291) · 저압 수명 ×4.86 (`Fig. 4c,d`) · '기존 균열은 원인과 무관하게 Li 가 들어가면 전파' (p.292). ⚠ 셀 온도와 외부 환경 온도를 구분해 적지 않았다 ('at 0°C' 만) | `kb/projects/space_battery_track_2026_11_29.md` | 저온 조기 단락의 문헌 근거 (n = 1 · 비대칭 탈리) 로만 메모 권고 — 열 사이클 자료는 없다. 우주 읽기 목록 등재 여부는 사용자 결정 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | 무음극 조건은 범위 밖 (p.291). 다만 SE 표면 아래 기공 · 미세균열 → Li 침입 → 가압 시작 기전 (`Fig. 2`) 과 적층압이 전파를 키운다는 결과 (`Fig. 3d` · `Fig. 4`) 는 인터레이어가 'Li 를 SE 결함에서 떼어 놓는' 역할의 기전 배경이 된다 (우리 해석) | `litdb/papers/park2025_li_kinetics_agc_porous_interlayer_reservoir_free.md` | 기전 배경 인용만 권고 — 인터레이어 효과를 이 논문이 보였다고 쓰지 않는다 |

<!-- 끝 보고
slug: ning2023_dendrite_initiation_propagation_li_ssb
크롭 27 장 (그림 24 + 표 3) — 본 것 15 (첨부: fig_1 · 2 · 3 · 4 · S1–S11) / 안 본 것 12 (fig_S12 · S13 · S14 · S15 · S17 · S18 · S19 · S20 · S21 = 크기 상한으로 첨부 안 됨 → SI 쪽 그림으로 봄 (크롭 아님) · tab_S1 · S2 · S3 = PDF 글 층으로 읽음). Fig. S16 = 크롭 없음 (추출기 '거의 백지 0.987' 오탐 · SI PDF p.12 맨 위 산점도) → 메인 세션 손 크롭 (manual_crop) 필요. Supplementary Video 1 (Sup2 .mp4) 안 봄.
핵심 값: σc 91.1 ± 14.5 MPa (미세 외팔보 3 개 · 실측-국부) · K_IC 0.69 ± 0.12 MPa m^½ · E 28.0 ± 1.8 GPa (나노압입 · Table S3) · 단락까지 0.1 MPa 170 vs 7 MPa 35 사이클 (4.0 / 0.05 mA cm⁻² · 0.5 mAh cm⁻² · 30 °C) · 모형 CCD_init ≈ 1.0 · i_prop 2.4 (7 MPa) / 4.2 (0 MPa) mA cm⁻².
원문 내부 불일치: ① θ = arccos(2/3) ≠ 151° (p_tip 부호가 갈림) ② 0 °C 17 (본문) vs 16th (SI) ③ Fig. S9 'Charge for 20 h' vs 2.0 mAh cm⁻² @ 0.05 = 40 h ④ SI p.4 전위 경계 좌우 반대 ⑤ Fig. 3e K_IC 단위 m^−0.5 ⑥ CCD_init 1.0 vs Fig. 2d/2e ≈ 2.5 mA cm⁻² ⑦ Φ₁ = iL/κ 의 L (5 μm) vs w (1 mm) ⑧ (S6) 번호 중복 · 'Maisa' · κ '0.1 mS/m' 크기 · Fig. 4b 파선 110 vs 115 μm ⑨ Fig. S13 질량 보존 — 1 mm WE 라면 반주기 도금 146.6 nmol < 잔류 ≈ 965 nmol.
남은 [미확인]: 시편 상대 밀도 · 결정립 크기 · 외팔보 치수 · LEM α · Fig. 4a,b 모의 조건 (전류 · 반주기 용량) · 조건당 셀 반복 수 · Fig. S13 셀 기하 · 판정량이 ΔP 인지 P_pore 인지 · 영상 내용.
못 한 것: Sup2 영상 · S12–S21 고해상 크롭 판독 (쪽 그림만) · Fig. S16 크롭 · litdb/talks 인입 대기열 grep · INDEX / comparison / properties 갱신 · 인용 카드 역링크 · git.
INDEX 행 제안: | ning2023_dendrite_initiation_propagation_li_ssb | Nature 618, 287 (2023) · Oxford (Bruce · Monroe · Marrow) · Li₆PS₅Cl 덴드라이트 시작 (기공 가압 · 국부 σc 91 MPa) ↔ 전파 (쐐기 · K_IC 0.69 MPa m^½) 분리 · 7 MPa 35 vs 0.1 MPa 170 사이클 · 🔨 취성 파괴 · 입계 · exp + COMSOL | ✅ |
comparison_vs_ours 에 넣을 점: C 축 (기계) — 실측 E 28.0 GPa (나노압입 · 소결 · 기공률 미보고) vs 우리 E_VRH (DFT relaxed-ion) = 부류 다름 · 절대 비교 금지 / ν 0.37 (Deng DFT 소환) 은 우리 C_ij → ν_VRH 로 같은 부류 대조 후보 / 🔨 절 — σc 91.1 MPa · K_IC 0.69 · J_c ≈ 14.7 J m⁻² (우리 산술) 는 실측 · 유도 부류이고 DFT 2γ · W_sep · W_ad 와 같은 줄 금지 / 모형 임계 전류 ∝ (강도 · 인성)^(1/n ≈ 6.56) — 우리 값은 상대 비로만 연결.
-->
