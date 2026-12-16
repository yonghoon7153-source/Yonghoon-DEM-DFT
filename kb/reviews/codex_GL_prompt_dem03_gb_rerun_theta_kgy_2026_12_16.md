---
title: "GL 프롬프트 — DEM 요청문 03 묶음 반박: (A) 2 단계 010 잇기 고침 (구 러너 부모 증명 · 가린 회수 증명 · PP 출처 검사) + 110 · 010r1 제출 · 회수 v2 블록 (B) θ UMA 결박 가중치 증명 (보조 파일 · (a) 겉포장 · (b) Jd · OmegaConf 펴기 · dict 겉포장 개정 1) (C) θ V1 kgy 단독 블록 — 반박 두 곳 (Codex · agy 같은 글)"
date: 2026-12-16
updated: 2026-12-16
tags: [review, wad, dem, grain-boundary, lpscl, uma, theta, estimand-card, codex, agy, prompt, letter]
letter: GL
track: wad
channel: codex
kind: prompt
status: 발송됨 2026-12-16 (사용자 · Codex 반박창 · agy 반박창 두 곳 · 같은 글 · 서로의 회신은 붙이지 않음) — 회신 둘 수령 12-16 (Codex · agy ⚑보조) · 처분표 kb/reviews/claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_16.md
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: mixed
evidenceScope: multi-source-primary
---

> 트랙 = W_ad (DEM-DFT) · DEM 요청문 03 (2 단계 이완 · θ UMA V1) · 1저자 = 사용자. ⛔ 본문 · 회신 요약에 `W` · `σ̄` 수치 금지 (위치만).
> **반박 두 곳 규칙** — ⬇ 아래 `---` 다음 영어 본문을 **Codex 반박창과 agy 반박창 둘에 똑같이** 보낸다. 서로의 판정문은 붙이지 않는다.
> 회신은 `codex_GL_reply_dem03_gb_rerun_theta_kgy_2026_12_xx.md` · `agy_GL_reply_dem03_gb_rerun_theta_kgy_2026_12_xx.md` 로 원문 보존 (둘 다 본문에 `요청:` 역링크 = 이 파일) ·
> agy 판정은 ⚑보조 · 두 회신을 함께 반입한 뒤 대조표 `claude_GL_reconcile_dem03_gb_rerun_theta_kgy_2026_12_xx.md` (일치 · 엇갈림 · 우리 재현 · 처분) · 엇갈린 칸은 사용자에게 묻는다.
> 걸린 결정: `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` (전제가 이 고침으로 깨짐 → 회신 뒤 결과 전 개정을 사용자가 정함 · 설계 메모 §9) ·
> `D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule` · 개정 1 `…-amend1-dict-top` (**유지 조건 = 두 곳 다 질문 B6 에서 '운영에서는 닿지 않는다' 확인** · 하나라도 아니라고 하거나 확인 못 하면 사용자에게 다시 묻는다) ·
> `D-2026-12-15-dem-req03-gb-theta-uma-amend4-v1-kgy` (V1 기계 = kgy).
> 증거 폴더 `kb/reviews/codex_GL_evidence_2026_12_16/` (진짜 로더 하네스 사본 · 결과 · kgy 설정 칸 프로브) — 두 리뷰어가 같이 쓴다.
> 리뷰 중 잡 제출 · 운영 계산 금지. 주소 · 계정 · 사람 이름은 뺐다.

---

**[LPSCl grain boundaries · DEM request 03 · GL] Three fixes before any further run: (A) continuing a stopped stage-2 DFT relaxation from a parent job that ran on an older runner, and reading redacted job folders; (B) proving which UMA weights the calculator actually uses, against the real fairchem-core 2.21.0 loader; (C) a standalone job block for the UMA check V1 on a shared single-GPU workstation. Please find silent wrong paths and give GO / NO-GO.**

We are sending this same text to two independent reviewers. Please do not look for or rely on another reviewer's answer.

## 0. Context, scope and repository pin

