---
title: "agy GT 회신 (⚑보조) — DEM 요청문 03 GS 고친 묶음 재확인 (bd8e7d0cf) — (i) 회수 v2 자동 push NO-GO · (iv-a) θ §4 회수 자동 push NO-GO · (iv-b) §5 GO · (iv-c) V1 런 GO · P1 13 계열 (2 단계 7 · θ 6) · P2 9 · P3 7"
date: 2026-12-21
updated: 2026-12-21
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, agy, reply, letter]
letter: GT
track: wad
channel: agy
kind: reply
status: "수령 2026-12-21 (사용자 붙여 넣음 · 전체 회신서 + 증거 ZIP 43 항목 반입 → kb/reviews/agy_GT_reply_evidence_2026_12_21/ · SHA256SUMS 42 --strict 일치 · 회신 원문 sha256 985134b03e22a8eb… · 시험용 주소 · 가짜 이름만) · ⚑보조 · 대조표 claude_GT_reconcile_dem03_gs_fix_bundle_2026_12_21.md"
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: mixed
evidenceScope: multi-source-primary
---

요청: `kb/reviews/codex_GT_prompt_dem03_gs_fix_bundle_2026_12_21.md` (Codex 와 같은 글 · 서로의 회신은 안 붙임) · 증거 `kb/reviews/agy_GT_reply_evidence_2026_12_21/` (ZIP sha256 `a54072eae7220e2a…`) · 대조표 `kb/reviews/claude_GT_reconcile_dem03_gs_fix_bundle_2026_12_21.md`

> ⚑보조 — agy 판정은 Codex 판정과 같은 무게로 '확인됨' 처리하지 않는다 (반박 두 곳 규칙). 아래는 증거 ZIP 의 회신 마크다운 원문 그대로 · 맨 아래 부록은 사용자가 붙여 넣은 agy 창 요약의 머리 (판정 · 인계 · 검증 요약).

# [Independent Blind Review · agy] DEM Request 03 · Letter GT (`bd8e7d0cf`)

## M6 Verdicts

- **(i) Stage-2 collection v2 (`7564d9a086718064`, incl. automatic push): `NO-GO`**
  - Seven independent P1 silent-push bypass families (`P1-A1`–`P1-A7`) slip past **both** `views` and `guard` and auto-push unredacted RFC test addresses / usernames to a bare mock `origin.git` with `rc=0` (**11/11** full E2E reproductions).
  - Separately, `rd.py proof` (`P2-1`) aborts collection of legitimate early-crash failed Stage-2 jobs where a bound step failed before emitting `$HOME` (`raw == red`, accepted by `gb_relax_parent_proofs.py`), `guard` false-stops on common HPC/OpenMPI/UCX/PCIe/decimal-multiplication lines (`P2-2`), and missing `shopt` resets break under caller `nocasematch`/`nullglob` (`P2-4`).
- **(iv-a) θ `§4` collection (`f126e98aca496fec`, incl. automatic push): `NO-GO`**
  - S10 history/permission/glob/VOID checks and P3 12-21 V1 collectibility are verified solid (**0 P0/P1** in `§2`/`§4 ①`/precheck/pins scope), **but** six independent P1 silent-push bypass families (`P1-B1`–`P1-B6`) slip past `§4 ③` `RX` and `hz` and auto-push verbatim payloads to mock `origin.git` with `rc=0` (**16/16** full E2E reproductions, including inside `out/v1_uma_energies.json`; plain-IP control `E2E_17` stops `rc=1`).
  - Fixing `§4 ③` does **not** touch the frozen runner (`e26c1da775374e9c`) or any pin region in `§2`/`§4`/`§5`. (If collecting the 12-21 V1 run immediately without waiting for another `§4` auto-push round is desired, manual local inspection without auto-push is viable, but `§4 f126e98aca496fec` with auto-push is `NO-GO`.)
- **(iv-b) θ `§5` (`9a5819908f2797a4`): `GO`** — unchanged since GS (`4a09b2d70..bd8e7d0cf` diff empty); verified E2E extracting a `4a09b2d70` snapshot and driving real `tools/wad/gb_theta_uma.py v1-judge` with `PIN_CODE` (`rc=0`, synthetic seal).
- **(iv-c) 12-21 V1 run (`gbthv1_20261221_063048`, made with `§2 c382d2de11c1db4e` + frozen runner `e26c1da775374e9c`): `GO`** — keep preserved as-is, do not rerun; keep runner frozen until V1 is collected, then apply GS S18/S19 fixes as planned.
- **(ii) Automatic reading & (iii) `010r1` (`48255005215b2b79`) / `110` (`6a5695e56e9ca49c`) submit blocks:** Unchanged since GS (`4a09b2d70..bd8e7d0cf` diff empty; 14/14 file pins and 9/9 block pins verified); no new reason to change them.

---

## Verification Scope & Pin Check (`bd8e7d0cf`)

- **Isolation & hygiene:** Audited strictly in an isolated read-only detached checkout (`/tmp/gt_review_bd8e7d0cf`) at `bd8e7d0cf`. Zero jobs submitted, zero production UMA/DFT runs, zero repository edits, zero separation-work values read or written, zero other GT replies read (none present in repo). All probes use RFC test addresses only (`192.0.2.x`, `2001:db8::/32`, `example.invalid`).
- **Pins:** **14/14** file SHA-256 pins and **9/9** block bash-fence fingerprints match Letter GT verbatim; `git diff 4a09b2d70..bd8e7d0cf` across all 9 declared-unchanged files is empty.
- **Included suites reproduced independently:**
  - `tools/wad/test_stage2_fetch_block_v2.sh`: **504/504 (`rc=0`)**; 36/36 GS-A counterexamples closed; real `db/raw/dem_req03_gb_relax_010_402147` clean (`rc=0`, max 8 views << `VCAP=512`).
  - `tools/wad/test_theta_v1_kgy_block.sh`: **422/422 (`rc=0`)** under `unshare -Upf --map-current-user --mount-proc`; 30/30 GS-B `§4` counterexamples closed.
  - `tools/wad/theta_v1_kgy_pins.py`: `--selftest` **69/69**, `--check` `rc=0`, `--write` **0 diff**.
  - `tools/wad/test_theta_v1_kgy_precheck.sh`: **74/74 (`rc=0`)**; `--mutate` **55/55 red** (broken baseline asserts `rc=2`).

