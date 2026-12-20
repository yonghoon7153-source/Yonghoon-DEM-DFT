<!-- digest 초판 2026-12-21 KST (litdb-curator · N-184 · 정독 NN 223 · 듀엣 세션).
     ① PDF 두 개 = 한 논문: 본문 17 pp `litdb/inbox/kim2026_A1_reewc_main.pdf` (sha256 88ac1b86033fd54cd9826e5b047973e4b3fe5ec5a5a9643728d2ff813b512bd3)
        + SI 23 pp `litdb/inbox/kim2026_A1_reewc_SI.pdf` (sha256 637897f1eaa5822be90709e19424745f2ed8386028b118dfc02f450e7b1f4349).
        텍스트 전문 정독 (본문 서론 · Results 6 절 · Discussion · Methods 6 절 · 참고문헌 80 · SI Note 1–7 · 그림 S1–S11 · 표 S1–S2).
     ② 크롭 62 장 = 그림 24 (본문 13 · SI 11) + 표 5 (Table 1 · S1 세 쪽 묶음 · S2) + 식 13 + 근거 문단 20.
        다시 자름: SI 그림 11 장 전부 (도구가 SI 쪽 폭 전체를 잘라 좌우 여백 최대 790 px · S1 은 쪽 제목 섞임) · 표 3 (tab_1 = 쪽 전체 · tab_S2 = Table S1 끝 13 행 삼킴 · tab_S1 = 다섯 쪽 중 첫 쪽만) → 손 크롭.
        전부 열어 봄. 값을 읽은 그림 (`Fig. 2`–`7` · `9` · `11`–`13` · `Fig. S3` · `S4` · `S7` · `S8` · `S10` · `S11`) 은 원해상도 · `Fig. 4` 는 PDF 300 dpi 확대로 두 번 · `Fig. 5c` 는 내장 래스터 원본 (1750×980) 확대로 두 번 판독.
     ③ 텍스트층 함정: 수식 기호가 전용 글꼴이라 추출 텍스트에서 − · ≈ · ∑ 가 빠지거나 'ð1Þ' 꼴로 깨진다 — 식은 크롭 그림으로만 읽음 (`eq_6` 부호 판정도 그림으로).
     ④ 1저자 메모 (`A1. 출처와 자료 상태.txt`): 출판본 · SI 확보 · **Zenodo 결과 CSV 묶음 미확보** · 5.5 GB 궤적 · 학습 자료 제외 → 그림 값은 전부 [판독] 이고 CSV 로 대조하지 못했다.
     ⑤ 1저자 요청 (12-18): "dft, dem 잘 분류해서 써줘" → 이 논문은 **MLIP 방법론 (DFT 트랙)** 이다 · DEM 쪽은 §11 한 절 (넘어갈 것 0). -->

# An efficient forgetting-aware fine-tuning framework for pretrained universal machine-learning interatomic potentials — Kim, Lee et al. (*npj Comput. Mater.* 12, 26 (2026))

> slug `kim2026_reewc_forgetting_aware_finetuning_sevennet_umlip_lpscl` · DOI `10.1038/s41524-025-01895-w` · type `MLIP 방법론 (사전학습 SevenNet-0 미세조정 · Replay + EWC = reEWC) + DFT 기준 (VASP PBE AIMD · 단일점) + MLIP-MD (LAMMPS) — 실험 0` · PDF `litdb/inbox/kim2026_A1_reewc_main.pdf` (본문 17 pp · 그림 13 · 표 1 · 식 13) + `litdb/inbox/kim2026_A1_reewc_SI.pdf` (SI 23 pp · Note 1–7 · 그림 S1–S11 · 표 S1–S2) · digested `2026-12-21` · status ✅ · 태그 **[외부 · methods · MLIP 미세조정 · catastrophic forgetting · argyrodite 시험셋 126 + 비-argyrodite 9 · DFT 트랙 J 축 · DEM 0]**

> elements: Li, P, S, Cl, Br, I, As, Sb, Si, Ge, Sn, O, N, H, B, Y, Al, Ti, Zr, La
> methods: MLIP, fine-tuning, EWC, experience replay, AIMD, MD, DFT
> 🔗 **관련**: `wang2026_umlff_review_softening_forgetting_longrange` (이 논문을 `Fig. 5` 로 2 차 인용 · 대조 §12) · `tompa2026_finetuning_mlip_foundation_strategies` (같은 Li₆PS₅Cl 표적 · MACE 7 전략 · replay 결론 같은 방향 · 인용 안 됨) · `alghamdi2026_finetuning_strategies_li_diffusion_mace` (미세조정 ↔ D · MPtrj replay · 인용 안 됨) · `liu2026_finetuning_umlip_tutorial` (MACE 미세조정 실무 · 인용 안 됨) · `wang2025_pretrained_deep_potential_sulfide_sse` (ref 46 · '황화물 SE 의 심한 PES 연화' 근거로 인용됨) · `park2024_sevennet_parallel_gnn_md` (ref 21 · SevenNet 원전) · `chang2026_performance_based_mlip_selection_sse` (argyrodite 사전학습 MLIP 벤치 · SevenNet 포함 · 인용 안 됨) · `zhang2026_minimum_abinitio_data_mlip_mace_finetune_nep_distill` (적은 라벨 미세조정) · `yoo2026_jet_mlips_radial_tabulation_kernel_fusion_equivariant_md` (SevenNet 추론 가속)

> **저자**: **Jisu Kim**† (1) · **Jiho Lee**† (1) · Sangmin Oh (1) · Yutack Park (1) · Seungwoo Hwang (1) · **Seungwu Han** (1, 2) · **Sungwoo Kang\*** (3, 4) · **Youngho Kang\*** (5) — 1 서울대 재료공학부 · 2 고등과학원 AI · 자연과학 센터 · 3 KIST 계산과학연구센터 · 4 UST KIST 스쿨 · 5 인천대 신소재공학과. † 공동 1저자 · 교신 S. Kang · Y. Kang. 기여: J.K. = SevenNet-reEWC 구현 (S.O. = Replay) · Y.P. = 리팩터 · J.K. · J.L. = MLIP 학습 · 계산.
>
> **서지 (본문 p1 · p16 대조 — 브리프 서지와 차이 없음)**: *npj Computational Materials* **12**, **26** (2026) · Article · 접수 2025-07-01 · 수리 2025-11-24 · © 2025 · **CC BY-NC-ND 4.0**. 데이터 Zenodo `10.5281/zenodo.15686940` · 코드 `github.com/kskjs1203/SevenNet-reEWC`. 기금 NRF RS-2024-00407995 · RS-2024-00450102 · 계산 KISTI KSC-2025-CRE-0110 · KIAS CAC. 참고문헌 80.
>
> **구성**: 서론 · Results (기술 배경 · LPSC 미세조정 · 망각 거동 · Li SSE PES 평가 · 동적 물성) · Discussion (Table 1 · PCA · 순차 · 다른 아키텍처 · 교환상관 호환 · 미세조정 자료 선택 · 다표적 · 사전학습 손실 진단 · 결론) · Methods (EWC 이론 · 미세조정 · MD 계산 · 시험 구조 생성 · 확산 · WMAE) / SI = Note 1 Li-focused Replay 셋 · 2 Vanilla 경화 · 3 계산 비용 · 4 순차 미세조정 · 5 MACE 꼴 · 6 다표적 · 7 사전학습 손실 진단 · 그림 S1–S11 · 표 S1 (126 시험 조성) · S2 (비용).
>
> **본 digest 에서 실제로 본 그림**: 24 장 전부 (`Fig. 1`–`Fig. 13` · `Fig. S1`–`Fig. S11`) + 표 5 장 크롭 + 식 13 + 문단 20. **SI 누락 없음** (본문이 가리키는 Note 1–7 · 그림 S1–S11 · 표 S1–S2 가 SI 에 다 있다). 못 본 것 = Zenodo 결과 CSV · 궤적 (1저자 메모대로 미확보).

---

## 0. 이 digest 를 읽는 법 — DFT 트랙 / DEM 트랙 나눔 (먼저)

| 부분 | 어느 트랙 | 절 |
|---|---|---|
| 사전학습 MLIP (SevenNet-0 · MPtrj) 를 Li₆PS₅Cl AIMD 1000 구조로 미세조정하는 네 방법 (Vanilla · Replay · EWC · reEWC) 의 망각 · 학습 · 파라미터 이동 | **DFT** (MLIP 방법론 · comparison J 축) | §3a · §5.1–5.2 · §8a |
| argyrodite 126 + 비-argyrodite 9 AIMD 시험셋의 E/F 오차 · 연화 척도 | **DFT** (J 축 · 우리 committee 의 SevenNet-0 대조) | §3b · §5.3 |
| MLIP-MD Li 확산 (800–1200 K · 45 + 9 계) · 준용융 · Li₃N 붕괴 | **DFT** (이온전도 A 축과 닿지만 **방법 판정만** — 값은 A 축에 안 넣음) | §3c · §5.4 |
| 순차 · 다른 아키텍처 · 다표적 · 사전학습 손실 진단 · 비용 | **DFT** (J 축) | §3d · §5.5 |
| 입자 · 접촉 · 압밀 · 기공 | **DEM** — **넘어갈 것 0** | **§11** 한 곳 |

- **이 논문은 물성 논문이 아니다.** 보고량은 '미세조정 방법이 사전학습 지식을 얼마나 지키나' 이고, 확산 · 준용융은 그 판정 도구다. 모든 기준 DFT 는 MP 설정 PBE (교환상관 같음 · p10 `txt_p10_xc_compatibility.png`).
- **'손실 (total loss)' 은 단위가 섞인 수의 합이다**: E_RMSE (eV/atom) + F_RMSE (eV/Å) + 0.01 × S_RMSE (kbar) (`Fig. 2` 캡션 · a.u.). 서로 다른 그림의 손실끼리만 견준다.
- **확산은 800 · 1000 · 1200 K 만** (`Fig. 6` · Methods p14). 상온 · 활성화 에너지 0.
- 숫자 표지: **인쇄** = 원문 글 · 표 · 그림 안 인쇄 라벨 · **[판독]** = 그림 읽음 (축 눈금 비례 · 두 번 읽어 맞춤) · **[카드 산술]** = 이 카드가 원문 값으로 계산 · **[미확인]** = 원문으로 닫지 못함.

---

## 1. 한 줄 요약

