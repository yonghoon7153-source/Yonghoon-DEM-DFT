# IMPL_R — REIL C4-A stage c · `scripts/reil_c4a_run.py` (all 28 skeleton bodies) · 2026-12-08

## 0. Identity of the delivered file

| item | value |
|---|---|
| path | `bms-balancing/scripts/reil_c4a_run.py` |
| sha256 | `33095683899d718547b21f710eb87172d8359da6a120aad47b857ff491f675a7` |
| size | 126,977 B · 1,922 lines |
| b0 skeleton it replaces | `a304d872…` (commit `204caea` / `2bfea7b`) |
| AST | OK with `/usr/bin/python3.11 -I` (`ast.parse(…, feature_version=(3, 11))`, 3.11.18) and with `python3` (3.13) |
| skeleton surface | AST compare vs b0: 31 qualnames (28 bodies + `C4AStop` + 2 classes) — **0 signature differences** (args · defaults · kw-only · returns). Only docstring touched: `RunnerA` (one appended sentence, see D5). |
| `NotImplementedError` | 0 occurrences (also not in prose) |
| constants | only `LIMITS_A` changed (+`rss_gap` 5.0 · `disk_gap` 15.0); every other b0 constant byte-identical (line diff). New constants are additive. |
| git | not staged / committed by me. Note: HEAD `406f013` ("WIP … 구현 진행 중") already holds these exact bytes — committed by someone else (coordinator), not by this agent. |

Execution disclosure (all non-repo-code): AST parse ×2; AST-only comparisons (signatures/docstrings vs b0 bytes from `git show 204caea:…`; an unbound-name sweep —
result: only `__file__`); stdlib-only JSON reads of `reil_c4_arrays_20261013/ARRAYS.json` + `MANIFEST.json`, `reil_c6_rebuild_20261124/MANIFEST.json` +
`COBYQA_OPTIONS.json`, `evidence/reil_p0_20261006/P0_RESULT.json`, `evidence/reil_c4e1_20261106/06_end.json`; read-only shell (grep · sed -n · wc · sha256sum · ls ·
awk · cat|head); `grep /proc/mounts` (root fs = ext4 → `os.link` supported); read-only `git show/log/status`. No pytest, no repo import, no venv, no installs.

## 1. Imports / sources

- Module-level imports: stdlib only (`argparse copy datetime hashlib json math os re stat struct sys time collections pathlib`) + the existing `h · hb · mon`.
  No numpy/matplotlib at import. No module global / default / class attribute binds a K-wrapped original (defaults are `time.monotonic` and constants).
- `SOURCES_A_RELPATHS` **unchanged** (launcher copy is identical — checked). Import graph: run-a → h · hb · mon → e3a · c5 → path-loaded reil_p0 · reil_c6_profile
  (the latter is launcher `EXTRA_EXECUTED`). `reil_c4e_run.py` is NOT imported.
- One lazy import: `seal_sources_a` does `from scripts import reil_c4a_launch as L` (FRAME constants' single source of truth; stdlib-only; only the
  `seal-sources-a` command — never on the run-a path, never in a target test). Reported here as the only extra import.
- `prepare_a` uses only lazy numpy (`_load_inputs_a`) and existing h/c5/e3a/p0 functions.

## 2. Target test → my functions → why every assertion holds

Helpers used by the tests (FakeSupervise · _sup · _done · _Clock · _runner · _prep · _store · _ctx) were traced as written in `tests/test_reil_c4a.py` 1–200.

