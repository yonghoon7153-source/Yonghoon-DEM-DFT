[AGY 독립 리뷰] W1H-FIX-RECHECK-1215 — GO (도구 v0.2 · 등록 §8-A 승인 · 새 P1 = 0건 · 기존 agy P1 3/3 닫힘 · 새 P2 = 4건 · 새 P3 = 1건 비차단)
요청: docs/reviews/rebuttal_w1h_fix_recheck_request_20261215.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ ab735a2394df58dc0169d24860b2b9183f6e50c6 · 직전 핀 4d88d1f3b · Codex·agy 두 창 좁은 재확인 중 agy 반박 창 단독 작성)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).

---

## 0. 결론 및 적용 범위

- **결론**: **`GO`** (도구 v0.2 `scripts/suyoung_3d_wave1h.py` · 시험 `scripts/test_suyoung_3d_wave1h.py` · 등록 §8-A `preregistration_draft.md` 승인 — **새 P1 = 0건**, 직전 회차 agy **자기 P1 3/3 모두 닫힘**, 새 P2 = 4건 · 새 P3 = 1건은 모두 보고 숫자·판정을 바꾸지 않는 비차단 알려진 한계).
- **승인 범위**:
  - 1저자 비준 뒤, v0.2 단일 7줄 manifest 와 격리 절차(구판 v0.1 CPU 잡 412125–412129 취소·`post/old_v01/` 격리, 신판 산출 `post_v02/`)에 따라 Wave 1H CPU 후처리(`r101`, `r202`, `t16 h1`, `t16 h2`) 및 평가(`EVAL_W1H`) 단계를 진행할 수 있다.
  - 잠긴 생산자 3파일 · 동결 Wave 1G 도구 · Wave 1F/1G 봉인 자료 0바이트 무변경 및 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위(`TECH_ERROR > SCIENTIFIC_HOLD > GO`) 무변경을 직접 확인했다 `[직접 재현 · 원자료 대조]`.
- **범위 밖 · 미확인 (이번 판정으로 닫지 않음)**:
  - 타 창(Codex) 지적 항목의 처분 · 리포 밖 서버 제출/감시/회수 블록 v0.2 실행 · 실제 GPU 2팔(`H1`, `H2`) CUDA 커널 실행 및 실제 `.npz` 상태 파일 검증은 **`[범위 밖 · 미확인]`** 으로 유지한다.
  - 독립 재현 환경: Python 3.14.10 · NumPy 2.5.4 (요청자 컨테이너 Python 3.11.18 / 3.10.20 과 다른 판에서 전수 재현).

---

## 1. 직전 회차(`W1H-PREREG-1215`) agy 자기 지적 닫힘 판정표

