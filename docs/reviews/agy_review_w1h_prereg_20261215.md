[AGY 독립 리뷰] W1H-PREREG-1215 — GPU 발사 GO / CPU 평가 도구·등록 §8 HOLD (결과 전 수정 필요 · 새 P1 = 3건 · P2 = 6건 · P3 = 4건)
요청: docs/reviews/rebuttal_w1h_prereg_request_20261215.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ 4d88d1f3bfe750a28e221ec531670638c8d70dd5 · Codex·agy 두 창 병렬 반박 중 agy 반박 창 단독 작성)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).

---

## 0. 결론 및 적용 범위

- **분리 결론**:
  1. **GPU 실행 · 물리 사양 · 등록 §1–§3 문턱/정의/사다리**: **`GO`** — 진행 중인 GPU 2팔 (`H1`, `H2`) 은 **중단·재실행 불요** (등록 §8 항목 2). `PRINT_ARM_ARGS` 의 `14c` 인자는 같은 시드 `12c` 팔 (`w1g.build_arm_cli_args` 및 실제 Stage 1 `G1`/`G3` 영수증 23개 공통 칸) 과 `--cells`, `--label`, `--name`, `--out`, `--save-state` **정확히 5칸만** 다르며, §2-1 직접 산출(`W1H_HEAVY=1` 21/21 통과 및 `12c/14c/16c` 독립 재현)·§2-2 추정·§2-3 VRAM 식·§3-2 이산 경계·§5 사다리 5행×4열·§1-1 `12c` 재사용 해시 핀 전량이 원자료 및 잠긴 생산자와 일치한다 `[직접 재현 · 원자료 대조]`.
  2. **새 CPU 후처리·평가 도구 (`scripts/suyoung_3d_wave1h.py`) 및 등록 §8 개정 절차**: **`HOLD (결과 열람 전 수정 필요)`** — **새 P1 3건** (`W1HPR-P1-01` · `P1-02` · `P1-03`), **P2 6건**, **P3 4건**.
     - `W1HPR-P1-01`: `EVAL_W1H` (`validate_w1h_new_arm_receipt` + `check_own_window_w1h` + `_npz_floor_check_kwargs_w1g`) 가 `14c` 팔의 격자(`grid`, `vox_nx/vox_ny`, `voxel_load.vox_grid`, `.npz` `nx/ny`) 를 등록 `14c` (`280 × 280`) 와 대조하지 않아 **`12c` (`240 × 240`) 격자·실제 `.npz` 가 `GO / GO` 로 통과**한다 (`CE-1`).
     - `W1HPR-P1-02`: `EVAL_W1H` · `check_reuse_binding_w1h` · `RUN_TAU2_16` 이 `verify_pins_w1h()` 및 `w1h_provenance` (`input_npz.sha256_after`, `bytes`, `tools` 지문 3종, `rc == 0`, `14c` `t16.arm`) 을 검증하지 않아, **구판 도구 산출물(§8 항목 3 위반)·중간 변조 `.npz` 출처·변조 생산자/1G 도구·`rc=2` 가 `GO / GO` 로 통과**한다 (`CE-2` · `CE-3`). 특히 GPU 와 동시 투입된 `w1h_r101`/`w1h_r202` 가 발사 판 도구로 이미 실행 중이므로, 도구 수정 후 구판 산출물 혼입을 코드가 차단해야 한다.
     - `W1HPR-P1-03`: 등록 §8 항목 1 이 개정 시한을 `"post/eval_w1h.json 을 열기 전에만"` 으로 적어, GPU 종료 직후 이미 생기는 `out_w1h/*.json` (기계 관문 전량 + 원점 `tau2_bulk_fv`) 과 `post/t16_w1h_*.json` (`tau2_geom16`) 의 ~8–9 h 사후 열람 창이 열려 있고, §8 항목 2 도 사전 점검 결함 시 정상 완주 GPU 팔의 무효화 여부가 모호하다.
  - **운용 조치 (GPU 재실행 0건)**: 어떤 `14c` 결과 파일(`out_w1h/*.json`, `post/t16_w1h_*.json`, `post/eval_w1h.json`)도 열기 전에 `W1HPR-P1-01..03` 을 시험 먼저 고치고, §8 항목 3 에 따라 CPU 단계(`w1h_r101`, `w1h_r202`, `w1h_t16_h1`, `w1h_t16_h2`, `w1h_eval`) 를 새 도구 한 판으로 다시 실행한다.
- **검토 환경 및 경계**:
  - 독립 재현 환경: Python 3.14.10 · NumPy 2.5.4 (요청자 컨테이너 Python 3.11.18 · NumPy 2.4.6 과 다른 판에서 전수 재현).
  - 잠긴 생산자 3파일 · 동결 Wave 1G 도구 · Wave 1F/1G 봉인 자료 0바이트 무변경; 서버 접속 0건 · 생산 GPU/CPU 런 0건.
  - 리포 밖 서버 제출/감시/회수 블록 및 Taichi CUDA 커널 실제 `14c` 실행은 **`[리포 밖 · 미확인]`** 으로 유지한다.

---

## 1. 독립 수치 · 규약 교차검증 표 (`S0` · `Q1–Q8`)

> 빠른 결정적 재현 스크립트: `docs/reviews/agy_w1h_prereg_evidence_20261215/verify_w1h_prereg.py` (2회 연속 실행 바이트 동일 `2,647 B`, sha256 4b18dd9cee5c6ca9f65d8659f139b9fe005a2e0c68448f072eb74f651a6dea56 · `VERIFY_W1H_PREREG_ALL_OK`; `--include-heavy` 옵션으로 `12c/14c/16c` 생산자 직접 산출 포함 가능).

