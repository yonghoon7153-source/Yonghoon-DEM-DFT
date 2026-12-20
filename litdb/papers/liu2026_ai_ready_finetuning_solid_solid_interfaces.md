# An AI-Ready Fine-Tuning Framework for Accurate Machine-Learning Interatomic Potentials in Solid–Solid Battery Interfaces — Liu et al. (arXiv 2026, **preprint**)

> slug `liu2026_ai_ready_finetuning_solid_solid_interfaces` · arXiv **2601.17847v1** [cond-mat.mtrl-sci], **25 Jan 2026** · DOI `n/a (preprint)` · type `MLIP (fine-tuning 방법론) + 실험 보조(EIS/AFM/XRD)` · PDF `a9f742ec-94._An_AIready_finetuning_framework…pdf` · digested `2026-09-09` · status ✅ · SI `8ce81d44-SI.pdf` (24 쪽 · ⚠ **개정판 SI** — 제목 *FIRE: Fine-Tuning and Stress-Testing …* · 12-06 보강 · 끝 절)
> elements: Li, Na, Sb, S, P, Cl, B, O, C, F, Ga, La, Zr, Ta, Nb
> methods: DFT, MLIP, MD, elastic

> **저자 (표지 그대로 · 공동1저자 3인)**: **Xiaoqing Liu**†‡, **Xinyu Yu**¶§, **Yangshuai Wang**∥ (이상 equal contribution), Zhe-Tao Sun¶§, Zedong Luo‡, Kehan Zeng‡, **Teng Zhao\***⊥‡#, **Shou-Hang Bo\***¶@, **Zhenli Xu\***†
> † SJTU 수학과 MOE-LSC/CMA-Shanghai · ‡ SJTU–충칭 인공지능연구원 · ¶ SJTU Future Battery Research Center · § SJTU Global College · ∥ **NUS 수학과** · ⊥ SJTU 자연과학연구원 · # SOG AI-Technology Co. Ltd. · @ SJTU 화학화공
> 교신: `zhaoteng_sjtu@sjtu.edu.cn` · `shouhang.bo@sjtu.edu.cn` · `xuzl@sjtu.edu.cn`

---

## 0. ⚠ 이 digest 를 읽기 전에 — 세 가지 경고

### 0-1. **동료심사 안 됐다**
arXiv v1 (2026-01-25) 이고 저널 게재 표시가 없다. 본문 21 pp 중 **참고문헌이 8 pp** 다.
⇒ 이 편의 수치·주장은 **peer review 를 통과하지 않았다**. 우리 원고에서 인용할 때
"preprint" 를 명시하거나, 게재본이 나올 때까지 **방법론 참조로만** 쓴다.

### 0-2. **SI 를 우리는 못 봤다** — 그런데 우리가 제일 알고 싶은 게 거기 있다 → ✅ **12-06 SI 를 받았다 · 단 개정판 SI** (끝 절 'SI 보강')
본문이 SI 로 미룬 것: **S.1 FIRE 프레임 상세 · S.2 데이터셋 생성 · S.3 MD 상세 · S.4 실험**.
우리에게 온 PDF 21 pp 는 **본문 + 참고문헌뿐이고 SI 가 없다**(네트워크 차단으로 arXiv 원본도 못 받았다).
→ **12-06**: 1저자가 SI (24 쪽) 를 올렸다. 그런데 그 SI 는 **v1 의 SI 가 아니라 개정판 SI** 다 — 제목이
*"FIRE: Fine-Tuning and Stress-Testing Universal Interatomic Potentials for Solid–Solid Battery Interfaces"* ·
본문 **Fig. 5** 를 가리킨다 (v1 은 Fig. 4 까지) · 기반 모델 = **MACE-MPA-0 medium** (v1 본문 = MACE-MP-0) ·
2026-08 날짜의 스트레스 시험 절 (S.5) 과 *"revision-time stress test"* 라는 말이 있다. 저자 9 명 · 순서 · 소속 ·
교신 주소 · S.1–S.4 절 이름은 v1 과 같다 ⇒ **같은 논문의 개정판**. 이 카드의 **'SI(개)'** 표지 = 이 개정판 SI 에서 읽은 것.
⇒ ★★ **1저자가 물은 "계면 구조를 어떻게 만드나"(격자 정합·변형률·표면 종단·배향·분리거리)는
본문에 단 한 줄도 없다.** 전문 검색 결과: `strain` 0 · `lattice` 0 · `termination` 0 · `slab` 0 ·
`vacuum` 0 · `supercell` 0 · `mismatch` **1회(서론의 동기 문장뿐)**.
**이 편은 그 답을 주지 않는다.** 아래 §7-1 에 항목별로 적었다.
(12-06 SI(개): Na/Na₃SbS₄ 한 계만 *"lattice-matching the two slabs with minimal strain"* (272 원자) · 샌드위치의
Na 쪽 가로 변형 −2.4 % · 간격 2.25 Å · 면 Na(110)/Na₃SbS₄(010) — 정합 알고리즘 · 종단 · 배향 표본은 **SI 에도 없음** ·
나머지 다섯 계의 계면 구조는 **남의 데이터** 를 받아 썼다 (§3).)

### 0-3. 형제편과의 분담 — **중복 서술 금지**
같은 그룹의 튜토리얼 편 **`liu2026_finetuning_umlip_tutorial`** (*J. Appl. Phys.*, 48 pp) 이
동시에 digest 되고 있다. **fine-tuning 일반론**(왜 파인튜닝인가 · 어느 층을 얼거나 푸나 ·
catastrophic forgetting · 하이퍼파라미터 · 파운데이션 모델 개관)은 **그쪽이 정본**이다.
이 digest 는 **이 편에만 있는 것**만 깊게 판다:

| 이 편에만 있는 것 | 튜토리얼 편으로 넘김 |
|---|---|
| **FIRE = replay + PCA/K-means 표본추출**의 구체 레시피 | fine-tuning 이 무엇인가 · 전이학습 일반론 |
| **6개 배터리 고체-고체 계에서의 실측 RMSE 표** (Fig. 2) | MACE 아키텍처 설명 |
| **데이터 크기 스캔**(100→4000 프레임) + **시간비용** (Fig. 3) | 학습률·에폭·손실함수 일반 지침 |
| **σ·E·ν 실험 대조 + MD 시간 스케일링** (Fig. 4) | 파운데이션 모델 목록·벤치마크 |

---

## 1. 한 줄 요약

**MACE-MP-0 를 배터리 고체-고체 계면 6종에 파인튜닝하는 레시피(FIRE = Fine-tuning with
Integrated Replay and Efficiency)** 를 제안한다. 두 부품이 전부다 — ① **replay**(에폭마다
사전학습 데이터를 부분표집해 task 데이터와 같이 먹여 catastrophic forgetting 억제) +
② **효율 표본추출**(20–50 구조로 만든 pre-fine-tuned 모델 → MD 로 ~20,000 구조 생성 →
SOAP 서술자 → PCA → K-means 로 대표 구조만 추림). 결과는 **에너지 RMSE < 1 meV/atom,
힘 RMSE ~20 meV/Å** 로, 기존 보고 대비 한 자릿수 개선을 **기존 데이터의 10 %** 로 달성.
(⚠ SI(개) p.20: '데이터 효율' 주장은 데이터가 10,000 프레임을 넘는 세 계 (Na/Na₃SbS₄ 2.3 % · LLZTO 8.6 % ·
LPS/LBO 11.3 %) 에만 해당 — **Li/Li₆PS₅Cl 은 쓸 수 있는 3,208 중 2,000 (62 %)** · Li₂CO₃/LiF 47 % · LiCl/GaF₃ 100 %.)
🔴 **그러나 검증은 전부 *벌크* 물성이다 — 계면 물성(접착일·계면저항·계면 Li 이동)은 한 건도 없다.**
(SI(개) S.5: Na|Na₃SbS₄|Na 계면 MD 를 돌렸더니 **파인튜닝 모델이 무너졌다** — §7-3 표 끝 행.)

---

## 2. 메타 / 동기

