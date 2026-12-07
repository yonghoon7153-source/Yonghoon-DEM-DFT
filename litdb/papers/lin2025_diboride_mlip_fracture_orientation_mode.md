<!-- digest 표준 양식 (paper-level STANDALONE) — digest 2026-12-07 · Claude API (litdb-curator 절차) · 메인 세션 대조 전.
     크롭 20 장 = 그림 17 장 (본문 Fig. 1–8 · SI Fig. S1–S9) + 표 3 장 (Table 1 · Table 2 · Table S2). 모두 실행기 (tools/litdb/extract_figures.py) 가 잘랐고 손 크롭은 없다.
     추출기 경고: Table S1 (tS1) 은 'p1 영역 없음' 으로 크롭이 없다. SI p.1 글 층으로 읽었다.
     첨부로 본 그림 (크롭 5 장): Fig. 1 · Fig. 2 · Fig. 3 · Fig. 4 · Fig. 5.
     안 본 그림 (크롭 미첨부 · 크기 상한 6 MB · 12 장): Fig. 6 · Fig. 7 · Fig. 8 · Fig. S1 · S2 · S3 · S4 · S5 · S6 · S7 · S8 · S9.
       이 그림들의 값은 본문 · SI 글 층 (인쇄값) 과 document 블록의 쪽 그림에서 읽었다. 쪽 그림에서 읽은 값에는 '쪽 그림으로 봄 (크롭 아님)' 을 달았다.
       쪽 그림은 해상도가 낮아 판독 오차를 넓게 잡았다.
     표 3 장 (Table 1 · 2 · S2) 은 PDF 글 층을 정본으로 썼고 크롭은 보지 않았다. 윗줄 (bar) 이 들어간 Miller–Bravais 지수는 글 층에서 깨진다. 지수는 크롭 (Fig. 1 · 2 · 5) 또는 쪽 그림으로 확인했다.
     쪽 표기: 본문 PDF p1–13 = 인쇄 쪽 1–13 (Acta Mater. 301 (2025) 121568 · p.1 에는 쪽 번호가 인쇄돼 있지 않다).
       SI PDF p1–10 = 인쇄 '1/10'–'10/10' (p.1 에는 번호가 없다). 'p.n' = 본문 · 'SI p.n' = SI.
     [F] 값 규율에 따라 우리 수치 (W · γ · 탄성 · 전도도) 는 싣지 않고 위치만 적었다.
     분류 = litdb W_ad (DEM-DFT) 갈래 · 🔨 취성 파괴 · 벽개 · 입계 분리. -->

# Machine-learning potentials predict orientation- and mode-dependent fracture in refractory diborides — Lin et al. (*Acta Mater.* **2025**, 301, 121568)

> slug `lin2025_diboride_mlip_fracture_orientation_mode` · DOI `10.1016/j.actamat.2025.121568` · type `MLIP (MTP · K 제어 균열판 분자 정역학 0 K) + AIMD/DFT (VASP · PBEsol · 학습 · 검증) + exp (큐브코너 나노압입 · FIB · HRTEM · GPA)` · PDF `litdb/inbox/batch_fracture/6. Machine-learning potentials predict orientation-and mode-dependent fracture in refractory diborides.pdf` (본문 13 pp) + SI `litdb/inbox/batch_fracture/6. Sup) Machine-learning potentials predict orientation-and mode-dependent fracture in refractory diborides.pdf` (10 pp · Table S1–S2 · Fig. S1–S9) · digested `2026-12-07` · status ✅ · 태그 **[외부]** · 🔨 취성 파괴 · 벽개
> elements: Ti, Zr, Hf, B
> methods: DFT, AIMD, MD, MLIP, elastic, phonon
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-07 · 메인 세션 대조 2026-12-07 — 숫자 (인쇄 줄) 12/12 · 뜻 대조는 안 함

> **저자**: Shuyao Lin (a, b · 교신) · Zhuo Chen (c) · Rebecca Janknecht (a) · Zaoli Zhang (c) · Lars Hultman (b, d) · Paul H. Mayrhofer (a) · Nikola Koutná (a, b) · Davide G. Sangiovanni (b)
> - a = Technische Universität Wien, Institute of Materials Science and Technology (Vienna)
> - b = Linköping University, Department of Physics, Chemistry, and Biology (IFM)
> - c = Austrian Academy of Sciences, Erich Schmid Institute of Materials Science (Leoben)
> - d = Center for Plasma and Thin Film Technologies, Ming Chi University of Technology (New Taipei City)
> - 교신 = S. Lin (shuyao.lin@tuwien.ac.at) (p.1).
>
> **일정 · 공개**: 접수 2025-06-10 · 수정 2025-09-08 · 채택 2025-09-19 · 온라인 2025-09-30. OA CC BY (p.1). 자료 공개 = "Data will be made available on request." (p.12). 이해충돌 없음 (p.11).
>
> **자금** (p.11–12): VR-2021-04426 · FunMat-II (Vinnova 2022-03071) · SFO-Mat-LiU No. 2009 00971 · KAW2016.0358 · KAW2019.0290 · FWF P33696 · FWF 10.55776/PAT4425523 · FFG Bridge · iDAP+. 계산 자원 = NAISS (NSC · PDC · 2022-06725) · VSC.
>
> **CRediT** (p.11):
> - Lin = 원고 · 시각화 · 방법 · 조사 · 분석 · 자료
> - Koutná = 감독 · 방법 · 개념
> - Sangiovanni = 감독 · Software · 방법 · 조사 · 개념
> - Chen · Janknecht = 조사 · 검토
> - Zhang · Hultman · Mayrhofer = 자원 · 자금
>
> Jeff Sakamoto 는 저자가 아니고, 참고문헌 103 편에도 나오지 않는다.
>
> **계보**
> - 같은 1저자 · 같은 MLIP 학습 · 검증 규약의 선행 논문:
>   - [28] S. Lin et al., *Npj Comput. Mater.* 10 (1) (2024) 67 — TiB2 MLIP · 인장 · 파괴
>   - [29] S. Lin et al., *Acta Mat.* (2025) (accepted) — 전단이 일으키는 상변태
>   - [30] N. Koutná et al., *Mater. Des.* 256 (2025) 114307 — MAB 상
> - K 제어 균열판의 원전:
>   - [55] Andric & Curtin, *J. Mech. Phys. Solids* 106 (2017) 315–337
>   - [56] Andric & Curtin, *Model. Simul. Mat. Sci. Eng.* 27 (1) (2018) 013001
>   - [57] Sangiovanni et al., *Phys. Rev. Mater.* 7 (10) (2023) 103601
>   - [58] Sangiovanni et al., *Acta Mater.* 294 (2025) 121121 — 크기 외삽 척도식의 원전
> - 실측 K_Ic 3.08 의 출처: [45] C. Fuger et al., *Mater. Res. Lett.* 11 (8) (2023) 613–622 (같은 시료).
>
> 🎤 관련 발표: 확인하지 못했다. talk 인입 대기열은 메인 세션이 본다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

> **읽는 목적 ([F])**: 다음 절차를 우리 쪽 UMA 균열 MD 의 본보기로 가져온다.
> - MLIP (종류 · 학습 자료) 학습과 검증 (0 K 격자 · C_ij · 표면 에너지)
> - K 제어 균열판 (원자 수 · 두께 · 하중) 에서 Mode I/II K_Ic · σ_f 를 거시 한계로 외삽하는 절차
> - 크기 의존 · 방위 의존
>
> **분류**: litdb W_ad (DEM-DFT) 갈래의 **🔨 취성 파괴 · 벽개 · 입계 분리** 절. 이 논문은 단결정 벽개만 다룬다. 입계 · 계면 분리 모사는 없다.
>
> **부류 표지** (§3 전체 · 값마다 단다): 〔γ〕 · 〔σ_th〕 · 〔K_at〕 · 〔K_G〕 · 〔실측〕. 정의는 §3 머리에 있다. 계산 부류와 〔실측〕 은 같은 줄에 두지 않는다.

| 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|
| Q1 MLIP 종류 | MTP (moment tensor potential). mlip-2 패키지를 LAMMPS 에 붙여 쓴다. 계마다 따로 하나씩 학습했다 (TiB2 · ZrB2 · HfB2). MTP 수준 (level) · 컷오프 반경 · 기저 수 · 손실 가중치는 적혀 있지 않다. | [인쇄 p.2 §2.2 · p.3 §3.1] · 수준 · 컷오프 · 가중치 [미확인] |
| Q2 학습 자료 | AIMD (VASP · PBEsol · 300 eV · Γ · 720 원자 · 300 K · 1200 K 평형) 가 출처다. 내용은 다음과 같다. ① 여러 결정 방향의 일축 인장 (벽개까지) ② 여러 미끄럼계의 전단 (격자 미끄럼 활성까지) ③ "configurations under extreme loading conditions" ④ 국소 B 과잉 · 적층 결함 환경 (p.11) ⑤ 유한 온도 파괴 모사에서 나온 표면 배치 — (0001) 은 주로 TM-B 종단 (SI p.5). 최종 배치 수는 TiB2 221 · ZrB2 436 · HfB2 303 이다. | [인쇄 p.3 · p.11 · SI p.1 Table S1 · SI p.5] · 배치당 원자 수 [미확인] |
| Q3 학습 절차 | 외삽 등급 MV 를 쓰는 반복 active learning 이다. 반복마다 MV > MV_thr = 2 인 배치를 최대 20 개 학습 집합에 더한다. "learning set" 의 모든 배치에서 MV < 2 가 될 때까지 다시 학습한다. MD 중에도 MV 를 감시한다. | [인쇄 p.2] · 반복 횟수 [미확인] |
| Q4 학습 오차 | RMSE 는 다음과 같다. 에너지 0.002 · 0.008 · 0.007 (SI 캡션 단위 'meV/atom' — 본문과 단위가 맞지 않는다, §14) · 힘 0.11 · 0.20 · 0.24 eV/Å · 응력 0.34 · 0.39 · 0.63 GPa · MV 0.13 · 0.34 · 0.33. 평형 AIMD 대비 차는 ΔE_pot 1.62 · 0.92 · 1.82 meV/atom · Δa 0.001 · 0.002 · 0.000 Å · Δc 0.000 · 0.001 · 0.002 Å 이다 (순서 TiB2 · ZrB2 · HfB2). | [인쇄 SI p.1 Table S1] · 별도 시험 집합 오차 [미확인] |
| Q5 검증 — 0 K 격자 | MLIP-MS 와 0 K DFT 의 a · c 차는 최대 0.70 % (HfB2 a) 이다. | [인쇄 p.4 Table 1] · [카드 산술 §3a] |
| Q6 검증 — C_ij · 다결정 계수 | C11 · C33 · C44 · E · B · G 는 10 % 안이다 (최대 HfB2 C33 +8.1 %). 비대각 성분은 최대 HfB2 C12 +17.5 % 이고 ZrB2 C13 도 +12.8 % 다. 0 K C_ij 는 응력-변형법 (변형 ≤ 1 %) 으로, 300 K C_ij 는 AIMD 0–4 % 다항식 맞춤으로 구했다. | [인쇄 p.2 · p.3 · p.4 Table 1] · [카드 산술 §3a] |
| Q7 검증 — 표면 에너지 | relaxed γ 를 세 면 (0001) · (101̄0) · (1̄21̄0) 에서 비교했다. relaxed · unrelaxed 와 (0001) 종단 3 종 (TM-B · B-B · TM-TM) 은 Table S2 에 있다. 계산 조건은 60 원자 slab · 12 Å 진공 · 3×3×1 k · 300 eV. 본문은 "lower than 6.5%" 라고 썼지만 Table 1 로 산술하면 최대 10.1 % 다 (§14 ①). | [인쇄 p.2 · p.3 · Table 1 · SI p.5 Table S2] · [카드 산술] |
| Q8 기타 검증 | ① phonon DOS: DFT (phonopy · 0.01 Å 변위 · 2×1×2 · '32 atoms') 와 MLIP (phonoLAMMPS) 를 비교했다. ② 300 K 계단 인장: AIMD 와 ML-MD 를 비교했다 (TiB2 는 파단까지, ZrB2 · HfB2 는 변형 0.06 까지). ③ 두께 불변: Λ = 0.5 · 1.0 · 1.5 nm 를 시험했다. | [인쇄 SI p.2 · Fig. S1 · S2 · S3 캡션] · 판독은 §5.1 · §5.12 (쪽 그림으로 봄 · 크롭 아님) |
| Q9 균열판 크기 · 원자 수 | 정사각판이고 넓이는 A = L². 본문 표기는 최대 "≈ 10⁶ atoms (A = L² ≈ 250² nm²)" 다. 쓰인 크기는 다음과 같다. Fig. 4c 는 ≈800 · 4,000 · 9,000 nm². Fig. 5 와 혼합 모드는 900 nm² (30 nm × 30 nm). Fig. S9 는 L ≈ 5 nm. Fig. S4 의 자료점은 ≈2×10² – 1.5×10⁴ nm² 범위다. | [인쇄 p.2 · p.7 · Fig. 4c · Fig. S9 캡션] · Fig. S4 범위 [판독 · 쪽 그림으로 봄] · 원자 수 [카드 산술 §3d] · 최대 면적 표기는 불일치 후보 (§14 ⑬) |
| Q10 두께 | 균열 전선 방향으로 주기 경계이고 두께는 "approximately 0.5 nm" 다. 0.5 · 1.0 · 1.5 nm 를 시험한 결과 "the stress values are invariant with respect to plate thickness" (SI p.2). 차이 패널의 눈금은 ~10⁻⁵–10⁻⁴ 이다. | [인쇄 p.2 · SI p.2] · 차이 단위 [미확인] |
| Q11 하중 | 균열 끝을 가운데 둔 frame 영역 원자를 이방 LEFM 변위장 Δu(r,θ) = F(r,θ; C_ij) ΔK_I 로 옮긴다. 증분은 ΔK = 0.02 MPa·√m 이다. 증분마다 frame 을 뺀 모든 원자를 CG 로 이완한다 (상대 에너지 10⁻¹⁴ · 힘 10⁻¹⁴ eV/Å). 균열은 반 단층 (half monolayer) 을 지운 원자 날카로운 균열이다. 균열면 건너 원자 사이 상호작용을 ≈1 nm 범위에서 차단 (screening) 했다. 균열면 위아래 원자층 수는 같다. 하중 모드는 K_I · K_II · K_mix 다. | [인쇄 p.2 · SI p.7] · frame 폭 · 초기 균열 길이 [미확인] |
| Q12 임계 (개시) 판정 | 균열 끝의 "rupture of the first chemical bond" 로 판정한다. 결합 길이가 갑자기 크게 늘어나고 (보통 원래의 ~2 배), K–σ 곡선이 떨어진다. 결합 종류 (B-B · TM-TM · TM-B) 마다 문턱이 다르다. | [인쇄 p.3 · p.5 · p.11 · SI p.7 · Fig. S9] |
| Q13 거시 외삽 | 크기마다 독립 모사해 K_Ic(A) · σ_max(A) 를 얻는다. 이를 차수 N (2 ≤ N ≤ 5) 역다항식의 선형결합으로 맞춰 A → ∞ 극한값 K∞_Ic · σ∞_max 와 그 표준편차를 낸다. Ref. [58] 의 척도식이다. 유효 조건 (i)–(iv) 는 SI p.4 에 있다. | [인쇄 p.3 · p.6 · SI p.4 · Fig. S4 · Table 2 캡션] |
| Q14 크기 의존 | K 의 크기 의존은 약하다. TiB2 Nr.1 은 800 → 9,000 nm² 에서 1.90 → 1.86 이고 외삽값은 1.81 ± 0.03 이다. σ_max 의 크기 의존은 강하다. 같은 크기 구간에서 5.98 → 3.35 GPa 이고 외삽값은 2.00 ± 0.77 이다. 세 점은 σ ∝ L^(−0.48) 에 놓인다. | [인쇄 Fig. 4c 그림 글자 · Table 2] · [카드 산술 §3d] |
| Q15 방위 의존 | 6 방위 × 3 계에서 K∞ 는 1.74–2.89 MPa·√m, σ∞ 는 1.61–2.36 GPa 다. 같은 (0001) 면에서 전선 방향만 다른 TiB2 Nr.1 과 Nr.2 가 1.81 대 2.35 로 30 % 차이 난다. 균열 경로도 계와 방위에 따라 다르다 (Fig. 5). | [인쇄 Table 2 · p.6] · [카드 산술] |
| Q16 Mode II · 혼합 모드 | 대상은 TiB2 하나다. 본문은 Nr.3 · Nr.6, SI 는 Nr.4 · Nr.5 를 다룬다. A ≈ 900 nm² 에서 Mode-I 비율을 0–100 % 까지 10 % 간격으로 바꿨다. 거시 외삽은 하지 않았다 (p.7). K_mix = √(K_I² + K_II²) (Eq. 1a–c). | [인쇄 p.2 · p.7–10 · Fig. 6 · 7 · S5–S7] |
| Q17 σ_f (σ_max) 의 정의 | "extracted from the tensile stress versus stress-intensity curve at the value of K_I corresponding to the rupture of the first chemical bond" (p.5). 어느 부피 · 어느 응력 성분인지는 정의돼 있지 않고 Ref. [58] 로 넘긴다. | [인쇄 p.5] · 정의 [미확인] |
| Q18 Griffith 대조 | K^G_Ic = [2 E^unrel_surf Λ̄⁻¹₂₂]^½ (Eq. 2) 이고 Λ̄ 는 탄성 텐서로 계산한 Stroh 에너지 텐서다. 입력은 MLIP-MS 의 unrelaxed γ 와 0 K C_ij 다. 이 둘의 비 K∞/K^G 는 0.80–1.43 이다. | [인쇄 p.3 Eq. 2 · p.6 · Table 2 캡션] · [카드 산술 §3c] |
| Q19 실험 대조 | TiB2.04 박막 (~2 μm · [0001] 성장) 에 큐브코너 압입을 17 번 했다 (50–450 mN). 반경 균열 끝에서 FIB 박편을 떠 HRTEM · GPA 로 봤다. 균열은 프리즘면을 따라 가다가 기울어진 면으로 ~40° 꺾였다 (그림 글자 41°). GPA E_xy 국소 최대는 ≈5 % 다. 미세캔틸레버 K_Ic 3.08 은 [45] 의 값이다. | [인쇄 p.3 §2.3 · p.10 · Fig. 8 그림 글자 (쪽 그림으로 봄)] |
| Q20 UMA 균열 MD 본보기로 옮길 것 | 원문에 없음 — 우리 해석은 §12 에 따로 적었다. | §12 |

---

## 1. 한 줄 요약

**무엇을 했나**
- Group-IV 이붕화물 TiB2 · ZrB2 · HfB2 마다 AIMD 로 MTP 형 MLIP 를 학습했다. 학습 자료는 파단까지 변형시킨 PBEsol AIMD 이고, 학습은 active learning 이다.
- 이 MLIP 로 0 K K 제어 균열판 (최대 ~10⁶ 원자 · 두께 ≈0.5 nm) 을 하중했다.
- 6 개 저지수 균열 방위에서 순 Mode-I 의 거시 개시 인성과 강도를 얻었다. K∞_Ic = 1.74–2.89 MPa·√m, σ∞_max = 1.61–2.36 GPa 다.
- 결과는 Griffith 추정 K^G 와 0.80–1.43 배 범위에서 맞는다.
- TiB2 의 혼합 모드 (A ≈ 900 nm²) 에서 Mode-II 성분은 K_c 를 낮추기도 하고 (Nr.3 최소 1.84 · 순 Mode-I 2.32) 높이기도 한다 (Nr.6 최대 2.38). 동시에 균열을 기저면이나 피라미드면으로 꺾는다.
- 큐브코너 나노압입한 TiB2(0001) 박막에서 본 ~40° 편향과 GPA 전단 ~5 % 가 이 그림과 정성적으로 맞는다.

