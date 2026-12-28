"""Small bed of block 1 (28 grains), engine v2 as it is, but several grains share one velocity field.  Development check, 2026-12-28.

  python docs/data/suyoung_3d_one_field_20261228/run_one_field.py MODE RUN --name NAME --out OUT --arch cpu --threads 1 --cells 6 --seed 101 --lx 4 --ly 4 --lz 5.5 \
      --d-am 2 --n-am 4 --touch local_gap --wall-touch local_gap --mach 0.0025 --target-gpa 0.30 --hold-steps 400 --damp-hold 0.05 --stop-after hold --list-fraction 2

MODE  one    every grain in one field (the earlier whole-electrode model, but with the active material free)
      seone  each active-material grain in its own field, all electrolyte grains in one field (that model with the active material released)
      own    nothing changed: one field per grain (must repeat block 1)
      sw0.10 one field per grain until lid AND floor carry 0.10 GPa, from there on every grain in one field (any number after sw):
             the last step of the building-block way (small blocks pressed grain by grain, put together, pressed once more as one continuum)

In mode one the engine books every load to the first material, because it reads the material from the field: take the share from the saved state (read_one_field.py)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import suyoung_3d_engine_gpu2_run as runner  # noqa: E402
import suyoung_3d_engine_v2 as engine  # noqa: E402

MODE = sys.argv.pop(1) if len(sys.argv) > 1 else ""
SWITCH = float(MODE[2:]) if MODE.startswith("sw") else None
if MODE not in ("one", "seone", "own") and SWITCH is None:
    sys.exit("first word: one, seone, own or sw<GPa>")
runner.watch(engine)
runner.arithmetic(engine)
begin0 = engine.Engine._begin


def begin(self):
    begin0(self)
    if not self.own_colour:
        raise SystemExit("needs a bed small enough for one field per grain (nothing is painted anew then)")
    field = self.b_colour.to_numpy()
    if MODE == "one":
        field[:] = 0
    elif MODE == "seone":
        se = np.array([m.name != "AM" for m in self.bed.materials])[self.bed.body_material]
        field[se] = field[se].min()
    self.b_colour.from_numpy(field)
    print(f"mode {MODE}: {len(np.unique(field))} velocity fields for {len(field)} grains", flush=True)


frame0 = engine.Engine.frame


def frame(self):
    row = frame0(self)
    if SWITCH is not None and not getattr(self, "switched", False) and min(row["p_lid_gpa"], row["p_floor_gpa"]) >= SWITCH:
        self.b_colour.fill(0)
        self.switched = True
        print(f"SWITCH to one field at step {row['steps']} lid {row['p_lid_gpa']:.4f} floor {row['p_floor_gpa']:.4f} GPa height {row['lid_height_um']:.4f} um", flush=True)
    return row


engine.Engine._begin, engine.Engine.frame = begin, frame
if __name__ == "__main__":
    sys.exit(engine.main(sys.argv[1:]))
