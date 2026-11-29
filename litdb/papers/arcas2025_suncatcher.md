<!-- digest (paper-level STANDALONE) · 2026-11-29 litdb-curator · 대피 세션 (claude/evac-2026-11-25) 에서 작성 — 공유 표 (INDEX · comparison · _curation) 는 메인 세션이 합친다.
     그림: 크롭 5 장 (그림 4 + 표 1) 중 그림 4 장 전부 실독. Fig. 1 은 도구가 '번호 공백' 으로 놓쳐 손 크롭 (벡터 XObject) ·
     Fig. 3 은 도구 크롭이 그림 제목을 잘라 다시 자름 (figures.json manual_crop 사유). Table 1 은 PDF 텍스트.
     Fig. 1 은 PDF 격자선 좌표로 보정한 픽셀 중심 · Fig. 4 는 PDF 벡터 마커 중심으로 판독.
     우주배터리 트랙 절차 3c — 아래 '우주 임무 관점' 절에서 V06 을 원문과 직접 대조. -->

# Towards a future space-based, highly scalable AI infrastructure system design — Agüera y Arcas et al. (*arXiv*:2511.19468v2, 2026 · Google)

> slug `arcas2025_suncatcher` · arXiv `2511.19468v2` [cs.DC] (v2 = **2026-06-17**, PDF 옆띠 표기) · Joule 판 DOI `10.1016/j.joule.2026.102678` (**기획 bib 값 — 이 PDF 안에는 없다 · 우리 미확인**) · type `system-design (궤도역학 수치 + 광링크 예산 + 양성자 조사 시험 + 발사비 학습곡선 · 소재·DFT 0)` · PDF `litdb/inbox/space_archive/arxiv_2511.19468_suncatcher.pdf` (18 pp = 본문 12 + 참고문헌 5 + SI 1) · digested `2026-11-29` · status ✅ · 태그 **[외부] · [우주]**
<!-- space: scenario=A · hyp=H6 · claim=V06,V30 -->

> elements: (없음 — 화학 · 소재 0 인 우주 데이터센터 시스템 설계 논문 · 원소 선언을 비워 토큰스캔을 끈다)
> methods: (없음 — 목록 기법 0 · 실제로 쓴 것은 궤도 ODE 적분 · 광링크 예산 · 양성자 조사 시험 · 학습곡선 — 본문 4 장)

> **저자**: Blaise Agüera y Arcas\* · Travis Beals\* · Maria Biggs\* · Jessica V. Bloom\* (교신) · Thomas Fischbacher\* · Konstantin Gromov\* · Urs Köster\* · Rishiraj Pravahan\* · James Manyika — 전원 **Google** (\* 공동 기여) · © 2026 Google
>
> **기여 (p.17)**: 구상 B.A.A. · 궤도역학 · 편대비행 T.F. · 방사선 시험 설계 · 수행 U.K. · R.P. · 발사비 J.V.B. · ISL 분석 K.G. · U.K. · 시스템 설계 개요 T.R.B. · M.B. · 총괄 J.M. · 감사 대상에 **Muon Space** (일반 논의 + 기술 · 경제 타당성 분석) 와 '시스템 · 열 설계' 조언 2 인 (Kenny Vassigh · Jerry Chiu)
>
> **판 (version)**: 이 PDF 는 **arXiv v2 저자판 (2026-06-17)** 이다 — 저널 서식 · DOI · 접수/게재일이 없다. arXiv 번호 2511 은 2025-11 투고를 뜻한다 (번호에서 읽은 것 · v1 은 안 봤다). v1 · Joule 판과 무엇이 다른지는 **원문에 없음**. 참고문헌 접속일이 2026-05-16 ~ 06-02 까지 있어 v2 는 2026 년 중반 개정판이다.
>
> **이름**: 'Project Suncatcher' 라는 이름은 PDF 안에 **0 회** 나온다 — slug · 기획이 쓰는 이름이다 (원문은 이 연구를 "moonshot" 이라고만 부른다).
>
> **이웃 문헌**: [14] BBC 기사 (궤도 · 달 데이터센터 계획) 와 [15] Starcloud 백서 "Why we should train AI in space" 를 **'monolithic' 우주 DC 구상**의 예로 인용한다 (p.2) — 같은 inbox 에 `starcloud_wp.pdf` 가 있다 (같은 문서인지 대조 안 함).

---

## 0. 이 digest 를 읽는 법 — 우주배터리 트랙의 읽기축

이 논문은 **배터리 논문이 아니다.** Google 이 '우주에 ML 데이터센터를 띄운다면' 의 첫 타당성 점검을 낸 시스템 설계 프리프린트다 — 광링크 · 편대 궤도역학 · TPU 방사선 시험 · 발사비 네 갈래를 판다. 우리 트랙에서 이 논문을 읽는 이유는 둘이다: **기획 시나리오 A (dawn-dusk SSO 지속 일조 LEO DC) 가 실제 공개 설계에서 무엇을 근거로 삼을 수 있나**, 그리고 기획 주장 **V06** 이 원문과 맞나.

> 🔑 **결론부터**: 원문은 **궤도 (dawn-dusk SSO) 와 방열 방식 (히트파이프 + 라디에이터) 은 말하고, 배터리 · 에너지 저장 · 일식은 한 마디도 안 한다** (18 쪽 전수 검색 0 회). 열관리는 '중요한 과제' 라는 정성 서술뿐이고 **온도 · 면적 · 열부하 수치는 0** 이다. 그래서 이 논문은 시나리오 A 의 **궤도 가정**은 받치지만 **배터리 요구조건은 아무것도 받치지 않는다** — '언급 없음' 은 '배터리 불필요' 의 근거가 아니다 (기획 등록부 V06 도 같은 말을 한다).
> V06 판정은 **지지** — 주장 본문 다섯 요소가 원문에 다 있고 '0 건' 은 우리 검색으로 재현된다. 단 등록부 다른 칸 넷에 단서가 붙는다 (아래 '우주 임무 관점' (c)).

> **본 digest 에서 실제로 본 그림 (2026-11-29)**: `Fig. 1` (손 크롭) · `Fig. 2` · `Fig. 3` (다시 자름) · `Fig. 4` — **4 장 중 4 장**.
> 안 본 것: `Table 1` (표는 PDF 텍스트가 정확 — p.11 텍스트에서 옮겼다). SI (p.18) 는 그림 없는 한 쪽 글이다.
> 그림에서만 읽은 값은 **`figure-read ≈`** 로 표시했다. `Fig. 1` · `Fig. 4` 는 그림이 벡터라 **PDF 격자선 좌표로 보정한 픽셀 중심** (`Fig. 1`) · **PDF 벡터 마커 중심** (`Fig. 4`) 으로 읽었다 — 눈대중보다 정확하지만 여전히 그림 판독값이다.
> **본문 서술과 어긋난 그림 2 건** (§10-⑤ · ⑥): `Fig. 3` 의 100–200 m 는 **직접** 이웃의 거리다 (본문은 'next-nearest' 라고 쓴다) · `Fig. 1` 의 24-way DWDM 점은 figure-read ≈6.4 Tbps 로 본문의 9.6 Tbps 와 안 맞는다. `Fig. 4` 에는 캡션이 말하지 않는 셋째 가격 계단이 보인다 (§10-⑦).

---

## 1. 한 줄 요약

태양광 위성 여러 대를 **수백 m 간격의 밀집 편대**로 묶고 **COTS DWDM 자유공간 광링크 (링크당 ~10 Tbps 목표)** 로 이어 TPU 클러스터처럼 쓰자는 구상이다 — 거리를 줄이면 수신 전력이 1/d² 로 늘어 상용 송수신기의 링크 예산이 닫히고, 더 가까우면 공간 다중화로 대역이 거리에 반비례해 커진다 (`Fig. 1`). 81 기 · 반경 1 km · 평균 고도 650 km 예시 클러스터는 J2 를 넣어도 **궤도당 두 번 모양을 바꾸며 이웃 간격 100–200 m 를 유지**하고 (`Fig. 2` · `Fig. 3`), **Trillium TPU 는 5 년 선량 (~750 rad(Si)) 의 20 배인 15 krad(Si) 까지 TID 기인 영구 고장이 없다** (HBM 만 2 krad(Si) 부터 이상). 발사비는 학습률 ~20 % 가 유지되면 **2035 년께 ≲$200/kg** 이고, 그때 위성 수명으로 나눈 발사비 (~$810/kW/y, Starlink v2 mini 대리) 가 **지상 DC 전기료 ($570–3,000/kW/y) 와 비슷해진다** (`Fig. 4` · `Table 1`).

⚠ **배터리 · 에너지 저장 · 일식은 원문 전체에 0 회** — 궤도는 'dawn-dusk SSO 로 near-continuous power generation' 이라고만 하고, 열관리는 정성 서술뿐이다 (아래 '우주 임무 관점').

---

## 2. 메타 / 동기 / 질문

| 항목 | 내용 |
|---|---|
| 무엇 | 태양광 위성 편대 + 자유공간 광 ISL + Google TPU 로 '우주 ML 데이터센터' 를 짓는 구상의 **첫 타당성 점검** ("moonshot", p.1–2) |
| 출발 논리 | 태양 출력 3.86×10²⁶ W = 인류 전력 생산의 100 조 배 이상 (p.1) · 특정 궤도의 태양전지는 거의 연속 일조 + 중위도 지상의 **최대 8 배** 연간 에너지 ([13] 인용, p.1) · 우주 태양광 발전은 '지상 송전' 이 늘 걸림돌 → **전력을 내리지 말고 연산을 올리자** (p.1) |
| 중간 목표 | 우주 시스템이 **지상 데이터센터와 대략 비슷한 성능**을 낼 수 있음을 보이는 것 (p.2) |
| 필요한 재료 (원문 목록, p.2) | power generation · 칩 간 고대역 저지연 통신 · radiation-tolerant compute · **thermal management system** · 지상국 데이터 링크 — ⚠ **에너지 저장 (배터리) 은 목록에 없다** |
| 설계 원칙 (p.2) | **질량 효율 최대** ('maximizing compute per kilogram to minimize launch costs') · 발사체 호환 · 우주쓰레기 회피 · 구조 타당성 |
| 이 논문이 실제로 판 것 (p.2) | ① ISL 대역 ② 밀집 편대의 역학 · 제어 ③ TPU 방사선 내성 ④ 미래 발사비 기준 경제성 |
| '논의만' 한 것 (p.2 · p.7) | 궤도상 신뢰성 · 수리 · 지상 고대역 통신 · **열관리** |
| 대안 비교 (p.2) | 'monolithic' 우주 DC (발사체보다 큰 단일 구조, [14] [15]) → 궤도 조립 · 충돌회피 · 구조 질량 문제 → **작은 위성의 배열 (모듈)** 로 테라와트 규모까지 |
| 다음 단계 (p.2) | 추가 분석 · 지상 시험 · **in-orbit prototype missions** — 파트너 · 일정 · 대수는 **원문에 없음** |
| 판 | arXiv v2 (2026-06-17) 저자판 · 프리프린트 형식 (심사판 여부 원문에 없음) |

