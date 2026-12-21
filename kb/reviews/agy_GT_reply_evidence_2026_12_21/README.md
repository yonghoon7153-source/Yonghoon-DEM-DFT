# agy Independent Blind Review Evidence — Letter GT (`bd8e7d0cf`)

Contents:
- `agy_GT_reply_dem03_gs_fix_bundle_2026_12_21.md`: Complete review reply (M6 verdicts, P0-P3 findings, P1-P3 and §3 answers).
- `pins/`: Independent verification of all 14 file SHA-256 pins, 9 block bash-fence fingerprints, and empty `4a09b2d70..bd8e7d0cf` diff on all 9 declared-unchanged files.
- `gta/`: Stage-2 collection v2 (`7564d9a086718064`) test suite (`504/504`), GS closure probe (`36/36`), red-team bypass probes, clean-log false-positive probe, `rd.py proof` / `NAMEOK` / caller-shell probes, scaling probe, and 11/11 full E2E auto-push reproductions (sanitized to RFC test addresses `192.0.2.x`, `2001:db8::/32`, `example.invalid` only).
- `gtb1/`: θ `§4` (`f126e98aca496fec`) test suite (`422/422` under `unshare -Upf --map-current-user --mount-proc`), `RX`/`hz` deep probes, quadratic `CMT`/`HID` scaling probe, clean-log false-positive probe, and 16/16 full E2E `§4` `FET` auto-push reproductions + control `E2E_17` (sanitized to RFC test addresses only).
- `gtb2/`: θ `§2`/`§4 ①` S10 history/permission/glob/FIFO probes, precheck suite (`74/74` + `55/55` mutants), `theta_v1_kgy_pins.py` suite (`69/69` + S14 edge/JSON/regex probes), P3 pin-region byte-equality audit, and E2E 12-21 V1 collection (`§4`) + real `gb_theta_uma.py v1-judge` (`§5`) verification.
- `SHA256SUMS`: SHA-256 checksums for every file in this archive (`sha256sum -c --strict --quiet SHA256SUMS`).

All probes ran offline in an isolated read-only checkout at `bd8e7d0cf`. Zero jobs submitted, zero production UMA/DFT runs, zero repository changes, zero separation-work values.
