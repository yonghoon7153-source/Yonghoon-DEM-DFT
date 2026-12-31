#!/usr/bin/env python3
"""red_orca.py — 카보네이트와 염의 음이온이 어떤 차례로 깨지나 (SIB · 환원 차례): ORCA 로 돌리고 · 감시하고 · 읽는다. 표준 라이브러리만 쓴다.
기계 확인 (코어 · 메모리 · MPI 짝 · 잠금) 은 tools/zn/zn_orca.py 의 함수를 그대로 쓴다.

  python3 tools/sib/red_orca.py check  <세트> [--approved]              봉인 · 규칙 대조 (--approved: 카드가 승인됐는지까지)
  python3 tools/sib/red_orca.py run    <세트> --work W --orca /절대/orca [--species 종…] [--cap_h 시간] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/sib/red_orca.py status <세트> --work W                  감시 화면 (영수증만 읽는다)
  python3 tools/sib/red_orca.py read   <세트> --work W [--json F]       출력을 다시 읽어 종마다의 상태 · 전위 · 짝 · 판정 (결과 숫자는 --json 에만 쓰고 화면에는 말만 낸다)
  python3 tools/sib/red_orca.py upload <세트> --work W --repo <사본> --label <기계>      결과를 저장소로 (tools/zn/zn_collect.py 를 그대로 쓴다)
  python3 tools/sib/red_orca.py --selftest

잡의 차례: 프로브 (작은 분자로 수준마다 하나 — 낱말을 ORCA 가 받는지 · 유전율이 먹는지) → 종마다 ① 시작 구조 전부의 이완 (또는 전이 상태) + 진동 ② 끝난 꼴에서 상태를 가른다 ③ 상태마다 낮은 것의 한 점들.
상태는 시작 이름이 아니라 끝난 구조와 스핀으로 정한다 (카드 3 절): p 전자를 받기 전 · a 전자가 금속 이온에 · b 전자가 분자에, 결합은 다 이어짐 · t 결합 하나가 끊기는 고비 · o 끊긴 꼴 · x 어디에도 안 듦 (쓰지 않는다).
종료 코드: 0 끝 · 2 시작 거부 · 3 기계가 바쁨 · 4 기술적으로 멈춤 · 5 규칙이나 상한에 걸려 멈춤.

⛔ 이 도구가 못 하는 것
  · 잰 시작 전압을 맞히지 않는다. 분자끼리의 차만 판정한다 (절대값은 표 머리의 가정에 기댄다).
  · 전이 상태를 저절로 찾아 주지 않는다 — 봉인한 시작에서 못 찾으면 '못 찾음' 으로 적는다. 그 결합의 길이 없다는 뜻이 아니다.
  · 전역 최저를 찾지 않는다. 같은 상태의 낮은 것 둘의 차를 곁에 적을 뿐이다.
  · 진짜 ORCA 의 스핀 · 유전율 · 진동 절의 글이 여기서 짐작한 꼴과 다르면 프로브에서 멈춘다 (조용히 넘어가지 않는다).
"""
import argparse
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools", "zn"))
import zn_orca as Z  # noqa: E402
from zn_funnel import mode_vector  # noqa: E402
from zn_orca import Refuse, dump, load, say  # noqa: E402

CARD = os.path.join(REPO, "db", "properties", "sib_reduction_order_estimand_2026_12_30.json")
DECISION = "D-2026-12-30-sib-reduction-order"
EV, KCAL, KT = 27.211386245988, 627.5094740631, 8.617333262e-5 * 298.15
KTH = 1.380649e-23 * 298.15 / 6.62607015e-34                 # k_BT/h (s⁻¹) — 앞 계수 (가정)
RULE = {"near_kcal": 1.0, "keep": 2, "lam_out": [0.5, 1.0], "k0": [1.0, 0.01], "eps": [30.0, 10.0, 65.0], "Eabs": {"Na": 1.73, "Li": 1.40}, "order_V": 0.15, "pair_err_V": 0.10, "core_err_V": 0.05,
        "spin_b": 0.8, "spin_a": 0.5, "flat_deg": 350.0, "imag_ts": -100.0, "imag_min": -30.0, "broken": 1.30, "touch": {"Na": 2.6, "Li": 2.3},
        "g0": {"fec": -0.12, "mfdmc": -0.23, "dfdmc": 0.14, "tfdmc": 0.36}, "g0_tol": 0.08, "g0_ref": 1.46}
VX, MX = ["wB97X-V", "def2-TZVPPD", "TightSCF", "DEFGRID3"], ["M062X", "D3ZERO", "def2-TZVPPD", "TightSCF", "DEFGRID3"]
LEV = {                                                       # 이름 → (낱말, 연속 용매의 유전율 · None = 기체, 덧붙이는 절)
    "g": (["wB97X-D4", "def2-SVPD", "TightSCF", "TightOpt", "Freq"], 30.0, []), "t": (["wB97X-D4", "def2-SVPD", "TightSCF", "OptTS", "Freq"], 30.0, ["%geom Calc_Hess true Recalc_Hess 10 MaxIter 150 end"]),
    "v": (VX, 30.0, []), "m": (MX, 30.0, []), "vf": (VX, 30.0, []), "v10": (VX, 10.0, []), "v65": (VX, 65.0, []), "vg": (VX, None, []), "mg": (MX, None, []),
    "c3": (["DLPNO-CCSD(T)", "RIJCOSX", "aug-cc-pVTZ", "AutoAux", "TightPNO", "TightSCF"], None, []), "x3": (["RIMP2", "RIJCOSX", "aug-cc-pVTZ", "AutoAux", "TightSCF"], None, []), "x4": (["RIMP2", "RIJCOSX", "aug-cc-pVQZ", "AutoAux", "TightSCF"], None, []),
    "z": (["M062X", "6-311+G(2df,2p)", "TightSCF", "TightOpt", "DEFGRID3", "SMD(ACETONE)", "Freq"], None, [])}
# 해석적 진동의 식 (CP-SCF) 이 안 풀려 ORCA 가 꺼지는 시작이 있다 (12-31 ibb 에서 둘). 그 시작만 같은 수준의 수치 진동 (원자를 조금씩 옮겨 힘의 차로) 으로 처음부터 다시 낸다 — 범함수 · 기저 · 용매 · 시작 구조는 그대로다
NUM = {k: k + "n" for k in "gtz"}
for _k, _n in NUM.items():
    LEV[_n] = ([w if w != "Freq" else "NumFreq" for w in LEV[_k][0]], LEV[_k][1], [b.replace("Calc_Hess true", "Calc_Hess true NumHess true") for b in LEV[_k][2]])
CPSCF, ABORT = "error termination in SCF RESPONSE", re.compile(r"ORCA finished by error termination in ([^\n]+)")
OPTS, REF = {"g", "t", "z", *NUM.values()}, ("vg", "mg", "x3", "x4", "c3")      # REF = CCSD(T) 급과 맞대는 기체 한 점들 — 모든 종의 나머지가 끝난 뒤에 돈다
KO = {"g": "이완 + 진동", "t": "전이 상태 + 진동", "v": "ωB97X-V", "m": "M06-2X", "vf": "온전한 기저", "v10": "ε 10", "v65": "ε 65", "vg": "기체 ωB97X-V", "mg": "기체 M06-2X", "c3": "CCSD(T)", "x3": "MP2 삼중", "x4": "MP2 사중", "lam": "꺾인 꼴의 +1", "z": "G0 맨 분자"}
# 금속 이온에는 속껍질의 함수만 준다 (def2-TZVPP 에서 바깥의 퍼진 함수를 뺀 것 · 숫자는 Basis Set Exchange 와 맞댔다) — 덤 전자가 이온에 앉아 '분자의 환원' 이 아닌 값이 나오는 것을 막는다. 뺀 영향은 vf (온전한 기저) 로 잰다
CORE = {"Na": [("S", [(26041.109927, 0.000618063428), (3906.1268548, 0.004774860441), (888.97454993, 0.024471684829), (251.45497961, 0.094755394977), (81.65014351, 0.2686749692), (28.9041584, 0.4792547544), (10.62578293, 0.33248591469)]),
               ("S", [(53.76941018, 0.019527731872), (16.30824302, 0.092648010794), (2.37303841, -0.39938670172)]), ("S", [(0.95730773, 1.6428595391), (0.40806461, 0.55692596966)]),
               ("P", [(138.07979989, 0.005795189193), (32.23270039, 0.041620846251), (9.98160754, 0.16281916885), (3.48220339, 0.36011784647), (1.22991346, 0.44858979889)]), ("P", [(0.41743959, 1.0)]), ("D", [(2.60900000, 1.0)]), ("D", [(0.43000000, 1.0)])],
        "Li": [("S", [(6269.262801, 0.000205409688), (940.31612431, 0.001591655409), (214.22107528, 0.008286982971), (60.75984018, 0.033856374249), (19.91515203, 0.11103225876), (7.31715098, 0.27449383329)]),
               ("S", [(2.97246742, 0.23792456411), (1.26398523, 0.30765411924)]), ("S", [(0.51427490, 1.0)]), ("P", [(3.32700000, 1.0)]), ("P", [(0.40000000, 1.0)])]}
SOFT = {"scf", "noopt", "composition", "imag", "state", "cpscf"}      # 이 까닭이면 그 구조만 버린다 (cpscf 는 수치 진동으로 다시 낸다). 나머지는 계산이 안 된 것이라 멈춘다
TECH = {"abort"}                                              # ORCA 가 계산하다 스스로 꺼진 것 — 그 계산만 못 낸 것으로 적고 나머지를 잇는다 (다 끝난 뒤 멈춤으로 알린다 · 새로 잇달아 둘이면 거기서 멈춘다)


def sha(p):
    return Z.sha(p)


def read_xyz(p):
    L = open(p, encoding="ascii").read().split("\n"); n = int(L[0]); out = []
    for ln in L[2:2 + n]:
        f = ln.split(); out.append((f[0], [float(x) for x in f[1:4]]))
    if len(out) != n:
        raise Refuse(f"xyz 의 원자 수가 다르다: {p}")
    return out


def xyz_text(a, note=""):
    return f"{len(a)}\n{note}\n" + "".join(f"{e:<2s} {p[0]:14.8f} {p[1]:14.8f} {p[2]:14.8f}\n" for e, p in a)


def dist(a, b):
    return math.dist(a, b)


# ── 세트 ────────────────────────────────────────────────────────────────────
def files(root):
    return ["SET.json"] + sorted("starts/" + n for n in os.listdir(os.path.join(root, "starts")))


def seal(root):
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.write("".join(f"{sha(os.path.join(root, r))}  {r}\n" for r in files(root)))
    return sha(os.path.join(root, "SHA256SUMS"))


