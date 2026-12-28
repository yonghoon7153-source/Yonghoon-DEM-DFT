"""C3 절차 — 느린 입자 지도 (C3b) 와 다시 붙이기 판독 (C3c) 의 단계 · 사례 목록 · 읽기. 설계서 DESIGN_C3_v1.md §3-1 · §3-2 · §4-1 · §4-2 · §4-4 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
단계의 꼴: ("I", 전류 [C], 끝 전압) · ("V", 전압, 끊는 전류 [C] 또는 None, 시간 [h] 또는 None) · ("R", 시간 [h]) · ("Q", 전류 [C], 전하 [W])."""
from __future__ import annotations

from dataclasses import replace

import numpy as np

import c3_ledger as L
import c3_pop as P

H, RAMP_S = 3600.0, 60.0
V_TOP, V_LOW, V_CUT = 4.3, 3.0, 3.57
SOCS, APPS = ("0.8", "0.5", "0.2"), ("chg", "dis")
Z = {s: (L.X0 - x) / L.W for s, x in L.XC.items()}               # 시험 상태의 충전 깊이 (이름표 0.8 이 아니라 0.803)


class Unreached(P.Failed):
    """정해 준 전하를 다 넣기 전에 전압 한계에 닿음 — '시험 SOC 에 못 감'"""


# ------------------------------------------------------------------------------------------------ 다시 붙이기 판독의 단계 (§4-1)
CHARGE = [("I", 0.1, V_TOP), ("V", V_TOP, 0.01, None)]
DISCHARGE = [("I", -0.05, V_CUT), ("I", -0.05, V_LOW)]


def steps_a() -> list:
    return 3 * (CHARGE + DISCHARGE)


def steps_b(app: str) -> list:
    return [("V", V_LOW, None, 10)] if app == "chg" else CHARGE + [("V", V_TOP, None, 10)]


def steps_c(app: str, soc: str, Qb: float) -> list:
    return [("Q", 0.1, Z[soc] * Qb)] if app == "chg" else [("Q", -0.1, (1 - Z[soc]) * Qb)]


def steps_d(t1: float) -> list:
    return [("R", t1)]


def steps_f() -> list:
    """붙이기 (60 s) 뒤 — t₂ 는 붙이기를 시작한 때부터 잰다: 2 h · 10 h 에서 읽는다"""
    return [("R", 2 - RAMP_S / H), ("R", 8)]


def steps_g(app: str) -> list:
    return [("I", 0.05, V_TOP), ("V", V_TOP, 0.01, None)] if app == "chg" else DISCHARGE


def steps_h(app: str) -> list:
    return DISCHARGE if app == "chg" else CHARGE + DISCHARGE


def play(groups, steps, **num):
    """단계를 차례로 푼다 → (끝의 무리, 단계마다의 기록)"""
    rec = []
    for st in steps:
        if st[0] == "I":
            s = P.run(groups, I=st[1], **{"V_hi" if st[1] > 0 else "V_lo": st[2]}, **num)
        elif st[0] == "V":
            s = P.run(groups, V=st[1], cut=st[2], T=None if st[3] is None else st[3] * H, **num)
        elif st[0] == "R":
            s = P.run(groups, T=st[1] * H, **num)
        else:
            s = P.run(groups, I=st[1], T=st[2] / abs(st[1]) * H, V_hi=V_TOP, V_lo=V_LOW, **num)
            if s["stop"] != "T":
                raise Unreached(f"{st}: {s['stop']} 에 먼저 닿음 (전하 {s['q']:.4f})")
        rec.append(dict(step=st, q=s["q"], T=s["T"], stop=s["stop"], cur=float(s["cur"][-1]), phi=float(s["phi"][-1]), li=s["li"], t=s["t"], v=s["phi"]))
        groups = s["groups"]
    return groups, rec


