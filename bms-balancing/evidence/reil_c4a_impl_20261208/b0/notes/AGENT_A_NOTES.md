# Agent A — REIL C4-A b0 ① ② ⑥(targets half) notes (2026-12-08)

Spec: `bms-balancing/docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (sha256 85e148b4…, 563 lines) + `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md`.
Line numbers "v4 NNN" below are lines of that v4 file. Nothing was committed / staged / pushed.

## 1. Files created / changed (all under bms-balancing/)

| path | status | sha256 (bytes) | purpose |
|---|---|---|---|
| `tests/test_reil_c4a.py` | new | 1612e0bd… (99,114 B) | ① target tests T01–T15 · T17 · T18 — 59 functions · 91 nodeids · all fake · K1–K7 = 0 |
| `scripts/reil_c4a_run.py` | new | a304d872… (35,220 B) | ② I1 run-a (plan_a · prepare_a · execute_a · run_a · CLI) + I2 (publish_store_a · load_store_a) + I4 (StopRule_A) + RunnerA (= runner_a) + row_integrity_a · counts_a · warnings_summary_a · validity_a · handoff_a · input/source/approval binding · deadlines_a. 28 skeleton bodies |
| `scripts/reil_c4a_launch.py` | new | 800af5ea… (18,308 B) | ② I5 launcher_a (stdlib only · v6 form · constants from v6 / v4 / env-correction / repo bytes). 11 skeleton bodies |
| `scripts/reil_c4_h.py` | changed (insert only) | fa4c1277… (69,234 B; HEAD 4efb197d… 63,723 B) | ② I3 `_WarnBox` + N5 `cost_sample_judgment` + 5 constants. 4 skeleton bodies |
| `docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt` | new | 5ea706b1… (4,544 B) | ② I5 outer v3 draft skeleton (watch_plan · names · v2 modes). 9 bodies |
| `docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt` | new | d2b4963b… (5,926 B) | ② I5 judge v3 draft skeleton (judge · handoff_list · final_measure · section_text · section_unchanged · PHASE_A_ITEMS). 6 bodies |
| `docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt` | new | 77eef956… (2,009 B) | ② I5 end-record writer v3 draft skeleton (step_row · main). 2 bodies |
| `evidence/reil_c4a_impl_20261208/b0/EXPECT_A_targets.json` | new (created `b0/`) | 6016e53d… (56,027 B) | ⑥ targets half — 91 entries nodeid → skeleton (file · qualname · message) |

Scratch only (not in repo): `…/scratchpad/c4a_b0/expect_targets_map.tsv` (source of the JSON, built with jq), `EXPECT_A_targets.json` (same bytes).
Not touched: other agent's `tests/c4a_callcount.py` (present in tree, untracked), `tests/test_c4a_callcount.py`, `ALLOW_*.json`; hb · monitor · E files · util · C6 · arrays · conftest · existing tests · other evidence/reviews.

Every skeleton body is exactly `raise NotImplementedError("<relpath>:<qualname>")` (relpath from bms-balancing). awk check: all 60 raise
strings equal their enclosing `<file>:<qualname>`. All 7 Python files AST-parse OK. grep cross-check: every `c4a.* / L.* / h.* / hb.* /
mon.* / c5.*` attribute and draft attribute used by the tests exists, except `J3.MAX_CALLS["phase_a"]` (intentionally left to c — see A12).

## 2. `reil_c4_h.py` diff (existing code unchanged)

`git diff --numstat` = `64 0`; single hunk `@@ -1011,0 +1012,64 @@` (pure insertion after `common_update`, before the dry-run section).
Proof: `head -n 1011` new == HEAD (sha 53756d75…); `tail -n +1076` new == HEAD `tail -n +1012` (sha 299e38ab…). Every h.py line v4 cites
(737–748 · 751 · 773–804 · 807–878 · 881 · …) keeps its number; only `dryrun`/`main` shift by +64. Added names (nothing existing references
them): `WARN_KEY_BYTES=240` · `WARN_MAX_KEYS=20` · `WARN_UNKNOWN_OPTION="Unknown solver options"` · `WARN_FIELDS` (six) · `COST_TERMINATIONS` ·
`class _WarnBox` (`__slots__` five · `__init__` · `show(message, category, filename, lineno, file=None, line=None)` · `fields()`) ·
`cost_sample_judgment(done)`. `_run_local` / `_partial` are NOT rewired (that is stage c per v4 135–151). No test pins h.py bytes (grep).

## 3. Test ID → function → skeleton hit at b2 (first new-API call in each test; docstring line 1 says `[RED 골격 실패 — …]`)

R = `scripts/reil_c4a_run.py`, L = `scripts/reil_c4a_launch.py`, H = `scripts/reil_c4_h.py`, O3/J3/W3 = the three v3 drafts.

| ID | test function (params) | skeleton |
|---|---|---|
| T01 | test_t01_plan_a_counts_registered_gated_and_planned_runs_from_the_real_p0_and_sealed_arrays | R:plan_a |
| T02 | test_t02_gate_keys_are_int_and_agree_with_stage_a_and_str_keys_are_refused | R:gates_a |
| T03 | test_t03_an_input_sha_mismatch_is_refused_before_start [xlsx·util·p0·c6·arrays_manifest·e3a] | R:input_binding_a |
| T03 | test_t03_a_missing_input_or_a_missing_expected_value_is_refused_before_start | R:input_binding_a |
| T04 | test_t04_changing_an_npy_and_its_local_manifest_together_is_still_caught | R:check_arrays_a |
| T05 | test_t05_a_source_list_refuses_…_with_its_sources [sources_a-{added,missing,changed,source_and_list}] | R:load_sources_a |
| T05 | same function [frame-{added,missing,changed,source_and_list}] | L:frame_problems |
| T06 | test_t06_a_duplicate_in_place_of_a_run_hides_from_plan_counts_but_not_from_row_integrity | R:row_integrity_a |
| T07 | test_t07_127_and_129_rows_cancel_in_the_total_but_both_units_are_integrity_errors | R:row_integrity_a |
| T07 | test_t07_x0_or_run_id_different_from_the_plan_is_a_row_error | R:row_integrity_a |
| T07 | test_t07_legitimate_not_started_and_started_interrupted_rows_are_not_errors | R:row_integrity_a |
| T07 | test_t07_c2_a_row_whose_unit_differs_from_the_plan_is_a_row_error_and_the_original_row_is_kept | R:row_integrity_a |
| T08 | test_t08_legitimate_not_runs_are_counted_with_reasons_and_are_not_errors | R:counts_a |
| T09 | test_t09_a_wave_1_global_stop_publishes_store_a_once_with_no_rho_entry_and_one_supervisor_line | R:execute_a |
| T10 | test_t10_a_stop_inside_a_rho_wave_leaves_the_later_rho_unrun_and_every_wave_measures_to_the_same_deadline | R:RunnerA.__init__ |
| T10 | test_t10_a_wave_with_at_most_60_s_left_is_not_started | R:RunnerA.__init__ |
| T10 | test_t10_live_workers_or_a_failed_drain_with_no_global_stop_become_a_persistent_string_stop [owned_alive_after_1·drain_ok_false] | R:RunnerA.__init__ |
| T11 | test_t11_the_recorder_keeps_20_keys_counts_overflow_and_reports_a_lower_bound | H:_WarnBox.__init__ |
| T11 | test_t11_truncation_at_240_bytes_and_a_prefix_collision_make_the_distinct_count_inexact | H:_WarnBox.__init__ |
| T11 | test_t11_the_recorder_retains_only_its_five_slots_with_at_most_20_keys_of_240_bytes | H:_WarnBox.__init__ |
| T11 | test_t11_a_late_unknown_option_after_the_key_cap_is_still_a_structural_stop | H:_WarnBox.__init__ |
| T11 | test_t11_an_early_structural_error_partial_keeps_the_warning_counts_at_that_point | H:_WarnBox.__init__ |
| T11 | test_t11_the_run_aggregate_caps_truncated_keys_at_50_and_says_reevaluation_warnings_are_not_counted | R:warnings_summary_a |
| T12 | test_t12_the_single_n5_judgment_classifies_samples_solver_error_exclusions_and_format_errors | H:cost_sample_judgment |
| T12 | test_t12_a_malformed_normal_return_row_is_a_string_reason_not_a_structural_error [nan_wall·negative_wall·bool_n_eval·zero_n_eval] | R:StopRule_A.__init__ |
| T12 | test_t12_eligible_7_does_not_judge_and_8_does | R:StopRule_A.__init__ |
| T12 | test_t12_the_upper_median_and_the_strict_comparison_decide_the_cost_stop | R:StopRule_A.__init__ |
| T12 | test_t12_zero_evaluation_solver_error_rows_are_not_cost_samples | R:StopRule_A.__init__ |
| T12 | test_t12_a_unit_past_900_s_in_progress_is_a_reason_and_its_origin_is_the_snapshot_start | R:StopRule_A.__init__ |
| T12 | test_t12_late_completion_is_judged_by_the_tick_that_first_observes_it | R:StopRule_A.__init__ |
| T12 | test_t12_a_unit_closed_when_its_last_completion_is_seen_by_900_s_is_not_examined_again | R:StopRule_A.__init__ |
| T13 | test_t13_store_a_round_trips_and_is_published_exclusively | R:publish_store_a |
| T13 | test_t13_a_write_failure_is_not_retried_and_makes_the_run_invalid | R:publish_store_a |
| T13 | test_t13_end_record_carries_the_published_sha_and_a_failed_publish_is_attempted_once | R:execute_a |
| T14 | test_t14_the_child_argv_is_fixed_and_carries_the_execution_request_not_the_implementation_request | L:build_argv |
| T14 | test_t14_without_the_matching_execution_approval_no_child_is_launched [13: no_section·unrelated_section·rejected·implementation_only·two_blocks·scope_differs·request_and_sha_swapped·request_sha_arg·request_body_changed·binding_limits·binding_sources_sha·binding_inputs_sha·binding_times] | L:measure_inputs |
| T14 | test_t14_the_matching_execution_approval_launches_exactly_one_child | L:measure_inputs |
| T14 | test_t14_a_data_sha_or_frame_mismatch_or_an_existing_pycache_folder_launches_no_child [data_sha·frame·pycache] | L:measure_inputs |
| T14 | test_t14_check_4_after_the_child_exits_measures_the_stderr_file_and_refuses_handoff_over_the_limit | L:measure_inputs |
| T14 | test_t14_run_a_refuses_an_unbound_execution_approval_before_start_with_the_same_record | R:check_approval_a |
| T14 | test_t14_cleanup_left_over_or_missing_supervisor_evidence_makes_the_run_invalid [final_wave_alive·missing_exitcodes·missing_samples] | R:RunnerA.__init__ |
| T15 | test_t15_outer_v3_watches_phase_a_with_the_28800_s_allowance_and_slices_that_cover_it | O3:watch_plan |
| T15 | test_t15_outer_v3_keeps_the_e_steps_of_v2 | O3:watch_plan |
| T15 | test_t15_judge_v3_keeps_the_e_steps_of_v2_on_the_same_fixture | J3:judge |
| T15 | test_t15_judge_v3_lists_the_phase_a_items_and_unverified_items_are_false_on_an_empty_fixture | J3:judge |
| T15 | test_t15_judge_v3_handoff_list_is_empty_unless_execution_validity_is_true | J3:handoff_list |
| T15 | test_t15_judge_v3_a_final_measurement_over_the_limit_after_the_launcher_returns_is_false | J3:final_measure |
| T15 | test_t15_judge_v3_a_changed_approval_section_text_is_false | J3:section_unchanged |
| T15 | test_t15_end_writer_v3_collects_phase_a_and_keeps_the_e_step_rows_of_v2 | W3:step_row |
| T17 | test_t17_bad_rows_from_the_final_drain_keep_the_first_reason_and_each_error_is_kept | R:RunnerA.__init__ |
| T17 | test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error | R:RunnerA.__init__ |
| T17 | test_t17_a_last_completion_at_900_5_s_by_t_end_is_exceeded_and_stops_without_touching_validity | R:RunnerA.__init__ |
| T17 | test_t17_a_completed_row_without_t_end_is_undetermined_and_makes_the_run_invalid | R:RunnerA.__init__ |
| T17 | test_t17_capacity_over_the_limit_when_remeasured_after_return_stops_and_invalidates | R:RunnerA.__init__ |
| T17 | test_t17_with_no_global_stop_the_first_failure_in_p1_to_p6_order_is_the_reason_and_later_checks_still_run | R:RunnerA.__init__ |
| T18 | test_t18_the_absolute_deadlines_are_made_once_from_their_origins | R:deadlines_a |
| T18 | test_t18_preparation_past_d_prep_starts_no_wave_and_only_records | R:execute_a |
| T18 | test_t18_the_last_wave_returning_after_d_clean_makes_the_run_invalid | R:execute_a |
| T18 | test_t18_the_record_window_runs_from_t_rec0_to_d_rec_not_t_rec0_plus_900_s | R:execute_a |
| T18 | test_t18_a_write_that_would_start_after_d_rec_is_not_started_and_files_already_written_keep_their_sha | R:execute_a |

Counts: 59 functions → 91 nodeids. By ID: T01 1 · T02 1 · T03 7 · T04 1 · T05 8 · T06 1 · T07 4 · T08 1 · T09 1 · T10 4 · T11 6 · T12 11 ·
T13 3 · T14 23 · T15 8 · T17 6 · T18 5. Nodeid form `tests/test_reil_c4a.py::<fn>[<id>]` (rootdir = bms-balancing, as in earlier evidence).

b2 safety design: in every test the first new-API call is the listed skeleton; everything before it uses only existing h/hb/mon code or local
helpers (setup fixtures `arrays`, `fake_util` use existing code only). `pytest.raises` only with C4AStop / HStop / mon.Structural / SystemExit
(never Exception/RuntimeError, which would swallow NotImplementedError). Calls that go through `mon.apply_rule` (which catches Exception) come
only after a skeleton constructor. Param ids are literals (never derived from constants c may change), so b1's NODEIDS_A stays valid at c.

EXPECT_A_targets.json format (for merging): top keys `kind`="C4A_EXPECT_TARGETS_HALF", `schema`="reil-c4a-expect-targets-v1", `half`,
`basis`, `test_file`, `rule`, `match` {exception, message, raised_in}, `param_ids`, `counts` {functions, nodeids, by_id, by_skeleton},
`entries[]` {id, nodeid, function, param, skeleton{file, qualname, module, loaded_as}, exception="NotImplementedError", message="<file>:<qualname>"}.
Match rule: exact type NotImplementedError · `str(exc) == message` · last traceback frame co_filename ends with bms-balancing/<file> and
co_qualname == qualname (CPython 3.11). Draft files have `module: null` (loaded via SourceFileLoader, not in sys.modules).

## 4. Ambiguities in v4 and how I resolved them

| # | where (v4 lines) | ambiguity | resolution |
|---|---|---|---|
| A1 | 179–180, 483, 537 | the single N5 judgment function: name and file not given; §9-1 (537) + b0 ② (483) place a "판정 함수 골격" in reil_c4_h.py | `h.cost_sample_judgment(done)` in reil_c4_h.py, returns {class, c, reason, format_ok}; used by StopRule_A and RunnerA P4 |
| A2 | 62–63, 278, 537–538 | which new files hold I2 and I4 | `scripts/reil_c4a_run.py` (SOURCES_A at 278 lists only reil_c4a_run.py as new; 537 "어댑터 · 규칙 · 사후 검사는 새 파일") |
| A3 | 96, 377 | `runner_a` is a stateful callable; no signature beyond the runner contract | `class RunnerA` (an instance is runner_a) with keyword ctor incl. injection `supervise`, `disk_sample`, `clock` (needed for v4 362 "가짜 supervise"); methods `__call__`, `planned_tasks`, `record` |
| A4 | 100 | StopRule_A signature shows `deadline_rel=remaining` with no default | `__init__(self, wave_id, task_unit, maxfev, n_workers=4, unit_limit_s=900, *, deadline_rel)` — keyword-only required (fail-closed); ctor args kept as same-name attributes |
| A5 | 130–131 | only `load_store_a` is named | publish function `publish_store_a(out_dir, store, *, integrity)`; returns {ok, path, sha256, bytes, error}, never raises; execute_a must call the module global once in finally (T09/T13 spy on it) |
| A6 | 99 | "remaining ≤ 60 s → NOT_STARTED + reason" — silent on global_stop | return the reason (`단계 경계 — 남은 측정 시간…`) as global_stop and make it the persistent stop (like monitor 275–276); line written with supervise_called false |
| A7 | 117–118 | first-reason text format | `"runner_a 사후 검사 — P# …"` (≤400 chars); tests assert `startswith("runner_a 사후 검사 — P1/P2/P5/P6")` |
| A8 | 191–193 | "루프 안의 닫힘과 t_end 판정이 어긋나면 UNDETERMINED" vs fake supervise that never runs the rule | absence of in-loop observation is NOT a mismatch (documented in RunnerA docstring) |
| A9 | 176–178, 113 | termination outside the three; malformed solver_error | N5: unknown termination → format_error; solver_error always excluded from samples, but `format_ok` False when n_eval is not a non-bool int ≥ 0 (P4 uses it) |
| A10 | 381 | "본문 sha 불일치" | request bytes changed after approval (arg sha = block sha = original) — separate case from "요청서 sha 불일치" (arg ≠ file) |
| A11 | 381 | "정리 미완 · supervisor 원근거 누락 → 유효성 false" under a launcher test | interpreted as run-a validity (§5-1 339–342): RunnerA P1 (alive>0) / P2 (missing return key) → `validity_a` false; tested in T14 (param test) |
| A12 | 209, 533 | v3 draft file names; phase_a slice / call count "외곽 v3 에서 … 정하고 T15 로 대조" | names `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt`; step name `07_phase_a`; T15 asserts only coverage `slice_s × MAX_CALLS["phase_a"] ≥ 28,800 + start_wait`; `MAX_CALLS["phase_a"]` deliberately absent at b0 |
| A13 | 209, 382 | "E 단계 동작 불변" | T15 loads the frozen v2 drafts and requires equality on the same fixture (judge dict, end-writer step_row, outer names / allowance / slice) |
| A14 | 209–210, 352–356 | judge v3 phase_a items | item ids `J3.PHASE_A_ITEMS` (14, one per §5-2 clause); empty-fixture test + unit tests of handoff_list / final_measure (⑤) / section_unchanged |
| A15 | 124–125 | record file name set fixed at c | tests use only v4-named files (STORE_A.json, SUPERVISOR_A.jsonl, END_RECORD.json, COUNTS.json) plus `PLAN_A.json` (my name for plan-a output; v4 93 does not name it) |
| A16 | 196, 299 | LIMITS_A: only rss 4 GiB · disk_new 1 GiB · disk_free 5 GiB · grace 20 s are in v4; rss_gap / disk_gap values are not | skeleton LIMITS_A holds only the four; c adds the rest; tests read the constant at runtime (T14 asserts run-a and launcher copies are equal) |
| A17 | 299–300, 318–319 | binding-block `inputs` name set (E3a evidence is a folder) | `L.measure_inputs(...)` / `c4a.input_binding_a(files, expected)` are generic; exact names fixed at c; T14 builds the block with measure_inputs and anchors that all six input kinds' sha are present |
| A18 | 278, 292 | run-a CLI beyond named flags | tests pin only v4-named flags (`--sources`, `--sources-sha256`, `--execution-request`, `--execution-request-sha256`, `--approval-section`) + `run-a`, `--out <ev>/run`, `--evidence`; others in docstring |
| A19 | 295, 311 | §N slicing details; meaning of block `execution_request.path` | title line = line starting `## §N ` (exactly one); ends before next line starting `## §`; block path relative to bms-balancing (example "docs/<…>.md") |
| A20 | 168–170 | WARNINGS.json cap/overflow semantics | first-seen order, ≤ 50 kept, `keys_overflow` = keys not kept; test fixture is neutral between "distinct" and "occurrence" readings |
| A21 | 177, 182 | no stop-reason strings for format error / cost given except the quoted "비용 표본 형식 오류 — task …" | format: `"비용 표본 형식 오류 — task <id>"` (v4 177 text); cost: `"비용 중단 — "` (E precedent reil_c4e_run.py 80); unit: v4 188–190 phrases verbatim |
| A22 | 135–143 | `_WarnBox` storage attribute names / how to make "보관 객체 개수" checkable | `__slots__ = (counts, n_total, n_overflow, n_truncated, unknown_option)` + `fields()`; T11 asserts the slots and no `__dict__`, no byte-total assertion |
| A23 | 292, 202 | both run-a and launcher_a must check approval, but launcher_a is stdlib-only (v6 form) | two implementations: `c4a.check_approval_a` (raises C4AStop) and `L.approval_problems` (problems list); constants duplicated; T14 asserts the constant sets are equal |
| A24 | 339–342 | validity input structure | `validity_a(*, pre, integrity, counts, store_publish, records, runner, timing)`; reasons prefixed "사전 대조/ROW_INTEGRITY_A/COUNTS/STORE_A/기록/runner_a/D_clean" |
| A25 | 345–350 | handoff function | run-a `handoff_a(*, valid, integrity, store, arrays, runner)` → {units, excluded}; judge `handoff_list(valid, units)` |
| A26 | 385 | T18 prep over D_prep — validity not specified | test asserts only wave 0 / supervise 0 / END_RECORD `prep_exceeded` true / `waves` 0 (no validity assertion) |
| A27 | 293 ("시작 전 거부 · fail-closed") | refusal exception not named | `C4AStop(Exception)` in run-a for all pre-start refusals (tests never catch broader types) |

