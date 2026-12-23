#!/usr/bin/env python3
"""Reads what a block of GPU stage 2 brought back and says, line by line, what was met.  DEVELOPMENT_DATA_ONLY, physics_result false.

    python3 scripts/suyoung_3d_engine_gpu2_judge.py gpu2_b2c_return.tgz [--save FOLDER]       one table (item, line, value, met or not) and the readings without a line
    ... --diagnosis                                                                           only the diagnosis of the lost momentum, also from a return that is not finished
    ... --tiny --reference FOLDER                                                             a trial made on this machine (tiny problems, other references)

The lines are those of design.md and of gpu_stage2_20261223/plan.md, written before any result; they stand in LINES and nowhere else in the code.
Refused (exit 2, nothing is judged): files missing, changed or added; an item not finished; another plan, code, program version, processor, transfer or bed than the plan says.
Beds made with another arithmetic or another transfer (the engine's way points -> grid -> points) are never compared with each other.
Exit 0: every line met.  1: at least one not met.  Needs NumPy only.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import tarfile

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_engine_gpu2_blocks as mk  # noqa: E402
import suyoung_3d_engine_gpu2_run as rn  # noqa: E402

LINES = dict(rn.LINES,                             # those of the known problems: the runner asks them at the gates of block 2, with the same code (rn.known_lines)
             settled_solid=0.01, settled_share=0.05)        # [Wave 1G, 1H] last two grids; what is called settled, not a pass line
OTHER_ROUNDING_KPA = 1.35                           # V7 bed on a CPU with and without fast_math: what another way of rounding alone does (trial.md); a remark, not a line
BY_LUCK = 3.0                                       # a miss of the numbering line by no more than this factor also comes by luck (plan.md §4): it stays a miss, but block 2 may open
OLD_BED = dict(solid_fraction=0.7327, am_share_lid=0.763, springback_pct=10.9)             # old program, registered bed, seed 101, 8 cells: checklist.md rows 2, 4 (read at the lid) and 38
STEPS_REGISTERED = mk.STEPS_REGISTERED              # rough number of steps of one registered run at 8 cells, for the time estimate only
difference, read_csv, largest = rn.difference, rn.read_csv, rn.largest
PLAIN = re.compile(r"[\w.<>+/-]+")


class Refused(RuntimeError):
    """The return is not judged."""


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What came back
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Return:
    """The files of one tar file, after everything that can be checked without reading a result has been checked."""

    def __init__(self, tgz, expected=None, tiny=False, only_diagnosis=False):
        self.files = self._open(tgz)
        self._sums()
        self.manifest, self.plan = self.json("MANIFEST.json"), self.json("plan.json")
        want = expected or mk.plan(self.manifest.get("stage") if self.manifest.get("stage") in mk.COMMITS else 1, tiny)
        if self.plan != want:
            other = [k for k in sorted(set(want) | set(self.plan)) if want.get(k) != self.plan.get(k)]
            raise Refused(f"ANOTHER_PLAN: not what the blocks of this tree run (different: {', '.join(other)})")
        if self.manifest.get("label") != want["label"] or self.manifest.get("physics_result") is not False or self.manifest.get("stage") != want["stage"]:
            raise Refused("ANOTHER_LABEL")
        names = [q for lane in want["lanes"].values() for q in lane]
        self.items = {q: self.json(f"out/items/{q}.json") if f"out/items/{q}.json" in self.files else dict(status="NEW", attempts=[]) for q in names}
        state = {q: self.items[q]["status"] for q in names}
        if only_diagnosis:
            return
        self.not_started = rn.blocked(want, state)
        left = [q for q in names if state[q] not in rn.FINISHED + rn.STOPPED and q not in self.not_started]
        if left or self.manifest.get("complete") is not True:
            raise Refused(f"NOT_FINISHED: {', '.join(left) or 'the manifest says so'}")
        for q in self.not_started:
            self.items[q] = dict(status="FAILED", why="앞의 것이 실패해 시작하지 않음", attempts=[])
        for lane in want["lanes"]:
            self._door(lane)
        for name, item in want["items"].items():
            if self.items[name]["status"] != "FAILED":
                dict(problem=self._problem, bed=self._bed, volume=self._volume).get(item["kind"], lambda *_: None)(name, item)
            asked, transfer = rn.asked_fast_math(item), rn.asked_transfer(item)
            if item["kind"] in ("problem", "bed") and self.items[name]["status"] != "FAILED" and asked is not None and self.arithmetic(name) is not asked:
                raise Refused(f"OTHER_ARITHMETIC: {name}: the plan asks for {rn.ARITHMETIC[asked]}, its receipts say {rn.ARITHMETIC.get(self.arithmetic(name), 'nothing')}")
            if self.items[name]["status"] != "FAILED" and transfer is not None and self.transfer(name) != transfer:
                raise Refused(f"OTHER_TRANSFER: {name}: the plan asks for {transfer}, its receipts say {self.transfer(name)}")

    @staticmethod
    def _open(tgz):
        out = {}
        try:
            with tarfile.open(tgz, "r:gz") as tf:
                for m in tf:
                    if not m.isfile() or not PLAIN.fullmatch(m.name) or m.name.startswith("/") or ".." in m.name.split("/") or m.name in out or m.size > 1 << 29:
                        raise Refused(f"UNEXPECTED_MEMBER: {m.name[:80]}")
                    out[m.name] = tf.extractfile(m).read()
        except (OSError, EOFError, tarfile.TarError) as exc:
            raise Refused(f"NOT_A_WHOLE_TAR_FILE: {type(exc).__name__}: {exc}") from exc
        return out

    def _sums(self):
        for name in ("SHA256SUMS", "MANIFEST.json", "plan.json"):
            if name not in self.files:
                raise Refused(f"MISSING: {name}")
        want = {}
        for line in self.files["SHA256SUMS"].decode().splitlines():
            digest, _, name = line.partition("  ")
            want[name] = digest
        have = {name: hashlib.sha256(raw).hexdigest() for name, raw in self.files.items() if name != "SHA256SUMS"}
        wrong = sorted(q for q in set(want) | set(have) if want.get(q) != have.get(q))
        if wrong:
            raise Refused(f"FILES_CHANGED: {', '.join(wrong[:5])}" + (f" and {len(wrong) - 5} more" if len(wrong) > 5 else ""))

    def json(self, name):
        if name not in self.files:
            raise Refused(f"MISSING: {name}")
        try:
            return json.loads(self.files[name])
        except ValueError as exc:
            raise Refused(f"NOT_READABLE: {name}: {exc}") from exc

    def _door(self, lane):
        d, want = self.json(f"out/door.{lane}.json"), self.plan
        v, w = d.get("versions", ["", "", ""]), want["versions"]
        if not d.get("ok") or d.get("arch_wanted") != want["arch"] or d.get("probe", {}).get("arch") != ("cuda" if want["arch"] == "cuda" else "x64"):
            raise Refused(f"ANOTHER_PROCESSOR: lane {lane}: {d.get('probe')}")
        if not v[0].startswith(w[0] + ".") or v[1:] != w[1:]:
            raise Refused(f"OTHER_VERSIONS: lane {lane}: {v}, wanted {w}")

    def arithmetic(self, name):
        """True: Taichi's fast arithmetic, False: precise, None: not written down (the runner of block 1).  Clocks of all its processes and all parts of its receipt must agree."""
        told = {q.get("fast_math") for q in self._clock(name) if q["steps"]}
        if self.plan["items"][name]["kind"] == "bed":
            told |= {q.get("fast_math") for q in self.receipt(name)["parts"]}
        if len(told) != 1:
            said = ", ".join(sorted(rn.ARITHMETIC.get(q, "nothing") for q in told))
            raise Refused(f"OTHER_ARITHMETIC: {name}: computed with more than one ({said})" if told else f"NOTHING_COMPUTED: {name}")
        return told.pop()

    def transfer(self, name):
        """'single' or 'double': the engine's way points -> grid -> points, as clocks and receipt tell it.  They must agree; what does not tell is from before there was a choice."""
        told = {q.get("transfer") or "single" for q in self._clock(name) if q["steps"]}
        if self.plan["items"][name]["kind"] == "bed":
            told |= {q["settings"].get("transfer", "single") for q in self.receipt(name)["parts"]}
        if len(told) != 1:
            raise Refused(f"OTHER_TRANSFER: {name}: computed with more than one ({', '.join(sorted(told))})" if told else f"NOTHING_COMPUTED: {name}")
        return told.pop()

    def made_alike(self, names):
        """Beds are compared only when all were made with the same arithmetic and the same transfer."""
        made = {q: self.arithmetic(q) for q in names}
        if len(set(made.values())) > 1:
            raise Refused("DIFFERENT_ARITHMETIC: not compared: " + ", ".join(f"{k} {rn.ARITHMETIC.get(v, 'not written down')}" for k, v in made.items()))
        made = {q: self.transfer(q) for q in names}
        if len(set(made.values())) > 1:
            raise Refused("DIFFERENT_TRANSFER: not compared: " + ", ".join(f"{k} {v}" for k, v in made.items()))

    def arithmetic_words(self):
        """With which arithmetic this return was made, for the top of the page."""
        made = {q: self.arithmetic(q) for q, item in self.plan["items"].items() if item["kind"] in ("problem", "bed") and self.items[q]["status"] != "FAILED"}
        if set(made.values()) == {None}:
            return "셈: 이 묶음의 실행기는 적지 않았다 — 따로 끄지 않았으니 Taichi 의 기본 (빠른 셈 · fast_math 켬)"
        kinds = sorted(set(made.values()), key=str)
        if len(kinds) == 1:
            return f"셈: 모두 {rn.ARITHMETIC[kinds[0]]} (fast_math {'켬' if kinds[0] else '끔'} · 항목마다의 영수증)"
        return "셈이 섞여 있다: " + " · ".join(f"{rn.ARITHMETIC.get(k, '적지 않음')} = {', '.join(q for q, v in made.items() if v is k)}" for k in kinds) if made else "셈: 계산한 항목이 없다"

    def transfer_words(self):
        """With which transfer the gates and beds were made (the diagnosis compares both kinds: that is its work)."""
        made = {q: self.transfer(q) for q, item in self.plan["items"].items() if item["kind"] in ("problem", "bed") and not item.get("diagnosis") and self.items[q]["status"] != "FAILED"}
        kinds = sorted(set(made.values()))
        say = dict(single="단정밀도 (single · 옛 엔진 그대로)", double="배정밀도 (double · 고친 엔진)")
        if len(kinds) == 1:
            return f"옮김: 모두 {say[kinds[0]]}"
        return "옮김이 섞여 있다: " + " · ".join(f"{k} = {', '.join(q for q, v in made.items() if v == k)}" for k in kinds) if made else "옮김: 계산한 항목이 없다"

    @property
    def arch(self):
        return "cuda" if self.plan["arch"] == "cuda" else "x64"

    def _clock(self, name):
        rows = [json.loads(raw) for f, raw in sorted(self.files.items()) if re.fullmatch(rf"out/clock/{re.escape(name)}\.\d+\.json", f)]
        if not rows:
            raise Refused(f"MISSING: out/clock/{name}.1.json")
        if any(q["arch"] != self.arch for q in rows if q["steps"]):
            raise Refused(f"ANOTHER_PROCESSOR: {name} ran on {', '.join(str(q['arch']) for q in rows)}")
        return rows

    def _problem(self, name, item):
        self._clock(name)
        if item["script"] == "v7_numbering.py":
            f = [q for q in self.files if q.startswith(f"out/{name}/v7_") and q.endswith(".csv")]
            if len(f) != 1 or f"/v7_{item['args'][1]}_pair-" not in f[0]:
                raise Refused(f"MISSING: the frames of {name}")
            if rn.frames_missing(item, self.table(name)):
                self.items[name] = dict(self.items[name], status="FAILED", why=rn.frames_missing(item, self.table(name)))
            return
        d = self.result(name)
        if d["engine_sha256"] != self.plan["code"]["files"][mk.ENGINE]:
            raise Refused(f"ANOTHER_ENGINE: {name}")
        given, i = options(item), d["inputs"]
        for option, key in (("--cells", "cells_per_diameter"), ("--mach", "mach"), ("--touch", "touch_rule"), ("--wall-touch", "wall_touch_rule"), ("--start-gap", "start_gap_cells"), ("--depth-cells", "depth_cells")):
            if option in given and key in i and not same(i[key], given[option]):
                raise Refused(f"OTHER_INPUTS: {name}: {key} = {i[key]}, the plan says {given[option]}")
        if "--problem" in given and not d["problem"].startswith(f"v3_{given['--problem']}_{given['--cells']}c_"):
            raise Refused(f"OTHER_INPUTS: {name}: {d['problem']}")

    def result(self, name):
        f = [q for q in self.files if q.startswith(f"out/{name}/") and q.endswith(".json")]
        if len(f) != 1:
            raise Refused(f"MISSING: the result of {name}")
        return self.json(f[0])

    def table(self, name):
        f = [q for q in self.files if q.startswith(f"out/{name}/") and q.endswith(".csv")]
        return read_csv(self.files[f[0]].decode()) if len(f) == 1 else None

    def _volume(self, name, item):
        d = self.result(name)
        if d["arch"] != self.arch or str(d["steps"]) != item["args"][0]:
            raise Refused(f"ANOTHER_PROCESSOR or other steps: {name}")

    def _bed(self, name, item):
        rec, clocks = self.receipt(name), self._clock(name)
        phase = item["args"][item["args"].index("--stop-after") + 1]
        mine = [q for q in rec["parts"] if (q.get("schedule") or {}).get("ended") == phase or q["status"] in ("MAX_FRAMES",) or q["status"].startswith("TARGET_NOT_REACHED") or q["status"].startswith("LID_NOT_FREE")]
        if not mine:
            raise Refused(f"NOT_FINISHED: {name}: no part of the run ended its {phase}")
        given = options(item)
        want = dict(target_gpa=float(given["--target-gpa"]), platen_mach=float(given["--mach"]), hold_steps=int(given["--hold-steps"]), damp_hold=float(given["--damp-hold"]), code_sha256=self.plan["code"]["files"][mk.ENGINE],
                    old_program_sha256=self.plan["code"]["files"]["scripts/suyoung_3d_am_benchmark.py"], contact="legacy_pairwise" if item.get("old_rule") else "simultaneous", touch=given["--touch"], wall_touch=given["--wall-touch"],
                    material_1_SE_e_gpa=22.06, material_1_SE_sigma_y_gpa=0.30, material_0_AM_e_gpa=140.0)
        if "--damp-unload" in given:
            want["damp_unload"] = float(given["--damp-unload"])
        if self.plan["stage"] not in (1, 2):                                            # since then the lid program can be set from outside: these beds take the usual one
            want.update(slow_at=0.75, slow_factor=0.25, servo_kp=0.5)
        for q in rec["parts"]:
            if q["arch"] != self.arch:
                raise Refused(f"ANOTHER_PROCESSOR: {name} part {q['part']} ran on {q['arch']}")
        for k, v in want.items():
            if mine[-1]["settings"].get(k) != v:
                raise Refused(f"OTHER_SETTINGS: {name}: {k} = {mine[-1]['settings'].get(k)}, the plan says {v}")
        if any(rec["bed"].get(k) != v for k, v in item["bed"].items()) or any(k in rec["bed"] and k not in item["bed"] for k in ("renumbered", "shaken")):
            raise Refused(f"ANOTHER_BED: {name}: {({k: rec['bed'].get(k) for k in item['bed']})}")
        steps = [f["steps"] for f in self.frames(name)]
        if not steps or steps[0] > 20 or any(not 1 <= q <= 20 for q in np.diff(steps)) or steps[-1] != max(q["used_to_step"] or 0 for q in rec["parts"]):
            raise Refused(f"FRAMES_MISSING: {name}: {len(steps)} frames, last step {steps[-1] if steps else None}")
        if sum(q["steps"] for q in clocks) < 1:
            raise Refused(f"NOTHING_COMPUTED: {name}")

    def receipt(self, name):
        return self.json(f"out/beds/{self.plan['items'][name].get('name', name)}.json")

    def frames(self, name):
        """All frames of a run in the order of its steps (as read_frames of the engine: of a part that another went on from only those up to that state)."""
        out = []
        for q in self.receipt(name)["parts"]:
            if q["used_to_step"] == 0:
                continue
            for line in self.files.get(f"out/beds/{q['frames']}", b"").decode().splitlines():
                try:
                    f = json.loads(line)
                except ValueError:
                    break                                                                   # the last line of a killed part may be cut
                if q["used_to_step"] is None or f["steps"] <= q["used_to_step"]:
                    out.append(f)
        return out


