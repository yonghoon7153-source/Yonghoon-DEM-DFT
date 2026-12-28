"""설계서가 값을 적지 않았거나 다르게 읽을 수 있는 자리를 바꿔 C3c 전체를 다시 풀고 다시 판정해, 어느 판정이 그 선택에 걸려 있는지 본다. 사후 확인 — 판정 · 규칙 · 표는 바꾸지 않는다. 진단 전용 · 인용 금지.
사용: reading_check.py <견줄 표 폴더> <임시 폴더> [이름 … 또는 settle · unpressed · map_cycles]"""
import contextlib
import csv
import io
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c3_judge as J  # noqa: E402
import c3_ledger as L  # noqa: E402
import c3_protocol as R  # noqa: E402
import c3b_run as B  # noqa: E402
import c3c_run as C  # noqa: E402

VERDICT = ("status", "readable", "rule1a", "r_P", "f_P", "r_star", "rung2", "rung3", "rung4")
USED = "판정에 쓴 것은 예비 사이클 3 번 · 본체가 완전 방전 (x0) 에서 시작 · 시험 SOC 0.8026 · 0.5064 · 0.2103 · 전류는 활물질 전체 기준"
CHANGE = {"same": ("아무것도 안 바꿈 (이 스크립트의 확인)", {}),
          "body_top": ("본체가 완전 충전 (x_top) 에서 시작", {"top": True}),
          "z_name": ("시험 SOC 를 이름 그대로 0.8 · 0.5 · 0.2", {"z": True}),
          "rate_qb": ("전류와 끊는 전류를 이어진 몫 기준으로 (q_b 배)", {"qb": True}),
          "pre4": ("예비 사이클 4 번", {"n": 4}),
          "pre4_top": ("예비 사이클 4 번 · 본체가 완전 충전에서 시작", {"n": 4, "top": True}),
          "pre4_z": ("예비 사이클 4 번 · 시험 SOC 를 이름 그대로", {"n": 4, "z": True}),
          "pre10": ("예비 사이클 10 번", {"n": 10}),
          "pre10_top": ("예비 사이클 10 번 · 본체가 완전 충전에서 시작", {"n": 10, "top": True})}
OURS = Path(sys.argv[1]) if len(sys.argv) > 1 else None             # 견줄 표 — main 이 sys.argv 를 바꾸므로 먼저 읽어 둔다
front, play, solve = R.front, R.play, R.solve_family


def front_top(t):
    g = front(t)
    nb = len(g) - (1 if t["slow"] else 0)
    return [replace(x, x=L.XT) for x in g[:nb]] + g[nb:]


def solve_qb(family, **num):
    """전류 · 끊는 전류를 q_b 배 (전하로 끊는 단계의 전하는 그대로)"""
    k = family[0]["qb"]
    one = {"I": lambda s: ("I", s[1] * k, s[2]), "V": lambda s: ("V", s[1], None if s[2] is None else s[2] * k, s[3]), "Q": lambda s: ("Q", s[1] * k, s[2]), "R": lambda s: s}
    R.play = lambda groups, steps, **n: play(groups, [one[s[0]](s) for s in steps], **n)
    try:
        return solve(family, **num)
    finally:
        R.play = play


@contextlib.contextmanager
def changed(top=False, n=3, z=False, qb=False):
    keep = R.front, R.Z, R.steps_a, R.solve_family
    try:
        if top:
            R.front = front_top
        if z:
            R.Z = {s: float(s) for s in R.Z}
        if qb:
            R.solve_family = solve_qb
        R.steps_a = lambda: n * (R.CHARGE + R.DISCHARGE)
        yield
    finally:
        R.front, R.Z, R.steps_a, R.solve_family = keep


def settle_job(job):
    """예비 사이클 n 번 · 출발 상태 하나 → 저항형 느린 입자의 D(10 h) 와 보통 묶음의 거짓 주장 확률 (닫힌 식)"""
    app, soc, rw, n, top = job
    R.front = front_top if top else front                            # 작업자 프로세스는 앞 작업의 설정을 물려받으므로 늘 새로 정한다
    R.steps_a = lambda: n * (R.CHARGE + R.DISCHARGE)
    t = next(t for t in R.truths() if t["id"] == f"N2|{app}|{soc}|t10|rw{rw:g}")
    q = R.solve_family([t])[t["id"]]
    return job, q["D10"], J.p_claim(app, q["D10"], q["G"], q["xc"], t["qb"], "보통", 10, J.SIGN[app])


