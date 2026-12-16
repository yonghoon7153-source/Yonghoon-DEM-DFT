[AGY 독립 리뷰] W1H-FIX2-RECHECK-1216 — GO (도구 v0.3 · 등록 §8-A A-6 승인 · 새 P1 = 0건 · 기존 agy 지적 5/5 + SELF-240 모두 닫힘 · 새 P2 = 1건 · 새 P3 = 1건 비차단)
요청: docs/reviews/rebuttal_w1h_fix2_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ 5c14c273d606ed040047ab451c7d3336bd6ee376)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).

---

## 0. 결론 및 적용 범위

- **결론**: **`GO`** (도구 v0.3 `scripts/suyoung_3d_wave1h.py` · 시험 `scripts/test_suyoung_3d_wave1h.py` · 등록 §8-A `A-6` `preregistration_draft.md` 승인 — **새 P1 = 0건**, 직전 회차 agy **지적 5/5 (`W1HFX-P2-01..04`, `W1HFX-P3-01`) + `SELF-240` 모두 닫힘**, 새 P2 = 1건 · 새 P3 = 1건은 모두 CLI 판정·보고 숫자에 영향을 주지 않는 비차단 알려진 한계).
- **승인 범위**:
  - 1저자 GO 뒤, 단일 7줄 v0.3 manifest 와 단일 `--run-id`, 새 산출 폴더(`post_v03/`), `afterok` 의존으로 CPU 후처리 4단계(`r101`, `r202`, `t16 h1`, `t16 h2`) 및 평가(`EVAL_W1H`)를 진행할 수 있다.
  - 잠긴 생산자 3파일 · 동결 Wave 1G 도구 · Wave 1F/1G 봉인 자료 0바이트 무변경, 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위(`TECH_ERROR > SCIENTIFIC_HOLD > GO`) 무변경, `preregistration_draft.md` 삭제 0줄을 직접 확인했다 `[직접 재현 · 원자료 대조]`.
- **범위 밖 · 미확인 (이번 판정으로 닫지 않음)**:
  - 타 창(Codex) 지적 항목의 처분·대조 · 리포 밖 서버 블록 v0.3 작성·실행 · 실제 GPU 2팔(`H1`, `H2`) CUDA 커널 실행 및 실제 `14c` `.npz` 상태 파일 검증은 **`[범위 밖 · 미확인]`** 으로 유지한다.
  - 독립 재현 환경: Python 3.14.10 · NumPy 2.5.4 (요청자 컨테이너 Python 3.11.18 / 3.10.20 과 다른 판에서 `W1H_HEAVY=1` 54/54 포함 전수 재현).

---

## 1. 직전 회차(`W1H-FIX-RECHECK-1215`) agy 지적 닫힘 판정표 및 F1·F2·F7 교차 확인

> 결정적 재현 스크립트: `docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py` (2회 연속 실행 바이트 동일 `2,329 B`, sha256 3645743c4bfbb631a23f2af63361e76ab186abf3fa8291a7ffd64eeac8839728 · `VERIFY_W1H_FIX2_RECHECK_ALL_OK`).

