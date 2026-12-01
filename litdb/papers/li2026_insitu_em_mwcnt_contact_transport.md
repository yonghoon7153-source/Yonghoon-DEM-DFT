<!-- digest 2026-12-01 · Claude API (litdb-curator 절차) — API 한 번 호출 · 파일 · 명령 · 인터넷 없음. 공유 파일 (INDEX · comparison_vs_ours · properties · talks) · git 은 메인 세션이 한다.
     그림 크롭 4 장 (본문 그림 4 · 표 0 · SI 없음) · 모두 실행기 (tools/litdb/extract_figures.py) 크롭 · 손 크롭 없음 · 다시 자름 없음.
     첨부로 본 그림 (4/4): fig_1 (Fig. 1a–f) · fig_2 (Fig. 2a–i) · fig_3 (Fig. 3a–c) · fig_4 (Fig. 4a–e). 정량 패널 (Fig. 1d · 1f · 2g · 2h · 2i · 3a) 은 모두 크롭 화면에서 가장 가까운 두 눈금 사이를 보간해 판독했다.
     안 본 그림: 없음. 쪽 그림 (document 블록) 은 본문 글자 대조 (비저항 '7.49 × 10⁴ Ω m' · 참고문헌 권 · 쪽 · 연도) 에만 썼다.
     쪽 표기: 'p.N' = 인쇄 쪽 025311-N (N = 1–7) = PDF 쪽 N+1. PDF p.1 = AIP 다운로드 표지 (인쇄 쪽 번호 없음 · 'Articles You May Be Interested In' · 광고 · 내려받은 날 '01 December 2026 11:25:52') — 내용 없음.
     우리 값은 싣지 않는다 — [D] 기준선 (argyrodite DFT · comp1 / modelc) 에는 탄소 접합 · 전자 전도 값이 없다. -->

# Electrical transport across contacting multiwalled carbon nanotubes revealed by in situ electron microscopy — Li et al. (*AIP Advances* **2026**, 16, 025311)

> slug `li2026_insitu_em_mwcnt_contact_transport` · DOI `10.1063/5.0313118` · type `exp (in situ SEM 나노조작 + 2 단자 DC I–U + TEM 관찰 · 모형 · 계산 0)` · PDF `litdb/inbox/rint_junction_20261201/3. Electrical transport across contacting multiwalled carbon nanotubes revealed by in situ electron microscopy.pdf` (8 쪽 = AIP 표지 1 + 본문 025311-1 – 025311-7) · SI 없음 · digested `2026-12-01` · status ✅
> elements: C
> methods: — (해당 없음 — 목록 기법 0 · 실험 = in situ SEM 나노조작 · EBID 고정 · 2 단자 DC I–U · TEM 구조 관찰 · 원자 단위 계산 0)
> 작성: Claude API (모델 claude-opus-5-5 · 추론 xhigh) · 2026-12-01 · 메인 세션 대조 2026-12-01 (독립 조수가 원문 PDF · SI 와 대조 · 뜻이 바뀌는 오류 0 · 고친 곳 = 배치 README)

> **저자**: Dawei Li (1) · Koji Takahashi (1, 2) · Qin-Yi Li\* (1, 2) — 1 = Department of Aeronautics and Astronautics, Kyushu University, 744 Motooka, Fukuoka 819-0395, Japan · 2 = International Institute for Carbon-Neutral Energy Research (WPI-I2CNER), Kyushu University, 744 Motooka, Fukuoka 819-0395, Japan. 교신 = Qin-Yi Li (qinyi.li@aero.kyushu-u.ac.jp) (p.1).
> 접수 2025-12-21 · 채택 2026-01-08 · 온라인 2026-02-05 (p.1) · CC BY 4.0 (p.1) · 자료 = '교신 저자에게 합당한 요청 시' (p.6) · 자금: JST FOREST Program (JPMJFR212M) · JSPS KAKENHI (JP23K26053 · JP24H00293 · JP24K22932) (p.6) · 이해충돌 없음 (p.6).
> 기여 (p.6): D. Li = Data curation · Formal analysis · Investigation · Writing original draft (lead), Methodology (equal) · K. Takahashi = Funding acquisition (equal), Writing review & editing (equal) · Q.-Y. Li = Conceptualization · Supervision · Validation · Writing review & editing (lead), Funding acquisition · Methodology (equal).
> Jeff Sakamoto 는 저자에도 참고문헌에도 없다.
> **계보**: 같은 그룹의 열 수송 선행 연구 — [10] *Commun. Mater.* 5, 86 (2024) · [32] *Int. J. Heat Mass Transfer* 233, 126047 (2024) (in situ 전자현미경으로 CNT 사이 계면 열저항을 잼 · 제목에 'two orders of magnitude variations across diverse morphologies') · [20] *Appl. Phys. Lett.* 120, 043104 (2022) · [30] *Int. J. Heat Mass Transfer* 198, 123418 (2022). 이 편은 같은 '조작기 + 전극' 틀을 **전기 수송**으로 옮긴 것이다.
> 🎤 관련 발표: 이 실행에서는 `litdb/talks/*` 를 볼 수 없다 — 인입 대기열 대조는 메인 세션이 한다.

---

## 0. 읽는 목적 — 이 논문에서 가져올 것

읽는 목적 (실행 목록): **Rint ② 탄소 섬유 접합 저항** (황화물 전고체 복합 양극 · VGCF + SDCP + PTFE · 복셀 유한체적 전도도에 접합 저항 R_j · 긴 접촉 = 길이 비례 접합). 물을 것은 이 논문의 접합 · 접촉 저항 모델 (식 · 매개변수 값과 출처) · 크기 (값 · 단위 · 조건) · 접촉 길이 의존 · 망 규모 전도도 스케일링이다.

**미리 결론** — 이 논문은 **모형 논문이 아니다.** 단일 MWCNT 한 쌍의 **교차 (crossing) 접합 하나**에 대해 R_c 를 **Ω 단위 숫자 6 개** (+ 열린 회로 1 건) 로 준다. 식은 직렬 분해 하나뿐이고, 접촉 길이 의존과 망 스케일링은 **원문에 없다.**

| # | 질문 | 원문이 주는 것 | 값 표지 · 위치 |
|---|---|---|---|
| Q1 | 접합 · 접촉 저항 **모델 (식)** | **직렬 분해식 하나뿐**: "Rtot = Rp + R1D-1+Rc + R1D-2 + Re" (p.2). R_c 는 빼서 얻는다: R_c = R_tot − R_1D-1 − R_1D-2 (R_p · R_e 는 무시). R_1D 는 '비저항 × 전도 길이 / 단면' 으로 정했다는 **말**만 있다 ("Taking into account the electrical conduction length of each sample in the contact morphology", p.2). 그 식과 단면 정의 (속 찬 원기둥인지 껍질인지) 는 인쇄되지 않았다. 터널링 모형 (Simmons 등) · 접촉 역학 (Hertz · JKR) · 면적 의존식 · 전압 · 온도 의존 모형은 **원문에 없음**. 저자 해석은 정성적이다: 국소 결함 · 곡률 · 표면 비정질 탄소가 R_c 를 정한다. | [인쇄] p.2 식 · Fig. 1b 회로 · p.4 |
| Q2 | 모델 **매개변수 값과 출처** | R_p ≈ 10 Ω · R_e < 1 Ω (측정값 · 무시) [인쇄 p.2]. MWCNT-2 전도 구간 R = 1.1 × 10⁴ Ω · 길이 12.3 μm · 지름 164 nm [인쇄 p.4 · Fig. 1f 글자]. MWCNT-1 지름 214 nm [인쇄 p.4] · 비저항은 MWCNT-2 와 **같다고 가정** [인쇄 p.4]. 비저항 인쇄값 7.49 × 10⁴ Ω m [인쇄 p.4] 는 같은 쪽의 R · L · d 로 다시 세면 1.89 × 10⁻⁵ Ω m [카드 산술] 가 되어 맞지 않는다 — **원문 내부 불일치** (§14 ①). 모든 값이 이 논문의 자체 측정이고 문헌 소환값은 0 이다. | §3a |
| Q3 | **크기** (값 · 단위 · 조건) | 단일 교차 접합 R_c (Ω · 접합 하나당): 1a 3.8 × 10⁴ · 1b 5.6 × 10⁴ · 1c 4.4 × 10⁴ · 2a 2.2 × 10³ · 2b 1.3 × 10⁴ · 2c 2.6 × 10⁴ [인쇄 Fig. 2a–f 그림 안 글자]. 평균은 1 차 ≈ 4.6 × 10⁴ → 2 차 ≈ 1.37 × 10⁴ Ω, 감소율 70.5 % [인쇄 p.4 · Fig. 3a] (평균 막대 높이는 [판독], 다시 센 감소율은 70.1 % [카드 산술]). 대표 시험의 R_tot = 3.1 × 10⁴ Ω [인쇄 p.2 · Fig. 1d] 이지만 그 시험의 R_c 는 인쇄되지 않았다. 접촉했는데도 열린 회로인 경우가 1 건 있다 (R_c 측정 불가) [인쇄 p.5 · Fig. 4a]. **조건**: 같은 MWCNT 한 쌍 · SEM 챔버 진공 (압력 [미확인]) · 온도 [미확인] · DC 전류원에 극성 반전 평균 (p.3) · 대표 시험 전류 ≲ ±0.11 μA [판독 Fig. 1d] · Fig. 2 시험의 전류 · 시간 [미확인 — 'several minutes' 만] · 접촉 하중 [미확인] · 교차각 ≈ 66–123° [판독 Fig. 2h]. | §3b · §3c · §5.2 |
| Q4 | **접촉 길이 의존** (긴 접촉 = 길이 비례 접합) | **원문에 없음.** 잰 것은 교차 접합뿐이다. 나란한 (aligned) 접촉 · 겹침 길이를 바꾼 시험은 0 건. 대신 SEM 위에서 본 겹침 면적 A_SEM ≈ 3.3–4.1 × 10⁴ nm² [판독 Fig. 2i] 과 교차각의 약한 관계만 보였다. 저자 문장 "The farther the crossing angle deviates from a right angle, the larger the effective contact area becomes" (p.4 · [10, 18, 32] 인용) 은 정성 서술이다. 나란한 접촉의 전기 전도는 [22] (Hamasaki 2022, "single parallel contact") 를 **인용만** 했다 (값 없음). [카드 산술] 두 원기둥의 사영 겹침 d₁d₂/sin θ = 3.51–4.18 × 10⁴ nm² (θ 66–123°) 가 A_SEM 판독값과 ±13 % 안에서 맞는다 (§10 ⑦). | p.1–2 · p.4 · Fig. 2i |
| Q5 | **망 규모 전도도 스케일링** | **원문에 없음.** 서론 · 결론의 정성 문장만 있다 ("reliable electrical percolation in CNT-based assemblies", p.6). 망 단위 연구 [3, 11] 와 Ag 나노선 망 [27] 은 인용만 했다 (값 없음). 퍼콜레이션 지수 · 접합 수 밀도 · 망 전도도 식은 0 개. | p.1 · p.6 |
| Q6 | 접합 저항의 **분포** · 열린 접합 | 같은 쌍에서 R_c 가 약 25 배 범위로 흩어진다 [카드 산술 5.6 × 10⁴ / 2.2 × 10³ = 25.5]. 보고된 접촉 8 건 (Fig. 1 대표 1 + Fig. 2 여섯 + Fig. 4a 하나) 가운데 열린 회로가 1 건이다 [카드 산술 · 골라 보인 사례 · 통계 아님]. 교차각이 거의 같은 2a (≈109.5°) 와 2c (≈108.1°) 의 R_c 가 약 12 배 차이 난다 [인쇄 R_c + 판독 θ]. | p.4–6 · Fig. 2h |
| Q7 | **전류 이력 (Joule)** 이 R_j 를 바꾸나 | 형태를 바꾸기 전 · 후 평균이 70.5 % 줄었다 [인쇄]. 저자 해석은 Joule 가열에 의한 결정성 개선과 계면 융합이다 ([31] 인용). 그러나 **같은 접합의 전 · 후 비교가 아니고**, 전류 · 전력 · 온도는 [미확인] 이다 (§10 ②③). 융합의 근거는 떼려 할 때 MWCNT-1 이 다른 자리에서 끊기고, 그 조각이 MWCNT-2 에 붙은 채 남았다는 관찰이다 (Fig. 3b,c). | p.4–5 · Fig. 3 |
| Q8 | 복셀 모형에 필요한 **섬유 자체 저항** | MWCNT-2: 1.1 × 10⁴ Ω / 12.3 μm = 894 Ω μm⁻¹ [카드 산술 · 2 단자값이라 EBID 접점이 들어 있어 상한]. 같은 비저항이면 MWCNT-1 (214 nm) ≈ 525 Ω μm⁻¹ [카드 산술 · 원문 가정 위]. | §3a |
| Q9 | R_j 를 **섬유 등가 길이**로 | R_c / (894 Ω μm⁻¹) = 2.5 μm (2a) – 63 μm (1b) [카드 산술]. 교차 접합 하나가 MWCNT-2 의 수 μm – 수십 μm 구간과 같은 저항이다. | §3d |
| Q10 | 황화물 · 바인더 (PTFE) · 압착 환경의 접합 | **원문에 없음** — 맨 MWCNT · SEM 진공 · 하중 제어 없음. 표면 비정질 탄소 층이 "insulating barrier" 로 회로를 끊는다는 해석 (p.6) 만 정성적으로 닮았다. | p.5–6 |
| Q11 | 이 숫자를 VGCF 에 쓸 수 있나 | 시료는 Hodogaya Chemical 의 MWCNT 분말이다 (등급 · 벽 수 · 속지름 [미확인]) (p.3). 잰 두 관의 지름은 164 · 214 nm [인쇄 p.4]. VGCF 와 같은 물질인지 원문은 말하지 않는다 — **같은 물질로 두지 않는다.** | p.3–4 |

