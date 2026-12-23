"""The items of one GPU job, stage 2 of the Suyoung 3D engine v2: one after the other, each in a process of its own.  DEVELOPMENT_DATA_ONLY, physics_result false.

The paste-in blocks (scripts/make_suyoung_3d_engine_gpu2_blocks.py) write this file as gpu2_run.py into the run folder, next to plan.json; the engine and the
problem scripts of the fixed commit lie under code/.  What the items are for and their lines: docs/reviews/suyoung_3d_engine_v2_20261222/gpu_stage2_20261223/plan.md.

  job LANE [--retry]          items of a lane that are not finished (--retry: also those that failed).  SIGTERM (the queue sends it before the time is up) goes on to the running item: a bed saves
                              its state, anything else is simply done again.  The next job of the lane goes on from there
  lanes [--retry]             lanes with something left to do
  status                      first the gates, one line per lane, and what the diagnosis found; then one line per item
  pack OUT.tgz [--partial]    everything but the states in one tar file, without the names of this machine
  probe cuda                  does Taichi compute on the card?
  problem SCRIPT ..           one known problem, unchanged, with a clock
  bed [--old-rule] .. RUN ..  the engine's own command line with the same clock; --old-rule = the contact step of the old program (the command line cannot choose it)
  springback ..               height of the grains at the end of the hold and after the opening

Arithmetic: an item with TI_FAST_MATH=0 in its 'env' computes precisely (Taichi's fast_math off).  The process that computes looks up after Taichi's start what it really
has, stops if that is not what was asked for, and writes it into clock, receipt and ledger.
Transfer: whether the engine's way points -> grid -> points is in float32 ('single') or float64 ('double').  A bed is told on its command line, a known problem by this runner
('transfer' in the item; its script does not know of the choice).  Every engine that runs is asked which one it has: that stands in clock and ledger, another one than asked for is
a failure, and a gate counts as met only for the transfer asked for now.
Diagnosis: an item with 'diagnosis' measures causes, it has no line.  It keeps nothing back, whatever becomes of it, and what it wrote before breaking off is packed.
Gate: an item with 'gate' is a known problem that is judged here as soon as it is computed, by the lines and the code of the judge (known_lines).  When a line is not met, or
the problem breaks down, nothing after it in its lane is started.  A gate that was met with the arithmetic asked for is not asked again when the job goes on.

Exit code of a job: 0 all items of the lane finished, 1 some failed and nothing else can be done, 3 refused at the door (nothing computed), 4 its gate stayed shut (nothing
after it was started), 75 cut short: go on with another job.
There is no exclamation mark in this file: it travels inside a shell block.
"""
import argparse
import getpass
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tarfile
import time

RUN = Path(__file__).resolve().parent
OUT, CODE, BEDS = RUN / "out", RUN / "code", RUN / "out" / "beds"
PROBLEMS = CODE / "docs/reviews/suyoung_3d_engine_v2_20261222/known_solutions"
FINISHED = ("DONE", "NOT_REACHED")                  # NOT_REACHED: the bed used up its step limit before the target; that is an answer, not a cut
STOPPED = ("FAILED", "NOT_MET")                     # FAILED: it broke down.  NOT_MET: a gate was computed and a line was not met
CUT, AT_THE_DOOR, SHUT = 75, 3, 4
TEXT = (".json", ".jsonl", ".csv", ".log", ".out", ".txt")


def read(path):
    return json.loads(Path(path).read_text())


