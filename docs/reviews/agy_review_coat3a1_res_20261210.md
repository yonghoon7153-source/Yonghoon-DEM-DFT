[AGY 독립 리뷰] COAT3A1-RES-1210 — GO (P1=0 · P2=1 · P3=3)
요청: docs/reviews/agy_coat3a1_res_request_20261210.md
독립성 한정: 실무 = agy 실무 창 (AGY_HANDOFF-1209_practice_09.zip) · 반박 = agy 반박 창 (같은 앱 · 다른 창 · Antigravity 표지 · Codex verified 아님)

---

## 0. 결론 및 범위

- **결론**: **`GO`** (**`P1 = 0` · `P2 = 1` · `P3 = 3`**).
- **리뷰 핀**: 바탕 `claude/sdcp-dem-manuscript-si-pqwtv8` `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위에 `AGY_HANDOFF-1209_practice_09.zip` (`3,386,082 B`, sha256 0cb5f4536283d856c9ebcbfab1c93522298ea1cc8027d8336c5e445f5697bd99, 62 패치 `PATCH_IDS.txt` 62/62 일치 · `files/` 413/413 바이트 일치) 을 `git am --3way` 로 적층한 끝 커밋 `adc33ef1582d7faec1699be7714ae8b6f300bddb` (`agy/review-coat3a1_res-1210`).
- **GO 범위**:
  1. `docs/data/coating_stage3a1_20261210/` 의 Stage 3A-1 (`W_ad > 0` · `GS-1(1b)` `legacy_node` `MU50` · 11팔) **`3A1_PASS` (5 / 5 관문 전원 통과)** 결과 봉인 확정.
  2. 1저자의 후속 결정 진행 승인 — ① 전이 구간 `W* ∈ (3e-4, 1e-3]` 미세 브래킷(`W* = 5e-4, 7e-4`) 보강 여부, 또는 ② **Stage 3A-2 (다원판 / 다입자 클러스터 점착 · `W_ad > 0`)** 사전등록 초안 작성 진입.
- **GO 범위 밖 (영구 보존 · 미승인)**:
  - 모든 봉인 산출물의 `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` 지위 유지.
  - Stage 3A-0 r3 공식 판정 **`3A0_HOLD (G-E0, G-C, G-S)`** 는 **`NOT_MET`** 으로 영구 보존.
  - `C3-11` 실물 `W_ad` 환산은 **`[미확인]`** 으로 유지하며 `"DFT 앵커"` 문구 미사용.
  - 새 본 시뮬레이션 0 건 · 서버(`kgy`/`gabia`/`ibb`/`hit2`) 접속 0 건.
- **근거 표지**: `[직접 재현]` = 본 반박 창이 독립 순수 산술 스크립트·격리 서브프로세스·단위 시험으로 직접 실행 검증 / `[원자료 대조]` = 봉인 JSON·코드·사전등록·diff 직접 대조 / `[요청자 보고]` = 요청서·봉인 `README.md` 서술 / `[추론]` = 지배식·수치 해석 / `[미확인]` = 미실측.

---

## 1. 독립 숫자 교차검증 요약표

> 모든 주 검산은 `scripts/coating_mpm_stage3a.py` 를 **import 하지 않는 순수 산술 스크립트** (`docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py`) 로 11팔 원 `arm_receipt.json` 에서 직접 산출한 뒤, 별도 격리 서브프로세스에서 `evaluate_stage3a1_suite(receipts)` 일치까지 이중 확인했다 `[직접 재현]`.

### 1-1. 사전등록 5관문 · 핵심 정합성 · `README.md` 집계 대조

| 칸 | 실무 값 (`stage3a1_summary.json` / `README.md`) | 네 값 (독립 순수 산술) | 차이 | 허용폭 / 기준 | 판정 | 근거 |
|---|---|---|---|---|---|---|
| 종합 판정 (`verdict`) | `3A1_PASS` (5/5) | `3A1_PASS` (5/5) | `0` | 5/5 `True` | **일치** | `[직접 재현]` |
| `G1-NEG` (`W* = 0`) | `PASS` (`SEPARATED`, `Gtheta=True`, `0.0°`, `sep_step=9436`) | `PASS` (`SEPARATED`, `Gtheta=True`, `0.0°`, `sep_step=9436`) | `0.0` | `θ_react(ε) == 0°` | **일치** | `[직접 재현]` |
| `G1-LEDGER` (11팔) | `PASS` (11/11, `max id_res = 1.779e-16`, `max Π = 0.0`, `C18: -3.832e-11`, `min_j_bn = 0.0`) | `PASS` (11/11, `max id_res = 1.779e-16`, `max Π = 0.0`, `C18: -3.832e-11`, `min_j_bn = 0.0`) | `0` (110/110 하위 필드 오차 `0`) | `id_res ≤ 1e-12`, `Π ≤ 1% max W_b`, `subproj ≤ 1e-9 max W_b`, `D_coh ≥ 0`, `min_j_bn ≥ 0`, `T_coh/dt_eff ≥ 20` | **일치** | `[직접 재현]` |
| `G1-SIGMA` (`W1e3` `2× σ_c`) | `PASS` (`ATTACHED/ATTACHED`, `1.1234943973460645°`) | `PASS` (`ATTACHED/ATTACHED`, `1.1234943973460645°`) | `0.0e+00` | 범주 일치 · `≤ 2.0°` | **일치** | `[직접 재현]` |
| `G1-SIGMA` (`W3e3` `2× σ_c`) | `PASS` (`ATTACHED/ATTACHED`, `0.0076425776785811°`) | `PASS` (`ATTACHED/ATTACHED`, `0.0076425776785811°`) | `0.0e+00` | 범주 일치 · `≤ 2.0°` | **일치** | `[직접 재현]` |
| `G1-H` (`24c ↔ 36c` @ `W3e3`) | `PASS` (`ATTACHED/ATTACHED`, `2.7380638914470516°`) | `PASS` (`ATTACHED/ATTACHED`, `2.7380638914470516°`) | `0.0e+00` | 범주 일치 · `≤ 3.0°` | **일치** | `[직접 재현]` |
| `G1-MONO` (3폭 · 범주 · 전이) | `PASS` (3폭 `True`, `S,S,S,A,A,A`, `cat_mono=True`, `trans=True`, 최상단 `−0.010°`) | `PASS` (`min_step`: `ε/2 = −0.014263°`, `ε = −0.010144°`, `2ε = −0.010144°`, `S,S,S,A,A,A`) | `0` | 단계 하강 `≥ −1.0°` · 범주 비역전 · 전이 관측 | **일치** | `[직접 재현]` |
| `W0 ↔ 3A-0` 비트 일치 | `final_state_sha256` + `I_pinch/P_dwell/L_c_jn` 완전 일치 | `16/16` 필드(`final_state_sha256` 7e27c6033a3e434d43ee740fade75e96c91929d22c269c33f6ff58d0764f7c39 포함) 100% 비트 일치 | `0` | 0 ULP | **일치** | `[원자료 대조]` |
| 완전 파단 일 `W1e4` (`30 × A_p × W_ad`) | `cum_D_coh = 6.786e-09` (`rel_err = 4.88e-16`) | `theory = 6.785840131753954e-09`, `cum_D_coh = 6.785840131753951e-09`, `rel_err = 4.876e-16` | `0` (`≤ 5e-16`) | 기계 정밀도 | **일치** | `[직접 재현]` |
| 완전 파단 일 `W3e4` (`30 × A_p × W_ad`) | `cum_D_coh = 2.036e-08` (`rel_err = 1.46e-15`) | `theory = 2.035752039526186e-08`, `cum_D_coh = 2.035752039526183e-08`, `rel_err = 1.463e-15` | `0` (`≤ 2e-15`) | 기계 정밀도 | **일치** | `[직접 재현]` |
| `ke_release_start / e_tot_release_start` | `0.0007%–0.0829%` (`README.md` L40) | `0.000678%` (`C24_DT2`) .. `0.08291%` (`C36_W3e3_SC10`) → `0.0007%–0.0829%` | `0` | 표기 반올림 일치 | **일치** | `[직접 재현]` |
| `README.md` §2 11팔 표 전수 대조 | 11행 × 13열 = 143셀 | 143 / 143 셀 반올림 포맷 완전 일치 | `0` | 0건 불일치 | **일치** | `[직접 재현]` |
| `README.md` §3 L71 단팔 합 / 실효 병렬화 | `19,131.6 s` → `4.20×` (`wall_s = 4,550.79 s`) | **`21,140.510 s` (`표 반올림 합 21,140.5 s`) → `4.6455×` (`4.65×`)** | **`+2,008.910 s` (`+0.45×`)** | 산술 정확성 | **불일치 (`P3-01`)** | `[직접 재현]` |

### 1-2. 11팔 전체 독립 재산출 대조표 (`Lambda_jn`, `Lambda_theta`, `T_coh/dt_eff`, `ke/e_tot`)

> 11팔 모두 `summary["details"]["lambda_dual"]` 와 `0.0` 오차로 일치했고, 순수 산술 `A_p = 2π R_SE / N_∂Ω0` (오차 `0.00e+00`) 및 `T_coh = 2π √(m_p / K_coh)` (최대 오차 `6.94e-18`, 1 ULP; `T_coh/dt_eff` 최대 오차 `1.42e-14`, 1 ULP) 도 기계 정밀도 일치했다 `[직접 재현]`.

| 팔 ID | 범주 | `n_sub` (`T_coh/dt_eff`) | `Λ_jn` (차이 `0`) | `Λ_θ` (`L_c^θ/L_c^jn`, 차이 `0`) | `θ_react(ε)` / `comp_only` / `θ_gap(ε)` (°) | `ke/e_tot` (%) | `cum_D_coh` | `elapsed_s` (s) |
|---|---|---|---:|---|---|---:|---:|---:|
| `S3A1_C36_MU50_W0_SC05` | `SEPARATED` | `1` (`∞`) | `0.00000` | `0.00000` (`1.1568`) | `0.00` / `0.00` / `0.00` | `0.0823` | `0.000e+00` | `1,569.3` |
| `S3A1_C36_MU50_W1e4_SC05` | `SEPARATED` | `3` (`26.50`) | `0.00472` | `0.00548` (`1.1604`) | `0.00` / `0.00` / `0.00` | `0.0600` | `6.786e-09` | `4,368.5` |
| `S3A1_C36_MU50_W3e4_SC05` | `SEPARATED` | `2` (`30.60`) | `0.01415` | `0.01640` (`1.1589`) | `0.00` / `0.00` / `0.00` | `0.0603` | `2.036e-08` | `3,064.9` |
| `S3A1_C36_MU50_W1e3_SC05` | `ATTACHED` | `1` (`27.94`) | `0.04723` | `0.05464` (`1.1568`) | `13.84` / `13.84` / `19.03` | `0.0829` | `7.322e-09` | `1,595.7` |
| `S3A1_C36_MU50_W3e3_SC05` | `ATTACHED` | `1` (`48.39`) | `0.14169` | `0.16391` (`1.1568`) | `17.12` / `17.12` / `19.03` | `0.0828` | `2.540e-09` | `1,629.6` |
| `S3A1_C36_MU50_W1e2_SC05` | `ATTACHED` | `1` (`88.34`) | `0.47228` | `0.54633` (`1.1568`) | `17.11` / `17.11` / `19.01` | `0.0826` | `0.000e+00` | `1,629.5` |
| `S3A1_C36_MU50_W1e3_SC10` | `ATTACHED` | `2` (`27.94`) | `0.04716` | `0.05465` (`1.1589`) | `12.72` / `12.72` / `19.08` | `0.0603` | `6.668e-09` | `2,981.0` |
| `S3A1_C36_MU50_W3e3_SC10` | `ATTACHED` | `1` (`24.19`) | `0.14170` | `0.16392` (`1.1568`) | `17.13` / `17.13` / `19.03` | `0.0829` | `0.000e+00` | `1,568.9` |
| `S3A1_C18_MU50_W3e3_SC05` | `ATTACHED` | `1` (`68.26`) | `0.12530` | `0.13119` (`1.0471`) | `18.76` / `18.76` / `18.76` | `0.0018` | `1.280e-08` | `487.9` |
| `S3A1_C24_MU50_W3e3_SC05` | `ATTACHED` | `1` (`58.97`) | `0.13936` | `0.13672` (`0.9810`) | `14.38` / `0.00` / `18.82` | `0.0065` | `3.742e-09` | `779.1` |
| `S3A1_C24_MU50_W3e3_SC05_DT2` | `ATTACHED` | `1` (`117.94`) | `0.13915` | `0.13681` (`0.9832`) | `17.50` / `17.50` / `18.85` | `0.0007` | `1.649e-08` | `1,466.1` |

---

## 2. 새 P1 · P2 · P3 판정

### 새 P1 — **0 건 (없음)**

보고 숫자(5관문 판정, 전이 구간, 11팔 `README.md` §2 표 전 143셀, `stage3a1_summary.json`)나 주장을 바꾸는 P1 결함은 발견되지 않았다 `[직접 재현]`.

### 새 P2 — **1 건 (알려진 한계 · Stage 3A-2 진입 조건)**

- **`COAT3A1-RES-P2-01` — `24c` `dt` 반감 시 `θ_react` `+3.119°` 이산 헤일로 전환·`cum_D_coh` `4.41×` 증가, 평가기 `dt` 수렴 관문 부재, `36c` 단독 `DT2` 팔 부재** `[직접 재현 · 원자료 대조 · 추론]`
  - **반례 / 근거**:
    - `W* = 3e-3, σ_c/σ_y = 0.5` 에서 `24c` 의 `dt` 를 반감(`S3A1_C24_MU50_W3e3_SC05` → `S3A1_C24_MU50_W3e3_SC05_DT2`, `T_coh/dt_eff = 58.97 → 117.94 ≫ 20`)하면 기하 형상은 거의 불변(`θ_gap(ε) = 18.817° → 18.851°` [`+0.034°`], `cm_y = 0.42116 → 0.42108` [`−0.035 h`], `flat_pct = 21.76% → 21.87%`)인데도, `θ_react(ε)` 는 **`14.383° → 17.502°` (`+3.119°`, `G1-H` 허용폭 `3.0°` 초과)** 로 뛰고 `comp_only` 는 **`0.000°` (순수 인장 부착) → `17.502°` (압축 헤일로 활성)** 로 이산 전환되며, `cum_D_coh` 도 `3.742e-9 → 1.649e-8` (**`4.406×`**) 증가한다.
    - 동시에 `evaluate_stage3a1_suite` (`scripts/coating_mpm_stage3a.py` L2833–2846) 는 `24c ↔ 36c` (`G1-H`) 만 정량 판정하고 `24c ↔ 24c_DT2` 차이에 대한 정량 관문을 두지 않아 이 `+3.119°` 변동을 자동 차단하지 못한다.
    - `36c` 에서는 전 부착 5팔(`|δ_eq/h| = 0.046–0.052`, `24c` 의 `0.127–0.147` 대비 약 `1/3`)이 `comp_only == θ_react` 를 유지하고 `n_sub = 2` 인 `W1e3_SC10` 도 헤일로 이탈이 없으나, `W1e3_SC10` 은 `2× σ_c` 와 `dt/2` 가 교락되어 있고(`|Δθ| = 1.123°` vs 같은 `n_sub = 1` 인 `W3e3_SC10` `0.0076°`), `36c` 동일 파라미터의 단독 `DT2` 팔은 아직 없다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py` (`[R4]` 블록).
  - **기대값 vs 실제값**: 기대(이상적 `dt` 독립) `|Δθ_react(24c, dt→dt/2)| ≤ 3.0°` 및 `comp_only` 상태 유지 / 실제 `+3.119°`, `comp_only: 0.000° → 17.502°`, `cum_D_coh` `4.406×` (단 `G1-H` 등록 기준 `|θ(36c) − θ(24c)| = 2.738° ≤ 3.0°` 및 `|θ(36c) − θ(24c_DT2)| = 0.381° ≤ 3.0°` 는 모두 통과).
  - **왜 P1 이 아니라 P2 인가**: 사전등록 `G1-H` (`24c ↔ 36c ≤ 3.0°`, 범주 일치) 를 문턱 변경 없이 통과하며 `24c DT2` 를 대입하면 `G1-H` 가 오히려 `0.381°` 로 강해지고, `36c` 주 스윕과 `W* ∈ (3e-4, 1e-3]` 전이 판정 숫자는 전혀 흔들리지 않는다. 다만 Stage 3A-2 진입 시 **① 생산 해상도 `36c` 고정(`24c` 강등 금지), ② 대표 부착 팔 1종 이상에 단독 `36c DT2` (`n_sub = 2`) 확인 포함, ③ `θ_react(ε)` 와 `θ_gap(ε)` · `comp_only` 병기 의무화**를 사전등록 조건으로 승계해야 한다.

