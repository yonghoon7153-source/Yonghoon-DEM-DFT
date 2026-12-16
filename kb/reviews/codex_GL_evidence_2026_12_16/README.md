# GL evidence — real-loader harness, results, kgy probe

Request: `kb/reviews/codex_GL_prompt_dem03_gb_rerun_theta_kgy_2026_12_16.md` (the same text goes to Codex and agy).
Code baseline `4a037a534` · tool under test `tools/wad/relax_uma_d3.py`
sha256 `f7b53dc627d049203b318902ac4dd95e1a3ce313a379fadbd136f80f3167b0b6`.
This folder is evidence for Part B (and B6 in particular). Part A and Part C have no harness here; their
tests are in the repository (`--selftest` options and the block tests named in the request §4).

All scripts and configs are stored with a `.txt` suffix, so nothing here can be run or imported from the
repository by accident. Remove the suffix to run them.

## Layout

| Path | What it is |
|---|---|
| `harness/v1/` | First harness (12-15/16, package aux-file guards). `build_synth_ckpt` builds a synthetic `MLIPInferenceCheckpoint` that the real loader accepts. `make_fake_cache` builds a fake Hugging Face cache under a fake HOME. `mk_jd32_variant` makes a copy with `Jd_*` stored as float32. `run_case` / `check_cases` / `run_all.sh` are the v1 runner, checker and driver. `diag_weight_proof` is a read-only what-if diagnostic (`--diag`, not used for `results/`). `mutate_relax` holds the 12 aux-guard mutants. |
| `harness/v2/` | Harness for the 12-16 weight-proof rule. `build_variants` makes the `lmax3` (registers `backbone.Jd_3`) and `nonjd64` (one non-Jd parameter stored as float64) variants. `build_dcp_ckpt` remakes a checkpoint through fairchem's own train→inference conversion (`dcp.save` → `convert_train_checkpoint_to_inference_checkpoint`), which leaves OmegaConf nodes in the config fields. `dcp_types` walks the node types that conversion produces on a toy state. `run_case2` adds `--preseal` / `--post` / `--bound` and the new cases. `check_cases2` holds the current expectations for all 27 cases. `run_all2.sh` is the driver used for `results/`. `mutate_relax2` holds the 57 mutants of the 12-16 guards. |
| `harness/fairchem_configs_2.21.0/` | Three YAML files from `facebookresearch/fairchem` at tag `fairchem_core-2.21.0`, unchanged except for the `.txt` suffix (MIT licence, © Meta): `configs/uma/training_release/backbone/K4L2.yaml` (sha256 `d09735a5…`), `configs/uma/training_release/tasks/uma_conserving_stress.yaml` (`e5cc5afc…`), `configs/uma/training_release/element_refs/uma_v1_hof_lin_refs.yaml` (`e89e1abb…`). `build_synth_ckpt --cfgdir` reads them. |
| `results/harness_run_2026_12_16.txt` | The run for this request: the first line is the tool sha256 prefix, then one line per case (rc, made, package restored, number of conflicts, bound / pre-seal outcome, error). |
| `results/harness_check_2026_12_16.txt` | `check_cases2` output: 27/27 pass, then the sha256 prefixes of the two package aux files after the run (`b4059c45be246dcb` · `f431b4f95162bdc6` = the pinned, unmodified files). |
| `results/cases/<case>.json` | Each case's full result (conflict texts, evidence, `torch.load` trace, pre-seal record, traceback where one occurred). Paths are replaced by placeholders. |
| `kgy_probe/` | Check-only probe the user ran on kgy (CPU, types only, no values), and its output with the shell prompt line removed. |

## Placeholders

Paths in scripts and results are replaced: `@U1@` = v1 harness directory, `@U2@` = v2 harness directory,
`@VENV@` = venv root, `@CFGDIR@` = the config directory (`harness/fairchem_configs_2.21.0` without the suffixes),
`@SCRATCH@` = the parent scratch directory, `@REPO@` = the repository checkout. `mutate_relax2` finds the v1
directory as `<parent of @U2@>/umafix`, so put the two harness directories side by side as `umafix/` and `umafix2/`.

## Setup we used

- Linux, CPU only, run as root in a cloud container.
- Python 3.11.18 venv: torch 2.8.0+cpu, fairchem-core 2.21.0, omegaconf 2.3.1, hydra-core 1.3.8, e3nn 0.6.0,
  torchtnt 0.2.4, huggingface-hub 2.7.0, ase 3.29.0, numpy 2.4.6.
- Use a dedicated venv. Some cases temporarily change files inside the installed fairchem package (aux tamper,
  symlinks, a checkpoint inside the package). Each case undoes this in `finally` and re-checks it
  (`pkg_restored` in each result). Run one case at a time and never run two harness runs in parallel on the same venv.

## Building the synthetic checkpoints

1. `build_synth_ckpt.py --cfgdir @CFGDIR@ --size small --out @U1@/ckpt/small/uma-s-1p1.pt` (seed 7 by default).
   Same classes as K4L2 with smaller channels / experts / layers, lmax = mmax = 2, the overrides of
   `uma_sm_conserve_finetune.yaml` (max_neighbors 300, stress, conserving, moe pytorch), and `ema_state_dict` from `AveragedModel` (keys `module.*` plus `n_averaged`). The parameters are
   perturbed so that EMA ≠ raw.
2. `mk_jd32_variant.py <small> @U1@/ckpt/small_jd32/uma-s-1p1.pt` (also used as the second checkpoint).
3. `build_variants.py lmax3 --out @U2@/ckpt/lmax3/uma-s-1p1.pt` and
   `build_variants.py nonjd64 --src <small> --out @U2@/ckpt/nonjd64/uma-s-1p1.pt`.
