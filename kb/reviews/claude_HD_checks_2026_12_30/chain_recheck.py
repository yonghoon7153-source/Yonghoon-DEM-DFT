"""사슬 판독 (12-31) 을 다른 길로 다시 셈한다 — 우리 판독 도구를 쓰지 않고, 올라온 ORCA 출력 글에서 직접 읽는다. 종마다 진동까지 끝난 구조 (fq · pf · 허수 없음 · 꼴이 남은 것) 가운데 가장 낮은 G.
돌리기 (저장소의 맨 위에서): python3 chain_recheck.py <푼 폴더들이 있는 곳>
교환 ΔG 의 절대값은 판독보다 모두 0.018 eV 높다 — ORCA 는 물의 대칭수를 2 로 셈하고, 카드는 모든 분자를 1 로 둔다 (kT ln 2). 변화에서는 지워진다."""
import glob, math, os, re, sys
EV = 27.211386245988; L = os.path.join(sys.argv[1], "")
W = {"a": ["zn_step2a_gabia", "zn_step2a_hit2", "zn_step2a_kgy"], "d": [f"zn_step2d_2026_12_28_{x}" for x in ("gabia", "hit2", "kgy")], "e": ["zn_step2e_2026_12_28_hit2"], "f": [f"zn_step2f_2026_12_29_ibb{x}" for x in "cdef"]}


def out(p):
    t = open(p, encoding="utf-8", errors="replace").read()
    if "ORCA TERMINATED NORMALLY" not in t: return None
    e = re.findall(r"^FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t, re.M); g = re.findall(r"^Final Gibbs free energy\s+\.+\s+(-?\d+\.\d+) Eh", t, re.M); k = t.rfind("VIBRATIONAL FREQUENCIES"); fr = [float(x) for x in re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", t[k:], re.M)] if k > 0 else []
    return float(e[-1]), float(g[-1]) if g else None, min(fr) if fr else None


def xyz(p):
    q = open(p, encoding="utf-8").read().split("\n"); return [(w[0], tuple(map(float, w[1:4]))) for w in (x.split() for x in q[2:2 + int(q[0])])]


def shape(n, at):
    d = lambda i, j: math.dist(at[i][1], at[j][1]); ix = lambda e: [i for i, (k, _) in enumerate(at) if k == e]
    if n.startswith("zn_"):
        z = ix("Zn")[0]; near = [o for o in ix("O") if d(z, o) < 2.6]; C = ix("C"); lig = [o for o in near if any(d(o, c) < 1.6 for c in C)]; return (len(near) - len(lig), len(lig)) == (5, 1)
    if n.startswith("i3_"):
        I = ix("I"); rest = [i for i in range(len(at)) if i not in I]; return min(d(i, j) for i in I for j in rest) < 5.0 and sorted(d(i, j) for a, i in enumerate(I) for j in I[a + 1:])[1] < 3.40
    return True


best = {}
for s, ds in W.items():
    for w in ds:
        for f in glob.glob(f"{L}{w}/*/*.out"):
            j = os.path.basename(f)[:-4]; n, rest = j.split("__"); tag, kind = rest.rsplit("_", 1)
            if kind not in ("fq", "pf") and not (n == "i3" and kind == "opt"): continue
            r = out(f)
            if r is None or n != "i3" and (r[1] is None or r[2] is None or r[2] < -20): continue      # 허수 모드가 남은 것은 뺀다 (거친 자)
            o = f"{L}{w}/{n}__{tag}_{'po' if kind == 'pf' else 'opt'}"; x = f"{o}/{os.path.basename(o)}_final.xyz"
            if n != "i3" and (not os.path.exists(x) or not shape(n, xyz(x))): continue
            best.setdefault(n, []).append((r[1] if r[1] is not None else 0.0, r[0], s, tag))
v = {n: min(q) for n, q in best.items()}
raw = "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542/"; ref = {k: out(raw + f"{j}/{j}.out") for k, j in (("h2o", "h2o_r2_smd"), ("w6", "zn_w6_r2_smd"))}
T = {}
for c in ("paa1", "paa2r", "paa3rr"):
    for s in "hm":
        l, z, i = v[f"{c}_{s}"], v[f"zn_{c}_{s}"], v[f"i3_{c}_{s}"]
        T[c, s] = ((z[0] + ref["h2o"][1] - ref["w6"][1] - l[0]) * EV + 0.1031, (i[1] - l[1] - v["i3"][1]) * EV)
        print(f"{c:7s} {s}  교환 ΔG {T[c, s][0]:+.3f}  I3 {T[c, s][1]:+.3f}   고른 것 {l[2]}:{l[3]} {z[2]}:{z[3]} {i[2]}:{i[3]}")
for s in "hm": print("2→3", s, f"교환 {T['paa3rr', s][0] - T['paa2r', s][0]:+.3f}  I3 {T['paa3rr', s][1] - T['paa2r', s][1]:+.3f}")
print("둘의 차", f"{(T['paa3rr','m'][0] - T['paa2r','m'][0]) - (T['paa3rr','h'][0] - T['paa2r','h'][0]):+.3f}", "| 진동까지 끝난 구조", sum(map(len, best.values())))
