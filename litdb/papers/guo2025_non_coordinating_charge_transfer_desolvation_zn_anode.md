<!-- digest 2026-12-22 · litdb-curator 절차 (Zn 트랙 2 순위 D2 · status.tsv 열쇠 Zn-20 · 정독 출력 batch_292)
     본 카드 (절 꼴) = cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2 (Zn-4).
     원문 = 본문 PDF 12 쪽 + SI 44 쪽. 쪽 번호: 본문 p.1–12 = 인쇄 "Page 1–12 of 12" · SI p.1–44 = 인쇄 "1 / 44" …
     크롭 60 장 = 본문 그림 6 + SI 그림 26 (S1–S26) + 표 4 (S1–S4) + SI 식 6 + 근거 문장 18. 추출 도구가 본문 6 · 9 쪽의 큰 벡터 그림에서 10 분 넘게 끝나지 않아 60 장 모두 손으로 잘랐다 (그 뒤 2 장을 다시 자름 — tab_S4 왼쪽 잘림 · txt_p5_n_content 아랫줄 잘림 · 검토에서 표 S1–S4 를 아래 괘선 · 왼쪽 여백이 들어가게 다시 자름).
     본 그림 = 60 장 전부 (본문 그림 6 · 그림 S1–S3 · 표 S1 은 한 장씩, 나머지는 모음 그림에서). 카드를 쓰지 않은 검토가 60 장을 한 장씩 다시 열어 봤다. 500–900 dpi 로 더 크게 본 것 = 그림 1b · 1d · 1e · 4h · 4i · 5a–f · 6e · 6g · S2 · S3 · S15 · S16.
     ★ 못 본 자료 (받지 못함 — 이름만 안다): GIF 4 개 (GIF_1 맨 Zn 전류 밀도 · GIF_2 맨 Zn 이온 흐름 · GIF_3 NC-Nafion@Zn 전류 밀도 · GIF_4 NC-Nafion@Zn 이온 흐름) · 동영상 5 개 (Video 1 graphitic N 6-0 · Video 2 pyrrole N 6-0 · Video 3 pyridine N 6-0 · Video 4 NC-Nafion@Zn · Video 5 Bare Zn). 이 카드는 그 내용을 하나도 쓰지 않는다. N 도핑 탄소 위의 탈수 구조는 영상에만 있어 카드가 확인하지 못했다.
     표지: [인쇄] = 원문 글 · 표 · 그림 안에 찍힌 값 · [판독] = 그림에서 읽은 값 (figure-read ≈ · 두 번 읽기 · §12) · [카드 산술] = 식을 밝힌 환산 · [카드 해석] = 원문이 말하지 않은 해석 · [미확인] = 본문 + SI 전수에 없음 · 없음 = 원문에 그 칸이 비어 있음.
     우리 Zn 계산값은 아직 없다 — 이 카드의 모든 수치는 문헌 소환값이다. -->

# Non-coordinating charge transfer enables ultrafast desolvation of hydrated zinc ions in the outer Helmholtz layer for stable aqueous Zn metal batteries — Guo (Xiuli) et al. (*National Science Review* **2025** · 12 · nwaf070) — 질소를 많이 넣은 탄소 + Nafion 코팅이 '결합 없이 전자만 건네' 수화 Zn²⁺ 의 물을 떼어 준다는 논문

> slug `guo2025_non_coordinating_charge_transfer_desolvation_zn_anode` · DOI `10.1093/nsr/nwaf070` · type `mixed` · PDF `litdb/inbox/zn2/D2. Non-coordinating charge transfer … .pdf` (본문 12 쪽) + `D2. Sup) … .pdf` (SI 44 쪽) · digested `2026-12-22` · status ✅ · Zn-20
> 축: **Zn 배터리** (태그 `Zn-battery`) · 트랙 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 비교 `litdb/comparison_vs_ours_Zn.md`

> elements: Zn, N, C, O, H, F, S, Mn
> methods: DFT (VASP · PBE · 진공 상자 — 흡착 · 단계별 '떼기' 에너지 · 일함수), DOS, Bader, XPS, Raman, FEM (COMSOL), 실험이 주 (XRD · SEM · TEM · LSCM · EIS · CV · Zn‖Zn · Zn‖Cu · Zn‖Mn₃O₄/CNT)

## 0. 결론 먼저 — 우리 Zn 트랙 어디에 쓰나

- **'탈용매화 에너지' 라는 이름 아래 산화환원 에너지가 섞이면 어떻게 되는지 보여 주는 반면교사다.** N 도핑 탄소 위에서 물을 다 떼는 값이 −0.49 ~ −0.69 eV 로 음수라 '자발적 탈용매화' 라고 했다 (p.2–3 · Table S1). 그런데 같은 논문의 Bader 전자 수 (Fig. S3) 를 보면 물을 다 뗀 Zn 은 전자가 **≈ 11.9 개**다. Zn 원자가 12 개, Zn²⁺ 가 10 개이므로 [카드 해석], 끝에 남은 것은 Zn²⁺ 가 아니라 **거의 중성인 Zn 원자**다. 곧 이 값은 '물 떼기' 가 아니라 '물 떼기 + 전자 두 개 받기' 다.
- **그 전자 이동은 질소가 없는 탄소에서도 똑같이 일어난다.** 순수 탄소 위 Zn 의 전자 수도 figure-read ≈ 11.95 로 N 도핑 셋 (≈ 11.91–11.96) 과 같다 [판독 Fig. S3]. '질소가 비배위 전하 이동을 켠다' 는 제목의 주장과 맞지 않는다.
- 숫자도 이 해석과 맞는다. 순수 C 와 N 도핑의 떼기 에너지 차는 2.59–2.78 eV 이고, 일함수 차 1.27 eV 에 전자 2 개를 곱하면 2.54 eV 다 [카드 산술]. 다만 이 떼기 에너지의 0 점은 기판마다 다른 '흡착된 덩어리' 다. 흡착 에너지까지 더해 시작을 '떨어진 이온 + 기판' 으로 맞추면 차는 3.40–3.68 eV 이고 2.54 는 그 69–75 % 다 [카드 산술]. **그래도 가장 큰 몫은 '탄소에서 전자 두 개를 꺼내는 값' 으로 읽힌다** [카드 해석 · §4].
- *"bare Zn 위 1.01–15.36 eV"* (p.2) 는 Zn 금속 위의 값이 아니다. 그림 범례는 'Hydroated Zn', Bader 그림의 'Bare Zn' 은 물 0 개에서 10.0 (맨 이온) 이고, SI 에 Zn 슬랩이 없다 → **진공에 홀로 있는 [Zn(H₂O)₆]²⁺ 덩어리**로 읽힌다 [카드 해석]. 이 줄은 '기체상 여섯 단계 합 15.36 eV' 의 문헌 예로 곁에 둘 수 있다.
- 우리 계획에 넣을 것 (허브 §2 ②): 단계마다 **Zn 의 전하 (Bader · Hirshfeld 류) 를 같이 적어 Zn²⁺ 가 그대로인지 확인**한다. 우리 바인더 (PAA · PVDF · 셀룰로스) 는 전자를 쉽게 내주지 않는 분자라 위험은 작지만, 탄소나 금속 면을 넣는 순간 이 함정이 생긴다.
- 고분자 쪽 재료는 Nafion (–SO₃⁻) 이다. **PAA · PVDF 코팅 · 셀룰로스 · MOF · 요오드 계산은 없다** (PVDF 는 양극 바인더로만 씀).

### 0-1. DFT / MD / 실험 분류

| 갈래 | 있나 | 무엇 · 어디 |
|---|---|---|
| DFT — 탄소 조각 + 수화 Zn²⁺ | 있음 | 흡착 (Fig. 1d · 식 6) · 단계 떼기 (Fig. 1e · Table S1 · Fig. S2) · Bader (Fig. S3) · 일함수 (Fig. 1c) · DOS (Fig. S1) — VASP PBE · 진공 |
| DFT — 고분자 ESP | 있음 (그림만) | SO₄²⁻ · Nafion · Zn(H₂O)₅²⁺–Nafion (Fig. 1b) — 방법 없음 |
| FEM | 있음 | COMSOL 전류 밀도 · Zn²⁺ 흐름 (Fig. 5g–j · S23) |
| MD · AIMD · MLIP · NEB | 없음 | 탈수 '과정' 은 구조 이완의 중간 구조로 셌다 (SI p.7) |
| 실험 | **주** | 코팅 Zn 음극 · 대칭 셀 · 완전지 (Fig. 2–6 · S4–S26) |
| DEM | 없음 | — |

### 0-2. 고른 의도 대조 (목록 D 'Zn²⁺ 용매화 · 탈용매화 DFT 방법')

