<!-- digest 2026-11-29 · litdb-curator · 우주배터리 트랙 원문 대조 편 (읽기 목록 key = slug).
     크로핑 42 장 (그림 41 = 본문 6 + SI 35 · 표 1) 중 그림 8 장을 Read 로 직접 봤다: Fig. 1 · 3 · 4 · 5 · 6 · S11 · S30 · S31.
     안 본 것: Fig. 2 (구조 · 나노압입 — 수치는 본문 텍스트로) · S1–S10 · S12–S29 · S32–S35 (캡션 + 본문 서술만) · Table S1 (PDF 텍스트로 읽음).
     inbox 에 xlsx · zip · 영상 부속 없음 (본문 PDF + SI PDF 둘뿐). -->

# Self-Pressure Silicon−Carbon Anodes for Low-External-Pressure Solid-State Li-Ion Batteries — Qin et al. (*ACS Nano* **2025**, 19, 17760)

> slug `qin2025_self_pressure_sic_anode` · DOI `10.1021/acsnano.5c03017` · type `exp (계산은 단순 FEM 1 건 · 원자단위 계산 0)` · PDF `litdb/inbox/7a. Self-pressure silicon–carbon anodes for low-external-pressure solid-state Li-ion batteries.pdf` (본문 14 pp) + `7a. Sup) …pdf` (SI 21 pp · Fig. S1–S35 · Table S1) · digested `2026-11-29` · status ✅ · 태그 **[외부]** **[우주]**
<!-- space: scenario=A,B · hyp=H4,H5 · claim=V26 -->

> elements: Si, C, Li, P, S, Cl
> methods: —  (목록 기법 해당 없음 — FEM (확산–역학 단방향 결합) · in situ EIS + DRT · GITT · 온도별 CV/EIS Arrhenius · SEM 나노압입 · FIB-SEM · N₂ 흡착 · TGA · TGC (적정 가스크로마토그래피). DFT · MD · XPS 없음 · Raman 은 Methods 에 장비만 있고 결과 그림 없음)

> **저자**: Xin Qin, Lu Zhao, **Junwei Han\***, Jing Xiao, Yafei Wang, Changzhi Ji, Ting Liu, Mingxue Zuo, Junshu Sun, Debin Kong, Mingbo Wu, Wei Lv, Quan-Hong Yang, **Linjie Zhi\*** (China University of Petroleum (East China) · Tianjin Univ. · Tsinghua Shenzhen · Zettawatt Energy) · 접수 2025-02-19 · 수정 04-15 · 수락 04-16 · 게재 04-30
>
> **이웃 카드 (링크만)**: [`jun2026_ppma_econductive_binder_si_lowpressure_assb`](jun2026_ppma_econductive_binder_si_lowpressure_assb.md) (다른 접근의 저압 Si 음극 · 황화물 ASSB) · [`spencerjolly2021_li_anode_voiding_temperature`](spencerjolly2021_li_anode_voiding_temperature.md) (같은 우주 트랙 H4 · Li 금속 음극의 압력 · 온도 의존)

---

## 0. 이 digest 를 읽는 법

- 이 논문은 **우주배터리 트랙 V26 의 원문**이다. 기획은 이 논문 (과 다른 두 편) 을 "저압 / 0 MPa Si-C 가 25k–40k LEO 사이클 + >230 Wh/kg 최적 음극" 근거로 썼다. **원문에서 0 MPa 는 황화물이 아니라 PC 가소제가 든 PVDF/PVDF-HFP/LLZO 복합 고분자 전해질 셀에서만** 나왔고, 황화물 (LPSCl) 은 700 cycle 반쪽셀 · 100 cycle 전셀이 **100 MPa**, 저압은 10 MPa 200 cycle · 4 MPa 60 cycle · **2 MPa 8 cycle** 이다. 이 구분이 이 digest 의 핵심이다 (§우주 임무 관점).
- 쪽 표기 `p<저널 쪽>` (본문 17760–17773) · SI 는 `SI p<n>`. `figure-read ≈` = 그림에서만 읽은 값 · `✎` = 원문 값으로 내가 한 산수.
- 사이클 온도는 본문에 명시가 없고 `Table S1` 에 "Room temperature" 로만 적혀 있다. 온도를 바꾼 측정은 −10 ~ 40 °C 의 EIS · CV (Arrhenius) 뿐이다.

## 1. 한 줄 요약

마이크론 Si (1–5 µm) 와 PEO-LiTFSI 코팅 CNT (PL@CNT) 를 rGO 하이드로겔에 가둔 뒤 **모세관 건조로 겔을 수축시켜** (동결건조 대비 부피 1/7.6) CNT 를 Si 표면에 눌러 붙인 "자체 압력 (self-pressure, 선응력)" 음극 SP-MSi/C 를 만들었고, 이 음극이 **외압 0 MPa 복합 고분자 전해질 전셀 (NCM811) 에서 700 cycle 79.2 %**, **LPSCl 반쪽셀에서 10 MPa 200 cycle · 4 MPa 60 cycle · 2 MPa 8 cycle** 을 냈다고 보고한다. 대조 MSi/C (PL 없음) 보다 팽윤 (31 vs 56 %) · 계면저항 증가 · 분극이 작다. 단 **자체 압력의 크기는 한 번도 재지 않았고**, 전기화학 대조군은 '수축 없음' (FD-MSi/C) 이 아니라 'PL 없음' (MSi/C) 이라 압력 효과와 PEO-LiTFSI 이온전도 효과가 분리되지 않는다 (§10).

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 동기 | MSi 음극은 3579 mAh g⁻¹ (Li₃.₇₅Si) · ~0.4 V 지만 ~300 % 부피변화로 고체–고체 접촉이 깨진다 → 보통 ≥50 MPa 외압이 필요하고 이는 상용화에 비현실적 (p17760 · `Fig. 1a`). 저압에서는 분쇄 · 접촉 상실 · 분극 증가 (`Fig. 1b`). |
| 아이디어 | 외압 대신 **재료 안에 압력 보상을 심는다**: 수축하는 그래핀 망이 탄성 CNT 를 Si 쪽으로 눌러, Si 가 부풀면 CNT 가 받아주고 줄면 따라가는 '동적 접촉' (p17761 · `Fig. 1c`). |
| 질문 | ① 수축이 CNT 를 정말 압축하나 (구조 · 기계) ② 전극 팽윤 · 균열이 줄어드나 ③ 계면 수송 (EIS · DRT · GITT · Ea) 이 좋아지나 ④ 외압 0 MPa (고분자 전해질) 에서 전셀이 오래 가나 ⑤ 황화물 LPSCl 에서 외압을 100 → 10 → 4 → 2 MPa 로 내려도 버티나 |
| 조성 | 음극: MSi : GO = 8 : 2 (질량) · CNT = GO 대비 10/20/30 wt % (채택 20 %) · PL 함량 ≈8.5 wt % · Si 함량 SP-MSi/C 60.72 % / MSi/C 65.2 % (`Fig. S2`, 캡션) · 전해질: PVDF/PVDF-HFP/LiTFSI/LLZO (+ PC 1 mL) 또는 Li₆PS₅Cl · 양극 NCM811 · LFP |
| 연구유형 | 실험 중심 + 단순 연속체 FEM (단일 입자) |

