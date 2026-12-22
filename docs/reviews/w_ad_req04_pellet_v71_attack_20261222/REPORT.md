# Attack on pellet registration v7.1 (module + text), 2026-12-22

Tree: `wt_p71atk` at `ac4f26db2` (not touched). Module sha256 `08446391…`, registration text sha256 `27815907…` as in the change map. All input is synthetic. All scripts and outputs are in this folder; `run_findings.sh` repeats every finding in about one minute.

L = line of the registration text, M = line of `scripts/req04_weak_boundary.py`, T = line of the test file. "The bed" = 100 MPa, seed 311, three main runs and the comparison run, two holds = 8 cells = 24 files.

## Short answer

- The arithmetic is right. My own recalculation found no difference in 2,318 GO cells.
- On good input I found no wrong number and no wrong verdict. Every rank 1 case below needs faulty input.
- With faulty input the verdicts are not safe yet. Three kinds that the text holds back still leave as GO (01, 02, 03). 01 is the same kind of hole that broke the last review: one defect hides another. It is older than v7.1; both outside reviews missed it. (The last request graded deliberately broken input as P2 at most; the hole Codex made P1 was also a second-defect case.)
- A held-back cell can be rebuilt exactly from the W-check word of a neighbour (05). One line closes it.
- Trial fixes for 01, 02, 03, 05, 06 and 12 together are 25 added and 5 removed lines (`trial_fixes.diff`, a demonstration, not reviewed). The clean and the mixed campaign keep the same bytes. Two of the 125 tests then need new expected values, because they expect the neighbours of a broken or doubled run to stay GO.

## Findings by rank

Rank 1 = wrong number or held-back value leaves, or wrong verdict. `1*` = the same effect, but the text admits it or leaves it open. 2 = honest input held. 3 = text and module differ. 4 = wording.

| ID | Rank | What | Shown by |
|---|---|---|---|
| A71-01 | 1 | A fault that must hold the whole bed (confirmed excess, non-finite force, other executable) is lost when the run that carries it has a second defect or is in the input twice: 6 cells, 18 files leave | `f1_excess_hidden.py`, `q1c_pairs.py`, `q1i_judge.py` |
| A71-02 | 1 | The same dump file given for two W runs, or for two holds, passes; the W check then compares a file with itself and says `pass`, `four` | `f5_doubled_dump.py` |
| A71-03 | 1 | S3 step = NaN switches the check of the first records off; the counterexample of the last review leaves again | `f2_nan_s3step.py` |
| A71-04 | 1* | Text: `input_defect` holds the run. Module: for four kinds of defect it holds one cell, the other cell leaves | `q5_text.py` (1) |
| A71-05 | 1* | All phi of a held-back cell, in some cases also which bond broke in which interval, follow exactly from a neighbour's W-check word | `q2b_exact.py`, `q2c_random.py` |
| A71-09 | 1* | The runs of one bed are never compared on the bed itself: comparison runs of 10 and 400 MPa under each other's names → 72 GO | `q1h_mix.py`, `f5_doubled_dump.py` |
| A71-10 | 1* | A bond list with every row twice (same pair, same radius, new numbers) → GO, every phi, sigma and G doubled | `f9_doubled_bonds.py` |
| A71-06 | 2 | One face, bond or particle number with 19 or more digits stops `package()` for all beds, after `decide` said GO | `q3b_small.py` |
| A71-07 | 2 | One lost break event turns 8 GO into 8 HOLD, with `wcheck_fail` as the reason (new in v7.1; v7 held 2) | `f7_lost_event.py` |
| A71-08 | 2 | A blank or unreadable force text in a main run holds the whole bed; the text holds that run | `q5_text.py` (6) |
| A71-11 | 3 | Bonds that find no face drop out of phi and sigma; only two columns of the table say so, no label, no sentence | `f6_no_face.py` |
| A71-12 | 3 | `verdicts.csv` follows the input order of runs outside the plan (D2 ×3 and D3 of the real batch) | `q6_read.py` |
| A71-13 | 3 | "Same bytes" of L497 for "normal force not read" fails if the dump also lists dead bonds | `q2_leak.py` |
| A71-14 | 3 | Four small differences between text and module | `q5_text.py`, `q1d_oracle.py` |
| A71-15 | 4 | Wording and notes | – |

## A71-01 · a second defect hides a bed-wide fault (rank 1)

- **Sequence.** W 0.28 has F_s = 1.9 on bond 36, W 0.56 has 0.90009 (limit 0.0045). Alone: 8 HOLD, no file. Then add one more defect to the same run, or to its partner:

| second defect | cells that leave |
|---|---|
| one row of the 2.5 dump cut short (or all its forces missing), excess or NaN in the 3.0 dump | 6 |
| another row of the same dump cut short | 6 |
| one particle row missing, or its radius or plate flag | 6 |
| S3 step missing | 6 |
| a break event dated before S3 | 6 |
| the run is in the input twice, or old and new build are both handed in | 6 |

  The same cut row in the **3.0** dump with the excess at 2.5 gives 8 HOLD. So the order in the code decides, not the rule.
- **Expected.** L485 ①: any component over the limit = `fail`, all S4 cells of the bed HOLD. The runs meet every condition L485 sets for a pair (no break, dump there, source test passed, forces read). L474: a non-finite force or a different executable in one of the three W runs holds the bed.
- **Actual.** The run falls out of the bed check (M982, M1001, M1064, M1115). The others leave with "점검 없음", as if there had been no pair.
- **Size.** 77,201 pairs of defects: 2,933 release a cell that one of the two alone held. My reading of the text agrees with 2,027 of them (the second defect really removes the run, its dump or its source test) and holds 906. All 906 are in the classes above. For a run given twice the text does not say whether it stays in the bed check.
- **Smallest fix.** In `_check_bed`: if a main run is there more than once, or its dump is there but its forces were not looked at, add a technical hold for the bed. In `_bonds`: a refused break event must not count as a break (`continue`). I re-judged 2,015 of the 2,933 with the bed hold in place: the 53 that still left were all the break-before-S3 class, which the `continue` closes (checked on one case). Price: such a single defect in a main run then holds 8 cells instead of 2.

## A71-02 · one dump file read twice (rank 1)

- **Sequence.** W leaks into the forces (+10 % in W 0.56): 8 HOLD. Now the two dumps of W 0.28 are read for W 0.56 as well, with the same two sha256: GO 8/8, W check `pass`, `four`. Likewise the 2.5 dump given again as the 3.0 dump, or the S3 dump as the 2.5 dump: GO 8/8.
- **Expected.** L466: no dump of the end step = N/A. L203: the dump holds the state of that step and the four strengths, which go with W. So two of these files cannot have the same bytes; an equal hash proves that one of them is missing.
- **Actual.** The module only looks at the form of the hash (M849).
- **Smallest fix.** The same hash for two dumps → `no_hold_end_dump` for those cells, and no pair from them.

## A71-03 · S3 step NaN (rank 1)

- **Sequence.** A run without breaks, first three pressure rows lost. S3 step 5000 → N/A (right). S3 step `None` → HOLD (right). S3 step NaN, the mark numpy and pandas use for a missing integer → GO, six files. With `inf` the 3.0 cell leaves.
- **Expected.** L482: the first record must stand within 100 steps after the end of S3, otherwise (ㄱ) fails.
- **Actual.** `x - NaN > 100` is false (M650), and so is the order check (M852). A run with breaks is caught by accident through `break_event`. If the column were missing for all runs, exactly the unbroken runs would leave.
- **Smallest fix.** The S3 step must be an integer, otherwise `input_defect`.

## A71-04 · `input_defect` of one hold (rank 1 by the letter)

- **Sequence.** Unknown or missing rho word at one hold · 3.0 records that begin before the 2.5 hold ends · S3 step after the first record · non-finite force in the comparison arm.
- **Expected.** L480 names unknown words, non-finite forces and records out of order and says: all of them are `input_defect` = technical HOLD **of that run** ("그 런의").
- **Actual.** Only that hold is held; three files of the other hold leave (M847, M853, M1000). The tests want it this way (T1138–1141, T1242, T1274).
- **Smallest fix.** Decide which is meant. Holding the run is the safer choice.

## A71-05 · a held-back cell rebuilt from a neighbour (rank 1*)

- **Sequence.** Bed with W 0.11 broken and W 0.56 unbroken (their own files say so) and W 0.28 held back, for example for `coefficient_mismatch`. W 0.56 says `pass` → its only possible partner had no break → phi of W 0.28 = phi of W 0.56, face by face. W 0.56 says "점검 없음" and the 3.0 copy of W 0.28 shows one break in total → that bond had already gone at 2.5. (This works when the reasons in `verdicts.csv` do not themselves take W 0.28 out of the pairs.)
- **Checked.** A reader that uses outgoing files only gave all 15 phi letters right in 6 of 6 cases, among them the face and the interval of the break.
- **Expected.** L497 lists what is not guaranteed: "logical upper and lower **bounds**", with a neighbour's `pass` as one example. These are not bounds but the exact values. The opposite word and the single break are not mentioned.
- **No leak found** for the three hold kinds L497 says were tested (no dump, dump of another step, normal force not read), as long as the dump lists living bonds only.
- **Smallest fix.** M1065: only a run without any reason of its own can be a partner for `pass` (`if not c.why[s]`). After that the outgoing bytes no longer depended on the breaks of a held run (295 random pairs; the only rest is A71-13). Price: if all inner normals are 0 and the only partner is held, the neighbour goes from N/A to GO with "점검 없음".

