#!/usr/bin/env python3
"""test_red_read.py — SIB 환원 차례의 새 판독 (red_read.py) 과 목록 러너 (red_list.py) 를 가짜 결과로 처음부터 끝까지 돌려 본다.

  python3 tools/sib/test_red_read.py [read] [list]      (안 적으면 둘 다)

가짜 1 단계 → 가짜 보충 세트 → 모자란 것의 목록 → 목록 러너 → 판독. 에너지 · 스핀 · 진동은 fake_red.py 가 지어낸다. 규칙의 셈만 보는 시험은 red_read.py --selftest 에 있다.
⛔ 못 하는 것: 진짜 ORCA 가 (T1) · MORead · 짧은 이완의 낱말을 받는지는 모른다 (목록 러너의 프로브가 기계에서 본다).
"""
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_orca as R  # noqa: E402
import red_read as M  # noqa: E402
import red_list as L  # noqa: E402

Z, EV, Refuse = R.Z, R.EV, R.Refuse
SETS = os.path.join(R.REPO, "db", "inputs"); BASE0, MORE0 = os.path.join(SETS, "sib_reduction_2026_12_30"), os.path.join(SETS, "sib_reduction_more_2026_12_31")
OK = BAD = 0
E1 = {"na_ec": -0.30, "na_fec": 0.02, "na_emc": -0.36, "li_ec": -0.20, "li_fec": 0.20}      # 지어낸 전위 (V)
BAR = {"na_ec": (0.45, 0.62), "na_fec": (0.50, 0.55), "na_emc": (0.70, 0.75), "li_ec": (0.4, 0.6), "li_fec": (0.4, 0.6)}      # 지어낸 장벽 (c · e) — 열 보정을 빼고
LAM = 0.9


def chk(c, m):
    global OK, BAD
    print(("  ⭕ " if c else "  ⛔ ") + m); OK, BAD = (OK + 1, BAD) if c else (OK, BAD + 1)


def refuse(f, w=""):
    try:
        f(); return False
    except Refuse as e:
        return w in str(e)


def quiet(f, T):
    so, p = sys.stdout, os.path.join(T, "screen.txt")
    try:
        with open(p, "w", encoding="utf-8") as sys.stdout:
            r = f()
    finally:
        sys.stdout = so
    return r, open(p, encoding="utf-8").read()


def shape(k, ion):
    a = M.tied("b" if k == "oc" else k)
    if k == "oc":                                              # 카보닐 쪽 결합 (C2–O3) 이 끊긴 꼴 — C=O 를 O3 에서 0.7 Å 떼어 놓는다
        u = [a[2][1][q] - a[3][1][q] for q in range(3)]; d = math.hypot(*u); a = [(e, [p[q] + 0.7 * u[q] / d for q in range(3)] if i in (0, 1, 2) else p) for i, (e, p) in enumerate(a)]
    if ion == "Li":
        o, c = a[1][1], a[2][1]; d = math.dist(o, c); a[0] = ("Li", [o[q] + 1.9 * (o[q] - c[q]) / d for q in range(3)])
    return a


