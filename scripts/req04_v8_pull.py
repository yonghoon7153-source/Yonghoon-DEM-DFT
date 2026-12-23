#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 제안 — 있어도 되고 없어도 되는 점검: 눌린 상태의 접촉을 그대로 결합해 (응력 없는 기준) 곧장 당겨 본다.

    python3 scripts/req04_v8_pull.py --lmp <실행본> --from <눌린 침대 폴더> --stop 20 --w 0.28 --out <새 폴더> [--rate 0.5]

규칙 = 등록 v7.2 의 S6: 위아래 그립 1.0 µm · 변형 0.10 까지 75,000 걸음 (빠르기 1/2 대조 = --rate 0.5) · 횡응력 0 (20 걸음마다 상자 x · y 를 맞춤) · 감쇠 ζ 0.08.
달라진 것 하나 = 시작 상태: 제하 · 다시 누르기 (S2 – S5) 를 거치지 않는다.
화면에는 '꼭대기가 있나 · 끊어졌나' 만 적고 응력은 파일에만 둔다.  이 값은 실측 자릿수와 견주는 확인이지 넘기는 양이 아니다 (등록 6-2).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import req04_f0_runner as R  # noqa: E402
import req04_v8_press as press  # noqa: E402

GRIP_UM, STRAIN, STEPS, CTL, CLIP = 1.0, 0.10, 75000, 20, (0.999, 1.001)
LATERAL_GAIN = 0.55 / 1.2e7                                    # 1/kPa — 앞 실행기 (req03 L905–L912) 의 값 그대로
RESIDUAL = 0.01                                                # 완전 분리 = 길이 끊기고 남은 힘 < 피크의 1 % (등록 6-2)
TAIL = 5                                                       # 꼭대기가 마지막 다섯 기록 안이면 아직 오르는 중으로 본다


def pull_speed(H_um: float, dt_us: float, rate: float) -> float:
    """위 그립의 속도 [m/s] — 유효 높이 (H − 1.0 µm) 의 0.10 을 75,000 ÷ rate 걸음에."""
    return rate * STRAIN * (H_um - GRIP_UM) / (STEPS * dt_us)


def connected(bonds: Iterable[Tuple[int, int]], bottom: Set[int], top: Set[int]) -> bool:
    """살아 있는 결합만 밟아 아래 그립에서 위 그립까지 갈 수 있나."""
    near: Dict[int, List[int]] = {}
    for i, j in bonds:
        near.setdefault(i, []).append(j)
        near.setdefault(j, []).append(i)
    seen, todo = set(bottom), list(bottom)
    while todo:
        for k in near.get(todo.pop(), ()):
            if k not in seen:
                seen.add(k)
                todo.append(k)
    return bool(seen & set(top))


def read_curve(curve: Sequence[Tuple[int, float, int]], joined: bool) -> dict:
    """(걸음, 응력, 남은 결합) 기록 → 꼭대기가 있나 · 어떻게 끝났나."""
    s = [r[1] for r in curve]
    k = max(range(len(s)), key=s.__getitem__)
    peak = s[k] > 0.0 and 0 < k < len(s) - TAIL
    rest = s[-1] / s[k] if s[k] > 0.0 else math.inf
    end = "strain_limit" if joined else "separated" if peak and abs(rest) < RESIDUAL else "cut_but_loaded"
    return {"peak": peak, "end": end, "bonds_lost_before_peak": curve[0][2] - curve[k][2], "stress_end_over_peak": rest}


def event_stresses(curve: Sequence[Tuple[int, float, int]], bonds: Sequence[Tuple[int, int]], events: Sequence[Tuple[int, int, int]], bottom: Set[int], top: Set[int]) -> dict:
    """첫 파단 · 손상 개시 (누적 ≥ max(5, 0.5 %)) · 연속 파단면 (길이 처음 끊김) 의 응력 = 그 사건 바로 앞 기록."""
    def before(step):
        return next((s for k, s, _ in reversed(curve) if k < step), None)
    alive, order = {tuple(sorted(b)) for b in bonds}, sorted(events)
    n_onset = max(5, math.ceil(0.005 * len(alive)))
    out = {"first": before(order[0][0]) if order else None, "onset": before(order[n_onset - 1][0]) if len(order) >= n_onset else None, "cut": None}
    for n, (step, i, j) in enumerate(order):
        alive.discard((min(i, j), max(i, j)))
        if (n + 1 == len(order) or order[n + 1][0] != step) and not connected(alive, bottom, top):
            out["cut"] = before(step)
            break
    return out


