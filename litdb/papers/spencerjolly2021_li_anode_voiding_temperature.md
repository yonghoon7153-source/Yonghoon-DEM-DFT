<!-- digest 2026-11-29 · litdb-curator · 우주배터리 트랙 원문 대조 편 (읽기 목록 key = slug).
     크로핑 16 장 (그림 15 · 표 1) 중 그림 11 장을 Read 로 직접 봤다: Fig. 1 · 2 · 3 · 4 · 5 · 6 · S1 · S4 · S5 · S6 · S7.
     안 본 것: Fig. S2 (비분할 XCT 원본) · S3 (덴드라이트 균열 XCT) · S8 (5 MPa 전체 전압 곡선) · S9 (PXRD) · Table 1 (PDF 텍스트로 읽음).
     inbox 에 xlsx · zip · 영상 부속 없음 (본문 PDF + SI PDF 둘뿐). 원자료는 Oxford Research Archive DOI 10.5287/bodleian:wVPOBgJBd 에 있다고 적혀 있다 (받지 않았다). -->

# Temperature Dependence of Lithium Anode Voiding in Argyrodite Solid-State Batteries — Spencer Jolly et al. (*ACS Appl. Mater. Interfaces* **2021**, 13, 22708)

> slug `spencerjolly2021_li_anode_voiding_temperature` · DOI `10.1021/acsami.1c06706` · type `exp 전용 (Li | Li₆PS₅Cl | Li 3 전극 · 2 전극 정전류 + EIS + XCT · 원자단위 계산 0)` · PDF `litdb/inbox/2. Temperature dependence of lithium anode voiding in argyrodite solid-state batteries.pdf` (본문 9 pp) + `2. Sup) …pdf` (SI 10 pp · Fig. S1–S9) · digested `2026-11-29` · status ✅ · 태그 **[외부]** **[우주]**
<!-- space: scenario=C · hyp=H1,H4 · claim=V10 -->

> elements: Li, P, S, Cl
> methods: —  (해당 없음 — 목록 기법 0 · 실측은 3 전극 정전류 박리/도금 · PEIS (등가회로 3RC, ZView) · X-선 CT (Zeiss Xradia Versa 510, Avizo 분할) · PXRD 뿐. DFT · MD · XPS · Raman 없음)

> **저자**: Dominic Spencer Jolly, Ziyang Ning, Gareth O. Hartley, Boyang Liu, Dominic L. R. Melvin, Paul Adamson, James Marrow, **Peter G. Bruce\*** (Oxford Materials · Chemistry · Faraday Institution · Henry Royce Institute) · 접수 2021-04-12 · 수락 04-21 · 게재 05-07 · 자금 EPSRC · Henry Royce · Faraday Institution (FIRG007/008) · 이해상충 없음 선언
>
> **이웃 카드 (링크만)**: [`kasemchainan2019_critical_stripping_current_dendrite_on_plating`](kasemchainan2019_critical_stripping_current_dendrite_on_plating.md) (ref 22 · 같은 그룹 · 같은 3 전극 방법의 원전 · 상온) · [`masias2019_li_metal_elastic_plastic_creep_properties`](masias2019_li_metal_elastic_plastic_creep_properties.md) (ref 48 · Li 항복 0.73–0.81 MPa 출처) · [`wang2019_li_se_interface_dynamics_stack_pressure_current_density`](wang2019_li_se_interface_dynamics_stack_pressure_current_density.md) (ref 24 · LLZO 압력–전류 지도) · [`doux2020_stack_pressure_assb`](doux2020_stack_pressure_assb.md) (ref 30) · [`spencerjolly2023_ag_graphite_interlayer_operando_xrd`](spencerjolly2023_ag_graphite_interlayer_operando_xrd.md) (같은 1저자 · Ag–C 인터레이어 · 60 °C CCD)

---

## 0. 이 digest 를 읽는 법

- 이 논문은 **우주배터리 트랙 V10 의 원문**이다. 기획은 이 논문을 "저온 Li/LPSCl 계면 voiding" 근거로 썼는데, **원문은 25 · 60 · 80 °C 에서만 voiding (박리 사이클) 을 쟀다.** −20 °C 는 **쉬는 셀의 EIS–압력 곡선 하나**뿐이다. 이 차이가 이 digest 의 핵심이다 (§우주 임무 관점).
- 모든 온도는 **셀 온도** (Huber 온도 챔버 ±0.02 °C, 글러브박스 안) 다. 외부 환경 온도 개념은 원문에 없다.
- `figure-read ≈` = 그림에서만 읽은 값. 본문 명시값과 구분한다. `✎` = 내가 원문 값으로 한 산수.

## 1. 한 줄 요약

Li 금속 | Li₆PS₅Cl 계면에서 방전 (박리) 시 생기는 공극은 **Li 공급 (크리프 + 자기확산) 이 이온 유출을 못 따라갈 때** 생기고, 이 공급은 **온도와 적층압이 둘 다 올리므로**: 1 MPa 에서 박리 임계 전류가 25 °C <0.25 → 60 °C (0.25, 0.5] → 80 °C (0.5, 0.75] mA cm⁻² 로 오르고, 5 MPa · 80 °C 에서는 2.5 mA cm⁻² 로 25 cycle 안정하다. 쉬는 계면의 전하전달 저항도 압력 · 온도에 의존해, **−20 °C 에서는 ≈12 MPa 까지 눌러야 평탄해진다** (25 °C 는 ≈1 MPa 이면 평탄).

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 동기 | Li 음극 ASSB 의 최대 운전 전류는 보통 도금 덴드라이트가 아니라 **방전 (박리) 공극의 임계 전류**가 정한다 (ref 22–24). 공극은 사이클마다 다 메워지지 않고 쌓여 접촉 손실 → 국부 전류 ↑ → 도금 시 덴드라이트 · 단락 (p1). |
| 가설 | Li 의 멱법칙 크리프 속도는 온도에 크게 오른다 (LePage 2019, ref 32) → 고온에서 공극 임계 전류가 올라야 한다 (p1). |
| 질문 | ① 온도가 박리 임계 전류를 얼마나 올리나 (1 MPa · 25/60/80 °C) ② 그걸 XCT 로 볼 수 있나 ③ 쉬는 계면의 전하전달 저항은 압력 · 온도에 어떻게 의존하나 (−20 / 25 / 80 °C) ④ 중간 압력 (5 MPa) + 고온 (80 °C) 조합이면 실용 전류에 닿나 ⑤ 형성 압력만 높고 운전 중 압력이 없으면? |
| 조성 | Li₆PS₅Cl (AMPCERA 구입) · PXRD 입방정 + Li₂S 불순물 피크 표시 (`Fig. S9`, 안 봄 · 캡션) |
| 연구유형 | 실험 전용 (계산 0) |