| 항목 | 등록서 / 요청자 보고 | 반박 독립 재현 결과 | 판정 | 근거 |
|---|---|---|---|---|
| `S0` 지문·자체점검·공식시험 | 5파일 sha256, `CHECK_W1H_OK`, `test_w1h` 20+무거운 1, `test_w1g` 20/20 | 5/5 sha256 완전 일치, `CHECK_W1H_OK` / `CHECK_W1G_OK`, `test_w1h` 20/20 (`4.05s`) + `W1H_HEAVY=1` **21/21 (`41.35s`)**, `test_w1g` 20/20 (`2.77s`), 대상 3파일 LF(`CR=0, BOM=0`) · 위생 위반 `0` | 일치 | `[직접 재현]` |
| `Q1` `14c` 생산자 인자 (`PRINT_ARM_ARGS`) | 같은 시드 `12c` 와 5칸만 다름, 상대 경로만 | `H1↔G1` · `H2↔G3` 모두 `--cells`, `--label`, `--name`, `--out`, `--save-state` 5칸만 다름; 실제 Stage 1 `G1`/`G3` 영수증 공통 23/23 칸 일치; 절대/`~`/`..` 및 재사용 팔 거부 | 일치 (`P2-04`) | `[직접 재현 · 원자료 대조]` |
| `Q2` `12c` 재사용 핀 · 결속 재계산 | Stage 1 원본/사본/`t16`/`.npz` 핀, 4자리 저장값 재계산 일치 | `WAVE1H_REUSE_12C` 7종 핀이 Stage 1 `RAW_SHA256`·`SHA256SUMS`·`.done`·영수증·`t16` 과 100% 일치; 단 `check_reuse_binding_w1h` 가 `rc=2`/변조 `sha256_after`/구판 `tools` 통과(`CE-3` **`P1-02`**), `EXACT`↔`WITHIN_TOL` 오거부(`CE-4` `P2-02`), `s101` 오프셋 10 이 4dp 반올림 경계 `0.0028` ULP 근접 | **결함 (`P1-02`, `P2-02`, `P2-05`)** | `[직접 재현 · 원자료 대조]` |
| `Q3` 제 창 · 제 격자 규칙 | 팔별 `window_box` (`tol 1e-6`) · `vox_nx/ny` · `state=load` · `r_gb=0` 강제 | `intersect` 절단(`-0.005` box) 차단 통과; 단 `validate_w1h_new_arm_receipt`·`check_own_window_w1h` 가 등록 격자 `280×280` 을 검증하지 않아 **`12c` (`240×240`) 격자+실제 `.npz` 가 `GO / GO` 로 통과 (`CE-1` `P1-01`)**; `r_gb=False` 통과(`CE-7` `P2-04`) | **결함 (`P1-01`, `P2-04`)** | `[직접 재현]` |
| `Q4` VRAM 사전 점검 (`PREFLIGHT_VRAM`) | 배정 ≥ `20,480 MiB`, 첫 줄 상한 ≥ `13.285 GiB` (`min(18, 0.85 tot, 0.90 free)`) | 식 `20480×0.9/1024 = 18.0`, `10576×0.9/1024 = 9.3` 정확; 단 `13.285` 는 간접비 0(실측 예상 `13.64–13.84 GiB`, 10진 GB `14.264 GB`), `row0!=assigned` 에서 `free=15200` (`cap=13.4`) 통과(`CE-8`), `gpu_mem_gb=inf` 통과(`CE-9`) | 알려진 한계 (`P2-01`) | `[직접 재현 · 원자료 대조]` |
| `Q5` `EVAL_W1H` 판정 · 우선순위 | Wave 1G 관문 함수 호출, 엄격 AND, `TECH > HOLD > GO`, 엄격 `<` | 6종 엄격 `<` 경계 전부 `HOLD`, 비관통 1/16 `HOLD`, FV 미수렴·원점 4dp 차·위조 C1R(`>1e-6`) 전부 `TECH_ERROR`; 단 `CE-1` (`P1-01`) · `CE-2` (`P1-02`) 가 `GO / GO` 로 누출 | **결함 (`P1-01`, `P1-02`, `P2-04`)** | `[직접 재현]` |
| `Q6` 입력 지문 · 중간 변경 · 경로 위생 | 배열 읽기 전 지문 대조, 중간 변경 `TECH_ERROR`, 경로/계정 무노출 | 중간 변조 `CE-12` (`rc=2, TECH_ERROR`) 통과; 단 `EVAL_W1H` 에서 `sha256_after`/`tools` 미검증(`P1-02`), `_cli_eval` 예외 시 절대 경로 누출(`CE-10`), 중간 삭제 미포착(`CE-11`), `HYGIENE_CHECK` `.out`/UUID 미스캔(`CE-13`) | **결함 (`P1-02`, `P2-03`, `P2-05`)** | `[직접 재현]` |
| `Q7` §2 직접 산출 · 추정 · §3-2 · §5 | `14c` `[280,280,269]` · 69,020,179점 · `dt 9.476899e-5` · `13.2846 GiB` · `16c 19.78 GiB` · §2-2 `[추정]` · §5 사다리 | `12c s101/s202` · `14c s101/s202` · `16c s101` 직접 산출 **전 항목 일치** (`14c` `14,264,204,216 B = 13.284575 GiB`, `16c` `21,233,109,080 B = 19.774874 GiB`); §2-2(RAM 하한 `20.3991 GiB → 56 GiB`, `run_s` 멱지수 `3.842/3.691`, RSS·NPZ·시간), §3-2(`-0.54%/-0.66%`, `[-1.07%,-0.33%]`), §5(5행×4열 20/20) **완전 일치**, `[추정]` 표지 제자리 | 일치 (`P2-06`, `P3-02`) | `[직접 재현 · 원자료 대조]` |
| `Q8` §8 발사 뒤·결과 전 절차 | `post/eval_w1h.json` 열기 전 개정, GPU 유지, CPU 새 판 단일 평가 | `post/eval_w1h.json` 보다 8–9 h 앞서 생기는 `out_w1h/*.json`·`post/t16_*.json` 열람 차단 누락, §8 항목 2 사전 점검 결함 시 GPU 무효화 조건 모호, §8 항목 3 도구 단일 판 강제가 코드에 없음(`P1-02`) | **결함 (`P1-03`, `P1-02`, `P3-03`)** | `[원자료 대조 · 추론]` |

---

## 2. 새 지적 목록 (P1 3건 · P2 6건 · P3 4건) 및 수정 제안

### 2-1. P1 (보고 판정·관문 보증·결과 전 절차를 깨는 결함 — CPU 평가 도구·등록 §8 HOLD, GPU 재실행 불요)