---

## 1. 한 줄 요약

SEM 안에서 MWCNT 두 가닥을 텅스텐 탐침과 Pt 전극에 EBID 로 따로 붙이고, 탐침 이동과 스테이지 회전으로 **교차 접합 하나**의 위치 · 각도를 바꿔 가며 2 단자 DC I–U 로 R_tot 를 쟀다. 관 저항을 빼서 얻은 **단일 vdW 교차 접합 저항은 2.2 × 10³ – 5.6 × 10⁴ Ω** (한 쌍 · 6 형태) 이고, 교차각보다 국소 구조가 지배한다고 저자는 해석한다. 형태를 바꾼 뒤 평균 R_c 가 **70.5 % 낮아진 것**은 Joule 가열에 의한 어닐링 · 융합으로, 접촉해도 **회로가 열린 경우**는 표면 비정질 탄소 층 탓으로 돌렸다. 다만 둘 다 전류 · 온도 · 접촉 자리 구조를 직접 재지 않은 **해석**이다. 접촉 길이 의존 · 망 스케일링 · 접합 모형은 다루지 않는다.

---

## 2. 메타 / 동기 / 질문

| 저자 | 저널/년 | DOI | 대상 | 연구유형 |
|---|---|---|---|---|
| D. Li · K. Takahashi · Q.-Y. Li\* (Kyushu Univ.) | *AIP Advances* 16, 025311 (2026) | 10.1063/5.0313118 | MWCNT–MWCNT 단일 vdW 교차 접합 (지름 214 nm / 164 nm) | exp (in situ SEM 전기 측정 + TEM) |

**동기 (p.1–2)**
- 나노선 · 나노튜브 묶음, 배열, 망, 복합체로 된 소자에서는 나노 접촉의 전기 수송이 성능 · 신뢰성을 좌우한다. 변형 · 굽힘 · 열응력이 접촉 형태를 바꾸면 국소 접촉 저항이 커지고 Joule 열과 열점이 생긴다 (p.1).
- CNT 같은 1D 물질에서는 vdW 상호작용이 접합 형성과 전도를 지배하며, 표면 청정도 · 곡률 · 결정 질서에 민감하다 (p.1 · [10]).
- 기존 연구는 대부분 **망 · 복합체 단위**에서 많은 접합의 집합 저항을 다뤘고 ([3, 11]), 단일 접합 연구는 드물다 (p.1).
- TEM 안 측정 ([22–24]) 은 분해능이 높지만 관통 구멍 가공 · 정밀 조작 · 진동 민감성 때문에 어렵다 (p.2).
- 전류는 Joule 가열 · 전자이동 ([25–27]) 으로 접합 구조 자체를 바꿀 수 있는데, 이를 실시간으로 직접 본 예는 드물다 (p.2).

**질문 (p.2)**
1. 물리적 접촉이 전기 전도를 반드시 보장하는가? ("However, it remains unclear whether physical contact necessarily guarantees electrical conduction.")
2. 형태 · 구조 인자가 R_c 를 정량적으로 어떻게 정하는가 (교차각 vs 국소 구조)?
3. 전류가 접합을 바꾸는가 (Joule 가열 · 융합)?

**답 (저자 주장 · p.1 · p.6)**: ① 접촉은 필요조건이지 충분조건이 아니다 (열린 회로 1 건) · ② 교차각 의존은 약하고 국소 결함 · 곡률 · 표면 상태가 지배한다 · ③ 지속 전류의 Joule 가열이 융합을 일으켜 R_c 를 낮춘다 (평균 −70.5 %).

---

## 3. 핵심 수치 총정리 ★

### 3a. 측정계 · 시료 (★ Q2 · Q8)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 탐침 저항 R_p | ≈ 10 Ω | [인쇄] p.2 |
| 전극 저항 R_e | < 1 Ω | [인쇄] p.2 |
| 조작기 이동 분해능 | 좌우 0.5 nm · 상하 0.2 nm · 앞뒤 < 0.05 nm | [인쇄] p.2 |
| 디지털 멀티미터 | Keithley 2002 · 8.5 자리 · 2 대 | [인쇄] p.3 |
| TEM 가속 전압 | 200 kV | [인쇄] p.3 |
| MWCNT-1 지름 (탐침 쪽) | 214 nm | [인쇄] p.4 |
| MWCNT-2 지름 (전극 쪽) | 164 nm | [인쇄] p.4 |
| MWCNT-2 전도 구간 길이 | 12.3 μm | [인쇄] p.4 |
| MWCNT-2 전도 구간 저항 | 1.1 × 10⁴ Ω | [인쇄] p.2 · p.4 · Fig. 1f 그림 글자 "R1D-2 = 1.1×10⁴ Ω" |
| MWCNT-2 비저항 (인쇄) | 7.49 × 10⁴ Ω m | [인쇄] p.4 — 쪽 그림 (PDF p.5) 에서도 위첨자 '4' 로 보이고 '−' 는 보이지 않는다. 위 세 값과 맞지 않는다 (§14 ①) |
| MWCNT-2 비저항 (다시 셈) | 1.89 × 10⁻⁵ Ω m (= 1.89 × 10⁻³ Ω cm · σ ≈ 5.3 × 10⁴ S m⁻¹) | [카드 산술] ρ = R·πd²/(4L) = 1.1 × 10⁴ × π × (164 × 10⁻⁹)² / 4 / (12.3 × 10⁻⁶). 속 찬 원기둥 단면 가정 (원문은 단면 정의를 밝히지 않음) |
| MWCNT-1 비저항 | MWCNT-2 와 같다고 **가정** | [인쇄] p.4 — 재지 않음 |
| MWCNT-2 길이당 저항 | 894 Ω μm⁻¹ | [카드 산술] 1.1 × 10⁴ / 12.3. 2 단자값이라 EBID 접점 두 곳이 포함된 **상한** |
| MWCNT-1 길이당 저항 (같은 ρ 가정) | ≈ 525 Ω μm⁻¹ | [카드 산술] 894 × (164/214)² = 894 × 0.587 |
| 대표 시험 R_tot (Fig. 1c 형태) | 3.1 × 10⁴ Ω | [인쇄] p.2 · Fig. 1d 그림 글자 "R_tot = 3.1×10⁴ Ω" |
| 대표 시험 전류 · 전압 범위 | I ≈ −0.113 – +0.095 μA · U ≈ −3.4 – +3.15 mV | [판독] Fig. 1d (가로 눈금 0.05 μA · 세로 눈금 2 mV 사이 보간 · ±0.005 μA · ±0.15 mV) |
| 대표 시험 최대 소비 전력 | ≈ 0.4 nW (전 경로) | [카드 산술] P = U·I ≈ 3.4 mV × 0.113 μA = 3.8 × 10⁻¹⁰ W. 접합 몫은 R_c/R_tot 만큼이지만 이 시험의 R_c 는 인쇄 없음 |
| 단일 관 측정 전류 · 전압 | I = ±0.1 – ±1.0 μA (0.1 μA 간격 20 점) · 끝점 U ≈ ±11.1 mV | [판독] Fig. 1f (눈금 0.5 μA · 5 mV · ±0.3 mV) |
| 단일 관 측정 최대 전력 | ≈ 11 nW | [카드 산술] 11.1 mV × 1.0 μA |
| 시험 1 회 시간 | "several minutes" | [인쇄] p.4 (정량 없음) |
| Fig. 2 시험의 전류 · 전력 · 온도 · 누적 시간 | — | [미확인] |

### 3b. 접합별 R_c — 같은 쌍 · 6 형태 (★ Q3 · Q6)

R_c 는 Fig. 2a–f 그림 안에 인쇄된 값 [인쇄]이다. θ · A_SEM 은 Fig. 2h · 2i 에서, R_1D-2 · R_1D-1 · R_tot 은 Fig. 2g 막대 마디에서 읽었다 [판독]. 판독 오차는 θ ±1.5° (눈금 20° 사이 보간) · A_SEM ±0.05 × 10⁴ nm² (눈금 1 사이) · 막대 마디 ±0.15 × 10⁴ Ω (눈금 2 사이).

