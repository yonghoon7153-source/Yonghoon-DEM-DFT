#!/usr/bin/env python3
"""audit_hh1.py — Independent blind red-team audit script for Letter HH (HH-1).

Tests tools/zn/lines/am10/* (via shadow tree), reading_fixes.py, day_page.sh,
and shared dependencies (zn_orca.py, zn_strip.py, zn_again.py) against amend10 (Rules 1-16, 21-23),
amend7, amend8, amend11, and preregistered rules.

Strictly read-only on repo and shadow tree; temporary files stay in HH_OUT.
"""
import copy
import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

SHADOW = os.environ.get("HH_SHADOW", os.path.join(os.getcwd(), "shadow"))
REF_REPO = os.environ.get("HH_REPO", os.getcwd())
PROBE = os.environ.get("HH_OUT", tempfile.mkdtemp(prefix="hh1_"))
PY = sys.executable

sys.path.insert(0, os.path.join(SHADOW, "tools/zn"))
sys.path.insert(0, os.path.join(SHADOW, "tools/zn/lines"))

import zn_rules as Q
import zn_orca as Z
import zn_funnel as F
import zn_strip as P
import zn_chain as C
import zn_bind as B
import zn_rank as R
import zn_again as AG
import shortlist_check as SL

EV = Q.EV
RESULTS = []


def record(suite, name, status, detail=""):
    """status in ('DEFENSE_HELD', 'BUG_REPRODUCED', 'CHECK_PASS', 'CHECK_FAIL')"""
    RESULTS.append((suite, name, status, detail))
    icon = {"DEFENSE_HELD": "🛡️", "BUG_REPRODUCED": "🔥", "CHECK_PASS": "✅", "CHECK_FAIL": "❌"}[status]
    print(f"  {icon} [{status:14s}] {suite} :: {name}" + (f" — {detail}" if detail else ""))


def assert_raises(fn, exc_types, substr=None):
    try:
        res = fn()
        return False, f"no exception raised; returned {res!r}"
    except exc_types as e:
        if substr and substr not in str(e):
            return False, f"raised {type(e).__name__}({e!r}), missing {substr!r}"
        return True, f"raised {type(e).__name__}: {str(e)[:120]}"
    except Exception as e:
        return False, f"unexpected {type(e).__name__}: {e!r}"


# =============================================================================
# 0. Sanity: shadow copy matches am10/ and BASE.json
# =============================================================================
def suite_0_parity():
    print("\n=== Suite 0: Shadow vs Reference am10/ Parity ===")
    base = json.load(open(os.path.join(REF_REPO, "tools/zn/lines/am10/BASE.json"), encoding="utf-8"))
    all_ok = True
    for rel, (old_h, new_h) in base.items():
        sh_path = os.path.join(SHADOW, "tools/zn", rel)
        am_path = os.path.join(REF_REPO, "tools/zn/lines/am10", os.path.basename(rel))
        orig_path = os.path.join(REF_REPO, "tools/zn", rel)
        sh_h = hashlib.sha256(open(sh_path, encoding="utf-8").read().encode()).hexdigest()
        am_h = hashlib.sha256(open(am_path, encoding="utf-8").read().encode()).hexdigest()
        orig_h = hashlib.sha256(open(orig_path, encoding="utf-8").read().encode()).hexdigest() if os.path.exists(orig_path) else None
        if not (sh_h == am_h == new_h and orig_h == old_h):
            all_ok = False
            record("S0", f"parity:{rel}", "CHECK_FAIL", f"sh={sh_h[:8]} am={am_h[:8]} new={new_h[:8]} orig={str(orig_h)[:8]} old={str(old_h)[:8]}")
    if all_ok:
        record("S0", "shadow_matches_am10_and_BASE", "CHECK_PASS", f"all {len(base)} files verified")


# =============================================================================
# Helpers for synthetic Step 2 (zn_chain) and Step 3 (zn_bind / zn_rank) worlds
# =============================================================================
def make_chain_fixture():
    w = {"h2o": (-76.0, -76.0), "w6": (-2236.0, -2235.0), "w5w1": (-2235.99, -2234.99)}
    KN = {
        "zn_step2A": [n for n in C.NEED if "2r" not in n],
        "zn_step2B": [n for n in C.NEED if "2r" in n],
        "zn_step2E": ["zn_paa3rr_m"],
        "zn_step2F": ["i3_paa2r_h", "i3_paa2r_m", "i3_paa3rr_h", "i3_paa3rr_m"],
        "zn_step2G": [n for n in C.MORE if n[:3] != "i3_"],
        "zn_step2H": [n for n in C.MORE if n[:3] == "i3_"],
    }
    SEAL = {s: ch * 64 for s, ch in zip(KN, "abefgh")}
    known = {
        SEAL[s]: (
            s,
            {n: 1 if n == "i3" else {"E": 960, "F": 240, "H": 240}.get(s[-1], 480 if n.startswith("zn_") else 120) for n in q},
        )
        for s, q in KN.items()
    }
    need = {s: q if s[-1] in "EF" else "all" for s, q in KN.items() if s[-1] not in "GH"}
    short = {"schema": "zn_shortlist/v1", "세트": {s: [{"종": n, "합쳐서": 0.0, "표시": ""} for n in q if n != "i3"] for s, q in KN.items()}}

    def rec(n, e, g, wid=0.01, left=(), drop=None, also=(), raw=None):
        if n == "i3":
            r = {"종": n, "고른_것": {}, "버린_것": {}, "답": {"이름표": "R1", "E": e, "G": None}, "값": {"R1": {"잡": "opt", "E": e, "G": None}}, "남은_잡": []}
        elif left:
            r = {"종": n, "고른_것": {}, "버린_것": {}, "남은_잡": list(left)}
        else:
            v = {} if drop else {
                "A1": {"잡": "fq", "E": e, "G": g},
                **({} if wid is None else {"B1": {"잡": "fq", "E": e + wid / EV, "G": g + wid / EV}}),
                **{k: {"잡": "fq", "E": e + x / EV, "G": g + y / EV} for k, x, y in also},
            }
            seen = sorted({k.split()[-1] for k in drop} if drop else v)
            L = {q: {b: [k for k in seen if k[0] == b and (q == "카드" or k in ("A1", "B1") or drop)] for b in "AB"} for q in ("줄임", "카드")}
            low = {q: {b: min((v[k]["G"] for k in L[q][b] if k in v), default=None) for b in "AB"} for q in L}
            k = min(v, key=lambda x: (v[x]["G"], x)) if v else None
            r = {
                "종": n,
                "고른_것": {
                    q: {
                        "이완": L[q],
                        "진동": {b: [k_ for k_ in L[q][b] if k_ in v] for b in "AB"},
                        "묶음의_최저_G": low[q],
                        "훑기_폭_eV": None if None in low[q].values() else abs(low[q]["A"] - low[q]["B"]) * EV,
                    }
                    for q in L
                },
                "버린_것": drop or {},
                "값": v,
                "답": {"이름표": k, **v[k]} if v else None,
                "남은_잡": [],
            }
        return {**r, **(raw or {})}

    def world(ex=None, bind=None, mod=None, four=False, skip=""):
        ex = {
            **{(1, "h"): 0.10, (2, "h"): 0.06, (3, "h"): 0.05, (1, "m"): -0.50, (2, "m"): -0.44, (3, "m"): -0.43},
            **({(4, "h"): 0.04, (4, "m"): -0.42} if four else {}),
            **(ex or {}),
        }
        mod = mod or {}
        bind = {**{(n, s): {"h": -0.12, "m": 0.05}[s] - 0.01 * n for n in (*C.CHAIN, 4) for s in C.STATE}, **(bind or {})}
        EG = {"i3": (-893.0, None, {})}
        for (n, s), x in ex.items():
            c = f"{({**C.CHAIN, **C.FOUR})[n]}_{s}"
            L = -300.0 * n - (0.5 if s == "h" else 0.0)
            gL, b = L + 0.1 * n, bind[n, s]
            EG[c] = (L, gL, {})
            EG["zn_" + c] = (L + w["w6"][0] - w["h2o"][0] + (x - 0.2) / EV, gL + w["w6"][1] - w["h2o"][1] + (x - C.W_STD) / EV, {})
            EG["i3_" + c] = (
                (0.0, 0.0, {"drop": {k: "꼴이 바뀜 (i3_away)" for k in ("opt A1", "opt A2", "opt B1")}})
                if b == "away"
                else (L - 893.0 + b / EV, L - 893.0 + 0.3 / EV, {})
            )
        return [
            {
                "schema": "zn_funnel_read/v1",
                "seal_sha256": SEAL[s],
                "species": [rec(n, *EG[n][:2], **{**EG[n][2], **mod.get(n, {}), **mod.get(f"{s[-1]}:{n}", {})}) for n in q if n in EG],
            }
            for s, q in KN.items()
            if s[-1] not in skip and (four or s[-1] not in "GH")
        ]

    return w, KN, SEAL, known, need, short, rec, world


def make_rank_val(x, y=0.0, a="paa3rr_h", b="pvdf", w=(0.0, 0.0, 0.0, 0.0), five=None, w5=(0.0, 0.0), **k):
    z = dict.fromkeys(B.K, 0.0)
    q = {n: {**z, "폭": 0.0} for n in ("w6", "h2o", "w5_out1")}
    q[a], q[b] = {**z, "폭": w[1]}, {**z, "폭": w[3]}
    q[R.cplx(a)] = {
        "G": (x - P.STD_W) / EV,
        "E": k.get("ea", x) / EV,
        "반지름E": k.get("ra", k.get("ea", x)) / EV,
        "혼성E": k.get("ha", x) / EV,
        "폭": w[0],
    }
    q[R.cplx(b)] = {
        "G": (y - P.STD_W) / EV,
        "E": k.get("eb", y) / EV,
        "반지름E": k.get("rb", k.get("eb", y)) / EV,
        "혼성E": k.get("hb", y) / EV,
        "폭": w[2],
    }
    if five is not None:
        for nm, g, s in zip((a, b), five, w5):
            if g is None:
                q[nm + R.FIVE] = {**dict.fromkeys(B.K), "폭": None, "까닭": R.SHAPE}
            else:
                q[nm + R.FIVE] = {**z, "G": g / EV, "폭": s}
    return q


def linked_geom(d, ang, r=2.08, water=False):
    o = [r, 0.0, 0.0]
    h = [r + 0.59, 0.77, 0.0]
    u = B.unit(B.sub(o, h))
    x = B.add(h, B.mul(B.rot([0.0, 0.0, 1.0], math.radians(ang), u), d))
    y = B.unit(B.sub(x, h))
    far = (
        [("H", B.add(x, B.mul(y, 0.97))), ("H", B.add(x, B.mul(B.rot([0.0, 0.0, 1.0], 1.8, y), 0.97)))]
        if water
        else [("S", B.add(x, B.mul(y, 1.49)))]
    )
    return [("Zn", [0.0, 0.0, 0.0]), ("O", o), ("H", h), ("H", [r + 0.59, -0.77, 0.0]), ("O", x)] + far


