#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 — 침대 하나를 한 방향으로만 누르며 10 · 100 · 400 MPa 에서 멈춰 상태를 적는다 (제하 · 다시 누르기 · 결합망 없음).

    python3 scripts/req04_v8_press.py plan                                                              # 차례 · 속도 · 걸음 어림
    python3 scripts/req04_v8_press.py small --lmp <실행본> --out <새 폴더> --seed 777 --stops 20,100,250    # 작은 침대 (등록하지 않은 시드 · 압력)
    python3 scripts/req04_v8_press.py faces --out <그 폴더>                                               # 멈춤마다 입계 면 · 몫 · 표 (LAMMPS 없음)

몫: 보이드 연속체가 '어느 입계부터 손상되나' 를 답할 때 쓸 약한 입계 분포.  **제안 단계다** — 등록 글이 없으므로 봉인한 시드의 침대 (`bed`) 는 시작을 거부한다.
접촉 법칙 · 숫자 · 판 되먹임 · LAMMPS 를 모는 부분은 v7.2 실행기 (`req04_f0_runner.py`) 를 그대로 부른다.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_f0_runner as R  # noqa: E402
import req04_v8_faces as faces_mod  # noqa: E402
import req04_v8_table as table_mod  # noqa: E402

STOPS = (10, 100, 400)
SLOW_UP_TO, SPEED = 10, (0.2, 0.5)                             # 10 MPa 까지 0.2 m/s · 그 위 0.5 m/s (v7.2 L195 의 두 값)
Z_PLATE = 15448.0                                              # 위 판 비례 계수 [kPa ÷ (m/s)] = 고체 √(ρM) 의 2 배 — 7,724 는 450 MPa 의 침대에서 ±0.9 % 로 계속 출렁였다 (400 MPa 면 등록 한계 ±1 % 에 걸린다)
CTL_EVERY = 20                                                 # 걸음


def plan(stops: Sequence[float]) -> List[Tuple[float, float]]:
    """멈춤 → (압력, 판 속도).  오르는 차례가 아니면 거부한다 (한 방향으로만 누른다)."""
    stops = tuple(stops)
    if not stops or not all(isinstance(p, (int, float)) and math.isfinite(p) and p > 0 for p in stops) or any(b <= a for a, b in zip(stops, stops[1:])):
        raise R.Refuse(f"멈춤은 오르는 차례의 양수여야 한다: {stops}")
    return [(p, SPEED[0] if p <= SLOW_UP_TO else SPEED[1]) for p in stops]


class PressedBed(R.LammpsBed):
    """v7.2 의 침대 + 누르다 말고 접촉을 읽는 길."""

    def still_contacts(self) -> List[Tuple[int, int, float, float, float]]:
        """속도 · 각속도를 잠깐 0 으로 두고 그 순간의 접촉을 읽은 뒤, 속도를 비트까지 되돌린다 — 이어지는 누르기는 바뀌지 않는다."""
        cols = ("vx", "vy", "vz", "omegax", "omegay", "omegaz")
        self.s.do(f"write_dump all custom velocity.dump id {' '.join(cols)} modify sort id format float %.17g")
        f, = R.read_dump(self.folder / "velocity.dump")
        contacts = self.freeze()
        for k, c in enumerate(cols, 1):
            R.write_text(self.folder / f"back_{c}.txt", f"{len(f.rows)}\n" + "".join(f"{int(r[0])} {R.g17(r[k])}\n" for r in f.rows))
        self.s.do("".join(f"variable back_{c} atomfile back_{c}.txt\n" for c in cols) + "velocity all set v_back_vx v_back_vy v_back_vz\n"
                  "set group all omega v_back_omegax v_back_omegay v_back_omegaz\nrun 0 post no\n" + "".join(f"variable back_{c} delete\n" for c in cols))
        for name in ["velocity.dump", "contacts.dump"] + [f"back_{c}.txt" for c in cols]:
            os.unlink(self.folder / name)
        return contacts