def write(path, doc):
    """Whole or not at all (four jobs may work in one folder)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    beside = path.with_name(f"{path.name}.{socket.gethostname()}.{os.getpid()}.tmp")
    beside.write_text(doc if isinstance(doc, str) else json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    os.replace(beside, path)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for part in iter(lambda: fh.read(1 << 22), b""):
            h.update(part)
    return h.hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def plan():
    return read(RUN / "plan.json")


def ledger(name):
    p = OUT / "items" / f"{name}.json"
    return read(p) if p.is_file() else dict(item=name, status="NEW", attempts=[], room={}, states=[])


def note(rec):
    write(OUT / "items" / f"{rec['item']}.json", rec)


# --- lines of the known problems: the runner asks them at a gate, the judge over the whole return.  One number, one code -------------------------------------------

LINES = dict(momentum=1e-5, shape_cells=0.02,       # [design V0]
             block_stress=0.01,                     # [design V2]
             sphere_force=0.05,                     # [design V3], against the finite-element force (decision Q2 of 2026-12-23), from 2 cells of depth on
             work_back=0.95,                        # [design V5]
             gpu_cpu_mpa=0.1)                       # [plan.md 1 A, settled 2026-12-23 before any result] 1/30 of the 1 % at which a pressure of 0.30 GPa is read
V7_FRAMES = 360                                     # of the script v7_numbering.py, new rule


def largest(values):
    """The largest, or no number at all when one of them is none (max() would pass over it)."""
    values = [float(q) for q in values]
    return max(values) if all(math.isfinite(q) for q in values) else math.nan


def read_csv(text):
    import numpy as np
    rows = [q for q in text.splitlines() if q and not q.startswith("#")]
    a = np.array([[float(c) for c in q.split(",")] for q in rows[1:]])
    return {k: a[:, i] for i, k in enumerate(rows[0].split(","))}


def difference(a, b):
    """(root mean square, largest) difference of the lid pressure of run b from run a, GPa, at the same lid height, over the pressing.  a, b = (heights falling, pressures).
    Where both have the same heights this is the frame-by-frame difference of V7."""
    import numpy as np
    (ha, pa), (hb, pb) = ((np.asarray(q, float) for q in r) for r in (a, b))
    use = (hb <= ha.max()) & (hb >= ha.min())
    d = pb[use] - np.interp(-hb[use], -ha, pa)
    return float(np.sqrt(np.mean(d ** 2))), float(np.abs(d).max())


def frames_missing(item, table):
    """Words when the small bed stopped before its last frame, else None.  (Its script says so in its log and ends as if nothing had happened.)"""
    n = len(table["p_lid_gpa"])
    return f"{n} 프레임에서 멈춤" if n < item.get("set", {}).get("FRAMES", V7_FRAMES) else None


def known_lines(item, result, cpu=None, more=""):
    """The lines of one known problem: [{item, line, value, met}].  result: 'result' of its receipt, for the small bed its table; cpu: the same of the processor (the small
    bed needs it, for the others it is told beside the value); more: words after the value."""
    q, c = result, cpu
    beside = lambda words: f" (CPU {words(c)})" if c is not None else ""
    row = lambda name, line, value, met: dict(item=name, line=line, value=value + more, met=bool(met))
    if item["script"] == "v0_flight.py":
        p = lambda d: f"{d['momentum_change']:.1e}"
        return [row("V0 운동량의 변화", f"≤ {LINES['momentum']:g}", p(q) + beside(p), q["momentum_change"] <= LINES["momentum"]),
                row("V0 모양의 변화", f"≤ {LINES['shape_cells']:g} 칸", f"{q['shape_cells']:.4f} 칸" + beside(lambda d: f"{d['shape_cells']:.4f}"), q["shape_cells"] <= LINES["shape_cells"])]
    if item["script"] == "v2_block.py":
        worst = lambda d: largest([d["lid_worst"], d["floor_worst"]])
        return [row("V2 응력 (손으로 푼 해와의 가장 큰 차)", f"≤ {100 * LINES['block_stress']:g} %", f"{100 * worst(q):.2f} %" + beside(lambda d: f"{100 * worst(d):.2f} %"), worst(q) <= LINES["block_stress"])]
    if item["script"] == "v3_spheres.py":
        cells = item["args"][item["args"].index("--cells") + 1]
        back, pulls = q.get("work_back", math.nan), q.get("lowest_lid_load", math.nan) < 0 or not q.get("lid_load_at_end", math.nan) == 0        # (missing when it stopped while pressing)
        return [row(f"V3 공 둘 {cells} 칸: 힘 ↔ 유한요소 (2 칸부터 가장 큰 차)", f"≤ {100 * LINES['sphere_force']:g} %", f"{100 * q['worst_against_fe']:.2f} %" + beside(lambda d: f"{100 * d['worst_against_fe']:.2f} %"),
                    q["worst_against_fe"] <= LINES["sphere_force"] and not q["stopped"]),
                row("V5 같은 공 둘을 눌렀다 떼기: 되돌아온 일", f"≥ {100 * LINES['work_back']:g} % · 당기지 않음",
                    f"{100 * back:.1f} %" + beside(lambda d: f"{100 * d['work_back']:.1f} %") + f" · {'당김' if pulls else '당기지 않음'}" if math.isfinite(back) else f"떼지 못하고 멈춤: {q['stopped'][:60]}",
                    back >= LINES["work_back"] and not pulls)]
    if item["script"] == "v7_numbering.py":
        rms, top = difference((c["lid_height_um"], c["p_lid_gpa"]), (q["lid_height_um"], q["p_lid_gpa"]))
        return [row("작은 침대: GPU 와 CPU 의 뚜껑 압력 차", f"≤ {LINES['gpu_cpu_mpa']:g} MPa", f"{1e6 * rms:.3g} kPa (한 프레임의 가장 큰 차 {1e6 * top:.3g} kPa · 끝 압력 {1e3 * c['p_lid_gpa'][:len(q['p_lid_gpa'])][-20:].mean():.0f} MPa)",
                    1e3 * rms <= LINES["gpu_cpu_mpa"])]
    raise ValueError(f"no lines for {item['script']}")


# --- which arithmetic ---------------------------------------------------------------------------------------------------------------------------------------------

ARITHMETIC = {True: "빠른 셈", False: "정밀한 셈"}


def asked_fast_math(item):
    """What the plan asks of this item: False = precise (TI_FAST_MATH=0 in its surroundings), None = nothing, Taichi's own setting."""
    q = item.get("env", {}).get("TI_FAST_MATH")
    return None if q is None else bool(int(q))


def fast_math_here():
    """What Taichi has in this process; None where it cannot tell."""
    import taichi as ti
    q = getattr(getattr(ti, "cfg", None), "fast_math", None)
    return None if q is None else bool(q)


def arithmetic(eng):
    """Looks up the arithmetic right after Taichi's start and writes it into every part of the engine's receipts.  A process that was told to compute precisely and finds the
    fast arithmetic on stops there, before its first step."""
    start0, begin0 = eng.start, eng.RunFiles.begin

    def start(*a, **k):
        start0(*a, **k)
        asked = os.environ.get("TI_FAST_MATH")
        if asked and not fast_math_here() is bool(int(asked)):
            raise SystemExit(f"OTHER_ARITHMETIC: asked for with TI_FAST_MATH={asked}, but Taichi computes with fast_math={fast_math_here()}")
    eng.start = start
    eng.RunFiles.begin = lambda self, head, entry: begin0(self, head, dict(entry, fast_math=fast_math_here()))


# --- which transfer -----------------------------------------------------------------------------------------------------------------------------------------------

def asked_transfer(item):
    """What the plan asks of the engines of this item: 'single' or 'double'; None = nothing (a script that chooses itself, or a plan of before there was a choice)."""
    a = item.get("args", [])
    return a[a.index("--transfer") + 1] if "--transfer" in a else item.get("transfer")


def choose_transfer(eng, transfer):
    """Every engine that the known problem makes in this process."""
    make = eng.Engine.__init__

    def init(self, *a, **k):
        make(self, *a, **dict({"transfer": transfer}, **k))
    eng.Engine.__init__ = init


# --- the diagnosis ------------------------------------------------------------------------------------------------------------------------------------------------

FLIGHTS = dict(as_it_is="지금 그대로", true_quotient="나눗셈만 바르게", double_sums="합만 배정밀도 (나눗셈은 빠른 것)", double_sums_true_quotient="합과 나눗셈", double="고친 엔진",
               double_and_point_speeds="고친 엔진 + 점 속도도", mixed_points="점의 차례를 섞음", no_spin="회전 없음", other_mass="무게 1.5 배")
SHARES = dict(quotient="나눗셈", sums="단정밀도 합", light="가벼운 마디", gather="모으기", weights="무게 합", all="모두", all_with_transfer_double="고친 엔진의 모두")