def settle():
    print("## 예비 사이클을 몇 번 돌려야 출발 상태가 지워지나 — D(10 h) [mV] 와 거짓 주장 확률 (닫힌 식 · 보통 묶음 · t1 10 h) · 본체가 완전 방전 / 완전 충전에서 시작")
    cases, ns = (("chg", "0.5", 30.0), ("chg", "0.8", 100.0)), (1, 2, 3, 4, 5, 7, 10, 20)
    with ProcessPoolExecutor(4) as pool:
        got = {j: (d, p) for j, d, p in pool.map(settle_job, [(*c, n, top) for c in cases for n in ns[::-1] for top in (False, True)])}
    known = {(x["app"], x["soc"], float(x["rw"])): float(x["D"]) for x in table(OURS, "c3c_slow.csv") if x["rw"] and (x["group"], x["noise"], x["t1"], x["t2"]) == ("N2", "보통", "10", "10")}
    for c in cases:
        assert abs(got[(*c, 3, False)][0] - known[c]) < 1e-6, "판정에 쓴 값 (3 번 · 완전 방전) 과 다름"
        print(f"  {c[0]} {c[1]} · r_w {c[2]:g}: " + " | ".join(f"{n} 번 {got[(*c, n, False)][0]:+.3f} ({got[(*c, n, False)][1]:.3f}) / {got[(*c, n, True)][0]:+.3f} ({got[(*c, n, True)][1]:.3f})" for n in ns))


def unpressed_job(t):
    """안 누른 가지를 끝까지 돌려 한 바퀴 용량이 얼마나 바뀌는지"""
    num = {}
    g, ra = R.play(R.front(t), R.steps_a(), **num)
    g, _ = R.play(g, R.steps_b(t["app"]), **num)
    Qb = R.q_discharge(ra[-4:])
    g, _ = R.play(g, R.steps_c(t["app"], t["soc"], Qb) + R.steps_d(t["t1"]), **num)
    g, _, _, _, _ = R._branch(t, g, None, t["app"], num)
    _, rh = R.play(g, R.steps_h(t["app"]), **num)
    return t["id"], R.q_discharge(rh) - Qb


def unpressed():
    print("## 안 누른 셀의 한 바퀴 용량 변화 (Q_a − Q_b · 활물질 전체의 몫 · t1 10 h) — N0 고른 본체 · N2 느린 입자 5 % · N4 느린 입자 없이 확산이 10 배 느리거나 (D0.1) 크기가 다른 두 무리로 된 (two) 본체")
    ts = [t for t in R.truths() if t["group"] in ("N0", "N2", "N4") and t["t1"] == 10]
    with ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(unpressed_job, ts))
    for g in ("N0", "N2", "N4"):
        v = {k: x for k, x in got.items() if k.startswith(g)}
        lo, hi = min(v, key=v.get), max(v, key=v.get)
        print(f"  {g}: {v[lo]:+.5f} ({lo}) – {v[hi]:+.5f} ({hi})")
    print("  N4 줄마다: " + " · ".join(f"{k[3:]} {x:+.5f}" for k, x in got.items() if k.startswith("N4")))
    print("  용량 문턱: " + " · ".join(f"{nz} {J.q_crit(nz):.4f}" for nz in J.NOISE))


def map_job(run, n=20):
    g, (c, d), out = R.b_groups(run), R.OPS[run["op"]], []
    for _ in range(n):
        g, rc = R.play(g, c, dt_out=600.0)
        g, rd = R.play(g, d, dt_out=600.0)
        out.append(R.b_read(rc, rd)["Qd"])
    return run["op"], run["kind"], run["value"], out


def map_cycles():
    """느린 입자 지도를 20 사이클까지 돌려 문장의 경계가 어디로 가는지 (몫 0.1)"""
    with ProcessPoolExecutor(4) as pool:
        q = {(o, k, v): np.array(x) for o, k, v, x in pool.map(map_job, [r for r in R.b_runs() if r["w"] == 0.1], chunksize=2)}
    m = {key: 1 - x / q[key[0], "fw", 1.0] for key, x in q.items()}
    m = {key: x / 0.1 for key, x in m.items()}
    worst = max(abs(m[r["op"], r["kind"], float(r["value"])][2] - float(r["M_over_w_3"])) for r in table(OURS, "c3b_map.csv"))
    assert worst < 1e-9, "셋째 사이클이 표와 다름"
    at = (3, 4, 5, 10, 20)
    print(f"## 느린 입자 지도를 20 사이클까지 (몫 0.1 · 셋째 사이클은 표와 {worst:.0e} 안에서 같다) — 사이클 {' · '.join(map(str, at))} 에서 경계가 있는 두 시험값 사이")
    for k, lv, name in (("rw", 0.05, "저항형 · 못 쓰는 비율 5 % (문장 1)"), ("fw", 0.05, "반응형 · 5 %"), ("rw", 0.95, "저항형 · 95 % (문장 3)"), ("fw", 0.95, "반응형 · 95 %")):
        print(f"- {name}")
        for o in R.OPS:
            c = [R.crossing(B.SLOWER[k], [m[o, k, v][n - 1] for v in B.SLOWER[k]], lv) for n in at]
            print(f"  {o}: " + " | ".join(f"{a} – {b}" for a, b in c) + ("" if len(set(c)) == 1 else "   ← 옮겨 감"))
    print("- 못 쓰는 비율 % (사이클 " + " · ".join(map(str, at)) + ")")
    for k, v in (("rw", 3.0), ("rw", 10.0), ("rw", 30.0), ("rw", 100.0), ("fw", 1e-4), ("fw", 1e-5), ("fw", 1e-6)):
        print(f"  {k} {v:g}: " + " · ".join(f"{o} " + "/".join(f"{100 * m[o, k, v][n - 1]:.1f}" for n in at) for o in R.OPS))


