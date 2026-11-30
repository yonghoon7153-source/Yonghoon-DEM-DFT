# Static Counterexamples for REIL-C4ENV-RESEAL-v2 (Commit `ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce`)

All counterexamples below were derived strictly by **static code and document analysis** without executing or importing any supplied script.

---

## 1. `ENV18-V2-B1` — §6 User Approval Wording Points to v1 Request Path

- `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md:428`:
  > `> 이 문서 (\`bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md\`) §1 의 고정 표와 이 문서의 범위로 C4-ENV 새 환경 세대 (CPython 3.11.18) 준비 1건만 승인합니다.`
- `bms-balancing/scripts/reil_c4_env_reseal_run.py:63, 354-355`:
  - `"request_rel": "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md"`
  - `if blk["request"]["path"] != plan["request_rel"]: P.append(...)`
- **Conflict**: Approving §6 verbatim authorizes v1 (`ae25f895…`) rather than v2 (`a0b539a8…`); copying §6's path into the approval block triggers deterministic `precheck` rc 2 refusal (matching T15).

---

## 2. `ENV18-V2-B2` — S10 Missing Working-Tree Protected-Path Check (Regression vs Oct Runner)

- October runner (`evidence/reil_c4_env_20261013/00_runner.py:272-275`):
  ```python
  rec["protected_worktree_dirty_end"] = git("status", "--porcelain=v1", "--untracked-files=all", "--", *GUARDED).stdout.splitlines()
  problems = [p for p, w in PROTECTED_TREES.items() if rec["protected_trees_end"][p] != w]
  problems += [p for p, w in PROTECTED_FILES.items() if rec["protected_files_end"][p] != w]
  problems += rec["protected_worktree_dirty_end"]
  ```
- v2 runner (`scripts/reil_c4_env_reseal_run.py:510-513`):
  ```python
  protected_end = {p: run.git("rev-parse", f"HEAD:{p}", timeout=max(1.0, run.group_left())).stdout.strip() for p in plan["protected_trees"]}
  problems = [p for p, w in plan["protected_trees"].items() if protected_end[p] != w]
  problems += [p for p, w in plan["protected_files"].items() if not (plan["repo"] / p).is_file() or sha_file(plan["repo"] / p) != w]
  porcelain_end = run.git("status", "--porcelain=v1", "--untracked-files=all", timeout=max(1.0, run.group_left())).stdout
  ```
- **Static counterexample**: During S0–S9, a child modifies `bms-balancing/reil_c6_rebuild_20261013/MANIFEST.json` or writes `bms-balancing/scripts/evil.py`. Because `HEAD` has not moved, `git rev-parse HEAD:<tree>` still equals the original tree hash for all 13 `protected_trees`, and the 5 `protected_files` do not cover `reil_c6_rebuild_20261013/`, `evidence/reil_c4_env_20261013/`, or `reil_c4_env_reseal_{run,harness,check}.py`. `problems` evaluates to `[]`, `after["ok"]` evaluates to `True`, and `s10()` exits `rc = 0` with a success commit.
- Also omitted from `protected_files`/`guarded` (`run.py:68-90`): `bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md` and `bms-balancing/evidence/reil_c4_env_reseal_v2_selftest_20261124/` (listed in Request v2 §1-1 line 88).

---

## 3. `ENV18-V2-B3` — Q7 Approval-Block Commit Binding Counterexamples

- `scripts/reil_c4_env_reseal_run.py:364-374`:
  ```python
  rc = blk["request_commit"]
  if run.git("merge-base", "--is-ancestor", rc, "HEAD").returncode != 0:
      P.append(...)
  intro = run.git("log", "--format=%H", f"-S{APPROVAL_FENCE}", "--", plan["ledger_rel"]).stdout.split()
  info["approval_commit"] = intro[0] if len(intro) == 1 else intro
  if len(intro) != 1:
      P.append(...)
  elif run.git("merge-base", "--is-ancestor", rc, intro[0]).returncode != 0:
      P.append("승인 블록 커밋이 요청 커밋 뒤가 아님")
  changed = run.git("diff", "--name-only", rc, "HEAD", "--", *plan["guarded"], *plan["protected_trees"]).stdout.split()
  ```
