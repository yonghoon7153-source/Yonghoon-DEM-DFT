#!/usr/bin/env python3
"""zn_chain.py — Zn 배터리 2 단계의 판정: PAA 사슬을 얼마나 길게 잡아야 하나 (카드 4 절 '2 단계' · 개정 1 ③). 표준 라이브러리만 쓴다.

  python3 tools/zn/zn_chain.py read <zn_funnel.py read 가 쓴 JSON …> [--json F]
  python3 tools/zn/zn_chain.py keep <같은 JSON …> --work <풀어 둔 작업 폴더 …> --to <새 폴더>     종마다 고른 구조 (이완이 끝난 것) 를 한곳에 모은다
      [--only <종 …>]   이 종들만 — 다 끝났고 훑기 폭의 규칙까지 채운 종이면 다른 종을 기다리지 않는다 (값은 안 찍는다)
  python3 tools/zn/zn_chain.py --selftest

내는 것 (사슬 1 · 2 · 3 · 라세모 하나 · –COOH 와 –COO⁻ 따로)
  교환 ΔG = G([Zn(H₂O)₅L]) + G(H₂O) − G([Zn(H₂O)₆]²⁺) − G(L) + 0.103 eV (나온 물의 농도 몫) · 음수 = 물보다 토막 쪽이 좋다. 물 다섯 + 둘째 껍질 하나를 처음 상태로 센 값을 나란히.
  I₃⁻ 결합 E = E(토막 · I₃⁻) − E(토막) − E(I₃⁻) · 음수 = 붙는다.
판정 (결과 전에 정한 것): 사슬 2 → 3 의 변화가 다섯 (교환 ΔG 둘 · 그 둘의 차 · I₃⁻ 결합 둘) 다 0.05 eV 안이면 사슬 3 으로 굳힌다. 하나라도 넘으면 사슬 4 를 더한다.
  · 사슬 4 의 세트까지 주면 카드의 원래 규칙 (3 → 4) 으로 판정한다: 같은 다섯이 다 0.05 eV 안이면 사슬 3 으로 굳히고, 하나라도 넘으면 사슬 5 를 더한다. 사슬 4 의 종이 하나라도 들어 있으면 여섯이 다 끝나야 판정한다.
  · 카드의 '바인더 차' 를 이렇게 읽는다: 2 단계에서 셈하는 것은 PAA 뿐이라 –COO⁻ 와 –COOH 의 차다. PVDF · 셀룰로스는 사슬 길이를 안 바꾸니 그쪽과의 차가 변하는 양은 교환 ΔG 가 변하는 양과 같다.
  · 종마다 두 묶음의 최저 차 (카드의 고르기) 가 0.05 eV 를 넘는데 시작을 두 배로 안 늘렸으면 판정하지 않는다. 두 배로 늘린 종은 폭을 값 옆에 적고 간다. 한 종이 세트 둘에 있으면 (두 배로 늘린 것) 더 낮은 G 를 쓰고 폭은 시작이 많은 쪽 것이다.
  · 폭을 못 잰 종 (한 묶음에 남은 구조가 없는 것) 이 있어도 판정하지 않는다 — 손으로 본다. 두 배로 늘렸어도 같다 (12-30 · 결과 전에 더했다: 지어낸 기록을 넣어 보니 폭이 없으면 조용히 지나갔다).
  · I₃⁻ 가 떨어져 나간 종은 결합 칸이 '안 붙음' 이다. 사슬 2 와 3 이 다 안 붙으면 같은 결과로 보고, 하나만 안 붙으면 문턱을 넘은 것으로 센다 (12-28 · 결과 전에 정했다).
  · 종이 하나라도 안 끝났으면 **값을 하나도 찍지 않는다** — 사슬 1 의 값만 먼저 보고 규칙을 손대지 않으려고 (첫 묶음의 판독 기록에 적은 약속).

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
REPO = os.path.dirname(os.path.dirname(HERE))
RAW0 = os.path.join(REPO, "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542")
EV, W_STD, LIMIT = 27.211386245988, 0.1031, 0.05                          # Eh → eV · 물 55.34 M (RT ln 55.34 · 카드 2 절 '표준 상태') · 문턱 (카드 4 절 · 개정 1 ③)
CHAIN = {1: "paa1", 2: "paa2r", 3: "paa3rr"}
STATE = {"h": "–COOH", "m": "–COO⁻"}
FOUR = {4: "paa4rrr"}                                                     # 2 → 3 이 문턱을 넘었을 때만 더하는 사슬
NEED, MORE = ([f"{p}{c}_{s}" for c in cs.values() for s in STATE for p in ("", "zn_", "i3_")] for cs in (CHAIN, FOUR)); NEED.insert(0, "i3")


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
            if r["종"] not in NEED + MORE:
                raise Refuse(f"{name}: 이 판정에 없는 종 {r['종']}")
            if r["남은_잡"]:
                todo.append(f"{r['종']} ({name})"); continue
            a = r.get("답"); w = ((r.get("고른_것") or {}).get("카드") or {}).get("훑기_폭_eV")
            if a and any(x is not None and not (isinstance(x, (int, float)) and math.isfinite(x)) for x in (a["E"], a["G"], w)) or a and (a["E"] is None or a["G"] is None and r["종"] != "i3"):
                raise Refuse(f"{r['종']}: 답의 에너지나 훑기 폭이 수가 아니다 — 손으로 본다")
            gone = not a and r["종"].startswith("i3_") and bool(r.get("버린_것")) and all("i3_away" in x for x in r["버린_것"].values())
            if not a and not gone:
                raise Refuse(f"{r['종']}: 남은 구조가 없다 ({'; '.join(list((r.get('버린_것') or {}).values())[:2]) or '까닭 없음'}) — 손으로 본다")
            new, old = {"E": a and a["E"], "G": a and a["G"], "폭": w, "K": K[r["종"]], "세트": name, "떨어짐": gone, "이름표": a and a.get("이름표"), "잡": a and a.get("잡"), "봉인": d["seal_sha256"]}, got.get(r["종"])
            if old:                                                       # 두 배로 늘린 종: 낮은 G · 폭은 시작이 많은 쪽
                if old["K"] == new["K"]:
                    raise Refuse(f"{r['종']}: 시작 수가 같은 세트 둘에 있다 ({old['세트']} · {name})")
                many = max(old, new, key=lambda x: x["K"]); low = min((x for x in (old, new) if x["G"] is not None), key=lambda x: x["G"], default=many)
                new = dict(low, 폭=many["폭"], K=many["K"], 두배=True, 세트=f"{old['세트']} + {name}")
            got[r["종"]] = new
    want = NEED + MORE * any(r["종"] in MORE for d in docs for r in d["species"])      # 사슬 4 는 하나라도 들어오면 여섯이 다 있어야 한다
    return got, todo + [f"{n} (판독 없음)" for n in want if n not in got and not any(t.startswith(n + " (") for t in todo)]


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
    d["그 둘의 차 (–COO⁻ − –COOH)"] = d["교환 ΔG –COO⁻"] - d["교환 ΔG –COOH"]
    for s in STATE:
        x, y = t[a, s]["I3_결합_E"], t[b, s]["I3_결합_E"]
        d[f"I₃⁻ 결합 {STATE[s]}"] = "둘 다 안 붙음" if x is y is None else "하나만 붙음" if None in (x, y) else y - x
    return d


def verdict(t, wide, blind=()):
    """→ (말, 그 판정에 쓴 변화의 줄). wide = 두 배로 늘려야 하는 종 · blind = 훑기 폭을 못 잰 종. 사슬 4 의 값이 있으면 3 → 4, 없으면 2 → 3."""
    a = 3 if (4, "h") in t else 2; d = change(t, a, a + 1)
    over = [k for k, x in d.items() if x == "하나만 붙음" or not isinstance(x, str) and abs(x) > LIMIT]
    if blind:
        return "아직 — 훑기 폭을 못 잰 종이 있다 (한 묶음에 남은 구조가 없다 · 손으로 본다): " + " · ".join(blind), d
    if wide:
        return "아직 — 시작을 두 배로 늘릴 종이 있다: " + " · ".join(wide), d
    return (f"사슬 {a + 2} 를 더한다 — 문턱 (0.05 eV) 을 넘은 것: " + " · ".join(over) if over else f"사슬 3 으로 굳힌다 — '사슬 {a} → {a + 1} 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다"), d


def read(docs, known=None, w=None):
    v, todo = merge(docs, known or sets())
    if todo:
        return {"말": "아직 — 안 끝난 종 " + f"{len(todo)} 개", "안_끝난_종": todo}
    wide = [f"{n} ({x['폭']:.3f} eV)" for n, x in v.items() if x["폭"] is not None and x["폭"] > LIMIT and not x.get("두배")]
    t = table(v, w or water()); blind = unmeasured(v); say, d = verdict(t, wide, blind)
    return {"말": say, "변화_2→3_eV": change(t, 2, 3), **({"변화_3→4_eV": d} if (4, "h") in t else {}), "표_eV": {f"사슬 {n} {STATE[s]}": x for (n, s), x in t.items()}, "두_배로_늘린_종": {n: {"폭_eV": x["폭"], "세트": x["세트"]} for n, x in v.items() if x.get("두배")}, "두_배로_늘려야_하는_종": wide, **({"폭을_못_잰_종": blind} if blind else {})}


def whole(f, want):
    """그 잡의 출력이 영수증의 것인가 — 올릴 때 이름을 가린 사본이면 원본 지문이 영수증과 같고, 사본의 지문이 목록과 같은가. 목록이 있으면 구조 파일도 목록과 같아야 한다."""
    w, j = os.path.split(os.path.dirname(f)); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    raw, up = ({ln[66:]: ln[:64] for ln in open(p, encoding="utf-8").read().splitlines()} if os.path.exists(p) else {} for p in (os.path.join(w, k) for k in ("RAW_SHA256SUMS", "SHA256SUMS")))
    if up and any(up.get(f"{j}/{j}{e}") != sha(f + e) for e in (".out", "_final.xyz")):
        return False
    return sha(f + ".out") == want or raw.get(f"{j}/{j}.out") == want is not None


def run_seal(w):
    """이 작업 폴더가 돌린 세트의 봉인 (러너의 기록). 앞 세트에서 끝난 잡을 옮겨 담은 폴더에는 영수증의 봉인이 앞 세트의 것인 잡이 섞여 있어서, 폴더가 어느 세트의 것인지는 영수증이 아니라 여기서 본다."""
    p = os.path.join(w, "RUNNER.json")
    return json.load(open(p, encoding="utf-8")).get("seal") if os.path.exists(p) else None


def keep(docs, works, dest, known=None, funnel=None, begin=None, only=None):
    """종마다 답으로 고른 구조 → <dest>/<종>.xyz + INDEX.json. 다 끝난 뒤에만 · 두 배로 늘린 종은 G 가 낮은 쪽 · 출력의 지문이 영수증과 다르면 멈춘다.
    앞 세트에서 옮겨 온 잡은 두 세트의 시작 구조가 글자까지 같을 때만 받고, 어느 세트에서 돌았는지를 적는다. only = 이 종들만 (답이 굳었으면 나머지를 기다리지 않는다)."""
    known = known or sets()
    v, todo = merge(docs, known)
    if only:
        if set(only) - set(NEED + MORE):
            raise Refuse(f"이 판정에 없는 종: {' '.join(sorted(set(only) - set(NEED + MORE)))}")
        todo = settled(v, todo, only); v = {n: v[n] for n in only if n in v}
    if todo:
        raise Refuse(f"안 끝난 종이 {len(todo)} 개다 — {todo[0]}")
    if os.path.exists(dest):
        raise Refuse(f"{dest} 가 이미 있다 — 새 폴더에 쓴다")
    funnel = funnel or (lambda name: {s["name"]: s for s in json.load(open(os.path.join(REPO, "db/inputs", name, "FUNNEL.json"), encoding="utf-8"))["species"]})
    begin = begin or (lambda name, n, tag: open(os.path.join(REPO, "db/inputs", name, "starts", f"{n}__{tag}.xyz"), "rb").read())
    out, idx, sha = {}, {}, lambda b: hashlib.sha256(b).hexdigest()
    for n, x in v.items():
        if x["떨어짐"]:
            idx[n] = {"없음": "I₃⁻ 가 붙어 있지 않았다"}; continue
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
        if r.get("state") != "done" or not os.path.exists(f + "_final.xyz") or not whole(f, r.get("out_sha256")):
            raise Refuse(f"{job}: 끝난 잡이 아니거나 출력 · 구조가 영수증이나 올린 지문과 다르다")
        L = open(f + "_final.xyz", encoding="utf-8").read().split("\n"); k = int(L[0]); s = funnel(name)[n]
        body = "\n".join([str(k), f"{n} {job} {name} ORCA 6.1.1 r2SCAN-3c {s['env']}"] + [ln.rstrip() for ln in L[2:2 + k]]) + "\n"
        if len([ln for ln in L[2:2 + k] if len(ln.split()) == 4]) != k:
            raise Refuse(f"{job}: 구조 파일의 줄 수가 모자란다")
        out[n] = body; idx[n] = {"파일": n + ".xyz", "세트": name, "잡": job, "전하": s["q"], "용매": s["env"], "출력_sha256": r["out_sha256"], "파일_sha256": sha(body.encode()), **({"돌린_세트": ran} if ran != name else {})}
    os.makedirs(dest)
    for n, b in out.items():
        open(os.path.join(dest, n + ".xyz"), "w", encoding="utf-8").write(b)
    open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8").write(json.dumps({"schema": "zn_relaxed/v1", "_설명": "종마다 자유 에너지가 가장 낮은 구조 (이완이 끝난 것). 에너지는 여기 없다 — 판독 JSON 이 정본이다.", "_도구": "tools/zn/zn_chain.py keep", **({"일부": "사슬 길이의 판정 전에 이 종들만 모았다"} if only else {}), "종": idx}, ensure_ascii=False, indent=1) + "\n")
    return idx


def show(r):
    if "표_eV" not in r:
        return ["→ " + r["말"]] + ["  " + x for x in r["안_끝난_종"]] + ["  (값은 다 모인 뒤에 한꺼번에 낸다)"]
    f = lambda x: " 안 붙음" if x is None else f"{x:+8.3f}"
    L = ["사슬 · 상태            교환 ΔE   교환 ΔG   (5+1 로)   I₃⁻ 결합   훑기 폭 (토막 · Zn · I₃⁻)   [eV]"]
    L += [f"  {k:<16s} " + "  ".join(f(x[c]) for c in ("교환_ΔE", "교환_ΔG", "교환_ΔG_5+1", "I3_결합_E")) + "    " + " · ".join("—" if y is None else f"{y:.3f}" for y in x["폭"].values()) for k, x in r["표_eV"].items()]
    for j in ("2 → 3", "3 → 4"):
        if (d := r.get(f"변화_{j.replace(' ', '')}_eV")) is not None:
            L += [f"사슬 {j} 의 변화"] + [f"  {k:<26s} " + (x if isinstance(x, str) else f"{x:+.3f}") for k, x in d.items()]
    return L + [f"  ⚠ 두 배로 늘린 {n}: 두 묶음의 최저 차 " + ("를 못 쟀다" if x["폭_eV"] is None else f"{x['폭_eV']:.3f} eV" + (" — 아직 문턱을 넘는다 · 값 옆에 적는다" if x["폭_eV"] > LIMIT else "")) for n, x in r["두_배로_늘린_종"].items()] + \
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
    known = {"a" * 64: ("zn_step2A", {n: 120 for n in NEED if "2r" not in n}), "b" * 64: ("zn_step2B", {n: 120 for n in NEED if "2r" in n}), "c" * 64: ("zn_step2C", {"zn_paa3rr_m": 240}), "f" * 64: ("zn_step2F", dict.fromkeys(MORE, 120))}

    def rec(n, e, g, wid=0.01, left=(), drop=None):
        return {"종": n, "고른_것": {} if n == "i3" else {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": wid}}, "버린_것": drop or {}, "답": None if drop else {"이름표": "A1", "E": e, "G": g}, "남은_잡": list(left)}

    def world(ex=None, bind=None, **kw):
        """ex · bind = {(사슬, 상태): eV} 로 값을 정해 놓고 에너지를 거꾸로 만든다 (–COO⁻ 는 더 세게 · 사슬마다 조금 다르게)."""
        ex = {**{(1, "h"): 0.10, (2, "h"): 0.06, (3, "h"): 0.03, (1, "m"): -0.50, (2, "m"): -0.44, (3, "m"): -0.41}, **(ex or {})}
        bind = {**{(n, s): {"h": -0.12, "m": 0.05}[s] - 0.01 * n for n in (*CHAIN, 4) for s in STATE}, **(bind or {})}
        R = [rec("i3", -893.0, None)]
        for (n, s), x in ex.items():
            c, L = f"{({**CHAIN, **FOUR})[n]}_{s}", -300.0 * n - (0.5 if s == "h" else 0.0); gL = L + 0.1 * n
            R += [rec(c, L, gL), rec("zn_" + c, L + w["w6"][0] - w["h2o"][0] + (x - 0.2) / EV, gL + w["w6"][1] - w["h2o"][1] + (x - W_STD) / EV), rec("i3_" + c, None if bind[n, s] is None else L - 893.0 + bind[n, s] / EV, None if bind[n, s] is None else L - 893.0,
                  drop={"opt A1": "꼴이 바뀜 (i3_away)"} if bind[n, s] is None else None)]
        R = [dict(r, **kw.get(r["종"], {})) for r in R]
        return [{"schema": "zn_funnel_read/v1", "seal_sha256": k * 64, "species": [r for r in R if {"b": "2r", "f": "4rrr"}.get(k, "") in r["종"] and (k != "a" or not re.search("2r|4rrr", r["종"]))]} for k in ("abf" if any(n == 4 for n, _ in ex) else "ab")]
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
    c_ = read(world(calm, {(2, "m"): None}), known, w); chk(c_["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] == "하나만 붙음" and near(c_["변화_2→3_eV"]["I₃⁻ 결합 –COOH"], -0.01), "I₃⁻ 가 짧은 쪽에서만 떨어져도 '하나만' · 변화의 부호는 긴 것 − 짧은 것")
    # 사슬 4 — 카드의 원래 규칙 (3 → 4). 2 → 3 이 문턱을 넘은 세계에서 시작한다
    jump = {(2, "h"): 0.20, (3, "h"): 0.05, (3, "m"): -0.43, (4, "h"): 0.06, (4, "m"): -0.45}; y = read(world(jump), known, w); y2 = read(world({**jump, (4, "h"): 0.13}), known, w); y3 = read(world(jump, {(4, "m"): None}), known, w)
    chk(y["말"] == "사슬 3 으로 굳힌다 — '사슬 3 → 4 의 변화가 문턱 (0.05 eV) 안이다' 로만 쓴다" and near(y["변화_3→4_eV"]["교환 ΔG –COOH"], 0.01) and near(y["변화_2→3_eV"]["교환 ΔG –COOH"], -0.15) and near(y["표_eV"]["사슬 4 –COO⁻"]["교환_ΔG"], -0.45) and "사슬 3 → 4 의 변화" in show(y) and "변화_3→4_eV" not in r,
        "사슬 4: 3 → 4 의 변화가 다 문턱 안이면 사슬 3 으로 굳힌다 (2 → 3 이 넘었어도)")
    chk(y2["말"] == "사슬 5 를 더한다 — 문턱 (0.05 eV) 을 넘은 것: 교환 ΔG –COOH · 그 둘의 차 (–COO⁻ − –COOH)" and y3["말"].startswith("사슬 5") and "I₃⁻ 결합 –COO⁻" in y3["말"], "사슬 4: 3 → 4 도 넘으면 사슬 5 를 더한다")
    half = world(jump); half[2] = dict(half[2], species=[x for x in half[2]["species"] if not x["종"].startswith("i3_")]); y4 = read(half, known, w); y5 = read(world(jump, i3_paa4rrr_h={"고른_것": {"카드": {"훑기_폭_eV": 0.07}}}), known, w)
    chk("표_eV" not in y4 and y4["안_끝난_종"] == ["i3_paa4rrr_h (판독 없음)", "i3_paa4rrr_m (판독 없음)"] and y5["말"].startswith("아직") and "i3_paa4rrr_h (0.070 eV)" in y5["말"], "⛔음성: 사슬 4 의 종이 덜 왔거나 훑기 폭이 넓으면 판정하지 않는다")
    # 두 배로 늘린 종
    q = world(calm, zn_paa3rr_m={"고른_것": {"카드": {"훑기_폭_eV": 0.068}}}); r = read(q, known, w)
    chk(r["말"].startswith("아직") and "zn_paa3rr_m (0.068 eV)" in r["말"], "⛔음성: 두 묶음이 0.05 eV 넘게 다른데 시작을 안 늘렸으면 판정하지 않는다")
    base = next(x for x in q[0]["species"] if x["종"] == "zn_paa3rr_m")["답"]
    more = lambda dg, wid: q + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [rec("zn_paa3rr_m", base["E"] + dg / EV, base["G"] + dg / EV, wid)]}]
    r1, r2, r3 = read(more(-0.02, 0.01), known, w), read(more(0.02, 0.01), known, w), read(more(-0.02, 0.07), known, w)
    chk(near(r1["표_eV"]["사슬 3 –COO⁻"]["교환_ΔG"], -0.45) and near(r2["표_eV"]["사슬 3 –COO⁻"]["교환_ΔG"], -0.43) and r1["표_eV"]["사슬 3 –COO⁻"]["폭"]["Zn"] == r2["표_eV"]["사슬 3 –COO⁻"]["폭"]["Zn"] == 0.01 and r1["말"].startswith("사슬 3"), "두 배로 늘린 종: 낮은 G 를 쓰고 폭은 시작이 많은 쪽 것")
    chk(r3["말"].startswith("사슬 3") and "값 옆에 적는다" in "\n".join(show(r3)) and "값 옆에" not in "\n".join(show(r1)), "두 배로도 넓으면 한 번 더 늘리지 않고 폭을 값 옆에 적는다")
    # 확인할 수 없는 기록 (12-30: 폭이 없거나 수가 아니면 '굳힌다' 고 하던 것)
    wid = lambda x: {"고른_것": {"줄임": {"훑기_폭_eV": 0.0}, "카드": {"훑기_폭_eV": x}}}; n0 = read(world(calm, zn_paa3rr_m=wid(None)), known, w); n1 = read(world(calm, paa1_h={"고른_것": {}}), known, w); n2 = read(more(-0.02, None), known, w)
    chk(all(x["말"].startswith("아직") and "못 잰" in x["말"] for x in (n0, n1, n2)) and n0["폭을_못_잰_종"] == n2["폭을_못_잰_종"] == ["zn_paa3rr_m"] and n1["폭을_못_잰_종"] == ["paa1_h"] and "폭을_못_잰_종" not in r1 and "를 못 쟀다" in "\n".join(show(n2)), "⛔음성: 한 묶음이 비어 훑기 폭을 못 잰 종이 하나라도 있으면 (두 배로 늘렸어도) 굳히지 않는다")
    off = lambda n: {n: {"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)"}, **wid(None)}}; n3 = read(world(calm, {(2, "m"): None, (3, "m"): None}, **off("i3_paa2r_m"), **off("i3_paa3rr_m")), known, w)
    chk(n3["말"].startswith("사슬 3") and "폭을_못_잰_종" not in n3, "다 떨어져 나간 I₃⁻ 종에는 잴 폭이 없다 — 못 잰 것으로 세지 않는다")
    nan = float("nan"); A = lambda **k: {"답": {**base, **k}}
    chk(all(refuses(lambda x=x: read(world(calm, zn_paa3rr_m=x), known, w), "수가 아니다") for x in (wid(nan), A(G=nan), A(E=nan), A(E=float("inf")), A(G=None), A(E=None), A(E="-1"))) and read(world(calm), known, w)["말"].startswith("사슬 3"), "⛔음성: 에너지나 폭이 수가 아니거나 비었으면 거부 (i3 의 G 만 없어도 된다)")
    chk(settled(merge(world(calm, zn_paa3rr_m=wid(None)), known)[0], [], ["zn_paa3rr_m", "paa3rr_m"]) == ["zn_paa3rr_m (훑기 폭을 못 쟀다)"] and not settled(merge(world(calm, zn_paa3rr_m=wid(None)), known)[0], [], ["paa3rr_m"]), "⛔음성: 폭을 못 잰 종은 '답이 굳은 종' 이 아니다 (먼저 모으기에서도)")
    # 안 끝남 · 거부
    late = read(world(paa2r_h={"남은_잡": ["A3 진동"], "답": None}), known, w); txt = "\n".join(show(late))
    chk("표_eV" not in late and late["안_끝난_종"] == ["paa2r_h (zn_step2B)"] and "eV" not in txt and "한꺼번에" in txt, "⛔음성: 한 종이라도 안 끝났으면 값을 하나도 안 찍는다")
    chk(len(read(world()[:1], known, w)["안_끝난_종"]) == 6, "⛔음성: 세트 하나가 빠지면 그 여섯 종을 안 끝난 것으로 적는다")
    chk(refuses(lambda: read([dict(world()[0], seal_sha256="d" * 64)], known, w), "모르는 세트") and refuses(lambda: read(world() + world()[:1], known, w), "시작 수가 같은") and refuses(lambda: read(world(zn_paa1_h={"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (cn5_l1)"}}), known, w), "손으로 본다"),
        "⛔음성: 모르는 세트 · 같은 종이 두 번 · 남은 구조가 없는 종은 거부")
    chk(refuses(lambda: read(world(i3_paa1_m={"답": None, "버린_것": {"opt A1": "꼴이 바뀜 (i3_away)", "opt A2": "이완이 덜 끝남"}}), known, w), "손으로 본다"), "⛔음성: 떨어진 것과 계산이 안 된 것이 섞이면 '안 붙음' 으로 적지 않는다")
    chk(refuses(lambda: read(world(i3_paa1_m={"답": None}), known, w), "손으로 본다") and refuses(lambda: read(world() + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [rec("zn_pvdf", -1.0, -1.0)]}], known, w), "없는 종"),
        "⛔음성: 까닭 없이 답이 없는 종 · 이 판정에 없는 종은 거부")
    # 고른 구조 모으기 — 가짜 작업 폴더에서
    import shutil
    import tempfile
    T = tempfile.mkdtemp(prefix="zn_chain_")
    try:
        spec = lambda name: {n: {"q": len(n) - 9, "env": "gas" if n == "paa1_h" else "smd"} for n in NEED}

        def folders(docs, tag="A1", kind="opt"):
            """판독이 고른 잡마다 끝난 폴더를 짓는다 (세트마다 작업 폴더 하나)."""
            W = []
            for d in docs:
                w_ = os.path.join(T, f"w{len(os.listdir(T))}"); W.append(w_); os.makedirs(w_)
                for r_ in d["species"]:
                    if r_["답"]:
                        j = f"{r_['종']}__{tag}_{kind}"; o = f"{j} {d['seal_sha256'][:1]}".encode(); os.makedirs(f"{w_}/{j}")
                        open(f"{w_}/{j}/{j}.out", "wb").write(o); open(f"{w_}/{j}/{j}_final.xyz", "w").write(f"1\nx\n  H 0.0 0.0 {ord(d['seal_sha256'][0])}.0\n")
                        json.dump({"state": "done", "seal_sha256": d["seal_sha256"], "out_sha256": hashlib.sha256(o).hexdigest()}, open(f"{w_}/{j}/receipt.json", "w"))
                json.dump({"seal": d["seal_sha256"]}, open(f"{w_}/RUNNER.json", "w"))
            return W
        q = world(calm); W = folders(q); new = lambda: os.path.join(T, f"to{len(os.listdir(T))}")
        a = new(); I = keep(q, W, a, known, spec); x = open(a + "/zn_paa3rr_m.xyz").read().split("\n")
        chk(set(I) == set(NEED) and sorted(os.listdir(a)) == sorted(["INDEX.json"] + [n + ".xyz" for n in NEED]) and x[0] == "1" and x[1].startswith("zn_paa3rr_m zn_paa3rr_m__A1_opt zn_step2A") and "E" not in json.dumps(I["zn_paa3rr_m"]).split(), "모으기: 종마다 고른 구조 하나와 출처 (에너지는 없다)")
        chk(all((I[n]["전하"], I[n]["용매"]) == (len(n) - 9, "gas" if n == "paa1_h" else "smd") and I[n]["파일_sha256"] == hashlib.sha256(open(f"{a}/{n}.xyz", "rb").read()).hexdigest() and I[n]["출력_sha256"] != I[n]["파일_sha256"] for n in NEED) and
            open(a + "/paa1_h.xyz").read().split("\n")[1].endswith(" gas"), "모으기: 전하 · 용매는 세트의 것 · 파일의 지문은 쓴 파일의 것")
        low, up = more(-0.02, 0.01), more(0.02, 0.01)
        a1, a2 = (keep(m, folders(m), new(), known, spec)["zn_paa3rr_m"]["세트"] for m in (low, up))
        chk((a1, a2) == ("zn_step2C", "zn_step2A"), "모으기: 두 배로 늘린 종은 자유 에너지가 낮은 쪽의 세트에서")
        g = world(calm, {(2, "m"): None, (3, "m"): None}); I = keep(g, folders(g), new(), known, spec)
        chk("없음" in I["i3_paa3rr_m"] and "파일" in I["i3_paa1_m"], "모으기: I₃⁻ 가 떨어진 종은 없다고 적는다")
        z = [dict(d, species=[dict(r_, 답=dict(r_["답"], 잡="pf")) if r_["종"] == "paa1_h" else r_ for r_ in d["species"]]) for d in q]; W2 = folders(z); os.rename(W2[0] + "/paa1_h__A1_opt", W2[0] + "/paa1_h__A1_po")
        for f_ in os.listdir(W2[0] + "/paa1_h__A1_po"):
            os.rename(f"{W2[0]}/paa1_h__A1_po/{f_}", f"{W2[0]}/paa1_h__A1_po/{f_.replace('_opt', '_po')}")
        chk(keep(z, W2, new(), known, spec)["paa1_h"]["잡"] == "paa1_h__A1_po", "모으기: 허수 모드로 민 종은 밀어서 이완한 구조를 쓴다")
        chk(refuses(lambda: keep(q, W, a, known, spec), "이미 있다") and refuses(lambda: keep(q, W[:1], new(), known, spec), "0 개다") and refuses(lambda: keep(q, W + W[:1], new(), known, spec), "2 개다") and refuses(lambda: keep(world(paa2r_h={"남은_잡": ["A3 진동"], "답": None}), W, new(), known, spec), "안 끝난"),
            "⛔음성: 있는 폴더 · 잡의 폴더가 없거나 둘 · 안 끝난 종이면 거부")
        bad_ = f"{W[0]}/paa1_h__A1_opt/paa1_h__A1_opt"; open(bad_ + ".out", "a").write("x"); k1 = refuses(lambda: keep(q, W, new(), known, spec), "영수증이나")
        W3 = folders(q); f_ = f"{W3[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, seal_sha256="e" * 64), open(f_, "w")); k2 = refuses(lambda: keep(q, W3, new(), known, spec), "모르는 세트다")
        W4 = folders(q); open(f"{W4[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz", "w").write("2\nx\n H 0 0 0\n"); k3 = refuses(lambda: keep(q, W4, new(), known, spec), "줄 수가")
        chk(k1 and k2 and k3, "⛔음성: 출력이 영수증과 다르거나 · 다른 세트의 폴더거나 · 구조가 잘렸으면 거부")
        # 몇 종만 먼저 모으기 — 다른 종 (i3_paa3rr_m) 이 안 끝났어도 된다
        few = ["paa3rr_m", "zn_paa3rr_m"]; q9 = world(calm, i3_paa3rr_m={"남은_잡": ["A1 이완"], "답": None}); W9 = folders(q9); a9 = new(); I = keep(q9, W9, a9, known, spec, only=few)
        chk(list(I) == few and sorted(os.listdir(a9)) == ["INDEX.json", "paa3rr_m.xyz", "zn_paa3rr_m.xyz"] and "일부" in json.load(open(a9 + "/INDEX.json")) and "일부" not in json.load(open(a + "/INDEX.json")) and refuses(lambda: keep(q9, W9, new(), known, spec), "안 끝난"), "모으기 --only: 그 종들이 끝났으면 다른 종을 기다리지 않는다")
        w1 = world(calm, zn_paa3rr_m={"고른_것": {"카드": {"훑기_폭_eV": 0.068}}}); w2 = w1 + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [rec("zn_paa3rr_m", -3000.0, -3000.0, 0.09)]}]; w3 = w1 + [{"schema": "zn_funnel_read/v1", "seal_sha256": "c" * 64, "species": [dict(rec("zn_paa3rr_m", 0.0, 0.0), 남은_잡=["A1 이완"], 답=None)]}]
        chk(refuses(lambda: keep(w1, folders(w1), new(), known, spec, only=few), "두 배 세트가 없다") and refuses(lambda: keep(w3, folders(w1), new(), known, spec, only=few), "zn_paa3rr_m (zn_step2C)") and list(keep(w2, folders(w2), new(), known, spec, only=few)) == few
            and refuses(lambda: keep(q9, W9, new(), known, spec, only=["i3_paa3rr_m"]), "안 끝난") and refuses(lambda: keep(q9, W9, new(), known, spec, only=["zn_pvdf"]), "없는 종") and refuses(lambda: keep(q9[1:], W9, new(), known, spec, only=few), "판독 없음"),
            "⛔음성: --only 의 종이 안 끝났거나 · 훑기 폭이 넓은데 두 배 세트가 없거나 덜 끝났거나 · 없는 종이면 거부 (두 배로도 넓은 것은 받는다)")
        # 앞 세트에서 끝난 잡을 옮겨 담은 폴더 (12-28 gabia 의 둘째 묶음이 이렇다): 영수증의 봉인은 앞 세트의 것이다
        W8 = folders(q); f_ = f"{W8[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, seal_sha256="c" * 64), open(f_, "w"))
        I = keep(q, W8, new(), known, spec, lambda *k: b"same"); c1 = (I["paa1_h"]["세트"], I["paa1_h"].get("돌린_세트")) == ("zn_step2A", "zn_step2C") and "돌린_세트" not in I["paa1_m"]
        c2 = refuses(lambda: keep(q, W8, new(), known, spec, lambda name, *k: name.encode()), "시작 구조가 이 세트의 것과 다르다")
        chk(c1 and c2, "모으기: 앞 세트에서 옮겨 온 잡은 시작 구조가 같으면 받고 돌린 세트를 적는다 · ⛔음성: 시작 구조가 다르면 거부")
        json.dump({"seal": "c" * 64}, open(W8[0] + "/RUNNER.json", "w")); c3 = refuses(lambda: keep(q, W8, new(), known, spec, lambda *k: b"same"), "0 개다"); os.remove(W8[0] + "/RUNNER.json")
        chk(c3 and refuses(lambda: keep(q, W8, new(), known, spec, lambda *k: b"same"), "0 개다"), "⛔음성: 다른 세트를 돌린 폴더거나 러너의 기록이 없으면 그 폴더를 안 쓴다")
        W6 = folders(q); f_ = f"{W6[0]}/paa1_h__A1_opt/receipt.json"; r_ = json.load(open(f_)); json.dump(dict(r_, state="failed"), open(f_, "w")); k7 = refuses(lambda: keep(q, W6, new(), known, spec), "끝난 잡이 아니거나")
        W7 = folders(q); os.remove(f"{W7[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz"); k8 = refuses(lambda: keep(q, W7, new(), known, spec), "끝난 잡이 아니거나")
        chk(k7 and k8, "⛔음성: 끝나지 않은 잡 · 구조가 없는 잡이면 거부")
        # 올린 사본: 출력에서 이름을 가려 지문이 영수증과 다르다 — 원본 · 사본의 지문 목록이 있으면 받는다
        W5 = folders(q); H = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
        for w_ in W5:
            js = sorted(j for j in os.listdir(w_) if "__" in j); raw_ = [f"{H(f'{w_}/{j}/{j}.out')}  {j}/{j}.out" for j in js]
            for j in js:
                open(f"{w_}/{j}/{j}.out", "ab").write(b" <host>")
            open(w_ + "/RAW_SHA256SUMS", "w").write("\n".join(raw_) + "\n"); open(w_ + "/SHA256SUMS", "w").write("".join(f"{H(f'{w_}/{j}/{j}{e}')}  {j}/{j}{e}\n" for j in js for e in (".out", "_final.xyz")))
        k4 = len(keep(q, W5, new(), known, spec)) == len(NEED); s5 = f"{W5[0]}/paa1_h__A1_opt/paa1_h__A1_opt_final.xyz"; b5 = open(s5).read()
        open(s5, "w").write(b5.replace("0.0", "0.1")); k5 = refuses(lambda: keep(q, W5, new(), known, spec), "올린 지문과 다르다"); open(s5, "w").write(b5)
        os.remove(W5[0] + "/RAW_SHA256SUMS"); k6 = refuses(lambda: keep(q, W5, new(), known, spec), "영수증이나")
        chk(k4 and k5 and k6, "모으기: 이름을 가린 사본은 원본 지문으로 받고, ⛔음성: 구조가 목록과 다르거나 원본 지문이 없으면 거부")
    finally:
        shutil.rmtree(T)
    # 진짜 저장소의 것 — 값은 안 본다
    K = sets(); names_ = {n for n, _ in K.values()}
    chk({"zn_step2a_2026_12_24", "zn_step2d_2026_12_28", "zn_step2e_2026_12_28"} <= names_ and set(NEED) == {s for n, k in K.values() if n in ("zn_step2a_2026_12_24", "zn_step2d_2026_12_28") for s in k}, "봉인된 세트 둘 (첫 묶음 · 둘째 묶음) 의 종이 이 판정에 드는 종과 똑같다")
    g = water(); chk(all(a < 0 and b < 0 and abs(a - b) < 0.5 for a, b in g.values()) and g["w6"][0] < g["h2o"][0], "0 단계의 물속 값 셋을 읽는다")
    print(f"  zn_chain selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["read", "keep"]); ap.add_argument("files", nargs="+"); ap.add_argument("--json"); ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--to"); ap.add_argument("--only", nargs="+")
    a = ap.parse_args()
    if a.cmd == "keep" and not (a.work and a.to):
        ap.error("keep 에는 --work 와 --to 가 있어야 한다")
    try:
        docs = [json.load(open(f, encoding="utf-8")) for f in a.files]
        if a.cmd == "keep":
            idx = keep(docs, a.work, a.to, only=a.only)
            print(f"구조 {sum('파일' in x for x in idx.values())} 개를 {a.to} 에 모았다" + "".join(f"\n  {n}: {x['없음']}" for n, x in idx.items() if "없음" in x)); return 0
        r = read(docs)
    except Refuse as x:
        print(f"⛔ {x}"); return 2
    print("\n".join(show(r)))
    if a.json and "표_eV" in r:
        open(a.json, "w", encoding="utf-8").write(json.dumps(dict(r, 입력=[os.path.basename(f) for f in a.files], 정한_것="카드 4 절 '2 단계' · 개정 1 ③ (D-2026-12-24-zn-binder-cluster-amend1)"), ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