> 결정적 재현 스크립트: `docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (2회 연속 실행 바이트 동일 `2,731 B`, sha256 6fd9fc3fdc1b01c441bb29b006ab568748cdf4da62bd280eb7cc64f91eddaf95 · `VERIFY_W1H_FIX_RECHECK_ALL_OK`).

| 직전 ID (원장 ID) | 요약 | 판정 | v0.2 / §8-A 독립 재현 결과 | 근거 |
|---|---|---|---|---|
| `W1HPR-P1-01` (`W1HPA-P101`) | `14c` 등록 격자(`280×280`) 미검증 (`CE-1`) | **닫힘** | `WAVE1H_REGISTERED_GRID_XY`, `check_registered_grid_w1h`, `check_npz_identity_w1h`, `check_layers_w1h` 추가. `CE-1` (`240×240` 수신+`voxel_load`+`t16`+실제 `240×240` `.npz` 를 `H1` 에 투입) 재현 시 **`TECH_ERROR / TECH_ERROR`** (7건 사유: `npz_identity_mismatch:cells_per_d_se`, `registered_grid` 5종 등) 로 차단 | `[직접 재현]` |
| `W1HPR-P1-02` (`W1HPA-P102`) | `verify_pins_w1h()` 및 `w1h_provenance` (`sha256_after`/`bytes`/`tools`/`rc`/`arm`) 미검증 (`CE-2`, `CE-3`) | **닫힘** | `RUN_TAU2_16` · `evaluate_w1h_refine_12c_14c` 진입 시 `verify_pins_w1h()` 강제; `check_t16_provenance_w1h` 가 `14c t16` 과 `12c` 재계산 양쪽에서 `arm`·`rc==0`·전후 해시·바이트·도구 3종 강제; CLI `EVAL_W1H` `--manifest` 필수(`manifest_not_given` → `TECH_ERROR`). `CE-2` 9종 변조 + 핀 불일치 · `CE-3` 5종 변조 전원 차단. (파이썬 API 단독 `adopted_tools={}` 경계는 새 P2 `W1HFX-P2-01` 로 분리 기록) | `[직접 재현]` |
| `W1HPR-P1-03` (`W1HPA-P103`) | §8 열람 경계(`out_w1h`/`t16` 누락) · GPU 무효 조건 모호 · 고정 목록 누락 | **닫힘** | `preregistration_draft.md` §8-A (`501ce691a`, 원문 삭제 0줄) 가 `A-1` 1항에서 열람 경계를 모든 `14c` 비교 수치(`out_w1h/*.json`, `post/t16_*`, `post/eval_w1h.json`, 표준출력·감시 화면) 전으로 확장, 2항에서 구판 v0.1 CPU 잡 `412125–412129` 를 `post/old_v01/` 로 격리, 5항에서 정상 `AM_3WAY_PASS` GPU 팔 비폐기 조건 명시, 머리 불변 목록에 팔 등록부·시드 쌍·제 창·실패 처분표 추가 | `[원자료 대조]` |
| `W1HPR-P2-01` (`W1HPA-P201`) | `PREFLIGHT_VRAM` `13.285` 간접비 0 · `CE-8`/`CE-9` | **남김 (수용)** | 코드 무변경 재현(`CE-8 ok=True cap=13.4`, `CE-9 ok=True cap=20.4`). 두 GPU 잡이 이미 Stage 1 환경에서 통과·진행 중이며 §8-A `A-3` 이 문구와 한계(`간접비 여유 0`)를 정직하게 한정 — 요청서 §2 처분 수용 | `[직접 재현 · 원자료 대조]` |
| `W1HPR-P2-02` (`W1HPA-P202`) | `C1R` 문자열 일치 강제(`CE-4`) | **닫힘** | `check_reuse_binding_w1h` 가 양쪽 `c1r_roll` 을 동결 `w1g._validate_c1r_roll_record` 로 검증 후 `_c1r_class` 비교: 봉인 `WITHIN_TOL` ↔ 재계산 `EXACT`(`rel=0, abs_phi=0`) **`OK`**, 비정상 `EXACT`(`rel=1e-12`) 및 `NON_PERCOLATING` 부류 불일치 **`TECH_ERROR`** | `[직접 재현]` |
| `W1HPR-P2-03` (`W1HPA-P203`) | `_cli_eval` 경로 누출(`CE-10`) · 중간 삭제(`CE-11`) · `.out`/UUID 위생(`CE-13`) | **부분 닫힘** | 핵심 3건 모두 닫힘(`_cli_eval`/`PRINT_ARM_ARGS`/`_npz_floor_kwargs_w1h` 사유 코드만 출력, 중간 삭제 `rc=2 TECH_ERROR input_npz_missing_after_run`, `scan_hygiene_w1h` `.out`/`.err` 금지어 + 전 텍스트 미가림 GPU UUID 검출). 잔여 경계 2건(`.out` CR/BOM 미검사, 손상 `.tgz` `ReadError`)은 새 P2 `W1HFX-P2-04` 기록 | `[직접 재현]` |
| `W1HPR-P2-04` (`W1HPA-P204`) | 물리 상수 누락(`CE-5`) · 중복 `state_npz_sha256`(`CE-6`) · `r_gb=False`(`CE-7`) | **부분 닫힘** | 14종 등록 상수(감쇠 필수·마찰 셋·`arch=="cuda"` 등) + 43종 짝 공통 칸, 4팔 상태 해시 상이 강제, `r_gb=False` 및 실수 `vox_nx` 차단 모두 닫힘. `CE-5` 세부 항목 1건(`floor_plane_box == k_exp/nx`) 미검사는 새 P2 `W1HFX-P2-03` 기록 | `[직접 재현]` |
| `W1HPR-P2-05` (`W1HPA-P205`) | `VERIFY_REUSE` `--npz` 생략 무표지 `OK`(`CE-14`) · `14c` 기대 해시 선택 | **닫힘** | `VERIFY_REUSE` `--npz` 생략 시 `PARTIAL_OK_NPZ_NOT_CHECKED` + `npz_checked=False`; `EVAL_W1H` `check_scope`(`FULL`/`PARTIAL_NPZ_NOT_CHECKED`) 출력; `RUN_TAU2_16` `14c` `--expect-npz-sha256` 필수(`expected_npz_sha256_required_for_14c`) | `[직접 재현]` |
| `W1HPR-P2-06` (`W1HPA-P206`) | 리포 밖 서버 블록 · CUDA `14c` 커널 `[미확인]` | **남김 (수용)** | 리포 밖 자산 및 GPU/Taichi 실행은 이번 범위 밖 `[미확인]` 유지(요청서 §0·§2). 도구 시험은 21→41건 확장 + 본 리뷰에서 CLI `EVAL_W1H` `FULL GO` 경로 직접 검증 | `[원자료 대조 · 미확인]` |
| `W1HPR-P3-01..04` | 정밀도·`dx_um`/`run_s`·발사 묶음 sha256·float64 표기 | **닫힘 (4/4)** | §8-A `A-4` 에 4건 전부 반영 및 §8 L295 에 실제 발사 묶음 sha256 d17699203ca14128232183342a977b2946ebc960dc6b86290a50706772c8dfc2 기록 확인 | `[원자료 대조]` |

---

## 2. 회귀 점검 · 잠긴 생산자 정상 입력 호환성 검증

| 점검 항목 | 독립 재현 결과 | 판정 | 근거 |
|---|---|---|---|
| 지문 6종 (`sha256`) | `suyoung_3d_wave1h.py` 6da7bd138141117c…, `test_suyoung_3d_wave1h.py` 8d6c7839cf99ba73…, 동결 `suyoung_3d_wave1g.py` 2ed364ecbaee3732…, 잠긴 생산자 3파일 76d0cf3a… / 3556aa8f… / e2278250… 전원 일치 | 일치 | `[직접 재현]` |
| 변경 범위 (`git diff --stat 4d88d1f3b HEAD -- scripts docs/data`) | `docs/data/` **0파일 변경**; Wave 1H 관련 코드 변경은 `scripts/suyoung_3d_wave1h.py` 와 `scripts/test_suyoung_3d_wave1h.py` 뿐(타 작업 코팅 C-0 파일 3종은 무관, 잠긴 생산자 3 · 동결 1G 무변경) | 일치 | `[직접 재현]` |
| 공식 점검 · 시험 | `--check-w1h` `CHECK_W1H_OK` (`tool_version=v0.2`, `plan_sha256` f3d6912131e5ab4f…); `test_suyoung_3d_wave1h.py` 40/40+1 skip; **`W1H_HEAVY=1` 41/41 통과 (`46.49s`)**; 동결 `test_suyoung_3d_wave1g.py` **20/20 통과** | 일치 | `[직접 재현]` |
| 잠긴 생산자 `14c` 정상 입력 오거부 점검 | ① 43개 `WAVE1H_PAIR_COMMON_KEYS` 가 실제 Stage 1 `G0↔G1`, `G2↔G3` 에서 0오류, 잠긴 생산자 `14c` 시계(`v_wall`, `dt_clock_ref`)와 `bc_fix_meta` 7칸이 `G1` 과 비트 일치 ② `bm.save_benchmark_state_npz` 가 `read_npz_identity_w1h` + `check_npz_identity_w1h` 의 7종 메타(`arm_name`, `pack_sha256`, `am_model`, `seed`, `cells_per_d_se`, `mu_am_se`, `platen_mach`)를 모두 정확 형(`U`/`i`/`f`)으로 기록 (`errs=[]`) ③ 실제 `G1`/`G3` 가 v0.2 신규 5종 검사(격자·층·행 저장정밀도·상수·필수칸) 0오류 통과 ④ CLI `EVAL_W1H` 7줄 manifest + 4팔 `.npz` 포함 **`FULL GO` (`rc=0`)** 정상 통과 | **오거부 0건** | `[직접 재현 · 원자료 대조]` |
| 동결 Wave 1G 관문 불변성 | 엄격 `<` 경계(`d_phi=0.01`, `d_f_am=0.05` → `SCIENTIFIC_HOLD`), 1/16 비관통(`GO / SCIENTIFIC_HOLD`), `phi=0, tau=0` (`TECH_ERROR`), 우선순위 `TECH_ERROR > SCIENTIFIC_HOLD > GO`, 중복 키·`--manifest` 누락(`rc=2 TECH_ERROR`) 전부 정상 | 불변 | `[직접 재현]` |
| §8-A 무삭제 개정 · 파일 위생 | `preregistration_draft.md` `4d88d1f3b..ab735a239` 삭제 줄 **0줄**; 대상 3파일 모두 LF(`CR=0`), `BOM=False`, `_FORBIDDEN_HYGIENE_RE` 0건, `_RAW_GPU_UUID_RE` 0건 | 일치 | `[직접 재현]` |

---

## 3. 요청서 §2 남긴 항목(알려진 한계) 처분 검토

1. **`W1HPA-P201` (`PREFLIGHT_VRAM` 코드 무변경 + §8-A `A-3` 문구 한정)**: **수용**. 두 GPU 잡(`412123`, `412124`)이 이미 Stage 1 환경에서 점검을 통과해 진행 중이며, `A-3` 이 `row0_is_assigned` 비일괄 거부 규칙과 `13.285 GiB` 간접비 여유 0을 명시했다.
2. **`W1HPA-P206` (리포 밖 서버 블록 v0.2 · CUDA `14c` 커널 `[미확인]`)**: **수용** (범위 밖). 단, §8-A L299 에 명시된 대로 처분 계획 Q1–Q5 1저자 비준을 거친 뒤 서버 블록 v0.2 를 투입해야 한다.
3. **`SELF-240` (`EVAL_W1H` `TECH_ERROR` 시 비교 수치 잔류) — 조건부 수용 + 확장 관찰(`W1HFX-P2-02`)**:
   - **관찰**: 보고 판정(`TECH_ERROR`, `both_go=False`, `rc=2`)을 바꾸지 않으므로 **P1(HOLD) 은 아니다**. 다만 본 리뷰에서 **`RUN_TAU2_16` 의 사후 기술 오류(`tech_after`: 계산 중 `.npz` 변조·삭제·도구 파일 변경, L976–980)에서도 `tau2_geom16` 과 `offsets` 16행이 `.refused.json` 및 표준출력에 그대로 남는 동류 현상**을 추가로 확인했다 `[직접 재현]`.
   - **운용 권고**: v0.2 블록 README 의 상태 확인 한 줄 명령(판정·사유 코드만 출력)을 `eval_w1h.json` 뿐 아니라 `*.refused.json` 에도 적용하고, Slurm `.out` 본문을 직접 열람하지 않도록 유지할 것(§8-A `A-1` 1항과 정합). 다음 도구 판에서 `TECH_ERROR` 시 두 경로 모두 비교/수송 수치를 `None`/`[]` 로 비우는 것을 권고한다.
4. **음수 `KE/W_ext` = `SCIENTIFIC_HOLD`**: **수용** (`[직접 재현]`: `ke_am_over_wext_target = -0.001` → `SCIENTIFIC_HOLD`, 동결 `w1g._check_arm_mechanical` 거동 유지). `GO` 누출이 없고 등록 §3-1 표와 모순되지 않는다.

---

## 4. 새 지적 목록 (새 P1 = 0건 · 새 P2 = 4건 · 새 P3 = 1건 — 모두 비차단)

### 4-1. 새 P1: **0건**

### 4-2. 새 P2 (알려진 한계 · 차기 도구 판 보강 권고 — 4건, 비차단)

#### `W1HFX-P2-01` — 파이썬 API 직접 호출 시 빈 `adopted_tools={}` 전달이 `check_t16_provenance_w1h` 도구 대조를 `None == None` 으로 통과
- **위치**: `scripts/suyoung_3d_wave1h.py` L1096–1103 (`check_t16_provenance_w1h`), L1134 (`check_reuse_binding_w1h`), L1715 (`evaluate_w1h_refine_12c_14c`).
- **근거**: `[직접 재현]` (`verify_w1h_fix_recheck.py [S3] W1HFX-P2-01`).
- **반례 · 기대값 vs 실제값**:
  - `h1`/`h2` 의 `w1h_provenance["tools"] = {}` 와 `adopted_tools = {}` 로 `evaluate_w1h_refine_12c_14c` 를 호출(또는 `recomp["w1h_provenance"]["tools"] = {}` 와 `adopted_tools = {}` 로 `check_reuse_binding_w1h` 호출).
  - **기대값**: 채택 도구 지문 3종 부재로 `TECH_ERROR`.
  - **실제값**: `tools.get(k) == adopted_tools.get(k)` (`None == None`) 가 참이 되어 **`EVAL = GO / GO, both_go = True`**, **`check_reuse_binding_w1h = OK`**.
- **비차단 사유**: CLI `EVAL_W1H` 는 항상 `verify_manifest_w1h` 로 5종 파일 해시를 대조하고 실패 시 `input_errors["manifest"]` 로 `TECH_ERROR` 를 강제하며, 기본값 `adopted_tools=None` 은 `live_tool_fingerprints_w1h()` 를 채우므로 서버 CLI 실행에서는 발동할 수 없다.
- **재현 명령**: `python3 docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (`[S3] W1HFX-P2-01`).
- **권고**: `check_t16_provenance_w1h` 에서 `adopted_tools` 의 3종(`wave1h_tool_sha256`, `wave1g_tool_sha256` hex64 및 `producer_sha256` 3파일 hex64) 유효성을 먼저 검증.

#### `W1HFX-P2-02` (`SELF-240` 확장) — `TECH_ERROR` 시 `EVAL_W1H` 비교 수치 및 `RUN_TAU2_16` `tech_after` `tau2_geom16`/`offsets` 가 JSON·표준출력에 잔류
- **위치**: `scripts/suyoung_3d_wave1h.py` L976–980, L1658–1680, L1832, L1934–1935.
- **근거**: `[직접 재현]` (`verify_w1h_fix_recheck.py [S3] W1HFX-P2-02`).
- **반례 · 기대값 vs 실제값**:
  - `--manifest` 누락으로 `EVAL_W1H` 가 `TECH_ERROR` 를 낼 때도 출력 JSON 과 표준출력에 `d_phi_deformed_j_load = 0.02`, `rel_tau2_geom16`, `tau2_geom16_14c`, `mech_reasons` 가 함께 출력된다. 또한 `RUN_TAU2_16` 실행 중 `.npz` 삭제/변조로 `tech_after` (`rc=2, status="TECH_ERROR"`) 가 발동할 때도 반환 dict(`.refused.json` 및 표준출력)에 `tau2_geom16 = 4.321` 과 `offsets` 가 그대로 남는다.
  - **기대값 (이상적)**: `TECH_ERROR` 출력에서 14c 비교·수송 수치 비움(`None` / `[]`).
  - **실제값**: `status = "TECH_ERROR"` 이나 수치 칸 유지.
- **비차단 사유**: 판정·보고 숫자를 바꾸지 않으며, §8-A `A-1` 열람 경계 및 요청서 §2 의 판정/사유 전용 조회 명령으로 운용 통제 가능.
- **재현 명령**: `python3 docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (`[S3] W1HFX-P2-02`).

#### `W1HFX-P2-03` (`W1HPR-P2-04` 잔여) — `validate_w1h_new_arm_receipt` 가 `floor_plane_box == k_exp / nx` (`7/280 = 0.025`) 를 대조하지 않음
- **위치**: `scripts/suyoung_3d_wave1h.py` L1522–1528.
- **근거**: `[직접 재현]` (`verify_w1h_fix_recheck.py [S3] W1HFX-P2-03`).
- **반례 · 기대값 vs 실제값**:
  - 합성 `H1` 에 `floor_plane_k = 7` 을 둔 채 `floor_plane_box = z_floor_box = 0.10` (`!= 7/280 = 0.025`) 으로 수신·`t16`·`.npz` 를 일괄 평행이동 투입 → **기대값**: `TECH_ERROR` / **실제값**: **`GO / GO, both_go = True`**.
- **비차단 사유**: 잠긴 생산자(`scripts/suyoung_3d_am_benchmark.py` L4087)는 `float(k_floor_pin) * dx != float(z_floor_box)` 일 때 커널 진입 전 `RuntimeError` 로 즉시 중단하므로 실제 생산자 출력에서는 발생하지 않으며, 직전 회차에서도 P2 항목이었다.
- **재현 명령**: `python3 docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (`[S3] W1HFX-P2-03`).

#### `W1HFX-P2-04` (`W1HPR-P2-03` 잔여) — `scan_hygiene_w1h` 의 `.out`/`.err` CR·BOM 미검사 및 손상 `.tgz` 예외 미포착
- **위치**: `scripts/suyoung_3d_wave1h.py` L1383–1406 (`scan_hygiene_w1h`).
- **근거**: `[직접 재현]` (`verify_w1h_fix_recheck.py [S3] W1HFX-P2-04`).
- **반례 · 기대값 vs 실제값**:
  - `\r\n`(CRLF) 또는 UTF-8 BOM 을 담은 `.out` 파일에 `scan_hygiene_w1h` 호출 → **기대값**: `HYGIENE_VIOLATION` / **실제값**: **`HYGIENE_OK`**.
  - 손상된 `.tgz` 에 `scan_hygiene_w1h(tgz_path=...)` 호출 → **기대값**: `HYGIENE_VIOLATION` 반환 / **실제값**: **`tarfile.ReadError` 미포착 예외**.
- **비차단 사유**: 금지어·경로·미가림 GPU UUID 검사는 `.out`/`.err` 와 정상 `.tgz` 모두 정상 작동하며, 판정·수치에 영향 없음.
- **재현 명령**: `python3 docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (`[S3] W1HFX-P2-04`).

### 4-3. 새 P3 (세부 방어 보강 — 1건, 비차단)

- **`W1HFX-P3-01`** (`scripts/suyoung_3d_wave1h.py` L1094, L1233, L1248, L1289): `check_registered_grid_w1h` 는 시뮬레이션 상자 높이 `grid[2]` (`269`) 를 `> 0` 만 검사해 합성 `grid = [280, 280, 1]` 이 통과하며, `load_target_nz_expected` · `voxel_load.tau_grid` · `input_npz.bytes_after` 는 키가 삭제되면 건너뛴다(`bytes_after` 는 `_is_int_value` 미검사) `[직접 재현]`. 실제 침대 층 수는 `voxel_load.vox_grid[2]`, `t16_window`, `.npz` 원정밀도로 독립 결속되므로 판정 영향 없음.

---

## 5. 닫힌 항목 · 닫지 않은 항목 · 실행 명령 · 미열람 준수

- **닫힌 항목**:
  - 직전 agy **자기 P1 3/3 모두 닫힘** (`W1HPR-P1-01`, `P1-02`, `P1-03`), P2 핵심 닫힘 (`P2-02`, `P2-05`, 및 `P2-03`/`P2-04` 핵심), P3 **4/4 모두 닫힘** (`P3-01..04`).
  - v0.2 회귀 0건 및 잠긴 생산자 `14c`/`12c` 정상 입력 오거부 0건(`W1H_HEAVY=1` 41/41, 동결 1G 20/20, 43 공통 칸, `save_benchmark_state_npz` 7종 메타, CLI `EVAL_W1H` `FULL GO` 포함).
  - 요청서 §2 남긴 항목(`W1HPA-P201`, `W1HPA-P206`, `SELF-240`, 음수 `KE`) 처분 타당성 확인.
- **닫지 않은 항목 (범위 밖 · 차기 보강)**:
  - 리포 밖 서버 블록 v0.2 실행 및 실제 `14c` GPU/CUDA 커널·`.npz` 산출물 검증 (`[미확인]`), 1저자 처분 계획 Q1–Q5 최종 비준, 타 창(Codex) 지적 항목 처분.
  - 차기 도구 판 권장 보강: 새 P2 4건 (`W1HFX-P2-01..04`) · 새 P3 1건 (`W1HFX-P3-01`).
- **열지 않은 자료 (엄수)**: 이번 회차 타 창(Codex) 판정문, `Rint σ` (`verdict_results.json`), `W_ad` 23런 ③ 판정, 트랙 B 12-07 54런 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`. 서버 접속 0건 · 잡 발사/취소 0건 · 잠긴 생산자/동결 1G/봉인 자료 변경 0건 · GitHub push 0건.
- **실행한 명령**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` 및 `git checkout -b agy/review-w1h-fix-recheck-1215 ab735a2394df58dc0169d24860b2b9183f6e50c6`
  2. `git diff --stat 4d88d1f3b HEAD -- scripts docs/data` 및 `git diff 4d88d1f3b ab735a239 -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`
  3. `sha256sum scripts/suyoung_3d_wave1h.py scripts/suyoung_3d_wave1g.py scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py scripts/test_suyoung_3d_wave1h.py`
  4. `python3 scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `v0.2`)
  5. `python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 41 tests in 9.215s — OK (skipped=1)`)
  6. `W1H_HEAVY=1 python3 scripts/test_suyoung_3d_wave1h.py` (`Ran 41 tests in 46.487s — OK`)
  7. `python3 scripts/test_suyoung_3d_wave1g.py` (`Ran 20 tests in 2.458s — OK`)
  8. `python3 docs/reviews/agy_w1h_fix_recheck_evidence_20261215/verify_w1h_fix_recheck.py` (2회 연속 실행 `RUN1 == RUN2`, `2,731 B`, sha256 6fd9fc3fdc1b01c441bb29b006ab568748cdf4da62bd280eb7cc64f91eddaf95 · `VERIFY_W1H_FIX_RECHECK_ALL_OK`)
