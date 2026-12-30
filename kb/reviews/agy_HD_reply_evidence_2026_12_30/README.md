# Independent Blind Review Evidence Pack — Letter HD (`b97844783`)

- **Baseline commit:** `b978447833828d50dc5174eb3e6c2c4f91911793` (`yonghoon7153-source/Yonghoon-DEM-DFT`, branch `claude/friendly-meitner-lldvar`)
- **Blindness & safety:** `db/raw/` was excluded from the isolated checkout; zero binder exchange or iodine binding energies were computed or printed; zero unauthorized files in `kb/reviews/` were opened; zero DFT/xTB/MLIP jobs were run.
- **Literature transparency:** All 24 cited paper audits checked repository `litdb/papers/*.md` digest notes (not original publisher PDFs).

## Reproducing scripts
From the top of a checkout at `b97844783` (Python 3 + NumPy/SciPy):
```bash
REPO_ROOT=. python3 -B scripts/audit_q1_q3_thermo.py
REPO_ROOT=. python3 -B scripts/audit_q2_chain_noise.py
REPO_ROOT=. python3 -B scripts/audit_q4_q7_sas_step4.py
REPO_ROOT=. python3 -B scripts/audit_q5_q6_q8.py
REPO_ROOT=. python3 -B scripts/audit_q5_correlated_miss.py
REPO_ROOT=. python3 -B scripts/probe_tools_adversarial.py
REPO_ROOT=. LIT_ROOT=./litdb/papers python3 -B scripts/probe_lit_audit.py
```
Verify archive integrity with `sha256sum -c --strict SHA256SUMS`.
