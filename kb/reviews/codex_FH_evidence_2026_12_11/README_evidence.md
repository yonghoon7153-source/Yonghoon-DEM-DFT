# FH evidence · local synthetic checks

Use a checkout of `yonghoon7153-source/Yonghoon-DEM-DFT` at `07ba98dae4cc6b41a3f05adcca3167122cb9fc6e`. The FH request is present at `c82d967d3655c6f85d5c3c135d7f2231fc5e1ab6`. The reviewed code and card are identical at those two commits. Python with ASE, NumPy, and SciPy is needed. Run from the extracted evidence directory, with REPO set to the pinned source directory. Keep JSON output UTF-8. No production calculator or MP access is required.

```sh
export PYTHONUTF8=1
python replay_fe.py "$REPO" --out replay_check.json
python fh_seal_checks.py --source "$REPO" --output seal_check.json
python fh_gap_probes.py "$REPO" --output gap_check.json
python fh_g1_probes.py "$REPO" > g1_check.json
python fh_plan.py "$REPO" --out plan_check.json
```

The source of the original FE inputs is `kb/reviews/codex_FE_evidence_2026_12_11/review_probes.py.txt` in that checkout. `verification.json` records the source pins and suite results. `q6_mutation.json` is the measured result of disabling the registered Q6 branch in an isolated copy. Files beginning `fh_` and their result JSON are independent follow-up checks. Generated energies, force errors, labels, and element names in these cases describe synthetic fixtures. The ZIP includes no trajectories, production results, external source tree or machine logs. Check the enclosed `SHA256SUMS` after extraction.