| 의도 칸 | 판정 | 원문 위치 |
|---|---|---|
| 단계 탈용매화 값 | 채움 — 표에 네 기판 × 여섯 단계 (누적값) · 덩어리만의 값은 그림 + 글의 양 끝 | Table S1 · Fig. 1e · p.2 |
| 반응식 · 기준 상태 | **없음** — 'dissociation energy' 의 식이 본문 · SI 어디에도 없다 (흡착 식 6 만 있음) | SI p.6–7 |
| 계산 수준 | 채움 — VASP · PBE · PAW 450 eV · Γ · 30 Å 정육면체 | SI p.6–7 |
| 용매 모형 | 없음 (진공으로 읽힘) | SI p.6–7 |
| 전하 처리 | 일부 — '이온이 전하를 띠므로 30 Å 상자' 까지만 · 배경 전하 · 보정 없음 | SI p.7 |
| E 인가 G 인가 | E 로 읽힘 — 진동 · 엔트로피 말 없음 | SI p.6–7 |
| 전하 상태 (Zn²⁺ 가 유지되나) | 채움 (그러나 주장과 어긋남) — Bader | Fig. S3 · p.3 |
| 음이온 (SO₄²⁻) | 일부 — ESP 그림 하나 | Fig. 1b |
| 리간드 교환 (–SO₃⁻ · 카복실) | 없음 — Zn(H₂O)₅²⁺–Nafion 은 ESP 그림만 · 에너지 없음 | Fig. 1b |

## 1. 한 줄 요약

구연산 + 요소를 태워 만든 질소 33.7 at% 의 비정질 탄소 (NC) 를 Nafion 에 섞어 Zn 박에 9.2 µm 로 입히면 (NC-Nafion@Zn), 2 M ZnSO₄ 의 Zn‖Zn 셀이 1 mA cm⁻² · 0.5 mAh cm⁻² 에서 3400 h (맨 Zn 210 h) 를 버티고 R_ct 활성화 에너지가 32.1 → 14.6 kJ mol⁻¹ 로 준다. 실험의 순서 (NC-Nafion > C-Nafion > Nafion > 맨 Zn) 는 대체로 일관된다. 그러나 이를 '비배위 전하 이동 → 바깥 헬름홀츠 층 탈용매화' 로 설명하는 DFT 는 진공 계산이고, 끝 상태가 환원된 Zn 이라 탈용매화를 보인 것이 아니다.

## 2. 메타

| 항목 | 내용 |
|---|---|
| 저자 | Xiuli Guo¹ · Qiaoling Peng¹˒² · Rui Yang¹ (셋 공동 1저자) · Gengyou Cao · Jianfeng Wen · Kyungsoo Shin · Ye Zheng · Sarayut Tunmee⁴ · Caineng Zou⁵ (교신) · Yongping Zheng (교신) · Xiaolong Zhou (교신) · Yongbing Tang (교신) [인쇄 p.1] |
| 소속 | ¹ Shenzhen Institutes of Advanced Technology, CAS · ² USTC 쑤저우 · ³ UCAS 선전 · ⁴ Synchrotron Light Research Institute (태국) · ⁵ PetroChina Shenzhen New Energy Research Institute [인쇄 p.1] |
| 서지 | *National Science Review* **12**, nwaf070 (2025) · DOI 10.1093/nsr/nwaf070 · 접수 2024-09-30 · 수정 2024-12-25 · 수락 2025-02-21 · 온라인 2025-02-22 · CC BY 4.0 [인쇄 p.1] · 내려받기 줄에 12 권 4 호 |
| SI | 실험 (p.2–6) · 계산 (p.6–8) · 그림 S1–S26 (p.9–34) · 표 S1–S4 (p.35–40) · 참고문헌 29 (p.41–44) — 번호 빠짐 없음. **받은 묶음에 GIF 4 · 동영상 5 가 빠져 있다** (머리 주석) |
| 자료 | 좌표 · 입력 파일 없음 |
| 지원 | National Key R&D 2022YFB2402600 · NSFC 52125105 외 (p.10) |

## 3. 계산 설계용 방법 ★ (README § Zn 배터리 축 칸 — 원문에 없으면 `없음`)

### 3-1. code · 범함수 · 기저 · 용매 · 수렴

| 칸 | 원문 | 위치 |
|---|---|---|
| code · 판 | VASP (판 없음) | SI p.6 |
| 범함수 | GGA-PBE | SI p.6 |
| U | 없음 (Zn 만이라 필요 없음 — 카드 주석) | — |
| 기저 · 심부 | PAW · 평면파 450 eV · 어느 PAW (Zn 3d 포함 여부) 인지 없음 · Bader 값이 10 ↔ 12 사이라 3d¹⁰4s² (12 전자) 판으로 읽힌다 [카드 해석] | SI p.6 · Fig. S3 |
| k 점 | 1 × 1 × 1 (Γ) | SI p.7 |
| 분산 보정 | **없음** (흡착을 다루면서 말이 없다) | SI p.6–7 |
| 용매 모형 | **없음** — implicit · 둘째 껍질 물 모두 말 없음 → 진공 | SI p.6–7 |
| 전자 수렴 | 1.0 × 10⁻⁵ eV | SI p.6 |
| 힘 수렴 | 없음 | — |
| 스핀 | 없음 (DOS 그림은 위 · 아래 스핀을 나눠 그렸다 [판독 Fig. S1]) | Fig. S1 |
| 상자 | 30 × 30 × 30 Å 정육면체 · 고정 (*"The cell structures were fixed during relaxation"*) | SI p.7 |
| 알짜 전하 처리 | *"Because the hydrated zinc ions are charged"* 큰 상자를 썼다는 말만 · 넣은 전하 · 배경 전하 · 보정 **없음** | SI p.7 |
| 진동 · 열 보정 | 없음 → 모든 값은 E 로 읽는다 | — |
| BSSE | 해당 없음 (평면파) | — |
| 일함수 | φ = E_vacuum − E_Fermi (Fig. 1c 의 숫자로 확인: 0.20 − (−2.59) = 2.79 · 0.20 − (−3.86) = 4.06 ✓ [카드 산술]) · 셈법 글 없음 | Fig. 1c |
| Bader | 셈 도구 · 격자 없음 · 단위를 'eV' 로 적음 (전자 수여야 함) | p.3 · Fig. S3 |
| ESP (Fig. 1b) | 코드 · 범함수 · 기저 · 등치면 **전부 없음** | — |

### 3-2. 모형

| 칸 | 원문 | 위치 |
|---|---|---|
| 순수 탄소 | 수소로 끝을 막은 **유한한 그래핀 조각** 한 장 [판독 Fig. S2] · 원자 수 없음 · 이름은 그림마다 'Pure C' · 'Graphene' · 'graphene' | Fig. S2 · 1d |
| N 도핑 탄소 | 같은 조각에 N (graphitic · pyrrolic · pyridinic) — 조각마다 보이는 N 은 4–5 개 [판독 Fig. 1d] · 실제 재료 33.7 at% 보다 훨씬 옅다 (§9-⑦) · 비정질 · 산소 없음 | Fig. 1d |
| Zn 금속 면 | **없음** | — |
| 수화 Zn²⁺ | [Zn(H₂O)₆]²⁺ · Zn–O ≈ 2.12 Å · 첫 껍질만 | SI p.7 |
| 탈용매화의 정의 | 이완 중 Zn–O 가 **2.5 Å 를 넘으면** 그 물은 떨어진 것으로 센다 | SI p.7 · `txt_Sp7_dft_cell_desolvation_def.png` |
| 뗀 물의 자리 | Fig. S2 는 떨어진 물이 그림에서 사라진다. 물 2 · 1 개 칸은 물이 Zn–O 막대 없이 떠 있어, 2.5 Å 문턱 안의 배위인지 그림으로는 모른다 [판독]. 상자 안에 남겨 두고 에너지를 셌는지, 빼고 따로 더했는지 **없음** | Fig. S2 |
| Nafion 토막 | 측쇄 (에테르 O 둘 + 술폰산) + 짧은 등뼈 [판독 Fig. 1b] · 끝 마감 · 전하 · F 인지 H 인지 글 없음 | Fig. 1b |
| COOH / COO⁻ | 해당 없음 (카복실기 없음) | — |

### 3-3. ESP · NEB · MD · FEM

| 칸 | 원문 |
|---|---|
| ESP 색 눈금 | SO₄²⁻ ±0.394 · 'Nafion' ±0.184 · 'Zn(H₂O)₅²⁺–Nafion' ±0.203 a.u. — 셋 다 끝값이 다르다 · 빨강 = 전자 많음 (p.2) · 등치면 · V_s 극값 없음 |
| NEB · 전이 상태 | 없음 |
| MD | 없음 (본문의 'Videos 1–3' 은 이완 과정으로 읽힌다 — 못 봄) |
| FEM | COMSOL (판 없음) · 이온 전지 모형 + 변형 격자 · Butler–Volmer · Bruggeman · 50 × 50 µm · 맨 Zn 바닥 = 반타원 돌기 줄 · anode 1 · cathode 0 V ('transmission coefficients of 1 and 0 V' 라고 적음) · 코팅 = 너비 2 µm · 간격 1 µm 직사각형 줄 · 재료 차이는 *"adjusting the exchange current, modifying growth boundary parameters, and altering the degree of electron participation"* 으로 넣음 · 확산 계수 · 전도도 · 농도 · 교환 전류 값 **없음** (SI p.7–8 · `txt_Sp8_comsol_knobs.png`) |