| test (params) | functions exercised | why it passes |
|---|---|---|
| T01 plan_a | plan_a · gates_a · check_gates_a (+h.load_phase_a_arrays · h.phase_a_tasks) | P0 sha = fixed `3875e650…`; local MANIFEST sha = arg `861c33ac…`; 22 J_Vs gated (11 cells not accepted) → registered 77×128 = 9856, planned 9856−22×128 = 7040, util_imported False in rec and PLAN_A.json; plan_a_sha256 = sha of written bytes; `c5.load_util` never called; 2nd call: `out` exists → C4AStop before any read; wrong manifest sha → C4AStop before mkdir (plan2 absent). |
| T02 | gates_a · check_gates_a | keys `h.ROWS` ints, values = `h.endpoint_gate(V_first, V_last)` (same call as test); str keys → type check (before sort) → C4AStop; key 3 missing → set ≠ 0–10 → C4AStop; valid gates → None. |
| T03 sha mismatch ×6 | input_binding_a (`_binding_table`) | rows {"path","sha256","bytes","expected","ok"} with ok True/sha/bytes = expected; one appended byte → sha ≠ → C4AStop. |
| T03 missing | input_binding_a | name sets differ → C4AStop; unreadable file → OSError row → C4AStop; `bytes` 1 ≠ actual → C4AStop. |
| T04 | check_arrays_a | ① C6 MANIFEST sha = arg ② npy ↔ C6 entries ③ local MANIFEST sha = arg ④ name set + entries, ARRAYS.json npy_sha256 self-consistency → returns manifest_sha256 = fx.man_sha, c6_manifest_sha256 = fx.c6_sha; after npy + both local records rewritten: ② fails for both manifest args; c6 arg "0"*64 → ① fails. |
| T05 sources_a-{added,missing,changed,source_and_list} | load_sources_a | positive → returns exactly the list `files` entries; added/missing → ③ path set; changed → ⑤ bytes; source_and_list → new sha passes, old sha → ① (list sha first). `f.resolve() == base.resolve()/rel` holds (pytest tmp_path is resolved). |
| T06 | row_integrity_a · validity_a | clean: 128/128 rows, structural [] → validity True with plan_counts; after dup: tid6 2nd occurrence → "duplicate", tid5 → "missing" → ok False → validity reason "ROW_INTEGRITY_A — …". |
| T07 127/129 | row_integrity_a | A lacks ta[7] → "missing"; B holds ta[7] outside its plan → "unplanned"; n_rows (127, 129); ok False. |
| T07 x0/run_id | row_integrity_a | COMPLETED vs planned task: x0 float lists differ → "x0_mismatch" t[3]; run_id 99 ≠ 9 → "run_id_mismatch" t[9]. |
| T07 legit | row_integrity_a | NS/SI rows with str interrupt_reason, no `unit` → no error → legit_incomplete = t[100:]; COMPLETED `_done` rows pass every field check. |
| T07 C2 | row_integrity_a | `unit` compared first for planned rows: t[121] (NS) and t[5] (COMPLETED) → "unit_mismatch"; rows never mutated (store == before); t[122] legit. |
| T08 | counts_a · row_integrity_a · validity_a | empty store → identities {True, True}, not_run {}; after stage_a: not_run (planned order) = 4 categories with non-empty reasons; identities hold (by construction of plan_counts); integrity over `seen` → units {J_V\|A0\|2, J_D\|A0\|2} ok; validity True. |
| T09 | execute_a · RunnerA · publish_store_a · load_store_a · counts_a | 1 runner call → fake supervise (STOP) → 1 SUPERVISOR line; HB classifies rho NOT_RUN:RHO_PRECONDITION (reason contains STOP) and raises HStop (caught); finally → module-global `publish_store_a` once (spy 1); one global_stop event; END_RECORD.store_publish ok + sha of STORE_A bytes; COUNTS.json identities True, (3, 2, {RHO:1}), run_states {NOT_STARTED: 256}, global_stops [STOP]. |
| T10 rho-wave stop | RunnerA · StopRule_A | call 1: t0 100, measure 9900; plan advances clock → call 2: t0 150, measure 9850 (t0+measure = d_meas); limits − measure == LIMITS_A; stop_rule is StopRule_A with deadline_rel == measure; n_workers 4; out_roots [tmp]; free_path tmp; call 2 STOP → persistent → HB HStop, rho\|A0\|1 NOT_RUN; record calls == supervisor_lines == 2. |
| T10 ≤ 60 s | RunnerA | 2nd call remaining 1000−940 = 60.0 ≤ 60.0 → no supervise, NOT_STARTED rows + global_stop starting `REMAINING_REASON`; lines supervise_called [True, False]; clk 939.5 → measure 60.5 → supervise called. |
| T10 alive/drain ×2 | RunnerA · validity_a | P1 failure → first reason `POST_PREFIX + "P1 …"` returned & persistent; HB records it, rho NOT_RUN, HStop; direct re-call → supervise 0, interrupt_reason `"지속 전역 중지 — " + reason`, same global_stop; record ok False, persistent_stop == event reason, calls == lines == 2, supervise_calls 1, P1 in post_checks; validity "runner_a — …". |
| T11 aggregate | warnings_summary_a | first-seen order ("A_common" sorts first): 50 kept (A_common in 3 rows), 11 distinct overflow, value 61, rows_inexact 3 (r=1,3,5), truncated sum 15, total sum, reeval note, scope contains "행마다 저장된 키". |
| T12 malformed ×4 | StopRule_A via `mon.apply_rule` | final `h.cost_sample_judgment` → format_error (reason "비용 표본 형식 오류 — termination …"); my reason = `COST_FORMAT_PREFIX + "0: " + <h detail with the head stripped> + …` → startswith "비용 표본 형식 오류 — task 0"; no exception → ev["structural"] []. |
| T12 7 / 8 | StopRule_A | 7 eligible → no cost judgment, units close → None; 8 → c = 1.0, proj = 100 + 8·1024·1.0/4 = 2148 > 1000 → "비용 중단 — …". |
| T12 upper median | StopRule_A | c = k/1024 sorted, index ⌊8/2⌋=4 → 5/1024; n_rem 8 → proj = now + 10 exactly (binary-exact); 990 → 1000.0 not > 1000 → None; 991 → 1001 > 1000 → cost reason (cached judgments reused). |
| T12 zero-eval | StopRule_A | solver_error rows excluded (counted done) → n_rem 20−12 = 8 → same boundary; 7 eligible + 1 solver_error(n_eval 5) → None. |
| T12 unit past 900 | StopRule_A | first = snapshot start 100.0 (task 1 unstarted ignored); 999.5−100 = 899.5 → None; 900.5 > 900, not all done → contains "unit J_V\|A0\|9 900 s 초과 (진행 중)" (`{900:g}` → "900"). |
| T12 late completion | StopRule_A | (a) 899.8 not done → None; 900.8: all done, 900.8 > 0+900 → max(started+wall) = 1.0+899.5 = 900.5 > 900 → "(완료 하한)"; (b) fresh rule 900.3: lb 899.9 ≤ 900 → "900 s 미확인 (완료 관측 지연)". |
| T12 closed | StopRule_A | 899.95 ≤ 0+900 with all done → closed; 5000 → skipped → None; record()["closed_units"] ∋ U; fresh rule at 5000 → lb 801 ≤ 900 → "미확인". |
| T13 round trip | publish_store_a · load_store_a | tmp `STORE_A.json.<pid>.tmp` ("xb", fsync, re-read) → `os.link` → ok, sha/bytes of published bytes; JSON round trip equals `json.loads(json.dumps(...))` (str keys, lists); row_integrity equal; wrong sha → C4AStop; 2nd publish → FileExistsError → ok False, file unchanged, tmp unlinked. |
| T13 write failure | publish_store_a · validity_a | out_dir is a file → NotADirectoryError caught → {"ok": False, "sha256": None, "error": str}; file unchanged; validity "STORE_A — …". |
| T13 END_RECORD | execute_a | ok run: spy 1, END_RECORD sha = STORE_A bytes; bad run (pre-existing STORE_A.json): one attempt (spy 2 total), bytes untouched, END_RECORD.store_publish ok False + error, returned validity False with "STORE_A — …" (records/file set still COMPLETE). |
| T14 run-a approval | check_approval_a | §151 slice = bytes from the `## §151 ` line to the `## §152` line = `s151.encode()`; ledger/request sha; consumed variants (n_workers+1 · limits_a.disk_new=1 · inputs sha · times_s.measure=1.0) differ under `_canon` → C4AStop; §150 has no block → C4AStop; kind C4A_IMPLEMENTATION → C4AStop; launcher constants (LIMITS_A incl. gaps · TIMES_S · …) equal (checked in the launcher source). |
| T14 cleanup ×3 | RunnerA · validity_a | alive 1 → P1; missing exitcodes / samples → P2 "missing_key" (P1 clean) → reason prefix P1 / P2; record ok False; exactly 1 line; validity "runner_a — …". |
| T17 bad drain rows | RunnerA · row_integrity_a · handoff_a · validity_a | supervise stop DEADLINE_STOP kept verbatim; P4 items: row1 format (n_eval 0), row2 format + wall (NaN), row3 t_end, row4 wall (≠ t_end−t_start) — in record and in the last SUPERVISOR line; raw states returned unmodified (len 128); persistent; ok False; p4_ok False; 2nd call no supervise; handoff excludes U (integrity + P4); validity False. |
| T17 zero-eval solver_error | RunnerA · row_integrity_a · handoff_a | solver_error n_eval 0 → judgment format_ok True; no failures → global_stop None, post_checks [], persistent None, units[U] == {"p4_ok": True, "p5": "WITHIN_900"} (span 3.5−1.0); integrity ok; handoff [U]. |
| T17 900.5 s | RunnerA · handoff_a · validity_a | span = (t_end−t0)max 900.5 − t_start_rel min 0.0 > 900 → EXCEEDED_900 post_check → reason "runner_a 사후 검사 — P5 …"; ok True (EXCEEDED not counted); 2nd call blocked; handoff excluded with "P5 EXCEEDED_900"; validity True. |
| T17 no t_end | RunnerA · validity_a | P4 "t_end" + P5 UNDETERMINED (no time evidence) → ok False → validity "runner_a — …". |
| T17 capacity | RunnerA · validity_a | disk_sample((tmp,), tmp) → new = disk_new+1 → P6 → "runner_a 사후 검사 — P6 …"; persistent; ok False; 2nd call blocked; validity False. |
| T17 order | RunnerA | alive + disk over → P1 and P6 recorded in order; first reason P1, sliced to ≤ 400 chars. |
| T18 deadlines | deadlines_a | exact 4-key dict: 1900 · 27300 · 27900 · 28800. |
| T18 prep exceeded | execute_a | t_run0 900.5 > D_prep 900 → stage_a not called (RunnerA built, never called); END_RECORD prep_exceeded True, waves 0, deadlines; no SUPERVISOR file. |
| T18 D_clean | execute_a · validity_a | t_rec0 = clock after HB = 26415 > D_clean 26410 → reason "D_clean — …"; END_RECORD deadlines carry both. |
| T18 record window | execute_a | clock 110 until the first non-SUPERVISOR file, then 1110 ≤ D_rec 27410 → all files incl. END_RECORD → COMPLETE, valid; t_rec0 110; D_rec 27410. |
| T18 D_rec | execute_a | STORE_A.json then HEADER.json written; next check clock = D_rec+1 → `mon.final_record` stops (RECORD_INCOMPLETE), END_RECORD not attempted; record.files = {STORE_A.json, HEADER.json} with matching sha; validity False. |