## A71-06 · a 19-digit number stops everything (rank 2)

- **Expected.** L480: a number is a positive integer; a bad one holds its run and the package does not stop.
- **Actual.** `_is_id` (M742) takes any size, the self-check reads at most 18 digits (M1313). `decide` says 8 GO, then `package()` raises `face_row_range`: no file for any bed. 10^18 − 1 is fine. A 64-bit hash used as a number would do it.
- **Smallest fix.** `0 < x < 10**18` in `_is_id`.

## A71-07 · one lost break event (rank 2, choice 3 of the notes)

- **Sequence.** Bond 36 of W 0.28 breaks at step 15300; its neighbours carry 3 % more. With the event: 8 GO. The event line is lost and bond 36 is not in the dump: 0 GO, `wcheck_fail` on all eight cells. v7 kept 6.
- **Expected.** L485 defines a pair as two runs without a break. A living bond that is **absent** from the dump is more likely broken than unread, so there is no valid pair, and the difference is load that moved over.
- **Actual.** Absent and unread (`None`) are treated alike. It follows the added sentence of L485, but names a W leak where a line is missing.
- **Smallest fix.** Keep the rule for values that are there but unread; for an absent bond use no pair, or a technical hold with its own name.

## A71-08 · blank force text (rank 2)

`""`, `"-"` or `"abc"` in one force cell of a main run is counted as `nonfinite_force` and holds 8 cells (M995–1002, M1058). `None` holds that cell at most. L480: a blank = HOLD of that run. Fix: count unreadable text apart from non-finite, or write it into L474.

## A71-09 · the runs of a bed are not compared on the bed (rank 1*)

- The comparison runs of 10 and 400 MPa exchanged → 72 GO; 0 of 15 face areas agree with the main copy of "their" bed. W 0.28 with one particle marked as a plate cell → its copy has 3 inner faces, its two sisters have 6, all GO.
- L842 says the module cannot know wrong names, flags or another bed's face list. For these cases it can: the runs of a bed share one bed and its positions (section 5, L230), and their face counts, fingerprints and particle tables are in the input. Exchanged main runs are caught through the bond list (16 HOLD).
- Fix: compare `face_list` and the particle table inside a bed, like the bond list.

## A71-10 · doubled bond list (rank 1*)

Every bond listed twice in all four runs: GO 8/8, phi median 0.196 → 0.392, sigma median 49.5 → 98.9 MPa. A doubled **face** pair is refused (M878), a doubled **bond** pair is not. L388 accepts several bonds on a face, but also says a bond is one MDR pair. The only sign is the label "결합이 둘 이상인 면 6 개". Fix: same pair and same requested radius twice → `input_defect`.

## A71-11 · a condition that is only in a column (rank 3)

Bonds without a face are counted in `exclusion_reasons` and `frac_excluded_geom_S3` of the table. Face copy, labels and sentences do not mention them. The sentences count 7 of the 8 S3 bonds in my bed. If only a faceless bond breaks, all 16 rows say 0 breaks and the label says 1; the explanation (L521) is in the registration, not in the files. With a face list whose particle numbers are shifted by one the phi median went from 0.196 to 0.115, and in this small bed even `frac_excluded_geom_S3` stayed the same. Fix: one label "면이 없는 결합 {n} 개는 φ · σ 에 들지 않았다".

## A71-12 · order of the runs (rank 3)

The first batch has 40 runs, four of them internal. With D2 ×3 and D3 in the input, three input orders gave three different `verdicts.csv` (`q6_read.py tree/scripts extras 1`, `2`, `3`). The 36 planned runs can come in any order. Fix: sort the runs outside the plan (M1126).

## A71-13 · the "same bytes" sentence (rank 3)

L497 claims the same bytes when the 2.5 normal forces cannot be read. If the dump lists all S3 bonds without values, a history with a break before the end of 2.5 gets `survivor_mismatch` in addition, one without does not. The reason names then say whether a bond had gone. Fix: add "덤프가 산 결합만 적었을 때", or do not count a row without any value.

## A71-14 · small differences (rank 3)