## 3. 핵심 수치 총정리 ★

### 3a. 구조 · 기계

| 양 | 값 | 근거 |
|---|---|---|
| 동결건조 (FD) / 모세관 수축 (SP) 부피비 | **7.6** | p17762 · `Fig. 2a` |
| 나노압입 영률 SP-C vs FD-C (Si 없음) | **2.94 vs 0.40 GPa** · FD-C 는 5000 µN 에서 파단 | p17762 · `Fig. S6` |
| CNT 0/10/20/30 wt % 영률 (SP-C) | 본문 "average 6.8 to 4.5 and 2.9 to 1.4 GPa" — 문장이 꼬여 있으나 0→30 % 에서 6.8 → 4.5 → 2.9 → 1.4 GPa 로 읽힌다 (⚠ 해석) | p17763 · `Fig. 2h` (안 봄) |
| 탄성 회복률 | 56.1 → 63.4 % (CNT 증가) | p17764 · `Fig. 2i` (안 봄) |
| PL 함량 | ≈8.5 wt % (TGA) · 120 °C 이하 질량 감소 거의 없음 | p17761 · `Fig. S2` |
| 전극 두께 (고분자 반쪽셀 · 10 cycle) | SP 24.6 → 32.2 µm (**31 %**) · MSi/C 21.4 → 33.4 µm (**56 %**) | p17765 · `Fig. 3f,g` (봤음) |
| FEM 최대 von Mises 응력 | SP **1 GPa** · MSi/C **6 GPa** | p17765 · `Fig. 3i` (봤음 · 색막대 0–6 GPa) |

### 3b. 계면 수송 (고분자 전해질 반쪽셀 · 0 MPa)

| 양 | SP-MSi/C | MSi/C | 근거 |
|---|---|---|---|
| R_b (신품 → 1 cycle) | 19 → 21 Ω | 25 → 35 Ω | p17765 · `Fig. 4c` |
| R_ct (신품 → 1 cycle) | 56 → 70 Ω | 74 → 187 Ω | p17765–6 · `Fig. 4d` |
| Ea,SEI (EIS, −10 ~ 40 °C, 20 cycle 후) | **30.3 kJ mol⁻¹** (≈0.314 eV ✎) | 33.6 kJ mol⁻¹ (≈0.348 eV ✎) | p17766 · `Fig. S11` (봤음) |
| Ea (CV 탈리튬 피크 ~0.54 V, −10 ~ 40 °C) | **49.9 kJ mol⁻¹** (≈0.517 eV ✎) | 51.7 kJ mol⁻¹ (≈0.536 eV ✎) | p17766–7 · `Fig. 4k` (봤음) |
| D_Li (GITT, 리튬화 0.15 V) | 10⁻¹²·⁸ cm² s⁻¹ | 10⁻¹⁴·¹ | p17766 · `Fig. 4g,h` |
| D_Li (탈리튬 0.4 V) | 10⁻¹¹·⁹ | 10⁻¹³·² | 같음 |
| 복합 고분자 SSE 이온전도도 | 3.07 × 10⁻⁴ S cm⁻¹ | — | p17767 · `Fig. S14` |

- 홉 수 검산 (참고 · 이 Ea 는 단일 홉 장벽이 아니라 계면저항 · 피크전류의 겉보기 Arrhenius 기울기다): Ea 0.314 eV · 298 K · ν₀ 10¹³ s⁻¹ **가정** → Γ ≈ 5 × 10⁷ s⁻¹ · 평균 대기 ≈ 20 ns ✎ — "빠르다" 서술과 차수 모순 없음. 두 계의 차이 (≈0.03 eV) 는 오차막대 없이 6 점 적합이라 유의성 미확인 (§10).

### 3c. 사이클 성능