# ------------------------------------------------------------------------------------------------ 용량 읽기
def q_charge(rec) -> float:
    return sum(r["q"] for r in rec if r["q"] > 0 and r["step"][0] != "R")


def q_discharge(rec) -> float:
    return -sum(r["q"] for r in rec if r["q"] < 0 and r["step"][0] != "R")


def q_cut(rec) -> float:
    """3.57 V 에서 자른 방전 용량"""
    return -sum(r["q"] for r in rec if r["step"][0] == "I" and r["step"][1] < 0 and r["step"][2] == V_CUT)


def observe(p: dict, u: dict) -> dict:
    """누른 가지 p 와 안 누른 가지 u → D [mV] · 남은 용량의 증가 · 한 바퀴 증가 (§4-2)"""
    d = lambda k: 1e3 * ((p[k] - p["V1"]) - (u[k] - u["V1"]))
    return {"D2": d("V2"), "D10": d("V10"), "Grem": p["g"] - u["g"], "Grem357": p["g357"] - u["g357"], "G": p["Qa"] - p["Qb"], "G357": p["Qa357"] - p["Qb357"]}


# ------------------------------------------------------------------------------------------------ 다시 붙이기 판독의 truth 목록 (§4-4)
def _t(group, app, soc, tag, t1=10, **k) -> dict:
    d = dict(group=group, app=app, soc=soc, t1=t1, qb=0.9, D=1.0, body="one", slow=None, fbody=1.0, ret=[], cancel=False)
    d.update(k)
    kind, val = d["slow"] or (None, None)
    return dict(d, id="|".join([group, app, soc, f"t{t1}"] + tag), fr=d["ret"][0][2] if d["ret"] else None, rw=val if kind == "rw" else None, fw=val if kind == "fw" else None)


def truths() -> list[dict]:
    """444 개. ret = 돌아오는 무리마다 (몫, 조성, 접촉 배율 f_r, 반지름 배수)"""
    out, ends = [], (("top", L.XT), ("x0", L.X0))
    for app in APPS:
        for soc in SOCS:
            t = lambda *a, **k: out.append(_t(a[0], app, soc, list(a[1:]), **k))
            for t1 in (2, 10):
                for r in (0.002, 0.01, 0.05, 0.10):
                    for nm, x in ends:
                        for fr in (1.0, 0.1):
                            t("G1", f"r{r}", nm, f"fr{fr}", t1=t1, ret=[(r, x, fr, 1.0)])
                t("N0", t1=t1)
                t("N1", t1=t1, fbody=10.0)
                for kind, vals in (("rw", (1.0, 3.0, 10.0, 30.0, 100.0)), ("fw", (1e-2, 1e-3, 1e-4, 1e-6))):
                    for v in vals:
                        t("N2", f"{kind}{v:g}", t1=t1, slow=(kind, v))
            for s in SOCS:
                t("G2", f"iso{s}", ret=[(0.05, L.XC[s], 1.0, 1.0)])
            for ra, rc in ((0.05, 0.05), (0.02, 0.08), (0.08, 0.02)):
                t("G3", f"ra{ra}", f"rc{rc}", ret=[(ra, L.X0, 1.0, 1.0), (rc, L.XT, 1.0, 1.0)])
            t("G3", "cancel", cancel=True, ret=[(0.10, None, 1.0, 1.0)])
            for nm, x in ends:
                if app == "chg":
                    for qb in (0.70, 0.95):
                        t("G4", f"qb{qb}", nm, qb=qb, ret=[(0.05, x, 1.0, 1.0)])
                for R in (0.5, 2.0):
                    t("G5", f"R{R}", nm, D=0.1, ret=[(0.05, x, 1.0, R)])
                t("G6", nm, fbody=2.0, ret=[(0.05, x, 1.0, 1.0)])
            for s in (("rw", 10.0), ("fw", 1e-4)):
                t("N3", f"{s[0]}{s[1]:g}", slow=s, fbody=10.0)
            t("N4", "one", "D0.1", D=0.1)
            for D in (1.0, 0.1):
                t("N4", "two", f"D{D}", D=D, body="two", fbody=10.0)
    return out