def cause(d):
    """Which cause do the numbers of the diagnosis name?  The rule was written before anything of it ran on a card (plan2c.md): the loss is that of blocks 1 and 2 again
    (at least half of it), one part of the step carries two thirds of it, and the flight in which only the quotient is made true agrees (a third is left, or two thirds)."""
    flights, share = d.get("flights", {}), {k: q["mean"] for k, q in d.get("account", {}).items() if isinstance(q, dict)}
    if not ("as_it_is" in flights and "true_quotient" in flights and share):
        return "아직 모름 (재는 것이 끝나지 않았다)"
    lost, left = (flights[k]["momentum_per_step"] for k in ("as_it_is", "true_quotient"))
    if not abs(lost) >= 5e-9:
        return f"줄어듦이 되풀이되지 않음 (걸음마다 {lost:+.1e})"
    if share["quotient"] / lost >= 2 / 3 and abs(left) <= abs(lost) / 3:
        return "나눗셈 (운동량 ÷ 질량)"
    if share["sums"] / lost >= 2 / 3 and left / lost >= 2 / 3:
        return "단정밀도 합"
    return "하나로 가르지 못함 (표를 볼 것)"


def diagnosis_words(d):
    """Three lines for the screen."""
    f, a = d.get("flights", {}), d.get("account", {})
    ms = [f[k]["ms_per_step"] for k in ("as_it_is", "double") if k in f]
    return (["  공 · 걸음마다 운동량의 변화: " + " · ".join(f"{w} {f[k]['momentum_per_step']:+.1e}" for k, w in FLIGHTS.items() if k in f)] if f else []) + (
        ["  한 걸음을 나눠 보면: " + " · ".join(f"{w} {a[k]['mean']:+.1e}" for k, w in SHARES.items() if k in a)] if a else []) + (
        [f"  까닭 = {cause(d)}" + (f" · 한 걸음 (공): 지금 → 고친 엔진 {ms[0]:.2f} → {ms[1]:.2f} ms" if len(ms) == 2 and all(ms) else "")])


def arm_words(clock, steps):
    """What the first steps of the registered bed say about a whole arm."""
    ms, used = 1e3 * clock["median_s_per_step"], clock.get("card_memory_used_mib")
    return (f"등록 침대의 처음 {clock['steps']} 걸음: 걸음마다 {ms:.1f} ms" + (f" · 카드 메모리 {used / 1024:.1f} GiB" if used else "")
            + f" → 팔 하나 약 {ms * steps / 3.6e6:.1f} 시간 ({steps // 10000} 만 걸음으로 친 산술)")


def result_of(name):
    """What a known problem has written so far; None: nothing yet, or it is writing at this very moment."""
    f = sorted((OUT / name).glob("*.json"))
    try:
        return read(f[0])["result"] if len(f) == 1 else None
    except (OSError, ValueError):
        return None


# --- items and lanes -----------------------------------------------------------------------------------------------------------------------------------------------

def blocked(p, state):
    """Items that are not started because something before them failed: a 'must' or a gate of their lane, or one they follow.  state: {item: status}.  (The judge asks this too.)"""
    out = []
    for names in p["lanes"].values():
        over = False
        for name in names:
            item = p["items"][name]
            if state[name] in STOPPED:
                over = over or bool(item.get("must") or item.get("gate"))
            elif state[name] not in FINISHED and (over or any(state[q] in STOPPED or q in out for q in item.get("after", []))):
                out.append(name)
    return out


def of_another_plan():
    """What is wrong when out/ holds results of another plan (a newer block pasted over an older run): nothing of the two may be mixed."""
    f = OUT / "plan.sha256"
    if f.is_file() and not f.read_text().strip() == sha256(RUN / "plan.json"):
        return "이 폴더의 out/ 에는 다른 계획으로 낸 결과가 있다 — 폴더의 이름을 바꿔 두고 블록을 다시 붙이기"
    return None


def state_of(name, item):
    """Status of an item.  A gate counts as met only with its lines on record and with the arithmetic and the transfer that are asked for now; else it has still to be asked."""
    rec, asked, transfer = ledger(name), asked_fast_math(item), asked_transfer(item)
    if item.get("gate") and rec["status"] == "DONE" and not (rec.get("lines") and all(q["met"] for q in rec["lines"]) and (asked is None or rec.get("fast_math") is asked) and (transfer is None or rec.get("transfer") == transfer)):
        return "NEW"
    return rec["status"]


def states_of(p):
    return {name: state_of(name, p["items"][name]) for names in p["lanes"].values() for name in names}


def shut_gates(p, lane):
    """The gates of a lane that keep the rest of it from being started."""
    return [name for name in p["lanes"][lane] if p["items"][name].get("gate") and state_of(name, p["items"][name]) in STOPPED]


# --- one item ----------------------------------------------------------------------------------------------------------------------------

def receipt_of(engine_name):
    p = BEDS / f"{engine_name}.json"
    return read(p) if p.is_file() else None


def files_of(engine_name):
    """Files of one run of the engine (num_base, not num_base_open0)."""
    return sorted(p for p in BEDS.glob(f"{engine_name}.*") if re.fullmatch(re.escape(engine_name) + r"\.(json|part\d+\..+)", p.name))


def end_state(engine_name, phase):
    """The state at the end of a phase of another run (of the last part that wrote one)."""
    found = [(int(m.group(1)), p) for p in files_of(engine_name) for m in [re.fullmatch(re.escape(engine_name) + rf"\.part(\d+)\.state_end_{phase}\.npz", p.name)] if m]
    return max(found)[1] if found else None


def go_on_from(item, engine_name):
    """State to go on from, None = from the start.  Leftovers of a start that was killed before its first state are put aside: the engine refuses a used name."""
    rec = receipt_of(engine_name)
    if rec is not None and rec.get("go_on_from"):
        return BEDS / rec["go_on_from"]
    left = files_of(engine_name)
    if left:
        aside = OUT / "put_aside" / f"{engine_name}.{int(time.time())}"
        aside.mkdir(parents=True)
        for p in left:
            os.replace(p, aside / p.name)
    if item.get("opens"):
        state = end_state(item["opens"], "hold")
        if state is None:
            raise FileNotFoundError(f"no state at the end of the hold of {item['opens']}")
        return state
    return None


