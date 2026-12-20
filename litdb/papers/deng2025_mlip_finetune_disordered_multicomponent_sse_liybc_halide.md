<!-- digest 2026-12-21 · 듀엣 세션 (litdb-curator 절차) · 후보 표 밖 · 키 N-186 (1저자 12-18 업로드 A3)
     크게 본 그림: 본문 Fig. 1–5 전부 · SI Fig. S1–S14 전부 (원 해상도 300 dpi 크롭) · Fig. 4b 는 꼭짓점 둘레를 따로 확대해 봄.
     다시 자른 것 9 장: tab_S1–S5 (도구 크롭이 위 절 제목 · 앞 그림까지 품음) · fig_S4 · S8 · S14 (절 제목) · fig_S13 (위 1/3 빈 자리).
     글 · 식 크롭 24 장 (txt_* 20 · eq_1–4) 전부 눈으로 열어 봄 — 문장 경계 밖 글자는 흰색으로 가렸고, 앞 줄 꼬리가 낀 것 · 끝 문장이 잘린 것 · 두 단에 걸친 것은 다시 잘랐다.
     쪽 표기: p. = 본문 PDF 쪽 (Advance Article 판이라 인쇄 쪽 번호 없음) · SI p. = SI PDF 쪽 (꼬리 번호와 같다). -->

# Accelerating the discovery of disordered multi-component solid-state electrolytes using machine learning interatomic potentials — Deng *et al.* (*J. Mater. Chem. A* 2025)

> slug `deng2025_mlip_finetune_disordered_multicomponent_sse_liybc_halide` · DOI `10.1039/d5ta05321h` · type `MLIP (MACE-MP-0a 다중 헤드 미세조정 + SCAN 단일점 DFT)` · PDF `litdb/inbox/deng2025_main.pdf` (본문 12 쪽) + `litdb/inbox/deng2025_SI.pdf` (SI 15 쪽) · digested 2026-12-21 · status ✅
> elements: Li, Na, Zr, Si, P, Ge, S, O, In, Y, Cl, Br
> methods: DFT, MLIP, MD, convex hull, GEMDAT, Arrhenius, Nernst-Einstein
>
> 🎤 **관련 발표**: 해당 없음 — `talks/*.md` 의 인입 대기열 어디에도 이 논문 (DOI · 제목) 이 없다.
>
> 🏷 인용 태그 **`[Deng25MLIP]`** (⚠ `papers/deng2016_elastic_superionic_electrolytes_dft.md` · `deng2021_…` · `deng2026_…` 은 성만 같은 **다른 저자 · 다른 논문** 이다. 교신 Zeyu Deng 그룹의 다른 카드 = `papers/agarwal2026_umlip_applicability_domain_ssb_interfaces.md` · `papers/xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes.md`)
>
> 📌 **경위**: 1저자 (사용자) 가 2026-12-18 듀엣 세션에 직접 올린 편 (A3 · 본문 · SI · 출처 메모 세 파일). 출처 메모: *"저자 연구실 공개 출판 형식 PDF 와 SI 확보. Zenodo 원자료 미확보."* 사용자 요청: *"dft, dem 잘 분류해서 써줭"* · *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"*. 이 논문은 **MLIP 미세조정 방법 + 할라이드 SE 조성 탐색** 논문이라 **SE · DFT 축 (INDEX.md MLIP 방법론 절 · comparison_vs_ours.md 출처 표 · §J) 에만** 싣고 DEM 표에는 싣지 않는다. argyrodite · LPSCl 계산은 없어서 물성 4 축 (A–D) 에 행을 만들지 않는다.
> ⚠ **판**: 저자 연구실 페이지에 올라온 **RSC 출판 형식 Advance Article** (2025-09-05 온라인 · *"Cite this: DOI: 10.1039/d5ta05321h"* · 권 · 쪽 없음). 권 · 쪽이 붙은 판은 받은 자료에 없다 [미확인].

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| 무엇을 풀려는 논문인가? | **치환 · 무질서가 겹친 다성분 SE** 를 AIMD 없이 빠르게 훑는 MLIP 를 만드는 법. 보편 MLIP (MACE-MP-0a · PBE) 를 **SCAN 단일점 약 2500 개로 다중 헤드 미세조정** 해 기준 계 둘 (NaSICON · LPGSO) 에서 검증하고, 실험이 없는 할라이드 **Li₃InₓY₁₋ₓBr₆ᵧCl₆₋₆ᵧ (LIYBC)** 를 탐색한다 | [인쇄] p.1 초록 · p.2 서론 · `Fig. 1` |
| 훈련 자료를 어떻게 골랐나? | 조성마다 배열을 열거 → MACE-MP 로 볼록 껍질 → **E_hull (화학식당) 볼츠만 가중 (T = 800 K)** 으로 구조를 고르고 최저 에너지 구조는 늘 넣음 → 고른 구조마다 **MACE-MP NVT 800 K 15 ps** → MD 하나에서 **30 장** 무작위 → **±3 % 무작위 변형** → **SCAN 단일점** | [인쇄] p.2–3 · `txt_p2_boltzmann_selection_800k` · `txt_p3_training_md_800k_30frames_2500_strain_scan` |
| 얼마나 맞나? | NaSICON Ea 0.27–0.30 대 실험 0.28–0.29 eV · LPGSO 생성 에너지 −178 대 SCAN −182 meV/atom · Li₃PS₄ α · β Ea 0.26 · 0.44 대 실험 0.20 · 0.41 eV · Li₄GeO₄ (Cmcm) 0.77 ± 0.27 대 0.81 eV | [인쇄] p.4–5 · SI `Table S1` · `Fig. 2` · `Fig. 3` |
| 헤드라인 결과는? | LIYBC 12 조성 중 안정 5 · 나머지 E_hull ≤ 3 meV/atom. 800 K σ 가 모두 0.3–0.62 S/cm 이고 **Li₃In₀.₅Y₀.₅Br₃Cl₃ 가 0.62 S/cm · Ea 0.28 eV 로 최고**. 바닥 상태에서 Cl 은 Y 와, Br 은 In 과만 팔면체를 만든다 · Li 경로 둘 (면 안 4h–4h · 면 사이 4g–4g–4h) · 방향 선호 없음 | [인쇄] p.6–8 · `Fig. 4` · `Fig. 5` · SI `Table S3` · `Table S5` |
| 그대로 믿을 수 있나? | **값은 아니다.** SI `Table S3` 의 Ea 가 같은 조성의 SI `Fig. S9` · `Fig. S11b` 값과 최대 0.07 eV 어긋나고, 본문은 두 출처를 섞어 인용한다. SI `Table S5` 의 ab · ac 면 Ea 는 `Fig. S11b` 와 이름이 뒤바뀌어 있다. Li₃InCl₆ 800 K σ 는 본문 0.57 · 탐색 그림 ≈ 0.49 · 검증 그림 ≈ 0.97 S/cm [판독] 로 세 갈래다. 최고 조성의 차이 (0.62 대 Li₃YBr₆ ≈ 0.58 [판독]) 는 단일 궤적 잡음 안이고, 300 K 로 외삽하면 순위가 뒤집힌다 [카드 산술]. 결론 문장 *"다른 조성은 한 자릿수 낮다"* 는 결과 절 *"모두 같은 자릿수"* 와 어긋난다 | §10 |
| 우리에게 쓸 것은? | 값이 아니라 **방법**: ① 훈련 구조 고르는 꼴 (볼츠만 E_hull 가중 · 최저 구조 강제 포함 · ±3 % 변형) ② 다중 헤드 미세조정 + 상위 범함수 (SCAN) 라벨 ③ 훈련 크기 수렴 시험 ④ 처음부터 학습 모델의 Li–Li 붕괴 (g(r) 0.7 Å) 를 가르는 점검. 그리고 **경고**: 고온 (800 K) σ 순위를 상온 순위로 읽지 않기 · 표 ↔ 그림 Ea 를 맞대 보기 | §8 · §11 |

이하 `[인쇄]` 는 원문 (본문 · SI · 그림 안 숫자 라벨 포함) 에 적힌 값, `[판독]` 은 크롭 눈금 보간 (허용 오차는 §5b), `[판독, 그림 안 인쇄 라벨]` 은 그림 안에 숫자로 찍힌 값, `[카드 산술]` 은 출발값과 식을 밝힌 재계산이다. `[미확인]` 은 **받은 자료 (본문 · SI) 에서** 확인할 수 없다는 뜻이다 (Zenodo 원자료는 못 받음).

---

## 1. 한 줄 요약

보편 MLIP **MACE-MP-0a (PBE · medium)** 를 **SCAN 단일점 약 2500 개** 로 **다중 헤드 미세조정** 하는 작업 흐름 (볼츠만 E_hull 가중으로 구조 고르기 → MACE-MP 800 K MD 로 흔들기 → ±3 % 변형 → SCAN 라벨) 을 NaSICON · Li₃₊ₓP₁₋ₓGeₓS₄₋₄ₓO₄ₓ 에서 검증하고, 실험이 없는 **Li₃InₓY₁₋ₓBr₆ᵧCl₆₋₆ᵧ** 12 조성을 2×2×2 초셀 800–1100 K MD 로 훑어 **Li₃In₀.₅Y₀.₅Br₃Cl₃ (800 K σ 0.62 S/cm · Ea 0.28 eV)** 를 최고로 꼽은 편이다.

**그러나 본문 · SI 표 · SI 그림을 맞대면 숫자 여럿이 서로 어긋난다.**
- SI `Table S3` Ea 와 SI `Fig. S9` 범례 · `Fig. S11b` (3D) Ea 가 12 조성 중 8 조성에서 0.02–0.07 eV (2 조성은 0.01) 다르다 (Li₃InBr₆ 0.33 대 0.26 · 최고 조성 0.31 대 0.28). 본문은 최고 조성에는 그림 값 (0.28), 꼭짓점 둘에는 표 값 (Li₃YBr₆ 0.29 · Li₃InCl₆ 0.24) 을 쓴다 — §10-1.
- SI `Table S5` 의 ab · ac 면 Ea 는 `Fig. S11b` 와 **일곱 조성 모두 이름이 뒤바뀌어** 있다 (D 는 맞음) — §10-2.
- Li₃InCl₆ 의 800 K σ 가 세 가지다: 본문 **0.57** · SI `Fig. S9` (탐색) **≈ 0.49** · SI `Fig. S10` (AIMD 검증) **≈ 0.97 S/cm** [판독]. `Fig. S11a` D 로 낸 Nernst–Einstein 값 (0.50 [카드 산술]) 은 `Fig. S9` 와 맞는다 — 검증 그림의 Li₃InCl₆ 는 탐색 계산과 다른 자료다 — §10-3.
- 최고 조성 0.62 S/cm 와 Li₃YBr₆ ≈ 0.58 · Li₃In₀.₅Y₀.₅Br₆ 0.54 의 차이는 7–15 % 다. 온도마다 궤적 하나 · 오차막대는 Ea 맞춤에만 있어 가릴 수 없다. 800 K σ 와 그림 Ea 로 300 K 외삽하면 Li₃YBr₆ 가 앞서고, 표 Ea 로 하면 Li₃InBr₃Cl₃ · Li₃InCl₆ 가 앞선다 [카드 산술] — §10-4.
- 결론 (p.8) *"다른 조성은 σ 가 한 자릿수 낮다"* ↔ 결과 (p.7) *"모두 같은 자릿수 0.3–0.62 S/cm"* — §10-5.
- 본문 *"Pmn2₁ · Cmcm 에도 일반화"* (p.5) — γ-Li₃PS₄ (Pmn2₁) 계산은 본문 · SI 어디에도 없다 — §10-6.

---

## 고른 의도 대조

이 편은 S8 표 · 읽기 목록에서 고른 편이 아니라 사용자가 직접 올린 편이다. 의도 문장은 사용자 요청 둘과 출처 메모다.