def check(root):
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    want = dict(reversed(ln.split("  ", 1)) for ln in open(p, encoding="ascii").read().splitlines())
    have = files(root)
    if sorted(want) != sorted(have):
        raise Refuse(f"봉인 목록과 파일이 다르다: {sorted(set(want) ^ set(have))[:3]}")
    bad = [r for r in have if sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    d = load(os.path.join(root, "SET.json"))
    if not d or d.get("schema") != "sib_red_set/v1":
        raise Refuse("SET.json 을 못 읽었다")
    if d["rule"] != RULE:
        raise Refuse("세트의 규칙이 도구의 규칙과 다르다")
    sp, ids = {s["name"]: s for s in d["species"]}, set()
    for x in d["starts"]:
        s, a = sp.get(x["species"]), read_xyz(os.path.join(root, "starts", x["id"] + ".xyz"))
        if s is None or x["id"] in ids or [e for e, _ in a] != s["atoms"]:
            raise Refuse(f"시작 구조가 표와 안 맞는다: {x['id']}")
        ne = sum(NUMBER[e] for e in s["atoms"]) - x["q"]
        if (ne + 1) % 2 != x["mult"] % 2:
            raise Refuse(f"전자 수와 다중도가 안 맞는다: {x['id']}")
        ids.add(x["id"])
    return d, sha(p)


NUMBER = {"H": 1, "Li": 3, "C": 6, "N": 7, "O": 8, "F": 9, "Na": 11, "P": 15}


def approved():
    L = (load(Z.LEDGER) or {}).get("decisions")
    d = [e for e in L or [] if e.get("id") == DECISION]
    if len(d) != 1:
        raise Refuse(f"결정 원장에서 {DECISION} 을 못 찾았다 — 시작하지 않는다")
    if d[0].get("decision_state") != "active" or (d[0].get("ratification") or {}).get("state") != "ratified":
        raise Refuse(f"카드가 아직 승인되지 않았다 (원장: {d[0].get('decision_state')})")
    if not os.path.exists(CARD) or sha(CARD) != d[0].get("card_sha256"):
        raise Refuse("카드가 승인한 판과 다르다")
    return DECISION


# ── 입력 ────────────────────────────────────────────────────────────────────
def core_basis(el):
    L = ["%basis", f"  newgto {el}"]
    for sh, pr in CORE[el]:
        L += [f"    {sh} {len(pr)}"] + [f"      {i + 1} {e:.8f} {c:.12f}" for i, (e, c) in enumerate(pr)]
    return L + ["  end", "end"]


def input_text(name, lev, q, mult, atoms, core=True):
    kw, eps, blocks = LEV["v" if lev == "lam" else lev]
    el = sorted({e for e, _ in atoms if e in CORE}) if core and lev != "vf" else []
    L = [f"# {name}", "! " + " ".join((["UHF" if lev[0] in "cx" else "UKS"] if mult > 1 else []) + kw + (["CPCM"] if eps else []))]
    L += [f"%cpcm epsilon {eps:.1f} refrac 1.40 end"] if eps else []
    L += list(blocks) + [ln for e in el for ln in core_basis(e)] + ["%scf MaxIter 300 end", f"* xyz {q} {mult}"] + [f"  {e:<2s} {p[0]:14.8f} {p[1]:14.8f} {p[2]:14.8f}" for e, p in atoms] + ["*", ""]
    return "\n".join(L)


# ── 판독 ────────────────────────────────────────────────────────────────────
def spin_block(text, still=False):
    """마지막 'LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS' 의 스핀 (없으면 None). still = 정류점 줄 바로 뒤의 것 — 수치 진동은 그 뒤에 옮긴 구조의 절이 이어질 수 있다."""
    w = "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS"; m = text.rfind("FINAL ENERGY EVALUATION AT THE STATIONARY POINT") if still else -1; k = text.find(w, m) if m >= 0 else -1 if still else text.rfind(w)
    if k < 0:
        return None
    out = []
    for ln in text[k:].split("\n")[2:]:
        m = re.match(r"^\s*(\d+)\s+([A-Z][a-z]?)\s*:?\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$", ln)
        if not m:
            if out:
                break
            continue
        out.append(float(m[4]))
    return out or None


def shape(s, a, spin=None):
    """끝난 구조 → 끊긴 결합 · 카보닐 둘레 각의 합 · 전자가 앉은 자리."""
    P = [p for _, p in a]
    out = {"끊김": sorted(k for k, (i, j, r0) in s["bonds"].items() if dist(P[i], P[j]) > RULE["broken"] * r0), "각": None, "CO": None}
    if s.get("carbonyl"):
        o, c, x, y = s["carbonyl"]

        def ang(i, j):
            u, v = [P[i][k] - P[c][k] for k in range(3)], [P[j][k] - P[c][k] for k in range(3)]
            return math.degrees(math.acos(max(-1, min(1, sum(p * q for p, q in zip(u, v)) / math.hypot(*u) / math.hypot(*v)))))
        out["각"], out["CO"] = ang(o, x) + ang(o, y) + ang(x, y), dist(P[o], P[c])
    if s.get("metal"):
        m = s["metal"][0]; out["금속_이웃"] = [f"{a[i][0]}{i} {r:.2f}" for r, i in sorted((dist(P[m], P[i]), i) for i in range(len(P)) if a[i][0] in ("O", "F"))[:3]]
    if spin:
        out["금속_스핀"] = sum(spin[i] for i in s["metal"]); out["분자_스핀"] = sum(spin[i] for i in s["mol"])
        out["환경_스핀"] = max([abs(sum(spin[i] for i in e)) for e in s.get("env", [])] or [0.0])
    return out


def state_of(s, x, sh, imag, vec=None, a=None):
    """시작 이름이 아니라 끝난 꼴로 정한 상태. t 는 허수 하나이고 그 떨림에서 가장 많이 늘어나는 결합이 상태의 이름이 된다."""
    neg = [v for v in imag if v < 0]
    if x["kind"] == "z":                                       # G0 의 맨 분자 — 끊긴 꼴은 문헌의 값 (닫힌 꼴) 과 견주지 않는다
        return ("x", f"극소가 아니다 ({min(neg):.0f} cm⁻¹)") if neg and min(neg) < RULE["imag_min"] else ("zo", None) if sh["끊김"] else ("z", None)
    if x["kind"] == "t":
        if not neg or min(neg) > RULE["imag_ts"] or sum(v < RULE["imag_min"] for v in neg) != 1:
            return "x", f"허수 진동이 하나가 아니다 ({[round(v) for v in neg][:3]})"
        move = {}
        for k, (i, j, _) in s["bonds"].items():
            u = [a[i][1][q] - a[j][1][q] for q in range(3)]; n = math.hypot(*u)
            move[k] = abs(sum((vec[i][q] - vec[j][q]) * u[q] / n for q in range(3)))
        top = max(move, key=move.get)
        return f"t:{top}", None if top == x["bond"] else f"끊으려던 결합 ({x['bond']}) 이 아니라 {top} 이다"
    if neg and min(neg) < RULE["imag_min"]:
        return "x", f"극소가 아니다 ({min(neg):.0f} cm⁻¹)"
    if x["mult"] == 1:
        return ("p", None) if not sh["끊김"] else ("x", "전자를 넣지 않았는데 결합이 끊겼다")
    if sh["끊김"]:
        return "o:" + "+".join(sh["끊김"]), None
    if "금속_스핀" not in sh:
        return "x", "스핀을 못 읽었다"
    if sh["분자_스핀"] >= RULE["spin_b"] and (sh["각"] is None or sh["각"] < RULE["flat_deg"]):
        return "b", None
    if sh["금속_스핀"] >= RULE["spin_a"]:
        return "a", None
    return "x", f"전자가 갈라 앉았다 (금속 {sh['금속_스핀']:.2f} · 분자 {sh['분자_스핀']:.2f} · 다른 분자 {sh['환경_스핀']:.2f} · 각 {sh['각'] and round(sh['각'])}°)"


class Run:
    """세트 하나 + 작업 폴더 하나. 다음에 할 잡은 plan() 이 끝난 결과만 보고 정한다 — 멈췄다 다시 붙여도 같은 차례로 이어진다."""
    def __init__(self, root, work, look=None):
        self.root, self.work, self.look = root, work, look
        self.doc, self.seal = check(root); self.sp = {s["name"]: s for s in self.doc["species"]}
        self.starts = {}
        for x in self.doc["starts"]:
            self.starts.setdefault(x["species"], []).append(x)
        self.memo, self.bad, self.lists = {}, {}, None

    # 잡의 이름 = <시작 이름>.<수준>
    def geom(self, x):
        n = self.gname(x); return read_xyz(os.path.join(self.work, n, n + "_final.xyz"))

    def glev(self, x):
        """그 시작의 구조를 내는 수준 — 해석적 진동이 CP-SCF 에서 꺼진 것만 수치 진동으로 넘어간다."""
        k = x["kind"] if x["kind"] in ("z", "t") else "g"; r = self.row(x, k)
        return NUM[k] if r and r["code"] == "cpscf" else k

    def gname(self, x):
        return f"{x['id']}.{self.glev(x)}"

    def text(self, x, lev):
        n = f"{x['id']}.{lev}"
        a = read_xyz(os.path.join(self.root, "starts", x["id"] + ".xyz")) if lev in OPTS else self.geom(x)
        q, m = (x["q"] + 1, 1) if lev == "lam" else (x["q"], x["mult"])
        return n, input_text(n, lev, q, m, a, self.sp[x["species"]].get("core", True))

    def row(self, x, lev):
        """끝난 잡의 판독. 아직이면 None."""
        n = f"{x['id']}.{lev}"
        if n in self.memo:
            return self.memo[n]
        d = os.path.join(self.work, n); rec = load(os.path.join(d, "receipt.json"))
        if not rec or rec.get("state") not in ("done", "failed"):
            return None
        if self.look == "fast":
            r = dict(rec.get("summary") or {}, ok=rec["state"] == "done", why=rec.get("why"), code=rec.get("code"))
        else:
            r = self.read(x, lev, rec)
        if not r["ok"] and r["code"] not in SOFT:              # 계산이 안 된 것 — 안 끝난 것으로 본다 (다시 붙이면 거기서 멈추고 --retry 면 다시 돈다)
            self.bad[n] = " · ".join(r["why"] or ["까닭 모름"]); return None
        self.memo[n] = r
        return r

    def same_output(self, n, rec):
        """올린 사본은 출력에서 이름을 가려 지문이 영수증과 달라진다 — 원본의 지문 목록이 영수증과 같고 사본의 지문 목록이 지금 파일과 같으면 같은 출력이다 (zn_funnel.py 의 규칙과 같다)."""
        if self.lists is None:
            P = [os.path.join(self.work, k) for k in ("RAW_SHA256SUMS", "SHA256SUMS")]
            self.lists = [{ln[66:]: ln[:64] for ln in open(p, encoding="utf-8").read().splitlines()} if os.path.exists(p) else {} for p in P]
        f = f"{n}/{n}.out"
        return self.lists[0].get(f) == rec["out_sha256"] and self.lists[1].get(f) == sha(os.path.join(self.work, f))

    def read(self, x, lev, rec):
        n = f"{x['id']}.{lev}"; d = os.path.join(self.work, n); f = os.path.join(d, n + ".out")
        r = {"ok": False, "why": [], "code": None, "E": None, "G": None, "state": None}
        t = open(f, encoding="utf-8", errors="replace").read(); p = Z.parse_out(t); bad = r["why"]
        want = self.text(x, lev)[1]
        exe = open(os.path.join(d, n + ".inp"), encoding="ascii").read()
        if Z.strip_added(exe) != want:
            bad.append("실행한 입력이 봉인한 것과 다르다"); r["code"] = "tampered"
        if rec.get("out_sha256") and sha(f) != rec["out_sha256"] and not self.same_output(n, rec):
            bad.append("출력이 영수증을 쓴 뒤 바뀌었다"); r["code"] = "tampered"
        if p["version"] != Z.VERSION:
            bad.append(f"ORCA 판이 {p['version']} (봉인 {Z.VERSION})"); r["code"] = "version"
        if not p["normal"] or rec.get("rc", 0) != 0:
            c, ko = Z.why_failed(t, p, rec.get("rc")); m = ABORT.search(t)
            if m and c in ("unknown", "hessian"):
                c, ko = ("cpscf", "진동을 구하는 식 (CP-SCF) 이 안 풀려 꺼졌다 — 수치 진동으로 다시 낸다") if CPSCF in t and lev in NUM else ("abort", f"ORCA 가 계산하다 스스로 꺼졌다 ({m[1].strip()[:40]})")
            bad.append(ko); r["code"] = r["code"] or c
            return r
        r["E"] = p["E"] if lev in OPTS and p["E"] is not None else p["E_last"]
        if lev[0] in "cx":                                     # 하트리–폭 몫과 상관 몫을 가른다 (상관만 넓힌다)
            h = re.findall(r"^Total Energy\s+:\s+(-?\d+\.\d+)\s+Eh", t, re.M); r["E_hf"] = float(h[-1]) if h else None
            if r["E_hf"] is None:
                bad.append("하트리–폭 에너지 줄이 없다"); r["code"] = "scf"
        if r["E"] is None:
            bad.append("에너지 줄이 없다"); r["code"] = r["code"] or "scf"
        eps = LEV["v" if lev == "lam" else lev][1]
        m = re.search(r"Epsilon\s+\.\.\.\s+([\d.]+)", t); r["eps"] = float(m[1]) if m else None
        if eps and not p["solv"]:
            bad.append("용매 절이 안 보인다"); r["code"] = r["code"] or "solvent"
        if eps and r["eps"] is not None and abs(r["eps"] - eps) > 0.05:
            bad.append(f"유전율이 {r['eps']} 로 들어갔다 (적은 값 {eps})"); r["code"] = r["code"] or "solvent"
        if lev not in OPTS and lev != "lam" and x["mult"] > 1 and self.sp[x["species"]]["metal"]:      # 구조를 푼 때와 전자가 같은 자리에 있나 (온전한 기저에서는 이온으로 옮겨 앉을 수 있다)
            sp, s = spin_block(t), self.sp[x["species"]]
            if sp and len(sp) == len(s["atoms"]):
                r["금속_스핀"], r["분자_스핀"] = (round(sum(sp[i] for i in s[k]), 3) for k in ("metal", "mol")); g = self.row(x, self.glev(x)); k = g and g["state"]
                if k != "a" and (r["금속_스핀"] >= RULE["spin_a"] or (k == "b" and r["분자_스핀"] < RULE["spin_b"])):
                    bad.append(f"한 점에서 전자가 옮겨 앉았다 (금속 {r['금속_스핀']:.2f} · 분자 {r['분자_스핀']:.2f})"); r["code"] = r["code"] or "state"
            elif lev not in ("c3", "x3", "x4"):
                bad.append("스핀 절을 못 읽었다"); r["code"] = r["code"] or "spin"
        if lev in OPTS:
            a = p["geom"] or p["geom_last"]; s = self.sp[x["species"]]
            if not p["converged"]:
                bad.append("이완이 안 끝났다"); r["code"] = r["code"] or "noopt"
            if not a or [e for e, _ in a] != s["atoms"]:
                bad.append("끝난 좌표를 못 읽었다"); r["code"] = r["code"] or "composition"; return r
            if not p["freq"] or len(p["freq"]) != 3 * len(a) or p["G"] is None or p["srot"] is None or p["srot1"] is None:
                bad.append("진동 · 열화학 절을 못 읽었다"); r["code"] = r["code"] or "hessian"; return r
            sp = spin_block(t, lev in NUM.values()) if x["mult"] > 1 else None
            if x["mult"] > 1 and (not sp or len(sp) != len(a)):
                bad.append("스핀 절을 못 읽었다"); r["code"] = r["code"] or "spin"; return r
            r["G"] = p["G"] + p["srot"] - p["srot1"]; r["dG"] = r["G"] - r["E"] if r["E"] is not None else None; r["vmin"] = min(p["freq"])
            sh = shape(s, a, sp); r["꼴"] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in sh.items()}
            vec = mode_vector(t, len(a)) if x["kind"] == "t" and min(p["freq"]) < 0 else None
            r["state"], w = state_of(s, x, sh, p["freq"], vec, a)
            if w:
                r["말"] = w
            if r["state"] == "x":
                bad.append(w); r["code"] = r["code"] or "state"
        r["ok"] = not bad
        return r

    # 종 하나의 상태 → 낮은 것들
    def table(self, s):
        T = {}
        for x in self.starts.get(s["name"], []):
            r = self.row(x, self.glev(x))
            if r and r["ok"]:
                T.setdefault(r["state"], []).append((r["G"], x["id"], x))
        return {k: sorted(v, key=lambda t: t[:2]) for k, v in T.items()}

    def chosen(self, s):
        """한 점을 낼 것 — 상태마다 가장 낮은 것과, 1 kcal/mol 안의 둘째 (a 와 z 는 하나만)."""
        out = []
        for k, v in sorted(self.table(s).items()):
            near = [t for t in v[1:] if (t[0] - v[0][0]) * KCAL < RULE["near_kcal"]][:RULE["keep"] - 1] if k not in ("a", "z", "zo") else []
            out += [(k, t[2], i) for i, t in enumerate([v[0]] + near)]
        return out

    def plan(self, s, ref=True, skip=()):
        """→ 다음에 할 잡들 [(시작, 수준)]. 비면 이 종은 끝. ref=False 면 기준 계산은 빼고 본다. skip = 이번에는 못 낸 것으로 두고 건너뛸 잡의 이름들."""
        X = self.starts.get(s["name"], [])
        todo = [(x, lv) for x, lv in ((x, self.glev(x)) for x in X) if self.row(x, lv) is None and f"{x['id']}.{lv}" not in skip]
        if todo:
            return todo
        C = self.chosen(s); low = sorted((t for t in C if t[2] == 0 and t[0].startswith("t:")), key=lambda t: self.row(t[1], self.glev(t[1]))["G"])[:1]; top = {(k, x["id"]) for k, x, i in C if i == 0 and k in ("p", "b")} | {(k, x["id"]) for k, x, i in low}
        for k, x, i in C:
            L = [] if k in ("z", "zo") else ["v", "m"] if k.startswith("o") else ["v", "m"] + ((["vf"] if s.get("core", True) else []) + ["v10", "v65"] if i == 0 else []) + (["lam"] if k == "b" and i == 0 else [])
            if ref and s.get("cc") and (k, x["id"]) in top:
                L += REF
            todo += [(x, lv) for lv in L if self.row(x, lv) is None and f"{x['id']}.{lv}" not in skip]
        return todo