## 3. 핵심 수치 총정리 ★

### 3a. 박리 임계 전류 (3 전극 · 1 mAh cm⁻² 반주기 · 5 cycle 마다 0.25 mA cm⁻² 증가)

| 조건 | 안정 (마지막 단계) | 처음 공극 신호 | 원문이 쓰는 'CCD' | 근거 |
|---|---|---|---|---|
| 1 MPa · 25 °C | 없음 | **0.25** (첫 박리 +26 mV → 4 번째 박리 ≈200 mV → 5 번째 도금 단락) | "<0.25" (초록) · "exceeded at as little as 0.25" | p2–3 · `Fig. 1b` |
| 1 MPa · 60 °C | **0.25** (분극 ≈4–8 mV · 박리 초반 작은 상승 = 가역 소공극으로 해석) | **0.5** (박리 끝 8→24 · 27 · 33 mV → 4 번째 cycle 덴드라이트) | 초록 "0.25 at 60 °C" · 본문 "**greater than 0.25 but exceeded at 0.5**" | p3 · `Fig. 1c` |
| 1 MPa · 80 °C | **0.5** | **0.75** (첫 박리 ≈6 → 61 mV · 5 번째 248 mV · 전압 요동 = 덴드라이트) | 초록 "0.5 at 80 °C" · 본문 "0.5 is below … 0.75 clearly exceeds" | p3 · `Fig. 1d` |
| 5 MPa · 25 °C | **0.75** | **1.0** (박리 끝 +28 → +54 mV, 5 cycle) · 1.5 에서 심한 분극 + 요동 · 완전 실패는 2.5 | "exceeded at 1 mA cm⁻²" | p5 · `Fig. 5a` |
| 5 MPa · 80 °C | **2.5** | **3.0** (5 cycle 동안 아주 약한 상승) · 3.5 에서 4 번째 박리 끝 0.55 V | "**increased significantly to 2.5**" | p5–6 · `Fig. 5b` |
| 5 MPa · 80 °C · 2 전극 확인 | 2.5 mA cm⁻² · **25 cycle 분극 증가 없음** | — | — | p6 · `Fig. 5c` |
| 0 MPa (100 MPa 형성 후 해제) · 80 °C · 2 전극 | 0.25 (5 cycle) | **0.5** (첫 반주기에 공극) → 100 MPa 재압착 + 5 MPa 운전이면 0.5 안정 | "continuous stack-pressures are required" | p6 · `Fig. 6` |

- ⚠ **원문 'CCD' 는 '처음 실패한 단계' 와 '마지막 안정 단계' 사이의 괄호다.** 초록은 마지막 안정 단계 (60 °C 0.25 · 80 °C 0.5) 를, 본문은 ">0.25" · ">0.5" 를 쓴다. 정확히 말하면 **60 °C: 0.25 < CCD ≤ 0.5 · 80 °C: 0.5 < CCD ≤ 0.75 · 5 MPa/80 °C: 2.5 < CCD ≤ 3.0 (3.0 은 '약한 공극')** mA cm⁻².
- 선행 결과 인용 (p4): 상온에서 "0.2 mA cm⁻² under **3.5** MPa and 1 mA cm⁻² under 7 MPa" (ref 22). ⚠ 우리 kasemchainan2019 digest 는 원문 압력을 **3 MPa** 로 적었다 (§10).

### 3b. 임피던스 (EIS) — 쉬는 셀

| 양 | 값 | 조건 | 근거 |
|---|---|---|---|
| bulk + GB (분리 불가) | 2901 Ω cm · C 8.7 × 10⁻¹¹ F cm⁻¹ | −20 °C · 1 MPa · 2 전극 · 80 °C 사전 압착 **안 함** | `Table 1` |
| SEI | 402 Ω cm² · C 1.2 × 10⁻⁷ F cm⁻² | 같음 | `Table 1` |
| 전하전달 (Li₂S \| Li) | 229 Ω cm² · C 7.0 × 10⁻⁴ F cm⁻² | 같음 | `Table 1` |
| Ea bulk + GB | **0.36 eV** (ln σT – 1000/T) | −20 ~ 80 °C · 10 °C 간격 · 1 MPa | p4 · `Fig. S4b` |
| Ea SEI | **0.45 eV** (ln T/R_SEI – 1000/T) | 같음 | p4 · `Fig. S4c` |
| R_ct – P (25 °C) | 0 MPa figure-read ≈27 (오차막대 ≈13–41) → ≈1 MPa 이상 ≈7–9 Ω cm² 평탄 (26 MPa 까지) | PEEK 셀 · Li ⌀5 mm · ≈25 MPa 12 h 형성 후 | `Fig. 4a` · `Fig. S5` 캡션 |
| R_ct – P (−20 °C) | 1.1 MPa figure-read ≈57 → 5 MPa ≈29 → 6.4–28.2 MPa ≈16–22 Ω cm² (6.4 · 12 MPa 오차막대 매우 큼) · 본문 "no plateau evident until **approximately 12 MPa**" | 같음 | p4 · `Fig. 4b` |
| R_ct – 1/P (−20 °C) | 선형 (Harris 이론 ref 29 의 소성 변형 조건과 일치 주장) · 절편 figure-read ≈18 · 1/P = 0.9 에서 ≈60 Ω cm² | 같음 | p4 · `Fig. S5` |
| R_ct – P (80 °C) | **통계적으로 유의한 변화 없음** (계면 기여가 작아 적합 오차 큼) | 같음 | p4 · `Fig. S6c` |
| bulk+GB · SEI – P (−20 °C) | bulk+GB figure-read ≈4300 → ≈3100 Ω (0.5 → 28 MPa · ≈ −28 %) · SEI ≈2800 → ≈2500 Ω (≈5 MPa 이후 평탄) | 원시 Ω (면적 정규화 안 됨) | `Fig. S7a` |
| bulk+GB · SEI – P (25 °C) | bulk+GB ≈375–395 → ≈340 Ω (26 MPa) · SEI ≈130–165 Ω 요동 · 추세 없음 | 원시 Ω | `Fig. S7b` |
| SEI 성장 (시간) | figure-read ≈11 Ω (≈3 h) → ≈36 Ω (12 h) → 108 h 까지 ≈34–38 Ω (자기 제한) | "elevated temperature" — SI 목록은 80 °C | p2 · `Fig. S1` |

