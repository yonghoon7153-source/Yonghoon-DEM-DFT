# Wave 1D (`lab20261014` + `Mach 0.0025`) — `ibb` 10-Arm Full Qualification Results & Bit-Identical Evidence

> ⚠ **옛 접촉 규칙의 숫자 (표지 2026-12-28)** — 이 폴더의 숫자는 알갱이 사이의 틈을 재지 않는 옛 접촉 규칙으로 누른 침대에서 나왔다.  그 규칙에서는 알갱이가 이웃에 닿기 전에 멈춰 가짜 틈이 남고, 답이 격자를 따라 움직인다 (작은 침대에서 확인 · `docs/data/suyoung_3d_gap_only_20261228/README.md` · 원장 `SELF-262` · `SELF-263`).  판정과 숫자는 그대로 두되 전극의 값으로 쓰지 않는다.  새 규칙의 값은 `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 의 계산에서 낸다.

- **Code Commit**: `68cfd752a228b4c84f6389febc3bd2770dc7a327` (`scripts/suyoung_3d_wave1d.py` / `scripts/suyoung_3d_am_benchmark.py`)
- **Density Generation**: `lab20261014` (`AM 4.85 / SE 1.64 g/cm³`, **랩 표준값 · 진밀도 미확인**; `16` AM + `2,555` SE `42.51 vol%`, `20×20×18 µm`)
- **Cluster Jobs**:
  - `w1d_pre` (`398548`): CPU `48/48 PASS`, Wave 1C `9/9` `.json+.npz` `VERIFY_WAVE1C_ARM PASS`, CUDA `ti.atomic_add` fp32 1-ULP characterization (`max_abs <= 6.26e-7`, raw receipts in `bitcheck_evidence/cuda_*.json`).
  - `w1d_bit3` (`398631`, `02:31`, `cpu_max_num_threads=1`): **`bit_identical = true`** (`old_npz_sha256 == new_npz_sha256 == f4245bdd781884151b130b1c89d5db65df798ea27a3a8b884c66e7792b6099c9`, `receipt_diff_keys = []`, `new_has_dens_gen_key = false`, `U10_AM_3WAY_PASS` — files: `bit_identical_proof.json`, `env_ibb_wave1d.json`, `u10_unit_cuda.json`, `bitcheck_evidence/cpu1t_*.json`).
  - `w1d_full` (`398632`, `4× RTX 3090`, wall `3h 40m 43s`): **`STATUS = PARTIAL_FAILED`** (`6/10` formally verified `AM_3WAY_PASS`, `4/10` formally `AM_3WAY_INCOMPLETE` strictly on 1-substep grazing unload recontact `rc_cnt = 1`, `rc_max = 0.000100–0.000101 GPa` vs `0.000100 GPa` threshold; `nf = 0` on `10/10`, `u4_neg = 0` on `10/10`, `stabilization_complete = True` on `10/10`).
- **Source archive SHA-256**: `6584bb0d7a88e92e45ce5a3ef59bf6762cc02672d4566d56344e45360d83e7ff` (`wave1d_68cfd752a_ibb_jsons.tgz`)

---

## 1. All 10 Arms Summary (`10/10` `nf = 0`, `det = True`, `stab = True`, `percL = True`)

| Arm | Formal Status | `rc_cnt / rc_max (GPa)` | `p_top / p_bot` (GPa) | `FB` | `phi_load` | `phi_ul` | `spr (%)` | `f_am_top` | `KE_AM/W (tgt)` | `tau2_load` | `percU / tau2_ul` | Wall (s) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `w1d_m3_mu25_v0025_s101` | `AM_3WAY_INCOMPLETE` | `1 / 0.000100` | `0.3068 / 0.2791` | `9.03%` | `0.7162` | `0.5925` | `20.56` | `0.6736` | `0.002068` | `10.081` | `False / —` | `2,912` |
| `w1d_m3_mu25_v00125_s101` | `AM_3WAY_INCOMPLETE` | `1 / 0.000101` | `0.3008 / 0.2999` | `0.29%` | `0.7197` | `0.5484` | `30.74` | `0.6867` | `0.000838` | `8.679` | `False / —` | `6,650` |
| `w1d_m3_mu00_v0025_s101` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3036 / 0.2725` | `10.26%` | `0.7276` | `0.5911` | `22.81` | `0.6584` | `0.004110` | `7.953` | `False / —` | `3,131` |
| `w1d_m3_mu00_v00125_s101` | `AM_3WAY_INCOMPLETE` | `1 / 0.000100` | `0.3010 / 0.3006` | `0.14%` | `0.7303` | `0.5423` | `34.16` | `0.6415` | `0.001263` | `7.481` | `False / —` | `7,092` |
| `w1d_m3_mu00_v005_s101` | `AM_3WAY_INCOMPLETE` | `1 / 0.000101` | `0.3091 / 0.3145` | `1.76%` | `0.7270` | `0.6211` | `16.82` | `0.6404` | `0.012079` | `8.712` | `False / —` | `1,537` |
| `w1d_m3_mu25_v0025_6c_sh05` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3086 / 0.2808` | `9.02%` | `0.7108` | `0.5900` | `20.17` | `0.6794` | `0.001961` | `9.576` | `False / —` | `2,917` |
| `w1d_m3_mu25_v0025_8c` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3013 / 0.3125` | `3.75%` | `0.7292` | `0.6634` | **`10.01`** | `0.7679` | `0.004312` | `7.320` | **`True / 363.09`** | `8,394` |
| `w1d_m3_mu25_v0025_8c_sh05` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3007 / 0.3101` | `3.10%` | `0.7342` | `0.6673` | **`10.13`** | `0.7759` | `0.003930` | `6.997` | **`True / 165.29`** | `8,754` |
| `w1d_m3_mu25_v0025_s202` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3189 / 0.3131` | `1.80%` | `0.7048` | `0.5782` | `21.42` | `0.5517` | `0.002613` | `11.750` | `False / —` | `3,006` |
| `w1d_m3_mu25_v0025_s303` | **`AM_3WAY_PASS`** | `0 / 0.0` | `0.3068 / 0.2687` | `12.42%` | `0.6952` | `0.5855` | `18.34` | `0.6047` | `0.004865` | `14.044` | `False / —` | `2,842` |