# ── 돌리기 ──────────────────────────────────────────────────────────────────
class Runner(Run, Z.Runner):
    def __init__(self, root, work, orca, cap=12, retry=False, min_np=4):
        Run.__init__(self, root, work)
        self.cap, self.retry, self.min_np, self.orca, self.child, self.cur = cap, retry, min_np, orca, None, None
        self.decision = approved()
        if not orca.startswith("/") or not os.access(orca, os.X_OK):
            raise Refuse(f"ORCA 를 절대경로로 실행할 수 없다: {orca}")
        self.env, self.mpi = Z.orca_env(orca)
        old = load(os.path.join(work, "RUNNER.json")) or {}
        if old.get("seal", self.seal) != self.seal:
            raise Refuse("이 작업 폴더는 다른 세트의 것이다 — 새 폴더로 돌린다")
        os.makedirs(work, exist_ok=True); self.lock()

    def one(self, name, text, natoms, budget, big=False):
        """잡 하나 — 제 폴더에서 돌리고 영수증을 남긴다. 끝난 것은 다시 안 돌린다."""
        d = os.path.join(self.work, name); st, rec = Z.job_state(self.work, name)
        if st in ("done", "failed") and not (st == "failed" and self.retry and rec.get("code") not in SOFT):
            return rec
        if st != "absent":
            Z.set_aside(d, "interrupted" if st == "interrupted" else "failed")
        mem = Z.host_facts()[2]; pl = Z.plan_job(natoms, budget, mem, mc_max=6000 if big else 2500, mc_min=2500 if big else 1200)
        if pl is None:
            raise Refuse(f"남은 메모리가 모자라다 ({mem} MB) — {name} 을 시작하지 않는다")
        np_, mc = pl; os.makedirs(d); exe = Z.exec_text(text, np_, mc)
        with open(os.path.join(d, name + ".inp"), "w", encoding="ascii", newline="\n") as f:
            f.write(exe)
        rec = {"schema": "sib_red_receipt/v1", "job": name, "state": "running", "runner_pid": os.getpid(), "runner_start": Z.proc_start(os.getpid()), "started": Z.now(), "t0": time.time(), "core_sha256": Z.sha_text(text),
               "seal_sha256": self.seal, "decision": self.decision, "np": np_, "maxcore_mb": mc, "command": f"{self.orca} {name}.inp", "mpi": self.mpi, "tool_sha256": sha(os.path.abspath(__file__))}
        dump(os.path.join(d, "receipt.json"), rec); say(f"  ▶ {name}  ({np_} 랭크 × {mc} MB)"); self.cur = name
        with open(os.path.join(d, name + ".out"), "wb") as f:
            self.child = subprocess.Popen([self.orca, name + ".inp"], cwd=d, env=self.env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True, preexec_fn=lambda: os.nice(5))
            self.board(job=name, job_sid=self.child.pid, job_start=Z.proc_start(self.child.pid), job_t0=time.time(), np=np_, maxcore_mb=mc)
            rc = self.child.wait()
        self.child = None
        rec.update(state="done", ended=Z.now(), wall_s=round(time.time() - rec["t0"], 1), rc=rc, out_sha256=sha(os.path.join(d, name + ".out")))
        dump(os.path.join(d, "receipt.json"), rec)
        return rec

    def after(self, name, rec, r):
        d = os.path.join(self.work, name)
        if r["ok"] and name.rsplit(".", 1)[1] in OPTS:
            t = open(os.path.join(d, name + ".out"), encoding="utf-8", errors="replace").read(); p = Z.parse_out(t)
            open(os.path.join(d, name + "_final.xyz"), "w", encoding="ascii", newline="\n").write(xyz_text(p["geom"] or p["geom_last"], name))
        for n in os.listdir(d):                              # 큰 중간 파일은 남기지 않는다 (다시 만들 수 있다)
            if re.search(r"\.(tmp|gbw|densities|bibtex|ges|K_[A-Z]+|h|S|cpcm\w*|opt|engrad)(\.\d+)?$|\.tmp\.", n):
                try:
                    os.remove(os.path.join(d, n))
                except OSError:
                    pass
        rec.update(state="done" if r["ok"] else "failed", why=r["why"] or None, code=r["code"], summary={k: v for k, v in r.items() if k not in ("why", "code")})
        dump(os.path.join(d, "receipt.json"), rec); self.cur = None; self.board(job=None, job_sid=None, job_start=None)
        w = f"{(rec.get('wall_s') or 0) / 60:.1f} 분"
        say(f"  끝 {name}  {w}" + (f" · 상태 {r['state']}" if r.get("state") else "") + (f" · {r['말']}" if r.get("말") else "") if r["ok"] else f"  ⛔ {name}: {' · '.join(r['why'])}  ({w})")
        if not r["ok"] and r["code"] not in SOFT:
            for ln in [x.rstrip()[:150] for x in open(os.path.join(d, name + ".out"), encoding="utf-8", errors="replace") if x.strip()][-6:]:
                print("      |", ln, flush=True)

    def stop(self, rc, msg):
        self.mark("STOPPED.txt", msg); say("⛔ 멈춘다 — " + msg)
        return rc

    def probe(self, budget):
        """작은 라디칼 (금속 이온 + CO₂) 로 수준마다 하나 — 낱말 · 유전율 · 스핀 절 · 전이 상태 절이 우리 판독과 맞는지. → 멈출 까닭 또는 None."""
        a = [("Na", [0.0, 0.0, 0.0]), ("O", [2.05, 1.12, 0.0]), ("C", [2.50, 0.0, 0.0]), ("O", [2.05, -1.12, 0.0])]; E = {}
        for lv in ("g", "z", "v", "v10", "v65", "vf", "m", "vg", "mg", "x3", "x4", "c3"):
            n = f"probe.{lv}"; b = a if lv == "g" else read_xyz(os.path.join(self.work, "probe.g", "probe.g_final.xyz"))
            t = input_text(n, lv, 0, 2, b); old = Z.job_state(self.work, n)[0] == "done"; rec = self.one(n, t, 4, budget, big=lv[0] in "cx")
            f = os.path.join(self.work, n, n + ".out"); o = open(f, encoding="utf-8", errors="replace").read(); p = Z.parse_out(o); r = {"ok": False, "why": [], "code": None, "state": None}
            if not p["normal"] or rec.get("rc"):
                c, ko = Z.why_failed(o, p, rec.get("rc")); r.update(why=[ko], code=c)
            elif p["version"] != Z.VERSION:
                r.update(why=[f"ORCA 판이 {p['version']}"], code="version")
            elif lv[0] not in "cx" and (len(spin_block(o) or []) != 4):
                r.update(why=["스핀 절을 못 읽었다"], code="spin")
            elif LEV[lv][1] and not p["solv"]:
                r.update(why=["용매 절이 안 보인다"], code="solvent")
            elif lv in OPTS and (not p["freq"] or p["G"] is None or p["srot1"] is None or not (p["geom"] or p["geom_last"])):
                r.update(why=["진동 · 열화학 절을 못 읽었다"], code="hessian")
            else:
                r["ok"] = True; E[lv] = p["E_last"]
            if not old or not r["ok"]:                         # 다시 붙였을 때 끝난 프로브를 또 알리지 않는다
                self.after(n, rec, r)
            if not r["ok"]:
                return f"프로브 {n}: {r['why'][0]}"
        if not E["vg"] > E["v10"] > E["v"] > E["v65"]:
            return "유전율이 안 먹었다 (기체 > 10 > 30 > 65 차례로 내려가야 한다)"
        return None

    def again(self):
        """앞서 다른 까닭으로 적힌 실패를 지금 규칙으로 다시 읽어 영수증의 까닭을 고친다 (출력은 안 건드린다) — 감시 화면은 영수증만 본다."""
        for x in self.doc["starts"]:
            k = x["kind"] if x["kind"] in ("z", "t") else "g"; f = os.path.join(self.work, f"{x['id']}.{k}", "receipt.json"); rec = load(f)
            if rec and rec.get("state") == "failed" and rec.get("code") not in SOFT | TECH:
                r = self.read(x, k, rec)
                if r["code"] in ("cpscf", "abort"):
                    rec.update(앞의_까닭=[rec.get("code"), rec.get("why")], code=r["code"], why=r["why"]); dump(f, rec); say(f"  {x['id']}.{k}: {r['why'][0]}")

    def go(self, names=(), cap_h=None):
        for z in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(z, self.on_signal)
        todo = [s for s in self.doc["species"] if not names or s["name"] in names]
        if names and len(todo) != len(set(names)):
            raise Refuse(f"세트에 없는 종: {sorted(set(names) - set(self.sp))}")
        cores, load1, mem = Z.host_facts(); budget = Z.rank_budget(self.cap, cores, load1)
        spent = sum((load(os.path.join(self.work, d, "receipt.json")) or {}).get("wall_s") or 0 for d in os.listdir(self.work)) / 3600
        say(f"봉인 {self.seal[:16]} · {self.decision} · 물리 코어 {cores} · 부하 {load1:.1f} · 남은 메모리 {mem / 1024:.1f} GB → 랭크 상한 {budget} · 종 {len(todo)} · 지금까지 {spent:.1f} h" + (f" (상한 {cap_h:g} h)" if cap_h else ""))
        if budget < self.min_np:
            say(f"⛔ 기계가 바쁘다 — 비켜서 쓸 코어가 {max(0, budget)} 개뿐이다 (최소 {self.min_np}). 아무것도 시작하지 않았다."); return 3
        for n in ("END.txt", "STOPPED.txt"):
            if os.path.exists(os.path.join(self.work, n)):
                os.remove(os.path.join(self.work, n))
        self.board(pid=os.getpid(), start=Z.proc_start(os.getpid()), started=Z.now(), t0=time.time(), budget=budget, cores=cores, seal=self.seal, todo=[s["name"] for s in todo], cap_h=cap_h, species="probe", job=None)
        say("══ 프로브 ══"); w = self.probe(budget)
        if w:
            return self.stop(4, w)
        self.again(); skip, row_ = set(), 0
        for s, ref in [(s, False) for s in todo] + [(s, True) for s in todo if s.get("cc")]:
            if ref and not self.plan(s, True, skip):
                continue
            say(f"══ {s['name']}{' · 기준 계산' if ref else ''} ══"); self.board(species=s["name"]); ran = set()
            while True:
                nxt = self.plan(s, ref, skip)
                if not nxt:
                    break
                if cap_h and spent >= cap_h:
                    return self.stop(5, f"시간 상한 {cap_h:g} h 에 닿았다 (쓴 시간 {spent:.1f} h)")
                if Z.disk_free_gb(self.work) < 5:
                    return self.stop(4, "디스크 여유가 5 GB 가 안 된다")
                x, lv = nxt[0]; n, t = self.text(x, lv)
                if n in ran:
                    raise Refuse(f"{n}: 방금 끝난 잡이 안 읽힌다")
                ran.add(n); old = Z.job_state(self.work, n)[0] == "failed" and not self.retry; rec = self.one(n, t, len(self.sp[x["species"]]["atoms"]), budget, big=lv[0] in "cx"); r = self.read(x, lv, rec)
                self.after(n, rec, r); spent += 0 if old else (rec.get("wall_s") or 0) / 3600
                if r["code"] in TECH:
                    skip.add(n); row_ += not old; say(f"  ⚠ {n}: {r['why'][0]} — 이 계산만 못 낸 것으로 두고 나머지를 잇는다")
                    if row_ >= 2:
                        return self.stop(4, f"ORCA 가 잇달아 둘에서 스스로 꺼졌다 ({' · '.join(sorted(skip))}) — 이 화면을 보내 주세요")
                    continue
                row_ = 0; self.memo[n] = r
                if not r["ok"] and r["code"] not in SOFT:
                    return self.stop(4, f"{n}: {' · '.join(r['why'])}")
            T = self.table(s); ref or say(f"  {s['name']}: " + " · ".join(f"{k} {len(v)}" for k, v in sorted(T.items())))
        if skip:
            return self.stop(4, f"나머지는 다 끝났다. ORCA 가 스스로 꺼져 못 낸 계산 {len(skip)}: {' · '.join(sorted(skip))}")
        self.mark("END.txt", f"종 {len(todo)} 개 끝 · 쓴 시간 {spent:.1f} h"); say("══ 끝 ══")
        return 0