---

## Findings (P0–P3 at `bd8e7d0cf`)

### P0 — None

No P0 defect (scientific corruption, wrong-code/wrong-input execution, or pin mismatch) was found in GT-A or GT-B.

---

### P1 — Silent Auto-Push Leak Bypasses (13 Families: 7 GT-A, 6 GT-B1; all `reproduced`)

#### GT-A: Stage-2 Collection v2 (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md`)

1. **P1-A1 · Entity-decoded invisible / format characters bypass both `forms` and `guard`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:526-535,566-570,634,638,640`
   - **Concrete failing input:** `peer 192.0.&#x200b;2.8` (also `&ZeroWidthSpace;`, `&shy;`, `&#x034f;`, `&#xfeff;`, `&#x2060;`, `&#xfe0f;`, `&#xe0100;`), `2001:db8:&#x200b;:7`, `ali&#x200b;ce` (for username `alice`).
   - **Why it fails:** In `forms()`, `CTL` runs once at `L527` **before** `ent` (`html.unescape`, `L531`), so entity-decoded invisibles (`\u200b`, `\xad`, `\u034f`, …) remain in the text and split the IP/name in every view. In `gtok()`, `GE` (`L567-570`) replaces the entity with its literal decoded character `r = "\u200b"` with `h = False`, leaving `\u200b` inside `c`, which breaks `[0-9.]+` at `r = 2` octets, breaks `[0-9A-Fa-f:]+`, and prevents any 3-gram in `g3` from matching across the invisible character. Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_entity_zwsp_ipv4`, `E2E_P1_entity_zwsp_ipv6_user_host`).
   - **Smallest fix:** Re-apply `CTL.sub("", ...)` (and `SPC`) **after** `ent` and `nfk` in `forms()`, and in `gtok()` strip `CTL` (and all Unicode `Cf`/`Mn`/`Me`) from `r = html.unescape(...)` so decoded invisibles disappear from `c` before `ghit()`.

2. **P1-A2 · Multiline CommonMark §6.6 raw HTML tags bypass both `TAG` and `guard`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:367,560,634,638,640,657` (refutes doc assumption at `L195-196`)
   - **Concrete failing input:**
     ```text
     192.<b
     class="x">0.2.8 ok</b>
     al<b
     class="x">ice ok</b>
     2001:<b
     class="x">db8:0:0:0:0:0:7 ok</b>
     ```
   - **Why it fails:** `TAG` is strictly single-line (`L367`). `guard()` inspects each line independently (`L657`), so on line 1 `192.<b` has only `r = 1` octet (`r > 1` fails at `L634`), `2001:<b` has only 1 colon (`>= 2` fails at `L638`), and `al<b` puts the formatting position at `p == len(c)` (`0 < p < len(c)` fails at `L640`). Line 2 starts with `class="x">` which does not match `GH` (`<...`). Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_ml_commonmark_tag_ipv4_user`).
   - **Smallest fix:** Treat any line containing an unclosed tag opener (`<[A-Za-z][^<>]*$`, without closing `>`) followed by a closing `>` on a later line as unparsed formatting (fail-closed) — or strip multiline CommonMark §6.6 tags in a whole-text view before scanning.

3. **P1-A3 · CommonMark §4.7 multiline-label and container-block shortcut reference links bypass both `lnk` and `guard`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:408,578`
   - **Concrete failing input:**
     - Multiline label: `[192.0.\n]: https://example.invalid\n\n[192.0.]2.8`
     - Blockquote / list container refdef: `> [192.]: https://example.invalid\n\n[192.]0.2.8` (also `- [192.]: ...`, `> [ali]: ...`, `> [2001:]: ...`)
   - **Why it fails:** `REFDEF` (`L408`) only matches single-line, top-level `^ {0,3}\[...\]:` definitions (forbidding `\n` in labels and ignoring `>` / list-item container prefixes). Meanwhile `gtok2()` (`L578`) returns `[]` whenever `](`, `][`, `]:`, and `![` are all absent on the use line `[192.]0.2.8` or `[192.0.]2.8`. Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_cm_ml_refdef_shortcut`, `E2E_P1_cm_bq_1oct_refdef`).
   - **Smallest fix:** Permit CommonMark container prefixes (`(?: {0,3}(?:> ?|[-*+]|[0-9]{1,9}[.)])[ \t]+)*`) and multiline labels in `REFDEF`, and either add a bracket-stripping view for shortcut `[...]` or check bare `[...]` referencing a defined/multiline label in `gtok2()`.

4. **P1-A4 · Unmatched backtick / GFM tilde framing + backslash escape bypasses both `forms` and `guard`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:524-554,572-575,634` (refutes doc note at `L194`)
   - **Concrete failing input:** ```` 111``192\.0.2.8```999 ```` and `111~~~192\.0.2.8~~~~999`
   - **Why it fails:** `forms()` has no backslash-unescape view (`L194`), relying on `guard` to catch `\.`. Inside `gtok()`, the two backtick/tilde runs strip to `""` (`h = False`), leaving `111192.0.2.8999`, where `111192` and `8999` exceed 255 — so only **two** valid 0–255 octets (`0.2`) remain (`r = 2`), which misses the soft-formatting threshold `r > 2` at `L634`. Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_bt_backslash_ipv4`, `E2E_P1_tilde_backslash_ipv4`).
   - **Smallest fix:** Add a backslash-unescaped view in `forms()` (after emphasis stripping), or count backslash escapes (`GB`) next to digits/dots as hard formatting (`h = True`) in `gtok()`.

