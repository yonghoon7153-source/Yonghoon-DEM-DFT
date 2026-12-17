---
title: "GN 프롬프트 — DEM 요청문 03 GM 고친 묶음 재확인: GN-A (2 단계 회수 v2 · 제출 블록 · 판독 도구) · GN-B (θ V1 kgy · kgy 제한 GPU 갈래 30 %) — Codex 한 곳 (사용자 12-17)"
date: 2026-12-17
updated: 2026-12-17
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, codex, prompt, letter]
letter: GN
track: wad
channel: codex
kind: prompt
status: 준비 — 사용자가 Codex 반박창에 보냄 (사용자 12-17 *'ㅇㅇ'* = 111 회수는 GN-A 고침 → Codex 재확인 뒤 · agy 는 토큰이 없어 GM 과 같이 Codex 한 곳)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 (2 단계 이완 · θ UMA V1) · 1저자 = 사용자. ⛔ 본문 · 회신 요약에 `W` · `ΔW` · `σ̄` 수치 금지 (위치만).
> **반박 두 곳 규칙의 예외 (사용자 12-17)** — GM 과 같이 Codex 한 곳. 회신은 `codex_GN_reply_dem03_gm_fix_bundle_2026_12_xx.md` 로 원문 보존 (본문에 `요청:` 역링크 = 이 파일) ·
> 처분표 `claude_GN_reconcile_dem03_gm_fix_bundle_2026_12_xx.md` · `kb_wiki.py reviews` 의 '한 곳 회신만' 경고는 알려진 것.
> 앞 리뷰: GM (Codex) → 처분표 `kb/reviews/claude_GM_reconcile_dem03_gl_fix_bundle_2026_12_17.md` (§1 M6 · §2 P1–P3 · §5 GN-A 처리) · 허브 §28-5.
> 사용자 결정 (12-17): 111 회수는 GN 재확인 뒤 (그 전엔 현장 보존 블록만) · kgy 제한 갈래 = *'합계와 사용률'* · 사용률 문턱 *'30 % 로 올림'* · `TUSER=kgy` 그대로.
> 리뷰 중 잡 제출 · 운영 계산 금지. 주소 · 계정 · 사람 이름은 뺐다.
> ⬇ 아래 `---` 다음 영어 본문을 Codex 반박창에 보낸다.

---

**[LPSCl grain boundaries · DEM request 03 · GN] Re-check of the GM fix bundle before job 111 is collected and before θ V1 runs: stage-2 side "GN-A" (collection block v2, the 111 / 110 / 010r1 submit blocks, the read tool) and workstation side "GN-B" (θ V1 submit / collection / judge, plus a new restricted-GPU branch). Please confirm each GM finding is closed, look for silent wrong paths the fixes introduced, and give GO / NO-GO per M6 item.**

Again only one reviewer (you) receives this letter.

## 0. Context, scope and repository pin

- **Science, in one line.** Separation work of Σ1 twin grain boundaries in Li₆PS₅Cl (DFT, QE 7.4.1 GPU) as a DEM input, plus a cheap UMA (`uma-s-1p1`, omat task) curve check ("θ", first gate V1 = 15 UMA single points against stage-1 DFT points). **No separation-work value appears in this letter, and none should appear in your reply.**
- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · **branch `claude/evac-2026-12-16`** · **code under review = `95a8042ff`**. Later commits on this branch only add records, this letter, or files of an unrelated project (Li₂S cathode doping).
- **Your GM review** read the tree at `10d1596cb`. The fixes:
  - **GN-A** (one agent, on `dbd6e9cf4`): `da19da73a` (read tool: P1-3, P1-2 read side, P2-e, P2-g) · `a74e9d783` (submit blocks 111/110 v2 and 010r1: P2-f, P2-b) · `6400ee9f1` (collection v2: P1-1, P1-2, P2-a, P2-b, P3) · `4c5ef4e4d` (index) · `d81cbb1f1` (the GL R8 own-step receipt check merged into the P2-e check) — merged unchanged in `489410e4b`.
  - **GN-B** (another agent, on `deb60c7ea`): `f6e0034aa` (all θ fixes, tests, doc, pins) · `9e025594e` (driver mutant retarget, pins) — merged unchanged in `79012be76`.
  - `95a8042ff`: `theta_v1_kgy_pins.py --write` after both merges (the read tool hash and `CODE_SHA` changed); `--check` rc 0.
