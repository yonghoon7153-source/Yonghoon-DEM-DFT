"""The tests of the shear tool (scripts/test_suyoung_3d_shear_dev.py) with the lines they have, on a graphics card or on several processor threads instead of one thread.  DEVELOPMENT_DATA_ONLY.

    python on_card.py cuda            on the card (GPU_MEM_GB, default 6)
    python on_card.py cpu3            on three threads
    python on_card.py cuda Plates     chosen classes or tests

What compares bit for bit is left out (the order in which threads add up changes the last digits), and what needs no Taichi.  Several threads run the loops that a card runs: with atomic
additions, not the plain ones of one thread.

One line is wider here than in the tests (set on 2026-12-30, before any run on a card): LINE_COAST, the part of its sideways speed that a bed loses in 240 damped steps, 1e-5 instead of 1e-6.
It is there to show that the damping takes no sideways speed (it would take 0.9 of it); what is left is the rounding of the float32 transfer, which that test uses: 1.1e-6 with
TI_FAST_MATH=0 as the runs on the card have it, and a card adds about 1e-8 in every step (SELF-272).  The beds are pressed with the float64 transfer."""
import os
from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, os.environ.get("SUYOUNG_SCRIPTS") or str(Path(__file__).resolve().parents[3] / "scripts"))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
import test_suyoung_3d_shear_dev as Q  # noqa: E402

Q.LINE_COAST = 1e-5
NAMES = ["NodeLaw", "Brake", "Shear", "Damping", "SlipLimit", "Yield", "Roll", "Bed.test_x_and_y_are_alike", "Bed.test_momentum_and_energy", "PartCover", "Plates.test_no_reading_counts_the_plates",
         "Plates.test_loads_by_grain", "Plates.test_the_shear_reaches_the_bed", "Layer", "Book"]


def main(where, names):
    real = Q.E.start
    if where == "cuda":
        Q.E.start = lambda arch="cpu", threads=None, gpu_mem_gb=None: real("cuda", gpu_mem_gb=float(os.environ.get("GPU_MEM_GB", 6)))
    else:
        Q.E.start = lambda arch="cpu", threads=None, gpu_mem_gb=None: real("cpu", threads=int(where.removeprefix("cpu")))
    t = time.time()
    r = unittest.TextTestRunner(verbosity=2, stream=sys.stdout).run(unittest.defaultTestLoader.loadTestsFromNames(names or NAMES, Q))
    print(f"\nON {where}: {r.testsRun} tests, {len(r.failures)} wrong numbers, {len(r.errors)} crashes, {time.time() - t:.0f} s")
    return 0 if r.wasSuccessful() else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2:]))