5. **P1-A5 · Single-line HTML5 tags (quoted `>` + empty attr, non-ASCII tag name) and HTML5 bogus comments bypass both `TAG` and `GH`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:365-367,560`
   - **Concrete failing input:** `192.<b title="a>b" x=>0.2.8`, `al<b title="a>b" x=>ice`, `192.<b-é title="a>b">0.2.8`, `192.</1<1>0.2.8`, `192.<!1<1>0.2.8`
   - **Why it fails:** `TAG` (`L367`) rejects empty `x=` attribute values, non-ASCII tag names, and bogus end/decl tags `</1...>`/`<!1...>`. Simultaneously, `GH` (`L560`) uses `[^<>]*>?`, so it stops early at the `>` inside `title="a>b"` (leaving `b" x=>` between `192.` and `0.2.8`) or at `<1` inside `</1<1>` (leaving `192.` separated from `0.2.8`, `r = 1` on line left and `r = 2` on right with non-touching offset). Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_html5_gt_emptyattr`, `E2E_P1_html5_bogus_comment`).
   - **Smallest fix:** Make `GH` quote-aware (`(?:[^<>"']|"[^"]*"|'[^']*')*>?`) and accept HTML5 bogus comments (`</[^A-Za-z][^>]*>`, `<![^>]*>`) and empty `=` attrs in `TAG`/`RAWH`/`GH`.

6. **P1-A6 · 32 Unicode `Cf` format characters outside `Default_Ignorable_Code_Point` bypass both `CTL` and `guard`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:360,566` (GS S20 still open)
   - **Concrete failing input:** `peer 192.0.\ufff92.8 user ali\u0600ce` (and 30 other Unicode `Cf` codepoints such as `U+FFFA`, `U+FFFB`, `U+0601`–`U+0605`, `U+070F`, `U+0890`, `U+110BD`, `U+13430`–`U+1343F`).
   - **Why it fails:** `CTL` (`L360`) enumerates a hardcoded subset of `Default_Ignorable_Code_Point` and omits 32 `Cf` codepoints that render invisible. Neither `forms()` nor `gtok()` strips them. Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_cf_ufff9_ipv4_user`).
   - **Smallest fix:** Strip all `unicodedata.category(ch) == "Cf"` (plus `Mn`/`Me` or existing `Default_Ignorable` list) programmatically in both `forms()` and `gtok()`.

7. **P1-A7 · `<link><noscript>` view split + `grams()` skipping all-digit 3-grams / `<3`-char segments** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:368,371,663-664`
   - **Concrete failing input:** `<div>111</div><div>user12<link><noscript>34</noscript></div>` (for account `user1234`); also 2-char accounts (`li`) or `_`-segmented names (`a_b_c`).
   - **Why it fails:** `BRK` (`L368`) maps `<link>` to a space and `VIS` (`L371`) maps `<noscript>` to a space, so **both** boundary and rendered views break `user1234` into `user12 34` (while real browsers render `<link>` invisible and `<noscript>` inline when JS is off or hidden when JS is on). In `guard`, `grams()` (`L664`) excludes all-digit 3-grams (`not w.isdigit()`) and segments shorter than 3 chars, so across the formatting join between `user12` and `34` neither `123` nor `234` is in `g3`. Full E2E collection pushes verbatim (`rc=0`, `E2E_P1_noscript_link_numuser`).
   - **Smallest fix:** Remove `<link>` from `BRK` (it is non-rendered metadata), treat `<noscript>` with both JS-on (hidden box) and JS-off (inline empty) views instead of `VIS` space, and do not drop digit 3-grams when the account/host token itself contains digits (and match full `<3`-char tokens on word boundaries).

---

#### GT-B1: θ `§4` Collection Scanner & `hz` Guard (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md`)

8. **P1-B1 · 3-span crossing decoy defeats both `lnk` and `lno` (with `odd=False`) — including inside `v1_uma_energies.json`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:378-396,423-438`
   - **Concrete failing input:**
     - In `run.log`: `` `[x](u` "[y](( [192.0.](https://example.invalid/v(1))2.8") )) ``
     - In `out/v1_uma_energies.json` (single-quoted JSON string value): ``{"msg": "`[x](u` '[y](( [192.0.](https://example.invalid/v(1))2.8') ))"}``
   - **Why it fails:** `links()` finds 3 overlapping spans: `sp[0]` (`[x](u ... )`), `sp[1]` (`[y](( ... ))`), and `sp[2]` (`[192.0.](...)`). At `L427`, `lnk()` checks **only** `sp[k + 1]` (`sp[1]`), which extends **past** `sp[0]`'s end (`sp[1][1] > sp[0][1]`), so `lnk()` does **not** skip `sp[0]`, advances `j = sp[0][1]`, and skips both `sp[1]` and `sp[2]`, erasing `192.0.2.8` inside `sp[0]`'s title. `lno()` (`L432-438`) likewise picks outer `sp[0]` first and erases `192.0.2.8`. Meanwhile `CLS` sees all three `](` covered (`odd=False`), and `hz` ignores lines without `<`. Full E2E `§4` `FET` pushes both `run.log` and `out/v1_uma_energies.json` verbatim (`rc=0`, `E2E_01`, `E2E_02`).
   - **Smallest fix:** In `links()` (`L422`), flag any overlapping pair of candidate spans (`sp[k][0] < prev_end`) as `odd = True` (unparsed link syntax → stop), rather than trying to pick one interpretation in `lnk`/`lno`.

9. **P1-B2 · Four CommonMark reference-link bypasses in `refs()` / `DEF` / `RFL`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:323-330`
   - **Concrete failing inputs:**
     1. Greedy outer bracket swallows shortcut ref (IPv4 & IPv6): `peer [x [192.0.]2.8]\n\n[192.0.]: https://example.invalid` and `peer [x [2001:db8]:0:0:0:0:0:7]\n\n[2001:db8]: https://example.invalid`
     2. Container-block refdef (`>` / `- ` / `1. `): `peer [192.0.]2.8\n\n> [192.0.]: https://example.invalid`
     3. 2-level nested brackets: `peer [a [b [c]] 192.0.][r]2.8\n\n[r]: https://example.invalid`
     4. Double-backtick code span containing `]`: ``` peer [`` `] `` 192.0.][r]2.8\n\n[r]: https://example.invalid ```
   - **Why it fails:** `RFL` (`L325`) matches greedily from the outermost `[` so `[x [192.0.]2.8]` fails the lookup in `d` and returns unchanged without descending into the inner `[192.0.]`; `DEF` (`L324`) ignores container prefixes (`>`, list markers); `BT` (`L323`) allows only 1 level of bracket nesting and single-backtick spans. Full E2E `§4` `FET` pushes verbatim (`rc=0`, `E2E_03`–`E2E_06`).
   - **Smallest fix:** Replace single-pass greedy `RFL` with an iterative innermost-bracket parser supporting arbitrary nesting and CommonMark multi-backtick spans, and allow container prefixes (`>` / list markers) in `DEF` (or add a fallback view that strips `[` and `]` around any defined label).

