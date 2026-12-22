---
title: "agy GU 회신 (⚑보조) — DEM 요청문 03 GT 고친 묶음 재확인 (7c8400ae7) — (i) 2 단계 회수 + push NO-GO · (iv-a) θ §4 · §4-1 NO-GO · (iv-b) §5 조건부 GO · (iv-c) V1 런 GO · P0 0 · P1 6 · P2 10 · P3 9"
date: 2026-12-21
updated: 2026-12-22
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, agy, reply, letter]
letter: GU
track: wad
channel: agy
kind: reply
status: "수령 2026-12-22 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 48 항목 반입 → kb/reviews/agy_GU_reply_evidence_2026_12_21/ · SHA256SUMS 47 --strict 일치 · 회신 원문 sha256 80bff227323a6cbb… · 시험용 주소 · 가짜 이름만) · ⚑보조 · 대조표 claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GU_prompt_dem03_gt_fix_bundle_2026_12_21.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GU_reply_evidence_2026_12_21/` (ZIP sha256 `2ec8d1531a0cc1d7…`) · 대조표 `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md`

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 붙여 넣은 agy 창 요약 (맨 앞의 첨부 파일 경로만 뺐다).

# [Independent Blind Review · agy] DEM Request 03 · Letter GU (`7c8400ae7`)

## M6 Verdicts

- **(i) Stage-2 collection v2 (`b940f561ac8b974b`) + push block (`b0903319a929267e`): `NO-GO`**
  - Five reproduced P1 defects break the GU contract (neither stopped nor listed, exclusion bypass, or disabling hard stops + starving `파일:줄`/`gbv`):
    - Three shared `flines` bypasses (`P1-1` `lspan` early `)` break on pure multiline CommonMark links, `P1-2` `FXD`/`REFDEF` container/multiline refdef escape/CR gap, `P1-3` `hspan`+`TAG` quote desync) leave secret-bearing lines **neither stopped nor listed**;
    - `P1-4` breaks the `collect_<J>.txt` exclusion via an unstripped `\n` in `.EXIT` filenames (**0 format lines**, pushes verbatim to `origin`) and via a zero-newline cross-line link split across `EXIT_LEFT=` / `SKIPPED=`;
    - `P1-5` disables all stripped-form hard stops file-wide on a single mid-line `\r` (`L1106`) and allows global `FCAP=200` to starve later lines/files out of both `파일:줄` and `gbv`.
  - Plus reproduced P2 gaps: `GIT_DIR`/`GIT_INDEX_FILE` hijacking both blocks (`P2-1`), caller `set -C` breaking both blocks (`P2-2`), `case $N` running before `shopt -u nocasematch` (`P2-3`), and `hspan` blank-line HTML5 comment clamping (`P2-4`).
- **(iv-a) θ `§4` collection (`2f4e2bc8dea73e93`) + `§4-1` push block (`c0e6cc973a3afdec`): `NO-GO`**
  - Shares the exact three reproduced `flines` P1 bypasses (`P1-1`, `P1-2`, `P1-3` — all reproduced through θ `scan` + `flines` with `rc=0`, neither stopped nor listed).
  - Plus `P1-6`: θ's `.json` `viewcmd` (`grep -aoE` without `LC_ALL=C`) silently drops strings containing invalid UTF-8 bytes, multiline JSON strings, and unquoted trailing bytes in malformed `progress.json`.
  - Plus reproduced P2 gaps: raw-byte `sed`/`git show` terminal concealment in θ `viewcmd` (`P2-5`), `U4` `CR` ignoring `status: void/superseded/draft` (`P2-6`), missing `shopt -u nocasematch` across all 4 θ blocks (`P2-7`), and `gq` missing `RC=0\xff` under `C.UTF-8` (`P2-8`).
  - Note: fixing `§4`/`§4-1`/`§5` does **not** touch the frozen runner (`e26c1da775374e9c`) or any pin region.
- **(iv-b) θ `§5` judge block (`86ec08ab97ef187c`, reading registered pair): `conditional GO`**
  - **0 P0 / 0 P1**; `CR` blocks all 22 structural U4 attacks, `VOID` overrides the card, and full E2E (`4a09b2d70` → `§4` → `§4-1` → `§5` + real `gb_theta_uma.py v1-judge`) passed cleanly.
  - **Conditions:** (1) run in a clean default shell (`nocasematch` off, `GIT_DIR` unset — until `P2-7` adds `shopt -u nocasematch nullglob failglob nocaseglob; set +f; unset GLOBIGNORE GIT_DIR` to `§5` `L1110`), and (2) confirm the active card's single `V1_기록_봉인*` record is active (until `P2-6` enforces `status == active` in `CR`, shared with `§4`). Both fixes are 1–3 lines and can land alongside `§4`/`§4-1`.
- **(iv-c) 12-21 V1 run (`gbthv1_20261221_063048`, made with `§2 c382d2de11c1db4e` + frozen runner `e26c1da775374e9c`): `GO`** — unchanged; all 4 pin regions, all 6 pinned code files, and all 19 Stage-1 inputs are byte-identical across GS (`4a09b2d70`), GT (`bd8e7d0cf`), and GU (`7c8400ae7`). Preserve as-is; keep runner frozen until V1 is collected, then apply GS S18/S19 fixes as planned.
- **(ii) Automatic reading & (iii) `010r1` (`48255005215b2b79`) / `110` (`6a5695e56e9ca49c`) submit blocks:** Unchanged since GT (`bd8e7d0cf..7c8400ae7` diff empty; `test_gbrlx111_preserve_block.sh` 16/16, `test_stage2_submit_blocks_v2.sh` 168/168); no new reason to change them.

---

## Verification Scope & Pin Check (`7c8400ae7`)

- **Isolation & hygiene:** Audited strictly in an isolated read-only detached checkout (`/tmp/gu_review_7c8400ae7`) at `7c8400ae7`. Zero jobs submitted, zero production UMA/DFT runs, zero repository edits, zero separation-work values read or written, zero other GU replies read (none exist in repo). All probes and outputs use RFC test addresses only (`192.0.2.x`, `2001:db8::/32`, `example.invalid`).
- **Pins:** **17/17** file SHA-256 hashes and **11/11** block bash-fence fingerprints match Letter GU verbatim. Precheck's 6-line doc diff (`bd8e7d0cf..7c8400ae7`) updates prose only (`L18,28,39`); its bash fence (`899dd027ce9b9245`, `L45-L87`) is byte-identical. All 12 declared-unchanged code/harness/submit/preserve files have empty `bd8e7d0cf..7c8400ae7` diff.
- **Included suites reproduced independently:**
  - `tools/wad/test_stage2_fetch_block_v2.sh`: **602/602 (`rc=0`)**
  - `tools/wad/test_gbrlx010_rerun_e2e.sh`: **79/79 (`rc=0`)**
  - `tools/wad/test_theta_v1_kgy_block.sh`: **491/491 (`rc=0`)** under `unshare -Upf --map-current-user --mount-proc`
  - `tools/wad/theta_v1_kgy_pins.py`: `--selftest` **81/81**, `--check` `rc=0`, `--write` **0 diff**
  - `tools/wad/test_theta_v1_kgy_precheck.sh`: **74/74 (`rc=0`)**; `--mutate` **55/55 red** (baseline asserted first)
  - `tools/wad/test_gbrlx111_preserve_block.sh`: **16/16 (`rc=0`)**; `tools/wad/test_stage2_submit_blocks_v2.sh`: **168/168 (`rc=0`)**

---

## Findings (P0–P3 at `7c8400ae7`)

### P0 — None