def press_through(bed, stages: Sequence[Tuple[float, float]], num: dict, Z: float, cap_steps: float, at_hold_end: Callable[[float, dict], None], on_record=None) -> dict:
    """멈춤마다: 등록 속도로 누르고 (목표압 앞에서만 느려짐) → 등록 유지 → 적기.  되돌아가지 않는다."""
    rows, holds, W = [], [], 0.0
    for target, v in stages:
        out = R.drive_press_hold(bed, float(target), v, num["hold_S1_steps"], num["band"], num["record_every"], CTL_EVERY, Z, num["plate_clip"], "from_start", cap_steps, on_record)
        for r in out["rows"]:
            r["phase"] = f"{r['phase']}_{target:g}"
        rows += out["rows"]
        W += out["W_comp_fJ"]
        h = dict(out["hold"], P_MPa=target, KE_over_W_last=out["rows"][-1]["KE_fJ"] / W, steps=out["steps"])
        h["in_band"] = h["n_records"] == h["n_expected"] and h["P_min_MPa"] >= target * (1.0 - num["band"]) and h["P_max_MPa"] <= target * (1.0 + num["band"])
        h["quiet"] = h["KE_over_W_last"] <= num["ke_ratio"]
        holds.append(h)
        at_hold_end(target, h)
    return {"rows": rows, "holds": holds, "W_comp_fJ": W}


def write_state(folder: Path, P, atoms: Dict[int, Tuple[float, float, float, float]], contacts: Sequence[Tuple[int, int, float, float, float]], state: dict) -> None:
    """한 멈춤의 자리 · 반지름 · 접촉 (속도 0) · 압력과 밀도 — 실수는 유효 숫자 17 자리."""
    name = f"P{P:03g}" if P >= 100 else f"P{int(P):03d}"
    R.write_rows(Path(folder) / f"{name}_atoms.tsv", ("id", "x_um", "y_um", "z_um", "R_um"), (dict(zip(("id", "x_um", "y_um", "z_um", "R_um"), [str(i)] + [R.g17(x) for x in a])) for i, a in sorted(atoms.items())))
    R.write_rows(Path(folder) / f"{name}_contacts.tsv", ("i", "j", "dist_um", "F_n_nN", "area_um2"), (dict(zip(("i", "j", "dist_um", "F_n_nN", "area_um2"), [str(i), str(j)] + [R.g17(q) for q in c])) for i, j, *c in sorted(contacts)))
    R.write_json(Path(folder) / f"{name}_state.json", state)