| 형태 | 시험 | θ (°) [판독 2h] | A_SEM (10⁴ nm²) [판독 2i] | **R_c (Ω)** [인쇄] | R_1D-2 (10⁴ Ω) [판독 2g] | R_1D-1 (10⁴ Ω) [판독 2g] | R_tot (10⁴ Ω) [판독 2g] | R_c/R_tot [카드 산술] | R_c 의 MWCNT-2 등가 길이 (μm) [카드 산술 R_c/894] |
|---|---|---|---|---|---|---|---|---|---|
| 1a | 1 차 (회전 전) | ≈ 67 | ≈ 3.66 | **3.8 × 10⁴** | ≈ 1.1 | ≈ 0.3 | ≈ 5.2 | 0.73 | 42.5 |
| 1b | 1 차 | ≈ 86 | ≈ 3.54 | **5.6 × 10⁴** | ≈ 1.0 | ≈ 0.33 | ≈ 6.9 | 0.81 | 62.6 |
| 1c | 1 차 | ≈ 123 | ≈ 3.64 | **4.4 × 10⁴** | ≈ 0.25 | ≈ 0.4 | ≈ 5.0 | 0.88 | 49.2 |
| 2a | 2 차 (회전 후) | ≈ 109.5 | ≈ 4.13 | **2.2 × 10³** | ≈ 1.15 | ≈ 0.08 | ≈ 1.43 | 0.15 | 2.5 |
| 2b | 2 차 | ≈ 87.4 | ≈ 3.34 | **1.3 × 10⁴** | ≈ 0.9 | ≈ 0.18 | ≈ 2.35 | 0.55 | 14.5 |
| 2c | 2 차 | ≈ 108.1 | ≈ 3.75 | **2.6 × 10⁴** | ≈ 0.65 | ≈ 0.15 | ≈ 3.35 | 0.78 | 29.1 |
| (Fig. 4a) | — | [미확인] | [미확인] | **열린 회로** (측정 전류 0) | — | — | — | — | — |

- 막대 마디 판독값 (R_c + R_1D-2 + R_1D-1) 의 합은 R_tot 판독값과 ±0.05 × 10⁴ Ω 안에서 맞는다. 분홍 · 파랑 마디의 높이는 인쇄된 R_c 와 일치한다 (1a 3.78 · 1b 5.57 · 1c 4.33 · 2a 0.2 · 2b 1.28 · 2c 2.54 × 10⁴ Ω [판독]).
- "R_c 가 대부분 지배" (p.4) 는 6 개 중 5 개에서 R_c 가 가장 큰 성분이라는 뜻이다. **2a 에서는 R_1D-2 가 R_c 의 약 5 배다** [카드 산술 1.15 / 0.22].
- R_1D-1 은 1 차 (0.3–0.4) 보다 2 차 (0.08–0.18) 에서 작다 [판독]. 525 Ω μm⁻¹ 로 환산한 MWCNT-1 전도 길이는 1 차 ≈ 6–8 μm · 2 차 ≈ 1.5–3.5 μm 다 [카드 산술 · 원문 ρ 가정 위]. 회전 뒤 접촉점이 탐침에 더 가까워졌다는 영상 (Fig. 2d–f) 과 어긋나지 않는다 (5 μm 축척 막대로 대략 본 것).

### 3c. 평균 · 감소율 · 오차막대 (★ Q7)

| 항목 | 값 | 표지 · 위치 |
|---|---|---|
| 1 차 평균 R_c (1a–1c) | ≈ 4.6 × 10⁴ Ω | [판독] Fig. 3a 분홍 막대 (눈금 1 사이 보간 · ±0.2) · [카드 산술] (3.8 + 5.6 + 4.4)/3 = 4.60 |
| 2 차 평균 R_c (2a–2c) | ≈ 1.37 × 10⁴ Ω | [판독] Fig. 3a 파랑 막대 (±0.1) · [카드 산술] (0.22 + 1.3 + 2.6)/3 = 1.373 |
| 감소율 | **70.5 %** | [인쇄] p.1 (초록 'up to') · p.2 · p.4 ('about') · Fig. 3a 글자 |
| 감소율 (인쇄 R_c 로 다시 셈) | 70.1 % | [카드 산술] 1 − 1.373/4.60. 두 자리 R_c 의 반올림 범위 안 — 불일치로 보지 않는다 |
| 1 차 오차막대 | ≈ 3.7 – 5.5 × 10⁴ Ω | [판독] Fig. 3a (±0.2) |
| 2 차 오차막대 | ≈ 0.18 – 2.52 × 10⁴ Ω | [판독] Fig. 3a (±0.1) |
| 오차막대의 정체 | 원문에 정의 없음. 표본 표준편차 (n = 3) 와 맞는다: 0.92 · 1.19 × 10⁴ Ω | [카드 산술] s = √(Σ(x−x̄)²/(n−1)). 모표준편차 (0.75 · 0.97) 와는 맞지 않는다 |
| 두 평균 차이의 Welch t | t ≈ 3.7 (자유도 ≈ 3.8) | [카드 산술] (4.60 − 1.37)/√(0.84/3 + 1.42/3). 표본 3 대 3 이고 교란 변수가 섞여 있어 원인을 가르지 못한다 (§10 ②) |

### 3d. 카드 산술 파생값 — Rint ② 입력 후보 (모두 이 논문 값 위의 산술 · 해석 주의)

| 양 | 값 | 식 · 근거 | 주의 |
|---|---|---|---|
| 교차 접합 R_c 범위 | 2.2 × 10³ – 5.6 × 10⁴ Ω (중앙값 ≈ 3.2 × 10⁴ Ω) | §3b 여섯 값 · 중앙값 = (2.6 + 3.8)/2 × 10⁴ | 한 쌍 · 진공 · 하중 없음 · 전류 이력 섞임 |
| 로그 평균 R_c | ≈ 2.0 × 10⁴ Ω | 10^(mean log₁₀ R_c) = 10^(4.31) | 같은 6 값 · [메인 세션 12-01 고침 — 처음 판 '1.8 × 10⁴ (10^4.25)' 은 산술 오류] |
| R_c 의 등가 섬유 길이 | 2.5 – 63 μm (MWCNT-2 · 164 nm) | R_c / 894 Ω μm⁻¹ | 894 는 EBID 접점이 든 상한 → 등가 길이는 하한 쪽 |
| R_c × A_SEM | 9 × 10⁻¹¹ (2a) – 2.0 × 10⁻⁹ Ω m² (1b) (= 9 × 10⁻⁷ – 2.0 × 10⁻⁵ Ω cm²) | 1a 1.39 · 1b 1.98 · 1c 1.60 · 2a 0.091 · 2b 0.43 · 2c 0.98 × 10⁻⁹ Ω m² | A_SEM 은 **위에서 본 사영 겹침**이지 실제 접촉 면적이 아니다. 실제 면적이 더 작으면 면적 비저항은 이보다 작다 → 균일 전도를 가정한 **상한** |
| 사영 겹침 기하값 | d₁d₂/sin θ = 3.51 (90°) – 4.18 (123°) × 10⁴ nm² | d₁d₂ = 214 × 164 = 3.51 × 10⁴ nm² | Fig. 2i 판독값과 ±13 % 안에서 맞는다 (§10 ⑦) |
| 열린 접합 비율 | 1 / 8 (보고된 접촉 기준) | Fig. 1 대표 1 + Fig. 2 여섯 + Fig. 4a 하나 | 골라 보인 사례 — 확률로 쓰지 않는다 |
| R_c–θ 상관 | r ≈ −0.19 (n = 6) | 피어슨 · θ 판독값 | 1 차 / 2 차 교란 |
| R_c–A_SEM 상관 | r ≈ −0.44 (n = 6) | 피어슨 · 2a 한 점이 끌고 감 | 유의성 없음 |
| 같은 각도 · 다른 R_c | 2a (≈109.5°) vs 2c (≈108.1°): R_c 비 11.8 | 2.6 × 10⁴ / 2.2 × 10³ | 저자 주장 "각도 의존 약함" 을 가장 잘 받치는 쌍인데 원문은 이 짝을 짚지 않았다 |

### 3e. 문헌에서 가져온 값 (소환값)

**없음.** 이 논문의 숫자는 모두 자체 측정이다. 인용 문헌 ([10, 18, 22, 25–27, 31, 32] 등) 의 수치는 본문에 옮겨 적히지 않았다.

---

## 4. 재료 & 방법 — 같은 측정을 흉내 낼 때 필요한 조건 전부 ★

### 4a. 시료 (p.3)
- **MWCNT**: 분말 · Hodogaya Chemical Co. Ltd. — 등급 · 합성법 · 벽 수 · 속지름 · 길이 분포는 [미확인].
- **분산**: 아세톤에 넣고 "sonicated until suspended" — 초음파 시간 · 출력 [미확인].
- **올림**: 현탁액 한 방울을 TEM 그리드 (Gilder Cu G-2000HS · Okenshoji Co. Ltd.) 에 떨어뜨리고 진공 챔버에서 말림 — 시간 · 압력 [미확인].
- **찾기**: "We punched a hole in the TEM grid to locate the sample in the SEM by the position of the sample relative to the hole." (p.3)
- **고정**: 알맞은 CNT 를 조작기와 EBID 로 전극 · 탐침에 붙임 — EBID 전구체 (Pt · C 등) · 빔 조건 · 접점 크기 [미확인].
- **측정한 쌍**: MWCNT-1 (탐침 쪽 · 지름 214 nm) · MWCNT-2 (전극 쪽 · 지름 164 nm) (p.4). 지름을 잰 방법 (SEM 인지) [미확인]. Fig. 1 대표 시험이 같은 쌍인지는 [미확인] (Fig. 1e 는 같은 실험의 MWCNT-2 측정으로 인용됨 · p.4).
- **구조 관찰**: TEM (JEM-2100Plus · JEOL · 200 kV) — 측정한 쌍이 아니라 **같은 배치의 CNT** (p.5).

### 4b. 장치 (p.2–3)
- **SEM**: FEI Versa 3D DualBeam — 가속 전압 · 빔 전류 · 챔버 진공도 · 온도 [미확인].
- **조작기**: 압전 · Kleindiek MM3A-EM · 텅스텐 탐침 · 분해능 0.5 / 0.2 / < 0.05 nm (좌우 / 상하 / 앞뒤) (p.2).
- **전극**: "the Pt electrode deposited on a silicon wafer" (p.2) — 증착법 · 두께 [미확인]. 전극은 SEM 스테이지 중심축 둘레로 회전 가능하다 (교차각 조절).
- **회로**: DC 전류원 (Advantest R6243) · 디지털 멀티미터 2 대 (Keithley 2002 · 8.5 자리) · 표준 저항 (Yokogawa 2792 · 저항값 [미확인]) (p.3). 전류는 표준 저항의 전압 강하로 정함 (p.2). 세부는 Refs. 20, 28–30 참조로 미룸 (p.3).
- **배선**: SEM 시료대의 회로 단자 두 개 (조작기용 · 외부 측정용) (p.2).
- **측정 방식**: **2 단자** — 전압계가 탐침과 전극 사이 전체 (R_p · EBID 접점 · 관 · 접합 · R_e) 에 걸린다 (Fig. 1b). 4 단자 아님.

### 4c. 측정 절차 (p.2 · p.5)
1. 회로를 끊은 채 탐침을 움직여 vdW 접촉을 만들고 SEM 영상을 찍는다 (p.5).
2. 탐침을 살짝 들어 올려 떨어지지 않는지 본다 — "did not separate, while there was displacement at the contact junction" (p.2).
3. 회로를 다시 이어 I–U 를 잰다. 기울기 = R_tot. 오프셋은 전류 방향을 바꿔 평균해 없앤다 (p.3).
4. 회로를 다시 끊고 형태를 재확인한다 — "showing no noticeable change" (p.5).
5. 형태 바꾸기: 탐침 이동 → 접촉 위치 (1a → 1b → 1c) · 스테이지 회전 → 교차각 (2a → 2b → 2c) (p.3).
6. 모든 형태를 잰 뒤 두 관을 떼고 MWCNT-2 의 전도 구간 저항을 잰다 (Fig. 1e,f · p.4). MWCNT-1 은 재지 않고 같은 비저항으로 가정한다 (p.4).
- **영상과 측정을 분리한 이유**: 전류를 흘리면 SEM 영상에 "wave-like noise" 가 생기기 때문 (p.5).
- **전류 · 시간**: 대표 시험 ≲ ±0.11 μA [판독 Fig. 1d] · 단일 관 ±1.0 μA [판독 Fig. 1f] · Fig. 2 시험 [미확인] · 1 회 "several minutes" (p.4).