def pull(ctx: R.Context, folder: Path, atoms: Dict[int, Tuple[float, float, float, float]], contacts, L: float, H: float, W: float, rate: float = 1.0, every: int = 100) -> dict:
    num, g = ctx.num, R.g17
    b = R.build_bonds(num, atoms, contacts, L, L, W, "leave_unbonded")
    pairs = [(x["i"], x["j"]) for x in b["bonds"]]
    R.new_folder(folder)
    R.write_text(folder / "bonded.data", R.bonded_data(num, atoms, b, L, H))
    dt = b["T_b_min_us"] / num["dt_div"][0]
    bottom, top = ({i for i, a in atoms.items() if a[2] <= GRIP_UM}, {i for i, a in atoms.items() if a[2] >= H - GRIP_UM})
    if not bottom or not top or bottom & top or not connected(pairs, bottom, top):
        raise R.TechnicalStop("당기기 전에 이미 위아래가 이어져 있지 않거나 그립이 비었다")
    v, n = pull_speed(H, dt, rate), int(round(STEPS / rate))
    s = R.Session(ctx.cmd, folder, ctx.deadline, ctx.cap_gb)
    curve, side, A0 = [], 0.0, L * L
    try:
        head = R.bonded_head(num, atoms, b, f"store/local brk {every} time id1 id2 ")
        s.do(head.replace("boundary p p f", "boundary p p m", 1) + f"group top id {' '.join(map(str, sorted(top)))}\ngroup bot id {' '.join(map(str, sorted(bottom)))}\nfix in all nve/bpm/sphere\ntimestep {g(dt)}\n"
             f"variable vz atom {g(v)}*(z-{g(GRIP_UM)})/{g(H - 2.0 * GRIP_UM)}\nvelocity all set 0.0 0.0 v_vz\nvelocity bot set NULL NULL 0.0\nvelocity top set NULL NULL {g(v)}\n"
             "fix ft top setforce NULL NULL 0.0\nfix fb bot setforce NULL NULL 0.0\nthermo_modify norm no lost error\nthermo 0\nrun 0 post no\n")
        s.do(f"compute pv all pressure NULL virial\ndump brk all local {every} broken.dump f_brk[1] f_brk[2] f_brk[3]\nthermo_style custom step f_ft[3] f_fb[3] c_pv[1] c_pv[2] vol lx ly bonds\nrun 0 post no\n"
             + "".join(f"variable s{x} equal 1.0-{g(LATERAL_GAIN)}*c_pv[{k}]*vol/(lx*ly*({g(H)}+{g(v)}*step*dt))\n"
                       f"variable k{x} equal (v_s{x}<{CLIP[0]})*{CLIP[0]}+(v_s{x}>{CLIP[1]})*{CLIP[1]}+(v_s{x}>={CLIP[0]})*(v_s{x}<={CLIP[1]})*v_s{x}\n" for k, x in ((1, "x"), (2, "y"))))

        def look():
            nonlocal side
            st, ft, fb, sx, sy, vol, lx, ly, nb = s.read(["step", "f_ft[3]", "f_fb[3]", "c_pv[1]", "c_pv[2]", "vol", "lx", "ly", "bonds"])
            curve.append((int(st), 0.5 * (fb - ft) / A0 / R.MPA, int(nb)))             # 공칭 = 시작 단면 기준 (등록 6-2) · 두 그립의 평균
            side = max([side] + [abs(q) * vol / (lx * ly * (H + v * st * dt)) / R.MPA for q in (sx, sy)])
        look()
        for _ in range(n // every):
            s.do(f'run {every} post no every {CTL} "change_box all x scale ${{kx}} y scale ${{ky}} remap"')
            look()
        s.do("write_dump all local left.dump c_bp[1] c_bp[2]")
    finally:
        s.close()
    events = [(int(r[0]), int(r[1]), int(r[2])) for f in R.read_dump(folder / "broken.dump") for r in f.rows]
    left, = R.read_dump(folder / "left.dump")
    alive = [(int(r[0]), int(r[1])) for r in left.rows]
    if len(pairs) - len({tuple(sorted(e[1:])) for e in events}) != len(alive) or len(alive) != curve[-1][2]:
        raise R.TechnicalStop(f"끊긴 결합의 장부가 맞지 않는다: 처음 {len(pairs)} · 사건 {len(events)} · 남음 {len(alive)}")
    peak = max(s for _, s, _ in curve)
    out = {"n_bonds": len(pairs), "n_force_without_area": b["n_force_without_area"], "n_grip": [len(bottom), len(top)], "dt_us": dt, "speed_m_s": v, "rate": rate, "W_Jm2": W,
           **read_curve(curve, connected(alive, bottom, top)), "peak_MPa": peak, "events_MPa": event_stresses(curve, pairs, events, bottom, top), "side_over_peak_worst": side / peak if peak > 0.0 else None}
    R.write_rows(folder / "curve.tsv", ("step", "stress_MPa", "bonds"), ({"step": str(k), "stress_MPa": R.g17(x), "bonds": str(q)} for k, x, q in curve))
    R.write_json(folder / "pull.json", out)
    return out


def run(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, kind in (("--lmp", str), ("--from", str), ("--stop", int), ("--w", float), ("--out", str)):
        ap.add_argument(name, type=kind, required=True, dest=name.strip("-").replace("from", "source"))
    ap.add_argument("--rate", type=float, default=1.0, choices=(1.0, 0.5))
    a = ap.parse_args(argv)
    atoms, contacts, st = press.read_state(Path(a.source), a.stop)
    if st["seed"] in press.sealed_seeds():
        raise R.Refuse("봉인한 시드의 침대다 — v8 이 등록되기 전에는 당기지 않는다")
    num = R.check_numbers(dict(R.registered_numbers(), N=len(atoms), L_um=st["L_um"]))
    ctx = R.Context("f07", "demo", num, R.demo_choices(), R.need_file(a.lmp, "실행본"), R.new_folder(Path(a.out)), 4.0, 4.0)
    r = pull(ctx, ctx.folder / "pull", atoms, contacts, st["L_um"], st["H_um"], a.w, a.rate)
    print(f"  {a.stop} MPa · 결합 {r['n_bonds']} · 꼭대기 {'있음' if r['peak'] else '없음'} · 끝 = " + {"separated": "완전 분리", "strain_limit": "변형 상한까지 이어져 있음", "cut_but_loaded": "길은 끊겼는데 힘이 남음"}[r["end"]])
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