### 새 P3 — **3 건 (문서 오기 · 번들 스크립트 · 메타데이터)**

- **`COAT3A1-RES-P3-01` — `docs/data/coating_stage3a1_20261210/README.md` L71 단팔 합 및 실효 병렬화 산술 오기** `[직접 재현 · 원자료 대조]`
  - **근거**: `README.md` L71 에 `단팔 합 19,131.6 s → 실효 병렬화 4.20×` 로 적혔으나, 11팔 `arm_receipt.json` 의 `elapsed_s` 실제 합(및 `README.md` §2 표 마지막 열 11개 합)은 **`21,140.510 s` (표 반올림 합 `21,140.5 s`)**, `wall_s = 4,550.79 s` 대비 실효 병렬화는 **`4.6455×` (`4.65×`)** 이다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py` (`[R1]` `Elapsed sum check`).
  - **기대값 vs 실제값**: 기대 `21,140.5 s` / `4.65×` vs 실제 `README.md` L71 `19,131.6 s` / `4.20×` (차이 `+2,008.910 s`, `−9.50%` 과소 표기). 물리 지표·5관문·`3A1_PASS` 판정에는 영향 없음(후속 정정 커밋 또는 정오표 권고).
- **`COAT3A1-RES-P3-02` — `s3a1_hit2.sh` L293 `SHA256SUMS.txt` 자기 해시 결함 및 샌드박스 시험 검증 누락** `[원자료 대조]`
  - **근거**: `docs/reviews/coating_stage3a1_hit2_20261209/s3a1_hit2.sh` L293 `(cd "$stage" && find . -type f | sed 's|^\./||' | sort | xargs sha256sum > SHA256SUMS.txt)` 는 셸 리다이렉션이 `find` 실행 전에 빈 `SHA256SUMS.txt` 를 생성하므로 빈 파일 해시(e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855)가 자기 자신 줄로 기록되어 번들 내 `sha256sum -c` 가 항상 1/14 실패한다. 또한 `scripts/test_coating_stage3a1_hit2_block.py` L111–122 `test_02` 는 파일 수(`14`)와 유출 부재만 보고 `sha256sum -c` 를 실행하지 않았다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py` (`[R1]` `s3a1_hit2.sh L293 self_hash_bug=True`).
  - **기대값 vs 실제값**: 봉인 폴더의 `SHA256SUMS.txt` 는 자기 자신을 제외해 `14/14 OK` 이고 `README.md` L17 이 원인을 정직하게 고지했으나, Stage 3A-2 블록 스크립트 재사용 시 `! -name SHA256SUMS.txt` + 임시 파일 이동 및 `test_02` 에 `sha256sum -c` 단언 추가가 필요하다.
