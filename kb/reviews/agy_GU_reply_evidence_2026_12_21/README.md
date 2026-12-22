# agy Independent Blind Review Evidence — Letter GU (`7c8400ae7`)

Contents:
- `agy_GU_reply_dem03_gt_fix_bundle_2026_12_21.md`: Complete review reply (M6 verdicts, P0-P3 findings, short answers to P1-P4).
- `pins/`: Independent verification of all 17 file SHA-256 hashes, 11 block bash-fence fingerprints, precheck fence byte-equality (`899dd027ce9b9245`), and empty `bd8e7d0cf..7c8400ae7` diffs on declared-unchanged files.
- `gua/`: Stage-2 collection v2 (`b940f561ac8b974b`) + push block (`b0903319a929267e`) test outputs (`602/602`, `79/79`) and adversarial probes (`P1` push split, `P2` `flines`/`gbv`/exclusions + E2E `.EXIT` newline bypass, `P3` U1, `P4` V1/V4/V8).
- `gub/`: θ `§4` (`2f4e2bc8dea73e93`) + `§4-1` (`c0e6cc973a3afdec`) + `§5` (`86ec08ab97ef187c`) + GU-C parity test output (`491/491`), AST & behavioral parity audit, deep `flines` & `.json` `viewcmd` probes, `P1` push-split probes, `P3` U4 card-pair probes, and full E2E chain (`4a09b2d70` -> `§4` -> `§4-1` -> `§5` + real `gb_theta_uma.py v1-judge`).
- `guc/`: θ `§2` (`801c2c20fc9261da`), V6 (`reg`/`gq` 72 DAC-enforced cases), V7 (`theta_v1_kgy_pins.py` 81/81 + `VOID_RUNS`/`_const`/`GK_PINS_REL` probes), V9/V11 (`h64`, `nocasematch`, `pipefail`, `run.pid` FIFO), precheck (`74/74` + `55/55` mutants), preserve/submit suites (`16/16`, `168/168`), and GS/GT/GU pin-region & wording audit.
- `SHA256SUMS`: SHA-256 checksums for every file in this archive (`sha256sum -c --strict --quiet SHA256SUMS`).

All probes ran offline in an isolated read-only checkout at `7c8400ae7` using RFC test addresses only (`192.0.2.x`, `2001:db8::/32`, `example.invalid`). Zero jobs submitted, zero production UMA/DFT runs, zero repository changes, zero separation-work values.
