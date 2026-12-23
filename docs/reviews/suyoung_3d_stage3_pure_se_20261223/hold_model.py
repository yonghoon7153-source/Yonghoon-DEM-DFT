"""Two small models of the hold.  DEVELOPMENT_DATA_ONLY, physics_result false.      python3 hold_model.py

1. How long until the lid stands still by the registered rule, and what is left then: the servo alone.  The lid goes down in proportion to the pressure that is missing, and the pressure
   rises by k MPa for every point of porosity the bed gives way.  No waves, no noise, no material: k is not known before the runs (a pilot bed of 24 grains gave about 5).
2. When the lid begins to clatter: waves alone.  A lid that is set going is answered at once with a pressure in proportion to its speed; the wave comes back from the floor.  The servo sees
   the pressure one frame late: of the last frame alone, or a running mean over several."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import make_suyoung_3d_stage3_block as mk
import suyoung_3d_stage3_run as rn

P = mk.plan()
LID, TARGET = P["lids"]["main"], 1e3 * P["target_gpa"]


def way(missing, cells_high, porosity, firm):
    """Points of porosity that the bed loses in one step (0.2 cell is the way of a wave in a step)."""
    slow = LID["mach"] * LID["slow_factor"]
    return (100 - porosity) * 0.2 * min(slow, firm * LID["servo_kp"] * slow * missing / TARGET) / cells_high


def hold(cells_high, k, missing, firm=1.0, porosity=11.5):
    rows = [[0, None, None, porosity]]
    while rows[-1][0] < P["hold_most"]:
        for _ in range(20):
            d = way(missing, cells_high, porosity, firm)
            porosity, missing = porosity - d, missing - k * d
        rows.append([rows[-1][0] + 20, TARGET - missing, TARGET - missing, porosity])
        if rows[-1][0] >= P["still"]["steps"] and rn.stands_still(rows[-502:], P["still"])["met"]:
            steps, left, end = rows[-1][0], missing / k, porosity
            for _ in range(steps):                                                   # as long again
                d = way(missing, cells_high, porosity, firm)
                porosity, missing = porosity - d, missing - k * d
            return f"stands still after {steps:6d} steps, {left:.2f} points left; held twice as long: {end - porosity:.2f} points less"
    return f"does not stand still within {P['hold_most']} steps"


def growth(answer, frames, left, trip):
    """By how much a small deviation grows from frame to frame (below 1: it dies away).
    lid speed  Z v[n] = -answer y[n-1]            answer: what the bed answers at once to the speed that belongs to a missing pressure, divided by that pressure
    servo      y[n] = y[n-1] + (p[n] - y[n-1]) / frames
    lid        p[n] = Z v[n] + 2 q[n]             q: the wave that comes back
    floor      q[n] = left (Z v + q)[n - trip]    left: what remains of a wave after going down and up in 'trip' frames"""
    w = 1.0 / frames
    c = np.zeros(trip + 2)
    c[:2] = 1.0, answer * w - (1.0 - w)
    c[trip:] += -left, left * ((1.0 - w) + answer * w)
    return float(np.abs(np.roots(c)).max())


def left_by_the_damping():
    """What the damping of the hold leaves of a wave after one round trip.  damp_hold: part of critical for the first mode (its period: two round trips) of the bed as it was poured, about
    three times as high as pressed: so it takes a third of what it would take if it went by the pressed height."""
    return math.exp(-math.pi * P["damp_hold"] * P["start_solid"] / (1 - 0.115))


def clatter():
    e, nu = 22.06, 0.36
    stiff, short = e * (1 - nu) / ((1 + nu) * (1 - 2 * nu)), 0.01 * P["target_gpa"]
    solid = stiff * LID["servo_kp"] * LID["slow_factor"] * LID["mach"] * 0.01 / short                               # stress of a plane wave = (density x speed^2) x (lid speed / wave speed)
    damped = left_by_the_damping()
    print(f"a solid block answers a lid that is 1 % short and sets out as registered with {solid:.2f} %; after one round trip the damping of the hold alone leaves {damped:.3f} of a wave")
    for firm in (1.0, 2.0):
        for frames in (1, 2, 4, 10, 20):
            print(f"servo x {firm:g}, mean over {frames:2d} frames: growth per frame, solid block, trips of 11, 35, 47, 70, 94 frames:  no wave comes back " + f"{growth(firm * solid, frames, 0.0, 70):.3f}" + "".join(
                f"  |  {words} " + " ".join(f"{growth(firm * solid, frames, q * damped, t):.4f}" for t in (11, 35, 47, 70, 94)) for words, q in (("a tenth lost besides", 0.9), ("only the hold's damping", 1.0))))


if __name__ == "__main__":
    clatter()
    for bed, high in (("main bed (12 cells, 10 um)", 120), ("twice as high (8 cells, 20 um)", 160)):
        for firm in (1.0, 2.0):
            for k in (3.0, 4.0, 6.0, 8.0):
                for missing in (12.0, 30.0):
                    print(f"{bed}, servo x {firm:g}, {k:g} MPa per point, {missing:g} MPa missing at first: {hold(high, k, missing, firm)}")