- **`COAT3A1-RES-P3-03` — `env_hit2.json` `cpu_count = 1` 및 `stage3a1_summary.json` `git_head_sha = null` 메타데이터 한계** `[원자료 대조]`
  - **근거**: `s3a1_hit2.sh` L276 `nproc` 가 번들 시점 코어 친화도 문맥에서 `1` 을 반환해 `env_hit2.json` 에 `"cpu_count": 1` 이 기록됐고(실제는 `WORKERS = 6`, 실효 병렬화 `4.65×`), 원격 `code.tgz` 실행이라 `stage3a1_summary.json` L410 `"git_head_sha": null` 이다.
  - **재현 명령**: `python docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py` (`[R1]` `env_hit2`).
  - **기대값 vs 실제값**: `provenance` 17/17 바이트 일치로 재현성은 완전 보증되나, 후속 블록에서는 `nproc --all` 병기 및 `code.tgz` 내 커밋 메타데이터 동봉을 권고한다.

---

## 3. 필수 반박 질문 (`R1–R6`) 답변

### `R1` (무결성 · 위생 · 핀 결속) — **통과 (P3-01..03 기록)** `[직접 재현 · 원자료 대조]`
- `docs/data/coating_stage3a1_20261210/SHA256SUMS.txt`: **14 / 14 일치**, 미수록 `0`, 누락 `0`, `CR = 0`, `BOM = 0`, 개인/경로/호스트/IP/이메일 위생 위반 `0`.
- `stage3a1_summary.json` `provenance`: `pinned_7_sources` **7 / 7** + `code_hashes` **10 / 10** = **17 / 17** 리포 `HEAD` 와 바이트 일치 (`coating_stage3a1_prereg_draft_20261209.md` 30aa060d9703ba19634f8b19e0024d7aa56d27c594c469bf03f9e72c72f56968 · `scripts/coating_mpm_stage3a.py` 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2 일치).
- 무변경 대조: `git diff --stat afd05b631..HEAD` 기준 `CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`, `docs/data/coating_stage3a0_20261207/` **0 줄 변경**; 블록 생성 커밋 `5498adeac..HEAD` 기준 `coating_stage3a1_prereg_draft_20261209.md` 와 `scripts/coating_mpm_stage3a.py` **0 줄 변경**. (선행 보강 커밋 `173fd788c` 는 `COAT3A1-IMPL2` P2/P3 방어 코드 추가만 수행했으며 사전등록 문턱을 완화하지 않았음을 `git show 173fd788c` 로 직접 확인.)
- `README.md` L17 자기 해시 고지 및 `env_hit2.json` `cpu_count = 1` 고지: `s3a1_hit2.sh` L293 (`> SHA256SUMS.txt`) 및 L276 (`nproc`) 코드와 정확히 부합하는 **정직·타당한 설명**이다(`P3-02`, `P3-03`). 다만 같은 문단의 L71 단팔 합은 `19,131.6 s` (`4.20×`) 가 아니라 `21,140.5 s` (`4.65×`) 로 산술 오기(`P3-01`)가 있다.

