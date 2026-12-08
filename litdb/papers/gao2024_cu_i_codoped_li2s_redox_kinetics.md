<!-- digest 표준 양식 (paper-level STANDALONE) · 깊이 기준 = zuo2022_chlorination_cathode_interface.md
     2026-12-08 신규 작성 — 'Li₂S 양극 도핑' 트랙 (2026-12-08 개설 · 허브 kb/projects/li2s_cathode_doping_track_2026_12_08.md §5) 의 원 논문 셋 중 하나.
     요청 (메인 세션 경유): "이건 그냥 논문에이전트 진행해줘".
     이 트랙의 1저자는 실험 쪽이다 (12-08 확인) — 계산 쪽 결정은 '사용자' 몫이다. 아래 §11 '카드 §10 입력' 은 카드 개정 *후보* 이고, 카드 · 허브 파일은 고치지 않았다.
     무게중심 = §4 (계산 방법 전수) · §5.3 (Rietveld 공공) · §5.13 (NEB) · §6 (redox medium 주장 판정) · §7 (우리 대조) · §11 (카드 §10 입력).
     값 규율: 문헌 수치는 소환값 · 우리 원장에 Li₂S 값이 없어 우리 값을 옆에 두지 않는다 · SEI 트랙 Li₂S NEB 와 비교하지 않는다. -->

# Activating Redox Kinetics of Li₂S via Cu⁺, I⁻ Co-Doping Toward High-Performance All-Solid-State Lithium Sulfide-Based Batteries — Gao, Gao et al. (*Small* **2024**, 20, 2404171)

> slug `gao2024_cu_i_codoped_li2s_redox_kinetics` · DOI `10.1002/smll.202404171` · type `mixed — exp 주 (볼밀 합성 · XRD/Rietveld · Raman · XPS · SEM/TEM · BET · CV · GITT · EIS · DC 분극 · 반쪽/완전/파우치 셀) + DFT 보조 (VASP-PBE CI-NEB 장벽 4 개 — 띠틈 · DOS · 형성에너지 · MD 0)` · PDF `litdb/inbox/9d45b6e1-3._Activating_Redox_Kinetics_of_Li2S_via_Cu___I__Co_Doping_Toward_High_Performance_All_Solid_State_Lithium_Sulfide_Based_Batteries.pdf` (본문 12 pp · `Fig. 1`–`Fig. 6` · `Table 1` · refs 73) + `litdb/inbox/fb433247-3._Sup2_Activating_Redox_Kinetics_of_Li2S_via_Cu___I__Co_Doping_Toward_High_Performance_All_Solid_State_Lithium_Sulfide_Based_Batteries.pdf` (SI 19 pp · `Fig. S1`–`Fig. S21` · `Table S1`–`Table S9` · SI refs 14) + Video S1 (7.6 s · 저장소 밖) · digested `2026-12-08` · status ✅ · 태그 **[외부]**

> elements: Li, S, Cu, I, Br, Cl, P, Si
> methods: DFT, NEB, XPS, Raman

> **저자**: **Jing Gao**#\*, Yuan Gao# (공동 1저자), Jinghua Hao, Xiaolin Sun, Fuhua Zhao, Yuan Zhang, Wenyan Si, **Jianfei Wu**\* — Qingdao Industrial Energy Storage Research Institute, Qingdao Institute of Bioenergy and Bioprocess Technology (QIBEBT, CAS) · Shandong Energy Institute · Qingdao New Energy Shandong Laboratory (전원 Qingdao) · Y. Gao 는 Qingdao Univ. of Science and Technology · J. Wu 는 UCAS 겸직 · 접수 2024-06-03 · 수정 2024-07-26 · 온라인 2024-08-26 · *Small* 20 권 47 호 · © 2024 Wiley-VCH (OA 아님) · NSFC 22172181 / 22005323 · 산둥성 중점 R&D 2021CXGC010402 · 산둥성 NSF ZR2023QB093 · SEI I202137 / S202102 · 이해충돌 없음 · 데이터는 교신저자 요청 시

> **계보**: 같은 그룹의 LPSCl 합성 [70] (*eTransportation* 2023 · 이 논문 셀의 SE) · 앞선 황화물 양극 작업 [23] (*ACS AMI* 2023) · [54] (*ChemElectroChem* 2022 · Raman 해석 인용) → **본 논문** ("Li₂S 격자에 Cu⁺ 와 I⁻ 를 처음으로 함께 넣었다" 주장 · 결론 1 문장). 할로젠 첨가 Li₂S 의 선례로 [62] Hakari 2017 (Li₂S–LiI) · [66] · [67] Fujita 2022 를 인용한다 (litdb 미입수). **2 차 인용**: `papers/wu2026_asslsb_li2s_reaction_mechanisms_engineering_review.md` 가 ref 115 로 이 논문을 싣는다 (σ_e · "1.71 → 0.6 eV") — 그 digest §10-② 가 남긴 질문 *"1.71 → 0.6 eV 가 무엇인가"* 에 이 digest §4 · §5.13 · §6 이 원문으로 답한다.