#### `W1HPR-P1-01` (Q3 · Q5) — `EVAL_W1H` 가 등록 `14c` 격자(`280 × 280`) 를 검증하지 않아 `12c` (`240 × 240`) 격자·실제 `.npz` 가 `GO / GO` 로 통과
- **위치**: `scripts/suyoung_3d_wave1h.py` L673–693 (`check_own_window_w1h`), L700–815 (`validate_w1h_new_arm_receipt`), L851–854 (`_eval_pair_w1h`); 연계 `scripts/suyoung_3d_wave1g.py` L1444–1455, L1561–1585.
- **근거**: `[직접 재현]` (`verify_w1h_prereg.py [S4] CE1_P1_01_wrong_12c_grid_on_14c_arm`).
- **원인**:
  1. `validate_w1h_new_arm_receipt` 는 `cells_per_d_se == 14`, `box_um == [20, 20, 18]`, `floor_plane_k == 7` 만 검사하고 **`receipt["grid"]` (`[280, 280, nz]`) 와 `voxel_load["vox_grid"][:2]` (`[280, 280]`) 를 전혀 검사하지 않는다**.
  2. `w1g.check_two_stage_servo_heights_w1g` 는 `grid[0]` 을 그대로 신뢰해 `nx = int(grid[0])` 으로 `dx_um` 을 대조하므로 `grid = [240, 240, 232]` + `dx_um = 0.08333` 이 그대로 통과한다.
  3. `check_own_window_w1h` L687 은 `tb["vox_nx"] == grid[0]` 만 비교하므로 `grid[0]` 과 `vox_nx` 가 둘 다 `240` (`12c`) 이면 통과한다.
  4. `_npz_floor_check_kwargs_w1g` 는 `cells_per_d_se=14` 를 넘겨받을 때 `.npz` 의 `nx`, `ny` 를 읽지 않는다.
- **반례 · 기대값 vs 실제값**:
  - 합성 `H1` (`14c` 팔) 에 `grid = [240, 240, 232]`, `dx_um = 0.08333`, `voxel_load.vox_grid = [240, 240, 127]`, `t16.vox_nx = 240`, `t16.vox_ny = 240` 및 디스크상 실제 `nx = 240, ny = 240` 인 `.npz` 파일(sha256 일치)을 넣어 `evaluate_w1h_refine_12c_14c` 를 호출.
  - **기대값**: `mechanical_verdict = "TECH_ERROR"`, `transport_verdict = "TECH_ERROR"`, `both_go = False`.
  - **실제값**: **`mechanical_verdict = "GO"`, `transport_verdict = "GO"`, `both_go = True`, `tech_reasons = []`**, 평가 출력 `seeds.s101.window.arm_14c.nx = 240`.
- **재현 명령**:
  ```bash
  python3 docs/reviews/agy_w1h_prereg_evidence_20261215/verify_w1h_prereg.py
  # [S4] CE1_P1_01_wrong_12c_grid_on_14c_arm 확인
  ```
- **수정 제안** (시험 먼저):
  - `validate_w1h_new_arm_receipt`: `exp_nx = int(round(c["lx_um"] * spec["cells_per_d_se"]))` (`280`), `exp_ny = int(round(c["ly_um"] * spec["cells_per_d_se"]))` (`280`) 를 강제해 `receipt["grid"][:2] == [exp_nx, exp_ny]`, `voxel_load["vox_grid"][:2] == [exp_nx, exp_ny]` 및 `abs(dx_um - c["lx_um"] / exp_nx) <= 1e-4` 를 검증.
  - `check_own_window_w1h`: `expected_nx`, `expected_ny` (`240` / `280`) 를 직접 받아 `tb["vox_nx"] == expected_nx` · `tb["vox_ny"] == expected_ny` 를 강제.
  - `_eval_pair_w1h`: `npz_14c` 가 주어지면 `nx == 280`, `ny == 280`, `lx_um == 20.0`, `ly_um == 20.0` 메타데이터도 대조.

#### `W1HPR-P1-02` (Q2 · Q5 · Q6 · Q8) — `EVAL_W1H` · `check_reuse_binding_w1h` · `RUN_TAU2_16` 이 `w1h_provenance` (`sha256_after`, `bytes`, `tools` 지문 3종) · `rc` · `14c t16.arm` · `verify_pins_w1h()` 를 검증하지 않아 구판·변조 산출물이 `GO / GO` 로 통과
- **위치**: `scripts/suyoung_3d_wave1h.py` L443–544 (`run_tau2_geom16_from_npz_w1h`), L610–655 (`check_reuse_binding_w1h`), L830–998 (`_eval_pair_w1h`, `evaluate_w1h_refine_12c_14c`).
- **근거**: `[직접 재현]` (`verify_w1h_prereg.py [S4] CE2_P1_02_14c_bad_provenance_and_tools`, `CE3_P1_02_12c_recompute_bad_provenance_and_tools`).
- **원인**:
  1. `RUN_TAU2_16` 은 `w1h_provenance["tools"]` (`wave1h_tool_sha256`, `wave1g_tool_sha256`, `producer_sha256`) 와 `input_npz` (`sha256`, `bytes`, `sha256_after`) 를 기록하지만 **`verify_pins_w1h()` 를 호출하지 않는다**.
  2. `check_reuse_binding_w1h` (L626–629) 와 `_eval_pair_w1h` (L876–881) 는 `w1h_provenance["input_npz"]["sha256"]` 한 칸만 대조하고, **`sha256_after == sha256`**, **`bytes` 일치**, **`rc == 0`**, **`14c` `t16["arm"] == name_14c`**, **`tools.wave1g_tool_sha256 == WAVE1G_TOOL_SHA256_PIN`**, **`tools.producer_sha256 == WAVE1H_PRODUCER_SHA256`**, **`tools.wave1h_tool_sha256 == 현재 실행 중인 suyoung_3d_wave1h.py sha256`** 을 일절 검사하지 않는다. `EVAL_W1H` 도 `verify_pins_w1h()` 를 호출하지 않는다.
  3. **현장 직결 위험 (§8 항목 3)**: GPU 와 동시 제출된 `w1h_r101`/`w1h_r202` (5 h) 는 발사 판 도구(`c19de044…`) 로 이미 실행 중이다. §8 항목 3 대로 반박 후 도구를 수정할 때 구판 `t16_recompute` 또는 구판 `t16_h1/h2` 가 섞여 들어가도 `EVAL_W1H` 가 이를 차단하지 못하고 `"평가는 마지막 판 도구 하나로만 한다"` 규약을 조용히 위반한다.