### 4d. 분석 — R_c 추출 (p.2 · p.4)
- R_tot = U / I 의 기울기 (Fig. 1d,f 의 점선 맞춤 — 맞춤 방법 [미확인]).
- R_1D-1 · R_1D-2 = 비저항 × (그 형태의 전도 길이) / 단면 — 전도 길이는 SEM 영상에서 정했다고 읽히지만 방법 [미확인].
- R_c = R_tot − R_1D-1 − R_1D-2 (R_p ≈ 10 Ω · R_e < 1 Ω 무시).
- θ = "the crossing angle (θ) between the electrical conduction segments of the two MWCNTs" (p.4) — 위에서 본 평면각.
- A_SEM = "the overlapping of the two MWCNTs in the SEM image" (p.4) — 계산 · 분할 방법 [미확인].

### 4e. 원문에 없는 조건 (재현 · 인용 시 [미확인])
온도 · 챔버 진공도 · SEM 가속 전압 / 빔 전류 / 빔 노출 시간 · EBID 전구체와 접점 저항 · 표준 저항값 · Fig. 2 시험별 전류 / 전압 / 시간 / 누적 전하 · 접촉 하중 · 3D 접촉 위치 · 전도 길이 측정법 · A_SEM 측정법 · 오차막대 정의 · 다른 쌍의 반복 수 ("good repeatability" 의 n).

---

## 5. 결과 — 절별 상세 (그림 실독 포함)

### 5.1 측정법 · 대표 시험 (`Fig. 1` · p.2–3)

**Fig. 1a (모식도)** — SEM 기둥과 전자빔 (EB) · SE 검출기 · 탐침 (Probe) · Sample-1 · Sample-2 · 가운데 "vdW contact" · 전극 쪽 "EBID" · Pt 전극 · 붉은 화살표 "Electrical path" · 전압계 V 두 개 · "DC current source" · "Standard resistor" [판독 · 그림 글자]. 탐침 쪽 접점도 그물무늬 점으로 그려져 있다 (EBID 로 읽힘).

**Fig. 1b (등가 회로)** — 위쪽 직렬 R_1D-1 (검정) – R_c (주황) – R_1D-2 (검정), 양 끝에 R_p · R_e (회색), 그 전체에 전압계 V 하나, 아래쪽 DC 전류원과 표준 저항 (V 따로) [판독]. **전압계가 R_p · R_e 까지 포함한 전체에 걸린 2 단자 측정**이다. EBID 접점 저항은 따로 된 칸이 없다.

**Fig. 1c (대표 시험 SEM)** — 3 μm 축척. 왼쪽 위 탐침 끝 "EBID" · 오른쪽 아래 비스듬한 Pt 전극 끝 "EBID" · 가운데 두 관의 교차를 "vdW contact between two MWCNTs" 가 가리킨다 [판독]. 탐침 쪽 관은 교차를 지나 오른쪽으로 자유단이 뻗어 있다.

**Fig. 1d (대표 시험 I–U)** [판독]
- 축: 가로 I (μA) · 눈금 −0.10 · −0.05 · 0.00 · 0.05 · 0.10 / 세로 U (mV) · 눈금 −2 · 0 · 2 (틀 ≈ −3.9 – +4.0).
- 점: 빨간 원 ≈ 19 개. 전류 간격이 고르지 않다 (≈ 0.01 μA 안팎 · 0.02 μA 빈 곳 있음).
- 시작 (음의 끝): I ≈ −0.113 μA · U ≈ −3.4 mV. 끝 (양의 끝): I ≈ +0.095 μA · U ≈ +3.15 mV (±0.005 μA · ±0.15 mV).
- 원점 근처를 지나는 검은 점선 하나. I ≈ 0.034 μA 근처에 점선보다 ≈ 0.15–0.2 mV 아래에 놓인 점이 하나 있다.
- 기울기 [카드 산술] (3.15 + 3.4) mV / (0.095 + 0.113) μA = 3.15 × 10⁴ Ω → 인쇄 3.1 × 10⁴ Ω 와 맞다.
- 전류 범위가 음 쪽으로 더 넓다 (−0.113 vs +0.095 μA). 원문은 "symmetric over the measured bias range" 라 쓴다 — 기울기가 양 · 음에서 같다는 뜻으로는 맞다.

**Fig. 1e (떼어낸 뒤 SEM)** — 3 μm 축척. 탐침 끝 "EBID" 와 Pt 전극 "EBID" 를 한 가닥이 잇고, 가운데에 짧은 관이 비스듬히 교차한다 [판독]. **개별 관 저항을 재려고 탐침을 MWCNT-2 에 직접 EBID 로 붙인 것으로 보인다** — 원문은 이 붙이는 단계를 서술하지 않는다 (p.2 는 "we separated the two MWCNTs and measured the electrical resistance of individual MWCNTs" 까지만 씀).

**Fig. 1f (단일 관 I–U)** [판독]
- 축: 가로 I (μA) · 눈금 −1.0 · −0.5 · 0.0 · 0.5 · 1.0 / 세로 U (mV) · 눈금 −10 · −5 · 0 · 5 · 10.
- 파란 마름모 20 점: ±0.1 – ±1.0 μA 를 0.1 μA 간격으로 찍음 (0 은 없음).
- 끝점: (−1.0 μA, ≈ −11.1 mV) · (+1.0 μA, ≈ +11.1 mV) (±0.3 mV). 점선 위에 고르게 놓이고 꺾임 · 포화 없음.
- 기울기 ≈ 1.1 × 10⁴ Ω — 그림 글자 "R1D-2 = 1.1×10⁴ Ω" [인쇄] 와 같다.
- 전류가 Fig. 1d 의 약 10 배다 (±1.0 vs ±0.11 μA).

**원문 서술 (p.2)**: R_tot = 3.1 × 10⁴ Ω · 단일 관 1.1 × 10⁴ Ω · 둘 다 선형 · 대칭 → "good ohmic contact". 저자 해석은 "This suggests that any potential barriers at the tungsten probe–CNT and CNT–Pt electrode interfaces are either small or sufficiently thin for carrier tunneling, so the series resistance of two CNTs in contact dominates the transport." 이다. 그러나 **선형성은 장벽이 정류하지 않는다는 뜻이지 접점 저항이 작다는 뜻이 아니다** (§10 ④). Fig. 1 대표 시험의 R_c 는 "will be introduced later" (p.2) 라 했는데 끝내 따로 인쇄되지 않았다.

### 5.2 형태 · R_c · 교차각 · 겹침 면적 (`Fig. 2` · p.3–4)

**Fig. 2a–f (SEM · 5 μm 축척 · 오른쪽 위 주황 칸 1a–2c)** [판독 · 그림 글자 인쇄]
- (a) 1a: 왼쪽 위 탐침 ("Probe") · 오른쪽 Pt 전극 ("Pt electrode") · "MWCNT-1" · "MWCNT-2" 글자 · 화살표 "vdW contact". R_c = 3.8 × 10⁴ Ω [인쇄]. MWCNT-2 에는 짧은 관 조각이 가로질러 붙어 있다 — 원문의 "there was an attached MWCNT on MWCNT-2" (p.3).
- (b) 1b: 탐침을 옮겨 접촉 위치를 바꿈 · R_c = 5.6 × 10⁴ Ω.
- (c) 1c: 탐침을 아래로 크게 내려 MWCNT-1 이 고리 모양으로 휨 · R_c = 4.4 × 10⁴ Ω.
- (d) 2a: 스테이지 회전 — 탐침이 위에서 내려오고 전극은 오른쪽 아래 비스듬히 놓임 · R_c = 2.2 × 10³ Ω.
- (e) 2b: "we deliberately make a contact across the CNT sample attached to MWCNT-2, and its electrical conduction is still good" (p.4) · R_c = 1.3 × 10⁴ Ω. 이 경로는 **MWCNT-1 → (vdW 접합) → 붙은 조각 → (융합 접합) → MWCNT-2** 로 접합 두 개 · 조각 저항이 직렬로 묶여 R_c 하나로 처리된 것이다 [해석 · 원문은 따로 다루지 않음].
- (f) 2c: R_c = 2.6 × 10⁴ Ω.

**Fig. 2g (R_tot 쌓은 막대)** [판독 · 표는 §3b]
- 축: 세로 R_tot (10⁴ Ω) · 눈금 0 · 2 · 4 · 6 (틀 ≈ 7) / 가로 Contact morphology 1a–2c.
- 범례: R_1D-1 (연보라) · R_1D-2 (연두) · 1st test R_c (분홍) · 2nd test R_c (하늘색).
- 최대 = 1b ≈ 6.9 · 최소 = 2a ≈ 1.43 (× 10⁴ Ω). 1 차 세 막대 (5.0–6.9) 가 모두 2 차 세 막대 (1.4–3.35) 보다 높다.
- R_c 마디가 가장 작은 2a 에서는 연두 (R_1D-2) 가 막대 대부분을 차지한다.

**Fig. 2h (R_c vs θ)** [판독]
- 축: 가로 θ (°) · 눈금 60 · 80 · 100 · 120 (틀 ≈ 60–130) / 세로 R_c (10⁴ Ω) · 눈금 0–5.
- 빨간 원 (Before angle change): 1a (≈67°, 3.8) · 1b (≈86°, 5.6) · 1c (≈123°, 4.4).
- 파란 마름모 (After angle change): 2b (≈87.4°, 1.3) · 2c (≈108.1°, 2.6) · 2a (≈109.5°, 0.22).
- 1 차 안에서는 직각에 가장 가까운 1b 가 가장 높다 (각도 · 면적 예상과 같은 방향이지만 차이가 작다). 2 차 안에서는 거의 같은 각도의 2a · 2c 가 12 배 다르다.
- 1 차와 2 차는 θ 범위가 겹치지만 (86–123° vs 87–110°) R_c 띠가 나뉜다 (3.8–5.6 vs 0.22–2.6) — **각도보다 '언제 쟀나' 가 R_c 를 가른다.**

**Fig. 2i (A_SEM vs θ)** [판독]
- 축: 가로 θ (°) 60–130 / 세로 A_SEM (10⁴ nm²) · 눈금 0–5.
- 값: 1a ≈ 3.66 · 1b ≈ 3.54 · 2b ≈ 3.34 (최소) · 2c ≈ 3.75 · 2a ≈ 4.13 (최대) · 1c ≈ 3.64.
- 전체 범위 3.34–4.13 → 최대 / 최소 = 1.24 [카드 산술]. R_c 범위 (25 배) 보다 훨씬 좁다.

**원문 해석 (p.4)**: 각도가 직각에서 멀수록 유효 접촉 면적이 커져야 하지만 R_c 의 θ 의존은 약하다. 이유로 길이 방향 비저항 불균일 · 구조 불균일 · 국소 지그재그 곡률 · 원주 방향 결정 구조 변화 ([32]) 를 든다. A_SEM 의 약한 각도 의존은 "may be caused by the large diameter difference between the two MWCNTs" 라 한다 (p.4). 이 해석은 §10 ⑦ 에서 다시 본다.

### 5.3 평균 감소 · 융합 (`Fig. 3` · p.4–5)

