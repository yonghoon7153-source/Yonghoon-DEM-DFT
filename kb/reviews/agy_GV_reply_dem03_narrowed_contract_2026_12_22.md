---
title: "agy GV 회신 (⚑보조) — DEM 요청문 03 회수 · push 블록 좁힌 계약 재확인 (1957613ef) — 전송 조건부 GO · 새 회수 조건부 GO · θ §5 NO-GO (고치면 GO) · P0 0 · P1 2 (2 단계 글자 검사의 IPv6 두 꼴 · θ §5 의 원격 대조) · P2 6 · P3 7"
date: 2026-12-23
updated: 2026-12-23
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, agy, reply, letter]
letter: GV
track: wad
channel: agy
kind: reply
status: "수령 2026-12-23 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 52 항목 → kb/reviews/agy_GV_reply_evidence_2026_12_22/ · ZIP sha256 fc5f23f233d0a1cf… 사용자가 적은 값과 같음 · SHA256SUMS 51 일치 · 회신 원문 sha256 1bdfb41baf9d8dba…) · ⚑보조 · 우리 재현 · 대조표 claude_GV_reconcile_dem03_narrowed_contract_2026_12_23.md"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GV_prompt_dem03_narrowed_contract_2026_12_22.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GV_reply_evidence_2026_12_22/` · 대조표 claude_GV_reconcile_dem03_narrowed_contract_2026_12_23.md (작성 중 — 고친 블록을 합칠 때 같이 올린다)

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 붙여 넣은 agy 창 요약 (업로드 경로만 뺌).
> 원문의 줄 번호 · 지문은 `1957613ef` 기준이다 — 고친 블록의 지문은 대조표에.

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

---

## 부록 — agy 창 요약 (사용자가 붙인 글 · 업로드 경로만 뺌)

* M7(i) — 신 push 블록(`f8f44d03466603b7`, `0d22dd450a64a2eb`)으로 `111`, `θ V1`, `010r1`, `110` 로컬 회수 커밋 push: conditional GO
   * 조건: (1) P2-1 2줄 패치(`GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM`/`GIT_CONFIG_NOSYSTEM` `unset` + `fetch URL == push URL` 확인) — 또는 기존 `111`/`θ V1`을 편집 없이 바로 push할 경우 같은 셸에서 `GIT_CONFIG_*` 미설정 및 `git remote get-url --all origin` = `git remote get-url --push --all origin` 직접 확인; (2) `θ V1`도 워크스테이션에서 stdin 닫은 사전 미리보기(`111`과 동일)를 먼저 돌려 문자·카드 일치 확인; (3) 출력된 자유형 로그 전 줄과 `== 안 보인 파일` 목록을 육안 확인 후 8자리 코드 입력; (4) `010r1`·`110`은 M7(ii) 조건으로 회수 후 push.
* M7(ii) — 신 회수 블록(`31e07e2d44790a0e`, `3653a2b472a84b68`)으로 신규 회수 실행: conditional GO
   * 조건: `010r1`·`110` 회수 전 P1-1(2단계 `rd.py` 리터럴 IPv6 우회 2종), P2-1(`GIT_CONFIG_*` `unset`), P2-2(θ `RX` `ips_in` 비-hex 문자 인접 IPv6), P2-4(`id -un` 우선), P2-6(`-c commit.gpgsign=false`) 반영 권고(추가 권고: P2-3 엄격한 JSON 및 2단계 `NMR` 축소).
* M7(iii) — 신 θ `## 5.` 판정 블록(`fd6ab14db1e8c64b`): NO-GO (현행 원문 기준; 클라우드 실행 전 P1-2 — 원격 `origin/$B`의 `$OT:$CARD` `V1_기록_봉인`/`status` 및 `$OT:$D == $CC:$D` 검증 — + P2-1 + P2-5 `100644`/`! -L` 패치 시 GO).

산출물 (체크섬 · 위생 검증 완료)