def base_id(t: dict) -> str:
    """안 누른 가지의 이름 — 앞부분 (본체 · 느린 무리 · 확산 · 접근 · SOC · t₁) 이 같으면 함께 쓴다"""
    k = [t["app"], t["soc"], f"t{t['t1']}"]
    if t["slow"]:
        return "|".join(["N2"] + k + [f"{t['slow'][0]}{t['slow'][1]:g}", "안 누름"])
    if t["body"] == "two":
        return "|".join(["N4"] + k + ["two", f"D{t['D']}", "안 누름"])
    if t["qb"] != 0.9:
        return "|".join(["G4"] + k + [f"qb{t['qb']}", "안 누름"])
    return "|".join(["N4"] + k + ["one", f"D{t['D']}"]) if t["D"] != 1.0 else "|".join(["N0"] + k)


def front(t: dict) -> list:
    """누르기 전에 이어져 있는 무리 (본체 먼저). 느린 무리의 처음 조성은 불리한 쪽 — 충전 접근 x_top · 방전 접근 x0"""
    if t["body"] == "two":
        return [P.Group(t["qb"] / 2, L.X0, R=R, D=t["D"]) for R in (0.5, 2.0)]
    if not t["slow"]:
        return [P.Group(t["qb"], L.X0, D=t["D"])]
    kind, v = t["slow"]
    return [P.Group(t["qb"] - 0.05, L.X0, D=t["D"]), P.Group(0.05, L.XT if t["app"] == "chg" else L.X0, D=t["D"], **({"r": v} if kind == "rw" else {"f": v}))]


def returned(t: dict, xc: float) -> list:
    """돌아오는 (몫, 조성). 정확 상쇄는 누르기 직전 본체의 실제 조성으로 비율을 정한다"""
    if t["cancel"]:
        r = t["ret"][0][0]
        ra = r * (xc - L.XT) / L.W
        return [(ra, L.X0), (r - ra, L.XT)]
    return [(r, s) for r, s, *_ in t["ret"]]


def press(t: dict, groups, xc: float):
    """누르기: (돌아올 무리를 끊긴 채 더한 무리 목록, 무리마다 끝의 (배율, 저항)). 이어져 있던 무리는 느린 것까지 본체와 같아진다."""
    add = [P.Group(r, s, R=t["ret"][min(i, len(t["ret"]) - 1)][3], D=t["D"], f=0.0) for i, (r, s) in enumerate(returned(t, xc))]
    return list(groups) + add, [(t["fbody"], 0.0)] * len(groups) + [(t["ret"][min(i, len(t["ret"]) - 1)][2], 0.0) for i in range(len(add))]


# ------------------------------------------------------------------------------------------------ 한 식구 (앞부분이 같은 truth) 를 푼다
def front_key(t: dict) -> tuple:
    return (t["app"], t["qb"], t["D"], t["body"], t["slow"])


def _branch(t, groups, to, app, num):
    """붙이기 60 s → 휴지 2 h · 10 h → 같은 방향으로 끝까지"""
    s = P.run(groups, T=RAMP_S, to=to, dt_out=num.pop("dt_ramp", 5.0), **num)
    g, rf = play(s["groups"], steps_f(), dt_out=600.0, **num)
    g, rg = play(g, steps_g(app), **num)
    tr_t = np.r_[s["t"], RAMP_S + rf[0]["t"][1:], 2 * H + rf[1]["t"][1:]]
    tr_v = np.r_[s["phi"], rf[0]["v"][1:], rf[1]["v"][1:]]
    return g, {"V2": rf[0]["phi"], "V10": rf[1]["phi"], "g": q_charge(rg) if app == "chg" else q_discharge(rg), "g357": q_cut(rg)}, max([s["li"]] + [r["li"] for r in rf + rg]), sum(r["T"] for r in rf + rg) + RAMP_S, (tr_t, tr_v)