| 의도 문장 (사용자 12-18 · 출처 메모) | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| *"dft, dem 잘 분류해서 써줭"* — DFT 쪽인지 DEM 쪽인지 나눠 적기 | **채움** | DFT (VASP 6.3.2 · SCAN · 520 eV · p.8–9) + MLIP (MACE-MP-0a 미세조정) + MLIP-MD (NVT · 500 ps–1 ns · p.9) 뿐. **DEM · 입자 · 압축 · 기계 물성 내용 없음** ("mechanical" 은 서론 한 곳의 할라이드 장점 나열 · p.5). 응력은 RMSE 로만 나온다 (`Fig. 2b` · SI `Fig. S4` · `S8`). ⇒ SE · DFT 축 (INDEX.md MLIP 절 · comparison_vs_ours.md 출처 표 · §J) 에만 싣고 DEM 표 · `comparison_vs_ours_DEM.md` 에는 싣지 않았다 |
| *"본문 읽고 sup 같은거 누락됐다 싶으면 얘기해줘"* | **채움 — 빠진 SI 없음** | 본문이 가리키는 SI `Table S1`–`S5` · `Fig. S1`–`S14` 가 SI 15 쪽에 다 있다. 다만 본문 p.6 의 *"Table S5"* (E_hull) 는 실제로 `Table S3` 이다 — §14 |
| (출처 메모) *"Zenodo 원자료 미확보"* | **확인 — 카드 판정에 미치는 곳만 적음** | Data availability (p.9): 구조 · 틈새 자리 · 훈련 자료 · 학습 스크립트 = Zenodo 15771782. 원자료가 있으면 풀 수 있는 것: 훈련 · 검증 분할 · MSD 맞춤 창 · 표 ↔ 그림 Ea 어긋남의 원인 (§13) |
| (암묵) 우리 계산에 쓸 값 | **없음 — 방법만** | 계가 NaSICON · LPGSO · 할라이드 · argyrodite 0. 수송값은 800 K 이상 · 단일 궤적 · H_r = 1. 방법 (훈련 자료 고르기 · 미세조정 · 수렴 시험 · 불안정 점검) 만 가져온다 (§8) |

2 차 인용 대조: 이 논문을 인용하는 기존 카드는 없다 (`grep -rl "d5ta05321h\|LIYBC" papers/` = 이 카드뿐).

---

## 2. 메타 · 동기 · 자료 범위

| 저자 | 저널/년 | DOI | 계 | 연구유형 |
|---|---|---|---|---|
| Yanhao Deng (NUS), Yan Li (NUS), Gopalakrishnan Sai Gautam (IISc), Bonan Zhu\* (BIT), Zeyu Deng\* (NUS) (\* 교신) | *J. Mater. Chem. A* (2025) · Advance Article · 접수 2025-07-01 · 수락 2025-09-04 · 온라인 2025-09-05 · 권 · 쪽 [미확인] | 10.1039/d5ta05321h | NaSICON Na₁₊ₓZr₂SiₓP₃₋ₓO₁₂ (R-3c) · LPGSO Li₃₊ₓP₁₋ₓGeₓS₄₋₄ₓO₄ₓ (Pnma) · Li₃PS₄ (α · β) · Li₄GeO₄ (Cmcm) · **LIYBC Li₃InₓY₁₋ₓBr₆ᵧCl₆₋₆ᵧ (C2/m · x + y ≥ 1)** | MLIP 방법 + 조성 탐색 (DFT 단일점 · MLIP-MD · 실험 0) |

- 소속 (p.1): NUS 재료공학과 (Y. Deng · Y. Li · Z. Deng) · IISc 재료공학과 (Sai Gautam) · 북경이공대 항공우주공학 · 근우주 환경 국가중점실험실 (Zhu). 지원: Lee Kuan Yew Postdoctoral Fellowship · A*STAR MTC-YIRG · NRF-CRP30-2023-0001 · MOE Tier 1 · NSFC 12404068 · NUS HPC (p.9–10).
- 같은 그룹 선행: NaSICON 실험 · 계산 비교 (ref 44 · Z. Deng 2022 *Nat. Commun.*) · LPGSO SCAN 볼록 껍질 (ref 50 · Y. Li, Z. Deng, C. Chen 2024 *Chem. Mater.*) — 기준 계 둘이 모두 자기 그룹 선행 자료다.
- 그림 · 표: 본문 `Fig. 1`–`5` (표 없음) · SI `Table S1`–`S5` · `Fig. S1`–`S14`. 본문에 Methodology 절 (p.8–9) 이 있다.
- **동기 (p.1–2)**: uMLIP 는 넓게 쓰이지만 SE 의 조성 범위 · 비용 · 정확도를 함께 얻기 어렵다 (ref 42 = Dutra 2025 리뷰). 미세조정은 적은 자료로 새 계에 맞추고, 다중 헤드는 *"catastrophic forgetting"* 을 막는다. 할라이드는 Li₃InBr₆ 0.1–1 · Li₃YBr₆ 0.03–1.7 · Li₃InCl₆ 0.79–4.03 mS/cm (실험 · refs 51–59) 인데, In/Y 와 Br/Cl 을 **동시에** 섞은 조성은 다뤄지지 않았다.
- 자료 공개 (p.9): 구조 · LIYBC 틈새 자리 · 훈련 자료 · 학습 스크립트 = Zenodo `10.5281/zenodo.15771782` (받은 자료에 없음).

---

## 3. 핵심 물성 (수치)

모든 값은 원문 값이다. **수송값은 800 K 이상 (또는 외삽) · 온도마다 궤적 하나 · H_r = 1** 이므로 같은 계산 안 상대 비교로만 읽는다.

### 3-1. 기준 계 1 — NaSICON Na₃Zr₂Si₂PO₁₂ (p.3–4 · `Fig. 2` · SI `Table S1` · `Fig. S1`–`S3`)

| 출처 | σ₃₀₀°C (S/cm) | Ea (eV) |
|---|---|---|
| MACE-MP (미세조정 없음) | 0.170 | 0.15 ± 0.01 |
| 미세조정 50 | 0.077 | 0.27 ± 0.01 |
| 미세조정 100 | 0.065 | 0.30 ± 0.06 |
| 미세조정 500 | 0.074 | 0.27 ± 0.03 |
| 미세조정 1000 | 0.058 | 0.30 ± 0.03 |
| 미세조정 2500 | **0.080** | **0.29 ± 0.01** |
| 실험 1 (Goodenough 1976) | 0.20 | 0.29 |
| 실험 2 (Z. Deng 2022) | 0.14 | 0.28 |

[인쇄] SI `Table S1` (캡션은 *"Ionic conductivity at 673 K"* · 열 머리는 σ₃₀₀°C = 573 K — §10-7).

- 검증 RMSE (2500 모델 · 본문): **0.5 meV/atom · 17.5 meV/Å · 0.4 meV/Å³** [인쇄] p.4 · `txt_p4_nasicon_rmse_adopt_2500`. `Fig. 2b` 의 6 점 (≈ 50 · 100 · 300 · 500 · 1000 · 2500) 끝점과 맞는다 [판독]. SI `Table S2` 는 같은 계 미세조정을 **0.3 · 14.4** 로 적는다 — §10-8.
- Ea: 미세조정 모델은 실험과 **0.02 eV 안** · MACE-MP 원본은 **≈ 0.15 eV 낮다** (연화) [인쇄] p.4 · `txt_p4_nasicon_ea_002_macemp_015_lower`. σ 는 MACE-MP 원본이 가장 가깝고 (0.170), 미세조정 모델은 실험의 **0.40–0.57 배** [카드 산술: 0.080/0.20 · 0.080/0.14] — 본문은 차이 0.05–0.12 S/cm 를 *"작고 받아들일 만"* 이라 적는다.
- σ₃₀₀°C 는 **800–1200 K 다섯 점 맞춤의 외삽** 이다 (SI `Fig. S1` 의 점은 1200 · 1100 · 1000 · 900 · 800 K 뿐 · 축은 600 K 에서 끝남 [판독]). 573 K 는 그림 축 밖이다.
- 볼록 껍질 (`Fig. 2c` · ≈ 2500 모델): 안정 x = 0 · 2 · 3 [인쇄] · x = 2 최저 ≈ −300 meV/f.u. [판독] — 선행 (ref 44) 과 같다.
- PO₄/SiO₄ 배열 (MC · 4×4×4 초셀 · `Fig. S3`): σ 0.08 → **≈ 0.1 S/cm** (`Fig. 2d` 흐린 별 · log σ ≈ −1.0 [판독]) [인쇄] p.4 · `txt_p4_mc_4x4x4_ordering_008_01`.

### 3-2. 기준 계 2 — LPGSO · Li₃PS₄ · Li₄GeO₄ (p.4–5 · `Fig. 3` · SI `Fig. S4`–`S7`)

| 물성 | 이 논문 | 대조 | 위치 |
|---|---|---|---|
| 안정상 Li₃.₅P₀.₅Ge₀.₅S₂O₂ 생성 에너지 | **−178 meV/atom** | SCAN DFT −182 (ref 50) | [인쇄] p.4 · `Fig. 3b` (x = 0.5 최저 ≈ −177 [판독]) · `txt_p4_lpgso_ef_178_vs_182_ea_029` |
| Li₃.₅P₀.₅Ge₀.₅S₂O₂ Ea | **0.29 ± 0.04 eV** | 문헌 AIMD 두 편 (refs 50 · 68) σ 는 서로 자릿수 차 · 모델은 그 사이 | [인쇄, 그림 안 라벨] `Fig. 3d` |
| α-Li₃PS₄ (Cmcm) Ea | **0.26 ± 0.01 eV** | 실험 0.20 eV | [인쇄] p.4 · `Fig. 3c` |
| β-Li₃PS₄ (Pnma) Ea | **0.44 ± 0.03 eV** | 실험 0.41 eV | [인쇄] p.4 · `Fig. 3c` |
| Li₄GeO₄ Pnma ↔ Cmcm | Pnma 가 **≈ 30 meV/atom 높다** | 실험상 Cmcm (ref 75) | [인쇄] p.5 · `txt_p5_li4geo4_cmcm_077_vs_081` |
| Li₄GeO₄ (Cmcm · 훈련 밖) Ea | **0.77 ± 0.27 eV** | 실험 0.81 eV (ref 69) | [인쇄] p.5 · `Fig. 3e` |
| 검증 RMSE (≈ 2500) | ≈ 0.9 meV/atom · ≈ 27 meV/Å (≈ 2.9 %) · ≈ 0.6 meV/Å³ | SI `Table S2` 0.6 · 36.5 | [판독] SI `Fig. S4` — §10-8 |

- 온도 점 (`Fig. 3c`–`3e` · [판독]): α 1200–800 K 다섯 점 · β 700 · 650 · 600 K 세 점 · LPGSO 1200–800 K 다섯 점 · Li₄GeO₄ 1200 · 1100 · 900 · 800 K 네 점. 실험 · AIMD 는 *"낮은 온도에서 고온으로 외삽한 선"* (캡션).
- Li₄GeO₄: 본문은 *"900 K 위에서 특히 잘 맞고, 낮은 온도에서 Arrhenius 직선에서 벗어난다"* 고 적지만, 그림에서 선 밖으로 떨어진 점은 **1100 K 점 (1000/T ≈ 0.91 · log Tσ ≈ 0.7)** 이고 900 · 800 K 점은 실험선 위에 있다 [판독] — §10-9.
- 처음부터 학습 (SI `Table S2` · `Fig. S6`–`S7`): NaSICON 1.2 meV/atom · 19.2 meV/Å · LPGSO 0.9 · 56.5 (미세조정 0.3 · 14.4 / 0.6 · 36.5) [인쇄]. 처음부터 학습한 LPGSO 모델은 Li₄GeO₄ 800 K MD 에서 **Li–Li 쌍 ≈ 0.7 Å** 봉우리 (g(r) ≈ 2.3 [판독]) 를 만들어 궤적이 무너진다. 미세조정 모델은 Li–Li 첫 봉우리 ≈ 2.5 Å · 1 Å 아래 없음 [판독 · 인쇄 SI p.8].

### 3-3. LIYBC — 구조 · 안정성 (p.6 · `Fig. 4` · SI `Table S3` · `Table S4` · `Fig. S8`)