- ✎ 원문 Ea 로 25 → −20 °C 저항 비를 내면: bulk+GB ≈ **×10** · SEI ≈ **×19** (σT · T/R 형식 그대로). `Fig. S7` 의 다른 셀 (PEEK · ≈1 MPa) 원시값 비 −20/25 °C 가 bulk+GB ≈4300/380 ≈ ×11 · SEI ≈2800/135 ≈ ×21 이라 **두 결과가 서로 맞는다** (판독 오차 수 십 %).
- ✎ 홉 수 검산 (규율 형식 · 단 이것은 EIS 겉보기 Ea 라 단일 홉 장벽이 아니다): Γ = ν₀·exp(−Ea/kT), ν₀ 10¹³ s⁻¹ **가정** · Ea 0.36 eV · T 253 K → Γ ≈ 7 × 10⁵ s⁻¹ · 평균 대기 ≈1.5 µs / Ea 0.45 eV · 253 K → Γ ≈ 1 × 10⁴ s⁻¹ · ≈90 µs. 둘 다 −20 °C 에서 "전도는 된다" 는 서술과 모순 없다.

### 3c. XCT (2 전극 · 80 °C · 1 MPa · 25 cycle 또는 실패 후 해체 촬영)

| 셀 | 결과 | 근거 |
|---|---|---|
| 초기 | Li (녹색) – SE (노랑) 접촉 양호 | `Fig. 2d` |
| 0.5 mA cm⁻² · 25 cycle | 분극 거의 변화 없음 (figure-read 박리 ≈ +5–6 · 도금 ≈ −3 mV, cycle 1–25 겹침) · 공극 (청색) 한 곳 = 계면의 **≈3 %** | p4 · `Fig. 2b,e` |
| 0.75 mA cm⁻² · 12 cycle | 분극 증가 (figure-read 박리 시작 cycle 10 ≈45 · cycle 12 ≈95 mV) · 계면 전체에 공극 · **13 번째 도금 단락** · 덴드라이트 균열이 심한 공극 가장자리에서 SE 를 관통 (`Fig. S3`, 안 봄 · 캡션) | p4 · `Fig. 2c,f` |
| 측정 | Zeiss Xradia Versa 510 · 80 kV · 87.5 µA · 2401 투영 / 360° · **1.99 µm/voxel** · nonlocal means 필터 → 대화형 문턱 분할 · Li 회색조를 0 으로 놓고 발산형 색지도 | Methods |

## 4. 재료 & 방법 — 우리가 같은 축을 흉내 낼 때 필요한 조건 전부 ★

### 4a. SE 펠릿
- Li₆PS₅Cl 분말 (AMPCERA) → **1 t** 일축 가압 → ⌀5 mm × ≈1 mm 원판 → **300 °C 30 min 소결** · 모두 Ar 글러브박스 (<1 ppm O₂ · H₂O). 상대 밀도 · σ_RT **미기재**.

### 4b. 셀
- **파우치 셀 (단일 압력 시험)**: Li 박에서 ⌀3 mm × ≈50 µm 원판 → 펠릿에 일축 압착 · 3 전극은 ⌀1 mm Li 기준전극을 WE 와 같은 면 옆에 추가 (`Fig. 1a`) · Cu 집전체 · 진공 밀봉.
- **사전 처리**: 모든 셀을 **80 °C 에서 하룻밤 가압** (계면 접촉 향상) — 예외는 `Fig. 3`/`Table 1` 셀 (바로 1 MPa) · 모든 셀 **≥24 h 휴지** (SEI 안정화).
- **PEEK 셀 (가변 압력 EIS)**: 2 전극 · Li ⌀5 mm · **≈25 MPa 12 h 형성** 후 측정 (`Fig. S5` · `S6` 캡션).
- **`Fig. 6` 셀**: PEEK 셀에서 **100 MPa** 로 Li 압착 (냉간 압축 펠릿) → 해제 → 0 MPa 운전 → 재압착 100 MPa → 5 MPa 운전.
- 압력: 맞춤 로드셀 + 압전 압력 센서 (ref 22 와 같음). ⚠ **정하중 / 정변위 여부 · 압력 기준 면적 미기재.**

### 4c. 전기화학
- Gamry Interface 1010E · 반주기 **1 mAh cm⁻²** 고정 · 항상 WE 도금부터.
- PEIS 5 mV · 1 MHz–1 Hz (가변 압력은 0.4 MHz–0.04 Hz) · 10 pt/decade · ZView 등가회로 (3 RC 직렬 = bulk+GB / SEI / 전하전달 — 커패시턴스 크기로 귀속, ref 41).
- 임계 전류 판정 = **박리 중 분극이 사이클마다 커지는가** (3 전극으로 박리 · 도금 분리).

### 4d. 기타
- PXRD Rigaku MiniFlex 600 · Cu Kα1 · 2θ 15–90° · N₂ 글러브박스.
- 셀 수 · 재현성 · 오차 (조건당 셀 몇 개) **미기재** — 오차막대는 `Fig. 4` 의 적합 오차뿐.

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 1 MPa 온도 의존 (`Fig. 1`) ★
- `Fig. 1b` (25 °C · 0.25 mA cm⁻²): y −50 ~ 200 mV. 박리 곡선 넷이 시작점 figure-read ≈30 · ≈85 · ≈160 · ≈200 mV 로 사이클마다 올라가고 ≈0.3 mAh cm⁻² 이후 ≈20 mV 로 수렴한다 — **박리 *초반* 이 높은** 꼴. 도금 첫머리 (≈0.05 mAh cm⁻²) 에 '덴드라이트' 원 표시. 본문 "+26 mV → almost 200 mV" 와 맞는다.
- `Fig. 1c` (60 °C): 빨강 (0.25) 박리 ≈ +5–9 · 도금 ≈ −5–8 mV 겹침. 파랑 (0.5) 박리 시작 ≈24 · 27 · 33 mV (본문 수치 그대로) · 도금 ≈0.6 mAh cm⁻² 에서 전압이 0 → +15 mV 로 뛰는 '덴드라이트' 표시.
- `Fig. 1d` (80 °C): y −50 ~ 300 mV. 빨강 · 파랑 (0.25 · 0.5) 은 0 근처 평탄선. 노랑 (0.75) 박리 곡선이 ≈60 → ≈135 → ≈180 → ≈230 → ≈248 mV 로 사이클마다 올라가고, 모양이 25 °C 와 달리 **≈0.6–0.8 mAh cm⁻² 까지 높게 유지되다 떨어진다**. 박리 중 톱니 (요동) 두 곳에 원 표시.
- 해석 (저자): 고온 = 크리프 ↑ → Li 공급 ↑ → 공극 임계 전류 ↑. 60 °C 0.25 의 작은 초반 상승은 "가역 소공극" 전이 영역 (p3).
- 저자의 부수 주장: 도금 분극이 박리보다 훨씬 작으므로 **Li 환원에 의한 LPSCl 분해 가속 증거 없음** (p2).