def command(name, item, rec, arch):
    """The command of the next attempt, with paths as seen from the run folder."""
    py, clock = [sys.executable, "-B"], f"out/clock/{name}.{len(rec['attempts']) + 1}.json"
    if item["kind"] == "tests":
        return py + ["code/scripts/test_suyoung_3d_engine_v2.py", *item["args"], "--selftest"]
    if item["kind"] == "volume":
        return py + ["volume_unit_arch.py", *item["args"]]
    if item["kind"] == "problem":
        change = [q for k, v in item.get("set", {}).items() for q in ("--set", f"{k}={json.dumps(v)}")]
        return py + ["gpu2_run.py", "problem", item["script"], "--clock", clock, *(["--transfer", item["transfer"]] if item.get("transfer") else []), *change, "--", "--arch", arch, "--out", f"out/{name}", *item["args"]]
    if item["kind"] == "springback":
        return py + ["gpu2_run.py", "springback", "--out", f"out/{name}/{name}.json", "--held", item["held"], "--opened", *item["opened"], "--bed", json.dumps(item["of"])]
    if item["kind"] == "bed":
        engine_name = item.get("name", name)
        state = go_on_from(item, engine_name)
        room = [q for k in ("list-fraction", "colours") if k in rec["room"] for q in (f"--{k}", *map(str, rec["room"][k]))]
        return py + ["gpu2_run.py", "bed", "--clock", clock] + (["--old-rule"] if item.get("old_rule") else []) + ["--", "RUN", "--name", engine_name, "--out", "out/beds", "--arch", arch, *item["args"], *room] + (
            ["--resume", f"out/beds/{state.name}"] if state else [])
    raise ValueError(f"unknown kind {item['kind']}")


def more_room(message, rec):
    """After exit code 4 the engine says what it needs; the same run goes on with more of it (its numbers do not depend on the room).  False: nothing to do."""
    m = re.search(r"LIST_FULL: .*?list_fraction ([\d.]+) at least", message)
    if m:
        rec["room"]["list-fraction"] = [round(1.3 * float(m.group(1)) + 0.05, 2)]
        return True
    m = re.search(r"COLOURS_NOT_ENOUGH: needed now (.+?); there ([\d, ]+)", message)
    if m:
        need, there = [int(q) for q in re.findall(r"(\d+)(?:,|$)", m.group(1))], [int(q) for q in m.group(2).split(",")]
        rec["room"]["colours"] = [max(t, n + 2) if n > t else t for n, t in zip(need, there)]
        return len(need) == len(there)
    return False


def last_words(log, n=4000):
    p = Path(log)
    if not p.is_file():
        return ""
    with open(p, "rb") as fh:
        fh.seek(0, 2)
        fh.seek(max(0, fh.tell() - n))
        return fh.read().decode("utf-8", "replace")


def tidy(item, engine_name):
    """After a finished bed: the states on the way have done their work; those at the end of a phase stay, with their fingerprint in the ledger, and so does the one a later
    run could go on from (a bed that used up its steps)."""
    kept, last = [], (receipt_of(engine_name) or {}).get("go_on_from")
    for p in files_of(engine_name):
        if p.suffix == ".npz":
            if (".state_end_" in p.name or p.name == last) and item.get("keep_states", True):
                kept.append(dict(file=p.name, bytes=p.stat().st_size, sha256=sha256(p)))
            else:
                p.unlink()
    return kept


def ask_at_the_gate(name, item):
    """The lines of the judge, asked of what this problem has just written."""
    f = sorted((OUT / name).glob("*.csv" if item["script"] == "v7_numbering.py" else "*.json"))
    if not len(f) == 1:
        raise ValueError(f"{len(f)} results in out/{name}, 1 wanted")
    if f[0].suffix == ".json":
        return known_lines(item, read(f[0])["result"])
    table = read_csv(f[0].read_text())
    if frames_missing(item, table):
        raise ValueError(frames_missing(item, table))
    return known_lines(item, table, cpu=read_csv((CODE / item["cpu_file"]).read_text()))