---

## 3. 핵심 수치 총정리 ★

> 모든 행에 쪽을 단다. `figure-read ≈` = 그림에서 읽은 값 (본문 미명시). **우리 검산** = 논문 값만으로 우리가 다시 계산한 것.

### 3a. 시스템 구상 · 궤도 · 클러스터

| 항목 | 값 | 출처 | 비고 |
|---|---|---|---|
| 궤도 | **dawn-dusk, sun-synchronous LEO** ("We envision …") | p.2 §1.2 | 이유: near-continuous power generation · 높은 궤도보다 낮은 지연 · 발사비. 대가: 일부 지상 위치의 지연 증가 (p.2) |
| 규모 주장 | 테라와트급 연산이 dawn-dusk SSO 대역에 들어간다 | p.2 | 계산 없이 쓴 문장 (§10-④) |
| 예시 클러스터 | **81 기** · 평면 (모두 궤도면 안) · 정사각 격자 ('설명을 단순하게 하려고') | p.1 · p.3 · `Fig. 2` | "one possible configuration for an illustrative, planar 81-satellite constellation" |
| 평균 고도 | **650 km** | p.3 | 예시 클러스터의 'mean cluster altitude' |
| 클러스터 반경 R | **1 km** | p.1 · p.3 | 전체가 반경 R 구 안에 머문다 (p.4) |
| 이웃 거리 | 본문 '(approximately) 100 and 200 m' | p.3 · `Fig. 3` | figure-read: 직접 이웃 100 ↔ ≈200 m · 대각 ≈141 ↔ ≈283 m (§10-⑤) |
| 경계 타원 | '±R prograde, ±R/2 in altitude' (2:1) 가 회전 | p.4 | 2:1 축비는 궤도역학의 결과 (p.5) · 내부는 강체 회전이 아니다 |
| 모양 주기 | **궤도 1 회에 2 사이클** | p.4 | `Fig. 3` 각 곡선 주기 0.5 T_orbit (figure-read) |
| S1 고도 | T = 3T_orbit/12 에 apoapsis (h = a + R/2) · 9T_orbit/12 에 periapsis (h = a − R/2) | p.4 | 궤도 지름이 S0 와 같아 주기가 같다 (J2 등은 1차 보정) |
| 위성 수 스케일 | **N ~ R²** (최소 간격 고정) | p.5 | 그 이상은 비케플러 편대 (예: 전자기 편대 [19]) 가 필요 |
| 케플러 극한 | 자유낙하 편대는 한 궤도 뒤 **Δv 0** 으로 자기 복원 | p.4–5 | 점질량 중력 · 조석 · 항력 · 복사압 없음 가정 |
| 평면 외 운동 | 위성마다 궤도당 1 회 진동을 겹칠 수 있다 (ISL 확보 · 수동 안전) | p.5 | — |
| J2 보정 | 축비 **2:1.0037** → J2 표류 **< 3 m/s/yr per km** (기준궤도에서의 최대 거리당) | p.5 | 'simplistic numerical calculation' · 더 깊은 분석은 [20] 인용 → '단일 위성 정밀 위치유지 이상의 Δv 는 크지 않다' |
| 방사선 환경 | **~150 rad(Si)/yr** (10 mm Al 등가 차폐, SSO LEO) | p.5 | 투과 양성자 + GCR · 'industry-standard space radiation analysis tools [21]' (도구 이름 원문에 없음) |
| 우리 검산 (81 점) | T = 0 격자 간격 in-track 200 m × radial 100 m (`Fig. 3` figure-read) 를 1000 × 500 m 타원 안에 놓으면 **정확히 81 점** | — | 'square lattice' 를 2:1 로 누른 꼴로 읽힌다 (우리 재구성 · 원문은 배치 좌표를 안 준다) |

### 3b. 광 위성간 링크 (ISL) — `Fig. 1`

| 항목 | 값 | 출처 |
|---|---|---|
| 지상 TPU ICI | 칩당 수백 Gbps (광 Inter-Chip Interconnect) | p.2 |
| 상용 광 ISL | **1–100 Gbps** · 수천 km 용 | p.2 · p.8 |
| 필요 링크당 총대역 | **~10 Tbps** | p.2–3 |
| COTS DWDM 필요 수신 전력 | **수백 µW** (기존 장거리 ISL ~1 µW) | p.3 |
| 공간 다중화가 시작되는 거리 | **~5 km** (10 cm 망원경) | p.3 · p.9 |
| 2×2 배열 (5 cm × 4) | **1.25 km** | p.3 · `Fig. 1` |
| 4×4 배열 (2.5 cm × 16) | **0.32 km** | p.3 · `Fig. 1` |
| 벤치 시연 | **800 Gbps 단방향 (1.6 Tbps 양방향)** · 기성품 · 'short free-space path' | p.3 |
| 400G PM-16QAM · 100 GHz ITU 격자 | 24 채널 (C-band 절반) → **9.6 Tbps bidirectional** | p.9 |
| 75 GHz 격자 | 구경당 **12.8 Tbps** | p.9 |
| 수신 전력 | 채널당 ~−20 dBm → 24 채널 **≈0.24 mW** | p.9 |
| 지향 정밀도 | **~1.0 µrad** (공초점 a = 5 cm · d = 5 km · 빔 흔들림 ≤ 구경 반경 10 %) | p.9 |
| Friis 가정 (식 1) | P_T **5 W** (상용 EDFA) · G_t = G_r = **105.1 dB** (10 cm · 구경효율 ~80 %) · λ **1.55 µm** · L_other **−3 dB** | p.9 |
| 회절 발산각 | θ ≈ 1.22λ/D ≈ **18.9 µrad** | p.9 |
| 5,000 km LEO–LEO 링크 | 빔 반경 ≥ **95 m** · 수신 **1.6 µW** | p.9 |
| 근거리 (공초점) 링크 거리 | L = πa²/λ (a = 5 cm → **~5 km**) | p.9 |
| PPB | OOK **~71** · PM-16QAM **~196** (`Fig. 1` 범례 195.6) · Shannon–Hartley **~1.39** (= 2 ln 2, 범례 1.4) | p.9 |
| Starlink | **~100 Gbps** · **~5,400 km** 까지 | p.8 |
| NASA TBIRD | **200 Gbps** 지상–LEO (2023) | p.7 |
| `Fig. 1` ◆ (figure-read ≈, 픽셀 중심) | 4×4 MUX 0.32 km · 1.0×10⁵ Gbps / 2×2 MUX 1.25 km · 2.6×10⁴ / 24-way DWDM 300 km · 6.4×10³ / Starlink 5.0×10³ km · 100 / Mynaric Condor 7.5×10³ km · 2.5 | `Fig. 1` |
| `Fig. 1` 선 값 (figure-read ≈, 1,000 km) | PM-16QAM 1.6×10³ · OOK 4.4×10³ · Shannon–Hartley 2.2×10⁵ Gbps | `Fig. 1` |
| **우리 검산** | 식 (1) 에 위 가정을 넣으면 10⁴ km 수신 **0.40 µW** → 15.9 / 43.9 / 2.2×10³ Gbps (195.6 / 71 / 1.4 PPB) · 1,000 km 는 그 100 배 → `Fig. 1` 선과 **±2 % 일치** (픽셀 판독 대조) · 5,000 km 수신 1.6 µW (본문과 같음) · L = πa²/λ → a = 5 / 2.5 / 1.25 cm 에서 5.07 / 1.27 / 0.317 km (본문 ~5 · 1.25 · 0.32 km 와 같음) · 300 km 수신 0.44 mW 대 필요 0.24 mW → ≈2.7 dB 여유 | — |

### 3c. TPU 방사선 시험

| 항목 | 값 | 출처 |
|---|---|---|
| 대상 | **Google V6e Trillium Cloud TPU** + AMD host server | p.5 |
| 빔 | **67 MeV 양성자** · UC Davis Crocker Nuclear Laboratory 76-inch cyclotron · 8 cm 구경 (패키지 전체 균일 조사) · 2 pA (~2 rad/min) – 1 nA (1 krad/min) | p.5 · p.9 |
| 빔 경로 | 칩 아랫면에서 조사 — 섀시 (~1 mm Al) · 2 차 방열판 · PCB 를 지나 다이에 도달 · 방열판을 달아 **전출력 운전** | p.9 |
| 사거리 | 67 MeV 양성자 ≈ **18 mm Al · 6.5 mm Cu** (NIST PSTAR) → 다이 도달 스펙트럼은 단일 에너지가 아니고 2 차 입자 (중성자 · 감마) 섞임 · 도달은 gafchromic 필름으로 확인 | p.10 |
| 요구 TID (5 년) | **~750 rad(Si)** (= 5 × 150) | p.5 |
| HBM | **2 krad(Si)** 부터 스트레스 시험 불규칙 (요구의 '거의 3 배' — 우리 산수 2.7 배) | p.5 |
| 나머지 (end-to-end ML · compute) | 최대 시험 선량 **15 krad(Si) (칩 1 개)** 까지 정상 · **TID 기인 hard failure 0** | p.5–6 |
| SDC (코어 로직 · on-chip SRAM) | 일반 transformer 부하에서 **~1 event / 17 rad** → 궤도 150 rad(Si)/yr · 1 추론/s 가정 시 **~3 백만 추론당 1 회** | p.6 |
| SDC 특성 선량 | 부하에 따라 **14.4–20 rad/event** → σ ≈ **6–9×10⁻⁹ cm²/chip** | p.10 |
| HBM UECC (시험 정지) | **~44 rad/event** (203 events 평균) → σ ≈ **3×10⁻⁹ cm²/chip** | p.10 |
| TPU SEFI (시스템 크래시) | 칩당 **5 krad 에 1 회** → σ ≈ **2×10⁻¹¹ cm²/chip** | p.10 |
| host SEFI | **CPU 450 rad(Si) · RAM 400 rad(Si)** 당 1 회 | p.6 |
| 환산 | 1 rad ≈ **7.9×10⁶ protons/cm²** · σ ≈ 1.27×10⁻⁷ / D cm²/chip (D = event 당 선량, rad) | p.10 |
| HBM CECC | 펌웨어의 고정 문턱 때문에 신뢰성 있게 못 얻음 → CECC/UECC 비 못 정함 · UECC 플래그 없는 데이터 불일치 → **SoC 소프트 오류는 로직 · SRAM 의 SDC 가 지배** | p.10 |
| **우리 검산** | 150/17 = 8.8 events/yr ÷ 3.156×10⁷ 추론/yr → **3.6 백만 추론당 1** (본문 '~3 백만' 과 같은 자릿수) · 1.27×10⁻⁷/14.4 = 8.8×10⁻⁹ · /20 = 6.4×10⁻⁹ · /44 = 2.9×10⁻⁹ · /5000 = **2.5×10⁻¹¹** (본문 '≈2×10⁻¹¹' 은 약간 낮게 반올림) · 15,000/750 = 20 배 | — |