| 물성 | 값 | 위치 |
|---|---|---|
| 조성 | 본문 x ∈ {0, 0.25, 0.5, 1} · y ∈ {0, 0.25, 0.5, 0.75, 1} · **x + y ≥ 1** — 실제 계산 12 조성 (x = 0.75 둘 포함) | [인쇄] p.6 · `txt_p6_composition_set_x_omits_075` · SI `Table S3` · §10-10 |
| 바닥 상태 찾기 | Ewald 에너지로 대칭 다른 배열 **2000 개** (관용 셀 · 1×1×2 · 1×2×2) → 미세조정 모델 정적 에너지 | [인쇄] p.6 · `txt_p6_ewald_2000_enumeration_rmse_06_192_03` |
| 검증 RMSE (≈ 2500) | **0.6 meV/atom · 19.2 meV/Å · 0.3 meV/Å³** | [인쇄] p.6 · SI `Fig. S8` (≈ 3.6 % [판독]) |
| Li 자리 | 4g 는 다 채움 · 4h 는 **50–62.5 %** — 빈 4h = 자연 틈새 | [인쇄] p.6 · `txt_p6_4g_full_4h_50_625_pure_polyhedra` |
| 음이온 배치 (Li₃In₀.₅Y₀.₅Br₃Cl₃ 바닥 상태) | 팔면체마다 Br 만 또는 Cl 만 · **Cl ↔ Y · Br ↔ In** → 순수 [YCl₆]³⁻ · [InBr₆]³⁻ | [인쇄] p.6 · `Fig. 5` · 원인은 *"perhaps"* 크기 · 결합 세기 (계산 없음) |
| 안정 (볼록 껍질 위) | Li₃InBr₆ · Li₃YBr₆ · Li₃InCl₆ · Li₃In₀.₅Y₀.₅Br₆ · Li₃In₀.₅Y₀.₅Br₃Cl₃ | [인쇄] p.6 · SI `Table S3` · `txt_p6_stable_five_ehull_3mev_table_s5_ref` |
| 준안정 E_hull | Li₃InBr₄Cl₂ · Li₃InBr₃Cl₃ · Li₃InBr₂Cl₄ · Li₃In₀.₂₅Y₀.₇₅Br₆ · Li₃In₀.₇₅Y₀.₂₅Br₆ = **1** · Li₃In₀.₂₅Y₀.₇₅Br₄Cl₂ = **2** · Li₃In₀.₇₅Y₀.₂₅Br₂Cl₄ = **3** meV/atom | [인쇄] SI `Table S3` (본문은 *"Table S5"* — §10-11) |

- SI `Table S4` 격자는 **조성마다 다른 셀 (2 f.u. · 4 f.u.) · 다른 설정** 이다 (예: Li₃InCl₆ = Li₆In₂Cl₁₂ · β 109.2° / Li₃InBr₃Cl₃ = Li₆In₂Br₆Cl₆ · γ 109.1°) — 조성 사이 a · b · c 를 그대로 견주면 안 된다. (0.75, 0.25) 행은 화학식 **Li₉In₃YBr₆Cl₁₂** (금속 4 개에 Li 9 · Br : Cl 1 : 2 → y = 0.33) 와 격자 (6.808 · 11.760 · 13.081 · 79.7°) 가 (0.75, 1) Li₁₂In₃YBr₂₄ 행과 **똑같다** · (0.25, 1) 행 화학식 **Li₄InY₃Br₂₄** 는 Li 12 가 맞다 [카드 산술] — §10-12.

### 3-4. LIYBC — 수송 (p.6–8 · `Fig. 4b` · SI `Fig. S9`–`S11` · `Table S3` · `Table S5`)

**800 K σ · Ea — 출처마다 다르다**

| (x, y) | 조성 | 800 K σ (S/cm) | Ea — SI `Fig. S9` 범례 | Ea — SI `Fig. S11b` 3D | Ea — SI `Table S3` | 본문 |
|---|---|---|---|---|---|---|
| (0.5, 0.5) | Li₃In₀.₅Y₀.₅Br₃Cl₃ | **0.62** [인쇄] · ≈ 0.61 [판독] | 0.28 | ≈ 0.283 | **0.31** | σ 0.62 · Ea **0.28** |
| (0, 1) | Li₃YBr₆ | ≈ 0.58 [판독] | 0.26 | ≈ 0.264 | 0.29 | Ea **0.29** (AIMD 0.28 대조) |
| (1, 0) | Li₃InCl₆ | **0.57** [인쇄] · **≈ 0.49** [판독] (`Fig. S10` ≈ 0.97) | 0.27 | ≈ 0.269 | 0.24 | σ 0.57 · Ea **0.24** (AIMD 0.20 대조) |
| (0.5, 1) | Li₃In₀.₅Y₀.₅Br₆ | **0.54** [인쇄] · ≈ 0.55 [판독] | 0.27 | ≈ 0.274 | 0.28 | σ 0.54 |
| (1, 0.5) | Li₃InBr₃Cl₃ | **0.51** [인쇄] · ≈ 0.51 [판독] | 0.27 | ≈ 0.271 | **0.23** | σ 0.51 |
| (1, 1) | Li₃InBr₆ | ≈ 0.37 [판독] | 0.26 | ≈ 0.261 | **0.33** | — |
| (1, 0.75) | Li₃InBr₄Cl₂ | ≈ 0.37 [판독] | 0.31 | — | 0.31 | — |
| (1, 0.25) | Li₃InBr₂Cl₄ | ≈ 0.34 [판독] | 0.36 | — | 0.37 | — |
| (0.75, 0.25) | Li₃In₀.₇₅Y₀.₂₅Br₂Cl₄ | ≈ 0.27 [판독] | 0.34 | — | 0.32 | — |
| (0.25, 0.75) | Li₃In₀.₂₅Y₀.₇₅Br₄Cl₂ | ≈ 0.31 [판독] | 0.36 | ≈ 0.356 | 0.34 | — |
| (0.25, 1) | Li₃In₀.₂₅Y₀.₇₅Br₆ | ≈ 0.30 [판독] | 0.30 | — | 0.30 | — |
| (0.75, 1) | Li₃In₀.₇₅Y₀.₂₅Br₆ | ≈ 0.32 [판독] | 0.31 | — | **0.26** | — |

- 800 K σ 판독 = SI `Fig. S9` 의 1000/T = 1.25 점 log(Tσ) 를 σ = 10^(log Tσ)/800 으로 바꾼 값 [판독 · 카드 산술 · log 눈금 ±0.02 → σ ±5 %]. 본문 범위 **0.3–0.62 S/cm** [인쇄] p.7 · `txt_p7_800_1100k_melt_sigma800_03_062` 와 맞는다 (판독 최저 ≈ 0.27). 본문 값 넷 중 0.62 · 0.54 · 0.51 은 판독과 맞고 **Li₃InCl₆ 0.57 만 맞지 않는다** — 같은 x1y0 점이 왼쪽 · 오른쪽 두 패널에서 모두 log Tσ ≈ 2.59 (≈ 0.49 S/cm) 다 [판독] (§10-3).
- 온도 점: SI `Fig. S9` = **1100 · 1000 · 900 · 800 K 네 점** · SI `Fig. S10` = 1200–800 K 다섯 점 [판독]. 본문: *"1100 K 넘으면 녹는 조성이 있어 800–1100 K"* (p.6–7).
- `Fig. S9` 범례 Ea 는 그림 기울기와 맞는다 (예: Li₃InBr₆ 선 1000/T 0.833 → 1.667 에서 log Tσ 3.02 → 1.92 → Ea ≈ 0.26 eV [판독 · 카드 산술: 기울기 × 1000 × ln10 × k_B]) · `Fig. S11b` 3D 점과도 맞는다 → **`Table S3` 의 Ea 열이 다른 출처 (또는 다른 맞춤 창)** 로 보인다 [미확인] — §10-1.
- 3D D (SI `Fig. S11a` · [판독, ±5 %]): Li₃In₀.₅Y₀.₅Br₃Cl₃ ≈ 2.25 · Li₃YBr₆ ≈ 2.3 · Li₃In₀.₅Y₀.₅Br₆ ≈ 2.15 · Li₃InBr₃Cl₃ ≈ 1.75 · Li₃InCl₆ ≈ 1.55 · Li₃InBr₆ ≈ 1.38 · Li₃In₀.₂₅Y₀.₇₅Br₄Cl₂ ≈ 1.35 × 10⁻⁵ cm²/s. 온도는 적혀 있지 않다. **SI `Table S4` 바닥 상태 부피로 Nernst–Einstein (H_r = 1) 을 돌리면 `Fig. S9` 800 K σ 와 +1–7 % 안에서 맞는다** (Br₃Cl₃ 0.66 · Li₃YBr₆ 0.61 · Li₃InCl₆ 0.50 · Li₃InBr₆ 0.38 · Li₃In₀.₅Y₀.₅Br₆ 0.58 S/cm [카드 산술: σ = (N_Li/V) e² D/(k_B · 800 K)]) → `Fig. S11` · `Table S5` 의 D 는 **800 K 값** 으로 보인다 [추정].
- 면 투영 (SI `Table S5` · n = 2): D ab 0.92–2.40 · ac 1.04–2.42 × 10⁻⁵ cm²/s · Ea ab 0.236–0.402 · ac 0.244–0.345 eV [인쇄]. 본문: *"방향별 D 는 반 자릿수 안 · Ea 차이는 불확도 수준 → 방향 선호 없음"* (p.8 · `txt_p8_planar_d_no_directional_preference`). **ab · ac 의 Ea 이름은 `Fig. S11b` 와 뒤바뀌어 있다** — §10-2.
- AIMD 대조 (SI `Fig. S10` · p.7 · `txt_p7_aimd_validation_lyb_029_lic_024`): Li₃YBr₆ **0.29 ± 0.04 대 AIMD 0.28 eV** · Li₃InCl₆ **0.24 ± 0.04 대 0.20 eV** [인쇄, 그림 안 라벨]. AIMD 는 문헌 (SI refs 3 · 4 = 본문 refs 54 · 82) 값이고 범함수는 [미확인].
- Li 경로 (`Fig. 5` · p.7–8 · 800 K · GEMDAT · 등치면 10⁻⁴): ① 면 안 4h(h1) → i1 → i2 (빈 4h) → i3 → 4h(h2) 지그재그 ② 면 사이 4h(h3) → i4 → 4g(g1) → i5 → i6 (빈 4h) → 4g(g2). AIMD 확률 밀도 (SI `Fig. S12` · PBE 150 ps · `Fig. S13` · SCAN 11 ps · 둘 다 800 K) 와 정성적으로 같다 [인쇄].

### 3-5. 비용 (SI `Fig. S14` · SI p.14)

| 방법 | ps 당 시간 (단위 없음) | 하드웨어 |
|---|---|---|
| AIMD PBE | ≈ 7 × 10³ [판독] | CPU 2 노드 · Intel 8452Y 2 개씩 · 72 코어 |
| AIMD SCAN | ≈ 5.5 × 10⁴ [판독] | 같음 |
| MLIP-MD | ≈ 5.7 [판독] | NVIDIA A40 GPU |

- SI 글: *"AIMD 가 MLIP-MD 보다 3–4 자릿수 더 든다"* [인쇄] — 판독 비 PBE/MLIP ≈ 1.2 × 10³ · SCAN/MLIP ≈ 10⁴ [카드 산술]. 원자 수 · 세로축 단위 (초?) 는 적혀 있지 않고, *"원자 수에 따라 AIMD 는 거의 선형 · MLIP 은 선형보다 덜"* 이라는 크기 의존 문장을 받칠 자료 (여러 크기) 는 그림에 없다 [미확인] — §10-13.
- 본문 결론 *"몇 달 → 며칠"* (p.8) 은 셈이 없다.

---

## 4. DFT/계산 방법 ★