def run_item(name, item, arch, came, child):
    """One item to its end, to a failure or to the signal.  Returns its record."""
    rec = ledger(name)
    rec["status"] = "RUNNING"
    rec.pop("lines", None)
    for q in item.get("after", []) if not rec["attempts"] else []:
        rec["room"].update(ledger(q).get("room", {}))                                # the engine does not take a state into a run with fewer colours
    env = dict(os.environ, ARCH=arch, OUT_JSON=f"out/{name}/{name}.json", **item.get("env", {}))
    for folder in ("logs", "clock", "beds", name):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    for _ in range(8):
        log = OUT / "logs" / f"{name}.{len(rec['attempts']) + 1}.log"
        try:
            cmd = command(name, item, rec, arch)
        except FileNotFoundError as exc:
            rec.update(status="FAILED", why=str(exc))
            break
        t0 = time.monotonic()
        rec["attempts"].append(dict(job=os.environ.get("SLURM_JOB_ID"), started=now(), log=log.name, command=["python", *cmd[1:]]))
        note(rec)
        print(f"[{now()}] {name}: attempt {len(rec['attempts'])}", flush=True)
        with open(log, "wb") as fh:
            child[0] = subprocess.Popen(cmd, cwd=RUN, env=env, stdout=fh, stderr=subprocess.STDOUT)
        if came:                                                                     # the signal came while the process was being made
            child[0].send_signal(signal.SIGTERM)
        code = child[0].wait()
        rec["attempts"][-1].update(ended=now(), seconds=round(time.monotonic() - t0, 1), exit_code=code, cut=bool(came))
        if came and not code == 0:
            rec["status"] = "CUT"
            break
        engine_name = item.get("name", name)
        said = ((receipt_of(engine_name) or {}).get("status") or "") if item["kind"] == "bed" else ""
        if item["kind"] == "bed" and code == 4 and more_room(said + " " + last_words(log), rec):
            continue
        rec["status"] = "DONE" if code == 0 else "NOT_REACHED" if item["kind"] == "bed" and code == 3 else "FAILED"
        rec["why"] = "" if code == 0 else said or last_words(log, 600).strip()[-600:]
        if item["kind"] in ("problem", "bed"):
            clock, asked, transfer = OUT / "clock" / f"{name}.{len(rec['attempts'])}.json", asked_fast_math(item), asked_transfer(item)
            told = read(clock) if clock.is_file() else {}
            rec.update(fast_math=told.get("fast_math"), transfer=told.get("transfer"))
            if rec["status"] in FINISHED and asked is not None and not rec["fast_math"] is asked:
                rec.update(status="FAILED", why=f"OTHER_ARITHMETIC: fast_math={rec['fast_math']} in the clock, {asked} asked for")
            elif rec["status"] in FINISHED and transfer is not None and not rec["transfer"] == transfer:
                rec.update(status="FAILED", why=f"OTHER_TRANSFER: {rec['transfer']}, {transfer} asked for")
        if item.get("gate") and rec["status"] == "DONE":
            try:
                rec["lines"] = ask_at_the_gate(name, item)
                rec["why"] = " · ".join(f"{q['item']} {q['value']} (선 {q['line']})" for q in rec["lines"] if not q["met"])
                rec["status"] = "NOT_MET" if rec["why"] else "DONE"
            except (KeyError, IndexError, TypeError, ValueError, OSError) as exc:
                rec.update(status="FAILED", why=str(exc) if isinstance(exc, ValueError) else f"no answer at the gate: {type(exc).__name__}: {exc}")
        if item["kind"] == "bed" and rec["status"] in FINISHED:
            rec["states"] = tidy(item, engine_name)
        break
    else:
        rec.update(status="FAILED", why="asked for more room again and again")
    child[0] = None
    note(rec)
    print(f"[{now()}] {name}: {rec['status']} {rec.get('why', '')[:200]}", flush=True)
    return rec


# --- a job -------------------------------------------------------------------------------------------------------------------------------

def probe(arch):
    """A small sum and small singular value decompositions: which processor does Taichi really take, and does it compute?"""
    import numpy as np
    import taichi as ti
    ti.init(arch=getattr(ti, arch), log_level=ti.ERROR)
    x, s = ti.field(ti.f32, 1000), ti.field(ti.f64, ())

    @ti.kernel
    def k():
        for i in x:
            A = ti.Matrix([[1.0 + 1e-3 * i, 0.2, 0.0], [0.1, 1.0, 0.0], [0.0, 0.3, 2.0]])
            U, sig, V = ti.svd(A)
            x[i] = (U @ sig @ V.transpose() - A).norm()
            s[None] += ti.cast(i, ti.f64)
    k()
    print("PROBE " + json.dumps(dict(arch=str(ti.cfg.arch).split(".")[-1], svd_error=float(np.abs(x.to_numpy()).max()), sum=float(s[None]))))
    return 0


def card(query):
    """Words of nvidia-smi about the one card of this job."""
    cards = [q for q in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if q]
    r = subprocess.run(["nvidia-smi", "-i", cards[0], f"--query-gpu={query}", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=60)
    return [q.strip() for q in r.stdout.strip().splitlines()[0].split(",")]


def door(p, lane):
    """What must be right before the first item: code, versions, one card, and that the card is really used (Taichi quietly takes the processor when it finds none)."""
    arch, bad, seen = p["arch"], [], dict(lane=lane, job=os.environ.get("SLURM_JOB_ID"), time=now(), arch_wanted=p["arch"])
    for path, want in p["code"]["files"].items():
        if not (CODE / path).is_file() or not sha256(CODE / path) == want:
            bad.append(f"code {path} is not that of the plan")
    seen["versions"] = [".".join(map(str, sys.version_info[:3])), importlib.metadata.version("numpy"), importlib.metadata.version("taichi")]
    want = p["versions"]
    if not (seen["versions"][0].startswith(want[0] + ".") and seen["versions"][1:] == want[1:]):
        bad.append(f"versions {seen['versions']}, wanted {want}")
    if arch == "cuda":
        cards = [q for q in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if q]
        if not len(cards) == 1:
            bad.append(f"{len(cards)} cards given, 1 wanted")
        else:
            try:
                row = card("name,driver_version,memory.total,memory.free")
                seen["card"] = dict(name=row[0], driver=row[1], memory_total_mib=int(row[2]), memory_free_mib=int(row[3]))
                if seen["card"]["memory_free_mib"] < p["memory_mib"]:
                    bad.append(f"{row[3]} MiB free on the card, {p['memory_mib']} wanted")
            except (OSError, ValueError, IndexError, subprocess.SubprocessError) as exc:
                seen["card"] = f"not known: {type(exc).__name__}"
    if not bad:
        r = subprocess.run([sys.executable, "-B", "gpu2_run.py", "probe", arch], capture_output=True, text=True, cwd=RUN)
        m = re.search(r"^PROBE (.*)$", r.stdout, re.M)
        seen["probe"] = json.loads(m.group(1)) if m else r.stderr.strip()[-400:]
        if not m or not (seen["probe"]["arch"] == ("cuda" if arch == "cuda" else "x64") and seen["probe"]["svd_error"] < 1e-4 and seen["probe"]["sum"] == 499500.0):
            bad.append(f"Taichi does not compute on '{arch}': {seen['probe']}")
    seen["ok"], seen["trouble"] = not bad, bad
    write(OUT / "plan.sha256", sha256(RUN / "plan.json") + "\n")
    write(OUT / f"door.{lane}.json", seen)
    write(RUN / f".hosts.{lane}.{os.environ.get('SLURM_JOB_ID')}", socket.gethostname() + "\n")        # never packed: only to take the name out of the texts
    return bad


def job(lane, retry=False):
    p, came, child = plan(), [], [None]

    def on_signal(number, _):
        came.append(number)
        if child[0] is not None and child[0].poll() is None:
            child[0].send_signal(signal.SIGTERM)
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, on_signal)
    record = lambda status, **more: write(OUT / "lanes" / f"{lane}.json", dict(lane=lane, job=os.environ.get("SLURM_JOB_ID"), time=now(), status=status, **more))
    if of_another_plan():
        print("REFUSED: " + of_another_plan(), flush=True)
        return AT_THE_DOOR
    record("RUNNING")
    bad = door(p, lane)
    if bad:
        record("REFUSED", why=bad)
        print("REFUSED: " + "; ".join(bad), flush=True)
        return AT_THE_DOOR
    for name in p["lanes"][lane]:
        if came:
            break
        state = states_of(p)
        if retry and state[name] in STOPPED or not state[name] in FINISHED + STOPPED and name not in blocked(p, state):
            run_item(name, p["items"][name], p["arch"], came, child)
    now_, stuck, shut = states_of(p), blocked(p, states_of(p)), shut_gates(p, lane)
    failed = [name for name in p["lanes"][lane] if now_[name] == "FAILED"]
    left = [name for name in p["lanes"][lane] if not now_[name] in FINISHED + STOPPED and name not in stuck]
    status = "CUT" if left else ("GATE_NOT_MET" if now_[shut[0]] == "NOT_MET" else "GATE_BROKE_DOWN") if shut else "DONE_WITH_FAILURES" if failed else "DONE"
    record(status, left=left, failed=failed, gate=shut, blocked=[name for name in p["lanes"][lane] if name in stuck])
    print(f"[{now()}] lane {lane}: {status}" + (f", left: {' '.join(left)}" if left else "") + (f", gate: {' '.join(shut)}" if shut else "") + (f", failed: {' '.join(failed)}" if failed else ""), flush=True)
    return CUT if left else SHUT if shut else 1 if failed else 0


