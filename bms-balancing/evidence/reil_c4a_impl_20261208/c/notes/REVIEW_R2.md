# REVIEW_R2 — independent static review of `bms-balancing/scripts/reil_c4a_run.py` (runner / rule / execute scope)

- Target bytes: HEAD = working tree, sha256 `33095683899d718547b21f710eb87172d8359da6a120aad47b857ff491f675a7` (1,922 lines). Skeleton baseline `7706d58`.
- Scope: `StopRule_A` · `RunnerA` (`__init__` / `__call__` / `_supervised` P1–P6 / `_not_started` / `_p5` / `_write_line` / `_count_lines` / `planned_tasks` / `record`) · `execute_a` · `_finish_a` · `deadlines_a` · the private helpers they use (`_judgment`, `_p4_items`, `_describe`, `_first_fail`, `_resources`, `_wave_identity`, `_plain`, `_dumpb`, `_names`, `_worst`, `_stderr_bytes`, `_identity_changed`). `publish_store_a` was traced as it is called from `_finish_a`.
- Method: read only. No pytest run, no import or exec of repo modules. I used AST-only checks with the system python, plus `/usr/bin/python3.11 -I` `compile(..., PyCF_ONLY_AST)` (a parse, not an exec). Stdlib one-liners covered `math.isfinite` on a huge int and the code-point comparison of literals.
- I did not read the implementer notes (`IMPL_*_NOTES.md`). Evidence read: `b2/run.json`, which records the GREEN interpreter (sealed venv `pyvenv.cfg` → Python **3.11.18**), and the counter's `alias_audit`.

## Verdict

**I found no WOULD_FAIL_GREEN in this scope.** Confidence is high (about 90%). Every target test listed below was traced line by line: `hb.stage_a` → `RunnerA.__call__` → fake supervise → P1–P6 → HB → `execute_a` / `_finish_a`. Every assert holds, and no unexpected exception escapes.

The remaining 10% covers things that cannot be ruled out by reading alone: interpreter or environment differences, and how the counter plugin behaves at run time.

Supporting checks:
- The file parses under Python 3.11 (the GREEN venv). So does the test file.
- An approximate AST undefined-name check found nothing. Its only hits were the `fails` / `wave` closure variables of `_supervised.fail`.
- Every `h.*`, `hb.*` and `mon.*` attribute that is used exists in those modules.
- `hb.HStop is h.HStop` (hb.py:36), so `execute_a`'s `except HStop` catches HB's stop.
- Every prefix and substring the tests assert matches the code code-point for code-point, U+2014 em dash included. I extracted the pieces from both ASTs, and the f-string unit reasons were rendered with `lim=900` → `"900"`.

## Findings (most severe first)