- **Hashes now (first 16 hex):** `gb_rigid_separation.py` `7b066c15f6a5f8de` · `gb_relax_parent_proofs.py` `46d9eb58d1e2a730` (unchanged) · `gb_relax_mutations.py` `4eabf6c48b6b04b2` · `relax_uma_d3.py` `93e14c8bd9a4d5c4` · `gb_theta_uma.py` `09934787b35f50b7` · `run_gb_theta_uma_kgy.sh` `7a13ec5531b3e68a` · `theta_v1_kgy_pins.py` `6610f0852c3fe07e` · `watch_gb_theta_uma_ibb.sh` `cc692b017050b64a` · **unchanged:** `stage2_submit_testkit.sh` `aab823f638d21103` · relax runner `run_gb_relax_ibb.sbatch` `a2c302fdae8c3c43` · `watch_qe_chain_ibb.sh` `6050a57238c227f5`.
- **Block fingerprints** (sha256 of the first `bash` fence under the heading, first 16): collection v2 `2c38bdfd6c5eb366` (`kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md`) · 111 submit `cfc1197b98d7784b` · 110 submit `6a5695e56e9ca49c` (`…_stage2_submit_blocks_v2_2026_12_15.md`) · 010r1 submit `48255005215b2b79` (`…_gbrlx010r1_submit_block_2026_12_15.md`) · 111 on-site preservation `845c7f4960b92b87` (`…_gbrlx111_preserve_block_2026_12_17.md`, unchanged since GM) · V1 submit `7191f90e5431a2f9` · V1 collection `719519bdf4cca0ce` · V1 judge `68ef0a4fad33b5de` (`kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` §2 · §4 · §5).
- **State.** Job 111 (`412183`) is still on the cluster with the GI-reviewed runner; nothing has been collected; when it leaves the queue only the on-site preservation block runs (tar + sha256, no transfer). θ V1 has not run: its first attempt stopped at `--check` because the workstation account cannot read per-process GPU information (below). Nothing in this bundle has run on the cluster or on the workstation's GPU path.
- **The restricted-GPU branch is new (user decision 12-17).** On the workstation, `nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits` exits 1 in ~3 ms and prints exactly `Process-level GPU information is restricted.`; `--query-gpu` works. With no job of ours running, the card shows ~3.8 GB used and 13–20 % utilisation (three reads). The user chose: only on that exact message (θ also requires exit status 1), "no other computation" = card total ≤ 8,000 MiB **and** 3 utilisation samples 5 s apart, each an integer ≤ 30 %; the use of the branch is written to the gate record, `node.txt`, `chain.log` and the watch screen; anything else refuses. Field note: the same rule (exit status ≠ 0 accepted there) ran twice on 12-17 in another project's job on that workstation and passed with 13/13/13 % and 24/21/21 % at 3,697 MiB — so the message and the utilisation query behave as described there.

## 1. Map — your GM findings to the fixes

