# C3 tables checked with an independent solver (2026-12-28)

**Result: the two tables hold the numbers that the document's model and procedure give.** All 186 map runs × 3 cycles and all
444 truths were recomputed. No cell is outside the yardsticks (D 0.05 mV · capacities 1e-4 · compositions 1e-4).

## Largest differences (own − table)

| part | quantity | largest | where |
|---|---|---|---|
| map | Qc, Qd | 1.24e-5 | O1, f_w 1 |
| map | CE · CV share · M | 1.35e-5 · 8.6e-6 · 6.3e-6 | O1 f_w 1e-6 · O2 w 0.2 r_w 3 · O7 r_w 3 |
| map | x_slow · x_body | 2.3e-5 · 9.4e-6 | O1 f_w 0.01 · O1 f_w 1e-6 |
| map | end currents | 2e-8 C | |
| readout | D(2 h) · D(10 h) | 0.0076 · 0.0045 mV | G5 dis 0.5 R ½ x0 (rows with normal D_s: 0.0015 · 0.0012 mV) |
| readout | G_rem · G · at 3.57 V | 4.2e-6 · 8.6e-6 · 3.8e-6 / 1.1e-5 | D_s × 0.1 rows |
| readout | Qb · Qa | 5.4e-5 · 6.2e-5 | N4 two sizes, D_s × 0.1 (normal D_s: 1.2e-5) |
| readout | x_c · x_hold | 2.6e-5 · 2.5e-6 | D_s × 0.1 rows · N2/N3 r_w 10 |
| readout | V1, V2, V10 | 0.034 mV | D_s × 0.1, SOC 0.8 |
| readout | total protocol time | 38 s of 6e5 s | N4 two sizes, D_s × 0.1 (median 0.2 s) |

The 72 threshold intervals r05/r50/r95 and f05/f50/f95 are the same from the table's M and from mine (`results_intervals.csv`).

## Which side carries the small offset: the table, and only through its radial grid

- My two engines (spectral radius + exact convolution in time; finite elements + scipy Radau) agree to 1e-9 (map, 4 cases) and
  1e-8 / 2e-6 mV (readout, 8 truths). My own convergence error is about 1e-7 in capacity and 1e-5 mV in D (`converge.log`).
- Diagnostic: with my own finite volumes on the document's grid (80 cells, surface cell 4.993 nm = exponential stretch 4, surface
  value by a straight line through the last two cells) the same solver reproduces **every** table cell to 7e-8 and D to
  4e-6 mV (`docgrid_diagnostic/`). Nothing else is hidden under the grid error. Reported results never use this grid.

## Disagreements

None in the numbers. Two labelling points in `c3c_truths.csv`:
1. `n_ret` says 1 in the six `G3|…|cancel` rows, but two groups return (the `ret` column and the numbers have both).
2. `Grem357`, `g357`, `u357` are written as 0 for the charge approach. There is no 3.57 V cut on the way up, so they are
   undefined, not "no gain".

## Sentences I had to interpret, and what another reading would do

| point | my reading (the table's too) | other reading: largest shift |
|---|---|---|
| **starting composition of the body in C3c** — item 18 only says "uniform" | x0 | x_top: N2 up to 1.5 mV (D 2 h), 1.4 mV (D 10 h); N3 0.38 mV; Qb 9e-4; other groups 0 |
| base of the C-rates in C3c — item 9 stands under the C3b heading | all active material, always | connected share: N2 1.2 mV, G5 1.0, G4 0.9; Qb 3e-3 (N4 1.5e-2) |
| z of the c step (item 14, explicit) | registered 0.8026/0.5064/0.2103 | 0.8/0.5/0.2: up to 1.3 mV |
| start of t2 (item 15, explicit) | start of the ramp | end of the ramp: 0.11 mV at 2 h, 0.014 mV at 10 h |
| N3 final factor of the slow group (items 15, 18) | 10, like the body | 1: 0.88 mV at 2 h, 4e-4 mV at 10 h |
| ramp 60 s | 60 s | 6 s: 0.015 mV at 2 h |
| 10 h / 24 h caps | from the start of the hold | never reached (longest CV charge 4.0 h in the map, 7.0 h in the readout; longest O7 hold 1.3 h) |

**The first row can move a verdict.** Rule 1 of 4-6 for the main cell (charge approach, SOC 0.5, normal noise): at r_w 30 the
false-claim probability is 0.024 with the table's numbers (D = +1.088 mV) and 0.159 with the body started at x_top
(+1.442 mV), so r_P would drop from 30 to 10; charge / SOC 0.8 / normal would drop from 100 to 30. The document's own
prediction for that truth (+1.1 mV with diffusion, 4-8) fits x0, so x0 is very likely what is meant, but it is not written.
With z = 0.8/0.5/0.2 the main cell also drops to 10 (P 0.066). Closed form in D, hold rule included; `other_readings/`.

## Side observations (not errors of the tables)

- G = Qa − Qb on the same cell contains drift that has nothing to do with pressing: the **unpressed** branch of the same truth
  gains or loses up to 8.9e-3 (N2), 4.6e-3 (N3), 9.5e-3 (N4 two sizes D_s × 0.1, where G itself is 1.9e-2). Other groups ≤ 1e-4.
- Appendix A-8 estimates 150–155 h / 169–174 h per cell (t1 10 h). Table and own solver give 140–150 h / 159–169 h (q_b 0.9, N0 + G1).

## Not checked

The model itself against a cell; the document's hand estimates; rules, draws and verdicts beyond the rule-1 margins above (no
r*, no claim about steps 2 and 4); the `li` column; C3a and C3d; the c3 code, logs and notes (not opened).

## Files

`verify_solver.py` (self-contained; `-h` and the header list the parts) · `results_map.csv`, `results_readout.csv` (id, quantity, table,
own, difference) · `results_summary.csv` · `results_intervals.csv` · `own_*.json` (full own output) · `converge.log`, `engines.log`,
`compare.log` · `docgrid_diagnostic/` · `other_readings/` (`shifts.txt`, `rule1_margins.csv`).

    PY verify_solver.py map own_map.json --extra
    PY verify_solver.py readout own_chg.json --app chg ;  PY verify_solver.py readout own_dis.json --app dis
    PY verify_solver.py compare CYCLES.csv TRUTHS.csv results own_map.json own_chg.json,own_dis.json
