"""봉인한 시작 구조와 결합 표에서 두 가지만 센다: 고비 (t) 의 시작이 없는 결합 · G0 의 맨 분자에서 결합 표에 빠진 C–F. python3 starts.py <세트>"""
import json, math, sys
R = sys.argv[1].rstrip("/") + "/"; d = json.load(open(R + "SET.json", encoding="utf-8")); sp = {s["name"]: s for s in d["species"]}


def xyz(i):
    L = open(R + f"starts/{i}.xyz").read().split("\n"); return [[float(v) for v in ln.split()[1:4]] for ln in L[2:2 + int(L[0])]]


def bonds(P, s): return {k: math.dist(P[i], P[j]) for k, (i, j, _) in s["bonds"].items()}


none = {s: [k for k in v["bonds"] if not any(y["species"] == s and y["kind"] == "t" and y["bond"] == k for y in d["starts"])] for s, v in sp.items() if v["metal"]}; print("고비의 시작이 하나도 없는 결합:", {k: v for k, v in none.items() if v})
at = lambda s: sp[s]["atoms"]; print("G0 의 C–F 결합 가운데 표에 없는 것:", {s: sum(1 for i in range(len(at(s))) for j in range(i) if {at(s)[i], at(s)[j]} == {"C", "F"} and math.dist(*(xyz(next(x["id"] for x in d["starts"] if x["species"] == s))[q] for q in (i, j))) < 1.6) - sum(k[0] == "f" for k in sp[s]["bonds"]) for s in sp if s.startswith("g0_")})
