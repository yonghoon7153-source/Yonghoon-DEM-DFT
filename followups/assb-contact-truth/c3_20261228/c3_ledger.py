"""C3 장부 — 몫의 셈 · 계단 식 · L1–L4 · 유한 Li. 설계서 DESIGN_C3_v1.md §1-1 · §2 · §4-2 · 읽기 고정 §12-2. 진단 전용 · 인용 금지.
모든 몫은 '활물질이 이상적으로 다 쓰일 때' 를 1 로 놓은 비다. 되돌아온 무리는 (몫, 조성) 의 목록으로 적는다."""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

REG = json.loads((Path(__file__).resolve().parent.parent / "c1_20261124" / "spikes6" / "s6_registered.json").read_text())
XT, X0 = float(REG["x_top"]), float(REG["x0_assembled"])        # 4.3 V · 3.0 V 의 조성
W = X0 - XT
XC = {k: float(v) for k, v in REG["soc_x"].items()}             # 시험 SOC 이름표 → 등록 조성
TINY = 1e-9


# ------------------------------------------------------------------------------------ 개회로 전압
def U(x):
    x = np.asarray(x, float)
    return (-0.8090 * x + 4.4875 - 0.0428 * np.tanh(18.5138 * (x - 0.5542)) - 17.7326 * np.tanh(15.7890 * (x - 0.3117))
            + 17.5842 * np.tanh(15.9308 * (x - 0.3120)) + 1e-4 * (1 / x + 1 / (x - 1)))


def dU(x):
    x = np.asarray(x, float)
    s = lambda k, c: k / np.cosh(k * (x - c)) ** 2
    return -0.8090 - 0.0428 * s(18.5138, 0.5542) - 17.7326 * s(15.7890, 0.3117) + 17.5842 * s(15.9308, 0.3120) - 1e-4 * (1 / x ** 2 + 1 / (x - 1) ** 2)


def x_of_U(v):
    """U(x) = v 의 근 (U 는 단조 감소) — 이분법"""
    v = np.asarray(v, float)
    lo, hi = np.full(v.shape, 1e-6), np.full(v.shape, 1 - 1e-9)
    for _ in range(54):
        m = 0.5 * (lo + hi)
        up = U(m) > v
        lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    return 0.5 * (lo + hi)


# ------------------------------------------------------------------------------------ 몫의 장부
def total(s: dict) -> float:
    return s["q"] + s["ua"] + s["uc"] + s["l"]


def lithium(s: dict) -> float:
    return s["q"] * s["x"] + s["ua"] * s["sa"] + s["uc"] * s["sc"] + s["l"] * s["sl"]


def x_mix(qb: float, xc: float, ret) -> float:
    """다 쉰 뒤의 새 평균 조성"""
    return (qb * xc + sum(r * s for r, s in ret)) / (qb + sum(r for r, _ in ret))


def reattach(s: dict, ra: float, rc: float) -> dict:
    """신품 몫에서 ra · 사이클 몫에서 rc 가 돌아와 다 쉰 상태. 남은 끊긴 무리와 죽은 무리의 조성은 그대로다."""
    if not (0 <= ra <= s["ua"] and 0 <= rc <= s["uc"]):
        raise ValueError((ra, rc))
    out = dict(s, q=s["q"] + ra + rc, ua=s["ua"] - ra, uc=s["uc"] - rc)
    if ra or rc:
        out["x"] = x_mix(s["q"], s["x"], [(ra, s["sa"]), (rc, s["sc"])])
    return out


# ------------------------------------------------------------------------------------ 판독 식 (§4-2)
def step_mV(qb: float, xc: float, ret) -> float:
    return 1e3 * float(U(x_mix(qb, xc, ret)) - U(xc)) if ret else 0.0


def read_back(D_mV: float, r: float, qb: float, xc: float):
    """전압 차와 한 바퀴 증가 → 돌아온 몫의 구성. r 이 0 이하면 못 읽는다 (None)."""
    if not r > 0:
        return None
    xm = float(x_of_U(U(xc) + D_mV * 1e-3))
    ra = (qb * (xm - xc) + r * (xm - XT)) / W
    return {"ra": ra, "rc": r - ra, "sbar": xm + (xm - xc) * qb / r, "xm": xm}


def g_rem(app: str, ret) -> float:
    """시험 상태에서 같은 방향으로 끝까지 갈 때 늘어난 용량"""
    if app == "chg":
        return sum(r * (s - XT) for r, s in ret) / W
    if app == "dis":
        return sum(r * (X0 - s) for r, s in ret) / W
    raise ValueError(app)


def g_full(ret) -> float:
    return float(sum(r for r, _ in ret))