## 5. Findings / things that cannot be shown within b0 rules

- F1 (relevant to c and the reviewer): `reil_c4_arrays_20261013/ARRAYS.json` records `c6_manifest_sha256 = 4f120948…` (old seal). The env
  correction binds C4-A to the new seal `44e7900e…`. npy entries are identical in both seal MANIFESTs, but `e3a.check_arrays(…, manifest_sha256=44e7900e…)`
  would fail its ARRAYS.json c6 check. `check_arrays_a`'s contract therefore matches npy bytes directly to the new C6 MANIFEST and only records the
  ARRAYS.json c6 field. (Found by reading ARRAYS.json and comparing the two MANIFESTs — see 6.)
- Collectability, RED behaviour and GREEN feasibility were NOT executed (rules forbid pytest/import). Evidence I have: AST parse OK for all 7 files;
  grep cross-checks (attributes exist; each raise message = its qualname; test-function set == EXPECT set; docstring markers == EXPECT). b1's
  collection is the first real check.
- Contracts the c implementer must honour for the tests to pass (all written in skeleton docstrings): RunnerA passes `t0`, `limits`,
  `stop_rule`, `n_workers`, `out_roots`, `free_path` as keywords to supervise; execute_a calls the module global `publish_store_a` once and
  takes t_run0 from its first `clock()`; launch_a routes probe + git only through `run`, cleanup only through `killpg/proc/read`, meta keys
  `launched/precheck_ok/precheck_problems/argv/request/check4/stage/handoff_allowed`; pycache dir `work/pycache/<STEP_NAME>`.
