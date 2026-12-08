# W_ad 23-run refinalize (`REFINALIZED_W23_02B`)

- **사후 규칙 바꿈 — 7C 브래킷 및 6C 강도비 (>2.0x) 판정 지표 열람 전 등록; 6C STATE_BONDS_AFTER_FORM 결합 수 (성형 파단 단조성과 직결) 및 S7C_plam30_B_s101_p95 일부 행은 진단 중 기열람 (단 W23-02b 는 pull_trace 중복만 대상으로 하며 6C 결합 수에 영향 없음)** · `POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_7C_BRACKET_AND_6C_RATIO_METRICS_OPENED_6C_BOND_COUNTS_AND_S7C_PLAM30_ROWS_PREVIEWED` · rule `W23-02b` (kinematic rel ≤ `1e-12`, other ≤ `1e-2` × curve |max|, kept = `first`)
- Amendment doc `registration.md` sha256 `3ae051e3fc1312289596370e8e2bb0485dfaab251c638163476b22715c377c2c`
- Source job `395821` · source dir `out_wad_followup_23run` · source status `FAILED_INCOMPLETE` · tree unchanged `True`
- LAMMPS runs in this mode: `0` · refinalized `20` · copied `3`
- Sensitivity (report only, not a verdict): categorical evaluation diffs `0` · max numeric rel diff `0.0011534025374857354`
# W_ad Follow-Up Pack Report (`REFINALIZED_W23_02B`)

- **Pack Version**: `wad_followup_23run_v8` · **Mode**: `REFINALIZE_PRESERVED` · **Label**: `DEVELOPMENT_DATA_ONLY`
- **Scope Flags**: `physics_result=False`, `stage3_go=False`, `three_dimensional_go=False`
- **Verified Arms**: `23/23` · **Timestamp (UTC)**: `2026-12-07T02:11:58+00:00`

## 1. TRACK_7C_BRIDGE (`{20, 25, 30, 35} MPa x 3 seeds`, unified `z_p95`)
- Verified: `12/12` · Strict `5 MPa` bracket qualified seeds: `0/3`
- 3-seed envelope (nominal MPa): `None`

| Seed | Status | Nominal Bracket (MPa) | Actual Bracket (MPa) | Half-Width (MPa, interval only) | Grey-Zone Pressures |
|---|---|---|---|---|---|
| `s101` | `UNBRACKETED_GREY_ZONE_ENDPOINT` | `None` | `None` | `None` | `[20.0]` |
| `s202` | `UNBRACKETED_GREY_ZONE_ENDPOINT` | `None` | `None` | `None` | `[20.0]` |
| `s303` | `WIDENED_BRACKET_DUE_TO_GREY_ZONE` | `[20.0, 30.0]` | `[19.343103, 29.158038]` | `5.0` | `[25.0]` |

## 2. TRACK_6C_MULTISEED (`s202/s303 x 4 named conditions`, same-seed pouch denominator)
- Verified: `8/8` · Historical `s101` (`43 vs 40 HOLD`, `4x/8x = 1.990141x < 2.0x`) preserved verbatim.

| Seed | Cond | Verified | `sigma_max` (MPa) | Ratio vs Same-Seed Pouch | `>2.0x` | `break_location` | `brk(comp/peel)` | `trunc` |
|---|---|---|---:|---:|---|---|---|---|
| `s202` | `pouch_1x` | `True` | `0.17742` | `1.0` | `None` | `mixed` | `0/0` | `False` |
| `s202` | `mold_1x` | `True` | `0.20349` | `1.146911` | `False` | `intralayer_VGCF` | `35/0` | `False` |
| `s202` | `mold_2x` | `True` | `0.54778` | `3.087489` | `True` | `intralayer_AgC` | `18/0` | `False` |
| `s202` | `mold_4x` | `True` | `0.60912` | `3.433202` | `True` | `intralayer_AgC` | `0/0` | `False` |
| `s303` | `pouch_1x` | `True` | `0.16257` | `1.0` | `None` | `mixed` | `0/0` | `False` |
| `s303` | `mold_1x` | `True` | `0.21094` | `1.297528` | `None` | `intralayer_VGCF` | `41/0` | `True` |
| `s303` | `mold_2x` | `True` | `0.20281` | `1.247472` | `False` | `intralayer_VGCF` | `19/0` | `False` |
| `s303` | `mold_4x` | `True` | `0.59693` | `3.671732` | `True` | `intralayer_AgC` | `0/0` | `False` |

## 3. TRACK_8B1_EXT (`EXPLORATORY_POST_STRUCTURAL_HOLD` · `prereg_b1_disposition = STRUCTURAL_HOLD_FINAL`)
- Verified: `3/3` (strictly isolated from Track 7C/6C; never reopens preregistered B1).

| Case ID | Verified | `gate_status` | `trunc` | `tau_max` / `T_eff_max` (MPa) | `G_45` / `G_II_excess` (J/m²) | `max|sig_zz|/tau_max` |
|---|---|---|---|---:|---:|---:|
| `S8_mix45_mold20_s101_v0p05_p95_ext` | `True` | `PASS` | `False` | `0.57813` | `0.103825` | `None` |
| `S8_mode2_freez_mold20_s202_v0p025_p95` | `True` | `PASS` | `False` | `0.94409` | `0.104804` | `0.0247` |
| `S8_mode2_freez_mold20_s303_v0p025_p95` | `True` | `PASS` | `False` | `0.99053` | `0.11742` | `0.0354` |