### 3-4. 띠 배정 (모두 **측정** · 계산 진동 없음)

| 기법 | 자리 | 배정 | 위치 |
|---|---|---|---|
| Raman (532 nm · NC 가루) | D 1361 · G 1587 cm⁻¹ · I_D/I_G ≈ 1.33 | 탄소 | p.5 · Fig. S11 |
| XPS N 1s | 398.1 · 399.7 · 400.6 eV | pyridinic · pyrrolic · graphitic N | p.5 · Fig. S12 |
| XPS C 1s | 284.8 · 285.8 · 286.9 · 288.6 eV | C–C · C–N · C–O · C=O | p.5 · Fig. S13 |
| XRD (20 회 뒤 맨 Zn) | 12.3 · 16.1 · 24.5° | 황산수산화아연 (ZSH) | p.8 · Fig. S22 |
| IR · I₃⁻ · I₅⁻ Raman | 없음 | — | — |

### 3-5. 실험 방법 (제조 · 셀 · 장비)

| 칸 | 원문 | 위치 |
|---|---|---|
| NC | 구연산 일수화물 1.0 g + 요소 10.0 g / 물 : 에탄올 3 : 1 200 mL · 75 °C 5 h → 100 °C 증발 → Ar 350 °C · 600 °C 각 2 h (2 · 5 °C min⁻¹) | SI p.2 |
| 순수 탄소 C | **없음** — 만든 법 · 산 곳이 없다 ('NC 를 C 로 바꾼다' 뿐) | SI p.3 |
| 코팅액 | Nafion D520 (5 wt%) 4 mL + DMF 8 mL + NC 15 mg · 젓기 · 초음파 1 h 씩 네 번 (Fig. 2a 는 용매를 'DMF/EtOH' 라 적음) | SI p.2–3 |
| 코팅 | Zn 박으로 만든 7 × 7 × 1 cm³ 홈에 붓고 80 °C 진공 24 h → 2 M ZnSO₄ 24 h (H⁺ → Zn²⁺ 교환) → 씻고 60 °C 진공. 본문은 'drip coating' | SI p.3 · p.3 |
| NC 양 시험 | 5 · 10 · 15 · 20 mg = -1 · -2 · (이름 없음 = 기본) · -3 | SI p.3 · Fig. S14 |
| 두께 | NC-Nafion 9.2 · C-Nafion 9.6 · Nafion 9.3 µm | p.4 · Fig. 2d · S4b · S5b |
| 박 | Zn 50 · Ti 10 · Cu 20 µm | SI p.2 |
| 비대칭 · 대칭 셀 | 지름 10 mm · 2 M ZnSO₄ 80 µL · 유리섬유 (GF/A) 지름 16 mm · CR2032 | SI p.2 · p.4–5 |
| 양극 (MOC) | Mn₃O₄ + CNT: CNT 80 mg/에탄올 10 mL + 아세트산망간 1.0 g/에탄올 20 mL · 160 °C 8 h → 300 °C 2 h (3 °C min⁻¹ · 머플로) | SI p.3 |
| 양극 판 | MOC : Super P : PVDF = 7 : 2 : 1 (NMP) · Ti 박 · 80 °C 진공 · 활물질 1.0–2.0 mg cm⁻² | SI p.3–4 |
| 완전지 | CR2032 · 2 M ZnSO₄ + **0.2 M MnSO₄** · 유리섬유 · 전압 창 글 없음 (그림은 ≈ 0.8–1.85 V [판독 Fig. 6d · S26]) · 비용량의 분모 (Mn₃O₄ 만인지 CNT 포함인지) 없음 | SI p.4 |
| 파우치 | 2 × 2 cm² · N/P ≈ 80.8 · 1.0 A g⁻¹ | SI p.4 · Fig. 6g |
| 시험 조건 | 대칭: 0.5/0.5 · 1/0.5 · 5/1 · 10/10 (mA cm⁻²/mAh cm⁻²) · Zn 이용률 57 % @ 10 mA cm⁻² · 율속 0.5–8 mA cm⁻² @ 1 mAh cm⁻² · CE 0.5/0.5 (Cu 대극 · 벗김 끝 전압 없음) · CA −150 mV · 수송수 ΔV 30 mV | p.5–7 · SI p.6 |
| HER | 1 M Na₂SO₄ · 기준 전극 · 훑는 속도 없음 (축은 'Potential (V)') | Fig. 4g |
| 이온 전도도 | σ = L/(RS) · S 0.785 cm² · 막는 전극 = Ti 박 (SI 글) ↔ 스테인리스 (본문 · Fig. S19) | SI p.6 · p.6 |
| 물 흡수 | 48 h 탈이온수 · 겉물 닦음 · 식 5 | SI p.6 |
| EIS | 30–70 °C (Ea) · 주파수 · 진폭 없음 | p.6 |
| 장비 | SEM Hitachi SU-8020 · S-4800 · TEM Tecnai/JEM-F200 · LSCM Keyence VK-X1100 · 초심도 현미경 Leica DVM6 M · XRD Rigaku MiniFlex 600 (Cu Kα) · XPS Nexsa · Raman Horiba (532 nm) · 접촉각 SCI6000E · 원소 분석 Vario EL · 전기화학 VersaSTAT 3F · Neware CT-4008 | SI p.4–5 |
| CV | Zn‖Ti (Fig. 4d) · 완전지 (Fig. 6a) · 훑는 속도 없음 | p.6 · p.9 |
| 시험 온도 · 압력 | 없음 (물 담금만 '실온') | — |

## 4. 반응식 · 기준 상태 — 원문이 준 것 / 카드가 짚은 것

| 양 | 원문 [인쇄] | 카드가 짚은 것 |
|---|---|---|
| 흡착 에너지 | 식 6: E_ad = E_complex − E_C − E_Zn (E_Zn = 수화 Zn 이온) | 음수 = 붙음. 떨어진 [Zn(H₂O)₆]²⁺ (전하 +2 · 진공) 와 중성 탄소 조각 기준. 진공 속 +2 이온과 탄소 조각은 거울 전하 · 전자 이동만으로 크게 끌리므로 −1.36 ~ −2.26 eV 는 물속 흡착 세기가 아니다 [카드 해석] |
| '떼기 (dissociation) 에너지' | 식 **없음**. 표 머리는 [Zn(H₂O)₅]²⁺ … Zn²⁺ | 시작 [Zn(H₂O)₆]²⁺ = 0 인 **누적값**으로 읽는다 (Fig. 1e 의 6 점이 0). 양수 = 비용. 뗀 물의 에너지를 어떻게 더했는지 없다 |
| graphitic N 의 여섯 값 | −0.17596 × 3 · −0.59845 × 3 (Table S1) | 서로 다른 물 개수에서 다섯 자리까지 같다. 물 셋이 이완 한 번에 같이 떨어졌고 같은 구조의 에너지를 세 칸에 적은 것으로 보인다 [카드 해석]. 그렇다면 단계 값이 아니라 두 상태 (물 3 · 물 0) 의 값이다 |
| 끝 상태 | 표 머리 'Zn²⁺' | Bader 전자 ≈ 11.9 → **Zn⁰ 에 가깝다** [판독 Fig. S3]. 표의 이름은 처음 넣은 전하일 뿐이다 |
| 'bare Zn' | *"high dissociation energy on bare Zn (1.01–15.36 eV)"* (p.2) | 진공의 홀 덩어리 (§0) |

**왜 음수가 되나 (쉬운 말)** — 물 여섯을 떼는 일은 짐을 내리는 일처럼 힘이 든다 (홀 덩어리 +15.36 eV). 그런데 진공 속 맨 Zn²⁺ 는 전자를 몹시 원한다. 옆에 전자를 내줄 탄소가 있으면 전자 둘을 받아 Zn 원자가 되면서 큰 에너지를 돌려받는다. 두 값을 합치면 거의 0 이 되고, 전자를 싸게 내주는 탄소 (일함수가 작은 쪽) 에서는 음수가 된다. 합이 음수라고 해서 **물이 쉽게 떨어졌다는 뜻은 아니다**.

**계산이 이 논문의 논증에서 하는 일** — ① 일함수 2.79 ↔ 4.06 eV (NC 가 전자를 잘 준다) → ② 흡착 −2.2 ↔ −1.4 eV (NC 에 더 잘 붙는다) → ③ 떼기 에너지 음수 ↔ 양수 (NC 위에서는 물이 저절로 떨어진다) → ④ Bader 증가 (전자가 건너간다) → ⑤ 결합이 없으니 바깥 헬름홀츠 층의 일이다 → ⑥ 실험의 R_ct · Ea 가 작다. ①–② 는 계산값이 그대로 받친다. ③ 은 환원 에너지가 섞였고 (위 표), ④ 는 순수 C 에서도 같으며 (§9-②), ⑤ 는 용매 · 전기장이 없는 상자에서 한 말이고 (§9-⑤), ⑥ 은 막 성질의 몫과 갈리지 않는다 (§9-⑩) [카드 해석].

