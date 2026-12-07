[AGY 독립 리뷰] W23B-1207 — 조건부 GO
요청: docs/reviews/agy_w2302b_amendment_request_20261207.md

- **리뷰어**: agy 반박 (Codex 아님 · 추론 강도 `xhigh`)
- **리뷰 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` @ `6c624b3ae006e41ad814366544285232a039c7b2` (바탕 v7 = `bca208ed6`)
- **팩 SHA-256 대조 (`직접 재현`)**:
  - v8 (`scripts/carbon_peel_followup_23run_pack.py`): `66af516f69344e55021743add689c9652d639aa54bcc4299b90cfce8794d7f72` (요청서 기대값과 일치)
  - v7 기본값 (`REFINALIZE_DEFAULT_SOURCE_PACK_SHA256`): `7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747` (일치)
- **대상 원장**: `W23D-01` (P1 · `claimed_fixed` @ `4a265216e`)
- **블라인딩 및 제약 준수**: 원격 서버 접속 0건 · 잡 발사/취소 0건 · LAMMPS 실행 0건 · 7C/6C 실데이터 판정 지표 계산/열람 0건 (`registration.md §5` 밖 미열람) · `verdict_results.json` 미열람.
- **로컬 `s6`/`s7` 원본 유무 (`미확인`)**: 본 리뷰 환경의 로컬 리포 사본 및 스크래치 폴더에서 커밋 `279d6a3eb` (`agy/carbon-peel-1130`) 와 `scripts/carbon_peel_stage6_bonus_run.py` · `scripts/carbon_peel_stage7_physics_run.py` 원본을 찾지 못해 `[미확인]`으로 남긴다. 본 리뷰의 단위시험 35건 및 독립 반례 검증은 모두 리포의 시험 전용 대역(`scripts/wad_followup_test_standins.py`, `[TEST-STANDIN]` 4줄 출력)으로 수행하였다.

---

## 0. 결론 및 범위

- **최종 판정**: **`조건부 GO`** (새 P1 **`0`건** · 새 P2 **`4`건** · 새 P3 **`3`건**).
- **판정 근거 (`직접 재현 · 원자료 대조`)**:
  - 요청서 §5 기준 *"HOLD = 보고 숫자나 주장이 바뀌는 새 P1 만 (P2 · P3 = 알려진 한계)"* 에 따라, 잡 395821의 변조 없는 보존 원자료에 `W23-02b` + `--mode refinalize-preserved`를 적용했을 때 보고 숫자나 7C/6C/8B1 평가 판정이 잘못 계산되는 **새 P1 결함은 발견되지 않았다**.
  - 교차 판(`v7 → v8`, `pack_version="wad_followup_23run_v7"`, 기본 `--source-pack-sha256 7c44fc9f...`) 재확정을 독립 재현한 결과, `rc=0` · `REFINALIZED_W23_02B` · `23/23` · `lammps_runs=0` · 원 폴더 바이트 100% 무변경 · 새 규칙 `run-all` 대조군과 `evaluation` 비트 일치 · null 6칸 전부 미사용을 확인하였다 (`직접 재현`).
  - `_execute_one_arm` 분할(`_materialize_arm_inputs` · `_parse_peel_markers_strict` · `_stage_peel_raw_files` · `_assemble_peel_receipt` · `_write_receipt_with_artifacts`)은 v7 `run-all` 동작을 바꾸지 않는 순수 추출임을 전체 diff(`bca208ed6..6c624b3ae`) 대조로 확인하였다 (`원자료 대조`).
  - 기존+신규 단위시험 35/35 OK(`test_06` 포함 1회 통과) 및 Stage 8 알려진 답 시험 T0–T9(10/10 PASS)를 직접 재현하였다 (`직접 재현`).
- **필수 GO 조건 (2건 — 서버 재확정 및 판정 열람 전 충족 필요)**:
  1. **원본 `s6`/`s7` 모듈 서버 게이트 (`미확인` 해소)**: 서버의 395821 원본 번들 사본에서 (a) `unittest` 35/35 OK 및 `grep -c TEST-STANDIN == 0` 확인, (b) 원 출력 폴더가 잡 395821 반환 아카이브 SHA-256(`c05d630d…`, 요청자 보고)과 연속임을 확인한 뒤 `--mode refinalize-preserved` 실행 (`REFINALIZED_W23_02B`, `23/23`, `rc=0`, `source_unchanged=True`, `lammps_runs=0`), (c) 8B1 `regeneration_crosscheck_copied_arms` 일치 여부와 팔별 `w23_02b_sensitivity.per_arm[*].categorical_same.peel_completion_mode` 및 `last_variant_early_stop_replay` 전수 확인 (`W23B-P2-04` 반영).
  2. **Q3 "값 열기 전" 주장 범위 한정**: `registration.md §5`에서 6C `STATE_BONDS_AFTER_FORM` 결합 수(`nb`)와 `S7C_plam30_B_s101_p95` 일부 행을 이미 열람하였으므로, 보고서·판정문에 영수증의 일괄 표지(`POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_VALUES_OPENED` / *"사후 규칙 바꿈 (값 열기 전 등록)"*)를 그대로 쓰지 말고 *"7C 브래킷 및 6C 강도비(`>2.0x`) 판정 지표 열람 전 등록; 6C `STATE_BONDS_AFTER_FORM` 결합 수(성형 파단 단조성과 직결) 및 `S7C_plam30_B_s101_p95` 일부 행은 진단 중 기열람(단 W23-02b는 `pull_trace` 중복만 대상으로 하며 6C 결합 수에 영향 없음)"* 으로 한정 표기할 것.
- **원장 `W23D-01` 처분**: 코드·규칙·재확정 경로의 로컬 대역 검증은 통과(`조건부 GO`); 최종 `closed` 전환은 위 조건 1(서버 원본 모듈 시험 35/35 `[TEST-STANDIN]=0` + 재확정 23/23) 완료 후 수행.

---

## 1. 새 지적 목록 (새 P1: 0 · P2: 4 · P3: 3)

모든 반례는 `docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py`로 단일 명령 재현 가능 (`직접 재현`).

### P1 (보고 숫자·판정 변경 — 0건)

- 없음.

### P2 (알려진 한계 · 가드/운용 보강 권고 — 4건)

#### `W23B-P2-01` — 교차 판(`v7 → v8`) 재확정 출력 폴더에 `v8 --mode analyze-only`를 돌리면 23/23 전 팔이 실패(`0/23`)하고, `--prior-archive` 8B1 비교 경로가 막힘
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:4773-4806, 5445-5448, 5522`)
- **원인**: `refinalize_preserved_mode`는 원 신원 보존을 위해 23개 팔 영수증에 `pack_version="wad_followup_23run_v7"`과 v7 코드 해시 기반 `spec_sha256`을 유지한다. 반면 `analyze_only_mode`는 현재 `PACK_VERSION` (`"wad_followup_23run_v8"`)과 v8 `collect_code_hashes()`로만 `spec_sha256`을 계산하며 `--expected-pack-version` / `--source-pack-sha256` 인자가 없다. 또한 `v7 --mode analyze-only`는 20개 박리 팔을 옛 규칙 `W23-02`로 거부한다. 결과적으로 재확정된 출력 폴더는 `v7`·`v8` 어느 쪽의 `--mode analyze-only`로도 오프라인 재검증할 수 없고, `analyze-only` 전용 기능인 `--prior-archive` 8B1 과거 속도 대조(`refinalize_preserved_mode`는 `prior_cases_by_id=None` 고정)도 붙일 수 없다. 기존 `test_d`는 원 폴더를 `v8` 신원으로 만들어 `v8 → v8`만 시험해 이를 놓쳤다.
- **반례**: Check 3 (`v7` 신원 원 폴더를 `v8` 기본 `--source-pack-sha256`으로 재확정 → `REFINALIZED_W23_02B 23/23 rc=0`, 직후 같은 출력 폴더에 `v8 --mode analyze-only` 실행).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 3)
- **기대값 vs 실제값**:
  - 기대값: 재확정 완료(23/23) 출력 폴더에 오프라인 검증(`--mode analyze-only`)이 가능하거나 원 신원 지정 인자가 존재.
  - 실제값: `rc=0`, `verified=0/23`, `unverified=23`, 23팔 전원 사유 `('pack_version_mismatch', 'spec_sha256_mismatch')`.
