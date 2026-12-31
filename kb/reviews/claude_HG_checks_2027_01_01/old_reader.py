"""old_reader.py — 반박 HG 의 두 회신이 짚은 것을 우리 코드로 따로 재현한다. 대상은 옛 판독기 (커밋 ab581c92c 의 tools/sib/red_read.py) 다. 리뷰어의 코드는 쓰지 않는다. 에너지 · 스핀 · 진동은 다 지어낸 것이다.

  mkdir old && git archive ab581c92c tools/sib tools/zn tools/sdcp db/governance/decisions.json db/properties/sib_reduction_order_estimand_2026_12_30.json db/inputs/sib_reduction_2026_12_30 db/inputs/sib_reduction_more_2026_12_31 | tar -x -C old
  python3 -B old_reader.py old > old_reader.out        (≈ 1 분 · 임시 폴더에서만 쓴다)

바탕 = 우리 종단 간 시험의 가짜 세계 (세트 둘 · 결과 넷). 경우마다 결과를 한 군데씩 바꾸고, 출력의 지문은 영수증에 새로 적는다 (ORCA 가 처음부터 그렇게 낸 것처럼). 새 판독기에서 같은 경우들은 tools/sib/test_red_read.py hurt 가 본다.
"""
import atexit, json, math, os, re, shutil, subprocess, sys, tempfile
REPO = os.path.abspath(sys.argv[1]); sys.path.insert(0, os.path.join(REPO, "tools", "sib")); sys.dont_write_bytecode = True; TOP = tempfile.mkdtemp(prefix="hg_old_"); OUT = TOP + "/base"; atexit.register(shutil.rmtree, TOP, True)
import red_orca as R, red_read as M, red_list as L, test_red_read as TT  # noqa


def make():
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT); w = TT.World(OUT); W1, W2 = OUT + "/w1", OUT + "/w2"
    TT.quiet(lambda: w.run(w.S1, W1), OUT); TT.quiet(lambda: w.run(w.S2, W2), OUT); P = [(w.S1, W1), (w.S2, W2)]; M.build(M.Pool(P), OUT + "/list"); TT.quiet(lambda: w.list(OUT + "/list", OUT + "/v1"), OUT)
    X = M.analyse(M.Pool(P, [OUT + "/v1"])); print("모자람", [n for n, v in X["종"].items() if v["모자람"]], X["막는_까닭"]); json.dump({"led": R.Z.LEDGER, "FAKE_RED": os.environ["FAKE_RED"]}, open(OUT + "/env.json", "w"))


quiet_ = TT.quiet; make(); B = OUT


class Case:
    def __init__(self):
        self.d = tempfile.mkdtemp(prefix="hg_", dir=os.path.dirname(OUT)); [subprocess.run(["cp", "-al", f"{B}/{k}", self.d], check=True) for k in ("w1", "w2", "v1")]
        self.P = [(B + "/set1", self.d + "/w1"), (B + "/set2", self.d + "/w2")]; self.X = [self.d + "/v1"]

    def where(self, job):
        return next(f"{self.d}/{k}/{job}" for k in ("w1", "w2", "v1") if os.path.isdir(f"{self.d}/{k}/{job}"))

    def put(self, p, t):
        os.path.exists(p) and os.unlink(p); open(p, "w", encoding="utf-8").write(t)

    def out(self, job, f, which=".out", seal=True):
        """출력을 바꾼다 — 영수증의 지문도 새로 (ORCA 가 처음부터 그렇게 낸 것처럼)."""
        d = self.where(job); p = f"{d}/{job}{which}"; t = open(p, encoding="utf-8").read(); n = f(t); assert n != t, (job, "안 바뀌었다"); self.put(p, n)
        if seal and which == ".out":
            r = json.load(open(d + "/receipt.json", encoding="utf-8")); r["out_sha256"] = R.sha(p); self.put(d + "/receipt.json", json.dumps(r, ensure_ascii=False))

    def rec(self, job, **k):
        d = self.where(job); r = json.load(open(d + "/receipt.json", encoding="utf-8")); [r.pop(a, None) if v is None else r.__setitem__(a, v) for a, v in k.items()]; self.put(d + "/receipt.json", json.dumps(r, ensure_ascii=False))

    def drop(self, job):
        shutil.rmtree(self.where(job))

    def pool(self, **k):
        return M.Pool(self.P, self.X)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        shutil.rmtree(self.d, ignore_errors=True)


