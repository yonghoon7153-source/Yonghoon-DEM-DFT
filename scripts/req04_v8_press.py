#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 — 침대 하나를 한 방향으로만 누르며 멈춤마다 상태를 적는다 (제하 · 다시 누르기 · 결합망 없음).

    python3 scripts/req04_v8_press.py plan                                                              # 차례 · 속도 · 걸음 어림
    python3 scripts/req04_v8_press.py small --lmp <실행본> --out <새 폴더> --seed 777 --stops 20,90,250     # 작은 침대 (등록하지 않은 시드 · 압력)
    python3 scripts/req04_v8_press.py faces --out <그 폴더>                                               # 멈춤마다 입계 면 · 몫 · 표 (LAMMPS 없음)

몫: 보이드 연속체가 '어느 입계부터 손상되나' 를 답할 때 쓸 약한 입계 분포.  등록 시드의 침대 아홉은 `req04_v8_run.py` 로만 시작한다 (여기의 `bed` 는 거부한다).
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
from typing import Callable, Dict, List, NamedTuple, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_f0_runner as R  # noqa: E402
import req04_v8_faces as faces_mod  # noqa: E402
import req04_v8_table as table_mod  # noqa: E402

REG_DOC = "docs/reviews/w_ad_req04_pellet_prereg_v8_20261224.md"
STOPS, EXTRA = (10, 100, 400), (30, 200, 300)                  # 등록 압력 · 지나가며 더 적는 압력 (규칙을 더하지 않는다)
SLOW_UP_TO, SPEED = 10, (0.2, 0.5)                             # 10 MPa 까지 0.2 m/s · 그 위 0.5 m/s (v7.2 L195 의 두 값)
Z_PLATE = 15448.0                                              # 위 판 비례 계수 [kPa ÷ (m/s)] = 고체 √(ρM) 의 2 배 — 7,724 는 450 MPa 의 침대에서 ±0.9 % 로 계속 출렁였다 (400 MPa 면 등록 한계 ±1 % 에 걸린다)
CTL_EVERY = 20                                                 # 걸음
ENTER = 0.005                                                  # 유지는 목표압의 ±0.5 % 에 처음 든 기록부터 센다 (판정은 그 뒤 기록 모두 ±1 %) — ±1 % 에 닿자마자 세면 첫 기록이 늘 −1 % 끝에 걸려, 한 번만 내려앉아도 침대를 버린다


#: v8 의 숫자 → (값, 등록 글 v8 에 있는 글자).  시험이 글 · v7.2 의 숫자표와 견준다.
NUMBERS = {
    "N": (2112, "2,112"), "L_um": (12.0, "12.0 µm"), "R0_um": (0.5, "0.5 µm"), "phi0": (0.55, "0.55"), "rho": (1.64, "1.64"),
    "E_GPa": (22.06, "22.06 GPa"), "nu": (0.356, "0.356"), "Y_GPa": (0.20, "0.20 GPa"), "mu_t": (0.3, "마찰 0.3"), "dgamma": (0.0, "점착 0"),
    "stops": (STOPS, "10 · 100 · 400 MPa"), "extra": (EXTRA, "30 · 200 · 300 MPa"), "speeds": (SPEED, "10 MPa 까지 0.2 m/s · 그 위 0.5 m/s"),
    "hold_S1_steps": (20000, "20,000 걸음"), "enter": (ENTER, "±0.5 %"), "band": (0.01, "±1 %"), "ke_ratio": (1e-4, "10⁻⁴"), "record_every": (100, "100 걸음마다"),
    "s0_grow": (0.01, "1 % 큰 반지름"), "mc_points": (200000, "점 200,000 개"),
    "eta_pg_per_us": (2050.0, "2,050 pg/µs"), "Z_plate": (Z_PLATE, "15,448"), "ctl_every": (CTL_EVERY, "20 걸음마다"),
    "W_Jm2": (table_mod.W_ALL, "0.11 · 0.28 · 0.56 J/m²"), "wide": (table_mod.WIDE, "> 0.8"), "a95": (table_mod.A95, "> 0.95"), "reference_only": (table_mod.REFERENCE_ONLY, "1 % 를 넘으면"),
}