| 항목 | 내용 |
|---|---|
| 문제 | 고체-고체 계면은 (a) 결함·전위로 **구조 다양성**이 크고, (b) 이종 화학결합이라 **화학공간 일반화**가 필요하고, (c) 전기-화학-역학 다물리 결합이라 단일 스케일로 못 푼다 |
| 갭 | from-scratch MLIP = 데이터 폭식 · U-MLIP(MACE-MP-0, CHGNet, EquiformerV2, MatterSim, DPA) = 범용성 대가로 **특정 계에서 정확도 하락** |
| 제안 | **task-specific fine-tuning + replay + 표본추출 자동화** |
| 백본 | **MACE-MP-0** (ref 17, Batatia 2023) — *"FIRE 는 개념상 일반적이고 다른 U-MLIP 에도 적용 가능"* 이라고만 씀 |
| 실험 층 | EIS(Nyquist + 등가회로) · **AFM 나노역학 맵**(Young's modulus · Fig. S2) · XRD (Fig. S3) — SJTU Bo 그룹 자체 측정 (SI(개) S.4: Solartron 1260A · 10 mV · 32 MHz–100 mHz / AFM MFP-3D · 5 × 5 µm / Rigaku Ultima IV) |
| 자금 | NNSFC 12426304 / 12325113 / 22222204 / 22393902, STCSM 23JC1402300 외 |
| 이해상충 | 없음 선언. ⚠ 단 저자 1인(T. Zhao)이 **SOG AI-Technology Co. Ltd.** 소속 — "AI-ready" 프레이밍의 배경 |

---

## 3. 무엇을 계산했나 — **6개 계** (★ 1저자 질문 6)

| # | 계 | 저자의 분류 | 두 상이 진짜 붙어 있나 (Fig. 2A figure-read) | **우리 계와의 거리** |
|---|---|---|---|---|
| 1 | **Na / Na₃SbS₄** | 전극-전해질 | ✅ **결정-결정 급준 계면**. 위=Na 금속 정방격자, 아래=Na₃SbS₄ · SI(개) p.5–6: 저자 자체 — 스핀 편극 AIMD (벌크 Na · 벌크 NSS · Na(110)/NSS(010) 계면 272 원자 · 300/500/700/900 K 각 10 ps) | ✖ Na 계 (우리는 Li) |
| 2 | **LiCl / GaF₃** | (전기)화학적 무질서 SE | ✅ 결정-결정 층상 · SI(개) p.6: 구조 = Kim/King/Zhong/Cheng 2024 (arXiv 2412.15455) · 라벨 CP2K PBE-D3 | ✖ 우리 계 아님 |
| 3 | **Li₂CO₃ / LiF** | 음극 SEI | ⚠ **비정질/무질서 혼합** — 급준 면이 안 보인다 · SI(개) p.7: Hu 외 *JACS* 145 (SI ref 5) 데이터 4,287 중 2,000 | △ SEI 화학 |
| 4 | **Li₃PS₄ / Li₃B₁₁O₁₈** | 복합양극 **코팅** | ⚠ **비정질-비정질** (원전 ref 45 = Wang/Aykol/Mueller *"amorphous–amorphous interfaces"*) · SI(개) p.7–8: 그 논문 데이터 16,052 중 2,000 (저자가 이메일로 받음 · 용융-급랭 + DFT 이완) | ⭕ **황화물 SE ‖ 붕산염 코팅 — 우리 B₂O₃ 축과 화학이 겹친다** |
| 5 | **Li / Li₆PS₅Cl** | 전극-전해질 | ⚠ 무질서. Li 금속 영역 + 성긴 SE 영역 · SI(개) p.8: **An et al. 2025 *ACS Nano* (Li 핵생성) 데이터 3,208 중 2,000** — Li 덮임 · 클러스터 크기가 다른 Li/LPSCl 슬랩 + 이완 · AIMD 스냅샷 | ⭕⭕ **우리 comp1 그 자체 + Li 금속 계면** |
| 6 | **Li₇La₃Zr₂₋ₓMₓO₁₂ (M=Ta,Nb)** | (전기)화학적 무질서 SE | ❌ **계면이 아니다** — 도핑된 가넷 **벌크** 한 상 · SI(개) p.7: 벌크 데이터 23,196 (도펀트 x · 격자 변형 · **능동학습 고리**) 중 2,000 | ✖ 산화물 SE |

🔴 **첫 번째 비판**: 초록은 *"Across six solid-solid battery interface systems"* 라고 쓰는데,
**저자 자신의 분류에서 2개(#2 LiCl/GaF₃, #6 LLZTO)는 "disordered solid electrolyte"** 이고,
#6 은 Fig. 2A 에서 봐도 **두 번째 상이 없다**. 실질 고체-고체 계면은 **4개**다.
⇒ *"6종 계면에서 검증됐다"* 를 그대로 인용하면 안 된다.

🔴 **두 번째 비판**: **우리 계(#5 Li/Li₆PS₅Cl)와 황화물 코팅(#4)이 하필 6종 중 성능이 제일 나쁘다.**
Fig. 2C 참조 — 아래 §5-2.

---

## 4. FIRE 가 정확히 무엇인가 — 세 부품 (Fig. 1)

Fig. 1 은 도식 3장이다. 실제로 보고 정리한다.

### 4-A. 파인튜닝 패러다임 (Fig. 1A)
위쪽 = from-scratch: 전체 데이터 → 파운데이션 모델 → 전 층 학습.
아래쪽 = fine-tuning: **학습된 가중치를 가진 층을 이식**(그림에 가위 아이콘)하고,
**앞쪽 = "Frozen non-trainable layers" / 뒤쪽 = "Task-specific trainable layers"** 로 나눈다.
⇒ **부분동결(partial freezing)** 이다. ⚠ 어느 층을 몇 개 얼렸는지 본문에 없다 · **SI(개) 에도 없음** (S.6 학습 설정 = MACE 0.3.12 `run_train.py` · universal loss · 동결 언급 0).

### 4-B. Replay-augmented continual fine-tuning (Fig. 1B) — **이 편의 핵심 신규성**
- 가로축이 **Epoch 1 → 2 → … → N**.
- **위에서 내려오는 파란 점선 = "Sub-sample"** — 매 에폭 **사전학습 데이터셋(MPtrj 등)에서 부분표집**.
- **아래에서 올라오는 주황 점선 = "Mini-batch"** — **task-specific data stream D₁, D₂, …, D_N**.
- 둘을 **같은 에폭에 섞어 먹인다** → catastrophic forgetting 억제 + 과적합 억제.

> 📌 **왜 이게 필요한가 (개념 한 단계)**: 파운데이션 모델은 수백만 구조에서 배운 "일반 감각"을
> 가지고 있다. 좁은 계면 데이터 4,000장만 계속 먹이면 그 일반 감각을 **잊는다**
> (catastrophic forgetting). MD 를 돌리다 보면 학습 분포 밖 배치가 반드시 나오는데, 잊어버린
> 모델은 거기서 폭주한다. Replay 는 매 에폭 원래 데이터를 조금씩 다시 보여줘서 그 감각을
> 붙잡아 둔다. 저자들이 *"stable and accurate MD"* 를 강조하는 이유가 이것이다.
> ⚠ **replay 비율(사전학습 : task 비)은 본문에 없다** — 이 방법의 유일한 핵심 하이퍼파라미터인데.
> → **SI(개) S.1 (p.3–4)**: replay **버퍼 1,000 개 고정 (모든 계)** · 사전학습 구조 중 대상과 원소 **2 종 이상** 공유하는
> 것만 · 넘치면 SOAP 공간 최원점 표집 · 모자라면 무작위 · 매 미니배치에 섞음. ⚠ 같은 SI S.5 (p.17) 는 Li/LPSCl 에서
> 'replay sample budget' **3000 · 6000 · 10 000 · 15 000** → 힘 43.02 · 43.82 · 43.71 · 43.75 meV/Å (거의 무관) —
> 1,000 버퍼와 이 '예산' 의 관계는 **SI 에도 없음**.

### 4-C. 효율 표본추출 (Fig. 1C) — **AI-ready 의 실체** (★ 1저자 질문 4)
그림의 화살표를 그대로 옮기면:
```
Foundation model  --[20-50 samples]-->  Pre-fine-tuned model  --[Run MD]-->  MD trajectories
                                                                                   |
                                                                              [Sampling]
                                                                                   v
Refined dataset  <--[Sampling]--  PCA + K-Means  <--  ~20,000 configurations
```
- **① 종잣값**: **perturbed configuration 20–50개**로 pre-fine-tuned 모델을 먼저 만든다.
  (왜? 생짜 U-MLIP 으로 MD 를 돌리면 복잡한 계면에서 궤적이 터진다 → *"significantly improves
  the stability and reliability of MD simulations"*.)
- **② 후보 풀**: 그 모델로 MD → **~20,000 구조**.
- **③ 압축**: **SOAP 서술자**(ref 40 Bartók 2013, DScribe ref 41) → **PCA** → **K-means 클러스터링**
  → 대표 구조만 뽑아 **refined dataset**.
  SI(개) S.1 (p.2): 시작 구조 = 짧은 고전 MD · 무작위 구조 생성기 → 0.02–0.05 Å 흔듦 → DFT 20–50 → 사전 파인튜닝 →
  NVT **300–600 K · 1 fs · 200–500 ps** → ~20,000 · SOAP 는 구조마다 **배위수가 가장 낮은 원자 20 개**의 벡터 평균 → 표준화 →
  **PCA 2 성분** → 2D 공간 k-means → 덩어리마다 1 개 (Imbalzano 방식) · SOAP r_cut · n_max · l_max · σ 는 **SI 에도 없음**.
- **④ 이름의 정체**: *"providing an **AI-ready dataset** for model fine-tuning"* 이라 쓰고
  **ref 42 (Feng 2023, 로봇 AI-Chemist multi-modal AI-ready database)** 를 단다.
  ⇒ **"AI-ready" 는 이 논문이 정의한 규격이 아니다.** 데이터 표준·스키마·API·라이선스 같은
  것은 **하나도 없다**. *"모델에 바로 먹일 수 있게 정제된 데이터셋"* 이라는 **수사(修辭)**에 가깝다.
  🔴 **우리가 이식할 "형식"은 없다. 이식할 수 있는 것은 파이프라인 순서뿐이다.**

### 4-D. **능동학습은 쓰지 않는다** (★ 1저자 질문 2)
전문 검색: `active learn` 1회 · `uncertain` 1회 — 둘 다 **결론의 미래과제 문장 한 곳**이다:
> *"In future work, **uncertainty-aware active learning protocols can be integrated with the FIRE**…"*

⇒ **FIRE 는 능동학습이 아니다.** one-shot 다양성 표본추출(K-means)이고, 불확실도·외삽등급·
위원회를 **전혀 쓰지 않는다**. 이건 `grasselli2025_uncertainty_era_ml_atomistic` 가 지적한
*"벤치마크가 불확실도를 거의 안 본다"* 의 교과서 사례다.
⚠ 단 SI(개) S.2 (p.7): **LLZTO 데이터셋 (23,196) 은 능동학습 고리로 만들었다** — FIRE 자체가 아니라 데이터 생성 단계.

---

## 5. 결과 — 그림별 상세

### 5-1. Fig. 1 — 위 §4 에서 다 풀었다 (도식, 수치 없음)

### 5-2. Fig. 2 — 정확도 벤치마크 ★★ (**이 편의 알맹이**)

**Fig. 2A**: 6계의 원자배치 스냅샷 (위 §3 표에 판독 결과 정리).
**Fig. 2B**: 계마다 **F_MACE vs F_DFT 패리티 플롯**. 범례는 **Train(파란 원) / Valid(분홍 사각)** 둘뿐.
- 축 범위(figure-read): Na/Na₃SbS₄ ±10 · LiCl/GaF₃ ±6 · Li₂CO₃/LiF ±20 · Li₃PS₄/Li₃B₁₁O₁₈ ±20 ·
  **Li/Li₆PS₅Cl ±10** · LLZTO ±40 eV/Å.
- **figure-read**: 6장 중 **Li/Li₆PS₅Cl 패널의 산포가 눈에 띄게 크다**(다른 패널은 대각선에
  거의 붙어 있는데 이 패널만 분홍 사각이 양옆으로 벌어진다). 아래 RMSE 43 meV/Å 과 일치한다.
- 🔴 **독립 테스트셋이 없다.** Train / Valid 뿐이고, Valid 는 **같은 MD 궤적을 K-means 로 나눈 것**이다
  (본문에 hold-out 선언 없음). **같은 궤적에서 쪼갠 valid 는 상관된 표본**이라 RMSE 를 낙관적으로 만든다.
  → **SI(개) Table S5 (p.19)**: 다섯 계는 **따로 둔 파일** 로 평가 (예 Li/LPSCl `soap_selected_1800_train` 1800 ↔
  `soap_selected_200_test` 200) · **LPS/LBO 만 훈련 프레임의 무작위 10 %** — 그 계의 따로 둔 200 프레임에서는
  **1.06 meV/atom · 67.1 meV/Å** (Fig. 2C 의 54.18 보다 나쁘다). 따로 둔 파일도 같은 SOAP 선택 풀에서 나와
  **궤적 단위로 갈랐는지는 SI 에도 없음** — '독립' 의 정도는 여전히 미확인.

**Fig. 2C**: 막대에 **숫자가 인쇄돼 있어 그대로 옮긴다** (figure-read 아님, 인쇄값):

| 계 | **E RMSE (meV/atom)** FIRE / Vanilla / Reference | **F RMSE (meV/Å)** FIRE / Vanilla / Reference |
|---|---|---|
| Na/Na₃SbS₄ | **0.34** / 0.71 / 15.66 | **18.56** / 23.23 / 61.92 |
| LiCl/GaF₃ | **0.10** / 0.12 / 1.00 | **18.28** / 22.41 / 70.00 |
| Li₂CO₃/LiF | **0.19** / 0.65 / 0.74 | **13.47** / 26.88 / 50.00 |
| **Li₃PS₄/Li₃B₁₁O₁₈** | **1.04** / 1.71 / 21.23 | **54.18** / 74.82 / 216.35 |
| **Li/Li₆PS₅Cl** | **0.86** / 1.29 / 5.45 | **43.02** / 55.47 / 93.90 |
| LLZTO (Zr₂₋ₓM₍ₓ₎) | **0.11** / 0.18 / 2.04 | **8.50** / 15.65 / 107.00 |

> `Vanilla` = replay 없는 순수 파인튜닝 · `Reference` = 문헌 기존 보고(ref 44,47,49–54; 상세는 Table S2)
> ⚠ SI(개) Table S2 (p.6 · 8 행) 의 값은 **이 막대들과 하나도 같지 않다** (예 Li₆PS₅Cl: MTP 6.1 / 157 · NNP 1.16 / 130 ↔
> 막대 5.45 / 93.90) — v1 막대의 출처는 SI(개) 로도 확인 불가 (판이 달라 표가 바뀌었을 수 있다).

🔴 **초록의 두 숫자가 자기 그림과 안 맞는다 — 이게 이 편의 가장 큰 과장이다.**
- 초록: *"root-mean-square errors in energy **below 1 meV/atom**"* → **Li₃PS₄/Li₃B₁₁O₁₈ = 1.04** (초과)
- 초록: *"in force **near 20 meV/Å**"* → **43.02 와 54.18** 이 있다. "near 20" 은 6계 중 **3계**뿐
  (18.56 / 18.28 / 13.47). 나머지는 **2–3배**다.
- ⚠ **그 두 낙제 계가 하필 황화물 두 계**, 즉 **우리 화학**이다.
  ⇒ ⛔ **"FIRE 를 쓰면 LPSCl 계면에서 20 meV/Å 을 얻는다" 는 인용 금지.**
     LPSCl 계면의 실제 보고값은 **43 meV/Å** 이다.

✅ **그래도 replay 는 진짜로 듣는다** — Vanilla 대비 FIRE 가 **6계 전부에서** 개선:
에너지 1.2–3.4배, 힘 1.2–2.0배. 이건 통제된 A/B(같은 데이터·같은 백본)라 신뢰할 만하다.
**이 편에서 가장 방어 가능한 결론은 "replay 가 있으면 없는 것보다 낫다" 다.**
⚠ **SI(개) S.6 (p.19) 정정**: Fig. 3 의 Vanilla 는 에너지:힘 가중 **10:1 · 배치 4** (FIRE · Random · Scratch = **1:10 · 8**) —
저자 스스로 *"favours its energy error and penalises its force error"*. Fig. 2C 의 Vanilla 설정은 **SI 에도 없음**
⇒ '통제된 A/B' 는 **에너지 쪽만** (가중이 Vanilla 에 유리한데도 FIRE 가 낮다) · 힘 개선 폭은 가중 차이와 섞였을 수 있다.

### 5-3. Fig. 3 — 데이터 효율 ★★ (★ 1저자 질문 2·비용)

**Fig. 3A (Na/Na₃SbS₄ PCA)** — 회색 = ~20,000 전체 풀, 보라 = 선택된 n 프레임.
n = 500 / 1000 / 2000 / 4000. 축 −50…100 (PC1) × −75…100 (PC2), **V자 매니폴드**.
figure-read: **n=500 에서도 보라 점이 V 자 양쪽 끝까지 퍼져 있다** — K-means 다양성 선택이
의도대로 작동. 늘릴수록 밀도만 채워진다.

**Fig. 3B (LLZTO PCA)** — **클러스터가 3개**(왼쪽 초승달 + 중앙 큰 덩어리 + 우하단 덩어리).
figure-read 🔴: **n=500 에서 왼쪽 초승달이 거의 비어 있다.** n=2000 이 돼서야 채워진다.
⇒ **K-means 다양성 선택이 "덩어리 하나를 통째로 놓치는" 실패를 한다.** 캡션은
*"broader structural coverage with increasing dataset size"* 로 긍정적으로만 쓰는데,
같은 그림이 **작은 n 에서 특정 상(相)이 통째로 빠질 수 있다**는 것도 보여준다.
우리가 이 방법을 쓰면 **클러스터별 최소 할당(stratified) 을 강제해야 한다.**

**Fig. 3C (Na/Na₃SbS₄) / 3D (LLZTO)** — 각 3패널: E RMSE · F RMSE · 시간비용 vs 데이터 크기.
4개 곡선: **FIRE(빨강 ●) / Random(파랑 ■) / Scratch(노랑 △) / Vanilla(초록 ▽)**.

**Fig. 3C, Na/Na₃SbS₄ (figure-read ≈)**

| n (frames) | ~100 | ~200 | ~400 | 500 | 1000 | 2000 | 4000 |
|---|---|---|---|---|---|---|---|
| E RMSE FIRE | **0.86** | 0.30 | 0.17 | 0.16 | 0.16 | 0.17 | 0.14 |
| E RMSE Random | **0.42** | 0.24 | 0.26 | 0.18 | 0.19 | 0.155 | 0.145 |
| E RMSE Scratch | 1.93 | 1.05 | — | 0.85 | 0.63 | 0.27 | 0.23 |
| E RMSE Vanilla | — | — | ~0.9 | 0.30 | 0.25 | 0.22 | 0.19 |
| F RMSE FIRE | ~17 | — | — | 11 | 10 | 8.5 | 8 |
| F RMSE Random | ~19 | — | — | 11.5 | 10.5 | 9 | 8 |

🔴 **본문이 자기 그림과 어긋난다 (2건)**:
1. 본문: *"the FIRE yields the lowest RMSEs for both energy and force **across all data sizes**"*
   → **틀렸다.** n≈100 에서 **FIRE 0.86 > Random 0.42** 로 FIRE 가 **2배 나쁘다**.
   n≈2000 에서도 Random(0.155) < FIRE(0.17).
2. 본문: *"significantly outperforms … **random sampling**"*
   → Na/Na₃SbS₄ 에서는 **n ≥ 500 부터 FIRE ≈ Random**(4000 에서 0.14 vs 0.145, 힘은 8 vs 8 로 동일).
   **다양성 표본추출의 이득이 데이터가 늘면 사라진다.**

SI(개) S.6 (p.19): Fig. 3 의 점은 **학습 한 번씩** · 반복한 곳에서 FIRE 힘 RMSE 산포 1–2 meV/Å (200 · 400 프레임 각 4 회) ·
from-scratch 100 프레임은 10 시드에 **53.6–123.4 meV/Å** · 세 기준선은 **Na/Na₃SbS₄ 에서만** 돌렸다고 적는다 (v1 Fig. 3D 의
LLZTO 기준선과 다름 — 판 차이). ⇒ n≈100 의 FIRE 0.86 ↔ Random 0.42 (에너지) 가 학습 반복 산포 밖인지는 **SI 에도 없음**
(에너지 산포 미기재).

**Fig. 3D, LLZTO (figure-read ≈)** — 여기서는 FIRE 가 **깨끗이 이긴다**:

| n | ~100 | 500 | 1000 | 2000 | 4000 |
|---|---|---|---|---|---|
| E RMSE FIRE | 1.35 | 0.85 | 0.30 | 0.30 | **0.20** |
| E RMSE Random | 1.6 | 1.05 | 0.75 | 0.75 | 0.60 |
| E RMSE Vanilla | 1.7 | 0.75 | 0.70 | 0.65 | 0.60 |
| E RMSE Scratch | 8.7 | 5.9 | 4.75 | 3.3 | 2.2 |
| F RMSE FIRE | 33 | 21 | 20 | 19 | **16** |
| F RMSE Random | 46 | 35 | 35 | 30 | 25 |
| F RMSE Vanilla | 43 | 29 | 26 | 24 | 21 |
| F RMSE Scratch | 71 | 57 | 59 | 55 | 53 |

⇒ **정직한 결론: FIRE 표본추출의 이득은 계 의존적이다.** 구성공간이 단순한(V자 한 덩어리)
Na/Na₃SbS₄ 는 무작위로도 충분하고, **다상·다클러스터인 LLZTO 에서만 3배 이긴다.**
**우리 계(무질서 아르지로다이트 + 계면)는 후자 쪽**일 가능성이 높다 — 그게 이 편을 우리가
읽을 이유다. 단 **그 근거는 이 편의 LPSCl 계가 아니라 LLZTO 계에서 나왔다**는 걸 밝혀야 한다.

**Fig. 3C/D 오른쪽 — 시간비용 (log y, min)** ★ 1저자 질문 "비용"

| | n≈100 | 1000 | 2000 | 4000 |
|---|---|---|---|---|
| Fine-tuning (Na/Na₃SbS₄) | ~20 min | ~180 | ~600 | **~800 min (≈13 h)** |
| Sampling (Na/Na₃SbS₄) | ~0.15 | ~0.7 | ~1.5 | **~3 min** |
| Fine-tuning (LLZTO) | ~45 min | ~500 | ~800 | **~1100 min (≈18 h)** |
| Sampling (LLZTO) | ~0.1 | ~0.5 | ~1.0 | **~2 min** |

✅ **표본추출은 파인튜닝 비용의 0.3–0.4 % 다.** 저자 주장(*"sampling contributing only a minor
overhead"*) 은 그림이 뒷받침한다. **PCA+K-means 를 안 쓸 이유가 없다** — 공짜다.
🔴 **그런데 정작 제일 비싼 것이 표에 없다: DFT 라벨링 비용.** 4,000 프레임을 VASP 로 라벨하는
비용(수백 원자 계 × 4,000 SCF)은 파인튜닝 13 h 보다 **훨씬** 크다. **하드웨어(GPU 종류·개수)도
본문에 없다** (`GPU` 0회 · `A100` 0회 · **SI(개) 에도 없음** · DFT 라벨 비용도 없음). ⇒ 이 시간축은 **우리 예산 산정에 쓸 수 없다**.

### 5-4. Fig. 4 — 물성 검증 ★★★ (★ 1저자 질문 3 의 답이 여기 있다)

**Fig. 4A** (3행 × 3열): 왼쪽 = 최적화 구조, 가운데 = MSD, 오른쪽 = **실험 EIS Nyquist + 등가회로**.

| 계 | D (인쇄값) | σ_MLIP-MD | σ_EIS (실험) | MSD 창 (figure-read) | 편차 |
|---|---|---|---|---|---|
| **T-Na₃SbS₄** | 1.74×10⁻¹¹ m²/s | 0.14 mS/cm | **0.13** | **100–500 ps** | +8 % |
| **LLZTO** | 5.24×10⁻¹² m²/s | 0.24 mS/cm | **0.31** | **50–200 ps** | −23 % |
| **LPSCl** | 4.29×10⁻¹¹ m²/s | 0.75 mS/cm | **0.89** | **50–200 ps** | −16 % |

등가회로(3계 공통, 그림 인셋): `R1 – (R2‖CPE1) – (R3‖CPE2) – W1` (Warburg 종단).
Nyquist 축: Na₃SbS₄ 0–2200 Ω · LLZTO 0–8000 Ω · LPSCl 0–1200 Ω.

**검산 (우리가 직접 했다)**: LLZTO 패널에서 적합선이 t=50 ps 에 1.72×10⁻²⁰ m², t=200 ps 에
2.18×10⁻²⁰ m² → 기울기 3.07×10⁻¹¹ m²/s → **D = 기울기/6 = 5.1×10⁻¹² m²/s**, 인쇄값 5.24×10⁻¹² 과
**일치**. LPSCl 도 같은 방식으로 4.4×10⁻¹¹ ≈ 인쇄값 4.29×10⁻¹¹. ⇒ **MSD→D 사슬은 자기정합적이다.**

🔴 **그런데 D→σ 사슬은 맞지 않는다.** LPSCl 을 Nernst–Einstein(Haven=1, 300 K, a=9.86 Å,
24 Li/cell → n=2.5×10²² cm⁻³)으로 넣으면 **σ ≈ 67 mS/cm** 가 나온다 — 인쇄된 **0.75 mS/cm 의 89배**.
LLZTO 는 32배, Na₃SbS₄ 는 124배 어긋난다(계마다 배수가 다르다).
가장 그럴듯한 설명은 **MSD 를 고온에서 돌리고 σ 는 RT 로 아레니우스 외삽했다**는 것이다 —
실제로 **Fig. 4 캡션은 *"at relevant temperatures"*, 본문은 *"room-temperature MSD curves"* 로
서로 어긋난다.** **MD 온도가 본문 어디에도 없다.** 저자가 언급한 *"Haven-ratio correction"*
(ref 58–60)의 **값도 없다** — 참고로 우리 계열의 실측 H_R 은 **0.235–0.315**(adeli2019)라
방향이 반대(σ 를 **키운다**)여서 이 격차를 설명하지 못한다.
⇒ ⛔ **이 D 값들을 우리 표로 옮기지 마라.** 온도가 미상이라 우리 600 K 값과 비교 불가.

> ⛔ **12-06 SI(개) 대조 — 위 '고온 MD 외삽' 추정은 철회.** SI(개) S.3 (p.10–11): LAMMPS · **NVT 298 K** (Nosé–Hoover ·
> 1 fs · 0.5 ns · 계당 궤적 **1 개**) · 셀 T-Na₃SbS₄ 1978 원자 (Na 빈자리 3 %) · LLZTO 1496 (Li 빈자리 5 %) · LPSCl **1372**
> (Li 빈자리 5 %) · 식 (8) **σ = n q² D_t H_R / (k_B T)** — **H_R 를 곱한다** (SI: 0 < H_R ≤ 1 = '줄이는 인자') · H_R = 0.35
> (NSS · ref 22) · 0.40 (LLZTO · ref 23) · 0.30 (LPSCl · Adeli 2019) · **n = N c (1 − c)** (c = 점유율 · 1 − c = 빈자리 비율).
> *우리 산수* (298 K · 격자 · 이온 수 = §15-5 가정 · N = 화학량론 이온 수): 이 식이면 **0.955 · 0.149 · 0.178 mS/cm =
> 인쇄값의 1.27 · 0.62 · 1.27 배** (LPSCl · LLZTO · NSS) → 89 · 33 · 125 배 차이는 온도가 아니라 **n = N c(1−c) (×0.03–0.05)
> 와 H_R 곱 (×0.30–0.40)** 에서 왔다.
> ⚠ 두 선택 모두 표준과 다르다 (*우리 판정*): ① 인용원 Adeli 2019 (정본 카드 `adeli2019_halide_substitution_boosting_argyrodite`)
> 의 정의는 **H_R = D\*/D_σ** → σ 는 H_R 로 **나눈다** (그러면 LPSCl 223 mS/cm · EIS 0.89 의 250 배) · Adeli 의 H_R ≈ 0.3 은
> 운반체 n ≈ 4 Li/cell (intercage 하한) 규약에서 나온 값이기도 하다 ② MD 의 tracer D 는 이미 빈자리 가용성을 담는데 n 에
> (1 − c) 를 또 곱했다. ⇒ **'σ_MD 0.75 ↔ σ_EIS 0.89 일치' 는 이 두 선택에 기댄다** · 저자도 SI p.21 에서
> *"a comparison after a literature correction, not a parameter-free prediction"* 이라 적는다. NSS 의 H_R 인용원 (ref 22,
> Klarbring & Walsh 2024) 은 제목상 MLFF 계산 논문 — *"experimental literature"* 라는 SI 문장과 맞지 않는다 (원문 미확인).
> MSD 적합 창의 숫자 범위는 **SI 에도 없음** (*"linear segment"* 만).

**figure-read (LPSCl MSD 패널)**: 적합 직선이 **약 160 ps 이후 실제 MSD(청록) 위로 벗어난다**
— 꼬리가 평평해지는데 직선은 계속 올라간다. 즉 **적합 창 안에서 MSD 가 선형이 아니다**.
그리고 **Fig. 4 전체에 오차막대가 하나도 없다 = 계당 궤적 1개**로 보인다 (SI(개) S.3 확인: 계당 생산 궤적 1 개).
(우리 규율: `modelc` 3-seed 600 K 에서 Ea 0.197±0.032 eV — **±16 % 산포**. 단일 궤적 σ 는
그만큼의 미표시 불확도를 안는다.)

**Fig. 4B — 기계적 물성** (막대 2개, figure-read ≈)

| 계 | E_FIRE (GPa) | E_실험(AFM) | 편차 | ν_FIRE | ν_Reference | 출처(ν) |
|---|---|---|---|---|---|---|
| T-Na₃SbS₄ | ≈ **31** | ≈ 28 | +11 % | 0.27 | 0.31 | ref 55 (⚠ **학회 포스터**) |
| LLZTO | ≈ **156** | ≈ 127 | **+23 %** | 0.26 | 0.26 | ref 56 (Yu 2016 *Chem. Mater.*) |
| **LPSCl** | ≈ **26** | ≈ 40 | **−35 %** | 0.34 | 0.37 | ref 3 (Chen 2024 *ACS Energy Lett.*) |

- 본문은 *"capture mechanical response with relatively high accuracy"* 라 쓰는데,
  **세 계 중 두 계가 20 % 이상 어긋나고 우리 계(LPSCl)가 −35 % 로 제일 나쁘다.**
- ⚠ **비교의 축이 서로 다르다**: E 는 **AFM 나노역학 맵의 공간평균**(로컬 접촉 강성 →
  Hertz/DMT 모델 의존, 다결정 펠릿의 기공·입계 포함)이고, ν 는 **"first-principle
  calculations"**(=문헌 계산값) 이다. **실험 E ↔ 계산 E** 는 같은 양이 아니다.
  → SI(개): 계산 E · ν = **변형–응력법 탄성상수 → VRH → 식 (5)** (S.3 · p.8–9 · 변형 크기 · 이온 이완 여부 **SI 에도 없음** ·
  LPSCl 체적탄성률 식이 **(C₁₁ + 2C₁₂)/2 로 인쇄** — 정답은 /3 · 계산에 그 식을 썼는지 **SI 에도 없음**) · 실험 E = MFP-3D AFM
  (Fig. S2 · 5 × 5 µm · 접촉 모형 · 팁 보정 **SI 에도 없음** — 위 '공간평균' 은 우리 추정이었다).
  ★ *우리 판독*: Fig. 4B 'Experiment' 막대 (픽셀 **27.3 · 127.3 · 39.8 GPa**) = Fig. S2 컬러바 **가운데 눈금 27.4 · 127 · 39.8**
  (= 컬러바 양 끝 12.4–42.4 · 2.10–252 · 4.85–74.8 GPa 의 산술 평균) — 컬러바가 지도 평균 중심으로 그려졌다면 이것이 평균이고,
  아니면 (최소+최대)/2 다. 어느 쪽인지 · 분포 폭은 **SI 에도 없음**.
- ⚠ ν 의 Na₃SbS₄ 기준값이 **peer-reviewed 논문이 아니라 학회 포스터(ref 55)** 다.
  게다가 그 포스터 제목은 *"resistive switching memory devices for Neuromorphic Computing"*
  — 배터리 문맥이 아니다. **약한 앵커다.**

**Fig. 4C — MD 시간 스케일링** (log x = 원자수, y = s/step, y축 파단 있음)
- **MACE-MD**: 16 원자 ≈ 1.3 s/step → **3456 원자 ≈ 1.4 s/step** (사실상 평평)
- **VASP-MD**: 16 원자 ≈ 1.0 s/step → 576 원자 ≈ **195 s/step**, 그 이상은 메모리 한계
- **figure-read 🔴 16 원자에서는 VASP 가 MACE 보다 빠르다**(1.0 vs 1.3). 교차점은 대략 30–60 원자.
- 🔴 **1.3 s/step 은 MLIP 치고 느리다.** 2 fs × 100,000 step(200 ps) = **36 시간/궤적**.
  평평한 것은 "확장성이 좋다"가 아니라 **오버헤드가 지배한다**는 뜻이다(16 원자와 3456 원자가
  같은 시간). 하드웨어 미기재라 우리 UMA 처리량과 직접 비교 못 한다.

---

## 6. DFT / 계산 방법 ★ — **본문에 있는 게 거의 없다**

| 항목 | 본문 기재 | 비고 |
|---|---|---|
| **DFT 코드** | ⚠ **VASP** (단 1회, Fig. 4C 의 *"VASP-based MD"* 문맥) | 라벨 생성도 VASP 로 추정되나 **명시 없음** → SI(개) S.2: **VASP** (NSS · LLZTO / Li₂CO₃/LiF · LPS/LBO · Li/LPSCl 은 원 논문 라벨 그대로) + **CP2K v2024.3** (LiCl/GaF₃) |
| functional (PBE/SCAN…) | ❌ **없음** (`PBE` 0회) | SI(개) S.2: **PBE** (CP2K 는 **PBE-D3**) · ⚠ S.2 의 PBE 인용 [4] = Hammer–Hansen–Nørskov 1999 = **RPBE 논문** (S.5 는 [25] PBE 1996) — 어느 범함수인지 SI 안에서 엇갈림 |
| pseudo / PAW | ❌ 없음 | SI(개): **PAW** (VASP) · GTH + MOLOPT (CP2K) · S.5 새 라벨 = Na_pv · S · Sb |
| k-points / ecut / supercell / nat | ❌ **전부 없음** | SI(개): **520 eV** · Γ 중심 **KSPACING = 0.5** (큰 셀 Γ 만) · EDIFF 10⁻⁶ eV · 힘 0.01 eV/Å · CP2K 600 Ry · NSS 계면 **272 원자** · σ MD 셀 1372–1978 원자 |
| DFT+U | ❌ 없음 | 산화물 계(LLZTO)에 필요할 수 있는데 언급 없음 · **SI 에도 없음** |
| **AIMD** | ❌ 생산 AIMD 없음. VASP-MD 는 **시간 벤치마크 전용** | SI(개) S.2: NSS 데이터 = **스핀 편극 AIMD** (벌크 Na · 벌크 NSS · 계면 · NVT 10 ps × 300/500/700/900 K · Andersen) · Li/LPSCl 데이터 (An 2025) 에도 AIMD 스냅샷 |
| **MLIP 백본** | **MACE-MP-0** (ref 17) | ⚠ 버전(small/medium/large)·체크포인트 미기재 → SI(개) S.6: **mace-mpa-0-medium (MACE-MPA-0)** · 79,462,305 B · SHA-256 `75428afe…fb638` · ⚠ v1 본문 'MACE-MP-0' 와 다름 (판 차이) |
| **MLIP 학습** | replay 비율 ❌ · 동결 층수 ❌ · 학습률 ❌ · 에폭 수 ❌ · 손실 가중치 ❌ | SI(개) S.1 · S.6: replay 버퍼 1,000 · 학습률 5×10⁻⁴ · weight decay 10⁻⁶ · EMA 0.99 · grad clip 10 · **300 에폭** (2 단계 SWA · 가중 100:10) · 1 단계 가중 wE:wF:wσ = 1:10:0 (NSS 1:10:10) · 배치 8 · MACE 0.3.12 (LPS/LBO 0.3.13) · **동결 층수 = SI 에도 없음** |
| **MLIP-MD** | 앙상블 ❌ · 온도 ❌ · dt ❌ · thermostat ❌ · 시드 수 ❌ | 창 길이만 그림에서 읽힘(200/500 ps) → SI(개) S.3: LAMMPS · **NVT 298 K** · Nosé–Hoover · **1 fs** · 0.5 ns · **궤적 1 개** · 적합 창 숫자는 **SI 에도 없음** (S.5 강건성 격자 = 50 ps · 2 fs · 300/600/900 K · 시드 4) |
| **무질서 처리** (SQS/enumerate/단일배열) | ❌ **없음** — LLZTO Ta/Nb 치환과 아르지로다이트 S/Cl 무질서를 **어떻게 배열했는지 안 적었다** | 우리 관심축 정면 · SI(개): LPSCl 1372 원자 · Li 빈자리 5 % · LLZTO = Li₆.₅La₃Zr₁.₅Ta₀.₅O₁₂ (P1) — 배열 방법 **SI 에도 없음** |
| **계면 구조 생성** | ❌ **완전 부재** (§7-1) | SI(개): NSS 만 '최소 변형 격자 정합' (272 원자) · S.5 샌드위치 (Na −2.4 % · 간격 2.25 Å) · 나머지 계면은 남의 데이터 (§3) · 알고리즘 · 종단 **SI 에도 없음** (§7-1) |
| 표본추출 | SOAP(ref 40,41) + PCA + K-means | 하이퍼(σ, r_cut, n_max, l_max, PC 수, k) **전부 없음** → SI(개) S.1: 배위수 최저 원자 20 개 SOAP 평균 · **PC 2 개** · 덩어리당 1 개 (k = 뽑을 수) · σ · r_cut · n_max · l_max 는 **SI 에도 없음** |
| 데이터 크기 | pre-fine-tune **20–50** perturbed · 후보 풀 **~20,000** · 최종 **최대 4,000 프레임** | Fig. 3 · SI(개) Table S1 · S5 · p.20: 훈련 1000–2000 (Table S1) ↔ 실제 훈련 파일 900–2700 (Table S5) · Li/LPSCl 1800 훈련 + 200 평가 (3,208 의 62 %) |
| 실험 | EIS(등가회로 R–RCPE–RCPE–W) · **AFM 나노역학 맵**(공간평균 E) · XRD(Fig. S3) | SI(개) S.4: 펠릿 **냉간 370 MPa** (LPSCl 10 min · MTI 분말 5 µm / NSS 30 min → 550 °C 17 h / LLZTO ≈1.0 mm → 1130 °C 12 h) · EIS Solartron 1260A 10 mV 32 MHz–100 mHz · AFM MFP-3D · XRD Rigaku Ultima IV · **측정 온도 · LPSCl 펠릿 두께 · 전극은 SI 에도 없음** |

> 📌 **판정**: **이 편은 재현 가능한 방법 기술이 아니다.** 본문만으로는 아무도 FIRE 를 다시
> 못 만든다. SI 를 받기 전에는 **"이런 순서로 하더라" 이상을 인용하면 안 된다.**
> → **12-06 SI(개)**: DFT · 학습 · MD 설정 대부분이 채워졌다 (위 표). 남는 빈칸 = 동결 층수 · SOAP 하이퍼 · 하드웨어 ·
> DFT 라벨 비용 · 계면 종단 · 무질서 배열. ⚠ 단 **개정판 SI** 라 v1 본문 수치와 같은 모델인지 계마다 확인해야 한다
> (Li/LPSCl 은 43.02 meV/Å · 0.855 meV/atom 으로 같다).

---

## 7. ★★ 1저자 질문에 항목별로 답한다

### 7-1. **계면 구조를 어떻게 만드나** — 🔴 **이 논문은 답하지 않는다**

우리 B2 가 막힌 자리와 **정확히 같은 항목들**을 하나씩 대조한다:

| 우리 B2 가 선언해야 하는 것 | 이 논문의 기재 | 판정 |
|---|---|---|
| **격자 정합 알고리즘** (어떤 초격자로 두 상을 맞추나) | ❌ 본문 없음 (`lattice` 0회) · SI(개) p.6: NSS 계면 *"lattice-matching the two slabs with minimal strain"* 한 줄 — 알고리즘 · 허용 변형 **SI 에도 없음** | 🔴 못 배운다 |
| **변형률**(누구를 얼마나 늘리나 · 한쪽 vs 양쪽 배분) | ❌ **없음** (`strain` 0회). 서론에 *"interface mismatch"* 라는 **동기 문장 1회**뿐 · SI(개) S.5 (p.14): 샌드위치는 **Na 쪽만 가로 −2.4 %** (NSS 그대로 = 한쪽 몰빵) | 🟠 한 계 한 판 |
| **표면 종단**(어느 면·어느 원자층으로 자르나) | ❌ **없음** (`termination` 0 · `slab` 0) · SI(개): 면 Na(110)/NSS(010) 만 · 원자층 선택 **SI 에도 없음** | 🔴 못 배운다 |
| **상대 배향**(면내 회전/평행이동 표본 수) | ❌ **없음** · **SI 에도 없음** (한 배향) | 🔴 못 배운다 |
| **분리거리 gap** | ❌ 본문 없음 (`vacuum` 0) · SI(개) S.5: 샌드위치 **2.25 Å** (최단 원자쌍 2.27 Å) | 🟠 한 값 |
| **표본 수 / 시드** | ❌ 본문 없음 (Fig. 4 에 오차막대 0) · SI(개): σ = 계당 궤적 1 개 · 구멍 찾기 50 출발 (0.15 Å 흔듦 · 절반 3 % 압축) · 강건성 격자 온도당 시드 4 | 🟠 |
| **셀 크기 / 원자수** | ⚠ **간접**: Fig. 4C 에서 MACE-MD 를 **3456 원자**까지, VASP-MD 는 **576–600 원자**가 한계 · SI(개): 데이터 계면 272 · 구멍 찾기 샌드위치 712 · 배치 샌드위치 **2712** (28.66 × 28.66 × 100.82 Å³) | 🟠 상한만 |
| **비정질 계면을 다루나** | ⚠ **간접**: Fig. 2A 3·4번 패널이 비정질-비정질, 원전 ref 45 = Wang/Aykol/Mueller 비정질 계면 논문 · SI(개) p.7–8: 그 데이터 (용융-급랭) 를 그대로 받아 씀 | 🟠 **원전이 더 유용** |

⇒ **★ 결론: 이 편의 계면 구조 표본 규약을 우리 B2 보고량 정의에 "그대로 쓸 수 있는" 항목은
0 개다.** (12-06 SI(개) 대조 뒤에도 그대로 — 한 계 (Na/NSS) 의 간격 · 변형 값 몇 개뿐 · 표본 규약이 아니다.) 이 편은 *"계면 구조가 다양해서 표본추출이 어렵다"* 를 **문제로 제기하고**,
그 해법을 **"MD 로 20,000개 뽑아 K-means 로 추려라"** 로 답한다. 즉 **"초기 계면을 어떻게
짓나"가 아니라 "이미 지어진 계면에서 학습 프레임을 어떻게 고르나"** 를 푼 논문이다.
**우리 B2 의 🔴 미정의는 전자(前者)의 문제**이므로 **이 편으로는 닫히지 않는다.**

🔵 **다만 우리 B2 에 쓸 수 있는 것이 딱 하나 있다** — **"admissible state 를 하나 고르지 말고
분포를 학습 데이터로 삼는다"** 는 발상 전환. 우리 B2 의 병은 *"난수·xy 이동·비정질 표면이라
상태가 여럿인데 고르는 규칙이 없다"* 인데, 이 편의 태도는 **고르지 않고 다 넣는다**이다.
⇒ B2 를 **스칼라 W_ad 하나**로 정의하지 말고 **`W_ad` 의 표본 분포**로 정의하고
집계 규칙(중앙값/최소/평균 ± 표본수)을 **미리 선언**하면 회신 BJ 의 판정 기준을 만족한다.
(이건 이 논문의 주장이 아니라 **우리 해석**이다.)

### 7-2. **fine-tune 데이터를 계면에서 어떻게 뽑나 / 벌크 모델이 왜 실패하나 / 몇 점 필요한가**

- **왜 실패하나**: 저자들은 *"broad generality of U-MLIPs often comes at the cost of reduced
  accuracy for task-specific materials"* 라고만 쓴다. **계면 특유의 실패 모드(전하이동·이종결합·
  공간전하)를 물리적으로 진단하지 않는다.** 정량 근거는 Fig. 2C 의 `Reference` 막대뿐이고,
  그것도 **U-MLIP zero-shot 이 아니라 문헌의 다른(대개 전용) MLIP** 값이다.
  🔴 ⇒ **"MACE-MP-0 zero-shot 이 계면에서 얼마나 틀리나" 를 이 논문은 재지 않았다.**
  우리가 제일 알고 싶은 그 숫자(=UMA 를 그냥 믿어도 되나)의 **MACE 판**조차 없다.
- **몇 점 필요한가** ✅ **여기는 답이 있다**:
  - **종잣값 20–50 개** perturbed 구조 (pre-fine-tuned 모델용)
  - **후보 풀 ~20,000** (MD 로 생성, DFT 라벨 불필요)
  - **최종 학습셋 ~500–4,000 프레임**. Fig. 3 에서 **수렴 지점은 계 의존**:
    Na/Na₃SbS₄ 는 **~500 프레임**에서 이미 포화, LLZTO 는 **1000–2000** 필요.
  - **⇒ 실무 수치: DFT 라벨 500–2,000점 + 종잣값 20–50점.**
  - ⚠ SI(개) p.20: Li/LPSCl 은 쓸 수 있는 3,208 중 **2,000 (62 %)** 을 썼다 — 우리 화학에서 '적은 라벨' 이 검증된 것은 아니다.
- **능동학습**: ❌ 안 쓴다 (§4-D). 미래과제로 남겼다.

### 7-3. ★★ **무엇을 검증하나 — 계면 물성까지 가나?** 🔴 **안 간다**

전문 검색: **`work of adhesion` 0회 · `adhesion` 0회 · `interfacial resistance` 0회 ·
계면 Li 이동/계면 전도도 0회 · 계면 반응/분해 0회.**

Fig. 4 의 검증 3계 = **T-Na₃SbS₄ · LLZTO · LPSCl** — **셋 다 단일상 벌크다.**
계면 6종으로 **학습**해 놓고, **검증은 벌크 3종에서** 한다.

| 검증 층위 | 이 논문 | 판정 |
|---|---|---|
| 힘·에너지 RMSE (계면 구조에서) | ✅ 함 (Fig. 2) | 유일하게 계면에서 한 검증 |
| **계면 접착일 W_ad** | ❌ | 🔴 없음 |
| **계면 저항 / 계면 Li 이동** | ❌ | 🔴 없음 |
| **계면 반응·분해산물** | ❌ | 🔴 없음 |
| 벌크 σ (EIS 대조) | ✅ 함 (Fig. 4A) | **벌크** |
| 벌크 E, ν | ✅ 함 (Fig. 4B) | **벌크** |
| **DFT 대비 정확도를 계면에서 따로 보고하나** | ❌ **아니다.** 계마다 하나의 RMSE 만 낸다 — **계면 영역과 벌크 영역을 분리한 오차 보고가 없다** | 🔴 **핵심 결함** |
| **계면 MD 안정성** (SI(개) S.5 · p.14–18) | ✅ 함 — Na\|Na₃SbS₄\|Na 2712 원자: FIRE 는 100 K 덥히기 ~50 fs 안에 폭주 (Na–Na 1.11 · Na–S 1.36 Å) · 고친 FIRE+SR′ 도 300 K 에서 **35 시도 (세 회차) 중 저장된 구간 0** · 마지막 회차 30/30 중단 (감시 = 온도 > 2500 K 또는 원자쌍 < 1.35 Å) · 저자 결론 = *"configurations … outside the sampled distribution"* | 🔴 **계면에서 실패** |

(W_ad · 계면 저항 · 계면 반응 · 계면층 분리 RMSE 는 **SI(개) 에도 없음** · S.5 의 214 프레임 오차 (0.176 meV/atom · 10.0 meV/Å) 는 **벌크** 부분집합.)

🔴 **이것이 이 편의 가장 심각한 논리 구멍이다.** 계면 슬랩의 RMSE 는 **원자 대부분이 벌크**라
벌크 정확도에 지배된다. **계면 근방 원자만 따로 뽑은 힘 오차**를 보고하지 않으면,
"계면에서 정확하다" 는 **증명되지 않는다.** 초록의 *"accurate MLIPs in solid–solid battery
interfaces"* 는 **현재 데이터로 뒷받침되지 않는다.** 개정판 SI 는 오히려 계면 MD 실패를 스스로 보고한다 (위 표 끝 행).
⇒ **우리가 계면 MLIP 을 하면 반드시 넣어야 할 항목**: `RMSE(계면층) / RMSE(벌크층)` 분리 보고.

### 7-4. **"AI-ready" 가 무슨 뜻인가 — 우리가 이식할 형식인가**
§4-C 참조. **형식(스키마·API·메타데이터·라이선스)은 없다.** ref 42 를 인용한 수사다.
이식 가능한 것은 **파이프라인 순서**뿐이고, 그건 코드 100줄이면 우리도 짠다:
`perturb(20–50) → 짧은 fine-tune → MD → SOAP → PCA → K-means(k=N) → 대표 N개 DFT 라벨 → replay fine-tune`.
🔵 우리 `tools/` 에 붙일 자리: `tools/ionic/` 의 MLIP 계열 + `dscribe`(SOAP) 의존성 1개 추가.

### 7-5. ★ **어느 파운데이션 모델을 쓰나 — UMA 가 있나?** ❌ **없다**
- **백본은 MACE-MP-0 하나**다. 사사(Acknowledgement)도 MACE GitHub 커뮤니티에 한다.
- 서론 열거: MACE-MP-0(17) · CHGNet(18) · EquiformerV2(19) · MatterSim(20) · DPA(21) ·
  Orb(22) · GPTFF(23) · SevenNet(24) · GNoME(25) · Allegro-FM(26).
- **전문 검색: `UMA` 0회** (유일한 "uma" 는 참고문헌 저자명 *Ne**uma**nn*) · **`fairchem` 0회** ·
  **`OMat` 0회** · **`eSEN` 0회**.
- ⇒ ⛔ **"이 논문이 UMA 를 검증했다" 는 인용 금지.** UMA 계열은 이 편의 시야에 없다.
- SI(개) 도 **UMA 0 회** · 기반 모델은 **MACE-MPA-0 medium** (S.6).
  (EquiformerV2 가 인용되지만 이는 FAIR 의 **이전** 아키텍처이고, UMA 체크포인트가 아니다.)

### 7-6. **어느 계면인가 — 우리 계와 얼마나 겹치나**
§3 표. **직접 겹침 2건**: #5 `Li ‖ Li₆PS₅Cl`(= 우리 comp1 + Li 금속 음극 계면),
#4 `Li₃PS₄ ‖ Li₃B₁₁O₁₈`(= 황화물 SE ‖ **붕산염 코팅** — 우리 B₂O₃ 축과 화학이 같은 줄).
**겹치지 않음**: 우리의 주축인 **황화물 SE ‖ 산화물 양극(NCM/LiNiO₂)** 계면은
**이 논문에 없다.** ⇒ **우리 Stage 11 의 그 계면은 이 편으로 커버되지 않는다.**

### 7-7. **저자가 스스로 적은 한계**
놀랍게도 **한계 절이 없다.** 결론에서 미래과제 한 문장(*"uncertainty-aware active learning …
long-timescale and multiscale simulations"*)이 전부다. 🔴 **자기비판 0.** preprint 라는 점과
함께 감안해야 한다.

---

## 8. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | FIRE 3부품 도식 — (A) frozen/trainable 층 분할, (B) **replay**(에폭마다 사전학습 데이터 sub-sample + task mini-batch), (C) 표본추출 파이프라인(20–50 perturbed → pre-fine-tuned → MD → ~20,000 → SOAP+PCA+K-means → refined) | **파이프라인 순서를 그대로 이식**. ⚠ replay 비율·동결 층수 미기재라 그림만으로는 재현 불가 |
| 2 | (A) 6계 스냅샷 (B) 힘 패리티(Train/Valid) (C) **E·F RMSE 막대 = FIRE/Vanilla/Reference** | **§5-2 표가 이 편의 알맹이.** 우리 계(LPSCl) 실제 값 = **0.86 meV/atom · 43.02 meV/Å** — 초록의 "20 meV/Å" 이 아니다 |
| 2C | 초록 주장과 자기 그림의 불일치 | ⛔ **"<1 meV/atom, ~20 meV/Å" 를 황화물 계면에 적용 금지** |
| 3 | (A,B) PCA 커버리지 n=500→4000 (C,D) RMSE·시간 vs 데이터 크기, FIRE/Random/Scratch/Vanilla | **필요 라벨 수 산정 근거**: 500–2000 프레임. **표본추출 비용 = 파인튜닝의 0.3–0.4 %** |
| 3B | LLZTO PCA 에서 n=500 이 **왼쪽 클러스터를 통째로 놓친다**(figure-read) | 우리가 쓰면 **클러스터별 최소 할당(stratified)** 강제 |
| 3C | n≈100 에서 **FIRE > Random**(더 나쁨), n≥2000 에서 FIRE ≈ Random | 본문의 *"across all data sizes"* 반증. **다양성 표본추출 이득은 계 의존** |
| 4 | (A) 구조·MSD·EIS Nyquist (B) E·ν 대 실험 (C) MACE-MD vs VASP-MD 벽시계 | 🔴 **검증이 전부 벌크다.** 계면 물성 0건 |
| 4A | LPSCl: D=4.29×10⁻¹¹ m²/s · σ_MD 0.75 vs σ_EIS 0.89 mS/cm · MSD 창 50–200 ps · 오차막대 없음 | ⛔ **MD 온도 미기재 + D↔σ 불일치(89배) → D 값 이식 금지.** 창(50–200 ps)은 우리 2–50 ps 와 다름 |
| 4B | E: Na₃SbS₄ 31/28 · LLZTO 156/127 · **LPSCl 26/40 GPa** (FIRE/실험) · ν 0.27/0.31, 0.26/0.26, 0.34/0.37 | **LPSCl −35 % 가 최악.** 단 실험 E 는 **AFM 공간평균**이라 우리 DFT C_ij 와 축이 다름 |
| 4C | MACE-MD 1.3→1.4 s/step (16→3456 atoms) · VASP-MD 1.0→195 s/step (16→576) | 규모 상한 근거. ⚠ **16 원자에선 VASP 가 더 빠르다** · 하드웨어 미기재 |
| S1 | (SI(개) p.5) 6 계 학습 · 검증 손실 (0–300 에폭 · 모든 계에서 ≈225 에폭에 손실이 튄다 — 2 단계 (SWA) 가중 전환으로 보임 · MACE 기본 SWA 시작 = 최대 에폭의 3/4 = 225 로 알고 있음 · *우리 추정*) + 힘 패리티 Train/Valid — Li/LPSCl 패리티의 Valid 산포가 가장 넓다 | 수치 없음 · Fig. 2B 의 큰 판 |
| S2 | (SI(개) p.12) **AFM 탄성률 지도** 5 × 5 µm — 컬러바 T-NSS 12.4–42.4 · LLZTO 2.10–252 · **LPSCl 4.85–74.8 GPa** (가운데 눈금 27.4 · 127 · 39.8 = Fig. 4B 실험 막대) | 실험 E 가 어떻게 한 숫자가 됐는지의 단서 (§5-4) · ⚠ 앞 판의 'S2 = 문헌 표' 는 Table S2 와 혼동 |
| Table S1 | (SI(개) p.5) 데이터셋 6 — 훈련 크기 · 출처 · 코드 | §3 · §6 |
| Table S2 | (SI(개) p.6) 문헌 MLIP 8 행 (2 행은 MAE 표지) — Li₆PS₅Cl: MTP 6.1 / 157 (Ou 2024) · NNP 1.16 / 130 (Lee 2024) | ⚠ v1 Fig. 2C `Reference` 막대 값과 하나도 같지 않다 → 막대 출처 확인 불가 ⚠ **원문과 다름 (2026-12-21 전수조사 · 이 줄의 주장은 그대로 두고 표시만 함)**: Ou 2024 Table III 의 6.1 meV/atom · 0.157 eV/Å 는 다섯 MTP 가운데 Σ5 GB MTP 하나의 **학습** RMSE (검증 아님) — `ou2024_lpscl_bulk_grain_boundary_diffusion_mtp_quality_level_active_learning` L54. |
| S3 | (SI(개) p.13) XRD T-NSS · LLZTO · LPSCl (Cu Kα · 표준 카드 눈금) — 그림 축 10–80° ↔ 본문 '10–70° 스캔' · LPSCl 에 15–25° 넓은 언덕 (*우리 판독* · 설명 없음) | 상 확인용 · 수치 없음 |
| Table S3 | (SI(개) p.16) 기반 · FIRE 4 모델 스트레스 시험 (쌍 스캔 16 셀 · 구멍 찾기 50) | §7-3 · §12-3 |
| Table S4 | (SI(개) p.17) 짧은 거리 반발벽 DFT ↔ 기반 ↔ 파인튜닝 7 쌍 | §12-3 ★ |
| Table S5 | (SI(개) p.19) 모델 · 학습 파일 · 평가셋 · 가중 · 배치 (⚠ 가중 · 배치 열은 쪽 밖으로 넘쳐 PDF 화면에 안 보임 — 글자층에서 읽음 · 크롭은 메모리 사본의 페이지 상자를 넓혀 그림) | §5-2 · §6 |
| Table S6 | (SI(개) p.20) Na/NSS 모델별 시험 행렬 ('not measured' = 안 돌림 · 마지막 열 일부 쪽 밖) | §7-3 |

---

## 9. Post-processing ★

- **정확도**: 에너지/힘 **RMSE**, 힘 **패리티 플롯**(Train/Valid). ⚠ hold-out 테스트셋 선언 없음.
- **구성공간 진단**: **SOAP**(DScribe) → **PCA 2차원 투영** → **K-means** 클러스터링.
  - 기록 방식: PC1–PC2 산점도에 **전체 풀(회색) 위에 선택 표본(색)** 을 겹쳐 그린다.
    → **우리도 이 그림은 바로 만들 수 있다** (표본 대표성을 눈으로 보이는 유일한 그림).
- **수송**: MSD → 선형적합 → **D = slope/6** → **Nernst–Einstein + Haven 보정** → σ.
  ⚠ 창(50–200 / 100–500 ps), 온도, H_R 값 **전부 미기재** → SI(개) S.3: 온도 **298 K** · H_R **0.35 · 0.40 · 0.30 (곱함)** · n = N c(1−c) · 창 숫자 = **SI 에도 없음** (§5-4 철회 상자).
- **역학**: Young's modulus, Poisson's ratio (계산 방법 미기재 — 변형-응력? 탄성행렬? 불명) → SI(개) S.3: **변형–응력법 탄성상수 → VRH → E · ν**.
- **실험 대조**: EIS **등가회로 피팅**(`R1–(R2‖CPE1)–(R3‖CPE2)–W1`) · **AFM 나노역학 맵의 공간평균**.
- **성능**: MD **s/step vs 원자수** 로그-로그 (MACE vs VASP).

> 🔵 **우리가 바로 차용할 것 2개**: ① **SOAP+PCA 커버리지 그림**(학습셋 대표성 시각화)
> ② **s/step vs 원자수** 벤치마크 그림(우리 UMA vs QE 로 다시 그리면 규모 상한을 방어할 수 있다).

---

## 10. 🔴 비판 — 이 논문의 약한 자리

1. **"6종 계면"이 과장.** 6종 중 LLZTO 는 계면이 아니라 도핑 벌크이고, LiCl/GaF₃ 도 저자 자신이
   "disordered SE" 로 분류한다. **실질 계면 4종.**
2. **초록 수치가 자기 그림과 모순.** `<1 meV/atom` → 1.04 존재. `~20 meV/Å` → 43.02, 54.18 존재.
   **하필 황화물 두 계**가 낙제.
3. **"across all data sizes" 가 Fig. 3C 로 반증됨.** n≈100 에서 FIRE 가 Random 보다 2배 나쁘다.
4. **계면 물성 검증 0건.** 학습은 계면, 검증은 벌크. **계면층/벌크층 분리 RMSE 도 없다**
   ⇒ *"계면에서 정확하다"* 가 증명되지 않았다.
5. **재현 불가.** functional·k-mesh·ecut·supercell·replay 비율·동결 층수·MD 온도·앙상블·
   시드 수 — **본문에 하나도 없다.** SI 없이는 아무것도 못 한다. → SI(개) 가 대부분 채웠다 (§6) · 남는 것 = 동결 층수 ·
   SOAP 하이퍼 · 하드웨어 · 계면 종단.
6. **MD 온도 미기재 + 캡션/본문 모순** (*"at relevant temperatures"* vs *"room-temperature"*),
   그리고 **인쇄된 D 와 인쇄된 σ 가 Nernst–Einstein 으로 30–120배 어긋난다**(우리 검산). → SI(개): 298 K · 어긋남은
   **n = N c(1−c) 와 H_R 곱** 으로 0.6–1.3 배 안까지 설명된다 (우리 산수) — 대신 **H_R 를 곱하는 규약이 인용원 정의와 반대** (§5-4 상자).
7. **오차막대 0.** Fig. 4 전부 단일 궤적으로 보인다 (SI(개) S.3 확인). 우리 3-seed 규율(±16 %)에 비추면
   σ·E 의 "일치"는 산포 안에 있을 수도 있고 아닐 수도 있다 — **판정 불가**.
8. **기준값의 품질 편차.** ν 의 Na₃SbS₄ 앵커가 **뉴로모픽 메모리 학회 포스터**(ref 55)다.
9. **비교의 축이 섞였다.** E 는 실험(AFM 공간평균), ν 는 문헌 계산 — 같은 막대 그림에
   "Experiment" / "Reference" 로 라벨만 바꿔 나란히 둔다.
10. **자기 한계 절이 없다.** preprint + 자기비판 0.
11. **능동학습·불확실도 부재.** `grasselli2025` 가 지적한 *"벤치마크가 불확실도를 안 본다"* 의 사례.
12. **`Reference` 막대의 정체가 불투명.** 문헌 6편(44,47,49–54)에서 뽑았다는데 **RMSE 와 MAE 를
    섞었다고 본문이 자인**한다(*"(RMSE or MAE)"*). **다른 지표를 같은 막대에 그렸다.** SI(개) Table S2 도 8 행 중
    2 행이 MAE 표지 · 막대 값과 일치하는 행 없음.
13. **(SI(개)) 파인튜닝이 짧은 거리 반발을 깎는다.** Table S4: 7 쌍 전부 파인튜닝 모델의 벽이 기반 모델보다 낮다 —
    Li/LPSCl **S–S −92 %** · Li–Li −72 % (기반 −36 % · −9 %) · Na/NSS 계면 MD 붕괴 (S.5). 개정판 제목의 'Stress-Testing' 이 이것이다.

---

## 11. 우리 DFT/MLIP 대비 (comp1 / modelc) → `../our_dft_baseline.md`

⚠ **아래는 전부 "소환값(문헌) vs 우리 값" 대조이고, 우리 db 로 옮기는 표가 아니다.**

| 항목 | 이 논문 (LPSCl 계) | 우리 (comp1 = Li₆PS₅Cl) | 판정 — 진짜 차이인가 방법 차이인가 |
|---|---|---|---|
| **MLIP 백본** | MACE-MP-0 (fine-tuned) · SI(개) = MACE-MPA-0 medium | **UMA-s-1p1 (omat), zero-shot** | 🔵 **다른 축.** 이 편은 파인튜닝, 우리는 무조정. **직접 비교 불가** |
| **σ (RT)** | MD 0.75 / EIS 0.89 mS/cm | ⛔ **절대 σ 인용 금지** (규율) | ⛔ 비교 자체를 안 한다 |
| **D** | 4.29×10⁻¹¹ m²/s (온도 미상 → SI(개) S.3 **298 K**) | 3.09×10⁻⁶ cm²/s **@600 K** | 🔴 **비교 불가** — 온도가 다르다 (298 ↔ 600 K) |
| **MSD 창** | **50–200 ps** (LPSCl) | **2–50 ps 고정** (우리 규약) | 🟠 **방법 차이.** 창이 다르면 D 가 다르다. 우리 창이 더 짧은 대신 자유절편 |
| **시드** | 오차막대 없음 = 1궤적 (SI(개) S.3 확인) | 600 K **3-seed**, Ea 0.197±0.032 eV | ✅ **우리가 더 엄격** |
| **Young's modulus** | FIRE ≈ 26 GPa / AFM 실험 ≈ 40 | **E_VRH 22.06 GPa** (DFT relaxed-ion) | 🟠 **우리 DFT 와 저쪽 MLIP 이 26 vs 22 로 가깝다.** 그런데 저쪽 "실험" 40 은 둘 다와 멀다 → **AFM 공간평균이 다른 양을 잰다**(기공·입계·접촉모델). ⇒ **방법 차이가 지배** |
| **ν (푸아송비)** | FIRE 0.34 / ref 0.37 | n/a (우리 C_ij 에서 유도 가능하나 미등록) | — |
| **계면 W_ad** | ❌ **없음** | γ_SE(comp1) **1.211 J/m²**, `Wad` v2 1.107±0.027 J/m² | 🔴 **대조군이 없다.** 이 편은 계면 물성을 안 잰다 |
| **NCM 계면** | ❌ 없음 (Li 금속 · 붕산염 코팅만) | Stage 11 `run_cathode_interface.py` (LiNiO₂) | 🔴 **겹치지 않는다** |
| **무질서 처리** | ❌ 미기재 | SQS/enumerate 미선언 (우리도 약점) | ⚪ **양쪽 다 부실** — 이 편을 근거로 우리를 정당화할 수 없다 |
| **불확실도** | 없음 | `force_contrast` M=3 (UMA/MACE/SevenNet) | ✅ **우리가 더 앞선다** |

---

## 12. ★ 우리 좌표 — 계면 축(B1·B2·Stage 11)에 이 편을 어디에 놓나

### 12-1. 우리 계면 자산과 결함 (2026-09-09 현재)
| 자산 | 상태 |
|---|---|
| `tools/doping/run_cathode_interface.py` (Stage 11) | **273 배치에서 0회 실행** |
| UMA melt-quench 비정질 표면 파이프라인 | `adhesion_v2_3000K_melt` (5 seeds) 등 존재 |
| `db/properties/adhesion.json` | γ_SE(comp1) **1.211 J/m²** · Wad v2 comp1 **1.107 ± 0.027** / comp2 1.046 ± 0.074 |
| 실측 앵커 | `lee2026_mechanical_halogen_argyrodite_drycoating` **AFM-FS W_ad = 194 / 180 / 316 / 298±11 / 249 aJ** (5조성) ⚠ 그 논문의 **계산층은 우리 digest 가 "약함" 등급** → **실험층만** 앵커 |

**우리 결함 (비준 카드 §6 + Codex BJ)**
- `run_cathode_interface.py:105,110,113` — `MaxwellBoltzmannDistribution` · `Langevin`(×2) 이
  **rng 미지정** ⇒ `Wad_std` **재현 불가**
- 표면·조성·면적·변형률·배치 분포·분리 기준 **미선언** (`adhesion.json` 에 strain 0.2 / 1.1 / 3.3 %
  가 흩어져 있고 어느 규칙으로 골랐는지 없음)
- `run_cathode_interface.py:50–51` — **`build_ncm_1L`: LiNiO₂ R-3m (a=2.878, c=14.19) 를 "NCM" 이라
  부른다. Co·Mn 이 없다.** ⇒ **별도 카드 필요**
- Codex BJ 판정: **B2 = 🔴 미정의** (*"admissible state 다수 + 선택·집계 규칙 없음"*)

### 12-2. **이 편의 계면 구조 표본 규약을 B2 에 그대로 쓸 수 있나** — 항목별 답
| B2 가 선언해야 할 것 | 이 편에서 가져올 수 있나 |
|---|---|
| 격자 정합 알고리즘 | ❌ **없다** |
| 변형률 배분 규칙 (우리: SE 를 NCM 에 맞춰 강제 변형 — 한쪽 몰빵) | ❌ **없다** |
| 표면 종단 | ❌ **없다** |
| 상대 배향 표본 수 (우리: xy 시프트 5 seeds) | ❌ **없다** (저쪽도 오차막대 없음 = 표본 1) |
| 분리거리 (우리: `GAP = 2.5 Å` 고정) | ❌ **없다** |
| **난수 고정** | ❌ **없다** (저쪽도 시드 미기재 — **우리와 같은 병**) |
| **셀 크기 상한** | 🟠 **간접**: MLIP 3456 원자 OK / DFT 576–600 원자 한계 |
| **상태를 고르지 말고 분포로 다루는 태도** | 🔵 **이것 하나** — §7-1 참조 |

⇒ **★ 결론: B2 는 이 편으로 안 닫힌다.** 계면 구조 표본 규약은 **우리가 처음부터 써야 한다.** (12-06 SI(개) 대조 뒤에도 같다 — Na/NSS 한 계의 간격 2.25 Å · Na 쪽 −2.4 % 뿐 · §7-1)
이 편이 주는 것은 **"표본을 하나로 줄이지 말고 분포째 다뤄라"** 는 방향뿐이다.

🔵 **B2 를 정의하려면 우리가 지금 당장 할 수 있는 것 (이 편과 무관하게 우리 자산으로)**
1. `run_cathode_interface.py:105,110,113` 에 **`rng` 인자 명시** → `Wad_std` 재현성 확보 (GPU 0)
2. **`LiNiO₂ ≠ NCM` 카드** 를 `kb/` 에 박고 파일·필드 이름을 `lno` 로 바꾸거나 주석 고정
3. **B2 를 스칼라가 아니라 분포로 재정의**: `X_B2(M) = median{W_ad} ± MAD, n=k seeds`,
   집계 규칙·시드 수·strain 배분·gap·종단을 **결과 보기 전에** 선언
4. 표면 종단·strain 배분은 **`choi2025_mlip_cu_taxn_interfacial_adhesion`** 쪽을 먼저 보는 게 낫다
   (그 편은 계면 접착을 MLIP 으로 직접 잰다 — **이 편은 안 잰다**)

### 12-3. **계면 fine-tune 이 우리에게 필요한가 — UMA 를 그냥 믿어도 되나**
🔴 **이 논문은 답하지 않는다.**
- 이 편은 **MACE-MP-0** 만 다루고 **UMA 를 한 번도 언급하지 않는다** (§7-5).
- 게다가 **U-MLIP zero-shot 의 계면 오차 자체를 재지 않았다** — `Reference` 막대는
  문헌의 **다른 전용 MLIP** 값이지 MACE-MP-0 무조정 값이 아니다.
- ⇒ ⛔ *"이 논문이 파인튜닝 없이는 계면에서 못 쓴다고 했다"* 는 **인용 불가**.
  이 논문이 보인 것은 **"파인튜닝하면 문헌 값보다 낫다"** 뿐이다.
- ★ **12-06 SI(개) S.5 · Table S3 · S4 (p.14–18) — 기반 모델 ↔ 파인튜닝을 짧은 거리에서 직접 쟀다**: 진공 이량체 DFT
  곡선 대비 벽 높이 (0.9 Å · Li–Li 1.2 Å) — Li/LPSCl **S–S DFT 127.4 · 기반 81.1 (−36 %) · 파인튜닝 10.6 eV (−92 %)** ·
  **Li–Li 4.99 · 4.55 (−9 %) · 1.41 (−72 %)** · 7 쌍 전부 파인튜닝 쪽이 더 많이 잃는다 (−28 ~ −92 % ↔ 기반 −7 ~ −79 %) ·
  Na/NSS 쌍 스캔 16 셀: 기반 **16/16** · FIRE 10/16 · 계면 MD: FIRE 폭주 · FIRE+SR′ 저장 구간 0 (마지막 회차 30/30 중단).
  ⇒ *'짧은 거리에서는 기반 모델 그대로가 파인튜닝보다 DFT 에 가깝다'* 는 **이 편 자료로 말할 수 있다** (단 벌크 정확도 ·
  계면 에너지는 별개 · MACE 이야기지 UMA 아님). ⇒ 우리가 파인튜닝하면 **쌍 압축 · 구멍 찾기 시험을 결과 전에 등록하고
  같이 돌린다** (그들의 판정선 = d_phys − 0.3 Å 아래 가짜 극소 없음 · 0.85 d_phys 아래 반발력 · 1.2 Å 벽 > 3 / 5 / 8 eV —
  결과 전 2026-08-06 동결).

🔵 **그래도 방향 신호는 있다** — 6계 중 **황화물 두 계가 파인튜닝 후에도 제일 나쁘다**
(43 / 54 meV/Å). **황화물 계면이 이 종류 모델에 어려운 화학**이라는 약한 증거다.
우리 계에 대해서는 **직접 재는 수밖에 없다**: `force_contrast`(UMA/MACE/SevenNet M=3) 를
**계면 구조에서** 돌려 세 모델 산포를 보는 것이 **GPU 0 에 가장 가까운 진단**이다.
(⚠ 이건 `grasselli2025` 판정대로 **epistemic uncertainty 가 아니라 오설정 대조**다.)

### 12-4. **비용** — 계면 라벨 몇 점, GPU 몇 시간
| 항목 | 이 논문 (소환값) | 우리 이식 시 |
|---|---|---|
| 종잣값 (perturbed) | **20–50 구조** | 계면 1종당 20–50 SCF |
| 후보 풀 (MD, 라벨 불필요) | **~20,000 구조** | MLIP-MD 로 생성 — 싸다 |
| **최종 DFT 라벨** | **500–4,000 프레임** (계 복잡도 의존; 단순계 500 포화, 다상계 1000–2000) | 🔴 **여기가 진짜 비용**. 계면 슬랩 300–600 원자 × 1,000점 SCF = **우리 자원으론 큰 캠페인** |
| 표본추출 (PCA/K-means) | **2–3 min** (파인튜닝의 0.3–0.4 %) | 사실상 공짜 |
| 파인튜닝 | **13–18 h** (n=4000; **하드웨어 미기재 · SI 에도 없음**) | GPU 1장 기준 비슷한 자릿수로 추정 (⚠ 근거 약함) |
| **DFT 라벨링 시간** | ❌ **논문에 없다** (SI 에도 없음) | 🔴 **이 편으로는 예산 산정 불가** |

⇒ **★ 정직한 결론: 이 편은 "GPU 몇 시간" 을 답해 주지 않는다.** 하드웨어도, 라벨링 비용도
없다. 답하는 것은 **"DFT 라벨 500–2,000점이면 수렴한다"** 는 **라벨 개수**뿐이고,
그것도 **계면이 아니라 이 편의 6계 기준**이다.

### 12-5. 🎤 talk 역링크
`litdb/talks/lee2026_skku_mlip_materials_design.md` §99-10 **인입 대기열 6건**을 확인했다 —
**이 논문은 그 표에 없다** (대기열은 MTP/SevenNet/GNoME/argyrodite hydrolysis 계열).
⇒ **역링크 대상 없음.** 다만 그 talk 의 MLIP 축과 주제가 인접하므로, 향후 대기열에 넣을 때
이 digest 를 정본으로 걸면 된다.

---

## 13. 인용 가능 문장 (deck / 원고용) — **preprint 표기 필수**

- "Liu et al. (arXiv 2601.17847, **preprint**) show that replay-augmented continual fine-tuning of
  MACE-MP-0 lowers energy/force RMSE against plain fine-tuning in all six battery solid–solid
  systems they studied (e.g. 1.29 → 0.86 meV/atom and 55.5 → 43.0 meV/Å for Li/Li₆PS₅Cl)."
  ⚠ SI(개) S.6: Fig. 3 의 Vanilla 는 가중 10:1 · 배치 4 · Fig. 2 Vanilla 설정은 SI 에도 없음 → 이 문장을 쓸 때
  *"same training settings"* 라 하지 않는다 · Li/LPSCl 값은 따로 둔 200 프레임 기준 (SI(개) Table S5).
- "Diversity-based selection (SOAP → PCA → K-means) costs only ~0.3–0.4 % of the fine-tuning
  wall time, so the sampling step is essentially free."
- "Fine-tuned MLIP-MD keeps a near-constant wall time per step from 16 to 3456 atoms, whereas
  first-principles MD scales cubically and is limited to ~600 atoms by memory."
- ⛔ **쓰면 안 되는 문장**: *"FIRE achieves force RMSE ~20 meV/Å at sulfide interfaces"*
  (실제 43–54) · *"validated on six solid–solid interfaces"* (실질 4) ·
  *"validated interfacial properties"* (계면 물성 검증 0건) ·
  *"UMA fine-tuning"* (UMA 를 안 씀) · *"the fine-tuned potential runs stable interface MD"* (SI(개) S.5 에서 붕괴) ·
  *"MLIP-MD conductivity agrees with EIS without fitting"* (H_R 곱 · n 규약에 기댐 · 저자도 parameter-free 아님이라 적음).

---

## 14. 기법 용어 미니사전

- **U-MLIP (universal MLIP)**: 수십만~수백만 개 결정 구조(Materials Project 등)로 미리 학습한
  범용 원자간 퍼텐셜. 임의 조성에 바로 쓸 수 있는 대신, 특정 계에서는 전용 모델보다 부정확.
- **Fine-tuning**: 사전학습 모델의 가중치를 출발점으로, **작은 task 데이터로 이어 학습**하는 것.
  이 편은 앞 층을 얼리고(frozen) 뒤 층만 학습(Fig. 1A).
- **Catastrophic forgetting**: 새 데이터만 계속 학습하면 이전에 배운 것을 잃는 현상.
  좁은 계면 데이터만 먹인 모델이 MD 중 분포 밖 배치에서 폭주하는 이유.
- **Replay**: 그 망각을 막으려고 **사전학습 데이터를 매 에폭 조금씩 다시 섞어 먹이는** 기법.
  ← **이 편의 유일한 알고리즘적 신규성**.
- **SOAP (Smooth Overlap of Atomic Positions)**: 원자 하나 주변의 이웃 배치를 회전불변 벡터로
  바꾸는 서술자. "이 두 구조가 얼마나 비슷한가" 를 숫자로 만든다. 구현은 **DScribe**.
- **PCA + K-means 표본추출**: SOAP 벡터를 2–수십 차원으로 줄이고(PCA), k 덩어리로 나눠(K-means)
  **덩어리마다 대표를 뽑는다** → 비슷한 구조 중복 라벨링을 피한다.
- **Pre-fine-tuned model**: 20–50개 구조로 **아주 짧게** 파인튜닝한 임시 모델. 목적은 정확도가
  아니라 **MD 가 안 터지게 하는 것**.
- **RMSE (energy, meV/atom / force, meV/Å)**: MLIP 정확도의 표준 두 지표. ⚠ **MAE 와 섞으면 안 된다**
  (이 편의 `Reference` 막대가 그 죄를 자인한다).
- **Nernst–Einstein + Haven ratio**: MSD 에서 얻은 tracer 확산계수 D\* 를 전도도 σ 로 바꾸는 식.
  H_R = D\*/D_σ. **H_R = 1 을 가정하면 이온 간 상관운동을 무시**하는 것 — 우리 계열 실측은
  0.235–0.315 (adeli2019).
- **AFM 나노역학 맵**: 팁을 격자점마다 눌러 힘-거리 곡선을 얻고 접촉모델로 국소 탄성률을 뽑는 것.
  **공간평균 E** 는 기공·입계를 포함하므로 **단결정 DFT C_ij 와 같은 양이 아니다**.
- **등가회로 `R–(R‖CPE)–(R‖CPE)–W`**: 임피던스 스펙트럼을 벌크/입계/전하이동 + Warburg 확산으로
  나누는 표준 회로. 반원 2개 + 꼬리.

---

## 15. ⚠ **못 한 것 / 확인 못 한 것** (필수 절)

1. **SI (S.1–S.4) 를 못 봤다.** 우리에게 온 PDF 는 본문 21 pp 뿐. 네트워크가 막혀 arXiv 원본도
   못 받았다. ⇒ **계면 구조 생성 · DFT 설정 · replay 비율 · MD 온도/앙상블 · Table S2(문헌 비교) ·
   Fig. S1–S3 을 전부 확인 못 했다.** 위 §6·§7-1 의 "❌ 없음" 은 **"본문에 없음"** 이지
   "논문 전체에 없음" 이 아니다. **SI 를 구하면 §6·§7-1 을 다시 써야 한다.**
   → ✅ **12-06 개정판 SI 로 §5 · §6 · §7 · §12 의 해당 칸을 고쳤다** (끝 절) · v1 의 SI 원본은 여전히 못 봤다 (판 차이).
2. **본 그림 / 안 본 그림**: 크로핑된 **4장 전부 실제로 열람**(Fig. 1·2·3·4) + Fig. 4B·4A(LLZTO/LPSCl
   MSD)·Fig. 3C-left 를 **고해상도로 재크로핑해 확대 판독**. **SI 그림(S1–S3)·Table S1–S2 는
   파일 자체가 없어 미열람.** → ✅ 12-06 열람 (개정판 · 그림 S1–S3 · 표 S1–S6 크롭).
3. **형제편(`liu2026_finetuning_umlip_tutorial`)을 아직 못 읽었다.** 동시 진행 중이라
   `litdb/papers/` 에 없다. **저자 겹침·주장 겹침·모순 여부를 대조하지 못했다.**
   특히 **replay 비율·동결 층수** 같은 빠진 하이퍼파라미터가 튜토리얼 편에 있을 수 있다.
4. **`Reference` 막대의 출처 6편(ref 44,47,49–54)을 원문 대조하지 않았다.** 그 값이 어떤 조건
   (계 크기·functional·테스트셋)에서 나온 것인지 모른다 ⇒ **"한 자릿수 개선" 주장을 독립 검증 못 함.**
5. **D↔σ 30–120배 불일치는 우리 검산이다.** 격자상수·이온수를 우리가 문헌값으로 넣었고
   (LPSCl a=9.86 Å/24 Li, LLZTO a=12.95 Å/52 Li, T-Na₃SbS₄ V≈373 Å³/6 Na),
   저자가 쓴 Haven 비·온도를 모른다. ⇒ **"저자가 틀렸다" 가 아니라 "본문 정보로는 재현 불가" 로만 읽어야 한다.**
6. **Fig. 3C/3D 의 수치는 눈금 판독(figure-read ≈)** 이다. Fig. 2C 만 막대에 숫자가 인쇄돼 있어
   정확값이다. **Fig. 4B 의 E·ν 도 전부 figure-read.**
7. **하드웨어·라벨링 비용을 확인 못 했다** — 논문에 없다 (SI(개) 에도 없음). ⇒ 우리 GPU 예산으로 환산 불가.
8. **저널 게재 여부를 확인 못 했다** (네트워크 차단). arXiv v1 기준으로만 판단했다. 개정판 SI 가 있다는 것은 v1 뒤
   개정이 있었다는 뜻 — 판 번호 · 게재 여부는 SI 에도 없음.

---

## SI 보강 (12-06 · 원문 SI 대조)

**받은 파일**: `8ce81d44-SI.pdf` · 24 쪽 · 2,096,882 B · sha256 `8de96ea475f30f2becac811e090f91dab80fe4badd91af7f5c22996a9ed92f56` ·
pdfTeX · PDF 만든 날 2026-09-30 (+08) · 1저자 12-06 업로드 · 신뢰 안 하는 자료로 열어 읽기만 · 리포에 원본 안 넣음.

### 판 차이 — 이 SI 는 v1 의 SI 가 아니다

| 항목 | 이 카드 (arXiv 2601.17847**v1** · 2026-01-25) | 받은 SI |
|---|---|---|
| 제목 | *An AI-Ready Fine-Tuning Framework for Accurate Machine-Learning Interatomic Potentials in Solid–Solid Battery Interfaces* | ***FIRE: Fine-Tuning and Stress-Testing Universal Interatomic Potentials for Solid–Solid Battery Interfaces*** |
| 저자 · 소속 · 교신 | 9 명 (Liu · Yu · Wang 공동 1저자 · Zhao · Bo · Xu 교신) | **같다** (순서 · 소속 기호 · 주소 셋 그대로) |
| SI 절 | 본문이 S.1–S.4 로 미룸 | S.1–S.4 **이름 같음** + 새 절 **S.5 응용 예 (스트레스 시험)** · **S.6 모델 신원 · 학습 · 평가 행렬** |
| 본문 그림 | Fig. 1–4 | SI 가 본문 **Fig. 5 (A)(C)** (이량체 벽 높이) 를 가리킨다 |
| 기반 모델 | MACE-MP-0 (ref 17) | **mace-mpa-0-medium (MACE-MPA-0)** · 79,462,305 B · SHA-256 `75428afe3a1d7d8062e19bcaabd5c433623cabf308242ec9fb493e38604fb638` (끝 13 자는 쪽 밖 — 글자층에서 읽음) |
| 날짜 | 2026-01-25 | 판정선 동결 2026-08-06 · 판정 08-11 · 생산 08-13–19 · *"An earlier revision-time stress test"* · PDF 09-30 |
| 같은 숫자 | Fig. 2C Li/LPSCl 0.86 meV/atom · 43.02 meV/Å | S.5 replay 3000 → **0.855 · 43.02** (같은 모델로 보인다) |
| 다른 숫자 | Fig. 2C NSS 0.34 · 18.56 · `Reference` 막대 | Table S6 FIRE (NSS) 0.5 · 19 · Table S2 8 행 — 막대와 일치 0 |
| Fig. 3 기준선 | 3C (NSS) · 3D (LLZTO) 둘 다 Random · Scratch · Vanilla | *"The three baselines of Fig. 3 were run on Na/Na3SbS4"* |

⇒ **같은 논문의 개정판 SI** (v1 뒤 · 판 번호 · 게재 여부는 SI 에도 없음). v1 의 SI 원본은 여전히 못 봤다.
카드 본문의 **'SI(개)'** 표지 = 이 파일에서 읽은 것. v1 본문 수치와 섞을 때는 계마다 같은 모델인지 따로 본다.

### SI 구성 (24 쪽)
p.1 표지 · p.2–4 **S.1** FIRE 상세 (표집 · 파인튜닝 전략 · 손실 곡선) · p.4–8 **S.2** 데이터셋 (DFT 설정 · 계마다 출처) +
**Fig. S1** (p.5 · 손실 곡선 + 힘 패리티 6 계) + **Table S1** (p.5 · 데이터셋 6) + **Table S2** (p.6 · 문헌 MLIP 8 행) ·
p.8–11 **S.3** MD (탄성 VRH 식 1–5 · 확산 · 전도도 식 6–8 · H_R) · p.11–13 **S.4** 실험 (시료 · 특성) + **Fig. S2** (p.12 · AFM 지도) +
**Fig. S3** (p.13 · XRD) · p.14–18 **S.5** 응용 예 (Na|NSS|Na 샌드위치 붕괴 · DFT 라벨 · 진단 이량체 · 수리 세트 · 판정선 ·
교차 계 DFT 닻 · 강건성 격자 · 계면 사후 분석) + **Table S3** (p.16 · 스트레스 시험) + **Table S4** (p.17 · 반발벽) ·
p.18–21 **S.6** 모델 신원 · 학습 프로토콜 + **Table S5** (p.19) + **Table S6** (p.20) · Fig. 5 에너지 기준 · H_R 출처 · p.21–24 참고문헌 25.
⚠ 쪽 밖으로 넘친 글자 (LaTeX 넘침): p.18 SHA-256 끝 13 자 · p.19 Table S5 의 가중 (wE:wF:wσ) · 배치 열 · p.20 Table S6
마지막 열 일부 — PDF 화면에는 잘려 안 보이고 글자층에 있다 (카드의 그 값은 글자층에서 읽음).

### 우리 모델에 쓸 값
1. **짧은 거리 반발벽 (Table S4)** — Li/LPSCl **S–S @0.9 Å: DFT 127.4 · MACE-MPA-0 81.1 · 파인튜닝 10.6 eV** · **Li–Li @1.2 Å:
   4.99 · 4.55 · 1.41 eV** → 우리가 LPSCl 계면 MLIP 을 파인튜닝하면 쌍 압축 · 구멍 찾기 시험을 **결과 전에 등록**하고 같이 돌린다
   (판정선 = §12-3). 우리가 쓰는 길 (UMA zero-shot) 은 이 표가 직접 말하지 않는다 — UMA 는 이 편 밖.
2. **계면 MD 감시 규칙** (S.5): 온도 > 2500 K 또는 원자쌍 < 1.35 Å 이면 구간 버림 · 25 ps 단위 체크포인트 — 우리 계면 MD
   (W_ad · 계면 수송) 에 쓸 만한 안전장치 꼴 (값이 아니라 절차).
3. **Li/LPSCl 계면 데이터 출처** = An et al. 2025 *ACS Nano* 의 3,208 구성 (Li 핵생성 슬랩) — Li 금속 ‖ LPSCl 라벨이 필요하면
   이 공개 데이터가 먼저 (이 편은 그 62 % 를 썼다).
4. **LPSCl 펠릿 실험** (S.4 + v1 Fig. 4): MTI 분말 (5 µm) 냉간 370 MPa 10 min · EIS 0.89 mS/cm · AFM 탄성률 지도 4.85–74.8 GPa
   (가운데 눈금 39.8) — 온도 · 두께 · 전극 · 접촉 모형이 빠져 **앵커로 쓰지 않는다** (우리 σ_grain 3.0 · E_VRH 22.06 과 같은 양 아님).
5. **전도도 환산 규약** (식 8 · n = N c(1−c) · H_R 곱) 은 우리 규약 (Adeli 정의 H_R = D\*/D_σ) 과 반대 쪽이다 → 이 편의 σ_MD 를
   우리 표에 옮기지 않는다 (§5-4 상자).

### SI 에도 없는 것
동결 층수 · SOAP 하이퍼 (r_cut · n_max · l_max · σ) · GPU 하드웨어 · DFT 라벨 비용 · 계면 정합 알고리즘 · 종단 · 배향 표본 ·
DFT+U · 무질서 (S/Cl · Ta · 빈자리) 배열 방법 · MSD 적합 창 숫자 · 탄성 변형 크기 · 이온 이완 여부 · AFM 접촉 모형 · 팁 보정 ·
컬러바 규칙 · EIS 온도 · LPSCl 펠릿 두께 · 전극 · Fig. 2 Vanilla 학습 설정 · W_ad · 계면 저항 · 계면층만의 RMSE · 판 번호 · 게재 여부.

### SI 안의 엇갈림 (기록만)
- 훈련 크기: Table S1 (1000–2000) ↔ Table S5 실제 훈련 파일 (900–2700) ↔ p.20 사용 수 (NSS 3000 · LPS/LBO 1820 …)
- replay: 버퍼 1,000 고정 (S.1) ↔ Li/LPSCl 'replay sample budget' 3000–15000 (S.5)
- 범함수 인용: PBE 에 [4] = RPBE 논문 (S.2) ↔ [25] PBE 1996 (S.5)
- 탄성 식: LPSCl 체적탄성률 분모 2 (정답 3) · LLZTO (P1) 에 정방정 B_V · B_R 식
- H_R: '실험 문헌' 이라 하나 NSS 인용원 (ref 22) 은 제목상 MLFF 계산 논문
- XRD: 본문 10–70° 스캔 ↔ 그림 축 10–80°
- MD 길이: S.3 '0.5 ns 생산 궤적' ↔ v1 Fig. 4A 의 LPSCl · LLZTO MSD 축 0–200 ps (그린 범위만 잘랐는지 SI 에도 없음 · 판 차이일 수도)
- 데이터 효율: 초록 주장 ↔ p.20 저자 자신의 한정 (10,000 프레임 넘는 세 계만)

### 고친 자리 (이 보강에서 · 76 자리)
1 머리 메타 · 2–4 §0-2 (제목 · 판 설명 · 계면 구조 문단) · 5–6 §1 (데이터 효율 · 벌크만) · 7 §2 실험 층 · 8–13 §3 표 여섯 행
(데이터 출처) · 14 §4-A 동결 · 15 §4-B replay · 16 §4-C 표집 세부 · 17 §4-D LLZTO 능동학습 · 18–20 §5-2 (평가셋 · `Reference` ↔
Table S2 · A/B 정정) · 21–22 §5-3 (학습 한 번 · 기준선 · 하드웨어) · 23–25 §5-4 (D→σ 철회 상자 · 궤적 1 · E · ν 방법 + 컬러바
판독) · 26–39 §6 표 14 칸 · 40 §6 판정 · 41–48 §7-1 표 8 행 · 49 §7-1 결론 · 50 §7-2 · 51–52 §7-3 (계면 MD 행 · 초록 문장) ·
53 §7-5 · 54–57 §8 그림 · 표 행 · 58–59 §9 · 60–63 §10 (5 · 6 · 7 · 12 + 새 13) · 64–66 §11 · 67 §12-2 결론 · 68 §12-3 · 69–70 §12-4 ·
71–72 §13 · 73–76 §15 (1 · 2 · 7 · 8).

크롭 (`litdb/figures/liu2026_ai_ready_finetuning_solid_solid_interfaces/`): `fig_S2.png` · `fig_S3.png` = 추출기 그대로 (리포 밖
사본에서 실행) · `fig_S1.png` · `tab_S1.png`–`tab_S6.png` = 손 크롭 (추출기 S1 은 빈 곳이 절반 넘고 · 표 크롭은 본문 문단까지
들어가며 · 표 S1 은 못 잡음 · S5 · S6 은 쪽 밖 열 때문에 메모리 사본의 페이지 상자를 넓혀 그림 — 사유 = figures.json
`manual_crop`) → 새 크롭 9 장 · 열어 보고 확인. 추출기의 'Fig. S4 · S5' 끝 번호 경고는 'Section S.4 · S.5' 를 그림 참조로 읽은 것
(SI 그림은 S1–S3 뿐).