**전자 두 개의 셈** [카드 산술] — 일함수 차 4.06 − 2.79 = 1.27 eV → × 2 = **2.54 eV**. 떼기 에너지 차 (물 0 · Table S1): graphitic 2.09424 + 0.59845 = **2.69** · pyridinic 2.78 · pyrrolic 2.59 eV. 모두 2.54 에서 0.05–0.24 eV 안이다. **그러나 이 가까움을 그대로 믿으면 안 된다.** Table S1 의 0 점은 *"the adsorbed Zn(H₂O)₆²⁺"* (p.3) 이고 흡착 세기가 기판마다 다르다. 흡착 (Fig. 1d) 을 더해 시작을 '떨어진 이온 + 기판' 으로 맞추면 물 0 의 값은 순수 C −1.356 + 2.094 = **+0.74** · graphitic **−2.82** · pyridinic **−2.95** · pyrrolic **−2.66** eV 이고, 차는 3.56 · 3.68 · 3.40 eV 다. 2.54 는 그 69–75 % 다. 나머지 0.9–1.1 eV 는 일함수로 설명되지 않는다 (전하를 띤 두 조각의 끌림 · 조각 크기 · 용매 없음 같은 것이 섞였을 수 있다 [카드 해석]). 일함수가 어느 N 종류의 조각 값인지는 원문에 없다 [미확인].

## 5. 핵심 수치

### 5-1. DFT

| 남은 물 (개) | graphitic N | pyridinic N | pyrrolic N | 순수 C (graphene) | 홀 덩어리 ('Hydroated Zn') |
|---|---|---|---|---|---|
| 5 | −0.176 | −0.095 | −0.216 | −0.110 | 1.01 [인쇄 p.2] |
| 4 | −0.176 | −0.126 | −0.219 | 0.856 | figure-read ≈ 2.1 |
| 3 | −0.176 | −0.166 | −0.243 | 1.281 | figure-read ≈ 3.9 |
| 2 | −0.598 | −0.405 | −0.427 | 1.830 | figure-read ≈ 6.4 |
| 1 | −0.598 | −0.522 | −0.431 | 1.946 | figure-read ≈ 10.5 |
| 0 | −0.598 | −0.687 | −0.494 | 2.094 | 15.36 [인쇄 p.2] |

(누적 eV · 앞 네 열 = Table S1 [인쇄 · 셋째 자리 반올림] · 마지막 열 = Fig. 1e) 홀 덩어리의 단계 차는 ≈ 1.0 · 1.1 · 1.8 · 2.5 · 4.1 · 4.9 eV [판독 + 카드 산술].

| 양 | 값 | 위치 · 표지 |
|---|---|---|
| 흡착 [Zn(H₂O)₆]²⁺ | 순수 C −1.356 · pyrrole-N −2.171 · graphitic-N −2.222 · pyridine-N −2.258 eV | Fig. 1d [인쇄] · p.2 |
| E_Fermi · φ | NC −2.59 · 2.79 / 순수 C −3.86 · 4.06 eV (E_vacuum 0.20) | Fig. 1c · p.2 [인쇄] |
| Zn 의 Bader 전자 — 물 6 | 홀 덩어리 10.56 | p.3 [인쇄] |
| 〃 물 3 | 홀 덩어리 ≈ 10.56 · 순수 C ≈ 11.28 · graphitic ≈ 11.26 · pyrrolic ≈ 11.37 (pyridinic 막대 없음) | Fig. S3 [판독] |
| 〃 물 0 | 홀 덩어리 ≈ 10.0 · 순수 C ≈ 11.95 · graphitic ≈ 11.96 · pyrrolic ≈ 11.93 · pyridinic ≈ 11.91 | Fig. S3 [판독] |
| Zn–O · 떼기 문턱 | ≈ 2.12 · 2.5 Å | SI p.7 [인쇄] |

### 5-2. 실험 (2 M ZnSO₄)

| 양 | NC-Nafion@Zn | C-Nafion@Zn | Nafion@Zn | 맨 Zn | 위치 |
|---|---|---|---|---|---|
| 접촉각 (°) | 101.0 | 110 | 100.7 | 101.8 | p.5 · Fig. 2e · S4c · S5c · S6 |
| 물 흡수 (%) | 0.65 | 1.31 | 1.64 | — | Fig. 2g |
| 수명 0.5/0.5 (h) | 2598 | 535 | 476 | 236 | p.5 · Fig. 3a |
| 수명 1/0.5 (h) | 3400 | 1352 | 601 | 210 | p.5 · Fig. 3b |
| 수명 5/1 (h) | 2000 (표 S2 는 2008) | 442 | 210 | 150 | p.5 · Fig. 3c |
| 수명 10/10 (h) | 200 | 54 | 42 | 4 | p.5 (범례는 §9-⑭) |
| 수명 시험 중 과전압 (mV) | 5/1: 43.5 (처음) → 56 (끝) · 10/10: 80 | — | — | — | p.5 · Fig. 3c · S15 |
| 수명 @ Zn 이용률 57 % (h) | 82 | figure-read ≈ 44 | figure-read ≈ 42 | figure-read ≈ 27 | p.5 · Fig. S16 |
| 과전압 0.5 → 8 mA cm⁻² (mV) | 25 → 83.5 | figure-read ≈ 30 → 102 | — | figure-read ≈ 58 → 132 | p.6 · Fig. 3f |
| 교환 전류 (mA cm⁻²) | 6.66 | 5.74 | — | 5.32 | p.6 · Fig. 3f |
| R_ct (Ω) | 150 | 200.9 | 277.3 | 655.8 | p.6 · Fig. 4a (글 층은 Ω 를 빠뜨림) |
| Ea (30–70 °C · kJ mol⁻¹) | 14.6 (그림 14.57) | — | — | 32.1 (32.09) | p.6 · Fig. 4b |
| 수송수 | 0.75 | 0.56 | — | 0.26 | p.6 · Fig. S18 |
| 이온 전도도 (mS cm⁻¹) | 29.78 | 19.43 | 14.33 | — | p.6 · Fig. 4c (§9-⑨) |
| 막 저항 (Ω) | 0.74 | 1.18 | 1.33 (곡선의 절편은 figure-read ≈ 1.25) | — | Fig. S19 |
| 핵생성 과전위 (mV) | 71 | — | — | 93 | p.6 · Fig. 4d |
| CA −150 mV 끝 전류 (mA cm⁻²) | figure-read ≈ −9.9 | figure-read ≈ −10.2 (≈ 260 s 뒤 평평 [인쇄]) | figure-read ≈ −11.8 (≈ 190 s 뒤 평평 [인쇄]) | figure-read ≈ −16.8 (글: −8.5 → −16.4 · 500 s 넘게 계속 커짐) | p.7 · Fig. 4e |
| HER 전위 @ 10 mA cm⁻² (V) | −2.05 | −2.0 | −1.91 | −1.88 | p.7 · Fig. 4g |
| Zn‖Cu CE (0.5/0.5) | 99.1 % · 500 회 | 240 회 | 230 회 | 124 회 | p.7 · Fig. 4i |
| 20 회 뒤 높이 차 (µm) | 2.48 | — | — | 31.41 | p.8 · Fig. 5e · 5f |

[카드 산술] Ea 는 Fig. 4b 의 다섯 점 (30–70 °C) 으로 다시 셈하면 ≈ 15 · ≈ 32 kJ mol⁻¹ (= 0.15 · 0.33 eV) 로 맞는다. 수송수도 Fig. S18a 판독값 (I₀ ≈ 0.150 · I_S ≈ 0.127 mA · R ≈ 111 → 118 Ω) 을 식 3 에 넣으면 0.75 로 맞는다. σ 의 비 1.53 · 2.08 도 맞다.

### 5-3. 완전지 (Mn₃O₄/CNT · 2 M ZnSO₄ + 0.2 M MnSO₄)

| 양 | NC-Nafion@Zn | 맨 Zn | 위치 |
|---|---|---|---|
| 용량 0.1 · 0.3 · 0.5 · 0.8 · 1.0 · 2.0 A g⁻¹ | 337.6 · 298.8 · 270.1 · 230.3 · 177.8 · 130.1 mAh g⁻¹ | figure-read ≈ 310 · 260 · 200 · 158 · 120 · 80 | p.10 · Fig. 6c |
| 2 A g⁻¹ 수명 | 9300 회 · 116.7 mAh g⁻¹ · 91.3 % | 430 회 · 28.5 % | p.10 · Fig. 6e |
| R_s · R_ct (Ω) | 0.7 · 91.4 | 2.9 · 198.9 | Table S3 |
| 파우치 1.0 A g⁻¹ | 450 회 · 127.2 mAh g⁻¹ · 71.7 % | — | p.10 · Fig. 6g |

## 6. 절별 결과 (원문 순서)

