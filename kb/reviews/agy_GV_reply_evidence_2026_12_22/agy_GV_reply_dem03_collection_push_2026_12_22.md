- **M7(i) — Pushing local collections of `111`, `θ V1`, `010r1`, and `110` with the new push blocks (`f8f44d03466603b7`, `0d22dd450a64a2eb`):** **conditional GO**
  - *Conditions:* (1) Patch **P2-1** (`unset GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM` and require fetch URL == push URL / no `remote.origin.pushurl`) — or, if pushing already-collected `111` / `θ V1` without editing the push blocks, verify in the same shell that `GIT_CONFIG_*` env vars are unset and `git remote get-url --all origin` equals `git remote get-url --push --all origin`; (2) for `θ V1`, run the stdin-closed preview on the workstation first (matching the `111` dry run); (3) the operator reads every printed free-form log line and inspects `== 안 보인 파일` before typing the 8-char code; (4) for `010r1` and `110`, collect under M7(ii) first.
- **M7(ii) — Making new collections with the new collection blocks (`31e07e2d44790a0e`, `3653a2b472a84b68`):** **conditional GO**
  - *Conditions:* Patch **P1-1** (Stage-2 `rd.py` two literal IPv6 bypasses), **P2-1** (`GIT_CONFIG_GLOBAL`/`SYSTEM`/`NOSYSTEM` unset), **P2-2** (θ `RX` `ips_in` glued-letter IPv6), **P2-4** (`id -un` precedence over stale `$USER`), and **P2-6** (`-c commit.gpgsign=false` so failed commit does not strand/dirty worktrees); also recommended: **P2-3** (strict `GV` JSON `NaN`/duplicate-key guard and narrowed Stage-2 `NMR`).
- **M7(iii) — θ `## 5.` verdict block (`fd6ab14db1e8c64b`):** **NO-GO** as written (**conditional GO** once **P1-2** — verifying `$OT:$CARD` `V1_기록_봉인`/`status` and `$OT:$D == $CC:$D` against fetched `origin/$B` — plus **P2-1** and **P2-5** `100644`/`! -L` checks are applied before running `## 5.` in the cloud container).

---

## Verification Scope & Read-Only Integrity (`1957613ef`)

- **Isolated read-only checkouts:** Detached sparse worktrees at `1957613ef222c36d6bb527d26259e782a9e34abe` and old collection baseline `39c993af304118fe7f011b4ce2821dc808cd8a2d` (both `git status --porcelain == ""` verified before and after). Zero production UMA/DFT runs, zero job submissions, zero repository modifications, zero separation-work values, zero other GV replies read, RFC test addresses only (`192.0.2.x`, `2001:db8::/32`, `example.invalid`).
- **Block fingerprints verified (8/8 match):**
  - `1957613ef` Stage-2 `## 블록` (`L250-686`): `31e07e2d44790a0e` · `## push 블록` (`L694-781`): `f8f44d03466603b7`.
  - `1957613ef` θ `## 4.` (`L250-572`): `3653a2b472a84b68` · `## 4-1.` (`L590-710`): `0d22dd450a64a2eb` · `## 5.` (`L731-842`): `fd6ab14db1e8c64b` · `## 2.` (`L125-189`, frozen): `801c2c20fc9261da`.
  - `39c993af3` old Stage-2 `## 블록` (`L439-1312`): `b940f561ac8b974b` · old θ `## 4.` (`L285-954`): `2f4e2bc8dea73e93`.
  - Shared `GV` gate program verified byte-for-byte identical across all 4 blocks (`2,770 B`, `sha256[:16] = f7afb7e737691588`).
- **All 6 baseline suites reproduced PASS (1,068/1,068):**
  - `test_stage2_fetch_block_v2.sh` **357/357** · `test_gbrlx010_rerun_e2e.sh` **79/79** · `test_gbrlx111_preserve_block.sh` **16/16** · `test_theta_v1_kgy_block.sh` **461/461** · `theta_v1_kgy_pins.py --selftest` **81/81** · `test_theta_v1_kgy_precheck.sh` **74/74**.

---

## Findings (P0–P3 at `1957613ef`)

### P0 — None found.

### P1 — Blocking for New Collection (Stage-2) / Verdict (θ §5) (2 Items)