def put_set(d, sp, st):
    os.makedirs(os.path.join(d, "starts"))
    for x, a in st:
        open(os.path.join(d, "starts", x["id"] + ".xyz"), "w", encoding="ascii", newline="\n").write(R.xyz_text(a, x["id"]))
    R.dump(os.path.join(d, "SET.json"), {"schema": "sib_red_set/v1", "단계": 1, "rule": R.RULE, "species": sp, "starts": [x for x, _ in st]}); return R.seal(d)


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
        self.S1 = os.path.join(T, "set1"); put_set(self.S1, sp, st); sp, st = [S0["g0r_dfdmc"], S0["g0r_tfdmc"]], []
        for n in ("g0r_dfdmc", "g0r_tfdmc"):
            self.zs(st, n, MORE0)
        for n, i, k, bond, h in (("na_fec", "nt1_c1", "t", "c1", -(E1["na_fec"] + 1.73) + 0.40), ("na_emc", "nb1", "b", None, -(E1["na_emc"] + 1.73) - 0.03)):      # 1 단계보다 낮은 고비 하나 · 닫힌 꼴 하나
            sp.append(tab(n, cc=False)); self.one(st, n, i, k, bond, h)
        for n in ("na_ec", "na_fec"):
            sp.append(tab(n + "_a", core=False, cc=False)); self.one(st, n + "_a", "a1", "a", None, -1.9)
        self.S2 = os.path.join(T, "set2"); put_set(self.S2, sp, st); self.save()

    def led(self, amend="active"):
        R.dump(Z.LEDGER, {"decisions": [{"id": R.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": R.sha(R.CARD)}] + ([{"id": M.AMEND, "decision_state": amend, "ratification": {"state": "ratified"}}] if amend else [])})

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


def reading(w):
    T, S1, S2 = w.T, w.S1, w.S2; W1, W2 = os.path.join(T, "w1"), os.path.join(T, "w2"); (a, _), (b, _) = quiet(lambda: w.run(S1, W1), T), quiet(lambda: w.run(S2, W2), T); P0 = [(S1, W1), (S2, W2)]
    pool = M.Pool(P0); chk(a == b == 0 and "g0_dfdmc" not in pool.sp and len(pool.sp) == 11 and pool.bad == {}, "가짜 1 단계와 보충 세트를 읽어 한데 모은다 · 다른 이성질체로 만든 기준 분자는 뺀다")
    T_ = pool.table(pool.sp["na_fec"]); chk([x[1] for x in T_["t:c1"]] == ["na_fec__nt1_c1", "na_fec__t2_c1"] and pool.table(pool.sp["na_emc"])["b"][0][1] == "na_emc__nb1", "모으기: 두 세트의 구조를 한 줄로 세운다 (보충 세트의 것이 더 낮으면 그것이 앞에 온다)")
    need = {n: {(x["id"].split("__")[1], lv) for x, lv in pool.need(s)} for n, s in pool.sp.items()}
    chk(need["na_ec"] == {(i, lv) for i in ("p1", "b1", "t1_e1", "t2_c1") for lv in ("m10", "m65")} | {("t2_c1", "fp"), ("t2_c1", "fm")} | {(i, "c3t") for i in ("p1", "b1", "t2_c1")}, "모자란 것: M06-2X 의 유전율 둘 · 가장 낮은 고비를 양쪽으로 민 것 · (T1) — 있는 것은 다시 내지 않는다")
    chk({("nt1_c1", lv) for lv in (*M.PUSH, *M.REF)} <= need["na_fec"] and {("nb1", lv) for lv in M.REF} <= need["na_emc"] and ("t1_e1", "c3t") not in need["na_fec"] and need["g0r_dfdmc"] == set(), "모자란 것: 기준 계산과 밀기는 두 세트를 통틀어 가장 낮은 구조에만")
    X = M.analyse(pool); chk(all(v[q]["판정"] == "보류" for v in X["짝"].values() for q in v) and X["대조"]["기준 분자"]["ok"], "목록을 돌리기 전에는 어떤 짝도 앞뒤를 내지 않는다 (기준 분자 넷은 맞는다)")
    D = os.path.join(T, "list"); J = M.build(pool, D); d, h = L.check(D); chk(len(d["jobs"]) == len(J) == sum(len(v) for v in need.values()) and refuse(lambda: M.build(pool, D), "이미 있다"), f"목록을 짓고 봉인한다 (잡 {len(J)}) · 있는 폴더에는 안 쓴다")
    big = [j["lev"] in M.REF for j in d["jobs"]]; chk(big == sorted(big) and not re.search(r"-\d{2,}\.\d{4,}", json.dumps(d)), "목록: 기준 계산은 맨 뒤 · 에너지를 적지 않는다")
    V1, V2 = os.path.join(T, "v1"), os.path.join(T, "v2"); a, b = quiet(lambda: w.list(D, V1, "1/2"), T)[0], quiet(lambda: w.list(D, V2, "2/2"), T)[0]; p1, p2 = (L.split(d["jobs"], f"{i}/2") for i in (1, 2)); chk(a == b == 0 and len(p1) + len(p2) == len(d["jobs"]) and not {j["name"] for j in p1} & {j["name"] for j in p2} and abs(sum(map(L.cost, p1)) - sum(map(L.cost, p2))) < 0.25 * sum(map(L.cost, p1)), f"목록 러너: 두 몫으로 나눠 끝까지 돈다 (잡 {len(p1)} + {len(p2)})")
    half = M.Pool(P0, [V1]); chk(any(half.need(s) for s in half.sp.values()) and all(v["점수"]["판정"] == "보류" for v in M.analyse(half)["짝"].values()), "⛔음성: 목록의 반만 있으면 아직 모자라고 보류다")
    pool = M.Pool(P0, [V1, V2]); left = [f"{x['id']}.{lv}" for s in pool.sp.values() for x, lv in pool.need(s)]; X = M.analyse(pool); N = X["종"]; dG = lambda n, i: next(d["dG"] for v in X["표"][n].values() for d in v if d["id"] == f"{n}__{i}") * EV
    chk(left == [] and pool.bad == {} and all(v["모자람"] == [] for v in N.values()) and X["막는_까닭"] == [], "다 모으면 모자란 것이 없다")
    want = {n: E1[n] + (0.03 if n == "na_emc" else 0.0) - (dG(n, "nb1" if n == "na_emc" else "b1") - dG(n, "p1")) for n in E1}; chk(all(abs(v - want[n]) < 1e-6 for n in E1 for v in N[n]["E1"].values()) and all(abs(N[n]["λ_안"] - LAM) < 1e-6 or n == "na_emc" for n in E1), "숫자: 지어 넣은 전위와 λ 가 여섯 조합 모두에서 그대로 나온다 (열 보정을 더해)")
    b_ = -(E1["na_fec"] + 1.73); chk(abs(N["na_fec"]["B"]["v 30"]["c1"] - (0.40 + dG("na_fec", "nt1_c1") - dG("na_fec", "b1"))) < 1e-6 and N["na_fec"]["결합"]["못_찾음"] == [] and b_ < 0, "숫자: 장벽은 보충 세트의 더 낮은 고비에서 온다")
    q = X["짝"]["na_ec ↔ na_fec"]; chk(q["전자를_받는_전위"]["판정"] == "뒤가 높다" and q["끊기는_장벽"]["판정"] == "가르지 못한다" and X["짝"]["na_ec ↔ na_emc"]["끊기는_장벽"]["판정"] == "앞이 낮다" and X["짝"]["li_ec ↔ li_fec"]["점수"]["판정"] == "뒤가 높다", "판정: 끝까지 간다")
    s = "\n".join(M.words(X)); chk("Na⁺ 하나에 붙은 분자끼리 견주면 FEC 가 EC 보다 전자를 받는 전위가 높다" in s and "먼저" not in s.replace("먼저다", "").replace("먼저가", "") and "전해질" not in s and not re.search(r"\d\.\d{2,}", s.replace("0.15", "").replace("0.10", "")), "화면: 개정 1 의 말만 나오고 숫자는 안 나온다")
    k = X["전자가_Na_에_앉은_꼴 (곁)"]; chk(set(k) == {"na_ec", "na_fec"} and abs(k["na_ec"]["받는_전위"] - (1.9 - 1.73 - (dG("na_ec_a", "a1") - dG("na_ec", "p1")))) < 1e-6 and k["na_fec"]["고비"] == "c1", "곁: 전자가 Na 에 앉은 꼴의 전위와 고비까지의 높이")
    json.dumps(X, ensure_ascii=False); chk(len(X["봉인"]) == 2 and set(X["도구"]) == {"red_read.py", "red_orca.py"}, "기록: 봉인 둘과 도구의 지문을 남긴다")
    # 화면 명령
    E = dict(os.environ); import subprocess
    cmd = lambda *a: subprocess.run([sys.executable, "-B", os.path.join(HERE, "red_read.py"), *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=E); A = [f"{x}={y}" for x, y in P0]; j = os.path.join(T, "x.json")
    r = cmd("read", *A, "--extra", V1, V2, "--json", j); r2 = cmd("need", *A); r3 = cmd("read", *A); chk(r.returncode == 0 and json.load(open(j, encoding="utf-8"))["짝"] == json.loads(json.dumps(X["짝"])) and "모자란 잡 " in r2.stdout and "CCSD(T1)" in r2.stdout and r3.returncode == 2 and "--json" in r3.stdout, "명령: read · need · ⛔음성: 숫자를 쓸 곳이 없으면 거부")
    chk(refuse(lambda: M.Pool([P0[0], P0[0]]), "같은 이름"), "⛔음성: 같은 세트를 두 번 주면 거부한다")
    S3 = os.path.join(T, "set3"); shutil.copytree(S2, S3); y = json.load(open(os.path.join(S3, "SET.json"), encoding="utf-8")); next(s for s in y["species"] if s["name"] == "na_fec")["bonds"]["c1"][2] = 1.40; R.dump(os.path.join(S3, "SET.json"), y); R.seal(S3); chk(refuse(lambda: M.Pool([P0[0], (S3, W2)]), "표가 다르다"), "⛔음성: 두 세트에서 같은 종의 표가 다르면 거부한다")

    # 증거를 하나씩 망가뜨린다 — 영수증의 지문도 지워서, 지문 말고 읽는 규칙이 잡는지 본다
    def hurt(folder, job, f, which=".out", then=None):
        p = os.path.join(folder, job, job + which); keep = {q: open(q, encoding="utf-8").read() for q in (p, os.path.join(folder, job, "receipt.json"))}; new = f(keep[p]); assert new != keep[p], job
        open(p, "w", encoding="utf-8").write(new); r = json.loads(keep[os.path.join(folder, job, "receipt.json")]); r.pop("out_sha256"); R.dump(os.path.join(folder, job, "receipt.json"), r)
        try:
            q = M.Pool(P0, [V1, V2]); i, lv = job.rsplit(".", 1); x = next(x for v in q.starts.values() for x in v if x["id"] == i); r = q.row(x, lv); return r, q.bad.get(job, ""), then(q) if then else q
        finally:
            for u, t in keep.items():
                open(u, "w", encoding="utf-8").write(t)
    where = lambda n: V1 if os.path.isdir(os.path.join(V1, n)) else V2
    r, w_, q = hurt(W1, "na_ec__b1.g", lambda t: re.sub(r"^(Na\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 4:.8f}", t, count=1, flags=re.M), "_final.xyz", lambda q: q.need(q.sp["na_ec"]) == ["구조"] and refuse(lambda: M.build(q, None), "덜 끝난 종")); chk(r is None and "좌표가 출력의 마지막 구조와 다르다" in w_ and q, "⛔음성: 끝난 뒤 좌표 파일이 바뀌면 그 구조는 안 끝난 것이다 (목록도 안 짓는다)")
    r, w_, _ = hurt(W1, "na_ec__b1.v", lambda t: re.sub(r"\n  Epsilon   .*", "", t)); chk(r is None and "유전율이 출력에 안 보인다" in w_, "⛔음성: 유전율의 줄이 없으면 안 쓴다")
    r, w_, _ = hurt(W1, "g0_fec__z1.z", lambda t: t.replace("CPCM SOLVATION MODEL", "X")); chk(r is None and "용매" in w_, "⛔음성: 기준 분자의 용매 증거가 없으면 안 쓴다")
    r, w_, _ = hurt(W1, "na_ec__p1.g", lambda t: t.replace("298.15K", "310.00K").replace("298.15 K", "310.00 K")); chk(r is None and "온도" in w_, "⛔음성: 다른 온도의 열 보정은 안 쓴다")
    r, w_, _ = hurt(W1, "na_ec__p1.g", lambda t: re.sub(r"(Quasi RRHO\s+\.\.\.\s+)True", r"\1False", t)); chk(r is None and "낮은 진동" in w_, "⛔음성: 낮은 진동의 셈이 다르면 안 쓴다")
    r, w_, _ = hurt(W1, "na_ec__b1.v", lambda t: t + t.replace("****ORCA TERMINATED NORMALLY****", "")); chk(r is None and "실행이 둘" in w_, "⛔음성: 끝난 출력 뒤에 다른 실행이 붙어 있으면 안 쓴다")
    r, w_, _ = hurt(W1, "na_ec__b1.v", lambda t: t.replace("> ! UKS wB97X-V", "> ! UKS PBE0")); chk(r is None and "되울린 입력" in w_, "⛔음성: 출력이 되울린 입력이 실행한 입력과 다르면 안 쓴다")
    n = "na_ec__b1.m10"; r, w_, _ = hurt(where(n), n, lambda t: t.replace("10.0000", "65.0000")); chk(r is None and "유전율" in w_, "⛔음성: 목록의 한 점도 같은 자로 본다 (유전율)")
    n = "na_ec__t2_c1.fm"; closed = open(os.path.join(where("na_ec__t2_c1.fp"), "na_ec__t2_c1.fp", "na_ec__t2_c1.fp.out"), encoding="utf-8").read()
    r, w_, q = hurt(where(n), n, lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n).*?\n\n", lambda m: m[1] + re.search(r"CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n(.*?)\n\n", closed, re.S)[1] + "\n\n", t, flags=re.S))
    x = next(x for x in q.starts["na_ec"] if x["id"] == "na_ec__t2_c1"); chk(r["끝"].startswith("o:") and q.linked(x, "t:c1") is False and "t:c1" not in q.table(q.sp["na_ec"]) and ("na_ec__t1_e1", "fp") in {(y["id"], lv) for y, lv in q.need(q.sp["na_ec"])}, "⛔음성: 양쪽으로 밀었는데 둘 다 끊긴 꼴로 가면 그 고비를 빼고, 다음으로 낮은 고비를 밀라고 한다")
    # 온전한 기저에서 전자가 옮겨 앉은 것 → 궤도를 이어받아 다시
    W3 = os.path.join(T, "w3"); shutil.copytree(W1, W3); shutil.rmtree(os.path.join(W3, "na_ec__b1.vf")); w.save(**{"na_ec__b1.vf": {"스핀": [1.0] + [0.0] * 10, "E": -2.5 / EV}}); quiet(lambda: w.run(S1, W3), T); w.save(); P3 = [(S1, W3), P0[1]]; q = M.Pool(P3, [V1, V2]); miss = {(x["id"], lv) for x, lv in q.need(q.sp["na_ec"])}
    chk(miss == {("na_ec__b1", "vr")} and "바깥 함수의 몫을 못 쟀다 (b)" in M.analyse(q)["종"]["na_ec"]["모자람"], "온전한 기저에서 전자가 Na 로 옮겨 앉으면 빠뜨리지 않고, 궤도를 이어받아 다시 내라고 한다")
    D2 = os.path.join(T, "list2"); M.build(q, D2); V3 = os.path.join(T, "v3"); rc = quiet(lambda: w.list(D2, V3), T)[0]; q = M.Pool(P3, [V1, V2, V3]); X3 = M.analyse(q); chk(rc == 0 and sorted(n for n in os.listdir(V3) if n.startswith("na_")) == ["na_ec__b1.vr", "na_ec__b1.vr_a"] and not any(f.endswith(".gbw") for f in os.listdir(os.path.join(V3, "na_ec__b1.vr_a"))) and X3["종"]["na_ec"]["모자람"] == [] and X3["짝"] == X["짝"], "이어받은 한 점: 앞 계산을 먼저 돌고 궤도를 물려준 뒤 지운다 · 읽으면 판정이 그대로 선다")
    f = os.path.join(V3, "na_ec__b1.vr_a", "na_ec__b1.vr_a.out"); t = open(f, encoding="utf-8").read(); open(f, "w", encoding="utf-8").write(re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.01:.12f}", t)); q = M.Pool(P3, [V1, V2, V3]); x = next(x for x in q.starts["na_ec"] if x["id"] == "na_ec__b1"); chk(q.row(x, "vr") is None and "전자 상태가 아니다" in q.bad["na_ec__b1.vr"], "⛔음성: 물려준 궤도가 속껍질 기저의 상태가 아니면 안 쓴다"); open(f, "w", encoding="utf-8").write(t)
    # 새 후보에 한 점이 없으면 (자격이 없던 것이 빠져 차례가 바뀌면) 후보마다 다 붙인다
    W4 = os.path.join(T, "w4"); shutil.copytree(W1, W4); [shutil.rmtree(os.path.join(W4, n)) for n in os.listdir(W4) if n.startswith("na_ec__b1.") and not n.endswith(".g")]; q = M.Pool([(S1, W4), P0[1]]); got = {lv for n, x, lv in M.build(q, None) if x["id"] == "na_ec__b1"}; chk({"v", "m", "v10", "v65", "m10", "m65", "vf", "lam", "c3t", "x4"} <= got, "새 후보의 한 점이 없으면 그 후보에 필요한 것을 한 번에 다 붙인다")
    # 이름을 가려 올린 사본
    V4 = os.path.join(T, "v4"); shutil.copytree(V1, V4); js = sorted(j for j in os.listdir(V4) if os.path.isfile(os.path.join(V4, j, j + ".out"))); raw = "".join(f"{R.sha(os.path.join(V4, j, j + '.out'))}  {j}/{j}.out\n" for j in js); [open(os.path.join(V4, j, j + ".out"), "a").write("<host>\n") for j in js]
    a = M.Pool(P0, [V4, V2]); one = next(j for j in js if j.startswith("na_ec__") and j.endswith(".m10")); x = next(x for x in a.starts["na_ec"] if one.startswith(x["id"] + ".")); none = a.row(x, "m10") is None; open(os.path.join(V4, "RAW_SHA256SUMS"), "w").write(raw); open(os.path.join(V4, "SHA256SUMS"), "w").write("".join(f"{R.sha(os.path.join(V4, j, j + '.out'))}  {j}/{j}.out\n" for j in js))
    chk(none and M.analyse(M.Pool(P0, [V4, V2]))["짝"] == X["짝"], "올린 사본: 원본과 사본의 지문 목록이 맞을 때만 같은 출력으로 읽는다")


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
    f = next(j["name"] for j in K if j["lev"] == "fp"); w.save(**{f: {"모드": "noopt"}}); W = os.path.join(T, "q6"); rc, s = quiet(lambda: w.list(small, W), T); chk(rc == 0 and "못 낸 것" not in open(os.path.join(W, "END.txt"), encoding="utf-8").read(), "고비를 민 것은 이완이 상한에서 멈춰도 된다"); w.save()
    os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=9.0,mem=60000,disk=100"; rc, s = quiet(lambda: w.list(small, os.path.join(T, "q7")), T); os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=60000,disk=100"; chk(rc == 3 and "바쁘다" in s, "기계가 바쁘면 시작하지 않는다")
    w.save(**{f"probe.{K[0]['lev']}": {"모드": "slow"}}); W = os.path.join(T, "q8"); rc, s = quiet(lambda: w.list(small, W, cap=1e-5), T); w.save(); chk(rc == 5 and "시간 상한" in open(os.path.join(W, "STOPPED.txt"), encoding="utf-8").read() and not any(x.startswith("na_") for x in os.listdir(W)), "시간 상한에 닿으면 멈춘다 (프로브의 시간도 센다)")
    E = {"SLURM_JOB_ID": "7", "SLURM_JOB_NUM_NODES": "1", "SLURM_NTASKS": "5", "SLURM_MEM_PER_NODE": "40960"}; old = {k: os.environ.get(k) for k in (*E, "LD_LIBRARY_PATH")}; os.environ.update(E); keep = Z.host_facts, Z.rank_budget
    try:
        W = os.path.join(T, "q9"); rc, s = quiet(lambda: L.main(["slurm", "--mpi", os.path.join(T, "inst", "ompi"), "--", "run", small, "--work", W, "--orca", w.orca]), T); r = json.load(open(os.path.join(W, K[0]["name"], "receipt.json"), encoding="utf-8")) if rc == 0 else {}; os.environ.pop("SLURM_NTASKS"); rc2, s2 = quiet(lambda: L.main(["slurm", "--mpi", os.path.join(T, "inst", "ompi"), "--", "run", small, "--work", W, "--orca", w.orca]), T); chk(rc == 0 and r.get("np") == 5 and rc2 == 2 and "--ntasks" in s2, "학교 클러스터: 그 잡이 받은 몫 (랭크 다섯) 으로 돈다 · ⛔음성: 몫을 모르면 거부")
    finally:
        Z.host_facts, Z.rank_budget = keep; [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in old.items()]


def main(what=None):
    import signal
    what = what or [a for a in sys.argv[1:] if a in ("read", "list")] or ["read", "list"]; T = tempfile.mkdtemp(prefix="sib_read_e2e_"); keep, led, sig = dict(os.environ), Z.LEDGER, signal.getsignal(signal.SIGTERM); w = None
    try:
        w = World(T)
        for k, f in (("read", reading), ("list", listing)):
            if k in what:
                f(w)
    finally:
        Z.LEDGER = led; os.environ.clear(); os.environ.update(keep); shutil.rmtree(T, ignore_errors=True); signal.signal(signal.SIGTERM, sig)
    print(f"통과 {OK} · 실패 {BAD}"); return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