SevenNet-0 (MPtrj 사전학습 · 2024-07-11 판) 을 Li₆PS₅Cl 52 원자 AIMD 1000 구조 (600 · 1000 K) 로 미세조정할 때, **Experience Replay (MPtrj 무작위 10 % 를 미니배치로 번갈아 학습) 와 EWC (대각 Fisher 정보로 중요한 파라미터 이탈 벌점 · λ 10⁵–10⁶) 를 합친 reEWC 가** 표적 손실은 Vanilla 와 같은 수준으로 낮추면서 **사전학습 표본 (sMPtrj) 손실을 SevenNet-0 수준 (0.58 대 ≈ 0.57 [판독]) 으로 지키고** (`Fig. 2a` · p13 인쇄 0.58), argyrodite 126 조성 · 비-argyrodite 9 계로 개선을 옮기며 (argyrodite E MAE 중앙값 ≈ 0.028 → 0.006 eV/atom [판독] · `Fig. 4a`), MLIP-MD Li 확산 오차를 **argyrodite MPE/MAPE 24/26 % → −5/11 %, 비-argyrodite 18/33 % → 0/17 %** (`Fig. 6` 인쇄 라벨) 로 줄인다 — Vanilla 는 비-argyrodite 50/57 % 로 망가지고 Li₃N 에서 N 확산 · 1 Å 근처 Li–Li 결합 같은 비물리 MD 를 낸다 (`Fig. 9`). 비용은 Replay 탓에 학습 시간 · 메모리 ≈ 2 배 (`Table S2` 27 대 12 s/epoch · 7008 대 3378 MiB) + FIM 한 번 ≈ 40 A100-h (p13).

---

## 2. 메타 / 동기 / 질문

- **동기 (p2–3)**: 사전학습 MLIP 는 평형 근처 구조 위주로 학습돼 고에너지 구조에서 PES 를 '연화' (E · F 과소) 한다 (ref 31 · 32) → 결함 · 이동 · 진동이 틀린다. 미세조정이 처방인데, 하면 **catastrophic forgetting** 으로 일반성을 잃는다 (DMC 로 미세조정하니 고리형 탄산염이 나빠진 선례 · ref 30). 사전학습 자료로 처음부터 다시 학습하는 것은 비싸다 → '적은 자료로 · 일반성을 지키며' 미세조정하는 방법이 필요.
- **틀 (p3)**: 기계학습의 망각 방지 세 부류 = 규제 (EWC · SI) · Experience Replay · 구조 변경 (하위망 추가). MD 는 힘 계산을 많이 하므로 모델을 키우는 구조 변경은 배제. 선행 (Eckhoff & Reiher · ref 43) 은 Replay + SI 꼴 규제를 얕은 망 · 손 서술자 MLIP 에 적용 — 보편 MLIP 에는 SI 규제의 한계 (ref 44 · 45) 때문에 실용적이지 않을 수 있다고 봄.
- **질문**: ① Replay · EWC · 둘을 합친 reEWC 가 망각을 막으면서 표적을 배우나 ② LPSC 하나로 미세조정한 지식이 다른 argyrodite · 다른 화학 Li SSE 로 옮겨 가나 ③ 그 결과가 실제 MD (Li 확산 · 골격 붕괴) 에서도 맞나 ④ 각 방법이 어디서 실패하나 (Replay 의 비물리 MD · EWC 의 에너지 오차).

---

## 3. 핵심 수치 총정리 ★

### 3a. 미세조정 자체 — 학습 · 망각 · 파라미터 이동 (`Fig. 2` · `Fig. 3` · p4–5 · p13)

| 양 (400 epoch 끝) | SevenNet-0 | Vanilla | Layer freezing | Lower LR | Replay | EWC | reEWC | 위치 · 표지 |
|---|---|---|---|---|---|---|---|---|
| sMPtrj 총손실 (a.u.) | ≈ 0.57–0.58 | ≈ 1.21 | ≈ 1.00 | ≈ 0.99 | ≈ 0.68 | **0.87** | **0.58** | `Fig. 2a` [판독] · EWC · reEWC 는 p13 인쇄 (`txt_p13_smptrj_losses_087_058.png`) |
| LPSC 검증 총손실 (a.u.) | ≈ 0.32 | ≈ 0.04–0.05 | ≈ 0.16 | ≈ 0.06 | ≈ 0.05–0.06 | ≈ 0.09 | ≈ 0.09 | `Fig. 2a` 점선 [판독 · 내장 래스터 원본 3 배 확대로 다시 읽음 · 표식이 겹쳐 ±0.01] · EWC · reEWC '< 0.1' 은 p13 인쇄 · `Fig. 3` 의 random Replay 0.049 · reEWC 0.085 [판독] 와 같은 자릿수 |
| SevenNet-0 로부터 파라미터 MAD (a.u.) | 0 | ≈ 0.108 | ≈ 0.001 | ≈ 0.042 | ≈ 0.104 | ≈ 0.034 | ≈ 0.056 | `Fig. 2b` [판독] |

- EWC · reEWC 의 검증 총손실 < 0.1 = RMSE ≈ **1 meV/atom (E) · 70 meV/Å (F) · 1.5 kbar (S)** (p13 인쇄 · `txt_p13_lambda_choice.png`).
- **λ**: EWC **10⁶** · reEWC **10⁵** (p13 인쇄). `Fig. S11` [판독]: EWC λ 10⁵ / 10⁶ / 10⁷ → 미세조정 손실 ≈ 0.066 / 0.092 / 0.11 · sMPtrj (10⁶) ≈ 0.87 · (10⁷) ≈ 0.79 (10⁵ 막대는 범례에 가림) · reEWC λ 10⁵ / 10⁶ / 10⁷ → 미세조정 ≈ 0.084 / 0.106 / 0.128 · sMPtrj 셋 다 ≈ 0.58. 판정 문턱 0.09 (SI 캡션 인쇄). 권장 출발 λ = 10⁵–10⁶ (p13).
- **파라미터 잡음 실험 (`Fig. 2c` · 식 (3))**: 손실 보존비 = L(SevenNet-0)/L(섭동). 무작위 잡음 10⁻² ≈ 0.93 · 10⁻¹ ≈ 0.24 · 10⁰ ≈ 0.00 / FIM 인지 잡음 ((F+λI)⁻¹ 비례 · 같은 총 크기) 10⁻¹ 까지 1.00 · 10⁰ ≈ 0.77 [판독]. 파라미터 값 범위 [−10, 10] (inset · p5 인쇄).
- **Li-focused Replay 셋 (`Fig. 3` · SI Note 1)**: sMPtrj 손실 Replay-Li ≈ **1.33** · Replay-random ≈ 0.68 · reEWC-Li ≈ 0.67 · reEWC-random ≈ 0.58 · LPSC 손실 ≈ 0.044 · 0.049 · 0.077 · 0.085 [판독] → **좁은 Replay 셋이면 Replay 단독은 망각 (≈ 2 배) · reEWC 는 거의 안 늘어남**.
- 미세조정 자료: LPSC 단위세포 **52 원자** · 50 % Cl@4c · NVT Nosé–Hoover · 2 fs · **600 · 1000 K 각 100 ps** · 200 fs 간격 온도당 500 → **1000 구조** · 학습 : 검증 = 9 : 1 (p4 · p12 인쇄 · `txt_p4_ft_dataset_replay_10pct.png`). Replay 셋 = MPtrj 무작위 **10 %** · sMPtrj 시험셋 = MPtrj 무작위 **10 %** (p4 · `Fig. 1c` 그림 안 라벨 1.6 M → 0.16 M).
- FIM: Huber 손실 < **0.000726** 인 **1,154,095** 구조 (p13 인쇄) [카드 산술: 1.6 M 의 ≈ 72 % · 1.6 M 은 `Fig. 1c` 의 반올림 라벨] · A100 (80 GB) 10 장 **4 h 15 min** ≈ 40 GPU-h (p13) · 한 번 계산해 모든 EWC · reEWC 에 재사용.

### 3b. E/F 오차 · 연화 척도 (`Fig. 4` · `Fig. 5` · `Fig. S2`–`S4` · p5–7)

중앙값 (흰 점) [판독 · 300 dpi 확대 두 번 · 두 번 차이 ≤ 0.002 / 0.005]

| 시험셋 · 양 | SevenNet-0 | Vanilla | Replay | EWC | reEWC |
|---|---|---|---|---|---|
| argyrodite 126 · E MAE (eV/atom) | 0.028 | 0.042 | 0.021 | 0.022 | **0.006** |
| argyrodite · E 연화 척도 | 0.875 | 0.99 | 0.965 | 0.99 | 0.99 |
| argyrodite · F MAE (eV/Å) | 0.166 | 0.18 | 0.126 | 0.125 | **0.114** |
| argyrodite · F 연화 척도 | 0.888 | 0.88 | 0.935 | 1.00 | 0.986 |
| 비-argyrodite 9 · E MAE (eV/atom) | 0.018 | **0.16** | 0.011 | 0.043 | **0.007** |
| 비-argyrodite · E 연화 척도 | 0.938 | 0.99 | 0.948 | 0.965 | 0.957 |
| 비-argyrodite · F MAE (eV/Å) | 0.160 | **0.267** | 0.152 | 0.194 | **0.137** |
| 비-argyrodite · F 연화 척도 | 0.909 | 0.98 | 0.967 | 0.998 | 0.986 |

- 연화 척도 = MLIP 대 DFT 산점의 선형 맞춤 기울기 (< 1 연화 · > 1 경화 · `Fig. S2` · p6). 예: SevenNet-0 on Li₆.₂₅As₀.₂₅Ge₀.₂₅P₀.₂₅Sb₀.₂₅S₅Cl₀.₂₅I₀.₇₅ = **E 0.861 · F 0.880** (`Fig. S2` 인쇄 라벨).
- **P 비율과 이전 (`Fig. 5a` · 힘 MAE 차 FT − SevenNet-0 · eV/Å)** [판독]: P 비율 1.0 → Vanilla ≈ −0.162 · Replay ≈ −0.155 · EWC ≈ −0.132 · reEWC ≈ −0.135 / P 0 → Vanilla **≈ +0.041** · Replay ≈ −0.023 · EWC ≈ −0.025 · reEWC ≈ **−0.040**. ⚠ P 비율 1.0 은 시험셋에 **한 조성** (Li₆PS₅Cl · Cl4 · 50 % = 미세조정 조성 · 무질서 그대로 · `Table S1`) 이라 막대 없음 — §10-⑦.
- **Cl 비율 (`Fig. S3`)**: Vanilla 0.75 / 0.5 / 0.25 / 0 에서 ≈ +0.028 / +0.020 / −0.001 / +0.014 · reEWC ≈ −0.045 / −0.048 / −0.058 / −0.054 [판독] — 약한 상관 (저자). 축에 Cl 1.0 점이 없다 (§10-⑥).
- **비-argyrodite 9 계 (`Fig. 5b,c`)** [판독 · `Fig. 5c` 는 원본 래스터 확대]:

| 계 | ΔE MAE (eV/atom) V / R / E / reEWC | ΔF MAE (eV/Å) V / R / E / reEWC |
|---|---|---|
| LGPS | −0.020 / −0.026 / −0.027 / −0.026 | −0.055 / **−0.095** / −0.051 / −0.088 |
| LPS (Li₇P₃S₁₁) | +0.013 / −0.020 / −0.018 / −0.019 | −0.058 / −0.062 / −0.056 / −0.068 |
| LYC | +0.144 / ≈ 0 / +0.010 / −0.015 | +0.021 / −0.030 / −0.015 / −0.030 |
| LYB | +0.098 / ≈ 0 / +0.026 / −0.005 | +0.047 / −0.008 / +0.009 / −0.017 |
| LiBH₄ | +0.198 / ≈ 0 / +0.044 / −0.007 | +0.131 / +0.013 / +0.034 / ≈ 0 |
| Li₃N | +0.286 / ≈ 0 / +0.074 / −0.008 | +0.244 / ≈ 0 / +0.017 / +0.012 |
| LSN (Li₉S₃N) | +0.103 / ≈ 0 / +0.064 / +0.004 | +0.306 / **+0.073** / +0.081 / −0.013 |
| LATP | +0.276 / ≈ 0 / +0.014 / ≈ 0 | +0.318 / +0.008 / **+0.113** / −0.004 |
| LLZO | +0.265 / ≈ 0 / **+0.102** / +0.004 | +0.163 / +0.004 / +0.071 / ≈ 0 |

  → PS₄ 를 가진 LGPS · LPS 만 뚜렷이 좋아짐 (저자 p7) · EWC 는 질화물 · 산화물에서 E 가 크게 나빠짐 (원자 에너지 상수 이동 · ref 70) · ⚠ 저자 문장 *"force MAEs of the EWC-tuned MLIP still remain low within 0.1 eV/Å"* 와 달리 **LATP EWC ≈ +0.113** (§10-③).
- **원소별 (`Fig. S4` · 힘 MAE 차)** [판독]: argyrodite 에서 Vanilla 는 Sb ≈ +0.40 · Sn ≈ +0.41 · Si ≈ +0.28 · Ge ≈ +0.23 · As ≈ +0.12 · S\* ≈ +0.04 로 나빠지고 P\* 는 네 방법 모두 ≈ −0.28 (표적 원소). 비-argyrodite **N: Vanilla ≈ +0.42 · Replay ≈ +0.07 · EWC ≈ +0.15 · reEWC ≈ +0.10** · O: Vanilla ≈ +0.26 · EWC ≈ +0.08 · reEWC ≈ 0 → 저자 *"reEWC enhances accuracy across nearly all elements"* 의 예외 = N (§10-⑯).

### 3c. MLIP-MD — Li 확산 · 준용융 · Li₃N (`Fig. 6`–`9` · `Fig. S6`–`S7` · `Fig. S10` · p7–9)

| 계 · 양 | SevenNet-0 | Vanilla | Replay | EWC | reEWC | 위치 |
|---|---|---|---|---|---|---|
| argyrodite 45 · D MPE / MAPE | **24 / 26 %** | −10 / 13 % | 0 / 11 % | −10 / 13 % | **−5 / 11 %** | `Fig. 6a–e` 인쇄 라벨 |
| 비-argyrodite 9 · D MPE / MAPE | **18 / 33 %** | **50 / 57 %** | 25 / 32 % | 2 / 21 % | **0 / 17 %** | `Fig. 6f–j` 인쇄 라벨 |
| argyrodite · 준용융 WMAE | 0.045 | 0.027 | 0.040 | 0.016 | **0.015** | `Fig. 7a–e` 인쇄 라벨 |
| 비-argyrodite · 준용융 WMAE | 0.023 | 0.044 | 0.017 | 0.014 | **0.014** | `Fig. 7f–j` 인쇄 라벨 |

- D: 800 · 1000 · 1200 K · NVT 100 ps · 초기 속도 다른 독립 MD **5 개** 평균 (오차 막대 = 표준편차) · 시간 평균 MSD (식 (10)) · Einstein (식 (11)) · **MSD < 4.5 Å² 와 총시간 70 % 뒤는 맞춤에서 뺌** (p14 · He 2018 ref 63 규약). MPE 부호 규약은 글로 정의 안 됨 — 색 막대 'Error (%)' 와 '과대 = +' 서술 (p7) 로 보아 (MLIP − DFT)/DFT [카드 판단].
- 준용융 판정: **모든 비-Li 이온** 의 MSD 속도 > **0.36 Å²/ps** (100 ps 안 2 · 3 번째 이웃 자리) · 1000 · 1200 K 각 5 MD (p8 · `txt_p8_quasi_melting_criterion.png`) [카드 산술: 0.36 × 100 = 36 Å² → RMS ≈ 6 Å]. WMAE 가중 w = ln(N + 1) (식 (12) · (13)).
- argyrodite 45 계 1200 K AIMD 에서 MS₄ 붕괴 **19 계** (SI Note 2 · `Fig. S6a` 붉은 틀 19 — 세어 맞춤). Vanilla 는 붕괴 계에서 S 힘 경화 · 안 붕괴 계에서 약한 연화.
- **Li₆As₀.₇₅Sb₀.₂₅S₅Br₀.₅I₀.₅ (`Fig. 8`)**: 1200 K AIMD 는 100 ps 뒤 AsS₄ · SbS₄ 가 흐트러짐 · Vanilla MD 는 골격 유지 · reEWC 는 재현. S 원자 에너지 기울기 **Vanilla 1.20 · reEWC 0.97** · S 힘 기울기 **Vanilla 0.95 · reEWC 0.99** (그림 안 인쇄 라벨) — 원자 에너지 기준은 **이 조성만으로 800–1500 K 미세조정한 다른 MLIP** (DFT 는 원자 에너지를 못 준다 · p8).
- 같은 계 As · Sb (`Fig. S7` 인쇄 라벨): 원자 에너지 MAE (eV) SevenNet-0 0.08 / 0.13 · Vanilla 0.13 / 0.20 · reEWC 0.08 / 0.13 · 힘 기울기 SevenNet-0 0.90 / 0.93 · **Vanilla 0.70 / 0.81** · reEWC 0.95 / 0.97.
- **Li₃N (`Fig. 9`)**: Vanilla MD 는 1200 K 에서 N 이 확산 (N MSD 100 ps ≈ 265 Å² [판독] · DFT ≈ 0) · Li–Li RDF 에 ≈ 0.85 Å 봉우리 (Replay 가 가장 큼 · Vanilla 작음 [판독] · 캡션 '≈ 1 Å') · MD 궤적에서 뽑은 50 구조 (2 ps 간격) 의 DFT 단일점 상대 에너지: Replay 궤적에서 DFT ≈ 0.2–0.5 eV/atom 로 튀는데 MLIP 는 ≈ 0.2 로 평평 [판독] → Replay 모델이 짧은 Li–Li 구조를 DFT 보다 선호 · EWC · reEWC 는 DFT 와 겹침.
- **미세조정 자료 선택 (`Fig. S10`)** — Li₆PS₅I 600 K 만으로 미세조정 (LPSI) 대 LPSC: 1200 K 45 계 Li 힘 MAE (eV/Å) LPSC/LPSI Vanilla ≈ 0.106/0.100 · Replay ≈ 0.090/0.095 · EWC ≈ 0.100/0.103 · reEWC ≈ 0.089/0.100 · Li 힘 기울기 LPSC ≈ 0.975 / 0.983 / 0.999 / 1.003 · LPSI ≈ 1.004 / 1.009 / 1.013 / 1.027 [판독] · D(1200 K) MPE LPSC −12 / 4 / −8 / −4 % · LPSI −15 / −0 / −14 / −5 % (인쇄 라벨).

### 3d. 비용 · 순차 · 아키텍처 · 다표적 · 진단 (`Table 1` · `Table S2` · `Fig. 10`–`13` · `Fig. S8`–`S9` · SI Note 3–7)

- **비용 (`Table S2` · A100 1 장 · LPSC 900 구조)**: s/epoch Vanilla **12** · EWC **13** · Replay **26** · reEWC **27** · 최대 GPU 메모리 (MiB) 3378 · 3394 · 6998 · 7008. [카드 산술] 400 epoch → Vanilla ≈ 1.3 h · reEWC ≈ 3.0 h · **FIM 한 번 ≈ 40 A100-h ≈ reEWC 미세조정 13 번 값** (재사용하면 상각).
- **PCA (`Fig. 10`)** [판독 · PC 좌표]: SevenNet-0 (−22, −10) → Vanilla 끝 (≈ 108, −36) · Replay (≈ 33, 82) · EWC (≈ −43, −37) · reEWC (≈ −57, 0) — reEWC 는 EWC 처럼 가까이 머물며 방향만 Replay 쪽으로 틂 (저자 해석).
- **순차 미세조정 (`Fig. S8` · SI Note 4)** [판독]: 0 단계 sMPtrj ≈ 0.57 · LPSC ≈ 0.32 · DMC ≈ 0.445 → 1 단계 (LPSC reEWC) LPSC ≈ 0.085 → 2 단계 DMC: reEWC (FIM · Replay 갱신) sMPtrj ≈ 0.61 · LPSC ≈ 0.10 · DMC ≈ 0.14 / Vanilla sMPtrj **> 1.25 (축 밖)** · LPSC ≈ 0.57 · DMC ≈ 0.085 / reEWC (FIM 안 갱신 · λ 10⁴) sMPtrj ≈ 0.67 · LPSC ≈ 0.11 · DMC ≈ 0.115.
- **MACE 꼴 (`Fig. 11` · SI Note 5)**: SevenNet 코드 안에 MACE 구성 재구현 · 상호작용 층 4 · 학습 가중치 **149,816** · lmax 1 / 3 · ν = 3 · MPF **168,921** 구조 · 300 epoch · Adam 0.001 · ReduceLROnPlateau · 사전학습 MAE **0.044 eV/atom · 0.096 eV/Å · 6.02 kbar** (M3GNet 0.035 · 0.072 · 4.10 인용) (SI 인쇄). 총손실 [판독]: 사전학습 MPF ≈ 4.0 · LPSC ≈ 0.73 → Vanilla MPF **1.16 × 10¹² a.u.** (인쇄 · 축 위 10 에서 자름) · LPSC ≈ 0.11 → reEWC MPF ≈ 3.4 · LPSC ≈ 0.29.
- **다표적 (`Fig. 12` · SI Note 6 · LPSC + DMC 360 원자 + AFS 슬랩 108 구조)** [판독]: Vanilla — LPSC 만: sMPtrj ≈ 1.21 · DMC ≈ 0.81 · AFS ≈ 0.57 / 다표적: sMPtrj ≈ **1.46** · LPSC ≈ 0.03 · DMC ≈ 0.045 · AFS ≈ 0.045. reEWC — LPSC 만: sMPtrj ≈ 0.58 · LPSC ≈ 0.077 · DMC ≈ 0.39 · AFS ≈ 0.31 / 다표적: sMPtrj ≈ 0.59 · LPSC ≈ 0.085 · DMC ≈ 0.13 · AFS ≈ 0.10.
- **사전학습 손실 진단 (`Fig. 13` · SI Note 7 · 800 · 1200 K AIMD 자료)** [판독]: SevenNet-0 표적 손실 LPS ≈ 0.71 · LPSC ≈ 0.32 · LLZO ≈ 0.21 / 미세조정 후 sMPtrj 손실 (V / R / E / reEWC) LPS ≈ 2.13 / 0.69 / 1.03 / 0.59 · LPSC ≈ 1.37 / 0.69 / 0.92 / 0.58 · LLZO ≈ 0.94 / 0.63 / 0.70 / 0.58 / 표적 검증 손실 LPS ≈ 0.20 / 0.22 / 0.32 / 0.29 · LPSC ≈ 0.044 / 0.055 / 0.090 / 0.085 · LLZO ≈ 0.030 / 0.042 / 0.070 / 0.065.
- **Table 1 (저자 종합 · 인쇄)**: 망각 방지 Poor / Moderate (Replay 셋 의존) / Good / Excellent · 표적 정확도 넷 다 Excellent · 일반성 (MD 안정) Poor / Moderate (불안정 이상치) / Good / Excellent · 비용 ×1 / ×2 / ×1 / ×2 (Vanilla / Replay / EWC / reEWC).