- **DFT (p.8–9 · `txt_p9_dft_scan_520ev_kspacing_multihead_lr`)**: VASP **6.3.2** · **SCAN** (meta-GGA) · 평면파 **520 eV** · PAW PBE_54 — Na (2p⁶3s¹) · Zr (4s²4p⁶4d²5s²) · Si · P · Li (1s²2s¹) · Ge (3d¹⁰4s²4p²) · S · Y (4s²4p⁶5s²4d¹) · In (4d¹⁰5s²5p¹) · Cl · Br · O (날짜까지 적음) · Γ 중심 MP **k 간격 ≈ 0.2 Å⁻¹** · 전자 수렴 **10⁻⁵ eV/셀** · 대칭 안 씀. **단일점만** (이완 · AIMD 는 검증용 Fig. S12–S13 뿐). 스핀 · 분산 보정 · 스미어링 언급 없음 [미확인].
- **훈련 자료 만들기 (`Fig. 1` · p.2–3)**:
  1. 조성마다 배열 열거 (도구 · 셀 크기 [미확인] · LIYBC 바닥 상태 찾기는 Ewald 2000 개 · p.6).
  2. MACE-MP 로 에너지 → 조성 공간 볼록 껍질.
  3. **p ∝ exp(−E_hull/k_BT) · T = 800 K** · E_hull 은 *화학식당* · 최저 에너지 구조는 늘 포함.
  4. 고른 구조마다 **MACE-MP NVT 800 K · 15 ps · 1 fs** (앞 5 ps 평형 · 뒤 10 ps 생산).
  5. MD 하나에서 **30 장** 무작위 → 계마다 **약 2500 장** ⇒ MD ≈ 83 개 [카드 산술: 2500/30].
  6. 장마다 **±3 % 무작위 변형** (응력 범위를 넓히려고).
  7. **SCAN 단일점** — *"다중 충실도 (PBE 사전학습 → SCAN 미세조정)"* 가 가능 · 효과적이라는 선행 (refs 6 · 63).
  - 조성 간격: NaSICON Δx = 0.25 (13 조성) · LPGSO Δx = 0.125 (9 조성) · LIYBC 12 조성 [카드 산술 · 인쇄].
- **MLIP (p.9)**: 사전학습 = **MACE-MP-0a medium** (MPTraj · PBE) · **다중 헤드 미세조정** (순진한 미세조정 대신 · 잊음 방지) · 최대 **500 epoch** · 검증 손실이 **20 epoch** 안 줄면 멈춤 · 학습률 **0.01**. 다른 uMLIP 와도 비교했다고 쓰지만 결과는 싣지 않았다. 다중 헤드에 섞은 사전학습 자료 양 · 헤드 가중치 · 훈련/검증 분할 · 에너지 기준 (SCAN ↔ PBE 원자 기준) 은 적혀 있지 않다 [미확인].
- **처음부터 학습 (p.9)**: MACE-MP-0a medium 과 비슷한 꼴 — 은닉 채널 **128** · 상호작용 층 **2** · 최대 상관 차수 **3** · 반경 컷오프 **5.0 Å** · 같은 학습률 · 조기 멈춤.
- **전도도 MD (p.9 · `txt_p9_md_protocol_2x2x2_berendsen_500ps_1ns`)**: **모든 계 2×2×2 초셀** (무엇의 2×2×2 인지 — 관용 셀인지 바닥 상태 셀인지 — [미확인]; 바닥 상태 셀이면 LIYBC 160–320 원자 [카드 산술: SI `Table S4` 셀 20–40 원자 × 8]) · **NVT · Berendsen** · 800 K 넘으면 **500 ps** (앞 100 버림) · 800 K 아래 **1 ns** (앞 200 버림). 시간 간격 · 열욕 시간 상수 · 시드 수 [미확인]. NaSICON MC 배열만 **4×4×4** (p.4 · SI `Fig. S3`) — §10-14.
- **후처리 (p.9 · `eq_1_msd` · `eq_2_einstein_d` · `eq_3_arrhenius` · `eq_4_nernst_einstein_haven`)**:
  - 식 (1) MSD(T, t) = (1/N) Σᵢ |Rᵢ(t) − Rᵢ(0)|² (pymatgen · tracer · 움직이는 이온 N 개 평균).
  - 식 (2) D(T) = (1/2n) lim d MSD/dt · **n = 3** · 면 투영은 궤적을 면에 사영하고 **n = 2** (SI `Fig. S11`).
  - 식 (3) D(T) = D₀ exp(−Ea/k_BT) · **Ea 오차 = 맞춤의 표준편차**.
  - 식 (4) σ(T) = N q² D / (V k_B T H_r) · **H_r = 1** (상관 무시).
  - MSD 맞춤 창 · 원점 처리 [미확인].
- **경로 해석**: GEMDAT (ref 64) · 확률 밀도 등치면 **10⁻⁴ Å⁻³** (본문 p.7) — 그림 캡션 · SI 캡션은 *"Å⁻¹"* (§10-15) · 틈새 자리는 GEMDAT 이 찾은 고확률 자리.

---

## 5. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | 작업 흐름 — 위 (점선 상자) = 훈련 자료 만들기 (열거 → MACE-MP 볼록 껍질 → 볼츠만 p → MACE-MP MD → 무작위 장 → DFT) · 아래 = 다중 헤드 미세조정 → MLIP | 우리 MLIP 미세조정 · 능동학습 설계의 꼴 (§8 ①) |
| `Fig. 2` | NaSICON (a) 구조 · (b) 훈련 크기별 E · F · σ RMSE (6 점) · (c) 생성 에너지 · 볼록 껍질 (meV/f.u.) · (d) 훈련 크기별 Ea (왼 축) · log σ₃₀₀°C (오른 축) + MACE-MP 원본 + 실험 띠 + MC 배열 (흐린 별) | 훈련 크기 수렴 시험의 보고 꼴 · MACE-MP 연화 (Ea −0.15 eV) 의 사례 |
| `Fig. 3` | LPGSO (a) 구조 · (b) 생성 에너지 (meV/atom) · (c) α · β-Li₃PS₄ · (d) Li₃.₅P₀.₅Ge₀.₅S₂O₂ · (e) Li₄GeO₄ (Cmcm) 의 log(Tσ) 대 1000/T | **그림 안 인용 번호 (62 · 63 · 48 · 64 · 65) 가 캡션 · 참고문헌 (66 · 67 · 50 · 68 · 69) 과 다르다** (§10-16) · Li₄GeO₄ 이탈점 위치 (§10-9) |
| `Fig. 4` | LIYBC (a) C2/m 구조 (Li 4g · 4h) · (b) 삼각 조성도 — 원 색 = Ea · 실선 원 = 안정 · 점선 원 = 준안정 · 바탕 등고선 = log σ₈₀₀K (−0.52 … −0.20) · 껍질 묶음선 둘 | 원 색은 `Fig. S9` Ea 를 따른다 (Li₃InBr₆ 가 옅은 색 = ≤ 0.27) · `Table S3` 과 다름 (§10-1) · 등고선은 세 변 위 점만으로 내삽 · Li₃InCl₆ 꼭짓점 둘레 바탕이 회청색 (≈ −0.36 · 0.44 S/cm [판독]) 이라 본문 0.57 (log −0.24 · 주황) 이 아니라 `Fig. S9` 쪽 (§10-17) |
| `Fig. 5` | Li₃In₀.₅Y₀.₅Br₃Cl₃ 800 K Li 확률 밀도 (a 축 · b 축 보기) · 바닥 상태 Li (녹색) · GEMDAT 틈새 (흰색) · 경로 둘 (빨강 면 안 · 파랑 면 사이) | 경로 표기 꼴 · 순수 [YCl₆] · [InBr₆] 팔면체 그림 |
| `Fig. S1` | NaSICON 훈련 크기별 아레니우스 (800–1200 K 다섯 점 · 선은 600 K 까지) | σ₃₀₀°C 가 외삽이라는 근거 |
| `Fig. S2` | NaSICON Na 확률 밀도 (800 K) | 정성 |
| `Fig. S3` | PO₄/SiO₄ 배열 — 바닥 상태 대 MC 두 예 (4×4×4) | 2×2×2 규약과 다름 (§10-14) |
| `Fig. S4` | LPGSO 훈련 크기 수렴 (E · F · σ) | 2500 끝점 ≈ 0.9 · 27 · 0.6 [판독] ↔ `Table S2` 0.6 · 36.5 (§10-8) |
| `Fig. S5` | β-Li₃PS₄ Li 확률 밀도 (800 K) | 정성 |
| `Fig. S6` | 미세조정 모델 Li₄GeO₄ 800 K 쌍분포 (Li–Li 첫 봉우리 ≈ 2.5 Å [판독]) | 불안정 점검 꼴 (§8 ④) |
| `Fig. S7` | 처음부터 학습 모델 같은 그림 — **Li–Li ≈ 0.7 Å 봉우리** | 같음 |
| `Fig. S8` | LIYBC 훈련 크기 수렴 | 2500 끝점 0.6 · 19.2 · 0.3 — 본문과 같음 |
| `Fig. S9` | LIYBC 아레니우스 세 변 (왼 Li₃InBr₆ᵧCl₆₋₆ᵧ · 가운데 Li₃InₓY₁₋ₓBr₆ · 오른 x + y = 1) · 1100–800 K 네 점 · 범례 Ea | 800 K σ 판독 (§3-4) · `Table S3` 과 Ea 다름 |
| `Fig. S10` | Li₃InCl₆ · Li₃YBr₆ 아레니우스 + 문헌 AIMD | LIC 점이 `Fig. S9` 와 다름 (≈ 0.97 대 0.49 S/cm · §10-3) |
| `Fig. S11` | (a) 3D · ab · ac D 막대 · (b) Ea — 일곱 조성 | `Table S5` 와 ab/ac Ea 뒤바뀜 (§10-2) |
| `Fig. S12` | AIMD (PBE · 150 ps · 800 K) Li 확률 밀도 | 정성 검증 |
| `Fig. S13` | AIMD (SCAN · 11 ps · 800 K) Li 확률 밀도 — 다시 자름 | 11 ps 는 짧음 (§10-18) |
| `Fig. S14` | ps 당 비용 PBE · SCAN · MLIP — 다시 자름 | 세로축 단위 · 원자 수 없음 (§10-13) |
| `Table S1` | NaSICON σ₃₀₀°C · Ea (§3-1) — 다시 자름 | 캡션 673 K ↔ 300 °C (§10-7) |
| `Table S2` | 미세조정 대 처음부터 RMSE — 다시 자름 | 본문 · 수렴 그림과 다른 값 (§10-8) |
| `Table S3` | LIYBC E_hull · Ea — 다시 자름 | Ea 열이 그림과 다름 (§10-1) |
| `Table S4` | LIYBC 격자 — 다시 자름 | 두 행 오기 · 복사 (§10-12) |
| `Table S5` | LIYBC 면 투영 D · Ea — 다시 자름 | ab/ac Ea 이름 뒤바뀜 (§10-2) |

**직접 크게 본 그림**: 본문 `Fig. 1`–`5` · SI `Fig. S1`–`S14` 전부 원 해상도로 열었다. `Fig. 4b` 는 꼭짓점 둘레를 따로 확대했다. 표 다섯 장도 다시 자른 뒤 열어 PDF 글과 대조했다.

**글 · 식 크롭 (근거 문단 · 24 장)**: `txt_p2_boltzmann_selection_800k` · `txt_p3_training_md_800k_30frames_2500_strain_scan` · `txt_p4_nasicon_rmse_adopt_2500` · `txt_p4_nasicon_ea_002_macemp_015_lower` · `txt_p4_mc_4x4x4_ordering_008_01` · `txt_p4_lpgso_ef_178_vs_182_ea_029` · `txt_p4_li3ps4_alpha_026_beta_044` · `txt_p5_li4geo4_cmcm_077_vs_081` · `txt_p5_pmn21_cmcm_generality_claim` · `txt_p6_composition_set_x_omits_075` · `txt_p6_ewald_2000_enumeration_rmse_06_192_03` · `txt_p6_4g_full_4h_50_625_pure_polyhedra` · `txt_p6_stable_five_ehull_3mev_table_s5_ref` · `txt_p7_800_1100k_melt_sigma800_03_062` · `txt_p7_aimd_validation_lyb_029_lic_024` · `txt_p7_best_br3cl3_062_ea_028` (두 단을 위아래로 붙임) · `txt_p8_planar_d_no_directional_preference` · `txt_p8_others_one_order_lower_claim` · `txt_p9_dft_scan_520ev_kspacing_multihead_lr` · `txt_p9_md_protocol_2x2x2_berendsen_500ps_1ns` · 식 `eq_1_msd` · `eq_2_einstein_d` · `eq_3_arrhenius` · `eq_4_nernst_einstein_haven`.

