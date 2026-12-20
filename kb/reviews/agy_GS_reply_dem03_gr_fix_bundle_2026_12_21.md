---
title: "agy GS 회신 (⚑보조) — DEM 요청문 03 GR 고친 묶음 재확인 (4a09b2d70) — (i) 회수 v2 자동 push NO-GO · (iv-a) θ §4 회수 자동 push NO-GO · (iv-b) §5 GO · (iv-c) V1 에 쓴 §2 · 실행기 · 개정 6 GO · P0 없음 · P1 8 · P2 7 · P3 6"
date: 2026-12-21
updated: 2026-12-21
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, agy, reply, letter]
letter: GS
track: wad
channel: agy
kind: reply
status: "수령 2026-12-21 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 48 항목 반입 → kb/reviews/agy_GS_reply_evidence_2026_12_21/ · SHA256SUMS 47 --strict 일치 · 시험용 주소만 (192.0.2.x · 2001:db8::/32 · example.invalid · 합성 경로 /home/alice) · ⚑보조 — Codex 판정과 같은 무게로 '확인됨' 처리 안 함 · 대조표 claude_GS_reconcile_…)"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GS_prompt_dem03_gr_fix_bundle_2026_12_18.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GS_reply_evidence_2026_12_21/` (ZIP sha256 `1dfb22db7f4de7f4…` · 회신 마크다운 sha256 `17196a5b013302e7…`) · 처분표 `kb/reviews/claude_GS_reconcile_dem03_gr_fix_bundle_2026_12_21.md`

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 먼저 붙여 넣은 한국어 요약 (같은 회신의 앞부분).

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

---

## 부록 — 사용자가 붙여 넣은 agy 창 한국어 요약 (2026-12-21)

M6 Verdicts (`claude/evac-2026-12-16 @ 4a09b2d70`)

* (i) Stage-2 collection v2 (`ba381f6618699818`, incl. auto-push) for `111`, `110`, `010r1`: NO-GO. GR P1-1 은 기존 6개 누출 사례와 `EMS (1,2,1,1)` 에서 닫혔으나, 수정 없는 `ba381f6618699818` 의 모의 원격 push 종단 시험에서 P1 4건이 재현됨 — ① 64태그로 넓힌 `BRK` 의 비시각 메타데이터 태그 17종이 `cells()` 내부에서 실주소를 끊는 새 우회 + Condition-1/HTML5 경계 누락(P1-1), ② 호출자 `IFS=$'\n\t'` + 미검사 `sha256sum` 이 손상된 `redaction_proof.txt` 를 `rc=0` 으로 push 해 판독 실패(`rc=2`) 및 재회수 차단 유발(P1-2), ③ 마크다운 링크 벗김 부재(P1-3), ④ `CTL` 의 `\x0c`/`\x0b`/`\u0085` 공백 삭제(P1-4).
* (iv-a) θ V1 collection `§4` (`331538d71971cdf2`, incl. auto-push) for the 12-21 V1 rerun: NO-GO. 12-21 V1 재실행(`gbthv1_20261221_063048`, 러너 `e26c1da7…`, `UTIL_MAX=100`)의 정상 로그는 회수 가능하나, GS-B 가 추가한 `§4` 누출 검사기(`lnk`, `cm`, 줄별 필터 `lv`, 64태그 `BRK`)에서 P1 5건(P1-1 공용 `BRK` 과잉/누락, P1-5 `lnk` 교차 구간 주소 후반 삭제, P1-6 `cm` 2,000자 제목 상한 `-1` 폴백, P1-7 원문 `x` 전용 줄별 트리거 + 여러 줄 링크 `odd=False`, P1-8 대괄호 포함 링크 텍스트 및 CommonMark §6.6 짧은 주석 `<!-->`/`<!--->`)이 모의 원격 push (`rc=0`) 까지 재현됨. (~25줄 수정으로 동결된 러너·`§2` 핀을 건드리지 않고 전부 차단 가능함을 `gsb/probe_07_util_max_and_fix_verify.json` 에서 확인.)
* (iv-b) Cloud `v1-judge` with `§5` (`9a5819908f2797a4`): GO (적법 회수된 비-무효 12-21 봉인의 sha256 을 `kb/open_items.md` 와 카드에 커밋한 뒤 실행 기준). GR P2-1 (`IFS`) 은 적대적 `IFS` 10/10 통과, `VOID` ID/SHA 차단·`PIN_PATHS`/`PIN_CODE`·`_nodup` 원장·`gb_theta_uma.py v1-judge` 종단 실행 모두 통과.
* (iv-c) `§2` (`c382d2de11c1db4e`) + runner (`e26c1da775374e9c`) as used for the 12-21 V1 rerun: GO. GS-B `§2` 로직, GR P1-3 `smi_read` 수정(51/51), 12-21 `UTIL_MAX=100` 결정(`D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off`, 25/25 표본) 어디에도 이번 V1 런 수용을 막을 결함 없음. V1 회수 완료까지 러너는 동결 유지하고, 회수 직후 러너 `dup_ok`(P2-3) 및 precheck(P2-4, P2-5, P2-6) 수정 권고.
* (ii) 자동 판독 및 (iii) `010r1` / `110` 제출 블록: `7aa627448..4a09b2d70` 무변경 확인 · 변경 필요 사유 없음.

산출물 (검증 완료 · 테스트 주소 `192.0.2.x` · `2001:db8::/32` · `example.invalid` 전용 · 분리일 수치 0건 · 저장소 무변경)

* 회신 마크다운: agy_GS_reply_dem03_gr_fix_bundle_2026_12_21.md (`26,557` B · SHA-256 `17196a5b013302e7bf95592937e7c12bac67625d6995107c0946b4cd2b8b2d8d`)
* 증거 ZIP (`48`파일 · `SHA256SUMS` 47/47 `--strict` 통과): agy_GS_evidence_2026_12_21.zip (`123,855` B · SHA-256 `1dfb22db7f4de7f4f861dbe4fb29f93acb8fb07889854ace8a37d7ba242826c5`)
* 실행 기준선 (`4a09b2d70` 격리 사본 · Python 3.12.3 · Bash 5.2.21): 파일 핀 `14/14` 일치 · `run_gb_theta_uma_kgy.sh --selftest` `201/201` · `test_theta_v1_kgy_precheck.sh` `34/34` & `--mutate` `25/25` (`unshare -Urfp --mount-proc`) · `test_stage2_fetch_block_v2.sh` `283/283` · `theta_v1_kgy_pins.py --selftest` `52/52` & `--check rc=0` · `test_theta_v1_kgy_block.sh` `376/376`.

Findings (P0–P3)
P0: 없음.
P1 (자동 push 차단 필수 수정 — 8건, 전부 `reproduced`)

1. [P1-1 · `reproduced`] 양쪽 수집기의 64태그 `BRK` 목록이 과잉 비시각 태그로 주소를 파괴하는 새 우회를 만들고, Condition-1/HTML5 블록·숨김 경계를 누락함
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:309, 327-331` 및 `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:328, 415, 500-505`
   * 재현 입력/상태 (2단계 모의 push 와 θ `§4` `RX` 양쪽 모두 `rc=0` 통과):
      * 과잉 `BRK` 파괴(4→64 확장으로 새로 도입된 우회): `BRK` 에 든 비시각·메타데이터·열·래퍼 태그 15종(`base`, `basefont`, `body`, `col`, `colgroup`, `frame`, `frameset`, `head`, `html`, `link`, `menuitem`, `noframes`, `param`, `title`, `track`)과 `<select>` 밖 인라인 2종(`option`, `optgroup`)을 블록/셀 안 식별자 가운데 넣으면 `TAG` 는 앞 셀의 `111` 과 붙여(`111192.0.2.8`) 놓치고 `cells()`/`BRK` 는 식별자 가운데 공백을 넣어(`192.0. 2.8`) 놓치지만 브라우저는 식별자를 온전히 표시함: `<div>111</div><div>192.0.<link>2.8</div>`, `<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>`, `<div>111</div><div>192.0.<base>2.8</div>`, `<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>`, `<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>`, `<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>` / `ali<link>ce`, `<table><tr><td>111</td><td>bo<link>x</td></tr></table>`.
      * 누락 경계: `<style>111</style><b>192.0.</b>2.8`, `<script>111</script><b>192.0.</b>2.8`, `<textarea>111</textarea><b>192.0.</b>2.8`, `<template>111</template><b>192.0.</b>2.8`, `<hgroup>111</hgroup><b>192.0.</b>2.8` (2단계는 `<xmp>`, `<listing>`, `<select>` 포함) 모두 양쪽 `rc=0`.
   * 최소 수정: 위 17종을 `BRK` 에서 제거, 실제 시각 블록/치환 10종(`hgroup`, `xmp`, `listing`, `textarea`, `select`, `button`, `input`, `img`, `svg`, `noscript`) 추가, `cells()` 전에 한 줄 숨김 컨테이너 `<(style|script|template|title)(?![A-Za-z0-9:._-])[^\n>]*>.*?</\1[ \t]*>` → `" "` 제거 추가(`gsa/fixes_and_cf.json` 검증 완료).