10. **P1-B3 · `CMT` / `HID` / `VIS` HTML5 hidden-box gaps (`</style/>`, nested `<template>`, `<noscript>`, and 6 UA-hidden elements)** [`reproduced`]
    - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:316,342-343,441`
    - **Concrete failing inputs:**
      - HTML5 end-tag syntax: `192.0.<style>x</style/>2.8`, `192.0.<style>x</style a>2.8`
      - Nested `<template>`: `192.0.<template><template></template>x</template>2.8`
      - `<noscript>` JS-on (`192.0.<noscript>x</noscript>2.8`) and JS-off (`<div>111</div><div>192.0.<link><noscript>2.8</noscript></div>`)
      - 6 UA-hidden elements: `<datalist>`, `<dialog>`, `<audio>`, `<noframes>`, `<noembed>`, `<rp>` (e.g. `192.0.<datalist>x</datalist>2.8`)
    - **Why it fails:** `CMT` (`L316`) and `HID` (`L342`) only match `</\1[ \t\n]*>` (missing HTML5 `</style/>` and `</style a>`), match non-greedily once so nested `<template>` leaves `x` behind, omit the 6 UA-hidden elements, and `VIS` (`L343`) treats `<noscript>` only as a block space. Full E2E `§4` `FET` pushes verbatim (`rc=0`, `E2E_07`, `E2E_08`, `E2E_15`, `E2E_16`).
    - **Smallest fix:** Allow HTML5 end-tag forms `</\1(?:[\s/][^>]*)?>`, iterate `CMT`/`HID` to fixed point for nested `<template>`, include `<noscript>`/`<datalist>`/`<dialog>`/`<audio>`/`<noframes>`/`<noembed>`/`<rp>` in hidden-box removal, and add a JS-off inline view without `<noscript>` in `VIS` and without `<link>` in `BRK`.

11. **P1-B4 · HTML5 bogus end tags bypass `TAG`, `CMT`, and `hz`'s `OPN` simultaneously** [`reproduced`]
    - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:315-316,487`
    - **Concrete failing input:** `peer 192.0.</>2.8` (also `</1>`, `</!>`, `</ >`).
    - **Why it fails:** `TAG` (`L315`), `CMT` (`L316`), and `OPN` (`L487`, `<(?:[A-Za-z!?]|/[A-Za-z])`) all require a letter immediately after `</`. HTML5 parses `</>` / `</1>` / `</ >` as bogus comments (invisible on render), leaving `192.0.2.8` joined on screen while all three regexes ignore it. Full E2E `§4` `FET` pushes verbatim (`rc=0`, `E2E_09`).
    - **Smallest fix:** Extend `OPN` to `r"<(?:[A-Za-z!?]|/)"` and strip HTML5 bogus end tags `</[^>]*>` in `TAG`/`CMT`.

12. **P1-B5 · Five independent bypasses of the `hz` guard itself on `<tag` constructs** [`reproduced`]
    - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:487-517,542-545,587`
    - **Concrete failing inputs:**
      1. `WCH` excludes Markdown emphasis punctuation: `peer 192.0.**<b title=a"b>**2.8</b>` (E2E `rc=0`, `E2E_10`)
      2. Multiline 1-octet / 1-colon / 1-char split: `111<br>192.<b\nclass=x>0.2.8</b>` (E2E `rc=0`, `E2E_11`)
      3. `r.find(">", m.end())` stops at `>` inside a quoted attr: `peer 192.<b title=">" x=a"b>0.2.8</b>` (E2E `rc=0`, `E2E_12`)
      4. HTML5 unquoted `<` in attribute value: `peer 192.<b title=a<c>0.2.8</b>` (E2E `rc=0`, `E2E_13`)
      5. Fullwidth `＜` (raw-only `"<" not in ln` check at `L509` before NFKC) and 2-char alias gap (`pcs` minimum length 3 at `L545`).
    - **Why it fails:** `hz()` scans raw `x` only (`L587`), skips lines without ASCII `<`, stops `WCH` at `*`/`~`/`` ` ``, uses naive `r.find(">")` ignoring quotes, and only checks single lines (so `192.<b` has 1 octet).
    - **Smallest fix:** Run `hz` on NFKC + emphasis-stripped lines too; make the tag-end scan quote-aware; treat unclosed `<tag` spanning `\n` or unquoted `<` inside a tag as `odd=True` (unparsed → stop); include 2-char exact aliases in `pcs`.

13. **P1-B6 · Multiline `ext` link views are never re-run through `STEPS`** [`reproduced`]
    - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:558-580`
    - **Concrete failing input:**
      ```text
      peer 192.0.[<!--](
      https://example.invalid/v(1))
      x
      -->2.8
      ```
    - **Why it fails:** `ext` (`L559-570`) unwraps multiline links **after** `views(x)` has already finished, then unions `vs |= ext` without re-applying `STEPS` (specifically `CMT`). Thus `peer 192.0.<!--\nx\n-->2.8` appears in `ext`, its per-line loop (`L574-580`) only sees single lines (where multiline `<!-- ... -->` cannot match `CMT`), and `hz` never sees `<!--` in raw `x` next to `192.0.2.8`. Full E2E `§4` `FET` pushes verbatim (`rc=0`, `E2E_14`).
    - **Smallest fix:** For each newly added `z` in `ext`, also run `views(z, STEPS)` (enforcing the 512-view cap as fail-closed error).