### 5a. 절별 결과 — 본문 순서대로

#### 5a-0. 서론 (p.1–2)

- MLIP 계보 (GAP · MTP · NN · GNN · NequIP · MACE) 와 uMLIP (MP · AFLOW · OQMD · Alexandria · OMAT24 · MatPES 로 학습한 MACE-MP · eSEN · SevenNet · BAMBOO) 를 정리하고, **MACE-MP-0a 다중 헤드 미세조정** 을 고른 이유 (적은 자료 · 잊음 방지) 를 댄다.
- 대상 셋: 오래된 기준 NaSICON (40 년 실험 · 계산 이력) · 황화물+산화물 섞음 LPGSO (Li₃PS₄ 의 전도도 + Li₄GeO₄ 의 안정성) · 할라이드 LIYBC (꼭짓점 Li₃InBr₆ · Li₃YBr₆ · Li₃InCl₆ 실험 σ 0.03–4.03 mS/cm 범위 [인쇄]).
- 주장: *"하나의 미세조정 모델로 사원계 조성 공간 전체의 에너지 지형을 정확히"* (p.2).

#### 5a-1. 훈련 자료 작업 흐름 (p.2–3 · `Fig. 1`)

- 위 §4 의 7 단계. 핵심 선택은 **볼츠만 E_hull 가중 (800 K)** 과 **최저 구조 강제 포함**, 그리고 **PBE uMLIP 로 흔든 구조에 SCAN 라벨** 을 붙이는 다중 충실도.
- 주의: 구조를 흔드는 MD 가 **연화된 PBE 모델** (NaSICON 에서 Ea 0.15 eV 낮음) 이라, SCAN 지형에서 중요한 영역 (장벽 꼭대기 쪽) 이 덜 뽑힐 수 있다 — 논문은 다루지 않는다 (§10-19).

#### 5a-2. NaSICON 기준 (p.3–4 · `Fig. 2` · SI `Table S1` · `Fig. S1`–`S3`)

- 훈련 크기 수렴: E · F · σ RMSE 가 크기와 함께 줄고, 1000 이상에서도 F · σ 가 계속 줄어 *"자료를 더 늘리면 더 좋아질 것"* [인쇄]. 2500 모델 채택.
- 미세조정은 PBE→SCAN 이라 MACE-MP 원본과 에너지 비교에서 뺐다 (`txt_p4_nasicon_rmse_adopt_2500`).
- 볼록 껍질 x = 0 · 2 · 3 안정 (선행과 같음). Ea 는 50 개만으로도 0.02 eV 안 · σ₃₀₀°C 는 *"대략 같은 자릿수"* (실험의 0.29–0.57 배 [카드 산술: 0.058–0.080 대 0.14–0.20]).
- MACE-MP 원본은 σ 가 가장 맞지만 Ea 가 0.15 eV 낮다 → 저자는 *"σ 차이는 범함수 차일 수 있고, Ea 가 더 정확하다"* 로 정리한다. ⇒ **σ 가 맞는 것은 연화로 낮아진 Ea 와 고온 외삽이 겹친 결과** 일 수 있다 (§10-20).
- MC 로 만든 PO₄/SiO₄ 무질서 배열은 σ 를 0.08 → ≈ 0.1 S/cm 로 올린다 — 배열이 σ 를 바꾼다는 선행 (ref 44) 과 같은 방향.

#### 5a-3. LPGSO 기준 (p.4–5 · `Fig. 3` · SI `Fig. S4`–`S5`)

- Li 등 (ref 50) 의 Pnma 숙주 구조 · Δx = 0.125 · 약 2500. 볼록 껍질이 SCAN 결과와 닮았고, 안정상 Li₃.₅P₀.₅Ge₀.₅S₂O₂ 의 배열 · 생성 에너지 (−178 대 −182 meV/atom) 가 같다.
- Li₃.₅P₀.₅Ge₀.₅S₂O₂ Ea ≈ 0.29 eV — 실험 없음 · 문헌 AIMD 두 편의 σ 가 서로 자릿수 차 · 모델 σ 는 그 사이.
- Li₃PS₄ α · β: 실험과 거의 겹친다 (Ea 0.26 · 0.44 대 0.20 · 0.41). γ (Pmn2₁) 는 계산하지 않았다 — 그런데 p.5 는 *"Pmn2₁ · Cmcm 같은 다른 공간군에 성공"* 이라 적는다 (§10-6).
- Li₄GeO₄: 숙주 Pnma 는 가상의 준안정상 (Cmcm 보다 30 meV/atom 높음) → 훈련에 없던 **Cmcm** 으로 Ea 0.77 ± 0.27 대 실험 0.81. 오차가 Ea 의 35 % [카드 산술: 0.27/0.77] 라 *"excellent agreement"* 는 과하다 (§10-9).

#### 5a-4. 처음부터 학습 대 미세조정 (p.5 · SI `Table S2` · `Fig. S6`–`S7` · SI p.7–8)

- 처음부터 학습한 모델은 정확도가 *"조금"* 낮고 (본문) MD 에서 에너지가 발산하거나 *"폭발"* 한다. LPGSO 에서는 Li–Li 척력을 배우지 못해 **Li–Li 0.7 Å** 쌍이 생겨 확산 경로 · D 가 무의미해진다.
- SI 글 (p.8) 은 *"검증 오차는 방법끼리 비슷하다 (Table S2)"* 와 *"미세조정이 에너지 · 힘 오차를 크게 줄인다"* 를 한 문장에 함께 쓴다 — NaSICON 에너지 0.3 대 1.2 (4 배) 를 *"비슷하다"* 로 보기는 어렵다 (§10-8).

#### 5a-5. LIYBC 구조 · 안정성 (p.5–6 · `Fig. 4` · SI `Table S3`–`S4` · `Fig. S8`)

- C2/m 숙주 (CCP · 관용 셀 2 f.u. 20 원자 · Li 4g · 4h 부분 점유 · ICSD 122395 · 29957). 조성마다 Ewald 2000 배열 → 미세조정 모델 정적 에너지로 바닥 상태.
- 4g 는 다 채우고 4h 는 50–62.5 % → 빈 4h 가 틈새. Li₃In₀.₅Y₀.₅Br₃Cl₃ 는 **Cl–Y · Br–In 으로 나뉜 순수 팔면체** (섞인 팔면체 없음).
- 안정 5 · 준안정 7 (E_hull 1–3 meV/atom) → *"엔트로피 없이도 준안정 · 합성 가능"* 으로 보고 모두 동역학에 넣음.
- 주의: 배열은 **조성마다 바닥 상태 하나** (작은 셀 열거) 다. 실험 C2/m 은 Li 부분 점유 · 무질서인데 MD 는 질서 바닥 상태에서 시작한다. 순수 팔면체 분리도 1×2×2 이하 셀 · 0 K 정적 에너지의 결과라 유한 온도 혼합 (배열 엔트로피) 을 넣으면 달라질 수 있다 — NaSICON 에서는 MC 배열을 따로 봤지만 LIYBC 에서는 하지 않았다 (§10-21).

#### 5a-6. LIYBC 수송 (p.6–7 · `Fig. 4b` · SI `Fig. S9`–`S10`)

- MD 800–1100 K (1100 K 넘으면 녹는 조성) · **800 K σ 를 성능 지표로** 씀 · Ea 는 원 색 · σ₈₀₀K 는 등고선 (세 변 위 점으로 내삽).
- 모든 조성 σ₈₀₀K 0.3–0.62 S/cm (같은 자릿수). 꼭짓점 Li₃YBr₆ · Li₃InCl₆ 은 문헌 AIMD 와 Ea (0.29/0.28 · 0.24/0.20) · σ (같은 자릿수 · 일부 겹침) 가 맞는다.
- 상온 σ · 상온 순위는 계산하지 않았다 (실험 비교 없음).

#### 5a-7. LIYBC 확산 기전 (p.7–8 · `Fig. 5` · SI `Fig. S11`–`S13` · `Table S5`)

- 최고 Li₃In₀.₅Y₀.₅Br₃Cl₃ (0.62 S/cm · 0.28 eV) · 줄마다 최고 Li₃InBr₃Cl₃ 0.51 · Li₃In₀.₅Y₀.₅Br₆ 0.54 · 꼭짓점 Li₃InCl₆ 0.57 S/cm (`txt_p7_best_br3cl3_062_ea_028` · Li₃InCl₆ 는 그림에서 ≈ 0.49 [판독] — §10-3). 그런데 Li₃In₀.₅Y₀.₅Br₆ 줄 (가운데 변) 의 꼭짓점 Li₃YBr₆ 은 ≈ 0.58 [판독] 로 0.54 보다 높아 *"그 줄에서 최고"* 는 혼합 조성만 따진 말이다 (§10-22).
- 경로 둘 (면 안 4h–4h · 면 사이 4g–4g–4h) · 중간 자리 i2 · i6 = 빈 4h. Park 등 (ref 82) 의 Li₃MX₆ 경로와 같다. AIMD (PBE 150 ps · SCAN 11 ps) 확률 밀도와 정성적으로 같다.
- 면 투영 D · Ea: 방향별 D 반 자릿수 안 · Ea 차이는 불확도 수준 → **방향 선호 없음**. 단, 면 투영 D 는 *"그 면에서의 경로 전체 확산이 아니며 비교용"* 이라 저자가 스스로 적는다.

#### 5a-8. 토론 · 결론 (p.8)

- 작업 흐름이 *"몇 달 → 며칠"* · 약 2500 장으로 충분 · **훈련 크기 수렴 시험은 늘 하라** · 미세조정이 uMLIP 의 계통적 연화 (ref 84) 를 고치고 meta-GGA 로 충실도를 올린다.
- LIYBC: Li₃In₀.₅Y₀.₅Br₃Cl₃ 최고 0.62 S/cm · *"다른 조성은 한 자릿수 낮다"* (§10-5) · 다가 음이온 혼합의 배열 엔트로피가 Ea 를 낮출 수 있다 (ref 85 · 계산 없음) · 조성마다 경로 선호가 다르다 (면 투영 Ea 표의 차이를 말하는 듯 — 바로 앞 결과 절은 *"방향 선호 없음"*) · *"Li/Na-ion kinetics"* (할라이드는 Li 만).
- 앞으로: 오차 정량화 · 증류 · 가속.

### 5b. 그림 판독 표 — 허용 오차와 대조