### 3d. 발사비 · 경제 — `Fig. 4` · `Table 1`

| 항목 | 값 | 출처 |
|---|---|---|
| 문턱으로 자주 인용되는 값 | **$200/kg** (SpaceX 등 — 발사가 더는 제한 요인이 아닌 지점) | p.6 [27–29] |
| 학습률 | **~20 %** (누적 발사 질량 2 배마다 $/kg 20 % 하락 · 전 기종) · 선택에 따라 **18–24 %** | p.6 · p.11 |
| 출발점 | Falcon Heavy 도입 (**~$1,800/kg · 누적 ~400 t**) | p.11 |
| Falcon 1 시절 | **≳$30,000/kg** (인플레 보정) | p.11 |
| <$200/kg (~2035) 에 필요한 것 | 누적 **~370,000 t** 추가 = Starship **~1,800 회** (200 t 기준) = **~180 회/년** | p.6 · p.11 |
| 발사율 −70 % (104,000 t, −72 %) | **~$300/kg** (2030 년대 중반) → Starlink v2 mini launched power price **~$1,200/kW/y** | p.6 · p.12 |
| Starship 4 원가 분석 | 재사용 없음 **~$460/kg** → 부품 10× 재사용 **≲$60/kg** → 100× **≲$15/kg** (LOX $200/t · LCH₄ ≲$700/t) · 정비비 15 % 민감도 **$38/kg** (100×) · 연료 바닥 **~$8/kg** | p.6–7 · p.11 |
| 고객가 | 10× 재사용 + 현 마진 최대 75 % 가정 → **<$250/kg** | p.7 |
| '현재' 발사가 (`Table 1` 기준) | **$3,600/kg** (Falcon 9 재사용형) | p.12 |
| 지상 DC 전력비 | $0.06–0.25/kWh · PUE ~1.09–1.4 → **$570–3,000/kW/y** | p.6 · p.12 |
| Starlink v2 mini 전력 추정 | 태양전지 **~105 m²** · 효율 22 % · 1.361 kW/m² · 충전율 90 % → **~28 kW/위성** (5 년 수명) | p.12 |
| launched power price 범위 | $200/kg 에서 **$810–7,500/kW/y** (위성 종류별 kg/kW 차이) | p.6 · p.12 |
| `Table 1` (PDF 텍스트) | Starlink v2 mini [opt.] 575 kg · 28 kW [est.] · 5 y → $14,700 / **$810** · Starlink v1 260 · 7 [est.] · 5 → $26,600 / $1,470 · OneWeb 150 · 0.8 · 5 → $135,800 / $7,500 · Iridium 860 · 2 · 12.5 → $124,600 / $6,900 ($/kW/y at $3,600/kg / $200/kg) | p.11 |
| `Fig. 4` (figure-read ≈, 벡터 마커) | Falcon 1: 0.16 · 0.35 t → $31k · Falcon 9: 5.5 t $9.8k · 15.5 t $9.3k · 30.5 t $7.6k · 57 t $7.5k → **106 t $3.7k** → 4.9×10³ t $3.0k · Falcon Heavy: **337 t $1.83k** → 4.9×10³ t $1.58k | `Fig. 4` |
| **우리 검산** | 400 t × 2^(ln 9 / ln 1.25) = **3.7×10⁵ t** (본문 ~370,000 t) · ÷ 200 t = 1,840 회 · $1,800 × 0.8^log₂(104,000/400) = **$300/kg** · 0.06 × 8,760 × 1.09 = $573 · 0.25 × 8,760 × 1.4 = $3,066 · 105 × 0.22 × 1.361 × 0.9 = 28.3 kW · `Table 1` 각 칸 = 질량 × 발사가 ÷ (전력 × 수명) 이 **±1.5 % 안에서 재현** (전력 반올림 차) · 10× 재사용 $60/kg ÷ (1 − 0.75) = $240/kg (<$250 과 맞음) | — |
| **우리 산수 (`Fig. 4` figure-read)** | 전 구간 (F1 첫 점 → FH 마지막, 14.9 배가) **≈18 %/배가** · 한 기종 안: F9 (≥106 t) **≈3.6 %** · FH **≈3.7 %/배가** — ~20 % 는 기종 교체 계단이 만든다 (§10-⑦) | — |

### 3e. 원문에 **수치가 없는** 것 — 우리 트랙에서 제일 중요한 칸

| 항목 | 원문 | 비고 |
|---|---|---|
| 배터리 화학계 · kWh · DoD · 사이클 · 온도창 · 질량 | **원문에 없음** (battery 0 회) | 배터리가 있는지 없는지도 말하지 않는다 |
| 에너지 저장 일반 | **원문에 없음** (storage 0 회) | 재료 목록 (p.2) 에 저장이 없다 |
| 일식 · 그림자 | **원문에 없음** (eclipse · shadow · umbra · penumbra · night 0 회) | 'near-continuous' (p.2) 만 |
| 위성 1 기의 전력 · 질량 · TPU 개수 | **원문에 없음** | 'size and number of TPUs per satellite determined by both economic and engineering considerations' (p.2) |
| 라디에이터 면적 · 열부하 · 운전 온도 | **원문에 없음** | 'operating at nominal temperatures' (p.2) — 값 · 대상 미정 |
| 경사각 · LTAN · 실제 시스템 고도 · 클러스터 수 | **원문에 없음** | 650 km 는 예시 클러스터 값 |
| 시제기 (파트너 · 일정 · 대수 · 궤도) | **원문에 없음** | 'in-orbit prototype missions' 한 구절 (p.2) |

---

## 4. 계산 · 시험 방법 ★ (DFT 0 — 템플릿의 DFT 칸은 전부 n/a)

- **code / functional / pseudo / k-points / ecut / supercell / DFT+U / AIMD / MLIP / 무질서 처리**: **n/a** — 원자 단위 계산이 없다. 이 논문의 '계산' 은 궤도 ODE 적분 · 광링크 예산 · 선량–단면적 환산 · 학습곡선 외삽이다.

### 4a. 궤도역학 (§4.1, p.8)
- **해석 출발점**: Hill–Clohessy–Wiltshire (HCW) 방정식 [46] (원궤도 기준 · 케플러 · 상대위치/속도 1차) → 일반화: Tschauner–Hempel (임의 이심률) [47] · Vinti 이론 (J2 포함) [48].
- **순서**: HCW 로 유망한 편대 패턴을 찾고 → 태양동기 클러스터 궤도에 맞추는 조정은 **섭동론**으로 → **수치 시뮬레이션**으로 확인. 섭동론과 수치는 서로 검증용으로도, 함께도 쓴다.
- **지배 섭동**: 이 고도에서 위성 간 차이를 만드는 첫째는 **지오포텐셜의 J2 항**, 그다음 **차등 대기항력** 가능성. 달 조석은 r_cluster/d_moon 같은 아주 작은 인자로 억제된다.
- **수치 정밀도**: 지름 ~10⁷ m 궤도를 cm 정밀도로 → 유효숫자 9 자리 이상 필요 · binary64 (16 자리 미만) 라 **고차 ODE 적분기** 필요 → **SciPy `solve_ivp` 의 8 차 Runge–Kutta `DOP853`**.
- **J2 보정**: 축비 2:1 → 2:1.0037 로 바꾸는 '단순 수치 계산' (p.5). 계산 세부 (적분 시간 · 초기조건) 는 원문에 없음.
- **SI (p.18)**: 편대 제어를 **역전파 (adjoint-state + reverse-mode AD)** 로 — 목적함수 = 전체 위성 운동상태의 ODE 적분 결과 · 제어 = 조정 가능한 파라미터 (학습 모델 포함 가능) · JAX 로 구현을 단순화 · 고차 미분 ('differentiable programming'). 결과 수치는 없다 — 방향 제시뿐.

### 4b. 광링크 예산 (§4.2, p.8–9)
- 광자 제한 링크의 데이터율 ∝ 수신 신호 전력 (변조별 **PPB 고정** 가정).
- **원거리**: Friis 식 (1) P_R = P_T · G_T · G_R · (λ/4πd)² · L_other → P_r ∝ 1/d². `Fig. 1` 의 세 선이 이것.
- **근거리 (공초점)**: 빔 허리가 두 송수신기 가운데 → L = πa²/λ. 최소 구경은 거리의 제곱근에 비례 → 고정 면적에 더 많은 독립 링크를 넣을 수 있어 **총대역 ∝ 1/거리** (공간 다중화).
- 상용 400G PM-16QAM 송수신기 · C/L-band · coherent 검출이 인접 빔 혼선을 자연히 걸러준다 (p.3).
- PPB: OOK ~71 ([51] APD 직접검출) · PM-16QAM ~196 ([50] 데이터시트) · Shannon–Hartley 무한대역 산탄잡음 한계 2 ln 2 ≈ 1.39.

### 4c. TPU 방사선 시험 (§4.3, p.9–10)
- **시설 · 빔**: 위 3c. **시험 대상**: 표준 TPU 시스템 (방열판 장착 · 전출력).
- **소프트웨어**: ① HBM 메모리 스트레스 (여러 읽기/쓰기 패턴 · **오류를 기록하고 계속**) ② 텐서 연산 유닛 위주 compute 시험 (HBM 트래픽 최소) ③ transformer 를 돌리는 **end-to-end ML** — ②③ 은 **첫 유의 오류에서 정지** (선량–고장 문턱용).
- **해석**: 시설 빔 특성 + 선량 측정 → 단면적 σ ≈ 1.27×10⁻⁷/D.
- 시험 칩 수 · 반복 수 · 오차막대: **원문에 없음**. 최대 15 krad(Si) 는 '칩 1 개' 에 대한 값.

### 4d. 발사비 분석 (§4.4, p.10–12)
- 두 방법: ① **학습곡선 외삽** (공개 SpaceX 가격 · 질량) ② **Starship 4 공개 사양 + 재사용 목표로 원가** (Raptor 3 공개 사양 · 정비비 ~1 % [66] · 실패율은 Falcon 9 자료에서 외삽).
- **포괄적 경제성 분석이 아니라고 스스로 못박는다** (p.6 · p.10). 인프라 · 건물 비용과 칩 비용은 빼고 (지상 · 우주 공통이라) **발사비 대 전력비**만 견준다 (p.12).
- 지표 = **launched power price ($/kW/y)** = 위성 질량 × 발사가 ÷ (전력 × 수명). 대리 위성: Starlink v2 mini · v1 · OneWeb · Iridium NEXT (`Table 1`).

