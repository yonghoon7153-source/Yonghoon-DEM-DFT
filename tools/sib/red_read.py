#!/usr/bin/env python3
"""red_read.py — SIB 환원 차례 · 1 단계의 판독 (개정 1 = D-2026-12-30-sib-reduction-order-amend1 · 결과를 열기 전에 썼다). 표준 라이브러리만 쓴다.
잡 하나를 읽는 일은 red_orca.py 의 것을 그대로 쓰고, 그 위에 자격 · 대조 · 짝의 규칙을 새로 건다 (red_orca.py 의 read 는 판정에 쓰지 않는다).

  python3 tools/sib/red_read.py need <세트>=<결과> [<세트>=<결과> …] [--extra <목록의 결과> …] [--build <새 목록 폴더>]      모자란 한 점 · 밀기 · 기준 계산의 목록 (값은 안 찍는다)
  python3 tools/sib/red_read.py read <세트>=<결과> [<세트>=<결과> …] [--extra <목록의 결과> …] --json F                     상태 · 자격 · 대조 · 짝 (화면에는 말만 · 숫자는 F 에만)
  python3 tools/sib/red_read.py --selftest

차례 (개정 1 ㄴ): 있어야 할 목록 → 상태와 고비의 자격 → 방법마다의 대조 → 쓸 수 있는 조합 → 짝. 하나라도 '확인하지 못함' 이면 그 짝은 보류다.
싣는 양 (ㄱ): 전자를 받는 전위 E₁ · 첫 결합이 끊기는 장벽 B (결합마다) · 끊긴 꼴의 에너지. 시작 전위는 '조건부 점수' 로만: 1/k = 1/k⁺ + (1 + k⁻/k⁺)/k_끊김 이 정한 빠르기에 닿는 가장 높은 전위. 못 닿으면 '닿지 않는다'.
종료 코드: 0 읽었다 (판정이 보류여도 0) · 2 거부.

⛔ 이 도구가 못 하는 것
  · '전해질 안에서 무엇이 먼저 깨진다' 를 말하지 않는다. Na⁺ 하나에 붙은 분자끼리, 같은 조건에서 견준 것뿐이다. '먼저' 는 2 단계의 말이다.
  · 못 찾은 고비가 없는지 모른다. 그래서 장벽이 '높다' 고 말할 분자는 표의 결합을 다 찾았을 때만 쓴다.
  · 염과 카보네이트의 앞뒤, 잰 시작 전압과의 비교, 전극 · 막 · 농도의 몫은 셈하지 않는다.
"""
import argparse
import json
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_orca as R  # noqa: E402

Z, Refuse, EV, KT, KTH = R.Z, R.Refuse, R.EV, R.KT, R.KTH
AMEND = "D-2026-12-30-sib-reduction-order-amend1"
WRONG = {"g0_dfdmc", "g0_tfdmc"}                              # 1 단계의 것 — 논문의 분자가 아니라 다른 이성질체다 (HF P0-1). 보충 세트의 g0r_ 로 바꿔 읽는다
G0 = {"fec": ("g0_fec", (0, 1)), "mfdmc": ("g0_mfdmc", (0, 1)), "dfdmc": ("g0r_dfdmc", (1, 1)), "tfdmc": ("g0r_tfdmc", (1, 2))}      # 종 · 두 끝 탄소에 붙은 F 의 수 (Zhang 2022 의 그림 S1 에서 직접 셌다)
RULE2 = {"share": 0.2, "also": 0.5, "graph": 1.30, "new": 1.15, "t1_eV": 0.05, "hf_same": 2e-4, "T": 298.15, "push": 0.20, "order": R.RULE["order_V"], "pairs": 6}
#   share 끊기는 결합이 떨림에서 차지하는 몫의 바닥 · also 함께 늘어난다고 적는 몫 (가장 큰 것의 절반) · graph 표에 없는 결합이 이만큼 늘면 다른 분자다 · new 이보다 가까우면 새 결합이다 · push 고비를 양쪽으로 미는 크기 (가장 많이 움직이는 원자 · Å)
RAD = {"H": 0.31, "C": 0.76, "O": 0.66, "F": 0.57, "P": 1.07}
OLD = frozenset(R.LEV) | {"lam"}
R.LEV.update({"m10": (R.MX, 10.0, []), "m65": (R.MX, 65.0, []), "mf": (R.MX, 30.0, []), "vr": (R.VX + ["MORead"], 30.0, []), "mr": (R.MX + ["MORead"], 30.0, []), "c3t": ([w.replace("(T)", "(T1)") for w in R.LEV["c3"][0]], None, []),
              "fp": (["wB97X-D4", "def2-SVPD", "TightSCF", "Opt"], 30.0, ["%geom MaxIter 60 end"]), "fm": (["wB97X-D4", "def2-SVPD", "TightSCF", "Opt"], 30.0, ["%geom MaxIter 60 end"])})
FULL, PUSH, REF = {"vf": None, "mf": None, "vr": "v", "mr": "m"}, ("fp", "fm"), ("vg", "mg", "x3", "x4", "c3", "c3t")      # 온전한 기저의 한 점 (vr · mr = 속껍질 기저의 궤도를 이어받아 다시 낸 것 · 값 = 그 궤도를 내는 수준) · 고비를 양쪽으로 민 것 · 기준 계산 (기체)
R.KO.update({"m10": "M06-2X ε 10", "m65": "M06-2X ε 65", "mf": "M06-2X 온전한 기저", "vr": "온전한 기저 (궤도 이어받음)", "mr": "M06-2X 온전한 기저 (궤도 이어받음)", "c3t": "CCSD(T1)", "fp": "고비에서 앞으로", "fm": "고비에서 뒤로"})
FUN, EPS = ("v", "m"), ("30", "10", "65")
KOF = {"v": "ωB97X-V", "m": "M06-2X"}


# ── 꼴 ──────────────────────────────────────────────────────────────────────
def graph(at, P):
    """거리로 이은 결합 표 {(i, j): 길이} — 금속은 안 잇는다."""
    n = range(len(at)); return {(i, j): math.dist(P[i], P[j]) for i in n for j in n if i < j and at[i] in RAD and at[j] in RAD and math.dist(P[i], P[j]) < 1.25 * (RAD[at[i]] + RAD[at[j]])}


def ends(at, g):
    """카보닐에 이은 두 산소의 반대쪽 탄소에 붙은 F 의 수 (작은 것 먼저) — 이성질체를 가른다."""
    nb = lambda i: [b if a == i else a for a, b in g if i in (a, b)]
    cab = [i for i, e in enumerate(at) if e == "C" and sum(at[j] == "O" for j in nb(i)) == 3]
    if len(cab) != 1:
        return None
    tip = [k for o in nb(cab[0]) if at[o] == "O" for k in nb(o) if at[k] == "C" and k != cab[0]]
    return tuple(sorted(sum(at[j] == "F" for j in nb(t)) for t in tip))


def share(a, vec, i, j):
    """떨림에서 결합 i–j 가 늘어나는 몫 (0 – 1 · 1 이면 두 원자만 서로 멀어진다)."""
    u = [a[i][1][q] - a[j][1][q] for q in range(3)]; n = math.hypot(*u); N = math.sqrt(sum(c * c for v in vec for c in v))
    return abs(sum((vec[i][q] - vec[j][q]) * u[q] / n for q in range(3))) / (math.sqrt(2) * N)


def fit(s, state, a, spin, vec, ref):
    """끝난 구조 하나의 자격 → (안 되는 까닭들, 곁에 적을 것). ref = 받기 전 꼴의 결합 표."""
    P, at, bad, note, k = [p for _, p in a], [e for e, _ in a], [], {}, state.split(":")[0]; mine = {tuple(sorted(v[:2])) for v in s["bonds"].values()}
    for m in s.get("metal") or []:
        d = min(math.dist(P[m], P[i]) for i in range(len(at)) if at[i] in ("O", "F"))
        if d > R.RULE["touch"][at[m]]:
            bad.append(f"금속 이온 {at[m]}{m} 이 산소나 F 에서 떨어져 있다 ({d:.2f} Å)")
    long_ = [f"{at[i]}{i}–{at[j]}{j}" for (i, j), r in ref.items() if (i, j) not in mine and math.dist(P[i], P[j]) > RULE2["graph"] * r]
    near = [f"{at[i]}{i}–{at[j]}{j}" for i in range(len(at)) for j in range(i + 1, len(at)) if (i, j) not in ref and at[i] in RAD and at[j] in RAD and math.dist(P[i], P[j]) < RULE2["new"] * (RAD[at[i]] + RAD[at[j]])]
    if k == "o":
        note.update({"다른_결합": long_ + near} if long_ or near else {})
    elif long_ or near:
        bad.append("표에 없는 결합이 바뀌었다 (" + " · ".join((long_ + near)[:3]) + ")")
    if k == "t":
        if not spin or len(spin) != len(a):
            return bad + ["스핀을 못 읽었다"], note
        M, L = sum(spin[i] for i in s.get("metal") or []), sum(spin[i] for i in s["mol"])
        if M >= R.RULE["spin_a"] or L < R.RULE["spin_b"]:
            bad.append(f"고비에서 전자가 분자에 있지 않다 (금속 {M:.2f} · 분자 {L:.2f})")
        W = {q: share(a, vec, i, j) for q, (i, j, _) in s["bonds"].items()}; top = max(W, key=W.get); note["몫"] = {q: round(w, 3) for q, w in W.items()}
        if W[top] < RULE2["share"]:
            bad.append(f"떨림이 결합을 늘리지 않는다 (가장 큰 몫 {W[top]:.2f} · {top})")
        also = sorted(q for q, (i, j, r0) in s["bonds"].items() if q != top and (W[q] >= RULE2["also"] * W[top] or math.dist(P[i], P[j]) > R.RULE["broken"] * r0)); note.update({"함께": also} if also else {})
    return bad, note


# ── 세트 여럿을 한데 ─────────────────────────────────────────────────────────
class Side(R.Run):
    """구조를 새로 풀지 않은 결과 폴더 (목록의 한 점들) — 구조와 표는 Pool 의 것을 쓴다."""
    def __init__(self, pool, work):
        self.pool, self.work, self.look, self.sp, self.memo, self.bad, self.lists = pool, work, None, pool.sp, {}, {}, None

    def row(self, x, lev):
        return self.pool.row(x, lev)

    def glev(self, x):
        return self.pool.glev(x)

    def text(self, x, lev):
        return self.pool.text(x, lev)

    def one(self, x, lev):
        n = f"{x['id']}.{lev}"; rec = R.load(os.path.join(self.work, n, "receipt.json"))
        return self.read(x, lev, rec) if rec and rec.get("state") in ("done", "failed") else None