def spin(S):
    """뢰브딘 절의 스핀을 S = {원자: 값} 으로 바꾼다 (안 적은 것은 0)."""
    def f(t):
        k = t.rfind("LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS"); h, b = t[:k], t[k:]
        return h + re.sub(r"^(\s*(\d+)\s+[A-Z][a-z]?\s*:\s+-?\d+\.\d+\s+)(-?\d+\.\d+)[ \t]*$", lambda m: f"{m[1]}{S.get(int(m[2]), 0.0):.6f}", b, flags=re.M)
    return f


def shift(dE):
    return lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + dE:.12f}", t)


def echo(a, b):
    return lambda t: t.replace("> " + a, "> " + b) if "> " + a in t else re.sub(r"(\|\s*\d+> [^\n]*)" + re.escape(a), lambda m: m[1] + b, t)


def many(*F):
    def f(t):
        for g in F:
            t = g(t)
        return t
    return f


def words(X, *who):
    return {k: {q: v[q]["판정"] for q in v} for k, v in X["짝"].items() if not who or k in who}


def live(X, q):
    return sum(v[q]["판정"][0] in "앞뒤가" for v in X["짝"].values())


say = lambda k, w, *v: print(f"[{k}] {w}: ", *v, sep="")
G2 = lambda X: {f: v["ok"] for f, v in X["대조"]["기준 계산"]["방법"].items()}; G3 = lambda X: X["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"]; E1Q, BQ, SQ = "전자를_받는_전위", "끊기는_장벽", "점수"
need = lambda p: sorted(f"{x if isinstance(x, str) else x[0]['id'] + '.' + x[1]}" for s in p.sp.values() for x in p.need(s))
def run(k, w, f):
    with Case() as c:
        try:
            f(c, lambda *v: say(k, w, *v))
        except Exception as e:
            say(k, w, "예외 ", type(e).__name__, " ", str(e)[:120])
x_ = lambda p, i: next(x for v in p.starts.values() for x in v if x["id"] == i)
# 1. 확인 안 된 고비로 기준 대조가 지나간다 (Codex P0-1)
def a(c, o):
    c.drop("na_emc__t2_c1.fm"); X = M.analyse(c.pool()); o("G2 ", G2(X), " · EMC 없는 짝 ", words(X, "na_ec ↔ na_fec"))
run("1", "EMC 고비의 한쪽 밀기가 없음", a)
def a(c, o):
    c.rec("na_emc__t2_c1.fm", state="failed", rc=55); c.out("na_emc__t2_c1.fm", lambda t: "SCF NOT CONVERGED AFTER 300 CYCLES\n" + t.replace("****ORCA TERMINATED NORMALLY****", "")); c.rec("na_emc__t2_c1.fm", state="failed", rc=55); p = c.pool(); o("더 낼 것 ", need(p), " · G2 ", G2(M.analyse(p)))
run("1b", "그 밀기가 SCF 실패", a)
# 2. 입력 오류가 상태 이동에 가려진다 (Codex P0-2)
bad = echo("%scf MaxIter 300 end", "%scf MaxIter 110 end"); move = spin({0: 1.0})
for k, w, F in (("2a", "가장 낮은 FEC 고비의 한 점 둘에 입력 되울림 오류만", (bad,)), ("2b", "같은 오류 + 스핀이 Na 로", (bad, move))):
    def a(c, o, F=F):
        [c.out(f"na_fec__nt1_c1.{f}", many(*F)) for f in "vm"]; p = c.pool(); X = M.analyse(p); o("고른 고비 ", X["종"]["na_fec"]["구조"]["v"].get("t:c1") if X["종"]["na_fec"]["구조"] else None, " · 못 읽은 잡 ", sorted(p.bad), " · 짝 ", words(X, "na_ec ↔ na_fec")["na_ec ↔ na_fec"])
    run(k, w, a)