**Fig. 3a (평균 R_c 막대)** [판독 · 표는 §3c]
- 축: 세로 "Averaged R_c (10⁴ Ω)" · 눈금 0–5 / 가로 1st test · 2nd test.
- 1st (분홍) ≈ 4.6 · 오차막대 ≈ 3.7–5.5. 2nd (하늘색) ≈ 1.37 · 오차막대 ≈ 0.18–2.52.
- 큰 화살표와 글자 "70.5% reduction" [인쇄].
- **2 차 오차막대 하단 (≈ 0.18) 은 0 에 거의 닿고, 상단 (≈ 2.5) 은 1 차 하단 (≈ 3.7) 과 겹치지 않는다.**

**원문 해석 (p.4–5)**: 70.5 % 감소는 "likely attributed to factors beyond the crossing angle" 이고, Joule 가열에 의한 어닐링을 고려한다. 근거로 든 것은 다음과 같다.
- 전류가 접합과 관 구간의 결정 구조를 바꿀 수 있다.
- 바깥 벽들 사이의 불완전 접촉 · 덜 전도성인 벽의 참여 · 결함 영역이 국소 저항을 키운다 ("much more complicated than the thermal transport measurement").
- "each electrical test takes several minutes, ensuring sufficient annealing time."

**Fig. 3b,c (SEM · 5 μm 축척)** [판독]
- (b): 탐침 쪽 관과 전극 쪽 관의 교차를 "vdW contact" 화살표가 가리킨다.
- (c): 같은 교차를 빨간 화살표 "Strengthened" 가 가리키고, 왼쪽 관 토막 옆에 파란 글자 "Broken". MWCNT-1 이 교차와 탐침 사이에서 끊기고, 교차 쪽 토막이 MWCNT-2 에 붙은 채 남아 있다.

**원문 서술 (p.5)**: "the attached MWCNT on MWCNT-2 came from MWCNT-1." 장시간 전류 → 큰 접촉 저항 자리에서 큰 Joule 열 → 국소 결정 질서 개선 · 탄소 원자 상호작용 강화 · 계면 융합 ([31]). 떼려 하자 "the mechanical strength of the fused junction exceeded that of a defective region in MWCNT-1, leading to its fracture." MWCNT-2 에 붙은 조각은 시험 내내 단단히 붙어 있었다. "We observed this phenomena with good repeatability." (n [미확인])

**시간 순서 정리 [해석]**: Fig. 2a (1a) 에 이미 붙은 조각이 보이므로 Fig. 3b → 3c 의 융합 · 파단은 **Fig. 2 계열보다 먼저** 일어났다. 그렇다면 남은 (짧아진) MWCNT-1 로 Fig. 2 계열을 잰 것이다. 그러므로 **Fig. 3c 의 융합 접합은 Fig. 2 에서 R_c 가 줄어든 접합들과 같은 접합이 아니다** (2b 는 그 조각을 경유하는 경로라 예외). 원문은 이 순서를 명시하지 않는다.

### 5.4 영상과 측정의 분리 · 3D 한계 (p.5)
- 전류가 흐르면 SE 영상에 물결 잡음이 생겨, 영상 촬영과 저항 측정을 나눴다 (§4c).
- 측정 뒤 다시 본 형태는 "showing no noticeable change" — 다만 SEM 분해능 안에서의 말이다.
- "since the SEM observation provides only a top-view image while the probe movement occurs in three dimensions, it is challenging to precisely predict and control the exact position of the vdW contact." — **θ · A_SEM 이 모두 위에서 본 사영값**임을 저자도 인정한다.

### 5.5 접촉해도 열린 회로 (`Fig. 4` · p.5–6)

**Fig. 4a (SEM · 5 μm 축척)** [판독] — 글자 "Contacted but still open circuit". 두 관이 X 자로 겹쳐 보인다. 원문: "Its difference when compared with Fig. 2(e) is that the angle between the two MWCNTs is changed, so the exact surface site and quality may slightly change." (p.5) → 2b 와 같은 쌍 · 같은 붙은 조각 근처에서 각도만 바꾼 경우다. θ · A_SEM 은 [미확인].

**Fig. 4b–e (TEM · 같은 배치의 다른 관)** [판독]
- (b) "Axis bending" · 200 nm 축척: 관 가장자리가 물결치며 휜다. 가운데 밝은 띠 (속 빈 관) 로 보이는 줄이 있다. 관 폭은 200 nm 막대와 같은 자릿수다 (≈ 200 nm 안팎 · ±30 %).
- (c) "Surface attachments" · 200 nm 축척: 곧은 관 겉에 작은 입자 · 잔여물이 붙어 있다. 관 폭은 ≈ 100–150 nm (±30 %).
- (d) "Diameter fluctuation" · "Interlayer disorder/wall distortion" · 50 nm 축척: 벽 줄무늬가 고르지 않고 가장자리 윤곽이 들쭉날쭉하다.
- (e) "Surface amorphous carbon attachments" · 50 nm 축척: 안쪽에는 비스듬한 격자 줄무늬가 보이고, 왼쪽 가장자리에는 줄무늬 없이 대비가 낮은 띠가 있다. 비정질 층 두께는 원문 [미확인] 이고, 크롭 해상도로는 정량 판독이 어렵다.

**원문 해석 (p.5–6)**
- 굽힘 → 층간 간격 · π 전자 겹침의 국소 변화 → 이방성 전도 경로 · 관을 따른 전도의 부분 억제.
- 표면 부착물 → 산란 중심 · 터널 장벽.
- 지름 변동 → 곡면 접촉에서 상호작용장이 고르지 않음 → 유효 터널 장벽 증가 ([10]).
- 층간 무질서 · 터보스트래틱 적층 → 흑연 망의 연속성 붕괴 · 이동도 저하.
- 비정질 탄소 → "acts as an insulating barrier". 원주 방향으로 불규칙하게 붙을 수 있다 ([32]).
- 종합: "the absence of electrical conduction, despite apparent contact, arises from the combined effects of structural defects, local disorder, and imperfect atomic registry at the interface."

**관측 vs 해석**: 관측은 '열린 회로 1 건' 과 '같은 배치 관의 TEM 결함 영상' 두 가지다. 둘을 잇는 것 (그 접합 자리에 비정질 층이 있었다) 은 **측정되지 않았다.** 초록은 원인을 비정질 층 하나로 ("attributed to the presence of an amorphous surface layer"), 본문 p.6 은 결함 · 무질서 · 원자 정합 복합으로 쓴다 — 강조점이 다르다.

### 5.6 결론 (p.6)
- 2 단자 I–U 가 선형 · 대칭 · 정류 없음 → "the entire W-CNT-CNT-Pt conduction path behaves in a nearly ohmic manner".
- R_c 는 교차각에 강하게 의존하지 않는다 → 국소 결함 · 표면 청정도 · 접촉 기하가 지배.
- "sufficiently high electrical current" 에서 Joule 가열이 융합을 일으켜 접촉을 강하게 하고, 관의 약한 곳을 끊는다 — '충분히 높은' 전류값은 원문에 없음.
- 일부 형태에서는 물리적 접촉이 전도로 이어지지 않는다.
- 방법은 Ag 나노선 · 다른 1D 물질로 넓힐 수 있다 (자료 없음).

---

## 6. 기전 종합 — 측정한 것 · 추론한 것

| 주장 | 측정한 것 (관측) | 추론 · 해석 (원문 표현) | 직접 증거 수준 |
|---|---|---|---|
| 강한 vdW 접착 | 탐침을 들어도 안 떨어지고 접합에서 변위 (p.2) | "indicating the presence of a strong vdW force" | 정성 · 힘 측정 0 |
| 옴 접촉 · 접점 무시 가능 | I–U 선형 · 대칭 (Fig. 1d,f) · R_p ≈ 10 Ω · R_e < 1 Ω | "This suggests that any potential barriers ... are either small or sufficiently thin" | 선형 = 비정류일 뿐 · EBID 접점 저항 크기는 재지 않음 |
| R_c 가 대부분 지배 | 6 중 5 에서 R_c 가 최대 성분 (Fig. 2g) | "the electrical contact resistance is dominant for most morphologies" | R_1D 는 ρ 가정 위 계산 · ρ 는 마지막에 한 번 잼 |
| 교차각 의존 약함 | R_c vs θ 흩어짐 (Fig. 2h) · A_SEM 범위 좁음 (Fig. 2i) | "non-uniform electrical resistivity and significant structural non-uniformity ... can have a more dominant impact than the crossing angle" | 국소 결함을 접촉 자리에서 잰 적 없음 · 각도 범위 66–123° 로 좁음 |
| −70.5 % 는 Joule 어닐링 | 1 차 vs 2 차 평균 (Fig. 3a) | "likely attributed to factors beyond the crossing angle" · "causes Joule heating along them to improve their crystalline structures" ([31]) | 전류 · 전력 · 온도 · 구조 변화 측정 0 · 같은 접합 전 · 후 비교 0 · 교란 (§10 ②) |
| Joule 가열 → 계면 융합 | 떼려 하자 MWCNT-1 이 다른 곳에서 끊기고 조각이 MWCNT-2 에 붙어 남음 (Fig. 3b,c) | "improves the local crystalline order, strengthens the interaction of carbon atoms at the contact, and promotes interfacial fusion" ([31]) | 기계적 결합이 강하다는 증거는 됨 · 그것이 Joule 열 때문이라는 것은 해석 (전류 조건 없음) |
| 접촉 ≠ 전도 | 접촉했는데 전류 0 (Fig. 4a) | "physical contact between the CNTs is a necessary but not sufficient condition for electrical conduction" | 관측 1 건 — 주장 자체는 관측으로 성립 |
| 열린 회로는 비정질 표면 층 탓 | 같은 배치의 다른 관 TEM (Fig. 4b–e) | 초록 "attributed to the presence of an amorphous surface layer" · 본문 "arises from the combined effects of ..." | 그 접합 자리의 구조 관찰 0 · 배치 수준 정황 |
| 굽힘 · 지름 변동 · 층 무질서 → 전도 억제 | TEM 영상 | "leading to anisotropic electrical pathways" · "further increasing the effective tunneling barrier" | 정성 · 수치 0 |

---

## 7. 우리 DFT · 원장과의 대조 ★★ (`../our_dft_baseline.md`)

### 7a. 항목별 대조

| 항목 | 이 논문 | 우리 ([D]) | 차이 / 이유 |
|---|---|---|---|
| 이온전도 (σ · Ea · D) | 없음 | MLIP-MD 값 있음 (argyrodite) | 축이 다름 — 비교 없음 |
| 산화 onset / ESW | 없음 | grand-potential 값 있음 | 비교 없음 |
| 기계 (E · B · C_ij) | 없음 ('강한 vdW' 정성만) | DFT elastic · EOS | 비교 없음 |
| 전자구조 (gap · VBM) | 없음 | PBE gap (argyrodite) | 비교 없음 — 탄소 계를 계산한 적 없음 |
| Rint ② 탄소–탄소 접합 R_j | 교차 접합 2.2 × 10³ – 5.6 × 10⁴ Ω (한 쌍 · 진공 · 하중 없음) | [D] 에 **값 없음** | 우리 값이 없으니 대조하지 않는다. 입력 후보 (소환값) 로만 쓴다 |
| 섬유 자체 저항 | MWCNT-2 894 Ω μm⁻¹ [카드 산술 · 상한] | [D] 에 없음 | 위와 같음 |