**우리에게 쓸모**
- 'MLIP 검증 → K 제어 균열판 → 크기 외삽 → Griffith 대조 → 모드 혼합 주사' 의 절차 본보기다.
- 다만 σ∞ 외삽은 약하다. 자료는 σ ∝ L^(−½) 를 따르는데 점근값은 맞춤 함수 꼴에 기대고, 표준편차가 ±0.2–0.8 GPa 다.
- 원문 안에 맞지 않는 숫자가 여럿 있다 (§14).

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 조성 | 연구유형 |
|---|---|---|---|---|
| Lin · Chen · Janknecht · Zhang · Hultman · Mayrhofer · Koutná · Sangiovanni | *Acta Materialia* 301 (2025) 121568 | 10.1016/j.actamat.2025.121568 | α-TMB2 (TM = Ti, Zr, Hf) · AlB2 형 (P6/mmm) · 화학양론 질서 결정 (계산) / TiB2.04 박막 (실험) | MLIP (MTP) K 제어 MS + MLIP-MD + AIMD/DFT 학습 · 검증 + 나노압입 · HRTEM · GPA |

**키워드** (p.1): Transition metal diborides · Machine-learning interatomic potentials · Fracture toughness · Molecular statics.

**동기 (원문)**
- 박막 세라믹은 인성을 재기 어렵다. "their experimental characterization remains challenging—especially for ceramic thin films, where size and interfacial effects hinder accurate and reproducible measurements." (p.1 Abstract)
- 이붕화물의 인성 · 강도 문헌은 드물다. 박막의 화학양론도 TMB1.53–2.72 로 크게 흔들린다. 결함 밀도가 높다 ([43,44] · p.2): "information on the toughness and strength available in the literature for TMB2:s is sparse [40–42]." (p.2)
- "The limitations of the experiments provide further motivation to use MLIPs to characterize fracture initiation in diboride systems." (p.2)

**질문**
- (a) 결함 없는 단결정의 방위별 Mode-I K_Ic · σ_f (거시 외삽) 는 얼마인가?
- (b) 개시 뒤 균열은 어느 면으로 가는가? 계 · 방위마다 다른가?
- (c) Mode-II 성분은 K_c 와 경로를 어떻게 바꾸는가? (TiB2)
- (d) 실험 (압입 균열) 과 맞는가?

---

## 3. 핵심 수치 총정리 ★

**부류 표지 정의** — 값마다 달았다. 계산 부류와 〔실측〕 은 같은 줄에 두지 않는다.

| 표지 | 뜻 |
|---|---|
| 〔γ〕 | DFT · MLIP 표면 에너지 γ (벽개 에너지 = 2γ). 0 K · 결함 없는 평판 slab 이고, relaxed 인지 unrelaxed 인지 함께 적는다. |
| 〔σ_th〕 | 결함 없는 단결정의 이상 (이론) 인장 강도. MLIP-MD · 300 K · ~10³ 원자. |
| 〔K_at〕 | 원자 단위 K 제어 MS (0 K · 원자 날카로운 균열) 의 유한 크기 K_Ic · K_c · σ_max 와 그 외삽값 K∞ · σ∞. |
| 〔K_G〕 | Griffith 연속체 추정. MLIP-MS 의 unrelaxed γ 와 0 K C_ij (Stroh) 로 만든다. |
| 〔실측〕 | 실험값. 이 논문의 박막 압입 · HRTEM · GPA, 같은 시료의 미세캔틸레버 값 ([45]), 문헌의 벌크 실측 범위. |

### 3a. MLIP 학습 · 검증 수치 (Table 1 · Table S1 · Table S2)

**Table 1** [인쇄 p.4]
- 'This work' 의 DFT 행과 MLIP-MS 행을 옮겼다. 표면 에너지는 relaxed 값이다 (캡션: "relaxed surface energies, E_surf"). (0001) 은 TM-B 종단으로, Table S2 의 relaxed TM-B 값과 일치한다.
- 차 % 행은 [카드 산술: (MLIP − DFT)/DFT × 100] 이다.
- 단위는 격자 Å, C_ij · E · B · G 는 GPa, γ 는 J/m² 다.

| 계 · 출처 | a | c | C11 | C33 | C44 | C12 | C13 | E | B | G | 〔γ〕(0001) | 〔γ〕(101̄0) | 〔γ〕(1̄21̄0) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TiB2 DFT | 3.027 | 3.213 | 654 | 464 | 259 | 76 | 115 | 580 | 263 | 256 | 3.80 | 3.98 | 3.42 |
| TiB2 MLIP-MS | 3.030 | 3.204 | 646 | 440 | 264 | 75 | 126 | 584 | 263 | 259 | 3.80 | 4.12 | 3.57 |
| TiB2 차 % | +0.10 | −0.28 | −1.2 | −5.2 | +1.9 | −1.3 | +9.6 | +0.7 | 0.0 | +1.2 | 0.0 | +3.5 | +4.4 |
| ZrB2 DFT | 3.180 | 3.545 | 539 | 422 | 270 | 52 | 109 | 523 | 226 | 235 | 3.86 | 4.54 | 3.83 |
| ZrB2 MLIP-MS | 3.167 | 3.531 | 541 | 430 | 250 | 55 | 123 | 521 | 235 | 231 | 3.61 | 4.08 | 3.57 |
| ZrB2 차 % | −0.41 | −0.39 | +0.4 | +1.9 | −7.4 | +5.8 | +12.8 | −0.4 | +4.0 | −1.7 | −6.5 | **−10.1** | −6.8 |
| HfB2 DFT | 3.149 | 3.480 | 602 | 432 | 309 | 57 | 105 | 580 | 238 | 266 | 3.88 | 4.53 | 4.07 |
| HfB2 MLIP-MS | 3.127 | 3.473 | 610 | 467 | 311 | 67 | 116 | 602 | 253 | 272 | 3.53 | 4.51 | 3.83 |
| HfB2 차 % | −0.70 | −0.20 | +1.3 | +8.1 | +0.6 | **+17.5** | +10.5 | +3.8 | +6.3 | +2.3 | **−9.0** | −0.4 | −5.9 |

**본문 주장과 산술 대조** [인쇄 p.3]
- 격자: "The deviations in lattice parameters are below 0.7%" → 최대는 HfB2 a 의 0.699 % 로 맞는다.
- 대각 성분과 다결정 계수: "C11, C33, and C44 elastic constants, as well as the polycrystalline bulk (B), shear (G) and Young's moduli (E) differ by less than 10%" → 최대는 HfB2 C33 +8.1 % 로 맞는다.
- 비대각 성분: "For C_i≠j, differences from own reference DFT values are generally ≲ 10% but reach up to 17% for the C12 of HfB2" → +17.5 % 로 맞는다. 다만 ZrB2 C13 +12.8 % 와 HfB2 C13 +10.5 % 도 10 % 를 넘는다.
- 저자의 해석: "Such stringent requirements are met at the cost of reduced accuracy for C_i≠j." (p.3)
- 표면 에너지: "the differences between MLIP-MS and 0 K DFT values are lower than 6.5%" → **맞지 않는다.** ZrB2 (101̄0) 는 −10.1 %, HfB2 (0001) 는 −9.0 %, ZrB2 (1̄21̄0) 는 −6.8 % 다 (§14 ①).

**Table S1 — 학습 오차와 AIMD 대비 차** [인쇄 SI p.1]

| 계 | MV | 에너지 RMSE (캡션 단위 'meV/atom') | 힘 (eV/Å) | 응력 (GPa) | 배치 수 | ΔE_pot (meV/atom) | Δa (Å) | Δc (Å) |
|---|---|---|---|---|---|---|---|---|
| TiB2 | 0.13 | 0.002 | 0.11 | 0.34 | 221 | 1.62 | 0.001 | 0.000 |
| ZrB2 | 0.34 | 0.008 | 0.20 | 0.39 | 436 | 0.92 | 0.002 | 0.001 |
| HfB2 | 0.33 | 0.007 | 0.24 | 0.63 | 303 | 1.82 | 0.000 | 0.002 |

- 본문 (p.3) 은 "remain below 8 meV/atom for energies, 0.24 eV/Å for forces, and 0.6 GPa for stresses" 라고 쓴다.
- 이와 맞추려면 Table S1 의 에너지 열은 eV/atom 이어야 한다 [카드 산술: 0.008 eV/atom = 8 meV/atom]. 캡션 단위와 맞지 않는다 (§14 ⑥).
- HfB2 응력 0.63 GPa 는 '0.6 미만' 이 아니다. HfB2 힘 0.24 는 문턱값과 같다.

**Table S2 — 표면 에너지 전체** 〔γ〕 [인쇄 SI p.5 · J/m²]

| 계 | 값 | (0001) TM-B | (0001) B-B | (0001) TM-TM | (101̄0) | (1̄21̄0) |
|---|---|---|---|---|---|---|
| TiB2 | relaxed DFT | 3.80 | 3.97 | 2.68 | 3.98 | 3.42 |
| | relaxed ML-MS | 3.80 | 3.47 | 2.49 | 4.12 | 3.57 |
| | unrelaxed DFT | 4.33 | 4.04 | 3.40 | 4.78 | 4.04 |
| | unrelaxed ML-MS | 4.02 | 3.98 | 3.46 | 4.36 | 3.88 |
| ZrB2 | relaxed DFT | 3.86 | 4.15 | 2.85 | 4.54 | 3.83 |
| | relaxed ML-MS | 3.61 | 3.88 | 2.34 | 4.08 | 3.57 |
| | unrelaxed DFT | 3.96 | 4.22 | 2.85 | 4.99 | 4.34 |
| | unrelaxed ML-MS | 3.68 | 3.89 | 2.38 | 4.38 | 3.81 |
| HfB2 | relaxed DFT | 3.88 | 3.78 | 2.70 | 4.53 | 4.07 |
| | relaxed ML-MS | 3.53 | 3.34 | 2.42 | 4.51 | 3.83 |
| | unrelaxed DFT | 3.97 | 3.86 | 2.70 | 5.13 | 4.58 |
| | unrelaxed ML-MS | 3.61 | 3.60 | 3.38 | 4.86 | 4.15 |

- **이완 에너지 (unrelaxed − relaxed)** [카드 산술]
  - DFT: TiB2 (0001) TM-B 0.53 · (101̄0) 0.80 · (1̄21̄0) 0.62 / ZrB2 0.10 · 0.45 · 0.51 / HfB2 0.09 · 0.60 · 0.51
  - ML-MS: TiB2 0.22 · 0.24 · 0.31 / ZrB2 0.07 · 0.30 · 0.24 / HfB2 0.08 · 0.35 · 0.32
- **Griffith 입력 (unrelaxed ML-MS) 과 unrelaxed DFT 의 차** [카드 산술]: TiB2 −4 – −9 % · ZrB2 −7 – −12 % · HfB2 −5 – −9 %.
  - unrelaxed DFT γ 를 썼다면 K^G 는 √(γ_DFT/γ_ML) 배, 즉 최대 √(4.99/4.38) = 1.067 배 (ZrB2 (101̄0)) 커진다.
- **SI 문장 대조**: "ML-MS tends to underestimate surface energy by up to approximately 0.5 J/m²" (SI p.5).
  - 산술 최대 과소는 ZrB2 unrelaxed (101̄0) 의 0.61 (4.99 → 4.38) 이다.
  - 예외는 HfB2 unrelaxed TM-TM 으로, ML 이 오히려 +0.68 (2.70 → 3.38) 과대다.

### 3b. 결함 없는 결정의 이상 인장 강도 〔σ_th〕 (Fig. 1a · MLIP-MD 300 K · ~10³ 원자)

[판독 Fig. 1a · 크롭으로 봄]
- 눈금 보간: y 는 40 · 50 · 60 GPa 격자선, x 는 0.10 · 0.15 · 0.20 · 0.25 격자선을 썼다.
- 판독 오차: 강도 ±0.5 GPa, 변형 ±0.005.
- 육각형 두 방향 ([101̄0] 세운 육각형 · [1̄21̄0] 눕힌 육각형) 은 크롭 해상도에서 모양으로 가를 수 없다. 그래서 방향 배정은 [미확인] 이다.

| 계 | [0001] (사각) 강도 · 'cleavage strain' | 육각형 점 ① | 육각형 점 ② |
|---|---|---|---|
| TiB2 (보라) | 52.7 GPa · 0.220 | 63.7 GPa · 0.180 | 55.0 GPa · 0.160 |
| HfB2 (회색) | 50.0 GPa · 0.260 | 50.8 GPa · 0.140 | 43.4 GPa · 0.100 |
| ZrB2 (파랑) | 47.4 GPa · 0.220 | 44.8 GPa · 0.140 | 36.8 GPa · 0.140 |

- **범위**: 이상 강도 36.8–63.7 GPa · cleavage strain 0.10–0.26 [판독].
- **방향 배정 실마리** [추정]: Fig. S3 의 TiB2 ML-MD 계단 인장 (쪽 그림으로 봄) 에서 최대 응력은 [1̄21̄0] ≈61 GPa, [101̄0] ≈55 GPa 다. 이에 비추면 TiB2 의 63.7 ↔ [1̄21̄0], 55.0 ↔ [101̄0] 일 가능성이 크다.
- **본문 주장과 대조**:
  - "TiB2 consistently exhibits the highest theoretical strength, followed by HfB2 and ZrB2" (p.4) — 계별 최대값 (63.7 > 50.8 > 47.4) 과 최소값 (52.7 > 43.4 > 36.8) 은 이 순서를 따른다.
  - "All systems withstand the largest strain along the [0001] axis." (p.4) — 세 계 모두 사각형이 가장 오른쪽 (0.22 · 0.22 · 0.26) 에 있어 맞는다.
- **부류 주의**: 이 값은 결함 없는 결정의 값이다. 균열판 외삽 강도 〔K_at〕 σ∞ 1.61–2.36 GPa (§3c) 와는 정의가 다른 양이다.

### 3c. Mode-I 거시 외삽 〔K_at〕 · Griffith 〔K_G〕 (Table 2)

**Table 2** [인쇄 p.7]
- K∞_Ic · σ∞_max 와 그 표준편차는 크기별 맞춤을 무한 크기로 외삽한 값이다. K^G 는 MLIP-MS 의 unrelaxed γ 와 탄성 텐서로 계산했다.
- 단위: K 는 MPa·√m, σ 는 GPa.

| 방위 | TiB2 K∞ 〔K_at〕 | TiB2 K^G 〔K_G〕 | TiB2 σ∞ 〔K_at〕 | ZrB2 K∞ | ZrB2 K^G | ZrB2 σ∞ | HfB2 K∞ | HfB2 K^G | HfB2 σ∞ |
|---|---|---|---|---|---|---|---|---|---|
| Nr.1 (0001)[101̄0] | 1.81 ± 0.03 | 2.02 | 2.00 ± 0.77 | 2.03 ± 0.04 | 1.86 | 1.83 ± 0.65 | 2.75 ± 0.02 | 1.93 | 2.02 ± 0.64 |
| Nr.2 (0001)[1̄21̄0] | 2.35 ± 0.03 | 2.20 | 1.97 ± 0.49 | 2.08 ± 0.02 | 1.98 | 1.89 ± 0.22 | 2.89 ± 0.02 | 2.05 | 2.04 ± 0.31 |
| (0001) 〔γ〕 E^unrel | 4.02 J/m² | | | 3.68 | | | 3.61 | | |
| Nr.3 (1̄21̄0)[101̄0] | 2.24 ± 0.02 | 2.37 | 2.24 ± 0.63 | 1.74 ± 0.02 | 2.18 | 2.21 ± 0.68 | 2.01 ± 0.02 | 2.20 | 2.27 ± 0.61 |
| Nr.4 (1̄21̄0)[0001] | 1.88 ± 0.02 | 2.29 | 2.22 ± 0.67 | 1.84 ± 0.02 | 2.15 | 1.75 ± 0.29 | 2.25 ± 0.05 | 2.18 | 1.61 ± 0.54 |
| (1̄21̄0) 〔γ〕 E^unrel | 3.88 | | | 3.81 | | | 4.15 | | |
| Nr.5 (101̄0)[0001] | 2.25 ± 0.02 | 2.24 | 2.26 ± 0.69 | 1.74 ± 0.02 | 2.04 | 2.21 ± 0.68 | 2.74 ± 0.03 | 2.22 | 2.36 ± 0.47 |
| Nr.6 (101̄0)[1̄21̄0] | 2.24 ± 0.02 | 2.16 | 1.97 ± 0.60 | 1.93 ± 0.02 | 2.01 | 2.11 ± 0.33 | 2.25 ± 0.02 | 2.20 | 2.26 ± 0.34 |
| (101̄0) 〔γ〕 E^unrel | 4.36 | | | 4.38 | | | 4.86 | | |

**K∞/K^G — 두 계산 부류의 비** [카드 산술]

| 방위 | TiB2 | ZrB2 | HfB2 |
|---|---|---|---|
| Nr.1 | 0.896 | 1.091 | **1.425** |
| Nr.2 | 1.068 | 1.051 | **1.410** |
| Nr.3 | 0.945 | 0.798 | 0.914 |
| Nr.4 | 0.821 | 0.856 | 1.032 |
| Nr.5 | 1.004 | 0.853 | 1.234 |
| Nr.6 | 1.037 | 0.960 | 1.023 |

- 18 개 평균은 1.023, 범위는 0.80–1.43 이다. 18 개 중 8 개는 1 보다 작다 (원자 단위 개시 K 가 Griffith 보다 낮다).
- 본문 (p.6) 은 "deviations … typically within 0.5%–20%, but reaching up to 30% for HfB2 geometries Nr.1 and Nr.2" 라고 쓴다.
  - K∞ 로 나누면 29.8 % · 29.1 % 로 이 '30 %' 와 맞는다.
  - K^G 로 나누면 +42.5 % · +41.0 % 다 (§14 ⑭).

**계별 요약** [카드 산술: 6 방위 단순 평균]

| 계 | K∞ 평균 (MPa·√m) | σ∞ 평균 (GPa) |
|---|---|---|
| TiB2 | 2.13 | 2.11 |
| ZrB2 | 1.89 | 2.00 |
| HfB2 | 2.48 | 2.09 |

- 결론 (p.11) 의 표기는 "HfB2 (≈2.7 MPa·√m) > TiB2 (≈2.3 MPa·√m) > ZrB2 (≈1.8 MPa·√m)" · "similar fracture strengths (≈2.0 GPa)" 다. 결론의 대표값은 평균과 다르다.
  - HfB2 의 2.7 은 Nr.1 · 2 · 5 세 방위의 값이다.
- 순위가 어긋나는 방위는 결론 말대로 둘이다.
  - Nr.1: HfB2 > ZrB2 > TiB2
  - Nr.3: TiB2 > HfB2 > ZrB2
- 초록의 범위 "K_Ic ≈ 1.7–2.9 MPa·√m, σ_f ≈ 1.6–2.4 GPa" (p.1) 는 Table 2 의 최소 · 최대 (1.74 · 2.89 · 1.61 · 2.36) 와 맞는다.

**표준편차의 크기** [카드 산술]
- K∞ 는 ±0.02–0.05 로 상대 1–2.5 % 다.
- σ∞ 는 ±0.22–0.77 로 상대 11–39 % 다.

### 3d. 크기 의존 〔K_at〕 (Fig. 4c · Fig. S4 · Fig. 5 인셋)

**Fig. 4c** [인쇄 · 그림 글자 · 크롭으로 봄] — TiB2 Nr.1

| 판 넓이 | K_IC (MPa·√m) | σ_max (GPa) | 스냅숏 K_I |
|---|---|---|---|
| ≈800 nm² | 1.90 | 5.98 | 1.92 |
| ≈4,000 nm² | 1.88 | 4.07 | 1.90 |
| ≈9,000 nm² | 1.86 | 3.35 | 1.88 |

스냅숏 K_I 는 K_IC + 0.02, 곧 한 증분 뒤다.

**K 의 크기 의존** [카드 산술]
- 800 → 9,000 nm² 에서 −2.1 % 다.
- 지수로 쓰면 ln(1.90/1.86)/ln(√9000/√800) = 0.018 로 거의 평평하다.
- 외삽값은 1.81 ± 0.03 이다 (Table 2).

**σ_max 의 크기 의존** [카드 산술]
- σ·√L (L = √A, nm) 을 계산하면 31.8 · 32.4 · 32.6 GPa·nm^½ 로, 세 점 사이에서 2.6 % 안에서 일정하다.
- 거듭제곱으로 맞추면 σ ∝ L^(−0.48) 이다.
- 이 꼴이 계속되면 L → ∞ 에서 σ → 0 이다. 반면 외삽값은 2.00 ± 0.77 GPa (Table 2) 다. 해석은 §10 에 적었다.

