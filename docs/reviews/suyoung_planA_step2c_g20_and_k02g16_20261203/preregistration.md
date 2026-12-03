# 사전등록 — 수영 2D Step A-2C (`DEVELOPMENT_LOAD_SENSITIVITY` · 19팔 R5 개정판)

- **작성일**: 2026-12-03 (`Codex audit_prelaunch_hit2_1203` `A-01..A-03, X-01`, `r2` `R2-01..R2-08`, `r3`, 및 `r4` `R4-01`·보강 4건 전수 반영)
- **지위**: **`DEVELOPMENT_DATA_ONLY / DEVELOPMENT_LOAD_SENSITIVITY`**
  - `physics_result = false`, `slim_3b_n64 = true`, `full_memo32_stage3_complete = false`, `stage3_go = false`, `three_dimensional_go = false`
- **선행 고정 근거**:
  - Byte-pinned 7개 원천 + 드라이버 2종 무변경 검증 (`verify_pinned_drivers`):
    - `docs/reviews/suyoung_next_registrations_20261125/driver/driver.py`: `d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179`
    - `scripts/suyoung_planA_step2_driver.py`: `c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8`
  - 100-스텝 교차머신 정합 게이트(`REF_S100`, 4개 관측치·차이 전부 유한성 선검사 + 허용오차 `<= 1e-12`, `R2-04`) 통과 후 본팔 실행.

---

## 1. 이 팩이 답할 수 있는 질문과 금지 주장 (`A-01`, `A-03`)

1. **답할 수 있는 질문**:
   - **K10 `g20` (9팔 = `{S, F05, F00} × {s101, s202, s303}`)**: 기존 `g12`/`g16`과 동일 시드·접촉끼리 짝지어 9개 3점 계열(`g12 → g16 → g20`, 실제 정수 격자 `s101: 182/242/303`, `s202: 180/240/299`, `s303: 179/239/299`)에서 **가압 격자 민감도 및 시드별 서열(`F0.0 > F0.5 > S`, 양수 분모 `P(S)/P(F0.5) > 1`)**이 유지되는지 점검한다.
   - **K02 `g16` (10팔 = `{A05, F05} × {s202, s303}` + `{A00, F00} × {s101, s202, s303}`)**: 기존 `g12` 및 `s101 g16 A05/F05`와 짝지어 3시드 전 쌍에서 **가압 `ΔΦ(F−A)`의 방향과 격자 이동량**을 개발 판독한다.
2. **명시적 금지 주장 (`A-01`, `A-03`, `R2-07`)**:
   - **정식 A/F 등급 선언 금지**: `K02`는 `g12`/`g16` 2개 격자뿐이며 탈압(`UNLOAD`)이 없으므로 정식 A/F 등급이나 3D 아키텍처 채택을 선언하지 않는다. `U4`, `h_sep`, 되튐은 **`NOT_MEASURED_LOAD_ONLY`**로 기록하며 원본 드라이버 JSON의 이력(`u4_pass`)은 별도 참조 필드로만 보존한다.
   - **정식 `12/16/24` 사다리 종결 선언 금지**: `g20`은 개발 3점 선별용이며, 정식 사다리 종결이 의사결정에 필요하거나 밴드/서열이 흔들릴 경우 `g24`를 별도 승인한다.

---

## 2. 실행 매트릭스 (19팔 · 단계별 회수 우선 스케줄)

| 단계 | 팔 집합 | 팔 수 | 조건 (`n_disks=64`, `do_unload=False`) | 목표 가압 `P/E` | 보조 공통 가압점 `P/E` | 안전 상한 `limit_s` |
|---|---|---:|---|---:|---:|---:|
| **Stage 1 (우선 회수)** | `K02_g16` | **10** | `κ=0.20`, `cells=16` (실격자 `242/240/239`): `A05/F05 × s202/303` (4) + `A00/F00 × s101/202/303` (6) | `0.40` | `0.38` | `43,200 s` (`12h`) |
| **Stage 2 (장시간 병렬)** | `K10_g20` | **9** | `κ=1.00`, `cells=20` (실격자 `303/299/299`): `S(μ=.5), F05(μ=.5), F00(μ=0) × s101/202/303` | `0.25` | `0.24` | `108,000 s` (`30h`) |