1. **P1-1 · Stage-2 `rd.py` literal IPv6 scanner (`ip_hits` + `v6_in`) misses two literal IPv6 classes** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:342-379` (specifically `:353-359`, `:372-378`).
   - **Concrete failing case:**
     1. *Dot-delimited 2-colon IPv6 after a word ending in hex/digit:* `node1.2001::7`, `hosta.2001::7`, `server0.fe80::1`, and `v6.::1` all return `ip_hits == []` and pass `rd.py check` with `rc=0` (whereas `x.::1` is caught). `[0-9A-Fa-f:.]+` captures the trailing hex/digit + `.` from the preceding word (`1.2001::7`, `6.::1`), backing `s` into the word where `WCH.match(b[s-1:s])` is true so `:375` (`t.count(b":") == 2 and WCH.match(b[s - 1:s])`) discards the entire match as C++ `a::b` — contradicting `:363` (*"앞에 점이 오면 안 붙은 것"*).
     2. *IPv6 immediately followed by a hex-starting word / 5+ hex chars:* `2001:db8::1234cpu`, `2001:db8::1234end`, `2001:db8::1234err`, `2001:db8::1234a`, and `2001:0db8:0:0:0:0:0:1234abc` all pass `rd.py check` with `rc=0` (whereas `2001:db8::1234node` and `2001:db8::1234log` are caught). Greedy `[0-9A-Fa-f:.]+` absorbs trailing `[a-fA-F]` (`c` of `cpu`, `e` of `end`/`err`), pushing the final group past 4 hex digits, and `v6_in` only slices at `:`/`.`.
     - Inside hidden machine files (`.out`, `.csv`, `.json`), either literal IPv6 passes both `rd.py` and `GV` without ever being shown to the operator. (In `.log`/`.txt`/`.err`, push `②` still displays them.)
   - **Smallest fix:** Pass `prev_wch = bool(WCH.match(b[s - 1:s]))` into `v6_in(t, prev_wch)` and apply the `a::b` skip **only** when `i == 0 and prev_wch and c.count(b":") == 2` (never skipping candidates starting after `.`/`:` at `i > 0`); and in `v6_in`, when the trailing group after the last `:` has `> 4` hex digits, also include `last_colon + 5` (and `last_colon + 1` if preceded by `:`) in `en`.

2. **P1-2 · θ `## 5.` verifies `V1_기록_봉인` (`status`) and `$D` only against local `HEAD`, never against fetched `origin/$B` (`$OT`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:813-818, 832-833`.
   - **Concrete failing case:** L813 fetches `origin/$B` into `$OT` and L816 checks `git merge-base --is-ancestor "$CC" "$OT"`, **but** L818 checks only `HEAD:$D == $CC:$D` (never `$OT:$D`), L832 runs `$CR` only on `HEAD:$CARD` (never `$OT:$CARD`), and L833 checks only `HEAD:kb/open_items.md`. Reproduced in 3 cases:
     - `stale_HEAD_origin_closed`: `origin/$B` sets `V1_기록_봉인.status = "closed"` while stale local `HEAD` still has `"active"` → `## 5.` exits `0` and writes `v1_gates.json` + `SHA256SUMS`.
     - `local_unpushed_forge_card`: after pulling `origin/$B` (`status: "closed"`), a local unpushed commit on `HEAD` restores `"active"` → `## 5.` exits `0`.
     - `origin_DST_modified_stale_HEAD`: `origin/$B` modifies `$D` after `$CC` while local `HEAD` stays at `$CC` → `## 5.` exits `0`.
   - **Smallest fix:** At L818 add `&& [ "$(git rev-parse -q --verify "$OT:$D")" = "$(git rev-parse -q --verify "$CC:$D")" ]` (and optionally `&& git merge-base --is-ancestor "$OT" HEAD`); at L832 also extract `$OT:$CARD` to `$JT/ocard.json` and run `python3 -I -c "$CR" "$JT/ocard.json" "gbthv1_$ID" "$SHA"`.

---

### P2 — Silent Wrong-Destination / Gate-Bypass / Retry Defects (6 Items)