| 지적 ID (원장 ID · 고침) | 요약 | 판정 | v0.3 / A-6 독립 재현 결과 | 근거 |
|---|---|---|---|---|
| `W1HFX-P2-01` (`W1HFA-P201` · F4) | 파이썬 API 빈 `adopted_tools={}` 가 `None == None` 통과 | **닫힘** | `adopted_tools_errors_w1h` 추가: 키 셋 3종 · `wave1g_tool_sha256` 핀 · `producer_sha256` 3파일 핀 · `wave1h_tool_sha256` hex64 강제. 빈 `{}` 투입 시 `EVAL` **`TECH_ERROR`**, `check_reuse_binding_w1h` **`TECH_ERROR`** 로 차단. (API 단독 구판 hex64 허용 경계는 새 P2 `W1HFX2-P2-01` 로 분리 기록) | `[직접 재현]` |
| `W1HFX-P2-02` + `SELF-240` (`W1HFA-P202` · F3) | `TECH_ERROR` 시 비교 수치 잔류 및 `RUN_TAU2_16` `tech_after` `tau2`/`offsets` 잔류 | **닫힘** | 공개 평가 기록(`numbers_withheld=True`)에서 5종 비교 수치 `None` · `mech/transport_reasons=[]` · 타 시드 `WITHHELD_ON_TECH_ERROR` · 실수 0건 · `CANARY`/입력 숫자 0건; `RUN_TAU2_16` 중간 삭제(`tech_after`) 시 공개 반환·`.refused.json`·콘솔에서 `tau2_geom16=None` · `offsets` 제거 · 실수 0건; `EVAL_W1H` 콘솔은 `GO` 와 `SCIENTIFIC_HOLD` 가 바이트 동일(`rc=0`, 판정 낱말 없음); 원문·수치는 `<기록>.detail.json` 으로 분리(A-6 열람 경계 내) | `[직접 재현]` |
| `W1HFX-P2-03` (`W1HFA-P203` · F2) | `validate_w1h_new_arm_receipt` `floor_plane_box == k_exp/nx` 미대조 (`0.10` 통과) | **닫힘** | `floor_plane_box` 를 등록 `k_exp/nx` (`7/280 = 0.025`, 허용폭 `1e-6`) 와 대조. 바닥 `0.10` 일괄 평행이동 반례 → **`TECH_ERROR`** (`s101_14c:floor_plane_box_not_registered`); 잠긴 생산자 실제 `7*(1/280)` (`0.024999999999999998`) 및 6자리 영수증 `0.025` 는 0오류 통과 | `[직접 재현]` |
| `W1HFX-P2-04` (`W1HFA-P204` · F5) | `scan_hygiene_w1h` `.out`/`.err` CR·BOM 미검사 및 손상 `.tgz` `ReadError` | **닫힘** | `.out`/`.err` 본문 및 `.tgz` 멤버에서 `tree_cr`/`tree_bom`/`member_cr`/`member_bom` 검출; 손상 `.tgz` 는 예외 없이 `HYGIENE_VIOLATION` (`tgz_unreadable:ReadError`) 반환하며 같은 호출의 트리 위반(`tree_cr`, `tree_bom`)도 함께 보존 | `[직접 재현]` |
| `W1HFX-P3-01` (`W1HFA-P301` · F6) | `grid[2] > 0` 만 검사 및 `load_target_nz_expected` · `tau_grid` · `bytes_after` 선택 취급 | **닫힘** | `WAVE1H_REGISTERED_GRID_Z = {12: 232, 14: 269}` 강제(`grid[2]=1` → `registered_grid:receipt_grid_z`), `load_target_nz_expected` · `voxel_load.tau_grid` · `bytes_after` 삭제 및 `bytes_after=True` 전원 **`TECH_ERROR`** 차단 | `[직접 재현]` |
| *(F1 · F2 창 사슬 · F7 신규 관문 회귀 확인)* | 저장 자릿수(`4/5/6`) · `14c` 창 원정밀도 일치 · `--run-id` & 옆 거부 파일 | **정상 · 회귀 0** | ① F1: 무작위 `round(raw, d)` **25,000건** 오거부 0건, 1-ULP 초과(`4.576200000000001` · `4.57620001`) 차단 ② F2: `w1h_window` 상단 `+1e-9` 변조 → `window_chain:w1h_window_not_t16_window` 차단 ③ F7: CLI `RUN_TAU2_16`/`EVAL_W1H` `--run-id` 누락 거부, 입력 옆 `.refused.json` 존재 시 `refusal_record_beside_input` 차단 | `[직접 재현]` |

---

## 2. 회귀 점검 · 잠긴 생산자 정상 입력 호환성 검증

