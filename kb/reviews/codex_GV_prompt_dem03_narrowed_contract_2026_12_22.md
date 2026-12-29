---
title: "GV 프롬프트 — DEM 요청문 03 회수 · push 블록 좁힌 계약 재확인: 글자 그대로 검사 · 정한 글자 · 정한 이름 · push 전에 사람이 로그를 다 봄 · 원격 재확인"
date: 2026-12-22
updated: 2026-12-22
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, agy, prompt, letter]
letter: GV
track: wad
channel: codex
kind: prompt
status: 보냄 12-22 · Codex 회신 수령 12-22 (전송 NO-GO · kb/reviews/codex_GV_reply_dem03_narrowed_contract_2026_12_22.md) · agy 회신 수령 12-23 (⚑보조 · kb/reviews/agy_GV_reply_dem03_narrowed_contract_2026_12_22.md) · 대조표 kb/reviews/claude_GV_reconcile_dem03_narrowed_contract_2026_12_23.md — 본문 sha256 1e2b59459d153c16cef4314e4d2eec5495d476fd7b90b714493d126d2d2cdf01 · 리뷰 대상 1957613ef
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 (2 단계 이완 · θ UMA V1) · 1저자 = 사용자. ⛔ 본문 · 회신 요약에 `W` · `ΔW` · `σ̄` 수치 금지 (위치만) · V1 값은 안 봄.
> **반박 두 곳** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 회신은 붙이지 않는다.
> 회신은 `codex_GV_reply_dem03_narrowed_contract_2026_12_xx.md` · `agy_GV_reply_dem03_narrowed_contract_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) · agy 판정은 ⚑보조 · 두 회신을 함께 반입한 뒤 대조표 `claude_GV_reconcile_…`.
> 앞 리뷰: GU → 처분표 `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md` (F1–F22 · 사용자 답 7 절).
> 사용자 결정 (12-22) *'모두 권고대로 진행'*: ① 서식 목록을 빼고 계약을 좁힌다 (글자 그대로 + 정한 글자 · 이름 · 사람이 로그를 다 봄) ② 로컬 회수는 옛 블록으로 먼저 · push 는 새 블록으로 ③ F5 · F8 · F11 · F12 를 다 고친다.
> 리뷰 중 잡 제출 · 운영 계산 금지. 주소 · 계정 · 사람 이름은 뺐다.

---

**[LPSCl grain boundaries · DEM request 03 · GV] Narrow re-check before anything is pushed: the collection and push blocks now follow a smaller contract — literal checks, an allowed character set and allowed file names, a person reads every free-form log line before the push, and the remote is re-checked right before it.**

We are sending this same text to two independent reviewers. Please do not look for or rely on another reviewer's answer to this letter.

## 0. Context, scope and repository pin

- **Science, in one line.** Separation work of Σ1 twin grain boundaries in Li₆PS₅Cl (DFT, QE 7.4.1 GPU) as a DEM input, plus a cheap UMA curve check ("θ", first gate V1 = 15 UMA single points against stage-1 DFT points). **No separation-work value appears in this letter, and none should appear in your reply.**
- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · **branch `claude/friendly-meitner-lldvar`** (the branch changed: the earlier letters used `claude/evac-2026-12-16`) · **code under review = `1957613ef222c36d6bb527d26259e782a9e34abe`**. Other sessions push unrelated files to this branch, so please check out that commit.
- **The previous review (GU)** read `7c8400ae7`. Both replies, their evidence and our item-by-item table are in the repository: `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md` (rows F1–F22; we use those numbers below).
- **What the user decided after GU (2026-12-22).** (1) The format-line list and the format-stripped scan are **removed**. Over eight review rounds each round found a new way to hide an address inside markup, none of our 2,469 real files contained one, and nothing renders the collected files as markup (GitHub and our web app show them as plain text). The contract is now literal. (2) Local collection may run now with the old blocks (`39c993af3`: stage 2 `b940f561ac8b974b`, θ §4 `2f4e2bc8dea73e93`); the push waits for the new push blocks. So **the new push block must be able to send a local commit made by an old collection block**. (3) F5, F8, F11 and F12 are all fixed as we reproduced them.
- **The runners are frozen** (stage 2 `a2c302fdae8c3c43…`, θ `e26c1da775374e9c…`). The V1 run stays sealed (`c59dcf82…4a82b62` in the card); nothing about its values has been read.
- **Block fingerprints** (sha256 of the `bash` fence body under the heading, first 16):
  - `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` — `## 블록` (collection) `31e07e2d44790a0e` · `## push 블록` (push) `f8f44d03466603b7`
  - `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` — `## 4.` (collection) `3653a2b472a84b68` · `## 4-1.` (push) `0d22dd450a64a2eb` · `## 5.` (verdict, run in our cloud container) `fd6ab14db1e8c64b` · `## 2.` (submit) `801c2c20fc9261da`, frozen and not under review