2. [P1-2 · `reproduced`] 2단계 수집 블록 v2 가 호출자 `IFS=$'\n\t'` 에서 `redaction_proof.txt` 를 조용히 손상시킨 채 `rc=0` 으로 push 함
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:277, 623, 664`
   * 재현 입력/상태: GR P2-1 의 표준 Bash 엄격 모드 `IFS=$'\n\t'` 에서 `ba381f6618699818` 실행 시 `L664` `while read -r r o h` 가 공백 구분 `$TMP/bound` 를 쪼개지 못하고 `sha256sum < "$G/"` 오류를 `| cut` 파이프가 삼켜 `BOUND 01_rigid_d08p00.receipt 01_rigid_d08p00.out <sha> OUT_SHA256 raw= red=` 를 기록한 채 `rc=0` 으로 원격 push (`gb_relax_parent_proofs.py redaction --dir` 은 `rc=2` 거부, `$DST` 존재로 재회수 영구 차단).
   * 최소 수정: `L277` 서브셸 머리에 `IFS=$' \t\n' &&` 추가, `L623`·`L664` 에 `IFS=' '` 명시, `L664` 에서 `[ -f "$G/$o" ] && rh=$(sha256sum < "$G/$o") && rh=${rh%% *} && [ "${#rh}" = 64 ] || exit 1` 검증.
3. [P1-3 · `reproduced`] 2단계 수집 블록 v2 에 마크다운 링크 벗김 부재(GR P1-2 패리티 누락)
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:298-359` ("못 하는 것" `L170-183` 미기재)
   * 재현 입력/상태 (전부 모의 원격 push `rc=0`): `peer [192.0.](https://example.invalid)2.8`, `peer [192.0.](https://example.invalid/v(1))2.8`, `peer [192.0.][r]2.8\n\n[r]: https://example.invalid`, `peer ![192.0.](https://example.invalid/a.png)2.8`, `peer [2001:db8:](https://example.invalid)0:0:0:0:0:7`, `peer [IBB](https://example.invalid)TESTUSER`, `peer [IBB](https://example.invalid)TESTLOGIN`, 파일명 `peer_[192.0.](x)2.8.txt`.
   * 최소 수정: P1-5..P1-8 이 보완된 괄호 균형 인라인 링크 및 참조 링크 벗김을 2단계 `forms()` 에 이식(`gsa/fixes_and_cf.json`), 또는 명시적 범위 제외 비준.
