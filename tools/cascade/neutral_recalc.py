#!/usr/bin/env python3
"""neutral_recalc.py — cascade 91 조성을 전하가 맞는 식 하나로 다시 쓰고, 산소의 몫과 금속의 몫을 나눠 계산한다 (GPU · QE 안 씀).

카드 db/properties/cascade_neutral_recalc_estimand_2026_12_28.json 의 도구다. 순서:
  roster  [--write FILE]                조성표를 만든다 (또는 저장된 표가 식대로인지 본다)
  control --mp DIR                      안 바뀐 65 조성과 호스트만 내서 11 월의 봉인값과 견준다 (승인 전에도 돌린다 — 새 조성은 계산하지 않는다)
  compute --mp DIR --out VALUES.json    받아 둔 Materials Project 자료 (mp_snapshot.py) 로 반응 에너지를 낸다 — 선형 계획 · 카드가 비준된 뒤에만
  pmg     --mp DIR --values VALUES.json  같은 값을 pymatgen (interface_reactivity_v2.py 의 함수 그대로) 으로 다시 내서 견준다 (G2)
  read    --values VALUES.json --json OUT.json   카드 §4 의 규칙으로 판정한다
  shuffle --mp DIR [--n 200]            규칙이 떨어질 수 있는지 본다: 생성 에너지를 화합물끼리 완전히 뒤섞은 자료 (섞는 법 둘) 에서 V1 · V2 의 첫 문장이 우연히 나오는 몫 (승인 전에도 돌린다)
  --selftest

조성식 (하나뿐이다): 호스트 Li24P4S20Cl4 (= Li6PS5Cl × 4) 에서 양이온 M (형식 산화수 q) n 개를 Li 자리나 P 자리에 넣고, 음이온 X k 개를 O · N 은 S 자리에,
  F · Br · I 는 Cl 자리에 넣는다. 나머지 S · Cl 은 호스트 그대로이고, Li 수는 전하 합이 0 이 되게 정해진다. 염화물 · 황화물 전구체는 금속만 남는다.
값: 닫힌계 E(조성 | 상대) = 섞는 비를 바꿔 가며 본 반응 에너지의 최솟값 (eV/atom · 음수 = 반응한다) · 열린계 E(조성 | 양극, V) = Li 가 드나드는 전압 V 에서의 최솟값 (Li 를 뺀 원자당).
  둘 다 pymatgen InterfacialReactivity (use_hull_energy) · GrandPotentialInterfacialReactivity (include_no_mixing_energy) 와 같은 정의다.

⛔ 못 하는 것: 도핑된 결정 구조를 다루지 않는다 — 조성이 평형 상들의 섞임으로 들어간다 (자리는 어느 호스트 원자를 줄이는지의 셈일 뿐이다) · 속도 · 계면 저항 · 전도도를 말하지 않는다 ·
  MP 에 없는 상을 모른다 · 판정 문턱을 바꾸는 옵션이 없다 (카드에 봉인) · 세어진 수 (29 가운데 n) 는 독립된 확인의 수가 아니다 — 산화물들이 같은 상을 나눠 쓴다 (shuffle 이 그 크기를 잰다).
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import re
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = "db/properties/cascade_interface_90.jsonl"
ROSTER = "db/properties/cascade_neutral_roster_2026_12_28.json"
CARD = "db/properties/cascade_neutral_recalc_estimand_2026_12_28.json"
DECISION = "D-2026-12-28-cascade-neutral-recalc"
MP = "db/raw/mp_snapshot_2026_09_28"
OLD_HALF, OLD_LI = "db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl", "db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl"
HOST = {"Li": 24, "P": 4, "S": 20, "Cl": 4}
AN = {"O": 2, "S": 2, "Cl": 1, "Br": 1, "I": 1, "F": 1, "N": 3}
ON_S, ON_CL = ("O", "N"), ("F", "Br", "I")
SEEN = ("BaO", "CaO", "Ga2O3", "GeO2", "HfO2", "Na2O", "SnO2")            # 11 월 값만으로 산소 짝이 이미 나와 있는 일곱 (두 조성이 다 안 바뀐 것)
VOLTS = (2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00, 4.25)                  # 셀 작동창 (vs Li/Li+)
CLOSED = {"half": "Li0.5NiO2", "full": "LiNiO2", "li": "Li", "half_co": "Li0.5CoO2", "full_co": "LiCoO2"}
OPEN = {"ni": "LiNiO2", "co": "LiCoO2"}
SIGMA, DRAWS, SEED = 0.024, 200, 20261228                                 # 상마다의 에너지 오차 (eV/atom · Hautier 2012 의 표준편차) · 뽑기 수 · 씨앗
HOLD, SHARE, LINE, NEAR, ADD = 0.95, 0.90, 10.0, 0.12, 0.25                # 부호가 선다 · 대다수 · '다르다' (meV/atom) · 오차 셈에 넣는 상의 껍질 거리 (eV/atom) · 더해진다 (산소만 넣은 값의 ±25 %)
COVER = 2 / 3                                                              # 다른 범함수의 자료로 셀 수 있는 산화물이 이 몫은 돼야 판정한다


# ── 조성 ────────────────────────────────────────────────────────────────────────────────────────────
def parse(f):
    """화학식 → {원소: 수} (괄호 · 소수 읽음). 못 읽으면 ValueError."""
    def go(s, i, deep):
        c = {}
        while i < len(s):
            if s[i] == "(":
                d, i = go(s, i + 1, True)
                m = re.match(r"\d*\.?\d*", s[i:]); k = float(m.group() or 1); i += m.end()
                for e, n in d.items():
                    c[e] = c.get(e, 0) + n * k
            elif s[i] == ")" and deep:
                return c, i + 1
            else:
                m = re.match(r"([A-Z][a-z]?)(\d*\.?\d*)", s[i:])
                if not m:
                    raise ValueError(f"화학식을 못 읽는다: {f!r}")
                c[m.group(1)] = c.get(m.group(1), 0) + float(m.group(2) or 1); i += m.end()
        if deep:
            raise ValueError(f"괄호가 안 닫혔다: {f!r}")
        return c, i
    if not f:
        raise ValueError("빈 화학식")
    return {e: n for e, n in go(f, 0, False)[0].items() if n}


def text(c):
    """조성 → 화학식 하나 (Li P S Cl 먼저 · 나머지는 이름 순). 같은 조성이면 같은 글이다."""
    order = [e for e in HOST if c.get(e)] + sorted(e for e in c if e not in HOST and c[e])
    return "".join(f"{e}{c[e]:g}" for e in order)


def precursor(sp):
    """전구체 → (양이온 또는 None, 형식 산화수, 음이온)."""
    c = parse(sp)
    x = [e for e in c if e in AN]; m = [e for e in c if e not in AN]
    if len(x) != 1 or len(m) != 1:
        raise ValueError(f"두 원소 전구체가 아니다: {sp}")
    q = AN[x[0]] * c[x[0]] / c[m[0]]
    return (None, 1, x[0]) if m[0] == "Li" else (m[0], q, x[0])


def make(m, q, n, site, x, k):
    """조성식 — 양이온 m n 개를 site ('Li' · 'P') 에 · 음이온 x k 개를 그 자리에 · Li 로 전하를 맞춘다."""
    c = dict(HOST)
    if x in ON_S:
        c["S"] -= k
    elif x in ON_CL:
        c["Cl"] -= k
    elif x is not None:
        raise ValueError(f"넣는 음이온이 아니다: {x}")
    if x and k:
        c[x] = k
    if m and site == "P":
        c["P"] -= n
    elif m and site != "Li":
        raise ValueError(f"모르는 자리: {site}")
    neg = sum(AN[e] * v for e, v in c.items() if e in AN)
    li = neg - 5 * c["P"] - (q * n if m else 0)
    c["Li"] = li
    if m:
        c[m] = n
    if li <= 0 or abs(li - round(li)) > 1e-9 or min(c["P"], c["S"], c["Cl"]) < 0:
        raise ValueError(f"이 식으로 만들 수 없는 조성이다: {m}{n} {site} {x}{k} → Li {li:g}")
    return {e: int(round(v)) for e, v in c.items() if v}


def charge(c, m=None, q=0):
    return sum(v * (q if e == m else -AN[e] if e in AN else {"Li": 1, "P": 5}[e]) for e, v in c.items())


def old_table(root=ROOT):
    """91 종의 옛 조성 (8 월부터 쓴 표 · LiNiO2 행)."""
    out = {}
    for ln in open(os.path.join(root, SRC), encoding="utf-8"):
        r = json.loads(ln)
        if r.get("cathode") == "LNO":
            out[r["species"]] = parse(r["formula"])
    return out


def roster(root=ROOT):
    """→ {"designs": [...], "extra": [...], "cells": [...]}. 조성 하나 = 줄 하나 · 같은 조성이 겹치면 이름만 다르다."""
    old, rows = old_table(root), []

    def add(name, kind, c, **kw):
        rows.append({"name": name, "kind": kind, "formula": text(c), **kw})
    add("HOST", "host", HOST)
    ks = {}
    for sp in sorted(old):
        m, q, x = precursor(sp); o = old[sp]
        n = int(o.get(m, 0)) if m else 0
        site = "P" if m and o["P"] < 4 else "Li" if m else None
        if m and site == "P" and 4 - o["P"] != n:
            raise ValueError(f"{sp}: P 가 준 수와 금속 수가 다르다")
        ins = x if x in ON_S + ON_CL else None
        k = int(o.get(x, 0)) if ins else 0
        c = make(m, q, n, site, ins, k)
        info = {"species": sp, "metal": m, "q": q, "n": n, "site": site, "anion": ins, "k": k}
        q_old = charge(o, m, q)
        add(sp, "design", c, **info, old_formula=text(o), old_charge=round(q_old, 6), changed=text(o) != text(c), family=x)
        if text(o) != text(c):
            add(sp + "/old", "old", o, **info)
        if ins:
            ks.setdefault(ins, set()).add(k)
            if m:
                add(sp + "/metal", "metal_only", make(m, q, n, site, None, 0), **info)
        if x == "O" and m:                                                # 자리를 바꾼 짝 (금속만 · 산화물)
            other = "Li" if site == "P" else "P"
            for tag, a, b in (("metal", None, 0), ("oxide", "O", k)):
                add(f"{sp}/{other}-site/{tag}", "site_swap", make(m, q, n, other, a, b), **{**info, "site": other, "k": b, "anion": a})
    for x, v in sorted(ks.items()):
        for k in range(1, max(v) + 1):
            add(f"{x}{k}", "anion_only", make(None, 1, 0, None, x, k), species=None, metal=None, anion=x, k=k)
    base = ["Li", "P", "S", "Cl", "O"]
    cells = sorted({tuple(sorted(set(base) | set(parse(r["formula"])) | {t})) for r in rows for t in ("Ni", "Co", "H")})
    return {"schema": "cascade_neutral_roster/v1", "rule": __doc__.split("조성식 (하나뿐이다): ")[1].split("\n값:")[0].replace("\n  ", " "),
            "source": SRC, "source_sha256": hashlib.sha256(open(os.path.join(root, SRC), "rb").read()).hexdigest(), "host": text(HOST),
            "counts": {k: sum(r["kind"] == k for r in rows) for k in ("design", "metal_only", "anion_only", "site_swap", "old", "host")},
            "n_changed": sum(bool(r.get("changed")) for r in rows), "n_unbalanced_old": sum(abs(r.get("old_charge") or 0) > 1e-6 for r in rows),
            "rows": rows, "cells": [list(c) for c in cells]}


def dump(o):
    return json.dumps(o, ensure_ascii=False, indent=1) + "\n"


# ── 반응 에너지 (선형 계획) ──────────────────────────────────────────────────────────────────────────
class Hull:
    """상 목록 [(조성, 원자당 에너지, 이름, 껍질 거리)] 으로 반응 에너지를 낸다. 같은 화학식은 에너지가 가장 낮은 것 하나만 남긴다."""

    def __init__(self, phases, cells=None):
        self.cells = [frozenset(c) for c in cells] if cells else None      # 받은 화학계 — 밖을 물으면 멈춘다
        best = {}
        for c, e, name, *h in phases:
            s = sum(c.values()); f = {k: v / s for k, v in c.items() if v}
            key = tuple(sorted((k, round(v, 7)) for k, v in f.items()))
            if key not in best or e < best[key][1]:
                best[key] = (f, float(e), name, h[0] if h else 0.0)
        self.p = sorted(best.values(), key=lambda t: t[2])
        self.e = np.array([p[1] for p in self.p])
        self.els = [frozenset(p[0]) for p in self.p]
        self.near = np.array([p[3] is not None and p[3] <= NEAR for p in self.p])
        self._sub, self._e, self.noise = {}, {}, None

    def li_metal(self):
        i = [j for j, p in enumerate(self.p) if set(p[0]) == {"Li"}]
        if len(i) != 1:
            raise ValueError("Li 금속이 상 목록에 없다")
        return self._en()[i[0]]

    def _en(self):
        return self.e if self.noise is None else self.e + self.noise

    def shake(self, draw, times=1.0):
        """오차 띠: 화학식마다 표준편차 SIGMA × times 의 흔들림 하나 (뽑기 번호로 정해진다 — 모든 조성이 같은 흔들림을 본다). None 이면 끈다."""
        self.noise = None if draw is None else np.random.default_rng([SEED, draw]).normal(0.0, SIGMA * times, len(self.p))
        self._e = {}                                                      # 껍질 에너지 기억은 흔들림마다 새로

    def _mat(self, els, mu):
        """원소 집합 안의 상 → (번호, 행렬, 원소 순서). mu 가 있으면 Li 를 빼고 센다."""
        key = (frozenset(els), mu is not None, self.noise is not None)
        if key not in self._sub:
            if self.cells and not any(key[0] <= c for c in self.cells):
                raise ValueError(f"받지 않은 화학계다: {'-'.join(sorted(els))}")
            el = sorted(set(els) - ({"Li"} if mu is not None else set()))
            idx = [i for i, s in enumerate(self.els) if s <= key[0] and (mu is None or s != {"Li"}) and (self.noise is None or self.near[i])]
            A = np.array([[self.p[i][0].get(e, 0.0) for i in idx] for e in el])
            li = np.array([self.p[i][0].get("Li", 0.0) for i in idx])
            self._sub[key] = (np.array(idx), A, el, li)
        return self._sub[key]

    @staticmethod
    def _lp(cost, A, b, ub=None):
        from scipy.optimize import linprog
        r = linprog(cost, A_eq=A, b_eq=b, bounds=[(0, None)] * len(cost) if ub is None else ub, method="highs")
        if r.status != 0:
            raise ValueError(f"선형 계획이 안 풀렸다 ({r.message})")
        return r.fun, r.x

    def energy(self, c):
        """조성의 껍질 에너지 (원자당) 와 갈라진 상 [(이름, 원자 몫)]."""
        key = tuple(sorted(c.items()))
        if key not in self._e:
            s = sum(c.values()); idx, A, el, _ = self._mat(set(c), None)
            f, x = self._lp(self._en()[idx], A, np.array([c.get(e, 0) / s for e in el]))
            self._e[key] = (f, [(self.p[i][2], round(float(v), 5)) for i, v in zip(idx, x) if v > 1e-6])
        return self._e[key]

    def react(self, c1, c2, volt=None):
        """→ (에너지, x, 산물). volt 가 없으면 닫힌계 (원자당) · 있으면 그 전압의 열린계 (Li 를 뺀 원자당 · 자기 분해 포함). x = 조성 1 의 원자 몫."""
        els = set(c1) | set(c2) | {"Li"}
        mu = None if volt is None else self.li_metal() - volt
        idx, A, el, li = self._mat(els, mu)
        en, v, ref = self._en()[idx], [], []
        for c in (c1, c2):
            n = sum(c.values()); e = self.energy(c)[0] * n
            if mu is not None:
                e -= mu * c.get("Li", 0); n -= c.get("Li", 0)
            v.append(np.array([c.get(k, 0) / n for k in el])); ref.append(e / n)
        if mu is not None:                                                # 상마다 Li 를 뺀 원자당으로
            w = 1.0 - li
            A, en = A / w, (en - mu * li) / w
        cost = np.append(en, ref[1] - ref[0])
        f, x = self._lp(cost, np.column_stack([A, v[1] - v[0]]), v[1], [(0, None)] * len(idx) + [(0, 1)])
        return f - ref[1], float(x[-1]), [(self.p[i][2], round(float(t), 5)) for i, t in zip(idx, x[:-1]) if t > 1e-6]


def lanes():
    return [(k, v, None) for k, v in CLOSED.items()] + [(f"{k}@{v:.2f}", f, v) for k, f in OPEN.items() for v in VOLTS]


def compute(hull, rows, only=None):
    """{화학식: {갈래: [E, x, 산물], "self": 조성이 갈라진 상}} — 같은 조성은 한 번만."""
    out = {}
    for f in sorted({r["formula"] for r in rows}):
        out[f] = {"self": hull.energy(parse(f))[1]}
        for name, part, v in lanes():
            if only and name not in only:
                continue
            e, x, p = hull.react(parse(f), parse(part), v)
            out[f][name] = [round(e, 6), round(x, 6), p]
    return out


def one_draw(hull, need, times, d):
    lane = {n: (parse(p), v) for n, p, v in lanes()}
    hull.shake(d, times)
    r = {f: [round(hull.react(parse(f), *lane[l])[0], 6) for l in ls] for f, ls in need.items()}
    hull.shake(None)
    return r


def bands(hull, need, draws=DRAWS, jobs=1, times=1.0):
    """오차 띠 — 뽑기마다 need 의 조성 × 갈래 에너지. → {화학식: {갈래: [값 …]}} (몇 갈래로 나눠 돌려도 같은 값이다)"""
    global _SHARED
    _SHARED = (hull, need, times)
    if jobs > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            got = pool.map(_draw, range(draws), chunksize=4)
    else:
        got = [_draw(d) for d in range(draws)]
    return {f: {l: [g[f][i] for g in got] for i, l in enumerate(ls)} for f, ls in need.items()}


_SHARED = None


def _draw(d):
    return one_draw(*_SHARED, d)


# ── 판독 (카드 §4 의 규칙 그대로) ─────────────────────────────────────────────────────────────────────
def pairs(rows):
    """산화물마다 네 조성: 산화물 · 금속만 · 산소만 (같은 수) · 호스트, 그리고 자리를 바꾼 둘."""
    by = {r["name"]: r for r in rows}
    out = []
    for r in rows:
        if r["kind"] == "design" and r["family"] == "O" and r["metal"]:
            o = "Li" if r["site"] == "P" else "P"
            out.append({"species": r["species"], "metal": r["metal"], "site": r["site"], "k": r["k"], "seen": r["species"] in SEEN,
                        "oxide": r["formula"], "metal_only": by[r["species"] + "/metal"]["formula"], "oxygen_only": by[f"O{r['k']}"]["formula"],
                        "swap_metal": by[f"{r['species']}/{o}-site/metal"]["formula"], "swap_oxide": by[f"{r['species']}/{o}-site/oxide"]["formula"]})
    return out


def holds(d0, draws):
    """부호가 서나 — 뽑기 가운데 바탕값과 같은 부호의 몫."""
    s = [np.sign(x) == np.sign(d0) for x in draws]
    return float(np.mean(s)) if s else 0.0


def read(values, band, rows, r2=None, band2=None):
    """→ 판정 사전. values · band = compute · bands 의 값 (eV) · r2 = 다른 함수 (r2SCAN) 의 값 (없으면 '확인 못 함') · band2 = 오차를 두 배로 잡은 띠 (기록만)."""
    host = text(HOST)
    E = lambda f, l, src=values: src[f][l][0] * 1000                      # noqa: E731
    B = lambda f, l: np.array(band[f][l]) * 1000                          # noqa: E731
    volts = [f"ni@{v:.2f}" for v in VOLTS]
    end = lambda f, l: values[f][l][1] <= 1e-6 or values[f][l][1] >= 1 - 1e-6      # noqa: E731
    out = {"pairs": []}
    for p in pairs(rows):
        r = {k: p[k] for k in ("species", "metal", "site", "k", "seen")}
        for l in ("half", "li"):
            d = E(p["oxide"], l) - E(p["metal_only"], l)
            r[l] = {"oxygen": round(d, 2), "oxygen_hold": round(holds(d, B(p["oxide"], l) - B(p["metal_only"], l)), 3),
                    "metal": round(E(p["metal_only"], l) - E(host, l), 2), "oxygen_alone": round(E(p["oxygen_only"], l) - E(host, l), 2),
                    "design": round(E(p["oxide"], l) - E(host, l), 2), "oxygen_per_O": round(d / p["k"], 2)}
            r[l]["extra"] = round(r[l]["oxygen"] - r[l]["oxygen_alone"], 2)
            a, b = (p["metal_only"], p["swap_metal"]) if p["site"] == "P" else (p["swap_metal"], p["metal_only"])
            s = E(a, l) - E(b, l)
            r[l]["site_P"], r[l]["site_Li"] = round(E(a, l) - E(host, l), 2), round(E(b, l) - E(host, l), 2)
            r[l]["site_hold"] = round(holds(s, B(a, l) - B(b, l)), 3)
            if band2 is not None:
                T = lambda f, l=l: np.array(band2[f][l]) * 1000           # noqa: E731
                r[l]["oxygen_hold_2x"], r[l]["site_hold_2x"] = round(holds(d, T(p["oxide"]) - T(p["metal_only"])), 3), round(holds(s, T(a) - T(b)), 3)
            if r2 is not None:
                r[l]["oxygen_r2scan"] = None if p["oxide"] not in r2 or p["metal_only"] not in r2 else round(E(p["oxide"], l, r2) - E(p["metal_only"], l, r2), 2)
        r["oxygen_in"], r["metal_in"], r["metal_in_no_oxygen"] = home("O", values[p["oxide"]]["self"]), home(p["metal"], values[p["oxide"]]["self"]), home(p["metal"], values[p["metal_only"]]["self"])
        r["volt"] = {}
        for l in volts:
            if end(p["oxide"], l) or end(p["metal_only"], l):
                r["volt"][l[3:]] = None                                   # 양극이 계산에 안 들어간 칸
            else:
                d = E(p["oxide"], l) - E(p["metal_only"], l)
                r["volt"][l[3:]] = [round(d, 2), round(holds(d, B(p["oxide"], l) - B(p["metal_only"], l)), 3)]
        out["pairs"].append(r)
    new = [r for r in out["pairs"] if not r["seen"]]
    pos = lambda q: q[0] > 0 and q[1] >= HOLD                             # noqa: E731
    n1 = [r["species"] for r in new if all(pos((r[l]["oxygen"], r[l]["oxygen_hold"])) for l in ("half", "li"))]
    out["V1_oxygen"] = verdict(n1, new, ("거의 모든 금속에서 산소가 두 전극 쪽 반응을 줄인다", "산소의 몫은 금속에 따라 다르다", "산소가 반응을 줄이는 것은 일반적이지 않다"))
    n2 = [r["species"] for r in out["pairs"] if all(r[l]["site_P"] > r[l]["site_Li"] and r[l]["site_hold"] >= HOLD for l in ("half", "li"))]
    out["V2_site"] = verdict(n2, out["pairs"], ("거의 모든 금속이 P 를 대신할 때가 Li 를 대신할 때보다 두 전극 쪽 반응이 작다", "자리의 효과는 금속에 따라 다르다", "자리로는 갈리지 않는다"))
    if band2 is not None:                                                 # 오차를 두 배로 잡으면 몇이나 남나 — 판정에는 안 쓴다
        out["V1_oxygen"]["count_2x_error"] = f"{sum(all(r[l]['oxygen'] > 0 and r[l]['oxygen_hold_2x'] >= HOLD for l in ('half', 'li')) for r in new)}/{len(new)}"
        out["V2_site"]["count_2x_error"] = f"{sum(all(r[l]['site_P'] > r[l]['site_Li'] and r[l]['site_hold_2x'] >= HOLD for l in ('half', 'li')) for r in out['pairs'])}/{len(out['pairs'])}"
    out["V2_site"]["explained"] = {l: explained([(r["metal"] + str(r["k"]), s, r[l]["site_" + s]) for r in out["pairs"] for s in ("P", "Li")]) for l in ("half", "li")}
    cells = {r["species"]: [v for v in r["volt"].values()] for r in new}
    ok = [s for s, v in cells.items() if sum(x is not None for x in v) >= 6 and all(pos(x) for x in v if x is not None)]
    judged = [r for r in new if sum(x is not None for x in r["volt"].values()) >= 6]
    out["V3_voltage"] = verdict(ok, judged, ("작동 전압 2.5–4.25 V 에서도 거의 모든 금속에서 산소의 몫은 같은 방향이다", "전압에서의 산소 몫은 금속에 따라 다르다", "전압을 걸면 산소의 몫이 유지되지 않는다"))
    out["V3_voltage"]["not_judged"] = sorted(r["species"] for r in new if r not in judged)
    ratio = {r["species"]: [r[l]["oxygen"] / r[l]["oxygen_alone"] if r[l]["oxygen_alone"] else float("nan") for l in ("half", "li")] for r in new}
    out["V5_additive"] = verdict([s for s, q in ratio.items() if all(abs(x - 1) <= ADD for x in q)], new,
                                 ("거의 모든 금속에서 산소의 몫은 산소만 넣었을 때와 같다 (그냥 더해진다)", "산소의 몫의 크기는 금속에 따라 달라진다", "산소의 몫은 산소만 넣은 값으로 어림할 수 없다"))
    out["V5_additive"]["ratio"] = {l: [round(float(f([q[i] for q in ratio.values()])), 2) for f in (np.min, np.median, np.max)] for i, l in enumerate(("half", "li"))}
    if r2 is not None:
        have = [r for r in new if all(r[l].get("oxygen_r2scan") is not None for l in ("half", "li"))]
        same = [r["species"] for r in have if all(r[l]["oxygen_r2scan"] * r[l]["oxygen"] > 0 for l in ("half", "li"))]
        out["V4_functional"] = verdict(same, have, ("자료가 있는 산화물의 거의 모두에서 다른 범함수 (r2SCAN) 로도 산소의 몫은 같은 방향이다", "자료가 있는 산화물 가운데 일부는 범함수를 바꾸면 뒤집힌다", "범함수를 바꾸면 유지되지 않는다"))
        out["V4_functional"].update({"coverage": f"{len(have)}/{len(new)}", "not_judged": sorted(r["species"] for r in new if r not in have)})
        if len(have) < COVER * len(new):
            out["V4_functional"]["verdict"] = "확인 못 함 (r2SCAN 자료가 모자란다)"
    else:
        out["V4_functional"] = {"verdict": "확인 못 함 (r2SCAN 자료가 없다)"}
    out["designs"] = [{"species": r["species"], "formula": r["formula"], "changed": r["changed"],
                       **{l: round(E(r["formula"], l) - E(host, l), 2) for l in ("half", "li")},
                       "volt": {l[3:]: None if end(r["formula"], l) or end(host, l) else round(E(r["formula"], l) - E(host, l), 2) for l in volts},
                       **({f"{l}_old": round(E(next(x["formula"] for x in rows if x["name"] == r["species"] + "/old"), l) - E(host, l), 2) for l in ("half", "li")} if r["changed"] else {})}
                      for r in rows if r["kind"] == "design"]
    ch = [d for d in out["designs"] if d["changed"]]
    out["old_vs_new"] = {"changed": len(ch), **{l: sum(abs(d[l] - d[l + "_old"]) >= LINE for d in ch) for l in ("half", "li")}}
    return out


def shuffled(h, seed, phases=None):
    """규칙의 시험 자료 — 생성 에너지를 화합물끼리 완전히 뒤섞는다. 원소의 기준 · 화학식 · 생성 에너지의 분포는 그대로다.
    phases = 같은 화학식의 구조까지 다 든 목록. 주면 그것까지 섞고 화학식마다 가장 낮은 것만 남는다 (구조가 많은 화학식이 더 깊어진다)."""
    mu = {next(iter(p[0])): p[1] for p in h.p if len(p[0]) == 1}
    P = [({a: x / sum(p[0].values()) for a, x in p[0].items()}, p[1], p[2]) for p in (h.p if phases is None else phases)]
    ref = np.array([sum(x * mu[a] for a, x in p[0].items()) for p in P]); form = np.array([p[1] for p in P]) - ref
    comp = np.array([i for i, p in enumerate(P) if len(p[0]) > 1]); g = form.copy()
    g[comp] = form[np.random.default_rng([SEED, seed]).permutation(comp)]
    return Hull([(p[0], float(r + q), p[2], 0.0) for p, r, q in zip(P, ref, g)], h.cells)


def by_chance(h, rows, seed, phases=None):
    """뒤섞은 자료 한 벌에서 V1 · V2 의 조건 (바탕값의 부호만) 에 드는 산화물 수."""
    h = shuffled(h, seed, phases); E = lambda f, part: h.react(parse(f), parse(part))[0]      # noqa: E731
    P = pairs(rows); two = (CLOSED["half"], CLOSED["li"])
    v1 = sum(all(E(p["oxide"], x) > E(p["metal_only"], x) for x in two) for p in P if not p["seen"])
    v2 = sum(all((E(p["metal_only"], x) > E(p["swap_metal"], x)) == (p["site"] == "P") for x in two) for p in P)
    return int(v1), int(v2)


def home(el, dec):
    """갈라진 상 목록에서 그 원소가 어디에 있나 → {상: 그 원소 원자의 몫}."""
    w = {f: a * parse(f).get(el, 0) / sum(parse(f).values()) for f, a in dec}
    t = sum(w.values())
    return {f: round(v / t, 3) for f, v in sorted(w.items(), key=lambda z: -z[1]) if v / t > 5e-4} if t else {}


def in_other(names, v, lanes_=("half", "li")):
    """이 조성의 계산에 나온 상 (갈라진 상 · 산물) 이 다른 범함수의 자료에도 다 있나 — 빠진 상의 이름."""
    return sorted({f for d in [v["self"]] + [v[l][2] for l in lanes_] for f, _ in d} - names)


def verdict(ok, all_, words):
    n, N = len(ok), len(all_)
    w = words[0] if N and n >= SHARE * N - 1e-9 else words[1] if N and n >= 0.5 * N else words[2]
    names = [r["species"] for r in all_]
    return {"verdict": w, "count": f"{n}/{N}", "misses": sorted(set(names) - set(ok))}


def explained(t):
    """두 갈래 표 (금속 × 자리) 에서 자리와 금속이 저마다 나눠 갖는 변동의 몫."""
    y = np.array([v for *_, v in t]); g = y.mean(); tot = ((y - g) ** 2).sum()
    share = lambda j: sum(len(z) * (np.mean(z) - g) ** 2 for z in [[v for *k, v in t if k[j] == a] for a in {x[j] for x in t}]) / tot      # noqa: E731
    return {"site": round(float(share(1)), 3), "metal": round(float(share(0)), 3)}


# ── 명령 ────────────────────────────────────────────────────────────────────────────────────────────
def snapshot(d, thermo):
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import mp_snapshot
    S = mp_snapshot.Snapshot(d)
    return Hull(S.phases(thermo), S.cells)


def ratified(root=ROOT):
    """카드의 결정이 원장에서 active 이고, 비준할 때의 그 카드이고, 카드에 봉인한 지문이 지금 도구 · 조성표 · 자료와 같은가. 아니면 까닭을 찍고 False."""
    D = json.load(open(os.path.join(root, "db/governance/decisions.json"), encoding="utf-8"))["decisions"]
    d = next((d for d in D if d["id"] == DECISION and d.get("card") == CARD and (d.get("decision_state"), d.get("status")) == ("active", "active")), None)
    if d is None:
        print("⛔ 카드가 아직 비준되지 않았다 — 새 조성을 계산하지 않는다 (control 만 돌릴 수 있다)")
        return False
    if d.get("card_sha256") != hashlib.sha256(open(os.path.join(root, CARD), "rb").read()).hexdigest():
        print("⛔ 비준한 카드와 지금 카드가 다르다 — 계산하지 않는다")
        return False
    pins = json.load(open(os.path.join(root, CARD), encoding="utf-8"))["3b_계산_설정_봉인"]["지문"]
    bad = [p for p, h in pins.items() if not os.path.exists(os.path.join(root, p)) or hashlib.sha256(open(os.path.join(root, p), "rb").read()).hexdigest() != h]
    if bad or not {"tools/cascade/neutral_recalc.py", "tools/cascade/neutral_rerank.py", "tools/cascade/mp_snapshot.py", ROSTER} <= set(pins):
        print("⛔ 카드에 봉인한 지문과 다르다 — 계산하지 않는다:", bad or "지문이 모자란다")
        return False
    return True


def sealed_data(mp, root=ROOT):
    """받은 자료가 카드에 봉인한 그 폴더인가."""
    pins = json.load(open(os.path.join(root, CARD), encoding="utf-8"))["3b_계산_설정_봉인"]["지문"]
    ok = os.path.relpath(os.path.join(mp, "SHA256SUMS"), root) in pins
    if not ok:
        print("⛔ 카드에 봉인한 자료 폴더가 아니다:", mp)
    return ok


def need_bands(rows, volts=VOLTS):
    host, need = text(HOST), {}
    for p in pairs(rows):
        for k in ("oxide", "metal_only"):
            need[p[k]] = ["half", "li"] + [f"ni@{v:.2f}" for v in volts]
        need.setdefault(p["swap_metal"], ["half", "li"])
    need.setdefault(host, ["half", "li"])
    return need


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("roster"); p.add_argument("--write")
    p = sub.add_parser("control"); p.add_argument("--mp", required=True)
    p = sub.add_parser("compute"); p.add_argument("--mp", required=True); p.add_argument("--out", required=True); p.add_argument("--draws", type=int, default=DRAWS); p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--practice", action="store_true", help="에너지를 섞은 가짜 자료로 길만 시험할 때 — 이름이 practice 로 시작하는 폴더만 받는다")
    p = sub.add_parser("pmg"); p.add_argument("--mp", required=True); p.add_argument("--values", required=True); p.add_argument("--shard", default="0/1")
    p = sub.add_parser("shuffle"); p.add_argument("--mp", required=True); p.add_argument("--n", type=int, default=200); p.add_argument("--jobs", type=int, default=4)
    p = sub.add_parser("read"); p.add_argument("--values", required=True); p.add_argument("--json", required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if a.cmd == "roster":
        R = roster()
        if a.write:
            open(a.write, "w", encoding="utf-8").write(dump(R))
        else:
            same = open(os.path.join(ROOT, ROSTER), encoding="utf-8").read() == dump(R)
            print("✅ 저장된 조성표가 식대로다" if same else "⛔ 저장된 조성표가 식과 다르다")
            if not same:
                return 1
        print(json.dumps(R["counts"], ensure_ascii=False), "· 서로 다른 조성", len({r["formula"] for r in R["rows"]}), "· 바뀐 설계", R["n_changed"], "· 옛 조성의 전하가 안 맞던 것", R["n_unbalanced_old"], "· 화학계", len(R["cells"]))
        return 0
    if a.cmd == "control":
        rows = json.load(open(os.path.join(ROOT, ROSTER), encoding="utf-8"))["rows"]
        c = control(compute(snapshot(a.mp, "GGA_GGA+U"), known(rows), only=("half", "full", "li")), rows)
        ok = c["n"] == 3 * 65 and c["worst_eV"] <= 2e-5
        print(f"{'✅' if ok else '⛔'} 안 바뀐 조성 {c['n']} 값을 11 월 봉인값과 견줬다 · 가장 큰 차이 {c['worst_eV']:.1e} eV ({c['where']})")
        return 0 if ok else 1
    if a.cmd == "compute" and a.practice and not os.path.basename(os.path.normpath(a.mp)).startswith("practice"):
        print("⛔ --practice 는 가짜 자료 폴더 (practice…) 에만 쓴다")
        return 1
    return {"compute": cmd_compute, "pmg": cmd_pmg, "read": cmd_read, "shuffle": cmd_shuffle}.get(a.cmd, lambda _: ap.print_help() or 2)(a)


def cmd_compute(a):
    rows = json.load(open(os.path.join(ROOT, ROSTER), encoding="utf-8"))["rows"]
    out = {"schema": "cascade_neutral_values/v1", "mp": os.path.basename(os.path.normpath(a.mp)), "roster_sha256": hashlib.sha256(open(os.path.join(ROOT, ROSTER), "rb").read()).hexdigest(),
           "tool_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(), "draws": a.draws, "seed": SEED, "sigma_eV": SIGMA}
    if not a.practice and not (ratified() and sealed_data(a.mp)):
        return 1
    h = snapshot(a.mp, "GGA_GGA+U")
    print(f"상 {len(h.p)} (화학식마다 하나) · 조성 {len({r['formula'] for r in rows})} · 갈래 {len(lanes())}", flush=True)
    out["values"] = compute(h, rows)
    out["bands"] = bands(h, need_bands(rows), a.draws, a.jobs)
    out["bands_2x"] = bands(h, need_bands(rows, ()), a.draws, a.jobs, 2.0)
    h2 = snapshot(a.mp, "r2SCAN"); names = {p[2] for p in h2.p}
    use = [r for r in rows if r["kind"] in ("host", "design", "metal_only")]
    gone = {r["formula"]: in_other(names, out["values"][r["formula"]]) for r in use}
    out["r2scan"] = compute(h2, [r for r in use if not gone[r["formula"]]], only=("half", "li"))
    out["r2scan_missing"] = {f: v for f, v in gone.items() if v}
    open(a.out, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False) + "\n")
    print("✅ 적었다 (값은 화면에 안 찍는다) —", a.out)
    return 0


def cmd_pmg(a):
    """같은 자료 · 같은 조성을 pymatgen 으로 다시 낸다. 값의 차이만 찍는다."""
    from pymatgen.analysis.phase_diagram import GrandPotentialPhaseDiagram, PhaseDiagram
    from pymatgen.core import Composition, Element
    for d in (HERE, os.path.join(ROOT, "tools", "oxidation")):
        if d not in sys.path:
            sys.path.insert(0, d)
    import interface_reactivity_v2 as ir
    import mp_snapshot
    V = json.load(open(a.values, encoding="utf-8"))["values"]
    rows = json.load(open(os.path.join(ROOT, ROSTER), encoding="utf-8"))["rows"]
    S = mp_snapshot.Snapshot(a.mp)
    todo = sorted({(tuple(sorted(set(parse(r["formula"])) | set(parse(part)) | {"Li"})), r["formula"], name, part, v)
                   for r in rows if r["kind"] in ("host", "design", "metal_only", "anion_only") for name, part, v in lanes()}, key=lambda t: (t[0], t[1], t[2]))
    i, n = map(int, a.shard.split("/")); cells = sorted({t[0] for t in todo})[i::n]
    worst, cnt, pd, gp, cur = (0.0, ""), 0, None, {}, None
    for cell, f, name, part, v in todo:
        if cell not in cells:
            continue
        if cell != cur:
            ents = S.entries(cell); pd, gp, cur = PhaseDiagram(ents), {}, cell
            mu = ir.li_metal_mu(ents)
        if v is None:
            e = ir.min_rxn_closed(Composition(f), Composition(part), pd)[0]
        else:
            if v not in gp:
                gp[v] = GrandPotentialPhaseDiagram(ents, {Element("Li"): mu - v})
            e = ir.min_rxn_grand(Composition(f), Composition(part), gp[v], pd)[0]
        d = abs(e - V[f][name][0]); cnt += 1
        if d > worst[0]:
            worst = (d, f"{f} | {name}")
    ok = cnt > 0 and worst[0] <= 2e-5
    print(f"{'✅' if ok else '⛔'} 두 계산기 {cnt} 값 · 가장 큰 차이 {worst[0]:.1e} eV ({worst[1]}) · 문턱 2e-5")
    return 0 if ok else 1


def _chance(k):
    h, rows, phases = _SHARED
    return by_chance(h, rows, k, phases)


def tally(got):
    """[(V1 에 든 수, V2 에 든 수)] → 첫 · 둘째 · 셋째 문장이 나온 벌의 수와, 두 첫 문장이 함께 나온 벌의 수."""
    out = []
    for i, (k, N) in enumerate((("V1", 29), ("V2", 36))):
        v = [g[i] for g in got]; one, two = sum(x >= SHARE * N for x in v), sum(0.5 * N <= x < SHARE * N for x in v)
        out.append(f"{k} 첫 문장 {one} · 둘째 {two} · 셋째 {len(got) - one - two}")
    return " | ".join([*out, f"두 첫 문장이 함께 {sum(x >= SHARE * 29 and y >= SHARE * 36 for x, y in got)}"])


def cmd_shuffle(a):
    import concurrent.futures as cf
    global _SHARED
    rows = json.load(open(os.path.join(ROOT, ROSTER), encoding="utf-8"))["rows"]
    h = snapshot(a.mp, "GGA_GGA+U")
    import mp_snapshot
    for name, phases in (("화학식끼리 섞음", None), ("같은 화학식의 구조까지 섞음", mp_snapshot.Snapshot(a.mp).phases("GGA_GGA+U"))):
        _SHARED = (h, rows, phases)
        with cf.ProcessPoolExecutor(a.jobs) as ex:
            got = list(ex.map(_chance, range(a.n)))
        print(f"{name} {a.n} 벌 — {tally(got)} (바탕값의 부호만 셈)", flush=True)
    return 0


def cmd_read(a):
    D = json.load(open(a.values, encoding="utf-8"))
    R = json.load(open(os.path.join(ROOT, ROSTER), encoding="utf-8"))
    if D["roster_sha256"] != hashlib.sha256(open(os.path.join(ROOT, ROSTER), "rb").read()).hexdigest() or D["draws"] != DRAWS or D["seed"] != SEED or D["sigma_eV"] != SIGMA:
        print("⛔ 값이 이 조성표 · 이 규칙으로 낸 것이 아니다 — 판정하지 않는다")
        return 1
    out = {"schema": "cascade_neutral_reading/v1", "values_sha256": hashlib.sha256(open(a.values, "rb").read()).hexdigest(), "card": CARD, "mp": D["mp"], "control": control(D["values"], R["rows"]),
           **read(D["values"], D["bands"], R["rows"], D.get("r2scan"), D["bands_2x"])}
    open(a.json, "w", encoding="utf-8").write(dump(out))
    for k in ("V1_oxygen", "V2_site", "V3_voltage", "V4_functional", "V5_additive"):
        print(k, "—", out[k]["verdict"], out[k].get("count", ""))
    print("옛 조성과 견줌:", out["old_vs_new"], "· 대조:", out["control"])
    return 0


def known(rows):
    """이미 값을 아는 조성만 — 안 바뀐 설계와 호스트."""
    return [r for r in rows if r["kind"] == "host" or (r["kind"] == "design" and not r["changed"])]


def control(values, rows, root=ROOT):
    """안 바뀐 65 조성을 11 월의 봉인값과 견준다 (eV/atom)."""
    keep = {r["species"]: r["formula"] for r in rows if r["kind"] == "design" and not r["changed"]}
    out = {"n": 0, "worst_eV": 0.0, "where": None}
    for path, lab in ((OLD_HALF, {"LNO_half": "half", "LNO_full": "full"}), (OLD_LI, {"Li": "li"})):
        for ln in open(os.path.join(root, path), encoding="utf-8"):
            r = json.loads(ln)
            if r["species"] in keep and r["cathode"] in lab and "dE_eV_per_atom" in r:
                d = abs(values[keep[r["species"]]][lab[r["cathode"]]][0] - r["dE_eV_per_atom"]); out["n"] += 1
                if d > out["worst_eV"]:
                    out["worst_eV"], out["where"] = round(d, 6), f"{r['species']} | {r['cathode']}"
    return out


# ── 점검 ────────────────────────────────────────────────────────────────────────────────────────────
def toy():
    """작은 가짜 상 목록 — 손으로 답을 아는 것. A–B 두 원소와 Li."""
    mk = lambda f, e, h=0.0: (parse(f), e, f, h)                          # noqa: E731
    return [mk("Li", 0.0), mk("S", 0.0), mk("O", 0.0), mk("Ni", 0.0), mk("Li2S", -1.5), mk("Li2O", -2.0), mk("NiO", -1.2), mk("NiS", -0.5)]


def selftest():
    bad = []

    def ck(ok, why):
        print(("  ✅ " if ok else "  ⛔ ") + why)
        bad.extend([] if ok else [why])

    def raises(f):
        try:
            f()
        except ValueError:
            return True
        return False
    print("[조성]")
    ck(parse("Ba3(PS4)2") == {"Ba": 3, "P": 2, "S": 8} and parse("Li0.5NiO2")["Li"] == 0.5, "괄호 · 소수를 읽는다")
    ck(all(raises(lambda f=f: parse(f)) for f in ("", "li", "Ba3(PS4", "3Li")), "못 읽는 화학식은 거부한다")
    ck(text(make("Ca", 2, 1, "Li", None, 0)) == "Li22P4S20Cl4Ca1" and text(make("Si", 4, 1, "P", "O", 2)) == "Li25P3S18Cl4O2Si1", "Ca 는 Li 자리 (Li −2) · SiO2 는 P 자리 (Li +1)")
    ck(text(make(None, 1, 0, None, "N", 1)) == "Li25P4S19Cl4N1" and text(make("Al", 3, 1, "Li", "Br", 3)) == "Li21P4S20Cl1Al1Br3", "질소는 S 자리 · 브로민은 Cl 자리")
    ck(all(raises(lambda t=t: make(*t)) for t in (("W", 6, 5, "Li", None, 0), ("Al", 3, 1, "S", None, 0), (None, 1, 0, None, "Cl", 1), ("Zr", 4, 1, "P", "F", 5), ("La", 2.5, 1, "Li", None, 0))),
       "만들 수 없는 조성 (Li 가 모자람 · 모르는 자리 · 넣는 음이온이 아님 · Cl 이 모자람 · Li 가 반 개) 은 거부한다")
    R = roster(); rows = R["rows"]; by = {r["name"]: r for r in rows}
    ck(R["counts"]["design"] == 91 and R["n_unbalanced_old"] == 19 and R["n_changed"] == 26, "91 설계 · 옛 조성에서 전하가 안 맞던 것 19 · 새 식으로 바뀌는 것 26")
    ck(all(abs(charge(parse(r["formula"]), r.get("metal"), r.get("q") or 0)) < 1e-9 for r in rows if r["kind"] != "old"), "옛 조성 말고는 전하 합이 다 0")
    ck(by["SrCl2"]["formula"] == "Li22P4S20Cl4Sr1" and by["SrCl2"]["old_charge"] != 0 and by["BaO"]["formula"] == by["BaO"]["old_formula"], "SrCl2 는 고쳐지고 BaO 는 그대로다")
    ck(by["LiCl"]["formula"] == by["Li2S"]["formula"] == text(HOST) and by["CaCl2"]["formula"] == by["CaS"]["formula"], "염화물 · 황화물은 금속만 남는다 (LiCl · Li2S = 호스트)")
    P = pairs(rows)
    keep = {r["formula"] for r in known(rows)}
    ck(len(P) == 36 and sum(p["seen"] for p in P) == 7 and all(p["seen"] == (p["oxide"] in keep and p["metal_only"] in keep) for p in P), "산소 짝 36 = 이미 본 7 (두 조성이 다 11 월에 있다) + 새로 보는 29")
    ck(all({k: v for k, v in parse(p["oxide"]).items() if k not in ("O", "S")} == {k: v for k, v in parse(p["metal_only"]).items() if k != "S"} and parse(p["oxide"])["O"] == p["k"] for p in P),
       "짝은 S 와 O 만 다르다 (금속 · Li · P · Cl 의 수가 같다)")
    ck(all((parse(p["swap_metal"])["P"] < 4) != (parse(p["metal_only"])["P"] < 4) for p in P), "자리를 바꾼 짝은 P 자리와 Li 자리가 서로 다르다")
    ck(all(len(c) <= 9 and {"Li", "P", "S", "Cl", "O"} <= set(c) for c in R["cells"]) and {"Ni", "Co", "H"} <= {e for c in R["cells"] for e in c}, "받을 화학계는 9 원소 아래 · Ni · Co · H 를 하나씩")
    print("[반응 에너지]")
    h = Hull(toy())
    ck(abs(h.energy(parse("Li2S"))[0] + 1.5) < 1e-9 and abs(h.energy({"Li": 3, "S": 1})[0] + 1.125) < 1e-9, "껍질 에너지: 상 하나 · 두 상의 섞임")
    e, x, p = h.react(parse("Li2O"), parse("NiS"))                        # Li2O + NiS → Li2S + NiO : (−4.5 −2.4) − (−6.0 −1.0) = +0.1 → 반응 안 한다
    ck(abs(e) < 1e-9, "되돌아가는 쪽 반응은 0 이다")
    e, x, p = h.react(parse("Li2S"), parse("NiO"))                        # Li2S + NiO → Li2O + NiS : (−6.0 −1.0) − (−4.5 −2.4) = −0.1 eV / 5 원자
    ck(abs(e + 0.02) < 1e-9 and abs(x - 0.6) < 1e-6 and {n for n, _ in p} == {"Li2O", "NiS"}, "Li2S + NiO → Li2O + NiS : −0.02 eV/atom · 원자 몫 0.6")
    e, x, p = h.react(parse("Li2S"), parse("NiO"), 0.0)                   # 0 V: NiO + 2 Li → Li2O + Ni = −3.6 eV / (Ni · O 두 원자) — 전해질은 안 들어간다
    ck(abs(e + 1.8) < 1e-6 and x < 1e-9 and dict(p) == {"Li2O": 0.5, "Ni": 0.5}, "열린계 0 V: 양극이 혼자 환원된다 (−1.8 eV · 끝점 · 산물의 양은 Li 를 뺀 원자로)")
    # 열린계 손셈: V 에서 Li2S 는 S + 2 Li 로 (ΔG = 4.5 − 2V eV / S 원자) 갈라진다 → V > 2.25 이면 자기 분해
    e, x, _ = h.react(parse("Li2S"), parse("Ni"), 3.0)
    ck(abs(e - min(4.5 - 6.0, (-1.0 + 4.5 - 6.0) / 2)) < 1e-6, "열린계 3 V: Li2S 의 자기 분해 (−1.5 eV/S) 와 NiS 생성 가운데 더 낮은 쪽")
    ck(raises(lambda: Hull(toy(), [["Li", "S"]]).react(parse("Li2S"), parse("NiO"))) and abs(Hull(toy(), [["Li", "S", "O", "Ni"]]).react(parse("Li2S"), parse("NiO"))[0] + 0.02) < 1e-9, "받지 않은 화학계를 물으면 멈춘다")
    ck(raises(lambda: Hull(toy()[1:]).react(parse("Li2S"), parse("NiO"), 3.0)) and raises(lambda: Hull(toy()[:4]).react(parse("Fe2O3"), parse("Li"))), "Li 금속이 없거나 원소가 상 목록에 없으면 멈춘다")
    h2 = Hull(toy() + [(parse("Li4S2"), -1.4, "Li4S2", 0.1)])
    ck(len(h2.p) == len(h.p) and abs(h2.energy(parse("Li2S"))[0] + 1.5) < 1e-9, "같은 화학식은 가장 낮은 하나만 남긴다")
    h.shake(3); a1 = h.react(parse("Li2S"), parse("NiO"))[0]; h.shake(4); a2 = h.react(parse("Li2S"), parse("NiO"))[0]; h.shake(3); a3 = h.react(parse("Li2S"), parse("NiO"))[0]; h.shake(None)
    g = Hull(toy()); g.shake(3)
    ck(a1 == g.react(parse("Li2S"), parse("NiO"))[0], "흔들 때마다 기준 에너지도 새로 센다")
    ck(a1 == a3 and a1 != a2 and abs(h.react(parse("Li2S"), parse("NiO"))[0] + 0.02) < 1e-9, "흔들림은 뽑기 번호로 정해지고 · 끄면 바탕값으로 돌아온다")
    n = {"Li2S": ["full"], "Li2O": ["full", "li"]}
    b1, b2 = bands(h, n, 6, 1), bands(h, n, 6, 3)
    b3 = bands(h, n, 6, 1, 2.0); z = {k: h.react(parse(k), parse(CLOSED["full"]))[0] for k in n}
    ck(b3 != b1 and np.std(b3["Li2S"]["full"]) > 1.3 * np.std(b1["Li2S"]["full"]) and all(np.isfinite(z[k]) for k in z), "오차를 두 배로 잡으면 띠가 넓어진다")
    ck(b1 == b2 and len(b1["Li2O"]["li"]) == 6 and len(set(b1["Li2S"]["full"])) > 1 and h.noise is None, "나눠 돌려도 뽑기 값이 같다 · 끝나면 흔들림이 꺼져 있다")
    print("[판독]")
    host = text(HOST)

    def fake(ox=lambda p, l: 12.0 * p["k"], metal=lambda p, l, s: 20.0 if s == "P" else -8.0, ends=(), r2=1.0, wob=0.5):
        """가짜 값: 산화물 = 금속 + 산소 몫. wob = 뽑기의 흔들림 (meV)."""
        val, ban, r2s = {}, {}, {}
        rng = np.random.default_rng(1); ls = [n for n, *_ in lanes()]

        def put(f, fn, x=0.5):
            val.setdefault(f, {"self": [["Li3PO4", 0.5], ["Li2S", 0.5]], **{l: [(-300 + fn(l)) / 1000, x, []] for l in ls}})
            ban.setdefault(f, {l: list((-300 + fn(l) + rng.normal(0, wob, DRAWS)) / 1000) for l in ls})
        put(host, lambda l: 0.0)
        for r in rows:
            if r["kind"] == "anion_only":
                put(r["formula"], lambda l, r=r: 12.0 * r["k"])
        for p in P:
            o = "Li" if p["site"] == "P" else "P"
            put(p["metal_only"], lambda l, p=p: metal(p, l, p["site"]))
            put(p["swap_metal"], lambda l, p=p, o=o: metal(p, l, o))
            put(p["oxide"], lambda l, p=p: metal(p, l, p["site"]) + ox(p, l), 1.0 if p["species"] in ends else 0.5)
        for r in rows:
            put(r["formula"], lambda l: 1.0)
        for p in P:
            for f, g in ((p["metal_only"], 0.0), (p["oxide"], r2 * ox(p, "half"))):
                r2s[f] = {l: [(-300 + g) / 1000, 0.5, []] for l in ls}
        return val, ban, r2s
    v, b, r2 = fake(); o = read(v, b, rows, r2)
    ck(o["V1_oxygen"]["count"] == "29/29" and o["V1_oxygen"]["verdict"].startswith("거의 모든 금속에서 산소가") and o["V3_voltage"]["count"] == "29/29" and o["V4_functional"]["count"] == "29/29", "다 양수면 넷 다 '선다'")
    ck(o["V2_site"]["count"] == "36/36" and o["V2_site"]["explained"]["half"]["site"] > 0.99, "자리만으로 갈리면 자리가 변동을 다 설명한다")
    ck("count_2x_error" not in o["V1_oxygen"], "두 배 오차의 띠를 안 주면 그 칸을 안 만든다")
    w = {f: {l: list(np.array(x) + np.random.default_rng(5).normal(0, 0.012, DRAWS)) for l, x in g.items()} for f, g in b.items()}      # 산소 몫 (12 – 60 meV) 만큼 흔들리는 띠
    w.update({p["oxide"]: b[p["oxide"]] for p in P}); q = read(v, b, rows, r2, w)
    ck(q["V1_oxygen"]["count"] == "29/29" and int(q["V1_oxygen"]["count_2x_error"].split("/")[0]) < 29 and q["V1_oxygen"]["verdict"] == o["V1_oxygen"]["verdict"] and read(v, b, rows, r2, b)["V2_site"]["count_2x_error"] == "36/36", "두 배 오차에서 남는 수를 적되 판정은 안 바꾼다")
    ck(all(abs(r["half"]["extra"]) < 0.02 for r in o["pairs"]) and o["V5_additive"]["count"] == "29/29" and o["V5_additive"]["ratio"] == {"half": [1.0, 1.0, 1.0], "li": [1.0, 1.0, 1.0]}, "더하기: 산소만 넣은 것과 같으면 남는 몫 0 · 비 1")
    new = [p["species"] for p in P if not p["seen"]]
    v, b, r2 = fake(ox=lambda p, l: -5.0 if p["species"] in new[:4] and l == "li" else 12.0 * p["k"]); o = read(v, b, rows, r2)
    ck(o["V1_oxygen"]["count"] == "25/29" and o["V1_oxygen"]["misses"] == sorted(new[:4]) and "금속에 따라 다르다" in o["V1_oxygen"]["verdict"], "한쪽 전극에서만 뒤집혀도 그 금속은 빠진다 · 25/29 는 '금속에 따라 다르다'")
    v, b, r2 = fake(ox=lambda p, l: 12.0 * p["k"] * (1.3 if p["species"] in new[:4] and l == "li" else 0.8)); o = read(v, b, rows, r2)
    ck(o["V5_additive"]["count"] == "25/29" and o["V5_additive"]["misses"] == sorted(new[:4]) and o["V5_additive"]["ratio"]["li"] == [0.8, 0.8, 1.3] and o["V1_oxygen"]["count"] == "29/29", "더하기: 한쪽에서만 ±25 % 를 넘어도 빠진다 (부호 판정과 따로)")
    got = []
    for k in (2, 3):
        v, b, r2 = fake(ox=lambda p, l, k=k: -5.0 if p["species"] in new[:k] else 12.0); o = read(v, b, rows, r2); got.append((o["V1_oxygen"]["count"], o["V1_oxygen"]["verdict"].startswith("거의 모든 금속에서 산소가")))
    ck(got == [("27/29", True), ("26/29", False)], "90 % 의 경계: 27/29 는 서고 26/29 는 안 선다")
    v, b, r2 = fake(ox=lambda p, l: -5.0 if p["species"] in new[:16] else 12.0); o = read(v, b, rows, r2)
    ck("일반적이지 않다" in o["V1_oxygen"]["verdict"], "절반이 안 되면 '일반적이지 않다'")
    v, b, r2 = fake(ox=lambda p, l: 1.0, wob=5.0); o = read(v, b, rows, r2)
    ck(o["V1_oxygen"]["count"] == "0/29", "값이 양수라도 오차 안에서 부호가 흔들리면 세지 않는다")
    v, b, r2 = fake(ox=lambda p, l: -5.0 if p["species"] in SEEN else 12.0); o = read(v, b, rows, r2)
    ck(o["V1_oxygen"]["count"] == "29/29", "이미 본 일곱은 판정에 안 들어간다")
    v, b, r2 = fake(ox=lambda p, l: -5.0 if l == "ni@3.50" and p["species"] in new[:5] else 12.0); o = read(v, b, rows, r2)
    ck(o["V3_voltage"]["count"] == "24/29" and o["V1_oxygen"]["count"] == "29/29", "전압 하나에서만 뒤집혀도 전압 판정에서 빠진다")
    v, b, r2 = fake(ends=new[:2]); o = read(v, b, rows, r2)
    d0 = {d["species"]: d["volt"] for d in o["designs"]}
    ck(o["V3_voltage"]["count"] == "27/27" and o["V3_voltage"]["not_judged"] == sorted(new[:2]) and set(d0[new[0]].values()) == {None} and None not in d0[new[5]].values(), "양극이 안 들어간 칸은 세지 않고 이름을 적는다")
    v, b, r2 = fake(r2=-1.0); o = read(v, b, rows, r2)
    ck(o["V4_functional"]["count"] == "0/29" and "유지되지 않는다" in o["V4_functional"]["verdict"], "다른 범함수에서 뒤집히면 드러난다")
    v, b, r2 = fake(); o = read(v, b, rows, {k: x for i, (k, x) in enumerate(sorted(r2.items())) if i % 3})
    ck("확인 못 함" in o["V4_functional"]["verdict"] and "확인 못 함" in read(v, b, rows)["V4_functional"]["verdict"], "r2SCAN 자료가 모자라거나 없으면 '확인 못 함'")
    ox = {p["species"]: p["oxide"] for p in P}; got = []
    for k in (9, 10):
        z = read(v, b, rows, {f: x for f, x in r2.items() if f not in {ox[q] for q in new[:k]}})["V4_functional"]; got.append((z["coverage"], z["verdict"].startswith("자료가 있는 산화물의 거의 모두"), z["not_judged"] == sorted(new[:k])))
    ck(got == [("20/29", True, True), ("19/29", False, True)], "범함수 확인의 경계: 자료가 있는 산화물 20/29 는 판정하고 19/29 는 '확인 못 함' · 빠진 이름을 적는다")
    ck(read(v, b, rows, {})["V4_functional"]["coverage"] == "0/29", "r2SCAN 을 돌렸는데 셀 것이 없으면 0/29 라고 적는다")
    v, b, r2 = fake(metal=lambda p, l, s: {"P": -8.0, "Li": 20.0}[s]); o = read(v, b, rows, r2)
    ck(o["V2_site"]["count"] == "0/36" and "자리로는 갈리지 않는다" in o["V2_site"]["verdict"], "자리가 거꾸로면 판정도 거꾸로다")
    ck(home("O", [["Li3PO4", 0.5], ["Li2O", 0.3], ["Li2S", 0.3]]) == {"Li3PO4": 0.714, "Li2O": 0.286} and home("Zr", [["Li2S", 1.0]]) == {}, "원소가 어느 상에 있는지 원자 수로 센다")
    ck(in_other({"Li2S", "Li3PO4"}, {"self": [["Li2S", 1]], "half": [0, 0, [["NiS", 1]]], "li": [0, 0, [["Li3PO4", 1]]]}) == ["NiS"], "다른 범함수의 자료에 없는 상을 찾아낸다")
    with tempfile.TemporaryDirectory() as t:
        for q in ("db/governance", "db/properties", "tools/cascade", "mp"):
            os.makedirs(os.path.join(t, q))
        need = ["tools/cascade/neutral_recalc.py", "tools/cascade/neutral_rerank.py", "tools/cascade/mp_snapshot.py", ROSTER, "mp/SHA256SUMS"]
        for q in need:
            open(os.path.join(t, q), "w").write(q)

        def state(st="active", pins=None, ident=DECISION, seal=""):
            c = json.dumps({"3b_계산_설정_봉인": {"지문": pins or {q: hashlib.sha256(q.encode()).hexdigest() for q in need}}})
            open(os.path.join(t, CARD), "w").write(c)
            json.dump({"decisions": [{"id": ident, "card": CARD, "decision_state": st, "status": st, "card_sha256": hashlib.sha256((c + seal).encode()).hexdigest()}]}, open(os.path.join(t, "db/governance/decisions.json"), "w"))
            with contextlib.redirect_stdout(io.StringIO()):
                return ratified(t)
        ck(state() and not state("proposed") and not state(ident="D-다른-결정"), "카드의 결정이 active 일 때만 계산한다")
        ck(not state(seal="뒤에 고침"), "비준한 뒤에 카드가 바뀌었으면 계산하지 않는다")
        ck(not state(pins={q: hashlib.sha256((q + "?" * (q == need[1])).encode()).hexdigest() for q in need}) and not state(pins={need[0]: hashlib.sha256(need[0].encode()).hexdigest()}), "도구가 봉인한 지문과 다르거나 지문이 모자라면 계산하지 않는다")
        state()
        with contextlib.redirect_stdout(io.StringIO()):
            ck_ = sealed_data(os.path.join(t, "mp"), t) and not sealed_data(os.path.join(t, "tools"), t)
        ck(ck_, "봉인한 자료 폴더만 받는다")
    print("[저장된 표 · 봉인값]")
    p = os.path.join(ROOT, ROSTER)
    ck(os.path.exists(p) and open(p, encoding="utf-8").read() == dump(R), "저장소의 조성표 = 지금 식이 만드는 것")
    h = snapshot(os.path.join(ROOT, MP), "GGA_GGA+U"); g = shuffled(h, 0)
    F = lambda q: np.array([p[1] - sum(x * m0[a] for a, x in p[0].items()) for p in q.p])      # noqa: E731
    m0 = {next(iter(p[0])): p[1] for p in h.p if len(p[0]) == 1}
    ck(np.allclose(np.sort(F(h)), np.sort(F(g)), atol=1e-9) and np.mean(np.abs(F(h) - F(g)) > 0.01) > 0.8 and all(abs(p[1] - m0[next(iter(p[0]))]) < 1e-9 for p in g.p if len(p[0]) == 1), "뒤섞기는 생성 에너지의 분포와 원소 기준을 그대로 두고 짝만 바꾼다")
    import mp_snapshot
    every = mp_snapshot.Snapshot(os.path.join(ROOT, MP)).phases("GGA_GGA+U"); g2 = shuffled(h, 0, every)
    ck(len(every) > 2 * len(h.p) and {frozenset(p[0]) for p in g2.p} == {frozenset(p[0]) for p in h.p} and len(g2.p) == len(h.p)
       and np.mean(F(g2)) < np.mean(F(h)) - 0.2 and all(abs(p[1] - m0[next(iter(p[0]))]) < 1e-9 for p in g2.p if len(p[0]) == 1), "구조까지 섞으면 화학식은 그대로고 화학식마다 가장 낮은 것이 남아 더 깊어진다")
    ck(tally([(29, 36), (27, 10), (20, 33), (14, 17)]) == "V1 첫 문장 2 · 둘째 1 · 셋째 1 | V2 첫 문장 2 · 둘째 0 · 셋째 2 | 두 첫 문장이 함께 1", "우연의 몫을 세는 법")
    c = [by_chance(h, rows, k) for k in range(4)]
    ck(len(set(c)) > 1 and any(x < 15 for x, _ in c) and by_chance(h, rows, 0) == c[0] and by_chance(h, rows, 1, every) != c[1], "뒤섞은 자료에서는 규칙이 떨어질 수 있다 (한 벌은 늘 같은 수 · 섞는 법이 다르면 다른 수)")
    ck(sealed_control(), "11 월 봉인값 276 개 (91 조성 + 호스트 × 셋) 를 다른 계산기로 다시 낸다 (차이 2e-5 eV 안)")
    print(f"neutral_recalc 셀프테스트: {'✅ PASS' if not bad else '⛔ ' + str(len(bad)) + ' 건 실패'}")
    return 1 if bad else 0


def sealed_control(root=ROOT):
    """11 월 원자료에 남은 상 (산물 · 분해) 만으로 그때의 닫힌계 값을 다시 낸다 — 새 조성은 계산하지 않는다."""
    d = os.path.join(root, "db/raw/cascade_axes_bundle2_2026_11_11")
    rows = [json.loads(x) for n in ("designs_vol", "host_vol") for x in open(os.path.join(d, n + ".jsonl"), encoding="utf-8")]
    ph = {}
    for r in rows:
        v = r["volumes"]
        for t in [x for s in ("c1", "c2") for x in v["reactants"][s]["decomposition"]] + list(v["products"].values()) + ([v["argyrodite_Li6PS5Cl"]] if v.get("argyrodite_Li6PS5Cl") else []):
            ph[t["entry_id"]] = (parse(t["phase"]), t["energy_per_atom_eV"], t["phase"], 0.0)
    h = Hull(ph.values())
    w = [abs(h.react(parse(r["formula"]), parse(r["cathode_formula"]))[0] - r["dE_eV_per_atom"]) for r in rows]
    print(f"     {len(w)} 값 · 가장 큰 차이 {max(w):.1e} eV")
    return len(w) == 276 and max(w) <= 2e-5


if __name__ == "__main__":
    sys.exit(main())
