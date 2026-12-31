# Independent Blind Review Evidence — Letter HH (Zn–I₂ Separator Binder, Amendment 10 Reading Tools)

- **Repository:** `Yonghoon-DEM-DFT` (`claude/friendly-meitner-lldvar`)
- **Baseline commit:** `ab581c92c4cbfdcee0af699906777f5953cd2679`
- **Verdict:** `four units: conditional GO · PVDF against PAA: NO-GO · iodine: NO-GO · maps: NO-GO`
- **Blindness & safety:** `kb/reviews/`, `db/raw/zn_step3b_*`, and `db/raw/zn_step2g_*` were physically excluded from the isolated archive checkout. Zero ORCA runs, zero job submissions, zero repository modifications.

## Contents

- `agy_HH_reply_zn_binder_am10_2027_01_01.md` — Full standalone review reply (verdicts, P0–P2 findings, verified defenses, Q1–Q9).
- `baseline_info.json` — Commit pin, blindness attestation, verdicts, and SHA-256 hashes of all 26 reviewed targets.
- `scripts/audit_hh1.py` & `outputs/audit_hh1.txt` — 61 red-team probes on `zn_rules`, `zn_funnel`, `zn_chain`, `zn_bind`, `zn_rank`, `shortlist_check`, `zn_again`, `zn_strip`, `zn_orca`, `reading_fixes`, and `day_page.sh`.
- `scripts/audit_hh2.py` & `outputs/audit_hh2.txt` — 21 red-team probes on `zn_iodine`, `zn_esp`, and `zn_draw`.
- `scripts/recompute_q3.py` & `outputs/recompute_q3.txt` — 100% independent raw ORCA/XYZ/FUNNEL/HTML/ZIP recomputation of both Section 3 readings (`zn_step2_chain_reading_2026_12_31.json`, `docs/collab/zn_day05_2026_12_31.html`, and `zn_step3a_reading_2026_12_31.json`).
- `scripts/audit_hh4.py`, `outputs/audit_hh4.txt`, & `outputs/audit_hh4_summary.json` — Page-maker (`chain_page`, `order_page`, `esp_page`, `iodine_page`, `strip_page`), `zn_pack`, `day_page.sh`, Q7 wording sweep, and 14-scenario Q8 rendered UX audit.
- `outputs/selftests_summary.txt` — Official `--selftest` results on the shadow tree.
- `SHA256SUMS` — SHA-256 checksums of all files in this archive.

## Reproducing Locally

With a clean checkout of `ab581c92c` at `<REPO>`, a shadow copy built via `python3 tools/zn/lines/reading_fixes.py shadow <SHADOW>`, and Python 3.12 with `numpy`, `scipy`, and `matplotlib`:

```bash
export HH_REPO=<REPO>
export HH_SHADOW=<SHADOW>
export HH_OUT=<EMPTY_WORK_DIR>
python3 scripts/audit_hh1.py
python3 scripts/audit_hh2.py
python3 scripts/recompute_q3.py
python3 scripts/audit_hh4.py
```