- **예산 단위 및 상단 경계 (`audit_prelaunch_hit2_r2_1203`)**: 16–19시간은 **머신 벽시계 경과시간(wall-clock)** 기준이다. Stage 1 최장 추정(`2.02 h`)과 Stage 2 최장 추정(`17.53 h`)을 순차 실행하면 시험·I/O 제외 상단 추정은 **`19.55 h`**다. 엄격한 19시간 마감이 필요할 경우 `PHASE=k02_g16`으로 Stage 1을 먼저 완결·보존한 뒤 남은 벽시계를 확인하여 `PHASE=k10_g20` 투입을 결정한다. 팔당 안전 상한(`12h`/`30h`)은 팩 전체 벽시계 목표와 별개다.
- **정식 실행 진입점 및 스레드·RSS 기록 (`R2-08`)**: 공식 진입점은 **`run_hit2_stepA2c.sh`**로, Python 기동 전 `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1` 4개 변수를 모두 선지정한다. Python 러너에서도 `numpy` import 이전에 4개 변수를 `setdefault`하며 4개 값 전부를 팔 메타(`arm_meta.json`)와 요약(`stepA2c_summary.json`)에 기록한다. `max_rss_mb`는 Linux 프로세스 누적 고수위(`ru_maxrss`)이며 현장 9팔 동시 처리율·RSS는 실행 시 실측한다.

---

## 3. 사전 고정 판독·수렴·재개 규약 (`A-01..A-03, X-01, R2-01..R2-08`)

### 3.1 `A-01` / `R2-01` — K02 3시드 구간 및 두 판정식 자동 집계
- 시드 `i ∈ {101, 202, 303}` **3시드가 모두 존재하고 유한할 때만** 3시드 개발 판독을 발행한다(일부 시드 누락 시 `INCOMPLETE_SEEDS`, 한쪽 구간만 전달 시 `ValueError`).
- 정본 `memo_v3_2.md` §4 상세 구간식(`L453`)과 요약식(`L96`, 구간 전체 최악 평균 절대차 `mean(max(|L_i|, |U_i|)) <= 0.01` 및 전 시드 구간 `[-0.02, +0.02]` 포함 조건; 점추정치 전용 표지는 별도 `memo_v32_summary_point_only_class`로 분리)을 **모두 산출·병기**하여 요약 분석의 `k02_analysis`에 기록한다.
- 과거 `Step A-2` / `rem6` / `Step A-2B` 보관 아카이브(`.tar.gz` 또는 디렉터리)를 `--baseline`으로 연결(본실행 또는 `--analyze-only` 오프라인 진입점)할 때는 **정확히 등록된 `(κ, contact, μ, cells, seed)` 조건과 고정 7개 원천(`sources`)·원 해시·격자·`dt`·패킹 해시·자연 행정 완결**이 일치하는 팔만 채택하며, tar 내부의 정규화 동명 경로 또는 동일 정규 키에 내용이 다른 중복 기록이 감지되면 순서와 무관하게 즉시 처리를 중단한다(바이트 동일 중복만 멱등 수용).

### 3.2 `A-02` / `R2-02` / `R2-07` — 고정 드라이버 정지점 일치 및 고정 시간창(`0.010`) 분리
- `compute_trace_readouts()`는 `suyoung_planA_step2_driver.py`와 동일한 25점 창 평균(`float(np.mean(p_arr[idx-24:idx+1]))`) 및 상한 우선 규칙(`s2.check_3b_load_stop`, `p_cap = 0.50` 우선)을 정확히 재현한다. 상한 도달 시 `native25_target.status = "HIT_PRESSURE_CAP", phi_m = null`로 기록하고, 상한 무시 문턱 교차는 별도 필드 `native25_threshold_crossing_ignoring_cap`으로 분리한다.
- 게시 및 재개 시 `result.json`의 `hit_cap`, `phi_m_at_target`, `phi_d_at_target`, `steps_done`이 `trace.csv` 드라이버 재현 정지점과 모순되면 즉시 거부한다. 정식 `RUN` 팔에서 목표·상한 모두 미도달인 `COMPLETE`는 드라이버의 자연 가압 행정 한도(`natural_max_load_steps = ceil(0.35 * width / (v_wall * dt))`)까지 전장 완주한 경우에만 수용하고, 조기 절단 기록은 게시·재개·오프라인 모두 거부한다. `max_steps_override` 단기 시험은 별도 처분(`SHORT_OVERRIDE_COMPLETE`)으로 분리한다.
- 18개 `S3B_COLUMNS`(특히 `mean_abs_theta_AM_rad`) 누락 시 `0.0`으로 대체하지 않고 즉시 오류를 발생시킨다.
- 후방 고정 물리 시간창 **`Δt_win = 0.010`** 스텝 충격량 적분(`fixed_window_target`), 보조 공통점(**K10 `0.24` / K02 `0.38`**), 원시 가압 곡선 `P(Φ_m = 0.86, 0.90, 0.94)`를 독립 필드로 저장하며, 미도달 시 보간 없이 `NOT_BRACKETED`와 실제 최댓값만 남긴다.

