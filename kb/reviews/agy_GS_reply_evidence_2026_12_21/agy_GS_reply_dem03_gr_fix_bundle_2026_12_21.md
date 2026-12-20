# GS Independent Review — DEM Request 03 GR Fix Bundle (`4a09b2d70`)

## M6 Verdicts

- **(i) Stage-2 collection v2 (`ba381f6618699818`, incl. auto-push) for `111`, `110`, `010r1`: NO-GO.**
  - GR P1-1 is closed on all 6 GR `A/extra.json` leak classes and `EMS (1,2,1,1)`, but E2E testing of unmodified `ba381f6618699818` against a local bare remote reproduced **4 P1 silent-push failures**: (1) the widened 64-name `BRK` list introduces a new bypass where 17 non-visual/metadata tags destroy real addresses inside `cells()` while omitting Condition-1/HTML5 block & hidden containers (`P1-1`), (2) caller `IFS=$'\n\t'` + unchecked `sha256sum` silently commits & pushes a corrupted `redaction_proof.txt` (`BOUND ... OUT_SHA256  raw= red=`) with `rc=0` that breaks `gb_relax_parent_proofs.py` (`rc=2`) and blocks retries (`P1-2`), (3) Markdown link unwrapping is absent (`P1-3`), and (4) `CTL` deletes `\x0c`/`\x0b`/`\u0085` whitespace (`P1-4`).
- **(iv-a) θ V1 collection `§4` (`331538d71971cdf2`, incl. auto-push) for the 12-21 V1 rerun: NO-GO.**
  - The 12-21 rerun (`gbthv1_20261221_063048`, runner `e26c1da7…`, `UTIL_MAX=100`) collects cleanly on benign logs, **but** GS-B's new `§4` leak-scanner logic (`lnk`, `cm`, per-line prefilter `lv`, widened 64-name `BRK`) introduced **5 reproduced P1 silent-leak bypasses** (P1-1 shared `BRK` over-broad/under-broad, P1-5 `lnk` crossing-span bug deleting the second half of an IP/IPv6/account/hostname with `odd=False`, P1-6 `cm` 2,000-char title fallback returning `-1` instead of `-2`, P1-7 raw-line-only prefilter + whole-text multiline link `odd=False`, P1-8 `OPEN`/`LNK` bracketed link text & CommonMark §6.6 short comments `<!-->`/`<!--->`) where valid single-line CommonMark inputs pass `RX` with `rc=0` and push verbatim to a mock bare remote. All close with a ~25-line patch (verified in `gsb/probe_07_util_max_and_fix_verify.json`).
- **(iv-b) Cloud `v1-judge` with `§5` (`9a5819908f2797a4`): GO** (for a validly collected non-void 12-21 seal after its sha256 is committed in `kb/open_items.md` and the card). GR P2-1 (`IFS`) passes 10/10 hostile caller `IFS` variants; `VOID` ID/SHA rejection, `PIN_PATHS`/`PIN_CODE` extraction, `_nodup` ledger parsing, and `gb_theta_uma.py v1-judge` invocation all verified E2E.
- **(iv-c) `§2` (`c382d2de11c1db4e`) + runner (`e26c1da775374e9c`) as used for the 12-21 V1 rerun: GO.** Nothing in GS-B's `§2` logic, GR P1-3's `smi_read` fix (51/51 probes), or the 12-21 `UTIL_MAX=100` user decision (`D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off`, 25/25 sample probes) invalidates accepting the run. Keep the runner frozen until the V1 rerun is collected (after fixing `§4`), then apply the post-V1 runner `dup_ok` (`P2-3`) and precheck (`P2-4`, `P2-5`, `P2-6`) fixes.
- **(ii) Automatic reading & (iii) `010r1` / `110` submit blocks**: Confirmed unchanged since `7aa627448` (`git diff 7aa627448..4a09b2d70` empty); no new reason to change them.

