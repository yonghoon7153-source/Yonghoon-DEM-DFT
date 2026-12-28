#!/usr/bin/env python3
"""zn_strip.py — Zn 배터리 4 단계 (물을 하나씩 떼는 에너지 · 카드 2 절 ②) 의 종 · 시작 구조 훑기 · 세트 · 돌리기 · 감시 · 단계별 셈. 표준 라이브러리만 쓴다 (search 만 xtb 와 rdkit 이 있어야 한다).

  python3 tools/zn/zn_strip.py list
  python3 tools/zn/zn_strip.py search --xtb /절대/xtb --out D [--species 이름…] [--jobs 4]            시작 구조 훑기 (클라우드에서 · 입력이 되기 전)
  python3 tools/zn/zn_strip.py build  <세트> --search D…                                             세트를 짓고 봉인한다
  python3 tools/zn/zn_strip.py check  <세트> [--approved]                                             봉인 · 규칙 · 구조 대조 (--approved: 카드와 개정 1 의 비준까지)
  python3 tools/zn/zn_strip.py run    <세트> --work W --orca /절대/orca [--species 이름…] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/zn/zn_strip.py status <세트> --work W [--width 150]
  python3 tools/zn/zn_strip.py read   <세트> --work W… [--json F]                                     종마다 고른 것 · 훑기 폭 + 단계별 물 떼기 표
  python3 tools/zn/zn_strip.py --selftest

종 이름: w4 = [Zn(H₂O)₄]²⁺ (물 넷이 다 Zn 에 붙음) · w4_out2 = 거기에 물 둘이 둘째 껍질에 · coo_… = –COO⁻ 토막 (아이소부티르산 이온 · PAA 사슬 1) 이 함께 붙은 것 (전하 +1) · zn = 맨 Zn²⁺ · h2o.
  coo_w5 는 2 단계 첫 묶음의 zn_paa1_m 이 고른 구조, h2o 는 0 단계의 것을 그대로 받는다 (물속 값은 거기 것을 쓴다).
차례 · 고르기는 zn_funnel.py 의 것 그대로다 (개정 1 의 규칙 · 두 고르기 다). 여기서 더하는 것은 고른 구조 하나에 붙는 덧잡 넷이다: 기체 이완 · 그 구조의 기체 진동 ·
  연속 용매의 Zn 반지름을 2.10 → 1.39 Å 로 바꾼 단일점 (개정 1 ⑥) · 혼성 범함수 단일점 (첫 단계의 종만 · 카드 1b '순서_확인'). 뒤의 둘은 확인 잡이라, ORCA 가 그 낱말을 안 받으면 까닭을 적고 나머지를 잇는다.
꼴 = 끝난 구조에서 센다: Zn–O < 2.60 Å 인 물 수 · 그 밖의 물 수 · 토막이 붙었나. 토막이 산소 하나로 붙나 둘로 붙나는 가르지 않는다 (낮은 쪽이 답이고 몇으로 붙었는지는 표에 적는다).
왜 따로인가: zn_search.py · zn_funnel.py 는 도는 2 단계가 지문으로 붙들고 있다. 그 묶음이 다 올라오면 합친다.

⛔ 이 도구가 못 하는 것
  · 장벽을 내지 않는다 — 단계 에너지는 앞뒤 상태의 차다.  · 전역 최저를 찾지 않는다 (zn_funnel.py 와 같다).
  · Zn 반지름을 바꾼 값을 ORCA 가 못 내면 (낱말을 안 받거나 반지름이 그대로면) 그 칸은 빈다 — 마지막 구조로 PySCF 에서 따로 낸다. 그 값이 없으면 바인더가 있고 없음의 차를 문장으로 쓰지 않는다.
  · 사슬 3 으로 첫 단계를 확인하는 종은 아직 없다 (사슬 길이를 읽은 뒤 만든다).
"""
import argparse
import hashlib
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
from itertools import zip_longest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_funnel as F  # noqa: E402
import zn_orca as Z  # noqa: E402
import zn_search as S  # noqa: E402
import zn_starts as T  # noqa: E402
from zn_orca import EV, Refuse, dump, load  # noqa: E402
from zn_starts import CUT_FIRST, bonded, dist, mul, perp, rand_unit, read_xyz, sub, unit, water_at, xyz_text  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
NAME = re.compile(r"(coo_)?w([0-6])(?:_out([1-3]))?")
SEARCHED = ["w6", "w5", "coo_w4", "w5_out1", "coo_w4_out1", "w4", "coo_w3", "w4_out2", "coo_w3_out2", "w3", "coo_w2", "w2", "coo_w1", "w1", "coo_w0"]      # 도는 차례 — 문장을 쓸 첫 단계의 종부터
FIRST = {"w6", "w5", "coo_w4", "w5_out1", "coo_w4_out1"}                  # 혼성 단일점까지 내는 종 (coo_w5 · h2o 도)
RAW0, RAW2 = "db/raw/zn_binder_cluster_2026_12_23/hit2_1224_090542", "db/raw/zn_step2a_2026_12_24"
GIVEN = {"h2o": {"q": 0, "extra": ["hy"]}, "coo_w5": {"q": 1, "extra": ["rz", "hy", "go", "gf"]}, "zn": {"q": 2, "extra": ["ws", "gs", "rz"]}}      # 훑지 않고 구조를 받는 종
ORDER = ["h2o", "coo_w5", "w6", "w5"] + SEARCHED[2:] + ["zn"]             # 받은 종이 먼저 — 확인 잡의 낱말을 ORCA 가 받는지 첫 시간에 안다 · 원자 하나는 맨 뒤
EXTRA = {"go": ("r2o", "기체 이완"), "gf": ("r2f", "기체 진동"), "rz": ("r2e", "Zn 반지름 1.39 Å"), "hy": ("hyb", "혼성 단일점"), "ws": ("r2e", "물속 단일점"), "gs": ("r2e", "기체 단일점")}
GAS, NOTE = {"go", "gf", "gs"}, {"rz", "hy"}                              # NOTE = 확인 잡 (주 숫자가 아니다)
R_ZN = {"smd": 2.10, "smdz": 1.39}                                        # Å — ORCA 가 SMD 에서 쓰는 값 (2 단계의 진짜 출력에서 읽음) · 개정 1 ⑥ 이 바꿔 보라는 값
STD_1M, STD_W = 0.0820, 0.1031                                            # eV · 298.15 K: 1 기압 → 1 M (RT ln 24.46) · 물 55.34 M (RT ln 55.34) — 카드 2 절 '표준 상태'
TOOL, STAGE, TITLE, LATER = "tools/zn/zn_strip.py", "4", "4 단계 (물을 하나씩 떼기)", "물 하나씩 떼는 에너지를 셈한다 (기준은 계산 전에 정했다 = 카드 2 절 ② · 개정 1)"      # 3 단계의 도구 (zn_bind.py) 가 제 것으로 바꿔 쓴다
Z.ENV["smdz"], Z.ENV_NAME["smdz"] = Z.ENV["smd"], "물 (SMD · Zn 반지름 1.39 Å)"
Z.LEVELS["hyb"] = {"kw": ["wB97X-D4", "def2-TZVPP", "TightSCF"], "freq": False, "이름": "ωB97X-D4/def2-TZVPP 단일점"}
F.KIND.update(EXTRA)
F.SOFT.add("skip")


# ── 종 ──────────────────────────────────────────────────────────────────────
def parse(name):
    """'coo_w4_out1' → {'kind', 'coo', 'in', 'out', 'q', 'main'} — 모르는 이름은 거부한다."""
    m = NAME.fullmatch(name)
    if not m or (not m[1] and m[2] == "0"):
        raise ValueError(f"모르는 종 이름 {name!r}")
    i, o = int(m[2]), int(m[3] or 0)
    return {"name": name, "kind": "ZnL", "coo": bool(m[1]), "in": i, "out": o, "q": 1 if m[1] else 2, "main": f"w{i}o{o}" + ("b" if m[1] else "")}


def n_atoms(sp):
    return 1 + 3 * (sp["in"] + sp["out"]) + 13 * sp["coo"]                 # 아이소부티르산 이온 C₄H₇O₂ = 13


def shape(atoms):
    """끝난 구조의 꼴 — 'w4o1b' = 붙은 물 넷 · 밖의 물 하나 · 토막이 붙음 (떨어졌으면 x · 토막이 없으면 글자 없음)."""
    z, C = next(p for e, p in atoms if e == "Zn"), [p for e, p in atoms if e == "C"]
    O = [(dist(p, z) < CUT_FIRST, any(bonded("O", p, "C", q) for q in C)) for e, p in atoms if e == "O"]
    return f"w{O.count((True, False))}o{O.count((False, False))}" + (("b" if (True, True) in O else "x") if C else "")


def teeth(atoms):
    """토막의 산소 몇이 Zn 에 붙었나."""
    return T.shell(atoms)["carboxyl_o"]


_state = S.state_of


def state_of(kind, before, after):
    """→ 꼴 · 또는 버리는 까닭 ('✗ …' 은 zn_search.py 의 것 그대로)."""
    s = _state(kind, before, after)
    return s if s.startswith("✗") else shape(after)


# ── 시작 놓기 ────────────────────────────────────────────────────────────────
def stand(lig):
    """맨 앞 셋이 카복실 C · O · O 인 토막을 zn_starts 의 자세 (C 원점 · O 둘은 +x 쪽) 로 돌린다."""
    c, a, b = (p for _, p in lig[:3])
    ex = unit(sub(mul(T.add(a, b), 0.5), c)); ey = perp(ex, sub(a, c)); Q = [ex, ey, T.cross(ex, ey)]
    return [(e, [T.dot(q, sub(p, c)) for q in Q]) for e, p in lig]