- **Science, in one line.** We compute the separation work of Σ1 twin grain boundaries in Li₆PS₅Cl (DFT, QE 7.4.1 GPU) as a DEM input, and a cheap UMA (machine-learned potential, `uma-s-1p1`, omat task) curve check ("θ", first gate V1 = 15 UMA single points compared with stage-1 DFT points). **No value of any separation work appears in this letter, and none should appear in your reply.**
- **Repository** `yonghoon7153-source/Yonghoon-DEM-DFT` · branch `claude/friendly-meitner-lldvar` · **code baseline commit `4a037a534`**. Later commits only add this letter, its evidence folder and index records.
- **What was already reviewed and passed (do not re-review unless a change touches it):**
  - GI (stage-2 tools, final GO at `8eefa098d`): the relax runner `tools/wad/run_gb_relax_ibb.sbatch` (sha256 `a2c302fd…`, **unchanged since**), inputs, gates, and "(c) a failed parent may be inherited when its existing evidence and input checks pass" — written for parents run by **this** runner, which writes per-step receipts and post-checks.
  - GK (θ V1 standalone on the cluster, GO at `a01e4a64d`): `tools/wad/relax_uma_d3.py` at sha256 `f78340899915846d…` and `tools/wad/gb_theta_uma.py` `b7230a7b…` (**the driver is unchanged since**).
- **What happened after those GOs (why this letter exists):**
  1. Stage-2 job 402147 (twin 010) ran on an **older runner** (`f39bac4b…`, no receipts / post-checks / `pseudo_local`). Its step 02 (open relaxation) was stopped on purpose with QE's EXIT file before the 6-day limit (rc 4, not converged). The read / rerun tools refused to continue from it (no post-check), and the job-folder collection redacts the home path, so the `OUT_SHA256` written in receipts by the current runner no longer matches the committed `.out`. → **Part A.**
  2. θ V1 job 412113 stopped after 3 minutes with a binding refusal: the real fairchem-core 2.21.0 loader also `torch.load`s two **package** files (`models/uma/Jd.pt`, `models/uma/common/quaternion/wigner_d_coefficients.pt`), the checkpoint's top level is a `MLIPInferenceCheckpoint` dataclass (not a dict), and the three rotation buffers `backbone.Jd_0..2` are float64 at bind time and float32 after the first prediction. All earlier review evidence used a fake loader. The project owner ratified a rule before results (`D-2026-12-16-…-weight-proof-rule`), then one amendment (`…-amend1-dict-top`). → **Part B.**
  3. The owner moved V1 to a shared workstation ("kgy", one RTX 3090, no Slurm) (`D-2026-12-15-…-amend4-v1-kgy`). → **Part C.**
- **Nothing has been computed with the code under review.** Stage-2 job 111 (job 412183) is queued on the cluster with the GI-reviewed runner and the earlier block; it does not use any file in Part A–C and is **not in scope**.

## 1. Part A — continuing 010 from the old-runner parent, and redacted collections

Design note (read first): `kb/projects/dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md` (§2 design, §3 allow-list table, §4 what it cannot do, §8 the questions below, §9 the pending decision).