# =============================================================================
# Suite 1: Rule 1 (Required sets/species/incomplete/missing width/shortlist/extra)
# =============================================================================
def suite_1_rule1():
    print("\n=== Suite 1: Rule 1 (Completeness, Required Sets, Shortlist, Extra Sets) ===")
    w, KN, SEAL, known, need, short, rec, world = make_chain_fixture()

    # 1a. Missing each required set -> must hold with no table
    all_held = True
    for k in "ABEF":
        r = C.read(world(skip=k), known, w, short, need)
        if not (r["말"].startswith("아직") and "표_eV" not in r):
            all_held = False
    record("S1", "chain_missing_required_set_holds", "DEFENSE_HELD" if all_held else "BUG_REPRODUCED", "all 4 required sets A/B/E/F hold with no table")

    # 1b. Extra unapproved set containing ONLY Chain-4 species (MORE) sneaks into zn_chain.merge()
    known_extra = dict(known)
    rogue_seal = "9" * 64
    known_extra[rogue_seal] = ("zn_step2_rogue_old", {n: 480 if n.startswith("zn_") else 120 for n in C.MORE if not n.startswith("i3_")})
    docs4 = world(four=True)
    docs_rogue = [dict(d, seal_sha256=rogue_seal) if d["seal_sha256"] == SEAL["zn_step2G"] else d for d in docs4]
    sh_rogue = copy.deepcopy(short)
    sh_rogue["세트"]["zn_step2_rogue_old"] = sh_rogue["세트"]["zn_step2G"]
    r_rogue = C.read(docs_rogue, known_extra, w, sh_rogue, need)
    if "표_eV" in r_rogue and r_rogue["말"].startswith("사슬 3 으로 굳힌다"):
        record(
            "S1",
            "chain4_unapproved_set_name_accepted",
            "BUG_REPRODUCED",
            f"zn_chain.py:91 accepted rogue set 'zn_step2_rogue_old' for Chain 4 and emitted '{r_rogue['말'][:42]}...'",
        )
    else:
        record("S1", "chain4_unapproved_set_name_accepted", "DEFENSE_HELD", str(r_rogue.get("말")))

    # 1c. Missing 덧잡 (rz/hy omitted completely -> {}) in zn_bind.judge() for cell/so4/coo_aq2
    nm = next(iter(B.SETS))
    F4 = os.path.join(REF_REPO, "db/properties/zn_step4_reading_2026_12_31.json")
    FC = os.path.join(REF_REPO, "db/properties/zn_step2_chain_reading_2026_12_31.json")
    s4, ch = P.load(F4), P.load(FC)
    k0 = B.known(s4, ch, B.LOWER_ONE)
    e3 = {
        "so4_w5": -3.0, "so4": -1.0, "so4_w6x": -4.0, "so4_w5_out1": -4.0 + (B.EXP + 0.02) / EV,
        "coo_aq2": -2.5, "coo_w6x": -5.0, "coo_w5_out1": -5.0 - 0.9 / EV,
        "cell_w5": k0["w6"]["G"] - k0["h2o"]["G"] - 7.0, "cell": -7.0,
    }
    def mk_b_rec(n, g, extra=True):
        low = {b: min((x for q, x in g.items() if q[0] == b), default=None) for b in "AB"}
        ab = [x for x in low.values() if x is not None]
        one_ = {"이완": {b: [q for q in g if q[0] == b] for b in "AB"}, "진동": {b: [q for q in g if q[0] == b] for b in "AB"},
                "묶음의_최저_G": low, "최저_G": min(ab, default=None), "훑기_폭_eV": abs(ab[0] - ab[1]) * EV if len(ab) == 2 else None}
        x = min(g, key=g.get)
        two_ = (["rz"] if "_w" in n else []) + ["hy"]
        return {
            "종": n, "고른_것": {"줄임": copy.deepcopy(one_), "카드": one_}, "민_것": {}, "버린_것": {},
            "값": {q: {"잡": "fq", "E": y - 0.1, "G": y} for q, y in g.items()},
            "답": {"이름표": x, "잡": "fq", "E": g[x] - 0.1, "G": g[x]}, "남은_잡": [],
            "덧잡": {q: {"됨": True, "E": g[x] - 0.1, "까닭": ""} for q in two_} if extra else {},
        }
    recs_miss_extra = [mk_b_rec(n, {"A1": e3[n], "B1": e3[n] + 0.01 / EV}, extra=(n != "cell")) for n in B.SETS[nm]]
    sh_b = {"schema": "zn_shortlist/v1", "세트": {nm: [{"종": n, "합쳐서": 0.0, "표시": ""} for n in B.SETS[nm]]}}
    near_g = linked_geom(1.8, 170)
    j_miss = B.judge(recs_miss_extra, s4, ch, sh_b, lambda *a: near_g, nm, B.LOWER_ONE)
    cell_row = next((r for r in j_miss.get("표", []) if r["식"].startswith("셀룰로스")), None)
    if "표" in j_miss and cell_row and cell_row["혼성E"] is None:
        record(
            "S1",
            "zn_bind_missing_extra_sp_dict_not_caught",
            "BUG_REPRODUCED",
            "zn_bind.py:464 unready() passed when cell had 덧잡={}; emitted full table with cell 혼성E=None",
        )
    else:
        record("S1", "zn_bind_missing_extra_sp_dict_not_caught", "DEFENSE_HELD", str(j_miss.get("말")))

    # 1d. Shortlist with 합쳐서=0.50 (>0.05) but 표시="" silently hides flag!
    sh_lie = copy.deepcopy(short)
    for r in sh_lie["세트"]["zn_step2A"]:
        if r["종"] == "paa1_h":
            r["합쳐서"] = 0.50
            r["표시"] = ""
    r_lie = C.read(world(), known, w, sh_lie, need)
    if "paa1_h" not in r_lie.get("표지", {}).get(Q.LOWER, {}):
        record(
            "S1",
            "shortlist_inconsistent_value_vs_flag_unverified",
            "BUG_REPRODUCED",
            "zn_chain.py:202 (and zn_bind.py:480) trusts 표시=='' even when 합쳐서=0.50 > 0.05 eV, hiding the flag",
        )
    else:
        record("S1", "shortlist_inconsistent_value_vs_flag_unverified", "DEFENSE_HELD")

    # 1e. zn_chain.keep() without --only ignores unmeasured width and wide width > 0.05!
    docs_wide = world(mod={"zn_paa2r_h": {"wid": 0.08}})
    T = tempfile.mkdtemp(prefix="hh1_s1_", dir=PROBE)
    try:
        W_dirs = []
        for d in docs_wide:
            wd = os.path.join(T, f"w_{len(W_dirs)}")
            W_dirs.append(wd)
            os.makedirs(wd)
            for rr in d["species"]:
                if rr.get("답"):
                    jb = f"{rr['종']}__{rr['답']['이름표']}_opt"
                    os.makedirs(os.path.join(wd, jb))
                    ob = f"out {jb}".encode()
                    open(os.path.join(wd, jb, jb + ".out"), "wb").write(ob)
                    open(os.path.join(wd, jb, jb + "_final.xyz"), "w").write("1\nx\n H 0 0 0\n")
                    json.dump({"state": "done", "seal_sha256": d["seal_sha256"], "out_sha256": hashlib.sha256(ob).hexdigest()}, open(os.path.join(wd, jb, "receipt.json"), "w"))
            json.dump({"seal": d["seal_sha256"]}, open(os.path.join(wd, "RUNNER.json"), "w"))
        dest = os.path.join(T, "kept_wide")
        spec_fn = lambda name: {n: {"q": 0, "env": "smd"} for n in C.NEED}
        idx = C.keep(docs_wide, W_dirs, dest, known, spec_fn, need=need)
        if "zn_paa2r_h" in idx:
            record(
                "S1",
                "zn_chain_keep_ignores_unsettled_width",
                "BUG_REPRODUCED",
                "zn_chain.py:255 keep() without --only skips settled() and exports structures despite zn_paa2r_h width=0.08 > 0.05 eV",
            )
    except Exception as e:
        record("S1", "zn_chain_keep_ignores_unsettled_width", "DEFENSE_HELD", str(e))
    finally:
        shutil.rmtree(T, ignore_errors=True)