### 4e. Post-processing ★
- **무엇**: ODE 적분 궤적 → 상대위치 패널 (`Fig. 2`) · 이웃 거리 시계열 (`Fig. 3`) / Friis 링크 예산 → 대역–거리 로그–로그 (`Fig. 1`) / 빔 선량 → 단면적 환산 (p.10) / 가격–누적질량 로그–로그 + 학습률 (`Fig. 4`) / launched power price 표 (`Table 1`).
- **도구**: SciPy `solve_ivp` (DOP853) · NIST PSTAR (사거리) · gafchromic 필름 (빔 도달 확인) · '업계 표준 우주 방사선 분석 도구' [21] (이름 원문에 없음) · 그림은 matplotlib 꼴 (`Fig. 1`–`Fig. 3`, 우리 관찰) 과 스프레드시트 차트 꼴 (`Fig. 4`, 우리 관찰).
- **기록 방식**: 원자료 · 코드 공개 언급 **없음** (데이터 가용성 절 없음).

---

## 5. 결과 — 섹션별 상세 (그림 실독 포함)

### 5.1 동기 (§1.1, p.1)
- 생성형 AI 로 연산 수요 폭증. 효율도 크게 늘었지만 (예: Gemini 질의당 에너지 **1 년에 33 배 감소** [2]) 제품 성장이 더 빨라 DC 전력 수요가 급증. Google 은 새 발전 (원자력 · 핵융합 · 지열 [3–5]) 에 투자 중.
- AI 를 '범용 기술 (전기 · 증기기관급)' 로 보면 연산 · 에너지 수요는 계속 큰다 → **태양을 더 직접 쓰는 것이 장기적으로 최선일 것**.
- 우주 태양광 발전은 1941 년 Asimov 단편 'Reason' 이래의 아이디어 · 장점은 연속 일조 + 최대 8 배 연간 에너지 · 난점은 지상 송전 → **전력 대신 연산을 우주에** · 부수 효과로 지상 자원 (땅 · 물) 부담 감소.

### 5.2 시스템 설계 개요 (§1.2, p.2) ★ 우리 트랙의 핵심 쪽
- '대부분의 AI 연산이 우주에서' 라는 먼 미래에서 거꾸로 → 중간 목표 = **지상 DC 와 대략 비슷한 성능**.
- 재료 목록 · 질량 효율 원칙 (2 절 표).
- **TPU 를 태양광 위성 별자리에 싣는다** · 위성당 TPU 크기 · 개수는 경제 · 공학으로 정한다 (값 없음).
- **"We envision launching the satellites into dawn-dusk, sun-synchronous low-Earth orbit (LEO) to enable near-continuous power generation with lower latency and launch costs than higher orbits."**
- 위성은 가깝게 날며 FSO ISL 로 통신 · **ML 기반 비행제어 모델**이 근접 비행과 충돌회피를 유지.
- 지상 통신: 결국 광링크가 필요하지만 **파일럿은 무선으로 충분** (대기 간섭 문제 회피).
- **"Maintaining a dawn-dusk orbit will increase latency to some ground locations, but is advantageous for maximizing power."**
- **"Cooling would be achieved through a thermal system of heat pipes and radiators while operating at nominal temperatures."** ← 열 설계에 대한 원문 서술의 거의 전부. 'nominal temperatures' 의 값 · 대상은 없다.
- monolithic 대안 비판 → 작은 위성 배열 → 테라와트까지 확장 · 'dawn-dusk SSO 대역에 들어간다'.
- 이 논문의 집중 4 과제 / 논의만 할 과제 / 다음 단계 (시제기) — 2 절 표.

### 5.3 광 위성간 링크 — `Fig. 1` ★
- **문제**: 대규모 ML 클러스터의 망 요구 (지상 TPU 는 DC 망 + 광 ICI 칩당 수백 Gbps) ≫ 상용 광 ISL (1–100 Gbps).
- **해법**: 링크당 ~10 Tbps 는 **지상 DC 용 COTS DWDM 적외선 송수신기**로 가능하다 — 단 수신 전력이 수백 µW 필요 (기존 장거리 ISL 의 ~1 µW 대비). Fresnel 한계 밖에서 수신 전력 ∝ 1/d² 이므로 **위성 간 거리를 확 줄이면 (수백 km 이하) 링크 예산이 닫힌다**.
- 더 가까우면 (~5 km 이하, 10 cm 망원경) **공간 다중화** — 작은 빔 점 덕에 송수신기 배열 사이에 독립 빔 여러 개, 각자 별도 DWDM 스트림. 10 cm 총구경을 5 cm 2×2 (1.25 km) 또는 2.5 cm 4×4 (0.32 km) 로 채운다 → 총대역 ∝ 병렬 링크 수 → **대역 ∝ 1/거리**. Google Palomar 광 회선 교환기 [18] 의 병렬 공간 스트림과 유비.
- **벤치 시연**: 기성품으로 짧은 자유공간 경로에서 **800 Gbps 단방향 (1.6 Tbps 양방향)**.
- **`Fig. 1` 실독**: 제목 'Bandwidth vs. Distance for a 5W, 10cm Telescope ISL'. x = 거리 (km) 로그 (≈0.2 ~ 1.5×10⁴) · y = 대역 (Gbps) 로그 (10⁰–10⁶). **기울기 −2 (1/d²) 직선 3 개** = 파랑 195.6 PPB (PM-16QAM) · 주황 71 PPB (OOK) · 초록 1.4 PPB (Shannon–Hartley) — 같은 거리에서 PPB 비만큼 평행이동 (figure-read 1,000 km: 1.6×10³ / 4.4×10³ / 2.2×10⁵ Gbps). 검은 ◆ 5 개: **오른쪽 아래 (상용)** Starlink ≈5.0×10³ km · ≈100 Gbps (파랑 · 주황 선 사이 = 이 모델로도 한계 근처) · Mynaric Condor ≈7.5×10³ km · ≈2.5 Gbps (선 한참 아래) · **왼쪽 위 (제안)** 24-way DWDM ≈300 km · ≈6.4×10³ Gbps (파랑 선 바로 아래) · 2×2 MUX ≈1.25 km · ≈2.6×10⁴ · 4×4 MUX ≈0.32 km · ≈1.0×10⁵ Gbps (선들은 이 거리에서 그림 밖 10⁶ 위 — 캡션대로 여기서는 수신 전력이 아니라 **부구경의 결상 분해능**이 한계).
- **우리 검산** (3b): 식 (1) 이 세 선을 ±2 % 로 재현한다 → 그림의 선은 본문 가정 그대로의 계산값이다. 2×2 · 4×4 ◆ 는 DWDM ◆ 의 정확히 4 · 16 배다 (figure-read) — 'DWDM 구경 하나를 n² 개로 쪼갠다' 는 서술과 맞는다. 다만 DWDM ◆ 의 절대값 (≈6.4 Tbps) 은 본문 9.6 Tbps 와 안 맞는다 (§10-⑥).