| 셀 | 외압 | 결과 | 근거 |
|---|---|---|---|
| SP-MSi/C \| PVDF/LLZO \| NCM811 전셀 · 0.5 C (1 C = 200 mA g⁻¹) · Si ≈0.8 mg cm⁻² · N/P ≈1.5 | **0 MPa** | 146 mAh g⁻¹ (Table S1: 145.8) → **700 cycle 79.2 %** · 유지율 400/500/600/700 cycle = 97.5/91.2/86.2/79.2 % · MSi/C 는 700 cycle 후 42 mAh g⁻¹ · 500 cycle 53.3 % | p17767–8 · `Fig. 5a–d` (봤음) |
| 같음 · 고면적 | 0 MPa | 반쪽셀 ≥3.5 mAh cm⁻² → 85 cycle 후 2.3 (MSi/C 0.49) · 전셀 2.3 mAh cm⁻² 200 cycle | p17767–8 · `Fig. S15` · `S18` |
| 율속 (NCM811) | 0 MPa | SP 188 (0.5 C) / 88 (5 C) mAh g⁻¹ · MSi/C 167 / 70 (2 C) / 13 (5 C) · 0.5 C 분극 0.34 vs 0.64 V | p17768 · `Fig. 5e,f` (봤음) |
| 율속 (LFP) | 0 MPa | 5 C: 57 vs 37 mAh g⁻¹ | p17768 · `Fig. S20` |
| 파우치 30 × 30 mm² · NCM811 ≈75 mg · N/P 1.2 · Li 포일 사전리튬화 · 0.1 C | 명시 없음 | 12.8 mAh (169 mAh g⁻¹ NCM 기준) · 40 cycle (그림 범위) · **818 Wh L⁻¹** (MSi/C 786) — 부피 = 전극 + 전해질 + 집전체만 | p17768 · p17770 · `Fig. 5g,h` (봤음) |
| LiIn \| LPSCl \| SP-MSi/C 복합분말 (LPSCl + VGCF 혼합) 반쪽셀 · 0.5 mA cm⁻² | **100 MPa** | 첫 cycle (0.1 mA cm⁻²) 3423 / 3008 mAh g⁻¹ · ICE 87.8 % · **700 cycle 후 864 mAh g⁻¹** · MSi/C 는 300 cycle 에서 끝 (figure-read ≈550) | p17768 · `Fig. 6a` (봤음) |
| 같음 · 고면적 | 100 MPa | SP 80 cycle 71 % · MSi/C 4.3 mAh cm⁻² 출발 80 cycle 30 % | p17768 · `Fig. S23` |
| LiIn \| LPSCl \| SP-MSi/C **습식 코팅 (SE 없는) 전극** 반쪽셀 · 0.2 mA cm⁻² (그림 표기) | **10 MPa** | 첫 1647 → 100 cycle 1032 mAh g⁻¹ → 200 cycle figure-read ≈700 · MSi/C 는 20 cycle 후 급락 → 50 cycle 291 · 분극 105 cycle 에서 figure-read ≈0.58 vs 0.84 V | p17768 · `Fig. 6b,c` (봤음) |
| 같음 · 3.3 mAh cm⁻² | 10 MPa | 35 cycle 안정 | p17768 · `Fig. S27` |
| 같음 · 0.1 C (1 C = 4000 mA g⁻¹) | **4 MPa** | 60 cycle · figure-read 1370 → ≈620 mAh g⁻¹ (≈45 % ✎) · MSi/C 30 cycle 에서 figure-read ≈280 | p17769 · `Fig. S30a–c` (봤음) |
| 같음 | **2 MPa** | **8 cycle** · 첫 1114 mAh g⁻¹ → 8 번째 figure-read ≈750 (≈67 % ✎) · 막대그래프만 · CE 없음 · MSi/C 대조 없음 | p17769 · `Fig. S30d,e` (봤음) |
| SP-MSi/C (사전리튬화 · LPSCl · VGCF 6:3:1) \| LPSCl \| LiInCl/NCM811 전셀 · 0.5 C · NCM 19.5 mg cm⁻² | **100 MPa** | 2.4 → **100 cycle 1.3 mAh cm⁻²** (≈54 % ✎) · MSi/C 2.1 → 40 cycle 0.86 | p17769 · p17771 · `Fig. 6d,e` (봤음) |

- ⚠ 초록의 "half-cell using a sulfide SSE reached 700 cycles" 와 서론의 "700-cycle life with a high capacity of **3423** mAh g⁻¹" 는 **100 MPa** 셀이고, 3423 은 **첫 cycle (0.1 mA cm⁻² 활성화)** 값이다. 700 cycle 남은 864 는 3423 의 ≈25 % ✎ · 0.5 mA cm⁻² 출발 (figure-read ≈2100) 의 ≈41 % ✎. 원문은 이 셀의 유지율을 적지 않았다.

## 4. 재료 & 방법 — 흉내 낼 때 필요한 조건 ★

- **음극 합성** (p17769–70): GO 2 mg mL⁻¹ + MSi (MSi:GO 8:2) 1 h 교반 → CNT (GO 대비 10/20/30 wt %) 2 h → 50 mL 오토클레이브 180 °C 6 h (수열 → 원통형 하이드로겔) → PEO (0.5 wt %, Mw 300k) + LiTFSI (EO:Li 10:1) 용액에 12 h 침지 → 탈이온수 2 h 세척 → **70 °C 24 h 건조 (모세관 수축)** = SP-MSi/C. 대조: 동결건조 48 h = FD-MSi/C (구조 비교에만 씀) · PL 없이 모세관 건조 = **MSi/C (전기화학 대조군)**.
- **고분자 복합 전해질** (p17770): PVDF-HFP 0.5 g + PVDF 0.5 g + LiTFSI 0.45 g + LLZO (D90 300 nm) 0.15 g + **PC 1 mL** · 아세톤 · 50 °C 6 h → 캐스팅 · 60 °C 2 h 건조. ⚠ PC 가 남는지 (가소 · 겔화) 는 언급 없음.
- **전극**: 활물질 : 도전재 (Super P 90 % + CNT 10 %) : PAA = 8:1:1 · Cu · 80 °C 12 h · Si ≈0.8 mg cm⁻². 전셀은 반쪽셀로 사전리튬화 (0.02 V) 후 조립 · N/P ≈1.5.
- **황화물 셀** (p17770–1): 10 mm PEEK 몰드 · LPSCl 80 mg · 4 t 5 min 압착 (≈500 MPa ✎, 0.785 cm²) · In 100 µm + Li 50 µm · 2 t 1 min · **텅스텐강 프레임** 으로 10/4/2 MPa 유지 (1 MPa = 10.1971 kgf cm⁻²). `Fig. S31` 사진: 스프링 3 개 프레임 + 하중 표시기 80 / 32 / 16 (✎ kgf — 0.785 cm² 에서 10/4/2 MPa 와 맞다). **저압 시험 (10/4/2 MPa) · EIS · FIB-SEM 은 습식 코팅 전극 (SE 없음)**, **100 MPa 시험은 LPSCl + VGCF 볼밀 복합 분말 전극** — 두 압력군의 전극 형식이 다르다.
- **FEM** (p17770): 단일 입자 · 확산 → 역학 **단방향 결합** · 입력 D 를 GITT 값 그대로 (SP 10⁻¹²·⁸ · MSi/C 10⁻¹⁴·¹ — ⚠ Methods 는 **m² s⁻¹** 로 적었고 본문 GITT 는 cm² s⁻¹) · E 탄소 32 / Si 170 GPa · ν 0.32 / 0.28 · 최대/초기 Li 농도 315 / 115 mol L⁻¹ · 부피팽창 300 %. 두 모형의 차이는 '외부 탄소 전도망' 뿐 — 즉 SP 가 더 빨리 · 고르게 리튬화되는 결과는 **입력 D 가 20 배 큰 데서 상당 부분 정해진다**.
- **GITT**: 첫 cycle · 펄스 30 min · 휴지 1 h · 0.02–1 V · 접촉면적 0.785 cm² (기하 면적).
- **EIS**: Gamry · 100 kHz–0.01 Hz. DRT 시간대 귀속: R_b 10⁻⁶–10⁻⁵ s · R_SEI 10⁻⁵–10⁻³ · R_ct 10⁻²–1 · R_w 1–10¹ s.
- **TGC** (적정 가스크로마토그래피): 갇힌 Li 를 H₂ 발생량으로 정량 (`Fig. S34`, 안 봄).
- 셀 수 · 반복 · 오차막대: **기재 없음**.

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5a. 자체 압력 구조 만들기 · 확인 (`Fig. 1` · `Fig. 2`)
- `Fig. 1` (봤음): a 고외압 (≥50 MPa) — 분쇄돼도 눌려서 접촉 유지 · 실용성 낮음 / b 저외압 (≤2 MPa) — 분쇄 후 e⁻ · Li⁺ 경로 끊김 / c 자체 압력 — rGO 껍질 안에서 PL@CNT 가 스프링처럼 Si 를 누름 ("Internal pressure" 화살표). ⚠ 도식의 스프링은 개념이고, 내부 압력 값은 논문 어디에도 없다.
- `Fig. 2` (안 봄 · 캡션 · 본문): FD 는 큰 공극 · 느슨한 CNT, SP 는 CNT 가 Si 표면에 말려 압착 (FIB-SEM · HRTEM (002) 줄무늬 + PEO/LiTFSI 층). N₂ 흡착에서 SP-C 기공부피 감소. 나노압입으로 SP-C 영률 2.94 GPa vs FD-C 0.40 GPa. CNT 를 늘리면 영률 ↓ · 탄성회복 ↑ → 20 wt % 채택.