def table(folder, name):
    return list(csv.DictReader(open(Path(folder) / name, encoding="utf-8")))


def main() -> int:
    tmp, names, bad_same = Path(sys.argv[2]), sys.argv[3:] or [*CHANGE, "settle", "unpressed", "map_cycles"], 0
    print("견주는 것: " + USED)
    where = lambda x: tuple(x[k] for k in ("app", "soc", "noise", "t1", "t2"))
    base, slow0, seen = table(OURS, "c3c_cells.csv"), table(OURS, "c3c_slow.csv"), {}
    for name in names:
        if name in ("settle", "unpressed", "map_cycles"):
            globals()[name]()
            continue
        big = tmp / name
        big.mkdir(parents=True, exist_ok=True)
        sys.argv = ["c3c_run.py", str(big), str(big)]
        text, how = CHANGE[name]
        with changed(**how), contextlib.redirect_stdout(io.StringIO()):
            rc = C.main()
        subprocess.run([sys.executable, "-B", str(HERE / "c3c_judge_run.py"), str(big / "c3c_rows.jsonl"), str(big)], check=True, stdout=subprocess.DEVNULL)
        cells, slow = table(big, "c3c_cells.csv"), table(big, "c3c_slow.csv")
        assert [where(x) for x in base] == [where(x) for x in cells] and [x["id"] for x in slow0] == [x["id"] for x in slow]
        diff = [(where(x), k, x[k], y[k]) for x, y in zip(base, cells) for k in VERDICT if x[k] != y[k]]
        main_ = [d for d in diff if d[0][3:] == ("10", "10")]
        read = [f"{y['app']} {y['soc']} {y['noise']} ({float(y['r_P']):g})" for y in cells if where(y)[3:] == ("10", "10") and y["readable"] == "True"]
        hours = {x["app"]: float(x["time_s"]) / 3600 for x in table(big, "c3c_truths.csv") if x["group"] == "N0" and x["soc"] == "0.5" and x["t1"] == "10"}
        print(f"## {name} — {text}\n풀이 rc {rc} · 주 판독의 읽히는 칸 {len(read)}: {' · '.join(read)}\n다른 판정: 주 판독 {len(main_)} · 보조 {len(diff) - len(main_)} · 절차 시간 (SOC 0.5 · 아무것도 안 돌아옴) " + " · ".join(f"{a} {h:.1f} h" for a, h in hours.items()))
        for (app, soc, nz, *_), k, a, b in main_:
            print(f"  {app} {soc} {nz}: {k} {a} → {b}")
        for app, soc, nz, rw in (("chg", "0.5", "보통", 30.0), ("chg", "0.8", "보통", 100.0), ("dis", "0.2", "보통", 30.0)):
            a, b = (next(x for x in t if (x["app"], x["soc"], x["noise"], x["t1"], x["t2"], x["group"]) == (app, soc, nz, "10", "10", "N2") and x["rw"] and float(x["rw"]) == rw) for t in (slow0, slow))
            print(f"  {app} {soc} {nz} · r_w {rw:g}: D {float(a['D']):+.3f} → {float(b['D']):+.3f} mV · 거짓 주장 {float(a['p_false']):.3f} → {float(b['p_false']):.3f}")
        bad_same += len(diff) if name == "same" else 0
        seen[name] = [[y[k] for k in VERDICT] for y in cells]
        if how.get("top") and how.get("n") and name.removesuffix("_top") in seen:
            print(f"  출발 상태만 다른 {name.removesuffix('_top')} 과 판정이 다른 칸 (72 가운데): {sum(a != b for a, b in zip(seen[name.removesuffix('_top')], seen[name]))}")
    return 1 if bad_same else 0


if __name__ == "__main__":
    sys.exit(main())
