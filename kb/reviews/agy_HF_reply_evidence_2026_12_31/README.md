# Independent Blind Review Evidence Pack — Letter HF (`7f405becf`)

- **Baseline commit:** `7f405becf6950106249a529f33aaef05f2c2f258` (`yonghoon7153-source/Yonghoon-DEM-DFT`, branch `claude/friendly-meitner-lldvar`)
- **Blindness & safety:** Zero files in `kb/reviews/` were opened; zero ORCA/DFT/xTB/MLIP jobs were run; zero repository files were modified.
- **Literature transparency:** All repo paper audits inspected `litdb/papers/*.md` digest notes (not original publisher PDFs), supplemented by web/abstract metadata where explicitly tagged.

## Reproducing scripts
From a checkout at `7f405becf` (Python 3 + NumPy/SciPy):
```bash
REPO_ROOT=. OUT_DIR=/tmp/hf_out python3 -B scripts/audit_hf_q1_q4_q6.py
REPO_ROOT=. OUT_DIR=/tmp/hf_out python3 -B scripts/audit_hf_starts_171.py
REPO_ROOT=. python3 -B scripts/audit_hf_extra_checks.py
REPO_ROOT=. WORK_DIR=/tmp/hf_adv python3 -B scripts/probe_hf_red_orca_adv.py
REPO_ROOT=. python3 -B scripts/inspect_set.py
REPO_ROOT=. python3 -B scripts/inspect_geoms.py
REPO_ROOT=. python3 -B scripts/probe_hf_lit_audit.py
REPO_ROOT=. python3 -B scripts/probe_hf_lit_claims.py
```
Verify archive integrity with `sha256sum -c --strict SHA256SUMS`.