# ------------------------------------------------------------------------------------ 규칙 L1–L4 (§2-2)
def rule_l1(m):
    return m[..., -1]


def rule_l2(m):
    """(접촉 몫, 죽은 몫)"""
    return m[..., 0], m[..., -1] - m[..., 0]


def rule_l3(m, r, s: float = 0.0):
    """죽은 몫의 위쪽 한계 (2s 를 밀어 올림). r 에 신품 셀의 증가분을 뺀 r′ 를 넣으면 L3′ 이다."""
    return m[..., -1] - r[..., -1] + 2 * s


def margins(s_Q: float, s_cell: float, sub: bool) -> dict:
    """여유판의 s — m · r′ · 두 셀의 차 (sub = 신품 셀의 증가분을 뺐는가)"""
    return {"m": np.sqrt(2) * s_Q, "r": np.sqrt(4 * s_Q ** 2 + 2 * s_cell ** 2) if sub else np.sqrt(2) * s_Q, "d": 2 * np.sqrt(s_Q ** 2 + s_cell ** 2)}


def rule_l4(m, r, s: dict | None = None):
    """자매 셀 묶음 → (아래끝, 위끝, 모순). m · r 의 마지막 축이 셀 (사이클 순서)."""
    m, r = np.asarray(m, float), np.asarray(r, float)
    sm, sr, sd = (2 * s["m"], 2 * s["r"], 2 * s["d"]) if s else (0.0, 0.0, 0.0)
    rho = np.full(m.shape[:-1], -np.inf)
    for k in range(m.shape[-1]):
        ok = m[..., k] > TINY
        rho = np.where(ok, np.maximum(rho, (r[..., k] - sr) / np.where(ok, m[..., k] + sm, 1.0)), rho)
        for i in range(k):
            dm = m[..., k] - m[..., i]
            ok = dm > TINY
            rho = np.where(ok, np.maximum(rho, (r[..., k] - r[..., i] - sd) / np.where(ok, dm + sd, 1.0)), rho)
    pos = rho > 0
    lo = np.maximum(np.where(pos, (m[..., -1] - sm) - (r[..., -1] + sr) / np.where(pos, rho, 1.0), 0.0), 0.0)
    return lo, m[..., -1] - r[..., -1] + sr, rho > 1 + 1e-9


# ------------------------------------------------------------------------------------ 사례 (§2-1)
N = np.array([0.0, 0.25, 0.5, 0.75, 1.0])                        # 자매 셀 다섯의 N/N_end
CONTACT = {"첫 사이클 계단": np.ones(5), "점진": N, "늦은 계단": (N >= 0.5).astype(float)}
DEATH = {"없음": np.zeros(5), "계단": np.ones(5), "선형": N}
FALL_RHO, FALL_A = 0.7 - 0.4 * N, 0.5 - 0.1 * N
AXES = dict(contact=tuple(CONTACT), death=tuple(DEATH), du=(0.0, 0.05, 0.10), dl=(0.0, 0.05, 0.10), ua=(0.0, 0.05, 0.10, 0.30),
            rho=(0.3, 0.7, 1.0, "떨어짐"), rho_a=(0.0, "ρ 와 같음", "떨어짐"), s_cell=(0.0, 0.003, 0.01, 0.03))
S_Q = (0.0, 1e-4, 2e-3, 5e-3)


def case(contact, death, du, dl, ua, rho, rho_a, s_cell=0.0) -> dict:
    c = dict(contact=contact, death=death, du=du, dl=dl, ua=ua, rho=rho, rho_a=rho_a, s_cell=s_cell)
    return dict(c, id="|".join(str(v) for v in c.values()))


def cases() -> list[dict]:
    return [case(*v) for v in itertools.product(*AXES.values())]


def nominal(c: dict) -> dict:
    rho = FALL_RHO if c["rho"] == "떨어짐" else np.full(5, float(c["rho"]))
    rho_a = {"ρ 와 같음": rho, "떨어짐": FALL_A}.get(c["rho_a"]) if isinstance(c["rho_a"], str) else np.full(5, float(c["rho_a"]))
    return {"ua": np.full(5, float(c["ua"])), "uc": c["du"] * CONTACT[c["contact"]], "l": c["dl"] * DEATH[c["death"]], "rho": rho, "rho_a": rho_a,
            "ua0": float(c["ua"]), "rho_a0": float(rho_a[0])}


def observed(n: dict):
    """오차 0 의 (m, r, r₀)"""
    return n["uc"] + n["l"], n["rho"] * n["uc"] + n["rho_a"] * n["ua"], n["rho_a0"] * n["ua0"]


def l1_wrong(n: dict) -> bool:
    return bool(abs(rule_l1(observed(n)[0]) - n["l"][-1]) > 0.02)