| # | Severity | file:line | Scenario |
|---|---|---|---|
| F1 | SPEC_DEVIATION (low likelihood) | `reil_c4a_run.py:1170-1185` (P6 re-measures only) · `:900-909` (`_resources` only summarises samples) · `validity_a` `:1432-1457` | Spec v4 §5-1 (l.341) requires "용량 확인 ①–⑤ 초과 0" for validity, and the I3 table (l.157-165) says "어느 단계의 초과든 C4-B 인계 0". Check ① is the supervise in-wave disk sample, and nothing folds it into validity or handoff. Scenario: during a wave, free space dips below `disk_free` (5 GiB) because another process writes to the disk. Supervise then returns `global_stop = "디스크 표본: … 여유 … (하한 …)"`. If free space has recovered by the time P6 re-measures, P6 passes, `RunnerA.record()["ok"]` stays True, `validity_a` can return valid True, and `handoff_a` can hand over the units of earlier waves. (`disk_new` can only grow, so in practice only `disk_free` can recover.) Possible fix: treat any `samples["disk"]` value over the limits (or a supervise `global_stop` from the disk sample) as a P6 failure. No target test exercises this. |
| F2 | SPEC_DEVIATION / NIT | `StopRule_A.__call__ :843` (`_ticks` = 9-field summary) · `record :848-855` · `_finish_a` RULE_A `:1764-1765` | Spec I4 (l.198) says "규칙의 모든 판정 입력 · 사유는 RULE_A.json 에 남긴다 (P4 · P5 의 판정도 wave 별로 함께)". The implementation keeps only a per-tick summary: now_rel, counts, c_median, n_remaining, projection and reason kind. It does not keep the inputs the unit and cost rules used (per-task `started`, wall, n_eval as seen at that tick). RULE_A `units` is one flat `{unit: {p4_ok, p5}}`, not grouped by wave; only `post_checks` carry `wave`. The final judgments can still be traced, but "all inputs" is not literally met. No test impact. |
| F3 | NIT | `_supervised :1193-1197` vs `_not_started :1052-1055` · `record :1228-1229` | When the SUPERVISOR line write fails in a **supervised** wave, it is recorded as a `P2 supervisor_line` post_check. It is not appended to `_line_errors`, so `END_RECORD.runner.problems` shows only "P2 실패 N 건" and the line-count mismatch, without the error text. The text is in RULE_A `post_checks` and OPERATION `waves[].line_error`. The not-started path does append to `_line_errors`. Spec l.111 says "그 쓰기의 실패는 END_RECORD 에". Validity is still false either way (fail-closed). |
| F4 | NIT (contract hardening) | `_finite :169-170` · `_wall_ok :324-326` · `_unit_tick :790` · `_p4_items :878` | StopRule_A's docstring says it "never raises". But `math.isfinite(10**400)` raises `OverflowError` (checked with stdlib). If a done row had a huge **int** wall, `_unit_tick` would raise once a unit is all-done and past 900 s; `mon.apply_rule` would turn that into a structural stop ("구조 오류: OverflowError (ours · stop_rule)") instead of a string format reason. `h.cost_sample_judgment` explicitly guards this case (h.py:1116-1119), so the two are inconsistent. This cannot be reached from real H rows (wall = `t_end − t_start` is a float) and no test reaches it. |
| F5 | RISK (low) | `_write_line :1003` · `_dumpb :231-233` · `_plain` docstring `:213-215` | SUPERVISOR_A.jsonl, STORE_A, ROWS_A and RULE_A are written with `allow_nan=True`, so they can contain bare `NaN` / `Infinity` tokens. For example, T17 writes `"wall": NaN` inside a post_check. Python `json.loads` (used by tests, `load_store_a` and the judge v3 draft's `jload`) accepts these, but a strict or non-Python JSON reader would reject the file. This matches the `mon._dump` precedent. |
| F6 | NIT | `publish_store_a :1411` | The exclusive publish uses `os.link(tmp, target)`. On a filesystem without hard links the publish always fails, so validity is false. That is fail-closed, not silent. `tmp_path` and local ext4/overlay filesystems are fine. |
| F7 | NIT | `_supervised :1140-1141` · hb.py `_group :1048-1053` | P3 flags an unplanned `task_id` once even when it appears several times; the repeat count is not recorded. Because rows go back to HB unmodified (as the spec requires), an unplanned row then raises `KeyError` in `hb._group`. That route ends through `execute_a`'s exception path: the line is written, the persistent stop is set, and validity is false (fail-closed). It cannot happen with the real `mon.supervise` (`_states` 193-212). |
| F8 | NIT (stricter than the spec text) | `_p4_items :891-893` | P4 also fails a COMPLETED row whose `t_start_rel` is missing or not finite. The spec P4 row states only `t_start_rel ≤ t_start − t0`. This is consistent with P5 needing the start time, and it is conservative. |
| F9 | NIT | `_finish_a :1722-1724` · `execute_a :1847` | `prep_exceeded` has no reason of its own in `validity_a`. A zero-wave run becomes invalid only indirectly, through COUNTS (`plan_units_missing_from_store` → `unaccounted_units`). That holds only because `prep["units"]` is never empty. §5-1 does not list D_prep explicitly, so this is an observation, not a deviation. |
| F10 | NIT | `_wave_identity :864` · RunnerA docstring `:951-955` | The b0 contract named the wave-identity key `"workers"`. It is now `"worker_assignment"`, to avoid colliding with SUPERVISOR_KEYS `"workers"`, and the docstring was amended. No test or judge-draft key depends on it; the judge reads `supervise_called` · `owned_alive_after` · `drain_ok` · `post_checks` · `units`. |

## Checklist items (requested)

- **Clock calls.** `RunnerA.__call__` makes 1 call (now), plus 1 (`t_ret`) after a normal supervise return. `execute_a` makes 1 (`t_run0`), plus 1 (`t_rec0`) unless `prep_exceeded`, plus 1 in `finally` only on the exception path. `_finish_a` makes 1 (the D_rec check before publishing), then `final_record` fr1 makes one call per part (≤ 9) plus 1 snapshot, and fr2 makes 1 + 1. `_Clock` is static and the T18 lambdas key on the number of files written, so no test depends on the call count. The file-keyed lambdas see the expected order: the publish check at 0 files, then the part checks at 1, 2, … files.
- **SUPERVISOR_A lines.** There is exactly one per runner_a call: supervised, not-started (persistent or remaining ≤ 60) and supervise-exception all write one. `_count_lines` re-reads and counts JSON objects. `record().supervisor_lines == calls` is enforced.
- **Persistent stop strings.** `REMAINING_REASON …` (`_not_started :1044`), `PERSISTENT_PREFIX + stop` (`:1042`; global_stop = the bare stop), and `POST_PREFIX + "<P#> <name> — <item> …" · wave N 실패 K 건` truncated to 400 characters (`:1189`). A supervise `global_stop` string is kept verbatim (not truncated).
- **First reason.** If supervise returned a non-empty `global_stop` string, that is the first reason. Otherwise it is the first failure by P-order and then insertion order (`_first_fail :912-914`). All failures are kept individually in `post_checks` (not merged), with keys {wave, check, task_id, unit, value{item, …}}.
- **P5 boundary.** `span > unit_limit_s` gives EXCEEDED (900.5 → EXCEEDED; ≤ 900 → WITHIN). INCOMPLETE takes precedence. UNDETERMINED covers missing time evidence, a unit closed in the loop but EXCEEDED by `t_end`, and a loop lower bound over 900 that `t_end` puts WITHIN.
- **P6.** `new > disk_new` or `free < disk_free`, both strict, matching the monitor's comparisons. It calls the injected `disk_sample(out_roots, free_path)` positionally.
- **RECORD_INCOMPLETE.** The STORE_A publish is gated by `clock() ≤ D_rec`. Each part is gated by `final_record`'s `clock() − 0 > D_rec`, the same boundary. Files already written keep their sha. END_RECORD is written only if all 9 parts were written and there is no "time" violation.
- **publish_store_a.** It is resolved through the module global at call time, so the tests' monkeypatched `_Spy` sees exactly one call per `execute_a` (T09, T13).
- **Counter-blocked calls on tested paths: none.** `supervise` and `disk_sample` are always injected; `mon.supervise` and `mon.disk_sample` are bound late and never reached. `mon.final_record` → `output_bytes` uses only rglob and stat. `_stderr_bytes` uses `os.fstat(2)` (the pytest capture file, a regular file). There is no Popen, kill, multiprocessing, git, minimize or Excel reader. The alias audit has nothing to find: the only defaults are `time.monotonic` and `None`.
- **apply_rule.** No StopRule_A exception occurs on any T12 input, so `ev["structural"]` stays `[]`.

## Tests traced (one-line verdicts)

| nodeid (tests/test_reil_c4a.py) | verdict |
|---|---|
| `test_t09_a_wave_1_global_stop_publishes_store_a_once_with_no_rho_entry_and_one_supervisor_line` | PASS — 1 runner call, `sup_stop=STOP` → persistent. HB classifies rho as `RHO_PRECONDITION` ("앞 파 전역 중지 (STOP)"). HStop is caught, spy.n = 1, 1 line, END sha = STORE_A sha. COUNTS: (3, 2, {RHO_PRECONDITION: 1}), run_states {NOT_STARTED: 256}, identities both True. |
| `test_t10_a_stop_inside_a_rho_wave_leaves_the_later_rho_unrun_and_every_wave_measures_to_the_same_deadline` | PASS — t0 [100, 150], measure [9900, 9850], `limits − measure == LIMITS_A`, `stop_rule.deadline_rel == measure`. Wave 1 has no P failures (P4 rel 1.0 ≤ 1.5, wall exact), so rho runs. 2 lines. |
| `test_t10_a_wave_with_at_most_60_s_left_is_not_started` | PASS — remaining 60.0 ≤ 60 → not started, `REMAINING_REASON…` used as both global_stop and interrupt_reason. Lines [True, False]. Control case 939.5 → measure 60.5. |
| `test_t10_live_workers_or_a_failed_drain_with_no_global_stop_become_a_persistent_string_stop[owned_alive_after_1]` | PASS — the P1 string stop, the direct re-call uses supervise 0 times and returns `PERSISTENT_PREFIX` rows, calls = lines = 2, ok False, validity reason starts with "runner_a". |
| `…[drain_ok_false]` | PASS — same, with the P1 `drain_ok` item. |
| `test_t12_a_malformed_normal_return_row_is_a_string_reason_not_a_structural_error[nan_wall]` | PASS — `"비용 표본 형식 오류 — task 0: …"`, `ev["structural"] == []`. |
| `…[negative_wall]` · `…[bool_n_eval]` · `…[zero_n_eval]` | PASS ×3 — same path (`cost_sample_judgment` format_error). |
| `test_t12_eligible_7_does_not_judge_and_8_does` | PASS — 7 → None; 8 → projection 2148 > 1000 → "비용 중단 — …". |
| `test_t12_the_upper_median_and_the_strict_comparison_decide_the_cost_stop` | PASS — c = 5/1024; 990 + 8192·(5/1024)/4 = 1000.0 exactly → not >; 991 → 1001 > 1000. |
| `test_t12_zero_evaluation_solver_error_rows_are_not_cost_samples` | PASS — 4 excluded, n_rem 8, same 1000.0 / 1001 boundary; 7 eligible + 1 solver_error → None. |
| `test_t12_a_unit_past_900_s_in_progress_is_a_reason_and_its_origin_is_the_snapshot_start` | PASS — 899.5 → None; 900.5 → "unit J_V|A0|9 900 s 초과 (진행 중)". |
| `test_t12_late_completion_is_judged_by_the_tick_that_first_observes_it` | PASS — 899.8 → None; 900.8 → lower bound 900.5 → "(완료 하한)"; new rule at 900.3 → bound 899.9 → "미확인 (완료 관측 지연)". |
| `test_t12_a_unit_closed_when_its_last_completion_is_seen_by_900_s_is_not_examined_again` | PASS — closed at 899.95; the 5000 tick skips it; `closed_units` contains U; a fresh rule at 5000 → "미확인". |
| `test_t13_end_record_carries_the_published_sha_and_a_failed_publish_is_attempted_once` | PASS — ok run: spy 1, END sha matches. Bad run: `os.link` → FileExistsError, the file is untouched, spy 2, END `store_publish.ok` False with an error, validity reason "STORE_A — …". |
| `test_t14_cleanup_left_over_or_missing_supervisor_evidence_makes_the_run_invalid[final_wave_alive]` | PASS — "runner_a 사후 검사 — P1 …", 1 line, ok False. |
| `…[missing_exitcodes]` · `…[missing_samples]` | PASS ×2 — the P2 `missing_key` reason (`_resources(None)` is safe); 1 line; invalid. |
| `test_t17_bad_rows_from_the_final_drain_keep_the_first_reason_and_each_error_is_kept` | PASS — first reason = DEADLINE_STOP. P4 failures on tasks 1–4 (format / format+wall / t_end / wall), P5 UNDETERMINED. Rows are unmodified (NaN kept, t_end absent); the NaN round-trips through `json.loads`. p4_ok False; the re-call is not started; handoff excludes the unit; invalid. |
| `test_t17_a_zero_evaluation_solver_error_row_is_not_a_row_error` | PASS — `excluded_solver_error` with format_ok True → no failures; WITHIN; integrity ok; handoff [U]. |
| `test_t17_a_last_completion_at_900_5_s_by_t_end_is_exceeded_and_stops_without_touching_validity` | PASS — span 900.5 → EXCEEDED, the "P5" string stop is persistent, `record.ok` True, handoff excludes with "P5 EXCEEDED_900", validity True. |
| `test_t17_a_completed_row_without_t_end_is_undetermined_and_makes_the_run_invalid` | PASS — P4 t_end → time_ok False → UNDETERMINED → ok False. |
| `test_t17_capacity_over_the_limit_when_remeasured_after_return_stops_and_invalidates` | PASS — disk called with ([tmp], tmp); "…P6…"; persistent; invalid. |
| `test_t17_with_no_global_stop_the_first_failure_in_p1_to_p6_order_is_the_reason_and_later_checks_still_run` | PASS — failures [P1, P6]; the reason is P1, ≤ 400 characters. |
| `test_t18_the_absolute_deadlines_are_made_once_from_their_origins` | PASS — exact float sums. |
| `test_t18_preparation_past_d_prep_starts_no_wave_and_only_records` | PASS — 900.5 > 900 → 0 calls, no SUPERVISOR file, END `prep_exceeded` true, waves 0, `t_run0` 900.5, D_prep 900.0. |
| `test_t18_the_last_wave_returning_after_d_clean_makes_the_run_invalid` | PASS — `t_rec0` 26415 > D_clean 26410 → "D_clean — …"; END deadlines as asserted. |
| `test_t18_the_record_window_runs_from_t_rec0_to_d_rec_not_t_rec0_plus_900_s` | PASS — the clock switches to 1110 after the STORE_A publish; 1110 ≤ D_rec 27410, so all 10 records are written. COMPLETE, and every validity component is True (pre, integrity, COUNTS, publish, file set, runner, D_clean). |
| `test_t18_a_write_that_would_start_after_d_rec_is_not_started_and_files_already_written_keep_their_sha` | PASS — only STORE_A + HEADER are written; the IDENTITY check sees 27411 > 27410 and stops; RECORD_INCOMPLETE; the file shas match; invalid. |

Also traced, outside the strict list: `test_t13_store_a_round_trips_and_is_published_exclusively` and `test_t13_a_write_failure_is_not_retried_and_makes_the_run_invalid`, which call `publish_store_a` directly. Both PASS.

---

## Delta review — fix batch R (`406f013` → `4ed91ae`)

- **Bytes.** Pre-fix `406f013` = `33095683…`, the bytes reviewed above (`da39db3` is identical). Final `4ed91ae` = `f1da24423d7e…` = the working tree; HEAD `e82456a` touches only the launcher. Between `406f013` and `4ed91ae` the tests, `h`, `hb` and `monitor` are unchanged (`diff --stat`: judge draft, launcher, run.py only).
- **Static checks on the final bytes** (AST only):
  - It parses under `/usr/bin/python3.11`.
  - The approximate undefined-name check finds nothing in scope. Its only hits are function-local imports: `L` in `seal_sources_a` and `np` in `_load_inputs_a`, both unchanged.
  - All `h.` / `hb.` / `mon.` attributes resolve.
  - Function defaults are only constants and `time.monotonic`.

### Delta verdict

No WOULD_FAIL_GREEN. All 28 in-scope target nodeids were re-traced against `f1da2442…` and still PASS, with the same outcomes as before.

Status of the earlier findings:
- **F1 resolved** (R-B).
- **F3 resolved** (R-E).
- **F4 resolved** (R-D).
- **F2 partly resolved** (R-C): P4 and P5 judgments are now kept per wave, but per-tick rule inputs are still only summarised.
- F5–F10 are not touched by the batch.

### Re-trace notes (what changed on tested paths)

**The ① scan never fires in any test.**
- `_check1_disk` runs on every supervised wave (`:1244-1246`).
- The fake returns `samples {"rss": [], "disk": []}`, so `disk` is `[]`, `samples_over` is 0 and `first_over` is None.
- In the `missing_samples` case, `res_d.get("samples")` is None, so `s` is `{}` and `disk` is `[]`. Nothing raises.
- `by_reason`: `sup_stop` is always None, STOP ("가짜 감시 중지 (시험)") or DEADLINE_STOP ("단계 경계 — …"). None of these starts with "디스크 표본:".

So no test gets a P6 ① entry, and the failure lists are exactly the pre-fix ones:

| Test | Failure list |
|---|---|
| T10 #3 / T14 `final_wave_alive` | `[P1]` |
| T14 `missing_*` | `[P2]` |
| T17 bad rows | P4 on tasks 1–4 (format · format+wall · t_end · wall), plus P5 UNDETERMINED |
| T17 EXCEEDED | `[P5]` |
| T17 capacity | `[P6 disk_new]` |
| T17 first-in-order | `[P1, P6 disk_new]` |
| T17 zero-eval · T09 (first reason = STOP) · T10 #1–2 · T13 · T18 | `[]` |

**Validity assertions that expect True still hold.**
- Line 1500 (T17 EXCEEDED): problems are `[]`, so ok is True and validity is True.
- Line 1595 (T18 record window): every component is True. Check ② uses `_disk_ok` and there is no ① entry.
- T17 zero-eval's `post_checks == []` holds.

**StopRule_A behaves the same on every T12 input.**
- `__call__` now delegates to `_tick`, which is the old body plus a `_finite(now)` guard (`:850-851`).
- Every T12 `now_rel` is a finite float, and no T12 input raises (traced before), so the new except branch is never taken.
- Return values and the order of reasons are unchanged, and `ev["structural"] == []` still holds.
- `record()` gains `"errors": []`; the tests read only `closed_units`.

**Helpers are unchanged in output.** `_finite`, `_n3` and `_describe` give the same results for normal inputs; they are only wrapped in try.

**Clock calls and record writes are unchanged.**
- The batch adds no `clock()` call; the diff touches `clock` only in `run_a`'s re-indented call.
- `RECORD_FILES_A`, the expected file set and the write order are unchanged, so the T18 file-count lambdas see the same sequence.
- T18 write-after-D_rec still leaves exactly STORE_A and HEADER.

**END_RECORD keys the tests read are unchanged** (`store_publish`, `prep_exceeded`, `waves`, `deadlines`). New keys, none of which any test reads:
- `END.runner.line_errors` and `END.runner.supervise_errors`: `rec` always carries these keys, including after `dict(rec, ok=False, …)`.
- IDENTITY approval fields: the test header has no `"approval"`, so they are None.
- `RULE_A.waves` (= `record()["wave_rules"]`): serialisable by `_plain`, and `_plain` copies every container, so there are no shared-reference cycles.

### (2) The ① sample scan against the monitor format and the spec

The scan is correct.

**Format and threshold match the monitor.**
- Real samples are `disk_w.samples`, a list of `{"t_before","t_after","latency","value","error","gap_since_valid"}` (monitor 59-60).
- `value` is `disk_fn(out_roots)` → `mon.disk_sample`, which returns `(output_bytes, disk_usage.free)` as two ints. On an error it is None and `error` is set; the scan skips those.
- The threshold `d[0] > disk_new or d[1] < disk_free` is exactly monitor 328: same strictness, and the same `limits` dict that was passed to supervise.

**Going "one step further" is right.**
- When `observe` returns a gap reason (e.g. "디스크 늦은 성공 표본 — …"), the monitor never threshold-checks that sample, because line 328 runs only when reason is None.
- An over-limit value there is still a ① exceedance under §5-1 ("용량 확인 ①–⑤ 초과 0") and the I3 table ("어느 단계의 초과든 C4-B 인계 0").
- There can be no false positives: an over-limit sample is the ① condition by definition.

**The `by_reason` head matches only the exceedance reason.**
- `"디스크 표본:"` matches only monitor 329.
- The gap reason "디스크 표본 없음 — …" (monitor 70, kind "표본 없음") has a space where 329 has a colon, so it is correctly not matched; it is a freshness gap, not an exceedance.
- Monitor 331 starts with "단계 경계".

**The effect matches the spec.** A ① hit adds a P6 entry, so `record()["ok"]` is False, validity fails with "runner_a — P6 실패", and `handoff_a` returns no units. The first reason stays supervise's string, and the persistent stop is already set from `sup_stop`.

### (3) Call-counter and alias-audit risk

There is no new risk.
- `_check1_disk`, `_where` and the StopRule_A wrapper are pure Python: no imports, and no calls into subprocess, `os.kill`, multiprocessing, scipy, pymoo or Excel readers.
- The new globals are string constants, and there are no new function defaults.
- The new `except Exception` wrappers (836, 839, 986, 1988 and the ones in `prepare_a`) cannot swallow the counter's `CallBlocked`, which derives from `BaseException` (`c4a_callcount.py:167`).
- The existing `except BaseException` sites (1157, 1965) re-raise.

### New observations (none affects a test)

| # | Severity | Where | Note |
|---|---|---|---|
| D1 | NIT | `_check1_disk :954-970` | A sample whose value is malformed or non-finite is skipped (`continue`), so check ① fails open on such values, while P6 ② fails closed on a malformed re-measure (`sample_form`). The real monitor cannot produce this (its values are int tuples, or None with `error` set); only a fake or replaced supervise could. Option: count a malformed non-None value as a P6 ① form failure. |
| D2 | NIT (design choice, no regression) | `StopRule_A.__call__ :832-845` | Exceptions inside the rule now come back as a plain reason "StopRule_A 내부 예외 — …". They no longer appear in supervise's `structural` list. As before the batch, they do not affect `RunnerA.record()["ok"]` or validity. The only traces are the global_stop text and RULE_A `waves[].stop_rule.errors`. If a crashed rule (our own code) should make the run invalid, add `rule._errors` to `problems`. |
| D3 | NIT | `_tick` | If `_tick` raises after partially updating state (`_judged`, `_closed`, `_unit_kinds`), that state stays. P5 may then report UNDETERMINED, which is the conservative direction. |
| D4 | NIT (what remains of F2) | `_ticks :885` | RULE_A's per-tick entries are still the 9-field summary; per-task rule inputs at each tick are not kept. The per-wave P4/P5 part of F2 is now met. |

### Delta 2 — the coordinator's D2 edit (uncommitted working tree vs `4ed91ae`, sha256 `90319a15ad36…`)

Verdict: D2 is closed, with no test impact. The file parses under Python 3.11.

- **What changed.** `git diff --stat` shows one file, +6 / −1, all inside `RunnerA.record()`: one docstring line, two comment lines and three code lines (`:1316-1318`). The new code collects `rule_errs` and adds the problem "StopRule_A 내부 예외 N 회 — <first>", cut to 400 characters. Nothing else changed.
- **(1) Every entry in `self._rules` carries an `"errors"` list.** `self._rules` is appended to in only two places: `:1163` (supervise-exception path) and `:1280` (normal return). Both append `rule_rec = rule.record()` (`:1162`, `:1279`), where `rule` is the `StopRule_A` built at `:1151`. `StopRule_A.record()` always includes `"errors": list(self._errors)` (`:897`); `_errors` starts as `[]` (`:782`) and grows only in the except branch of `__call__`. `_not_started` creates no rule and does not touch `_rules`.
- **(2) No target test can see a different result.** The only test use of `stop_rule` is line 563, which does an isinstance check and reads one attribute. `FakeSupervise` never calls it, so every RunnerA in the tests ends with `rule._errors == []` and `rule_errs == []`. `ok`, `problems` and validity are therefore unchanged. T12 calls StopRule_A directly and never goes through `RunnerA.record()`. `test_reil_c4a.py` is the only test file that uses RunnerA.