- **권고**: 후속 패치에서 `analyze-only`에 `--expected-pack-version` · `--source-pack-sha256` 옵션을 추가(또는 재확정 영수증 메타의 원 신원 검증 지원). 395821 재확정 자체의 숫자에는 영향 없음.

#### `W23B-P2-02` — `_preserved_incomplete/`에 대한 v7 원 요약의 해시 결속 부재(구조 한계) + 재확정 가드의 옛 규칙(`W23-02`) 실패 재현·격리 시각·비`_exception` 폴더 점검 누락
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:5167, 5346-5374, 5441-5473`)
- **원인**: v7 실행기는 `_preserved_incomplete/` 파일들의 SHA-256을 `wad_followup_summary.json`·`receipt.json`에 기록하지 않으므로, 보존 원자료를 잡 395821에 묶는 최종 근거는 리포 밖 반환 아카이브 SHA-256(`c05d630d…`, 요청자 보고)뿐이다. 여기에 더해 `refinalize_preserved_mode` 자체도 (a) `error_arms[cid]` 문자열에 `"self-recomp failed (conflicting_duplicate_step:"` 부분 문자열만 검사할 뿐, 보존된 `pull_trace`에 `dup_rule="W23-02"`를 재실행해 원 오류의 step/열/행과 실제로 일치하는지 확인하지 않고, (b) 보존 폴더 이름의 격리 UTC 시각(`q_utc`)이 `src_summary["timestamp_utc"]` 이전인지 검사하지 않으며, (c) `_PRESERVED_NAME_RE`가 `*_exception`만 일치해 같은 `cid`의 비-`_exception` 격리 폴더(`_self_verify_fail_*`, `_lmp_rc_*` 등) 공존을 무시한다.
- **반례**: Check 4 (`S7C_plam25_B_s202_p95`의 보존 폴더 시각을 `20991231T235959Z`로 바꾸고, 같은 `cid`의 `_self_verify_fail_other` 폴더를 추가하며, `pull_trace`/`peel_curve`/덤프를 경계 중복이 **0개**이고 `sigma_max = 0.91 MPa`인 다른 합성 런으로 치환).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 4)
- **기대값 vs 실제값**:
  - 기대값: `W23-02` 재현 불일치(원 오류 `conflicting_duplicate_step:20000:disp_band_um:line_104` 미재현) 또는 미래 격리 시각으로 거부.
  - 실제값: `rc=0`, `status=REFINALIZED_W23_02B`, `verified=23/23`, `source_quarantine_utc=20991231T235959Z`, `exact_dups=0`, `tol_dups=0`, 치환된 `sigma_max=0.91 MPa`가 `source_job_id="395821"`로 게시됨.
- **권고**: 서버 실행 전 잡 395821 반환 아카이브 해시 무결성을 반드시 확인하고, 후속 보강 시 (1) `dup_rule="W23-02"` 재실행 결과가 `src_summary["error_arms"][cid]`와 정확히 일치할 것, (2) `q_utc <= src_summary["timestamp_utc"]` 검사를 추가.

#### `W23B-P2-03` — 재확정 도중 원 폴더 변조(`REFINALIZE_ABORTED_SOURCE_CHANGED`, `rc=1`) 시에도 `dst/arms/` 23팔과 완전한 `evaluation`·`report.md`·`receipt.json`이 그대로 게시됨
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:5507-5654`)
- **원인**: 원 폴더의 전/후 트리 해시(`before != after`)가 다르면 `status = REFINALIZE_ABORTED_SOURCE_CHANGED`와 `rc = 1`을 반환하지만, 이미 `dst/arms/`로 옮겨진 23팔을 회수·격리하지 않고, `summary.json`에 `n_verified_arms=23`과 완전한 `evaluation`(7C 브래킷·6C 강도비·8B1), `report.md` 전체 표, `receipt.json`의 23팔 `verified_arm_spec_sha256`까지 그대로 기록한다. `run_all_mode`의 R4-01 실패-닫힘(stale 완료 판정 퇴역) 대비 하위 소비자가 `rc`를 놓치면 변조된 원자료의 평가 수치를 읽을 위험이 있다.
- **반례**: Check 5 (재확정 도중 원 폴더에 파일 1개 추가 시뮬레이션).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 5)
- **기대값 vs 실제값**:
  - 기대값: `tree_unchanged=False` 시 `dst/arms/` 퇴역 또는 `evaluation=None` / `n_verified_arms=0`으로 실패-닫힘 게시.
  - 실제값: `rc=1`, `status=REFINALIZE_ABORTED_SOURCE_CHANGED`, `tree_unchanged=False`이나 `arms_on_disk=23`, `summary_verified=23`, `receipt_spec_count=23`, 합성 7C 브래킷(`[25.0, 30.0]`)이 그대로 출력됨.
