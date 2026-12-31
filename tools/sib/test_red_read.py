#!/usr/bin/env python3
"""test_red_read.py — SIB 환원 차례의 판독 (red_job.py · red_read.py) 과 목록 러너 (red_list.py) 를 가짜 결과로 처음부터 끝까지 돌려 본다.

  python3 tools/sib/test_red_read.py [read] [hurt] [list]      (안 적으면 셋 다)

  read  가짜 1 단계 → 가짜 보충 세트 → 모자란 것의 목록 → 목록 러너 → 판독 (지어 넣은 수가 그대로 나오나)
  hurt  결과를 한 군데씩 바꿔 읽는다 — 반박 HG 의 두 회신이 낸 반례와 그 이웃. 정한 까닭으로 막히고, 되돌리면 판정도 돌아와야 한다
  list  목록 러너
에너지 · 스핀 · 진동은 fake_red.py 가 지어낸다. 규칙의 셈만 보는 시험은 red_job.py · red_read.py 의 --selftest 에 있다.
⛔ 못 하는 것: 진짜 ORCA 가 (T1) · MORead · 짧은 이완의 낱말을 받는지는 모른다 (목록 러너의 프로브가 기계에서 본다).
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_job as J  # noqa: E402
import red_list as L  # noqa: E402
import red_orca as R  # noqa: E402
import red_read as M  # noqa: E402

Z, EV, Refuse = R.Z, R.EV, R.Refuse
SETS = os.path.join(R.REPO, "db", "inputs"); BASE0, MORE0 = os.path.join(SETS, "sib_reduction_2026_12_30"), os.path.join(SETS, "sib_reduction_more_2026_12_31")
OK = BAD = 0
E1 = {"na_ec": -0.30, "na_fec": 0.02, "na_emc": -0.36, "li_ec": -0.20, "li_fec": 0.20}      # 지어낸 전위 (V)
BAR = {"na_ec": (0.45, 0.62), "na_fec": (0.50, 0.55), "na_emc": (0.70, 0.75), "li_ec": (0.4, 0.6), "li_fec": (0.4, 0.6)}      # 지어낸 장벽 (c · e) — 열 보정을 빼고
LAM = 0.9
MACHINE = next(e for e in json.load(open(Z.LEDGER, encoding="utf-8"))["decisions"] if e["id"] == M.AMEND)["machine"]
E1Q, BQ, SQ = (M.KOQ[q] for q in M.Q)


def chk(c, m):
    global OK, BAD
    print(("  ⭕ " if c else "  ⛔ ") + m); OK, BAD = (OK + 1, BAD) if c else (OK, BAD + 1)
    if not c and os.environ.get("SIB_TEST_STOP"):               # 일부러 고장 낸 판을 볼 때 — 하나라도 걸리면 거기서 멈춘다
        sys.exit(1)


def refuse(f, w=""):
    try:
        f(); return False
    except Refuse as e:
        return w in str(e)


def tied(k):
    """red_orca 의 시험 구조 (EC + Na) 를 이온이 카보닐 산소에 붙은 꼴로 옮긴 것."""
    a = [(e, list(p)) for e, p in R.ECX[k]]; o, c = a[1][1], a[2][1]; d = math.dist(o, c); a[0] = ("Na", [o[q] + 2.2 * (o[q] - c[q]) / d for q in range(3)]); return a


def quiet(f, T):
    so, p = sys.stdout, os.path.join(T, "screen.txt")
    try:
        with open(p, "w", encoding="utf-8") as sys.stdout:
            r = f()
    finally:
        sys.stdout = so
    return r, open(p, encoding="utf-8").read()


def shape(k, ion):
    a = tied("b" if k == "oc" else k)
    if k == "oc":                                              # 카보닐 쪽 결합 (C2–O3) 이 끊긴 꼴 — C=O 를 O3 에서 0.7 Å 떼어 놓는다
        u = [a[2][1][q] - a[3][1][q] for q in range(3)]; d = math.hypot(*u); a = [(e, [p[q] + 0.7 * u[q] / d for q in range(3)] if i in (0, 1, 2) else p) for i, (e, p) in enumerate(a)]
    if ion == "Li":
        o, c = a[1][1], a[2][1]; d = math.dist(o, c); a[0] = ("Li", [o[q] + 1.9 * (o[q] - c[q]) / d for q in range(3)])
    return a


def put_set(d, sp, st, prev=None):
    os.makedirs(os.path.join(d, "starts"))
    for x, a in st:
        open(os.path.join(d, "starts", x["id"] + ".xyz"), "w", encoding="ascii", newline="\n").write(R.xyz_text(a, x["id"]))
    R.dump(os.path.join(d, "SET.json"), {"schema": "sib_red_set/v1", "단계": 1, "rule": R.RULE, **({"앞_세트": {"폴더": "앞", "봉인": prev}} if prev else {}), "species": sp, "starts": [x for x, _ in st]}); return R.seal(d)


class World:
    """가짜 세트 둘과 ORCA."""
    def __init__(self, T):
        self.T = T; Z.LEDGER, self.real = os.path.join(T, "led.json"), Z.LEDGER; self.led(); os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=60000,disk=100"
        self.orca = Z.fake_install(os.path.join(T, "inst")); open(self.orca, "w").write(f"#!/usr/bin/env bash\nexec {sys.executable} -B {os.path.join(HERE, 'fake_red.py')} \"$@\"\n"); os.environ["PATH"] = os.path.join(T, "inst", "bin") + os.pathsep + os.environ["PATH"]
        self.plan, self.log = os.path.join(T, "plan.json"), os.path.join(T, "log"); os.environ.update(FAKE_RED=self.plan, FAKE_RED_LOG=self.log); self.Q = {"probe": {"스핀": [0.0, 0.0, 1.0, 0.0]}}
        for k in ("b", "o", "oc"):
            for ion in ("Na", "Li"):
                open(os.path.join(T, f"{k}_{ion}.xyz"), "w").write(R.xyz_text(shape(k, ion)))
        at = lambda ion: [e for e, _ in shape("p", ion)]; tab = lambda n, **k: {"name": n, "말": n, "mol_name": n[3:], "cation": n[:2].title(), "atoms": at(n[:2].title()), "metal": [0], "mol": list(range(1, 11)), "env": [], "carbonyl": [1, 2, 3, 6],
                                                                              "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}, "same": {"c2": "c1", "e2": "e1"}, "core": True, "cc": n in ("na_ec", "na_fec", "na_emc"), **k}
        S0 = {}; [S0.update({s["name"]: s for s in json.load(open(os.path.join(p, "SET.json"), encoding="utf-8"))["species"]}) for p in (BASE0, MORE0)]
        sp, st = [S0[n] for n in ("g0_fec", "g0_mfdmc", "g0_dfdmc")], []
        for n in ("g0_fec", "g0_mfdmc", "g0_dfdmc"):
            self.zs(st, n, BASE0)
        for n in E1:
            sp.append(tab(n)); b = -(E1[n] + R.RULE["Eabs"][n[:2].title()])
            for i, k, bond, h in (("p1", "p", None, 0.0), ("p2", "p", None, 0.15), ("b1", "b", None, b), ("b2", "b", None, b + 0.2), ("t1_e1", "t", "e1", b + BAR[n][1]), ("t2_c1", "t", "c1", b + BAR[n][0]), ("o1_e1", "o", "e1", -2.6)):
                self.one(st, n, i, k, bond, h)
        self.S1 = os.path.join(T, "set1"); self.seal1 = put_set(self.S1, sp, st); sp, st = [S0["g0r_dfdmc"], S0["g0r_tfdmc"]], []
        for n in ("g0r_dfdmc", "g0r_tfdmc"):
            self.zs(st, n, MORE0)
        for n, i, k, bond, h in (("na_fec", "nt1_c1", "t", "c1", -(E1["na_fec"] + 1.73) + 0.40), ("na_emc", "nb1", "b", None, -(E1["na_emc"] + 1.73) - 0.03)):      # 1 단계보다 낮은 고비 하나 · 닫힌 꼴 하나
            sp.append(tab(n, cc=False)); self.one(st, n, i, k, bond, h)
        for n in ("na_ec", "na_fec"):
            sp.append(tab(n + "_a", core=False, cc=False)); self.one(st, n + "_a", "a1", "a", None, -1.9)
        self.S2 = os.path.join(T, "set2"); put_set(self.S2, sp, st, self.seal1); self.save()

    def led(self, amend="active", amend2="active", pairs=None):
        R.dump(Z.LEDGER, {"decisions": [{"id": R.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": R.sha(R.CARD)}] + ([{"id": M.AMEND, "decision_state": amend, "ratification": {"state": "ratified"}, "machine": MACHINE}] if amend else []) + ([{"id": M.GATED, "decision_state": amend2, "ratification": {"state": "ratified"}, "machine": {"reference_pairs": pairs or {"E1": ["b"], "B": ["b", "t"], "score": ["b", "t"]}}}] if amend2 else [])})

    def save(self, **k):
        """k = 잡 이름 → 덧쓸 것 (한 번만)."""
        Q = json.loads(json.dumps(self.Q)); [Q.setdefault(n, dict(next((Q[q] for q in sorted(Q, key=len, reverse=True) if n.startswith(q)), {}))).update(v) for n, v in k.items()]; R.dump(self.plan, Q)

    def zs(self, st, n, root):
        for i, q, m in (("z1", 0, 1), ("ze1", -1, 2)):
            x = {"id": f"{n}__{i}", "species": n, "kind": "z", "bond": None, "q": q, "mult": m}; a = R.read_xyz(os.path.join(root, "starts", x["id"] + ".xyz")); ref = {**R.RULE["g0"], "": 0}[n.split("_")[1]]; st.append((x, a)); self.Q[x["id"]] = {"E": 0.0 if q == 0 else -(ref + R.RULE["g0_ref"]) / EV, "스핀": [1.0] + [0.0] * (len(a) - 1)}

    def one(self, st, n, i, k, bond, h):
        q, m = (1, 1) if k == "p" else (0, 2); ion = n[:2].title(); x = {"id": f"{n}__{i}", "species": n, "kind": k, "bond": bond, "q": q, "mult": m}; st.append((x, shape({"a": "p"}.get(k, k), ion))); on = {"b": 2, "t": 2, "o": 4, "a": 0}.get(k)
        c = {"E": h / EV, "수준": {"lam": (LAM - h) / EV} if k == "b" else {}}; c.update({"스핀": [1.0 if j == on else 0.0 for j in range(11)]} if on is not None else {}); c.update({"떨림": {"c1": [2, 3], "e1": [3, 4]}[bond]} if k == "t" else {}); self.Q[x["id"]] = c
        if k == "t":
            for lv, e, s in (("fp", {"c1": "oc", "e1": "o"}[bond], 4), ("fm", "b", 2)):
                self.Q[f"{x['id']}.{lv}"] = {**c, "꼴": os.path.join(self.T, f"{e}_{ion}.xyz"), "스핀": [1.0 if j == s else 0.0 for j in range(11)]}

    def run(self, S, W, **k):
        r = R.Runner(S, W, self.orca)
        try:
            return r.go(k.get("names", ()), None)
        finally:
            r.unlock()

    def list(self, D, W, part=None, retry=False, cap=None):
        r = L.ListRunner(D, W, self.orca, part=part, retry=retry)
        try:
            return r.go(cap)
        finally:
            r.unlock()



def base(w):
    """바탕 세계 — 1 단계와 보충 세트를 돌리고, 목록을 지어 돌린다 (한 번만)."""
    if getattr(w, "done", None):
        return w
    T = w.T; w.W1, w.W2, w.D, w.V = (os.path.join(T, k) for k in ("w1", "w2", "list", "v")); a = quiet(lambda: w.run(w.S1, w.W1), T)[0]; b = quiet(lambda: w.run(w.S2, w.W2), T)[0]; w.P0 = [(w.S1, w.W1), (w.S2, w.W2)]
    w.first = M.Pool(w.P0); w.before = M.analyse(w.first)[0]; w.J = M.build(w.first, w.D); w.parts = [os.path.join(T, k) for k in ("v1", "v2")]; c = [quiet(lambda p=p, v=v: w.list(w.D, v, p), T)[0] for p, v in zip(("1/2", "2/2"), w.parts)]; w.rc = (a, b, *c); w.E0 = [(w.D, v) for v in w.parts]; w.done = True; return w


def carried(w):
    """바탕에서 온전한 기저의 한 점 하나 (EC 의 닫힌 꼴 · ωB97X-V) 만 전자가 Na 로 옮겨 앉은 세계 — 궤도를 이어받아 다시 낸 결과까지."""
    if hasattr(w, "V3"):
        return
    W3 = os.path.join(w.T, "w3"); shutil.copytree(w.W1, W3); shutil.rmtree(os.path.join(W3, "na_ec__b1.vf")); w.save(**{"na_ec__b1.vf": {"스핀": [1.0] + [0.0] * 10, "E": -2.5 / EV}}); quiet(lambda: w.run(w.S1, W3), w.T); w.save(); w.P3 = [(w.S1, W3), w.P0[1]]
    w.D2, w.V3 = (os.path.join(w.T, k) for k in ("list2", "v3")); M.build(M.Pool(w.P3, w.E0), w.D2); w.rc3 = quiet(lambda: w.list(w.D2, w.V3), w.T)[0]


def reading(w):
    base(w); pool = w.first; d, h = L.check(w.D); jobs = d["jobs"]
    chk(w.rc[:2] == (0, 0) and "g0_dfdmc" not in pool.sp and len(pool.sp) == 11 and pool.bad == {}, "가짜 1 단계와 보충 세트를 읽어 한데 모은다 · 다른 이성질체로 만든 기준 분자는 뺀다")
    o = M.One(pool, pool.sp["na_fec"]); chk([t[1] for t in o.T["t:c1"]] == ["na_fec__nt1_c1", "na_fec__t2_c1"] and M.One(pool, pool.sp["na_emc"]).T["b"][0][1] == "na_emc__nb1", "모으기: 두 세트의 구조를 한 줄로 세운다 (보충 세트의 것이 더 낮으면 그것이 앞에 온다)")
    ask = {n: {(i.split("__")[1], lv) for i, lv in M.One(pool, s).jobs} for n, s in pool.sp.items()}
    chk(ask["na_ec"] == {(i, lv) for i in ("p1", "b1", "t1_e1", "t2_c1") for lv in ("m10", "m65", "mf")} | {("t2_c1", "fp"), ("t2_c1", "fm")} | {(i, "c3t") for i in ("p1", "b1", "t2_c1")}, "모자란 것: M06-2X 의 유전율 둘과 온전한 기저 · 가장 낮은 고비를 양쪽으로 민 것 · (T1) — 있는 것은 다시 내지 않는다")
    chk({("nt1_c1", lv) for lv in (*M.PUSH, *M.REF)} <= ask["na_fec"] and {("nb1", lv) for lv in M.REF} <= ask["na_emc"] and ("t1_e1", "c3t") not in ask["na_fec"] and ask["g0r_dfdmc"] == set(), "모자란 것: 기준 계산과 밀기는 두 세트를 통틀어 가장 낮은 구조에만")
    chk(all(v[q]["판정"] == "보류" for v in w.before["짝"].values() for q in v) and w.before["대조"]["기준 분자"]["ok"], "목록을 돌리기 전에는 어떤 짝도 앞뒤를 내지 않는다 (기준 분자 넷은 맞는다)")
    chk(len(jobs) == len(w.J) >= sum(map(len, ask.values())) and refuse(lambda: M.build(pool, w.D), "이미 있다"), f"목록을 짓고 봉인한다 (잡 {len(w.J)}) · 있는 폴더에는 안 쓴다")
    big = [j["lev"] in M.REF for j in jobs]; chk(big == sorted(big) and not re.search(r"-\d{2,}\.\d{4,}", json.dumps(d)) and d["판독"] == M.tools(), "목록: 기준 계산은 맨 뒤 · 에너지를 적지 않는다 · 판독 코드의 지문을 적는다")
    p1, p2 = (L.split(jobs, f"{i}/2") for i in (1, 2)); chk(w.rc[2:] == (0, 0) and len(p1) + len(p2) == len(jobs) and not {j["name"] for j in p1} & {j["name"] for j in p2} and abs(sum(map(L.cost, p1)) - sum(map(L.cost, p2))) < 0.25 * sum(map(L.cost, p1)), f"목록 러너: 두 몫으로 나눠 끝까지 돈다 (잡 {len(p1)} + {len(p2)})")
    half = M.Pool(w.P0, w.E0[:1]); X, O = M.analyse(half); chk(any(o.jobs for o in O.values()) and all(v[SQ]["판정"] == "보류" for v in X["짝"].values()), "⛔음성: 목록의 반만 있으면 아직 모자라고 보류다")
    pool = M.Pool(w.P0, w.E0); X, O = M.analyse(pool); w.X = X; N = X["종"]; dG = lambda n, i: pool.geo(next(x for x in pool.starts[n] if x["id"] == f"{n}__{i}"))["dG"] * EV
    chk(X["모자란_잡"] == {} and pool.bad == {} and M.plan(pool, O) == ([], []) and all(not any(v["모자람"].values()) for v in N.values()) and not any(X["막는_까닭"].values()) and X["<S²>_을_못_본_잡"] == 0, "한 번에 다 모인다 — 목록을 돌린 뒤 모자란 것이 없다")
    want = {n: E1[n] + (0.03 if n == "na_emc" else 0.0) - (dG(n, "nb1" if n == "na_emc" else "b1") - dG(n, "p1")) for n in E1}; chk(all(abs(v - want[n]) < 1e-6 for n in E1 for v in N[n]["E1"].values()) and all(abs(v - LAM) < 1e-6 for n in E1 if n != "na_emc" for v in N[n]["λ_안"].values()), "숫자: 지어 넣은 전위와 λ 가 여섯 조합 모두에서 그대로 나온다 (열 보정을 더해)")
    chk(all(abs(N["na_fec"]["B"][c]["c1"] - (0.40 + dG("na_fec", "nt1_c1") - dG("na_fec", "b1"))) < 1e-6 for c in N["na_fec"]["B"]) and N["na_fec"]["결합"]["못_찾음"] == [], "숫자: 장벽은 보충 세트의 더 낮은 고비에서 온다")
    v = N["na_ec"]["끊긴_꼴"]["v"]["e1"]; e = -2.6 + dG("na_ec", "o1_e1") - dG("na_ec", "p1"); chk(abs(v["에너지_eV"] - e) < 1e-6 and abs(v["같은_높이가_되는_전위_V"] - (-e - 1.73)) < 1e-6, "숫자: 끊긴 꼴은 에너지 (eV) 와, 그것이 0 이 되는 전위 (V) 를 따로 적는다")
    q = X["짝"]["na_ec ↔ na_fec"]; chk(q[E1Q]["판정"] == "뒤가 높다" and q[BQ]["판정"] == "가르지 못한다" and X["짝"]["na_ec ↔ na_emc"][BQ]["판정"] == "앞이 낮다" and X["짝"]["li_ec ↔ li_fec"][SQ]["판정"] == "뒤가 높다", "판정: 끝까지 간다")
    s = "\n".join(M.words(X)); chk("Na⁺ 하나에 붙은 분자끼리 견주면 FEC 가 EC 보다 전자를 받는 전위가 높다" in s and "먼저" not in s and "전해질" not in s and "점수가 높다" not in s and not re.search(r"\d\.\d{2,}", s.replace("0.15", "").replace("0.10", "")), "화면: 개정 1 의 두 문장만 나오고, 점수의 앞뒤와 숫자는 안 나온다")
    k = X["전자가_Na_에_앉은_꼴 (곁)"]; chk(set(k) == {"na_ec", "na_fec"} and abs(k["na_ec"]["받는_전위"] - (1.9 - 1.73 - (dG("na_ec_a", "a1") - dG("na_ec", "p1")))) < 1e-6 and k["na_fec"]["고비"] == "c1", "곁: 전자가 Na 에 앉은 꼴의 전위와 고비까지의 높이")
    json.dumps(X, ensure_ascii=False); chk(len(X["봉인"]) == 2 and set(X["도구"]) == {"red_read.py", "red_job.py", "red_orca.py"} and X["목록"] == [h, h], "기록: 봉인과 도구의 지문을 남긴다")
    # 화면 명령
    E = dict(os.environ); cmd = lambda *a: subprocess.run([sys.executable, "-B", os.path.join(HERE, "red_read.py"), *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=E); A = [f"{x}={y}" for x, y in w.P0]; ex = [f"{x}={y}" for x, y in w.E0]; j = os.path.join(w.T, "x.json")
    r = cmd("read", *A, "--extra", *ex, "--json", j); r2, r3, r4 = cmd("need", *A), cmd("read", *A), cmd("need", *A, "--자세히"); chk(r.returncode == 0 and json.load(open(j, encoding="utf-8"))["짝"] == json.loads(json.dumps(X["짝"])) and r3.returncode == 2 and "--json" in r3.stdout, "명령: read · ⛔음성: 숫자를 쓸 곳이 없으면 거부")
    chk("모자란 잡 " in r2.stdout and "밀기" in r2.stdout and "못 읽은 잡 0" in r2.stdout and "na_" not in r2.stdout and "na_ec__t2_c1.fp" in r4.stdout, "명령: need 는 수만 찍는다 — 어느 고비가 가장 낮은지는 --자세히 에만 있다")
    c = Case(w); c.fail("na_ec__b1.m"); r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "red_read.py"), "need", *[f"{x}={y}" for x, y in c.P]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=E); chk(r.returncode == 0 and "못 읽은 잡 1: 기술 1" in r.stdout and "na_" not in r.stdout, "명령: 못 읽은 잡도 까닭의 갈래와 수만 찍는다"); shutil.rmtree(c.d)
    # 진짜 세트 둘 — 결과 폴더는 비워 둔다
    e1, e2 = (os.path.join(w.T, k) for k in ("none1", "none2")); os.makedirs(e1); os.makedirs(e2); q = M.Pool([(BASE0, e1), (MORE0, e2)]); car = [n for n, s in q.sp.items() if s.get("carbonyl") and s.get("cation") and s.get("core", True)]
    chk(len(q.sp) == 22 and sum(map(len, q.starts.values())) == 196 and not set(q.sp) & M.WRONG and sorted(n for n, s in q.sp.items() if s["cc"]) == ["na_ec", "na_emc", "na_fec"] and q.sp["na_dmc"]["same"] == {"c2": "c1", "e2": "e1"} and q.sp["na_fec"]["same"] == {} == q.sp["na_emc"]["same"] == q.sp["na_pc"]["same"], "진짜 세트 둘: 종 스물둘 · 시작 백아흔여섯을 한데 읽는다 · 기준 계산은 세 종 · DMC 의 두 쪽은 같은 결합이다")
    chk(all({x["bond"] for x in q.starts[n] if x["kind"] == "t"} >= {k for k in q.sp[n]["bonds"] if k not in q.sp[n]["same"]} for n in car) and len(M.plan(q)[1]) == 16 and refuse(lambda: M.build(q, None), "덜 끝난 종"), "진짜 세트 둘: 카보네이트마다 다른 결합에는 고비의 시작이 다 하나는 있다 · 아직 안 끝났으면 목록을 짓지 않는다")
    z = Z.LEDGER; led = json.load(open(z, encoding="utf-8")); bad = json.loads(json.dumps(led)); bad["decisions"][1]["machine"]["order_V"] = 0.10; R.dump(z, bad); a = refuse(M.approved, "order_V"); w.led("proposed"); b = refuse(M.approved, "개정 1"); w.led(amend2=None); b2 = refuse(M.approved, "개정 2"); w.led(amend2="proposed"); b3 = refuse(M.approved, "개정 2"); w.led(pairs={"E1": ["b", "t"], "B": ["b", "t"], "score": ["b", "t"]}); b4 = refuse(M.approved, "reference_pairs"); R.dump(z, led); chk(a and b and b2 and b3 and b4 and M.approved(), "⛔음성: 원장의 수가 판독기의 수와 다르거나 개정 1 · 2 가 비준되지 않았으면 읽지 않는다")
    chk(refuse(lambda: M.Pool([w.P0[0], w.P0[0]]), "1 단계의 세트 하나") and refuse(lambda: M.Pool([w.P0[1]]), "1 단계의 세트 하나"), "⛔음성: 같은 세트를 두 번 주거나 보충 세트만 주면 거부한다")
    keep, M.G0 = M.G0, {**M.G0, "dfdmc": ("g0r_dfdmc", (0, 2))}
    try:
        g = M.analyse(M.Pool(w.P0, w.E0))[0]; chk(g["대조"]["기준 분자"]["ok"] is None and "dfdmc" in g["대조"]["기준 분자"]["말"] and all(v["상태"] == "탈락" and "논문과 다르다" in v["까닭"] for v in g["구조마다"]["g0r_dfdmc"].values()), "⛔음성: 기준 분자의 플루오린 자리가 논문의 것과 다르면 그 분자는 쓰지 않는다")
    finally:
        M.G0 = keep
    X2 = M.analyse(M.Pool(w.P0[::-1], w.E0[::-1]))[0]; chk(X2["짝"] == X["짝"] and [n for n, s in M.Pool(w.P0[::-1]).sp.items() if s["cc"]] == [n for n, s in pool.sp.items() if s["cc"]], "세트와 결과 폴더를 주는 차례를 바꿔도 같다 (기준 계산을 하는 종도)")
    S3 = os.path.join(w.T, "set3"); shutil.copytree(w.S2, S3); y = json.load(open(os.path.join(S3, "SET.json"), encoding="utf-8")); next(s for s in y["species"] if s["name"] == "na_fec")["bonds"]["c1"][2] = 1.40; R.dump(os.path.join(S3, "SET.json"), y); R.seal(S3); a = refuse(lambda: M.Pool([w.P0[0], (S3, w.W2)]), "표가 다르다"); y["앞_세트"]["봉인"] = "0" * 64; R.dump(os.path.join(S3, "SET.json"), y); R.seal(S3); chk(a and refuse(lambda: M.Pool([w.P0[0], (S3, w.W2)]), "앞 세트로 가리키는"), "⛔음성: 같은 종의 표가 다르거나, 다른 1 단계의 보충 세트면 거부한다")
    D3 = os.path.join(w.T, "list3"); shutil.copytree(w.D, D3); y = json.load(open(os.path.join(D3, "LIST.json"), encoding="utf-8")); y["앞_세트의_봉인"] = ["0" * 64]; R.dump(os.path.join(D3, "LIST.json"), y); s = open(os.path.join(D3, "SHA256SUMS")).read(); open(os.path.join(D3, "SHA256SUMS"), "w").write(re.sub(r"^\w{64}(?=  LIST\.json)", R.sha(os.path.join(D3, "LIST.json")), s)); chk(refuse(lambda: M.Pool(w.P0, [(D3, w.parts[0])]), "다른 세트의 것"), "⛔음성: 다른 세트에서 지은 목록의 결과는 받지 않는다")
    carried(w); X3 = M.analyse(M.Pool(w.P3, [*w.E0, (w.D2, w.V3)]))[0]; q = M.Pool(w.P3, w.E0); o = M.One(q, q.sp["na_ec"]); f = lambda n: json.load(open(os.path.join(w.V3, n, "receipt.json"), encoding="utf-8")); a, b = f("na_ec__b1.vr_a"), f("na_ec__b1.vr")
    chk({(i, lv) for i, lv in o.jobs} == {("na_ec__b1", "vr")} and any("온전한 기저 (궤도" in m for m in o.lack["E1"]), "온전한 기저에서 전자가 Na 로 옮겨 앉으면 빠뜨리지 않고, 궤도를 이어받아 다시 내라고 한다")
    chk(w.rc3 == 0 and sorted(n for n in os.listdir(w.V3) if n.startswith("na_")) == ["na_ec__b1.vr", "na_ec__b1.vr_a"] and not any(x.endswith(".gbw") for x in os.listdir(os.path.join(w.V3, "na_ec__b1.vr_a"))) and X3["종"]["na_ec"]["모자람"] == {k: [] for k in X3["종"]["na_ec"]["모자람"]} and X3["짝"] == X["짝"] and a["gbw_sha256"] == b["앞_gbw_sha256"] and b["앞"] == "na_ec__b1.vr_a", "이어받은 한 점: 앞 계산을 먼저 돌고 궤도를 물려준 뒤 지운다 · 두 영수증에 궤도 파일의 지문이 남는다 · 읽으면 판정이 그대로 선다")
    # 새 후보에 한 점이 없으면 후보마다 다 붙인다
    W4 = os.path.join(w.T, "w4"); shutil.copytree(w.W1, W4); [shutil.rmtree(os.path.join(W4, n)) for n in os.listdir(W4) if n.startswith("na_ec__b1.") and not n.endswith(".g")]; q = M.Pool([(w.S1, W4), w.P0[1]]); got = {lv for n, x, lv in M.plan(q)[0] if x["id"] == "na_ec__b1"}; chk({"v", "m", "v10", "v65", "m10", "m65", "vf", "mf", "lam", "c3t", "x4"} <= got, "새 후보의 한 점이 없으면 그 후보에 필요한 것을 한 번에 다 붙인다")
    # 못 낸 시작을 한 번 더 낸 세트
    S6, W6 = (os.path.join(w.T, k) for k in ("set6", "w6")); st = []; w.one(st, "na_emc", "r1_e1", "t", "e1", -(E1["na_emc"] + 1.73) + BAR["na_emc"][1]); st[0][0]["다시"] = "na_emc__t1_e1"; sp = [{**s, "cc": False} for s in json.load(open(os.path.join(w.S1, "SET.json"), encoding="utf-8"))["species"] if s["name"] == "na_emc"]; put_set(S6, sp, st, w.seal1); w.save(); rc = quiet(lambda: w.run(S6, W6), w.T)[0]
    c = Case(w); c.fail("na_emc__t1_e1.t", "The optimization did not converge", "noopt"); a = M.analyse(M.Pool(c.P, []))[0]; q = M.Pool([*c.P, (S6, W6)]); b = M.analyse(q)[0]; f = lambda X: X["종"]["na_emc"]["남아_있을_수_있는_것"]["t"]; chk(rc == 0 and any("na_emc" not in y and "t1_e1" in y for y in f(a)) and f(b) == [] and b["구조마다"]["na_emc"]["na_emc__t1_e1"]["다시_낸_것"] == "na_emc__r1_e1" and q.bad == {}, "못 낸 시작을 한 번 더 낸 세트를 붙이면 앞의 실패가 지워진다"); shutil.rmtree(c.d)
    y = json.load(open(os.path.join(S6, "SET.json"), encoding="utf-8")); y["starts"][0]["다시"] = "na_emc__t2_c1"; R.dump(os.path.join(S6, "SET.json"), y); R.seal(S6); chk(refuse(lambda: M.Pool([*w.P0, (S6, W6)]), "같은 것이 아니다"), "⛔음성: 다른 결합의 시작을 다시 냈다고 적은 세트는 거부한다")
    # 이름을 가려 올린 사본
    V4 = os.path.join(w.T, "v4"); shutil.copytree(w.parts[0], V4); js = sorted(j for j in os.listdir(V4) if os.path.isfile(os.path.join(V4, j, j + ".out"))); raw = "".join(f"{R.sha(os.path.join(V4, j, j + '.out'))}  {j}/{j}.out\n" for j in js); [open(os.path.join(V4, j, j + ".out"), "a").write("<host>\n") for j in js]
    E4 = [(w.D, V4), w.E0[1]]; q = M.Pool(w.P0, E4); M.analyse(q); none = len(q.bad) > 10 and all("지문이 없다" in v for v in q.bad.values()); open(os.path.join(V4, "RAW_SHA256SUMS"), "w").write(raw); open(os.path.join(V4, "SHA256SUMS"), "w").write("".join(f"{R.sha(os.path.join(V4, j, j + '.out'))}  {j}/{j}.out\n" for j in js))
    chk(none and M.analyse(M.Pool(w.P0, E4))[0]["짝"] == X["짝"], "올린 사본: 원본과 사본의 지문 목록이 맞을 때만 같은 출력으로 읽는다")


class Case:
    """바탕 세계의 사본 (딱딱한 고리) — 한 군데를 바꿔 읽고 버린다. 출력을 바꾸면 영수증의 지문도 새로 적는다 (ORCA 가 처음부터 그렇게 낸 것처럼)."""
    def __init__(self, w, extra=()):
        self.w, self.d = w, tempfile.mkdtemp(prefix="case_", dir=w.T); self.K = [w.W1, w.W2, *w.parts, *extra]; [subprocess.run(["cp", "-al", k, self.d], check=True) for k in self.K]; f = lambda k: os.path.join(self.d, os.path.basename(k)); self.P, self.E = [(s, f(k)) for s, k in w.P0], [(s, f(k)) for s, k in w.E0]

    def where(self, job):
        return next(p for p in (os.path.join(self.d, os.path.basename(k), job) for k in self.K) if os.path.isdir(p))

    def put(self, p, t):
        if os.path.exists(p):
            os.unlink(p)
        open(p, "w", encoding="utf-8").write(t)

    def rec(self, job, **k):
        d = self.where(job); r = json.load(open(d + "/receipt.json", encoding="utf-8")); [r.pop(a, None) if v is None else r.__setitem__(a, v) for a, v in k.items()]; self.put(d + "/receipt.json", json.dumps(r, ensure_ascii=False))

    def out(self, job, *F, which=".out"):
        p = os.path.join(self.where(job), job + which); t = n = open(p, encoding="utf-8").read()
        for f in F:
            m = f(n); assert m != n, (job, "안 바뀌었다"); n = m
        self.put(p, n)
        if which == ".out":
            self.rec(job, out_sha256=R.sha(p))

    def fail(self, job, w="SCF NOT CONVERGED AFTER 300 CYCLES", code="scf"):
        self.out(job, lambda t: w + "\n" + t.replace(J.END, "")); self.rec(job, state="failed", rc=55, code=code)

    def read(self):
        p = M.Pool(self.P, self.E); X, O = M.analyse(p); return p, X, O


def spin(S):
    def f(t):
        k = t.rfind("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS"); return t[:k] + re.sub(r"^(\s*(\d+)\s+[A-Z][a-z]?\s*:\s+-?\d+\.\d+\s+)(-?\d+\.\d+)[ \t]*$", lambda m: f"{m[1]}{S.get(int(m[2]), 0.0):.6f}", t[k:], flags=re.M)
    return f


def move(k, d):
    """출력에 찍힌 원자 k 의 좌표를 d 만큼 옮긴다."""
    def g(m):
        L = m[2].split("\n"); f = L[k].split(); L[k] = f"  {f[0]:<2s} {float(f[1]) + d[0]:12.6f} {float(f[2]) + d[1]:12.6f} {float(f[3]) + d[2]:12.6f}"; return m[1] + "\n".join(L) + m[3]
    return lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n)(.*?)(\n\n)", g, t, flags=re.S)


def hurting(w):
    base(w); X0 = getattr(w, "X", None) or M.analyse(M.Pool(w.P0, w.E0))[0]; K = "na_ec ↔ na_fec"; V = lambda X, k=K: {q: X["짝"][k][q]["판정"] for q in X["짝"][k]}; held = lambda X, k=K: set(V(X, k).values()) == {"보류"}; split = lambda X, k=K: V(X, k)[BQ] == V(X, k)[SQ] == "보류" and V(X, k)[E1Q] == V(X0, k)[E1Q] != "보류"; low = lambda X, n, f="v": X["종"][n]["가장_낮은_고비"][f]
    dE = lambda e: (lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + e / EV:.12f}", t)); echo = lambda t: re.sub(r"(\|\s*\d+> )%scf MaxIter 300 end", r"\1%scf MaxIter 110 end", t); G2 = lambda X: {f: v["ok"] for f, v in X["대조"]["기준 계산"]["방법"].items()}
    x_ = lambda p, i: next(x for v in p.starts.values() for x in v if x["id"] == i); onna = spin({0: 1.0}); T, P1 = "na_ec__t2_c1", "na_ec__p1"; other = "na_fec ↔ na_emc"

    def hit(name, do, see, extra=()):
        c = Case(w, extra)
        try:
            do(c); p, X, O = c.read(); chk(see(p, X, O), name)
        finally:
            shutil.rmtree(c.d, ignore_errors=True)
    hit("T1 진단이 큰 기준 계산은 막지 않고 적는다", lambda c: c.out(T + ".c3", lambda t: t.replace("FINAL SINGLE POINT ENERGY", "T1 diagnostic                              ...      0.061000000\nFINAL SINGLE POINT ENERGY", 1)), lambda p, X, O: X["T1_이_큰_기준_계산"] == {T + ".c3": 0.061} and X["짝"] == X0["짝"])
    hit("견줌: 아무것도 안 바꾼 사본은 바탕과 같은 판정이다", lambda c: None, lambda p, X, O: X["짝"] == X0["짝"] and p.bad == {})
    # 밀기 — 증거 · 기술 · 자리가 온전할 때만 '잇는다'
    for name, job, F, w_ in (("이온이 떨어져 나감", T + ".fm", move(0, (-8, 0, 0)), "떨어져 있다"), ("열린 쪽의 전자가 Na 에", T + ".fp", onna, "분자에 있지 않다"), ("닫힌 쪽의 전자가 Na 에", T + ".fm", onna, "분자에 있지 않다"), ("출력에 실행이 둘", T + ".fm", lambda t: t + t, "실행이 둘"), ("C–H 하나가 더 끊김", T + ".fp", move(7, (3, 0, 0)), "표에 없는 결합"),
                             ("되울린 입력이 다름", T + ".fm", lambda t: t.replace("wB97X-D4", "PBE0"), "되울린 입력"), ("유전율이 다름", T + ".fm", lambda t: t.replace("30.0000", "80.4000"), "유전율이"), ("이완이 안 끝남", T + ".fm", lambda t: t.replace("THE OPTIMIZATION HAS CONVERGED", "x"), "이완이 안 끝났다")):
        hit(f"밀기 · {name} → 잇는지 모른다 (그 고비를 빼지도, 넘기지도 않는다)", lambda c: c.out(job, F), lambda p, X, O: p.linked(x_(p, T), "t:c1") is M.UNK and w_ in p.bad[job] and low(X, "na_ec") == ["c1", T] and G2(X)["v"]["t"] is None and split(X) and split(X, other))
    xyz = lambda p: re.search(r"CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n(.*?)\n\n", open(p, encoding="utf-8").read(), re.S)[1]; put = lambda new: (lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + new + "\n\n", t, flags=re.S))
    hit("밀기 · 열린 쪽에서 다른 결합이 끊김 → 이 고비가 그 두 꼴을 잇지 않는다", lambda c: c.out(T + ".fp", put("\n".join(f"  {e:<2s} {q[0]:12.6f} {q[1]:12.6f} {q[2]:12.6f}" for e, q in R.read_xyz(os.path.join(w.T, "o_Na.xyz"))))), lambda p, X, O: p.job(x_(p, T), "fp")["꼴"] == "o:e1" and p.linked(x_(p, T), "t:c1") is False and "잇지 않는다" in X["구조마다"]["na_ec"][T]["까닭"])
    hit("밀기 · 닫힌 쪽의 카보닐이 평평하다 (전자를 붙잡은 꼴이 아니다) → 잇는지 모른다", lambda c: c.out(T + ".fm", put(xyz(os.path.join(c.where(P1 + ".g"), P1 + ".g.out")))), lambda p, X, O: p.linked(x_(p, T), "t:c1") is M.UNK and "꺾여 있지 않다" in p.bad[T + ".fm"] and split(X))
    hit("밀기 · 둘 다 열린 꼴로 감 → 잇지 않는다: 그 고비를 빼고 다음 고비를 밀라고 한다", lambda c: c.out(T + ".fm", lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + re.search(r"CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n(.*?)\n\n", open(os.path.join(c.where(T + ".fp"), T + ".fp.out")).read(), re.S)[1] + "\n\n", t, flags=re.S)),
        lambda p, X, O: p.linked(x_(p, T), "t:c1") is False and "잇지 않는다" in X["구조마다"]["na_ec"][T]["까닭"] and low(X, "na_ec") == ["e1", "na_ec__t1_e1"] and {"na_ec__t1_e1.fp", "na_ec__t1_e1.fm", "na_ec__t1_e1.c3t"} <= set(X["모자란_잡"]["na_ec"]) and X["종"]["na_ec"]["결합"]["못_찾음"] == ["c1"])
    hit("기준 분자의 밀기 하나가 없음 (EMC) → 기준 계산의 고비를 확인하지 못했다 · 다른 짝도 보류 · 그 잡을 달라고 한다", lambda c: shutil.rmtree(c.where("na_emc__t2_c1.fm")), lambda p, X, O: G2(X) == {f: {"b": True, "t": None} for f in "vm"} and split(X) and X["모자란_잡"]["na_emc"] == ["na_emc__t2_c1.fm"])
    hit("그 밀기가 SCF 에서 실패 → 보류이고, 다시 달라고 하지 않고 사람이 볼 것으로 적는다", lambda c: c.fail("na_emc__t2_c1.fm"), lambda p, X, O: split(X) and X["모자란_잡"] == {} and "SCF" in p.bad["na_emc__t2_c1.fm"])
    # 증거가 상태보다 먼저
    N1 = "na_fec__nt1_c1"
    hit("가장 낮은 고비의 한 점 둘에 입력 오류 → 고르지 않고 보류", lambda c: [c.out(f"{N1}.{f}", echo) for f in "vm"], lambda p, X, O: low(X, "na_fec") is None and set(p.bad) == {N1 + ".v", N1 + ".m"} and split(X))
    hit("⛔ 같은 입력 오류에 스핀까지 Na 로 → 그래도 보류다 (오류가 상태에 가려 사라지지 않는다)", lambda c: [c.out(f"{N1}.{f}", echo, onna) for f in "vm"], lambda p, X, O: low(X, "na_fec") is None and all("되울린 입력" in p.bad[f"{N1}.{f}"] for f in "vm") and split(X))
    hit("증거는 온전하고 스핀만 Na 로 → 그 후보를 빼고 다음 것에 필요한 잡을 달라고 한다", lambda c: [c.out(f"{N1}.{f}", onna) for f in "vm"], lambda p, X, O: low(X, "na_fec") == ["c1", "na_fec__t2_c1"] and p.bad == {} and {"na_fec__t2_c1.fp", "na_fec__t2_c1.c3t", "na_fec__t2_c1.mf"} <= set(X["모자란_잡"]["na_fec"]) and held(X))
    hit("한 방법에서만 전자가 옮겨 앉음 → 그 방법만 다음 구조로 간다 (막다른 곳이 없다)", lambda c: c.out("na_ec__b1.m", onna), lambda p, X, O: X["종"]["na_ec"]["구조"]["v"]["b"] == "na_ec__b1" and X["종"]["na_ec"]["구조"]["m"]["b"] == "모른다" and X["모자란_잡"]["na_ec"] == ["na_ec__b2.m"] and held(X))
    hit("⛔ 가장 낮은 고비의 한 점이 SCF 에서 실패 → 더 높은 고비로 넘어가지 않는다", lambda c: c.fail(T + ".v"), lambda p, X, O: low(X, "na_ec") is None and low(X, "na_ec", "m") == ["c1", T] and G2(X)["v"]["t"] is None and split(X, other))
    # 온전한 기저 · λ · 기준 계산이 같은 구조를 쓰나
    hit("온전한 기저에서 다른 고비가 가장 낮아짐 → 밀기와 기준 계산을 그 구조에 달라고 한다", lambda c: [c.out(f"na_ec__t1_e1.{f}", dE(-0.4)) for f in ("vf", "mf")], lambda p, X, O: X["종"]["na_ec"]["기저"] == "온전한 기저" and low(X, "na_ec") == ["e1", "na_ec__t1_e1"] and {"na_ec__t1_e1." + v for v in ("fp", "fm", "vg", "mg", "x3", "x4", "c3", "c3t")} == set(X["모자란_잡"]["na_ec"]) and G2(X)["v"]["t"] is None and split(X))
    hit("바깥 함수의 몫이 M06-2X 에서만 0.05 eV 를 넘음 → 그래도 온전한 기저로 판정한다", lambda c: c.out("na_ec__b1.mf", dE(-0.2)), lambda p, X, O: X["종"]["na_ec"]["기저"] == "온전한 기저" and abs(X["종"]["na_ec"]["바깥_함수의_몫_eV"]["m b"] + 0.2) < 1e-6 and abs(X["종"]["na_ec"]["E1"]["m 30"] - X0["종"]["na_ec"]["E1"]["m 30"] - 0.2) < 1e-6 and abs(X["종"]["na_ec"]["E1"]["v 30"] - X0["종"]["na_ec"]["E1"]["v 30"]) < 1e-9 and X["모자란_잡"] == {})
    hit("온전한 기저의 에너지가 더 높음 → 다른 전자 상태다 (넘기지 않는다)", lambda c: c.out(T + ".vf", dE(0.3)), lambda p, X, O: "보다 높다" in p.bad[T + ".vf"] and held(X))
    hit("λ_안 은 방법마다 제 구조의 것이다", lambda c: c.out("na_ec__b1.lam", dE(0.3)), lambda p, X, O: abs(X["종"]["na_ec"]["λ_안"]["v"] - LAM - 0.3) < 1e-6 and M.One(p, p.sp["na_ec"]).pick["m"]["b"]["id"] == "na_ec__b1")
    hit("λ_안 이 음수 → 점수를 내지 않는다", lambda c: c.out("na_ec__b1.lam", dE(-1.5)), lambda p, X, O: any("λ_안 이 양수가 아니다" in m for m in X["종"]["na_ec"]["모자람"]["점수"]) and V(X)[SQ] == "보류" and V(X)[E1Q] == "뒤가 높다")
    for name, job, F, w_ in (("사중 기저의 하트리–폭이 다른 상태", T + ".x4", lambda t: re.sub(r"(Total Energy\s+:\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.5:.14f}", t), "서로 다른 전자 상태"), ("삼중 기저끼리 다름", T + ".c3t", lambda t: re.sub(r"(Total Energy\s+:\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.001:.14f}", t), "서로 다른 전자 상태"), ("스핀 절이 없음", T + ".x3", lambda t: t.replace("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS", "x"), "스핀 절"), ("전자가 Na 에", T + ".c3", onna, "분자에 있지 않다")):
        hit(f"기준 계산 · {name} → 확인하지 못했다", lambda c: c.out(job, F), lambda p, X, O: G2(X)["v"] == {"b": True, "t": None} and any(w_ in y for y in X["대조"]["기준 계산"]["방법"]["v"]["까닭"]["t"]) and split(X, other))
    hit("기준 계산이 0.10 eV 넘게 어긋남 → 뺀다 · 순서를 말하지 않는다", lambda c: c.out(T + ".vg", dE(0.13)), lambda p, X, O: G2(X) == {"v": {"b": True, "t": False}, "m": {"b": True, "t": True}} and split(X, other) and any("어긋나 뺀다" in y for y in X["막는_까닭"][BQ]) and "살펴보는 데만" in X["방법의_자격"]["ωB97X-V"]["고비"] and "맞는다" in X["방법의_자격"]["ωB97X-V"]["닫힌 꼴"])
    hit("끊긴 꼴의 한 점이 없음 → 그 열만 비운다 (없는 것과 못 낸 것을 가른다)", lambda c: shutil.rmtree(c.where("na_ec__o1_e1.v")), lambda p, X, O: X["종"]["na_ec"]["끊긴_꼴"]["v"]["e1"]["에너지_eV"] is None and "모자라거나" in X["종"]["na_ec"]["끊긴_꼴의_형편"] and X0["종"]["na_ec"]["끊긴_꼴의_형편"] == "있다" and V(X) == V(X0))
    # 한 잡의 증거
    TH = "\nTHERMOCHEMISTRY AT 298.15K\nFinal Gibbs free energy         ...   -999.0 Eh\n"
    for name, job, F, st, w_ in (("SCF 가 덜 풀렸다는 꼬리표", ".v", lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+-?\d+\.\d+)", r"\1 (Wavefunction not fully converged!)", t), J.TECH, "덜 풀린"), ("열화학의 전자 에너지가 다름", ".g", lambda t: re.sub(r"(Electronic energy\s+\.\.\.\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.05:.8f}", t), J.BROKEN, "열화학의 전자 에너지"),
                                 ("끝 표시 뒤에 열화학 절이 또", ".g", lambda t: t + TH, J.BROKEN, "끝 표시 뒤"), ("찍힌 좌표가 준 좌표와 다름", ".v", move(3, (0.01, 0, 0)), J.BROKEN, "준 좌표와"), ("정류점의 줄이 없음", ".g", lambda t: t.replace("FINAL ENERGY EVALUATION AT THE STATIONARY POINT", "x"), J.BROKEN, "정류점의 에너지"),
                                 ("유전율의 둘째 값이 다름", ".v", lambda t: t.replace("SCF ITERATIONS", "Epsilon                                         ...      80.4000\nSCF ITERATIONS"), J.BROKEN, "유전율이"), ("온도가 다름", ".g", lambda t: t.replace("298.15K", "310.00K"), J.BROKEN, "온도"), ("낮은 진동의 셈이 다름", ".g", lambda t: re.sub(r"(Quasi RRHO\s+\.\.\.\s+)True", r"\1False", t), J.BROKEN, "온도나 낮은 진동"),
                                 ("용매 절이 없음", ".v", lambda t: t.replace("CPCM SOLVATION MODEL", "x"), J.BROKEN, "용매 절이 안"), ("유전율의 줄이 없음", ".v", lambda t: re.sub(r"Epsilon\s+\.\.\.\s+30\.0+", "x", t), J.BROKEN, "유전율이 출력에"),
                                 ("기체 계산에 용매가 들어감", ".vg", lambda t: t.replace("SCF ITERATIONS", "CPCM SOLVATION MODEL\nSCF ITERATIONS"), J.BROKEN, "용매가 들어갔다"), ("판이 다름", ".v", lambda t: t.replace("Version 6.1.1", "Version 6.0.0"), J.BROKEN, "ORCA 판이")):
        hit(f"증거 · {name}", lambda c: c.out(P1 + job, F), lambda p, X, O: (lambda r: r["상태"] == st and w_ in r["왜"][0])(p.job(x_(p, P1), job[1:])) and held(X))
    hit("증거 · 출력에 찍힌 원소가 바뀜", lambda c: c.out(P1 + ".v", lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n  )Na", r"\1K ", t)), lambda p, X, O: "그 종의 것이 아니다" in p.bad[P1 + ".v"] and held(X))
    hit("아직 도는 잡 (영수증이 '도는 중') 은 결과가 아니다 → 모자란 잡이다", lambda c: c.rec("na_ec__b1.m", state="running"), lambda p, X, O: X["모자란_잡"]["na_ec"] == ["na_ec__b1.m"] and p.bad == {} and held(X))
    swap = lambda t: "\n".join([*t.split("\n")[:2], *[re.sub(r"^Na\b", "Zz", re.sub(r"^O \b", "Na", ln, count=1)) for ln in t.split("\n")[2:]]]).replace("Zz", "O ")
    hit("증거 · 저장한 좌표의 원소 이름이 바뀜", lambda c: c.out(P1 + ".g", swap, which="_final.xyz"), lambda p, X, O: "저장된 좌표" in p.bad[P1 + ".g"] and held(X))
    hit("증거 · 영수증에 출력의 지문이 없음", lambda c: c.rec(P1 + ".v", out_sha256=None), lambda p, X, O: "지문이 없다" in p.bad[P1 + ".v"] and held(X))
    hit("증거 · 실행한 입력이 규칙의 것과 다름", lambda c: c.out(P1 + ".v", lambda t: t.replace("TightSCF", "LooseSCF"), which=".inp"), lambda p, X, O: "봉인한 것과 다르다" in p.bad[P1 + ".v"] and held(X))

    def twice(c):
        d = os.path.join(c.d, "v9"); j = "na_ec__b1.m10"; os.makedirs(d); shutil.copytree(c.where(j), os.path.join(d, j)); f = os.path.join(d, j, j + ".out"); c.put(f, dE(-0.6)(open(f).read())); r = json.load(open(os.path.join(d, j, "receipt.json"))); c.put(os.path.join(d, j, "receipt.json"), json.dumps({**r, "out_sha256": R.sha(f)})); c.E = [*c.E, (w.D, d)]
    hit("같은 잡의 결과 둘이 어긋남 → 어느 쪽도 쓰지 않는다", twice, lambda p, X, O: "서로 다르다" in p.bad["na_ec__b1.m10"] and held(X)); hit("폴더의 차례를 바꿔도 같다", lambda c: (twice(c), c.E.reverse()), lambda p, X, O: "서로 다르다" in p.bad["na_ec__b1.m10"] and held(X))

    def again(c):
        d = os.path.join(c.d, "v9"); j = "na_ec__b1.m10"; os.makedirs(d); shutil.copytree(c.where(j), os.path.join(d, j)); c.out(j, echo); c.E = [*c.E, (w.D, d)]
    hit("앞의 결과는 증거가 깨졌고 다시 낸 것이 온전하면 뒤의 것을 쓴다", again, lambda p, X, O: X["짝"] == X0["짝"])
    # 스핀
    for name, S_, w_ in (("Na 0.49 · 분자 0.51", {0: 0.49, 2: 0.51}, J.MOVED), ("부호가 반대라 지워지는 척 (Na −0.55 · C 1.55)", {0: -0.55, 2: 1.55}, J.MOVED), ("분자 0.7996", {0: 0.2004, 2: 0.7996}, J.MOVED), ("분자 0.8004", {0: 0.1996, 2: 0.8004}, J.GOOD)):
        hit(f"고비의 한 점 · {name}", lambda c: c.out(T + ".m65", spin(S_)), lambda p, X, O: p.job(x_(p, T), "m65")["상태"] == w_)
    hit("<S²> 가 1.65 → 사람이 본다 (빼지 않는다)", lambda c: c.out(T + ".v", lambda t: t.replace("0.753000", "1.650000")), lambda p, X, O: "스핀이 섞였다" in p.bad[T + ".v"] and low(X, "na_ec") is None and split(X))
    hit("<S²> 의 줄이 없으면 그 수를 센다", lambda c: c.out(T + ".v", lambda t: t.replace("Expectation value of <S**2>", "x")), lambda p, X, O: X["<S²>_을_못_본_잡"] == 1 and X["짝"] == X0["짝"])
    # 못 찾은 것 · 못 낸 것 — 뒤집힐 수 있는 말만 막는다
    flat = lambda t: t.replace("    -420.00 cm", "      45.00 cm")
    hit("EC 의 쉬운 결합을 못 찾음 (고비가 아니었다) → EC 가 높다 · 낮다고 할 말만 보류", lambda c: c.out(T + ".t", flat), lambda p, X, O: X["종"]["na_ec"]["결합"] == {"찾음": ["e1"], "못_찾음": ["c1"]} and any("못 찾은 결합 (c1)" in y for y in X["종"]["na_ec"]["남아_있을_수_있는_것"]["t"]))
    hit("⛔ Li⁺ 의 대조에서 EC 의 쉬운 결합을 못 찾음 → 넘기지 않는다", lambda c: c.out("li_ec__t2_c1.t", flat), lambda p, X, O: X["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"] is None and held(X))
    hit("Li⁺ 의 대조에 안 쓰는 ε 65 한 점이 깨짐 → Na⁺ 의 짝은 그대로다", lambda c: c.out("li_fec__b1.v65", lambda t: t + t), lambda p, X, O: X["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"] is True and V(X) == V(X0) and held(X, "li_ec ↔ li_fec"))
    hit("기준 분자의 시작 하나가 실패 → 그 분자를 확인하지 못했다", lambda c: c.fail("g0_fec__ze1.z"), lambda p, X, O: X["대조"]["기준 분자"]["ok"] is None and "fec" in X["대조"]["기준 분자"]["말"] and held(X))
    hit("기준 분자의 용매가 물 → 확인하지 못했다", lambda c: c.out("g0_fec__z1.z", lambda t: t.replace("ACETONE\nSMD", "WATER\nSMD")), lambda p, X, O: "아세톤" in p.bad["g0_fec__z1.z"] and X["대조"]["기준 분자"]["ok"] is None)
    hit("EMC 의 닫힌 꼴 시작 하나가 SCF 실패 → EMC 가 낮다는 전위의 말과 EMC 가 높다는 장벽의 말이 갈린다", lambda c: c.fail("na_emc__b2.g"), lambda p, X, O: V(X, other) == {E1Q: "보류", BQ: "앞이 낮다", SQ: "보류"} and V(X) == V(X0) and any("더 낮은 닫힌 꼴" in y for y in X["짝"][other][E1Q]["까닭"]))
    hit("EMC 의 고비 시작 하나가 안 끝남 → EMC 의 장벽이 높다는 말만 보류", lambda c: c.fail("na_emc__t1_e1.t", "The optimization did not converge", "noopt"), lambda p, X, O: V(X, other)[E1Q] == "앞이 높다" and V(X, other)[BQ] == "보류")
    t2 = "na_fec__t2_c1.t"; two = lambda t: re.sub(r"^(\s+7:\s+)\d+\.\d+( cm)", r"\1-150.00\2", t, count=1, flags=re.M)
    hit("허수가 둘인 고비 (러너가 좌표를 안 남김) → 탈락이지 못 낸 것이 아니다", lambda c: (c.out(t2, two), os.unlink(os.path.join(c.where(t2), t2 + "_final.xyz")), c.rec(t2, state="failed", code="state")), lambda p, X, O: X["구조마다"]["na_fec"]["na_fec__t2_c1"]["상태"] == J.OUT and X["짝"] == X0["짝"])
    hit("허수가 −60 cm⁻¹ 하나뿐인 고비 → 고비로 치지 않는다 (−100 보다 작아야 한다)", lambda c: c.out(t2, lambda t: t.replace("-420.00 cm", " -60.00 cm")), lambda p, X, O: X["구조마다"]["na_fec"]["na_fec__t2_c1"]["상태"] == J.OUT and X["짝"] == X0["짝"])
    hit("푼 고비에서 전자가 Na 에 앉음 → 탈락", lambda c: c.out(t2, onna), lambda p, X, O: X["구조마다"]["na_fec"]["na_fec__t2_c1"]["상태"] == J.OUT and "분자에 있지 않다" in X["구조마다"]["na_fec"]["na_fec__t2_c1"]["까닭"])
    hit("자격이 있는 고비인데 저장한 좌표가 없음 → 증거가 깨졌다 (조용히 출력의 것을 쓰지 않는다)", lambda c: os.unlink(os.path.join(c.where(t2), t2 + "_final.xyz")), lambda p, X, O: "좌표 파일이 없다" in p.bad[t2] and any("t2_c1" in y for y in X["종"]["na_fec"]["남아_있을_수_있는_것"]["t"]))
    hit("구조 하나가 아직 안 끝남 → 그 분자는 다 보류이고 목록도 짓지 않는다", lambda c: shutil.rmtree(c.where("na_emc__o1_e1.g")), lambda p, X, O: held(X, other) and M.plan(p)[1] == ["na_emc"] and refuse(lambda: M.build(p, None), "덜 끝난 종"))
    # 이어받은 궤도
    carried(w)
    A, B = "na_ec__b1.vr_a", "na_ec__b1.vr"
    for name, do, w_ in (("앞 계산의 전자가 Na 에", lambda c: c.out(A, onna), "앞 계산을 못 쓴다"), ("앞 계산의 입력 되울림이 다름", lambda c: c.out(A, echo), "앞 계산을 못 쓴다"), ("앞 계산의 에너지가 다름", lambda c: c.out(A, dE(-0.3)), "전자 상태가 아니다"), ("궤도 파일의 지문이 다름", lambda c: c.rec(B, 앞_gbw_sha256="0" * 64), "앞 계산의 것인지"), ("이어받은 자취가 없음", lambda c: c.out(B, lambda t: t.replace("INITIAL GUESS: MOREAD", "INITIAL GUESS: MODEL POTENTIAL")), "자취가 출력에 없다")):
        def go(c, do=do):
            f = lambda k: os.path.join(c.d, os.path.basename(k)); c.P = [(w.S1, f(w.P3[0][1])), c.P[1]]; c.E = [*c.E, (w.D2, f(w.V3))]; c.K = [w.P3[0][1], w.W2, *w.parts, w.V3]; do(c)
        hit(f"이어받은 궤도 · {name} → 쓰지 않는다", go, lambda p, X, O: w_ in p.bad[B] and held(X), (w.P3[0][1], w.V3))


def listing(w):
    T, S1, S2 = w.T, w.S1, w.S2; D = os.path.join(T, "list")
    if not os.path.isdir(D):
        W1, W2 = os.path.join(T, "w1"), os.path.join(T, "w2"); quiet(lambda: w.run(S1, W1), T); quiet(lambda: w.run(S2, W2), T); M.build(M.Pool([(S1, W1), (S2, W2)]), D)
    d, h = L.check(D); J = d["jobs"]; calls = lambda: open(w.log).read().split()
    chk(L.split(J, None) == J and [j["name"] for i in (1, 2, 3) for j in L.split(J, f"{i}/3")] != [] and sorted(j["name"] for i in (1, 2, 3) for j in L.split(J, f"{i}/3")) == sorted(j["name"] for j in J) and refuse(lambda: L.split(J, "4/3"), "몫") and refuse(lambda: L.split(J, "x"), "몫"), "몫: 겹치지 않고 빠지지 않는다 · 엉뚱한 몫은 거부")
    B = os.path.join(T, "bad"); fresh = lambda: (shutil.rmtree(B, ignore_errors=True), shutil.copytree(D, B)); p = os.path.join(B, "inputs", J[0]["name"] + ".inp")
    fresh(); t = open(p).read(); open(p, "w").write(t + "# x\n"); a = refuse(lambda: L.check(B), "바뀌었다"); fresh(); open(os.path.join(B, "inputs", "x.inp"), "w").write("x"); b = refuse(lambda: L.check(B), "목록과 파일이 다르다"); fresh(); y = json.load(open(os.path.join(B, "LIST.json"), encoding="utf-8")); y["jobs"].pop(); R.dump(os.path.join(B, "LIST.json"), y)
    s = open(os.path.join(B, "SHA256SUMS")).read(); open(os.path.join(B, "SHA256SUMS"), "w").write(re.sub(r"^\w{64}(?=  LIST\.json)", R.sha(os.path.join(B, "LIST.json")), s)); c = refuse(lambda: L.check(B), "안 맞는다"); chk(a and b and c, "⛔음성: 입력이 바뀌거나 파일이 끼거나 목록에서 잡이 빠지면 거부한다")
    for am, m in (("proposed", "승인 전이면"), (None, "원장에 없으면")):
        w.led(am); chk(refuse(lambda: w.list(D, os.path.join(T, "q0")), "개정 1 이 아직"), f"⛔음성: 개정 1 이 {m} 시작하지 않는다")
    w.led(); small = os.path.join(T, "small"); os.makedirs(os.path.join(small, "inputs")); K = [j for j in J if j["lev"] in ("m10", "fp")][:6]; [shutil.copy(os.path.join(D, "inputs", j["name"] + ".inp"), os.path.join(small, "inputs")) for j in K]; R.dump(os.path.join(small, "LIST.json"), {**d, "jobs": K})
    F = ["LIST.json"] + sorted("inputs/" + f for f in os.listdir(os.path.join(small, "inputs"))); open(os.path.join(small, "SHA256SUMS"), "w").write("".join(f"{R.sha(os.path.join(small, f))}  {f}\n" for f in F)); n = [j["name"] for j in K if j["lev"] == "m10"]
    W = os.path.join(T, "q1"); k0 = len(calls()); rc, s = quiet(lambda: w.list(small, W), T); new = calls()[k0:]; st = L.status(small, W); chk(rc == 0 and new[:2] == [f"probe.{K[0]['lev']}", f"probe.{next(j['lev'] for j in K if j['lev'] != K[0]['lev'])}"] and [x for x in new if not x.startswith("probe")] == [j["name"] for j in K] and "잡       6/6 끝" in st and "러너     끝" in st and "[끝] M06-2X · ε 10" in st, "차례: 이 몫에 든 수준만 프로브로 보고 목록의 차례대로 돈다 · 감시 화면")
    k0 = len(calls()); rc, _ = quiet(lambda: w.list(small, W), T); chk(rc == 0 and len(calls()) == k0, "다 끝난 뒤 다시 붙이면 아무것도 안 돈다"); chk(refuse(lambda: w.list(small, W, "1/2"), "다른 몫"), "⛔음성: 같은 폴더에 다른 몫을 섞지 않는다")
    w.save(**{"probe.m10": {"모드": "syntax"}}); W = os.path.join(T, "q2"); rc, _ = quiet(lambda: w.list(small, W), T); chk(rc == 4 and "프로브 probe.m10" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read() and not any(x.startswith("na_") for x in os.listdir(W)), "⛔음성: ORCA 가 낱말을 못 받으면 첫 프로브에서 멈춘다")
    w.save(**{n[1]: {"모드": "mpi"}}); W = os.path.join(T, "q3"); rc, s = quiet(lambda: w.list(small, W), T); a = rc == 4 and "MPI" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read(); w.save(); k0 = len(calls()); rc2, _ = quiet(lambda: w.list(small, W), T); b = rc2 == 4 or len(calls()) > k0; k1 = len(calls()); rc3, _ = quiet(lambda: w.list(small, W, retry=True), T); chk(a and b and rc3 == 0 and os.path.exists(os.path.join(W, "END.txt")), "기계 탓이면 멈추고, --retry 면 그 잡부터 끝까지 간다")
    w.save(**{n[0]: {"모드": "scf"}, n[2]: {"모드": "abort"}}); W = os.path.join(T, "q4"); rc, s = quiet(lambda: w.list(small, W), T); e = open(os.path.join(W, "END.txt"), encoding="utf-8").read(); chk(rc == 0 and "못 낸 것 2" in e and n[0] in e and n[2] in e and "못 낸 것 2" in L.status(small, W), "못 낸 계산 하나는 두고 나머지를 끝까지 돈다 · 이름을 남긴다")
    k0 = len(calls()); w.save(); rc, _ = quiet(lambda: w.list(small, W), T); a = len(calls()) == k0; rc, _ = quiet(lambda: w.list(small, W, retry=True), T); e = open(os.path.join(W, "END.txt"), encoding="utf-8").read(); chk(a and calls()[k0:] == [n[2]] and "못 낸 것 1" in e and n[0] in e, "그냥 다시 붙이면 안 돌고, --retry 면 ORCA 가 꺼진 것만 다시 돈다 (안 풀리는 것은 다시 해도 같다)")
    two = [j["name"] for j in K][:2]; w.save(**{x: {"모드": "abort"} for x in two}); W = os.path.join(T, "q5"); rc, _ = quiet(lambda: w.list(small, W), T); chk(rc == 4 and "잇달아 둘" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read() and not os.path.isdir(os.path.join(W, K[2]["name"])), "⛔음성: ORCA 가 잇달아 둘에서 꺼지면 멈춘다")
    f = next(j["name"] for j in K if j["lev"] == "fp"); w.save(**{f: {"모드": "noopt"}}); W = os.path.join(T, "q6"); rc, s = quiet(lambda: w.list(small, W), T); e = open(os.path.join(W, "END.txt"), encoding="utf-8").read(); chk(rc == 0 and "못 낸 것 1" in e and f in e, "고비를 민 것이 이완의 상한에서 멈추면 못 낸 것으로 적고 나머지를 잇는다 (어디로 가다 만 구조는 증거가 아니다)"); w.save()
    w.save(**{n[0]: {"모드": "noend"}}); W = os.path.join(T, "q10"); rc, s = quiet(lambda: w.list(small, W), T); chk(rc == 4 and "FINAL SINGLE POINT ENERGY" in s and not re.search(r"-?\d+\.\d{3,}", s), "⛔음성: 실패한 출력의 꼬리를 보여 줄 때 에너지를 가린다"); w.save()
    w.save(**{n[0]: {"모드": "nospin"}}); W = os.path.join(T, "q12"); rc, s = quiet(lambda: w.list(small, W), T); chk(rc == 4 and "스핀 절" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read(), "⛔음성: 스핀 절이 없는 출력이면 멈춘다"); w.save()
    w.save(**{n[0]: {"모드": "eps"}}); W = os.path.join(T, "q11"); rc, s = quiet(lambda: w.list(small, W), T); chk(rc == 4 and "유전율이" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read(), "⛔음성: 판독기와 같은 자로 증거를 본다 — 유전율이 안 먹었으면 멈춘다"); w.save()
    os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=9.0,mem=60000,disk=100"; rc, s = quiet(lambda: w.list(small, os.path.join(T, "q7")), T); os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=60000,disk=100"; chk(rc == 3 and "바쁘다" in s, "기계가 바쁘면 시작하지 않는다")
    w.save(**{f"probe.{K[0]['lev']}": {"모드": "slow"}}); W = os.path.join(T, "q8"); rc, s = quiet(lambda: w.list(small, W, cap=1e-5), T); w.save(); chk(rc == 5 and "시간 상한" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read() and not any(x.startswith("na_") for x in os.listdir(W)), "시간 상한에 닿으면 멈춘다 (프로브의 시간도 센다)")
    E = {"SLURM_JOB_ID": "7", "SLURM_JOB_NUM_NODES": "1", "SLURM_NTASKS": "5", "SLURM_MEM_PER_NODE": "40960"}; old = {k: os.environ.get(k) for k in (*E, "LD_LIBRARY_PATH")}; os.environ.update(E); keep = Z.host_facts, Z.rank_budget
    try:
        W = os.path.join(T, "q9"); rc, s = quiet(lambda: L.main(["slurm", "--mpi", os.path.join(T, "inst", "ompi"), "--", "run", small, "--work", W, "--orca", w.orca]), T); r = json.load(open(os.path.join(W, K[0]["name"], "receipt.json"), encoding="utf-8")) if rc == 0 else {}; os.environ.pop("SLURM_NTASKS"); rc2, s2 = quiet(lambda: L.main(["slurm", "--mpi", os.path.join(T, "inst", "ompi"), "--", "run", small, "--work", W, "--orca", w.orca]), T); chk(rc == 0 and r.get("np") == 5 and rc2 == 2 and "--ntasks" in s2, "학교 클러스터: 그 잡이 받은 몫 (랭크 다섯) 으로 돈다 · ⛔음성: 몫을 모르면 거부")
    finally:
        Z.host_facts, Z.rank_budget = keep; [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in old.items()]



def main(what=None):
    import signal
    what = what or [a for a in sys.argv[1:] if a in ("read", "hurt", "list")] or ["read", "hurt", "list"]; T = tempfile.mkdtemp(prefix="sib_read_e2e_"); keep, led, sig = dict(os.environ), Z.LEDGER, signal.getsignal(signal.SIGTERM); w = None
    try:
        w = World(T)
        for k, f in (("read", reading), ("hurt", hurting), ("list", listing)):
            if k in what:
                f(w)
    finally:
        Z.LEDGER = led; os.environ.clear(); os.environ.update(keep); shutil.rmtree(T, ignore_errors=True); signal.signal(signal.SIGTERM, sig)
    print(f"통과 {OK} · 실패 {BAD}"); return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
