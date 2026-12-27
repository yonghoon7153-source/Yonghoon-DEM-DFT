"""Small bed of block 1 (28 grains, 6 cells per electrolyte grain), new solver and new colours, but the gap is not measured.  Development check, 2026-12-28.

Run from the root of the repository:
  python docs/data/suyoung_3d_gap_only_20261228/run_gap_only.py RUN --name gapoff06 --out OUT --arch cpu --threads 1 --cells 6 --seed 101 --lx 4 --ly 4 --lz 5.5 \
      --d-am 2 --n-am 4 --touch none --wall-touch none --mach 0.0025 --target-gpa 0.30 --hold-steps 400 --damp-hold 0.05 --stop-after hold --list-fraction 2
(wallgap06: the same with --wall-touch local_gap)

The engine stops when more than one surface point in a thousand is lost.  A rule that never looks at these points need not stop for them, so they are counted
anew in every step here, as the block runner does for the old rule (choose_old_rule).  Nothing else of the old contact step is taken."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import suyoung_3d_engine_gpu2_run as runner  # noqa: E402
import suyoung_3d_engine_v2 as engine  # noqa: E402

runner.watch(engine)
runner.arithmetic(engine)
frame0 = engine.Engine.frame


def frame(self):
    lost = int(self.n_lost[None])
    self.n_lost[None] = 0
    return dict(frame0(self), surface_points_lost=lost)


engine.Engine.frame = frame
if __name__ == "__main__":
    sys.exit(engine.main(sys.argv[1:]))