### 7b. 층위를 갈라 쓴 결론 (보고서 · 원고용)
- **측정 층**: 단일 MWCNT–MWCNT 교차 접합 하나의 R_c 는 이 한 쌍에서 10³–10⁵ Ω 자릿수이고, 같은 쌍에서도 25 배 흩어진다. 보고된 접촉 8 건 중 1 건은 열린 회로였다.
- **해석 층**: 흩어짐의 원인 (국소 결함 · 비정질 층) 과 감소의 원인 (Joule 어닐링 · 융합) 은 저자 해석이고 측정되지 않았다.
- **우리 층**: argyrodite DFT 기준선과는 축이 겹치지 않는다. Rint ② 에서는 'R_j 는 상수가 아니라 넓은 분포 + 열린 접합 비율' 이라는 **모형 형식**의 근거로만 쓰고, 숫자는 '한 쌍 · 진공 · MWCNT (164/214 nm)' 꼬리표를 달아 소환값으로 둔다.

### 7c. 우리가 계산으로 답할 수 있는 이 논문의 '추정' (제안 · 계산 안 함)
- **복셀 유한체적 감도**: R_j 를 이 논문 범위 (2.2 × 10³ – 5.6 × 10⁴ Ω, 로그 균등 또는 로그 정규) 와 열린 비율 p_open (0 – 1/8 · 근거 약함) 로 흔들어 양극 전자 전도도의 민감도를 본다. 결과가 R_j 분포 폭에 둔하면 이 논문 수준의 값으로 충분하고, 예민하면 나란한 접촉 · 하중 의존 값이 따로 필요하다.
- **긴 접촉 (길이 비례)**: 이 논문으로는 줄 수 없다. 길이당 접합 컨덕턴스가 필요하면 원문이 인용만 한 [22] (나란한 접촉) · [18] (각도 · 겹침 의존) 같은 원전을 따로 읽어야 한다.
- **원자 단위**: 탄소 표면에 붙은 비정질 탄소 · 황화물 · PTFE 조각이 터널 장벽을 얼마나 키우는지는 DFT 계면 전송 계산 (NEGF 등) 의 몫이다 — 우리 기준선 밖이다.

---

## 8. DFT / 계산 방법 ★

**해당 없음.** 원자 단위 계산 · 연속체 모형 · 시뮬레이션 0. 계산 항목 (code · functional · pseudo · k-points · DFT+U · AIMD · MLIP · 무질서 처리) 은 모두 n/a.

---

## 9. Figure set ★

| Fig | 내용 | 우리 활용 |
|---|---|---|
| 1a | in situ 측정 모식도 — 탐침 · Sample-1 · vdW 접촉 · Sample-2 · Pt 전극 · EBID · DC 전류원 · 표준 저항 · 전압계 | 단일 접합 측정의 기본 배치 · 2 단자임을 기억 |
| 1b | 등가 회로 R_p + R_1D-1 + R_c + R_1D-2 + R_e (전압계가 전체에 걸림) | Q1 의 유일한 '모델' · EBID 접점 칸이 없다는 한계 (§10 ④) |
| 1c | 대표 시험 SEM (3 μm) · "vdW contact between two MWCNTs" | 교차 접합 형태 예시 |
| 1d | 대표 시험 I–U · ≈ 19 점 · −0.113 – +0.095 μA · −3.4 – +3.15 mV [판독] · R_tot = 3.1 × 10⁴ Ω [인쇄] | 전류 규모 (≲ 0.1 μA · ≲ 0.4 nW) — Joule 주장 평가에 씀 |
| 1e | 떼어낸 뒤 SEM (3 μm) — 탐침 EBID 와 전극 EBID 를 한 가닥이 잇는 것으로 보임 | 개별 관 측정 배치 (원문 서술 없음) |
| 1f | 단일 관 I–U · 20 점 · ±1.0 μA · ±11.1 mV [판독] · R_1D-2 = 1.1 × 10⁴ Ω [인쇄] | 섬유 자체 저항 894 Ω μm⁻¹ 의 근거 [카드 산술]. 크롭 아래 '6' 은 원고 그림 쪽 번호가 남은 것으로 보인다 (내용 무관) |
| 2a–f | 6 형태 SEM (5 μm) · 그림 안 R_c 인쇄 3.8 × 10⁴ · 5.6 × 10⁴ · 4.4 × 10⁴ · 2.2 × 10³ · 1.3 × 10⁴ · 2.6 × 10⁴ Ω | **R_j 소환값의 원천** (§3b) |
| 2g | R_tot 쌓은 막대 (R_c · R_1D-2 · R_1D-1) · 1b 최대 ≈ 6.9 · 2a 최소 ≈ 1.43 × 10⁴ Ω [판독] | 접합 vs 섬유 저항 비율 (0.15–0.88) — 망에서 어느 쪽이 지배할지 가늠 |
| 2h | R_c vs θ · 1 차 (빨강) 3 점 · 2 차 (파랑) 3 점 · θ ≈ 67–123° [판독] | 각도보다 시기 · 국소 상태가 가른다 · 2a/2c 12 배 차 |
| 2i | A_SEM vs θ · 3.34–4.13 × 10⁴ nm² [판독] | 사영 겹침 ≈ d₁d₂/sin θ 확인 [카드 산술] · 실제 접촉 면적 아님 |
| 3a | 평균 R_c 1 차 ≈ 4.6 · 2 차 ≈ 1.37 × 10⁴ Ω · 오차막대 ≈ 표본 SD · "70.5% reduction" [인쇄] | 전류 이력이 R_j 를 바꿀 수 있다는 정황 (교란 있음) |
| 3b,c | 접합 "vdW contact" → "Strengthened" · MWCNT-1 "Broken" | 융합 접합의 기계 강도 > 관 결함부 — 정성 |
| 4a | 접촉했는데 열린 회로 (5 μm) | p_open > 0 의 근거 (n = 1) |
| 4b–e | 같은 배치 TEM: 축 굽힘 (200 nm) · 표면 부착물 (200 nm) · 지름 변동 / 층간 무질서 (50 nm) · 표면 비정질 탄소 (50 nm) | 접합 저항 흩어짐의 후보 원인 (정성) · 측정 쌍 아님 |

---

## 10. 비판 — 이 논문의 약한 곳 ★

① **표본이 한 쌍이다.** 정량 결론 (각도 의존 약함 · −70.5 %) 은 MWCNT 한 쌍 · 6 형태 (3 대 3) 에서 나왔다. 다른 쌍의 반복은 보고되지 않았고, "good repeatability" (p.5) 의 n 은 [미확인] 이다.

② **−70.5 % 의 교란.** 1 차 → 2 차 사이에 바뀐 것이 적어도 넷이다. (i) 누적 전류 이력 (저자가 꼽은 원인) · (ii) 스테이지 회전과 교차각 · (iii) 관 위의 접촉 자리 · (iv) 2b 는 붙은 조각을 거치는 다른 경로. 같은 자리 · 같은 각도에서 전류만 더 흘린 뒤 다시 재는 대조 시험이 없다 (예: 1a 형태로 되돌아가 재측정).
   - 게다가 관 비저항은 **모든 시험이 끝난 뒤** 한 번 쟀고 (p.4), 그 값을 모든 형태에 똑같이 적용했다. 저자 말대로 전류가 관을 어닐링했다면 1 차 시점의 관 저항은 계산값보다 컸을 것이고, 그만큼 1 차 R_c 가 **부풀려졌을** 수 있다. 감소율의 일부가 분석 방식에서 나올 수 있다는 뜻이다 (크기 미상).

③ **Joule 가열을 정량화하지 않았다.** Fig. 2 시험의 전류 · 전압 · 시간 · 온도가 없다. 유일한 전류 정보 (Fig. 1d) 로는 경로 전체 소비 전력이 ≲ 0.4 nW [카드 산술] 이고, 단일 관 측정 (Fig. 1f) 이 ≲ 11 nW 다. 이 정도로 결정성 개선 · 융합이 일어나는지에 대한 계산 · 측정 · 비교는 원문에 없다 — 근거는 [31] 인용뿐이다. 결론의 "sufficiently high electrical current" 는 값이 없다.

④ **2 단자 측정 · EBID 접점 미분리.** 전압계가 탐침–전극 전체에 걸린다 (Fig. 1b). W–CNT · CNT–Pt EBID 접점 저항은 R_p · R_e (금속 자체 · ≈ 10 Ω · < 1 Ω) 와 다른 양인데 따로 재지 않았다. 단일 관 측정 (1.1 × 10⁴ Ω) 에도 EBID 접점 두 곳이 들어가므로 비저항 · R_1D 가 과대 평가되고, R_c 의 W–CNT 접점 몫은 R_c 에 남는다. I–U 선형성은 비정류의 증거일 뿐 접점 저항이 작다는 증거가 아니다.

⑤ **비저항 인쇄값이 계산과 맞지 않는다** (§14 ①).

⑥ **MWCNT-1 의 비저항은 가정이다.** 방법 절 (p.2) 은 "measured the electrical resistivity of each sample" 이라 쓰고, 결과 절 (p.4) 은 "was assumed to be the same as that of MWCNT-2" 라 쓴다 (§14 ②). 지름이 다르고 (214 vs 164 nm), 저자 스스로 비저항이 길이 방향으로 불균일하다고 주장하는데 (p.4) 같은 값을 쓴 것이다. R_1D-1 은 작은 몫 (0.08–0.4 × 10⁴ Ω) 이라 영향은 제한적이다.

⑦ **A_SEM 해석.** A_SEM 은 위에서 본 두 관의 사영 겹침이다. 두 원기둥이 교차할 때 그 값은 기하적으로 d₁d₂/sin θ 이며 [카드 산술], θ = 66–123° 에서 3.51–4.18 × 10⁴ nm² 로 최대 19 % 만 변한다. 판독값 (3.34–4.13) 이 이와 ±13 % 안에서 맞는다. 따라서 "weak dependence ... may be caused by the large diameter difference" (p.4) 라는 설명 없이도 **좁은 각도 창 자체가 약한 의존을 만든다.** 또 사영 겹침은 실제 vdW 접촉 면적 (훨씬 작은 접촉 반점) 이 아니다. 각도 효과를 보려면 직각에서 훨씬 먼 (예: 거의 나란한) 배치가 필요했다.

⑧ **열린 회로의 원인은 정황이다.** TEM 은 같은 배치의 다른 관이고, 측정한 접합 자리를 본 것이 아니다. 또 SEM 관찰 · EBID 공정 중의 전자빔이 접합 자리에 탄소 오염층을 쌓을 가능성은 원문이 다루지 않았다 (일반적으로 알려진 전자빔 탄소 침착 현상 — 우리 지적이며 원문에 없음). 빔 조건 · 노출 시간이 [미확인] 이라 판단할 수 없다.

⑨ **하중 · 3D 위치를 모른다.** 접촉 하중은 제어 · 측정되지 않았다. θ 는 사영각이고, 3D 접촉 위치는 저자도 "challenging to precisely predict and control" (p.5) 라 인정한다.

⑩ **오차막대가 정의되지 않았다.** 표본 SD (n = 3) 로 재현되지만 (§3c) 원문에는 정의가 없다.

⑪ **망으로 이어지는 다리가 없다.** 접합 모형 · 길이 의존 · 망 스케일링이 없어 "reliable electrical percolation" 같은 결론 문장은 정성 권고에 그친다.