# 3. 밀기의 끝
geo = lambda F: (lambda t: re.sub(r"(CARTESIAN COORDINATES \(ANGSTROEM\)\n-+\n)(.*?)(\n\n)", lambda m: m[1] + "\n".join(F(i, ln) for i, ln in enumerate(m[2].split("\n"))) + m[3], t, flags=re.S))
def atom(i, ln, k, d):
    if i != k: return ln
    f = ln.split(); return f"  {f[0]:<2s} {float(f[1]) + d[0]:12.6f} {float(f[2]) + d[1]:12.6f} {float(f[3]) + d[2]:12.6f}"
T = "na_ec__t2_c1"
for k, w, J, F in (("3a", "닫힌 쪽 (fm) 에서 Na⁺ 가 8 Å 멀어짐", ".fm", geo(lambda i, ln: atom(i, ln, 0, (-8, 0, 0)))), ("3b", "열린 쪽 (fp) 의 스핀이 Na 에", ".fp", spin({0: 1.0})), ("3c", "출력에 실행이 둘", ".fm", lambda t: t + t), ("3d", "C–H 하나가 더 끊김", ".fp", geo(lambda i, ln: atom(i, ln, 7, (3, 0, 0)))), ("3e", "되울린 입력이 다름", ".fm", lambda t: t.replace("wB97X-D4", "PBE0")), ("3f", "유전율이 80.4", ".fm", lambda t: t.replace("30.0000", "80.4000")), ("3g", "이완이 안 끝남", ".fm", lambda t: t.replace("THE OPTIMIZATION HAS CONVERGED", "x"))):
    def a(c, o, J=J, F=F):
        c.out(T + J, F); p = c.pool(); o("두 꼴을 잇나 ", p.linked(x_(p, T), "t:c1"))
    run(k, w, a)
# 4. 기저를 바꾸면 최저가 바뀐다
def a(c, o):
    [c.out(f"{T}.vf", shift(0.31 / R.EV))]; p = c.pool(); print("   mf 를 요청하나", [z for z in need(p) if z.startswith("na_ec")]); X = M.analyse(p); N = X["종"]["na_ec"]; o("온전한 기저 ", N["온전한_기저"], " · 모자람 ", N["모자람"][:2], " · G2 ", G2(X))