① **서론 (p.1–2)** — [Zn(H₂O)₆]²⁺ 가 안쪽 헬름홀츠 층까지 물을 끌고 와 수소 발생 · 부식 · 수지상을 부른다. 전해질 첨가제나 극성 작용기 코팅은 Zn²⁺ 를 '붙잡아' 물을 떼지만, 붙잡은 것을 다시 놓는 단계가 느리다. 그래서 **붙잡지 않고 전자만 건네 떼자**는 것이 출발점이다.
② **DFT (p.2–3 · Fig. 1 · S1–S3)** — Nafion 의 –SO₃⁻ 가 SO₄²⁻ 를 밀고 수화 Zn²⁺ 를 잡는다 (ESP). NC 는 페르미 준위가 1.27 eV 높다. 흡착은 순수 C −1.36 ↔ N 도핑 −2.17 ~ −2.26 eV. 떼기 에너지는 N 도핑에서만 끝까지 음수다. *"no formation of any type of chemical bonds between the Zn²⁺ and NC"* 이므로 탈용매화가 바깥 헬름홀츠 층에서 일어난다고 말한다. 이어 *"completely reduced and dehydrated as they reach the near anode interface"* 라고도 적는다.
③ **코팅 (p.3–5 · Fig. 2 · S4–S13)** — 세 코팅 모두 매끈하고 두께가 비슷하다. NC 는 구겨진 얇은 판 · 비정질 · N 33.7 at% (XPS) · 32.5 at% (원소 분석). 접촉각은 넷이 비슷하고 (100.7–110°), 물 흡수는 NC-Nafion 이 가장 작다. 벗김 힘은 두 막이 비슷하게 흔들린다 [판독 Fig. 2h].
④ **대칭 셀 (p.5–6 · Fig. 3 · S14–S16)** — NC 15 mg 이 가장 길다 (5 · 10 · 20 mg 은 figure-read ≈ 880 · 1160 · 1600 h). 모든 조건에서 NC-Nafion 이 가장 길다.
⑤ **수송 · 계면 (p.6–7 · Fig. 4 · S17–S19)** — R_ct · Ea · 수송수 · 전도도 · 핵생성 과전위 · CA · HER · CE.
⑥ **형상 (p.8 · Fig. 5a–f · S20–S22)** — 맨 Zn 은 돌기와 황산수산화아연, 코팅 Zn 은 평평. 단면 사진에서 **Zn 은 코팅 아래 (Zn 박 위) 에 쌓인다** — 환원이 코팅 속 탄소에서 일어나지 않았다는 실험 근거로 읽힌다 [카드 해석 · §9-②].
⑦ **FEM (p.9 · Fig. 5g–j · S23)** — 맨 Zn 은 돌기 끝에 전류가 몰리고, 코팅은 통로가 전류를 나눈다. 입력이 결과를 정하는 정성 그림이다.
⑧ **완전지 (p.9–10 · Fig. 6 · S24–S26)** — 9300 회 · 파우치 450 회.

## 7. Figure set

모두 크롭을 열어 봤다 (본 그림 60 / 안 본 그림 0 · 못 받은 영상 9 는 머리 주석).

| Fig | 내용 | 우리 활용 |
|---|---|---|
| Fig. 1 | (a) 도식 (b) SO₄²⁻ · Nafion · Zn(H₂O)₅²⁺–Nafion 의 ESP (c) 평면 평균 퍼텐셜 · 페르미 준위 · 일함수 (d) 흡착 막대 (e) **물 6 → 0 떼기 에너지** — 0 위는 눈금 6 eV, 아래는 0.4 eV 로 **세로축이 15 배 다르다** | (e) 가 이 카드의 중심. 축을 갈라 그려 −0.5 eV 가 +6 eV 만큼 커 보인다 → 우리 그림은 한 눈금으로 · (b) 는 이름이 뒤바뀐 것으로 보이고 색 눈금 끝값이 셋 다 달라 ③ 의 반면교사 |
| Fig. 2 | (a) 제조 (b–e) NC-Nafion@Zn SEM · EDS · 단면 9.2 µm · 접촉각 (f) 맨 Zn (g) 물 흡수 (h) 벗김 (i–k) NC 의 SEM · TEM · XPS | (d) 바인더 층 두께 ≈ 9 µm — 채정 막의 한 면 10 µm 와 비슷한 크기 |
| Fig. 3 | (a–c) 대칭 셀 수명 (d) 문헌 비교 (e) 율속 (f) 과전압–전류 직선 | (f) 직선이 원점을 안 지난다 (§9-⑪) |
| Fig. 4 | (a) Nyquist (b) Arrhenius (c) 전도도 (d) CV (e) CA (f) 도식 (g) HER (h) Tafel (i) CE | (b) R_ct 의 Ea 를 'desolvation energy barrier' 라 부름 — liu2025 · yang2024 · hu2025 와 같은 관행 · 계산값과 같은 축에 안 놓는다 |
| Fig. 5 | (a · b) 도금 중 현미경 (c · d) 단면 (e · f) 높이 지도 (g–j) COMSOL | (d) Zn 이 코팅 **아래** 쌓임 |
| Fig. 6 | (a) CV (b) Nyquist (c) 율속 (d) 0.1 A g⁻¹ 곡선 (e) 9300 회 (f–h) 파우치 | 없음 (망간 양극) |
| Fig. S1 | DOS — 조각이라 봉우리가 띄엄띄엄 · 세로 단위 states eV⁻¹ | 유한 조각이라는 확인 |
| Fig. S2 | 순수 C 위에서 물 6 · 4 · 3 · 2 · 1 · 0 개의 구조 (5 개는 없음) | H 로 막은 조각 · 떨어진 물이 그림에서 빠짐 |
| Fig. S3 | **Zn 의 Bader 전자 수** — 물 6 · 3 · 0 | 이 논문을 다시 읽게 하는 그림 (§0 · §9-①) |
| Fig. S4 · Fig. S5 · Fig. S6 | C-Nafion · Nafion 코팅의 SEM · 단면 · 접촉각 · EDS · 맨 Zn 접촉각 | 없음 |
| Fig. S7 | 네 전극 XRD — Zn 봉우리뿐 | 없음 |
| Fig. S8 · Fig. S9 · Fig. S10 | 순수 탄소 SEM · NC XRD (≈ 26° 넓은 봉우리 [판독]) · HAADF + EDS | 없음 |
| Fig. S11 · Fig. S12 · Fig. S13 | NC Raman · N 1s · C 1s | N 1s 는 pyridinic 이 가장 크다 [판독] |
| Fig. S14 | NC 양 네 가지의 대칭 셀 | 없음 |
| Fig. S15 · Fig. S16 | 10/10 · Zn 이용률 57 % 수명 | S15 범례 ↔ 본문이 어긋남 (§9-⑭) |
| Fig. S17 · Fig. S18 · Fig. S19 | 온도별 Nyquist · 수송수 CA · 막는 전극 Nyquist | S19 의 저항으로 전도도 검산 (§9-⑨) |
| Fig. S20 · Fig. S21 · Fig. S22 | 20 회 뒤 SEM 둘 · XRD | ZSH 봉우리 자리 12.3 · 16.1 · 24.5° |
| Fig. S23 | COMSOL 첫 형상 — 코팅 줄이 높이 figure-read ≈ 3 → 18 µm 자리에 있음 | 실제 두께 9.2 µm 보다 두껍다 |
| Fig. S24 · Fig. S25 · Fig. S26 | MOC XRD · SEM · 충방전 곡선 | S26 은 캡션의 (a)(b) 가 그림 속 이름과 반대 |
| Table S1 | 떼기 에너지 (기판 넷) | §5-1 에 옮김 |
| Table S2 · Table S4 | 대칭 셀 · 완전지 문헌 비교 | 없음 |
| Table S3 | 완전지 EIS | — |
| 식 1–5 (SI) | 교환 전류 · Arrhenius · 수송수 · 전도도 · 물 흡수 | — |
| 식 6 (SI) | 흡착 에너지 | 떼기 에너지의 식은 없다 |

## 8. 우리 계획과 비교 (허브 §2 — 2026-12-22 판)

| 계획 줄 | 이 논문이 한 것 | 같은 점 / 다른 점 | → 설계에 반영 |
|---|---|---|---|
| 공통 틀 (덩어리 + 연속 용매 · ORCA) | VASP PBE · 진공 상자 속 +2 이온 | 다른 틀 — 용매 없음 · 전하 보정 없음 · 분산 없음 | 우리는 연속 용매를 걸고 표 머리에 용매 · 전하를 적는다. 주기 상자에서 전하를 띤 덩어리를 돌리지 않는다 |
| ② 단계 탈용매화 | 기판 위 누적 떼기 에너지 · 홀 덩어리 여섯 합 15.36 eV | 부호 (떼는 쪽 +) 는 같다 · 끝 상태의 **전하가 +2 에서 0 으로** 바뀐 것이 결정적으로 다르다 | ① 단계마다 Zn 의 원자 전하를 표에 넣고, 시작 덩어리와 크게 달라지면 '탈용매화' 표에서 뺀다 ② 누적값인지 단계 차인지 머리에 적는다 ③ 이완 중 물이 여럿 한꺼번에 떨어지면 그 칸을 '단계 아님' 으로 표시한다 |
| ② 문헌 칸 | 홀 덩어리 기체상 합 15.36 eV (PBE) | wei2022 기체상 19.1 (B3LYP) · cao2025 C-PCM 7.09 | 같은 '여섯 다 떼는 합' 이 수준에 따라 이렇게 흩어진다 → 계획대로 주 표에 안 싣는다 |
| ① 교환 | 없음 (Zn(H₂O)₅²⁺–Nafion 구조를 그렸으나 에너지 없음) | — | 가져올 것 없음 |
| ③ ESP | 등치면 · 방법 없음 · 끝값 셋 다 다름 · 이름 뒤바뀜 | 우리 계획 (한 눈금 · 등치면 0.001 · V_s 표) 의 반면교사 | 그림마다 분자 이름을 구조 (물 · Zn 유무) 와 다시 맞춰 보는 점검 한 줄 |
| ④ 요오드종 · ⑤ 투과 | 없음 | — | 없음 |
| 분광 | 탄소 Raman · XPS 만 | — | 없음 |
| Fig 2 의 활성화 에너지 | R_ct Arrhenius 14.6 ↔ 32.1 kJ mol⁻¹ (0.15 ↔ 0.33 eV) | 채정 실험과 같은 꼴 | 문헌 비교 칸의 한 줄 (조건 = Zn‖Zn · 2 M ZnSO₄ · 30–70 °C) · '탈용매화 장벽' 이라 부르지 않는다 |
| MD | 없음 | — | 없음 |