**Fig. S4 — TiB2 외삽 맞춤** [판독 · 쪽 그림으로 봄 (크롭 아님)]
- 판독 오차: K ±0.02, σ ±0.3 GPa, 로그 x 축 ±20 %.

| 패널 | K_Ic 자료 | K 맞춤 묶음 (10⁶ nm²) | 인쇄 K∞ | σ_max 자료 | σ 맞춤 묶음 (10⁶ nm²) | 인쇄 σ∞ |
|---|---|---|---|---|---|---|
| (a) Nr.1 | ≈2×10²–8×10³ nm² 에 약 10 점 · 1.95 → 1.88 | ≈1.78–1.85 로 모임 | 1.81 ± 0.03 | ≈8 GPa (≈2.5×10² nm²) → ≈3.4 GPa (≈8×10³ nm²) | ≈0.5–3.3 GPa 로 퍼짐 | 2.00 ± 0.77 |
| (b) Nr.3 | ≈4×10²–1.5×10⁴ nm² · 2.37 → 2.28 | — | 2.24 ± 0.02 | ≈8.4 → ≈3.4 GPa | ≈1–3.5 GPa | 2.24 ± 0.62 (Table 2 는 ± 0.63 · §14 ⑪) |
| (c) Nr.6 | ≈6×10²–1.4×10⁴ nm² · 2.40 · 2.34 · 2.38 · 2.30 · 2.28 | — | 2.24 ± 0.02 | ≈7.8 (≈6×10² nm²) → ≈3.8 GPa (≈8×10³ nm²) | ≈0.5–3.7 GPa | 1.97 ± 0.60 |

- (c) 의 K 자료는 단조롭지 않다. ≈1,000 nm² 에서 다시 2.38 로 오른다.
- 자료점 최대 넓이는 ≈1–1.5×10⁴ nm² (L ≈ 100–120 nm) 다. Methods 의 "A = L² ≈ 250² nm²" (= 6.25×10⁴ nm²) 에는 TiB2 세 예에서 닿지 않는다 (§14 ⑬).

**원자 수** [카드 산술]
- 원자 밀도: TiB2 MLIP 격자 (a 3.030 · c 3.204 Å) 로 단위포 25.47 Å³ 에 3 원자 → 117.8 nm⁻³.
- 판 원자 수 = A × 0.5 nm × 117.8 nm⁻³:

| 넓이 | 원자 수 |
|---|---|
| 900 nm² | ≈5.3×10⁴ |
| 9,000 nm² | ≈5.3×10⁵ |
| 1.5×10⁴ nm² | ≈8.8×10⁵ |
| 250² nm² | ≈3.7×10⁶ |

- 본문의 "≈10⁶ atoms" 는 ~10⁴ nm² 판과 더 잘 맞는다.

**Fig. 5 인셋 (A = 900 nm²) 과 Table 2 외삽값 비교** [카드 산술]
- 가정: 인셋 K_I ("immediately after reaching K_Ic") − 0.02 ≈ K_Ic(900).
- 외삽값이 900 nm² 값보다 작아지는 경우 (7 개):

| 계 · 방위 | K_Ic(900) | 외삽 K∞ |
|---|---|---|
| TiB2 Nr.1 | 1.90 | 1.81 |
| TiB2 Nr.3 | 2.32 | 2.24 |
| ZrB2 Nr.3 | 1.76 | 1.74 |
| HfB2 Nr.3 | 2.14 | 2.01 |
| ZrB2 Nr.6 | 1.96 | 1.93 |
| HfB2 Nr.6 | 2.44 | 2.25 |
| TiB2 Nr.6 | 2.34 (Fig. 7 기준) | 2.24 |

- 외삽값이 900 nm² 값보다 커지는 경우 (2 개):

| 계 · 방위 | K_Ic(900) | 외삽 K∞ | 차 |
|---|---|---|---|
| ZrB2 Nr.1 | 1.88 | 2.03 | +0.15 |
| HfB2 Nr.1 | 2.50 | 2.75 | +0.25 |

- 커지는 두 경우는 K∞/K^G 가 크게 벗어난 칸과 겹친다 (§14 ⑳).

### 3e. 혼합 모드 Mode-I/Mode-II 〔K_at〕 (TiB2 · A ≈ 900 nm² · 외삽 없음)

**모드 비율 정의** [인쇄 p.2 Eq. 1a–c]
- K_mix = √(K_I² + K_II²) · K_I = K_mix·a/√(a²+b²) · K_II = K_mix·b/√(a²+b²) · a + b = 100 (Mode-I · Mode-II 백분율).
- 표준 모드 혼합각 ψ = arctan(K_II/K_I) = arctan(b/a) 로 바꾸면 [카드 산술]:

| Mode-I 비율 | ψ |
|---|---|
| 90 % | 6.3° |
| 70 % | 23.2° |
| 60 % | 33.7° |
| 50 % | 45° |
| 20 % | 76.0° |
| 10 % | 83.7° |

**임계값 요약**

| 방위 | 순 Mode-II K_IIc | 순 Mode-I K_Ic | 최소 K_c (Mode-I %) | 최대 K_c (Mode-I %) | 출처 |
|---|---|---|---|---|---|
| Nr.3 (1̄21̄0)[101̄0] | 1.92 | 2.32 | 1.84 (20 %) | 2.32 (100 %) | [인쇄 p.8] |
| Nr.6 (101̄0)[1̄21̄0] | 2.28 | 2.34 | 1.88 (60 %) | 2.38 (10 %) | [인쇄 p.9] |
| Nr.4 (1̄21̄0)[0001] | ≈1.72 | ≈1.94 | ≈1.30 (60 %) | ≈1.94 (100 %) | SI 글 "V-shape, with the lowest point occurring at 60% Mode-I + 40% Mode-II" [인쇄 SI p.5] · 값은 [카드 산술: Fig. S5c 그림 글자 − 0.02 · 쪽 그림으로 봄] |
| Nr.5 (101̄0)[0001] | — | — | — | — | K 값은 인쇄되지 않았다. 경로만 있다 (p.10 · Fig. S7a) |

**순 Mode-I 대비 최소 K_c** [카드 산술]

| 방위 | 계산 | 변화 |
|---|---|---|
| Nr.3 | (1.84 − 2.32)/2.32 | −20.7 % |
| Nr.6 | (1.88 − 2.34)/2.34 | −19.7 % |
| Nr.4 | (1.30 − 1.94)/1.94 | ≈ −33 % (쪽 그림 판독 기반) |

- Nr.6 의 최대 2.38 은 순 Mode-I 보다 +1.7 % 높다.
- "all four toughness values … cluster around 2 MPa·√m" (p.10) 의 네 값은 Nr.3 · Nr.6 의 순 I · 순 II (2.32 · 1.92 · 2.34 · 2.28) 이고, 범위는 1.92–2.34 다.

**파괴면 대 Mode-I 비율** [인쇄 본문 · Fig. 6d · 7d 그림 글자 (쪽 그림으로 봄)]

| 방위 | 0–10 % | 20–50 % | 60 % | 70–90 % | 100 % |
|---|---|---|---|---|---|
| Nr.3 | (0001) 기저면 (원래 균열면에 직교) | (0001) · 20 % 에서 (0001)[1̄21̄0] 부분 미끄럼 | (0001) 로 시작 → (1̄21̄0) 로 돌아감 · 본문 p.8–9 는 "(0001)[1̄21̄0] slip followed by void nucleation" | (1̄21̄2) — 피라미드 미끄럼으로 시작해 비스듬한 파괴로 | (1̄21̄0) 원래 면 |
| Nr.6 | (0001) 직접 열림 (미끄럼 없음) | 기저면 미끄럼 뒤 (0001) 열림 | (1̄101) | (1̄101) | (101̄0) 원래 면 |
| Nr.5 | (1̄101) (본문) / (1̄100) (Fig. S7a) · §14 ⑨ | 같음 | 같음 | 70–80 %: (112̄0) · 90 %: (101̄0) | (101̄0) |
| Nr.4 | (2̄110) (Fig. S6b · 10–50 %) | 같음 | (1̄100) (60–80 %) | 90 %: (1̄100) + (1̄21̄0) | (1̄21̄0) [추정 · S6b 에 100 % 칸 없음] |

### 3f. 실험 〔실측〕 (TiB2.04 박막 · Fig. 8)

- 막: TiB2.04 · 두께 ≈2 μm · [0001] 성장 (Fig. 8a HRTEM) [인쇄 p.3 · p.10].
- 압입: 큐브코너 17 번 · 최대 하중 F_m 50–450 mN · 힘 제어 하중-제하 [인쇄 p.3].
- 균열 경로: 압입 자리에서 프리즘면을 따라 시작해 "an inclined plane at approximately 40°" 로 꺾였다 [인쇄 p.10]. 그림 안 각도 글자는 41° 다 [인쇄 · Fig. 8b 그림 글자 · 쪽 그림으로 봄].
- GPA 전단 변형 E_xy: 국소 최대 "approximately 5%" [인쇄 p.10] · 그림 글자 "local max ≈ 5%" · 색막대 −0.1–0.1 [쪽 그림으로 봄].
- 같은 시료의 미세캔틸레버 굽힘 K_Ic = 3.08 MPa·√m [인쇄 p.10 · 출처 [45]].

부류를 건너는 산술 (참고용 · 각 값의 부류는 위에 따로 적었다) [카드 산술]:
- 3.08 ÷ TiB2 Nr.3 · Nr.6 의 〔K_at〕 K∞ 2.24 = 1.375
- 3.08 ÷ 〔K_G〕 Nr.3 2.37 = 1.30
- 3.08 ÷ 〔K_G〕 Nr.6 2.16 = 1.43
- 본문의 "approximately 40% higher" 와 대체로 맞는다. 어느 방위와 비교했는지는 [미확인] 이다.

### 3g. 문헌에서 가져온 값 (소환값 — 이 논문이 잰 것 아님)

**〔실측〕 벌크 문헌 인성 범위** [인쇄 p.7 · p.11]
- TiB2: 1.8–6.8 MPa·√m [81–83]
- ZrB2: 2.2–5.0 MPa·√m [40,41,84]
- HfB2: 2.8–7.2 MPa·√m [85,86]
- 원문 설명: "This variability arises from differences in sample preparation, microstructural characteristics (e.g., porosity, grain boundary density and grain sizes, and residual stresses), and the specific mechanical testing methods used." (p.7)

**〔실측〕 TiN 미세캔틸레버 인성 폭**: 1–3.5 MPa·√m (Sangiovanni et al. [58] 의 Figure 7 · SI p.7). LEFM 반경험식의 계통 불확도는 "10–20%" (SI p.7 · Buchinger et al.).

**원자 단위 · 계산 (TiN 계열 · Ref. [57] · [58])**
- Ti1−xAlxN (고 Al) 에서 K∞/K^G 가 3 에 가깝다 (균열 끝 소성) [인쇄 p.6].
- TiN(001) 에서는 K∞ ≈ K^G 이고 소성이 없다 [인쇄 p.6].
- TiN 에서 노치 폭이 넓어지면 인성이 날카로운 균열보다 ~20 % 높아진 뒤 포화한다 [인쇄 p.10–11 · SI p.7].

**Table 1 의 문헌 DFT 행** [인쇄 p.4]

TiB2

| 출처 | a | c | C11 | C33 | C44 | C12 | C13 | E | B | G | γ(0001) | γ(101̄0) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [61] | 3.029 | 3.219 | 656 | 461 | 259 | 65 | 98 | 582ᵃ | 253ᵃ | 261ᵃ | — | — |
| [62] | — | — | 660 | 464 | 255 | 60 | 96 | 583ᵃ | 250 | 258 | 4.20ᵇ | 4.78ᵇ |
| [63] | 3.029 | 3.219 | — | — | — | — | — | — | — | — | 4.21 | 4.19 |
| [64] | 3.029 | 3.220 | — | — | — | — | — | — | — | — | 3.78ᵇ | 4.31 |

ZrB2

| 출처 | a | c | C11 | C33 | C44 | C12 | C13 | E | B | G | γ(0001) | γ(101̄0) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [61] | 3.168 | 3.536 | 555 | 436 | 254 | 62 | 119 | 524 | 238 | 231 | — | — |
| [62] | — | — | 539 | 420 | 238 | 60 | 116 | 502ᵃ | 231 | 218 | 3.85ᵇ | 4.45ᵇ |
| [65] | 3.168 | 3.536 | — | — | — | — | — | — | — | — | 3.91 | 4.33 |

HfB2

| 출처 | a | c | C11 | C33 | C44 | C12 | C13 | E | B | G | γ(0001) | γ(101̄0) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [61] | 3.165 | 3.512 | 584 | 457 | 257 | 98 | 135 | 544 | 253 | 238 | — | — |
| [62] | — | — | 588 | 448 | 248 | 89 | 138 | 533ᵃ | 260 | 227 | 3.80ᵇ | 4.35ᵇ |
| [66] | 3.163 | 3.515 | 602 | 452 | 258 | 78 | 137 | 550 | 260 | 239 | — | — |

- 각주: ᵃ = "Calculated based on the reference data", ᵇ = "Value extracted from a figure".
- 문헌 행에는 (1̄21̄0) γ 가 없다.

**결정학 · 표면 (문헌)**
- 이붕화물 박막의 화학양론 범위는 TMB1.53–2.72 다 [43,44] (p.2).
- 피라미드면 (1̄101) TM-B 종단의 γ 가 (101̄0) 보다 낮다는 근거는 0 K ab initio [79,80] 이다 (p.6). 이 논문은 피라미드면 γ 를 계산하지 않았다.

---

## 4. 재료 & 방법 — 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. DFT / AIMD (§2.1 · p.2)

- **코드 · 기본 설정**: VASP [46] · PAW [47] · PBEsol [48] · 평면파 컷오프 300 eV · Γ 점 표집.
  - PAW 원자가 구성 · 전자 smearing · 에너지 수렴 기준 · AIMD 시간 간격은 [미확인].
- **구조**: α 다형 · AlB2 형 (P6/mmm) [49,50]. 육방 단위포를 직교화했다: "x ∥ [101̄0], y ∥ [1̄21̄0], z ∥ [0001]".
- **AIMD 셀**: 720 원자 (240 TM + 480 B) · ≈ (1.5 × 1.6 × 2.6) nm³.
- **평형 (300 K · 1200 K)**:
  - (i) 10 ps NpT — Parrinello–Rahman barostat [51] + Langevin thermostat
  - (ii) 2–4 ps NVT — Nosé–Hoover · (i) 의 시간 평균 격자상수를 고정
- **300 K C_ij** (Ref. [52] 방식): 응력-변형 자료를 다항식으로 맞춘다.
  - 인장 [0001] · [101̄0] · [1̄21̄0] → C11 · C12 · C13 · C33
  - 전단 (0001)[1̄21̄0] · (101̄0)[1̄21̄0] · (101̄0)[0001] → C44
  - 응력은 마지막 0.5 ps 평균이다. 변형은 0 → 4 % 를 2 % 간격으로 주고, 0–2 % · 2–4 % · 0–4 % 구간 맞춤을 평균한다.
  - 300 K 응력 표준편차는 0.02–0.06 GPa 이고, 이에 따라 C_ij 가 ≈1–3 GPa 흔들린다.
- **0 K C_ij**: 응력-변형법 · AIMD 와 같은 에너지 수렴 기준 · 변형 ≤ 1 %.
  - 셀 크기와 이온 이완 (relaxed-ion) 여부는 [미확인].
  - 원문: "The methodology is consistent with our previous work [28] on α-TiB2."
- **표면 에너지 (0 K)**: 60 원자 TMB2 slab · 3×3×1 k · 300 eV · 진공 12 Å.
  - 비화학양론 slab (B-B · TM-TM 종단) 의 화학 퍼텐셜 처리는 [미확인].
- **phonon (DFT)**: phonopy · 유한 변위 0.01 Å · 2×1×2 초격자 ('32 atoms' · §14 ⑩) · 완전 이완 구조 (SI p.2 Fig. S1 캡션).

### 4b. MLIP (MTP) 학습 · 검증 (§2.2 · §3.1 · SI)

- **코드**: LAMMPS [53] + mlip-2 [27] (MTP).
- **active learning**: 외삽 등급 MV [54] 를 쓴다. "up to 20 structures, MV>MV_thr = 2" 를 반복마다 더한다. "until accurate extrapolation (MV< 2 …) was reached on all configurations in the learning set" (p.2).
- **검증 (MD)**: AIMD 와 같은 설정으로 일축 변형 MD 와 C_ij 를 계산했다 (Fig. S3).
- **검증 (0 K)**: 0 K C_ij 는 MLIP-MS 로, 표면 에너지는 MLIP-MS (진공 12 Å) 로 검증했다 (Table 1 · Table S2).
- **검증 (기타)**: phonon DOS (phonoLAMMPS · Fig. S1). MD 중 MV 감시 — "it is the most direct mean of validation over length scales not feasible for ab initio calculations" (p.2).
- **학습 집합 구성**:
  - "trained on AIMD data of supercells subjected to uniaxial tension up to cleavage and to shear strain up to activation of lattice slip [29] at finite temperatures, together with configurations under extreme loading conditions" (p.3)
  - "note that various defective environments (e.g., locally B-rich or including stacking faults) were present in the training set." (p.11)
  - (0001) 표면 배치는 유한 온도 파괴 모사에서 나왔고, 주로 TM-B 종단이다 (SI p.5).
  - 최종 배치 수는 TiB2 221 · ZrB2 436 · HfB2 303 이다 (Table S1). 배치당 원자 수와 온도별 비중은 [미확인].
- **ZrB2 · HfB2 MLIP**: TiB2 [28,29] 와 같은 규약을 따랐으므로 "we do not repeat all validation steps here" (p.3). 이 논문에서 새로 보인 검증은 Table 1 · Table S1 · Table S2 · Fig. S1 · Fig. S3 (탄성 구간만) 이다.
- **[미확인]**:
  - MTP level · 컷오프 · 손실 가중치
  - 학습/검증 분할. 원문은 "Training and validation errors" 를 한 표 (Table S1 은 'Fitting errors') 에 묶었고, 독립 시험 집합이 있었는지 알 수 없다.
  - 균열판 모사 중 MV 의 최대값. "monitoring MV values during MD simulations" 라고만 쓰고 숫자는 내놓지 않았다.

### 4c. K 제어 균열판 분자 정역학 (§2.2 · §3.2 · SI p.7)

- **코드**: LAMMPS + mlip-2 · 분자 정역학 (MS) · 0 K. "The mechanical properties of diborides are calculated via K-controlled loading (molecular statics at 0 K)" (p.5).
- **판 모양**
  - 정사각판 · 넓이 A = L².
  - 균열 전선 방향으로 주기 경계 · 두께 "approximately 0.5 nm" (p.2).
  - 균열면 위아래 원자층 수가 같다.
- **6 방위** (crack plane)[crack front]

| 번호 | 면 · 전선 | 균열 진행 방향 |
|---|---|---|
| Nr.1 | (0001)[101̄0] | [1̄21̄0] |
| Nr.2 | (0001)[1̄21̄0] | [101̄0] |
| Nr.3 | (1̄21̄0)[101̄0] | [0001] |
| Nr.4 | (1̄21̄0)[0001] | [101̄0] |
| Nr.5 | (101̄0)[0001] | [1̄21̄0] |
| Nr.6 | (101̄0)[1̄21̄0] | [0001] |

  - 진행 방향은 [카드 산술] 이다: 진행 방향 = 균열면 안에서 전선에 직교하는 방향.
  - Nr.3 · Nr.6 만 균열이 [0001] (박막 성장 방향) 으로 나아간다. 저자가 이 둘을 실험 대조용으로 고른 근거와 맞는다 (p.5).
- **균열**
  - 원자 날카로운 균열 — "deleting half monolayer" (p.2). SI Fig. S8 의 표기 'one atomic layer removed' 와 다르다 (§14 ⑧).
  - 균열면 건너 상호작용은 ≈1 nm 범위에서 차단했다.
  - 초기 균열 길이와 판에서의 균열 끝 위치는 [미확인]. 원문은 "frame region centered at the crack tip" 이라고만 쓴다.