> 🧭 **트랙**: Li₂S 양극 도핑 (2026-12-08 개설 · 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` **proposed · 계산 0**) — 허브 §5 가 이 논문에서 읽으라고 한 것 = *Cu : I 비 · 보상 · 장벽 계산 (NEB 경로 · 셀) · 'redox medium' 주장의 근거*. 답은 §11 '카드 §10 입력'. ⚠ 닫힌 li2s 계열 (LPSCl 유리) 과는 **다른 트랙**이다 · SEI 트랙의 Li₂S 결정 NEB 값과 이 논문 장벽을 **나란히 두지 않는다** (§7c-2).

> **본 digest 에서 실제로 본 그림 (2026-12-08)**: `Fig. 1` `Fig. 2` `Fig. 3` `Fig. 4` (`Fig. 4f` 확대 판독 포함) `Fig. 5` `Fig. 6` · `Fig. S1` `Fig. S2` `Fig. S3` `Fig. S4` `Fig. S7` `Fig. S8` `Fig. S9` `Fig. S10` `Fig. S11` `Fig. S12` `Fig. S13` `Fig. S14` `Fig. S15` `Fig. S16` `Fig. S17` `Fig. S18` `Fig. S19` `Fig. S20` `Fig. S21` — **그림 25 장 / 27 장** + 손 크롭한 표 4 장 (`Table S2` `Table S6` `Table S7` `Table S8` · 크롭 확인용) + Video S1 프레임 8 장 (1 fps · 저장소 밖).
> 안 본 것: `Fig. S5` `Fig. S6` (눌러 만든 복합양극 표면 · 단면 SEM/EDS) · 표 6 장 (`Table 1` `Table S1` `Table S3` `Table S4` `Table S5` `Table S9`) 은 이미지로 안 봤다 — **표 값은 전부 PDF 글자층**에서 옮겼다.
> 그림에서만 읽은 값 = **`figure-read ≈`** · 그림 안에 인쇄된 숫자 (예 `Fig. S19` σ_e · `Fig. S2` R 값) = **'그림 속 인쇄값'** · 논문 숫자로 우리가 계산한 것 = **'우리 산술'** · 일반 지식으로 단 주석 = **'우리 주석'**.

---

## 0. 이 digest 를 읽는 법 — 이번 요청의 읽기축

이 논문은 성능 논문 (1165 mAh g⁻¹ · 6200 사이클) 이지만, 우리 트랙이 필요로 하는 것은 성능이 아니라 **"Cu⁺ · I⁻ 를 넣으면 Li₂S 의 무엇이 어떻게 바뀌었다고 했고, 그 근거가 무엇인가"** 다. 그래서 축을 넷으로 나눴다.

1. **조성 · 자리 · 보상** (§3a · §5.2–5.5): Cu : I 비 · 고용 한계 · 공공이 실제로 관측됐나.
2. **수송 측정** (§3b · §5.11–5.12): 무엇을 · 어떤 셀에서 · 몇 ℃ 에서 쟀나 — G1 '방향' 의 원료.
3. **DFT** (§4 · §5.13): 1.71 → 0.6 eV 가 어떤 계산인가.
4. **'redox medium'** (§5.9 · §6): Cu⁺ ↔ Cu²⁺ 주장이 띠틈 상태 이야기인지 산화환원 이야기인지, 근거는 무엇인지.

| 논문 주장 (초록 · 본문) | 근거 | 판정 (원문 대조) |
|---|---|---|
| Cu⁺ · I⁻ 가 Li₂S 격자에 고용된다 (x ≤ 15) | XRD 단일상 (`Fig. 1f`) · Rietveld (`Fig. 1g` · `Fig. S2` · `Table S2`–`Table S6`) · Raman 425 cm⁻¹ · XPS 이동 | ⚠ **부분** — 단일상 · x 5 → 15 격자 −0.10 % 는 보인다. 그러나 I 점유는 명목값 그대로 · esd 없음 · 실험실 X 선은 Li 를 거의 못 본다 |
| I⁻ 치환이 Li 공공을 만들고 *"The vacancy is beneficial for the conduction of Li-ions"* | 본문 1 문장 + `Table S2`–`Table S5` | 🔴 **증거 없음** — 정련된 8c 점유 0.838 · 4b 점유 0.324 가 x 5 · 10 · 15 와 **x 20 의 무도핑 Li₂S 상까지 똑같다**. 8c 빈자리 (8 × 0.162 = 1.296) = 4b 로 옮긴 양이온 (4 × 0.324 = 1.296) — Frenkel 형 고정 모형이고, 양이온 합이 8.00/셀로 고정이라 도핑 셀은 +0.2/+0.4/+0.6 e/셀 전하가 남는다 (우리 산술 · §5.3) |
| 전자전도도가 "5 자릿수" (초록) · "5–8 자릿수" (본문) 오른다 | DC 분극 (`Fig. S19`) | ✅ **방향은 이 논문에서 제일 견고** — 그림 속 인쇄값으로 4.45 (x5) · 5.41 (x10) · **7.28 (x15)** · 6.18 (x20) 자릿수. ⚠ 인가 전압 · 시편 두께 · 면적 미기재 · x0 만 σ/I 비가 ≈100 배 다르다 (§5.12) |
| Li⁺ 확산계수가 2 자릿수 오른다 | CV Randles–Sevcik (`Fig. 4` · `Table 1`) | ⚠ **크기는 정규화 의존** — 식 (5) 가 말한 A = 활물질 질량 × BET 를 적용하면 x15/x0 ≈ 1.4–3.7 배 (`Fig. 4f` 기울기 figure-read · 우리 산술). `Table 1` 의 156–175 배는 BET 비 (7.9) 가 빠진 A 와 맞는다. x0 은 20 h 볼밀을 안 한 상용 Li₂S (BET 2.34 vs 16.3–19.2 m² g⁻¹) |
| *"Cu⁺ as a redox medium greatly improves the reaction kinetics"* | ex situ XPS Cu 2p (`Fig. 3d`) · 반응식 (1)–(4) | ⚠ **약함** — 'Cu²⁺' (932.8 eV) 를 shake-up 위성 없이 판정했고 그림 창 (920–940 eV) 이 위성 영역 (940–945 eV) 을 뺀다 · Cu LMM 없음 · 띠틈 상태 · DOS 계산 0 (§6) |
| DFT: 장벽 1.71 → 0.6 eV | VASP-PBE CI-NEB (`Fig. 5`) | 🔴 **보고량 정의 불충분** — 셀 · 원자 수 · 보상 (Li 제거) · 전하 · 이완 방식 미기재 · 끝점 비대칭 (figure-read +0.40/+0.29/+0.19/+0.16 eV) · 1.71 eV 면 x0 셀의 175 mAh g⁻¹ 를 설명 못 한다 (홉 수 검산 · §3c) |
| 성능 (0.02 C 1165.23 · 2 C 592.75 · 6200 cyc 84.41 %) | `Fig. 2` · `Table S8` | ✅ 그림과 숫자는 맞는다. ⚠ 용량 분모 = **Li₂S 질량만** (x15 활물질의 42.2 wt% 인 CuI 제외) · LPSCl 분해 용량 (`Fig. S9`) · Cu 산화 몫 (≤ 103 mAh g⁻¹_Li₂S) 이 섞일 수 있다 |

> 🔑 **한 줄로**: 이 논문이 *잰* 것은 전자전도도 (크게 오름) · 겉보기 CV D · 셀 용량이고, *주장한* 기구 (I⁻ → V_Li → Li 수송 · Cu⁺ redox medium · 장벽 1.71 → 0.6 eV) 는 셋 다 직접 측정이나 정의된 계산으로 뒷받침되지 않는다. 우리 카드 E1–E3 (중성 셀 · 공공 명시) 가 그 사슬을 처음으로 시험하는 셈이다.

---

## 1. 한 줄 요약

볼밀 20 h 로 만든 (100−x)Li₂S–xCuI (x = 5–25) 에서 x ≤ 15 는 XRD 상 단일 반형석 (Fm-3m) 상이고, 최적 x = 15 양극 (LPSCl · VGCF 와 50 : 40 : 10) 은 Li–In 반쪽셀 25 ℃ 에서 0.02 C 1165.23 mAh g⁻¹_Li₂S (맨 Li₂S 174.61 의 6.67 배) · 2 C 592.75 · 2 C 6200 사이클 84.41 % · Si–C 완전셀 0.05 C 1082.7 mAh g⁻¹ 를 낸다. 저자들은 그 원인을 (i) I⁻ 치환이 만든 Li 공공, (ii) Cu⁺ 의 bulk redox medium 역할 (ex situ XPS 의 Cu⁺ ↔ Cu²⁺), (iii) DFT 장벽 1.71 → 0.6 eV 로 설명하지만 셋 다 이 논문 안의 증거가 약하고, **가장 견고한 측정 결과는 전자전도도 9.44×10⁻¹⁴ → 1.78×10⁻⁶ S cm⁻¹ (x15) 상승**이다.

---

## 2. 메타 / 동기 / 질문

- **문제의식** (서론): Li₂S 양극은 이론 1167 mAh g⁻¹ · 첫 충전에 수축 (S → Li₂S 팽창 ≈80 % 의 반대) · 음극 Li 원 불필요 (무음극 · Si 음극과 짝) 라는 장점이 있지만, 전자 · 이온 전도도가 낮아 상온 이용률이 낮고 기존 연구는 60 ℃ 에서 돌렸다 ([19]–[24]). 전이금속 황화물 (CuS · MoS₂ · Li₂TiS₃ · TiS₂ …) 은 rate 를 올리는 대신 용량 · 전압을 깎고, redox mediator 연구는 *"solid-solid interfacial"* 매개체뿐이며 *"bulk redox mediator"* 는 덜 연구됐다고 본다.
- **가설**: 금속 양이온 (Cu⁺) 과 할로젠 음이온 (I⁻) 을 함께 Li₂S 격자에 넣으면 (a) 공공 · 장벽 감소로 Li⁺ 수송이, (b) Cu⁺ 의 산화환원으로 반응 속도가 오른다.
- **방법 선택**: 확장 가능한 볼밀 (20 h · 510 rpm) · Li–In 반쪽셀 · CV 로 D · DC 분극으로 σ_e · ex situ XRD/XPS 로 기구 · DFT CI-NEB 로 장벽 · Si–C 완전셀 · 파우치.
- **답** (저자): 최적 x = 15 · *"Cu⁺, as a bulk redox medium, greatly activates the electrochemical redox reaction of Li₂S"* · *"Cu⁺ and I⁻ co-doping improve the electronic conductivity of the composite and reduce the Li-ion migration barrier"* (결론).
- **이 논문이 하지 않은 것** (우리에게 중요): 도핑 Li₂S 자체의 **이온전도도 (차단 전극 EIS) 0** · **온도 의존 (Ea 실험) 0** · 대조군 (Cu₂S · LiI · CuS · CuCl · CuBr) 의 **XRD · σ_e 0** (용량 곡선만 · CuX 는 CV D 만) · 띠틈 · DOS · 결함 형성에너지 계산 0 · 중성자 · 고체 NMR 등 Li 자리 직접 측정 0 · 조성 정량 (ICP · EDS 정량) 0.

---

## 3. 핵심 수치 총정리 ★

> 전위 기준 = **Li–In** (본문 · 그림 전부 "V vs Li⁺/Li-In"). 논문은 Li⁺/Li 환산을 적지 않는다 — 통상값 +0.62 V 로 옮길 때는 **우리 환산**이라고 밝힌다 (0.9–2.4 V vs Li–In ≈ 1.52–3.02 V vs Li⁺/Li).
> 용량 분모 = **Li₂S 질량** (실험절 *"obtained by calculating the active material of Li₂S"*) · 1 C = 1167 mA g⁻¹.

### 3a. 조성 · 구조 (명목 · 정련)

| 항목 | x = 5 | x = 10 | x = 15 | x = 20 | x = 25 | 출처 |
|---|---|---|---|---|---|---|
| 명목 화학식 (음이온 100 개당) | Li₁₉₀Cu₅S₉₅I₅ | Li₁₈₀Cu₁₀S₉₀I₁₀ | Li₁₇₀Cu₁₅S₈₅I₁₅ | Li₁₆₀Cu₂₀S₈₀I₂₀ | Li₁₅₀Cu₂₅S₇₅I₂₅ | 우리 산술 ((100−x)Li₂S + xCuI) |
| Cu : I | 1 : 1 | 1 : 1 | 1 : 1 | 1 : 1 | 1 : 1 | 전구체가 CuI 하나 — 다른 비는 시험 안 함 |
| 명목 V_Li / 음이온 (8c 빈자리 비율) | 0.05 (2.5 %) | 0.10 (5.0 %) | 0.15 (7.5 %) | 0.20 (10 %) | 0.25 (12.5 %) | 우리 산술 (Cu⁺_Li 중성 · I⁻_S +1 ↔ V_Li −1 가정) |
| Cu/(Li+Cu) | 2.6 % | 5.3 % | 8.1 % | 11.1 % | 14.3 % | 우리 산술 |
| 활물질 중 CuI wt% | 17.9 | 31.5 | **42.2** | 50.9 | 58.0 | 우리 산술 |
| XRD 상 | 단일 Li₂S | 단일 Li₂S | 단일 Li₂S | Li₂S + CuI (111) (25–27°) | Li₂S + CuI 뚜렷 | `Fig. 1f` · 본문 p3–4 |
| a (Å) · V (Å³) | 5.717(1) · 186.85(10) | 5.7164(5) · 186.80(5) | 5.7115(6) · 186.32(6) | — (2 상 정련) | — | `Table S6` |
| Rp / Rwp / S (표) | 2.59 / 3.35 / 1.08 | 2.53 / 3.26 / 1.07 | 2.71 / 3.51 / 1.21 | — | — | `Table S6` |
| Rwp / Rexp / Rp (그림 속 인쇄값) | 3.38 / 3.11 / 2.63 | **3.49** / 2.90 / 2.68 | (`Fig. 1g`) | 3.107 / 2.970 / 2.463 | — | `Fig. S2` — x10 Rwp 표 3.26 ≠ 그림 3.49 |
| 8c 점유 (Li + Cu) | 0.813 + 0.025 = **0.838** | 0.796 + 0.042 = **0.838** | 0.771 + 0.067 = **0.838** | Li₂S 상 0.838 (Cu 없음) | — | `Table S2`–`Table S5` |
| 4b 점유 (Li + Cu) | 0.314 + 0.010 = **0.324** | 0.308 + 0.016 = **0.324** | 0.298 + 0.026 = **0.324** | Li₂S 상 0.324 | — | 같은 표 |
| I 점유 (4a) | 0.05 | 0.10 | 0.15 | Li₂S 상 0 · CuI 상 따로 | — | = 명목값 |
| 정련 양이온 / 셀 (명목) | 8.00 (7.80) | 8.00 (7.60) | 8.00 (7.40) | 8.00 | — | 우리 산술 |
| 정련 Cu / 셀 (명목) | 0.24 (0.20) | 0.40 (0.40) | 0.64 (0.60) | — | — | 우리 산술 |
| 정련 모형의 전하 | +0.20 e/셀 | +0.40 e/셀 | +0.60 e/셀 | 0 | — | 우리 산술 |
| BET (m² g⁻¹) — x0 = 2.3355 | 17.0474 | 19.1575 | 18.5035 | 16.3065 | n/a | `Table S1` |

- x 20 정련 (`Table S5`) 은 2 상: CuI 상 (Cu 4a 점유 1 · I 16e x = 0.25498 점유 0.25 — 무질서 분할 모형) + Li₂S 상 (S 4a 1 · Li1 8c 0.838 · Li2 4b 0.324).
- 입자 크기: 상용 Li₂S 2–5 µm (불규칙) → 85Li₂S–15CuI 1–2 µm (`Fig. 1a` · `Fig. S1`).
- HRTEM 격자줄무늬 0.200 nm = (220) (`Fig. 1c`) — a 5.7115 Å 의 d₂₂₀ = 2.019 Å 와 1 % 안 (우리 산술).
- Raman (`Fig. 1i`): Li₂S 183 · 368 · 488 cm⁻¹ ("Li–S units") · 도핑 후 368 cm⁻¹ 청색 이동 · **새 띠 425 cm⁻¹** ("Li/Cu–S/I" [55]) · CuI 는 650–150 cm⁻¹ 무피크.
- XPS 원료 비교 (`Fig. 1j`): Li₂S S 2p 160.1 (Li₂S) · 162.5 eV (Li₂S₂ — 표면 산화) · Li 1s 54.4 (Li₂S) · 55.6 eV (Li–O) → 85Li₂S–15CuI S 2p **160.5 eV** · "Li 1s" 창에 50.8 (Li/Cu–S) · 49.1 eV (Li–I) 추가 · Cu 2p₃/₂ CuI 933.0 → 도핑 **932.2 eV** · I 3d 같은 방향 이동.

### 3b. 수송 (전부 25 ℃ 또는 "room temperature" · Ea 실험 없음)

| 양 | 방법 · 셀 | x = 0 | x = 5 | x = 10 | x = 15 | x = 20 | 출처 |
|---|---|---|---|---|---|---|---|
| σ_e (S cm⁻¹) | DC 분극 (전류–시간 600–1000 s) · 시편 · 전압 미기재 | 9.44×10⁻¹⁴ | 2.67×10⁻⁹ | 2.44×10⁻⁸ | **1.78×10⁻⁶** | 1.43×10⁻⁷ | `Fig. S19` 그림 속 인쇄값 (x0 은 본문도) |
| log₁₀(σ_e/σ_e,x0) | — | 0 | 4.45 | 5.41 | 7.28 | 6.18 | 우리 산술 |
| D_Li 양극 피크 (cm² s⁻¹) | CV Randles–Sevcik · 복합양극 Li–In 반쪽셀 · 0.1–1 mV s⁻¹ · 0.9–2.4 V | 1.329×10⁻¹² | 8.202×10⁻¹² | 1.425×10⁻¹⁰ | **2.332×10⁻¹⁰** | 1.069×10⁻¹⁰ | `Table 1` |
| D_Li 음극 피크 (cm² s⁻¹) | 같음 | 2.941×10⁻¹² | 1.135×10⁻¹¹ | 2.028×10⁻¹⁰ | **4.584×10⁻¹⁰** | 1.608×10⁻¹⁰ | `Table 1` |
| Ip–v^½ 기울기 (양극 · 음극) | `Fig. 4f` · y 축 이름은 확대 크롭 밖 (값만) | ≈0.014 · ≈0.019 | ≈0.029 · ≈0.034 | ≈0.106 · ≈0.127 | ≈0.120 · ≈0.167 | ≈0.070 · ≈0.088 | figure-read ≈ |

| 85Li₂S–15CuX | D 양극 (cm² s⁻¹) | D 음극 (cm² s⁻¹) | 출처 |
|---|---|---|---|
| X = Cl | 2.665×10⁻¹¹ | 3.891×10⁻¹¹ | `Table S9` |
| X = Br | 4.302×10⁻¹¹ | 1.094×10⁻¹⁰ | `Table S9` |
| X = I | 2.332×10⁻¹⁰ | 4.584×10⁻¹⁰ | `Table S9` (= `Table 1` x15) |

- 같은 명목 V_Li (0.15/음이온) 에서 I/Cl 비 8.8 배 (양극) · 11.8 배 (음극) (우리 산술).
- x5 → x10 에서 D 17 배 · x10 → x15 1.6 배 — 명목 공공은 2 배 · 1.5 배 (우리 산술).
- EIS (`Table S7` · 85Li₂S–15CuI 셀): R_e 35.92 / 43.31 / 43.70 Ω · R_ct 22.57 / 16.80 / 15.52 Ω · R_inf — / — / 19.21 Ω (사이클 전 / 1 회 후 / 500 회 후) · 등가회로 `Fig. S10b,c` (500 회 후에만 성분 하나 추가).
- GITT (`Fig. S18`): 0.1 C 5 분 펄스 · 2 h 휴지 · 곡선만 — **D 를 뽑지 않았다** (본문 *"show the same results"* 한 줄).
- 이온전도도 (도핑 Li₂S 자체) · 활성화에너지 · 전자/이온 전달수: **n/a (측정 없음)**.
- SE: LPSCl (자체 합성 [70]) 3.0 mS cm⁻¹ (RT).

### 3c. DFT (전부)

| 계 (논문 이름) | 모형 (논문 문장) | 장벽 (eV) | 끝점 E (eV) | 역방향 장벽 (eV) | 출처 |
|---|---|---|---|---|---|
| Li₂S ("LiS") | bulk | **1.71** (본문) · 최대 = 이미지 3 | ≈+0.40 | ≈1.31 | `Fig. 5a` · 본문 p8 |
| Cu-doped ("LiCuS") | *"same method"* (Cu 5 개로 추정) | ≈1.48 · 최대 = 이미지 4 | ≈+0.29 | ≈1.19 | figure-read ≈ |
| I-doped ("LiSI") | *"same method"* (I 5 개로 추정) | ≈0.85 · 최대 = 이미지 5 | ≈+0.19 | ≈0.66 | figure-read ≈ |
| Cu, I co-doped ("LiCuSI") | Li1 자리 Cu 4 · Li2 자리 Cu 1 · S → I 5 | **0.60** (본문 "0.6") · 최대 = 이미지 5 | ≈+0.16 | ≈0.44 | `Fig. 5a` · 본문 p8 · 실험절 |

- 경로: *"the Li-ion migrates between two different Li-ion sites (Li1 and Li2) along the stable Li2→Li1→Li2 route"* ([68] [69] 인용). 점 10 개 (0–9 · 중간 이미지 8 개 · figure-read). y 축 이름 *"Energy barrier (eV)"*, x 축 *"Reaction path"*.
- **홉 수 검산** (`D-2026-09-27-barrier-hop-count` · `tools/sei/collect_neb.py::hop_check` · ν₀ 10¹³ s⁻¹ **가정** · 298 K · 차수 검산이지 확산계수 · 전도도 아님):
  - **1.71 eV**: Γ ≈ 1.24×10⁻¹⁶ s⁻¹ · 평균 대기 ≈ 8.0×10¹⁵ s · 0.02 C 충전 50 h (1.8×10⁵ s) 동안 N ≈ 2.2×10⁻¹¹ 회.
  - **≈1.48 eV**: Γ ≈ 9.6×10⁻¹³ s⁻¹ · 평균 대기 ≈ 1.0×10¹² s · 50 h 동안 N ≈ 1.7×10⁻⁷ 회.
  - **≈0.85 eV**: Γ ≈ 4.3×10⁻² s⁻¹ · 평균 대기 ≈ 23 s · 50 h 동안 N ≈ 7.7×10³ 회.
  - **0.60 eV**: Γ ≈ 7.2×10² s⁻¹ · 평균 대기 ≈ 1.4 ms · 50 h 동안 N ≈ 1.3×10⁸ 회.
  - 1.71 대 0.60 eV 의 아레니우스 비 = **10^18.76** (298 K) — 같은 논문의 실험 D 비 (x15/x0) 는 10^2.24 (양극) · 10^2.19 (음극).
  - 맨 Li₂S 셀이 0.02 C 에서 174.61 mAh g⁻¹ (이론의 15 %) 를 내려면 반지름 1–2.5 µm 입자의 바깥 껍질 53–132 nm 를 Li 가 지나야 하고, 무작위 걸음으로 N ≈ (L/a)² ≈ 3×10⁴–2×10⁵ 홉이다 (a = 2.86 Å · 우리 산술). 1.71 eV 의 N ≈ 2×10⁻¹¹ 과 **15–16 자릿수 모순** — 1.71 eV 가 그 셀에서 Li 가 실제로 지나는 경로의 장벽이 아니라는 뜻이다 (입계 · 표면 · 비정질 경로가 있으면 풀리는 모순이고, 그 경우에도 '벌크 장벽 감소 → 성능' 사슬은 끊긴다).

### 3d. 셀 성능 (85Li₂S–15CuI · Li–In 반쪽셀 · 25 ℃ · 0.9–2.4 V vs Li–In)

| 조건 | 값 | 출처 |
|---|---|---|
| 0.02 C 첫 방전 · ICE | **1165.23 mAh g⁻¹** · 85.22 % (첫 충전 ≈1440 figure-read — 이론 초과분은 LPSCl 분해라고 함) | 본문 p4 · `Fig. S7` · `Fig. 2b` |
| x 별 0.02 C 첫 방전 · ICE | x0 174.61 (CE ≈75 % figure-read) · x5 409.75 · 54.33 % · x10 ≈690 · 66.66 % · x20 ≈890 · 74.06 % | 본문 · `Fig. 2a` · `Fig. S7` (ICE = 그림 속 인쇄값) |
| 율별 방전 (x15) | 0.02 C 1165.23 · 0.05 C 1059.93 · 0.1 C 997.17 · 0.2 C 943.35 · 0.4 C 877.99 · 0.6 C 835.93 · 0.8 C 794.26 · 1 C 752.53 · 2 C 592.75 | 본문 p4 (`Fig. 2b`) |
| rate 이력 (x5 · x10 · x20) | 1 C ≈330 · ≈420 · ≈595 → 0.05 C 복귀 ≈500 · ≈645 · ≈815 (x5 는 처음보다 높게 복귀) · x15 복귀 ≈1050 | `Fig. 2c` figure-read ≈ |
| 0.2 C (0.24 mA cm⁻²) 500 cyc | 처음 853.73 (`Table S8`) → ≈900 (≈330 cyc 이후 유지) · 500/105 % · CE ≈100 % | `Fig. 2d,e` · `Table S8` |
| 85Li₂S–15LiI 0.2 C | ≈400 mAh g⁻¹ (≈135 cyc 까지) | `Fig. 2e` figure-read ≈ |
| 2 C (2.4 mA cm⁻²) 장기 | 0.2 C 100 cyc 활성화 뒤 588.52 → 최대 643.52 (271 cyc) → 496.77 (6200 cyc) = **84.41 %** · 중간 전압 1.27 → 1.21 V (처음 1000 cyc) | 본문 p6 · `Fig. 2f,g` (그림 속 *"84.41%@6200"*) |
| 고로딩 0.2 C | 3 mg cm⁻² 931.05 mAh g⁻¹ · 100 cyc 87.94 % / 5 mg cm⁻² 807.6 mAh g⁻¹ · **4.07 mAh cm⁻²** · 100 cyc 81.22 % (`Table S8`) · 5 mg 에서 방전 평탄 둘 | 본문 p6 · `Fig. 2h,i` |
| 5 mg 방전 1.4 V 의 상 | Cu₁.₉₆S (PDF#12-0174) 로 귀속 · *"The plateau around 1.8 V might be attributed to the formation of Cu1.96S. This work will be carried out in our following works."* | `Fig. S12` · 본문 p6 |

- 초록 *"84.58% capacity retention after 6200 cycles"* ≠ 본문 · 그림 84.41 % · `Table S8` 은 "6000/84.41 %".
- 초록 *"6.65 times that of pristine"*: 1165.23/174.61 = 6.67 (우리 산술).

### 3e. 대조군 (전부 볼밀 20 h · 같은 양극 조성 · 같은 셀 · 25 ℃ — XRD · σ_e 는 없음)

| 시료 | 명목 Cu/음이온 | 명목 V_Li/음이온 | 0.02 C 방전 | 1 C 방전 | 1 C / 0.02 C | 출처 |
|---|---|---|---|---|---|---|
| Li₂S (x0 · **20 h 볼밀 안 함**) | 0 | 0 | 174.61 | ≈64 | ≈37 % | `Fig. S8` (0.02 C 는 본문값) |
| 92.5Li₂S–7.5Cu₂S (Cu 만) | 0.15 | 0 | ≈745 | ≈160 | ≈21 % | `Fig. S13` figure-read ≈ |
| 85Li₂S–15LiI (I 만) | 0 | 0.15 | ≈485 (첫 충전 ≈920 · ≈2.05 V 긴 평탄) | ≈345 | ≈71 % | `Fig. S11` figure-read ≈ |
| 85Li₂S–15CuS (Cu²⁺ 명목) | 0.15 | 0.15 (Cu²⁺_Li 이면) | ≈145 | ≈22 | ≈15 % | `Fig. S14` figure-read ≈ |
| 85Li₂S–15CuCl | 0.15 | 0.15 | ≈815 | ≈315 | ≈39 % | `Fig. S15a` figure-read ≈ |
| 85Li₂S–15CuBr | 0.15 | 0.15 | ≈1015 | ≈555 | ≈55 % | `Fig. S15b` figure-read ≈ |
| 85Li₂S–15CuI (x15) | 0.15 | 0.15 | 1165.23 | 752.53 | 64.6 % | 본문값 |

- 85Li₂S–15CuBr 0.2 C 100 cyc: ≈1015 → ≈790 (≈20 cyc) → ≈815 (100 cyc) · CE ≈100 % (`Fig. S15c` figure-read ≈).
- 본문 해석: I 만 = *"larger polarization voltage and a lower specific capacity … sluggish conversion kinetics"* · Cu 만 = *"significantly lower"* → *"I⁻ plays a positive role"* · Cu²⁺ = *"does not have any enhancement effect"* · 할로젠 = 전기음성도가 낮을수록 용량 ↑ (*"the stronger the electronegativity of halogen ions, the stronger the interaction with Li-ions"* — 추측 문장).

### 3f. 기구 (ex situ · 85Li₂S–15CuI · 0.05 C)

- XRD (`Fig. 3b`): 충전 완료 (상태 3) 에서 Li₂S 계 회절 소실 (비정질 생성물) · 방전 완료 (상태 5) 에 *"reappeared, accompanied by a decrease in crystallinity"* — 그림에서 상태 5 의 27° 피크는 상태 1 보다 **훨씬 약하다** (figure-read).
- S 2p (`Fig. 3c`): 상태 1 S²⁻ + PS₄³⁻ (LPSCl) → 상태 2 (SOC 50 %) S²⁻ 소실 · Li₂Sₙ 등장 → 상태 3 S⁰ (163.5 eV · *"long sulfur chain or amorphous sulfur molecule"*) → 상태 4 S⁻ · S²⁻ → 상태 5 S²⁻ + PS₄³⁻ (S²⁻ 세기 줄어듦).
- Cu 2p₃/₂ (`Fig. 3d` · 그림 라벨 *"Cu 2p2/3"* 는 오기): 상태 1 Cu⁺ (+ 표면 환원 Cu 소량) → 상태 2 'Cu²⁺' 932.8 eV 등장 → 상태 3 Cu²⁺ 만 → 상태 4 Cu⁺ 재등장 → 상태 5 Cu⁺. 그림의 'Cu⁺' 중심 ≈931.3 eV · 'Cu²⁺' ≈932.6–932.8 eV (figure-read ≈ — 원료 분말 `Fig. 1j` 의 본문값 932.2 eV 와 ≈0.9 eV 차) · x 창 920–940 eV.
- I 3d (`Fig. 3e`): 619.2 · 630.6 eV (Li–I) · 충전 완료에서 약간 높은 쪽 이동 → *"the valence changes of S and Cu affect the chemical environment of I"*.
- 반응식 (*"without considering appropriate stoichiometry"*):
  - 충전 (양극) (1): 2Li₂S–CuI → 3Li⁺ + S⁰ + CuS + LiI + 3e⁻
  - 방전 (양극) (3): 3Li⁺ + S⁰ + CuS + LiI + 3e⁻ → 2Li₂₋ₓCuₓS–LiI
  - (2) · (4) = Li–In 쪽 Li⁺ + e⁻ ⇌ Li.
- *"Cu⁺ triggers the kinetic process faster than the Li₂S bulk phase, thus forming a 'highway' for Li-ions transport"* — 근거 측정 없음.

### 3g. 완전셀 · 파우치 (85Li₂S–15CuI | LPSCl | Si–C)

| 항목 | 값 | 출처 |
|---|---|---|
| Si–C 음극 단독 | 1561.34 mAh g⁻¹ · ICE 90.73 % | `Fig. S20` · 본문 p8 |
| 완전셀 (펠릿 · 0.5–3.0 V) 0.05 C | 1082.7 mAh g⁻¹_Li₂S · ICE 85.2 % | `Fig. 6d` · 본문 p8 |
| Q₁C/Q₀.₁C · 2 C 이용률 | 70.92 % · 41.64 % (≈486 mAh g⁻¹ · 우리 산술) | 본문 p10 |
| 0.5 C 400 cyc (25 ℃) | **97 %** · 로딩 Li₂S 1.26 · Si–C 1.68 mg cm⁻² | `Fig. 6f` (로딩 = 그림 속 인쇄값) |
| 파우치 (양극 25 × 28 mm · 음극 27 × 30 mm) 0.05 C | **16 mAh** · 998.79 mAh g⁻¹ · 로딩 Li₂S 2.29 · Si–C 2.44 mg cm⁻² | `Fig. 6g` · 본문 p10 — 16 mAh ÷ 998.79 = 16.0 mg ÷ 7.0 cm² = 2.29 mg cm⁻² 로 자기 일관 (우리 산술) |
| 파우치 사이클 | 60 cyc 63 % (*"preparation process … needs to be further improved"*) · 캡션은 0.1 C | `Fig. S21` · 본문 p10 |
| 이론 N/P (로딩이 활물질 기준이라는 가정) | 펠릿 ≈1.78 · 파우치 ≈1.43 | 우리 산술 |
| 안전 시험 | 충전 상태 파우치를 가위로 자르며 LED 점등 (`Fig. 6h` · Video S1) | 정성 |

> Video S1 (7.6 s · 1 fps 8 장을 저장소 밖에서 봄): 충전된 파우치를 실험대 위에서 가위로 두 번 자르고, 핀셋으로 LED 다리를 탭에 눌러 붉은 LED 가 켜지는 장면. 연기 · 불꽃 · 부풂은 화면에 안 보인다. 전압 · 온도 기록 · 자른 위치와 전극의 관계는 없다 — **정성 시연이지 안전 시험 결과가 아니다**.

---

## 4. 계산 방법 (DFT) ★★ — 적힌 것 전부 + 안 적힌 것 전부

### 4a. 적힌 것 (실험절 *Theory Calculation* · 본문 p8 결과 문단)

| 항목 | 값 |
|---|---|
| 코드 | VASP |
| 범함수 | GGA-PBE (*"for structural relaxation"*) |
| 컷오프 | 450 eV |
| k 점 | 3 × 3 × 3 |
| 수렴 | 힘 < 0.02 eV Å⁻¹ (*"−0.02 eV Å⁻¹"* — VASP EDIFFG 음수 표기 · 우리 주석) · 에너지 10⁻⁶ eV |
| 모형 | *"The calculation models were built based on the bulk model of LiS. Four Li atoms were replaced with Cu on the site of Li1, one Li atom with Cu on the site of Li2, and five S atoms with I for LiCuSI. LiCuS and LiSI models were based on the same method."* |
| 전이상태 | CI-NEB (*"to estimate the Li diffusion barrier"*) |
| 경로 | Li2 → Li1 → Li2 (*"stable … route"* · [68] Zhou *Small* 2024 · [69] Catti *PRB* 2000) |
| 결과 | 1.71 (Li₂S) · 0.6 eV (Cu, I) · Cu 만 · I 만은 *"to varying degrees"* (수치 미기재 → `Fig. 5a` figure-read) |

### 4b. 그림에서만 드러나는 것 (`Fig. 5` · figure-read)

- NEB 점 10 개 (끝점 2 + 중간 8). 최대 위치가 계마다 다르다 (Li₂S 이미지 3 · Cu 4 · I 와 Cu,I 5) — 같은 대칭 경로라면 최대가 가운데 와야 한다.
- **끝점 에너지가 0 이 아니다**: +0.40 (Li₂S) · +0.29 (Cu) · +0.19 (I) · +0.16 eV (Cu,I). 순수 Li₂S 에서 같은 종류 자리 사이 홉 (공공 홉 · 8c → 8c) 이면 끝점 에너지가 같아야 한다. 0.40 eV 비대칭은 (i) 끝점이 서로 다른 자리 (예: 8c ↔ 4b) 이거나 (ii) 끝점이 이완되지 않았다는 뜻이다. 둘 중 무엇인지 논문으로 못 가린다.
- `Fig. 5b`: 입방 슈퍼셀 하나 (변 위에 S 가 여럿 — 관례상 conventional 2 × 2 × 2 로 보이나 원자 수 미기재) · Li 초록 · S 주황 · Cu 청록 · I 보라 · 경로 = 파란 구슬 사슬이 b 축 투영에서 **대각선 직선**. ⟨100⟩ 방향 8c → 8c 홉은 이 투영에서 가로 · 세로 · 점으로 보여야 하고, 대각선은 ⟨111⟩ 형 (8c ↔ 4b) 과 맞는다 — 단 투영 하나로는 못 가린다 (우리 판독).
- "Li1 · Li2" 는 Rietveld 의 자리 이름 (Li1 = 8c 사면체 · Li2 = 4b 팔면체 — `Table S2`–`Table S5`) 과 같다. 모형의 Cu 배분 (Li1 4 : Li2 1) 도 Rietveld 의 Cu 배분 (8c : 4b ≈ 5 : 1 per 셀) 과 맞는다 → **DFT 셀이 Rietveld 의 Frenkel 형 모형 (4b 에 Li) 을 그대로 썼을 가능성** (우리 추정 · 확인 불가). 그렇다면 경로 'Li2 → Li1 → Li2' 는 공공 홉이 아니라 침입형 (팔면체 ↔ 사면체) 이동이다.

### 4c. ⛔ 안 적힌 것 (재현 불가 목록 — 전부 n/a)

- 슈퍼셀 크기 · 원자 수 · 격자 (DFT 이완 a 또는 실험 a) · 고정 셀 대 vc-relax.
- **전하 보상**: S → I 5 개를 넣으면서 Li 를 빼지 않았으면 셀에 전자 5 개가 남는다 (n 형 · 금속성) — Li 5 개를 뺐다는 문장이 없다. 'I 만' 모형도 같다. Cu 만 모형 (등가 치환) 은 중성.
- 셀 전하 · 배경 전하 · jellium 여부.
- PAW 데이터셋 (Li_sv 등) · 스핀 분극 · DFT+U (Cu d) · vdW 보정.
- 도펀트 배치 (5 개의 상대 위치 · 이동 Li 와의 거리) · 배치 수 (하나뿐인지).
- NEB 스프링 · 이미지 수 (그림으로 8 개) · 수렴 기준 · 끝점 이완 여부.
- 띠틈 · DOS · 결함 형성에너지 · 용해 에너지 · 공공–도펀트 결합 — **계산 0**.
- MD · AIMD · MLIP — **0** (그러므로 짧은 MD '무반응' 관측창 규율은 해당 없음).

> ⇒ **보고량이 정의되지 않았다** (우리 규율: 허용 상태가 여럿인데 선택 규칙이 없으면 스칼라 보고량은 정의되지 않는다). "장벽 0.6 eV" 는 *어떤 결함 (공공 · 침입 · 전자 과잉) 의 · 어느 경로 · 어떤 전하 상태* 의 값인지 모른다.

---

## 4′. 실험 방법 (우리가 같은 축을 비교할 때 필요한 조건)

- **합성**: Li₂S (99.9 %) + CuI (99.95 %) (대조: LiI · Cu₂S · CuS · CuCl · CuBr) · 행성형 볼밀 (XQM-2) **20 h · 510 rpm · Ar** · ZrO₂ 볼 (지름 4 mm) : 시료 = 20 : 1 (w/w) · 열처리 없음. 표기 (100−x)Li₂S–xMY.
- **양극 복합체**: 도핑 Li₂S : LPSCl : VGCF = **50 : 40 : 10** (wt) · 볼밀 10 h · 510 rpm · Ar (본문 p4 의 "5 : 1 : 4" 는 활물질 : VGCF : LPSCl 순서 — 같은 값). 본문 p4 는 복합체를 "x = 5, 10, 15, 20, 25" 로 적었고 x0 복합체의 제조는 따로 적지 않았다.
- **건식 막 (완전셀)**: 복합체 : PTFE = 99 : 1 · 막자 10 분 전단 → 열 롤러.
- **Si–C 음극**: Si–C : LPSCl : VGCF : PVDF-HFP = 63 : 29 : 5 : 3 · 부틸 부티레이트 (분자체 건조) · 고형분 40 wt% · 탄소 코팅 Cu 박 · 110 ℃ 진공 12 h · 그 위에 SE 층 (PVDF-HFP-BB 겔) ≈40 µm → 셀 가압 후 20 µm.
- **반쪽셀 (펠릿)**: 지름 10 mm PEEK 몰드 · LPSCl 65 mg 50 MPa → 양극 3.5 mg 얹어 490 MPa → In 200 µm + Li 100 µm (지름 7 mm) 100 MPa → 측정 중 50 MPa.
  - ⚠ 로딩 장부: 3.5 mg × 50 % × 57.8 wt% (x15 의 Li₂S) = 1.01 mg Li₂S ÷ 0.785 cm² = **1.29 mg cm⁻²** (우리 산술). 논문의 "1.0 mg cm⁻²" 와 `Fig. 2d` 의 "0.2 C (0.24 mA cm⁻²)" 는 1.0 mg 을 1 cm² 로 나눈 값과 맞는다 (면적 처리 의문 · 면용량은 오히려 과소 보고 쪽).
- **완전셀**: LPSCl 65 mg 50 MPa → Si–C 시트 (지름 10 mm) 와 건식 양극 (10 mm) 을 양쪽에 놓고 490 MPa → 측정 중 50 MPa. 파우치: 적층 490 MPa 냉간 · 진공 밀봉 · 50 MPa 틀.
- **전기화학**: CC 2.4 V 충전 → 0.9 V 방전 (vs Li–In) · 25 ℃ 항온 · EIS 0.01 Hz–1 MHz · 15 mV · Zview2 · GITT 0.1 C 5 분 / 휴지 2 h · CV 0.1–1 mV s⁻¹.
  - ⚠ `Fig. S18` GITT 펄스 간격은 ≈50 mAh g⁻¹ (figure-read) 인데 0.1 C × 5 분 = 9.7 mAh g⁻¹ 여야 한다 (우리 산술) — 프로토콜 또는 분모가 본문과 다르다.
  - ⚠ σ_e 를 "DC resistance meter (BT3562A)" 로 쟀다고 적었는데 이 계측기는 1 kHz 교류 내부저항계 (우리 주석) 이고 `Fig. S19` 는 정전압 전류–시간 곡선이다 — 실제 장비 · 인가 전압 · 시편 (분말 펠릿 두께 · 면적 · 전극) 미기재.
- **D (Randles–Sevcik)**: Ip = 0.4463 (F³/RT)^½ n^{3/2} A D^½ C v^½ · *"A is the specific surface area of the active material in the electrode (cm²): mass of the active material multiplied by the specific surface area of the active material"* · n · C 값 미기재.
- **분석**: SEM (S-4800) · TEM (H-7650) · EDS · XRD (Cu Kα · 0.01° · 본문 10–80° vs `Table S6` · `Fig. S2` 5–80° · 폴리이미드 막 밀봉) · Rietveld (GSAS II) · XPS (ESCALAB 250xi · 공기 차단) · Raman (조건 미기재) · BET.

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 형태 · 비표면적 (`Fig. 1a–e` · `Fig. S1` · `Table S1`)
SEM: 상용 Li₂S 2–5 µm 불규칙 → 볼밀 85Li₂S–15CuI 1–2 µm. TEM · HRTEM 0.200 nm (220) · FFT 고리 (입방). EDS S · I · Cu 균일 (`Fig. 1e` · `Fig. S1g–i`). BET 2.34 → 16.3–19.2 m² g⁻¹ (8 배).
> ⚠ **x0 만 활물질 단계의 20 h 볼밀을 안 했다.** 도핑 효과와 볼밀 (입자 크기 · 결함 · 비정질화) 효과가 x0 대 도핑 비교에서 섞인다. 같은 20 h 볼밀을 한 '맨 Li₂S' 대조가 없다. (대조군끼리 — Cu₂S · LiI · CuS · CuX · CuI — 는 같은 볼밀이라 서로 비교는 공정하다.)

### 5.2 상 · 고용 한계 (`Fig. 1f` · `Fig. S3`)
x = 0–15 는 Fm-3m Li₂S 만 · CuI (F-43m) 없음 → *"Cu⁺ and I⁻ doped into the Li₂S crystal to form a solid solution"*. x = 20 은 2θ 25–27° 에 CuI (111) 과 Li₂S (111) 이 갈라져 보이고, x = 25 는 CuI · Li₂S 피크 뚜렷. ⇒ **XRD 고용 한계는 x 15–20 사이** (볼밀 · 실온 조건). 복합양극 XRD (`Fig. S3`): x 5–20 은 Li₂S + LPSCl · *"Except for 75Li2S-25CuI"* — x 25 복합체에서 무엇이 빠졌는지 본문은 말하지 않는다.
> 우리 주석: 볼밀 20 h · 열처리 없음의 '고용체' 는 준안정일 수 있다. 우리 카드 E1 은 전구체를 CuI 가 아니라 **Li₂S 와 공존하는 상** (MP 껍질) 으로 잡는다 — CuI + Li₂S 가 LiI + Cu 황화물 쪽으로 교환하는 것이 내리막인지부터 봐야 한다 (확인할 질문 · 값 없음).

### 5.3 Rietveld — 공공은 관측됐나 ★★ (`Fig. 1g,h` · `Fig. S2` · `Table S2`–`Table S6`)
- 모형: S1 · I1 = 4a (0,0,0) · Li1 · Cu1 = 8c (¼,¼,¼) · Li2 · Cu2 = 4b (½,½,½). (반형석 Li₂S 의 정상 Li 자리는 8c 뿐이고 4b 팔면체는 비어 있다 — 우리 주석.)
- **x 5 · 10 · 15 의 자리별 총점유가 소수 셋째 자리까지 똑같다**: 8c 0.838 · 4b 0.324. x 20 의 Li₂S 상 (Cu · I 없음) 도 8c 0.838 · 4b 0.324. ⇒ 정련된 '공공' 은 도핑과 무관한 값이다.
- 8 × (1 − 0.838) = 1.296 = 4 × 0.324 — 8c 에서 빠진 양만큼 4b 에 앉혔다 (Frenkel 형). 양이온 합 = 8.00/셀 (명목 7.80 · 7.60 · 7.40) → 정련 모형은 전하 중성이 아니다 (+0.20 · +0.40 · +0.60 e/셀).
- I 점유 = 명목 (0.05 · 0.10 · 0.15) · Cu 점유는 8c : 4b 를 Li 와 같은 비율 (4b 몫 16–17 %) 로 나눴다 — 묶음 (constraint) 의 흔적 (우리 판독). esd 없음. 정련 변수: 구조 10 개 + 프로파일 12 · 14 · 18 개.
- 실험실 Cu Kα X 선에서 Li (Z = 3) 는 S (16) · Cu (29) · I (53) 옆에서 거의 안 보인다 (우리 주석) — 8c/4b 점유를 의미 있게 정련할 자료가 아니다.
- 격자: a 5.717(1) → 5.7164(5) → 5.7115(6) Å (x 5 → 15 · −0.10 %). 맨 Li₂S 의 같은 조건 정련값이 없어 '도핑 전후' 는 비교 불가. 우리 주석: I⁻ (6 배위 2.20 Å) 가 S²⁻ (1.84 Å) 자리에 들어가면 팽창 쪽이 자연스럽고 Cu⁺ (4 배위 0.60 Å) ≈ Li⁺ (0.59 Å) 이므로, 관측된 수축은 I 고용이 명목보다 적거나 · 공공 수축이 이기거나 · 시료 높이 오차 수준 (−0.0055 Å) 일 수 있다 — 못 가린다.
- R 값: x10 의 Rwp 가 `Table S6` 3.26 · `Fig. S2b` 3.49 (그림 속 인쇄값) — 같은 정련의 두 보고가 다르다. 2θ 범위도 본문 10–80° · 표 · 그림 5–80°.
- 본문은 *"The vacancy is beneficial for the conduction of Li-ions"* 한 문장 뒤 *"moderate Cu⁺, I⁻ co-doping does not significantly affect the crystal structure"* 로 넘어간다 — 공공 농도를 x 의 함수로 보인 자료는 없다.
> 🔑 ⇒ **명목 보상 (I⁻_S ↔ V_Li) 은 측정되지 않았다.** 우리 카드의 'Cu_Li + I_S + V_Li' 는 이 논문의 *명목* 조성을 옮긴 것이지 관측된 결함 화학이 아니다 (§11).

### 5.4 Raman (`Fig. 1i`)
183 · 368 · 488 cm⁻¹ 을 모두 "Li–S units" 로 · 도핑으로 368 cm⁻¹ 청색 이동 → *"the electron cloud density of Li/Cu–S/I is enhanced"* → *"the Cu⁺ is doped in the Li site, leading to the strengthening of the Li–S chemical bond"* · 새 425 cm⁻¹ = Li/Cu–S/I ([55] Kim & Martin 2019 인용).
> 우리 주석: 반형석 (Fm-3m) Li₂S 의 Raman 활성 모드는 하나 (F₂g · ≈370 cm⁻¹ 대) 뿐이다 — 183 · 488 cm⁻¹ 은 다른 귀속 (표면 다황화물 · S–S 신축 등) 이 필요하고, 425 cm⁻¹ 의 "Li/Cu–S/I" 귀속은 계산 · 표준 시료 없이 인용 하나에 기댄다. "Li–S 결합 강화" (Raman) 와 "장벽 감소" (DFT) 는 직관적으로 엇갈리는 서술인데 논문은 둘을 같이 쓴다.

### 5.5 XPS 원료 비교 (`Fig. 1j`)
S 2p 160.1 → 160.5 eV (*"some of the Li⁺ was substituted by Cu⁺. Because Cu⁺ is slightly more electronegative than Li⁺"*) · Cu 2p₃/₂ 933.0 (CuI) → 932.2 eV (*"some of the I⁻ was substituted by S²⁻"*) · I 3d 같은 방향.
> 🔴 "Li 1s" 창의 49.1 · 50.8 eV 성분 ("Li–I" · "Li/Cu–S") 은 **I 4d₅/₂ · 4d₃/₂** (스핀–궤도 분리 ≈1.7 eV) 와 위치 · 간격이 맞는다 (우리 주석) — 50.8 − 49.1 = 1.7 eV. Li 1s 로 읽으면 Li 화학 상태 근거가 생기지만, I 4d 라면 그 근거는 사라진다. 표면 민감 (수 nm) 측정이라 벌크 고용의 증거로 약하다는 점은 논문도 *"the chemical environment of the surface elements … changed obviously after ball-milled"* 로 인정한다.

### 5.6 반쪽셀 용량의 x 의존 (`Fig. 2a` · `Fig. S7` · `Fig. S8` · `Fig. S9`)
x0 174.61 → x5 409.75 → x10 ≈690 → **x15 1165.23** → x20 ≈890 (0.02 C · figure-read 포함). ICE 54.33 (x5) · 66.66 (x10) · 85.22 (x15) · 74.06 % (x20). 저자: x20 의 감소 = *"unreacted CuI"*. 이론 초과 첫 충전 = LPSCl 분해 (`Fig. S9`: LPSCl–VGCF/LPSCl/Li–In 셀이 0.02 C 에서 ≈97 mAh g⁻¹ — 분모 미기재 · figure-read ≈).
> ⚠ **`Fig. 2` 캡션의 a · b · c 가 패널과 다르다**: 패널 a = x 별 첫 용량 · CE 막대 · 패널 b = x15 의 0.02–2 C 곡선 · 패널 c = x 별 rate 이력. 캡션은 a = "charge–discharge curves", b = "rate capacity (x 5–20)", c = "x15 at different rates" 라고 적었다. 본문 서술은 패널과 맞는다.
> ⚠ 용량 분모가 Li₂S 질량이라 x 가 클수록 활물질 질량당 용량은 더 낮다 (x15 활물질 기준 = 1165.23 × 0.578 ≈ 673 mAh g⁻¹_활물질 · 우리 산술).

### 5.7 Rate · 장기 사이클 (`Fig. 2b–g` · `Fig. S10` · `Table S7`)
율별 9 점 (§3d) · 0.05 C 복귀 시 처음 값 근처 회복 (x15 ≈1050 figure-read). 0.2 C 500 cyc 은 오히려 올라간다 (≈840 → ≈900 · 105 %). 2 C 는 활성화 (최대 643.52 @271 cyc) 뒤 서서히 내려가 84.41 % @6200. EIS 는 500 cyc 뒤 R_ct 가 22.57 → 15.52 Ω 로 줄고 R_inf (19.21 Ω) 가 새로 붙는다 — 표의 이름 "R_inf" 가 그림 회로의 어느 성분인지 본문 설명 없음.
> I 만 (85Li₂S–15LiI) 0.2 C ≈400 mAh g⁻¹ (`Fig. 2e` figure-read) → 저자: *"sluggish conversion kinetics"*.

### 5.8 고로딩 (`Fig. 2h,i` · `Fig. S12`)
3 mg cm⁻² 931.05 · 5 mg cm⁻² 807.6 mAh g⁻¹ (4.07 mAh cm⁻²) · 5 mg 은 방전 평탄 둘 · 1.4 V 까지 방전한 양극 XRD 에 Cu₁.₉₆S (PDF#12-0174) 표지 (`Fig. S12`) — 표지 선들이 Li₂S · LPSCl 피크와 겹치는 자리에 있어 독립 증거가 약하다 (그림 판독). 저자 스스로 *"This work will be carried out in our following works"*.
> 우리 주석: 방전 중 Cu₁.₉₆S 가 따로 생긴다면 Cu 는 격자에서 빠져나와 **별도 상**으로 반응한다는 뜻이고, 이는 '격자 속 Cu⁺ 가 bulk redox medium' 이라는 그림과 긴장한다.

### 5.9 ex situ 기구 (`Fig. 3`) — 판정은 §6
요약은 §3f. 핵심: 충전 완료에서 Li₂S 계 회절이 사라지고 S⁰ (163.5 eV) · 'Cu²⁺' 만 남으며, 방전 완료에 S²⁻ · Cu⁺ 가 돌아온다 (S²⁻ 세기 · 결정성은 줄어서).

### 5.10 대조군 — 어느 성분이 무엇을 하나 ★ (`Fig. S11` · `Fig. S13`–`Fig. S16` · `Table S9`)
§3e 표의 패턴 (figure-read 포함):
1. **I 를 품은 시료** (I 만 71 % · CuI 65 % · CuBr 55 % · CuCl 39 %) 가 **Cu 만** (21 %) 보다 1 C/0.02 C 유지율이 높다 → 명목 V_Li 가 있는 쪽이 rate 에 유리하다는 패턴.
2. **Cu 를 품은 시료** (Cu 만 ≈745 · CuI 1165) 가 **I 만** (≈485) 보다 저율 용량 (이용률) 이 높다 → Cu 가 이용률 (전자 경로 또는 Cu 산화 몫) 쪽.
3. **CuS** (Cu²⁺ 명목) 는 맨 Li₂S 보다도 나쁘다 (≈145 · 15 %). 명목상 Cu²⁺_Li + V_Li 면 CuI 와 같은 공공이 생겨야 하는데 최악이다 — CuS 가 고용되지 않았을 수 있다 (XRD 없음 · 우리 주석: 코벨라이트 CuS 의 Cu 는 형식상 Cu⁺ 에 가깝다).
4. **같은 명목 V_Li 에서 할로젠 순서 I > Br > Cl** (용량 · 유지율 · CV D 모두) — D 차 8.8–11.8 배. 공공 수만으로는 D 가 정해지지 않는다 (또는 Cl · Br 은 덜 고용됐다 — XRD 없음).
> 🔑 ⇒ 패턴은 '공공 (I⁻) → 수송 · Cu → 이용률' 의 **두 요인 분리**와 맞는다. 그러나 대조군의 **상 (XRD) · σ_e** 가 없어 원인 귀속은 정성이다 — 우리 카드 G1 에 쓸 때는 '방향 패턴 (figure-read)' 으로만.

### 5.11 CV 로 낸 D (`Fig. 4` · `Table 1` · `Fig. S17`)
`Fig. 4a–e` (x 0–20 · 25 ℃ · 0.9–2.4 V · 0.1–1 mV s⁻¹) 의 최대 양극 · 음극 피크를 v^½ 에 대해 그린 `Fig. 4f` 는 직선 (6 점) → 식 (5) 로 D. x15 가 최대 (양극 2.332×10⁻¹⁰ · 음극 4.584×10⁻¹⁰ cm² s⁻¹) · x0 대비 *"two orders of magnitude"*. `Fig. S17` (x0 대 x15 · **30 ℃** · 0.1 mV s⁻¹) 은 피크 전위 차가 줄었다고 함 — `Fig. 4` 는 25 ℃ 인데 이것만 30 ℃.
- **정규화 점검 (우리 산술)**: D ∝ (기울기 / (A · C))². figure-read 기울기 비 x15/x0 ≈ 8.6 (x0 선이 거의 평평해 불확도 큼 · 8.6–13 으로 잡음). 식 (5) 의 정의대로 A = 질량 × BET 면 BET 비 7.92 가 들어가 **D 비 ≈ 1.4–3.7** (C 비 0.85–0.92 가정). `Table 1` 의 175 · 156 배 (√ = 13.2 · 12.5) 는 A 를 시료끼리 같게 둔 값과 맞는다. ⇒ "두 자릿수" 의 대부분은 **표면적 (볼밀) 차** 일 수 있다.
- 본문 *"The proportional relationship of peak currents … indicates that this is a reversible electrochemical reaction, i.e., the electrochemical reaction kinetics of the active material is faster than the diffusion rate of Li-ions"* — 복합양극 (SE 40 % · VGCF 10 %) 에서 Randles–Sevcik 의 평면 반무한 확산 가정은 맞지 않고, Ip ∝ v^½ 는 이온 · 전자 저항이 섞여도 나온다 (우리 주석). D 는 **겉보기 · 상대 지표**다.
- *"Due to the strong interaction between Li⁺ and S²⁻, the cathodic reaction has a higher Li-ion diffusion coefficient than the anodic reaction"* — 근거 없는 서술.

### 5.12 전자전도도 (`Fig. S19`) ★
그림 속 인쇄값: 9.44×10⁻¹⁴ (x0 · *"consistent with the value reported in the literature [48]"*) · 2.67×10⁻⁹ · 2.44×10⁻⁸ · **1.78×10⁻⁶** · 1.43×10⁻⁷ S cm⁻¹ (x 0 · 5 · 10 · 15 · 20). x20 감소 = 미반응 CuI.
- figure-read 정상 전류: x0 ≈1.5×10⁻⁷ µA (≈0.15 pA · 축 단위 "µA" 에 ×10⁻⁶ 눈금) · x5 ≈0.40 · x10 ≈3.95 · x15 ≈350 (1000 s) · x20 ≈25.9 µA.
- **σ/I 비 (같은 전압 · 같은 시편 기하면 같아야 한다)**: x5–x20 ≈ (5.1–6.7)×10⁻³ 인데 **x0 만 ≈0.63** (≈100 배) (우리 산술). ⇒ x0 은 다른 전압 · 다른 시편으로 쟀거나 단위가 어긋났다 — 조건 미기재라 못 가린다. 도핑 시료끼리의 비 (x5 → x15 2.8 자릿수) 는 전류 비와 맞아서 안정적이다.
- 기구 설명 없음 (Cu 3d 상태 · 정공 · 2 차상 · 표면 경로?) — 우리 카드 E4 (Δgap · 고정 점유 nscf) 와 결함 준위가 계산 쪽 짝이다.
> ✅ 이 논문의 **G1 후보 방향 중 가장 견고한 것**: "Cu⁺ · I⁻ 공도핑 → σ_e 증가 (x 15 까지 단조 · x 20 감소)". ⚠ x0 대비 '자릿수' 는 측정 조건 차 가능성 때문에 크기로 인용하지 않는다.

### 5.13 DFT NEB (`Fig. 5`) ★★
§3c · §4 참조. 본문: *"a Li-ion diffusion energy barrier of 1.71 eV for Li₂S, resulting in very limited migration … Both Cu doping and I doping can reduce the diffusion energy barrier of the material to varying degrees. When Cu and I are co-doped, the Li-ion migration barrier reaches the lowest value of 0.6 eV, which is consistent with the electrochemical performance."*
- 자기 실험과 차수 모순: 아레니우스 비 10^18.76 (298 K) 대 실험 D 비 10^2.2 · 1.71 eV 면 x0 셀이 50 h 동안 홉 N ≈ 2×10⁻¹¹ 회인데 175 mAh g⁻¹ 를 낸다 (§3c).
- 장벽 순서 (Cu 만 ≈1.48 > I 만 ≈0.85 > Cu,I 0.60) 는 대조군 rate 패턴 (I 쪽이 수송) 과 정성적으로 맞는다. 하지만 I 를 넣은 두 모형은 Li 제거 문장이 없어 **전자 과잉 셀**일 수 있고, 그러면 장벽 감소가 공공 때문인지 전자 때문인지 가를 수 없다. Cu 만 모형은 공공이 명목상으로도 없는데 장벽이 ≈0.23 eV 내려간다 — 그들의 장벽 감소가 공공 기구가 아니라는 단서.
- 끝점 비대칭 (+0.16–0.40 eV) — 대칭 경로 'Li2 → Li1 → Li2' 라는 서술과 맞지 않는다.
- 본문의 그림 참조 오류: *"Figures S11 and S12 … show the charge–discharge curves of the cell with I-doped Li₂S and Cu-doped Li₂S"* — Cu 만 곡선은 `Fig. S13` 이고 `Fig. S12` 는 XRD 다.
> 🔴 ⇒ **"1.71 → 0.6 eV" 는 Li₂S 공공 이동 장벽 (우리 E3) 과 같은 양이 아니다.** wu2026 리뷰 digest §10-② 의 질문에 대한 원문 답: *셀 · 보상 · 전하 · 이완이 안 적힌 4 계 CI-NEB 이고, 경로는 Rietveld 의 8c/4b 자리 이름을 따른 Li2 → Li1 → Li2 (공공 홉이 아닐 수 있다)*.

### 5.14 완전셀 · 파우치 · 안전 (`Fig. 6` · `Fig. S20` · `Fig. S21` · Video S1)
§3g. 단면 SEM/EDS (`Fig. 6b,c`) 로 세 층 밀착 · Al/Cu 집전체 (`Fig. 6a`). 0.05 C 1082.7 mAh g⁻¹ (ICE 85.2 %) · 0.5 C 400 cyc 97 % · 파우치 16 mAh (998.79 mAh g⁻¹) · 60 cyc 63 %.

---

## 6. 메커니즘 종합 · 'Cu⁺ redox medium' 주장 판정 ★

**저자의 그림** (본문 · 결론): Cu⁺ 와 I⁻ 가 Li₂S 격자에 들어가 → (I⁻) 공공 → 장벽 ↓ → Li⁺ 확산 ↑ · (Cu⁺) 충전 중 Cu⁺ → Cu²⁺ (CuS) 로 함께 산화되고 방전에 되돌아오며 *"triggers the kinetic process faster than the Li₂S bulk phase, thus forming a 'highway'"* → 이용률 · rate ↑ · 전자전도도 ↑.

**'redox medium' 은 무슨 뜻으로 쓰였나** — 이 논문의 "redox medium/mediator" 는 **띠틈 안 상태 (gap states) 이야기가 아니라 Cu 자신의 산화수 변화 (Cu⁺ ↔ Cu²⁺)** 다. 근거는 ex situ Cu 2p XPS 한 계열과 반응식 (1) · (3) 뿐이고, DOS · 띠틈 · 결함 준위 계산은 없다.

| 근거 | 무엇을 보였나 | 약한 곳 |
|---|---|---|
| Cu 2p₃/₂ 932.8 eV = Cu²⁺ (`Fig. 3d`) | 충전에 새 성분 · 방전에 되돌아옴 | Cu²⁺ 판정의 표준 근거인 shake-up 위성 (940–945 eV) 이 그림 창 (920–940 eV) 밖 · 'Cu²⁺' 성분이 'Cu⁺' 보다 좁다 (보통 반대) · Cu⁺ 황화물 (≈932.2–932.6 eV) 과 0.2–0.6 eV 차 · Cu LMM (오제) 없음 (우리 주석) — 화학 환경 변화 (Cu–I → Cu–Sₙ) · 대전 이동으로도 설명 가능 |
| 반응식 (1) · (3) | CuS · LiI 생성 · 방전에 2Li₂₋ₓCuₓS–LiI | *"without considering appropriate stoichiometry"* · CuS · LiI 를 회절로 확인하지 않음 (충전 생성물 비정질) · 방전 생성물을 Li₂₋ₓCuₓS 와 LiI 로 나눠 적어 **I 가 격자 밖으로 나온다**는 뜻을 품는다 |
| Cu₁.₉₆S (`Fig. S12`) | 5 mg 양극 1.4 V 방전에서 | 별도 상 형성 = 격자 속 매개체 그림과 긴장 · 표지 선이 다른 피크와 겹침 |
| 용량 | x15 이론 근처 | Cu⁺ → Cu²⁺ 가 x15 에서 다 일어나면 최대 103 mAh g⁻¹_Li₂S (x5 31 · x10 65 · x20 146 · 우리 산술) — 1165 의 ≤ 9 % 는 Cu 산화가 직접 낸 몫일 수 있다 |

> 🔑 **판정**: 'Cu⁺ 가 반응에 참여한다' 는 *가능성*은 보였지만, (i) 산화수 판정 근거가 약하고 (ii) 그것이 Li₂S 산화를 *빠르게 하는* (매개) 기구라는 근거 (반응 순서 · 전위 · 속도 의존) 는 없다. "highway" 는 비유다. **우리 계산 쪽 짝은 E4 (Δgap · 결함 준위) 이고, 이 논문은 그 방향의 정보를 하나도 주지 않는다** — Cu 3d 가 VBM 을 올려 띠틈을 줄이는지 (σ_e 상승과 맞는 그림) 는 우리가 처음 보는 질문이다.

---

## 7. 우리 계산과의 대조 ★★ — 참고할 것 / 비교하면 안 되는 것

### 7a. 이 논문 쪽 값 (소환값 — 문헌 표 · 방법 명시)

| 양 | 값 | 방법 · 조건 | 쓰는 법 |
|---|---|---|---|
| σ_e (x15) | 1.78×10⁻⁶ S cm⁻¹ (x0 9.44×10⁻¹⁴) | DC 분극 · RT · 시편 · 전압 미기재 | 방향만 (G1 후보) |
| D_app (x15 양극) | 2.332×10⁻¹⁰ cm² s⁻¹ | CV Randles–Sevcik · 복합양극 · 25 ℃ · A 정의 불일치 | 방향만 · 크기 인용 금지 |
| DFT 장벽 | 1.71 → 0.6 eV | VASP-PBE CI-NEB · 셀 · 보상 미기재 | 인용 금지 (정의 불충분) |
| XRD 고용 한계 | x 15–20 사이 (볼밀 · 실온) | 실험실 XRD | E1 · G2 문턱 비준 때 정성 앵커 |
| 격자 a | 5.717 → 5.7115 Å (x 5 → 15) | Rietveld · esd 0.0005–0.001 Å | G3 응력 방향 비교 (정성) |

### 7b. 우리 원장 쪽 값 — **없다**
`db/properties/canonical_registry.json` 에 Li₂S 계 값이 없다 (2026-12-08 확인). 카드는 proposed · 계산 0. ⇒ 이 digest 는 우리 값을 옆에 두지 않는다. `HZ-sei-gaps-pre-20260913-nonground-polymorph` (CONDITIONAL) 에 옛 SEI 산물 띠틈이 있지만, 이 논문은 띠틈을 내지 않으므로 맞댈 것이 없다.

### 7c. 트랙별 판정

#### 7c-1. Li₂S 양극 도핑 카드 (proposed) — 무엇을 가져오나

| 카드 양 | 이 논문이 주는 것 | 판정 |
|---|---|---|
| **E1** 녹는 에너지 | XRD 고용 한계 x 15–20 (볼밀) · x 20 에 CuI · 대조군 상 정보 0 | 정성 앵커 하나 · 볼밀 준안정이라 E1 문턱을 이 값에 맞추면 느슨하다 |
| **E2** 도펀트–공공 결합 | 없음 (공공 측정 · 계산 0) | n/a |
| **E3** 공공 이동 장벽 | 1.71 → 0.6 eV — 그러나 경로 · 결함 · 전하 미정 | 같은 양 아님 · G1 방향 '장벽 ↓' 의 근거로 쓰지 않는다 (§5.13) |
| **E4** Δgap | 없음 (띠틈 계산 · 측정 0) · σ_e 는 크게 오름 | E4 의 실험 쪽 '방향' 후보 = σ_e ↑ (단 σ_e ≠ 띠틈) |
| **G1** 기준 도펀트 방향 | 견고: σ_e ↑ · 약함: D_app ↑ (크기 정규화 의존) · 정의 불충분: 장벽 ↓ · 정성: 대조군 rate 패턴 | §11 에 후보 문안 |
| **G3** 고정 셀 · 응력 | a −0.10 % (x 5 → 15) — 수축 | 우리 도핑 셀 응력 부호와 정성 비교 가능 (⚠ 이 논문 x0 정련값 없음) |

#### 7c-2. SEI 트랙의 Li₂S 결정 NEB — 값 대 값 비교 금지
SEI 트랙 Li₂S NEB 는 `HZ-sei-neb-retracted` (파일 전체 BLOCKED) 와 그 예외 `HZ-sei-neb-li2s-cc-cellconv` (CONDITIONAL · 4×4×4 V_Li⁻ jellium) 에 묶여 있다. 이 논문의 1.71 · 0.6 eV 와 **나란히 놓지 않는다** — 결함 (공공 대 침입 대 전자 과잉) · 셀 · 전하 처리가 다르거나 모른다. 그 값을 '1.71 eV 가 너무 크다' 의 근거로 쓰는 것도 하지 않는다 — 이 digest 의 1.71 eV 비판은 **논문 자기 실험 (x0 용량 · D 비) 과의 홉 수 검산**만으로 한다.

#### 7c-3. 띠틈 규율
이 논문은 띠틈을 계산 · 측정하지 않았다. 우리 E4 는 고정 점유 nscf 의 VBM/CBM 고유값으로만 한다 (DOS 문턱 판독 금지 · ~0.3 eV 과소). 이 논문에서 Δgap 의 기대 방향을 *가정*하지 않는다.

#### 7c-4. cascade 선례와의 연결
cascade 묶음 3C 의 '기준 물질 순서 게이트' (`cascade_axes_bundle3c_closed_2026_12_01.json`) 가 카드 G1 의 선례다 — 그때와 같은 위험이 있다: 문헌 방향이 *측정된 양* 인지 *주장* 인지 가르지 않으면 게이트가 허상을 기준으로 삼는다. 이 논문에서 측정된 방향은 σ_e · D_app · 셀 용량 셋뿐이다.

### 7d. 요약 (5 줄)
1. 측정된 것: σ_e ↑ (견고) · D_app ↑ (크기 의문) · 용량 · rate ↑. 주장된 기구 (공공 · Cu redox · 장벽) 는 측정되지 않았다.
2. Rietveld 공공은 x 와 무관한 고정값 — 명목 보상 I⁻_S ↔ V_Li 의 증거가 아니다.
3. DFT 1.71 → 0.6 eV 는 정의 불충분 · 자기 실험과 차수 모순 → 우리 E3 와 비교 · 인용 금지.
4. 대조군 패턴 (figure-read) 은 'I → rate · Cu → 이용률' 의 두 요인 분리를 *시사*한다 — 우리 E3 (I_S + V_Li) · E4 (Cu_Li) 가 각각을 시험할 수 있다.
5. 우리 원장에 Li₂S 값이 없다 — 이 논문 값은 digest 안에만 둔다.

---

## 8. Post-processing (논문이 쓴 후처리)

| 무엇 | 도구 · 방식 | 수치화 · 기록 | 우리 쪽 대응 |
|---|---|---|---|
| Rietveld | GSAS II · 자리별 점유 · 묶음 (추정) | `Table S2`–`Table S6` (esd 는 a · V 만) | 점유를 결함 화학으로 읽지 않는다 (§5.3) |
| CV → D | Randles–Sevcik 선형 적합 (Ip vs v^½) | `Table 1` · `Table S9` | 우리 MLIP-MD D 와 같은 양 아님 · 상대 방향만 |
| DC 분극 → σ_e | 정상 전류 → σ | `Fig. S19f` 막대 (끊긴 축) | E4 (Δgap) 의 실험 짝 후보 |
| EIS 적합 | Zview2 · 등가회로 2 종 | `Table S7` | 셀 수준 · 물성 아님 |
| XPS 분리 | 성분 분리 (배경 · 구속 미기재) | 그림만 | 위성 · LMM 없이 산화수 판정 금지 |
| NEB | VASP CI-NEB · 이미지 8 | `Fig. 5a` (수치는 본문 2 개만) | 우리 E3 는 끝점 이완 · 안장점 하나 · 홉 수 검산 동반 |
| 비교 레이더 | 5 축 (T · rate · 용량 · 면용량 · 사이클) | `Fig. 2j` · `Table S8` | — |

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a–e | SEM (1–2 µm) · TEM · HRTEM 0.200 nm (220) · FFT · EDS (S · I · Cu 균일) — 85Li₂S–15CuI | 입자 크기 → 허브 §2-2 의 L 값 (반지름 0.5–1 µm) |
| 1f | XRD x 5–25 + CuI + Li₂S (PDF#23-0369) · x ≤ 15 단일상 · x 20 CuI (111) · x 25 뚜렷 | **고용 한계 앵커** (E1 · G2 정성) |
| 1g,h | x15 Rietveld · 골격 그림 (Li1 8c · Li2 4b) | 8c/4b 모형의 출처 — DFT 'Li1/Li2' 해독 열쇠 (§4b) |
| 1i | Raman x 0–25 + CuI · 368 cm⁻¹ 청색 이동 · 새 425 cm⁻¹ | 귀속 약함 (반형석 Raman 모드 1 개) — 인용 안 함 |
| 1j | XPS S 2p · Cu 2p · I 3d · "Li 1s" (원료 대 85Li₂S–15CuI) | "Li 1s" 49.1/50.8 eV = I 4d 의심 (§5.5) |
| 2a | x 별 0.02 C 첫 용량 · CE 막대 (x0 ≈175 · CE ≈75 %) | x 최적 = 15 · 캡션 글자 어긋남 (§5.6) |
| 2b | x15 의 0.02–2 C 곡선 (1165.23 → 592.75) | 단일 평탄 · 첫 충전 ≈1440 (이론 초과) |
| 2c | x 5–20 rate 이력 | x5 는 복귀 후 더 높다 (활성화) |
| 2d,e | 0.2 C 500 cyc · LiI 대조 ≈400 | I 만 대조의 저율 한계 |
| 2f,g | 2 C 6200 cyc · 84.41 % · 활성화 271 cyc | 성능 앵커 (우리 축 밖) |
| 2h,i | 3 · 5 mg cm⁻² · 4.07 mAh cm⁻² · 81.22 % | 5 mg 의 둘째 평탄 → Cu₁.₉₆S (`Fig. S12`) |
| 2j | 문헌 비교 레이더 | — |
| 3a,b | ex situ 상태 1–5 · XRD 충전 소실 · 방전 약한 복귀 | 충전 생성물 비정질 · 방전 결정성 ↓ |
| 3c | S 2p: S²⁻ → Li₂Sₙ → S⁰ (163.5 eV) → S²⁻ | 일반적 Li₂S 산화 경로 (특이점 없음) |
| 3d | Cu 2p₃/₂: Cu⁺ → 'Cu²⁺' 932.8 eV → Cu⁺ · 창 920–940 eV | **'redox medium' 의 유일한 직접 근거 — 위성이 창 밖 (§6)** |
| 3e | I 3d 619.2 / 630.6 eV · 충전에 약간 이동 | I 는 산화되지 않는다는 저자 해석 |
| 4a–e | CV x 0–20 · 25 ℃ · 0.1–1 mV s⁻¹ | 피크 전위 값은 옮기지 않음 |
| 4f | Ip vs v^½ (기울기 figure-read §3b) | **D 정규화 점검의 원자료** (§5.11) |
| 5a | NEB 에너지 4 곡선 · 1.71 / ≈1.48 / ≈0.85 / 0.60 eV · 끝점 비대칭 | **정의 불충분 장벽 — E3 와 비교 금지** (§5.13) |
| 5b | 4 모형 구조 · 경로 (파란 사슬 · 대각선) | 셀 크기 · 경로 방향의 유일한 단서 (figure-read) |
| 6a–c | 완전셀 모식도 · 단면 SEM · EDS | — |
| 6d,e | 완전셀 율별 곡선 · rate | 0.05 C 1082.7 · Q₁C/Q₀.₁C 70.92 % |
| 6f | 0.5 C 400 cyc 97 % · 로딩 인쇄 | — |
| 6g,h | 파우치 16 mAh · 자르기 시험 | Video S1 = 정성 시연 |
| S1 | SEM x 0–25 + x15 EDS | x0 만 큰 입자 (20 h 볼밀 안 함) |
| S2 | Rietveld x 5 · 10 · 20 (R 값 인쇄) | x10 Rwp 3.49 ≠ 표 3.26 · x20 2 상 |
| S3 | 복합양극 XRD x 5–25 + Li₂S + LPSCl | x 25 복합체 이상 (설명 없음) |
| S4 | 복합양극 SEM/EDS (P · S · Cl · Cu · I · C) | — |
| S5 | 눌러 만든 복합양극 표면 SEM/EDS | (안 봄) |
| S6 | 눌러 만든 복합양극 단면 SEM/EDS | (안 봄) |
| S7 | x 5–20 0.02 C 곡선 · ICE 54.33 / 66.66 / 85.22 / 74.06 % | x 별 ICE |
| S8 | 맨 Li₂S 율별 (0.02 C 174.61 → 1 C ≈64) | 대조 기준 |
| S9 | LPSCl–VGCF 셀 용량 (0.02 C ≈97 · figure-read) | SE 분해 몫 — 분모 미기재 |
| S10 | EIS (사이클 전 · 1 · 500 회) + 회로 2 종 | `Table S7` |
| S11 | 85Li₂S–15LiI 율별 (≈485 → ≈345 · 첫 충전 ≈920 · ≈2.05 V 평탄) | **I 만 대조** — rate 유지 71 % |
| S12 | 5 mg 양극 1.4 V 방전 XRD · Cu₁.₉₆S | Cu 별도 상 (매개체 그림과 긴장) |
| S13 | 92.5Li₂S–7.5Cu₂S 율별 (≈745 → ≈160) | **Cu 만 대조** — rate 유지 21 % |
| S14 | 85Li₂S–15CuS 율별 (≈145 → ≈22) | Cu²⁺ 명목 — 최악 |
| S15 | 85Li₂S–15CuCl · CuBr 율별 + CuBr 0.2 C 100 cyc | 같은 명목 V 의 할로젠 순서 |
| S16 | CuX CV + Ip vs v^½ | `Table S9` 원자료 |
| S17 | x0 대 x15 CV · **30 ℃** · 0.1 mV s⁻¹ | 온도가 `Fig. 4` 와 다름 |
| S18 | GITT x15 대 Li₂S | 펄스 간격 ≈50 (기대 9.7 mAh g⁻¹) — D 미추출 |
| S19 | DC 분극 x 0–20 · σ_e 막대 | **G1 의 가장 견고한 방향** · x0 σ/I 이상 (§5.12) |
| S20 | Si–C 음극 3 사이클 | 1561.34 mAh g⁻¹ · ICE 90.73 % |
| S21 | 파우치 0.1 C 60 cyc (63 %) | — |
| Table 1 | D_Li 양극 · 음극 (x 0–20) | 크기 = 정규화 의존 |
| Table S1 | BET x 0–20 | x0 2.34 대 16.3–19.2 m² g⁻¹ |
| Table S2 | x5 Rietveld 점유 (손 크롭) | 8c 0.838 · 4b 0.324 |
| Table S3 | x10 Rietveld 점유 | 같은 총점유 |
| Table S4 | x15 Rietveld 점유 | 같은 총점유 |
| Table S5 | x20 2 상 (CuI + 무도핑 Li₂S) | 무도핑 상도 0.838 · 0.324 — **공공이 도핑과 무관한 증거** |
| Table S6 | 정련 요약 (a · V · R) (손 크롭) | 격자 −0.10 % |
| Table S7 | EIS 적합값 (손 크롭) | — |
| Table S8 | 문헌 비교 (손 크롭 · 2 쪽 이음) | Li₂S–LiI (Hakari 2017) 2 C 970 mAh g⁻¹ > 이 논문 2 C 588.52 |
| Table S9 | 85Li₂S–15CuX D | 같은 명목 V 에서 I/Cl 8.8–11.8 배 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

① **공공은 측정되지 않았다.** Rietveld 총점유가 x 와 무관 (무도핑 상까지 0.838 · 0.324) · 정련 모형이 전하 중성이 아니다 · 실험실 X 선 · esd 없음. 공공을 보려면 중성자 · 고체 NMR · 밀도 · 이온전도도 (차단 전극) 가 필요한데 하나도 없다.

② **DFT 는 보고량이 정의되지 않았다.** 셀 · 원자 수 · Li 제거 · 전하 · 이완 · 배치 수 · 끝점 처리 미기재 · 끝점 비대칭 · I 모형의 전자 과잉 가능성. 1.71 eV 는 자기 x0 셀 용량과 홉 수로 모순이고, 1.11 eV 감소 (10^18.8) 를 실험 D 2 자릿수와 *"consistent"* 라고 쓴 것은 차수 오류다.

③ **D 의 크기는 정규화가 정한다.** 식 (5) 의 정의 (A = 질량 × BET) 를 적용하면 x15/x0 ≈ 1.4–3.7 배. `Table 1` 은 그 정의와 맞지 않는다. 게다가 x0 만 20 h 볼밀을 안 해 BET 가 8 배 작다 — 같은 볼밀의 맨 Li₂S 대조가 없다.

④ **σ_e 조건 미기재 · x0 이상.** 측정 장비 서술 (교류 저항계) 과 곡선 (정전압 전류–시간) 이 어긋나고, x0 의 σ/I 비가 도핑 시료와 ≈100 배 다르다. 초록 "5 자릿수" · 본문 "5–8 자릿수" · 실제 4.45–7.28.

⑤ **'Cu⁺ redox medium' 의 근거가 약하다.** 위성 · LMM 없이 932.8 eV 를 Cu²⁺ 로 · 'Cu⁺' 중심이 원료 분말 (932.2) 과 셀 (≈931.3 · figure-read) 에서 0.9 eV 다르다 · Cu₁.₉₆S 별도 상 · 매개 (속도) 증거 없음.

⑥ **XPS · Raman 귀속 의심** — "Li 1s" 49.1/50.8 eV = I 4d 쌍 (§5.5). Raman 183/488 cm⁻¹ 의 "Li–S units" 귀속도 반형석 선택 규칙과 맞지 않는다.

⑦ **용량 분모 · 몫.** 분모 = Li₂S 질량 (x15 활물질의 42 % 인 CuI 제외) · LPSCl 분해 몫 (`Fig. S9` ≈97 · 분모 미기재) · Cu 산화 몫 (≤ 103) 을 빼지 않았다. 자기 `Table S8` 안의 Li₂S–LiI (Hakari 2017 · 25 ℃ · 2 C 970 mAh g⁻¹ · 2000 cyc 100 %) 가 이 논문 2 C (588.52) 보다 높다 — 그런데 자기 LiI 대조 (85Li₂S–15LiI) 는 0.02 C ≈485 로 훨씬 나쁘다. 대조군 공정이 최적화됐는지 의문.

⑧ **대조군에 상 정보가 없다.** Cu₂S · LiI · CuS · CuCl · CuBr 시료의 XRD · σ_e 가 없어 '고용됐는데 효과가 없다' 와 '고용 안 됐다' 를 못 가린다 — 특히 CuS 최악 · Cl < Br < I.

⑨ **장부 · 표기 어긋남 (작은 것)**: 초록 84.58 % vs 84.41 % · `Table S8` 6000 cyc vs 6200 · `Fig. 2` 캡션 a/b/c · `Fig. 3d` "2p2/3" · 본문 "S12" (→ S13) · 2θ 10–80 vs 5–80° · x10 Rwp 3.26 vs 3.49 · `Fig. S17` 30 ℃ vs `Fig. 4` 25 ℃ · GITT 펄스 간격 ≈50 vs 9.7 mAh g⁻¹ · 로딩 1.0 vs 1.29 mg cm⁻² (면적 처리) · `Table S7` "R_inf" 이름 · 참고문헌 [15] 의 저널 오기 (*Energ Environ Sci* 2020, 30, 67 → 실제 *Energy Storage Mater.* 30, 67 · litdb `feng2020_li_deficient_argyrodite_cl_disorder`).

⑩ **Ea 실험이 없다.** 장벽을 주장하면서 온도 의존 측정 (σ · D 의 아레니우스) 을 하나도 하지 않았다 — 1.71 → 0.6 eV 를 실험으로 시험할 길을 스스로 열어 두지 않았다.

---

## 11. 카드 §10 입력 (Li₂S 양극 도핑 카드 · 개정 후보 — 카드 · 허브는 안 고쳤다) ★★

> 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` 의 `10_열린_칸` 다섯 줄 순서대로. 문헌 수치는 소환값이고, 제안은 *후보*다 (결정은 사용자 · 비준 때).

**① 도핑 농도 (논문 값) 와 우리 셀 농도**
- 논문: (100−x)Li₂S–xCuI · x = 5 · 10 · 15 · 20 · 25 (mol%) · **최적 x = 15** (용량 · σ_e · D 모두 최대) · XRD 단일상 x ≤ 15 · x 20 부터 CuI 2 차상.
- x 15 = I/S 15 % · Cu/(Li+Cu) 8.1 % · 명목 V_Li 7.5 % (8c 기준) · 활물질 중 CuI 42.2 wt%.
- 측정 조성: ICP · EDS 정량 없음 (EDS 는 지도만). Rietveld Cu 점유 0.24 / 0.40 / 0.64 per 셀 (명목 0.20 / 0.40 / 0.60) · I 점유는 명목 고정.
- 논문의 DFT 모형: Cu 5 (Li1 4 · Li2 1) + I 5 — 셀이 conventional 2×2×2 (S 32) 라면 I/S = 15.6 % ≈ x 15 (원자 수 미기재 · 우리 추정).
- 카드 G0 의 'Cu_Li + I_S + V_Li' 한 쌍을 3×3×3 프리미티브 (S 27) 에 넣으면 I/S = 3.7 % — 논문 최저 x 5 보다 묽다.
- 후보: (a) E2 · E3 를 **묽은 극한 (쌍 하나)** 의 양으로 정의하고 논문 농도와의 차이를 문장으로 명시 · (b) 농도 탐침 하나 — 같은 3×3×3 에 쌍 둘 (I/S 7.4 %) 로 E3 한 경로를 다시 (G4 처럼 '싼 탐침 + 문턱 + 발동 시 할 일' 형식).

**② Zr 자리** — 이 논문과 무관 (n/a · Zr 논문 digest 에서).

**③ Cu : I 비 · 보상**
- Cu : I = **1 : 1 고정** (전구체 CuI 하나 · 다른 비 시험 0).
- 명목 보상: Cu⁺_Li (중성) + I⁻_S (+1) ↔ V_Li (−1) — **논문의 가정이지 측정이 아니다**. Rietveld 는 공공을 x 와 무관한 고정값 (8c 0.838 · 4b 0.324) 으로 두었고 양이온 합 8.00/셀 고정 → 보상이 정련 모형에 반영되지 않았다.
- DFT 모형에 Li 제거 문장 없음 → I 5 개 모형은 전자 5 개 과잉일 수 있다.
- 자리 근거: Cu → Li 자리 = Raman 청색 이동 · S 2p 이동 (해석 문장) · Rietveld (8c 에 Cu 를 넣은 모형 — 시험한 대안 없음) / I → S 자리 = Rietveld 4a 모형 (명목 고정) · Cu 2p 이동 해석. 직접 자리 측정 (EXAFS · 중성자 · NMR) 없음.
- 대조군 (명목): Cu 만 = 92.5Li₂S–7.5Cu₂S (Cu 0.15/음이온 · V 0) · I 만 = 85Li₂S–15LiI (V 0.15 · Cu 0) · Cu²⁺ = 85Li₂S–15CuS (Cu²⁺_Li + V_Li 이면 V 0.15) · CuCl · CuBr (V 0.15) — **대조군 XRD 0** (고용 미확인).
- 후보: 카드 G0 의 'Cu_Li + I_S + V_Li' 는 그대로 두되 보상을 **명시 V_Li (중성 셀)** 로 선언 (카드가 이미 그렇다) · 내부 대조로 'I_S + V_Li' (Cu 없음) 와 'Cu_Li' (공공 없음) 를 같은 셀에서 — 논문의 대조군 패턴 (I → rate · Cu → 이용률) 을 우리 축 (E3 · E4) 으로 가른다.
- E1 전구체: CuI 가 아니라 Li₂S 와 공존하는 상 (MP 껍질 · 카드 규칙) — 볼밀 고용체가 준안정일 수 있으니 'CuI + Li₂S → LiI + Cu 황화물' 교환의 부호부터 (값 없음 · 확인할 질문).

**④ 그 논문이 잰 양 — G1 방향의 정의**

| 잰 양 | 방법 · 셀 · T | 방향 · 크기 | G1 으로 쓸 수 있나 |
|---|---|---|---|
| σ_e | DC 분극 · 시편 · 전압 미기재 · RT | ↑ 4.45 / 5.41 / 7.28 / 6.18 자릿수 (x 5 / 10 / 15 / 20 · 그림 속 인쇄값) · x 15 까지 단조 · x 20 ↓ | ✅ 방향 (가장 견고) · 크기 인용 안 함 (x0 조건 이상) — 계산 짝 = E4 (Δgap · 결함 준위) |
| D_app (CV) | Randles–Sevcik · 복합양극 반쪽셀 · 25 ℃ · 0.1–1 mV s⁻¹ | ↑ (표 156–175 배 · BET 정규화 ≈1.4–3.7 배) · x 15 최대 · x 20 ↓ · 같은 V 에서 I > Br > Cl | ⚠ 방향만 (겉보기) |
| 이온전도도 (도핑 Li₂S 자체) | — | **측정 0** | ✗ |
| Ea (실험) | — | **측정 0** | ✗ |
| GITT D | 곡선만 | 미추출 | ✗ |
| DFT 장벽 | CI-NEB · 정의 불충분 | 1.71 → ≈1.48 (Cu) → ≈0.85 (I) → 0.60 eV (Cu,I) | ✗ 같은 양 아님 (정성 순서 'I > Cu' 만 참고) |
| 띠틈 | — | **계산 · 측정 0** | ✗ |
| 셀 rate 패턴 (대조군) | 같은 셀 · 25 ℃ · figure-read | 1 C/0.02 C: I 만 71 · CuI 65 · CuBr 55 · CuCl 39 · 맨 37 · Cu 만 21 · CuS 15 % | ⚠ 정성 (상 정보 0) |

- **G1 문안 후보** (사용자 결정): "Cu_Li + I_S + V_Li 가 무도핑 대비 (i) E3 (도펀트 근처 공공 홉) 를 낮추거나 적어도 E2 로 공공을 강하게 붙잡지 않고 (= 논문의 '수송 ↑' 방향), (ii) E4 Δgap < 0 또는 띠틈 안 준위 (= 논문의 'σ_e ↑' 방향) 를 보이는가" — 단 (i) 의 논문 근거는 D_app 방향 · 대조군 패턴뿐이고, (ii) 는 σ_e 와 띠틈이 같은 양이 아님을 카드에 적는다. 크기 문턱은 이 논문에서 가져오지 않는다.
> ⏩ 2026-12-08 카드 초안 개정 1 (메인 세션): **무도핑 장벽은 이 카드에서 정의되지 않는다** — 중성 무도핑 셀에는 정공 없는 공공이 없다 (공공을 빼면 열린 껍질 · 하전 공공 + jellium 은 카드가 금지). 그래서 E3 의 비교 기준은 **같은 도핑 셀의 먼 경로** 로 바뀌었다 (위 제안의 '무도핑' 자리). 정본 = 카드 §2 E3 · §4 G1.

**⑤ G0 E3 문턱 · G2 문턱 · 비용 · 기계**
- 이 논문이 주는 것은 없다. 참고만: 논문이 주장한 장벽 효과 크기는 0.2–1.1 eV 라 제안 문턱 |UMA − DFT| ≤ 0.10 eV 는 그보다 작다 (논문 값이 정의 불충분이라 이 비교도 정성) · G2 의 정성 앵커 = XRD 고용 한계 x 15–20 (볼밀 · 실온 · 준안정 가능).

**공공 가설 (허브 §2-2) 을 날카롭게 하거나 반박하는 것**
- (반박 쪽) 같은 명목 V_Li 에서 D_app 가 할로젠에 따라 8.8–11.8 배 · x 5 → 10 에서 D 17 배 (명목 V 2 배) · CuS (명목 V 같음) 최악 → **공공 수만으로 수송이 정해지지 않는다** (또는 고용 정도가 다르다 — 상 정보 0).
- (날카롭게 하는 쪽) 허브 §2-2 문턱 D ≳ L²/t 에 이 논문 숫자를 넣으면: 반지름 0.5–1 µm · 0.02 C (50 h) → ≳ 1.4×10⁻¹⁴–5.6×10⁻¹⁴ cm² s⁻¹ · 2 C (0.5 h) → ≳ 1.4×10⁻¹²–5.6×10⁻¹² (우리 산술). x0 의 D_app 1.3×10⁻¹² 도 0.02 C 문턱을 넘는데 x0 은 15 % 만 썼다 ⇒ (a) CV D 가 벌크 Li₂S 수송을 재지 않거나 (b) 병목이 **전자** (σ_e 10⁻¹³) 다. 대조군도 같은 쪽이다: I 만 (공공 있음 · Cu 없음) 의 저율 용량 ≈485 < Cu 만 ≈745 < CuI 1165 → 공공만으로는 이용률이 안 오른다. ⇒ 카드가 공공 (E2 · E3) 만 보면 이 논문이 보인 가장 큰 변화 (σ_e) 를 놓친다 — **E4 를 2 단계 후보에만 두는 지금 순서를 다시 볼 근거** (사용자 결정).
- (주의) 허브 §2-2 의 가정 E_m 0.30 eV 와 이 논문의 1.71 eV 는 같은 양이 아니다 — 이 논문을 E_m 가정의 반례로 쓰지 않는다.

**DFT 설정 전수 (카드 G0 · G3 와 맞대기용)**: VASP · PBE · +U 없음 (미기재) · vdW 없음 (미기재) · 450 eV · k 3×3×3 · 힘 0.02 eV Å⁻¹ · 에너지 10⁻⁶ eV · 셀 크기 · 원자 수 미기재 (그림상 입방 · conventional 2×2×2 추정) · 조성 Cu 5 (Li1 4 + Li2 1) + I 5 · 고정 셀 대 vc-relax 미기재 · 띠틈 방법 n/a (계산 없음) · NEB = CI-NEB · 경로 Li2 → Li1 → Li2 · 이미지 8 (그림) · 전하 미기재 · 장벽 1.71 / ≈1.48 / ≈0.85 / 0.60 eV · MD/MLIP 0.

---

## 12. 적용 인사이트 ★ (우리 작업에 — 날카로운 것 순)

1. **'Cu_Li + I_S + V_Li' 는 명목 조성의 번역이지 관측된 결함 화학이 아니다.** 우리 E1–E3 가 그 사슬 (I⁻ → V_Li → 수송) 을 처음 시험한다 — 결과가 '공공이 Cu · I 에 붙잡힌다 (E2 가 크게 음수)' 로 나와도 논문과 모순이 아니다 (논문은 공공을 재지 않았다).
2. **가장 큰 실험 변화는 전자 쪽이다.** σ_e 7 자릿수 vs D_app 1–2 자릿수 — E4 (Δgap · 결함 준위) 가 이 논문 데이터에 제일 가까운 우리 양이다. 카드 순서 (E4 = 2 단계) 를 다시 볼 근거.
3. **"1.71 → 0.6 eV" 는 어디에도 인용하지 않는다** — 리뷰 (wu2026) 가 이미 재인용했으니, 우리 문장에서 그 숫자가 보이면 이 digest §5.13 으로 되돌린다.
4. **대조군 설계를 우리가 계산으로 복제할 수 있다**: Cu_Li 만 · I_S + V_Li 만 · 둘 다 — 같은 셀에서 E2 · E3 · E4 를 나란히. 논문의 정성 패턴 (I → rate · Cu → 이용률) 을 우리 축으로 가르는 가장 싼 길.
5. **E1 기준상 선택이 결과를 뒤집을 수 있다** — 볼밀 고용체 (준안정) 를 열역학 E1 로 판정하면 '고용 불가' 가 나와도 실험과 모순이 아닐 수 있다. G2 표지 ('별도 상 의심') 를 쓰되 '볼밀 준안정 가능' 을 같이 적는 문안이 필요하다.

---

## 13. 인용 가능 문장 (영문 초안 — 조건 포함)

- *Ball-milled (100−x)Li₂S–xCuI remained single-phase antifluorite up to x = 15 by laboratory XRD, with CuI appearing at x = 20.* — *Small*, 20, 2404171 (2024) · 조건: 볼밀 · 실온 · 실험실 XRD.
- *The electronic conductivity of 85Li₂S–15CuI measured by DC polarization was about seven orders of magnitude higher than that of the unmilled Li₂S reference.* — 조건: 측정 전압 · 시편 미기재 · x0 은 20 h 볼밀 안 함 → 방향 문장으로만.
- *In that work, Li vacancies were inferred from the nominal composition; the refined site occupancies did not vary with x.* — 우리 판독 문장 (근거 §5.3).
- ⛔ 쓰지 않을 문장: *"Cu⁺/I⁻ co-doping lowers the Li migration barrier in Li₂S from 1.71 to 0.6 eV."*

---

## 14. 주의 / 한계 (인용 규율)

- **이 논문 값은 소환값이다** — 우리 db 절대값과 같은 표에 두지 않는다 (우리 원장엔 Li₂S 값이 없다).
- 장벽을 쓰면 홉 수 검산 한 줄을 같이 (§3c) · 이 논문 장벽은 정의 불충분이라 원칙적으로 인용하지 않는다.
- SEI 트랙 Li₂S NEB (`HZ-sei-neb-retracted` BLOCKED · `HZ-sei-neb-li2s-cc-cellconv` CONDITIONAL) 와 비교 금지.
- 전위는 Li–In 기준 — Li⁺/Li 로 옮기면 '+0.62 V 우리 환산' 을 밝힌다.
- 용량 분모 = Li₂S 질량 — 활물질 (CuI 포함) 기준이 아니다.
- figure-read 값 (대조군 용량 · Ip 기울기 · NEB 끝점 · Cu 2p 중심 · 정상 전류) 은 ±5–10 % 판독 오차를 품는다 (x0 의 Ip 기울기는 그보다 크다).
- §11 제안은 후보다 (카드 개정 · 비준은 사용자 몫).

---

## 15. 기법 용어 미니사전

- **반형석 (antifluorite) Li₂S**: Fm-3m · S²⁻ 가 면심입방 (4a) · Li⁺ 가 사면체 자리 8 개 (8c) 를 다 채우고 팔면체 자리 (4b) 는 빈 구조.
- **Frenkel 결함**: 양이온이 제자리 (8c) 를 떠나 빈 틈자리 (4b) 로 옮겨 공공 + 침입 쌍이 생기는 결함. 이 논문의 정련 모형은 8c 빈자리 = 4b 점유라 Frenkel 형이다.
- **명목 보상 (nominal compensation)**: 조성식에서 전하 균형을 맞추려면 무엇이 생겨야 하는지 (I⁻_S 하나당 V_Li 하나) — 측정이 아니라 가정.
- **Rietveld 점유 · esd**: 회절 패턴 맞춤으로 정한 자리별 원자 비율 · 그 추정 표준편차. 가벼운 원자 (Li) 는 X 선에서 거의 안 보인다.
- **Randles–Sevcik**: CV 피크 전류가 주사속도 제곱근에 비례한다는 식 (평면 · 반무한 확산 가정). 복합전극에서 D 는 면적 · 농도 정규화에 따라 수십 배 달라지는 '겉보기' 값.
- **DC 분극 (전자전도도)**: 이온을 막는 전극 사이에 일정 전압을 걸어 이온 분극이 끝난 뒤의 정상 전류로 σ_e 를 낸다 — 전압 · 두께 · 면적이 있어야 계산된다.
- **CI-NEB**: 두 안정 상태 사이 최소에너지 경로를 이미지 사슬로 찾고 가장 높은 이미지를 안장점으로 올리는 방법. 끝점이 같은 종류 자리면 끝점 에너지가 같아야 한다.
- **shake-up 위성 (Cu 2p)**: Cu²⁺ (d⁹) 에서 광전자 방출과 함께 생기는 940–945 eV 위성 — Cu²⁺ 판정의 표준 근거. Cu⁺ (d¹⁰) 는 거의 없다.
- **Cu LMM (오제)**: Cu⁰ 와 Cu⁺ 를 가르는 데 쓰는 오제 피크 — Cu 2p 만으로는 둘이 0.1–0.3 eV 차라 구분이 어렵다.
- **I 4d**: 요오드 4d 준위 (≈49–51 eV · 스핀–궤도 쌍) — Li 1s (≈55 eV) 창 아래쪽에 겹쳐 나온다.
- **홉 수 검산**: Γ = ν₀ exp(−Ea/kT) · 평균 대기 1/Γ · 시간 t 동안 N = Γt — 장벽 서술이 관측과 차수에서 맞는지 보는 검산 (우리 규율 `D-2026-09-27-barrier-hop-count`).

---

## 16. 열린 질문 (토론용)

1. σ_e 상승의 원인은 Cu (3d 상태 · 정공) 인가, I 인가, 볼밀 결함인가? — 대조군 σ_e 가 없어 논문으로는 못 가른다. 우리 E4 를 Cu_Li 만 · I_S + V_Li 만으로 나눠 보면 방향은 볼 수 있다.
2. 'Li2 → Li1 → Li2' 의 Li2 가 정말 4b 팔면체라면 논문의 장벽은 침입형 이동이다 — [68] Zhou *Small* 2024 · [69] Catti *PRB* 2000 를 받아 경로 정의를 확인할 가치가 있나?
3. 할로젠 순서 I > Br > Cl 은 음이온 크기 (격자 팽창 · 홉 창 확대) 인가, 고용 정도 차인가? — 우리 E1 로 셋의 고용 에너지를 나란히 보면 둘을 가를 수 있다.
4. 방전 생성물을 2Li₂₋ₓCuₓS–LiI 로 쓴 것은 'I 가 사이클 중 격자 밖으로 나와 LiI 미세상이 된다' 는 뜻인가 — 그렇다면 bulk 도핑 카드의 정적 결함 모형 (E1–E4) 은 첫 충전 뒤의 계를 대표하지 않는다.

---

## 17. 참고문헌 — litdb 연결 · 받을 후보

**이미 litdb 에 있는 것 (이 논문이 인용한 것 · slug)**
- [14] Kato 2016 *Nat. Energy* → `papers/kato2016_high_power_assb_lsipscl_superionic.md`
- [15] Feng 2020 (본문은 *Energ Environ Sci* 로 오기 · 실제 *Energy Storage Mater.* 30, 67) → `papers/feng2020_li_deficient_argyrodite_cl_disorder.md`
- [17] Kamaya 2011 *Nat. Mater.* → `papers/kamaya2011_lgps_lithium_superionic_conductor.md`
- (역방향) 이 논문을 인용한 litdb 문서: `papers/wu2026_asslsb_li2s_reaction_mechanisms_engineering_review.md` (ref 115 · §10-②)

**받을 후보 (Li₂S 도핑에 직접 걸리는 것 · 최대 5)**
1. [62] T. Hakari, A. Hayashi, M. Tatsumisago, *Adv. Sustainable Syst.* 1, 1700017 (2017) — Li₂S–LiI (`Table S8`: 0.9–1.1 mg cm⁻² · 25 ℃ · 2 C 970 mAh g⁻¹ · 2000 cyc 100 %) — 'I 만' 경로의 원전.
2. [67] Y. Fujita, T. Hakari, A. Sakuda et al., *ACS Appl. Energy Mater.* 5, 9429 (2022) — 본문이 I⁻ 역할의 선례로 인용.
3. [66] Y. Fujita, A. Nasu, A. Sakuda et al., *J. Power Sources* 532, 231313 (2022) — 같은 맥락 인용.
4. [68] X. Zhou, J. Liu, Z. Ouyang et al., *Small* 20, 2402086 (2024) — NEB 경로 'Li2 → Li1 → Li2' 의 출처 1.
5. [69] M. Catti, *Phys. Rev. B* 61, 1795 (2000) — NEB 경로 출처 2.
