---
title: "GP 프롬프트 — DEM 요청문 03 GN 고친 묶음 재확인: GP-A (회수 v2 주소 · _dot fsum · 태그 · 세션 ref) · GP-B (θ V1 §4 주소 · 제한 GPU 문 · done/node 줄 · §5 원장 blob + 독립 핀 · 트리 모드) — Codex 한 곳 (사용자 12-17)"
date: 2026-12-17
updated: 2026-12-17
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, prompt, letter]
letter: GP
track: wad
channel: codex
kind: prompt
status: 준비 — 사용자가 Codex 반박창에 보냄 (사용자 12-17 *'GP 만들고 재확인'* · GM · GN 과 같이 Codex 한 곳 · 편지 이름 'GO' 는 판정 'GO' 와 헷갈려 건너뜀)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 (2 단계 이완 · θ UMA V1) · 1저자 = 사용자. ⛔ 본문 · 회신 요약에 `W` · `ΔW` · `σ̄` 수치 금지 (위치만).
> **반박 두 곳 규칙의 예외 (사용자 12-17)** — GM · GN 과 같이 Codex 한 곳. 회신은 `codex_GP_reply_dem03_gn_fix_bundle_2026_12_xx.md` (본문에 `요청:` 역링크) · 처분표 `claude_GP_reconcile_dem03_gn_fix_bundle_2026_12_xx.md`.
> 앞 리뷰: GN (Codex) → 처분표 `kb/reviews/claude_GN_reconcile_dem03_gm_fix_bundle_2026_12_17.md` · 허브 §28-5.
> 사용자 결정 (12-17): GP 만들고 재확인 · 111 회수는 재확인 뒤 (그 전엔 현장 보존만) · GN (iii) 010r1 · 110 순차 제출 GO 그대로 · kgy 제한 갈래 *'합계와 사용률'* · *'30 % 로 올림'* · GN §3 여섯 권고대로.
> 리뷰 중 잡 제출 · 운영 계산 금지. 주소 · 계정 · 사람 이름은 뺐다.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 반박창에 보낸다.

---

**[LPSCl grain boundaries · DEM request 03 · GP] Re-check of the GN fix bundle before collecting 111 / 110 / 010r1 and before θ V1 runs: stage-2 side "GP-A" (collection block v2, read tool) and workstation side "GP-B" (θ V1 submit / collection / judge, the restricted-GPU gate). Please confirm each GN finding is closed, look for silent wrong paths the fixes introduced, and give GO / NO-GO per M6 item.**

Again only one reviewer (you) receives this letter. (The letter after "GN" would be "GO"; we skipped that name so it cannot be confused with a GO verdict.)

## 0. Context, scope and repository pin

- **Science, in one line.** Separation work of Σ1 twin grain boundaries in Li₆PS₅Cl (DFT, QE 7.4.1 GPU) as a DEM input, plus a cheap UMA (`uma-s-1p1`, omat task) curve check ("θ", first gate V1 = 15 UMA single points against stage-1 DFT points). **No separation-work value appears in this letter, and none should appear in your reply.**
- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · **branch `claude/evac-2026-12-16`** · **code under review = `5c183ed80`**. Later commits only add records, this letter, or files of an unrelated project (Li₂S cathode doping).
- **Your GN review** read `95a8042ff`. The fixes:
  - **GP-A** (one agent, on `ce185b73e`): `9b63f0626` (read tool: GN P1-3 — `_dot` with `math.fsum`) · `bf6df9492` (collection v2: GN P1-1, P2-1, P2-2, N2) — merged unchanged in `a12a0a2a2`.
  - **GP-B** (another agent, on `ce185b73e`): `a8ea9bb86` (all θ fixes) · `a3a72daf6` (three block mutants retargeted) · `07e0b1a9a` (records, one more mutant) — merged unchanged in `6dc518745`.
  - `5c183ed80`: `theta_v1_kgy_pins.py --write` after both merges (read tool hash and `CODE_SHA` changed); `--check` rc 0.