### `R2` (독립 5관문 순수 산술 재산출) — **전원 일치 (오차 0)** `[직접 재현]`
- `scripts/coating_mpm_stage3a.py` 를 import 하지 않은 순수 산술로 11팔 `arm_receipt.json` 에서 `G1-NEG`, `G1-LEDGER` (11팔 스펙·`T_coh = 2π √(m_p/K_coh)`·`T_coh/dt_eff ≥ 20`·`id_res ≤ 1e-12`·`D_coh ≥ 0`·`Π ≤ 0.01 max W_b`·`sum_pos_subproj ≤ 1e-9 max W_b`·`min_j_bn ≥ 0`), `G1-SIGMA` (`W1e3`, `W3e3`), `G1-H` (`24c ↔ 36c`), `G1-MONO` (3폭 `eps_half/eps/eps_double`, 범주 비역전, 전이 관측) 를 직접 재산출해 **`3A1_PASS` (5/5) 및 모든 수치·불리언 오차 `0`** 을 확인했다.
- `C18` 의 `max_Pi = -3.832343151375374e-11 < 0` (타 10팔 `0.0`) 은 `18c` 격자 간격 `h = 1/300 = 0.003333` 이 초기 간극(`G0 = 0.003`, 날 간극 `0.0025`)보다 커 1걸음부터 접촉 헤일로 소산이 즉시 시작된 결과로, 인위 에너지 생성 `0` (`max_Pi ≤ 0 ≪ tol_pi ≈ 3.28e-7`) 임을 코드 L93–103 및 L2009–2012 로 확인했다 `[원자료 대조 · 추론]`.
- 별도 격리 서브프로세스에서 `evaluate_stage3a1_suite(receipts)` 를 호출한 결과도 `stage3a1_summary.json` 과 **`diffs = 0`** 완전 일치했다 `[직접 재현]`.