# ── 판정 (카드 2 · 4 절) ─────────────────────────────────────────────────────
def delta(k0):
    """빠르기가 k0 (s⁻¹) 이 되는 자유 에너지 장벽 (eV)."""
    return KT * math.log(KTH / k0)


def u_electron(E1, lam, d):
    """전자를 받는 단계의 장벽 (λ + ΔG)²/4λ 가 d 와 같아지는 전위. λ ≤ d 면 장벽 = ΔG."""
    return E1 + (2 * math.sqrt(lam * d) - lam if lam > d else d)


def energies(run, s):
    """종 하나 → {상태: [{id, dG, 수준마다 E}]} (낮은 것 먼저 · 한 점이 있는 것만)."""
    out = {}
    for k, x, i in run.chosen(s):
        g = run.row(x, run.glev(x)); d = {"id": x["id"], "dG": g["dG"], "G_g": g["G"], "꼴": g.get("꼴")}
        for lv in LEV:
            r = run.row(x, lv) if lv not in OPTS else None
            if r and r["ok"]:
                d[lv] = r["E"]
                if "E_hf" in r:
                    d[lv + "_hf"] = r["E_hf"]
        r = run.row(x, "lam"); d["lam"] = r["E"] if r and r["ok"] else None
        out.setdefault(k, []).append(d)
    return out


def low(L, lv):
    v = [(d[lv] + d["dG"], d) for d in L or [] if d.get(lv) is not None]
    return min(v, key=lambda t: t[0]) if v else (None, None)


def potentials(s, T, lv, lam_out, k0):
    """→ 시작 전위의 두 몫과 그 작은 쪽 (V vs 그 금속). 없는 것은 None."""
    Ea, d, (gp, dp) = RULE["Eabs"].get(s["cation"], 0.0), delta(k0), low(T.get("p"), lv); o = {"E1": None, "U1": None, "U2": None, "U_on": None, "결합": None, "장벽": {}, "끊긴_뒤": {}, "lam_in": None}
    if gp is None:
        return o
    gb, db = low(T.get("b"), lv)
    if gb is not None:
        o["E1"] = -(gb - gp) * EV - Ea; L = [d_ for d_ in T["b"] if d_.get("lam") is not None]
        if L and dp.get("v") is not None:
            o["lam_in"] = (L[0]["lam"] - dp["v"]) * EV; o["U1"] = u_electron(o["E1"], o["lam_in"] + lam_out, d)
    best = None
    for k, L in T.items():
        g, _ = low(L, lv)
        if g is None or k[0] not in "to":
            continue
        if k[0] == "o":
            o["끊긴_뒤"][k[2:]] = -(g - gp) * EV - Ea; continue
        top = g if gb is None else max(g, gb); o["장벽"][k[2:]] = (g - gb) * EV if gb is not None else None
        u = -(top - gp) * EV - Ea + d
        if best is None or u > best[0]:
            best = (u, k[2:])
    if best:
        o["U2"], o["결합"] = best
    if s.get("carbonyl") and o["U1"] is None:                  # 카보네이트에 닫힌 꼴이 없으면 (받자마자 끊기면) 전자를 받는 단계를 못 잰 것 — 시작 전위를 내지 않는다 (염은 고비만 본다)
        return o
    v = [x for x in (o["U1"], o["U2"]) if x is not None]
    o["U_on"] = min(v) if o["U2"] is not None else None
    return o


COMBO = [(lv, lo, k) for lv in ("v", "m", "v10", "v65") for lo in RULE["lam_out"] for k in RULE["k0"]]


def pair(A, B):
    """두 종의 시작 전위 차 — 앞이 +. main = 두 범함수 (ε 30 · 1 s⁻¹ · λ 두 값) 의 평균, 모든 조합에서 부호가 같고 문턱을 넘어야 '먼저'."""
    D = {c: (A[c]["U_on"] - B[c]["U_on"]) if A[c]["U_on"] is not None and B[c]["U_on"] is not None else None for c in COMBO}
    if any(v is None for v in D.values()):
        return {"판정": "아직", "main": None}
    M = [D[(lv, lo, RULE["k0"][0])] for lv in ("v", "m") for lo in RULE["lam_out"]]; main = sum(M) / len(M); same = all(v > 0 for v in D.values()) or all(v < 0 for v in D.values())
    w = "가르지 못한다" if not same or abs(main) <= RULE["order_V"] else "앞이 먼저" if main > 0 else "뒤가 먼저"
    return {"판정": w, "main": main, "폭": [min(D.values()), max(D.values())], "부호가_같다": same}


def cc_energy(d):
    """기체 상태의 기준 에너지 = HF (사중) + CCSD(T) 상관 (삼중) + MP2 상관을 삼중 · 사중에서 넓힌 몫."""
    if any(d.get(k) is None for k in ("c3", "c3_hf", "x3", "x3_hf", "x4", "x4_hf")):
        return None
    t, q = d["x3"] - d["x3_hf"], d["x4"] - d["x4_hf"]
    return d["x4_hf"] + d["c3"] - d["c3_hf"] + (64 * q - 27 * t) / 37 - t


def gates(run, res, tab):
    G, say_ = {}, lambda ok, t: ("넘음 · " if ok else "⛔ 벗어남 · ") + t
    # G0
    v = {}
    for n, want in RULE["g0"].items():
        s = run.sp.get("g0_" + n); R = [(r["G"], x["q"]) for x in run.starts.get("g0_" + n, []) for r in [run.row(x, run.glev(x))] if r and r["ok"] and r["state"] == "z"] if s else []
        g = {q: min(e for e, k in R if k == q) for q in {k for _, k in R}}
        if 0 in g and -1 in g:
            v[n] = -(g[-1] - g[0]) * EV - RULE["g0_ref"]
    if len(v) == len(RULE["g0"]):
        bad = [n for n in v if abs(v[n] - RULE["g0"][n]) > RULE["g0_tol"]]; G["G0"] = {"ok": not bad, "값": v, "말": say_(not bad, "맨 분자 넷의 환원 전위" + (f" ({' · '.join(bad)})" if bad else ""))}
    # 이온이 붙어 있나
    lone = [f"{n} {k}" for n, T in tab.items() if run.sp[n]["cation"] for k in T if k in ("p", "b") or k.startswith("t:") for d in T[k][:1] if float(((d.get("꼴") or {}).get("금속_이웃") or ["O 9"])[0].split()[1]) > RULE["touch"][run.sp[n]["cation"]]]
    if any(run.sp[n]["cation"] for n in tab):
        G["G5"] = {"ok": not lone, "값": lone, "말": say_(not lone, "금속 이온이 산소나 F 에 붙어 있다" + (f" — 아닌 것: {' · '.join(lone[:4])}" if lone else ""))}
    # 속껍질만 준 영향
    sh = {}
    for n, T in tab.items():
        for k in T:
            if k == "b" or k.startswith("t:"):
                a, p = T[k][0], (T.get("p") or [{}])[0]
                if all(d.get(q) is not None for d in (a, p) for q in ("v", "vf")):
                    sh[f"{n} {k}"] = ((a["vf"] - p["vf"]) - (a["v"] - p["v"])) * EV
    if sh:
        m = max(sh, key=lambda k: abs(sh[k])); ok = abs(sh[m]) <= RULE["core_err_V"]; G["속껍질"] = {"ok": ok, "값": sh, "말": say_(ok, f"이온의 바깥 함수를 뺀 영향 (가장 큰 것 {m})")}
    # G2 — 기준 계산과의 짝 오차
    E = {}
    for n, T in tab.items():
        if not run.sp[n].get("cc") or "p" not in T:
            continue
        tb = sorted((k for k in T if k.startswith("t:")), key=lambda k: T[k][0]["G_g"])[:1]
        for k in ["b"] * ("b" in T) + tb:
            a, p = T[k][0], T["p"][0]; ca, cp = cc_energy(a), cc_energy(p)
            if ca is not None and cp is not None and all(d.get(q) is not None for d in (a, p) for q in ("vg", "mg")):
                E[(n, k[0])] = {f: ((a[q] - p[q]) - (ca - cp)) * EV for f, q in (("v", "vg"), ("m", "mg"))}
    if len({n for n, _ in E}) >= 2:
        out = {}
        for f in ("v", "m"):
            P = {f"{a[0]} − {b[0]} ({a[1]})": E[a][f] - E[b][f] for a in E for b in E if a[1] == b[1] and a[0] < b[0]}; out[f] = {"짝": P, "ok": all(abs(x) <= RULE["pair_err_V"] for x in P.values())}
        ok = out["v"]["ok"] or out["m"]["ok"]; G["G2"] = {"ok": ok, "값": out, "말": say_(ok, "기준 계산과의 짝 오차 — " + " · ".join(f"{KO[f]} {'안' if out[f]['ok'] else '밖'}" for f in out))}
    # G3 — 잰 것
    c = ("v", RULE["lam_out"][0], RULE["k0"][0]); c2 = ("m",) + c[1:]
    if {"li_ec", "li_fec"} <= set(res) and all(res[n][q]["U_on"] is not None for n in ("li_ec", "li_fec") for q in (c, c2)):
        d = [res["li_fec"][q]["U_on"] - res["li_ec"][q]["U_on"] for q in (c, c2)]; ok = min(d) > 0; G["G3 FEC ↔ EC (Li)"] = {"ok": ok, "값": d, "말": say_(ok, "리튬에서 FEC 가 EC 보다 먼저 (잰 dQ/dV 와 같은 부호)")}
    if {"li_ec", "na_ec"} <= set(res) and all(res[n][q]["U_on"] is not None for n in ("li_ec", "na_ec") for q in (c, c2)):
        d = [(res["na_ec"][q]["U_on"] + RULE["Eabs"]["Na"]) - (res["li_ec"][q]["U_on"] + RULE["Eabs"]["Li"]) for q in (c, c2)]; ok = max(map(abs, d)) <= 0.15; G["G3 EC (Na ↔ Li)"] = {"ok": ok, "값": d, "말": say_(ok, "EC 의 시작이 두 이온에서 같은 절대 눈금으로 0.15 V 안")}
    return G