- **반례 · 기대값 vs 실제값**:
  - `CE-2` (`14c` `t16`): `arm = "TOTALLY_WRONG_ARM"`, `rc = 2`, `input_npz.sha256_after = "f"*64 != sha256`, `bytes = 999999`, `tools = {"wave1h_tool_sha256": "0"*64, "wave1g_tool_sha256": "0"*64, "producer_sha256": {}}` 투입 → **기대값**: `TECH_ERROR` / **실제값**: **`mech = GO, trans = GO, both_go = True`**.
  - `CE-3` (`12c` `recomputed_t16`): `rc = 2`, `bytes = 1`, `sha256_after = "f"*64 != sha256`, `tools` 전부 `"0"*64` 투입 → **기대값**: `TECH_ERROR` / **실제값**: **`check_reuse_binding_w1h() -> status = "OK", reasons = []`**.
- **재현 명령**:
  ```bash
  python3 docs/reviews/agy_w1h_prereg_evidence_20261215/verify_w1h_prereg.py
  # [S4] CE2_P1_02_14c_bad_provenance_and_tools, CE3_P1_02_12c_recompute_bad_provenance_and_tools 확인
  ```
- **수정 제안** (시험 먼저):
  - `RUN_TAU2_16` 및 `evaluate_w1h_refine_12c_14c` 진입 시 `verify_pins_w1h()` 실행(실패 시 `TECH_ERROR` / `REFUSED_PIN_MISMATCH`).
  - `check_reuse_binding_w1h` 와 `_eval_pair_w1h` 에 공통 `_verify_w1h_provenance(t16_obj, *, expected_arm, expected_npz_sha256, expected_npz_bytes, live_w1h_sha256)` 추가: `t16.get("arm") == expected_arm`, `t16.get("rc") == 0`, `sha256 == sha256_after == expected_npz_sha256`, `bytes == expected_npz_bytes`(주어진 경우), `tools.wave1g_tool_sha256 == WAVE1G_TOOL_SHA256_PIN`, `tools.producer_sha256 == WAVE1H_PRODUCER_SHA256`, `tools.wave1h_tool_sha256 == live_w1h_sha256` 강제(하나라도 어긋나면 `TECH_ERROR`).

#### `W1HPR-P1-03` (Q8) — 등록 §8 항목 1 의 `"post/eval_w1h.json 을 열기 전에만"` 경계가 GPU 수신·`t16` 사후 열람 창(~8–9 h)을 열어 두며, 항목 2 의 사전 점검 결함 시 GPU 무효화 조건이 모호함
- **위치**: `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md` §8 L280–284.
- **근거**: `[원자료 대조 · 추론]` (`preregistration_draft.md` §4-4, §8; `scripts/suyoung_3d_am_benchmark.py` L5198–5345).
- **기대값 vs 실제값**:
  1. **열람 경계 구멍**: 서버에서 GPU 잡(`w1h_h1`, `w1h_h2`)이 끝나면 `post/eval_w1h.json` 보다 약 8–9시간 앞서 `out_w1h/<팔>.json` 이 생성되며, 이 파일에는 이미 **`phi_deformed_j_load` · `f_am_top_hold_end` (기계 관문 판정값 전량)** 와 **`voxel_load.tau2_bulk_fv` (원점 `(0,0)` 수송값)** 이 들어 있다. 이어서 `post/t16_w1h_*.json` 에는 **`tau2_geom16` (수송 관문 판정값 전량)** 이 들어 있다. 따라서 `"post/eval_w1h.json 을 열기 전에만"` 만으로는 GPU 수신·`t16` 을 먼저 열어본 뒤 등록 문구/CPU 도구/GPU 무효화 여부를 사후 선택할 여지가 남는다.
  2. **항목 2 사후 선택 여지**: `"짚은 결함이 생산자 인자 · GPU 잡 사전 점검 · 수신 검증에 걸릴 때만 그 팔을 TECH_ERROR 로 보고 1저자에게 올린다"` 는 문장은, `PREFLIGHT_VRAM` 의 경계 결함(`W1HPR-P2-01`) 처럼 사전 점검 자체에 결함이 지적되었으나 정작 GPU 잡은 올바른 `PRINT_ARM_ARGS` 와 배정 장치로 `AM_3WAY_PASS` 를 완주한 경우에 그 팔을 유지할지 버릴지 사후 재량을 남긴다.
  3. **항목 1 고정 목록 누락**: 항목 1 은 문턱·`τ²_geom16` 정의·판정표·우선순위만 불변으로 열거했고, **팔 등록부 · 시드 쌍 · 제 창 규칙(`own_window_each_arm`) · 실패 처분표(§2-4 · §3-3)** 는 빠졌다.
- **고칠 문장 제안** (`preregistration_draft.md` §8 항목 1–2 교체안):
  > `1. 등록 문장 · 도구 개정은 서버의 어떤 14c 결과 파일 (out_w1h/*.json · post/t16_w1h_*.json · post/eval_w1h.json 및 그 수치 출력 로그) 도 열기 전에만 허용하며 '발사 뒤 · 결과 전 개정' 표지로 이 절에 적는다 (진행 확인은 sacct · done/*.done · .out 끝 줄 상태 표지 등 물리 수치가 없는 메타데이터만 허용). 문턱 · τ²_geom16 정의 · 판정표 · 우선순위 · 팔 등록부 · 시드 쌍 · 제 창 규칙(§3-2) · 실패 처분표(§2-4 · §3-3)는 바꾸지 않는다.`
  > `2. GPU 팔 (잠긴 생산자 · 인자 = PRINT_ARM_ARGS) 은 그대로 둔다. 생산자 인자가 등록 §1 과 다르거나, 수신 검증이 실패하거나, 배정 장치 불일치·할당 실패로 실행 자체가 오염된 경우에만 그 팔을 TECH_ERROR 로 보고 1저자에게 올린다(사전 점검 문구·여유폭 결함이 지적됐더라도, 실제 실행이 등록 인자 그대로 AM_3WAY_PASS 와 수신 검증을 통과했으면 사후 폐기하지 않는다).`

---

### 2-2. P2 (알려진 한계 · 권장 보강 항목 — 6건, 비차단)