class Case(NamedTuple):
    """한 묶음: 등록 침대 아홉이거나, 같은 길을 가는 연습."""
    name: str                                                  # registered · rehearsal
    N: int
    L_um: float
    beds: Tuple[Tuple[str, int], ...]                          # (이름, 시드)
    stops: Tuple[int, ...]
    extra: Tuple[int, ...]

    def all_stops(self) -> Tuple[int, ...]:
        return tuple(sorted(self.stops + self.extra))


def registered_case() -> Case:
    """봉인한 시드 아홉 — bed1 … bed9 = 시드 표의 위에서 아래 차례.  침대마다 압력을 모두 거친다 (시드 표의 제작압 칸은 v7.2 의 묶음 이름일 뿐이다)."""
    seeds = [R.seed_for(P, k) for P in STOPS for k in (1, 2, 3)]
    return Case("registered", NUMBERS["N"][0], NUMBERS["L_um"][0], tuple((f"bed{n}", s) for n, s in enumerate(seeds, 1)), STOPS, EXTRA)


def rehearsal_case(word: str) -> Case:
    """연습: "구 수:침대 수" (200 이나 2112 · 침대 1–4).  등록하지 않은 시드와 압력만 쓴다."""
    box, seeds = {200: 5.0, 2112: 12.0}, (777, 4242, 31337, 271828)
    try:
        N, n = (int(x) for x in word.split(":"))
        L = box[N]
    except (ValueError, KeyError):
        raise R.Refuse(f"연습은 200:3 이나 2112:1 꼴이다 (받은 것 {word!r})")
    if not 1 <= n <= len(seeds):
        raise R.Refuse(f"연습 침대는 1–{len(seeds)} 개다")
    return Case("rehearsal", N, L, tuple((f"practice{k + 1}", s) for k, s in enumerate(seeds[:n])), (9, 90, 390), (28, 190, 290))


def numbers_of(case: Case) -> dict:
    """영수증에 적고 판정기가 견주는 숫자 전부."""
    out = {k: v for k, (v, _) in NUMBERS.items() if k not in ("N", "L_um", "stops", "extra", "speeds", "W_Jm2", "wide", "a95", "reference_only")}
    return dict(out, N=case.N, L_um=case.L_um, stops_MPa=list(case.stops), extra_MPa=list(case.extra), speeds_m_s=list(SPEED))


def v8_choices() -> dict:
    """등록에 숫자가 없던 자리 (S0 만드는 법 · 충전율 셈의 표본) 는 v7.2 의 선택 파일 그대로 · 판은 처음부터 되먹임."""
    return R.check_choices(dict(R.load_choices(R.ROOT / R.CHOICES_FILE), ctl_Z_over_solid=2.0, plate_slowdown="from_start"))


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


def judge_hold(records: Sequence[Tuple[int, float]], KE_last: float, work: float, target: float, num: dict) -> dict:
    """유지 하나의 판정 — 누르는 쪽과 판정기가 이 함수 하나를 쓴다.
    records = 그 유지의 (걸음, 판 압력) 전부 · 대역은 양끝을 안으로 친다 · work = 누르기 시작한 때부터 그 유지 끝까지 위 판이 한 일 (멈춤마다의 일을 차례로 더한 것)."""
    every, want = num["record_every"], num["hold_S1_steps"] // num["record_every"] + 1
    lo, hi = target * (1.0 - num["band"]), target * (1.0 + num["band"])
    whole = len(records) == want and all(b[0] - a[0] == every for a, b in zip(records, records[1:]))
    off = sum(1 for _, p in records if not lo <= p <= hi)
    quiet = KE_last <= num["ke_ratio"] * work
    why = "유지 기록이 모자라다" if not whole else f"유지 {len(records)} 기록 가운데 {off} 이 ±1 % 밖이다" if off else "" if quiet else "유지 끝에 아직 움직인다"
    return {"in_band": whole and not off, "quiet": quiet, "reason": why}