- **State.** Nothing has been pushed. Two local collection commits exist, both made with the old blocks on 2026-12-22: job 111 on the cluster (29 files, 4 receipts, no postcheck, 4 proof lines) and the V1 run on the workstation (13 files). 010r1 is still running and 110 waits for it.
- **First contact with a real commit.** On 2026-12-22 the new stage-2 push block (`f8f44d03466603b7`, taken from commit `847b01745`) was run on the cluster against the real local commit of 111 with no input (stdin closed), so that it stops at the typed code. The gate passed, it showed 95 log lines from 12 free-form files, and nothing was pushed. The same run without input for the θ push block (`0d22dd450a64a2eb`) has not been done on the workstation yet. In a fake home it passed on a commit made by the old §4.

## 1. The contract (full text: section '회수 검사 계약' of `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md`)

| Part | What it does | Where |
|---|---|---|
| Tools stop on | literal home paths, account and host names, IPv4 / IPv6 forms, in contents and file names (θ: decoded JSON strings too) · characters outside ASCII 0x20–0x7E, TAB, LF, CR, Hangul syllables and 75 listed symbols · file names outside the allowed pattern (`NMR`) · a `.json` that does not parse · a `RAW_SHA256SUMS` that does not match every other file one to one | collection blocks before the commit; the push blocks again on the commit itself |
| A person reads | every line of the free-form logs (stage 2 `.log` `.txt` `.err` `.tainted`; θ `.log` `.txt`), taken from the commit, never cut, with `file:line`, `\r` and `\t` made visible. The last line asks for eight characters: the start of the sha256 of the text that was shown. Other files are listed by name only. | push blocks |
| Checked right before the push | the tip of origin contains the collection commit's parent · the input seal (stage 2) or the card's `V1_기록_봉인` pair and `status` (θ) on that tip equals the collected one · the folder is not there yet · `--force-with-lease=<branch>:<the tip just read>` | push blocks |
| On purpose not caught | addresses split by HTML, Markdown or character references · names and hosts that are not on the list, also inside `.out` files | — |
| Not changed | snapshot, home-path redaction, receipt binding, redaction proof, seals, commit shape, local ref names, the content digest (`D`, `DG`) | — |

The same gate program (`GV`, one text) is embedded in all four blocks that need it; a structure test compares the texts.

## 2. Map — GU rows to the fixes

| GU row | What changed |
|---|---|
| F1 – F4, F10, F16 (markup forms, broken JSON view) | The format-line list and the format-stripped copies are gone. Whole free-form files are shown instead; a `.json` that does not parse stops. |
| F5 (a line break inside a file name in the collection record) | Names with a line break, a control character or an undecodable byte stop in step ①, before anything is copied. |
| F6 (a CR switches off a check) | CR counts as a line break in the literal check, and is shown as `\r`. |
| F7 (view cut at 200 lines) · F8 (view follows a movable ref) · F9 (raw CR / ESC on the terminal) | The view moved into the push block: from the commit SHA, never cut, control characters visible or refused. |
| F11 (remote not re-checked) | Ancestor, seal or card pair, folder and lease — right before the push. |
| F12 (partial `RAW_SHA256SUMS`) | The list must match every other file one to one, in the collection block and again in the push block. |
| F13 (inherited `GIT_DIR`) · F14 (`set -C`) · F15 (`nocasematch` and glob options) | All blocks start by resetting these. |
| F17 (card `status` ignored) | When the field is there it must be `active`. |
| F18 (undecodable byte after `RC=0`) · F21 (failed `find` counted as 0) | Read as bytes; exit codes checked. |
| F13 follow-up (found while fixing) | The caller's `IFS` is restored before the `GIT_*` names are split; the other way round, an odd `IFS` made the reset do nothing without an error. |
| New · seen in the first real run on the cluster (2026-12-22) | The repository there is a partial clone (`--filter=blob:none`). `git commit` and `read-tree --prefix` downloaded 816 MB of unrelated files. The collection block now marks the index entries `--skip-worktree`; the push block rebuilds with `update-index --index-info` and `write-tree --missing-ok`. The trees are identical. |
| New · found while testing | `python3 -c "$GV"` cannot start on Python 3.6 with `LC_ALL=C`. The same gate text is written to a temporary file and run from there (`gv()`). |
| New · gate stops inside the collection block | No local ref is made and the temporary worktree is removed, so the collection can be repeated. |
| F19 · F20 (pin generator) · most of F22 | Not now — next runner revision. |