- **Counterexample 3a (post-approval JSON tampering)**: Commit A appends ```` ```c4env-reseal-approval\n{...}\n``` ```` to ledger (fence count 0 → 1). Commit B later edits `"request": {"sha256": ...}` or `"user_text"` inside the fence (fence count stays 1 → 1). `git log -S` returns only `[A]` (`len(intro) == 1`). `checks()` passes and writes `00_approval.json` claiming `approval_commit = A` with Commit B's altered JSON.
- **Counterexample 3b (same-commit self-approval)**: Single commit X modifies `scripts/reil_c4_env_reseal_run.py` + `docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md` and appends an approval block with `"request_commit": X` and X's new SHA-256s. `git merge-base --is-ancestor X X` exits 0, `intro == [X]`, `git diff X X` is empty, and all checks pass.
- **Boundary bug (line 329)**: `if isinstance(blk.get("request"), dict) and not {"path", "sha256"} <= set(blk["request"]):` skips validation when `blk["request"]` is truthy non-dict (e.g. `"foo"`), causing `TypeError` at line 354.

---

## 4. `ENV18-V2-B4` — Two-Level `start_new_session=True` Escapes Harness Absolute Limit Kill (Masked by T11)

- `scripts/reil_c4_env_reseal_harness.py:81-87`: spawns `run.py` with `start_new_session=True` (`PGID = pid(run.py)`), and on timeout calls `kill_group(p, 10.0)` → `os.killpg(p.pid, SIGTERM/SIGKILL)`.
- `scripts/reil_c4_env_reseal_run.py:219`: `Run.child()` spawns every S0-`bundled`/S1–S9 subprocess with `start_new_session=True` (`PGID = pid(child) != pid(run.py)`).
- `run.py` registers no `SIGTERM` handler.
- **Static counterexample**: While `run.py` waits inside `Run.child()` (e.g. `pip download` or `reil_c6_profile.py`), `harness.py` sends `SIGTERM` to `PGID = pid(run.py)`. `run.py` terminates immediately by default signal disposition without signaling `PGID = pid(child)`. `os.killpg(p.pid, 0)` raises `ProcessLookupError`, so `harness.py` records `"killed_at_limit": true` and returns `rc = 124`, while the child in its separate session/PGID continues running as an orphan.
- **Test mask (`selftest_runner.py:306-313`)**: `t_harness_kill()` (T11) substitutes `fake_runner = "import subprocess, time\nsubprocess.Popen(['sleep', m])\ntime.sleep(60)\n"` **without** `start_new_session=True`, keeping `sleep` in `fake_runner`'s PGID and never exercising the real runner's two-level session topology.

---

## 5. `ENV18-V2-B5` — Pre-Existing Staged Index Entries Silently Swept Into Reseal Commit

- `scripts/reil_c4_env_reseal_run.py:375-378`: `dirty` scopes `git status` only to `*guarded` and `*protected_trees`; `git diff --cached` is never checked.
- `scripts/reil_c4_env_reseal_run.py:534-566`: stages `N_rel` and `E_rel` (`git add -f -- *paths`), verifies `git ls-files -s -- *paths` only for `*paths`, and executes `git commit -q -F -` (committing the entire index).
- **Static counterexample**: An unrelated file outside `guarded`/`protected_trees` (e.g. `docs/draft.md`) is already staged in the index before `run`. `checks()` passes, `s10()` verifies only `N`+`E` blobs, and `git commit` commits `docs/draft.md` together with `N`+`E` while `11_after_commit.json` reports `files.staged == len(N + E)`.

---

## 6. `ENV18-V2-B6` — `S10-pre-commit` Stop Yields Success Commit Title and `stopped: null` in `11_after_commit.json`

- `scripts/reil_c4_env_reseal_run.py:500, 514-517, 548-555, 585, 595`:
  1. `S0–S9` complete normally (`stopped == False`, `run.stopped is None`).
  2. Line 500 sets `after["stopped"] = None`.
  3. Line 515 `run.disk_sample("S10-pre-commit")` exceeds `disk_limit` (> 2 GB) while `>= 5 s` time remains → sets `run.stopped = rec`, writes `E/STOP.json`, raises `Stopped`, caught and ignored at line 516.
  4. Line 548: `ok_so_far = not stopped and not problems and not run.followups` evaluates to `True` (checks parameter `stopped`, not `run.stopped`, and `run.followups` is `[]`).
  5. Line 550–551 commits with title `REIL C4-ENV 새 세대 실행 기록 (S0–S9 · 자동 채택 없음 · 검토 대기) — 새 봉인 ...` instead of `REIL C4-ENV 정지 기록 (...)`.
  6. Because `git commit` succeeds without raising an exception, line 585 never executes → `11_after_commit.json` records `"ok": false` (from line 595 `not run.stopped`) alongside `"stopped": null` and `"followups": []`, contradicting `STOP.json` and `10_end.json`.