### 5.2 XCT 로 본 공극 (`Fig. 2`) ★
- `Fig. 2a` 도식: **j_creep + j_self-diffusion < j_ion flux → 공극**. 이 논문의 기전 문장 전부가 이 부등식이다.
- `Fig. 2e`: Li/SE 경계 한가운데 청색 점 하나 (본문 ≈3 %). `Fig. 2f`: 경계 전체에 청색 띠가 몇 voxel 두께로 연속 — 공극이 **얇고 넓게** 퍼져 있다.
- 색 막대 0–65,535 (16-bit 회색조 · 임의 단위). 펠릿 내부에도 회색 (저밀도) 반점이 보인다 (모든 패널) — 펠릿 기공일 수 있으나 원문 언급 없음.

### 5.3 쉬는 계면의 전하전달 저항 — 압력 · 온도 (`Fig. 3` · `4` · `S4`–`S7`) ★
- `Fig. 3` (−20 °C · 1 MPa): 축은 **kΩ (원시값)** · 세 반원 = bulk+GB (figure-read ≈1–4.4 kΩ · 정점 6.31 × 10⁵ Hz) / SEI (≈4.4–9.8 kΩ · 3.16 × 10³ Hz) / 전하전달 (≈9.8 kΩ 이후 · 1 Hz 에서 끝). 1 Hz 에서 끝나 **전하전달 반원이 닫히지 않는다** — 229 Ω cm² 는 열린 호의 적합값이다.
- `Fig. S4a`: −20 °C 에서 총 저항 figure-read ≈700 Ω cm² · 0 °C ≈260 · 10 °C ≈150 · 30 °C 이상은 inset 안 수십 Ω cm². `Fig. S4b` 점 11 개가 직선에 잘 붙는다 (0.36 eV) · `S4c` (SEI) 는 점이 직선에서 더 흩어진다 — ✎ 끝점으로 기울기를 어림하면 ≈0.42 eV 로 0.45 보다 약간 작다 (판독 오차 범위일 수 있음).
- `Fig. 4a` (25 °C): 0 MPa 한 점만 크고 (오차막대 넓음) ≈1 MPa 부터 평탄 → 저자: Li 항복 0.73–0.81 MPa (ref 48) 와 일치, 상온 Li 는 저압에서도 소성 변형.
- `Fig. 4b` (−20 °C): 1.1 → 5 MPa 에서 반으로 떨어지고 그 뒤 완만. 저자 "≈12 MPa 까지 평탄 없음". ⚠ 그림으로는 6.4 MPa 이후 점들이 오차막대 안에서 이미 같은 수준이고, `Fig. S5` 는 1/P 에 **선형** (= 진짜 평탄이 없는 꼴) 이라 '12 MPa' 는 경계가 흐린 숫자다 (§10).
- `Fig. S6a` (−20 °C Nyquist): 저주파 절편 figure-read ≈1400 (1.1 MPa) → ≈1120 Ω cm² (28.2 MPa) · 고주파 쪽 (bulk+GB) 도 같이 줄어든다. `S6b` (25 °C) 절편 ≈ 100–108 Ω cm² 범위에서 압력 따라 이동 · `S6c` (80 °C) 전체가 ≈14–20 Ω cm² 안.
- `Fig. S7a`: −20 °C 에서 **SE 자체 (bulk+GB) 저항도 압력에 따라 ≈28 % 떨어진다** (SEI 는 ≈10 %, 5 MPa 이후 평탄). 저자 해석: 이 압력 범위에서 입계 저항 감소 (p4). 25 °C (`S7b`) 는 bulk+GB ≈10 % · SEI 추세 없음.
- 저자의 실용 문장 (p4): "operating a battery based on Li₆PS₅Cl and a Li anode becomes **problematic at low temperatures unless high pressures are used**" — 근거는 쉬는 셀의 R_ct–P 곡선이다 (저온 박리 사이클은 없다).
- 저자 단서 (p4): 실제 셀은 SE 가 얇아 bulk+GB 가 작다 · 중요한 건 **압력이 모자랄 때 박리 중 R_ct 가 자란다는 것**.

### 5.4 5 MPa + 80 °C (`Fig. 5`) ★
- `Fig. 5a` (25 °C · 5 MPa): y −200 ~ 1000 mV. 노랑 (0.75) 평탄 · 초록 (1.0) 박리 figure-read ≈50–75 mV · 회색 (1.5) 박리 시작 ≈270 → ≈300 → ≈460 → ≈690 → **≈970 mV** (본문에 숫자 없음) · 회색 곡선에 날카로운 요동.
- `Fig. 5b` (80 °C · 5 MPa): y −50 ~ 200 mV. 2.0 · 2.5 · 3.0 박리 ≈10–30 mV 평탄 · 갈색 (3.5) 박리가 ≈130 mV 에서 시작해 **축 밖 (200 mV 이상) 으로 나간다** — 본문 "0.55 V by the end of the fourth charge" 는 그림 축이 잘려 확인 불가. 도금 ≈0.15 mAh cm⁻² 에 덴드라이트 원 표시.
- `Fig. 5c` (2 전극 · 2.5 mA cm⁻² · 80 °C · 5 MPa): 박리 ≈ +25 · 도금 ≈ −21 mV · cycle 1–25 겹침.
- 저자 단서 (p6): 고압은 대면적 셀로 키우기 어렵다 (압력 균일 · Li 측방 유동, ref 48).

### 5.5 운전 중 압력이 필요하다 (`Fig. 6`) ★
- 100 MPa 형성 → 0 MPa · 80 °C: 0.25 안정 (자기확산으로 충분하다는 해석) · 0.5 에서 반주기 끝 (figure-read ≈0.92 mAh cm⁻² 부터) 전압이 ≈230 mV 로 치솟는다 ('Interfacial voiding'). 재압착 100 MPa + 5 MPa 운전 → 같은 0.5 에서 ≈ +5 mV 평탄 ('Voiding suppressed').
- 결론 (p6): **형성 압력이 높아도 운전 중 압력이 없으면 공극을 못 막는다** (Jow & Liang 1983, ref 49 와 일치).