def bare(n_in, n_out, rng):
    """Zn 둘레에 물 n_in (2.08 Å) · 둘째 껍질에 n_out (3.9 Å) 을 난수 방향으로."""
    for _ in range(400):
        at = [("Zn", [0.0, 0.0, 0.0])]
        for n, d, w, near in ((n_in, 2.08, 0.03, 1.75), (n_out, 3.9, 0.3, 1.65)):
            for _w in range(n):
                for _try in range(400):
                    u = rand_unit(rng)
                    if d < 3 and any(T.dot(u, unit(p)) > math.cos(math.radians(62)) for e, p in at if e == "O"):
                        continue
                    m = water_at(mul(u, d + rng.uniform(-w, w)), u, perp(u, rand_unit(rng)))
                    if all(dist(p, q) >= near for _, p in m for e, q in at if e != "Zn"):
                        at += m
                        break
        if len(at) == 1 + 3 * (n_in + n_out):
            return at
    raise RuntimeError("물을 놓을 자리가 없다")


def place(sp, seed):
    """시작 하나. 토막이 있으면 반은 산소 하나로 · 반은 둘로 붙인다."""
    rng = random.Random(seed + 1)
    if not sp["coo"]:
        return bare(sp["in"], sp["out"], rng)
    lig = stand(S.rd_ligand(S0("paa1_m"), seed))
    for _ in range(300):
        a = T.random_complex(lig, sp["in"], sp["out"], rng.choice(("mono", "chelate")), rng)
        if all(dist(a[0][1], p) > (2.0 if e == "H" else 1.85) for e, p in a[1:]) and not S.squeezed(a):
            return a
    raise RuntimeError("Zn 을 놓을 자리가 없다")


def choose(rows, top):
    """묶음 · 꼴마다 점수가 낮은 서로 다른 구조 top 개. 토막이 붙은 꼴은 산소 하나로 붙은 것과 둘로 붙은 것을 따로 줄 세워 번갈아 넣는다 (한쪽이 모자라면 다른 쪽으로 채운다).
    한 줄로 세우면 안 되는 까닭: [Zn(H₂O)₄(토막)]⁺ 에서 이완에 쓴 GFN2-xTB 는 둘로 붙은 꼴이 0.3 eV 낮다고 하고 차례를 세우는 점수는 하나로 붙은 꼴이 0.2 eV 낮다고 한다 — 점수만 따르면 둘로 붙은 꼴이 DFT 까지 못 간다."""
    if not any(r["state"].endswith("b") for r in rows):
        return _choose(rows, top)
    out = []
    for b in sorted({r["batch"] for r in rows}):
        for st in sorted({r["state"] for r in rows if r["batch"] == b and not r["state"].startswith("✗")}):
            mine = [r for r in rows if r["batch"] == b and r["state"] == st]
            two = sorted((q for q in (_choose([r for r in mine if teeth(r["atoms"]) == n], top) for n in (0, 1, 2)) if q), key=lambda q: q[0]["s"])
            for i, r in enumerate([x for p in zip_longest(*two) for x in p if x][:top], 1):
                twin = next((o for o in out if o["state"] == st and o["batch"] != b and not o["same_as"] and S.same((r["e"], r["atoms"]), (o["e"], o["atoms"]))), None)
                out.append(dict(r, tag=f"{b}{i}", rank=i, same_as=twin["tag"] if twin else None))
    return out


_choose = S.choose
S0 = S.parse_name                                                         # 2 단계의 이름 읽기 (토막을 만들 때만 쓴다)


def _one(job):
    """zn_search._one 과 같고 놓는 법 · 꼴만 여기 것이다."""
    xtb, sp, how, (batch, k, a) = job
    out = {"batch": batch, "k": k, "e": None, "s": None, "atoms": None, "ver": ""}
    try:
        a = place(sp, S.seed_of(sp["name"], batch, k)) if a is None else a
        r = S.relax(xtb, a, sp["q"], how)
        st = state_of(sp["kind"], a, r[0] if r else None)
        if r:
            out.update(e=r[1], atoms=r[0], ver=r[2])
        if not st.startswith("✗"):
            out["s"] = S.score(xtb, r[0], sp["q"])
            st = "✗ 점수를 못 냄" if out["s"] is None else st
    except RuntimeError as e:
        st = f"✗ 시작 못 만듦 ({e})"
    return dict(out, state=st)


def search(xtb, out, todo, jobs, k=None, top=None):
    """종마다 zn_search.run 을 두 걸음으로 (개정 1 의 시작 수 · 넘기는 수). 이름 · 놓는 법 · 주 꼴 · 고르는 줄만 여기 것으로 바꿔 부른다."""
    keep, bad = {n: getattr(S, n) for n in ("parse_name", "n_atoms", "_one", "MAIN", "choose")}, 0
    try:
        S.parse_name, S.n_atoms, S._one, S.choose = parse, n_atoms, _one, choose
        for name in todo:
            S.MAIN = {**keep["MAIN"], "ZnL": parse(name)["main"]}
            bad |= S.run(xtb, out, [name], k or F.RULE["starts"]["ZnL"], top or F.RULE["pass"], jobs, {"_도구": "tools/zn/zn_strip.py (zn_search.py 를 부른다)", **({"토막의_차례": "산소 하나로 붙은 것과 둘로 붙은 것을 따로 줄 세워 번갈아 넣었다"} if parse(name)["coo"] else {})}, two_step=True)
    finally:
        for n, v in keep.items():
            setattr(S, n, v)
    return bad


# ── 세트 ────────────────────────────────────────────────────────────────────
def extra_of(name):
    return ["go", "gf", "rz"] + ["hy"] * (name in FIRST)


def given_start(name):
    """앞 단계가 고른 구조를 원자료에서 읽는다 → (구조, 물속 값 {E, G, 어디서}). 고른 이름표는 첫 묶음의 판독 기록에서 온다."""
    if name == "zn":
        return [("Zn", [0.0, 0.0, 0.0])], None
    wide = 0.0
    if name == "h2o":
        d, j = os.path.join(REPO, RAW0, "h2o_r2_smd"), "h2o_r2_smd"
        g, eg = os.path.join(d, j + "_final.xyz"), d
    else:
        rec = load(os.path.join(REPO, "db/properties/zn_step2_first_set_reading_2026_12_28.json"))
        r = next(r for r in rec["도구_출력 (에너지 단위 Eh)"] if r["종"] == "zn_paa1_m"); a = r["답"]; wide = max(d["훑기_폭_eV"] for d in r["고른_것"].values())
        hits = [os.path.join(REPO, RAW2, m, f"zn_paa1_m__{a['이름표']}_{a['잡']}") for m in sorted(os.listdir(os.path.join(REPO, RAW2)))]
        eg = next(h for h in hits if os.path.isdir(h))
        d = eg[:-3] + {"fq": "_opt", "pf": "_po"}[a["잡"]]; g = os.path.join(d, os.path.basename(d) + "_final.xyz")
    s = load(os.path.join(eg, "receipt.json"))["summary"]
    rel = lambda p: os.path.relpath(p, REPO).replace(os.sep, "/")
    at = read_xyz(g)
    return at, {"E": s["E"], "G": s["G"], "폭": wide, "토막_산소": teeth(at) if name != "h2o" else None, "값": rel(eg), "구조": rel(g)}


