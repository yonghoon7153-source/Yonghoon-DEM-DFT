#!/usr/bin/env python3
"""judges.py - feed made-up records to our own judging tools and print what they answer. No real energy is read.

Run from the top of the repository:  python3 -B kb/reviews/claude_HD_repro_2026_12_30/judges.py
Part 1 = tools/zn/zn_chain.py (chain length), part 2 = tools/zn/zn_rank.py (order of two binders). The tools answer in Korean; the start of each answer is
translated here. "changed today" marks the cases in which the version before 30 December 11:50 gave another answer (given in brackets)."""
import copy
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools/zn"))
import zn_chain as C  # noqa: E402
import zn_rank as R  # noqa: E402

nan = float("nan")
SAY = {"사슬 3 으로 굳힌다": "three units are enough", "사슬 4 를 더한다": "add four units", "아직 — 훑기 폭을 못 잰": "not yet: a search width could not be measured", "아직 — 시작을 두 배로": "not yet: double the starts of a species",
       "아직 — 안 끝난": "not yet: a species is missing", "앞이 낫다 — 다섯": "PAA is better (sixth check still to do)", "앞이 낫다": "PAA is better", "뒤가 낫다": "PVDF is better", "갈리지 않는다": "not separated", "셈하지 않는다": "not computed: a fragment fell off", "아직": "not yet"}
word = lambda s: next(v for k, v in SAY.items() if s.startswith(k))


def line(name, f, was=None):
    try:
        out = f()
    except (C.Refuse, R.P.Refuse) as x:
        out = "refused" + (": a value is not a number" if "수가 아니다" in str(x) else ": no structure left, look by hand" if "손으로" in str(x) else "")
    print(f"  {name:82s} {out}" + (f"   [changed today, was: {was}]" if was else ""))


# -- part 1: chain length ------------------------------------------------------------------------------------------------------------------------------
W = {"h2o": (-76.0, -76.0), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}
KNOWN = {"a" * 64: ("zn_step2A", {n: 120 for n in C.NEED if "2r" not in n}), "b" * 64: ("zn_step2B", {n: 120 for n in C.NEED if "2r" in n})}
CALM = {(1, "h"): .10, (2, "h"): .06, (3, "h"): .05, (1, "m"): -.50, (2, "m"): -.44, (3, "m"): -.43}