def l2_wrong(n: dict) -> bool:
    return bool(abs(rule_l2(observed(n)[0])[1] - n["l"][-1]) > 0.02)


def bundle(c: dict) -> tuple[str, bool]:
    """(조건 묶음, 신품 셀의 증가분을 빼는가) — H3 은 H2 를 빼지 않고 다시 판정한 것이라 여기 없다"""
    if c["rho"] == "떨어짐":
        return "H4", c["ua"] > 0
    if c["ua"] == 0:
        return "H1", False
    return ("H5", True) if c["rho_a"] == "떨어짐" else ("H2", True)


def seed(key: str) -> int:
    return int(hashlib.sha1(key.encode()).hexdigest()[:16], 16)


def draw(c: dict, s_Q: float, n: int) -> dict:
    """자매 셀 다섯 + 신품 하나를 n 번 뽑는다. 흩어짐은 0 보다 큰 몫에만 · 음수는 0 · 용량 하나를 잴 때마다 오차 하나."""
    k, g = nominal(c), np.random.default_rng(seed(f"{c['id']}|{s_Q}"))
    z, z0 = g.standard_normal((3, n, 5)), g.standard_normal(n)
    e, e0 = s_Q * g.standard_normal((3, n, 5)), s_Q * g.standard_normal((2, n))
    ua, uc, l = (np.where(v > 0, np.maximum(v + c["s_cell"] * zz, 0.0), 0.0) for v, zz in zip((k["ua"], k["uc"], k["l"]), z))
    ua0 = np.maximum(k["ua0"] + c["s_cell"] * z0, 0.0) if k["ua0"] > 0 else np.zeros(n)
    new, pre, post = e
    return {"ua": ua, "uc": uc, "l": l, "m": uc + l + new - pre, "r": k["rho"] * uc + k["rho_a"] * ua + post - pre, "r0": k["rho_a0"] * ua0 + e0[1] - e0[0]}


def count(lo, hi, contra, truth) -> dict:
    ok = ~contra
    return {"false_death": float(np.mean(ok & (lo > truth + TINY))), "false_comfort": float(np.mean(ok & (hi < truth - TINY))), "contradiction": float(np.mean(contra)),
            "width": float(np.mean((hi - lo)[ok])) if ok.any() else None, "lower_pos": float(np.mean(ok & (lo > 0)))}


def judge_case(c: dict, s_Q: float, n: int) -> dict:
    h, sub = bundle(c)
    d = draw(c, s_Q, n)
    truth, none = d["l"][:, -1], np.zeros(n, bool)
    rp = d["r"] - d["r0"][:, None] if sub else d["r"]
    s, raw = margins(s_Q, c["s_cell"], sub), margins(s_Q, c["s_cell"], False)
    upper = lambda r, t: count(np.zeros(n), rule_l3(d["m"], r, t["r"]), none, truth)
    return {"bundle": h, "L3": upper(d["r"], raw), "L3p": upper(rp, s), "L4": count(*rule_l4(d["m"], rp, s), truth),
            "H3": count(*rule_l4(d["m"], d["r"], raw), truth) if h == "H2" else None}


# ------------------------------------------------------------------------------------ 판정 (§2-3)
LIMIT = 0.05


def bundle_verdict(rows: list[dict]) -> dict:
    v = {k: max(r[k] for r in rows) for k in ("false_death", "false_comfort", "contradiction")}
    return dict(v, n=len(rows), usable=v["false_death"] <= LIMIT and v["false_comfort"] <= LIMIT)


def sentences(v: dict) -> dict:
    if not (v["H1"]["usable"] and v["H2"]["usable"]):
        s = "오차가 있는 자료에서는 쓰지 않는다"
    elif v["H4"]["usable"] and v["H5"]["usable"]:
        s = "그 조건에서 쓸 수 있다"
    else:
        s = "ρ 와 신품 몫의 회복이 사이클 수와 무관하다는 것을 따로 보였을 때만"
    return {"L4": s, "모순": max(v["H1"]["contradiction"], v["H2"]["contradiction"]) <= LIMIT}


# ------------------------------------------------------------------------------------ 유한 Li (§2-4)
def capacity(q: float, uc: float = 0.0, lam: float = 0.0, finite: bool = True) -> float:
    """이어진 양극 몫 q · 충전된 채 끊긴 uc (그 Li 는 음극 쪽에 남음) · 사라진 Li lam"""
    return min(q, q + uc - lam) if finite else q


def regained(q: float, *, uc: float, lam: float, rc: float, ra: float, finite: bool) -> float:
    return capacity(q + ra + rc, uc - rc, lam, finite) - capacity(q, uc, lam, finite)
