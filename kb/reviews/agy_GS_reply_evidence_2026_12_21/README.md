# agy GS Independent Review Evidence Bundle (commit `4a09b2d70`)

- **Target repository / branch / commit**: `yonghoon7153-source/Yonghoon-DEM-DFT` · `claude/evac-2026-12-16` · `4a09b2d70f9667a23e5d5ff4ae57604d3714286f`
- **Environment**: Linux/WSL (x86_64), Python 3.12.3, GNU bash 5.2.21(1)-release, read-only isolated checkout.
- **Hygiene**: RFC documentation/test addresses ONLY (`192.0.2.x`, `2001:db8::/32`, `example.invalid`); zero real addresses/hostnames/accounts, zero separation-work numerical values, zero repository modifications, zero cluster/workstation jobs submitted.

## Layout
- `agy_GS_reply_dem03_gr_fix_bundle_2026_12_21.md` — full Markdown review reply (M6 verdicts, P0–P3 findings, P1–P3 & §3 boundary-list answers).
- `pins/` — file & bash-fence SHA-256 verification script and output (`4a09b2d70` vs `d29905e33`).
- `gs0/` — GS-0 runner `smi_read`, `UTIL_MAX=100`, precheck, and runner P2-2 probe scripts, JSON outputs, and baseline suite logs.
- `gsa/` — GS-A Stage-2 collection v2 E2E silent-push reproductions (`BRK`, `IFS`, Markdown links, `CTL`, HTML5/CommonMark, `EMS`+`TAG`, `+w` mutant witness), verified fix counterfactuals, and baseline suite output (`283/283`).
- `gsb/` — GS-B θ `§2`/`§4`/`§5` & pins generator probes (`lnk` crossing-span, `cm` 2k title cap, per-line prefilter, bracketed links/short comments, scaling, `IFS`, `VOID`, `pins.py`, E2E push & `v1-judge`, `UTIL_MAX=100`, verified fixes, and θ `§4` `BRK` cross-check).
- `SHA256SUMS` — SHA-256 manifest for every file in this archive (`sha256sum -c --strict SHA256SUMS`).

## Verify Integrity
```sh
unzip agy_GS_evidence_2026_12_21.zip -d gs_ev_check && cd gs_ev_check && sha256sum -c --strict SHA256SUMS
```
