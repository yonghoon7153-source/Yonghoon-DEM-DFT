# AGY Independent Static Crosscheck — `REIL-C4A-EXEC-v1` (`d911240a4ad7f973838e96f4e94a12731c15a355`)

- **Method:** Read-only `git archive` snapshot of commit `d911240a4ad7f973838e96f4e94a12731c15a355` verified by a standalone stdlib-only Python AST & byte checker (`agy_crosscheck_exr.py`).
- **Strict Boundary:** ZERO execution or import of any supplied repository/evidence code or tools; ZERO `git fetch`/`git clone`/network calls; ZERO repository writes.

## 1. Snapshot & Change Boundary (`ede0168e..d911240a`)
- `docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md`: **102,308 B**, sha256 `825171b28662fef167e12402ef1421c746678ab1a6f16f44db2dc6ca902bf8f5` (matches prompt verbatim).
- `evidence/reil_c4a_exec_request_20261208/`: git tree `2febd19667372919ebf91e6d43cc909e8a1d7410`, **15 files**, **163,776 B**; `.gitattributes` contains `evidence/reil_c4a_exec_request_20261208/** -text`.
- `evidence/reil_c4a_impl_20261208/`: git tree `2f6ba6d9e961098d77eb5fe53005caac1f001ff` — **unchanged** from `ede0168ec15e74263f500a6406f3073be8eda32d`.
- Zero edits to `scripts/reil_c4a_*.py`, `scripts/reil_c4_*.py`, `docs/REIL_C4A_{OUTER,JUDGE,END_WRITER}_DRAFT_v3_20261208.py.txt`, `tests/*`, or `SOURCES_A*.json`.