def options(item):
    """{--option: value} of an item (those without a value stand at the end and are left out)."""
    return dict(zip(item.get("args", [])[::2], item.get("args", [])[1::2]))


def bed_words(item):
    """Box, grains and seed of a bed of the plan, in words."""
    o, b = options(item), item["bed"]
    return f"{o['--lx']} × {o['--ly']} × {o['--lz']} µm · AM {b['n_am']} · SE {b['n_se']:,} · 씨앗 {o['--seed']}"


def same(a, b):
    try:
        return float(a) == float(b)
    except ValueError:
        return str(a) == str(b)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What the numbers say
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def pressing(frames):
    """(lid heights, lid pressures) of the loading frames; a height that comes twice (lid at its lowest place) counts once."""
    h, p = (np.array([f[k] for f in frames if f["phase"] == "load"]) for k in ("lid_height_um", "p_lid_gpa"))
    keep = np.concatenate([[True], np.diff(h) < 0])
    return h[keep], p[keep]


def number(q, digits=3):
    return "–" if q is None or isinstance(q, float) and not math.isfinite(q) else f"{q:.{digits}g}" if isinstance(q, float) and (abs(q) < 1e-3 or abs(q) >= 1e5) and q else f"{q:.{digits}f}" if isinstance(q, float) else str(q)


