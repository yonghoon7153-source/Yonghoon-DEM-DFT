---
title: "GU 프롬프트 — DEM 요청문 03 GT 고친 묶음 좁은 재확인: 회수는 push 안 함 · push 블록 따로 · 서식 목록 (두 회수기 같은 규칙) · 영수증 일대일 · 카드 V1 등록 쌍"
date: 2026-12-21
updated: 2026-12-21
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, agy, prompt, letter]
letter: GU
track: wad
channel: codex
kind: prompt
status: 초안 (12-21 · GU-C 반입 전 — θ §4 지문 · 합친 커밋 · 변이 수 · 맞대기 수는 반입 뒤 채운다 · 아직 안 보냄)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 (2 단계 이완 · θ UMA V1) · 1저자 = 사용자. ⛔ 본문 · 회신 요약에 `W` · `ΔW` · `σ̄` 수치 금지 (위치만) · V1 값은 안 봄.
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다 (회신 형식 · 증거 ZIP 도 같게). 서로의 GU 회신은 붙이지 않는다.
> 회신은 `codex_GU_reply_dem03_gt_fix_bundle_2026_12_xx.md` · `agy_GU_reply_dem03_gt_fix_bundle_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 · 두 회신을 함께 반입한 뒤 대조표 `claude_GU_reconcile_…`.
> 앞 리뷰: GT (Codex · agy ⚑보조) → 처분표 `kb/reviews/claude_GT_reconcile_dem03_gs_fix_bundle_2026_12_21.md` (U1–U16 · V1–V12) · 허브 §28-5.
> 사용자 결정 (12-21) *'셋 다 권고대로'*: ① 회수 길 (가) — 회수 블록은 push 안 함 · 서식 목록을 사람이 본 뒤 push 블록이 같은 내용만 ② §4 · §5 는 카드 V1 등록 쌍을 직접 읽음 ③ 회수 전에 범위를 좁힌 GU. 반입 뒤 사용자 *'θ 맞추고 GU'* — 두 회수기의 서식 규칙을 같게 (GU-C).
> 리뷰 중 잡 제출 · 운영 계산 금지. 주소 · 계정 · 사람 이름은 뺐다.

---

**[LPSCl grain boundaries · DEM request 03 · GU] Narrow re-check of the GT fix bundle before collecting 111 / 110 / 010r1 and the θ V1 run: the collection blocks no longer push (a separate push block uploads exactly the committed content), a format-line list for human review (same line rules in both collectors), a one-to-one receipt list, and the card's registered V1 record pair.**

We are sending this same text to two independent reviewers. Please do not look for or rely on another reviewer's answer to this letter.

## 0. Context, scope and repository pin

- **Science, in one line.** Separation work of Σ1 twin grain boundaries in Li₆PS₅Cl (DFT, QE 7.4.1 GPU) as a DEM input, plus a cheap UMA (`uma-s-1p1`, omat task) curve check ("θ", first gate V1 = 15 UMA single points against stage-1 DFT points). **No separation-work value appears in this letter, and none should appear in your reply.**
- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · **branch `claude/evac-2026-12-16`** · **code under review = `<merged commit>`** (GU-A merged in `5938a6584`, GU-B in `67fadd9e5`, GU-C in `<GU-C merge>`). Later commits only add records, this letter, litdb notes from another session, or files of unrelated projects.
- **The previous review (GT)** read `bd8e7d0cf`. Both GT replies and their evidence are in the repository (`kb/reviews/codex_GT_reply_dem03_gs_fix_bundle_2026_12_21.md`, `kb/reviews/agy_GT_reply_dem03_gs_fix_bundle_2026_12_21.md`, `…_evidence_2026_12_21/`); our item-by-item table is `kb/reviews/claude_GT_reconcile_dem03_gs_fix_bundle_2026_12_21.md` (rows U1–U16 and V1–V12; we use those numbers below).
- **What the user decided after GT.** Formatting parsing had not converged over seven rounds, so the collection route changed: (a) **the collection blocks do not push.** They copy, redact, scan, check the card, make a local commit, record it under a local ref, and print the content digest and a **format-line list** — `file:line` of every line that contains formatting, plus a view command. The user looks at those lines on the machine (their content never comes to the cloud session). (b) **A separate push block** pushes exactly that content. (c) §4 and §5 read the card's **registered V1 record pair** directly. As a consequence, **formatting bypass forms (GT U2, U3, U5–U16, V3, V5) are no longer chased one by one in the scanners**: address and name findings still stop, but any line with formatting is listed for the human, and the guards and unparsed formatting are now listed (information) instead of stopping.
- **The fixes:**
  - **GU-A** (stage-2 collection v2 + new push block + harnesses): agent `231dfe794`, merged unchanged in `5938a6584`.
  - **GU-B** (θ §2 · §4 · new §4-1 push block · §5 · pins generator · harnesses): agent `3771df139`, merged unchanged in `67fadd9e5`.
  - **GU-C** (θ §4 format-line list): after merging we found that the θ list used single-line rules only (on the GT counterexample files: both lists 2,233 lines, stage-2 only 3,162 — multi-line spans 1,998, bracket lines in files with a reference definition 1,089, other 75 — θ only 14; no file was missed entirely, 0 of 61). GU-C makes θ list every line the stage-2 rules list (`<GU-C commit>`, merged in `<GU-C merge>`; parity on the same files after the fix: `<counts>`).
- **The runner is frozen** at `e26c1da775374e9c…`. `CODE_SHA` `54c3da6244a69d5dcbbbbe1eef0712166169fde8412a3918f89ff51bd18f0418` · `RUN_SHA` `e26c1da7…` · `DRV_SHA`, the 19 input pins, `PIN_PATHS` and `VOID` unchanged; `theta_v1_kgy_pins.py --write` changes nothing and `--check` is rc 0.
- **The V1 run** (`gbthv1_20261221_063048`, made with §2 `c382d2de11c1db4e`, RC 0, 15/15 single points, sealed) stays on the workstation; its full seal sha256 (`c59dcf82…4a82b62`) was written into the card before any collection. Nothing about its values has been read.
- **Block fingerprints** (sha256 of the `bash` fence body under the heading, first 16): stage 2 (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md`) **collection v2 `b940f561ac8b974b`** (GT `7564d9a086718064`) · **new push block `b0903319a929267e`** · 111 submit `cfc1197b98d7784b` · 110 submit `6a5695e56e9ca49c` · 010r1 submit `48255005215b2b79` · 111 on-site preservation `845c7f4960b92b87` (these four unchanged) · θ (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md`): **§2 `801c2c20fc9261da`** (GT `781839b5a3a2d80c`; the V1 run used `c382d2de11c1db4e`) · **§4 `<GU-C §4>`** (GT `f126e98aca496fec`) · **new §4-1 push block `c0e6cc973a3afdec`** · **§5 `86ec08ab97ef187c`** (GT `9a5819908f2797a4`) · precheck `899dd027ce9b9245` (unchanged).
- **Harness hashes now (first 16 hex):** `<filled at send>`.
- **State.** Nothing has been collected. On the cluster, job 111 finished and is preserved on site; 010r1 runs; 110 waits for it. On the workstation, an unrelated project uses the GPU; collection is read-only there.

## 1. Map — the GT findings and the route change to the fixes

| GT / decision | Side | Fix (where to look at the merged tree) | Tests |
|---|---|---|---|
| route (a) — no push in collection | stage 2 | The collection block ends with a local commit; ⑥ creates `refs/gbrlx/collect/<name>_<number>` only if absent (④ stops if it exists); ⑦ prints the commit SHA, folder, file count, size, the **content digest** = sha256 of `git ls-tree -r --full-tree <commit> -- <folder>`, the third line for the push block `N=…; J=…; D=…`, the format-line list and a view command `gbv`, and removes its temporary worktree. **Push block** (26 lines): re-checks the ref, the digest, mode 100644, the commit shape (one parent · reconstructed message · cluster author · parent without the folder · no change outside the folder), fetches origin into a session ref and compares it with `ls-remote`; if the origin tip is the parent it pushes that commit, otherwise it re-creates one commit with the same folder on the new tip and repeats the checks; the only real `git push` is on the last line (`--no-follow-tags`, that SHA only), with the ref deletion chained by `&&`. | new columns (GU-A: 50 columns, 86 tests); e2e collect → push → `read --relax` 79/79 |
| route (a) — no push in collection | θ | §4 copies, redacts, scans, checks the card and makes a local commit; `refs/gbthv1/collect/<ID>` only if absent; digest `DG` (same `ls-tree` rule); format-line list; last line `ID=… DG=…`; no push. **§4-1 push block** (33 lines): checks the ref commit shape (one parent · only the collection folder · 100644 · author · message · `DG`), fetches origin, requires the folder to be absent there and the origin tip to contain the parent; if origin moved, re-creates the same tree on the new tip and repeats the checks; the only real `git push` is on the last line, with the ref deletion chained by `&&`. | f-cases for §4 / §4-1; **f93c**: V1-style collection on the commit that made V1 (§2 `c382d2de11c1db4e`) through new §4 → §4-1 → new §5 with a stand-in seal equal to the card pair; **f93d**: same name, different seal → §4 ② stops (no commit, ref or push) |
| format-line list | both | Lines listed: any character outside printable ASCII except TAB (so Korean log lines are listed), `<` followed by a letter `/` `!` `?`, character references, backticks, a backslash before punctuation, `](`, `][`, `![`, reference-definition lines (UCX `[gpu03:12345:0]:` and PCIe forms excluded), paired emphasis (paragraph-level open / close), multi-line spans (link destination or title continuing on following lines, HTML elements spanning lines, emphasis pairs across lines), and every line with `[` or `]` in a file that contains a reference definition. Printed: `file:line` only, at most 200, then `+N`; counts per file. θ also lists `json` (strings inside JSON files) and `전체` (whole file, when only rendered views look odd). Guards, unparsed formatting and the view cap are listed as information. Not read: sealed inputs byte-identical to their `SHA256SUMS` entry (stage 2) and the block's own collection record. **GU-C: θ's line rules are a superset of stage 2's** — a parity test extracts both rule sets from the two documents and runs them on the GT counterexample files and synthetic multi-line cases. | stage 2: real QE outputs, receipts, seals and `sacct` → 0 lines; θ: QE `.in` / `.err`, UMA `.extxyz`, `.cif` → 0 lines; parity test `<GU-C ids>` |
| U1 one-to-one receipt list (Codex P1-1) | stage 2 | ③ reads names with `find -printf '%f\0'` (exit code checked) → `sort -z` → `read -d ''`; `rd.py one` requires bound list = find list = snapshot = redacted copies, with no name twice. | GU-A new columns |
| U4 registered V1 record pair (Codex P1-4) | θ §4 · §5 | §4 ②: in the fetched card exactly one `V1_기록_봉인*` key, whose `런` and `봉인_sha256` must be this run and this seal; a key repeated in the card is refused. §5: reads the same two fields from the HEAD card with the same rule. | f93c · f93d and the GU-B §4 / §5 cases |
| V1 proof rows (agy P2-1) | stage 2 | proof rows only for outputs the redaction changed; no proof file when nothing changed; `rd.py proof` re-derives by the same rule (the reader accepts unchanged files as direct matches — v01 / v02). | GU-A columns |
| V4 shell options (agy P2-4) | stage 2 | both blocks start with `set +f`, `shopt -u nocasematch nullglob failglob nocaseglob`, `unset GLOBIGNORE` (stop if read-only). | GU-A columns |
| V6 history files (Codex P2-2 · agy P2-7) | θ §2 · §4 | `reg` (regular file, not a link, readable) and `gq` (grep exit ≥ 2 stops) on `done.txt` / `progress.txt`; FIFOs are not opened. | GU-B cases |
| V7 generator (agy P2-8, P2-9, P3-6) | pins generator | `VOID_RUNS` read to the end of the line, exactly one assignment; wrong top-level JSON types → refuse (rc 2); `HEX_TOK` boundary includes `_`. | selftest 81 (N42–N44b, N42c, N42d) |
| V8 proof duplicates, file names (agy P3-1, P3-2) | stage 2 | duplicate receipts, stem mismatch and a leading `-` are refused in the proof re-check; `NAMEOK` first character `[A-Za-z0-9_]` (dot files stop). | GU-A columns |
| V9 links and `$USER` (agy P3-4) | θ §4 | a link among `$JD`, `out`, `in` stops; the account alias is read with `${USER:-}`. | GU-B cases |
| V11 hash exit codes (Codex P3-2) | θ (four blocks) | every hash through `h64`. | GU-B cases |
| V2 · V12 wording (agy) | documents | stale hashes and the decimal-product sentence corrected (`0.25*0.50 + 1.0*2.0` is now a listed line with a guard information line). | — |
| not changed | — | V10 (precheck, will not run again); runner S18 / S19 (after the V1 collection). | — |

## 2. What we ran (cloud container, root, 2026-12-21, at `<merged commit>` unless noted)

- Stage 2: collection v2 **602/602** on python 3.11 and 3.12 · preservation 16/16 · e2e (collect → push block → `read --relax`) 79/79 · submit blocks 168/168 (both pythons) · **mutants 448/448 red** (python 3.11, full set, run by GU-A on files byte-identical to the merged tree; first pass 439/448, the 9 green fixed by stronger tests).
- θ (inside a PID namespace under `setpriv --bounding-set -dac_override,-dac_read_search,-fowner`): block test `<n/n>` · precheck 74/74 · runner selftest 201/201 (unchanged file) · pins selftest 81/81 · `--write` no change · `--check` rc 0 · **block mutants, full set `<k/k>`** · **generator mutants, full set `<k/56>`**.
- The GT counterexamples (both replies' evidence): every form either stops (address or name) or is listed; the agy false-stop lines (`if some<x:`, `06:30:48<INFO`, `outcome<tol`, `if gpu<n_gpus:`, `assert node<max_nodes`, `torch==2.8.0<next_major`, UCX, PCIe, timestamps, `0.25*0.50 + 1.0*2.0`, `<qe_version>7.4.1</qe_version>`) no longer stop and are listed only where they contain formatting.
- Real files, read only, fake aliases, no values read: stage 2 — 2,101 files → 1,004 files / 25,921 listed lines (almost all non-ASCII lines of Li₂S stage-0 structure files and θ check outputs; job 402147: 8 files, 26 lines, QE `.out` 0); θ — 2,047 run-log files / 858,482 lines → 21,382 entries in 92 files (non-ASCII and compressed files 21,127; QE BFGS `CASE: energy _new < energy _old` 225; QE `<psi|beta>` 11; QE `.in` / `.err`, UMA `.extxyz`, `.cif` 0). `<GU-C real-file counts>`.
- Not run: any cluster or workstation command for this bundle, a real collection, a real push, a real `v1-judge`.

## 3. Limits we accept unless you object

- **The list is long on real runs** because every non-ASCII line is listed (the current runner logs in Korean); QE outputs are not listed. The user reads the listed lines with the printed view command on the machine.
- **The list is information, not a gate.** The stops are: address or name found (raw or any scan copy), file-name form, receipt or proof mismatch, card pair mismatch, ref / digest / commit-shape mismatch.
- **Files with unparsed formatting get no format-stripped scan copy** in stage 2; they are listed and the human check covers them.
- **Overlapping defences without their own mutant:** in the push blocks the `N` / `J` / 100644 / folder / line-count checks overlap; in V4 only `nocasematch` has a mutant.
- **The runner is not changed** (`dup_ok` keeps its old behaviour); after the V1 collection we will fix it (GS S18, S19) unless you say it is not needed. The precheck will not be run again.

## 4. Questions

- **P1 · push split.** Can a push block upload content different from what its collection block committed and listed (digest), a commit with paths outside the folder, a wrong commit after origin moved, or leave a state in which a retry uploads something else? Can a collection block push anything?
- **P2 · format-line list.** Name an input where a line that a CommonMark / HTML renderer would join into an address or a name is **neither stopped nor listed** in either collector, or where the view command shows something other than the listed line. Is anything excluded from the list that should not be (sealed inputs, the collection record)? Do the two collectors now list the same lines for the same input (apart from θ's `json` / `전체` entries)?
- **P3 · U1 and U4.** Can a partial receipt list or a different seal under the same run name still pass?
- **P4.** New silent wrong paths from GU (shell-option resets, `reg` / `gq`, `h64`, generator refusals).
- **M6.** Verdicts — GO / conditional GO (name the conditions) / NO-GO each:
  (i) collecting 111, 110 and 010r1 with collection v2 `b940f561ac8b974b` and the push block `b0903319a929267e`;
  (iv-a) collecting the V1 run with §4 `<GU-C §4>` and the §4-1 push block `c0e6cc973a3afdec`;
  (iv-b) §5 `86ec08ab97ef187c` (now reads the registered pair);
  (iv-c) the V1 run itself (unchanged), (ii) automatic reading and (iii) the 010r1 / 110 submit blocks (unchanged) — say so only if you see a reason against them.

## 5. Reply format and constraints

- First lines: the M6 verdicts — (i), (iv-a), (iv-b), then anything on (iv-c), (ii), (iii).
- Then findings P0–P3, each with file:line, the concrete input or state that goes wrong, and the smallest fix. Mark reproduced versus read only.
- Then short answers to P1–P4.
- Evidence as a ZIP (your reply as Markdown + scripts / outputs + `SHA256SUMS`; test addresses only — 192.0.2.x, 2001:db8::/32, example.invalid).
- Do not submit any job, do not run production UMA / DFT calculations, do not modify the repository, do not write any separation-work value.

## 6. Not in scope

A formatting form that the scanners do not stop **but the format-line list shows** (that is the agreed route — report a form only if it is neither stopped nor listed); the stage-2 relax runner and inputs; the read tool; the θ runner (frozen until the V1 run is collected); θ sweep, V2, V3, V3b; other projects; any separation-work value or physics interpretation.
