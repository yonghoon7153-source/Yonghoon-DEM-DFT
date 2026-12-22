# Attack on the 3D engine v2 (2026-12-23)

> **Status** — `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · CPU only, no GPU, no server · small beds, not the planned ones.
> **Under attack** — `scripts/suyoung_3d_engine_v2.py` (file sha256 `056db0755b08…`, not changed by me), its notes and its design in `docs/reviews/suyoung_3d_engine_v2_20261222/`.
> **Who** — a helper who did not write the engine.  I report, I fixed nothing.
> **Marks** — [ran] = I ran it · [read] = I only read it · [inferred] = my conclusion, not measured.
> **Repeat** — `run_all.sh` (one thread, about 2.5 hours; names such as `a8 a9` choose parts; needs a Python with Taichi and one with SciPy).  Results in `out/`.

## 1. In short

**What holds.**  Between grains the engine is sound in everything I could test on a CPU.

- The force between yielding grains is right.  I wrote my own finite elements with yielding and compared.  SE on SE and SE between two AM (size 6 : 1, stiffness 6 : 1, friction) agree within 7 % once a contact side is flattened by 15 % of the radius at 8 cells, by 10 % at 12 and 14 cells.  Before that 8 cells push too hard (EV2A-13).
- Grains keep their volume, pores close when they should, a dense lattice has the same porosity at 0.30 GPa with 8, 12 and 16 cells (14.4, 13.9, 14.4 %).
- With the old contact rule the engine repeats the locked program on another bed: 2,740 loading steps within 7 × 10⁻⁶ GPa.

**What breaks** is around that: the lid program, the states and receipts, and the walls.

1. The planned "press, hold, later open the lid" does not work, says `OK`, and wipes the record of the pressing (EV2A-01).
2. The opening leaves out the damping of the old program.  Springback comes out 36 % instead of 15 % for the same contact rule (EV2A-02).
3. With the default step limit the planned runs end before they reach 0.30 GPa, with status `OK`, and cannot go on (EV2A-03).
4. Where an AM grain presses SE against floor or lid, the AM share of the load is made by the wall rule.  At the load of one AM in the planned bed (21 GPa µm²) it is **0.62 with `mirror` and 0.00 with `local_gap`**.  SE goes through the wall with both, and nothing counts it (EV2A-04).  `mirror` is the rule the notes recommend.
5. With the wall `mirror` a held bed is fed with energy and creeps: 21 % of the lid work in a long hold, lid pressure −26 % (EV2A-08, P2).

Points 4 and 5 speak against the recommendation of `mirror` in the notes.  Points 1 to 3 can be repaired and tested without a GPU.

## 2. Findings

Grades as asked: **P1** = wrong read-out in the planned use and nothing says so · **P2** = wrong or lost result in a plausible case, or a promise that does not hold · **P3** = wording, small numbers, admitted limits.

| ID | Grade | Promise | Case | Expected | Measured | Script |
|---|---|---|---|---|---|---|
| EV2A-01 | **P1** | notes §9: the states at the end of pressing and of the hold always stay, `--resume` goes on; planned use: hold now, open the lid later | `RUN --name press --stop-after hold`, then `RUN --name press --resume press.state_end_hold.npz --stop-after unload` | the lid opens | exit code 0, status `OK`, **0 frames**, nothing computed.  The receipt of the pressing is overwritten: 447 frames → 0, about 524,000 → 1,700 bytes; `press.bodies.npz` too.  Same after `--stop-after load` and after a used-up step limit | `a8_cli.py` |
| EV2A-02 | **P1** | design §1: with the old rule the same answer as the old program; `LidSchedule`: "Old program's rules, frame by frame" | tiny bed, **old contact rule in both**, press – hold – open | springback of the locked program: 14.74 %, detached at step 730 | engine: **36.42 %**, step 1,470.  The locked program slows every grid speed in hold and opening (`damp_unload` 0.05).  The engine does not, and `--damping` acts in all phases.  With that damping put in by hand from the end of loading: 14.74 %, step 730 | `a9_old_hold.py` |
| EV2A-03 | **P1** | notes §9 commands press the registered bed; notes §8 count 170,000 / 260,000 / 310,000 steps to 9.2 µm | default `--max-load-steps` 160,000 at Mach 0.0025 | 0.30 GPa is reached | the lid is at **9.96 µm** (8 cells), **12.63 µm** (12) and **13.40 µm** (14) when the run ends.  Status `OK`, exit code 0, no hold.  Only `reached_target: false` inside the receipt tells.  A higher limit on resume computes nothing (EV2A-01) | `a8_steps.py`, `a8_cli.py` |
| EV2A-04 | **P1** | design §2: floor and lid stop what comes through them; read-out "AM share of the lid load"; notes: `mirror` recommended | one AM of 6 µm comes down on seven SE that lie on the floor, 8 cells, up to the load of one AM in the planned bed (10–20 GPa µm²) | no SE below the floor; the same AM share whichever wall rule is chosen | AM share at 11 / 15 / 21 GPa µm²: `mirror` **0.17 / 0.45 / 0.62**, `local_gap` **0.00 / 0.00 / 0.00**.  SE below the floor: 6.5 / 7.7 / 8.9 % and 4.8 / 5.5 / 6.1 % of its volume.  No counter, no warning | `a10_film.py`, `a2_leak.py` |
| EV2A-05 | P2 | notes §8: 4 + 12 colours at 8 cells, 4 + 9 at 12 and 14 (counted: AM 4, SE 10–11 / 8 / 7) | registered packings brought to 9.2 µm with rigid AM and volume-keeping SE | they suffice | 8 cells: s101 needs 4 + **12**, s202 4 + **13**, s303 **5 + 13** → `COLOURS_NOT_ENOUGH` late in the pressing.  12 and 14 cells, s101: 4 + 8.  AM has no spare colour anywhere.  At 10.0 µm s202 needs 4 + 11, so the stop comes in the last stretch, between 10.0 and 9.2 µm | `a7_bed_counts.py`, `a7_check.py` |
| EV2A-06 | P2 | notes §2: a stop is never silent, intermediate states can be saved and continued | a stop, or a job killed at its time limit, with the commands of notes §9 | hours of pressing can go on | job killed (SIGTERM) while pressing: **0 files** left, no frames, no state.  Stop in the middle (`LIST_FULL` at step 3460): the frames stay, no state (files: `short.bodies.npz`, `short.json`).  States are written only at the end of a phase unless `--state-every-frames` is given; the commands of §9 do not give it.  A state goes on only with the same colours (`STATE_WITH_OTHER_RULES`), so "more colours" is no way out either | `a8_cli.py` |
| EV2A-07 | P2 | notes §2: a state of other rules is refused | state made with target 0.15 GPa, Mach 0.04, hold 200; resumed with 0.10 GPa, Mach 0.01, hold 50 | refused, or written down | accepted.  The receipt names only the new numbers, for the whole run | `a8_cli.py` |
| EV2A-08 | P2 | notes §4: wall `mirror` puts in 1.9 % of the lid work over press, hold and opening; a bed at rest stays at rest | ① `RUN` at the planned lid speed (tiny bed, Mach 0.0025, 0.30 GPa), hold of 400 and 4,000 reference steps; ② lid standing still for 20,000 steps | pressure is held, no energy comes in, nothing moves | ① `mirror`: lid pressure 0.302 GPa at the start of the hold, 0.278 at its planned end, 0.223 after ten times that.  The wall has put in 3.2 % of the lid work by the end of pressing, 4.6 % and **21 %** at these two moments.  `local_gap`: 0.301, 0.275, 0.258 GPa, nothing put in.  ② see §3b | `a12_hold.py`, `a5_rest.py` |
| EV2A-09 | P2 | read-out "solid fraction" (registered: grain volume as pressed, points × det F, ÷ volume between floor and lid) | SE lattice at 0.30 GPa, 8 and 12 cells | the registered quantity, or a word that it is another | the receipt has only `porosity`, reckoned with the unpressed volume.  Solid fraction read from it is **0.009 too high** (0.873 against 0.864).  The line for solid fraction is 0.01 | `a3_closure.py` |
| EV2A-10 | P2 | notes §2: every material value is an argument; roadmap step ③ = pure SE, choose the yield stress | pure SE bed through the tool | possible | `bed_from_packing` without AM: `ValueError` / `ZeroDivisionError`; `clock()` of an SE bed: `ValueError`; `RUN` and `bed_from_packing` have no yield option | `a13_pure_se.py` |
| EV2A-15 | P2 | — | floor and lid carry no friction, in all three wall rules | said in the notes and receipts, and how much it matters | not said (only in scripts of the known problems).  With friction 0.25 at both plates a tiny bed reaches 0.30 GPa at a porosity of **0.48 instead of 0.19**; AM share at the upper plate 1.00 instead of 0.49 (§3c) | `a11_wall_friction.py` |
| EV2A-11 | P3 | notes §2: rules and bed of a state are checked | state written by an engine with other leads (0 / 0) | refused, or written down | accepted.  The state names no code; the receipt only the code of the last part.  When the program file changes during a run, the receipt names the changed file, not the code that ran | `a8_cli.py` |
| EV2A-12 | P3 | notes §1: the energy of `mirror` may grow in a large bed | SE lattice between two walls, fast lid, 0.30 GPa | — | one layer of SE between the walls, 0.30 GPa: 6.4 % of the lid work at 8 cells, 3.2 % at 12, 2.5 % at 16; three layers at 8 cells: 1.4 %.  So it falls with height and with finer cells; it grows with time at rest (EV2A-08), not with the size of the bed | `a3_closure.py` |
| EV2A-13 | P3 | V4 (not passed, said) | first touch at 8 cells, flattening of one side 5 % of R (0.2 cell) | finite elements | SE–SE +17 %, SE on wall +41 %, AM–SE +86 % (10 %: +27 %).  From 15 % on within 7 % | `a1_force.py`, `fe_plastic.py` |
| EV2A-14 | P3 | notes §10: after flattening a node closes at most 0.18 cell early (8 cells, reckoned) | two SE flattened by 0.2 R, opened, closed again | the push comes back where it ended | 8 cells: it ends with the faces overlapping by 0.05 cell and comes back when they are still 0.23 cell apart (reckoned lead 0.18); 14 cells: it ends with the faces overlapping by 0.06 cell and comes back when they are still 0.21 cell apart (reckoned lead 0.10).  No pull on opening | `a2_reopen.py` |

## 3. The P1 findings, exact

### EV2A-01 — the lid cannot be opened later

- [ran] tiny bed (4 cells, 3 × 3 × 4.5 µm, 4 AM + SE, seed 102).  The commands are in the table.
- Cause [read]: `LidSchedule._next` marks the program as `done` when the phase named by `--stop-after` ends.  `run_bed` saves that mark in the state.  `restore` takes it back, so the loop does not run once.
- The empty receipt goes to `<name>.json`.  With the same `--name` it replaces the receipt of the pressing.
- What works: resume from a state saved **inside** the hold (`--state-every-frames`).  Such a resume gives every number of every frame as without the stop: from loading 47/47 frames, from the hold 7/7, from the opening 19/19.
- The author's test resumes only runs with `--stop-after unload` in both parts, so it cannot see this [read].

### EV2A-02 — springback without the old damping

| same bed, same contact rule | lid pressure at the end of the hold (GPa) | detached at step | springback |
|---|---|---|---|
| locked program | 0.1302 | 730 | 14.736 % |
| engine, its own lid program | 0.1300 | 1,470 | **36.421 %** |
| engine + the old damping from the end of loading | 0.1302 | 730 | 14.736 % |

- [ran] 3 × 3 × 4.5 µm, seed 102, target 0.15 GPa, Mach 0.04.  Loading agrees within 6.7 × 10⁻⁶ GPa over 2,740 steps in both engine runs.
- [read] The registered runs (Wave 1F to 1H) all ran with `--damp-unload 0.05`.
- So a comparison "old rule ↔ new rule" (roadmap ②) of the springback would show the missing damping, not the contact rule.
- Whether damping is right in an opening is another question.  The point is that it is gone and no line says so.  The notes compare only the first 1,000 loading steps.

### EV2A-03 — the planned runs end early

| cells | lid height after 160,000 steps | porosity there | steps to 10.7 / 10.0 / 9.2 µm at full lid speed |
|---|---|---|---|
| 8 | 9.96 µm | 0.21 | 145,389 / 159,252 / 175,097 |
| 12 | 12.63 µm | 0.38 | 217,464 / 238,259 / 262,026 |
| 14 | 13.40 µm | 0.41 | 253,501 / 277,763 / 305,490 |

- [ran] with the engine's own clock and `LidSchedule`.  From 0.75 of the target on the lid goes four times slower, so the true numbers are larger.
- The 12 and 14 cell runs cannot reach the target with the default.  The 8 cell runs reach it only if 0.30 GPa comes above 9.96 µm.  (Seed 101; seed 202 is the same within 0.01 µm.)
- [read] The registered runs gave `--max-load-steps` 480,000 (Wave 1F) and 600,000 (Wave 1H).
- [ran] on the tiny bed: the run ends with status `OK` and exit code 0; resuming its last state with a higher limit computes nothing.

### EV2A-04 — SE goes through the wall under an AM grain

| floor load (GPa µm²) | 2 | 4 | 6 | 8 | 10 | 15 | 20 |
|---|---|---|---|---|---|---|---|
| AM share of the floor load — `mirror`, 8 cells | 0.00 | 0.00 | 0.00 | 0.02 | 0.17 | 0.45 | 0.62 |
| SE volume below the floor — `mirror`, 8 cells | 0.3 % | 3.5 % | 4.7 % | 5.7 % | 6.5 % | 7.7 % | 8.9 % |
| AM share of the floor load — `mirror`, 10 cells | 0.00 | 0.00 | 0.00 | 0.07 | 0.24 | 0.50 | 0.66 |
| SE volume below the floor — `mirror`, 10 cells | 0.3 % | 3.0 % | 3.8 % | 4.6 % | 5.1 % | 6.1 % | 7.1 % |
| AM share of the floor load — `mirror`, 12 cells | 0.00 | 0.00 | 0.00 | – | – | – | – |
| SE volume below the floor — `mirror`, 12 cells | 0.2 % | 2.4 % | 3.2 % | – | – | – | – |
| AM share of the floor load — `local_gap`, 8 cells | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| SE volume below the floor — `local_gap`, 8 cells | 0.9 % | 3.5 % | 4.1 % | 4.5 % | 4.8 % | 5.5 % | 6.1 % |

- [ran] Lower cap of a 6 µm AM (1.6 µm wide, flat back at the lid), one SE under the apex, six around it, registered materials and friction, lid Mach 0.02.  The floor reads the load of every grain.  A column is read at the first frame above its load (10.6–11.4, 15.1–16.6, 21.1–21.5 in the last three).
- [inferred] Load of one AM in the planned bed: 0.30 GPa × 400 µm² × share 0.5–0.8, spread over 4 to 8 AM = about 8–24 GPa µm².
- [ran] One SE alone under the AM, 8 cells: when the AM is 1.05 cells above the floor, 9 % (`mirror`) or 8 % (`local_gap`) of the SE lies below the floor.  Held at that load for 4,000 steps by the lid program's servo: 21 % and 13 %, as deep as 0.76 and 0.49 cell.
- [inferred] Why: the node layer at the wall stands still, but the next layer, which gets the AM's push, moves, and thin SE follows both.  `mirror` adds to it: the image does not know the push of the AM (the notes say this of `mirror`, as an energy question only).  Then the AM comes into the reach of the wall and takes load.
- [inferred] What it means: some AM of the planned beds touch the lid directly from the start, others have SE above them.  For the second kind the true share hangs on an SE film thinner than a cell.  No grid here can know it, so the read-out is made by the wall rule.  The line for the share is 0.05.
- [ran] In a whole (tiny) bed at 0.30 GPa the two rules differ by 0.05 at the lid and 0.03 at the floor (§3b).
- [ran] With finer cells less SE goes through (at 6 GPa µm²: 4.7 % with 8 cells, 3.2 % with 12).  Finer cells do not bring the two rules together: `mirror` with 10 cells gives 0.24 / 0.50 / 0.66 at the three highest loads.  (The run with 12 cells ended at 6.5 GPa µm² by a stop rule of my script that I changed later.)
- I did not measure a planned bed.

## 3b. The held bed (EV2A-08)

① `RUN`, Mach 0.0025, target 0.30 GPa, 4 cells, servo of the lid program:

| wall | moment | lid / floor pressure (GPa) | AM share lid / floor | porosity | put in by the wall ÷ lid work so far |
|---|---|---|---|---|---|
| `mirror` | start of the hold | 0.302 / 0.302 | 0.617 / 0.249 | 0.1978 | 3.2 % |
| `mirror` | planned hold (400 reference steps) | 0.278 / 0.276 | 0.650 / 0.229 | 0.1977 | 4.6 % |
| `mirror` | ten times that | 0.223 / 0.223 | 0.624 / 0.205 | 0.1942 | 20.8 % |
| `local_gap` | start of the hold | 0.301 / 0.301 | 0.666 / 0.280 | 0.1999 | 0.0 % |
| `local_gap` | planned hold (400 reference steps) | 0.275 / 0.274 | 0.669 / 0.288 | 0.1998 | 0.0 % |
| `local_gap` | ten times that | 0.258 / 0.258 | 0.667 / 0.291 | 0.1975 | 0.0 % |

- [ran] ② Lid standing still, from step 1,000 to 18,000 (4 cells, same bed height).  `mirror`: the wall puts in 1.2 % of all lid work, evenly; the AM share at the lid climbs 0.724 → 0.777; surface points of the AM walk 0.07 → 0.24 cell; at step 19,100 the run stops (`SURFACE_POINTS_LOST`).  `local_gap`: +0.004 %, 0.667 → 0.677, 0.160 → 0.161 cell, no stop.
- [ran] The pressure falls by itself with both rules (② −17 % and −14 %), though the material has no creep.
- [ran] During the long hold ① the elastic energy of the bed rises by 51 % with `mirror`, while the lid pressure falls by 26 %.  With `local_gap` it falls by 10 %.
- [ran] With both rules the pressure is 7–8 % below the target at the end of the planned hold: the servo (copied from the old program) moves the lid far too slowly to hold it.  The receipt shows it.
- [inferred] The energy of the `mirror` wall grows with the number of steps under load, not with the lid travel.  Slow pressing and long holds, both wanted here, make its share larger.  The 1.9 % of the notes is from a lid eight times faster.

## 3c. Walls without friction (EV2A-15)

- [ran] The tiny bed between two stiff plates that lie on the engine's own floor and lid; friction between plates and grains 0 or 0.25 (the registered AM friction), everything else the same, 4 cells, one run each.
- [ran] With friction the pressure climbs smoothly from a height of 3.0 µm on (0.04, 0.17, 0.31 GPa at 3.0, 2.8, 2.7 µm).  [inferred] Two AM on top of each other are 3.0 µm high: with friction they stand between the plates, without it they slide apart and the bed goes on closing.
- [inferred] The tiny bed is an extreme case, its box is two AM wide.  But the planned bed is also only 1.5 to 1.8 AM high.  The old program has the same walls, so this is no difference between the two; it is an assumption that both share.

## 4. What I tried to break and could not

**Contact force** [ran] — engine force ÷ force of my finite elements − 1 (axisymmetric, large deformation, von Mises yield, same law; two meshes agree within 1.4 %; in the elastic limit they agree with the author's reference within 0.3 % from a flattening of 0.02 R on).  Column = flattening of one contact side ÷ R.

| case | cells per SE | 0.05 | 0.1 | 0.15 | 0.2 | 0.25 | 0.3 | 0.35 |
|---|---|---|---|---|---|---|---|---|
| SE between two AM (6 um) | 8 | +86 % | +27 % | -4 % | -4 % | +0 % | -2 % | -0 % |
| SE between two AM (6 um) | 12 | +8 % | +1 % | -1 % | +7 % | +4 % | -2 % | +0 % |
| SE between two AM (6 um) | 14 | +20 % | -3 % | -2 % | +3 % | -1 % | -0 % | +1 % |
| SE on SE | 8 | +17 % | -6 % | +1 % | -1 % | -5 % | -4 % | -1 % |
| SE on SE | 12 | +3 % | -2 % | -1 % | +0 % | -0 % | -4 % | -1 % |
| SE on SE | 14 | -2 % | -5 % | -2 % | -3 % | -0 % | -0 % | -1 % |
| SE sphere on a wall (`mirror`) | 8 | +41 % | +1 % | +7 % | +6 % | +0 % | +5 % | +4 % |
| SE sphere on a wall (`mirror`) (author's V4) | 24 | +1 % | +0 % | +1 % | +1 % | +1 % | +1 % | – |

- [ran] The author's V4 numbers at 8 cells come out the same to four digits.  The 24-cell line is the author's result [read]; it lies within 1.3 % of my answer, which the author did not have.
- [ran] Direction of the contact on the grid (z, x, xy, xz, xyz, any; two places each; 8 cells): largest and smallest ÷ mean = 1.10 / 0.90 at 0.05, 1.05 / 0.93 at 0.1, 1.09 / 0.96 at 0.15, 1.02 / 0.98 at 0.2.  Two places on the grid differ as much as two directions do.
- [ran] The leads (`EDGE_LEAD`, `TIP_LEAD`): the kinematics give 0.24–0.27 for every tilt of the contact plane; what is left behind is at most 0.03 cell per unit slope.  Without the tip lead a dense lattice comes out 15 % too weak at the same height, so it is needed.
- [ran] A wall `mirror` and an equal grain push alike: one layer of the lattice between walls and three layers give the same pressure within 7 % down to 0.75 µm per layer; then the three layers slide into each other.
- [ran] Dense lattice (each grain has six neighbours, one layer, wall `mirror`), porosity at 0.30 GPa: 14.4 % at 8 cells, 13.9 % at 12, 14.4 % at 16.

**Volume** [ran] — volume inside the surface points ÷ points × det F = 0.998–1.003 up to 0.66 GPa, 1.007 at worst (2 GPa).  Pores close: 0–0.6 % left at 0.65 GPa.  Two grains claim the same space nowhere at 0.30 GPa, in at most 1.0 % of the box at 0.65 GPa and 2.9 % at 2 GPa.

**Old rule = locked program** [ran] — on another bed (3 × 3 × 4.5 µm, seed 102): 2,740 loading steps within 6.7 × 10⁻⁶ GPa; with the old damping also hold, opening and springback to the last printed digit.

**Lists** [ran] — the registered bed (s101, 8 cells) pressed to 9.2 µm needs a room of 24 %, it has 35 %.  At most 4 bodies meet in one cell (limit 6).  (At 4 cells per SE a dense bed needs more pairs than even `--list-fraction 1.0` has room for; the planned cells are not concerned.)

**Numbers and colours** [ran] — a mirror-symmetric stack (one AM on four equal SE) with other colours: every coordinate equal to the bit, both wall rules, 170 and 121 nodes with three or more bodies.  No two masses were equal there.  [read] Bodies of exactly equal mass would be taken in the order of their colours.

**Same colour, same node** [read, ran] — between two paintings two bodies of one colour cannot share a node: more than 4 cells apart at the painting, at most 0.5 cell of travel each until the next, 3 cells of common reach.

**Node law** [ran] — I did not write a solver of my own.  The author's tests of the node law, the colours and the gap pass here too (17 passed, 1 slow one skipped).  Unsolved nodes in the slow press of §3b: 519 of 28 million (`local_gap`), 2,726 of 32 million (`mirror`).

**Restart** [ran] — resumed in the middle of loading, hold and opening: 73 of 73 frames equal in every number (one CPU thread, wall `local_gap`).  A state file cut in half is refused (`BadZipFile`).  A state with other colours is refused; with other rules or another bed too [read: the author's test, not rerun].

**Energy** [ran] — with `local_gap` walls the account of walls and pairs never goes down, frame by frame, over a whole press, hold and opening (smallest step −3 × 10⁻¹¹ of the lid work).

## 5. Not reached

- **GPU** — nothing.  The parallel loops, the memory and the speed are untested.
- **The planned beds** — none was pressed.  Colours and lists (EV2A-05) come from a geometric picture of the pressed bed, not from a run.  My count finds 13 % fewer neighbour pairs than the engine's own painting on a test bed, so the true need is not lower.
- **Rolling and sliding** contacts, opening under shear — only the author's V6 [read].
- **Points per cell, time step**, the touch rule `none` — not attacked.
- **Contact area and coverage** — there is no tool that reads them yet, so there was nothing to break.
- **EV2A-04 in a real bed** — how many AM of a planned bed have SE between them and the lid is not known; I have no outside answer for the thin SE layer, only the condition that a rigid wall lets nothing through.
- From 17:53 on I ran one thread only (another job on the machine), so long beds at 8 cells and more were left out.