---

## 2. Preregistered Evaluators (`evals/eval_w1d_*.json`, untouched `68cfd752a` code) & Key Diagnostics

- **Evaluator Schema Bug Disclosed (`W1D-EVAL-P2`)**: `scripts/suyoung_3d_wave1d.py:273` reads top-level `arm.get("voxel_downsample")` instead of `arm["voxel_load"].get("downsample_used")` (which is `1` on `10/10` arms). Evaluator code was NOT retroactively edited; raw outputs are archived verbatim in `evals/`.
- **Formal vs Underlying Scientific Verdicts (unchanged C3 thresholds)**:
  1. **QS Primary (`μ=0.25`, `v0025` vs `v00125`)**: Target-load mechanical metrics ALL pass (`d_phi = 0.00348 < 0.01`, `d_fam = 0.0131 < 0.05`, `p_bot` parity `6.93% < 10%`, `KE_AM/W = 0.00207 → 0.00084 << 0.01`, `2.47×`, `p = 1.303`), **transport `SCIENTIFIC_HOLD`** (`rel_tau2 = 16.16% >= 5%`) + 1-substep `0.000100–0.000101 GPa` unload recontact.
  2. **QS Control (`μ=0.0`, 3-point velocity ladder `v005 → v0025 → v00125`)**: `KE_AM/W` at target drops `0.01208 (>= 0.01 FAIL) → 0.00411 (2.94×, p = 1.555) → 0.00126 (3.25×, p = 1.702, non_inertial_sliding_mixed = False)`, proving `Mach 0.005` was still inertial while `Mach 0.0025` enters the quasistatic regime; `v0025→v00125` mechanical `d_phi = 0.00269 < 0.01`, `d_fam = 0.0169 < 0.05`, transport `rel_tau2 = 6.31% >= 5%` (`SCIENTIFIC_HOLD`).
  3. **Grid & Shift (`6c` vs `8c`, `6c_sh05`, `8c_sh05`)**:
     - `6c → 8c`: `SCIENTIFIC_HOLD` (`d_phi = 0.0130 >= 0.01`, `d_fam = 0.0943 >= 0.05`, `rel_tau2 = 37.72% >= 10%`, `p_bot` mismatch `11.15% >= 10%`).
     - `6c` shift (`sh05 - base`): `shift_dh_over_dx = +0.5008`, `shift_dz_after_load_over_dx = +1.0008` (`classified_as_6c_grid_limit_hold = True`, `d_phi = 0.00540`, `rel_tau2 = 5.015%`).
     - **`8c` shift diagnostic (`8c_sh05 - 8c`)**: **`d_phi = 0.00495 < 0.005`, `d_fam = 0.0080 < 0.05`, `rel_tau2 = 4.412% < 5%` (`passes_shift_0p005 = True`, BOTH `AM_3WAY_PASS`)**!
  4. **3-Seed (`s101 / s202 / s303`, `6c`, `μ=0.25`, `v0025`)**: `phi_load = [0.7162, 0.7048, 0.6952]` (`CV = 1.50%`), `phi_ul = [0.5925, 0.5782, 0.5855]` (`CV = 1.22%`), `tau2_load = [10.08, 11.75, 14.04]` (`trans_hold = []`), `p_bot` parity `11.3% / 14.8% >= 10%`.
  5. **Unload Springback & Percolation Resolution Effect (Major Finding)**:
     - At `6c`, springback grows as unload slows (`μ=0.0`: `16.8% → 22.8% → 34.2%`; `μ=0.25`: `20.6% → 30.7%`), breaking post-unload SE percolation on **`8/8` `6c` arms** (`percU = False`).
     - At **`8c`**, springback drops by half (**`10.01% / 10.13%`**), `phi_ul` jumps `0.593 → 0.663–0.667`, and **post-unload SE percolation is restored (`percU = True` on `2/2` `8c` arms**, `tau2_ul = 363 / 165`, near threshold under cohesionless `W_ad = 0`).
  6. **Cross-check vs `req03_se3p` (`398363`, 400 MPa)**: **`w1d_full` had ZERO hold-pressure growth and ZERO nonfinite blowups (`nf = 0` on `10/10`)**, confirming the `req03_se3p` `400 MPa` blowup was specific to `K=8` high-pressure pure-SE compaction (`c3p_frac = 44.24%`), NOT `300 MPa` 12-field composite Wave 1D.