---

## 4. 재료 & 방법 — 우리가 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 모델 · 자료 (p4 · p12–13 · `Fig. 1` · `Fig. S1`)
- 사전학습: **SevenNet-0 (2024-07-11 판 · ref 54 GitHub)** · MPtrj (ref 22) 학습. 다표적 · 순차는 같은 체크포인트에서 출발.
- 표적: LPSC 단위세포 Li₂₄P₄S₂₀Cl₄ (52 원자) · 4a/4c 에 Cl 2 개씩 (50 % Cl@4c) · AIMD 600 · 1000 K 각 100 ps → 1000 구조 · 9 : 1.
- Replay 셋 = MPtrj 무작위 10 % (`Fig. 1c` 0.16 M) · Li-focused 판 = Li 포함 · 띠틈 ≥ 2 eV · H 와 V · Cr · Mn · Fe · Co · Ni · Cu 뺌 (SI Note 1 · ⚠ 인용 [1] 이 거르기 원전과 안 맞음 §10-⑨).
- 시험: sMPtrj (MPtrj 무작위 10 %) · argyrodite Li₂₄₊ₓM₄S₂₀X₄ 126 조성 (금속 조합 126 개 각 하나 · 할로겐 조합 15 개 · 무질서 0/25/50/75/100 % 에 26/25/25/25/25 · `Table S1` 을 세어 맞춤 [카드 산술]) · 1890 = 126 × 15 [카드 산술] · 비-argyrodite 9 (LLZO · LATP · LGPS · LPS · LYC · LYB · Li₃N · LSN · LiBH₄). 확산은 그중 45 조성 (무질서 수준마다 9 · `Table S1` 'O' 45 [카드 산술]) + 비-argyrodite 9.
- 부분 점유 계 (LLZO · LATP · LGPS · LYC · LYB): 배열 50 개 → SevenNet-0 에너지 낮은 10 개 → DFT 최저 하나 (p14). argyrodite 초과 Li 는 48h · 16e 에 무작위 (p14).

### 4b. DFT 설정 (Methods p13–14)
- VASP · PAW · PBE · **MPtrj 와 같은 설정** (컷오프 · k 는 수렴 기준 10 meV/atom · 0.02 eV/Å · 10 kbar 로 정했다고만 · **값 미기재** [미확인]). 이완 힘 < 0.04 eV/Å · 입방 argyrodite · LLZO 는 입방 셀 유지.
- AIMD: Γ 점 · NVT Nosé–Hoover · 2 fs (LiBH₄ 1 fs) · 100 ps · 시험셋은 300 → 1200 K 승온 · 200 fs 간격 500 구조 (p6). 셀 ≈ 10 Å (MLIP-MD 도 · p14).

### 4c. 미세조정 학습 (p12–13 · 식 (8) · (9))
- Adam · 400 epoch · 코사인 담금질 + 선형 예열: 0 → **1 × 10⁻⁴** (50 epoch) → 0 (150 epoch) 를 **두 번** (p13 · Lower LR 은 1/10). Huber δ = 0.01 · 손실 = E/N + λ_F F + λ_S S (λ_F 1 · λ_S 0.01).
- Replay 구현: 한 반복 = 미세조정 미니배치로 갱신 1 번 + 같은 크기 Replay 미니배치로 갱신 1 번 · epoch = 미세조정 자료 한 바퀴 (p4). [카드 산술] epoch 마다 Replay 900 구조 → 400 epoch 동안 ≈ 36 만 번 뽑음 ≈ Replay 셋 0.16 M 의 ≈ 2.3 바퀴 (미니배치 크기 같고 겹침 없다고 가정).
- reEWC = Replay 미니배치 과정 + 두 갱신 모두 EWC 벌점 (p4).
- layer freezing: 출력 블록만 갱신 · 합성곱 층 고정 (p4).

### 4d. EWC 식 (`eq_1` · `eq_2` · `eq_4`–`eq_7` · Methods p11–12)
- F_i = (1/N) Σ_{x∈D_pre} (∂L(θ;x)/∂θ_i)² at θ_pre (식 (1)) · L_w/EWC = L_FT + (λ/2) Σ F_i (θ_i − θ_i,pre)² (식 (2)).
- 유도: 베이즈 사후 (식 (4)) → 음의 로그 사후 (식 (5)) → log p(θ|D_pre) 2 차 전개 (식 (6) · ⚠ 부호 §10-①) → 헤세를 FIM 으로 근사 (식 (7)) → 대각만 · 기댓값을 경험 평균으로 · 로그 우도를 손실로 바꿈.

### 4e. MD · 확산 (p14 · 식 (10) · (11))
- LAMMPS · NVT · 800/1000/1200 K · 100 ps · 5 반복 · MSD 맞춤 창 = MSD 4.5 Å² 이상 ~ 총시간 70 % 까지.

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 망각 거동 (Results 'Forgetting behavior' · `Fig. 2` · `Fig. 3`)
- 세 관점: 표적 학습 (미세조정 손실) · 망각 방지 (sMPtrj 손실) · 일반성 보존 (파라미터 이동 MAD) (p4 · `txt_p4_smptrj_test_set.png`).
- Vanilla · layer freezing · lower LR 은 sMPtrj 손실이 1.0–1.2 로 오름 · Replay · EWC · reEWC 는 0.58–0.87 [판독 · 0.87 · 0.58 인쇄]. reEWC 는 SevenNet-0 와 같은 수준.
- MAD: Vanilla · Replay 가 가장 큼 (≈ 0.10–0.11) — Replay 는 망각은 막지만 **많이 움직여서** 일반성이 위험 (뒤 Li₃N). lower LR 은 EWC 와 비슷하게 조금 움직이는데도 망각이 큼 → '얼마나' 가 아니라 '어느 파라미터' 가 중요. layer freezing 은 거의 안 움직이고도 둘 다 나쁨. 저자 단서: MAD 는 간접 지표 (`txt_p4_mad_proxy.png`).
- FIM 잡음 실험: 같은 총 잡음이라도 FIM 에 반비례로 나누면 10 배 큰 섭동까지 견딤 → FIM 이 중요도를 잡는다는 근거.
- reEWC 는 EWC 보다 더 움직이면서 (≈ 0.056 대 0.034) sMPtrj 는 더 낮음 (0.58 대 0.87) → Replay 가 EWC 의 갱신 방향을 고쳐 준다는 해석. Li-focused Replay 셋에서 Replay 는 1.33 으로 망각 · reEWC 는 0.67 (`Fig. 3`) → OMat24 처럼 1 억 구조 넘는 사전학습에서 대표 Replay 셋을 고르기 어려울 때 reEWC 가 덜 민감 (p5).

### 5.2 PES 평가 (Results 'PES evaluation' · `Fig. 4` · `Fig. 5` · `Fig. S2`–`S5`)
- SevenNet-0 는 E · F 모두 연화 (척도 0.87–0.94 [판독]) — ref 31 (Deng 2025) 과 같음.
- Vanilla 는 argyrodite 에서도 E · F MAE 가 SevenNet-0 보다 나빠짐 (≈ 0.042 대 0.028 eV/atom) — 표적과 같은 구조형인데도 망각. 비-argyrodite 에서는 E MAE ≈ 9 배 (0.16 대 0.018).
- 세 망각 인지 방법은 오차를 지키는 데서 그치지 않고 **줄인다** (argyrodite F 0.166 → 0.11–0.13) — 지식 이전. P 비율이 높을수록 개선 큼 (PS₄ 골격) · P 0 에서도 개선 (Replay · EWC · reEWC).
- 비-argyrodite 에서는 PS₄ 가진 LGPS · LPS 만 뚜렷이 개선 · 나머지는 비슷하거나 조금 나빠짐 · EWC 는 질화물 · 산화물 E 오차가 큼 (원자 에너지 상수 이동 → 힘은 덜 나빠짐 → 동역학은 그럭저럭).
- 원소별: Vanilla 는 표적 원소 (Li · P · Cl) 만 개선 · 금속 양이온 · S 까지 나빠짐. reEWC 가 거의 모든 원소 개선 (예외 N · `Fig. S4` [판독]).

### 5.3 동적 물성 (Results 'Dynamical properties' · `Fig. 6`–`9`)
- argyrodite: SevenNet-0 는 D 를 과대 (MPE +24 %) = PES 연화와 일치. 모든 미세조정이 D 오차를 줄임 — 단 **Vanilla 의 '좋아 보이는 D' 는 과적합 · 원소별 오차 불균형의 결과** (p7 저자).
- 비-argyrodite: Vanilla 는 SevenNet-0 보다 크게 나빠짐 (50/57 %) · Replay 는 SevenNet-0 수준 (25/32 %) · EWC 가 Replay 보다 나음 (2/21 %) → 파라미터 규제가 영역 밖 PES 기울기에 중요 · reEWC 최저 (0/17 %).
- 준용융: SevenNet-0 는 AIMD 에서 안정한 계도 녹인다 (연화) · Vanilla 는 녹아야 할 계를 안 녹인다 (경화 · LPSC 과적합) · Replay 는 SevenNet-0 쪽 · EWC · reEWC 가 DFT 와 맞음 (WMAE 0.016 · 0.015).
- 경화의 기전 (`Fig. 8` · SI Note 2 · `Fig. S6`): Vanilla 는 MS₄ 가 무너진 고에너지 구조의 S 원자 에너지를 과대 → 골격을 과하게 지킴 · 평균 힘 기울기는 0.95 인데 큰 힘 꼬리가 DFT 보다 큼 (녹색 원). 1500 K 로 올려 무너뜨린 세 계에서도 같은 경화 재현.
- Li₃N: Vanilla 는 N 확산 · 짧은 Li–Li · Replay 도 짧은 Li–Li (MD 궤적의 DFT 단일점이 증거) · EWC 계열은 DFT 와 일치 → 비물리 MD 의 원인 = 큰 파라미터 이동 (규제 없음).