No P0 defect (scientific corruption, wrong-code/wrong-input execution, pin mismatch, or push-block uploading unreviewed content under an honest digest without a collection-side bypass) was found.

---

### P1 — Neither-Stopped-Nor-Listed Format Bypasses, Exclusion Bypass & View Data Loss (6 Items; all `reproduced`)

1. **P1-1 · Shared `lspan` early `)` break on multiline inline links leaves closing secret line neither stopped nor listed (Stage-2 & θ)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:866-870`; identical in `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:441-446,663-675`
   - **Concrete failing inputs (pure ASCII LF CommonMark 0.31.2 §6.3, zero escapes):**
     - Stage-2:
       ```markdown
       [192](https://example.invalid
       "note (1)"
       ).0.2.8
       ```
       (also `[al](\nhttps://example.invalid/a(1)\n)ice` and `[192](\n<https://example.invalid/)>\n).0.2.8`)
     - θ & Stage-2 (blockquote variant also bypassing θ `PEV`):
       ```markdown
       > [192.](http://example.invalid
       > "a)b
       > ")0.2.1
       ```
       (also `> [al](...\n> "a)b\n> ")ice` and `> [no](...\n> "a)b\n> ")de01`)
   - **Why it fails:** `lspan(ls)` stops scanning continuation lines after an unclosed `](` at the first line containing any `)` (`if ")" in ls[j]: break`), even when that `)` is inside a quoted title (`"note (1)"`), balanced destination parens (`a(1)`), or `<.../)>`. In θ, `cm()` fails on `> `, then `links()` falls back to `PEV` which pairs line 1's `(` with line 2's `)` inside `"a)b` (`odd=False`, `rc=0`). Line 3 (`).0.2.8`, `)ice`, `> ")0.2.1`) is **neither stopped nor listed** (and omitted by `gbv`/`viewcmd`).
   - **Smallest fix:** Remove `if ")" in ls[j]: break` so an unclosed `](` lists all remaining non-blank lines in the paragraph (matching `hspan`), or track quoted-title and balanced-paren depth across lines.

2. **P1-2 · Shared `FXD` backslash-escape / trailing-CR/FF gap + `REFDEF`/`DEF` container/multiline gap leaves shortcut `[...]` target lines neither stopped nor listed (Stage-2 & θ)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:519,787,876-877`; identical in `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:350,549,680-681`
   - **Concrete failing inputs:**
     ```markdown
     [192].0.2.8

     > [192]: https://example.invalid "a\"b"
     ```
     and multiline container form:
     ```markdown
     > [192.0.
     > ]: /x "a\"b"
     >
     > [192.0.]2.1
     ```
     (Also reproduces with `'a\'b'`, `(a\)b)`, `<https://example.invalid/\>>`, trailing `\r` or `\x0c`, `- ` / `1. ` list containers, `[192\n]: ...`, `[192][a\nb].0.2.8`, username `alice`, host `node01`, home `/home/alice`, and IPv6 `2001:db8:0:0:0:[0:0:]7`.)
   - **Why it fails:** `REFDEF`/`DEF` match only top-level single-line `^ {0,3}\[...\]:`, so neither scanner resolves these valid CommonMark 0.31.2 reference links (`rc=0`). Meanwhile `FXD` (`<[^<>]*>`, `"[^"]*"?`, `'[^']*'?`, `\([^()]*\)?`, `[ \t]*$`) fails on backslash-escaped delimiters (`\"`, `\'`, `\)`, `\>`, `\<`) and trailing `\r`/`\x0c`, so `any(FXD.search(x) for x in ls)` is `False`. Only the refdef line itself (containing no IP/name) is listed via `FXB`/control; the secret-bearing target line (`[192].0.2.8`, `[al]ice`, `[192.0.]2.1`) is **neither stopped nor listed**.
   - **Smallest fix:** Permit escaped characters in `FXD`: `<(?:[^<>\\]|\\.)*>`, `"(?:[^"\\]|\\.)*"?`, `'(?:[^'\\]|\\.)*'?`, `\((?:[^()\\]|\\.)*\)?`, and allow `[ \t\r\x0c\x0b]*$` at line end; also extend `lspan` for unclosed `][` and `REFDEF`/`DEF` for container/multiline refdefs.

3. **P1-3 · Shared `hspan` + `TAG` quote-desynchronization bypass in CommonMark 0.31.2 & HTML5 leaves closing secret line neither stopped nor listed (Stage-2 & θ)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:847-858`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:341,651-662`
   - **Concrete failing input:**
     ```html
     <a " 192.<b y="
     >
     ">0.2.1
     ```
     (Also `<a x=a"b> 192.<b y="\n>\n">0.2.1`, `<a " al<b y="\n>\n">ice`, `<a " no<b y="\n>\n">de01`.)
   - **Why it fails:** CommonMark 0.31.2 (`<a "` literal + valid raw HTML open tag `<b y="\n>\n">`) and HTML5 (`<a x=a"b>` + `<b y="\n>\n">`) both render contiguous `192.0.2.1` (`alice`, `node01`). `TAG` matches `" 192.<b y="` as a quoted attribute and deletes `192.`, so both scanners return `rc=0`. In `hspan`, `<a "` sets `q='"'`, `y="` clears `q=''`, the scan ends at line 2's `>`, and `i = max(e, j + 1)` jumps right past `<b`, leaving line 3 (`">0.2.1` / `">ice` / `">de01`) **neither stopped nor listed**.
   - **Smallest fix:** In `hspan`, advance `i = j + 1` (or restart at the first nested `<` inside `(j, e)`) for the generic tag branch so inner `<b ...>` spans are always scanned from their own `<`.

4. **P1-4 · Stage-2 `collect_<J>.txt` exclusion bypass via newline in `.EXIT` filename (`0` format lines, pushes to `origin`) + zero-newline cross-line link split** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:1176-1181,1239,1291`
   - **Concrete failing inputs (reproduced full E2E through collection v2 + push block):**
     - *Variant A (newline in `.EXIT` filename):* `$JD` contains `sub_dir/x\n[192].0.2.8\n\n> [192]: example.invalid\n.EXIT` (or flat `x\n[al]ice\n\n> [al]: example.invalid\n.EXIT`). `L1239` computes `X=$(cd "$JD" && find . -maxdepth 2 -name '*.EXIT' -printf '%P ')` **without** stripping `\n` (unlike `SK` next to it, which uses `tr '\n' ' '`). In `rd.py fmt` (`L1176-L1181`), lines of `collect_<J>.txt` not matching `^(?:STOPPED|TAINTED|EXIT_LEFT|SKIPPED)=` are skipped completely. Collection v2 exits `rc=0` with **`서식 목록 비었음` (`0` format lines)** and the push block pushes it to `origin` (`rc=0`).
     - *Variant B (zero-newline filenames):* `$JD` contains `s/[al](example.invalid "a.EXIT` and subdir `")ice`. In `collect_510111.txt`, line 10 (`EXIT_LEFT=...`) and line 11 (`SKIPPED=")ice(d) ...`) form one CommonMark paragraph rendering `alice`, while `rd.py fmt` calls `flines(v.group(1))` independently per line and **omits line 11** (`coll_rc=0`, `push_rc=0`).
   - **Smallest fix:** Strip/reject newlines and control chars in `X` (`L1239`), validate `collect_<J>.txt`'s exact 11-line schema (scanning any unexpected line), and run `flines()` across the multiline concatenation of dynamic `collect_<J>.txt` lines.