| GM | Side | Fix (where to look) | Negative tests (red before the fix) |
|---|---|---|---|
| P1-1 leaks | stage 2 | collection v2 `rd.py`: `ip_hits` cuts candidates out of punctuation / brackets / `%zone`; IPv4 = four dotted fields 0–255 (a sentence-final dot no longer hides it); IPv6 parsed with `ipaddress` (compressed, expanded, upper case, IPv4 tail; a lone `::` and `a::b` after a word character excluded); host and short name case-insensitive; file names checked; no lookup — any address-shaped token stops; the only exemption is the QE header `Program PWSCF v.<version> starts on` in `NN_*.out` (`VERSION_FIELDS`, `ver_spans`) | n49–n56, n58, n58b, n58c, n59, n60, n60b, n61, n61b (also for 110 · 010r1); controls c17, c18, n57, n59b |
| P1-1 leaks | θ | §4: candidates read with `ipaddress`; every IPv6-looking token stops, like IPv4; looked-up addresses also matched literally (compressed / expanded, case-insensitive); lookups of account, host (`hostname`, then `uname -n`), short name and addresses are mandatory — failure or empty stops | f46–f53, x01 |
| P1-2 PP identity | stage 2 | collection v2 ② new `ppid` step on the snapshot **before** redaction: PP folder in each QE `.out` = real path of the job folder + `/pseudo_local` (a plain folder), file = that step's input `ATOMIC_SPECIES` per element, no element twice, name in `PSEUDO_SHA256`; aliases kept only if they resolve to the same real folder; read tool `_pp_source_reasons` also checks element → file → list (`_input_species`, `_pp_list_names`) | c19, n62–n68c (incl. your `fakealias` and passwd-home ≠ real-home cases), selftest gm9 |
| P1-3 float sums | read tool | `_rmsd` and `_cscan_branch_check` (mean, sum of squares) use `math.fsum`; thresholds unchanged; boundary tests just below / equal / above | selftest boundary cases (the "equal" case is red on 3.11 before the fix); e2e ⑧ now byte-identical with the committed 12-15 read record on **both** 3.11 and 3.12 |
| P2-a final transfer | stage 2 | collection v2 `final`: parent = the received base, exactly one commit, message, author / committer, file set = the collection folder, blobs = snapshot bytes via `git hash-object --no-filters`, mode 100644 — then push that SHA (`"$NC:refs/heads/$B"`) | n69 (CRLF + `core.autocrlf`), n70, n70b–e, n71, n72 (commit hooks); c20, c23 (HEAD moves just before push → only the checked SHA goes) |
| P2-a final transfer | θ | §4 `vc`: one parent = the received SHA, one commit, changed files = destination folder = snapshot list, blobs = snapshot, `gbthv1` identities, full message — after the commit and again after refetch / rebase; stops if the destination folder appeared upstream; the checked SHA is kept in a session ref and pushed as `$P:refs/heads/$B`; the retry one-liner is gone (re-paste the whole block) | f54, f55, f63, f41g; f41f · f56 were already blocked before |
| P2-b shared `FETCH_HEAD` | both | session refs (`refs/gbfetch/…` in collection v2 / submit blocks; `+refs/heads/$B:$FR` in θ submit / collection / judge); `FETCH_HEAD` never read; §5 uses `git pull --ff-only origin claude/evac-2026-12-16`; the judge checks it is on the named branch, that the collection commit is an ancestor, and that the judged files are that commit's blobs | c21, c01f, c02f; k46, f57, j24 (FETCH_HEAD swapped after the fetch), j13–j18, j22, j23; every stop case checks no session ref is left |
| P2-c seal fields | θ | one JSON check (doc §4 and §5, identical text enforced by a structure check): duplicate keys refused; top-level `driver_sha256` and the calc fields `checkpoint_sha256`, `checkpoint.{sha256,source}`, `loaded_checkpoint_sha256` compared directly with the pins and the ledger; `annotation` never read — same in the runner seal check, driver `_json_nodup` / `ledger_ckpt_sha`, `v1-judge` | f13, f14, f58–f62, f65, j11, j11c, j19–j21, runner r35–r37, driver selftest block |
| P2-d code drift | θ | the block passes `PC` (sha256 of the six `PIN_CODE` lines); the runner checks it right after copying the code into `code/` and again right before the driver; the driver runs from that copy with `--ckpt_sha256`; `v1_run` repeats the bind-report check before the first evaluation; the pin generator requires the runner's `CODE_FILES` = code pin list and adds `CODE_SHA` to the collection pins | k45 (code changed after the check), r29–r34, f64, P7b, N21, N22, N2b, driver selftest block |
| P2-e legacy hand proof | read tool | `_runner_records`: any `.receipt` / `.postcheck` (any step, links included; unreadable folder = "present") in the folder or the carried parent refuses before the `--legacy_proof` path is considered — merged with the GL R8 own-step check (kept separate, that check masked a mutant) | e2e a14, a14b, a15 (a13 hand-proof control stays `legacy_ok`), selftest e9 |
| P2-f queue match | submit blocks | `case $'\n'"$SQ" in *$'\n'gbrlx*\|*$'\n'r0p*)` in 111, 110 and 010r1; a failing `grep` (rc 2) no longer reads as "none" | c08h |
| P2-g ledger path | read tool | `GB_RELAX_LEDGER` only together with `GB_RELAX_LEDGER_TEST_ONLY=1`; otherwise ledger path / read / write refuse before anything is written | e2e g9 (official `prepare` with the parent ledger removed and a new env path → rc 2; was rc 0), selftest P2-g block |
| P3 | both | 010r1 collection `EXP` = `035ad11242b22c89…` (c22); four-part version numbers: only the QE header is exempt; `timeout -k` on all 7 `nvidia-smi` calls and both probes (θ; c48, c49, c56d, static count c57); the account-name exception limited to the exact runner file name (f52, x01); dynamic Enum names recorded in `relax_uma_d3.py`'s docstring only | as listed |
| M2 | stage 2 | the `PP_LOCAL` line documented as a collection-time reference, not run-time evidence | — |
| new | θ (and the other project) | restricted-GPU branch, §0 — `UTIL_MAX=30`, `UTIL_N=3`, `UTIL_EVERY=5`, `GPU_TOTAL_MAX=8000`, exact message + exit 1; applied at `--check`, at run start and right before the driver; during the run `gpu_util.csv` records utilisation when per-process sampling is restricted | c50 (18/20/13 at real 5 s spacing), c50c (30 passes), c51 (31 refuses), c50b, c52–c56d, r38, r39 (31 right before the driver), block k43 (18/30/13 through run, watch, collection), k44, k44b, watch KG cases |

