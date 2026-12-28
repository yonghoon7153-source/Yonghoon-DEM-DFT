#!/usr/bin/env python3
"""zn_chain.py — Zn 배터리 2 단계의 판정: PAA 사슬을 얼마나 길게 잡아야 하나 (카드 4 절 '2 단계' · 개정 1 ③). 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_chain.py read <zn_funnel.py read 가 쓴 JSON …> [--json F]
  python3 tools/zn/zn_chain.py --selftest

내는 것 (사슬 1 · 2 · 3 · 라세모 하나 · –COOH 와 –COO⁻ 따로)
  교환 ΔG = G([Zn(H₂O)₅L]) + G(H₂O) − G([Zn(H₂O)₆]²⁺) − G(L) + 0.103 eV (나온 물의 농도 몫) · 음수 = 물보다 토막 쪽이 좋다. 물 다섯 + 둘째 껍질 하나를 처음 상태로 센 값을 나란히.
  I₃⁻ 결합 E = E(토막 · I₃⁻) − E(토막) − E(I₃⁻) · 음수 = 붙는다.
판정 (결과 전에 정한 것): 사슬 2 → 3 의 변화가 다섯 (교환 ΔG 둘 · 그 둘의 차 · I₃⁻ 결합 둘) 다 0.05 eV 안이면 사슬 3 으로 굳힌다. 하나라도 넘으면 사슬 4 를 더한다.
  · 카드의 '바인더 차' 를 이렇게 읽는다: 2 단계에서 셈하는 것은 PAA 뿐이라 –COO⁻ 와 –COOH 의 차다. PVDF · 셀룰로스는 사슬 길이를 안 바꾸니 그쪽과의 차가 변하는 양은 교환 ΔG 가 변하는 양과 같다.
  · 종마다 두 묶음의 최저 차 (카드의 고르기) 가 0.05 eV 를 넘는데 시작을 두 배로 안 늘렸으면 판정하지 않는다. 두 배로 늘린 종은 폭을 값 옆에 적고 간다. 한 종이 세트 둘에 있으면 (두 배로 늘린 것) 더 낮은 G 를 쓰고 폭은 시작이 많은 쪽 것이다.
  · I₃⁻ 가 떨어져 나간 종은 결합 칸이 '안 붙음' 이다. 사슬 2 와 3 이 다 안 붙으면 같은 결과로 보고, 하나만 안 붙으면 문턱을 넘은 것으로 센다 (12-28 · 결과 전에 정했다).
  · 종이 하나라도 안 끝났으면 **값을 하나도 찍지 않는다** — 사슬 1 의 값만 먼저 보고 규칙을 손대지 않으려고 (첫 묶음의 판독 기록에 적은 약속).

⛔ 이 도구가 못 하는 것
  · '사슬 길이에 수렴했다' 고 말하지 않는다 — 사슬 4 를 안 냈으면 '사슬 2 → 3 의 변화가 문턱 안이다' 까지다.
  · –COO⁻ 와 –COOH 의 순서를 문장으로 쓰지 않는다. 3 단계에서 Zn 반지름 · 범함수 · 배열 둘을 확인한 뒤의 일이다 (개정 1 ⑤ ⑥).
  · 절대값을 문헌 값과 한 축에 놓지 않는다.
"""
import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
RAW0 = os.path.join(REPO, "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542")
EV, W_STD, LIMIT = 27.211386245988, 0.1031, 0.05                          # Eh → eV · 물 55.34 M (RT ln 55.34 · 카드 2 절 '표준 상태') · 문턱 (카드 4 절 · 개정 1 ③)
CHAIN = {1: "paa1", 2: "paa2r", 3: "paa3rr"}
STATE = {"h": "–COOH", "m": "–COO⁻"}
NEED = ["i3"] + [f"{p}{c}_{s}" for c in CHAIN.values() for s in STATE for p in ("", "zn_", "i3_")]


class Refuse(Exception):
    pass


def sets():
    """봉인 지문 → (세트 이름, {종: 묶음마다 시작 수})."""
    out, d = {}, os.path.join(REPO, "db/inputs")
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n, "SHA256SUMS")
        if n.startswith("zn_step2") and os.path.exists(p) and os.path.exists(os.path.join(d, n, "FUNNEL.json")):
            out[hashlib.sha256(open(p, "rb").read()).hexdigest()] = (n, {s["name"]: s["K"] for s in json.load(open(os.path.join(d, n, "FUNNEL.json"), encoding="utf-8"))["species"]})
    return out