### `R3` (물리·수치 정합성 & `W0 ↔ 3A-0` 비트 일치) — **전원 일치** `[직접 재현 · 원자료 대조]`
- `S3A1_C36_MU50_W0_SC05` vs `docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json`: `final_state_sha256` (7e27c6033a3e434d43ee740fade75e96c91929d22c269c33f6ff58d0764f7c39), `I_pinch` (`0.7554651648738981`), `P_dwell` (`0.8697662616251982`), `L_c_jn` (`0.04919658554464024`), `L_c_theta` (`0.056910772824381124`), `final_shape`, `separation_step = 9436` 등 **16/16 핵심 필드 비트 완전 일치**.
- 완전 파단 2팔(`30/30` 파단): `W1e4` `cum_D_coh` vs `30 × A_p × W_ad` 상대 오차 **`4.876e-16`**, `W3e4` **`1.463e-15`** (기계 정밀도 일치 · `README.md` L62 `4.88e-16 · 1.46e-15` 일치).
- 11팔 `Λ_jn`, `Λ_θ`, `L_c^θ / L_c^jn`, `ke_release_start / e_tot_release_start` (`0.0007%–0.0829%`, `COAT3A1-IMPL2-P3-03`) 및 `README.md` §2 표 **143 / 143 셀** 전수 일치.