### 5b. 전극 안정성 (`Fig. 3`, 봤음)
- a–d dQ/dV 등고선 (3–100 cycle): SP 는 방전 피크 ~0.08 · ~0.22 V, 충전 ~0.3 V 가 100 cycle 동안 위치 · 세기 유지. MSi/C 는 방전 ~0.2 V 피크가 저전압 쪽으로 휘고 세기가 흐려진다 (figure-read: 20 cycle 근처 ≈0.21 → 100 cycle 근처 ≈0.13 V 쪽으로 경계 이동) — 본문 '분극 증가' 서술과 맞다.
- e 사이클 후 SP 단면: Si 안에 균열이 있지만 그래핀 케이지 · 말린 CNT 가 감싸고 있다.
- f,g 10 cycle 팽윤: SP 24.6 → 32.2 µm (치밀) · MSi/C 21.4 → 33.4 µm (박리 · 균열 표시). 본문 31 % / 56 % ✎ 확인 (32.2/24.6 = 1.31 · 33.4/21.4 = 1.56).
- h,i FEM: SP 입자는 Li 농도가 껍질부터 고르게 올라가고 응력이 낮다 (색막대상 거의 ≤1 GPa) · MSi/C 는 겉껍질만 리튬화되고 겉층에 응력 집중 (Li₁₅Si₄ 단계 붉은 띠 ≈5–6 GPa figure-read). 본문 1 vs 6 GPa 와 맞다. ⚠ 리튬화 단계 라벨 (Si → LiSi → … → Li₁₅Si₄) 은 FEM 이 계산한 상이 아니라 진행 단계 표지다.

### 5c. 계면 수송 (`Fig. 4`, 봤음 · `Fig. S11`, 봤음)
- a,b 첫 cycle in situ Nyquist: SP 는 OCV → 0.02 V → 1 V 동안 반원이 거의 같다 · MSi/C 는 반원이 커지고 저주파 꼬리가 길어진다.
- c,d R_b · R_ct 전압 추적: SP 평탄 (R_b ≈19–21 · R_ct ≈56–70 Ω) · MSi/C 는 0 V 부근에서 R_ct 가 ≈110 → ≈140 Ω 로 점프한 뒤 충전 중 ≈195 Ω 까지 (figure-read).
- e,f DRT: MSi/C 는 R_ct · R_w 영역 (10⁻¹–10¹ s) 이 충전 중 크게 진해진다.
- g,h GITT: 리튬화 플래토 (~0.1 V) 에서 MSi/C 의 log D 가 ≈−14 까지 꺼지고 SP 는 ≈−12.8. ⚠ `Fig. 4h` 막대그래프는 **y 축이 뒤집혀** (위 −15 · 아래 −11) MSi/C 막대가 더 길어 보인다 — 값 라벨은 맞지만 시각적으로 오해 소지.
- i–k 온도별 CV (−10 ~ 40 °C): k 의 x 축 1/T 0.0032–0.0038 K⁻¹ = 263–313 K 로 본문 온도와 맞다. 두 직선이 거의 평행 (49.9 vs 51.7 kJ mol⁻¹) — 차이는 기울기보다 **절편 (전류 크기)** 쪽이 크다.
- `Fig. S11`: −10 °C 에서 Nyquist 가 크게 늘어난다 (SP Z′ ≈1000 Ω 축 · MSi/C ≈1500 Ω 축). c 의 Arrhenius 점들은 산포가 커서 (SP 3.53 × 10⁻³ K⁻¹ 점이 직선에서 크게 벗어남) 30.3 vs 33.6 kJ mol⁻¹ 차이의 유의성은 그림만으론 판단 불가.

### 5d. 고분자 전해질 (0 MPa) 전셀 (`Fig. 5`, 봤음)
- a: **두 곡선이 ≈250 cycle 까지 거의 겹친다** (figure-read ≈150 mAh g⁻¹) — MSi/C 도 0 MPa 에서 250 cycle 은 버텼고, 차이는 300 cycle 이후 벌어진다. SP 는 700 cycle figure-read ≈115 mAh g⁻¹. **~390 · ~650 cycle 에 SP 용량이 일시적으로 튀는 구간**이 있다 (설명 없음 · 온도 · 휴지 영향 가능).
- b,c 3 → 500 cycle 방전곡선: SP 91.2 % · MSi/C 53.3 %.
- d 문헌 비교: 비교 대상 7 편 모두 고분자 · 복합 전해질 · 0 MPa (`Table S1`) — 황화물 비교가 아니다. 그중 3 편은 50–60 °C 시험.
- e,f 율속 · 분극.
- g,h 파우치: 40 cycle · ≈160–170 mAh g⁻¹ · 타이머 구동 사진. 외압 조건은 적혀 있지 않다.