### 5.4 Discussion — 종합 · 기전 · 확장 (`Table 1` · `Fig. 10`–`13`)
- Table 1: reEWC 가 네 기준에서 가장 좋음 · 비용 ×2 (Replay 와 같음) · lab 규모 (RTX A5000 1 장 · A100 1 장) 로 충분 (p9 · SI Note 3).
- PCA: Replay 는 Vanilla 와 다른 방향으로 멀리 · EWC 는 가까이 · reEWC 는 가까이 머물며 Replay 방향으로 꺾임.
- 순차 2 단계 (LPSC → DMC): reEWC 는 sMPtrj · LPSC 를 지키며 DMC 학습 · FIM 갱신이 조금 더 나음 (SI Note 4).
- 아키텍처: MACE 꼴에서도 Vanilla 는 붕괴 (1.16 × 10¹²) · reEWC 는 MPF 손실을 오히려 조금 낮춤 (저자: 작은 사전학습 모델의 덜 된 최적화 탓).
- 교환상관이 다르면 reEWC 가 안 됨 (저자 명시 · SevenNet-MF 같은 다충실도 모델과 함께 써야) — `txt_p10_xc_compatibility.png`.
- 미세조정 자료 선택: 사전학습 MLIP 가 못 맞히는 구조를 뽑아야 함 · LPSI 600 K 만이면 PES 경화 · D 과소 (`Fig. S10`).
- 다표적 (LPSC + DMC + AFS): Vanilla 는 sMPtrj 망각이 더 심해짐 · reEWC 는 세 표적 모두 배우고 sMPtrj 유지.
- 진단: 사전학습 MLIP 의 표적 손실이 클수록 (LPS > LPSC > LLZO) 망각이 크고 학습이 어려움 → 미세조정 전에 볼 값싼 지표 (p11 · SI Note 7).

---

## 6. 메커니즘 종합 — 저자 사슬과 고리별 증거

| 고리 | 저자 주장 | 증거 | 판정 |
|---|---|---|---|
| ① 사전학습 MLIP 는 고에너지 구조에서 연화 | E · F 척도 < 1 · D 과대 · 준용융 과대 | `Fig. 4` · `Fig. 6a` · `Fig. 7a` · `Fig. S2` | **채움** (SevenNet-0 · 이 시험셋) |
| ② Vanilla 미세조정은 망각 + 표적 과적합 | sMPtrj ↑ · 비-argyrodite 오차 ↑ · 경화 · Li₃N 비물리 | `Fig. 2a` · `Fig. 4e–h` · `Fig. 8` · `Fig. 9` | **채움** |
| ③ FIM 은 파라미터 중요도를 잡는다 | FIM 인지 잡음이 10 배 견딤 | `Fig. 2c` | **채움** (간접 · 사전학습 모델에서만) |
| ④ EWC 는 규제로 일반성을 지키나 E 오차 (원자 에너지 이동) 가 남음 | 질화물 · 산화물 ΔE · 힘은 덜 | `Fig. 5b,c` | **일부** — LATP 힘 +0.113 로 '0.1 안' 문장과 어긋남 (§10-③) |
| ⑤ Replay 는 망각을 막지만 크게 움직여 영역 밖 MD 를 망칠 수 있음 | MAD 큼 · Li₃N 짧은 Li–Li | `Fig. 2b` · `Fig. 9` | **채움 (계 하나)** — Li₃N 한 사례 |
| ⑥ reEWC 는 둘을 보완 (시너지) | 모든 지표 최선 · Replay 셋에 덜 민감 · PCA | `Fig. 2`–`7` · `Fig. 10` | **대체로 채움** — 단일 학습 · 시드 반복 없음 · 몇 지표는 EWC 와 같은 자릿수 (§10-⑮) |

---

## 7. 우리 DFT · MLIP 와의 대조 ★

### 7a. 우리 원장에 이 논문과 겹치는 자리 (값은 위치만)
- **우리 엔진 = UMA-s-1p1 (omat) 고정 체크포인트 · 미세조정 0 회** (comparison J-0b · J-7 [Tompa26FT] 행). → 이 논문의 처방은 **'미세조정을 하게 될 날'** 의 설계 조건이다 (§13).
- **우리 committee 에 SevenNet-0 (7net-0) 가 들어 있다** — `db/properties/mlip_committee_baseline.json` (엔진 목록 `uma-s-1p1(omat)` · `mace-mp-0(medium)` · `sevennet-0(7net-0)` · 계 modelc 62 원자 600 K). 이 논문은 **바로 그 사전학습 SevenNet-0 가 argyrodite 에서 E · F 를 ≈ 11–13 % 연화하고 (척도 중앙값 0.875 · 0.888 [판독]) 800–1200 K Li D 를 평균 +24 % 과대한다** (45 조성 · 인쇄) 고 잰다 → 우리 committee 산포의 일부는 '모델 불확도' 가 아니라 **SevenNet-0 의 계통 연화** 다 (tompa2026 카드 '사전학습셋 계통차' 경고와 같은 방향의 두 번째 정량). ⚠ 이 논문 판은 2024-07-11 · 우리 7net-0 판 [미확인] · 온도 800–1200 K · 우리 600 K.
- 우리 원장 값 (D · Ea · 힘 벤치) 은 이 카드에 옮기지 않는다 (프로토콜 §6) — 자리: `db/properties/mlip_committee_baseline.json` · `uma_force_benchmark.json` · `lpscl_smallcell_closed_2026_09_18.json`.

### 7b. 방법 대조표

| 항목 | 이 논문 | 우리 (방법만) | 판정 |
|---|---|---|---|
| 엔진 | SevenNet-0 (MPtrj · PBE/PBE+U) + 미세조정 | UMA-s-1p1 omat (OMat24 계열) · 미세조정 0 | ⚠ 아키텍처 · 사전학습셋 다름 — reEWC 의 숫자 직수입 금지 · 저자는 SevenNet 틀 안 MACE 꼴로만 일반성 보임 |
| 표적 자료 | LPSC 52 원자 · 600/1000 K · 1000 구조 · PBE | (만든다면) LPSCl 계 · B₂O₃ · Nd 등 여러 화학 | 우리는 '좁은 표적 하나' 가 아님 → Vanilla · 단일 표적보다 reEWC 쪽 조건 (wang2026 · tompa2026 카드와 같은 판단) |
| 기준 DFT 설정 | MP 설정 그대로 (호환 위해) | 우리 DFT 는 QE · 다른 설정 | 🔴 저자: **교환상관이 크게 다르면 reEWC 안 됨** — 우리 DFT 라벨로 omat 체크포인트를 미세조정하려면 설정 호환부터 확인 |
| 망각 감시 | sMPtrj 10 % 손실 · 9 계 비-argyrodite · MD 안정 | 없음 (미세조정 안 함) | 도입 시 보존 시험 셋을 결과 전에 고정 |
| 확산 보고 | 5 MD 평균 · MSD 4.5 Å² 아래 · 70 % 뒤 제외 · MPE/MAPE | 멀티시드 · MSD 창 2–50 ps | 규약 다름 — 값 대조 안 함 |

### 7c. 진짜 차이인가 방법 인공물인가
- argyrodite D 과대 (+24 %) 는 연화와 같은 방향이고 Vanilla 경화 (−10 %) 와 대칭 — 그러나 둘 다 **AIMD 100 ps · 5 반복 기준 · 고온** 이다. 상온 Ea 쪽 효과는 이 논문에 없다.
- '연화 척도' 는 **AIMD 승온 궤적 (300 → 1200 K) 전체 산점의 기울기** 라 고에너지 꼬리에 끌린다 — Vanilla 의 평균 기울기 0.95 가 꼬리 경화를 숨긴 사례가 논문 안에 있다 (`Fig. 8e`).

---

## 8. 방법 재현 체크리스트 ★

### 8a. reEWC 미세조정
- [ ] 사전학습 체크포인트 + 그 사전학습 자료 (FIM · Replay 용) 확보 — 없으면 FIM 은 체크포인트에 딸려 와야 함 (p3)
- [ ] FIM: 사전학습 자료 중 Huber 손실 < 문턱 부분집합 (이 논문 0.000726 · 1,154,095 구조) · θ_pre 에서 대각 제곱 기울기 평균 · 한 번 계산 (A100 10 장 4 h 15 min)
- [ ] Replay 셋: 사전학습 무작위 10 % (좁게 거르면 Replay 단독은 망각 · `Fig. 3`)
- [ ] 반복마다 FT 미니배치 갱신 → 같은 크기 Replay 미니배치 갱신 · 두 갱신 모두 EWC 벌점 · λ 10⁵ 에서 시작 (EWC 단독은 10⁶)
- [ ] Adam · 코사인 + 예열 (1e-4 정점 · 200 epoch 주기 × 2) · Huber δ 0.01 · λ_F 1 · λ_S 0.01 · 400 epoch
- [ ] 보존 시험: 사전학습 표본 손실 · 표적과 다른 화학 시험셋 (E/F + 연화 척도) · MD 안정 (준용융 · RDF 이상 봉우리 · MD 궤적 DFT 단일점)
- [ ] 코드: `github.com/kskjs1203/SevenNet-reEWC` (이 카드에서 열어 보지 않음 [미확인])