### `R4` (`COAT3A1-IMPL2-P2-03` 및 `24c` vs `24c DT2` 반박 판정) — **`3A1_PASS` 비차단 · `P2-01` 승계** `[직접 재현 · 원자료 대조 · 추론]`
- **`COAT3A1-IMPL2-P2-03` (`W* = 1e-2` vs `3e-3` @ `36c`)**: 원 영수증 대조 결과 `θ_react(ε)` `17.1114°` vs `17.1215°` (**`−0.0101°`**, `ε/2` `−0.0143°`, `2ε` `−0.0101°`), `comp_only` `17.1114°` vs `17.1215°`, `θ_gap(ε)` `19.0138°` vs `19.0253°`, `cum_D_coh` `0.0` vs `2.540e-9`, `δ_eq/h` `−0.05199` vs `−0.05193` 로 `README.md` §3-2 판독이 원 영수증과 정확히 일치하며 12c 에서 우려된 상단 압축 헤일로 이탈은 36c 에서 사실상 소멸했다.
- **`24c` vs `24c DT2` (`+3.119°`) 반박 판정**:
  - `README.md` §3-3 의 숫자(`14.38°` vs `17.50°`, `comp_only = 0.00°` vs `17.50°`, `θ_gap = 18.82°` vs `18.85°`, `36c` 와 `0.38°` 차)는 모두 사실이며 과장이 없다.
  - 다만 반박 관점에서 **`cum_D_coh` 가 `dt` 반감 시 `4.41×` (`3.742e-9 → 1.649e-8`) 증가**한다는 점과 **`evaluate_stage3a1_suite` 에 `24c ↔ 24c_DT2` 정량 관문이 없고 `36c` 단독 `DT2` 팔이 없다**는 점을 추가로 짚어야 한다.
  - 결론: **`G1-H` (`2.738° ≤ 3.0°`) 및 `3A1_PASS` 를 뒤집는 P1 차단 사유는 아니나**, 단순 주석에 그치지 않고 **`COAT3A1-RES-P2-01` (알려진 한계 + Stage 3A-2 진입 조건)** 로 격상해 `36c` 고정·단독 `36c DT2` 1팔 추가·`θ_gap`/`comp_only` 병기를 Stage 3A-2 사전등록에 반영하는 것이 타당하다.