## 6. 메커니즘

1. 박리 시 계면에서 Li⁺ 가 빠져나가는 속도 = j/F. 계면으로 Li 원자를 다시 채우는 길 = **자기확산 + 크리프 (소성 유동)** (`Fig. 2a`).
2. 크리프 속도는 응력 (적층압) 과 온도에 강하게 오른다 (멱법칙 크리프 · ref 32) → 고온 · 고압에서 임계 전류 ↑ (`Fig. 1` · `5`).
3. 공급 < 유출이면 공극 → 다음 도금 때 다 안 메워짐 → 누적 → 접촉 면적 ↓ → 국부 전류 ↑ → 덴드라이트 → 단락 (ref 22 의 기전 승계).
4. 쉬는 계면에서도 같은 소성이 '접촉 면적' 을 정한다: 상온 Li 는 항복 ≈0.8 MPa 위면 계면에 붙지만, −20 °C 에서는 변형이 줄어 훨씬 높은 압력이 필요하다 (`Fig. 4b` · `S5` 의 1/P 의존 = 압착 접촉 이론과 일치 주장).
5. 저자가 **측정하지 않은 것**: Li 크리프 · 항복의 온도 의존 자체 (문헌 인용) · 공극 부피의 정량 · 저온 박리.

## 7. 우리 DFT 와의 대조 (`../our_dft_baseline.md`)

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| LPSCl 이온 수송 Ea | bulk + GB **0.36 eV** (EIS · −20–80 °C · 소결 펠릿) | MLIP-MD (UMA) Ea — **계 간 상대차로만** 쓴다 (1저자 인용정책) | 비교 축이 아니다: 실측은 bulk+GB 합 (입계 포함) 의 겉보기 값 · 우리는 결정 슈퍼셀 MSD. 절대 비교 금지 · 문헌값을 우리 db 에 넣지 않는다 |
| Li \| SE 계면 화학 | Li₆PS₅Cl 환원 → Li₂S 위주 SEI (문헌 인용 ref 22 · 33) · Ea_SEI 0.45 eV | SEI 트랙의 Li₂S 결정 NEB 는 **다른 트랙** (이름만 비슷) | 값 섞지 않음. 이 논문은 SEI 조성을 직접 재지 않았다 |
| 산화 · 전자구조 · 탄성 | 없음 | comp1 / modelc 4 축 | 해당 없음 |
| Li 금속 역학 | 문헌 인용만 (항복 0.73–0.81 MPa) | 우리 DFT 는 Li 금속 크리프를 다루지 않는다 | 해당 없음 — DEM/연속체 가지의 입력 문제 |

→ **물성 4 축 비교표에 넣을 값이 없다** (계면 기계 · 전기화학 실험 편). 우리에게 쓰이는 곳은 우주 트랙 H4 · K3 보정 표적이다 (§우주 임무 관점).

## 8. DFT/계산 방법

- 없음. 등가회로 적합 (ZView) 과 XCT 분할 (Avizo Fire) 이 계산의 전부다.

## Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a | 3 전극 셀 도식 (WE · CE 양면 · ⌀1 mm RE 는 WE 옆 · 1 MPa) | 박리 · 도금 분리 측정 설계의 표준 그림 — DOE D 대칭셀 설계 참고 |
| 1b | 25 °C · 1 MPa · 0.25: 박리 초반 분극 ≈30 → ≈200 mV (figure-read) · 5 번째 도금 단락 | 저압 (≤2 MPa 목표) Li 음극의 상온 경고 사례 |
| 1c | 60 °C · 1 MPa: 0.25 평탄 (≈5–9 mV) · 0.5 박리 24 · 27 · 33 mV · 도금 중 덴드라이트 | 60 °C 에서 CCD 괄호 (0.25, 0.5] — H3 고온 수송 쪽 근거 |
| 1d | 80 °C · 1 MPa: 0.25 · 0.5 평탄 · 0.75 박리 ≈60 → 248 mV · 박리 중 요동 | CCD 괄호 (0.5, 0.75] |
| 2a | j_creep + j_self-diffusion < j_ion flux → 공극 도식 | K3 연속체 · DEM 모형의 판정식 그대로 |
| 2b,c | 80 °C · 1 MPa 2 전극 0.5 (25 cycle 평탄) · 0.75 (cycle 12 ≈95 mV · 13 번째 단락) | XCT 와 짝지은 전압 곡선 |
| 2d–f | XCT 단면: 초기 / 0.5 후 공극 ≈3 % / 0.75 후 계면 전체 얇은 공극 띠 (1.99 µm voxel) | 공극 형상 (얇고 넓음) — K3 접촉손실 모형 형상 가정 근거 · 해체 후 촬영이라 하중 해제 영향 미상 |
| 3 | −20 °C · 1 MPa Nyquist (kΩ 원시) + 3RC 회로 · 전하전달 호가 1 Hz 에서 열린 채 끝 | 저온 EIS 귀속의 예 — R_ct 는 열린 호 적합값 |
| Table 1 | −20 °C 정규화 R · C: bulk+GB 2901 Ω cm · SEI 402 · 전하전달 229 Ω cm² | 커패시턴스로 RC 귀속하는 기준값 |
| 4a | 25 °C R_ct–P: ≈1 MPa 부터 평탄 ≈7–9 Ω cm² (figure-read) | 상온 접촉 압력 문턱 ≈ Li 항복 — H4 기준 |
| 4b | −20 °C R_ct–P: ≈57 (1.1 MPa) → ≈16–22 Ω cm² (≥6.4 MPa) · 본문 '≈12 MPa 까지 평탄 없음' | **저온 접촉에 필요한 압력** — 시나리오 C 에서 가장 직접적인 그림 · K3 보정 표적 |
| 5a | 25 °C · 5 MPa: 0.75 안정 · 1.0 공극 · 1.5 박리 시작 최대 ≈970 mV | 압력만 올린 효과 (1 → 5 MPa 에서 상온 CCD 괄호 ↑) |
| 5b | 80 °C · 5 MPa: 2.5 안정 · 3.0 약한 상승 · 3.5 축 밖 (200 mV 이상) | 온도 × 압력 조합 효과 |
| 5c | 2 전극 2.5 mA cm⁻² · 80 °C · 5 MPa · 25 cycle 겹침 (≈ ±21–25 mV) | 장기 확인 (25 cycle 만) |
| 6 | 100 MPa 형성 후 0 MPa · 80 °C: 0.5 에서 반주기 끝 ≈230 mV 공극 → 재압착 + 5 MPa 로 억제 | **운전 중 압력 상실 = 공극** — H4 (정변위 vs 정하중 · 압력 이완) 의 직접 근거 |
| S1 | SEI 저항–시간: ≈11 Ω (≈3 h) → ≈36 Ω (12 h) → 108 h 까지 평탄 (80 °C · figure-read) | 휴지 24 h 규칙의 근거 · 원시 Ω |
| S2 | 비분할 XCT 원본 (안 봄) | — |
| S3 | 0.75 · 80 °C 실패 셀 덴드라이트 균열 XCT (안 봄 · 캡션만) | — |
| S4 | −20 ~ 80 °C Nyquist + Arrhenius: Ea bulk+GB 0.36 · SEI 0.45 eV | 저온 저항 증가 배율 환산 (✎ ×10 · ×19 @ −20 vs 25 °C) |
| S5 | −20 °C R_ct vs 1/P 선형 · 절편 ≈18 Ω cm² (figure-read) | K3 보정용 함수형 (R ∝ 1/P) |
| S6 | 압력별 Nyquist −20 / 25 / 80 °C (≈25 MPa 형성 후) | 원시 곡선 — 저압 점이 '하중 내림' 인지 '올림' 인지 미기재 |
| S7 | bulk+GB · SEI 저항–P: −20 °C 에서 bulk+GB ≈ −28 % (0.5 → 28 MPa) | **SE 자체도 저온에서 압력 민감** — DEM 입자 접촉 (입계) 모형과 이어짐 |
| S8 | 5 MPa 전체 전압 곡선 (안 봄) | — |
| S9 | PXRD — 입방정 + Li₂S 불순물 (안 봄 · 캡션만) | — |