5. **P1-5 · Stage-2 `fbad` downgrade (`L1106`) disables stripped-form hard stops file-wide; combined with global `FCAP=200` (`L880,1194-1200`), leaks disappear from `check`, `파일:줄`, and `gbv`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:771,880,1106-1107,1194-1200`
   - **Concrete failing inputs:**
     - Line 1 `progress 10%\rprogress 100%` + Line 2 `192.0.<b>2.8</b> al<b>ice</b> nod<b>e01</b> 192.0.\x1b[31m2.8\x1b[0m`: without Line 1 `\r`, `check_rc=1` (3 hard stops); with Line 1 `\r`, `L1106` (`if sfx and fbad: break`) aborts all stripped-form scans for the entire file → **`check_rc=0`**.
     - Combined with 205 `\r` lines (3 early guard hits) + leak on Line 206 (or cross-file: `01_gb_relax.out` with 205 CRLF lines + `zz_note.txt` with `[192].0.2.8\n\n> [192]: https://example.invalid`): `zz_note.txt` (or line 206) gets **zero line numbers in `파일:줄` and zero `gbv` command** because `ent[:FCAP]` slices globally across all files alphabetically.
   - **Smallest fix:** Remove `if sfx and fbad: break` at `L1106` (let `VCAP=512` bound stripped-form work so formatted leaks still hard-stop), and allocate `FCAP` fairly per file (or emit a `gbv` helper to list overflow lines from `$CR:$DST/$fn`).

6. **P1-6 · θ `.json` `viewcmd` silently drops strings with invalid UTF-8 bytes, multiline strings, and unquoted text in malformed JSON** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:695,703-704`
   - **Concrete failing input:** `progress.json` (optionally collected at `L892`, never JSON-validated by `§4`) containing `b'{"k": "secret_with_bad_utf8_\x80_tail", "multi": "lineA\nlineB_hidden"}\nunquoted_tail_123\n'`.
   - **Why it fails:** `fmt` flags `progress.json` (`:1`, `:2`, `:json`) and prints `git show ... | grep -aoE '"([^"\\]|\\.)*"' | awk 'n[$0]++ == 0'` without `LC_ALL=C`. Under `LC_ALL=C.UTF-8`, GNU `grep` fails on `\x80` inside `[^"\\]`, desynchronizes quotes, and outputs only `"k"`, `", "`, `": "` — silently hiding `"secret_with_bad_utf8_\x80_tail"`, `"lineA\nlineB_hidden"`, and `unquoted_tail_123`. Even with `LC_ALL=C`, multiline strings and unquoted trailing text in malformed `.json` are omitted.
   - **Smallest fix:** Replace the `.json` `grep` pipeline with a `python3 -I` viewer that parses valid JSON (`object_pairs_hook=lambda kv: kv`) and prints `\u{...}`-escaped unique strings (still hiding numeric values in `v1_uma_energies.json`), falling back to `\u{...}`-escaped flagged lines when JSON parsing fails.

---

### P2 — Environment Hijack, Caller Shell Hazards, Raw-Byte Viewer, `CR` `status`, `gq` & Pins Generator (10 Items)

1. **P2-1 · Inherited `GIT_DIR` / `GIT_INDEX_FILE` / `GIT_WORK_TREE` hijack or corrupt collection and push blocks** [`reproduced` on Stage-2; `read only` on θ]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:444,1324`; `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:153,873,973,1110`
   - **Concrete failing state:** With `GIT_DIR=/other/.git`, Stage-2 push block silently pushes to `/other/.git`'s `origin` (`rc=0`, real `origin` untouched) and collection v2 writes `$CR` into `/other/.git`; `GIT_INDEX_FILE` overwrites caller's index; `GIT_WORK_TREE` breaks step ⑥ (`rc=1`). None of the four θ blocks unsets `GIT_DIR`/`GIT_WORK_TREE` either (`GIT_INDEX_FILE` is only scoped at `L995`).
   - **Smallest fix:** Add `unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR` to every subshell prologue.

2. **P2-2 · Caller `set -C` (`noclobber`) breaks Stage-2 collection (≥2 receipts) and push block (always)** [`reproduced` on Stage-2; `read only` on θ]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:444,1269,1324-1325` (also missing `set +C` in θ blocks)
   - **Concrete failing state:** Under `set -C`, Stage-2 collection fails on the 2nd receipt (`> "$TMP/want"` at `L1269`), and push block always fails on the 2nd `ck()` call (`> "$TMP/dt"` at `L1343`).
   - **Smallest fix:** Change `set +f` to `set +f +C` in the subshell prologues.

3. **P2-3 · Stage-2 `case $N` (`L443`) runs before `shopt -u nocasematch` (`L444`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:443-444`
   - **Concrete failing state:** With `shopt -s nocasematch` and `N=GBRLX111`, collection v2 succeeds (`rc=0`) and writes `refs/gbrlx/collect/GBRLX111_510111`, which the push block (`L1327`) then rejects (`rc=1`).
   - **Smallest fix:** Move `case $N` (`L443`) inside the `( ... shopt -u nocasematch ... )` subshell.

4. **P2-4 · `hspan(t)` clamps HTML comment scan to next blank line (`pe`), leaving HTML5 blank-line comment closing line unlisted** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:825,832,836`; identical in `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:629,636,640`
   - **Concrete failing input:** `192.0.<!--\n\n-->2.8\n` (an HTML5 renderer joins this into `192.0.2.8`; `check_rc=0`, `flines=[1]`, Line 3 `-->2.8` unlisted).
   - **Smallest fix:** Search to `len(t)` (instead of `pe`) for `<!--`, `<![CDATA[`, and `<?` in `hspan(t)`.

5. **P2-5 · θ non-JSON `viewcmd` emits raw unescaped bytes via `sed -n` / `git show` (terminal concealment & missing-NL gap vs Stage-2 `VIEW`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:705-708,780`
   - **Concrete failing input:** Flagged lines containing `\r` (`192.0.2.1\rharmless_overwrite`), ANSI CSI (`\x1b[8mhidden\x1b[0m`), NUL, bidi/Cf controls, or missing trailing newline (`<b>last</b>`). `sed`/`git show` writes raw bytes to the terminal (allowing visual concealment during human review and concatenating the next `== file` header). Also `:780` (`if not l and any(odd(s) ...)`) suppresses `"전체"` whenever any other line in the file is in `l`.
   - **Smallest fix:** Port Stage-2's `python3 -I` `\u{...}`-escaping line viewer (always terminating each printed line with `\n`) into θ's `viewcmd`.

6. **P2-6 · U4 `CR` in `§4 ②` and `§5 ②` ignores `status` and key-name qualifiers on `V1_기록_봉인*`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:861-871,1098-1108`
   - **Concrete failing state:** Card contains a single key `"V1_기록_봉인 (무효 · draft)": {"status": "void", "런": "gbthv1_20261221_120000", "봉인_sha256": "<sha>"}` (or `"superseded"`/`"draft"`, not in `VOID`). Unmodified full E2E chain `§4 → §4-1 → §5` passes (`rc=0`, `✅ 판정 끝`).
   - **Smallest fix:** In `CR`, if `"status"` is present in `v`, require `isinstance(v["status"], str) and v["status"].split(None, 1)[:1] == ["active"]` (matching `theta_v1_kgy_pins.py:149`), and reject void/draft/superseded markers in `ks[0]`.

7. **P2-7 · Missing `shopt -u nocasematch` in ALL 4 θ blocks (`§2`/`§4`/`§4-1`/`§5`) + missing glob/`GLOBIGNORE` reset in `§5`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:153-154,162` (`§2`), `:873-874,881` (`§4`), `:973-976` (`§4-1`), `:1110-1114,1118` (`§5`)
   - **Concrete failing state:** Under caller `shopt -s nocasematch`: `h64()` accepts uppercase 64-hex in all 4 blocks; `§4-1` accepts uppercase `DG` past stage ①; and `§5` accepts uppercase VOID seal `SHA=A574DC3A...`, bypassing BOTH `L1113` (`^[0-9a-f]{64}$`) and `L1114` VOID exact-match check (`[ "$b" = "$SHA" ]`). Also `§5` `L1110` omits `set +f && shopt -u nullglob failglob nocaseglob && unset GLOBIGNORE`.
   - **Smallest fix:** Add `nocasematch` to `shopt -u` at `L153`, `L873`, `L973`; add `set +f && shopt -u nullglob failglob nocaseglob nocasematch && unset GLOBIGNORE` to `§5` `L1110`; and add `case $o in *[!0-9a-f]*) return 1;; esac` inside `h64()`.

8. **P2-8 · V6 `gq` in `§2` (`L156`) and `§4 ①` (`L876`) misses `RC=0\xff` under `C.UTF-8` locale** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:156,876`
   - **Concrete failing input:** Unsealed `gbthv1_*` folder with `done.txt = b"RC=0\xffWALL_S=1\n"` under `LC_ALL=C.UTF-8` (Linux default). GNU `grep -aqE '^RC=0([^0-9]|$)'` rejects invalid UTF-8 byte `0xff` for `[^0-9]`, exits `1`, and silently bypasses `okrec` in both `§2` and `§4 ①`.
   - **Smallest fix:** Run `LC_ALL=C grep -aqE -- "$1" "$2"` in `gq()` (verified: matches both `RC=0\xff` and UTF-8 `^verdict=봉인 끝` by exact bytes).

9. **P2-9 · `theta_v1_kgy_pins.py` V7 `VOID_RUNS` and `_const` bypassed by standard Bash mutation forms (`--write` exits `0` on tampered runner)** [`reproduced`]
   - **Location:** `tools/wad/theta_v1_kgy_pins.py:115-119,238-241`
   - **Concrete failing inputs:** Appending `true && VOID_RUNS=''`, `false || VOID_RUNS=''`, `export VOID_RUNS=''`, `declare VOID_RUNS=''`, `unset VOID_RUNS`, `VOID_RUNS+=' extra'`, `if true; then VOID_RUNS=''; fi`, or `printf -v VOID_RUNS ''` (8 forms), or for `_const`: `CK=<real>; CK=0`, `true && CK=<fake64>`, `CODE_FILES=''`, `export WANT_PYTHON=9.9.9` (4 forms). All return `rc=1` on `--check` and **`rc=0` on `--write`**.
   - **Smallest fix:** Outside the single validated definition line (after stripping `#`-only comments), forbid any `(?:^|[;&|(\s])(?:(?:export|declare|typeset|local|readonly)\s+(?:-[A-Za-z]+\s+)*)?<NAME>\+?=` or `\b(?:unset|read|printf\s+-v)\b[^\n;]*\b<NAME>\b` for both `VOID_RUNS` and every `_const` variable.

10. **P2-10 · `theta_v1_kgy_pins.py` V7 uncaught `TypeError` (`rc=1`, misclassified as "stale") on nested non-string `GK_PINS_REL["sha256"]` values** [`reproduced`]
    - **Location:** `tools/wad/theta_v1_kgy_pins.py:246-254,264,318`
    - **Concrete failing inputs:** `GK_PINS_REL` = `{"sha256": {"tools/wad/gb_theta_uma.py": 123}}` (or `null`, `{"a":1}`) → uncaught `TypeError` at `L264` (`rc=1`, colliding with stale-pins exit code); `["a","b"]` writes list slice into table; broken JSON / `{"sha256": []}` silently downgrades to `gk=None`; and `L247` omits `object_pairs_hook=_nodup`.
    - **Smallest fix:** Catch only `FileNotFoundError` for missing-file fallback, load with `object_pairs_hook=_nodup`, and require `isinstance(gk, dict)` and `all(isinstance(k, str) and isinstance(v, str) ...)` else `raise Refuse(...)` (`rc=2`).

---

### P3 — Minor / Defense-in-Depth & Hygiene (9 Items)

1. **P3-1 · Stage-2 push block allows forged commits with empty subtrees (`4b825dc...`) under honest digest `D`** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:1308,1325,1331`. `ls-tree -r` / `diff-tree -r` omit empty trees (`4b825dc642cb6eb9a060e54bf8d69288fbee4904`). Fix: check `ls-tree -r -t` for empty tree OIDs and forbid nested `/` under `$DST/`.
2. **P3-2 · `git config commit.gpgsign=true` breaks Stage-2 collection at step ⑥** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:1301`. Fix: pass `-c commit.gpgsign=false`.
3. **P3-3 · `grep -qxE` on `$J` / `$D` passes multiline strings** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:1233,1328-1329` (downstream still fails closed). Fix: validate with `LC_ALL=C` `case`.
4. **P3-4 · Annotated tag at `$CR` / `$LR` pushes commit then fails ref deletion (`rc=1` after push)** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:1330,1345`; `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:979,1002`. Fix: verify raw ref OID equals peeled commit OID (`rev-parse -q --verify "$CR"` == `$C`).
5. **P3-5 · `§4-1` minor edge cases (missing `;` on `§4 :954`, `^{tree}` at `:989`, trailing `\n` at `:986`)** [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:954,970-972,986,989`. Prepending `ID=$ID DG=$DG` on line 1 before `set +H` fails (`rc=127`; print `ID=$ID; DG=$DG;`); `:989` omits `^{tree}` (blob at `$DST` with matching `DG`); `:986` `$(git log -1 --format=%B)` strips trailing `\n`.
6. **P3-6 · `§4 ①` reads `$JD/run.pid` without `reg` guard (FIFO hangs indefinitely)** [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:890`. Fix: guard with `reg "$JD/run.pid"`.
7. **P3-7 · Caller `set -o pipefail` SIGPIPE hazard at `§4` `L937` + empty-`$b` defense-in-depth at `§2` `L162` / `§4` `L881`** [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:162,881,937`. If `progress.txt` exceeds pipe buffer (>64 KB), `git cat-file | grep -qx` triggers SIGPIPE (`rc=141`) under `pipefail`; also guard `VOID` `$b` with `[[ $b =~ ^[0-9a-f]{64}$ ]]`.
8. **P3-8 · Frozen precheck (`899dd027ce9b9245`) bypassable via `readonly GLOBIGNORE`** [`reproduced`, pre-existing] — `dem_req03_theta_v1_kgy_precheck_2026_12_18.md:46` uses `;`-separated `unset GLOBIGNORE` (whereas GU `§2`/`§4`/`§4-1` chain `&&` and fail closed). Noted as pre-existing in the frozen precheck.
9. **P3-9 · Stale callout calling `§2` "GS-B 판"** [`read only`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:88-89` (V2 and V12 wording elsewhere at `stage2:275-282`, `theta:103`, `precheck:18,28,39` is updated accurately).

---

## Short Answers to P1–P4

### P1 · Push Split
- **Can either collection block push anything?** **No.** Verified statically and dynamically (Stage-2: 28 git calls / 0 pushes; θ `§4`: 0 pushes) in both blocks.
- **Push block integrity (digest, outside paths, moved `origin`, retries):** Both push blocks (`b0903319a929267e` and `c0e6cc973a3afdec`) reliably verify blob content, `100644` modes, outside-folder diffs, single parent, author/committer, reconstructed message, and `$DST` absence; rebuild cleanly via isolated `GIT_INDEX_FILE` when `origin` moves (immune to dirty worktree, `core.autocrlf`, `.gitattributes`, `GIT_AUTHOR_*`, and `commit.gpgsign=true`); reject force-pushed non-ancestor `origin` (θ); and preserve local refs cleanly across failed push + retry with zero stale session refs.
- **Gaps found:** `P2-1` (inherited `GIT_DIR` silently redirects Stage-2 push to another repo's `origin`; also unset in θ), `P2-2` (`set -C` breaks Stage-2 push), `P2-7` (`nocasematch` lets uppercase `DG` pass `§4-1 ①`), `P3-1` (forged empty subtree under honest `D` in Stage-2), `P3-4` (annotated tag at `$CR`/`$LR` fails ref delete after push), and `P3-5` (`§4` `:954` missing `;`, `^{tree}` at `:989`).

### P2 · Format-Line List, View Command, Exclusions, and Parity
- **Neither stopped nor listed (CommonMark / HTML):** Three shared `flines` P1 bugs affect **both** collectors (`P1-1` `lspan` early `)` break on multiline inline links; `P1-2` `FXD` backslash-escape / trailing-CR/FF gap on container/multiline refdefs; `P1-3` `hspan`+`TAG` quote desync), plus `P2-4` (`hspan` HTML5 blank-line comment clamping) and Stage-2 `P1-5` (`L1106` `fbad` downgrade disabling stripped-form hard stops + `FCAP=200` global starvation).
- **View command fidelity:** Stage-2 `gbv` reads committed git blobs (`$CR:$DST/$1`), aligns 100% with `flines` across CRLF/CR/VT/FF/NEL/LS/PS/NUL/invalid UTF-8/missing-NL, and safely `\u{...}`-escapes non-ASCII/control/bidi characters (only limitation: global `FCAP=200` starvation `P1-5`). θ `viewcmd` reads committed git blobs with matching line numbers and preserves >200 spans, **but** has `P1-6` (`.json` `grep` silently drops invalid-UTF-8/multiline/unquoted data in `progress.json`) and `P2-5` (non-JSON `sed`/`git show` emits raw unescaped bytes, enabling `\r`/ANSI terminal concealment).
- **Exclusions:** Sealed inputs (pinned to `SHA256SUMS` & `origin`), `redaction_proof.txt`, `sacct_<J>.txt`, `RAW_SHA256SUMS`, and θ's fixed 13 files are sound — **except Stage-2 `collect_<J>.txt`**, which is broken by `P1-4` (`.EXIT` newline injection achieves `0` format lines and pushes cleanly to `origin`; zero-newline cross-line link split hides line 11).
- **Stage-2 vs θ parity (GU-C):** Verified **exact AST equality** across all 15 copied `flines`/helper definitions (`PUN`→`PCT` in `dest`) and **0 behavioral diffs** across 33 adversarial inputs (apart from θ's `json` / `전체` / text-escaped-control rules).

### P3 · U1 and U4
- **U1 (Stage-2 one-to-one receipt list):** **PASS** (aside from caller `set -C` at `L1269`, `P2-2`). `find -printf '%f\0' | sort -z` exit codes and `rd.py one` reject partial `find` output, missing trailing NUL, missing `.in`/`.out`, weird receipt names, `$S`/`$G` mismatches, `$G` symlinks, and duplicate entries.
- **U4 (θ registered V1 record pair in `§4 ②` & `§5 ②`):** **PARTIAL PASS.** All 22 structural attacks (different seal under same run name, different run under same seal, duplicate JSON keys at any depth, 0 or 2 `V1_기록_봉인*` keys, nested-only, non-dict, wrong types, uppercase/whitespace/non-64-hex, seal elsewhere in card) are rejected cleanly and `VOID` overrides the card. One P2 gap: `P2-6` (`CR` ignores `status: void/superseded/draft` and key-name qualifiers when not in `VOID`).

### P4 · Other GU Changes (V1, V4, V6, V7, V8, V9, V11)
- **V1 (proof rows) & V8 (proof dups / `NAMEOK`) & V9 (`$JD`/`out`/`in` links & `${USER:-}`):** **PASS** (verified including early-crash `raw == red` collection accepted by `gb_relax_parent_proofs.py` and `set -u` + `unset USER`).
- **V4 (shell options) & V11 (`h64`):** Stage-2 `h64` and `readonly GLOBIGNORE` work cleanly (except `P2-1` `GIT_DIR`, `P2-2` `set -C`, `P2-3` `L443` `nocasematch`); θ `h64` uses stdin `< "$1"` safely and covers all single-hash sites, **but** misses `shopt -u nocasematch` across all 4 blocks + `§5` `L1110` glob/`GLOBIGNORE` reset (`P2-7`) and has `§4` `L937` `pipefail` SIGPIPE hazard (`P3-7`).
- **V6 (`reg` / `gq`):** FIFOs, dirs, symlinks, `chmod 000`, `grep` exit 2/127, and NUL bytes all fail closed without hanging across 72 DAC-enforced tests — **except** `RC=0\xff` under `C.UTF-8` (`P2-8`) and `$JD/run.pid` FIFO hang (`P3-6`).
- **V7 (`theta_v1_kgy_pins.py`):** `HEX_TOK`/`RUN_TOK` underscore boundaries and top-level non-dict JSON checks pass (`81/81`), **except** Bash mutation bypasses on `VOID_RUNS`/`_const` (`P2-9`) and nested non-string `GK_PINS_REL["sha256"]` `TypeError` `rc=1` (`P2-10`).

---

## 부록 — 사용자가 붙여 넣은 agy 창 요약 (2026-12-22)

Step 1 is done: I set up an isolated read-only checkout of `7c8400ae7` and verified 17/17 file SHA-256 pins and 11/11 block fingerprints (including the unchanged precheck, submit, and preservation blocks).
Next, I launched three parallel adversarial audits covering (1) Stage-2 collection v2 + push block (`P1`/`P2`/`U1`/`V1`/`V4`/`V8`), (2) θ `§4` + `§4-1` + `§5` + GU-C format-list parity (`P1`/`P2`/`U4`), and (3) θ `§2` + `V6`/`V7`/`V9`/`V11` + pins generator & precheck. Waiting for their reports.
M6 판정 (`7c8400ae7` · 독립 블라인드 리뷰 `agy`)

* (i) 2단계 회수 블록 v2 (`b940f561ac8b974b`) + push 블록 (`b0903319a929267e`): `NO-GO`
   * GU 계약을 직접 깨는 재현 P1 5건이 남아 있습니다:
      * 두 회수기 공용 `flines` 우회 3건(`P1-1` `lspan` 여러 줄 링크 `)` 조기 종료, `P1-2` `FXD`/`REFDEF` 컨테이너·여러 줄 참조 정의 이스케이프/CR 누락, `P1-3` `hspan`+`TAG` 따옴표 비동기화)이 주소·이름이 든 줄을 차단도 목록 표시도 없이 통과시킵니다.
      * `P1-4`: `.EXIT` 파일명 개행 미제거 + `collect_<J>.txt` 줄 건너뜀으로 서식 목록 0줄 상태로 `origin`까지 E2E push 됩니다(무개행 `EXIT_LEFT`/`SKIPPED` 교차 링크 11행 누락도 동시 재현).
      * `P1-5`: `fbad` 정보 강등(`L1106`) 뒤에도 한 줄 `\r` 하나로 파일 전체의 서식 벗긴 강제 차단이 꺼지고, 전역 `FCAP=200`이 뒷줄·뒷파일(`zz_note.txt`)을 `파일:줄`과 `gbv` 양쪽에서 밀어냅니다.
   * 추가로 `GIT_DIR`/`GIT_INDEX_FILE` 하이재킹(`P2-1`), 호출 셸 `set -C` 실패(`P2-2`), `L443` `case $N`의 `nocasematch` 선행(`P2-3`), `hspan` HTML5 빈 줄 주석 누락(`P2-4`)을 재현했습니다.
* (iv-a) θ `§4` 회수 블록 (`2f4e2bc8dea73e93`) + `§4-1` push 블록 (`c0e6cc973a3afdec`): `NO-GO`
   * 공용 `flines` P1 3건(`P1-1`, `P1-2`, `P1-3`)이 θ `scan` + `flines`에서도 그대로 `rc=0` 통과(차단·목록 모두 누락)합니다.
   * 추가로 `P1-6`: θ의 `.json` `viewcmd`가 `LC_ALL=C` 없는 `grep -aoE`를 써서 비정상 UTF-8·여러 줄 문자열·비따옴표 꼬리가 든 `progress.json` 내용을 조용히 누락합니다.
   * 추가로 비-JSON `viewcmd`의 원시 바이트 출력(`\r`/ANSI 화면 은폐, `P2-5`), `CR`의 `status: void/superseded/draft` 미검사(`P2-6`), θ 4블록 전체의 `shopt -u nocasematch` 누락(`P2-7`), `gq`의 `C.UTF-8` `RC=0\xff` 누락(`P2-8`)이 확인됐습니다.
   * `§4`/`§4-1`/`§5` 수정은 동결된 실행기(`e26c1da775374e9c`)와 핀 구간을 건드리지 않습니다.
* (iv-b) θ `§5` 판정 블록 (`86ec08ab97ef187c`, 카드 등록 쌍 직접 대조): `conditional GO`
   * P0/P1 0건, 구조적 U4 공격 22건 전원 차단, `VOID` 우선 확인, `4a09b2d70` → `§4` → `§4-1` → `§5` + 실제 `gb_theta_uma.py v1-judge` 전체 E2E 통과.
   * 조건: (1) `nocasematch` 꺼짐·`GIT_DIR` 미설정인 기본 셸에서 실행(`P2-7`·`P2-1` 수정 전), (2) HEAD 카드의 단일 `V1_기록_봉인*` 항목이 실제 활성 상태인지 확인(`P2-6` 수정 전). 두 수정 모두 1–3줄이라 `§4`/`§4-1`과 함께 닫는 것을 권장합니다.
* (iv-c) 12-21 V1 런 자체 (`gbthv1_20261221_063048`, `§2 c382d2de11c1db4e` + 동결 실행기 `e26c1da775374e9c`): `GO` — 무변경. 4개 핀 구간·6개 코드 파일·19개 1단계 입력 모두 GS/GT/GU 바이트 동일. 그대로 보존하고 회수 끝까지 실행기 동결 후 GS S18/S19를 고치시면 됩니다.
* (ii) 자동 판독 및 (iii) `010r1` (`48255005215b2b79`) · `110` (`6a5695e56e9ca49c`) 제출 블록: GT 이후 무변경(`bd8e7d0cf..7c8400ae7` diff 비어 있음, `test_gbrlx111_preserve_block.sh` 16/16, `test_stage2_submit_blocks_v2.sh` 168/168). 변경할 새 근거 없습니다.

인계 산출물 (검증 완료 · RFC 시험 주소만 사용 · 분리일 값·저장소 수정·생산 계산 0건)

* 전문 Markdown 회신: agy_GU_reply_dem03_gt_fix_bundle_2026_12_21.md (`29,772 B`, `sha256=80bff227323a6cbb5bde7197a38fa763de5699c5c389e38c2d277d81ff2e6838`)
* 증거 번들 ZIP (`48`개 항목 · `testzip=None` · `sha256sum -c --strict` 통과): agy_GU_evidence_2026_12_21.zip (`169,989 B`, `sha256=2ec8d1531a0cc1d75cd7996641200f7562db72f48be90cd35db02f5616eb781e`)

독립 검증 요약 (`7c8400ae7` 격리 읽기 전용 체크아웃): 17/17 파일 핀 · 11/11 블록 지문 일치 · 사전확인 bash 울타리(`899dd027ce9b9245`) 바이트 동일 · `test_stage2_fetch_block_v2.sh` 602/602 · `test_gbrlx010_rerun_e2e.sh` 79/79 · `test_theta_v1_kgy_block.sh` 491/491 (`unshare -Upf --map-current-user --mount-proc`) · `theta_v1_kgy_pins.py --selftest` 81/81 (`--check` `rc=0`, `--write` 0 diff) · `test_theta_v1_kgy_precheck.sh` 74/74 (`--mutate` 55/55 빨강) · `test_gbrlx111_preserve_block.sh` 16/16 · `test_stage2_submit_blocks_v2.sh` 168/168.
발견 사항 (P0–P3 · 기준 커밋 `7c8400ae7`)
P0 — 없음
과학적 판정 왜곡, 핀 불일치, 정직한 지문 하에 push 블록이 다른 내용을 올리는 결함은 발견되지 않았습니다.
P1 — 차단도 목록 표시도 안 되는 우회 · 제외 우회 · 뷰어 누락 (6건 · 전원 `reproduced`)

1. P1-1 · 공용 `lspan`의 `)` 조기 종료로 여러 줄 인라인 링크 닫힘 줄이 차단·목록 모두 누락 (2단계 & θ) [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:866-870` · `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:441-446,663-675`
   * 입력: 순수 ASCII LF CommonMark 0.31.2 `[192](https://example.invalid\n"note (1)"\n).0.2.8`, `[al](\nhttps://example.invalid/a(1)\n)ice`, `[192](\n<https://example.invalid/)>\n).0.2.8` 및 인용문 `> [192.](http://example.invalid\n> "a)b\n> ")0.2.1` (θ `PEV` 폴백 동시 우회).
   * 원인: `lspan`이 제목·목적지 안의 첫 `)`(2행)에서 `break`해 비밀이 든 3행(`).0.2.8`, `)ice`, `> ")0.2.1`)을 목록과 `gbv`/`viewcmd`에서 누락합니다.
   * 최소 수정: `if ")" in ls[j]: break`를 제거해 문단 끝(빈 줄)까지 모두 표시하거나, 따옴표·괄호 중첩 상태를 줄 넘겨 추적합니다.
2. P1-2 · 공용 `FXD` 이스케이프/개행 누락 + `REFDEF`/`DEF` 컨테이너·여러 줄 참조 정의 누락으로 `[...]` 대상 줄 미차단·미표시 (2단계 & θ) [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:519,787,876-877` · `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:350,549,680-681`
   * 입력: `[192].0.2.8\n\n> [192]: https://example.invalid "a\"b"` 및 `> [192.0.\n> ]: /x "a\"b"\n>\n> [192.0.]2.1` (`\'`, `\)`, `\>`, 끝 `\r`/`\x0c`, `-`/`1.`, `[192\n]:`, `[192][a\nb].0.2.8`, `alice`, `node01`, `/home/alice`, IPv6 모두 재현).
   * 원인: `REFDEF`/`DEF`는 최상위 한 줄만 보고, `FXD`는 `\"`/`\'`/`\)`/`\>`와 끝 `\r`/`\x0c`를 허용하지 않아 `any(FXD.search(...))`가 `False`가 되면서 비밀이 든 `[...]` 줄을 누락합니다.
   * 최소 수정: `FXD`에 `<(?:[^<>\\]|\\.)*>`, `"(?:[^"\\]|\\.)*"?`, `'(?:[^'\\]|\\.)*'?`, `\((?:[^()\\]|\\.)*\)?`, `[ \t\r\x0c\x0b]*$`를 허용하고, `lspan`에 미종결 `][`, `REFDEF`/`DEF`에 컨테이너·여러 줄 정의를 추가합니다.
3. P1-3 · 공용 `hspan` + `TAG` 따옴표 비동기화로 닫힘 줄 미차단·미표시 (2단계 & θ) [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:847-858` · `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:341,651-662`
   * 입력: `<a " 192.<b y="\n>\n">0.2.1` (및 `<a x=a"b> 192.<b y="\n>\n">0.2.1`, `alice`, `node01`).
   * 원인: `TAG`가 `" 192.<b y="`를 속성으로 지워 두 스캐너 모두 `rc=0` 통과하고, `hspan`은 2행 `>`에서 `i = max(e, j + 1)`로 `<b`를 건너뛰어 3행(`">0.2.1` / `">ice`)을 누락합니다.
   * 최소 수정: `hspan`의 일반 태그 분기에서 `i = j + 1`(또는 `(j, e)` 안 첫 `<`)로 전진합니다.
4. P1-4 · 2단계 `collect_<J>.txt` 제외 규칙 우회 (`.EXIT` 파일명 개행 주입 → 서식 0줄 E2E push + 무개행 교차 링크 누락) [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:1176-1181,1239,1291`
   * 입력: ① `$JD`에 `sub_dir/x\n[192].0.2.8\n\n> [192]: example.invalid\n.EXIT`(또는 평면 `x\n[al]ice\n...\.EXIT`) — `L1239` `X`가 `SK`와 달리 `\n`을 치환하지 않아 주입된 줄을 `rd.py fmt`(`L1176`)가 건너뛰며, `서식 목록 비었음` (`0`줄)으로 `origin`까지 push(`rc=0`). ② 무개행 `s/[al](example.invalid "a.EXIT` + 디렉터리 `")ice` — 10·11행이 한 문단으로 `alice`를 만들지만 `rd.py fmt`가 줄별 독립 호출해 11행을 누락(`coll_rc=0`, `push_rc=0`).
   * 최소 수정: `L1239` `X`에서 개행·제어문자를 제거/거부하고, `collect_<J>.txt`의 11줄 스키마를 검증(예외 줄 전수 검사)하며 동적 줄들을 묶어 `flines()`로 검사합니다.
5. P1-5 · 2단계 `fbad` 강등(`L1106`)이 파일 전체의 서식 벗긴 강제 차단을 끔 + 전역 `FCAP=200` 기아 [`reproduced`]
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:771,880,1106-1107,1194-1200`
   * 입력: 1행 `progress 10%\rprogress 100%` + 2행 `192.0.<b>2.8</b> al<b>ice</b> ...` → 1행 `\r` 때문에 `L1106` (`if sfx and fbad: break`)이 파일 전체의 `forms(b0)` 검사를 중단해 `check_rc=0`. 앞선 205줄 `\r` 또는 앞선 파일 `01_gb_relax.out`의 205줄 CRLF가 전역 `ent[:FCAP]`를 모두 소진하면 뒷줄/뒷파일(`zz_note.txt`)이 `check`·`파일:줄`·`gbv` 전부에서 사라집니다.
   * 최소 수정: `L1106` `if sfx and fbad: break`를 제거(`VCAP=512`로 상한 유지)하고, 파일별 최소 할당 또는 `$CR:$DST/$fn` 잔여 줄 출력 도우미를 `gbv`에 제공합니다.
6. P1-6 · θ `.json` `viewcmd`가 비정상 UTF-8·여러 줄 문자열·비따옴표 꼬리를 조용히 누락 [`reproduced`]
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:695,703-704`
   * 입력: 선택 수집되는 `progress.json`(JSON 미검증)에 `b'{"k": "secret_with_bad_utf8_\x80_tail", "multi": "lineA\nlineB_hidden"}\nunquoted_tail_123\n'`. `LC_ALL=C` 없는 `grep -aoE '"([^"\\]|\\.)*"'`가 `C.UTF-8`에서 따옴표 동기화를 잃고 `"k"`, `", "`, `": "`만 출력하며 나머지 문자열·여러 줄·비따옴표 꼬리를 모두 숨깁니다.
   * 최소 수정: `.json` 뷰어를 `python3 -I` 기반으로 교체해 정상 JSON은 `\u{...}` 이스케이프 고유 문자열만 출력(숫자 비노출 유지), 파싱 실패 JSON은 해당 줄을 `\u{...}` 이스케이프로 출력합니다.

P2 — 환경 하이재킹 · 호출 셸 옵션 · 원시 뷰어 · `CR` `status` · `gq` · 핀 생성기 (10건)

1. P2-1 · 상속된 `GIT_DIR`/`GIT_INDEX_FILE`/`GIT_WORK_TREE` 하이재킹 [`reproduced` 2단계 · `read only` θ] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:444,1324`, `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:153,873,973,1110`. `GIT_DIR=/other/.git` 시 2단계 push 블록이 다른 저장소 `origin`에 조용히 push(`rc=0`)하고 회수 블록이 `$CR`을 거기에 기록. 최소 수정: 모든 서브셸 머리에서 `unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES GIT_COMMON_DIR`.
2. P2-2 · 호출 셸 `set -C` (`noclobber`) 시 2단계 회수(영수증 ≥2개)·push(항상) 실패 [`reproduced` 2단계 · `read only` θ] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:444,1269,1324-1325`. 최소 수정: `set +f` → `set +f +C`.
3. P2-3 · 2단계 `case $N`(`L443`)이 `shopt -u nocasematch`(`L444`)보다 먼저 실행 [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:443-444`. `N=GBRLX111`로 push 블록이 거부하는 로컬 ref 생성. 최소 수정: `L443`을 서브셸 안으로 이동.
4. P2-4 · `hspan(t)`가 HTML 주석 탐색을 다음 빈 줄(`pe`)로 제한 [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:825,832,836`, `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:629,636,640`. `192.0.<!--\n\n-->2.8`에서 3행 미표시(HTML5 렌더러는 결합). 최소 수정: `<!--`/`<![CDATA[`/`<?`는 `len(t)`까지 탐색.
5. P2-5 · θ 비-JSON `viewcmd`의 원시 바이트 출력(`\r`/ANSI 은폐, 개행 누락, `:780` `"전체"` 억제) [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:705-708,780`. 최소 수정: 2단계 `VIEW`의 `python3 -I` `\u{...}` 이스케이프 뷰어를 θ에도 이식.
6. P2-6 · U4 `CR`(`§4 ②` & `§5 ②`)이 `V1_기록_봉인*`의 `status` (`void`/`superseded`/`draft`) 및 키 표식을 무시 [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:861-871,1098-1108`. `VOID`에 없는 `status: "void"` 카드로 `§4 → §4-1 → §5` 전체 E2E 통과. 최소 수정: `status` 존재 시 첫 낱말 `active` 필수 + 키 이름의 무효/초안 표식 거부.
7. P2-7 · θ 4블록 전체 `shopt -u nocasematch` 누락 + `§5` `L1110` glob/`GLOBIGNORE` 초기화 누락 [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:153-154,162,873-874,881,973-976,1110-1114,1118`. `nocasematch` 시 `h64` 대문자 허용, `§4-1 ①` 대문자 `DG` 통과, `§5 ①` 대문자 VOID `SHA`가 `L1113`·`L1114` 우회. 최소 수정: 4블록 모두 `shopt -u ... nocasematch` + `§5` `set +f`/glob/`GLOBIGNORE` 추가 + `h64`에 `case $o in *[!0-9a-f]*) return 1;; esac`.
8. P2-8 · V6 `gq`(`§2` `L156` & `§4 ①` `L876`)가 `C.UTF-8`에서 `RC=0\xff`를 놓침 [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:156,876`. 최소 수정: `LC_ALL=C grep -aqE -- "$1" "$2"` (UTF-8 `verdict=봉인 끝` 일치도 검증 완료).
9. P2-9 · `theta_v1_kgy_pins.py` V7 `VOID_RUNS`/`_const`가 표준 Bash 대입/변조 구문에 우회 (`--write` `rc=0`) [`reproduced`] — `tools/wad/theta_v1_kgy_pins.py:115-119,238-241`. `&& VOID_RUNS=''`, `export`/`declare`/`unset`/`+=`/`printf -v` 8종과 `CK=<real>; CK=0`, 단일따옴표 `CODE_FILES=''` 등 4종 재현. 최소 수정: 주석 줄 제거 후 단일 정의 줄 외 해당 변수 대입·`unset`·`read`·`printf -v` 전부 거부.
10. P2-10 · `theta_v1_kgy_pins.py` V7 중첩 비문자열 `GK_PINS_REL["sha256"]`에서 미처리 `TypeError` (`rc=1` 낡은 핀 코드와 충돌) [`reproduced`] — `tools/wad/theta_v1_kgy_pins.py:246-254,264,318`. 값 `123`/`null`/`{"a":1}` 시 traceback `rc=1`, 깨진 JSON/`[]`는 조용히 `gk=None`, `_nodup` 누락. 최소 수정: `FileNotFoundError`만 폴백, `_nodup` 적용, `str` 타입 검증 실패 시 `Refuse`(`rc=2`).

P3 — 경미·방어 심층 및 문서 정리 (9건)

1. P3-1 (`dem_req03_stage2_fetch_block_v2_2026_12_15.md:1308,1325,1331`, `reproduced`): 정직한 `D` 하에서 빈 서브트리(`4b825dc...`)를 추가한 위조 커밋이 2단계 push 통과 → `ls-tree -r -t`로 빈 트리 차단.
2. P3-2 (`dem_req03_stage2_fetch_block_v2_2026_12_15.md:1301`, `reproduced`): `commit.gpgsign=true` 시 2단계 회수 ⑥ 실패 → `-c commit.gpgsign=false`.
3. P3-3 (`dem_req03_stage2_fetch_block_v2_2026_12_15.md:1233,1328-1329`, `reproduced`): `grep -qxE`가 여러 줄 `$J`/`$D`를 통과(하위 검사가 차단) → `LC_ALL=C` `case` 검증.
4. P3-4 (`dem_req03_stage2_fetch_block_v2_2026_12_15.md:1330,1345`, `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:979,1002`, `reproduced`): `$CR`/`$LR`이 annotated tag면 push 성공 뒤 `update-ref -d` 실패(`rc=1`) → raw ref OID == peeled commit OID 확인.
5. P3-5 (`dem_req03_theta_v1_kgy_blocks_2026_12_16.md:954,970-972,986,989`, `reproduced`): `§4 :954` 출력 `ID=$ID DG=$DG`에 `;` 누락(1행 `set +H` 앞에 붙여 쓰면 `rc=127` → `ID=$ID; DG=$DG;`), `:989` `^{tree}` 누락, `:986` `$(git log ...)` 끝 `\n` 절단.
6. P3-6 (`dem_req03_theta_v1_kgy_blocks_2026_12_16.md:890`, `reproduced`): `§4 ①` `$JD/run.pid` `head -1`에 `reg` 방어 누락(FIFO 무한 대기).
7. P3-7 (`dem_req03_theta_v1_kgy_blocks_2026_12_16.md:162,881,937`, `reproduced`): `pipefail` 시 `§4 :937` `progress.txt` >64 KB SIGPIPE(`rc=141`) 위험; `§2 :162`/`§4 :881` `VOID` 빈 `$b` 방어 보강.
8. P3-8 (`dem_req03_theta_v1_kgy_precheck_2026_12_18.md:46`, `reproduced`, 동결 사전확인 기존 결함): `;` 구분 `unset GLOBIGNORE`가 `readonly GLOBIGNORE`에 우회(GU `§2`/`§4`/`§4-1`은 `&&`로 정상 fail-closed).
9. P3-9 (`dem_req03_theta_v1_kgy_blocks_2026_12_16.md:88-89`, `read only`): 구 안내문에 `§2`가 여전히 "GS-B 판"으로 기재(V2·V12 나머지 문구는 정상 갱신).

P1–P4 짧은 답변

* P1 (push 분리): 두 회수 블록 모두 `git push`를 전혀 호출하지 않음(정적·동적 검증). 두 push 블록 모두 지문 `D`/`DG`, `100644` 모드, 폴더 밖 변경, 부모/작성자/메시지, `origin` 이동 후 격리 `GIT_INDEX_FILE` 재구성, 실패 후 재시도를 견고하게 처리합니다. 남은 틈은 `P2-1`(`GIT_DIR` 하이재킹), `P2-2`(`set -C`), `P2-7`(`nocasematch`), `P3-1`(빈 트리), `P3-4`(annotated tag), `P3-5`(`;`·`^{tree}`)입니다.
* P2 (서식 목록 · 보기 명령 · 제외 · 동등성):
   * 차단도 목록도 누락: 공용 `flines` P1 3건(`P1-1` `lspan`, `P1-2` `FXD`/`REFDEF`, `P1-3` `hspan`+`TAG`), `P2-4`(`hspan` 빈 줄 주석), 2단계 `P1-5`(`L1106` `fbad` 강등 + `FCAP=200` 기아).
   * 보기 명령: 2단계 `gbv`는 커밋 객체 기준 줄번호 100% 일치·`\u{...}` 안전 이스케이프 확인(`FCAP=200` 제외); θ `viewcmd`는 `.json` 데이터 누락(`P1-6`) 및 비-JSON 원시 바이트 출력(`P2-5`) 수정이 필요합니다.
   * 제외 파일: 봉인 입력·`redaction_proof.txt`·`sacct`·`RAW_SHA256SUMS`·θ 고정 13파일은 안전하나, 2단계 `collect_<J>.txt` 제외 규칙이 `P1-4`로 뚫립니다.
   * GU-C 동등성: 2단계와 θ의 복사된 `flines`/도우미 15개 정의의 AST 완전 일치 및 33개 적대 입력에서 동작 차이 0건(θ 고유 `json`/`전체`/텍스트 제어 규칙 제외)을 확인했습니다.
* P3 (U1 & U4): U1(2단계 영수증 1:1 목록)은 `set -C`(`P2-2`) 제외 통과. U4(θ `§4 ②` & `§5 ②` 카드 등록 쌍)는 같은 이름·다른 봉인, 중복 키, 0/2개 키 등 구조 공격 22건 전원 차단 + `VOID` 우선 확인됐으나 `status: void/superseded/draft` 미검사(`P2-6`) 한 건이 남습니다.
* P4 (기타 GU 변경): V1(증명 행)·V8(중복/`NAMEOK`)·V9(링크/`${USER:-}`) 통과; V4/V11은 `P2-1`·`P2-2`·`P2-3`·`P2-7`·`P3-7`, V6(`reg`/`gq`)는 `P2-8`·`P3-6`, V7(핀 생성기)는 `P2-9`·`P2-10` 보완이 필요합니다.