def analyse(run):
    tab, res, left = {}, {}, {}
    for s in run.doc["species"]:
        n = len(run.plan(s)); left[s["name"]] = n
        if n == 0 and not s["name"].startswith("g0_"):
            tab[s["name"]] = energies(run, s); res[s["name"]] = {c: potentials(s, tab[s["name"]], *c) for c in COMBO}
    P = {}
    for a in res:
        for b in res:
            if a < b and run.sp[a]["cation"] == run.sp[b]["cation"] and run.sp[a]["cation"]:
                P[f"{a} ↔ {b}"] = pair(res[a], res[b])
    return {"세트": run.seal, "단계": run.doc["단계"], "남은_잡": left, "상태": tab, "전위": {n: {" ".join(map(str, c)): v for c, v in r.items()} for n, r in res.items()}, "짝": P, "게이트": gates(run, res, tab)}


def words(A, run):
    L = [f"종 {len(A['남은_잡'])} · 다 끝난 것 {sum(v == 0 for v in A['남은_잡'].values())}"]
    for n, T in A["상태"].items():
        c = A["전위"][n][" ".join(map(str, COMBO[0]))]; L.append(f"  {n:10s} " + " · ".join(f"{k} {len(v)}" for k, v in sorted(T.items())) + f" · 가장 먼저 끊기는 결합 {c['결합'] or '못 찾음'} · 느린 단계 " + ("—" if c["U_on"] is None else "전자를 받는 쪽" if c["U1"] is not None and c["U1"] < c["U2"] else "결합이 끊기는 쪽"))
        if run.sp[n].get("carbonyl") and "b" not in T:
            L.append(f"  ⚠ {n}: 닫힌 꼴을 못 찾았다 (전자를 받자마자 끊기는지 본다) — 시작 전위를 내지 않는다")
    L += [f"  짝 {k}: {v['판정']}" for k, v in A["짝"].items()] + [f"  {k}: {g['말']}" for k, g in A["게이트"].items()]
    L += [f"  ⚠ {n}: {w}" for n, w in sorted(run.bad.items())]
    return L + ["(1 단계의 짝은 차례의 후보다 — 문장은 2 단계의 찬 껍질에서만 쓴다)" if A["단계"] == 1 else ""]


# ── 감시 ────────────────────────────────────────────────────────────────────
def status(root, work, width=150):
    L = [f"══ SIB 환원 차례 · ORCA (CPU) · 폴더 {os.path.basename(work.rstrip('/'))} · {Z.now()} ══"]; b = load(os.path.join(work, "RUNNER.json"))
    if b is None:
        return "\n".join(L + ["러너     아직 시작 전 (기록이 없다)"])
    end, stop = (os.path.exists(os.path.join(work, n)) for n in ("END.txt", "STOPPED.txt")); run = Z.alive(b.get("pid"), b.get("start")) and not end and not stop
    F = Run(root, work, look="fast"); spent = sum((load(os.path.join(work, n, "receipt.json")) or {}).get("wall_s") or 0 for n in os.listdir(work)) / 3600; warn, T, nd = [], [], 0
    L.append("러너     " + ("도는 중" if run else "끝" if end else "멈춤" if stop else "사라짐 — 끝 표시 없이 꺼졌다 (시작한 줄을 다시 붙이면 이어 돈다)") + f" · 시작 {b.get('started')} · 계산 시간 합 {spent:.1f}" + (f" / 상한 {b['cap_h']:g} h" if b.get("cap_h") else " h"))
    for s in F.doc["species"]:
        if s["name"] not in (b.get("todo") or []):
            continue
        X = F.starts.get(s["name"], []); done = [F.row(x, F.glev(x)) for x in X]; n1 = sum(r is not None for r in done); bad = sum(bool(r) and not r["ok"] for r in done); nxt = F.plan(s); nd += not nxt
        w = "끝" if not nxt else "진행" if run and b.get("species") == s["name"] else "멈춤" if n1 else "대기"
        T.append(f"  [{w}] {s['name']:<10s} 구조 {n1}/{len(X)}" + (f" (안 됨 {bad})" if bad else "") + (f" · 한 점 {len(nxt)} 남음" if n1 == len(X) and nxt else ""))
    L += [f"종       {nd}/{len(T)} 끝"] + T; n = b.get("job")
    if run and n:
        f = os.path.join(work, n, n + ".out"); t = open(f, encoding="utf-8", errors="replace").read() if os.path.exists(f) else ""; p = Z.parse_out(t); rec = load(os.path.join(work, n, "receipt.json")) or {}
        L.append(f"지금     {n} ({KO.get(n.rsplit('.', 1)[1], '')})" + (f" · 이완 {p['cycles']} 바퀴째" if p["cycles"] else "") + (f" · E {p['E_last']:.6f} Eh" if p["E_last"] is not None else "") + f" · {Z.hm(time.time() - rec.get('t0', time.time()))}")
        ps = Z.session_pids(b.get("job_sid")); L.append(f"CPU      ORCA {b.get('np')} 랭크 · 프로세스 {len(ps)} 개 · 합계 {Z.cpu_of(ps):.0f} %")
        if t and time.time() - os.path.getmtime(f) > 3600:
            warn.append("출력이 한 시간 넘게 그대로다 — CPU 줄이 0 % 근처면 멈춘 것이다")
    cores, load1, mem = Z.host_facts(); L.append(f"기계     부하 {load1:.1f} / 물리 코어 {cores} · 남은 메모리 {mem / 1024:.1f} GB"); L += [f"⚠        {w}" for w in warn]
    if end or stop:
        L.append(("끝       " if end else "멈춤     ") + open(os.path.join(work, "END.txt" if end else "STOPPED.txt"), encoding="utf-8").read().strip())
    return "\n".join(Z.cut(x, width) for x in L + ["판정     여기서는 안 한다 — 결과를 올린 뒤 읽는다 (규칙은 계산 전에 정했다 = 카드 2 · 4 절)"])


# ── 시험 ────────────────────────────────────────────────────────────────────
# 카보네이트 하나 (EC) + Na⁺ 의 네 꼴 — 모양만 쓴다 (에너지는 가짜 ORCA 가 지어낸다)
_E, ECX = "Na O C O C C O H H H H".split(), {}
for _k, _v in {
        "p": "0.000 0.000 0.024 -0.000 -0.000 2.304 -0.000 -0.000 3.501 0.740 -0.825 4.225 0.380 -0.655 5.610 -0.380 0.655 5.610 -0.740 0.825 4.225 1.286 -0.637 6.204 -0.228 -1.501 5.914 -1.285 0.637 6.204 0.228 1.501 5.914",
        "b": "1.187 1.145 2.498 -1.171 -1.144 2.425 -0.516 -0.501 3.272 0.311 -1.297 4.164 0.489 -0.565 5.357 -0.373 0.687 5.177 -1.283 0.335 4.164 1.545 -0.333 5.521 0.149 -1.172 6.194 -0.922 0.964 6.073 0.228 1.559 4.889",
        "t": "1.179 1.132 2.513 -1.229 -1.080 2.367 -0.519 -0.527 3.248 0.324 -1.382 4.004 0.521 -0.491 5.500 -0.371 0.694 5.184 -1.277 0.271 4.199 1.591 -0.324 5.582 0.148 -1.194 6.230 -0.936 1.017 6.057 0.212 1.563 4.851",
        "o": "1.868 0.916 3.266 -1.727 -1.129 2.497 -0.870 -0.753 3.288 0.344 -0.994 3.289 0.646 -0.300 5.634 -0.373 0.649 5.157 -1.361 0.026 4.312 1.702 -0.122 5.583 0.335 -1.201 6.116 -0.976 1.073 5.968 0.055 1.514 4.625",
}.items():
    _f = [float(x) for x in _v.split()]; ECX[_k] = [(e, _f[3 * i:3 * i + 3]) for i, e in enumerate(_E)]


def test_set(d, mk):
    """시험 세트: na_ec · na_fec (같은 모양 · 에너지만 다르다) · G0 하나."""
    os.makedirs(os.path.join(d, "starts")); A = [e for e, _ in ECX["p"]]; o, c, a, b = 1, 2, 3, 6; bonds = {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}
    sp = [{"name": n, "말": n, "mol_name": n[3:], "cation": "Na", "atoms": A, "metal": [0], "mol": list(range(1, len(A))), "env": [], "carbonyl": [o, c, a, b], "bonds": bonds, "same": {}, "core": True, "cc": cc} for n, cc in mk]
    st = []
    for s in sp:
        for k, bond, q, m, src in (("p", None, 1, 1, "p"), ("p", None, 1, 1, "p"), ("b", None, 0, 2, "b"), ("b", None, 0, 2, "b"), ("t", "e1", 0, 2, "t"), ("t", "c1", 0, 2, "t"), ("o", "e1", 0, 2, "o")):
            i = f"{s['name']}__{k}{1 + sum(x['species'] == s['name'] and x['kind'] == k for x in st)}" + (f"_{bond}" if bond else ""); open(os.path.join(d, "starts", i + ".xyz"), "w", encoding="ascii", newline="\n").write(xyz_text(ECX[src], i)); st.append({"id": i, "species": s["name"], "kind": k, "bond": bond, "q": q, "mult": m})
    dump(os.path.join(d, "SET.json"), {"schema": "sib_red_set/v1", "단계": 1, "rule": RULE, "species": sp, "starts": st})
    return seal(d)