class Pool(R.Run):
    """세트 여럿 (1 단계 · 보충) 과 목록의 결과들 → 종마다 구조를 한데 모은 것."""
    def __init__(self, parts, extra=()):
        self.P = [R.Run(s, w) for s, w in parts]; self.root = self.work = self.look = None; self.sp, self.starts, self.memo, self.bad, self.out, self.gref = {}, {}, {}, {}, {}, {}; ids = set()
        for n, p in enumerate(self.P):
            for s in p.doc["species"]:
                if s["name"] in WRONG:
                    continue
                o = self.sp.setdefault(s["name"], s)
                if any(o.get(k) != s.get(k) for k in ("atoms", "metal", "mol", "carbonyl", "bonds", "cation", "core")):
                    raise Refuse(f"{s['name']}: 두 세트의 표가 다르다")
            for x in p.doc["starts"]:
                if x["species"] in WRONG:
                    continue
                if x["id"] in ids:
                    raise Refuse(f"{x['id']}: 두 세트에 같은 이름이 있다")
                ids.add(x["id"]); self.starts.setdefault(x["species"], []).append({**x, "_p": n})
        self.E = [Side(self, w) for w in extra]; self.seals = [p.seal for p in self.P]
        for n, L in self.starts.items():                      # 받기 전 꼴 (시작 구조) 의 결합 표 — 끝난 꼴이 그 분자인지 보는 자
            x = next((x for x in L if x["mult"] == 1), None) or L[0]; a = self.start(x); self.gref[n] = graph([e for e, _ in a], [p for _, p in a])

    def start(self, x):
        return R.read_xyz(os.path.join(self.P[x["_p"]].root, "starts", x["id"] + ".xyz"))

    def text_of(self, n, folder):
        f = os.path.join(folder, n, n + ".out")
        if f not in self.out:
            t = open(f, encoding="utf-8", errors="replace").read(); self.out[f] = (t, Z.parse_out(t))
        return self.out[f]

    def geom(self, x):
        """끝난 구조 — 출력에서 읽고, 저장된 좌표 파일이 그것과 같은지 본다."""
        n, w = self.gname(x), self.P[x["_p"]].work; p = self.text_of(n, w)[1]; a = p["geom"] or p["geom_last"]; b = R.read_xyz(os.path.join(w, n, n + "_final.xyz"))
        if len(a) != len(b) or max(math.dist(u[1], v[1]) for u, v in zip(a, b)) > 2e-5:
            raise Refuse(f"{n}: 저장된 좌표가 출력의 마지막 구조와 다르다")
        return b

    def text(self, x, lev):
        n = f"{x['id']}.{lev}"; s = self.sp[x["species"]]; q, m = (x["q"] + 1, 1) if lev == "lam" else (x["q"], x["mult"])
        t = R.input_text(n, lev, q, m, self.pushed(x, lev) if lev in PUSH else self.geom(x), s.get("core", True) and lev not in FULL)
        return n, t.replace("%scf MaxIter 300 end", f'%moinp "../{n}_a/{n}_a.gbw"\n%scf MaxIter 300 end') if FULL.get(lev) else t

    def first(self, x, lev):
        """이어받을 궤도를 내는 앞 계산의 (이름, 입력) — vr · mr 에만 있다."""
        n = f"{x['id']}.{lev}_a"; return n, R.input_text(n, FULL[lev], x["q"], x["mult"], self.geom(x), self.sp[x["species"]].get("core", True))

    def pushed(self, x, lev):
        """고비의 구조를 허수 떨림을 따라 앞 (fp) · 뒤 (fm) 로 민 것."""
        a, t = self.geom(x), self.text_of(self.gname(x), self.P[x["_p"]].work)[0]; v = R.mode_vector(t, len(a)); k = RULE2["push"] / max(math.hypot(*u) for u in v) * (1 if lev == "fp" else -1)
        return [(e, [p[q] + k * u[q] for q in range(3)]) for (e, p), u in zip(a, v)]

    def row(self, x, lev):
        """끝난 잡의 판독. 아직이거나 증거가 깨졌으면 None (까닭은 bad 에). 구조가 자격이 없거나 전자가 옮겨 앉은 것은 ok = False 로 돌려준다."""
        n = f"{x['id']}.{lev}"
        if n in self.memo:
            return self.memo[n]
        p, C, done = self.P[x["_p"]], [], []
        if lev in OLD:
            r = p.row(x, lev); C += [(r, p.work)] if r is not None else []
            if n in p.bad:
                self.bad[n] = p.bad[n]
        if lev not in R.OPTS and not (C and C[0][0]["ok"]):
            C += [(r, e.work) for e in self.E for r in [e.one(x, lev)] if r is not None]
        for r, f in C:
            r = dict(r, why=list(r["why"])); self.strict(x, lev, f, r)
            if r["ok"] or r["code"] in R.SOFT | {"unfit"}:
                done.append(r)
            else:
                self.bad[n] = " · ".join(r["why"] or ["까닭 모름"])
        if not done:
            return None
        r = self.memo[n] = next((r for r in done if r["ok"]), done[0])
        if r["ok"]:
            self.bad.pop(n, None)
        return r

    def strict(self, x, lev, folder, r):
        """한 잡의 증거 — 한 번의 완결된 실행인가 · 되울린 입력 · 용매 · 온도 (깨졌으면 그 잡은 안 끝난 것이다) — 와 구조의 자격 (모자라면 그 구조만 뺀다)."""
        n = f"{x['id']}.{lev}"; t, p = self.text_of(n, folder); why, s = r["why"], self.sp[x["species"]]
        if lev == "c3t" and "스핀 절을 못 읽었다" in why:          # 기준 계산에서는 스핀 절이 없어도 된다 (red_orca 의 규칙 — (T1) 은 그때 없던 수준이다)
            why.remove("스핀 절을 못 읽었다"); r["ok"] = not why
        if lev in PUSH:
            return self.end(x, t, p, r)
        if not r["ok"]:
            return None
        end = t.rfind("****ORCA TERMINATED NORMALLY****"); exe = open(os.path.join(folder, n, n + ".inp"), encoding="ascii").read().rstrip("\n").split("\n"); eps = R.LEV["v" if lev == "lam" else lev][1]
        if len(re.findall(r"^\s*INPUT FILE\s*$", t, re.M)) != 1 or t.find("FINAL SINGLE POINT ENERGY", end) >= 0:
            why.append("출력에 실행이 둘 섞여 있다")
        if p["echo"] is None or [ln.strip() for ln in p["echo"]] != [ln.strip() for ln in exe]:
            why.append("출력이 되울린 입력이 실행한 입력과 다르다")
        if eps and r.get("eps") is None:
            why.append("유전율이 출력에 안 보인다")
        if x["kind"] == "z" and not (p["solv"] or p["smd"]):
            why.append("용매 (SMD) 의 증거가 없다")
        if FULL.get(lev):
            self.took(x, lev, folder, why)
        a = p["geom"] or p["geom_last"]
        if lev in R.OPTS:
            self.geom_ok(x, lev, folder, a, why)
            if p["T"] is None or abs(p["T"] - RULE2["T"]) > 0.01 or str(p["quasi"]).lower() != "true":
                why.append(f"온도나 낮은 진동의 셈이 다르다 ({p['T']} K · {p['quasi']})")
        if why:
            r.update(ok=False, code="evidence"); return None
        if lev in R.OPTS:
            sp = R.spin_block(t, lev in R.NUM.values()) if x["mult"] > 1 else None; vec = R.mode_vector(t, len(a)) if r["state"].startswith("t") else None; b, r["곁"] = fit(s, r["state"], a, sp, vec, self.gref[x["species"]])
            if x["species"].startswith(("g0_", "g0r_")):
                w = next(e for q, e in G0.values() if q == x["species"]); g = ends([e for e, _ in a], graph([e for e, _ in a], [q for _, q in a])); b += [f"기준 분자의 구조가 논문과 다르다 (두 끝의 F {g} · 논문 {w})"] if g != w else []
            if b:
                why += b; r.update(ok=False, code="unfit")
        return None

    def took(self, x, lev, folder, why):
        """궤도를 이어받은 한 점 — 앞 계산이 봉인한 입력 그대로 끝났고, 그 에너지가 속껍질 기저의 한 점과 같은가."""
        n, want = self.first(x, lev); f = os.path.join(folder, n, n); r = self.row(x, FULL[lev])
        if not os.path.exists(f + ".out") or not os.path.exists(f + ".inp") or Z.strip_added(open(f + ".inp", encoding="ascii").read()) != want:
            why.append("이어받을 궤도를 낸 앞 계산이 없거나 입력이 다르다"); return
        p = self.text_of(n, folder)[1]
        if not p["normal"] or p["E_last"] is None or not r or not r["ok"] or abs(p["E_last"] - r["E"]) > 1e-5:
            why.append("이어받은 궤도가 속껍질 기저의 전자 상태가 아니다")

    def geom_ok(self, x, lev, folder, a, why):
        n = f"{x['id']}.{lev}"; b = R.read_xyz(os.path.join(folder, n, n + "_final.xyz"))
        if len(a) != len(b) or max(math.dist(u[1], v[1]) for u, v in zip(a, b)) > 2e-5:
            why.append("저장된 좌표가 출력의 마지막 구조와 다르다")

    def end(self, x, t, p, r):
        """민 구조의 끝 — 이완이 상한에서 멈췄어도 (noopt) 어느 쪽으로 갔는지만 본다. 다른 까닭으로 안 된 것은 안 끝난 것이다."""
        a = p["geom"] or p["geom_last"]; sp = R.spin_block(t); s = self.sp[x["species"]]
        if (not r["ok"] and r["code"] not in ("noopt", "state")) or not a or [e for e, _ in a] != s["atoms"] or not sp or len(sp) != len(a):
            r.update(ok=False, why=r["why"] or ["민 구조의 끝을 못 읽었다"], code=r["code"] if r["code"] not in (None, "noopt", "state") else "evidence"); return None
        sh = R.shape(s, a, sp); r.update(ok=True, why=[], code=None, 끝="o:" + "+".join(sh["끊김"]) if sh["끊김"] else "b" if sh["분자_스핀"] >= R.RULE["spin_b"] else "x"); return None

    # 종 하나의 상태 → 자격이 있는 것들
    def table(self, s):
        T = {}
        for x in self.starts.get(s["name"], []):
            r = self.row(x, self.glev(x))
            if r and r["ok"] and self.linked(x, r["state"]) is not False:
                T.setdefault(r["state"], []).append((r["G"], x["id"], x))
        return {k: sorted(v, key=lambda t: t[:2]) for k, v in T.items()}

    def linked(self, x, state):
        """고비를 양쪽으로 밀었을 때 한쪽은 닫힌 꼴, 한쪽은 그 결합이 끊긴 꼴로 가나 → True · False · None (아직 안 밀었다). 고비가 아니면 True."""
        if not state.startswith("t:"):
            return True
        E = [self.row(x, lv) for lv in PUSH]
        if any(r is None or not r["ok"] for r in E):
            return None
        same = self.sp[x["species"]].get("same", {}); k = same.get(state[2:], state[2:]); W = [r["끝"] for r in E]; cut = [w for w in W if w.startswith("o:") and k in {same.get(q, q) for q in w[2:].split("+")}]
        return W.count("b") == 1 and len(cut) == 1

    def near(self, v):
        """한 점을 낼 후보 — 가장 낮은 것과 1 kcal/mol 안의 둘째."""
        return [v[0]] + [t for t in v[1:] if (t[0] - v[0][0]) * R.KCAL < R.RULE["near_kcal"]][:R.RULE["keep"] - 1]

    def best(self, L, f):
        """정밀한 한 점 (f = v · m) 에서 가장 낮은 구조. 후보의 한 점이 하나라도 없거나 못 냈으면 None (모르는 것을 뺀 최저를 쓰지 않는다). 전자가 옮겨 앉은 후보만 뺀다."""
        E = []
        for g, i, x in L:
            r = self.row(x, f)
            if r is None or (not r["ok"] and r["code"] != "state"):
                return None
            if r["ok"]:
                E.append((r["E"] + self.row(x, self.glev(x))["dG"], i, x))
        return min(E, key=lambda t: t[:2])[2] if E else None

    def tops(self, s, T, f):
        """그 방법에서 가장 낮은 고비 (결합을 통틀어) → (상태, 시작) 또는 None."""
        C = []
        for k, v in T.items():
            if k.startswith("t:"):
                x = self.best(self.near(v), f)
                if x is not None:
                    C.append((self.row(x, f)["E"] + self.row(x, self.glev(x))["dG"], k, x))
        return min(C, key=lambda t: t[:2])[1:] if C else None

    def need(self, s):
        """이 종에 모자란 잡 [(시작, 수준)] — 규칙이 정한다. 구조가 덜 끝났으면 ['구조'] 를 돌려준다."""
        X = self.starts.get(s["name"], [])
        if any(self.row(x, self.glev(x)) is None for x in X):
            return ["구조"]
        if s["name"].startswith(("g0_", "g0r_")):
            return []
        T, out, core = self.table(s), [], s.get("core", True); add = lambda x, *L: out.extend((x, lv) for lv in L if (x["id"], lv) not in {(y["id"], q) for y, q in out} and self.row(x, lv) is None)
        for k, v in T.items():
            for t in self.near(v):
                add(t[2], *FUN)
        if out:
            return out
        for k, v in T.items():
            bv, bm = (self.best(self.near(v), f) for f in FUN)
            if k in ("p", "b", "a") or k.startswith("t:"):
                if bv is not None:
                    add(bv, "v10", "v65", *(["vf"] if core else []), *(["lam"] if k == "b" else []))
                if bm is not None:
                    add(bm, "m10", "m65")
        for f in FUN:
            t = self.tops(s, T, f)
            if t:
                add(t[1], *PUSH)
            if s.get("cc"):
                for x in [self.best(self.near(T[k]), f) for k in ("p", "b") if k in T] + ([t[1]] if t else []):
                    if x is not None:
                        add(x, *REF)
        for k, v in T.items() if core else ():                 # 온전한 기저에서 전자가 옮겨 앉은 것은 앞의 궤도를 이어받아 다시 낸다
            for x, lv, again in ((self.best(self.near(v), "v"), "vf", "vr"), (self.best(self.near(v), "m"), "mf", "mr")):
                r = self.row(x, lv) if x is not None else None
                if r is not None and not r["ok"] and r["code"] == "state":
                    add(x, again)
        if core and self.wide(s, T):                           # 바깥 함수의 몫이 크면 두 방법 다 온전한 기저로 판정한다
            for k, v in T.items():
                bm = self.best(self.near(v), "m") if k in ("p", "b") or k.startswith("t:") else None
                if bm is not None:
                    add(bm, "mf")
        return out

    def full(self, x, f):
        """온전한 기저의 한 점 — 처음 것, 안 되면 궤도를 이어받은 것."""
        for lv in ("vf", "vr") if f == "v" else ("mf", "mr"):
            r = self.row(x, lv) if x is not None else None
            if r and r["ok"]:
                return r["E"]
        return None

    def wide(self, s, T):
        """바깥 함수를 뺀 영향이 0.05 eV 를 넘는 상태가 하나라도 있나."""
        return any(v is not None and abs(v) > R.RULE["core_err_V"] for v in self.shift(s, T).values())

    def shift(self, s, T):
        """온전한 기저로 바꿨을 때 [상태 − 받기 전] 이 달라지는 양 (eV) — 못 잰 것은 None."""
        out = {}
        if "p" not in T:
            return out
        p = self.best(self.near(T["p"]), "v")
        for k, v in T.items():
            if k == "b" or k.startswith("t:"):
                x = self.best(self.near(v), "v"); a, b = self.full(x, "v"), self.full(p, "v")
                out[k] = ((a - b) - (self.row(x, "v")["E"] - self.row(p, "v")["E"])) * EV if a is not None and b is not None else None
        return out


