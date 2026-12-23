#!/usr/bin/env python3
"""If the numbers of the grains did nothing at all, how often would the numbering line of V7 still be missed?  Arithmetic only, no simulation of a bed.

Every run = the same course + its own small disturbance (independent, same size, in d directions).  D = root mean square difference of two runs.
"""
import numpy as np

rng, N = np.random.default_rng(2), 400_000
for d in (1, 2, 5):
    x = rng.normal(size=(N, 8, d))                            # 0 base, 1 again, 2-4 renumbered, 5-7 shaken
    D = lambda i: np.sqrt(((x[:, 0] - x[:, i]) ** 2).mean(-1))
    one, three = D(2) / np.maximum(D(1), D(5)), np.mean([D(i) for i in (2, 3, 4)], 0) / np.max([D(i) for i in (1, 5, 6, 7)], 0)
    say = lambda r: ", ".join(f"by more than {q} x: {100 * np.mean(r > q):.1f} %" for q in (1, 2, 3, 10))
    print(f"disturbance in {d} direction(s)\n  block 2, one renumbered against repeat and shaken: missed {say(one)}\n  block 1, mean of three renumbered against repeat and three shaken: missed {say(three)}")