### 5e. 황화물 (LPSCl) 셀 (`Fig. 6`, 봤음 · `Fig. S30` · `S31`, 봤음)
- a 100 MPa 700 cycle (위 3c).
- b,c 10 MPa: MSi/C 는 ≈20 cycle 부터 급락 · SP 는 200 cycle (figure-read ≈1650 → ≈700 mAh g⁻¹).
- d,e 100 MPa 전셀 100 cycle.
- f–i 전셀 in situ DRT: MSi/C 는 R_ct 영역이 충전 끝 (≈4.2 V) 에서 붉게 튄다 (figure-read γ ≈300 Ω 색막대 상단).
- j–m 10 MPa · 5 cycle 후 FIB-SEM: SP 는 'Intact' 표시 · LPSCl 과 연속 접촉 · 입자 안 균열은 보인다 (k) / MSi/C 는 'holes' · 'cracks' · LPSCl 과 큰 틈.
- `Fig. S30` 4 MPa 60 cycle · 2 MPa 8 cycle (위 3c) · 4 MPa EIS 에서 MSi/C 의 저주파 꼬리가 훨씬 길다 (Z′ ≈6000 Ω 까지).
- `Fig. S31` 몰드 사진: 스프링 3 개 · 하중계 표시 80 / 32 / 16 — 압력은 **설정 하중**이고 사이클 중 압력 기록은 보고되지 않았다.

## 6. 메커니즘 (저자 논리)

수축 그래핀 망 → CNT 압축 (선응력) → Si 팽창 시 CNT 가 탄성 완충 · 수축 시 복원 → 분쇄된 Si 조각에도 e⁻ (CNT) · Li⁺ (PEO-LiTFSI) 공급 유지 → 전극 팽윤 · 균열 · 집전체 박리 억제 → 전극 | SSE 계면 접촉 유지 → 저외압에서 R_ct · 분극 안정. ⚠ 사슬의 각 고리 중 **'선응력이 있다' (압력 값)** 과 **'압력 때문이지 PL 이온전도 때문이 아니다'** 두 고리는 직접 측정되지 않았다 (§10 ①②).

## 7. 우리 DFT 와의 대조 (`../our_dft_baseline.md`)

- 우리 기준선 (comp1 · modelc LPSCl 계열 띠틈 · BVSE · MLIP-MD) 과 **같은 물성을 잰 값이 없다**. 이 논문은 Si 음극 구조 설계 실험이고 LPSCl 은 분리막으로만 쓰였다.
- 닿는 곳은 두 군데뿐이다: ① 서론이 언급한 **Li–Si 합금 | LPSCl 부반응** (p17760) — 원문은 측정하지 않았다 (계면 반응에너지 · 환원 분해는 우리 K0 류 계산 대상). ② `Fig. 6l,m` · `S29` 의 **저압 LPSCl 계면 분리** — 우리 DEM 쪽 접촉손실 모형의 정성 대조.
→ 물성 4 축 비교표 (A 이온 · B 산화 · C 기계 · D 전자) 에 넣을 값 없음.

## 8. DFT/계산 방법

- DFT · MD 없음. FEM 1 건 (§4) — 상용 코드명 미기재 (COMSOL 류로 보이나 원문에 없음). 메쉬 · 경계조건 · 수렴 미기재.

## Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1 | 고외압 (≥50 MPa) / 저외압 (≤2 MPa) / 자체 압력 도식 — PL@CNT 스프링이 Si 를 누름 (봤음) | 저압 음극 개념 그림의 예 · '≤2 MPa' 는 도식 라벨일 뿐 이 압력의 장기 데이터는 S30d (8 cycle) 뿐 |
| 2a–i | FD vs SP 부피 (7.6 배) · FIB-SEM · TEM · N₂ 흡착 · 나노압입 (SP-C 2.94 GPa) · CNT 함량별 영률 · 탄성회복 (안 봄) | 다공 탄소 망의 유효 영률 GPa 대 — K3 접촉 모형에 넣을 '완충층' 강성 범위 (단 Si 없는 SP-C 값) |
| 3a–d | dQ/dV 등고선 3–100 cycle: SP 피크 고정 · MSi/C 방전 피크 저전압 이동 (봤음) | 분극 증가를 등고선으로 보이는 표현법 |
| 3e–g | 사이클 후 단면 · 10 cycle 팽윤 31 vs 56 % (봤음) | 0 MPa 고분자 셀의 전극 팽윤 값 — K3 경계조건 (팽윤 변위) 참고 |
| 3h,i | 단일 입자 FEM Li 농도 · von Mises (1 vs 6 GPa) (봤음) | 입력 D 가 결과를 정하는 단방향 FEM — 우리 K3 에선 이 구성을 피한다 (§10) |
| 4a–f | 첫 cycle in situ EIS · R_b/R_ct 추적 · DRT 등고선 (봤음) | 저압 접촉 열화를 R_ct (V) 추적으로 보이는 형식 |
| 4g,h | GITT log D (봤음 · h 는 y 축 반전) | 기하 면적 GITT — 상대 비교만 |
| 4i–k | −10 ~ 40 °C CV 등고선 · Arrhenius 49.9 vs 51.7 kJ mol⁻¹ (봤음) | −10 °C 까지의 겉보기 Ea — 우주 저온 쪽 최저점 (셀 온도) |
| 5a–c | 0 MPa NCM811 전셀 700 cycle 79.2 % · 500 cycle 91.2 vs 53.3 % (봤음) | V26 '0 MPa' 의 원문 — PC 함유 복합 고분자 전해질 · 상온 |
| 5d | 문헌 대비 사이클 · 유지율 (모두 고분자 · 0 MPa) (봤음) | 비교군이 황화물이 아님을 명시할 때 |
| 5e,f | 율속 · 분극 (봤음) | — |
| 5g,h | 파우치 40 cycle · 12.8 mAh · 818 Wh L⁻¹ (봤음) | 포장 제외 부피 에너지밀도 — 팩 수준과 섞지 말 것 |
| 6a | LPSCl 반쪽셀 **100 MPa** 700 cycle · 864 mAh g⁻¹ (봤음) | 초록 '700 cycle' 의 실제 압력 |
| 6b,c | LPSCl **10 MPa** 200 cycle · 분극 추적 (봤음) | 저압 황화물 Si 의 가장 긴 데이터 |
| 6d,e | LPSCl 전셀 **100 MPa** 100 cycle 2.4 → 1.3 mAh cm⁻² (봤음) | — |
| 6f–i | 전셀 in situ DRT (봤음) | — |
| 6j–m | 10 MPa 5 cycle 후 FIB-SEM: SP 접촉 유지 · MSi/C 구멍 · 균열 · LPSCl 분리 (봤음) | H4 접촉손실의 단면 증거 (5 cycle · 단면 1 곳) |
| S11 | −10 ~ 40 °C EIS · Ea,SEI 30.3 vs 33.6 kJ mol⁻¹ (봤음) | 저온 계면저항 증가 배율 — 산포 큼 |
| S30 | 4 MPa 60 cycle · 2 MPa 8 cycle (막대 · CE 없음) (봤음) | '≤2 MPa' 주장의 실제 범위 — H4 문헌 경계값 |
| S31 | 10/4/2 MPa 스프링 프레임 · 하중계 80/32/16 (봤음) | 정하중 (스프링) 꼴 지그 · 사이클 중 P(t) 미보고 — H4 지그 교정 논의의 예 |
| Table S1 | Si 음극 SSB 비교 (모두 0 MPa · 고분자 · 일부 50–60 °C) (텍스트로 읽음) | 0 MPa Si 문헌 목록 — 전부 고분자계 |