| 그림 | 판독 | 오차 (눈금) | 원문 값과 대조 |
|---|---|---|---|
| `Fig. 2b` | 2500 끝점 E 0.5 · F 17.5 (≈ 1.35 %) · σ 0.4 | ±0.05 · ±0.5 · ±0.05 | 본문 0.5 · 17.5 · 0.4 와 같음 · `Table S2` 0.3 · 14.4 와 다름 |
| `Fig. 2c` | x = 2 껍질 ≈ −300 meV/f.u. | ±10 | 본문 수치 없음 |
| `Fig. 2d` | 실험 Ea 띠 ≈ 0.272–0.301 · σ 띠 log −0.85 … −0.70 · 2500 별 log ≈ −1.12 · MC 별 ≈ −1.0 | ±0.005 · ±0.03 | `Table S1` 0.080 (log −1.10) · 실험 0.14–0.20 (log −0.85 … −0.70) 과 맞음 |
| `Fig. S1` | 점 1200–800 K 다섯 · 2500 선 600 K 에서 log Tσ ≈ 1.65 | ±0.02 | σ₃₀₀°C = 축 밖 외삽 |
| `Fig. 3b` | x = 0.5 최저 ≈ −177 meV/atom | ±3 | 본문 −178 과 맞음 |
| `Fig. 3c`–`3e` | 온도 점 (§3-2) · 라벨 Ea | 라벨 그대로 | 본문과 같음 · Li₄GeO₄ 1100 K 이탈 |
| `Fig. 4b` | 원 색 (Li₃InBr₆ · Li₃YBr₆ · 최고 조성 옅음 ≤ 0.29 · (1, 0.25) · (0.25, 0.75) 진함 ≈ 0.36) · Li₃InCl₆ 꼭짓점 둘레 바탕 ≈ −0.36 | 색 ±0.01 eV · 바탕 ±0.04 | 원 색 = `Fig. S9` Ea · 바탕은 `Fig. S9` 쪽 (본문 0.57 아님) |
| SI `Fig. S4` · `S8` | 끝점 (§3-2 · §3-3) | ±0.05 · ±1 · ±0.05 | S8 = 본문 · S4 ↔ `Table S2` 다름 |
| SI `Fig. S6` · `S7` | Li–Li 첫 봉우리 ≈ 2.5 Å (미세조정) · ≈ 0.72 Å (처음부터) | ±0.05 Å | SI 글 *"≈ 0.7 Å"* 와 같음 |
| SI `Fig. S9` | 800 K log Tσ 12 개 (§3-4) · 같은 조성은 두 패널에서 같은 값 | ±0.02 | 본문 0.62 · 0.54 · 0.51 · 범위 0.3–0.62 와 맞음 · **Li₃InCl₆ 0.57 은 ≈ 0.49 로 읽힘** |
| SI `Fig. S10` | 800 K LIC log Tσ ≈ 2.89 · LYB ≈ 2.67 | ±0.02 | LYB 는 S9 와 같음 · **LIC 는 S9 (≈ 2.59) 와 다름** |
| SI `Fig. S11` | 3D D 일곱 (§3-4) · Ea 21 점 | D ±5 % · Ea ±0.003 | D 는 `Table S5` 와 맞음 · **ab/ac Ea 이름 뒤바뀜** |
| SI `Fig. S14` | PBE ≈ 7 × 10³ · SCAN ≈ 5.5 × 10⁴ · MLIP ≈ 5.7 | ±10 % | SI 글 *"3–4 자릿수"* 와 맞음 |

---

## 6. Post-processing ★

- **MSD → D → Arrhenius → Nernst–Einstein (H_r = 1)** — pymatgen (식 1–4). tracer D (자기 확산) 를 σ 로 바꾸므로 상관 이동은 빠진다. 면 투영 D 는 궤적 사영 + n = 2.
- **GEMDAT 확률 밀도** 등치면 10⁻⁴ (단위 혼동 §10-15) · 고확률 틈새 자리 추출 · 경로는 등치면 연결성 · 점유 자리로 *"눈으로"* 정한다 (정량 장벽 · NEB 없음).
- **볼록 껍질** (미세조정 모델 정적 에너지 · 꼭짓점 기준) · **E_hull 볼츠만 가중** (구조 고르기).
- **관측과 해석의 경계**: 관측 = 미세조정 모델이 기준 계 Ea · 껍질을 실험 · SCAN 에 맞춘다 · LIYBC 800 K σ 가 0.3–0.62 S/cm · 경로 둘. 해석 = *"Li₃In₀.₅Y₀.₅Br₃Cl₃ 가 가장 유망 · 실험 탐색할 만하다"* — 상온 순위 · 실험 · 배열 무질서 · 통계 오차 없이 800 K 단일 궤적 순위에 기댄다.

## 7. 우리 DFT 대비 (comp1 / modelc) → `litdb/our_dft_baseline.md`

| 항목 | [Deng25MLIP] | 우리 | 차이 · 판정 |
|---|---|---|---|
| 계 | NaSICON · LPGSO · Li₃PS₄ · Li₄GeO₄ · 할라이드 LIYBC (C2/m) | argyrodite Li₆PS₅Cl / modelc (F-43m) | **겹치는 계 없음** — 값 비교 0. 황화물은 β/α-Li₃PS₄ 하나 |
| 힘 모델 | MACE-MP-0a + SCAN 다중 헤드 미세조정 (계마다 ≈ 2500) | UMA-s-1p1 (omat) 그대로 (`our_dft_baseline.md` 머리 주석 · comparison §J-0b) | 우리는 미세조정 없음. 이 논문은 *"PBE uMLIP 원본이 Ea 를 0.15 eV 낮춘다 (NaSICON)"* 를 보였다 — 우리 계에서 같은 크기의 연화가 있다는 근거는 아니다 (계 · 모델 다름) |
| MD | Berendsen NVT · 2×2×2 · 500 ps–1 ns · 800–1200 K (LIYBC 800–1100) · 온도마다 궤적 하나 | `our_dft_baseline.md` 상단 표 · 주석 (단일 궤적 · 멀티시드 비교는 modelc 3 시드) | 둘 다 단일 궤적 계열 — 이 논문의 7–9 % 순위 차를 가리지 못하는 사정은 우리 `HZ-sigma-ratio-non-citable` · `HZ-singleseed-sigma-1p33x` 와 같은 꼴 |
| σ 환산 | NE · H_r = 1 | NE · Haven = 1 (`our_dft_baseline.md` "## 비교 시 주의 (방법 의존성)") | 같은 관례 — 수치 비교는 하지 않는다 |
| Ea 오차 | 아레니우스 맞춤 표준편차 (0.01–0.08 eV) | 단일 궤적 (오차막대 없음) / 3 시드 | 맞춤 표준편차는 궤적 사이 산포를 담지 않는다 (§10-4) |
| DFT 라벨 | SCAN · 520 eV · k 0.2 Å⁻¹ | QE PBE (comp1 · modelc) | 범함수 다름 — 이 논문의 SCAN 수치를 우리 PBE 옆에 놓지 않는다 |

## 8. 적용 인사이트

- ① **훈련 구조를 고르는 꼴** — 조성마다 배열을 열거하고 uMLIP 로 E_hull 을 매긴 뒤 **볼츠만 가중 (800 K) 으로 고르되 최저 구조는 강제 포함**, 고른 구조마다 uMLIP MD 로 흔들어 30 장 · **±3 % 변형** 으로 응력 범위를 넓힌다. 우리 modelc · 도핑 셀 미세조정 (하게 되면) 의 자료 설계에 그대로 쓸 수 있는 꼴이다. 단, 흔드는 MD 가 연화된 모델이면 장벽 영역이 덜 뽑힐 수 있다 (§10-19) — 미세조정 모델로 한 번 더 뽑는 능동 단계가 필요할 수 있다.
- ② **훈련 크기 수렴 시험의 보고 꼴** — 50 → 2500 에서 E · F · σ RMSE 와 **Ea · σ 를 함께** 그린다 (`Fig. 2b` · `2d`). Ea 는 50 개에서도 0.02 eV 안이었다 — "물성이 수렴하는 크기" 와 "RMSE 가 수렴하는 크기" 가 다르다는 보기.
- ③ **처음부터 학습한 모델의 붕괴 점검** — 짧은 고온 MD 에서 동종 원자 g(r) 을 그려 비물리적 근접 (Li–Li 0.7 Å) 이 있는지 본다. RMSE 가 비슷해도 MD 가 무너질 수 있다는 실례 (SI `Fig. S6`–`S7`).
- ④ **고온 순위를 상온 순위로 읽지 않기** — 800 K σ 순위는 Ea 가 0.05 eV 다르면 300 K 에서 3.3 배 [카드 산술: exp(0.05/k_B × (1/300 − 1/800))] 뒤집힐 수 있다. 우리 MLIP-MD (600–1000 K) 순위를 말할 때도 외삽 온도 · Ea 차 · 궤적 수를 같이 적는다.
- ⑤ **표 ↔ 그림 Ea 를 맞대 보기** — 이 논문은 같은 조성의 Ea 가 표 · 두 그림에서 세 갈래다. 우리 원장 · 덱도 Ea 를 한 곳 (원장) 에서만 가져오고, 그림 범례는 원장에서 다시 만든다.

## 9. 인용 가능 문장

- "Fine-tuning a universal MLIP (MACE-MP-0a, PBE) with ~2500 SCAN single-point calculations via a multi-head strategy corrected the activation energy of Na₃Zr₂Si₂PO₁₂ from 0.15 eV (pre-trained) to 0.27–0.30 eV, within 0.02 eV of experiment [Deng25MLIP, SI Table S1]." — 방법 소개 · 연화 보정 사례.
- "Training structures were selected by Boltzmann weighting of the energy above the convex hull (T = 800 K) and perturbed by uMLIP MD and ±3% random strain before DFT labelling [Deng25MLIP, Fig. 1]." — 방법 인용.
- "A MACE model trained from scratch on the same ~2500 structures produced unphysical Li–Li distances (~0.7 Å) in MD, whereas the fine-tuned model did not [Deng25MLIP, SI Fig. S6–S7]." — 처음부터 학습의 불안정 사례.
- ⛔ *"Li₃In₀.₅Y₀.₅Br₃Cl₃ is the best ionic conductor in the LIYBC system"* 는 **"at 800 K in single-trajectory MLIP-MD"** 를 붙이지 않으면 인용하지 않는다.

## 10. 주의 / 한계 · 비판 ★