### 3.3 `A-03` / `R2-01` / `R2-06` — 실제 정수 격자 9계열 Richardson 및 시드별 서열·압력비
- 요약 분석의 `k10_analysis`에 다음을 자동 출력한다:
  1. 시드별(`101/202/303`) `g20` 접촉 서열(`F0.0 > F0.5 > S` → `ORDER_OK` / `ORDER_REVERSED` / `INCOMPLETE_OR_NOT_BRACKETED`)
  2. 시드별·격자별(`g12/g16/g20`) `Φ_m = 0.86, 0.90` 원시 압력비 `P(S)/P(F0.5)` (양수 분모 검사 포함)
  3. 시드별 `F0.0` CB20(`[0.94, 1.00]`) 판정(하한 `0.94` 및 상한 `1.00` 이탈 분리)
  4. 9개 `(S, F05, F00) × (101, 202, 303)` 계열의 실제 정수 격자 `h = 1/grid` 3점 Richardson 표(`--baseline` 연결 시 전 9계열 산출, 미연결 시 `PENDING_MISSING_GRIDS`).
- Richardson 외삽은 **단조 동부호 + 엄격 `p > 0.5`**(정확히 `p = 0.5` 포함 `p <= 0.5`는 `N/A_ORDER_LE_0P5`)일 때만 산출하며, 닫힌 CB20 구간 `[0.94, 1.00]` 경계는 `1e-9` 수치 오차를 허용하여 정확한 외삽 극한 `1.0`은 구간 내로, 실제 초과(`> 1.0 + 1e-9`)는 `EXTRAP_EXCEEDS_1P00_UPPER_BOUND`로 구분한다.

### 3.4 `X-01` / `R2-03` / `R2-04` / `R2-05` — 사양 결속 · 단일 작성자 · 실패 보존 · 음성 회귀
- 팔별 **`spec_sha256`**에 7개 고정 원천 + 2개 고정 드라이버 + 러너 SHA + 사전 산출된 **`pack_sha256`, 실제 `grid`, 정확한 `dt`, `v_wall`, `natural_max_load_steps`, `p_cap`, `limit_s`**, 접촉·`μ`·목표/보조 압력·시간창·`do_unload` 전부를 결속한다.
- 게시·재개 검증의 출처 계약: `pack_sha256`, `grid`, `dt`, `v_wall`, `phi0`, `kappa_actual`, `n_se_disks`, `n_am_disks`, `schedule_kind="RUN"`, `sources`는 원 `result.json`에서 직접 대조하고, 고정 드라이버 스키마가 쓰지 않는 예산(`limit_s`)·압력 상한(`p_cap_over_E`)은 계약·호출 인자·`arm_meta.json`/`spec_sha256`에서 검증하되 원 `result.json`에 선택적으로 기록된 값이 계약과 모순되면 즉시 거부한다. `trace.csv` 전 `LOAD` 행의 시간 간격(`dt`)과 드라이버 정지점·자연 행정 길이도 함께 검증한다.
- `run_crosscheck_100()`은 4개 관측치와 4개 차이 모두에 명시적 `math.isfinite` 검사를 선행하여 어느 열에 `NaN`/`inf`가 나와도 게시와 Stage 1 진입을 모두 차단한다.
- **`TIME_LIMIT`, 중단 스테이징 및 검증 실패 자료 보존**: 비완료·중단·검증실패·예외 팔은 완료 캐시(`out/<arm>`)에 게시하지 않되, 읽을 수 있는 원 `trace.csv`·`result.json`·`receipt.json`을 삭제하지 않고 `out/_incomplete/<arm>.<status>.<pid>.<ts>/`에 `arm_meta.json`(`file_complete=false`)과 함께 온전히 보존한다.
- **단일 작성자 잠금 및 오프라인 요약 분리**: 본 실행과 `--analyze-only` 모두 동일한 출력 루트(`.stepA2c.lock`) 배타 잠금을 획득하며, 팔별 실행은 `.<arm>.lock`으로 보호한다. `--analyze-only`는 본 실행의 `stepA2c_summary.json`을 절대 덮어쓰지 않고 별도 `stepA2c_offline_analysis.json`에 기록하며 기존 본 실행 요약의 해시·`crosscheck_ok`·차이 증명을 연결한다. 복구 루틴(`_recover_interrupted_publish`)은 `.staging.<pid>.*` 소유 PID 생존 여부를 확인해 실행 중인 다른 작성자의 임시 폴더를 절대 삭제하지 않는다.
