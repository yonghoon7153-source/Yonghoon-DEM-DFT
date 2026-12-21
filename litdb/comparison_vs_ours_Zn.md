# 🔋 문헌 ↔ 우리 계획 — Zn 배터리 축 (채정 트랙 · 2026-12-21 개설)

> **우리 계산은 아직 없다.** 그래서 이 문서의 비교 칸은 '우리 값' 이 아니라 **'우리 계획'** = `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` §2 (계산 설계 초안) 다.
> 계획이 바뀌면 §2 가 정본이고 이 문서의 '우리 계획' 칸은 그 날짜의 요약이다 — 다르면 §2 를 따른다.
> **문헌 수치는 소환값** — 우리 값 (나중에 생길 것) 과 같은 칸에 넣지 않는다 · 그림에서만 읽은 값은 `figure-read ≈`.
> 축 소속 = `litdb/topics.json` 태그 `Zn-battery` · 인덱스 = `INDEX_ZN.md` (생성물) · 카드 더하는 법 = `litdb/README.md` § Zn 배터리 축.
> 행은 **덧붙이기만** 한다 (남의 행은 고치지 않는다 — 틀렸으면 그 카드 쪽에 적고 보고) · 칸 안의 `|` 는 `\|` 로.

## 0. 우리 계획 한눈에 (§2 요약 · 2026-12-21)

- **공통 틀**: 분자 덩어리 + 연속 용매 (implicit water) · ORCA 6.1.1 · r2SCAN-3c (Opt + Freq) 가 출발점 (SDCP · PTFE 설정 · 허브 §3).
- **모형**: PAA = 아크릴산 n 량체 (끝 CH₃ 마감 · **n = 3 기본**, n = 1–4 수렴 시험 · 문턱 안 0.05 eV) · **–COOH 꼴과 –COO⁻ 꼴을 따로** · PVDF = (CH₂–CF₂)₃ (같은 등뼈 길이) · 셀룰로스 = 셀로비오스 (셀로트리오스 확인) · Zn²⁺ = [Zn(H₂O)₆]²⁺ · 요오드종 = I₂ · I₃⁻ (· I₅⁻).
- **보고량**: ① 리간드 **교환** [Zn(H₂O)₆]²⁺ + L → [Zn(H₂O)₅L] + H₂O 의 ΔE · ΔG (용매 안) 가 주 · 진공 결합은 문헌 비교용 곁 ② **단계 탈용매화** (첫 물 하나가 핵심 · '기체에서 여섯 다 떼는 합' 은 같은 축에 안 놓음) ③ **ESP** (같은 등치면 · 같은 색 눈금 · V_s,min · V_s,max) ④ **요오드종 결합** (I₂ 할로겐 결합 · I₃⁻ 음이온 — 흡착과 전하 배척을 갈라서) ⑤ **투과 장벽** (모형 미정 — 정하기 전 계산 안 함) · **분광** (COO⁻ Δν · I₃⁻ ≈ 110 · I₅⁻ ≈ 160 cm⁻¹ 은 유무 · 이동 방향으로만) · **MD** (고전 역장 · UMA · AIMD 중 미정).

## 1. 보고량별 비교 — 문헌이 한 것 · 우리 계획 · 설계에 반영할 것

칸 뜻: **방법** = code · 범함수 · 기저 · ECP (Zn · I) · 분산 · 용매 모형 · **모형** = 덩어리 (토막 길이 n · 끝 마감 · 전하 · COOH/COO⁻) · **반응식 · 기준** = 정확한 식과 기준 상태 (Zn 원자 대 Zn²⁺ · 수화 대 맨 이온 · E 대 G · BSSE) · **값** = 소환값 (단위 · 그림 판독이면 figure-read ≈).

### ① Zn²⁺ 결합 · 리간드 교환 에너지