- Target tests read real files (allowed by v4 362 / 368): `evidence/reil_p0_20261006/P0_RESULT.json`, `reil_c4_arrays_20261013/*` (npy copied
  into tmp in T04), and the frozen v2 drafts in docs (T15). T14's ④ test writes 5 MiB into tmp. Drafts are loaded with SourceFileLoader, so the
  run must keep `-B` / PYTHONDONTWRITEBYTECODE (else a `docs/__pycache__` would appear — same pattern as existing test_reil_c4e1_runner.py).
- T11's `_run_local` tests monkeypatch `scipy.optimize.minimize` to a fake (K1 = 0), like the existing 0b2 regression tests; the counter
  must tolerate that (it already must for 0b2).

## 6. Rule-compliance disclosures

- No pytest, no repo-module import, no repo script, no venv/pip, no git add/commit/push.
- Python runs other than AST parsing (two, both disclosed): (1) one `python3 -I -c` stdlib-only JSON read of three data files
  (`reil_c4_arrays_20261013/ARRAYS.json`, `reil_c6_rebuild_20261013/MANIFEST.json`, `reil_c6_rebuild_20261124/MANIFEST.json`) to compare seals —
  no repo module, no execution of repo code; (2) an accidental empty `python3 -` heredoc (no code). Everything else: sha256sum, grep, awk, jq.
