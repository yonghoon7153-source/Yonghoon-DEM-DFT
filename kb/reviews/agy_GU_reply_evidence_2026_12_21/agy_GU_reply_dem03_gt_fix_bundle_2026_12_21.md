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