### `R5` (규약 · 금지 문구 준수) — **전원 준수** `[직접 재현 · 원자료 대조]`
- `stage3a1_summary.json` 및 11팔 `arm_receipt.json` 전원(12/12): `label == "DEVELOPMENT_DATA_ONLY"`, `physics_result == false`, `stage3_go == false`, `three_dimensional_go == false`.
- `README.md`: Stage 3A-0 r3 `3A0_HOLD` (`NOT_MET`) 영구 보존 명시, `C3-11` 금지 표현(`"DFT 앵커"`, `"물리 검증 완료"`, `"Stage 3 GO"`, `"3D GO"`) **0 건**, 실물 `W_ad` 환산 및 `Li₆PS₅Cl` 참고선 `[미확인]` 명시, `C3-14` 3범주 집계(주 6팔 `3/3/0`, 전체 11팔 `3/8/0`), `C3R1-P302` `Λ_jn / Λ_θ` 병기 전부 준수.

### `R6` (종합 판정) — **`GO` (`P1 = 0 · P2 = 1 · P3 = 3`)**
- `docs/data/coating_stage3a1_20261210/` 의 **`3A1_PASS`** 봉인 확정 및 1저자의 다음 단계(미세 브래킷 `W* = 5e-4, 7e-4` 보강 또는 Stage 3A-2 사전등록 초안 진입) 선택을 **`GO`** 로 판정한다.
- 단, Stage 3A-2 진입 시 `COAT3A1-RES-P2-01` (36c 고정 · 단독 `36c DT2` 확인 · `θ_gap`/`comp_only` 병기) 과 `COAT3A1-RES-P3-02/03` (번들 스크립트 L293 수정 · `sha256sum -c` 시험 추가 · `nproc --all` 기록) 을 사전등록/구현 체크리스트에 포함하고, `README.md` L71 산술 오기(`COAT3A1-RES-P3-01`)는 후속 정리 커밋 또는 정오표로 정정한다.