1. Inside table: `labels` and `face_list_ref` are `N/A` on GO rows. L449 fixes them to N/A only for S3 rows (L450). M1306 does not pass them on.
2. "All reasons" (L454): when a step of the run check breaks off, later reasons of that step are missing (34 of 640 single defects lack a reason the text asks for). Under a technical hold an excess is not listed.
3. (ㄱ) also fails when `p_vir` of a record **before** the band entry cannot be read. The reason given in L482 (the entry is not known) does not apply, `P_plate` is there.
4. F0-1 (L576) asks for a pair in which all four components are non-zero together. The input format (component, known, read) cannot show that; four separate tests also pass.

## A71-15 · wording and notes (rank 4)

- L497: a 3.0 copy fixes every face without a break exactly at 2.5 as well (13–15 of 15 faces here), and the whole 2.5 cell if it shows no break. "Upper limit" undersells it.
- The comparison arm has another dt and a hold of 10,000 steps, so its hold lasts another time. No outgoing column has dt.
- Names of runs outside the plan go out as they were typed (only `, ; "` and line breaks are replaced).
- The area tool returns its plate flags as `numpy.bool_`; the module takes only `bool`, so all cells are held until the runner converts them. numpy integers and reals give the same bytes.

## Question 4 · the choices of notes section 2

| Choice | Consistent with the text | Harmless |
|---|---|---|
| 1 comparison arm may have another dt | yes (L485, L134) | for the verdict yes; not visible to the reader (A71-15) |
| 2 never "100 %" unless all | yes | yes (257,051 shares) |
| 3 excess counts although a normal force is unread | yes | not when the bond is absent (A71-07) |
| 4 reason names leave | yes | yes, except `survivor_mismatch` (A71-13) |
| 5 missing count / fingerprint = `face_list_open` | yes | yes, safe side: every run without it is held |
| 6 repulsion label also for `qualified` | yes | yes |
| 7 capped column equals the plain one if nothing is cut | yes | yes, 0 rows differ |

## Tried and held

- **Verdicts against my own version of 7-4** (`oracle.py`, written from the text, no function of the module): 160 single defects × 4 runs, 2,335 random pairs and triples, 2,110 cases with a bed-wide fault. Apart from the findings above, only malformed input differed (for example an integer where a hash belongs).
- **Every input field × 15 odd values × 3 runs** (5,079 inputs): the only missing field that leaves as GO against the text is the S3 step (NaN, `inf`). Missing F_s, tau_b or tau_t also leave, as the text allows (O21). An empty text for the break list is read as "no breaks"; the dump confirms it.
- **Thresholds** at the limit and one unit in the last place beside it (54 cases: band, halves, virial, first record, break steps, force test, area tool, W check): 0 differences. 4,000 random radius lists: 0 differences.
- **`package()`** with 1–3 random defects: 429 packages, never stopped; the neighbour bed always kept its files.
- **Outgoing bytes** for histories that differ only inside a held-back cell (break times, forces, signs, hashes, pressure records, counts, setup): 123 designed and 679 random pairs. Differences show only through the W-check word with its label and through `survivor_mismatch`; no number, size, name or order leaks.
- **Numbers** against my own recalculation in exact fractions, every column of the three files: 143 cells of the module's two campaigns, 2,167 cells of my random beds (areas 1e-16 to 1e3, radii 0.001 to 0.4, equal values, no unbonded face, all unbonded, normals at 0.866 and 0.5), 8 cells of a real Voronoi bed (120 points, 819 faces): 0 disagreements. Special small beds (one face, one inner face, nothing alive, area 1e-30 and 1e-290): 0. Percentages 257,051 and three-digit texts 1,680,907: 0 differences.
- **2.5 files against 3.0 breaks**: 60 random 3.0 histories, no 2.5 file changed.
- **Same bytes** on Python 3.8.20, 3.11.18, 3.13.18, 3.14.6; LC_ALL C, POSIX, C.utf8; four hash seeds; `-O`; three orders of the runs; three orders of particles, faces, bonds, events and forces inside the runs.

## Limits

- Synthetic beds of 2 to 18 particles and one tessellation of 120 points. No DEM output, no bed of 2,112 particles.
- The oracle is my reading of the text. Where the text is open (a doubled run, one hold or the run) I say so.
- The trial fixes only show how small a fix can be. After the last piece (`continue`) I re-ran the 125 tests, the two campaigns and one case, not the whole search.
- Areas near 1e-300 or 1e300 also stop `package()`; I do not count that, a real face cannot be that small or large.
- Read: sections 0-7, 2, 4, 5, 6-3, 7, 8-2, 11, 12, 13, 14-8, the notes, the change map in part, both outside reviews (the last pages of the Antigravity one not). The files on the closed list were not opened.
