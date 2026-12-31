"""HE 의 두 회신이 도구 (tools/cascade/neutral_recalc.py) 에서 찾은 것을 우리 손으로 다시 본다 — 사본에서만. python3 check_tool.py <저장소>  (CPU 1 분쯤)
 가  판독 명령이 받는 것: 뽑기 200 번이 1 번으로 줄어든 자료 · G1 대조가 어긋난 자료
 나  G2 (다른 계산기와의 대조) 가 안 본 조성의 수
 다  Cr2O3 와 CrO3 의 이름표가 겹친 것이 '설명하는 몫' 을 바꾸는 양
 라  오차를 흔들었을 때 양극이 반응에 안 들어가는 회차 (Sb2O5 · 4.25 V)
 마  Li 가 명목 수로 있는 전압 구간이 있나 (E) — 산화물마다
 바  산소의 몫을 전해질 원자당으로 나누면 (가장 나쁜 섞는 비) 부호가 남나"""
import copy, json, os, subprocess, sys, tempfile
R = os.path.abspath(sys.argv[1]); sys.dont_write_bytecode = True; sys.path.insert(0, R + "/tools/cascade")
import numpy as np
import neutral_recalc as N
from concurrent.futures import ProcessPoolExecutor
RAW = R + "/db/raw/cascade_neutral_recalc_2026_12_28/values.json"; D = json.load(open(RAW, encoding="utf-8")); rows = json.load(open(os.path.join(R, N.ROSTER), encoding="utf-8"))["rows"]; T = tempfile.mkdtemp()


def judge(d):
    p = T + "/v.json"; json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False); r = subprocess.run([sys.executable, "-B", R + "/tools/cascade/neutral_recalc.py", "read", "--values", p, "--json", T + "/o.json"], capture_output=True, text=True, cwd=R)
    return r.returncode, [ln for ln in (r.stdout + r.stderr).split("\n") if ln.strip()]


if __name__ == "__main__":
    help_ = subprocess.run([sys.executable, "-B", R + "/tools/cascade/neutral_recalc.py", "read", "-h"], capture_output=True, text=True).stdout
    rc, L = judge(D); print("바탕:", rc, " | ".join(x[:60] for x in L[:5]) if L else help_[:200])
    d = copy.deepcopy(D)
    for k in ("bands", "bands_2x"):
        for f in d[k]:
            for l in d[k][f]: d[k][f][l] = d[k][f][l][:1]
    rc, L = judge(d); print("가-1 뽑기를 한 번만 남긴 자료:", "받았다" if rc == 0 else "거부", "·", " | ".join(x.split("—")[1].strip().split(" ")[-1] if "—" in x else x[:40] for x in L[:5]))
    known = [r["formula"] for r in rows if r["kind"] == "design" and not r["changed"]]; d = copy.deepcopy(D); d["values"][next(r["formula"] for r in rows if r.get("species") == "BaO" and r["kind"] == "design")]["half"][0] += .1
    rc, L = judge(d); print("가-2 대조값 하나를 0.1 eV 어긋나게 한 자료:", "받았다" if rc == 0 else "거부", "·", L[-1][:160] if L else "")
    kinds = {k: len({r["formula"] for r in rows if r["kind"] == k}) for k in {r["kind"] for r in rows}}; seen = {r["formula"] for r in rows if r["kind"] in ("host", "design", "metal_only", "anion_only")}; al = {r["formula"] for r in rows}
    P = N.pairs(rows); need = {p["swap_metal"] for p in P} | {p["metal_only"] for p in P}; print("나 G2 가 본 조성", len(seen), "/", len(al), "· 안 본 것", len(al - seen), "· 그 가운데 둘째 답이 쓰는 것", len(need - seen), "/", len(need), kinds)
    J = N.read(D["values"], D["bands"], rows, D.get("r2scan"), D["bands_2x"])["pairs"]; old = {l: N.explained([(r["metal"] + str(r["k"]), s, r[l]["site_" + s]) for r in J for s in ("P", "Li")]) for l in ("half", "li")}; new = {l: N.explained([(r["species"], s, r[l]["site_" + s]) for r in J for s in ("P", "Li")]) for l in ("half", "li")}; print("다 설명하는 몫: 겹친 이름표", old, "→ 고치면", new)


def draw(a):
    f, k = a; h = H; h.shake(k, 1.0); r = h.react(N.parse(f), N.parse(N.OPEN["ni"]), 4.25)[1]; h.shake(None); return r


if __name__ == "__main__":
    H = N.snapshot(R + "/db/raw/mp_snapshot_2026_09_28", "GGA_GGA+U"); p = next(p for p in P if p["species"] == "Sb2O5"); K = [(p["metal_only"], k) for k in range(200)] + [(p["oxide"], k) for k in range(200)]
    with ProcessPoolExecutor(3) as ex: x = np.array(list(ex.map(draw, K, chunksize=20)))
    alone = lambda v: (v <= 1e-6) | (v >= 1 - 1e-6); a, b = alone(x[:200]), alone(x[200:]); print(f"라 Sb2O5 · 4.25 V: 양극이 안 들어간 회차 — 산소 없는 쪽 {int(a.sum())}/200 · 산소 있는 쪽 {int(b.sum())}/200 · 둘 다 양극이 든 회차 {int((~a & ~b).sum())}/200 (다른 회차는 전해질만의 분해끼리 견준 것)")
    e = lambda c: H.energy({k: v for k, v in c.items() if v > 0})[0] * sum(c.values()); zero, same = [], []
    for q in P:
        w = []
        for f in (q["oxide"], q["metal_only"]):
            c = {k: float(v) for k, v in N.parse(f).items()}; s = 1e-3; up, dn = (e(dict(c, Li=c["Li"] + s)) - e(c)) / s, (e(c) - e(dict(c, Li=c["Li"] - s))) / s; w.append((dn, up))      # μ_Li 의 아래 끝 · 위 끝
        if all(u - d < 1e-5 for d, u in w): zero.append(q["species"])
        if abs(w[0][0] - w[1][0]) <= .002: same.append(q["species"])
    print("마 명목 Li 수를 지키는 전압 폭이 0 인 짝", len(zero), sorted(zero), "· Li 가 처음 줄어드는 전압이 2 mV 안에서 같은 짝", len(same), "/ 36 · 폭이 있는 것만", len([s for s in same if s not in zero]), "/", 36 - len(zero))
    V = D["values"]; g = {l: [V[q["oxide"]][l][0] / V[q["oxide"]][l][1] - V[q["metal_only"]][l][0] / V[q["metal_only"]][l][1] for q in P if not q["seen"]] for l in ("half", "li")}; nm = [q["species"] for q in P if not q["seen"]]
    for l in g: print(f"바 {l}: 전해질 원자당 (가장 나쁜 비) 으로 나누면 산소의 몫이 양수 {sum(v > 0 for v in g[l])}/29 · 음수인 것 {[n for n, v in zip(nm, g[l]) if v <= 0]}")