class Table:
    def __init__(self):
        self.rows = []

    def put(self, part, item, line, value, met):
        self.rows.append(dict(part=part, item=item, line=line, value=value, met=met))

    def add(self, part, rows):
        for q in rows:
            self.put(part, q["item"], q["line"], q["value"], q["met"])

    def text(self):
        say = {True: "예", False: "**아니오**", None: "–"}
        return "| 부분 | 항목 | 선 | 값 | 넘었나 |\n|---|---|---|---|---|\n" + "\n".join(f"| {q['part']} | {q['item']} | {q['line']} | {q['value']} | {say[q['met']]} |" for q in self.rows) + "\n"


def broke(r, t, part, name, what, line, counts=True):
    """True (and a row) when the item broke down: it has no value.  counts=False: something about the old program alone, the new engine does not hang on it."""
    rec = r.items[name]
    if rec["status"] == "FAILED":
        t.put(part, what, line, f"기술 실패: {rec.get('why', '')[-120:].strip() or '까닭 없음'}".replace("|", "/").replace("\n", " "), False if counts else None)
        return True
    return False


def numbering_rows(t, part, runs, base, line="번호만 바꾼 짝의 차 ≤ 되풀이한 짝과 흔든 짝의 차 가운데 가장 큰 것"):
    """runs: {name: (heights, pressures)}, base among them.  The line of V7 and, next to it, what a miss would mean."""
    D = {k: difference(runs[base], q) for k, q in runs.items() if k != base}
    renumbered, other = [D[k][0] for k in D if "renumber" in k], {k: D[k][0] for k in D if "renumber" not in k}
    mine, most = float(np.mean(renumbered)), largest(other.values())
    say = lambda names: ", ".join(f"{1e6 * D[k][0]:.3g}" for k in names)
    met = mine <= most
    ratio = mine / most if most else math.inf if mine else 0.0
    t.put(part, "번호만 바꾼 짝 (뚜껑 압력 차의 평균 제곱근)", line, f"번호 {say([k for k in D if 'renumber' in k])} ↔ 되풀이 {say([k for k in D if 'again' in k])} · 흔듦 {say([k for k in D if 'shake' in k])} kPa"
          + ("" if met else f" · {ratio:.1f} 배" + (" (운으로도 나오는 크기)" if ratio <= BY_LUCK else " (운으로 보기 어렵다)") if math.isfinite(mine + most) else " · 숫자가 아닌 압력이 있음"), bool(met))
    t.rows[-1]["by_luck"] = not met and math.isfinite(mine + most) and ratio <= BY_LUCK
    return D, most