> **Verification scope (`4a09b2d70`, isolated read-only checkout, Python 3.12.3, GNU bash 5.2.21)**:
> - **Pins verified**: 14/14 file SHA-256 pins match `4a09b2d70`. Actual bash-fence hashes at `4a09b2d70`: collection v2 `ba381f6618699818`, θ `§2` `c382d2de11c1db4e`, θ `§4` `331538d71971cdf2`, θ `§5` `9a5819908f2797a4`, precheck `e9afa7f01c6d5a07` (see P3-5 regarding stale `d29905e33` hashes in GS §0).
> - **Baseline suites reproduced (`rc=0`)**: `run_gb_theta_uma_kgy.sh --selftest` **201/201**, `test_theta_v1_kgy_precheck.sh` **34/34** & `--mutate` **25/25** (inside `unshare -Urfp --mount-proc`), `test_stage2_fetch_block_v2.sh` **283/283**, `theta_v1_kgy_pins.py --selftest` **52/52** & `--check` `rc=0`, `test_theta_v1_kgy_block.sh` **376/376** (inside `unshare -Urpf --mount-proc`).
> - **Constraints honoured**: Zero jobs submitted, zero production UMA/DFT runs, zero repository modifications, zero separation-work numerical values, test addresses (`192.0.2.x`, `2001:db8::/32`, `example.invalid`) only, no other GS reviewer consulted.

---

## Findings (P0–P3)

**P0: None found.**

### P1 Findings (Blocking auto-push — 8 items, all `reproduced`)

#### P1-1 [`reproduced`] Widened 64-tag `BRK` list in **both** collectors introduces an over-broad metadata bypass AND omits Condition-1/HTML5 block & hidden boundaries
- **Locations**: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:309, 327-331` and `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:328, 415, 500-505`
- **Concrete failing inputs** (ALL reproduced with `rc=0` on **both** Stage-2 E2E push and θ `§4` `RX`):
  - **Over-broad (new regression from widening `BRK` from 4 to 64 names)**: 15 listed names are non-visual/metadata/void/table-column/document-wrapper tags (`base`, `basefont`, `body`, `col`, `colgroup`, `frame`, `frameset`, `head`, `html`, `link`, `menuitem`, `noframes`, `param`, `title`, `track`) and 2 render inline outside `<select>` (`option`, `optgroup`). Placing any of them inside an identifier inside a block/cell makes `TAG` glue the preceding cell's `111` (`111192.0.2.8`) while `cells()`/`BRK` inserts a space inside the identifier (`192.0. 2.8`), letting browsers render the secret intact while both collectors return `rc=0`:
    - `<div>111</div><div>192.0.<link>2.8</div>`
    - `<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>`
    - `<div>111</div><div>192.0.<base>2.8</div>`
    - `<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>`
    - `<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>`
    - `<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>` / `<table><tr><td>111</td><td>ali<link>ce</td></tr></table>`
    - `<table><tr><td>111</td><td>IBB<param name="a">TESTLOGIN</td></tr></table>` / `<table><tr><td>111</td><td>bo<link>x</td></tr></table>`
  - **Under-broad (omitted boundaries)**: `<style>111</style><b>192.0.</b>2.8`, `<script>111</script><b>192.0.</b>2.8`, `<textarea>111</textarea><b>192.0.</b>2.8`, `<template>111</template><b>192.0.</b>2.8`, `<hgroup>111</hgroup><b>192.0.</b>2.8` (plus `<xmp>`, `<listing>`, `<select>` in Stage-2) all pass `rc=0` on both collectors.
- **Smallest fix**: Trim the 17 non-visual/inline-outside-select names from `BRK`; add true visual block/replaced names (`hgroup`, `xmp`, `listing`, `textarea`, `select`, `button`, `input`, `img`, `svg`, `noscript`); add a single-line hidden-container strip `<(style|script|template|title)(?![A-Za-z0-9:._-])[^\n>]*>.*?</\1[ \t]*>` → `" "` before `cells()` (verified in `gsa/fixes_and_cf.json`).
- **Evidence**: `gsa/e2e_repro.json`, `gsa/adversarial_views.json`, `gsa/render_and_mutants.json`, `gsa/fixes_and_cf.json`, `gsb/probe_08_theta_brk_cross.json`.

#### P1-2 [`reproduced`] Stage-2 collection v2 under caller `IFS=$'\n\t'` silently corrupts `redaction_proof.txt` and pushes with `rc=0`
- **Location**: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:277, 623, 664`
- **Concrete failing state**: Running collection v2 from a shell with standard Bash strict-mode `IFS=$'\n\t'` (the exact GR P2-1 test case, never ported to Stage-2) passes phases ①–④, fails to split space-delimited `$TMP/bound` at line `664` (`while read -r r o h`), pipes `sha256sum < "$G/"` (`Is a directory`, non-zero exit swallowed by `| cut` inside `$(...)`), writes malformed `BOUND 01_rigid_d08p00.receipt 01_rigid_d08p00.out <sha> OUT_SHA256  raw= red=`, exits **`rc=0`**, and pushes the broken proof to `origin`. Downstream `gb_relax_parent_proofs.py redaction --dir` fails with **`rc=2` (`거부 4`)**, while `$DST` on `origin` permanently blocks retrying collection v2.
- **Smallest fix**: Start line `277` subshell with `IFS=$' \t\n' &&`; add `IFS=' '` to `read -r NF K` (line `623`) and `while IFS=' ' read -r r o h` (line `664`); validate `[ -f "$G/$o" ] && rh=$(sha256sum < "$G/$o") && rh=${rh%% *} && [ "${#rh}" = 64 ] || exit 1` instead of piping inside `$(...)`.
- **Evidence**: `gsa/ifs_and_extras.json` (`ifs_nl_tab`), `gsa/e2e_repro.json` (`ifs_nl_tab`).