def open_lanes(retry=False):
    """Lanes with something a job could still do (with retry: failed items and gates that were not met too)."""
    p = plan()
    state = states_of(p)
    done = FINISHED if retry else FINISHED + STOPPED
    stuck = [] if retry else blocked(p, state)
    return [lane for lane, names in p["lanes"].items() if any(not state[name] in done and name not in stuck for name in names)]


def at_the_gate(p, lane):
    """How a lane stands in front of its gates, in one line; None = it has none."""
    names = [name for name in p["lanes"][lane] if p["items"][name].get("gate")]
    state, shut = {name: state_of(name, p["items"][name]) for name in names}, shut_gates(p, lane)
    if not names:
        return None
    how = lambda name: f"{ARITHMETIC[ledger(name)['fast_math']]} · " if ledger(name).get("fast_math") in ARITHMETIC else ""
    if shut:
        what, why = ("못 넘음", "") if state[shut[0]] == "NOT_MET" else ("문의 시험이 스스로 멈춤", f"{shut[0]}: ")
        return f"⛔ {what} · {how(shut[0])}{why}{ledger(shut[0])['why'].strip().splitlines()[-1][-200:]} → 이 잡은 여기서 끝났다.  등록 침대는 시작하지 않았다"
    if all(q == "DONE" for q in state.values()):
        lines = [q for name in names for q in ledger(name)["lines"]]
        return f"✅ 넘음 · {how(names[0])}선 {len(lines)} 개 모두 · {lines[0]['item']} {lines[0]['value']} (선 {lines[0]['line']})"
    met = sum(q == "DONE" for q in state.values())
    return f"… 재는 중 ({met} / {len(names)} 넘음)" if "RUNNING" in state.values() else f"– 아직 ({met} / {len(names)} 넘음)" if met or "CUT" in state.values() else "– 아직"


def hours_left(words, about_steps):
    """From the last line of a bed that is being pressed: hours to about_steps at the pace so far.  None: not pressing, or nothing to go by."""
    m = re.match(r"load step (\d+) .* ([\d.]+) s/step$", words.strip())
    if not m or not about_steps or int(m.group(1)) >= about_steps:
        return None
    return (about_steps - int(m.group(1))) * float(m.group(2)) / 3600


def status():
    p = plan()
    stuck = blocked(p, states_of(p))
    gates = {lane: at_the_gate(p, lane) for lane in p["lanes"]}
    if any(gates.values()):
        print("문 — 잡마다 등록 침대 앞에서 날아가는 공부터 다시 잰다.  못 넘으면 그 잡은 거기서 끝난다")
        for lane, words in gates.items():
            print(f"  {lane:<9} {words}")
        if p.get("times"):
            print(p["times"])
    for name in [q for q in p["items"] if p["items"][q].get("diagnosis") and ledger(q)["attempts"]]:
        print("까닭 재기 — 공이 카드에서 걸음마다 잃는 운동량 (선 없음 · V0 의 선은 걸음마다 2e-09 꼴)")
        print("\n".join(diagnosis_words(result_of(name) or {})))
    for name in [q for q in p["items"] if p["items"][q].get("times_the_arms") and ledger(q)["status"] in FINISHED]:
        print(arm_words(read(OUT / "clock" / f"{name}.{len(ledger(name)['attempts'])}.json"), p["items"][name]["times_the_arms"]))
    for lane, names in p["lanes"].items():
        f = OUT / "lanes" / f"{lane}.json"
        q = read(f) if f.is_file() else dict(status="NEW")
        spent = sum(a.get("seconds", 0.0) for name in names for a in ledger(name)["attempts"])
        print(f"[{lane}] {q['status']}" + (f" · job {q['job']}" if q.get("job") else "") + f" · 지금까지 {spent / 3600:.2f} 시간" + (f" · {'; '.join(q['why'])}" if q.get("why") else ""))
        for name in names:
            rec = ledger(name)
            spent = sum(a.get("seconds", 0.0) for a in rec["attempts"])
            line = f"  {name:<16} {rec['status']:<11} {spent / 60:7.1f} 분" + (f" · {len(rec['attempts'])} 번에 나눠" if len(rec["attempts"]) > 1 else "")
            if rec["status"] == "RUNNING":
                words = [w for w in last_words(OUT / "logs" / rec["attempts"][-1]["log"]).splitlines() if w.strip()]
                left = hours_left(words[-1] if words else "", p["items"][name].get("about_steps"))
                line += f" · {rec['attempts'][-1]['started']} 부터" + (f"\n      {words[-1][:150]}" if words else "") + (f"\n      지금 빠르기면 누르기 끝까지 약 {left:.1f} 시간 더 [추정]" if left else "")
            elif rec["status"] in STOPPED:
                line += " · " + rec.get("why", "").replace("\n", " ")[-150:]
            elif name in stuck:
                line += " · 문이 닫혀 시작하지 않음" if shut_gates(p, lane) else " · 앞의 것이 실패해 시작하지 않음"
            print(line)