def merge(docs, known):
    """판독 JSON 들 → {종: {'E', 'G', '폭', 'K', '세트', '떨어짐'}} · 안 끝난 종의 목록."""
    got, todo = {}, []
    for d in docs:
        if d.get("schema") != "zn_funnel_read/v1" or d.get("seal_sha256") not in known:
            raise Refuse("zn_funnel.py read 가 쓴 JSON 이 아니거나 모르는 세트다")
        name, K = known[d["seal_sha256"]]
        for r in d["species"]:
            if r["종"] not in NEED:
                raise Refuse(f"{name}: 이 판정에 없는 종 {r['종']}")
            if r["남은_잡"]:
                todo.append(f"{r['종']} ({name})"); continue
            a = r.get("답"); w = ((r.get("고른_것") or {}).get("카드") or {}).get("훑기_폭_eV")
            gone = not a and r["종"].startswith("i3_") and bool(r.get("버린_것")) and all("i3_away" in x for x in r["버린_것"].values())
            if not a and not gone:
                raise Refuse(f"{r['종']}: 남은 구조가 없다 ({'; '.join(list((r.get('버린_것') or {}).values())[:2]) or '까닭 없음'}) — 손으로 본다")
            new, old = {"E": a and a["E"], "G": a and a["G"], "폭": w, "K": K[r["종"]], "세트": name, "떨어짐": gone}, got.get(r["종"])
            if old:                                                       # 두 배로 늘린 종: 낮은 G · 폭은 시작이 많은 쪽
                if old["K"] == new["K"]:
                    raise Refuse(f"{r['종']}: 시작 수가 같은 세트 둘에 있다 ({old['세트']} · {name})")
                many = max(old, new, key=lambda x: x["K"]); low = min((x for x in (old, new) if x["G"] is not None), key=lambda x: x["G"], default=many)
                new = dict(low, 폭=many["폭"], K=many["K"], 두배=True, 세트=f"{old['세트']} + {name}")
            got[r["종"]] = new
    return got, todo + [f"{n} (판독 없음)" for n in NEED if n not in got and not any(t.startswith(n + " (") for t in todo)]


def water(raw=RAW0):
    """0 단계의 물속 값 → {'h2o', 'w6', 'w5w1'}: (E, G)."""
    f = lambda j: json.load(open(os.path.join(raw, j, "receipt.json"), encoding="utf-8"))["summary"]
    return {k: (f(j)["E"], f(j)["G"]) for k, j in (("h2o", "h2o_r2_smd"), ("w6", "zn_w6_r2_smd"), ("w5w1", "zn_w5_w1_r2_smd"))}


def table(v, w):
    """사슬 · 상태마다의 값 (eV)."""
    out = {}
    for n, c in CHAIN.items():
        for s in STATE:
            L, Z, X = v[f"{c}_{s}"], v[f"zn_{c}_{s}"], v[f"i3_{c}_{s}"]
            dG = (Z["G"] + w["h2o"][1] - w["w6"][1] - L["G"]) * EV + W_STD
            out[n, s] = {"교환_ΔE": (Z["E"] + w["h2o"][0] - w["w6"][0] - L["E"]) * EV, "교환_ΔG": dG, "교환_ΔG_5+1": dG - (w["w5w1"][1] - w["w6"][1]) * EV,
                         "I3_결합_E": None if X["떨어짐"] else (X["E"] - L["E"] - v["i3"]["E"]) * EV, "폭": {"토막": L["폭"], "Zn": Z["폭"], "I3": X["폭"]}}
    return out