### 8b. 식 (크롭 `eq_1`–`eq_13`)
- 식 (1) FIM · (2) EWC 손실 · (3) 손실 보존비 · (4)–(7) 베이즈 유도 · (8) Huber · (9) 총손실 · (10)–(11) MSD · D · (12)–(13) WMAE.

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| `Fig. 1` | (a) 파라미터 공간 망각 도식 (b) EWC · FIM 계산 (c) Replay 미니배치 (MPtrj 1.6 M → Replay 0.16 M) | 망각 · EWC · Replay 설명 그림 |
| `Fig. 2` | (a) LPSC · sMPtrj 손실 대 epoch (6 방법) (b) 파라미터 MAD (c) 무작위 대 FIM 인지 잡음 | §3a 핵심 · '얼마나 움직였나 ≠ 얼마나 잊었나' |
| `Fig. 3` | Li-focused 대 무작위 Replay 셋 | Replay 셋 민감도 |
| `Fig. 4` | argyrodite 126 · 비-argyrodite 9 E/F MAE · 연화 척도 바이올린 | ★ SevenNet-0 연화 정량 (우리 committee) |
| `Fig. 5` | (a) P 비율별 ΔF MAE (b,c) 비-argyrodite 9 계 ΔE · ΔF | 화학별 이전 · EWC 의 E 이동 |
| `Fig. 6` | MLIP D 대 DFT D (argyrodite 45 · 비-argyrodite 9 × 5 모델) · MPE/MAPE | ★ D 오차 (800–1200 K) |
| `Fig. 7` | 준용융 비율 거품 그림 · WMAE | 골격 안정 판정 방식 |
| `Fig. 8` | Li₆As₀.₇₅Sb₀.₂₅S₅Br₀.₅I₀.₅ 1200 K 스냅샷 · S 원자 에너지 · 힘 산점 | 평균 기울기가 꼬리 경화를 숨기는 사례 |
| `Fig. 9` | Li₃N N MSD · Li–Li RDF · MD 궤적 DFT 단일점 | 비물리 MD 진단 3 종 세트 |
| `Fig. 10` | 파라미터 궤적 PCA | 기전 해석 그림 |
| `Fig. 11` | MACE 꼴 사전학습 · Vanilla · reEWC 손실 | 아키텍처 일반성 (SevenNet 틀 안) |
| `Fig. 12` | 단일 대 다표적 (LPSC · DMC · AFS) | 다표적 미세조정 |
| `Fig. 13` | 사전학습 손실 대 망각 · 학습 (LPS · LPSC · LLZO) | 미세조정 전 진단 · ⚠ (b) y 축 이름 오기 |
| `Fig. S1` | argyrodite 단위세포 · 자리 (24g · 48h · 16e · 4b · 4a · 4c) | — |
| `Fig. S2` | 연화 척도 정의 (SevenNet-0 E 0.861 · F 0.880) | 연화 척도 정의 |
| `Fig. S3` | Cl 비율별 ΔF MAE | — |
| `Fig. S4` | 원소별 ΔF MAE | N 예외 (§10-⑯) |
| `Fig. S5` | 126 · 45 조성의 금속 · 할로겐 · 무질서 분포 | 시험셋 구성 |
| `Fig. S6` | 45 계 S 힘 산점 (붕괴 19) · PES 도식 · 1500 K 세 계 | Vanilla 경화 일반성 |
| `Fig. S7` | As · Sb 원자 에너지 · 힘 산점 | 비표적 원소 연화 |
| `Fig. S8` | 순차 미세조정 (LPSC → DMC) | 다단계 |
| `Fig. S9` | SevenNet-0 · MACE 꼴 LPSC 힘 산점 | — |
| `Fig. S10` | LPSI 600 K 대 LPSC 미세조정 자료 | 자료 선택 |
| `Fig. S11` | λ 스윕 (EWC · reEWC) | λ 선택 |
| `Table 1` | 네 방법 종합 | §3d |
| `Table S1` | 126 시험 조성 (금속 · 할로겐 · 무질서 · 확산 여부) — 세 크롭 | 시험셋 재현 |
| `Table S2` | 학습 시간 · GPU 메모리 | 비용 |

---

## 10. 비판 — 이 논문의 약한 곳 · 원문 어긋남 ★

1. **식 (6) 부호** — 본문이 H 를 *"the Hessian of the negative log-prior"* 로 정의하면서 (p12 · `txt_p12_h_negative_log_prior.png`) log p(θ|D_pre) ≈ log p(θ_pre|D_pre) **+** ½(θ−θ_pre)ᵀH(θ−θ_pre) 로 썼다 (`eq_6`). 음의 로그의 헤세 (양정치) 라면 부호는 **−** 여야 사후가 θ_pre 에서 최대가 된다. 최종 손실 식 (2) 의 + 벌점은 맞다 — 유도 중간의 부호 실수 [카드 판단].
2. **식 (9) 힘 항 분모** — λ_F / (3M Σ_{i=1}^M N_i) 로 인쇄 (`eq_9`). 합이 배치 전체 성분 (Σ_i Σ_j Σ_k) 이라면 성분 평균은 1/(3 Σ N_i) 이고 M 이 한 번 더 들어간다 — 오기 가능성 [카드 판단 · 코드 미확인].
3. **'EWC 힘 MAE 는 SevenNet-0 대비 0.1 eV/Å 안' (p7 · `txt_p7_ewc_force_within_0p1.png`)** — `Fig. 5c` LATP EWC 막대 ≈ **+0.113 eV/Å** [판독 · 원본 래스터 확대 두 번] · LSN ≈ +0.081. 0.1 을 넘는 계가 하나 있다.
4. **`Fig. 13b` y 축 이름** — *"Fine-tuned MLIP total loss for sMPtrj"* 로 (a) 와 같게 인쇄됐는데 캡션 · SI Note 7 은 (b) 가 **미세조정 검증셋** 손실이라고 한다. 축 이름 복사 오기.
5. **`Fig. 5` 캡션 *"Error bars represent standard deviations"*** — (b) · (c) 막대에는 오차 막대가 없다 ((a) 만 있음).
6. **`Fig. S3` 캡션 *"A Cl ratio of 1 corresponds to LPSC"*** — 축은 0.75–0.0 만 있다 (Cl 1.0 점 없음).
7. **시험셋에 표적 자체가 들어 있다** — `Table S1` 의 P4 · Cl4 · 50 % = Li₆PS₅Cl 50 % Cl@4c (미세조정과 같은 조성 · 무질서) [세어 맞춤]. `Fig. 5a` 의 P 비율 1.0 점은 이 **한 조성** 이라 '이전' 이 아니라 영역 안 성능이다. 'P 비율이 높을수록 이전이 크다' 의 가장 큰 점이 표적이다 (나머지 P 0.75 는 5 조성).
8. **SI Fig. 1 캡션** — *"M = P, As, Sb, Si, Ge, and Si"* — Si 두 번 · **Sn 빠짐**.
9. **SI Note 1 의 인용 [1]** — *"we followed the filtering methodology proposed in Ref [1]"* 인데 SI 참고문헌 [1] = He, Zhu, Epstein, Mo 2018 (*AIMD 확산 통계 분산*) — 거르기 (띠틈 · 산화환원 원소) 방법의 원전으로 맞지 않는다 (`txt_si_p2_li_focused_filter_ref1.png`).
10. **SI Note 2 · `Fig. S6c` 조성 이름 어긋남** — Note 2 *"Li6As3PS5BrCl3, Li6.25AsP2S5SnBr4, Li7Sn4S5Br3I"* · 그림 라벨 *"Li₆As₃PS₅BrCl₃ · Li₆.₂₅AsP₂S₅Br₄ (Sn 빠짐) · Li₇Sn₄S₅Br₄ (I 빠짐)"* · 캡션 *"Li6.25AsP2SnS5Br4"*. `Table S1` 의 해당 금속 조합은 As3P1 = **Br1I3** (Cl 아님) · As1P2Sn1 = Br4 · Sn4 = Br3I1 → **As3P1 의 할로겐이 표 (BrI₃) 와 노트 (BrCl₃) 에서 다르다**. 셀 당 금속 수 (As3P) 와 화학식 단위 S5 를 섞은 표기.
11. **SI Note 7 의 LPSC 자료는 본문 LPSC 와 다르다** — 800 · 1200 K AIMD (`txt_si_p5_note7_800_1200k.png`) 대 본문 600 · 1000 K. 본문 p11 은 구분 없이 'LPSC' 로 쓴다. `Fig. 13` LPSC Vanilla sMPtrj ≈ 1.37 대 `Fig. 2a` ≈ 1.21 [판독] 차이가 이 때문일 수 있다 (같은 '400 epoch Vanilla LPSC').
12. **`Table 1` 비용 행 'CPU elapsed time'** — 근거인 `Table S2` 는 **GPU** wall-clock 이다. 그리고 ×1 · ×2 비교는 **FIM 한 번 (≈ 40 A100-h) 을 뺀 값** — 400 epoch reEWC (≈ 3.0 h [카드 산술]) 의 ≈ 13 배. 저자는 SI Note 3 에서 '한 번 · 재사용' 으로 밝혔지만 표만 보면 EWC 가 Vanilla 와 같은 비용으로 읽힌다.
13. **sMPtrj 시험셋과 Replay 셋이 둘 다 'MPtrj 무작위 10 %'** — 서로 겹치지 않는지 적지 않았다 (p4). 겹치면 Replay · reEWC 의 '망각' 지표 일부가 학습 자료 위에서 잰 값이 된다 [미확인]. 그리고 sMPtrj 는 SevenNet-0 의 **사전학습 자료** 라 '보존' 지표이지 일반화 지표가 아니다 (저자도 '망각 방지' 로 정의).
14. **원자 에너지 기준이 DFT 가 아니다** — `Fig. 8d,f` · `Fig. S7` 의 기준은 그 조성만으로 미세조정한 **다른 MLIP**. 'Vanilla 가 원자 에너지 과대' 는 그 기준 모델이 맞다는 가정 위에 있다.
15. **학습 한 번 · 시드 반복 없음** — 방법마다 미세조정 1 회 (Replay 셋 무작위 추출 1 회). EWC 와 reEWC 의 차이가 작은 지표 (argyrodite F 척도 1.00 대 0.986 · 준용융 WMAE 0.016 대 0.015) 는 학습 산포 안일 수 있다. 확산만 MD 5 반복.
16. **'reEWC enhances accuracy across nearly all elements'** — `Fig. S4` 비-argyrodite **N ≈ +0.10 eV/Å** (reEWC 가 나빠짐) [판독] — 질화물 2 계 (Li₃N · LSN) 의 재료 평균은 ≈ 0 인데 원소 N 은 나빠졌다. 또 본문 p9 *"[As · Sb] rarely experience stiffening"* 은 맞지만 Vanilla 는 이 원소에서 **연화** (기울기 0.70 · 0.81 · `Fig. S7`) — 망각의 다른 얼굴.
17. **MACE 꼴 시험의 크기** — 학습 가중치 149,816 개로 *"MACE-MP-0 medium 과 같은 하이퍼파라미터"* 라 했지만 작은 장난감 모델 (저자도 'toy-scale' · SI p4). 사전학습 MAE 0.044 eV/atom · 0.096 eV/Å · 6.02 kbar 인데 총손실 (RMSE 합) ≈ 4.0 a.u. [판독] — RMSE 가 MAE 보다 수십 배 크거나 (두꺼운 꼬리) 정의가 다르다 [미확인]. Vanilla 1.16 × 10¹² 는 '망각' 이라기보다 **수치 발산**에 가깝다.
18. **`Fig. S10` 서술 과장** — *"LPSI fine-tuned MLIPs generally show increased force MAEs"* · *"consistently underestimated diffusivities"* 인데 Vanilla 는 LPSI 가 Li 힘 MAE 더 낮고 (≈ 0.100 대 0.106 [판독]) Replay LPSI MPE −0 % · reEWC −5 % 대 LPSC −4 % (인쇄). 본문 *"pronounced PES stiffening"* 의 크기는 Li 힘 기울기 1.00–1.03 [판독] (≤ 3 %).
19. **MPE 부호 규약 · '키 파라미터' 정의 없음** — MPE 식 미기재 (§3c) · `Fig. 10` PCA 의 *"key parameter trajectories"* 가 어떤 파라미터 묶음인지 미기재.
20. **DFT 수렴 값 미기재** — 컷오프 · k 그리드를 '수렴 기준으로 정함' 만 (p13) · AIMD 는 Γ 점 · ≈ 10 Å 셀 (52 원자 LPSC 단위세포).
21. **온도 · 시간** — D 는 800–1200 K · 100 ps · 5 반복뿐 · Ea · 상온 없음. 준용융은 1000 · 1200 K.
22. **WMAE 가중** — ln(N + 1) 은 자주 나온 (DFT, MLIP) 쌍을 무겁게 · 드물게 틀린 점을 가볍게 한다. Vanilla argyrodite WMAE 0.027 이 SevenNet-0 0.045 보다 '좋게' 나오는 것은 지표 선택의 효과이기도 하다 (본문은 Vanilla 경화를 강조).
23. **자료 · 코드** — Zenodo · GitHub 공개 (좋음). 이 카드는 둘 다 열지 않았다 (1저자 메모: CSV 미확보).

