# 수영 2D K02 탈압 12팔 실행 기록 (`2026-12-07` · `hit2`)

> **표지**: **개발 자료 · A/F 상대 비교 전용 · 탈압 값 아님** (`DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `slim_3b_n64: true` · `full_memo32_stage3_complete: false` · `stage3_go: false` · `three_dimensional_go: false` · 결정안 r1 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` §5 준수). `e`는 U3 전 값이라 펠릿·문헌과 견주지 않으며, 2D 숫자·부호를 3D로 옮기지 않는다.

## 1. 실행·무결성 요약
- **등록·러너**: `suyoung_stepA2d_k02ul_r1_20261207` · `scripts/run_stepA2d_k02ul.py` (`sha256 = 8e76d323f25d57eaae1b7d797137e4a4679e0cc794fdbb26391a47e291cc371a`) · 핀 4파일 sha256 전수 일치
- **실행 환경**: `hit2` (`--workers 12 --same-machine-as-a2c`, CPU 20) · Python `3.14.4` · NumPy `2.5.5` · 스레드 변수 넷(`OMP`/`OPENBLAS`/`MKL`/`NUMEXPR`) = `1` · 벽시계 `9095.83 s` (약 2.53 h)
- **100걸음 교차 대조 (`_crosscheck_K02_F00_100`)**: `crosscheck_ok = true` (`d_phi_m = 0.0`, `d_phi_d = 2.22e-16`, `d_p_bot_over_E = 0.0`, `d_o10 = 9.54e-18`)
- **회수 묶음 SHA-256** (`k02ul_tgz.sha256`):
  - `k02ul_receipts.tgz` (영수증·요약·로그, `trace.csv` 제외): `f092272e4357725188a28f72d1307e8b59ccedb394101241d1a8eb92f4bad18a`
  - `k02ul_full.tgz` (`trace.csv` 포함, `hit2` 보관): `6f207748eed8af4f8ea85b6aec7d3d137fab9e8908f69d3193371087c115dd27`

## 2. 러너 공식 판정 (결정안 r1 §3 그대로 · `status = JUDGED`)
- **묶음 판정**: **`K02UL_UNDET (A>F 0 · F>A 0 · 밴드 안 2 · 미정 1) · 미정 사유: s101 = NEAR_CAP_MARGINAL(A12) K02UL_A05_g12_s101`**
- **TECH 팔**: **0/12** · **U4 FAIL**: **0/12** · **F 미분리 (`CENSORED_STROKE`)**: **0/6** (F 6/6 `SEPARATED`)

| 시드 | 시드 판정 | `L_s = ln(e_A/e_F)` (g16) | `Δ_A` / `Δ_F` | `band_s` | 사유 · 비고 |
|---:|---|---:|---|---:|---|
| `101` | **미정** | `—` (미정) | `—` | `—` | `NEAR_CAP_MARGINAL(A12)` (`K02UL_A05_g12_s101`: `u=0.984702`, 남은 확인 `205` < P파 왕복 `712` 걸음) · `one_sided_kind = NONE_NO_G16_CENSORED` |
| `202` | **밴드 안** | `+0.039308` | `0.294898` / `0.321523` | `1.889265` | 4팔 모두 `SEPARATED` (`|L_s| ≤ band_s`) |
| `303` | **밴드 안** | `-0.286402` | `0.407345` / `0.137167` | `1.873051` | 4팔 모두 `SEPARATED` (`|L_s| ≤ band_s`) |

## 3. 팔별 요약 (12/12 `COMPLETE` · `hit_cap=false` · `U4=0`)

