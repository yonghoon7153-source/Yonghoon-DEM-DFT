DEVELOPMENT_DATA_ONLY, physics_result false.

| problem | line | result | passed |
|---|---|---|---|
| Read-out: AM share of the vertical load inside the small bed, end of the hold | engine and NumPy agree within 1e-4 | off by 9e-05; pressure lid 0.271, inside 0.271, floor 0.270 GPa; AM share lid 0.52, inside 0.94, floor 0.26; by height 0.28 0.46 0.75 0.93 0.97 0.97 0.95 0.85 0.66 0.50 | yes |
| finding, old program: volume of yielding SE points | none | ln det F -7.05e-07 per yielding step (spread 7e-08), points that never yielded -1.6e-05 in 1000 steps; 185 MPa after 10,000 yielding steps | - |
| V0 flight and spin, 5020 steps, 1.00 turn | momentum 1e-5, shape 0.02 cell | momentum 2.5e-06, spin 8.0e-06, shape 0.0128 cell, surface points 0.0128 cell, kinetic energy -0.0 % | yes |
| V1 A, 486 nodes | exact answer 1e-4 | worst 4.2e-06; unsolved 18 (off by up to 9.0e-03), several answers 0 | yes |
| V1 B given order, 600 nodes | renumbering 1e-5 | worst 1.1e-05; unsolved 153 (off by up to 1.1e-01), several answers 11 | NO |
| V1 B heaviest first, 600 nodes | renumbering 1e-5 | worst 0.0e+00; unsolved 118 (off by up to 0.0e+00), several answers 0 | yes |
| V1 C, 432 nodes | 2D solver 1e-4 | worst 3.0e-06; unsolved 5 (off by up to 3.1e-01), several answers 2 | yes |
| V1 D, 12 nodes | manufactured 1e-4 | worst 6.6e-07; unsolved 0 (off by up to 0.0e+00), several answers 0 | yes |
| V2 confined block, 16 cells high, walls 'local_gap' | stress 1 % | lid 0.5 %, floor 0.6 % (worst); walls give way 0.021 cell at 2 % strain; ledger left over +0.0 % | yes |
| V2 confined block, 16 cells high, walls 'none' | stress 1 % | lid 0.3 %, floor 0.3 % (worst); walls give way 0.362 cell at 2 % strain; ledger left over +0.1 % | yes |
| V3 one sphere between plates, 24 cells, rule 'local_gap' | Hertz 5 % from 2 cells | worst 35.8 %; F / Hertz 1.187 at 2, 1.348 at 4; Hertz itself off by +22.7 % … +41.7 % | NO |
| V3 one sphere between plates, 24 cells, rule 'local_gap' | finite elements 5 % from 2 cells | worst 5.1 %, mean -4.1 %; F / F_fe 0.969 at 2, 0.965 at 4; load begins at d = +0.06 cell | NO |
| V5 press and open: one sphere between plates, 24 cells, rule 'local_gap' | work back 95 %, no pull | work back 97.6 %, lowest lid load 0, zero after parting | yes |
| V3 one sphere between plates, 24 cells, rule 'none' | Hertz 5 % from 2 cells | worst 68.9 %; F / Hertz 1.699 at 2, 1.542 at 4; Hertz itself off by +22.7 % … +41.7 % | NO |
| V3 one sphere between plates, 24 cells, rule 'none' | finite elements 5 % from 2 cells | worst 37.7 %, mean +19.1 %; F / F_fe 1.386 at 2, 1.105 at 4; load begins at d = -1.90 cell | NO |
| V5 press and open: one sphere between plates, 24 cells, rule 'none' | work back 95 %, no pull | work back 91.8 %, lowest lid load 0, still under load at the end: not judged | - |
| V3 one sphere between plates, 48 cells, rule 'local_gap' | Hertz 5 % from 2 cells | worst 19.8 %; F / Hertz 1.105 at 2, 1.196 at 4; Hertz itself off by +14.0 % … +23.4 % | NO |
| V3 one sphere between plates, 48 cells, rule 'local_gap' | finite elements 5 % from 2 cells | worst 3.7 %, mean -2.6 %; F / F_fe 0.970 at 2, 0.976 at 4; load begins at d = +0.06 cell | yes |
| V3 one sphere between plates, 48 cells, rule 'none', lid Mach 0.02 | Hertz 5 % from 2 cells | worst 79.6 %; F / Hertz 1.817 at 2; Hertz itself off by +14.1 % … +19.4 % | NO |
| V3 one sphere between plates, 48 cells, rule 'none', lid Mach 0.02 | finite elements 5 % from 2 cells | worst 57.4 %, mean +41.0 %; F / F_fe 1.595 at 2; load begins at d = -2.12 cell | NO |
| V3 two spheres, 24 cells, rule 'local_gap' | Hertz 5 % from 2 cells | worst 39.1 %; F / Hertz 1.223 at 2, 1.378 at 4; Hertz itself off by +22.6 % … +41.5 % | NO |
| V3 two spheres, 24 cells, rule 'local_gap' | finite elements 5 % from 2 cells | worst 2.6 %, mean -1.2 %; F / F_fe 0.998 at 2, 0.987 at 4; load begins at d = +0.07 cell | yes |
| V5 press and open: two spheres, 24 cells, rule 'local_gap' | work back 95 %, no pull | work back 97.9 %, lowest lid load 0, zero after parting | yes |
| V3 two spheres, 24 cells, rule 'none', lid Mach 0.02 | Hertz 5 % from 2 cells | worst 123.2 %; F / Hertz 2.247 at 2, 1.916 at 4; Hertz itself off by +22.8 % … +41.5 % | NO |
| V3 two spheres, 24 cells, rule 'none', lid Mach 0.02 | finite elements 5 % from 2 cells | worst 81.8 %, mean +49.3 %; F / F_fe 1.833 at 2, 1.372 at 4; load begins at d = -0.39 cell | NO |
| V3 two spheres, 48 cells, rule 'local_gap' | Hertz 5 % from 2 cells | worst 22.4 %; F / Hertz 1.139 at 2, 1.219 at 4; Hertz itself off by +14.0 % … +23.3 % | NO |
| V3 two spheres, 48 cells, rule 'local_gap' | finite elements 5 % from 2 cells | worst 1.5 %, mean -0.4 %; F / F_fe 1.000 at 2, 0.995 at 4; load begins at d = +0.05 cell | yes |
| V4 (extra) soft SE sphere, walls 'local_gap' | 12 against 24 cells 5 % | largest change against 24 cells: 8 cells 26.0 %, 12 cells 17.1 %, 16 cells 12.2 % | NO |
| V4 (extra) soft SE sphere, walls 'none' | 12 against 24 cells 5 % | largest change against 24 cells: 8 cells 43.1 %, 12 cells 20.3 %, 16 cells 11.9 % | NO |
| V6 ball rolls on a 30 deg slope, 16 cells, rule 'local_gap' | acceleration 5 % | -4.4 % (a / g 0.2697, exact 0.2821); rim / centre acceleration 0.990; stands at -0.21 cell (Hertz -0.24) | yes |
| V6 ball rolls on a 30 deg slope, 16 cells, rule 'none' | acceleration 5 % | -104.7 % (a / g -0.0133, exact 0.2821); rim / centre acceleration 0.914; stands at +0.09 cell (Hertz -0.24) | NO |
| V6 ball slides on a 60 deg slope, 16 cells, rule 'local_gap' | acceleration 5 % | -2.4 % (a / g 0.6097, exact 0.6247); rim / centre acceleration 0.510; stands at -0.14 cell (Hertz -0.16) | yes |
| V7 small bed, other numbers and colours, rule 'local_gap', walls 'local_gap' | mean D(renumber) <= max D(shake) | renumbered 0, 0, 0 kPa, shaken 0.316, 0.231, 0.371 kPa (rms over the pressing, end 666 MPa); old rule: recoloured 358 kPa, shaken 0.502 kPa; lid height at 0.30 GPa base 2.245 um, old_base 3.031 um, old_volume 3.031 um | yes |

