#!/usr/bin/env python3
"""Reads what stage 4 (the load share of AM inside pressed beds on two grids) brought back and says how it ended.  DEVELOPMENT_DATA_ONLY, physics_result false.

    python3 scripts/suyoung_3d_stage4_judge.py stage4_return.tgz [--save FOLDER]     the ending, the lines that led to it, what it asks of stage 5, the readings
    ... --look                                                                       a return that is not finished: the readings so far, no ending
    ... --tiny KIND                                                                  a trial made on this machine

The lines are those of docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md and nothing else; they stand in the plan (scripts/make_suyoung_3d_stage4_block.py), and the ending is
said by the same function that the screen on the cluster asked (weigh, scripts/suyoung_3d_stage4_run.py), from the readings counted here again:
  - the lid: 30 MPa, 300 MPa, and the stop rule asked once more of all frames (as in stage 3, scripts/suyoung_3d_stage3_judge.py)
  - the share, the solid fraction: means once more from the raw frames of the stretch in which the lid stood still; those frames must be the last ones of the curve
  - the share at the end once more from the table of the loads by height, which the runner took from the strain of the points by another formula than the engine's
Refused (exit 2, nothing is judged): files missing, changed or added; another plan, engine, transfer, arithmetic, processor, packing, place in the grid, material or lid program than the plan
says; a run that is not in the plan.
Exit 0: the share does not hang on the grid (inside the lines).  1: another ending.  Needs NumPy only.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage4_block as mk  # noqa: E402
import suyoung_3d_stage3_judge as three  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage4_run as rn  # noqa: E402

Refused, need, tick = three.Refused, three.need, three.tick
OLD = "scripts/suyoung_3d_am_benchmark.py"
AM = dict(e_gpa=140.0, nu=0.25, sigma_y_gpa=10.0, rho=4.85 / 1.64)
SE = dict(e_gpa=22.06, nu=0.36, rho=1.0)
near = lambda a, b, by=1e-6: a is None and b is None or a is not None and b is not None and abs(a - b) <= by * max(1.0, abs(a), abs(b))


class Return(three.Return):
    """The files of one tar file, after everything that can be checked without weighing a result has been checked.  How the tar file is opened, its sums, the doors of the jobs and the lid
    program are looked at as in stage 3."""

    def __init__(self, tgz, tiny=None, look=False):
        self.files = self._open(tgz)
        self._sums()
        self.manifest, self.plan, want = self.json("MANIFEST.json"), self.json("plan.json"), json.loads(json.dumps(mk.plan(tiny)))
        need(self.plan == want, "ANOTHER_PLAN", "not what the block of this tree runs (different: " + ", ".join(k for k in sorted(set(want) | set(self.plan)) if want.get(k) != self.plan.get(k)) + ")")
        need(self.manifest.get("label") == want["label"] and self.manifest.get("physics_result") is False and self.manifest.get("stage") == want["stage"], "ANOTHER_LABEL")
        self.arch = "cuda" if self.plan["arch"] == "cuda" else "x64"
        for name in [q for q in self.files if re.fullmatch(r"out/door\.\w+\.json", q)]:
            self._door(name)
        self.runs = {q["run"]: q for name in sorted(self.files) if re.fullmatch(r"out/runs/\w+\.json", name) for q in [self.json(name)]}
        need(self.runs, "NOTHING_CAME_BACK")
        asked = {q["run"]: q for q in self.plan["walk"]["runs"]}
        for run, q in self.runs.items():
            need(run in asked, "RUN_NOBODY_ASKED_FOR", run)
            need(q["spec"] in (asked[run], None), "OTHER_RUN_THAN_ASKED_FOR", run)
        self.read = {run: self._run(run) for run, q in self.runs.items() if q["status"] == "DONE"}
        stray = [q for q in self.files if q.startswith("out/readings/") and Path(q).stem not in self.read]
        need(look or not stray, "READING_WITHOUT_ITS_RUN", *stray[:3])
        self.seen = {run: dict(failed=q["failed"], **(rn.told(self.read[run]) if run in self.read else {})) for run, q in self.runs.items()}
        self.walk = rn.walk(self.plan, self.seen)
        need(look or self.walk["ending"], "NOT_FINISHED", ", ".join(q["run"] for q in self.walk["runs"]))
        need(look or self.manifest.get("ending") == self.walk["ending"], "ENDING_DIFFERS", f"the runner said {self.manifest.get('ending')}, the readings say {self.walk['ending']}")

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
        receipt, lid, k, cells = self.json(f"out/beds/{name}.json"), p["lids"]["main"], p["packs"][spec["pack"]], rn.cells_of(p, spec)
        want = dict(code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"][OLD], transfer=p["engine"]["transfer"], contact=p["engine"]["contact_rule"], touch=p["engine"]["touch_rule"],
                    wall_touch=p["engine"]["wall_touch_rule"], friction=[[p["mu_am"]["am"], p["mu_am"]["se"]], [p["mu_am"]["se"], spec["mu"]]], target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"],
                    servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=p["hold_steps"], **{f"material_0_AM_{q}": v for q, v in AM.items()}, **{f"material_1_SE_{q}": v for q, v in dict(SE, sigma_y_gpa=spec["sy"]).items()})
        for q in receipt["parts"]:
            need(q["arch"] == self.arch, "ANOTHER_PROCESSOR", run, q["arch"])
            need(q["settings"].get("code_sha256") == want["code_sha256"], "ANOTHER_ENGINE", run)
            need(q["settings"].get("transfer") == want["transfer"], "OTHER_TRANSFER", run, q["settings"].get("transfer"))
            need(q.get("fast_math") is False, "OTHER_ARITHMETIC", run, f"fast_math {q.get('fast_math')}")
            for a, v in want.items():
                have = q["settings"].get(a)
                need(near(have, v, 1e-12) if isinstance(v, float) and isinstance(have, (int, float)) else have == v, "OTHER_SETTINGS", run, f"{a} = {have}, the plan says {v}")
            need(not q.get("changed"), "OTHER_SETTINGS", run, f"changed on the way: {q.get('changed')}")
        need((got["engine_sha256"], got["transfer"], got["fast_math"], got["plan_sha256"]) == (want["code_sha256"], want["transfer"], False, self.manifest["plan_sha256"]), "ANOTHER_ENGINE", run, "the reading says otherwise")
        bed = dict(kind="packing", pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=k["n_se"], n_am=k["n_am"], cells_per_d_se=cells, shifted_cells=spec["shift"] or None)
        need({q: receipt["bed"].get(q) for q in bed} == bed and got["pack_sha256"] == k["sha256"] and receipt["bed_sha256"] == got["bed_sha256"] and receipt["grid"][:2] == [round(p["box"][q] * cells) for q in ("lx_um", "ly_um")], "ANOTHER_PACKING", run)
        q = p["beds"][rn.key(spec)]
        need((receipt["points"], receipt["surface_points"]) == (q["points"], q["marks"]), "ANOTHER_PACKING", run, "points")
        view = copy.copy(self)                                                       # the stop rule of a bed with AM counts its steps by the grid; everything else is asked as in stage 3
        view.plan = dict(p, still=p["still"][str(spec["cells"])], hold_most=10 ** 9)
        three.Return._lid(view, run, spec, receipt, got)
        self._share(run, got)
        return got

    def _share(self, run, got):
        """The registered numbers once more, from the raw frames and from the table of the loads."""
        p, spec, name, area = self.plan, got["spec"], got["engine_name"], self.plan["box"]["lx_um"] * self.plan["box"]["ly_um"]
        steps, curve = p["still"][str(spec["cells"])]["steps"], self.curve(name)
        need(f"out/windows/{name}.txt" in self.files, "MISSING", f"the last frames of {name}")
        try:
            rows = [json.loads(q) for q in self.files[f"out/windows/{name}.txt"].decode().splitlines()]
        except ValueError as exc:
            raise Refused(f"NOT_READABLE: the last frames of {name}: {exc}") from exc
        need(len(rows) == steps // 20 and [q["steps"] for q in rows] == [q["steps"] for q in curve[-len(rows):]], "FRAMES_MISSING", run, "the stretch in which the lid stood still")
        for a, b in zip(rows, curve[-len(rows):]):
            need(a["phase"] == "hold" and all(near(a[k], b[k], 1e-7) for k in ("p_lid_gpa", "p_floor_gpa", "p_inside_gpa", "am_share_inside", "solid_fraction", "porosity", "lid_height_um")), "READING_DIFFERS", run, f"frame {a['steps']} and the curve")
        mean = rn.window_of(rows, steps)[1]
        need(set(mean) == set(got["window"]) and all(all(near(a, b, 1e-9) for a, b in zip(v, got["window"][k])) and len(v) == len(got["window"][k]) if isinstance(v, list) else near(v, got["window"][k], 1e-9) for k, v in mean.items()), "READING_DIFFERS", run, "means")
        table, end = got["loads"], rows[-1]
        share, inside = rn.share_of(table, area)
        need(len(table["am"]) == len(table["se"]) == rn.SLICES and near(table["height_um"], end["lid_height_um"], 1e-6) and near(share, got["at_end"]["share"], 1e-9) and abs(share - end["am_share_inside"]) < 1e-3
             and abs(inside / end["p_inside_gpa"] - 1.0) < 1e-3, "READING_DIFFERS", run, f"loads by height: share {share:.5f}, {inside:.5f} GPa; the frame says {end['am_share_inside']:.5f}, {end['p_inside_gpa']:.5f}")
        need(len(table["grains_band"]) == p["packs"][spec["pack"]]["n_am"] and near(sum(table["grains_band"]), sum(table["am"][rn.BAND[0]:rn.BAND[1]]), 1e-6), "READING_DIFFERS", run, "the loads of the grains do not add up")
        need(abs(1.0 - p["beds"][rn.key(spec)]["solid_um"] / end["lid_height_um"] - end["porosity"]) < 1e-4, "SOLID_MISSING", run)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What it says
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def differences(w, line):
    """Rows of the table of the lines: what, line, value, met."""
    rows, half = [], 0.5
    for k, q in w["grid"].items():
        rows += [(f"{k} · 12 → 14 칸 · AM 몫 (안쪽)", f"< {line['share']:g}", "–" if q is None else f"{q['share']:+.4f}", None if q is None else abs(q["share"]) < line["share"]),
                 (f"{k} · 12 → 14 칸 · 고체 몫", f"< {line['solid']:g}", "–" if q is None else f"{q['solid']:+.4f}", None if q is None else abs(q["solid"]) < line["solid"]),
                 (f"{k} · 12 → 14 칸 · SE 가 지는 몫의 차", f"< {100 * line['se_part']:g} %", "–" if q is None else f"{100 * q['se_part']:.1f} %", None if q is None else q["se_part"] < line["se_part"])]
    for k, q in w["again"].items():
        rows += [(f"{k} · 12 칸 · 반 칸 옮김 · AM 몫", f"< {half * line['share']:g}", "–" if q is None else f"{q['share']:+.4f}", None if q is None else abs(q["share"]) < half * line["share"]),
                 (f"{k} · 12 칸 · 반 칸 옮김 · 고체 몫", f"< {half * line['solid']:g}", "–" if q is None else f"{q['solid']:+.4f}", None if q is None else abs(q["solid"]) < half * line["solid"])]
    return rows


def report(r, tgz=None):
    p, w = r.plan, r.walk
    line = p["walk"]["lines"]
    out = "# 단계 ④ AM 하중 몫과 격자 — 판정\n\n"
    out += f"> {p['label']} · physics_result false" + (f" · 묶음 sha256 {hashlib.sha256(Path(tgz).read_bytes()).hexdigest()}" if tgz else "") + "\n> 기준 = `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 그대로 · 정밀한 셈 · 고친 엔진 (배정밀도로 옮김)\n"
    y = p["yield_gpa"]
    out += f"> 항복 (단계 ③) = 마찰 0.5 에서 {y['mu05']} GPa" + ("" if y["mu00"] is None else f" · 마찰 0 에서 {y['mu00']} GPa") + f"\n> 판 = {p['lid_of']}\n"
    if p["arch"] != "cuda":
        out += "> **이 기계에서 만든 아주 작은 시험이다 — 값에 뜻이 없다**\n"
    if w["ending"]:
        what = dict(SAME="격자와 무관 (선 안) — 이 두 격자 사이에서만 한 말이다.  수렴이 아니다", GRID="격자에 달림 — AM 몫이 12 칸과 14 칸에서 선보다 크게 다르다", SCATTER="흔들림이 큼 — 격자 이야기를 하지 않는다", HOLD="보류 — 까닭을 먼저 본다")[w["ending"]]
        out += f"\n## {what}\n\n" + "".join(f"- {q}\n" for q in w["why"]) + "\n**단계 ⑤ 에서**\n\n" + "".join(f"- {q}\n" for q in w["next"])
    else:
        out += "\n## 덜 끝난 묶음 — 판정이 아니다\n\n- 아직 돌 런: " + " / ".join(rn.named(q["run"]) for q in w["runs"]) + "\n"
    out += "\n### 선\n\n| 무엇 | 선 | 값 | 선 안인가 |\n|---|---|---|---|\n" + "".join(f"| {a} | {b} | {c} | {tick(d)} |\n" for a, b, c, d in differences(w, line))
    for c, q in w["between"].items():
        if q:
            out += f"\n- 충전 사이 ({c} 칸 · s202 − s101): AM 몫 {q['share']:+.4f} · 고체 몫 {q['solid']:+.4f}"
    if w["zero"]:
        out += f"\n- 마찰 0 − 마찰 0.5 ({rn.named(w['zero']['one'])}): AM 몫 {w['zero']['share']:+.4f} · 고체 몫 {w['zero']['solid']:+.4f}"
    left = [(k, abs(q["share"])) for k, q in w["grid"].items() if q]
    if left:
        out += "\n- 14 칸에서 칸이 0 이 될 때까지 남았을 AM 몫 [산술 · 오차가 칸의 제곱 … 한 제곱으로 준다고 치면 12 → 14 의 차의 2.8 … 6 배]: " + " · ".join(f"{k} {rn.LEFT_AT_14[0] * d:.3f} … {rn.LEFT_AT_14[1] * d:.3f}" for k, d in left)
    out += "\n\n### 읽은 것 (뚜껑이 멈춘 동안의 평균)\n\n| 런 | AM 몫: 안쪽 | 그 사이 가장 낮은 · 높은 | 뚜껑 · 바닥 | 고체 몫 | 기공 % | 높이 µm | 뚜껑 · 안쪽 · 바닥 MPa | 유지 (걸음) | 30 MPa 때 기공 % | 못 푼 마디 (한 걸음에) | 잃은 겉면 점 % | 겉면 점이 없는 쌍 (한 프레임에 · 유지의 처음 10 % → 마지막 10 %) |\n" + "|---" * 13 + "|\n"
    two = lambda q: "–" if q is None else f"{q:.3f}"
    for q in p["walk"]["runs"]:
        g = r.read.get(q["run"])
        if g is None:
            continue
        v, n = g["window"], g["window"]["frames"]
        hold = [f for f in r.curve(g["engine_name"]) if f["phase"] == "hold"]
        few = max(1, len(hold) // 10)
        tail, bare = hold[-n:], [sum(f["pairs_without_surface_points"] for f in part) / few for part in (hold[:few], hold[-few:])]
        out += (f"| {rn.named(q['run'])} | **{v['share']:.4f}** | {v['share_lowest']:.4f} · {v['share_highest']:.4f} | {two(v['am_share_lid'])} · {two(v['am_share_floor'])} | {v['solid']:.4f} | {v['porosity_pct']:.2f} | {v['height_um']:.3f} | "
                f"{1e3 * v['p_lid_gpa']:.1f} · {1e3 * v['p_inside_gpa']:.1f} · {1e3 * v['p_floor_gpa']:.1f} | {g['steps_hold']:,} | {(g['slowed'] or {}).get('porosity_pct', math.nan):.1f} | {sum(f['unsolved'] for f in tail) / (20 * n):.1f} | {100 * g['at_end']['lost'] / g['surface_points']:.3f} | {bare[0]:.1f} → {bare[1]:.1f} |\n")
    out += "\n- 겉면 점이 닿은 면에서 흩어져 없어지면 침대가 달라지지 않는다.  한 면에 구멍이 나면 두 알갱이가 거기서 파고든다: 그러면 '겉면 점이 없는 쌍' 이 는다 (단계 ③ 의 `trial.md` §4-6).\n"
    out += "\n### 높이에 따른 AM 몫 (유지의 마지막 걸음 · 뚜껑 높이의 몫 · 점의 변형에서 다시 셈)\n\n| 런 | " + " | ".join(f"{i / 10:.1f}–{(i + 1) / 10:.1f}" for i in range(10)) + " |\n" + "|---" * 11 + "|\n"
    for run, g in r.read.items():
        t = g["loads"]
        out += f"| {rn.named(run)} | " + " | ".join(f"{sum(t['am'][2 * i:2 * i + 2]) / (sum(t['am'][2 * i:2 * i + 2]) + sum(t['se'][2 * i:2 * i + 2])):.2f}" for i in range(10)) + " |\n"
    n_am = max(k["n_am"] for k in p["packs"].values())
    out += f"\n### 어느 알갱이가 만든 차인가 (AM 알갱이마다 침대 안쪽 하중의 몫 × 1000)\n\n| 짝 | " + " | ".join(map(str, range(n_am))) + f" | 몇 알갱이 (1–{n_am}) | 같은 쪽 (0–1) |\n" + "|---" * (n_am + 3) + "|\n"
    for words, q in [(f"{k} · 12 → 14 칸", q) for k, q in w["grid"].items()] + [(f"{k} · 반 칸 옮김", q) for k, q in w["again"].items()] + [("마찰 0.5 → 0", w["zero"])]:
        if q:
            out += f"| {words} | " + " | ".join(f"{1e3 * (b - a):+.0f}" for a, b in zip(r.seen[q["one"]]["grains"], r.seen[q["two"]]["grains"])) + f" | {q['grains']:.1f} | {q['same_way']:.2f} |\n"
    broke = [f"{rn.named(run)}: {rn.reason(q)}".replace("|", "/") for run, q in r.runs.items() if q["failed"]]
    if broke:
        out += "\n- 스스로 멈춘 런 (다시 하지 않는다): " + " · ".join(broke) + "\n"
    out += "\n### 시간과 카드\n\n| 런 | 점 | 걸음 | 한 걸음 (ms) | 시간 | 카드 메모리 (GiB) | 색 (AM + SE) · 격자의 층: 시작할 때마다 |\n" + "|---" * 7 + "|\n"
    total = 0.0
    for run, q in r.runs.items():
        spent = sum(a.get("seconds", 0.0) for a in q["attempts"])
        total += spent
        clocks = [r.json(f) for f in sorted((f for f in r.files if re.fullmatch(rf"out/clock/{run}\.\d+\.json", f)), key=lambda f: int(f.split(".")[-2]))]
        steps, used = sum(c["steps"] for c in clocks), [c["memory_used_mib"] for c in clocks if c.get("memory_used_mib")]
        out += (f"| {rn.named(run)} | {p['beds'][rn.key(q['spec'])]['points']:,} | {steps:,} | {1e3 * sum(c['steps'] * (c['s_per_step'] or 0) for c in clocks) / steps if steps else math.nan:.1f} | {spent / 3600:.2f} | {format(max(used) / 1024, '.1f') if used else '–'} | "
                + " → ".join(f"{c['colours'][0]} + {c['colours'][1]} · {c['layers']}" for c in clocks) + " |\n")
    out += f"\n카드 시간 모두 {total / 3600:.1f}.\n"
    if s3.sha256(HERE / "suyoung_3d_stage4_run.py") != p["code"]["files"][mk.RUNNER]:
        out += "\n이 묶음을 만든 실행기는 지금 이 트리의 것과 다르다.\n"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tgz")
    ap.add_argument("--save", type=Path, default=None, metavar="FOLDER", help="also write judge_stage4.md and judge_stage4.json there")
    ap.add_argument("--look", action="store_true", help="a return that is not finished: the readings so far, no ending")
    ap.add_argument("--tiny", default=None, metavar="KIND", help="a trial made with the tiny beds")
    a = ap.parse_args(argv)
    try:
        r = Return(a.tgz, a.tiny, a.look)
        text = report(r, a.tgz)
    except Refused as exc:
        print(f"거부: {exc}\n아무것도 판정하지 않았다." + ("  (읽은 것만 보려면 --look)" if "NOT_FINISHED" in str(exc) else ""), file=sys.stderr)
        return 2
    print(text)
    if a.save is not None:
        a.save.mkdir(parents=True, exist_ok=True)
        (a.save / "judge_stage4.md").write_text(text, encoding="utf-8")
        keep = ("ending", "why", "next", "share", "solid", "grid", "again", "zero", "between", "packings")
        (a.save / "judge_stage4.json").write_text(json.dumps(dict(label=r.plan["label"], physics_result=False, yield_gpa=r.plan["yield_gpa"], **{k: r.walk.get(k) for k in keep}, readings={k: v["window"] for k, v in r.read.items()}), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if r.walk["ending"] == "SAME" else 1


if __name__ == "__main__":
    sys.exit(main())