## 10. 비판 — 이 논문의 약한 곳

1. **저온 박리를 안 쟀다.** 제목은 'Temperature Dependence' 지만 박리 사이클은 25 · 60 · 80 °C 뿐이다. 저온 (−20 °C) 은 쉬는 셀 R_ct–P 하나이고, "저온에서는 고압이 필요하다" 는 결론은 그 정적 곡선과 크리프 일반론에서 나온 **외삽**이다.
2. **CCD 표기 혼용.** 초록은 마지막 안정 단계 (60 °C 0.25 · 80 °C 0.5) 를, 본문은 ">0.25" · ">0.5" 를 쓴다. 0.25 mA cm⁻² 단위 계단이라 괄호 폭이 값만큼 크다 (60 °C 는 0.25–0.5 = 2 배 폭).
3. **조건당 셀 수 · 재현성 미기재.** 오차막대는 `Fig. 4` 의 적합 오차뿐이다.
4. **'≈12 MPa' 는 흐린 숫자.** `Fig. 4b` 에서 6.4 MPa 이후 점들이 오차막대 안에서 겹치고 (6.4 · 12 MPa 막대는 ≈0–39 Ω cm² 폭), `Fig. S5` 의 1/P 선형은 오히려 '뚜렷한 평탄이 없다' 쪽이다.
5. **형성 이력 효과를 다루지 않는다.** `Table 1` 셀 (80 °C 사전 압착 없이 바로 1 MPa) 의 −20 °C R_ct 229 Ω cm² 와 `Fig. 4b` 셀 (≈25 MPa 12 h 형성) 의 1.1 MPa 값 figure-read ≈57 Ω cm² 가 ≈4 배 다르다 — 셀 형식 (파우치 ⌀3 mm vs PEEK ⌀5 mm) 도 다르지만, 저온 접촉이 **압력 이력**에 크게 걸린다는 신호일 수 있는데 논의가 없다. 가변 압력 측정이 올림인지 내림인지도 미기재.
6. **XCT 는 해체 후 촬영.** 하중을 푼 뒤의 공극이라 운전 중 형상과 같다는 보장이 없다 (원문 언급 없음).
7. **정규화 규약 미기재.** `Table 1` 의 Ω cm² 가 계면 하나당인지 (대칭셀 2 계면 나눔) 적혀 있지 않다. `Fig. 3` · `S7` 은 원시 Ω.
8. **압력 경계 조건 미기재.** 정하중인지 정변위인지, 압력 기준 면적 (Li ⌀3 mm vs SE ⌀5 mm) 이 무엇인지 없다 — 같은 'MPa' 가 면적 비 ≈2.8 배만큼 다를 수 있다.
9. **선행 인용 압력 불일치.** p4 는 ref 22 를 "0.2 mA cm⁻² under **3.5** MPa" 로 인용하지만, 우리 kasemchainan2019 digest 는 원문 Methods 가 **3 MPa** 라고 적었다 (그 digest 를 믿는 한 이 논문의 인용이 틀렸다 — 원문 재확인은 이번에 안 했다).
10. **SEI 귀속은 문헌 기반.** Li₂S 위주라는 서술은 인용 (ref 22 · 33) 이고 이 논문은 XPS 등을 하지 않았다. 'SEI' 와 '전하전달' 은 커패시턴스 크기로만 나눴다.

## 11. 우리 원장 매핑

- `db/properties/` 에 옮길 값 없음 (실험 문헌값 · 우리 계산 아님).
- 우주배터리 트랙: V10 원문 대조 (아래) → 메인 세션이 읽기 목록 `our_check` 에 옮길 몫. 이 digest 는 목록 · 기획 원문을 고치지 않았다.

## 12. 적용 인사이트

- ① **우주 트랙 H4 (적층압 경계) 의 가장 강한 문헌 근거 중 하나** — `Fig. 6` (운전 중 압력 0 → 공극) · `Fig. 4b` (−20 °C 접촉에 수 MPa 이상) 는 '저온 노출 동안 지그 압력이 떨어지면 Li 음극 접촉이 무너진다' 는 시나리오 C 위험을 직접 받친다. 단 Li 금속 음극 한정이다 (기획의 기준 음극 후보 Ag–C · Si · 흑연과 다르다).
- ② **K3 (DEM/FEM) 보정 표적**: R_ct ∝ 1/P (−20 °C, `Fig. S5`) · 25 °C 평탄 문턱 ≈1 MPa (`Fig. 4a`) · CCD 괄호 표 (§3a) 는 Li 크리프 접촉 모형의 holdout 으로 쓸 수 있다 — 단 압력 기준 면적 · 경계 조건이 미기재라 보정 전 가정을 명시해야 한다.
- ③ **저온 저항 배율**: 원문 Ea 로 −20 vs 25 °C bulk+GB ≈×10 · SEI ≈×19 (✎) — 두 셀의 원시값 비와 맞는다. 저온 재가동 (시나리오 C 복귀) 시 첫 방전에서 어디가 병목인지 어림하는 데 쓸 수 있다 (실측 셀 구성이 다르면 다시 재야 한다).