- **하중**
  - frame 영역 원자를 이방 LEFM 해로 옮긴다: Δu(r,θ) = F(r,θ; C_ij) ΔK_I. F 는 Andric & Curtin 의 Eq. (19) 핵이다 (SI p.7).
  - 원문: "there is no single, material-independent maximum displacement for ΔK_I = 0.02 MPa√m" (SI p.7).
  - frame 폭은 [미확인].
- **증분 · 이완**
  - ΔK = 0.02 MPa·√m.
  - 이 증분의 수렴 시험은 이붕화물이 아니라 TiNx 에서 한 것이다 ("for similar hard and brittle TiNx ceramics (see Ref. 9)" · SI p.7). 이붕화물 자체의 증분 수렴 시험은 원문에 없다.
  - 증분마다 frame 밖 원자를 CG 로 이완한다. 허용치는 상대 에너지 10⁻¹⁴ · 힘 10⁻¹⁴ eV/Å (p.2). 실제로 도달했는지 (반복 상한으로 멈췄는지) 는 [미확인].
- **개시 판정**
  - 균열 끝 첫 결합의 파단으로 판정한다. 결합 길이가 갑자기 크게 늘고 K–σ 곡선이 떨어진다 ("generally within ±0.06 MPa" · 단위 §14 ㉒).
  - 문턱은 결합 종류마다 다르며 "typically approximately twice the original bond length" (SI p.7).
- **σ_max**: 같은 K_I 에서 'tensile stress versus stress-intensity curve' 의 값 (p.5). 어느 부피의 어느 성분인지는 [미확인].
- **크기 계열 · 외삽**
  - 크기마다 따로 모사한다. TiB2 세 예는 ≈2×10² – 1.5×10⁴ nm² [판독 Fig. S4 · 쪽 그림].
  - 맞춤 함수는 "a linear combination of inverse polynomials of order N, where 2≤N≤5" (SI p.4).
  - Fig. S4 에는 맞춤 곡선이 수십 가닥 겹쳐 그려져 있다. 그래서 '표준편차' 는 맞춤 묶음의 퍼짐일 가능성이 크다 [추정 · 원문은 정의하지 않음].
- **Griffith**: K^G_Ic = [2 E^unrel_surf Λ̄⁻¹₂₂]^½ (Eq. 2 · Ting [59]). 입력은 MLIP-MS 의 unrelaxed γ 와 탄성 텐서다 (Table 2 캡션).

### 4d. 혼합 모드 (§3.3 · SI)

- **대상**: TiB2 · Nr.3 · Nr.6 (본문) · Nr.4 · Nr.5 (SI).
- **크기**: A ≈ 900 nm² (L ≈ 30 nm) 한 크기. 외삽하지 않았다 (p.7).
- **비율**: Mode-I 비율 0–100 % 를 10 % 간격으로 준다. Eq. 1a–c 로 K_I · K_II 로 나누고, K_mix 를 0.02 씩 올린다 (p.8).
- **추가 출력**
  - 선형 탄성 해에서 벗어난 원자 변위 지도 (Ref. [56] 방식). 본문 Fig. 6 · 7 캡션은 K_mix ≈ 0.6–0.8 K_c 에서, Fig. S5 캡션은 'K_c·0.5 < K < K_c·0.8' 에서 그렸다고 쓴다.
  - K_c + 0.02 에서의 체적 변형 지도.

### 4e. 결함 없는 결정의 인장 (MLIP-MD · Fig. 1 · Fig. S3)

- **셀 · 온도**: "small (∼10³ atoms), initially defect-free, single-crystal diboride supercells subjected to tensile strain at room temperature" (p.3) · 300 K.
- **하중 방향**: [0001] · [101̄0] · [1̄21̄0] 일축 인장. Fig. S3 는 2 % 간격의 계단식 인장이다 ("2% tensile strain increment" · SI p.2).
- **[미확인]**: Fig. 1 의 변형 속도 · 계단 유지 시간 · 앙상블 · 측면 응력 조건 (일축 응력인지 변형인지).

### 4f. 실험 (§2.3 · §4)

- **막**: TiB2.04 · "near 1:2 stoichiometry" · 두께 ≈2 μm.
  - 장비: in-house DC balanced magnetron sputtering.
  - 표적: 6 inch · 분말야금 TiB2/C (99/1 wt%) · 순도 > 99.6 %.
  - 증착 조건 (기판 · 온도 · 압력 · 바이어스) 은 Ref. [45] 로 넘긴다 [미확인].
- **결정 방위**: "The as-deposited samples exhibit [0001] orientation (Fig. 8a)" (p.10).
- **압입**
  - 장비: CSIRO UMIS · 큐브코너 다이아몬드 팁.
  - 17 번 · 최대 하중 50–450 mN · 힘 제어 하중-제하.
  - 어느 하중의 자국에서 박편을 떴는지는 [미확인].
- **FIB 박편**
  - 장비: Thermo Scientific Scios 2 DualBeam FIB-SEM. 반경 균열 끝에서 떴다.
  - 보호층: W 8 μm (인쇄 그대로).
  - 두께: 2 μm → 약 100 nm → 2 kV · 27 pA 정리 → Ar 0.5 kV (Gatan PIPS II) → < 75 nm.
  - 바로 다음 문단은 "The cross-sectional TEM specimens were prepared using an FEI Quanta 200 3D DBFIB" 라고 다른 장비를 쓴다. 어느 시편을 어느 장비로 만들었는지 불명이다 (§14 ㉓).
- **TEM**
  - 장비: JEOL 2100F · 200 kV · 상 쪽 Cs 보정 · 분해능 1.2 Å.
  - 촬영 조건: Cs ≈ 0 · Scherzer 근처의 약한 과초점.
  - 카메라: CCD Orius · 2048 × 1336 px.
- **GPA**
  - 파워 스펙트럼에서 같은 직선에 놓이지 않는 Bragg 벡터 두 개를 골라 변위장을 얻는다.
  - 기준 (무변형) 영역 · 마스크 크기 · 정(+) 방향 규약은 [미확인].
- **미세캔틸레버 K_Ic 3.08 MPa·√m**: 같은 시료를 [45] 에서 잰 값이다. 노치 폭은 "on the order of tens of nanometers" (p.10). 시편 치수와 식은 이 논문에 없다 [미확인].

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 MLIP 검증 (Table 1 · Table S1 · Table S2 · Fig. S1 · Fig. S3 · p.3 · SI p.1–2 · SI p.4)

**학습 오차 · 격자 · C_ij · 표면 에너지**: 수치와 산술은 §3a 에 있다.
- 핵심 판단: 대각 성분 · 다결정 계수 · 격자는 원문 문턱 (10 % · 0.7 %) 안에 든다. 비대각 성분과 표면 에너지는 문턱을 넘는 칸이 있다. 특히 γ 는 본문 주장 6.5 % 에 대해 최대 10.1 % 다.
- 저자는 비대각 성분의 큰 오차를 학습 목표 (파단 근처 배치) 의 대가로 설명한다: "Such stringent requirements are met at the cost of reduced accuracy for C_i≠j." (p.3)

**Fig. S1 — phonon DOS** [판독 · 쪽 그림으로 봄 (크롭 아님)]
- 축: x 는 0–30 THz (눈금 0 · 10 · 20 · 30), y 는 a.u. (TiB2 · ZrB2 눈금 0 · 2, HfB2 눈금 0.0 · 2.5).
- 판독 오차: 주파수 ±0.5 THz · DOS ±0.2.

| 계 | 낮은 봉우리 | 틈 | 가운데 띠 | 높은 봉우리 | 상한 |
|---|---|---|---|---|---|
| TiB2 | ≈10 THz (DOS ≈2.0 · 둘 다) | ≈12.5–15 THz 에서 DOS ≈0 | 주 봉우리 ≈16.5 THz (MLIP ≈3.5 · DFT ≈3.2) | ≈23 THz (≈2.0) | ≈24.5–25 THz |
| ZrB2 | ≈7 THz 의 날카로운 봉우리 (MLIP ≈3.2 · DFT ≈3.0) | ≈8–13 THz 에서 DOS 0 | ≈13–19 THz 에 봉우리 ≈15.5 · 16.5 THz (≈2.1) | ≈22 THz (≈2.2) | ≈23 THz |
| HfB2 | ≈5.5 THz (MLIP ≈4.3 · DFT ≈3.6) | ≈6.5–12.5 THz | 봉우리 ≈15.5–16.5 THz (≈2.0) | ≈22.5 THz (≈2.2) | DFT ≈24 THz · MLIP ≈23.3 THz |

- **관찰**
  - 낮은 봉우리 (TM 무게가 지배하는 쪽) 는 Ti → Zr → Hf 순으로 낮아진다.
  - MLIP 와 DFT 는 봉우리 위치가 ±0.5 THz 안에서 겹친다.
  - 차이는 봉우리 높이 (HfB2 최대 ≈+0.7) 와 HfB2 고주파 상한 (≈−0.7 THz) 이다.
- **저자 해석**: "only minor discrepancies likely due to differences in smoothing algorithms and numerical accuracy" (SI p.2). 평활화 조건은 [미확인].
- **원문 주장**: "our MLIPs were employed to confirm dynamical stability of the investigated diborides" (p.3). 그림에서 음의 (허수) 주파수 쪽 DOS 는 보이지 않는다 [판독 · x < 0 구간 평탄].

**Fig. S3 — 300 K 계단 인장 (AIMD 파란 점선 · ML-MD 빨간 실선)** [판독 · 쪽 그림으로 봄 (크롭 아님)]
- 판독 오차: 응력 ±2 GPa · 변형 ±0.005.

| 계 · 방향 | 판독 |
|---|---|
| TiB2 [0001] (a-1) | 두 곡선이 겹친다. 최대 ≈52 GPa (변형 0.20). 0.22 에서 무너져 ML ≈12 GPa · AIMD ≈8 GPa 가 된다. |
| TiB2 [1̄21̄0] (a-2) | ML 은 0.16 에서 최대 ≈61 GPa, 0.18 에서 무너진다 (≈17 GPa). AIMD 는 0.18 에서 ≈65 GPa 까지 가고 0.20 에서 무너진다 (≈6 GPa). |
| TiB2 [101̄0] (a-3) | 최대 ≈55 GPa (≈0.16), 다음 계단에서 ≈13 GPa. 이 패널의 x 눈금은 0.0 · 0.1 둘뿐이라 변형 판독이 거칠다 (±0.01). |
| ZrB2 (변형 0.06) | [0001] ≈21 · [1̄21̄0] ≈26 · [101̄0] ≈25 GPa |
| HfB2 (변형 0.06) | [0001] ≈22–23 · [1̄21̄0] ≈30 · [101̄0] ≈30 GPa |

- TiB2 [1̄21̄0] 에서 ML 이 한 계단 먼저 무너지는 점은 원문도 인정한다: "exhibits one fewer deformation step compared to AIMD calculations. This discrepancy arises from the 2% tensile strain increment and fluctuations in the dynamic environment." (SI p.2)
  - 반복 실행으로 수렴한다는 말은 기대 ("are expected to converge") 일 뿐, 실행하지 않았다.
- ZrB2 · HfB2 는 변형 0.06 까지만 AIMD 와 비교했다 (SI Fig. S3 캡션). **두 계의 파단 거동은 AIMD 로 직접 검증되지 않았다.**

### 5.2 결함 없는 결정의 인장 강도와 벽개면 (Fig. 1 · p.3–5)

**수치**: §3b. Fig. 1a 는 크롭으로 봤고, 계별 순서와 [0001] 최대 변형 주장은 판독으로 확인했다.

**Fig. 1b — 벽개면** [크롭으로 봄]
- [0001] 인장 → (0001) 벽개 (청록).
- [1̄21̄0] 인장 → (1̄21̄0) 과 기울어진 (1̄21̄1) (주황 띠 둘).
- [101̄0] 인장 → (101̄0) 과 기울어진 (101̄1) (빨강 띠 둘).
- 캡션: "teal = (0001), orange = (1̄21̄0) and (1̄21̄1), red = (101̄0) and (101̄1)".

**관찰 · 해석 · 저자 단서**
- 저자 관찰: "in some cases the fracture planes are not orthogonal to the loading axis, but instead align with first-order pyramidal planes such as (101̄1)" (p.4).
- 우리 관찰: 그림에는 1차 피라미드 (101̄1) 말고 {112̄1} 계열 (1̄21̄1) 도 나온다. 본문은 '1차 피라미드' 만 언급한다 [크롭 판독].
- 저자 해석 (가설 · 검증 없음): "could be explained by energetic arguments (differences in surface energies) or shear stress accumulation during tension" (p.4). 이 논문은 피라미드면 γ 를 계산하지 않았다.
- 저자 단서: "The small size of the simulation cells and the absence of native extended defects—common in sputter-deposited diborides—limit the reliability of the predicted crack paths." (p.5)
- 참조 오류: 본문 p.4 는 강도 순서를 "(Fig. 1b)" 로, p.7 은 결함 없는 셀의 비스듬한 파괴를 "(Fig. 1c)" 로 가리킨다. 강도는 Fig. 1a 에 있고, Fig. 1c 는 없다 (§14 ③).

### 5.3 균열판 방위 (Fig. 2 · p.5)

[크롭으로 봄]
- 세 면을 색으로 가른다: (0001) 청록 · (1̄21̄0) 주황 · (101̄0) 빨강.
- 면마다 균열 전선 둘을 그렸다 (Nr.1–6). 왼쪽은 결정 구조 위의 균열면 사다리꼴, 오른쪽은 균열 쐐기 그림이다.
- 겹화살표는 Mode-I 열림 방향, 판 아래 · 옆 화살표는 결정 방향 색 (Fig. 1 과 같은 색 규약) 이다.

실험 대조용 방위 선택:
- 원문: "the (1̄21̄0)[101̄0] and (101̄0)[1̄21̄0] orientations (Nr.3 and Nr.6), in which fracture initiates perpendicular to (0001) basal plane, are particularly relevant for comparison with experiments" (p.5).
- [카드 산술 · 기하] 두 방위만 균열이 [0001] 로 나아간다 (§4c 표).

### 5.4 Mode-I 개시 — 끊기는 결합과 체적 변형 (Fig. 3 · p.5)

[크롭으로 봄]
- 6 방위마다 네 칸이 있다: K_I = 0 · K_I ≤ K_Ic · K_I > K_Ic · K_I ≫ K_Ic.
- 색막대는 압축 (파랑) – 인장 (빨강) 이다. **숫자 눈금이 없어 정량 판독은 할 수 없다.**
- 가운데에는 면마다 결합 구조 그림이 있다: (0001) 은 TM–B 결합 청록, (1̄21̄0) 은 B–B 주황, (101̄0) 은 B–B 빨강.
- 모든 칸에서 균열 끝 주변은 인장 (분홍–빨강) 이다. 압축 (파랑) 영역은 크롭 해상도에서 보이지 않는다.

**원문**: "On the (0001) plane (Fig. 3a,b), cracks initiate via rupture of TM–B bonds, while on the (1̄21̄0) and (101̄0) planes (Fig. 3c-f), fracture begins with B–B bond breaking. Most commonly, fracture initiation is marked by the breaking of a single bond, although multiple bond ruptures are observed in some cases, as in model Nr.3." (p.5)

**우리 관찰** [크롭]
- Nr.3 의 K_I ≤ K_Ic 칸에서 이미 균열 끝 위아래로 빨간 결합 여러 개가 보인다. 본문의 '다중 파단' 과 맞는다.
- Nr.6 의 K_I ≫ K_Ic 칸에서는 균열이 오른쪽 아래로 비스듬히 내려간다. Nr.2 의 K_I ≫ K_Ic 칸에서도 경로가 위로 휘어 보인다.
- Fig. 3 캡션은 어느 계인지 밝히지 않는다 [미확인]. Fig. 5c-1 의 TiB2 Nr.6 은 곧게 가므로, Fig. 3f 는 ZrB2 나 HfB2 일 수 있다 [추정].

**crack trapping (저자)**: "crack advance is delayed by crack trapping—a phenomenon arising from the discreteness of atomic bonding" (p.5). 어느 방위에서 얼마나 늦었는지는 숫자로 나오지 않는다 [미확인].

### 5.5 거시 외삽 K∞ · σ∞ (Fig. 4 · Table 2 · Fig. S4 · p.6)

**수치**: §3c · §3d.

**Fig. 4a · 4b 방사형 그림** [크롭으로 봄 · 판독]
- 눈금: (a) 0.5–2.5 MPa·√m · (b) 0.5–2.0 GPa (Nr.4 축을 따라 인쇄).
- 계열마다 Table 2 와 대조했다. 판독 오차 ±0.1.
  - (a) Nr.1: HfB2 꼭짓점이 2.5 고리 밖 (≈2.75), ZrB2 ≈2.0, TiB2 ≈1.8.
  - (a) Nr.3: TiB2 ≈2.2 > HfB2 ≈2.0 > ZrB2 ≈1.75.
  - (b) Nr.4: TiB2 ≈2.2 가 가장 바깥, ZrB2 ≈1.75, HfB2 ≈1.6.
- **그림과 Table 2 사이에 어긋남은 찾지 못했다.**

**Fig. 4c** [크롭 · 그림 글자 인쇄]
- TiB2 Nr.1 의 세 크기에서 균열 끝 구조가 같은 모양이다. 위 판의 TM–B 줄이 들리고 균열면을 따라 열린다.
- 원문: "the underlying fracture mechanisms remain qualitatively unchanged for a given crack geometry across all materials (Fig. 4c)" (p.6). 그러나 그림은 TiB2 Nr.1 하나만 보여준다 (캡션: "case of TiB2 with crack geometry Nr.1"). 'across all materials' 를 보인 그림은 없다 (§10).

**Fig. S4 — 외삽 맞춤**: 판독은 §3d. 맞춤 곡선 묶음은 K 에서는 좁게 모이고 (Nr.1 10⁶ nm² 에서 ≈1.78–1.85), σ 에서는 0.5–3.7 GPa 로 넓게 퍼진다. Table 2 의 σ 표준편차가 큰 까닭이 그림에서 그대로 보인다.

**저자 서술과 Table 2 대조** [카드 산술]
- "HfB2 generally exhibits the highest K∞, near 2.8 MPa·√m, except in geometry Nr.3" (p.6) — HfB2 가 2.7–2.9 인 방위는 Nr.1 · 2 · 5 세 개뿐이다. Nr.4 · Nr.6 은 2.25 다. Nr.6 에서는 TiB2 2.24 와 사실상 같다 (±0.02).
- "ZrB2 typically shows the lowest values (1.8 MPa·√m), except in Nr.1, where it marginally exceeds TiB2" — 차이는 2.03 대 1.81 로 +12 % 라서 'marginally' 가 아니다 (§14 ⑯).
- "Maximum strengths σ∞ are comparable across materials (2.0 GPa), with the exception of geometry Nr.4, where TiB2 sustains higher stress" — Nr.4 는 TiB2 2.22 · ZrB2 1.75 · HfB2 1.61 이다. 다만 세 값 모두 ±0.29–0.67 이라 차이가 표준편차 안이다.

### 5.6 Griffith 대조 (Table 2 · p.6 · SI p.4)

**비 K∞/K^G**: §3c 의 표 (0.80–1.43 · 평균 1.02).

**저자 해석**
- "the near one-to-one correspondence observed here for TMB2 (Table 2) reflects their intrinsically brittle nature, consistent with other brittle ceramics such as TiN(001)" (p.6).
- SI 는 1 을 넘거나 밑도는 이유로 (i) 균열 끝 전자구조 민감성과 (ii) 탄성 이방성 · 비특이 T-응력을 든다 (SI p.4). T > 0 이면 균열 성장을 늦추고 T < 0 이면 앞당긴다 [인쇄 SI p.4 · Rice 인용]. 방위별 T-응력 값은 없다 [미확인].