1. **LIYBC Ea 가 세 출처에서 다르다** — SI `Table S3` 대 `Fig. S9` 범례: Li₃InBr₆ **0.33 대 0.26** · Li₃InBr₃Cl₃ 0.23 대 0.27 · Li₃InCl₆ 0.24 대 0.27 · Li₃In₀.₅Y₀.₅Br₃Cl₃ **0.31 대 0.28** · Li₃YBr₆ 0.29 대 0.26 · Li₃In₀.₇₅Y₀.₂₅Br₆ 0.26 대 0.31 · (0.75, 0.25) 0.32 대 0.34 · (0.25, 0.75) 0.34 대 0.36 · Li₃InBr₂Cl₄ 0.37 대 0.36 (같은 것: (1, 0.75) 0.31 · (0.25, 1) 0.30 · (0.5, 1) 0.28 대 0.27). `Fig. S11b` 3D 점과 `Fig. 4b` 원 색은 `Fig. S9` 를 따른다 [판독]. 본문은 최고 조성 Ea 에 그림 값 (0.28 · p.7) 을, 꼭짓점 AIMD 대조에 표 값 (Li₃YBr₆ 0.29 · Li₃InCl₆ 0.24 · p.7) 을 쓴다 — 후자는 `Fig. S10` 라벨과 같아 `Table S3` 이 S10 류 (1200 K 포함 다섯 점?) 맞춤에서 온 것으로 보인다 [추정 · 미확인]. **어느 Ea 로 순위를 매기느냐에 따라 "Ea 최저" 조성이 Li₃InBr₃Cl₃ (표) · Li₃InBr₆ = Li₃YBr₆ (그림) 로 갈린다.**
2. **SI `Table S5` ab · ac Ea 이름 뒤바뀜** — `Fig. S11b` 의 일곱 조성 ab/ac Ea 가 표에서는 ac/ab 로 들어가 있다 (예: Li₃YBr₆ 그림 ab ≈ 0.283 · ac ≈ 0.236 ↔ 표 ab 0.236 · ac 0.283 · Li₃InCl₆ 그림 ab ≈ 0.259 · ac ≈ 0.352 ↔ 표 ab 0.352 · ac 0.259) [판독]. D 는 그림 · 표가 같은 이름으로 맞는다. 어느 쪽이 맞는지 [미확인] — 결론 (방향 선호 없음) 에는 영향이 적지만 면별 Ea 인용은 막힌다.
3. **Li₃InCl₆ 800 K σ 가 세 가지** — 본문 p.7 **0.57 S/cm** [인쇄] · SI `Fig. S9` x1y0 (왼 · 오른 패널 둘 다) log(Tσ) ≈ 2.59 → **≈ 0.49** · SI `Fig. S10` log(Tσ) ≈ 2.89 → **≈ 0.97 S/cm** (900 K 도 S9 ≈ 2.78 대 S10 ≈ 3.03) [판독 · 카드 산술]. `Fig. S11a` 3D D ≈ 1.55 × 10⁻⁵ cm²/s 로 낸 Nernst–Einstein 값 0.50 [카드 산술] 과 `Fig. 4b` 꼭짓점 둘레 바탕 (≈ 0.44 [판독]) 은 S9 쪽이다. Li₃YBr₆ 는 S9 · S10 이 같다. 본문 0.57 은 어느 그림과도 맞지 않고, 검증 그림 (S10) 의 Li₃InCl₆ 궤적은 탐색 궤적과 다른 계산이다 — *"AIMD 와 맞는다"* 는 탐색 결과의 검증이 아니다 [미확인].
4. **최고 조성 판정의 통계** — 800 K σ: Li₃In₀.₅Y₀.₅Br₃Cl₃ 0.62 · Li₃YBr₆ ≈ 0.58 · Li₃In₀.₅Y₀.₅Br₆ 0.54 · Li₃InBr₃Cl₃ 0.51 · Li₃InCl₆ ≈ 0.49 [판독] (본문 0.57) — 차이 7–27 %. 온도마다 궤적 하나 · σ 오차 없음 · Ea 오차는 맞춤 표준편차뿐 (궤적 사이 산포 아님). 같은 2×2×2 셀 · 400–800 ps 생산 구간에서 σ 의 궤적 사이 산포는 보고되지 않았다. **300 K 외삽** (σ₃₀₀ = σ₈₀₀ (800/300) exp[−Ea/k_B (1/300 − 1/800)] · 논문은 하지 않음 · 상전이 · 무질서 변화 무시) [카드 산술]: `Fig. S9` Ea 로 Li₃YBr₆ 2.9 > Li₃In₀.₅Y₀.₅Br₆ 2.1 > Li₃InBr₃Cl₃ 2.0 > Li₃InCl₆ 1.9 ≈ **Li₃In₀.₅Y₀.₅Br₃Cl₃ 1.9** > Li₃InBr₆ 1.8 mS/cm · `Table S3` Ea 로 Li₃InBr₃Cl₃ 5.2 > Li₃InCl₆ 4.0 > Li₃In₀.₅Y₀.₅Br₆ 1.7 > Li₃YBr₆ 1.4 > **Br₃Cl₃ 0.92** > Li₃InBr₆ 0.33 mS/cm (Li₃InCl₆ 은 0.49 S/cm 로 셈). **어느 쪽이든 상온에서 Br₃Cl₃ 는 최고가 아니다.**
5. **결론의 "한 자릿수 낮다"** — p.8 *"Other compositions … conductivity lower by one order of magnitude compared to Li₃In₀.₅Y₀.₅Br₃Cl₃"* (`txt_p8_others_one_order_lower_claim`) ↔ p.7 *"all values remain the same order of magnitude, ranging from σ = 0.3 to 0.62"* (`txt_p7_800_1100k_melt_sigma800_03_062`). 결론 문장이 틀렸다 (최저 ≈ 0.27 [판독] 도 최고의 0.44 배).
6. **"Pmn2₁ · Cmcm 에도 일반화"** — p.5 (`txt_p5_pmn21_cmcm_generality_claim`). γ-Li₃PS₄ (Pmn2₁) 는 서론에서 상전이를 소개할 뿐 계산 · 그림이 없다 (`Fig. 3c` = α Cmcm · β Pnma). 실제로 보인 것은 Cmcm 둘 (α-Li₃PS₄ · Li₄GeO₄) 이다.
7. **SI `Table S1` 캡션 "673 K"** — 열 머리 σ₃₀₀°C (= 573 K) · 본문 · `Fig. 2d` 도 300 °C. 어느 온도로 외삽했는지 표만으로 가릴 수 없다. `Fig. S1` 의 2500 선을 573 K 로 늘리면 σ ≈ 0.05–0.06 · 673 K 면 ≈ 0.1 S/cm 로 읽혀 [판독 · 카드 산술 · 판독 오차 큼] 표 0.080 이 그 사이라 판정 불가 [미확인].
8. **검증 RMSE 가 본문 · 그림 · `Table S2` 에서 다르다** — NaSICON 미세조정: 본문 · `Fig. 2b` 0.5 meV/atom · 17.5 meV/Å ↔ `Table S2` **0.3 · 14.4**. LPGSO 미세조정: `Fig. S4` 끝점 ≈ 0.9 · ≈ 27 [판독] ↔ `Table S2` **0.6 · 36.5**. 검증 집합이 다른지 [미확인]. SI p.8 *"비슷하다 … 크게 줄였다"* 는 한 문장 안 자기모순.
9. **Li₄GeO₄ "excellent agreement" · 이탈 온도** — Ea 0.77 ± 0.27 (35 %) 이다. 본문은 *"낮은 온도에서 Arrhenius 이탈"* 이라 하지만 `Fig. 3e` 에서 선 밖 점은 1100 K 이고, 900 · 800 K 점은 실험선 위다 [판독]. 점 넷 중 하나가 빠지면 Ea 가 크게 바뀐다.
10. **조성 집합 문장** — p.6 *"x ∈ {0, 0.25, 0.5, 1}"* 인데 `Fig. 4b` · `Table S3` 에 x = 0.75 조성 둘 (Li₃In₀.₇₅Y₀.₂₅Br₂Cl₄ · Li₃In₀.₇₅Y₀.₂₅Br₆) 이 있다.
11. **"Table S5" 오참조** — p.6 E_hull *"as detailed in Table S5"* → E_hull 은 `Table S3`. (p.8 의 *"Fig. S11 and Table S5"* 는 맞음.)
12. **SI `Table S4` 두 행** — (0.75, 0.25) Li₉In₃YBr₆Cl₁₂: 금속 4 개 (In 3 + Y 1) 에 Li 9 (3 × 4 = 12 이어야) · Br : Cl = 1 : 2 (y = 0.25 면 1 : 3) [카드 산술] · 격자 (6.808 · 11.760 · 13.081 · 79.7°) 가 (0.75, 1) Li₁₂In₃YBr₂₄ 와 소수 셋째 자리까지 같다 → 복사 오류로 보임. (0.25, 1) **Li₄InY₃Br₂₄** 는 Li₁₂ 의 오기.
13. **비용 그림** — `Fig. S14` 세로축 "Time cost per ps" 단위 없음 · 원자 수 · 계 이름 없음. SI 글의 크기 의존 (AIMD 선형 · GPU MLIP 비선형 · H100 은 더 큰 계도) 은 그림에 자료가 없다.
14. **초셀 규약 두 가지** — Methodology *"모든 계 2×2×2"* (p.9) ↔ NaSICON MC *"4×4×4"* (p.4) · SI `Fig. S3` 캡션 *"4×4×4 … 바닥 상태 구조 = 이 연구에서 MD 를 돌린 것"*. NaSICON 바닥 상태 MD 가 어느 셀인지 [미확인]. 2×2×2 의 기준 셀 (관용 · 바닥 상태 · 원시) 도 [미확인].
15. **등치면 단위** — 본문 p.7 *"10⁻⁴ Å⁻³"* ↔ `Fig. 5` 캡션 · SI `Fig. S2` · `S5` · `S12` · `S13` 캡션 *"10⁻⁴ Å⁻¹"*. 확률 밀도는 Å⁻³ 이 맞다.
16. **`Fig. 3` 그림 안 인용 번호** — 그림 범례가 *"experiment⁶²"* · *"experiment⁶³"* · *"AIMD⁴⁸·⁶⁴"* · *"Experiment⁶⁵"* 인데 캡션 · 본문은 refs 66 · 67 · 50 · 68 · 69 다. 출판 참고문헌에서 62 = PBE · 63 = Huang (교차 범함수) · 48 = Ma (NaSICON) · 64 = GEMDAT · 65 = Pradhan — 그림 번호는 옛 원고 번호로 보인다 (≈ 4 밀림).
17. **`Fig. 4b` 등고선 · 꼭짓점** — Li₃InCl₆ 꼭짓점 바로 아래 바탕이 회청색 (≈ −0.36 → ≈ 0.44 S/cm [판독]) 이라 본문 0.57 (log −0.24 · 주황) 이 아니라 `Fig. S9` (≈ 0.49 · log −0.31) 쪽이다 (§10-3). 원이 점을 가려 꼭짓점 값 자체는 못 본다 [판독 · 확신 낮음]. 내부 (x < 1 · y < 1 · x + y > 1) 에는 계산 점이 없고 등고선은 세 변 + 묶음선의 내삽이다.
18. **AIMD 검증의 길이 · 범함수** — LIYBC AIMD 확률 밀도는 PBE 150 ps · SCAN 11 ps (800 K). 11 ps 는 경로 연결성을 보기에 짧고, 미세조정 대상 (SCAN) 과 같은 범함수인 쪽이 짧은 쪽이다. 꼭짓점 Ea 대조는 문헌 AIMD 값 (범함수 [미확인]) 이다.
19. **흔드는 MD 의 편향** — 훈련 구조는 **PBE MACE-MP** 800 K MD 에서 뽑는다. 이 모델은 NaSICON Ea 를 0.15 eV 낮게 준다 (연화) — 즉 장벽 영역을 실제보다 쉽게 넘거나, 반대로 SCAN 에서 중요한 배치를 덜 뽑을 수 있다. 미세조정 모델로 다시 뽑는 능동 단계 · 외삽 진단은 없다.
20. **σ 일치의 해석** — MACE-MP 원본이 σ₃₀₀°C 를 가장 잘 맞춘 것 (0.170 대 0.14–0.20) 은 낮은 Ea 와 800–1200 K → 573 K 외삽이 맞물린 결과일 수 있다. 미세조정 모델은 Ea 는 맞고 σ 는 실험의 0.4–0.57 배다. 저자는 *"범함수 차이일 수 있다"* 고만 한다. H_r = 1 (상관 무시) 도 σ 차이의 후보다.
21. **배열 하나 · 질서 바닥 상태** — LIYBC 는 조성마다 작은 셀 열거의 바닥 상태 하나로 MD 를 돌렸다. 실험 C2/m 은 In/Y · Li 자리 무질서가 있다. 순수 [YCl₆] · [InBr₆] 분리, 경로 둘, 순위 모두 이 한 배열에 달렸다. 결론의 *"배열 엔트로피가 Ea 를 낮출 수 있다"* 는 이 논문이 계산하지 않은 것이다.
22. **"각 줄에서 최고"** — p.7 *"Li₃InBr₃Cl₃ · Li₃In₀.₅Y₀.₅Br₆ 가 각 줄에서 가장 높다"* 는 혼합 조성끼리 비교다. Li₃InₓY₁₋ₓBr₆ 줄의 꼭짓점 Li₃YBr₆ (≈ 0.58 [판독]) 은 0.54 보다 높다.
23. **"Li/Na-ion kinetics"** (p.8 · LIYBC 문단) · *"mixed polyanion"* (할라이드에는 다가 음이온이 없음 · NaSICON 쪽 표현으로 보임) — 문장 옮김 흔적.
24. **응력 정확도와 기계 물성** — 응력 RMSE 0.3–0.4 meV/Å³ (≈ 0.05–0.06 GPa [카드 산술: 1 meV/Å³ = 0.160 GPa]) 를 보고하지만 탄성 · 격자 · 압력 의존 물성은 시험하지 않았다. 이 모델의 응력 정확도를 기계 물성 정확도로 읽으면 안 된다.

## 11. 자세한 분석 — 우리 계획에 무엇을 주나

정독 지시서 (READING_BRIEF §3) 의 이름 순서대로. 이 편은 **MLIP 방법 + 벌크 수송** 논문이라 DEM 계획 이름 대부분에 줄 것이 없다 — 그대로 적는다.