---

### P2 — Operational Blockers, False Stops, Scaling & Missing Validation (9 Items; all `reproduced`)

1. **P2-1 · Stage-2 `rd.py proof` unconditionally aborts when `raw == red`, blocking collection of legitimate early-crash failed Stage-2 jobs** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:919-920,991,1004`
   - **Concrete failing state:** A failed Stage-2 job where step `01_gb_relax` converged (redacted, `raw != red`) and step `02_open_relax` crashed before QE printed `$HOME` (so `02_open_relax.postcheck` binds `02_open_relax.out`, and `raw == red`). `tools/wad/gb_relax_parent_proofs.py` **accepts** this job (`rc=0`: `01_gb_relax.receipt: 가림 증명`, `02_open_relax.postcheck: 직접 일치`), but step ③ writes `02_open_relax.postcheck` into `$TMP/bound` (`L991`), step ⑤ emits a `BOUND` row (`L1004`), and `rd.py proof` aborts with `rc=3` (`raw = red`) — blocking collection of a real failed parent!
   - **Smallest fix:** Only write a `BOUND` row to `redaction_proof.txt` (and require `raw != red`) for bound files whose redacted SHA-256 differs from `raw` (`HO != RH`), skipping unchanged files just as `gb_relax_parent_proofs.py` expects.

2. **P2-2 · Stage-2 `guard` false-stops on real HPC / OpenMPI / UCX / PCIe / QE arithmetic & XML lines** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:578-593,634-639` (contradicts doc `L214`)
   - **Concrete failing inputs (14/43 synthetic clean lines stopped):**
     - `[gpu03:12345:0]: UCX WARN transport rc_mlx5 not available` (`]:` triggers `gtok2` hard formatting on `12345:0` / colons)
     - `[0000:3b:00.0]: NVIDIA A100-PCIE-40GB initialized`
     - `[2026-12-21 06:30:48]: job step started`
     - `scale = 0.25*0.50 + 1.0*2.0` (paired `*` strips to `0.250.50` = 3 octets `0.250.50`, contradicting doc `L214`'s claim that decimal multiplications do not stop!)
     - `<qe_version>7.4.1</qe_version>`, `<etot>0.25</etot>`, `<PP_INFO>Generated using ld1.x 7.4.1</PP_INFO>`
   - **Smallest fix:** Require `]:` in `gtok2` to start at a line-initial refdef (`^ {0,3}\[...\]:`) rather than any log prefix `[tag]: `; do not treat `*` directly between digits (`\d\*\d`) as Markdown emphasis; and evaluate whether `<xml_tag>7.4.1</xml_tag>` in QE/UPF output should be exempted or explicitly documented.

3. **P2-3 · Stage-2 `views`-only misses (9 forms masked solely by `guard`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:371,408,458,475`
   - **Concrete failing inputs:** Escaped closing bracket in link text (`[192.0.\]](https://example.invalid)2.8`), escaped trailing backslash (`[192.0.\\](https://example.invalid)2.8`), plain backslash (`192\.0.2.8`), container refdefs with `](` present, `<svg>`/`<img>` in `VIS`.
   - **Smallest fix:** Support escaped `\]`/`\\` in `lnk1()` and add a backslash-unescaped view so `views` itself catches these independently of `guard`.

4. **P2-4 · Stage-2 missing caller `shopt` / `set` resets (`nocasematch`, `nullglob`, `failglob`)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md:332-333,985`
   - **Concrete failing state:** With caller `shopt -s nocasematch`, `h64()` accepts uppercase 64-hex (`AAA...`) and `case`/regex accepts `N=GBRLX111` (pushing under a wrong-case folder name `GBRLX111_...`). With caller `shopt -s nullglob` or `failglob`, unquoted `for r in $(cd "$S" && find ...)` (`L985`) silently drops or errors on glob metacharacters (`[a].receipt`).
   - **Smallest fix:** Add `set +f && shopt -u nocasematch nullglob failglob nocaseglob && unset GLOBIGNORE` at `L333` and replace `for r in $(...)` (`L985`) with `while IFS= read -r r`.

5. **P2-5 · θ `§4` `hz` and `CLS` false-stop on clean Python / log lines** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:345,422,505,542-545`
   - **Concrete failing inputs:**
     - `hz` (`pcs` includes all 3-grams of `$HOME` such as `"ome"` from `/home/...`, plus host tokens): `if some<x:`, `outcome<tol`, `if gpu<n_gpus:` (when host contains `gpu`), `assert node<max_nodes`, `06:30:48<INFO`, `torch==2.8.0<next_major`.
     - `CLS`: `a[b[c[0]]](x)` and `` `](` ``.
   - **Smallest fix:** Exclude generic path prefix components (`/home`, `/usr`, `/data`) from `pcs` 3-grams, ignore `word<word` comparisons with no closing `>` or HTML tag structure when not touching digits/colons, and ignore `](` inside backtick code spans in `CLS`.

6. **P2-6 · Quadratic `O(N²)` runtime in θ `§4` `CMT` & `HID`** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:316,342`
   - **Concrete failing input:** Repeated unclosed `<style>` tokens (`"<style>" * N`): `N=1000` (7 KB) → `0.15 s`, `N=2000` → `0.37 s`, `N=4000` → `1.25 s`, `N=8000` (56 KB) → `4.76 s`.
   - **Smallest fix:** Only run the `<(style|script|template|title)...` alternation in `CMT`/`HID` if a matching closing tag (`</style`, `</script`, `</template`, `</title`) exists in the text (case-insensitive check).

7. **P2-7 · `seen()` in `§2`, `§4 ①`, and `precheck` omits `[ ! -L ]` and `[ -f ]` on `done.txt` and `out/progress.txt` (FIFO hangs indefinitely)** [`reproduced`]
   - **Location:** `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md:153,631`; `kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md:51`
   - **Concrete failing state:** In any `gbthv1_*` folder, a directory at `done.txt/` or `out/progress.txt/` or a dangling symlink at `out/progress.txt` passes `seen()` (`rc=0`, silently hiding unreadable/corrupt status); a FIFO at `out/progress.txt` causes `okrec()`'s `grep` to **hang indefinitely** (`HANG_TIMEOUT`).
   - **Smallest fix:** Check `{ { [ ! -e "$p" ] && [ ! -L "$p" ]; } || { [ -f "$p" ] && [ ! -L "$p" ] && [ -r "$p" ]; }; }` for both `$1/done.txt` and `$1/out/progress.txt` in all three `seen()` definitions.

8. **P2-8 · Unanchored `VOID_RUNS` regex in `theta_v1_kgy_pins.py` permits trailing shell assignment** [`reproduced`]
   - **Location:** `tools/wad/theta_v1_kgy_pins.py:233`
   - **Concrete failing input:** Runner line `VOID_RUNS='gbthv1_20261218_091154 a574dc3a...08e'; VOID_RUNS='evil'` — `theta_v1_kgy_pins.py --write` accepts the runner line and exits `0` instead of refusing (`rc=2`).
   - **Smallest fix:** Anchor end-of-line: `r"^VOID_RUNS='([^']*)'[ \t]*(?:#[^\n]*)?$"`.

9. **P2-9 · Non-dict / non-list top-level JSON crashes `theta_v1_kgy_pins.py` with uncaught traceback (`rc=1`, colliding with stale-pins exit code)** [`reproduced`]
   - **Location:** `tools/wad/theta_v1_kgy_pins.py:141,143,212,240,307`
   - **Concrete failing input:** Top-level `[]` in `CARD_REL`, `DECISIONS_REL`, or `GK_PINS_REL`, or `"decisions": 123` → uncaught `AttributeError`/`TypeError`, exiting `rc=1` (indistinguishable from "pins stale").
   - **Smallest fix:** Explicitly assert `isinstance(..., dict)` / `isinstance(..., list)` and raise `Refuse(...)` so malformed inputs deterministically return `rc=2`.

---

### P3 — Minor / Defense-in-Depth & Hygiene (7 Items)

1. **P3-1 · `rd.py proof` lacks duplicate, step-stem, and leading-`-` checks (`gb_relax_parent_proofs.py` rejects `rc=2`)** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:916-923`. Smallest fix: reject duplicate receipt names, require `w[0]` and `w[1]` to share the same step stem, and forbid leading `-` in `L916`.
2. **P3-2 · Stage-2 `NAMEOK` permits dotfiles (`.hidden`, `.env`, `.git`, `..double`)** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:665`. Smallest fix: change first char class to `[A-Za-z0-9_]` (disallow leading `.`).
3. **P3-3 · Stage-2 `TAG` anti-backtracking confirmed linear** [`reproduced`] — `dem_req03_stage2_fetch_block_v2_2026_12_15.md:367` (`<= 0.076 s` at `N=5000`); documented quadratic behavior on thousands of unclosed `<!--`/`<?`/`<style>` stays bounded.
4. **P3-4 · `§4 ①` omits dir-level `[ ! -L ]` on non-void `$JD` / `$JD/out` (and `$USER` fails under `set -u`)** [`reproduced`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:638,645,663`. Smallest fix: assert `[ ! -L "$JD" ] && [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ]` before copying, and write `"${USER:-} $AC"` at `L663`.
5. **P3-5 · Precheck S20 residuals** [`reproduced`] — `dem_req03_theta_v1_kgy_precheck_2026_12_18.md:45,54-55`: `reg()` omits `[ -f ]` & `[ -r ]` (`PAUSED.txt/` dir or `chmod 000` passes), `state.txt` omits `[ ! -L ]`, and `set +H` at `L45` mutates caller `$-`. (Low priority since precheck will not be re-run for this V1.)
6. **P3-6 · `HEX_TOK` boundary excludes `_` (asymmetric with `RUN_TOK`)** [`reproduced`] — `tools/wad/theta_v1_kgy_pins.py:132`: `<64hex>_suffix` matches as a valid 64-hex token. Smallest fix: use `(?<![0-9A-Za-z_])` / `(?![0-9A-Za-z_])`.
7. **P3-7 · Stale prose hash/status references** [`read only`] — `dem_req03_theta_v1_kgy_blocks_2026_12_16.md:102` still cites `12ee9f4b05d14298` instead of frozen runner `e26c1da775374e9c`; `dem_req03_theta_v1_kgy_precheck_2026_12_18.md:18,28,39` still reference pre-GT `§2` hashes `64cada50fa499a28` / `c382d2de11c1db4e`.

---

## Short Answers to P1–P3 and §3

### P1 — GS Finding Closure (`S1`–`S20`)

- **Closed:** `S2` (Stage-2 emphasis order), `S5` (θ >2,000-char title returns `-2` → stop), `S6` (θ per-line prefilter runs across all views), `S8` (Stage-2 `SPC` for FF/VT/NEL), `S9` (Stage-2 caller `IFS` + `h64` + `rd.py proof`, modulo operational `P2-1` and `shopt` `P2-4`), `S11`–`S13` (precheck `pgrep`/`tmux`/`nvidia-smi`/`--mutate` baseline exit 2, modulo `P3-5`), `S14` (pins generator token boundaries / case-insensitivity / 1-row / `_nodup` / non-string, modulo `P2-8`/`P2-9`/`P3-6`), `S16` (Stage-2 `NAMEOK` + `sha256sum --`, modulo dotfile `P3-2`), `S17` (`+ w` retained). (`S18`/`S19` are intentionally deferred while the runner stays frozen.)
- **Partly closed (concrete inputs still fail):**
  - **`S1` (boundary list / rendered view):** Both sides still miss `<noscript>`/`<link>` splits (`<div>111</div><div>user12<link><noscript>34</noscript></div>`, `192.0.<noscript>x</noscript>2.8`) and 6 UA-hidden elements (`<datalist>`, `<dialog>`, `<audio>`, `<noframes>`, `<noembed>`, `<rp>`), and θ `CMT`/`HID` misses HTML5 end tags (`</style/>`) and nested `<template>` (`P1-A7`, `P1-B3`).
  - **`S3` (Stage-2 link unwrapping):** Multiline shortcut refdefs (`[192.0.\n]: ...`), container-block refdefs (`> [192.]: ...`, `- [192.]: ...`), and escaped `\]`/`\\` in link text still slip through (`P1-A3`, `P2-3`).
  - **`S4` (θ decoy link):** 3-span crossing decoy `` `[x](u` "[y](( [192.0.](https://example.invalid/v(1))2.8") )) `` defeats both `lnk` and `lno` (`P1-B1`), and multiline `ext` views skip `STEPS` (`P1-B6`).
  - **`S7` (θ bracketed link text / refs / short comments):** Greedy outer `RFL` (`[x [192.0.]2.8]`), container-block `DEF`, 2-level nested brackets, double-backtick `BT` (`P1-B2`), and HTML5 bogus end tags `</>`/`</1>` (`P1-B4`) still pass.
  - **`S10` (unreadable ≠ absent):** Directory permissions and glob resets work well, but `seen()` omits `[ ! -L ]`/`[ -f ]` on `done.txt` and `out/progress.txt` (directory/dangling-symlink pass, FIFO hangs — `P2-7`), and `§4 ①` omits dir-level `! -L` on non-void `$JD`/`$JD/out` (`P3-4`).
  - **`S15` (Stage-2 raw HTML):** Single-line HTML5 tags with quoted `>` + empty attr (`<b title="a>b" x=>`), non-ASCII tags (`<b-é ...>`), multiline CommonMark §6.6 tags (`192.<b\nclass="x">0.2.8`), and HTML5 bogus comments (`</1<1>`, `<!1<1>`) still bypass (`P1-A2`, `P1-A5`).
  - **Entity / NFKC & `S20` (`Cf`):** Stage-2 `ent` runs after `CTL` (leaving `&#x200b;`/`&shy;`/`&#x034f;` unstripped — `P1-A1`) and `CTL` still omits 32 `Cf` characters (`\ufff9`, `\u0600`, … — `P1-A6`).