**우리 점검 — 등방 근사** [카드 산술 · 이 논문의 방법이 아님]
- 식: K ≈ √(2γE') · E' = E/(1−ν²).
- 입력 (TiB2 MLIP-MS): E 584 · B 263 · G 259 GPa → ν = (3B−2G)/(2(3B+G)) = 0.129 → E' = 593.9 GPa.
- 결과: γ^unrel (0001) 4.02 → 2.19 · (101̄0) 4.36 → 2.28 · (1̄21̄0) 3.88 → 2.15 MPa·√m.
- Table 2 의 K^G 와 비교:
  - (0001): Nr.1 2.02 · Nr.2 2.20
  - (101̄0): Nr.5 2.24 · Nr.6 2.16
  - (1̄21̄0): Nr.3 2.37 · Nr.4 2.29
- 등방 근사와 ±10 % 안에서 맞는다. 이방성 보정의 크기도 그럴듯하다.

**원문 내부 불일치 (§14 ②)**
- 같은 (0001) 면에서 전선만 다른 Nr.1 · Nr.2 의 K^G 가 다르다: TiB2 2.02 대 2.20 · ZrB2 1.86 대 1.98 · HfB2 1.93 대 2.05.
- 원문 스스로 "the elastic response of hexagonal lattices is isotropic within the basal plane" (p.4) 라고 쓴다. 육방정은 c 축 둘레로 탄성 등방이고 γ 입력도 같으므로 (Table 2 · (0001) 하나), Eq. 2 의 연속체 K^G 는 같아야 한다.
- 비 K^G(Nr.2)/K^G(Nr.1) 은 1.089 · 1.065 · 1.062 [카드 산술]. 이를 Λ̄⁻¹₂₂ 차로 바꾸면 13–19 % 다.
- 원인은 [미확인] — 방향마다 다른 γ 를 썼거나, MLIP 탄성 텐서의 육방 대칭이 깨졌을 수 있다 [추정].

### 5.7 개시 뒤 균열 경로 (Fig. 5 · p.6–7)

[크롭으로 봄]
- A = 900 nm² (L = 30 nm) 판이다.
- 인셋은 K_Ic 직후, 바탕 그림은 K_I ≳ K_Ic + 0.5 MPa·√m 이다 (캡션).
- 그림 글자 [인쇄 · 그림 글자]:

| 방위 | TiB2 (인셋 → 바탕) | ZrB2 | HfB2 |
|---|---|---|---|
| (a) Nr.1 (0001)[101̄0] | 1.92 → 2.50 | 1.90 → 2.48 | 2.52 → 3.10 |
| (b) Nr.3 (1̄21̄0)[101̄0] | 2.34 → 2.92 | 1.78 → 2.32 | 2.16 → 2.68 |
| (c) Nr.6 (101̄0)[1̄21̄0] | 1.92 → 2.94 | 1.98 → 2.56 | 2.46 → 2.98 |

- c-3 은 상자 배치가 다르다. 2.98 은 바탕 그림 오른쪽 위에, 2.46 은 아래쪽 인셋 상자에 붙어 있다. 캡션 규칙 (인셋 = K_Ic 직후 · 바탕 = +0.5 이상) 에 맞추면 인셋 2.46 · 바탕 2.98 로 읽힌다.
- 증분 [카드 산술]: 바탕 − 인셋 = +0.52 – +0.58 이다. c-1 만 +1.02 다.
- **경로**
  - (a) · (b): 세 계 모두 원래 면을 따라 곧게 간다.
  - (c-1) TiB2: 곧게 가되 균열 끝 근처에 작은 톱니가 보인다.
  - (c-2) ZrB2: 오른쪽 아래로 꺾인다.
  - (c-3) HfB2: 오른쪽 위로 꺾인다.
  - 꺾인 각도 [판독 · 크롭 화소 기울기] 는 c-2 ≈27–32°, c-3 ≈30–35° 이고 오차 ±10° 다 (판 크기에 비해 꺾인 구간이 짧다).
- **저자 해석**
  - (0001) · (1̄21̄0) 이 곧게 가는 까닭: "there is no strong energetic driving force to redirect the crack away from its initial orientation" (p.6).
  - ZrB2 · HfB2 (101̄0) 이 꺾이는 까닭: "The deflection mechanism is likely due to energetic reasons." 근거는 0 K ab initio 문헌 [79,80] 의 피라미드면 γ 가 (101̄0) 보다 낮다는 것이다.
  - TiB2 가 꺾이지 않는 까닭: "possibly due to competing crystallographic or mechanical constraints" (p.7) — 검증 없는 가설이다.
- **기하 점검** [카드 산술]
  - 전선 [1̄21̄0] 을 품는 1차 피라미드면은 (101̄1) 계열이다. 점검식: (101̄1)·[1̄21̄0] = −1 + 0 + 1 + 0 = 0.
  - 이 면과 (101̄0) 사이 각은 90° − arctan((2/√3)(c/a)) 다. TiB2 DFT c/a = 1.0615 이면 39.2°, MLIP c/a 1.0574 이면 39.3° 다.
  - ZrB2 (c/a 3.531/3.167 = 1.115) 와 HfB2 (3.473/3.127 = 1.111) 는 MLIP 격자로 37.8° · 37.9° 다.
  - 크롭 판독 (≈27–35° ±10°) 은 이와 오차 안에서 맞는다.
  - 본문 · 그림은 이 면을 '(1̄101)' 로 표기한다. 글 층 · 쪽 그림 해상도에서 윗줄 위치를 확정할 수 없어 표기는 원문대로 둔다.
- **Fig. 5c-1 의 인셋 1.92 는 Fig. 7 · p.9 의 같은 계 · 방위 · 크기 순 Mode-I K_Ic 2.34 와 맞지 않는다 (§14 ⑤).**

### 5.8 실측 범위와의 대조 (p.7 · p.11)

- 원문: "The calculated toughness values fall within these experimental ranges (see Fig. 4 and Table 2)" (p.7). 결론 (p.11) 도 같은 말을 되풀이한다.
- **[카드 산술] 18 개 K∞ 중 실측 범위 안에 드는 것은 7 개뿐이다.**
  - TiB2: 6 개 모두 1.81–2.35 로 범위 1.8–6.8 안이다.
  - ZrB2: 6 개 모두 1.74–2.08 로 범위 하한 2.2 아래다.
  - HfB2: 2.89 (Nr.2) 하나만 하한 2.8 이상이다. 나머지 5 개 (2.01–2.75) 는 아래다.
- K^G 도 같다. ZrB2 1.86–2.18 은 모두 < 2.2, HfB2 1.93–2.22 는 모두 < 2.8 이다 (§14 ⑮).
- 다만 계산값은 결함 없는 단결정의 개시 인성이고, 실측은 다결정 벌크의 전파 인성이다. 계산이 하한 아래에 있는 것 자체는 물리적으로 이상하지 않다. 문제는 '범위 안' 이라는 서술이다.
- 저자의 단서: "direct comparison is complicated by the broad scatter in reported data" (p.7) · "many experimental configurations involve mixed-mode loading" (p.7).

### 5.9 혼합 모드 — TiB2 Nr.3 (1̄21̄0)[101̄0] (Fig. 6 · Fig. S6a · p.8–9)

**Fig. 6 은 크롭을 첨부하지 않았다. 쪽 그림으로 봄 (크롭 아님).**

**인쇄값**: K_IIc = 1.92 (0 %) · 최소 1.84 (20 %) · K_Ic = 2.32 (100 %) (p.8).

**그림 글자** [쪽 그림으로 봄]

| 패널 | 0 % | 60 % | 80 % | 100 % |
|---|---|---|---|---|
| (b) 변위 편차 지도 · 색 0.0–0.015 nm · L ≈ 30 nm | K_II = 1.52 | K^Mix = 1.70 | K^Mix = 1.50 | K_I = 1.84 |
| (c) 체적 변형 · L ≈ 3 nm | K_II = 1.94 | K^Mix = 2.14 · 'slip (0001)<1̄21̄0>' 화살표 | K^Mix = 2.22 | K_I = 2.34 |

- [카드 산술] (c) 는 K_c + 0.02 이므로 K_c(60 %) ≈ 2.12 · K_c(80 %) ≈ 2.20 이다.
- [카드 산술] (b) 의 비 K/K_c 는 0.79 · 0.80 · 0.68 · 0.79 로 캡션의 0.6–0.8 안이다.

**(a) 아래 확대 곡선의 중간점** [판독 · 쪽 그림 · y 눈금 2.0–2.5 · 오차 ±0.05]
- 10 % ≈1.87 · 30 % ≈1.90 · 40 % ≈1.96 · 50 % ≈2.02 · 70 % ≈2.14 · 90 % ≈2.23.
- 20 % 의 최소 뒤로 거의 단조롭게 오른다.

**(a) 위 분해 곡선**: K_I 성분 (청록 □) 은 0 → 2.32, K_II 성분 (주황 ◇) 은 1.92 → 0 이다. Eq. 1 에 따라 두 성분은 50 % 에서 반드시 같다 [카드 산술: K_I = K_II = K_c(50)/√2 ≈ 1.43].

**(d) 파괴면 · Fig. S6a**
- 0–50 % (0001) · 60 % (0001) 로 시작해 (1̄21̄0) 으로 · 70–90 % (1̄21̄2) · 100 % (1̄21̄0) (그림 글자 · 본문 p.9).
- Fig. S6a 의 그림 글자 K^Mix = 2.24 (50 %) · 2.32 · 2.10 · 2.14 (60 %) · 2.32 (70 %) 는 균열이 자란 뒤의 스냅숏 하중이고 K_c 가 아니다 [추정 · 캡션에 정의 없음].

**기전 (본문)**
- 순 Mode-II 는 원래 균열면 미끄럼이 아니라 직교하는 (0001) 에서 새 균열을 만든다: "pure Mode-II shearing along the native crack surface ultimately causes crack nucleation and growth on a (0001) plane; orthogonal to the original crack surface" (p.8).
- 20 % 에서는 "partially slides on the (0001)[1̄21̄0] slip system".
- 60 % 에서는 "vertical (0001)[1̄21̄0] slip followed by void nucleation and crack growth on (0001) planes" (p.8–9).

**[카드 산술 · 기하]**
- (1̄21̄2) 는 전선 [101̄0] 을 품는다: (−1)(1) + 0 + (−1)(−1) + 0 = 0.
- 이 면과 프리즘면 (1̄21̄0) 사이 각은 90° − arccos(1/√(1+(c/a)²)) = 90° − 46.7° = 43.3° 다 (TiB2 DFT c/a).

**저자 결론**: "the (1̄21̄0)[101̄0] crack configuration in TiB2 is particularly susceptible to fracture under shear-dominated loading conditions that include a modest tensile component." (p.9)

### 5.10 혼합 모드 — TiB2 Nr.6 · Nr.5 · Nr.4 (Fig. 7 · Fig. S5 · S6b · S7 · p.9–10)

**Nr.6 (101̄0)[1̄21̄0] — Fig. 7 · 쪽 그림으로 봄 (크롭 아님)**

**인쇄값**: K_Ic = 2.34 · K_IIc = 2.28 · 최소 1.88 (60 %) · 최대 2.38 (10 %) (p.9).

**그림 글자** [쪽 그림으로 봄]

| 패널 | 0 % | 40 % | 80 % | 100 % |
|---|---|---|---|---|
| (b) 변위 편차 지도 | K_II = 1.52 | K^Mix = 1.38 | K^Mix = 1.30 | K_I = 1.56 |
| (c) 체적 변형 | K_II = 2.30 | K^Mix = 2.10 · 'slip (0001)<101̄0>' 화살표 | K^Mix = 1.98 | K_I = 2.36 |

- [카드 산술] K_c(40 %) ≈ 2.08 · K_c(80 %) ≈ 1.96. (b) 의 비는 0.66–0.67 이다.

**(a) 확대 곡선 중간점** [판독 · 쪽 그림 · 오차 ±0.06]
- 20 % ≈2.32 · 30 % ≈2.25 · 50 % ≈2.04 · 70 % ≈1.94 · 90 % ≈2.21.
- 10 % 최대 → 60 % 최소 → 100 % 로 다시 오르는 W 꼴이다.

**(d) 파괴면 · Fig. S7b**
- 0–10 %: (0001) 직접 열림.
- 20–50 %: 기저면 미끄럼 뒤 (0001) 열림. 그림 안에 'ΔK = 1.40' 글자가 있다. 뜻은 [미확인].
- 60–90 %: (1̄101).
- 100 %: (101̄0).
- Fig. S7b 의 그림 글자는 K^Mix = 2.44 (10 %) · 2.28 (40 % · 안쪽 글자 'K^Mix = 0.88' · 'Slip along (0001) plane') · 2.40 (60 %) 이다. 모두 스냅숏이고, 0.88 의 뜻은 [미확인].

**본문**
- "From 10% Mode-I down to pure Mode-II, the crack opens directly along the (0001) surface, without preceding slip" (p.10).
- "Surprisingly, geometry Nr.6 responds to Mode-II-dominated loading in opposite manner compared to geometry Nr.3" (p.10).

**Nr.5 (101̄0)[0001] — 본문 p.10 · Fig. S7a · 쪽 그림으로 봄**
- 100–90 %: (101̄0).
- 80–70 %: (112̄0).
- 그 아래: 본문은 '(1̄101)', Fig. S7a 그림 글자는 (1̄100) 이다 (§14 ⑨).
- 본문 해석: "These transitions suggest the activation of prismatic slip after reaching K_c." (1̄100) 은 프리즘면이고 (1̄101) 은 피라미드면이다.
- K_c 값은 인쇄되지 않았다. Fig. S7a 그림 글자는 K^Mix = 2.28 (60 %) · 2.36 (80 %) · 2.68 (90 %) 이고 스냅숏이다.

**Nr.4 (1̄21̄0)[0001] — Fig. S5 · S6b · 쪽 그림으로 봄**
- SI 글: "the curve follows a V-shape, with the lowest point occurring at 60% Mode-I + 40% Mode-II deformation" (SI p.5).
- 그림 글자 (c 체적 변형 · K_c + 0.02): K_I = 1.96 (100 %) · K^Mix = 1.32 (60 %) · K_II = 1.74 (0 %) · K^Mix = 1.56 (30 %).
- 그림 글자 (b 변위 지도): K_I = 1.56 (100 %) · K_II = 1.78 (0 %) · K^Mix = 1.24 (30 %) · K^Mix = 1.02 (60 %).
- **(b) 의 K_II = 1.78 은 순 Mode-II 의 K_c ≈ 1.72 보다 크다.** 캡션의 'K_c·0.5 < K < K_c·0.8' 과 맞지 않는다 (§14 ⑫).
- (a) 확대 곡선 [판독 · 쪽 그림 · y 눈금 1.5 · 2.0 · 오차 ±0.05]:
  - 0 % ≈1.72 · 10 % ≈1.80 · 20 % ≈1.63 · 30 % ≈1.54 · 40 % ≈1.50 · 50 % ≈1.48 · 60 % ≈1.30 · 70 % ≈1.58 · 80 % ≈1.66 · 90 % ≈1.77 · 100 % ≈1.94.
  - 10 % 에 작은 최대가 있는 점은 Nr.6 과 같다.
- 파괴면은 Fig. S6b 기준으로 10–50 % (2̄110) · 60–80 % (1̄100) · 90 % (1̄100) 와 (1̄21̄0) 이다.
- SI p.5 의 Nr.4 문단은 (101̄0) → (112̄0) → (1̄100) 을 적는다. 이는 Nr.5 (Fig. S7a) 의 순서이고, 같은 SI 의 Fig. S6b 와 다르다 (§14 ⑨).

**네 방위 요약**
- 원문: "all four toughness values—corresponding to pure Mode-I and Mode-II loading for both geometries—cluster around 2 MPa·√m" (p.10). 네 값은 1.92–2.34 다.
- TiN 과의 대조: "in TiN, atomistic simulations reveal that a (110)[010] crack under pure Mode-II activates slip along the {110}⟨11̄0⟩ system, which lies within the original crack surface [57]. In contrast, TiB2 shows no such response." (p.10)

### 5.11 실험 검증 — 큐브코너 나노압입 · HRTEM · GPA (Fig. 8 · p.10–11 · SI p.6–7)

**Fig. 8 은 크롭을 첨부하지 않았다. 쪽 그림으로 봄 (크롭 아님).**

**(a) 압입 전 HRTEM**
- 축척 3 nm · 1 nm 두 장과 원자 모형을 겹쳤다.
- 모형에는 'Nr.6' 표지 · 'cube-corner nanoindentation' 화살표 · [0001] 이 붙어 있다.
- 캡션: "The brighter pattern represents two nearest-neighbor B atoms merging together, while the relatively darker pattern corresponds to Ti atoms. The contrast reversal of brightness is caused by the thicker TEM sample."

**(b) 압입 뒤**
- 축척 50 nm 의 저배율 상: 균열, [0001] 화살표, 꺾인 곳의 점선 원.
- 축척 2 nm 의 HRTEM: 그림 글자 '41°'.
- GPA E_xy 지도: 'local max ≈ 5%' · 색막대 −0.1 – 0.1.

**저자 추론 사슬 (관측 → 해석)**
1. 관측: 균열이 프리즘면에서 시작해 ≈40° 기울어진 면으로 꺾인다.
2. 해석: "This oblique fracture trajectory suggests that crack propagation occurs under mixed-mode loading conditions." (p.10)
3. 순 Mode-I 모사는 곧게 간다 (Fig. 5b-1 · 5c-1). 혼합 모드 모사 (Mode-I 60–90 %) 는 피라미드면으로 꺾인다.
4. 원문: "simulations of (101̄0)[1̄21̄0] cracked-plate models under < 40% Mode-II loading component show diagonal crack propagation along the (1̄101) plane—closely matching the experimental deflection angle" (p.10).
5. GPA 전단 ≈5 % 에 대해: "consistent with a mixed-mode fracture mechanism involving Mode-II contribution" (p.10).

**[카드 산술] 각도 대조**
- Nr.6 경로 {101̄1} 은 프리즘면에서 39.2° 다 (TiB2 DFT c/a).
- Nr.3 경로 (1̄21̄2) 는 43.3° 다.
- 측정 41° 는 두 값의 가운데에 있다. **각도만으로는 두 기전을 가를 수 없다.**
- TEM 정대축 (보는 방향) 이 적혀 있지 않아, 41° 가 투영각인지 참값인지도 [미확인].

**미세캔틸레버와의 차**
- 원문: "The fracture toughness measured for the same TiB2 sample by microcantilever bending yielded a value of 3.08 MPa·√m [45], approximately 40% higher than both the extrapolated K∞ and the Griffith-based estimate K^G" (p.10).
- 산술은 §3f (1.30–1.43 배).
- 저자의 설명 후보 (SI p.7 의 (a)–(f) · 본문 p.10–11):
  - (a) FIB 노치는 넓다. TiN 에서 노치가 몇 원자층만 넓어도 인성이 ~20 % 오르고 포화한다.
  - (b) 적층결함 · 쌍정이 강화 · 인성화할 수 있다.
  - (c) 점결함이 모여 나노 공극이 되면 균열을 가리거나 오히려 앞당긴다.
  - (d) 기존 전위가 균열 끝을 가린다.
  - (e) 다결정 · 입계에서 균열이 꺾이면 혼합 모드가 된다.
  - (f) LEFM 반경험식의 계통 불확도는 10–20 %.
  - 이에 더해 첫 결합 파단 기준이 lattice trapping 을 무시한다 (p.11).
- **모두 가설이다. 어느 것도 이 논문에서 정량하지 않았다.**

### 5.12 방법 보충 — 두께 · 차폐 · 결합 파단 판정 · ΔK (Fig. S2 · Fig. S8 · Fig. S9 · SI p.2 · p.7)

**Fig. S2 — 두께 불변 시험** [판독 · 쪽 그림으로 봄 (크롭 아님)]
- 조건: 판 L² ≈ 800 nm² · 두께 T1 0.5 · T2 1.0 · T3 1.5 nm.
- 왼쪽은 세 두께 평균 K–σ 곡선과 오차막대, 오른쪽은 두께 쌍의 절대 차다.
- 판독 오차: K ±0.05 · σ ±0.2 GPa.

| 패널 | K–σ 곡선 | 원 표시 | 두께 쌍 차 (y 단위 미표기 [미확인]) |
|---|---|---|---|
| (a) TiB2 Nr.1 | 선형으로 올라 K ≈1.9–1.95 에서 최대 ≈6.0 GPa, 뒤로 약간 내려감 | 최대점 | 대부분 0 · 몇 점이 ±1×10⁻⁵ |
| (b) HfB2 Nr.3 | 원 뒤로도 출렁이며 K ≈2.2–2.3 에서 ≈6.5 까지 오름 | K ≈1.85–1.9 · σ ≈5.2 | K > 1.5 에서 흩어진 점 · 최대 ≈±3×10⁻⁴ |
| (c) ZrB2 Nr.4 | 원 뒤 ≈4.6–4.7 GPa 평탄 · K ≈2.3 까지 | K ≈1.85 · σ ≈4.7 | 최대 ≈±4×10⁻⁵ |

- (a) 의 원 (K ≈1.9 · σ ≈6.0) 은 Fig. 4c 의 800 nm² 값 (K_IC 1.90 · σ_max 5.98) 과 맞는다.
- (b) 의 원 K ≈1.9 는 Fig. 5b-3 (같은 계 · 방위 · 900 nm²) 의 개시 ≈2.14 와 0.2 넘게 다르다. 판독 기반이라 '확인 필요' 로 둔다 (§14 ㉑).
- 원문 결론: "at 0 K, the stress values are invariant with respect to plate thickness, indicating that the fracture response is largely independent of Λ." (SI p.2)

**Fig. S8 — 차폐 없는 균열면** [쪽 그림으로 봄]
- 720 원자 TiB2 셀에서 (0001) · (1̄21̄0) · (101̄0) 예비 균열을 0 K 와 300 K 로 이완했다. 화살표는 이완 변위다.
- 원문:
  - "In finite-temperature simulations, for the (1̄21̄0) plane (Fig. S8b), the crack was completely healed."
  - "For the (0001) plane (Fig. S8a), the crack surfaces moved closer together, resulting in a defective plane accompanied by slip along the (0001)[101̄0] direction."
  - (SI p.7)
- 그래서 모든 균열판에서 ≈1 nm 차폐를 걸었다. 저자는 "the use of screening is customary in atomistic simulations of fracture [56]" (p.2) 라고 덧붙인다.

**Fig. S9 — 결합 파단 판정** [판독 · 쪽 그림으로 봄]
- 대상은 '작은 Nr.3 (L ≈ 5 nm)' 이다. 계는 캡션에 없다 [미확인].
- (a) 응력은 K 에 거의 선형이다. K_I ≈ 2.32 (주황 점선 · ±0.05) 에서 ≈6.8 GPa (±0.3) 다. 기울기는 ≈2.9 GPa per MPa·√m [카드 산술: 6.8/2.32].
- (b) 균열 끝 원자쌍의 Δz ([1̄21̄0] 방향) 는 K = 0 에서 ≈1.55 Å, K ≈2.3 직전에 ≈1.85 Å 로 서서히 는다. 점선에서 축 상단 (> 3.5 Å) 으로 뛴다.
- [카드 산술] 3.5/1.85 ≈ 1.9 로, '원래의 약 2 배' 와 맞는다.
- 이 셀이 TiB2 라면 L ≈ 5 nm (≈25 nm²) 의 σ ≈6.8 GPa 는 Fig. S4b (TiB2 Nr.3) 의 ≈4×10² nm² 값 ≈8.4 GPa 보다 작다. 작을수록 σ 가 크다는 크기 경향과 어긋나지만, 계와 응력 정의가 [미확인] 이라 판정하지 않는다.

**ΔK 선택**
- 원문: "We verified that smaller steps do not change the predicted fracture properties within uncertainty for similar hard and brittle TiNx ceramics" (SI p.7).
- 이붕화물 자체로 시험한 것은 아니다.

---

## 6. 기전 종합 — **관측한 것 · 추론한 것**

| 주장 | 이 논문의 관측 (모사 · 실험) | 저자 해석 · 인과 표현 | 우리 판정 |
|---|---|---|---|
| Mode-I 개시 결합 | (0001) 은 TM–B, 프리즘면은 B–B 가 먼저 끊긴다 (Fig. 3 · MS 0 K) | — (관측 서술) | 관측. 계 표기가 없어 Fig. 3 이 어느 계인지 [미확인] |
| Mode-I 경로는 대부분 원래 면 | Fig. 5 a · b 전부 · c-1 | "no strong energetic driving force to redirect" (p.6) · relaxed γ 비교 근거 | 관측 + 정성 해석 (γ 크기 순서와 맞음) |
| ZrB2 · HfB2 (101̄0) 이 피라미드면으로 꺾임 | Fig. 5c-2 · c-3 | "likely due to energetic reasons" · 피라미드 γ 는 문헌 [79,80] | 관측 + **검증 안 된 인과**. 이 논문은 피라미드 γ 를 계산하지 않았다 |
| TiB2 (101̄0) 은 꺾이지 않음 | Fig. 5c-1 | "possibly due to competing crystallographic or mechanical constraints" | 가설 |
| K∞ ≈ K^G → 본래 취성 | 비 0.80–1.43 (평균 1.02) | "reflects their intrinsically brittle nature" | 정성적으로 타당. 단 균열 끝 전위 방출을 직접 세지는 않았다 (스냅숏에서 소성 흔적이 안 보인다는 서술뿐) |
| HfB2 Nr.1 · 2 의 큰 비 | 1.43 · 1.41 | "could be due to … more delocalized electrons [77]" | **추측**. 같은 칸에서 외삽이 위로 간다 (§14 ⑳) — 방법 인공물 가능성을 먼저 배제해야 한다 |
| Mode-II 성분이 K_c 를 낮추거나 높임 | Nr.3 최소 −20.7 % · Nr.6 최소 −19.7 % · 최대 +1.7 % · Nr.4 ≈−33 % (판독) | "K_c maxima and minima arise from a modification in failure mechanism" (p.10) | 관측된 상관 (900 nm² 한 크기 · TiB2 한 계) |
| 순 Mode-II 에서도 TiB2 는 벽개 | (0001) 벽개 · 원래 면 미끄럼 없음 | "TiB2's low propensity for shear-induced plasticity" | 관측 (0 K · 0.5 nm 두께 · 전위 루프가 생길 수 없는 기하) |
| 실험의 ≈40° 꺾임 = 혼합 모드 | 41° · GPA E_xy ≈5 % | "originates from mixed-mode loading during nanoindentation" (p.10) · "confirmed experimentally" (p.11) | **정성 일치. '확인' 은 과하다.** 각도는 Nr.3 · Nr.6 두 기전 (43° · 39°) 을 가르지 못한다. 주상 입계 · 잔류응력 같은 대안 경로를 배제하지 않았다. 박편 하나 |
| 3.08 대 ≈2.2 의 차 | 1.30–1.43 배 | 노치 폭 · 미세조직 · lattice trapping 무시 (가설 6 개) | 가설. 정량 없음 |

---

## 7. 우리 DFT · 원장과의 대조 ★ (`../our_dft_baseline.md`)

> [F] 값 규율: 우리 수치 (W · γ · 탄성 · 전도도) 는 싣지 않는다. 위치만 적는다. 물질이 다르다 (이붕화물 초경 세라믹 ↔ 황화물 고체전해질). 그래서 비교는 **방법 · 절차의 대조** 이지 물성값 대조가 아니다.

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 계 | α-TMB2 (TM = Ti, Zr, Hf) · 질서 화학양론 | Li₆PS₅Cl (comp1) · Li₅.₄PS₄.₄Cl₁.₆ (modelc) | 물질이 다르다. 값 비교 불가 |
| 범함수 | PBEsol (AIMD · 0 K 모두) | PBE (`our_dft_baseline.md`) | PBEsol 은 격자 · 탄성을 PBE 보다 단단하게 주는 경향이 있다. 범함수를 밝히지 않고 탄성 · γ 를 섞지 않는다 |
| 원자간 퍼텐셜 | 계마다 전용 MTP · active learning (MV) · AIMD 파단 자료로 학습 | UMA-s-1p1 (omat) · 범용 사전학습 · 우리 쓰임은 이온 확산 MLIP-MD (`our_dft_baseline.md` 머리 주의) | **학습 분포가 다르다.** 이 논문 MTP 는 파단 · 미끄럼 배치를 직접 학습했다. UMA 를 균열에 쓰려면 같은 꼴의 검증 표 (§3a) 를 먼저 만들어야 한다. MV 같은 외삽 지표는 UMA 에 기본으로 없다 |
| 검증 표 | 0 K 격자 · C_ij · E/B/G · relaxed γ 3 면 (Table 1) · unrelaxed γ · (0001) 종단 3 종 (Table S2) · phonon DOS (Fig. S1) · 300 K 인장 곡선 (Fig. S3) | 우리 DFT 탄성 = `db/properties/elastic.json` · 우리 γ 대조 = `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` | 우리 쪽 'UMA 대 DFT' 의 같은 항목 표는 [미확인] (메인 세션 확인) |
| 탄성 크기 | E 521–602 GPa (MLIP-MS · Table 1) | `db/properties/elastic.json` (값 싣지 않음) | 우리 황화물 계의 탄성률은 이 이붕화물보다 한 자릿수 이상 낮다 (계 간 상대 비교). 균열판 frame 변위 (Δu ∝ K/E) 가 같은 K 에서 훨씬 크다. 선형 탄성 frame 가정이 성립하는지 따로 봐야 한다 |
| 표면 · 벽개 에너지 | 〔γ〕 relaxed 2.34–4.54 · unrelaxed 2.38–5.13 J/m² (Table S2) · Griffith 에는 unrelaxed ML 값 | 우리 W_ad · γ: `db/properties/adhesion.json` · `kb/projects/wad_*` | **relaxed / unrelaxed 구분이 Griffith K 에서 결정적이다** (이 논문은 unrelaxed). 우리 W_sep · W_ad 를 K 로 바꿀 때 어느 쪽인지 적는다 |
| 균열 모사 | K 제어 MS · 0 K · 정사각판 L ≈ 30–120 nm (자료) · 두께 0.5 nm · 차폐 ≈1 nm · 첫 결합 파단 | 우리 UMA 균열 MD — 위치 [미확인] (메인 세션) | §12 에 옮길 점 |
| 온도 | 0 K (MS) · 학습은 300 · 1200 K | 우리 MLIP-MD 는 유한 온도 | 이 논문은 유한 온도 파괴를 하지 않았다 (p.11) |
| 전자구조 · ESW · 이온전도 | 없음 | gap · ESW · Ea · D (`our_dft_baseline.md`) | 해당 없음 |

### 7b. 🔑 층위를 갈라 쓴 결론 (보고서 · 원고용)

- **절차 층 (가져다 쓸 수 있음)**
  - 'MLIP 검증 표 → K 제어 균열판 → 크기 계열 → 외삽 → Griffith 비 → 모드 혼합 주사' 의 순서와 각 단계의 판정 규칙을 가져다 쓸 수 있다.
  - 판정 규칙: 첫 결합 파단 · 결합 길이 ~2 배 · K–σ 하락 · ΔK 0.02 · 두께 불변 시험 · 차폐.
- **값 층 (가져다 쓰지 않음)**
  - 이붕화물 K∞ 1.74–2.89 MPa·√m · σ∞ 1.61–2.36 GPa 는 우리 계와 무관하다. DEM 결합 강도 입력으로 쓰지 않는다.
- **해석 층 (주의)**
  - 'K∞/K^G ≈ 1 이면 취성' 진단은 쓸 만하다. 단, K^G 의 입력 γ (relaxed / unrelaxed · 종단) 와 탄성 (이방 Stroh / 등방 근사) 을 같이 적어야 한다.
  - σ∞ (외삽 강도) 는 맞춤 꼴에 기대므로 우리 쪽에서 인용하지 않는다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)