# --- what the items run -----------------------------------------------------------------------------------------------------------------------

def watch(eng, places=False):
    """A clock around the engine's run (nothing in it changes).  places: positions and mass centres of a step are read from the card once, not nine times; same numbers."""
    seen, run0 = dict(runs=[], points=0, transfer=set(), t0=time.perf_counter()), eng.Engine.run

    def run(self, n, *a, **k):
        t, s = time.perf_counter(), self.steps
        try:
            return run0(self, n, *a, **k)
        finally:
            if self.steps > s:
                seen["runs"].append((self.steps - s, time.perf_counter() - t))
                seen["points"] = self.n_pts
                seen["transfer"].add(getattr(self, "transfer", "single"))
    eng.Engine.run = run
    if places:
        points0, centre0 = eng.Engine.points, eng.Engine.body_centre

        def points(self):
            key, had = (id(self), self.steps), seen.get("places")
            if had is None or not had[0] == key:
                x = points0(self)
                x.flags.writeable = False
                had = seen["places"] = (key, x, {})
            return had[1]

        def body_centre(self, b):
            points(self)
            known = seen["places"][2]
            if b not in known:
                known[b] = centre0(self, b)
            return known[b].copy()
        eng.Engine.points, eng.Engine.body_centre = points, body_centre
    return seen


def told_transfer(seen):
    return " + ".join(sorted(seen["transfer"])) or None