# ── 숫자 ────────────────────────────────────────────────────────────────────
def lowest(D, f):
    """[{id, dG, 수준마다 E}] 가운데 그 방법에서 가장 낮은 것 — 하나라도 그 수준의 값이 없으면 None."""
    if not D or any(d.get(f) is None for d in D):
        return None
    return min(D, key=lambda d: (d[f] + d["dG"], d["id"]))


def numbers(s, T):
    """종 하나의 표 T = {상태: [{id, dG, v, m, v10, … , "끝": True · False · None}]} → 전위 · 장벽 · 모자란 것. 순수한 셈이라 지어낸 표로 시험할 수 있다."""
    out = {"모자람": [], "구조": {}, "E1": {}, "B": {}, "끊긴_뒤": {}, "몫": {}, "온전한_기저": False, "λ_안": None, "결합": {"찾음": [], "못_찾음": []}}; miss = out["모자람"]; same = s.get("same", {}); Ea = R.RULE["Eabs"].get(s.get("cation"), 0.0)
    P = {f: {k: lowest(v, f) for k, v in T.items()} for f in FUN}; bonds = sorted({same.get(k, k) for k in s["bonds"]}); found = sorted({same.get(k[2:], k[2:]) for k in T if k.startswith("t:")})
    out["결합"] = {"찾음": found, "못_찾음": [k for k in bonds if k not in found]}; out["구조"] = {f: {k: d and d["id"] for k, d in P[f].items()} for f in FUN}
    for k in ("p", "b"):
        if not T.get(k):
            miss.append({"p": "받기 전의 꼴이 없다", "b": "정한 탐색에서 닫힌 꼴을 찾지 못했다"}[k])
    if miss:
        return out
    if any(P[f][k] is None for f in FUN for k in T):
        miss.append("한 점이 모자라다"); return out
    core = s.get("core", True); q = lambda d, f: d.get(f + "f") if core else d.get(f)      # 표를 만들 때 이어받은 것 (vr · mr) 은 vf · mf 자리에 넣는다
    if core:
        for k in T:
            if k == "b" or k.startswith("t:"):
                a, b = P["v"][k], P["v"]["p"]; w = None if q(a, "v") is None or q(b, "v") is None else ((q(a, "v") - q(b, "v")) - (a["v"] - b["v"])) * EV; out["몫"][k] = w
                if w is None:
                    miss.append(f"바깥 함수의 몫을 못 쟀다 ({k})")
        out["온전한_기저"] = any(w is not None and abs(w) > R.RULE["core_err_V"] for w in out["몫"].values())
    F = {}
    for f in FUN:
        for e in EPS:
            for k in T:
                d = P[f][k]; base = q(d, f) if out["온전한_기저"] else d[f]; add = 0.0 if e == "30" else None if d.get(f + e) is None else d[f + e] - d[f]
                F[(f, e, k)] = None if base is None or add is None else base + add + d["dG"]
    need = [k for k in T if k in ("p", "b") or k.startswith("t:")]; gone = sorted({f"{KOF[f]} ε {e} {k}" for f in FUN for e in EPS for k in need if F[(f, e, k)] is None})
    if gone:
        miss.append("한 점이 모자라다 (" + " · ".join(gone[:3]) + ")")
    for f in FUN:
        for e in EPS:
            g = lambda k: F.get((f, e, k)); c = f"{f} {e}"
            out["E1"][c] = None if g("p") is None or g("b") is None else -(g("b") - g("p")) * EV - Ea
            W = {}
            for k in T:
                if k.startswith("t:"):
                    b = same.get(k[2:], k[2:]); v = None if g(k) is None or g("b") is None else (g(k) - g("b")) * EV
                    W[b] = v if b not in W else None if v is None or W[b] is None else min(W[b], v)
            out["B"][c] = W
        out["끊긴_뒤"][f] = {k[2:]: -(F[(f, "30", k)] - F[(f, "30", "p")]) * EV - Ea for k in T if k.startswith("o:") and F[(f, "30", k)] is not None and F[(f, "30", "p")] is not None}
        t = min((k for k in T if k.startswith("t:") and F[(f, "30", k)] is not None), key=lambda k: F[(f, "30", k)], default=None)
        if t and P[f][t].get("끝") is None:
            miss.append(f"가장 낮은 고비가 두 꼴을 잇는지 안 봤다 ({KOF[f]} · {t[2:]})")
    a, b = P["v"]["b"], P["v"]["p"]; out["λ_안"] = None if a.get("lam") is None else (a["lam"] - b["v"]) * EV
    if out["λ_안"] is None:
        miss.append("λ_안 이 없다")
    if not found:
        miss.append("고비를 하나도 못 찾았다")
    return out