def build(root, dirs):
    """훑기 결과 + 앞 단계의 구조 → 세트. 주 꼴의 구조만 옮긴다."""
    if os.path.exists(os.path.join(root, "SHA256SUMS")):
        raise Refuse("이미 봉인된 세트다 — 새 폴더로 만든다")
    os.makedirs(os.path.join(root, "starts"), exist_ok=True)
    put = lambda n, txt: open(os.path.join(root, "starts", n), "w", encoding="ascii", newline="\n").write(txt)
    out = []
    for n in ORDER:
        if n in GIVEN:
            a, val = given_start(n); g = GIVEN[n]
            put(f"{n}__R1.xyz", xyz_text(a, f"{n} given structure"))
            out.append({"name": n, "kind": "given", "q": g["q"], "env": "smd", "main": shape(a) if n == "coo_w5" else "given", "mode": "given", "K": 1, "pass": 1, "extra": g["extra"], "받은_값": val,
                        "tags": [{"tag": "R1", "batch": "R", "rank": 1, "same_as": None}]})
            continue
        d = [os.path.join(x, n) for x in dirs if os.path.exists(os.path.join(x, n, "SEARCH.json"))]
        if len(d) != 1:
            raise Refuse(f"{n}: 훑기 결과가 {len(d)} 개다 (하나여야 한다)")
        doc, sp, tags = load(os.path.join(d[0], "SEARCH.json")), parse(n), []
        for t in doc["고른_것"]:
            if t["꼴"] != sp["main"]:
                continue
            tags.append({"tag": t["이름표"], "batch": t["이름표"][0], "rank": t["묶음_순위"], "same_as": t["같은_구조"]})
            if not t["같은_구조"]:
                txt = open(os.path.join(d[0], t["file"]), encoding="ascii").read()
                if hashlib.sha256(txt.encode()).hexdigest() != t["sha256"]:
                    raise Refuse(f"{n} {t['이름표']}: 훑기 기록의 지문과 다르다")
                put(f"{n}__{t['이름표']}.xyz", txt)
        out.append({"name": n, "kind": sp["kind"], "q": sp["q"], "env": "smd", "main": sp["main"], "mode": "both", "K": doc["K_묶음마다"], "pass": doc["묶음마다_쓴_수"],
                    "extra": extra_of(n), "tags": tags})
    dump(os.path.join(root, "FUNNEL.json"), {"schema": "zn_strip/v1", "_설명": f"{TITLE} 의 시작 구조와 차례의 규칙 — 결과가 아니다. 받은_값 = 앞 단계의 원자료에서 옮긴 값.", "_도구": TOOL,
                                             "orca": Z.VERSION, "rule": F.RULE, "levels": F.levels(), "species": out})
    with open(os.path.join(root, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{Z.sha(os.path.join(root, r))}  {r}\n" for r in F.files(root))
    return check(root)


def check(root):
    """봉인 · 규칙 · 구조 대조 → (종 목록, 봉인 지문). 어긋나면 Refuse."""
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    want = dict(reversed(ln.split("  ", 1)) for ln in open(p, encoding="ascii").read().splitlines())
    have = F.files(root)
    if set(have) != set(want):
        raise Refuse(f"봉인 목록과 파일이 다르다: {sorted(set(have) ^ set(want))[:3]}")
    bad = [r for r in have if Z.sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    doc = load(os.path.join(root, "FUNNEL.json"))
    if (doc.get("schema"), doc["rule"], doc["levels"], doc["orca"]) != ("zn_strip/v1", F.RULE, F.levels(), Z.VERSION):
        raise Refuse("세트의 규칙 · 계산 수준 · ORCA 판이 도구의 것과 다르다")
    if [s["name"] for s in doc["species"]] != ORDER:
        raise Refuse("세트의 종이나 차례가 도구의 것과 다르다")
    used = set()
    for s in doc["species"]:
        n, g = s["name"], GIVEN.get(s["name"])
        sp = None if g else parse(n)
        if (s["kind"], s["q"], s["env"], s["mode"], s["extra"]) != (("given", g["q"], "smd", "given", g["extra"]) if g else (sp["kind"], sp["q"], "smd", "both", extra_of(n))):
            raise Refuse(f"{n}: 갈래 · 전하 · 용매 · 고르기 · 덧잡이 종의 것과 다르다")
        if sp and (s["main"] != sp["main"] or s["K"] != F.RULE["starts"][sp["kind"]] or s["pass"] != F.RULE["pass"]):
            raise Refuse(f"{n}: 주 꼴 {s['main']} · 묶음마다 시작 {s['K']} · 넘긴 수 {s['pass']} 이 규칙과 다르다")
        for b in ("R",) if g else ("A", "B"):
            if not any(t["batch"] == b for t in s["tags"]):
                raise Refuse(f"{n}: 묶음 {b} 가 비었다")
        for t in s["tags"]:
            if t["same_as"]:
                if not any(o["tag"] == t["same_as"] and not o["same_as"] for o in s["tags"]):
                    raise Refuse(f"{n} {t['tag']}: 같은 구조로 적힌 {t['same_as']} 이 없다")
                continue
            fn = f"starts/{n}__{t['tag']}.xyz"; used.add(fn)
            a = read_xyz(os.path.join(root, fn)) if fn in want else None
            if a is None:
                raise Refuse(f"{n} {t['tag']}: 시작 구조가 없다")
            if sp and (len(a) != n_atoms(sp) or shape(a) != s["main"]) or n == "coo_w5" and (len(a), shape(a)) != (29, "w5o0b") or n in ("h2o", "zn") and len(a) != {"h2o": 3, "zn": 1}[n]:
                raise Refuse(f"{n} {t['tag']}: 원자 수나 꼴이 종의 것과 다르다 ({len(a)})")
    if used != set(want) - {"FUNNEL.json"}:
        raise Refuse(f"안 쓰는 시작 구조가 있다: {sorted(set(want) - {'FUNNEL.json'} - used)[:3]}")
    return doc["species"], Z.sha(p)


# ── 돌리기 ───────────────────────────────────────────────────────────────────
_read = Z.read_job


def read_job(root, work, job):
    """zn_orca.read_job 에 둘을 더한다: ① 출력에 찍힌 Zn 의 용매 반지름이 그 잡의 것인가 ② 확인 잡 (note) 의 낱말을 ORCA 가 안 받으면 그 잡만 '못 냄' 으로 두고 나머지를 잇는다."""
    r = _read(root, work, job)
    if r["ok"] and job["env"] in R_ZN and any(e == "Zn" for e, _ in read_xyz(os.path.join(root, "starts", job["start"]))):
        z = Z.parse_out(open(os.path.join(work, job["job"], job["job"] + ".out"), encoding="utf-8", errors="replace").read())["radii"].get("Zn")
        if z is None or abs(z - R_ZN[job["env"]]) > 0.01:
            r["why"].append(f"연속 용매의 Zn 반지름이 {z} Å 다 (있어야 할 값 {R_ZN[job['env']]:.2f})"); r.update(ok=False, code="solvent")
    if job["role"] == "note" and r["code"] in ("syntax", "solvent", "unknown"):
        r["code"] = "skip"
    return r


class Strip(F.Funnel):
    def job(self, s, kind, tag):
        j = super().job(s, kind, tag)
        return dict(j, stage=STAGE, env="gas" if kind in GAS else "smdz" if kind == "rz" else j["env"], role="note" if kind in NOTE else j["role"])

    def prepare(self, s, kind, tag):
        """덧잡의 시작 = 고른 구조 (물속에서 이완한 것 · 밀었으면 민 뒤의 것 · 받은 종은 봉인한 것), 기체 진동은 기체에서 이완한 것."""
        if kind not in EXTRA:
            return super().prepare(s, kind, tag)
        j = self.job(s, kind, tag)
        a = self.geom(s, "go", tag) if kind == "gf" else self.start(s, tag) if s["mode"] == "given" else self.geom(s, self.src[s["name"]], tag)
        x, i = os.path.join(self.root, "starts", j["start"]), os.path.join(self.root, j["input"])
        txt = xyz_text(a, f"{j['job']} start")
        for f in (x, i):
            os.makedirs(os.path.dirname(f), exist_ok=True)
        if os.path.exists(x) and open(x, encoding="ascii").read() != txt:
            raise Refuse(f"{j['job']}: 시작 구조가 앞에 지은 것과 다르다 — 앞 잡의 결과가 바뀌었다")
        open(x, "w", encoding="ascii", newline="\n").write(txt)
        t = Z.input_text(j, x)
        if j["env"] == "smdz":
            t = t.replace("\n* xyz ", f"\n%cpcm radius[30] {R_ZN['smdz']} end\n* xyz ", 1)
        open(i, "w", encoding="ascii", newline="\n").write(t)
        return j

    def by_teeth(self, s):
        """토막이 산소 하나로 붙은 것과 둘로 붙은 것의 최저 (진동까지 끝난 것 가운데) — 어느 쪽이 답이 됐는지만이 아니라 얼마나 차이 나는지 적어 두려고."""
        low = {}
        for x in (t["tag"] for t in s["tags"] if not t["same_as"]):
            for k, g in (("fq", "opt"), ("pf", "po")):
                r = self.row(s, k, x)
                if r is not None and r["ok"]:
                    n = str(teeth(self.geom(s, g, x)))
                    if n not in low or r["G"] < low[n]["G"]:
                        low[n] = {"이름표": x, "E": r["E"], "G": r["G"]}
        return low

    def plan(self, s):
        """물속 차례 (zn_funnel.plan) 가 끝나 답이 하나로 정해지면 그 구조에 덧잡을 붙인다."""
        if s["mode"] == "given":
            rec, tag = {"종": s["name"], "고른_것": {}, "민_것": {}, "버린_것": {}, "답": dict(s["받은_값"] or {}, 이름표="R1", 잡=None)}, "R1"
        else:
            nxt, rec = super().plan(s)
            if rec.pop("줄여도_된다", None) is not None:                    # 여기서는 두 고르기를 다 돌리므로 '줄여도 되나' 를 판정하지 않는다 — 차만 적는다
                rec["두_고르기의_차_eV"] = rec.pop("두_규칙의_차_eV")
            if nxt or not rec["답"]:
                return nxt, rec
            tag = rec["답"]["이름표"]
            self.__dict__.setdefault("src", {})[s["name"]] = {"fq": "opt", "pf": "po"}[rec["답"]["잡"]]
            rec["답"]["토막_산소"] = teeth(self.geom(s, self.src[s["name"]], tag))
            if s["main"].endswith("b"):
                rec["붙은_꼴마다"] = self.by_teeth(s)
        more = rec["덧잡"] = {}
        for k in s["extra"]:
            if k == "gf" and not more["go"]["꼴이_그대로"]:
                continue                                                  # 기체에서 다른 꼴이 됐다 — 그 진동은 안 본다
            r = self.row(s, k, tag)
            if r is None:
                return [(k, tag)], rec
            d = more[k] = {"됨": r["ok"], "E": r["E"] if r["ok"] else None, "까닭": " · ".join(r["why"])}
            if k == "go":
                now = state_of("ZnL", self.start(s, tag), self.geom(s, k, tag)) if r["ok"] else None
                d.update(꼴=now, 꼴이_그대로=now == (s["main"]))
            if k == "gf":
                d["가장_낮은_진동수"] = r["vmin"]
        return [], rec


def lines(rec):
    """종 하나의 기록을 사람이 읽는 줄로 — 덧잡이 됐는지까지 (에너지는 안 적는다)."""
    L, d = _lines(rec), rec.get("두_고르기의_차_eV")
    if d is not None:
        L.append(f"  두 고르기의 최저 차 (줄인 것 − 카드) {d:+.3f} eV")
    if "붙은_꼴마다" in rec:
        two = rec["붙은_꼴마다"]
        L.append("  토막이 산소 둘로 붙은 것 − 하나로 붙은 것 (최저 G) " + (f"{(two['2']['G'] - two['1']['G']) * EV:+.3f} eV" if len(two) == 2 else f"— (산소 {' '.join(two)} 로 붙은 것만 남았다)"))
    for k, d in (rec.get("덧잡") or {}).items():
        note = "" if d["됨"] else f" · ⛔ 못 냄: {d['까닭']}"
        if k == "go" and d["됨"] and not d["꼴이_그대로"]:
            note = f" · ⚠ 기체에서 꼴이 바뀐다 ({d['꼴']}) — 기체 칸에 안 쓴다"
        if k == "gf" and not d["됨"] and d["가장_낮은_진동수"] is not None:
            note = f" · ⚠ 허수 모드 {d['가장_낮은_진동수']:.0f} cm⁻¹ — 값 옆에 적는다"
        L.append(f"  {EXTRA[k][1]}: 됐다" + note if d["됨"] else f"  {EXTRA[k][1]}{note}")
    return L


def status(root, work, width=150):
    t = _status(root, work, width).replace("2 단계부터", TITLE, 1).split("\n")
    n = {k: [0, 0] for k in EXTRA}
    for d in os.listdir(work) if os.path.isdir(work) else []:
        m, rec = re.fullmatch(r"\w+?__\w+_(" + "|".join(EXTRA) + ")", d), load(os.path.join(work, d, "receipt.json")) or {}
        if m and rec.get("state") in ("done", "failed"):
            n[m[1]][rec["state"] == "failed"] += 1
    t = [x.rstrip() + "   앞 단계의 구조를 받아 덧잡만 한다" if re.fullmatch(rf"  \[\S+\] ({'|'.join(GIVEN)})\s*", x) else x for x in t]
    got = [f"{EXTRA[k][1]} {a + b}" + (f" (안 됨 {b})" if b else "") for k, (a, b) in n.items() if a + b]
    if got:
        i = next((i for i, x in enumerate(t) if x.startswith(("지금", "기계"))), len(t))
        t.insert(i, Z.cut("덧잡     " + " · ".join(got), width))
    if t[-1].startswith("판정"):
        t[-1] = Z.cut("판정     여기서는 안 한다 — 결과를 올린 뒤 " + LATER, width)
    return "\n".join(t)


_lines, _status = F.lines, F.status
F.Funnel, F.lines, F.check, F.state_of, Z.read_job = Strip, lines, check, state_of, read_job      # 러너 · 감시 · 판독이 이 세트의 종 · 꼴 · 덧잡을 쓰게 한다


# ── 단계별 셈 ────────────────────────────────────────────────────────────────
def atom_G(E, mass=65.38, T_=298.15):
    """원자 하나의 자유 에너지 (Eh · 1 기압 이상 기체의 병진만) = E + 5/2 kT − T S(Sackur–Tetrode)."""
    k, h, u, P = 1.380649e-23, 6.62607015e-34, 1.66053906660e-27, 101325.0
    lnq = 1.5 * math.log(2 * math.pi * mass * u * k * T_ / h ** 2) + math.log(k * T_ / P)
    return E + (2.5 - (lnq + 2.5)) * k * T_ / 4.3597447222071e-18


def values(recs):
    """종 → {'물속E', '물속G', '기체E', '반지름E', '혼성E', '폭', '토막_산소'} (Eh · 없으면 None). 기체에서 꼴이 바뀐 것은 기체 칸이 None 이다."""
    out = {}
    for r in recs:
        a, x = r.get("답") or {}, r.get("덧잡") or {}
        go = x.get("go") or {}
        v = {"물속E": a.get("E"), "물속G": a.get("G"), "기체E": go.get("E") if go.get("꼴이_그대로") else None, "혼성E": (x.get("hy") or {}).get("E"), "반지름E": (x.get("rz") or {}).get("E"),
             "폭": max((d["훑기_폭_eV"] for d in (r.get("고른_것") or {}).values() if d["훑기_폭_eV"] is not None), default=a.get("폭")), "토막_산소": a.get("토막_산소")}
        if r["종"] == "zn":
            e = (x.get("ws") or {}).get("E")
            v.update(물속E=e, 물속G=atom_G(e) if e is not None else None, 기체E=(x.get("gs") or {}).get("E"))
        out[r["종"]] = v
    return out


K = ("기체E", "물속E", "물속G", "반지름E", "혼성E")


def steps(v, water_gas):
    """단계별 물 떼기 (eV · 떼는 쪽 +). water_gas = 기체 물의 E (0 단계).
    먼 = 물 하나를 무한히 떼는 식 (ΔG 에 1 M 몫과 물 55.34 M 몫을 더한다) · 곁 = 뗀 물이 둘째 껍질에 남는 식 (조성이 같아 더할 것이 없다 · 처음 상태에서 센 누적)."""
    w = dict(v["h2o"], 기체E=water_gas, 반지름E=v["h2o"]["물속E"])          # 물에는 Zn 이 없다 — 반지름을 바꿔도 같은 값
    d = lambda p, q, k, scale=EV: None if None in (p[k], q[k]) else (p[k] - q[k]) * scale

    def off(a, b, k):
        """a → b + H₂O"""
        return None if None in (a[k], b[k], w[k]) else (b[k] + w[k] - a[k]) * EV + (STD_1M + STD_W if k == "물속G" else 0.0)
    far, near = [], []
    for lab, pre, n0 in (("바인더 없음", "w", 6), ("–COO⁻ 있음", "coo_w", 5)):
        tot = {k: 0.0 for k in K}
        for n in range(n0, 0, -1):
            a, b = v[f"{pre}{n}"], v["zn" if pre + str(n) == "w1" else f"{pre}{n - 1}"]
            row = {"줄": lab, "물": [n, n - 1], **{k: off(a, b, k) for k in K}, "폭": [a["폭"], b["폭"]], "토막_산소": [a["토막_산소"], b["토막_산소"]]}
            for k in K:
                tot[k] = None if None in (tot[k], row[k]) else tot[k] + row[k]
            far.append(dict(row, 누적=dict(tot)))
        for m in (1, 2):
            a, b = v[f"{pre}{n0}"], v[f"{pre}{n0 - m}_out{m}"]
            near.append({"줄": lab, "밖의_물": m, **{k: d(b, a, k) for k in K}, "폭": [a["폭"], b["폭"]], "토막_산소": [a["토막_산소"], b["토막_산소"]]})
    top = {"바인더 없음": 6, "–COO⁻ 있음": 5}
    one = {**{("먼", r["줄"]): r for r in far if r["물"][0] == top[r["줄"]]}, **{("곁", r["줄"]): r for r in near if r["밖의_물"] == 1}}
    diff = {q: {k: d(one[q, "–COO⁻ 있음"], one[q, "바인더 없음"], k, scale=1.0) for k in K} for q in ("먼", "곁")}
    wide = max((v[n]["폭"] for n in ("w6", "w5", "coo_w5", "coo_w4") if v[n]["폭"] is not None), default=None)
    t = {"먼": far, "곁": near, "첫_단계의_차 (–COO⁻ 있음 − 없음)": diff, "첫_단계_종의_가장_넓은_훑기_폭": wide}
    return dict(t, 첫_단계의_말=verdict(diff, wide))


def verdict(diff, wide, least=0.10):
    """첫 단계에서 –COO⁻ 가 물을 떼기 쉽게 하나 — 결과 전에 정한 규칙 (등록 문서 kb/projects/zn_step4_desolvation_2026_12_28.md §4). 문턱 = 0.10 eV (개정 1 ⑤) 와 훑기 폭 가운데 큰 것."""
    a, b, thr = diff["먼"], diff["곁"], max(least, wide or 0.0)
    if None in (a["물속E"], a["물속G"], b["물속E"], wide):
        return "아직 — 값이 다 안 모였다"
    s = 1 if a["물속E"] > 0 else -1
    if min(a["물속E"] * s, a["물속G"] * s) <= thr:
        return f"갈리지 않는다 (문턱 {thr:.2f} eV)"
    for k, ko in (("반지름E", "Zn 반지름에 따라 바뀐다 — 가르지 못한다"), ("혼성E", "범함수에 따라 바뀐다 — 가르지 못한다")):
        if a[k] is None:
            return f"아직 — 확인 값이 없다 ({k})"
        if a[k] * s <= thr:
            return ko
    if b["물속E"] * s <= 0:
        return "뗀 물을 어디에 두느냐에 따라 바뀐다 — 가르지 못한다"
    return f"–COO⁻ 가 붙어 있으면 첫 물이 {'더 어렵게' if s > 0 else '더 쉽게'} 떨어진다 (문턱 {thr:.2f} eV) — 사슬 3 의 첫 단계로 확인한 뒤에만 문장으로 쓴다"


def show(t):
    f = lambda x: "    —" if x is None else f"{x:+6.2f}"
    L = ["── 물을 하나씩 멀리 떼기 (eV · 떼는 쪽 + · 칸: 기체 ΔE · 물속 ΔE · 물속 ΔG · 물속 ΔE [Zn 1.39 Å] · 혼성 ΔE) — 단계의 차 | 처음부터의 합"]
    for r in t["먼"]:
        L.append(f"  {r['줄']:<8s} 물 {r['물'][0]} → {r['물'][1]}  " + " ".join(f(r[k]) for k in K) + "  |  " + " ".join(f(r["누적"][k]) for k in K[:4]))
    L.append("── 뗀 물이 둘째 껍질에 남기 (처음 상태에서 · eV · 같은 칸)")
    for r in t["곁"]:
        L.append(f"  {r['줄']:<8s} 밖의 물 {r['밖의_물']}  " + " ".join(f(r[k]) for k in K))
    L.append("── 첫 단계의 차 (–COO⁻ 있음 − 없음 · 같은 칸)")
    L += [f"  {k}: " + " ".join(f(d[x]) for x in K) for k, d in t["첫_단계의_차 (–COO⁻ 있음 − 없음)"].items()]
    return L + ["  → " + t["첫_단계의_말"], "  ⛔ 장벽이 아니다 · 문헌 값과 한 축에 놓지 않는다"]


# ── 시험 ────────────────────────────────────────────────────────────────────
def selftest():
    import contextlib
    import io
    import signal
    ok = bad_ = 0

    def chk(c, m):
        nonlocal ok, bad_
        print(("  ⭕ " if c else "  ⛔ ") + m)
        ok, bad_ = ok + bool(c), bad_ + (not c)

    def refuses(f, frag, exc=Refuse):
        try:
            f()
        except exc as x:
            return frag in str(x)
        return False
    # ① 이름 · 꼴
    a, b = parse("w4_out2"), parse("coo_w0")
    chk((a["q"], a["main"], n_atoms(a), b["q"], b["main"], n_atoms(b)) == (2, "w4o2", 19, 1, "w0o0b", 14) and n_atoms(parse("coo_w4_out1")) == 29, "이름: 전하 · 주 꼴 · 원자 수")
    chk(all(refuses(lambda x=x: parse(x), "모르는", ValueError) for x in ("w0", "w7", "coo", "w4_out0", "zn_paa1_m", "coo_w4out1", "")), "⛔음성: 모르는 이름 · 물이 없는 맨 Zn 을 거부")
    chk(set(SEARCHED) | set(GIVEN) == set(ORDER) and len(ORDER) == len(set(ORDER)) == 18 and FIRST < set(ORDER), "종 목록: 훑는 열다섯 + 받는 셋 · 겹치지 않는다")
    S.rd_ligand = lambda sp, seed: S.fake_ligand(None, seed)              # rdkit 없이 — 같은 분자를 식으로
    for n in ("w6", "w1", "w5_out1", "coo_w4", "coo_w0", "coo_w4_out1"):
        sp = parse(n); at = [place(sp, 1000 + i) for i in range(12)]
        chk(all(len(x) == n_atoms(sp) and shape(x) == sp["main"] for x in at) and at[0] == place(sp, 1000) != at[1], f"놓기 {n}: 원자 수 · 꼴이 이름과 같고 씨앗마다 다르다")
    k = {teeth(place(parse("coo_w3"), i)) for i in range(20)}
    chk(k == {1, 2}, "놓기: 토막이 산소 하나로 붙은 것과 둘로 붙은 것이 다 나온다")
    chk(all(dist(x[0][1], p) > (2.0 if e == "H" else 1.85) for n in ("coo_w5", "coo_w3_out2", "w4_out2") for x in (place(parse(n), i) for i in range(25)) for e, p in x[1:]), "놓기: Zn 에 너무 가까이 놓인 원자가 없다")
    lig = S.fake_ligand(None, 5); q = [(e, T.rot([1.0, 2.0, 0.5], 0.8, T.add(p, [3.0, 1.0, -2.0]))) for e, p in lig]; r = stand(q)
    chk(max(abs(dist(q[i][1], q[j][1]) - dist(r[i][1], r[j][1])) for i in range(13) for j in range(i)) < 1e-9 and abs(T.norm(r[0][1])) < 1e-9 and r[1][1][0] > 0 and r[2][1][0] > 0 and abs(r[1][1][2]) < 1e-9, "토막을 바로 세워도 모양은 그대로다")
    w5 = place(parse("coo_w5"), 3)
    u = unit(w5[14][1]); far = [(e, T.add(p, mul(u, 1.7))) if 14 <= j < 17 else (e, p) for j, (e, p) in enumerate(w5)]
    chk(shape(far) == "w4o1b" and state_of("ZnL", w5, far) in ("w4o1b",) and state_of("ZnL", w5, None).startswith("✗"), "꼴은 끝난 구조에서 센다 — 물 하나가 멀어지면 w4o1b")
    off = [(e, [c + 9.0 for c in p]) if 1 <= j < 14 else (e, p) for j, (e, p) in enumerate(w5)]
    chk(shape(off) == "w5o0x", "⛔음성: 토막이 떨어지면 x — 붙은 꼴로 세지 않는다")
    h = next(j for j, (e, _) in enumerate(w5) if e == "H" and j > 14)
    chk(state_of("ZnL", w5, [(e, [c + 5 for c in p]) if j == h else (e, p) for j, (e, p) in enumerate(w5)]) == "✗ 양성자 이동", "⛔음성: 양성자가 옮겨 가면 버린다")
    # 고르는 줄 — 산소 하나로 붙은 꼴과 둘로 붙은 꼴
    sets, i_ = {1: [], 2: []}, 0
    while min(map(len, sets.values())) < 6:
        x_ = place(parse("coo_w3"), 5000 + i_); sets[teeth(x_)].append(x_); i_ += 1
    mk_ = lambda b_, n_, j_, s0: {"batch": b_, "k": 10 * n_ + j_, "state": "w3o0b", "e": -50.0 - n_ - 0.1 * j_, "s": s0 + 0.001 * j_, "atoms": sets[n_][j_]}
    ra = [mk_("A", 1, j_, -1.0) for j_ in range(6)] + [mk_("A", 2, j_, -0.9) for j_ in range(6)]; pa = choose(ra, 4); n_of = lambda P_: [teeth(p_["atoms"]) for p_ in P_]
    chk([p_["k"] for p_ in pa] == [10, 20, 11, 21] and [p_["tag"] for p_ in pa] == ["A1", "A2", "A3", "A4"] and [p_["rank"] for p_ in pa] == [1, 2, 3, 4] and n_of(_choose(ra, 4)) == [1, 1, 1, 1] and n_of(choose(ra[:6] + [dict(r_, s=r_["s"] - 0.2) for r_ in ra[6:]], 3)) == [2, 1, 2], "고르기: 산소 하나 · 둘로 붙은 꼴을 번갈아 — 점수만 따르면 하나로 붙은 것만 남는 자리다")
    pb = choose(ra + [mk_("B", 2, 0, -0.9), mk_("B", 1, 3, -1.0), mk_("B", 1, 5, -1.0)], 4); b_ = [p_ for p_ in pb if p_["batch"] == "B"]
    chk([(p_["tag"], p_["k"], p_["same_as"]) for p_ in b_] == [("B1", 13, None), ("B2", 20, "A2"), ("B3", 15, None)], "고르기: 한쪽이 모자라면 다른 쪽으로 채우고 · 다른 묶음에서 이미 고른 구조는 그 이름표로 가리킨다")
    rw = [{"batch": "A", "k": j_, "state": "w3o1", "e": -5.0 - j_, "s": -1.0 * j_, "atoms": place(parse("w3_out1"), j_)} for j_ in range(4)]
    chk([p_["k"] for p_ in choose(rw, 2)] == [3, 2] and choose([dict(ra[0], state="✗ 결합이 바뀜"), dict(ra[2], state="✗ 이완 실패", s=-9.0, atoms=None)] + ra[1:2], 4)[0]["k"] == 11, "고르기: 토막이 없으면 점수 차례 그대로 · 버린 구조 (구조가 아예 없는 것도) 는 안 넣는다")
    class Few(Strip):                                     # 잡 넷만 있는 종: 하나로 붙은 A1 · A3 · 이완하다 둘로 바뀐 A2 · 밀어서 다시 이완하니 둘이 된 A4
        def __init__(self): pass
        def start(self, s, x): return sets[1][0]
        def geom(self, s, g, x): return sets[2 if (g, x) in (("opt", "A2"), ("po", "A4")) else 1][0]
        def row(self, s, k, x): return {("fq", "A1"): {"ok": True, "E": -1.0, "G": -5.0}, ("fq", "A2"): {"ok": True, "E": -1.1, "G": -5.1}, ("fq", "A3"): {"ok": True, "E": -1.2, "G": -5.3},
                                        ("fq", "A4"): {"ok": False}, ("pf", "A4"): {"ok": True, "E": -1.4, "G": -5.4}}.get((k, x))
    got = Few().by_teeth({"tags": [{"tag": q, "same_as": None} for q in ("A1", "A2", "A3", "A4", "A5")] + [{"tag": "B1", "same_as": "A1"}]})
    chk(got == {"1": {"이름표": "A3", "E": -1.2, "G": -5.3}, "2": {"이름표": "A4", "E": -1.4, "G": -5.4}} and f"(최저 G) {-0.1 * EV:+.3f} eV" in "\n".join(lines({"종": "x", "답": None, "고른_것": {}, "민_것": {}, "버린_것": {}, "붙은_꼴마다": got})),
        "붙은 꼴마다의 최저: 끝난 구조에서 세고 · 밀어서 다시 이완한 것도 넣고 · 가장 낮은 G 로 · 둘 − 하나")
    # ② 단계별 셈 — 손으로 셈한 수와
    z = {"폭": 0.01, "토막_산소": 0}
    mk = lambda e, g=None, s=None, y=None, r=None: dict(z, **{k: None if x is None else x / EV for k, x in (("물속E", e), ("물속G", g), ("기체E", s), ("혼성E", y), ("반지름E", r))})
    v = {"h2o": mk(-10.0, -9.5, None, -11.0), "zn": mk(0.0, 1.0, 0.0)}
    for n in range(1, 7):
        v[f"w{n}"] = mk(-10.0 * n - 0.5 * n, -9.5 * n - 0.4 * n + 1.0, -8.0 * n - 1.0 * n, -11.0 * n - 0.6 * n, -10.0 * n - 0.7 * n)
    for n in range(0, 6):
        v[f"coo_w{n}"] = mk(-50 - 10.0 * n - 0.3 * n, -48 - 9.5 * n - 0.1 * n, -40 - 8.0 * n - 0.7 * n, -55 - 11.0 * n - 0.2 * n, -51 - 10.0 * n - 0.45 * n)
    v["w5_out1"], v["w4_out2"] = mk(-63.0 + 0.2, -58.4 + 0.15, -54.0 + 0.1, -69.6 + 0.3), mk(-63.0 + 0.5, -58.4 + 0.4, -54 + 0.3)
    v["coo_w4_out1"], v["coo_w3_out2"] = mk(-101.5 + 0.05, -96.0 + 0.02, -83.5 + 0.0, -111.0 + 0.1), mk(-101.5 + 0.4, -96.0 + 0.3)
    v["w5"] = dict(v["w5"], 폭=0.03)
    t = steps(v, -8.0 / EV); near_ = lambda x, y: x is not None and abs(x - y) < 1e-9
    A, B = [r for r in t["먼"] if r["줄"] == "바인더 없음"], [r for r in t["먼"] if r["줄"] == "–COO⁻ 있음"]
    chk([r["물"] for r in A] == [[6, 5], [5, 4], [4, 3], [3, 2], [2, 1], [1, 0]] and [r["물"] for r in B] == [[5, 4], [4, 3], [3, 2], [2, 1], [1, 0]], "표: 바인더 없음 여섯 줄 · 있음 다섯 줄")
    chk(all(near_(r["물속E"], 0.5) and near_(r["기체E"], 1.0) and near_(r["물속G"], 0.4 + 0.1851) for r in A) and near_(A[-1]["누적"]["물속E"], 3.0) and near_(A[-1]["누적"]["기체E"], 6.0), "표: ΔE · ΔG (물 하나마다 +0.185 eV) · 누적이 손셈과 같다")
    chk(all(near_(r["물속E"], 0.3) and near_(r["물속G"], 0.1 + 0.1851) for r in B) and near_(A[0]["혼성E"], 0.6) and near_(B[0]["혼성E"], 0.2) and near_(A[0]["반지름E"], 0.7) and near_(B[4]["반지름E"], 0.45) and A[-1]["혼성E"] is None, "표: –COO⁻ 있는 줄 · 혼성 칸 · 없는 값은 None")
    N = {(r["줄"], r["밖의_물"]): r for r in t["곁"]}
    chk(near_(N["바인더 없음", 1]["물속E"], 0.2) and near_(N["바인더 없음", 2]["물속G"], 0.4) and near_(N["–COO⁻ 있음", 1]["물속G"], 0.02) and N["–COO⁻ 있음", 2]["혼성E"] is None, "둘째 껍질에 남는 식에는 표준 상태 몫을 더하지 않는다")
    D = t["첫_단계의_차 (–COO⁻ 있음 − 없음)"]
    chk(near_(D["먼"]["물속E"], -0.2) and near_(D["먼"]["물속G"], -0.3) and near_(D["곁"]["물속E"], -0.15) and near_(D["먼"]["혼성E"], -0.4) and near_(D["먼"]["반지름E"], -0.25) and t["첫_단계_종의_가장_넓은_훑기_폭"] == 0.03, "첫 단계의 차: 있음 − 없음 · 첫 단계 종의 가장 넓은 훑기 폭")
    x = steps(dict(v, w4=dict(v["w4"], 물속E=v["w4"]["물속E"] + 0.7 / EV), coo_w3=dict(v["coo_w3"], 물속E=v["coo_w3"]["물속E"] - 0.4 / EV)), -8.0 / EV)
    chk(x["첫_단계의_차 (–COO⁻ 있음 − 없음)"] == D and near_(x["먼"][1]["물속E"], 1.2), "첫 단계의 차에는 첫 단계만 들어간다 (둘째 단계의 값이 바뀌어도 그대로다)")
    ve = lambda wide=0.02, near=-0.05, **k: verdict({"먼": {**{x: -0.2 for x in K}, **k}, "곁": {"물속E": near}}, wide)
    chk("더 쉽게" in t["첫_단계의_말"] and "사슬 3" in t["첫_단계의_말"] and "더 쉽게" in ve() and "더 어렵게" in ve(near=0.01, 물속E=0.2, 물속G=0.2, 반지름E=0.2, 혼성E=0.2), "말하기 규칙: 네 값이 다 같은 부호로 문턱을 넘고 곁의 식도 부호가 같으면 방향을 말한다 (사슬 3 확인을 붙여)")
    chk("갈리지 않는다" in ve(물속E=-0.1) and "갈리지 않는다" in ve(물속G=-0.05) and "갈리지 않는다" in ve(물속G=0.2) and "0.30" in ve(wide=0.30), "⛔음성: ΔE 나 ΔG 가 문턱 (0.10 eV · 훑기 폭이 더 넓으면 그 폭) 안이면 말하지 않는다")
    chk("반지름에 따라" in ve(반지름E=-0.09) and "반지름에 따라" in ve(반지름E=0.3) and "범함수에 따라" in ve(혼성E=0.2) and "어디에 두느냐" in ve(near=0.02), "⛔음성: 반지름 · 범함수 · 뗀 물의 자리를 바꿨을 때 뒤집히면 '가르지 못한다'")
    chk("확인 값이 없다 (반지름E)" in ve(반지름E=None) and "확인 값이 없다 (혼성E)" in ve(혼성E=None) and "안 모였다" in ve(물속G=None) and "안 모였다" in ve(wide=None), "⛔음성: 확인 값이나 훑기 폭이 없으면 말하지 않는다")
    x = dict(v, w5=dict(v["w5"], 물속G=None)); y = steps(x, -8.0 / EV)
    chk(y["먼"][0]["물속G"] is None and y["먼"][-6]["물속G"] is not None and [r for r in y["먼"] if r["줄"] == "바인더 없음"][-1]["누적"]["물속G"] is None and [p.split()[-4:] for q in show(y) if "6 → 5" in q for p in q.split("|")] == [["+0.50", "—", "+0.70", "+0.60"], ["+1.00", "+0.50", "—", "+0.70"]], "⛔음성: 값이 하나 없으면 그 칸과 누적은 빈칸이다 (0 으로 채우지 않는다)")
    cod = (6.197 - 298.15 * 0.160990 + 0.00831446 * 298.15 * math.log(1.01325)) / 96.48533      # CODATA 1989: Zn(g) S° 160.990 J/(mol K) · H(298)−H(0) 6.197 kJ/mol · 1 bar → 1 atm
    chk(abs((atom_G(-1.0) + 1.0) * EV - cod) < 2e-4 and abs(cod + 0.4329) < 1e-4, "원자 하나의 자유 에너지: CODATA 의 Zn 기체 엔트로피로 낸 −0.433 eV 와 같다")

    W0 = tempfile.mkdtemp(prefix="zn_strip_t_"); real = Z.LEDGER
    keep = {k: os.environ.get(k) for k in ("PATH", "FAKE_ORCA_PLAN", "FAKE_ORCA_E", "FAKE_ORCA_LOG", "FAKE_ORCA_CYCLES", "ZN_ORCA_TEST_HOST", "LD_LIBRARY_PATH")}
    old = [signal.getsignal(s) for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP)]
    try:
        # ③ 훑기 — 가짜 xtb 로 (zn_search 의 것) · 이름과 꼴이 끝까지 이어지나
        fx = os.path.join(W0, "xtb"); open(fx, "w").write(S.FAKE_XTB.replace("{py}", sys.executable).replace('"%.6f" % (float(r[1]) + 0.5)', 'r[1]')); os.chmod(fx, 0o755)
        D1 = os.path.join(W0, "s1"); before = (S.parse_name, S.n_atoms, S._one, S.MAIN, S.choose)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = search(fx, D1, ["w5_out1"], 2, k=20, top=3) or search(fx, D1, ["coo_w1"], 2, k=60, top=6)
        d = load(os.path.join(D1, "coo_w1", "SEARCH.json"))
        chk(rc == 0 and d["주_꼴"] == "w1o0b" and d["원자수"] == 17 and all(g["꼴"] == "w1o0b" for g in d["고른_것"]) and "두_걸음" in d and "번갈아" in d["토막의_차례"] and (dw := load(os.path.join(D1, "w5_out1", "SEARCH.json")))["주_꼴"] == "w5o1" and "토막의_차례" not in dw, "훑기: 종마다 제 주 꼴로 고르고 · 두 걸음으로 한다")
        tt = {c_: [teeth(read_xyz(os.path.join(D1, "coo_w1", g["file"]))) for g in d["고른_것"] if g["이름표"][0] == c_] for c_ in "AB"}
        chk(all(len(x_) == 6 and sorted(x_) == [1, 1, 1, 2, 2, 2] and x_[0] != x_[1] for x_ in tt.values()), "훑기: 산소 하나 · 둘로 붙은 꼴이 묶음마다 반씩 넘어간다")
        chk((S.parse_name, S.n_atoms, S._one, S.MAIN, S.choose) == before, "훑기가 끝나면 zn_search 의 이름 읽기 · 주 꼴이 제자리로 돌아온다")
        # ④ 세트
        D2, root = os.path.join(W0, "s2"), os.path.join(W0, "set")
        for n in SEARCHED:
            sp, pk = parse(n), []
            for c in "AB":
                for i in (1, 2, 3):
                    at = place(sp, S.seed_of(n, c, i)); pk.append({"tag": f"{c}{i}", "batch": c, "rank": i, "k": i, "state": sp["main"], "atoms": at, "same_as": None})
            if n == "w6":
                pk[3]["same_as"] = "A2"; pk.append(dict(pk[0], tag="A9", state="w5o1", atoms=place(parse("w5_out1"), 7)))
            S.n_atoms, S.MAIN = n_atoms, {**S.MAIN, "ZnL": sp["main"]}; S.write(D2, sp, [], pk, 480, 24, {})
        S.n_atoms, S.MAIN = before[1], before[3]
        SP, seal = build(root, [D2]); by = {s["name"]: s for s in SP}
        chk([s["name"] for s in SP] == ORDER and by["w6"]["extra"] == ["go", "gf", "rz", "hy"] and by["w3"]["extra"] == ["go", "gf", "rz"] and by["coo_w5"]["main"] == "w5o0b" and by["coo_w5"]["받은_값"]["E"] < -2000 and 0.0 < by["coo_w5"]["받은_값"]["폭"] < 0.02 and by["coo_w5"]["받은_값"]["토막_산소"] == 1 and by["h2o"]["받은_값"]["G"] is not None
            and load(os.path.join(root, "FUNNEL.json"))["_설명"].startswith(TITLE + " 의 시작 구조") and [object.__new__(Strip).job(by["w6"], k_, "A1")["stage"] for k_ in ("opt", "go", "rz")] == [STAGE] * 3, "세트: 차례 · 덧잡 · 앞 단계에서 받은 구조와 값 · 단계의 표지")
        chk(not os.path.exists(os.path.join(root, "starts", "w6__A9.xyz")) and not os.path.exists(os.path.join(root, "starts", "w6__B1.xyz")) and len(F.files(root)) == 1 + 3 + 15 * 6 - 1, "세트: 주 꼴만 옮기고 같은 구조는 한 번만")
        chk(refuses(lambda: build(root, [D2]), "이미 봉인") and refuses(lambda: build(os.path.join(W0, "x1"), [D2, D2]), "2 개다") and refuses(lambda: build(os.path.join(W0, "x2"), [D1]), "0 개다"), "⛔음성: 두 번 봉인 · 결과가 둘이거나 없는 종")
        D3 = os.path.join(W0, "s3"); shutil.copytree(D2, D3); f3 = os.path.join(D3, "w5", load(os.path.join(D3, "w5", "SEARCH.json"))["고른_것"][0]["file"]); t3 = open(f3).read(); open(f3, "w").write(t3.replace("1", "2", 1))
        chk(t3.count("1") > 0 and refuses(lambda: build(os.path.join(W0, "x3"), [D3]), "훑기 기록의 지문과 다르다"), "⛔음성: 훑은 뒤 바뀐 구조는 세트에 넣지 않는다")

        def spoil(edit, frag):
            r2 = os.path.join(W0, "bad"); shutil.rmtree(r2, ignore_errors=True); shutil.copytree(root, r2); doc = load(os.path.join(r2, "FUNNEL.json")); edit(r2, {s["name"]: s for s in doc["species"]}, doc); dump(os.path.join(r2, "FUNNEL.json"), doc)
            open(os.path.join(r2, "SHA256SUMS"), "w").writelines(f"{Z.sha(os.path.join(r2, x))}  {x}\n" for x in F.files(r2)); return refuses(lambda: check(r2), frag)
        st = lambda r, n: os.path.join(r, "starts", n + ".xyz")
        chk(spoil(lambda r, s, d_: s["w6"].update(q=1), "전하") and spoil(lambda r, s, d_: s["w6"].update(kind="L"), "갈래") and spoil(lambda r, s, d_: s["w5"].update(mode="reduced"), "고르기") and spoil(lambda r, s, d_: s["w5"].update(extra=["go"]), "덧잡") and spoil(lambda r, s, d_: s["w4"].update(K=120), "시작 120")
            and spoil(lambda r, s, d_: d_["species"].reverse(), "차례") and spoil(lambda r, s, d_: d_["levels"].update(hy="x"), "수준") and spoil(lambda r, s, d_: d_["rule"].update(opt_max=9), "규칙"), "⛔음성: 전하 · 갈래 · 고르기 · 덧잡 · 시작 수 · 차례 · 수준 · 규칙이 다르면 거부")
        chk(spoil(lambda r, s, d_: shutil.copy(st(r, "w5_out1__A1"), st(r, "w6__A1")), "꼴") and spoil(lambda r, s, d_: shutil.copy(st(r, "coo_w4_out1__A1"), st(r, "coo_w5__R1")), "꼴") and spoil(lambda r, s, d_: s["w6"]["tags"].pop(1), "안 쓰는" if False else "이 없다")
            and spoil(lambda r, s, d_: s["w3"].update(tags=[t_ for t_ in s["w3"]["tags"] if t_["batch"] == "A"]), "묶음 B"), "⛔음성: 원자 수가 같아도 꼴이 다르면 · 가리키는 구조가 없으면 · 묶음이 비면 거부")
        open(st(root, "w3__A1"), "a").write(" "); c1 = refuses(lambda: check(root), "바뀌었다"); open(st(root, "w3__A1"), "r+").truncate(os.path.getsize(st(root, "w3__A1")) - 1)
        chk(c1 and check(root)[1] == seal, "⛔음성: 봉인 뒤 한 글자만 바뀌어도 거부 · 되돌리면 통과")
        shutil.copy(st(root, "w3__A1"), st(root, "w3__A8")); c1 = refuses(lambda: check(root), "봉인 목록과 파일이 다르다"); os.remove(st(root, "w3__A8")); os.rename(st(root, "w3__A1"), os.path.join(W0, "a1")); c2 = refuses(lambda: check(root), "봉인 목록과 파일이 다르다"); os.rename(os.path.join(W0, "a1"), st(root, "w3__A1"))
        chk(c1 and c2 and check(root)[1] == seal and spoil(lambda r, s, d_: shutil.copy(st(r, "w3__A1"), st(r, "w3__A8")), "안 쓰는 시작 구조"), "⛔음성: 봉인에 없는 파일이 끼거나 빠지면 · 봉인에는 있는데 안 쓰는 구조가 있으면 거부")
        real_check = F.check; F.check = check
        # ⑤ 가짜 ORCA 로 끝까지
        Z.LEDGER = os.path.join(W0, "ledger.json"); card = {"id": Z.DECISION, "decision_state": "active", "ratification": {"state": "ratified"}, "card_sha256": Z.sha(Z.CARD)}
        led = lambda s: dump(Z.LEDGER, {"decisions": [card, {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": s, "ratification": {"state": "ratified"}, "machine": {"rule": dict(F.RULE)}}]})
        orca = Z.fake_install(os.path.join(W0, "fake")); log = os.path.join(W0, "log")
        os.environ.update(PATH=os.path.join(W0, "fake", "bin") + os.pathsep + os.environ["PATH"], ZN_ORCA_TEST_HOST="cores=10,load=1.0,mem=40000,disk=100", FAKE_ORCA_CYCLES="1", FAKE_ORCA_LOG=log, FAKE_ORCA_E="")
        calls = lambda: [x.split()[0] for x in open(log).read().split("\n")[:-1]] if os.path.exists(log) else []

        def go(work, names, plan_="", **k):
            os.environ["FAKE_ORCA_PLAN"], b_ = plan_, io.StringIO()
            with contextlib.redirect_stdout(b_):
                try:
                    r_ = F.Funnel(root, work, orca, **k)
                    try:
                        rc_ = r_.go(names)
                    finally:
                        r_.unlock()
                except Refuse as e_:
                    rc_, _ = 2, print(e_)
            return rc_, b_.getvalue()
        W1 = os.path.join(W0, "w1")
        led("proposed"); chk(go(W1, ["h2o"])[0] == 2 and not calls(), "⛔음성: 개정 1 이 비준돼 있지 않으면 시작하지 않는다"); led("active")
        rc, o = go(W1, ["h2o", "coo_w5", "zn", "w1"]); c = calls(); inp = lambda n: open(os.path.join(W1, n, n + ".inp")).read()
        chk(rc == 0 and c[:5] == ["h2o__R1_hy", "coo_w5__R1_rz", "coo_w5__R1_hy", "coo_w5__R1_go", "coo_w5__R1_gf"] and c[-3:] == ["zn__R1_ws", "zn__R1_gs", "zn__R1_rz"] and len(c) == len(set(c)), "끝까지: 받은 종은 덧잡만 · 차례대로 · 같은 잡을 두 번 안 한다")
        chk("! r2SCAN-3c TightSCF SMD(WATER)\n%geom MaxIter 200 end\n%cpcm radius[30] 1.39 end\n* xyz 1 1\n" in re.sub(r"%(pal|maxcore)[^\n]*\n", "", inp("coo_w5__R1_rz")) and "%cpcm" not in inp("coo_w5__R1_hy") + inp("zn__R1_ws"), "입력: Zn 반지름을 바꾸는 줄은 그 잡에만 있다")
        chk("! wB97X-D4 def2-TZVPP TightSCF SMD(WATER)\n" in inp("h2o__R1_hy") and "! r2SCAN-3c TightSCF TightOpt\n" in inp("coo_w5__R1_go") and "! r2SCAN-3c TightSCF Freq\n" in inp("coo_w5__R1_gf") and "* xyz 1 1\n" in inp("coo_w5__R1_go")
            and "! r2SCAN-3c TightSCF SMD(WATER)\n" in inp("zn__R1_ws") and "! r2SCAN-3c TightSCF\n" in inp("zn__R1_gs") and "* xyz 2 1\n" in inp("zn__R1_gs"), "입력: 기체 잡에는 용매가 없고 · 혼성은 물속 · 전하가 맞다")
        w = [x for x in c if x.startswith("w1__")]; ans = w[-1].split("__")[1].split("_")[0]
        chk(w[-3:] == [f"w1__{ans}_go", f"w1__{ans}_gf", f"w1__{ans}_rz"] and sum(x.endswith("_sp") for x in w) == 6 and "기체 이완: 됐다" in o and "기체 진동: 됐다" in o, "훑은 종: 물속 차례가 다 끝난 뒤 답 하나에만 기체 잡을 붙인다")
        g0, g1 = (read_xyz(os.path.join(W1, f"w1__{ans}_{k_}", f"w1__{ans}_{k_}_start.xyz")) for k_ in ("go", "gf"))
        e0, e1 = (read_xyz(os.path.join(W1, f"w1__{ans}_{k_}", f"w1__{ans}_{k_}_final.xyz")) for k_ in ("opt", "go"))
        same_ = lambda p_, q_: max(dist(x_[1], y_[1]) for x_, y_ in zip(p_, q_)) < 2e-6
        chk(same_(g0, e0) and same_(g1, e1), "기체 이완은 고른 구조에서 · 기체 진동은 기체에서 이완한 구조에서 시작한다")
        s_ = status(root, W1); chk("4 단계 (물을 하나씩 떼기)" in s_ and "종       4/4 끝" in s_ and "덧잡     기체 이완 2 · 기체 진동 2 · Zn 반지름 1.39 Å 3 · 혼성 단일점 2 · 물속 단일점 1 · 기체 단일점 1" in s_ and "줄여도 된다" not in s_ + o and "두 고르기의 최저 차" in o and "[끝] h2o   앞 단계의 구조를 받아" in s_ and "물 하나씩 떼는 에너지" in s_, "감시 화면: 종 · 덧잡의 수 · 이 단계의 말")
        n0 = len(calls()); rc, _ = go(W1, ["h2o", "coo_w5", "zn", "w1"]); chk(rc == 0 and len(calls()) == n0, "다시 붙이면 끝난 잡은 다시 안 돈다")
        W2 = os.path.join(W0, "w2"); rc, o = go(W2, ["h2o", "coo_w5"], plan_="h2o__R1_hy=syntax,coo_w5__R1_hy=syntax")
        chk(rc == 0 and "혼성 단일점 · ⛔ 못 냄: 입력 문법" in o and "coo_w5__R1_gf" in calls()[n0:], "혼성 낱말을 ORCA 가 안 받으면 그 칸만 비우고 나머지를 잇는다")
        Wa, Wb = os.path.join(W0, "wa"), os.path.join(W0, "wb")
        rc, o = go(Wa, ["coo_w5"], plan_="coo_w5__R1_rz=noradius"); rb, ob = go(Wb, ["coo_w5"], plan_="coo_w5__R1_rz=syntax")
        chk(rc == rb == 0 and "Zn 반지름 1.39 Å · ⛔ 못 냄: 연속 용매의 Zn 반지름이 2.1 Å 다" in o and "못 냄: 입력 문법" in ob and values(F.read(root, [Wa])[0])["coo_w5"]["반지름E"] is None, "⛔음성: 반지름 낱말을 모른 척하거나 안 받으면 그 칸이 빈다 (옛 반지름의 값을 새 것으로 적지 않는다)"); n1 = len(calls())
        W3 = os.path.join(W0, "w3"); rc, o = go(W3, ["coo_w5"], plan_="coo_w5__R1_go=syntax"); chk(rc == 4 and len(calls()) == n1 + 3, "⛔음성: 주 잡의 낱말이 틀리면 멈춘다 (빈칸으로 넘기지 않는다)")
        Wm = os.path.join(W0, "wm"); rc, o = go(Wm, ["coo_w5"], plan_="coo_w5__R1_rz=mpi"); chk(rc == 4 and "MPI" in o, "⛔음성: 확인 잡이라도 기계 쪽 까닭이면 멈춘다"); n1 = len(calls()) - 1
        W4 = os.path.join(W0, "w4"); rc, o = go(W4, ["coo_w5"], plan_="coo_w5__R1_go=outlast"); c4 = calls()[n1 + 1:]
        chk(rc == 0 and "기체에서 꼴이 바뀐다 (w4o1b)" in o and c4 == ["coo_w5__R1_rz", "coo_w5__R1_hy", "coo_w5__R1_go"], "⛔음성: 기체에서 물이 떨어져 나가면 기체 칸에 안 쓰고 진동도 안 낸다")
        W5 = os.path.join(W0, "w5"); rc, o = go(W5, ["coo_w5"], plan_="coo_w5__R1_go=nudge,coo_w5__R1_gf=imag"); chk(rc == 0 and "허수 모드" in o and "값 옆에 적는다" in o, "기체 구조에 허수 모드가 남으면 멈추지 않고 적어 둔다")
        q0, q1, q2 = (read_xyz(os.path.join(W5, f"coo_w5__R1_{x_}.xyz")) for x_ in ("go/coo_w5__R1_go_start", "go/coo_w5__R1_go_final", "gf/coo_w5__R1_gf_start"))
        chk(same_(q2, q1) and not same_(q1, q0), "기체 이완이 구조를 옮기면 기체 진동은 옮긴 뒤의 구조에서 시작한다")
        first = f"w1__{ans}"; n2 = len(calls()); W6 = os.path.join(W0, "w6"); rc, o = go(W6, ["w1"], plan_=f"{first}_fq=imag"); c6 = calls()[n2:]
        if f"{first}_pf" in c6 and f"{first}_go" in c6:
            p0, p1 = read_xyz(os.path.join(W6, first + "_po", first + "_po_final.xyz")), read_xyz(os.path.join(W6, first + "_go", first + "_go_start.xyz")); good = same_(p0, p1) and not same_(p1, e0)
        else:
            good = False
        chk(rc == 0 and good, "허수 모드로 밀어 다시 이완한 종은 민 뒤의 구조에서 기체 잡을 시작한다")
        def by_hand(W_):                                 # 도구의 셈과 따로 — 끝난 진동마다 구조에서 붙은 산소를 세고 꼴마다 가장 낮은 G
            low = {}
            for x_ in sorted(os.listdir(W_)):
                o_ = {"_fq": "_opt", "_pf": "_po"}.get(x_[-3:])
                if o_ and load(os.path.join(W_, x_, "receipt.json"))["state"] == "done":
                    at_ = read_xyz(os.path.join(W_, x_[:-3] + o_, x_[:-3] + o_ + "_final.xyz")); zp = next(p_ for e_, p_ in at_ if e_ == "Zn")
                    n_ = sum(dist(p_, zp) < 2.6 for (e_, p_) in at_ if e_ == "O" and any(e2 == "C" and dist(p_, p2) < 1.5 for e2, p2 in at_)); g_ = load(os.path.join(W_, x_, "receipt.json"))["summary"]["G"]
                    low[n_] = min((g_, x_), low.get(n_, (9e9, "")))
            return low
        say_ = lambda low: f"산소 둘로 붙은 것 − 하나로 붙은 것 (최저 G) {(low[2][0] - low[1][0]) * EV:+.3f} eV"
        W7 = os.path.join(W0, "w7"); rc, o = go(W7, ["coo_w1"]); low = by_hand(W7)
        chk(rc == 0 and set(low) == {1, 2} and say_(low) in o and "산소 둘로" not in go(W1, ["w1"])[1], "토막이 붙은 종: 산소 둘로 붙은 것과 하나로 붙은 것의 차를 함께 적는다 (손으로 센 것과 같다)")
        W8 = os.path.join(W0, "w8"); rc, o8 = go(W8, ["coo_w1"], plan_=f"{low[2][1]}=imag"); l8 = by_hand(W8)
        chk(rc == 0 and low[2][1][:-3] + "_pf" in os.listdir(W8) and say_(l8) in o8, "허수 모드로 밀어 다시 이완한 것도 그 뒤의 구조와 값으로 센다")
        chk("산소 1 로 붙은 것만 남았다" in "\n".join(lines({"종": "x", "답": None, "고른_것": {}, "민_것": {}, "버린_것": {}, "붙은_꼴마다": {"1": {"G": -1.0}}})), "한 꼴만 남으면 차를 지어내지 않고 그렇다고 적는다")
        recs, sl = F.read(root, [W1]); V = values(recs)
        chk(sl == seal and V["coo_w5"]["기체E"] is not None and V["coo_w5"]["물속E"] == by["coo_w5"]["받은_값"]["E"] and V["zn"]["물속G"] is not None and V["coo_w5"]["폭"] == by["coo_w5"]["받은_값"]["폭"] and V["coo_w5"]["토막_산소"] == 1 and V["zn"]["반지름E"] is not None and V["w1"]["토막_산소"] == 0 and V["w6"]["물속E"] is None, "판독: 받은 값 · 덧잡 값 · 안 돈 종은 빈칸")
        chk(values(F.read(root, [W4])[0])["coo_w5"]["기체E"] is None, "⛔음성: 기체에서 꼴이 바뀐 것은 기체 칸이 빈다")
        F.check = real_check
    finally:
        Z.LEDGER = real
        for k_, v_ in keep.items():
            os.environ.pop(k_, None) if v_ is None else os.environ.__setitem__(k_, v_)
        for s, hd in zip((signal.SIGTERM, signal.SIGINT, signal.SIGHUP), old):
            signal.signal(s, hd)
        shutil.rmtree(W0, ignore_errors=True)
    print(f"  zn_strip selftest: ⭕ {ok} · ⛔ {bad_}")
    return 1 if bad_ else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "search", "build", "check", "run", "status", "read"]); ap.add_argument("set", nargs="?")
    ap.add_argument("--search", nargs="+", default=[]); ap.add_argument("--species", nargs="+", default=[]); ap.add_argument("--xtb"); ap.add_argument("--out"); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--work", nargs="+", default=[]); ap.add_argument("--orca", default=""); ap.add_argument("--np_cap", type=int, default=12); ap.add_argument("--min_np", type=int, default=4)
    ap.add_argument("--retry", action="store_true"); ap.add_argument("--approved", action="store_true"); ap.add_argument("--width", type=int, default=150); ap.add_argument("--json")
    a = ap.parse_args()
    if a.cmd == "list":
        for n in ORDER:
            g = GIVEN.get(n); sp = None if g else parse(n)
            print(f"  {n:<12s} 전하 {(g or sp)['q']:+d}" + (" · 앞 단계에서 받는다" if g and n != "zn" else "" if g else f" · 원자 {n_atoms(sp)} · 꼴 {sp['main']}"))
        return 0
    if a.cmd == "search":
        if not a.xtb or not a.xtb.startswith("/") or not a.out:
            ap.error("search 는 --xtb (절대경로) 와 --out 이 있어야 한다")
        return search(a.xtb, os.path.abspath(a.out), a.species or SEARCHED, a.jobs)
    if not a.set:
        ap.error("세트 폴더가 있어야 한다")
    root = os.path.abspath(a.set)
    try:
        if a.cmd == "build":
            sp, h = build(root, a.search); print(f"세트를 지었다 · 종 {len(sp)} · 시작 구조 {sum(not t['same_as'] for s in sp for t in s['tags'])} · 봉인 {h}"); return 0
        if a.cmd == "check":
            sp, h = check(root); print(f"세트 확인 · 종 {len(sp)} · 봉인 {h[:16]}" + (f" · 비준 {F.approved()}" if a.approved else "")); return 0
        if len(a.work) < 1:
            ap.error("--work 가 있어야 한다")
        if a.cmd == "status":
            print(status(root, os.path.abspath(a.work[0]), a.width)); return 0
        if a.cmd == "read":
            recs, h = F.read(root, [os.path.abspath(w) for w in a.work]); print("\n".join(x for r in recs for x in (lines(r) if not r["남은_잡"] else [f"── {r['종']} · 아직 (다음 {r['남은_잡'][0]})"])))
            gas = load(os.path.join(REPO, RAW0, "h2o_r2_gas", "receipt.json"))["summary"]["E"]; t = steps(values(recs), gas); print("\n".join(show(t)))
            if a.json:
                open(a.json, "w", encoding="utf-8").write(json.dumps({"세트": os.path.basename(root), "봉인": h, "종": recs, "표": t}, ensure_ascii=False, indent=1) + "\n")
            return 0
        r = Strip(root, os.path.abspath(a.work[0]), a.orca, cap=a.np_cap, retry=a.retry, min_np=a.min_np)
        try:
            return r.go(a.species)
        finally:
            r.unlock()
    except Refuse as x:
        print(f"⛔ {x}"); return 2


if __name__ == "__main__":
    sys.exit(main())
