<!-- digest 2026-11-29 · litdb-curator · 우주배터리 트랙 원문 대조 편 (읽기 목록 key = slug).
     크로핑 24 장 (그림 23 = 본문 5 + SI 18 · 표 1) 중 그림 8 장을 Read 로 직접 봤다: Fig. 1 · 2 · 3 · 4 · 5 · S12 · S15 · S18.
     안 본 것: Fig. S1–S11 · S13 · S14 · S16 · S17 (캡션 + 본문 서술만) · Table S1 (PDF 텍스트로 읽음).
     inbox 에 xlsx · zip · 영상 부속 없음 (본문 PDF 9 pp + SI PDF 26 pp 둘뿐). 두 PDF 는 전부 읽었다.
     extract_figures.py 가 litdb/figures/_sources.json 을 자동으로 다시 써서 git checkout 으로 되돌렸다 (공유 파일 불변). -->

# LiF/LiBO₂-Rich Silicon-Based Anode Enabling Stable Operation of Sulfide All-Solid-State Lithium-Ion Batteries without Extra External Pressure — Yan et al. (*Nano Lett.* **2026**, 26, 458)

> slug `yan2026_lif_libo2_si_anode_no_external_pressure` · DOI `10.1021/acs.nanolett.5c05415` · type `exp + 소규모 계산 (DFT CI-NEB 벌크 3 개 · FEM 1 건)` · PDF `litdb/inbox/7b. LiFLiBO2‑Rich Silicon-Based Anode … External Pressure.pdf` (본문 9 pp) + `7b. Sup) …pdf` (SI 26 pp · Fig. S1–S18 · Table S1) · digested `2026-11-29` · status ✅ · 태그 **[외부]** **[우주]**
<!-- space: scenario=A,B · hyp=H4,H5 · claim=V26 -->

> elements: Si, Li, F, B, O, P, S, Cl
> methods: DFT, NEB, XPS

> 저자: Xiang Yan, Liuyi Hu, Yuanchun Zhang, Fei He*, Tianqi Yang, Tiansheng Chen, Yang Xia, Xinhui Xia*, Jun Zhang, Yongping Gan, Wenkui Zhang, Xinping He, Ruyi Fang, Xinyong Tao, Hui Huang* (Zhejiang Univ. of Technology · Kunming Univ. of Sci. & Tech. · Zhejiang Tianneng Energy Technology) · 접수 2025-10-29 · 게재 2025-12-31 (온라인)

---

## 0. 이 digest 를 읽는 법

- 이 논문은 **실험 논문**이다. 계산은 두 개뿐이다 — 벌크 Si · LiF · LiBO₂ 안의 Li 이동 장벽 (DFT CI-NEB, `Fig. 4f` · `Fig. S15`) 과 2D 입자 응력 FEM (`Fig. 4c,d` · `Fig. S14`).
- '외압 없음' 은 **2032 코인셀 안의 내부압 (스프링 · 스페이서) 에 기댄다**는 뜻이다. 그 내부압 값은 원문에 없다. 셀은 Ø12 mm 몰드에서 **8 t 로 압착**한 펠릿이다 (SI p3 — 면압으로 환산하면 ≈ 694 MPa · **우리 산수**, 원문 값 아님).
- 그림에서만 읽은 값은 `figure-read ≈` 로 적었다. 본문 · SI 명시값은 그냥 적었다.
- 우주 임무 관점 (V26 원문 대조) 은 아래 `## 우주 임무 관점` 절에 있다.

## 1. 한 줄 요약

나노 Si 와 LiBF₄ (몰비 12:1) 를 Ar 800 °C 5 h 에서 고상 반응시켜 Si 표면에 **LiF + LiBO₂** 상을 만든 'F–Si' 음극을 제시한다. LPSCl 반쪽셀 (대극 Li 금속 · 2032 코인셀 · 외압 장치 없음 · 30 °C) 에서 ICE 76.8 → **89.7 %**, 0.1 A g⁻¹ 120 cycle 뒤 용량이 Si 의 figure-read ≈ 70 대비 ≈ 1080 mAh g⁻¹ 로 남는다. 10 wt % F–Si + 90 wt % 흑연 | LPSCl | NCM811 전셀은 외압 없이 0.5 C 100 cycle **73.3 %** 유지하지만, **15 MPa 를 주면** 0.3 C 100 cycle 96.4 % · 0.5 C 300 cycle 86.1 % 로 크게 좋아진다. 즉 '외압 없이 돈다' 는 맞지만 '외압이 필요 없다' 는 저자 자신의 `Fig. 5f,g` 와 `Fig. S18` 이 부분 반박한다.

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 저널 | *Nano Lett.* 2026, 26, 458–466 (Letter) |
| 계 | 음극 Si / F–Si / F–Si@Graphite · 전해질 Li₆PS₅Cl (자체 합성, σ ≈ 1.9 × 10⁻³ S cm⁻¹ · `Fig. S9b`) · 양극 NCM811 |
| 연구 유형 | 실험 (XRD · XPS · HRTEM · AFM · TOF-SIMS · in situ EIS + DRT · GITT) + DFT CI-NEB (벌크) + FEM |
| 동기 | Si 음극 황화물 ASSB 는 보통 수십 MPa (Table S1: 55–80 MPa) 의 적층압이 필요하다 → 가압 장치가 에너지밀도 · 비용을 깎는다 |
| 질문 | 표면 계면상 (LiF 기계 완충 + LiBO₂ 이온 전도) 으로 외압 장치 없이 Si 음극 황화물 셀을 돌릴 수 있나 |
| 저자 답 | 그렇다 — LiBO₂ 가 Li⁺ 수송 · ICE, LiF 가 부피팽창 억제 · 응력 분산 · LPSCl 분해 억제 |

## 3. 핵심 수치 총정리 ★

### 3-1. 재료

