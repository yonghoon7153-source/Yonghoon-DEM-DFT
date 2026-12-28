# verify_judge - independent check of the C3 bookkeeping, rules and tables (2026-12-28)

Compared with the tables of commit 763904f9 (unchanged while I worked). `verify_judge.py` was written from `DESIGN_C3_v1.md` only.
Usage: `python verify_judge.py TABLES PART [--half 0|1] [--out DIR]`, parts in the order of the docstring, start with an empty `--out`
(12 commands, 64 s at most each). Results in `out/`, printed logs in `logs/`.

## Result

| part | verdicts | numbers |
|---|---|---|
| C3a | 14 of 14 bundle x rule verdicts equal; 9 of 9 point rules equal | bundle maxima within 0.002, mean widths within 0.0015; error-free rows equal to rounding; the nine examples and the finite-Li table reproduced |
| C3b | 216 of 216 crossings equal | M/w within 2.3e-15 (558 rows) |
| C3c, 18 main cells | rule 1, r_P, f_P, r*, readable (6), rung 2 (16), rung 3 (18) all equal; **rung 4 differs in 2 cells** | exact probabilities within 6e-14 of the published closed form (2,664 rows); solved r* and w_F within 3e-13 |
| C3d | 6 of 6 rows equal | exact |

## Disagreements (all three are draw noise on the published side, not a rule error)

1. **C3c rung 4, `dis 0.5 보통` and `dis 0.5 비관`** : published True (0.917, 0.901), exact coverage 0.8984 and 0.8986, limit 0.90. Another seed says True with
   probability 0.46 and 0.44. The t1 2 h twins have the same exact coverage and are published False. Rung 4 is 7 of 18 by exact values, 9 published.
2. **C3c `chg 0.5 보통`, t1 2 h / t2 10 h (auxiliary)** : r_w 30 has exact p 0.0485, drawn 0.053. Exact gives r_P 30 and readable; published r_P 10 and not readable.
3. **C3a by-noise, `H5 L4` at s_Q 0.005 / s_cell 0.003 (auxiliary)** : published not usable (0.051); 200,000 draws give 0.038.

## Rules that need a decision (verdict under the other reading)

| rule | other reading | effect |
|---|---|---|
| rung 4, offset sign (12-2 item 19 "against" / 4-5 "always the unfavourable sign") | worse of the two signs | `chg 0.8 보통` False (0.835); 6 of 18 |
| rung 4, truths counted (12-2 item 22) | f_r 1 only (promised as auxiliary, not in the tables) | 18 of 18; the f_r 0.1 rows decide the rung |
| rung 4, per truth or pooled | pooled over the truths of a cell | 11 of 18 |
| rung 2 at t1 2 h | - | True everywhere only because no N4 truth exists there |
| L4 interval with lower end above upper end (C3a) | count as contradiction | no verdict changes, but the published mean width is meaningless there (negative for L4 in two by-noise rows, and for L3 in H5, where the upper end falls below 0) |
| f05 in C3b: is f_w 1 (M = 0) a tested point | yes | less slow end is 1, not blank, in 33 rows |
| w_F uses the composition at the end of the hold (4-6) | composition implied by D | published w_F below 0.05 in 4 rows whose computed truth at 0.05 passes |

## Thin margin of the main readout cell

`chg 0.5 보통` is readable only in the main combination (t1 10 h / t2 10 h): r_w 30 gives D 1.088 mV and p 0.024, and p reaches 0.05 at 1.210 mV. At t2 2 h it is
1.205 mV and p 0.154 (r_P 10, not readable). The count "6 readable" at t2 2 h is a different set: `chg 0.5 보통` drops out and `chg 0.8 비관` comes in.

## Files

`c3c_cells_disagree.csv` (list of differences) - `c3c_verdict_stability.csv` (each verdict, other readings, probability with another seed) - `c3c_near_limits.csv` -
`c3c_cover_exact.csv` - `c3c_slow_margins.csv` - `c3b_sentences.csv` (three sentences per operation, cautious ends) - `c3b_drift_of_95_edge.csv` - `c3a_*`, `c3d_*`, `*_compare_summary.json`.

## About my own judge

My first version used the worse of the two offset signs for rung 4 and estimated coverage with 20,000 draws. I changed the primary reading to "against the claim"
after seeing that the published values use it and re-reading 12-2 item 19, so agreement on that reading is not independent. Coverage is now computed without draws
(checked with 4 million draws per cell, within 2e-4), because the draws had let a 0.8984 cell pass.

## Not checked

The solver and the truths' D, G and x_c themselves (taken as given); the caller's code, tests and logs (not opened); whether the noise bundles are realistic.
