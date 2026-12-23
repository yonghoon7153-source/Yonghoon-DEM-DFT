<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · 단일 호출이라 파일 · 도구 · 인터넷을 쓰지 않았다 · 공유 파일 (INDEX · comparison · properties · talk · git) 은 메인 세션이 맡는다.
     크롭 20 장 = 그림 16 (본문 Fig. 1–5 · SI Fig. S1–S11) + 표 4 (SI Table S1–S4) · 전부 실행기 (tools/litdb/extract_figures.py) 로 잘랐고 손 크롭은 0 장이다.
     첨부로 본 그림 16 장: fig_1 · fig_2 · fig_3 · fig_4 · fig_5 · fig_S1 · fig_S2 · fig_S3 · fig_S4 · fig_S5 · fig_S6 · fig_S7 · fig_S8 · fig_S9 · fig_S10 · fig_S11.
     안 본 크롭 4 장: tab_S1 · tab_S2 · tab_S3 · tab_S4. 표라서 첨부되지 않았다. 값은 SI PDF 글 층에서 읽고 SI 쪽 그림 (document 블록) 으로 숫자를 한 번 더 대조했다 = '쪽 그림으로 봄 (크롭 아님)'.
     쪽 그림으로 확인한 글자: 본문 p.3 '10⁵ distinct surface models' (글 층은 '105' 로 깨짐) · p.4 '{11̄1}' 의 윗줄이 글 층에서 '28Li ̄ 7La…' 로 떠돔 · p.8 ζ_c 식의 근호 범위 (§4h).
     쪽 표기: 본문 PDF 쪽 = 인쇄 쪽 '2304230 (n of 12)'. SI 는 PDF p.1 이 표지라 SI 인쇄 쪽 = PDF 쪽 − 1 이다. 이 digest 의 'SI p.n' 은 인쇄 쪽이고, 크롭 표지의 p 값은 PDF 쪽이다 (fig_S1 = PDF 5 = SI p.4 · fig_S11 = PDF 16 = SI p.15).
     우리 수치 (W · γ · 탄성 · 전도도 · gap) 는 싣지 않고 위치만 적는다 (litdb/our_dft_baseline.md · db/properties/*). -->

# Effects of Grain Boundaries and Surfaces on Electronic and Mechanical Properties of Solid Electrolytes — Xie et al. (*Adv. Energy Mater.* **2024**, 14, 2304230)

> slug `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` · DOI `10.1002/aenm.202304230` · type `DFT (VASP 6.3.0 · PBE-GGA · 표면 슬랩 + 쌍정 입계 모형 · Ewald 사전 탐색 · 실험 0 · MD 0)` · PDF `litdb/inbox/batch_fracture/1. Effects of grain boundaries and surfaces on electronic and mechanical properties of solid electrolytes.pdf` (본문 12 pp = 2304230 (1–12 of 12)) + `litdb/inbox/batch_fracture/1. Sup) Effects of grain boundaries and surfaces on electronic and mechanical properties of solid electrolytes.pdf` (SI 19 pp · PDF p.1 표지 · §S1–S11 · `Fig. S1`–`S11` · `Table S1`–`S4`) · digested `2026-12-07` · status ✅ · 태그 **[외부]**
> ⚠ **같은 논문 카드가 하나 더 있다** — `xie2024_grain_boundaries_surfaces_electronic_mechanical_solid_electrolytes` (friendly litdb 정리 세션 · 12-06 묶음 10 번 · 그림 20 · comparison_vs_ours_DEM §I-37). 이 카드 = 12-07 취성 파괴 묶음 키 1 (공개 저장소 원자료 직접 대조 · DEM 부류 표지 · comparison_vs_ours_DEM §I-38). 사용자 12-07 '권고대로' — 이 카드가 W_ad · DEM 쪽 정본 · 저쪽 카드 머리에는 litdb 정리 세션이 같은 논문 표지를 단다 (복귀 카드 2026-12-07 §0b ②).
> elements: Li, Na, P, S, Cl, O, Y, La, Zr, Si
> methods: DFT, DOS, PDOS  (목록 밖 기법: 표면 에너지 · 입계 초과 에너지 · 입계 분리 일 W_ad · 벽개 에너지 W_f · Ewald Σ-면 (면내 이동) 탐색 · Wulff 형상 · IPR · 진공 준위 기준 띠 정렬 · Griffith 식 K_IC 추정. 탄성 상수는 이 논문이 계산하지 않았다 — E · ν 는 문헌값)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 13/13 · 코드 저장소 원자료로 LPSCl 화학량론 입계 7 개 2γ · σ · W 재현 · 뜻 대조는 안 함

> **저자**: Weihang Xie (1) · Zeyu Deng (1) · Zhengyu Liu (1) · Theodosios Famprikis (2) · Keith T. Butler (3) · Pieremanuele Canepa\* (1, 4).
> 소속: 1 = Department of Materials Science and Engineering, National University of Singapore · 2 = Faculty of Applied Sciences, Delft University of Technology · 3 = Department of Chemistry, University College London · 4 = Department of Electrical and Computer Engineering, University of Houston.
> 교신 = P. Canepa. 본문 p.1 은 pcanepa@nus.edu.sg, SI p.1 은 pcanepa@uh.edu 로 적었다. 이해충돌 없음 (p.10).
> 접수 2023-12-08 · 수정 2024-01-01 · 온라인 2024-01-17 (p.10) · 2024 년 14 권 17 호 (다운로드 줄 '16146840, 2024, 17') · OA CC BY-NC-ND (p.1).
> 자금: NRF Fellowship NRFF12-2020-0012 · Z.D. Lee Kuan Yew Postdoctoral Fellowship 22-5930-A0001 · Fugaku (HPCI hp230188) · NSCC Singapore · NUS IT (p.10).
> 자료: 공개 — https://github.com/caneparesearch/project_grainboundary (p.10).
> arXiv 2312.05294 는 실행 목록 기준이다 (PDF 안에는 없음).
> **Jeff Sakamoto 는 저자가 아니다.** 참고문헌 [8] · [12] · [14] · [36] · [40] · [41] · [85] · [110] (J. S. Sakamoto) · [111] · [112] 와 SI refs [22] · [23] · [24] 에만 나온다.
> **같은 그룹 계보** (원문 참고문헌으로 확인): [27] Butler · Sai Gautam · Canepa, *npj Comput. Mater.* 5, 19 (2019) (슬랩 만드는 법의 출처 · 식 (3)) · [69] Canepa et al., *Chem. Mater.* 30, 3019 (2018) (LLZO 표면 · μ 기준점 = SI ref 19) · [50] Gorai · Famprikis · Singh · Stevanović · Canepa, *Chem. Mater.* 33, 7484 (2021) (아지로다이트 결함 · S-poor 꼭짓점 = SI ref 17) · [99] Wang · Panchal · Sai Gautam · Canepa, *J. Mater. Chem. A* 10, 19732 (2022) (Li₃P W_f 1.0 J m⁻²) · [26] Deng et al., *Energy Environ. Sci.* 15, 579 (2022).
> **litdb 분류**: W_ad (DEM-DFT) 갈래 · '🔨 취성 파괴 · 벽개 · 입계 분리' 절. 이 digest 는 값마다 부류 표지를 단다 — 【DFT-γ】 · 【DFT-σ】 · 【DFT-W_f = 2γ_min】 · 【DFT-W_ad^GB = 2γ − σ】 · 【추정-K_IC (식 2 · G_c = DFT 값 · E/ν = 문헌)】 · 【문헌-E/ν】 · 【실측-K_IC (문헌 소환)】 · 【DFT-PBE ΔE_gap】 · 【DFT-HSE06 gap】. DFT 에너지와 실측 K_IC 는 부류가 달라서 같은 줄에 두지 않는다.
> 🎤 관련 발표: 확인하지 못했다. 이번 실행에서 `litdb/talks/*` 대기열을 볼 수 없어서다 — 메인 세션이 grep 한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| ① 계별 · 방위별 표면 에너지 γ · 벽개 에너지 W_f (= 2γ_min, 화학량론 면) · 입계 분리 일 W_ad 와 그 비 (벌크 대비 28 % 까지) | **12 상 × 방위 88 행**의 σ · γ · W_ad 표 (`Table S3`) · 상별 W_ad^min / W_f (`Table S4`) · 극좌표 그림 (`Fig. 1`) · 본문 대표값 (p.3–4).<br>**Li₆PS₅Cl**: W_f **0.43** · W_ad^min **0.11** J m⁻² ({111} 화학량론 입계). 비는 **0.26** 이어서 본문 예시인 Li₂S ('28 %' · 표값 0.19/0.66 = 0.29) 보다 낮다. 받은 12 상 가운데 이 비가 가장 낮다.<br>전 계 비 · 같은 면 비 (W_ad/2γ(hkl)) 는 §3a, Li₆PS₅Cl 11 행 전부는 §3b 에 있다. | 【DFT-W_f】【DFT-W_ad^GB】 [인쇄] `Table S3` (SI p.9–10) · `Table S4` (SI p.16) · p.3 '28 %'.<br>비 = [카드 산술] W_ad^min / W_f |
| ② 표면 · 입계의 띠틈 변화 (전자 상태 · 누설) — 계별 표 (황화물 우선) | `Fig. 3`: 11 상의 ΔE = E_gap(GB/표면) − E_gap(벌크) 를 **PBE** 로 그린 바이올린. 그림 안에 벌크 **HSE06** gap 이 인쇄돼 있다.<br>`Fig. S11`: 9 상의 ΔE 대 γ/σ. **Li₆PS₅Cl · Li₃YCl₆ 은 이 그림에 없다.**<br>`Fig. 4`: 진공 준위 기준 표면 CBM/VBM (입계 없음).<br>`Fig. S8`–`S10`: LLZO 만 DOS + IPR.<br>**Li₆PS₅Cl**: HSE06 벌크 gap **3.3 eV** [인쇄] · 표면 ΔE 0 ~ ≈−1.85 eV · 입계 ≈+0.05 ~ ≈−0.85 eV [판독] · 표면 CBM ≈−2.7 ~ −3.7 eV 로 Li E_F 띠 (−2.7 ~ −3.2 eV) 와 겹친다 [판독].<br>**전자 전도도 · 누설 전류 · 운반자 농도는 원문에 없다.** "possibly increase … free electrons and holes" (p.1) 는 추론이다.<br>황화물 우선 표는 §3c. | 【DFT-PBE ΔE_gap】【DFT-HSE06 gap】 [인쇄] Fig. 3 글자 · p.5 · [판독] Fig. 3 · Fig. 4 · Fig. S11 |
| ③ K_IC 상한 (벌크) · 하한 (가장 약한 입계 · 영률 50 % 감소) 의 식과 가정 | 식 (2): **K_Ic = √(E·G_c) / √(1 − ν²)** (p.7).<br>상한: G_c = W_f (벌크), E 는 그대로.<br>하한: G_c = W_ad^min, **E × 0.5**. Yu & Siegel [109] 의 LLZO Σ5 입계에서 모듈러스가 50 % 줄어든 결과를 **모든 계에 그대로 적용**했다 (p.8 · SI p.16).<br>E · ν 는 문헌값이다. 대부분 PBEsol (SI ref 20 = Deng et al. 2016) 이고, LLZO E 는 PBE (SI ref 21) · ν 는 실험 (SI refs 22 · 23), Li₃YCl₆ 은 vdW-DF, NZSP 는 실험값이다.<br>**Li₆PS₅Cl 0.038 / 0.105 MPa√m** [인쇄] (E 22.1 GPa · ν 0.37 PBEsol).<br>⚠ Li₂S · Na₂S 하한값은 50 % 감소 **없이** 계산해야 재현된다 [카드 산술 · §14-⑥]. | 【추정-K_IC】 [인쇄] 식 (2) p.7 · p.8 · `Table S4` · `Fig. 5` |
| ④ DFT 설정 (범함수 · 컷오프 · k · 슬랩 두께 · 진공 · 종결 선택 · 화학퍼텐셜) | VASP 6.3.0 · PBE-GGA · PAW · 520 eV · Γ-centred k 격자 (기준은 '5 meV/atom 수렴'뿐) · 에너지 10⁻⁵ eV · 힘 0.01 eV Å⁻¹ · 진공 ≥15 Å · 슬랩은 격자를 벌크에 고정 · 입계는 z 만 이완 (p.10).<br>종결: PS₄³⁻ · PO₄³⁻ · SiO₄⁴⁻ 를 보존하고 전하 중성 · 대칭 · 고유 쌍극자 0 인 면만 두며, 그 가운데 Ewald 에너지가 가장 낮은 것을 고른다 (p.2–3).<br>μ: 상도 꼭짓점 (SI §S8). Li₆PS₅Cl 의 S-poor 는 Li₄P₂S₆ + Li₂S + LiCl, S-rich 는 Li₃PS₄ + S + LiCl 과 평형인 점이다.<br>**슬랩 두께 · k 격자 숫자 · 스핀 · vdW · PAW 원자가 · DOS 와 띠 정렬의 범함수 · 무질서 상 배열 방법은 원문에 없다.** | [인쇄] p.2–3 · p.10 · SI p.12 · 나머지 [미확인] |
| ⑤ 입계 모형 만드는 법 (CSL Σ · 회전축 · 원자 수) | **쌍정형** 입계다. 아래 알갱이 슬랩에 그 거울상을 위 알갱이로 붙이고, 위 알갱이를 **180°** 돌린다. 면 법선 ∥ 회전축이라 'pure twist' 가 된다 (p.3 · SI §S2).<br>면내 이동 (τx, τy) 은 **40 × 40** 격자에서 Ewald 에너지로 훑고 (τz 고정), 가장 낮은 하나만 DFT 로 최적화한다 (SI §S3).<br>Miller ≤ 3 (LLZO · NZSP · Li₃YCl₆ 은 ≤ 2).<br>**CSL Σ 값은 원문에 없다.** 원문의 'Σ-surface' 는 면내 이동에 따른 에너지 지형 (γ-surface 류) 이지 CSL Σ 가 아니다.<br>원자 수: `Table S3` 의 식 기준 **80 (LiCl {100}) ~ 924 (LLZO {112})** [카드 산술]. 그 식이 슬랩인지 입계 셀인지는 표에 적혀 있지 않다. SI p.4 는 "several hundreds of atoms" 라고만 한다. | [인쇄] p.3 · SI p.3–4 · [카드 산술] Table S3 식 합산 · CSL Σ = 원문에 없음 |
| ⑥ SI 표 전부 (계별 수치) | `Table S1` (12 상 ICSD · 공간군 · 무질서 · Miller 수 · 모형 수) · `Table S2` (합성 T · Boltzmann T) · `Table S3` (88 행 σ · γ · W_ad · 화학량론) · `Table S4` (12 상 W_ad^min/W_f · E · ν · K_IC). | 전사: §3a (S4) · §3b (S3 의 Li₆PS₅Cl) · §3g (S3 나머지 · S1 · S2) |
| ⑦ 한계 (0 K · 화학량론 · 셀 크기 · 비화학량론 종결) | 0 K 정적 계산이다 (진동 · 온도 · 열팽창 없음). 입계는 쌍정 (θ = 180°) 만 다룬다.<br>비화학량론 면의 γ · σ 는 μ 에 따라 달라진다. W_ad 는 식 (7) 에서 μ 가 상쇄돼 무관하다.<br>슬랩 두께 · 셀 크기 수렴은 보고하지 않았다. Boltzmann 가중을 **원자당** E_f 로 매겨 모형 크기에 따라 달라진다. γ (PBE) 와 E (PBEsol 등) 의 범함수를 섞었다. 음의 σ 가 7 행인데 설명이 없다.<br>원문이 스스로 적은 한계: W_f 로 G_c 를 근사하면 K_IC 가 과소평가된다 (p.8) · Fig. 4 가 NZSP 불안정을 못 잡는다 (p.6–7) · 균열과 금속이 동시에 들어가는 기전은 가정 밖이다 (p.7). | §10 · §14 |

---

## 1. 한 줄 요약

11 개 고체전해질 (산화물 · 황화물 · 할로겐화물 + 이원 분해 산물) 의 표면 · 쌍정 입계 **590 모형**을 PBE 로 계산했다. 결론은 세 가지다.
- 입계를 떼는 일 W_ad 가 벌크 벽개 에너지 W_f 보다 훨씬 작아 **입계가 균열 시작점**이 될 수 있다. Li₆PS₅Cl 은 입계 K_IC 추정 하한 0.038 MPa√m 로 받은 집합에서 가장 약하다.
- 표면 · 입계는 띠틈 안에 **국소화된 계면 상태**를 만든다. 산화물에서 크고 (최대 ≈3–3.7 eV PBE 감소) 황화물에서 작다.
- 아지로다이트 · 싸이오인산염 표면의 CBM 은 Li 페르미 준위와 겹쳐 **Li 금속에 환원**된다.

다만 K_IC 는 DFT 벽개 에너지와 문헌 탄성률을 묶은 **추정**이다. 하한은 '영률 50 % 감소' 가정에 기대고, 전자 누설은 계산이 아니라 **추론**이다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| W. Xie, Z. Deng, Z. Liu, T. Famprikis, K. T. Butler, P. Canepa\* | *Adv. Energy Mater.* 14, 2304230 (2024) | 10.1002/aenm.202304230 | γ-Li₃PO₄ · β-Li₃PS₄ · β/α-Na₃PS₄ · Li₆PS₅Cl · Li₇La₃Zr₂O₁₂ · Na₃Zr₂Si₂PO₁₂ · Li₃YCl₆ · Li₂O · Li₂S · Na₂S · LiCl | DFT (표면 · 쌍정 입계 · 전자구조) + 문헌 탄성률로 K_IC 추정 |

**동기** (p.1–2, 관측과 주장을 나눠 적는다).

- 문헌 주장 1 — 강성 기준의 한계: "considering that the bulk moduli of ceramic SEs are typically at least twice that of Li or Na metals, it was postulated that Li or Na metal penetration can be suppressed by sufficiently stiff ceramic SEs. However, this criterion is not strictly applicable to polycrystalline SEs, where Li filament propagation is still observed." (p.1)
- 문헌 주장 2 — 입계 · 미세균열이 약점이다 (Vishnugopi [31] · Yuan [32] 위상장 · Ning [33] 아지로다이트 필라멘트).
- 문헌 주장 3 — 입계의 전자 전도가 Li 석출의 원인일 수 있다. Zhu [35] · Cheng [40] · Liu [41] (LLZO 입계 gap ≈1 eV = 벌크의 16 %) · Han [11].
- 저자 질문 (p.2): "i) address the mechanical stability of polycrystalline SEs; ii) understand the root cause of electronic conductivity in SE materials; and iii) explain how these extended defects impact the nucleation and growth of Li(Na) filaments."

**답의 구조**:
1. 슬랩 · 쌍정 입계를 만든다 (§2.1).
2. γ · σ · W_ad · W_f · E_f 로 기계 안정을 본다 (§2.2 · Fig. 1).
3. 초과 부피 Ω 를 본다 (§2.3 · Fig. 2).
4. 띠틈 변화와 IPR 을 본다 (§2.4 · Fig. 3).
5. 진공 준위 기준으로 Li/Na 금속과 정렬한다 (§2.5 · Fig. 4).
6. 논의에서 K_IC 를 추정한다 (Fig. 5).

---

## 3. 핵심 수치 총정리 ★

### 3a. 계별 W_f · W_ad^min · 비 · K_IC — 황화물 줄 우선

**3a-1 · 【DFT-PBE · 0 K】 에너지와 비** — `Table S4` (SI p.16) 의 W_ad^min/W_f 와 그 W_ad^min 을 주는 `Table S3` 행.

| 상 | W_ad^min (J m⁻²) [인쇄] | W_f (J m⁻²) [인쇄] | W_ad^min / W_f [카드 산술] | 최소 W_ad 입계 (Table S3 · σ / γ) [인쇄] | 같은 면 W_ad / 2γ(hkl) [카드 산술] | R < 0.5? (Al₂O₃ 기준 [100] 을 우리가 적용) |
|---|---|---|---|---|---|---|
| **Li₆PS₅Cl** | **0.11** | **0.43** | **0.26** | {111} 화학량론 · σ 0.32 / γ 0.22 | 0.11/0.44 = 0.25 | 예 |
| β-Li₃PS₄ | 0.14 | 0.40 | 0.35 | {102} · 0.51 / 0.33 | 0.14/0.66 = 0.21 | 예 |
| β-Na₃PS₄ | 0.20 | 0.37 | 0.54 | {320} · 0.22 / 0.21 | 0.20/0.42 = 0.48 | 아니오 |
| α-Na₃PS₄ | 0.18 | 0.40 | 0.45 | {102} · {201} · 0.29–0.30 / 0.24 | 0.18/0.48 = 0.38 | 예 |
| Li₂S | 0.19 | 0.66 | 0.29 | {221} · 0.66 / 0.42 | 0.19/0.84 = 0.23 | 예 |
| Na₂S | 0.17 | 0.49 | 0.35 | {221} · 0.47 / 0.32 | 0.17/0.64 = 0.27 | 예 |
| Li₃YCl₆ | 0.10 | 0.14 | 0.71 | {001} · 0.04 / 0.07 | 0.10/0.14 = 0.71 | 아니오 |
| LiCl | 0.24 | 0.17 | **1.41** | {100} · **−0.07** / 0.08 | 0.24/0.16 = 1.5 (σ < 0) | 아니오 (W_ad^min > W_f) |
| γ-Li₃PO₄ | 0.54 | 0.93 | 0.58 | {110} · 0.70 / 0.62 | 0.54/1.24 = 0.44 | 아니오 |
| LLZO | 0.61 | 1.81 | 0.34 | {101} · 0.79 / 0.70 | 0.61/1.40 = 0.44 | 예 |
| NZSP | 0.79 | 1.43 | 0.55 | {112} · 0.97 / 0.88 | 0.79/1.76 = 0.45 | 아니오 |
| Li₂O | 0.39 | 0.99 | 0.39 | {221} · 0.98 / 0.69 | 0.39/1.38 = 0.28 | 예 |

- 원문은 상별 R_pp 를 계산하지 않았다. 'R_pp < 0.5 → 입계 파괴 선호' 는 **Al₂O₃ 모사 연구**에서 온 기준이다 (p.7 · [100]). 이 칸은 우리가 그 기준을 적용해 본 것이다.
- 본문의 '28 %' (p.3) 는 Li₂S 의 예시다. 표값으로는 0.19/0.66 = 0.288 이고, 집합의 최저는 Li₆PS₅Cl 0.26 이다.
- '같은 면' 비 = 1 − σ/2γ(hkl) 이다. σ > 0 이면 정의상 1 보다 작다 (§10-①).

**3a-2 · 【추정-K_IC】 식 (2) · G_c = DFT 값 · E/ν = 【문헌】** — `Table S4` · `Fig. 5`.

| 상 | E (GPa · 출처 범함수) [인쇄] | ν [인쇄] | K_Ic 입계 하한 (MPa√m) [인쇄] | K_Ic 벌크 상한 [인쇄] | 상한/하한 [카드 산술] | 식 (2) 재계산 [카드 산술] |
|---|---|---|---|---|---|---|
| **Li₆PS₅Cl** | 22.1 (PBEsol · SI ref 20) | 0.37 (PBEsol) | **0.038** | **0.105** | 2.76 | 하한 √(11.05e9·0.11/0.8631) = 0.0375 ✓ · 상한 √(22.1e9·0.43/0.8631) = 0.105 ✓ |
| β-Li₃PS₄ | 29.5 (PBEsol) | 0.29 | 0.047 | 0.114 | 2.43 | ✓ / ✓ |
| β-Na₃PS₄ | 32.6 (PBEsol) | 0.25 | 0.059 | 0.113 | 1.92 | ✓ / ✓ |
| α-Na₃PS₄ | 33.6 (PBEsol) | 0.28 | 0.057 | 0.121 | 2.12 | ✓ / ✓ |
| Li₂S | 81.6 (PBEsol) | 0.19 | 0.127 | 0.236 | 1.86 | ⚠ 하한: E/2 로는 0.090, E 그대로면 0.127 · 상한 ✓ |
| Na₂S | 46.2 (PBEsol) | 0.25 | 0.090 | 0.155 | 1.72 | ⚠ 하한: E/2 로는 0.065, E 그대로면 0.092 · 상한 ✓ |
| Li₃YCl₆ | 41.9 (vdW-DF · SI ref 26) | 0.26 (vdW-DF) | 0.047 | 0.079 | 1.68 | ✓ / ✓ |
| LiCl | 49.9 (PBE · SI ref 27) | 0.24 (PBE) | 0.080 | 0.095 | 1.19 | ✓ / ✓ |
| γ-Li₃PO₄ | 103.4 (PBEsol) | 0.26 | 0.173 | 0.321 | 1.86 | ✓ / ✓ |
| LLZO | 163 (PBE · SI ref 21) | 0.26 (Exp. · SI refs 22, 23) | 0.231 | 0.563 | 2.44 | 하한 0.231 ✓ · 상한 0.5625 ✓ |
| NZSP | 97 (Exp. · SI refs 24, 25) | 0.26 (Exp.) | 0.202 | 0.386 | 1.91 | ✓ / ✓ |
| Li₂O | 169.0 (PBEsol) | 0.16 | 0.184 | 0.414 | 2.25 | ✓ / ✓ |

- `Fig. 5` 의 막대 글자는 위 표를 소수 둘째 자리로 줄인 값이다 [인쇄]. Na₃PS₄ 막대 (0.11 / 0.06) 는 β 상 값과 같다.
- 본문 서술 (p.8): "In general, the fracture toughness of bulks is approximately twice that of GBs." 그러나 하한에 E × 0.5 를 넣는 순간 상한/하한 ≥ √2 × √(W_f/W_ad^min) 가 **가정으로 박힌다** (§10-②).

**3a-3 · 【실측-K_IC · 문헌 소환】 이 논문이 잰 것이 아니다** (p.7).

| 상 | 값 | 출처 (원문 표기) |
|---|---|---|
| LLZO | 0.60 MPa√m | [111] Sharafi et al., *J. Mater. Chem. A* 2017, 5, 21491 |
| LLZO | 0.44 – 1.63 MPa√m (분포) | [8, 110–114] |

> 원문은 계산값 0.56 과 실측 0.60 을 "excellent agreement" 라고 했다 (p.7). 그러나 부류가 다르다 (추정 vs 실측). 같은 원문 단락이 실측 분포가 0.44–1.63 이라고 적고 있어서, 이 일치를 검증으로 쓰지 않는다.

### 3b. Li₆PS₅Cl 11 행 전부 (`Table S3` · SI p.10) ★

| Miller | 조건 (표기 그대로) | 식 [인쇄] | 원자 수 [카드 산술] | 화학량론 대비 과부족 [카드 산술] | σ 【DFT-σ】 | γ 【DFT-γ】 | W_ad 【DFT-W_ad^GB】 | 2γ − σ 검산 [카드 산술] | W_ad / 2γ(hkl) [카드 산술] |
|---|---|---|---|---|---|---|---|---|---|
| 02̄1 | S poor | Li₅₂P₁₀S₄₆Cl₁₀ | 118 | −4 Li₂S | 0.09 | 0.29 | 0.48 | 0.49 | 0.83 |
| 130 | S poor | Li₁₇₆P₃₂S₁₅₂Cl₃₂ | 392 | −8 Li₂S | 0.37 | 0.34 | 0.31 | 0.31 | 0.46 |
| 230 | S poor | Li₂₅₆P₄₂S₂₁₀Cl₄₆ | 554 | +4 LiCl | 0.42 | 0.42 | 0.42 | 0.42 | 0.50 |
| 320 | S poor | Li₂₅₆P₄₂S₂₁₀Cl₄₆ | 554 | +4 LiCl | 0.54 | 0.36 | 0.19 | 0.18 | 0.26 |
| 11̄1 | S poor | Li₄₄P₆S₃₂Cl₁₀ | 92 | +2 Li₂S + 4 LiCl | 0.21 | 0.44 | 0.67 | 0.67 | 0.76 |
| 11̄1 | S rich | Li₅₂P₆S₃₆Cl₁₀ | 104 | +6 Li₂S + 4 LiCl | 0.33 | 0.52 | 0.71 | 0.71 | 0.68 |
| 130 | S rich | Li₁₇₆P₂₄S₁₃₂Cl₃₂ | 364 | +12 Li₂S + 8 LiCl | 0.23 | 0.36 | 0.50 | 0.49 | 0.69 |
| 20̄1 | S rich | Li₅₆P₆S₃₈Cl₁₀ | 110 | +8 Li₂S + 4 LiCl | 0.30 | 0.66 | **1.02** | 1.02 | 0.77 |
| 110 | True | Li₉₆P₁₆S₈₀Cl₁₆ | 208 | 0 | 0.18 | 0.37 | 0.56 | 0.56 | 0.76 |
| **111** | True | Li₁₄₄P₂₄S₁₂₀Cl₂₄ | 312 | 0 | 0.32 | **0.22** | **0.11** | 0.12 | 0.25 |
| 010 | True | Li₇₂P₁₂S₆₀Cl₁₂ | 156 | 0 | 0.40 | 0.34 | 0.28 | 0.28 | 0.41 |

- 표의 '조건' 칸은 원문 설명 (SI p.9) 그대로다: "S-rich (Cl–poor) or S-poor (Cl–rich)". **같은 Miller 라도 S-rich 와 S-poor 는 식 (종결) 이 다른 별개 모형이다.** 같은 슬랩의 μ 만 바꾼 것이 아니다.
- 【카드 산술】 S-rich 3 행의 W_ad 평균은 (0.71 + 0.50 + 1.02)/3 = **0.74**, S-poor 5 행은 2.07/5 = **0.41** 이다. 본문의 "S-rich GBs have higher work of adhesion" (p.4) 과 방향이 맞는다.
- W_f 0.43 (`Table S4`) ≈ 2 × γ(111) = 0.44 로, 화학량론 최저 γ 는 {111} 0.22 다. W_f 보다 큰 W_ad 를 가진 입계가 11 개 중 7 개다 (20̄1 · 11̄1 ×2 · 110 · 130 S-rich · 02̄1 · 230 은 0.42 로 비슷). '입계가 벌크보다 약하다'는 **최소값**의 이야기다.
- Li₆PS₅Cl 의 다른 숫자 (모두 원문):
  - ICSD 259200 · F4̄3m · 'disordered' · Miller 10 · 모형 31 (`Table S1`).
  - 합성 '볼밀링' 823 K = Boltzmann T (`Table S2`).
  - E 22.1 GPa · ν 0.37 (PBEsol · 문헌 · `Table S4`).
  - HSE06 벌크 gap 3.3 eV (`Fig. 3`).

### 3c. 띠틈 변화 · 띠 끝 — 계별 표 (황화물 우선) ★

**3c-1 · `Fig. 3` 【DFT-PBE ΔE_gap】 + 그림 안 【DFT-HSE06 벌크 gap】 + `Fig. S11`**

판독 방법: Fig. 3 y 축은 큰 눈금 2 eV (−4 · −2 · 0) · 작은 눈금 1 eV 이고, 바이올린 위 · 아래 끝을 가장 가까운 두 눈금 사이로 보간했다 (±0.1 eV). Fig. S11 은 x 0–2 J m⁻² · y 0 ~ −4 eV (아래가 0) 이다 (±0.05 J m⁻² · ±0.1 eV).

| 상 | HSE06 벌크 gap [인쇄 · Fig. 3] | 표면 ΔE 범위 [판독 · Fig. 3] | 입계 ΔE 범위 [판독 · Fig. 3] | 본문 서술 [인쇄 · p.5] | Fig. S11 최대 감소 (표면 ▼ / 입계 ▲) [판독] |
|---|---|---|---|---|---|
| **Li₆PS₅Cl** | **3.3 eV** | **0 ~ −1.85** | **+0.05 ~ −0.85** | "the bandgap drop of surfaces and GBs of argyrodites lie between LiCl and Li₃PS₄" | **그림에 없음** |
| Li₃PS₄ | 4.0 eV | −0.05 ~ −0.95 | +0.05 ~ −0.45 | 최대 ≈1.0 eV · (001) 표면 ≈0 | ≈−1.6 (γ ≈0.36, ▼ 두 개) / ≈−1.1 |
| Na₃PS₄ | 3.4 eV | ≈ ±0.1 | ≈ ±0.1 | "almost no bandgap change" | ≈−0.1 / ≈−0.15 |
| Li₂S | 4.3 eV | +0.1 ~ −0.9 | 0 ~ −0.12 | 최대 ≈1.0 eV · (210) ≈0 | −0.9 ((100) γ 0.81) / ≈−0.15 |
| Na₂S | 3.5 eV | −0.05 ~ −0.8 | 0 ~ −0.5 | 최대 ≈1.0 eV · (111) ≈0 | −0.78 / −0.52 |
| LiCl | 7.2 eV | −0.3 ~ −2.55 | 0 ~ −1.2 | "moderate change (up to 2.5 eV)" | −2.55 ((111) γ 0.40) / −1.17 |
| Li₃YCl₆ | 6.4 eV | 0 ~ −1.2 | 0 ~ −0.8 | (염화물 전체 서술만) | 그림에 없음 |
| γ-Li₃PO₄ | 7.7 eV | −0.9 ~ −2.95 | 0 ~ −1.15 | 표면 "as high as ≈3.0 eV" | −3.15 / −1.55 |
| LLZO | 5.8 eV | −1.0 ~ **−3.65** | −0.1 ~ −1.3 | 입계 최대 1.3 · (001) Zr 종결 표면 ≈3.7 · 그 표면을 HSE06 으로 다시 계산하면 gap 1.8 eV | **−2.25** / −1.65 (⚠ §14-⑪) |
| NZSP | 6.4 eV | −0.35 ~ −2.1 | 0 ~ −1.35 | "up to 2.2 eV" | −3.2 / −2.4 |
| Li₂O | 6.6 eV | −1.5 ~ −3.0 | 0 ~ −2.1 | 표면 "as high as ≈3.0 eV" | −3.0 ((100) γ 1.21) / −2.13 ({221} σ 0.98) |

- **벌크 PBE gap 은 원문에 없다** [미확인]. Fig. 3 의 ΔE 는 PBE 끼리의 차이고, 인쇄된 숫자는 HSE06 벌크 gap 이다.
- **Li₂O 대조**: Fig. S11 의 ▼ x 위치 (0.50 · 0.69 · 0.91 · 1.11 · 1.21) 는 Table S3 의 γ (111 · 221 · 110 · 210 · 100) 와 짝이 맞는다. ▲ (≈0 · 0.58 · 0.98 · 1.21) 도 σ 와 맞는다. 그래서 짝지은 ΔE 를 적었다.

**3c-2 · `Fig. 4` 진공 준위 기준 표면 띠 끝 [판독 · y 큰 눈금 2 eV · ±0.1–0.15 eV]** — 범함수는 원문에 없다 [미확인].

| 상 | 막대 수 (= 표면 모형) [판독] | CBM 범위 (≈ −전자친화도) | VBM 범위 (≈ −이온화 에너지) | 금속 E_F 띠와 겹침 |
|---|---|---|---|---|
| **Li₆PS₅Cl** | 6 | **−2.7 ~ −3.7** (−2.73 · −3.52 · −3.07 · −3.68 · −2.78 · −2.98) | −4.05 ~ −5.4 | 6 개 모두 Li 띠 위쪽 경계 (−2.7) 이하 → 환원 가능 |
| Li₃PS₄ | 13–14 | −2.1 ~ −3.45 | −4.75 ~ −5.75 | 대부분 겹침 · (011) ≈−2.1 만 위 |
| Na₃PS₄ | 12 | −1.9 ~ −3.35 | −4.3 ~ −5.7 | 여러 개가 Na 띠 (−2.5 ~ −2.9) 안 · 아래 |
| Li₂S | 5 | −0.95 ~ −1.95 | −3.45 ~ −5.45 | 없음 |
| Na₂S | 5 | −1.3 ~ −2.35 | −3.0 ~ −4.6 | 없음 |
| LiCl | 6 | −1.2 ~ −2.55 | −6.3 ~ −7.15 | 없음 |
| Li₃YCl₆ | 3 | −2.65 ~ −3.1 | −6.7 ~ −7.7 | 띠 안 |
| LLZO | 6 | −1.05 ~ −2.5 | −3.2 ~ −4.15 | 없음 (−2.5 가 가장 가까움) |
| γ-Li₃PO₄ | 10 | −0.8 ~ −2.3 | −5.0 ~ −6.35 | 없음 |
| Li₂O | 5 | −0.9 ~ −1.4 | −2.9 ~ −4.85 | 없음 |
| NZSP | 8 | −1.55 ~ −2.3 | −4.25 ~ −6.6 | 없음 (그림상 안정 — 원문 스스로 "does not correctly capture") |

- 인쇄된 기준값 (p.5–6): Li 일함수 2.7–3.2 eV · Na 2.5–2.9 eV. Li₃PS₄ (112) 전자친화도 ≈3.4 eV · (011) ≈2.1 eV.
- 【카드 산술 · 판독 차】 Li₆PS₅Cl 막대 6 개의 CBM − VBM 은 ≈0.4 ~ 2.7 eV 다 (±0.2). Fig. 3 표면 ΔE 폭 (≈1.9 eV) 보다 넓다. 두 그림이 같은 모형 집합 · 같은 범함수를 썼는지는 원문에 없다.

**3c-3 · LLZO DOS + IPR (`Fig. S8`–`S10` · SI p.13–14)** — DOS 의 범함수는 "Except for the calculations of the density of states, all the DFT calculations were performed using the generalized gradient approximation" (p.10) 라고만 돼 있다 [미확인 · HSE06 으로 추정되나 원문 명시 없음].

| 모형 | 판독 (x 큰 눈금 1 eV · ±0.1 eV) |
|---|---|
| 벌크 (`Fig. S8`) | VB 위 끝 0 eV · CB 시작 ≈5.85 eV → gap ≈5.85 eV. HSE06 벌크 5.8 eV (Fig. 3) 와 맞는다. 띠 안 IPR ≈10⁻² ~ 10⁻¹·⁵. 빨간 가로선 ≈10⁻²·³ (= 1/N 으로 보이나 원문 설명 없음) |
| (001) Zr 종결 표면 (`Fig. S9`) | 차 있는 날카로운 틈새 상태 6 개: ≈−1.15 · −0.95 · −0.62 · −0.35 · −0.18 · 0.0 eV (O 성분 · IPR ≈0.15–0.5). 빈 날카로운 상태 ≈1.83 eV (IPR ≈0.3). 작은 CB 꼬리 ≈2.9–3.6 eV · 조밀한 CB ≈4.2 eV 부터. VB 연속대 위 끝 ≈−1.45 eV. → 0 → 1.83 eV 간격이 본문 HSE06 1.8 eV 와 맞는다 |
| {001} 입계 (`Fig. S10`) | VB 꼬리가 0 eV 까지 이어지고 IPR 이 0 근처에서 ≈0.4–0.5 로 오른다. CB 첫 상태 ≈4.55 · 4.85 eV · 조밀 ≈5.6 eV 부터 → gap ≈4.5 eV. 【카드 산술】 벌크 대비 ≈−1.3 eV 로 본문 '입계 최대 1.3 eV (PBE)' 와 숫자가 같다 — 범함수가 같은지는 원문에 없다 |

### 3d. 초과 부피 Ω (`Fig. 2` · 식 (1) · p.4–5)

판독 방법: x 큰 눈금 1 Å, y 큰 눈금 0.5 J m⁻² (작은 눈금 0.25) 이다 (±0.05 Å · ±0.03 J m⁻²). **LLZO 와 NZSP 는 같은 빨간 ▼ 기호라 구분할 수 없다.** 이원계 4 개 (Li₂O · Li₂S · Na₂S · LiCl) 는 그려지지 않았다.

| 상 | 점 수 [판독] | Ω 범위 (Å) | σ 범위 (J m⁻²) | 특징점 [판독] |
|---|---|---|---|---|
| **Li₆PS₅Cl** (■) | 7 | 0.72 – 1.60 | 0.18 – 0.40 | (0.81, 0.18) · (0.72–0.82, 0.24–0.26) 무리 · (1.13, 0.32) · (1.60, 0.40) |
| Li₃PS₄ (★) | ≈35 | 0.05 – 3.33 | ≈0.05 – 0.57 | 최고 (1.67, 0.57) · 먼 점 (3.25, 0.47) · (3.33, 0.47) |
| Na₃PS₄ (●) | ≈14 | 0.14 – 3.98 | 0.00 – 0.50 | (0.14, 0.00) · (3.17, 0.40) · (3.98, 0.50) |
| Li₃YCl₆ (⬟) | 2 | 1.50 – 2.02 | 0.04 – 0.17 | (1.50, 0.17) · (2.02, 0.04) — Table S3 의 3 행 중 σ 0.29 · 0.32 는 보이지 않는다 |
| γ-Li₃PO₄ (▲) | ≈25 | 0.02 – 2.02 | 0.15 – 1.37 | (1.05, 1.37) · (2.02, 1.18) · (1.53, 0.83) — Table S3 최대 σ 1.10 보다 큰 점이 있어 그림이 표보다 많은 모형을 담고 있다 |
| LLZO / NZSP (▼) | ≈7 | 0.07 – 1.60 | 0.37 – 1.38 | (0.07, 0.37) · (0.15, 0.93) · (1.60, 1.38) |
| 회색 선 | — | r_Li ≈1.5 · r_Na ≈1.8 | — | 원자 반지름 표지 |

- 【카드 산술】 압력 항 P·Ω: 1 GPa × 1 Å = 10⁹ Pa × 10⁻¹⁰ m = 0.1 J m⁻² (원문 p.4 와 같다). Li₆PS₅Cl 점 (Ω 0.7–1.6 Å) 이면 1 GPa 에서 +0.07 ~ +0.16 J m⁻² 로, σ 0.18–0.40 의 약 40 % 안팎이다. Na₃PS₄ (3.98, 0.50) 이면 +0.40 이라 0.90 이 된다 (1.8 배 — 원문 "nearly doubled").

### 3e. 모집단 가중 (Boltzmann · p.3 · `Table S2`)

- 가중식: p ∝ exp(−E_f/kT). E_f = 원자당 입계 초과 에너지 (식 (6)). T = 합성 온도이고, 이원계는 **T = 273 K** 로 두었다 (p.3 · 이유는 적지 않음).
- SI p.8: "Note that the relative distribution of GBs is insensitive to the synthesis temperature." 근거로 든 것은 LLZO {001} 입계 하나뿐이다 — 1503 K 에서 14 %, 298 K 에서 18 % [인쇄].
- SI p.5: "most of GBs possess relatively low excess energy (< 50 meV/atom)" [인쇄]. 【카드 산술】 823 K 의 kT ≈ 70.9 meV 라 50 meV/atom 이하 모형들의 가중 차이는 작다.

### 3f. 문헌에서 가져온 값 (소환값 — 이 논문이 계산 · 측정한 것 아님)

| 값 | 원문 위치 · 출처 |
|---|---|
| Li₃ClO Σ3(111) 입계 에너지 0.34 J m⁻² | p.3 · [74] |
| Li₀.₁₆La₀.₆₂TiO₃ Σ2(110) 0.30 J m⁻² | p.3 · [75] |
| LLZO 입계 gap ≈1 eV (EELS) = 벌크의 16 % | p.2 · [41] |
| LLZO Σ5 입계에서 모듈러스 (영률 포함) 최대 50 % 감소 | p.8 · [109] — 하한 K_IC 가정의 근거 |
| 지름 76 nm 순수 Li 가 일축 압축 244 MPa 를 버팀 | p.8 · [42, 125] |
| 세라믹 SE 체적탄성률 ≥ Li · Na 의 2 배 | p.1 · [6, 8, 9] |
| Li₃P W_f 1.0 J m⁻² · Li₂S ≈0.7 · Li₃PS₄ ≈0.4 | p.7 · [99] (같은 그룹) |
| 쌍정 관찰 — BaTiO₃ · SrTiO₃ · BaZrO₃ · CaMnO₃ | p.3 · [76–78] |
| 실측 K_IC (LLZO) | §3a-3 |

### 3g. SI 표 전사 (Li₆PS₅Cl 은 §3b)

**`Table S1`** (SI p.2) — 'GBs' 는 표 설명대로 "the total number of surfaces or grain boundaries simulated" 다.

| 상 | ICSD | 공간군 | 무질서 | Miller 수 | GBs |
|---|---|---|---|---|---|
| Li₂O | 54368 | Fm3̄m | ordered | 5 | 5 |
| LiCl | 53818 | Fm3̄m | ordered | 6 | 6 |
| Li₂S | 54396 | Fm3̄m | ordered | 5 | 5 |
| Na₂S | 60436 | Fm3̄m | ordered | 5 | 6 |
| γ-Li₃PO₄ | 79247 | Pnma | ordered | 10 | 54 |
| β-Li₃PS₄ | 180319 | Pnma | disordered | 13 | 59 |
| β-Na₃PS₄ | 230142 | I4̄3m | ordered | 5 | 5 |
| α-Na₃PS₄ | 113165 | P4̄2₁c | ordered | 7 | 19 |
| Li₃YCl₆ | 29962 | P3̄m1 | disordered | 3 | 19 |
| Li₆PS₅Cl | 259200 | F4̄3m | disordered | 10 | 31 |
| Li₇La₃Zr₂O₁₂ | 246816 | I4₁/acd | ordered | 7 | 37 |
| Na₃Zr₂Si₂PO₁₂ | 15546 | R3̄c | disordered | 11 | 46 |

【카드 산술】 GBs 합 = 292 이고, ×2 (표면 + 입계) = 584 다. 초록의 '590' 과는 6 차이 난다 (§14-⑫).

**`Table S2`** (SI p.8)

| 상 | 합성법 | 합성 T (K) | Boltzmann T (K) |
|---|---|---|---|
| β-Li₃PS₄ | heating from glass phase | 573 | 573 |
| γ-Li₃PO₄ | heating | 650 | 650 |
| β-Na₃PS₄ | liquid-phase/ball milling | 543 | 543 |
| α-Na₃PS₄ | liquid-phase/ball milling | 300 | 300 |
| Li₇La₃Zr₂O₁₂ | solid state synthesis/sintering | 1503 | 1503 |
| Na₃Zr₂Si₂PO₁₂ | sol-gel/sintering | 873–1173 | 873 |
| Li₆PS₅Cl | ball milling | 823 | 823 |
| Li₃YCl₆ | solid-state synthesis | 823 | 823 |

**`Table S3`** (SI p.9–10) — 나머지 77 행. σ · γ · W_ad 단위는 J m⁻² 이고 전부 [인쇄] 다. 황화물부터 적는다.

| 상 | Miller | 식 | σ | γ | W_ad | 화학량론 |
|---|---|---|---|---|---|---|
| β-Li₃PS₄ | 001 | Li₄₈P₁₆S₆₄ | −0.02 | 0.23 | 0.48 | True |
| | 100 | Li₈₄P₂₈S₁₁₂ | 0.05 | 0.30 | 0.55 | True |
| | 010 | Li₇₂P₂₄S₉₆ | 0.07 | 0.35 | 0.63 | True |
| | 110 | Li₁₂₀P₄₀S₁₆₀ | 0.08 | 0.25 | 0.42 | True |
| | 012 | Li₁₂₀P₄₀S₁₆₀ | 0.16 | 0.22 | 0.28 | True |
| | 101 | Li₉₆P₃₂S₁₂₈ | 0.20 | 0.20 | 0.20 | True |
| | 111 | Li₁₂₀P₄₀S₁₆₀ | 0.22 | 0.30 | 0.37 | True |
| | 011 | Li₈₄P₂₈S₁₁₂ | 0.23 | 0.35 | 0.46 | True |
| | 121 | Li₁₆₈P₅₆S₂₂₄ | 0.26 | 0.25 | 0.25 | True |
| | 112 | Li₁₄₄P₄₈S₁₉₂ | 0.32 | 0.28 | 0.23 | True |
| | 021 | Li₁₆₈P₅₆S₂₂₄ | 0.39 | 0.38 | 0.37 | True |
| | 120 | Li₁₆₈P₅₆S₂₂₄ | 0.43 | 0.31 | 0.19 | True |
| | 102 | Li₁₃₂P₄₄S₁₇₆ | 0.51 | 0.33 | 0.14 | True |
| β-Na₃PS₄ | 110 | Na₆₀P₂₀S₈₀ | −0.04 | 0.18 | 0.41 | True |
| | 100 | Na₄₂P₁₄S₅₆ | −0.00 | 0.26 | 0.52 | True |
| | 310 | Na₁₀₈P₃₆S₁₄₄ | 0.15 | 0.24 | 0.34 | True |
| | 210 | Na₇₈P₂₆S₁₀₄ | 0.20 | 0.23 | 0.25 | True |
| | 320 | Na₁₆₂P₅₄S₂₁₆ | 0.22 | 0.21 | 0.20 | True |
| α-Na₃PS₄ | 100 | Na₄₂P₁₄S₅₆ | −0.00 | 0.25 | 0.50 | True |
| | 110 | Na₄₈P₁₆S₆₄ | 0.04 | 0.26 | 0.48 | True |
| | 001 | Na₄₂P₁₄S₅₆ | 0.04 | 0.26 | 0.47 | True |
| | 101 | Na₄₈P₁₆S₆₄ | 0.06 | 0.23 | 0.40 | True |
| | 102 | Na₇₂P₂₄S₉₆ | 0.29 | 0.24 | 0.18 | True |
| | 201 | Na₇₂P₂₄S₉₆ | 0.30 | 0.24 | 0.18 | True |
| | 210 | Na₇₈P₂₆S₁₀₄ | 0.32 | 0.29 | 0.25 | True |
| Li₂S | 110 | Li₁₁₂S₅₆ | −0.01 | 0.51 | 1.03 | True |
| | 100 | Li₇₂S₃₆ | 0.00 | 0.81 | 1.62 | True |
| | 111 | Li₁₂₈S₆₄ | 0.31 | 0.33 | 0.35 | True |
| | 221 | Li₂₁₆S₁₀₈ | 0.66 | 0.42 | 0.19 | True |
| | 210 | Li₁₅₂S₇₆ | 0.75 | 0.68 | 0.61 | True |
| Na₂S | 110 | Na₉₆S₄₈ | −0.01 | 0.39 | 0.78 | True |
| | 100 | Na₅₆S₂₈ | −0.01 | 0.57 | 1.15 | True |
| | 111 | Na₁₁₂S₅₆ | 0.21 | 0.25 | 0.28 | True |
| | 221 | Na₁₈₄S₉₂ | 0.47 | 0.32 | 0.17 | True |
| | 210 | Na₁₅₂S₇₆ | 0.62 | 0.50 | 0.38 | True |
| Li₃YCl₆ | 001 | Li₄₂Y₁₄Cl₈₄ | 0.04 | 0.07 | 0.10 | True |
| | 210 | Li₁₇₄Y₅₄Cl₃₃₆ | 0.29 | 0.28 | 0.28 | False |
| | 201 | Li₁₆₈Y₄₈Cl₃₁₂ | 0.32 | 0.26 | 0.19 | False |
| LiCl | 100 | Li₄₀Cl₄₀ | −0.07 | 0.08 | 0.24 | True |
| | 110 | Li₅₆Cl₅₆ | 0.04 | 0.26 | 0.48 | True |
| | 210 | Li₉₆Cl₉₆ | 0.06 | 0.16 | 0.26 | True |
| | 211 | Li₁₉₂Cl₁₉₂ | 0.10 | 0.34 | 0.57 | True |
| | 221 | Li₁₂₈Cl₁₂₈ | 0.15 | 0.27 | 0.38 | True |
| | 111 | Li₆₄Cl₆₄ | 0.44 | 0.40 | 0.35 | True |
| γ-Li₃PO₄ | 001 | Li₆₀P₂₀O₈₀ | 0.14 | 0.49 | 0.83 | True |
| | 010 | Li₉₆P₃₂O₁₂₈ | 0.24 | 0.91 | 1.58 | True |
| | 012 | Li₁₆₈P₅₆O₂₂₄ | 0.33 | 0.47 | 0.60 | True |
| | 100 | Li₁₃₂P₄₄O₁₇₆ | 0.44 | 0.89 | 1.33 | True |
| | 011 | Li₉₆P₃₂O₁₂₈ | 0.69 | 0.70 | 0.71 | True |
| | 110 | Li₁₂₀P₄₀O₁₆₀ | 0.70 | 0.62 | 0.54 | True |
| | 101 | Li₁₄₄P₄₈O₁₉₂ | 0.74 | 0.89 | 1.04 | True |
| | 102 | Li₁₆₈P₅₆O₂₂₄ | 0.86 | 1.06 | 1.27 | True |
| | 111 | Li₁₃₂P₄₄O₁₇₆ | 1.00 | 0.91 | 0.83 | True |
| | 112 | Li₁₉₂P₆₄O₂₅₆ | 1.10 | 0.96 | 0.82 | True |
| Li₇La₃Zr₂O₁₂ | 001 | Li₂₂₄La₈₈Zr₅₆O₃₅₆ | 0.63 | 0.97 | 1.30 | False |
| | 100 | Li₁₆₀La₆₄Zr₄₀O₂₅₆ | 0.71 | 0.87 | 1.03 | False |
| | 101 | Li₁₄₈La₆₀Zr₄₀O₂₄₄ | 0.79 | 0.70 | 0.61 | False |
| | 110 | Li₁₆₀La₇₂Zr₄₀O₂₆₈ | 0.81 | 0.99 | 1.17 | False |
| | 201 | Li₁₆₈La₇₂Zr₄₀O₂₇₂ | 0.85 | 0.88 | 0.92 | False |
| | 112 | Li₂₇₂La₁₂₀Zr₇₂O₄₆₀ | 0.90 | 0.84 | 0.78 | False |
| | 301 | Li₂₂₄La₉₆Zr₆₄O₃₈₄ | 0.91 | 0.93 | 0.95 | True |
| Na₃Zr₂Si₂PO₁₂ | 110 | Na₃₆Zr₂₄Si₂₄P₁₂O₁₄₄ | 0.12 | 0.87 | 1.63 | False |
| | 101 | Na₄₈Zr₃₂Si₃₂P₁₆O₁₉₂ | 0.22 | 0.73 | 1.24 | True |
| | 10̄1 | Na₆₀Zr₄₀Si₄₀P₂₀O₂₄₀ | 0.33 | 0.99 | 1.66 | True |
| | 001 | Na₄₈Zr₂₈Si₂₈P₁₆O₁₇₆ | 0.88 | 0.92 | 0.96 | False |
| | 100 | Na₂₄Zr₁₆Si₁₆P₈O₉₆ | 0.93 | 0.96 | 0.99 | True |
| | 112 | Na₆₀Zr₄₀Si₃₂P₂₀O₂₂₄ | 0.97 | 0.88 | 0.79 | False |
| | 1̄10 | Na₆₀Zr₄₈Si₄₀P₂₀O₂₅₆ | 0.98 | 1.15 | 1.32 | False |
| | 1̄12 | Na₈₈Zr₆₄Si₅₂P₂₄O₃₃₆ | 1.24 | 1.29 | 1.34 | False |
| | 20̄1 | Na₈₄Zr₅₆Si₄₈P₂₀O₃₀₀ | 1.29 | 1.13 | 0.96 | False |
| | 221 | Na₆₈Zr₄₈Si₄₀P₂₀O₂₆₀ | 1.37 | 1.13 | 0.90 | False |
| | 11̄2 | Na₉₆Zr₆₄Si₅₆P₂₄O₃₄₈ | 1.48 | 1.25 | 1.02 | False |
| Li₂O | 110 | Li₁₂₈O₆₄ | −0.05 | 0.91 | 1.86 | True |
| | 100 | Li₈₈O₄₄ | 0.01 | 1.21 | 2.40 | True |
| | 111 | Li₁₆₀O₈₀ | 0.58 | 0.50 | 0.41 | True |
| | 221 | Li₂₈₀O₁₄₀ | 0.98 | 0.69 | 0.39 | True |
| | 210 | Li₂₁₆O₁₀₈ | 1.21 | 1.11 | 1.02 | True |

【카드 산술 · 검산】 W_ad = 2γ − σ 는 검산한 행 (Li₆PS₅Cl 11 행 전부 + 다른 상 14 행) 모두 ±0.01 이내에서 맞는다. **음의 σ 는 7 행**이다 (Li₂O {110} · Li₂S {110} · β-Li₃PS₄ {001} · β-Na₃PS₄ {110} · Na₂S {110}·{100} · LiCl {100}). −0.00 으로 인쇄된 2 행 (β-Na₃PS₄ {100} · α-Na₃PS₄ {100}) 은 넣지 않았다.

---

## 4. 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 대상
- 구조: 실험 보고 벌크 구조 (ICSD · `Table S1`).
- 대상 상: γ-Li₃PO₄ [43] · β-Li₃PS₄ [44] · Na₃PS₄ (입방 β · 정방 α) [45–49] · Li₆PS₅Cl [50–53] · LLZO [37, 54] · NZSP [55–57] · Li₃YCl₆ [58–61] + 이원계 Li₂S · Li₂O · Na₂S · LiCl (p.2).
- 이원계를 넣은 이유 (원문): "these compounds are also commonly found as primary decomposition products of a broad range of oxide and sulfide SEs" (p.2).

### 4b. 표면 슬랩 (p.2–3 · [27] 방법)
- 조건: "All slab models are charge-neutral and symmetric and do not present intrinsic electrical dipole moments." (p.2)
- Miller 범위: "only a subset of surfaces up to Miller index = 3, or 2 for LLZO, NaSICON, and Li₃YCl₆ was explored." (p.2–3)
- 다원자 음이온 보존: "all the PS₄³⁻, PO₄³⁻, and SiO₄⁴⁻ moieties must be strictly preserved" (p.3) → 표면 Li · Na · O · S 를 덜어 전하를 맞춘다 → 비화학량론.
- 저자 해석: "This criterion also ensures that only weak Li(Na)–S or –O bonds are broken, leading typically to low surface energy models." (p.3)
- 후보가 많아서 Ewald 로 걸렀다: "still 10⁵ distinct surface models may still be found. To circumvent this limitation, only representative surface models carrying the lowest classical Ewald energy were selected for subsequent GB construction." (p.3 · 10⁵ 는 쪽 그림으로 확인)
- 슬랩 두께 · 층 수: [미확인]. 진공 ≥15 Å (p.10). 슬랩 격자는 벌크값으로 고정 (p.10).

### 4c. 쌍정 입계 (p.3 · SI §S2–S3)
- 만들기: "Twinning-type GBs are formed by placing together one slab model of a selected Miller index (representing the bottom grain) and its mirror image along the cutting plane (as the top grain)" → "the top grain is rotated by an angle of 180 ° to the bottom grain." (p.3)
- 자유도 9 개 (SI p.3) 를 이렇게 다뤘다.
  - 거시 5: 회전축 [uvw] 2 개는 Miller 지수로 정한다. θ 1 개는 **180° 만** 쓴다 — "which ensures that there is no area mismatch". 면 법선 2 개는 회전축과 평행하게 둔다 — "pure twist GBs, or twinnings".
  - 미시 4: τx · τy · τz 와 절단면 위치 d.
- 이동 탐색 (SI p.4): "Using a fixed τz we found the optimal in-plane translation by searching through a dense grid (40 × 40 mesh of [τx, τy]), and calculated Σ-surface using the electrostatic Ewald energy of each GB model. The GB model minimizing the Σ hypersurface is then optimized with DFT."
- 검증 사례는 {012} γ-Li₃PO₄ 하나다 (`Fig. S1`). 슬랩 Ewald 최저 → 입계 Ewald 최저의 상관도 γ-Li₃PO₄ (012) 336 모형으로만 보였다 (`Fig. S2`).
- 표기: 표면 (h, k, l) · 쌍정 입계 {h, k, l} (p.3).
- **CSL Σ · 오정렬 각 · 입계 법선 외의 기하는 원문에 없다.**
- 입계 셀: 식 (5) 설명 "which contains twice as many formula units (f.u.) as the corresponding slab model" (p.9) — 주기 셀에 입계 면 2 개 (식 (5)·(7) 의 1/2S). 원자 수는 §0-⑤.

### 4d. 에너지 정의 (p.9–10 · 식 (1)–(7))

| 양 | 식 | 원문 정의 |
|---|---|---|
| γ (표면) | γ = (1/2S)[E_slab − N_slab E_bulk − Σ Δn_i μ_i] (3) | 비화학량론 (아지로다이트 · LLZO · Li₃YCl₆ · NZSP) 에만 μ 항 |
| W_f (벽개) | W_f = 2 γ_min (4) | "twice the lowest surface energy, γ_min among all the stoichiometric surface cuts" |
| σ (입계 초과) | σ = (1/2S)[E_GB − N_GB E_bulk − Σ Δn_i μ_i] (5) | — |
| E_f (형성) | E_f = (1/N_atom)[…] = σ · 2S/N_atom (6) | "the GB excess energy per atom" — Boltzmann 가중에 쓴다 |
| W_ad (분리 일) | W_ad = 2γ − σ = (1/2S)[2E_slab − E_GB] (7) | "the energy required to separate two grains to an infinite distance" · μ 가 상쇄된다 |
| Ω (초과 부피) | Ω = (1/2S)[V_GB − 2N_slab V_bulk] (1) | 단위 Å · "how much the normal axis to the GB plane varies in the GB region" (p.4) |

【카드 산술】 식 (3)·(5) 를 (7) 에 넣으면 N E_bulk 항과 μ 항이 지워져 (1/2S)[2E_slab − E_GB] 가 된다 (N_GB = 2N_slab · Δn_GB = 2Δn_slab 가정). 원문 식과 일치한다.

### 4e. DFT 설정 (p.10)
- "Vienna ab initio Simulation Package version 6.3.0" · GGA (PBE [131]) · "A cutoff of 520 eV was applied for the plane wave expansion." · PAW [133, 134].
- k 점: "Dense Γ-centered, k-point grids ensured convergence of DFT calculations within 5 meV per atom." — 격자 숫자는 [미확인].
- 수렴: "DFT total energies and interatomic forces converged within 10⁻⁵ eV and 0.01 eV Å⁻¹".
- 이완: "In all the bulk, surface, and GB models, the atomic positions were fully relaxed" · "In GB models, the z (non-periodic) direction of the model was relaxed, while for slab models, all the lattice parameters were fixed to their respective bulk values."
- 범함수 예외: "Except for the calculations of the density of states" — DOS 범함수는 [미확인]. HSE06 을 쓴 곳은 벌크 gap (Fig. 3 글자) 과 LLZO (001) Zr 종결 표면 하나 (p.5).
- vdW 보정 · 스핀 분극 · DFT+U · PAW 원자가 · 쌍극자 보정: 원문에 없음 (대칭 슬랩이라 쌍극자 보정은 필요 없다는 취지만 있음).

### 4f. 화학 퍼텐셜 (SI §S8 · p.12)
- Li₃YCl₆: Li/공공 배열 몇 개가 준안정이라 Li₃YCl₆ 를 볼록 껍질 위로 내려 안정으로 가정했다 (`Fig. S7`). 평형상은 LiCl · YCl₃ · Cl₂ · Y 이고, 기준점 LiCl · Y · Li₃YCl₆ 는 환원 환경을 흉내 낸다. 연립식: E_Li₃YCl₆ = 3μ_Li + μ_Y + 6μ_Cl · E_LiCl = μ_Li + μ_Cl · E_Y = μ_Y.
- LLZO: Zr · La₂O₃ · Li₂O · LLZO ([19] = Canepa 2018).
- **Li₆PS₅Cl**: "For the S deficient grain boundaries, we take a reported vertice [17] where the Argyrodite is in equilibrium with Li₄P₂S₆, Li₂S, and LiCl … For S-rich grain boundaries, we take the condition that the Argyrodite is in equilibrium with Li₃PS₄, S and LiCl" (SI p.12).
- NZSP: 5 차원 상도에서 ZrO₂ · Na₂ZrSi₂O₇ · ZrSiO₄ · O₂ · NZSP 와 평형인 면.

### 4g. 전자 구조 후처리
- 띠틈 변화: PBE gap 차 (Fig. 3 설명 "calculated based on the semi-local GGA (PBE) bandgap of each SE").
- IPR (p.5 · SI 식 (1)): "IPR = N Σ[p_i]² / (Σ p_i)²", 여기서 p_i 는 원자 i 의 전자 밀도. 원문은 완전 국소화 1.0 · 고른 비국소화 1/N 이라 적었다 — 식과 맞지 않는다 (§14-⑦).
- 띠 정렬 (p.5–6): 진공 준위 기준 CBM ≈ 전자친화도 · VBM ≈ 이온화 에너지. Li · Na 일함수 (−E_Fermi) 와 비교한다. 정렬 절차 · 범함수는 [미확인].

### 4h. K_IC 추정 (p.7–8 · SI §S11)
- 식 (2): K_Ic = √(E G_c)/√(1 − ν²). 원문: "In most derivations of Equation (2), √(1 − ν²) is omitted, as this value typically approaches unity." — 실제 계산은 이 항을 넣었다 (재계산이 그렇게 맞는다 · §3a-2).
- 벌크 상한: G_c = W_f. 입계 하한: G_c = W_ad^min, E × 0.5.
- 파괴 응력: p.8 "ζ_c = K_Ic / √(Y a)" (Y = 형상 인자 · a = 결함 크기). 글 층으로는 근호 범위가 불확실해 쪽 그림에서 이 꼴로 읽었다. π 는 Y 안에 넣은 것으로 보이나 원문 설명이 없다.

### 4i. 그림 도구
Ewald 는 pymatgen ([71] Ong et al.) 을 인용한다. Wulff · 바이올린 · 극좌표 플롯 도구는 [미확인].

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 표면 · 입계 구축 (p.2–3 · `Table S1` · `Fig. S1`–`S5`)

- **`Fig. S1`** (SI p.4 · {012} γ-Li₃PO₄ 입계의 Σ 초곡면, (a) Ewald · (b) DFT). 두 면 모두 τx 방향으로 주기 ≈0.5 의 굴곡을 보인다 — 큰 봉우리 2 개와 작은 봉우리 2 개, 그 사이 골짜기 2 개. τy 방향 변화는 상대적으로 작다.
  - (b) z 축 'excessive energy (meV/atom)' 눈금 2 · 4 · 6 [인쇄] 기준으로 큰 봉우리 ≈7 · 작은 봉우리 ≈4–5 · 골 ≈0.5–1 meV/atom 이다 [판독 · ±1].
  - **(a) 에는 에너지 눈금이 없어** 'nearly identical' 은 모양 (봉우리 · 골 위치) 비교로만 확인된다.
  - 원문: "The computed Σ hypersurfaces with the two methodologies are nearly identical, which motivates the use of the approximated Ewald energy as an accurate method for identifying representative GB models." (SI p.4)
- **`Fig. S2`** (SI p.5 · (012) 슬랩 336 개 → {012} 입계 336 개의 Ewald 에너지, 최저를 0 으로).
  - 빨간 최저점 (0, 0) 다음 점은 ≈(0.044, 0.093), 맨 위는 ≈(0.275, 0.535) eV/atom 이다 [판독 · ±0.005 · 큰 눈금 0.1].
  - 【카드 산술】 기울기 ≈0.535/0.275 ≈ 1.9 로, 입계 Ewald 가 슬랩의 약 2 배다.
  - 보이는 점은 ≈65 개로 336 보다 훨씬 적다 (겹친 점으로 보임 · 원문 설명 없음).
  - 원문: "The slab model providing the lowest classical Ewald energy of each Miller index and termination … tends to form the GB model with the lowest classical Ewald energy" (SI p.5).
- **`Fig. S3`–`S5`** Wulff 형상 (SI p.6–7 · 범례 면 [인쇄]):
  - LiCl (100) 정육면체 · Li₂O · Li₂S · Na₂S (111) 정팔면체.
  - β-Na₃PS₄ (110) · (320) · α-Na₃PS₄ (101) · (201) · (001) · (102) · (100) · (110).
  - Li₃PS₄ (101) · (012) · (001) · (110) · (121) · (011) · Li₃PO₄ (012) · (001) · (110) · (101).
  - LLZO (011) · (001) · (110) · (010) · (112) · NZSP (101) · (110) · (100) · (112) · (001) · (101̄).
  - **Li₆PS₅Cl-Sulfur rich** (010) · (110) · (11̄1) · (130) — 기둥꼴. **Li₆PS₅Cl-Cl rich** (111) · (02̄1) · (130) — (111) 이 지배하는 다면체.
  - Li₃YCl₆ (001) · (201) — 바늘꼴 막대.
  - 대조: 이원계 지배 면은 Table S3 의 최저 γ 면 (LiCl 100 · Li₂O/Li₂S/Na₂S 111) 과 맞는다. Li₆PS₅Cl S-rich 형상에 화학량론 {111} (γ 0.22 · μ 무관 · 전체 최저) 이 없는 것은 표만으로 설명되지 않는다 (§14-⑭).

### 5.2 입계의 기계 성질 (p.3–4 · `Fig. 1` · `Table S3` · `Table S4` · `Fig. S6`)

- **`Fig. 1` 읽는 법** (설명 [인쇄]): 반지름 = W_ad, 부채꼴 폭 ∝ E_f 의 Boltzmann 확률, 초록 호 = W_f. 같은 Miller 의 여러 종결 가운데 σ 최저 모형만 그렸다. 눈금 최대는 (a) 산화물 · 인산염 2.0, (b) 황화물 · 싸이오인산염 1.0, (c) LiCl · 아지로다이트 1.0 · Li₃YCl₆ 0.5 J m⁻² 다. 그림 아래 단위 글자는 'J m²' 로 인쇄돼 있다 (음의 지수 빠짐 · 쪽 그림 확인).
- **판독** (반지름을 테 눈금에 비례 · (a) ±0.15 · (b)(c) ±0.1 J m⁻²):
  - (a) LLZO: 가장 긴 막대 ≈1.6 · 초록 호 ≈1.8. NZSP: 초록 ≈1.45 · 막대 ≈1.0–1.6. Li₃PO₄: 초록 ≈0.9 · 막대 ≈0.6–1.6. Li₂O: 초록 ≈1.0 · 일부 막대가 테 (2.0) 까지 닿는다 — Table S3 의 Li₂O {100} 2.40 은 눈금 밖이다.
  - (b) Li₂S: 초록 ≈0.65 · 넓은 막대들이 테 (1.0) 까지 (Table S3 1.03 · 1.62 는 눈금 밖). Li₃PS₄: 초록 ≈0.4 · 막대 ≈0.2–0.55. Na₃PS₄: 초록 ≈0.4 · 막대 ≈0.2–0.5. Na₂S: 초록 ≈0.5 · 막대가 테까지 (Table S3 1.15).
  - (c) LiCl: 초록 ≈0.17 · 막대 ≈0.25–0.5. **Li₆PS₅Cl: 초록 ≈0.43 · 막대 ≈0.1–0.75.** Table S3 20̄1 (1.02) 에 해당하는 테 근처 막대는 판독으로 확인하지 못했다. Li₃YCl₆ (눈금 0.5): 초록 ≈0.14 · 막대 ≲0.3.
  - 초록 호 위치는 `Table S4` 의 W_f 와 판독 오차 안에서 맞는다.
  - LLZO 막대 ≈1.6 은 본문 "Zr terminated surfaces (1.5–1.7 J m⁻²)" (p.4) 와 맞는다. 그러나 **Table S3 LLZO W_ad 최대 1.30 보다 크다** (§14-③).
  - 판단 — 넓은 부채꼴: Li₂S · Na₂S · Li₂O 의 가장 넓은 부채꼴은 σ ≈ 0 인 {100} · {110} 모형이다. 이들은 입계가 아닐 수 있다 (§10-④).
- **본문 수치** (p.3 · 전부 [인쇄]):
  - "in Li₂S, the work of adhesion, Wad can be as low as 28% (≈0.2 J m⁻²) of its Wf (≈0.7 J m⁻²)."
  - "The surface energies γ of oxide SEs are generally larger than 0.5 J m⁻², whereas, for sulfides and chlorides, both the GB excess energy, σ, and the surface energy, γ are generally smaller than 0.5 J m⁻²."
  - 이원계 순서: "their mechanical stabilities follow the order Li₂O > Li₂S > LiCl." (W_f 0.99 > 0.66 > 0.17 과 맞음)
  - 삼원계 < 이원계 — **저자 해석**: "This trend is explained by the inductive effects of the polyanionic moieties that weaken the Li(Na)–O(S) bonds." 결합 분석 (COHP 등) 은 하지 않았다.
  - "Li₃PO₄ (0.9 J m⁻²) has about twice the value of cleavage energy, Wf of Li₃PS₄ and Na₃PS₄ (both ≈0.4 J m⁻²)."
- **LLZO** (p.3–4 · [인쇄]):
  - "relatively high surface energies, γs (at least ≈0.9 J m⁻² for stochiometric cases), and therefore, LLZO shows the largest value of cleavage energy, Wf (1.8 J m⁻²)" · Li₃PO₄ 최저 γ ≈0.5.
  - σ 0.6–1.4 J m⁻² ([64] 인용이 붙음). 최저 σ 0.6 은 비화학량론 '{11̄1}' 입계 (28 Li₇La₃Zr₂O₁₂ + 2 La₂O₃ + 14 Li₂O), 최고 σ 1.4 는 화학량론 Zr 종결 {001}.
  - W_ad: Li · La 종결 0.8–1.2, Zr 종결 1.5–1.7.
  - **저자 추론**: "This implies that Li-rich GBs and surfaces may be preferred and act as a natural Li-ion reservoir."
  - ⚠ 조성 28 LLZO + 2 La₂O₃ + 14 Li₂O = Li₂₂₄La₈₈Zr₅₆O₃₅₆ 은 Table S3 의 **{001}** 행 식과 정확히 같다 (§14-②).
- **NZSP** (p.4 · [인쇄]): γ 0.9–1.5 · W_ad 0.9–1.8 (화학량론 · 비화학량론 차이 없음) · σ 비화학량론 0.9–1.5 vs 화학량론 0.1–0.5. Table S3 와 어긋난다 (§14-④).
- **Li₃YCl₆** (p.4): "Li₃YCl₆ shows low values of work of adhesion, Wad and cleavage energy, Wf (≈0.13 J m⁻²)."
  - 저자 해석: "This indicates the softer nature of Li₃YCl₆ and chloride materials, as well as their low mechanical stability."
  - 근거로 문헌 적층결함 용이성 [61] 을 들었다. "the YCl₆³⁻ moieties are preserved at the expense of easier-to-cleave Li–Cl bonds."
- **Li₆PS₅Cl** (p.4) ★:
  - "The argyrodite Li₆PS₅Cl can be expressed as a 1:1:1 mixture of Li₂S, LiCl, and Li₃PS₄." · "Remarkably, the surface energies of Argyrodite SEs sit in between that of Li₂S, LiCl, and Li₃PS₄ in agreement with ref. [86]."
  - 【카드 산술】 화학량론 γ 범위로 보면 Li₆PS₅Cl 0.22–0.37 이 Li₂S 0.33–0.81 · LiCl 0.08–0.40 · β-Li₃PS₄ 0.20–0.38 과 겹친다. '사이에 있다' 는 범위 겹침 수준이다.
  - μ 의존: "for example, σ of a nonstochiometric {11̄1} GB in an S-rich condition is ≈0.23 J m⁻² in an S-rich environment, and ≈0.57 J m⁻² in an S-poor environment." **Table S3 와 맞지 않는다** (§14-①).
  - "This implies that in S–rich synthesis conditions, S-rich GBs are formed."
  - **저자 해석**: "We also found that the S-rich GBs have higher work of adhesion, Wad compared with S–poor grain boundaries, possibly due to segregated Li₂S being "stronger" than LiCl in S–poor GBs." 표의 평균은 0.74 vs 0.41 로 방향이 맞다 (§3b).
  - **저자 제안**: "the mechanical stability of GB can be achieved with excess sulfur in the synthesis environment."
- **`Fig. S6`** (SI p.11 · γ vs σ · 선 W_ad = 0 (σ = 2γ) · W_ad = γ (σ = γ)) [판독 · ±0.02].
  - Li₆PS₅Cl ■ 3 점 (0.22, 0.32) · (0.34, 0.40) · (0.37, 0.18) 은 Table S3 화학량론 {111} · {010} · {110} 이다.
  - Li₃YCl₆ (0.07, 0.04) = {001}. ▼ (0.73, 0.22) · (0.99, 0.33) · (0.96, 0.93) = NZSP 화학량론 101 · 10̄1 · 100, (0.93, 0.91) = LLZO 301.
  - Li₃PO₄ ▲ 10 점은 표 10 행과 맞는다. 최고점은 (0.96, 1.10) = {112}.
  - → 이 그림은 **화학량론 모형만** 그렸다 (설명에는 그 말이 없다). 모든 점이 W_ad = 0 선 아래 (W_ad > 0) 에 있다. W_ad = γ 선 위 (W_ad < γ) 의 Li₆PS₅Cl 점은 {111} · {010} 이다.
  - 원문: "High-energy surfaces don't necessarily correspond to high-energy GBs." (SI p.11)

### 5.3 입계 초과 부피 (p.4–5 · `Fig. 2` · p.9)

- 관측 (p.4): "Overall, it appears that the GBs with large excess volumes tend to have high excess energy." 판독은 §3d. 산화물 (빨강) 은 Ω < 2 Å 에서 σ 가 높고 (≲1.4), 싸이오인산염 (파랑) · 염화물 · 아지로다이트 (초록) 는 Ω 가 크고 (최대 ≈4 Å) σ 가 낮다 (≲0.6). 이는 저자 문장 '큰 Ω → 큰 σ' 와 반대로, **계를 섞으면 음의 경향**으로 보인다 (판단 · §14-⑨).
- 압력 추정 (p.4): "Densifications through spark-plasma sintering imply pressure in the order of GPa's. Assuming 1 Gpa of applied pressure to a polycrystalline SE carrying an excess volume of ≈1.0 Å, an additional excess energy … 1.0 GPa × 1.0 Å = 0.1 J m⁻²."
- 저자 추론: "the GBs with high excess volume can be suppressed due to additional excess energy induced by pressure, which is consistent with the effect of densification" · Li₃PS₄ · Na₃PS₄ 는 "excess energies would be nearly doubled, hence the substantial effects that hot-pressing can impart on these thiophosphates." (p.4–5)
- 탄성 에너지 (p.9): "The GB elastic energy arising from excess volume can be estimated via γ_s = (2/3)ΩG". 원문은 "Except for the linear behavior of LiCl and Na₃PS₄, most SEs do not follow a linear relationship between the excess energy σ and Ω (Figure 2). However, even in LiCl and Na₃PS₄, the elastic energy appears twice (and even three times) larger than the excess energy σ." 라고 적었다 — LiCl 은 Fig. 2 에 없고, G 값도 원문에 없다 (§14-⑧·⑨).
- 결론부 (p.9): "There is not a simple relationship between grain boundary energy and excess volume."
- 추측 (p.9): "Speculatively, the large excess volumes observed for halide and thiophosphate SEs might be the reason that their GBs do not largely affect the ionic conductivity of these SEs. However, the large excess volume may also facilitate metal deposition." — 이온 전도 · 편석 계산은 0 이다.

### 5.4 확장 결함의 전자 구조 (p.5 · `Fig. 3` · `Fig. S8`–`S11`)

- 관측: "In general, compared to GB models, the surfaces of SEs show a greater decrease in bandgaps from the respective bulk structures." Fig. 3 의 11 상 모두에서 파랑 (표면) 바이올린 아래 끝이 주황 (입계) 보다 깊다 [판독 · §3c-1].
- 해석: "Cleavage of surfaces of SEs implies breaking selected bonds and a subsequent reduction of species' coordination number, which explains the large extent of reduction of bandgap" (p.5).
- 산화물: Li₃PO₄ · Li₂O ≈3.0 eV · LLZO 입계 1.3 · (001) Zr 종결 표면 ≈3.7 eV — "We recalculated the band structure of this surface model by HSE06 hybrid functional and the bandgap was only 1.8 eV." · NZSP 최대 2.2 eV.
- 황화물: "The electronic structures of sulfides and thiophosphate materials appear less sensitive to the introduction of GB and surface defects compared to oxides and phosphates." 최대 ≈1.0 eV (Li₂S · Na₂S · Li₃PS₄) · ≈0 은 Li₂S (210) · Na₂S (111) · Li₃PS₄ (001) · Na₃PS₄ 전체. 염화물은 최대 2.5 eV, 아지로다이트는 LiCl 과 Li₃PS₄ 사이 (p.5).
- 기전 서술: "extended defects introduce additional states in the bulk bandgap region rather than merely moving closer valence and conduction bands." 영향 판단: "deep defect levels that appear farther away from the band edges will form localized states that will negligibly affect the electronic conductivity of SEs." (p.5)
- IPR (LLZO 만 · `Fig. S8`–`S10` · §3c-3): "interfacial states introduced by the surface … and GB … are sharp and isolated in the bandgaps. Such states are generally localized, as inferred by the high values of IPR." · "localized states may not contribute to electronic conductivity, but may promote local polarizations if localized states are near the surfaces of SEs." (p.5)
- **`Fig. S11`** (SI p.15 · 9 칸) — 패널별 특징점 [판독 · (γ 또는 σ, ΔE)].
  - Li₂S: ▼ (0.81, −0.9) 하나만 축에서 떨어져 있다 · ▲ (0, 0) · (0.31, 0) · (0.66, −0.08) · (0.75, −0.15).
  - Na₂S: ▼ (0.25, −0.05) · (0.32, −0.30) · (0.39, −0.25) · (0.50, −0.45) · (0.57, −0.78) · ▲ (0.21, −0.13) · (0.47, −0.38) · (0.62, −0.52).
  - Na₃PS₄: ▼ (0.23–0.28, −0.05 ~ −0.12) 무리 · ▲ (0.04, −0.02) · (0.30, −0.07) · (0.40, −0.12) · (0.50, −0.15).
  - Li₃PS₄: ▼ 무리 (0.2–0.4, 0 ~ −1.0) · ▼ (0.36, −1.6) 두 개 · ▼ (0.61, −1.15) · ▲ 무리 (0.05–0.5, 0 ~ −0.6) · ▲ (0.52, −0.95) · (0.57, −1.08).
  - Li₃PO₄: ▼ (0.45, −0.9) · (0.88, −2.97) · (1.15, −3.15) · ▲ (0.15, −0.1) · (1.17, −1.55) · (1.31, −1.48) · (1.81, −0.95). 입계는 σ ≈1.2 에서 최대 감소 후 다시 작아진다 (비단조).
  - NZSP: ▼ (0.72, −0.8) · (1.19, −3.2) · (1.40, −2.45) · ▲ (0.12, −0.03) · (0.55, −0.38) · (1.78, −2.4) · (1.86, −1.55).
  - LLZO: ▼ (0.69, −1.03) · (0.98, −2.25) · (1.22, −1.85) · ▲ (0.63, −0.6) · (0.71, −0.07) · (1.07, −1.65) · (1.38, −1.27).
  - Li₂O: ▼ (0.50, −1.97) · (0.69, −1.85) · (0.91, −1.52) · (1.11, −2.03) · (1.21, −3.0) · ▲ (0, 0) · (0.58, −0.05) · (0.98, −2.13) · (1.21, −1.08).
  - LiCl: ▼ (0.08, −0.3) · (0.16, −0.5) · (0.26, −1.05) · (0.34, −1.52) · (0.40, −2.55) · ▲ (0.04, −0.2) · (0.10, −0.38) · (0.15, −0.65) · (0.44, −1.17).
  - 원문: "Figure S11 shows that high-energy (least stable) GBs and surfaces tend to show larger bandgap changes." (SI p.15) — LiCl · Li₃PS₄ · NZSP · Na₂S 에서는 뚜렷하다. Li₃PO₄ 입계는 비단조다.
  - 해석 (p.5): "Unstable GBs exhibit extended structural reconstruction due to the higher densities of broken bonds and significantly reduced coordination environments".

### 5.5 Li · Na 금속에 대한 표면 안정 (p.5–7 · `Fig. 4`)

- 읽는 법: "tops of the bottom bars and bottoms of the top bars are the band edges" · "An overlap of the conduction band in SEs with the Fermi energies of metal electrodes is a signature of the chemical reactivity of these materials." (p.6) 막대의 빗금 방향 (\ · /) 의 뜻은 설명에 없다 [미확인].
- 이원계: "binary compounds, such as Li₂O, Li₂S, Na₂S, and LiCl show electron affinity values far apart from the potentials (Fermi energies) of Li (or Na), which confirms the intrinsic stability" (p.6).
- 아지로다이트: "Thiophosphates, chlorides, and as a mixture of chloride, thiophosphate, and sulfide, argyrodites are likely to be reduced by metallic Li." (p.6) 판독상 Li₆PS₅Cl 표면 6 개의 CBM 은 모두 −2.7 eV 이하다 (§3c-2).
- 방위 의존: "In Li₃PS₄ the (112) surface has the largest large electron affinity (≈3.4 eV), which makes it prone to react with Li metal, whereas the (011) surface with an electron affinity ≈2.1 eV seems to be stable against Li metal." (p.6)
- 한계 인정: "NaSICON is thermodynamically unstable against Na metal, which Figure 4 does not correctly capture. Indeed, the surface terminations appear to play an important role in these systems." (p.6–7) · LLZO (001) Zr 종결은 "the conduction band of LLZO still lies slightly above the Li metal Fermi energy" (p.7).

### 5.6 논의 — 강도 · 균열 형태 · K_IC (p.7–8 · `Fig. 5` · `Table S4`)

- W_ad 를 기술자로 내세움: "The work of adhesion, Wad … and other mechanical properties consolidated here provides an accurate set of parameters for the parametrization of continuum models to describe SEs." (p.7)
- LLZO 입계 위치: "In LLZO GBs, values of work of adhesion, Wad, are systematically larger than sulfides and chloride SEs in Figure 1, but smaller than Li₂O, Li₃PO₄, and NaSICON. This is due to the high-grain boundary excess energy of LLZO" (p.7). W_ad^min 으로 보면 LLZO 0.61 > Li₃PO₄ 0.54 > Li₂O 0.39 라 성립하지 않는다 (§14-⑤).
- 분해 산물 복합체: "Although it is tempting to claim an increase in fracture toughness of the "composites" … this is probably incorrect as "the fracture toughness of the composite" will depend on the weakest link" (p.7).
- 균열 형태 기술자 R_pp = W_ad/W_f 와 Al₂O₃ 기준 R_pp < 0.5 (p.7) — 상별 적용은 §3a-1 (우리 산술).
- 가정 밖 기전: "It is also possible that the active metal (Li or Na) penetrates the SEs simultaneously as the crack propagates, which is different from the current assumption of this work envisaging the propagation of the crack front before the metal ingress." (p.7)
- LLZO K_IC: "we approximate Gc by the computed cleavage energy, Wf of ≈1.8 J m⁻², an approach that appears accurate to investigate materials in their linear-elastic regime. Here, using Young's modulus of 163 GPa and a Poisson ratio of 0.26, a fracture toughness of ≈ 0.56 MPa·√m is derived." (p.7) — 실측 비교는 §3a-3.
- 원문 결론 문장: "Therefore, thermodynamically stable GB (twin-type) set a lower bound on the spread of expected fracture toughness, KIc." (p.7)
- 산포 원인 나열 (p.7): 소성 영역의 전위 · 다결정 이방성 · 측정법 (나노 vs 마이크로 압입) · 입자 크기 · 기공 · 불순물 · 균열 끝 특이성.
- 강화 전략 (추론 · 계산 없음): 비정질화 (입계 밀도 감소 · Rupp 그룹 LLZO [118]) · 배위수 > 4 의 비산화환원 다가 도펀트 (p.7–8).
- G_c 대리값 정당화 (p.8): "linear-elastic measures of cleavage energy, Wf and work of adhesion, Wad can be a conservative, but safe approximation to evaluate the strength of solid-state electrolytes instead of Gc." 근거: Athanasiou [120] (LLZO 응력장이 탄성) · Jokl [121] (G_c 는 W_f 의 단조 함수) · Yu [109] (LLZO Σ5 입계 모듈러스 50 % 감소).
- **`Fig. 5`** (p.8 · 모두 그림 안 [인쇄]) — 반투명 = 벌크 상한 · 진한 = 입계 하한.
  - Li₃PO₄ 0.32/0.17 · NZSP 0.39/0.20 · LLZO 0.56/0.23 · Li₂O 0.41/0.18 · Li₂S 0.24/0.13 · Na₂S 0.15/0.09.
  - Na₃PS₄ 0.11/0.06 · Li₃PS₄ 0.11/0.05 · **Li₆PS₅Cl 0.10/0.04** · Li₃YCl₆ 0.08/0.05 · LiCl 0.10/0.08 MPa√m.
  - 원문: "our model correctly captured the general trend of fracture toughness of SEs, with oxides ≫ sulfides > chlorides."
  - 원문: "Argyrodite Li₆PS₅Cl possesses the smallest fracture toughness of GBs, while Li₃YCl₆ shows the smallest bulk fracture toughness among all SEs considered."
  - 원문: "An anomaly to this trend is LiCl as it is difficult to identify GB models with work of adhesion, Wad smaller than the cleavage energy, Wf."
  - 스스로 인정한 한계: "Although using the computed cleavage energy, Wf to approximate the Gc tends to underestimate measured values of the KIc fracture toughness of SEs, it is still informative" (p.8).
- Li 필라멘트 연결 (추론 · p.8):
  - "Ning et al. [33] claimed that metal filaments can open the crack and penetrate through Li₆PS₅Cl SE. In light of this experimental observation, it can be expected that SEs whose GBs are weaker than that of Li₆PS₅Cl will be less resistant to the stress imparted by Li-metal filaments."
  - "chloride SEs, such as Li₃YCl₆, are expected to show poor electromechanical resistance toward Li-metal ingress."
  - 그런데 같은 표 (`Table S4`) 에서 **Li₆PS₅Cl 입계 하한 (0.038) 이 가장 낮다**. 'Li₆PS₅Cl 보다 약한 입계' 를 가진 계가 이 집합에 없으므로, 이 문장은 내용상 거의 공집합을 가리킨다 (판단).

### 5.7 논의 — 계면 상태와 전자 전도 (p.9)

- "In practice, these interfacial states may trap excess electrons, and can cause a sudden reduction of SE's bandgaps. Changes in bandgaps can have an immediate impact on the electronic conductivity of SEs." (p.9)
- 운반자 농도 · 결함 준위의 열적 이온화 · 전도도는 계산하지 않았다 → '영향' 은 추론이다.

### 5.8 결론 (p.9)

- "Twinning-type grain boundaries show low excess energy, indicating that they are representative of grain boundaries in polycrystalline SE materials."
- "The low work of adhesion of grain boundaries compared to the cleavage energy of bulk indicates that grain boundaries can be the source of crack initiation in polycrystalline solid electrolytes."
- "Both grain boundaries and surfaces introduce localized donor or acceptor states in the bandgap, which may contribute to local variations in electronic conductivities in solid electrolytes."
- "This analysis suggests that bulk properties alone are not sufficient for a complete assessment and engineering of solid electrolyte materials."

---

## 6. 기전 종합 — 계산한 것 · 추론한 것

| # | 주장 (원문) | 근거 | 종류 | 우리 판정 |
|---|---|---|---|---|
| 1 | 입계 W_ad < 벌크 W_f → 입계가 균열 시작점 | Table S3 · S4 · Fig. 1 | 에너지 비교 = **계산** · 균열 시작 = **추론** | 에너지 부등식은 맞다. 다만 W_f 는 최저 γ 면, W_ad 는 다른 면이라 비교 면이 다르다 (§10-①) · 균열 동역학 · 실험은 0 |
| 2 | 삼원계가 이원계보다 약하다 — 다원자 음이온의 유도 효과 | W_f 값 | 값 = 계산 · 원인 = **해석** | 결합 분석 없음 → 원인은 미검증 |
| 3 | S-rich 합성 → S-rich 입계 → W_ad ↑ (Li₂S 편석이 LiCl 보다 강함) | Table S3 S-rich/S-poor | 값 = 계산 · Li₂S 설명 = **해석** ("possibly") | 평균은 방향이 맞다 (0.74 vs 0.41). σ 서술 숫자는 표와 어긋난다 (§14-①) |
| 4 | Li 과잉 LLZO 입계 = 천연 Li 저장소 | σ 최저 모형이 Li · La · O 과잉 | **추론** | 근거가 σ 순서 하나뿐 |
| 5 | 압력이 큰 Ω 입계를 억제한다 (P·Ω) | 1 GPa × 1 Å | **산술 추정** | 산술은 맞다. SPS 압력을 'GPa 급' 으로 둔 전제는 의문 (§10-⑬) |
| 6 | 표면이 입계보다 gap 을 더 줄인다 | Fig. 3 | **계산 (PBE)** | 그림과 맞는다 |
| 7 | 틈새 상태는 국소화 → 전도 기여 작음 · 국소 분극 가능 | IPR (LLZO 만) | 계산 (1 계) + **추론** | 다른 10 상의 IPR 은 없다 |
| 8 | 계면 상태가 자유 전자 · 정공을 늘려 국소 전자 전도 ↑ → 금속 석출 | 띠틈 감소 | **추론** | 운반자 계산이 없다 |
| 9 | 아지로다이트 · 싸이오인산염은 Li 에 환원된다 | Fig. 4 정렬 | 계산 (범함수 미기재) + 문헌 일치 | 방향은 문헌과 같다 · NZSP 반례를 원문이 인정 |
| 10 | 입계 K_IC ≈ 벌크의 절반 · Li₆PS₅Cl 입계가 가장 약하다 | Table S4 · Fig. 5 | **추정** (DFT G_c + 문헌 E · E 50 % 가정) | 비 ≥ √2 가 가정에서 나온다 · Li₂S · Na₂S 는 가정과 다르게 계산됨 |
| 11 | LLZO K 0.56 ≈ 실측 0.60 ("excellent agreement") | 식 (2) | 추정 vs **실측 소환** | 부류가 다르다 · 실측 분포 0.44–1.63 |
| 12 | 비정질화 · 도핑이 강도를 올린다 | 문헌 | **추론** | 계산 없음 |
| 13 | 큰 Ω → 편석 에너지 ↓ · 이온 전도 방해 ↓ · 금속 석출 ↑ | Fig. 2 | **추측** ("Speculatively") | 계산 없음 |
| 14 | 쌍정이 다결정 입계를 대표한다 | σ 낮음 · 문헌 [73] | **가정 · 추론** | 일반 입계 (경사 · 고각) 와 비교한 적 없다 |

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 (위치만) | 차이 / 이유 |
|---|---|---|---|
| W_ad 의 정의 | **같은 상 쌍정 입계**를 떼는 일 = 2γ − σ (식 7 · 0 K · PBE) | W_ad 트랙 = **이종 계면 점착** (kb/projects/wad_* · db/properties/adhesion.json) | 이름만 같고 양이 다르다 → 이 논문 값은 'W_ad^GB' 로 따로 적는다. 우리 계면 W 와 같은 표 · 같은 줄에 두지 않는다 |
| Li₆PS₅Cl 표면 에너지 | 11 행 γ 0.22–0.66 J m⁻² · 화학량론 0.22 ({111}) · 0.34 ({010}) · 0.37 ({110}) · 슬랩 격자 고정 · 비화학량론은 μ 의존 | litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md 의 γ 대조 · 우리 γ 는 [D] 에 없음 | 종결 · μ · 무질서 배열 · 슬랩 두께를 맞추기 전에는 숫자 비교를 하지 않는다 |
| Li₆PS₅Cl E · ν | 22.1 GPa · 0.37 (**PBEsol 문헌** = Deng et al. 2016 · 이 논문 계산 아님) | our_dft_baseline.md 의 E_VRH (comp1) · db/properties/elastic.json | 크기는 거의 같다 (상대 비교). 범함수 (PBE vs PBEsol) · 무질서 배열 · 이완 방식이 달라 일치를 검증으로 쓰지 않는다 |
| 벌크 gap | HSE06 3.3 eV (Fig. 3 글자) · ΔE 는 PBE 차 · 벌크 PBE gap 은 미기재 | our_dft_baseline.md (PBE fixed-occ nscf) | 범함수가 다르다 → 직접 비교 금지. 우리 PBE 값이 더 작은 것은 방법 차이고, 'wide-gap' 수준으로만 비교한다 |
| 표면 · 입계 gap 감소 | Li₆PS₅Cl 표면 0 ~ ≈−1.85 · 입계 ≈+0.05 ~ ≈−0.85 eV (PBE · 판독) | 우리 표면 · 입계 전자구조 계산 없음 (벌크만) | 우리 값 없음 — 다음 계산 후보 (§7c) |
| Li 쪽 환원 | 표면 CBM 이 Li E_F 띠와 겹침 → Li 에 환원 (Fig. 4) | grand-potential 환원 한계 (our_dft_baseline.md 의 ESW 행 · 0 V vs Li 보다 위) | 방향은 같다 (둘 다 Li 와 직접 접촉 시 불안정). 축이 다르다 — 이 논문은 전자 준위 정렬, 우리는 상평형 열역학 |
| 산화 쪽 | VBM (이온화 에너지) 만 있고 산화 전위 · 분해 반응 없음 | ESW 산화 onset (S-limited) | 비교 불가 — 축이 다르다 |
| 이온 전도 | 계산 없음 · 큰 Ω 입계가 전도를 덜 방해할 것이라는 추측 (p.9) | MLIP-MD Ea · D (our_dft_baseline.md) | 비교 불가 |
| 'Cl-rich' 의 뜻 | S-poor = Cl-rich **μ 조건 (환경)** · 조성은 Li₆PS₅Cl 하나 | modelc = Cl 과잉 **조성** | 같은 말 · 다른 양 → 우리 Cl-rich 조성과 섞지 않는다 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **계산 층 (이 논문 · PBE · 0 K)**: Li₆PS₅Cl 쌍정 입계의 W_ad 최소 0.11 J m⁻² 는 벽개 W_f 0.43 J m⁻² 의 26 % 다 (Table S4). 같은 면에서 보면 {111} 입계가 {111} 벽개의 25 % 다.
- **추정 층**: 식 (2) 에 문헌 E (PBEsol 22.1 GPa) 를 넣으면 K_IC 0.038 (입계 · E 50 % 감소 가정) ~ 0.105 (벌크) MPa√m. 실측 Li₆PS₅Cl K_IC 와의 비교는 원문에 없다.
- **해석 층 (저자)**: 입계 우선 균열 · S-rich 합성이 입계를 강화 · 계면 상태가 전자 누설을 키울 수 있음.
- **우리 층**: Li₆PS₅Cl 입계 · 표면의 우리 계산값은 없다 → 이 논문 값을 우리 값처럼 쓰지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
1. 우리 배열 (comp1 · modelc) 로 Li₆PS₅Cl {111} · {110} · {010} 화학량론 쌍정을 다시 만들어, 같은 면 W_ad/2γ(hkl) 과 W_f 를 낸다. 무질서 배열 몇 개로 산포를 본다.
2. modelc (Cl 과잉 조성) 에서 같은 계산을 해 'Cl 조성 → 입계 강도' 를 본다. 이 논문의 μ 조건 'Cl-rich' 와는 다른 축이다.
3. 큰 입계 셀 (수백 ~ 천 원자) 은 MLIP 로 Σ-면 (면내 이동) 을 DFT 수준으로 훑는다. 이 논문의 Ewald 대리 탐색을 검증하는 셈이다.
4. 입계 · 표면 틈새 상태를 HSE06 + IPR 로 본다. 이 논문은 아지로다이트 IPR 이 없다.
5. 같은 셀에서 탄성 상수를 직접 계산해 '입계 E 50 % 감소' 가정을 Li₆PS₅Cl 에서 시험한다.

---

## 8. DFT / 계산 방법 ★

- **code / version**: VASP 6.3.0 (p.10).
- **functional + vdW**: PBE-GGA [131]. vdW 보정은 원문에 없다. DOS 는 "Except for the calculations of the density of states" 라 범함수 [미확인]. HSE06 은 벌크 gap (Fig. 3) 과 LLZO (001) Zr 종결 표면 1 개에 썼다 (p.5).
- **pseudo / PAW**: PAW (Blöchl [133] · Kresse–Joubert [134]). 원자가 배치 [미확인].
- **k-points / ecut / supercell / nat**: Γ-centred 'dense' (5 meV/atom 기준 · 숫자 [미확인]) · 520 eV · 진공 ≥15 Å · 슬랩 두께 [미확인] · 원자 수 80–924 (Table S3 식 · 슬랩/입계 구분 미기재).
- **DFT+U**: 원문에 없음 (Zr · Y · La 는 d⁰).
- **AIMD / MLIP**: 없음.
- **무질서 처리**: β-Li₃PS₄ · Li₃YCl₆ · Li₆PS₅Cl · NZSP 가 'disordered' (Table S1). Li₃YCl₆ 은 "several Li/Vacancy orderings to be metastable" (SI p.12) 이라고만 적었다. 나머지의 배열 방법 (SQS · 열거 · Ewald 최저 등) 은 [미확인]. 단일 배열로 보인다.
- **이완**: 원자 전부 · 입계는 z 축 · 슬랩 격자는 벌크 고정. 수렴은 10⁻⁵ eV · 0.01 eV Å⁻¹.
- **μ**: 상도 꼭짓점 (SI §S8).
- **입계 사전 탐색**: Ewald (pymatgen) 40 × 40 (τx, τy) · τz 고정.
- **특이사항**: 화학량론 W_f 는 최저 γ 화학량론 면 하나에서 정했다. E_f 의 Boltzmann T 는 합성 T (이원계는 273 K) 다.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1 | 12 상 입계의 W_ad (반지름) · Boltzmann 확률 (폭) · W_f (초록 호) 극좌표. (a) 산화물 · 인산염 (눈금 2.0), (b) 황화물 · 싸이오인산염 (1.0), (c) LiCl · 아지로다이트 (1.0) · Li₃YCl₆ (0.5). σ 최저 모형만 그렸다. 판독: LLZO 최장 ≈1.6 · Li₆PS₅Cl 막대 ≈0.1–0.75 · 초록 ≈0.43 | 'W_ad^GB < W_f' 의 그림 근거. 값은 Table S3 를 쓴다. 이원계의 넓은 부채꼴은 σ ≈ 0 의사-입계라는 점에 주의 (§10-④) |
| 1a | 산화물 · 인산염: LLZO 초록 ≈1.8 · NZSP ≈1.45 · Li₃PO₄ ≈0.9 · Li₂O ≈1.0 (막대가 테 2.0 까지) | LLZO 막대 ≈1.6 > Table S3 최대 1.30 (§14-③) |
| 1b | 황화물: Li₂S 초록 ≈0.65 · Li₃PS₄ ≈0.4 · Na₃PS₄ ≈0.4 · Na₂S ≈0.5 · Li₂S · Na₂S 막대가 테 1.0 까지 | 분해 산물 Li₂S 와 SE 의 강도 대비 |
| 1c | LiCl 초록 ≈0.17 · **Li₆PS₅Cl ≈0.43** · Li₃YCl₆ ≈0.14 · 범례 그림 (Cleavage Energy · Probability · Work of adhesion) | Li₆PS₅Cl 입계 강도 분포의 개관 |
| 2 | 입계 초과 부피 Ω (Å) vs σ. 7 상 · 이원계는 빠짐. LLZO · NZSP 는 같은 기호 · r_Li ≈1.5 · r_Na ≈1.8 Å 선. Li₆PS₅Cl 7 점 Ω 0.72–1.60 · σ 0.18–0.40 | 압력 항 P·Ω 크기 감 (1 GPa × 1 Å = 0.1 J m⁻²) · 황화물 입계가 '헐겁다'는 정성 근거 |
| 3 | 11 상 표면 (파랑) · 입계 (주황) 의 PBE gap 변화 바이올린 + 벌크 HSE06 gap 글자. Li₆PS₅Cl 3.3 eV · 표면 0 ~ −1.85 · 입계 +0.05 ~ −0.85 [판독] | 아지로다이트 표면 · 입계 전자구조의 문헌 기준 (PBE 차라는 점 표기) |
| 4 | 표면 CBM/VBM 의 진공 준위 기준 정렬 vs Li (−2.7 ~ −3.2 eV) · Na (−2.5 ~ −2.9 eV) E_F 띠. Li₆PS₅Cl CBM ≈−2.7 ~ −3.7 [판독] | 혁주 계면 · CEI 띠 정렬의 참고 · 범함수 미기재라 정량 사용은 보류 |
| 5 | 추정 K_IC 막대 (반투명 = 벌크 상한 · 진한 = 입계 하한) 11 상 · 전부 [인쇄]. Li₆PS₅Cl 0.10/0.04 | DEM 결합 강도 · 파괴 응력 범위의 '하한쪽' 참고 · 실측과 같은 줄 금지 |
| S1 | {012} γ-Li₃PO₄ 입계의 Σ 초곡면: (a) Ewald (에너지 눈금 없음) · (b) DFT (≈0.5–7 meV/atom) · τx 주기 ≈0.5 | 우리 계면 · 입계 이동 탐색에서 Ewald/MLIP 사전 탐색의 선례 (검증은 1 사례) |
| S2 | γ-Li₃PO₄ (012) 336 슬랩 vs {012} 입계 Ewald 에너지 · 기울기 ≈1.9 · 최저점 분리 (0,0) → (0.044, 0.093) | '슬랩 최저 → 입계 최저' 경험칙의 근거 (1 계) |
| S3 | Wulff: LiCl (100) · Li₂O · Li₂S · Na₂S (111) · β/α-Na₃PS₄ | 분해 산물 입자 형상 · DEM 입자 형상 참고 |
| S4 | Wulff: Li₃PS₄ · Li₃PO₄ · LLZO · NZSP · **Li₆PS₅Cl S-rich / Cl-rich** | Li₆PS₅Cl 노출 면 후보 ({111} · {02̄1} · {130} · {010} · {110} · {11̄1}) |
| S5 | Wulff: Li₃YCl₆ (001) · (201) 바늘꼴 | — |
| S6 | γ vs σ + W_ad = 0 · W_ad = γ 선. **화학량론 모형만** (Li₆PS₅Cl 3 점 = {111} · {010} · {110}) | 같은 면 W_ad 위치를 한눈에 · 우리 값 겹쳐 그리기 좋은 틀 |
| S7 | Li–Y–Cl 상도 (Li₃YCl₆ 를 안정으로 가정) · 평형상 LiCl · YCl₃ · Cl₂ · Y | μ 기준점 잡는 법 (우리 혁주 계면 계산의 μ 관례 참고) |
| S8 | 벌크 LLZO DOS + IPR: gap ≈5.85 eV · IPR ≲10⁻¹·⁵ | IPR 플롯 양식 |
| S9 | LLZO (001) Zr 종결 표면 DOS + IPR: 차 있는 틈새 상태 6 개 (−1.15 ~ 0 eV) · 빈 상태 ≈1.83 eV · IPR ≈0.15–0.5 | 국소 틈새 상태 판정 예 |
| S10 | LLZO {001} 입계 DOS + IPR: VB 꼬리 IPR ≈0.4–0.5 · CB 시작 ≈4.55 eV · gap ≈4.5 eV | 입계 vs 표면 비교 예 |
| S11 | 9 상 ΔE_gap vs γ/σ (표면 ▼ · 입계 ▲). **Li₆PS₅Cl · Li₃YCl₆ 없음** | '고에너지 결함 → 큰 gap 감소' 경향 · 아지로다이트는 우리가 채울 빈칸 |
| Table S1 | 12 상 ICSD · 공간군 · 무질서 · Miller 수 · 모형 수 (합 292) | 대상 정의 · Li₆PS₅Cl ICSD 259200 |
| Table S2 | 합성법 · 합성 T · Boltzmann T | 모집단 가중의 T 근거 |
| Table S3 | 88 행 σ · γ · W_ad · 화학량론 (Li₆PS₅Cl 11 행) | **이 논문의 정본 수치** — 우리 대조는 이 표로 |
| Table S4 | W_ad^min/W_f · E · ν (출처 범함수) · K_IC 하한/상한 | K_IC 추정의 입력 전부 · Li₂S · Na₂S 행 주의 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **'입계가 벌크보다 약하다' 의 비교 면이 다르다.** W_f = 2γ_min 은 가장 쉬운 벽개 면 하나의 값이고, W_ad 는 각 입계 면의 값이다. 같은 면이라면 W_ad/2γ(hkl) = 1 − σ/2γ(hkl) 이어서, σ > 0 인 모든 입계는 정의상 그 면의 벽개보다 약하다. 정보가 담기는 쪽은 'W_ad^min < W_f' (다른 면끼리) 인데, 그러면 W_f 보다 큰 W_ad 를 가진 입계도 많다 (Li₆PS₅Cl 11 개 중 7 개).
2. **K_IC 하한의 가정.** LLZO Σ5 입계에서 얻은 '모듈러스 50 % 감소' (Yu & Siegel) 를 황화물 · 염화물 · 이원계 전부에 그대로 적용했다. 그 결과 상한/하한 ≥ √2 × √(W_f/W_ad^min) 가 **가정으로 박혀** "bulks is approximately twice that of GBs" (p.8) 가 반쯤 자기 실현적이다. 게다가 Li₂S · Na₂S 하한은 그 가정 없이 계산된 값이다 (§14-⑥).
3. **범함수 혼용.** γ · σ · W 는 PBE (vdW 없음) 인데 E · ν 는 PBEsol · PBE · vdW-DF · 실험이 섞여 있다. 같은 식 (2) 안에서 계마다 범함수가 다르다. 판단: PBE 가 표면 에너지를 낮게 주는 경향은 일반적으로 알려져 있다 — 원문은 이 점을 논하지 않는다.
4. **고대칭 이원계의 '의사-입계'** (우리 판단 · 원문 언급 없음). 암염 · 역형석 (Fm3̄m) 에서 ⟨100⟩ · ⟨110⟩ 둘레 180° 회전은 점군 대칭 조작이다. 그래서 {100} · {110} '쌍정' 은 벌크와 같은 배열일 가능성이 크다. 실제로 σ 가 −0.07 ~ +0.04 이고 W_ad ≈ 2γ 다 (Li₂O {100} 2.40 ≈ 2×1.21 · LiCl {100} 0.24 vs 2×0.08). Fig. S11 에서도 Li₂O {100}·{110} 의 ΔE ≈ 0 이다. 이 모형들이 Boltzmann 가중에서 가장 큰 폭을 받아 Fig. 1 이원계 부채꼴을 지배하고, LiCl 의 '이상' (W_ad^min > W_f) 도 같은 데서 나온다고 보인다.
5. **모집단 가중이 원자당이다.** E_f = σ·2S/N_atom 이라 같은 σ 라도 셀이 클수록 E_f 가 작아져 가중이 커진다. 물리적 입계 분포 가중이라면 면적당 에너지 × 입계 면적 (또는 사이트당) 이어야 한다. 이원계 T = 273 K 는 근거가 없다. 'T 에 둔감' 의 근거는 LLZO {001} 하나다.
6. **쌍정만 다룬다.** θ = 180° · pure twist 만 계산했다. "representative" 주장의 근거는 저지수 쌍정이 낮은 에너지라는 문헌 [73] 뿐이고, 경사 · 일반 고각 입계와 비교한 적이 없다. CSL Σ 표기도 없다.
7. **Ewald 대리 탐색의 검증이 1 사례다** ({012} γ-Li₃PO₄). (a) 판넬에는 에너지 눈금조차 없다. 다원자 음이온 · 무질서 황화물에서 Ewald 최저가 DFT 최저인지는 보여주지 않았다.
8. **무질서 상의 배열 방법이 없다** (Li₆PS₅Cl · β-Li₃PS₄ · Li₃YCl₆ · NZSP). Li₆PS₅Cl 의 S/Cl 자리 무질서는 표면 종결 · γ 를 바꿀 수 있는데, 배열 산포가 보고되지 않았다.
9. **수렴 정보가 부족하다.** 슬랩 두께 · k 격자 숫자 · 입계 셀 길이 수렴이 없다. 음의 σ 7 행 (−0.07 ~ −0.01) 은 설명이 없다 — 판단으로는 슬랩 (격자 고정) 과 입계 (z 이완) 의 이완 조건 차이 또는 수치 잡음으로 보인다.
10. **전자 결론은 추론이다.** 띠틈 변화는 PBE 차이고, HSE06 은 표면 1 개뿐, IPR 은 LLZO 만 있다. 운반자 농도 · 전도도 · 결함 준위의 전이 준위 계산이 없어서, "possibly increase locally the availability of free electrons and holes" 는 계산 결과가 아니다.
11. **띠 정렬 (Fig. 4) 의 범함수 · 절차가 미기재**다. NZSP 의 반례를 저자 스스로 인정했다 — 정렬만으로 환원 안정을 판정하기 어렵다.
12. **표와 그림의 모형 집합이 서로 다르고, 무엇이 빠졌는지 설명이 없다.** Fig. 1 은 "tabulated in Section S6" 이라는데 Table S3 에 없는 값이 보인다. Fig. 2 에는 Table S3 의 일부만 있다. Fig. S6 은 화학량론만, Fig. S11 은 Li₆PS₅Cl · Li₃YCl₆ 이 없다.
13. **'SPS 는 GPa 급 압력'** (p.4) 은 판단상 일반적인 SPS 조건 (수십 MPa 급) 과 맞지 않는다. 원문에 근거 인용이 없다. 압력 억제 논리의 크기 추정이 그만큼 과장될 수 있다.
14. **탄성 에너지 비교 (γ_s = ⅔ΩG) 를 재현할 수 없다.** G 값을 적지 않았고, Table S4 의 E · ν 로 등방 G 를 잡으면 '2–3 배' 가 아니라 4–7 배가 나온다 (§14-⑧).
15. **LLZO 의 K_IC 일치는 우연의 범위 안이다.** 0.56 vs 0.60 의 일치를 "excellent" 라 했지만, 같은 단락이 실측 0.44–1.63 의 산포를 적는다. 그 단락의 결론 "lower bound" 와도 긴장이 있다 (벌크 상한값이 실측과 맞는다는 말과 입계가 하한을 정한다는 말이 같이 있다).

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

- **무엇**: 표면 에너지 · 입계 초과 에너지 · W_ad · W_f · E_f (식 3–7) · Ω (식 1) · Boltzmann 가중 · Wulff 형상 · PBE gap 차 바이올린 · DOS/PDOS (LLZO) · IPR · 진공 준위 띠 정렬 · Griffith 식 K_IC (식 2) · 파괴 응력 식.
- **도구**: Ewald 는 pymatgen ([71]). 상도 · Wulff · 플롯 도구는 [미확인]. 자료는 GitHub `caneparesearch/project_grainboundary` 에 공개돼 있다.
- **수치화 · 플롯 · 기록 방식**: 극좌표 부채꼴 (반지름 = W_ad · 폭 = 확률) · 바이올린 (가로줄 = 개별 모형) · 막대 정렬도 · 막대 K_IC (반투명/진한 2 층) · SI 표에 σ · γ · W_ad 를 소수 둘째 자리까지.
- **우리가 한 것** (이 digest):
  - Table S3 → W_ad = 2γ − σ 검산 (25 행).
  - W_f = 2γ_min 검산 (12 상).
  - Table S4 → 식 (2) 재계산 (24 값).
  - Li₆PS₅Cl 식의 원자 수 · 과부족 산출.
  - Fig. 1 · 2 · 3 · 4 · S1 · S2 · S6 · S8–S11 판독 (오차 표기).
  - Fig. S6 · S11 점과 Table S3 행의 짝짓기.

---

## 12. 적용 인사이트 ★

① **DEM 결합 입자 (트랙 ②)**: '입계 결합 강도 / 입자 내부 강도' 비의 문헌 경계를 준다.
   - **에너지 비** (【DFT-W_f】【DFT-W_ad^GB】 · PBE · 0 K · 쌍정): Li₆PS₅Cl W_ad^min/W_f = **0.26** · 같은 면 ({111}) **0.25** (§3a-1). 【카드 산술 · Table S3】 S-rich 입계 W_ad 평균은 0.74 · S-poor 는 0.41 J m⁻² 다. W_f (0.43) 이상이거나 그와 비슷한 입계가 11 개 중 7 개다. → 입계 결합이 입자 안보다 약한 쪽 끝은 0.25 배이고, 강한 입계는 벽개를 넘는다. 경계는 '0.25 ~ >1' 이다.
   - **강도 (K) 로 옮기면 √ 가 붙는다** [카드 산술]. E 가 같다면 K 비 = √0.26 = 0.51 이다. 원문 가정 (입계 E × 0.5) 까지 넣으면 0.038/0.105 = **0.36** = √(0.5 × 0.11/0.43) 이다.
   - 쓰는 범위: DEM 결합 강도 비 매개변수의 '추정 부류' 문헌 경계로만 쓴다. 실측 G_c · K_IC 와 같은 줄에 두지 않는다.
   - **파괴 응력 크기 감** (가정 명시): ζ_c = K_Ic/√(Y a) (p.8) 에 **우리가** Y = π · a = 1 µm 를 넣으면 입계 ≈21 MPa · 벌크 ≈59 MPa 다. a = 10 µm 면 ≈6.8 · ≈18.7 MPa 다 [카드 산술 · Y · a 는 원문에 없는 우리 가정]. 결함 크기에 √ 로 변하므로 DEM 입력값이 아니라 크기 비교용이다.

② **W_ad 트랙 (트랙 ①)**
   - 식 (7) 의 '(1/2S)[2E_slab − E_GB]' 꼴은 μ 가 상쇄된다. 우리 계면 점착 계산에서 정의를 점검할 때 같은 논리를 쓸 수 있다 (비화학량론 종결이어도 분리 일은 μ 무관).
   - 같은 상 입계의 W_ad^GB 는 이종 계면 점착과 **양이 다르다**. 우리 표에는 별도 열로만 둔다.
   - 같은 SE 의 W_f (Li₆PS₅Cl 0.43 · PBE) 는 '계면이 먼저 떨어지나, SE 안이 먼저 깨지나' 를 가를 때 비교 기준의 후보다. 다만 범함수 · 종결 · 셀을 맞춘 **우리 값으로 다시 내야** 한다.

③ **우리 DFT 기준선 (트랙 ③)**
   - Li₆PS₅Cl 화학량론 γ 3 면 ({111} 0.22 · {010} 0.34 · {110} 0.37 J m⁻²) 은 μ 와 무관해서 문헌 대조의 가장 깨끗한 점이다.
   - 비화학량론 8 행은 μ · 종결을 맞추지 않으면 비교하지 않는다.
   - E 22.1 GPa · ν 0.37 은 이 논문이 계산한 값이 아니다 — Deng et al. 2016 (SI ref 20) 의 PBEsol 값이다.

④ **Ewald 사전 탐색 → MLIP 로 바꿔 쓰기**
   - 이 논문은 큰 입계 셀의 면내 이동을 Ewald 로 훑고 최저 하나만 DFT 로 풀었다 (SI §S3). 검증 사례는 1 개뿐이다 (Fig. S1).
   - 우리는 MLIP (UMA) 로 같은 40 × 40 격자를 훑을 수 있다. 정전 근사보다 나은 사전 탐색이 되지만, 우리 MLIP 의 계면 에너지 정확도를 DFT 몇 점으로 먼저 확인해야 한다.

⑤ **전자 누설 축**
   - 아지로다이트는 입계보다 **표면**에서 gap 이 더 줄어든다 (PBE · 판독 ≈1.85 vs ≈0.85 eV). 기공 · 균열 표면이 전자 쪽 약점일 수 있다는 정성 근거다.
   - 표면 CBM 이 Li E_F 띠와 겹친다는 정렬 결과 (Fig. 4) 는 우리 환원 한계 (상평형 축) 와 방향이 같다. 그러나 축이 달라서 '같은 결론' 으로 합치지 않는다.

⑥ **분해 산물 복합체 논리**
   - 원문 스스로 경고한다: Li₂S (W_f 0.66) · Li₃P (1.0 · 문헌 [99]) 가 Li₃PS₄ (0.40) 보다 질기다고 해서 '복합체가 질겨진다' 고 말하면 틀린다 (p.7 · weakest link).
   - 우리 계면 · 분해층 논의에서도 같은 규율을 쓴다.

---

## 13. 인용 가능 문장

### 13a. 원문 그대로 (영어 · 쪽 표기)

| # | 원문 (쪽) | 종류 | 인용할 때 |
|---|---|---|---|
| 1 | "It is found that the energy required to mechanically "separate" grain boundaries can be significantly lower than in the bulk region of materials, which can trigger preferential cracking of solid electrolyte particles in the grain boundary regions." (p.1) | 계산 + 추론 | '0 K PBE 쌍정 입계 · W_ad^min vs W_f' 를 붙인다 |
| 2 | "Extended defects of solid electrolytes introduce new electronic interfacial states within bandgaps of solid electrolytes. These states alter and possibly increase locally the availability of free electrons and holes in solid electrolytes." (p.1) | 계산 (상태) + 추론 (운반자) | 운반자 계산이 없다는 점을 같이 적는다 |
| 3 | "However, this criterion is not strictly applicable to polycrystalline SEs, where Li filament propagation is still observed." (p.1) | 문헌 요약 | 동기 서술용 |
| 4 | "All slab models are charge-neutral and symmetric and do not present intrinsic electrical dipole moments." (p.2) | 방법 | 슬랩 규칙 |
| 5 | "To circumvent this limitation, only representative surface models carrying the lowest classical Ewald energy were selected for subsequent GB construction." (p.3) | 방법 | Ewald 선별의 한계와 함께 |
| 6 | "Wf is twice the surface energy, γ of the stochiometric surface with the lowest γ (i.e., the most stable surface cut)." (p.3) | 정의 | W_f 정의 |
| 7 | "in Li2S, the work of adhesion, Wad can be as low as 28% (≈0.2 J m−2) of its Wf (≈0.7 J m−2)." (p.3) | 계산 | Li₆PS₅Cl 은 0.26 (Table S4) 이 더 낮다 |
| 8 | "This trend is explained by the inductive effects of the polyanionic moieties that weaken the Li(Na)–O(S) bonds." (p.3) | 해석 | 결합 분석이 없다 — '저자 해석' 표지 |
| 9 | "Remarkably, the surface energies of Argyrodite SEs sit in between that of Li2S, LiCl, and Li3PS4 in agreement with ref. [86]." (p.4) | 계산 + 문헌 일치 | 범위 겹침 수준 (§5.2) |
| 10 | "We also found that the S-rich GBs have higher work of adhesion, Wad compared with S–poor grain boundaries, possibly due to segregated Li2S being "stronger" than LiCl in S–poor GBs." (p.4) | 계산 + 해석 | 평균 0.74 vs 0.41 (우리 산술) · Li₂S 편석 설명은 해석 |
| 11 | "This observation suggests that the mechanical stability of argyrodite particles can be controlled by appropriate synthesis conditions, and the mechanical stability of GB can be achieved with excess sulfur in the synthesis environment." (p.4) | 제안 | 실험 검증 0 |
| 12 | "Overall, it appears that the GBs with large excess volumes tend to have high excess energy." (p.4) | 관측 서술 | 계를 섞으면 반대 경향 (§14-⑨) |
| 13 | "In general, compared to GB models, the surfaces of SEs show a greater decrease in bandgaps from the respective bulk structures." (p.5) | 계산 (PBE) | Fig. 3 과 맞는다 |
| 14 | "The electronic structures of sulfides and thiophosphate materials appear less sensitive to the introduction of GB and surface defects compared to oxides and phosphates." (p.5) | 계산 (PBE) | 황화물 쪽 근거 |
| 15 | "Unsurprisingly, the bandgap drop of surfaces and GBs of argyrodites lie between LiCl and Li3PS4." (p.5) | 계산 (PBE) | Li₆PS₅Cl 은 Fig. S11 에 없다 |
| 16 | "In contrast, deep defect levels that appear farther away from the band edges will form localized states that will negligibly affect the electronic conductivity of SEs." (p.5) | 해석 | 전도도 계산 없음 |
| 17 | "However, localized states may not contribute to electronic conductivity, but may promote local polarizations if localized states are near the surfaces of SEs." (p.5) | 해석 | IPR 은 LLZO 만 |
| 18 | "Thiophosphates, chlorides, and as a mixture of chloride, thiophosphate, and sulfide, argyrodites are likely to be reduced by metallic Li." (p.6) | 계산 (정렬) + 문헌 | 정렬 범함수 미기재 |
| 19 | "NaSICON is thermodynamically unstable against Na metal, which Figure 4 does not correctly capture." (p.6–7) | 한계 (자인) | 띠 정렬 방법의 한계 |
| 20 | "this is probably incorrect as "the fracture toughness of the composite" will depend on the weakest link" (p.7) | 해석 · 규율 | 분해층 논의에 |
| 21 | "A simulation study on Al2O3 suggested that intergranular fracture is preferred when Rpp < 0.5." (p.7) | 문헌 기준 | SE 에 그대로 적용한 근거는 없음 |
| 22 | "It is also possible that the active metal (Li or Na) penetrates the SEs simultaneously as the crack propagates, which is different from the current assumption of this work envisaging the propagation of the crack front before the metal ingress." (p.7) | 한계 (가정) | 동시 침투 기전은 범위 밖 |
| 23 | "In most derivations of Equation (2), √(1 − ν²) is omitted, as this value typically approaches unity." (p.7) | 방법 | 실제 계산에는 이 항이 들어갔다 (재계산) |
| 24 | "Therefore, thermodynamically stable GB (twin-type) set a lower bound on the spread of expected fracture toughness, KIc." (p.7) | 해석 | 추정 부류 |
| 25 | "Solid bars in Figure 5 show an estimated lower limit of fracture toughness using the weakest GB model (see Figure 1) of each SE, where the critical energy release rates, Gcs of Equation (2) are estimated by the minimum value of work of adhesion, Wad while assuming a 50% reduction of the SE Young's modulus." (p.8) | 방법 · 가정 | Li₂S · Na₂S 는 이 규칙대로 계산되지 않음 (§14-⑥) |
| 26 | "Although using the computed cleavage energy, Wf to approximate the Gc tends to underestimate measured values of the KIc fracture toughness of SEs, it is still informative to extend the estimation of KIc to all the SE materials investigated in this work." (p.8) | 한계 (자인) | K_IC 인용 때 같이 |
| 27 | "Argyrodite Li6PS5Cl possesses the smallest fracture toughness of GBs, while Li3YCl6 shows the smallest bulk fracture toughness among all SEs considered." (p.8) | 추정 결과 | '이 12 상 · 이 가정 안' 의 순위 |
| 28 | "In general, the fracture toughness of bulks is approximately twice that of GBs." (p.8) | 추정 결과 | E × 0.5 가정이 비를 키운다 (§10-②) |
| 29 | "From this perspective, linear-elastic measures of cleavage energy, Wf and work of adhesion, Wad can be a conservative, but safe approximation to evaluate the strength of solid-state electrolytes instead of Gc." (p.8) | 해석 | — |
| 30 | "Speculatively, the large excess volumes observed for halide and thiophosphate SEs might be the reason that their GBs do not largely affect the ionic conductivity of these SEs. However, the large excess volume may also facilitate metal deposition." (p.9) | 추측 | 이온 전도 계산 0 |
| 31 | "There is not a simple relationship between grain boundary energy and excess volume." (p.9) | 결론 | p.4 서술과 함께 볼 것 |
| 32 | "Both grain boundaries and surfaces introduce localized donor or acceptor states in the bandgap, which may contribute to local variations in electronic conductivities in solid electrolytes." (p.9) | 결론 (추론 포함) | — |
| 33 | "Here, we only explore the case that θ = 180°, which ensures that there is no area mismatch between the grains." (SI p.3) | 방법 · 한계 | 쌍정만 |
| 34 | "Using a fixed τz we found the optimal in-plane translation by searching through a dense grid (40 × 40 mesh of [τx, τy]), and calculated Σ-surface using the electrostatic Ewald energy of each GB model." (SI p.4) | 방법 | — |
| 35 | "From our calculation, most of GBs possess relatively low excess energy (< 50 meV/atom) compared to their respective bulk" (SI p.5) | 계산 | — |
| 36 | "Note that the relative distribution of GBs is insensitive to the synthesis temperature." (SI p.8) | 주장 | 근거는 LLZO {001} 하나 |
| 37 | "Figure S11 shows that high-energy (least stable) GBs and surfaces tend to show larger bandgap changes." (SI p.15) | 관측 | Li₃PO₄ 입계는 비단조 |

### 13b. 우리 표기의 영문 초안 (방어 가능한 한 줄)
- "In PBE twin-type grain-boundary models (0 K), Xie et al. report a minimum GB work of separation of 0.11 J m⁻² for Li₆PS₅Cl, i.e. 26 % of its computed cleavage energy (0.43 J m⁻²) [Xie 2024, Table S4]."
- "Their Li₆PS₅Cl fracture toughness of 0.038 (GB) – 0.105 (bulk) MPa√m is an estimate from Griffith's relation with literature PBEsol elastic constants and an assumed 50 % modulus reduction at GBs, not a measurement."
- "In the same dataset, Li₆PS₅Cl surfaces lower the PBE gap by up to ≈1.9 eV and GBs by ≲0.9 eV (figure-read, Fig. 3), less than in oxides such as LLZO."
- "Vacuum-aligned surface CBMs of Li₆PS₅Cl fall within or below the Li Fermi-level window (figure-read, Fig. 4), consistent with reductive instability against Li metal."

---

## 14. 주의 / 한계 (인용 규율)

### 14a. 원문 내부 불일치 (확인한 산술과 함께)

① **Li₆PS₅Cl σ 의 S-rich/S-poor 예시 (p.4) ↔ Table S3**
   - 본문: 비화학량론 {11̄1} 입계의 σ 가 S-rich 환경 ≈0.23, S-poor 환경 ≈0.57 J m⁻².
   - Table S3: {11̄1} S-poor 0.21 · {11̄1} S-rich 0.33. 값 0.23 은 {130} S-rich 행이고, **0.57 은 어느 행에도 없다** (가장 가까운 값은 {320} S-poor 0.54).
   - 같은 {11̄1} 짝에서는 S-rich σ 가 더 크다 (0.33 > 0.21) — 본문 방향과 반대다. 다만 표의 두 {11̄1} 은 식이 다른 별개 모형이라, 본문의 '같은 입계를 두 μ 에서' 와 같은 비교가 아닐 수 있다. 본문 예시는 표로 재현할 수 없다.
   - 평균 σ [카드 산술]: S-rich (0.33 + 0.23 + 0.30)/3 = 0.287 vs S-poor 1.63/5 = 0.326. 'significantly lower' 보다 작은 차이다.
   - 같은 문장 "in an S-rich condition is ≈0.23 J m−2 in an S-rich environment" 은 조건을 두 번 적었다 (문장 오류).

② **LLZO '{11̄1}' 최저 σ 입계 (p.4) ↔ Table S3 {001}**
   - 본문 조성 28 Li₇La₃Zr₂O₁₂ + 2 La₂O₃ + 14 Li₂O 를 풀면 [카드 산술]: Li 28×7 + 14×2 = 224 · La 28×3 + 2×2 = 88 · Zr 56 · O 28×12 + 2×3 + 14 = 356.
   - 이는 Table S3 **{001}** 행의 식 Li₂₂₄La₈₈Zr₅₆O₃₅₆ (σ 0.63 · False) 과 정확히 같다. Table S3 에는 LLZO {11̄1} 행이 없다.
   - 본문 "a stochiometric Zr-terminated {001} GB of LLZO has the largest σ (1.4 J m−2)" 도 확인할 수 없다. 표의 {001} 은 비화학량론 (False) · σ 0.63 이고, LLZO σ 최대는 0.91 ({301}) 이다.
   - 어느 Miller 표기가 맞는지 판정할 수 없다 [미확인].

③ **LLZO W_ad: Fig. 1a · 본문 ↔ Table S3**
   - Table S3 의 LLZO W_ad 는 0.61–1.30 이다.
   - 본문 "Zr terminated surfaces (1.5–1.7 J m−2)" 와 Fig. 1a 의 가장 긴 LLZO 막대 ≈1.6 [판독 ±0.15] 은 표 범위를 넘는다.
   - Fig. 1 설명은 "The data graphed in this figure is tabulated in Section S6" 이지만, 표 제목은 "representative surfaces and grain boundaries" 다. 표에 일부만 실린 것으로 보인다.

④ **NZSP 범위 (p.4) ↔ Table S3**
   - 본문: σ 비화학량론 0.9–1.5 · 화학량론 0.1–0.5 · γ 0.9–1.5 · W_ad 0.9–1.8.
   - 표: 비화학량론 {110} σ 0.12 (범위 밖) · 화학량론 {100} σ 0.93 (범위 밖) · γ 0.73–1.29 · W_ad 0.79–1.66.
   - 본문 범위가 표의 행 전체와 맞지 않는다.

⑤ **LLZO W_ad 의 위치 (p.7) ↔ Table S3/S4**
   - 본문: LLZO 입계 W_ad 는 "systematically larger than sulfides and chloride SEs … but smaller than Li₂O, Li₃PO₄, and NaSICON".
   - W_ad^min 으로 보면 LLZO 0.61 > Li₃PO₄ 0.54 > Li₂O 0.39 (Table S4) 로 반대다.
   - 최대값 (LLZO 1.30 < Li₃PO₄ 1.58 · NZSP 1.66 · Li₂O 2.40) 으로만 성립한다. 'systematically' 는 표로 지지되지 않는다.

⑥ **Li₂S · Na₂S 입계 K_IC 하한 (Table S4 · Fig. 5) ↔ 방법 서술 (p.8 · SI p.16 '50 % reduction')** [카드 산술 · 식 (2)]
   - Li₂S (E 81.6 · ν 0.19 · W_ad^min 0.19): E × 0.5 로 계산하면 √(40.8e9 × 0.19/0.9639) = **0.090** MPa√m 다. E 를 그대로 쓰면 0.127 = 인쇄값이다.
   - Na₂S (46.2 · 0.25 · 0.17): E × 0.5 → **0.065**, E 그대로 → 0.092 ≈ 인쇄값 0.090.
   - 나머지 10 상은 E × 0.5 로 인쇄값이 재현된다 (§3a-2).
   - 결론: 이 두 행은 50 % 감소 없이 계산된 것으로 보인다. Fig. 5 막대 (0.13 · 0.09) 도 같다. 원문이 밝힌 규칙대로라면 Li₂S 0.09 · Na₂S 0.065 다.

⑦ **IPR 정의 (p.5 · SI 식 (1)) ↔ 극한값 서술** [카드 산술]
   - 식 IPR = N Σp_i² / (Σp_i)² 로는 한 자리에 몰린 상태가 IPR = N, 고르게 퍼진 상태가 1 이다.
   - 원문의 "completely localized states IPR = 1.0 … evenly unlocalized states IPR = 1/N" 는 앞의 N 이 없는 정의 Σp²/(Σp)² 에 맞는다. Fig. S8–S10 의 IPR 축 (10⁻² ~ 10⁰) 도 N 이 없는 쪽으로 보인다.
   - 빨간 가로선 ≈10⁻²·³ [판독] 은 LLZO 관례 단위 셀 192 원자 (8 f.u. × 24) 의 1/N = 10⁻²·²⁸ 과 맞는다. 그러나 원자 수가 훨씬 많은 표면 · 입계 모형 (예: Table S3 {001} 식 724 원자 → 10⁻²·⁸⁶) 에서도 선 높이가 같다. 선의 뜻은 [미확인].

⑧ **탄성 에너지 '2–3 배' (p.9) — 재현 불가**
   - γ_s = ⅔ΩG 의 G 를 원문은 적지 않았다.
   - [카드 산술] Table S4 의 E · ν 로 등방 G = E/2(1+ν) 를 잡으면 β-Na₃PS₄ G = 32.6/2.5 = 13.0 GPa 다.
   - Fig. 2 의 Na₃PS₄ 점 [판독] (1.58, 0.32) · (2.02, 0.33) · (3.17, 0.40) · (3.98, 0.50) 에서 γ_s = 1.37 · 1.76 · 2.76 · 3.46 J m⁻² 이고, γ_s/σ ≈ 4.3 · 5.3 · 6.9 · 6.9 다.
   - LiCl 은 Fig. 2 에 점이 없어 확인할 수 없다. 원문의 'twice (and even three times)' 는 이 입력으로는 나오지 않는다 (G 를 다르게 잡았을 수 있다).

⑨ **Fig. 2 의 경향 · 대상 ↔ 본문 서술**
   - 본문: "GBs with large excess volumes tend to have high excess energy" (p.4).
   - 그림 [판독]: 계 안 (Na₃PS₄ · Li₃PS₄) 에서는 대체로 양의 경향이다. 계를 섞으면 산화물 (Ω < 2 Å · σ 높음) 과 황화물 (Ω 큼 · σ 낮음) 이 갈려 오히려 음의 경향이다.
   - p.9 "Except for the linear behavior of LiCl and Na₃PS₄" 의 LiCl 은 Fig. 2 에 없다 (범례 7 상 · 이원계 0).
   - 결론부 "There is not a simple relationship" (p.9) 와 p.4 서술이 서로 긴장한다.

⑩ **W_f = 2γ_min (식 4) 검산 ↔ Table S3/S4** [카드 산술 · 화학량론 γ 최저 × 2]
   - α-Na₃PS₄: 2 × 0.23 ({101}) = 0.46 vs Table S4 W_f **0.40** (차 0.06 · 반올림 밖).
   - LLZO: 화학량론 행은 {301} 하나 (γ 0.93 → 1.86) vs W_f 1.81.
   - NZSP: 2 × 0.73 ({101}) = 1.46 vs 1.43.
   - 나머지 9 상은 반올림 (±0.01) 안에서 맞는다: Li₆PS₅Cl 0.44 vs 0.43 · Li₂S 0.66 · Li₂O 1.00 vs 0.99 · LiCl 0.16 vs 0.17 · β-Li₃PS₄ 0.40 · γ-Li₃PO₄ 0.94 vs 0.93 · β-Na₃PS₄ 0.36 vs 0.37 · Na₂S 0.50 vs 0.49 · Li₃YCl₆ 0.14.
   - Table S3 가 '대표' 행만 실어 표에 없는 γ 가 쓰였을 수 있다. 다만 α-Na₃PS₄ 는 표의 최저 γ (0.23) 보다 작은 γ_min (0.20) 을 요구하므로, 표의 7 행 밖 모형이다. 원문 설명은 없다.

⑪ **띠틈 변화 극값: Fig. 3 · 본문 ↔ Fig. S11** [판독]

| 상 · 종류 | Fig. 3 | 본문 | Fig. S11 |
|---|---|---|---|
| LLZO 표면 | ≈−3.65 | ≈3.7 eV | ≈−2.25 |
| LLZO 입계 | ≈−1.3 | 1.3 | ≈−1.65 |
| NZSP 표면 | ≈−2.1 | 'up to 2.2' | ≈−3.2 |
| NZSP 입계 | ≈−1.35 | — | ≈−2.4 |
| Li₃PS₄ 표면 | ≈−0.95 | ≈1.0 | ≈−1.6 |
| Li₃PO₄ 입계 | ≈−1.15 | — | ≈−1.55 |

   - Fig. 3 설명 ("Each horizontal line … represents the most stable GBs (or surfaces) models of various crystallographic directions") 으로 보면, Fig. 3 은 방위별 최안정 모형만, Fig. S11 은 더 많은 모형을 담는 것으로 읽힌다. 그러면 Fig. S11 쪽이 더 깊은 것은 설명된다.
   - 그러나 LLZO 표면은 반대 (Fig. 3 이 더 깊음) 다. (001) Zr 종결 표면 (≈3.7 eV) 이 Fig. S11 에 빠진 것으로 보인다. 원문 설명은 없다.

⑫ **'590 모형' (p.1 · p.2 · p.9) ↔ Table S1**
   - [카드 산술] Table S1 'GBs' 합 = 292 → 표면 + 입계 = 584. 6 개 차이다. 벌크 12 개를 더하면 596 이 된다.
   - 원문 설명은 없다. Table S3 는 88 행만 싣는다.

⑬ **그림 · 표의 행 집합 · Miller 수**
   - Fig. 2 의 γ-Li₃PO₄ ▲ (1.05, 1.37) · (2.02, 1.18) [판독] 은 Table S3 Li₃PO₄ σ 최대 1.10 을 넘는다.
   - Li₃YCl₆ 은 Fig. 2 에 2 점 (σ ≈0.17 · 0.04) 인데, Table S3 의 σ 는 0.04 · 0.29 · 0.32 다 (0.17 은 표에 없음).
   - Li₆PS₅Cl 은 Table S1 'Miller Indices 10' 인데, Table S3 11 행에서 서로 다른 Miller 는 9 개다 (02̄1 · 130 · 230 · 320 · 11̄1 · 20̄1 · 110 · 111 · 010).
   - 정리하면, SI 표가 그림을 다 덮지 못한다 ('tabulated in Section S6' 설명과 다르다).

⑭ **Li₆PS₅Cl Wulff (Fig. S4) ↔ Table S3 γ**
   - 화학량론 {111} 은 γ 0.22 로 Li₆PS₅Cl 전체 최저이고 μ 와 무관하다.
   - Cl-rich (= S-poor) 형상은 (111) 이 지배해 표와 맞는다.
   - S-rich 형상 범례 ((010) · (110) · (11̄1) · (130)) 에는 (111) 이 없다. 그 형상에 쓰인 면의 γ ((010) 0.34 · (110) 0.37 · (11̄1) S-rich 0.52 · (130) S-rich 0.36) 보다 낮은 (111) 0.22 가 빠질 이유가 표로는 없다.
   - S-rich 형상에 다른 모형 집합이나 다른 μ 를 썼을 수 있으나, 원문 설명은 없다.

⑮ **기타 표기**
   - Fig. 1 아래 단위 글자가 'J m²' 다 (음의 지수 빠짐 · 쪽 그림 확인).
   - p.9 "the excess volume is not a reliable indicator of the excess energy … (Figure 5)" — 초과 부피는 Fig. 2 인데 Fig. 5 를 가리킨다. 같은 단락의 "The lack of any linear relationship between γs and G" 는 문맥상 σ 와 Ω 로 보인다 (판단).
   - Li₃YCl₆ "Wad and Wf (≈0.13 J m−2)" (p.4) vs Table S4 0.10/0.14.
   - SI 에서 μ 연립식 (SI p.12) 과 IPR 식 (SI p.13) 이 둘 다 'Eq. 1' 이다.
   - 교신 e-mail 이 본문 (nus.edu.sg) 과 SI (uh.edu) 에서 다르다.
   - 원문의 'Σ-surface' (면내 이동 에너지 지형) 는 CSL Σ 와 다른 개념인데 같은 기호를 쓴다.
   - Table S3 의 β-Na₃PS₄ {100} · α-Na₃PS₄ {100} σ 가 '−0.00' 으로 인쇄돼 있다.

### 14b. 인용 규율
- 이 논문의 W_ad 는 **같은 상 쌍정 입계의 분리 일**이다. 이종 계면 점착 (우리 W_ad 트랙) 과 같은 줄에 두지 않는다. 표지는 【DFT-W_ad^GB】.
- K_IC 는 【추정】이다. 실측 K_IC · G_c 와 같은 줄 · 같은 막대에 두지 않는다. 쓸 때는 '식 (2) · G_c = DFT W · E/ν = 문헌 (대부분 PBEsol) · 입계는 E × 0.5 가정' 을 함께 적는다.
- 'Li₆PS₅Cl 입계 K_IC 최저' 는 **이 12 상 집합 · 이 가정 안**의 순위다.
- 띠틈 변화는 PBE 끼리의 차이고, 벌크 gap 글자는 HSE06 이다. 'Li₆PS₅Cl 입계 gap = 3.3 − 0.85 eV' 같은 섞은 산술을 하지 않는다.
- 전자 전도 · 누설이 늘어난다는 말은 **저자 추론**이다 (운반자 · 전도도 계산 0).
- 'S-rich / S-poor (= Cl-poor / Cl-rich)' 는 **μ 환경**이다. 우리 modelc (Cl 과잉 **조성**) 와 섞지 않는다.
- 모든 값은 0 K · 정적 계산이다 (진동 · 온도 · 열팽창 없음). 온도 · 열 사이클 주장에 쓰지 않는다.
- 그림에서만 읽은 값은 figure-read ≈ 로만 쓰고, 표 값이 있으면 표 값을 쓴다.
- 'LLZO 0.56 ≈ 실측 0.60' 을 방법 검증으로 인용하지 않는다 (실측 분포 0.44–1.63).
- 쌍정 (θ = 180° · pure twist) 결과를 '입계 일반' 으로 확대하지 않는다.

---

## 15. 기법 용어 미니사전

| 용어 | 이 논문에서의 뜻 |
|---|---|
| γ (표면 에너지) | 슬랩과 벌크의 에너지 차를 면적으로 나눈 값 (식 3). 비화학량론이면 μ 항이 들어가 조건에 따라 변한다 |
| W_f (벽개 에너지) | 2 γ_min — 화학량론 면 중 최저 γ 의 두 배 (식 4). 벌크를 가장 쉬운 면으로 쪼개는 일 |
| σ (입계 초과 에너지) | 입계 셀과 벌크의 면적당 에너지 차 (식 5). 음수면 입계가 벌크보다 안정하다는 뜻이라 물리적으로는 의심 신호 |
| W_ad^GB (입계 분리 일) | 2γ − σ — 입계를 두 표면으로 떼는 일 (식 7). μ 가 상쇄된다. **이종 계면 점착 W_ad 와 다른 양** |
| E_f (형성 에너지) | 원자당 입계 초과 에너지 σ·2S/N_atom (식 6). Boltzmann 가중에 쓴다 |
| Ω (초과 부피 · BFV) | 입계 셀 부피 − 벌크 부피를 면적으로 나눈 값 (식 1) · 단위 Å |
| 쌍정 · pure twist 입계 | 슬랩과 그 거울상을 붙이고 위 알갱이를 180° 돌린 입계. 면 법선이 회전축과 평행 |
| Σ-surface (원문) | 두 알갱이의 면내 강체 이동 (τx, τy) 에 따른 에너지 지형 (γ-surface 류). CSL Σ 와 다르다 |
| CSL Σ | 일치 격자점 밀도의 역수로 입계를 분류하는 값. 이 논문은 쓰지 않았다 |
| Ewald 에너지 | 점전하의 정전 에너지. 슬랩 종결 · 면내 이동의 DFT 이전 사전 탐색에 썼다 |
| Tasker 조건 | 전하 중성 · 대칭 · 고유 쌍극자 없는 슬랩 ([66] Tasker 1979) |
| Wulff 형상 | 면별 γ 로 정하는 평형 결정 형상 (Fig. S3–S5) |
| μ (화학 퍼텐셜) · 꼭짓점 | 상도에서 SE 와 평형인 상들의 점. S-poor = Li₄P₂S₆ + Li₂S + LiCl · S-rich = Li₃PS₄ + S + LiCl |
| Boltzmann 가중 | p ∝ exp(−E_f/kT) 로 입계 모형의 상대 존재비를 매긴다. T 는 합성 온도 |
| IPR (역참여비) | 한 상태의 전자가 몇 원자에 몰렸나 — 1 에 가까울수록 국소화. 원문 식에는 N 인자 문제가 있다 (§14-⑦) |
| 띠 정렬 (진공 기준) | 진공 준위 0 기준으로 CBM (≈ −전자친화도) · VBM (≈ −이온화 에너지) 을 금속 E_F 와 비교. CBM 이 E_F 아래면 금속에 환원될 수 있다 |
| ΔE_gap | E_gap(입계 또는 표면) − E_gap(벌크), PBE 끼리의 차 |
| K_Ic · G_c | 모드 I 파괴 인성 · 임계 에너지 해방률. 식 (2) K_Ic = √(E G_c)/√(1 − ν²) (Griffith 꼴) |
| R_pp | W_ad/W_f. Al₂O₃ 모사 연구에서 < 0.5 이면 입계 파괴 선호 ([100]) |
| 입계 · 입내 파괴 | intergranular (입계 따라) vs transgranular (알갱이 관통) |
| ζ_c (파괴 응력) | K_Ic/√(Y a) — Y 형상 인자 · a 결함 크기 (p.8) |
| PBE · PBEsol · HSE06 · vdW-DF | 이 논문의 에너지는 PBE, 인용한 탄성률은 PBEsol 등, 벌크 gap 은 HSE06 — 같은 표 안에 범함수가 섞여 있다 |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이번 실행은 다른 litdb 카드를 볼 수 없었다. 이 논문을 인용하거나 이 논문이 인용한 litdb 카드는 메인 세션이 grep 으로 찾는다.
- [F] 가 지목한 `pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament` 의 γ 대조에 돌려줄 것:
  - Table S3 의 Li₆PS₅Cl 화학량론 3 면 ({111} 0.22 · {010} 0.34 · {110} 0.37 J m⁻²) 과 비화학량론 8 면 (S-poor 5 · S-rich 3).
  - 표지: PBE · 슬랩 격자 벌크 고정 · 진공 ≥15 Å · 슬랩 두께 미기재 · 무질서 배열 미기재 · 비화학량론은 SI §S8 의 μ 꼭짓점.
  - W_f 0.43 · W_ad^min 0.11 J m⁻² ({111} 쌍정).
- 참고문헌 안의 litdb 후보 (원문 표기 그대로 · litdb 수록 여부는 미확인):
  - [10] Kasemchainan et al., *Nat. Mater.* 2019, 18, 1105
  - [30] Ning et al., *Nature* 2023, 618, 287
  - [33] Ning et al., *Nat. Mater.* 2021, 20, 1121
  - [41] Liu et al., *Nat. Mater.* 2021, 20, 1485
  - [42] Kalnaus et al., *Science* 2023, 381, eabg5998
  - [62] Zhu, He, Mo, *ACS Appl. Mater. Interfaces* 2015, 7, 23685
  - [109] Yu, Siegel, *ACS Appl. Mater. Interfaces* 2018, 10, 38151
  - [120] Athanasiou et al., *Matter* 2023, 7, 95

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | 식 (7) W_ad = 2γ − σ = (1/2S)[2E_slab − E_GB] · μ 상쇄 (p.10) · Li₆PS₅Cl 11 행 σ · γ · W_ad^GB (`Table S3` · SI p.10) · W_f 0.43 · W_ad^min 0.11 (`Table S4`) · 면내 이동 Ewald 40 × 40 사전 탐색 (SI §S3 · `Fig. S1`) | kb/projects/wad_* · db/properties/adhesion.json | 'W_ad^GB (같은 상 입계)' 를 계면 점착 W 와 **별도 열 · 【DFT-W_ad^GB】 표지**로 둘지 결정 — 권고: 별도 열 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | W_ad^min/W_f 0.26 · 같은 면 0.25 · S-rich/S-poor 평균 0.74/0.41 (`Table S3` · 우리 산술) · K 하한/상한 0.036–0.038/0.105 · 비 0.36 (`Table S4` · `Fig. 5` · 식 (2)) · R_pp < 0.5 기준 (p.7 · Al₂O₃) · ζ_c 식 (p.8) | litdb/INDEX_DEM.md · comparison_vs_ours_DEM.md §I | §I 에 '결합 강도 비의 DFT 추정 경계' 로 **추정 부류** 등록 — 실측 G_c · K_IC 줄과 분리 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | 화학량론 γ {111} 0.22 · {010} 0.34 · {110} 0.37 (PBE · `Table S3`) · E 22.1 GPa / ν 0.37 (PBEsol 문헌 · SI ref 20 · `Table S4`) · HSE06 벌크 gap 3.3 eV (`Fig. 3`) · 표면 · 입계 PBE ΔE (`Fig. 3` 판독) | db/properties/elastic.json · litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md · litdb/our_dft_baseline.md | pustorino2025 γ 대조표에 이 논문 3 화학량론 면을 '종결 · PBE · 슬랩 격자 고정' 표지와 함께 추가 — 우리 γ 를 같은 면으로 내기 전에는 수치 비교 보류 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | Li₆PS₅Cl μ 꼭짓점 (S-poor Li₄P₂S₆ + Li₂S + LiCl · S-rich Li₃PS₄ + S + LiCl · SI §S8 p.12) · 대칭 무쌍극자 슬랩 규칙 (p.2) · 진공 기준 정렬 양식과 Li₆PS₅Cl 표면 VBM ≈−4.05 ~ −5.4 eV (`Fig. 4` 판독 · 범함수 미기재) · LZO · NCA 값은 없음 | kb/projects/hyeokju_lzo_interface_2026_11_16.md | μ 관례 · 슬랩 규칙만 참고 — 띠 정렬 수치는 범함수 미기재라 인용 보류 |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 0 K 기준 '입계가 균열 시작점' 정성 근거 (p.1 · p.9 · `Fig. 1`) · K_IC 추정 (`Fig. 5`) · 온도 · 열팽창 · 열 사이클 계산은 없음 | kb/projects/space_battery_track_2026_11_29.md | '균열 시작점 = 입계' 정성 근거로만 — 온도 의존 주장에는 쓰지 않는다 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — (양극 · Nd · 산화 분해 계산 없음) | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | Li₆PS₅Cl 입계 K 하한 집합 최저 (`Table S4` · p.8) · "metal filaments can open the crack and penetrate through Li₆PS₅Cl SE" (Ning [33] 인용 · p.8) · 분해 산물 Li₂S W_f 0.66 > Li₃PS₄ 0.40 · weakest link (p.7) · Li 환원 정렬 (`Fig. 4`) | (경로 미제공) | 인터레이어 아래 SE 균열 논의의 배경 인용으로만 — 추정 부류 표지를 단다 |

<!-- 끝 보고
slug: xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes
크롭 20 장 (본 것 16 = fig_1–5 · fig_S1–S11 / 안 본 것 4 = tab_S1–S4 · 표는 SI 글 층 + SI 쪽 그림으로 읽음)
핵심 값:
- Li₆PS₅Cl W_f 0.43 · W_ad^min 0.11 J m⁻² ({111} 화학량론 쌍정 · PBE · 0 K · Table S4) → 비 0.26 (12 상 중 최저 · 본문 예시 Li₂S '28 %' 보다 낮음).
- K_IC 추정 0.038 (입계 · E × 0.5 가정) / 0.105 (벌크) MPa√m · E 22.1 GPa · ν 0.37 은 PBEsol 문헌.
- HSE06 벌크 gap 3.3 eV · PBE 표면 ΔE ≈0 ~ −1.85 · 입계 ≈+0.05 ~ −0.85 eV (figure-read · Fig. 3).
원문 내부 불일치 (§14a 전부):
① Li₆PS₅Cl σ 예시 0.23/0.57 ↔ Table S3 (0.57 없음 · {11̄1} 짝은 반대 방향)
② LLZO '{11̄1}' 조성 = Table S3 {001} 식 · 'σ 1.4 화학량론 {001}' 표에 없음
③ LLZO W_ad 1.5–1.7 (본문 · Fig. 1a) > 표 최대 1.30
④ NZSP σ 범위
⑤ LLZO W_ad 'systematically smaller' 가 W_ad^min 으로 반대
⑥ Li₂S · Na₂S K_IC 하한이 E × 0.5 없이 계산됨 (규칙대로면 0.090 · 0.065)
⑦ IPR 식의 N 인자 ↔ 극한값 서술
⑧ 탄성 에너지 '2–3 배' 재현 불가 (4–7 배)
⑨ Fig. 2 경향 · LiCl 부재
⑩ α-Na₃PS₄ W_f 0.40 ≠ 2γ_min 0.46
⑪ Fig. 3 ↔ Fig. S11 극값 (LLZO 표면 −3.65 vs −2.25 등)
⑫ 590 ↔ Table S1 합 584
⑬ 그림 점이 표 밖 · Li₆PS₅Cl Miller 9 vs 10
⑭ S-rich Wulff 에 (111) 없음
⑮ 기타 표기
남은 [미확인]: 슬랩 두께 · k 격자 숫자 · DOS 와 띠 정렬 (Fig. 4) 의 범함수 · 무질서 상 배열 방법 · 벌크 PBE gap · Fig. 4 빗금 뜻 · IPR 빨간 선의 뜻
못 한 것: talks 대기열 grep · 다른 litdb 카드 (pustorino2025 등) 대조 · GitHub 공개 자료 확인 · tab_S1–S4 크롭 이미지 확인 (쪽 그림으로 대신) · INDEX / comparison / properties / git (메인 세션 몫)
INDEX 행 제안: | `xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes` | Xie · Canepa, *Adv. Energy Mater.* 14, 2304230 (2024) — 🔨 12 상 표면 · 쌍정 입계 (590 모형 · PBE · 0 K): γ · σ · W_ad^GB · W_f (Table S3 88 행) · gap 변화 · Li/Na 띠 정렬 · K_IC 추정 — Li₆PS₅Cl W_ad^min/W_f 0.11/0.43 J m⁻² · K_IC 0.038/0.105 MPa√m (추정) | DFT | ✅ |
comparison_vs_ours 에 넣을 점:
- C (기계): Li₆PS₅Cl W_f 0.43 / W_ad^GB,min 0.11 J m⁻² (PBE 0 K 쌍정) 를 '🔨 추정 · DFT 부류' 로 · 우리 입계 값 없음 · E 22.1 은 PBEsol 문헌 (이 논문 계산 아님).
- D (전자): HSE06 3.3 eV · 표면 > 입계 gap 감소 (PBE) · 우리 표면 · 입계 전자구조 없음.
- B (환원 쪽): 표면 CBM 이 Li E_F 와 겹침 (정렬 축) ↔ 우리 환원 한계 (상평형 축) — 방향 같음 · 축 다름.
- 주의: 'Cl-rich' 는 μ 환경이라 modelc 조성과 다르다.
-->

## 코드 저장소 대조 (메인 세션 · 2026-12-07 · github.com/caneparesearch/project_grainboundary · commit `1497dd208fdd` 2024-01-08)

> 메인 세션이 저장소를 직접 받아 읽었다 (논문 본문 · SI 에서 온 위 절들과 섞지 않는다). 숫자는 원자료 `JSON_metadata/Li6PS5Cl/{slab,grainboundary}/*.json` 에서 우리가 다시 셈한 것 [카드 산술].

- ⚠ **단위**: README 는 `gamma` · `sigma` 를 'J m⁻²' 라 적었지만 JSON 값은 **eV Å⁻²** 다 (`111_0.45` γ 0.013437365 → × 16.0218 = 0.2153 J m⁻² = `Table S3` 인쇄 0.22). 원자료를 읽을 때 환산을 빼먹으면 16 배 작게 읽는다.
- LPSCl 은 슬랩 24 · 입계 24 JSON (CIF 입계 폴더는 23 개). 화학량론 (`is_stochiometric` True) 슬랩 = `111_0.45` · `010_0.25` · `110_*` (이동 5 개) — 입계도 같은 일곱이다.
- 화학량론 일곱의 2γ · σ · W_ad^GB = 2γ − σ (J m⁻²) 【DFT-W_ad^GB · PBE vdW 없음 · 쌍정형】: `111_0.45` 0.4306 · 0.3175 · **0.1131** · `010_0.25` 0.6792 · 0.3975 · 0.2817 · `110_0.02` 0.7413 · 0.2575 · 0.4838 · `110_0.15` 0.4925 · `110_0.28` 0.5030 · `110_0.38` 0.4837 · `110_0.47` 0.7416 · 0.1830 · 0.5587 → 범위 0.11–0.56 · 같은 {110} 에서 면내 이동만으로 0.48–0.56.
- 비화학량론까지 24 개면 0.076–1.02 (1.02 = 20̄1 S-rich · `Table S3` 과 같다) — 비화학량론 γ 는 화학퍼텐셜 조건값이라 하한 0.076 은 DEM 입력으로 쓰지 않는다.
- `111_0.45` 슬랩 = (Li₃PS₄)₁₂(Li₂S)₁₂(LiCl)₁₂ (156 원자 · 두께 21.15 Å) — DEM 판독 (요청문 03 출처 회신) 과 같다. 'ordered-cell (111) = 입방 {110}' 이라는 DEM 의 좌표 판독은 메인 세션이 따로 재지 않았다 (미확인).
- ⚠ **판과 입계의 Li 배열이 서로 다르다 (메인 세션 2026-12-23 · 구조만 봄 [카드 산술])** — `111_0.45` 와 `010_0.25` 는 떼어 낸 판과 입계 속 알갱이의 **안쪽** Li 가 1 Å 넘게 다른 자리에 있다 (안쪽 절반에서 26/40 · 18/20 · 겹치는 방법 여덟 가지 중 가장 가까운 쪽). `110_0.47` 은 알갱이 하나만 판과 거의 같다 (1/23 · 8/24).
  그래서 이 두 면의 W_ad = 2γ − σ 에는 떼어 내는 일 말고 안쪽 Li 배열의 에너지 차가 섞여 있을 수 있다 (크기는 미확인). 다시 돌리기 = `db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_412183_read_2026_12_23/xie_slab_vs_grain.py`.
- 입계는 면마다 '쌍정형' 하나 (아래 알갱이 + 거울상 · 법선 둘레 180°) 다 → **방위차 θ 를 바꾼 자료가 없다** (§0 ⑤ · ⑦). DEM 판독 'Σ1 (0°)' 은 격자 일치 관점의 말로 보이나 메인 세션이 Σ 를 셈하지 않았다.