T05 frame-*, T14 launcher tests, T11 `_WarnBox` tests, T12 `cost_sample_judgment`, T15: other agents' functions (not this file).

## 3. Decisions on ambiguities

| # | point (source) | decision |
|---|---|---|
| D1 | env correction F1 · `check_arrays_a` docstring | npy matched directly to the given C6 MANIFEST; ARRAYS.json `c6_manifest_sha256` only recorded (`arrays_json_c6_manifest_sha256`); extra fail-closed self-consistency: ARRAYS.json npy_sha256 = local MANIFEST (real data verified consistent by stdlib read). Never delegates to `e3a.check_arrays`. |
| D2 | LIMITS_A comment · E 78–79 | `rss_gap` 5.0 · `disk_gap` 15.0. Launcher copy already identical. |
| D3 | v4 278 | SOURCES_A unchanged; lazy launcher import only in `seal_sources_a`. |
| D4 | v4 278 vs reuse | `_load_inputs_a` · `_binding_problems_a` · `_same` mirror E `load_inputs`/`binding_problems`/`_same` (reil_c4e_run.py 415–472 · 115–119) — importing reil_c4e_run would change SOURCES_A and the launcher copy T14 compares. Duplication accepted, cited in docstrings. |
| D5 | RunnerA docstring (line keys) | name collision "workers" (SUPERVISOR_KEYS = worker start events) vs wave identity "workers" 배정 → identity uses **`worker_assignment`** ({task_id: worker}); SUPERVISOR_KEYS stay top-level verbatim. Noted in the RunnerA docstring. |
| D6 | v4 111 (P2 line last) | the line carries P1–P6 judgments; a failed write/re-read is appended as a P2 post_check afterwards and (if supervise gave no stop) the first reason is recomputed in P1–P6 order. |
| D7 | v4 191–193 · docstring | P5 mismatch = (closed in loop ∧ t_end EXCEEDED) or (loop "완료 하한" ∧ t_end WITHIN) → UNDETERMINED. "진행 중"/"미확인" are not contradictions; no in-loop observation is not a mismatch (fake supervise). |
| D8 | StopRule_A docstring | one tick evaluates all three; returns format → cost → unit; unit closing state updated every tick. Closing uses `now ≤ first + L`, reason uses `now − first > L` (docstring formulas literally). |
| D9 | perf (real run) | per-task cache of the judgment keyed by the raw (wall, n_eval, termination) triple with type/NaN-aware equality — same results, avoids re-judging thousands of rows per tick. |
| D10 | RunnerA.record units | non-supervised calls record each unit as {"p4_ok": True, "p5": "INCOMPLETE"} (vacuous P4, nothing completed). |
| D11 | ok definition | also False on a SUPERVISOR line write error of a non-supervised call (fail-closed; lines ≠ calls usually catches it too). |
| D12 | v4 120–121 | supervise exception: text recorded, persistent stop `"runner_a — supervise 예외 (wave N) — <Type: msg>"`, line written, exception re-raised; execute_a's finally still publishes/records, then the exception propagates. |
| D13 | execute_a docstring | RunnerA always constructed (never called when prep exceeded) so record()/file set are uniform. |
| D14 | END_RECORD "validity" | END_RECORD holds the judgment just before its own write (state of earlier writes); the returned validity (stdout via main) adds END_RECORD's write + re-measure ③. Both from `validity_a`. |
| D15 | "정확히 한 번" vs D_rec check | publish is called exactly once whenever `clock() ≤ D_rec` at publish time; past D_rec it is not started (store_publish error, RECORD_INCOMPLETE, no further files) — v4 511 "쓰기 (STORE_A 게시 포함) 마다". |
| D16 | §5-1 validity | folded in: plan units absent from the store → added to unaccounted_units/runs (prep exceeded ⇒ invalid); end identity change / rehash error → "사전 대조"; non-supervise exception during the stage → runner ok False. |
| D17 | §4-2 / launcher rules | §NN/§NNN regex; lower-hex sha; exactly one opening line (strip().startswith("```tag")) and one closed block; duplicate JSON keys rejected; path relative without ".."; values compared with `_canon` (type-strict JSON). The launcher declares the same rules (its opening-line test is strip()=="```tag" — mine marginally stricter). |
| D18 | binding `sources_a_frame` | run-a does not receive the frame list; consumed = {"path": binding's path, "sha256": measured sha of that file}. |
| D19 | prepare_a | extra pre-checks: seal arg == `SEAL_MANIFEST_SHA256`; xlsx/util names in one data folder outside the repo; out == evidence/run; options ↔ C6 `COBYQA_OPTIONS.json` via `c5.check_options`; maxfev from `h.OPTIONS` (2000). |
| D20 | plan_a "실제 P0" | P0 bytes must equal `P0_RESULT_SHA256`. |
| D21 | STORE_A form | `{"schema": "reil-c4a-store-a-v1", STORE_A_KEYS…, "row_integrity"}`; keys stringified, NaN kept (mon._dump form); exclusive publish = tmp + `os.link` (FileExistsError ⇒ no overwrite). |
| D22 | WARNINGS `keys_overflow` | counted as distinct overflow keys (so `value` is a distinct truncated-key count). |
| D23 | row integrity | unit compare only for planned rows (unplanned rows get "unplanned"); one "duplicate" per extra occurrence; rows with any error excluded from legit_incomplete. |
| D24 | E3a expected values | 8 files with sha from committed `evidence/reil_c4e1_20261106/05_run.stdout.log` (final_record files) — sha only (no committed sizes). |
| D25 | input names (binding `inputs`) | `LFP_Data.xlsx · util_LFP.py · P0_RESULT.json · C6_MANIFEST.json · ARRAYS_MANIFEST.json · E3A_<file>` — launcher `measure_inputs` uses the same names (checked in its source). |

## 4. run-a record file-name set (`<out>/` = `<evidence>/run/`)

`STORE_A.json` · `SUPERVISOR_A.jsonl` (iff ≥ 1 runner_a call) · then in this write order `HEADER.json` · `IDENTITY.json` · `ROWS_A.json` · `COUNTS.json` ·
`ROW_INTEGRITY_A.json` · `WARNINGS.json` · `RULE_A.json` · `RESOURCES.json` · `OPERATION.json` · `END_RECORD.json` (last write). Transient:
`STORE_A.json.<pid>.tmp` (unlinked). `file_set_ok` = names in `<out>` equal exactly this set. Constants: `STORE_A_NAME`, `SUPERVISOR_NAME`, `RECORD_FILES_A`.

## 5. Not fully consistent / open

- Launcher unreadable-input rows carry an extra `why` key; run-a's consumed row is {"sha256": None, "bytes": None} → binding mismatch → refusal (fail-closed; a run with an unreadable input must not start anyway).
- END_RECORD cannot contain check ③ of its own write (D14) — the judge should take the final verdict from run-a stdout / launcher meta.
- Docstring "정확히 한 번" vs the D_rec pre-check (D15).
- `prepare_a` · `run_a` · `main` · `seal_sources_a` · `build_parser` are statically reviewed only (no test reaches them).

## 6. K-call risk

Target nodeids: none from this file. No subprocess / os.kill / multiprocessing / git / xlsx code here; in every target test supervise, disk_sample and clock
are the injected callables (`mon.supervise` / `mon.disk_sample` are looked up only when the injection is None — never in tests); `mon.final_record` only
walks files; `os.fstat(2)`, `os.link`, `datetime.now` are not counted kinds; import is side-effect free; no captured originals for the alias audit.
Real run only (outside GREEN): `prepare_a` → `c5.load_util` imports util → matplotlib may run `fc-list` (STATIC_REVIEW §5); `mon.supervise` forks workers.

## 7. Fix batch R (R-A … R-F) — supersedes §0 identity

| item | value |
|---|---|
| sha256 | `f1da24423d7ee547271eb57e9903256b26b4ba64b6fb9b4db5d3e88b2969533a` |
| size | 137,281 B · 2,042 lines |
| AST | OK — `/usr/bin/python3.11 -I` (`feature_version=(3, 11)`) and `python3` (3.13) |
| `NotImplementedError` | 0 |
| surface | AST compare vs b0 (`204caea`): 31 qualnames · 0 signature differences. vs pre-fix `33095683…` (= `406f013`): 0 removed · 0 signature changes · added private `StopRule_A._tick` · `_check1_disk` · `_where` |
| constants | public constants unchanged (vs b0 still only `LIMITS_A`). Private: `_RULE_TEXT` gained key `"errors"` · new `_RULE_ERROR_PREFIX` · `_DISK_SAMPLE_HEAD` |
| git | not staged / committed by me. Someone else committed WIP snapshots while I worked: `0955aa0` (mid-edit, partial) and then `4ed91ae` (its blob = these final bytes `f1da2442…`; working tree clean for this file). Review diff base = `406f013` (`git diff 406f013`: +172 / −52, one file). |

| fix | what changed (file `scripts/reil_c4a_run.py`, current lines) |
|---|---|
| R-A | IDENTITY.json new top-level keys `ledger_sha256` · `section_sha256` · `request_sha256` (+ `approval_section`) from `prep["header"]["approval"]` = the same `check_approval_a` return HEADER carries (`_finish_a` 1855–1863). `start` · `end` · `changed` · `rehash_error` untouched (launcher `_identity_link` reads only `start` / `end`; checked: its rows {path, sha256, bytes} match `input_binding_a` rows). Test fixtures have no `approval` → JSON null. |
| R-B | `_DISK_SAMPLE_HEAD = "디스크 표본:"` (146; monitor 329). New `_check1_disk` (954–970). In `_supervised` before P6 ② (1243–1246): if the supervise global_stop starts with `디스크 표본:` **or** a returned disk sample is over `disk_new` / under `disk_free` → `post_checks` += {"check": "P6", "value": {"item": "check_1_in_wave_sample", "check_point": "①", "reason": <global_stop>, "by_reason", "samples_over", "first_over"}} → `record()["ok"]` false (P6 counted) → validity "runner_a — …" → handoff 0. First reason stays the supervise string (`first = sup_stop`; the line-failure branch recomputes only when `sup_stop is None`). **Extension beyond the literal ask:** the sample-value scan (catches an over-limit sample masked by a watcher-gap reason — same verdict class); drop it if unwanted (one `or` term). RSS cap (`메모리 표본 …`) is not treated as capacity ① (I3 chain is disk only). |
| R-C | `RunnerA._wave_rules` (init 1050) — one entry per runner_a call: not started (1126–1127: `stop_rule` None, P5 INCOMPLETE), supervise exception (1162–1165: rule record, no P4/P5), supervised (1279–1282: `stop_rule` = that wave's `StopRule_A.record()`, `p4_failures` = that wave's P4 post_checks, `p5_units` = {unit: {"verdict", "basis"}} kept in the P5 loop 1235–1242). `record()["wave_rules"]` (1318) → RULE_A.json `"waves"` (1868–1870). `record()["units"]` shape unchanged ({p4_ok, p5}). |
| R-D | `_finite` (172–179): type check then `math.isfinite` in try → any exception = False. `_n3` (199–203): try → `<type>` fallback. `_describe` (978–987): try → "(값 기술 실패)" fallback. `StopRule_A.__call__` (832–845) wraps new `_tick` (847–): any Exception → reason `"StopRule_A 내부 예외 — <type>: <msg> (wave N)"` (≤ 400), kept in `record()["errors"]`, tick row `[None…, "error"]`, `_stop` set; `_tick` also raises (→ reason) on non-finite `now_rel` (otherwise time rules silently pass). Also `_completed_errors` x0 float(): + `OverflowError` (1354). |
| R-E | `_supervised` line-write failure (1270–1272): also `self._line_errors.append({"wave", "error"})` (was P2 only). END_RECORD `runner` now carries `line_errors` · `supervise_errors` (1905–1906); OPERATION already had both. |
| R-F | `_read_bytes` (253–257) + ValueError · TypeError; `_json_obj` (260–264), `load_sources_a` JSON (452), `_one_block` (650) + RecursionError; `load_sources_a` resolve / is_file guarded (468–478); `_binding_table` read + ValueError (576); `check_approval_a` resolve guarded (702–707); `_bound_frame_path` + RecursionError (1611); `_sha_or_none` + ValueError (1619); `prepare_a`: path resolve (1699–1705), `e3a.identity` + non-dict return (1723–1729), out/evidence checks + `mkdir` OSError (1736–1743), util load any exception (1749–1750), `_load_inputs_a` + `_binding_problems_a` (1752–1757), arrays any exception (1778–1779) → C4AStop. `run_a` (1976–1990): every non-C4AStop/HStop exception from `prepare_a` → `C4AStop("준비 예외 (시작 전 거부) — <type> (<file>:<line>): <msg>")` → `main` rc 3. New `_where` (1993–1998). |

Re-trace (changed code only; full trace in §2 still holds):

| test | touches | why every assert still holds |
|---|---|---|
| T09 | `_supervised` (P6 ①, wave_rules), `_finish_a` (IDENTITY · RULE_A · END runner) | STOP ("가짜 감시 중지 (시험)") ∌ `디스크 표본:` · samples `{"rss": [], "disk": []}` → no ① entry; 1 supervise call · 1 line · spy 1 · STORE_A / END / COUNTS values unchanged; new record keys JSON-able (null shas). |
| T10 (×4) | `_supervised`, `_not_started` | limits / t0 / measure / stop_rule kwargs unchanged; `rec["calls"] == supervisor_lines == 2`; P1 first reason unchanged; `_not_started` only appends to `_wave_rules`. |
| T12 (×8) | `__call__` → `_tick`, `_finite`, `_n3` | all snapshots have finite float `now_rel`; normal path returns the same value; malformed rows still give `비용 표본 형식 오류 — task 0…` and `structural == []`; `record()["closed_units"]` unchanged (extra `errors` key). |
| T13 end-record | `_finish_a` | publish once / fail once unchanged; END `store_publish` unchanged; validity STORE_A reason unchanged. |
| T14 cleanup (×3) | `_supervised` | missing `samples` → `_check1_disk(None, None, …)` = 0 → no ①; P1 / P2 first reason unchanged; 1 line. |
| T14 approval · T05 · T03 · T04 · T01 | `check_approval_a`, `load_sources_a`, `_binding_table`, `_read_bytes`, `_json_obj` | only exception handling changed (no message-text asserts — `grep match=` 0); normal paths identical (`not (A and B)` ≡ old `not A or not B`, same short-circuit). |
| T17 (×6) | P4 / P5 / P6 paths, `_describe` | DEADLINE_STOP ∌ prefix; P6 ② `disk_new + 1` still the only P6 entry; `rec["units"][U]` still `{"p4_ok", "p5"}`; zero-eval case: `post_checks == []` · `ok` true (no line errors); P5 / P6 / P1 first-reason prefixes unchanged. |
| T18 (×5) | `execute_a` / `_finish_a` | new content never calls `clock()`; record window / D_rec / D_clean / prep-exceeded traces unchanged; record-window case still `valid` true (no ① entry, no line errors). |
| IDENTITY / RULE_A readers | — | no test reads either file (`grep IDENTITY\|RULE_A tests/` = 0); launcher reads IDENTITY `start` / `end` only. |

Open (fix batch): (1) `plan-a` / `seal-sources-a` OSErrors still escape `main` (outside R-F's prepare_a / run_a scope). (2) An int over 4,300 digits in a row would still break JSON dumping of ROWS_A / RULE_A (`int` str-digit limit) — pathological, not handled. (3) R-B sample scan is an extension (above).
K-call risk (fix batch): none added — no new calls of the counted kinds; new module names are plain functions / strings (alias audit clean); no new defaults.
Execution disclosure (fix batch): AST parse ×2; AST-only signature / constant comparison against `git show 406f013:` and `git show 204caea:` copies in the scratchpad; read-only `git diff / log / status / show`; grep · sed -n · wc · sha256sum. No pytest, no repo import, no venv.