| 점검 항목 | 독립 재현 결과 | 판정 | 근거 |
|---|---|---|---|
| 지문 6종 (`sha256`) | `suyoung_3d_wave1h.py` 800eca66d93dac76…, `test_suyoung_3d_wave1h.py` 14aed867b74dc00b…, 동결 `suyoung_3d_wave1g.py` 2ed364ecbaee3732…, 잠긴 생산자 3파일 76d0cf3a… / 3556aa8f… / e2278250… 전원 일치 | 일치 | `[직접 재현]` |
| 변경 범위 (`ab735a239..5c14c273d`) | Wave 1H 코드 변경 = `scripts/suyoung_3d_wave1h.py` · `scripts/test_suyoung_3d_wave1h.py` 뿐; 잠긴 생산자 3 · 동결 1G · Wave 1F/1G 봉인 자료 0바이트 무변경 (`docs/data/` 변경 13파일은 무관한 코팅 C-0 회수) | 일치 | `[직접 재현]` |
| 공식 점검 · 시험 | `--check-w1h` `CHECK_W1H_OK` (`v0.3`, `plan_sha256` d1e5f40b4cc972ba…); `test_suyoung_3d_wave1h.py` 52+2 skip (`12.60 s`); **`W1H_HEAVY=1` 54/54 통과 (`118.12 s`)**; 동결 `test_suyoung_3d_wave1g.py` **20/20 통과 (`2.62 s`)** | 일치 | `[직접 재현]` |
| CLI E2E · 오거부 0 | 7줄 v0.3 manifest + `--run-id` + 4팔 `.npz`(실제 생산자 `z_floor_box = 7*(1/280)`) 로 CLI `EVAL_W1H` **`FULL GO` (`rc=0`, `run_stamp_scope="THIS_RUN"`, `numbers_withheld=False`)** 정상 통과; `SCIENTIFIC_HOLD` 콘솔은 `GO` 콘솔과 바이트 동일(`rc=0`, 판정 낱말 0); `ev_go.detail.json` 에 임시 절대 경로 0 | **오거부 0건** | `[직접 재현]` |
| §8-A `A-6` 무삭제 · 위생 | `preregistration_draft.md` `ab735a239..5c14c273d` **삭제 0줄 · 추가 8줄**; 대상 4파일(`wave1h`, `test`, `preregistration_draft`, `v03 README`) 모두 LF(`CR=0`), `BOM=False`, `_FORBIDDEN_HYGIENE_RE` 0건, `_RAW_GPU_UUID_RE` 0건 | 일치 | `[직접 재현]` |

---

## 3. 질문 `Q1–Q4` 답변 및 요청서 §2 남긴 항목 처분 검토