## 10. 비판 — 이 논문의 약한 곳

1. **'≤2 MPa' 헤드라인 대비 데이터가 얇다.** 2 MPa 는 습식 코팅 반쪽셀 **8 cycle**, 막대그래프, CE 없음, MSi/C 대조 없음 (`Fig. S30d,e`). 초록 · 결론의 "stable operation under reduced external pressure (≤2 MPa)" 는 8 cycle 로 받치기엔 과하다. 4 MPa 도 60 cycle 에 ≈45 % ✎.
2. **0 MPa 결과는 황화물이 아니다.** 700 cycle 79.2 % 는 PVDF/PVDF-HFP/LiTFSI/LLZO + **PC 1 mL** 캐스팅 전해질이다. PC 잔류 여부 · 겔 성질을 재지 않았다 — 가소된 고분자는 계면을 적셔 압력 없이 접촉을 유지하므로 '자체 압력 덕' 과 분리되지 않는다. Methods 의 재료 목록에 **액체 전해질 (1 M LiPF₆ EC/DMC/EMC + FEC/VC)** 이 있는데 어디에 썼는지 적혀 있지 않다.
3. **압력 효과가 분리되지 않았다.** 전기화학 대조군 MSi/C 는 '수축 없음' 이 아니라 **'PL (PEO-LiTFSI) 없음'** 이다 (p17771). 정작 '같은 조성 · 수축 없음' 인 FD-MSi/C 는 구조 비교에만 쓰고 전지 시험을 안 했다. 그러니 R_ct · D · Ea · 사이클 차이는 **PL 이온전도 경로 추가** 로도 설명된다.
4. **자체 압력의 크기를 한 번도 재지 않았다.** 근거는 부피비 7.6 · CNT 가 말렸다는 SEM · Si 없는 SP-C 의 영률뿐이다. 'self-pressure' 가 몇 MPa 에 해당하는지, 외압 몇 MPa 를 대신하는지 수치가 없다.
5. **초록의 황화물 700 cycle 은 100 MPa 이다.** 그리고 서론의 "3423 mAh g⁻¹ 로 700 cycle" 은 첫 cycle 값과 700 cycle 을 붙인 문장 — 실제 700 cycle 후 864 mAh g⁻¹ (3423 의 ≈25 % ✎). 유지율을 적지 않았다.
6. **압력군마다 전극 형식이 다르다.** 100 MPa = LPSCl + VGCF 볼밀 복합 분말, 10/4/2 MPa = SE 없는 습식 코팅 (PAA 바인더). 압력 효과와 전극 구조 효과가 섞인다.
7. **FEM 은 결론을 입력에 넣었다.** 두 모형 차이는 '외부 탄소망' 뿐이고 D 를 GITT 값 (20 배 차이) 으로 넣었으니 SP 가 고르게 리튬화되는 결과는 거의 자명하다. 단위도 Methods m² s⁻¹ vs 본문 cm² s⁻¹ 로 어긋나고, 단방향 결합 (응력이 확산에 안 되먹임) · 메쉬 · 경계 미기재.
8. **Ea 차이에 오차막대가 없다.** 30.3 vs 33.6 · 49.9 vs 51.7 kJ mol⁻¹ (차이 ≈0.02–0.03 eV) 를 6 점 적합으로 비교했다 — `Fig. S11c` 산포를 보면 유의성 불명.
9. **GITT 는 기하 면적 (0.785 cm²) 기준**이라 다공 전극의 절대 D 는 의미가 약하다. `Fig. 4h` 는 y 축이 반전돼 막대 길이가 값과 반대로 보인다.
10. **반복 · 셀 수 미기재.** 모든 곡선이 단일 셀로 보인다.
11. `Fig. 5a` 의 ~390 · ~650 cycle 용량 튐 설명 없음 · 0 MPa 에서 **MSi/C 도 ≈250 cycle 까지 같은 용량** (figure-read) — '대조군은 금방 죽는다' 는 인상과 다르다.
12. 파우치는 40 cycle · Li 포일 사전리튬화 · 외압 미기재 · 818 Wh L⁻¹ 는 포장 · 탭 제외 부피. 질량 에너지밀도 (Wh kg⁻¹) 는 없다.
13. Si 적재 ≈0.8 mg cm⁻² 로 낮고 고면적 시험은 짧다 (85 · 80 · 35 cycle).
14. 서론이 실패 원인으로 꼽은 Li–Si | LPSCl 부반응은 측정하지 않았다 (TGC 갇힌 Li 는 SI 에만 · 안 봄).

## 11. 우리 원장 매핑

- `db/properties/` 에 옮길 값 없음 (실험 문헌값 · 우리 계산 아님).
- 우주배터리 트랙: V26 원문 대조 (아래) → 메인 세션이 읽기 목록 `our_check` 에 옮길 몫. 이 digest 는 목록 · 기획 원문을 고치지 않았다.