#### P1-3 [`reproduced`] Stage-2 collection v2 has no Markdown link unwrapping (GR P1-2 parity gap)
- **Location**: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:298-359` (not listed under "못 하는 것" lines 170–183)
- **Concrete failing inputs** (all pushed verbatim to mock origin with `rc=0`):
  - `peer [192.0.](https://example.invalid)2.8`
  - `peer [192.0.](https://example.invalid/v(1))2.8` (exact GR P1-2 input)
  - `peer [192.0.][r]2.8\n\n[r]: https://example.invalid`
  - `peer ![192.0.](https://example.invalid/a.png)2.8`
  - `peer [2001:db8:](https://example.invalid)0:0:0:0:0:7`, `peer [IBB](https://example.invalid)TESTUSER`, `peer [IBB](https://example.invalid)TESTLOGIN`, filename `peer_[192.0.](x)2.8.txt`.
- **Smallest fix**: Port fixed balanced-paren inline link unwrapping (with P1-5..P1-8 fixes below) + reference link unwrapping `!?\[([^\[\]]*)\]\[[^\[\]\n]*\]` → `\1` into Stage-2 `forms()` (verified in `gsa/fixes_and_cf.json`), or record an explicit user/reviewer scope exclusion.
- **Evidence**: `gsa/e2e_repro.json` (`md_link_*`).

#### P1-4 [`reproduced`] Stage-2 `CTL` deletes ASCII/Unicode line-break whitespace (`\x0c`, `\x0b`, `\u0085`), gluing prefixes onto identifiers and breaking HTML5 tags
- **Location**: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:304, 352`
- **Concrete failing inputs** (all pushed verbatim to mock origin with `rc=0`):
  - `111\x0c192.0.<b>2.8</b>`, `111\x0c192.0.*2.8*`, `111\x0cIBB*TEST*USER`, `111\x0cIBB<b>TEST</b>LOGIN`, `111\x0b192.0.*2.8*`, `111\u0085192.0.*2.8*`, `192.0.<b\x0cclass="x">2.8</b>`.
  - *(Note: θ `§4` catches `\x0c` via `CTRL`, confirmed in `gsb/probe_08_theta_brk_cross.json`.)*
- **Smallest fix**: In Stage-2 `forms()`, add a second base view replacing `[\x0b\x0c\u0085]` with `" "` before `CTL.sub("", ...)` while keeping the deleted view too (verified in `gsa/fixes_and_cf.json`).
- **Evidence**: `gsa/e2e_repro.json` (`ctl_*`).

#### P1-5 [`reproduced`] θ `§4` new `lnk` crossing-span bug deletes the second half of an IPv4/IPv6/account/hostname and passes with `odd=False`
- **Location**: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:396-414` (`lnk` lines `409-413`, `links` fallback `399-400`)
- **Concrete failing inputs** (valid single-line CommonMark 0.31.2 links, ALL pushed verbatim to mock bare remote with `rc=0` in `gsb/probe_06_e2e_push_and_judge.json` `L01`–`L04` and filename `F04`):
  - `peer [192.0.](https://example.invalid "a [b]((c")2.8))` (CommonMark renders `peer 192.0.2.8))`)
  - `peer [192.0.](https://example.invalid 'a [b]((c')2.8))` and `peer [192.0.](https://example.invalid "a [b](<c")2.8>))`
  - `peer [2001:db8:](https://example.invalid "a [b]((c"):77))`
  - `peer [ali](https://example.invalid "a [b]((c")ce))` / `peer [bo](https://example.invalid "a [b]((c")x))`
- **Mechanism**: A decoy `[b](` inside the outer link's quoted title yields two crossing spans `sp[0]=(5,49,"192.0.")` and `sp[1]=(41,54,"b")`. Line `411` checks `sp[k + 1][0] < e` without checking `sp[k + 1][1] <= e`, so it skips `sp[0]` and replaces `sp[1]` — **deleting `2.8)`**. On the next pass `cm` returns `-1`, line `399` falls back to `end[p]` with `odd=False`, and unwraps to `peer 192.0.`.
- **Smallest fix**: In `lnk` (`T:409-413`), add `if a < j: continue` and require strict containment `if k + 1 < len(sp) and sp[k + 1][0] < e and sp[k + 1][1] <= e: continue` (verified 100% blocked in `gsb/probe_07_util_max_and_fix_verify.json`).
- **Evidence**: `gsb/probe_02_rx_redteam.json` (`B02`–`B04`, `F04`), `gsb/probe_06_e2e_push_and_judge.json` (`L01`–`L04`), `gsb/probe_07_util_max_and_fix_verify.json`.

#### P1-6 [`reproduced`] θ `§4` `cm` 2,000-char title cap returns `-1` (falls back to `end[p]` with `odd=False`), contradicting `§8`
- **Location**: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:373-374, 399-400` (and inaccurate `§8` claim at `898`)
- **Concrete failing input** (valid CommonMark 0.31.2 link, pushed verbatim to mock bare remote with `rc=0` in `gsb/probe_06` `L05`):
  - `peer [192.0.](https://example.invalid "<2005 a's>)b")2.8`
- **Mechanism**: `if i - k > 2000: return -1` triggers the `end[p]` balanced-paren fallback at line `399` (setting `odd=False`) instead of failing closed (`-2`), matching `(` against the `)` inside the title and hiding `192.0.2.8`.
- **Smallest fix**: Change `return -1` at `T:374` to `return -2` (verified in `gsb/probe_07`).
- **Evidence**: `gsb/probe_06_e2e_push_and_judge.json` (`L05`), `gsb/probe_07_util_max_and_fix_verify.json`.

#### P1-7 [`reproduced`] θ `§4` per-line prefilter scans only raw `x` (missing ANSI/ZWSP/markdown/NFKC-revealed `](` and fullwidth `～`) AND whole-text `links` returns `odd=False` on multiline links `lv` cannot unwrap
- **Location**: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:335, 362, 378, 495-506`
- **Concrete failing inputs** (ALL pushed verbatim to mock bare remote with `rc=0` in `gsb/probe_06` `L06`, `L07`, `L09`, `L10`, `gsb/probe_02` `A01`–`A08`, `A11`):
  - Formatting between `]` and `(`: `peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8`, `peer [192.0.]\u200b(https://example.invalid/v(1))2.8`, `\u034f`, `**`, `__`, `` ` ``, `\r`, fullwidth `］（`.
  - Fullwidth tilde (NFKC → `~`): `peer 192.0.\uff5e2.8\uff5e`.
  - Multiline valid CommonMark links: `peer [192.0.](\nhttps://example.invalid/v(1))2.8` and `peer [192.0.](https://example.invalid "a\nb)c")2.8` (`cm` accepts `\n` on `vs`, so `links(s)[1]` is `odd=False`, while `lv` splits lines and cannot unwrap them).
- **Smallest fix**: Run the per-line trigger on deduplicated lines from every `s in vs` (not only raw `x`), and whenever `links(s)[0]` has a multiline span (`"\n" in s[a:e]`), add `views(lnk(s))` to `vs` (verified in `gsb/probe_07`, preserving clean multiline `x = arr[i](\n  y)`).
- **Evidence**: `gsb/probe_02_rx_redteam.json`, `gsb/probe_06_e2e_push_and_judge.json`, `gsb/probe_07_util_max_and_fix_verify.json`.

#### P1-8 [`reproduced`] θ `§4` `OPEN`/`LNK` miss bracketed CommonMark link text AND `TAG`/`CMT` miss CommonMark §6.6 short comments (`<!-->`, `<!--->`)
- **Location**: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:312-313, 319, 329, 396-405`
- **Concrete failing inputs** (pushed verbatim to mock bare remote with `rc=0` in `gsb/probe_06` `L08`, `L11`, `gsb/probe_02` `B05`–`B08`, `B26`–`B27`, `C03`–`C08`):
  - `peer [a [b] 192.0.](https://example.invalid/v(1))2.8`, `peer [\[x\] 192.0.](https://example.invalid/v(1))2.8`, ``peer [`]` 192.0.](https://example.invalid)2.8``, reference `peer [a [b] 192.0.][r]2.8\n\n[r]: https://example.invalid`, shortcut `peer [192.0.]2.8\n\n[192.0.]: https://example.invalid`.
  - `peer 192.0.<!-->2.8`, `peer 192.0.<!--->2.8`, `<!--x--!>`, `<?x?>`, `<!DOCTYPE x>`, `<![CDATA[2.8]]>`.
- **Smallest fix**: In `links(t)`, mark `odd = True` if any `](` occurs at an index not covered by `OPEN` (zero false stop on `arr[0](bar)`); extend `CMT` to `r"<!-->|<!--->|<!--.*?--!?>"` (and strip `<?...?>`/`<!...>`). Verified in `gsb/probe_07`.
- **Evidence**: `gsb/probe_02_rx_redteam.json`, `gsb/probe_06_e2e_push_and_judge.json`, `gsb/probe_07_util_max_and_fix_verify.json`.

---

### P2 Findings (7 items, all `reproduced`)

- **P2-1 [`reproduced`] Stage-2 CommonMark §6.6 raw HTML (`<?...?>`, `<!A ...>`, `<![CDATA[...]]>`) and HTML5 single-line tag syntax (`<b class="x"id="y">`, `<b/class=x>`, `<b/ >`)** (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:306-308`): All push verbatim with `rc=0` (`gsa/e2e_repro.json` `cm_*`, `html5_*`). Fix: strip `<?...?>`/`<![CDATA[...]]>`/`<!...>` in `strips()` (stopping on unclosed forms) and relax `TAG` attr separator/close (`gsa/fixes_and_cf.json`).
- **P2-2 [`reproduced`] Stage-2 `EMS`+`TAG` ordering bypass on `__` inside inline HTML next to a literal label `_`** (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:314-325, 341-348`): `<b>111</b>_<i>IBB</i><b>__TEST__</b>USER` and `<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7` push verbatim with `rc=0` (`gsa/e2e_repro.json` `ems_tag_under_*`; also 32 Unicode `Cf` chars outside `Default_Ignorable_Code_Point` such as `\u0600` are absent from `CTL`). Fix: add a paired `__([^_\n]+)__` → `\1` view (`gsa/fixes_and_cf.json`).
- **P2-3 [`reproduced`] Frozen runner `dup_ok` still lacks GR P2-2 void-first walk, missing-seal/success-record check, and parent-dir symlink check** (`tools/wad/run_gb_theta_uma_kgy.sh:346-359`): Deleting `$VID`, deleting seal while keeping `done.txt RC=0`/`.sha256`/`verdict=봉인 끝`, or symlinking `$RUNS/$VID` all pass `--check` (`rc=0`) (`gs0/probe_runner_p22.json`). Keep runner frozen until V1 rerun is collected, then mirror `§2 ①`'s void-first walk + `okrec` + `[ ! -L "$RUNS/$a" ] && [ ! -L "$RUNS/$a/out" ]` in `dup_ok()`.
- **P2-4 [`reproduced`] Precheck reports `✅ 확인 끝` on `pgrep` error (`rc=127`/`2`) while `pw.x` runs, under caller `set -f` (`noglob`) hiding non-void seals, on `mpiexec`/`orterun`, on `RC=00`/multiline `RC=0`/`DRIVER_RC=0`, and on `$VID` missing `done.txt` (which stops `§2`/runner)** (`kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md:46, 56, 63, 65-70, 86`; `gs0/probe_precheck.json`, `gs0/probe_runner_p22.json`). Fix: `set +ef; shopt -u failglob`; inspect `pgrep` exit code explicitly (`0`→`no`, `1`→`✓`, `>=2`→`no`) + `mpiexec|orterun|prterun`; align `okrec` with `§2` and verify `[ -s "$RUNS/$VID/done.txt" ]` & `! -L` on `$VID` and `$VID/out`.
- **P2-5 [`reproduced`] Precheck GPU check dropped `u <= 100` in `4a09b2d70` and hides multi-GPU, non-zero `nvidia-smi` rc, and NUL bytes** (`kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md:58-59`): `3889, 101`, `3889, 9999999`, two-GPU `3889, 13\n22000, 99\n`, `nvidia-smi` exiting `1` after stdout, and `3889, 1\03` all print `✓` with 0 warnings (`gs0/probe_precheck.json`). Fix: drop `| head -n 1`, check `nvidia-smi` exit code, require 1 line matching `^[0-9]{1,6},\ [0-9]{1,6}$`, `[ "$m" -le 8000 ] && [ "$u" -le 100 ]`.
- **P2-6 [`reproduced`] `test_theta_v1_kgy_precheck.sh --mutate` false-greens (`변이 25/25 빨강`, `rc=0`) when unmutated baseline fails on unprivileged hosts** (`tools/wad/test_theta_v1_kgy_precheck.sh:17, 155-163`): Line `17` omits `-U -r` on `unshare`, causing baseline `22/34` fail if ambient `pw.x`/`mpirun` runs on host, while `--mutate` never asserts baseline pass first (`gs0/probe_precheck.json`). Fix: try `unshare -Urfp --mount-proc` first and assert `${#FAILS[@]} -eq 0` on baseline `$BLOCK0` before mutating.
- **P2-7 [`reproduced`] `theta_v1_kgy_pins.py` `void_runs` accepts `"무효_런": []` (silently wiping void runs), unbounded/lowercase-only regexes, missing `_nodup` on checkpoint ledger, and unhandled `TypeError`** (`tools/wad/theta_v1_kgy_pins.py:148-158, 196`; `gsb/probe_05_pins_generator_redteam.json` `G01`–`G07`): `"무효_런": []` skips the check loop (`rc=0`), `<64hex>f` / `gbthv1_20261218_0911549` / uppercase 2nd 64-hex hash pass, duplicate `"sha256"` keys in `uma_checkpoint_provenance_2026_09_13.json` pass, non-string `statement` raises `TypeError`. Fix: require `isinstance(stmt, str)` and `len(rows) == 1`; add word/hex boundaries and case-insensitive `[0-9A-Fa-f]{64}`; pass `object_pairs_hook=_nodup` at `G:196`.

---

### P3 Findings (6 items)

- **P3-1 [`reproduced`] Stage-2 `RAW_SHA256SUMS` fails on leading-dash filename (`-note.txt`)** (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:669`, `gsa/ifs_and_extras.json`): fail-closed (`rc=1`); fix `xargs -d '\n' sha256sum --`.
- **P3-2 [`reproduced`] GS §3 claim that `+ w` in Stage-2 `forms()` (`L356`) is redundant/untestable is inaccurate** (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:356`, `gsa/ifs_and_extras.json`): `<td>111</td><td>192.0.<b id=* class=_>2.8</b></td>` stops on unmodified block (`True`) and slips through (`False`) when `+ w` is removed. Add as negative test + mutant.
- **P3-3 [`reproduced`] θ `§2`/`§4` `VOID` walk checks `! -L` only on leaf seal (not `$a` or `$a/out`), and `okrec` lacks `-L` on `.sha256` sidecar** (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:152, 155, 546, 549`, `gsb/probe_04_void_and_stopped.json` `V04`, `V05`, `V11`).
- **P3-4 [`reproduced`] Runner `r45g` stale `31` after `UTIL_MAX=100` (`run_gb_theta_uma_kgy.sh:1114`), stale 12-17 "utilisation rules out other jobs" text in `chain.log` (`run_gb_theta_uma_kgy.sh:414`) & `watch_gb_theta_uma_ibb.sh:228`, and minor precheck hygiene** (`precheck.md:18, 45, 49-50, 82, 99`: stale `64cada50` prose refs, `reg()` missing `-f`, `state.txt` missing `! -L`, `set +H` mutating caller `$-`; `gs0/probe_util_max_100.json`, `gs0/probe_precheck.json`). Also [`read only`] `apps_q` (`run_gb_theta_uma_kgy.sh:168`) should `rm -f "$SMI_D/a"` before redirecting and `void_seal:176` can add `IFS=' '`.
- **P3-5 [`reproduced`] Prose fingerprint drift in docs/GS §0**: `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:778` (and GS §0) quotes `CODE_SHA 0ff563bd…` while executable `CODE_SHA` at `T:281` is `54c3da6244a69d5d…`; GS §0 "Block fingerprints" quotes pre-12-21 `d29905e33` hashes for `§2` (`8898735de0c87dba`) & `§4` (`31fd940679720221`) instead of `4a09b2d70`'s `c382d2de11c1db4e` & `331538d71971cdf2` (`pins/gs_pins_4a09b2d70.txt`, `gsb/probe_01_pins_and_hashes.json`).

---

## Short Answers to P1–P3 & §3 Boundary-List Question

- **P1 (GR finding closure)**:
  - **GR P1-1 (boundary tags — Stage-2 & θ `§4`)**: **Partly closed.** All 6 GR `A/extra.json` leaks and `111<br><b>192.0.</b>2.8` now stop, **but** widening `BRK` to 64 names introduced the over-broad non-visual tag bypass (`<div>111</div><div>192.0.<link>2.8</div>` passes both collectors) while omitting Condition-1/HTML5 boundaries (`<style>`, `<script>`, `<textarea>`, `<template>`, `<hgroup>` — **P1-1**).
  - **GR P1-2 (θ `§4` link destinations & single tilde)**: **Partly closed.** GR's exact cases stop, but `lnk`/`cm`/per-line trigger fail on **P1-5** (crossing span deletes second half), **P1-6** (>2000-char title fallback), **P1-7** (raw-line-only prefilter & multiline link `odd=False`), and **P1-8** (bracketed link text & short comments). Stage-2 lacks link unwrapping altogether (**P1-3**).
  - **GR P1-3 (θ runner `smi_read`)**: **Closed** (51/51 adversarial probes incl. `BASH_COMPAT=50` + `ulimit -f 1`, `ulimit -f 32` + 24 KB, 256-byte round-trip, `od` errors, 8 hostile `IFS`).
  - **GR P2-1 (caller `IFS`)**: **Closed on θ `§2`/`§4`/`§5`** (10/10 hostile `IFS`, `gsb/probe_03_ifs_redteam.json`; precheck `IFS` equivalent-mutant claim in §3 also confirmed true across 8/8 `IFS` in `gs0/probe_precheck.json`). **Open on Stage-2 collection v2** (**P1-2**).
  - **GR P2-2 (`VOID`-first walk)**: **Closed on θ `§2`/`§4`** (minor symlink-dir/dangling-sidecar polish **P3-3**); **open on frozen runner `dup_ok`** (**P2-3** — add after V1 collection) and partially gapped on advisory precheck (**P2-4**).
  - **GR P2-3 (pins generator pair binding)**: **Partly closed** — GR's `list_swapped`, `active_pending`, dup `decision_state`, extra lowercase run/sha are blocked, but `"무효_런": []`, unbounded/uppercase-hex regex, ledger `_nodup`, and non-string `statement` remain (**P2-7**).
  - **GR P3 (dangling `STOPPED.txt` in θ `§4`)**: **Closed** (`T:555`, verified `V10`).

- **P2 (New silent wrong paths & scaling)**:
  - **Introduced directly by GS fixes**: **P1-1** (over-broad `BRK` metadata tags destroying real addresses in `cells()`), **P1-5** (`lnk` crossing-span bug), **P1-6** (`cm` >2000-char title returning `-1`), **P1-7** (per-line raw-only prefilter + multiline `odd=False`), and **P2-5** (precheck dropping `u <= 100` in `4a09b2d70`).
  - **Pre-existing / parity silent wrong paths**: **P1-2** (Stage-2 `IFS=$'\n\t'` corrupting `redaction_proof.txt`), **P1-3** (Stage-2 missing links), **P1-4** (Stage-2 `CTL` deleting `\x0c`/`\x0b`/`\u0085`), **P1-8**, **P2-1**, **P2-2**, **P2-4**, **P2-7**.
  - **Scaling & `TLD`**: `links()` itself is near-linear (`[a](`×2000: 16.6 ms; `title_2k_chain` n=400: 0.63 ms); a 223-byte clean line combining all markup kinds with depth-5 nested links hits the 512-view cap (`rc=2`, fail-closed, `gsb/probe_02b_scaling.json`). Stage-2 `forms()` produces <= 83 views (3.0 MiB worst-case: 41 views, 13.8 s, no cap truncation). `TLD = ~(?!/)` preserves `~/` home paths while catching `~/work/foo 192.0.~2.8~` and `192.0.~2.8~/`, except fullwidth `～` missed by the raw-line prefilter (fixed by **P1-7**).

- **P3 (Pins at `4a09b2d70`, V1 rerun collectibility/judgeability, 12-21 `UTIL_MAX=100`)**:
  - All executable pins (6 code pins, `CODE_SHA = 54c3da6244a69d5d…`, 19 input pins, `PIN_PATHS`, `RUN_SHA = e26c1da7…`, `DRV_SHA`, `CK`, `VOID`) are **100% consistent** across `§2` (`c382d2de11c1db4e`), `§4` (`331538d71971cdf2`), `§5` (`9a5819908f2797a4`), runner, card, ledger, and `decisions.json` (only prose `CODE_SHA 0ff563bd…` is stale, **P3-5**).
  - The 12-21 V1 rerun (`§2 c382d2de11c1db4e`, runner `e26c1da7…`, `61%` max util, amendment 6 `node.txt`) **is collectible by `§4` and judgeable by `§5`** cleanly (`gsb/probe_06` `L13` + `§5` `v1-judge` E2E pass), **once `§4`'s leak-scanner P1-1 & P1-5..P1-8 are patched** (which does not touch the frozen runner or `§2` pins!).
  - **`UTIL_MAX=100` (`4a09b2d70`)**: Verified across 25/25 boundary & malformed sample cases (`gs0/probe_util_max_100.json`, `gsb/probe_07`) — **opens no path other than allowing valid integer utilisations 0–100 %** (`101`, `0101`, `8001/61`, `-1`, `+50`, `50.0`, `[N/A]`, multi-line, NUL all stop).

- **§3 Boundary-list question**:
  - **Remove 17 listed names from `BRK` (in both Stage-2 and θ `§4`)**:
    - 15 non-visual / metadata / void / table-column / document-wrapper tags: `base`, `basefont`, `body`, `col`, `colgroup`, `frame`, `frameset`, `head`, `html`, `link`, `menuitem`, `noframes`, `param`, `title`, `track`.
    - 2 inline-outside-`<select>` tags: `option`, `optgroup`.
    - *(As proved in **P1-1**, keeping them in `BRK` is **not** harmless — it creates a real silent-leak bypass on both collectors when placed inside an identifier inside a block/table cell.)*
  - **Add to `BRK` (10 visual block / replaced elements)**: `hgroup`, `xmp`, `listing`, `textarea`, `select`, `button`, `input`, `img`, `svg`, `noscript`.
  - **Strip with contents before `cells()` (4 hidden-content containers)**: `style`, `script`, `template`, `title` (`<tag...>...</tag>` → `" "`).