### P2 — New Silent Wrong Paths

Detailed in `P1-A1`–`P1-A7`, `P1-B1`–`P1-B6`, and `P2-1`–`P2-9` above across every requested component: both guards, rendered views (`<noscript>`/`<link>` + 6 UA-hidden elements), Stage-2 link reading & θ `lnk`/`lno`/`refs`/`CLS` (+ `O(N²)` `CMT`/`HID`), `rd.py proof` (`raw == red` blocker + duplicate/stem mismatch), `NAMEOK` (dotfiles), θ `①` `seen()` (FIFO hang / dir pass), precheck (`reg()` / `state.txt`), and pins generator (unanchored `VOID_RUNS`, top-level JSON crash `rc=1`).

### P3 — Pins & 12-21 V1 Collectibility / Judgeability

**Confirmed PASS.** At `bd8e7d0cf`, all 6 code pins, `CODE_SHA` (`54c3da62…`), `RUN_SHA` (`e26c1da7…`), `DRV_SHA`, the 19 input pins, `PIN_PATHS`, and `VOID` are consistent across `§2`/`§4`/`§5` and byte-identical in all 4 pin regions to `4a09b2d70` (`theta_v1_kgy_pins.py --selftest` 69/69, `--check` `rc=0`, `--write` 0 diff; `4a09b2d70` is an ancestor of `bd8e7d0cf`). Our E2E harness verified that a run created with `§2 c382d2de11c1db4e` + frozen runner `e26c1da7…` is collected by `§4 f126e98aca496fec` (`rc=0`) and judged through to a verdict by `§5 9a5819908f2797a4` + real `gb_theta_uma.py v1-judge` (`rc=0`, synthetic seal; no real V1 values read).

