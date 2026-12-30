"""배치와 자리에 대한 지적 (agy P0-1 · Codex P1-2 · P1-3 · P1-4) — 에너지는 찍지 않고 갈래만 찍는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_arr.py"""
import os, sys, types
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
TOP = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]; nm = lambda k: k.split("_")[0]; en = lambda r: r["energy"]["value"] if isinstance(r["energy"], dict) else r["energy"]
def size(x):
    for lim, lab in ((.01, "<0.01"), (.02, "0.01–0.02"), (.05, "0.02–0.05"), (.10, "0.05–0.10"), (.20, "0.10–0.20")):
        if abs(x) < lim: return ("+" if x > 0 else "−") + lab
    return ("+" if x > 0 else "−") + ">0.20"
print("1 C* 에서 0.10 eV 안의 다른 배치 (3×3×3) — 개정 A 로 볼 것"); n_all = 0
E3 = {k: sorted((en(r), t.split("|")[-1]) for t, r in run.rec.items() if t.startswith(f"cfg:{k}:") and not r["moved"] and r["state"] == "ok") for k in TOP}
for k in TOP:
    lst = E3[k]; near = [x for x in lst[1:] if x[0] - lst[0][0] < 0.10] or lst[1:2]; n_all += len(near) * (k != "Br_4a")
    print(f"  {nm(k)}: C* {lst[0][1]} · 볼 것 {len(near)} — " + " ".join(f"{o} ({size(e - lst[0][0])})" for e, o in near) + f" · 배치 {len(lst)} 개")
print("  다섯 도펀트의 합:", n_all)
print("2 셀을 키우면 상태 하나하나가 얼마나 올라가나 (도펀트 셀 − Li₂S 몫 · 3×3×3 → 4×4×4)")
f, up = en(run.rec["ctl:undoped"]) / 27, {}
for k in TOP:
    r3, r4 = (min((r for t, r in run.rec.items() if t.startswith(f"rel:{k}@{n}:") and r["state"] == "ok"), key=en) for n in (3, 4)); up[k] = en(run.rec[f"cs:{k}@4"]) - E3[k][0][0] - 37 * f
    print(f"  {nm(k)}: C* {size(up[k])} · 풀어낸 상태 {size(en(r4) - en(r3) - 37 * f)}")
for k, o in (("Zn_8c", "V28"), ("Al_8c", "V28.39"), ("Ga_8c", "V28.39")):
    g = next(e - E3[k][0][0] for e, x in E3[k] if x == o); print(f"  {nm(k)}: 첫 껍질 배치 {o} 는 3×3×3 에서 C* 보다 {size(g)} · 이 배치가 Mg 의 C* 만큼만 올라가면 4×4×4 에서 C* 와의 차 {size(g + up['Mg_8c'] - up[k])} (어림 — 재지 않았다)")
print("3 풀어낼 공공이 둘인 도펀트 (Al · Ga) — 어느 공공을 풀어낸 것이 더 낮나")
for k in ("Al_8c", "Ga_8c"):
    for n in (3, 4):
        rel = sorted((en(r), t.split(":")[-1]) for t, r in run.rec.items() if t.startswith(f"rel:{k}@{n}:") and r["state"] == "ok"); print(f"  {nm(k)} {n}×{n}×{n}: 풀어낸 상태 {len(rel)} 개 — 고른 것 V{rel[0][1]} · 다른 것 V{rel[-1][1]} 는 {size(rel[-1][0] - rel[0][0])} eV")
print("4 첫 껍질 배치가 이긴다고 놓으면 (어림) Zn 이 여전히 맨 앞인가 — 4×4×4 · Zn 과 가장 가까운 도펀트까지")
b, h = ({k: -run.e2(k, 4)["E2"]["value"] for k in TOP}, {k: run.e3(k, 4)["E3_far_KRA"]["value"] for k in TOP}); d = {k: max(0.0, up[k] - up["Mg_8c"] - next(e - E3[k][0][0] for e, x in E3[k] if x == o)) for k, o in (("Zn_8c", "V28"), ("Al_8c", "V28.39"), ("Ga_8c", "V28.39"))}
for lab, r in (("지금의 배치", {}), ("첫 껍질이 이기면", d)):
    out = []
    for nm2, f2 in (("등록한 열쇠", lambda k: b[k] + r.get(k, 0) + h[k]), ("비용만", lambda k: b[k] + r.get(k, 0)), ("비용의 절반 + 먼 홉", lambda k: (b[k] + r.get(k, 0)) / 2 + h[k])):
        k = min(TOP[1:], key=f2); out.append(f"{nm2} {nm(k)} {size(f2(k) - f2('Zn_8c'))}")
    print(f"  {lab}: " + " · ".join(out))
