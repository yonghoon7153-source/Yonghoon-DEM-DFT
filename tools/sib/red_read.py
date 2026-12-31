#!/usr/bin/env python3
"""red_read.py — SIB 환원 차례 · 1 단계의 판독 (개정 1 = D-2026-12-30-sib-reduction-order-amend1 · 반박 HG 를 받아 새로 썼다 · 결과를 열기 전). 표준 라이브러리만 쓴다.
잡 하나의 증거와 상태는 red_job.py 가 본다. 여기서는 구조를 고르고, 대조를 보고, 말한다 (red_orca.py 의 read 는 판정에 쓰지 않는다).

  python3 tools/sib/red_read.py need <세트>=<결과> [<세트>=<결과> …] [--extra <목록>=<결과> …] [--build <새 목록 폴더>] [--자세히]      모자란 한 점 · 밀기 · 기준 계산 (값은 안 찍는다)
  python3 tools/sib/red_read.py read <세트>=<결과> [<세트>=<결과> …] [--extra <목록>=<결과> …] --json F                              고르기 · 대조 · 짝 (화면에는 말만 · 숫자는 F 에만)
  python3 tools/sib/red_read.py --selftest

골격 (HG): ① '모른다' 와 '아니다' 를 가른다 — 증거가 깨졌거나 계산이 안 된 것은 빼지 않는다. 빼면 최저가 바뀔 수 있기 때문이다.
          ② 상태마다 고른 구조가 방법마다 하나뿐이고, 밀기 · λ · 유전율 · 온전한 기저 · 기준 계산이 다 그 구조를 쓴다. need 와 read 는 같은 길로 간다.
          ③ 더 낮은 구조가 남아 있을 수 있으면, 그것이 뒤집을 수 있는 말만 막는다 (남은 고비는 장벽을 낮출 뿐이다).
싣는 양 (개정 1 ㄱ): 전자를 받는 전위 E₁ · 첫 결합이 끊기는 장벽 B (결합마다) · 끊긴 꼴의 에너지. 시작 전위는 조건부 점수로 기록에만 남긴다: 1/k = 1/k⁺ + (1 + k⁻/k⁺)/k_끊김 이 정한 빠르기에 닿는 가장 높은 전위.
종료 코드: 0 읽었다 (판정이 보류여도 0) · 2 거부.

⛔ 이 도구가 못 하는 것
  · '전해질 안에서 무엇이 먼저 깨진다' 를 말하지 않는다. Na⁺ 하나에 붙은 분자끼리, 같은 조건에서 견준 것뿐이다.
  · 훑지 않은 구조는 모른다. 못 낸 시작과 못 찾은 결합은 알지만, 떠올리지 못한 길은 모른다.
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
import red_job as J  # noqa: E402
import red_orca as R  # noqa: E402

Z, Refuse, EV, KT, KTH = R.Z, R.Refuse, R.EV, R.KT, R.KTH
FULL, PUSH, REF, GOOD, MOVED, OUT, NONE, UNKNOWN = J.FULL, J.PUSH, J.REF, J.GOOD, J.MOVED, J.OUT, J.NONE, J.UNKNOWN
AMEND = "D-2026-12-30-sib-reduction-order-amend1"
GATED = "D-2026-12-30-sib-reduction-order-amend2"                    # 기준 계산과의 확인을 양마다 따로 본다
WRONG = {"g0_dfdmc", "g0_tfdmc"}                              # 1 단계의 것 — 논문의 분자가 아니라 다른 이성질체다 (HF P0-1). 보충 세트의 g0r_ 로 바꿔 읽는다
G0 = {"fec": ("g0_fec", (0, 1)), "mfdmc": ("g0_mfdmc", (0, 1)), "dfdmc": ("g0r_dfdmc", (1, 1)), "tfdmc": ("g0r_tfdmc", (1, 2))}      # 종 · 두 끝 탄소에 붙은 F 의 수 (Zhang 2022 의 그림 S1 에서 직접 셌다)
RULE2 = {"t1_eV": 0.05, "hf_same": 2e-4, "hf_qz": 0.08, "push": 0.20, "order": R.RULE["order_V"], "pairs": 6, "tol": 1e-6, "same_E": 1e-6}
#   t1_eV (T) 와 (T1) 이 이만큼 다르면 다 (T1) 로 · hf_same 같은 기저의 하트리–폭이 같은 상태인가 (Eh) · hf_qz 사중 기저가 낮춰도 되는 폭 (Eh) · push 고비를 양쪽으로 미는 크기 (Å) · tol 문턱에 걸친 반올림 (V · eV) · same_E 같은 잡의 두 결과가 같은가 (Eh)
Q = ("E1", "B", "점수")                                       # 짝을 견주는 양
GATE = {"E1": ("b",), "B": ("b", "t"), "점수": ("b", "t")}      # 양마다 보는 기준 계산의 짝 (b = 닫힌 꼴 셋 · t = 고비 셋) — 개정 2: 전위의 식에는 고비가 안 들어가므로 닫힌 꼴만 본다
KOQ = {"E1": "전자를_받는_전위", "B": "끊기는_장벽", "점수": "점수"}
FUN, EPS = ("v", "m"), ("30", "10", "65")
KOF = {"v": "ωB97X-V", "m": "M06-2X"}
UNK = type("모름", (), {"__repr__": lambda s: "모름", "__bool__": lambda s: False})()


def ends(at, g):
    """카보닐에 이은 두 산소의 반대쪽 탄소에 붙은 F 의 수 (작은 것 먼저) — 이성질체를 가른다."""
    nb = lambda i: [b if a == i else a for a, b in g if i in (a, b)]
    cab = [i for i, e in enumerate(at) if e == "C" and sum(at[j] == "O" for j in nb(i)) == 3]
    if len(cab) != 1:
        return None
    tip = [k for o in nb(cab[0]) if at[o] == "O" for k in nb(o) if at[k] == "C" and k != cab[0]]
    return tuple(sorted(sum(at[j] == "F" for j in nb(t)) for t in tip))


def alike(s, g):
    """화학식으로 같은 결합 → {뒤의 이름: 앞의 이름} — 원자마다 이웃의 종류를 되풀이해 견준다. 세트의 same 이 비어 있어도 DMC 의 두 쪽은 같은 결합이다."""
    lab = {i: e for i, e in enumerate(s["atoms"])}
    for _ in s["atoms"]:
        k = {i: (str(lab[i]), tuple(sorted(str(lab[b if a == i else a]) for a, b in g if i in (a, b)))) for i in lab}; W = {v: n for n, v in enumerate(sorted(set(k.values())))}; lab = {i: W[v] for i, v in k.items()}
    first = {}; return {q: first[c] for q, (i, j, _) in s["bonds"].items() for c in [tuple(sorted((lab[i], lab[j])))] if first.setdefault(c, q) != q}


# ── 세트와 목록을 한데 ───────────────────────────────────────────────────────
class Pool:
    """세트 여럿 (1 단계 · 보충) 과 목록의 결과들 → 종마다 시작을 한데 모으고 잡을 하나씩 읽어 준다."""
    def __init__(self, parts, extra=()):
        P = [R.Run(s, w) for s, w in parts]; first = [p for p in P if not p.doc.get("앞_세트")]; self.P = first + [p for p in P if p not in first]; self.seals = [p.seal for p in self.P]
        if len(first) != 1 or any(p.doc["앞_세트"]["봉인"] != first[0].seal for p in self.P[1:]):
            raise Refuse("1 단계의 세트 하나와, 그것을 앞 세트로 가리키는 보충 세트를 준다")
        self.sp, self.starts, self.memo, self.gref, self.bad, self.blind, ids = {}, {}, {}, {}, {}, [], set()
        for n, p in enumerate(self.P):
            for s in p.doc["species"]:
                if s["name"] in WRONG:
                    continue
                o = self.sp.setdefault(s["name"], dict(s)); o["cc"] = bool(o.get("cc") or s.get("cc"))
                if any(o.get(k) != s.get(k) for k in ("atoms", "metal", "mol", "carbonyl", "bonds", "same", "cation", "core")):
                    raise Refuse(f"{s['name']}: 두 세트의 표가 다르다")
            for x in p.doc["starts"]:
                if x["species"] in WRONG:
                    continue
                if x["id"] in ids:
                    raise Refuse(f"{x['id']}: 두 세트에 같은 이름이 있다")
                ids.add(x["id"]); self.starts.setdefault(x["species"], []).append({**x, "_p": n})
        self.S = [J.Seals(p.work) for p in self.P]; self.E = []; self.again = {}      # 못 낸 시작 → 그것을 한 번 더 낸 시작 (뒤의 세트에 '다시' 로 적혀 있다)
        for n, L in self.starts.items():
            for x in L:
                if x.get("다시"):
                    o = next((y for y in L if y["id"] == x["다시"]), None)
                    if o is None or o is x or any(o.get(k) != x.get(k) for k in ("kind", "bond", "q", "mult")):
                        raise Refuse(f"{x['id']}: 다시 냈다는 시작 ({x['다시']}) 과 같은 것이 아니다")
                    self.again[o["id"]] = x["id"]
        for root, work in extra:
            d, h = listed(root)
            if sorted(d["앞_세트의_봉인"]) != sorted(self.seals):
                raise Refuse(f"목록이 다른 세트의 것이다: {os.path.basename(root)}")
            self.E.append((root, work, J.Seals(work), {j["name"] for j in d["jobs"]}, d, h))
        for n, L in self.starts.items():                      # 받기 전 꼴 (시작 구조) 의 결합 표 — 끝난 꼴이 그 분자인지 보는 자
            x = next((x for x in L if x["mult"] == 1), None) or L[0]; a = self.start(x); s, g = self.sp[n], J.graph([e for e, _ in a], [p for _, p in a]); self.gref[n] = g
            if s.get("carbonyl") and s.get("bonds"):
                same = alike(s, g)
                if any(same.get(q) != v for q, v in (s.get("same") or {}).items()):
                    raise Refuse(f"{n}: 세트가 같다고 적은 결합이 화학식으로는 같지 않다")
                s["same"] = same

    def start(self, x):
        return R.read_xyz(os.path.join(self.P[x["_p"]].root, "starts", x["id"] + ".xyz"))

    def glev(self, x):
        """그 시작의 구조를 내는 수준 — 해석적 진동이 CP-SCF 에서 꺼진 것만 수치 진동으로 넘어간다."""
        k = x["kind"] if x["kind"] in ("z", "t") else "g"; return R.NUM[k] if self.job(x, k)["코드"] == "cpscf" else k

    def geo(self, x):
        return self.job(x, self.glev(x))

    def pushed(self, x, lev):
        g = self.geo(x); t = open(os.path.join(self.P[x["_p"]].work, g["잡"], g["잡"] + ".out"), encoding="utf-8", errors="replace").read()
        return J.push_xyz(g["a"], R.mode_vector(t, len(g["a"])), 1 if lev == "fp" else -1, RULE2["push"])

    def text(self, x, lev):
        """(이름, 입력) — 세트의 것은 시작 구조에서, 나머지는 고른 구조에서 규칙이 다시 짓는다."""
        n = f"{x['id']}.{lev}"; s = self.sp[x["species"]]; q, m = (x["q"] + 1, 1) if lev == "lam" else (x["q"], x["mult"])
        a = self.start(x) if lev in R.OPTS else self.pushed(x, lev) if lev in PUSH else self.geo(x)["a"]; t = R.input_text(n, lev, q, m, a, s.get("core", True) and lev not in FULL)
        return n, t.replace("%scf MaxIter 300 end", f'%moinp "../{n}_a/{n}_a.gbw"\n%scf MaxIter 300 end') if FULL.get(lev) else t

    def first(self, x, lev):
        """이어받을 궤도를 내는 앞 계산의 (이름, 입력) — vr · mr 에만 있다."""
        n = f"{x['id']}.{lev}_a"; return n, R.input_text(n, FULL[lev], x["q"], x["mult"], self.geo(x)["a"], self.sp[x["species"]].get("core", True))

    def job(self, x, lev):
        """잡 하나 (red_job.read 의 사전). 결과가 여러 곳에 있으면 증거가 온전한 것을 쓰고, 온전한 것끼리 어긋나면 쓰지 않는다."""
        n = f"{x['id']}.{lev}"
        if n in self.memo:
            return self.memo[n]
        opt = lev in R.OPTS; g = None if opt else self.geo(x)
        if g is not None and g["상태"] != GOOD:                # 고를 수 없는 구조의 한 점은 읽지 않는다
            return {"잡": n, "상태": NONE, "왜": ["구조가 자격이 없다"], "코드": None, "E": None, "꼴": None, "곁": {}}
        C, s = [], self.sp[x["species"]]; W = [(self.P[x["_p"]].work, self.S[x["_p"]], None)] + ([] if opt else [(w, z, d) for _, w, z, N, d, _ in self.E if n in N])
        for folder, seals, listing in W:
            if not os.path.isdir(os.path.join(folder, n)):
                continue
            want = self.text(x, lev)[1]; r = J.read(n, lev, folder, s, x, want, seals, None if opt or lev in PUSH else g["a"], None if opt or lev in PUSH else g["꼴"], self.gref[x["species"]] if opt or lev in PUSH else None)
            if r["상태"] == GOOD and FULL.get(lev):
                self.took(x, lev, folder, seals, r)
            if r["상태"] == GOOD and lev in FULL and s.get("core", True):
                c = self.job(x, lev[0])                        # 온전한 기저는 속껍질 기저를 다 담는다 — 같은 상태면 더 높을 수 없다
                if c["상태"] == GOOD and r["E"] > c["E"] + J.LIM["basis"]:
                    r.update(상태=J.HAZY, 왜=["온전한 기저의 에너지가 속껍질 기저보다 높다 — 다른 전자 상태다"], 코드="excited")
            if r["상태"] != NONE:
                C.append(r)
        sure = [r for r in C if r["상태"] not in UNKNOWN]
        if len(sure) > 1 and (len({(r["상태"], r["꼴"]) for r in sure}) > 1 or max(r["E"] for r in sure) - min(r["E"] for r in sure) > RULE2["same_E"]):
            sure = []; C = [dict(C[0], 상태=J.BROKEN, 왜=["같은 잡의 결과 둘이 서로 다르다"], 코드="conflict")]
        r = self.memo[n] = (sure or sorted(C, key=lambda r: UNKNOWN.index(r["상태"])) or [{"잡": n, "상태": NONE, "왜": ["아직 안 냈다"], "코드": None, "E": None, "꼴": None, "곁": {}}])[0]
        if r["상태"] in (J.HAZY, J.TECH, J.BROKEN) and r["코드"] != "cpscf":
            self.bad[n] = f"{r['상태']} — {r['왜'][0]}"
        if r["상태"] == GOOD and "S2" in r["곁"] and r["곁"]["S2"] is None:
            self.blind.append(n)                               # <S²> 의 줄이 없어 못 본 잡 — 조용히 넘기지 않고 센다
        return r

    def shaky(self):
        """열린 껍질의 결합 뭉치 (CC) 계산에서 T1 진단이 큰 잡 — 막지는 않고 적는다 (한 행렬식으로 충분한지 의심스럽다는 표지다)."""
        return {n: r["곁"]["T1"] for n, r in self.memo.items() if (r["곁"].get("T1") or 0) > J.LIM["T1"]}

    def took(self, x, lev, folder, seals, r):
        """궤도를 이어받은 한 점 — 앞 계산도 같은 자로 읽고, 물려준 파일이 그 계산의 것인지 본다."""
        n, want = self.first(x, lev); g = self.geo(x); a = J.read(n, FULL[lev], folder, self.sp[x["species"]], x, want, seals, g["a"], g["꼴"]); c = self.job(x, FULL[lev]); w = None
        if a["상태"] != GOOD:
            w = f"이어받을 궤도를 낸 앞 계산을 못 쓴다 ({a['왜'][0] if a['왜'] else a['상태']})"
        elif c["상태"] != GOOD or abs(a["E"] - c["E"]) > J.LIM["E"]:
            w = "이어받은 궤도가 속껍질 기저의 전자 상태가 아니다"
        elif not a["영수증"]["gbw_sha256"] or a["영수증"]["gbw_sha256"] != r["영수증"]["앞_gbw_sha256"]:
            w = "물려준 궤도 파일이 앞 계산의 것인지 영수증에서 확인되지 않는다"
        if w:
            r.update(상태=J.BROKEN, 왜=[w], 코드="donor")

    def linked(self, x, state):
        """고비를 양쪽으로 밀었을 때 한쪽은 닫힌 꼴, 한쪽은 그 결합이 끊긴 꼴로 가나 → True · False (둘 다 온전한데 잇지 않는다) · None (아직 안 밀었다) · UNK (밀었는데 읽을 수 없다)."""
        E = [self.job(x, lv) for lv in PUSH]
        if any(r["상태"] == NONE for r in E):
            return None
        if any(r["상태"] != GOOD for r in E):
            return UNK
        same = self.sp[x["species"]].get("same", {}); k = same.get(state[2:], state[2:]); W = [r["꼴"] for r in E]
        return W.count("닫힘") == 1 and any(w[:2] == "o:" and k in {same.get(q, q) for q in w[2:].split("+")} for w in W)


def listed(root):
    """목록 폴더 — red_list.py 의 봉인 대조를 그대로 쓴다."""
    import red_list as L
    return L.check(root)


# ── 종 하나 ─────────────────────────────────────────────────────────────────
class One:
    """종 하나 — 구조를 고르는 것부터 모자란 것을 적는 것까지 한 길로 간다."""
    def __init__(self, P, s):
        self.P, self.s, self.name = P, s, s["name"]; self.core, self.salt = s.get("core", True), not s.get("carbonyl"); self.kind = "기준" if self.name.startswith(("g0_", "g0r_")) else "맨" if not s.get("cation") else "염" if self.salt else "분자" if self.core else "금속"
        self.lack = {q: [] for q in (*Q, "끊긴", "기준", "곁")}; self.jobs, self.T, self.cut, self.open, self.look, self.full = {}, {}, {}, [], {}, False; self.risk = {k: [] for k in "pbtoaz"}; self.pick = {f: {} for f in FUN}; self.top = {f: None for f in FUN}; self.part = {}; self.count = {}
        self.gather()
        if not self.open and self.kind != "기준":
            self.choose()

    def ask(self, why, jobs=(), by=Q):
        for q in by:
            if why not in self.lack[q]:
                self.lack[q].append(why)
        for x, lv in jobs:
            self.jobs[(x["id"], lv)] = (x, lv)

    def gather(self):
        """구조를 푼 잡들 → 상태마다 낮은 것부터. 못 낸 것 · 못 읽은 것은 '더 낮은 것이 남아 있을 수 있다' 로 적는다."""
        for x in self.P.starts.get(self.name, []):
            r = self.P.geo(x); w = r["왜"][0] if r["왜"] else None; c = self.count.setdefault(x["kind"] + (f":{x['bond']}" if x.get("bond") else ""), {"시작": 0, "얻음": 0, "탈락": 0, "못 냄": 0}); c["시작"] += 1
            if r["상태"] == GOOD and self.kind == "기준":
                a = r["a"]; at = [e for e, _ in a]; g = ends(at, J.graph(at, [p for _, p in a])); want = next(e for q, e in G0.values() if q == self.name)
                if g != want:
                    r = dict(r, 상태=OUT); w = f"기준 분자의 구조가 논문과 다르다 (두 끝의 F {g} · 논문 {want})"
            self.look[x["id"]] = {"상태": r["상태"], "꼴": r["꼴"], **({"까닭": w} if w else {}), **({"곁": r["곁"]} if any(v is not None for v in r["곁"].values()) else {})}
            if r["상태"] == NONE:
                self.open.append(x["id"])
            elif r["상태"] == J.TECH and x["id"] in self.P.again:      # 계산이 안 됐던 시작을 한 번 더 냈다 — 새 시작이 제 몫으로 든다 (그것도 못 내면 거기서 적힌다)
                c["다시 냄"] = c.get("다시 냄", 0) + 1; self.look[x["id"]]["다시_낸_것"] = self.P.again[x["id"]]; self.P.bad.pop(r["잡"], None)
            elif r["상태"] in UNKNOWN:
                c["못 냄"] += 1; self.risk[x["kind"]].append(f"{x['id'].split('__')[1]}: {w}")
            elif r["상태"] == GOOD:
                c["얻음"] += 1; self.T.setdefault(r["꼴"], []).append((r["G"], x["id"], x))
            else:
                c["탈락"] += 1
        self.T = {k: sorted(v, key=lambda t: t[:2]) for k, v in self.T.items()}
        if self.open:
            self.ask(f"구조가 덜 끝났다 ({len(self.open)} 개)", (), tuple(self.lack))

    def near(self, k, f=None):
        """그 상태의 후보 — 끊어 낸 고비와, 그 방법에서 전자가 옮겨 앉은 것을 빼고, 가장 낮은 것과 1 kcal/mol 안의 둘째."""
        L = [t for t in self.T.get(k, []) if t[1] not in self.cut and (f is None or self.P.job(t[2], f)["상태"] != MOVED)]
        return [t[2] for t in L[:1] + [t for t in L[1:] if (t[0] - L[0][0]) * R.KCAL < R.RULE["near_kcal"]][:R.RULE["keep"] - 1]]

    def by(self, k):
        return Q + ("기준",) if k in ("p", "b") else ("B", "점수", "기준") if k[:2] == "t:" else ("끊긴",) if k[:2] == "o:" else ("곁",)

    def energy(self, x, f, by, full=None):
        """정밀한 한 점 (판정에 쓰는 기저) → E 또는 None. 없으면 달라고 적고, 못 읽으면 사람이 볼 것으로 적는다."""
        full = self.full if full is None else full; lv = f + "f" if full and self.core else f; r = self.P.job(x, lv)
        if r["상태"] == MOVED and lv in ("vf", "mf"):          # 온전한 기저에서 전자가 옮겨 앉은 것은 속껍질 기저의 궤도를 이어받아 다시 낸다
            lv = f + "r"; r = self.P.job(x, lv)
        if r["상태"] == GOOD:
            return r["E"]
        if r["상태"] == NONE:
            self.ask(f"한 점이 모자라다 ({R.KO[lv]})", [(x, lv)], by)
        else:
            self.ask(f"{x['id'].split('__')[1]} 의 {R.KO[lv]} 를 못 쓴다 — {r['왜'][0]}", (), by)
        return None

    def choose(self):
        self.settle()
        if self.core and self.kind in ("분자", "염"):
            w = self.wide()
            if w:
                self.full = True; self.settle()
        self.measure()

    def settle(self):
        """상태마다 방법마다 구조 하나. 가장 낮은 고비가 두 꼴을 잇지 않으면 끊어 내고 다시 고른다."""
        self.pick = {f: {k: self.one(k, f) for k in self.T} for f in FUN}
        for f in FUN:
            while True:
                t = self.lowest(f)
                if t is UNK or t is None or self.P.linked(t[1], t[0]) is not False:
                    break
                self.cut[t[1]["id"]] = "양쪽으로 밀었더니 닫힌 꼴과 끊긴 꼴을 잇지 않는다"; self.look[t[1]["id"]].update(상태=OUT, 까닭=self.cut[t[1]["id"]])
                for g in FUN:
                    self.pick[g][t[0]] = self.one(t[0], g)
            self.top[f] = t

    def one(self, k, f):
        L = self.near(k, f)
        if not L:
            return None
        E = [self.energy(x, f, self.by(k)) for x in L]
        return UNK if None in E else min(zip((e + self.P.geo(x)["dG"] for e, x in zip(E, L)), (x["id"] for x in L), L), key=lambda t: t[:2])[2]

    def lowest(self, f):
        """그 방법에서 가장 낮은 고비 (결합을 통틀어) → (상태, 시작) · None (고비가 없다) · UNK (모르는 결합이 있다 — 그것을 빼고 고르지 않는다)."""
        L = [(k, x) for k, x in self.pick[f].items() if k[:2] == "t:" and x is not None]
        if any(x is UNK for _, x in L):
            return UNK
        return min(L, key=lambda t: (self.energy(t[1], f, ()) + self.P.geo(t[1])["dG"], t[1]["id"])) if L else None

    def shift(self, x, p, f, by=()):
        """바깥 함수가 [x − p] 를 바꾸는 양 (eV) — 온전한 기저 − 속껍질 기저. 모르면 None."""
        E = [self.energy(y, f, by, full) for y in (x, p) for full in (True, False)]; return None if None in E else ((E[0] - E[2]) - (E[1] - E[3])) * EV

    def wide(self):
        """바깥 함수를 뺀 영향 — 두 방법에서 다 잰다. 0.05 eV 를 넘는 상태가 하나라도 있으면 True · 못 재면 None."""
        got = True
        for f in FUN:
            p = self.pick[f].get("p")
            for k, x in self.pick[f].items():
                if (k != "b" or self.salt) and k[:2] != "t:" or x is None:
                    continue
                if x is UNK or not p:
                    got = False; continue
                v = self.shift(x, p, f, self.by(k) + Q)
                if v is None:
                    got = False; continue
                self.part[f"{f} {k}"] = v
        big = any(abs(v) > R.RULE["core_err_V"] + RULE2["tol"] for v in self.part.values()); return True if big else False if got else None

    def measure(self):
        """고른 구조 위에서 셈할 것 — 유전율 · λ · 밀기 · 기준 계산. 다 같은 구조다."""
        car = self.kind == "분자"
        for k, w in (("p", "받기 전의 꼴이 없다"), ("b", "정한 탐색에서 닫힌 꼴을 찾지 못했다")):
            if (car or k == "p" and self.kind == "염") and not self.near(k):
                self.ask(w, (), Q + ("기준",))
        if car and not any(k[:2] == "t:" and self.near(k) for k in self.T):
            self.ask("고비를 하나도 못 찾았다", (), ("B", "점수", "기준"))
        for f in FUN:
            for k, x in self.pick[f].items():
                if x is None or x is UNK:
                    if x is None and self.near(k) and (k in ("p", "b") or k[:2] == "t:"):      # 후보는 있는데 그 방법에서는 다 전자가 옮겨 앉았다
                        self.ask(f"{KOF[f]} 에서 {k} 의 후보가 다 다른 전자 상태로 간다", (), self.by(k))
                    continue
                if car and (k in ("p", "b") or k[:2] == "t:"):
                    [self.point(x, f + e, self.by(k)) for e in EPS[1:]]
            b, p, t = self.pick[f].get("b"), self.pick[f].get("p"), self.top[f]
            if car and b:
                self.point(b, "lam", ("점수",))
            if car and p:
                self.point(p, "v", ("점수",))
            if t:
                w = self.P.linked(t[1], t[0])
                if w is None:
                    self.ask(f"가장 낮은 고비가 두 꼴을 잇는지 안 봤다 ({KOF[f]})", [(t[1], lv) for lv in PUSH if self.P.job(t[1], lv)["상태"] == NONE], ("B", "점수", "기준", "곁"))
                elif w is UNK:
                    self.ask(f"가장 낮은 고비를 민 것을 못 읽었다 ({KOF[f]}) — " + next(r["왜"][0] for r in (self.P.job(t[1], lv) for lv in PUSH) if r["상태"] != GOOD), (), ("B", "점수", "기준", "곁"))
            if self.s.get("cc") and car:
                for x in (p, b, t and t[1]):
                    [self.point(x, lv, ("기준",)) for lv in ("vg" if f == "v" else "mg", *REF[2:]) if x]
        same = self.s.get("same", {}); every = {same.get(k, k) for k in self.s["bonds"]}; self.found = sorted({same.get(k[2:], k[2:]) for k in self.T if k[:2] == "t:" and self.near(k)}); self.lost = sorted(every - set(self.found))

    def point(self, x, lv, by):
        r = self.P.job(x, lv)
        if r["상태"] == NONE:
            self.ask(f"한 점이 모자라다 ({R.KO[lv]})", [(x, lv)], by)
        elif r["상태"] != GOOD:
            self.ask(f"{x['id'].split('__')[1]} 의 {R.KO[lv]} 를 못 쓴다 — {r['왜'][0]}", (), by)
        return r["E"] if r["상태"] == GOOD else None

    # 숫자
    def G(self, k, f, e="30"):
        """고른 구조의 자유 에너지 (Eh) — 판정에 쓰는 기저의 값에, 유전율의 차는 속껍질 기저에서 낸 몫을 더한다. 모르면 None."""
        x = self.pick[f].get(k)
        if x is None or x is UNK:
            return None
        E = self.energy(x, f, ()); d = 0.0
        if e != "30":
            a, b = self.P.job(x, f + e), self.P.job(x, f); d = a["E"] - b["E"] if a["상태"] == b["상태"] == GOOD else None
        return None if E is None or d is None else E + d + self.P.geo(x)["dG"]

    def numbers(self):
        """분자 하나의 표 — 전위 · 장벽 · 끊긴 꼴 · λ · 모자란 것."""
        same, Ea = self.s.get("same", {}), R.RULE["Eabs"].get(self.s.get("cation"), 0.0); d = lambda a, b: None if a is None or b is None else (a - b) * EV; E1, B, br, lam = {}, {}, {}, {}
        for f in FUN:
            for e in EPS:
                b, p = self.G("b", f, e), self.G("p", f, e); v = d(b, p); E1[f"{f} {e}"] = None if v is None else -v - Ea; W = {}
                for k, x in self.pick[f].items():
                    if k[:2] == "t:" and x is not None:
                        q, v = same.get(k[2:], k[2:]), d(self.G(k, f, e), b); W[q] = v if q not in W else None if v is None or W[q] is None else min(W[q], v)
                B[f"{f} {e}"] = W
            p = self.G("p", f); br[f] = {k[2:]: {"에너지_eV": d(self.G(k, f), p), "같은_높이가_되는_전위_V": None if d(self.G(k, f), p) is None else -d(self.G(k, f), p) - Ea, **({"다른_결합": self.P.geo(x)["곁"]["다른_결합"]} if x and self.P.geo(x)["곁"].get("다른_결합") else {})} for k, x in self.pick[f].items() if k[:2] == "o:" and x is not None}
            b, p = self.pick[f].get("b"), self.pick[f].get("p"); r = [self.P.job(b, "lam"), self.P.job(p, "v")] if b and p else []; lam[f] = (r[0]["E"] - r[1]["E"]) * EV if r and all(q["상태"] == GOOD for q in r) else None
            if lam[f] is not None and lam[f] <= 0:
                self.ask(f"λ_안 이 양수가 아니다 ({KOF[f]}) — 다른 상태다", (), ("점수",)); lam[f] = None
        name = lambda x: x["id"] if x not in (None, UNK) else "모른다" if x is UNK else None; low = dict(self.risk); low["t"] = low["t"] + ([f"고비를 못 찾은 결합 ({' · '.join(self.lost)})"] if self.lost else [])
        return {"모자람": {k: v for k, v in self.lack.items()}, "구조": {f: {k: name(x) for k, x in self.pick[f].items()} for f in FUN}, "가장_낮은_고비": {f: [self.top[f][0][2:], self.top[f][1]["id"]] if self.top[f] else None for f in FUN}, "E1": E1, "B": B, "끊긴_꼴": br,
                "끊긴_꼴의_형편": "한 점이 모자라거나 못 읽었다" if self.lack["끊긴"] else "있다" if any(br.values()) else "정한 탐색에서 찾지 못했다", "λ_안": lam, "바깥_함수의_몫_eV": self.part,
                "기저": "온전한 기저" if self.full else "금속에 속껍질의 기저만", "결합": {"찾음": self.found, "못_찾음": self.lost}, "남아_있을_수_있는_것": low, "탐색": self.count}


# ── 빠르기 ──────────────────────────────────────────────────────────────────
def log_k(g, lam, lkc):
    """ln k (s⁻¹) — 전자를 받고 (k⁺) · 돌려주고 (k⁻) · 끊기는 (k_끊김) 세 빠르기를 함께 넣은 처음 끊길 때까지의 빠르기. g = 전위 − E₁ (V) · 1/k = 1/k⁺ + (1 + k⁻/k⁺)/k_끊김."""
    a, x = (lam + g) ** 2 / (4 * lam * KT) - math.log(KTH), g / KT; b = (x + math.log1p(math.exp(-x)) if x > 0 else math.log1p(math.exp(x))) - lkc; m = max(a, b); return -(m + math.log1p(math.exp(min(a, b) - m)))


def onset(E1, lam, B, k0):
    """그 빠르기가 k0 에 닿는 가장 높은 전위 (V) — 어떤 전위에서도 못 닿으면 None. B = 결합마다의 장벽 (음수는 0 으로 · 같은 종류의 결합은 하나로 친다)."""
    if not all(math.isfinite(v) for v in (E1, lam, *B)) or lam <= 0 or not B:
        raise Refuse("점수를 낼 수 없는 수다 (λ 는 양수 · 나머지는 유한한 수여야 한다)")
    L = [math.log(KTH) - max(b, 0.0) / KT for b in B]; m = max(L); lkc = m + math.log(sum(math.exp(v - m) for v in L)); f, l0 = (lambda g: log_k(g, lam, lkc)), math.log(k0); lo, hi = -lam - 1.0, -lam      # 빠르기의 꼭대기는 −λ 바로 아래다 (더 내려가면 전자를 받는 것이 도로 느려진다)
    for _ in range(120):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3; lo, hi = (a, hi) if f(a) < f(b) else (lo, b)
    lo, hi = (lo + hi) / 2, 3.0
    if f(lo) < l0:
        return None
    while f(hi) >= l0:
        hi += 1.0
    for _ in range(80):
        a = (lo + hi) / 2; lo, hi = (a, hi) if f(a) >= l0 else (lo, a)
    return E1 + lo


CASES = [(f, e, la, lb, k0) for f in FUN for e in EPS for la in R.RULE["lam_out"] for lb in R.RULE["lam_out"] for k0 in R.RULE["k0"]]      # 범함수 둘 × 유전율 셋 × 빠르기 둘 × λ_밖 (두 분자에 따로) 넷
NOT = "닿지 않는다"


def score(N, f, e, lam_out, k0):
    """조건부 점수 → 전위 · '닿지 않는다' · None (모른다)."""
    c = f"{f} {e}"; B = list(N["B"].get(c, {}).values()); lam = N["λ_안"].get(f)
    if N["E1"].get(c) is None or lam is None or not B or any(v is None for v in B):
        return None
    u = onset(N["E1"][c], lam + lam_out, B, k0); return NOT if u is None else u


# ── 짝 ──────────────────────────────────────────────────────────────────────
over = lambda v, t: abs(v) > t + RULE2["tol"]                 # 문턱을 넘었나 — 반올림으로 걸친 것은 넘은 것이 아니다


def judge(D, hold, up, down, name):
    """차의 모음 {(방법, 유전율): 값} → 말. 부호가 다 같고 ε 30 에서 두 방법의 평균이 문턱을 넘어야 갈랐다고 한다."""
    if hold:
        return {"판정": "보류", "까닭": hold}
    v = list(D.values()); m = sum(D[(f, "30")] for f in FUN) / len(FUN); same = all(x > 0 for x in v) or all(x < 0 for x in v)
    if same and over(m, RULE2["order"]):
        return {"판정": up if m > 0 else down, "차": m, "범위": [min(v), max(v)]}
    return {"판정": "가르지 못한다", "까닭": [f"{name}의 부호가 조합마다 다르다" if not same else f"{name}의 차가 문턱 {RULE2['order']} 을 넘지 않는다"], "차": m, "범위": [min(v), max(v)]}


def doubt(q, hi, lo, N):
    """그 말을 뒤집을 수 있는 까닭 — 더 낮은 구조는 한쪽으로만 민다. hi = 전위나 점수가 높다고 (장벽이면 높다고) 말할 쪽."""
    A, B = (N[n]["남아_있을_수_있는_것"] for n in (hi, lo)); why = {"E1": ((hi, "받기 전 꼴", A["p"]), (lo, "닫힌 꼴", B["b"])), "B": ((hi, "고비", A["t"]), (lo, "닫힌 꼴", B["b"])), "점수": ((hi, "받기 전 꼴", A["p"]), (hi, "닫힌 꼴", A["b"]), (lo, "고비", B["t"]), (lo, "닫힌 꼴", B["b"]))}[q]
    return [f"{n}: 더 낮은 {w} 이 남아 있을 수 있다 ({'; '.join(L[:3])})" for n, w, L in why if L]


def pair(a, b, N, stop):
    """두 종 → 전자를 받는 전위 · 끊기는 장벽 · 조건부 점수의 앞뒤. stop = {양: 모든 짝을 막는 까닭들}."""
    A, B = N[a], N[b]; out = {}; hold = {q: list(stop.get(q, ())) + [f"{n}: {w}" for n in (a, b) for w in N[n]["모자람"][q]] for q in Q}; keys = [(f, e) for f in FUN for e in EPS]

    def sure(q, j, hi):
        """말이 섰으면, 뒤집힐 수 있는 까닭이 있는지 한 번 더 본다."""
        w = doubt(q, hi, b if hi == a else a, N) if hi else []; return {"판정": "보류", "까닭": w, "차": j["차"], "범위": j["범위"]} if w else j
    j = judge({k: A["E1"][" ".join(k)] - B["E1"][" ".join(k)] for k in keys} if not hold["E1"] else {}, hold["E1"], "앞이 높다", "뒤가 높다", "전위"); out[KOQ["E1"]] = sure("E1", j, {"앞이 높다": a, "뒤가 높다": b}.get(j["판정"]))
    least = lambda x, k: max(min(x["B"][" ".join(k)].values()), 0.0)      # 음수 장벽은 '걸림이 없다' 다 — 0 으로 놓고 견준다 (원래 값은 표에 남는다)
    j = judge({k: least(A, k) - least(B, k) for k in keys} if not hold["B"] else {}, hold["B"], "뒤가 낮다", "앞이 낮다", "장벽"); out[KOQ["B"]] = sure("B", j, {"뒤가 낮다": a, "앞이 낮다": b}.get(j["판정"]))
    if hold["점수"]:
        out[KOQ["점수"]] = {"판정": "보류", "까닭": hold["점수"]}; return out
    S, far = {}, set()
    for f, e, x, y, k0 in CASES:
        u, v = score(A, f, e, x, k0), score(B, f, e, y, k0); far |= {n for n, w in ((a, u), (b, v)) if w == NOT}; S[(f, e, x, y, k0)] = u - v if isinstance(u, float) and isinstance(v, float) else None
    if far or None in S.values():
        out[KOQ["점수"]] = {"판정": "보류", "까닭": [f"{n}: 끊기는 빠르기가 정한 값에 닿지 않는 조합이 있다" for n in sorted(far)] or ["점수를 못 내는 조합이 있다"]}; return out
    v = list(S.values()); M = {(x, y, k0): sum(S[(f, "30", x, y, k0)] for f in FUN) / 2 for x in R.RULE["lam_out"] for y in R.RULE["lam_out"] for k0 in R.RULE["k0"]}; same = all(x > 0 for x in v) or all(x < 0 for x in v); big = all(over(x, RULE2["order"]) for x in M.values())
    j = {"판정": ("앞이 높다" if v[0] > 0 else "뒤가 높다") if same and big else "가르지 못한다", "차": {f"λ_밖 {x:g}/{y:g} · {k0:g} s⁻¹": m for (x, y, k0), m in M.items()}, "범위": [min(v), max(v)], **({} if same and big else {"까닭": ["부호가 조합마다 다르다" if not same else f"λ_밖 과 빠르기마다의 평균이 문턱 {RULE2['order']} 을 다 넘지는 않는다"]})}
    out[KOQ["점수"]] = sure("점수", j, {"앞이 높다": a, "뒤가 높다": b}.get(j["판정"])); return out


# ── 대조 ────────────────────────────────────────────────────────────────────
def cc(P, x, t1=False):
    """기준 에너지 (기체): 하트리–폭은 사중, 상관은 CCSD(T) 삼중 + MP2 를 삼중 · 사중에서 넓힌 몫 → (값, 까닭). 네 계산이 같은 전자 상태인지 본다."""
    c = "c3t" if t1 else "c3"; r = {k: P.job(x, k) for k in ("x3", "x4", c)}; w = [f"{R.KO[k]}: {v['왜'][0]}" for k, v in r.items() if v["상태"] != GOOD]
    if w:
        return None, w[0]
    d = {"x3": r["x3"]["E"], "x3_hf": r["x3"]["E_hf"], "x4": r["x4"]["E"], "x4_hf": r["x4"]["E_hf"], "c3": r[c]["E"], "c3_hf": r[c]["E_hf"]}; o = P.job(x, "c3"); H = [d["x3_hf"], d["c3_hf"]] + ([o["E_hf"]] if t1 and o["상태"] == GOOD else [])
    if max(H) - min(H) > RULE2["hf_same"] or not 0 < d["x3_hf"] - d["x4_hf"] < RULE2["hf_qz"]:
        return None, "기준 계산들이 서로 다른 전자 상태다"
    return R.cc_energy(d), None


def reference(O, mols):
    """방법마다 [상태 − 받기 전] 의 어긋남을 분자끼리 뺀 짝 여섯 (세 분자 × 닫힌 꼴 · 가장 낮은 고비). 판정에 쓰는 바로 그 구조와 기저에서 본다."""
    err, why, D1, out = {f: {} for f in FUN}, {f: {"b": [], "t": []} for f in FUN}, [], {}
    for f in FUN:
        for n in mols:
            o = O[n]; P, p, t = o.P, o.pick[f].get("p"), o.top[f]
            for k, x, s in (("b", o.pick[f].get("b"), "b"), ("t", t[1] if t else None, t[0] if t else None)):
                g = "vg" if f == "v" else "mg"
                if not x or not p:
                    why[f][k].append(f"{n}: 고른 구조가 없다"); continue
                if k == "t" and P.linked(x, s) is not True:
                    why[f][k].append(f"{n}: 가장 낮은 고비가 두 꼴을 잇는지 확인되지 않았다"); continue
                E = [P.job(y, g) for y in (x, p)]; V = [cc(P, y, q) for q in (False, True) for y in (x, p)]; w = next((r["왜"][0] for r in E if r["상태"] != GOOD), None) or next((w for v, w in V if v is None), None); d = o.shift(x, p, f) if o.full else 0.0
                if w or d is None:
                    why[f][k].append(f"{n}: {w or '바깥 함수의 몫을 모른다'}"); continue
                (e, _), (e0, _), (u, _), (u0, _) = V; q = (E[0]["E"] - E[1]["E"]) * EV + d; err[f][(n, k)] = {"(T0)": q - (e - e0) * EV, "(T1)": q - (u - u0) * EV}; D1.append(((u - u0) - (e - e0)) * EV)
    use = "(T1)" if D1 and any(over(v, RULE2["t1_eV"]) for v in D1) else "(T0)"
    for f in FUN:
        W = {k: {f"{a} − {b}": err[f][(a, k)][use] - err[f][(b, k)][use] for i, a in enumerate(mols) for b in mols[i + 1:] if (a, k) in err[f] and (b, k) in err[f]} for k in ("b", "t")}
        out[f] = {"ok": {k: None if why[f][k] or len(W[k]) != RULE2["pairs"] // 2 else not any(over(v, R.RULE["pair_err_V"]) for v in W[k].values()) for k in ("b", "t")}, "짝": W, "까닭": why[f], "어긋남": {f"{n} {k}": v for (n, k), v in err[f].items()}}
    return {"방법": out, "쓴_기준": use, "(T1)_로_달라지는_양": max(map(abs, D1)) if D1 else None}


def basics(z, doubtful=()):
    """G0 — 기준 분자 넷의 환원 전위가 문헌의 것과 0.08 V 안인가. z = {분자: {0: G, -1: G}} · doubtful = 못 낸 시작이 있어 최저를 모르는 분자."""
    v = {m: -(g[-1] - g[0]) * EV - R.RULE["g0_ref"] for m, g in z.items() if g.get(0) is not None and g.get(-1) is not None and math.isfinite(g[0]) and math.isfinite(g[-1])}; gone = [m for m in G0 if m not in v or m in doubtful]; bad = [m for m in v if m not in doubtful and over(v[m] - R.RULE["g0"][m], R.RULE["g0_tol"])]
    return {"ok": False if bad else None if gone else True, "값": v, "말": f"문헌과 어긋난다 ({' · '.join(bad)})" if bad else f"다 확인하지 못했다 ({' · '.join(gone)})" if gone else "넷 다 문헌과 맞는다"}


def lithium(N):
    """G3 — 잰 것: Li⁺ 에서 FEC 가 EC 보다 먼저. 두 방법의 조건부 점수 (ε 30 · λ_밖 0.5 · 1 s⁻¹) 의 부호만 본다. EC 의 Na ↔ Li 는 적기만 한다."""
    F, C = N.get("li_fec"), N.get("li_ec"); lo, k0 = R.RULE["lam_out"][0], R.RULE["k0"][0]; no = lambda w: {"ok": None, "말": f"지정한 조건의 부호를 확인하지 못했다 ({w})"}
    if not F or not C:
        return no("Li⁺ 의 두 분자가 없다")
    u = [(score(F, f, "30", lo, k0), score(C, f, "30", lo, k0)) for f in FUN]
    if any(not isinstance(v, float) for w in u for v in w):
        return no("닿지 않거나 모자라다")
    if any(x["가장_낮은_고비_확인"].get(f) is not True for x in (F, C) for f in FUN):
        return no("가장 낮은 고비가 두 꼴을 잇는지 모른다")
    d = [x - y for x, y in u]; out, e = {"값": d}, N.get("na_ec")
    if e:
        w = [score(e, f, "30", lo, k0) for f in FUN]; out["EC 의 Na ↔ Li (적기만 한다)"] = [None if not isinstance(v, float) else (v + R.RULE["Eabs"]["Na"]) - (y + R.RULE["Eabs"]["Li"]) for v, (_, y) in zip(w, u)]
    q = doubt("점수", *(("li_fec", "li_ec") if min(d) > 0 else ("li_ec", "li_fec")), N)
    return {**no(q[0]), **out} if q else {"ok": min(d) > 0, "말": "지정한 조건의 부호가 잰 것과 같다" if min(d) > 0 else "지정한 조건의 부호가 잰 것과 다르다", **out}


def gates(q, C):
    """그 양의 모든 짝을 막는 까닭들."""
    w = [] if C["기준 분자"]["ok"] else ["기준 분자: " + C["기준 분자"]["말"]]
    for f in FUN:
        ok = [C["기준 계산"]["방법"][f]["ok"][k] for k in GATE[q]]
        if not all(v is True for v in ok):
            w.append(f"{KOF[f]}: " + ("기준 계산과 어긋나 뺀다 — 한 방법만 남으면 순서를 말하지 않는다" if False in ok else "기준 계산과의 짝을 다 확인하지 못했다"))
    return w


def verdicts(sp, N, C):
    """분자의 표와 대조 → 막는 까닭과 짝마다의 말."""
    stop = {q: gates(q, C) for q in Q}; g3 = [] if C["Li⁺ 의 FEC ↔ EC"]["ok"] else ["Li⁺ 의 대조: " + C["Li⁺ 의 FEC ↔ EC"]["말"]]; L = list(N); P = {}
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            if sp[a]["cation"] == sp[b]["cation"]:
                P[f"{a} ↔ {b}"] = pair(a, b, N, {q: stop[q] + ([] if sp[a]["cation"] == "Li" else g3) for q in Q})
    return {"막는_까닭": {KOQ[q]: v for q, v in stop.items()}, "짝": P}


def salts(O):
    """염 — 저마다 따로. 카보네이트와 앞뒤를 말하지 않는다. 고비와 끊긴 꼴이 받기 전 (+ 전자) 과 같은 높이가 되는 전위 (V) 와 확인된 정도."""
    out = {}
    for n, o in O.items():
        if o.kind == "염" and not o.open:
            r = out[n] = {}
            for f in FUN:
                p = o.G("p", f); W = {}
                for k, x in o.pick[f].items():
                    if k[:2] in ("t:", "o:") and x is not None:
                        g = o.G(k, f); w = o.P.linked(x, k) if k[:2] == "t:" and x else True; W[k] = {"전위_V": None if g is None or p is None else -(g - p) * EV - R.RULE["Eabs"][o.s["cation"]], **({} if k[:2] == "o:" else {"두_꼴을_잇나": {True: "잇는다", False: "잇지 않는다", None: "안 밀어 봤다"}.get(w, "못 읽었다")})}
                r[KOF[f]] = W
            r["모자람"] = sorted({w for v in o.lack.values() for w in v}); r["남아_있을_수_있는_것"] = {k: v for k, v in o.risk.items() if v}
    return out


def on_metal(O):
    """전자가 Na 에 앉은 꼴 (_a 종 · 온전한 기저) — 곁에 싣는 값. 받는 전위와, 거기서 가장 낮은 고비까지의 높이 (둘 다 온전한 기저 · ωB97X-V)."""
    out = {}
    for n, o in O.items():
        if o.kind == "금속" and n[:-2] in O:
            B = O[n[:-2]]; a, p, t = o.pick["v"].get("a") if not o.open else None, B.pick["v"].get("p"), B.top["v"]
            if not a or not p:
                out[n[:-2]] = {"말": "전자가 Na 에 앉은 꼴을 못 찾았거나 모자라다"}; continue
            g = lambda y: None if B.P.job(y, "vf")["상태"] != GOOD and B.P.job(y, "vr")["상태"] != GOOD else (B.P.job(y, "vf") if B.P.job(y, "vf")["상태"] == GOOD else B.P.job(y, "vr"))["E"] + B.P.geo(y)["dG"]; e, e0, et = o.G("a", "v"), g(p), g(t[1]) if t else None
            out[n[:-2]] = {"받는_전위": None if None in (e, e0) else -(e - e0) * EV - R.RULE["Eabs"]["Na"], "고비까지": None if None in (e, et) else (et - e) * EV, "고비": t[0][2:] if t else None}
    return out


def analyse(pool):
    O = {n: One(pool, s) for n, s in pool.sp.items()}; car = [n for n, o in O.items() if o.kind == "분자"]; N = {}
    for n in car:
        o = O[n]
        if o.open:
            N[n] = {"모자람": o.lack, "E1": {}, "B": {}, "λ_안": {}, "남아_있을_수_있는_것": o.risk, "가장_낮은_고비_확인": {}, "결합": {"찾음": [], "못_찾음": []}, "탐색": o.count}; continue
        N[n] = o.numbers(); N[n]["가장_낮은_고비_확인"] = {f: pool.linked(o.top[f][1], o.top[f][0]) if o.top[f] else None for f in FUN}
        for f, w in N[n]["가장_낮은_고비_확인"].items():
            N[n]["가장_낮은_고비_확인"][f] = w if w in (True, False, None) and w is not UNK else None
    z, shaky = {}, []
    for m, (n, _) in G0.items():
        o = O.get(n); g = z[m] = {}
        if o is None or o.open:
            continue
        for G, _, x in o.T.get("z", []):
            g[x["q"]] = min(g.get(x["q"], G), G)
        shaky += [m] if o.risk["z"] else []
    C = {"기준 분자": basics(z, shaky), "기준 계산": reference(O, [n for n in car if pool.sp[n].get("cc") and not O[n].open]), "Li⁺ 의 FEC ↔ EC": lithium(N)}
    if len([n for n in car if pool.sp[n].get("cc")]) != 3 or any(O[n].open for n in car if pool.sp[n].get("cc")):
        for f in FUN:
            C["기준 계산"]["방법"][f]["ok"] = {"b": None, "t": None}
    return {"schema": "sib_red_read/v3", "결정": AMEND, "봉인": pool.seals, "목록": [h for *_, h in pool.E], "규칙": {**R.RULE, **RULE2, **{"잡_" + k: v for k, v in J.LIM.items()}, "양마다_보는_기준_짝": GATE}, "도구": tools(),
            "정의": {"E1": "−[G(닫힌 꼴) − G(받기 전)]/e − E_abs(M⁺/M) · V", "B": "G(고비) − G(닫힌 꼴) · eV · 결합마다", "끊긴_꼴": "G(끊긴 꼴) − G(받기 전) · eV, 그리고 그것이 0 이 되는 전위 · V", "유전율 10 · 65": "ε 30 의 구조와 자유 에너지에, 속껍질 기저에서 낸 한 점의 차를 더한 것", "온전한 기저": "ωB97X-V 나 M06-2X 에서 바깥 함수의 몫이 0.05 eV 를 넘는 분자만"},
            "방법의_자격": {KOF[f]: {w: {True: "기준 계산과 맞는다", False: "기준 계산과 어긋난다 — 이 방법의 값은 살펴보는 데만 쓴다", None: "확인하지 못했다"}[C["기준 계산"]["방법"][f]["ok"][k]] for k, w in (("b", "닫힌 꼴"), ("t", "고비"))} for f in FUN},
            "종": N, "대조": C, **verdicts(pool.sp, N, C), "염": salts(O), "전자가_Na_에_앉은_꼴 (곁)": on_metal(O), "구조마다": {n: o.look for n, o in O.items()}, "T1_이_큰_기준_계산": pool.shaky(), "<S²>_을_못_본_잡": len(pool.blind), "모자란_잡": {n: sorted(f"{i}.{lv}" for i, lv in o.jobs) for n, o in O.items() if o.jobs}, "못_읽은_잡": pool.bad}, O


def tools():
    return {f: R.sha(os.path.join(HERE if os.path.exists(os.path.join(HERE, f)) else os.path.dirname(os.path.abspath(R.__file__)), f)) for f in ("red_read.py", "red_job.py", "red_orca.py")}


NAME = {"ec": "EC", "pc": "PC", "fec": "FEC", "vc": "VC", "dmc": "DMC", "emc": "EMC"}


def words(A):
    """화면에 찍을 말 — 숫자를 넣지 않는다. 문장은 개정 1 ㅁ 의 둘 (전위 · 장벽) 뿐이고, 점수는 기록에만 있다."""
    who = lambda n: NAME.get(n.split("_")[1], n); ion = lambda n: {"na": "Na⁺", "li": "Li⁺"}[n[:2]]; L = [f"모자란 잡이 있는 종 {len(A['모자란_잡'])} · 못 읽은 잡 {len(A['못_읽은_잡'])}"]
    for k, g in A["대조"].items():
        L += [f"대조 · {k}: {g['말']}"] if "말" in g else [f"대조 · {k} · {KOF[f]} · {w}: {'넘는다' if v['ok'][q] else '확인하지 못했다' if v['ok'][q] is None else '어긋난다'}" for f, v in g["방법"].items() for q, w in (("b", "닫힌 꼴"), ("t", "고비"))]
    for n, v in A["종"].items():
        m = sorted({w for x in Q for w in v["모자람"][x]}); L.append(f"{n}: " + ("모자람 — " + " · ".join(m[:3]) if m else "다 있다") + (f" · 고비를 못 찾은 결합 {' · '.join(v['결합']['못_찾음'])}" if v["결합"]["못_찾음"] else ""))
    told = held = 0
    for k, v in A["짝"].items():
        a, b = k.split(" ↔ ")
        for q, tail in (("E1", "전자를 받는 전위가 높다"), ("B", "끊기는 장벽이 낮다")):
            j = v[KOQ[q]]["판정"]; x, y = (a, b) if j.startswith("앞") else (b, a); told += j[0] in "앞뒤"; held += j == "보류"
            L.append(f"{who(a)} ↔ {who(b)} ({ion(a)}) · {KOQ[q].replace('_', ' ')}: " + (f"{ion(a)} 하나에 붙은 분자끼리 견주면 {who(x)} 가 {who(y)} 보다 {tail}" if j[0] in "앞뒤" else f"{j} — {'; '.join(v[KOQ[q]].get('까닭') or [])[:200]}"))
    return L + [f"말할 수 있는 것 {told} · 보류 {held} (짝마다 전위와 장벽 · 조건부 점수는 2 단계의 후보를 고르는 데만 쓰고 여기서 말하지 않는다)"]


# ── 모자란 것의 목록 ─────────────────────────────────────────────────────────
NEXT = 0.10                                                   # eV — 가장 낮은 고비에서 이만큼 안에 있는 고비는 미리 함께 민다


def plan(pool, O=None):
    """모자란 잡 → ([(종, 시작, 수준)], 구조가 덜 끝난 종). 규칙이 달라고 한 것에, 결과에 따라 곧 필요해질 것 (후보의 한 점 · 다음으로 낮은 고비의 밀기) 을 붙인다 — 기계에 두 번 가지 않으려고."""
    O = O or {n: One(pool, s) for n, s in pool.sp.items()}; out, wait = [], [n for n, o in O.items() if o.open and o.kind != "맨"]
    for n, o in O.items():
        if o.open or o.kind in ("기준", "맨"):
            continue
        L = dict(o.jobs); add = lambda x, *lv: L.update({(x["id"], v): (x, v) for v in lv if pool.job(x, v)["상태"] == NONE})
        for k in o.T:
            for x in o.near(k):
                if o.kind == "금속":
                    add(x, *(FUN if k == "a" else ()))
                elif o.kind == "염" or k[:2] == "o:":
                    add(x, *FUN, "vf", "mf")
                else:
                    add(x, *FUN, *(f + e for f in FUN for e in EPS[1:]), "vf", "mf", *(["lam"] if k == "b" else []))
        t = [(pool.geo(x)["G"], x) for k in o.T if k[:2] == "t:" for x in o.near(k)[:1]]
        for g, x in t if o.kind in ("분자", "염") else ():
            if (g - min(v for v, _ in t)) * EV <= NEXT:
                add(x, *PUSH)
        if o.s.get("cc") and any(o.pick[f].get(k) is UNK for f in FUN for k in o.T) or o.s.get("cc") and any(o.top[f] is UNK for f in FUN):      # 아직 고르지 못했으면 후보에 다 붙인다
            low = min(t, key=lambda q: q[0])[1] if t else None; [add(x, *REF) for x in [*o.near("p"), *o.near("b"), *([low] if low else [])]]
        out += [(n, x, lv) for x, lv in L.values()]
    return out, wait


def build(pool, out):
    """모자란 잡을 봉인한 목록 폴더로 — 입력 글이 다 들어 있어 돌리는 기계에는 앞 결과가 필요 없다. 판독 코드의 지문도 적는다 (목록을 지은 뒤 코드를 고쳤으면 판독이 그렇다고 적는다)."""
    W, wait = plan(pool)
    if wait:
        raise Refuse("구조가 덜 끝난 종이 있다: " + " · ".join(wait))
    if out is None:
        return W
    if os.path.lexists(out):
        raise Refuse(f"{out} 가 이미 있다 — 새 폴더로 부른다")
    os.makedirs(os.path.join(out, "inputs")); jobs = []; put = lambda n, t: open(os.path.join(out, "inputs", n + ".inp"), "w", encoding="ascii", newline="\n").write(t)
    for n, x, lv in sorted(W, key=lambda t: (t[2] in REF, t[0], t[1]["id"], t[2])):      # 기준 계산은 맨 뒤에
        name, t = pool.text(x, lv); put(name, t); j = {"name": name, "species": n, "lev": lv, "natoms": len(pool.sp[n]["atoms"]), "big": lv[0] in "cx"}
        if FULL.get(lv):
            f, u = pool.first(x, lv); put(f, u); j["first"] = f
        jobs.append(j)
    R.dump(os.path.join(out, "LIST.json"), {"schema": "sib_red_list/v1", "_설명": "SIB 환원 차례 1 단계 · 구조를 새로 풀지 않는 계산의 목록 (개정 1). 무엇이 모자란지는 규칙이 정했다. 값은 적지 않는다.", "결정": AMEND, "앞_세트의_봉인": pool.seals, "앞_목록의_봉인": [h for *_, h in pool.E], "판독": tools(), "jobs": jobs})
    F = ["LIST.json"] + sorted("inputs/" + f for f in os.listdir(os.path.join(out, "inputs"))); open(os.path.join(out, "SHA256SUMS"), "w", encoding="ascii", newline="\n").write("".join(f"{R.sha(os.path.join(out, f))}  {f}\n" for f in F))
    return W


def approved():
    """카드와 개정 1 · 2 가 비준돼 있고, 원장의 수가 여기의 수와 같은가."""
    import red_list as L
    a = L.approved(); E = (R.load(Z.LEDGER) or {})["decisions"]; m = next(e for e in E if e.get("id") == AMEND).get("machine") or {}; t = m.get("ts") or {}
    g = next((e for e in E if e.get("id") == GATED), {})
    if g.get("decision_state") != "active" or (g.get("ratification") or {}).get("state") != "ratified":
        raise Refuse("개정 2 (기준 계산과의 확인을 양마다) 가 아직 승인되지 않았다")
    same = {"lam_out_eV": R.RULE["lam_out"], "order_V": RULE2["order"], "t1_limit_eV": RULE2["t1_eV"], "combinations": len(CASES) // 2}; ts = {"imag_modes": 1, "na_spin_max": R.RULE["spin_a"], "molecule_spin_min": R.RULE["spin_b"], "stretch_share_min": J.LIM["share"]}
    bad = [k for k, v in same.items() if m.get(k) != v] + [k for k, v in ts.items() if t.get(k) != v] + ["reference_pairs"] * ((g.get("machine") or {}).get("reference_pairs") != {"E1": list(GATE["E1"]), "B": list(GATE["B"]), "score": list(GATE["점수"])})
    if bad:
        raise Refuse(f"원장의 수와 판독기의 수가 다르다: {' · '.join(bad)}")
    return f"{a} · amend2"


def main():
    if "--selftest" in sys.argv:
        return selftest()
    A = argparse.ArgumentParser(description="SIB 환원 차례 — 1 단계의 판독 (개정 1)"); A.add_argument("cmd", choices=["need", "read"]); A.add_argument("parts", nargs="+", metavar="세트=결과"); A.add_argument("--extra", nargs="*", default=[], metavar="목록=결과"); A.add_argument("--build"); A.add_argument("--json"); A.add_argument("--자세히", action="store_true", dest="more"); a = A.parse_args()
    try:
        two = lambda L, w: [tuple(p.split("=", 1)) if "=" in p else (_ for _ in ()).throw(Refuse(f"{w} 의 짝으로 준다: {p}")) for p in L]
        approved(); pool = Pool(two(a.parts, "세트=결과"), two(a.extra, "목록=결과"))
        if a.cmd == "need":
            W = build(pool, a.build); by = {}
            for _, _, lv in W:
                by[lv] = by.get(lv, 0) + 1
            say = {"한 점": sum(v for k, v in by.items() if k not in PUSH + REF), "밀기": sum(by.get(k, 0) for k in PUSH), "기준 계산": sum(by.get(k, 0) for k in REF)}
            print(f"모자란 잡 {len(W)}: " + " · ".join(f"{k} {v}" for k, v in say.items())); say = {}; [say.__setitem__(w.split(" — ")[0], say.get(w.split(" — ")[0], 0) + 1) for w in pool.bad.values()]
            print(f"못 읽은 잡 {len(pool.bad)}" + (": " + " · ".join(f"{k} {v}" for k, v in sorted(say.items())) + " — 다시 내지 않는다 (사람이 --자세히 로 까닭을 본다)" if say else ""))
            print(f"적었다: {a.build} · 봉인 {R.sha(os.path.join(a.build, 'SHA256SUMS'))[:16]}" if a.build else "", end="\n" if a.build else "")
            if a.more:                                         # 어느 고비가 가장 낮은지 같은 것이 비친다 — 판독 코드를 굳힌 뒤에만 본다
                [print(f"    {x['id']}.{lv}") for _, x, lv in sorted(W, key=lambda t: (t[0], t[1]["id"], t[2]))]; [print(f"    못 읽은 잡 {n}: {w}") for n, w in sorted(pool.bad.items())]
            return 0
        if not a.json:
            raise Refuse("--json 에 쓸 곳을 준다 (숫자는 거기에만 적는다)")
        X, _ = analyse(pool); new = [f for *_, d, _ in pool.E for f, h in (d.get("판독") or {}).items() if tools().get(f) != h]
        if new:
            X["목록을_지은_뒤_바뀐_코드"] = sorted(set(new)); print("⚠ 목록을 지은 뒤 판독 코드가 바뀌었다:", " · ".join(sorted(set(new))))
        print("\n".join(words(X))); R.dump(a.json, X); print("적었다:", a.json); return 0
    except (Refuse, OSError, KeyError) as e:
        print(f"⛔ {e if isinstance(e, Refuse) else type(e).__name__ + ' ' + str(e)}", flush=True); return 2


# ── 시험 ────────────────────────────────────────────────────────────────────
class Toy:
    """시험용 — 잡을 사전으로 받는다. jobs = {(시작, 수준 또는 '*'): 에너지 (eV) · (에너지, 하트리–폭) · '옮김' 같은 상태} · geo = {시작: (꼴, G (eV)) 또는 상태} · tie = {시작: True · False · UNK}."""
    def __init__(self, geo, jobs=None, tie=None, sp=None, dG=None, again=None):
        self.sp = {"na_x": {"name": "na_x", "cation": "Na", "metal": [0], "mol": [1], "atoms": ["Na", "C"], "carbonyl": [1, 2, 3, 6], "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}, "same": {"c2": "c1", "e2": "e1"}, "core": True, "cc": False, **(sp or {})}}
        self.g, self.j, self.tie, self.dG, self.bad, self.blind, self.E, self.again = geo, jobs or {}, tie or {}, dG or {}, {}, [], [], again or {}; kind = lambda k: {"t": "t", "o": "o"}.get(k[0], k) if k else "b"
        self.starts = {"na_x": [{"id": f"na_x__{i}", "species": "na_x", "kind": kind(v[0]) if isinstance(v, tuple) else i[0], "bond": v[0][2:] if isinstance(v, tuple) and v[0] and v[0][:2] == "t:" else None, "mult": 1 if i[0] == "p" else 2, "q": 0, "_p": 0} for i, v in geo.items()]}

    def job(self, x, lv):
        i = x["id"].split("__")[1]; none = {"잡": f"{i}.{lv}", "상태": NONE, "왜": ["아직 안 냈다"], "코드": None, "E": None, "꼴": None, "곁": {}}
        if lv in ("g", "t"):
            v = self.g[i]
            if not isinstance(v, tuple):
                return dict(none, 상태=v, 왜=[f"지어낸 {v}"])
            return dict(none, 상태=GOOD, 왜=[], 꼴=v[0], G=v[1] / EV, dG=self.dG.get(i, 0.0) / EV, E=v[1] / EV)
        if lv in PUSH:
            v = self.tie.get(i, True); return none if v is None else dict(none, 상태=J.TECH, 왜=["지어낸 실패"]) if v is UNK else dict(none, 상태=GOOD, 왜=[], 꼴="닫힘" if lv == "fm" else "o:c1", E=0.0)
        v = self.j[(i, lv)] if (i, lv) in self.j else 0.9 if lv == "lam" and (i, "*") in self.j else self.j.get((i, "*"))      # 꺾인 꼴의 +1 은 받기 전보다 0.9 eV 위
        if v is None:
            return none
        if isinstance(v, str):
            return dict(none, 상태=v, 왜=[f"지어낸 {v}"])
        e, h = v if isinstance(v, tuple) else (v, v); return dict(none, 상태=GOOD, 왜=[], E=e / EV, E_hf=h / EV - (0.03 if lv == "x4" else 0.0))

    def glev(self, x):
        return "g"

    def geo(self, x):
        return self.job(x, "g")

    def linked(self, x, k):
        return self.tie.get(x["id"].split("__")[1], True)


def toy_n(E1=-0.3, B=None, lam=1.0, risk=None, lack=None):
    """지어낸 숫자표 — pair() 와 lithium() 이 먹는 꼴."""
    C = [f"{f} {e}" for f in FUN for e in EPS]; return {"모자람": {**{q: [] for q in Q}, **(lack or {})}, "E1": {c: E1.get(c, 0.0) if isinstance(E1, dict) else E1 for c in C}, "B": {c: dict({"c1": 0.4} if B is None else B) for c in C}, "λ_안": {f: lam for f in FUN}, "남아_있을_수_있는_것": {**{k: [] for k in "pbtoaz"}, **(risk or {})}, "가장_낮은_고비_확인": {f: True for f in FUN}, "결합": {"찾음": ["c1"], "못_찾음": []}, "탐색": {}}


def selftest():
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1; print(("  ⭕ " if c else "  ⛔ ") + m)

    def refuse(f, w=""):
        try:
            f(); return False
        except Refuse as e:
            return w in str(e)
    # 빠르기 — 따로 푼 식과 견준다
    slow = lambda U, E1, lam, B: 1 / (1 / (KTH * math.exp(-((lam + U - E1) ** 2) / (4 * lam * KT))) + (1 + math.exp((U - E1) / KT)) / sum(KTH * math.exp(-b / KT) for b in B))
    grid = [(E, lam, B, k0) for E in (-0.4, 0.1) for lam in (0.9, 1.4, 1.9) for B in ([0.05], [0.3], [0.5, 0.55], [0.7]) for k0 in (1.0, 0.01)]; U = [onset(*g) for g in grid]
    ok(all(u is not None and abs(math.log(slow(u, *g[:3]) / g[3])) < 1e-6 and slow(u + 0.01, *g[:3]) < g[3] for u, g in zip(U, grid)), "점수: 찾은 전위에서 빠르기가 딱 k₀ 이고, 더 높으면 모자란다 (따로 푼 식)")
    ok(onset(0, 1.4, [0.8], 1.0) is None and onset(0, 1.4, [25.0], 1.0) is None and onset(0, 1.4, [0.8], 0.01) is not None, "점수: 끊기는 빠르기가 모자라면 어떤 전위에서도 닿지 않는다 (장벽이 아주 높아도 멈추지 않는다)")
    ok(onset(0, 1.4, [-0.3], 1.0) == onset(0, 1.4, [0.0], 1.0) and onset(0, 1.4, [0.3, 0.3], 1.0) > onset(0, 1.4, [0.3], 1.0) > onset(0, 1.4, [0.4], 1.0), "점수: 음수 장벽은 0 으로 · 길이 많거나 낮으면 높아진다")
    ok(refuse(lambda: onset(0, 0.0, [0.3], 1.0)) and refuse(lambda: onset(0, -0.35, [0.3], 1.0)) and refuse(lambda: onset(float("nan"), 1.0, [0.3], 1.0)) and refuse(lambda: onset(0, 1.0, [float("inf")], 1.0)) and refuse(lambda: onset(0, 1.0, [], 1.0)), "⛔음성: λ 가 양수가 아니거나, 수가 아니거나, 장벽이 없으면 거부한다")
    # 짝
    S0 = {q: [] for q in Q}; P = lambda a, b, stop=S0: {q: v["판정"] for q, v in zip(Q, (lambda r: [r[KOQ[q]] for q in Q])(pair("x", "y", {"x": a, "y": b}, stop)))}; hi, lo = toy_n(0.5, {"c1": 0.1}), toy_n(0.0, {"c1": 0.6})
    ok(P(hi, lo) == {"E1": "앞이 높다", "B": "앞이 낮다", "점수": "앞이 높다"} and P(lo, hi) == {"E1": "뒤가 높다", "B": "뒤가 낮다", "점수": "뒤가 높다"}, "짝: 앞뒤를 바꾸면 말도 바뀐다")
    ok(P(toy_n(0.72), toy_n(0.57))["E1"] == "가르지 못한다" and P(toy_n(0.7201), toy_n(0.57))["E1"] == "앞이 높다" and 0.72 - 0.57 > 0.15, "문턱: 0.15 와 똑같으면 (반올림으로 조금 넘어도) 가르지 못한다")
    ok(P(toy_n({"v 30": 0.4, "m 30": 0.4, "v 10": 0.4, "v 65": 0.4, "m 10": 0.4, "m 65": -0.01}), toy_n(0.0))["E1"] == "가르지 못한다", "⛔음성: 여섯 조합 가운데 하나만 부호가 달라도 말하지 않는다")
    ok(P(toy_n(B={"c1": -0.25}), toy_n(B={"c1": -0.05}))["B"] == "가르지 못한다" and P(toy_n(B={"c1": -0.25}), toy_n(B={"c1": 0.10}))["B"] == "가르지 못한다" and P(toy_n(B={"c1": -0.25}), toy_n(B={"c1": 0.16}))["B"] == "앞이 낮다", "⛔음성: 걸림이 없는 (음수) 장벽 둘의 앞뒤를 말하지 않는다")
    r = pair("x", "y", {"x": toy_n(0.20, {"c1": 0.05}), "y": toy_n(0.0, {"c1": 0.05})}, S0)[KOQ["점수"]]; ok(r["판정"] == "가르지 못한다" and len(r["차"]) == 8 and min(r["차"].values()) < 0.04 and r["차"]["λ_밖 0.5/0.5 · 1 s⁻¹"] > 0.19, "⛔음성: λ_밖 을 서로 다르게 준 평균이 문턱을 못 넘으면 점수를 가르지 않는다 (여덟 칸을 다 본다)")
    r = pair("x", "y", {"x": toy_n(0.22, {"c1": 0.3}, lam=0.6), "y": toy_n(0.0, {"c1": 0.05}, lam=1.4)}, S0)[KOQ["점수"]]; k = {q: min(v for n_, v in r["차"].items() if q in n_) for q in ("· 1 s", "0.01")}; ok(r["판정"] == "가르지 못한다" and k["· 1 s"] > 0.17 and k["0.01"] < 0.12, "⛔음성: 빠르기 1 s⁻¹ 에서는 문턱을 넘고 0.01 에서는 못 넘으면 점수를 가르지 않는다")
    ok(P(toy_n(0.5, {"c1": 0.1}), toy_n(0.0, {"c1": 0.8}))["점수"] == "보류", "점수: 닿지 않는 조합이 있으면 보류다"); ok(P(hi, lo, {"E1": ["x"], "B": [], "점수": []}) == {"E1": "보류", "B": "앞이 낮다", "점수": "앞이 높다"}, "막는 까닭은 양마다 따로 건다")
    A = lambda a=None, b=None: P(toy_n(0.5, {"c1": 0.1}, risk=a), toy_n(0.0, {"c1": 0.6}, risk=b)); say3 = {"E1": "앞이 높다", "B": "앞이 낮다", "점수": "앞이 높다"}
    ok(A({"p": ["z"]}) == {**say3, "E1": "보류", "점수": "보류"} and A({"b": ["z"]}) == {**say3, "B": "보류", "점수": "보류"} and A({"t": ["z"]}) == say3 and A(None, {"p": ["z"]}) == say3 and A(None, {"b": ["z"]}) == {**say3, "E1": "보류", "점수": "보류"} and A(None, {"t": ["z"]}) == {**say3, "B": "보류", "점수": "보류"}, "더 낮은 구조가 남아 있을 수 있으면, 그것이 뒤집을 수 있는 말만 보류다")
    ok(P(toy_n(0.5, lack={"B": ["한 점"]}), lo)["E1"] == "앞이 높다" and P(toy_n(0.5, lack={"B": ["한 점"]}), lo)["B"] == "보류", "모자란 것도 그 양만 막는다")
    # 고르기
    K = R.KCAL / EV; base = {"p1": ("p", 0.0), "b1": ("b", -1.4), "t1": ("t:c1", -1.0), "t2": ("t:e1", -0.9)}; full = {(i, "*"): v for i, v in (("p1", 0.0), ("b1", -1.4), ("t1", -1.0), ("t2", -0.9))}; one = lambda g, j, **k: (lambda t: (t, One(t, t.sp["na_x"])))(Toy(g, j, **k)); ids = lambda o, k, f="v": (lambda x: x["id"].split("__")[1] if x else x)(o.pick[f].get(k))
    t, o = one(base, full); N = o.numbers(); ok(o.jobs == {} and not any(o.lack.values()) and abs(N["E1"]["v 30"] - (1.4 - 1.73)) < 1e-9 and abs(N["B"]["m 65"]["c1"] - 0.4) < 1e-9 and abs(N["λ_안"]["m"] - 0.9) < 1e-9, "고르기: 다 있으면 모자란 것이 없고 숫자가 그대로 나온다")
    g = {**base, "b2": ("b", -1.4 + 0.9 / K), "b3": ("b", -1.4 + 0.95 / K), "b4": ("b", -1.4 + 1.1 / K)}; t, o = one(g, full); ok([x["id"][-2:] for x in o.near("b")] == ["b1", "b2"] and {i[-2:] for i, _ in o.jobs} == {"b2"} and o.pick["v"]["b"] is UNK, "고르기: 가장 낮은 것과 1 kcal/mol 안의 둘째까지만 본다 · 그 한 점이 없으면 아직 고르지 않는다")
    t, o = one(g, {**full, ("b2", "*"): -1.5}); ok(ids(o, "b") == "b2" and ids(o, "b", "m") == "b2" and o.jobs == {}, "고르기: 정밀한 한 점에서 뒤집히면 둘째를 고른다")
    t, o = one(g, {**full, ("b2", "*"): -1.3, ("b1", "m"): MOVED}); ok(ids(o, "b") == "b1" and o.pick["m"]["b"] is UNK and {(i[-2:], lv) for i, lv in o.jobs} == {("b3", "m")}, "고르기: 한 방법에서만 전자가 옮겨 앉으면 그 방법만 다음 것으로 간다")
    for w in (J.TECH, J.BROKEN, J.HAZY):
        t, o = one(base, {**full, ("t1", "v"): w}); ok(o.top["v"] is UNK and o.top["m"][0] == "t:c1" and any(w in m for m in o.lack["B"]), f"⛔음성: 가장 낮은 고비의 한 점이 '{w}' 이면 더 높은 고비로 넘어가지 않는다")
    t, o = one(base, full, tie={"t1": False}); ok(o.top["v"][1]["id"].endswith("t2") and "t1" in str(o.cut) and o.lost == ["c1"] and o.found == ["e1"], "잇지 않는 고비는 빼고 다음으로 낮은 것을 고른다 · 그 결합은 못 찾은 것이 된다")
    t, o = one(base, full, tie={"t1": None}); ok({lv for _, lv in o.jobs} == set(PUSH) and o.top["v"][1]["id"].endswith("t1") and o.lack["E1"] == [] and o.lack["B"], "아직 안 밀었으면 밀라고 하고 장벽만 막는다"); t, o = one(base, full, tie={"t1": UNK}); ok(o.jobs == {} and any("못 읽었다" in m for m in o.lack["B"]), "밀었는데 못 읽었으면 다시 달라고 하지 않고 사람이 볼 것으로 적는다")
    f2 = {**full, ("t1", "vf"): -0.7, ("t1", "mf"): -0.7}; t, o = one(base, f2); ok(o.full and o.top["v"][0] == "t:e1" and abs(o.part["v t:c1"] - 0.3) < 1e-9, "온전한 기저로 판정하면 가장 낮은 고비도 그 기저에서 고른다"); t, o = one(base, {**full, ("b1", "mf"): -1.46}); ok(o.full and abs(o.part["m b"] + 0.06) < 1e-9, "바깥 함수의 몫은 두 방법에서 다 본다"); t, o = one(base, {**full, ("b1", "mf"): -1.45}); ok(not o.full, "몫이 0.05 eV 와 똑같으면 바꾸지 않는다")
    t, o = one(base, {**full, ("b1", "vf"): MOVED, ("b1", "vr"): NONE}); ok({(i[-2:], lv) for i, lv in o.jobs} == {("b1", "vr")}, "온전한 기저에서 전자가 옮겨 앉으면 궤도를 이어받아 다시 내라고 한다"); t, o = one(base, {**full, ("b1", "vf"): MOVED, ("b1", "vr"): MOVED}); ok(o.jobs == {} and any("못 쓴다" in m for m in o.lack["E1"]), "⛔음성: 이어받아도 옮겨 앉으면 뺀 채로 넘어가지 않는다")
    t, o = one({**base, "b9": J.TECH, "t9": J.BROKEN}, full); N = o.numbers(); ok(len(N["남아_있을_수_있는_것"]["b"]) == 1 and len(N["남아_있을_수_있는_것"]["t"]) == 1 and not any(o.lack.values()), "못 낸 시작은 모자란 것이 아니라 '남아 있을 수 있는 것' 이다")
    t, o = one({**base, "b9": J.TECH, "t9": J.BROKEN}, full, again={"na_x__b9": "na_x__b8", "na_x__t9": "na_x__t8"}); N = o.numbers()["남아_있을_수_있는_것"]; ok(N["b"] == [] and len(N["t"]) == 1, "못 낸 시작을 한 번 더 냈으면 앞의 실패는 지운다 · ⛔음성: 증거가 깨진 것은 다시 냈다고 지우지 않는다")
    t, o = one({**base, "b9": NONE}, full); ok(o.open == ["na_x__b9"] and o.pick["v"] == {} and all(o.lack[q] for q in Q), "아직 안 끝난 시작이 있으면 고르지 않는다")
    t2, o2 = one({k: v for k, v in base.items() if k[0] != "t"}, full); ok(any("고비를 하나도 못 찾았다" in m for m in o2.lack["B"]) and o2.lack["E1"] == [] and o2.lost == ["c1", "e1"], "고비를 하나도 못 찾았으면 장벽만 모자란다")
    t2, o2 = one(base, {**full, ("b1", "m"): MOVED}); ok(any("후보가 다 다른 전자 상태로 간다" in m for m in o2.lack["E1"]) and ids(o2, "b") == "b1" and o2.pick["m"]["b"] is None, "한 방법에서 후보가 다 옮겨 앉으면 그렇게 적는다")
    t2, o2 = one(base, {**full, ("b1", "lam"): NONE}); ok({(i[-2:], lv) for i, lv in o2.jobs} == {("b1", "lam")} and o2.lack["E1"] == o2.lack["B"] == [] and o2.lack["점수"], "λ_안 이 없으면 그것만 달라고 하고 점수만 막는다")
    t2, o2 = one(base, {**full, ("b1", "v10"): -1.3, ("t1", "m65"): -0.95}); N = o2.numbers(); ok(abs(N["E1"]["v 10"] - (1.3 - 1.73)) < 1e-9 and abs(N["E1"]["v 30"] - (1.4 - 1.73)) < 1e-9 and abs(N["B"]["m 65"]["c1"] - 0.45) < 1e-9 and abs(N["B"]["m 30"]["c1"] - 0.4) < 1e-9, "유전율 10 · 65 는 그 한 점의 차를 더한다")
    g3 = {**base, "b2": ("b", -1.4 + 0.5 / K)}; t2, o2 = one(g3, {**full, ("b2", "*"): -1.5, ("b2", "v"): -1.38, ("b2", "v10"): -1.38, ("b2", "v65"): -1.38, ("b2", "vf"): -1.38, ("b2", "lam"): 1.7}); N = o2.numbers(); ok((ids(o2, "b"), ids(o2, "b", "m")) == ("b1", "b2") and abs(N["λ_안"]["v"] - 0.9) < 1e-9 and abs(N["λ_안"]["m"] - 1.7) < 1e-9, "두 방법이 다른 구조를 고르면 λ_안 도 저마다의 것이다")
    t, o = one({k: v for k, v in base.items() if k != "b1"}, full); ok(any("닫힌 꼴을 찾지 못했다" in m for m in o.lack["E1"]), "닫힌 꼴을 못 찾았으면 그렇다고 적는다 (저절로 끊긴다고 하지 않는다)")
    L, w = plan(t := Toy({**base, "t3": ("t:e1", -0.97)}, full)); ok(w == [] and {x["id"][-2:] for _, x, lv in L} == {"t3"} and {"v", "m", "vf", "mf", "v10", "m65"} <= {lv for _, x, lv in L}, "목록: 새 후보에는 필요해질 한 점을 한 번에 다 붙인다")
    # 대조
    z = {m: {0: 0.0, -1: -(R.RULE["g0"][m] + R.RULE["g0_ref"]) / EV} for m in G0}; ok(basics(z)["ok"] is True and basics({**z, "fec": {0: 0.0, -1: z["fec"][-1] - 0.0801 / EV}})["ok"] is False and basics({**z, "fec": {0: 0.0, -1: z["fec"][-1] - 0.08 / EV}})["ok"] is True and basics({**z, "fec": {0: 0.0}})["ok"] is None and basics(z, ["fec"])["ok"] is None, "기준 분자: 0.08 V 까지 · 모자라거나 못 낸 시작이 있으면 모른다")
    trio = ("na_ec", "na_fec", "na_emc"); mk = lambda d=None, **k: {m: one(base, {**full, **((d or {}).get(m, {}))}, **k)[1] for m in trio}; r = reference(mk(), trio)["방법"]; ok(r["v"]["ok"] == {"b": True, "t": True} == r["m"]["ok"], "기준 계산: 여섯 짝이 다 0 이면 넘는다")
    r = reference(mk({"na_fec": {("b1", "vf"): -1.46, ("b1", "mf"): -1.40}}), trio)["방법"]; ok(abs(r["v"]["어긋남"]["na_fec b"]["(T0)"] + 0.06) < 1e-9 and abs(r["m"]["어긋남"]["na_fec b"]["(T0)"]) < 1e-9 and r["v"]["ok"]["b"] is True, "기준 계산: 온전한 기저로 판정하는 분자는 바깥 함수의 몫까지 더해 견준다")
    r = reference(mk({"na_fec": {("t1", "vg"): -0.89}}), trio)["방법"]; ok(r["v"]["ok"] == {"b": True, "t": False} and r["m"]["ok"] == {"b": True, "t": True}, "⛔음성: 고비 하나가 0.11 eV 어긋나면 그 방법의 고비 짝만 어긋난다"); r = reference(mk({"na_fec": {("b1", "x4"): J.TECH}}), trio)["방법"]; ok(r["v"]["ok"]["b"] is None and r["v"]["ok"]["t"] is True, "⛔음성: 기준 계산 하나를 못 내면 그 짝은 모른다")
    r = reference({m: one(base, full, tie={"t1": None} if m == "na_emc" else {})[1] for m in trio}, trio)["방법"]; ok(r["v"]["ok"] == {"b": True, "t": None}, "⛔음성: 고비가 두 꼴을 잇는지 모르면 넘기지 않는다"); r = reference(mk({"na_fec": {("t1", "c3t"): (-0.94, -1.0)}}), trio); ok(r["쓴_기준"] == "(T1)" and reference(mk({"na_fec": {("t1", "c3t"): (-0.95, -1.0)}}), trio)["쓴_기준"] == "(T0)", "(T1) 로 0.05 eV 넘게 달라지면 다 (T1) 로 본다")
    C = lambda b=(True, True), t_=(True, True), g=True: {"기준 분자": {"ok": g, "말": "x"}, "기준 계산": {"방법": {f: {"ok": {"b": b[i], "t": t_[i]}} for i, f in enumerate(FUN)}}}; ok(gates("B", C()) == [] and len(gates("B", C(t_=(False, True)))) == 1 and "어긋나" in gates("B", C(t_=(False, True)))[0] and "확인" in gates("B", C(b=(None, True)))[0] and gates("점수", C(g=None)), "막는 까닭: 기준 분자 · 기준 계산")
    fe, ec = toy_n(0.2, {"c1": 0.4}), toy_n(-0.2, {"c1": 0.4}); L3 = lambda a, b: lithium({"li_fec": a, "li_ec": b}); ok(L3(fe, ec)["ok"] is True and L3(ec, fe)["ok"] is False and lithium({"li_fec": fe})["ok"] is None, "Li⁺ 의 대조: 부호만 본다"); ok(L3(fe, toy_n(-0.2, {"e1": 0.6}, risk={"t": ["고비를 못 찾은 결합 (c1)"]}))["ok"] is None and L3(toy_n(0.2, risk={"t": ["z"]}), ec)["ok"] is True and L3(ec, toy_n(0.2, risk={"t": ["z"]}))["ok"] is False and L3(toy_n(-0.2, risk={"t": ["z"]}), fe)["ok"] is None, "⛔음성: Li⁺ 의 대조 — 못 찾은 길이 부호를 뒤집을 수 있으면 모른다")
    ring = R.ECX["p"]; g = J.graph([e for e, _ in ring], [p for _, p in ring]); s = {"atoms": [e for e, _ in ring], "bonds": {"c1": [2, 3, 1.33], "e1": [3, 4, 1.44], "c2": [2, 6, 1.33], "e2": [6, 5, 1.44]}}; ok(alike(s, g) == {"c2": "c1", "e2": "e1"} and alike({"atoms": s["atoms"][:-1] + ["F"], "bonds": s["bonds"]}, g) == {}, "화학식으로 같은 결합: EC 의 두 쪽은 같고, 수소 하나를 F 로 바꾸면 다 다르다")
    g2 = {**base, "b2": ("b", -1.4 + 0.5 / K)}; f3 = {**full, ("b2", "*"): -1.38, ("b1", "vf"): -1.30, ("b1", "mf"): -1.30, ("b2", "vf"): -1.36, ("b2", "mf"): -1.36, **{("p1", v): 0.0 for v in ("vf", "mf")}}; t, o = one(g2, f3); ok(o.full and ids(o, "b") == "b2" and abs(o.shift(o.pick["v"]["b"], o.pick["v"]["p"], "v") - 0.02) < 1e-9 and abs(o.part["v b"] - 0.10) < 1e-9, "바깥 함수의 몫은 고른 구조의 것을 쓴다 (기저를 바꾼 뒤 구조가 바뀌면 그 구조의 것)")
    loose = {**fe, "가장_낮은_고비_확인": {"v": True, "m": None}}; r = L3(loose, ec); ok(r["ok"] is None and "잇는지 모른다" in r["말"], "⛔음성: Li⁺ 의 대조 — 가장 낮은 고비가 두 꼴을 잇는지 모르면 모른다")
    t, o = one({"p1": ("p", 0.0), "t1": ("t:f1", 1.0), "o1": ("o:f1", -0.5)}, {("p1", "*"): 0.0, ("t1", "*"): 1.0, ("o1", "*"): -0.5}, tie={"t1": None}, sp={"carbonyl": None, "bonds": {"f1": [1, 2, 1.6]}, "same": {}}); r = salts({"na2_pf6": o})["na2_pf6"]; ok(o.kind == "염" and abs(r["ωB97X-V"]["t:f1"]["전위_V"] + 2.73) < 1e-9 and r["M06-2X"]["t:f1"]["두_꼴을_잇나"] == "안 밀어 봤다" and abs(r["ωB97X-V"]["o:f1"]["전위_V"] - (0.5 - 1.73)) < 1e-9 and salts({"na_ec": one(base, full)[1]}) == {}, "염: 따로 적는다 (고비와 끊긴 꼴이 받기 전과 같은 높이가 되는 전위 · 두 꼴을 잇는지 모르면 그렇게)")
    at = ["O", "C", "O", "O", "C", "C", "F"]; g = {(0, 1): 1.2, (1, 2): 1.33, (1, 3): 1.33, (2, 4): 1.4, (3, 5): 1.4, (4, 6): 1.36}; ok(ends(at, g) == (0, 1) and ends(["O", "C"], {(0, 1): 1.2}) is None, "이성질체: 두 끝에 붙은 F 의 수")
    print(f"통과 {n[0]} · 실패 {n[1]}"); return 1 if n[1] else 0


if __name__ == "__main__":
    sys.exit(main())