1. **피라미드면 γ.** ZrB2 · HfB2 (101̄0) 균열이 꺾이는 까닭은 γ(101̄1) < γ(101̄0) 라는 문헌 근거뿐이다. 이 논문의 MLIP 와 PBEsol 로 γ(101̄1) 을 계산하면 바로 시험할 수 있다. 우리 과제 밖이므로 기록만 한다.
2. **Nr.1 · Nr.2 의 K^G 차 (§14 ②).** Table 1 의 MLIP-MS C_ij 와 unrelaxed γ 4.02 로 Stroh Λ̄ 를 직접 계산하면 두 값이 같은지 확인된다. 우리 Stroh 코드가 있는지는 [미확인].
3. **우리 쪽 시험.** UMA 로 LPSCl 의 γ (relaxed · unrelaxed · 종단별) 와 C_ij 를 DFT 와 대조한 Table 1 꼴 표를 만든다. 균열 MD 의 전제 조건이다.

---

## 8. DFT / 계산 방법 ★

- **code / version**
  - VASP (AIMD · 0 K DFT · 판 번호 [미확인]).
  - LAMMPS (판 [미확인]) + mlip-2 (MTP).
  - phonopy (DFT phonon) · phonoLAMMPS (MLIP phonon).
- **functional + vdW**: PBEsol · vdW 보정은 원문에 없다.
- **pseudo / PAW**: PAW (원자가 구성 [미확인]).
- **k-points / ecut / supercell / nat**
  - AIMD: Γ 점 · 300 eV · 720 원자 (240 TM + 480 B) · ≈1.5 × 1.6 × 2.6 nm³.
  - 표면: 60 원자 slab · 3×3×1 · 300 eV · 진공 12 Å.
  - phonon: 2×1×2 ('32 atoms' · §14 ⑩) · 변위 0.01 Å.
  - 0 K C_ij: 변형 ≤ 1 % (셀 [미확인]).
- **DFT+U**: 원문에 없음.
- **spin**: [미확인].
- **AIMD**
  - 300 K · 1200 K.
  - 10 ps NpT (Parrinello–Rahman + Langevin) → 2–4 ps NVT (Nosé–Hoover) · 시간 간격 [미확인].
  - 300 K C_ij: 0–4 % 를 2 % 간격 · 마지막 0.5 ps 평균.
- **MLIP**
  - MTP · 계마다 하나 · active learning (MV_thr = 2 · 반복당 최대 20 배치).
  - 학습 자료: 인장 (벽개까지) · 전단 (미끄럼까지) · 극한 하중 · B 과잉 · 적층결함 환경.
  - 배치 수 221 · 436 · 303.
- **원자 단위 파괴**
  - K 제어 MS · 0 K · CG (10⁻¹⁴) · ΔK 0.02 · 이방 LEFM frame 변위 (Andric & Curtin).
  - 두께 ≈0.5 nm · 차폐 ≈1 nm · 반 단층 삭제.
  - 크기 계열 → 역다항식 (N = 2–5) 외삽.
- **무질서 처리**: 해당 없음 — 질서 화학양론 결정. 실험막은 TiB2.04 · 결함 모형화는 향후 과제로 둔다 (p.11): "introducing defects arbitrarily based on stoichiometry is not sufficient."
- **특이사항**
  - 균열면 건너 상호작용 차단 (Fig. S8 근거).
  - MD 중 MV 감시 (값 비공개).
  - Griffith 는 unrelaxed γ.
  - 혼합 모드는 900 nm² 한 크기 · 외삽 없음.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나) | 우리 활용 |
|---|---|---|
| 1a | 300 K MLIP-MD · 결함 없는 TMB2 의 이상 인장 강도 대 'cleavage strain' · 3 계 × 3 방향 (36.8–63.7 GPa · 0.10–0.26 · 판독) · 크롭으로 봄 | 균열판 전에 '결함 없는 결정의 벽개면 · 이상 강도' 를 먼저 훑는 순서의 예. 값은 쓰지 않는다 |
| 1b | 인장 방향별 벽개면 — (0001) · (1̄21̄0)+(1̄21̄1) · (101̄0)+(101̄1) | 작은 셀에서도 기울어진 벽개면이 나온다 — 우리 셀에서도 벽개면을 '하중 수직' 이라 가정하지 말 것 |
| 2 | 6 균열 방위 Nr.1–6 · 면 · 전선 · 색 규약 · 크롭으로 봄 | 방위 표기 (면)[전선] 와 진행 방향을 같이 적는 법 |
| 3a–f | Mode-I 체적 변형과 결합 파단 (K = 0 · ≤ K_Ic · > K_Ic · ≫ K_Ic) · 색막대 숫자 없음 · 계 미표기 · 크롭으로 봄 | 결합 종류별 개시 (TM–B · B–B) 를 그림 하나로 보이는 형식 |
| 4a,b | 6 방위 × 3 계의 K∞ (a) · σ∞ (b) 방사형 그림 · Table 2 와 판독 일치 · 크롭으로 봄 | 방위 의존을 한눈에 — 단 σ∞ 는 오차가 커서 그림만으로 순위를 말하지 말 것 |
| 4c | TiB2 Nr.1 크기 800 · 4,000 · 9,000 nm² 의 K_IC 1.90 · 1.88 · 1.86 · σ_max 5.98 · 4.07 · 3.35 · 크롭으로 봄 | **K 는 거의 평평, σ 는 L^(−0.48)** (카드 산술) — 우리 크기 계열에서도 K 를 주 지표로 |
| 5 | 900 nm² 판에서 개시 직후 · +0.5 뒤 경로 · Nr.1 · Nr.3 · Nr.6 × 3 계 · ZrB2 · HfB2 Nr.6 꺾임 · 크롭으로 봄 | 같은 방위라도 계마다 경로가 다르다. c-1 인셋 1.92 는 Fig. 7 과 불일치 (§14 ⑤) |
| 6a–d | TiB2 Nr.3 혼합 모드 · K_c 대 Mode-I % (1.92 → 최소 1.84 → 2.32) · 변위 편차 지도 · 체적 변형 · 파괴면 지도 · 쪽 그림으로 봄 (크롭 아님) | 모드 혼합각 주사의 표준 꼴 (10 % 간격 · K_mix 노름) |
| 7a–d | TiB2 Nr.6 혼합 모드 · 최대 2.38 (10 %) · 최소 1.88 (60 %) · 기저면 미끄럼 구간 20–50 % · 쪽 그림으로 봄 (크롭 아님) | 같은 계에서도 방위에 따라 Mode-II 반응이 반대다 |
| 8a,b | TiB2.04 박막 HRTEM (압입 전) · 압입 뒤 균열 ≈40° (그림 글자 41°) · GPA E_xy 국소 최대 ≈5 % · 쪽 그림으로 봄 (크롭 아님) | 모사-실험 정성 대조의 예. 각도 하나로 기전을 확정하지 않는다 (§5.11 산술) |
| S1 | phonon DOS · DFT 대 MLIP · 3 계 · 봉우리 위치 ±0.5 THz 일치 (판독) · 쪽 그림으로 봄 | MLIP 검증 항목에 phonon 을 넣는 예 |
| S2 | 두께 0.5 · 1.0 · 1.5 nm 의 K–σ 곡선과 차 · 3 예 · 쪽 그림으로 봄 | 0 K 균열판 두께 수렴 시험 꼴. (b) 의 원 위치는 확인 필요 (§14 ㉑) |
| S3 | 300 K 계단 인장 AIMD 대 ML-MD · TiB2 는 파단까지, ZrB2 · HfB2 는 0.06 까지 · 쪽 그림으로 봄 | 파단까지 AIMD 로 대조한 것은 TiB2 하나뿐이라는 한계 |
| S4 | TiB2 Nr.1 · 3 · 6 의 K_Ic · σ_max 대 L² 와 외삽 맞춤 묶음 · 쪽 그림으로 봄 | **외삽 불확도의 시각화.** 우리도 맞춤 묶음 · 퍼짐을 같이 보고할 것 |
| S5 | TiB2 Nr.4 혼합 모드 · V 꼴 · 최소 ≈1.30 (60 %) · 쪽 그림으로 봄 | 네 방위 중 가장 큰 K_c 하락 (≈−33 % · 판독) |
| S6 | (1̄21̄0) 균열 (Nr.3 · Nr.4) 의 모드별 파괴면 · 쪽 그림으로 봄 | 파괴면 표기가 SI 본문과 어긋남 (§14 ⑨) |
| S7 | (101̄0) 균열 (Nr.5 · Nr.6) 의 모드별 파괴면 · 쪽 그림으로 봄 | Nr.5 저 Mode-I 면 표기 불일치 (§14 ⑨) |
| S8 | 차폐 없는 예비 균열의 이완 (0 K · 300 K) · (1̄21̄0) 은 300 K 에서 아문다 · 쪽 그림으로 봄 | **균열면 차폐가 왜 필요한가** — 우리 UMA 균열 셀에서 같은 시험을 먼저 |
| S9 | 작은 Nr.3 (L ≈ 5 nm) 의 응력-K 와 결합 거리 Δz · K ≈2.32 에서 도약 · 계 미표기 · 쪽 그림으로 봄 | 첫 결합 파단 판정의 구현 예 |
| Table 1 | MLIP-MS 대 DFT 대 문헌 — 격자 · C_ij · E/B/G · relaxed γ | 우리 UMA 검증 표의 틀 |
| Table 2 | K∞ · K^G · σ∞ · unrelaxed γ · 6 방위 × 3 계 | 원자 단위 · Griffith 를 한 표에 나란히 — 부류 표지를 붙여 옮긴다 |
| Table S1 | 학습 오차 RMSE · 배치 수 · AIMD 대비 ΔE_pot · Δa · Δc (크롭 없음 · SI p.1 글 층) | 학습 오차 보고 꼴 (단위 불일치 §14 ⑥) |
| Table S2 | γ relaxed / unrelaxed · DFT / ML · (0001) 종단 3 종 | relaxed · unrelaxed · 종단을 모두 적는 법 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

