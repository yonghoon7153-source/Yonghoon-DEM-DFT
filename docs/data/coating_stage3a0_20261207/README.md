# Coating Stage 3A-0 r3 (`W_ad = 0`) 40-Arm Baseline Results — `3A0_HOLD (G-E0, G-C, G-S)`

- **Date**: 2026-12-07 · **Registration**: `coating_stage3a0_r3_20261207` (`docs/reviews/coating_stage3a0_prereg_draft_20261206.md`, `sha256`: `4c6da8a92ecc067e484c6bd8c914aa8ad7b8c7289b3b2493cf7ce1142efdb9e1`)
- **Scope / Labels**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`
- **Machine / Runtime**: `hit2` (`--workers 10`, Python `3.14.4`, NumPy `2.5.5`, all 6 thread env vars = `1`, `wall_s = 3,105.05 s`)
- **Archive Integrity**:
  - `coat3a0_receipts.tgz` (`sha256`: `569b6b946a0ba8831cf2e67a8ed45a57047e386870f220b7d8e4dadd9934b9eb`, PC retrieved & matched, 0 `trace.csv`)
  - `coat3a0_log_tail60.txt` (`sha256`: `0717f0b5241997179bfd853858a8a4dc9c379ec5028f58e357a445f41640ded5`, matched)
  - `coat3a0_full.tgz` (`sha256`: `6856c5820c7c27a4a44887ad40ce9c7b7010a0e1842d7152b7dac1a908dcede3`, retained on `hit2`)
- **Official Verdict**: **`3A0_HOLD (G-E0, G-C, G-S)`** (5/8 gates PASS: `G-R`, `G-L`, `G-A`, `G-B`, `G-θ`; 3/8 HOLD: `G-E0`, `G-C`, `G-S`). Stage 3A-1/3A-2 (`W_ad > 0`) remains **LOCKED** pending 1st-author & Claude review.
- **Provenance Note**: Executed from verified standalone archive (`--allow-no-git`); `git_head_sha = null` in JSON, while all 7 pinned source files and all 7 driver/prereg SHA-256 hashes match the committed `agy/handoff-1207` files (`scripts/coating_mpm_stage3a.py` = `156143d9…`, `scripts/test_coating_mpm_stage3a.py` = `38c8abeb…`).
