"""How long until the lid stands still by the registered rule, and what is left then.  DEVELOPMENT_DATA_ONLY, physics_result false.

The servo of the hold alone: the lid goes down in proportion to the pressure that is missing, and the pressure rises by k MPa for every point of porosity the bed gives way.  No waves, no
noise, no material: k is not known before the runs (a pilot bed of 24 grains gave about 5).      python3 hold_model.py"""
import sys
from pathlib import Path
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


if __name__ == "__main__":
    for bed, high in (("main bed (12 cells, 10 um)", 120), ("twice as high (8 cells, 20 um)", 160)):
        for firm in (1.0, 2.0):
            for k in (3.0, 4.0, 6.0, 8.0):
                for missing in (12.0, 30.0):
                    print(f"{bed}, servo x {firm:g}, {k:g} MPa per point, {missing:g} MPa missing at first: {hold(high, k, missing, firm)}")