def rate(U, E1, lam, kc):
    """전자를 받고 (k⁺) · 돌려주고 (k⁻) · 끊기는 (kc) 세 빠르기를 함께 넣은 처음 끊길 때까지의 빠르기 (s⁻¹) — 1/k = 1/k⁺ + (1 + k⁻/k⁺)/kc."""
    g = U - E1; kp = KTH * math.exp(-((lam + g) ** 2) / (4 * lam) / KT)
    return 1.0 / (1.0 / kp + (1.0 + math.exp(min(g / KT, 700.0))) / kc) if kp > 0 else 0.0


def onset(E1, lam, B, k0):
    """그 빠르기가 k0 에 닿는 가장 높은 전위 (V) — 못 닿으면 None. B = 결합마다의 장벽 (음수는 0 으로 — 끊기는 데 걸림이 없다). λ 는 양수여야 한다."""
    if lam <= 0:
        raise Refuse("λ 가 양수가 아니다")
    kc = sum(KTH * math.exp(-max(b, 0.0) / KT) for b in B); lo, hi = E1 - lam, E1 + 3.0      # lo 아래는 전자를 받는 빠르기가 도로 줄어드는 자리라 안 본다
    if rate(lo, E1, lam, kc) < k0:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if rate(mid, E1, lam, kc) >= k0 else (lo, mid)
    return lo


CASES = [(f, e, la, lb, k0) for f in FUN for e in EPS for la in R.RULE["lam_out"] for lb in R.RULE["lam_out"] for k0 in R.RULE["k0"]]      # 범함수 둘 × 유전율 셋 × 빠르기 둘 × λ_밖 (두 분자에 따로) 넷


def score(N, c, lam_out, k0):
    """조건부 점수 → 전위 · '닿지 않는다' · None (모른다)."""
    B = [v for v in N["B"].get(c, {}).values()]
    if N["E1"].get(c) is None or N["λ_안"] is None or not B or any(v is None for v in B) or N["λ_안"] + lam_out <= 0:
        return None
    u = onset(N["E1"][c], N["λ_안"] + lam_out, B, k0); return "닿지 않는다" if u is None else u


def judge(D, hold, up, down, name):
    """차의 모음 {(방법, 유전율): 값} → 말. 부호가 다 같고 ε 30 에서 두 방법의 평균이 문턱을 넘어야 갈랐다고 한다."""
    if hold:
        return {"판정": "보류", "까닭": hold}
    v = list(D.values()); m = sum(D[(f, "30")] for f in FUN) / len(FUN); same = all(x > 0 for x in v) or all(x < 0 for x in v); w = up if m > 0 else down
    if same and abs(m) > RULE2["order"]:
        return {"판정": w, "차": m, "범위": [min(v), max(v)]}
    return {"판정": "가르지 못한다", "까닭": [f"{name}의 부호가 조합마다 다르다" if not same else f"{name}의 차가 문턱 {RULE2['order']} 을 넘지 않는다"], "차": m, "범위": [min(v), max(v)]}


def pair(a, b, N, stop):
    """두 종 → 전자를 받는 전위 · 끊기는 장벽 · 조건부 점수의 앞뒤. stop = 모든 짝을 막는 까닭 (대조가 어긋났거나 확인하지 못했다)."""
    A, B = N[a], N[b]; hold = list(stop) + [f"{n}: {w}" for n in (a, b) for w in N[n]["모자람"]]; out = {}
    lack = lambda x: {c: min((v for v in x["B"][c].values()), default=None) for c in x["B"]} if not any(v is None for w in x["B"].values() for v in w.values()) else {}
    keys = [(f, e) for f in FUN for e in EPS]
    out["전자를_받는_전위"] = judge({k: A["E1"][f"{k[0]} {k[1]}"] - B["E1"][f"{k[0]} {k[1]}"] for k in keys} if not hold else {}, hold, "앞이 높다", "뒤가 높다", "전위")
    la, lb = lack(A), lack(B); D = {k: la[f"{k[0]} {k[1]}"] - lb[f"{k[0]} {k[1]}"] for k in keys} if not hold else {}; j = judge(D, hold, "뒤가 낮다", "앞이 낮다", "장벽")
    high = {"앞이 낮다": b, "뒤가 낮다": a}.get(j["판정"])
    if high and N[high]["결합"]["못_찾음"]:                       # 장벽이 높다고 말할 쪽에 못 찾은 길이 있으면 그 길이 더 낮을 수 있다
        j = {"판정": "보류", "까닭": [f"{high}: 고비를 못 찾은 결합이 있다 ({' · '.join(N[high]['결합']['못_찾음'])}) — 그 길의 장벽이 더 낮을 수 있다"], "차": j["차"], "범위": j["범위"]}
    out["끊기는_장벽"] = j; S, far = {}, set()
    for f, e, x, y, k0 in CASES if not hold else ():
        u, v = score(A, f"{f} {e}", x, k0), score(B, f"{f} {e}", y, k0); far |= {n for n, w in ((a, u), (b, v)) if w == "닿지 않는다"}
        S[(f, e, x, y, k0)] = u - v if isinstance(u, float) and isinstance(v, float) else None
    if hold:
        out["점수"] = {"판정": "보류", "까닭": hold}
    elif far:
        out["점수"] = {"판정": "보류", "까닭": [f"{n}: 끊기는 빠르기가 정한 값에 닿지 않는 조합이 있다" for n in sorted(far)]}
    elif any(v is None for v in S.values()):
        out["점수"] = {"판정": "보류", "까닭": ["점수를 못 내는 조합이 있다 (λ 가 양수가 아니다)"]}
    else:
        v = list(S.values()); M = {x: sum(S[(f, "30", x, x, R.RULE["k0"][0])] for f in FUN) / 2 for x in R.RULE["lam_out"]}; same = all(x > 0 for x in v) or all(x < 0 for x in v); big = all(abs(x) > RULE2["order"] for x in M.values())
        out["점수"] = {"판정": ("앞이 높다" if v[0] > 0 else "뒤가 높다") if same and big else "가르지 못한다", "차": M, "범위": [min(v), max(v)], **({} if same and big else {"까닭": ["부호가 조합마다 다르다" if not same else f"λ_밖 마다의 평균이 문턱 {RULE2['order']} 을 다 넘지는 않는다"]})}
    return out


# ── 표 · 대조 ────────────────────────────────────────────────────────────────
def tabulate(pool, s):
    """Pool 의 종 하나 → numbers() 가 먹는 표. 정밀한 한 점에서 전자가 옮겨 앉은 후보는 뺀다. 온전한 기저의 값은 처음 것이 안 되면 이어받은 것."""
    out = {}
    for k, v in pool.table(s).items():
        for g, i, x in pool.near(v) if k not in ("z", "zo") else v:
            R2 = {lv: pool.row(x, lv) for lv in (*R.LEV, "lam") if lv not in R.OPTS and lv not in PUSH}
            if any(R2[f] is not None and not R2[f]["ok"] and R2[f]["code"] == "state" for f in FUN):
                continue
            r = pool.row(x, pool.glev(x)); d = {"id": i, "q": x["q"], "G_g": g, "dG": r["dG"], "곁": r.get("곁") or {}, "끝": pool.linked(x, k)}
            for lv, q in R2.items():
                if q and q["ok"]:
                    d[lv] = q["E"]
                    if q.get("E_hf") is not None:
                        d[lv + "_hf"] = q["E_hf"]
            for f in FUN:
                e = pool.full(x, f); d.pop(f + "f", None); d.update({f + "f": e} if e is not None else {})
            out.setdefault(k, []).append(d)
    return out


def top(T, f):
    """그 방법 (ε 30) 에서 가장 낮은 고비 → (상태, 구조) 또는 None."""
    L = [(d[f] + d["dG"], k, d) for k, v in T.items() if k.startswith("t:") for d in [lowest(v, f)] if d]
    return min(L, key=lambda t: t[:2])[1:] if L else None


def cc(d, t1=False):
    """기준 에너지 (기체): 하트리–폭은 사중, 상관은 CCSD(T) 삼중 + MP2 를 삼중 · 사중에서 넓힌 몫 → (값, 까닭). 세 계산의 삼중 하트리–폭이 같은 상태인지 본다."""
    if d is None:
        return None, "구조가 없다"
    c = "c3t" if t1 else "c3"; E = R.cc_energy({**d, "c3": d.get(c), "c3_hf": d.get(c + "_hf")})
    if E is None:
        return None, "기준 계산이 모자라다"
    if max(abs(d["x3_hf"] - d[c + "_hf"]), abs(d["c3_hf"] - d[c + "_hf"]) if d.get("c3_hf") is not None else 0.0) > RULE2["hf_same"]:
        return None, "기준 계산들이 서로 다른 전자 상태다"
    return E, None


def reference(tabs, mols):
    """방법마다 [상태 − 받기 전] 의 어긋남을 분자끼리 뺀 짝 여섯 (세 분자 × b · 가장 낮은 고비). 여섯이 다 있고 다 0.10 eV 안이어야 넘는다."""
    out, D1, err, why = {}, [], {f: {} for f in FUN}, {f: [] for f in FUN}
    for f in FUN:
        for n in mols:
            T = tabs.get(n) or {}; p, b, t = lowest(T.get("p"), f), lowest(T.get("b"), f), top(T, f); g = "vg" if f == "v" else "mg"
            for k, d in (("b", b), ("t", t and t[1])):
                (e, w), (e0, w0) = cc(d), cc(p); (u, y), (u0, y0) = cc(d, True), cc(p, True)
                if None in (e, e0) or d.get(g) is None or p.get(g) is None:
                    why[f].append(f"{n} {k}: {w or w0 or '기체의 한 점이 없다'}"); continue
                if None in (u, u0):
                    why[f].append(f"{n} {k}: (T1) — {y or y0}"); continue
                D1.append(((u - u0) - (e - e0)) * EV); err[f][(n, k)] = {"(T0)": ((d[g] - p[g]) - (e - e0)) * EV, "(T1)": ((d[g] - p[g]) - (u - u0)) * EV}
    use = "(T1)" if D1 and max(map(abs, D1)) > RULE2["t1_eV"] else "(T0)"
    for f in FUN:
        P = {f"{a} − {b} ({k})": err[f][(a, k)][use] - err[f][(b, k)][use] for i, a in enumerate(mols) for b in mols[i + 1:] for k in ("b", "t") if (a, k) in err[f] and (b, k) in err[f]}
        ok = None if len(P) != RULE2["pairs"] or why[f] else all(abs(v) <= R.RULE["pair_err_V"] for v in P.values()); out[f] = {"ok": ok, "짝": P, "까닭": why[f], "어긋남": {f"{n} {k}": v for (n, k), v in err[f].items()}}
    return {"방법": out, "쓴_기준": use, "(T1)_로_달라지는_양": max(map(abs, D1)) if D1 else None}