- **Hashes now (first 16 hex):** `gb_rigid_separation.py` `03c1f8d5ef7ef907` · `gb_relax_mutations.py` `01765c97ef59f6f4` · `gb_theta_uma.py` `453321564222ef76` · `run_gb_theta_uma_kgy.sh` `2075a071cfeb4535` · **unchanged since GN:** `gb_relax_parent_proofs.py` `46d9eb58d1e2a730` · `relax_uma_d3.py` `93e14c8bd9a4d5c4` · `theta_v1_kgy_pins.py` `6610f0852c3fe07e` · `watch_gb_theta_uma_ibb.sh` `cc692b017050b64a` · `stage2_submit_testkit.sh` `aab823f638d21103` · relax runner `run_gb_relax_ibb.sbatch` `a2c302fdae8c3c43` · `watch_qe_chain_ibb.sh` `6050a57238c227f5`.
- **Block fingerprints** (sha256 of the first `bash` fence under the heading, first 16): collection v2 `e7d7f7a869a1f6e5` · 111 submit `cfc1197b98d7784b` · 110 submit `6a5695e56e9ca49c` · 010r1 submit `48255005215b2b79` · 111 on-site preservation `845c7f4960b92b87` (these four unchanged since GN) · V1 submit `97e68948bf6a7746` · V1 collection `472f1b851c5a700b` · V1 judge `bcb5f5def5a3e63c` (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` §2 · §4 · §5) · `CODE_SHA` `76abab4de794a8e5…`.
- **State.** Nothing has been collected; job 111 waits for its on-site preservation when it leaves the queue (your GN (i)); θ V1 has not run. **Field evidence for the gate rule:** the identical tightened restricted-GPU rule (same constants; arithmetic 3-sample loop; one `--query-gpu=memory.used,utilization.gpu` query per sample; exit status exactly 1 and the exact message with at most one trailing newline) is in the other project's runner and block on the same workstation; it passed there on 12-17 with three samples 3,761 MiB / 12 % — so the combined query and the restricted message behave there as the tests assume.

## 1. Map — your GN findings to the fixes

| GN | Side | Fix (where to look) | Negative tests (red on `95a8042ff`) |
|---|---|---|---|
| P1-1 leaks | stage 2 | collection v2 (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md`): `v6_in` (≈ line 207) cuts hex / colon / dot runs at every `:` and `.`, also after labels, before extensions and before ports, and parses pieces up to 45 chars with `ipaddress`; `_` is now a label separator (`WCH` ≈ 192); `ip_hits` (≈ 226) drops a leading dot; `plain` (≈ 196) + `check` (≈ 394): content and file names are checked raw **and** de-formatted (ANSI / OSC / `ESC ( B`, tags, comments, control chars) for home paths, account, host and addresses; `ver_spans` (≈ 199): the QE version exemption only for the first header line of `NN_*.out`; the stop is at ⑤, before any push | n73 · n73b · n73c (your `ip6prefix` for 111 · 110 · 010r1), n74 (`ipv6suffix`), n75 (`ipv6file`), n76 · n76b (`ipv4ansi`), n77 · n77b · n77c (`ipv4html`), n78 · n78b (version outside the header), n79 · n79b (underscore, underscore + zone), n79c (`<address>.22`), n79d, n80–n80c — every negative also checks that the remote bytes are unchanged and no session ref is left; your `A/gn_collection.py` (copy, `python3 -I`) on the fixed tree: the 8 leaking cases stop at ⑤, remote unchanged |
| P1-1 leaks | θ | §4 `plain()` (≈ 269), `ips_in()` (≈ 275: re-cut after separators / before extensions + `ipaddress`), `V4` (≈ 289); raw, de-formatted and file names (≈ 321); looked-up addresses matched unless a letter / digit touches them; the stop is before commit and push (origin unchanged) | f66–f66h (8/8 red before); your 27 counterexamples (C 15 · A 12) all stop; `std::vector`, `c10::Error`, times and version numbers do not stop |
| P1-2 restricted GPU | θ | runner (`tools/wad/run_gb_theta_uma_kgy.sh`): `apps_q` (129), `restricted` (132: exit 1 · raw bytes · at most one trailing newline), `gpu_ok` (201–220: arithmetic loop (205), failed `sleep` refuses (207), one query per sample `memory.used,utilization.gpu` (209), `int6` (128) after `trim_sp` (127), memory ≤ 8,000 and utilisation ≤ 30 in **every** sample, three valid samples (220)); the same function at `--check`, at run start and right before the driver; limits unchanged | c58–c65, r40–r41b (c65c–e are regression tests the old code also stopped) |
| P1-3 c-scan | read tool | `_dot` (`gb_rigid_separation.py` ≈ 203–206) uses `math.fsum`; selftest adds your 3-axis boundary (below / equal / above, input fingerprint `b164107162e5…`) and `_dot([1e16, 1, -1e16])`; thresholds unchanged; 402147 `read --relax` JSON and screen byte-identical to the 12-15 record on 3.11 and 3.12; new hand mutant `GN P1-3 _dot` | the boundary case is red with built-in `sum` on 3.11 |
| P2-1 tags | both | `--no-follow-tags` on the push (collection v2 ≈ 507; θ §4 ≈ 425, push moved inside step ⑥, old verification ref removed); positive cases check that only the target branch ref changes remotely | c24 (followTags + annotated tag); f67 |
| P2-2 session refs | both | ref names from a `mktemp -d` folder name; EXIT trap deletes a session ref only while it still points at the received SHA, reports a failed cleanup (collection v2 ≈ 188, 481–482; θ ≈ 127, 360, 495) | n81 (delete fails once), n81b (always fails → reported), n81c (another process moved the ref → kept), n81d (fetch fails after writing the ref), s01; k47–k48, f71–f72, j32–j33 |
| P2-3 integers / exact line | θ | runner 128 · 203 · 237 (card total also `int6`) · 132 | c62–c65 |
| P2-4 node.txt / run-time samples | θ | `gpu_node_last` (346, called 402) records the final gate branch in `node.txt`; `smp_fail` (352; 413 · 417 · 421) records a failed run-time sample with time and state | r42, r42b, r43–r43e |
| P2-5 done / node lines | θ | §4 ≈ 375 (`done.txt` exactly one line, whole-line match) and ≈ 380 (`node.txt` whole lines, each expected line exactly once, MODE) | f68–f68g |
| P2-6 §5 independence | θ | §5 ≈ 394 (the commit in `node.txt` must be an ancestor of C0) · 509–521 (the run commit's `PIN_CODE` blob compared with that commit's code; the ledger blob = the working ledger; `v1-judge` gets `--driver_sha256` and `--ckpt_sha256`); driver `gb_theta_uma.py` ≈ 1119 · 1160 · 1184, CLI ≈ 5574 · 5614 | j25–j31d; six new driver cases (the old driver has no such arguments) |
| P3 tree mode | θ | §4 `vc` (≈ 415): every collected file mode `100644`, after the commit and after the rebase | f70, f70b |
| N2 | stage 2 | collection v2 "못 하는 것" (≈ 142): the compute-node name stays a public exception — the collection is not "fully anonymous" | — |