- **`Q1` (API 에서 `run_id` 미지정 시 `run_stamp_scope = NOT_CHECKED`, CLI 는 필수)** `[직접 재현 · 추론]`: **수용 (비차단)**. `W1HFX-P2-01` (`adopted_tools={}` 무표지 통과)과 달리, API 에서 `run_id=None` 이면 출력에 `"run_stamp_scope": "NOT_CHECKED"` · `"run_id": null` 을 명시적으로 기록하며(`PARTIAL_NPZ_NOT_CHECKED` 와 같은 규약), `EVAL` 에 `run_id` 를 주고 `check_reuse_binding_w1h` 에 빠뜨리면 `reuse_binding_run_stamp_not_checked` 로 실패 닫힘(fail-closed) 처리된다. 서버 블록이 호출하는 CLI 두 명령(`RUN_TAU2_16`, `EVAL_W1H`)은 `--run-id` 누락·형식 오류를 모두 `rc=2` 로 거부하므로 운영 우회가 없다.
- **`Q2` (허용 목록 밖 머리를 `unlisted_reason` 으로 출력)** `[직접 재현]`: **수용 ('고정 코드만' 요구 충족)**. `reason_code_w1h` 의 반환 토큰은 구조상 `WAVE1H_REASON_SCOPES`(17) · `WAVE1H_REASON_CODES`(654, `plan_sha256` 에 고정) · `"unlisted_reason"` 밖의 어떤 입력 문자열·숫자도 담을 수 없다. 실제 동결 `w1g._check_arm_mechanical`(7종) 및 `w1g._pair_pressure_parity`(6종) 출력이 `unlisted_reason` 으로 떨어지는 오분류 0건을 확인했고, `CANARY`·실수 문자열은 `unlisted_reason` 으로 차단되면서 원문은 `<기록>.detail.json` 에 보존된다.
- **`Q3` (`<기록>.detail.json` 을 §8-A `A-1` 열람 경계 안에 두는 처분)** `[직접 재현 · 원자료 대조]`: **수용 (§8-A `A-1` 과 정합)**. 공개 콘솔·`*.refused.json`·`TECH_ERROR` 공개 `eval_w1h.json` 에서 비교 수치·실수·판정 낱말(`GO`/`HOLD`)·임의 입력 문자열이 완전히 제거되었고, 원문·수치를 별도 `<기록>.detail.json` 으로 분리해 `out_w1h/*.json`·`t16_*.json`·`eval_w1h.json` 과 같은 열람 경계로 통제하는 방식이 §8-A `A-1` 과 맞다. `_json_safe` 가 `Path` 디렉터리도 제거함을 확인했다.
- **`Q4` (`grid[2]` 등록 높이 `12c: 232, 14c: 269` 상수화)** `[직접 재현 · 원자료 대조]`: **수용 (오거부 위험 0)**. 잠긴 생산자 `bm.prepare_shifted_3way_initial_state` L131 의 식 `nz = max(round(lz_um*cells)+12, ceil((z_lid_init+5*dx)/dx)+4)` 에서 4팔의 `ceil` 직전 연속값 소수부는 `12c s101: 0.240`, `12c s202: 0.158`, `14c s101: 0.197`, `14c s202: 0.101` 로 정수 경계에서 최소 `0.101` 칸(`> 10^{14}` ULP) 떨어져 있어 NumPy/OS 판 차이에 따른 `nz` 변동이 불가능하며, `W1H_HEAVY=1` (`test_16b`) 가 Python 3.14.10 에서 4팔 모두 `232/232/269/269` 일치를 직접 확인했다.
- **요청서 §2 나머지 처분** (`PREFLIGHT_RAM`/`VRAM`/`HYGIENE_CHECK` 유지, 리포 밖 서버 블록 v0.3, `W1HPA-P201`/`W1HPC-P202`/`W1HPC-P203`/`W1HPA-P206` 유지): **모두 수용**.

---

## 4. 새 지적 목록 (새 P1 = 0건 · 새 P2 = 1건 · 새 P3 = 1건 — 모두 비차단)

### 4-1. 새 P1: **0건**

### 4-2. 새 P2 (알려진 한계 · 비차단 — 1건)

#### `W1HFX2-P2-01` — `adopted_tools_errors_w1h` 가 파이썬 API 호출에서 실행 중 도구와 다른 구판/임의 hex64 `wave1h_tool_sha256` 을 거부하지 않음
- **위치**: `scripts/suyoung_3d_wave1h.py` L1178–1195 (`adopted_tools_errors_w1h`).
- **근거**: `[직접 재현]` (`verify_w1h_fix2_recheck.py [S3] W1HFX2-P2-01`).
- **반례 · 기대값 vs 실제값**:
  - `adopted_tools = {"wave1h_tool_sha256": "0"*64, "wave1g_tool_sha256": WAVE1G_TOOL_SHA256_PIN, "producer_sha256": dict(WAVE1H_PRODUCER_SHA256)}` 와 같은 `"0"*64` 를 담은 `t16` 출처·`w1h_run` 을 파이썬 API `evaluate_w1h_refine_12c_14c` / `check_reuse_binding_w1h` 에 전달.
  - **기대값 (이상적)**: 현재 실행 중인 `suyoung_3d_wave1h.py` 지문과 달라 `TECH_ERROR`.
  - **실제값**: `w1g._is_hex64` 형식만 검사해 **`EVAL = GO / GO, both_go = True`**.