- **권고**: 운영 절차에서 `rc=0` 및 `source_unchanged=True` 필수 확인(이미 `registration.md §8`에 `cmp` 단계 포함). 후속 코드 보강 시 `not tree_unchanged` 분기에서 `evaluation=None` 및 `arms/` 격리 처리 권장.

#### `W23B-P2-04` — W23-02b `(b)` 허용폭 `1e-2 × 곡선 |최대|`가 절단 기준(`0.01 × σ_max`)과 정확히 같고 꼬리 `f_stop`을 초과하며, 민감도 보고서 머리글 `n_categorical_diffs`가 끝 줄의 조기정지 실패(`peel_completion_mode=None`)를 숨김
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:1104-1126, 1237, 5047-5151, 5249`)
- **원인**:
  1. 몰드 박리 곡선(`F_top` 최대 `~1520–2240 nN`)에서 `(b)` 허용폭 `1e-2 × 곡선 |최대| = 15.2–22.4 nN`은 절단 문턱(`|end_sigma| >= 0.01 * sigma_max`)과 정확히 같고, 조기정지 문턱 `f_stop_nN`(`5.0–10.0 nN`)의 `1.5–4.5`배이다. 따라서 첫 줄이 정상(`2.44 nN`, `truncated=False`, `EARLY_STOP_PREDICATE_MET`)이고 두 번째 줄이 `17.0 nN`인 꼬리 불일치(`|ΔF|/F_max = 9.575e-3 < 1e-2`)도 W23-02b를 통과한다. 또한 피크가 청크 경계에 있을 때 `0.99%` 차이는 선행 `s101`의 `>2.0x` 여유(`1.990141x`, `0.49%`)의 2배로 `strict_gt_2p0x_met`를 뒤집을 수 있다(첫 줄 유지이므로 첫 줄이 정본인 한 공식 수치에는 들어가지 않으나, 두 번째 줄이 정본이었거나 첫 줄이 오염된 경우의 탐지 한계).
  2. `compute_w2302b_peel_sensitivity`가 끝 줄로 `_peel_completion_mode`를 재실행해 `mode_l = None` (`peel_premature_stop_without_predicate`)이 나와 `categorical_same["peel_completion_mode"] = False`가 되어도, `_sensitivity_variant_record`는 `peel_completion_mode`를 평가기에 전달하거나 해당 팔을 제외하지 않는다. 그 결과 `evaluation_last_variant_diff["n_categorical_diffs"]` 및 `_render_refinalize_report` 요약 줄(`categorical evaluation diffs 0`)이 `0`으로 표시되어 조기정지 불일치를 가린다.
- **반례**: Check 1a/1b(꼬리 절단·조기정지 반전 및 `>2.0x` 반전) + Check 6a(끝에서 두 번째 청크 `500000`의 두 번째 줄만 `12.0 nN`으로 올림 → `truncated`는 양쪽 `False`이나 끝 줄 조기정지는 실패).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 1a, 1b, 6a)
- **기대값 vs 실제값**:
  - 기대값: 끝 줄의 조기정지 상태기계 실패(`mode=None`)가 보고서 상단 민감도 범주 차이에도 드러남.
  - 실제값: `categorical_same['peel_completion_mode']=False`, `last_variant_early_stop_replay={'mode': None, 'reason': 'peel_premature_stop_without_predicate:last=520000_trig=None'}`이나 `eval_n_categorical_diffs=0`.
- **권고**: 서버 재확정 뒤 `report.md` 머리글만 보지 말고 `wad_followup_refinalized_summary.json`의 `w23_02b_sensitivity.per_arm[*].categorical_same`과 `last_variant_early_stop_replay` 전수를 반드시 확인할 것.

---

### P3 (경미한 일관성·방어 코딩 개선 — 3건)

#### `W23B-P3-01` — 민감도 `n_boundary_dups_with_difference`가 `float` 비교만 수행해 sub-ULP `Decimal` 차이에서 `raw_trace_tolerant_dup_steps`와 어긋남
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:5028-5032`)
- **반례**: Check 6b (`step 20000` `F_top_nN`을 `1000.0` vs `1000.00000000000000001`로 설정).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 6b)
- **기대값 vs 실제값**: `float` 동일(`True`) · `Decimal` 상이(`False`) → 파서 `raw_trace_tolerant_dup_steps=1`, 민감도 `n_boundary_dups_with_difference=0`.
- **권고**: `n_diff` 비교에서 `F_top_nN_dec` 또는 `_parse_pull_trace_core`의 `raw_trace_tolerant_dup_steps`와 일치시키면 해소.