run("4", "EC 의 c1 고비가 온전한 기저에서 0.31 eV 오름", a)
# 7. 세트의 차례
p = M.Pool([(B + "/set2", B + "/w2"), (B + "/set1", B + "/w1")], [B + "/v1"]); say("7", "보충 세트를 먼저 주면 기준 계산을 하는 종", [n for n, s in p.sp.items() if s.get("cc")])
# 9. 음수 장벽
N0 = lambda n, b, **k: M.numbers({"name": n, "cation": "Na", "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44]}, "same": {}, "core": True}, M.fake_table(E1=-0.3, B={"c1": b, "e1": b + 0.4}, name=n, **k))
N = {"x": N0("x", -0.25), "y": N0("y", -0.05)}; say("9", "장벽 −0.25 대 −0.05 eV", M.pair("x", "y", N, [])[BQ]["판정"], " · ", N["x"]["모자람"])


def a(c, o):
    d = c.d + "/v9"; os.makedirs(d); shutil.copytree(c.where("na_ec__b1.m10"), d + "/na_ec__b1.m10"); p = f"{d}/na_ec__b1.m10/na_ec__b1.m10.out"; t = shift(-0.6 / R.EV)(open(p).read()); c.put(p, t); r = json.load(open(d + "/na_ec__b1.m10/receipt.json")); r["out_sha256"] = R.sha(p); c.put(d + "/na_ec__b1.m10/receipt.json", json.dumps(r))
    A = M.analyse(M.Pool(c.P, [c.X[0], d])); Z = M.analyse(M.Pool(c.P, [d, c.X[0]])); o(words(A, "na_ec ↔ na_fec")["na_ec ↔ na_fec"][E1Q], " / 폴더 차례를 바꾸면 ", words(Z, "na_ec ↔ na_fec")["na_ec ↔ na_fec"][E1Q])
run("6", "같은 잡의 다른 결과 둘", a)
D = {"x": None}
def tab(n, E1, B, lam=1.0): return M.numbers({"name": n, "cation": "Na", "bonds": {k: [2, 3, 1.33] for k in B}, "same": {}, "core": True}, M.fake_table(E1=E1, B=B, lam=lam, name=n))
B2 = {"c1": 0.05, "e1": 0.56}; A = {"x": tab("x", 0.20, B2), "y": tab("y", 0.0, B2)}; q = M.pair("x", "y", A, [])[SQ]      # Codex 의 보기: 전위 0.20 · 0.00 V, 장벽은 둘 다 0.05 · 0.56 eV
say("10", "λ_밖 을 서로 다르게 준 평균", q["판정"], " · 본 평균 ", {k: round(v, 3) for k, v in q["차"].items()}, " · 안 본 평균 (1.0 / 0.5) ", {k: round(sum(M.score(A["x"], f"{f} 30", 1.0, k) - M.score(A["y"], f"{f} 30", 0.5, k) for f in "vm") / 2, 3) for k in (1.0, 0.01)})
# 5. λ 하나
T = M.fake_table(E1=-0.3, B={"c1": 0.4}); import copy
b = copy.deepcopy(T["b"][0]); b.update(id="x__b2", lam=b["lam"] + 0.8 / R.EV); b["v"] += 0.1 / R.EV; [b.__setitem__(k, b[k] - 0.1 / R.EV) for k in ("m",)]; [b.__setitem__(k, b[k] - 0.1 / R.EV) for k in ("m10", "m65", "mf") if k in b]; [b.__setitem__(k, b[k] + 0.1 / R.EV) for k in ("v10", "v65", "vf") if k in b]; T["b"].append(b)
n = M.numbers({"name": "x", "cation": "Na", "bonds": {"c1": [2, 3, 1.33]}, "same": {}, "core": True}, T); say("5", "두 방법이 고른 b ", {f: n["구조"][f]["b"] for f in "vm"}, " · λ_안 은 하나 ", round(n["λ_안"], 3), " (b2 의 것은 ", round((b["lam"] - T["p"][0]["v"]) * R.EV, 3), ")")
# 8. 못 찾은 결합 → 점수와 Li 대조
def pr(ax, bx, ea, eb, miss):
    X = tab("na_x", ea, ax); Y = tab("na_y", eb, bx); 
    if miss: Y["결합"] = {"찾음": ["e1"], "못_찾음": ["c1"]}; [w.pop("c1", None) for w in Y["B"].values()]
    q = M.pair("na_x", "na_y", {"na_x": X, "na_y": Y}, []); return {k: q[k]["판정"] for k in q}
say("8", "y 의 쉬운 결합 c1 (0.10 eV) 이 있을 때 ", pr({"c1": 0.35, "e1": 0.9}, {"c1": 0.10, "e1": 0.69}, -0.05, 0.0, False), " · 못 찾았을 때 ", pr({"c1": 0.35, "e1": 0.9}, {"c1": 0.10, "e1": 0.69}, -0.05, 0.0, True))
fe, ec = tab("li_fec", -0.05, {"c1": 0.35, "e1": 0.9}), tab("li_ec", 0.0, {"c1": 0.10, "e1": 0.69}); a0 = M.lithium({"li_fec": fe, "li_ec": ec})["ok"]; [w.pop("c1") for w in ec["B"].values()]; ec["결합"]["못_찾음"] = ["c1"]; say("8b", "Li 대조: 다 있을 때 ", a0, " · EC 의 c1 을 못 찾으면 ", M.lithium({"li_fec": fe, "li_ec": ec})["ok"])
# 11. 고비의 한 점에서 스핀 0.49 / 0.51 · 부호가 상쇄
for k, w, S in (("11a", "고비의 한 점: Na 0.49 · 분자 0.51", {0: 0.49, 2: 0.51}), ("11b", "Na −0.55 · C 1.55", {0: -0.55, 2: 1.55})):
    def a(c, o, S=S):
        c.out(f"{TT_}.v", spin(S)); p = c.pool(); r = p.row(x_(p, TT_), "v"); o("쓰나 ", bool(r and r["ok"]))
    TT_ = "na_ec__t2_c1"; run(k, w, a)
# 13. 기준 계산
def a(c, o):
    c.out("na_ec__t2_c1.x4", lambda t: re.sub(r"(Total Energy\s+:\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) + 0.5:.14f}", t)); p = c.pool(); r = p.row(x_(p, "na_ec__t2_c1"), "x4"); d = {lv: (p.row(x_(p, "na_ec__t2_c1"), lv) or {}) for lv in ("x3", "x4", "c3")}; D = {k: v["E"] for k, v in d.items()} | {k + "_hf": v["E_hf"] for k, v in d.items()}; o("MP2 사중의 하트리–폭이 0.5 Eh 달라도 ", M.cc(D)[1] or "지나간다")
run("13", "사중 기저의 하트리–폭", a)
# 14. 출력의 꼬리표들
P1 = "na_ec__p1"
for k, w, J, F in (("14a", "SCF 가 안 풀렸다는 꼬리표", ".v", lambda t: re.sub(r"(FINAL SINGLE POINT ENERGY\s+-?\d+\.\d+)", r"\1 (Wavefunction not fully converged!)", t)), ("14b", "열화학의 전자 에너지가 0.05 Eh 다름", ".g", lambda t: re.sub(r"(Electronic energy\s+\.\.\.\s+)(-?\d+\.\d+)", lambda m: f"{m[1]}{float(m[2]) - 0.05:.8f}", t)), ("14c", "끝 표시 뒤에 다른 열화학 절", ".g", lambda t: t + "\nTHERMOCHEMISTRY AT 298.15K\nFinal Gibbs free energy         ...   -999.0 Eh\n")):
    def a(c, o, J=J, F=F):
        c.out(P1 + J, F); p = c.pool(); r = p.row(x_(p, P1), J[1:]); o("쓰나 ", bool(r and r["ok"]), " G ", r and r.get("G"))
    run(k, w, a)
def a(c, o):
    c.out(P1 + ".g", lambda t: "\n".join([*t.split("\n")[:2], *[re.sub(r"^Na\b", "Zz", re.sub(r"^O \b", "Na", ln, count=1)) for ln in t.split("\n")[2:]]]).replace("Zz", "O "), which="_final.xyz", seal=False); p = c.pool(); r = p.row(x_(p, P1), "g"); o("쓰나 ", bool(r and r["ok"]), " ", p.bad.get(P1 + ".g"))
run("14d", "좌표 파일의 원소 이름을 맞바꿈", a)
# 15. 앞 계산
say("15", "0.15 의 경계", abs((0.72 - 0.57)) > 0.15, " (0.72 − 0.57)")
for k, B in (("16", 25.0),):
    try: M.onset(0.0, 1.0, [B], 1.0); say(k, "장벽 25 eV", "된다")
    except ZeroDivisionError: say(k, "장벽 25 eV", "0 으로 나눔")
say("16b", "λ_안 이 음수 (−0.35)", M.score({"E1": {"v 30": 0.0}, "λ_안": -0.35, "B": {"v 30": {"c1": 0.3}}}, "v 30", 0.5, 1.0))