| slug | 방법 | 모형 | 반응식 · 기준 | 값 (소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `cho2026_eipc_zn_anode_azib` | VASP 6.2.0 · PAW-PBE + D3(BJ) · 450 eV · VASPsol (ε 78.4) | 고분자–GO 흡착 (monolayer · bilayer) · Zn(002) 4 층 슬랩 (아래 2 층 고정) · 고분자 토막 길이 · COOH/COO⁻ 상태는 카드에 없음 | 결합 = 슬랩 E (반응식 · BSSE · 부호 약속 카드에 없음) · Zn²⁺ 흡착 = Zn 표면 위 (Zn²⁺ 맨 이온인지 수화인지 카드에 없음) | PAA–GO −1.498 · PVDF–GO −0.412 · CMC–GO −0.602 eV (Fig. 3a · monolayer) · bilayer PAA −1.850 · CMC −2.411 (Fig. S26) · Zn²⁺ 흡착 bare Zn −6.23 → EIPC −7.42 eV (Fig. 4h) | 같은 PVDF ↔ PAA 비교지만 GO 위 진공 · 슬랩 결합이라 우리 주 보고량 (용매 안 교환 ΔG) 과 다른 양 → 문헌 비교 곁 칸에만 · 자세 따라 순서가 뒤집히므로 (CMC) 우리도 '시작 구조 K 개 중 최저' 규칙을 먼저 적는다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | Gaussian09 E.01 · B3LYP-D3(BJ) · def2-SVP (opt · freq) // def2-TZVPP (SP) · I = def2 ECP · SMD 물 · Shermo G (298.15 K) | PES · PVP 단량체 (중성) · Zn²⁺ 은 맨 이온 | 결합 = E(복합체) − E(조각) (BSSE · 형태 탐색 미기술) | PES 단량체–Zn²⁺ −0.49 · PES–H₂O −0.26 eV (Fig. 2e) · H₂O–Zn²⁺ figure-read ≈ −19.4 kcal/mol (Fig. S26 · 수준 · 용매화 미기술) | 범함수 · 기저 · ECP · SMD 조합이 우리 ORCA 설정의 대조 후보 · Zn²⁺ 맨 이온 결합은 정전기가 거의 다라 우리 계획대로 교환 ΔG 로 옮겨 낸다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |

### ② 탈용매화 (단계별 · 전체)

| slug | 방법 | 모형 | 반응식 · 기준 | 값 (소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `cho2026_eipc_zn_anode_azib` | [Zn(H₂O)ₙ]²⁺ (n = 6 · 5 · 4 · 3) ORCA B3LYP/def2-TZVP 최적화 → VASP (PBE-D3(BJ) · VASPsol) 재이완 | Zn(002) 슬랩 (bare · EIPC 막) 위 수화 Zn²⁺ | 단계 ΔE (6→5 · 5→4 · 4→3) · E (G 아님) · 뗀 물의 기준 상태는 카드에 없음 | bare 0.324 / 0.405 / 0.032 eV · EIPC −0.094 / 0.584 / 0.058 eV (Fig. 4g) · 실험 Arrhenius E_a 28.23 → 9.44 kJ/mol (R_ct · Fig. 4c — DFT 아님) | 우리 계획 ② 와 같은 '단계 · 첫 물' 꼴 · 다른 점 = 슬랩 표면 위 · E 만 → 우리는 용매 안 클러스터 ΔG 로 내고 E 를 곁에 · 실험 E_a 와 DFT 단계 ΔE 는 같은 축에 안 놓는다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `wu2026_dilute_electrolyte_zn_calendar_aging` | VASP · PBE + D3 · PAW · 400 eV · VASPsol (ε 78.4 · Debye 3.0 Å) · CI-NEB + dimer · COHP | Zn 슬랩 + 명시 Zn²⁺ 1 개 + 물 (이완 뒤 CN 4) | Volmer (H₂O* → H* + OH⁻) 장벽 · 탈용매화가 아니라 용매화 물의 반응성 | 장벽 자유수 1.207 · 첫 껍질 0.601 · 둘째 껍질 0.700 eV (Fig. 2a Source Data) · −ICOHP(O–H) 3.94 → 2.30 eV (Fig. S1c,d) · ⚠ Table S1 ΔG −0.724 kcal/mol 은 인용값 (ref 7) — 계산값 아님 | 명시 Zn²⁺ 가 이완 뒤 CN 4 로 떨어졌는데 서술은 CN 6 전제 → 우리 첫 검증 계산 (허브 §4) 에서 이완 뒤 첫 껍질 CN 을 세어 선언한다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |

### ③ ESP (정전 퍼텐셜 지도)

| slug | 방법 | 모형 | 등치면 · 색 눈금 (단위) | 값 (V_s,min · V_s,max · 소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `cho2026_eipc_zn_anode_azib` | ORCA B3LYP/def2-TZVP (분자 MEP) | PVDF · CMC · PAA (토막 길이 카드에 없음) | 등치면 · 색 눈금 단위 카드에 없음 (Fig. S24) | V_s,min · V_s,max 값 카드에 없음 | 같은 세 바인더 (PVDF · PAA · 셀룰로스계 CMC) 의 MEP 선례 · 우리 계획 ③ 은 같은 등치면 · 같은 눈금 · 값을 같이 싣는다 (원문 Fig. S24 를 보고 확인 필요) (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | Gaussian09 B3LYP-D3(BJ) · RESP (Multiwfn) · VMD | PVP 단량체 · PVP–I₂ (Fig. S2 — 카드가 안 본 그림) | 등치면 · 색 눈금 단위 카드에 없음 | ESP 양의 −CH₂ 자리에 I₃⁻ 결합 −0.18 eV (Fig. 3a) | ESP 로 I₃⁻ 자리를 고르고 결합을 낸 꼴 = 우리 계획 ③ → ④ 순서와 같다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | Gaussian16 · B3LYP-D3(BJ)/def2-SVP 최적화 · ESP 극값 = Multiwfn (파동함수 수준 미기술) · **용매 없음** (원문 SI p.5 명시) | CMC (–CH₂COO⁻ · 전하 −1) · CTS (–NH₂ 중성 · 양성자화 꼴 없음) · HTCC (–N⁺(CH₃)₃ · +1) — 단량체 (n = 1) 로 보임 · 짝이온 없음 (그림 1a 구조식 판독 · 글로는 없음) | 등치면 값 없음 · 색 눈금 a.u. · **분자마다 자기 극값을 끝으로** (공통 눈금 아님) · HTCC 색 막대 표지 위아래 거꾸로 | ESPmax / min (a.u.) CMC −0.017 / −0.199 · CTS +0.069 / −0.046 (min 은 그림 안만) · HTCC +0.156 / +0.035 (Fig. 1a · p.2) = (kcal/mol · 카드 산술 ×627.51) −10.7 / −124.9 · +43.3 / −28.9 · +97.9 / +22.0 | 반면교사 — 분자마다 색 끝값이 달라 그림 색으로는 못 견준다 · 전하 다른 덩어리 (−1 / 0 / +1) 의 ESP 는 전하가 색을 다 덮는다 → 우리 ③ 은 한 눈금 · 끝값 고정 · 등치면 값 캡션 · a.u. + kcal/mol 병기 · COOH 꼴끼리 · COO⁻ 꼴끼리 따로 견준다 |

### ④ 요오드종 (I₂ · I₃⁻ · I₅⁻) 결합 · 흡착

| slug | 방법 | 모형 (기판 · 덩어리 · 주기 슬랩) | 반응식 · 기준 | 값 (소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | Gaussian09 B3LYP-D3(BJ)/def2-TZVPP//def2-SVP · I def2 ECP · SMD 물 · Shermo G | PVP 단량체 (NVP) · 단일 사슬 (단량체 3 개) · 이중 사슬 (그 2 개) · 중성 | 결합 = E(복합체) − E(조각) (BSSE 미기술) · ΔG₁: I⁻ + I₂ → I₃⁻ · ΔG₂: I⁻ + PVP–I₂ → PVP–I₃⁻ (표준상태 보정 미기술) | 결합 I⁻ / I₂ / I₃⁻ = 단량체 −0.066 / −0.226 / −0.177 · 단일 사슬 −0.130 / −0.393 / −0.389 · 이중 사슬 −0.657 / −0.879 / −0.843 eV (Fig. S3) · ΔG₁ −0.13 · ΔG₂ −0.09 eV (SI p.4) | 사슬을 늘리면 I₂ · I₃⁻ 결합이 같이 커져 차이 (ΔΔG) 는 +0.05 · +0.004 · +0.04 eV 로 거의 안 변한다 (카드 산수) → 우리 n 수렴 시험은 한 종 결합이 아니라 **보고량 (교환 · ΔG) 자체**에 건다 (허브 §2 n 줄과 같음) · 중성 I₂ 와 음이온 I₃⁻ 를 갈라 보고하는 계획과도 맞다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | Gaussian16 · B3LYP-D3(BJ)/def2-SVP 최적화 + 진동 // M06-2X-D3/def2-TZVP 한 점 · I 의 ECP 미기술 (def2 기저면 def2-ECP) · **기체상** | 같은 세 단량체 덩어리 (CMC −1 · CTS 0 · HTCC +1) × I₂ · I⁻ · I₃⁻ · I₅⁻ · 결합 자세 하나씩 (배좌 탐색 미기술) | 정의식 · 기준 · E/G · BSSE · 복합체 전하 모두 없음 · 부호만 (음수 = 유리) | (eV) I₂ / I⁻ / I₃⁻ / I₅⁻ — CMC −0.30 / +1.11 / +0.94 / +0.87 · CTS −0.15 / −1.09 / −0.69 / −0.42 · HTCC −0.23 / −3.38 / −3.24 / −3.14 (Fig. 1b · I₂ 값은 그림 안에만) | **가장 직접 쓰이는 반례** — 전하 띤 요오드종 값은 덩어리 알짜 전하가 정한다 (기체상 쿨롱 · 카드 해석) · 중성 I₂ 는 세 바인더가 −0.15 ~ −0.30 eV 로 비슷 → 우리 ④ 는 연속 용매 안 · I₃⁻ 는 '흡착' 과 '전하 배척' 을 갈라 보고 · PAA-COO⁻ + I₃⁻ 기체상 값은 CMC 처럼 양수 (밀어냄) 가 나올 수 있으니 '흡착 없음' 으로 읽지 않는다 · 원문도 'adsorption energy alone is insufficient' (p.3) |

### ⑤ 폴리요오드 투과 장벽 · 차단 모형

| slug | 방법 | 투과 모형 (NEB · 창 · 전하 배척 · MD) | 정의 · 기준 | 값 (소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | GROMACS 2018.8 고전 MD (⑦ 행 참조) | 2 층 탄소 슬랩 + PVP 삼량체 90 개 + 전해질 · I₃⁻ 개수 미기술 (그림 ≈12) | 장벽 계산 없음 · I₃⁻ 분포 · MSD 로 '가둠' 을 보임 | D(I₃⁻) 본문 3.83×10⁻⁴ (298 K) · 9.50×10⁻⁵ cm² s⁻¹ (253 K) ↔ 자기 MSD 그림 끝점 ≈6.6×10⁻⁶ · ≈1.5×10⁻⁶ (카드 산수 · figure-read ≈) · PVP 층 안 I₃⁻ figure-read ≈ 6/12 | 투과를 장벽이 아니라 MD 분포 · 확산으로 본 사례 — 우리 ⑤ 는 모형을 정하기 전 계산하지 않는다는 계획 그대로 · MD 로 갈 경우 I₃⁻ 힘장 출처 · MSD 창을 먼저 적는다 (이 논문의 빈칸) (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |

### ⑥ 분광 배정 (IR · Raman)

| slug | 측정 / 계산 | 종 · 상태 | 띠 배정 (cm⁻¹) | 근거 (그림 · 표 · 계산) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `cho2026_eipc_zn_anode_azib` | 측정 (FT-IR · Raman) | PAA–GO · PVDF–GO · CMC–GO | FT-IR O–H 신축 2800–3800 cm⁻¹ 청색 이동 (PAA–GO 수소결합) · Raman I_D/I_G PVDF 0.99 · CMC 0.96 · PAA 1.04 | Fig. 2a · 2b | COO⁻ · Zn 배위 띠 배정은 카드에 없음 → 우리 계획의 COO⁻ Δν 판정은 다른 문헌이 필요 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | 측정 (Raman · UV–vis) | 3 m ZnI₂ 전해질 · 충방전 양극 | Raman O–H 띠 중심 figure-read ≈ 3400 → 3510 cm⁻¹ (0 → 5 m) · 3 성분 ≈3280 · 3450 · 3550 · UV–vis I₃⁻ figure-read ≈ 292 · 362 nm · I₂ ≈447 nm | Fig. 4a,b · Fig. 5 (ex situ UV–vis) | I₃⁻ · I₅⁻ 저파수 Raman (≈110 · 160 cm⁻¹) 배정은 카드에 없음 → 우리 계획의 띠 근거는 다른 문헌 (발견 후보 E) (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | 측정 (Raman 532 nm · UV–vis · ATR FT-IR · XPS) · 계산 진동 0 | KI₃ 기준 · HTCC/Ix⁻ · CTS/Ix⁻ 침전 · in situ 셀 분리막 쪽 · CTS · HTCC 고분자 | Raman I₃⁻ 107 · I₅⁻ 169 (KI₃) → HTCC 102 · 149 · CTS 103 cm⁻¹ · in situ 점선 figure-read ≈ 110 · 165 · UV–vis I₃⁻ 290 · 350 nm · FT-IR HTCC C–N 1365 → 1335 · O–H 3465 → 3442 · CTS 아마이드 II 1590 → 1540 cm⁻¹ · XPS N 1s –N(CH₃)₃⁺ 402.52 → 402.01 eV | Fig. 2b · 2c · 2g · 5d · S4 · 표 S1 · S2 · p.3–5 | 우리 계획의 I₃⁻ ≈110 · I₅⁻ ≈160 자리와 같은 범위 · I₅⁻ 를 169 로 둔 문헌 기준과 흡착 뒤 −20 cm⁻¹ 이동 예 → 계산은 '자유 대 결합' 이동 방향만 받친다 (계획 그대로) · COO⁻ Δν 배정은 이 논문에 없음 |

### ⑦ MD (용액 · 고분자 계면)

| slug | 역장 · 코드 (고전 · AIMD · MLIP) | 상자 · 조성 · 농도 · 시간 | RDF · 배위수 정의 | 값 (소환값) | 우리 계획과 비교 → 설계에 반영 |
|---|---|---|---|---|---|
| `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | GROMACS 2018.8 · Zn²⁺ · SPC/E = Amber99SB · PVP · SO₄²⁻ = GAFF (Sobtop) · 전하 RESP2(0.5) · 이온 전하 ×0.70 · I⁻ · I₃⁻ 힘장 출처 미기술 | 5 × 5 × 10 nm³ · 벌크 ZnI₂ 432 · ZnSO₄ 72 · H₂O 8000 (3 m · 0.5 M) · NPT 253.15 / 298.15 K · 평형 10 ns + 생산 10 ns · dt 2 fs · 컷오프 1 nm | RDF · MSD · 수밀도 (GROMACS) · 수소결합 (각 < 30° · < 3.5 Å) · 배위수 자름 거리 · MSD 창 미기술 | 카드 §3c (D 단위 문제 ⑤ 행) | 우리 계획 MD 길 (가) 고전 역장의 가장 가까운 설정 선례 · 전하 ×0.70 · 힘장 출처 · MSD 창 · CN 자름 거리를 결과 전에 적는 것이 이 논문의 빈칸을 피하는 길 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |
| `zhu2026_zhs_precoverage_quasi_anode_free_zn` | 방법 미기재 (code · 역장 · 물 모델 · 상자 · 시간 전부) | 벌크 · 그래핀 표면 · ZHS 표면의 Zn(H₂O)₆²⁺ | RDF 원자쌍 라벨 없음 · CN 정의 없음 | 순서만 (ZHS 표면이 더 느슨한 배위 · Fig. 2c–e — 카드가 못 본 그림) | 반면교사 — 우리 MD 보고에는 RDF 쌍 · 첫 극소 자름 거리 · 역장을 꼭 싣는다 (2026-12-21 기존 카드 태그 · 값은 카드에서 소환) |

## 2. 방법 선택에 주는 교훈 (카드가 쌓이면 한 줄씩 · 근거 slug 를 단다)

| 교훈 | 근거 slug | 우리 계획 §2 의 어느 줄에 반영 |
|---|---|---|
| 사슬 길이를 늘리면 한 종의 결합은 크게 변해도 두 종의 차이 (ΔΔG) 는 거의 안 변할 수 있다 — 수렴 시험은 보고량 자체에 건다 | `meng2026_phase_inversion_binder_ultrathick_zn_iodine` | §2 사슬 길이 n (n = 1–4 수렴 · 문턱 0.05 eV) |
| 같은 고분자 쌍의 결합 순서가 자세 (monolayer · bilayer) 에 따라 뒤집힌다 — 자세 고르는 규칙을 결과 전에 | `cho2026_eipc_zn_anode_azib` | §2 '고르는 규칙 (시작 구조 K 개 중 최저 · 같은 규칙을 모든 종에)' |
| 명시 Zn²⁺ 를 넣고 이완하면 첫 껍질 CN 이 6 에서 4 로 떨어질 수 있다 — 이완 뒤 CN 을 세어 선언 | `wu2026_dilute_electrolyte_zn_calendar_aging` | §4 첫 계산 검증 ([Zn(H₂O)₆]²⁺ 연속 용매 이완) |
| MD 를 싣는다면 역장 · 물 모델 · 이온 전하 배율 · RDF 쌍 · CN 자름 거리 · MSD 창을 결과 전에 적는다 | `meng2026_phase_inversion_binder_ultrathick_zn_iodine` · `zhu2026_zhs_precoverage_quasi_anode_free_zn` | §2 MD 길 (가) — 고를 때 |
| 전하가 다른 덩어리 (−1 / 0 / +1) 를 기체상에서 음이온과 붙이면 결합 순서 · 크기가 알짜 전하 쿨롱 항으로 정해진다 — 같은 그림의 중성 I₂ 는 바인더 차이가 작다 · 원문도 '흡착 에너지만으로 가둠을 보장 못 한다' | `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | §2 ④ (연속 용매 안 · 흡착과 전하 배척을 갈라서) · §2 ① ('진공 결합은 전하 정전기가 거의 다') |
| ESP 를 분자마다 다른 색 끝값으로 그리면 그림끼리 못 견준다 (색 막대 표지 뒤바뀜도 생긴다) — 한 눈금 · 끝값 고정 · 등치면 값 · 단위 병기 | `wei2026_htcc_cationic_chitosan_binder_polyiodide_confinement_zn_i2` | §2 ③ (같은 등치면 · 같은 색 눈금) |

## 3. INDEX.md (SE 축) 에서 옮긴 정리 문장 — 원문 그대로 (2026-12-21)

> 세 카드 (cho2026 · wu2026 · zhu2026) 를 Zn 축으로 옮기며 손 큐레이션 `INDEX.md` 에서 뺀 행이다 (사용자 12-21 *'권고하는대로 해줘'*). 글자는 **한 자도 고치지 않았다** — 그때의 판단 · 정정 · '우리 축 매핑' (C1–C5 · ALZIB 협업) 은 그 날짜의 기록으로 읽는다.
> 빼기 전 위치: 518 행 = INDEX.md 표 "📥 작업 브랜치에서 회수 (정본 승격 2026-07-28, 2차)" (셋째 칸 = type) · 763 행 = INDEX.md 표 "🧪 수계 Zn 음극 / ALZIB 협업 축 (2026-09-03 신설)" (셋째 칸 = 축) · 764 행 = 같은 절 · 765 행 = 같은 절.

| slug | 논문 (INDEX.md 원문) | 축 / type (INDEX.md 원문) |
|---|---|---|
| `papers/cho2026_eipc_zn_anode_azib.md` | Cho 2026 (Energy Storage Materials 89 (2026) 105186, DOI 10.1016/j.ensm.2026.105186) — 전자-이온 폴리머 복합막(EIPC=GO+P | DEM |
| `papers/zhu2026_zhs_precoverage_quasi_anode_free_zn.md` | **Ruijie Zhu, Takashi Yabu, Cheng Yang, Shunyu Yao, Huijun Yang, Akira Nasu, Masaki Matsui, Hiroaki Kobayashi\*** (홋카이도대 / 상하이교통대), "**Pre-Coverage of Side Reaction Sites Enables Quasi-Anode-Free Rechargeable Aqueous Zinc Batteries**" — **Adv. Funct. Mater. 2026, 36, e23442**, DOI `10.1002/adfm.202523442` (online 2025-11-24, JST GteX JPMJGX23S1). **고전류 예비순환(20 mA cm⁻²·1 mAh cm⁻²·100 cyc)으로 탄소(GNP/Cu, "CuGr") 기판의 HER 활성자리를 ZHS(Zn₄(OH)₆SO₄·xH₂O)로 *선피복*** → 기생 HER 억제 → **평균 CE 99.94 %**(10 mA cm⁻²·1 mAh cm⁻²·2000 cyc; Cu 99.86 / CuGr 99.88 / CuStr 99.89) · 4 mAh cm⁻² 는 **99.74 %**(150 cyc, 미처리 2종은 단락) · Aurbach **99.93 %** · modified Aurbach **>1750 cyc, >99.9 %**. GC H₂: **CuGr 4.29→CuGrStr 0.28 %**, **Cu 3.31→CuStr 0.55 %**. 준-무음극(QAF) 셀 **≈520 Wh kg⁻¹**(⚠ 본문은 *theoretical*) · 57 cyc 92 % 유지, 감쇠 원인은 **ZMO 양극**(dQ/dV + operando XRD). ZHS 동정 = **PDF#00-039-0690**(2θ 미기재). | ⚠ **EXTERNAL(수계 Zn) · 협업 축** — 🎤 **`talks/do2026_bml_alzib_preconditioning.md` 슬 6 (G2) 의 정본.** ★★ **G2 원문 확정**: Cu 관련 "alloy" 는 본문 전체에서 **2회뿐**이고 둘 다 조건법 — *"only during the early stage **might** the current refer to a UPD or a surface alloying process"* + *"The improvement in CuStr **likely** arises not from ZHS passivation but from the formation of a surface alloy layer …[15]"*(=Hao et al., AFM 2020, 30, 2001263). **합금에 대한 자기 측정 0건**: Cu 쪽 XRD 없음 · Cu 2p 화학상태 분해 없음 · **Cu 2p 깊이프로파일 없음**(`Fig. S22` 는 O 1s·Zn 2p 만) · CuStr 단면 EDS 없음 · UPD 정량 없음 · **DFT 에 Cu 표면 0건**. 논문의 Cu 논리는 실제로는 **기하 논증**(평판 Cu 는 ZHS 가 표면을 통째로 덮어 해롭다 / 약한 3D 는 활성자리가 남는다, `Fig. S8a`). ★★ **DFT/MD 방법이 논문 어디에도 없다** — code·범함수·k-mesh·cutoff·용매·ΔG 보정·force field 전부 미기재(본문 전문에 `DFT`·`VASP`·`first-principles`·`PBE`·`k-point`·`plane-wave`·`pseudopotential`·`force field` **0건**; `functional` 은 "functional groups" 로만 나온다). 인쇄된 계산값은 `Fig. S2` 의 **ΔG(Gr(5×5)-H)=+2.618 eV / ΔG(Gr(5×5)(D)-H)=−0.216 eV** 뿐 ⇒ **절대값 인용 금지, 순서만**. ★ 우리 축 매핑: **C3(ΔG_H\*) 유일 직접 겹침**(단 Cu·CuZn·CuI 는 전부 공백=우리 자리) · **C2(zincophilicity) 겹침 0**(Zn 결합에너지 0건, 실험 대응물은 `Fig. 3a` 개시전위·`Fig. S14` i₀) · **C1(상 지문)** 은 상보 — 우리가 못 푼 **ZHS 를 PDF#00-039-0690 으로 특정**해 주고, 우리는 43° 부근 8상(1.47° 폭)·진단창 31–39° 를 준다. ⚠ 실측 불일치 4건(§14): 본문 "그래핀이 Cu 보다 HER 적다" ↔ GC 는 반대 · `Fig. S12` 단위 오기(J mol⁻¹ K⁻¹) · `Fig. S15a` 에서 CuStr 99.62 % > CuGrStr 99.48 % 미언급 · `Fig. S22` Cu 2p 부재. 그림 판독 **SI 24/33 열람, 본문 그림 `Fig. 1`–`Fig. 4` 는 이미지 미확보** |
| `papers/cho2026_eipc_zn_anode_azib.md` | (기존 항목 — 상세는 §"작업 브랜치에서 회수" 표) Cho 2026, *Energy Storage Mater.* 89, 105186 — **GO+PAA 복합막(EIPC)** 으로 Zn 금속 음극 보호, 2 M ZnSO₄. | ⚠ EXTERNAL(수계 Zn) · **이 축의 두 번째 편** — ZHS·HER 어휘가 겹치나 전략(코팅막)이 다르다 |
| `papers/wu2026_dilute_electrolyte_zn_calendar_aging.md` | **Haoyang Wu#, Bo Liu#, Dingyi Zhao#, Dongfang Cheng(DFT), Keyue Liang, Xintong Yuan, Kaixi Chen, Min-Ho Kim, Kaiyan Liang, Jung Tae Kim, Jiayi Yu, Tian-Yu Wang, Philippe Sautet, Yuzhang Li\*** (UCLA ChemE / CNSI / Chem), "**Dilute electrolytes for suppressing metal anode corrosion during calendar aging and cycling in aqueous zinc batteries**" — ***Nat. Commun.* (2026), Article in Press**(미편집본), DOI `10.1038/s41467-026-75100-x` (접수 2025-09-17 / 수락 2026-06-18, OA CC-BY). **관행과 반대로 염을 10× *희석*(0.1 M ZnSO₄)** 해 calendar aging 손실을 **24 h 35.6 % → 1.5 %** 로. 최종 **1Z5L = 0.1 M ZnSO₄ + 0.5 M Li₂SO₄ + 5 vol% DMF in D₂O**(풀셀 +0.05 M MnSO₄). 24 h 유지 **98.4 %**(1 M ZnSO₄ 64.4 %) · 7 d **84.9 %** · 기판별 graphite 98.0 / Ti 97.2 / Cu foam 93.7 % · 온도별 4 °C 98.8 / 25 °C 98.0 / 45 °C 96.1 % · 하프셀 CE **99.7 %**(220 cyc) · 대칭셀 **>1,500 h** · Zn‖LMO 4 C **3,300 cyc, 평균 CE 99.8 %** · 무음극 graphite‖ZMO 100 cyc **90.4 %**, CE 96.3 %. pH 3 M **3.5** → 0.1 M **6.5** → 0.01 M **7.04**. **TGC 분해**(이 논문 최고 데이터): 연속사이클 손실은 거의 전부 고립 Zn⁰ **0.50 %**(부식 0.003 %)인데 **24 h 정지 후 부식 Zn²⁺ 0.85 %** — *calendar 손실과 사이클 손실은 다른 기구*. SEI **~15 nm** core–shell(ZnO+Zn, ZnCO₃ C 1s 289.6 eV · N–H 402.0 eV). | ⚠ **EXTERNAL(수계 Zn) · 협업 축 · 이 축의 세 번째 편** — 🎤 `talks/do2026_bml_alzib_preconditioning.md` §11.3(b) *"계산할 양은 **calendar 축**에 걸어야 한다"* 의 **문헌 앵커**(덱은 citable=no, 이 논문이 정본). ★★ **1저자 질문 직답 — "CG-MD 인가?" ❌ 틀렸다. MD 가 0건이다**: CG-MD·all-atom MD·AIMD·MLIP·continuum 전부 없고 **전량 0 K 정적 DFT**. **VASP · PBE + D3 · PAW · 400 eV · 4×4×1 Γ · Zn(002) 3층 (4×4)=48 Zn · 아래 1층 고정 · 명시적 물 2층(개수 미기재) · VASPsol 선형 PB(ε 78.4, Debye 3.0 Å=**1 M**) · **EChO 정전위 −0.8 V vs SHE** · CI-NEB→dimer(0.05 eV/Å)**. 근거: Methods 전문에 `MD`·`force field`·`ensemble`·`MSD`·`RDF` **0건** + 저자기여가 "D.C. conducted DFT calculation" 한 줄 + Source Data `Fig 2A` 가 **RC 0–8 정수 9행**(궤적이면 수만 행). 계산값: Volmer 장벽 **pure H₂O 1.207 / Zn 1st 0.601 / Zn 2nd 0.700 eV**, ΔE **0.622 / 0.167 / 0.165 eV**; **−ICOHP(O–H) 3.94 → 2.30 eV**(`Fig. S1c,d` 인쇄값). ⛔ **RDF·배위수·MSD·D 0건** → 우리 MSD 2–50 ps 규약과 "안 맞는" 게 아니라 **비교 대상이 없다**. ⛔ **−ICOHP 절대값을 우리 ICOHP(Li–Cl) −1.86/−2.10 과 같은 표 금지**(부호규약·결합종·코드 전부 다름, LOBSTER 이름조차 미기재). ★ 우리 축 매핑: **C3(HER)의 업그레이드 목표점**(우리 C3 카드가 자인한 한계 4개 중 3개 — 속도론·EDL 전기장·명시적 물 — 을 이 방식이 해소) · **C4** 의 암시적용매 판 사양 · **C5** 를 표면 위에서 재는 두 번째 길(−ICOHP@O–H). ⛔ **우리 장비 재현 불가**: VASPsol·EChO 부재(우리는 QE) + ~110원자/~740가전자 정전위 NEB 7이미지 → gabia A6000 단일 GPU 로 **수 개월**. ⚠ **비판 12건**(§13): `Fig. 2c` 에서 **4 M 점(62.8 %) 누락**(3 M 52.2 % 보다 높아 단조성을 깬다, Source Data 확인) · `Fig. 4b` 7일 비교가 **1Z5L=graphite vs 대조=Cu 로 기판이 다름**(열 이름에만 표기) · `Fig. 5e` "80 % 유지" 는 비단조 궤적을 감춤(64.1→68.4→**42.4**→47.5 mAh g⁻¹) · **단일 배열·0 K·ΔE(ZPE 없음)** · 모델 **CN=4** vs 서술 **CN=6** · cutoff 400 eV 수렴시험 0건 · 용매모델은 **1 M** 인데 주장은 0.1 M(계산이 농도를 한 번도 안 바꿈) · 순수 물 낮은 j_corr 은 **IR 제한과 미분리** · **KIE(D₂O)를 계산으로 전혀 뒷받침 안 함**(순수 ZPE 효과인데 ΔE 만 계산) · Tafel α=0.13 이상 · **DFT 입력/구조 미공개**(Supplementary Data 1 부재) · **"cost-effective" 인데 용매 전량이 D₂O(99.96 % D)**. 그림 판독 **36장 중 8장**(`Fig. 1`–`Fig. 5`, `Fig. S1`, `S6`, `S9`) |

## 🗨️ Q&A 로그