1. **σ∞ (외삽 강도) 의 근거가 약하다.**
   - TiB2 Nr.1 자료는 800–9,000 nm² 에서 σ√L 가 2.6 % 안에서 일정하다. 곧 σ ∝ L^(−½) 를 따르고, 이대로라면 σ → 0 이다.
   - 0 이 아닌 점근값 2.00 GPa 는 역다항식의 상수항이 정한 값이다. 자료가 정한 값이 아니다.
   - 표준편차가 ±0.22–0.77 GPa (상대 11–39 %) 다. Fig. S4 맞춤 묶음은 10⁶ nm² 에서 0.5–3.7 GPa 로 퍼진다.
   - [카드 산술] σ∞ 2.00 은 거듭제곱 꼴로 L ≈ 260 nm 에서의 값과 같다. Methods 가 적은 최대 판 크기 (≈250 nm) 와 겹친다. 우연인지 의미가 있는지는 [미확인].
   - 균열이 있는 물체의 '거시 파괴 강도' 가 무엇인지 (균열 길이에 무관한 값인지) 도 이 논문 안에서 정의되지 않는다 (Ref. [58] 로 넘김).
2. **'실측 범위 안' 서술이 틀렸다.** ZrB2 6/6 · HfB2 5/6 이 실측 하한 아래다 (§5.8 · §14 ⑮). 초록 · 결론의 '예측력' 주장이 이 문장에 기댄다.
3. **실험 '확인' 은 정성적이다.**
   - 41° 는 Nr.6 기전 ({101̄1} · 39°) 과 Nr.3 기전 ((1̄21̄2) · 43°) 의 가운데다.
   - 정대축이 없어 투영 여부를 모른다.
   - 17 개 자국 중 박편 하나만 봤다.
   - 막은 주상 다결정인데, 입계를 따른 꺾임 같은 대안을 배제하지 않았다.
   - GPA ≈5 % 는 제하 · FIB 박편화 뒤의 잔류 변형이다. 압입 중의 Mode-II 비율로 바로 옮길 수 없다.
   - 그런데도 결론은 "This latter mechanism was confirmed experimentally" (p.11) 라고 쓴다.
4. **혼합 모드는 900 nm² 한 크기 · TiB2 한 계다.**
   - K 의 크기 의존은 2–5 % 수준이다 (Fig. 4c · §3d). 모드 효과 (−20 %) 는 그보다 커서 정성 결론은 버틸 것이다.
   - 그러나 최소 · 최대의 정확한 위치 (20 % · 60 % · 10 %) 는 크기 · 증분 (10 %) 해상도에 묶인다.
5. **HfB2 의 큰 K∞/K^G 를 전자 비편재로 설명한 것은 근거가 없다.**
   - MLIP 는 전자를 명시적으로 다루지 않는다 (학습 자료에 담겼을 수는 있다).
   - 같은 두 칸 (HfB2 · ZrB2 Nr.1) 에서만 외삽값이 900 nm² 값보다 커진다 (§14 ⑳). 외삽 인공물을 먼저 배제해야 한다.
6. **Griffith 쪽 입력의 약점.**
   - ML 의 unrelaxed γ 는 DFT 보다 4–12 % 낮다 (§3a). K^G 로는 최대 ≈6.7 % 낮다.
   - Nr.1 · Nr.2 K^G 차는 연속체 원리상 있을 수 없다 (§14 ②).
   - 따라서 '0.5 %–20 % 편차' 의 일부는 K^G 자체의 오차다.
7. **MLIP 의 균열 끝 검증이 숫자로 나오지 않는다.**
   - MV 감시를 '가장 직접적인 검증' 이라 하면서 균열판 모사의 MV 값을 보이지 않았다.
   - 균열 끝 배치를 DFT 로 되짚은 점검도 없다.
   - ZrB2 · HfB2 의 파단은 AIMD 로 대조되지 않았다 (Fig. S3 은 0.06 까지).
8. **개시 기준 = 첫 결합 파단.** 저자 스스로 lattice trapping 을 무시해 K 를 낮게 잡을 수 있다고 인정한다 (p.11). 그런데 Fig. 5 의 '개시 뒤' 경로 판단은 이 기준 다음의 이완에 기댄다.
9. **0 K · 두께 0.5 nm.**
   - 전선을 따라 꺾임 (kink) 이나 전위 루프가 생길 수 없는 기하다. '소성 없음' 은 이 기하의 결과일 수 있다.
   - 저자도 유한 온도에서는 두께가 L 에 맞먹어야 한다고 쓴다 (p.11).
10. **ΔK 수렴 시험은 TiNx 에서 했다** (SI p.7). 이붕화물 자체로 한 것이 아니다.
11. **CG 허용치 10⁻¹⁴ eV/Å.** 배정밀도 힘 잡음 수준이라 실제로 도달했는지 [미확인]. 반복 상한으로 멈췄다면 '평형' 의 뜻이 달라진다.
12. **Fig. 4c 의 일반화.** 그림은 TiB2 Nr.1 하나인데 본문은 "across all materials" 라 쓴다 (p.6).
13. **재현성.** 자료는 "on request" 다. MLIP 파일 · 입력 · 맞춤 코드가 공개되지 않았다.
14. **원문 내부 불일치가 많다** (§14 · 23 건). 대부분 작지만, ② · ⑤ · ⑮ 는 결론의 숫자 · 서술에 닿는다.

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문**

| 분석 | 내용 · 출처 |
|---|---|
| 응력-변형 다항식 맞춤 | 300 K C_ij (0–2 · 2–4 · 0–4 % 구간 평균 · Ref. [52]) · 0 K C_ij (≤ 1 %) |
| 다결정 계수 | E · B · G (Table 1). 평균 방식 (Voigt · Reuss · Hill) 은 [미확인]. 문헌 행의 일부는 'Calculated based on the reference data' |
| 표면 에너지 | slab 법 · relaxed / unrelaxed · (0001) 종단 3 종 (Table S2) |
| phonon DOS | phonopy (유한 변위) · phonoLAMMPS · 평활화 조건 [미확인] |
| 원자 단위 파괴 | 체적 변형 색칠 (Fig. 3 · 6c · 7c · S5c) · 선형 탄성 해 대비 변위 편차 지도 (Ref. [56] · Fig. 6b · 7b · S5b) · 균열 끝 결합 거리 추적 (Fig. S9) |
| 외삽 | 역다항식 (N = 2–5) 선형결합 맞춤 묶음 → 점근값 ± 표준편차 (Fig. S4 · Ref. [58]) |
| Griffith | Stroh 에너지 텐서 Λ̄ (Ting [59]) · Eq. 2 |
| 모드 분해 | Eq. 1a–c (K_mix 노름 · Ref. [95] Eq. 15 · Ref. [96] Eq. 7a) |
| 실험 | GPA (두 Bragg 벡터) · E_xy 지도 |
| 시각화 도구 | 원문에 없음 (OVITO 등 이름 없음) |

**우리 판독 (이 digest)**
- 크롭 5 장 (Fig. 1–5) 을 직접 봤다.
- Fig. 1a 는 눈금선 보간으로 읽었다 (±0.5 GPa · ±0.005).
- Fig. 4a,b 는 Table 2 와 대조했다.
- Fig. 5 는 그림 글자를 읽고 꺾인 각도를 화소 기울기로 대강 쟀다 (±10°).
- Fig. 6 · 7 · 8 · S1–S9 는 document 블록의 쪽 그림으로 읽었다. 해상도가 낮아 판독 오차를 넓게 잡았다 (K ±0.05–0.06 · 주파수 ±0.5 THz · 응력 ±2 GPa).
- 카드 산술: 백분율 차 · K∞/K^G · σ√L · 거듭제곱 지수 · 원자 수 · 등방 Griffith · 면 사이 각 (c/a 는 Table 1).

---

## 12. 적용 인사이트 ★ — 우리 UMA 균열 MD 의 본보기로 (우리 해석 · 원문에 없음)

① **검증 표를 먼저 만든다.**
- Table 1 · S2 꼴로 우리 계 (LPSCl · 필요하면 LZO · Li) 의 UMA 대 우리 DFT 대조표를 만든다. 항목은 격자 · C_ij · relaxed / unrelaxed γ (종단별) · phonon DOS 다.
- 이 논문의 합격선을 참고값으로 둔다: 격자 < 0.7 % · 대각 C_ij · 계수 < 10 % · γ '< 6.5 %' (주장 · 실제 최대 10 %). 다만 이는 이 논문의 문턱이지 표준이 아니다.
- 위치: `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md`.

② **K 제어 하중을 쓴다.**
- 변형률 제어 인장보다 이방 LEFM frame 변위 (Andric & Curtin) 로 K 를 올리는 편이 판 크기와 무관한 K 를 준다.
- K 는 크기 의존이 2 % 수준이고 σ 는 L^(−½) 다 (Fig. 4c). **주 지표는 K 다.**

③ **균열면 차폐.**
- 이 논문은 쌍 상호작용을 ≈1 nm 범위에서 껐다. UMA 같은 메시지 전달 그래프 모형에서 '어느 면 건너 상호작용만 끈다' 는 바로 구현되지 않는다 (우리 판단).
- 대안: 예비 균열을 더 넓게 (여러 층 삭제) 만들고, Fig. S8 꼴의 '아묾 시험' 으로 그 폭이 충분한지 먼저 확인한다.

④ **개시 판정을 결합 종류별로 정의한다.** 결합 길이가 원래의 ~2 배로 뛰는 것과 K–σ 하락 (Fig. S9) 을 함께 본다. 우리 계라면 Li–S · P–S · Li–Cl 문턱을 따로 정한다.

⑤ **두께.**
- 0 K MS 라면 0.5 nm 도 불변 시험 (Fig. S2) 을 통과했다.
- 우리 균열 MD 는 유한 온도다. 원문 권고 ("the model thickness should be comparable with the plate side L" · p.11) 와 응력 시간 평균 (ps) 을 따른다.

⑥ **크기 계열과 외삽 불확도를 함께 보고한다.**
- 유한 크기 K 를 같이 싣는다.
- 외삽은 맞춤 묶음의 퍼짐 (Fig. S4) 을 오차로 준다.
- σ∞ 는 인용하지 않는다.

⑦ **취성 진단.**
- K∞/K^G 는 1 근처면 취성, ≫ 1 이면 균열 끝 소성이다 (Ti1−xAlxN ≈3 · p.6).
- 연한 황화물 · Li 계에서 이 비가 커지는지가 볼 거리다. K^G 의 γ · 탄성 입력을 같이 적는다.

⑧ **모드 혼합.** 실제 하중 (입자 압착 · 계면 미끄럼) 은 순 Mode-I 이 아니다. ψ = arctan(K_II/K_I) 주사 (10 % 간격 · 6–84°) 로 최소 K_c 를 찾는 꼴을 가져온다.

⑨ **불확도 지표.** UMA 에는 MV 가 없다. 균열 끝 클러스터를 뽑아 DFT 단일점으로 되짚거나, 여러 체크포인트 · 앙상블로 갈림을 보는 방식이 필요하다 (제안).

---

## 13. 인용 가능 문장

### 13a. 원문 그대로 (쪽 표기)

1. "Mode-I simulations performed across distinct crack geometries show that fracture is primarily driven by straight crack extension along the original plane." (p.1)
2. "TiB2 models containing prismatic cracks exhibit their lowest fracture resistance under mixed-mode conditions, where the crack deflects onto pyramidal planes—as confirmed by nanoindentation tests on TiB2(0001) thin films." (p.1)
3. "This study establishes K-controlled, MLIP-based simulations as predictive tools for orientation- and mode-dependent fracture in ceramics." (p.1)
4. "MLIPs are systematically improvable force fields [23–27] that can achieve accuracy comparable to density functional theory (DFT), but with up to five orders of magnitude greater computational efficiency." (p.2)
5. "Interactions between atoms on opposite sides of the crack plane were screened over ≈ 1 nm to prevent crack healing or changes in atomic configurations at the surface of the native crack" (p.2)
6. "While likely applicable to a large variety of single-crystal materials, such scaling relations are not expected to hold for any solid system" (p.3)
7. "Such stringent requirements are met at the cost of reduced accuracy for C_i≠j." (p.3)
8. "A high extrapolation grade indicates significant deviation from the training data and corresponds to greater uncertainty in the predicted energies and forces." (p.3)
9. "while the elastic response of hexagonal lattices is isotropic within the basal plane, the tensile strength and fracture strain vary significantly with loading orientation." (p.4)
10. "The small size of the simulation cells and the absence of native extended defects—common in sputter-deposited diborides—limit the reliability of the predicted crack paths." (p.5)
11. "both properties are extracted from the tensile stress versus stress-intensity curve at the value of K_I corresponding to the rupture of the first chemical bond at the crack tip." (p.5)
12. "On the (0001) plane (Fig. 3a,b), cracks initiate via rupture of TM–B bonds, while on the (1̄21̄0) and (101̄0) planes (Fig. 3c-f), fracture begins with B–B bond breaking." (p.5)
13. "Due to high intrinsic brittleness, the first bond rupture at the crack tip of diborides typically triggers rapid crack growth, allowing unambiguous characterization of fracture properties" (p.5)
14. "This size invariance supports the validity of using the fracture properties of finite-size models to extrapolate macroscale fracture properties." (p.6)
15. "A ratio near unity reflects ideally brittle behavior, while significantly higher values indicate enhanced toughness due to plastic deformation at the crack tip." (p.6)
16. "The more noticeable deviation for (0001)-terminated cracks in HfB2 could be due to the fact that HfB2 is known at ab initio level to have more delocalized electrons compared to other diborides [77]." (p.6)
17. "The deflection mechanism is likely due to energetic reasons." (p.6)
18. "The calculated toughness values fall within these experimental ranges (see Fig. 4 and Table 2), but direct comparison is complicated by the broad scatter in reported data." (p.7) — ⚠ 산술로는 18 개 중 7 개만 범위 안 (§14 ⑮).
19. "Note that the results of mixed loading presented in this section are obtained only for relatively small cracked-plate models (A ≈ 900 nm²). That is, the fracture properties are not extrapolated to the macroscale." (p.7)
20. "That is, K_mix is the norm of a vector with orthogonal components K_I and K_II." (p.8)
21. "In general, K_c maxima and minima arise from a modification in failure mechanism upon gradual changes in loading conditions from pure Mode-II to pure Mode-I." (p.10)
22. "Rather than slipping, TiB2 cracks along the orthogonal (0001) basal plane. This highlights TiB2's low propensity for shear-induced plasticity—even Mode-II loading is accommodated through brittle cleavage." (p.10)
23. "Cube-corner indentation is known to generate a combination of Mode-I (opening) and Mode-II (shearing) stresses [97]." (p.10)
24. "This suggests that toughness values obtained from finite-width experimental notches are inherently higher than those predicted for atomically sharp cracks." (p.11)
25. "As a result, the extrapolated K∞ values may modestly underestimate the effective macroscopic toughness, particularly for configurations prone to such trapping phenomena" (p.11)
26. "However, introducing defects arbitrarily based on stoichiometry is not sufficient." (p.11)
27. "At finite temperatures, the model thickness should be comparable with the plate side L to provide sufficient vibrational degrees of freedom in the periodic crack-line direction." (p.11)
28. "We note that the constitutive scaling laws proposed in Ref. [3] are not intended as a universal recipe for all materials." (SI p.4)
29. "structurally heterogeneous materials, crystals with high densities of dislocations/stacking faults, or interface-rich solids need not to exhibit monotonic or scale-invariant behavior, and simple extrapolation can fail." (SI p.4)
30. "However, ML-MS tends to underestimate surface energy by up to approximately 0.5 J/m²" (SI p.5)
31. "at 0 K, the stress values are invariant with respect to plate thickness, indicating that the fracture response is largely independent of Λ." (SI p.2)
32. "The step size ΔK_I = 0.02 MPa√m was chosen to balance resolution of the onset of crack advance with computational cost." (SI p.7)
33. "It is important to note that the threshold for bond rupture varies across different bond types (B-B, TM-TM, and TM-B), but is typically approximately twice the original bond length." (SI p.7)
34. "In finite-temperature simulations, for the (1̄21̄0) plane (Fig. S8b), the crack was completely healed." (SI p.7)
35. "Systematic uncertainties on the order of 10–20% are common." (SI p.7 · LEFM 반경험식 실측 K_Ic)

### 13b. 우리 원고용 영문 초안 (랩 표기 · 소환값)

- "Atomistic K-controlled simulations of brittle single crystals report a weak size dependence of the initiation toughness (≈2 % between 800 and 9000 nm² for TiB2, MTP-MLIP, 0 K), whereas the associated peak stress scales approximately as L^−1/2; extrapolated 'macroscale strengths' therefore depend on the fitting form [Lin 2025, Fig. 4c, Table 2]."
- "For TMB2 (TM = Ti, Zr, Hf), atomistic initiation toughness and Griffith estimates from unrelaxed surface energies agree within a factor 0.80–1.43 (MTP-MLIP, PBEsol training, 0 K) [Lin 2025, Table 2]."
- "Mixed Mode-I/II loading lowered the critical stress intensity of prismatic cracks in TiB2 by ≈20 % relative to pure Mode-I in 900 nm² models (not size-extrapolated) [Lin 2025, Figs. 6–7]."

---

## 14. 주의 / 한계 (인용 규율)

**인용 규율**
- 이 논문의 K · σ 는 〔K_at〕 (0 K · 결함 없음 · 원자 날카로운 균열 · 첫 결합 파단) 이다. 〔K_G〕 와 〔실측〕 은 다른 부류다. 같은 줄에 '일치' 로 쓰지 않는다.
- 혼합 모드 값은 900 nm² 의 미외삽값이다. Table 2 값과 섞지 않는다 (원문 p.7).
- σ∞ 는 인용하지 않거나, 인용한다면 표준편차를 반드시 같이 쓴다.
- 우리 계 (황화물) 의 값으로 옮기지 않는다.

**원문 내부 불일치** (확인 산술 포함)