def judge_1(r, reference):
    t, notes, cpu, it = Table(), [], lambda stem: json.loads((Path(reference) / f"{stem}.json").read_text()), r.plan["items"]
    known = lambda name: t.add("A", rn.known_lines(it[name], r.result(name)["result"], cpu=cpu(it[name]["cpu"])["result"]))
    # A: the card gives what the processor gives
    if not broke(r, t, "A", "tests", "빠른 시험", "모두 통과"):
        log = r.files[f"out/logs/{r.items['tests']['attempts'][-1]['log']}"].decode(errors="replace")
        ran, skipped = re.search(r"^Ran (\d+) tests? in", log, re.M), re.search(r"^OK(?: \(skipped=(\d+)\))?", log, re.M)
        t.put("A", "빠른 시험 (그 노드의 CPU)", "모두 통과", f"{int(ran.group(1)) - int(skipped.group(1) or 0)} 개 통과 · {skipped.group(1) or 0} 개는 느린 시험이라 건너뜀" if ran and skipped else "시험의 끝 줄이 없음", bool(ran and skipped))
    if not broke(r, t, "A", "v0", "V0 공 하나가 날고 돈다", "운동량 · 모양"):
        known("v0")
    if not broke(r, t, "A", "v2", "V2 옆이 막힌 덩어리", "응력"):
        known("v2")
    cells = options(it["v3_two_24"])["--cells"]
    if not broke(r, t, "A", "v3_two_24", f"V3 공 둘 {cells} 칸", "힘"):
        known("v3_two_24")
        mine, theirs = r.table("v3_two_24"), read_csv((Path(reference) / f"{it['v3_two_24']['cpu']}.csv").read_text())
        if len(mine["d_cells"]) == len(theirs["d_cells"]):
            top = np.abs(theirs["F_lid_GPa_cell2"]).max()
            notes.append(f"V3 공 둘 {cells} 칸 · 뚜껑 힘의 곡선: GPU 와 CPU 의 가장 큰 차 = 가장 큰 힘의 {np.abs(mine['F_lid_GPa_cell2'] - theirs['F_lid_GPa_cell2']).max() / top:.1e} 배")
    names = [q for q in it if q.startswith("v7_")]
    if not any(broke(r, t, "A", q, f"V7 작은 침대 {q}", "번호") for q in names):
        r.made_alike(names)
        runs = {q: (r.table(q)["lid_height_um"], r.table(q)["p_lid_gpa"]) for q in names}
        D, most = numbering_rows(t, "A", runs, "v7_base", "V7: 번호만 바꾼 짝들의 평균 ≤ 되풀이한 짝과 흔든 짝 가운데 가장 큰 것")
        c = read_csv((Path(reference) / f"{it['v7_base']['cpu']}.csv").read_text())
        t.add("A", rn.known_lines(it["v7_base"], r.table("v7_base"), cpu=c, more=f" · 견줄 크기: 흔든 짝 {1e6 * most:.3g} · CPU 에서 빠른 셈만 끔 {OTHER_ROUNDING_KPA} kPa"))
    if not broke(r, t, "A", "probe", "등록 침대 8 칸의 처음 200 걸음", "멈추지 않음 (기술 조건)"):
        s = r._clock("probe")[-1]["median_s_per_step"]
        t.put("A", "등록 침대 8 칸의 처음 200 걸음 (메모리 · 시간)", "멈추지 않음 (기술 조건)", f"{r.frames('probe')[-1]['steps']} 걸음 · 걸음마다 {1e3 * s:.1f} ms → 블록 2 의 팔 하나 약 {s * STEPS_REGISTERED / 3600:.1f} 시간 ({STEPS_REGISTERED // 10000} 만 걸음으로 친 산술 · 눌리면 더 느릴 수 있다)", True)
    # B: spheres at 84 cells
    for name, what in (("v3_two_84", "공 둘"), ("v3_one_84", "공 하나 (벽)")):
        cells = options(it[name])["--cells"]
        if broke(r, t, "B", name, f"V3 {what} {cells} 칸", "힘"):
            continue
        q, c = r.result(name)["result"], cpu(it[name]["coarser"])
        w, v = q["worst_against_fe"], c["result"]["worst_against_fe"]
        t.put("B", f"V3 {what} {cells} 칸: 힘 ↔ 유한요소 (2 칸부터 가장 큰 차)", f"≤ {100 * LINES['sphere_force']:g} %", f"{100 * w:.2f} % (평균 {100 * q['mean_against_fe']:+.2f} %)", w <= LINES["sphere_force"] and not q["stopped"])
        t.put("B", f"V3 {what}: {c['inputs']['cells_per_diameter']} 칸보다 나쁘지 않다", f"≤ {100 * v:.2f} %", f"{100 * w:.2f} %", w <= v and not q["stopped"])
    if not broke(r, t, "B", "v3_two_84_old", "V3 공 둘 · 옛 닿는 규칙", "없음 (기록)", counts=False):
        q = r.result("v3_two_84_old")["result"]
        t.put("B", "V3 공 둘 · 옛 닿는 규칙 (none)", "없음 (기록)", f"가장 큰 차 {100 * q['worst_against_fe']:.1f} % · 평균 {100 * q['mean_against_fe']:+.1f} %" + (f" · 멈춤: {q['stopped'][:60]}" if q["stopped"] else ""), None)
    # C: does the bed settle
    beds = {name: reading(r, name) for name in it if it[name]["kind"] == "bed" and name != "probe" and not broke(r, t, "C", name, f"작은 침대 {name}", "읽기 · 단 새 규칙의 침대가 스스로 멈추면 통과가 아니다", counts=not it[name].get("old_rule"))}
    for rule, names in (("새 규칙", ["new12", "new16"]), ("옛 규칙", ["old08", "old12"])):
        a, b = (beds.get(q) for q in names)
        grids = " ↔ ".join(it[q]["args"][1] for q in names)
        if not a or not b or not a["held"] or not b["held"]:
            t.put("C", f"{rule}: {grids} 칸", "읽기", "값 없음 (목표에 못 닿았거나 기술 실패)", None)
            continue
        r.made_alike(names)
        ds, dm = abs(a["held"]["solid_fraction"] - b["held"]["solid_fraction"]), abs(share(a["held"]) - share(b["held"]))
        t.put("C", f"{rule}: {grids} 칸 · 유지 끝 고체 몫", f"'가라앉음' = 차 < {LINES['settled_solid']:g}", f"차 {ds:.4f} → {'가라앉음' if ds < LINES['settled_solid'] else '아직 움직임'}", None)
        t.put("C", f"{rule}: {grids} 칸 · 유지 끝 안쪽 AM 하중 몫", f"'가라앉음' = 차 < {LINES['settled_share']:g}", f"차 {dm:.3f} → {'가라앉음' if dm < LINES['settled_share'] else '아직 움직임'}" if math.isfinite(dm) else "값 없음 (한 재료가 당기는 중)", None)
    a, b = beds.get("new08"), beds.get("new08_slow")
    if a and b and a["held"] and b["held"]:
        r.made_alike(["new08", "new08_slow"])
        v = [r.receipt(q)["parts"][-1]["v_wall"] for q in ("new08", "new08_slow")]
        t.put("C", f"새 규칙 {options(it['new08'])['--cells']} 칸 · 판을 느리게", "없음 (읽기)", f"판 속도 {v[1] / v[0]:.2f} 배 → 유지 끝 고체 몫 {b['held']['solid_fraction'] - a['held']['solid_fraction']:+.4f} · 안쪽 AM 몫 {share(b['held']) - share(a['held']):+.3f}", None)
    # D
    if not broke(r, t, "D", "volume", "옛 항복 계산의 부피 손실", "없음 (기록)", counts=False):
        q = r.result("volume")
        t.put("D", "옛 항복 계산: 항복 한 걸음에 ln det F", "없음 (기록)", f"{q['drift_of_ln_det_f_per_yielding_step']:+.2e} (점 사이 흩어짐 {q['spread_between_points']:.1e} · CPU −5.9e-07) · 1 만 걸음이면 부피 {1e6 * q['drift_of_ln_det_f_per_yielding_step']:+.2f} %", None)
    text = f"\n### C 의 표 — 작은 침대 ({bed_words(it['new08'])})\n\n" + bed_table(r, beds)
    text += "\n### 걸음마다 걸린 시간 (가운데값)\n\n" + clock_table(r)
    lines = [q for q in t.rows if q["met"] is not None]
    missed = [q["item"] for q in lines if not q["met"]]
    shut = [q["item"] for q in lines if not q["met"] and not q.get("by_luck")]
    verdict = f"선 {len(lines)} 개 가운데 {len(lines) - len(missed)} 개를 넘었다.  " + ("블록 2 를 열지 않는다 — 까닭을 먼저 본다: " + " · ".join(missed) if shut else "블록 2 를 열 수 있다." + (
        "  (번호 줄은 못 넘음 — 운으로도 나오는 크기라 막지 않는다.  블록 2 가 등록 침대로 다시 잰다.)" if missed else ""))
    return t, notes, text, verdict


