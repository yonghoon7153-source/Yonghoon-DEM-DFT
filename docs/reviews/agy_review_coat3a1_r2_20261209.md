[AGY 독립 리뷰] COAT3A1-R2-1209 — 조건부 GO (좁은 재확인 범위: Stage 3A-1 T_AD1..T_AD7 시험 먼저 구현 진입)
요청: docs/reviews/agy_coat3a1_r2_request_20261209.md
독립성 한정: 이번 실무 산출물(사후 개정 코드 보강 · particle_am 격리 · GS-1(1b) 폴백 · Stage 3A-1 사전등록 v2)은 agy 실무 창(agy/handoff-1209)이 작성했고, 본 좁은 재확인 반박 리뷰는 agy 다른 창(반박 창)이 맡았다 — 같은 앱의 별도 독립 창 · Antigravity 판정 · Codex verified 아님(원장 표지 agy).

> 2026-12-09 · 추론 강도: `xhigh` · **좁은 재확인 범위 (`R1–R5`)** · 리뷰 핀: `claude/sdcp-dem-manuscript-si-pqwtv8` 바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c + `AGY_HANDOFF-1209_practice_03.zip` (`923,099 B`, sha256 062f0b51d08545323397408cc0922e3c30895194de31f6aa3aa93c5615380873, `SHA256SUMS.txt` 77/77 · `PATCH_IDS.txt` 26/26 · `files/` 49/49 검증 완료) 끝 커밋 db76df49f2485961d6313b47e32b81b7e4f4a1a5 · 대상 `scripts/coating_mpm_stage3a.py` sha256 22f63743cb78ed93f8ca25635385f3a78b1cab02f64610dafc5294bd1316eb88 · `scripts/test_coating_stage3a0_amendment_and_contact.py` sha256 e5cc39a405efa4afb53f06a9d5d4680cb7138f34d86d4a253ca2c3ef571a0a6c · `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (v2) sha256 9f1f01698db54189ad11ddbb726128814811434942f7e883f67eb3c43a31929c · 신규 생산 런 **0 건** · 원격 서버 접속 **0 건**.
> 근거 표지: `직접 재현` · `원자료 대조` · `요청자 보고` · `추론` · `미확인`.

---

## 0. 결론과 범위

- **판정: `조건부 GO (좁은 재확인 범위: Stage 3A-1 W_ad > 0 T_AD1..T_AD7 시험 먼저 구현 진입)`**
  - **범위**: 1저자 12-09 *"권고대로"* 경로 (A) (`GS-1(1b)` 폴백 `legacy_node · MU50 36c` 한정, `particle_am` 격리) 기준 **Stage 3A-1 `W_ad > 0` `T_AD1..T_AD7` 시험 먼저 구현 단계 진입**에 한한다. 실제 `W_ad > 0` 코드 검증, `hit2` 본 런 발사, 물리 단위 환산, 3D/본선 결과 승인은 범위 밖이며 구현 뒤 별도 검증 및 1저자 실행 GO 가 필요하다.
  - **조건 (구현 커밋에 함께 반영 · 재보류 불요)**: 아래 새 P2 `COAT3A1-R2-P2-01` 에 따라, `T_AD1..T_AD7` 구현 커밋에서 ① `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` v2 L70–71 의 1-DOF 풀오프 일 오차 4숫자(`+0.31% · +0.19% · +0.19% · +0.60%` = `dt/50` 오인용)를 실제 `dt_eff = dt_CFL / n_sub` 값으로 바로잡고, ② `T_AD2` (L99) 의 `≤ 1%` 일 적분식을 **심플렉틱 오일러 정확 KE-일 / 사다리꼴 적분**(`Σ T_n(d_k)·½(v_k + v_{k+1}) dt_eff == Σ ½(T_k + T_{k+1}) Δd`)으로 명시한다.
- **사유** (`직접 재현` · `원자료 대조`):
  - 전 회차(`COAT3A1-1209` HOLD) **P1 2 건 전부**(`COAT3A1-P1-01` 격리·폴백 확정, `COAT3A1-P1-02` 단일 `∂Ω_0` 4-이웃 `A_p` 및 `n_sub` 잠금), **P2 4 건 전부**(`P2-01..04`), **P3-03** (`<<sha:...>>` 0건) 이 빠짐없이 닫혔다.
  - `n_sub = max(1, ceil(20 * dt_CFL(c) / T_coh))` 규칙 자체는 `18c/24c/36c` 전 등록 `(c, W*, σ_c)` 팔에서 `T_coh / dt_eff ≥ 21.53 ≥ 20.0` 및 심플렉틱 오일러 정확 KE-일/사다리꼴 적분 오차 **`0.00%–0.49% ≤ 1.0%`** 를 실제로 달성하며, `n_sub = 1` 미분할 최악 끝단(`W* = 1e-4`, `σ_c/σ_y ∈ {0.5, 1.0}`)에서는 각각 `+2.77%` · `+10.33%` (`> 1%`) 로 명확히 실패 반례가 재현된다 (`verify_coat3a1_r2.py [3]`).
  - **새 P1 = 0 건 · 새 P2 = 1 건 (`COAT3A1-R2-P2-01`) · 새 P3 = 2 건 (`COAT3A1-R2-P3-01..02`)**.
- **증거 위치**: `docs/reviews/agy_coat3a1_r2_evidence_20261209/` (`verify_coat3a1_r2.py` sha256 ef0cf2add0d602dbf761c228c7b67fdcafa3e024de733dc981c8a877ae7c8ddf, `verify_coat3a1_r2_output.txt` sha256 35000a1a1a9a0f652d7b6fd7293705f00829fbc00cf0949e1a64515a3693684c — 2 회 실행 바이트 완전 일치).

---

## 1. 새 P1 · P2 · P3

- **새 P1**: 없음 (**0 건**).

### `COAT3A1-R2-P2-01` (P2 · R3 · 알려진 한계/구현 조건 · HOLD 사유 아님) — 초안 v2 §2-1 (L69–71) 의 1-DOF 풀오프 일 오차 `dt/50` 오인용 및 `T_AD2` (L99) 적분식 미지정

- **위치**: `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` §2-1 (L69–71), §2-3 `T_AD2` (L99).
- **근거**: `직접 재현` (`verify_coat3a1_r2.py [3]`).
- **반례**:
  - 초안 v2 L70–71 은 `verify_coat3a1.py` 실증으로 `36c` `dt_eff = dt_CFL(36) / n_sub` 에서의 1-DOF 풀오프 일 오차를 `+0.31%` (`W*=1e-4, 0.5σ_y, n_sub=3`), `+0.19%` (`3e-4, 0.5σ_y, n_sub=2`), `+0.19%` (`1e-3, 1.0σ_y, n_sub=2`), `+0.60%` (`1e-4, 1.0σ_y, n_sub=5`) 로 적었다.
  - 그러나 이 네 숫자는 `verify_coat3a1.py` 출력의 **`ref = dt_CFL(36) / 50` (`n_sub = 50`) 좌끝점(left-endpoint) 적분 오차** 를 `n_sub = 3, 2, 2, 5` 값으로 잘못 옮긴 것이다.
  - 실제 `dt_eff = dt_CFL(36) / n_sub` 에서 직접 재계산하면:
    - `verify_coat3a1.py` 와 동일한 **좌끝점 적분** `W_left = Σ T_n(d_k)(d_{k+1} − d_k)` 는 `+5.31%` (`n_sub=3`), `+4.64%` (`n_sub=2`), `+4.93%` (`n_sub=2`), `+6.37%` (`n_sub=5`) — 심지어 `W*=1e-3, 0.5σ_y, n_sub=1` (`T/dt = 27.94`) 에서도 `+4.78%` 로 전부 `> 1%` 다.
    - 반면 심플렉틱 오일러가 실제로 운동에너지에서 빼내는 **정확 KE-일 / 사다리꼴 적분** `W_ke = Σ T_n(d_k) · ½(v_k + v_{k+1}) dt_eff == W_trap = Σ ½(T_k + T_{k+1}) Δd` 는 **`+0.12%` (`n_sub=3`), `+0.03%` (`n_sub=2`), `+0.19%` (`n_sub=2`), `+0.42%` (`n_sub=5`)** (전 18/24/36c 등록 조합 **`0.00%–0.49% ≤ 1.0%`**) 이고, `n_sub = 1` 미분할 시에는 `W*=1e-4, 0.5σ_y` **`+2.77%`** · `W*=1e-4, 1.0σ_y` **`+10.33%`** · `W*=1e-3, 1.0σ_y` **`+1.07%`** 로 `> 1%` 실패 반례가 정확히 성립한다.
- **기대값 vs 실제값**:
  - 기대값: L70–71 인용 수치가 실제 `dt_eff = dt_CFL / n_sub` 의 1-DOF 적분 오차와 일치하고 `T_AD2` 적분식이 구현 시 모호하지 않음.
  - 실제값: `n_sub` 규칙 자체는 심플렉틱 오일러 정확 KE-일 기준 `≤ 0.49% ≤ 1%` 를 만족하나, L70–71 에 `dt/50` 숫자가 오인용됐고 `T_AD2` 에 좌끝점 대신 KE-일/사다리꼴 적분 사용이 명시되지 않아 구현 시 좌끝점을 쓰면 `T_AD2` 가 거짓 실패할 수 있음.
- **재현 명령**: `python3 -I -B -X utf8 docs/reviews/agy_coat3a1_r2_evidence_20261209/verify_coat3a1_r2.py` (`[3]`).
- **권고**: `T_AD1..T_AD7` 구현 커밋에서 (1) v2 L70–71 의 4숫자를 실제 `dt_eff` `ke_work/trap` 값(`+0.12% · +0.03% · +0.19% · +0.42%`)으로 정정하고, (2) `T_AD2` 에 심플렉틱 오일러 KE-일/사다리꼴 적분식(또는 `E_coh + D_coh` 해석 적분과 `W_ke` 대조)을 명시한다.

### 새 P3 (2 건 — 구현·방어 메모 · HOLD 사유 아님)

- **`COAT3A1-R2-P3-01` (P3 · R3 구현 메모)**: 초안 v2 §2-1 L60 이 `contacted_p` 활성화 조건을 `δ_p ≤ 0 진입 또는 j_{n,p} > 0` 로 적었으나, `GS-1(1b)` (`legacy_node`) 에서는 격자 마디 충격량 `jn_k` 만 있고 입자별 `j_{n,p}` 가 정의되지 않는다. `MU50 36c` 에서 접촉 입자는 이미 `δ_eq = −0.052h < 0` 으로 `δ_p ≤ 0` 에 진입하므로, 구현 시 `legacy_node` 의 `contacted_p` 를 `δ_p ≤ 0` 단일 조건으로 명확히 고정할 것(`원자료 대조` · `추론`).
- **`COAT3A1-R2-P3-02` (P3 · R1/R2/R3 방어 메모)**: (1) `--check-contact-cal` 출력 JSON 에 `"particle_am_status": "QUARANTINED_COAT3A1_P1_01"` 표지가 빠져 있고(`--run-contact-cal` 은 `rc = 2` 로 정상 차단), (2) `evaluate_contact_cal_6arms` 는 6팔 키 중 하나가 빠지면 `CONTACT_CAL_HOLD` 대신 `KeyError` 를 발생시키며, (3) v2 §2-1 L68 의 "`dt_CFL(c)` 정수 배수 단축 또는 점착 구간 국소 서브사이클링" 중 하나(권고: L109 벽시간 어림과 일치하는 전역 `dt_eff = dt_CFL(c) / n_sub` 단축 — 장부 `G1-LEDGER` 단순성 유지)를 구현 커밋에서 단일 고정할 것(`직접 재현` · `원자료 대조`).

---

## 2. 독립 숫자 교차검증표 (`직접 재현` · `원자료 대조`)

| 칸 | 실무 보고 / 초안 v2 값 | 반박 창 독립 값 | 차이 | 허용폭 | 판정 | 근거 |
|---|---|---|---:|---:|---|---|
| `coating_mpm_stage3a.py` sha256 | 22f63743...1316eb88 | 22f63743...1316eb88 (`112,015 B`) | 0 | 비트 일치 | **일치** | 원자료 대조 |
| `test_coating_stage3a0_amendment_and_contact.py` sha256 | e5cc39a4...571a0a6c | e5cc39a4...571a0a6c (`17,012 B`) | 0 | 비트 일치 | **일치** | 원자료 대조 |
| 단위 시험 (`r3` · 신규 · 시험 먼저 `ad6e1399f`) | `18/18` · `11/11 OK` · 사전 4 실패/오류 | `18/18` (`7.36s`) · `11/11` (`1.59s`, 경고 0) · 사전 `2 failures + 2 errors` | 0 | 완전 일치 | **일치** | 직접 재현 |
| `R1` CLI 격리 · 폴백 · r3 보존 | `rc=2` · `READY_STAGE3A1_MU50_36C_GS1_1B` · `3A0_HOLD` 보존 | `rc=2` (`REFUSED_QUARANTINED_...`) · `READY_STAGE3A1_MU50_36C_GS1_1B` · `r3_preserved=True` | 0 | 완전 일치 | **일치** | 직접 재현 |
| `R1` `legacy_node` 활성 접촉 600걸음 (`MU00`/`MU50`) | `afd05b631` 대비 비트 일치 | `MU00`/`MU50` `bit_exact_sha=True`, `ΔI_pinch = 0.000e+00` (`W_b = 5.11e-6 / 5.41e-6`) | `0.000e+00` | 비트 일치 | **일치** | 직접 재현 |
| `R2` `E0-1` `E0t` 감쇠비 `DT10/DT025` | `4.434 ≥ 2.5` | `4.433847` (모듈 vs 원자료 독립 `diff = 0.000e+00`) | `0.000e+00` | `1e-12` | **일치** | 원자료 대조 |
| `R2` `GC-1` `95.5%` 도약 / `C3-13` 2종 | `FAIL` · `FAIL` · `FAIL` | `FAIL (d1=95.50%)` · `FAIL (26.38%)` · `FAIL (10.16%)`; 경계 `15.1% FAIL / 14.9% PASS` | 0 | 완전 일치 | **일치** | 직접 재현 |
| `R3` `∂Ω_0` 4-이웃 `N_∂Ω0` (`18/24/36c`) | `100 / 132 / 200` | `100 / 132 / 200` (`Σ A_p / (2π R_SE) − 1 = 0.000e+00`) | `0.000e+00` | `1e-15` | **일치** | 직접 재현 |
| `R3` `A_p` (`18/24/36c`) | `1.884956e-3 / 1.427997e-3 / 9.424778e-4` | `1.884956e-3 / 1.427997e-3 / 9.424778e-4` | `0.000e+00` | `1e-12` | **일치** | 직접 재현 |
| `R3` `36c` `n_sub` · `T_coh / dt_eff` (`0.5σ_y`) | `3(26.5) · 2(30.6) · 1(27.9/48.4/88.3)` | `3(26.50) · 2(30.60) · 1(27.94/48.39/88.34)` | `≤ 0.05` (반올림) | `≥ 20` | **일치** | 직접 재현 |
| `R3` `36c` `n_sub` · `T_coh / dt_eff` (`1.0σ_y`) | `2(27.9) · 1(24.2) · 5(22.1)` (`1e-3/3e-3/1e-4`) | `2(27.94) · 1(24.19) · 5(22.09)` | `≤ 0.05` (반올림) | `≥ 20` | **일치** | 직접 재현 |
| `R3` `36c` 1-DOF 풀오프 오차 (`W*=1e-4, 0.5σ_y, n_sub=3`) | 초안 L70: `+0.31%` (`dt/50` 오인용) | `dt_eff`: **`ke_work +0.12%` (`≤ 1%`)** · `left +5.31%` · (`dt/50 left = +0.31%`) | `−0.19%p` (`ke`) / `+5.00%p` (`left`) | `≤ 1%` (`ke_work`) | **P2-01 (규칙 PASS · 인용 정정)** | 직접 재현 |
| `R3` `36c` 1-DOF 풀오프 오차 (`W*=3e-4, 0.5σ_y, n_sub=2`) | 초안 L70: `+0.19%` (`dt/50` 오인용) | `dt_eff`: **`ke_work +0.03%` (`≤ 1%`)** · `left +4.64%` · (`dt/50 left = +0.19%`) | `−0.16%p` (`ke`) / `+4.45%p` (`left`) | `≤ 1%` (`ke_work`) | **P2-01 (규칙 PASS · 인용 정정)** | 직접 재현 |
| `R3` `36c` 1-DOF 풀오프 오차 (`W*=1e-3, 1.0σ_y, n_sub=2`) | 초안 L71: `+0.19%` (`dt/50` 오인용) | `dt_eff`: **`ke_work +0.19%` (`≤ 1%`)** · `left +4.93%` · (`dt/50 left = +0.19%`) | `0.00%p` (`ke`) / `+4.74%p` (`left`) | `≤ 1%` (`ke_work`) | **P2-01 (규칙 PASS · 인용 정정)** | 직접 재현 |
| `R3` `36c` 1-DOF 풀오프 오차 (`W*=1e-4, 1.0σ_y, n_sub=5`) | 초안 L71: `+0.60%` (`dt/50` 오인용) | `dt_eff`: **`ke_work +0.42%` (`≤ 1%`)** · `left +6.37%` · (`dt/50 left = +0.60%`) | `−0.18%p` (`ke`) / `+5.77%p` (`left`) | `≤ 1%` (`ke_work`) | **P2-01 (규칙 PASS · 인용 정정)** | 직접 재현 |
| `R3` `18c/24c` `W*=3e-3, 0.5σ_y` (`dt_CFL(36)` / `dt_CFL(c)`) | `T/dt ≥ 48` (`dt36`), `ω·dt_eff ≤ 0.314` | `18c: 68.26 / 34.13 (ke +0.03% / +0.13%)`; `24c: 58.97 / 39.31 (ke +0.02% / +0.09%)` | 0 | `T/dt ≥ 20`, `ke ≤ 1%` | **일치** | 직접 재현 |
| `R4` `coating_stage3a1_prereg_draft_20261209.md` 미치환 `<<sha:>>` · 위생 | 0 건 · 위생 위반 0 건 | `<<sha:>> = 0`, `CR = 0`, 경로/메일/역따옴표 sha64 = 0 | 0 | 0 건 | **일치** | 직접 재현 |

---

## 3. 전 회차(`COAT3A1-1209`) 처분표 및 요청서 R1–R5 답변

### 3-1. 전 회차(`COAT3A1-1209`) 9 건 개별 처분표 (`직접 재현` · `원자료 대조`)

| ID | 등급 | 처분 | 근거 요약 |
|---|---|---|---|
| `COAT3A1-P1-01` | P1 | **닫힘 (격리 · `GS-1(1b)` 폴백)** | `--run-contact-cal` 기본 `rc = 2` (`REFUSED_QUARANTINED_PARTICLE_AM_COAT3A1_P1_01`), `--evaluate-posthoc --adopt-gs1-1b-fallback` → `READY_STAGE3A1_MU50_36C_GS1_1B`, 원 r3 `3A0_HOLD` 영구 보존, `legacy_node` 18/18 및 활성 600걸음 비트 불변 (`[1]`). |
| `COAT3A1-P1-02` | P1 | **닫힘 (구조 해소 · 새 `R2-P2-01` 분리)** | `s_p` 삭제 + 정수 4-이웃 `∂Ω_0` (`100/132/200`) 단일 `A_p` 고정 + `dt_eff = dt_CFL(c)/n_sub ≤ T_coh/20` 으로 전 `18/24/36c` 등록 팔 `T/dt_eff ≥ 21.53` 및 심플렉틱 오일러 `ke_work ≤ 0.49%` 확인 (`[3]`). v2 L70–71 의 `dt/50` 오인용과 `T_AD2` 적분식 명시는 `COAT3A1-R2-P2-01` 로 추적. |
| `COAT3A1-P2-01` | P2 | **닫힘** | `GC-1` `ord_ok` 에 `d1_rel ≤ 0.15` 상한 추가(`95.5%` · `15.1%` 거부, `C3-13` 2종 거부 유지) 및 `sat_only_no_order_proof` · `r_below_one_diag` 노출 (`test_A08`, `[2]`). |
| `COAT3A1-P2-02` | P2 | **닫힘** | `E0-1` 에 `E0` 4팔 `max_Pi/E0 ≤ 3.0%`, 전 7팔 `id_res ≤ 1e-12`, `E0t` 감쇠비 `≥ 2.5` (실측 `4.4338`) 추가 및 음성 시험 통과 (`test_A09`, `[2]`). |
| `COAT3A1-P2-03` | P2 | **닫힘** | 초안 v2 §2-1 L58 에 33.33% 신장 한계(`+8.33% / +12.38%`) 정량 기록, §2-3 에 `T_AD1..T_AD7` (`T_AD2` `W*=1e-4`, `T_AD4` 활성 접촉 필수, `T_AD7` 미접촉 무인력) 보강 (`[4]`). |
| `COAT3A1-P2-04` | P2 | **닫힘** | `MU00 FAIL → HOLD_POSTHOC` 라우팅 수정(`test_A10`), `evaluate_contact_cal_6arms` 에 전 6팔 `status == "COMPLETE"` 강제(`TIME_LIMIT` · `DOMAIN_EXIT_HOLD_FREE` 둘 다 `CONTACT_CAL_HOLD`, `test_A11`, `[2]`). |
| `COAT3A1-P3-03` | P3 | **닫힘** | `coating_stage3a1_prereg_draft_20261209.md` 내 미치환 `<<sha:...>>` 0건 및 위생 위반 0건 확인 (`[4]`; `agy_to_claude/` 쪽지의 `<<sha:...>>` 는 `.claude/skills/relay/SKILL.md` L119 규약). |
| `COAT3A1-P3-01` · `P3-02` | P3 | **해당 없음 (격리)** | `particle_am` 격리로 이번 경로 (A) 범위 밖 (`T_AD1` 은 `legacy_node` 600걸음 활성 접촉 비트 일치로 상향됨). |

### 3-2. 요청서 R1–R5 명시적 답

- **R1 (`COAT3A1-P1-01` 격리 · `GS-1(1b)` 폴백 · 비회귀)** [`직접 재현` · `원자료 대조`]: **통과**. `--run-contact-cal` 기본 `rc = 2` (`REFUSED_QUARANTINED_PARTICLE_AM_COAT3A1_P1_01`), `--evaluate-posthoc --adopt-gs1-1b-fallback` → `READY_STAGE3A1_MU50_36C_GS1_1B` (`contact_mode_selected = "legacy_node"`, `mu00_excluded = True`, `particle_am_status = "QUARANTINED_COAT3A1_P1_01"`), 원 r3 `3A0_HOLD (G-E0, G-C, G-S)` 및 8관문 완전 보존, `test_coating_mpm_stage3a.py` 18/18 OK (경고 0), `afd05b631` 대비 `12c` 활성 접촉 600걸음 (`MU00`/`MU50`) `final_state_sha256` 비트 일치 및 `ΔI_pinch = 0.000e+00` 을 확인했다(`verify_coat3a1_r2.py [1]`).
- **R2 (`COAT3A1-P2-01` · `P2-02` · `P2-04`)** [`직접 재현`]: **통과**. 시험 먼저 커밋 `ad6e1399f` 가 사전 `2 failures + 2 errors` (총 4건 실패/오류) 를 내고 구현 후 `11/11 OK` (경고 0) 임을 직접 재현했으며, `GC-1` 15% 경계(`15.1% FAIL / 14.9% PASS`, `95.5% FAIL`, `C3-13` 2/2 `FAIL`, `sat_only_no_order_proof=True`), `E0-1` (`C36 3.1% FAIL`, `id_res 1e-2 FAIL`, 정체 `E0t FAIL`, 실측 감쇠비 `4.433847` `diff=0.000e+00`), `MU00 FAIL → HOLD_POSTHOC`, `MU50 FAIL` 시 `GS-1(1b)` 도 `HOLD_POSTHOC`, `evaluate_contact_cal_6arms` `TIME_LIMIT`/`DOMAIN_EXIT_HOLD_FREE` 거부 모두 확인했다(`verify_coat3a1_r2.py [2]`).
- **R3 (`COAT3A1-P1-02` 해소)** [`직접 재현`]: **구조 통과 · 인용/적분식 조건부 (`COAT3A1-R2-P2-01`)**. 정수 4-이웃 결손 `∂Ω_0` (`N_∂Ω0 = 100/132/200`, `Σ A_p = 2π R_SE` `0.000e+00`), `s_p` 활성 식 삭제, `n_sub = max(1, ceil(20 * dt_CFL(c) / T_coh))` 의 `T_coh / dt_eff ≥ 21.53` 및 심플렉틱 오일러 정확 KE-일/사다리꼴 적분 오차 `0.00%–0.49% ≤ 1.0%` (`n_sub = 1` 끝단 `+2.77%` / `+10.33%` 실패 반례 포함) 를 전 `18/24/36c` 조합에서 확인했다. 단, 초안 v2 L70–71 이 `dt/50` 좌끝점 오차(`+0.31%..+0.60%`)를 `dt_eff` 값으로 오인용했고 `T_AD2` 에 KE-일/사다리꼴 적분식을 명시하지 않았으므로 이를 `COAT3A1-R2-P2-01` (구현 커밋 조건) 으로 기록한다(`verify_coat3a1_r2.py [3]`).
- **R4 (`COAT3A1-P2-03` · `P3-03`)** [`직접 재현` · `원자료 대조`]: **통과**. 초안 v2 의 `A_p` 신장 한계(`+8.33% / +12.38%`), `T_AD1..T_AD7` (`T_AD2` 끝단 `W*=1e-4`, `T_AD4` `active_coh_particles > 0`, `T_AD7` `contacted_p == False` 무인력), 미치환 `<<sha:...>>` **0 건**, 및 대상 4파일 공개 리포 위생 위반 **0 건**을 확인했다(`verify_coat3a1_r2.py [4]`; 요청서 L17 의 1건은 확인 대상 문자열 인용).
- **R5 (최종 판정)** [`직접 재현` · `추론`]: **`조건부 GO`** — Stage 3A-1 `W_ad > 0` (`GS-1(1b)` `legacy_node · MU50 36c`) 의 `T_AD1..T_AD7` 시험 먼저 구현 단계로 진입한다(단, 구현 커밋에 `COAT3A1-R2-P2-01` 의 L70–71 4숫자 정정 및 `T_AD2` KE-일/사다리꼴 적분식 명시를 함께 포함; `R2-P3-01`/`02` 반영 권고; 실제 `hit2` 본 런 발사는 구현 완료·검증 및 1저자 발사 GO 뒤).

---

## 4. 닫힌 항목 · 닫지 않은 것 · 돌린 명령 · 값 열람 범위

- **닫힌 항목**:
  - `AGY_HANDOFF-1209_practice_03.zip` 무결성(`SHA256SUMS.txt` 77/77 · `PATCH_IDS.txt` 26/26 · `files/` 49/49) 및 시험 먼저 커밋 `ad6e1399f` 의 사전 4건 실패/오류 확인 (`직접 재현`).
  - `COAT3A1-P1-01`, `COAT3A1-P1-02` (구조), `COAT3A1-P2-01..04`, `COAT3A1-P3-03` 해소 확인 및 `R1–R5` 독립 재계산·반례 검증 완료 (`직접 재현` · `원자료 대조`).
- **닫지 않은 것**:
  - `COAT3A1-R2-P2-01` (v2 L70–71 `dt/50` 오인용 4숫자 정정 + `T_AD2` KE-일/사다리꼴 적분식 명시) 및 `COAT3A1-R2-P3-01..02` (`legacy_node` `contacted_p` 단일화 등) — 다음 Stage 3A-1 `T_AD1..T_AD7` 구현 커밋에서 함께 처리 (`미확인`).
  - Stage 3A-1 `W_ad > 0` 실제 코드 구현, `T_AD1..T_AD7` 통과, 1저자 `hit2` 발사 GO 및 11팔 본 런 (`미확인` — 이번 좁은 재확인 범위 밖 · 결과 0 건).
- **돌린 명령** (로컬 CPU 단위 시험 · 12c 600걸음 비회귀 · 1-DOF 산술만; 신규 생산 런 0 건 · 원격 접속 0 건 · 6 스레드 변수 = `1`):
  1. `python3 -W default scripts/test_coating_mpm_stage3a.py` (`rc=0`, 18/18 OK, 경고 0)
  2. `python3 -W default scripts/test_coating_stage3a0_amendment_and_contact.py` (`rc=0`, 11/11 OK, 경고 0; 시험 먼저 커밋 `ad6e1399f` 대조 시 `2 failures + 2 errors` 확인)
  3. `python3 scripts/coating_mpm_stage3a.py --run-contact-cal --out /tmp/unused_coat_r2` (`rc=2`, `REFUSED_QUARANTINED_PARTICLE_AM_COAT3A1_P1_01`)
  4. `python3 scripts/coating_mpm_stage3a.py --evaluate-posthoc --adopt-gs1-1b-fallback --out docs/data/coating_stage3a0_20261207` (`rc=0`, `READY_STAGE3A1_MU50_36C_GS1_1B`, `r3_official_verdict` 보존)
  5. `python3 -I -B -X utf8 docs/reviews/agy_coat3a1_r2_evidence_20261209/verify_coat3a1_r2.py` (2 회 실행 바이트 완전 일치) → `docs/reviews/agy_coat3a1_r2_evidence_20261209/verify_coat3a1_r2_output.txt`
- **값 열람 범위**:
  - **열람함**: `CLAUDE.md`, `.claude/skills/relay/SKILL.md`, `scripts/coating_mpm_stage3a.py`, `scripts/test_coating_stage3a0_amendment_and_contact.py`, `scripts/test_coating_mpm_stage3a.py`, `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (v2), `docs/reviews/agy_coat3a1_r2_request_20261209.md`, `docs/collab/agy_to_claude/20261209-0850_coat3a1-hold-intake.md`, `docs/collab/agy_to_claude/20261209-0920_practice03-w1f-v2-coat-r2-wad-go.md`, `docs/data/coating_stage3a0_20261207/` (기공개 Stage 3A-0 r3 원자료), 본 창 전 회차 판정문 `docs/reviews/agy_review_coat3a1_20261209.md`.
  - **열람하지 않음**: Rint σ (`verdict_results.json`), 트랙 B 12-07 54런 값, `W_ad` 23런 재확정 ③ 판정 지표, 타 리뷰어 판정문, 원격 서버(`kgy` · `gabia` · `ibb` · `hit2`).
