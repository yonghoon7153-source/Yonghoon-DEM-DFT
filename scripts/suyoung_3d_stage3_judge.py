#!/usr/bin/env python3
"""Reads what stage 3 (the yield value of SE from pressed pure-SE beds) brought back and says how it ended.  DEVELOPMENT_DATA_ONLY, physics_result false.

    python3 scripts/suyoung_3d_stage3_judge.py stage3_return.tgz [--save FOLDER]     the ending, the lines that led to it, the readings
    ... --look                                                                       a return that is not finished: the readings so far, no ending
    ... --tiny KIND                                                                  a trial made on this machine

The criteria are those of docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md and nothing else; they stand in the plan (scripts/make_suyoung_3d_stage3_block.py), and the
ending is said by the same function that chose the runs (walk, scripts/suyoung_3d_stage3_run.py), from the readings found here again:
  - the lid stood still: the rule asked once more of the frames, met at the last one and not at the one before
  - the inner porosity: once more from the solid by height, the lid height from the last frame
Refused (exit 2, nothing is judged): files missing, changed or added; another plan, engine, transfer, arithmetic, processor, packing or lid program than the plan says; a run that the walk
never asked for, or one it asks for that is not there.
Exit 0: a value.  1: another ending.  Needs NumPy only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tarfile

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage3_block as mk  # noqa: E402
import suyoung_3d_stage3_run as rn  # noqa: E402

PLAIN = re.compile(r"[\w.<>+/-]+")


class Refused(RuntimeError):
    """The return is not judged."""


def need(ok, word, *more):
    if not ok:
        raise Refused(": ".join([word, *map(str, more)]))


class Return:
    """The files of one tar file, after everything that can be checked without weighing a result has been checked."""

    def __init__(self, tgz, tiny=None, look=False, firm=False):
        self.files = self._open(tgz)
        self._sums()
        self.manifest, self.plan, want = self.json("MANIFEST.json"), self.json("plan.json"), json.loads(json.dumps(mk.plan(tiny, firm)))
        need(not self.plan == json.loads(json.dumps(mk.plan(tiny, not firm))), "ANOTHER_PLAN", f"it is what {mk.BLOCK if firm else mk.FIRM['block']} runs" + (", and --firm was given" if firm else "; if that one was registered: --firm"))
        need(self.plan == want, "ANOTHER_PLAN", "not what the block of this tree runs (different: " + ", ".join(k for k in sorted(set(want) | set(self.plan)) if want.get(k) != self.plan.get(k)) + ")")
        need(self.manifest.get("label") == want["label"] and self.manifest.get("physics_result") is False and self.manifest.get("stage") == want["stage"], "ANOTHER_LABEL")
        self.arch = "cuda" if self.plan["arch"] == "cuda" else "x64"
        for name in [q for q in self.files if re.fullmatch(r"out/door\.\w+\.json", q)]:
            self._door(name)
        self.runs = {q["run"]: q for name in sorted(self.files) if re.fullmatch(r"out/runs/\w+\.json", name) for q in [self.json(name)]}
        self.read = {run: self._run(run) for run, q in self.runs.items() if q["status"] == "DONE"}
        need(self.runs, "NOTHING_CAME_BACK")
        stray = [q for q in self.files if q.startswith("out/readings/") and Path(q).stem not in self.read]
        need(look or not stray, "READING_WITHOUT_ITS_RUN", *stray[:3])                    # (a return packed while lanes work may catch one between its reading and its entry)
        self.seen = {run: dict(failed=q["failed"], **(dict(porosity_pct=self.read[run]["inner_pct"]) if run in self.read else {})) for run, q in self.runs.items()}
        self.walk = rn.walk(self.plan, self.seen)
        self._as_the_walk_says()
        need(look or self.walk["ending"], "NOT_FINISHED", ", ".join(q["run"] for q in self.walk["runs"]))
        need(look or self.manifest.get("ending") == self.walk["ending"], "ENDING_DIFFERS", f"the runner said {self.manifest.get('ending')}, the readings say {self.walk['ending']}")

    @staticmethod
    def _open(tgz):
        out = {}
        try:
            with tarfile.open(tgz, "r:gz") as tf:
                for m in tf:
                    need(m.isfile() and PLAIN.fullmatch(m.name) and not m.name.startswith("/") and ".." not in m.name.split("/") and m.name not in out and m.size <= 1 << 29, "UNEXPECTED_MEMBER", m.name[:80])
                    out[m.name] = tf.extractfile(m).read()
        except (OSError, EOFError, tarfile.TarError) as exc:
            raise Refused(f"NOT_A_WHOLE_TAR_FILE: {type(exc).__name__}: {exc}") from exc
        return out

    def _sums(self):
        for name in ("SHA256SUMS", "MANIFEST.json", "plan.json"):
            need(name in self.files, "MISSING", name)
        want = {}
        for line in self.files["SHA256SUMS"].decode().splitlines():
            digest, _, name = line.partition("  ")
            want[name] = digest
        have = {name: hashlib.sha256(raw).hexdigest() for name, raw in self.files.items() if name != "SHA256SUMS"}
        wrong = sorted(q for q in set(want) | set(have) if want.get(q) != have.get(q))
        need(not wrong, "FILES_CHANGED", ", ".join(wrong[:5]) + (f" and {len(wrong) - 5} more" if len(wrong) > 5 else ""))

    def json(self, name):
        need(name in self.files, "MISSING", name)
        try:
            return json.loads(self.files[name])
        except ValueError as exc:
            raise Refused(f"NOT_READABLE: {name}: {exc}") from exc

    def _door(self, name):
        d, w = self.json(name), self.plan["versions"]
        if not d.get("ok"):
            return                                                                  # a job that was refused computed nothing
        v = d.get("versions", ["", "", ""])
        need(d.get("arch_wanted") == self.plan["arch"] and d.get("probe", {}).get("arch") == self.arch, "ANOTHER_PROCESSOR", name, d.get("probe"))
        need(v[0].startswith(w[0] + ".") and v[1:] == w[1:], "OTHER_VERSIONS", name, v)

    def curve(self, name):
        rows = self.files.get(f"out/curves/{name}.csv", b"").decode().splitlines()
        need(rows and rows[0] == ",".join(rn.CURVE), "MISSING", f"the frames of {name}")
        value = lambda k, q: q if k == "phase" else None if q == "" else float(q)
        return [{k: value(k, q) for k, q in zip(rn.CURVE, row.split(","))} for row in rows[1:]]

    def _run(self, run):
        """One reading, with everything it rests on: who made it, from which bed, under which lid."""
        p, rec, got = self.plan, self.runs[run], self.json(f"out/readings/{run}.json")
        spec, name = got["spec"], got["engine_name"]
        need(got["run"] == run == spec["run"] and spec == rec["spec"] and name == rec["engine_name"], "ANOTHER_RUN", run)
        need(got["label"] == p["label"] and got["physics_result"] is False, "ANOTHER_LABEL", run)
        receipt = self.json(f"out/beds/{name}.json")
        lid, k = p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]], p["packs"][spec["pack"]]
        se = dict(name="SE", e_gpa=22.06, nu=0.36, sigma_y_gpa=spec["sy"], rho=1.0)
        want = dict(code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"]["scripts/suyoung_3d_am_benchmark.py"], transfer=p["engine"]["transfer"], contact=p["engine"]["contact_rule"],
                    touch=p["engine"]["touch_rule"], wall_touch=p["engine"]["wall_touch_rule"], friction=[[spec["mu"]]], target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"],
                    servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], **({} if spec["lid"] == "longer" else dict(hold_steps=p["hold_most"] * 6 // spec["cells"])), **{f"material_0_SE_{q}": v for q, v in se.items() if q != "name"})
        for q in receipt["parts"]:
            need(q["arch"] == self.arch, "ANOTHER_PROCESSOR", run, q["arch"])
            need(q["settings"].get("code_sha256") == want["code_sha256"], "ANOTHER_ENGINE", run)
            need(q["settings"].get("transfer") == want["transfer"], "OTHER_TRANSFER", run, q["settings"].get("transfer"))
            need(q.get("fast_math") is False, "OTHER_ARITHMETIC", run, f"fast_math {q.get('fast_math')}")
            for key, v in want.items():
                need(q["settings"].get(key) == v, "OTHER_SETTINGS", run, f"{key} = {q['settings'].get(key)}, the plan says {v}")
            need(set(q.get("changed") or {}) <= ({"hold_steps"} if spec["lid"] == "longer" else set()), "OTHER_SETTINGS", run, f"changed on the way: {q.get('changed')}")
        need((got["engine_sha256"], got["transfer"], got["fast_math"], got["plan_sha256"]) == (want["code_sha256"], want["transfer"], False, self.manifest["plan_sha256"]), "ANOTHER_ENGINE", run, "the reading says otherwise")
        bed = dict(pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=k["n"], n_am=0, cells_per_d_se=spec["cells"], place="random")
        need({q: receipt["bed"].get(q) for q in bed} == bed and got["pack_sha256"] == k["sha256"] and receipt["bed_sha256"] == got["bed_sha256"] and receipt["grid"][0] == round(k["side_um"] * spec["cells"]), "ANOTHER_PACKING", run)
        self._lid(run, spec, receipt, got)
        self._porosity(run, got, k)
        return got

    def _lid(self, run, spec, receipt, got):
        """The lid did what the registration says: fast to 30 MPa, slower to 300, then held until it stood still (or twice as long)."""
        p, report, rows = self.plan, rn.held(receipt), self.curve(got["engine_name"])
        need(report is not None and rows, "NOT_FINISHED", run, "its hold has no end")
        need((report["still_rule"], report["servo_mean_frames"]) == (p["still"], p["servo_mean_frames"]), "OTHER_LID_PROGRAM", run, f"it asked for {report['still_rule']}, servo over {report['servo_mean_frames']} frames")
        steps = [q["steps"] for q in rows]
        need(steps[0] == 20 and all(b - a == 20 for a, b in zip(steps, steps[1:])) and steps[-1] == got["steps"] == receipt["parts"][-1]["last_step"], "FRAMES_MISSING", run, f"{len(steps)} frames, last step {steps[-1]:g}")
        load, hold = [q for q in rows if q["phase"] == "load"], [q for q in rows if q["phase"] == "hold"]
        need(len(load) + len(hold) == len(rows) and 20 * len(hold) == got["steps_hold"] == report["steps_hold"], "FRAMES_MISSING", run, "load and hold")
        lid = p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]]
        closed = lambda q: q["porosity"] <= got["start_porosity_pct"] / 100 - 0.05                             # rule of the engine: not slower before the porosity has fallen by 5 points
        first = next((i for i, q in enumerate(load) if closed(q) and q["p_lid_gpa"] >= lid["slow_at"] * p["target_gpa"]), None)
        fast = -load[0]["lid_v"]
        slow = [abs(-q["lid_v"] / fast - lid["slow_factor"]) < 1e-6 for q in load]
        need(first is not None and slow == [i > first for i in range(len(load))], "OTHER_LID_PROGRAM", run, f"the lid did not slow down when the pressure first reached {1e3 * lid['slow_at'] * p['target_gpa']:g} MPa")
        track = [[0, None, None, 100.0 * load[-1]["porosity"]]] + [[20 * (i + 1), 1e3 * q["p_lid_gpa"], 1e3 * q["p_floor_gpa"], 100.0 * q["porosity"]] for i, q in enumerate(hold)]
        still, rule = rn.stands_still(track, p["still"]), p["still"]
        if spec["lid"] == "longer":
            base = self.json(f"out/readings/{spec['of']}.json")
            need(got["steps_hold"] == 2 * base["steps_hold"], "OTHER_LID_PROGRAM", run, f"{got['steps_hold']} steps of hold, twice {base['steps_hold']} wanted")
            return
        need(still["met"] and got["still"]["met"] and got["steps_hold"] <= p["hold_most"], "NOT_STILL", run, still)
        need(all(abs(still[q] - got["still"][q]) < 1e-3 for q in ("lid_mpa", "floor_mpa", "porosity_change_pct")), "READING_DIFFERS", run, f"{still} against {got['still']}")
        need(got["steps_hold"] == rule["steps"] or not rn.stands_still(track[:-1], rule)["met"], "OTHER_LID_PROGRAM", run, "it stood still before and was held on")

    def _porosity(self, run, got, k):
        """The registered number once more, from the solid by height and the height of the lid in the last frame."""
        q, last, cut = got["profile"], self.curve(got["engine_name"])[-1], self.plan["cut_um"]
        need((q["side_um"], q["cut_um"]) == (k["side_um"], cut), "OTHER_CUT", run)
        height, edges, solid = last["lid_height_um"], q["edges_um"], q["solid_um3"]
        need(abs(height - got["height_um"]) < 1e-5 and abs(edges[0]) < 1e-9 and abs(edges[-1] - height) < 1e-5 and len(edges) == len(solid) + 1, "READING_DIFFERS", run, "height")
        inside = sum(v for a, b, v in zip(edges, edges[1:], solid) if a > cut - 1e-6 and b < height - cut + 1e-5)
        everything, area = sum(solid) + q["below_floor_um3"] + q["above_lid_um3"], k["side_um"] ** 2
        inner, whole = 100 * (1 - inside / (area * (height - 2 * cut))), 100 * (1 - everything / (area * height))
        need(abs(inner - got["inner_pct"]) < 1e-3 and abs(whole - got["whole_pct"]) < 1e-3 and abs(whole - 100 * last["porosity"]) < 1e-3, "READING_DIFFERS", run, f"inner {inner:.4f} against {got['inner_pct']:.4f}, whole {whole:.4f} against {got['whole_pct']:.4f}")
        need(abs(everything - k["n"] * math.pi / 6) < 1e-3 * k["n"], "SOLID_MISSING", run)

    def _as_the_walk_says(self):
        """Every run that was begun was one the walk had asked for, as it had asked for it.  The two arms are played one by one: with several cards one may be far ahead when the
        other brings the ending, and what its cards had begun until then had been asked for."""
        asked, zero = {}, lambda run: run.startswith("mu00")
        for arm in (zero, lambda run: not zero(run)):
            known = {}
            while True:
                for q in rn.walk(self.plan, known)["runs"]:
                    asked[q["run"]] = q
                new = {q: self.seen[q] for q in asked if arm(q) and q in self.seen and q not in known}
                if not new:
                    break
                known.update(new)
        for run, q in self.runs.items():
            need(run in asked, "RUN_NOBODY_ASKED_FOR", run)
            need(q["spec"] == json.loads(json.dumps(asked[run])), "OTHER_RUN_THAN_ASKED_FOR", run)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What it says
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def tick(met):
    return {True: "예", False: "**아니오**", None: "–"}[met]


def report(r, tgz=None):
    p, w = r.plan, r.walk
    g = p["walk"]
    out = "# 단계 ③ 순수 SE 의 항복 — 판정\n\n"
    out += f"> {p['label']} · physics_result false" + (f" · 묶음 sha256 {hashlib.sha256(Path(tgz).read_bytes()).hexdigest()}" if tgz else "") + "\n> 기준 = `docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md` 그대로 · 정밀한 셈 · 고친 엔진 (배정밀도로 옮김)\n"
    if p.get("variant"):
        out += f"> {p['variant']} · 등록 글 §13\n"
    if p["arch"] != "cuda":
        out += "> **이 기계에서 만든 아주 작은 시험이다 — 값에 뜻이 없다**\n"
    if w["ending"]:
        what = dict(VALUE=f"값 있음 — 항복 {w['value_gpa']} GPa (모델 안의 문턱이다 · LPSCl 의 실제 항복이 아니다)", NOT_REACHED="창에 못 닿음 — 값을 내지 않는다.  연화 재료를 열지는 1저자가 정한다", HOLD="보류 — 값을 쓰지 않는다.  까닭을 먼저 본다")[w["ending"]]
        out += f"\n## {what}\n\n" + "".join(f"- {q}\n" for q in w["why"])
    else:
        out += "\n## 덜 끝난 묶음 — 판정이 아니다\n\n- 아직 돌 런: " + ", ".join(q["run"] for q in w["runs"]) + "\n"
    out += f"\n### 걷기 (안쪽 기공 % · 찾는 값 {g['goal_pct']:g})\n\n| 팔 | 항복 (GPa) | 충전마다 | 평균 |\n|---|---|---|---|\n"
    for arm, words in zip(g["arms"], ("마찰 0.5", "마찰 0 (고르는 데 쓰지 않음)")):
        for y, each in w["arms"][arm]["each"].items():
            mean = w["arms"][arm]["mean"].get(y)
            out += f"| {words} | {y} | " + " · ".join("–" if q is None else f"{q:.2f}" for q in each) + f" | {'–' if mean is None else format(mean, '.2f')} |\n"
    zero = w["arms"]["mu00"]
    out += f"\n- 마찰 0: " + dict(BETWEEN=f"{g['goal_pct']:g} % 가 이웃 두 점 사이에 듦", ENOUGH=f"세 점 안에 {g['goal_pct']:g} % 를 사이에 두지 못함", END_OF_GRID="격자의 끝에 닿음", BROKE="기술 실패가 다시 해도 남음", OPEN="덜 끝남", WRONG_WAY="")[zero["state"]]
    if zero["state"] == "BETWEEN":
        grid, i = g["grid"], zero["pair"]
        out += f" → 곧게 이으면 {rn.between(grid[i], zero['mean'][f'{grid[i]:.2f}'], grid[i + 1], zero['mean'][f'{grid[i + 1]:.2f}'], g['goal_pct']):g} GPa (충전 하나 · 확인하지 않은 값)"
    out += "\n"
    lines = []
    if w["confirm"]:
        c, (lo, hi), (least, most) = w["confirm"], g["mean_pct"], g["each_pct"]
        lines += [(f"확인 · 항복 {w['value_gpa']:g} 에서 충전 셋의 평균", f"{lo:g}–{hi:g} %", f"{c['mean']:.2f} %", lo <= c["mean"] <= hi), ("확인 · 셋 모두", f"{least:g}–{most:g} %", " · ".join(f"{q:.2f}" for q in c["each"]) + " %", all(least <= q <= most for q in c["each"]))]
    lines += [(f"자격 · {q['what']} · 항복 {w['nearest_gpa']:g}", f"차 ≤ {q['line_pct']:g} %p", "–" if q["difference_pct"] is None else f"{q['difference_pct']:+.2f} %p", q["met"]) for q in w["checks"]]
    if lines:
        out += "\n### 선\n\n| 무엇 | 선 | 값 | 넘었나 |\n|---|---|---|---|\n" + "".join(f"| {a} | {b} | {c} | {tick(d)} |\n" for a, b, c, d in lines)
    out += "\n### 함께 적는 값\n\n| 런 | 마찰 · 항복 · 충전 · 칸 | 안쪽 기공 % | 전체 기공 % | 눌린 고체 몫 | 벽을 넘은 SE % (바닥 · 뚜껑) | 높이 µm | 뚜껑 · 바닥 MPa | 유지 (걸음) | 30 MPa 때 기공 % | 멈춤의 창에서 가장 높은 한 걸음의 뚜껑 압력 (MPa) | 거기서 못 푼 마디 (한 걸음에) | 잃은 겉면 점 (%) |\n" + "|---" * 13 + "|\n"
    for run, q in r.read.items():
        s, t, n = q["spec"], q["still"] or {}, p["still"]["steps"] // 20
        window = r.curve(q["engine_name"])[-n:]
        most, unsolved = 1e3 * max(f["p_lid_max_gpa"] for f in window), sum(f["unsolved"] for f in window) / (20 * n)
        lost = 100 * window[-1]["surface_points_lost"] / r.json(f"out/beds/{q['engine_name']}.json")["surface_points"]
        out += (f"| {run} | {s['mu']:g} · {s['sy']:g} · {s['pack']} · {s['cells']} | {q['inner_pct']:.2f} | {q['whole_pct']:.2f} | {q['solid_fraction']:.4f} | {q['beyond_floor_pct']:.2f} · {q['beyond_lid_pct']:.2f} | {q['height_um']:.3f} | "
                f"{t.get('lid_mpa', math.nan):.1f} · {t.get('floor_mpa', math.nan):.1f} | {q['steps_hold']:,} | {(q['slowed'] or {}).get('porosity_pct', math.nan):.1f} | {most:.0f} | {unsolved:.1f} | {lost:.3f} |\n")
    out += ("\n### 겉면 점\n\n잃은 점이 닿은 면에 흩어져 있으면 침대가 달라지지 않는다.  한 닿은 면에 몰려 구멍이 나면 두 알갱이가 그 자리에서 파고들어 기공이 낮게 읽힌다 (`trial.md` §4-6).  구멍이 나면 '겉면 점이 없는 쌍' 이 는다.\n\n"
            "| 런 | 잃은 몫 (%) | 겉면 점이 없는 쌍 (프레임마다 · 유지의 처음 1 만 걸음 → 마지막 1 만 걸음) |\n|---|---|---|\n")
    for run, q in r.read.items():
        hold = [f["pairs_without_surface_points"] for f in r.curve(q["engine_name"]) if f["phase"] == "hold"]
        n = min(p["still"]["steps"] // 20, len(hold))
        share = 100 * r.curve(q["engine_name"])[-1]["surface_points_lost"] / r.json(f"out/beds/{q['engine_name']}.json")["surface_points"]
        out += f"| {run} | {share:.3f} | {sum(hold[:n]) / n:.1f} → {sum(hold[-n:]) / n:.1f} |\n"
    early = [f"{run} {q['early']}" for run, q in r.read.items() if q["early"]]
    if early:
        out += "\n- 기공이 5 %p 내려가기 전에 30 MPa 를 넘은 프레임 (느슨한 침대의 부딪힘 · 엔진의 규칙대로 판은 그대로 빨랐다): " + " · ".join(early) + "\n"
    broke = [f"{run} ({q['failed']} 번: {' / '.join(a.get('why', '')[:120].strip() for a in q['attempts'] if a.get('status') == 'FAILED')})".replace("|", "/").replace("\n", " ") for run, q in r.runs.items() if q["failed"]]
    if broke:
        out += "\n- 스스로 멈춘 런: " + " · ".join(broke) + "\n"
    out += "\n### 시간\n\n| 런 | 점 | 걸음 | 한 걸음 (ms) | 시간 | 카드 메모리 (GiB) |\n|---|---|---|---|---|---|\n"
    total = 0.0
    for run, q in r.runs.items():
        spent = sum(a.get("seconds", 0.0) for a in q["attempts"])
        total += spent
        clocks = [r.json(f) for f in sorted(r.files) if re.fullmatch(rf"out/clock/{run}\.\d+\.json", f)]
        steps, used = sum(c["steps"] for c in clocks), [c["memory_used_mib"] for c in clocks if c.get("memory_used_mib")]
        points = r.read[run]["points"] if run in r.read else None
        out += f"| {run} | {'–' if points is None else format(points, ',')} | {steps:,} | {1e3 * sum(c['steps'] * (c['s_per_step'] or 0) for c in clocks) / steps if steps else math.nan:.1f} | {spent / 3600:.2f} | {format(max(used) / 1024, '.1f') if used else '–'} |\n"
    out += f"\n카드 시간 모두 {total / 3600:.1f}.\n"
    if r.manifest.get("runner_sha256") != hashlib.sha256(mk.RUNNER.read_bytes()).hexdigest():
        out += "\n이 묶음을 만든 실행기는 지금 이 트리의 것과 다르다 (계획과 엔진은 같다).\n"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tgz")
    ap.add_argument("--save", type=Path, default=None, metavar="FOLDER", help="also write judge_stage3.md and judge_stage3.json there")
    ap.add_argument("--look", action="store_true", help="a return that is not finished: the readings so far, no ending")
    ap.add_argument("--tiny", default=None, metavar="KIND", help="a trial made with the tiny beds")
    ap.add_argument("--firm", action="store_true", help="the second variant was registered (block3_firm.txt: the servo of the hold twice as firm)")
    a = ap.parse_args(argv)
    try:
        r = Return(a.tgz, a.tiny, a.look, a.firm)
        text = report(r, a.tgz)
    except Refused as exc:
        print(f"거부: {exc}\n아무것도 판정하지 않았다." + ("  (읽은 것만 보려면 --look)" if "NOT_FINISHED" in str(exc) else ""), file=sys.stderr)
        return 2
    print(text)
    if a.save is not None:
        a.save.mkdir(parents=True, exist_ok=True)
        (a.save / "judge_stage3.md").write_text(text, encoding="utf-8")
        (a.save / "judge_stage3.json").write_text(json.dumps(dict(label=r.plan["label"], physics_result=False, **{k: r.walk[k] for k in ("ending", "why", "value_gpa", "nearest_gpa", "arms", "confirm", "checks")}), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if r.walk["ending"] == "VALUE" else 1


if __name__ == "__main__":
    sys.exit(main())