## 12. 적용 인사이트

- ① **우주 트랙 H4 의 '≤2 MPa 저압 후보' 에 대한 현실 점검**: 문헌이 '≤2 MPa Si 전고체' 라고 말해도, 황화물에서 이 논문이 실제로 보인 건 10 MPa 200 cycle 이 상한이고 2 MPa 는 8 cycle 이다. 기획의 DOE D (기준압 vs ≤2 MPa) 는 이 공백을 메우는 실험이 된다.
- ② **K3 (DEM/FEM) 입력 후보**: 전극 팽윤 31 / 56 % (10 cycle · 0 MPa 고분자 셀) · 다공 탄소 완충망 영률 0.4–2.94 GPa (Si 없는 SP-C) · `Fig. 6j–m` 의 저압 접촉 분리 단면. 이 논문 FEM (단방향 · D 입력 고정) 은 우리 K3 의 반면교사 — 접촉 압력 · 지그 경계를 넣지 않았다.
- ③ **정하중 지그 사진 (`Fig. S31`)**: 스프링 프레임 + 하중계는 H4 의 '정하중' 쪽 구성이다. 사이클 중 P(t) 를 기록하지 않은 점이 기획이 요구하는 '더미 지그 P(T) 교정' 의 필요를 보여 준다.

## 우주 임무 관점

### (a) 시나리오 · 가설 · 게이트

- **시나리오 A (지속 일조 LEO DC) · B (주기적 일식 LEO DC, ~29k cyc/5yr)** — 목록 값 그대로. 연결은 **간접**이다: 원문은 상온 · 수백 cycle · 실험실 소형 셀이고 궤도 · 열 · 부분 DoD 조건이 없다. A · B 에 주는 정보는 "저외압 Si-C 가 고분자계에서 상온 700 cycle, 황화물에서 10 MPa 200 cycle 까지 보였다" 뿐이다.
- **가설**:
  - **H4 (적층압 경계 · CTE · 접촉손실 지배)** — **관련 큼.** 외압 100 → 10 → 4 → 2 MPa 에서 대조군의 급락과 계면 분리 (`Fig. 6b,j–m` · `S30`) 는 '저압에서 접촉손실이 지배한다' 를 Si 음극에서 보여 준다. 단 지그는 설정 하중만 보고 (정하중 스프링 꼴 · `Fig. S31`) P(t) · 온도별 압력 변화 · CTE 는 다루지 않았다.
  - **H5 (병목 맞춤형 도핑/계면 공학)** — **부분 관련.** 음극 내부 구조 공학 (CNT/PEO 완충망) 이 계면저항 · 분극을 낮춘다는 사례다. 그러나 H5 반증 조건의 열 · 기계 열화 (σ(T) · α(T) · C_ij(T) · 열사이클) 는 재지 않았고 온도 범위는 −10 ~ 40 °C 의 EIS · CV 뿐이다.
  - (이견 · 참고) **H6 (가압 구조 질량 손익)** — 목록 'why' 에 'H6 손익 입력' 이 있지만 **원문에 가압 장치 질량 · 팩 질량 정보는 없다.** 파우치는 외압 미기재 · 부피 에너지밀도만 (포장 제외). H6 입력으로 쓸 수 있는 것은 "0 MPa 결과가 있다 (고분자계)" 라는 정성뿐 — 목록에 H6 를 넣을지는 메인 세션 판단.
- **계산 게이트**: **K3** (접촉손실 · 팽윤) 가 가장 가깝다. K0 는 Li–Si | LPSCl 계면 반응 (원문 미측정) 쪽으로 간접. K1–K2 는 연결점 없음 (Si 합금 MLIP 는 우리 검증 범위 밖).

### (b) 기획 주장 등록부 (`05_CLAIM_REGISTER.csv`) 해당 행

- **V26** (topic: Si-Graphite / 저압 Si-C 우주 LEO 최적 음극) — existing_claim: *"2027-30 Si-Graphite, 2028-32 저압/0 MPa Si-C 가 25k-40k LEO 사이클 + >230 Wh/kg 최적"*. actual_source: *Qin ACS Nano 2025; Yan Nano Lett. 2025; Kim/Nanda Adv. Mater. 2025*. page_fig: *"Track D 초록/요약 (유료 PDF 미열람)"*. actual_test_conditions: *"실험실 소형 셀, 수백~수천 사이클, 상온 중심"*. what_source_supports: *"저압/0 MPa Si-C 전고체 연구 진전 확인"*. validity: *"25,000–40,000 LEO 부분 DoD 사이클 + 광온도 (−100/+60 °C) 는 아직 실험실 입증 전인 추정/가설"*. contradictory: *"실제 Si 음극의 부피팽창 · 고온 달력열화 · 수만 회 수명은 미검증"*. revision: *"'유망 후보 가설 (HYPOTHESIS)' 로 격하"*. 등록부 상태 HYPOTHESIS (기획이 매긴 것).
- 이 digest 는 V26 의 세 출처 중 **Qin 2025 한 편만** 대조했다 (Yan · Kim/Nanda 는 안 봤다).

### (c) 원문 대조 판정 (로컬 PDF · 직접 본 것만)