| 팔 | 상태 | `e` | `u = e/e_max` | `m_sep / n_unload` | 남은 확인 | 가압 신원 대조 |
|---|---|---:|---:|---:|---:|---|
| `K02UL_A05_g16_s101` | `SEPARATED` | `0.151831` | `0.851744` | `15153 / 17791` | `2638` | A-2 (`d_phi=0.0`, `OLD_ENV_UNKNOWN`) |
| `K02UL_F05_g16_s101` | `SEPARATED` | `0.161076` | `0.883053` | `15710 / 17791` | `2081` | A-2 (`d_phi=0.0`, `OLD_ENV_UNKNOWN`) |
| `K02UL_A05_g16_s202` | `SEPARATED` | `0.163936` | `0.920791` | `16246 / 17644` | `1398` | A-2C **`SAME_ENV` 비트 일치** (`sha_equal=true`) |
| `K02UL_F05_g16_s202` | `SEPARATED` | `0.157617` | `0.883440` | `15587 / 17644` | `2057` | A-2C **`SAME_ENV` 비트 일치** (`sha_equal=true`) |
| `K02UL_A05_g16_s303` | `SEPARATED` | `0.111237` | `0.623335` | `10952 / 17571` | `6619` | A-2C **`SAME_ENV` 비트 일치** (`sha_equal=true`) |
| `K02UL_F05_g16_s303` | `SEPARATED` | `0.148126` | `0.836254` | `14693 / 17571` | `2878` | A-2C **`SAME_ENV` 비트 일치** (`sha_equal=true`) |
| `K02UL_A05_g12_s101` | **`NEAR_CAP_MARGINAL`** | `0.176214` | `0.984702` | `13175 / 13380` | `205` | A-2 (`d_phi=0.0`, **`d_e=0.0`**) |
| `K02UL_F05_g12_s101` | `SEPARATED` | `0.135051` | `0.742918` | `9940 / 13380` | `3440` | A-2 (`d_phi=0.0`, **`d_e=0.0`**) |
| `K02UL_A05_g12_s202` | `SEPARATED` | `0.122068` | `0.684973` | `9064 / 13233` | `4169` | A-2 (`d_phi=0.0`, `OLD_ENV_UNKNOWN`) |
| `K02UL_F05_g12_s202` | `SEPARATED` | `0.114279` | `0.640386` | `8474 / 13233` | `4759` | A-2 (`d_phi=0.0`, `OLD_ENV_UNKNOWN`) |
| `K02UL_A05_g12_s303` | `SEPARATED` | `0.167169` | `0.932584` | `12272 / 13160` | `888` | A-2B (`d_phi=0.0`, `identical=true`) |
| `K02UL_F05_g12_s303` | `SEPARATED` | `0.129140` | `0.721324` | `9492 / 13160` | `3668` | A-2B (`d_phi=0.0`, `identical=true`) |

## 4. 결과 전 예측 대조 (보고 전용 · 판정 아님) 및 결정안 r1 §3 처분
- **예측 `P-UL-1`–`P-UL-5`**: **5/5 모두 `holds = true`** (`P-UL-1`: 12/12 완주·U4 PASS, `P-UL-2`: A-2C 4팔 비트 일치, `P-UL-3`: F 6/6 분리, `P-UL-4`: `s101` 미정 / `s202·s303` 밴드 안 / `K02UL_UNDET`, `P-UL-5`: `s101 g12` 두 팔 `d_e = 0.0`).
- **결정안 r1 §3 처분**:
  - `K02UL_UNDET` → **방향 문장 없음** (`s101 = NEAR_CAP_MARGINAL(A12)` 사유 병기).
  - `F` 미분리 = `0/6` → 2D 무감쇠 `F`는 0.15 W 행정 안에서 6/6 분리됨 (3D Phase 1 v2 G2 HOLD와의 값싼 대조 완결).
  - **`잠금 2` 조건 충족 (`lock2_condition = true`)**: `s101`이 경계(`NEAR_CAP_MARGINAL`)로 미정이므로, 행정 연장을 원하면 **별도 등록(안 라: 새 코드·시험 먼저·반박·1저자 GO)**으로만 가능하며, 이 런의 판정(`K02UL_UNDET`)은 바꾸지 않는다.
