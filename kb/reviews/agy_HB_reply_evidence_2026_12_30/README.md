# Independent Blind Review Evidence Pack — Letter HB (`fc73cc0ab`)

- **Baseline commit:** `fc73cc0aba756de6e879b4c5315a4ab2e6ec2734` (`yonghoon7153-source/Yonghoon-DEM-DFT`, branch `claude/friendly-meitner-lldvar`)
- **Blindness & safety:** Only `kb/reviews/claude_HA_reconcile_cascade_metal_site_card_2026_12_29.md` and `kb/reviews/claude_HB_repro_2026_12_30/` were read under `kb/reviews/`; zero DFT/MLIP jobs were run; zero repository files were modified.
- **Literature transparency:** All literature checks inspected repository `litdb/papers/*.md` digest notes (not original publisher PDFs).

## Reproducing scripts
From the top of a checkout at `fc73cc0ab` (Python 3 + NumPy/SciPy):
```bash
REPO_ROOT=. python3 -B scripts/probe_hb_recompute.py
REPO_ROOT=. python3 -B scripts/probe_hb_refs.py
REPO_ROOT=. python3 -B scripts/probe_hb_details.py
REPO_ROOT=. python3 -B scripts/probe_hb_adversarial.py
REPO_ROOT=. python3 -B scripts/probe_hb_b5.py
REPO_ROOT=. python3 -B scripts/audit_q2_gauge_and_phonons.py
REPO_ROOT=. python3 -B scripts/audit_q3_choice_a.py
REPO_ROOT=. python3 -B scripts/audit_q3_choice_b.py
REPO_ROOT=. python3 -B scripts/audit_q3_choice_b_ti.py
REPO_ROOT=. python3 -B scripts/audit_q3_margins_and_q5_controls.py
REPO_ROOT=. python3 -B scripts/audit_diagnostics_extra.py
REPO_ROOT=. python3 -B scripts/verify_clean_numbers.py
```
Verify archive integrity with `sha256sum -c --strict SHA256SUMS`.