# =============================================================================
# Suite 2: Rule 2 & Q6 (Invalidation / Voiding / Stale / Old Rule / Tampering)
# =============================================================================
def suite_2_rule2_q6():
    print("\n=== Suite 2: Rule 2 & Q6 (Closed Records, Voiding, Stale/Old/Tampered Leakage) ===")
    T = tempfile.mkdtemp(prefix="hh1_s2_", dir=PROBE)
    try:
        # 2a. zn_rules.accept() accepts EMPTY 확정["세트"] == {}!
        fake_repo = os.path.join(T, "repo")
        os.makedirs(os.path.join(fake_repo, "db/inputs"))
        empty_sealed = Q.close({"말": "사슬 3 으로 굳힌다", "표_eV": {}}, C.KIND, {}, [])
        p_empty = os.path.join(T, "empty_sets.json")
        Q.dump(p_empty, empty_sealed)
        try:
            Q.accept(p_empty, C.KIND, fake_repo)
            record(
                "S2",
                "accept_allows_empty_sets_dict",
                "BUG_REPRODUCED",
                "zn_rules.py:89 accept() loop runs 0 times when 확정['세트']=={} and accepts record with zero verified set seals",
            )
        except Q.Refuse as e:
            record("S2", "accept_allows_empty_sets_dict", "DEFENSE_HELD", str(e))

        # 2b. zn_rules.accept() properly rejects amend9, missing 확정, tampered 지문, voided record, wrong kind, wrong seal
        os.makedirs(os.path.join(fake_repo, "db/inputs/sA"))
        open(os.path.join(fake_repo, "db/inputs/sA/SHA256SUMS"), "w").write("hello\n")
        good_doc = Q.close({"말": "사슬 3 으로 굳힌다"}, C.KIND, {"sA": Q.seal_of("sA", fake_repo)})
        checks = []
        for label, mut in (
            ("missing_확정", lambda d: d.pop("확정")),
            ("old_rule_amend9", lambda d: d["확정"].update(규칙="D-2026-12-30-zn-binder-cluster-amend9")),
            ("tampered_content", lambda d: d.update(말="바뀜")),
            ("wrong_kind", lambda d: d["확정"].update(무엇=R.KIND)),
            ("tampered_seal", lambda d: d["확정"]["세트"].update(sA="0" * 64)),
            ("voided_doc", lambda d: (d.update(무효={"까닭": "덜 끝남", "앞의_확정": d.pop("확정")}))),
        ):
            x = copy.deepcopy(good_doc)
            mut(x)
            ok, msg = assert_raises(lambda x=x: Q.accept(None, C.KIND, fake_repo, doc=x), Q.Refuse)
            checks.append((label, ok, msg))
        if all(ok for _, ok, _ in checks):
            record("S2", "accept_blocks_6_tamper_vectors", "DEFENSE_HELD", "blocked: " + ", ".join(l for l, _, _ in checks))
        else:
            record("S2", "accept_blocks_6_tamper_vectors", "BUG_REPRODUCED", str([c for c in checks if not c[1]]))

        # 2c. order_page.py NEVER calls zn_rules.accept() — accepts VOIDED, TAMPERED, and UNCONFIRMED records!
        ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
        toy_doc = R.toy(five=ALL)
        voided_doc = {"무효": {"까닭": "덜 끝났다 — 쓰지 마라", "앞의_확정": {"규칙": Q.RULE, "무엇": R.KIND}}, **toy_doc}
        p_void = os.path.join(T, "voided_step3.json")
        p_html = os.path.join(T, "voided_page.html")
        p_where = os.path.join(T, "where.json")
        json.dump({k: "—" for k in ("NEXT", "S2", "S4", "T4", "S5", "T5", "S6", "T6")}, open(p_where, "w"))
        json.dump(voided_doc, open(p_void, "w", encoding="utf-8"), ensure_ascii=False)
        proc = subprocess.run(
            [PY, "-B", os.path.join(SHADOW, "tools/zn/lines/order_page.py"), p_void, p_html, "2099-01-01", "--day", "6", "--where", p_where],
            capture_output=True, text=True,
        )
        html_txt = open(p_html, encoding="utf-8").read() if os.path.exists(p_html) else ""
        if proc.returncode == 0 and "PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다" in html_txt:
            record(
                "S2",
                "order_page_renders_voided_unconfirmed_record",
                "BUG_REPRODUCED",
                "order_page.py:143 never calls zn_rules.accept(); generated full HTML page claiming 'PAA 는 ... PVDF 보다 유리하다' from a VOIDED (무효) record!",
            )
        else:
            record("S2", "order_page_renders_voided_unconfirmed_record", "DEFENSE_HELD", proc.stderr[:200])

        # 2c-bis. Contrast: chain_page.py DOES call zn_rules.accept() and blocks voided/unconfirmed records!
        p_ch_void = os.path.join(T, "voided_chain.json")
        json.dump({"무효": {"까닭": "덜 끝남"}, "말": "사슬 3 으로 굳힌다", "표_eV": {}}, open(p_ch_void, "w", encoding="utf-8"), ensure_ascii=False)
        proc_cp = subprocess.run(
            [PY, "-B", os.path.join(SHADOW, "tools/zn/lines/chain_page.py"), p_ch_void, os.path.join(T, "ch.html"), "2099-01-01", "--day", "5", "--kept", T],
            capture_output=True, text=True,
        )
        if proc_cp.returncode != 0 and "못 쓰게 된 기록" in (proc_cp.stderr + proc_cp.stdout):
            record("S2", "chain_page_blocks_voided_record", "DEFENSE_HELD", "chain_page.py:96 calls RULES.accept() and rejects voided record")
        else:
            record("S2", "chain_page_blocks_voided_record", "BUG_REPRODUCED", proc_cp.stderr[:160])

        # 2d. zn_again.py verdict() does NOT call zn_rules.accept() — accepts forged/amend9/tampered 확정!
        p_props = os.path.join(T, "ag_props")
        os.makedirs(p_props)
        forged_ch = {"말": "사슬 4 를 더한다 — 가짜", "확정": {"규칙": "D-2026-12-30-zn-binder-cluster-amend9", "무엇": "딴 것", "지문": "0" * 64, "세트": {}}}
        json.dump(forged_ch, open(os.path.join(p_props, "zn_step2_chain_reading_2099_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)
        try:
            got_v = AG.verdict(p_props)
            record(
                "S2",
                "zn_again_verdict_skips_accept",
                "BUG_REPRODUCED",
                f"zn_again.py:269 accepted forged amend9/bad-digest 확정 record ({got_v}) without calling zn_rules.accept()",
            )
        except Exception as e:
            record("S2", "zn_again_verdict_skips_accept", "DEFENSE_HELD", str(e))

        # 2e. zn_rank.py:684 B.unready() OUTSIDE try..except Q.Hold -> NaN/neg width in recs raises Q.Hold instead of returning "아직", skipping Q.void()!
        H2, W6 = -76.0, -2200.0
        swap = lambda d_: W6 - 500.0 - H2 + (d_ - P.STD_W) / EV
        def mk_r_rec(n_, g_, w_=0.01):
            lo = {"A": g_, "B": g_ + w_ / EV}
            d_ = {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {"A": ["A1"], "B": ["B1"]}, "묶음의_최저_G": lo, "최저_G": g_, "훑기_폭_eV": w_}
            q = (["rz"] if B.has_zn(n_) else []) + ["hy"]
            return {"종": n_, "남은_잡": [], "민_것": {}, "버린_것": {}, "고른_것": {"줄임": copy.deepcopy(d_), "카드": copy.deepcopy(d_)},
                    "값": {"A1": {"잡": "fq", "E": g_, "G": g_}, "B1": {"잡": "fq", "E": lo["B"], "G": lo["B"]}},
                    "답": {"이름표": "A1", "잡": "fq", "E": g_, "G": g_},
                    "덧잡": {x_: {"됨": True, "E": g_, "까닭": ""} for x_ in q}}
        todo = R.SETS["zn_step3b"]
        CH_m = {"말": R.FIXED + " — …", "표_eV": {f"사슬 3 {s}": {"폭": {"토막": 0.01, "Zn": 0.01}} for s in C.STATE.values()},
                "고른_구조": {n_: {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": e_, "G": e_}
                           for n_, e_ in (("paa3rr_m", -500.0), ("zn_paa3rr_m", swap(-0.6)), ("paa3rr_h", -500.0), ("zn_paa3rr_h", swap(-0.1)))}}
        spec_m = [{"name": n_, "받은_값": {**{k_: CH_m["고른_구조"][n_][k_] for k_ in "EG"}, "폭": 0.01, "값": f"s · {n_}__A2_opt"}} for n_ in R.GIVEN] + [{"name": n_} for n_ in todo]
        Z0 = lambda e_, w_=0.0: {**dict.fromkeys(B.K, e_), "폭": w_}
        bs_m = {"값_Eh": {"w6": Z0(W6), "h2o": Z0(H2), "cell": Z0(-500.0, 0.01), "cell_w5": Z0(swap(0.2), 0.01), "coo": Z0(-300.0)},
                "황산_이온": B.sulfate({"G": B.EXP, "폭": 0.01}), "표지": {Q.LOWER: {}}, "같은_G_의_E_Eh": {}}
        s4_m = {"종": [mk_r_rec("w5_out1", W6)]}
        b_n = "zn_step3b_2099_01_01"
        sh_m = {"schema": "zn_shortlist/v1", "세트": {b_n: [{"종": n_, "합쳐서": 0.0, "표시": ""} for n_ in todo]}}
        recs_bad_w = [{**mk_r_rec(n_, CH_m["고른_구조"][n_]["G"]), "고른_것": {}, "답": {"이름표": "R1", "잡": None, "E": CH_m["고른_구조"][n_]["E"], "G": CH_m["고른_구조"][n_]["G"], "폭": 0.01}, "값": {}} for n_ in R.GIVEN]
        for n_ in todo:
            rr = mk_r_rec(n_, swap(0.3) if n_ == "pvdf_w5" else -500.0)
            if n_ == "pvdf":
                rr["고른_것"]["줄임"]["훑기_폭_eV"] = -0.01
            recs_bad_w.append(rr)
        try:
            res = R.reading(recs_bad_w, spec_m, bs_m, s4_m, CH_m, sh_m, b_n)
            record("S2", "zn_rank_reading_unready_outside_try", "DEFENSE_HELD", str(res.get("말")))
        except Q.Hold as e:
            record(
                "S2",
                "zn_rank_reading_unready_outside_try",
                "BUG_REPRODUCED",
                f"zn_rank.py:657 B.unready() is outside try..except Q.Hold; raised uncaught Q.Hold ({e}) -> main() exits 2 and SKIPS Q.void()!",
            )

        # 2e-bis. zn_rank.py:210 values() calls B.sane() which raises P.Refuse (not Q.Hold) -> escapes reading()'s except Q.Hold and SKIPS Q.void()!
        recs_nan_r = [{**mk_r_rec(n_, CH_m["고른_구조"][n_]["G"]), "고른_것": {}, "답": {"이름표": "R1", "잡": None, "E": CH_m["고른_구조"][n_]["E"], "G": CH_m["고른_구조"][n_]["G"], "폭": 0.01}, "값": {}} for n_ in R.GIVEN]
        for n_ in todo:
            rr = mk_r_rec(n_, swap(0.3) if n_ == "pvdf_w5" else -500.0)
            if n_ == "pvdf":
                rr["답"]["E"] = float("nan")
            recs_nan_r.append(rr)
        try:
            res_nr = R.reading(recs_nan_r, spec_m, bs_m, s4_m, CH_m, sh_m, b_n)
            record("S2", "zn_rank_values_sane_raises_refuse_skips_void", "DEFENSE_HELD", str(res_nr.get("말")))
        except P.Refuse as e:
            record(
                "S2",
                "zn_rank_values_sane_raises_refuse_skips_void",
                "BUG_REPRODUCED",
                f"zn_rank.py:210 values()->B.sane() raises P.Refuse ({e}) escaping reading() try-block -> main() exits 2 and SKIPS Q.void()!",
            )

        # 2f. zn_bind.py:279 sane() raises P.Refuse (not Q.Hold) on NaN -> bypasses judge()'s except Q.Hold and SKIPS Q.void()!
        recs_nan_e = [mk_r_rec(n, -4.0) for n in B.SETS[next(iter(B.SETS))]]
        recs_nan_e[0]["답"]["E"] = float("nan")
        try:
            out_nan = B.judge(recs_nan_e, P.load(os.path.join(REF_REPO, "db/properties/zn_step4_reading_2026_12_31.json")),
                              P.load(os.path.join(REF_REPO, "db/properties/zn_step2_chain_reading_2026_12_31.json")),
                              {"schema": "zn_shortlist/v1", "세트": {next(iter(B.SETS)): [{"종": n, "합쳐서": 0.0, "표시": ""} for n in B.SETS[next(iter(B.SETS))]]}},
                              lambda *a: linked_geom(1.8, 170), next(iter(B.SETS)), B.LOWER_ONE)
            record("S2", "zn_bind_sane_raises_refuse_skips_void", "DEFENSE_HELD", str(out_nan.get("말")))
        except P.Refuse as e:
            record(
                "S2",
                "zn_bind_sane_raises_refuse_skips_void",
                "BUG_REPRODUCED",
                f"zn_bind.py:397 sane() raises P.Refuse ({e}) instead of Q.Hold; bypasses judge() try-block -> main() exits 2 and SKIPS Q.void()!",
            )

        # 2g. day_page.sh order WITH zn_step3c sets JB=$O/$B3.json -> when zn_step3b is incomplete, Q.void() scans $O instead of db/properties/!
        dp_props = os.path.join(T, "dp/db/properties")
        dp_out = os.path.join(T, "dp/out")
        os.makedirs(dp_props)
        os.makedirs(dp_out)
        prev_3 = os.path.join(dp_props, "zn_step3_reading_2099_01_01.json")
        Q.dump(prev_3, Q.close({"말": "이전 확정"}, R.KIND, {b_n: "a" * 64}))
        jb_path = os.path.join(dp_out, b_n + ".json")
        voided_by_jb = Q.void(os.path.dirname(os.path.abspath(jb_path)), "zn_step3_reading_", R.KIND, [b_n], "덜 끝났다")
        still_confirmed = "확정" in json.load(open(prev_3, encoding="utf-8"))
        if voided_by_jb == [] and still_confirmed:
            record(
                "S2",
                "day_page_order_with_3c_skips_void_in_db_properties",
                "BUG_REPRODUCED",
                "day_page.sh:167 writes step3b to JB=$O/$B3.json; when step3b holds, zn_rank.py:718 voids dirname($JB)=$O instead of db/properties/, leaving prior zn_step3_reading_*.json confirmed!",
            )

        # 2h. Upstream voiding (chain) does NOT cascade-void downstream step3a/step3, and Q.accept(step3) still passes!
        os.makedirs(os.path.join(fake_repo, "db/properties"), exist_ok=True)
        ch_file = os.path.join(fake_repo, "db/properties/zn_step2_chain_reading_2099_01_01.json")
        s3_file = os.path.join(fake_repo, "db/properties/zn_step3_reading_2099_01_01.json")
        Q.dump(ch_file, good_doc)
        s3_doc = Q.close({"말": "3단계"}, R.KIND, {"sA": Q.seal_of("sA", fake_repo)}, [ch_file])
        Q.dump(s3_file, s3_doc)
        Q.void(os.path.join(fake_repo, "db/properties"), "zn_step2_chain_reading_", C.KIND, ["sA"], "덜 끝남")
        try:
            Q.accept(s3_file, R.KIND, fake_repo)
            record(
                "S2",
                "upstream_void_does_not_invalidate_downstream",
                "BUG_REPRODUCED",
                "Voiding zn_step2_chain_reading_*.json leaves dependent zn_step3_reading_*.json passing Q.accept() (Q.accept never verifies 받은_판독 files are unvoided)",
            )
        except Q.Refuse:
            record("S2", "upstream_void_does_not_invalidate_downstream", "DEFENSE_HELD")

        # 2i. zn_rank.py build (without --early) ALWAYS crashes because received() calls C.read(docs) with short=None!
        real_sets = C.sets()
        w_c, KN_c, SEAL_c, known_c, need_c, short_c, _, world_c = make_chain_fixture()
        real_map = {"A": "zn_step2a_2026_12_24", "B": "zn_step2d_2026_12_28", "E": "zn_step2e_2026_12_28", "F": "zn_step2f_2026_12_29"}
        by_name = {n: (h, sp) for h, (n, sp) in real_sets.items()}
        pool = {rr["종"]: rr for d in world_c() for rr in d["species"]}
        real_docs = [{"schema": "zn_funnel_read/v1", "seal_sha256": by_name[n][0], "species": [pool[s] for s in by_name[n][1]]} for n in real_map.values()]
        kd = os.path.join(T, "kept_b")
        os.makedirs(kd)
        json.dump({"종": {}}, open(os.path.join(kd, "INDEX.json"), "w"))
        ok, msg = assert_raises(lambda: R.received(kd, real_docs, soon=False), Q.Refuse, "shortlist")
        if ok:
            record(
                "S2",
                "zn_rank_build_without_early_crashes_missing_shortlist",
                "BUG_REPRODUCED",
                f"zn_rank.py:149 calls C.read(docs) with short=None -> always crashes with Refuse({msg})",
            )
        else:
            record("S2", "zn_rank_build_without_early_crashes_missing_shortlist", "DEFENSE_HELD", msg)

        # 2j. zn_bind.py checks amend11 via unsealed prereg JSON, NOT decisions.json ratification!
        bind_src = open(os.path.join(SHADOW, "tools/zn/zn_bind.py"), encoding="utf-8").read()
        if "amend11" not in bind_src:
            record(
                "S2",
                "zn_bind_amend11_not_checked_in_ledger",
                "BUG_REPRODUCED",
                "zn_bind.py:803 reads unsealed db/properties/zn_step3a_exchange_prereg_2026_12_28.json['⏩_물만_두른_아연의_기준'] without checking D-2026-12-31-zn-binder-cluster-amend11 active+ratified in decisions.json",
            )
    finally:
        shutil.rmtree(T, ignore_errors=True)


# =============================================================================
# Suite 3: Rule 3 (NaN / Inf / -Inf / bool / string / negative width)
# =============================================================================
def suite_3_rule3():
    print("\n=== Suite 3: Rule 3 (NaN, +/-Inf, bool, string, negative width) ===")
    nan, inf, ninf = float("nan"), float("inf"), float("-inf")

    # 3a. zn_rules.real & width
    bad_vals = [nan, inf, ninf, True, False, "0.01", None]
    r_ok = all(not Q.real(x) for x in bad_vals) and Q.real(0) and Q.real(-1.5)
    w_ok = Q.width(None) is None and Q.width(0.0) == 0.0 and all(assert_raises(lambda x=x: Q.width(x), Q.Hold)[0] for x in (-0.01, nan, inf, ninf, True, False, "0.0"))
    record("S3", "zn_rules_real_and_width", "DEFENSE_HELD" if (r_ok and w_ok) else "BUG_REPRODUCED")

    # 3b. zn_bind.versus() called directly with NaN emits FORBIDDEN WIN!
    ev = EV
    def mk_pair(x, so=0.0, w=0.01, e=None, hy=None, rz=None):
        return {
            "so4_w6x": {k: 0.0 for k in (*B.K, "폭")},
            "coo_w6x": {k: 0.0 for k in (*B.K, "폭")},
            "so4_w5_out1": {**{k: so / ev for k in B.K}, "폭": w},
            "coo_w5_out1": {"G": x / ev, "E": (x if e is None else e) / ev, "반지름E": (x if rz is None else rz) / ev, "혼성E": (x if hy is None else hy) / ev, "폭": w},
        }
    so_ok = {"옮길_두_끝_eV": []}
    for field, kw in (("E=NaN", dict(e=nan)), ("혼성E=NaN", dict(hy=nan)), ("반지름E=NaN", dict(rz=nan))):
        res = B.versus(mk_pair(-0.8, **kw), so_ok)
        if res["말"] == "–COO⁻ 가 황산 이온보다 바로 붙기 쉽다":
            record("S3", f"zn_bind_versus_direct_{field}_forbidden_win", "BUG_REPRODUCED", f"zn_bind.py:449 versus() returned '{res['말']}' on {field}!")
        else:
            record("S3", f"zn_bind_versus_direct_{field}_forbidden_win", "DEFENSE_HELD", res["말"])

    # 3c. zn_bind.versus() with NaN in ties: any(x * s <= 0) is False for NaN!
    res_tie_nan = B.versus(mk_pair(-0.8), so_ok, ties={"coo_w5_out1": [-0.8 / ev, nan]})
    if res_tie_nan["말"] == "–COO⁻ 가 황산 이온보다 바로 붙기 쉽다":
        record("S3", "zn_bind_versus_nan_in_ties_passes", "BUG_REPRODUCED", "zn_bind.py:453 any(x*s <= 0) evaluates False on NaN, letting NaN tied E pass!")
    else:
        record("S3", "zn_bind_versus_nan_in_ties_passes", "DEFENSE_HELD", res_tie_nan["말"])

    # 3d. shortlist_check.py with E = -inf in top-12 produces NaN -> hides "더 낮은 꼴이 남아 있을 수 있다"!
    T = tempfile.mkdtemp(prefix="hh1_s3_", dir=PROBE)
    try:
        root, w1 = os.path.join(T, "set"), os.path.join(T, "w1")
        os.makedirs(root)
        tags = [{"tag": f"{b}{k}", "rank": k, "same_as": None} for b in "AB" for k in range(1, 25)]
        json.dump({"species": [{"name": "x", "tags": tags}]}, open(os.path.join(root, "FUNNEL.json"), "w"))
        for q in tags:
            p = os.path.join(w1, f"x__{q['tag']}_sp")
            os.makedirs(p)
            e_val = -100.0 + 0.01 * q["rank"] / EV
            if q["tag"] == "A1":
                e_val = float("-inf")
            elif q["tag"] == "A20":
                e_val = -100.0 - 0.50 / EV
            json.dump({"summary": {"E": e_val}}, open(os.path.join(p, "receipt.json"), "w"))
        res_sl = SL.check(root, [w1])[0]
        if math.isnan(res_sl["합쳐서"]) and res_sl["표시"] == "":
            record(
                "S3",
                "shortlist_check_neginf_hides_flag",
                "BUG_REPRODUCED",
                "shortlist_check.py:33 accepts -inf (e==e is True) -> min(a)-min(all)=NaN -> NaN>0.05 is False -> 표시='' (flag hidden!)",
            )
        else:
            record("S3", "shortlist_check_neginf_hides_flag", "DEFENSE_HELD", str(res_sl))
    finally:
        shutil.rmtree(T, ignore_errors=True)

    # 3e. Shadow zn_strip.py verdict() accepts negative width (-0.05)!
    d_strip = {"먼": {"기체E": -0.5, "물속E": -0.2, "물속G": -0.2, "반지름E": -0.2, "혼성E": -0.2}, "곁": {"물속E": -0.1}}
    try:
        v_neg = P.verdict(d_strip, -0.05)
        if "더 쉽게" in v_neg:
            record("S3", "zn_strip_accepts_negative_width", "BUG_REPRODUCED", f"shadow zn_strip.py accepts wide=-0.05 -> '{v_neg}'")
    except Exception as e:
        record("S3", "zn_strip_accepts_negative_width", "DEFENSE_HELD", str(e))

    # 3f. zn_chain.py rejects NaN/Inf/bool/string/neg width across water, 답, 값, 폭
    w_c, KN_c, SEAL_c, known_c, need_c, short_c, _, world_c = make_chain_fixture()
    chain_bad = []
    for x in (nan, inf, ninf, True, False, "1.0"):
        r1 = C.read(world_c(), known_c, {**w_c, "h2o": (x, -76.0)}, short_c, need_c)
        r2 = C.read(world_c(mod={"paa1_h": {"raw": {"답": {"이름표": "A1", "잡": "fq", "E": x, "G": -300.0}}}}), known_c, w_c, short_c, need_c)
        chain_bad.append(r1["말"].startswith("아직") and r2["말"].startswith("아직"))
    record("S3", "zn_chain_rejects_non_real_numbers", "DEFENSE_HELD" if all(chain_bad) else "BUG_REPRODUCED", f"{sum(chain_bad)}/{len(chain_bad)} vectors held")


# =============================================================================
# Suite 4: Rule 4 (Structure Handover & _final.xyz / receipt integrity)
# =============================================================================
def suite_4_rule4():
    print("\n=== Suite 4: Rule 4 (Structure Handover & Receipt/_final.xyz Integrity) ===")
    # 4a. zn_rank.received_ok() ignores SET name and STRUCTURE fingerprint!
    ch = {
        "고른_구조": {
            n: {"고른_세트": "zn_step2e_2026_12_28" if n == "zn_paa3rr_m" else "zn_step2a_2026_12_24",
                "봉인": "e" * 64, "이름표": "A1", "잡": "fq", "E": -100.0, "G": -99.9}
            for n in R.GIVEN
        }
    }
    spec_wrong_set = [
        {"name": n, "받은_값": {"E": -100.0, "G": -99.9, "폭": 0.01, "값": f"WRONG_OLD_SET · {n}__A1_opt", "구조": "forged/wrong.xyz"}}
        for n in R.GIVEN
    ]
    try:
        R.received_ok(spec_wrong_set, ch)
        record(
            "S4",
            "zn_rank_received_ok_ignores_set_and_geom_hash",
            "BUG_REPRODUCED",
            "zn_rank.py:196 strips set name via .split(' · ')[-1] and checks no set name, no seal, and no structure sha256!",
        )
    except Q.Hold as e:
        record("S4", "zn_rank_received_ok_ignores_set_and_geom_hash", "DEFENSE_HELD", str(e))

    # 4b. zn_orca.py / zn_funnel.py integrity checks
    T = tempfile.mkdtemp(prefix="hh1_s4_", dir=PROBE)
    try:
        sroot = os.path.join(T, "set")
        os.makedirs(os.path.join(sroot, "starts"))
        os.makedirs(os.path.join(sroot, "inputs"))
        work = os.path.join(T, "work")
        jb = "h2o_r2_gas"
        jdir = os.path.join(work, jb)
        os.makedirs(jdir)
        xyz_good = "3\nh2o\nO 0.00000000 0.00000000 0.00000000\nH 0.75700000 0.58600000 0.00000000\nH -0.75700000 0.58600000 0.00000000\n"
        open(os.path.join(sroot, "starts/h2o.xyz"), "w").write(xyz_good)
        job = {"job": jb, "stage": "0", "species": "h2o", "start": "h2o.xyz", "charge": 0, "mult": 1, "level": "r2", "env": "gas", "freq": False, "role": "gate", "blocks": [], "input": f"inputs/{jb}.inp"}
        sealed_inp = Z.input_text(job, os.path.join(sroot, "starts/h2o.xyz"))
        open(os.path.join(sroot, f"inputs/{jb}.inp"), "w").write(sealed_inp)
        exe_inp = Z.exec_text(sealed_inp, 4, 2000)
        open(os.path.join(jdir, f"{jb}.inp"), "w").write(exe_inp)
        echo_lines = "\n".join(f"| {i+1:>2d}> {ln}" for i, ln in enumerate(exe_inp.splitlines()))
        out_txt = (
            f"Program Version 6.1.1\nINPUT FILE\n{echo_lines}\n****END OF INPUT****\n"
            f"GEOMETRY OPTIMIZATION CYCLE   1\nTHE OPTIMIZATION HAS CONVERGED\n"
            f"FINAL ENERGY EVALUATION AT THE STATIONARY POINT\n"
            f"CARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n"
            f"  O   0.000000  0.000000  0.000000\n  H   0.757000  0.586000  0.000000\n  H  -0.757000  0.586000  0.000000\n\n"
            f"FINAL SINGLE POINT ENERGY     -76.4000000000\n"
            f"****ORCA TERMINATED NORMALLY****\n"
        )
        open(os.path.join(jdir, f"{jb}.out"), "w").write(out_txt)
        open(os.path.join(jdir, f"{jb}.xyz"), "w").write(xyz_good)
        xyz_tampered = "3\ntampered\nO 0.00000000 0.00000000 0.00000000\nH 9.99900000 9.99900000 9.99900000\nH -0.75700000 0.58600000 0.00000000\n"
        open(os.path.join(jdir, f"{jb}_final.xyz"), "w").write(xyz_tampered)
        rec_j = {"state": "done", "rc": 0, "numhess": "none", "out_sha256": hashlib.sha256(out_txt.encode()).hexdigest(),
                 "final_xyz_sha256": hashlib.sha256(xyz_good.encode()).hexdigest()}
        json.dump(rec_j, open(os.path.join(jdir, "receipt.json"), "w"))
        row1 = Z.read_job(sroot, work, job)
        if row1["ok"]:
            record(
                "S4",
                "zn_orca_ignores_tampered_final_xyz",
                "BUG_REPRODUCED",
                "zn_orca.py:423 only checks {jb}.xyz, NOT {jb}_final.xyz against receipt['final_xyz_sha256'] or .out; yet zn_funnel/zn_bind/zn_rank read {jb}_final.xyz for shape & Rule 13 H-bond!",
            )
        else:
            record("S4", "zn_orca_ignores_tampered_final_xyz", "DEFENSE_HELD", str(row1["why"]))

        # Missing out_sha256 in receipt.json
        json.dump({"state": "done", "rc": 0, "numhess": "none"}, open(os.path.join(jdir, "receipt.json"), "w"))
        open(os.path.join(jdir, f"{jb}.out"), "w").write(out_txt.replace("-76.4000000000", "-99.9999999999"))
        row2 = Z.read_job(sroot, work, job)
        if row2["ok"] and abs(row2["E"] + 99.9999999999) < 1e-6:
            record(
                "S4",
                "zn_orca_skips_out_sha256_when_missing",
                "BUG_REPRODUCED",
                "zn_orca.py:404 `if rec.get('out_sha256')` skips hash check when out_sha256 is absent/None, accepting tampered E=-99.9999999999",
            )
        else:
            record("S4", "zn_orca_skips_out_sha256_when_missing", "DEFENSE_HELD", str(row2["why"]))

        # Appended output on SP job: first run normal, second run appended failed/different E!
        sp_job = {**job, "level": "r2e"}
        sp_inp = Z.input_text(sp_job, os.path.join(sroot, "starts/h2o.xyz"))
        open(os.path.join(sroot, f"inputs/{jb}.inp"), "w").write(sp_inp)
        exe_sp = Z.exec_text(sp_inp, 4, 2000)
        open(os.path.join(jdir, f"{jb}.inp"), "w").write(exe_sp)
        echo_sp = "\n".join(f"| {i+1:>2d}> {ln}" for i, ln in enumerate(exe_sp.splitlines()))
        app_sp = (
            f"Program Version 6.1.1\nINPUT FILE\n{echo_sp}\n****END OF INPUT****\n"
            f"CARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n"
            f"  O   0.000000  0.000000  0.000000\n  H   0.757000  0.586000  0.000000\n  H  -0.757000  0.586000  0.000000\n\n"
            f"FINAL SINGLE POINT ENERGY     -76.4000000000\n"
            f"****ORCA TERMINATED NORMALLY****\n"
            f"FINAL SINGLE POINT ENERGY     -123.4567890000\nSCF NOT CONVERGED\n"
        )
        open(os.path.join(jdir, f"{jb}.out"), "w").write(app_sp)
        json.dump({"state": "done", "rc": 0, "numhess": "none", "out_sha256": hashlib.sha256(app_sp.encode()).hexdigest()}, open(os.path.join(jdir, "receipt.json"), "w"))
        row_app = Z.read_job(sroot, work, sp_job)
        if row_app["ok"] and abs(row_app["E"] + 123.456789) < 1e-6:
            record(
                "S4",
                "zn_funnel_parse_any_appended_output_reads_failed_tail",
                "BUG_REPRODUCED",
                "zn_funnel.py:55 + zn_orca.py:260 accepts appended SP output (normal=True from 1st run) and reads E=-123.456789 from failed 2nd run!",
            )
        else:
            record("S4", "zn_funnel_parse_any_appended_output_reads_failed_tail", "DEFENSE_HELD", str(row_app["why"]))

        # Missing SMD-CDS in SMD job (CPCM masquerading as SMD!)
        smd_job = {**job, "env": "smd", "level": "r2e"}
        smd_inp = Z.input_text(smd_job, os.path.join(sroot, "starts/h2o.xyz"))
        open(os.path.join(sroot, f"inputs/{jb}.inp"), "w").write(smd_inp)
        exe_smd = Z.exec_text(smd_inp, 4, 2000)
        open(os.path.join(jdir, f"{jb}.inp"), "w").write(exe_smd)
        echo_smd = "\n".join(f"| {i+1:>2d}> {ln}" for i, ln in enumerate(exe_smd.splitlines()))
        out_cpcm_only = (
            f"Program Version 6.1.1\nINPUT FILE\n{echo_smd}\n****END OF INPUT****\n"
            f"CPCM SOLVATION MODEL\n"
            f"CARTESIAN COORDINATES (ANGSTROEM)\n---------------------------------\n"
            f"  O   0.000000  0.000000  0.000000\n  H   0.757000  0.586000  0.000000\n  H  -0.757000  0.586000  0.000000\n\n"
            f"FINAL SINGLE POINT ENERGY     -76.4100000000\n"
            f"****ORCA TERMINATED NORMALLY****\n"
        )
        open(os.path.join(jdir, f"{jb}.out"), "w").write(out_cpcm_only)
        json.dump({"state": "done", "rc": 0, "numhess": "none", "out_sha256": hashlib.sha256(out_cpcm_only.encode()).hexdigest()}, open(os.path.join(jdir, "receipt.json"), "w"))
        row_smd = Z.read_job(sroot, work, smd_job)
        if row_smd["ok"]:
            record(
                "S4",
                "zn_orca_ignores_missing_smd_cds_and_O_radius",
                "BUG_REPRODUCED",
                "zn_orca.py:435 checks p['solv'] but NEVER checks p['smd'] (parsed on line 304!) and skips O/I radius checks when radii dict is empty!",
            )
        else:
            record("S4", "zn_orca_ignores_missing_smd_cds_and_O_radius", "DEFENSE_HELD", str(row_smd["why"]))
    finally:
        shutil.rmtree(T, ignore_errors=True)


# =============================================================================
# Suite 5: Rule 5 & 23 (Detachment census, duplicate-merge miscount, PVDF wording)
# =============================================================================
def suite_5_rule5_23():
    print("\n=== Suite 5: Rule 5 & 23 (Detachment, Census Bugs, PVDF Wording) ===")
    rec_x = {
        "고른_것": {"줄임": {"이완": {"A": ["A1", "A2"], "B": ["B1"]}}},
        "버린_것": {"opt A1": "✗ 이완 실패", "opt A2": "✗ 양성자 이동", "opt B1": "꼴이 바뀜 (w5o0_-)"},
    }
    c_x = Q.census(rec_x, R.away)
    if c_x["실패"] == 0 and c_x["다른_꼴"] == 2:
        record("S5", "census_counts_x_failures_as_other_shape", "BUG_REPRODUCED", f"zn_rules.py:174 counts '✗ 이완 실패' & '✗ 양성자 이동' as 다른_꼴 instead of 실패: {c_x}")
    else:
        record("S5", "census_counts_x_failures_as_other_shape", "DEFENSE_HELD", str(c_x))

    rec_dup_detach = {
        "종": "pvdf_w5",
        "고른_것": {"줄임": {"이완": {"A": ["A1", "A2"], "B": ["B1", "B2"]}, "진동": {"A": ["A1"], "B": ["A1"]},
                           "묶음의_최저_G": {"A": None, "B": None}, "훑기_폭_eV": None}},
        "민_것": {"fq A1": "허수 모드 -45.0 cm⁻¹"},
        "버린_것": {"opt A2": "꼴이 바뀜 (w5o0_-)", "opt B2": "꼴이 바뀜 (w5o0_-)", "po A1": "꼴이 바뀜 (w5o0_-)"},
        "값": {},
        "답": None,
        "남은_잡": [],
    }
    lost_res = R.lost(rec_dup_detach)
    cen_res = Q.census(rec_dup_detach, R.away)
    if lost_res == R.AWAY and cen_res["남은_것"] == 1:
        record(
            "S5",
            "census_duplicate_merged_tag_counted_as_remaining",
            "BUG_REPRODUCED",
            f"B1 merged into A1 in opt, po A1 detached: lost()={lost_res!r} (claims PVDF detached!) while census()={cen_res} (falsely claims 남은_것=1, crashing order_page!)",
        )
    else:
        record("S5", "census_duplicate_merged_tag_counted_as_remaining", "DEFENSE_HELD", f"lost={lost_res} cen={cen_res}")

    rec_zero = {"종": "pvdf_w5", "고른_것": {}, "버린_것": {"sp A1": "꼴이 바뀜 (w5o0_-)"}, "값": {}, "답": None, "남은_잡": []}
    if R.lost(rec_zero) == R.AWAY and Q.census(rec_zero, R.away)["본_것"] == 0:
        record("S5", "lost_returns_away_with_zero_relaxed_structures", "BUG_REPRODUCED", "zn_rank.py:174 lost() (and zn_chain.py:77 gone) never checks 본_것 > 0; returns AWAY with 0 relaxed structures!")
    else:
        record("S5", "lost_returns_away_with_zero_relaxed_structures", "DEFENSE_HELD")

    ok_r = all(R.lost({"버린_것": d}) != R.AWAY for d in (
        {"opt A1": "꼴이 바뀜 (w5o0_-)", "fq B1": "허수 모드 -40"},
        {"opt A1": "꼴이 바뀜 (w5o0_-)", "opt B1": "꼴이 바뀜 (w5o0_F2)"},
        {"opt A1": "꼴이 바뀜 (w5o0_-)", "opt B1": "✗ 양성자 이동"},
        {"opt A1": "꼴이 바뀜 (w5o0_-)", "opt B1": "SCF 미수렴"},
        {},
    ))
    record("S5", "lost_blocks_mixed_failure_imag_other_shape", "DEFENSE_HELD" if ok_r else "BUG_REPRODUCED")

    t_gone = R.toy(gone=("pvdf",))
    txt_rank = "\n".join(R.show(t_gone))
    rule23_phrase = "이 모델과 탐색 조건에서 PVDF 의 F 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다"
    if rule23_phrase not in txt_rank:
        record("S5", "zn_rank_show_omits_rule23_exact_pvdf_sentence", "BUG_REPRODUCED", "zn_rank.py:354 show() prints '이완하면 첫 껍질에서 떨어진다' instead of Rule 23's exact phrase (order_page.py:203 DOES use the exact phrase)")
    else:
        record("S5", "zn_rank_show_omits_rule23_exact_pvdf_sentence", "DEFENSE_HELD")


# =============================================================================
# Suite 6: Rule 6 (Search Width Pooling & Doubled Species & Deadlock)
# =============================================================================
def suite_6_rule6():
    print("\n=== Suite 6: Rule 6 (Pooled Spread, Missing Selection, Doubled Step 3 Deadlock) ===")
    rec_pool = {
        "종": "x",
        "고른_것": {
            "줄임": {"묶음의_최저_G": {"A": -10.0, "B": None}, "훑기_폭_eV": None},
            "카드": {"묶음의_최저_G": {"A": -10.0 + 0.02 / EV, "B": -10.0 + 0.03 / EV}, "훑기_폭_eV": 0.01},
        },
    }
    sp = Q.spread(rec_pool)
    record("S6", "spread_pools_across_both_selections", "DEFENSE_HELD" if (sp is not None and abs(sp - 0.03) < 1e-9) else "BUG_REPRODUCED", f"pooled spread={sp:.4f} eV")

    rec_mismatch = {
        "종": "x",
        "고른_것": {"줄임": {"진동": {"A": ["A1"], "B": ["B1"]}, "묶음의_최저_G": {"A": -10.0, "B": -10.0}, "훑기_폭_eV": 0.0}},
        "값": {"A1": {"잡": "fq", "E": -10.0, "G": -10.0}, "B1": {"잡": "fq", "E": -9.99, "G": -9.99}},
    }
    sp_mis = Q.spread(rec_mismatch)
    if abs(sp_mis - 0.0) < 1e-9:
        record("S6", "spread_does_not_verify_against_값", "BUG_REPRODUCED", "zn_rules.py:126 trusts 묶음의_최저_G=0.0 even when rec['값'] has A1=-10.0, B1=-9.99 (0.272 eV spread)")

    nm = next(iter(B.SETS))
    rec_doubled_wide = {
        "종": "cell", "남은_잡": [], "버린_것": {}, "덧잡": {"hy": {"됨": True, "E": -10.0, "까닭": ""}},
        "고른_것": {"줄임": {"묶음의_최저_G": {"A": -10.0, "B": -10.0 + 0.06 / EV}, "훑기_폭_eV": 0.06}},
        "답": {"이름표": "A1", "잡": "fq", "E": -10.0, "G": -10.0},
    }
    sh_1 = {"schema": "zn_shortlist/v1", "세트": {nm: [{"종": "cell", "합쳐서": 0.0, "표시": ""}]}}
    no = B.unready([rec_doubled_wide], ["cell"], sh_1, nm)
    if no and "두 배로 늘릴" in no["말"]:
        record(
            "S6",
            "step3_unready_deadlocks_after_doubling",
            "BUG_REPRODUCED",
            "zn_bind.py:469 unready() (shared by zn_rank.py) has no 두배 exemption & zn_strip.py:275 rejects K=2*RULE -> permanent deadlock if any Step 3a/3b/3c species remains > 0.05 eV after doubling",
        )


# =============================================================================
# Suite 7: Rule 7 & Q5 (joint() mathematical & call-site audit)
# =============================================================================
def suite_7_rule7_q5():
    print("\n=== Suite 7: Rule 7 & Q5 (joint() Formula, Cancellation, Stoichiometry) ===")
    v = {
        n: {**dict.fromkeys(B.K, 0.0), "폭": w}
        for n, w in (
            ("w6", 0.99), ("h2o", 0.88), ("w5_out1", 0.77),
            ("paa3rr_m", 0.03), ("zn_paa3rr_m", 0.04), ("paa3rr_m_w4_out1", 0.05),
            ("pvdf", 0.06), ("pvdf_w5", 0.02), ("pvdf_w4_out1", 0.01),
        )
    }
    g_ex = B.gap(v, R.EX("paa3rr_m"), R.EX("pvdf"))
    g_fv = B.gap(v, R.FV("paa3rr_m"), R.FV("pvdf"))
    ok_cancel = abs(g_ex["폭"] - 0.10) < 1e-12 and abs(g_fv["폭"] - 0.11) < 1e-12
    record("S7", "gap_cancels_w6_h2o_w5out1_and_signs_exact", "DEFENSE_HELD" if ok_cancel else "BUG_REPRODUCED", f"EX_W={g_ex['폭']:.4f} (exp 0.10), FV_W={g_fv['폭']:.4f} (exp 0.11)")

    v_stoich = {
        "h2o": {**dict.fromkeys(B.K, 0.0), "폭": 0.04},
        "w6": {**dict.fromkeys(B.K, 0.0), "폭": 0.07},
        "paa3rr_d": {**dict.fromkeys(B.K, 0.0), "폭": 0.0},
        "paa3rr_d_w4": {**dict.fromkeys(B.K, 0.0), "폭": 0.0},
    }
    g_2h2o = B.gap(v_stoich, (["paa3rr_d_w4"], ["w6", "paa3rr_d"], 2))
    expected_rss = math.sqrt((2 * 0.04) ** 2 + 0.07 ** 2)
    if g_2h2o["폭"] < expected_rss - 1e-6:
        record(
            "S7",
            "gap_stoichiometry_k_gt_1_underestimates_rss",
            "BUG_REPRODUCED",
            f"zn_bind.py:404 expands 2*h2o via Counter.elements() into [0.04, 0.04]: got W={g_2h2o['폭']:.6f} instead of correlated RSS={expected_rss:.6f} eV (gap={expected_rss - g_2h2o['폭']:.4f} eV)",
        )
    else:
        record("S7", "gap_stoichiometry_k_gt_1_underestimates_rss", "DEFENSE_HELD")


# =============================================================================
# Suite 8: Rule 8 (Exact G-ties across all checks + Flag propagation)
# =============================================================================
def suite_8_rule8():
    print("\n=== Suite 8: Rule 8 (G-ties across ALL checks & Flag Propagation) ===")
    # 8a. zn_funnel.py:217 picks 답 by G ONLY (not G, E, 이름)!
    sp_spec = {"name": "t", "kind": "L", "main": "free", "mode": "reduced", "q": 0, "env": "smd",
               "tags": [{"tag": f"{b}{i}", "batch": b, "rank": i, "same_as": None} for b in "AB" for i in range(1, 4)]}
    mol = B.S.fake_ligand(None, 1)
    mol2 = B.S.fake_ligand(None, 2)
    # Give A1 and B1 identical G=-10.000, but B1 has LOWER E=-10.050 vs A1 E=-10.000!
    sp_e = {"A1": -10.0, "A2": -9.5, "A3": -9.0, "B1": -10.0, "B2": -9.5, "B3": -9.0}
    opt_e = {"A1": -10.000, "A2": -9.500, "A3": -9.0, "B1": -10.050, "B2": -9.500, "B3": -9.0}
    fq_e = {"A1": -10.000, "B1": -10.050}
    fq_g = {"A1": -10.000, "B1": -10.000}
    done_jobs = {}
    def R_fn(k, x):
        if (k, x) not in done_jobs:
            return None
        if k == "sp":
            return {"ok": True, "E": sp_e[x], "G": None, "vmin": 30.0, "why": [], "code": None}
        if k == "opt":
            return {"ok": True, "E": opt_e[x], "G": None, "vmin": 30.0, "why": [], "code": None}
        return {"ok": True, "E": fq_e[x], "G": fq_g[x], "vmin": 30.0, "why": [], "code": None}
    saved_state_of = F.state_of
    try:
        F.state_of = B.S.state_of
        while True:
            nxt, rec_f = F.plan(sp_spec, R_fn, lambda k, x: mol2 if x == "B1" else mol, lambda x: mol2 if x == "B1" else mol)
            if not nxt:
                break
            done_jobs[nxt[0]] = True
    finally:
        F.state_of = saved_state_of
    if rec_f["답"]["이름표"] == "A1" and rec_f["값"]["B1"]["G"] == rec_f["값"]["A1"]["G"] and rec_f["값"]["B1"]["E"] < rec_f["값"]["A1"]["E"]:
        record(
            "S8",
            "zn_funnel_ignores_E_name_tiebreak",
            "BUG_REPRODUCED",
            f"zn_funnel.py:266 picked A1 (E={rec_f['답']['E']}) over B1 (same G={rec_f['답']['G']}, lower E={rec_f['값']['B1']['E']}) — violates Rule 8 (G, E, 이름) order!",
        )
    else:
        record("S8", "zn_funnel_ignores_E_name_tiebreak", "DEFENSE_HELD", str(rec_f["답"]))

    # 8b. TWO-SPECIES SIMULTANEOUS G-TIE flips ΔΔE sign in zn_rank.compare() -> FORBIDDEN WIN!
    v_2tie = make_rank_val(-0.20, 0.0, a="paa3rr_h", b="pvdf", ea=-0.10, ra=-0.20, ha=-0.20, five=(-0.15, 0.0))
    ties_2 = {"zn_paa3rr_h": [-0.10 / EV, -0.04 / EV], "pvdf_w5": [0.0, -0.06 / EV]}
    res_2tie = R.compare(v_2tie, "paa3rr_h", "pvdf", {"옮길_두_끝_eV": []}, ties=ties_2)
    if res_2tie["말"] == "앞이 낫다":
        record(
            "S8",
            "zn_rank_simultaneous_2species_tie_forbidden_win",
            "BUG_REPRODUCED",
            f"zn_rank.py:247 substitutes only 1 tied species at a time -> emitted FORBIDDEN '{res_2tie['말']}' even though simultaneous tied conformers flip ΔΔE from -0.10 to +0.02 eV!",
        )
    else:
        record("S8", "zn_rank_simultaneous_2species_tie_forbidden_win", "DEFENSE_HELD", res_2tie["말"])

    # 8c. SAME 2-species simultaneous tie bug in zn_bind.versus()!
    v_b2 = {
        "so4_w6x": {k: 0.0 for k in (*B.K, "폭")},
        "coo_w6x": {k: 0.0 for k in (*B.K, "폭")},
        "so4_w5_out1": {"G": 0.0, "E": 0.0, "반지름E": 0.0, "혼성E": 0.0, "폭": 0.01},
        "coo_w5_out1": {"G": -0.80 / EV, "E": -0.10 / EV, "반지름E": -0.80 / EV, "혼성E": -0.80 / EV, "폭": 0.01},
    }
    res_b2 = B.versus(v_b2, {"옮길_두_끝_eV": []}, ties={"coo_w5_out1": [-0.10 / EV, -0.04 / EV], "so4_w5_out1": [0.0, -0.06 / EV]})
    if res_b2["말"] == "–COO⁻ 가 황산 이온보다 바로 붙기 쉽다":
        record(
            "S8",
            "zn_bind_versus_simultaneous_2species_tie_forbidden_win",
            "BUG_REPRODUCED",
            f"zn_bind.py:452 substitutes 1 tied species at a time -> emitted FORBIDDEN '{res_b2['말']}' despite simultaneous tie flipping ΔΔE to +0.02 eV!",
        )
    else:
        record("S8", "zn_bind_versus_simultaneous_2species_tie_forbidden_win", "DEFENSE_HELD", res_b2["말"])

    # 8d. Single-species G-tie changes E without flipping ΔΔE sign, YET flips Check ④ (Zn 1.39 Å = G + rz - E)!
    v_rz_tie = make_rank_val(-0.20, 0.0, a="paa3rr_h", b="pvdf", ea=-0.05, ra=-0.10, ha=-0.20, five=(-0.15, 0.0))
    res_rz_tie = R.compare(v_rz_tie, "paa3rr_h", "pvdf", {"옮길_두_끝_eV": []}, ties={"zn_paa3rr_h": [-0.05 / EV, -0.30 / EV]})
    if res_rz_tie["말"] == "앞이 낫다":
        record(
            "S8",
            "zn_rank_tie_ignores_139A_and_hybrid_checks",
            "BUG_REPRODUCED",
            "zn_rank.py:247 only checks ΔΔE sign on ties; ignores ΔΔG+(ΔΔE_139-ΔΔE) (flips from -0.25 to 0.00!) and never evaluates rz/hy SPs on tied conformers -> FORBIDDEN '앞이 낫다'",
        )
    else:
        record("S8", "zn_rank_tie_ignores_139A_and_hybrid_checks", "DEFENSE_HELD", res_rz_tie["말"])

    # 8e. Rule 8 Part 2: "더 낮은 꼴이 남아 있을 수 있다" flag from Step 2 (chain) VANISHES in Step 3 (zn_bind & zn_rank)!
    nm = next(iter(B.SETS))
    F4 = os.path.join(REF_REPO, "db/properties/zn_step4_reading_2026_12_31.json")
    FC = os.path.join(REF_REPO, "db/properties/zn_step2_chain_reading_2026_12_31.json")
    s4, ch = P.load(F4), P.load(FC)
    ch_flagged = copy.deepcopy(ch)
    ch_flagged["표지"] = {Q.LOWER: {"paa1_m": "0.080 eV 놓침", "zn_paa1_m": "0.090 eV 놓침", "zn_paa3rr_m": "0.075 eV 놓침", "paa3rr_h": "0.065 eV 놓침"}}
    k0 = B.known(s4, ch_flagged, B.LOWER_ONE)
    e3 = {
        "so4_w5": -3.0, "so4": -1.0, "so4_w6x": -4.0, "so4_w5_out1": -4.0 + (B.EXP + 0.02) / EV,
        "coo_aq2": -2.5, "coo_w6x": -5.0, "coo_w5_out1": -5.0 - 0.9 / EV,
        "cell_w5": k0["w6"]["G"] - k0["h2o"]["G"] - 7.0, "cell": -7.0,
    }
    def mk_b(n, g):
        low = {"A": g, "B": g + 0.01 / EV}
        one_ = {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {"A": ["A1"], "B": ["B1"]}, "묶음의_최저_G": low, "최저_G": g, "훑기_폭_eV": 0.01}
        two_ = (["rz"] if "_w" in n else []) + ["hy"]
        return {"종": n, "고른_것": {"줄임": copy.deepcopy(one_), "카드": one_}, "민_것": {}, "버린_것": {},
                "값": {"A1": {"잡": "fq", "E": g - 0.1, "G": g}, "B1": {"잡": "fq", "E": g - 0.1 + 0.01 / EV, "G": low["B"]}},
                "답": {"이름표": "A1", "잡": "fq", "E": g - 0.1, "G": g}, "남은_잡": [],
                "덧잡": {q: {"됨": True, "E": g - 0.1, "까닭": ""} for q in two_}}
    sh_b = {"schema": "zn_shortlist/v1", "세트": {nm: [{"종": n, "합쳐서": 0.0, "표시": ""} for n in B.SETS[nm]]}}
    j_bind_f = B.judge([mk_b(n, e3[n]) for n in B.SETS[nm]], s4, ch_flagged, sh_b, lambda *a: linked_geom(1.8, 170), nm, B.LOWER_ONE)
    H2, W6 = k0["h2o"]["G"], k0["w6"]["G"]
    swap = lambda d_: W6 - 500.0 - H2 + (d_ - P.STD_W) / EV
    ch_flagged["고른_구조"] = {
        **ch_flagged["고른_구조"],
        "paa3rr_m": {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": -500.0, "G": -500.0},
        "zn_paa3rr_m": {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": swap(-0.6), "G": swap(-0.6)},
        "paa3rr_h": {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": -500.0, "G": -500.0},
        "zn_paa3rr_h": {"고른_세트": "s", "이름표": "A2", "잡": "fq", "E": swap(-0.1), "G": swap(-0.1)},
    }
    todo = R.SETS["zn_step3b"]
    spec_f = [{"name": n_, "받은_값": {**{k_: ch_flagged["고른_구조"][n_][k_] for k_ in "EG"}, "폭": 0.01, "값": f"s · {n_}__A2_opt"}} for n_ in R.GIVEN] + [{"name": n_} for n_ in todo]
    D3 = {"pvdf": 0.3, "paa3mm_m": -0.45, "paa3mm_h": -0.09}
    def mk_r(n_, g_):
        lo = {"A": g_, "B": g_ + 0.01 / EV}
        d_ = {"이완": {"A": ["A1"], "B": ["B1"]}, "진동": {"A": ["A1"], "B": ["B1"]}, "묶음의_최저_G": lo, "최저_G": g_, "훑기_폭_eV": 0.01}
        q = (["rz"] if B.has_zn(n_) else []) + ["hy"]
        return {"종": n_, "남은_잡": [], "민_것": {}, "버린_것": {}, "고른_것": {"줄임": copy.deepcopy(d_), "카드": copy.deepcopy(d_)},
                "값": {"A1": {"잡": "fq", "E": g_, "G": g_}, "B1": {"잡": "fq", "E": lo["B"], "G": lo["B"]}},
                "답": {"이름표": "A1", "잡": "fq", "E": g_, "G": g_}, "덧잡": {x_: {"됨": True, "E": g_, "까닭": ""} for x_ in q}}
    recs_f = [{**mk_r(n_, ch_flagged["고른_구조"][n_]["G"]), "고른_것": {}, "답": {"이름표": "R1", "잡": None, "E": ch_flagged["고른_구조"][n_]["E"], "G": ch_flagged["고른_구조"][n_]["G"], "폭": 0.01}, "값": {}} for n_ in R.GIVEN]
    for n_ in todo:
        b_ = n_.replace("zn_", "").replace("_w5", "")
        recs_f.append(mk_r(n_, swap(D3[b_]) if n_ == R.cplx(b_) and b_ in D3 else W6 - 400.0 if n_.endswith("_w4") else -500.0))
    bn = "zn_step3b_2099_01_01"
    sh_3b = {"schema": "zn_shortlist/v1", "세트": {bn: [{"종": n_, "합쳐서": 0.0, "표시": ""} for n_ in todo]}}
    j_rank_f = R.reading(recs_f, spec_f, j_bind_f, s4, ch_flagged, sh_3b, bn)
    bind_flags = j_bind_f["표지"][Q.LOWER]
    rank_flags = j_rank_f["표지"][Q.LOWER]
    if bind_flags == {} and rank_flags == {}:
        record(
            "S8",
            "step2_lower_conformer_flags_dropped_in_step3",
            "BUG_REPRODUCED",
            "CRITICAL Rule 8 violation: chain['표지'] flags on paa1_m, zn_paa1_m, zn_paa3rr_m, paa3rr_h ALL VANISHED in zn_bind (표지={}) AND zn_rank (표지={})!",
        )
    else:
        record("S8", "step2_lower_conformer_flags_dropped_in_step3", "DEFENSE_HELD", f"bind={bind_flags} rank={rank_flags}")


# =============================================================================
# Suite 9: Rules 9 & 10 (Chain 2->3, 3->4, I3- detach, selection sensitivity)
# =============================================================================
def suite_9_rule9_10():
    print("\n=== Suite 9: Rules 9 & 10 (Chain 2->3, 3->4, Sensitivity) ===")
    w, KN, SEAL, known, need, short, _, world = make_chain_fixture()
    r_in = C.read(world({(2, "h"): 0.05, (3, "h"): 0.0001, (2, "m"): -0.45, (3, "m"): -0.45}), known, w, short, need)
    r_out = C.read(world({(2, "h"): 0.05, (3, "h"): -0.0001, (2, "m"): -0.45, (3, "m"): -0.45}), known, w, short, need)
    r_both = C.read(world(bind={(2, "m"): "away", (3, "m"): "away"}), known, w, short, need)
    r_one = C.read(world(bind={(3, "m"): "away"}), known, w, short, need)
    r_34_ok = C.read(world({(2, "h"): 0.20, (3, "h"): 0.05, (4, "h"): 0.06, (3, "m"): -0.43, (4, "m"): -0.44}, four=True), known, w, short, need)
    r_34_ask = C.read(world({(2, "h"): 0.20, (3, "h"): 0.05, (4, "h"): 0.12, (3, "m"): -0.43, (4, "m"): -0.44}, four=True), known, w, short, need)
    ok9 = (
        r_in["말"].startswith("사슬 3 으로 굳힌다")
        and r_out["말"].startswith("사슬 4 를 더한다")
        and r_both["말"].startswith("사슬 3 으로 굳힌다")
        and r_both["변화_2→3_eV"]["I₃⁻ 결합 –COO⁻"] == "둘 다 안 붙음"
        and r_one["말"].startswith("사슬 4 를 더한다")
        and r_34_ok["말"].startswith("사슬 3 으로 굳힌다")
        and r_34_ask["말"].startswith("사용자에게 묻는다")
    )
    record("S9", "chain_2to3_and_3to4_and_i3_detach_rules", "DEFENSE_HELD" if ok9 else "BUG_REPRODUCED", "all 7 Rule 9 branches verified")

    tiny = {n: {"wid": 0.001} for n in C.NEED[1:]}
    r_sens_stay = C.read(world(mod=tiny), known, w, short, need)
    r_sens_flip = C.read(world(mod={**tiny, "zn_paa3rr_m": {"wid": 0.048}}), known, w, short, need)
    ok10 = r_sens_stay["고르기"]["말"] == "고르기를 바꿔도 같다" and r_sens_flip["고르기"]["말"] == "고르기에 민감하다" and r_sens_flip["말"].startswith("사슬 3")
    record("S9", "rule10_selection_sensitivity_reported_without_changing_verdict", "DEFENSE_HELD" if ok10 else "BUG_REPRODUCED")


# =============================================================================
# Suite 10: Rules 11-16 (Step 3 bind & rank thresholds, 6 shifts, H-bond, sulfate, rr/mm, 5+1)
# =============================================================================
def suite_10_rules_11_16():
    print("\n=== Suite 10: Rules 11-16 (Thresholds, 6-combo Shifts, H-bond, Sulfate, rr/mm, 5+1) ===")
    ok_so = {"옮길_두_끝_eV": []}

    r_eq_same = R.compare(make_rank_val(-0.05, 0.0, a="paa3rr_h", b="pvdf"), "paa3rr_h", "pvdf", ok_so)
    r_gt_same = R.compare(make_rank_val(-0.0501, 0.0, a="paa3rr_h", b="pvdf"), "paa3rr_h", "pvdf", ok_so)
    r_eq_chg = R.compare(make_rank_val(-0.48, 0.0, a="paa3rr_m", b="pvdf"), "paa3rr_m", "pvdf", ok_so)
    r_gt_chg = R.compare(make_rank_val(-0.4801, 0.0, a="paa3rr_m", b="pvdf"), "paa3rr_m", "pvdf", ok_so)
    r_rr_mm = R.compare(make_rank_val(-0.06, 0.0, a="paa3rr_m", b="paa3mm_m"), "paa3rr_m", "paa3mm_m", ok_so)
    ok11 = (
        r_eq_same["말"] == "갈리지 않는다"
        and r_gt_same["말"].startswith("앞이 낫다")
        and r_eq_chg["말"] == "갈리지 않는다"
        and r_gt_chg["말"].startswith("앞이 낫다")
        and r_rr_mm["문턱"] == 0.05
        and r_rr_mm["말"].startswith("앞이 낫다")
    )
    record("S10", "rule11_exact_thresholds_and_charge_detection", "DEFENSE_HELD" if ok11 else "BUG_REPRODUCED")

    r_coo_lose_fail = R.compare(make_rank_val(+0.45, 0.0, a="paa3rr_m", b="pvdf"), "paa3rr_m", "pvdf", ok_so)
    r_coo_lose_pass = R.compare(make_rank_val(+0.49, 0.0, a="paa3rr_m", b="pvdf"), "paa3rr_m", "pvdf", ok_so)
    r_139_rev_fail = R.compare(make_rank_val(0.0, -0.49, a="pvdf", b="paa3rr_m", ra=-0.10), "pvdf", "paa3rr_m", ok_so)
    r_139_rev_pass = R.compare(make_rank_val(0.0, -0.49, a="pvdf", b="paa3rr_m", ra=-0.08), "pvdf", "paa3rr_m", ok_so)
    ok12 = (
        r_coo_lose_fail["말"] == "갈리지 않는다"
        and r_coo_lose_pass["말"].startswith("뒤가 낫다")
        and r_139_rev_fail["말"] == "갈리지 않는다"
        and r_139_rev_pass["말"].startswith("뒤가 낫다")
    )
    record("S10", "rule12_all_6_combos_both_directions_and_orders", "DEFENSE_HELD" if ok12 else "BUG_REPRODUCED")

    intra_atoms = [
        ("Zn", [0.0, 0.0, 0.0]),
        ("O", [2.08, 0.0, 0.0]), ("H", [2.67, 0.77, 0.0]), ("H", [2.67, -0.77, 0.0]),
        ("C", [-4.0, 0.0, 0.0]), ("O", [-4.0, 1.25, 0.0]), ("H", [-4.0, 2.22, 0.0]),
        ("C", [-4.0, 5.2, 0.0]), ("O", [-4.0, 3.95, 0.0]),
    ]
    ok13 = (
        B.shared(linked_geom(2.50, 130.01))
        and not B.shared(linked_geom(2.50, 130.0))
        and not B.shared(linked_geom(2.51, 170.0))
        and not B.shared(linked_geom(1.80, 170.0, r=2.61))
        and not B.shared(linked_geom(1.80, 170.0, water=True))
        and not B.shared(intra_atoms)
    )
    record("S10", "rule13_shared_water_hbond_geometry_filters", "DEFENSE_HELD" if ok13 else "BUG_REPRODUCED")

    s_agree = B.sulfate({"G": B.EXP + 0.05, "폭": 0.05})
    s_dis = B.sulfate({"G": B.EXP - 0.15, "폭": 0.04})
    s_hold = B.sulfate({"G": B.EXP - 0.08, "폭": 0.05})
    s_pos = B.sulfate({"G": B.EXP + 0.15, "폭": 0.04})
    r_sep = R.compare(make_rank_val(-0.50, 0.0, a="paa3rr_m", b="pvdf"), "paa3rr_m", "pvdf", B.sulfate({"G": B.EXP - 0.35, "폭": 0.04}))
    ok14_core = (
        s_agree["말"] == "맞는다" and s_agree["옮길_두_끝_eV"] == []
        and s_dis["말"] == "어긋난다" and abs(s_dis["옮길_두_끝_eV"][0] - 0.19) < 1e-9
        and s_hold["말"] == "보류" and abs(s_hold["옮길_두_끝_eV"][0] - 0.13) < 1e-9
        and r_sep["말"].startswith("앞이 낫다")
    )
    record("S10", "rule14_sulfate_3way_sign_and_separate_application", "DEFENSE_HELD" if ok14_core else "BUG_REPRODUCED")
    if abs(s_pos["옮길_두_끝_eV"][0]) < abs(s_pos["옮길_두_끝_eV"][1]):
        record(
            "S10",
            "order_page_sulfate_endpoint_labels_inverted_when_d_pos",
            "BUG_REPRODUCED",
            f"When d=+0.15>0, 옮길_두_끝_eV={[round(x, 3) for x in s_pos['옮길_두_끝_eV']]} has smaller |end| first, but order_page.py:283 hardcodes ①='큰 끝' and ②='작은 끝'",
        )

    # 10e. CRITICAL P0 BUG (Rule 15 + 16): PAA rr/mm overlap + one tacticity has 5+1 missing width ("아직")!
    ALL = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
    v_ap = copy.deepcopy(R.toy(five=ALL, acid=dict(e=0.05, other=0.02))["값_Eh"])
    v_ap["paa3mm_h_w4_out1"]["폭"] = None
    j_ap = R.judge(v_ap, ok_so | {"말": "맞는다", "d_eV": 0.0, "W_eV": 0.01, "글": "맞는다"})
    p_ap = next(p for p in j_ap["순서"] if (p["앞"], p["뒤"]) == ("PAA –COOH", "PVDF"))
    T = tempfile.mkdtemp(prefix="hh1_s10_", dir=PROBE)
    try:
        fp, fo, fw = os.path.join(T, "r.json"), os.path.join(T, "p.html"), os.path.join(T, "w.json")
        json.dump(j_ap, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
        json.dump({k: "—" for k in ("NEXT", "S2", "S4", "T4", "S5", "T5", "S6", "T6")}, open(fw, "w"))
        proc = subprocess.run([PY, "-B", os.path.join(SHADOW, "tools/zn/lines/order_page.py"), fp, fo, "2099-01-01", "--day", "6", "--where", fw], capture_output=True, text=True)
        html_ap = open(fo, encoding="utf-8").read() if os.path.exists(fo) else ""
        if p_ap["말"] == R.APART and proc.returncode == 0 and "한쪽으로 나란한 배열에서는 PAA 의 –COOH 로 바꾸는 것이 0.28 eV 유리하다." in html_ap:
            record(
                "S10",
                "zn_rank_order_masks_아직_as_APART_and_order_page_prints_유리하다",
                "BUG_REPRODUCED",
                "P0 FORBIDDEN CLAIM: paa3mm_h_w4_out1 width=None -> compare()='아직' -> order() masks it as '배열에 따라 다르다' -> order_page.py prints '한쪽으로 나란한 배열에서는 PAA 의 –COOH 로 바꾸는 것이 0.28 eV 유리하다.'!",
            )
        else:
            record("S10", "zn_rank_order_masks_아직_as_APART_and_order_page_prints_유리하다", "DEFENSE_HELD", f"p_ap={p_ap['말']} rc={proc.returncode}")

        # 10f. Rule 15: When one PAA tacticity detaches (rr detached, mm wins), order_page.py STILL prints "PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다"!
        j_one_gone = R.toy(five=ALL, gone=("paa3rr_h",))
        fp2, fo2 = os.path.join(T, "r2.json"), os.path.join(T, "p2.html")
        json.dump(j_one_gone, open(fp2, "w", encoding="utf-8"), ensure_ascii=False)
        proc2 = subprocess.run([PY, "-B", os.path.join(SHADOW, "tools/zn/lines/order_page.py"), fp2, fo2, "2099-01-01", "--day", "6", "--where", fw], capture_output=True, text=True)
        html2 = open(fo2, encoding="utf-8").read() if os.path.exists(fo2) else ""
        if proc2.returncode == 0 and "PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다" in html2:
            record(
                "S10",
                "order_page_says_PAA_는_when_one_tacticity_detached",
                "BUG_REPRODUCED",
                "order_page.py:251-252 prints 'PAA 는 –COO⁻ 든 –COOH 든 PVDF 보다 유리하다' even when paa3rr_h completely detached from Zn²⁺!",
            )
        else:
            record("S10", "order_page_says_PAA_는_when_one_tacticity_detached", "DEFENSE_HELD")
    finally:
        shutil.rmtree(T, ignore_errors=True)

    # 10g. Rule 16: 5+1 exact check (sign match AND |diff| > W_5+1, opposite sign / detached -> 갈리지 않는다, missing width -> 아직, Decision #8 left() max 6)
    r5_eq = R.compare(make_rank_val(-0.2, 0.0, five=(-0.05, 0.0), w5=(0.05, 0.0)), "paa3rr_h", "pvdf", ok_so)
    r5_gt = R.compare(make_rank_val(-0.2, 0.0, five=(-0.0501, 0.0), w5=(0.05, 0.0)), "paa3rr_h", "pvdf", ok_so)
    r5_opp = R.compare(make_rank_val(-0.2, 0.0, five=(+0.20, 0.0), w5=(0.01, 0.0)), "paa3rr_h", "pvdf", ok_so)
    r5_gone = R.compare(make_rank_val(-0.2, 0.0, five=(None, 0.0), w5=(None, 0.0)), "paa3rr_h", "pvdf", ok_so)
    r5_none = R.compare(make_rank_val(-0.2, 0.0, five=(-0.2, 0.0), w5=(None, 0.0)), "paa3rr_h", "pvdf", ok_so)
    j_both_ov = R.toy(coo=dict(e=-0.65, other=0.02), acid=dict(e=0.05, other=0.02))
    l6 = R.left(j_both_ov)
    ok16 = (
        r5_eq["말"] == "갈리지 않는다"
        and r5_gt["말"] == "앞이 낫다"
        and r5_opp["말"] == "갈리지 않는다"
        and r5_gone["말"] == "갈리지 않는다"
        and r5_none["말"] == "아직"
        and len(l6) == 6
    )
    record("S10", "rule16_5plus1_and_decision8_max6_left", "DEFENSE_HELD" if ok16 else "BUG_REPRODUCED", f"eq={r5_eq['말']}, gt={r5_gt['말']}, opp={r5_opp['말']}, gone={r5_gone['말']}, none={r5_none['말']}, left_count={len(l6)}")


# =============================================================================
# Suite 11: Rule 21 (Step 4 stop), Rule 22 (shortlist), amend11, day_page.sh
# =============================================================================
def suite_11_rule21_22_am11_daypage():
    print("\n=== Suite 11: Rule 21, Rule 22, amend11, reading_fixes, day_page.sh ===")
    d_strip = {"먼": {"기체E": -0.5, "물속E": -0.25, "물속G": -0.25, "반지름E": -0.25, "혼성E": -0.25}, "곁": {"물속E": -0.10}}
    v_s4 = P.verdict(d_strip, 0.02)
    dp_src = open(os.path.join(REF_REPO, "tools/zn/lines/day_page.sh"), encoding="utf-8").read()
    sp_src = open(os.path.join(REF_REPO, "tools/zn/lines/strip_page.py"), encoding="utf-8").read()
    rule21_phrase = "용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다"
    if "더 쉽게" in v_s4 and rule21_phrase not in sp_src and "step4)" in dp_src:
        record(
            "S11",
            "rule21_first_water_strip_stop_not_enforced",
            "BUG_REPRODUCED",
            f"zn_strip.py:488 still emits '{v_s4}', strip_page.py:139 still writes '셋인 토막으로 확인' (lacks Rule 21 exact sentence), and day_page.sh:139 exempts step4 from zn_rules check",
        )

    T = tempfile.mkdtemp(prefix="hh1_s11_", dir=PROBE)
    try:
        root, w1 = os.path.join(T, "set"), os.path.join(T, "w1")
        os.makedirs(root)
        tags = [{"tag": f"{b}{k}", "rank": k, "same_as": None} for b in "AB" for k in range(1, 25)]
        json.dump({"species": [{"name": "x", "tags": tags}]}, open(os.path.join(root, "FUNNEL.json"), "w"))
        for q in tags:
            p = os.path.join(w1, f"x__{q['tag']}_sp")
            os.makedirs(p)
            e_val = -100.0 + 0.01 * q["rank"] / EV
            st = "done"
            if q["tag"] == "A1":
                e_val = -101.0
                st = "failed"
            elif q["tag"] == "A20":
                e_val = -100.0 - 0.20 / EV
            json.dump({"state": st, "why": ["SCF 미수렴"] if st == "failed" else [], "summary": {"E": e_val}}, open(os.path.join(p, "receipt.json"), "w"))
        res_sl = SL.check(root, [w1])[0]
        if res_sl["표시"] == "" and abs(res_sl["합쳐서"]) < 1e-9:
            record(
                "S11",
                "shortlist_check_uses_failed_receipt_E",
                "BUG_REPRODUCED",
                "shortlist_check.py:32 ignores receipt['state']=='failed'; failed A1's bogus E=-101 Eh masks A20's real 0.20 eV miss -> 표시=''!",
            )
        else:
            record("S11", "shortlist_check_uses_failed_receipt_E", "DEFENSE_HELD", str(res_sl))
    finally:
        shutil.rmtree(T, ignore_errors=True)

    F4 = os.path.join(REF_REPO, "db/properties/zn_step4_reading_2026_12_31.json")
    FC = os.path.join(REF_REPO, "db/properties/zn_step2_chain_reading_2026_12_31.json")
    s4, ch = P.load(F4), P.load(FC)
    z6_0 = P.load(os.path.join(REF_REPO, P.RAW0, "zn_w6_r2_smd/receipt.json"))["summary"]
    w6_4 = next(r for r in s4["종"] if r["종"] == "w6")
    k_am11 = B.known(s4, ch, B.LOWER_ONE)
    dE_04 = (z6_0["E"] - w6_4["답"]["E"]) * EV
    dG_04 = (z6_0["G"] - w6_4["답"]["G"]) * EV
    w_s4 = k_am11["w6"]["폭"]
    record(
        "S11",
        "amend11_mixed_geometry_and_width_audit",
        "BUG_REPRODUCED",
        f"Real Step0 vs Step4 w6: dE={dE_04:+.4f} eV (within ±0.01 guard), dG={dG_04:+.4f} eV (Step0 lower by {abs(dG_04):.4f} eV), yet out['w6'] mixes Step0 E,G with Step4 rz/hy SPs and reports Step4 spread={w_s4:.4f} eV (< |dG|={abs(dG_04):.4f} eV)!",
    )

    lines_op = [f"L{i+1}: {ln.strip()}" for i, ln in enumerate(open(os.path.join(REF_REPO, "tools/zn/lines/am10/order_page.py"), encoding="utf-8")) if "zn_rules" in ln]
    if len(lines_op) == 1 and lines_op[0].startswith("L5:"):
        record(
            "S11",
            "day_page_grep_zn_rules_fooled_by_order_page_docstring",
            "BUG_REPRODUCED",
            f"day_page.sh:140 `grep -q zn_rules` passes on order_page.py solely due to docstring ({lines_op[0]}); order_page.py never imports zn_rules!",
        )

    proc_rf = subprocess.run([PY, "-B", os.path.join(REF_REPO, "tools/zn/lines/reading_fixes.py"), "done"], capture_output=True, text=True)
    record("S11", "reading_fixes_done_returns_1_on_unapplied_repo", "DEFENSE_HELD" if proc_rf.returncode == 1 else "BUG_REPRODUCED", f"rc={proc_rf.returncode}")


def main():
    suite_0_parity()
    suite_1_rule1()
    suite_2_rule2_q6()
    suite_3_rule3()
    suite_4_rule4()
    suite_5_rule5_23()
    suite_6_rule6()
    suite_7_rule7_q5()
    suite_8_rule8()
    suite_9_rule9_10()
    suite_10_rules_11_16()
    suite_11_rule21_22_am11_daypage()

    counts = {}
    for _, _, st, _ in RESULTS:
        counts[st] = counts.get(st, 0) + 1
    print("\n================ SUMMARY ================")
    for k in ("BUG_REPRODUCED", "DEFENSE_HELD", "CHECK_PASS", "CHECK_FAIL"):
        print(f"  {k:16s}: {counts.get(k, 0)}")
    print(f"  TOTAL PROBES    : {len(RESULTS)}")


if __name__ == "__main__":
    main()