## 1저자 판정 (12-08 · 본 세션 기록)

- 1저자 12-08 *"ㄱㄱ"* (권고대로) = **Wave 1D 는 등록된 평가기 출력대로 `TECH_ERROR` 로 기록한다** — 평가 JSON 다섯 (`evals/eval_w1d_*.json`) 모두 `outcome_class: "TECH_ERROR"` · 기술 사유 둘 = 칸 이름 결함 (원장 `W1DE-P201` · 모든 팔) + 탈압 재접촉으로 `AM_3WAY_INCOMPLETE` 인 팔 (평가마다 하나 이상).  위 agy 읽기 (`SCIENTIFIC_HOLD`) 는 Antigravity 의 읽기로 남긴다 · `wave1d_run_status.json` 의 `eval_tech_fail 0` 은 평가 파일과 어긋난 채로 둔다 (소급 수정 없음).
- 완결 6 팔 (`AM_3WAY_PASS`) 의 값 = 개발 자료로 남긴다 (판정에 쓰지 않음).  판정 창 · 문턱은 옮기지 않는다.
- 다음 = Wave 1E 등록 초안 (평가기 칸 이름 고침 · 재접촉 경계 규칙을 결과 전에 정함 · 촘촘한 격자 기준 · 시험 먼저).  재접촉 규칙은 Wave 1D 결과를 본 뒤 정하는 것이므로 Wave 1E 새 실행에만 쓰고 Wave 1D 재판정에는 쓰지 않는다.