def gate_rows(r, t, notes, reference):
    """The gates once more, by the code the runner used on the spot.  Its verdict must be the one the numbers give."""
    for lane, names in r.plan["lanes"].items():
        for name in [q for q in names if r.plan["items"][q].get("gate") and q not in r.not_started]:
            item, rec = r.plan["items"][name], r.items[name]
            tag = f" · {lane}" if item["script"] == "v0_flight.py" else ""
            if broke(r, t, f"문 · {lane}", name, f"{name}: 계산", "멈추지 않음"):
                continue
            if item["script"] == "v7_numbering.py":
                rows = rn.known_lines(item, r.table(name), cpu=read_csv((mk.ROOT / item["cpu_file"]).read_text()))
            else:
                f = None if reference is None else Path(reference) / f"{item['cpu']}.json"
                rows = rn.known_lines(item, r.result(name)["result"], cpu=json.loads(f.read_text())["result"] if f else None)
            if [(q["item"], q["met"]) for q in rows] != [(q["item"], q["met"]) for q in rec.get("lines", [])] or (rec["status"] == "DONE") != all(q["met"] for q in rows):
                raise Refused(f"GATE_DIFFERS: {name}: the runner wrote {rec['status']}, the numbers say {[(q['item'], q['met']) for q in rows]}")
            t.add(f"문 · {lane}", [dict(q, item=q["item"] + tag) for q in rows])
        shut = [q for q in names if r.plan["items"][q].get("gate") and r.items[q]["status"] in rn.STOPPED and q not in r.not_started]
        if shut:
            notes.append(f"{lane}: " + ("문을 못 넘어 등록 침대를 시작하지 않았다" if r.items[shut[0]]["status"] == "NOT_MET" else "문의 시험이 스스로 멈춰 등록 침대를 시작하지 않았다"))


