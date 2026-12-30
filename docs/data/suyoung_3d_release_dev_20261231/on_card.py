"""The tests of the release tool (scripts/test_suyoung_3d_release_dev.py) with the lines they have, on a graphics card or on several processor threads instead of one thread.
DEVELOPMENT_DATA_ONLY.

    python on_card.py cuda            on the card (GPU_MEM_GB, default 6)
    python on_card.py cpu2            on two threads
    python on_card.py cuda Ties       chosen classes or tests

What compares bit for bit is left out (BITS: the order in which threads add up changes the last digits), and what needs no Taichi or needs SciPy.  Several threads run the loops that a card runs:
with atomic additions, not the plain ones of one thread.  The jobs of the release stage run this on their card before the first bed (scripts/suyoung_3d_stage5_release_run.py)."""
import os
from pathlib import Path
import sys
import time
import unittest

sys.path.insert(0, os.environ.get("SUYOUNG_SCRIPTS") or str(Path(__file__).resolve().parents[3] / "scripts"))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
import test_suyoung_3d_release_dev as Q  # noqa: E402

Q.BITS = False
NAMES = ["Guard", "NodeLaw", "Stress", "Opening.test_a_yielded_block_on_the_way_down", "Ties.test_tied_they_are_one_piece", "Ties.test_without_ties_they_part_at_once", "Ties.test_they_part_at_the_strength",
         "Ties.test_the_energy_it_takes_and_then_they_are_free", "Ties.test_coming_together_does_not_wear_them"]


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