def selftest():
    global approved, CARD
    ok = bad = 0; real = approved, CARD, Z.LEDGER; keep = dict(os.environ); T = tempfile.mkdtemp(prefix="sib_red_"); orig = signal.getsignal(signal.SIGTERM)

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = (ok + 1, bad) if c else (ok, bad + 1)

    def refuse(f, w=""):
        try:
            f(); return False
        except Refuse as e:
            return w in str(e)
    try:
        S = os.path.join(T, "set"); h = test_set(S, [("na_ec", True), ("na_fec", True)]); d, h2 = check(S)
        chk(h == h2 and len(d["starts"]) == 14, "세트를 짓고 봉인을 대조한다")
        f = os.path.join(S, "starts", "na_ec__b1.xyz"); t0 = open(f).read(); open(f, "w").write(t0.replace("Na", "Li", 1)); chk(refuse(lambda: check(S), "바뀌었다"), "봉인한 시작 구조가 바뀌면 거부한다"); open(f, "w").write(t0)
        open(os.path.join(S, "starts", "x.xyz"), "w").write("0\n\n"); chk(refuse(lambda: check(S), "목록"), "봉인에 없는 파일이 끼면 거부한다"); os.remove(os.path.join(S, "starts", "x.xyz"))
        D = load(os.path.join(S, "SET.json"))
        for w, g in (("전자 수", lambda x: x["starts"][2].update(q=1)), ("규칙", lambda x: x["rule"].update(order_V=0.05)), ("안 맞는다", lambda x: x["species"][0]["atoms"].reverse())):
            B = os.path.join(T, "bad"); shutil.rmtree(B, ignore_errors=True); shutil.copytree(S, B); y = json.loads(json.dumps(D)); g(y); dump(os.path.join(B, "SET.json"), y); seal(B); chk(refuse(lambda: check(B), w), f"세트의 잘못을 잡는다 ({w})")
        # 입력
        A = ECX["b"]; t = input_text("n", "v", 0, 2, A); u = input_text("n", "vf", 0, 2, A); l_ = input_text("n", "lam", 1, 1, A)
        chk("! UKS wB97X-V def2-TZVPPD TightSCF DEFGRID3 CPCM\n%cpcm epsilon 30.0 refrac 1.40 end\n%basis\n  newgto Na\n    S 7\n      1 26041.10992700 0.000618063428\n" in t and "* xyz 0 2\n" in t, "입력: 범함수 · 유전율 · 이온의 속껍질 함수")
        chk("newgto" not in u and "newgto Na" in l_ and "UKS" not in l_ and "* xyz 1 1\n" in l_, "온전한 기저 (vf) 에는 속껍질 절이 없고, 꺾인 꼴의 +1 은 닫힌 껍질이다")
        chk("OptTS" in input_text("n", "t", 0, 2, A) and "Calc_Hess true" in input_text("n", "t", 0, 2, A) and "CPCM" not in input_text("n", "x4", 0, 2, A) and "UHF" in input_text("n", "x4", 0, 2, A), "전이 상태와 기체 기준 계산의 낱말")
        chk("SMD(ACETONE)" in input_text("n", "z", -1, 2, A) and "newgto" not in input_text("n", "z", -1, 2, [x for x in A if x[0] != "Na"]) and all(ord(c) < 127 for lv in LEV for c in input_text("n", lv, 0, 2, A)), "G0 의 낱말 · 입력은 ASCII 뿐")
        same = lambda k, *w: input_text("n", NUM[k], 0, 2, A).replace("NumFreq", "Freq").replace(" NumHess true", "") == input_text("n", k, 0, 2, A) and all(x in input_text("n", NUM[k], 0, 2, A) for x in w)
        chk(same("g", " NumFreq ") and same("z", " NumFreq\n") and same("t", " NumFreq ", "%geom Calc_Hess true NumHess true Recalc_Hess 10 MaxIter 150 end") and " Freq" not in input_text("n", "tn", 0, 2, A), "수치 진동의 입력은 진동을 내는 낱말만 다르다")
        # 판독
        tx = "LOEWDIN ATOMIC CHARGES AND SPIN POPULATIONS\n-----\n   0 Na:    0.9    0.10\n   1 C :   -0.2   -0.05\nSum"; chk(spin_block(tx) == [0.10, -0.05] and spin_block(tx + "\n" + tx.replace("0.10", "0.90")) == [0.90, -0.05] and spin_block("LOEWDIN ATOMIC CHARGES\n---\n 0 Na: 0.9") is None, "스핀 절을 읽는다 (없으면 없다고 한다)")
        sp0 = "*** FINAL ENERGY EVALUATION AT THE STATIONARY POINT ***\n"; chk(spin_block(tx.replace("0.10", "0.30") + "\n" + sp0 + tx + "\n" + tx.replace("0.10", "9.00"), True) == [0.10, -0.05] and spin_block(tx, True) is None and spin_block(tx + sp0, True) is None, "수치 진동: 정류점 바로 뒤의 스핀 절을 읽는다 (옮긴 구조의 것도 · 그 앞의 것도 아니다)")
        s = d["species"][0]; n = len(A); on = lambda i: [1.0 if k == i else 0.0 for k in range(n)]; X = lambda k, b=None, m=2: {"kind": k, "bond": b, "mult": m}; hi = [50.0] * 3
        chk(state_of(s, X("p", m=1), shape(s, ECX["p"]), hi)[0] == "p" and state_of(s, X("b"), shape(s, ECX["b"], on(2)), hi)[0] == "b", "상태: 전자를 받기 전 · 카보닐에 앉은 닫힌 꼴")
        chk(state_of(s, X("b"), shape(s, ECX["p"], on(0)), hi)[0] == "a" and state_of(s, X("b"), shape(s, ECX["o"], on(4)), hi)[0] == "o:e1", "상태: 이온에 앉은 것 · 끊긴 것은 시작 이름과 상관없이 갈린다")
        half = [0.45 if k in (0, 2) else 0.0 for k in range(n)]; chk(state_of(s, X("b"), shape(s, ECX["b"], half), hi)[0] == "x" and state_of(s, X("b"), shape(s, ECX["p"], on(2)), hi)[0] == "x" and state_of(s, X("b"), shape(s, ECX["b"], on(2)), [-60.0, 50.0])[0] == "x", "갈라 앉은 전자 · 평평한 카보닐 · 극소가 아닌 것은 쓰지 않는다")
        v = [[0.0] * 3 for _ in range(n)]; P = [p for _, p in ECX["t"]]; v[3] = [P[3][k] - P[4][k] for k in range(3)]; w2 = [[0.0] * 3 for _ in range(n)]; w2[6] = [P[6][k] - P[2][k] for k in range(3)]; sh = shape(s, ECX["t"], on(2))
        chk(state_of(s, X("t", "e1"), sh, [-400.0, 50.0], v, ECX["t"]) == ("t:e1", None) and state_of(s, X("t", "e1"), sh, [-400.0, 50.0], w2, ECX["t"])[0] == "t:c2", "고비: 떨림에서 가장 많이 늘어나는 결합이 이름이 된다")
        chk(state_of(s, X("t", "e1"), sh, [-400.0, -90.0], v, ECX["t"])[0] == "x" and state_of(s, X("t", "e1"), sh, [-60.0, 50.0], v, ECX["t"])[0] == "x" and state_of(s, X("t", "e1"), sh, [30.0, 50.0], v, ECX["t"])[0] == "x", "고비: 허수가 둘이거나 작거나 없으면 쓰지 않는다")
        # 셈
        chk(abs(delta(1.0) - 0.7568) < 2e-4 and abs(delta(0.01) - 0.8751) < 2e-4, "빠르기 1 s⁻¹ 의 장벽 0.757 eV · 10⁻² 는 0.875")
        lam, D1 = 2.0, delta(1.0); u1 = u_electron(0.3, lam, D1); dg = u1 - 0.3; chk(abs((lam + dg) ** 2 / (4 * lam) - D1) < 1e-9 and abs(u_electron(0.3, 0.5, D1) - (0.3 + D1)) < 1e-12, "전자를 받는 단계의 식: 장벽이 0.757 eV 가 되는 자리 · λ 가 작으면 그대로")
        H = lambda f, X: f + 0.3 / X ** 3; r = {"c3": -9.0 + H(-1.0, 3) - 0.05, "c3_hf": -9.0, "x3": -9.0 + H(-1.0, 3), "x3_hf": -9.0, "x4": -9.1 + H(-1.0, 4), "x4_hf": -9.1}
        chk(abs(cc_energy(r) - (-9.1 - 1.0 - 0.05)) < 1e-9 and cc_energy(dict(r, x4=None)) is None, "기준 에너지: 상관을 삼중 · 사중에서 넓히고 사중의 하트리–폭을 쓴다 · 하나라도 없으면 내지 않는다")
        # 게이트
        class Q:
            row = staticmethod(lambda x, lv: x.get(lv)); glev = staticmethod(lambda x: "zn" if "zn" in x else "z")

        def g0(shift=0.0, only=None):
            q = Q(); q.sp = {"g0_" + n: {"name": n} for n in RULE["g0"] if n != only}; q.starts = {k: [{"q": 0, "z": {"ok": True, "state": "z", "G": 0.0}}, {"q": -1, "z": {"ok": True, "state": "z", "G": -(RULE["g0"][k[3:]] + RULE["g0_ref"] + (shift if k == "g0_fec" else 0)) / EV}}, {"q": -1, "z": {"ok": True, "state": "zo", "G": -9.0}}, {"q": -1, "z": {"ok": False, "state": "x", "G": -9.9}}] for k in q.sp}
            return gates(q, {}, {}).get("G0")
        chk(g0()["ok"] and g0(0.07)["ok"] and not g0(0.09)["ok"] and not g0(-0.09)["ok"] and g0(only="fec") is None, "G0: 문헌의 네 전위 · 0.08 V 를 벗어나면 잡는다 · 끊긴 음이온은 견주지 않는다 · 하나라도 없으면 말하지 않는다")
        q = Q(); q.sp = {"g0_" + n: {"name": n} for n in RULE["g0"]}; no = {"ok": False, "code": "cpscf", "state": None, "G": None}; q.starts = {k: [{"q": 0, "z": no, "zn": {"ok": True, "state": "z", "G": 0.0}}, {"q": -1, "z": no, "zn": {"ok": True, "state": "z", "G": -(RULE["g0"][k[3:]] + RULE["g0_ref"]) / EV}}] for k in q.sp}; chk(gates(q, {}, {})["G0"]["ok"], "G0: 수치 진동으로 낸 분자도 센다")
        q = Q(); q.sp = {n: {"cation": n[:2].title(), "cc": True} for n in ("na_ec", "na_fec", "li_ec", "li_fec")}; q.starts = {}; U = lambda **k: {n: {c: {"U_on": v} for c in COMBO} for n, v in k.items()}
        g = gates(q, U(li_ec=0.2, li_fec=0.6, na_ec=-0.1), {}); chk(g["G3 FEC ↔ EC (Li)"]["ok"] and g["G3 EC (Na ↔ Li)"]["ok"], "G3: 잰 것과 맞는 부호와 이동은 넘는다")
        g = gates(q, U(li_ec=0.6, li_fec=0.2, na_ec=0.6), {}); chk(not g["G3 FEC ↔ EC (Li)"]["ok"] and not g["G3 EC (Na ↔ Li)"]["ok"] and "⛔" in g["G3 EC (Na ↔ Li)"]["말"], "G3: 거꾸로이거나 0.15 V 넘게 옮겨 가면 잡는다")
        sh = lambda d, m="Na": {"꼴": {"금속_이웃": [f"O1 {d:.2f}", "O6 4.00"]}, "v": 0.0, "vf": 0.0, "G_g": 0.0}
        T_ = {"na_ec": {"p": [sh(2.1)], "b": [sh(2.2)], "t:e1": [sh(2.3)], "o:e1": [sh(9.0)]}}; g = gates(q, {}, T_); chk(g["G5"]["ok"] and g["속껍질"]["ok"], "G5: 이온이 산소에 붙어 있으면 넘는다 (끊긴 뒤의 꼴은 안 본다)")
        T_["na_ec"]["b"] = [dict(sh(2.7), vf=-0.055 / EV)]; g = gates(q, {}, T_); chk(not g["G5"]["ok"] and "na_ec b" in g["G5"]["말"] and not g["속껍질"]["ok"] and gates(q, {}, {"li_ec": {"p": [sh(2.4)]}})["G5"]["ok"] is False, "G5: 떨어져 있으면 잡는다 (Na 2.6 · Li 2.3 Å) · 바깥 함수를 뺀 영향이 0.05 V 를 넘으면 잡는다")
        cc = lambda e, v, m: dict(sh(2.1), c3=e, c3_hf=0.0, x3=0.0, x3_hf=0.0, x4=0.0, x4_hf=0.0, vg=e + v / EV, mg=e + m / EV)
        g = lambda dv, dm: gates(q, {}, {"na_ec": {"p": [cc(0, 0, 0)], "b": [cc(-1, 0.3, 0.3)]}, "na_fec": {"p": [cc(0, 0, 0)], "b": [cc(-2, 0.3 + dv, 0.3 + dm)]}})["G2"]
        chk(g(0.09, 0.0)["ok"] and g(0.11, 0.0)["ok"] and g(0.11, 0.0)["값"]["v"]["ok"] is False and not g(0.11, -0.11)["ok"], "G2: 분자마다 같은 오차는 짝에서 지워진다 · 한 범함수만 벗어나면 그것만 빼고 · 둘 다면 멈춘다")
        # 돌리기
        def host(x="cores=10,load=1.0,mem=60000,disk=100"):
            os.environ["ZN_ORCA_TEST_HOST"] = x
        host(); orca = Z.fake_install(os.path.join(T, "inst")); fk = os.path.join(HERE, "fake_red.py"); open(orca, "w").write(f"#!/usr/bin/env bash\nexec {sys.executable} -B {fk} \"$@\"\n"); os.environ["PATH"] = os.path.join(T, "inst", "bin") + os.pathsep + os.environ["PATH"]
        plan_f, log_f = os.path.join(T, "plan.json"), os.path.join(T, "log"); os.environ.update(FAKE_RED=plan_f, FAKE_RED_LOG=log_f); spin = {k: [1.0 if i == j else 0.0 for i in range(n)] for k, j in (("b", 2), ("t", 2), ("o", 4))}
        kcal = 1 / KCAL

        def world(eb, et, eo, dm=0.0, up=6.0):
            """종마다 (b · t · o 의 높이 kcal/mol) — 둘째 구조는 3, 둘째 고비 (c1) 는 up 만큼 위."""
            Q = {"probe": {"스핀": [0.0, 0.0, 1.0, 0.0]}}
            for sp_, b_, t_, o_ in (("na_ec", eb[0], et[0], eo[0]), ("na_fec", eb[1], et[1], eo[1])):
                Q[f"{sp_}__p1"] = {"E": 0.0}; Q[f"{sp_}__p2"] = {"E": 3 * kcal}; Q[f"{sp_}__b1"] = {"E": b_ * kcal, "스핀": spin["b"], "수준": {"lam": (40 - b_) * kcal}}; Q[f"{sp_}__b2"] = {"E": (b_ + 3) * kcal, "스핀": spin["b"]}
                Q[f"{sp_}__t1_e1"] = {"E": t_ * kcal, "스핀": spin["t"], "떨림": [3, 4]}; Q[f"{sp_}__t2_c1"] = {"E": (t_ + up) * kcal, "스핀": spin["t"], "떨림": [2, 3]}; Q[f"{sp_}__o1_e1"] = {"E": o_ * kcal, "스핀": spin["o"]}
            for k in Q:
                if k.startswith("na_fec") and dm:
                    Q[k].setdefault("수준", {})["m"] = dm * kcal * (not k.startswith("na_fec__p"))
            return Q

        def go(W, Q, retry=False, cap_h=None, names=()):
            dump(plan_f, Q); r = Runner(S, W, orca, retry=retry)
            try:
                return r.go(names, cap_h)
            finally:
                r.unlock()
        approved = lambda: DECISION  # noqa: E731
        so, sys.stdout = sys.stdout, open(os.path.join(T, "screen.txt"), "w")
        try:
            W = os.path.join(T, "w1"); rc = go(W, world((-35, -45), (-28, -43), (-60, -62)))
        finally:
            sys.stdout.close(); sys.stdout = so
        scr = open(os.path.join(T, "screen.txt")).read(); names = open(log_f).read().split()
        chk(rc == 0 and "══ 끝 ══" in scr and len(names) == len(set(names)), f"가짜 ORCA 로 두 종을 끝까지 돈다 (잡 {len(names)} · 같은 잡을 두 번 안 돈다)")
        chk(names[:3] == ["probe.g", "probe.z", "probe.v"] and "na_ec__b1.lam" in names and "na_ec__b2.v" not in names and "na_ec__p1.c3" in names and "na_ec__o1_e1.c3" not in names and "na_ec__t1_e1.c3" in names and "na_ec__t2_c1.c3" not in names and "na_ec__o1_e1.v10" not in names, "차례: 프로브 먼저 · 낮은 것만 한 점 · 기준 계산은 p · b · 가장 낮은 고비만")
        ref_ = [i for i, x in enumerate(names) if x.rsplit(".", 1)[1] in REF and not x.startswith("probe")]; chk(min(ref_) == len(names) - len(ref_), "차례: 기준 계산은 모든 종의 나머지가 끝난 뒤에")
        R = Run(S, W, look="read"); A_ = analyse(R); c0 = " ".join(map(str, COMBO[0])); e, f_ = A_["전위"]["na_ec"][c0], A_["전위"]["na_fec"][c0]
        want = 35 * kcal * EV - 1.73; tt, pp = A_["상태"]["na_ec"]["t:e1"][0], A_["상태"]["na_ec"]["p"][0]; chk(abs(pp["dG"] - (sum(60 + 3000 * k / (3 * n) for k in range(3 * n - 6)) * 0.5 / 219474.63 + 0.0038 - 0.045)) < 2e-6, "열 보정: 대칭수의 몫을 되돌린다"); chk(abs(e["E1"] - want) < 1e-6 and abs(tt["v"] - pp["v"] + 28 * kcal) < 1e-9 and abs(e["U2"] - (28 * kcal * EV - (tt["dG"] - pp["dG"]) * EV - 1.73 + D1)) < 1e-6 and tt["dG"] < pp["dG"] - 1e-3 and e["결합"] == "e1", "셈: 닫힌 꼴의 값과 결합이 끊기는 단계의 시작 전위 (열 보정까지)")
        chk(abs(e["lam_in"] - 40 * kcal * EV) < 2e-3 and abs(e["U1"] - u_electron(e["E1"], e["lam_in"] + 0.5, D1)) < 1e-9 and abs(e["U_on"] - min(e["U1"], e["U2"])) < 1e-12, "셈: 전자를 받는 단계와 느린 쪽 고르기")
        p_ = A_["짝"]["na_ec ↔ na_fec"]; chk(p_["판정"] == "뒤가 먼저" and p_["main"] < -0.15 and f_["U_on"] > e["U_on"], "짝: 문턱을 넘고 부호가 다 같으면 '먼저'")
        chk(A_["게이트"]["속껍질"]["ok"] and A_["게이트"]["G2"]["ok"] and all(v == 0 for v in A_["남은_잡"].values()), "게이트: 속껍질 · 기준 계산과의 짝 오차")
        L = "\n".join(words(A_, R)); chk("뒤가 먼저" in L and not re.search(r"-?\d+\.\d{2,}", L), "화면에는 말만 나온다 (숫자는 JSON 에)")
        st_ = status(S, W); chk("종       2/2 끝" in st_ and "끝       " in st_, "감시 화면: 다 끝났을 때")

        def quiet(f):
            so_, sys.stdout = sys.stdout, open(os.path.join(T, "s2.txt"), "w")
            try:
                r = f()
            finally:
                sys.stdout.close(); sys.stdout = so_
            return r, open(os.path.join(T, "s2.txt")).read()
        # 고비가 닫힌 꼴보다 낮거나 둘째 결합이 더 쉬우면
        W = os.path.join(T, "w10"); quiet(lambda: go(W, world((-35, -45), (-37, -43), (-60, -62), up=-1.0), names=("na_ec",))); x = analyse(Run(S, W, look="read"))["전위"]["na_ec"][c0]; chk(x["결합"] == "c1" and abs(x["U2"] - (x["E1"] + D1)) < 1e-6, "셈: 가장 쉬운 결합을 쓰고, 고비가 닫힌 꼴보다 낮으면 닫힌 꼴의 높이로 막는다")
        # 끝나지 않은 구조가 있으면 한 점보다 먼저
        W2 = os.path.join(T, "w11"); shutil.copytree(W, W2); [shutil.rmtree(os.path.join(W2, x)) for x in ("na_ec__o1_e1.g", "na_ec__p1.v")]; R = Run(S, W2, look="read"); chk([(x["id"], lv) for x, lv in R.plan(R.sp["na_ec"])] == [("na_ec__o1_e1", "g")], "차례: 안 끝난 구조가 있으면 그것부터")

        def alter(name, a_, b_):
            """끝난 출력의 글을 바꾸고 영수증의 지문을 지운다 — 지문 말고 읽는 규칙이 잡는지."""
            f = os.path.join(W, name, name + ".out"); x = open(f).read(); assert a_ in x; open(f, "w").write(x.replace(a_, b_)); r = load(os.path.join(W, name, "receipt.json")); k = r.pop("out_sha256"); dump(os.path.join(W, name, "receipt.json"), r); q = Run(S, W, look="read"); q.row(next(s_ for s_ in q.doc["starts"] if name.startswith(s_["id"] + ".")), name.rsplit(".", 1)[1]); open(f, "w").write(x); dump(os.path.join(W, name, "receipt.json"), dict(r, out_sha256=k)); return q.bad.get(name, "")
        chk("판이 6.0.0" in alter("na_ec__b1.v", "Program Version 6.1.1", "Program Version 6.0.0") and "유전율이 80.4" in alter("na_ec__b1.v", "30.0000", "80.4000") and "진동" in alter("na_ec__b1.g", "VIBRATIONAL FREQUENCIES", "x") and "스핀" in alter("na_ec__b1.g", "AND SPIN POPULATIONS", "x") and "용매" in alter("na_ec__b1.v", "CPCM SOLVATION MODEL", "x"), "끝난 잡의 출력에서 판 · 유전율 · 진동 · 스핀 · 용매 절을 저마다 본다")
        # 차가 작거나 범함수가 갈리면
        W = os.path.join(T, "w2"); quiet(lambda: go(W, world((-35, -36), (-28, -30), (-60, -62)))); p_ = analyse(Run(S, W, look="read"))["짝"]["na_ec ↔ na_fec"]; chk(p_["판정"] == "가르지 못한다" and p_["부호가_같다"], "짝: 부호는 같아도 문턱 아래면 가르지 못한다")
        W = os.path.join(T, "w3"); quiet(lambda: go(W, world((-35, -45), (-28, -43), (-60, -62), dm=20.0))); q_ = analyse(Run(S, W, look="read")); chk(q_["짝"]["na_ec ↔ na_fec"]["판정"] == "가르지 못한다" and not q_["짝"]["na_ec ↔ na_fec"]["부호가_같다"], "짝: 범함수끼리 부호가 갈리면 가르지 못한다")
        # 상한
        Q_ = world((-35, -45), (-28, -43), (-60, -62)); Q_["na_ec__p1.g"] = {"모드": "slow"}; W = os.path.join(T, "w6"); (rc, t) = quiet(lambda: go(W, Q_, cap_h=5e-5)); chk(rc == 5 and "시간 상한" in open(os.path.join(W, "STOPPED.txt")).read() and not os.path.exists(os.path.join(W, "na_ec__o1_e1.g")), "시간 상한에 닿으면 멈추고 기다린다")
        # 닫힌 꼴이 없는 분자
        Q_ = world((-35, -45), (-28, -43), (-60, -62)); Q_["na_ec__b1.g"] = Q_["na_ec__b2.g"] = {"모드": "noopt"}; W = os.path.join(T, "w9"); quiet(lambda: go(W, Q_, names=("na_ec",))); R = Run(S, W, look="read"); A_ = analyse(R); x = A_["전위"]["na_ec"][c0]; chk(x["U2"] is not None and x["U1"] is None and x["U_on"] is None and "닫힌 꼴을 못 찾았다" in "\n".join(words(A_, R)), "카보네이트에 닫힌 꼴이 없으면 시작 전위를 내지 않고 알린다")
        chk(potentials({"cation": "Na", "carbonyl": None}, {"p": [{"dG": 0.0, "v": 0.0}], "t:f1": [{"dG": 0.0, "v": -0.05}]}, "v", 0.5, 1.0)["U_on"] is not None, "염은 닫힌 꼴 없이 고비만으로 낸다")
        # 온전한 기저의 한 점에서 전자가 이온으로 옮겨 앉으면 그 점만 버린다
        Q_ = world((-35, -45), (-28, -43), (-60, -62)); Q_["na_ec__b1.vf"] = {"E": -40 * kcal, "스핀": [1.0] + [0.0] * (n - 1)}; W = os.path.join(T, "w8"); (rc, t) = quiet(lambda: go(W, Q_, names=("na_ec",))); A_ = analyse(Run(S, W, look="read")); chk(rc == 0 and "옮겨 앉았다" in t and "vf" not in A_["상태"]["na_ec"]["b"][0] and "na_ec b" not in A_["게이트"]["속껍질"]["값"] and A_["전위"]["na_ec"][c0]["U_on"] is not None, "한 점에서 전자가 이온으로 옮겨 앉으면 그 값을 안 쓴다 (나머지는 산다)")
        # 버리는 것과 멈추는 것
        Q = world((-35, -45), (-28, -43), (-60, -62)); Q["na_ec__b2.g"] = {"모드": "noopt"}; Q["na_ec__t1_e1.t"] = {"모드": "two", "스핀": spin["t"], "떨림": [3, 4]}; Q["na_ec__t2_c1.t"] = {"모드": "noopt"}; W = os.path.join(T, "w4"); (rc, t), _ = quiet(lambda: go(W, Q, names=("na_ec",))), None
        A_ = analyse(Run(S, W, look="read")); chk(rc == 0 and "이완이 안 끝났다" in t or "이완 미수렴" in t and A_["전위"]["na_ec"][c0]["U2"] is None and A_["전위"]["na_ec"][c0]["U_on"] is None, "안 풀린 구조와 고비가 아닌 것은 버리고 이어 간다 · 고비가 없으면 시작 전위를 안 낸다")
        Q = world((-35, -45), (-28, -43), (-60, -62)); Q["na_ec__b1.v"] = {"모드": "mpi", "스핀": spin["b"]}; W = os.path.join(T, "w5"); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); chk(rc == 4 and "MPI" in t and "MPI" in open(os.path.join(W, "STOPPED.txt")).read(), "기계 탓의 실패는 조용히 버리지 않고 멈춘다")
        k0 = len(open(log_f).read().split()); (rc, t) = quiet(lambda: go(W, world((-35, -45), (-28, -43), (-60, -62)), retry=True, names=("na_ec",))); new = open(log_f).read().split()[k0:]; chk(rc == 0 and new[0] == "na_ec__b1.v" and "probe.g" not in new, "고친 뒤 --retry 로 멈춘 잡부터 잇는다 (끝난 것은 다시 안 돈다)")
        # 해석적 진동의 식이 안 풀려 꺼지는 시작 → 같은 수준의 수치 진동으로
        Q0 = world((-35, -45), (-28, -43), (-60, -62)); Q = json.loads(json.dumps(Q0)); [Q[k].update(모드="cpscf") for k in ("na_ec__b1", "na_ec__t1_e1")]; W = os.path.join(T, "w13"); k0 = len(open(log_f).read().split()); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); new = open(log_f).read().split()[k0:]
        R = Run(S, W, look="read"); A_ = analyse(R); W0 = os.path.join(T, "w14"); quiet(lambda: go(W0, Q0, names=("na_ec",))); B_ = analyse(Run(S, W0, look="read")); same = lambda a, b: json.dumps(a["전위"], sort_keys=True) == json.dumps(b["전위"], sort_keys=True) and json.dumps(a["상태"], sort_keys=True) == json.dumps(b["상태"], sort_keys=True)
        chk(rc == 0 and new.count("na_ec__b1.g") == new.count("na_ec__b1.gn") == new.count("na_ec__t1_e1.tn") == 1 and "na_ec__b2.gn" not in new and new.index("na_ec__b1.gn") == new.index("na_ec__b1.g") + 1 and os.path.exists(os.path.join(W, "END.txt")), "진동의 식이 안 풀려 꺼진 시작만 수치 진동으로 바로 다시 낸다 (멈추지 않는다)")
        chk(same(A_, B_) and A_["상태"]["na_ec"]["b"][0]["id"] == "na_ec__b1" and R.gname(D["starts"][2]) == "na_ec__b1.gn", "수치 진동으로 낸 것도 같은 값으로 읽힌다 (뒤에 이어지는 옮긴 구조의 에너지 · 스핀을 집지 않는다)")
        chk("구조 7/7 " not in status(S, W) and "구조 7/7" in status(S, W) and "안 됨" not in status(S, W), "감시 화면: 수치 진동으로 다시 낸 것은 '안 됨' 으로 세지 않는다")
        # 옛 도구가 남긴 까닭 (hessian · unknown) 은 다시 읽어 고친다 — 다시 돌리지 않고 수치 진동으로 잇는다
        W2 = os.path.join(T, "w15"); shutil.copytree(W, W2); [shutil.rmtree(os.path.join(W2, x)) for x in os.listdir(W2) if x.endswith((".gn", ".tn")) or x.rsplit(".", 1)[-1] in ("v", "m", "vf", "v10", "v65", "lam", *REF) and x.startswith("na_ec")]; os.remove(os.path.join(W2, "END.txt")); open(os.path.join(W2, "STOPPED.txt"), "w").write("x")
        for j, c_, y_ in (("na_ec__b1.g", "hessian", "이완은 됐는데 진동수 절이 없다"), ("na_ec__t1_e1.t", "unknown", "정상 종료 줄이 없다")):
            f = os.path.join(W2, j, "receipt.json"); r = load(f); r.update(code=c_, why=[y_]); dump(f, r)
        st0 = status(S, W2); k0 = len(open(log_f).read().split()); (rc, t) = quiet(lambda: go(W2, Q, names=("na_ec",))); new = open(log_f).read().split()[k0:]; r = load(os.path.join(W2, "na_ec__b1.g", "receipt.json"))
        chk("[멈춤] na_ec" in st0 and rc == 0 and sorted(new[:2]) == ["na_ec__b1.gn", "na_ec__t1_e1.tn"] and "na_ec__b1.g" not in new and r["code"] == "cpscf" and r["앞의_까닭"][0] == "hessian" and same(analyse(Run(S, W2, look="read")), B_), "옛 도구가 멈춘 자리: 그 까닭을 다시 읽어 고치고, 그 계산은 다시 안 돌리고 수치 진동부터 잇는다")
        # 수치 진동에서도 꺼지면 · ORCA 가 다른 데서 스스로 꺼지면
        Q = json.loads(json.dumps(Q0)); Q["na_ec__b2"].update(모드="abort"); W = os.path.join(T, "w16"); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); e_ = open(os.path.join(W, "STOPPED.txt")).read(); R = Run(S, W, look="read"); st_ = status(S, W)
        chk(rc == 4 and "나머지는 다 끝났다" in e_ and "na_ec__b2.g" in e_ and os.path.exists(os.path.join(W, "na_ec__b1.lam")) and os.path.exists(os.path.join(W, "na_ec__p1.c3")) and [(x["id"], lv) for x, lv in R.plan(R.sp["na_ec"])] == [("na_ec__b2", "g")] and "GSTEP" in R.bad["na_ec__b2.g"] and "[멈춤] na_ec" in st_, "스스로 꺼진 계산 하나는 못 낸 것으로 두고 나머지를 끝까지 돈다 · 끝나면 '끝' 이 아니라 '멈춤' 이고 무엇이 남았는지 적는다")
        k0 = len(open(log_f).read().split()); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); n0 = len(open(log_f).read().split()) - k0; (rc2, t) = quiet(lambda: go(W, Q0, retry=True, names=("na_ec",))); chk(rc == 4 and n0 == 0 and rc2 == 0 and same(analyse(Run(S, W, look="read")), B_), "못 낸 것은 그냥 다시 붙이면 안 돌고, --retry 면 그것만 다시 돌아 끝난다")
        Q = json.loads(json.dumps(Q0)); [Q[k].update(모드="abort") for k in ("na_ec__p2", "na_ec__b1", "na_ec__b2")]; W = os.path.join(T, "w17"); (rc, t) = quiet(lambda: go(W, Q)); e_ = open(os.path.join(W, "STOPPED.txt")).read(); chk(rc == 4 and "잇달아 둘" in e_ and not os.path.exists(os.path.join(W, "na_ec__b2.g")), "⛔음성: 새로 잇달아 둘이 꺼지면 (기계 탓일 수 있다) 거기서 멈춘다")
        Q = json.loads(json.dumps(Q0)); [Q[k].update(모드="abort") for k in ("na_ec__p1", "na_ec__b1")]; W = os.path.join(T, "w18"); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); e_ = open(os.path.join(W, "STOPPED.txt")).read(); chk(rc == 4 and "못 낸 계산 2" in e_ and "잇달아" not in e_, "사이에 된 것이 있으면 잇달은 것이 아니다")
        k0 = len(open(log_f).read().split()); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); e_ = open(os.path.join(W, "STOPPED.txt")).read(); chk(rc == 4 and len(open(log_f).read().split()) == k0 and "못 낸 계산 2" in e_ and "잇달아" not in e_, "앞서 꺼져 있던 것은 다시 붙였을 때 '잇달아' 로 세지 않는다")
        Q = json.loads(json.dumps(Q0)); Q["na_ec__b1.g"] = {**Q["na_ec__b1"], "모드": "cpscf"}; Q["na_ec__b1.gn"] = {"모드": "cpscf2"}; W = os.path.join(T, "w19"); (rc, t) = quiet(lambda: go(W, Q, names=("na_ec",))); chk(rc == 4 and "na_ec__b1.gn" in open(os.path.join(W, "STOPPED.txt")).read() and "SCF RESPONSE" in t, "⛔음성: 수치 진동인데도 같은 자리에서 꺼지면 끝없이 되풀이하지 않고 못 낸 것으로 적는다")
        for md, w in (("syntax", "입력 문법"), ("nospin", "스핀"), ("eps", "유전율"), ("nosolv", "용매 절"), ("oldver", "판이"), ("noend", "정상 종료"), ("noimag", None)):
            if w is None:
                continue
            Q = world((-35, -45), (-28, -43), (-60, -62)); Q["probe"]["모드"] = md; W = os.path.join(T, "p_" + md); (rc, t) = quiet(lambda: go(W, Q)); chk(rc == 4 and w in open(os.path.join(W, "STOPPED.txt")).read() and not os.path.exists(os.path.join(W, "na_ec__p1.g")), f"프로브가 멈춘다: {md}")
        host("cores=10,load=9.0,mem=60000,disk=100"); (rc, t) = quiet(lambda: go(os.path.join(T, "w7"), world((-35, -45), (-28, -43), (-60, -62)))); chk(rc == 3 and "바쁘다" in t, "기계가 바쁘면 시작하지 않는다"); host()
        W = os.path.join(T, "w1"); g = os.path.join(W, "na_ec__b1.v", "na_ec__b1.v.out"); x = open(g).read(); open(g, "w").write(x + " \n"); R = Run(S, W, look="read"); chk(R.row(D["starts"][2], "v") is None and "바뀌었다" in R.bad["na_ec__b1.v"], "출력이 영수증 뒤에 바뀌면 안 쓴다 (까닭을 남긴다)"); open(g, "w").write(x)
        # 올린 사본: 출력에서 기계 · 집의 이름을 가려 지문이 영수증과 다르다
        W3 = os.path.join(T, "w12"); shutil.copytree(W, W3); js = sorted(j for j in os.listdir(W3) if os.path.isfile(os.path.join(W3, j, j + ".out"))); f3 = lambda j: os.path.join(W3, j, j + ".out"); raw = "".join(f"{sha(f3(j))}  {j}/{j}.out\n" for j in js)
        for j in js:
            open(f3(j), "a").write("<host>\n")
        k1 = not any(v == 0 for v in analyse(Run(S, W3, look="read"))["남은_잡"].values()); open(os.path.join(W3, "RAW_SHA256SUMS"), "w").write(raw); open(os.path.join(W3, "SHA256SUMS"), "w").write("".join(f"{sha(f3(j))}  {j}/{j}.out\n" for j in js))
        A3, A1 = (analyse(Run(S, w_, look="read")) for w_ in (W3, W)); chk(k1 and A3["전위"] == A1["전위"] and A3["짝"] == A1["짝"] and not any(A3["남은_잡"].values()), "올린 사본: 이름을 가린 출력은 원본과 사본의 지문 목록이 둘 다 맞을 때 같은 출력으로 읽는다 · ⛔음성: 목록이 없으면 하나도 안 쓴다")
        open(f3("na_ec__b1.v"), "a").write("x\n"); R = Run(S, W3, look="read"); chk(R.row(D["starts"][2], "v") is None and "바뀌었다" in R.bad["na_ec__b1.v"], "⛔음성: 올린 뒤에 또 바뀐 출력은 안 쓴다")
        g = os.path.join(W, "na_ec__b1.v", "na_ec__b1.v.inp"); x = open(g).read(); open(g, "w").write(x.replace("wB97X-V", "PBE")); R = Run(S, W, look="read"); A_ = analyse(R); chk(R.row(D["starts"][2], "v") is None and "다르다" in R.bad["na_ec__b1.v"] and A_["남은_잡"]["na_ec"] == 1 and "na_ec" not in A_["전위"] and "na_ec__b1.v" in "\n".join(words(A_, R)), "다른 입력으로 돌린 것은 안 쓴다 · 그 종은 덜 끝난 것으로 보인다"); open(g, "w").write(x)
        # 승인
        approved = real[0]; L_ = os.path.join(T, "led.json"); Z.LEDGER = L_; CARD = os.path.join(T, "card.json"); open(CARD, "w").write("{}")
        def led(**k):
            dump(L_, {"decisions": [dict({"id": DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": sha(CARD)}, **k)]})
        led(); a1 = approved() == DECISION; led(decision_state="proposed"); a2 = refuse(approved, "승인되지 않았다"); led(card_sha256="0"); a3 = refuse(approved, "다르다"); dump(L_, {"decisions": []}); chk(a1 and a2 and a3 and refuse(approved, "못 찾았다"), "승인된 카드일 때만 시작한다 (승인 전 · 카드가 바뀜 · 기록 없음은 거부)")
        Z.LEDGER, CARD = real[2], real[1]
        root = os.path.join(REPO, "db", "inputs", "sib_reduction_2026_12_30")
        if os.path.isdir(root):
            d, h = check(root); chk(len({s["name"] for s in d["species"]}) == len(d["species"]) and all(x["kind"] != "t" or x["bond"] for x in d["starts"]), f"저장소의 세트가 규칙과 맞다 (종 {len(d['species'])} · 시작 {len(d['starts'])})")
    finally:
        approved, CARD, Z.LEDGER = real; os.environ.clear(); os.environ.update(keep); shutil.rmtree(T, ignore_errors=True); signal.signal(signal.SIGTERM, orig)
    print(f"통과 {ok} · 실패 {bad}")
    return 1 if bad else 0


def upload(work, repo, label, dest):
    """결과를 저장소의 새 폴더 하나로 — tools/zn/zn_collect.py (고르기 · 가리기 · 누출 검사 · 커밋 하나) 를 그대로 쓰고 커밋 글의 이름만 바꾼다."""
    f = os.path.join(REPO, "tools", "zn", "zn_collect.py"); t = open(f, encoding="utf-8").read(); a = "raw: Zn ORCA {'2 단계' if pack else '첫 점검'} 회수"
    if t.count(a) != 1:
        raise Refuse("올리는 도구의 커밋 글을 못 찾았다 — 올리지 않는다")
    sys.argv = [f, "--work", work, "--repo", repo, "--dest", dest, "--label", label, "--pack"]; exec(compile(t.replace(a, "raw: SIB 환원 차례 회수"), f, "exec"), {"__name__": "__main__", "__file__": f})


def main():
    if "--selftest" in sys.argv:
        return selftest()
    A = argparse.ArgumentParser(description="SIB 환원 차례 — ORCA"); A.add_argument("cmd", choices=["check", "run", "status", "read", "upload"]); A.add_argument("set"); A.add_argument("--work"); A.add_argument("--repo"); A.add_argument("--label"); A.add_argument("--orca"); A.add_argument("--species", nargs="*", default=[])
    A.add_argument("--cap_h", type=float); A.add_argument("--np_cap", type=int, default=12); A.add_argument("--min_np", type=int, default=4); A.add_argument("--retry", action="store_true"); A.add_argument("--approved", action="store_true"); A.add_argument("--json"); A.add_argument("--width", type=int, default=150)
    a = A.parse_args(); root = a.set if os.path.isabs(a.set) else os.path.join(REPO, a.set) if os.path.isdir(os.path.join(REPO, a.set)) else os.path.abspath(a.set)
    try:
        if a.cmd == "check":
            d, h = check(root); print(f"세트 {os.path.basename(root)} · 종 {len(d['species'])} · 시작 {len(d['starts'])} · 봉인 {h[:16]}" + (f" · 승인 {approved()}" if a.approved else "")); return 0
        if not a.work:
            raise Refuse("--work 가 있어야 한다")
        if a.cmd == "upload":
            return upload(a.work, a.repo, a.label, "db/raw/" + os.path.basename(root))
        if a.cmd == "status":
            print(status(root, a.work, a.width)); return 0
        if a.cmd == "read":
            R = Run(root, a.work, look="read"); X = analyse(R); print("\n".join(words(X, R)))
            if a.json:
                dump(a.json, X); print("적었다:", a.json)
            return 0
        r = Runner(root, os.path.abspath(a.work), a.orca or "", a.np_cap, a.retry, a.min_np)
        try:
            return r.go(a.species, a.cap_h)
        finally:
            r.unlock()
    except Refuse as e:
        print(f"⛔ {e}", flush=True); return 2


if __name__ == "__main__":
    sys.exit(main())
