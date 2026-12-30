"""기준상을 UMA 가 고른 것 하나로 묶어 둔 것 (Codex P1-4) 과 안장점 힘 문턱의 근거 (Codex P1-6) — 에너지는 갈래로만 찍는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_refs.py"""
import glob, gzip, os, re, sys, types
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
size = lambda x: "<0.01" if x < .01 else "0.01–0.05" if x < .05 else "0.05–0.15" if x < .15 else ">0.15"
print("1 이긴 분해의 상 (Li₂S 말고) 을 빼면 기준이 얼마나 오르나 — UMA · eV/묶음")
fu = {}
for t, r in run.rec.items():
    if t.startswith("phase:") and r["state"] == "ok": m = t.split(":")[1]; n = src.phases[m]["n_fu"]; fu.setdefault(src.phases[m]["formula"], []).append((r["energy"]["value"] / n, m))
for k in ("Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"):
    P = run.phase_sets()[0][T.chemsys(run.rows[k])]; comp = dict(run.sys(k, 3).comp); best = T.F.solve_lp(comp, P); w = next(x for x in best["winner"] if "host" not in x["name"]); form, mp = w["name"].split("__")
    other = sorted(x for x in fu.get(form, []) if x[1] != mp); alt = T.F.solve_lp(comp, [p for p in P if p["name"] != w["name"]]); same = "없음" if not other else f"{other[0][1]} (+{size((other[0][0] - next(e for e, m in fu[form] if m == mp)) * w['alpha'])})"
    e1 = run.e1(k)["E1_corr"]["value"]; print(f"  {k[:2]}: 이긴 상 {w['name']} · 같은 화학식의 다른 꼴 {same} · 그 화학식을 통째로 빼면 {[x['name'] for x in alt['winner'] if 'host' not in x['name']]} (+{size(alt['E_min_eV'] - best['E_min_eV'])}) · 층의 선 (1.0) 까지 {size(1.0 - e1)}")
print("2 안장점 힘 문턱 0.25 eV/Å 의 근거 — 0 단계 DFT 경로 둘을 원문에서 다시 읽음")
RY, B = 13.605693122994, .529177210903
for el in ("Zr", "CuI"):
    im = []
    for i in range(2, 7):
        f, = glob.glob(f"db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05/jobs/NEB_{el}/images/*_{i}__PW.out.gz"); t = gzip.open(f, "rt", encoding="utf-8", errors="replace").read(); out = []
        for part in re.split(r"!\s+total energy\s+=", t)[1:]:
            F = [sum(float(x) ** 2 for x in m.split()[-3:]) ** .5 for m in re.findall(r"atom\s+\d+ type\s+\d+\s+force =\s+(.+)", part)]; out.append((float(part.split()[0]) * RY, max(F) * RY / B, (sum(x * x for x in F)) ** .5 * RY / B))
        im.append(out)
    n = min(map(len, im)); peak = [max((im[j][s] for j in range(5)), key=lambda x: x[0]) for s in range(n)]; last = peak[-1][0]; ins = [p for p in peak if p[1] <= .25]; dev = [p[0] - last for p in ins[:-1]] if peak[-1] in ins else [p[0] - last for p in ins]
    print(f"  {el}: 봉우리 {n} · 문턱 안 {len(ins)} · 그 가운데 마지막 봉우리와의 차 최대 {max(abs(p[0] - last) for p in ins):.3f} eV · 마지막 것보다 높은 것 {sum(d > 0 for d in dev)} · 낮은 것 {sum(d < 0 for d in dev)} · 문턱 안에서 힘의 제곱합의 제곱근은 많아야 {max(p[2] for p in ins):.2f} eV/Å")