#### `W23B-P3-02` — `_refinalize_build_peel_arm`의 `pairs_step0 + pairs_end` 문자열 결합이 끝 개행 부재 시 `ValueError`로 크래시
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:5197-5202`, `scripts/carbon_peel_stage2_run.py:153`)
- **반례**: Check 7b (`pairs_step0`의 마지막 `\n`을 제거한 뒤 `p0 + p1` 결합 → `s2.parse_pairs_dump_custom` 호출).
- **재현 명령**: `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` (Check 7b)
- **기대값 vs 실제값**: 끝 개행 보장 시 프레임 `[0, 520000]` 정상 파싱; 개행 없으면 `ValueError: could not convert string to float: '4.0ITEM:'` 크래시 (실제 LAMMPS 덤프는 항상 `\n`으로 끝나 실전 영향은 극히 낮으나 방어 코딩으로 `rstrip("\n") + "\n"` 권장).

#### `W23B-P3-03` — 재확정 영수증 최상위 `bed_data_sha256` · `deck_sha256`에 비관측 재생성 해시를 채움 (`null`이 더 정직)
- **근거**: `직접 재현` · `원자료 대조` (`scripts/carbon_peel_followup_23run_pack.py:5188-5189, 5227-5231, 5451-5452`)
- **반례/검증**: Check 7a AST 전수 검사 결과 `verify_arm_bundle` · `classify_7c_arm_c01` · `evaluate_track_7c` · `evaluate_track_6c` · `evaluate_track_8b1_ext` · `build_pack_evaluation` · `render_markdown_report` 7개 함수 모두 `bed_data_sha256` · `deck_sha256`를 단 한 번도 읽지 않는다 (`[]`).
- **권고**: Q5 답변대로 최상위 `bed_data_sha256`/`deck_sha256`은 나머지 미관측 6칸과 같이 `null`로 두고, 재생성 해시는 이미 마련된 `refinalization.regenerated_not_observed` 블록에만 두는 편이 하위 파서의 오해를 막는다.

---

## 2. 요청서 Q1–Q8 명시 답변

### Q1 (규칙 W23-02b 반례 및 `1e-2` 느슨함 여부)
- **정상 거부 확인 (`직접 재현`)**: 세 줄 이상(`excessive_duplicate_step`), 비경계 근사 중복(`non_chunk_boundary_duplicate_step`), 곡선 최대 0인 열에서의 0 vs `1e-30` 양방향(`ratio=inf` 및 `1.0`), `step=0`에서 `disp_band_um` 0 vs `1e-30`, 비유한(`nan`, `sNaN`, `Infinity`), float64 오버플로(`1e309`), 파이썬 밑줄 표기(`1_000`) 모두 정확히 거부됨 (Check 1d + `test_c`).
- **통과하는 구조적 경계 반례 (`직접 재현`)**:
  1. **`(b)` 순서 바꿈 비대칭 대역** (Check 1c): 곡선 최대가 중복 경계에 있을 때 `a=1000.0, b=1010.05`는 `(a, b)`에서 거부(`1.005e-2 > 1e-2`), `(b, a)`에서 통과(`9.950e-3 <= 1e-2`) (`registration.md §3`의 `[0.01/1.01, 0.01]` 산술 기술과 일치).
  2. **`step=0` 영-운동학 맹점** (Check 1d): `step=0`에서는 모든 런·시드가 `time_us = disp_band_um = disp_grip_um = 0`이므로 `(a)`의 변별력이 0이다. `step=0`에서 다른 런의 `F_top`(`+10 nN`, 최대의 `0.446%`)을 이어 붙여도 통과한다(실측 20런은 `step=0` 차이 0으로 보고되었으나 규칙이 `step=0` 완전 일치를 강제하지는 않음).
  3. **경계 직후 비연속 이어붙이기** (Check 1e): 내부 경계 `step=20000`에서 다른 시드를 바로 붙이면 `disp_band_um`이 `1e-12`를 크게 넘어 `(a)`가 차단한다. 단, `disp_band_um`에는 행 간 연속성 검사가 없어 경계(`20000`)만 맞춘 뒤 다음 행(`20200`)에서 `+0.5 µm` 점프하는 이어붙이기는 `parse_pull_trace_strict`를 통과한다(단, 전체 파일 기준 `peel_curve` CSV 대조가 별도 존재).
  4. **`(b) 1e-2`와 판정 지표의 관계** (Check 1a, 1b · `W23B-P2-04`): "첫 줄만 유지하므로 두 번째 줄 값이 지표에 들어가지 않는다"는 주장은 **첫 줄이 정본(오염 없음)일 때 참**이다. 그러나 첫 줄과 두 번째 줄의 물리적 불일치 탐지 관점에서는 `1e-2 × 곡선 |최대|`(`15–22 nN`)가 절단 문턱(`0.01 × σ_max`)과 정확히 같고 `f_stop`(`5–10 nN`)보다 크며 `s101 >2.0x` 여유(`0.49%`)의 2배이므로, 실측 최대 `1.8e-3`(요청자 보고) 대비 충분한 여유를 주되 반드시 Q8 민감도(팔별 `peel_completion_mode` 포함)로 두 번째 줄 영향을 함께 확인해야 한다.

### Q2 (첫 줄 유지 근거 · LAMMPS 변수 평가 시점 · `_peel_completion_mode` 강제의 충분성)
- **6C 덱 직접 판독 (`원자료 대조`, Check 2)**: `scripts/carbon_peel_stage6b_fcr_sweep_run.py:84-90, 327-365`에서
  1. `fix ftrace all print 200 ...` 직후 `run 0`(337행) → `pull_loop` 안 `run 20000`(349행) → 직후 `variable dg_now equal $(v_disp_grip)`(350행) · `variable ft_now equal $(v_F_top)`(351행) → `jump SELF pull_loop`(362행) → `label pull_done` 직후 `_bond_snapshot_block("end_peel")`(365행, 내부에 `run 0` 포함) 순서이며, **덱 어디에도 `unfix ftrace`가 없다**.
  2. 이는 (i) `step=0` 중복(337행 `run 0` + 1번째 `run 20000` setup, 속도 0이므로 차이 0), (ii) 모든 내부 청크 경계 중복(앞 `run` 끝 + 다음 `run` setup), (iii) **마지막 step 중복**(`pull_done` 뒤 `end_peel`의 `run 0` setup이 활성 `ftrace`를 한 번 더 찍음 — `560,000/20,000+1=29`, `2,400,000/20,000+1=121`과 일치)을 직접 설명한다.
  3. `variable ft_now equal $(v_F_top)`의 `$( )` 즉시 평가는 앞 `run 20000` 종료 직후·다음 `run` setup **전**에 실행되므로, 직전 `end_of_step`의 힘 배열(= **첫 줄**)을 본다(`원자료 대조` + LAMMPS 문서 기반 `추론`). `s5.parse_trace_dedup`도 `if st in seen_steps: continue`로 첫 줄을 유지한다(`원자료 대조`).
- **7C 덱 (`미확인`)**: 7C 덱 생성기(`carbon_peel_stage7_physics_run.py`)는 리포에 없어 직접 확인 불가.
- **②가 틀릴 수 있는 경우와 `_peel_completion_mode`의 충분성 (`추론 · 직접 재현`)**:
  - `ft_now`가 `peak_thr` 또는 `f_stop` 문턱에 `|F1 - F2|` 이내로 걸친 경계가 있으면 첫 줄과 둘째 줄의 조기정지 판단이 갈릴 수 있다.
  - `_peel_completion_mode`를 첫 줄로 재실행해 실제 `last_step`과 일치시키는 것은 첫 줄과의 **필요조건 확인**에는 유효하나, 두 번째 줄도 같은 `last_step`을 낳을 때는 둘을 구분하지 못한다. 따라서 `compute_w2302b_peel_sensitivity`의 `last_variant_early_stop_replay`까지 함께 확인(첫 줄 통과 & 둘째 줄 실패 시 첫 줄 확증, 양쪽 일치 시 둘 다 같은 종료 step으로 판정 영향 없음)하는 이중 확인이 필요하다.

### Q3 (사후 규칙 바꿈의 정직성 · 이미 본 6C 결합 수의 영향)
- **영향 평가 (`원자료 대조 · 추론`)**:
  - `evaluate_track_6c`(`carbon_peel_followup_23run_pack.py:2605-2606, 2651-2655`)의 `bond_breakage_monotone_nonincreasing_1x_2x_4x`는 `nbonds_broken_comp = nb_init - nb_after_unload` (`1x ≥ 2x ≥ 4x`)로 판정한다.
  - `registration.md §5`에서 이미 열람한 6C `STATE_BONDS_AFTER_FORM` `nb`(초기 148 기준 `s202`: `113/131/148` → 성형 파단 `35/17/0`; `s303`: `108/129/148` → 성형 파단 `40/19/0`)는 성형 구간 결합 파단 단조성의 방향을 사실상 미리 보여 준다.
  - 반면 **W23-02b 규칙 자체는 `pull_trace` 중복 차이만 다루며 `STATE_BONDS_*` / `bonds_raw` 값을 일절 건드리지 않으므로**, 이 열람이 규칙 선택이나 6C 결합 수 수치에 편향을 넣는 경로는 없다. 또한 7C `f_up`/브래킷과 6C `σ_max`/강도비(`>2.0x`)는 미열람 상태이다(`요청자 보고`).
- **판정문 필수 한정 문구**: *"W23-02b는 7C 브래킷 및 6C 강도비(`>2.0x`) 판정 지표 열람 전에 등록된 사후 규칙 개정이다. 단, 6C `STATE_BONDS_AFTER_FORM` 결합 수(성형 파단 단조성과 직결) 및 `S7C_plam30_B_s101_p95` 일부 `peel_curve` 행은 실패 진단 중 이미 열람되었음을 기록하며(6C 결합 판정은 엄격한 '값 열기 전' 범위에서 제외하되, W23-02b 규칙은 결합 수 계산과 수학적으로 독립임), 이를 본문·요약에 명시한다."*

### Q4 (재확정 모드의 가드 점검)
- **잘 막히는 것 (`직접 재현`)**: 원 폴더 쓰기 0(`before == after` 바이트 일치), 같은 폴더/하위 폴더/비지 않은 새 폴더/문서 없음/잘못된 잡 번호/잘못된 64자리 SHA/코드 매니페스트 불일치 시 새 폴더를 만들지 않고 `rc=1` 거부(`test_e` + Check 3), 심볼릭 링크 거부(`_tree_manifest`), 출력 경로 가림(`lammps_bin` 경로 미기록 · `<source>`/`<out>`/`<tmp>` 치환).
- **열려 있는 경로 및 운용 한계 4건 (`직접 재현 · 원자료 대조`)**:
  1. **다른 실행의 원자료 치환 (`W23B-P2-02`)**: v7 원 요약에 `_preserved_incomplete/` 해시가 없고, 재확정이 `W23-02` 오류 재현·`q_utc <= timestamp_utc`·비-`_exception` 폴더 공존을 검사하지 않아 Check 4 치환 반례가 `REFINALIZED_W23_02B 23/23 rc=0`으로 통과한다. (원 잡 395821은 외부 반환 tar 해시 `c05d630d…`로 무결성 보증 필요.)
  2. **다른 사유로 실패한 팔 (`원자료 대조`)**: v7 `error_arms[cid]`에서 `"self-recomp failed (conflicting_duplicate_step:"` 부분 문자열은 `parse_pull_trace_strict`의 경계 중복 상충 분기에서만 생성되므로 정상 v7 요약에서는 타 사유 팔이 섞이기 어렵다. 단, `W23-02` 재현 대조가 없어 요약 문자열과 보존 파일의 실제 실패 사유 일치까지는 강제되지 않는다(`W23B-P2-02`).
  3. **중간 변조 시 부분-아닌-전체 게시 잔존 (`W23B-P2-03`)**: `REFINALIZE_ABORTED_SOURCE_CHANGED (rc=1)`에서도 `dst/arms/` 23팔과 완전한 `evaluation`·`report.md`가 남는다.
  4. **오프라인 후속 검증 단절 (`W23B-P2-01`)**: 교차 판(`v7 → v8`) 재확정 출력 폴더에서 `v8 --mode analyze-only`가 `0/23`으로 실패한다.

### Q5 (null 6칸 및 재생성 `bed_data_sha256`/`deck_sha256` 위치)
- **null 6칸 미사용 확인 (`직접 재현`, Check 7a)**: AST 전수 스캔 결과 `wall_s` · `sigma_first_MPa` · `delta_full_um` · `delta_f_full_um` · `G_czm_full_J_m2` · `G_czm_full_over_G_dem` 6칸 모두 `verify_arm_bundle` · `classify_7c_arm_c01` · `evaluate_track_7c` · `evaluate_track_6c` · `evaluate_track_8b1_ext` · `build_pack_evaluation` · `render_markdown_report` 어디에서도 참조되지 않는다. 또한 `s5.postprocess_stage5`(`carbon_peel_stage5_p1_closure_run.py:120-374`)의 나머지 비-null 칸은 모두 `pull_trace`, `atoms_key_endpoints`, `pairs_step0`/`pairs_end`, `STATE_FORM`/`STATE_OPER`만 사용하여 중간 `pairs.dump` 프레임 부재에 영향받지 않는다(`원자료 대조` + Check 3 `eval_eq_ctrl=True`).
- **재생성 `bed_data_sha256`/`deck_sha256` 권고 (`W23B-P3-03`)**: `null`이 더 낫다. Check 7a에서 7개 검증·평가·보고 함수 모두 이 두 칸을 요구하지 않음을 확인하였다. 관측하지 않은 재생성 해시를 영수증 최상위의 관측 해시 자리에 두는 대신 최상위는 `null`로 두고 `refinalization.regenerated_not_observed`에만 두는 편이 일관된다.

### Q6 (나눈 함수의 순수 추출 여부 및 새 인자 기본값)
- **순수 추출 확인 (`원자료 대조`, Check 8a)**: `git diff bca208ed6 6c624b3ae -- scripts/carbon_peel_followup_23run_pack.py` 전수 대조 결과 `_materialize_arm_inputs` · `_parse_peel_markers_strict` · `_stage_peel_raw_files` · `_assemble_peel_receipt` · `_write_receipt_with_artifacts`는 v7 `_execute_one_arm`과 파일 생성 순서(`bonds_raw` 복사 포함), 오류 문자열, 영수증 칸(새 W23-02b 4칸 제외)이 완전히 같다.
- **새 인자 기본값 (`원자료 대조`, Check 8a)**: `compute_arm_spec_sha256(..., pack_version=None)`, `verify_arm_bundle(..., expected_pack_version=None)`, `_scan_existing_arms(..., expected_pack_version=None)` 모두 기본값 `None`일 때 `PACK_VERSION`을 사용하여 `run-all` 경로를 바꾸지 않는다.

### Q7 (시험 타당성 · 고치기 전 실패 근거 · 빠진 반례 · 대역 위험)
- **고치기 전 실패 대조 (`원자료 대조`)**: `evidence/01_before_fix_test_wad_w2302b_refinalize.txt` 및 `02_before_fix_test_wad_followup_23run_pack.txt` 대조 결과:
  - `test_a`·`test_b`: 고치기 전 `conflicting_duplicate_step:20000:disp_band_um:line_104`로 395821과 같은 이유로 실패 → 고친 뒤 통과.
  - `test_17`: 고치기 전 `1e-9 nN` 차이를 `conflicting_duplicate_step:20000:F_top_nN:line_103`으로 거부해 실패 → 고친 뒤 통과.
  - `test_c`: 고치기 전 첫 하위 검사(2e-12 거부)의 오류 문자열에 새 접미사 `W23-02b_kinematic_rel_diff=`가 없어 실패(거부 자체는 옛 규칙도 수행; 다음 0.9e-12 통과 검사가 본질 차이).
  - `test_d`: 395821 재현(3/23 + 20 격리)까지 통과 뒤 대조군 `rc_c=1`에서 실패 → 고친 뒤 통과.
  - `test_e`: `--mode refinalize-preserved` 미지원 `SystemExit: 2` → 고친 뒤 통과.
- **빠진 반례 (`직접 재현`)**: (1) 교차 판 `v7 → v8` 재확정 및 그 결과에 대한 `analyze-only` (`W23B-P2-01`), (2) 보존 폴더 치환/`W23-02` 불일치/미래 UTC (`W23B-P2-02`), (3) `REFINALIZE_ABORTED_SOURCE_CHANGED` 시 게시 상태 (`W23B-P2-03`), (4) 꼬리 `f_stop`/절단 반전 및 민감도 `mode_l=None` 시 `n_categorical_diffs=0` (`W23B-P2-04`), (5) `step=0` 영-운동학 및 `(b)` 순서 비대칭 (`Check 1c/1d`).
- **대역(`wad_followup_test_standins.py`)의 거짓 통과 경로 (`원자료 대조`)**:
  1. `s6.parse_states` 대역은 `STATE_*` 줄만 읽으므로, 실제 `s6.parse_states`가 원 stdout의 비-`STATE_` 줄에 의존한다면 `test_d`가 거짓 통과한다(`registration.md §9`도 `[미확인]` 표기; 단 `verify_arm_bundle`이 `P_form`/`P_oper`를 `parse_state_kv_strict`로 독립 대조해 조용한 오게시는 막는다).
  2. `s6.add_agc_layer_on_cnf` · `s7.write_lammps_data_ntypes` · `s7.build_stage7_peel_deck` 대역은 결정적 스텁이라 실제 모듈의 100% 결정성(8B1 `regeneration_crosscheck_copied_arms`)이나 7C 실제 덱 구조(`end_peel` `run 0` 여부 등)를 검증하지 못한다.
  3. `patch_pack_code_hashes`가 없는 `s6`/`s7`에 합성 토큰 해시를 넣으므로, 실제 10모듈 디스크 해시로 잡 395821의 `code_manifest_sha256`을 재현하는 과정은 서버에서 처음 검증된다.
- **`test_06` 시간 민감도 (`직접 재현`)**: 본 리뷰의 35개 전체 실행에서 `test_06`은 1회 만에 통과(`Ran 35 tests in 132.598s, OK`). 26청크 `pull_trace` 50회 반복 계측 결과 `W23-02 = 11.39 ms/arm`, `W23-02b = 11.06 ms/arm` (`delta = -0.33 ms`)으로, v8 파서가 `test_06`의 `0.40 s` 여유를 의미 있게 줄이지 않음을 확인하였다.

### Q8 (민감도 보고의 충분성)
- **수치·평가 비교 (`원자료 대조 · 직접 재현`)**: `_sensitivity_variant_record`는 `evaluate_track_7c` · `evaluate_track_6c`가 읽는 모든 `pull_trace` 의존 칸(`sigma_max_MPa`, `F_top_max_nN_raw_str`, `truncated`, `G_dem`, `frac_agc_moved_up_exact`, `break_location` 등)을 끝 줄 값으로 교체하므로, `σ_max`·`>2.0x`·`G_dem`·`truncated`·7C 브래킷 변화 탐지에는 충분하다.
- **한계 (`W23B-P2-04` · `W23B-P3-01`)**: 끝 줄에서 조기정지 상태기계가 실패(`mode_l=None`)하더라도 `truncated`가 같으면 `report.md` 머리글의 `evaluation_last_variant_diff.n_categorical_diffs`는 `0`으로 남아 Q2 위험(조기정지 분기)을 숨길 수 있다. 따라서 서버 재확정 뒤 요약 JSON의 `w23_02b_sensitivity.per_arm[*].categorical_same.peel_completion_mode`와 `last_variant_early_stop_replay`를 직접 확인해야 Q2 위험이 완전히 드러난다.

---

## 3. 닫지 않은 것 (이 리뷰 밖 · 서버 실행 몫)

1. 원본 `carbon_peel_stage6_bonus_run.py` · `carbon_peel_stage7_physics_run.py`를 이용한 단위시험 35/35 실행 및 `[TEST-STANDIN]` 0건 확인 (`미확인` — 서버 필수 게이트).
2. 실제 잡 395821 보존 원자료(7C 12 + 6C 8)의 `bonds_raw/` 5시점 실존 여부, `s6.parse_states(marker_txt)` 동작, 8B1 3팔 `regeneration_crosscheck_copied_arms`, `code_manifest_sha256` 실물 일치, 및 팔별 `w23_02b_sensitivity` 확인 (`미확인` — 서버 실행 몫).
3. 7C 실제 덱(`carbon_peel_stage7_physics_run.py`)의 `end_peel` `run 0` 및 조기정지 블록 원문 대조 (`미확인`).
4. 7C 브래킷 · 6C 강도비 · 결합 판정 결과 열람 및 `W23B-P2-01..04` / `P3-01..03` 후속 코드 보강.

---

## 4. 돌린 명령 및 증거 파일

모든 증거는 `docs/reviews/agy_w2302b_amendment_evidence_20261207/`에 LF 개행으로 저장하였다.

| 명령 | 결과 | 증거 파일 |
|---|---|---|
| `sha256sum scripts/carbon_peel_followup_23run_pack.py` | `66af516f69344e55021743add689c9652d639aa54bcc4299b90cfce8794d7f72` (일치) | `verify_w2302b_amendment_output.txt` |
| `python3 -m unittest -v scripts/test_wad_followup_23run_pack.py scripts/test_wad_w2302b_refinalize.py` | `Ran 35 tests in 132.598s — OK` (`[TEST-STANDIN]` 4줄 · `test_06` 1회 통과) | `unittest_35_scrubbed.txt` |
| `python3 scripts/test_stage8_known_answers.py` | `10/10 PASS` (T0–T9, `rc=0`) | `stage8_known_answers_output.txt` |
| `python3 docs/reviews/agy_w2302b_amendment_evidence_20261207/verify_w2302b_amendment.py` | `ALL_W23B_ADVERSARIAL_CHECKS_PASSED` (Check 0–8, `rc=0`, 결정적 40줄) | `verify_w2302b_amendment.py`, `verify_w2302b_amendment_output.txt` |
| `verify_w2302b_amendment.py --bench` (Check 8b 단독 계측) | 26청크 50회 평균 `W23-02=11.39ms`, `W23-02b=11.06ms` (`delta=-0.33ms`) | (실행 계측 · Q7 기록) |