def verdict(t, wide):
    """→ (말, 변화의 줄). wide = 두 배로 늘려야 하는 종."""
    d = {f"교환 ΔG {STATE[s]}": t[3, s]["교환_ΔG"] - t[2, s]["교환_ΔG"] for s in STATE}
    d["그 둘의 차 (–COO⁻ − –COOH)"] = d["교환 ΔG –COO⁻"] - d["교환 ΔG –COOH"]
    for s in STATE:
        a, b = t[2, s]["I3_결합_E"], t[3, s]["I3_결합_E"]
        d[f"I₃⁻ 결합 {STATE[s]}"] = "둘 다 안 붙음" if a is b is None else "하나만 붙음" if None in (a, b) else b - a
    over = [k for k, x in d.items() if x == "하나만 붙음" or not isinstance(x, str) and abs(x) > LIMIT]
    if wide:
        return "아직 — 시작을 두 배로 늘릴 종이 있다: " + " · ".join(wide), d
    return ("사슬 4 를 더한다 — 문턱 (0.05 eV) 을 넘은 것: " + " · ".join(over) if over else "사슬 3 으로 굳힌다 — '사슬 2 → 3 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다"), d


def read(docs, known=None, w=None):
    v, todo = merge(docs, known or sets())
    if todo:
        return {"말": "아직 — 안 끝난 종 " + f"{len(todo)} 개", "안_끝난_종": todo}
    wide = [f"{n} ({x['폭']:.3f} eV)" for n, x in v.items() if x["폭"] is not None and x["폭"] > LIMIT and not x.get("두배")]
    t = table(v, w or water()); say, d = verdict(t, wide)
    return {"말": say, "변화_2→3_eV": d, "표_eV": {f"사슬 {n} {STATE[s]}": x for (n, s), x in t.items()}, "두_배로_늘린_종": {n: {"폭_eV": x["폭"], "세트": x["세트"]} for n, x in v.items() if x.get("두배")}, "두_배로_늘려야_하는_종": wide}