| V | 기획 주장 (부분) | 판정 | 근거 |
|---|---|---|---|
| **V26** | '0 MPa Si-C' 전고체 | **부분 지지** — 0 MPa 700 cycle 79.2 % 는 원문에 있다. 단 **PVDF/PVDF-HFP/LLZO/LiTFSI + PC 복합 고분자 전해질** · NCM811 · 0.5 C · Si 0.8 mg cm⁻² · 상온이다. **황화물에서 0 MPa 는 없다** | p17760 초록 · p17767–8 · p17770 · `Fig. 5a` · `Table S1` |
| V26 | '저압 Si-C' (황화물) | **부분 지지** — LPSCl 에서 10 MPa 200 cycle · 4 MPa 60 cycle · 2 MPa 8 cycle (SE 없는 습식 코팅 반쪽셀 · LiIn 대극). 황화물 700 cycle · 전셀은 **100 MPa** | p17768–9 · `Fig. 6a,b,d` · `Fig. S30` |
| V26 | 25k–40k LEO (부분 DoD) 사이클 | **원문에 없음** — 최대 700 cycle · 부분 DoD 시험 없음 | 전 본문 · `Fig. 5a` · `6a` |
| V26 | >230 Wh/kg | **원문에 없음** — 질량 에너지밀도 미보고. 있는 것은 파우치 818 Wh L⁻¹ (전극 + 전해질 + 집전체 부피만 · 포장 제외 · 40 cycle) | p17768 · p17770 · `Fig. 5g,h` |
| V26 | '우주 LEO 최적 음극' | **원문에 없음** — 우주 · 궤도 · 열환경 언급 없음 | 전 본문 |
| V26 | test_conditions '실험실 소형 셀, 수백~수천 사이클, 상온 중심' | **부분 지지** — 소형 셀 (⌀10 mm 몰드 · 코인 · 30 × 30 mm 파우치) · 상온 (`Table S1`) 맞다. **'수천' 사이클은 없다** (최대 700). 온도 변화는 −10 ~ 40 °C EIS · CV 뿐 | p17770–1 · `Table S1` · `Fig. 4i–k` · `S11` |
| V26 | supports '저압/0 MPa Si-C 전고체 연구 진전' | **부분 지지** — '진전' 은 맞지만 원문의 '≤2 MPa' 는 8 cycle 근거 · 0 MPa 는 가소 고분자계 (§10 ①②) | p17769 · `Fig. S30d,e` |
| V26 | contradictory '부피팽창 · 고온 달력열화 · 수만 회 수명 미검증' | **지지** — 팽윤은 10 cycle 31 % 로 남아 있고 (`Fig. 3f`), 고온 · 달력열화 · 수만 회 시험은 원문에 없다 | p17765 · 전 본문 |
| **V26 종합 (Qin 2025 몫)** | | **부분 지지 (주장 핵심은 원문에 없음)** — '저압 · 0 MPa Si-C 실험실 진전' 까지만 원문이 받친다. 25k–40k cycle · >230 Wh/kg · LEO 최적은 원문에 없다. 등록부의 HYPOTHESIS 격하와 맞는 방향 | 위 |

⚠ 기획의 상태 (HYPOTHESIS 등) 는 기획이 매긴 것이다. 위 판정은 메인 세션이 읽기 목록 `our_check` 로 옮긴다 (이 digest 는 목록을 고치지 않는다). 기획 수치 (방열판 면적 53.2–96.3 m² · 배터리 4.9–9.85 t/MW · 보온 교차점 등) 는 이 논문과 무관하고 여기 옮기지 않았다.

### (d) 온도 구분 · 우리 계산과의 연결

- **셀 온도**: 사이클은 상온 (`Table S1` · 본문 미명시) · EIS/CV Arrhenius −10 ~ 40 °C (셀 온도 · 장비 · 챔버 미기재). **외부 환경 온도는 원문에 없다** — 시나리오 B 의 일식 ΔT · 시나리오 C 의 −20 ~ −80 °C 와는 범위가 겹치지 않는다 (−10 °C 가 최저).
- **K0 (DFT)**: Li_xSi | LPSCl 계면 반응에너지 · 환원 분해가 연결 자리 (원문 미측정). 새 계산은 카드 없이 제안하지 않는다.
- **K1–K2 (MLIP)**: 연결점 없음 (Li–Si 합금 · PEO 는 우리 UMA 검증 범위 밖).
- **K3 (DEM/FEM)**: 팽윤 31/56 % · 완충망 영률 0.4–2.94 GPa · 10 MPa 접촉 분리 단면 (`Fig. 6j–m`) 이 정성 대조군. 단 이 논문 FEM 은 압력 경계가 없어 K3 보정 표적으로는 쓸 수 없다.

## 13. 인용 가능 문장 (영문 초안)

- "A self-pressure micron-Si/carbon anode, in which capillary shrinkage of a graphene hydrogel compresses PEO–LiTFSI-coated carbon nanotubes onto Si, retained 79.2% capacity after 700 cycles in a full cell with a PVDF/LLZO-based composite polymer electrolyte without external pressure (*ACS Nano*, 19, 17760 (2025))."
- "With Li₆PS₅Cl, the same anode cycled for 200 cycles at 10 MPa, 60 cycles at 4 MPa, and 8 cycles at 2 MPa in half cells (same source)."
- ⚠ 쓰지 말 것: "stable sulfide all-solid-state Si anodes at ≤2 MPa" (8 cycle) · "0 MPa sulfide ASSB" (0 MPa 는 고분자계) · "700 cycles at 3423 mAh g⁻¹" (첫 cycle 값 · 100 MPa).

## 14. 주의 / 한계 (인용 규율)

- 문헌값은 소환값 — 우리 db 의 절대값과 섞지 않는다. Ea (kJ mol⁻¹) 는 계면저항 · CV 피크전류의 겉보기 값이라 우리 MLIP Ea 와 같은 축이 아니다.
- 압력을 인용할 때 전해질 종류 (고분자 + PC vs LPSCl) · 전극 형식 (복합 분말 vs 습식 코팅) · 사이클 수를 같이 쓴다.
- 818 Wh L⁻¹ 는 포장 제외 · 40 cycle 파우치 — 팩 수준 비교에 쓰지 않는다.

## 15. 기법 용어 미니사전

- **자체 압력 (self-pressure) / 선응력 (prestress)**: 외부에서 누르지 않고 재료 안에 미리 걸어 둔 압축 응력. 여기선 겔 수축이 CNT 를 눌러 만든다고 주장 (크기 미측정).
- **모세관 건조**: 물이 증발할 때 표면장력이 그래핀 판을 당겨 망 전체가 수축. 동결건조는 얼음을 승화시켜 수축 없이 말린다 (대조 FD).
- **DRT (distribution of relaxation times)**: 임피던스를 시간상수 분포로 풀어 R_b · R_SEI · R_ct · 확산을 시간대별 봉우리로 나누는 해석.
- **GITT**: 짧은 정전류 펄스 + 긴 휴지를 반복해 전압 응답에서 확산계수를 계산. 접촉면적 (여기선 기하 면적) 가정에 민감.
- **TGC (titration gas chromatography)**: 사이클 후 전극을 물 등과 반응시켜 나온 H₂ 로 갇힌 금속 Li 양을 정량.
- **ICE**: 첫 cycle 쿨롱 효율 (충전 / 방전 용량).
- **N/P 비**: 음극 / 양극 용량비.