def write_clock(path, seen):
    import taichi as ti
    arch, used = str(getattr(getattr(ti, "cfg", None), "arch", None)).split(".")[-1], None
    if arch == "cuda":
        try:
            used = int(card("memory.used")[0])                                       # the fields are still there; nobody else is on the card
        except (OSError, ValueError, IndexError, subprocess.SubprocessError):
            pass
    each = sorted(t / n for n, t in seen["runs"])
    n, total = sum(q for q, _ in seen["runs"]), sum(t for _, t in seen["runs"])
    write(path, dict(arch=arch, fast_math=fast_math_here(), transfer=told_transfer(seen), card_memory_used_mib=used, points=seen["points"], steps=n, engine_s=total, median_s_per_step=each[len(each) // 2] if each else None,
                     tenth_and_ninetieth_percentile=[each[len(each) // 10], each[(9 * len(each)) // 10]] if each else None, wall_s=time.perf_counter() - seen["t0"]))


def load_script(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def problem(script, clock, change, rest, transfer=None):
    sys.path.insert(0, str(PROBLEMS))
    import common
    seen, write0 = watch(common.engine(), places=script == "v3_spheres.py"), common.write
    arithmetic(common.engine())
    if transfer:
        choose_transfer(common.engine(), transfer)
    common.write = lambda *a, **k: write0(*a, **k, fast_math=fast_math_here(), transfer=told_transfer(seen))
    mod = load_script(PROBLEMS / script)
    for q in change:
        k, v = q.split("=", 1)
        setattr(mod, k, json.loads(v))
    sys.argv = [script, *rest]
    try:
        mod.main()
    finally:
        write_clock(clock, seen)
    return 0


def choose_old_rule(eng):
    """The engine's command line cannot choose the contact step of the old program; its functions can.  That rule never looks at the surface points, but the engine
    stops when more than one in a thousand is lost (a small bed at 6 cells and lid Mach 0.0025 stopped so at 0.24 GPa): here they are counted, and the run goes on."""
    make, press, frame0 = eng.bed_from_packing, eng.run_bed, eng.Engine.frame
    eng.bed_from_packing = lambda **k: make(old_colours=True, **k)
    eng.run_bed = lambda b, out, engine_options=None, **k: press(b, out, engine_options=dict(contact_rule="legacy_pairwise"), **k)

    def frame(self):
        lost = int(self.n_lost[None])
        self.n_lost[None] = 0                                                        # counted anew in every step
        return dict(frame0(self), surface_points_lost=lost)
    eng.Engine.frame = frame


def bed(old_rule, clock, rest):
    sys.path.insert(0, str(CODE / "scripts"))
    import suyoung_3d_engine_v2 as eng
    seen = watch(eng)
    arithmetic(eng)
    if old_rule:
        choose_old_rule(eng)
    try:
        return eng.main(rest)
    finally:
        write_clock(clock, seen)


def springback(out, held, opened, of):
    """Height of the grains as in the old program: 99.5th percentile of the points' heights, of AM or SE, whichever is higher."""
    sys.path.insert(0, str(CODE / "scripts"))
    import numpy as np
    import suyoung_3d_engine_v2 as eng
    made = eng.bed_from_packing(**of)
    am = made.body < made.info["n_am"]

    def height(path):
        with np.load(path, allow_pickle=False) as st:
            if not str(st["bed"]) == made.fingerprint(materials=False):
                raise SystemExit(f"{path.name} belongs to another bed")
            z = (st["x"][:, 2].astype(np.float64) - made.z_floor) * made.lx_um
            return float(max(np.percentile(z[am], 99.5), np.percentile(z[np.logical_not(am)], 99.5))), float((st["host"][0] - made.z_floor) * made.lx_um)
    h0, lid0 = height(end_state(held, "hold"))
    res = dict(label="DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / SPRINGBACK", physics_result=False, held=held, height_held_um=h0, lid_held_um=lid0, opened={})
    for q in opened:
        h, lid = height(end_state(q, "unload"))
        res["opened"][q] = dict(height_um=h, lid_um=lid, springback_pct=100.0 * (h / h0 - 1.0), damp_unload=receipt_of(q)["parts"][-1]["settings"]["damp_unload"])
    write(out, res)
    print(json.dumps(res))
    return 0


# --- bringing it home ----------------------------------------------------------------------------------------------------------------------------

def machine_names():
    """What must not leave this machine, longest first, and what stands in its place."""
    home, words = Path.home(), {}
    for place, instead in ((RUN, "<run>"), (home.resolve(), "~"), (home, "~")):
        words.setdefault(str(place), instead)
    hosts = [socket.gethostname()] + [q for f in RUN.glob(".hosts.*") for q in f.read_text().split()]
    for q in hosts + [h.split(".")[0] for h in hosts]:
        words.setdefault(q, "<host>")
    for q in (getpass.getuser(), os.environ.get("USER", ""), os.environ.get("LOGNAME", ""), home.name):
        words.setdefault(q, "<user>")
    return sorted(((k, v) for k, v in words.items() if len(k) >= 3), key=lambda q: -len(q[0]))


ALONE = ("(?<" + chr(33) + "[A-Za-z0-9])", "(?" + chr(33) + "[A-Za-z0-9])")          # not inside a longer word


def clean(text, words):
    for k, v in words:
        if k in text:
            text = text.replace(k, v) if "/" in k else re.sub(ALONE[0] + re.escape(k) + ALONE[1], v, text)
    return text


def pack(target, partial=False):
    p = plan()
    if of_another_plan():
        print(of_another_plan())
        return 1
    state, stuck = states_of(p), blocked(p, states_of(p))
    left, failed, not_met = [name for name, q in state.items() if not q in FINISHED + STOPPED and name not in stuck], *([name for name, q in state.items() if q == word] for word in STOPPED)
    if left and not partial:
        print(f"NOT_FINISHED (덜 끝남): {' '.join(left)}")
        return 1
    words, files = machine_names(), {}
    for p1 in sorted(OUT.rglob("*")) + sorted((RUN / "logs").glob("*.out")) + [RUN / "sacct.txt", RUN / "jobs.txt", RUN / "plan.json"]:
        if p1.is_file() and p1.suffix in TEXT and "put_aside" not in p1.parts:
            text = p1.read_text(errors="replace")
            files[str(p1.relative_to(RUN))] = text if p1.name == "plan.json" else clean(text, words)
    states = [dict(q, item=name) for name in p["items"] for q in ledger(name)["states"]]
    files["MANIFEST.json"] = json.dumps(dict(label=p["label"], physics_result=False, stage=p["stage"], made=now(), complete=not left, left=left, failed=failed, not_met=not_met, blocked=stuck, plan_sha256=sha256(RUN / "plan.json"),
                                             runner_sha256=sha256(__file__), states_left_on_the_server=states), indent=1) + "\n"
    leaks = [name for name, text in files.items() if not clean(name, words) == name or not clean(text, words) == text]
    if leaks:
        print("NAMES_OF_THIS_MACHINE_IN (계정이나 폴더 이름이 남아 묶지 않음): " + " ".join(leaks))
        return 1
    for name, text in files.items():                                                 # an account called like one of our own words would have spoiled a file
        try:
            json.loads(text) if name.endswith(".json") else None
        except ValueError:
            print(f"NOT_READABLE (읽을 수 없는 파일이라 묶지 않음): {name}")
            return 1
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}\n" for name, text in sorted(files.items()))
    beside = Path(str(target) + ".tmp")
    with tarfile.open(beside, "w:gz") as tf:
        for name, text in sorted(files.items()):
            data, ti = text.encode(), tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(data), 0o644, int(time.time())
            tf.addfile(ti, io.BytesIO(data))
    os.replace(beside, target)
    print(f"PACKED {Path(target).name} · 파일 {len(files)} 개 · {Path(target).stat().st_size / 1e6:.1f} MB · sha256 {sha256(target)}" + (f" · 덜 끝남: {' '.join(left)}" if left else "") + (f" · 실패: {' '.join(failed)}" if failed else "")
          + (f" · 문을 못 넘음: {' '.join(not_met)}" if not_met else ""))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    argv, rest = (argv[:argv.index("--")], argv[argv.index("--") + 1:]) if "--" in argv else (argv, [])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("job")
    q.add_argument("lane")
    q.add_argument("--retry", action="store_true")
    q = sub.add_parser("lanes")
    q.add_argument("--retry", action="store_true")
    sub.add_parser("status")
    q = sub.add_parser("pack")
    q.add_argument("target")
    q.add_argument("--partial", action="store_true")
    q = sub.add_parser("probe")
    q.add_argument("arch", choices=("cuda", "cpu"))
    q = sub.add_parser("problem")
    q.add_argument("script")
    q.add_argument("--clock", required=True)
    q.add_argument("--set", action="append", default=[], metavar="NAME=JSON")
    q.add_argument("--transfer", choices=("single", "double"), default=None)
    q = sub.add_parser("bed")
    q.add_argument("--clock", required=True)
    q.add_argument("--old-rule", action="store_true")
    q = sub.add_parser("springback")
    q.add_argument("--out", required=True)
    q.add_argument("--held", required=True)
    q.add_argument("--opened", nargs="+", required=True)
    q.add_argument("--bed", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "job":
        return job(a.lane, a.retry)
    if a.cmd == "lanes":
        if of_another_plan():
            print("  ⛔ " + of_another_plan(), file=sys.stderr)
            return 1
        p = plan()
        for lane in [] if a.retry else p["lanes"]:
            if shut_gates(p, lane):
                print(f"  ⛔ {lane}: 문을 못 넘어 닫혀 있음 — 다시 내지 말고 세션에 알리기 (까닭은 status)", file=sys.stderr)
        print(" ".join(open_lanes(a.retry)))
        return 0
    if a.cmd == "status":
        status()
        return 0
    if a.cmd == "pack":
        return pack(a.target, a.partial)
    if a.cmd == "probe":
        return probe(a.arch)
    if a.cmd == "problem":
        return problem(a.script, a.clock, a.set, rest, a.transfer)
    if a.cmd == "bed":
        return bed(a.old_rule, a.clock, rest)
    return springback(a.out, a.held, a.opened, json.loads(a.bed))


if __name__ == "__main__":
    sys.exit(main())