## 2. What we ran (cloud container, root, 2026-12-17)

- Runner-based tests and mutants under `setpriv --bounding-set -dac_override,-dac_read_search,-fowner`; the testkit as plain root (its s14 demonstrates the root hazard).
- **Stage 2, after merging GN-A (`489410e4b`):** read tool selftest 56/56 · relax 263/263 · relax5 286/286 (python 3.11 venv; 52 · 261 · 286 with python 3.12 without numpy / ase) · proofs 164/164 · mutation-harness selftest 44/44 · testkit 20/20 · collection v2 145/145 · 111/110 submit v2 168/168 · 010r1 95/95 · **e2e 79/79 on python 3.11 and on 3.12** · preservation block 16/16 · relax runner 312/312 · watch 229/229.
- **θ, after merging GN-B and re-pinning (`95a8042ff`):** pins selftest 35/35 (`--check` rc 0) · kgy runner 110/110 · watch 182/182 · driver 399/399 · `relax_uma_d3.py` 264/264 (no torch) · **kgy block test 219/219** · retired cluster block test 93/93 · cluster θ runner test 158/158.
- **Mutants, all red unless stated:** collection v2 122/122 · submit v2 119/119 · 010r1 65/65 · e2e M1 65/65 · M2 38/38 · read tool full py set (2,282 = 267 hand + 2,015 auto; P1 in the bundle, so the full set) — at the time of sending, two of five shards are done (#0–#919: 807 red / 113 green): every mutant in a changed or new function is red (`_pp_source_reasons` 23/23 · `_input_species` 5/5 · `_pp_list_names` 5/5 · `_legacy_parent_carried` 6/6 · `_stage2_ledger_path` 2/2), and the greens sit in unchanged functions with the same per-function counts as the pre-fix run (1,829 red / 408 green); shards #920–#2281 (incl. `_rmsd`, `_cscan_branch_check`, `_runner_records`) are still running · θ: kgy block 166/166 red; kgy runner, pin generator, watch and driver `--mutants` still running (the agent's run on the same code: runner 103/103, generator 21/21, watch 43/43, driver 205/213 with the 8 known greens m67, m68, m107, m113, m114, m116–m118). If any mutant in changed code survives, we will send a short follow-up note.
- **Red before the fix:** each new stage-2 negative is red on the pre-fix code (GN-A); the new θ test file run against an export of `deb60c7ea`: 57 of 78 checks red in 48 of 50 cases (f41f and f56 were already blocked).
- **Not run:** any cluster or workstation command for this bundle, any real UMA prediction, your GM evidence scripts (their counterexample inputs were copied into our tests), a fairchem-core 2.21.0 environment (the real-loader / fcenv sets from your GL evidence remain yours to rerun).

## 3. Limits we accept unless you object

- The restricted branch cannot see another computation that stays under 30 % utilisation within 8,000 MiB, or an idle small process.
- Address checks stop on any address-shaped token (θ: any IPv6-looking token; stage 2: everything except the QE header version) — a stop means the user looks at the screen. C++ scope names (`c10::…`) in logs can trigger it.
- Only the float sums compared byte for byte were changed to `math.fsum`; `_dot` and other sums still use built-in `sum` (402147 output is identical on 3.11 and 3.12; that is the only evidence).
- The compute-node name in `node.txt` is still uploaded unmasked in stage-2 collections (to be decided with the next collection bundle).

## 4. Questions

- **N1.** Is each GM finding in §1 closed by the named fix? Name any that is only partly closed, with a concrete input that still goes wrong.
- **N2.** New silent wrong paths introduced by the fixes — especially: `ip_hits` / `ver_spans` (a false "none", e.g. an address split by markup, a zone id, an IPv4-mapped IPv6, a version-shaped address outside the QE header line), `ppid` (a linked `pseudo_local`, a job folder reached through a link, a relative or `~` PP line, a missing `.in` for an `.out`), `final` and `vc` (anything that changes what is pushed after the check, hooks, `core.autocrlf`, a concurrent push), session refs (left behind, colliding between two sessions on the same clone), `_runner_records` (could it block the real 402147 → r1 path or the 110 / 111 automatic path?), the ledger switch (an official path that still sets the variable), the θ seal JSON check and the code copy (drift between `code/` and the pinned files), and the restricted branch (exact match, exit status, sampling during the run).
- **N3.** The pins at `95a8042ff`: are the six code pins, `CODE_SHA` and the input pins consistent with what the V1 block fetches and copies?
- **M6.** Verdicts — GO / conditional GO (name the conditions) / NO-GO each:
  (i) collecting 111, 110 and 010r1 with collection block v2 (including its automatic push);
  (ii) automatic reading from the redaction proofs (111, 110, 010r1);
  (iii) the 010r1 submit block (after 111 leaves the queue) and the 110 submit block (`OK110=1`);
  (iv) V1 on the workstation: `--check` (incl. the binding probe and the restricted branch) → `--run` → collection §4 → cloud `v1-judge` §5.

## 5. Reply format and constraints

- First lines: the M6 verdicts (i)–(iv); (i) first — job 111 is waiting to be collected.
- Then findings P0–P3, each with file:line, the concrete input or state that goes wrong, and the smallest fix. Mark reproduced versus read only.
- Then short answers to N1–N3.
- Evidence as a ZIP (your reply as Markdown + scripts / outputs + `SHA256SUMS`; test addresses only — 192.0.2.x, 2001:db8::/32, example.invalid).
- Do not submit any job, do not run production UMA / DFT calculations, do not modify the repository, do not write any separation-work value.

## 6. Not in scope

The stage-2 relax runner and inputs (GI GO, unchanged); θ sweep, V2, V3, V3b; the Li₂S cathode-doping project (its job on the same workstation used the same restricted-GPU rule — mentioned in §0 only as field evidence); any separation-work value or physics interpretation.