GUESSED = dict(as_it_is="−1.0e-08 (블록 1 · 2 에서 잼)", true_quotient="−1.5e-09", double_sums_true_quotient="−1.6e-09", double="2e-10 안", double_and_point_speeds="2e-10 안", mixed_points="지금 그대로와 비슷")          # plan2c.md §3, before anything of it ran on a card


def diagnosis_text(r):
    """The table of the diagnosis; None when the plan has none.  It has no line and takes none away, so it stands apart from the table of the lines."""
    name = next((q for q, item in r.plan["items"].items() if item.get("diagnosis")), None)
    if name is None:
        return None
    rec, f = r.items[name], [q for q in r.files if q.startswith(f"out/{name}/") and q.endswith(".json")]
    out = "\n### 까닭 재기 — 공이 카드에서 걸음마다 잃는 운동량 (선 없음)\n\n"
    if rec["status"] != "DONE":
        out += f"끝까지 재지 못했다 ({rec['status']}): {rec.get('why', '')[-200:].strip()}\n\n".replace("|", "/")
    if len(f) != 1:
        return out + "아무것도 적지 못했다.\n"
    d = r.json(f[0])["result"]
    out += f"**까닭 = {rn.cause(d)}** — 읽는 법은 결과 전에 정했다 (`plan2c.md` §3)\n"
    if d.get("account"):
        out += f"\n| 한 걸음의 몫 ({d['account']['steps']} 걸음 평균) | 걸음마다 | ± |\n|---|---|---|\n" + "".join(f"| {w} | {d['account'][k]['mean']:+.1e} | {d['account'][k]['uncertainty']:.0e} |\n" for k, w in rn.SHARES.items() if k in d["account"])
    if d.get("flights"):
        out += "\n| 비행 | 운동량 (걸음마다) | 회전 (걸음마다) | 한 걸음 (ms) | 결과 전의 짐작 |\n|---|---|---|---|---|\n" + "".join(
            f"| {w} | {q['momentum_per_step']:+.1e} | {'–' if q['spin_per_step'] is None else format(q['spin_per_step'], '+.1e')} | {'–' if q['ms_per_step'] is None else format(q['ms_per_step'], '.2f')} | {GUESSED.get(k, '짐작하지 않음')} |\n"
            for k, w in rn.FLIGHTS.items() for q in [d["flights"].get(k)] if q)
    says = [(w, d[k]) for k, w in (("reciprocal", "1 부터 2 까지의 수"), ("reciprocal_at_the_node_masses", "공의 마디 질량"), ("reciprocal_at_the_exact_node_masses", "바르게 더한 마디 질량")) if k in d]
    out += "\n" + "".join(f"- 이 기계의 1 ÷ x · {w} {q['numbers']:,} 개: 끝자리가 작게 틀림 {100 * q['too_small']:.1f} % · 크게 틀림 {100 * q['too_large']:.1f} % · 평균 치우침 {q['mean_error']:+.1e} (바르게 반올림하면 {q['mean_error_of_the_nearest']:+.1e})\n" for w, q in says)
    return out


