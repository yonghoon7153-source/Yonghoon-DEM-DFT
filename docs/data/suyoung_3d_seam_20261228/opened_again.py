"""The bed pressed in one piece is opened to the load at which the joined bed came to rest, and pressed to 300 MPa once more: what that way does to a bed without any seam.
DEVELOPMENT_DATA_ONLY, physics_result false, 2026-12-31.  How it is read: README.md beside this file (written before the run).

  python opened_again.py OUT       OUT holds `whole` and `join_own` of seam.py.  Leaves opened_whole and again_opened there; the same command goes on from what is there
SEAM_CELLS as in seam.py; SciPy is needed (the tool that opens beds)."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "scripts")]
import seam  # noqa: E402
import suyoung_3d_release_dev as R  # noqa: E402

SPEED = dict(fold_steps=2000, rest_steps=1000)


def main(out, max_frames=None):
    out, pr = Path(out), seam.PROGRAM
    R.E.start("cpu", 1)
    bed = seam.jammed()
    options = dict(seam.RULES, n_colours=seam.E.default_colours(bed))
    rest = seam.frames(out, "join_own")[-1]["p_lid_gpa"]
    done = seam.last_state(out, "opened_whole")
    if done is None or json.loads((out / "opened_whole.json").read_text())["status"] != "OK":
        rec = R.run_bed(bed, out, name="opened_whole", target_gpa=pr["target_gpa"], platen_mach=pr["platen_mach"], slow_at=pr["slow_at"], slow_factor=pr["slow_factor"], hold_steps=pr["hold_steps"],
                        damp_hold=seam.DAMP_HOLD, damp_unload=seam.DAMP_HOLD, stop_after="unload", max_unload_steps=60000, state_every_steps=5000,
                        resume=str(done or seam.last_state(out, "whole", "hold")), allow_change="opened to the load at which the joined bed came to rest",
                        release=R.ReleaseProgram(stops_gpa=(rest,), to_free=False, **SPEED), engine_options=options, max_frames=max_frames)
        print(json.dumps({k: rec["parts"][-1].get(k) for k in ("status", "schedule", "wall_s", "s_per_step")}), flush=True)
        if rec["exit_code"]:
            return rec["exit_code"]
    first = out / "again_opened.first_state.npz"
    if seam.last_state(out, "again_opened") is None:
        st = seam.load(seam.last_state(out, "opened_whole"))
        seam.write_state(first, bed, options, st, float(st["host"][0]), "opened_whole")
    return seam.press(bed, out, "again_opened", options, first, max_frames)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) == 2 else __doc__)