### §3 Two-Guard Question

1. **Formatting kinds missed by each guard that a renderer joins into an address/name:**
   - **Stage-2 `guard`:** (a) entity-decoded invisible/format characters (`&#x200b;`, `&ZeroWidthSpace;`, `&shy;`, `&#x034f;`, …); (b) 32 Unicode `Cf` format chars outside `Default_Ignorable` (`\ufff9`, `\u0600`, …); (c) multiline CommonMark §6.6 raw HTML tags (`192.<b\nclass="x">0.2.8`); (d) multiline-label and container-block CommonMark §4.7 shortcut refdefs (`[192.0.\n]: ...`, `> [192.]: ...`); (e) unmatched backtick/tilde framing + backslash escape (```` 111``192\.0.2.8```999 ````, `111~~~192\.0.2.8~~~~999`) under the `r > 2` soft threshold; (f) HTML5 tags with quoted `>` + empty attr (`<b title="a>b" x=>`) and bogus comments (`</1<1>`, `<!1<1>`); (g) `<link><noscript>` split with numeric-tail / `<3`-char usernames (`user1234`, `li`).
   - **θ `§4` `hz` guard:** Because `hz` omits links and emphasis on the assumption that `RX` views/unparsed-link checks handle them, **all** of `P1-B1` (3-span crossing decoy), `P1-B2` (4 reference-link forms), `P1-B3` (HTML5 `</style/>`, nested `<template>`, `<noscript>`, 6 UA-hidden elements), and `P1-B6` (multiline `ext` skipping `STEPS`) pass silently; additionally `hz` itself misses HTML5 bogus end tags (`</>`/`</1>`, `P1-B4`), Markdown punctuation breaking `WCH` (`**<b title=a"b>**`), multiline 1-octet splits (`192.<b\n...`), quoted `>` inside attrs (`title=">"`), unquoted `<` inside attrs (`title=a<c>`), and fullwidth `＜` (`P1-B5`).
2. **Real-log / clean-code lines falsely stopped by each guard:**
   - **Stage-2 `guard`:** OpenMPI/UCX rank prefixes (`[gpu03:12345:0]: UCX WARN ...`), PCIe bus IDs (`[0000:3b:00.0]: ...`), bracketed timestamps (`[2026-12-21 06:30:48]: ...`), decimal multiplications (`0.25*0.50 + 1.0*2.0`, contradicting doc `L214`), and XML version/energy tags (`<qe_version>7.4.1</qe_version>`, `<etot>0.25</etot>`).
   - **θ `§4` `hz` / `CLS`:** Clean code/log comparisons containing `<` next to `/home/` or host 3-grams (`if some<x:`, `outcome<tol`, `if gpu<n_gpus:`, `assert node<max_nodes`, `06:30:48<INFO`, `torch==2.8.0<next_major`) and `a[b[c[0]]](x)` / `` `](` ``.
3. **Runner freeze plan (§3):** Confirmed appropriate — keeping `run_gb_theta_uma_kgy.sh` frozen at `e26c1da775374e9c` until the 12-21 V1 run is collected preserves the `RUN_SHA` pin, and applying GS `S18`/`S19` fixes immediately afterward closes the runner-side gap for future runs.

## 부록 — 사용자가 붙여 넣은 agy 창 요약의 머리 (2026-12-21)

M6 판정 (`bd8e7d0cf` · 독립 블라인드 리뷰 `agy`)

* (i) 2단계 회수 블록 v2 (`7564d9a086718064`, 자동 push 포함): `NO-GO`
   * 7개의 독립 P1 우회 계열(`P1-A1`–`P1-A7`)이 `views`와 `guard`를 모두 통과해 RFC 시험 주소·계정이 원문 그대로 모의 `origin.git`에 자동 push 됩니다(11/11 전체 E2E `rc=0` 재현).
   * 추가로 `rd.py proof`가 `$HOME` 출력 전 초기 실패한 정상 2단계 잡의 회수를 차단하고(`P2-1`), OpenMPI/UCX/PCIe/소수 곱셈 등 정상 HPC 로그에서 `guard`가 오탐 중단되며(`P2-2`), 호출 셸 `shopt -s nocasematch`/`nullglob` 방어가 빠져 있습니다(`P2-4`).
* (iv-a) θ `§4` 회수 블록 (`f126e98aca496fec`, 자동 push 포함): `NO-GO`
   * S10 이력·권한·glob·VOID 검사와 P3 12-21 V1 회수 가능성은 모두 확인됐지만(GT-B2 범위 P0/P1 0건), `§4 ③` `RX`와 `hz` 가드를 동시에 통과하는 6개의 독립 P1 우회 계열(`P1-B1`–`P1-B6`)이 원문 그대로 자동 push 됩니다(16/16 전체 E2E `rc=0` 재현, `out/v1_uma_energies.json` 내부 포함; 평문 IP 대조군 `E2E_17`은 `rc=1` 차단).
   * `§4 ③` 수정은 동결된 실행기(`e26c1da775374e9c`)나 `§2`/`§4`/`§5` 핀 구간을 건드리지 않습니다. (12-21 V1 회수를 즉시 진행해야 한다면 자동 push 없이 수동 로컬 점검 후 반영하는 우회는 가능하지만, 현 `f126e98aca496fec`의 자동 push는 `NO-GO`입니다.)
* (iv-b) θ `§5` (`9a5819908f2797a4`): `GO` — GS 이후 무변경(`4a09b2d70..bd8e7d0cf` diff 비어 있음). `4a09b2d70` 스냅숏 추출 및 실제 `tools/wad/gb_theta_uma.py v1-judge` E2E 통과(`rc=0`, 합성 봉인).
* (iv-c) 12-21 V1 런 자체 (`gbthv1_20261221_063048`, `§2 c382d2de11c1db4e` + 동결 실행기 `e26c1da775374e9c`): `GO` — 그대로 보존하고 재실행하지 마세요. V1 회수 완료까지 실행기 동결을 유지한 뒤 계획대로 GS S18/S19를 고치시면 됩니다.
* (ii) 자동 판독 및 (iii) `010r1` (`48255005215b2b79`) · `110` (`6a5695e56e9ca49c`) 제출 블록: GS 이후 무변경(14/14 파일 핀 · 9/9 블록 핀 일치, 9개 무변경 파일 diff 비어 있음). 변경할 새 근거는 없습니다.

인계 산출물 (검증 완료 · RFC 시험 주소만 사용 · 분리일 값·저장소 수정·생산 계산 0건)

* 전문 Markdown 회신: agy_GT_reply_dem03_gs_fix_bundle_2026_12_21.md (`35,114 B`, `sha256=985134b03e22a8eb5f37d7072b8d66952b64ec4e8b18c5ace4f9522aa9aad4d5`)
* 증거 번들 ZIP (`43`개 항목 · `testzip=None` · `sha256sum -c --strict` 통과): agy_GT_evidence_2026_12_21.zip (`129,805 B`, `sha256=a54072eae7220e2a1d5750327fe9773f2ad8a90361a72d2952a75da83bae8f9d`)

독립 검증 요약 (`bd8e7d0cf` 격리 읽기 전용 체크아웃): 14/14 파일 SHA-256 · 9/9 블록 지문 일치 · `test_stage2_fetch_block_v2.sh` 504/504 (GS-A 반례 36/36 닫힘, 실물 `402147` 통과 · 최대 8뷰) · `test_theta_v1_kgy_block.sh` 422/422 (`unshare -Upf --map-current-user --mount-proc`, GS-B `§4` 반례 30/30 닫힘) · `theta_v1_kgy_pins.py --selftest` 69/69 (`--check` `rc=0`, `--write` 0 diff) · `test_theta_v1_kgy_precheck.sh` 74/74 (`--mutate` 55/55 빨강, 기준선 파손 시 `rc=2`).

(이 아래 사용자가 붙여 넣은 한국어 P0–P3 목록 · 질문 답은 위 영어 원문의 같은 번호 항목을 옮긴 것이라 여기 다시 싣지 않았다 — 번호 · 반례 · 최소 수정은 원문과 같다: P1-A1–A7 · P1-B1–B6 · P2-1–P2-9 · P3-1–P3-7.)