## 9. 원문 문제 (검산)

① **끝에 남은 것은 Zn²⁺ 가 아니다** — 물 0 개에서 Zn 의 Bader 전자는 순수 C · N 도핑 넷 모두 ≈ 11.9 [판독 Fig. S3]. 홀 덩어리는 10.0 이다. Table S1 의 'Zn²⁺' 행은 환원된 Zn 의 값이다. 본문도 *"completely reduced and dehydrated"* (p.3) 라고 쓰면서 같은 값을 '탈용매화' 로 부른다.
② **순수 탄소에서도 같은 전하 이동** — ①의 순수 C 막대가 N 도핑과 같은 높이다. 물 3 개에서도 순수 C ≈ 11.28 ↔ graphitic ≈ 11.26 으로 오히려 조금 크다. 'NC 가 전하 이동을 켠다' (초록) 를 받치지 못한다. 저자는 환원 자리를 코팅과 Zn 의 경계라고 적었다: *"gradually dehydrate/dissociate by obtaining electrons from NC, and finally achieving complete dehydration and undergoing a reduction reaction at the interface of the NC-Nafion and Zn substrate"* (p.3). 단면 (Fig. 5d) 도 Zn 이 코팅 **아래** 쌓인 것을 보인다. 그런데 계산은 탄소 위에서 이미 ≈ 11.9 개, 곧 환원이 끝난 상태다. 계산대로라면 Zn 은 코팅 속 탄소에 쌓여야 한다 → 계산이 그린 일과 실험에서 일어난 일이 다르다 [카드 해석].
③ **'bare Zn' 이라는 이름** — 1.01–15.36 eV 는 Zn 금속 면의 값이 아니라 홀 덩어리로 읽힌다 (§0). 범례도 그림 1e 는 'Hydroated Zn' · 그림 S3 은 'Bare Zn' 으로 다르다. 그래서 '맨 Zn 에서는 어렵고 NC 에서는 쉽다' 는 비교가 성립하지 않는다. 실제 Zn 금속 면을 계산했다면 그 면도 전자를 내주므로 값이 크게 내려갈 것이다 [카드 해석].
④ **떼기 에너지의 식이 없다** — 뗀 물의 기준 · 단계인지 누적인지 · 이완 중간 구조인지 최종 구조인지 없다. graphitic N 은 여섯 칸에 값이 둘뿐이다 (§4).
⑤ **진공 계산으로 '바깥 헬름홀츠 층' 을 말한다** — 용매 · 전기장 · 전극 퍼텐셜이 없는 상자에서 '화학 결합이 안 생겼다' (결합 분석도 없음) 는 이유만으로 탈용매화 자리를 정했다 (p.3). 속도 계산이 없는데 제목은 'ultrafast' 다.
⑥ **페르미 준위 논리** — 진공 기준으로 높은 NC 의 페르미 준위는 Zn 박과 닿는 순간 Zn 과 같아진다 (일반 지식). 섞은 코팅이 전자를 흘리는지 (전자 전도도) 도 재지 않았다. 따라서 '높은 페르미 준위가 전자를 민다' 는 그림은 전지 안에서 그대로 서지 않는다 [카드 해석].
⑦ **모형 ↔ 재료** — 모형 조각의 N 은 4–5 개 [판독 Fig. 1d] 로 재료의 33.7 at% (탄소 둘에 질소 하나꼴) 와 멀다. 이만한 질소면 질화탄소에 가까운 재료일 수 있다 [카드 해석].
⑧ **Fig. 1b 의 이름이 뒤바뀐 것으로 보인다** — 'Nafion' 그림에는 술폰산 옆에 물 분자 여럿과 파란 (양전하) 끝이 있고, 'Zn(H₂O)₅²⁺–Nafion' 그림에는 물이 없고 술폰산 끝이 빨갛다 [판독 700 dpi]. 두 이름을 바꿔야 본문 설명과 맞는다. 도식의 '–SO₃²⁻' 도 전하가 틀렸다 (–SO₃⁻).
⑨ **이온 전도도가 식과 안 맞는다** — 식 4 에 Fig. S19 의 저항 · SEM 두께 · 0.785 cm² 를 넣으면 NC-Nafion 9.2 µm/(0.74 Ω × 0.785 cm²) = **1.58** · C-Nafion 1.04 · Nafion 0.89 mS cm⁻¹ 이다 [카드 산술]. 보고값 29.78 · 19.43 · 14.33 은 16–19 배 크다. Fig. S19 캡션은 *"symmetric cells"* 라 두 전극에 다 입혔을 수 있다. 그때는 두께가 두 배라 3.17 · 2.07 · 1.78 mS cm⁻¹ 이고 어긋남은 8–9 배로 준다 — 그래도 안 맞는다 [카드 산술]. 보고값이 나오려면 저항에 걸린 막이 모두 ≈ 150–180 µm 여야 한다. 다른 두께로 쟀다면 그 말이 없다. 막는 전극도 Ti (SI) ↔ 스테인리스 (본문) 로 다르다.
⑩ **R_ct 의 Ea = '탈용매화 장벽'** — R_ct 는 물 떼기 · 전하 이동 · 막 속 이동 · 접촉 면적이 섞인 값이다. C-Nafion · Nafion 의 Ea 가 없어 'NC 때문' 인지 'Nafion 때문' 인지도 갈리지 않는다.
⑪ **교환 전류** — 식 1 은 원점을 지나는 직선인데 Fig. 3f 의 직선은 전류 0 에서 figure-read ≈ 24 (NC) · ≈ 59 mV (맨 Zn) 를 지난다. 기울기만 쓴 값 (양 끝점 기울기로 6.6 ✓ [카드 산술]) 이라 0.5 mA cm⁻² 한 점을 식 1 에 넣으면 ≈ 1.0 mA cm⁻² 다. 과전압도 25–132 mV 로 식 1 의 작은 과전압 가정 (RT/F ≈ 26 mV) 을 넘는다.
⑫ **부식 전류** — 본문은 NC-Nafion 이 '더 낮은 부식 전류' (p.7) 라 했으나 Fig. 4h 에서 NC-Nafion 곡선은 ±0.1 V 에서 가장 **높다** (−0.11 V 에서 log i ≈ 0.6 ↔ 맨 Zn ≈ −0.4 → ≈ 10 배) [판독]. 부식 전류 숫자는 어디에도 없다. 부식 전위가 조금 높은 것 (≈ −12 ↔ −21 mV [판독]) 만 맞다.
⑬ **유지율의 기준이 셀마다 다르다** — 코인 91.3 % 는 첫 용량 (116.7/0.913 = 127.8 mAh g⁻¹) 기준이다. Fig. 6e 는 그 뒤 ≈ 165 까지 올랐다가 ≈ 5500 회에 ≈ 98 로 내려간 뒤 다시 오른다 [판독]. 최고점 기준이면 ≈ 71 % 다. 파우치 71.7 % 는 127.2/0.717 = 177 로 **최고점** (≈ 80 회) 기준이다 [카드 산술].
⑭ **10/10 수명의 짝** — 본문은 C-Nafion 54 h · Nafion 42 h, Fig. S15 범례는 C-Nafion ≈ 43 h (보라) · Nafion ≈ 55 h (주황) 로 반대다 [판독]. 맨 Zn 은 본문 4 h ↔ 곡선은 ≈ 35 h 까지 그려져 있다.
⑮ **그림 번호 · 캡션** — Fig. 5 캡션은 (c, d) 맨 Zn · (e, f) NC-Nafion 이라 하고, 그림과 본문은 (c · e) 맨 Zn · (d · f) NC-Nafion 이다. 본문 p.9 는 Fig. 5g, h 를 맨 Zn · 5i, j 를 NC-Nafion 이라 하지만 그림 · 캡션은 (g · i) · (h · j) 다. Fig. S26 캡션은 (a) NC-Nafion · (b) 맨 Zn 인데 그림 속 글자는 반대다. 본문은 맨 Zn 을 Video 4 라 부르는데 받은 목록의 파일 이름은 Video 4 = NC-Nafion@Zn 이다 (영상은 못 봄).
⑯ **현미경 눈금** — Fig. 5a 의 막대 '0.2 cm' 로 재면 30 분 뒤 박의 처음 가장자리 밖으로 자란 두께가 왼쪽 ≈ 0.044 · 오른쪽 ≈ 0.052 cm 다 [판독 · 점선 구역의 너비 ≈ 0.19 cm 는 절반 넘게 박 몸통 위라 두께가 아니다]. 10 mA cm⁻² × 0.5 h = 5 mAh cm⁻² 의 조밀한 Zn 은 8.5 µm 다 [카드 산술 · 0.585 mAh cm⁻² µm⁻¹]. 그 50–60 배 안팎이라 [카드 산술], 성긴 돌기임을 봐줘도 커서 눈금 표기가 의심스럽다. 캡션 · 본문의 도금 전류 단위도 'mA cm⁻¹' 이다.
⑰ **COMSOL** — 글은 5 mA cm⁻² (= 50 A m⁻²), 그림의 벌크 색은 ≈ 33 A m⁻² 다 [판독 Fig. 5g]. Zn²⁺ 흐름 ≈ 3.5 × 10⁻⁴ mol m⁻² s⁻¹ 을 2F 로 곱하면 ≈ 68 A m⁻² 라 두 그림끼리도 안 맞는다 [카드 산술]. 코팅 줄 두께 figure-read ≈ 15 µm (Fig. S23b) ↔ 실제 9.2 µm.
⑱ **Zn 이용률 57 %** — Fig. S16 의 한 번 도금이 ≈ 1 h [판독] → 10 mAh cm⁻². 57 % 면 Zn 이 17.5 mAh cm⁻² (≈ 30 µm) 여야 하는데 시약 목록의 Zn 박은 50 µm (29.3 mAh cm⁻² → 34 %) 뿐이다 [카드 산술]. 얇은 박을 따로 썼다면 그 말이 없다.
⑲ **다른 논문에서 남은 글 · 표기 실수** — *"the existence of the DLC/Sn-DLC layer"* (p.6) 는 같은 그룹의 앞 논문 [22] 의 층 이름이다. Mn₄O₃ (초록 · 결론) ↔ Mn₃O₄ · *"promote the solvation process"* (탈용매화여야 함 · p.5) · Bader 의 단위 'eV' 와 이름 'barde' · Fig. 3e 'mA m⁻²' · 아세트산망간 화학식 'Mn(CHCOO)₂' 와 결정수 4 ↔ 2 · ZSH 카드 39–0690 (본문) ↔ 39-0688 (Fig. S22) · Fig. 6a 가로축 0.9 · 1.2 · **1.6** · 1.8 이 같은 간격 (1.5 여야 함) · 본문은 −2.59 · −3.86 eV 를 *"vs. vacuum"* 이라 했으나 (p.2) Fig. 1c 의 진공 준위는 0.20 eV 라, 진공 기준이면 −2.79 · −4.06 이다.
⑳ **문헌 비교 그림** — Fig. 3d 의 1300 h 막대는 Adv. Mater. 2021, 33, 2101649 라 적혔는데 Table S2 는 Adv. Energy Mater. 2024, 14, 2304138 이다. PVB@Zn (Adv. Funct. Mater. 2020, 30, 2001263) 은 그림에서 2000599 로 두 번 적혔다. 5/1 조건 '이 논문' 막대는 ≈ 2100 h 에 서 있다 (글 2000 · 표 2008) [판독].
㉑ **같은 전극의 저항이 그림마다 다르다** — NC-Nafion@Zn 은 Fig. 4a 150 · Fig. S17a (30 °C) figure-read ≈ 140 · Fig. S18a (CA 앞) figure-read ≈ 111 Ω, 맨 Zn 은 655.8 · figure-read ≈ 580 · figure-read ≈ 710 Ω 이다. 셀마다 10–30 % 흔들리는데 되풀이 셀 · 오차 막대가 없다. NC-Nafion ↔ C-Nafion 의 차 (Fig. 4a 의 150 ↔ 200.9 Ω) 는 이 흔들림과 크기가 비슷하다 [카드 해석]. 순서는 Fig. S18 에서도 같다 (figure-read ≈ 111 ↔ ≈ 213 Ω).