- **비차단 사유**: CLI `EVAL_W1H` 는 `verify_manifest_w1h` 가 manifest 의 `suyoung_3d_wave1h.py` 를 디스크의 현재 실행 파일과 직접 대조(`manifest_tool_mismatch:suyoung_3d_wave1h.py`)하며, API 기본값 `adopted_tools=None` 도 `live_tool_fingerprints_w1h()` 를 사용하므로 실제 서버 CLI 실행에서는 발동하지 않는다.
- **재현 명령**: `python3 docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py` (`[S3] W1HFX2-P2-01`).
- **권고 (차기 판)**: `adopted_tools_errors_w1h` 에서 `adopted.get("wave1h_tool_sha256") == live_tool_fingerprints_w1h()["wave1h_tool_sha256"]` 를 함께 검사.

### 4-3. 새 P3 (세부 방어 보강 · 비차단 — 1건)

- **`W1HFX2-P3-01`** (`scripts/suyoung_3d_wave1h.py` L1385–1410 `check_window_chain_w1h`): `w1h_window` 의 `window_box` 원정밀도 양 끝과 `nx` 는 엄격 대조하지만 설명 칸 `w1h_window.get("rule") == WAVE1H_WINDOW_RULE` 은 검사하지 않아 합성 `w1h_window["rule"] = "intersect"` 가 `GO / GO` 로 통과한다 `[직접 재현]` (`verify_w1h_fix2_recheck.py [S3] W1HFX2-P3-01`). 실제 창 양 끝이 `.npz` · `t16` 과 정확 일치하므로 수치·판정에 영향 없음.

---

## 5. 닫힌 항목 · 닫지 않은 항목 · 미열람 준수 · 실행한 명령

- **닫힌 항목**: 직전 agy 지적 5/5 (`W1HFX-P2-01..04`, `W1HFX-P3-01`) + `SELF-240` 모두 닫힘; v0.3 신규 관문 F1(25,000건 무작위 반올림 오거부 0 + 1-ULP 차단) · F2(창 사슬 + 등록 바닥) · F3(공개 코드 전용 + 콘솔 비노출 + 상세 분리) · F4 · F5 · F6 · F7(`--run-id` + 옆 거부 파일) 정상 동작 및 회귀 0; `W1H_HEAVY=1` 54/54 · 동결 1G 20/20 · 질문 `Q1–Q4` 모두 수용.
- **닫지 않은 항목 (범위 밖 · 차기 보강)**: 리포 밖 서버 블록 v0.3 실행 · 실제 GPU/CUDA `14c` 실행 및 `.npz` 상태 파일 (`[미확인]`), 타 창(Codex) 지적 항목 처분·대조, 비차단 새 P2 1건(`W1HFX2-P2-01`) · 새 P3 1건(`W1HFX2-P3-01`).
- **열지 않은 자료 (엄수)**: 이번 회차 및 직전 회차 타 창(Codex) 판정문·증거·대조표, `Rint σ` (`verdict_results.json`), `W_ad` 23런 ③ 판정, 트랙 B 12-07 54런 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`. 서버 접속 0건 · 잡 발사/취소 0건 · 잠긴 생산자/동결 1G/봉인 Wave 1F·1G 자료 변경 0건 · GitHub push 0건.
- **실행한 명령**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` 및 `git checkout -b agy/review-w1h-fix2-recheck-1216 5c14c273d606ed040047ab451c7d3336bd6ee376`
  2. `git diff --stat ab735a239 5c14c273d -- scripts docs/data` 및 `git diff ab735a239 5c14c273d -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`
  3. `sha256sum` 6종 (`suyoung_3d_wave1h.py`, `test_suyoung_3d_wave1h.py`, `suyoung_3d_wave1g.py`, `suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`)
  4. `python3 scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `v0.3`, `plan_sha256` d1e5f40b4cc972ba…)
  5. `python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 54 tests in 12.599s — OK (skipped=2)`)
  6. `W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 54 tests in 118.115s — OK`)
  7. `python3 scripts/test_suyoung_3d_wave1g.py` (`Ran 20 tests in 2.617s — OK`)
  8. `python3 docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py` (2회 연속 실행 `RUN1 == RUN2`, `2,329 B`, sha256 3645743c4bfbb631a23f2af63361e76ab186abf3fa8291a7ffd64eeac8839728 · `VERIFY_W1H_FIX2_RECHECK_ALL_OK`)
