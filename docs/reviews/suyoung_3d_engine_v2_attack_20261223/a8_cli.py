#!/usr/bin/env python3
"""Attack 8: command line, states and receipts, on a tiny bed (the author's own PackedBed numbers: 4 cells, AM 4 of 1.5 um, 3 x 3 x 4.5 um, target 0.15 GPa, Mach 0.04).
Names on the command line choose parts (the first one makes the states the others use); no name = all.

  hold_then_open   planned use "press, hold, later open the lid": RUN --stop-after hold, then RUN --resume <end of hold> --stop-after unload
  phases           the same after loading, and after a run that used up --max-load-steps and goes on with a higher limit
  every_phase      resumed in the middle of loading, hold and opening: the same numbers as without the stop?
  other_program    a state from the middle of loading resumed with another --mach, --target-gpa and --hold-steps: refused, or written down?
  other_code       a state written by an engine with other leads (EDGE_LEAD, TIP_LEAD): refused, or written down?
  stopped_run      a list that becomes too short during the run (--list-fraction): what is left on the disk, can the run go on?
  more_colours     a state resumed with one colour more
  killed_run       SIGTERM in the middle (end of a job's time): what is left on the disk?
  cut_state        a state file cut short
  edited_code      the program file changes while the run is going (scratch copy): which code does the receipt name?
"""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
from contextlib import redirect_stdout

import numpy as np

from lab import OUT, SCRIPTS, eng, write

D = OUT.parent / "states" / "a8"
BED = ["--cells", "4", "--seed", "102", "--lx", "3", "--ly", "3", "--lz", "4.5", "--d-am", "1.5", "--n-am", "4", "--colours", "4", "16", "--touch", "local_gap", "--wall-touch", "local_gap", "--threads", "1"]
STD = ["--target-gpa", "0.15", "--mach", "0.04", "--hold-steps", "200", "--list-fraction", "1.0", "--max-load-steps", "12000"]
LEADS = eng.EDGE_LEAD, eng.TIP_LEAD


def cli(name, *more, std=STD, bed=BED, out=D):
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            rc = eng.main(["RUN", "--name", name, "--out", str(out), *bed, *std, *more])
        last = buf.getvalue().strip().splitlines()[-1]
    except BaseException as exc:
        rc, last = f"{type(exc).__name__}", str(exc)[:200]
    f = Path(out) / f"{name}.json"
    rec = json.loads(f.read_text()) if f.is_file() else None
    short = None if rec is None else dict(status=rec["status"], frames=len(rec["frames"]), first_step=rec["frames"][0]["steps"] if rec["frames"] else None, last_step=rec["frames"][-1]["steps"] if rec["frames"] else None,
                                          phases=sorted({q["phase"] for q in rec["frames"]}), reached_target=rec["schedule"]["reached_target"], steps=[rec["schedule"][k] for k in ("steps_load", "steps_hold", "steps_unload")],
                                          platen_mach=rec["platen_mach"], target_gpa=rec["target_gpa"], leads=rec["rules"]["leads"], resumed_from=rec["resumed_from"])
    return dict(exit_code=rc, last_line=last[:220], receipt=short), rec


def files(name):
    return sorted(p.name for p in D.glob(f"{name}*"))


def step_states(name, below=1e9):
    q = [f for f in files(f"{name}.state_step") if int(f.split("_")[-1].split(".")[0]) < below]
    return sorted(q, key=lambda f: int(f.split("_")[-1].split(".")[0]))


def hold_then_open():
    a, rec = cli("press", "--stop-after", "hold", "--state-every-frames", "40")
    before = (D / "press.json").stat().st_size
    (D / "kept.json").write_text((D / "press.json").read_text())
    b, _ = cli("press", "--stop-after", "unload", "--resume", str(D / "press.state_end_hold.npz"))
    return dict(press_and_hold=a, open_the_lid=b, receipt_bytes_before_and_after=[before, (D / "press.json").stat().st_size])


def loaded():
    return json.loads((D / "kept.json").read_text())["schedule"]["steps_load"]


def phases():
    a, _ = cli("load", "--stop-after", "load", "--resume", str(D / step_states("press", loaded())[-1]))
    b, _ = cli("load_b", "--stop-after", "hold", "--resume", str(D / "load.state_end_load.npz"))
    few, many = ([*STD[:-1], k] for k in ("2000", "12000"))
    s = str(D / step_states("press", 1700)[-1])
    c, _ = cli("limit", "--stop-after", "hold", "--resume", s, std=few)
    d, _ = cli("limit_b", "--stop-after", "hold", "--resume", str(D / "limit.state_end_load.npz"), std=many)
    return dict(stop_after_load=a, then_hold=b, step_limit_used_up=c, on_with_a_higher_limit=d)