def solve_family(family: list[dict], **num) -> dict:
    """앞부분 (a · b) 이 같은 truth 들 → {id: 결과}. 안 누른 가지는 base_id 이름으로 함께 돌려준다 (N0 · N4 의 '아무것도 안 돌아옴' 은 제 이름 + '|안 누름')."""
    assert len({front_key(t) for t in family}) == 1
    app, t0, out = family[0]["app"], family[0], {}
    fail = lambda ts, e: out.update({t["id"]: {"id": t["id"], "error": f"{type(e).__name__}: {e}"} for t in ts})
    try:
        g0, ra = play(front(t0), steps_a(), **num)
        g0, rb = play(g0, steps_b(app), **num)
    except P.Failed as e:
        fail(family, e)
        return out
    last = ra[-4:]
    Qb, Qb357, li0 = q_discharge(last), q_cut(last), max(r["li"] for r in ra + rb)
    time0 = sum(r["T"] for r in ra + rb)
    nb = len(g0) - (1 if t0["slow"] else 0)                         # 본체 무리의 수
    body = lambda g: sum(x.w * P.mean(x.x) for x in g[:nb]) / sum(x.w for x in g[:nb])
    xhold = P.mean(g0[-1].x) if t0["slow"] else None
    for soc in SOCS:
        fs = [t for t in family if t["soc"] == soc]
        if not fs:
            continue
        try:
            gc, rc = play(g0, steps_c(app, soc, Qb), **num)
        except P.Failed as e:
            fail(fs, e)
            continue
        for t1 in (2, 10):
            ft = [t for t in fs if t["t1"] == t1]
            if not ft:
                continue
            try:
                gd, rd = play(gc, steps_d(t1), **num)
                xc, V1 = body(gd), rd[-1]["phi"]
                _, u, liu, _, tru = _branch(t0, gd, None, app, dict(num))
            except P.Failed as e:
                fail(ft, e)
                continue
            u["V1"] = V1
            li1, time1 = max([li0] + [r["li"] for r in rc + rd]), time0 + sum(r["T"] for r in rc + rd)
            b = base_id(ft[0])
            out[b if b.endswith("안 누름") else b + "|안 누름"] = dict(u, id=b, error=None, xc=xc, Qb=Qb, li=max(li1, liu), trace=tru)
            for t in ft:
                try:
                    g, to = press(t, gd, xc)
                    g, p, lip, tp, trp = _branch(t, g, to, app, dict(num))
                    g, rh = play(g, steps_h(app), **num)
                except P.Failed as e:
                    fail([t], e)
                    continue
                p |= dict(V1=V1, Qa=q_discharge(rh), Qa357=q_cut(rh), Qb=Qb, Qb357=Qb357)
                out[t["id"]] = dict(p, id=t["id"], error=None, xc=xc, xhold=xhold, li=max([li1, lip] + [r["li"] for r in rh]), time_s=time1 + tp + sum(r["T"] for r in rh),
                                    ret=returned(t, xc), trace=trp, u357=u["g357"], **observe(p, u))
    return out


# ------------------------------------------------------------------------------------------------ 느린 입자 지도 (§3-1)
_STD = [("I", 0.1, V_TOP), ("V", V_TOP, 0.01, 10)]
_D = lambda c, v=V_LOW: ("I", -c, v)
OPS = {
    "O1": (_STD, [_D(0.2)]), "O2": (_STD, [_D(0.1)]), "O3": (_STD, [_D(0.05)]), "O4": (_STD, [_D(0.025)]),
    "O5": (_STD, [_D(0.1), ("R", 1), _D(0.05)]), "O6": (_STD, [_D(0.1), ("R", 10), _D(0.05)]),
    "O7": (_STD, [_D(0.1), ("V", V_LOW, 0.01, 24)]), "O8": (_STD, [_D(0.1, 2.6), ("V", 2.6, None, 24)]),
    "O9": (_STD[:1], [_D(0.1)]), "O10": (_STD, [_D(0.1), ("V", V_LOW, None, 24)]),
    "O11": ([("I", 0.025, V_TOP), ("V", V_TOP, 0.01, 10)], [_D(0.025)]), "O12": ([("I", 0.1, V_TOP), ("V", V_TOP, None, 24)], [_D(0.1, 2.6), ("V", 2.6, None, 24)]),
}
FW, RW, CHECK_OPS = (1.0, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 0.0), (0.3, 1.0, 3.0, 10.0, 30.0, 100.0), ("O2", "O8", "O12")