* 독립 회신 전문: agy_GV_reply_dem03_collection_push_2026_12_22.md (`19,071 B`, `sha256=1bdfb41baf9d8dba2a2d8afa8a30992cb4259ee0cd71182992c7a09984a8dc4b`)
* 독립 재현 증거 ZIP: agy_GV_evidence_2026_12_22.zip (`124,758 B`, `sha256=fc5f23f233d0a1cf8567d3896f99f7753c2ce239487dde7b519c674fc24e6787`, 52개 항목 · `testzip` 통과 · `sha256sum -c --strict --quiet SHA256SUMS` 통과 · RFC 시험 주소만 사용 · 개인경로 0건)
* 검증 범위 (`1957613ef` & `39c993af3`): 8/8 블록 지문 일치, 공용 `GV` 4개 블록 바이트 동일(`f7afb7e737691588`), 기준 테스트 6종 1,068/1,068 전부 통과(`stage2` 357/357 · `010_rerun` 79/79 · `111_preserve` 16/16 · `theta_block` 461/461 · `pins` 81/81 · `precheck` 74/74). 생산 UMA/DFT·잡 제출·저장소 변경·분리일 값·타 GV 회신 열람 모두 0건(임시 샌드박스 `/tmp/gv_agy_*` 정리 완료).

발견 사항 (P0–P3 · 기준 `1957613ef`)
P0 — 없음.
P1 (2건)