def basics(z):
    """G0 — 기준 분자 넷의 환원 전위가 문헌의 것과 0.08 V 안인가. z = {분자: {0: G, -1: G}}."""
    v = {m: -(g[-1] - g[0]) * EV - R.RULE["g0_ref"] for m, g in z.items() if g.get(0) is not None and g.get(-1) is not None}; gone = [m for m in G0 if m not in v]; bad = [m for m in v if abs(v[m] - R.RULE["g0"][m]) > R.RULE["g0_tol"]]
    return {"ok": False if bad else None if gone else True, "값": v, "말": f"문헌과 어긋난다 ({' · '.join(bad)})" if bad else f"다 확인하지 못했다 ({' · '.join(gone)})" if gone else "넷 다 문헌과 맞는다"}


def lithium(N):
    """G3 — 잰 것: Li⁺ 에서 FEC 가 EC 보다 먼저. 두 방법의 조건부 점수 (ε 30 · λ_밖 0.5 · 1 s⁻¹) 의 부호만 본다. EC 의 Na ↔ Li 는 적기만 한다."""
    a, b = N.get("li_fec"), N.get("li_ec"); c = [f"{f} 30" for f in FUN]; lo, k0 = R.RULE["lam_out"][0], R.RULE["k0"][0]
    if not a or not b or a["모자람"] or b["모자람"]:
        return {"ok": None, "말": "Li⁺ 의 두 분자를 확인하지 못했다"}
    u = [(score(a, x, lo, k0), score(b, x, lo, k0)) for x in c]; out = {}
    if any(not isinstance(v, float) for w in u for v in w):
        return {"ok": None, "말": "Li⁺ 의 점수를 못 낸다 (닿지 않거나 모자라다)"}
    d = [x - y for x, y in u]; e = N.get("na_ec")
    if e and not e["모자람"]:
        w = [score(e, x, lo, k0) for x in c]; out["EC 의 Na ↔ Li (적기만 한다)"] = [None if not isinstance(v, float) else (v + R.RULE["Eabs"]["Na"]) - (y + R.RULE["Eabs"]["Li"]) for v, (_, y) in zip(w, u)]
    return {"ok": min(d) > 0, "값": d, "말": "Li⁺ 에서 FEC 가 EC 보다 먼저다 (잰 것과 같은 부호)" if min(d) > 0 else "Li⁺ 에서 FEC 가 EC 보다 먼저가 아니다 (잰 것과 어긋난다)", **out}


def verdicts(sp, tabs, z):
    """표에서 판정까지 — 순수한 셈 (지어낸 표로 시험한다). sp = 종의 표 · tabs = {종: tabulate} · z = 기준 분자의 G."""
    car = [n for n, s in sp.items() if s.get("carbonyl") and s.get("cation") and s.get("core", True)]; N = {n: numbers(sp[n], tabs.get(n) or {}) for n in car}; mols = [n for n in car if sp[n].get("cc")]
    C = {"기준 분자": basics(z), "기준 계산": reference(tabs, mols), "Li⁺ 의 FEC ↔ EC": lithium(N)}; stop = [] if C["기준 분자"]["ok"] else ["기준 분자: " + C["기준 분자"]["말"]]
    for f in FUN:
        g = C["기준 계산"]["방법"][f]
        if not g["ok"]:
            stop.append(f"{KOF[f]}: " + ("기준 계산과의 짝 여섯을 다 확인하지 못했다" if g["ok"] is None else "기준 계산과 어긋나 뺀다 — 한 방법만 남으면 순서를 말하지 않는다"))
    P = {}
    for i, a in enumerate(car):
        for b in car[i + 1:]:
            if sp[a]["cation"] == sp[b]["cation"]:
                own = sp[a]["cation"] == "Li"; g3 = [] if own or C["Li⁺ 의 FEC ↔ EC"]["ok"] else ["Li⁺ 의 대조: " + C["Li⁺ 의 FEC ↔ EC"]["말"]]; P[f"{a} ↔ {b}"] = pair(a, b, N, stop + g3)
    return {"종": N, "대조": C, "막는_까닭": stop, "짝": P}


def salts(sp, tabs):
    """염 — 저마다 따로. 카보네이트와 앞뒤를 말하지 않는다. 고비와 끊긴 꼴이 받기 전 (+ 전자) 과 같은 높이가 되는 전위를 적는다."""
    out = {}
    for n, s in sp.items():
        if s.get("cation") and not s.get("carbonyl"):
            T = tabs.get(n) or {}; o = out[n] = {}
            for f in FUN:
                p = lowest(T.get("p"), f); o[KOF[f]] = {k: None if p is None or lowest(v, f) is None else -((lowest(v, f)[f] + lowest(v, f)["dG"]) - (p[f] + p["dG"])) * EV - R.RULE["Eabs"][s["cation"]] for k, v in T.items() if k != "p"}
            if "b" in T:
                o["살펴볼_것"] = "염인데 닫힌 꼴로 읽힌 구조가 있다 — 셈에 넣지 않는다"
    return out


def on_metal(sp, tabs):
    """전자가 Na 에 앉은 꼴 (_a 종 · 온전한 기저) — 곁에 싣는 값. 받는 전위와, 거기서 가장 낮은 고비까지의 높이 (둘 다 온전한 기저 · ωB97X-V)."""
    out = {}
    for n, s in sp.items():
        if n.endswith("_a") and n[:-2] in sp:
            T, B = tabs.get(n) or {}, tabs.get(n[:-2]) or {}; a, p = lowest(T.get("a"), "v"), lowest(B.get("p"), "v"); t = top(B, "v")
            if a is None or p is None or p.get("vf") is None:
                out[n[:-2]] = {"말": "전자가 Na 에 앉은 꼴을 못 찾았다" if a is None else "모자라다"}; continue
            G = lambda d, k: d[k] + d["dG"]; out[n[:-2]] = {"받는_전위": -(G(a, "v") - G(p, "vf")) * EV - R.RULE["Eabs"]["Na"], "고비까지": None if t is None or t[1].get("vf") is None else (G(t[1], "vf") - G(a, "v")) * EV, "고비": t and t[0][2:]}
    return out


def analyse(pool):
    tabs, look, left = {}, {}, {}
    for n, s in pool.sp.items():
        L = pool.need(s); left[n] = L if L == ["구조"] else [f"{x['id']}.{lv}" for x, lv in L]; tabs[n] = tabulate(pool, s) if L != ["구조"] else {}
        look[n] = {x["id"]: (lambda r: "아직" if r is None else {"상태": r["state"], "쓴다": r["ok"] and pool.linked(x, r["state"]) is not False, "까닭": r["why"] or ([] if pool.linked(x, r["state"]) is not False else ["양쪽으로 밀었더니 닫힌 꼴과 끊긴 꼴을 잇지 않는다"]), **({"곁": r["곁"]} if r.get("곁") else {})})(pool.row(x, pool.glev(x))) for x in pool.starts.get(n, [])}
    z = {}
    for m, (n, _) in G0.items():
        T = tabs.get(n) or {}; g = {}
        for d in T.get("z", []):
            g[d["q"]] = min(g.get(d["q"], 0.0), d["G_g"])
        z[m] = g
    V = verdicts(pool.sp, tabs, z)
    return {"schema": "sib_red_read/v2", "결정": AMEND, "봉인": pool.seals, "규칙": {**R.RULE, **RULE2}, "도구": {f: R.sha(os.path.join(HERE if f == "red_read.py" else os.path.dirname(os.path.abspath(R.__file__)), f)) for f in ("red_read.py", "red_orca.py")}, **V, "염": salts(pool.sp, tabs), "전자가_Na_에_앉은_꼴 (곁)": on_metal(pool.sp, tabs), "표": tabs, "구조마다": look, "남은_잡": left, "못_읽은_잡": pool.bad}


NAME = {"ec": "EC", "pc": "PC", "fec": "FEC", "vc": "VC", "dmc": "DMC", "emc": "EMC"}


def words(A):
    """화면에 찍을 말 — 숫자를 넣지 않는다. 문장은 개정 1 ㅁ 의 것만."""
    who = lambda n: NAME.get(n.split("_")[1], n); ion = lambda n: {"na": "Na⁺", "li": "Li⁺"}[n[:2]]; L = [f"종 {len(A['남은_잡'])} · 모자란 잡이 있는 종 {sum(bool(v) for v in A['남은_잡'].values())}"]
    for k, g in A["대조"].items():
        L += [f"대조 · {k}: {g['말']}"] if "말" in g else [f"대조 · {k} · {KOF[f]}: {'넘는다' if v['ok'] else '확인하지 못했다' if v['ok'] is None else '어긋난다'}" for f, v in g["방법"].items()]
    for n, v in A["종"].items():
        L.append(f"{n}: " + ("모자람 — " + " · ".join(v["모자람"][:3]) if v["모자람"] else "다 있다") + (f" · 고비를 못 찾은 결합 {' · '.join(v['결합']['못_찾음'])}" if v["결합"]["못_찾음"] else ""))
    for k, v in A["짝"].items():
        a, b = k.split(" ↔ ")
        for q, tail in (("전자를_받는_전위", "전자를 받는 전위가 높다"), ("끊기는_장벽", "끊기는 장벽이 낮다"), ("점수", "조건부 점수가 높다 (2 단계의 후보 — 문장으로 쓰지 않는다)")):
            j = v[q]["판정"]; x, y = (a, b) if j.startswith("앞") else (b, a)
            L.append(f"{who(a)} ↔ {who(b)} ({ion(a)}) · {q.replace('_', ' ')}: " + (f"{ion(a)} 하나에 붙은 분자끼리 견주면 {who(x)} 가 {who(y)} 보다 {tail}" if j[0] in "앞뒤" else f"{j} — {'; '.join(v[q].get('까닭') or [])[:160]}"))
    return L