#### `W1HPR-P2-01` (Q4) — `PREFLIGHT_VRAM` 의 `field_floor_gib = 13.285` 간접비 여유 0, `row0_is_assigned = False` 통과(`CE-8`), 및 `gpu_mem_gb = inf` 무검사(`CE-9`)
- **위치**: `scripts/suyoung_3d_wave1h.py` L130, L355–407; `preregistration_draft.md` §2-2 L103, §2-3 L114–116.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1h_prereg.py [S4] CE8_CE9_P2_01_vram`; Stage 1 `G1`/`G2`/`G3` 영수증 `gpu_mem_after_alloc`).
- **내용**:
  1. `field_floor_gib = 13.285 GiB` 는 필드 하한(`13.2846 GiB`) 그대로이며 Taichi 간접비(`12c` 실측 `+362 MiB / +4.2%` → `14c` 예상 `13.64–13.84 GiB`) 여유가 `0` 이다. 또한 Taichi `device_memory_GB` 가 10진 GB(`10⁹ B`) 기준이라면(`[미확인 — 컨테이너에 Taichi 부재]`) 필드만 `14.264 GB > 13.285` 이다. 유휴 1-GPU 잡(`free ≥ 20,480 MiB` → `cap = 18.0`) 에서는 양쪽 모두 `3.7–4.7` 여유가 있으나, `row0` 가 배정 장치가 아닐 때(`CE-8`: `row0_free = 15,200 MiB` → `cap = 13.4 GiB`, 배정 장치 `24,135 MiB`) `PREFLIGHT_VRAM` 이 `ok = True` 로 통과시켜 실제 할당 OOM 또는 타 잡과의 TOCTOU 경쟁을 허용한다.
  2. `gpu_mem_gb = float("inf")` (`CE-9`) 가 거부되지 않고 `cap = 20.4 GiB, ok = True` 를 반환한다(CLI 기본값 `18.0` 을 쓰면 미발동; `nan` 은 `max(2.0, nan) = 2.0` 으로 안전 거부).
  3. **1장 잡 `row0` 거동(Q4)**: Slurm cgroup 격리가 켜져 있으면 `nvidia-smi` 가 배정 1장만 인덱스 `0` 으로 보여 `row0_is_assigned = True` (단 블록이 물리 `SLURM_JOB_GPUS` 를 넘기면 틀린 거부 `NOT_RUN`, `CUDA_VISIBLE_DEVICES` 를 넘겨야 일치). 격리가 없으면 `s3d.query_gpu_mem_mb()` 가 실제 물리 GPU 0 을 읽으므로(Stage 1 `G1`/`G2`/`G3` 모두 동일한 `used_mb = 8936, free_mb = 15200` 기록 `[원자료 대조]`), `row0` 사용량이 높을 때의 거부는 잠긴 생산자 기준 정확한 안전 거부이며, 반대로 `row0` 가 `15,200–16,200 MiB` 사이로 비어 있을 때가 `CE-8` 의 틀린 통과 구간이다.
- **권고**: 차기 수정 시 `field_floor_gib` 를 간접비·10진 GB 보수 하한(`≥ 14.3` 또는 `row0_is_assigned == False` 시 경고/보수 상한)으로 올리고, `0 < gpu_mem_gb <= 18.0` 유한 검사를 추가.

#### `W1HPR-P2-02` (Q2) — `check_reuse_binding_w1h` 의 `c1r_roll.status` 문자열 일치 강제(`CE-4`) 및 4dp/5dp/6dp 반올림 경계 민감도
- **위치**: `scripts/suyoung_3d_wave1h.py` L605–649; `scripts/suyoung_3d_am_benchmark.py` L916–1040.
- **근거**: `[직접 재현 · 원자료 대조]` (`verify_w1h_prereg.py [S2]`, `[S4] CE4_P2_02_c1r_exact_vs_within_tol`).
- **내용**:
  1. **`CE-4`**: 봉인 `G1` · `G3` 의 `c1r_roll.status` 는 `"WITHIN_TOL_FULL_F64"` (`rel_tau2_raw = 2.394e-14` / `4.495e-14`, `abs_phi_raw = 0.0`) 이다. 재계산이 더 정밀한 `rel_tau2_raw = 0.0` (`"EXACT_FULL_F64"`) 을 내면 `check_reuse_binding_w1h` L647 이 `c1r_status_differs` 로 `TECH_ERROR` 를 낸다. 반대로 `rel_tau2_raw = 9.9e-7` (`4×10⁷` 배 증가) 은 `"WITHIN_TOL_FULL_F64"` 라 통과한다(`CE-3`).
  2. **환경·스레드 민감도 (Q2)**: `_solve_tau2_fv_numpy` 는 순수 NumPy 원소 연산(`np.sum`, `np.roll`, `np.where` — BLAS `matmul`/`dot` 미사용)이라 같은 Python/NumPy/CPU 바이너리에서는 `OMP/OPENBLAS/MKL_NUM_THREADS = 1` vs `4` 가 **비트 일치**함을 합성 `32³` 침대(161회 반복)에서 직접 확인했다 `[직접 재현]`. 그러나 **NumPy 판·CPU SIMD 폭(AVX2 vs AVX-512)** 이 달라지면 `np.sum` 쌍합 순서가 1 ULP 바뀌어 1,148–1,265회 CG 반복 후 반올림 경계 오프셋이 1단위 튈 수 있다. 실제 봉인 `G1` 의 오프셋 10 은 `phi_5dp / sig_6dp` 가 4dp 반올림 경계에서 **`0.0028` ULP** 거리이며(`G1` 4개·`G3` 3개 오프셋이 `< 0.08` ULP 이내), 게다가 `_BINDING_OFFSET_KEYS` 는 4dp `tau2` 뿐 아니라 **5dp `phi` · 6dp `sigma_rel`** 까지 완전 일치를 요구한다. (등록 §1-1 이 불일치 시 임의 허용폭 없이 1저자에게 올린다고 명시했으므로 사후 완화 위험은 없고 운영상 `TECH_ERROR` 발생 가능성 = P2.)
- **권고**: `c1r_roll.status` 는 두쪽 모두 `{"EXACT_FULL_F64", "WITHIN_TOL_FULL_F64"}` 이고 `rel_tau2_raw <= tol`, `abs_phi_raw <= tol` 인지 검사하도록 완화(양쪽 동일 정상 범주 허용)하고, `r101`/`r202` 는 Stage 1 과 동일 venv·노드 계통에서 실행.

#### `W1HPR-P2-03` (Q6) — `_cli_eval` 예외 시 절대 경로 노출(`CE-10`), `RUN_TAU2_16` 중간 삭제 미포착(`CE-11`), `HYGIENE_CHECK` `.out`/UUID 미스캔(`CE-13`)
- **위치**: `scripts/suyoung_3d_wave1h.py` L508, L1040, L1140–1143.
- **근거**: `[직접 재현]` (`verify_w1h_prereg.py [S4] CE10_CE11_CE13_P2_03`).
- **내용**:
  1. `CE-10`: `_cli_eval` L1040 은 `f"unhandled_eval_exception:{type(exc).__name__}:{exc}"` 를 `eval_w1h.json` 에 그대로 기록해, 권한·경로 오류(`PermissionError` 등) 시 서버 절대 경로가 회수 JSON 에 남는다(동결 `w1g._npz_floor_check_kwargs_w1g` L1549/L1583 도 같은 패턴). `RUN_TAU2_16` L477 처럼 `type(exc).__name__` 만 기록해야 한다.
  2. `CE-11`: `run_tau2_geom16_from_npz_w1h` L508 은 `sha_after = w1g.sha256_file(p)` 를 `try/except OSError` 로 감싸지 않아, 실행 중 `.npz` 가 삭제되면 `TECH_ERROR` JSON 대신 `FileNotFoundError`(경로 포함) 로 비정상 종료한다.
  3. `CE-13`: `suyoung_3d_wave1h.py HYGIENE_CHECK` 가 동결 `w1g.scan_archive_and_tree_hygiene` 을 그대로 호출해 `.out` 파일 본문과 미가림 `GPU-`/`MIG-` UUID 를 검사하지 않는다(`HYGIENE_OK` 반환). 등록 §4-3 L222 는 회수 블록이 따로 검사한다고 적었으나 회수 블록이 리포 밖에 있어 `[미확인]` 이므로, `suyoung_3d_wave1h.py HYGIENE_CHECK` 자체에 `.out` 본문 + `_GPU_UUID_RE` 스캔을 내장하는 것이 안전하다.

#### `W1HPR-P2-04` (Q1 · Q5) — `validate_w1h_new_arm_receipt` 의 물리/설정 칸 생략(`CE-5`), `H1`/`H2` 동일 `state_npz_sha256` 미차단(`CE-6`), `r_gb = False` 통과(`CE-7`)
- **위치**: `scripts/suyoung_3d_wave1h.py` L691, L747–805, L962–970.
- **근거**: `[직접 재현]` (`verify_w1h_prereg.py [S4] CE5_CE6_CE7_P2_04`).
- **내용**:
  - `CE-5`: `damp_load_dev_zeta` / `damp_unload_zeta` 가 누락되면 검사를 건너뛰고, `mu_se_se`, `mu_am_am`, `d_am_um`, `d_se_um`, `e_se_gpa`, `nu_se`, `e_am_gpa`, `nu_am`, `arch == "cuda"`, `n_fields == 12`, `floor_plane_box ≈ k_exp / (20*cells)` 를 검사하지 않는다(동결 `w1g` 에서 이어진 패턴이나 새 함수 `validate_w1h_new_arm_receipt` 에서 쉽게 보강 가능).
  - `CE-6`: `evaluate_w1h_refine_12c_14c` 가 4팔 `state_npz_sha256` 의 상호 구별을 검사하지 않는다(시험 도우미 `_four_receipts` 자체도 `H1`·`H2` 에 `"a"*64` 를 중복 사용).
  - `CE-7`: `check_own_window_w1h` L691 이 `tb.get("r_gb") != 0.0` 을 써서 Python `False == 0.0` 으로 `r_gb = False` 가 통과한다(`isinstance(v, bool)` 거부 필요).

#### `W1HPR-P2-05` (Q2 · Q6) — 단독 `VERIFY_REUSE` CLI `--npz` 생략 시 무표지 `OK`(`CE-14`) 및 `RUN_TAU2_16` CLI `--expect-npz-sha256` 선택 인자
- **위치**: `scripts/suyoung_3d_wave1h.py` L1066, L1073, L1133–1137.
- **근거**: `[직접 재현]` (`verify_w1h_prereg.py [S4] CE14_P2_05_verify_reuse_no_npz`).
- **내용**: `EVAL_W1H` CLI 는 `--r101-npz`/`--r202-npz` 를 필수(`required=True`)로 강제하지만, 단독 `VERIFY_REUSE` CLI 는 `--npz` 를 생략해도 `rc = 0, status = "OK"` 를 내며 출력에 `"npz_checked": false` 를 남기지 않는다. `RUN_TAU2_16` CLI 도 `14c` 에 대해 `--expect-npz-sha256` 이 선택(`default=None`)이며 `expect_npz_sha256_checked` 불리언을 출처에 남기지 않는다.

#### `W1HPR-P2-06` (Q7 · §4-1) — 리포 밖 서버 제출/감시/회수 블록·Taichi CUDA 실행 `[미확인]` 및 시험 보강 여지
- **위치**: `preregistration_draft.md` §2-1 L95, §4-1 L201, §7 L272; `scripts/test_suyoung_3d_wave1h.py` L744–768.
- **근거**: `[원자료 대조 · 미확인]`.
- **내용**: 서버 제출·감시(`w1h_watch.sh` 가 물리 수치를 출력하지 않는지 포함)·회수 블록과 7줄 manifest 묶음은 리포 밖이라 검증 불가(`[미확인]`), Taichi CUDA `14c` 커널 실행도 GPU/Taichi 부재로 `[미확인]`(등록 §2-1 L95 가 정직 표지). 시험 `test_17` 은 `EVAL_W1H` CLI 실패 경로만 검증하고 CLI `GO`/`HOLD` 성공 경로 및 `P1-01`/`P1-02` 회귀를 아직 포함하지 않는다(§4-1 의 red-run 미재실행 정직 기록 확인).

---

### 2-3. P3 (세부 표현 · 정밀도 보완 — 4건, 비차단)

1. **`W1HPR-P3-01` (§1-1 L60 정밀도 표기)**: `(16 위치 × 7 칸 + 집계 11 칸 + C1R 상태 · 4 자리 저장값 그대로)` → 실제 코드는 `tau2_bulk_fv` 4자리, `phi_se_voxel` 5자리, `sigma_se_rel_fv` 6자리, `tau2_geom16`/`window_box` float64 전체를 비교한다 `[직접 재현]`. `"저장 정밀도(τ² 4자리 · φ 5자리 · σ_rel 6자리 · 집계 float64) 그대로"` 로 보완 권고.
2. **`W1HPR-P3-02` (§2-1 L83 · §2-2 L102 출처 정밀도)**: 잠긴 생산자 영수증 최상위 `dx_um` 은 5자리(`0.08333` / `0.07143`), `voxel_load.dx_um` 은 6자리(`0.083333` / `0.071429`)로 저장된다. §2-2 L102 멱법칙 지수 `3.84` · `3.69` 는 `wall_s` (`3.833` · `3.682`)가 아니라 `run_s` (`3.842` · `3.691`) 기준임을 병기하면 산술이 완전히 닫힌다 `[직접 재현]`.
3. **`W1HPR-P3-03` (§8 L279 vs 진행 기록 묶음 sha256)**: §8 L279 는 `"묶음 sha256 = 진행 기록"` 으로 적었으나, 리뷰 핀 `4d88d1f3b` 의 `docs/session_20260923_progress.md` 에는 `"해시 = 이 줄 다음"` 만 있고 실제 해시가 아직 없다 `[원자료 대조]`. 결과 열람 전 다음 기록 커밋에 실제 발사 묶음 sha256 을 확정 기록할 것.
4. **`W1HPR-P3-04` (§3-1 L143 표시값 표기)**: `"표시값 = 50 자리 십진"` → `w1g._tau2_pair_rel_w1g` 는 내부 계산만 50자리 `Decimal` 로 하고 반환·저장은 `float64` (`float(rel_d)`) 다 `[원자료 대조]`. `"내부 50자리 십진 계산 후 float64 표시"` 로 보완 권고.

---

## 3. 질문 `Q1–Q8` 항목별 답변

- **`Q1` (`PRINT_ARM_ARGS` 14c vs 12c 짝 비교 가능성)** `[직접 재현 · 원자료 대조]`: **통과 (P1 0 · P2-04)**. `H1↔G1`, `H2↔G3` 모두 `w1g.build_arm_cli_args` 와 정확히 `--cells`, `--label`, `--name`, `--out`, `--save-state` 5칸만 다르며, 실제 Stage 1 `G1`/`G3` 영수증 23개 공통 물리·서보·BC 칸과 100% 일치한다. 상대 경로 강제 및 재사용 팔 발사 거부도 정상이다.
- **`Q2` (`VERIFY_REUSE` + 결속 재계산 입력 신원 · 환경 민감도)** `[직접 재현 · 원자료 대조]`: **HOLD (`P1-02` · `P2-02` · `P2-05` · `P3-01`)**. `WAVE1H_REUSE_12C` 핀 대조(`VERIFY_REUSE`) 자체는 Stage 1 원자료와 100% 일치하고 변조 영수증/`t16`/`.npz` 를 모두 거부한다. 그러나 `check_reuse_binding_w1h` 가 `recomputed_t16` 의 `rc`, `sha256_after`, `bytes`, `tools` 지문을 검증하지 않아 구판·중간변조 산출물이 `OK` 로 통과한다(`CE-3` **`P1-02`**). 또한 `c1r_roll.status` 문자열 일치 강제가 `EXACT_FULL_F64` ↔ `WITHIN_TOL_FULL_F64` 오거부를 낸다(`CE-4` `P2-02`). 스레드 민감도는 동일 NumPy/CPU 에서 `1 vs 4` 비트 일치했으나, 다른 NumPy/SIMD 판에서는 `G1` 오프셋 10 (`0.0028` ULP) 등 반올림 경계 오프셋과 6dp `sigma_rel` 엄격 비교 때문에 정직한 실행이 `TECH_ERROR` 로 멈출 수 있다(그때 1저자에게 올리는 등록 규약은 정직).
- **`Q3` (제 창 · 제 격자 규칙 강제 · 이산 경계 한정)** `[직접 재현]`: **HOLD (`P1-01` · `P2-04`)**. `intersect` 꼴 창 절단(`-0.005` box) 차단과 이산 경계 산술(`12c` `-0.54%/-0.66%`, `14c` `[-1.07%,-0.33%]`)·한정 문장은 정확하다. 그러나 **`validate_w1h_new_arm_receipt` 와 `check_own_window_w1h` 가 `receipt["grid"]` 및 `vox_nx/vox_ny` 를 등록 `14c` (`280×280`) 와 대조하지 않아, `12c` (`240×240`) 격자로 낸 `14c` 팔 + 실제 `nx=240` `.npz` 가 `GO / GO` 로 통과한다(`CE-1` `P1-01`)**.
- **`Q4` (VRAM 사전 점검 식 일치 및 1장 잡 `row0` 거동)** `[직접 재현 · 원자료 대조]`: **조건부 통과 (P1 0 · `P2-01`)**. `20,480 MiB → 18.0 GiB`, `10,576 MiB → 9.3 GiB` 는 잠긴 생산자 식 `max(2.0, min(gpu_mem_gb, round(min(0.85*tot, 0.90*free)/1024, 1)))` 과 정확히 일치한다. 다만 `field_floor_gib = 13.285` 는 간접비 여유가 `0` 이어서, cgroup 격리가 없고 물리 GPU 0 이 `15,200–16,200 MiB` 비어 있는 경우 `PREFLIGHT_VRAM` 이 `ok = True` (`cap = 13.4 GiB`, `CE-8`) 로 틀린 통과를 낼 수 있다. cgroup 격리 시 `--device-id` 에 `SLURM_JOB_GPUS`(물리 번호) 대신 `CUDA_VISIBLE_DEVICES` 를 넣어야 틀린 거부를 피한다.
- **`Q5` (`EVAL_W1H` 동결 관문 위임 · 우선순위 · 누출 여부)** `[직접 재현]`: **HOLD (`P1-01` · `P1-02` · `P2-04`)**. 동결 Wave 1G 관문 함수 호출, 두 시드 엄격 AND(평균 상쇄 금지), 6종 엄격 `<` 경계 `HOLD`, 비관통 `HOLD`, FV 미수렴/원점 4dp 차/위조 C1R `TECH_ERROR`, `TECH_ERROR > SCIENTIFIC_HOLD > GO` 우선순위는 모두 정확하다. 그러나 **`CE-1` (`P1-01`, 틀린 격자)** 과 **`CE-2`/`CE-3` (`P1-02`, 변조/구판 `w1h_provenance` · `rc=2` · `arm` 불일치)** 가 `GO / GO` 로 누출된다.
- **`Q6` (`RUN_TAU2_16` 입력 지문 · 중간 변경 · 출력 위생)** `[직접 재현]`: **HOLD (`P1-02` · `P2-03` · `P2-05`)**. `RUN_TAU2_16` 은 배열 읽기 전 지연 메타 로드 → 격자/기하 검증 → RAM 관문 → `sha_before` 대조 순서를 지키며, 계산 중 파일 변조 시 `rc = 2, TECH_ERROR` (`CE-12`), 정상 출력에 절대 경로 미포함을 확인했다. 그러나 `RUN_TAU2_16` 이 `verify_pins_w1h()` 를 호출하지 않고 `EVAL_W1H` 가 `sha256_after`/`tools` 를 검증하지 않는 점(`P1-02`), `_cli_eval` 예외 시 절대 경로 노출(`CE-10`), 중간 삭제 미포착(`CE-11`), `HYGIENE_CHECK` `.out`/UUID 미스캔(`CE-13`) 을 보완해야 한다.
- **`Q7` (§2-1 직접 산출 · `W1H_HEAVY=1` · §2-2 `[추정]` · §5 사다리)** `[직접 재현 · 원자료 대조]`: **통과 (P1 0 · `P2-06` · `P3-02`)**. `W1H_HEAVY=1` **21/21 통과 (`41.35s`)**, `12c s101/s202` · `14c s101/s202` · `16c s101` 잠긴 생산자 직접 호출에서 격자 `[280,280,269]`, 점 `69,020,179`, `k_floor = 7`, `z_floor_box = 0.024999999999999998`, `dt = 9.476899e-5`, `hold = 1155`, `unload = 184849`, `vram_est = 14,264,204,216 B = 13.2846 GiB`, `h_bed_init_um` (`18.01408` / `18.007195`), `16c 19.7749 GiB > 18 GiB` 가 전부 정확히 재현됐다. §2-2 `[추정]` 표지·수식·CPU RAM 하한(`20.3991 GiB → 56 GiB`) 및 §5 사다리 20/20 칸도 완전 일치한다.
- **`Q8` (§8 '발사 뒤 · 결과 전' 절차 빈틈)** `[원자료 대조 · 추론]`: **HOLD (`P1-03` · `P1-02` · `P3-03`)**. §8 항목 1 의 `"post/eval_w1h.json 을 열기 전에만"` 은 `out_w1h/*.json` (기계 관문 전량 + 원점 `tau2`) 과 `post/t16_w1h_*.json` (`tau2_geom16`) 의 ~8–9 h 선행 열람을 막지 못하며, 항목 2 는 사전 점검 결함 시 정상 완주 GPU 팔의 무효화 조건이 모호하고, 항목 3 의 `"마지막 판 도구 하나로만 평가"` 는 `EVAL_W1H` 코드에 강제 장치가 없다(`P1-02`).

---

## 4. 닫힌 항목 · 닫지 않은 항목 · 실행 명령 · 미열람 준수

- **닫힌 항목**: `Q1` `14c` 생산자 인자 5칸 차·Stage 1 23칸 일치 · `Q7` `W1H_HEAVY=1` 21/21·`12c/14c/16c` 직접 산출·§2-2/§3-2/§5 전수 재현 · `12c` 재사용 7종 핀 대조 · `Q5` 동결 관문 6종 엄격 `<` 경계 및 비관통/FV/원점/C1R/창절단/중간변조 차단 확인 · 대상 3파일 LF 및 위생 0위반.
- **닫지 않은 항목 (결과 전 수정 필요 / 범위 밖 / 미확인)**:
  - **결과 전 필수 수정 (`P1`)**: `W1HPR-P1-01` (등록 `14c` 격자 `280×280` 강제) · `W1HPR-P1-02` (`verify_pins_w1h()` 및 `w1h_provenance` `sha256_after`/`bytes`/`tools`/`rc`/`arm` 강제) · `W1HPR-P1-03` (§8 결과 열람 경계를 모든 `14c` 출력 파일 전으로 확대·항목 1/2 보강).
  - **권장 보강 (`P2 6건` · `P3 4건`)** 및 리포 밖 서버 제출/감시/회수 블록 · Taichi CUDA `14c` 커널 실행 (`[미확인]`).
  - Wave 1G Stage 1 (`SCIENTIFIC_HOLD`) · Wave 1F 판정 · 문턱/정의 · `16c` · 원장 닫힘 (이번 범위 밖).
- **열지 않은 자료 (엄수)**: 이번 회차 타 리뷰어(Codex) 판정문, `Rint σ` (`verdict_results.json`), `W_ad` 23런 ③ 판정, 트랙 B 12-07 54런 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`. 서버 접속 0건 · 잡 발사/취소 0건 · 잠긴 생산자/동결 도구/봉인 자료 변경 0건 · GitHub push 0건.
- **실행한 명령**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` 및 `git checkout -b agy/review-w1h-prereg-1215 4d88d1f3bfe750a28e221ec531670638c8d70dd5`
  2. `python3 scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `plan_sha256` `71f55554bace9d5d…`)
  3. `python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 21 tests in 4.049s — OK (skipped=1)`)
  4. `W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 21 tests in 41.347s — OK`)
  5. `python3 scripts/test_suyoung_3d_wave1g.py` (`Ran 20 tests in 2.770s — OK`)
  6. `python3 docs/reviews/agy_w1h_prereg_evidence_20261215/verify_w1h_prereg.py` (2회 연속 실행 `RUN1 == RUN2`, `2,647 B`, sha256 4b18dd9cee5c6ca9f65d8659f139b9fe005a2e0c68448f072eb74f651a6dea56 · `VERIFY_W1H_PREREG_ALL_OK`) 및 `12c/14c/16c` 잠긴 생산자 직접 산출 독립 실행.