V3, both touch rules side by side

| problem | cells | rule | lid Mach | load begins at d | F / F_fe at d = 1 | 2 | 3 | 4 cells | worst, d >= 2 | mean, d >= 2 | work back |
|---|---|---|---|---|---|---|---|---|---|---|---|
| one sphere, walls | 24 | local_gap | 0.01 | +0.06 | 1.014 | 0.969 | 0.965 | 0.965 | 5.1 % | -4.1 % | 97.6 % |
| one sphere, walls | 24 | none | 0.01 | -1.90 | 2.149 | 1.386 | 1.190 | 1.105 | 37.7 % | +19.1 % | 91.8 % |
| one sphere, walls | 48 | none | 0.02 | -2.12 | 2.643 | 1.595 | 1.305 | - | 57.4 % | +41.0 % | - |
| one sphere, walls | 48 | local_gap | 0.01 | +0.06 | 1.027 | 0.970 | 0.978 | 0.976 | 3.7 % | -2.6 % | - |
| two spheres | 24 | none | 0.02 | -0.39 | 2.963 | 1.833 | 1.522 | 1.372 | 81.8 % | +49.3 % | - |
| two spheres | 24 | local_gap | 0.01 | +0.07 | 1.047 | 0.998 | 0.994 | 0.987 | 2.6 % | -1.2 % | 97.9 % |
| two spheres | 48 | local_gap | 0.01 | +0.05 | 1.037 | 1.000 | 0.998 | 0.995 | 1.5 % | -0.4 % | - |