---

## 4. 닫힌 항목 · 열려 있는 항목

- **닫힌 항목**:
  - `COAT3A1-IMPL2-P2-01`, `P2-02`, `P3-01`, `P3-02` (선행 커밋 `173fd788c` 보강 및 27/27 단위 시험 통과 확인 `[직접 재현]`).
  - `COAT3A1-IMPL2-P2-03` (`W* = 1e-2` 상단 `36c` 실측: `−0.010°`, `comp_only = 17.11°`, `cum_D_coh = 0.0` 으로 36c 비이탈 확인 `[직접 재현]`).
  - `COAT3A1-IMPL2-P3-03` (`ke_release_start / e_tot_release_start = 0.0007%–0.0829%` 전 11팔 보고 완료 `[원자료 대조]`).
- **열려 있는 항목 (알려진 한계 · 후속 승계)**:
  - `COAT3A1-RES-P2-01`: `24c` `dt` 반감 `+3.119°` 헤일로 전환 및 `4.41×` `cum_D_coh` 증가 → Stage 3A-2 `36c` 고정 + 단독 `36c DT2` 확인 + `θ_gap`/`comp_only` 병기.
  - `COAT3A1-RES-P3-01`: `README.md` L71 단팔 합 오기 (`19,131.6 s / 4.20×` → `21,140.5 s / 4.65×`).
  - `COAT3A1-RES-P3-02`: `s3a1_hit2.sh` L293 자기 해시 결함 및 `test_coating_stage3a1_hit2_block.py` `sha256sum -c` 검증 누락.
  - `COAT3A1-RES-P3-03`: `env_hit2.json` `cpu_count = 1` · `stage3a1_summary.json` `git_head_sha = null`.
  - 기존 사전등록 알려진 한계 유지: 고정 `A_p` 신장 편향(`+8.33%–+12.38%`), `L_c^jn` 격자 수축(`−12.10%`), `MU00` 제외 (`GS-1(1b)`).

---

## 5. 값 열람 범위 및 실행 명령 기록

- **열람한 파일**: `docs/reviews/agy_coat3a1_res_request_20261210.md`, `docs/data/coating_stage3a1_20261210/*` (11팔 `arm_receipt.json`, `stage3a1_summary.json`, `env_hit2.json`, `README.md`, `SHA256SUMS.txt`), `docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json`, `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`, `scripts/coating_mpm_stage3a.py`, `scripts/suyoung_u6_first_dev.py`, `scripts/test_coating_stage3a1_hit2_block.py`, `docs/reviews/coating_stage3a1_hit2_20261209/s3a1_hit2.sh`, `docs/collab/agy_to_claude/20261210-0025_coat3a1-11arm-results-sealed.md`, `CLAUDE.md`, `.claude/skills/relay/SKILL.md`.
- **열지 않은 파일 (엄격 미열람)**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 강도/에너지 값, 타 리뷰어 판정문.
- **실행한 명령 및 결정론적 증거**:
  1. `git am --3way` (62 패치 적층 · `PATCH_IDS.txt` 62/62 일치 · `files/` 413/413 바이트 일치 · `HEAD = adc33ef1582d7faec1699be7714ae8b6f300bddb`).
  2. `git show 173fd788c`, `git diff --stat afd05b631..HEAD -- CLAUDE.md docs/reviews/findings.json docs/session_20260923_progress.md docs/data/coating_stage3a0_20261207/`, `git diff --stat 5498adeac..HEAD -- docs/reviews/coating_stage3a1_prereg_draft_20261209.md scripts/coating_mpm_stage3a.py` (모두 변경 0).
  3. `python docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res.py` — **2회 연속 실행 바이트 완전 동일** (`3,306 B`, sha256 d00f86ea43c5873ce569cf381db0f68fce7e33df120ea4d17e976e5e96fb047a → `docs/reviews/agy_coat3a1_res_evidence_20261210/verify_coat3a1_res_output.txt` 보존).
  4. `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1 python -W default -m unittest scripts/test_coating_stage3a1_adhesion.py scripts/test_coating_stage3a0_amendment_and_contact.py scripts/test_coating_stage3a1_hit2_block.py -v` — **27 / 27 OK** (경고 0).