### 5.4 편대 궤도역학 — `Fig. 2` · `Fig. 3` ★
- 이 설계는 규모가 크고, 통신 요구 때문에 **기존 어떤 별자리보다 훨씬 밀집한 편대**가 필요하다. 제약: 안정된 최근접 이웃 집합 유지 · 지연 최소 · **태양 노출 최대 (maximizing solar exposure)** · ISL 성능.
- **예시**: 평면 81 기 (모두 궤도면 안) · 평균 고도 650 km · 정사각 격자 (육각보다 설명이 쉬워서) · R = 1 km · 이웃 간격 ~100–200 m. '제약이 바뀌면 최적 구조도 바뀐다'.
- **`Fig. 2` 실독**: 12 패널 (T = 0, 1, …, 11 · T_orbit/12), 비회전 좌표, 축 ±1000 m (모든 거리 m). 가로 = t = 0 에서 S0 의 −in-track 방향, 세로 = t = 0 의 천정 방향. **굵은 점선 원 = 반경 1000 m (R) 구 단면** · **점선 타원 = 1000 × 500 m (2:1) 경계** — 패널마다 30° 씩 돌아 T = 6 에 원래 자세 (180° 대칭이라 모양은 반 궤도마다 반복) · 연파랑 점 = 81 기 · **빨강 = 기준 S0 (중심)** · **자홍 = 8 이웃** · **짙은 파랑 = S1** (t = 0 에 in-track 으로 가장 먼 위성) 과 그 궤적 = **지름 ≈500 m 작은 점선 원** (figure-read, x ≈ −1000 … −500 m) · 짧은 화살표 = 지구 중심 방향 (T = 0 아래 → T = 3 오른쪽 → T = 6 위 → T = 9 왼쪽, 한 궤도에 한 바퀴). S1 은 T = 0 · 6 에 (−1000, 0) · T = 3 · 9 에 (≈−500, 0) — T = 3 에는 지구 반대쪽 (고도 +R/2, apoapsis) · T = 9 에는 지구 쪽 (고도 −R/2, periapsis) 이라 본문 서술 (p.4) 과 맞는다.
- **`Fig. 3` 실독**: 제목 'Evolution of distances to 8 nearest-neighbors over one orbit' · x = T/T_orbit (0–1) · y = 거리 (m, ≈90–295). 반대편 이웃끼리 거리가 같아 **곡선 4 개**: ① 직접 이웃 두 개 — 100 ↔ ≈200 m 를 반위상으로 오간다 (최대 figure-read ≈198–201 m) ② 대각 이웃 두 개 — ≈141 ↔ ≈283 m (최대 ≈282–284 m) · 네 곡선 모두 **T/T_orbit = 0 · 0.25 · 0.5 · 0.75 · 1 에서 ≈224 m** 로 만난다 (= √(100² + 200²) = 223.6 m, 우리 산수) · 각 곡선 주기 **0.5 T_orbit** (본문 '궤도당 2 사이클' 과 맞음) · 최댓값이 봉우리마다 ≈1–3 m 다르다 = J2 의 작은 변형으로 읽힌다 (캡션 'Newtonian Gravity and Earth's J2-term').
- **우리 읽기 (`Fig. 1` × `Fig. 3`)**: 8 이웃의 최대 거리 ≈283 m (figure-read) 는 4×4 공간 다중화 한계 0.32 km 안이다 — 클러스터 간격이 '모든 이웃과 4×4 링크가 되는 거리' 로 맞춰져 있다. 원문은 이 연결을 명시하지 않는다.
- **동역학 서술 (p.4–5)**: 케플러라면 자유낙하 편대가 한 궤도 뒤 Δv 0 으로 자기 복원 · 평면이 싫으면 궤도당 1 회 평면 외 진동을 겹친다 · 2:1 은 궤도역학의 결과 · **N ~ R²** · 그 이상 (클러스터 단면적 대비 태양광 포획 면적 비 개선) 은 비케플러 편대가 필요하고 **위성 사이에서 방출 폐열 (rejected heat) 적외선이 서로 가리는 것**을 신경 써야 한다 · J2 (태양동기 유지에 '이용') 로 모양이 조금 변형 → 축비 2:1.0037 로 표류 < 3 m/s/yr per km · 정밀 분석 [20] 로 보아 **단일 위성 정밀 위치유지 이상의 Δv 는 크지 않을 것**.

### 5.5 TPU 방사선 시험 (§2.3 p.5–6 · §4.3 p.9–10)
- COTS 는 우주에서 점점 쓰인다 (예: 화성 Ingenuity [22]) — 그러나 **최첨단 공정 · 큰 다이 · 높은 FLOPS** 의 ML 가속기는 새 영역. **이 종류 장치의 첫 공개 방사선 시험 결과**라고 주장한다.
- 환경: 목표 SSO LEO · 상당한 차폐 (예: 10 mm Al 등가) → 투과 양성자 + GCR → ~150 rad(Si)/yr.
- 메커니즘 두 갈래: **TID** (절연층에 전하 누적 → 열화) · **SEE** (고에너지 입자 하나가 만든 전자–정공 궤적 → 순간 고장). 감도는 공정 노드 · 셀 라이브러리에 따라 다르고 역사적으로 줄어 왔지만 **5 nm 노드 이후로는 그 경향이 안 맞는다** [25].
- 요구: 5 년 TID ~750 rad(Si) 생존 + SEE 는 ECC 등으로 관리 가능한 수준. 탐지 안 된 비트 반전은 **SDC (silent data corruption)** 로 학습에 특히 문제 · SDC 는 방사선 말고도 생긴다 [26].
- 결과: HBM 이 TID 에 가장 민감 (2 krad(Si) 부터 불규칙) · 나머지는 15 krad(Si) (칩 1 개) 까지 정상 · TID 기인 hard failure 없음 · SEE 는 코어 로직 · SRAM 의 SDC 가 주 · 추론에는 수용 가능, **학습에 대한 영향과 시스템 수준 완화책은 추가 연구 필요** · host 의 SEFI (크래시 · 재부팅) 는 CPU 450 · RAM 400 rad(Si) 당 1 회.

### 5.6 발사비 — `Fig. 4` · `Table 1` ★
- 대규모 우주 태양광을 막아 온 것은 늘 발사비 [11]. 포괄 분석은 아니지만 **'발사비가 더는 걸림돌이 아닐 만큼 떨어질 길이 있다'** 를 보이는 것이 목적.
- 결론 줄기: $200/kg 이면 Starlink v2 급 launched power price ~$810/kW/y (넓게 보면 $810–7,500) ↔ 지상 DC 전력비 $570–3,000/kW/y → **위성 수명으로 나눈 발사비가 kW 당 지상 전기료와 비슷**.
- 학습곡선: SpaceX 가격 · 질량 (Falcon 1 → Falcon Heavy) → ~20 % · 유지되면 (Starship ~180 회/년) ~2035 <$200/kg — **Starship 목표보다는 한참 아래** · 발사율 −70 % 여도 ~$300/kg · 태양전지가 수십 년 ~20 % 를 유지한 선례 [33] · 조선 · 항공우주 선례 [58] · 비-SpaceX 대규모 별자리 수요가 필요 [59] [60] — 우주 ML 이 그 수요가 될 수 있다.
- Starship 4 원가: 3d 표. 'Raptor 3 공개 사양만 쓴 보수적 가정' · 'Falcon 9 자료로 Starship 추세를 잡는 함정도 인정'.
- 출발점 선택 이유: 신형 발사체 도입가는 '근본 경제의 변곡점' 이라 — 미래 가격 예측이 아니라 '근본 경제가 이론상 허용하는 수준' 의 합리적 평가라고 쓴다 (p.11).
- **`Fig. 4` 실독** (벡터 마커 중심): x = 누적 발사 질량 (t) 로그 (≈0.1 ~ 5×10³) · y = $/kg 로그 (1,000–40,000) · 범례 Falcon 1 (파랑) · Falcon 9 (빨강) · Falcon Heavy (노랑). Falcon 1 두 점 ≈$31k (≈0.16 · 0.35 t). Falcon 9 은 ≈5.5 t 에서 ≈$9.8k · $9.5k (겹친 두 점) → 15.5 t $9.3k → 30.5 t $7.6k → 57 t $7.5k → **≈106 t 에서 ≈$3.7k 로 반토막** → 이후 완만히 4.9×10³ t $3.0k. Falcon Heavy 는 ≈337 t $1.83k (= 본문 '~$1,800/kg · ~400 t') → 4.9×10³ t $1.58k. **Falcon 9 과 Falcon Heavy 가 같은 누적 질량 지점에 나란히 찍힌다** (x = 전 기종 누적 · y = 그때 기종별 최저가) — 같은 시점 FH/F9 ≈0.52 (337 t 에서, 우리 산수).
- `Table 1`: 3d 표 (PDF 텍스트). 극단적으로 넓은 범위 ($810–7,500) 는 위성 프로그램마다 용도 · 최적화 우선순위 → kg/kW 가 달라서.

### 5.7 논의 (§3, p.7) — 열관리 · 신뢰성 · 지상 통신 · 통합 설계
- 이 결과는 **첫 이정표**이고 다음은 우주에서 시스템 일부를 시험하는 것 (Waymo · 양자컴퓨팅처럼 이정표 방식). 다음 우주 실험 이정표에는 **열관리 · 고대역 지상 통신 · 궤도상 신뢰성 · 수리 전략**도 들어가야 한다.
- **열관리 (원문 그대로)**: *"Effective thermal management is a critical optimization challenge for power-dense TPUs operating in a vacuum. Advanced thermal interface materials and heat transport mechanisms, preferably passive to maximize reliability, are essential to efficiently move large heat loads from the chips to dedicated radiator surfaces."* — 수치 없음.
- **신뢰성**: 지상에서는 고장 TPU 를 기술자가 교체 (싸고 쉽다) — 우주에선 불가 → **가장 단순한 해법은 여분 (redundant provisioning)** · 망 고장 허용을 높이는 연구 (예: 통신을 줄인 분산 학습 [41]).
- **지상 광통신**: 대기 난류 · 고속 상대운동 오차 · 정밀 빔 추적이 과제 · 현 선두 NASA TBIRD 200 Gbps (2023).
- **통합 설계**: 지금까지는 '비교적 관습적인 · 분리된' 연산 탑재체 · 위성 버스 · **열 라디에이터** · 태양전지 설계를 가정 · 연료 가격 바닥 때문에 **질량을 줄일 유인은 늘 남는다** → 대량생산 산업처럼 (SoC) **연산 · 라디에이터 · 전력 통합 설계**로 갈 것 · 신경 세포 자동자 [45] 같은 연산 기판까지 언급.
- ⚠ 이 절에도 **전력 저장 · 배터리 · 일식 운전은 없다** — '전력 설계' 는 태양전지 · 통합 전력 설계라는 말뿐.

### 5.8 SI (p.18)
- 임무 요구 (Δv 등) 의 상한은 단순화 모델의 보수적 추정으로 얻는다 · 제어 모델에는 위치 · 자세 정보, 예측 가능한 가속 (지구 불규칙 중력 · 태양 · 달 조석) 모델, 잡음성 가속 (우주기상 의존 항력) 모델이 필수 — **모델에 빠진 가속은 모두 예기치 않은 표류 → Δv 증가**.
- 역전파 기반 편대 제어 (4a). 수치 결과는 없다.

---

## 6. 논증 흐름 종합 — 어디가 두껍고 어디가 비었나

```
태양 = 최대 에너지원 (p.1)
  └─ 전력을 내리지 말고 연산을 올린다 → 태양광 위성 별자리 + TPU (p.2)
       ├─ [두꺼움] 칩 간 대역 → 밀집 편대 + COTS DWDM + 공간 다중화 (Fig. 1 · 식 1 · 벤치 800 Gbps)
       ├─ [두꺼움] 밀집 편대가 궤도에서 버티나 → 81 기 · R 1 km · J2 · DOP853 (Fig. 2 · Fig. 3)
       ├─ [두꺼움] COTS TPU 가 방사선을 버티나 → 67 MeV 양성자 · 15 krad(Si) · SDC 단면적
       ├─ [두꺼움] 돈이 되나 → 학습곡선 · Starship 원가 · launched power price (Fig. 4 · Table 1)
       ├─ [얇음]   열관리 → 히트파이프 + 라디에이터 · passive 선호 (정성 2 문단 · 수치 0)
       ├─ [얇음]   신뢰성 · 수리 → 여분 · 고장 허용 학습 (정성)
       ├─ [얇음]   지상 통신 → 파일럿은 무선 · 광은 과제 (정성)
       └─ [없음]   에너지 저장 · 일식 운전 · 위성 사양 (전력 · 질량 · TPU 수) · 셀/부품 온도
```

- 이 논문의 주장은 '**구성 요소마다 근본적인 막힘은 없어 보인다**' 수준이다 — 시스템 전체의 질량 · 전력 · 열 수지를 닫은 설계가 아니다. 저자 스스로 '첫 이정표' · '포괄적 경제성 분석 아님' 이라고 그었다.
- 우리 트랙에 걸리는 셋 (배터리 · 일식 · 열) 은 전부 **[얇음] 또는 [없음]** 칸에 있다.

---

## 우주 임무 관점

> 정의는 기획 원문 `kb/projects/space_battery/v3_1_final/knowledge/` — 가설 `00_RESEARCH_CHARTER.md` §3 · 시나리오 `02_MISSION_SYSTEM_MODEL.md` §1 · 계산 게이트 `03_DOE_AND_COMPUTE_GATES.md` §3. 기획 원문은 고치지 않았다.
> 판정은 **이 PDF (arXiv v2) 를 직접 본 것만** 쓴다. 기획 주장의 상태 (VERIFIED 등) 는 기획이 매긴 것이고 우리 판정이 아니다.
> 읽기 목록 주석 값: `scenario=A,B · hyp=H6 · claim=V06` (목록 그대로 · 이견은 (e)).

### (a) 어디에 걸리나 — 시나리오 · 가설 · 계산 게이트

| 축 | 기획 정의 (요약) | 원문으로 본 연결 | 우리 판단 |
|---|---|---|---|
| **시나리오 A** | 지속 일조 근접 LEO DC (Dawn-Dusk SSO) · 배터리 = 피크 셰이빙 · 기동 · 짧은 계절성 식 · 저온 노출 낮음 | **궤도 선택이 정확히 A** — 'dawn-dusk, sun-synchronous LEO … near-continuous power generation' (p.2) | **궤도만 일치.** A 의 배터리 역할 · 식 길이 · 저온 노출은 **원문에 없음** |
| **시나리오 B** | 주기적 일식 LEO DC (30–36 분 식) · 식 중 연산 유지 또는 스로틀링 | 원문은 B 를 **다루지 않는다** — dawn-dusk 를 고른 이유 (near-continuous power) 가 곧 B 를 피한 것 · 식 운전 · 스로틀링 0 | **반사실 (대조) 로만** 걸린다 |
| **H6** | 넓은 온도 허용범위 → 특정 임무의 열관리 질량 · 에너지 순절감 (ΔA_rad · ρ_rad + Δm_PPR + Δm_heater − Δm_restraint − Δm_cell-pack) | **전제 (질량 = 돈) 는 원문이 강하게 말한다**: 'maximizing compute per kilogram to minimize launch costs' (p.2) · 'the floor on fuel price means that there will always be an incentive to minimize mass' (p.7) · $/kg · launched power price (p.12). 그러나 H6 의 **항 하나도 수치가 없다** (라디에이터 면적 · 히터 · 배터리 팩 · 구속장치 질량 0) | **전제만 지지 · 검증 자료 없음** |
| K0 (DFT) · K1–K2 (MLIP) · K3 (DEM/FEM) | LPSCl 구조 · 계면 / 온도 의존 물성 / 비등온 접촉 손실 | 원문에 소재 · 셀 · 온도 · 압력 입력 **0** | **넣을 경계조건 없음** |
| K5 (PKA 방사선, 장기) | 일반 MLIP 금지 · ZBL · 전자 정지능 · 조사 실험 검증 | 원문의 선량은 **Si 전자소자 TID** (150 rad(Si)/yr · 10 mm Al 등가) · 양성자만 | 전지 소재 PKA 입력으로 **그대로 쓰지 않는다** (입자 스펙트럼 · 손상 기구가 다르다) |

### (b) 기획 주장 등록부 V06 행 — 기획이 이 논문으로 주장한 것 (`05_CLAIM_REGISTER.csv` 7 행, 원문 그대로)

| 칸 | 기획이 적은 것 |
|---|---|
| topic | Google Project Suncatcher |
| existing_claim | "650 km Dawn-Dusk SSO, 81기 클러스터, Trillium TPU, arXiv:2511.19468 본문 내 battery/eclipse 0건" |
| actual_source | "Agüera y Arcas et al., arXiv:2511.19468v2 (pdfs/arxiv_2511.19468_suncatcher.pdf)" |
| page_fig_table_section | "p.2, p.3, p.7 (전체 18쪽 전수 검색)" |
| actual_test_conditions | "650 km SSO, 1 km 클러스터, 히트파이프+라디에이터, 67 MeV 양성자 15 krad(Si) TPU 시험" |
| what_source_supports | "해당 18쪽 PDF에서 battery/eclipse/shadow 0건, 650 km 및 방열 설계 원문 직접 확인" |
| validity_of_prior_interpretation | "PDF 내 미언급이 '배터리 불필요' 또는 '실제 위성에 배터리 없음'을 증명하지는 않음" |
| contradictory_evidence | "2026.10 Planet Labs 시제기 및 2029 New Glenn 실물 위성의 배터리 사양은 비공개(NR)" |
| revision_recommendation | "'arXiv v2 본문 내 배터리 미기재' 사실만 VERIFIED; 프로젝트 전체 배터리 스펙은 UNVERIFIED/NR 유지" |
| verification_status | VERIFIED (기획 판정) |

### (c) 원문 대조 판정 — V06

**요소별** (우리가 PDF 를 직접 본 것만):

| 요소 | 원문 | 쪽 · 그림 | 판정 |
|---|---|---|---|
| 650 km | "an illustrative, planar 81-satellite constellation—all placed in the orbital plane, at a mean cluster altitude of 650 km" | p.3 §2.2 · `Fig. 2` | **지지** — 단 '예시 클러스터의 평균 고도'. 시스템 고도로 못박은 문장은 없다 |
| Dawn-Dusk SSO | "We envision launching the satellites into dawn-dusk, sun-synchronous low-Earth orbit (LEO) to enable near-continuous power generation …" · "Maintaining a dawn-dusk orbit will increase latency to some ground locations, but is advantageous for maximizing power." · J2 "would be exploited to keep satellites in a sun-synchronous orbit" | p.2 §1.2 · p.5 §2.2 | **지지** — 'envision' (구상) 이다. '650 km' 와 'dawn-dusk' 를 한 문장에 묶은 곳은 없다 (p.2 + p.3 의 조합) · 'SSO' 약어는 원문에 0 회 |
| 81 기 클러스터 | 초록 "an 81-satellite cluster of 1 km radius" · "one possible configuration for an illustrative, planar 81-satellite constellation" | p.1 · p.3 · `Fig. 2` | **지지** — 'illustrative' · 'evolving constraints could change the optimal architecture' |
| Trillium TPU | 초록 "Trillium TPUs are radiation tested." · "Google's V6e Trillium Cloud TPU with its associated AMD host server were tested using a 67 MeV proton beam" | p.1 · p.5 §2.3 · p.9 §4.3 | **지지** — 방사선 시험 대상 칩으로. 비행 위성에 Trillium 을 싣는다는 문장은 없다 (p.2 는 'Google TPU' 일반) |
| battery / eclipse 0 건 | 우리 전수 검색 — pdftotext 18 쪽 전문 (본문 · 참고문헌 · SI · 벡터 그림 글자, 그림 4 장은 모두 벡터라 글자가 추출된다): **battery 0 · eclipse 0 · shadow 0 · umbra/penumbra 0 · night 0 · storage 0** · 그림 4 장도 눈으로 봄 | 전 쪽 | **지지 (재현)** |

**종합 판정: 지지** — V06 주장 본문의 다섯 요소가 원문에 다 있고, '0 건' 은 우리 검색으로 재현된다.

**등록부 다른 칸에 붙는 단서 넷** (메인 세션이 `our_check` 에 옮길 때 같이):
1. **contradictory_evidence 칸의 'Planet Labs 시제기 (2026.10) · New Glenn (2029)' — 원문에 없음.** Planet Labs 0 · New Glenn 0 · 2027 · 2029 0 · 'Suncatcher' 0 회. 원문의 시제기 언급은 "in-orbit prototype missions" 한 구절 (p.2) 뿐이고 파트너 · 날짜 · 대수가 없다. 그 칸의 출처는 이 PDF 밖이다 (우리 미확인).
2. **actual_test_conditions 칸의 '히트파이프+라디에이터' 는 시험 조건이 아니라 설계 문장이다** ("Cooling would be achieved through …", p.2). 원문에 열 시험은 없다 — 방사선 시험의 방열판은 빔 시험에서 전출력 운전을 하려고 단 장착물이다 (p.9).
3. **page_fig_table_section 'p.2, p.3, p.7' 은 궤도 · 열 부분의 쪽이다** — TPU 부분은 p.1 · p.5–6 · p.9–10 (67 MeV 는 p.5 · p.9 · 15 krad(Si) 는 p.5–6).
4. **what_source_supports 의 '방열 설계 원문 직접 확인'** — 원문의 방열 '설계' 는 한 문장 (p.2) + 정성 논의 한 문단 (p.7) 뿐이고 면적 · 열부하 · 온도 수치는 0 이다. '방열 설계가 확인됐다' 가 아니라 '방열 방식이 언급됐다' 로 읽어야 한다.

### 배터리 · 일식 · 열관리 · 궤도 — 원문이 말하는 것 / 말하지 않는 것

| 주제 | 원문이 말하는 것 (쪽) | 원문에 없음 |
|---|---|---|
| **배터리 · 에너지 저장** | **없다 — 0 회.** 재료 목록 (p.2) 에도 power generation 만 있고 저장은 없다 · 'solar-powered satellites' (p.2) | 화학계 · kWh · DoD · 사이클 수 · 온도창 · 질량 · **배터리 유무 자체** · 식 중 운전 · 피크 셰이빙 · 안전모드 전력 · BMS |
| **일식** | 'near-continuous power generation' (p.2) · 'solar panels in certain orbits are exposed to nearly continuous sunshine, and receive up to 8× more solar energy per year than a panel located on Earth at mid-latitude' (p.1, [13] 인용 일반 서술) — 'near / nearly' 가 100 % 가 아님을 함의할 뿐 | 식 계절 · 식 길이 · 연간 식 횟수 · 일조율 · 위성 간 상호 그림자. 제약 목록에 'maximizing solar exposure' (p.3) 만 있다. ⚠ 기획 시나리오 A 의 '짧은 계절성 식 10–25 분' 은 **기획 수치**다 — 이 논문에서 오지 않았다 |
| **열관리** | 'thermal management system' 이 필수 재료 (p.2) · **'Cooling would be achieved through a thermal system of heat pipes and radiators while operating at nominal temperatures'** (p.2) · 'critical optimization challenge for power-dense TPUs operating in a vacuum … thermal interface materials and heat transport mechanisms, preferably passive … to dedicated radiator surfaces' (p.7) · 지금은 '관습적 · 분리된 … thermal radiator' 가정 → 미래엔 연산 · 라디에이터 · 전력 통합 (p.7) · 비케플러 편대라면 'occlusion of outgoing rejected heat IR radiation between satellites' 주의 (p.5) · 감사에 '시스템 · 열 설계' 조언 (p.17) | 'nominal temperatures' 의 **값 · 대상** · 라디에이터 면적 · 열부하 (W) · 칩 · 위성 전력 · 셀 온도 · 외부 환경 온도 · 열 시험 · 클러스터 안 라디에이터 시야 인자 |
| **궤도** | **dawn-dusk SSO LEO 구상** (p.2) · 이유 (전력 · 지연 · 발사비) 와 대가 (일부 지상 지연) (p.2) · 테라와트가 dawn-dusk SSO 대역에 들어간다 (p.2, 계산 없음) · J2 로 태양동기 유지 (궤도면이 1 년에 1 회전, p.5) · 예시 클러스터 650 km · R 1 km · 81 기 (p.3) · 환경 선량 ~150 rad(Si)/yr (10 mm Al 등가, p.5) | 경사각 · LTAN · 실제 시스템 고도 · 클러스터 수 · 전체 위성 수 · 항력 수치 · 쓰레기 분석 (회피는 설계 고려로만 언급, p.2) · 시제기 궤도 |
| (참고) 전력 수치 | Starlink v2 mini ~28 kW (태양전지 ~105 m² · 22 % · 1.361 kW/m² · 90 %) 등 **비교용 대리 위성** 값 (p.12 · `Table 1`) | **Suncatcher 위성 자체의 전력 · 질량 · TPU 수** — '경제 · 공학으로 정한다' (p.2) 뿐 |

> 🔑 **우리 해석 (원문 아님 · 표시해 둔다)**: dawn-dusk SSO 에서 궤도면은 대략 태양–지구 선에 수직이라, 궤도면 안에 놓인 평면 클러스터 (p.3) 는 태양을 정면으로 본다 — 'maximizing solar exposure' 제약과 결이 맞는다. 원문은 이 기하를 **명시하지 않는다**. 같은 이유로 '위성끼리 서로 그늘지지 않는다' 도 원문 서술이 아니다.

### (d) 셀 온도 대 외부 환경 온도 (기획 원칙 2) · 우리 계산으로 이을 것
- **원문은 둘 다 주지 않는다.** 'nominal temperatures' (p.2) 는 무엇의 온도인지도 · 값도 없다 — 셀 온도로도 외부 환경 온도로도 읽지 않는다. 시나리오 A 의 배터리 온도 가정은 이 논문에 기댈 수 없다.
- **K0 · K1–K2 · K3**: 넣을 입력이 없다 (셀 온도창 · 열사이클 폭 · DoD · 적층압 0). 이 논문이 우리 계산 쪽에 주는 것은 **H6 를 돈으로 바꾸는 식 하나**다 — launched power price = 질량 × 발사가 ÷ (전력 × 수명) (p.12 · `Table 1`) 이므로 배터리 · 열관리 질량 변화 Δm 은 **Δm × ($/kg) ÷ (P × 수명)** 만큼 $/kW/y 를 바꾼다. 곱셈은 기획 쪽에서 한다 (기획 수치와 섞지 않으려고 여기서 하지 않는다).
- **K5**: TPU 선량은 Si 소자의 TID 다 — 전지 소재 PKA 계산의 입력이 아니다.

### (e) 이견 · 메인 세션에 넘길 것
- 주석은 목록 값 그대로 뒀다 (`scenario=A,B · hyp=H6 · claim=V06`). **이견 둘**:
  ① **시나리오 B 는 반사실로만 걸린다** — 원문이 B 를 다루지 않는다. A 단독이 더 정확하다고 본다 (바꿀지는 사용자 · 목록만 고치면 된다).
  ② **V30 (상업 ODC 배터리 사양 미공개 · UNVERIFIED/NR)** 의 Suncatcher 몫이 이 digest 로 재현된다 — claim 에 V30 을 더할지 검토 권고 (더하면 주석도 같이 바꾼다).
- **`our_check` 제안 문장**: "2026-11-29 digest 원문 대조 (arXiv v2 · 18 pp): V06 **지지** — 650 km · dawn-dusk SSO · 81 기 · Trillium · battery/eclipse 0 건 모두 원문 확인 (0 건은 storage · shadow · night 까지 재현). 단서: 650 km · 81 기는 '예시' 클러스터 값 · Trillium 은 방사선 시험 칩 · 반대증거 칸의 Planet Labs · New Glenn 은 원문에 없음 · '히트파이프+라디에이터' 는 시험이 아니라 설계 문장 · 열 수치 0."
- ⚠ 목록 항목의 `slug` 가 아직 `null` 이라 이 digest 의 space 주석은 시험 (`test_digest_space_marks_agree_with_list`) 에서 '목록 밖' 으로 걸린다 — 메인 세션이 `slug: "arcas2025_suncatcher"` 를 채우면 풀린다.

---

## 7. 우리 DFT 대비 (comp1 / modelc) — 비교할 값 없음

| 항목 | 이 논문 | 우리 | 차이 / 이유 |
|---|---|---|---|
| 이온전도 (축 A) | n/a | — | 소재 · 전해질 0 |
| 산화 안정 (축 B) | n/a | — | 같음 |
| 기계 물성 (축 C) | n/a | — | 같음 |
| 전자구조 (축 D) | n/a | — | 같음 |

→ `comparison_vs_ours.md` 에 넣을 것 **없음**. 이 논문의 숫자 (선량 · $/kg · Gbps) 는 우리 db 어느 값과도 같은 양이 아니다.

---

## 8. 적용 인사이트 (우주배터리 트랙)

- ① **시나리오 A 의 배터리 요구는 공개 설계에서 가져올 수 없다** — 이 논문이 Suncatcher 의 공개 기술 문서인데 저장 · 일식 · 열 수치가 0 이다. 기획이 쓸 수 있는 것은 물리 모델 + 명시 가정이고, 그것을 '공개 사양' 처럼 적지 않는다 (V30 의 NR 원칙과 같은 결론).
- ② **H6 의 경제적 무게는 발사가에 비례한다** — launched power price 식에서 같은 Δm 의 값어치는 $/kg 에 정비례한다. 이 논문 자신의 두 값으로 보면 2035 전망 ≲$200/kg 은 현재 $3,600/kg 의 **약 1/18** (우리 산수: 200/3,600 = 0.056) — 발사가 이 논문 전망대로 내려가면 '넓은 온도창으로 열관리 질량을 줄인다' 는 이득의 달러 값도 같은 비율로 준다. 반대로 원문은 '연료가 바닥이라 질량을 줄일 유인은 늘 남는다' (p.7) 고 본다. H6 를 경제 논리로 세울 때 **어느 발사가 시점에서 셈하는지** 를 먼저 박아야 한다.
- ③ **열 설계의 결**: 원문은 '신뢰성을 위해 passive 열수송 선호' (p.7) 를 적는다 — 히터 · 능동 열제어를 줄이는 쪽 (넓은 온도창) 과 방향은 같다. 하지만 배터리 온도에 대한 말은 없으니 근거로는 못 쓴다.
- ④ **방사선의 첫 약점은 메모리였다** (HBM 2 krad(Si)) — 셀 감시 · BMS 전자부품도 COTS 라면 같은 질문이 생긴다 (우리 해석 · 원문에 BMS 없음 · 장기 트랙 Phase 5 몫).
- ⑤ **다음에 읽을 것**: 같은 inbox 의 Turyshev 두 편 (`arxiv_2604.27197` · `arxiv_2608.27499`) · `arxiv_2606.26150_hot_ai_cold_space` · `starcloud_wp` — 배터리 · 일식 · 열을 **수치로** 다루는지 보고 기획 V 번호와 대조.

---

## 9. Figure set ★

| Fig | 내용 (무엇을 보여주나 · 실독) | 우리 활용 |
|---|---|---|
| 1 | ISL 대역 대 거리 (5 W · 10 cm 망원경), 로그–로그. x 거리 (km) ≈0.2–1.5×10⁴ · y 대역 (Gbps) 10⁰–10⁶. 기울기 −2 직선 3 개 = 식 (1) 의 1/d² 한계 (PM-16QAM 195.6 · OOK 71 · Shannon–Hartley 1.4 PPB). ◆ 5 개 figure-read ≈ 4×4 MUX 0.32 km · 1.0×10⁵ Gbps / 2×2 MUX 1.25 km · 2.6×10⁴ / 24-way DWDM 300 km · 6.4×10³ / Starlink 5.0×10³ km · 100 / Mynaric Condor 7.5×10³ km · 2.5. 우리 검산: 식 (1) 이 선을 ±2 % 로 재현 | 배터리와 무관. '밀집 편대 = 대역 문제의 해법' 이라는 출발점 — 클러스터 간격 (`Fig. 3`) 이 왜 수백 m 인지 설명. DWDM ◆ 값은 본문과 어긋난다 (§10-⑥) |
| 2 | 81 기 클러스터의 한 궤도 (T = 0 … 11 · T_orbit/12, 12 패널, 비회전 좌표, ±1000 m). 점선 원 = 반경 1 km 구 · 점선 타원 = 1000 × 500 m (2:1) 경계 (30°/패널 회전) · 빨강 S0 · 자홍 8 이웃 · 짙은 파랑 S1 과 그 궤적 (지름 ≈500 m 작은 원, figure-read) · 화살표 = 지구 중심 방향 (궤도당 한 바퀴) | 궤도 기하 확인용 — 평면 클러스터가 궤도면 안에 놓인다 (원문). 일식 · 그림자 정보는 없다 |
| 3 | S0 와 8 이웃 거리 (m) 대 T/T_orbit. 곡선 4 개: 직접 이웃 100 ↔ ≈200 m (반위상 두 개) · 대각 ≈141 ↔ ≈283 m · T/T_orbit = 0 · 0.25 · 0.5 · 0.75 · 1 에서 모두 ≈224 m 교차 · 주기 0.5 T_orbit (figure-read) | 이웃 최대 거리 ≈283 m < 4×4 MUX 0.32 km (`Fig. 1`) — 우리 읽기. 본문 'next-nearest 100–200 m' 와 어긋남 (§10-⑤) · 배터리와 무관 |
| 4 | SpaceX $/kg (인플레 보정 최저가) 대 누적 발사 질량 (t), 로그–로그. Falcon 1 ≈0.16 · 0.35 t · ≈$31k / Falcon 9 ≈5.5 t $9.8k → 57 t $7.5k → **106 t $3.7k** → 4.9×10³ t $3.0k / Falcon Heavy 337 t $1.83k → 4.9×10³ t $1.58k (figure-read, 벡터 마커) | H6 를 돈으로 바꾸는 $/kg 의 근거 그림. 우리 산수: 전 구간 ≈18 %/배가 · 한 기종 안 ≈3.6–3.7 %/배가 (§10-⑦) |
| Table 1 | 위성별 launched power price ($/kW/y at $3,600 · $200/kg) — Starlink v2 mini 575 kg · 28 kW (추정) · 5 y · $14,700 · $810 / Starlink v1 260 · 7 · 5 · $26,600 · $1,470 / OneWeb 150 · 0.8 · 5 · $135,800 · $7,500 / Iridium 860 · 2 · 12.5 · $124,600 · $6,900 (PDF 텍스트) | ⛔ **비교용 대리 위성 값 — Suncatcher 위성 사양이 아니다.** 질량 × $/kg ÷ (전력 × 수명) 꼴 = H6 의 환율 식 ('우주 임무 관점' (d)) |

---

## 10. 비판 — 이 논문의 약한 곳 ★

- ① **에너지 저장 · 일식이 통째로 빠졌다.** 재료 목록 (p.2) 에 power generation 은 있고 저장은 없다 · 'near-continuous' 를 정량하지 않는다 (식 계절 · 길이 0). 시스템 설계라면서 전원계의 절반 (저장 · 식 운전 · 안전모드) 을 안 다뤘다 — 이것은 '필요 없다' 가 아니라 '**안 다뤘다**' 다.
- ② **열관리는 '중요하다' 만 있다.** p.2 에서 'also discussed in this paper' 라고 했지만 실제 논의는 p.7 한 문단이다. 고밀도 TPU 의 방열은 위성 질량을 좌우할 가능성이 큰 항인데 면적 · 열부하 · 온도가 하나도 없다 · 'nominal temperatures' 는 정의되지 않았다.
- ③ **위성 사양이 없다** — 전력 · 질량 · TPU 수 · 라디에이터 면적 0. 그래서 '지상 DC 와 대략 비슷한 성능' 이라는 중간 목표를 이 논문 안에서는 점검할 수 없다. 전력 수치는 전부 Starlink 등 **대리 위성** 값이다.
- ④ **궤도 수치는 예시다.** 650 km · 81 기는 'illustrative' · '테라와트가 dawn-dusk SSO 대역에 들어간다' (p.2) 는 계산 없이 쓴 주장이다 · 경사각 · LTAN · 항력 · 쓰레기 (회피를 설계 고려라고 해 놓고 분석 0).
- ⑤ **`Fig. 3` 대 본문 (그림이 본문과 어긋남)**: 본문은 *"distance between next-nearest-neighbor satellites oscillating between (approximately) 100 and 200 m"* (p.3) 인데, 그림에서 100–200 m 는 **직접** 이웃이고 **대각 (next-nearest)** 이웃은 ≈141–283 m 다 (figure-read). 용어를 잘못 썼거나 직접 이웃을 뜻했을 것 — 어느 쪽이든 링크 최대 거리는 ≈283 m 로 읽어야 한다.
- ⑥ **`Fig. 1` 대 본문 (작은 흠)**: 24-way DWDM ◆ 는 ≈6.4 Tbps 에 찍혀 있다 (figure-read · 격자선 보정 픽셀 중심) — 본문 '24 channels … 9.6 Tbps bidirectional' (p.9) 과도, 그 절반 4.8 Tbps 와도 안 맞는다. 2×2 · 4×4 ◆ 는 정확히 그 4 · 16 배다 (≈2.55×10⁴ · ≈1.02×10⁵). 무엇을 찍었는지 (순 데이터율 · 채널 수) 원문에 없음. 결론에는 영향이 없다.
- ⑦ **`Fig. 4` 의 ~20 % 는 기종 교체 계단이 만든다 (우리 산수, figure-read)**: F1 첫 점 → FH 마지막 (14.9 배가) 은 ≈18 %/배가로 논문 18–24 % 와 맞는다. 그러나 **한 기종 안의 기울기는 F9 (≥106 t) ≈3.6 % · FH ≈3.7 %/배가**뿐이다. ~20 % 는 F1 → F9 · F9 안의 반토막 (≈57 → ≈106 t, ≈$7.5k → ≈$3.7k) · 같은 시점 F9 → FH (×≈0.52) 계단에서 나온다. 따라서 '20 % 유지 → 2035 ≲$200/kg' 은 **Starship 급 계단이 또 온다는 가정**이다 — 논문도 'technological discontinuity inherent in switching to Starship' (p.6) 과 출발점 민감성 (p.11) 을 인정한다. 캡션은 계단 둘 (F9 · FH 도입) 만 말하는데 그림에는 **F9 안의 셋째 계단**이 보인다 (원인 원문에 없음). 또 `Fig. 4` 의 최신 F9 최저가 ≈$3.0k 와 `Table 1` 의 '현재' $3,600/kg 은 기준이 다르다 (인플레 보정 최저가 대 공시가) — 원문은 그 차이를 설명하지 않는다.
- ⑧ **방사선 시험의 범위**: 67 MeV 양성자 하나 (실제로는 방열판 · PCB 를 지나 퍼진 스펙트럼 + 2 차 입자 — 논문 스스로 적음, p.10) · **GCR 중이온 SEE 시험 없음** (환경이 '양성자 + GCR' 이라 하면서) · 15 krad(Si) 는 '칩 1 개' · 시험 칩 수 · 통계 원문에 없음 · HBM CECC 못 얻음 · 학습 중 SEE 영향은 '추가 연구 필요'.
- ⑨ **경제 비교가 좁다**: 발사비 대 지상 전기료만 — 칩 · 인프라 · 지상국 · 운영 · 고장 대비 여분 (redundant provisioning 은 질량을 늘린다, p.7) · 수명 말기 처리는 빠졌다. 논문도 'not intended as a comprehensive economic feasibility study' (p.10) 라고 쓴다.
- ⑩ **ISL 시연은 지상 벤치다**: 800 Gbps 단방향 · 'short free-space path' · 우주 · 지향 · 진동 조건 없음 — 목표 ~10 Tbps/링크의 약 1/12.
- ⑪ **이해관계 (사실 서술)**: 저자 전원 Google · 자사 TPU · 자사 구상 ('moonshot').
- ⑫ **프리프린트 (arXiv v2)** — 심사판 (기획 bib 의 Joule 판) 과 같은 내용인지 미확인.

---

## 11. 인용 가능 문장 (영문 초안 · 랩 표기 *arXiv*:2511.19468 (2025) — v2 를 봤다는 것은 본문이나 각주에 적는다)

- "Google's system-design preprint for a space-based AI infrastructure specifies a dawn–dusk sun-synchronous low-Earth orbit for near-continuous power generation and a heat-pipe/radiator thermal system, but it gives no information on energy storage, eclipse operation, or battery requirements."
- "Proton irradiation (67 MeV) of a Trillium TPU showed no hard failures attributable to total ionizing dose up to 15 krad(Si), against an estimated 5-year dose of ~750 rad(Si) behind ~10 mm Al-equivalent shielding; HBM irregularities appeared from 2 krad(Si)."
- "A learning-curve extrapolation of SpaceX pricing suggests ≲$200/kg to LEO by the mid-2030s, at which point launch cost amortized over satellite life (~$810/kW/y for a Starlink-v2-mini-class satellite) would be comparable to terrestrial data-center power spend ($570–3,000/kW/y)."
- ⛔ **쓰지 말 문장**: "Suncatcher satellites do not need batteries." · "Suncatcher flies Trillium TPUs." · "Each Suncatcher satellite generates 28 kW." · "The Suncatcher orbit is a 650 km dawn–dusk SSO." (예시 클러스터 값) · "Suncatcher's thermal design has been verified."

---

## 12. 주의 / 한계 (인용 규율)

- 문헌 수치는 소환값이다 — 우리 db 절대값과 섞지 않는다 (애초에 같은 양이 없다).
- 'battery 0 회' 는 **'arXiv v2 18 쪽 안에 없다'** 까지만이다. 프로젝트 · 시제기 · Joule 판 · 블로그의 배터리 정보는 이 digest 범위 밖이다.
- **기획 수치** (시나리오 A 의 식 10–25 분 · 방열판 면적 · 팩 질량 등) 는 기획의 1차 모델 값이다 — 이 논문 값이 아니고, 여기서 이 논문 값과 곱하지 않았다.
- Trillium = 방사선 시험 칩 · 650 km / 81 기 = 예시 클러스터 · 28 kW = Starlink 대리값.
- `figure-read ≈` 값은 그림 판독이다 — 본문 명시값처럼 인용하지 않는다.
- 셀 온도 대 외부 환경 온도: 원문에 둘 다 없다 — 'nominal temperatures' 를 어느 쪽으로도 읽지 않는다.
- 이 세션에서 arXiv API (export.arxiv.org) 는 프록시 403 으로 막혀 v1 · v2 이력 · journal-ref 를 확인하지 못했다 — 판 정보는 PDF 옆띠와 기획 bib 만 근거다.

---

## 13. 기법 용어 미니사전

| 용어 | 뜻 (이 논문에서) |
|---|---|
| **dawn-dusk SSO** | 태양동기궤도 중 궤도면이 낮/밤 경계 (명암경계선) 를 따라가는 것 — 위성이 늘 새벽/황혼 위를 지나 일조가 거의 끊기지 않는다. 지구 편평도 (J2) 로 궤도면이 1 년에 1 회전하도록 경사각을 고른다 (p.5) |
| **LEO** | 저궤도 (이 논문 예시 650 km) |
| **J2** | 지구 편평도에서 오는 중력장의 첫 보정항. 궤도면 세차를 만들어 태양동기를 가능하게 하고, 편대 모양을 조금 비튼다 |
| **HCW 방정식** | 원궤도 기준 위성 주위의 상대운동 1 차 방정식 — 자유 상대궤도가 in-track : radial = 2 : 1 타원이 되는 이유 |
| **Tschauner–Hempel · Vinti** | HCW 의 일반화 (임의 이심률 · J2 포함) |
| **Δv (delta-v)** | 궤도 유지 · 기동에 드는 속도 변화 총량 = 연료 요구의 척도 |
| **편대비행 (formation flight)** | 위성 여러 대가 정해진 상대 배치를 유지하며 나는 것 |
| **DOP853** | 8 차 Runge–Kutta (Dormand–Prince) ODE 적분기 — SciPy `solve_ivp` |
| **adjoint · reverse-mode AD** | ODE 적분을 거쳐 목적함수 기울기를 역전파하는 방법 (SI · JAX) |
| **FSO / OISL** | 자유공간 광통신 / 광 위성간 링크 |
| **DWDM** | 고밀도 파장분할 다중화 — 파장마다 별도 데이터 채널 (100 GHz 격자 · C-band 절반 = 24 채널) |
| **PM-16QAM · OOK** | 편광 다중 16 진 직교진폭 변조 (coherent) · 온-오프 변조 (직접검출) |
| **PPB (photons per bit)** | 1 비트에 필요한 광자 수 — 작을수록 같은 수신 전력으로 대역이 크다 (Shannon–Hartley 한계 2 ln 2 ≈ 1.39) |
| **Friis 식** | 원거리 수신 전력 = 송신 전력 × 안테나 이득 × (λ/4πd)² × 손실 → 1/d² |
| **Fresnel 한계 · 공초점 링크** | 그보다 가까우면 빔이 거의 안 퍼지는 근거리 — L = πa²/λ |
| **공간 다중화 (spatial MUX)** | 한 구경을 작은 부구경 n × n 으로 나눠 독립 빔 n² 개를 쏘는 것 |
| **EDFA** | 어븀 첨가 광섬유 증폭기 (송신 5 W 가정) |
| **TID** | 총이온화선량 — 절연층 전하 누적 → 서서히 열화 (단위 rad(Si) = Si 에 흡수된 선량) |
| **SEE · SEU · SDC** | 단일사건효과 · 비트 반전 · 탐지 안 된 데이터 오염 |
| **SEFI** | 단일사건 기능 중단 — 크래시 · 재부팅 |
| **UECC · CECC** | 정정 불가 · 정정된 ECC 메모리 오류 |
| **단면적 σ** | 사건 하나가 일어나는 데 필요한 입자 플루언스의 역수 (cm²/chip) |
| **NIST PSTAR** | 양성자 저지능 · 사거리 표 |
| **gafchromic 필름** | 빔 도달 · 분포를 보는 방사선 감응 필름 |
| **HBM · SRAM · SoC** | 고대역 메모리 (적층) · 칩 내 정적 메모리 · 시스템온칩 |
| **학습률 (learning rate, 학습곡선)** | 누적 생산 (여기선 누적 발사 질량) 이 2 배가 될 때마다 단가가 떨어지는 비율 (Wright 의 법칙) |
| **launched power price** | 위성 질량 × 발사가 ÷ (위성 전력 × 수명) — $/kW/y |
| **PUE** | DC 총 전력 ÷ IT 전력 (1.09–1.4) |
| **monolithic 우주 DC** | 발사체보다 큰 단일 구조물을 궤도에서 조립하는 구상 (이 논문의 대안 비교 대상) |