def press_through(bed, stages: Sequence[Tuple[float, float]], num: dict, Z: float, cap_steps: float, at_hold_end: Callable[[float, dict], None], on_record=None) -> dict:
    """멈춤마다: 등록 속도로 누르고 (목표압 앞에서만 느려짐) → 등록 유지 → 적기.  되돌아가지 않는다.
    on_record 가 받는 줄의 수는 되읽으면 끝자리까지 같은 글자다 — 파일에서 다시 센 판정이 누르는 쪽의 판정과 갈리지 않게."""
    rows, holds, W = [], [], 0.0
    for target, v in stages:
        note = (lambda st, row, t=target: on_record(st, {**{k: x if isinstance(x, str) else repr(x) for k, x in row.items()}, "phase": f"{row['phase']}_{t:g}"})) if on_record else None
        out = R.drive_press_hold(bed, float(target), v, num["hold_S1_steps"], ENTER, num["record_every"], CTL_EVERY, Z, num["plate_clip"], "from_start", cap_steps, note)
        held = [(r["step"], r["P_top_MPa"]) for r in out["rows"] if r["phase"] == "hold"]
        for r in out["rows"]:
            r["phase"] = f"{r['phase']}_{target:g}"
        rows += out["rows"]
        W += out["W_comp_fJ"]
        h = dict(out["hold"], P_MPa=target, KE_over_W_last=out["rows"][-1]["KE_fJ"] / W, steps=out["steps"])
        h.update(judge_hold(held, out["rows"][-1]["KE_fJ"], W, float(target), num))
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


def faces_of(folder: Path, P, Ws: Sequence[float] = table_mod.W_ALL, save: bool = True) -> dict:
    """멈춤 하나 → 면 목록 · 표 · 닫힘 점검.  save = 면 목록과 표를 그 폴더에 남긴다."""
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
    if sum(1 for c in contacts if c[3] > 0.0) != st["n_push"]:
        check["failed"].append("number_of_contacts")
    if not save:
        return {"P_MPa": P, "check": check, "info": info, "rows": rows, "atoms": atoms, "contacts": contacts, "state": st}
    name = f"P{int(P):03d}"
    R.write_rows(Path(folder) / f"{name}_faces.tsv", ("i", "j", "area_um2", "n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um", "population", "kind", "gap_um", "a_um", "a_over_R", "wide", "covered", "share"),
                 ({"i": str(r["i"]), "j": str(r["j"]), "area_um2": R.g17(r["area"]), "population": r["population"], "kind": r["kind"], "gap_um": R.g17(r["gap_um"]), "a_um": R.g17(r["a_um"]), "a_over_R": R.g17(r["a_over_R"]), "wide": str(int(r["wide"])), "covered": str(int(r["covered"])),
                   "share": R.g17(r["share"]), **dict(zip(("n_x", "n_y", "n_z", "c_x_um", "c_y_um", "c_z_um"), map(R.g17, r["n"] + r["c"])))} for r in rows))
    tab = table_mod.table(rows, Ws)
    density = {"density_mass": st["density_mass"], "density_union": st["density_union"]["phi"]}
    R.write_json(Path(folder) / f"{name}_table.json", [dict(line, P_MPa=st["P_MPa"], seed=st["seed"], **density) for line in tab])
    return {"P_MPa": P, "check": check, "info": info, "n_rows_table": len(tab), "seconds": round(time.time() - t, 1), "rows": rows, "table": tab}


def sealed_seeds() -> set:
    return {s for _, s in registered_case().beds}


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
        raise R.Refuse("등록 시드의 침대는 여기서 시작하지 않는다 — 1저자의 GO 와 봉인을 보는 req04_v8_run.py 로만")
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
