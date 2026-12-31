# Independent Blind Review Evidence Pack — Letter HE (`eb3690640`)

- **Baseline commit:** `eb3690640cbe9e03f5fb667e866f60e24bbbc469` (`yonghoon7153-source/Yonghoon-DEM-DFT`, branch `claude/friendly-meitner-lldvar`)
- **Blindness & safety:** Only `kb/reviews/claude_HE_repro_2026_12_30/` was opened under `kb/reviews/`; zero DFT/MLIP jobs were run; zero repository files were modified.
- **Literature transparency:** All repo paper audits inspected `litdb/papers/*.md` digest notes (not original publisher PDFs), supplemented by web/abstract metadata where explicitly tagged.

## Reproducing scripts
From a checkout at `eb3690640` (Python 3 + NumPy/SciPy):
```bash
# First run the 3 official replays into a directory $BASE_DIR:
python3 -B tools/cascade/neutral_recalc.py read --values db/raw/cascade_neutral_recalc_2026_12_28/values.json --json "$BASE_DIR/out.json"
python3 -B kb/reviews/claude_HE_repro_2026_12_30/own.py . "$BASE_DIR/own.json"
python3 -B kb/reviews/claude_HE_repro_2026_12_30/metal_part.py . "$BASE_DIR/part.json"

# Then run the independent audit scripts:
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_recompute.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_3a_site.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_3d_hull.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_q4_mp2020.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_code_adv.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_sentences.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_crosscheck.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_final_checks.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_lit_scan.py
REPO_ROOT=. BASE_DIR="$BASE_DIR" OUT_DIR=/tmp/he_out python3 -B scripts/probe_he_lit.py
```
Verify archive integrity with `sha256sum -c --strict SHA256SUMS`.