## 우주 임무 관점

### (a) 시나리오 · 가설 · 게이트

- **시나리오 C (장기 정지 · Safe-Mode · 열제어 상실, −20 ~ −80 °C 하강 가능)** — 목록 값 그대로. 연결은 **간접**이다: 원문은 −20 °C 를 **쉬는 셀**로만 쟀고 (R_ct–P), 저온 노출 · 방치 후 회복 실험은 없다. 시나리오 C 에 주는 정보는 "−20 °C 에서 Li | LPSCl 계면 접촉 유지에 필요한 압력이 상온보다 훨씬 높다 (≈수–12 MPa)" 한 줄이다.
- **가설**:
  - **H1 (저온 방치 후 회복)** — **원문에 없음.** 저온 방치 · 상온 복귀 실험이 없다. 회복과 비슷한 것은 `Fig. 6` 의 '재압착 100 MPa 로 공극 제거 → 5 MPa 운전 정상' 하나이고 이건 80 °C 에서 기계적 재형성이다. (이견: 목록 값 H1 은 그대로 두되, 이 논문은 H1 근거로 약하다.)
  - **H4 (적층압 경계 · 접촉 손실 지배)** — **강한 관련.** `Fig. 6` (운전 중 압력 상실 = 공극) · `Fig. 1` vs `Fig. 5` (1 → 5 MPa 에서 CCD ↑) · `Fig. 4` (저온일수록 접촉 압력 문턱 ↑). 기획의 '저압 (≤2 MPa) 후보' 에 대해서는 **경고** 쪽이다 — Li 금속 음극이면 1 MPa · 25 °C 에서 0.25 mA cm⁻² 도 못 버텼다.
  - (이견 · 참고) **H3 (40–60 °C 수송 향상 vs 화학열화)** — 60 · 80 °C 에서 CCD · R_ct 가 좋아지는 '수송 이득' 쪽 근거가 있다 (화학열화 대조는 없음). 목록에 H3 추가를 메인 세션에 제안한다.
- **계산 게이트**: **K3** 가 직접 대상 (Li 크리프 접촉 · 공극 판정식 `Fig. 2a` · R ∝ 1/P). K0 · K1–K2 는 간접 (아래 (d)).

### (b) 기획 주장 등록부 (`05_CLAIM_REGISTER.csv`) 해당 행

- **V10** (topic: 저온 Li/LPSCl 계면 voiding) — existing_claim: *"1 MPa 에서 임계전류 25 °C <0.25, 60 °C 0.25, 80 °C 0.5 mA/cm²; 5 MPa & 80 °C 에서 2.5 mA/cm²"*. actual_test_conditions: *"Li | Li6PS5Cl | Li 대칭셀, 1 MPa 및 5 MPa, 25/60/80 °C (저온 −20 °C 는 별도 조건)"*. what_source_supports: 위 네 숫자 확인. validity: *"저온/저압에서 Li 크리프 저하로 보이드가 가속된다는 물리 해석 타당"*. contradictory: *"유료 본문 미열람으로 −20 °C 정확한 압력 수치 및 full cell 외삽 한계"*. revision: *"핵심 대칭셀 벤치마크로 PARTIALLY VERIFIED; 모든 음극 (흑연/Si) 에 동일 수치 외삽 금지"*. 등록부 상태 PARTIALLY VERIFIED (초록 · ACS 요약만 봤다고 적혀 있다 — 이번에 본문 · SI 로 대조했다).
- 목록 밖이지만 이 논문 문장과 닿는 행: **V13** (Ag-C 무음극 저온) — 원문 p2 에 "anodeless … may show somewhat different behavior" 한 줄뿐.

### (c) 원문 대조 판정 (로컬 PDF · 직접 본 것만)

| V | 기획 주장 (부분) | 판정 | 근거 |
|---|---|---|---|
| **V10** | 1 MPa · 25 °C CCD <0.25 mA cm⁻² | **지지** | p1 초록 · p2–3 ("0.25 mA cm⁻² already exceeds") · `Fig. 1b` |
| V10 | 1 MPa · 60 °C 0.25 | **부분 지지** — 초록 문구와 같다. 본문 정의는 "**greater than 0.25 but exceeded at 0.5**" — 0.25 는 마지막 안정 단계 (CCD 하한) 이지 측정된 문턱이 아니다 · 0.25 에서도 가역 소공극 신호 | p1 · p3 · `Fig. 1c` |
| V10 | 1 MPa · 80 °C 0.5 | **부분 지지** — 같은 꼴: 0.5 안정 · 0.75 실패 → 0.5 < CCD ≤ 0.75 | p1 · p3 · `Fig. 1d` · `Fig. 2b,c` |
| V10 | 5 MPa · 80 °C 2.5 | **지지** — 3 전극 2.5 안정 (3.0 약한 상승 · 3.5 심함) + 2 전극 25 cycle 확인 | p5–6 · `Fig. 5b,c` |
| V10 | 시험 조건 'Li \| LPSCl \| Li 대칭셀' | **부분 지지** — CCD 판정은 **3 전극** (WE 옆 Li 기준전극) 셀 · 대칭 2 전극은 XCT · 25 cycle 확인 · `Fig. 6` 용. 반주기 1 mAh cm⁻² · Li ⌀3 mm × 50 µm · SE ≈1 mm · 모든 셀 80 °C 하룻밤 사전 압착 | p2 · Methods p6 |
| V10 | '−20 °C 는 별도 조건' · '−20 °C 정확한 압력 수치 미확인' | **지지 + 보충** — −20 °C 는 쉬는 셀 EIS 만이고, 압력 수치는 본문 "**approximately 12 MPa**" (그림상 경계는 흐림: 6.4 MPa 이후 오차막대 겹침 · 1/P 선형) | p2 · p4 · `Fig. 4b` · `Fig. S5` |
| V10 | validity: '저온/저압에서 Li 크리프 저하로 보이드가 **가속**' | **부분 지지** — 저압 쪽 (1 vs 5 MPa · 0 MPa `Fig. 6`) 과 고온 쪽 (25 → 80 °C) 은 측정으로 지지. **25 °C 아래 공극 (박리) 은 원문에 없음** — 저온 '가속' 은 정적 R_ct–P 와 크리프 문헌에서 나온 저자 외삽이다 | p4 · p6 · `Fig. 1` · `4` · `5` · `6` |
| V10 | revision: '모든 음극에 동일 수치 외삽 금지' | **지지** (원문도 무음극은 다를 수 있다고 적었다) | p2 |
| **V10 종합** | | **부분 지지** — 네 숫자는 원문에 있다 (단 60 · 80 °C 는 CCD 하한 · 괄호 (0.25, 0.5] · (0.5, 0.75]). **'저온 voiding' 은 원문이 재지 않았다** — 기획 topic 의 '저온' 은 −20 °C 정적 EIS 와 저자 외삽에 기댄다 | 위 |
| (V13) | Ag-C 무음극 저온 거동 | **원문에 없음** — p2 일반 서술 한 줄 ("anodeless … may show somewhat different behavior … higher critical currents at higher temperatures are again to be expected") | p2 |