def first_steps_text(r):
    """Time and memory of the registered bed from its first steps, where the plan has them."""
    for name, item in r.plan["items"].items():
        if item.get("times_the_arms") and r.items[name]["status"] in rn.FINISHED:
            return f"\n- {rn.arm_words(r._clock(name)[-1], item['times_the_arms'])}\n"
    return ""


def judge_2(r, reference):
    t, notes = Table(), []
    gate_rows(r, t, notes, reference)
    names = ("num_base", "num_again", "num_renumber", "num_shake")
    beds = {q: reading(r, q) for q in names if q not in r.not_started and not broke(r, t, "번호 짝", q, f"등록 침대 {q}", "유지 끝까지")}
    for q, b in beds.items():
        if not b["held"]:
            t.put("번호 짝", f"등록 침대 {q}", "목표에 닿고 유지 끝까지", "목표에 닿지 못함", False)
    if len(beds) == 4 and all(b["held"] for b in beds.values()):
        r.made_alike(names)
        runs = {q: pressing(r.frames(q)) for q in names}
        D, _ = numbering_rows(t, "번호 짝", runs, "num_base")
        pair = {(a, b): difference(runs[a], runs[b])[0] for i, a in enumerate(names) for b in names[i + 1:]}
        with_, without = [v for k, v in pair.items() if "num_renumber" in k], [v for k, v in pair.items() if "num_renumber" not in k]
        t.put("번호 짝", "같은 네 팔의 여섯 짝 모두 (둘째 읽기)", "없음 (운을 가리려고 함께 적음)", f"번호가 낀 세 짝의 평균 {1e6 * np.mean(with_):.3g} ↔ 끼지 않은 세 짝의 가장 큰 것 {1e6 * max(without):.3g} kPa", None)
        notes.append("한 프레임의 가장 큰 차: " + " · ".join(f"{q} {1e6 * D[q][1]:.3g} kPa" for q in names[1:]))
        h = beds["num_base"]["held"]
        t.put("옛 값과", "고체 몫 (유지 끝)", "없음 (견줌)", f"{h['solid_fraction']:.4f} ↔ 옛 프로그램 {OLD_BED['solid_fraction']}", None)
        t.put("옛 값과", "AM 하중 몫 (침대 안쪽 · 유지 끝)", "없음 (견줌)", f"{number(h['am_share_inside'])} · 옆에 적음: 뚜껑 {number(h['am_share_lid'])} (옛 프로그램의 뚜껑 {OLD_BED['am_share_lid']}) · 바닥 {number(h['am_share_floor'])}", None)
    if "springback" not in r.not_started and not broke(r, t, "떼기", "springback", "되튐", "없음 (기록)", counts=False):
        r.made_alike(["num_base_open", "num_base_open0"])
        s = {f"{q['damp_unload']:g}": q for q in r.result("springback")["opened"].values()}
        t.put("떼기", "되튐 (알갱이 높이 · 옛 프로그램의 정의)", "없음 (기록)", " · ".join(f"감쇠 {k} → {q['springback_pct']:.1f} %" for k, q in sorted(s.items(), reverse=True)) + f" ↔ 옛 프로그램 {OLD_BED['springback_pct']} % (감쇠 0.05)", None)
        for q in ("num_base_open", "num_base_open0"):
            last = r.receipt(q)["parts"][-1]
            if not (last["schedule"] or {}).get("detached"):
                notes.append(f"{q}: 뚜껑이 떨어지지 않은 채 끝났다 ({last['status']})")
    text = (diagnosis_text(r) or "") + first_steps_text(r) + f"\n### 네 팔 — 등록 침대 ({bed_words(r.plan['items']['num_base'])})\n\n" + bed_table(r, beds) + "\n### 걸음마다 걸린 시간 (가운데값)\n\n" + clock_table(r)
    lines = [q for q in t.rows if q["met"] is not None]
    missed = [q["item"] for q in lines if not q["met"]]
    return t, notes, text, f"선 {len(lines)} 개 가운데 {len(lines) - len(missed)} 개를 넘었다." + ("" if not missed else "  넘지 못한 것: " + " · ".join(missed))


def share(f):
    return math.nan if f["am_share_inside"] is None else f["am_share_inside"]


def reading(r, name):
    """What a bed says at the target (third frame in a row at the pressure) and at the end of the hold."""
    f = r.frames(name)
    load, hold = [q for q in f if q["phase"] == "load"], [q for q in f if q["phase"] == "hold"]
    reached = r.items[name]["status"] == "DONE" and bool(hold)
    return dict(target=load[-1] if reached else None, held=hold[-1] if reached else None, last=f[-1], unsolved=sum(q["unsolved"] or 0 for q in f), solves=sum(q["iterated"] or 0 for q in f), lost=max(q["surface_points_lost"] for q in f))