## 3. What we ran (cloud container, root, 2026-12-22)

| Suite | Result |
|---|---|
| `tools/wad/test_stage2_fetch_block_v2.sh` (stage-2 collection and push blocks in a fake home) | 357/357 · also 357/357 with the block's `python3` replaced by 3.13, 3.12, 3.11 and a real 3.6.15 with `LC_ALL=C` |
| Same suite, `--mutate` | 279 mutants, all red. 274 of them ran in full on the version just before the partial-clone fix; the ones that touch that fix and 5 new ones ran on this version. |
| `tools/wad/test_gbrlx010_rerun_e2e.sh` (collect → read → prepare a rerun) | 79/79 |
| `tools/wad/test_gbrlx111_preserve_block.sh` | 16/16 |
| `tools/wad/test_theta_v1_kgy_block.sh` (θ submit, collection, push, verdict and end to end) | 461/461 |
| Same suite, `--mutate` | blocks 415, runner 143, pin generator 56 — all red |
| `tools/wad/theta_v1_kgy_pins.py --selftest` · `tools/wad/test_theta_v1_kgy_precheck.sh` | 81/81 · 74/74 |

After the two halves were merged, the four unmutated block suites were run again on the merged tree (`2d12b3a79`) and gave the same counts. From there to `1957613ef` only the title notes of the two documents changed; the block texts are identical, and the quick structure cases were run once more.

**Not run anywhere:** the new collection blocks on a real machine; a real push with credentials; real tmux, UMA or `nvidia-smi` inside these tests (fakes only).

## 4. Limits we accept (the user's decision — please do not reopen them)

- Markup-split addresses pass the tools. The free-form logs are read by a person; `.out` files are not (up to 310,000 lines).
- A person can type the eight characters without reading. The code only proves that the text was put on the screen.
- F19 and F20 (the pin generator) wait for the next runner revision; the runner is not touched before the V1 verdict.
- A control character (for example an ANSI colour code) in a real θ log stops the collection with `file:line — U+XXXX`. We accept that false stop.
- The θ push block builds its tree with plain `read-tree --prefix` and `write-tree`. The collection run on the workstation showed no extra download, so we believe its repository is a full clone (not checked directly). On a partial clone the block would download unrelated files; the resulting tree would be the same.

## 5. Questions

- **P1 · literal gate.** Name a file that our programs can produce (or a plain-text file with a literal address, home path, account or host name on the list) that passes the gate and should not, or a real output of ours that is stopped by mistake (character set, file-name pattern, JSON).
- **P2 · what the person sees.** Can the text shown differ from the bytes that are pushed, can a free-form file be skipped without a message, or can the typed code match a text that was not shown?
- **P3 · old commit, new push block.** Can a local commit made by an old collection block (`39c993af3`) be sent wrongly, or be refused without a clear reason?
- **P4 · right before the push.** Can the push go to a wrong repository or branch, overwrite a remote commit, or be accepted when the seal, the card pair or the folder on the tip changed?
- **P5.** New silent wrong paths from this change (an error that is swallowed, a check that is no longer reached).
- **M7.** Verdicts — GO / conditional GO (name the conditions) / NO-GO each: (i) pushing the local collections of 111, θ V1, 010r1 and 110 with the new push blocks; (ii) making new collections with the new collection blocks; (iii) θ §5 with the new §5 block.

## 6. Reply format and constraints

- First lines: the three M7 verdicts. Then findings P0–P3, each with file:line, the concrete input or state that goes wrong, and the smallest fix; mark reproduced versus read only. Then short answers to P1–P5.
- Evidence as a ZIP (your reply as Markdown + scripts / outputs + `SHA256SUMS`; test addresses only — 192.0.2.x, 2001:db8::/32, example.invalid).
- Do not submit any job, do not run production UMA / DFT calculations, do not modify the repository, do not write any separation-work value.

## 7. Not in scope

Markup forms (section 4) · the stage-2 relax runner and inputs · the θ runner · the read tool · the submit blocks · other projects · any separation-work value or physics interpretation.