4. [P1-4 · `reproduced`] 2단계 `CTL` 이 `\x0c`(FF)·`\x0b`(VT)·`\u0085`(NEL) 공백을 삭제해 앞 라벨을 식별자에 붙이고 HTML5 태그를 깨뜨림
   * 위치: `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:304, 352`
   * 재현 입력/상태 (전부 모의 원격 push `rc=0`): `111\x0c192.0.<b>2.8</b>`, `111\x0c192.0.*2.8*`, `111\x0cIBB*TEST*USER`, `111\x0cIBB<b>TEST</b>LOGIN`, `111\x0b192.0.*2.8*`, `111\u0085192.0.*2.8*`, `192.0.<b\x0cclass="x">2.8</b>`. (θ `§4` 는 `CTRL` 로 차단 확인.)
   * 최소 수정: 2단계 `forms()` 에서 `[\x0b\x0c\u0085]` 를 `" "` 로 바꾼 기본 뷰를 삭제 뷰와 함께 추가(`gsa/fixes_and_cf.json`).
5. [P1-5 · `reproduced`] θ `§4` 새 `lnk` 교차 구간(crossing-span) 버그가 IPv4·IPv6·계정·호스트명의 후반부를 삭제하고 `odd=False` 로 통과시킴
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:396-414` (`lnk` `L409-413`, `links` 폴백 `L399-400`)
   * 재현 입력/상태 (유효 CommonMark 0.31.2 한 줄 링크, 모의 원격 push `rc=0` · 파일명 포함 `gsb/probe_06` `L01`–`L04`, `F04`):
      * `peer [192.0.](https://example.invalid "a [b]((c")2.8))` (렌더링 결과 `peer 192.0.2.8))`), 작은따옴표·`<...>` 미끼 변형, `peer [2001:db8:](https://example.invalid "a [b]((c"):77))`, `peer [ali](https://example.invalid "a [b]((c")ce))`, `peer [bo](https://example.invalid "a [b]((c")x))`.
   * 원인: 바깥 링크 제목 안의 `[b](` 가 바깥 닫힘 `")` 뒤까지 교차 구간 `sp[1]` 을 만들고, `L411` 이 `sp[k + 1][1] <= e` 확인 없이 `sp[0]` 을 건너뛰어 `sp[1]` 만 치환하면서 `2.8)` 을 삭제 → 다음 단계에서 `end[p]` 폴백(`odd=False`)으로 `peer 192.0.` 만 남김.
   * 최소 수정: `lnk` (`T:409-413`) 에 `if a < j: continue` 및 완전 내포 조건 `if k + 1 < len(sp) and sp[k + 1][0] < e and sp[k + 1][1] <= e: continue` 추가(`gsb/probe_07` 검증 완료).
6. [P1-6 · `reproduced`] θ `§4` `cm` 2,000자 제목 상한이 `-2` 대신 `-1` 을 반환해 `end[p]` (`odd=False`) 로 폴백(`§8` 설명과 모순)
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:373-374, 399-400, 898`
   * 재현 입력/상태: `peer [192.0.](https://example.invalid "<2005 a's>)b")2.8` → 모의 원격 push `rc=0` (`gsb/probe_06` `L05`).
   * 최소 수정: `T:374` `return -1` → `return -2` (`odd=True` fail-closed · `gsb/probe_07` 검증 완료).
7. [P1-7 · `reproduced`] θ `§4` 줄별 트리거가 원문 `x` 만 검사(ANSI/ZWSP/마크다운/NFKC 로 드러난 `](`·전각 `～` 누락)하고, 전체 텍스트 `links` 가 여러 줄 링크를 `odd=False` 로 통과시킴
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:335, 362, 378, 495-506`
   * 재현 입력/상태 (전부 모의 원격 push `rc=0`, `gsb/probe_06` `L06`, `L07`, `L09`, `L10`, `gsb/probe_02` `A01`–`A08`, `A11`):
      * `]` 와 `(` 사이 서식: `peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8`, `peer [192.0.]\u200b(https://example.invalid/v(1))2.8`, `\u034f`, `**`, `__`, ```, `\r`, 전각 `］（`, 전각 물결 `peer 192.0.\uff5e2.8\uff5e`.
      * 유효 여러 줄 링크: `peer [192.0.](\nhttps://example.invalid/v(1))2.8`, `peer [192.0.](https://example.invalid "a\nb)c")2.8` (`cm` 이 `\n` 을 허용해 `links(s)[1]` 이 `odd=False` 인 반면 `lv` 는 줄 단위라 벗기지 못함).
   * 최소 수정: 원문 `x` 뿐 아니라 모든 `s in vs` 의 중복 제거 줄에 줄별 트리거를 적용하고, `links(s)[0]` 에 `\n` 이 포함된 구간이 있으면 `views(lnk(s))` 를 `vs` 에 추가(`gsb/probe_07` 에서 정상 여러 줄 코드 `x = arr[i](\n y)` 오탐 없음까지 검증).
8. [P1-8 · `reproduced`] θ `§4` `OPEN`/`LNK` 의 대괄호 포함 링크 텍스트 누락 및 `TAG`/`CMT` 의 CommonMark §6.6 짧은 주석(`<!-->`, `<!--->`) 누락
   * 위치: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:312-313, 319, 329, 396-405`
   * 재현 입력/상태 (모의 원격 push `rc=0`, `gsb/probe_06` `L08`, `L11`, `gsb/probe_02` `B05`–`B08`, `B26`–`B27`, `C03`–`C08`): `peer [a [b] 192.0.](https://example.invalid/v(1))2.8`, `peer [\[x\] 192.0.](https://example.invalid/v(1))2.8`, `peer [`]` 192.0.](https://example.invalid)2.8`, `peer 192.0.<!-->2.8`, `peer 192.0.<!--->2.8`, `<!--x--!>`, `<?x?>`, `<!DOCTYPE x>`, `<![CDATA[2.8]]>`.
   * 최소 수정: `links(t)` 에서 `OPEN` 으로 잡히지 않은 `](` 위치가 있으면 `odd = True` 설정(`arr[0](bar)` 는 `OPEN` 매칭이라 오탐 0); `CMT` 를 `r"<!-->|<!--->|<!--.*?--!?>"` 로 확장(`gsb/probe_07` 검증 완료).

P2 (7건, 전부 `reproduced`)

* P2-1 [`reproduced`] 2단계 CommonMark §6.6 원시 HTML (`192.0.<?pi?>2.8`, `192.0.<!A x>2.8`, `192.0.<![CDATA[]]>2.8`) 및 HTML5 한 줄 태그(`<b class="x"id="y">`, `<b/class=x>`, `<b/ >`) 미제거 (`fetch_block_v2.md:306-308`, `gsa/e2e_repro.json`).
* P2-2 [`reproduced`] 2단계 `EMS`+`TAG` 순서 우회: `<b>111</b>_<i>IBB</i><b>__TEST__</b>USER` · `<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7` (`fetch_block_v2.md:314-325, 341-348`; `Default_Ignorable_Code_Point` 밖 `Cf` 32자 `\u0600` 등도 `CTL` 누락). 짝 `__([^_\n]+)__` → `\1` 뷰 추가.
* P2-3 [`reproduced`] 동결 러너 `dup_ok` (`run_gb_theta_uma_kgy.sh:346-359`): 무효 폴더 삭제, 봉인 삭제+`done.txt RC=0`/`.sha256`/`verdict=봉인 끝` 잔존, `$RUNS/$VID` 심볼릭 링크가 `--check rc=0` 통과(`gs0/probe_runner_p22.json`). V1 회수 후 `§2 ①` 의 무효 우선 순회+`okrec`+상위 `! -L` 반영 권고.
* P2-4 [`reproduced`] Precheck (`dem_req03_theta_v1_kgy_precheck_2026_12_18.md:46, 56, 63, 65-70, 86`): `pgrep` 오류(`rc=127`/`2`)를 `| wc -l` 이 `0` 으로 가려 실 `pw.x` 가동 중에도 `✅ 확인 끝`; 호출자 `set -f` (`noglob`) 시 비-무효 봉인 폴더를 통째로 건너뛰고 `✅ 확인 끝`; `mpiexec`/`orterun`, `RC=00`/2줄 `RC=0`/`DRIVER_RC=0`, `$VID/done.txt` 누락(실제 `§2`/러너는 멈춤) 모두 `✅` (`gs0/probe_precheck.json`).
* P2-5 [`reproduced`] Precheck GPU 검사(`precheck.md:58-59`): `4a09b2d70` 에서 `[ "$u" -le 30 ]` 을 지우며 `[ "$u" -le 100 ]` 상한을 빠뜨려 `3889, 101`·`3889, 9999999`·복수 GPU·`nvidia-smi` `rc=1`·NUL 바이트 모두 경고 0 (`✓`) 출력(`gs0/probe_precheck.json`).
* P2-6 [`reproduced`] `test_theta_v1_kgy_precheck.sh:17, 155-163`: `unshare` 에 `-U -r` 누락으로 비특권 호스트에서 기본 시험 실패(`22/34`) 시에도 `--mutate` 가 기준선 통과 확인 없이 `변이 25/25 빨강 (rc=0)` 거짓 녹색 반환(`gs0/probe_precheck.json`).
* P2-7 [`reproduced`] `theta_v1_kgy_pins.py:148-158, 196`: `"무효_런": []` 시 루프 건너뛰어 무효 런 소거 허용(`rc=0`), 경계 없는/소문자 전용 정규식(`<64hex>f`·`gbthv1_20261218_0911549`·대문자 2번째 64-hex 통과), 체크포인트 원장 `_nodup` 누락(`L196`), 비문자열 `statement` `TypeError` (`gsb/probe_05_pins_generator_redteam.json` `G01`–`G07`).

P3 (5건)

* P3-1 [`reproduced`] 2단계 `L669` `xargs -d '\n' sha256sum` 의 `--` 누락으로 `-note.txt` 파일명 실패(fail-closed, `gsa/ifs_and_extras.json`).
* P3-2 [`reproduced`] 요청서 §3 의 "2단계 `+ w` (`L356`) 미검증·중복" 주장은 부정확: `<td>111</td><td>192.0.<b id=* class=_>2.8</b></td>` 이 `+ w` 제거 변이를 잡음(`gsa/ifs_and_extras.json`).
* P3-3 [`reproduced`] θ `§2`/`§4` (`T:152, 155, 546, 549`): `VOID` `! -L` 이 잎 파일만 검사(`$a`, `$a/out` 미검사), `okrec` 이 깨진 `.sha256` 심볼릭 링크 미검사(`gsb/probe_04`).
* P3-4 [`reproduced`/`read only`] 러너 `r45g` 의 잔여 `31`(`run_gb_theta_uma_kgy.sh:1114`), `chain.log:414`·`watch:228` 의 구 12-17 "사용률로 남의 계산 없음" 문구, precheck 문서 구 `64cada50` 참조·`reg()` `-f` 누락·`state.txt` `! -L` 누락·`set +H` 호출자 `$-` 변경, `apps_q:168` 리다이렉션 전 `rm -f` 권장.
* P3-5 [`reproduced`] 문서 지문 드리프트: `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:778` 및 GS §0 의 `CODE_SHA 0ff563bd…` 는 구값(실제 실행 핀 `54c3da6244a69d5d…`); GS §0 "Block fingerprints" 의 `§2 8898735de0c87dba`·`§4 31fd940679720221` 도 `d29905e33` 값(실제 `4a09b2d70` 은 `c382d2de11c1db4e`·`331538d71971cdf2`).

Short Answers to P1–P3 & §3 Boundary-List Question

* P1 (GR 지적 해소 여부):
   * GR P1-1 (경계 태그 — 2단계 · θ `§4`): 부분 해소. GR 6건과 `111<br><b>192.0.</b>2.8` 은 막히나, 64태그 확장으로 과잉 메타데이터 태그 우회와 Condition-1/HTML5 누락이 양쪽 수집기에 존재(P1-1).
   * GR P1-2 (θ `§4` 링크 · 단일 물결): 부분 해소. GR 원사례는 막히나 P1-5·P1-6·P1-7·P1-8 미해소(2단계는 링크 미구현 P1-3).
   * GR P1-3 (θ 러너 `smi_read`): 완전 해소 (51/51 재현 · `BASH_COMPAT=50`/`ulimit -f 1`/`ulimit -f 32` 24 KB/256바이트/`od` 실패/8종 적대 `IFS` 전부 통과).
   * GR P2-1 (호출자 `IFS`): θ `§2`/`§4`/`§5` 완전 해소 (10/10 적대 `IFS`; precheck §3 등가 변이 주장도 8/8 `IFS` 로 사실 확인). 2단계 수집 v2 는 미해소(P1-2).
   * GR P2-2 (`VOID` 우선 순회): θ `§2`/`§4` 해소(경미 보강 P3-3); 동결 러너 `dup_ok` 는 미반영(P2-3 — V1 회수 후 추가 권고), precheck 는 보강 필요(P2-4).
   * GR P2-3 (핀 생성기 짝 묶음): 부분 해소 (`list_swapped`/`active_pending`/중복 `decision_state` 차단, P2-7 잔여).
   * GR P3 (θ `§4` 깨진 `STOPPED.txt`): 완전 해소 (`T:555`).
* P2 (신규 조용한 오동작 & 성능):
   * 이번 수정이 직접 도입한 신규 오동작: P1-1(과잉 `BRK` 17종), P1-5(`lnk` 교차 구간), P1-6(`cm` 2k `-1` 폴백), P1-7(원문 전용 줄별 트리거 + 여러 줄 링크 `odd=False`), P2-5(precheck `u <= 100` 누락).
   * 성능/확장성: `links()` 자체는 준선형(`[a](`×2000 = `16.6 ms`, `title_2k_chain` 400 = `0.63 ms`); 2단계 `forms()` 도 최대 83뷰(3 MiB 최악 로그 41뷰 `13.8 s`, 상한 잘림 없음). θ `views(ln, ALL)` 은 모든 서식+깊이 5 중첩 링크 223바이트 정상 줄에서 512뷰 상한에 도달하나 `rc=2` fail-closed. `TLD` 는 `~/` 홈 표지를 보존하면서 `~/work/foo 192.0.~2.8~` 를 잡음(전각 `～` 만 P1-7 로 보완).
* P3 (`4a09b2d70` 핀 일관성 · 12-21 V1 재실행 회수/판독 가능성 · `UTIL_MAX=100`):
   * 실행 핀 전부(코드 6, `CODE_SHA = 54c3da6244a69d5d…`, 입력 19, `PIN_PATHS`, `RUN_SHA = e26c1da7…`, `DRV_SHA`, `CK`, `VOID`)가 `§2`/`§4`/`§5`·러너·카드·원장·결정 간 100% 일치(본문 문구 `0ff563bd…` 만 드리프트, P3-5).
   * 12-21 V1 재실행(`§2 c382d2de11c1db4e`, `61%` 최대 사용률, 개정 6 `node.txt`)은 `§4` 누출 검사기(P1-1, P1-5..P1-8)만 수정하면 동결된 러너·`§2` 핀 변경 없이 `§4` 회수 및 `§5` `v1-judge` 까지 정상 통과함.
   * `UTIL_MAX=100`: 25/25 경계·비정상 표본 검증 결과 정수 사용률 0–100 % 허용 외의 어떤 경로도 열지 않음(`101`, `0101`, `8001/61`, `-1`, `+50`, `50.0`, `[N/A]`, 복수 줄, NUL 전부 차단).
* §3 경계 태그 목록(`BRK`) 질문:
   * 제거해야 할 목록(17종 — 양쪽 수집기 공통): 비시각·메타데이터·열·래퍼 15종(`base`, `basefont`, `body`, `col`, `colgroup`, `frame`, `frameset`, `head`, `html`, `link`, `menuitem`, `noframes`, `param`, `title`, `track`) + `<select>` 밖 인라인 2종(`option`, `optgroup`). P1-1 에서 입증했듯 이들을 `BRK` 에 남겨 두면 무해하지 않고 양쪽 수집기 모두에서 실주소 누출 우회를 만듦.
   * 추가해야 할 목록: 시각 블록/치환 10종(`hgroup`, `xmp`, `listing`, `textarea`, `select`, `button`, `input`, `img`, `svg`, `noscript`)을 `BRK` 에 추가하고, 숨김 컨테이너 4종(`style`, `script`, `template`, `title`)은 `cells()` 전 내용 포함 `" "` 치환.