⑫ **문장 수준.** 초록 "up to 70.5%" 와 Fig. 3a 의 "Averaged" (§14 ③) · Fig. 4 캡션 (b)/(d) 엇갈림 (§14 ④) · "nanofilm sensor" (§14 ⑤) · "MWCNT-1 on MWCNT-2 were separately placed" (p.3 · 'and' 의 오기로 읽힘).

---

## 11. Post-processing — 논문이 쓴 분석 · 우리가 한 판독

**논문**
- I–U 점에 점선 직선을 맞춰 기울기를 R_tot · R_1D-2 로 함 (Fig. 1d,f · 맞춤 방법 [미확인]).
- 전류 방향을 바꿔 평균해 오프셋 제거 (p.3).
- 비저항 → 전도 길이별 R_1D → 빼기로 R_c (p.2 · p.4).
- SEM 영상에서 θ · A_SEM (p.4 · 방법 [미확인]).
- 평균 · 오차막대 (Fig. 3a · 정의 없음).
- 같은 배치 TEM 영상의 정성 분류 (Fig. 4b–e).

**이 digest (우리)**
- 크롭 4 장 모두 첨부로 봄. 정량 패널 6 개 (Fig. 1d · 1f · 2g · 2h · 2i · 3a) 를 가장 가까운 두 눈금 사이 보간으로 판독 (오차는 각 표에 적음).
- [카드 산술]: 비저항 재계산 · 길이당 저항 · 등가 길이 · R_c × A_SEM · d₁d₂/sin θ · 평균 · 표본 SD · Welch t · 상관계수 · 전력 상한.
- 쪽 그림 대조: p.4 의 비저항 글자 · 참고문헌 권 / 쪽 / 연도 (PDF p.7–8) — 글 층과 다른 글자는 찾지 못했다.

---

## 12. 적용 인사이트 ★ (Rint ② 탄소 섬유 접합 저항)

① **R_j 는 상수가 아니라 분포다.** 같은 쌍 · 같은 날에도 교차 R_c 가 25 배 흩어지고, 열린 접합이 섞인다. 복셀 유한체적 모형에서 R_j 를 한 값으로 두면 이 흩어짐을 놓친다 → 로그 분포 + 열린 비율 p_open 로 두고 감도 분석하는 형식을 권한다. 숫자는 이 논문 하나로 정하지 않는다.

② **접합 vs 섬유 저항의 무게.** 교차 접합 하나가 164 nm MWCNT 2.5–63 μm 와 같다 [카드 산술]. 복합 양극에서 섬유가 이웃 섬유와 만나는 간격이 이보다 짧으면 망 전도는 접합이 지배하고, 길면 섬유가 지배한다. 망 규모 판단의 기준선으로 쓸 수 있다 (간격 값은 우리 기하에서 가져와야 함).

③ **긴 접촉 (길이 비례 접합) 에는 쓸 수 없다.** 교차만 쟀다. 길이당 접합 컨덕턴스는 원문이 인용만 한 [22] (나란한 접촉 전기 전도도) · [18] (각도 · 겹침 의존) 을 찾아 따로 읽어야 한다 — 메인 세션에 읽기 목록 후보로 남긴다.

④ **표면 층이 접합을 끊는다 — 정성.** 비정질 탄소 층 · 부착물이 열린 회로의 후보 원인이라는 해석은 황화물 복합 양극에서 SE · PTFE 가 섬유 접합 사이에 끼어드는 상황과 형식이 닮았다. 그러나 원문 값은 맨 탄소 · 진공 조건이라 그대로 옮기지 않는다.

⑤ **전류 이력 · 열처리로 R_j 가 내려갈 수 있다 — 정황.** 셀 작동 전류에서의 Joule 효과와는 조건이 전혀 다르고, 이 논문의 −70.5 % 는 교란이 섞여 있다. '초기 활성화로 R_j 감소' 같은 주장의 근거로 쓰지 않는다.

---

## 13. 인용 가능 문장 (원문 그대로 · 인용 번호 위첨자는 [n] 으로 적음)

1. "structural non-uniformity, local curvature, and surface defects dominate ECR, overshadowing the impact of macroscopic contact geometry such as the crossing angle." (p.1 · Abstract)
2. "sustained current flow induces Joule heating, which can fuse the CNTs at the contact and reduce ECR by up to 70.5%, which is supported by the bonded junction after the separation." (p.1 · Abstract) — 'up to' 는 평균값 (§14 ③)
3. "It was also found that under certain contact conditions, an open circuit persists despite physical contact, which is attributed to the presence of an amorphous surface layer." (p.1 · Abstract)
4. "For one-dimensional (1D) materials such as carbon nanotubes (CNTs), van der Waals (vdW) interactions govern the contact formation and conduction at junctions." (p.1)
5. "Most existing studies are performed at the network composite level and focus on the collective electrical resistance of numerous contact junctions.[3,11] In contrast, studies on a single contact junction are scarce, despite their critical importance." (p.1)
6. "However, it remains unclear whether physical contact necessarily guarantees electrical conduction." (p.2)
7. "Moreover, compared with thermal transport, the electrical current itself can modify the local structure of the junction through Joule heating[25–27] and electromigration effects, which have rarely been directly observed in real time." (p.2)
8. "The electrical contact resistance is extracted by subtracting the electrical resistance of each sample from the total electrical resistance of two samples in contact." (p.2)
9. "Rtot = Rp + R1D-1+Rc + R1D-2 + Re" (p.2) — 원문의 유일한 식
10. "Since Rp and Re were measured to be around 10 Ω and less than 1 Ω, respectively, both are much lower than the resistance of the two contacting samples and can therefore be considered negligible." (p.2)
11. "After the two MWCNTs came into contact, we raised the probe slightly and observed that the two MWCNTs did not separate, while there was displacement at the contact junction, indicating the presence of a strong vdW force." (p.2)
12. "This suggests that any potential barriers at the tungsten probe–CNT and CNT–Pt electrode interfaces are either small or sufficiently thin for carrier tunneling, so the series resistance of two CNTs in contact dominates the transport." (p.2)
13. "The motion resolution of the piezoelectric manipulator is 0.5 nm in the left/right direction, 0.2 nm in the up/down direction, and less than 0.05 nm in the in/out direction." (p.2)
14. "The effect of the offset voltage was eliminated by changing the current direction and averaging the electrical resistance." (p.3)
15. "Note that during each electrical test, the current along the two MWCNTs in contact causes Joule heating along them to improve their crystalline structures.[31]" (p.3–4) — 측정 아닌 단정
16. "The conduction length and diameter of MWCNT-2 were measured to be 12.3 μm and 164 nm, respectively, and the electrical resistivity of MWCNT-2 was obtained to be 7.49 × 10^4 Ω m." (p.4) — 인용 시 §14 ① 함께
17. "The electrical resistivity of MWCNT-1 was assumed to be the same as that of MWCNT-2." (p.4)
18. "It is found that the electrical contact resistance is dominant for most morphologies." (p.4)
19. "The farther the crossing angle deviates from a right angle, the larger the effective contact area becomes.[10,18,32] However, as shown in Fig. 2(h), the measured Rc shows a weak dependence on the crossing angle (θ) between the electrical conduction segments of the two MWCNTs." (p.4)
20. "the overlapping of the two MWCNTs in the SEM image (ASEM) also shows a weak dependence on the crossing angle, which may be caused by the large diameter difference between the two MWCNTs." (p.4)
21. "Figure 3(a) emphasizes the significantly reduced ECR of about 70.5% after rotating the SEM stage, which is likely attributed to factors beyond the crossing angle." (p.4)
22. "The imperfect contact between the outer layers and the involvement of less conductive shells in current transport as well as the defect-enriched regions can lead to increased local resistance, which is much more complicated than the thermal transport measurement.[10,32,33]" (p.4)
23. "Especially, each electrical test takes several minutes, ensuring sufficient annealing time." (p.4)
24. "When we attempted to separate the two CNTs, the mechanical strength of the fused junction exceeded that of a defective region in MWCNT-1, leading to its fracture." (p.5)
25. "We observed this phenomena with good repeatability." (p.5)
26. "Subsequently, the circuit was again disconnected, and the contact morphology was re-examined, showing no noticeable change." (p.5)
27. "since the SEM observation provides only a top-view image while the probe movement occurs in three dimensions, it is challenging to precisely predict and control the exact position of the vdW contact." (p.5)
28. "This observation indicates that physical contact between the CNTs is a necessary but not sufficient condition for electrical conduction." (p.5)
29. "Unlike metallic junctions, the electronic transport across CNT–CNT contacts is highly sensitive to local atomic alignment, surface contamination, and structural disorder, which can locally suppress carrier transmission even under apparent geometric contact." (p.5)
30. "These attached impurities act as potential scattering centers and tunneling barriers, impeding charge transfer when two CNT surfaces come into contact." (p.5)
31. "The amorphous carbon acts as an insulating barrier, hindering direct electronic coupling between adjacent CNTs and increasing the contact resistance." (p.6)
32. "Therefore, the absence of electrical conduction, despite apparent contact, arises from the combined effects of structural defects, local disorder, and imperfect atomic registry at the interface." (p.6)
33. "Improving surface cleanliness, reducing structural disorder, and enhancing the crystallinity are crucial for achieving reliable electrical percolation in CNT-based assemblies." (p.6)
34. "The overall I–U characteristics exhibit linear and symmetric behavior without noticeable rectification, indicating that the entire W-CNT-CNT-Pt conduction path behaves in a nearly ohmic manner." (p.6)
35. "When a sufficiently high electrical current is applied, Joule heating at the junction can induce interfacial fusion between CNTs, strengthening the contact while causing fracture at weaker regions of the tubes." (p.6)
36. "This method can also be extended to Ag nanowires as well as other 1D materials." (p.6)

**우리 요약 문장 (원문 아님 · 랩 표기 초안)**
- "For a single crossed MWCNT–MWCNT van der Waals junction (diameters 214/164 nm) measured in situ in an SEM, the extracted contact resistance ranged from 2.2 × 10³ to 5.6 × 10⁴ Ω within one tube pair, and one of eight reported contacts was electrically open (Li et al., AIP Adv. 16, 025311, 2026)."
- "Li et al. (2026) report no junction model, no contact-length dependence and no network-scale scaling; their values are per-junction resistances (Ω) of crossed contacts only."

---

## 14. 주의 / 한계 (인용 규율)

**인용 규율**
- R_c 값은 '한 쌍 · 교차 · SEM 진공 · 하중 없음 · 온도 미기재 · 전류 이력 섞임 · MWCNT (214/164 nm · Hodogaya)' 꼬리표와 함께만 인용한다. 'CNT 접합 저항은 ~10⁴ Ω' 같은 일반화를 하지 않는다.
- −70.5 % 를 'Joule 융합이 접합 저항을 70.5 % 낮춘다' 로 인용하지 않는다. 형태 · 각도 · 자리 · 전류 이력이 함께 바뀐 두 묶음의 평균 차이다.
- 비저항 7.49 × 10⁴ Ω m 는 인용하지 않는다 (① 참조).
- 열린 회로의 원인 (비정질 층) 은 '저자 해석 · 같은 배치 TEM 근거' 로만 쓴다.
- 접촉 길이 의존 · 망 스케일링 · 접합 모형은 '원문에 없음' — 이 논문을 그 근거로 들지 않는다.
- 우리 DFT 값과 섞지 않는다 (축이 다름).

