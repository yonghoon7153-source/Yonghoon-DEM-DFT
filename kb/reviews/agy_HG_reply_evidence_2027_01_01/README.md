# Independent Blind Review Evidence Pack — Letter HG (`ab581c92c`)

- **Baseline commit:** `ab581c92c4cbfdcee0af699906777f5953cd2679` (`Yonghoon-DEM-DFT`, branch `claude/friendly-meitner-lldvar`)
- **Blindness & safety:** Both `db/raw/` and `kb/reviews/` were excluded from the isolated checkout; zero raw `sib_reduction*` energies were opened or printed; zero ORCA jobs were run; zero repository files were modified.

## Reproducing scripts
From a checkout at `ab581c92c` (Python 3 + NumPy/SciPy):
```bash
python3 -B tools/sib/red_read.py --selftest
python3 -B tools/sib/test_red_read.py

REPO_ROOT=. OUT_DIR=/tmp/hg_out WORK_DIR=/tmp/hg_work python3 -B scripts/probe_hg_rules_and_math.py
REPO_ROOT=. OUT_DIR=/tmp/hg_out WORK_DIR=/tmp/hg_work python3 -B scripts/probe_hg_missing_data.py
REPO_ROOT=. OUT_DIR=/tmp/hg_out WORK_DIR=/tmp/hg_work python3 -B scripts/probe_hg_ring_ts.py
REPO_ROOT=. OUT_DIR=/tmp/hg_out WORK_DIR=/tmp/hg_work python3 -B scripts/probe_hg_blinding.py
REPO_ROOT=. OUT_DIR=/tmp/hg_out WORK_DIR=/tmp/hg_work python3 -B scripts/probe_hg_adversarial.py
```
Verify archive integrity with `sha256sum -c --strict SHA256SUMS`.