| File | sha256 (16) | Change |
|---|---|---|
| `tools/wad/gb_relax_parent_proofs.py` | `f792222a08678ff5` | new (690 lines): `legacy --dir` (allow-list `# LG-01..39`) writes `legacy_parent_proof.json`; redaction-proof checks `# RD-01..09` |
| `tools/wad/gb_rigid_separation.py` | `472621e6d43b3abb` | +90/−5 vs GI (`d9fd4699…`): hooks only; the module is imported lazily and only when a proof file exists |
| `tools/wad/test_gbrlx010_rerun_e2e.sh` | `511306bad247c7aa` | end-to-end ①–⑧ (old runner → collection → today's refusal → hand-made proof refused → legacy proof → current runner child + v2 → current-runner parent with redaction proof → real parent folder) · `--mutate` M1 / M2 |
| `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` + `tools/wad/test_stage2_fetch_block_v2.sh` | `f58b848c…` · `282fd264…` | collection block v2 (for 111, 110, 010r1): checks receipt / post-check bindings **before** redacting, writes `BOUND … raw=<sha> red=<sha>` lines; redacts both the logical `$HOME` and its real path (`pwd -P`), longest first |
| `kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md` + `tools/wad/test_stage2_gbrlx010r1_block.sh` | `f2b33e2a…` · `8cab9357…` | 010r1 submit block (held): job-environment checks as in v2; display redaction of the `libmpi` path also via `pwd -P` |
| `kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md` + `tools/wad/test_stage2_submit_blocks_v2.sh` + `tools/wad/stage2_submit_testkit.sh` | `5158e9dd…` · `ab41a918…` · `4f03ec37…` | 110 block (111 already submitted from the earlier version): same display-redaction fix, cases c28 / c28b / c28c |
| Real collected parent `db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147/` | commit `0be078d00` | 20 files; `legacy --dir … --check` passes every allow-list row; the proof would be `1b51c8cd…` and the r1 input folder `SHA256SUMS` `035ad112…` (previewed in a scratch copy; **not written to the repository yet**) |

Behaviour changes to check: (1) a **new refusal** — if a receipt / post-check covers an `.out` whose pseudopotential lines were read outside `<job>/pseudo_local`, it is refused (0 such records in the repository today); (2) a legacy folder (has `collect_402147.txt` or a proof file) that also contains `.receipt` / `.postcheck` is refused as hand-made; (3) only job 402147 is accepted as a legacy parent (job id, seal `efee2118…`, state are hard-coded); there is no general "accept old runners" path.

## 2. Part B — UMA weight proof against the real loader (`tools/wad/relax_uma_d3.py` sha256 `f7b53dc627d04920`)

The decision text is in `db/governance/decisions.json` (`D-2026-12-16-dem-req03-gb-theta-uma-weight-proof-rule`, `…-amend1-dict-top`). Summary:

- **① Package aux files.** Exactly two package paths (real path, relative to the package root) are counted as aux loads, not checkpoints, with pinned sha256 (`Jd.pt b4059c45be246dcb…`, `wigner_d_coefficients.pt f431b4f95162bdc6…`); a different hash, any other `torch.load`, or `fairchem.core.__version__ ≠ "2.21.0"` refuses binding.
- **② (a) Container.** The top level must be the class object `MLIPInferenceCheckpoint` from the installed package file `units/mlip_unit/api/inference.py` (`_resolve_mlip_ckpt_class`: module name, qualname, the four dataclass fields in order, module file real path under the package root; read from `sys.modules`, no new import). Same-named or same-field classes and instances with extra attributes are refused. Only `model_state_dict` and `ema_state_dict` enter the weight table, with the same read tracking as the dict path. `model_config` / `tasks_config` are fingerprinted (sha256), never compared.
- **OmegaConf (found during implementation, a P0 if missed).** fairchem's own train→inference conversion (`convert_train_checkpoint_to_inference_checkpoint` → `dcp_to_torch_save`) leaves OmegaConf `DictConfig` / `ListConfig` nodes in the config fields. Exactly those two classes are flattened with `OmegaConf.to_container(resolve=False, throw_on_missing=False, enum_to_str=True)`, then the result must be pure metadata (None, bool, int, float, str, bytes, plain dict / list / tuple; keys str / int; depth ≤ 16; cycle check) or binding is refused. A read-only probe on kgy (CPU, types only, no values printed; `kgy_probe/` in the evidence folder) found the real checkpoint's `model_config` = plain dict holding 2 OmegaConf nodes, `tasks_config` = a `ListConfig` (1 node), both pure after flattening — so the real file needs this path.
- **③ (b) Jd buffers.** Only `backbone.Jd_0`, `backbone.Jd_1`, `backbone.Jd_2` (`module.` prefix in the EMA field), only float64↔float32 with the same shape, are compared after casting both to the lower precision; bytes must be equal (−0/+0 and NaN payload differences refuse); both dtypes are recorded. Every other weight stays byte-exact. Applied at bind time and in the pre-seal check (`verify_calc_active_weights`), and only when the active raw key equals the checkpoint raw key.
- **Amendment 1 (plain-dict top level).** A plain dict / OrderedDict top level is still accepted on the earlier dict path (version pin and aux pins apply; the Jd relaxation does **not** apply; no config fingerprint). The owner kept this only on condition that **both** reviewers confirm production cannot reach it (question B6). Our evidence: in fairchem-core 2.21.0, `MLIPPredictUnit.__init__` (`units/mlip_unit/predict.py`) does `checkpoint = torch.load(...)` and then reads `checkpoint.model_config` as an attribute before building the model; the harness case `plain_dict_top` ends in `AttributeError … model_config` before binding (traceback, ending at `predict.py` line 134: `results/cases/plain_dict_top.json` in the evidence folder). The fake-UMA self-tests (no fairchem installed) use this dict path.
- **Real file facts (read-only on kgy).** Checkpoint sha256 `07068e9c76702ca1…`, 1,173,759,575 B; top level `MLIPInferenceCheckpoint`; `model_state_dict` 152 keys (149 float32, 3 float64 = Jd_0 (1,1), Jd_1 (3,3), Jd_2 (5,5)); `ema_state_dict` 153 keys (+ `n_averaged`, `module.` prefix); package aux hashes equal the pins; python 3.11.15, torch 2.8.0, fairchem-core 2.21.0, ase 3.29.0, numpy 2.4.6.
- **Stricter than the decision (our choice):** config that cannot be flattened, or is impure after flattening, refuses; the Jd rule requires active raw key = checkpoint raw key; the version check also applies to a dict top level.
- **Not proven:** the CUDA-only path (GPU kernels / `umas_fast_gpu` might `torch.load` other files → refused, not silent); whether GPU float64→float32 equals the CPU cast (a difference refuses at pre-seal, not silent); binding the real 1.17 GB file with **this** code (never done — 412113 ran the old code). The harness uses small synthetic checkpoints built with the real fairchem classes and the real conversion path; it cannot use the real bytes.
- `tools/wad/gb_theta_uma.py` (driver) is unchanged since GK. It imports `gb_rigid_separation.py` (changed in Part A) at module top; the only new import there is lazy (`gb_relax_parent_proofs` inside `_parent_proof_call`).

## 3. Part C — V1 standalone on kgy

Block document: `kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md` (§1 criteria fixed before results, §2 submit, §3 watch, §4 collection, §5 judge in the cloud, §6 pins, §7 tests, §8 open items / deviations).

| File | sha256 (16) | Role |
|---|---|---|
| `tools/wad/run_gb_theta_uma_kgy.sh` | `b395fb3fe2ef152e` | runner without Slurm (`--check`, `--run <ID>`, `--selftest`): tmux session, 2-hour limit, GPU sample every 5 s, `node.txt`, `done.txt`; pins 5 versions and exactly one checkpoint (sha256 + size); GPU gate = exactly one visible card, name contains 3090, used ≤ 8,000 MiB, each compute process < 1,024 MiB, `N/A` refuses — checked at `--check`, at run start and just before the driver |
| `tools/wad/theta_v1_kgy_pins.py` | `8def122f67fc9e36` | the only source of the block's sha256 pins (code 6 + inputs 19); `--check` 0 fresh / 1 stale / 2 refused; checks the pins against the decision text and the checkpoint ledger |
| `tools/wad/test_theta_v1_kgy_block.sh` | `18b85552bcae17a5` | fake-HOME block test (submit · watch · collection; linked HOME; GPU-gate negatives) |
| `tools/wad/watch_gb_theta_uma_ibb.sh` | `c39fd4d5e7dd15e3` | `--kgy <ID>` mode added |
| `tools/wad/test_theta_v1_block.sh` | `74afc19e813d4c7a` | retired cluster block test, now replays its pinned version from a git blob |

Known deviations we chose (doc §8): v1-judge runs in the cloud after collection (the card asks to record the seal hash before judging — enforced by procedure, not by code); the watch path is fixed; the driver runs under `python -I`; there is no GPU guard during the ≈5-minute run (only the three gate checks); the watch script is not pinned; the collection commit uses a placeholder author.

## 4. What we ran (cloud container, root, 2026-12-16 at `4a037a534` unless noted)

- Part A (12-15 at `32df38925`, same files): proofs module selftest 112/112 · `gb_rigid_separation` selftest 52/52 · relax 261/261 · relax5 255/255 · e2e 60/60 · M1 52/52 and M2 24/24 mutants red · fetch block v2 52/52 (mutants 45/45) · 010r1 block 88/88 (57/57) · 111/110 blocks v2 154/154 (103/103) · runner tests with DAC override removed (`setpriv`) 312/312. Narrowed harness mutation of `gb_rigid_separation.py`: 287/318 red; all 31 greens are also green on the GI version (pre-existing gaps, listed in the design note §6-1).
- Part B: `relax_uma_d3.py --selftest` 253/253 (python without torch / omegaconf: those branches marked unverified) and 255/255 (venv: torch 2.8.0+cpu, fairchem-core 2.21.0, omegaconf 2.3.1) · `gb_theta_uma.py --selftest` 355/355 · real-loader harness 27/27 pass at this sha (`results/` in the evidence folder, per-case JSON in `results/cases/`; how to rebuild the synthetic checkpoints and rerun: the folder's `README.md`) (27 cases: aux files, symlinks, second checkpoint, checkpoint inside the package, lookalike class, plain dict top, other version, Jd ulp at bind / pre-seal, non-Jd float64, Jd_3, non-Jd upcast at pre-seal, OmegaConf config via the real conversion path, EMA/model ambiguity, positives). Mutants (from the implementation record, same file except the docstring): new-guard selftest 57/57 red, real-loader 27/27 red; not rerun, but every mutant site still occurs exactly once in the current file. `gb_theta_uma.py --mutants` 182/190; the 8 greens are pre-existing (sweep / V3b checks, not V1).
- Part C: runner selftest 54/54 · pin generator selftest 30/30, `--check` 0 · kgy block test 127/127 (block mutants 72/72, generator 18/18 red per the record) · watch selftest 159/159 · retired block test 92/92.
- Not run anywhere: any GPU path, any real UMA prediction on the real checkpoint with this code, any cluster or kgy command.

## 5. Questions

**Part A (from the design note §8, plus two)**

- **A1.** The legacy path is weaker than a post-check (MD5 instead of sha256, no runtime-library hashes, no after-run comparison of inputs / pseudopotentials). GI (c) assumed the post-check path. With this evidence, may 402147's step-02 coordinates be inherited? (GO / NO-GO / GO with conditions — name them.)
- **A2.** `sacct` is mandatory (refuse if missing) and sub-steps must be `COMPLETED 0:0`; the real file had one `.batch` line. Too narrow or too wide anywhere?
- **A3.** The canonical MD5 table: Li and S are re-measured from UPF files in the repository; Cl and P rely on a sha256↔md5 pair recorded in another job's plan file. Enough?
- **A4.** `EXIT_LEFT` is checked for form only (a leftover EXIT file does not refuse). Should it?
- **A5.** The new pseudopotential-source refusal: gaps (outputs without PP lines are not inspected) or over-refusal?
- **A6.** A legacy folder is recognised by `collect_402147.txt` or a proof file. If both are removed to pose as a current-runner folder, the PP-source check refuses (e2e ④ d2b, ⑥ a7). Any other bypass?
- **A7.** The redaction proof trusts the v2 block's on-cluster comparison. Is accepting only `OUT_SHA256` through it, plus the full `RAW_SHA256SUMS` check and the `.out` real-path-inside-folder check, sufficient?
- **A8.** The proof is regenerated on every read and compared byte for byte, so a tool update that changes its header / rule / cannot-prove text forces regeneration. Right sensitivity?
- **A9.** Three files written after collection (proof, `rerun_ledger.json`, `stress_ledger.json`) are outside `RAW_SHA256SUMS`. Does deleting or editing them open a gap (especially the rerun limit)?
- **A10.** Receipts re-made on the cluster cannot be detected (no signature). Is this threat model acceptable here?
- **A11.** The v2 blocks redact only the logical `$HOME` and its real path, longest first. Can multi-level links or intermediate link paths leak a path the leak check (two home strings, account word, IPv4) does not catch?
- **A12.** Silent wrong path: with no proof file present, is every read / rerun behaviour byte-identical to the GI version (the design note §5 claims `read --relax` JSON, screen and error lines are identical)? Any path where a proof file is silently ignored, or where a missing hook falls back to acceptance?
- **A13.** Verdicts: (i) the legacy-parent proof for 402147 → r1 input; (ii) the redaction proof for reading 111 / 110 / 010r1; (iii) the 110 and 010r1 submit blocks and the fetch block v2. GO / conditional GO / NO-GO each.

**Part B**

- **B1.** Class identity (②(a)): can anything other than the genuine package class pass `_resolve_mlip_ckpt_class` + `type(res) is cls` (e.g., a pickle that rebinds `sys.modules` entries, a module object whose `__file__` lies, subclassing)? Is reading from `sys.modules` without importing safe here?
- **B2.** Read tracking on the two weight fields: equivalent to the dict path? Is there any route where a field the live model did not read is matched, or the EMA / model choice is ambiguous and still passes (case `ema_model_ambiguity`)?
- **B3.** OmegaConf flattening: can `to_container(resolve=False, …)` run user code or resolvers, follow interpolations, or produce a non-deterministic fingerprint? Can any non-pure object survive the purity check? Is "fingerprint only, never compared" consistent with the decision?
- **B4.** Jd rule: can the relaxation reach any key other than `backbone.Jd_0..2` (cases `jd3`, `nonjd64`, `nonjd_upcast_preseal`), any dtype pair other than float64↔float32, or a shape change? Is "cast both to the lower precision, then compare bytes" the right equality?
- **B5.** Aux files and version: two real paths relative to the package root, pinned hashes, version string only (`fairchem.core.__version__`; the distribution metadata is not read). Acceptable?
- **B6 (condition of amendment 1 — answer explicitly).** With the real fairchem-core 2.21.0 and the real `uma-s-1p1` checkpoint (top level `MLIPInferenceCheckpoint`), can production reach the plain-dict path of `relax_uma_d3.py`? Answer **not reachable / reachable (how) / cannot determine (why)**. Please check that the `AttributeError` in case `plain_dict_top` comes from fairchem itself, not from our tracking wrapper.
- **B7.** Given the unproven items (CUDA-only path, GPU cast equality, real-file binding), each fails closed in our reading. Is it acceptable to run V1 with them unproven, or is a further check needed first (name the cheapest one)?
- **B8.** Does the Part A change to `gb_rigid_separation.py` alter anything on the V1 path of `gb_theta_uma.py`?

**Part C**

- **C1.** The GPU gate on a shared card is checked three times, with no guard during the run. If another job starts after the last check, does our run fail closed (no seal) rather than seal wrong data? Is this acceptable for a ≈5-minute job with a 2-hour limit?
- **C2.** Pins: is any module on the V1 path missing (lazy imports inside functions are listed as outside the pins in doc §6)?
- **C3.** "Record the seal hash before judging" (card §9 ③) is enforced by the order of blocks, not by code. Acceptable, or should `v1-judge` refuse a seal hash that is not yet recorded?
- **C4.** Linked HOME, redaction of `node.txt` / `run.log`, and the collection commit: can a host name, account or home path reach the repository?
- **C5.** The collection block pushes with credentials. Is the push the very last command (nothing after it that a credential prompt could swallow as input), and does any failure before it stop without pushing?
- **C6.** Verdict for **V1 standalone on kgy** (`--check` → `--run` → collection → cloud `v1-judge`): GO / conditional GO / NO-GO.

## 6. Reply format and constraints

- First lines: verdicts — A13 (i)(ii)(iii), B6 (not reachable / reachable / cannot determine), C6.
- Then findings P0–P3, each with file:line, the concrete input or state that goes wrong, and the smallest fix. Mark findings you reproduced versus read only.
- Then short answers to A1–A12, B1–B5, B7–B8, C1–C5.
- Do not submit any job, do not run production UMA / DFT calculations, do not modify the repository, do not write any separation-work value. If you cannot run something (for example the fairchem harness), say which answers rest on reading only.

## 7. Not in scope

Job 111 (412183) and its block; the stage-2 runner and inputs (GI GO, unchanged); θ sweep, V3, V3b, V2; the Li₂S cathode doping track; any separation-work value or physics interpretation.