def bed_table(r, beds):
    out = "| 침대 | 때 | 뚜껑 압력 (GPa) | 높이 (µm) | 고체 몫 | 기공 | AM 하중 몫: 안쪽 (뚜껑 · 바닥) | 벽을 넘은 부피 % (AM · SE) 바닥 ; 뚜껑 |\n" + "|---" * 8 + "|\n"
    for name, b in beds.items():
        item = r.plan["items"][name]
        given = options(item)
        what = f"{name} ({given['--cells']} 칸 · {'옛' if item.get('old_rule') else '새'} 규칙 · 판 {given['--mach']})"
        for when, f in (("목표에 닿음", b["target"]), ("유지 끝", b["held"])) if b["held"] else (("못 닿고 끝남", b["last"]),):
            out += (f"| {what} | {when} | {f['p_lid_gpa']:.4f} | {f['lid_height_um']:.3f} | {f['solid_fraction']:.4f} | {f['porosity']:.4f} | {number(f['am_share_inside'])} ({number(f['am_share_lid'])} · {number(f['am_share_floor'])}) | "
                    + " ; ".join(" · ".join(f"{q:.2f}" for q in f[k]) for k in ("beyond_floor_pct", "beyond_lid_pct")) + " |\n")
    return out + "\n옛 규칙에서는 엔진이 알갱이마다의 벽 하중을 적지 않아 뚜껑과 바닥의 몫이 비어 있다.\n" if any(r.plan["items"][q].get("old_rule") for q in beds) else out


def clock_table(r):
    out = "| 항목 | 점 | 걸음 | 한 걸음 (ms) | 엔진 (분) | 모두 (분) |\n|---|---|---|---|---|---|\n"
    for name, rec in r.items.items():
        if rec["status"] != "FAILED" and r.plan["items"][name]["kind"] in ("problem", "bed"):
            q = r._clock(name)
            slow = [c["median_s_per_step"] for c in q if c["steps"]]
            out += f"| {name} | {max(c['points'] for c in q):,} | {sum(c['steps'] for c in q):,} | {1e3 * slow[-1]:.2f} | {sum(c['engine_s'] for c in q) / 60:.1f} | {sum(a.get('seconds', 0) for a in rec['attempts']) / 60:.1f} |\n"
    return out + f"\n모두 {sum(a.get('seconds', 0) for rec in r.items.values() for a in rec['attempts']) / 3600:.2f} 시간 (카드 한 장).\n"


def report(tgz, reference=None, tiny=False, expected=None):
    r = Return(tgz, expected, tiny)
    committed = mk.ROOT / mk.ENGINE_DIR / "known_solutions" / "out"
    t, notes, text, verdict = judge_1(r, reference or committed) if r.plan["stage"] == 1 else judge_2(r, None if tiny else committed)
    head = f"# GPU 단계 ② · 블록 {r.plan['stage']} 의 판정\n\n> {r.plan['label']} · physics_result false · 묶음 sha256 {hashlib.sha256(Path(tgz).read_bytes()).hexdigest()}\n> {r.arithmetic_words()}\n> {r.transfer_words()}\n"
    if tiny:
        head += "> **이 기계에서 만든 아주 작은 시험이다 — 값에 뜻이 없다**\n"
    out = head + f"\n**{verdict}**\n\n" + t.text() + ("\n" + "\n".join(f"- {q}" for q in notes) + "\n" if notes else "") + text
    if r.manifest.get("runner_sha256") != hashlib.sha256(mk.RUNNER.read_bytes()).hexdigest():
        out += "\n이 묶음을 만든 실행기는 지금 이 트리의 것과 다르다 (항목과 코드는 같다).\n"
    if r.not_started:
        out += f"\n{'앞의 것이 실패해' if r.plan['stage'] == 1 else '문이 닫혔거나 앞의 것이 실패해'} 시작하지 않은 것: {', '.join(r.not_started)}\n"
    return t, out, verdict, r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tgz")
    ap.add_argument("--save", type=Path, default=None, metavar="FOLDER", help="also write judge_bN.md and judge_bN.json there")
    ap.add_argument("--diagnosis", action="store_true", help="only the diagnosis of the lost momentum; nothing is judged, so the return need not be finished")
    ap.add_argument("--tiny", action="store_true", help="a trial made with the tiny blocks")
    ap.add_argument("--reference", type=Path, default=None, metavar="FOLDER", help="CPU results to compare with (only with --tiny)")
    a = ap.parse_args(argv)
    if a.reference is not None and not a.tiny:
        ap.error("--reference goes with --tiny: the real references are those committed in known_solutions/out")
    try:
        if a.diagnosis:
            words = diagnosis_text(Return(a.tgz, tiny=a.tiny, only_diagnosis=True))
            print(words or "이 묶음의 계획에는 까닭 재기가 없다.")
            return 0 if words else 2
        t, text, verdict, r = report(a.tgz, a.reference, a.tiny)
    except Refused as exc:
        print(f"거부: {exc}\n아무것도 판정하지 않았다." + ("  (까닭 재기만 보려면 --diagnosis)" if "NOT_FINISHED" in str(exc) and not a.diagnosis else ""), file=sys.stderr)
        return 2
    print(text)
    if a.save is not None:
        a.save.mkdir(parents=True, exist_ok=True)
        (a.save / f"judge_b{r.plan['stage']}.md").write_text(text, encoding="utf-8")
        (a.save / f"judge_b{r.plan['stage']}.json").write_text(json.dumps(dict(label=r.plan["label"], physics_result=False, stage=r.plan["stage"], verdict=verdict, rows=t.rows), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if all(q["met"] is not False for q in t.rows) else 1


if __name__ == "__main__":
    sys.exit(main())