---

## 11. DEM · 압밀 관점 (DEM 트랙에 주는 것)

> 이 논문에는 입자 · 접촉 · 압력 · 기공 · 소성 · 탈압이 **하나도 없다**. 계산 대상은 주기 셀 원자 구조 (52 원자 ~ 수백 원자) 의 에너지 · 힘 · 확산뿐이다.

- **DEM 입력값 0 · 결과 전 대조 항목 0.** 질문 a · b · c · d · e · f · g · h · i · k · l 에 줄 것 없음.
- 넘어갈 수 있는 것은 **방법 쪽 교훈 하나** — '평균 기울기 (연화 척도) 가 꼬리 경화를 숨긴다' (`Fig. 8e`) 는 DEM 접촉력 분포 대조에도 같은 함정이다 (평균 맞춤 ≠ 큰 힘 꼬리 맞춤). 흐름 밖 통찰로만 (§13).
- 한 줄 판정: **DEM 0 · MPM 0 · 이 논문은 DFT 트랙 J 축 (MLIP 방법) 전용.**

---

## 12. 고른 의도 대조

의도 = 1저자 요청 ("dft, dem 잘 분류해서 써줘" · 코디네이터 브리프 A1) + 논문 자기 주장 (초록 · 결론) + **가리킨 카드 `wang2026_umlff_review_softening_forgetting_longrange` 의 2 차 인용 대조**.

| 의도 문장 | 판정 | 원문 위치 · 값 · 조건 |
|---|---|---|
| (논문) reEWC 가 LPSC 정확도를 높이고 PES 연화 · D 과대를 해소 | **채움** | `Fig. 4a–d` · `Fig. 6e` (−5/11 %) · 800–1200 K · 45 조성 |
| (논문) 일반성 보존 · 다른 황화물 · 산화물 · 질화물 · 할라이드로 이전 | **일부** | `Fig. 4e–h` · `Fig. 6j` (0/17 %) — 뚜렷한 이전은 PS₄ 계 (LGPS · LPS) · 나머지는 '보존' 수준 (`Fig. 5b,c`) · 원소 N 은 나빠짐 (`Fig. S4`) |
| (논문) Replay · EWC 단독 대비 시너지 · 비용 비슷 | **채움 (단일 학습)** | `Fig. 2`–`3` · `Table S2` 27 대 26 s/epoch · 시드 반복 없음 |
| (논문) 아키텍처 무관 | **일부** | SevenNet 틀 안 MACE 꼴 장난감 모델 하나 (`Fig. 11` · 149,816 가중치) |
| (1저자) DFT / DEM 나눠 정리 | **채움 (카드 구조)** | §0 · §11 (DEM 0) |
| (1저자) SI 누락 알림 | **채움 — 누락 없음** | Note 1–7 · S1–S11 · S1–S2 전부 있음 · Zenodo CSV 는 SI 아님 (미확보) |

**가리킨 카드 (wang2026 리뷰 §3c · L455 · L481) 의 2 차 인용 대조**:

| wang2026 카드 줄 | 원문 | 판정 |
|---|---|---|
| §3c D 오차 argyrodite reEWC −5/11 % · SevenNet-0 24/26 % · 비-argyrodite reEWC 0/17 % · SevenNet-0 18/33 % · naive 50/57 % | `Fig. 6` 인쇄 라벨 같음 | ✅ 같음 |
| §3c 적응셋 1,000 배치 · 600 · 1000 K · 9 : 1 · replay MPtrj 10 % · sMPtrj 10 % · 126 + 9 · 45 + 9 · 800/1000/1200 K · 5 반복 | p4 · p6 · p7 · p14 같음 | ✅ 같음 |
| L455 `Fig. 2` 판독 (sMPtrj Vanilla 1.20 · LF 1.00 · Lower LR 0.99 · EWC 0.87 · Replay 0.68 · reEWC 0.58 · MAD 0.108 · 0.105 · 0.056 · 0.042 · 0.034 · ≈ 0.001 · 잡음 10⁻² ≈ 0.93 · 10⁻¹ ≈ 0.25 · FIM 10⁰ ≈ 0.77) | 이 카드 판독과 ±0.01 안 · EWC 0.87 · reEWC 0.58 은 원문 p13 인쇄 | ✅ 같음 |
| §3c "naive 는 … **탄성상수 · 포논 예측을 바꿨다**" | 이 논문에 탄성상수 · 포논 계산 **없음** | ❌ 원문에 없음 (리뷰 자체 서술일 수 있음 — 이 논문 귀속 금지) |
| L481 ⑫ "reEWC 증거는 한 그룹 · **한 아키텍처** … SevenNet-0 에서만 시험" | 원문은 MACE 꼴 (SevenNet 틀 안 재구현) 에도 적용 (`Fig. 11` · SI Note 5) | ⚠ 일부 틀림 — '한 코드 틀 · 사실상 한 그룹' 은 맞음 |
| L104 · L432 Kim Zenodo '999 배치' | 원문은 1000 구조 (9 : 1) | ⚠ 999 의 출처 [미확인] (Zenodo 미확보) · 2026-12-21 전수조사: wang2026 의 999 줄은 L31 · L105 · L421 · L508 (L104 · L432 아님) · L105 가 '온도별 500 프레임 (첫 프레임 공유) → 999 고유 배치' 로 셈을 밝힌다 — 1000 과의 차는 공유 프레임 하나로 설명됨 (Zenodo 원자료 확인은 아직). |

(남의 카드라 고치지 않는다 — 카드 문제로 보고.)

---

## 13. 자세한 분석 — 우리 계획에 무엇을 주나

| 이름 | 주는 것 | 못 주는 것 |
|---|---|---|
| 단계 0–6 · 후보 D0 · A′-0 · A · A′ · B · C · C′ · M0 · U0–U6 · R1–R7 | 없음 (입자 · 압밀 · 기공 0) | — |
| 단계 7 (수송 계산) | 없음 — MLIP-MD 의 고온 D 오차 판정 틀만 (흐름 밖) | 상온 σ · 펠릿 수송 |
| 흐름 밖: 우리 MLIP committee | **SevenNet-0 의 argyrodite 연화 정량** (E · F 척도 ≈ 0.88 · D +24 % · 800–1200 K) → committee 산포 해석에 '계통 연화' 항을 둔다 | 우리 7net-0 판 · 600 K 값 |
| 흐름 밖: UMA 미세조정을 하게 될 날 | ① 보존 시험 세트 (사전학습 표본 손실 · 다른 화학 시험셋 · MD 안정 3 종: 준용융 · RDF 이상 봉우리 · MD 궤적 DFT 단일점) ② Replay + 규제 (reEWC) 를 기본값으로 · 좁은 Replay 셋 피하기 ③ 교환상관 호환 먼저 확인 ④ 사전학습 손실로 위험 미리 보기 | UMA (fairchem) 구현 · OMat24 자료 접근 |
| 흐름 밖: 시험 설계 | argyrodite 조성 공간 126 (금속 조합 전부 하나씩 · 할로겐 15 · 무질서 5 수준 균형) — 우리 조성 훑기의 설계 꼴 | — |

---

## 14. 적용 인사이트 ★

1. **우리 committee 의 SevenNet-0 는 argyrodite 에서 연화 쪽으로 치우친 대조군이다** — 이 논문 `Fig. 4` · `Fig. 6a` 가 그 크기를 준다. committee 불일치를 UQ σ 로 읽기 전에 '계통 연화' 를 빼서 보는 문장을 둔다 (tompa2026 `Fig. 3a` 와 같은 결론의 두 번째 근거).
2. **미세조정 지표로 '표적 손실' 만 보면 안 된다** — 표적 손실은 여섯 방법이 다 비슷하게 낮다 (`Fig. 2a`). 망각 · MD 안정은 따로 재야 하며, Replay 처럼 망각 지표가 좋아도 영역 밖 MD 가 비물리 (Li₃N) 일 수 있다.
3. **MD 궤적에서 뽑은 구조의 DFT 단일점** (`Fig. 9c`) 은 '이 MLIP 가 DFT 가 싫어하는 구조로 가나' 를 직접 보는 싼 진단이다 — 우리 MLIP-MD 에도 그대로 쓸 수 있다.
4. **평균 기울기 (연화 척도) 하나로 판정하지 않는다** — 큰 힘 꼬리를 따로 본다 (`Fig. 8e`).
5. **미세조정 자료는 '사전학습이 못 맞히는 고온 · 고확산 구조' 에서** — 600 K LPSI 만이면 경화 (`Fig. S10` · 크기는 작음).

---

## 15. 인용 가능 문장 (영문 초안)

- "Fine-tuning the pretrained SevenNet-0 on 1,000 Li₆PS₅Cl AIMD configurations with experience replay of a 10% MPtrj subset combined with diagonal-Fisher elastic weight consolidation (reEWC) kept the loss on a held-out MPtrj sample at the pretrained level (0.58 a.u.) while reducing the mean absolute percentage error of MLIP-MD Li diffusivities (800–1200 K) from 26% to 11% for 45 argyrodites and from 33% to 17% for nine non-argyrodite Li conductors (Kim et al., npj Comput. Mater. 12, 26 (2026), Figs. 2a and 6)."
- "Naive fine-tuning on the same data increased the non-argyrodite energy MAE about nine-fold and produced unphysical nitrogen diffusion and ~1 Å Li–Li contacts in Li₃N MD (Kim et al. 2026, Figs. 4e and 9)."
- "Pretrained SevenNet-0 systematically softened the potential-energy surface of argyrodites (median force slope ≈ 0.89 versus AIMD) and overestimated Li diffusivity by 24% on average at 800–1200 K (Kim et al. 2026, Figs. 4d and 6a; slope read from figure)."