⚠ 기획의 상태 (PARTIALLY VERIFIED 등) 는 기획이 매긴 것이다. 위 판정은 메인 세션이 읽기 목록 `our_check` 로 옮긴다 (이 digest 는 목록을 고치지 않는다). 기획 수치 (방열판 면적 · 팩 질량 · 보온 교차점 66 h / 264 h 등) 는 이 논문과 무관하고 여기 옮기지 않았다.

### (d) 온도 구분 · 우리 계산과의 연결

- **셀 온도**: −20 (쉬는 셀 EIS) · 25 · 60 · 80 °C (사이클) · −20 ~ 80 °C 10 °C 간격 (Arrhenius EIS). 모두 온도 챔버 안 셀 온도다. **외부 환경 온도는 원문에 없다** — 시나리오 C 의 −20 ~ −80 °C 는 기획이 정한 셀 하강 범위이고, 원문은 그 위쪽 끝 (−20 °C) 만 닿는다.
- **K0 (DFT)**: 원문은 전하전달을 Li₂S \| Li 계면으로 본다 — 계면 결합 · 점착 계산이 연결될 자리지만 이 논문엔 대조할 원자 단위 값이 없다.
- **K1–K2 (MLIP)**: Li 금속 자기확산 · 크리프의 온도 의존은 원리상 MLIP-MD 대상이지만 우리 검증 범위 (LPSCl 계열) 밖이다 — 새 카드 없이 이 논문 값과 잇지 않는다.
- **K3 (DEM/FEM)**: 가장 직접적이다 — 판정식 j_creep + j_diff < j_ion (`Fig. 2a`) · R_ct ∝ 1/P (`Fig. S5`) · CCD 괄호 표 (§3a) · −20 °C 에서 SE bulk+GB 의 압력 민감도 (`Fig. S7a`, ≈ −28 %) 가 보정 · holdout 후보. 단 압력 경계 (정하중/정변위) · 기준 면적이 미기재라 그 가정을 먼저 박아야 한다.

## 13. 인용 가능 문장 (영문 초안)

- "At a stack pressure of 1 MPa, the stripping current that Li/Li₆PS₅Cl cells sustain without voiding rises from below 0.25 mA cm⁻² at 25 °C to 0.5 mA cm⁻² at 80 °C, and to 2.5 mA cm⁻² at 80 °C under 5 MPa (*ACS Appl. Mater. Interfaces*, 13, 22708 (2021))."
- "At −20 °C, the interfacial charge-transfer resistance of Li/Li₆PS₅Cl continues to fall with stack pressure up to roughly 12 MPa, whereas at 25 °C it levels off near 1 MPa (same source)."
- "Interface formation at high pressure alone does not prevent voiding; a continuous stack pressure is required during discharge (same source)."
- ⚠ 쓰지 말 것: "Spencer Jolly et al. measured voiding at low temperature" — 저온 박리는 측정하지 않았다.

## 14. 주의 / 한계 (인용 규율)

- 문헌값은 소환값 — 우리 db 의 절대값과 섞지 않는다. Ea 0.36 eV 는 소결 펠릿 bulk+GB 겉보기 값이라 우리 MLIP Ea 와 같은 축이 아니다.
- CCD 를 인용할 때 괄호 (안정 / 실패 단계) 와 3 전극 판정 기준을 같이 쓴다.
- Li 금속 음극 전용 결과 — 흑연 · Si · Ag–C 음극에 수치를 옮기지 않는다.
- '−20 °C · 12 MPa' 는 쉬는 셀 R_ct 의 평탄 시작점이지 '저온 운전 가능 압력' 이 아니다.

## 15. 기법 용어 미니사전

- **3 전극 셀**: WE · CE 외에 별도 Li 기준전극 (RE) 을 둬서 WE 한쪽의 박리 · 도금 분극만 따로 본다. 대칭 2 전극은 두 계면이 섞인다.
- **박리 (stripping) / 도금 (plating)**: Li 음극 방전 시 Li 가 계면에서 빠져나감 / 충전 시 쌓임.
- **CCD (critical current density, 여기선 박리 쪽)**: 박리 중 분극이 사이클마다 커지기 시작하는 전류. 계단 시험이면 '마지막 안정' 과 '첫 실패' 사이 괄호로만 정해진다.
- **크리프 (creep)**: 항복 응력 아래에서도 시간에 따라 일어나는 소성 유동. Li 는 상온이 녹는점의 ≈0.66 이라 크리프가 크고, 온도 · 응력에 강하게 의존한다 (멱법칙).
- **PEIS / Nyquist / 등가회로**: 작은 교류 전압 (5 mV) 으로 주파수별 임피던스를 재고, 반원 (RC) 들로 나눠 bulk · SEI · 전하전달 저항을 뽑는다. 귀속은 커패시턴스 크기 (pF → bulk · nF–µF → 계면층 · 그 이상 → 전극 계면) 로 한다.
- **XCT (X-ray computed tomography)**: 투영 2401 장으로 3D 재구성 · 회색조 (X-선 감쇠) 문턱으로 Li · 공극 · SE 를 분할. Li 와 공극은 대비가 낮아 색지도로 강조했다.
- **R ∝ 1/P**: 소성 변형하는 금속을 거친 면에 누르면 실제 접촉 면적이 하중에 비례 → 접촉 (수축) 저항이 1/P 로 준다 (Harris 그룹 이론 ref 29).