| # | 위치 | 내용 · 산술 |
|---|---|---|
| ① | p.3 대 Table 1 | 'γ 차 < 6.5 %' 라 썼으나 ZrB2 (101̄0) (4.08 − 4.54)/4.54 = −10.1 % · HfB2 (0001) (3.53 − 3.88)/3.88 = −9.0 % · ZrB2 (1̄21̄0) −6.8 % |
| ② | Table 2 대 p.4 | 같은 (0001) 면 · 같은 γ 인데 K^G(Nr.1) ≠ K^G(Nr.2): TiB2 2.02/2.20 · ZrB2 1.86/1.98 · HfB2 1.93/2.05 (비 1.089 · 1.065 · 1.062). 기저면 탄성 등방 (원문 p.4) 이면 연속체 K^G 는 같아야 한다. 원인 [미확인] |
| ③ | p.4 · p.7 | 강도 순위를 "(Fig. 1b)" 로 가리키나 강도는 Fig. 1a. p.7 의 "Fig. 1c" 는 없는 패널 |
| ④ | SI p.5 대 Table S2 | "(B-B < TM-B < TM-TM)" 순위가 'ML 과 DFT 에서 같다' 고 썼다. TiB2 relaxed 는 DFT B-B 3.97 > TM-B 3.80 · ML B-B 3.47 < TM-B 3.80 으로 순서가 뒤집힌다. HfB2 는 DFT · ML 모두 B-B < TM-B 다. γ 크기 순서로 읽든 안정도 순서로 읽든 세 계 모두에서 성립하지는 않는다 |
| ⑤ | Fig. 5c-1 대 p.9 · Fig. 7 | TiB2 Nr.6 · 900 nm² · 순 Mode-I. Fig. 5c-1 인셋 'K_Ic 직후' K_I = 1.92 대 본문 K_Ic = 2.34 (Fig. 7c K_I = 2.36). 0.42 차 |
| ⑥ | Table S1 대 p.3 | 에너지 RMSE 0.002–0.008 의 캡션 단위 'meV/atom' 대 본문 "below 8 meV/atom" → eV/atom 이어야 맞는다. HfB2 응력 RMSE 0.63 GPa 는 본문 '0.6 GPa 미만' 을 넘는다 |
| ⑦ | SI p.2 · Fig. S2 · Fig. 3 대 p.2 | 두께 방향을 "y dimension, [101̄0]" 이라 썼으나 Methods 는 y ∥ [1̄21̄0] (AIMD 셀). 같은 시험에 든 Nr.4 의 전선 (= 주기 · 두께 방향) 은 [0001] 이다. Fig. S2 캡션은 MS 를 "molecular dynamics simulations at Zero kelvin" 이라 부른다 |
| ⑧ | p.2 대 SI Fig. S8 | 예비 균열을 본문은 "deleting half monolayer", Fig. S8 은 "one atomic layer removed … following the same pre-crack Model setup" 이라 쓴다 |
| ⑨ | p.10 대 Fig. S7a · SI p.5 대 Fig. S6b | Nr.5 저 Mode-I 면: 본문 (1̄101) · 그림 (1̄100) · 본문 해석은 'prismatic slip'. SI p.5 의 Nr.4 문단은 (101̄0) → (112̄0) → (1̄100) (= Nr.5 순서) 이고 "align with Nr.6" 이라 쓰나, Fig. S6b 의 Nr.4 는 (2̄110) → (1̄100) → (1̄21̄0) |
| ⑩ | SI p.2 Fig. S1 캡션 | DFT phonon "2×1×2 supercells (32 atoms)" — TMB2 는 화학식당 3 원자라 32 는 3 의 배수가 아니다 [카드 산술: 32/3 = 10.67]. 원시 단위포 2×1×2 는 12 원자, 직교 6 원자 셀이면 24 원자 |
| ⑪ | Fig. S4b 대 Table 2 | TiB2 Nr.3 σ∞ 표준편차: 그림 글자 ±0.62 · 표 ±0.63 |
| ⑫ | Fig. S5b 대 캡션 | 'K_c·0.5 < K < K_c·0.8' 인데 0 % 지도는 K_II = 1.78. K_IIc ≈ 1.72 (Fig. S5c 1.74 − 0.02) 보다 크다 |
| ⑬ | p.2 대 Fig. S4 · 산술 | "≈10⁶ atoms (A = L² ≈ 250² nm²)" — 250² nm² × 0.5 nm × 117.8 nm⁻³ ≈ 3.7×10⁶ 원자 [카드 산술]. TiB2 세 예의 외삽 자료는 ≈1.5×10⁴ nm² (≈8.8×10⁵ 원자) 까지만 보인다 [판독 · 쪽 그림]. 어느 계 · 방위에서 250² nm² 를 썼는지 [미확인] |
| ⑭ | p.6 | "reaching up to 30% for HfB2 geometries Nr.1 and Nr.2" — 편차를 K∞ 로 나누면 29.8 · 29.1 %, K^G 로 나누면 42.5 · 41.0 %. 분모를 밝히지 않았다 |
| ⑮ | p.7 · p.11 대 Table 2 | "fall within these experimental ranges" — 18 개 중 7 개만 범위 안 (TiB2 6/6 · ZrB2 0/6 (모두 < 2.2) · HfB2 1/6 (2.89 만 ≥ 2.8)). K^G 도 ZrB2 · HfB2 전부 하한 아래 |
| ⑯ | p.6 | "ZrB2 … marginally exceeds TiB2" (Nr.1) — 2.03 대 1.81 = +12 %. "HfB2 generally … near 2.8" 은 6 방위 중 3 개 (2.74–2.89) 뿐 |
| ⑰ | p.10 | "< 40% Mode-II loading component show diagonal crack propagation along the (1̄101) plane" — 0 % Mode-II (순 Mode-I) 는 곧게 가므로 범위는 10–40 % Mode-II (= 60–90 % Mode-I) |
| ⑱ | SI p.5 대 p.10 | SI 는 큐브코너 압입을 "one of the typical Mode-I opening scenarios" 라 쓰고, 본문은 "a combination of Mode-I (opening) and Mode-II (shearing) stresses" 라 쓴다 |
| ⑲ | Table S2 | DFT TM-TM 종단 relaxed = unrelaxed (ZrB2 2.85 = 2.85 · HfB2 2.70 = 2.70). TiB2 는 3.40 → 2.68 로 0.72 J/m² 이완하는데 두 계만 이완이 0 이다. 옮겨 적기 실수인지 확인 필요 |
| ⑳ | Table 2 대 Fig. 5 인셋 | 외삽 K∞ 가 900 nm² 값보다 큰 칸은 ZrB2 Nr.1 (1.88 → 2.03) · HfB2 Nr.1 (2.50 → 2.75) 둘뿐이다. 다른 7 칸은 외삽이 아래로 간다. 이 두 칸은 K∞/K^G 가 가장 큰 칸 (1.09 · 1.43) 과 겹친다 (HfB2 Nr.2 는 900 nm² 값이 그림에 없다). 외삽 인공물인지 [미확인] |
| ㉑ | Fig. S2b 대 Fig. 5b-3 | HfB2 Nr.3 · ≈800 nm² 의 원 표시 K ≈1.85–1.9 대 900 nm² 개시 ≈2.14 (2.16 − 0.02). 판독 기반 · 원이 무엇을 표시하는지 [미확인] — 확인 필요 |
| ㉒ | SI p.7 | K–σ 곡선의 하락을 "generally within ±0.06 MPa" 라 썼다. K (MPa·√m) 인지 σ (GPa) 인지 단위가 불명 |
| ㉓ | p.3 | 박편을 Thermo Scientific Scios 2 로 만들었다고 쓴 바로 뒤에 "The cross-sectional TEM specimens were prepared using an FEI Quanta 200 3D DBFIB". 두 장비의 역할 (압입 전 · 뒤 시편?) 이 불명 |

**그 밖의 한계 (원문이 인정한 것)**
- 0 K MS · 유한 온도 파괴 없음 (p.11).
- 첫 결합 파단 기준이 lattice trapping 을 무시한다 (p.11).
- 결함 · 입계 · 화학양론 편차가 없다 (p.11).
- 척도식은 보편적이지 않다 (SI p.4).

**[미확인] 로 남긴 것**: MTP level · 컷오프 · 균열판 MV 값 · frame 폭 · 초기 균열 길이 · σ_max 정의 · Fig. 1 육각형 방향 배정 · Fig. 3 · S9 의 계 · TEM 정대축 · 증착 조건 · 미세캔틸레버 시편 조건.

---

## 15. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서) |
|---|---|
| 응력 확대 계수 K | 균열 끝 선형 탄성 특이장의 세기 (MPa·√m). Mode-I = 열림 · II = 미끄럼 · III = 찢음 |
| K_Ic · K_IIc · K_c | 순 Mode-I · 순 Mode-II · 혼합 모드에서 균열 개시 임계 K. 이 논문은 '첫 결합 파단' 으로 판정 |
| K_mix | √(K_I² + K_II²). 모드 비율 a : b (a + b = 100) 로 나눈다 (Eq. 1). 혼합각 ψ = arctan(b/a) |
| K 제어 하중 | 균열 끝을 가운데 둔 바깥 frame 원자를 선형 탄성 해 (여기서는 이방 · Andric & Curtin) 로 옮겨 K 를 정해 주는 원자 단위 하중법 |
| K∞ · σ∞ | 크기별 K_Ic(A) · σ_max(A) 를 역다항식 묶음으로 맞춰 A → ∞ 로 외삽한 값 (Ref. [58]) |
| Griffith K^G | 탄성 에너지 방출률 = 2γ 조건을 이방 탄성 (Stroh 에너지 텐서 Λ̄) 으로 K 에 옮긴 연속체 값 (Eq. 2). 여기서는 unrelaxed γ |
| Stroh 에너지 텐서 Λ̄ | 이방 탄성체에서 K 와 에너지 방출률을 잇는 텐서. G = ½ K·Λ̄⁻¹·K 꼴 |
| relaxed / unrelaxed γ | 새 표면 원자를 이완한 / 이완하지 않은 표면 에너지. 균열 개시의 순간에는 unrelaxed 가 맞다는 관행 |
| lattice trapping | 원자 격자의 불연속 때문에 Griffith 조건을 넘어서도 균열이 일정 구간 멈추는 현상 (본문은 crack trapping 이라고도 씀) |
| T-응력 | 균열 끝 장의 비특이 (균일) 항. T > 0 이면 성장을 늦추고 T < 0 이면 앞당긴다 (SI p.4) |
| MTP | Moment Tensor Potential — 원자 환경의 모멘트 텐서 기저로 만든 선형 매개 MLIP (mlip-2) |
| 외삽 등급 MV | 새 원자 환경이 학습 집합 밖에 있는 정도 (MaxVol 기반). MV > 2 를 학습에 추가 |
| 차폐 (screening) | 예비 균열면 건너 원자 사이 상호작용을 꺼서 균열이 아물지 않게 하는 처리 |
| 체적 변형 지도 | 원자별 국소 부피 변형을 색으로 (압축 파랑 · 인장 빨강) |
| 변위 편차 지도 | 원자 변위에서 선형 탄성 해를 뺀 값 (nm) — 비선형 · 비탄성 영역을 보여 준다 |
| 기저면 · 프리즘면 · 피라미드면 | (0001) · {101̄0}/{112̄0} · {101̄1} (1차)/{112̄2} 등. Miller–Bravais 4 지수 |
| 큐브코너 압입 | 꼭짓점이 날카로운 압자. 낮은 하중에서 반경 균열을 만들어 인성을 견준다 |
| GPA | Geometric Phase Analysis — HRTEM 상의 Bragg 반사 위상에서 변위 · 변형장을 얻는 방법 |
| 미세캔틸레버 굽힘 | FIB 로 깎은 노치 외팔보를 굽혀 K_Ic 를 재는 소형 시험 (LEFM 반경험식) |

---

## 16. 인용 카드에 돌려줄 답 (남의 카드는 고치지 않았다 · 메인이 반영)

- 이 실행에서는 다른 litdb digest 를 볼 수 없다. 이 논문을 인용하거나 이 논문이 인용한 litdb 카드가 있는지는 확인하지 못했다.
- 메인 세션 grep 후보 (이 논문의 참고문헌에 적힌 그대로):
  - Sangiovanni et al., *Acta Mater.* 294 (2025) 121121 [58]
  - Sangiovanni et al., *Phys. Rev. Mater.* 7 (10) (2023) 103601 [57]
  - Andric & Curtin, *Model. Simul. Mat. Sci. Eng.* 27 (1) (2018) 013001 [56]
  - S. Lin et al., *Npj Comput. Mater.* 10 (1) (2024) 67 [28]
  - C. Fuger et al., *Mater. Res. Lett.* 11 (8) (2023) 613–622 [45]
- 이 중 litdb 카드가 있으면 돌려줄 답: 'K∞ 외삽 척도식의 이붕화물 적용 예 — σ∞ 는 맞춤 꼴 의존 · ZrB2 · HfB2 는 실측 하한 아래 (§14 ⑮)'.

---

## 용훈 포메이션 — 트랙별로 이 논문이 닿는 곳

| 트랙 (1저자) | 이 논문이 주는 것 (쪽 · 그림 · 표 · 식 번호) | 우리 쪽 위치 (파일 경로만) | 다음 / 사용자 결정 (권고 한 줄) |
|---|---|---|---|
| ① W_ad (DEM-DFT · 점착 · 1저자 사용자) | 〔γ〕 → 〔K_G〕 변환식 Eq. 2 (p.3) · relaxed 대 unrelaxed γ 의 차 (Table S2 · 이완 0.07–0.80 J/m²) · Griffith 에는 unrelaxed (Table 2 캡션) · K∞/K^G 0.80–1.43 (Table 2) | `kb/projects/wad_*` · `db/properties/adhesion.json` | W_sep · W_ad 를 K 나 G_c 로 옮길 때 relaxed / unrelaxed 와 이방 (Stroh) / 등방 근사를 표지로 단다 — 이 논문 값은 싣지 않는다 |
| ② DEM (입자 파괴 · bonded-particle · 1저자 사용자) | K 는 크기에 거의 평평 · σ_max ∝ L^(−0.48) (Fig. 4c · 카드 산술) · 첫 결합 파단 기준 (Fig. S9 · SI p.7) · K_mix 노름 (Eq. 1) · 혼합 모드 K_c −20 % (Fig. 6 · 7) | `litdb/INDEX_DEM.md` · `comparison_vs_ours_DEM.md` §I | bonded-particle 결합 강도에 원자 단위 σ_max 를 바로 넣지 않는다 (크기 의존). 넣으려면 K (또는 G_c) 기반으로 — 권고 |
| ③ 우리 DFT 기준선 (탄성 · 표면 에너지 · 1저자 사용자) | MLIP 검증 표 꼴 (Table 1 · Table S2 · Fig. S1 · Fig. S3) · 합격선 (격자 0.7 % · 대각 C_ij 10 % · γ '6.5 %') · 0 K C_ij 응력-변형법 (≤ 1 %) | `db/properties/elastic.json` · `litdb/papers/pustorino2025_lpscl_bulk_surface_mechanical_electronic_li_filament.md` · `litdb/our_dft_baseline.md` | UMA 대 우리 DFT 의 같은 꼴 대조표 (격자 · C_ij · γ relaxed/unrelaxed · 종단) 를 균열 MD 전에 만든다 — 사용자 결정 |
| ④ [혁주] LZO 코팅 NCA \| Li₆PS₅Cl 계면 (1저자 혁주 · 사용자 = 계산) | 계면 균열은 원문에 없음. 쓸 수 있는 것은 방법 일부 — 균열면 차폐 (p.2 · Fig. S8) · K 제어 frame (SI p.7) · 결함을 균열 가까이 두면 편향된다는 경고 (p.11 · Ref. [56]) | `kb/projects/hyeokju_lzo_interface_2026_11_16.md` | 이중 재료 계면 균열은 이 절차의 직접 대상이 아니다. 단결정 절차를 그대로 옮기지 않는다 — 권고 |
| ⑤ 우주배터리 (극한 열환경 · 열 사이클 균열 · 1저자 사용자) | 0 K 만 했고 유한 온도 파괴는 하지 않음 (p.11). 유한 온도라면 두께를 L 에 맞먹게 · 응력 ps 평균 (p.11). 학습 자료는 300 · 1200 K AIMD (p.2) | `kb/projects/space_battery_track_2026_11_29.md` | 열 사이클 균열의 근거로 인용하지 않는다 (온도 축이 없다) — 우주 표지 없음 |
| ⑥ CEI (Nd 계면 · 1저자 실험 쪽) | — | — | — |
| ⑦ Ag–C 인터레이어 과제 (균열) | 직접 닿지 않음. 간접적으로 K∞/K^G ≫ 1 이 '균열 끝 소성' 의 지표라는 진단 (p.6 · Ti1−xAlxN ≈3) 만 있다 | — (경로 [미확인]) | Ag · Li 같은 연성 금속의 균열은 이 논문 범위 밖 — 진단 개념만 참고 |

<!-- 끝 보고
slug: lin2025_diboride_mlip_fracture_orientation_mode
크롭 20 장 (본 것 5 / 안 본 것 15)
  - 본 것: 첨부 크롭 Fig. 1–5.
  - 안 본 것: 그림 12 장 (Fig. 6 · 7 · 8 · S1–S9) 은 크롭을 보지 않았다. document 블록의 쪽 그림으로 읽었고 판독마다 '쪽 그림으로 봄 (크롭 아님)' 을 달았다.
  - 표 3 장 (Table 1 · 2 · S2) 은 PDF 글 층으로 읽었다. Table S1 은 크롭이 없어 SI p.1 글 층으로 읽었다.
  - 본문 서술과 어긋난 그림: Fig. 5c-1 인셋 1.92 대 본문 · Fig. 7 의 2.34 (⑤) · Fig. 4c 가 TiB2 Nr.1 만 보이는데 본문은 "across all materials" (§10-12) · Fig. 1 참조 오류 (③).
핵심 값
  - Mode-I 외삽 K∞ 1.74–2.89 MPa·√m · σ∞ 1.61–2.36 GPa (Table 2 · 0 K MTP-MLIP · 6 방위 × 3 계) · K∞/K^G 0.80–1.43.
  - TiB2 Nr.1 크기 계열 K_IC 1.90 → 1.86 · σ_max 5.98 → 3.35 GPa (800 → 9,000 nm² · σ ∝ L^−0.48 카드 산술).
  - TiB2 혼합 모드 (900 nm²): Nr.3 최소 1.84 (20 % I) 대 순 I 2.32 · Nr.6 최소 1.88 (60 %) · 최대 2.38 (10 %). 실험 꺾임 ≈40° (41°) · GPA E_xy ≈5 % · 미세캔틸레버 3.08 ([45]).
원문 내부 불일치 (23 건 · §14). 큰 것:
  - ⑮ '실측 범위 안' 은 18 개 중 7 개뿐.
  - ② 같은 (0001) 면 Nr.1 · Nr.2 의 K^G 가 다름 (기저면 등방이면 같아야 함).
  - ⑤ Fig. 5c-1 대 Fig. 7.
  - ① γ 오차 6.5 % 주장 대 10.1 %.
  - ⑥ Table S1 에너지 단위.
  - ⑩ phonon '32 atoms'.
  - ⑨ Nr.4 · Nr.5 파괴면 표기 혼선.
남은 [미확인]: MTP level · 컷오프와 균열판 MV 값 · σ_max 의 정의 (부피 · 성분) · TEM 정대축 (41° 가 투영각인지) · Fig. 3 · Fig. S9 의 계.
못 한 것
  - Fig. 6 · 7 · 8 · S1–S9 의 크롭 실독 (크기 상한). 판독은 낮은 해상도의 쪽 그림 기반이고, 확대 · 화소 판독을 하지 않았다.
  - Stroh K^G 재계산으로 ② 를 직접 확인하지 못했다.
  - talk 인입 대기열 · 다른 litdb 카드 대조는 메인 세션 몫.
INDEX 행 제안: lin2025_diboride_mlip_fracture_orientation_mode · Lin et al. Acta Mater. 301 (2025) 121568 · TiB2/ZrB2/HfB2 MTP-MLIP K 제어 균열판 (0 K) · Mode-I K∞ 1.74–2.89 · σ∞ 1.61–2.36 · TiB2 혼합 모드 K_c −20 % · 나노압입 ≈40° 꺾임 · 🔨 취성 파괴 · 벽개 · ✅ (절차 본보기 · 값 비교 대상 아님 · 원문 불일치 23 건)
comparison_vs_ours 에 넣을 점: 물성 4 축 표에는 넣지 않는다 (물질이 달라 값 비교 대상이 아님). '🔧 방법 원전' 블록 후보 — MLIP 검증 표 꼴 (Table 1 · S2) · K 제어 균열판 + 크기 외삽 + K∞/K^G 취성 진단 · σ∞ 외삽은 맞춤 꼴 의존이라 인용 금지.
-->