# ── 모자란 것의 목록 ─────────────────────────────────────────────────────────
def build(pool, out):
    """모자란 한 점 · 밀기 · 기준 계산을 봉인한 목록 폴더로 — 입력 글이 다 들어 있어 돌리는 기계에는 앞 결과가 필요 없다. 새 후보의 한 점이 없는 종은 후보 모두에 다 붙인다 (한 번에 끝내려고)."""
    J, wait = [], []
    for n, s in pool.sp.items():
        L = pool.need(s)
        if L == ["구조"]:
            wait.append(n); continue
        if any(lv in FUN for _, lv in L):                     # 새 후보 — 어느 것이 가장 낮을지 아직 모르므로 후보마다 다 낸다
            for k, v in pool.table(s).items():
                for _, _, x in pool.near(v):
                    core = s.get("core", True); more = [*FUN] + (["v10", "v65", "m10", "m65", *(["vf"] if core else []), *(["lam"] if k == "b" else [])] if k in ("p", "b", "a") or k.startswith("t:") else []) + (list(PUSH) if k.startswith("t:") else []) + (list(REF) if s.get("cc") and k[0] in "pbt" else [])
                    L += [(x, lv) for lv in more if pool.row(x, lv) is None and (x["id"], lv) not in {(y["id"], q) for y, q in L}]
        J += [(n, x, lv) for x, lv in L]
    if wait:
        raise Refuse("구조가 덜 끝난 종이 있다: " + " · ".join(wait))
    if out is None:
        return J
    if os.path.lexists(out):
        raise Refuse(f"{out} 가 이미 있다 — 새 폴더로 부른다")
    os.makedirs(os.path.join(out, "inputs")); jobs = []; put = lambda n, t: open(os.path.join(out, "inputs", n + ".inp"), "w", encoding="ascii", newline="\n").write(t)
    for n, x, lv in sorted(J, key=lambda t: (t[2] in REF, t[0], t[1]["id"], t[2])):      # 기준 계산은 맨 뒤에
        name, t = pool.text(x, lv); put(name, t); j = {"name": name, "species": n, "lev": lv, "natoms": len(pool.sp[n]["atoms"]), "big": lv[0] in "cx"}
        if FULL.get(lv):
            f, u = pool.first(x, lv); put(f, u); j["first"] = f
        jobs.append(j)
    R.dump(os.path.join(out, "LIST.json"), {"schema": "sib_red_list/v1", "_설명": "SIB 환원 차례 1 단계 · 구조를 새로 풀지 않는 계산의 목록 (개정 1). 무엇이 모자란지는 규칙이 정했다. 값은 적지 않는다.", "결정": AMEND, "앞_세트의_봉인": pool.seals, "jobs": jobs})
    F = ["LIST.json"] + sorted("inputs/" + f for f in os.listdir(os.path.join(out, "inputs"))); open(os.path.join(out, "SHA256SUMS"), "w", encoding="ascii", newline="\n").write("".join(f"{R.sha(os.path.join(out, f))}  {f}\n" for f in F))
    return J


def main():
    if "--selftest" in sys.argv:
        return selftest()
    A = argparse.ArgumentParser(description="SIB 환원 차례 — 1 단계의 판독 (개정 1)"); A.add_argument("cmd", choices=["need", "read"]); A.add_argument("parts", nargs="+", metavar="세트=결과"); A.add_argument("--extra", nargs="*", default=[]); A.add_argument("--build"); A.add_argument("--json"); a = A.parse_args()
    try:
        parts = [tuple(p.split("=", 1)) for p in a.parts]
        if any(len(p) != 2 for p in parts):
            raise Refuse("세트=결과 의 짝으로 준다")
        pool = Pool(parts, a.extra)
        if a.cmd == "need":
            J = build(pool, a.build); by = {}
            for _, _, lv in J:
                by[lv] = by.get(lv, 0) + 1
            print(f"모자란 잡 {len(J)}: " + " · ".join(f"{R.KO.get(k, k)} {v}" for k, v in sorted(by.items()))); [print(f"  못 읽은 잡 {n}: {w}") for n, w in sorted(pool.bad.items())]; print(f"적었다: {a.build} · 봉인 {R.sha(os.path.join(a.build, 'SHA256SUMS'))[:16]}" if a.build else "", end="\n" if a.build else "")
            return 0
        if not a.json:
            raise Refuse("--json 에 쓸 곳을 준다 (숫자는 거기에만 적는다)")
        X = analyse(pool); print("\n".join(words(X))); R.dump(a.json, X); print("적었다:", a.json); return 0
    except Refuse as e:
        print(f"⛔ {e}", flush=True); return 2


# ── 시험 ────────────────────────────────────────────────────────────────────
def fake_table(E1=-0.3, B=None, lam=1.0, cat="Na", wide=0.0, err=(0.0, 0.0), dv=None, o=-1.0, push=True, name="x"):
    """지어낸 표 — numbers() 가 준 값 그대로를 돌려줘야 한다. B = {결합: 장벽}. dv = {(방법, 유전율): E₁ 에 더할 것}. err = 기준 계산과의 어긋남 (b, t)."""
    B = {"c1": 0.4, "e1": 0.6, "c2": 0.45, "e2": 0.65} if B is None else B; dv = dv or {}; Ea = R.RULE["Eabs"][cat]
    lev = lambda f, e: f if e == "30" else f + e

    def st(i, h, end=True, ref=0.0, w=0.0):
        """받기 전보다 h (eV · ε 30) 높은 상태 하나."""
        d = {"id": f"{name}__{i}", "q": 0, "G_g": h / EV, "dG": 0.0, "끝": end}
        for f in FUN:
            for e in EPS:
                d[lev(f, e)] = (h - (dv.get((f, e), 0.0) if i[0] != "p" else 0.0)) / EV
            d[f + "f"] = d[f] + w / EV
        d.update({k: 0.0 for k in ("x3", "x3_hf", "x4", "x4_hf", "c3_hf", "c3t_hf")}, c3=h / EV, c3t=h / EV, vg=(h + ref) / EV, mg=(h + ref) / EV); return d
    T = {"p": [st("p1", 0.0)], "b": [st("b1", -(E1 + Ea), ref=err[0], w=wide)]}; T["b"][0]["lam"] = lam / EV
    T.update({f"t:{k}": [st(f"t_{k}", -(E1 + Ea) + v, end=push or None, ref=err[1])] for k, v in B.items()}); T["o:c1"] = [st("o1", o)]
    return T


def tied(k):
    """red_orca 의 시험 구조 (EC + Na) 를 이온이 카보닐 산소에 붙은 꼴로 옮긴 것."""
    a = [(e, list(p)) for e, p in R.ECX[k]]; o, c = a[1][1], a[2][1]; d = math.dist(o, c); a[0] = ("Na", [o[q] + 2.2 * (o[q] - c[q]) / d for q in range(3)]); return a