History: wall rule 'mirror', taken out of the engine in v2.1 (it fed energy into a held bed and let AM reach the wall through the SE).  Made with the engine of the commits 130e29ec2 (sha256 056db0755b08...), f2a07ca0f (sha256 8c173e09df6e...)

| problem | line | result | passed |
|---|---|---|---|
| V2 confined block, 16 cells high, walls 'mirror' | stress 1 % | lid 0.3 %, floor 0.3 % (worst); walls give way -0.000 cell at 2 % strain; ledger left over +0.0 % | yes |
| V3 one sphere between plates, 24 cells, rule 'mirror' | Hertz 5 % from 2 cells | worst 40.9 %; F / Hertz 1.220 at 2, 1.388 at 4; Hertz itself off by +22.7 % … +41.7 % | NO |
| V3 one sphere between plates, 24 cells, rule 'mirror' | finite elements 5 % from 2 cells | worst 1.0 %, mean -0.4 %; F / F_fe 0.995 at 2, 0.994 at 4; load begins at d = +0.06 cell | yes |
| V5 press and open: one sphere between plates, 24 cells, rule 'mirror' | work back 95 %, no pull | work back 96.9 %, lowest lid load 0, zero after parting | yes |
| V3 one sphere between plates, 48 cells, rule 'mirror' | Hertz 5 % from 2 cells | worst 22.7 %; F / Hertz 1.133 at 2, 1.224 at 4; Hertz itself off by +14.0 % … +23.4 % | NO |
| V3 one sphere between plates, 48 cells, rule 'mirror' | finite elements 5 % from 2 cells | worst 1.3 %, mean +0.0 %; F / F_fe 0.994 at 2, 0.999 at 4; load begins at d = +0.06 cell | yes |
| V4 (extra) soft SE sphere, walls 'mirror' | 12 against 24 cells 5 % | largest change against 24 cells: 8 cells 40.2 %, 12 cells 15.6 %, 16 cells 8.7 % | NO |
| V4 (extra) soft SE sphere, walls 'none' | 12 against 24 cells 5 % | largest change against 24 cells: 8 cells 43.1 %, 12 cells 20.3 %, 16 cells 11.9 % | NO |
| V7 small bed, other numbers and colours, rule 'local_gap', walls 'mirror' | mean D(renumber) <= max D(shake) | renumbered 0 kPa, shaken - kPa (rms over the pressing, end 650 MPa); old rule: recoloured - kPa, shaken - kPa; lid height at 0.30 GPa base 2.225 um | - |