| 이름 | 주는 것 / 못 주는 것 |
|---|---|
| 단계 0–7 (DEM 압축 · 탈압 · 수송 사슬) | **없음.** 입자 · 압력 · 기공률 · 접촉이 없다. 단계 7 (수송) 에 넣을 계수도 줄 수 없다 (할라이드 · 800 K · LPSCl 0) |
| 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 | **없음 (흐름 밖).** 기계 물성 · 소성 · 연화 · 계면 강도가 없다 |
| 단위 시험 U0–U6 | **없음** |
| 조건 R1–R7 | **없음** |
| 랩 기준 (순수 SE 기공률 10–13 % · LPSCl 진밀도 1.64 g/cm³) | 나란히 놓을 숫자 없음 |
| 우리 DEM (18 배 연화 · E_eff 1.35 GPa · Heckel P_y 138 MPa) · MPM (E 1.53 · σ_y 0.30 · ν 0.49) | 견줄 자리 없음. "연화" 라는 말이 겹치지만 이 논문의 연화는 **uMLIP 퍼텐셜 에너지 면의 곡률 과소** (Ea 0.15 eV 낮음) 이고 우리 DEM 18 배 연화 (입자 영률을 일부러 낮춤) 와 다른 개념이다 — 섞지 않는다 |
| 결과 전 대조 항목 | 줄 것은 **방법 쪽 넷** — ① MLIP 미세조정 자료 설계 (볼츠만 E_hull · 최저 구조 강제 · ±3 % 변형 · 상위 범함수 라벨) ② 훈련 크기 수렴을 RMSE 와 물성 (Ea) 둘로 보고 ③ 처음부터 학습 모델의 g(r) 붕괴 점검 ④ 고온 σ 순위 → 상온 순위 외삽 경고 (Ea 0.05 eV ↔ 3.3 배) |
| 흐름 밖 | 우리 UMA 스택을 미세조정할 경우의 자료 크기 기준점 (계마다 ≈ 2500 · Ea 는 50 개부터 0.02 eV 안 — NaSICON) · 다중 헤드로 잊음 방지 · DFT 라벨을 상위 범함수로 바꿀 때 원 모델과 에너지 비교 불가 (기준 다름) |

## 12. 관련 카드

- 같은 교신 그룹 (Zeyu Deng · NUS): `papers/agarwal2026_umlip_applicability_domain_ssb_interfaces.md` (uMLIP 계면 적용 영역 · 미세조정 1 건) · `papers/xie2024_gb_surfaces_electronic_mechanical_solid_electrolytes.md` (입계 · 표면 DFT)
- 미세조정 · 최소 자료: `papers/alghamdi2026_finetuning_strategies_li_diffusion_mace.md` (MACE 미세조정 전략과 Li 확산 — 연화 명제 부분 부정) · `papers/zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill.md` (필요 ab initio 구조 O(10²)) · `papers/tompa2026_finetuning_mlip_foundation_strategies.md` (파운데이션 미세조정 전략 비교) · `papers/kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl.md` (망각 인지 미세조정 reEWC — 이 논문의 다중 헤드와 같은 '잊음 방지' 문제를 Replay + EWC 로 푼 편 · §J-124) · `papers/liu2026_beyond_adam_optimizer_finetuning_mace_lbfgs_refinement.md` (MACE 미세조정 옵티마이저 · §J-122) · `papers/wang2026_umlff_review_softening_forgetting_longrange.md` (uMLFF 연화 · 망각 개관)
- 고온 MLIP-MD → 상온 외삽: `papers/li2025_lpscl_temperature_effects_thermal_expansion_surface_dpmd.md` (온도별 격자 · 저온 외삽 오차 · §J-121 — §10-4 의 300 K 외삽 경고와 같은 문제)
- MLIP × SSB 관점: `papers/phuthi2026_mlip_ssb_perspective.md` · `papers/dutra2025_atomistic_modelling_ml_se_review.md` (본문 ref 42)
- 할라이드 SE: `papers/kim2025_li3ycl6_new_crystal_structure.md` · `papers/he2023_halogen_chemistry_solid_electrolytes.md`
- 확산 통계 · NE: `papers/he2018_statistical_variances_diffusional_aimd.md` · `papers/mccluskey2025_accurate_diffusion_coefficients_uncertainties.md` · `papers/marcolongo_ionic_correlations_failure_nernst_einstein.md`
- 성만 같은 다른 논문: `papers/deng2016_elastic_superionic_electrolytes_dft.md` · `papers/deng2021_mechanical_surface_energy_tester_bond_number.md` · `papers/deng2026_polysulfate_layer_moisture_oxidation_lpsc.md`

정독 출력: `_curation/reading/batch_225.tsv` · `batch_225_findings.md`.

비교 표: `comparison_vs_ours.md` 출처 표 두 곳 (머리 Reference key · §J-0) · **§J-125 방법 원전 블록**. 물성 4 축 (A–D) 행 없음 · DEM 표에는 싣지 않았다.

## 13. 남은 [미확인]

- `Table S3` Ea 열의 출처 (맞춤 창 · 온도 점) — 그림 Ea 와 어긋나는 이유.
- `Table S5` ↔ `Fig. S11b` ab/ac Ea 어느 쪽이 맞는가.
- `Fig. S10` Li₃InCl₆ 자료가 탐색 궤적 (`Fig. S9`) 과 다른 계산인가.
- `Table S1` 의 σ 외삽 온도 (573 K 대 673 K).
- 검증 RMSE 집합 (본문 · 그림 대 `Table S2`).
- 2×2×2 의 기준 셀 · NaSICON 바닥 상태 MD 셀 (2×2×2 대 4×4×4) · MD 시간 간격 · 열욕 상수 · 시드 수 · MSD 맞춤 창.
- 다중 헤드 미세조정의 사전학습 자료 섞는 양 · 헤드 가중 · 훈련/검증 분할 · 에너지 기준 맞추기.
- 문헌 AIMD (Li₃YBr₆ · Li₃InCl₆) 의 범함수.
- 권 · 쪽 (Advance Article 판만 받음).
- → 대부분 Zenodo 15771782 (훈련 자료 · 스크립트 · 구조) 로 풀 수 있다 — 받은 자료에 없음.

## 14. 본문이 가리키나 SI 에 없는 것

| 본문 위치 | 가리키는 곳 | SI 에 실제로 있는 것 | 판정 |
|---|---|---|---|
| p.4 NaSICON σ · Ea | `Table S1` · `Fig. S1` | 표 · 아레니우스 | 있음 · 캡션 673 K 오기 의심 (§10-7) |
| p.4 Na 확률 밀도 · 배열 | `Fig. S2` · `Fig. S3` | 있음 | 있음 |
| p.4 LPGSO 수렴 | `Fig. S4` | 있음 | 있음 |
| p.4 β-Li₃PS₄ 확률 밀도 | `Fig. S5` | 있음 | 있음 |
| p.5 처음부터 학습 | `Table S2` · `Fig. S6` · `S7` · *"More detailed analysis is in SI"* | 표 · g(r) 두 장 · SI p.7–8 글 | 있음 · RMSE 값 어긋남 (§10-8) |
| p.6 LIYBC 수렴 · 격자 | `Fig. S8` · `Table S4` | 있음 | 있음 · 두 행 오기 (§10-12) |
| p.6 E_hull | *"Table S5"* | E_hull 은 `Table S3` | **번호 오기** (§10-11) — 내용은 있음 |
| p.7 아레니우스 · AIMD 대조 | `Fig. S9` · `Fig. S10` | 있음 | 있음 · LIC 자료 다름 (§10-3) |
| p.8 면 투영 | `Fig. S11` · `Table S5` | 있음 | 있음 · ab/ac Ea 뒤바뀜 (§10-2) |
| p.8 AIMD 확률 밀도 | `Fig. S12` · `S13` | 있음 | 있음 |
| p.8 비용 | `Fig. S14` | 있음 | 있음 · 단위 없음 (§10-13) |
| p.9 Data availability | Zenodo 15771782 | (SI 아님) | 받은 자료에 없음 — 사용자 메모대로 |

**사용자에게 받을 SI 는 없다** — 본문이 인용하는 `Table S1`–`S5` · `Fig. S1`–`S14` 가 SI 15 쪽에 다 있다. 원자료 (구조 · 훈련 자료 · 스크립트) 는 Zenodo 에만 있다 (§13 의 [미확인] 대부분을 풀 수 있음).

## 15. 🗨️ Q&A 로그

**Q. 이 논문은 DFT 쪽인가 DEM 쪽인가?**
A. **DFT · MLIP 쪽이다.** SCAN 단일점 DFT 로 라벨을 만들고 MACE-MP 를 미세조정해 MLIP-MD 로 수송을 본다. 입자 · 압축 · 기계 물성은 없다 (응력은 RMSE 로만). 그래서 SE · DFT 축 (INDEX MLIP 절 · comparison 출처 표 · §J) 에만 싣고 DEM 표에는 싣지 않았다. argyrodite 계산이 없어 물성 4 축 행도 만들지 않았다.

**Q. "Li₃In₀.₅Y₀.₅Br₃Cl₃ 가 LIYBC 중 최고 전도체" 를 인용해도 되나?**
A. **조건을 붙여야만.** "800 K · 온도마다 MLIP-MD 궤적 하나에서 σ 가 가장 높았다 (0.62 S/cm)" 까지다. 2 · 3 등 (Li₃YBr₆ ≈ 0.58 · Li₃In₀.₅Y₀.₅Br₆ 0.54) 과의 차이가 7–15 % 라 통계로 가려지지 않고, 300 K 로 외삽하면 어느 Ea 를 써도 최고가 아니다 [카드 산술 · 논문은 외삽하지 않음] (§10-4).

**Q. Li₃In₀.₅Y₀.₅Br₃Cl₃ 의 Ea 는 0.28 인가 0.31 인가?**
A. **원문 안에서 정해지지 않는다.** 본문 · SI `Fig. S9` · `Fig. S11b` 는 0.28, SI `Table S3` 은 0.31 이다. 그림 기울기는 0.28 쪽과 맞는다. 표 값은 다른 맞춤 창에서 왔을 수 있다 (§10-1).

**Q. 이 논문의 미세조정 결과로 "uMLIP 는 Ea 를 0.15 eV 낮춘다" 고 말할 수 있나?**
A. **NaSICON · MACE-MP-0a 에 한해서만.** PBE 사전학습 모델 대 SCAN 미세조정 모델의 차이라 범함수 차 (PBE → SCAN) 와 연화가 섞여 있다. 우리 UMA · argyrodite 에 그 크기를 옮기면 안 된다 (§7).

**Q. 처음부터 학습한 모델이 정말 쓸모없나?**
A. **이 자료 크기 (≈ 2500) 에서는 MD 가 무너졌다.** 검증 RMSE 는 미세조정보다 조금 나쁜 정도 (LPGSO 0.9 대 0.6 meV/atom) 였는데, MD 에서 Li–Li 0.7 Å 쌍이 생겼다. RMSE 만으로 MD 안정성을 판정할 수 없다는 사례다 (§3-2 · §8 ③).

**Q. SI 가 빠진 것이 있나?**
A. **없다.** 다만 본문 p.6 의 *"Table S5"* 는 `Table S3` 의 오기다. 원자료 (훈련 자료 · 스크립트 · 구조) 는 Zenodo 에만 있고 받은 자료에 없다 (§14).

**Q. 우리 연구에 가져올 것은?**
A. **값이 아니라 방법.** MLIP 미세조정 자료를 고르는 꼴 (볼츠만 E_hull · 최저 구조 강제 · ±3 % 변형 · 상위 범함수 라벨) · 훈련 크기 수렴을 RMSE 와 Ea 둘로 보는 보고 · 처음부터 학습 모델 g(r) 붕괴 점검 · 고온 순위 외삽 경고 (§8).

**Q. 같은 그룹의 Agarwal 2026 카드와 어떻게 이어지나?**
A. **같은 교신저자 (Zeyu Deng) 의 MLIP 연작이다.** 이 논문은 벌크 수송에서 미세조정이 잘 된다는 쪽, Agarwal 2026 은 계면에서는 uMLIP 가 계면 교차 자료 없이 미세조정해도 잘 안 된다는 쪽이다. 우리 UMA 판단에는 둘을 함께 놓는다 (벌크 = 미세조정 노선 · 계면 = 별도 검증).