---

## 16. 주의 / 한계 (인용 규율)

- ⛔ 이 논문의 D · MPE 를 우리 MLIP-MD D · Ea 옆에 같은 양으로 놓지 않는다 (800–1200 K · 100 ps · 다른 모델 · 다른 규약).
- ⛔ reEWC 숫자를 UMA (omat) 로 옮겨 예측하지 않는다 — 아키텍처 · 사전학습셋 · 구현 (SevenNet 전용) 다름.
- ⛔ 'reEWC 는 아키텍처 무관' 을 일반 사실로 인용하지 않는다 — SevenNet 틀 안 작은 MACE 꼴 하나.
- ⛔ `Fig. 5c` 의 EWC 힘을 '0.1 eV/Å 안' 으로 인용하지 않는다 (LATP 예외).
- ⛔ `Fig. 13b` 의 y 축 이름을 그대로 옮기지 않는다 (검증셋 손실이다).
- ⚠ 원자 에너지 비교 (`Fig. 8` · `Fig. S7`) 의 기준은 DFT 가 아닌 MLIP.
- ⚠ wang2026 카드 §3c 의 '탄성상수 · 포논' 문장은 이 논문 귀속 금지.
- 남은 [미확인]: ① sMPtrj · Replay 셋 겹침 ② DFT 컷오프 · k 값 ③ 우리 7net-0 판과 2024-07-11 판의 같음 ④ MACE 꼴 손실 ≈ 4 와 MAE 의 관계 ⑤ 식 (9) 분모 (코드 확인 필요) ⑥ Zenodo '999' 와 1000 의 차이. (⑥ 은 2026-12-21 전수조사로 거의 풀림 — wang2026 L105: 온도별 500 프레임 · 첫 프레임 공유 → 999.)

---

## 17. 기법 용어 미니사전

- **catastrophic forgetting (파국적 망각)**: 새 자료로 파라미터를 고치면서 옛 자료 성능이 무너지는 현상.
- **EWC (Elastic Weight Consolidation)**: 옛 과제에서 중요한 파라미터 (Fisher 정보 큰 것) 의 이탈에 2 차 벌점 — 식 (2).
- **Fisher 정보 (대각)**: 손실 기울기 제곱의 평균 — 그 파라미터를 바꾸면 옛 자료 손실이 얼마나 민감한가.
- **Experience Replay**: 미세조정 중 옛 자료 일부를 섞어 다시 학습.
- **reEWC**: Replay 미니배치 + EWC 벌점.
- **연화 척도 (softening scale)**: MLIP 대 DFT 산점 기울기 (< 1 연화).
- **MAD (mean absolute distance)**: 사전학습 대비 파라미터 평균 절대 이동.
- **준용융 (quasi-melting)**: 비-Li 골격 이온이 100 ps 안 이웃 자리를 넘나드는 상태 (MSD 속도 > 0.36 Å²/ps).
- **WMAE**: ln(N+1) 가중 평균 절대 오차 (식 (12)–(13)).
- **sMPtrj**: MPtrj 무작위 10 % 시험 표본.

---

## 18. 참고문헌 — litdb 연결

| ref | 서지 (원문 그대로) | litdb |
|---|---|---|
| 5 | Batatia et al., MACE, NeurIPS 2022 | 없음 |
| 13 | Lee, J. et al., Disorder-dependent Li diffusion in Li6PS5Cl investigated by machine-learning potential, ACS Appl. Mater. Interfaces 16, 46442–46453 (2024) | 없음 (§n 후보 · 같은 그룹 · 우리 committee 기준선이 'lee2024' 로 가리키는 논문일 수 있음 [미확인]) |
| 21 | Park, Kim, Hwang, Han, J. Chem. Theory Comput. 20, 4857–4868 (2024) | `park2024_sevennet_parallel_gnn_md` |
| 22 | Deng et al., CHGNet, Nat. Mach. Intell. 5, 1031–1041 (2023) | 없음 |
| 30 | Ju, S. et al., Digit. Discov. 4, 1544–1559 (2025) | 없음 (§n 후보) |
| 31 | Deng, B. et al., Systematic softening in universal machine learning interatomic potentials, npj Comput. Mater. 11, 1–9 (2025) | 없음 (§n 후보 · 연화 원전) |
| 32 | Focassio, Freitas, Schleder, ACS Appl. Mater. Interface 17, 13111–13121 (2025) | `focassio2024_umlip_surfaces_assessment` 와 같은 논문인지 [미확인 · 연도 다름] |
| 33 | Pitfield et al., Phys. Rev. Lett. 134, 056201 (2025) | 없음 |
| 34 | Radova et al., npj Comput. Mater. 11, 237 (2025) | 없음 |
| 37 | Kirkpatrick, J. et al., Overcoming catastrophic forgetting in neural networks, PNAS 114, 3521–3526 (2017) | 없음 (§n 후보 · EWC 원전) |
| 43 | Eckhoff & Reiher, Lifelong machine learning potentials, J. Chem. Theory Comput. 19, 3509–3525 (2023) | 없음 |
| 46 | Wang, R. et al., npj Comput. Mater. 11, 266 (2025) | `wang2025_pretrained_deep_potential_sulfide_sse` |
| 63 | He, Zhu, Epstein, Mo, npj Comput. Mater. 4, 18 (2018) | 없음 → 있음 (2026-12-21): `he2018_statistical_variances_diffusional_aimd` |
| 64 | Kamaya et al., Nat. Mater. 10, 682 (2011) | 확인 안 함 → 있음 (2026-12-21): `kamaya2011_lgps_lithium_superionic_conductor` |
| 71 | Kim, J. et al., Data-efficient multifidelity training for high-fidelity machine learning interatomic potentials, J. Am. Chem. Soc. 147, 1042–1054 (2025) | 없음 (§n 후보 · SevenNet-MF) |
| 72 | Kraft et al., J. Am. Chem. Soc. 139, 10909–10918 (2017) | `kraft2017_lattice_polarizability_argyrodite_Li6PS5X` |

---

## 🗨️ Q&A 로그

**Q1. 우리도 UMA 를 LPSCl 로 미세조정하면 이 방법을 그대로 쓰면 되나?**
A. 틀은 그대로 쓸 수 있지만 구현과 전제가 다르다. 이 논문의 코드는 SevenNet 전용이고 (GitHub SevenNet-reEWC), FIM 과 Replay 에 사전학습 자료 (MPtrj) 가 필요하다. UMA 는 OMat24 계열이라 같은 자료를 쓰려면 OMat24 접근 · 같은 DFT 설정 (교환상관 · U) 이 필요하고, 저자는 설정이 크게 다르면 reEWC 가 안 된다고 적었다 (p10). tompa2026 은 원 자료 없이 pseudolabel replay 로 된다고 보고 — 두 카드를 같이 봐야 한다.

**Q2. 이 논문이 '사전학습 MLIP 의 argyrodite D 과대' 를 몇 % 로 쟀나?**
A. SevenNet-0 로 45 argyrodite · 800/1000/1200 K · 5 MD 평균에서 MPE +24 % · MAPE 26 % (`Fig. 6a` 인쇄). 상온 값이 아니고, 셀 ≈ 10 Å · 100 ps 다.

**Q3. Vanilla 미세조정도 argyrodite D 는 잘 맞히는데 (−10/13 %) 왜 나쁘다고 하나?**
A. D 는 맞아도 원소별 오차가 무너지고 (금속 양이온 +0.2–0.4 eV/Å · `Fig. S4`) 골격을 과하게 지켜 준용융을 놓친다 (`Fig. 7b` · `Fig. 8`). 비-argyrodite 에서는 D 오차 50/57 % · Li₃N 비물리 MD. '표적 물성 하나가 맞음' 은 모델이 좋다는 증거가 아니라는 사례다.

**Q4. EWC 와 reEWC 중 뭘 써야 하나? 차이가 커 보이지 않는데.**
A. 비용은 EWC 가 절반 (`Table S2` 13 대 27 s/epoch). 차이가 큰 곳은 sMPtrj 손실 (0.87 대 0.58) 과 비-argyrodite E 오차 (질화물 · 산화물에서 EWC 가 E 를 상수만큼 옮김 · `Fig. 5b`). D · 준용융은 둘이 비슷하다. 학습 반복이 없어 작은 차이는 산포 안일 수 있다 (§10-⑮).

**Q5. 미세조정 자료는 얼마나 필요한가?**
A. 이 논문은 52 원자 LPSC 1000 구조 (학습 900) 하나로 했다. 비용은 A100 1 장 400 epoch 기준 reEWC ≈ 3 h [카드 산술] + FIM 한 번 ≈ 40 A100-h. 자료 '양' 보다 '어디서 뽑느냐' (고온 · 고확산 · 사전학습이 못 맞히는 구조) 를 강조한다 (`Fig. S10`).

**Q6. 이 카드에 DEM 쪽 내용이 있나?**
A. 없다. 입자 · 접촉 · 압력 · 기공이 하나도 없는 MLIP 방법 논문이다 (§11). DFT 트랙 J 축에만 넣었다.

**Q7. SI 에 빠진 것이 있나?**
A. 없다. 본문이 가리키는 Note 1–7 · 그림 S1–S11 · 표 S1–S2 가 전부 있다. 다만 Zenodo 결과 CSV (그림 원값) 는 1저자 메모대로 받지 않아 그림 값은 전부 [판독] 이다.

---

## [미확인] 목록
1. sMPtrj 시험셋과 Replay 셋의 겹침 여부 (§10-⑬).
2. DFT 컷오프 · k 그리드 값 (§4b).
3. 우리 committee 의 7net-0 판과 이 논문 SevenNet-0 (2024-07-11) 판이 같은지 (§7a).
4. MACE 꼴 사전학습 총손실 ≈ 4 a.u. 와 인쇄 MAE 의 관계 (§10-⑰).
5. 식 (9) 힘 항 분모의 M (§10-②) — 코드로 확인.
6. wang2026 카드의 'Zenodo 999 배치' 와 원문 1000 구조의 차이. (2026-12-21: wang2026 L105 — 온도별 500 · 첫 프레임 공유 → 999 · 거의 풀림.)
7. tompa2026 의 'Li₆PS₅Cl 500 구성 · 130+ argyrodite 시험셋' 이 이 논문 자료 (Zenodo) 에서 왔는지 — tompa2026 카드에 출처 줄이 없다.
