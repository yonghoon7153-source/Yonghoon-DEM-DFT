#!/usr/bin/env python3
"""zn_funnel.py — Zn 바인더 덩어리 계산 2 단계부터의 차례: 봉인한 시작 구조 → 단일점 → 고르기 → 이완 → 진동 → 종마다 가장 낮은 것. 표준 라이브러리만 쓴다.
잡 하나를 돌리는 일 (실행 입력 · MPI · 잠금 · 영수증 · 판독 · 양성자 이동 검사) 은 zn_orca.py 의 것을 그대로 쓴다.

  python3 tools/zn/zn_funnel.py build  <세트> --search <zn_search 결과 폴더…> [--both 종…] [--i3]     시작 구조를 모아 FUNNEL.json 을 쓰고 봉인한다
  python3 tools/zn/zn_funnel.py check  <세트> [--approved]                봉인 · 규칙 · 구조 대조 (--approved: 카드와 개정 1 의 비준까지)
  python3 tools/zn/zn_funnel.py run    <세트> --work W --orca /절대/orca [--species 종…] [--cap_h 시간] [--np_cap 12] [--min_np 4] [--retry] [--past_check]
  python3 tools/zn/zn_funnel.py status <세트> --work W                    감시 화면 (영수증만 읽는다)
  python3 tools/zn/zn_funnel.py read   <세트> --work W… [--json F] [--show]   종마다 고른 것 · 묶음의 최저 · 훑기 폭 · 두 규칙의 비교 (출력을 다시 읽는다 · 올린 사본도 된다 · 기계가 둘이면 폴더 둘). 화면에는 다 끝났는지만 찍고, 이름표와 폭은 --show 일 때만
  python3 tools/zn/zn_funnel.py --selftest

차례 (종마다 · 규칙 = RULE = 카드 개정 1 · 훑기의 시작 수와 넘기는 수도 여기 든다): ① 시작 구조 전부를 r2SCAN-3c · 물속 단일점으로 다시 세운다 ② 묶음마다 그 최저에서 sp_window 안의 것을 낮은 차례로 이완한다 (적어도 opt_min · 많아야 opt_max ·
  쓸 구조가 opt_min 이 안 되면 opt_max 까지 채운다) ③ 이완한 것 가운데 묶음마다 가장 낮은 것과, freq_window 안이면 둘째까지 진동 (같은 구조로 모인 것은 한 번만) ④ 허수 모드가 imag_limit 아래면 그 모드로 한 번 밀어 이완 · 진동을 다시.
  mode = both 인 종은 카드의 원래 고르기 (xTB 순위로 묶음마다 넷 · 이완한 것 모두 진동) 도 같이 돌려 두 규칙의 답을 견준다.
  줄인 규칙의 최저 G 가 카드 것보다 check_eV 넘게 높은 종이 하나라도 있으면 나머지 (mode = reduced) 를 시작하지 않고 멈춘다 (개정 1 ② · 사용자가 정한 뒤 --past_check).
  다음에 할 잡은 plan() 하나가 정한다 — 끝난 결과만 보고 정하므로 멈췄다 다시 붙여도 같은 차례로 이어지고, 읽을 때도 같은 함수가 고른 까닭을 다시 낸다.
종료 코드: 0 끝 · 2 시작 거부 · 3 기계가 바쁨 · 4 기술적으로 멈춤 (메모리 · MPI · 판 · 입력 · 모르는 오류 → 고친 뒤 --retry) · 5 규칙 · 상한에 걸려 멈춤.

⛔ 이 도구가 못 하는 것
  · 전역 최저를 찾지 않는다 — 봉인한 시작 가운데 정한 규칙으로 고른 가장 낮은 것이다. 얼마나 못 믿는지는 두 묶음의 최저 차 (훑기 폭) 로 본다.
  · 바인더의 순서를 말하지 않는다. 교환 · 결합 에너지의 식과 판정은 따로 낸다 (여기는 종마다의 E · G 까지).
  · 배위수가 다섯인 꼴 (물 하나가 둘째 껍질) 은 고르지 않는다 — 이완하다 그 꼴이 되면 '꼴이 바뀜' 으로 적고 뺀다.
  · 허수 모드는 한 번만 민다. 그래도 남으면 그 구조를 버리고 까닭을 적는다.
"""
import argparse
import hashlib
import os
import random
import re
import shutil
import signal
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_orca as Z  # noqa: E402
import zn_search as S  # noqa: E402
from zn_orca import EV, Refuse, dump, load, say  # noqa: E402
from zn_search import MAIN, n_atoms, parse_name, pattern, same, state_of  # noqa: E402
from zn_starts import dist, read_xyz, xyz_text  # noqa: E402

RULE = {"starts": {"L": 120, "ZnL": 480, "I3L": 120}, "pass": 24, "sp_window_eV": 0.15, "opt_min": 2, "opt_max": 4, "freq_window_eV": 0.05, "freq_max": 2, "card_top": 4, "check_eV": 0.02, "width_eV": 0.05, "push_A": 0.30}
AMEND = re.compile(r"D-\d{4}-\d\d-\d\d-zn-binder-cluster-amend1")
KIND = {"sp": ("r2e", "단일점"), "opt": ("r2o", "이완"), "fq": ("r2f", "진동"), "po": ("r2o", "밀어서 이완"), "pf": ("r2f", "밀어서 진동")}
Z.LEVELS.update({"r2e": {"kw": ["r2SCAN-3c", "TightSCF"], "freq": False, "이름": "r2SCAN-3c 단일점"},
                 "r2o": {"kw": ["r2SCAN-3c", "TightSCF", "TightOpt"], "freq": False, "이름": "r2SCAN-3c 이완"},
                 "r2f": {"kw": ["r2SCAN-3c", "TightSCF"], "freq": True, "이름": "r2SCAN-3c 진동"}})
SOFT = {"scf", "noopt", "composition", "proton", "imag"}      # 이 까닭이면 그 구조만 버린다. 나머지 (메모리 · MPI · 판 · 입력 · 꺼짐 · 모르는 오류) 는 계산이 안 된 것이라 멈춘다 — 조용히 빼지 않는다
CHANGED = "출력 파일이 영수증을 쓴 뒤 바뀌었다"                    # zn_orca.read_job 이 적는 글 (올린 사본에서만 목록으로 풀어 준다)
_parse = Z.parse_out


LAST = {}                                              # 바로 앞에 읽은 출력 (좌표 · 반지름) — 읽을 때의 더 깐깐한 확인 (Funnel.strict) 이 쓴다


def parse_any(text):
    """이완 낱말이 없는 입력 (단일점 · 진동만) 에는 수렴 줄 · 정류점 줄이 없다 → 마지막 에너지 · 마지막 좌표를 그 잡의 값으로 읽는다. 이완 잡은 그대로. 한 파일에 실행이 둘이거나 끝 표시 뒤에 셈이 더 있으면 정상 종료로 보지 않는다."""
    p = LAST["p"] = _parse(text); stop = "****ORCA TERMINATED NORMALLY****"
    if p["normal"] and (text.count(stop) != 1 or len(re.findall(r"^\s*INPUT FILE\s*$", text, re.M)) != 1 or "FINAL SINGLE POINT ENERGY" in text[text.index(stop):]):
        p["normal"] = False
    bang = next((x for x in p["echo"] or [] if x.startswith("!")), "")
    if bang and "opt" not in bang.lower() and p["normal"]:
        fs = re.findall(r"FINAL SINGLE POINT ENERGY\s+-?\d+\.\d+([^\n]*)", text)
        p.update(converged=True, E=p["E_last"], E_note=fs[-1].strip() if fs else "", geom=p["geom_last"])
    return p


Z.parse_out = parse_any                                # zn_orca.read_job 이 이 함수를 쓰게 한다 (그 파일은 도는 런이 지문으로 붙들고 있어 고치지 않는다)


def levels():
    return {k: " ".join(Z.LEVELS[v[0]]["kw"] + ["Freq"] * Z.LEVELS[v[0]]["freq"]) for k, v in KIND.items()}


# ── 세트 (봉인) ───────────────────────────────────────────────────────────────
def files(root):
    p = os.path.join(root, "starts")
    return ["FUNNEL.json"] + [f"starts/{n}" for n in sorted(os.listdir(p))]


def build(root, dirs, both=(), i3=False):
    """zn_search 결과 폴더들 → 세트. 주 꼴의 구조만 옮긴다."""
    if os.path.exists(os.path.join(root, "SHA256SUMS")):
        raise Refuse("이미 봉인된 세트다 — 새 폴더로 만든다")
    os.makedirs(os.path.join(root, "starts"), exist_ok=True)
    found = {}
    for d in dirs:
        for n in sorted(os.listdir(d)):
            f = os.path.join(d, n, "SEARCH.json")
            if os.path.exists(f):
                if n in found:
                    raise Refuse(f"{n}: 두 결과 폴더에 다 있다")
                found[n] = (os.path.join(d, n), load(f))
    if set(both) - set(found):
        raise Refuse(f"--both 의 종이 훑기 결과에 없다: {sorted(set(both) - set(found))}")
    out = []
    for n, (d, doc) in found.items():
        sp = parse_name(n)
        tags = []
        for t in doc["고른_것"]:
            if t["꼴"] != MAIN[sp["kind"]]:
                continue
            tags.append({"tag": t["이름표"], "batch": t["이름표"][0], "rank": t["묶음_순위"], "same_as": t["같은_구조"]})
            if not t["같은_구조"]:
                txt = open(os.path.join(d, t["file"]), encoding="ascii").read()
                if hashlib.sha256(txt.encode()).hexdigest() != t["sha256"]:
                    raise Refuse(f"{n} {t['이름표']}: 훑기 기록의 지문과 다르다")
                open(os.path.join(root, "starts", f"{n}__{t['이름표']}.xyz"), "w", encoding="ascii", newline="\n").write(txt)
        out.append({"name": n, "kind": sp["kind"], "q": sp["q"], "env": "smd18" if sp["kind"] == "I3L" else "smd", "main": MAIN[sp["kind"]],
                  "mode": "both" if n in both else "reduced", "K": doc["K_묶음마다"], "pass": doc["묶음마다_쓴_수"], "tags": tags})
    out.sort(key=lambda s: (s["mode"] != "both", n_atoms(parse_name(s["name"]))))      # 확인할 종 먼저 · 작은 것부터
    if i3:                                             # I₃⁻ 하나 — 결합 에너지의 기준 (이완만)
        open(os.path.join(root, "starts", "i3__R1.xyz"), "w", encoding="ascii", newline="\n").write(xyz_text([("I", [0.0, 0.0, z]) for z in (-2.93, 0.0, 2.93)], "I3- linear start"))
        out.insert(0, {"name": "i3", "kind": "ref", "q": -1, "env": "smd18", "main": "ref", "mode": "ref", "K": 1, "pass": 1, "tags": [{"tag": "R1", "batch": "R", "rank": 1, "same_as": None}]})
    dump(os.path.join(root, "FUNNEL.json"), {"schema": "zn_funnel/v1", "_설명": "시작 구조와 차례의 규칙 — 결과가 아니다.", "_도구": "tools/zn/zn_funnel.py", "orca": Z.VERSION, "rule": RULE,
                                             "levels": levels(), "species": out})
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{Z.sha(os.path.join(root, r))}  {r}\n" for r in files(root))
    return check(root)