| 양 | 값 | 출처 |
|---|---|---|
| 합성 | 나노 Si : LiBF₄ = 12 : 1 (몰) · Ar · 800 °C · 5 h | SI p2 |
| 상 | Si + LiF (XRD PDF#04-0857) + LiBO₂ (HRTEM 격자 · XPS Li–B–O) | `Fig. 1b` · `Fig. S6` |
| XPS Si 2p | Si 99.05 eV · SiOₓ 102.7 eV | `Fig. 1d` |
| XPS B 1s | Li–B–O 192.26 eV · B–Si 186.2 eV | `Fig. 1f` |
| XPS F 1s (분말) | LiF 단일 피크 (figure-read ≈ 685 eV) | `Fig. 1e` |
| LiF · LiBO₂ 영률 | 117.1 · 168.2 GPa — **문헌 인용값 (ref 36)**, 이 논문 계산 아님 | `Fig. 1g` · p459 |
| AFM 평균 영률 (분말) | Si 4.02 GPa · F–Si 5.78 GPa | p459–460 · `Fig. 1h,i` · `Fig. S3` |

### 3-2. 반쪽셀 (Si 또는 F–Si | LPSCl | Li · 0.01–2 V · 30 °C · 외압 장치 없음)

| 양 | Si | F–Si | 출처 |
|---|---|---|---|
| ICE | 76.8 % (손실 23.2 %) | **89.7 %** (손실 10.3 %) | `Fig. 2a,b` |
| 첫 방전 / 충전 용량 | figure-read ≈ 3870 / 2980 mAh g⁻¹ | figure-read ≈ 3390 / 3030 mAh g⁻¹ | `Fig. 2a,b` |
| 0.05 A g⁻¹ · 50 cycle 방전용량 | figure-read ≈ 200 | figure-read ≈ 1750 | `Fig. 2c` |
| 0.1 A g⁻¹ · 120 cycle 방전용량 | figure-read ≈ 70 | figure-read ≈ 1080 (1 cycle ≈ 3400) | `Fig. 2d` |
| 율특성 0.4 A g⁻¹ | figure-read ≈ 0 | figure-read ≈ 500 | `Fig. 2e` |
| DRT W 피크 높이 (첫 방전 처음 → 끝) | figure-read ≈ 32 → 최소 ≈ 11 → 끝 ≈ 16 Ω (끝에서 다시 증가) | figure-read ≈ 16 → ≈ 5 Ω (계속 감소) | `Fig. 2g,j` |
| XPS S 2p Li₂S 면적비 (1 / 5 / 20 cycle) | 7.45 / 11.17 / **13.66 %** | 5.02 / 6.01 / **8.3 %** | `Fig. S12` |
| AFM 전극 거칠기 Rq (전 → 후) | 142 → 410 nm (≈ 3 배) | 151 → 192 nm (≈ +30 %) | p463 · `Fig. 4a,b` |
| GITT log D_Li (cm² s⁻¹) | figure-read ≈ −10.8 ~ −13.6 | figure-read ≈ −10.5 ~ −13.5 (두 곡선이 상당 부분 겹친다) | `Fig. 4e` |

### 3-3. DFT 장벽 (CI-NEB · 벌크)

| 상 | ΔE† | 홉 수 검산 (우리 규율 · ν₀ = 10¹³ s⁻¹ **가정** · T = 303 K = 시험 온도 30 °C) |
|---|---|---|
| LiBO₂ | **0.301 eV** | Γ ≈ 9.9 × 10⁷ s⁻¹ · 평균 대기 ≈ 10 ns |
| LiF | **0.464 eV** | Γ ≈ 1.9 × 10⁵ s⁻¹ · 평균 대기 ≈ 5 μs |
| Si | **0.516 eV** | Γ ≈ 2.6 × 10⁴ s⁻¹ · 평균 대기 ≈ 38 μs |

→ 셋 다 μs 이하 대기다. GITT 펄스 · 사이클 시간 (분–시간) 에 비해 세 상 모두 '빠른' 쪽이라, 이 장벽 순서만으로 전극 속도 차이를 설명하는 저자 논리는 차수에서 약하다 (§10 ④). 확산계수 · 전도도가 아니라 차수 검산이다.

### 3-4. 전셀 (F–Si@Graphite | LPSCl | NCM811 · 2.5–4.2 V · 30 °C)

| 조건 | 결과 | 출처 |
|---|---|---|
| 외압 장치 없음 · 0.2 C (처음 5 cycle 0.1 C) | 0.1 C figure-read ≈ 125–148 → 0.2 C 6 cycle ≈ 96 → 55 cycle ≈ 79 mAh g⁻¹ | `Fig. 5b,c` |
| 외압 장치 없음 · 율시험 후 0.5 C | 100 cycle 뒤 **73.3 %** (figure-read ≈ 61 → 44 mAh g⁻¹) · ICE **72.2 %** | `Fig. 5d,e` |
| **15 MPa** (가압 몰드 `Fig. S17`) · 0.3 C | 100 cycle 뒤 **96.4 %** (figure-read ≈ 115 → 110 mAh g⁻¹) | `Fig. 5f` |
| **15 MPa** · 율시험 후 0.5 C | 300 cycle 뒤 **86.1 %** (figure-read ≈ 86 → 77 mAh g⁻¹) | `Fig. 5g` |
| 0 / 3 / 6 / 9 / 12 / 15 MPa EIS | "전체 임피던스가 압력과 함께 단조 감소" (본문) — 적합값 없음 | `Fig. S18` |

## 4. 재료 & 방법 — 흉내 낼 때 필요한 조건 ★

- **전해질**: LiH + S (2:1) 볼밀 500 rpm 12 h → Li₂S · Li₂S + LiCl + P₂S₅ 볼밀 12 h → 520 °C 2 h → LPSCl (PDF#34-0688 일치 · `Fig. S9a`).
- **음극 슬러리**: Si/F–Si : LPSCl : VGCF : EC (에틸셀룰로스) = 40 : 40 : 15 : 5 (반쪽셀) · F–Si@Graphite : LPSCl : VGCF : EC = **85 : 5 : 5 : 5** (전셀) · 무수 에탄올 · Cu 박 코팅.
- **양극**: NCM811 : LPSCl : VGCF : EC = 70 : 20 : 5 : 5 · 탄소코팅 Al 박. NCM811 코팅 여부 미기재.
- **셀 조립**: Ø12 mm 몰드 · LPSCl 약 120 mg · **8 t 압착** → 3 층 펠릿을 2032 코인셀에 넣음. 15 MPa 시험만 가압 몰드.
- **로딩 · N/P · 전극 두께 · 코인셀 스프링 · 스페이서 사양 — 원문에 없음.**
- **전기화학**: Neware CT-3008W · 반쪽셀 0.01–2 V · 전셀 2.5–4.2 V · 30 °C · EIS 1 MHz–0.1 Hz (Zahner Zennium).
- **분석**: XPS Thermo K-Alpha 1486.6 eV · AFM Bruker Dimension ICON (영률 · 거칠기) · TOF-SIMS 5 (iontof).

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5-1. 재료 확인 (`Fig. 1`)
- `Fig. 1a,b`: Si (PDF#27-1402) 피크에 더해 F–Si 에 LiF 피크 (2θ figure-read ≈ 38.7°, 45°, 65.5°) 가 새로 보인다. LiBO₂ 회절은 XRD 에서 안 보인다 — LiBO₂ 의 근거는 HRTEM 격자 (`Fig. S6`, 안 봤다) 와 XPS B 1s Li–B–O 성분뿐이다.
- `Fig. 1f`: B 1s 는 잡음이 크고 B–Si (186.2 eV) 가 Li–B–O (192.26 eV) 보다 훨씬 크다 (figure-read: 면적이 B–Si 쪽이 몇 배). 저자는 B–Si 성분을 본문에서 다시 논하지 않는다 — 붕소의 상당 부분이 LiBO₂ 가 아니라 Si 와 결합해 있을 가능성이 남는다.
- `Fig. 1g`: 막대 그래프는 문헌 영률 117.1 (LiF) · 168.2 (LiBO₂) GPa 를 결정 구조 그림과 함께 보여 준다. 계산 방법 표기 없음 (ref 36 인용).
- `Fig. 1h,i`: AFM 영률 맵 (색 0–10 GPa). Si 는 주황–빨강 (낮음), F–Si 는 초록–노랑 (높음). 평균 4.02 → 5.78 GPa.

### 5-2. 반쪽셀 전기화학 (`Fig. 2`)
- `Fig. 2a,b`: ICE 76.8 % → 89.7 %. 그림의 'Loss' 화살표가 23.2 % · 10.3 % 를 표시한다. 저자는 "LiBO₂ 가 비가역 Li 손실을 보충한다" 고 쓰지만, 그 기전을 보이는 데이터는 없다 (§10 ③).
- `Fig. 2c,d`: 두 전류에서 F–Si 가 훨씬 낫다. 그러나 **F–Si 도 120 cycle 에 첫 용량의 figure-read ≈ 32 % 만 남는다** — '안정 작동' 이라는 표현과 거리가 있다.
- `Fig. 2e`: 0.2 A g⁻¹ 이상에서 Si 는 거의 0, F–Si 는 0.4 A g⁻¹ 에서 figure-read ≈ 500.
- `Fig. 2f–k`: in situ EIS + DRT. DRT 구간 지정은 τ 10⁻⁷–10⁻⁵ s = R₀ · 10⁻⁵–10⁻³ = R_SEI · 10⁻³–10⁰ = R_ct1 (음극) · R_ct2 (양극) · 10⁰–10¹ = W. Si 의 W 피크는 방전 처음 figure-read ≈ 32 Ω 에서 내려가다 마지막 (빨강) 에 ≈ 16 Ω 로 다시 오른다. F–Si 는 ≈ 16 → ≈ 5 Ω 로 계속 내려간다. 본문 서술 (Si 는 후반 증가, F–Si 는 계속 감소) 과 그림이 맞는다. 반쪽셀이라 'R_ct2 (cathode)' 는 실제로 Li 금속 대극 쪽이다 — 이 이름표가 적합한지 원문은 말하지 않는다.

### 5-3. 계면 화학 (`Fig. 3` · `Fig. S12`)
- `Fig. 3a,b`: S 2p 에서 PS₄³⁻ 이중항 (161.2 / 162.44 eV) 외에 Li₂S 성분 (figure-read ≈ 159.8–160.5 eV) 이 1 cycle 뒤부터 생기고 자란다. Si 전극이 F–Si 보다 크게 자란다 — 그림에서도 뚜렷하다.
- `Fig. S12`: 파이 차트 — Li₂S 면적비 Si 7.45 → 11.17 → 13.66 %, F–Si 5.02 → 6.01 → 8.3 %. 본문은 이것을 "전해질의 13.66 % 가 Li₂S 로 바뀌었다" 고 쓰지만, 이것은 **XPS 정보 깊이 (수 nm) 안 S 2p 면적비**이지 전해질 벌크 분율이 아니다 (§10 ⑤).
- `Fig. 3c`: F 1s 에서 LiF (≈ 685 eV) 가 사이클 내내 남는다. **그런데 전극에는 cycle 전부터 F–C 성분 (figure-read ≈ 687.5–688 eV) 이 있고 사이클 뒤 넓어진다** — 분말 F 1s (`Fig. 1e`) 에는 없던 성분이고, 바인더 EC 와 VGCF 에는 F 가 없다. 본문은 이 성분을 언급하지 않는다 (그림이 본문 서술 'LiF 피크가 일관되게 관찰' 보다 더 많은 것을 보여 준다).
- `Fig. 3d,e`: TOF-SIMS 3D — Cl⁻ · LiS⁻ · P⁻ (저자 해석: LiCl · Li₂S · Li₃P 분해물) 가 Si 전극에서 더 강하다. 색 척도는 'max–min' 상대 척도이고 두 전극에 같은 절대 척도를 썼는지 원문에 없다. F–Si 에는 LiF₂⁻ · Li₂F₃⁻ · BO₂⁻ 분포도 있다.

### 5-4. 형태 · 응력 · 확산 (`Fig. 4`)
- `Fig. 4a,b`: AFM 3D (20 × 20 μm · 높이 ±2 μm). Si 전극은 사이클 뒤 큰 덩어리 · 골이 생긴다 (Rq 142 → 410 nm), F–Si 는 덜하다 (151 → 192 nm). 그림과 본문이 맞는다.
- `Fig. 4c,d`: FEM 응력 (색 0–2 GPa) · Si → LiSi → Li₁₂Si₇ → Li₁₃Si₄ → Li₁₅Si₄. Si 전극은 Li₁₅Si₄ 에서 입자 안 figure-read ≈ 0.8–1.0 GPa, 테두리 · 접점 ≈ 1.2–1.5 GPa (노랑). F–Si 는 대부분 파랑 (≈ 0.2–0.5 GPa) 이고 바깥 껍질만 ≈ 0.8 GPa. 다만 **두 모델의 입자 형상 · 배치가 다르다** (F–Si 는 사각에 가까운 입자 + LiF 조각) — 같은 형상에서 LiF 만 넣고 뺀 대조가 아니다. LiBO₂ 는 '소량이라 무시'. 외부 압력 경계 · 전해질 상 · 재료 상수 (Li_xSi 영률 · LiF 분율) 는 원문에 없다. SI 수식은 구대칭 단일 입자 (1/r² ∂/∂r) 꼴인데 그림은 2D 다입자다.
- `Fig. 4e`: GITT D_Li. 저자는 "F–Si 가 유의하게 높다" 고 쓰지만 **그림에서는 두 점군이 대부분 겹친다** — 방전 중반 F–Si 가 figure-read ≈ 0.3–0.5 decade 위, 방전 초반 일부는 Si 가 더 높고, 충전 후반 F–Si 가 ≈ 0.3 decade 위. '유의' 를 받칠 반복 · 오차막대 없음.
- `Fig. 4f` · `Fig. S15`: CI-NEB 장벽 LiBO₂ 0.301 < LiF 0.464 < Si 0.516 eV. `Fig. S15` 를 보면 **Si 는 8 원자 정규 다이아몬드 셀에 Li 1 개** (간극 → 간극), LiF 는 작은 암염 셀에서 Li 가 대각선 방향으로 움직이고 (빈자리인지 간극인지 표기 없음), LiBO₂ 는 단위격자 안 한 홉이다. 셀 크기 · 결함 종류 · 전하 상태 · k-점 (벌크인데 'Γ 점 · 진공 15 Å' 이라고만) 이 적혀 있지 않다.

### 5-5. 전셀 (`Fig. 5` · `Fig. S18`)
- `Fig. 5b`: 외압 장치 없이 0.2 C 에서 figure-read ≈ 96 → 79 mAh g⁻¹ (55 cycle) · CE 첫 5 cycle ≈ 62–93 %.
- `Fig. 5d,e`: ICE 72.2 % · 율시험 2 C 에서 figure-read ≈ 14 mAh g⁻¹ · 0.5 C 100 cycle 뒤 73.3 % (최종 ≈ 44 mAh g⁻¹). NCM811 이 내는 용량의 **1/3–1/4 수준**이다.
- `Fig. 5f,g`: 15 MPa 에서 0.3 C ≈ 115 · 0.5 C ≈ 86 mAh g⁻¹ 이고 감쇠가 훨씬 적다. **같은 0.5 C 에서 0 MPa 의 ≈ 61 (시작) vs 15 MPa 의 ≈ 86 (시작)** — 압력이 용량 자체를 ≈ 40 % 올린다 (figure-read 비).
- `Fig. S18`: 0–15 MPa 6 개 Nyquist 를 3D 폭포 그림으로 그렸다. 고주파 절편 · 반원이 원근 때문에 읽히지 않고 적합값 표가 없다 — **'단조 감소' 를 그림에서 확인할 수 없다** (본문 주장만 있다). 저주파 꼬리만 보인다.
- `Table S1`: '이 연구 0 MPa' 를 Science · Nat. Mater. · Nat. Commun. · Adv. Mater. 의 55–80 MPa 와 나란히 놓는다. 그러나 코인셀 내부압을 0 으로 적었다 — 같은 정의의 압력이 아니다.

## 6. 메커니즘 (저자 논리)

1. LiBF₄ 열분해 → LiF · LiBF₄ + SiOₓ → LiBO₂ (Si 표면 산화막 소모).
2. LiBO₂: 낮은 Li 이동 장벽 (0.301 eV) → 빠른 Li⁺ 통로 · 국부 전류 분산 · ICE 향상 ('비가역 Li 손실 보충').
3. LiF: 높은 영률 (117.1 GPa) → Si 부피팽창 억제 · 응력 분산 → 전극 구조 · 계면 접촉 유지 → 외압 불필요.
4. LiF 가 Si 와 LPSCl 을 물리적으로 갈라 분해 구동력을 줄인다 → Li₂S · LiCl · Li₃P 감소.

## 7. 우리 DFT 와의 대조 (`../our_dft_baseline.md`)

| 항목 | 이 논문 | 우리 | 같음 / 다름 / 이유 |
|---|---|---|---|
| LPSCl 환원 분해 | Si 음극 (0.01–2 V vs Li) 에서 Li₂S 성분 성장 (XPS) · LiCl · Li₃P (TOF-SIMS 해석) | comp1 grand-potential **환원 한계 1.717 V** · 첫 환원 평탄에서 Li₂S + LiCl + P 계열 (`our_dft_baseline.md` ESW 절) | **방향 일치** — Si 음극 작동 전위 전체가 우리 환원 한계 아래라 열역학적 환원 구간이다. 저자의 "LiF 가 분해 **열역학적** 구동력을 줄인다" 는 표현은 틀렸다고 본다: 계면에 LiF 를 끼워도 LPSCl 이 보는 Li 화학퍼텐셜이 바뀌지 않는 한 구동력은 같고, 줄어드는 것은 접촉 면적 · 전자 공급 (속도) 이다. |
| 기계 물성 | LiF 117.1 · LiBO₂ 168.2 GPa (문헌) · AFM 분말 4–6 GPa | LPSCl E_VRH 22.06 (comp1) / 27.66 GPa (modelc) · B₀ 26.23 / 21.71 GPa | **비교 불가 축** — 이 논문은 LPSCl 물성을 쓰지 않았고 FEM 에 전해질 상도 없다. AFM 4–6 GPa 는 분말 압흔 유효값이라 DFT 결정 영률과 같은 축이 아니다 (K0 게이트 문구 '결정 E ≠ 다공질 유효 E' 와 같은 경고). |
| Li 이동 장벽 | 벌크 LiBO₂ / LiF / Si CI-NEB (VASP · PBE · D3 · 500 eV) | 우리 Ea 는 LPSCl MLIP-MD Arrhenius (계 간 상대차로만 씀) | **비교 안 함** — 다른 상 · 다른 방법 (단일 홉 NEB vs MD 집단 Ea). 숫자를 나란히 놓지 않는다. |
| B–O 화학 | Si 표면 LiBO₂ (+ B–Si) | B₂O₃ 원고 트랙 (BO-LPSC1.6 · 사용자 1저자 아님) 의 B–O 계면 | **정성 연결만** — 계가 다르다 (음극 Si 표면 vs 전해질 첨가). 이 논문의 LiBO₂ 장벽 0.301 eV 를 B₂O₃ 트랙 서술로 옮기지 않는다. |

## 8. DFT/계산 방법

- **code**: VASP · PAW · **PBE** (GGA) · **DFT-D3** (Grimme 2010)
- **ecut**: 500 eV · 에너지 수렴 10⁻⁵ eV · 힘 0.02 eV Å⁻¹
- **k-points**: "모든 계면 슈퍼셀 모델에 Γ 점" · 진공 > 15 Å — **그런데 원문에 계면 모델 계산은 없다** (보이는 것은 벌크 NEB 3 개뿐). 벌크 NEB 의 k-점 · 셀 크기는 미기재.
- **NEB**: CI-NEB · 이미지 수 미기재 · 결함 메커니즘 (빈자리 / 간극) · 전하 상태 미기재.
- **DFT+U · AIMD · MLIP**: 없음. **무질서 처리**: 해당 없음 (정렬 결정).
- **시각화**: VESTA.
- **FEM**: 확산–응력 결합 (μ = μ₀ + RT ln c − Ωσ_h) · 정전류 / 정전압 경계 · 선형 탄성 · 확산 변형 ε = Ωc/3. 소프트웨어 · 재료 상수 · 메시 미기재.

## Figure set

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a,b | XRD Si · F–Si (LiF 피크 신규 · LiBO₂ 회절 안 보임) | LiBO₂ 존재 근거가 XRD 가 아니라는 점을 짚을 때 |
| 1c–f | XPS survey · Si 2p · F 1s · B 1s (B–Si 성분이 Li–B–O 보다 큼) | B 1s 결합 상태 해석 시 B–Si 성분을 같이 본다 |
| 1g | LiF 117.1 · LiBO₂ 168.2 GPa (문헌값) | 이 값은 이 논문 계산이 아니다 — 인용하면 원 출처 (ref 36) 로 |
| 1h,i | AFM 영률 맵 Si 4.02 vs F–Si 5.78 GPa | 분말 유효 영률 ≠ 결정 영률 (K3 보정 경고 사례) |
| 2a,b | 첫 충방전 · ICE 76.8 vs 89.7 % | — |
| 2c–e | 반쪽셀 사이클 (0.05 · 0.1 A g⁻¹) · 율특성 | F–Si 도 120 cycle 에 ≈ 32 % 남음 (figure-read) |
| 2f–k | 첫 방전 in situ EIS + DRT (R₀ · R_SEI · R_ct1 · R_ct2 · W) | DRT 구간 지정 관례 참고 (τ 구간 → 기원) |
| 3a,b | S 2p — Li₂S 성분 성장 (Si > F–Si) | 우리 환원 한계 1.717 V 와 방향 일치하는 실험 신호 |
| 3c | F 1s — LiF 유지 · 설명 안 된 F–C 성분 | 본문이 안 다룬 성분 (§10) |
| 3d,e | TOF-SIMS 3D — Cl⁻ · LiS⁻ · P⁻ (Si > F–Si) · LiF₂⁻ · BO₂⁻ | 분해종 신호 정성 대조 |
| 4a,b | 전극 AFM 거칠기 142 → 410 vs 151 → 192 nm | K3 정성 대조 (팽윤 · 표면 변형) |
| 4c,d | FEM 응력 0–2 GPa · 리튬화 단계별 | 형상이 다른 두 모델 — 보정 표적으로 못 씀 |
| 4e | GITT D_Li — 두 곡선이 대부분 겹침 | 본문 '유의하게 높다' 와 어긋남 (§10) |
| 4f | NEB 장벽 LiBO₂ 0.301 · LiF 0.464 · Si 0.516 eV | 홉 수 검산상 셋 다 μs 이하 (§3-3) |
| 5a | 전셀 모식도 (F–Si@Graphite / LPSCl / NCM811) | — |
| 5b–e | 외압 장치 없는 전셀 — 0.5 C 100 cycle 73.3 % · ICE 72.2 % | 0 MPa 용량 ≈ 44–96 mAh g⁻¹ (figure-read) |
| 5f,g | 15 MPa 전셀 — 96.4 % (100 cycle) · 86.1 % (300 cycle) | 압력 의존이 남아 있다는 저자 자신의 증거 (H4) |
| S12 | XPS Li₂S 면적비 파이 차트 | '전해질의 13.66 %' 는 표면 면적비 |
| S15 | NEB 경로 IS · TS · FS (Si 8 원자 셀 · LiF · LiBO₂) | 셀 크기 · 결함 종류 미기재 확인 |
| S18 | 0–15 MPa EIS (3D 폭포 · 적합값 없음) | 그림만으로 단조 감소 판독 불가 |
| Table S1 | 압력 비교 (이 연구 0 vs 55–80 MPa) | 정의가 다른 압력 비교 (코인셀 내부압 = 0 표기) |

(안 본 그림: S1 합성 모식도 · S2 Si 2p · S3 영률 분포 · S4/S5 SEM · S6 HRTEM · S7 Si HRTEM/EDS · S8 F–Si EDS · S9 LPSCl XRD/EIS · S10 DRT 확대 · S11 충전 EIS · S13 TOF-SIMS 보충 · S14 FEM 확대 · S16 GITT 곡선 · S17 가압 몰드 — 캡션 · 본문 서술로만 적었다.)

## 10. 비판 — 이 논문의 약한 곳

① **'외압 없음' 의 정의.** 2032 코인셀 내부압 (스프링 · 스페이서 수 · 압착 높이) 이 0 이 아니고 값도 없다. 펠릿은 8 t (≈ 694 MPa · 우리 환산) 로 만든다. `Table S1` 의 '0 MPa vs 55–80 MPa' 비교는 같은 정의의 압력이 아니다. 우주 시스템 관점에서도 코인셀 캔 자체가 정변위 구속 장치다.

② **저자 자신의 데이터가 '압력이 필요 없다' 를 약하게 만든다.** 15 MPa 에서 0.5 C 시작 용량 figure-read ≈ 86 vs 0 MPa ≈ 61 mAh g⁻¹, 유지율 86.1 % (300 cycle) vs 73.3 % (100 cycle) (`Fig. 5e,g`). 0 MPa 전셀 용량은 NCM811 의 1/3–1/4 수준이다. '외압 없이 돈다' 는 맞고 '외압 장치를 없앨 수 있다' 는 과장이다.

③ **LiBO₂ 의 역할은 대부분 주장이다.** XRD 에 LiBO₂ 회절이 없고, B 1s 는 B–Si 가 더 크다. "LiBO₂ 가 비가역 Li 손실을 보충한다" 의 기전 (Li 공급원?) 데이터가 없다. ICE 향상은 표면 SiOₓ 소모 (Li 를 비가역으로 먹는 상이 줄어듦) 로도 설명될 수 있는데 대조 실험이 없다.

④ **DFT 는 주장을 받치기에 얇다.** 벌크 장벽 3 개 · 셀 크기 · 결함 종류 미기재 · Si 는 8 원자 셀 (주기 이미지 Li–Li 거리 ≈ 5.4 Å · 상호작용 무시 불가). 계면 모델 없음 (방법 절의 '계면 슈퍼셀 · 진공' 은 쓰이지 않은 문구로 보인다). 홉 수 검산상 셋 다 30 °C 에서 μs 이하 대기라 장벽 순서가 GITT 차이 (그나마 겹침) 의 원인이라는 연결은 차수에서 약하다. 실제 LiBO₂ 층의 두께 · 연속성 · 비정질 여부도 모른다.

⑤ **XPS 면적비 과해석.** "전해질의 13.66 % 가 Li₂S 로 바뀌었다" 는 수 nm 표면의 S 2p 성분비다. 시료 수 · 반복 · 오차 없음.

⑥ **LiF '고영률' 논리.** LiF 117 GPa 는 결정 Si 자체의 영률 (일반적으로 100 GPa 대 · 원문 밖 일반 지식) 과 같은 크기라, 'LiF 가 Si 보다 단단해서 누른다' 가 아니라 '리튬화로 물러진 Li_xSi 를 LiF 껍질이 구속한다' 여야 하는데 FEM 재료 상수가 없어 확인할 수 없다. FEM 의 두 모델은 형상이 다르다.

⑦ **GITT '유의하게 높다'** 가 `Fig. 4e` 에서 안 보인다 (점군 대부분 겹침 · 반복 없음).

⑧ **설명 안 된 F–C 성분** (`Fig. 3c`) · TOF-SIMS 색 척도 공통 여부 미기재 · 로딩 · N/P · 셀 수 · 반복 없음.

⑨ **온도 범위**: 30 °C 단일. 저온 · 고온 · 열사이클 데이터 없음.

## 11. 우리 원장 매핑

- 우리 db 값으로 옮길 수 있는 수치는 **없다**. 문헌 수치는 소환값 — 우리 db 절대값과 섞지 않는다.
- 우리 환원 한계 (1.717 V · CONDITIONAL 라벨 이력 있음 `HZ-esw-reduction-limit-label`) 를 인용할 때 '실험 Si 음극 계면에서 Li₂S 성분 성장' 의 정성 사례로만 곁들일 수 있다.

## 12. 적용 인사이트

- **Si 음극 + LPSCl 은 우리 환원 한계 아래에서 돈다** — 계면 코팅은 열역학이 아니라 속도 · 접촉 면적을 바꾼다. 계면 반응을 계산으로 다룰 때 '구동력' 과 '반응 속도' 를 섞는 저자 서술을 그대로 옮기지 않는다.
- **'0 MPa' 문헌을 볼 때 첫 질문은 셀 형식** (코인셀 내부압 · 펠릿 압착압 · 정변위 / 정하중) 이다. 이 논문 · Qin 2025 둘 다 '0 MPa' 의 정의가 우주 시스템의 '가압 장치 없음' 과 같지 않다.
- B–O 계면 화학 (LiBO₂) 은 우리 B₂O₃ 트랙과 이름이 닿지만 계 · 위치가 다르다 — 정성 참고까지.

## 우주 임무 관점

### (a) 시나리오 · 가설 · 게이트

- **시나리오 A (지속 일조 LEO DC) · B (주기적 일식 LEO DC, ~29k cyc/5yr)** — 목록 값 그대로. 연결은 **간접**이다: 원문은 30 °C · 최대 ≈ 330 cycle · 코인셀이고 궤도 · 열 · 부분 DoD 조건이 없다. A · B 에 주는 정보는 "외압 장치 없는 Si–흑연 | LPSCl | NCM811 코인 전셀이 30 °C 0.5 C 100 cycle 73.3 % (용량 ≈ 44–61 mAh g⁻¹ · figure-read)" 뿐이다.
- **가설**:
  - **H4 (적층압 경계 · CTE · 접촉손실 지배)** — **관련 큼 (H4 쪽 증거).** 계면 코팅을 했는데도 0 → 15 MPa 에서 용량 · 유지율이 크게 오른다 (`Fig. 5e–g`) · 저자 결론도 "외압이 접촉을 개선하는 것이 사이클 향상의 근본 이유" (p463) 다. 즉 코팅이 압력 의존을 없애지 못했다. 다만 코인셀 (정변위 꼴) vs 가압 몰드 (정하중 여부 미기재) 의 경계 조건 · P(T) · CTE 는 다루지 않았다.
  - **H5 (병목 맞춤형 도핑/계면 공학)** — **부분 관련.** LiF/LiBO₂ 표면상이 ICE · 용량 유지 · 분해 신호를 개선한 사례다. 그러나 H5 반증 조건의 σ(T) · Eₐ (실험) · α(T) · C_ij(T) · 열사이클 · 동일 DOE 재시험은 없다 (30 °C 단일).
- **계산 게이트**: **K0** — LiF · LiBO₂ | LPSCl 계면 반응에너지 · Li_xSi | LPSCl 환원 (원문에 계면 계산 없음). **K3** — 팽윤 · 표면 거칠기 (`Fig. 4a,b`) 와 0–15 MPa 압력 의존이 정성 대조군. 이 논문 FEM 은 압력 경계 · 전해질 상이 없어 K3 보정 표적으로 쓸 수 없다. K1–K2 는 연결점 없음.

### (b) 기획 주장 등록부 (`05_CLAIM_REGISTER.csv`) 해당 행

- **V26** (topic: Si-Graphite / 저압 Si-C 우주 LEO 최적 음극) — existing_claim: *"2027-30 Si-Graphite, 2028-32 저압/0 MPa Si-C 가 25k-40k LEO 사이클 + >230 Wh/kg 최적"*. actual_source: *Qin ACS Nano 2025; **Yan Nano Lett. 2025**; Kim/Nanda Adv. Mater. 2025*. page_fig: *"Track D 초록/요약 (유료 PDF 미열람)"*. actual_test_conditions: *"실험실 소형 셀, 수백~수천 사이클, 상온 중심"*. what_source_supports: *"저압/0 MPa Si-C 전고체 연구 진전 확인"*. validity: *"25,000–40,000 LEO 부분 DoD 사이클 + 광온도 (−100/+60 °C) 는 아직 실험실 입증 전인 추정/가설"*. contradictory: *"실제 Si 음극의 부피팽창 · 고온 달력열화 · 수만 회 수명은 미검증"*. revision: *"'유망 후보 가설 (HYPOTHESIS)' 로 격하"*. 등록부 상태 HYPOTHESIS (기획이 매긴 것).
- 서지: 등록부의 'Yan Nano Lett. 2025' 는 실제 *Nano Lett.* **2026**, 26, 458 (온라인 2025-12-31) 이다. 등록부 doi 칸에는 Qin 의 DOI 만 있다 — 이 논문 DOI 는 `10.1021/acs.nanolett.5c05415`.
- 이 digest 는 V26 의 세 출처 중 **Yan 몫만** 대조했다 (Qin 몫은 `qin2025_self_pressure_sic_anode.md` · Kim/Nanda 는 안 봤다).

### (c) 원문 대조 판정 (로컬 PDF · 직접 본 것만)

| V | 기획 주장 (부분) | 판정 | 근거 |
|---|---|---|---|
| **V26** | 'Si-Graphite' · '0 MPa' 전고체 (황화물) | **부분 지지** — 외압 장치 없는 F–Si@Graphite (Si 10 wt %) \| LPSCl \| NCM811 전셀이 원문에 있다: 0.5 C 100 cycle 73.3 % · 0.2 C 55 cycle (figure-read ≈ 96 → 79 mAh g⁻¹). 단 **2032 코인셀 내부압 (값 미기재)** 에 기대고 펠릿은 8 t 압착 · 30 °C · 반쪽셀은 Li 금속 대극 | p463 · `Fig. 5b–e` · SI p3–4 |
| V26 | '0 MPa 가 최적' 의 함의 (압력 불필요) | **반박 (부분)** — 같은 전셀이 15 MPa 에서 0.3 C 100 cycle 96.4 % · 0.5 C 300 cycle 86.1 % 로 훨씬 낫고, 저자도 외압이 접촉을 개선한다고 결론짓는다 | p463 · `Fig. 5f,g` · `Fig. S18` |
| V26 | 25k–40k LEO (부분 DoD) 사이클 | **원문에 없음** — 최대 ≈ 330 cycle (15 MPa) · 0 MPa 는 ≈ 130 cycle · 부분 DoD 시험 없음 | `Fig. 5e,g` |
| V26 | >230 Wh/kg | **원문에 없음** — 에너지밀도 수치 없음 (초록의 "high energy density" 는 수치 없는 서술) | p458 초록 · 전 본문 |
| V26 | '우주 LEO 최적 음극' | **원문에 없음** — 우주 · 궤도 · 열환경 언급 없음 | 전 본문 |
| V26 | test_conditions '실험실 소형 셀, 수백~수천 사이클, 상온 중심' | **부분 지지** — 소형 셀 (Ø12 mm 펠릿 · 2032 코인) · 30 °C 맞다. '수천' 사이클은 없다 (최대 ≈ 330) · 온도 변화 시험 없음 | SI p3–4 · `Fig. 5g` |
| V26 | supports '저압/0 MPa Si-C 전고체 연구 진전' | **부분 지지** — 진전은 맞다 (반쪽셀 ICE 89.7 % · 0 MPa 전셀 작동). 그러나 0 MPa 의 정의 (§10 ①) 와 0 MPa 성능 저하 (§10 ②) 가 붙는다 | `Fig. 2` · `Fig. 5` |
| V26 | contradictory '부피팽창 · 고온 달력열화 · 수만 회 수명 미검증' | **지지** — F–Si 반쪽셀도 120 cycle 에 첫 용량의 figure-read ≈ 32 % · 거칠기 +30 % 남음 · 고온 · 달력열화 · 수만 회 시험 없음 | `Fig. 2d` · `Fig. 4b` · 전 본문 |
| **V26 종합 (Yan 2026 몫)** | | **부분 지지 (주장 핵심은 원문에 없음 · '압력 불필요' 함의는 부분 반박)** — '외압 장치 없는 Si–흑연 황화물 코인 전셀의 실험실 작동' 까지만 원문이 받친다. 25k–40k cycle · >230 Wh/kg · LEO 최적은 원문에 없다. 등록부의 HYPOTHESIS 격하와 맞는 방향 | 위 |

⚠ 기획의 상태 (HYPOTHESIS 등) 는 기획이 매긴 것이다. 위 판정은 메인 세션이 읽기 목록 `our_check` 로 옮긴다 (이 digest 는 목록을 고치지 않았다). 기획 수치 (방열판 절감 면적 · 배터리 t/MW · 보온 교차점 등) 는 이 논문과 무관해서 여기 옮기지 않았다.

### (d) 온도 구분 · 우리 계산과의 연결

- **셀 온도**: 모든 전기화학 시험 30 °C (SI p4 · 셀 온도 · 챔버 사양 미기재). **외부 환경 온도는 원문에 없다** — 시나리오 B 의 일식 ΔT · 시나리오 C 의 저온과 겹치는 데이터가 없다. 합성 800 °C · LPSCl 소성 520 °C 는 공정 온도이지 작동 온도가 아니다.
- **K0 (DFT)**: LiF · LiBO₂ | LPSCl · Li_xSi | LPSCl 계면 반응에너지가 연결 자리 (원문 미계산). 새 계산은 보고량 카드 없이 제안하지 않는다.
- **K1–K2 (MLIP)**: 연결점 없음 (Li–Si 합금 · LiBO₂ 는 우리 UMA 검증 범위 밖).
- **K3 (DEM/FEM)**: 0–15 MPa 압력 의존 · 표면 거칠기 · 팽윤이 정성 대조군. 이 논문 FEM 은 압력 경계 · 재료 상수가 없어 보정 표적으로는 못 쓴다.

## 13. 인용 가능 문장 (영문 초안)

- "A LiF/LiBO₂-modified nano-Si (10 wt %)–graphite anode paired with Li₆PS₅Cl and NCM811 operated in a coin cell without an external pressure device at 30 °C, retaining 73.3 % of its capacity after 100 cycles at 0.5 C, whereas 15 MPa raised the retention to 86.1 % after 300 cycles (Yan et al., *Nano Lett.* 2026)."
- "Even with an interfacial LiF/LiBO₂ phase, cycling of the Si-based sulfide cell remained pressure-dependent."

## 14. 주의 / 한계 (인용 규율)

- 'without external pressure' 를 인용할 때 **코인셀 내부압 (미기재)** 을 같이 적는다.
- LiF · LiBO₂ 영률 117.1 · 168.2 GPa 는 이 논문의 계산이 아니다 (ref 36).
- 장벽 0.301 / 0.464 / 0.516 eV 는 셀 · 결함 미기재 벌크 단일 홉 NEB 다 — 우리 MLIP-MD Ea 와 같은 표에 놓지 않는다. 인용할 때 홉 수 검산 한 줄 (§3-3) 을 같이 싣는다.
- Li₂S 13.66 / 8.3 % 는 XPS 표면 성분비다.
- figure-read 값은 그림 판독이다.

## 15. 기법 용어 미니사전

- **ICE (initial Coulombic efficiency)**: 첫 사이클 충전 용량 / 방전 용량. Si 는 SEI · 산화막이 Li 를 먹어 낮다.
- **DRT (distribution of relaxation times)**: EIS 스펙트럼을 시간상수 τ 분포로 펼쳐, 겹친 반원을 τ 구간별 과정 (벌크 · SEI · 전하이동 · 확산) 으로 나누는 해석.
- **GITT**: 짧은 정전류 펄스 + 휴지로 전위 이완을 재서 Fick 법칙 간이식으로 D_Li 를 구한다. 입자 크기 · 면적 가정에 민감하다.
- **CI-NEB**: 시작 · 끝 상태 사이 경로를 이미지로 나눠 최소에너지 경로를 찾고, 최고 이미지를 안장점으로 끌어올려 장벽을 얻는 방법.
- **TOF-SIMS**: 이온빔으로 표면을 깎으며 2 차 이온 질량을 재서 깊이 방향 3D 분포를 얻는다. 정량은 어렵고 상대 비교용이다.
- **AFM 영률 (PeakForce 류)**: 탐침 압입 곡선에서 국부 유효 영률을 얻는다. 분말 · 다공 시료에서는 결정 영률보다 훨씬 낮게 나온다.
- **코인셀 내부압**: 2032 캔 · 스페이서 · 스프링이 셀 압착 높이에서 주는 적층압. 값은 부품과 압착에 따라 다르고 대개 보고되지 않는다.