def show(r):
    if "표_eV" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["안_끝난_종"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: " 안 붙음" if x is None else f"{x:+8.3f}"
    L = ["사슬 · 상태            교환 ΔE   교환 ΔG   (5+1 로)   I₃⁻ 결합   훑기 폭 (토막 · Zn · I₃⁻)   [eV]"]
    L += [f"  {k:<16s} " + "  ".join(f(x[c]) for c in ("교환_ΔE", "교환_ΔG", "교환_ΔG_5+1", "I3_결합_E")) + "    " + " · ".join("—" if y is None else f"{y:.3f}" for y in x["폭"].values()) for k, x in r["표_eV"].items()]
    L.append("사슬 2 → 3 의 변화")
    L += [f"  {k:<26s} " + (x if isinstance(x, str) else f"{x:+.3f}") for k, x in r["변화_2→3_eV"].items()]
    return L + [f"  ⚠ 두 배로 늘린 {n}: 두 묶음의 최저 차 {x['폭_eV']:.3f} eV" + (" — 아직 문턱을 넘는다 · 값 옆에 적는다" if x["폭_eV"] > LIMIT else "") for n, x in r["두_배로_늘린_종"].items()] + \
        ["→ " + r["말"], "  ⛔ '수렴했다' 고 쓰지 않는다 · –COO⁻ 와 –COOH 의 순서는 3 단계의 확인 뒤에만 문장으로 쓴다"]


def selftest():
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad = ok + bool(c), bad + (not c)

    def refuses(f, frag):
        try:
            f()
        except Refuse as x:
            return frag in str(x)
        return False
    w = {"h2o": (-76.0, -76.0), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}
    known = {"a" * 64: ("zn_step2A", {n: 120 for n in NEED if "2r" not in n}), "b" * 64: ("zn_step2B", {n: 120 for n in NEED if "2r" in n}), "c" * 64: ("zn_step2C", {"zn_paa3rr_m": 240})}

    def rec(n, e, g, wid=0.01, left=(), drop=None):
        return {"종": n, "고른_것": {} if n == "i3" else {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": wid}}, "버린_것": drop or {}, "답": None if drop else {"이름표": "A1", "E": e, "G": g}, "남은_잡": list(left)}

    def world(ex=None, bind=None, **kw):
        """ex · bind = {(사슬, 상태): eV} 로 값을 정해 놓고 에너지를 거꾸로 만든다 (–COO⁻ 는 더 세게 · 사슬마다 조금 다르게)."""
        ex = {**{(1, "h"): 0.10, (2, "h"): 0.06, (3, "h"): 0.03, (1, "m"): -0.50, (2, "m"): -0.44, (3, "m"): -0.41}, **(ex or {})}
        bind = {**{(n, s): {"h": -0.12, "m": 0.05}[s] - 0.01 * n for n in CHAIN for s in STATE}, **(bind or {})}
        R = [rec("i3", -893.0, None)]
        for (n, s), x in ex.items():
            c, L = f"{CHAIN[n]}_{s}", -300.0 * n - (0.5 if s == "h" else 0.0); gL = L + 0.1 * n
            R += [rec(c, L, gL), rec("zn_" + c, L + w["w6"][0] - w["h2o"][0] + (x - 0.2) / EV, gL + w["w6"][1] - w["h2o"][1] + (x - W_STD) / EV), rec("i3_" + c, None if bind[n, s] is None else L - 893.0 + bind[n, s] / EV, None if bind[n, s] is None else L - 893.0,
                  drop={"opt A1": "꼴이 바뀜 (i3_away)"} if bind[n, s] is None else None)]
        R = [dict(r, **kw.get(r["종"], {})) for r in R]
        return [{"schema": "zn_funnel_read/v1", "seal_sha256": k * 64, "species": [r for r in R if ("2r" in r["종"]) == (k == "b")]} for k in "ab"]
    near = lambda x, y: abs(x - y) < 1e-6
    r = read(world(), known, w); T = r["표_eV"]
    chk(near(T["사슬 3 –COO⁻"]["교환_ΔG"], -0.41) and near(T["사슬 1 –COOH"]["교환_ΔG"], 0.10) and near(T["사슬 2 –COO⁻"]["교환_ΔE"], -0.64) and near(T["사슬 2 –COOH"]["I3_결합_E"], -0.14), "값: 거꾸로 만든 교환 ΔG · ΔE · I₃⁻ 결합이 되살아난다 (부호 · 물의 농도 몫)")
    chk(near(T["사슬 3 –COO⁻"]["교환_ΔG_5+1"], -0.41 - 0.01 * EV), "5+1 로 센 값 = 처음 상태를 바꾼 만큼만 다르다")
    D = r["변화_2→3_eV"]
    chk(near(D["교환 ΔG –COOH"], -0.03) and near(D["교환 ΔG –COO⁻"], 0.03) and near(D["그 둘의 차 (–COO⁻ − –COOH)"], 0.06) and r["말"].startswith("사슬 4") and "그 둘의 차" in r["말"] and "교환 ΔG" not in r["말"], "판정: 각자는 문턱 안이어도 둘의 차가 넘으면 사슬 4 를 더한다")
    r = read(world({(3, "h"): 0.05, (3, "m"): -0.43}), known, w)
    chk(r["말"].startswith("사슬 3 으로 굳힌다") and "로만 쓴다" in r["말"] and "수렴했다' 고 쓰지 않는다" in show(r)[-1], "판정: 다섯이 다 문턱 안이면 사슬 3 · '변화가 문턱 안' 으로만")
    chk(read(world({(3, "h"): 0.05, (3, "m"): -0.43}, {(3, "m"): 0.10}), known, w)["말"] == "사슬 4 를 더한다 — 문턱 (0.05 eV) 을 넘은 것: I₃⁻ 결합 –COO⁻", "판정: I₃⁻ 결합만 넘어도 걸린다")
    chk("교환 ΔG –COOH" in read(world({(3, "h"): -0.03, (3, "m"): -0.43}), known, w)["말"], "판정: 음수로 넘어도 걸린다")
    calm = {(3, "h"): 0.05, (3, "m"): -0.43}
    a, b = read(world(calm, {(2, "m"): None, (3, "m"): None}), known, w), read(world(calm, {(3, "m"): None}), known, w)
    chk(a["말"].startswith("사슬 3") and a["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] == "둘 다 안 붙음" and "안 붙음" in "\n".join(show(a)) and "하나만" in b["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] and b["말"].startswith("사슬 4"), "I₃⁻ 가 떨어지면 '안 붙음' — 둘 다면 같은 결과 · 하나만이면 넘은 것")
    # 두 배로 늘린 종
    q = world(calm, zn_paa3rr_m={"고른_것": {"카드": {"훑기_폭_eV": 0.068}}}); r = read(q, known, w)
    chk(r["말"].startswith("아직") and "zn_paa3rr_m (0.068 eV)" in r["말"], "⛔음성: 두 묶음이 0.05 eV 넘게 다른데 시작을 안 늘렸으면 판정하지 않는다")
    base = next(x for x in q[0]["species"] if x["종"] == "zn_paa3rr_m")["답"]
    more = lambda dg, wid: q + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [rec("zn_paa3rr_m", base["E"] + dg / EV, base["G"] + dg / EV, wid)]}]
    r1, r2, r3 = read(more(-0.02, 0.01), known, w), read(more(0.02, 0.01), known, w), read(more(-0.02, 0.07), known, w)
    chk(near(r1["표_eV"]["사슬 3 –COO⁻"]["교환_ΔG"], -0.45) and near(r2["표_eV"]["사슬 3 –COO⁻"]["교환_ΔG"], -0.43) and r1["표_eV"]["사슬 3 –COO⁻"]["폭"]["Zn"] == r2["표_eV"]["사슬 3 –COO⁻"]["폭"]["Zn"] == 0.01 and r1["말"].startswith("사슬 3"), "두 배로 늘린 종: 낮은 G 를 쓰고 폭은 시작이 많은 쪽 것")
    chk(r3["말"].startswith("사슬 3") and "값 옆에 적는다" in "\n".join(show(r3)) and "값 옆에" not in "\n".join(show(r1)), "두 배로도 넓으면 한 번 더 늘리지 않고 폭을 값 옆에 적는다")
    # 안 끝남 · 거부
    late = read(world(paa2r_h={"남은_잡": ["A3 진동"], "답": None}), known, w); txt = "\n".join(show(late))
    chk("표_eV" not in late and late["안_끝난_종"] == ["paa2r_h (zn_step2B)"] and "eV" not in txt and "한꺼번에" in txt, "⛔음성: 한 종이라도 안 끝났으면 값을 하나도 안 찍는다")
    chk(len(read(world()[:1], known, w)["안_끝난_종"]) == 6, "⛔음성: 세트 하나가 빠지면 그 여섯 종을 안 끝난 것으로 적는다")
    chk(refuses(lambda: read([dict(world()[0], seal_sha256="d" * 64)], known, w), "모르는 세트") and refuses(lambda: read(world() + world()[:1], known, w), "시작 수가 같은") and refuses(lambda: read(world(zn_paa1_h={"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (cn5_l1)"}}), known, w), "손으로 본다"),
        "⛔음성: 모르는 세트 · 같은 종이 두 번 · 남은 구조가 없는 종은 거부")
    chk(refuses(lambda: read(world(i3_paa1_m={"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)", "opt A2": "이완이 덜 끝남"}}), known, w), "손으로 본다"), "⛔음성: 떨어진 것과 계산이 안 된 것이 섞이면 '안 붙음' 으로 적지 않는다")
    chk(refuses(lambda: read(world(i3_paa1_m={"답": None}), known, w), "손으로 본다") and refuses(lambda: read(world() + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [rec("zn_pvdf", -1.0, -1.0)]}], known, w), "없는 종"),
        "⛔음성: 까닭 없이 답이 없는 종 · 이 판정에 없는 종은 거부")
    # 진짜 저장소의 것 — 값은 안 본다
    K = sets(); names_ = {n for n, _ in K.values()}
    chk({"zn_step2a_2026_12_24", "zn_step2d_2026_12_28", "zn_step2e_2026_12_28"} <= names_ and set(NEED) == {s for n, k in K.values() if n in ("zn_step2a_2026_12_24", "zn_step2d_2026_12_28") for s in k}, "봉인된 세트 둘 (첫 묶음 · 둘째 묶음) 의 종이 이 판정에 드는 종과 똑같다")
    g = water(); chk(all(a < 0 and b < 0 and abs(a - b) < 0.5 for a, b in g.values()) and g["w6"][0] < g["h2o"][0], "0 단계의 물속 값 셋을 읽는다")
    print(f"  zn_chain selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["read"]); ap.add_argument("files", nargs="+"); ap.add_argument("--json")
    a = ap.parse_args()
    try:
        r = read([json.load(open(f, encoding="utf-8")) for f in a.files])
    except Refuse as x:
        print(f"⛔ {x}"); return 2
    print("\n".join(show(r)))
    if a.json and "표_eV" in r:
        open(a.json, "w", encoding="utf-8").write(json.dumps(dict(r, 입력=[os.path.basename(f) for f in a.files], 정한_것="카드 4 절 '2 단계' · 개정 1 ③ (D-2026-12-24-zn-binder-cluster-amend1)"), ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