def check(root):
    """봉인 · 규칙 · 구조 대조 → (종 목록, 봉인 지문). 어긋나면 Refuse."""
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    want = dict(reversed(ln.split("  ", 1)) for ln in open(p, encoding="ascii").read().splitlines())
    have = files(root)
    if set(have) != set(want):
        raise Refuse(f"봉인 목록과 파일이 다르다: {sorted(set(have) ^ set(want))[:3]}")
    bad = [r for r in have if Z.sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    doc = load(os.path.join(root, "FUNNEL.json"))
    if (doc["rule"], doc["levels"], doc["orca"]) != (RULE, levels(), Z.VERSION):
        raise Refuse("세트의 규칙 · 계산 수준 · ORCA 판이 도구의 것과 다르다")
    used = set()
    for s in doc["species"]:
        ref = s["mode"] == "ref"
        sp = {"q": -1} if ref else parse_name(s["name"])
        if s["q"] != sp["q"] or (s["env"] == "smd18") != (s["kind"] in ("I3L", "ref")):
            raise Refuse(f"{s['name']}: 전하나 용매가 종의 것과 다르다")
        if not ref and (s["K"] not in (RULE["starts"][s["kind"]], 2 * RULE["starts"][s["kind"]]) or s["pass"] != RULE["pass"]):      # 두 배 = 카드의 훑기 폭 규칙
            raise Refuse(f"{s['name']}: 묶음마다 시작 {s['K']} · 넘긴 수 {s['pass']} 이 규칙과 다르다")
        for b in ("R",) if ref else ("A", "B"):
            if not any(t["batch"] == b for t in s["tags"]):
                raise Refuse(f"{s['name']}: 묶음 {b} 가 비었다")
        for t in s["tags"]:
            if t["same_as"]:
                if not any(o["tag"] == t["same_as"] and not o["same_as"] for o in s["tags"]):
                    raise Refuse(f"{s['name']} {t['tag']}: 같은 구조로 적힌 {t['same_as']} 이 없다")
                continue
            fn = f"{s['name']}__{t['tag']}.xyz"
            used.add("starts/" + fn)
            a = read_xyz(os.path.join(root, "starts", fn)) if "starts/" + fn in want else None
            if a is None:
                raise Refuse(f"{s['name']} {t['tag']}: 시작 구조가 없다")
            if not ref and (len(a) != n_atoms(sp) or pattern(s["kind"], a) != s["main"]):
                raise Refuse(f"{s['name']} {t['tag']}: 원자 수나 꼴이 종의 것과 다르다 ({len(a)} · {pattern(s['kind'], a)})")
    if used != set(want) - {"FUNNEL.json"}:
        raise Refuse(f"안 쓰는 시작 구조가 있다: {sorted(set(want) - {'FUNNEL.json'} - used)[:3]}")
    return doc["species"], Z.sha(p)


def approved():
    """카드와 개정 1 이 둘 다 비준됐나 — 개정 항목의 machine.rule 이 도구의 규칙과 글자 그대로 같아야 한다."""
    base = Z.approved()
    d = [e for e in load(Z.LEDGER)["decisions"] if AMEND.fullmatch(e.get("id") or "")]
    if len(d) != 1:
        raise Refuse(f"결정 원장에 카드 개정 1 이 {len(d)} 개다 (하나여야 한다)")
    if d[0].get("decision_state") != "active" or (d[0].get("ratification") or {}).get("state") != "ratified":
        raise Refuse(f"카드 개정 1 이 아직 비준되지 않았다 (원장: {d[0].get('decision_state')})")
    if (d[0].get("machine") or {}).get("rule") != RULE:
        raise Refuse("비준한 개정 1 의 규칙이 도구의 규칙과 다르다")
    return f"{base} + {d[0]['id']}"


# ── 차례 ─────────────────────────────────────────────────────────────────────
def fill(line, n, done, good, least):
    """줄의 앞 n 개 — 다 끝났는데 쓸 것이 least 개가 안 되면 다음 것을 하나씩 더한다."""
    out = line[:n]
    for x in line[n:]:
        if not all(map(done, out)) or sum(map(good, out)) >= least:
            break
        out.append(x)
    return out


def plan(s, R, G, start):
    """끝난 것만 보고 다음을 정한다. R(잡, 이름표) → 판독 줄 (없으면 None) · G(잡, 이름표) → 끝난 구조 · start(이름표) → 봉인한 시작.
    → (다음 잡 [(잡, 이름표)], 기록). 다음 잡이 비면 그 종은 끝난 것이다."""
    rec = {"종": s["name"], "고른_것": {}, "민_것": {}, "버린_것": {}}
    drop = rec["버린_것"]
    if s["mode"] == "ref":
        r = R("opt", "R1")
        if r is not None and not r["ok"]:
            drop["opt R1"] = " · ".join(r["why"])
        rec["답"] = {"이름표": "R1", "E": r["E"], "G": None} if r is not None and r["ok"] else None
        rec.update(값={"R1": {"잡": "opt", "E": r["E"], "G": None}} if rec["답"] else {}, 남은_구조={"R1": "R1"} if rec["답"] else {})      # 개정 10: 판독 도구가 구조마다의 값을 본다
        return ([("opt", "R1")] if r is None else []), rec
    mine = {}                                           # 묶음 → {구조: xTB 순위} · 다른 묶음과 같은 구조는 그쪽 이름표로 (한 번만 돌린다)
    for t in s["tags"]:
        mine.setdefault(t["batch"], {}).setdefault(t["same_as"] or t["tag"], t["rank"])
    need = [("sp", x) for x in dict.fromkeys(x for v in mine.values() for x in v) if R("sp", x) is None]
    if need:
        return need, rec

    def usable(k, x):
        """이완이 됐고 · 결합이 그대로이고 · 주 꼴인가."""
        r = R(k, x)
        if r is None:
            return False
        st = " · ".join(r["why"]) if not r["ok"] else state_of(s["kind"], start(x), G(k, x))
        if st != s["main"]:
            drop[f"{k} {x}"] = st if not r["ok"] or st.startswith("✗") else f"꼴이 바뀜 ({st})"
        return st == s["main"]

    def value(x):
        """→ (다음 잡 | None, 자유 에너지 | None). 허수 모드면 한 번 밀어 이완 · 진동을 다시."""
        for k, before in (("fq", None), ("pf", "po")):
            if before and R(before, x) is None:
                return (before, x), None
            if before and not usable(before, x):
                return None, None
            r = R(k, x)
            if r is None:
                return (k, x), None
            if r["ok"]:
                return None, {"이름표": x, "잡": k, "E": r["E"], "G": r["G"], "vmin": r["vmin"]}
            (rec["민_것"] if k == "fq" and r["code"] == "imag" else drop)[f"{k} {x}"] = " · ".join(r["why"])
            if r["code"] != "imag":
                return None, None
        return None, None
    E = {}
    for x in dict.fromkeys(x for v in mine.values() for x in v):
        r = R("sp", x)
        if r["ok"]:
            E[x] = r["E"]
        else:
            drop[f"sp {x}"] = " · ".join(r["why"])
    take, first = {}, {}
    for b, v in mine.items():
        line = sorted((x for x in v if x in E), key=lambda x: (E[x], v[x]))[:RULE["opt_max"]]
        first[b] = v[line[0]] if line else None
        near = sum(E[x] <= E[line[0]] + RULE["sp_window_eV"] / EV for x in line)
        take["줄임", b] = fill(line, near, lambda x: R("opt", x) is not None, lambda x: usable("opt", x), RULE["opt_min"])
        if s["mode"] == "both":
            take["카드", b] = sorted((x for x in v if x in E), key=v.get)[:RULE["card_top"]]
    todo = [("opt", x) for x in dict.fromkeys(y for v in take.values() for y in v) if R("opt", x) is None]
    if todo:
        return todo, rec
    kept, rep = [], {}                                  # 이완 뒤 같은 구조로 모인 것은 먼저 나온 것 하나로 센다
    for x in dict.fromkeys(y for v in take.values() for y in v):
        if usable("opt", x):
            me = (R("opt", x)["E"], G("opt", x))
            rep[x] = next((y for y in kept if same(me, (R("opt", y)["E"], G("opt", y)))), x)
            kept += [x] * (rep[x] == x)
    freq = {}
    for (rule, b), v in take.items():
        line = sorted(dict.fromkeys(rep[x] for x in v if x in rep), key=lambda x: R("opt", x)["E"])
        near = sum(R("opt", x)["E"] <= R("opt", line[0])["E"] + RULE["freq_window_eV"] / EV for x in line[:RULE["freq_max"]])
        freq[rule, b] = line if rule == "카드" else fill(line, near, lambda x: value(x)[0] is None, lambda x: value(x)[1] is not None, 1)
    got = {x: value(x) for x in dict.fromkeys(y for v in freq.values() for y in v)}
    need = [j for j, _ in got.values() if j]
    if need:
        return need, rec
    val = {x: v for x, (_, v) in got.items() if v}
    rec["단일점_최저의_xTB_순위"] = first
    rec["답"] = min(val.values(), key=lambda v: (v["G"], v["E"], v["이름표"]), default=None)      # 규칙 8: G 가 똑같으면 E · 이름의 차례
    rec["값"] = {x: {"잡": v["잡"], "E": v["E"], "G": v["G"]} for x, v in val.items()}      # 개정 10: 진동까지 낸 구조마다의 값 (폭 · 같은 값 · 다른 고르기)
    rec["남은_구조"] = dict(rep)                          # 이완이 끝나고 꼴이 그대로인 구조 → 같은 것으로 모은 대표. 나머지는 버린_것 에 까닭이 있다 (둘 다 아니면 판독이 멈춘다)
    for rule in dict.fromkeys(r for r, _ in take):
        low = {b: min((val[x]["G"] for x in freq[rule, b] if x in val), default=None) for b in mine}
        ab = [g for g in low.values() if g is not None]
        rec["고른_것"][rule] = {"이완": {b: take[rule, b] for b in mine}, "진동": {b: freq[rule, b] for b in mine}, "묶음의_최저_G": low,
                             "최저_G": min(ab, default=None), "훑기_폭_eV": (max(ab) - min(ab)) * EV if len(ab) == 2 else None}
    if s["mode"] == "both":
        a, c = (rec["고른_것"][k]["최저_G"] for k in ("줄임", "카드"))
        rec["두_규칙의_차_eV"] = (a - c) * EV if a is not None and c is not None else None
        rec["줄여도_된다"] = rec["두_규칙의_차_eV"] is not None and rec["두_규칙의_차_eV"] <= RULE["check_eV"]
    return [], rec


def lines(rec):
    """종 하나의 기록을 사람이 읽는 줄로 (에너지는 차만 적는다)."""
    a = rec["답"]
    L = [f"── {rec['종']} · " + (f"가장 낮은 것 {a['이름표']}" if a else "⛔ 쓸 구조가 없다")]
    for rule, d in rec["고른_것"].items():
        w = d["훑기_폭_eV"]
        L.append(f"  {rule}: 이완 " + " · ".join(f"{b} {' '.join(v) or '없음'}" for b, v in d["이완"].items()) + " / 진동 " + " · ".join(f"{b} {' '.join(v) or '없음'}" for b, v in d["진동"].items())
                 + " / 훑기 폭 " + ("— (한 묶음에 쓸 구조가 없다)" if w is None else f"{w:.3f} eV" + (f" ⚠ {RULE['width_eV']:.2f} 을 넘는다" if w > RULE["width_eV"] else "")))
    if rec.get("단일점_최저의_xTB_순위"):              # 넘긴 것의 끝쪽이면 xTB 창 밖에 더 낮은 것이 남았을 수 있다 (알리기만 한다)
        L.append("  단일점이 가장 낮은 것의 xTB 순위 " + " · ".join(f"{b} {r or '—'}" + (f" ⚠ 넘긴 {RULE['pass']} 개의 끝쪽" if (r or 0) > RULE["pass"] * 2 // 3 else "") for b, r in rec["단일점_최저의_xTB_순위"].items()))
    if "줄여도_된다" in rec:
        d = rec["두_규칙의_차_eV"]
        L.append("  두 규칙의 최저 차 (줄임 − 카드) " + ("—" if d is None else f"{d:+.3f} eV") + (" → 줄여도 된다" if rec["줄여도_된다"] else " → ⛔ 줄이지 않는다"))
    return L + [f"  밀어서 다시 {k}: {v}" for k, v in sorted(rec["민_것"].items())] + [f"  뺀 것 {k}: {v}" for k, v in sorted(rec["버린_것"].items())]


def mode_vector(text, natoms):
    """마지막 진동 절에서 가장 낮은 (허수) 모드의 원자 이동 벡터 — ORCA 의 NORMAL MODES 표에서 읽는다."""
    k = text.rfind("VIBRATIONAL FREQUENCIES")
    fr = [float(x) for x in re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", text[k:], re.M)]
    if k < 0 or not fr or min(fr) >= 0:
        raise Refuse("허수 모드가 없는 출력이다")
    i, v, cols = fr.index(min(fr)), {}, []
    for ln in text[text.find("NORMAL MODES", k):].split("\n")[1:]:
        f = ln.split()
        if f and all(re.fullmatch(r"\d+", x) for x in f):
            cols = [int(x) for x in f]
        elif cols and len(f) == len(cols) + 1 and f[0].isdigit():
            if i in cols:
                v[int(f[0])] = float(f[1 + cols.index(i)])
        elif cols and f:
            break
    if sorted(v) != list(range(3 * natoms)):
        raise Refuse(f"허수 모드의 벡터를 다 못 읽었다 ({len(v)}/{3 * natoms})")
    return [[v[3 * a + c] for c in range(3)] for a in range(natoms)]


def push(atoms, vec):
    """가장 크게 움직이는 원자가 push_A 만큼 움직이게 그 모드로 민다."""
    k = RULE["push_A"] / max(sum(x * x for x in d) ** 0.5 for d in vec)
    return [(e, [p[c] + k * d[c] for c in range(3)]) for (e, p), d in zip(atoms, vec)]


# ── 돌리기 ───────────────────────────────────────────────────────────────────
class Funnel(Z.Runner):
    """zn_orca.Runner 의 잡 하나 돌리기 · 잠금 · 신호를 그대로 쓰고, 봉인 확인과 차례만 바꾼다. look: None = 돌리기 · 'read' = 출력을 다시 읽기 · 'fast' = 영수증만."""
    def __init__(self, root, work, orca="", cap=12, retry=False, min_np=4, look=None):
        self.set, self.work, self.cap, self.retry, self.min_np, self.look, self.numhess = root, work, cap, retry, min_np, look, "none"
        self.orca, self.child, self.cur, self.rows, self.odd = orca, None, None, {}, {}
        self.species, self.seal = (load(os.path.join(root, "FUNNEL.json"))["species"], None) if look == "fast" else check(root)
        if look:                                        # 읽을 때는 입력을 새로 지어 견준다 (작업 폴더를 안 건드린다)
            self.tmp = tempfile.TemporaryDirectory(prefix="zn_funnel_"); self.root = self.tmp.name
            return
        self.root = os.path.join(work, "_jobs")         # 잡마다의 입력 · 시작 구조 (봉인한 시작과 앞 잡의 끝 구조에서 지은 것)
        self.decision = approved()
        if not orca.startswith("/") or not os.access(orca, os.X_OK):
            raise Refuse(f"ORCA 를 절대경로로 실행할 수 없다: {orca}")
        self.env, self.mpi = Z.orca_env(orca)
        old = load(os.path.join(work, "RUNNER.json")) or {}
        if old.get("seal", self.seal) != self.seal:
            raise Refuse("이 작업 폴더는 다른 세트의 것이다 — 새 폴더로 돌린다")
        os.makedirs(work, exist_ok=True)
        self.lock()

    def job(self, s, kind, tag):
        n, lv = f"{s['name']}__{tag}_{kind}", KIND[kind][0]
        return {"job": n, "stage": "2", "species": s["name"], "start": n + ".xyz", "charge": s["q"], "mult": 1, "level": lv, "env": s["env"], "freq": Z.LEVELS[lv]["freq"], "role": "gate",
                "blocks": [], "input": f"inputs/{n}.inp"}

    def start(self, s, tag):
        return read_xyz(os.path.join(self.set, "starts", f"{s['name']}__{tag}.xyz"))

    def geom(self, s, kind, tag):
        n = f"{s['name']}__{tag}_{kind}"
        return read_xyz(os.path.join(self.work, n, n + "_final.xyz"))

    def prepare(self, s, kind, tag):
        """입력 · 시작 구조를 봉인한 시작 (단일점 · 이완) 이나 앞 잡의 끝 구조 (진동 · 밀기) 에서 짓는다. 이미 있으면 글자 그대로 같아야 한다."""
        j = self.job(s, kind, tag)
        a = self.start(s, tag) if kind in ("sp", "opt") else self.geom(s, "po" if kind == "pf" else "opt", tag)
        if kind == "po":
            n = f"{s['name']}__{tag}_fq"
            a = push(a, mode_vector(open(os.path.join(self.work, n, n + ".out"), encoding="utf-8", errors="replace").read(), len(a)))
        x, i = os.path.join(self.root, "starts", j["start"]), os.path.join(self.root, j["input"])
        txt = xyz_text(a, f"{j['job']} start")
        for f in (x, i):
            os.makedirs(os.path.dirname(f), exist_ok=True)
        if os.path.exists(x) and open(x, encoding="ascii").read() != txt:
            raise Refuse(f"{j['job']}: 시작 구조가 앞에 지은 것과 다르다 — 앞 잡의 결과가 바뀌었다")
        open(x, "w", encoding="ascii", newline="\n").write(txt)
        open(i, "w", encoding="ascii", newline="\n").write(Z.input_text(j, x))
        return j

    def same_output(self, n, rec):
        """올린 사본에서 이름을 가려 출력이 달라졌을 때 — 원본 지문 목록이 영수증과 같고 사본 지문 목록이 지금 파일과 같으면 같은 출력이다."""
        f, P = f"{n}/{n}.out", [os.path.join(self.work, k) for k in ("RAW_SHA256SUMS", "SHA256SUMS")]
        raw, up = ({ln[66:]: ln[:64] for ln in open(p, encoding="utf-8").read().splitlines()} if os.path.exists(p) else {} for p in P)
        return raw.get(f) == rec["out_sha256"] and up.get(f) == Z.sha(os.path.join(self.work, f))

    def strict(self, env, kind, n, rec):
        """읽을 때만 — 영수증에 출력의 지문이 있나 · 끝 구조의 파일이 영수증의 지문과 출력의 마지막 좌표 둘 다와 같나 · 용매 모형의 반지름이 출력에 찍혔나 (env = 그 잡의 용매 — 종의 것이 아니라 잡의 것이다: 물속 종에도 기체 단일점이 있다). → 어긋난 까닭들."""
        p, f, why = LAST.get("p") or {}, os.path.join(self.work, n, n + "_final.xyz"), []
        if not rec.get("out_sha256"):
            why.append("영수증에 출력의 지문이 없다")
        if kind in ("opt", "po"):
            a, g = read_xyz(f) if os.path.exists(f) else None, p.get("geom")
            if a is None or rec.get("final_xyz_sha256") != Z.sha(f):
                why.append("끝 구조의 파일이 없거나 영수증의 지문과 다르다")
            elif not g or [e for e, _ in a] != [e for e, _ in g] or max(dist(x, y) for (_, x), (_, y) in zip(a, g)) > 2e-3:
                why.append("끝 구조의 파일이 출력의 마지막 좌표와 다르다")
        have, need = p.get("radii") or {}, {e for e, _ in (p.get("geom") or p.get("geom_last") or [])} & ({"O", "I"} if env.startswith("smd18") else {"O"} if env.startswith("smd") else set())
        if any(have.get(e) is None for e in need):
            why.append("용매 모형의 반지름이 출력에 안 찍혔다")
        return why

    def row(self, s, kind, tag):
        """끝난 잡의 판독 줄. 아직이거나 계산이 안 된 것 (SOFT 밖의 까닭) 이면 None — 그 자리에서 멈춘다."""
        n = f"{s['name']}__{tag}_{kind}"
        if n not in self.rows:
            st, rec = Z.job_state(self.work, n)
            if st not in ("done", "failed"):
                return None
            if self.look == "fast":
                r = dict(rec.get("summary") or {}, ok=st == "done", why=rec.get("why") or [], code=rec.get("code"))
            else:
                j = self.prepare(s, kind, tag); r = Z.read_job(self.root, self.work, j)
                if CHANGED in r["why"] and self.same_output(n, rec):
                    r["why"].remove(CHANGED); r.update(ok=not r["why"], code=rec.get("code"))
                if r["ok"] and (odd := self.strict(j["env"], kind, n, rec)):
                    r.update(ok=False, code="tampered", why=odd)
                if not r["ok"] and r["code"] not in SOFT:
                    self.odd[n] = " · ".join(r["why"])
            if not r["ok"] and r["code"] not in SOFT:
                return None
            self.rows[n] = r
        return self.rows[n]

    def plan(self, s):
        return plan(s, lambda k, t: self.row(s, k, t), lambda k, t: self.geom(s, k, t), lambda t: self.start(s, t))

    def stop(self, rc, msg):
        self.mark("STOPPED.txt", msg); say("⛔ 멈춘다 — " + msg)
        return rc

    def go(self, names=(), cap_h=None, past_check=False):
        for z in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(z, self.on_signal)
        todo = [s for s in self.species if not names or s["name"] in names]
        if names and len(todo) != len(set(names)):
            raise Refuse(f"세트에 없는 종: {sorted(set(names) - {s['name'] for s in self.species})}")
        cores, load1, mem = Z.host_facts()
        budget = Z.rank_budget(self.cap, cores, load1)
        spent = sum((load(os.path.join(self.work, d, "receipt.json")) or {}).get("wall_s") or 0 for d in os.listdir(self.work)) / 3600
        say(f"봉인 {self.seal[:16]} · {self.decision} · 물리 코어 {cores} · 부하 {load1:.1f} · 남은 메모리 {mem / 1024:.1f} GB → 랭크 상한 {budget} · 종 {len(todo)} · 지금까지 {spent:.1f} h" + (f" (상한 {cap_h:g} h)" if cap_h else ""))
        if budget < self.min_np:
            say(f"⛔ 기계가 바쁘다 — 비켜서 쓸 코어가 {max(0, budget)} 개뿐이다 (최소 {self.min_np}). 아무것도 시작하지 않았다."); return 3
        for n in ("END.txt", "STOPPED.txt"):
            if os.path.exists(os.path.join(self.work, n)):
                os.remove(os.path.join(self.work, n))
        self.board(pid=os.getpid(), start=Z.proc_start(os.getpid()), started=Z.now(), t0=time.time(), budget=budget, cores=cores, seal=self.seal, tool_sha256=Z.sha(os.path.abspath(__file__)), todo=[s["name"] for s in todo], cap_h=cap_h,
                   species=None, job=None)
        off = []                                        # 확인할 종 가운데 줄이면 놓치는 것 (개정 1 ②)
        for s in todo:
            if s["mode"] == "reduced" and off and not past_check:
                return self.stop(5, f"② 확인에 걸렸다 ({' · '.join(off)}) — 나머지 종은 사용자가 정한 뒤에 돌린다")
            say(f"══ {s['name']} ══"); self.board(species=s["name"])
            ran = set()
            while True:
                nxt, rec = self.plan(s)
                if not nxt:
                    break
                if cap_h and spent >= cap_h:
                    return self.stop(5, f"시간 상한 {cap_h:g} h 에 닿았다 (쓴 시간 {spent:.1f} h)")
                if Z.disk_free_gb(self.work) < 5:
                    return self.stop(4, "디스크 여유가 5 GB 가 안 된다")
                if nxt[0] in ran:
                    raise Refuse(f"{s['name']} {nxt[0]}: 방금 끝난 잡이 안 읽힌다")
                ran.add(nxt[0])
                j = self.prepare(s, *nxt[0])
                r = self.run_job(j, budget)
                spent += (r["wall_s"] or 0) / 3600
                if not r["ok"] and r["code"] not in SOFT:
                    return self.stop(4, f"{j['job']}: {' · '.join(r['why'])}")
                self.rows[j["job"]] = r
            txt = "\n".join(lines(rec))
            print(txt, flush=True)
            open(os.path.join(self.work, f"VERDICT_{s['name']}.txt"), "w", encoding="utf-8").write(txt + "\n")
            if rec.get("줄여도_된다") is False:
                off.append(s["name"])
        self.mark("END.txt", f"종 {len(todo)} 개 끝 · 쓴 시간 {spent:.1f} h" + (f" · ⛔ ② 확인에 걸린 종 {' · '.join(off)}" if off else "")); say("══ 끝 ══")
        return 0


# ── 감시 화면 ────────────────────────────────────────────────────────────────
def status(root, work, width=150):
    L = [f"══ Zn ORCA · 2 단계부터 · 폴더 {os.path.basename(work.rstrip('/'))} · {Z.now()} ══"]
    b = load(os.path.join(work, "RUNNER.json"))
    if b is None:
        return "\n".join(L + ["러너     아직 시작 전 (기록이 없다)"])
    run, cap = Z.alive(b.get("pid"), b.get("start")), b.get("cap_h")
    end, stop = (os.path.exists(os.path.join(work, n)) for n in ("END.txt", "STOPPED.txt"))
    run = run and not end and not stop                  # 끝 표시를 쓴 러너는 곧 꺼진다
    word = "도는 중" if run else "끝" if end else "멈춤" if stop else "사라짐 — 끝 표시 없이 꺼졌다 (블록을 다시 붙이면 이어 돈다)"
    cnt, spent, warn = {}, 0.0, []                      # 종 → 잡 종류 → [됨, 안 됨]
    for n in os.listdir(work):
        rec = load(os.path.join(work, n, "receipt.json")) or {}
        spent += (rec.get("wall_s") or 0) / 3600
        m = re.fullmatch(r"(\w+?)__\w+_(sp|opt|fq|po|pf)", n)
        if m and rec.get("state") in ("done", "failed"):
            cnt.setdefault(m[1], {}).setdefault(m[2], [0, 0])[rec["state"] == "failed"] += 1
    L.append(f"러너     {word} · 시작 {b.get('started')}" + (f" · {Z.hm(time.time() - b['t0'])} 째" if run else "") + f" · 계산 시간 합 {spent:.1f}" + (f" / 상한 {cap:g} h" if cap else " h"))
    F, table, nd, off = Funnel(root, work, look="fast"), [], 0, []
    for s in F.species:
        if s["name"] not in (b.get("todo") or []):
            continue
        nxt, rec = F.plan(s)
        c, all_sp = cnt.get(s["name"], {}), sum(not t["same_as"] for t in s["tags"]) if s["mode"] != "ref" else 0
        w = "끝" if not nxt else "진행" if run and b.get("species") == s["name"] else "멈춤" if c else "대기"
        nd += w == "끝"
        bits = [KIND[k][1] + (f" {sum(c[k])}/{all_sp}" if k == "sp" else f" {sum(c[k])}") + (f" (안 됨 {c[k][1]})" if c[k][1] else "") for k in KIND if k in c]
        bits += [f"다음 {KIND[nxt[0][0]][1]} {nxt[0][1]}" + (f" 외 {len(nxt) - 1}" if len(nxt) > 1 else "")] if nxt and c else []
        if rec.get("줄여도_된다") is not None:
            bits.append("② 줄여도 된다" if rec["줄여도_된다"] else "② ⛔ 줄이지 않는다")
        table.append(f"  [{w}] {s['name']:<14s} " + " · ".join(bits))
    L += [f"종       {nd}/{len(table)} 끝"] + table
    n = b.get("job")
    if run and n:
        out = os.path.join(work, n, n + ".out")
        t = open(out, encoding="utf-8", errors="replace").read() if os.path.exists(out) else ""
        p, rec = _parse(t), load(os.path.join(work, n, "receipt.json")) or {}
        it = re.findall(r"^\s*(\d+)\s+-?\d+\.\d{6,}\s+-?\d+\.\d+", t[t.rfind("SCF ITERATIONS"):] if "SCF ITERATIONS" in t else "", re.M)
        bits = ([f"이완 {p['cycles']} 바퀴째"] if p["cycles"] else []) + [f"SCF {it[-1]} 번째" if it else "SCF —", f"E {p['E_last']:.6f} Eh" if p["E_last"] is not None else "E —"]
        if p["gmax"] is not None:
            bits.append(f"최대 기울기 {p['gmax']:.1e} (문턱 {p['gtol']:.0e})")
        L.append(f"지금     {n} · " + " · ".join(bits) + f" · {Z.hm(time.time() - rec.get('t0', time.time()))}")
        ps = Z.session_pids(b.get("job_sid"))
        L.append(f"CPU      ORCA {b.get('np')} 랭크 · 프로세스 {len(ps)} 개 · 합계 {Z.cpu_of(ps):.0f} %")
        if t and time.time() - os.path.getmtime(out) > 1800:
            warn.append("출력이 30 분 넘게 그대로다 — CPU 줄이 0 % 근처면 멈춘 것이다")
    cores, load1, mem = Z.host_facts()
    L.append(f"기계     부하 {load1:.1f} / 물리 코어 {cores} · 남은 메모리 {mem / 1024:.1f} GB")
    L += [f"⚠        {w}" for w in warn]
    if end or stop:
        L.append(f"{'끝  ' if end else '멈춤'}     " + open(os.path.join(work, "END.txt" if end else "STOPPED.txt"), encoding="utf-8").read().strip())
    L.append("판정     여기서는 안 한다 — 결과를 올린 뒤 교환 · 결합 에너지를 셈한다 (기준은 계산 전에 정했다 = 카드 4 절 · 개정 1)")
    return "\n".join(Z.cut(x, width) for x in L)


def read(root, works):
    """종마다 (기록, 남은 잡). 기계를 나눴으면 폴더가 여럿이다 — 한 종은 한 폴더에만 있어야 한다."""
    F, out = [Funnel(root, w, look="read") for w in works], []
    for s in F[0].species:
        own = [f for f in F if any(n.startswith(s["name"] + "__") for n in os.listdir(f.work))]
        if len(own) > 1:
            raise Refuse(f"{s['name']} 이 두 폴더에 다 있다 — 어느 쪽인지 정한 뒤 읽는다")
        f = (own or F)[0]; nxt, rec = f.plan(s)
        out.append(dict(rec, 남은_잡=[f"{t} {KIND[k][1]}" for k, t in nxt], **({"못_읽은_것": odd} if (odd := {n: x for n, x in f.odd.items() if n.startswith(s["name"] + "__")}) else {})))
    return out, F[0].seal


# ── 시험 ────────────────────────────────────────────────────────────────────
def fake_search(d, name, n):
    """zn_search 의 결과 폴더 꼴 — rdkit · xtb 없이 (사슬 1 의 –COO⁻ 토막만)."""
    sp, picks = parse_name(name), []
    for b in "AB":
        for i in range(1, n + 1):
            rng = random.Random(f"{name}{b}{i}")
            lig = S.fake_ligand(None, rng.randrange(10 ** 6))
            a = S.put_zn(lig, rng) if sp["kind"] == "ZnL" else S.put_i3(lig, rng) if sp["kind"] == "I3L" else lig
            picks.append({"tag": f"{b}{i}", "batch": b, "rank": i, "k": i, "state": pattern(sp["kind"], a), "atoms": a, "same_as": None})
    return sp, picks


def selftest():
    import contextlib
    import io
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
    # ── 판독: 이완이 없는 입력 ──
    head = lambda bang: f"Program Version 6.1.1\nINPUT FILE\n|  1> # x\n|  2> ! r2SCAN-3c {bang}\n|  3>   ****END OF INPUT****\nFINAL SINGLE POINT ENERGY      -10.5\n"
    end = "****ORCA TERMINATED NORMALLY****\n"
    a, b, c = parse_any(head("TightSCF SMD(WATER)") + end), parse_any(head("TightSCF TightOpt") + end), parse_any(head("TightSCF"))
    x2, x3 = head("TightSCF SMD(WATER)") + end + head("TightSCF SMD(WATER)") + end, head("TightSCF SMD(WATER)") + end + "FINAL SINGLE POINT ENERGY      -11.5\n"
    x4, x5 = head("TightSCF SMD(WATER)") + end + "again\n" + end, head("TightSCF SMD(WATER)") + head("TightSCF SMD(WATER)") + end      # 끝 표시만 둘 · 끊긴 실행 뒤에 다시 돈 것
    chk(not any(parse_any(x)["normal"] or parse_any(x)["converged"] for x in (x2, x3, x4, x5)) and a["normal"], "⛔음성: 한 파일에 실행이 둘이거나 끝 표시 뒤에 셈이 더 있으면 그 출력을 안 쓴다")
    chk(a["converged"] and a["E"] == -10.5 and not b["converged"] and b["E"] is None and not c["converged"] and c["E"] is None, "판독: 단일점은 마지막 에너지를 쓴다 · ⛔음성: 수렴 줄 없는 이완 · 정상 종료 줄 없는 단일점은 안 쓴다")
    mol = S.fake_ligand(None, 1)
    zn6 = S.put_zn(mol, random.Random(3))
    w1 = 1 + len(mol)                                   # 첫 물 — 바깥으로 보내면 다섯 배위
    zn5 = [(e, [p[c] + 0.9 * zn6[w1][1][c] for c in range(3)]) if w1 <= i < w1 + 3 else (e, p) for i, (e, p) in enumerate(zn6)]

    # ── 차례 (계산 없이) ──
    def spec(mode="reduced", kind="L", n=5, dup=()):
        return {"name": "t", "kind": kind, "main": MAIN[kind], "mode": mode, "q": 0, "env": "smd", "tags": [{"tag": f"{b}{i}", "batch": b, "rank": i, "same_as": dict(dup).get(f"{b}{i}")} for b in "AB" for i in range(1, n + 1)]}

    def sim(s, sp, opt=None, g=None, why=None, shape=None):
        """차례를 끝까지 흉내 낸다. 에너지는 eV (sp · opt · g = 이름표 → 값 · 없으면 앞 단의 것) → (돌린 잡, 기록)"""
        done, base = [], mol if s["kind"] == "L" else zn6

        def e(k, x):
            for d in ({"fq": g, "pf": g}.get(k), opt if k != "sp" else None, sp):
                if d and x in d:
                    return d[x] / EV
            return 5.0 / EV

        def R(k, x):
            if (k, x) not in done:
                return None
            c = (why or {}).get((k, x))
            return {"ok": c is None, "E": None if c else e("opt" if k in ("fq", "pf") else k, x), "G": None if c else e(k, x), "vmin": 30.0, "why": [f"까닭 {c}"] if c else [], "code": c}
        while True:
            nxt, rec = plan(s, R, lambda k, x: (shape or {}).get((k, x), base), lambda x: base)
            if not nxt:
                return done, rec
            assert nxt[0] not in done and len(done) < 200
            done.append(nxt[0])

    def did(done, k):
        return " ".join(x for kk, x in done if kk == k)
    two = lambda a, b: {**{f"A{i + 1}": v for i, v in enumerate(a)}, **{f"B{i + 1}": v for i, v in enumerate(b)}}
    far = two([0.0, 1.0, 2.0, 3.0, 4.0], [0.5, 1.5, 2.5, 3.5, 4.5])
    d, r = sim(spec(), far)
    chk([k for k, _ in d] == ["sp"] * 10 + ["opt"] * 4 + ["fq"] * 2 and did(d, "opt") == "A1 A2 B1 B2" and did(d, "fq") == "A1 B1", "차례: 단일점 전부 → 묶음마다 적어도 둘 이완 → 묶음의 최저만 진동")
    chk(r["답"]["이름표"] == "A1" and abs(r["고른_것"]["줄임"]["훑기_폭_eV"] - 0.5) < 1e-9 and list(r["고른_것"]) == ["줄임"] and "줄여도_된다" not in r, "기록: 가장 낮은 것 · 훑기 폭 = 두 묶음의 최저 차")
    d, r = sim(spec(), two([0.30, 0.0, 0.149, 0.10, 0.16], [0.0, 0.151, 1.0, 0.12, 0.14]))
    chk(did(d, "opt") == "A2 A4 A3 B1 B4 B5", "창: 0.15 eV 안의 것만, 단일점의 낮은 차례로")
    d, r = sim(spec(), two([0.0, 0.01, 0.02, 0.03, 0.04], [0.0, 1, 2, 3, 4]))
    chk(did(d, "opt") == "A1 A2 A3 A4 B1 B2", "창: 다섯이 들어도 넷까지")
    near = two([0.0, 0.1, 2, 3, 4], [0.0, 1.0, 2, 3, 4])
    d, r = sim(spec(), near, opt={"A1": 0.04, "A2": 0.0, "B1": 0.01, "B2": 0.07})
    chk(did(d, "fq") == "A2 A1 B1", "진동: 이완한 에너지의 최저와, 0.05 eV 안이면 둘째까지")
    d, r = sim(spec(), two([0.0, 0.05, 0.1, 0.12, 4], [0.5, 1.5, 2, 3, 4]), opt={"A1": 0.0, "A2": 0.02, "A3": 0.04, "A4": 0.3})
    chk(did(d, "opt") == "A1 A2 A3 A4 B1 B2" and did(d, "fq") == "A1 A2 B1", "진동: 셋이 0.05 eV 안이어도 둘까지")
    d, r = sim(spec(), near, opt={"A1": 0.02, "A2": 0.0, "B1": 0.1, "B2": 0.5}, g={"A1": -0.3, "A2": 0.0, "B1": -0.2})
    chk(r["답"]["이름표"] == "A1" and abs(r["고른_것"]["줄임"]["훑기_폭_eV"] - 0.1) < 1e-9, "고르기는 자유 에너지로 (에너지의 둘째가 이길 수 있다)")
    d, r = sim(spec(), near, opt={"A1": 0.02, "A2": 0.0, "B1": 0.1, "B2": 0.5}, g={"A1": -0.3, "A2": -0.3, "B1": -0.2}); d2, r2 = sim(spec(), two([0.0, 0.01, 2, 3, 4], [0.0, 1, 2, 3, 4]), opt={"A1": 0.02, "A2": 0.02 + 1e-4, "B1": 0.1, "B2": 0.5}, g={"A1": -0.3, "A2": -0.3, "B1": -0.2})
    r3 = sim(spec(), far, opt={"A1": 0.3, "B1": 0.1}, g={"A1": -0.3, "B1": -0.3})[1]; chk(r3["답"]["이름표"] == "B1", "G 가 똑같은 것이 다른 묶음에 있어도 E 가 낮은 것을 고른다 (묶음 A 가 먼저라고 고르지 않는다)")
    chk(did(d, "fq") == "A2 A1 B1" and r["답"]["이름표"] == "A2" and r2["답"]["이름표"] == "A1" and r["남은_구조"] == {"A1": "A1", "A2": "A2", "B1": "B1", "B2": "B2"}, "G 가 똑같으면 E 가 낮은 것 (먼저 나온 것이 아니라) · 남은 구조를 다 적는다")
    d, r = sim(spec(), far, why={("opt", "A2"): "proton"}, shape=None)
    chk(did(d, "opt") == "A1 A2 A3 B1 B2" and r["버린_것"]["opt A2"] == "까닭 proton", "⛔음성: 이완하다 깨진 것은 빼고 다음 것으로 채운다")
    d, r = sim(spec(), far, why={("opt", f"A{i}"): "noopt" for i in range(1, 6)})
    chk(did(d, "opt") == "A1 A2 A3 A4 B1 B2" and r["고른_것"]["줄임"]["훑기_폭_eV"] is None and r["답"]["이름표"] == "B1" and "쓸 구조가 없다" in "\n".join(lines(r)), "⛔음성: 많아야 넷까지 채운다 · 한 묶음이 비면 훑기 폭을 안 낸다")
    d, r = sim(spec(kind="ZnL"), far, shape={("opt", "A1"): zn5})
    chk(r["버린_것"] == {"opt A1": "꼴이 바뀜 (cn5_l1)"} and "A1" not in did(d, "fq"), "⛔음성: 이완하다 다섯 배위가 되면 주 꼴에서 뺀다")
    d, r = sim(spec(), far, why={("sp", "A1"): "scf"})
    chk(did(d, "opt") == "A2 A3 B1 B2" and "sp A1" in r["버린_것"], "⛔음성: 단일점이 안 된 것은 이완하지 않는다")
    d, r = sim(spec(dup={"B1": "A2"}.items()), far)
    chk(did(d, "sp").split() == [f"A{i}" for i in range(1, 6)] + [f"B{i}" for i in range(2, 6)] and did(d, "opt") == "A1 A2 B2", "두 묶음에서 같은 시작은 한 번만 돌리고 두 묶음에 다 센다")
    chk(sim(spec(dup={"B1": "A1", "B2": "A1"}.items()), far)[1]["고른_것"]["줄임"]["이완"]["B"] == ["A1", "B3"], "한 묶음의 둘이 같은 구조를 가리키면 하나로 센다")
    d, r = sim(spec(), far, opt={"A1": 0.0, "B1": 0.0, "A2": 0.4, "B2": 0.5})
    chk(did(d, "fq") == "A1" and r["남은_구조"] == {"A1": "A1", "A2": "A2", "B1": "A1", "B2": "B2"} and r["고른_것"]["줄임"]["훑기_폭_eV"] == 0.0 and r["고른_것"]["줄임"]["진동"] == {"A": ["A1"], "B": ["A1"]}, "이완 뒤 같은 구조로 모이면 진동은 한 번 · 훑기 폭 0")
    d, r = sim(spec(), far, why={("fq", "A1"): "imag"})
    chk([j for j in d if j[1] == "A1"] == [("sp", "A1"), ("opt", "A1"), ("fq", "A1"), ("po", "A1"), ("pf", "A1")] and r["답"] ["잡"] == "pf" and not r["버린_것"] and "fq A1" in r["민_것"], "허수 모드: 밀어서 이완 · 진동을 다시 하고 그 값을 쓴다")
    d, r = sim(spec(), far, why={("fq", "A1"): "imag", ("pf", "A1"): "imag"})
    chk(did(d, "fq") == "A1 A2 B1" and d.count(("po", "A1")) == 1 and r["답"]["이름표"] == "B1" and "pf A1" in r["버린_것"], "⛔음성: 그래도 허수면 버리고 그 묶음의 다음 것을 본다")
    d, r = sim(spec(), far, why={("fq", "A1"): "scf"})
    chk(did(d, "fq") == "A1 A2 B1" and not did(d, "po"), "⛔음성: 허수가 아닌 까닭이면 밀지 않는다")
    d, r = sim(spec("both"), two([3.0, 2.0, 1.0, 0.5, 0.0], [0.2, 1.2, 2.2, 3.2, 4.2]))
    chk(did(d, "opt") == "A5 A4 A1 A2 A3 B1 B2 B3 B4" and sorted(did(d, "fq").split()) == ["A1", "A2", "A3", "A4", "A5", "B1", "B2", "B3", "B4"] and r["고른_것"]["카드"]["이완"]["A"] == ["A1", "A2", "A3", "A4"] and r["줄여도_된다"] is True,
        "두 규칙: 카드는 xTB 순위로 넷을 다 이완 · 진동하고, 줄인 것은 단일점 순위로 고른다")
    d, r = sim(spec(n=18), two([1.0 + i for i in range(16)] + [0.0, 20.0], [1.0 + i for i in range(15)] + [0.0, 20.0, 21.0]))
    t = "\n".join(lines(r))
    chk(r["단일점_최저의_xTB_순위"] == {"A": 17, "B": 16} and "A 17 ⚠ 넘긴 24 개의 끝쪽 · B 16" in t and t.count("끝쪽") == 1, "단일점의 최저가 xTB 순위의 끝쪽에서 나오면 알린다 (창이 좁다는 신호)")
    hid = two([0.9, 1.0, 0.0, 0.1, 0.2], [0.9, 1.0, 0.0, 0.1, 0.2])
    for lab, gA1, want in (("0.019 eV 낮은 것", -0.019, True), ("0.021 eV 낮은 것", -0.021, False)):
        d, r = sim(spec("both"), hid, g={"A1": gA1})
        chk(r["줄여도_된다"] is want and abs(r["두_규칙의_차_eV"] + gA1) < 1e-9 and r["답"]["이름표"] == "A1", ("" if want else "⛔음성: ") + f"두 규칙: 카드만 찾은 {lab} → " + ("줄여도 된다" if want else "줄이지 않는다") + " · 답은 둘 가운데 낮은 것")
    d, r = sim(spec("both"), far, why={("fq", f"{b}{i}"): "scf" for b in "AB" for i in (1, 2)})
    chk(r["줄여도_된다"] is False and r["두_규칙의_차_eV"] is None and r["답"]["이름표"] == "A3", "⛔음성: 한 규칙에 쓸 값이 없으면 '줄여도 된다' 로 읽지 않는다")
    one = {"name": "i3", "kind": "ref", "main": "ref", "mode": "ref", "tags": [{"tag": "R1", "batch": "R", "rank": 1, "same_as": None}]}
    d, r = sim(dict(one), {"R1": -1.0}); d2, r2 = sim(dict(one), {}, why={("opt", "R1"): "scf"})
    chk(d == [("opt", "R1")] and abs(r["답"]["E"] + 1.0 / EV) < 1e-12 and r2["답"] is None and "opt R1" in r2["버린_것"], "기준 분자: 이완 하나 · ⛔음성: 안 되면 값이 없다")

    T = tempfile.mkdtemp(prefix="zn_funnel_t_"); real = Z.LEDGER
    keep = {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST", "LD_LIBRARY_PATH")}
    old = [signal.getsignal(z) for z in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)]
    try:
        # ── 세트 · 봉인 ──
        D, root = os.path.join(T, "search"), os.path.join(T, "set")
        for n, m in (("paa1_m", 4), ("zn_paa1_m", 4), ("i3_paa1_m", 3)):
            sp, pk = fake_search(D, n, m)
            if n == "zn_paa1_m":
                pk[4]["same_as"] = "A2"                 # B1 = A2
                pk.append(dict(pk[0], tag="A9", state="cn5_l1", atoms=zn5))      # 주 꼴이 아닌 것 — 옮기지 않아야 한다
            S.write(D, sp, [], pk, RULE["starts"][sp["kind"]] * (1 + (n == "zn_paa1_m")), RULE["pass"], {})      # Zn 종은 두 배 규칙을 쓴 것으로
        SP, h = build(root, [D], both=["paa1_m"], i3=True)
        chk([(s["name"], s["mode"], s["q"], s["env"]) for s in SP] == [("i3", "ref", -1, "smd18"), ("paa1_m", "both", -1, "smd"), ("i3_paa1_m", "reduced", -2, "smd18"), ("zn_paa1_m", "reduced", 1, "smd")], "세트: 기준 분자 · 확인할 종 먼저 · 작은 것부터 · 전하와 용매는 종에서")
        chk(len(files(root)) == 1 + 1 + 8 + 6 + 7 and not os.path.exists(os.path.join(root, "starts", "zn_paa1_m__A9.xyz")), "세트: 주 꼴만 옮기고 같은 구조는 한 번만 둔다")
        chk(refuses(lambda: build(root, [D]), "이미 봉인") and refuses(lambda: build(os.path.join(T, "s2"), [D, D]), "두 결과 폴더") and refuses(lambda: build(os.path.join(T, "s3"), [D], both=["paa2r_m"]), "없다"), "⛔음성: 두 번 봉인 · 같은 종 둘 · 없는 종을 확인 목록에")
        f0 = os.path.join(D, "paa1_m", "paa1_m_free_A1.xyz"); t0 = open(f0).read(); open(f0, "w").write(t0.replace("batch A", "batch B"))
        chk(refuses(lambda: build(os.path.join(T, "s4"), [D]), "지문과 다르다"), "⛔음성: 훑기 결과의 파일이 기록과 다르면 짓지 않는다")
        open(f0, "w").write(t0)

        def spoil(edit, frag, reseal=True):
            r2 = os.path.join(T, "bad"); shutil.rmtree(r2, ignore_errors=True); shutil.copytree(root, r2)
            doc = load(os.path.join(r2, "FUNNEL.json")); edit(r2, doc); dump(os.path.join(r2, "FUNNEL.json"), doc)
            if reseal:
                with open(os.path.join(r2, "SHA256SUMS"), "w") as f:
                    f.writelines(f"{Z.sha(os.path.join(r2, x))}  {x}\n" for x in files(r2))
            return refuses(lambda: check(r2), frag)
        a1 = lambda r: os.path.join(r, "starts", "paa1_m__A1.xyz")
        chk(spoil(lambda r, d_: open(a1(r), "a").write(" "), "바뀌었다", False) and spoil(lambda r, d_: os.remove(a1(r)), "파일이 다르다", False), "⛔음성: 봉인 뒤 시작 구조가 바뀌거나 없어지면 거부")
        chk(spoil(lambda r, d_: d_["rule"].update(opt_max=5), "규칙") and spoil(lambda r, d_: d_["levels"].update(sp="r2SCAN-3c"), "수준") and spoil(lambda r, d_: d_.update(orca="6.1.0"), "ORCA 판") and spoil(lambda r, d_: d_["species"][1].update(q=0), "전하") and spoil(lambda r, d_: d_["species"][2].update(env="smd"), "용매"), "⛔음성: 규칙 · 계산 수준 · ORCA 판 · 전하 · 요오드의 반지름이 도구와 다르면 거부")
        chk(spoil(lambda r, d_: d_["species"][1].update(K=12), "시작 12") and spoil(lambda r, d_: d_["species"][3].update(K=120), "시작 120") and spoil(lambda r, d_: d_["species"][1].update({"pass": 12}), "넘긴 수 12"), "⛔음성: 시작 수나 넘긴 수가 규칙과 다른 훑기로는 안 짓는다")
        chk(spoil(lambda r, d_: d_["species"][1].update(tags=[t for t in d_["species"][1]["tags"] if t["batch"] == "A"]), "묶음 B") and spoil(lambda r, d_: d_["species"][3]["tags"][4].update(same_as="A7"), "A7")
            and spoil(lambda r, d_: d_["species"][1]["tags"].pop(), "안 쓰는"), "⛔음성: 묶음이 비거나 · 없는 구조를 가리키거나 · 안 쓰는 파일이 있으면 거부")
        chk(spoil(lambda r, d_: shutil.copy(os.path.join(r, "starts", "zn_paa1_m__A1.xyz"), a1(r)), "원자 수") and spoil(lambda r, d_: open(os.path.join(r, "starts", "zn_paa1_m__A1.xyz"), "w").write(xyz_text(zn5, "x")), "cn5"), "⛔음성: 다른 종의 구조 · 다른 꼴의 구조면 거부")
        chk(check(root)[1] == h, "세트 대조가 다시 통과한다")
        # ── 비준 ──
        Z.LEDGER = os.path.join(T, "ledger.json")
        base = {"id": Z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": Z.sha(Z.CARD)}
        am = {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"rule": dict(RULE)}}
        led = lambda *e: dump(Z.LEDGER, {"decisions": list(e)})
        led(base); a = refuses(approved, "0 개")
        led(base, {**am, "decision_state": "proposed"}); b = refuses(approved, "비준되지")
        led(base, {**am, "machine": {"rule": {**RULE, "opt_max": 3}}}); c = refuses(approved, "규칙이 도구의 규칙과 다르다")
        led({**base, "decision_state": "proposed"}, am); e = refuses(approved, "카드가 아직")
        chk(a and b and c and e, "⛔음성: 개정 1 이 없거나 · 비준 전이거나 · 규칙이 다르거나 · 카드가 비준 전이면 거부")
        # ── 가짜 ORCA 로 끝까지 ──
        orca = Z.fake_install(os.path.join(T, "fake"))
        os.environ.update(PATH=os.path.join(T, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=os.path.join(T, "log"))
        Em = {"paa1_m": two([0, 1, 2, 3], [0.3, 1.3, 2.3, 3.3]), "zn_paa1_m": two([0.5, 0.1, 0, 3], [9, 0.2, 1.3, 2.3]), "i3_paa1_m": two([1, 0, 2], [1, 0.02, 3])}
        os.environ["FAKE_ORCA_E"] = ",".join(f"{n}__{t}_{k}={-100 + v / EV:.10f}" for n, d_ in Em.items() for t, v in d_.items() for k in KIND)

        def go(work, plan_="", names=(), **k):
            os.environ["FAKE_ORCA_PLAN"], buf = plan_, io.StringIO()
            with contextlib.redirect_stdout(buf):
                try:
                    r = Funnel(root, work, orca, **{x: k.pop(x) for x in ("retry", "min_np") if x in k})
                    try:
                        rc = r.go(names, **k)
                    finally:
                        r.unlock()
                except Refuse as x:
                    rc, _ = 2, print(x)
            return rc, buf.getvalue()

        def cli(*a):
            buf, av = io.StringIO(), sys.argv
            sys.argv = ["zn_funnel.py", *a]
            try:
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                    rc = main()
            except SystemExit as x:
                rc = x.code
            finally:
                sys.argv = av
            return rc, buf.getvalue()
        calls = lambda: open(os.path.join(T, "log")).read().split("\n")[:-1] if os.path.exists(os.path.join(T, "log")) else []
        W = os.path.join(T, "w")
        led(base, {**am, "decision_state": "proposed"})
        chk(go(W)[0] == 2 and not os.path.exists(W), "⛔음성: 비준 전이면 작업 폴더도 만들지 않는다")
        led(base, am)
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=8.5,mem=40000,disk=100"
        chk(go(W)[0] == 3 and not calls(), "⛔음성: 기계가 바쁘면 시작하지 않는다 (3)")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=100"
        rc, o = go(W, plan_="zn_paa1_m__A3_opt=mpi")
        n1 = len(calls())
        chk(rc == 4 and "MPI" in open(os.path.join(W, "STOPPED.txt")).read() and "══ zn_paa1_m ══" in o, "⛔음성: 통신 오류면 그 구조를 빼지 않고 멈춘다 (4)")
        st = status(root, W)
        chk("종       3/4 끝" in st and "[멈춤] zn_paa1_m" in st and "단일점 7/7" in st and "다음 이완 A3" in st and "② 줄여도 된다" in st and "멈춤     " in st, "감시 화면: 멈춘 모습 (몇 종 끝 · 다음 잡 · 까닭)")
        rc, o = go(W)
        chk(rc == 4 and len(calls()) == n1, "⛔음성: 고치지 않고 다시 붙이면 새로 돌리지 않고 같은 자리에서 멈춘다")
        rc, o = go(W, retry=True)
        got = [x.split()[0] for x in calls()]
        chk(rc == 0 and got.count("zn_paa1_m__A3_opt") == 2 and len(got) == len(set(got)) + 1 and "종 4 개 끝" in open(os.path.join(W, "END.txt")).read(), "다시 돌리기: 멈춘 잡만 한 번 더 돌고 끝까지 간다")
        rc, o = go(W)
        chk(rc == 0 and len(calls()) == len(got), "다시 붙이면 끝난 잡은 다시 안 돈다")
        recs, seal = read(root, [W])
        by = {r["종"]: r for r in recs}
        chk(seal == h and [r["남은_잡"] for r in recs] == [[]] * 4 and [by[n]["답"]["이름표"] for n in Em] == ["A1", "A3", "A2"] and abs(by["zn_paa1_m"]["고른_것"]["줄임"]["훑기_폭_eV"] - 0.1) < 1e-6 and by["zn_paa1_m"]["고른_것"]["줄임"]["이완"] == {"A": ["A3", "A2"], "B": ["A2", "B2"]},
            "판독: 종마다 가장 낮은 것 · 묶음 폭 · 고른 까닭이 지어낸 에너지와 맞는다 (A2 는 두 묶음에 다 든다)")
        rec = load(os.path.join(W, "zn_paa1_m__A3_fq", "receipt.json")); tx = open(os.path.join(W, "zn_paa1_m__A3_fq", "zn_paa1_m__A3_fq.inp")).read()
        chk("! r2SCAN-3c TightSCF Freq SMD(WATER)\n" in tx and "* xyz 1 1\n" in tx and rec["decision"].endswith("amend1") and rec["seal_sha256"] == h and
            "! r2SCAN-3c TightSCF SMD(WATER) SMD18\n" in open(os.path.join(W, "i3_paa1_m__A1_sp", "i3_paa1_m__A1_sp.inp")).read() and "TightOpt SMD(WATER) SMD18\n" in open(os.path.join(W, "i3__R1_opt", "i3__R1_opt.inp")).read(),
            "입력: 단일점 · 이완 · 진동의 낱말과 전하 · 요오드에만 SMD18 · 영수증에 개정 1 과 세트 지문")
        st = status(root, W)
        chk("종       4/4 끝" in st and "러너     끝" in st and "[끝] i3 " in st, "감시 화면: 끝난 모습")
        # ── 허수 모드를 실제 출력 글에서 ──
        W2 = os.path.join(T, "w2")
        rc, o = go(W2, plan_="i3_paa1_m__A2_fq=imag", names=["i3_paa1_m"])
        x0, x1 = (read_xyz(os.path.join(W2, "i3_paa1_m__A2_" + k)) for k in ("opt/i3_paa1_m__A2_opt_final.xyz", "po/i3_paa1_m__A2_po_start.xyz"))
        mv = [dist(p, q) for (_, p), (_, q) in zip(x0, x1)]
        x2, x3 = (read_xyz(os.path.join(W2, "i3_paa1_m__A2_" + k)) for k in ("po/i3_paa1_m__A2_po_final.xyz", "pf/i3_paa1_m__A2_pf_start.xyz"))
        chk(rc == 0 and abs(mv[-1] - 0.30) < 1e-6 and max(mv[:-1]) < 1e-6 and abs(x1[-1][1][0] - x0[-1][1][0] - 0.30) < 1e-6 and "밀어서 다시 fq A2" in o, "허수 모드의 벡터를 출력에서 읽어 가장 크게 움직이는 원자를 0.30 Å 민다")
        chk(max(dist(p, q) for (_, p), (_, q) in zip(x2, x3)) < 1e-6 < dist(x3[-1][1], x0[-1][1]), "밀어서 이완한 구조로 진동을 다시 낸다 (처음 구조가 아니라)")
        t = open(os.path.join(W2, "i3_paa1_m__A2_fq", "i3_paa1_m__A2_fq.out")).read()
        cut_ = t[:t.index("NORMAL MODES") + 3000] + "\nend"
        chk(refuses(lambda: mode_vector(t.replace("-45.31", " 45.31"), 16), "없는 출력") and refuses(lambda: mode_vector(cut_, 16), "다 못 읽었다") and refuses(lambda: mode_vector(t, 17), "다 못 읽었다"), "⛔음성: 허수가 없거나 · 표가 잘렸거나 · 원자 수가 다르면 밀지 않는다")
        # ── 확인에 걸리면 · 상한 · 다른 세트 · 바뀐 출력 · 올린 사본 ──
        os.environ["FAKE_ORCA_E"] = "paa1_m__A4_opt=-101,paa1_m__A4_fq=-101," + os.environ["FAKE_ORCA_E"]      # 단일점에서 3 eV 위였던 것이 이완 뒤 제일 낮다
        W3 = os.path.join(T, "w3"); n0 = len(calls())
        rc, o = go(W3)
        chk(rc == 5 and "paa1_m" in open(os.path.join(W3, "STOPPED.txt")).read() and not any(x.startswith("zn_") or x.startswith("i3_paa") for x in calls()[n0:]) and "⛔ 줄이지 않는다" in o, "⛔음성: 줄인 규칙이 놓친 종이 있으면 나머지를 시작하지 않는다 (5)")
        chk(go(W3, names=["i3_paa1_m"], past_check=True)[0] == 0 and go(W3, names=["paa1_m", "i3_paa1_m"], past_check=True)[0] == 0 and "② 확인에 걸린 종 paa1_m" in open(os.path.join(W3, "END.txt")).read(), "사용자가 정한 뒤에는 --past_check 로 지나가고, 걸린 종은 끝 표시에 남는다")
        rj = os.path.join(W2, "i3_paa1_m__A1_sp", "receipt.json"); q = load(rj); q["wall_s"] = 7200.0; dump(rj, q)
        chk(go(W2, names=["paa1_m"], cap_h=2.0)[0] == 5 and "상한 2 h" in open(os.path.join(W2, "STOPPED.txt")).read() and go(W2, names=["i3"], cap_h=3.0)[0] == 0, "⛔음성: 쓴 시간이 상한에 닿으면 새 잡을 시작하지 않는다 (5)")
        chk(go(W, names=["nope"])[0] == 2, "⛔음성: 세트에 없는 종이면 거부")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=4"
        chk(go(os.path.join(T, "w5"), names=["i3"])[0] == 4 and not os.path.exists(os.path.join(T, "w5", "i3__R1_opt")), "⛔음성: 디스크가 모자라면 새 잡을 시작하지 않는다 (4)")
        os.environ["ZN_ORCA_TEST_HOST"] = "cores=10,load=1.0,mem=40000,disk=100"
        ff = os.path.join(W2, "i3_paa1_m__A2_opt", "i3_paa1_m__A2_opt_final.xyz"); t = open(ff).read(); open(ff, "w").write(xyz_text(push(x0, [[0.0, 0.0, 0.1]] * len(x0)), "moved"))
        rc, o = cli("run", root, "--work", W2, "--orca", orca, "--species", "i3_paa1_m")
        chk(rc == 2 and "앞 잡의 결과가 바뀌었다" in open(os.path.join(W2, "STOPPED.txt")).read() and not os.path.exists(os.path.join(W2, ".lock")), "⛔음성: 앞 잡의 끝 구조가 바뀌었으면 그 뒤를 이어 가지 않고, 까닭을 적고 잠금을 푼다")
        open(ff, "w").write(t)
        jf = os.path.join(T, "read.json")
        a, b, c, c2 = cli("check", root, "--approved"), cli("status", root, "--work", W, "--width", "60"), cli("read", root, "--work", W, "--json", jf, "--show"), cli("read", root, "--work", W)
        chk(a[0] == b[0] == c[0] == 0 and "종 4 · 시작 구조 22" in a[1] and "amend1" in a[1] and max(map(Z.cells, b[1].split("\n"))) <= 60 and "── zn_paa1_m · 가장 낮은 것 A3" in c[1] and load(jf)["species"] == recs and load(jf)["rule"] == RULE,
            "명령줄: 대조 (비준까지) · 감시 (폭 맞춤) · 판독 (JSON = 함수가 낸 것)")
        chk(c2[0] == 0 and c2[1].count("다 끝났다") == 4 and "eV" not in c2[1] and "A3" not in c2[1], "명령줄: --show 를 안 주면 판독의 화면에 이름표도 폭도 안 나온다")
        chk(cli("run", root, "--orca", orca)[0] == 2 and cli("status", root, "--work", W, W2)[0] == 2 and cli("read", root, "--work", W, W2)[0] == 2, "⛔음성: 작업 폴더가 없거나 · 감시에 둘을 주거나 · 한 종이 두 폴더에 있으면 안 한다")
        q = load(os.path.join(W3, "RUNNER.json")); q["seal"] = "0" * 64; dump(os.path.join(W3, "RUNNER.json"), q)
        chk(go(W3)[0] == 2 and refuses(lambda: read(root, [W, W2]), "두 폴더에"), "⛔음성: 다른 세트의 작업 폴더 · 한 종이 두 폴더에 있으면 거부")
        of = os.path.join(W, "zn_paa1_m__A3_opt", "zn_paa1_m__A3_opt.out"); t = open(of).read()
        raw = Z.sha(of); open(of, "w").write(t.replace("A3_opt.inp", "<host>.inp", 0) + "<host>\n")
        nx = {r["종"]: r["남은_잡"] for r in read(root, [W])[0]}
        chk(nx["zn_paa1_m"] == ["A3 이완"] and nx["paa1_m"] == [], "⛔음성: 출력이 영수증과 다르면 쓰지 않는다")
        rel = "zn_paa1_m__A3_opt/zn_paa1_m__A3_opt.out"
        put = lambda a_, b_: [open(os.path.join(W, n), "w").write(f"{v}  {rel}\n") for n, v in (("RAW_SHA256SUMS", a_), ("SHA256SUMS", b_))]
        put(raw, Z.sha(of)); a = {r["종"]: r for r in read(root, [W])[0]}["zn_paa1_m"]
        put(raw, "0" * 64); b = {r["종"]: r["남은_잡"] for r in read(root, [W])[0]}["zn_paa1_m"]
        put("0" * 64, Z.sha(of)); c = {r["종"]: r["남은_잡"] for r in read(root, [W])[0]}["zn_paa1_m"]
        chk(a["남은_잡"] == [] and a["답"] == by["zn_paa1_m"]["답"] and b == c == ["A3 이완"], "올린 사본: 이름을 가린 출력은 원본 · 사본 지문이 둘 다 맞을 때만 같은 출력으로 읽는다")
        # ── 읽을 때의 더 깐깐한 확인 (반박 HH) ──
        put(raw, Z.sha(of)); one_ = lambda: {r["종"]: r for r in read(root, [W])[0]}["zn_paa1_m"]; ff, rf = os.path.join(W, "zn_paa1_m__A3_opt", "zn_paa1_m__A3_opt_final.xyz"), os.path.join(W, "zn_paa1_m__A3_opt", "receipt.json"); f0, r0, o0 = open(ff).read(), load(rf), open(of).read(); L_ = f0.split("\n"); w_ = L_[2].split(); hurt = {}
        moved = "\n".join(L_[:2] + [f"{w_[0]} {float(w_[1]) + 0.05:.6f} {w_[2]} {w_[3]}"] + L_[3:])
        open(ff, "w").write(moved); hurt["다른 구조"] = one_(); dump(rf, dict(r0, final_xyz_sha256=Z.sha(ff))); hurt["지문까지 고친 다른 구조"] = one_(); open(ff, "w").write(f0); dump(rf, {k: v for k, v in r0.items() if k != "final_xyz_sha256"}); hurt["구조의 지문이 없음"] = one_()
        dump(rf, {k: v for k, v in r0.items() if k != "out_sha256"}); hurt["출력의 지문이 없음"] = one_(); dump(rf, r0); open(of, "w").write("\n".join(x for x in o0.split("\n") if "Radius for O" not in x)); put(raw, Z.sha(of)); hurt["반지름이 안 찍힘"] = one_(); open(of, "w").write(o0); put(raw, Z.sha(of))
        chk(one_()["답"] == by["zn_paa1_m"]["답"] and all(x["남은_잡"] == ["A3 이완"] and x.get("못_읽은_것") for x in hurt.values()) and "마지막 좌표와 다르다" in str(hurt["지문까지 고친 다른 구조"]) and "안 찍혔다" in str(hurt["반지름이 안 찍힘"]), "⛔음성: 끝 구조의 파일이 바뀌었거나 (지문까지 고쳤어도) · 영수증에 지문이 없거나 · 용매 반지름이 출력에 없으면 그 구조를 안 쓰고 까닭을 적는다")
    finally:
        Z.LEDGER = real
        for z, x in zip((signal.SIGTERM, signal.SIGINT, signal.SIGHUP), old):
            signal.signal(z, x)
        for k, v in keep.items():
            os.environ.pop(k, None) if v is None else os.environ.update({k: v})
        shutil.rmtree(T, ignore_errors=True)
    print(f"zn_funnel selftest: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser(description="Zn 2 단계부터의 차례")
    ap.add_argument("cmd", choices=["build", "check", "run", "status", "read"]); ap.add_argument("set")
    ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--both", nargs="+", default=[]); ap.add_argument("--i3", action="store_true"); ap.add_argument("--approved", action="store_true")
    ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--orca", default=""); ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--cap_h", type=float); ap.add_argument("--np_cap", type=int, default=12)
    ap.add_argument("--min_np", type=int, default=4); ap.add_argument("--retry", action="store_true"); ap.add_argument("--past_check", action="store_true"); ap.add_argument("--json"); ap.add_argument("--show", action="store_true"); ap.add_argument("--width", type=int, default=150)
    a = ap.parse_args()
    root, W = os.path.abspath(a.set), [os.path.abspath(w) for w in a.work]
    if a.cmd in ("run", "status") and len(W) != 1 or a.cmd == "read" and not W:
        ap.error("--work 가 있어야 한다 (run · status 는 하나)")
    try:
        if a.cmd in ("build", "check"):
            sps, h = build(root, a.search, a.both, a.i3) if a.cmd == "build" else check(root)
            print(f"세트 확인 · 종 {len(sps)} · 시작 구조 {len(files(root)) - 1} · 봉인 {h}")
            if a.approved:
                print("비준 확인 · " + approved())
        elif a.cmd == "status":
            print(status(root, W[0], a.width))
        elif a.cmd == "read":
            recs, h = read(root, W)
            for r in recs:                                # 숫자와 이름표는 --show 를 줄 때만 — 표가 다 모이기 전의 화면에 값이 새지 않게 한다 (규칙 1)
                print(f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})" + "".join(f"\n  ⚠ {n}: {x}" for n, x in (r.get("못_읽은_것") or {}).items()) if r["남은_잡"] else "\n".join(lines(r)) if a.show else f"── {r['종']} · 다 끝났다")
            if a.json:
                dump(a.json, {"schema": "zn_funnel_read/v1", "seal_sha256": h, "rule": RULE, "species": recs})
        else:
            r = Funnel(root, W[0], a.orca, a.np_cap, a.retry, a.min_np)
            try:
                return r.go(a.species, a.cap_h, a.past_check)
            except Refuse as x:
                r.mark("STOPPED.txt", str(x)); raise
            finally:
                r.unlock()
    except Refuse as x:
        print(f"⛔ {x}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