## 10. 인용 가능 문장 · 주의

- 쓸 수 있는 꼴: "Guo et al. (Natl. Sci. Rev. 2025) reported an EIS-derived activation energy of 14.6 kJ mol⁻¹ for NC-Nafion-coated Zn versus 32.1 kJ mol⁻¹ for bare Zn in 2 M ZnSO₄ (30–70 °C)." — '전하 이동 저항의 활성화 에너지' 로 부른다.
- 계산을 부를 때: "vacuum PBE energies in which the Zn centre is reduced (Bader ≈ 12 e⁻) as water is removed" 라는 단서를 꼭 단다.
- **인용 금지**: '탈용매화 에너지 −0.69 eV 로 자발적' · '맨 Zn 에서 15.36 eV' · '질소 도핑이 전하 이동을 켠다' · '이온 전도도 29.78 mS cm⁻¹'.
- 근거 원문 (크롭으로 남김):
  - *"The [Zn(H₂O)₆]²⁺ shows high dissociation energy on bare Zn (1.01–15.36 eV) and pure C (–0.11–2.09 eV)"* (p.2 · `txt_p2_dissociation_bare_zn.png`)
  - *"Notably, there is no formation of any type of chemical bonds between the Zn²⁺ and NC, suggesting that the desolvation process of Zn(H₂O)₆²⁺ occurs in the OHL"* (p.3 · `txt_p3_spontaneous_no_bond.png`)
  - *"That is to say, the hydrated Zn²⁺ ions are completely reduced and dehydrated as they reach the near anode interface"* (p.3 · `txt_p3_reduced_dehydrated.png` · 앞 문장 `txt_p3_bader_10_56.png`)
  - *"When the distance between Zn and O increases to 2.5 Å during the subsequent relaxation process, it is defined as the desolvation of hydrated zinc ions"* (SI p.7 · `txt_Sp7_dft_cell_desolvation_def.png` · 계산 수준 `txt_Sp6_dft_settings.png`)
  - 초록 `txt_p1_abstract_claim.png` · 페르미 준위 `txt_p2_fermi_level.png` · 흡착 `txt_p2_adsorption.png` · N 양 `txt_p5_n_content.png` · DLC 문장 `txt_p6_i0_dlc_leftover.png` · Ea `txt_p6_ea_eis.png` · 수송수 · 전도도 `txt_p6_tzn_conductivity.png` · 높이 차 `txt_p8_lscm_xrd.png` · COMSOL `txt_p9_comsol_panels.png` · 제조 `txt_Sp3_coating_recipe.png` · 셀 `txt_Sp4_cell_assembly.png`

## 11. [미확인] 목록

떼기 에너지의 식과 뗀 물의 기준 / 넣은 전하와 배경 전하 보정 / VASP 판 · PAW 종류 · 분산 · 힘 수렴 / 탄소 조각의 원자 수 · N 개수 / 일함수를 낸 N 도핑 종류 / ESP 의 코드 · 등치면 · Nafion 토막의 끝 마감과 전하 / pyridinic N · 물 3 개의 Bader 값이 빠진 까닭 / 순수 탄소의 출처 / 전도도 시료의 두께 / 57 % 시험의 Zn 박 두께 / 완전지 전압 창 · 비용량 분모 · 시험 온도 / HER 기준 전극 / COMSOL 판 · 입력값 / GIF 4 · 동영상 5 의 내용 (N 도핑 위 탈수 구조).

## 12. 판독 원장 ([판독] = figure-read ≈ · 전체 그림에서 한 번 · 500–900 dpi 확대에서 한 번)