1. **P2-1 · `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM`/`GIT_CONFIG_NOSYSTEM` survive `unset $(git rev-parse --local-env-vars)` in all 5 blocks, and neither push block checks fetch URL == push URL (`remote.origin.pushurl` / `pushInsteadOf`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:309, 753, 773, 781`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:490, 675, 699, 710, 807, 813`.
   - **Concrete failing case:** `git rev-parse --local-env-vars` returns 15 repo-local variables and omits `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM`, and `GIT_CONFIG_NOSYSTEM` (Git 2.32+). Reproduced on both Stage-2 push and θ `## 4-1.`: setting either `GIT_CONFIG_GLOBAL` (with `url.<other>.pushInsteadOf`) or `remote.origin.pushurl` causes step `③` to verify real `origin`, then step `④` silently pushes the commit to `<other>`, deletes the local collect ref, and prints `✅` (`real_origin_moved=False`, `wrong_repo_moved=True`, `rc=0`). On θ `## 5.`, inherited `GIT_CONFIG_GLOBAL` (`insteadOf`) redirects `git fetch origin` to an alternate repo.
   - **Smallest fix:** Add `GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM` to the `unset` call in all 5 blocks (`stage2:309,753`; `theta:490,675,807`). Before `git push` in both push blocks (`stage2:781`, `theta:710`), verify `[ "$(git -C "$R" remote get-url --all origin)" = "$(git -C "$R" remote get-url --push --all origin)" ]` (catches `pushurl`, multi-`pushurl`, and `pushInsteadOf`).

2. **P2-2 · θ `RX` `ips_in()` misses IPv6 directly abutting non-hex letters (`[G-Zg-z]`) or `::` prefixed by a word** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:309-327, 362-363`.
   - **Concrete failing case:** `RUN = re.compile(r"[0-9A-Za-z_.:%-]+")` merges adjacent non-hex letters into `w`, and `cut` splits only at `_.:%-` with `a` at `i+1` (skipping the first `:` of `::`). Consequently `ip2001:0db8:0000:0000:0000:0000:0000:0001`, `2001:0db8:0000:0000:0000:0000:0000:0001z`, `2001:db8::1z`, `host::ffff:c000:0201`, and JSON-embedded `{"peer": "ip2001:0db8:0000:0000:0000:0000:0000:0001"}` all pass `RX` with `rc=0` (and pass hidden inside `v1_uma_energies.json`/`progress.json`/`gpu_ours.csv`, whereas `ip192.0.2.1z` is caught).
   - **Smallest fix:** In `ips_in`, include `i` in `a` and `i+2` in `b` when `w[i:i+2] == "::"`, and test `[0-9A-Fa-f:.]+` sub-slices inside `w` having `>= 2` colons (excluding bare `::` or 1-hex-char `x::y` bounded by `[G-Zg-z]`).

3. **P2-3 · Shared `GV` `.json` check accepts `NaN`/`Infinity`/duplicate keys/bare strings, and Stage-2 `NMR`/`VWR` hides arbitrary `*.csv`/`*.json` and unused `*.in.incomplete_*`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:254, 284-288, 698, 728-732`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:413-417, 623-627`.
   - **Concrete failing case:** (a) In all 4 blocks, `json.loads(t)` accepts `{"x": NaN}`, `{"x": Infinity}`, duplicate keys `{"x": 1, "x": 2}`, and bare string JSON `"freeform text"` (`rc=0`, reproduced in Stage-2 and θ `progress.json`). (b) Unlike θ (exact filename whitelist), Stage-2 `NMR` allows any `[A-Za-z0-9_][A-Za-z0-9_-]*\.(?:json|csv)` plus `NN_*.in.incomplete_<ts>` (never produced by `run_gb_relax_ibb.sbatch:790`); `VWR` omits all of them, and `.csv` receives no format check.
   - **Smallest fix:** In `GV`, add `parse_constant` rejecting `NaN`/`Infinity`, `object_pairs_hook` rejecting duplicate keys, and require `isinstance(obj, (dict, list))`. In Stage-2 `NMR`, whitelist exact `.csv`/`.json` names (`gpumem\.csv|(?:manifest|legacy_parent_proof|rerun_ledger|stress_ledger)\.json`) and restrict `(?:\.incomplete_[0-9]{8}_[0-9]{6})?` to `(?:out|err|receipt|postcheck)`.

4. **P2-4 · Stage-2 collect `U=${USER:-$(id -un)}` trusts stale/mismatched `$USER` over `id -un`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:313`.
   - **Concrete failing case:** With `USER=staleuser` while `id -un` returns `realacct`, Stage-2 collect checks `squeue -u staleuser`, `getent passwd staleuser`, and scans `wd("staleuser")` — allowing literal `realacct` inside hidden `02_open_relax_r1.out` to pass collect (`rc=0`, `✅ 회수 커밋 끝`).
   - **Smallest fix:** Change `:313` to `U=$(id -un 2>/dev/null || printf '%s' "${USER:-}")` (and also scan `$USER` if distinct).

5. **P2-5 · θ `## 5.` omits `100644` mode check on `$CC`, omits `! -L` on `$D` and non-seal working-tree files, and omits `done.txt`/`progress.txt` check** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:817, 819-821`.
   - **Concrete failing case:** Unlike `## 4.` (L560) and `## 4-1.` (L688), `## 5.` exits `0` when `$CC` commits `100755` or `120000` (with matching file on disk), when working-tree `$D` or non-seal files (`node.txt`, `RAW_SHA256SUMS`, `.sha256`) are symlinks (`git hash-object` follows symlinks), or when `done.txt`/`progress.txt` are missing from `$CC:$D`. (Seal integrity itself stays protected by `h64`, `SJ`, and `v1-judge`.)
   - **Smallest fix:** At L817 require `[ "$(git ls-tree -r "$CC" -- "$D" | awk '{print $1}' | LC_ALL=C sort -u)" = 100644 ]`; at L819 require `[ -d "$D" ] && [ ! -L "$D" ]` and `[ -f "$f" ] && [ ! -L "$f" ]` inside the loop.

6. **P2-6 · `commit.gpgsign=true` breaks both collection blocks and leaves dirty/stranded worktrees** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:673`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:252, 536, 562, 572`.
   - **Concrete failing case:** Neither push block is affected (both use `commit-tree`), **but** both collection blocks use `git commit` without `-c commit.gpgsign=false`. When `commit.gpgsign=true`, Stage-2 collect fails at step ⑥ and strands `~/work/wt_fetch$J`; θ `## 4.` fails at step ④ leaving `~/work/wt_gbth` dirty with staged `$DST` (10 lines), causing the documented L572 retry to fail immediately at L536 (*"커밋 안 된 변경이 있다"*).
   - **Smallest fix:** Pass `-c commit.gpgsign=false` to Stage-2 `:673` and θ `GI` `:252` (and ideally build θ `## 4.`'s commit via temp `GIT_INDEX_FILE` + `commit-tree` so `$W` stays clean on any failure).

---

### P3 — Fail-Closed Edge Cases & Operational Polish (7 Items)

1. **P3-1 · Multiline `$J`/`$EXP`/`$D` pass `grep -qxE`** [`reproduced`] — `stage2:606-607, 758-759` (downstream checks still fail-closed). Fix: use pure bash `case` + `${#D} = 64`.
2. **P3-2 · Stage-2 step-⑤ (`rd.py check`) failure strands uncommitted `~/work/wt_fetch$J`** [`reproduced`] — `stage2:653, 665` (unlike step-⑥ `gv` failure at `:679` which cleans `$W`). Fix: create `$W` after step ⑤ succeeds or clean `$W` on failure.
3. **P3-3 · `cat "$TMP/view"` exit status ignored in Stage-2 push `②`** [`read only`] — `stage2:769`. Fix: `cat "$TMP/view" && [ "$VRC" = 0 ]`.
4. **P3-4 · Confirmation `read` EOF-without-newline whitespace asymmetry** [`reproduced`] — `stage2:771` (`'1a2b3c4d'` without `\n` accepted, `'  1a2b3c4d  '` without `\n` rejected; fail-closed).
5. **P3-5 · Pipeline exit-code masking without `pipefail`** [`read only`] — `stage2:613, 653` (`ls-files -z | update-index --skip-worktree` masks `ls-files` failure; tree stays identical).
6. **P3-6 · θ `## 4-1.` L702 `python3 -c "$CR"` under Python 3.6 + `LC_ALL=C`** [`reproduced`] — `theta:492, 677, 702`. `gv()` succeeds in ② and operator types the 8-char code, then `CR` fails in ③ on ASCII stdout/decoding (fail-closed, no push). Fix: run `CR` via temp file + UTF-8 wrapper like `gv()`.
7. **P3-7 · θ `## 5.` L834 broken symlink at `$O` and L838 exit-1 message before L839 check** [`reproduced`] — `theta:834, 838-839`. Broken symlink passes `[ ! -e "$O" ]` and fails at `mkdir`; Python crash before writing `v1_gates.json` prints `"0 통과 · 1 못 넘음"` before L839 removes `$O` and exits 1 (both fail-closed). Fix: add `[ ! -L "$O" ]` at L834 and check `[ -s "$O/v1_gates.json" ]` before printing at L838.

---

## Short Answers to P1–P5

- **P1 (Literal gate — bypasses & false rejections):**
  - *Bypasses reproduced:* Stage-2 `rd.py` misses dot-delimited `node1.2001::7`/`v6.::1` and hex-suffixed `2001:db8::1234cpu` (**P1-1**); θ `RX` `ips_in` misses glued-letter IPv6 `ip2001:0db8:...`, `2001:db8::1z`, `host::ffff:c000:0201` (**P2-2**); stale `$USER` bypasses `id -un` in Stage-2 (**P2-4**); `GV` accepts `NaN`/`Infinity`/duplicate keys/bare strings in `.json` and Stage-2 `NMR` permits unviewed arbitrary `*.csv`/`*.json` and `*.in.incomplete_*` (**P2-3**).
  - *Verified clean:* θ `RX` `jstrs()` properly scans JSON keys, nested values, duplicate/shadowed keys, and `\uXXXX` escapes; `SYM` (75 chars) contains 0 control/format/BiDi/combining chars and rejects every dangerous class tested; `RAW_SHA256SUMS` enforces strict 1-to-1 lowercase `<64hex>  <name>`; **0 false rejections** across 496 real `.out`/`.err` files in `db/raw/`, real commit `0be078d00` (`gbrlx010_402147`), Stage-2 scripts, and realistic 13+1 θ V1 outputs (including `tqdm`/`\r` lines and `kgy` hostname/username via `ok_name`).

- **P2 (What the person sees):**
  - For every file matched by `VWR` (Stage-2 `.txt`/`.log`/`.err`/`.tainted` + `.incomplete_<ts>`; θ `.txt`/`.log`), `gv()` reads blobs directly from the immutable commit, escapes `\`→`\\`, `\r`→`\r`, `\t`→`\t`, prefixes every line with `<file>:<line>  `, blocks all C0/C1/BiDi/Unicode line-break chars, prints `== 안 보인 파일` explicitly, and hashes the exact `$TMP/view` bytes into `VH` while pinning `$PS:$DST == $C:$DST` and `D`/`DG`. Displayed text cannot diverge from pushed bytes and empty/wrong/EOF inputs safely refuse.
  - Only gaps: over-broad Stage-2 `NMR` hides arbitrary `*.csv`/`*.json`/`*.in.incomplete_*` (**P2-3**), and Stage-2 push ignores `cat "$TMP/view"` status (**P3-3**).

- **P3 (Old collection commit `39c993af3` → new push block `1957613ef`):**
  - **Both Stage-2 and θ verified end-to-end with real `39c993af3` blocks (`b940f561ac8b974b`, `2f4e2bc8dea73e93`):**
    - Stage-2 passed all 12 live matrices (real `220390aeb → 1957613ef` branch transition, `111` 29 files / 4 receipts / 0 postcheck / 4 proof lines, `010r1` ok & `STOPPED.txt`, `110` `.incomplete_*` & `.tainted`, `RC=5` R0 stop, missing `sacct`, on both full and `--filter=blob:none` partial clones with `0` extra blobs fetched) and clearly refused bad old commits (ANSI ESC, broken JSON, stray `.md`).
    - θ passed the full chain `old §4 (evac) → new §4-1 (friendly) → new §5` on realistic 13-file V1 runs (confirming `220390aeb` is an ancestor of `1957613ef`), and cleanly blocked all 5 negative handoffs (ANSI ESC, ZWSP, broken `progress.json`, `status: "closed"` on remote card, diverged `evac`).

- **P4 (Right before the push & partial-clone tree rebuild):**
  - Ancestor checks, remote seal / card `V1_기록_봉인` + `status` (17 negative variants tested), existing `$DST` (dir, file, parent-as-file, sibling prefix `${DST}0`), TOCTOU advance/rewind via `--force-with-lease`, and Stage-2's partial-clone `read-tree` + `update-index --index-info` + `write-tree --missing-ok` (tested with Hangul+spaces, quotes, backslashes, tabs, `100755`, `120000`, `160000` submodules, and `0` extra blobs fetched) are **all solid**.
  - **Only wrong-destination hole:** inherited `GIT_CONFIG_GLOBAL`/`SYSTEM`/`NOSYSTEM` and `remote.origin.pushurl`/`pushInsteadOf` silently redirect push to another repo (**P2-1**).

- **P5 (New silent wrong paths, shell hygiene, `gv()`, Python 3.6 + `LC_ALL=C`):**
  - Shell resets (`IFS=:`, `set -C -f -e -u -o pipefail`, `nocasematch`/glob opts, `GIT_DIR`/`GIT_WORK_TREE`, `readonly GLOBIGNORE`, aliases, `umask`, `core.autocrlf`, `core.quotepath`), `$TMP` (`0700`) cleanup, `gv()` failure cleanup (no local ref, worktree removed), and Python 3.6 AST + `LC_ALL=C` execution all verified clean.
  - New/remaining silent paths: θ `## 5.` skipping remote `$OT:$CARD`/`$OT:$D` verification (**P1-2**), `GIT_CONFIG_GLOBAL`/`pushurl` (**P2-1**), θ `## 5.` missing `100644`/`! -L` (**P2-5**), `commit.gpgsign=true` stranding/dirtying collect worktrees (**P2-6**), and θ `## 4-1.` L702 `CR` under Python 3.6 + `LC_ALL=C` (**P3-6**).
