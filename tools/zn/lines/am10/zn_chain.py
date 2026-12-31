#!/usr/bin/env python3
"""zn_chain.py — Zn 배터리 2 단계의 판정: PAA 사슬을 얼마나 길게 잡아야 하나 (카드 4 절 '2 단계' · 개정 1 ③ · 읽는 법은 개정 10). 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_chain.py read <zn_funnel.py read · zn_again.py read 가 쓴 JSON …> --shortlist <shortlist_check.py 의 JSON> [--json F]
  python3 tools/zn/zn_chain.py keep <같은 JSON …> --work <풀어 둔 작업 폴더 …> --to <새 폴더>     종마다 고른 구조 (이완이 끝난 것) 를 한곳에 모은다
      [--reading <확정 기록>]   그 기록이 고른 것 (세트 · 이름표 · 잡 · E · G) 과 하나라도 다르면 멈춘다. INDEX.json 에 그 기록의 지문을 적는다
      [--only <종 …>]   이 종들만 — 다 끝났고 훑기 폭의 규칙까지 채운 종이면 다른 종을 기다리지 않는다 (값은 안 찍는다)
  python3 tools/zn/zn_chain.py --selftest

내는 것 (사슬 1 · 2 · 3 · 라세모 하나 · –COOH 와 –COO⁻ 따로)
  교환 ΔG = G([Zn(H₂O)₅L]) + G(H₂O) − G([Zn(H₂O)₆]²⁺) − G(L) + 0.103 eV (나온 물의 농도 몫) · 음수 = 물보다 토막 쪽이 좋다. 물 다섯 + 둘째 껍질 하나를 처음 상태로 센 값을 나란히.
  I₃⁻ 결합 E = E(토막 · I₃⁻) − E(토막) − E(I₃⁻) · 음수 = 붙는다.
판정 (결과 전에 정한 것 · 개정 10 이 그대로 두었다): 사슬 2 → 3 의 변화가 다섯 (교환 ΔG 둘 · 그 둘의 차 · I₃⁻ 결합 둘) 다 0.05 eV 안이면 사슬 3 으로 굳힌다. 하나라도 넘으면 사슬 4 를 더한다.
  · 사슬 4 의 세트까지 주면 3 → 4 의 다섯으로 판정한다. 다 안이면 사슬 3 이고, 하나라도 넘으면 사슬 5 로 가지 않고 사용자에게 묻는다. 사슬 4 의 종이 하나라도 들어 있으면 여섯이 다 끝나야 한다.
  · I₃⁻ 가 떨어져 나간 종은 결합 칸이 '안 붙음' 이다. 두 길이에서 다 떨어지면 그 줄은 세지 않고 (견준 것의 수를 함께 적는다), 한 길이에서만 떨어지면 넘은 것으로 센다.
  · '떨어졌다' 는 이완한 것이 하나도 빠짐없이 떨어졌을 때만이다. 끝을 모르는 구조가 하나라도 있으면 보류다 (zn_rules.py 의 fates · fell).
읽는 법 (개정 10 · 값을 보기 전에 정했다 · 수와 폭의 셈은 zn_rules.py)
  · 있어야 할 세트와 종이 하나라도 없거나, 덜 끝났거나, 폭을 못 쟀거나, 폭이 0.05 eV 를 넘는데 시작을 안 늘렸으면 **까닭만** 낸다. 값의 표도 파일도 내지 않는다 (규칙 1).
  · 그때 --json 의 폴더에 같은 세트를 쓴 앞의 확정 기록이 있으면 못 쓰게 바꾼다 (규칙 2). 확정 기록에는 세트의 봉인 · 받은 판독의 지문 · 규칙의 판이 적힌다.
  · 훑기 폭 = 두 고르기에서 이완한 것을 다 모은 묶음 A 와 B 의 최저 G 의 차 (규칙 6). 한 종이 세트 둘에 있으면 (두 배로 늘렸거나 다시 찾은 것) 두 세트를 합쳐 가장 낮은 G 를 쓰고, 폭은 시작이 많은 세트 안에서 잰다.
  · G 가 똑같은 구조가 여럿이면 G · E · 이름의 차례로 고르고, 어느 것을 골라도 판정이 같을 때만 판정한다 (규칙 8).
  · 고른 구조를 다른 묶음 · 다른 고르기의 최저로 바꿔도 판정이 같은지를 따로 적는다. 민감해도 더 돌리지 않는다 (규칙 10).
  · '더 낮은 꼴이 남아 있을 수 있다' 는 표지는 종마다 붙어 표까지 따라간다 (규칙 8 · 22): 다시 찾은 종의 점수 확인 (개정 7 의 ⑤) 이나, 앞선 절반만 DFT 로 봤으면 놓쳤을 양이 0.05 eV 를 넘는 종.

keep 은 5 단계 (ESP) · 6 단계 (요오드종) 와 페이지의 그림이 같은 구조를 쓰게 하려고 둔다. 에너지는 옮기지 않고 (판독 JSON 이 정본), 어느 세트 · 어느 잡의 구조인지와 그 출력의 지문만 INDEX.json 에 적는다.

⛔ 이 도구가 못 하는 것
  · '사슬 길이에 수렴했다' 고 말하지 않는다 — 사슬 4 를 안 냈으면 '사슬 2 → 3 의 변화가 문턱 안이다' 까지다.
  · –COO⁻ 와 –COOH 의 순서를 문장으로 쓰지 않는다. 3 단계에서 Zn 반지름 · 범함수 · 배열 둘을 확인한 뒤의 일이다 (개정 1 ⑤ ⑥).
  · 절대값을 문헌 값과 한 축에 놓지 않는다.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_rules as Q                                                      # noqa: E402  (개정 10 의 규칙 · 표준 라이브러리만)
from zn_rules import Refuse                                               # noqa: E402
REPO = os.path.dirname(os.path.dirname(HERE))
RAW0 = os.path.join(REPO, "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542")
EV, W_STD, LIMIT = Q.EV, 0.1031, Q.LIMIT                                  # Eh → eV · 물 55.34 M (RT ln 55.34 · 카드 2 절 '표준 상태') · 문턱 0.05 eV (카드 4 절 · 개정 1 ③)
CHAIN = {1: "paa1", 2: "paa2r", 3: "paa3rr"}
STATE = {"h": "–COOH", "m": "–COO⁻"}
TWICE = 240                                                                # I₃⁻ 종의 시작이 난수 120 + 씨앗 120 이면 '한 번 두 배' 를 벌써 한 것이다 (개정 7 ④ — 폭이 넓어도 더 늘리지 않고 값 옆에 적는다)
FOUR = {4: "paa4rrr"}                                                     # 2 → 3 이 문턱을 넘었을 때만 더하는 사슬
NEED, MORE = ([f"{p}{c}_{s}" for c in cs.values() for s in STATE for p in ("", "zn_", "i3_")] for cs in (CHAIN, FOUR)); NEED.insert(0, "i3")
GAP = "그 둘의 차 (–COO⁻ − –COOH)"
KIND = "2 단계 — 사슬 길이"


def sets():
    """봉인 지문 → (세트 이름, {종: 묶음마다 시작 수})."""
    out, d = {}, os.path.join(REPO, "db/inputs")
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n, "SHA256SUMS")
        if n.startswith("zn_step2") and os.path.exists(p) and os.path.exists(os.path.join(d, n, "FUNNEL.json")):
            if Q.SEALS.get(n, h := hashlib.sha256(open(p, "rb").read()).hexdigest()) != h:
                raise Refuse(f"{n}: 저장소의 세트가 박아 둔 봉인과 다르다 (zn_rules.py 의 SEALS)")
            out[h] = (n, {s["name"]: s["K"] for s in json.load(open(os.path.join(d, n, "FUNNEL.json"), encoding="utf-8"))["species"]})
    return out


def away(why):
    """버린 까닭이 'I₃⁻ 가 떠났다' 인가."""
    return why.startswith("꼴이 바뀜") and "i3_away" in why


def one(r, name, K, seal):
    """종 하나의 판독 → {'값들' [(G, E, 세트, 이름표, 잡)], '폭', '바꿔_본_것', …}. 수가 아니거나 · 까닭 없이 비었거나 · 요약이 구조마다의 값과 안 맞으면 거부."""
    n, a, v = r["종"], r.get("답"), r.get("값")
    if a and (not Q.real(a["E"]) or not Q.real(a["G"]) and (n != "i3" or a["G"] is not None)):
        raise Q.Hold(f"{n}: 답의 에너지가 수가 아니다 — 손으로 본다")
    if a and (not isinstance(v, dict) or a["이름표"] not in v):
        raise Refuse(f"{n}: 구조마다의 값이 없는 판독이다 — 개정 10 의 zn_funnel.py 로 다시 읽는다")
    if any(not Q.real(x["E"]) or not Q.real(x["G"]) and (n != "i3" or x["G"] is not None) for x in (v or {}).values()):
        raise Q.Hold(f"{n}: 구조의 에너지가 수가 아니다 — 손으로 본다")
    gone, count = n.startswith("i3_") and Q.fell(r, away), Q.census(r, away)
    if not a and not gone:
        raise Q.Hold(f"{n}: 남은 구조가 없다 ({'; '.join(list((r.get('버린_것') or {}).values())[:2]) or '까닭 없음'}) — 손으로 본다")
    g = lambda x: x["G"] if x["G"] is not None else 0.0
    if a and (g(a), a["E"], a["이름표"]) != (top := min((g(x), x["E"], k) for k, x in v.items())):
        raise Q.Hold(f"{n}: 적힌 답 {a['이름표']} 이 구조마다의 값에서 가장 낮은 것 ({top[2]}) 이 아니다 — 손으로 본다")
    return {"값들": [(g(x), x["E"], name, k, x["잡"]) for k, x in (v or {}).items()], "폭": Q.spread(r), "바꿔_본_것": Q.ways(r) if a and n != "i3" else [], "K": K, "세트": name, "봉인": seal, "떨어짐": gone, "수": count}


def merge(docs, known, need=None):
    """판독 JSON 들 → {종: {'E', 'G', '폭', 'K', '세트', '떨어짐', …}} · 모자란 것의 목록. need = {세트: 'all' | [종]} (기본 = 개정 10 의 목록)."""
    got, todo, need, seen, more = {}, [], Q.CHAIN_SETS if need is None else need, set(), {}
    for d in docs:
        if d.get("schema") != "zn_funnel_read/v1" or d.get("seal_sha256") not in known:
            raise Refuse("zn_funnel.py read 가 쓴 JSON 이 아니거나 모르는 세트다")
        name, K = known[d["seal_sha256"]]
        if name not in need and (other := more.setdefault(Q.four(name, K), name)) != name:      # 기본 넷이 아니면 사슬 4 의 세트라야 한다 (이름 · 종 · 시작 수)
            raise Refuse(f"사슬 4 의 같은 세트가 둘 들어 있다 ({other} · {name})")
        for r in d["species"]:
            n = r["종"]
            if n not in NEED + MORE:
                raise Refuse(f"{name}: 이 판정에 없는 종 {n}")
            if (name, n) in seen:
                raise Refuse(f"{n}: 같은 세트의 판독이 두 번 들어 있다 ({name})")
            seen.add((name, n))
            if r["남은_잡"]:
                todo.append(f"{n} ({name})" + "".join(f" · {j}: {x}" for j, x in (r.get("못_읽은_것") or {}).items())); continue
            got.setdefault(n, []).append(one(r, name, K[n], d["seal_sha256"]))
    allK = {name: K for name, K in known.values()}
    want = [(s, n) for s, q in need.items() for n in (allK.get(s) or {None: 0} if q == "all" else q)]
    todo += [f"{n or '모든 종'} ({s} 의 판독 없음)" for s, n in want if (s, n) not in seen]
    todo += [f"{n} (판독 없음)" for n in NEED + MORE * any(n in MORE for _, n in seen) if not any(n == x for _, x in seen) and not any(x.startswith(n + " (") for x in todo)]      # 사슬 4 는 하나라도 들어오면 여섯이 다 있어야 한다
    return {n: join(n, q) for n, q in got.items()}, todo


def join(n, q):
    """한 종의 판독 하나나 둘 (두 배로 늘렸거나 다시 찾은 것) → 답 하나. 가장 낮은 G 는 합쳐서, 폭과 바꿔 볼 것은 시작이 많은 세트에서."""
    if len({x["K"] for x in q}) != len(q):
        raise Refuse(f"{n}: 시작 수가 같은 세트 둘에 있다 ({' · '.join(x['세트'] for x in q)})")
    many, rows = max(q, key=lambda x: x["K"]), [y for x in q for y in x["값들"]]; pick, same = Q.lowest([(g, e, f"{s} {k}", s, k, j) for g, e, s, k, j in rows]) if rows else (None, [])
    out = {"E": pick and pick[1], "G": pick and (None if n == "i3" else pick[0]), "폭": many["폭"], "K": many["K"], "세트": " + ".join(x["세트"] for x in q), "폭의_세트": many["세트"], "떨어짐": not rows, "수": {k: sum(x["수"][k] for x in q) for k in many["수"]},
           "세트마다의_폭": {x["세트"]: x["폭"] for x in q}, "같은_줄": [{"세트": s, "이름표": k, "잡": j, "E": e, "G": None if n == "i3" else g} for g, e, _, s, k, j in same], "고른_세트": pick and pick[3], "이름표": pick and pick[4], "잡": pick and pick[5], "봉인": pick and next(x["봉인"] for x in q if x["세트"] == pick[3]),
           "같은_값": [(g, e) for g, e, *_ in same], "바꿔_본_것": [(g, e) for g, e, _ in many["바꿔_본_것"]] + ([(pick[0], pick[1])] if pick else [])}
    return {**out, "두배": True} if len(q) > 1 or n.startswith("i3_") and many["K"] >= TWICE else out


def unmeasured(v):
    """훑기 폭을 못 잰 종 — 한 묶음에 남은 구조가 없다. 시작이 하나인 i3 와 다 떨어져 나간 I₃⁻ 종은 재는 것이 아니다."""
    return [n for n, x in v.items() if x["폭"] is None and n != "i3" and not x["떨어짐"]]


def settled(v, todo, names):
    """이 종들의 답이 굳었나 → 안 굳은 까닭의 목록. 다 끝났고, 훑기 폭을 쟀고, 0.05 eV 를 넘는 종은 두 배로 늘린 세트까지 들어 있어야 한다."""
    return [t for t in todo if t.split(" (")[0] in names] + [f"{n} (훑기 폭을 못 쟀다)" for n in unmeasured(v) if n in names] + [f"{n} (훑기 폭이 넓은데 두 배 세트가 없다)" for n in names if n in v and v[n]["폭"] is not None and v[n]["폭"] > LIMIT and not v[n].get("두배")]


def water(raw=RAW0):
    """0 단계의 물속 값 → {'h2o', 'w6', 'w5w1'}: (E, G)."""
    f = lambda j: json.load(open(os.path.join(raw, j, "receipt.json"), encoding="utf-8"))["summary"]
    return {k: (f(j)["E"], f(j)["G"]) for k, j in (("h2o", "h2o_r2_smd"), ("w6", "zn_w6_r2_smd"), ("w5w1", "zn_w5_w1_r2_smd"))}


def table(v, w):
    """사슬 · 상태마다의 값 (eV)."""
    out = {}
    if not all(Q.real(y) for x in w.values() for y in x):
        raise Q.Hold("0 단계의 물 · [Zn(H₂O)₆]²⁺ 의 값이 수가 아니다 — 손으로 본다")
    for n, c in {**CHAIN, **{k: x for k, x in FOUR.items() if x + "_h" in v}}.items():
        for s in STATE:
            L, Z, X = v[f"{c}_{s}"], v[f"zn_{c}_{s}"], v[f"i3_{c}_{s}"]
            dG = (Z["G"] + w["h2o"][1] - w["w6"][1] - L["G"]) * EV + W_STD
            out[n, s] = {"교환_ΔE": (Z["E"] + w["h2o"][0] - w["w6"][0] - L["E"]) * EV, "교환_ΔG": dG, "교환_ΔG_5+1": dG - (w["w5w1"][1] - w["w6"][1]) * EV,
                         "I3_결합_E": None if X["떨어짐"] else (X["E"] - L["E"] - v["i3"]["E"]) * EV, "폭": {"토막": L["폭"], "Zn": Z["폭"], "I3": X["폭"]}}
    return out


def change(t, a, b):
    """사슬 a → b 의 변화 다섯."""
    d = {f"교환 ΔG {STATE[s]}": t[b, s]["교환_ΔG"] - t[a, s]["교환_ΔG"] for s in STATE}
    d[GAP] = d["교환 ΔG –COO⁻"] - d["교환 ΔG –COOH"]
    for s in STATE:
        x, y = t[a, s]["I3_결합_E"], t[b, s]["I3_결합_E"]
        d[f"I₃⁻ 결합 {STATE[s]}"] = "둘 다 안 붙음" if x is y is None else "하나만 붙음" if None in (x, y) else y - x
    return d


def beyond(d):
    """문턱을 넘은 줄 — 한 길이에서만 붙은 것도 넘은 것이다."""
    return [k for k, x in d.items() if x == "하나만 붙음" or not isinstance(x, str) and abs(x) > LIMIT]


def skipped(d):
    """두 길이에서 다 떨어져 견주지 못한 줄."""
    return [k for k, x in d.items() if x == "둘 다 안 붙음"]


def verdict(t):
    """→ (말, 그 판정에 쓴 변화의 줄). 사슬 4 의 값이 있으면 3 → 4, 없으면 2 → 3."""
    a = 3 if (4, "h") in t else 2; d = change(t, a, a + 1); over = beyond(d)
    if not over:
        out = skipped(d); return f"사슬 3 으로 굳힌다 — '사슬 {a} → {a + 1} 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다" + (f" (견준 것 {len(d) - len(out)} · 두 길이에서 다 떨어져 견주지 못한 것: {' · '.join(out)})" if out else ""), d
    return ("사슬 4 를 더한다" if a == 2 else "사용자에게 묻는다 — 사슬 4 로도 굳지 않는다 (사슬 5 로 가지 않는다)") + " — 문턱 (0.05 eV) 을 넘은 것: " + " · ".join(over), d


def swing(v, a, key):
    """고른 구조를 key ('바꿔_본_것' · '같은_값') 의 다른 것으로 바꿔 가며 다섯 수를 다시 셈한다 → ({줄: (가장 낮은, 가장 높은)}, 언제나 다 안인가, 다 안일 때가 있나).
    다섯 수는 종의 E · G 를 더하고 뺀 것이라 종마다 따로 바꿔 보면 다 본 것이다. 한 상태의 교환과 I₃⁻ 결합은 맨 토막을 같이 쓰므로 맨 토막을 고정하고 함께 본다."""
    A, B = ({**CHAIN, **FOUR}[n] for n in (a, a + 1)); R, always, some, X = {}, True, True, {}
    for s in STATE:
        L0, L1, Z0, Z1 = (v[f"{p}{c}_{s}"][key] for p, c in (("", A), ("", B), ("zn_", A), ("zn_", B))); I0, I1 = v[f"i3_{A}_{s}"], v[f"i3_{B}_{s}"]; one_side = I0["떨어짐"] != I1["떨어짐"]; both = I0["떨어짐"] and I1["떨어짐"]
        xs, ys, fit = [], [], []
        for l0 in L0:
            for l1 in L1:
                x = [((z1[0] - l1[0]) - (z0[0] - l0[0])) * EV for z0 in Z0 for z1 in Z1]; y = [] if both or one_side else [((i1[1] - l1[1]) - (i0[1] - l0[1])) * EV for i0 in I0[key] for i1 in I1[key]]
                xs += x; ys += y; fit += [q for q in x if abs(q) <= LIMIT] if both or any(abs(q) <= LIMIT for q in y) else []
        X[s] = (xs, fit); R[f"교환 ΔG {STATE[s]}"] = (min(xs), max(xs)); R[f"I₃⁻ 결합 {STATE[s]}"] = (min(ys), max(ys)) if ys else None
        always &= not one_side and all(abs(q) <= LIMIT for q in xs + ys); some &= bool(fit)
    (xh, fh), (xm, fm) = X["h"], X["m"]; R[GAP] = (min(xm) - max(xh), max(xm) - min(xh)); always &= all(abs(q) <= LIMIT for q in R[GAP]); some = some and any(abs(p - q) <= LIMIT for p in fh for q in fm)
    return {k: R[k] for k in (f"교환 ΔG {STATE['h']}", f"교환 ΔG {STATE['m']}", GAP, f"I₃⁻ 결합 {STATE['h']}", f"I₃⁻ 결합 {STATE['m']}")}, always, some


def flags(v, docs, known, short):
    """{종: 까닭} — '더 낮은 꼴이 남아 있을 수 있다' 를 붙일 종. 한 종이 세트 둘에 있으면 시작이 많은 세트에서 본다."""
    if (short or {}).get("schema") != "zn_shortlist/v1" or (short.get("앞선_절반"), short.get("문턱_eV")) != (Q.HALF, LIMIT):
        raise Refuse("--shortlist 가 shortlist_check.py 의 JSON 이 아니거나 다른 기준으로 센 것이다")
    half = {(s, r["종"]): r for s, q in short["세트"].items() for r in q}; score = {(known[d["seal_sha256"]][0], n): x for d in docs for n, x in (d.get("점수의_확인") or {}).items()}; out = {}
    for n, x in v.items():
        if n == "i3" or x["떨어짐"]:
            continue
        k, why = (x["폭의_세트"], n), []
        if k not in half:
            raise Q.Hold(f"{n}: --shortlist 에 {k[0]} 의 이 종이 없다")
        if Q.lower(half[k], f"{n} ({k[0]} · --shortlist)"):
            why.append("앞선 절반만 봤으면 " + ("값이 없었을 것이다" if half[k]["합쳐서"] is None else f"{half[k]['합쳐서']:.3f} eV 를 놓쳤을 것이다"))
        if k in score and score[k]["말"] == Q.LOWER:
            why.append("값싼 점수가 DFT 의 최저를 열둘 안에 못 넣었다")
        if why:
            out[n] = " · ".join(why)
    return out


def read(docs, known=None, w=None, short=None, need=None):
    """→ 판독. 말할 수 없으면 {'말': '아직 — …', '까닭': [...]} 뿐이다 (값이 없다)."""
    known = known or sets(); hold = lambda say, why: {"말": "아직 — " + say, "까닭": why}
    try:
        v, todo = merge(docs, known, need)
        if todo:
            return hold(f"모자란 것 {len(todo)} 개", todo)
        if blind := unmeasured(v):
            return hold("훑기 폭을 못 잰 종이 있다 (한 묶음에 남은 구조가 없다 · 손으로 본다)", blind)
        if wide := [f"{n} ({x['폭']:.3f} eV)" for n, x in v.items() if x["폭"] is not None and x["폭"] > LIMIT and not x.get("두배")]:
            return hold("시작을 두 배로 늘릴 종이 있다", wide)
        mark = flags(v, docs, known, short); t = table(v, w or water())
    except Q.Hold as x:
        return hold("손으로 본다", [str(x)])
    a = 3 if (4, "h") in t else 2; say, d = verdict(t); _, always, some = swing(v, a, "같은_값")
    if not always and some:
        return hold("G 가 똑같은 구조가 여럿인데 어느 것을 고르느냐에 따라 말이 바뀐다", [f"{n} ({len(x['같은_값'])} 개)" for n, x in v.items() if len(x["같은_값"]) > 1])
    R, always, some = swing(v, a, "바꿔_본_것"); fixed = always if not beyond(d) else not some
    return {"schema": "zn_chain_read/v2", "말": say, "고르기": {"말": "고르기를 바꿔도 같다" if fixed else "고르기에 민감하다", "뜻": "고른 구조를 다른 묶음 · 다른 고르기의 최저로 바꿔 다섯 수를 다시 셈했을 때 판정이 그대로인가 (판정은 바꾸지 않고 더 돌리지도 않는다)", "다섯_수의_범위_eV": R},
            "변화_2→3_eV": change(t, 2, 3), **({"변화_3→4_eV": d} if a == 3 else {}), "표_eV": {f"사슬 {n} {STATE[s]}": x for (n, s), x in t.items()}, "견주지_못한_줄": skipped(d), "표지": {Q.LOWER: mark},
            "고른_구조": {n: {**{k: x[k] for k in ("고른_세트", "봉인", "이름표", "잡", "E", "G", "폭의_세트")}, "폭_eV": x["폭"], **({"G_가_똑같은_것": x["같은_줄"]} if len(x["같은_줄"]) > 1 else {})} for n, x in v.items() if not x["떨어짐"]}, "센_수": {n: x["수"] for n, x in v.items() if n.startswith("i3_")},
            "두_배로_늘린_종": {n: {"폭_eV": x["폭"], "세트": x["세트"], "폭의_세트": x["폭의_세트"], "세트마다의_폭_eV": x["세트마다의_폭"]} for n, x in v.items() if x.get("두배")}}


def whole(f, r):
    """그 잡의 출력과 끝 구조가 영수증 r 의 것인가 — 출력은 올릴 때 이름을 가린 사본이면 원본 지문이 영수증과 같고 사본의 지문이 목록과 같아야 한다. 끝 구조는 (이름이 없으니) 언제나 영수증의 지문과 같아야 한다."""
    w, j = os.path.split(os.path.dirname(f)); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest(); want = r.get("out_sha256")
    raw, up = ({ln[66:]: ln[:64] for ln in open(p, encoding="utf-8").read().splitlines()} if os.path.exists(p) else {} for p in (os.path.join(w, k) for k in ("RAW_SHA256SUMS", "SHA256SUMS")))
    if not want or r.get("final_xyz_sha256") != sha(f + "_final.xyz") or up and any(up.get(f"{j}/{j}{e}") != sha(f + e) for e in (".out", "_final.xyz")):
        return False
    return sha(f + ".out") == want or raw.get(f"{j}/{j}.out") == want


def run_seal(w):
    """이 작업 폴더가 돌린 세트의 봉인 (러너의 기록). 앞 세트에서 끝난 잡을 옮겨 담은 폴더에는 영수증의 봉인이 앞 세트의 것인 잡이 섞여 있어서, 폴더가 어느 세트의 것인지는 영수증이 아니라 여기서 본다."""
    p = os.path.join(w, "RUNNER.json")
    return json.load(open(p, encoding="utf-8")).get("seal") if os.path.exists(p) else None


def keep(docs, works, dest, known=None, funnel=None, begin=None, only=None, need=None, said=None):
    """종마다 답으로 고른 구조 → <dest>/<종>.xyz + INDEX.json. 답이 다 굳은 뒤에만 · 두 배로 늘린 종은 G 가 낮은 쪽 · 출력이나 구조의 지문이 영수증과 다르면 멈춘다. said = (확정 기록의 이름, 지문, 내용) 이면 그 기록이 고른 것과 같아야 한다.
    앞 세트에서 옮겨 온 잡은 두 세트의 시작 구조가 글자까지 같을 때만 받고, 어느 세트에서 돌았는지를 적는다. only = 이 종들만 (답이 굳었으면 나머지를 기다리지 않는다)."""
    known = known or sets()
    v, todo = merge(docs, known, need)
    if only and set(only) - set(NEED + MORE):
        raise Refuse(f"이 판정에 없는 종: {' '.join(sorted(set(only) - set(NEED + MORE)))}")
    todo = settled(v, todo, only or [*v, *(x.split(" (")[0] for x in todo)]); v = {n: v[n] for n in only if n in v} if only else v
    if todo:
        raise Refuse(f"안 끝난 종이 {len(todo)} 개다 — {todo[0]}")
    if said and (odd := [n for n in (only or [x for x in set(v) | set(said[2]["고른_구조"]) if not v.get(x, {}).get("떨어짐") or x in said[2]["고른_구조"]]) if n not in v or [v[n][k] for k in ("고른_세트", "봉인", "이름표", "잡", "E", "G")] != [(said[2]["고른_구조"].get(n) or {}).get(k) for k in ("고른_세트", "봉인", "이름표", "잡", "E", "G")]]):
        raise Refuse(f"{said[0]} 이 고른 것과 다르다: {' '.join(sorted(odd)[:4])}")
    if os.path.exists(dest):
        raise Refuse(f"{dest} 가 이미 있다 — 새 폴더에 쓴다")
    funnel = funnel or (lambda name: {s["name"]: s for s in json.load(open(os.path.join(REPO, "db/inputs", name, "FUNNEL.json"), encoding="utf-8"))["species"]})
    begin = begin or (lambda name, n, tag: open(os.path.join(REPO, "db/inputs", name, "starts", f"{n}__{tag}.xyz"), "rb").read())
    out, idx, sha = {}, {}, lambda b: hashlib.sha256(b).hexdigest()
    for n, x in v.items():
        if x["떨어짐"]:
            idx[n] = {"없음": "I₃⁻ 가 붙어 있지 않았다", "센_수": x["수"]}; continue
        job, src = f"{n}__{x['이름표']}_{'po' if x['잡'] == 'pf' else 'opt'}", []
        for w in works:
            f = os.path.join(w, job, "receipt.json")
            if os.path.exists(f) and run_seal(w) == x["봉인"]:
                src.append((os.path.join(w, job, job), json.load(open(f, encoding="utf-8"))))
        if len(src) != 1:
            raise Refuse(f"{job}: 이 잡의 폴더가 {len(src)} 개다 (하나여야 한다)")
        (f, r), name = src[0], known[x["봉인"]][0]; ran = known.get(r.get("seal_sha256"), ("",))[0]
        if ran != name and (not ran or begin(ran, n, x["이름표"]) != begin(name, n, x["이름표"])):
            raise Refuse(f"{job}: 다른 세트에서 돈 잡인데 {'시작 구조가 이 세트의 것과 다르다' if ran else '모르는 세트다'}")
        if r.get("state") != "done" or not os.path.exists(f + "_final.xyz") or not whole(f, r):
            raise Refuse(f"{job}: 끝난 잡이 아니거나 출력 · 구조가 영수증이나 올린 지문과 다르다")
        L = open(f + "_final.xyz", encoding="utf-8").read().split("\n"); k = int(L[0]); s = funnel(name)[n]
        body = "\n".join([str(k), f"{n} {job} {name} ORCA 6.1.1 r2SCAN-3c {s['env']}"] + [ln.rstrip() for ln in L[2:2 + k]]) + "\n"
        if len([ln for ln in L[2:2 + k] if len(ln.split()) == 4]) != k:
            raise Refuse(f"{job}: 구조 파일의 줄 수가 모자란다")
        out[n] = body; idx[n] = {"파일": n + ".xyz", "세트": name, "이름표": x["이름표"], "잡": job, "전하": s["q"], "용매": s["env"], "출력_sha256": r["out_sha256"], "파일_sha256": sha(body.encode()), **({"돌린_세트": ran} if ran != name else {})}
    os.makedirs(dest)
    for n, b in out.items():
        open(os.path.join(dest, n + ".xyz"), "w", encoding="utf-8").write(b)
    open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8").write(json.dumps({"schema": "zn_relaxed/v1", "_설명": "종마다 자유 에너지가 가장 낮은 구조 (이완이 끝난 것). 에너지는 여기 없다 — 판독 JSON 이 정본이다.", "_도구": "tools/zn/zn_chain.py keep", **({"판독": {"파일": said[0], "sha256": said[1]}} if said else {}), **({"일부": "사슬 길이의 판정 전에 이 종들만 모았다"} if only else {}), "종": idx}, ensure_ascii=False, indent=1) + "\n")
    return idx


def bound(kept, d, names=None):
    """고른 구조의 폴더 kept 가 확정 기록 d 의 것인가 → 그 INDEX.json 의 '종'. 세트 · 이름표 · 잡이 기록이 고른 것과 같고, 파일의 지문이 INDEX 와 같아야 한다. names = 볼 종 (없으면 다)."""
    ix = json.load(open(os.path.join(kept, "INDEX.json"), encoding="utf-8"))["종"]; want = d.get("고른_구조") or {}
    for n in names or sorted(set(ix) | set(want)):
        x, w = ix.get(n) or {}, want.get(n)
        if w is None and "없음" in x:
            continue
        if w is None or (x.get("세트"), x.get("이름표"), x.get("잡")) != (w["고른_세트"], w["이름표"], f"{n}__{w['이름표']}_{'po' if w['잡'] == 'pf' else 'opt'}"):
            raise Refuse(f"{n}: 모아 둔 구조가 판독이 고른 것이 아니다")
        if hashlib.sha256(open(os.path.join(kept, x["파일"]), "rb").read()).hexdigest() != x["파일_sha256"]:
            raise Refuse(f"{n}: 구조 파일이 INDEX.json 의 지문과 다르다")
    return ix


def show(r):
    if "표_eV" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["까닭"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: " 안 붙음" if x is None else f"{x:+8.3f}"; low = r["표지"][Q.LOWER]; C = {**CHAIN, **FOUR}
    star = lambda k: "  ⚑" + " · ".join(p for p, q in (("토막", ""), ("Zn", "zn_"), ("I₃⁻", "i3_")) if f"{q}{C[int(k.split()[1])]}_{next(s for s in STATE if STATE[s] == k.split()[2])}" in low)
    L = ["사슬 · 상태            교환 ΔE   교환 ΔG   (5+1 로)   I₃⁻ 결합   훑기 폭 (토막 · Zn · I₃⁻)   [eV]"]
    L += [f"  {k:<16s} " + "  ".join(f(x[c]) for c in ("교환_ΔE", "교환_ΔG", "교환_ΔG_5+1", "I3_결합_E")) + "    " + " · ".join("—" if y is None else f"{y:.3f}" for y in x["폭"].values()) + (star(k) if star(k) != "  ⚑" else "") for k, x in r["표_eV"].items()]
    for j in ("2 → 3", "3 → 4"):
        if (d := r.get(f"변화_{j.replace(' ', '')}_eV")) is not None:
            R = r["고르기"]["다섯_수의_범위_eV"] if j == ("3 → 4" if "변화_3→4_eV" in r else "2 → 3") else {}
            L += [f"사슬 {j} 의 변화" + ("  (고르기를 바꿨을 때의 범위)" if R else "")] + [f"  {k:<26s} " + (x if isinstance(x, str) else f"{x:+.3f}") + (f"   ({R[k][0]:+.3f} … {R[k][1]:+.3f})" if R.get(k) else "") for k, x in d.items()]
    return L + [f"  ⚑ {Q.LOWER} — {n}: {x}" for n, x in low.items()] + [f"  {n}: I₃⁻ 가 붙은 것이 없다 — " + Q.told(x) for n, x in r["센_수"].items() if not x["남은_것"]] + \
        [f"  ⚠ 두 배로 늘린 {n}: 두 묶음의 최저 차 " + ("를 못 쟀다" if x["폭_eV"] is None else f"{x['폭_eV']:.3f} eV" + (" — 아직 문턱을 넘는다 · 값 옆에 적는다" if x["폭_eV"] > LIMIT else "")) for n, x in r["두_배로_늘린_종"].items()] + \
        ["→ " + r["말"], "→ " + r["고르기"]["말"], "  ⛔ '수렴했다' 고 쓰지 않는다 · –COO⁻ 와 –COOH 의 순서는 3 단계의 확인 뒤에만 문장으로 쓴다"]


def selftest():
    import itertools
    import random
    import shutil
    import subprocess
    import tempfile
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
    w = {"h2o": (-76.0, -76.0), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}; A = "away"
    KN = {"zn_step2A": [n for n in NEED if "2r" not in n], "zn_step2B": [n for n in NEED if "2r" in n], "zn_step2E": ["zn_paa3rr_m"], "zn_step2F": ["i3_paa2r_h", "i3_paa2r_m", "i3_paa3rr_h", "i3_paa3rr_m"], "zn_step2g_2026_12_31": [n for n in MORE if n[:3] != "i3_"], "zn_step2h_2099_01_03": [n for n in MORE if n[:3] == "i3_"]}
    LET = dict(zip(KN, "ABEFGH")); SEAL = {s: c * 64 for s, c in zip(KN, "abefgh")}; known = {SEAL[s]: (s, {n: 1 if n == "i3" else {"E": 960, "F": 240, "H": 240}.get(LET[s], 480 if n.startswith("zn_") else 120) for n in q}) for s, q in KN.items()}
    need = {s: q if LET[s] in "EF" else "all" for s, q in KN.items() if LET[s] not in "GH"}; short = {"schema": "zn_shortlist/v1", "앞선_절반": 12, "문턱_eV": 0.05, "세트": {s: [{"종": n, "합쳐서": 0.0, "표시": ""} for n in q if n != "i3"] for s, q in KN.items()}}

    def rec(n, e, g, wid=0.01, left=(), drop=None, also=(), raw=None):
        """종 하나의 판독 — 묶음 A 의 최저 (A1) 가 E e · G g (Eh) 이고 묶음 B 의 최저 (B1) 는 wid eV 위다. also = [(이름표, E 몇 eV 위, G 몇 eV 위)] 는 카드 고르기에만 더 든 구조. drop = {버린 잡: 까닭} 이면 남은 것이 없다."""
        if n == "i3":
            r = {"종": n, "고른_것": {}, "버린_것": {}, "답": {"이름표": "R1", "E": e, "G": None}, "값": {"R1": {"잡": "opt", "E": e, "G": None}}, "남은_잡": []}
        elif left:
            r = {"종": n, "고른_것": {}, "버린_것": {}, "남은_잡": list(left)}
        else:
            v = {} if drop else {"A1": {"잡": "fq", "E": e, "G": g}, **({} if wid is None else {"B1": {"잡": "fq", "E": e + wid / EV, "G": g + wid / EV}}), **{k: {"잡": "fq", "E": e + x / EV, "G": g + y / EV} for k, x, y in also}}
            seen = sorted({k.split()[-1] for k in drop} if drop else v); kept = {k: k for k in [*v, *(k.split()[-1] for k in drop or {} if k[:3] != "opt")]}; L = {q: {b: [k for k in seen if k[0] == b and (q == "카드" or k in ("A1", "B1") or drop)] for b in "AB"} for q in ("줄임", "카드")}
            low = {q: {b: min((v[k]["G"] for k in L[q][b] if k in v), default=None) for b in "AB"} for q in L}; k = min(v, key=lambda x: (v[x]["G"], v[x]["E"], x)) if v else None
            r = {"종": n, "고른_것": {q: {"이완": L[q], "진동": {b: [k_ for k_ in L[q][b] if k_ in kept] for b in "AB"}, "묶음의_최저_G": low[q], "훑기_폭_eV": None if None in low[q].values() else abs(low[q]["A"] - low[q]["B"]) * EV} for q in L}, "버린_것": drop or {}, "남은_구조": kept, "값": v, "답": {"이름표": k, **v[k]} if v else None, "남은_잡": []}
        return {**r, **(raw or {})}

    def world(ex=None, bind=None, mod=None, four=False, skip=""):
        """ex · bind = {(사슬, 상태): eV} 로 값을 정해 놓고 에너지를 거꾸로 만든다. mod = {'종' 이나 'F:종': rec 에 줄 것}. 다시 돌린 세트 (E · F) 는 앞 세트와 같은 답을 갖는다. skip = 뺄 세트의 글자."""
        ex = {**{(1, "h"): 0.10, (2, "h"): 0.06, (3, "h"): 0.03, (1, "m"): -0.50, (2, "m"): -0.44, (3, "m"): -0.41}, **({(4, "h"): 0.04, (4, "m"): -0.42} if four else {}), **(ex or {})}; mod = mod or {}
        bind = {**{(n, s): {"h": -0.12, "m": 0.05}[s] - 0.01 * n for n in (*CHAIN, 4) for s in STATE}, **(bind or {})}; EG = {"i3": (-893.0, None, {})}
        for (n, s), x in ex.items():
            c, L = f"{({**CHAIN, **FOUR})[n]}_{s}", -300.0 * n - (0.5 if s == "h" else 0.0); gL, b = L + 0.1 * n, bind[n, s]
            EG[c], EG["zn_" + c] = (L, gL, {}), (L + w["w6"][0] - w["h2o"][0] + (x - 0.2) / EV, gL + w["w6"][1] - w["h2o"][1] + (x - W_STD) / EV, {})
            EG["i3_" + c] = (0.0, 0.0, {"drop": {k: "꼴이 바뀜 (i3_away)" for k in ("opt A1", "opt A2", "opt B1")}}) if b == A else (L - 893.0 + b / EV, L - 893.0 + 0.3 / EV, {})
        return [{"schema": "zn_funnel_read/v1", "seal_sha256": SEAL[s], "species": [rec(n, *EG[n][:2], **{**EG[n][2], **mod.get(n, {}), **mod.get(f"{LET[s]}:{n}", {})}) for n in q if n in EG]} for s, q in KN.items() if LET[s] not in skip and (four or LET[s] not in "GH")]
    go = lambda d, sh=short, nd=need, w_=w: read(d, known, w_, sh, nd); near = lambda x, y: abs(x - y) < 1e-6; calm = {(3, "h"): 0.05, (3, "m"): -0.43}
    held = lambda r, word: r["말"].startswith("아직") and any(word in x for x in [r["말"], *r["까닭"]]) and set(r) == {"말", "까닭"} and "eV]" not in "\n".join(show(r)) and "한꺼번에" in show(r)[-1]

    r = go(world()); T = r["표_eV"]; D = r["변화_2→3_eV"]
    chk(near(T["사슬 3 –COO⁻"]["교환_ΔG"], -0.41) and near(T["사슬 1 –COOH"]["교환_ΔG"], 0.10) and near(T["사슬 2 –COO⁻"]["교환_ΔE"], -0.64) and near(T["사슬 2 –COOH"]["I3_결합_E"], -0.14) and near(T["사슬 3 –COO⁻"]["교환_ΔG_5+1"], -0.41 - 0.01 * EV), "값: 거꾸로 만든 교환 ΔG · ΔE · I₃⁻ 결합 · 5+1 로 센 값이 되살아난다")
    chk(near(D["교환 ΔG –COOH"], -0.03) and near(D["교환 ΔG –COO⁻"], 0.03) and near(D[GAP], 0.06) and r["말"] == "사슬 4 를 더한다 — 문턱 (0.05 eV) 을 넘은 것: " + GAP, "판정: 각자는 문턱 안이어도 둘의 차가 넘으면 사슬 4 를 더한다")
    r = go(world(calm)); chk(r["말"] == "사슬 3 으로 굳힌다 — '사슬 2 → 3 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다" and "수렴했다' 고 쓰지 않는다" in show(r)[-1] and list(r["변화_2→3_eV"]) == list(r["고르기"]["다섯_수의_범위_eV"]), "판정: 다섯이 다 문턱 안이면 사슬 3 · '변화가 문턱 안' 으로만")
    chk(go(world(calm, {(3, "m"): 0.10}))["말"].endswith("넘은 것: I₃⁻ 결합 –COO⁻") and "교환 ΔG –COOH" in go(world({(3, "h"): -0.03, (3, "m"): -0.43}))["말"], "판정: I₃⁻ 결합만 넘어도, 음수로 넘어도 걸린다")
    q = go(world({(3, "h"): 0.0099, (3, "m"): -0.46})); q1 = go(world({(3, "h"): 0.0101, (3, "m"): -0.46})); chk(q["말"].startswith("사슬 4") and q["말"].endswith("넘은 것: 교환 ΔG –COOH") and q1["말"].startswith("사슬 3") and near(q["변화_2→3_eV"]["교환 ΔG –COOH"], -0.0501), "판정: 문턱 0.05 eV 의 바로 안과 바로 밖이 갈린다")
    # 구조마다의 값 · 끝을 모르는 구조 (반박 HH)
    vals = lambda n, f, **k: {n: {"raw": {}}} and (lambda z: ([f(r_) for d_ in z for r_ in d_["species"] if r_["종"] == n], z)[1])(world({**calm, **k.get("ex", {})}, k.get("bind"), four=k.get("four", False)))
    lose = lambda r_: r_["값"].pop("B1"); both_ = {(2, "m"): A, (3, "m"): A}
    h_ = [go(vals("zn_paa3rr_m", lose)), go(vals("zn_paa4rrr_m", lose, four=True)), go(vals("zn_paa3rr_m", lambda r_: r_["답"].update({"이름표": "B1", **r_["값"]["B1"]}))), go(vals("paa2r_h", lambda r_: r_["고른_것"]["카드"]["묶음의_최저_G"].update(B=None))), go(vals("paa2r_h", lambda r_: (lose(r_), [d_["묶음의_최저_G"].update(B=None) or d_.update({"훑기_폭_eV": None}) for d_ in r_["고른_것"].values()])))]
    chk(held(h_[0], "값도 버린 까닭도") and held(h_[1], "값도 버린 까닭도") and held(h_[2], "가장 낮은 것") and held(h_[3], "안 맞는다") and held(h_[4], "값도 버린 까닭도 없거나"), "⛔음성: 구조 하나의 값이 사라졌는데 요약 · 폭이 남았거나 · 답이 가장 낮은 것이 아니거나 · 요약이 빠졌거나 · 값과 요약이 함께 사라졌으면 말하지 않는다")
    h_ = [go(vals("i3_paa3rr_m", f_, bind=both_)) for f_ in (lambda r_: r_["버린_것"].pop("opt B1", None), lambda r_: r_["버린_것"].update({"sp B9": "SCF 미수렴"}), lambda r_: r_["고른_것"].update({q_: {**d_, "이완": {"A": [], "B": []}} for q_, d_ in r_["고른_것"].items()}))]
    chk(held(h_[0], "값도 버린 까닭도 없거나") and held(h_[1], "손으로 본다") and held(h_[2], "손으로 본다"), "⛔음성: '떨어졌다' — 끝을 모르는 구조가 있거나 · 단일점이라도 실패가 섞였거나 · 이완한 것이 하나도 없으면 떨어진 것으로 세지 않는다")
    a, b, c_ = go(world(calm, {(2, "m"): A, (3, "m"): A})), go(world(calm, {(3, "m"): A})), go(world(calm, {(2, "m"): A}))
    chk(a["말"].startswith("사슬 3") and a["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] == "둘 다 안 붙음" and "안 붙음" in "\n".join(show(a)) and all(x["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] == "하나만 붙음" and x["말"].startswith("사슬 4") and near(x["변화_2→3_eV"]["I₃⁻ 결합 –COOH"], -0.01) for x in (b, c_)), "I₃⁻ 가 두 길이에서 다 떨어지면 세지 않는다 · 한 길이에서만 떨어지면 넘은 것이다 (어느 쪽이든)")
    chk(a["견주지_못한_줄"] == ["I₃⁻ 결합 –COO⁻"] and a["말"].endswith("(견준 것 4 · 두 길이에서 다 떨어져 견주지 못한 것: I₃⁻ 결합 –COO⁻)") and r["견주지_못한_줄"] == [] and "견준 것" not in r["말"], "두 길이에서 다 떨어져 견주지 못한 줄은 판정의 말과 따로 둔 칸에 적는다 (문턱 안이라고 세지 않는다)")
    chk(a["센_수"]["i3_paa3rr_m"] == {"본_것": 6, "남은_것": 0, "떨어진_것": 6, "다른_꼴": 0, "실패": 0} and "이완한 구조 6 개: 남은 것 0 · 떨어진 것 6" in "\n".join(show(a)) and a["센_수"]["i3_paa3rr_h"]["남은_것"] == 4 and "붙은 것이 없다" not in "\n".join(show(r)), "떨어진 종에는 본 것 · 떨어진 것 · 실패의 수가 붙는다 (두 세트를 합쳐서)")
    # 사슬 4
    jump = {(2, "h"): 0.20, (3, "h"): 0.05, (3, "m"): -0.43, (4, "h"): 0.06, (4, "m"): -0.45}; y, y2, y3 = go(world(jump, four=True)), go(world({**jump, (4, "h"): 0.13}, four=True)), go(world(jump, {(4, "m"): A}, four=True))
    chk(y["말"] == "사슬 3 으로 굳힌다 — '사슬 3 → 4 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다" and near(y["변화_3→4_eV"]["교환 ΔG –COOH"], 0.01) and near(y["변화_2→3_eV"]["교환 ΔG –COOH"], -0.15) and near(y["표_eV"]["사슬 4 –COO⁻"]["교환_ΔG"], -0.45) and any(x.startswith("사슬 3 → 4 의 변화") for x in show(y)) and "변화_3→4_eV" not in r, "사슬 4: 3 → 4 의 변화가 다 문턱 안이면 사슬 3 으로 굳힌다 (2 → 3 이 넘었어도)")
    chk(all(x["말"].startswith("사용자에게 묻는다") and "사슬 5 로 가지 않는다" in x["말"] for x in (y2, y3)) and y2["말"].endswith("교환 ΔG –COOH · " + GAP) and y3["말"].endswith("I₃⁻ 결합 –COO⁻"), "사슬 4: 3 → 4 도 넘으면 사슬 5 로 가지 않고 묻는다")
    y4, y5 = go(world(jump, four=True, skip="H")), go(world(jump, four=True, mod={"paa4rrr_h": {"wid": 0.07}}))
    chk(held(y4, "모자란") and y4["까닭"] == ["i3_paa4rrr_h (판독 없음)", "i3_paa4rrr_m (판독 없음)"] and held(y5, "paa4rrr_h (0.070 eV)"), "⛔음성: 사슬 4 의 종이 덜 왔거나 폭이 넓으면 까닭만 낸다")
    y6 = go(world(jump, four=True, mod={"i3_paa4rrr_h": {"wid": 0.07}})); y7 = go(world(jump, mod={"i3_paa1_h": {"wid": 0.07}}))
    chk(y6["말"].startswith("사슬 3 으로 굳힌다") and y6["두_배로_늘린_종"]["i3_paa4rrr_h"]["폭_eV"] > LIMIT and any("i3_paa4rrr_h" in x and "아직 문턱을 넘는다" in x for x in show(y6)) and held(y7, "i3_paa1_h (0.070 eV)"), "씨앗 시작까지 든 I₃⁻ 종 (시작 240) 은 이미 두 배라 폭이 넓어도 폭만 적는다 · ⛔음성: 시작이 120 인 I₃⁻ 종은 늘리라고 한다")
    # 있어야 할 세트 (규칙 1)
    chk(all(held(go(world(calm, skip=k)), "모자란") for k in "ABEF") and go(world(calm, skip="F"))["까닭"] == [f"{n} (zn_step2F 의 판독 없음)" for n in KN["zn_step2F"]] and len(go(world(calm, skip="A"))["까닭"]) == 13, "⛔음성: 세트가 하나라도 빠지면 까닭만 낸다 (두 배로 늘린 것 · 다시 찾은 것도)")
    for s in "EF":
        z = world(calm); d = next(x for x in z if x["seal_sha256"] == SEAL["zn_step2" + s]); gone_ = d["species"].pop()["종"]; chk(held(go(z), "모자란") and go(z)["까닭"] == [f"{gone_} (zn_step2{s} 의 판독 없음)"], f"⛔음성: {s} 세트에서 한 종만 빠져도 까닭만 낸다")
    g4, h4 = "zn_step2g_2026_12_31", "zn_step2h_2099_01_03"; k4 = lambda s, n, K: {h: (x, {**q_, n: K} if x == s else q_) for h, (x, q_) in known.items()}; w4 = world(jump, four=True); two_ = {**known, "9" * 64: ("zn_step2h_2099_01_04", known[SEAL[h4]][1])}
    chk(refuses(lambda: read(w4, k4(h4, "i3_paa4rrr_m", 120), w, short, need), "시작 수가") and refuses(lambda: read(w4, k4(g4, "zn_paa4rrr_m", 960), w, short, need), "시작 수가") and refuses(lambda: read(w4 + [dict(next(d_ for d_ in w4 if d_["seal_sha256"] == SEAL[h4]), seal_sha256="9" * 64)], two_, w, short, need), "같은 세트가 둘")
        and refuses(lambda: read(w4, {h: ("zn_step2z_2099_01_01" if x == h4 else x, q_) for h, (x, q_) in known.items()}, w, short, need), "이 판정의 세트가 아니다"), "⛔음성: 사슬 4 의 세트는 이름 · 종 · 시작 수까지 맞아야 한다 — 옛 시작 수 (120) · 다른 이름 · 같은 것이 둘이면 거부")
    z = world(calm); next(r_ for d_ in z for r_ in d_["species"] if r_["종"] == "paa1_h").update(남은_잡=["A3 이완"], 못_읽은_것={"paa1_h__A3_opt": "끝 구조의 파일이 다르다"}); chk(go(z)["까닭"] == ["paa1_h (zn_step2A) · paa1_h__A3_opt: 끝 구조의 파일이 다르다"], "⛔음성: 못 읽은 잡이 있으면 어느 잡이 왜인지 까닭에 적는다")
    late = go(world(calm, mod={"B:paa2r_h": {"left": ["A3 진동"]}})); chk(held(late, "모자란") and late["까닭"] == ["paa2r_h (zn_step2B)"], "⛔음성: 한 종이라도 안 끝났으면 값을 하나도 안 찍는다")
    z = world(calm); chk(refuses(lambda: go([dict(z[0], seal_sha256="d" * 64)] + z[1:]), "모르는 세트") and refuses(lambda: go(z + z[:1]), "두 번 들어 있다") and refuses(lambda: go(z[:2] + [dict(z[2], species=[rec("zn_pvdf", -1.0, -1.0)])] + z[3:]), "없는 종") and refuses(lambda: go(z, nd={k: v for k, v in need.items() if k[-1] != "E"}), "이 판정의 세트가 아니다")
        and refuses(lambda: go([dict(z[0], schema="x")] + z[1:]), "쓴 JSON 이 아니"), "⛔음성: 모르는 세트 · 같은 세트가 두 번 · 이 판정에 없는 종이나 세트는 거부")
    # 폭 (규칙 6) 과 두 배 규칙
    chk(held(go(world(calm, mod={"zn_paa2r_h": {"wid": 0.068}})), "zn_paa2r_h (0.068 eV)"), "⛔음성: 폭이 0.05 eV 를 넘는데 시작을 안 늘린 종이 있으면 까닭만 낸다")
    q = go(world(calm, mod={"paa2r_h": {"wid": 0.2, "also": [("B2", 0.3, 0.02)]}})); chk(near(q["표_eV"]["사슬 2 –COOH"]["폭"]["토막"], 0.02), "폭: 한 고르기의 폭이 넓어도 (0.20) 두 고르기를 모은 폭이 좁으면 (0.02) 그것이 폭이다")
    q = go(world(calm, mod={"A:zn_paa3rr_m": {"wid": 0.068}, "E:zn_paa3rr_m": {"wid": 0.03}})); q2 = go(world(calm, mod={"zn_paa3rr_m": {"wid": 0.068}}))
    chk(q["두_배로_늘린_종"]["zn_paa3rr_m"]["세트마다의_폭_eV"].keys() == {"zn_step2A", "zn_step2E"} and near(q["두_배로_늘린_종"]["zn_paa3rr_m"]["세트마다의_폭_eV"]["zn_step2A"], 0.068) and (q["고른_구조"]["zn_paa3rr_m"]["폭의_세트"], round(q["고른_구조"]["zn_paa3rr_m"]["폭_eV"], 6)) == ("zn_step2E", 0.03), "두 배로 늘린 종: 세트마다의 폭을 다 적고, 고른 구조에는 폭과 그 폭의 세트를 붙인다")
    chk(near(q["표_eV"]["사슬 3 –COO⁻"]["폭"]["Zn"], 0.03) and q["두_배로_늘린_종"]["zn_paa3rr_m"]["폭의_세트"] == "zn_step2E" and q2["말"].startswith("사슬 3") and "값 옆에 적는다" in "\n".join(show(q2)) and "값 옆에" not in "\n".join(show(q)), "두 배로 늘린 종: 폭은 시작이 많은 세트 안에서 재고, 그래도 넓으면 값 옆에 적고 간다")
    shift = lambda s, x, y=None: {f"{s}:zn_paa3rr_m": {"also": [("A7", x if y is None else y, x)]}}; q, q2 = go(world(calm, mod=shift("E", -0.02))), go(world(calm, mod=shift("A", -0.02)))
    chk(all(near(x["표_eV"]["사슬 3 –COO⁻"]["교환_ΔG"], -0.45) and x["고른_구조"]["zn_paa3rr_m"]["이름표"] == "A7" for x in (q, q2)) and [x["고른_구조"]["zn_paa3rr_m"]["고른_세트"][-1] for x in (q, q2)] == ["E", "A"] and q["고른_구조"]["zn_paa3rr_m"]["봉인"] == SEAL["zn_step2E"], "두 세트에 있는 종: 가장 낮은 G 는 어느 세트에서 나왔든 쓴다 · 어느 세트의 어느 구조인지 적는다")
    chk(all(x["고르기"]["다섯_수의_범위_eV"][k][0] - 1e-9 <= y <= x["고르기"]["다섯_수의_범위_eV"][k][1] + 1e-9 for x in (q, q2, go(world(calm, mod=shift("A", -0.045)))) for k, y in x["변화_2→3_eV"].items()), "고른 것도 바꿔 볼 것에 든다 — 앞 세트에서 나왔어도 (판정에 쓴 값이 범위 안에 있다)")
    twin = {h: (s, {n: 480 if LET[s] == "E" else k for n, k in q_.items()}) for h, (s, q_) in known.items()}; chk(refuses(lambda: read(world(calm), twin, w, short, need), "시작 수가 같은 세트 둘"), "⛔음성: 시작 수가 같은 세트 둘에 있는 종은 거부 (어느 쪽의 폭인지 모른다)")
    chk(held(go(world(calm, mod={"zn_paa2r_m": {"wid": None}})), "못 잰") and held(go(world(calm, mod={"F:i3_paa3rr_m": {"wid": None}})), "못 잰") and go(world(calm, {(2, "m"): A, (3, "m"): A}))["말"].startswith("사슬 3"), "⛔음성: 한 묶음이 비어 폭을 못 잰 종이 있으면 까닭만 낸다 (다 떨어져 나간 I₃⁻ 종은 잴 것이 없다)")
    # 수가 아닌 값 (규칙 3)
    nan = float("nan"); L_ = lambda **k: {"raw": {"답": {"이름표": "A1", "잡": "fq", "E": -1.0, "G": -1.0, **k}}}
    chk(all(held(go(world(calm, mod={"paa1_h": x})), "수가 아니다") for x in (L_(G=nan), L_(E=nan), L_(E=float("inf")), L_(G=None), L_(E=None), L_(E="-1"), L_(G=True), {"raw": {"값": {"A1": {"잡": "fq", "E": -1.0, "G": nan}}}}, {"raw": {"값": {"A1": {"잡": "fq", "E": -300.5, "G": -300.4}, "B1": {"잡": "fq", "E": nan, "G": -300.3}}}})) and all(held(go(world(calm), w_={**w, k: x}), "수가 아니다") for k in w for x in ((nan, -76.0), (-76.0, nan), (-76.0, None), (True, -76.0))), "⛔음성: 답 · 구조마다의 값 · 물 기준이 수가 아니면 까닭만 낸다")
    neg = world(calm); neg[0]["species"][1]["고른_것"]["줄임"]["훑기_폭_eV"] = -0.01; chk(held(go(neg), "음수"), "⛔음성: 폭이 음수면 까닭만 낸다"); old = world(calm); old[0]["species"][1].pop("값"); chk(refuses(lambda: go(old), "구조마다의 값이 없는"), "⛔음성: 구조마다의 값이 없는 옛 판독은 거부한다")
    mix = {"drop": {"opt A1": "꼴이 바뀜 (i3_away)", "opt B1": "이완이 덜 끝남"}}; chk(all(held(go(world(calm, mod={"i3_paa1_m": x})), "손으로 본다") for x in (mix, {"drop": {"opt A1": "꼴이 바뀜 (i3_away)", "fq B1": "허수 모드"}}, {"raw": {"답": None, "값": {}}})) and held(go(world(calm, mod={"zn_paa1_h": {"drop": {"opt A1": "꼴이 바뀜 (cn5_l1)"}}})), "손으로 본다"), "⛔음성: 떨어진 것에 실패나 허수 모드가 섞였거나 · 까닭 없이 비었거나 · Zn 종에 남은 것이 없으면 말하지 않는다")
    # 같은 G (규칙 8)
    tie = lambda e: {"F:i3_paa3rr_h": {"also": [("A7", e, 0.0)]}}; z = world(calm, mod=tie(0.02)); r1, r2 = go(z), go([dict(d, species=list(reversed(d["species"]))) for d in reversed(z)])
    same2 = r1["고른_구조"]["i3_paa3rr_h"]["G_가_똑같은_것"]; chk([(x["이름표"], x["세트"]) for x in same2] == [("A1", "zn_step2A"), ("A1", "zn_step2F"), ("A7", "zn_step2F")] and near((same2[2]["E"] - same2[0]["E"]) * EV, 0.02) and "G_가_똑같은_것" not in r1["고른_구조"]["paa2r_h"], "G 가 똑같은 구조를 다음 단계가 볼 수 있게 다 적는다 (세트 · 이름표 · E · G)")
    chk(r1["변화_2→3_eV"] == r2["변화_2→3_eV"] and r1["고른_구조"] == r2["고른_구조"] and r1["말"].startswith("사슬 3") and r1["고른_구조"]["i3_paa3rr_h"]["이름표"] == "A1" and go(world(calm, mod=tie(-0.02)))["고른_구조"]["i3_paa3rr_h"]["이름표"] == "A7", "G 가 똑같은 구조가 여럿이면 E 가 낮은 것 · 주는 차례와 상관없다")
    chk(held(go(world(calm, mod=tie(-0.09))), "G 가 똑같은") and "i3_paa3rr_h" in go(world(calm, mod=tie(-0.09)))["까닭"][0] and go(world({(3, "h"): -0.03, (3, "m"): -0.43}, mod=tie(-0.09)))["말"].startswith("사슬 4"), "⛔음성: 어느 것을 고르느냐에 따라 판정이 바뀌면 말하지 않는다 (어느 것이든 같은 판정이면 말한다)")
    # 고르기를 바꿔 보기 (규칙 10)
    tiny = {n: {"wid": 0.001} for n in NEED[1:]}; s1, s2, s3 = go(world(calm, mod=tiny)), go(world(calm, mod={**tiny, "zn_paa3rr_m": {"wid": 0.045}})), go(world({(3, "h"): 0.20, (3, "m"): -0.43}, mod=tiny)); s4 = go(world({(3, "h"): 0.115, (3, "m"): -0.40}, mod={**tiny, "zn_paa2r_h": {"wid": 0.045}}))
    chk([x["고르기"]["말"] for x in (s1, s2, s3, s4)] == ["고르기를 바꿔도 같다", "고르기에 민감하다", "고르기를 바꿔도 같다", "고르기에 민감하다"] and [x["말"][:4] for x in (s1, s2, s3, s4)] == ["사슬 3", "사슬 3", "사슬 4", "사슬 4"], "고르기를 바꿔 봐도 판정이 같은지를 따로 적는다 — 판정은 그대로다")
    rg = random.Random(3); same_ = 0
    for _ in range(300):
        a_, S_, v = 2, rg.choice(((0.004,), (0.012,), (0.02,), (0.03, 0.08))), {}
        for s in STATE:
            for c in (CHAIN[2], CHAIN[3]):
                for p in ("", "zn_", "i3_"):
                    off = p == "i3_" and rg.random() < 0.12; v[f"{p}{c}_{s}"] = {"떨어짐": off, "k": [] if off else [(rg.uniform(-1, 1) * rg.choice(S_) / EV, rg.uniform(-1, 1) * rg.choice(S_) / EV) for _ in range(rg.choice((1, 1, 2)))]}
        R, al, so = swing(v, a_, "k"); every, N = [], [n for n in v if v[n]["k"]]
        for pick in itertools.product(*(v[n]["k"] for n in N)):
            x = dict(zip(N, pick)); d = {}
            for s in STATE:
                d[f"교환 ΔG {STATE[s]}"] = ((x[f"zn_paa3rr_{s}"][0] - x[f"paa3rr_{s}"][0]) - (x[f"zn_paa2r_{s}"][0] - x[f"paa2r_{s}"][0])) * EV; o = [v[f"i3_{c}_{s}"]["떨어짐"] for c in ("paa2r", "paa3rr")]
                d[f"I₃⁻ 결합 {STATE[s]}"] = "둘 다 안 붙음" if all(o) else "하나만 붙음" if any(o) else ((x[f"i3_paa3rr_{s}"][1] - x[f"paa3rr_{s}"][1]) - (x[f"i3_paa2r_{s}"][1] - x[f"paa2r_{s}"][1])) * EV
            d[GAP] = d["교환 ΔG –COO⁻"] - d["교환 ΔG –COOH"]; every.append((not beyond(d), d))
        rng = all(R[k] is None if isinstance(every[0][1][k], str) else abs(min(q[1][k] for q in every) - R[k][0]) < 1e-9 and abs(max(q[1][k] for q in every) - R[k][1]) < 1e-9 for k in R); same_ += rng and al == all(q[0] for q in every) and so == any(q[0] for q in every)
    chk(same_ == 300, f"바꿔 보기의 셈이 하나하나 다 바꿔 본 것과 같다 ({same_}/300 · 범위 · 언제나 · 있기는 한가)")
    # 표지 (규칙 8 · 22)
    sh = json.loads(json.dumps(short)); f_ = lambda s, n: next(x for x in sh["세트"][s] if x["종"] == n); f_("zn_step2B", "i3_paa2r_m").update(표시=Q.LOWER, 합쳐서=0.2); f_("zn_step2A", "paa1_h").update(표시=Q.LOWER, 합쳐서=0.06); z = world(calm); z[3]["점수의_확인"] = {"i3_paa3rr_m": {"말": Q.LOWER}, "i3_paa3rr_h": {"말": "점수가 제 일을 했다"}}; r = go(z, sh); tx = "\n".join(show(r))
    chk(set(r["표지"][Q.LOWER]) == {"paa1_h", "i3_paa3rr_m"} and "0.060 eV" in r["표지"][Q.LOWER]["paa1_h"] and sum("⚑토막" in x for x in show(r)) == 1 and "사슬 3 –COO⁻" in next(x for x in show(r) if "⚑I₃⁻" in x) and Q.LOWER in tx, "표지: 놓쳤을 양이 큰 종과 점수가 제 일을 못 한 종에 붙어 표까지 따라간다 · 다시 찾은 종은 새 세트에서 본다")
    bad_ = json.loads(json.dumps(short)); next(x for x in bad_["세트"]["zn_step2A"] if x["종"] == "paa1_h")["합쳐서"] = 0.09; chk(held(go(world(calm), bad_), "안 맞는다") and all(refuses(lambda x=x: go(world(calm), {**short, **x}), "다른 기준") for x in ({"앞선_절반": 24}, {"문턱_eV": 0.2}, {"앞선_절반": None})), "⛔음성: 놓쳤을 양이 문턱을 넘는데 표시가 비었으면 보류 · 다른 기준으로 센 것이면 거부")
    f_("zn_step2F", "i3_paa2r_h").update(표시="아직"); h1 = go(world(calm), sh); h2 = go(world(calm), {**short, "세트": {k: v for k, v in short["세트"].items() if k != "zn_step2B"}}); chk(held(h1, "i3_paa2r_h") and held(h2, "--shortlist") and refuses(lambda: go(world(calm), None), "shortlist") and refuses(lambda: go(world(calm), {"schema": "x"}), "shortlist"), "⛔음성: 표지의 근거가 덜 됐거나 없으면 말하지 않는다")
    chk(settled(merge(world(calm, mod={"zn_paa3rr_m": {"wid": None}}), known, need)[0], [], ["zn_paa3rr_m", "paa3rr_m"]) == ["zn_paa3rr_m (훑기 폭을 못 쟀다)"] and not settled(merge(world(calm), known, need)[0], [], ["paa3rr_m"]), "⛔음성: 폭을 못 잰 종은 '답이 굳은 종' 이 아니다 (먼저 모으기에서도)")
    # 고른 구조 모으기 — 가짜 작업 폴더에서
    T = tempfile.mkdtemp(prefix="zn_chain_")
    try:
        spec = lambda name: {n: {"q": len(n) - 9, "env": "gas" if n == "paa1_h" else "smd"} for n in NEED}; K_ = lambda q, W, d, begin=None, only=None, nd=need, said=None: keep(q, W, d, known, spec, begin, only, nd, said)

        def folders(docs):
            """판독이 고른 잡마다 끝난 폴더를 짓는다 (세트마다 작업 폴더 하나)."""
            W = []
            for d in docs:
                w_ = os.path.join(T, f"w{len(os.listdir(T))}"); W.append(w_); os.makedirs(w_)
                for r_ in d["species"]:
                    if r_.get("답"):
                        j = f"{r_['종']}__{r_['답']['이름표']}_opt"; o = f"{j} {d['seal_sha256'][:1]}".encode(); os.makedirs(f"{w_}/{j}")
                        open(f"{w_}/{j}/{j}.out", "wb").write(o); open(f"{w_}/{j}/{j}_final.xyz", "w").write(f"1\nx\n  H 0.0 0.0 {ord(d['seal_sha256'][0])}.0\n")
                        json.dump({"state": "done", "seal_sha256": d["seal_sha256"], "out_sha256": hashlib.sha256(o).hexdigest(), "final_xyz_sha256": hashlib.sha256(open(f"{w_}/{j}/{j}_final.xyz", "rb").read()).hexdigest()}, open(f"{w_}/{j}/receipt.json", "w"))
                json.dump({"seal": d["seal_sha256"]}, open(f"{w_}/RUNNER.json", "w"))
            return W
        q = world(calm); W = folders(q); new = lambda: os.path.join(T, f"to{len(os.listdir(T))}")
        a = new(); I = K_(q, W, a); x = open(a + "/zn_paa3rr_m.xyz").read().split("\n")
        chk(set(I) == set(NEED) and sorted(os.listdir(a)) == sorted(["INDEX.json"] + [n + ".xyz" for n in NEED]) and x[0] == "1" and x[1].startswith("zn_paa3rr_m zn_paa3rr_m__A1_opt zn_step2A") and "E" not in json.dumps(I["zn_paa3rr_m"]).split() and I["zn_paa3rr_m"]["이름표"] == "A1", "모으기: 종마다 고른 구조 하나와 출처 (에너지는 없다)")
        chk(all((I[n]["전하"], I[n]["용매"]) == (len(n) - 9, "gas" if n == "paa1_h" else "smd") and I[n]["파일_sha256"] == hashlib.sha256(open(f"{a}/{n}.xyz", "rb").read()).hexdigest() and I[n]["출력_sha256"] != I[n]["파일_sha256"] for n in NEED) and
            open(a + "/paa1_h.xyz").read().split("\n")[1].endswith(" gas"), "모으기: 전하 · 용매는 세트의 것 · 파일의 지문은 쓴 파일의 것")
        d0 = go(q); mv = lambda **k: json.loads(json.dumps({**d0, "고른_구조": {**d0["고른_구조"], "paa1_h": {**d0["고른_구조"]["paa1_h"], **k}}})); s0 = open(a + "/paa1_h.xyz").read(); b0 = set(bound(a, d0)) == set(NEED) and all(refuses(lambda x=x: bound(a, x), "고른 것이 아니다") for x in (mv(이름표="A2"), mv(고른_세트="zn_step2B"), mv(잡="pf"), {**d0, "고른_구조": {k: x for k, x in d0["고른_구조"].items() if k != "i3"}})) and "zn_paa1_m" in bound(a, mv(이름표="A2"), ["zn_paa1_m"]); open(a + "/paa1_h.xyz", "a").write(" "); b1 = refuses(lambda: bound(a, d0), "지문과 다르다"); open(a + "/paa1_h.xyz", "w").write(s0)
        chk(b0 and b1, "모은 구조가 확정 기록이 고른 것인지 맞대 본다 · ⛔음성: 이름표 · 세트 · 잡이 다르거나 · 기록에 없거나 · 파일이 바뀌었으면 거부")
        r_ = go(q)["고른_구조"]; chk(all((I[n]["세트"], I[n]["이름표"], I[n]["잡"]) == (r_[n]["고른_세트"], r_[n]["이름표"], f"{n}__{r_[n]['이름표']}_opt") for n in NEED), "모으기: 판독이 고른 세트 · 이름표 · 잡과 같다")
        low, up = world(calm, mod=shift("E", -0.02)), world(calm, mod=shift("E", 0.02)); a1, a2 = (K_(m, folders(m), new())["zn_paa3rr_m"] for m in (low, up))
        chk((a1["세트"], a1["이름표"], a2["세트"], a2["이름표"]) == ("zn_step2E", "A7", "zn_step2A", "A1"), "모으기: 두 배로 늘린 종은 자유 에너지가 낮은 쪽의 세트에서")
        g = world(calm, {(2, "m"): A, (3, "m"): A}); I = K_(g, folders(g), new()); chk("없음" in I["i3_paa3rr_m"] and I["i3_paa3rr_m"]["센_수"]["떨어진_것"] == 6 and "파일" in I["i3_paa1_m"], "모으기: I₃⁻ 가 떨어진 종은 없다고 적는다")
        z = world(calm); z[0]["species"][2]["값"]["A1"]["잡"] = "pf"; nz = z[0]["species"][2]["종"]; W2 = folders(z); os.rename(f"{W2[0]}/{nz}__A1_opt", f"{W2[0]}/{nz}__A1_po")
        for f_ in os.listdir(f"{W2[0]}/{nz}__A1_po"):
            os.rename(f"{W2[0]}/{nz}__A1_po/{f_}", f"{W2[0]}/{nz}__A1_po/{f_.replace('_opt', '_po')}")
        chk(K_(z, W2, new())[nz]["잡"] == f"{nz}__A1_po", "모으기: 허수 모드로 민 종은 밀어서 이완한 구조를 쓴다")
        chk(refuses(lambda: K_(q, W, a), "이미 있다") and refuses(lambda: K_(q, W[:1], new()), "0 개다") and refuses(lambda: K_(q, W + W[:1], new()), "2 개다") and refuses(lambda: K_(world(calm, mod={"B:paa2r_h": {"left": ["A3 진동"]}}), W, new()), "안 끝난") and refuses(lambda: K_(world(calm, skip="F"), W, new()), "판독 없음"),
            "⛔음성: 있는 폴더 · 잡의 폴더가 없거나 둘 · 안 끝난 종 · 빠진 세트면 거부")
        bad_ = f"{W[0]}/paa1_h__A1_opt/paa1_h__A1_opt"; open(bad_ + ".out", "a").write("x"); k1 = refuses(lambda: K_(q, W, new()), "영수증이나")
        W3 = folders(q); f_ = f"{W3[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, seal_sha256="d" * 64), open(f_, "w")); k2 = refuses(lambda: K_(q, W3, new()), "모르는 세트다")
        W4 = folders(q); f4, r4 = f"{W4[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz", f"{W4[0]}/paa1_h__A1_opt/receipt.json"; open(f4, "w").write("2\nx\n H 0 0 0\n"); k3 = refuses(lambda: K_(q, W4, new()), "영수증이나"); r_ = json.load(open(r4)); json.dump(dict(r_, final_xyz_sha256=hashlib.sha256(open(f4, "rb").read()).hexdigest()), open(r4, "w")); k3 &= refuses(lambda: K_(q, W4, new()), "줄 수가")
        json.dump({k: x for k, x in r_.items() if k != "final_xyz_sha256"}, open(r4, "w")); k3 &= refuses(lambda: K_(q, W4, new()), "영수증이나"); W4 = folders(q); r4 = f"{W4[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(r4)); json.dump({k: x for k, x in r_.items() if k != "out_sha256"}, open(r4, "w")); k3 &= refuses(lambda: K_(q, W4, new()), "영수증이나"); chk(k1 and k2 and k3, "⛔음성: 출력이나 끝 구조가 영수증과 다르거나 (올린 목록이 없어도) · 영수증에 구조의 지문이 없거나 · 다른 세트의 폴더거나 · 구조가 잘렸으면 거부")
        # 확정 기록이 고른 것과 맞대기
        W0 = folders(q); rec0 = go(q); a0 = new(); I = K_(q, W0, a0, said=("chain.json", "f" * 64, rec0)); other_ = go(world(calm, mod={"A:paa1_h": {"also": [("A5", 0.0, -0.01)]}}))
        chk(json.load(open(a0 + "/INDEX.json"))["판독"] == {"파일": "chain.json", "sha256": "f" * 64} and len(I) == 13 + len(NEED) - 13 and refuses(lambda: K_(q, W0, new(), said=("chain.json", "f" * 64, other_)), "고른 것과 다르다: paa1_h") and refuses(lambda: K_(q, W0, new(), said=("x", "f" * 64, {**rec0, "고른_구조": {k: x for k, x in rec0["고른_구조"].items() if k != "i3"}})), "다르다: i3") and list(K_(q, W0, new(), only=["paa2r_m"], said=("x", "f" * 64, rec0))) == ["paa2r_m"], "모으기 --reading: 확정 기록이 고른 것과 같을 때만 모으고 그 지문을 적는다 · ⛔음성: 하나라도 다르거나 기록에 없으면 거부")
        chk(refuses(lambda: K_(world(calm, mod={"paa2r_h": {"wid": 0.068}}), W0, new()), "두 배 세트가 없다") and refuses(lambda: K_(world(calm, mod={"paa2r_h": {"wid": None}}), W0, new()), "못 쟀다"), "⛔음성: 다 모을 때도 폭이 넓은데 안 늘렸거나 폭을 못 잰 종이 있으면 거부 (--only 가 아니어도)")
        # 몇 종만 먼저 모으기 — 다른 종 (i3_paa3rr_m) 이 안 끝났어도 된다
        few = ["paa3rr_m", "zn_paa3rr_m"]; q9 = world(calm, mod={"A:i3_paa3rr_m": {"left": ["A1 이완"]}}); W9 = folders(q9); a9 = new(); I = K_(q9, W9, a9, only=few)
        chk(list(I) == few and sorted(os.listdir(a9)) == ["INDEX.json", "paa3rr_m.xyz", "zn_paa3rr_m.xyz"] and "일부" in json.load(open(a9 + "/INDEX.json")) and "일부" not in json.load(open(a + "/INDEX.json")) and refuses(lambda: K_(q9, W9, new()), "안 끝난"), "모으기 --only: 그 종들이 끝났으면 다른 종을 기다리지 않는다")
        noE = {k: v for k, v in need.items() if k[-1] != "E"}; w1 = world(calm, skip="E", mod={"zn_paa3rr_m": {"wid": 0.068}}); w2 = world(calm, mod={"zn_paa3rr_m": {"wid": 0.09}}); w3 = world(calm, mod={"E:zn_paa3rr_m": {"left": ["A1 이완"]}})
        chk(refuses(lambda: K_(w1, folders(w1), new(), only=few, nd=noE), "두 배 세트가 없다") and refuses(lambda: K_(w1, folders(w1), new(), only=few), "zn_step2E 의 판독 없음") and refuses(lambda: K_(w3, folders(w3), new(), only=few), "zn_paa3rr_m (zn_step2E)") and list(K_(w2, folders(w2), new(), only=few)) == few
            and refuses(lambda: K_(q9, W9, new(), only=["i3_paa3rr_m"]), "안 끝난") and refuses(lambda: K_(q9, W9, new(), only=["zn_pvdf"]), "없는 종") and refuses(lambda: K_(q9[1:], W9, new(), only=few), "판독 없음"),
            "⛔음성: --only 의 종이 안 끝났거나 · 훑기 폭이 넓은데 두 배 세트가 없거나 덜 끝났거나 · 없는 종이면 거부 (두 배로도 넓은 것은 받는다)")
        # 앞 세트에서 끝난 잡을 옮겨 담은 폴더 (12-28 gabia 의 둘째 묶음이 이렇다): 영수증의 봉인은 앞 세트의 것이다
        W8 = folders(q); f_ = f"{W8[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, seal_sha256=SEAL["zn_step2E"]), open(f_, "w"))
        I = K_(q, W8, new(), lambda *k: b"same"); c1 = (I["paa1_h"]["세트"], I["paa1_h"].get("돌린_세트")) == ("zn_step2A", "zn_step2E") and "돌린_세트" not in I["paa1_m"]
        c2 = refuses(lambda: K_(q, W8, new(), lambda name, *k: name.encode()), "시작 구조가 이 세트의 것과 다르다")
        chk(c1 and c2, "모으기: 앞 세트에서 옮겨 온 잡은 시작 구조가 같으면 받고 돌린 세트를 적는다 · ⛔음성: 시작 구조가 다르면 거부")
        json.dump({"seal": SEAL["zn_step2E"]}, open(W8[0] + "/RUNNER.json", "w")); c3 = refuses(lambda: K_(q, W8, new(), lambda *k: b"same"), "0 개다"); os.remove(W8[0] + "/RUNNER.json")
        chk(c3 and refuses(lambda: K_(q, W8, new(), lambda *k: b"same"), "0 개다"), "⛔음성: 다른 세트를 돌린 폴더거나 러너의 기록이 없으면 그 폴더를 안 쓴다")
        W6 = folders(q); f_ = f"{W6[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, state="failed"), open(f_, "w")); k7 = refuses(lambda: K_(q, W6, new()), "끝난 잡이 아니거나")
        W7 = folders(q); os.remove(f"{W7[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz"); k8 = refuses(lambda: K_(q, W7, new()), "끝난 잡이 아니거나")
        chk(k7 and k8, "⛔음성: 끝나지 않은 잡 · 구조가 없는 잡이면 거부")
        # 올린 사본: 출력에서 이름을 가려 지문이 영수증과 다르다 — 원본 · 사본의 지문 목록이 있으면 받는다
        W5 = folders(q); H = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
        for w_ in W5:
            js = sorted(j for j in os.listdir(w_) if "__" in j); raw_ = [f"{H(f'{w_}/{j}/{j}.out')}  {j}/{j}.out" for j in js]
            for j in js:
                open(f"{w_}/{j}/{j}.out", "ab").write(b" <host>")
            open(w_ + "/RAW_SHA256SUMS", "w").write("\n".join(raw_) + "\n"); open(w_ + "/SHA256SUMS", "w").write("".join(f"{H(f'{w_}/{j}/{j}{e}')}  {j}/{j}{e}\n" for j in js for e in (".out", "_final.xyz")))
        k4 = len(K_(q, W5, new())) == len(NEED); s5 = f"{W5[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz"; b5 = open(s5).read()
        open(s5, "w").write(b5.replace("0.0", "0.1")); k5 = refuses(lambda: K_(q, W5, new()), "올린 지문과 다르다"); open(s5, "w").write(b5)
        os.remove(W5[0] + "/RAW_SHA256SUMS"); k6 = refuses(lambda: K_(q, W5, new()), "영수증이나")
        chk(k4 and k5 and k6, "모으기: 이름을 가린 사본은 원본 지문으로 받고, ⛔음성: 구조가 목록과 다르거나 원본 지문이 없으면 거부")
    finally:
        shutil.rmtree(T)
    # 명령 줄에서 끝까지 — 진짜 세트의 봉인과 종 이름에 지어낸 값
    pin = Q.SEALS["zn_step2e_2026_12_28"]; Q.SEALS["zn_step2e_2026_12_28"] = "0" * 64; k0 = refuses(sets, "박아 둔 봉인과 다르다"); Q.SEALS["zn_step2e_2026_12_28"] = pin; chk(k0, "⛔음성: 저장소의 세트가 박아 둔 봉인과 다르면 아무것도 읽지 않는다")
    K = sets(); names_ = {n: (h, sp) for h, (n, sp) in K.items()}; chk(set(Q.CHAIN_SETS) <= set(names_) and set(NEED) == {s for n in ("zn_step2a_2026_12_24", "zn_step2d_2026_12_28") for s in names_[n][1]} and all(set(q) == set(names_[n][1]) for n, q in Q.CHAIN_SETS.items() if q != "all"), "봉인된 세트 넷의 종이 이 판정에 드는 종과 똑같다")
    g = water(); chk(all(a < 0 and b < 0 and abs(a - b) < 0.5 for a, b in g.values()) and g["w6"][0] < g["h2o"][0], "0 단계의 물속 값 셋을 읽는다")
    T = tempfile.mkdtemp(prefix="zn_chain_cli_")
    try:
        real = {"A": "zn_step2a_2026_12_24", "B": "zn_step2d_2026_12_28", "E": "zn_step2e_2026_12_28", "F": "zn_step2f_2026_12_29"}; pool = {}
        for d in world(calm):
            [pool.setdefault(r["종"], r) for r in d["species"]]
        files = []
        for k, n in real.items():
            files.append(os.path.join(T, n + ".json")); json.dump({"schema": "zn_funnel_read/v1", "seal_sha256": names_[n][0], "species": [pool[s] for s in names_[n][1]]}, open(files[-1], "w"))
        S_ = os.path.join(T, "short.json"); json.dump({**short, "세트": {n: [{"종": s, "합쳐서": 0.0, "표시": ""} for s in names_[n][1] if s != "i3"] for n in real.values()}}, open(S_, "w")); O1, O2 = (os.path.join(T, f"zn_step2_chain_reading_2099_01_0{i}.json") for i in (1, 2))
        call = lambda *a: subprocess.run([sys.executable, "-B", os.path.abspath(__file__), *a], capture_output=True, text=True)
        p = call("read", *files, "--shortlist", S_, "--json", O1); d = Q.accept(O1, KIND) if p.returncode == 0 else {}
        chk(p.returncode == 0 and set(d["확정"]["세트"]) == set(real.values()) and set(d["확정"]["받은_판독"]) == {os.path.basename(x) for x in [*files, S_]} and "→ " + d["말"] in p.stdout and d["schema"] == "zn_chain_read/v2", "명령 줄: 확정 기록을 쓰고, 다음 단계가 그것을 받는다" + p.stderr[-300:])
        p = call("read", *files[:3], "--shortlist", S_, "--json", O2); gone_ = refuses(lambda: Q.accept(O1, KIND), "못 쓰게 된")
        chk(p.returncode == 3 and not os.path.exists(O2) and "모자란 것 4 개" in p.stdout and "eV]" not in p.stdout and "못 쓰게 바꿨다: " + os.path.basename(O1) in p.stdout and gone_, "⛔음성: 다시 찾은 세트를 빼고 다시 읽으면 값도 파일도 안 내고, 앞의 확정 기록을 못 쓰게 바꾼다")
        p = call("read", *files, "--shortlist", S_, "--json", O2); p2 = call("read", *files[:3]); p3 = call("read", files[0], O1, "--shortlist", S_, "--json", O1 + "x"); chk(p.returncode == 0 and Q.accept(O2, KIND)["말"] == d["말"] and p2.returncode == 2 and "--shortlist" in p2.stderr and p3.returncode == 2 and Q.accept(O2, KIND), "명령 줄: 다 모아 다시 읽으면 새 확정 기록이 선다 · ⛔음성: 잘못 준 파일은 거부하고 앞 기록은 그대로 둔다")
    finally:
        shutil.rmtree(T)
    print(f"  zn_chain selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["read", "keep"]); ap.add_argument("files", nargs="+"); ap.add_argument("--json"); ap.add_argument("--shortlist"); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--to"); ap.add_argument("--only", nargs="+"); ap.add_argument("--reading")
    a = ap.parse_args()
    if a.cmd == "keep" and not (a.work and a.to):
        ap.error("keep 에는 --work 와 --to 가 있어야 한다")
    if a.cmd == "read" and not a.shortlist:
        ap.error("read 에는 --shortlist 가 있어야 한다 (shortlist_check.py … --json 이 쓴 것)")
    try:
        Q.ledger(); docs = [json.load(open(f, encoding="utf-8")) for f in a.files]; known = sets()
        if a.cmd == "keep":
            idx = keep(docs, a.work, a.to, only=a.only, said=(os.path.basename(a.reading), Q.sha(a.reading), Q.accept(a.reading, KIND)) if a.reading else None)
            print(f"구조 {sum('파일' in x for x in idx.values())} 개를 {a.to} 에 모았다" + "".join(f"\n  {n}: {x['없음']}" for n, x in idx.items() if "없음" in x)); return 0
        r = read(docs, known, short=json.load(open(a.shortlist, encoding="utf-8")))
    except Refuse as x:
        print(f"⛔ {x}"); return 2
    print("\n".join(show(r))); seals = {known[d["seal_sha256"]][0]: d["seal_sha256"] for d in docs if d.get("seal_sha256") in known}
    if "표_eV" not in r:
        if a.json:                                                        # 덜 끝난 자료로 다시 읽었다 — 앞의 확정 기록을 못 쓰게 바꾼다 (규칙 2). 값의 파일은 쓰지 않는다
            for f in Q.void(os.path.dirname(os.path.abspath(a.json)), "zn_step2_chain_reading_", KIND, seals, r["말"]):
                print(f"  ⚠ 앞의 확정 기록을 못 쓰게 바꿨다: {f}")
        return 3
    if a.json:
        Q.dump(a.json, Q.close(dict(r, 정한_것="카드 4 절 '2 단계' · 개정 1 ③ (D-2026-12-24-zn-binder-cluster-amend1) · 읽는 법은 개정 10 (" + Q.RULE + ")"), KIND, seals, [*a.files, a.shortlist]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