| 그림 | 방법 | 결과 · 불확실 |
|---|---|---|
| S3 | 세로 눈금 10 · 11 · 12 화소로 맞춤 → 막대 윗변 | 인쇄 10.56 이 10.56 으로 나와 맞춤 확인 · 물 3: 11.28 · 11.26 · 11.37 · 물 0: 10.01 · 11.95 · 11.96 · 11.93 · 11.91 · ±0.02 |
| 1e | 0–18 눈금 화소 → 네모 점 중심 (자동 1 · 눈 1) | 5 → 0 개: 1.07 (인쇄 1.01) · 2.13 · 3.93 · 6.39 · 10.5 · 15.34 (인쇄 15.36) · ±0.06 |
| 1b · 1d | 700–800 dpi 눈 두 번 | 물 분자가 있는 쪽 · N 원자 4–5 개 (겹쳐서 ±1) · 1d 막대 끝은 눈금으로 재면 표지보다 0.07–0.17 eV 깊다 → 표지 값을 썼다 |
| 3f | 0 · 40 · 80 · 120 눈금 | 맨 Zn 58 → 132 · C-Nafion 30 → 102 mV · 직선 절편 NC ≈ 24 · 맨 Zn ≈ 59 · ±3 |
| 4b | 두 직선의 양 끝 · 30–70 °C 를 1000/T 로 | −4.24 → −4.94 · −4.87 → −6.33 → 15 · 32 kJ mol⁻¹ |
| 4e · 4h | 눈금 화소 · 눈 두 번 | 끝 전류 ±0.3 · log i ±0.05 · 부식 전위 ±2 mV |
| 5a · 5g · 5i | 막대자와 점선 너비 (50 ↔ 48 화소) · 박의 처음 가장자리 밖 (700 dpi · 막대 100 ↔ 왼쪽 22 · 오른쪽 26 화소) · 색 눈금 | 0.19 · ≈ 0.044 · ≈ 0.052 cm (±0.01) · 33 A m⁻² (±2) · 3.5 × 10⁻⁴ (±0.3) |
| 6c · 6e · 6g | 눈금 화소 | 맨 Zn 율속 ±5 · 최고 165 · 최저 98 · 파우치 최고 178 mAh g⁻¹ · ±3 |
| S14 · S15 · S16 | 눈 두 번 | 880 · 1160 · 1600 h (±20) · 43 · 55 · 35 h (±2) · 27 · 42 · 44 h (±2) · 반주기 1 h |
| S18a | 눈금 화소 | I₀ 0.150 · I_S 0.127 mA · R 111 → 118 Ω |
| S17 · S18c · S19c · S23b | 검토에서 눈금 화소 | 30 °C 의 오른쪽 끝 140 · 580 Ω (±5 · ±10) · 맨 Zn CA 앞 710 Ω (±10) · Nafion 절편 1.25 Ω (±0.02) · 코팅 줄 3 → 18 µm (±0.3) |

## 13. 볼 참고문헌 (원문 서지 그대로 · 원문 목록에 DOI 없음)

- [30] Xu D, Wang Z, Liu C et al. Water catchers within sub-nano channels promote step-by-step zinc-ion dehydration enable highly efficient aqueous zinc-metal batteries. Adv Mater 2024; 36: 2403765. — 좁은 통로에서 물을 단계로 떼는 쪽 (②).
- [33] Zhang R, Feng Y, Ni Y et al. Bifunctional interphase with target-distributed desolvation sites and directionally depositional ion flux for sustainable zinc anode. Angew Chem Int Ed 2023; 62: e202304503. — 표 S2 의 MOF-E@Zn · MOF 를 탈용매화 자리로 쓴 코팅.
- [38] Cui Y, Zhao Q, Wu X et al. An interface-bridged organic-inorganic layer that suppresses dendrite formation and side reactions for ultra-long-life aqueous zinc metal anodes. Angew Chem Int Ed 2020; 59: 16594–601. — Nafion–제올라이트 (Zn-X) 코팅 · 'Nafion 통로 ≈ 4 nm' 의 출처.

## 14. 관련 카드

- `cao2025_skin_qsse_ppta_cof_tfb_tapt_desolvation_zn_i2` (Zn-4) — C-PCM 안 여섯 합 7.09 eV · 끝 상태가 다른 두 경로를 견준 같은 종류의 실수.
- `qu2026_stepwise_desolvation_porous_carbon_zn_edlc` (Zn-19) — 여섯 합 16.53 eV. 그쪽은 implicit 물을 걸었다는데도 이 논문의 진공 합 15.36 보다 크다 → 용매가 걸렸는지 의심을 더한다 [카드 해석].
- `wei2022_sppb_sulfonated_polyphenylene_coated_zn_anode_desolvation_zn_i2` (Zn-3) — 술폰산 이오노머 코팅의 짝 · 기체상 19.1 eV · –SO₃⁻ 가 물을 **대신 잡는다**는 반대 설명 (이 논문은 '안 잡는다').
- `cho2026_eipc_zn_anode_azib` — 그래핀 산화물 + PAA 막 · Zn 슬랩 위 단계값 (용매 모형 있음). 탄소를 섞은 고분자 코팅이라 재료 꼴이 가장 가깝다.
- `hu2025_pah_paa_self_assembled_polyelectrolyte_coated_zn_anode` (Zn-13) · `li2025_paa_modified_zn_anode_002_facet` · `yang2024_ionic_selective_separator_polyiodide_shuttle_zn_i2` — 코팅 · 분리막에서 R_ct 활성화 에너지나 CA 를 같은 꼴로 쓴 실험.

## 15. 용어집

- **바깥 / 안쪽 헬름홀츠 층 (OHL / IHL)** — 전극 바로 앞의 두 층. 안쪽은 물을 벗은 이온이 면에 직접 닿는 자리, 바깥은 수화 껍질을 두른 이온이 다가올 수 있는 한계.
- **비배위 전하 이동** — 이 논문의 말. 리간드가 Zn 에 결합하지 않고 전자만 넘긴다는 뜻. 전기화학에서는 보통 '환원' 이라 부르는 일이다 [카드 해석].
- **일함수 (φ)** — 고체에서 전자 하나를 진공으로 꺼내는 데 드는 에너지. 작을수록 전자를 쉽게 내준다.
- **Bader 전자 수** — 전자 구름을 원자마다 나눠 센 전자의 개수 (단위 e · eV 아님). 여기서는 Zn 원자 12 · Zn²⁺ 10 이 눈금이다.
- **NC** — 질소를 많이 넣은 비정질 탄소. **MOC** — Mn₃O₄ 알갱이 + 탄소 나노튜브 양극.
- **ZSH** — 황산수산화아연 Zn₄SO₄(OH)₆·nH₂O. Zn 표면 부산물.
- **CA (정전위 시간–전류)** — 전류가 계속 커지면 '2D 확산' (한곳에 몰려 자람), 일찍 평평해지면 '3D 확산' 으로 읽는 관행.

## 16. 🗨️ Q&A

**Q1. 이 논문의 떼기 에너지를 우리 ② 표의 문헌 칸에 넣어도 되나?**
A. 탄소 위 값 (−0.5 ~ +2.1 eV) 은 넣지 않는다. 끝에서 Zn 이 환원돼 다른 반응이다. 홀 덩어리의 15.36 eV 는 '기체상 여섯 합' 곁 줄로만 쓸 수 있고, 그때도 식이 없다는 단서를 단다.

**Q2. 왜 Zn 이 환원됐다고 보나?**
A. Bader 전자 수 때문이다. 같은 그림에서 물을 다 뗀 홀 이온은 10.0 인데 탄소 위 Zn 은 ≈ 11.9 다. 전자 두 개를 거의 다 받았다는 뜻이다. 저자도 '완전히 환원됐다' 고 적었다 (p.3).

**Q3. 일함수 × 2 가 맞는 것은 우연인가?**
A. 증명은 아니다. 다만 두 끝 상태가 '중성 Zn + 전자 둘을 잃은 탄소' 로 같다면, 기판 사이의 차는 주로 전자 둘을 꺼내는 값의 차가 된다. 2.54 와 2.59–2.78 이 가까운 것은 이 설명과 맞지만, 흡착 에너지까지 더해 시작을 맞추면 차가 3.40–3.68 eV 로 벌어진다 (§4). 그래서 '거의 전부' 가 아니라 '가장 큰 몫 (약 70 %)' 까지만 말할 수 있다. 조각에서 전자를 꺼낼수록 다음 전자는 더 비싸지는 효과는 넣지 않은 어림이다.

**Q4. 우리 PAA · PVDF 계산에도 같은 일이 생기나?**
A. 닫힌 껍질의 고분자 토막 + 연속 용매 조합에서는 가능성이 낮다 [카드 해석]. 그래도 단계마다 Zn 의 원자 전하를 적으면 추가 비용 없이 확인된다. 맨 Zn²⁺ 에 가까운 끝 단계 (물 1 → 0) 에서 특히 본다.

**Q5. 실험 결과는 믿을 만한가?**
A. 같은 셀에서 잰 수명 순서와 R_ct 순서는 서로 맞는다. 'NC 의 몫' 을 보려면 C-Nafion 과 견주는 것이 맞는 비교다 (3400 ↔ 1352 h · R_ct 150 ↔ 200.9 Ω). 물 흡수 (0.65 ↔ 1.31 %) 와 전도도도 함께 바뀌어, 전자 효과인지 막 성질 효과인지는 갈리지 않는다.

**Q6. Nafion 결과를 PAA 에 옮길 수 있나?**
A. '음전하 고분자 막이 SO₄²⁻ 를 밀고 Zn²⁺ 를 통과시킨다' 는 생각은 닮았다. 그러나 이 논문은 그것을 ESP 그림 하나로만 말했고, –SO₃⁻ 와 –COO⁻ 는 Zn²⁺ 를 잡는 세기가 다르다. 값은 옮기지 않는다.

**Q7. 못 받은 동영상이 이 판단을 바꿀 수 있나?**
A. Video 1–3 에는 N 도핑 위에서 물이 떨어지는 순서가 있을 것이다 (이름 기준). 물이 한꺼번에 떨어졌는지 (§4) 는 그걸로 확인할 수 있다. Bader 값이 말하는 끝 상태는 그대로다.