**원문 내부 불일치**
① **비저항 — 인쇄값과 같은 쪽 숫자의 산술이 맞지 않는다.** p.4: R = 1.1 × 10⁴ Ω · L = 12.3 μm · d = 164 nm · ρ = "7.49 × 10⁴ Ω m" (쪽 그림 PDF p.5 에서도 '10⁴' 로 보이고 '−' 는 보이지 않는다 — 작은 위첨자라 해상도 한계는 있다).
   - [카드 산술] 속 찬 원기둥: ρ = R·πd²/(4L) = 1.1 × 10⁴ × 2.112 × 10⁻¹⁴ m² / 1.23 × 10⁻⁵ m = **1.89 × 10⁻⁵ Ω m**. 인쇄값과 약 4 × 10⁹ 배 차이다.
   - 역으로 7.49 × 10⁴ Ω m 를 넣으면 R ≈ 4.4 × 10¹⁶ Ω 가 되어 Fig. 1f 의 1.1 × 10⁴ Ω 와 맞지 않는다.
   - 참고: 단면을 π d² 로 넣으면 (반지름 자리에 지름) 7.56 × 10⁻⁵ Ω m 로 가수가 7.5 근처가 된다. 우연일 수 있어 원문이 어떤 계산을 했는지는 단정하지 않는다 → [미확인]. 우리 산술은 인쇄된 R · L · d 만으로 했다.
② **MWCNT-1 비저항 — 측정했다는 방법 서술과 가정했다는 결과 서술.** p.2 "we moved the probe to separate the two samples and measured the electrical resistivity of each sample" ↔ p.4 "The electrical resistivity of MWCNT-1 was assumed to be the same as that of MWCNT-2." Fig. 1 캡션도 "(f) I–U curve of electrical resistance measurement of individual MWCNTs" (복수) 지만 곡선은 R_1D-2 하나뿐이다.
③ **'up to' vs '평균'.** 초록 (p.1) "reduce ECR by up to 70.5%" ↔ p.4 "about 70.5%" · Fig. 3a 캡션 "Averaged electrical contact resistance of the first and second tests, which shows a 70.5% reduction". 70.5 % 는 평균 대 평균이다. 개별 짝의 최대 감소는 더 크다 (예: 1b → 2a = 1 − 2.2 × 10³ / 5.6 × 10⁴ = 96 % [카드 산술] · 같은 접합 아님). 인쇄 R_c 로 다시 센 평균 감소율은 70.1 % [카드 산술] 이며 반올림 범위 안이다.
④ **Fig. 4 캡션 ↔ 본문 · 패널 글자.** 캡션 "(b) diameter fluctuation and axial bending ... (d) interlayer disorder and wall distortion" ↔ 본문 p.5 "the diameter fluctuation of the MWCNT shown in Fig. 4(d)" 그리고 패널 글자 (b) "Axis bending" · (d) "Diameter fluctuation" + "Interlayer disorder/wall distortion". 지름 변동이 (b) 와 (d) 에 엇갈려 배정됐다.
⑤ **'nanofilm sensor'.** p.3 "to detect the current and voltage across the nanofilm sensor" — 이 실험에는 나노막 센서가 없다. 선행 측정 서술 (Refs. 20, 28–30) 이 남은 것으로 읽힌다 [해석].
⑥ **'contact geometry' 의 양면.** 초록은 R_c 가 "overshadowing the impact of macroscopic contact geometry" 라 하고, 결론 (p.6) 은 "highlighting the dominant influence of local defects, surface cleanliness, and contact geometry" 라 한다 — 같은 말이 양쪽에 쓰였다 (국소 vs 거시 기하로 읽으면 모순은 아님).

---

## 15. 기법 용어 미니사전

- **ECR (electrical contact resistance) · R_c**: 두 물체가 맞닿은 자리에서 생기는 추가 저항. 이 논문에서는 접합 하나당 Ω 이며 면적 · 길이로 정규화하지 않았다.
- **vdW 접촉**: 화학 결합 없이 반데르발스 힘으로 붙은 접촉. CNT 사이에서는 벽 간격 수준으로 가까워지고, 전자는 터널링으로 건넌다.
- **교차 (crossing) vs 나란한 (aligned / parallel) 접촉**: 두 관이 각도를 두고 X 자로 만나는 접촉 vs 나란히 길게 붙은 접촉. 후자는 겹침 길이에 비례하는 전도가 기대되는 배치인데, 이 논문은 전자만 쟀다.
- **EBID (electron-beam induced deposition)**: 전자빔으로 전구체 기체를 분해해 국소적으로 물질을 쌓는 기술. 여기서는 관을 탐침 · 전극에 붙이는 '용접' 으로 쓰였다.
- **2 단자 vs 4 단자 측정**: 2 단자는 전류를 흘리는 두 끝에서 전압도 재므로 도선 · 접점 저항이 함께 들어간다. 4 단자는 전압 단자를 따로 둬 이를 뺀다.
- **극성 반전 평균**: 전류 방향을 바꿔 잰 두 값을 평균해 열기전력 등 오프셋 전압을 없애는 방법.
- **Joule 가열 · 전류 어닐링**: 저항에서 I²R 로 생기는 열. 탄소 구조의 결함을 회복시키거나 계면을 융합시킬 수 있다고 알려져 있다 (이 논문은 [31] 인용).
- **전자이동 (electromigration)**: 큰 전류 밀도에서 전자의 운동량이 원자를 밀어 옮기는 현상 (p.2 서론에서 언급만).
- **A_SEM**: SEM 위에서 본 두 관의 겹친 사영 면적. 실제 접촉 면적이 아니다.
- **터보스트래틱 적층 (turbostratic stacking)**: 흑연 층이 층 사이 정합 없이 돌아가거나 어긋나 쌓인 상태.
- **격자 줄무늬 (lattice fringes)**: HRTEM 에서 결정 면이 만드는 줄무늬. 없으면 비정질로 판단한다 (Fig. 4e).
- **퍼콜레이션 (percolation)**: 망에서 연결 경로가 처음 생기는 임계 현상. 이 논문에서는 결론 문장에만 등장한다.

---

## 16. 참고문헌 (Rint ② 에 걸리는 것 · 원문 그대로 · PDF p.7–8 쪽 그림과 대조) · 다른 카드와의 연결

- [3] J. Chen, L. Yan, W. Song, and D. Xu, "Interfacial characteristics of carbon nanotube-polymer composites: A review," Composites, Part A 114, 149–169 (2018).
- [10] D. Li, K. Takahashi, and Q.-Y. Li, "Mastering thermal transport across carbon nanotube contacts through morphological control," Commun. Mater. 5, 86 (2024).
- [11] P. N. Nirmalraj, P. E. Lyons, S. De, J. N. Coleman, and J. J. Boland, "Electrical connectivity in single-walled carbon nanotube networks," Nano Lett. 9, 3890–3895 (2009).
- [18] C. J. Barnett et al., "Experimental measurement of angular and overlap dependence of conduction between carbon nanotubes of identical chirality and diameter," Nano Lett. 19, 4861–4865 (2019).
- [22] H. Hamasaki, S. Nagahama, and K. Hirahara, "Electrical conductivity of a single parallel contact between carbon nanotubes," Nanoscale 14, 11529–11534 (2022).
- [25] L. Dong et al., "Effects of local Joule heating on the reduction of contact resistance between carbon nanotubes and metal electrodes," J. Appl. Phys. 101, 024320 (2007).
- [27] A. T. Bellew, H. G. Manning, C. Gomes da Rocha, M. S. Ferreira, and J. J. Boland, "Resistance of single Ag nanowire junctions and their role in the conductivity of nanowire networks," ACS Nano 9, 11422–11429 (2015).
- [31] X. Gong et al., "A viable method to enhance the electrical conductivity of CNT bundles: Direct in situ TEM evaluation," Nanoscale 12, 13095–13102 (2020).
- [32] D. Li, K. Takahashi, and Q.-Y. Li, "Measuring interfacial thermal resistance across carbon nanotubes with in-situ electron microscopy: Unexpected reduction upon detachment and two orders of magnitude variations across diverse morphologies," Int. J. Heat Mass Transfer 233, 126047 (2024).
- [33] Q. Y. Li et al., "Measurement of thermal contact resistance between individual carbon fibers using a laser-flash Raman mapping method," Carbon 141, 92–98 (2019).

**연결**: 이 실행에서는 다른 litdb digest 를 볼 수 없다. 메인 세션이 할 일은 두 가지다. ① 같은 묶음 (`litdb/inbox/rint_junction_20261201/` · 이 편은 '3.') 의 다른 편들과 R_j 값 · 조건을 나란히 놓기 · ② [18] · [22] · [27] 이 litdb 에 있는지 확인하고, 없으면 '접촉 길이 의존 · 망 스케일링' 질문의 읽기 후보로 올리기. 이 편 안에서 그 문헌들의 수치는 인용되지 않았다.

<!-- 끝 보고
slug: li2026_insitu_em_mwcnt_contact_transport
크롭 4 장 (본 것 4 / 안 본 것 0) — fig_1 · fig_2 · fig_3 · fig_4 모두 첨부로 봄 · 표 0 · SI 없음 · 정량 패널 6 개 판독.
핵심 값: ① 단일 MWCNT–MWCNT 교차 접합 R_c 2.2×10³ – 5.6×10⁴ Ω (한 쌍 · 6 형태 · Fig. 2a–f [인쇄]) · ② 평균 4.6 → 1.37 ×10⁴ Ω = −70.5 % [인쇄] (산술 −70.1 %) · ③ MWCNT-2 1.1×10⁴ Ω / 12.3 μm / d 164 nm → 894 Ω μm⁻¹ [카드 산술 · 상한].
원문 내부 불일치: ① 비저항 인쇄 7.49×10⁴ Ω m ↔ 같은 쪽 R·L·d 산술 1.89×10⁻⁵ Ω m (p.4) · ② 방법 '각 시료 비저항 측정' (p.2) ↔ 결과 'MWCNT-1 은 같다고 가정' (p.4) · ③ 초록 'up to 70.5%' ↔ Fig. 3a '평균' · ④ Fig. 4 캡션 (b) 'diameter fluctuation' ↔ 본문 · 패널 글자 (d) · ⑤ p.3 'nanofilm sensor' (이 실험에 없음).
남은 [미확인]: Fig. 2 시험의 전류 · 시간 · 온도 (Joule 주장의 정량 근거) · EBID 전구체와 접점 저항 · SEM 가속 전압 / 진공도 / 표준 저항값 · MWCNT 등급 · A_SEM 측정법.
못 한 것: 다른 litdb digest · talks 대기열 대조 (파일 못 봄) · 화소 단위 확대 판독 (크롭 해상도 한계 — TEM 비정질 층 두께는 판독 못 함).
INDEX 행 제안: | li2026_insitu_em_mwcnt_contact_transport | in situ SEM 단일 MWCNT–MWCNT 교차 vdW 접합 R_c 2.2×10³–5.6×10⁴ Ω (한 쌍 · 6 형태 · 2 단자) · 형태 변경 뒤 평균 −70.5 % (Joule 어닐링 해석 · 교란 있음) · 접촉해도 열린 회로 1 건 · 접합 모형 · 접촉 길이 의존 · 망 스케일링 없음 · Rint ② R_j 소환값 후보 | exp | ✅ |
comparison_vs_ours 에 넣을 점: 없음 (물성 4 축 해당 없음 · 우리 [D] 에 탄소 접합 값 없음) — Rint ② 노트에 'R_j 분포 + 열린 비율' 형식의 근거와 교차 접합 소환값으로만.
-->
