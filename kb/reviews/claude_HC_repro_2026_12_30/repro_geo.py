"""Al · Ga 의 탈출과 방출이 다른 공공에서 시작하는지 (Codex P1-2) 와 그 사이의 홉 수, 그리고 3×3×3 의 상 (agy P0-1) — 자리만 본다. 에너지는 찍지 않는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_geo.py"""
import collections, itertools, os, re, sys, types
import numpy as np
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
en = lambda r: r["energy"]["value"]
def graph(fam):
    """Li 자리의 이웃 (⟨100⟩ · a/2) — 도펀트가 앉은 자리는 뺀다."""
    c = fam.cell; P, L = np.asarray(c.Li, float), np.asarray(c.L, float); inv = np.linalg.inv(L); N = {i: set() for i in fam.v_cand}
    D = P[:, None] - P[None]; f = D @ inv; f -= np.round(f); d2 = (((f[..., None, :] + np.array(list(itertools.product((-1, 0, 1), repeat=3)))) @ L) ** 2).sum(-1).min(-1); m = np.unique(np.round(d2, 6))[1]
    for i in N:
        N[i] = {int(j) for j in np.where(abs(d2[i] - m) < 1e-6)[0] if int(j) in N}
    return N
def steps(N, start, goals, cap=8):
    """공공 둘 (구별하지 않는다) 의 배치에서 배치까지 — 한 번에 하나씩 옆 자리로 옮기는 가장 적은 홉 수."""
    seen, todo = {start: 0}, collections.deque([start])
    while todo:
        s = todo.popleft()
        if s in goals: return seen[s]
        if seen[s] == cap: continue
        for v in s:
            o = next(iter(s - {v}))
            for w in N[v]:
                if w != o and (t := frozenset((o, w))) not in seen: seen[t] = seen[s] + 1; todo.append(t)
    return None
for k in ("Al_8c", "Ga_8c"):
    for n in (3, 4):
        fam = run.sys(k, n).fam; b = run.base(k, n); N = graph(fam); assert {len(x) for x in N.values()} <= {5, 6}
        P = run.paths(k, n); esc = [p for p in P if p["kind"] == "escape"]; rel = min((r for t, r in run.rec.items() if t.startswith(f"rel:{k}@{n}:") and r["state"] == "ok"), key=en)
        same = {frozenset(int(fam.pLi[g][v]) for v in rel["V"]) for g in range(len(fam.ops))}; low = min(esc, key=lambda p: run.rec[p["task"]]["neb"]["barrier"]["value"] if isinstance(run.rec[p["task"]].get("neb"), dict) and "barrier" in run.rec[p["task"]]["neb"] else 0)
        got = [steps(N, frozenset((set(b["v"]) - {p["from"]}) | {p["to"]}), same) for p in esc]
        print(f"{k[:2]} {n}×{n}×{n}: C* 의 공공 {sorted(b['v'])} (껍질 {[int(fam.shell_of[v]) for v in sorted(b['v'])]}) · 탈출은 {sorted({p['from'] for p in esc})} 번에서 시작 · 방출은 {rel['w']} 번에서 · 첫 탈출 뒤 방출 상태 (대칭으로 같은 것 포함) 까지 남은 홉 {sorted(got)}")
print("탈출 홉의 수:", {k[:2]: sum(p["kind"] == "escape" for p in run.paths(k, 3)) for k in ("Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a")})
print("먼 홉의 두 끝점의 차 (표지의 선 0.03 eV):")
for k in ("Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"):
    out = []
    for n in (3, 4):
        r = next(run.rec[p["task"]] for p in run.paths(k, n) if p["kind"] == "far"); d = abs(en(r["final"]) - en(r["initial"])); out.append(f"{n}×{n}×{n} {'넘는다' if d > .03 else '안 넘는다'}")
    print(f"  {k[:2]} " + " · ".join(out))