def every_phase():
    """Resumed in the middle of loading, of the hold and of the opening: every number of every frame as without the stop?"""
    kept = {q["steps"]: q for q in json.loads((D / "kept.json").read_text())["frames"]}
    _, a = cli("ph_load", "--stop-after", "hold", "--resume", str(D / step_states("press", loaded())[-1]))
    _, b = cli("ph_hold", "--stop-after", "unload", "--state-every-frames", "7", "--resume", str(D / step_states("press")[-1]))
    end = {q["steps"]: q for q in b["frames"]}
    late = [f for f in step_states("ph_hold") if int(f.split("_")[-1].split(".")[0]) > b["frames"][-1]["steps"] - 500][0]
    _, c = cli("ph_open", "--stop-after", "unload", "--resume", str(D / late))
    same = lambda new, old: dict(frames=len(new["frames"]), compared=sum(q["steps"] in old for q in new["frames"]), equal=sum(old.get(q["steps"]) == q for q in new["frames"]), first_step=new["frames"][0]["steps"], phases=sorted({q["phase"] for q in new["frames"]}))
    return dict(from_loading=same(a, kept), from_the_hold=same(b, kept), from_the_opening=same(c, end))


def other_program():
    s = str(D / step_states("press", loaded())[-1])
    a, r = cli("other", "--stop-after", "hold", "--resume", s, "--max-frames", "40", std=["--target-gpa", "0.10", "--mach", "0.01", "--hold-steps", "50", "--list-fraction", "1.0", "--max-load-steps", "12000"])
    text = json.dumps({k: q for k, q in r.items() if k not in ("frames", "bed", "materials", "friction")})
    return dict(state_was_made_with=dict(target_gpa=0.15, mach=0.04, hold_steps=200), resumed=a, old_target_or_mach_in_the_receipt=("0.15" in text) or ("0.04" in text))


def other_code():
    s = str(D / step_states("press", loaded())[1])
    eng.EDGE_LEAD, eng.TIP_LEAD = 0.0, 0.0
    a, _ = cli("leads", "--resume", s, "--max-frames", "3")
    eng.EDGE_LEAD, eng.TIP_LEAD = LEADS
    with np.load(s) as st:
        rules = str(st["rules"])
        names = st.files
    return dict(state_was_made_with_leads=LEADS, resumed=a, arrays_in_the_state=names, rules_in_the_state=rules)


def stopped_run():
    a, rec = cli("short", "--stop-after", "hold", std=["--target-gpa", "0.15", "--mach", "0.04", "--hold-steps", "200", "--list-fraction", "0.45", "--max-load-steps", "12000"])
    return dict(run=a, files=files("short"), list_use_first_and_last=[round(rec["frames"][0]["list_use"], 3), round(rec["frames"][-1]["list_use"], 3)])


def more_colours():
    more = BED.copy()
    more[more.index("--colours") + 2] = "17"
    a, _ = cli("colours", "--resume", str(D / step_states("press")[0]), "--max-frames", "3", bed=more)
    return dict(resumed=a)


def killed_run():
    for f in files("killed"):
        (D / f).unlink()
    p = subprocess.Popen([sys.executable, "-W", "ignore", str(SCRIPTS / "suyoung_3d_engine_v2.py"), "RUN", "--name", "killed", "--out", str(D), *BED, *STD], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    seen = []
    for line in p.stdout:                                   # wait for the second progress line, then stop as a queue does
        if line.startswith("load step"):
            seen.append(line.strip()[:60])
            if len(seen) == 2:
                break
    p.send_signal(signal.SIGTERM)
    p.wait()
    return dict(last_line_before=seen[-1], return_code=p.returncode, files=files("killed"))


def cut_state():
    data = (D / step_states("press")[0]).read_bytes()
    (D / "cut.npz").write_bytes(data[: len(data) // 2])
    return dict(resumed=cli("cut", "--resume", str(D / "cut.npz"), "--max-frames", "3")[0])


def edited_code():
    c = OUT.parent / "states" / "a8_code"
    shutil.rmtree(c, ignore_errors=True)
    c.mkdir(parents=True)
    f = c / "suyoung_3d_engine_v2.py"
    shutil.copy(SCRIPTS / f.name, f)
    sha = lambda: hashlib.sha256(f.read_bytes()).hexdigest()[:12]
    h0 = sha()
    p = subprocess.Popen([sys.executable, "-W", "ignore", str(f), "RUN", "--name", "edited", "--out", str(c), *BED, *STD, "--max-frames", "60"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                         env=dict(os.environ, PYTHONPATH=f"{c}{os.pathsep}{SCRIPTS}"))
    for line in p.stdout:
        if line.startswith("load step"):
            break
    with open(f, "a") as fh:
        fh.write("\n# changed while the run was going\n")
    p.communicate()
    return dict(code_that_ran=h0, code_in_the_receipt=json.loads((c / "edited.json").read_text())["code_sha256"][:12], file_afterwards=sha())


def main():
    parts = (hold_then_open, phases, every_phase, other_program, other_code, stopped_run, more_colours, killed_run, cut_state, edited_code)
    chosen = [q for q in parts if not sys.argv[1:] or q.__name__ in sys.argv[1:]]
    if hold_then_open in chosen:
        shutil.rmtree(D, ignore_errors=True)
    D.mkdir(parents=True, exist_ok=True)
    f = OUT / "a8_cli.json"
    res, t0 = json.loads(f.read_text())["results"] if f.is_file() and len(chosen) < len(parts) else {}, time.time()
    for q in chosen:
        res[q.__name__] = q()
        print(f"[{time.time() - t0:.0f} s] {q.__name__}: {json.dumps(res[q.__name__])}", flush=True)
        write("a8_cli", dict(inputs=dict(bed=BED, program=STD), results=res))


if __name__ == "__main__":
    main()