def selftest():
    import shutil
    ok = bad = 0; T0 = tempfile.mkdtemp(prefix="sib_read_"); keep = dict(os.environ)

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = (ok + 1, bad) if c else (ok, bad + 1)

    def refuse(f, w=""):
        try:
            f(); return False
        except Refuse as e:
            return w in str(e)
    near = lambda a, b, e=1e-6: a is not None and b is not None and abs(a - b) < e
    try:
        # 빠르기와 점수
        def slow(U, E1, lam, kc):
            """처음 끊길 때까지의 시간을 두 상태의 선형식으로 따로 푼 것."""
            g = U - E1; kp = KTH * math.exp(-((lam + g) ** 2) / (4 * lam) / KT); km = kp * math.exp(g / KT); return (kc / (km + kc)) / (1 / kp + 1 / (km + kc))      # τp = 1/k⁺ + τb, τb = 1/(k⁻+kc) + k⁻τp/(k⁻+kc)
        X = [(u, 0.1, lam, KTH * math.exp(-b / KT)) for u in (-0.6, 0.0, 0.1, 0.3) for lam in (0.6, 1.3) for b in (0.05, 0.4, 0.8)]; chk(all(abs(rate(*x) / slow(*x) - 1) < 1e-9 for x in X), "빠르기: 처음 끊길 때까지의 시간을 따로 푼 것과 같다 (24 조합)")
        kc = lambda b: KTH * math.exp(-b / KT); chk(onset(0.6, 1.5, [0.80], 1.0) is None and kc(0.80) < 0.2 and onset(0.6, 1.5, [0.80], 0.01) is not None, "⛔음성: 장벽 0.80 eV 는 어떤 전위에서도 1 초에 한 번에 닿지 않는다 (0.01 번에는 닿는다)")
        u = onset(0.1, 1.2, [0.4], 1.0); chk(near(rate(u, 0.1, 1.2, kc(0.4)), 1.0, 1e-6) and rate(u + 0.01, 0.1, 1.2, kc(0.4)) < 1 < rate(u - 0.01, 0.1, 1.2, kc(0.4)), "점수: 정한 빠르기에 닿는 가장 높은 전위")
        fast = onset(0.1, 1.2, [0.0], 1.0); chk(0 < R.u_electron(0.1, 1.2, R.delta(1.0)) - fast < 6e-3, "점수: 끊기는 데 걸림이 없으면 전자를 받는 단계의 식과 5 mV 안에서 같다 (돌려주는 몫만큼만 낮다)")
        lim = onset(0.1, 0.05, [0.6], 1.0); chk(near(lim, 0.1 + KT * math.log(kc(0.6) - 1), 2e-3), "점수: 전자가 빨리 오가면 끊기는 단계가 정한다")
        chk(onset(0.1, 1.2, [0.4, 0.4], 1.0) > u and near(onset(0.1, 1.2, [-0.2], 1.0), fast) and refuse(lambda: onset(0.1, 0.0, [0.4], 1.0), "양수"), "점수: 끊길 길이 둘이면 더 빠르다 · 음수 장벽은 0 으로 · ⛔음성: λ 가 0 이하면 거부")
        # 숫자
        S1 = {"name": "na_x", "cation": "Na", "carbonyl": [1, 2, 3, 4], "bonds": {"c1": [2, 3, 1.3], "e1": [3, 5, 1.4], "c2": [2, 4, 1.3], "e2": [4, 6, 1.4]}, "same": {}, "core": True}
        n = numbers(S1, fake_table(-0.3, lam=0.9)); chk(n["모자람"] == [] and all(near(v, -0.3) for v in n["E1"].values()) and len(n["E1"]) == 6 and near(n["B"]["v 30"]["c1"], 0.4) and near(n["B"]["m 65"]["e2"], 0.65) and near(n["λ_안"], 0.9) and n["결합"] == {"찾음": ["c1", "c2", "e1", "e2"], "못_찾음": []}, "숫자: 전위 · 장벽 · λ 를 여섯 조합에서 되돌려 준다")
        chk(near(n["끊긴_뒤"]["v"]["c1"], 1.0 - 1.73) and n["구조"]["v"]["b"] == "x__b1", "숫자: 끊긴 뒤의 값은 따로 싣고 · 쓴 구조의 이름을 남긴다")
        T = fake_table(); [T["b"][0].pop(k) for k in ("m10",)]; chk(any("M06-2X ε 10 b" in w for w in numbers(S1, T)["모자람"]), "⛔음성: 유전율의 한 점이 하나 없으면 모자라다고 한다 (열여섯 조합으로 넘어가지 않는다)")
        T = fake_table(push=False); chk(any("잇는지 안 봤다" in w for w in numbers(S1, T)["모자람"]), "⛔음성: 가장 낮은 고비를 양쪽으로 안 밀어 봤으면 모자라다")
        T = fake_table(); T.pop("b"); chk(numbers(S1, T)["모자람"] == ["정한 탐색에서 닫힌 꼴을 찾지 못했다"], "⛔음성: 닫힌 꼴이 없으면 그렇게만 말한다 ('저절로 끊긴다' 고 하지 않는다)")
        T = fake_table(); T["b"][0].pop("vf"); chk(any("바깥 함수의 몫을 못 쟀다 (b)" in w for w in numbers(S1, T)["모자람"]), "⛔음성: 온전한 기저의 확인에서 빠진 상태를 조용히 넘기지 않는다")
        n = numbers(S1, fake_table(-0.3, wide=0.08)); chk(n["온전한_기저"] and near(n["E1"]["v 30"], -0.38) and near(n["E1"]["m 10"], -0.38) and near(n["B"]["v 30"]["c1"], 0.32) and not numbers(S1, fake_table(wide=0.04))["온전한_기저"], "숫자: 바깥 함수의 몫이 0.05 eV 를 넘으면 두 방법 다 온전한 기저의 값으로 셈한다")
        T = fake_table(wide=0.08); T["b"][0].pop("mf"); chk(any("한 점이 모자라다" in w for w in numbers(S1, T)["모자람"]), "⛔음성: 그때 M06-2X 의 온전한 기저가 없으면 모자라다")
        T = fake_table(); T["b"].append({**T["b"][0], "id": "x__b2", "v": T["b"][0]["v"] - 0.002, "lam": 9.9}); T["b"][0]["lam"] = 0.5 / EV; n = numbers(S1, T); chk(n["구조"]["v"]["b"] == "x__b2" and n["구조"]["m"]["b"] == "x__b1" and near(n["λ_안"], 9.9 * EV, 1e-3), "숫자: 방법마다 그 방법에서 가장 낮은 구조를 쓰고, λ 도 그 구조의 것이다 (다른 구조의 것을 섞지 않는다)")
        T["b"][1].pop("v"); chk(numbers(S1, T)["모자람"] == ["한 점이 모자라다"], "⛔음성: 후보 하나의 한 점이 없으면 남은 것에서 고르지 않는다")
        S2 = {**S1, "same": {"c2": "c1", "e2": "e1"}}; n = numbers(S2, fake_table(B={"c1": 0.5, "c2": 0.42, "e2": 0.7})); chk(near(n["B"]["v 30"]["c1"], 0.42) and n["결합"] == {"찾음": ["c1", "e1"], "못_찾음": []}, "숫자: 두 쪽이 같은 고리는 두 결합을 하나로 보고 낮은 쪽을 쓴다")
        # 기준 계산
        three = ("na_ec", "na_fec", "na_emc"); tabs = lambda **k: {m: fake_table(-0.3, name=m, err=k.get(m, (0.0, 0.0))) for m in three}; r = reference(tabs(), three)
        chk(r["쓴_기준"] == "(T0)" and all(r["방법"][f]["ok"] and len(r["방법"][f]["짝"]) == 6 for f in FUN), "기준 계산: 세 분자 × 두 상태의 짝 여섯")
        chk(reference(tabs(na_ec=(0.3, 0.3), na_fec=(0.3, 0.3), na_emc=(0.3, 0.3)), three)["방법"]["v"]["ok"] and reference(tabs(na_fec=(0.0, 0.11)), three)["방법"]["v"]["ok"] is False and reference(tabs(na_fec=(0.09, 0.0)), three)["방법"]["m"]["ok"], "기준 계산: 분자마다 같은 어긋남은 지워지고 · 0.10 eV 를 넘으면 벗어난다")
        T = tabs(); [T[m][k][0].pop("x4") for m, k in (("na_ec", "t:c1"), ("na_fec", "b"), ("na_emc", "b"), ("na_emc", "t:c1"))]; r = reference(T, three); chk(all(r["방법"][f]["ok"] is None for f in FUN) and r["방법"]["v"]["까닭"], "⛔음성: 견줄 짝이 모자라면 (하나도 없어도) '넘음' 이 아니라 '확인하지 못함' 이다")
        T = tabs(); T["na_fec"]["b"][0]["x3_hf"] = 0.01; chk(reference(T, three)["방법"]["v"]["ok"] is None and "다른 전자 상태" in " ".join(reference(T, three)["방법"]["v"]["까닭"]), "⛔음성: 기준 계산들의 하트리–폭이 다른 상태면 쓰지 않는다")
        T = tabs(); T["na_fec"]["b"][0]["c3t"] += 0.06 / EV; r = reference(T, three); s_ = r["방법"]["v"]["짝"]["na_ec − na_fec (b)"]; T["na_fec"]["b"][0]["c3t"] -= 0.02 / EV; chk(r["쓴_기준"] == "(T1)" and near(s_, 0.06) and reference(T, three)["쓴_기준"] == "(T0)", "기준 계산: (T1) 이 0.05 eV 넘게 다르면 (T1) 을 쓴다")
        T = tabs(); T["na_fec"]["b"][0].pop("c3t"); chk(reference(T, three)["방법"]["v"]["ok"] is None, "⛔음성: (T1) 이 빠졌으면 확인하지 못한 것이다")
        T = tabs(); T["na_ec"]["t:e1"] = [{**T["na_ec"]["t:e1"][0], "m": T["na_ec"]["t:c1"][0]["m"] - 0.004, "c3": None}]; r = reference(T, three); chk(r["방법"]["v"]["ok"] and r["방법"]["m"]["ok"] is None, "⛔음성: 한 방법에서만 가장 낮은 고비가 바뀌면 그 고비의 기준 계산도 있어야 한다")
        # 기준 분자
        z = {m: {0: 0.0, -1: -(R.RULE["g0"][m] + R.RULE["g0_ref"]) / EV} for m in G0}; off = lambda d, m="fec": {**z, m: {0: 0.0, -1: z[m][-1] - d / EV}}
        chk(basics(z)["ok"] and basics(off(0.07))["ok"] and basics(off(0.09))["ok"] is False and basics(off(-0.09))["ok"] is False and basics({**z, "tfdmc": {0: 0.0}})["ok"] is None and basics({})["ok"] is None, "기준 분자: 넷 다 0.08 V 안 · 벗어나면 잡고 · 하나라도 없으면 확인하지 못한 것이다")
        # 판정
        sp = {n: {**S1, "name": n, "cation": n[:2].title(), "cc": n in three} for n in (*three, "na_pc", "li_ec", "li_fec")}
        base = lambda **k: {n: fake_table(**{**dict(E1={"na_ec": -0.3, "na_fec": 0.0, "na_emc": -0.35, "na_pc": -0.32, "li_ec": -0.2, "li_fec": 0.2}[n], name=n, cat=n[:2].title()), **k.get(n, {})}) for n in sp}
        V = verdicts(sp, base(), z); q = V["짝"]["na_ec ↔ na_fec"]; chk(V["막는_까닭"] == [] and q["전자를_받는_전위"]["판정"] == "뒤가 높다" and near(q["전자를_받는_전위"]["차"], -0.3) and q["끊기는_장벽"]["판정"] == "가르지 못한다" and q["점수"]["판정"] == "뒤가 높다" and "na_ec ↔ li_ec" not in V["짝"], "짝: 문턱을 넘고 부호가 다 같으면 앞뒤를 말한다 (전위 · 점수) · 장벽이 같으면 가르지 못한다 · 이온이 다르면 짝을 짓지 않는다")
        chk(V["짝"]["na_ec ↔ na_emc"]["전자를_받는_전위"]["판정"] == "가르지 못한다" and len(CASES) == 48, "짝: 0.05 V 는 가르지 못한다 · 점수는 마흔여덟 조합 (범함수 둘 · 유전율 셋 · 빠르기 둘 · λ_밖 넷)")
        V = verdicts(sp, base(na_fec=dict(dv={("m", "65"): -0.4})), z); q = V["짝"]["na_ec ↔ na_fec"]; chk(q["전자를_받는_전위"]["판정"] == "가르지 못한다" and "부호" in q["전자를_받는_전위"]["까닭"][0], "⛔음성: 한 조합 (M06-2X · ε 65) 에서만 부호가 뒤집혀도 가르지 못한다")
        t = base(); [d.update(mg=d["mg"] + 0.12 / EV) for k in ("b", "t:c1") for d in t["na_fec"][k]]; [d.update({x: d[x] - 0.24 / EV for x in ("m", "m10", "m65")}) for k in ("b", "t:c1", "t:c2", "t:e1", "t:e2") for d in t["na_fec"][k]]
        V = verdicts(sp, t, z); chk(any("M06-2X" in w and "어긋나" in w for w in V["막는_까닭"]) and all(v[q]["판정"] == "보류" and "차" not in v[q] for k, v in V["짝"].items() for q in v), "⛔음성: 기준 계산에서 어긋난 방법이 있으면 (그 값이 순서를 바꾸더라도) 어떤 짝도 앞뒤를 내지 않는다")
        t = base(); t["na_emc"]["b"][0].pop("x4"); V = verdicts(sp, t, z); chk(all("다 확인하지 못했다" in " ".join(v["전자를_받는_전위"]["까닭"]) and v["전자를_받는_전위"]["판정"] == "보류" for v in V["짝"].values()), "⛔음성: 기준 계산이 하나라도 빠지면 (EMC 의 것이라도) EC ↔ FEC 까지 모두 보류")
        t = base(); t["na_fec"]["b"][0].pop("vf"); V = verdicts(sp, t, z); chk(V["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "보류" and V["짝"]["na_ec ↔ na_pc"]["전자를_받는_전위"]["판정"] == "가르지 못한다", "⛔음성: 확인하지 못한 종이 낀 짝만 보류한다 (나머지는 그대로)")
        chk(all(v["전자를_받는_전위"]["판정"] == "보류" for v in verdicts(sp, base(), off(0.2))["짝"].values()) and all(v["점수"]["판정"] == "보류" for v in verdicts(sp, base(), {})["짝"].values()), "⛔음성: 기준 분자가 어긋나거나 없으면 모두 보류")
        V = verdicts(sp, base(li_fec=dict(E1=-0.9)), z); chk(V["대조"]["Li⁺ 의 FEC ↔ EC"]["ok"] is False and V["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"]["판정"] == "보류" and V["짝"]["li_ec ↔ li_fec"]["전자를_받는_전위"]["판정"] == "앞이 높다", "⛔음성: Li⁺ 에서 잰 것과 거꾸로 나오면 Na⁺ 의 짝은 모두 보류 (Li⁺ 의 값은 그대로 보인다)")
        chk("EC 의 Na ↔ Li (적기만 한다)" in V["대조"]["Li⁺ 의 FEC ↔ EC"] and V["대조"]["Li⁺ 의 FEC ↔ EC"]["값"][0] < 0, "Li⁺ 의 대조: EC 의 이동은 적기만 한다")
        hi = {"c1": 0.75, "e1": 0.9, "c2": 0.8, "e2": 0.95}; V = verdicts(sp, base(na_pc=dict(B=hi)), z); j = V["짝"]["na_ec ↔ na_pc"]["끊기는_장벽"]; chk(j["판정"] == "앞이 낮다" and near(j["차"], -0.35), "장벽: 가장 낮은 고비끼리 견준다")
        V = verdicts(sp, base(na_pc=dict(B={k: v for k, v in hi.items() if k != "e2"})), z); a_ = V["짝"]["na_ec ↔ na_pc"]["끊기는_장벽"]; V = verdicts(sp, base(na_pc=dict(B=hi), na_ec=dict(B={"c1": 0.4, "e1": 0.6})), z); chk(a_["판정"] == "보류" and "e2" in a_["까닭"][0] and V["짝"]["na_ec ↔ na_pc"]["끊기는_장벽"]["판정"] == "앞이 낮다", "⛔음성: 장벽이 높다고 할 쪽에 못 찾은 길이 있으면 보류 · 낮다고 할 쪽에 있으면 괜찮다")
        V = verdicts(sp, base(na_fec=dict(B={k: 0.80 for k in hi}, E1=0.6)), z); q = V["짝"]["na_ec ↔ na_fec"]; chk(q["점수"]["판정"] == "보류" and "닿지 않는" in q["점수"]["까닭"][0] and q["전자를_받는_전위"]["판정"] == "뒤가 높다" and q["끊기는_장벽"]["판정"] == "앞이 낮다", "⛔음성: 정한 빠르기에 못 닿는 분자에는 점수의 앞뒤를 내지 않는다 (전위와 장벽은 따로 말한다)")
        low = {k: 0.05 for k in hi}; V = verdicts(sp, base(na_ec=dict(E1=0.0, B=low, lam=1.0), na_fec=dict(E1=0.16, B=low, lam=1.0)), z); q = V["짝"]["na_ec ↔ na_fec"]["점수"]; chk(q["판정"] == "가르지 못한다" and q["범위"][0] < 0 < q["범위"][1], "⛔음성: 두 분자의 λ_밖 을 따로 흔들었을 때 뒤집히면 가르지 못한다")
        V = verdicts(sp, base(na_ec=dict(E1=0.0, B=low, lam=0.2), na_fec=dict(E1=0.0, B=low, lam=1.0)), z); q = V["짝"]["na_ec ↔ na_fec"]["점수"]; chk(q["판정"] == "가르지 못한다" and min(abs(v) for v in q["차"].values()) < 0.15, "⛔음성: λ_밖 한 값에서만 문턱을 넘으면 (평균은 넘어도) 가르지 못한다")
        chk(judge({(f, e): 0.15 for f in FUN for e in EPS}, [], "앞", "뒤", "전위")["판정"] == "가르지 못한다" and judge({(f, e): 0.1501 for f in FUN for e in EPS}, [], "앞", "뒤", "전위")["판정"] == "앞", "문턱: 0.15 와 똑같으면 넘은 것이 아니다")
        # 꼴
        A = [e for e, _ in R.ECX["p"]]; P = lambda k: [p for _, p in R.ECX[k]]; ref = graph(A, P("p")); E = {"name": "na_ec", "atoms": A, "metal": [0], "mol": list(range(1, 11)), "carbonyl": [1, 2, 3, 6], "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}, "same": {}}
        chk(sorted(ref) == [(1, 2), (2, 3), (2, 6), (3, 4), (4, 5), (4, 7), (4, 8), (5, 6), (5, 9), (5, 10)], "꼴: 받기 전 구조에서 결합 열 개를 잇는다 (금속은 안 잇는다)")
        on = lambda i: [1.0 if k == i else 0.0 for k in range(11)]; move = lambda *w: [[c for c in next((v for j, v in w if j == i), (0.0, 0.0, 0.0))] for i in range(11)]; tt = tied("t"); v34 = [tt[3][1][q] - tt[4][1][q] for q in range(3)]; good = move((3, [c * 0.5 for c in v34]), (4, [-c * 0.5 for c in v34]))
        f0 = fit(E, "t:e1", tt, on(2), good, ref); chk(f0[0] == [] and near(share(tt, good, 3, 4), 1.0, 1e-9) and near(f0[1]["몫"]["e1"], 1.0, 1e-3), "고비의 자격: 전자가 분자에 있고 그 결합이 늘어나면 된다")
        w = fit(E, "t:c1", tt, on(0), move((8, (0.0, 0.0, 1.0))), ref)[0]; chk(any("전자가 분자에 있지 않다" in x for x in w) and any("결합을 늘리지 않는다" in x for x in w), "⛔음성: 전자가 Na 에 있거나, 수소만 움직이는 떨림은 고비로 안 쓴다")
        slide = move((0, (0.6, 0.0, 0.0)), (3, [c * 0.02 for c in v34])); chk(any("늘리지 않는다" in x for x in fit(E, "t:e1", tt, on(2), slide, ref)[0]), "⛔음성: 이온만 미끄러지는 떨림도 안 쓴다")
        both = move((3, [c * 0.5 for c in v34]), (4, [-c * 0.5 for c in v34]), (2, [0.8 * (tt[2][1][q] - tt[6][1][q]) for q in range(3)])); f1 = fit(E, "t:e1", tt, on(2), both, ref); chk(f1[0] == [] and f1[1].get("함께") == ["c2"] and "함께" not in f0[1], "고비: 함께 늘어나는 결합을 적는다 (절반 넘게)")
        far = [(e, [p[0] + (6.0 if i == 0 else 0.0), *p[1:]]) for i, (e, p) in enumerate(R.ECX["p"])]; two = dict(E, atoms=A + ["Na"], metal=[0, 11]); far2 = R.ECX["p"] + [("Na", [20.0, 0.0, 0.0])]; chk(any("떨어져 있다" in x for x in fit(E, "p", far, None, None, ref)[0]) and any("Na11" in x for x in fit(two, "p", far2, None, None, ref)[0]) and fit(E, "p", tied("p"), None, None, ref)[0] == [], "⛔음성: 금속 이온이 떨어진 꼴 (둘째 이온이라도) 은 안 쓴다")
        co = [(e, [p[0], p[1], p[2] - (1.4 if i in (0, 1) else 0.0)]) for i, (e, p) in enumerate(R.ECX["p"])]; hh = [(e, ([R.ECX["p"][1][1][0] + 0.9, *R.ECX["p"][1][1][1:]] if i == 7 else p)) for i, (e, p) in enumerate(R.ECX["p"])]; chk(any("O1–C2" in x for x in fit(E, "b", co, on(2), None, ref)[0]) and any("바뀌었다" in x for x in fit(E, "p", hh, None, None, ref)[0]) and fit(E, "o:e1", tied("o"), on(4), None, ref)[0] == [], "⛔음성: 표에 없는 결합 (C=O) 이 늘거나 수소가 옮겨 간 것은 다른 분자다 · 끊긴 꼴은 그대로 받는다")
        # 이성질체 (봉인한 시작 구조로)
        root = os.path.join(R.REPO, "db", "inputs", "sib_reduction_2026_12_30"); got = {}
        for m in ("fec", "mfdmc", "dfdmc", "tfdmc"):
            a = R.read_xyz(os.path.join(root, "starts", f"g0_{m}__z1.xyz")); at = [e for e, _ in a]; got[m] = ends(at, graph(at, [p for _, p in a]))
        chk(got == {"fec": (0, 1), "mfdmc": (0, 1), "dfdmc": (0, 2), "tfdmc": (0, 3)} and got["dfdmc"] != G0["dfdmc"][1] and got["tfdmc"] != G0["tfdmc"][1], "⛔음성: 1 단계의 기준 분자 둘은 논문과 다른 이성질체다 (구조에서 직접 센 F 의 자리)")
    finally:
        os.environ.clear(); os.environ.update(keep); shutil.rmtree(T0, ignore_errors=True)
    print(f"통과 {ok} · 실패 {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