## 2. `c4a-binding` Independent Parity (`Q1`)
- Single ```` ```c4a-binding ```` block parsed with duplicate-key rejection; canonical JSON sha256 = `8bf55cad1d1bde11671df388e3d48377e4313f196736ac463abbfad8d272a651`.
- **10/10 keys** match `scripts/reil_c4a_run.py` (`prepare_a` 1714–1725) and `scripts/reil_c4a_launch.py` (`precheck` 952–961) under exact `_canon` and Python types:
  - `approval_scope`: `"C4-A phase_a 실자료 실행 1 회"` (matches `run`, `launch`, `JUDGE_v3`)
  - `sources_a` / `sources_a_frame`: exact canonical absolute POSIX paths & SHAs (`a2f7169e…`, `bf873b2d…`)
  - `inputs` (13): 11 repo files re-hashed from `d911240a` (`P0_RESULT.json`, `C6_MANIFEST.json`, `ARRAYS_MANIFEST.json`, exact 8 regular files in `evidence/reil_c4e1_20261106/run/`); 2 pinned raw data entries (`LFP_Data.xlsx` 10,841,377 B `fd50e095…`, `util_LFP.py` 33,754 B `3c19e45e…`) verified identical across all 5 sealed files (`reil_c4a_launch.py`, `JUDGE_v3`, `reil_p0.py`+`reil_c4a_run.py`, `OUTER_v3`, `reil_c4e_run.py`)
  - `limits_a`: `grace: float (20.0)`, `rss: int (4294967296)`, `rss_gap: float (5.0)`, `disk_new: int (1073741824)`, `disk_free: int (5368709120)`, `disk_gap: float (15.0)`
  - `times_s`: all 7 `float` (`prep: 900.0`, `measure: 25800.0`, `clean: 600.0`, `record: 900.0`, `unit: 900.0`, `remaining_min: 60.0`, `child_wait: 28500.0`)
  - `n_workers: int (4)`, `tick_s: float (1.0)`, `disk_every_s: float (5.0)`
  - `paths`: canonical absolute POSIX paths (`work`, `data`, `evidence` = `.../evidence/reil_c4a_20261208`)

## 3. Command Lines, Fixed Commands, Wrapper & Secret/URL Scans (`Q5`, `Q9`)
- **43 labeled single-line commands** (§4: 37, §7-3: 6; 0 duplicate labels; 0 line continuations/heredocs/`→`) + **4 fixed commands** (§8: `<확인>`, `<비밀 검사>`, `<무자격 git>`, `<자료 검사>`).
- `<확인>` matches E1 v3 §8 verbatim; `r3` matches E1 v3 `d3` verbatim (except path `SP/c4a_read_path.json`).
- All **7** Python `-c` snippets pass `ast.parse` both pre- and post-placeholder expansion; **0** leftover placeholders across 42 shell lines (`r1` is session tool).
- `b6` `printf` JSON verified statically against `OUTER_DRAFT_v3` `overall()` (`194–208`) and `c4a-binding`: exact match (`REIL_C4A_OVERALL`, `T_end = T_a + 36000`, `R = 1800`, 3 `{path, sha256}` triples).
- `b7` `sha256sum` lists exact **12** files; all 9 in-repo paths exist in `d911240a` (other 3 are copied to `<E>` by `b2`–`b4`).
- Independent scan of **31** repo/draft/evidence files using `<비밀 검사>`'s 10 regexes (`P`) and `OUTER_v3` `URL_ACCOUNT`: **0 hits** (`p_hits = []`, `url_account_hits = []`).
- **40/40** cited 8-hex/64-hex SHA prefixes in `REIL_C4A_EXEC_REQUEST_v1_20261208.md` matched against `d911240a` files or the 3 pinned external hashes (`LFP_Data.xlsx`, `util_LFP.py`, `/usr/bin/python3.11`).

## 4. Key Discrepancy Found: `<무자격 git>` vs E1-2 `fetch_env` (`EXR-IF1`, `Q3`)

| Safeguard | E1-2 actual (`reil_c4e1_launch.py`) | Request v1 `<무자격 git>` (L549) & `r5`–`r9` |
|---|---|---|
| Strip `GIT_*` (except `GIT_SSL_CAINFO`), `SSH_ASKPASS`, `SECRET` | `child_env` (389–395) | Present (L549) |
| `GIT_ALLOW_PROTOCOL=https`, `GIT_TERMINAL_PROMPT=0` | `reil_c4e_run.py:690` | Present (L549) |
| `GIT_CONFIG_NOSYSTEM=1` (disable `/etc/gitconfig`) | `fetch_env` (403, 847) — **Present** | **OMITTED** |
| `GIT_CONFIG_GLOBAL=/dev/null` (disable `/root/.gitconfig`, XDG) | `fetch_env` (403, 847) — **Present** | **OMITTED** |
| `FETCH_GIT_CONFIG` (`http.proxyAuthMethod=basic`) | `fetch_env` (116, 403–405) — **Present** | **OMITTED** |
| Pre-fetch `git config --list --show-scope --show-origin` & `ls-remote --get-url` | `fetch_source_precheck` (462–475) — **Present** | **OMITTED** |

- Impact: Request v1 §8 L559–560 & §10-3 L596–597 inaccurately claim parity with E1-2's environment rule while leaving `/etc/gitconfig` (`filter.lfs.*` noted in `DRAFT_NOTES.md:140`), `/root/.gitconfig`, and `$XDG_CONFIG_HOME/git/config` unisolated and unverified during `r5`–`r9`. Fixable cleanly in Request v2 (`EXR-IF1`).

## 5. Ledger Append Sensitivity (`Q8`) & `h1` Audit (`Q7`)
- Actual `docs/REIL_PREREQUISITES_STATUS_20261004.md` bytes at `d911240a` end with `.\n` (no trailing blank line).
- Memory-only simulation of `section_text`: appending `\n## §165 test\n` **changes** `§164` SHA-256 (`blank_line_changes_sha = true`), while `## §165 test\n` without blank line preserves it (`no_blank_line_preserves_sha = true`). Confirms §1-4's `a → h1` ledger immutability rule and §10-12 accurately.
- `h1` verified against `reil_c4a_run.py:207` (`_utc()` millisecond precision) and `reil_c4_hb.py:1002,1114,1172` (`phase_a_complete`/`phase_a_incomplete` with `key = unit`). Edge cases noted in `EXR-N1`: unconditional `(E / "run/STORE_A.json").read_bytes()` raises `FileNotFoundError` if `store_publish.ok=False` left no `STORE_A.json`; no lower-bound check on `ub`/`d` for backward wall-clock jump.

## 6. Explicit `NOT_RUN` / `NOT_EVALUATED` Scope
- `NOT_RUN`: All supplied tools (`evidence/reil_c4a_exec_request_20261208/tools/*`), all 43 request shell lines, 4 fixed commands, host `bash -n`, `pytest`, `reil_c4a_*`, `OUTER`/`JUDGE`/`END_WRITER` drafts.
- `NOT_EVALUATED`: Live host `/tmp` scratchpad state, live gitconfig/env/proxy/disk/permission cards, live GitHub/REIL-UConn fetch, real-data opening, live `phase_a` execution, C4-B, COMSOL.