def read_state(folder: Path, P) -> Tuple[dict, list, dict]:
    name = f"P{int(P):03d}"
    try:
        def lines(what):
            return [ln.split("\t") for ln in (Path(folder) / f"{name}_{what}.tsv").read_text(encoding="utf-8").splitlines()[1:]]
        atoms = {int(r[0]): tuple(float(x) for x in r[1:5]) for r in lines("atoms")}
        contacts = [(int(r[0]), int(r[1])) + tuple(float(x) for x in r[2:5]) for r in lines("contacts")]
        state = json.loads((Path(folder) / f"{name}_state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError, IndexError) as exc:
        raise R.Refuse(f"{name} 상태를 읽지 못했다: {type(exc).__name__}")
    if len(atoms) < 2 or any(len(a) != 4 for a in atoms.values()):
        raise R.Refuse(f"{name} 상태가 온전하지 않다")
    return atoms, contacts, state


def press_bed(ctx: R.Context, folder: Path, seed: int, stops: Sequence[float], stages: Optional[Sequence[Tuple[float, float]]] = None, damp_like: Optional[int] = None) -> dict:
    """침대 하나: S0 → 멈춤들.  damp_like = 감쇠를 어느 제작압의 등록값으로 둘까 (견주는 시험에서만 · 없으면 0.5 m/s 의 값)."""
    num, L = ctx.num, ctx.num["L_um"]
    d = R.derive(num, damp_like or max(num["v_S1"]))           # 감쇠 η_n 은 한 런에 하나 (도는 중에 접촉 법칙을 바꿀 수 없다)
    t0 = time.time()
    start, s0 = R.s0_pack(ctx, folder / "S0", d, seed)
    bed, track, spent = PressedBed(ctx, folder / "press", d, start), R.OverlapTracker(L, L), {}
    book = R.RecordFile(folder / "records.tsv", R.RECORD_COLUMNS)
    done: List[dict] = []

    def look(st, row):
        book.add(row)
        track.add(st.step, bed.atoms())

    def keep(P, hold):
        atoms, contacts, st = bed.atoms(), bed.still_contacts(), bed.state
        union = R.union_fraction(list(atoms.values()), L, L, bed.H, ctx.choices["mc_points"], ctx.choices["mc_seed"])
        spent[f"{P:g}"] = round(time.time() - t0, 1)
        state = {"P_MPa": P, "seed": seed, "step": st.step, "L_um": L, "H_um": bed.H, "P_top_MPa": st.P_top_MPa, "P_bot_MPa": st.P_bot_MPa, "p_vir_xx_yy_zz_MPa": list(st.p_vir_MPa), "hold": hold,
                 "density_mass": num["N"] * d["V0_um3"] / (L * L * bed.H), "density_union": union, "max_side_overlap_over_R": track.worst["side_over_R"], "n_push": sum(1 for c in contacts if c[3] > 0.0)}
        write_state(folder, P, atoms, contacts, state)
        done.append(state)
    try:
        out = press_through(bed, stages or plan(stops), num, Z_PLATE, d["cap_S1"], keep, look)
    finally:
        bed.close()
        book.close()
    out["states"], out["S0"], out["seconds_at_stop"], out["peak_gb"], out["steps"] = done, s0, spent, bed.s.peak_gb, bed.state.step
    R.write_json(folder / "press.json", {k: v for k, v in out.items() if k != "rows"})
    for p in ("press/session.out", "press/log.lammps", "press/session.in", "S0/log.lammps"):
        if (folder / p).exists():
            R.gzip_same(folder / p)
    return out


def faces_of(folder: Path, P, Ws: Sequence[float] = table_mod.W_ALL) -> dict:
    """멈춤 하나 → 면 목록 · 표 · 닫힘 점검."""
    atoms, contacts, st = read_state(folder, P)
    t = time.time()
    cells = faces_mod.tessellate(atoms, st["L_um"], st["H_um"])
    rows, info = table_mod.face_rows(cells, atoms, contacts)
    check = table_mod.closed(cells, rows)
    zs = sorted(a[2] for a in atoms.values())
    cuts = [faces_mod.cut_plane(cells, atoms, 0.5 * (zs[k] + zs[k + 1]), st["L_um"]) for k in range(len(zs) // 10, len(zs) - 1, max(1, len(zs) // 10))]
    check["cut_plane_worst"] = max(abs(c - 1.0) for c in cuts)
    if check["cut_plane_worst"] > 1.0e-11:
        check["failed"].append("cut_planes")
    name = f"P{int(P):03d}"
    R.write_rows(Path(folder) / f"{name}_faces.tsv", ("i", "j", "area_um2", "n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um", "population", "kind", "gap_um", "a_um", "a_over_R", "wide", "covered", "share"),
                 ({"i": str(r["i"]), "j": str(r["j"]), "area_um2": R.g17(r["area"]), "population": r["population"], "kind": r["kind"], "gap_um": R.g17(r["gap_um"]), "a_um": R.g17(r["a_um"]), "a_over_R": R.g17(r["a_over_R"]), "wide": str(int(r["wide"])), "covered": str(int(r["covered"])),
                   "share": R.g17(r["share"]), **dict(zip(("n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um"), map(R.g17, r["n"] + r["c"])))} for r in rows))
    tab = table_mod.table(rows, Ws)
    density = {"density_mass": st["density_mass"], "density_union": st["density_union"]["phi"]}
    R.write_json(Path(folder) / f"{name}_table.json", [dict(line, P_MPa=st["P_MPa"], seed=st["seed"], **density) for line in tab])
    return {"P_MPa": P, "check": check, "info": info, "n_rows_table": len(tab), "seconds": round(time.time() - t, 1), "rows": rows, "table": tab}


def sealed_seeds() -> set:
    return {R.seed_for(P, k) for P in STOPS for k in (1, 2, 3)}


def small_numbers(N: int, L: float) -> dict:
    return R.check_numbers(dict(R.registered_numbers(), N=N, L_um=L))


def run(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["plan", "small", "faces", "bed"])
    ap.add_argument("--lmp")
    ap.add_argument("--out")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--stops", default="", help="멈춤 압력 [MPa] · 쉼표로 (작은 침대에서만)")
    ap.add_argument("--n", type=int, default=200, help="작은 침대의 구 수")
    ap.add_argument("--go")
    a = ap.parse_args(argv)
    if a.what == "plan":
        num = R.registered_numbers()
        d = R.derive(num, 400)
        for P, v in plan(STOPS):
            print(f"  {P:>4} MPa · 판 {v} m/s · 유지 {num['hold_S1_steps']} 걸음 · 느려지기 시작 = 목표 − {Z_PLATE * v / 1e3:.1f} MPa")
        print(f"  dt {d['dt_us'] * 1e6:.2f} ps · η_n {d['eta']:.0f} pg/µs (한 런에 하나) · 판 계수 {Z_PLATE:.0f} kPa/(m/s) · {CTL_EVERY} 걸음마다")
        return 0
    if not a.out:
        raise R.Refuse("--out 이 있어야 한다")
    if a.what == "faces":
        bad = 0
        for p in sorted(Path(a.out).glob("P*_atoms.tsv")):
            r = faces_of(Path(a.out), int(p.name[1:4]))
            bad += bool(r["check"]["failed"])
            print(f"  {r['P_MPa']:>4} MPa · 면 {r['check']['n_faces']} · 접촉 {r['info']['n_contact']} · 점검 " + ("모두 닫힘" if not r["check"]["failed"] else "걸림: " + " · ".join(r["check"]["failed"])) + f" · {r['seconds']} 초")
        return 1 if bad else 0
    if a.what == "bed":
        raise R.Refuse("v8 은 등록 글이 없다 — 봉인한 시드의 침대는 1저자가 새 등록을 비준한 뒤에만 시작한다")
    if a.seed is None or not a.lmp:
        raise R.Refuse("--seed 와 --lmp 가 있어야 한다")
    if a.seed in sealed_seeds():
        raise R.Refuse("봉인한 시드로는 작은 시험을 하지 않는다")
    stops = [float(x) for x in a.stops.split(",")] if a.stops else []
    plan(stops)
    if set(stops) & set(STOPS) and a.n > 1000:
        raise R.Refuse("등록 크기의 침대를 등록 압력까지 누르는 것은 작은 시험이 아니다")
    num = small_numbers(a.n, 5.0)
    ctx = R.Context("f03", "demo", num, R.demo_choices(), R.need_file(a.lmp, "실행본"), R.new_folder(Path(a.out)), 4.0, 4.0)
    out = press_bed(ctx, ctx.folder, a.seed, stops)
    for s in out["states"]:
        print(f"  {s['P_MPa']:g} MPa · 걸음 {s['step']} · 유지 {'넘음' if s['hold']['in_band'] and s['hold']['quiet'] else '못 넘음'} · 미는 쌍 {s['n_push']}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except R.Refuse as exc:
        print(f"거부: {exc}", file=sys.stderr)
        sys.exit(2)
    except R.TechnicalStop as exc:
        print(f"기술 중지: {exc}", file=sys.stderr)
        sys.exit(3)