def b_runs() -> list[dict]:
    """168 + 확인 12 + 기준 6"""
    r = lambda op, w, kind, v, scale=1.0: dict(id=f"{op}|w{w}|{kind}{'' if v is None else format(v, 'g')}|x{scale:.4g}", op=op, w=w, kind=kind, value=v, scale=scale)
    out = [r(op, 0.1, k, v) for op in OPS for k, vs in (("fw", FW), ("rw", RW)) for v in vs]
    out += [r(op, 0.2, k, v) for op in CHECK_OPS for k, v in (("fw", 1e-2), ("fw", 1e-4), ("rw", 3.0), ("rw", 30.0))]
    return out + [r(op, 0.0, "none", None, s) for op in CHECK_OPS for s in (1.0, 1 / 0.9)]


def b_groups(run: dict) -> list:
    if run["w"] == 0.0:
        return [P.Group(1.0, L.X0)]
    return [P.Group(1 - run["w"], L.X0), P.Group(run["w"], L.X0, **({"r": run["value"]} if run["kind"] == "rw" else {"f": run["value"]}))]


def scaled(op, k: float):
    """전류와 끊는 전류를 k 배 한 조작"""
    one = lambda s: ("I", s[1] * k, s[2]) if s[0] == "I" else ("V", s[1], None if s[2] is None else s[2] * k, s[3]) if s[0] == "V" else s
    return tuple([one(s) for s in part] for part in op)


def b_read(chg, dis) -> dict:
    qc, qd = q_charge(chg), q_discharge(dis)
    return {"Qc": qc, "Qd": qd, "CE": qd / qc, "cv_share": sum(r["q"] for r in chg if r["step"][0] == "V") / qc, "end_cur": dis[-1]["cur"], "end_cur_chg": chg[-1]["cur"]}


def b_solve(run: dict, dt_out=600.0, **num) -> dict:
    g, (c, d), cyc, tr, li = b_groups(run), scaled(OPS[run["op"]], run["scale"]), [], [], 0.0
    try:
        for _ in range(3):
            g, rc = play(g, c, dt_out=dt_out, **num)
            g, rd = play(g, d, dt_out=dt_out, **num)
            cyc.append(dict(b_read(rc, rd), x_slow=P.mean(g[-1].x), x_body=P.mean(g[0].x)))
            tr += [(r["t"], r["v"]) for r in rc + rd]
            li = max([li] + [r["li"] for r in rc + rd])
    except P.Failed as e:
        return dict(run, error=f"{type(e).__name__}: {e}")
    return dict(run, error=None, cycles=cyc, trace=tr, li=li)


def crossing(values, m, level: float):
    """덜 느린 것부터 놓은 시험값과 M/w 에서 문턱을 넘는 자리 (두 시험값 사이). 0.95 는 그보다 느린 시험값이 모두 0.95 이상이 되는 자리 (§12-2 의 12). 없는 쪽은 None."""
    n = len(values)
    if level >= 0.95:
        i = next((k for k in range(n) if all(v >= level for v in m[k:])), n)
    else:
        i = next((k for k in range(n) if m[k] >= level), n)
    return (values[i - 1] if i else None, values[i] if i < n else None)