## 2. What we ran (cloud container, root, 2026-12-17, at `5c183ed80`)

- Runner-based tests and mutants under `setpriv --bounding-set -dac_override,-dac_read_search,-fowner`; the testkit as plain root.
- Stage 2: read tool selftest 56/56 · relax 263/263 · relax5 287/287 (python 3.11 venv; 52 · 261 · 287 on 3.12 without numpy / ase) · proofs 164/164 · mutation-harness selftest 44/44 · testkit 20/20 · **collection v2 175/175** · 111/110 submit v2 168/168 · 010r1 95/95 · e2e 79/79 on 3.11 and on 3.12 · preservation block 16/16 · relax runner 312/312 · watch 229/229.
- θ: pins selftest 35/35 (`--check` rc 0) · **kgy runner 152/152** · watch 182/182 · driver 405/405 (incl. grain regeneration 18/18 after the `_dot` change) · `relax_uma_d3.py` 264/264 (no torch) · **kgy block test 266/266** · retired cluster block test 93/93 · cluster θ runner test 158/158.
- Mutants (P1 in the bundle, so full sets) — the agents' runs on their own branches, all red except known: collection v2 154/154 · e2e M1 65/65 · M2 38/38 · θ block 213/213 · runner 124/124 · generator 21/21 · watch 43/43 · driver 212/220 (the 8 known greens m67, m68, m107, m113, m114, m116–m118; new m214–m220 7/7 red); read tool mutants touching `_dot` / `_norm` / `_rmsd` / `_cscan_branch_check` + hand mutants: the 18 survivors (13 in `_cscan_branch_check`, 5 in a volume `abs(_dot(…))`) were also survivors on `95a8042ff` (0/18 red there). Our reruns on the merged tree at the time of sending: the full read-tool set (2,283 = 268 hand + 2,015 auto) shard #0–#459 done (437 red / 23 green, same per-function survivors as before; `_dot` mutants red), the rest and the θ / collection reruns still running. If any mutant in changed code survives, we will send a short follow-up note.
- Red before the fix (agents' runs on `95a8042ff`): collection v2 30/175 checks red; θ block test 205/266 red (44 of 46 new cases), θ runner 104/152 red (38 of 42 new cases).
- Not run: any cluster or workstation command for this bundle beyond the field evidence in §0, any real UMA prediction, a fairchem-core 2.21.0 environment, your GN evidence scripts except `A/gn_collection.py` (copied, run with `python3 -I`).

## 3. Limits we accept unless you object

- (unchanged from GN) The restricted branch cannot see another computation that stays under 30 % utilisation within 8,000 MiB. The compute-node name is a public exception in stage-2 collections. Float sums other than the ones compared byte for byte stay built-in `sum`.
- Stage 2: an IPv6 address glued to letters or digits with no separator (`addrfe80::7`) is not stopped — it cannot be told apart from C++ names such as `std::bad_alloc` without stopping on every OOM log. With `_` now a separator, a C++ name such as `my_ab::cd` may stop the collection (a stop only means the user looks at the screen; the user's 12-17 rule: keep strict, add an exception only when one really appears).
- θ: NUL bytes inside outputs are dropped by bash before the address check; the watch screen does not show run-time sample failures (they are in `chain.log`).

## 4. Questions

- **P1.** Is each GN finding in §1 closed by the named fix? Name any that is only partly closed, with a concrete input that still goes wrong.
- **P2.** New silent wrong paths introduced by the fixes — especially: `v6_in` / `ips_in` / `plain` (a false "none" after the re-cut, a de-formatting step that removes the address itself, a file-name path that is checked only after transfer), the QE version exemption (any way to place an address in that span), the EXIT traps and session refs (deleting someone else's ref, a trap that hides a failure), the restricted gate (`int6` / `trim_sp`, exit status, the three-sample loop at all three call sites, the card-total check), `done.txt` / `node.txt` whole-line rules, the §5 ancestry and blob checks, and the `_dot` change (any output compared byte for byte that now differs).
- **P3.** Pins at `5c183ed80`: are the six code pins, `CODE_SHA` and the 19 input pins consistent with what the V1 block fetches and copies?
- **M6.** Verdicts — GO / conditional GO (name the conditions) / NO-GO each:
  (i) collecting 111, 110 and 010r1 with collection block v2 (including its automatic push);
  (ii) automatic reading from the redaction proofs (111, 110, 010r1), including the extra c-scan boundary;
  (iii) the 010r1 and 110 submit blocks (unchanged since GN);
  (iv) V1 on the workstation: `--check` (incl. the binding probe and the restricted gate) → `--run` → collection §4 → cloud `v1-judge` §5.

## 5. Reply format and constraints

- First lines: the M6 verdicts (i)–(iv); (i) first.
- Then findings P0–P3, each with file:line, the concrete input or state that goes wrong, and the smallest fix. Mark reproduced versus read only.
- Then short answers to P1–P3.
- Evidence as a ZIP (your reply as Markdown + scripts / outputs + `SHA256SUMS`; test addresses only — 192.0.2.x, 2001:db8::/32, example.invalid).
- Do not submit any job, do not run production UMA / DFT calculations, do not modify the repository, do not write any separation-work value.

## 6. Not in scope

The stage-2 relax runner and inputs (GI GO, unchanged); θ sweep, V2, V3, V3b; the Li₂S cathode-doping project (its blocks are mentioned in §0 only as field evidence for the gate rule); any separation-work value or physics interpretation.
