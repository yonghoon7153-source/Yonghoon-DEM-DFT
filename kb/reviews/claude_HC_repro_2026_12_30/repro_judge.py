"""2 단계 판독기 (tools/doping/li2s_stage2.py 의 read_out) 가 틀린 입력을 잡는지 — 지어낸 기록으로 본다. 진짜 DFT 값은 없다. 우리 값은 찍지 않는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_judge.py [대상 파일]     대상 파일이 없으면 원자료에서 임시로 만든다"""
import copy, json, os, re, subprocess, sys, tempfile
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage2 as L
SEAL, RAW = "0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0"
import hashlib
ctx = L.D.load_context(SEAL)
with tempfile.TemporaryDirectory() as d:
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(d, "t.json")
    if len(sys.argv) < 2:
        p = subprocess.run([sys.executable, "-B", "tools/doping/li2s_stage2.py", "targets", "--expect-seal", SEAL, "--src1", RAW, "--src1-sums", hashlib.sha256(open(RAW + "/SHA256SUMS", "rb").read()).hexdigest(), "--out", f], capture_output=True, text=True); assert p.returncode == 0, p.stderr[-400:]
    T = L.load_targets(ctx, f)
q = lambda x: {"status": "ok", "unit": "eV/cell", "value": x}
def records(shift=None, drop=(), kra=None, end=None, rel=None, e1=None):
    """모든 축이 UMA 와 꼭 같은 기록을 짓고, 도펀트마다 어긋남을 넣는다: shift = E3 먼 홉 · e1 = E1 · rel = E2 · end = 먼 홉의 뒤 끝점 (KRA 는 그대로)."""
    shift, rel, end, e1 = shift or {}, rel or {}, end or {}, e1 or {}; D = {}
    ok = lambda job, **r: D.__setitem__(job, {"state": "ok", "result": r})
    for i, x in enumerate(T["eos"]["fractions"], 1): ok(f"B0_{i}", energy_eV=12 * (x ** (-2 / 3) - 1) ** 2)
    for c in T["calib"]: ok("CAL_" + c["name"].upper(), energy_eV=c["E_ini_eV"] + c["escape_eV"], max_force_eV_A=0.02)
    for t in T["targets"]:
        u, g, el = t["uma"], t["tag"].upper() + "_", t["element"]; mix = 0.0
        for w in t["win"]:
            v = T["known_phases"].get(w["material_id"], -5.0 * sum(T["counts"][w["material_id"]].values()))
            if w["material_id"] not in T["known_phases"]: ok("VC_" + re.sub("[^a-z0-9]", "_", w["material_id"].lower()), energy_eV_fu=v)
            mix += w["alpha"] * v
        C = mix + u["E1_raw"] + e1.get(el, 0.0); r0 = C - u["E2"] + rel.get(el, 0.0); r1 = r0 + end.get(el, 0.0)
        ok(g + "CSTAR", energy=q(C), first_scf_eV=C + 0.02, stress_GPa=[[0, 0, 0]] * 3); ok(g + "REL", energy=q(r0)); ok(g + "FAREND", energy=q(r1))
        ok(g + "FAR", energy_eV=(r0 + r1) / 2 + u["E3_far_KRA"] + shift.get(el, 0.0), max_force_eV_A=0.02); ok(g + "SECOND", energy_eV=C + 0.06)
        for j in range(len(t["escape"])): ok(g + f"ESC{j + 1}", energy_eV=C + u["E3_escape_min"], max_force_eV_A=0.02)
    for n in list(D):
        if any(re.fullmatch(x, n) for x in drop): D[n] = {"state": "failed"}
    return D
E = [t["element"] for t in T["targets"]]; key = {t["element"]: t["uma"]["E_eff"] for t in T["targets"]}; far = {t["element"]: t["uma"]["E3_far_KRA"] for t in T["targets"]}
low = min(key, key=key.get); mid = (max(key.values()) + min(key.values())) / 2; first = [e for e in E if key[e] - min(key.values()) < 0.05]
cases = [("축마다 UMA 와 같다", {}),
         ("둘째 배치 단일점이 다섯 다 실패", dict(drop=[r"T\d_SECOND"])),
         ("부피 적합 한 점이 실패 (B₀ 없음)", dict(drop=["B0_3"])),
         ("Ga 의 E1 이 0.03 eV 높다 (층 3)", dict(e1={"Ga": 0.03})),
         ("DFT 의 열쇠가 다섯 다 같다", dict(shift={e: mid - key[e] for e in E})),
         ("앞의 묶음은 +0.099 · 나머지는 −0.099 eV (축마다 허용 차 안)", dict(shift={e: 0.099 if e in first else -0.099 for e in E})),
         ("먼 홉의 뒤 끝점이 안장점 위 (KRA 는 그대로)", dict(end={E[0]: 2 * (far[E[0]] + 0.08)}, )),
         ("풀어낸 상태가 C* 보다 0.08 eV 낮다", dict(rel={E[0]: None})),
         ("다섯 다 E3 먼 홉이 +0.15 eV (다섯 다 R3 밖)", dict(shift={e: 0.15 for e in E})),
         ("Mg 의 탈출 안장점 하나만 실패 (열쇠를 정하지 않는 항)", dict(drop=[f"T{E.index('Mg') + 1}_ESC1"]))]
for name, k in cases:
    if k.get("rel") and None in k["rel"].values(): e0 = E[0]; k = dict(rel={e0: next(t["uma"]["E2"] for t in T["targets"] if t["element"] == e0) - 0.08})
    r = L.read_out(ctx, T, records(**k)); o = r["order"]; c = {v: sum(x["verdict"] == v for x in r["targets"]) for v in ("확인", "어긋남", "확인 못 함")}
    print(f"{name}\n    확인 {c['확인']} · 어긋남 {c['어긋남']} · 못 함 {c['확인 못 함']} | R6: {o['say']} · 견준 쌍 {o['pairs']} · 뒤집힘 {len(o['flips'])} · DFT 묶음 {len(o['dft_groups'])} · 빠진 도펀트 {len(o['left_out'])} | 층 3 으로 간 것 {sum(x['dft'].get('tier') == 3 for x in r['targets'])}")
print("계획에 두 홉의 견줌이 빠지면")
for lab, cut in (("견줌 0 개", 0), ("견줌 1 개", 1)):
    v = copy.deepcopy(T); v["calib"] = v["calib"][:cut]; J = L.jobs_of(v)
    print(f"  {lab}: 잡 {len(J)} 개 · 첫 잡 {J[0]['job']} · 기록이 없을 때 R1 = {'지남' if L.rule1(v, {}) == [] else '아직'}")