def rec(n, e, g, wid=0.01):
    return {"종": n, "고른_것": {} if n == "i3" else {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": wid}}, "버린_것": {}, "답": {"이름표": "A1", "E": e, "G": g}, "남은_잡": []}


def world(ex, **kw):
    L = [rec("i3", -893.0, None)]
    for (n, s), x in ex.items():
        c, e = f"{C.CHAIN[n]}_{s}", -300.0 * n - (0.5 if s == "h" else 0.0); g = e + 0.1 * n
        L += [rec(c, e, g), rec("zn_" + c, e + W["w6"][0] - W["h2o"][0] + (x - 0.2) / C.EV, g + W["w6"][1] - W["h2o"][1] + (x - C.W_STD) / C.EV), rec("i3_" + c, e - 893.0 - 0.10 / C.EV, e - 893.0)]
    L = [dict(r, **kw.get(r["종"], {})) for r in L]
    return [{"schema": "zn_funnel_read/v1", "seal_sha256": k * 64, "species": [r for r in L if ("2r" in r["종"]) == (k == "b")]} for k in "ab"]


chain = lambda docs: lambda: word(C.read(docs, KNOWN, W)["말"])
wid = lambda x: {"고른_것": {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": x}}}
base = next(r for d in world(CALM) for r in d["species"] if r["종"] == "zn_paa3rr_m")["답"]
NOW = "three units are enough"
print("chain length (zn_chain.py)")
line("all five changes within 0.05 eV", chain(world(CALM)))
line("all values identical, the chain changes nothing", chain(world(dict.fromkeys(CALM, -.3))))
line("one group of one species has no structure left, so no search width", chain(world(CALM, zn_paa3rr_m=wid(None))), NOW)
line("no species has a search width", chain(world(CALM, **{n: wid(None) for n in C.NEED if n != "i3"})), NOW)
line("a free energy is not a number", chain(world(CALM, zn_paa3rr_m={"답": {**base, "G": nan}})), NOW)
line("a width of 0.07 eV, starts not doubled", chain(world(CALM, zn_paa3rr_m=wid(0.07))))
line("one species missing", chain([dict(d, species=[r for r in d["species"] if r["종"] != "i3_paa3rr_h"]) for d in world(CALM)]))
line("an I3- species lost all structures to imaginary modes", chain(world(CALM, i3_paa3rr_h={"답": None, "버린_것": {"fq A1": "허수 모드"}})))

# -- part 2: order of PAA -COOH and PVDF, or of -COO- and PVDF -----------------------------------------------------------------------------------------
K, P, B = R.K, R.P, R.B


def V(coo=-0.80, acid=0.05, pvdf=0.35, cell=0.12, bias=0.0, other=0.04):
    v = {n: dict.fromkeys(K, 0.0) | {"폭": 0.0} for n in ("w6", "h2o", "w5_out1", "so4_w6x")}
    v["so4_w5_out1"] = {**dict.fromkeys(K, (B.EXP - bias) / P.EV), "폭": 0.01}
    for (_, ns), e in zip(R.BINDERS, (coo, acid, pvdf, cell)):
        for i, n in enumerate(ns):
            v[n] = {**dict.fromkeys(K, 0.0), "폭": 0.01}
            v[R.cplx(n)] = {k: (e + i * other - (P.STD_W if k == "G" else 0)) / P.EV for k in K} | {"폭": 0.02}
    return v


def but(v, n, **k):
    v = copy.deepcopy(v); v[n].update(k); return v


def five(g, w):
    return {**V(), "paa3rr_h_w4_out1": dict.fromkeys(K, 0.0) | {"G": g / P.EV, "폭": w}, "pvdf_w4_out1": dict.fromkeys(K, 0.0) | {"폭": w}}


ACID, ION = ("PAA –COOH", "PVDF"), ("PAA –COO⁻", "PVDF"); GONE = dict.fromkeys((*K, "폭"))
order = lambda v, pair: lambda: word(next(x for x in R.judge(v)["순서"] if (x["앞"], x["뒤"]) == pair)["말"])
YES = "PAA is better (sixth check still to do)"
print("order of two binders (zn_rank.py)")
line("-COOH 0.05, PVDF 0.35 eV, everything measured", order(V(), ACID))
line("-COOH and PVDF identical", order(V(acid=.35), ACID))
line("PVDF fell off in every relaxed shape", order(but(V(), "pvdf_w5", **GONE), ACID))
line("the search width of PVDF is missing", order(but(V(), "pvdf_w5", 폭=None), ACID))
line("the hybrid energy of PVDF is not a number", order(but(V(), "pvdf_w5", 혼성E=nan), ACID), YES)
print("cases where the answer follows our written rule, but the rule itself may be wrong (not changed, Q9)")
line("-COO- against PVDF: sulfate check off by 0.60 eV, its search width 0.01 eV", order(V(bias=.60, coo=-.30), ION))
line("-COO- against PVDF: the same offset, search width 0.70 eV (then it counts as 0)", order(but(V(bias=.60, coo=-.30), "so4_w5_out1", 폭=0.70), ION))
line("the other PAA arrangement lies 0.01 eV higher and has a width of 0.40 eV", order(but(V(acid=.05, other=.01), "zn_paa3mm_h", 폭=0.40), ACID))
line("sixth check: difference -0.10 eV, search width 0.90 eV", order(five(-0.10, 0.90), ACID))
line("sixth check: difference -0.10 eV, search width missing", order(five(-0.10, None), ACID))
