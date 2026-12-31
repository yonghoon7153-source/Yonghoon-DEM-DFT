"""3 단계 앞부분의 판독 (12-31 20:20) 을 다른 길로 다시 셈한다 — 우리 판독 도구를 쓰지 않고, 올라온 ORCA 출력 글에서 바로 읽는다.
돌리기 (저장소의 맨 위에서): python3 kb/reviews/claude_HD_checks_2026_12_30/step3a_recheck.py <푼 폴더들이 있는 곳>
ORCA 는 물의 대칭수를 2 로, 황산 이온은 12 로 셈한다. 카드는 모든 분자를 1 로 두므로 그만큼 되돌린 뒤 견준다."""
import glob, json, math, os, re, sys
L = os.path.join(sys.argv[1], ""); EV = 27.211386245988; R = ""
F = [L + x for x in ("zn_step3a_2026_12_28_kgy7", "zn_step3a_2026_12_28_ibba", "zn_step3a_2026_12_28_ibbb")]


def out(p):
    t = open(p, encoding="utf-8", errors="replace").read()
    if "ORCA TERMINATED NORMALLY" not in t: return None
    e = re.findall(r"^FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", t, re.M); g = re.findall(r"^Final Gibbs free energy\s+\.+\s+(-?\d+\.\d+) Eh", t, re.M); k = t.rfind("VIBRATIONAL FREQUENCIES")
    fr = [float(x) for x in re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", t[k:], re.M)] if k > 0 else []
    s1 = re.findall(r"\|\s*sn=\s*1\s*\|\s*S\(rot\)=\s*(-?\d+\.\d+)\s*Eh", t); s0 = re.findall(r"^Rotational entropy\s+\.+\s+(-?\d+\.\d+) Eh", t, re.M)      # 카드의 기준: 대칭수는 모두 1
    return float(e[-1]), float(g[-1]) + float(s0[-1]) - float(s1[-1]) if g else None, min(fr) if fr else None


xyz = lambda p: [(w[0], tuple(map(float, w[1:4]))) for w in (x.split() for x in open(p, encoding="utf-8").read().split("\n")[2:]) if len(w) >= 4]
d = lambda a, b: math.dist(a[1], b[1])


def shape(n, at):
    """종의 꼴이 남았나 — 첫 껍질의 물과 이온의 산소 수 · 물 낀 쌍은 첫 껍질의 물이 이온의 산소에 수소 결합."""
    z = next((a for a in at if a[0] == "Zn"), None)
    if z is None: return True
    H = [a for a in at if a[0] == "H"]; near = [a for a in at if a[0] == "O" and d(a, z) < 2.6]; water = [o for o in near if sum(d(o, h) < 1.2 for h in H) == 2]; lig = [o for o in near if o not in water]
    want = {"so4_w5": (5, 1), "so4_w5_out1": (5, 1), "so4_w6x": (6, 0), "coo_w5_out1": (5, 1), "coo_w6x": (6, 0), "cell_w5": (5, 1)}[n]
    if (len(water), len(lig)) != want: return False
    if want[1]: return True
    X = [a for a in at if a[0] in ("S", "C")]; far = [a for a in at if a[0] == "O" and any(d(a, x) < 1.75 for x in X)]
    for o in water:
        for h in H:
            if d(o, h) < 1.2:
                for a in far:
                    if d(a, h) <= 2.5:
                        u = [p - q for p, q in zip(o[1], h[1])]; v = [p - q for p, q in zip(a[1], h[1])]; c = sum(p * q for p, q in zip(u, v)) / math.hypot(*u) / math.hypot(*v)
                        if math.degrees(math.acos(max(-1, min(1, c)))) > 130: return True
    return False


best = {}
for w in F:
    for f in glob.glob(w + "/*/*.out"):
        j = os.path.basename(f)[:-4]
        if "__" not in j: continue
        n, rest = j.split("__"); tag, kind = rest.rsplit("_", 1)
        if kind not in ("fq", "pf"): continue
        r = out(f)
        if r is None or r[1] is None or r[2] is None or r[2] < -20: continue
        o = f"{w}/{n}__{tag}_{'po' if kind == 'pf' else 'opt'}"; x = f"{o}/{os.path.basename(o)}_final.xyz"
        if os.path.exists(x) and shape(n, xyz(x)): best.setdefault(n, []).append((r[1], r[0], tag))
v = {n: min(q) for n, q in best.items()}; raw = R + "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542/"; ref = {k: out(raw + f"{j}/{j}.out") for k, j in (("h2o", "h2o_r2_smd"), ("w6", "zn_w6_r2_smd"))}
ch = json.load(open(R + "db/properties/zn_step2_chain_reading_2026_12_31.json", encoding="utf-8"))["고른_구조"]; v["w6"], v["h2o"] = (ref[k][1::-1] for k in ("w6", "h2o")); v["coo"], v["coo_w5"] = ((ch[k]["G"], ch[k]["E"]) for k in ("paa1_m", "zn_paa1_m"))
G = lambda r, l, w: (sum(v[x][0] for x in r) + w * v["h2o"][0] - sum(v[x][0] for x in l)) * EV + 0.0820 * (len(r) + w - len(l)) + 0.1031 * w; E = lambda r, l, w: (sum(v[x][1] for x in r) + w * v["h2o"][1] - sum(v[x][1] for x in l)) * EV
for t, r, l, w in (("황산 물 낀 → 맞닿은 (둘째 껍질)", ["so4_w5_out1"], ["so4_w6x"], 0), ("황산 물 낀 → 맞닿은 + 물", ["so4_w5"], ["so4_w6x"], 1), ("황산 교환", ["so4_w5"], ["w6", "so4"], 1), ("COO 물 낀 → 맞닿은 (둘째 껍질)", ["coo_w5_out1"], ["coo_w6x"], 0), ("COO 물 낀 → 맞닿은 + 물", ["coo_w5"], ["coo_w6x"], 1), ("COO 교환", ["coo_w5"], ["w6", "coo"], 1), ("COO 물 둘을 단 이온", ["coo_w5"], ["w6", "coo_aq2"], 3), ("셀룰로스 교환", ["cell_w5"], ["w6", "cell"], 1)):
    print(f"{t:28s} ΔE {E(r, l, w):+.3f}  ΔG {G(r, l, w):+.3f}")
print({n: (q[2], len(best[n])) for n, q in v.items() if n in best})