4. `build_dcp_ckpt.py <small> @U2@/ckpt/omegacfg/uma-s-1p1.pt`. It checks that both weight tables stay byte-identical.
   The result has OmegaConf nodes model_config 2 and tasks_config 1, the same counts the kgy probe found in the real file.

## Running

```sh
C="a_jd_outside,aux_sha_mismatch,b_pkg_other,bound_positive_preseal,c_ckpt_in_pkg,d2_aux_swap_between,d3_wigner_tamper,d_aux_tamper,e_second_ckpt,ema_model_ambiguity,f1_sym_out_to_pkg_other,f1b_sym_out_to_pkg_jd,f2_pkg_jd_to_out,g_raw_open_other_pt,jd3,jd_bind_jd32,jd_ulp_bind,jd_ulp_preseal,lookalike,nonjd64,nonjd_upcast_preseal,noquat,omegacfg_preseal,plain_dict_top,positive,positive_preseal,version_other"
bash @U2@/run_all2.sh gl_f7b5 @REPO@/tools/wad "$C"
python3 @U2@/check_cases2.py @U2@/runs/gl_f7b5
```

Each case gets a fresh work directory, a fake HOME holding that case's checkpoint in a fake HF cache, `env -i`,
`HF_HUB_OFFLINE=1`, and `python -I`. Each case calls `relax_uma_d3.make_calc("uma", "cpu", "none")` from the
tools directory, which goes through the real `pretrained_mlip.get_predict_unit("uma-s-1p1")`.
`--preseal` then runs one real prediction on a 2-atom Li cell and calls `verify_calc_active_weights` (the pre-seal check).

## The 27 cases

| Group | Cases | What is injected |
|---|---|---|
| Positives | `positive`, `positive_preseal`, `bound_positive_preseal`, `noquat` | none · plus pre-seal · through `gb_theta_uma.make_calc_bound` · `use_quaternion_wigner=False`, where only `Jd.pt` is read |
| Package aux files | `aux_sha_mismatch`, `d_aux_tamper`, `d3_wigner_tamper`, `d2_aux_swap_between` | `Jd.pt` rewritten before the load (valid, but ≠ pin) · bytes changed while the load is in flight (Jd / wigner) · `Jd.pt` swapped between the two loader reads |
| Other files | `a_jd_outside`, `b_pkg_other`, `e_second_ckpt`, `g_raw_open_other_pt`, `c_ckpt_in_pkg` | a copy of `Jd.pt` outside the package · another `.pt` inside the package · a second checkpoint · a raw `open()` of another `.pt` · the checkpoint blob placed inside the package |
| Symlinks | `f1_sym_out_to_pkg_other`, `f1b_sym_out_to_pkg_jd`, `f2_pkg_jd_to_out` | outside link → other package file · outside link → the pinned `Jd.pt` (documented, **not** a refusal: real path = the allowed file) · package `Jd.pt` replaced by a link to an outside copy |
| Container class | `lookalike`, `plain_dict_top` | a same-named dataclass from another module · the top level turned into a plain dict (amendment 1, B6) |
| Version | `version_other` | `fairchem.core.__version__` = 2.20.0 |
| Jd rule | `jd_bind_jd32`, `jd_ulp_bind`, `jd_ulp_preseal`, `jd3`, `nonjd64`, `nonjd_upcast_preseal` | checkpoint Jd float32 · one float32 ulp on live `Jd_1` at bind · the same at pre-seal · `Jd_3` present · a non-Jd float64 parameter · a non-Jd parameter upcast at pre-seal |
| Config | `omegacfg_preseal` | the checkpoint made through fairchem's own conversion (OmegaConf nodes) |
| EMA | `ema_model_ambiguity` | the loader also reads one `model_state_dict` entry while EMA is applied |

`check_cases2` asserts each negative's own refusal text, not only that a refusal happened. It also requires that no
refusal text carries an absolute path, and that `pkg_restored` is true.

## About `plain_dict_top` (B6)

The harness swaps the loaded `MLIPInferenceCheckpoint` for a plain dict at the `torch.load` level. The traceback in
`results/cases/plain_dict_top.json` ends in fairchem's own code:
`units/mlip_unit/predict.py` line 134, in `MLIPPredictUnit.__init__` (`checkpoint.model_config`). That line runs right
after `torch.load` and before the model is built. The type named in the message, `_TrackedCkptDict`, is our tool's
read-tracking dict, which the tool hands to the loader during the binding window. A plain dict would fail on the
same attribute access. The question for the reviewers is whether this is the only route and whether production can
reach the dict path at all.

## Limits (what this evidence does not show)

- CPU only. The CUDA path (GPU wigner kernels, `umas_fast_gpu`) is not exercised. It might `torch.load` other files,
  which would be refused, not silently accepted. GPU float64→float32 cast equality is not shown either (a difference
  refuses at pre-seal).
- Synthetic checkpoints only. The real `uma-s-1p1` bytes are not here and this code has not bound the real file. The real
  top-level type, key counts and dtypes come from the kgy probes (12-15 and 12-16). They are recorded in the request.
- The mutants were run at the implementation record (tool sha `a34b7dbc…`). The current file differs only in its
  docstring. All 12 v1 and 57 v2 mutant sites still occur exactly once in it (checked with `mutate_relax2 --dry` and a
  count for v1). The mutants were not rerun.
- The probe prints types only, never values.