1. P1-1 · 2단계 `rd.py` 리터럴 IPv6 검사(`ip_hits` + `v6_in`)가 두 가지 리터럴 IPv6 형태를 통과시킴 [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:342-379` (핵심 `:353-359`, `:372-378`).
   * 실패 사례:
      1. hex/숫자로 끝나는 단어 뒤 점(`.`)으로 구분된 2-콜론 IPv6: `node1.2001::7`, `hosta.2001::7`, `server0.fe80::1`, `v6.::1` 모두 `rd.py check`에서 `rc=0` 통과(`x.::1`은 차단). `[0-9A-Fa-f:.]+`가 앞 단어의 끝 hex/숫자와 `.`까지 묶어 `s`가 단어 안으로 밀리면서 `:375`(`t.count(b":") == 2 and WCH.match(b[s - 1:s])`)가 C++ `a::b`로 오판해 전체를 건너뜀(`:363`의 "앞에 점이 오면 안 붙은 것"과 모순).
      2. hex 문자로 시작하는 단어가 바로 뒤따르는 IPv6: `2001:db8::1234cpu`, `2001:db8::1234end`, `2001:db8::1234err`, `2001:db8::1234a`, `2001:0db8:0:0:0:0:0:1234abc` 모두 `rc=0` 통과(`2001:db8::1234node`는 차단). 탐욕적 `[0-9A-Fa-f:.]+`가 뒤 `[a-fA-F]`를 흡수해 마지막 그룹이 5자리 이상이 되는데 `v6_in`이 `:`/`.` 위치만 자름.
      * 숨김 파일(`.out`, `.csv`, `.json`)에 들어가면 사람 눈에도 안 보이고 그대로 통과.
   * 최소 수정: `prev_wch = bool(WCH.match(b[s - 1:s]))`를 `v6_in(t, prev_wch)`에 넘겨 `i == 0 and prev_wch and c.count(b":") == 2`일 때만 `a::b` 제외를 적용하고, 마지막 `:` 뒤 그룹이 4자리를 넘으면 `last_colon + 5`(직전이 `:`이면 `last_colon + 1`도)를 `en`에 추가.
2. P1-2 · θ `## 5.` 판정 블록이 `V1_기록_봉인`(`status`)과 `$D`를 로컬 `HEAD`에서만 검사하고 원격 `origin/$B` (`$OT`)와 대조하지 않음 [`reproduced`]
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:813-818, 832-833`.
   * 실패 사례: `L813`에서 `origin/$B`를 `$OT`로 가져오고 `L816`에서 `$CC`가 `$OT`의 조상인지만 확인한 뒤, `L818`(`HEAD:$D == $CC:$D`), `L832`(`HEAD:$CARD`의 `$CR`), `L833`(`HEAD:kb/open_items.md`)를 전부 로컬 `HEAD` 기준으로만 검증함. 재현 3건 모두 `rc=0`으로 통과해 `v1_gates.json` + `SHA256SUMS`를 발행함: (a) 원격 `origin/$B`에서 카드 `status: "closed"`로 닫혔는데 낡은 로컬 `HEAD`는 `"active"`, (b) 원격 `"closed"`를 받은 뒤 로컬 미push 커밋으로 `"active"` 복원, (c) 원격 `origin/$B`에서 `$D`가 수정됐는데 로컬 `HEAD`는 `$CC`에 머문 상태.
   * 최소 수정: `L818`에 `[ "$(git rev-parse -q --verify "$OT:$D")" = "$(git rev-parse -q --verify "$CC:$D")" ]`(권장: `git merge-base --is-ancestor "$OT" HEAD` 병행) 추가, `L832`에서 `$OT:$CARD`도 `$JT/ocard.json`으로 꺼내 `python3 -I -c "$CR" "$JT/ocard.json" "gbthv1_$ID" "$SHA"` 실행.

P2 (6건)

1. P2-1 · 5개 블록 전부에서 `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM`/`GIT_CONFIG_NOSYSTEM`이 `unset $(git rev-parse --local-env-vars)`를 통과하고, 양쪽 push 블록이 `fetch URL == push URL`(`remote.origin.pushurl`·`pushInsteadOf`)을 대조하지 않음 [`reproduced`]
   * 위치: `stage2:309, 753, 773, 781`; `theta:490, 675, 699, 710, 807, 813`.
   * 실패 사례: 양쪽 push 블록 모두 `GIT_CONFIG_GLOBAL`(`url.<B>.pushInsteadOf`) 또는 `remote.origin.pushurl`이 있으면 `③`은 진짜 `origin`을 검사하고 `④`는 엉뚱한 저장소 `<B>`로 push한 뒤 로컬 ref를 삭제하고 `✅`(`rc=0`)를 출력함. θ `## 5.`에서는 `GIT_CONFIG_GLOBAL`(`insteadOf`)이 `git fetch origin`을 다른 저장소로 우회시킴.
   * 최소 수정: 5개 블록 `unset`에 `GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM` 추가; 양쪽 push 직전 `[ "$(git -C "$R" remote get-url --all origin)" = "$(git -C "$R" remote get-url --push --all origin)" ]` 검사 추가.
2. P2-2 · θ `RX` `ips_in()`이 비-hex 영문자(`[G-Zg-z]`)에 바로 붙은 IPv6 및 단어 뒤 `::` 형태를 놓침 [`reproduced`]
   * 위치: `theta:309-327, 362-363`.
   * 실패 사례: `ip2001:0db8:0000:0000:0000:0000:0000:0001`, `2001:0db8:...0001z`, `2001:db8::1z`, `host::ffff:c000:0201`, JSON 내부 `{"peer": "ip2001:0db8:..."}` 모두 `rc=0` 통과(`ip192.0.2.1z`는 차단). 숨김 파일(`v1_uma_energies.json`, `progress.json`, `gpu_ours.csv`)에서 미검출.
   * 최소 수정: `ips_in`에서 `w[i:i+2] == "::"`일 때 `a`에 `i`, `b`에 `i+2`를 포함하고 `w` 내부 `[0-9A-Fa-f:.]+` 조각(`:` ≥ 2, 단독 `::` 및 양옆 비-hex 단어에 낀 1-hex `x::y` 제외)을 검사.
3. P2-3 · 공용 `GV` `.json` 검사가 `NaN`/`Infinity`/중복 키/단독 문자열을 허용하고, 2단계 `NMR`/`VWR`이 임의 `*.csv`/`*.json` 및 미사용 `*.in.incomplete_*`를 숨김 [`reproduced`]
   * 위치: `stage2:254, 284-288, 698, 728-732`; `theta:413-417, 623-627`.
   * 실패 사례: 4개 블록 전부 `json.loads(t)`가 `{"x": NaN}`, `{"x": Infinity}`, `{"x": 1, "x": 2}`, `"bare secret string"`을 `rc=0` 통과; 2단계 `NMR`은 임의 이름의 `.csv`/`.json`과 미사용 `NN_*.in.incomplete_<ts>`를 허용하되 `VWR`에서 제외해 내용 미열람.
   * 최소 수정: `GV`에 `parse_constant` + `object_pairs_hook` + `isinstance(obj, (dict, list))` 추가; 2단계 `NMR`의 `.csv`/`.json`을 실산출 목록으로 한정하고 `.incomplete_*`를 `(?:out|err|receipt|postcheck)`에만 허용.
4. P2-4 · 2단계 회수 `U=${USER:-$(id -un)}`이 실제 `id -un`보다 오래된/불일치 `$USER`를 우선함 [`reproduced`]
   * 위치: `stage2:313`.
   * 실패 사례: `USER=staleuser`, `id -un`=`realacct`일 때 숨김 파일 `02_open_relax_r1.out`에 리터럴 `realacct`가 남아 있어도 `rc=0`(`✅ 회수 커밋 끝`) 통과.
   * 최소 수정: `U=$(id -un 2>/dev/null || printf '%s' "${USER:-}")`(서로 다르면 `$USER`도 함께 검사).
5. P2-5 · θ `## 5.`에서 `$CC`의 `100644` 모드 검사, 작업트리 `$D` 및 비봉인 파일의 `! -L` 검사, `done.txt`/`progress.txt` 존재 검사가 빠져 있음 [`reproduced`]
   * 위치: `theta:817, 819-821`.
   * 실패 사례: `$CC`에 `100755` 또는 `120000` 모드가 커밋됐거나, 작업트리 `$D` 또는 `node.txt`/`RAW_SHA256SUMS`/`.sha256`가 심볼릭 링크이거나, `done.txt`/`progress.txt`가 없어도 `## 5.`가 `rc=0` 통과.
   * 최소 수정: `L817`에 `git ls-tree -r "$CC" -- "$D"` 모드 `100644` 단일 일치 확인, `L819`에 `[ ! -L "$D" ]` 및 루프 내 `[ ! -L "$f" ]` 추가.
6. P2-6 · `commit.gpgsign=true` 환경에서 양쪽 회수 블록의 `git commit`이 실패하며 워크트리가 잔류/오염됨 [`reproduced`]
   * 위치: `stage2:673`; `theta:252, 536, 562, 572`.
   * 실패 사례: 2단계 회수는 `~/work/wt_fetch$J` 잔류; θ `## 4.`는 `~/work/wt_gbth`에 스테이징된 `$DST`가 남아 `L572` 안내대로 재실행하면 `L536`("커밋 안 된 변경이 있다")에서 즉시 막힘.
   * 최소 수정: `stage2:673` 및 `theta:252`(`GI`)에 `-c commit.gpgsign=false` 추가(가능하면 θ `## 4.`도 임시 `GIT_INDEX_FILE` + `commit-tree`로 `$W` 오염 원천 차단).

P3 (7건 · 모두 fail-closed / 운영 다듬기)

1. P3-1 [`reproduced`] `stage2:606-607, 758-759` — 개행 포함 `$J`/`$EXP`/`$D`가 `grep -qxE` 통과(하위 단계에서 차단). 수정: 순수 bash `case` + `${#D} = 64`.
2. P3-2 [`reproduced`] `stage2:653, 665` — ⑤(`rd.py check`) 실패 시 미커밋 `~/work/wt_fetch$J` 잔류(⑥ `gv` 실패는 정리). 수정: ⑤ 통과 뒤 `$W` 생성 또는 실패 시 정리.
3. P3-3 [`read only`] `stage2:769` — `cat "$TMP/view"` 종료코드 무시. 수정: `cat "$TMP/view" && [ "$VRC" = 0 ]`.
4. P3-4 [`reproduced`] `stage2:771` — 확인 코드 EOF(개행 없음) 공백 처리 비대칭(fail-closed).
5. P3-5 [`read only`] `stage2:613, 653` — `pipefail` 꺼짐 상태에서 `ls-files -z | update-index --skip-worktree` 파이프 앞단 오류 마스킹(트리는 동일).
6. P3-6 [`reproduced`] `theta:492, 677, 702` — Python 3.6 + `LC_ALL=C`에서 `## 4-1.` `gv()`는 통과해 코드를 입력받은 뒤 `③ L702` `python3 -c "$CR"`에서 실패(fail-closed). 수정: `CR`도 임시 파일 + UTF-8 래퍼로 실행.
7. P3-7 [`reproduced`] `theta:834, 838-839` — `$O` 깨진 심볼릭 링크가 `L834` 통과 후 `mkdir` 실패; Python 크래시(exit 1) 시 `L838`이 `"0 통과 · 1 못 넘음"`을 먼저 출력한 뒤 `L839`에서 폴더 삭제·중단(fail-closed).

P1–P5 짧은 답변

* P1 (리터럴 게이트 · 오탐/미탐):
   * 미탐: 2단계 `rd.py` IPv6 2종(P1-1), θ `RX` 비-hex 인접 IPv6(P2-2), 2단계 `$USER` 우선(P2-4), `GV` JSON `NaN`/중복 키 및 2단계 넓은 `NMR`(P2-3).
   * 오탐 없음 확인: 75개 `SYM`은 전부 안전 가시 문자(제어/BiDi/결합/영폭 0개)이며 모든 위험 문자 클래스를 차단. `db/raw/` 실물 `.out`/`.err` 496개 + 실물 커밋 `0be078d00` + 2단계 스크립트 + θ V1 13+1 실물 형태(`tqdm`/`\r`/`kgy` 포함)에서 오탐 0건. θ `RX` `jstrs()`는 JSON 키·중첩값·중복/가려진 키·`\uXXXX` 전부 디코딩 검사, `RAW_SHA256SUMS`는 엄격 1:1 소문자 해시 검사 확인.
* P2 (사람이 보는 내용): `VWR` 해당 파일 전부는 불변 커밋에서 직접 읽어 `\`·`\r`·`\t`를 가시화하고 `<file>:<line>` 접두어와 `== 안 보인 파일` 목록을 합친 정확 바이트로 8자리 `VH`를 계산하며 `$PS:$DST == $C:$DST` 및 `D`/`DG`로 묶어 push 바이트와 달라질 수 없음(빈/오타/EOF 입력 전부 차단). 잔여 틈은 2단계의 넓은 `NMR` 숨김(P2-3)과 `cat "$TMP/view"` 종료코드 미확인(P3-3)뿐.
* P3 (구 회수 커밋 `39c993af3` → 신 push 블록 `1957613ef`): 실제 `39c993af3` 두 회수 블록(`b940f561ac8b974b`, `2f4e2bc8dea73e93`)을 실행해 끝-끝 검증 완료. 2단계는 `220390aeb → 1957613ef` 실브랜치 전환, `111`(29파일·4영수증·postcheck 없음·증명 4줄), `010r1`·`110`·`.incomplete_*`·`.tainted`·`STOPPED.txt`·`RC=5`·`sacct` 실패 등 12종 전수 통과(partial-clone 추가 다운로드 0개) + 불량 구커밋 명확 거부. θ도 `구 §4 (evac) → 신 §4-1 (friendly) → 신 §5` 정상 경로 통과 + 음성 5종(ANSI/ZWSP/깨진 JSON/원격 `closed`/분기된 `evac`) 전부 명확 차단.
* P4 (push 직전 원격 재검사 & partial-clone 트리 재구성): 조상 확인, 원격 봉인/카드 `V1_기록_봉인` + `status`(17종 음성 변형), `$DST` 충돌(폴더/파일/부모 파일/접두어 `${DST}0`), `--force-with-lease` TOCTOU 전진·후퇴 차단, 그리고 2단계 `read-tree` + `update-index --index-info` + `write-tree --missing-ok`(한글+공백, 따옴표, 백슬래시, 탭, `100755`, `120000`, `160000` 서브모듈, 추가 blob 다운로드 0) 모두 이상 없음. 유일한 목적지 우회는 P2-1(`GIT_CONFIG_GLOBAL`/`pushurl`).
* P5 (신규 무음 오류 경로·셸 위생·`gv()`·Python 3.6): 셸 옵션 초기화(`IFS`, `set -C/-u/-e/-o pipefail`, `nocasematch`/glob, `GIT_DIR`, 별칭, `umask`, `core.autocrlf/quotepath`), `$TMP`(`0700`)·실패 워크트리 정리, Python 3.6 AST + `LC_ALL=C` 동작 확인. 신규/잔여 경로는 P1-2(θ `## 5.` 원격 카드/`$D` 미검증), P2-1, P2-5, P2-6, P3-6.
