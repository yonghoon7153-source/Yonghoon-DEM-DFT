#!/usr/bin/env python3
"""HH-4 Independent Blind Audit Script for Letter HH (commit ab581c92c4cbfdcee0af699906777f5953cd2679).

Covers:
  - Part 1 (Q7): Exhaustive wording extraction & audit against Amendment 10 Rules 1-23
    and preregs (step3b, step5, step6) across chain_page.py, order_page.py, esp_page.py,
    iodine_page.py, strip_page.py, zn_pack.py, zn_draw.py, and live docs/collab/zn_day05_2026_12_31.html.
  - Part 2 (Q1/P0s): Red-team gate bypasses, validation gaps, wording/data drops, and
    day_page.sh sandbox tests (octal DN, dirty partial failures, voided file pickup, fake grep).
  - Part 3 (Q8): Full HTML + SVG + zn_pack ZIP/CSV/README rendering suite for unseparated
    PVDF vs PAA scenarios (a1-a7, b, c, d1-d3) under HH_OUT/rendered/.
  - Part 4: Exact 1-indexed line-number verification against HH_REPO.

SAFETY: Read-only on HH_REPO and HH_SHADOW. Writes ONLY inside HH_OUT. NEVER touches kb/reviews/, zn_step3b_*, or zn_step2g_* data!
"""
import base64
import copy
import csv
import hashlib
import io
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

REPO = os.environ.get("HH_REPO", os.getcwd())
SHADOW = os.environ.get("HH_SHADOW", os.path.join(os.getcwd(), "shadow"))
OUT_ROOT = os.environ.get("HH_OUT", tempfile.mkdtemp(prefix="hh4_"))
RENDER_DIR = os.path.join(OUT_ROOT, "rendered")
WORK_TMP = os.path.join(OUT_ROOT, "work_tmp")

sys.path.insert(0, os.path.join(SHADOW, "tools/zn"))
sys.path.insert(0, os.path.join(SHADOW, "tools/zn/lines"))

import zn_rules as Q
import zn_chain as ZC
import zn_bind as ZB
import zn_rank as ZR
import zn_esp as ZE
import zn_iodine as ZI
import zn_pack as ZP
import zn_draw as ZD

PY = sys.executable


def clean_dir(p):
    if os.path.exists(p):
        shutil.rmtree(p)
    os.makedirs(p, exist_ok=True)


def strip_html(raw):
    if not raw or "<body" not in raw:
        return ""
    b = raw[raw.index("<body"):]
    b = re.sub(r"<svg[^>]*>.*?</svg>", " [SVG] ", b, flags=re.S)
    b = re.sub(r"<br\s*/?>", " ", b)
    b = re.sub(r"<[^>]+>", " ", b)
    return re.sub(r"\s+", " ", b).strip()


def extract_svg_texts(raw):
    if not raw:
        return []
    out = []
    for svg in re.findall(r"<svg[^>]*>.*?</svg>", raw, flags=re.S):
        aria = re.findall(r'aria-label="([^"]*)"', svg)
        texts = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip() for t in re.findall(r"<text[^>]*>(.*?)</text>", svg, flags=re.S)]
        titles = [t.strip() for t in re.findall(r"<title>(.*?)</title>", svg, flags=re.S)]
        out.append({"aria": aria, "texts": [t for t in texts if t], "titles": titles})
    return out


def decode_embedded_zip(raw):
    m = re.search(r'href="data:application/zip;base64,([A-Za-z0-9+/=]+)"', raw or "")
    if not m:
        return None
    zbytes = base64.b64decode(m.group(1))
    out = {}
    with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
        for name in zf.namelist():
            rel = name.split("/", 1)[1] if "/" in name else name
            out[rel] = zf.read(name)
    return out


# ── Purely Synthetic Structure Builders (ZERO access to zn_step3b_* / zn_step2g_*) ─────────
def _water(u, r):
    """Build one H2O at distance r along unit vector u from origin."""
    ux, uy, uz = u
    norm = math.sqrt(ux * ux + uy * uy + uz * uz)
    ux, uy, uz = ux / norm, uy / norm, uz / norm
    # pick orthogonal vector v
    ref = (0.0, 0.0, 1.0) if abs(uz) < 0.8 else (1.0, 0.0, 0.0)
    vx = uy * ref[2] - uz * ref[1]
    vy = uz * ref[0] - ux * ref[2]
    vz = ux * ref[1] - uy * ref[0]
    vn = math.sqrt(vx * vx + vy * vy + vz * vz)
    vx, vy, vz = vx / vn, vy / vn, vz / vn
    ox, oy, oz = r * ux, r * uy, r * uz
    h1 = (ox + 0.60 * ux + 0.76 * vx, oy + 0.60 * uy + 0.76 * vy, oz + 0.60 * uz + 0.76 * vz)
    h2 = (ox + 0.60 * ux - 0.76 * vx, oy + 0.60 * uy - 0.76 * vy, oz + 0.60 * uz - 0.76 * vz)
    return [("O", (ox, oy, oz)), ("H", h1), ("H", h2)]


def make_synthetic_step3_kept(dest, gone=(), include_five=()):
    """Create purely synthetic XYZ files + INDEX.json passing zn_pack.step3 + zn_draw.fig_binders.
    NEVER touches any zn_step3b_* or zn_step2g_* data!"""
    os.makedirs(dest, exist_ok=True)
    dirs6 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    ix = {}

    def pad_even(at, q):
        # Add CH2 or H far away (x>=7 Å) if needed so (sum Z - q) % 2 == 0
        tot = sum(ZP.Z[e] for e, _ in at)
        if (tot - q) % 2 != 0:
            # add one H bonded to a dummy C? No, better add one H far away on C already present or add H2O? H has Z=1 (odd)!
            at = list(at) + [("H", (6.5, 0.5, 0.5))]
        return at

    def build_sp(sp, q, n_wat, n_bind):
        at = []
        if sp in ("so4_w5_out1", "so4_w6x"):
            at.append(("Zn", (0.0, 0.0, 0.0)))
            if sp == "so4_w5_out1":
                for u in dirs6[1:6]:
                    at += _water(u, 2.10)
                # sulfate bound via 1 O at x=2.05, plus 1 second-shell water at x=-4.2
                at += [("O", (2.05, 0.0, 0.0)), ("S", (3.55, 0.0, 0.0)),
                       ("O", (4.05, 1.2, 0.0)), ("O", (4.05, -0.6, 1.05)), ("O", (4.05, -0.6, -1.05))]
                at += _water((-1, 0, 0), 4.20)
            else:
                for u in dirs6:
                    at += _water(u, 2.10)
                at += [("O", (4.5, 0.0, 0.0)), ("S", (6.0, 0.0, 0.0)),
                       ("O", (6.5, 1.2, 0.0)), ("O", (6.5, -0.6, 1.05)), ("O", (6.5, -0.6, -1.05))]
            return pad_even(at, q)

        if n_wat == 0 and n_bind == 0:
            # Free ligand: simple valid molecule with even electrons matching q
            if "pvdf" in sp:
                at = [("C", (0.0, 0.0, 0.0)), ("F", (1.35, 0.0, 0.0)), ("F", (-0.45, 1.25, 0.0)),
                      ("H", (-0.45, -0.6, 0.9)), ("H", (-0.45, -0.6, -0.9))]
            elif "cell" in sp:
                at = [("C", (0.0, 0.0, 0.0)), ("O", (1.40, 0.0, 0.0)), ("H", (1.85, 0.85, 0.0)),
                      ("H", (-0.4, 0.9, 0.0)), ("H", (-0.4, -0.45, 0.8)), ("H", (-0.4, -0.45, -0.8))]
            else:
                at = [("C", (0.0, 0.0, 0.0)), ("O", (1.25, 0.5, 0.0)), ("O", (1.25, -0.5, 0.0)), ("H", (-1.09, 0.0, 0.0))]
                if sp.endswith("_h"):
                    at.append(("H", (2.15, -0.5, 0.0)))
                elif sp.endswith("_d"):
                    at += [("C", (0.0, 3.0, 0.0)), ("O", (1.25, 3.5, 0.0)), ("O", (1.25, 2.5, 0.0))]
            return pad_even(at, q)

        # Complex with Zn at origin
        at.append(("Zn", (0.0, 0.0, 0.0)))
        for u in dirs6[1:1 + n_wat]:
            at += _water(u, 2.10)
        if n_bind == 1:
            if "pvdf" in sp:
                # F bound to Zn at 2.25 Å and bonded to C at 3.60 Å
                at += [("F", (2.25, 0.0, 0.0)), ("C", (3.60, 0.0, 0.0)),
                       ("F", (4.05, 1.25, 0.0)), ("H", (4.05, -0.5, 0.9)), ("H", (4.05, -0.5, -0.9))]
            else:
                # O bound to Zn at 2.05 Å and bonded to C at 3.30 Å (not 2 H's!)
                at += [("O", (2.05, 0.0, 0.0)), ("C", (3.30, 0.0, 0.0)),
                       ("O", (3.90, 1.10, 0.0)), ("H", (3.90, -0.90, 0.0))]
                if "_h" in sp:
                    at.append(("H", (4.85, 1.10, 0.0)))
        elif n_bind == 2:
            # Two O bound to Zn at +x and -z (note dirs6[1:5] used 4 waters: -x, +y, -y, +z)
            at += [("O", (2.05, 0.0, 0.0)), ("C", (3.30, 0.0, 0.0)), ("O", (3.90, 1.10, 0.0)),
                   ("O", (0.0, 0.0, -2.05)), ("C", (0.0, 0.0, -3.30)), ("O", (1.10, 0.0, -3.90))]
        if sp.endswith("_w4_out1"):
            at += _water((0, 0, -1), 4.20)
        return pad_even(at, q)

    base_sps = [
        "zn_paa3rr_m", "zn_paa3mm_m", "zn_paa3rr_h", "zn_paa3mm_h",
        "pvdf_w5", "cell_w5",
        "paa3rr_m", "paa3mm_m", "paa3rr_h", "paa3mm_h", "pvdf", "cell",
        "paa3rr_d_w4", "paa3mm_d_w4", "paa3rr_d", "paa3mm_d",
        "so4_w5_out1", "so4_w6x",
    ] + list(include_five)

    for sp in base_sps:
        if sp in gone:
            ix[sp] = {"없음": "이완하면 떨어진다"}
            continue
        q, _, _, nw, nb = ZP.NAMES3[sp]
        at = build_sp(sp, q, nw, nb)
        txt = f"{len(at)}\n{sp} synthetic\n" + "".join(f"{e} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n" for e, p in at)
        open(os.path.join(dest, sp + ".xyz"), "w", encoding="ascii").write(txt)
        ix[sp] = {"파일": sp + ".xyz", "파일_sha256": hashlib.sha256(txt.encode()).hexdigest()}
    json.dump({"schema": "zn_relaxed/v1", "종": ix}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return dest


def make_synthetic_step5_kept(dest, r_esp):
    """Build kept folder for zn_pack.step5 using Step 0 reference xyz (zero 3b/2g access!)."""
    os.makedirs(dest, exist_ok=True)
    src0 = os.path.join(REPO, "db/inputs/zn_binder_cluster_2026_12_23/starts")
    mapping = {
        "pvdf": os.path.join(src0, "pvdf3.xyz"),
        "paa_h": os.path.join(src0, "paa3_rr.xyz"),
        "cell": os.path.join(src0, "cellobiose_me2.xyz"),
        "paa_m": os.path.join(src0, "paa3_coo_rr.xyz"),
    }
    ix = {}
    for g, psrc in mapping.items():
        raw = open(psrc, "rb").read()
        open(os.path.join(dest, g + ".xyz"), "wb").write(raw)
        h = hashlib.sha256(raw).hexdigest()
        ix[g] = {"파일": g + ".xyz", "파일_sha256": h}
        r_esp["토막"][g]["배좌"][g]["파일_sha256"] = h
    json.dump({"종": ix}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return dest


def make_synthetic_step2_kept(dest, include_chain4=False):
    """Build synthetic step2 kept folder using Step 2 Day 3 interim structures (ZERO 2g/3b access!)."""
    os.makedirs(dest, exist_ok=True)
    src2 = os.path.join(REPO, "db/structures/zn_step2_interim_2026_12_29")
    chains = [1, 2, 3] + ([4] if include_chain4 else [])
    cnames = {1: "paa1", 2: "paa2r", 3: "paa3rr", 4: "paa4rrr"}
    ix = {}
    for pre in ("", "zn_", "i3_"):
        for u in chains:
            for s in ("h", "m"):
                sp = f"{pre}{cnames[u]}_{s}"
                cand = os.path.join(src2, sp + ".xyz")
                if not os.path.exists(cand):
                    cand = os.path.join(src2, f"{pre}paa1_{s}.xyz")
                raw = open(cand, "rb").read()
                open(os.path.join(dest, sp + ".xyz"), "wb").write(raw)
                ix[sp] = {
                    "전하": {"zn_": 2, "i3_": -1, "": 0}[pre] - (s == "m"),
                    "용매": "smd18" if pre == "i3_" else "smd",
                    "파일_sha256": hashlib.sha256(raw).hexdigest(),
                }
    json.dump({"종": ix}, open(os.path.join(dest, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return dest


def make_dummy_esp_maps(dest):
    os.makedirs(dest, exist_ok=True)
    dot = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
    for f in ("pvdf", "paa_h", "cell", "paa_m", "bar_0", "bar_-1"):
        open(os.path.join(dest, f + ".png"), "wb").write(dot)
    return dest


def run_tool(script_rel, args, cwd=None):
    script = os.path.join(SHADOW, script_rel)
    if not os.path.exists(script):
        script = os.path.join(REPO, script_rel)
    env = dict(os.environ)
    if os.environ.get("PYTHONPATH"): env["PYTHONPATH"] = os.environ["PYTHONPATH"]
    return subprocess.run([PY, "-B", script, *args], capture_output=True, text=True, cwd=cwd, env=env)


def make_chain_reading(ex3=(0.04, -0.43), ex2=(0.06, -0.44), i33=(-0.16, 0.05), i32=(-0.14, 0.03),
                       wide=None, wd=None, low=(), same=True, four=None, i34=None, seal=True):
    IODIDE = ("i3_paa2r_m", "i3_paa2r_h", "i3_paa3rr_m", "i3_paa3rr_h")
    IODIDE4 = ("i3_paa4rrr_m", "i3_paa4rrr_h")
    W5 = {k: {"폭_eV": 0.03 if k[:2] == "zn" else 0.02, "세트": "a + b"} for k in ("zn_paa3rr_m", *IODIDE)}
    W9 = {**W5, **{k: {"폭_eV": 0.02, "세트": "a"} for k in IODIDE4}}
    SEALS = {n: Q.seal_of(n) for n in Q.CHAIN_SETS}
    ex = {1: (0.10, -0.50), 2: ex2, 3: ex3, **({4: four} if four else {})}
    i3 = {1: (-0.13, 0.04), 2: i32, 3: i33, 4: i34 or i33}
    wide = W9 if four and wide is None else (W5 if wide is None else wide)
    tab = {(k, s): {"교환_ΔE": 0.0, "교환_ΔG": ex[k][j], "교환_ΔG_5+1": 0.0, "I3_결합_E": i3[k][j],
                    "폭": {"토막": 0.0, "Zn": 0.02, "I3": 0.01}}
           for k in ex for j, s in enumerate("hm")}
    for (k, s, w), x in (wd or {}).items():
        tab[k, s]["폭"][w] = x
    say, d = ZC.verdict(tab)
    doc = {
        "말": say,
        "고르기": {"말": "고르기를 바꿔도 같다" if same else "고르기에 민감하다"},
        "변화_2→3_eV": ZC.change(tab, 2, 3),
        **({"변화_3→4_eV": d} if four else {}),
        "표_eV": {f"사슬 {k} {ZC.STATE[s]}": x for (k, s), x in tab.items()},
        "표지": {Q.LOWER: {k: "까닭" for k in low}},
        "두_배로_늘린_종": copy.deepcopy(wide),
    }
    return Q.close(doc, ZC.KIND, SEALS) if seal else doc


def fill_order_page_local(html_path, reading_dir, kept_dir, pack_rec, pack_root):
    """Fill zn_draw:binders, zn_draw:against, and zn_pack into a rendered order_page HTML using local dirs."""
    txt = open(html_path, encoding="utf-8").read()
    # Replace zn_draw markers
    try:
        svg_binders = ZD.fig_binders(where=reading_dir, kept=kept_dir)
    except Exception as e:
        svg_binders = f"<!-- fig_binders skipped: {e} -->"
    try:
        svg_against = ZD.fig_against(where=reading_dir)
    except Exception as e:
        svg_against = f"<!-- fig_against skipped: {e} -->"
    txt = re.sub(r"(<!-- zn_draw:binders -->\n?).*?(\n?<!-- /zn_draw -->)",
                 lambda m: m.group(1) + svg_binders + m.group(2), txt, flags=re.S)
    txt = re.sub(r"(<!-- zn_draw:against -->\n?).*?(\n?<!-- /zn_draw -->)",
                 lambda m: m.group(1) + svg_against + m.group(2), txt, flags=re.S)
    open(html_path, "w", encoding="utf-8").write(txt)
    if pack_rec is not None:
        ZP.fill(pack_rec, html_path, root=pack_root)


def fill_iodine_page_local(html_path, reading_dir, kept_dir, pack_rec, pack_root):
    txt = open(html_path, encoding="utf-8").read()
    for tag, fn in (
        ("touch_iodide", lambda: ZD.fig_touch("i3", where=reading_dir, kept=kept_dir)),
        ("held_iodide", lambda: ZD.fig_held("i3", where=reading_dir)),
        ("touch_iodine", lambda: ZD.fig_touch("i2", where=reading_dir, kept=kept_dir)),
        ("held_iodine", lambda: ZD.fig_held("i2", where=reading_dir)),
    ):
        if f"<!-- zn_draw:{tag} -->" in txt:
            try:
                svg = fn()
            except Exception as e:
                svg = f"<!-- {tag} skipped: {e} -->"
            txt = re.sub(rf"(<!-- zn_draw:{tag} -->\n?).*?(\n?<!-- /zn_draw -->)",
                         lambda m: m.group(1) + svg + m.group(2), txt, flags=re.S)
    open(html_path, "w", encoding="utf-8").write(txt)
    if pack_rec is not None:
        ZP.fill(pack_rec, html_path, root=pack_root)


def unpack_zip_to(html_path, out_dir):
    zmap = decode_embedded_zip(open(html_path, encoding="utf-8").read())
    if not zmap:
        return {}
    os.makedirs(out_dir, exist_ok=True)
    for rel, data in zmap.items():
        if rel.startswith("structures/"):
            continue  # only unpack README & tables for quick inspection
        dest = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(data)
    return zmap


def main():
    clean_dir(WORK_TMP)
    clean_dir(RENDER_DIR)

    report = {"part1_wording": {}, "part2_redteam": {}, "part3_q8": {}, "part4_lines": {}}
    print("=" * 78)
    print("HH-4 INDEPENDENT AUDIT SCRIPT — STARTING")
    print("=" * 78)

    # =========================================================================
    # PART 1: EXHAUSTIVE WORDING & RULE/PREREG AUDIT (Q7)
    # =========================================================================
    print("\n[PART 1] Exhaustive Wording Audit across all pages, packs, and Day 5 HTML")

    # 1A. Audit live docs/collab/zn_day05_2026_12_31.html
    day5_path = os.path.join(REPO, "docs/collab/zn_day05_2026_12_31.html")
    day5_raw = open(day5_path, encoding="utf-8").read()
    day5_txt = strip_html(day5_raw)
    day5_svgs = extract_svg_texts(day5_raw)
    day5_zip = decode_embedded_zip(day5_raw)
    day5_findings = []
    for pat, label in (
        (r"붙는 세기", "uses '붙는 세기' (conflicts w/ step3b/6 non-binding-strength rule)"),
        (r"음수가 클수록 잘 붙는다", "glossary defines exchange energy as '잘 붙는다'"),
        (r"더 잘 붙는 것으로 나온다", "uses '더 잘 붙는 것으로 나온다'"),
        (r"0\.38 eV 세게 붙", "uses '세게 붙는다' without Rule 12 perturbation caveat"),
        (r"\[Zn\(H₂O\)₆\]²⁺ \+ PAA → \[Zn\(H₂O\)₅\(PAA\)\]²⁺ \+ H₂O", "charge-unbalanced equation for –COO⁻ (product is +1, not 2+)"),
        (r"I₃⁻ 가 [^.]{0,30}붙는 에너지", "pre-Rule 17 phrasing 'I₃⁻ 가 붙는 에너지' instead of '접촉'"),
        (r"더 안정한 모양이 남아 있을 수 있다", "paraphrases Rule 8/22 exact phrase '더 낮은 꼴이 남아 있을 수 있다'"),
    ):
        hits = re.findall(pat, day5_txt)
        if hits:
            day5_findings.append({"pattern": pat, "label": label, "count": len(hits), "sample": hits[0]})
    day5_readme = day5_zip["README.txt"].decode("utf-8-sig") if day5_zip else ""
    day5_val_csv = day5_zip["tables/1_values_by_length.csv"].decode("ascii") if day5_zip else ""
    report["part1_wording"]["live_day05"] = {
        "prose_findings": day5_findings,
        "svg_has_asterisk_on_flagged_rows": any("*" in t for s in day5_svgs for t in s["texts"]),
        "readme_has_sege_butneunda": "0.38 eV 세게 붙는 것으로 나온다" in day5_readme,
        "readme_has_sensitivity_note": "달라질 수 있다" in day5_readme,
        "csv_1_values_notes": [row[-1] for row in list(csv.reader(io.StringIO(day5_val_csv)))[1:] if row[-1]],
    }
    print(f"  Day 5 live HTML: {len(day5_findings)} wording hits; Fig 1 SVG has flag asterisk={report['part1_wording']['live_day05']['svg_has_asterisk_on_flagged_rows']}")
    for f in day5_findings:
        print(f"    - {f['label']} (x{f['count']}): {f['sample']!r}")

    # 1B. Exhaustive branch sweep of ALL 5 page makers
    w_all = os.path.join(WORK_TMP, "where_all.json")
    json.dump({k: "—" for k in ("NEXT", "S2", "T2", "S3", "T3", "S4", "T4", "S5", "T5", "S6", "T6")}, open(w_all, "w"))

    # Sweep order_page.py branches
    ALL5 = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}
    order_branches = {
        "both_win": dict(five=ALL5),
        "pending_6th": dict(),
        "coo_only": dict(five=ALL5, acid=dict(e=0.32)),
        "shift038_blocks": dict(five=ALL5, coo=dict(e=-0.05)),
        "rzn139_blocks": dict(five=ALL5, coo=dict(e=-0.45, rz=0.40)),
        "hybrid_blocks": dict(five=ALL5, coo=dict(e=-0.45, hy=0.6)),
        "E_vs_G_blocks": dict(five=ALL5, coo=dict(e=0.40, g=-0.45, rz=0.40)),
        "sulfate_blocks": dict(five=ALL5, bias=0.75),
        "sulfate_hold": dict(five=ALL5, bias=0.10),
        "rr_mm_disagree": dict(five=ALL5, acid=dict(e=0.28, other=0.03)),
        "rr_mm_agree": dict(five=ALL5, coo=dict(e=-0.45, other=0.02), acid=dict(e=0.05, other=0.02), cell=dict(e=0.25)),
        "low_flag_pvdf": dict(five=ALL5, low=("pvdf_w5", "so4_w5_out1")),
        "five_blocks": dict(five={**ALL5, "PAA –COO⁻": 0.5}),
        "five_pvdf_lost": dict(five={**ALL5, "PVDF": None}),
        "pvdf_detaches": dict(five=ALL5, gone=("pvdf",)),
        "pvdf_wins": dict(five={**ALL5, "PVDF": -0.9}, pvdf=dict(e=-1.0)),
    }
    order_sweep = {}
    for bname, kw in order_branches.items():
        rf = os.path.join(WORK_TMP, f"ord_{bname}.json")
        hf = os.path.join(WORK_TMP, f"ord_{bname}.html")
        json.dump(ZR.toy(**kw), open(rf, "w", encoding="utf-8"), ensure_ascii=False)
        p = run_tool("tools/zn/lines/order_page.py", [rf, hf, "2026-12-31", "--day", "6", "--where", w_all])
        raw = open(hf, encoding="utf-8").read() if os.path.exists(hf) else ""
        txt = strip_html(raw)
        order_sweep[bname] = {
            "rc": p.returncode,
            "has_milo_forbidden": "밀어내는지" in txt,
            "has_rule12_disclaimer": "잰 오차의 한계가 아니라" in txt or "버티는지 보는 값" in txt,
            "has_rule13_150deg": "150°" in txt or "150도" in txt,
            "has_charge_bug_eq": "[Zn(H₂O)₆]²⁺ + 바인더 → [Zn(H₂O)₅(바인더)]²⁺ + H₂O" in txt,
            "has_rule23_exact": "이 모델과 탐색 조건에서 PVDF 의 F 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다" in txt,
            "has_rule5_all_5_counts": all(w in txt for w in ("본", "남은", "떨어진", "다른", "실패")),
            "has_sege_butneun": "세게 붙는 것으로 낸다" in txt,
            "has_star_in_tables": "*" in raw[raw.index('<h2 id="checks">'):raw.index('<h2 id="limits">')] if '<h2 id="checks">' in raw else False,
            "has_off_class_on_makim": 'class="off"' in raw,
        }
    report["part1_wording"]["order_page_sweep"] = order_sweep
    print(f"  order_page.py: swept {len(order_sweep)} branches — ALL have '밀어내는지'={all(v['has_milo_forbidden'] for v in order_sweep.values())}, "
          f"Rule12 disclaimer={any(v['has_rule12_disclaimer'] for v in order_sweep.values())}, "
          f"Rule13 150deg={any(v['has_rule13_150deg'] for v in order_sweep.values())}, "
          f"charge-bug eq={all(v['has_charge_bug_eq'] for v in order_sweep.values())}, "
          f"table '*' on low_flag_pvdf={order_sweep['low_flag_pvdf']['has_star_in_tables']}")

    # Sweep chain_page.py branches
    kept2 = make_synthetic_step2_kept(os.path.join(WORK_TMP, "kept2_synth"), include_chain4=True)
    chain_branches = {
        "fix_chain3": dict(),
        "add_chain4_one_over": dict(i33=(-0.22, 0.05)),  # ONLY 1 of 5 (I3 -COOH = -0.08) exceeds 0.05!
        "add_chain4_two_over": dict(ex3=(0.0, -0.52)),
        "fix_after_chain4": dict(ex3=(0.0, -0.52), four=(0.02, -0.50)),
        "sensitive": dict(same=False),
        "low_flagged": dict(low=("i3_paa3rr_m", "paa2r_h")),
        "detached_i3": dict(i33=(-0.16, None), i32=(-0.14, None)),
    }
    chain_sweep = {}
    for bname, kw in chain_branches.items():
        rf = os.path.join(WORK_TMP, f"ch_{bname}.json")
        hf = os.path.join(WORK_TMP, f"ch_{bname}.html")
        json.dump(make_chain_reading(**kw), open(rf, "w", encoding="utf-8"), ensure_ascii=False)
        p = run_tool("tools/zn/lines/chain_page.py", [rf, hf, "2026-12-31", "--day", "5", "--kept", kept2, "--where", w_all])
        raw = open(hf, encoding="utf-8").read() if os.path.exists(hf) else ""
        txt = strip_html(raw)
        chain_sweep[bname] = {
            "rc": p.returncode,
            "has_hana_i_typo": "하나이 " in txt,
            "has_hardcoded_007": "처음에 0.07 eV 어긋나서" in txt,
            "has_butji_anneunda": "붙지 않는다" in txt,
            "has_charge_bug_eq": "[Zn(H₂O)₆]²⁺ + PAA → [Zn(H₂O)₅(PAA)]²⁺ + H₂O" in txt,
            "has_butneun_segi": "붙는 세기" in txt,
        }
    report["part1_wording"]["chain_page_sweep"] = chain_sweep
    print(f"  chain_page.py: swept {len(chain_sweep)} branches — '하나이' typo on 1-over={chain_sweep['add_chain4_one_over']['has_hana_i_typo']}, "
          f"hardcoded 0.07={all(v['has_hardcoded_007'] for v in chain_sweep.values())}, "
          f"'붙지 않는다' on detached_i3={chain_sweep['detached_i3']['has_butji_anneunda']}")

    # Sweep esp_page.py branches
    esp_maps = make_dummy_esp_maps(os.path.join(WORK_TMP, "esp_maps"))
    one_seal = {n: Q.seal_of(n) for n in list(Q.CHAIN_SETS)[:1]}
    esp_branches = {
        "pass_all5": dict(),
        "overlap": dict(f=(-21, -34, -17)),
        "small_diff": dict(f=(-31, -32, -30), a=(-35, -36, -34)),
        "iso002_fail": dict(iso=(-24, -26)),
        "hybrid_fail": dict(hybrid=(-22, -23)),
        "alone_1shape": dict(f=(-21, -21, -21), alone=True),
        "once_paa": dict(once=[("paa_h", "O: COOH, C=O")]),
        "hydroxyl_more_neg_than_CO": dict(hydroxyl=(-42.0, -43.0, -41.0)),  # O-H O (-42) MORE NEGATIVE than C=O (-35)!
    }
    esp_sweep = {}
    for bname, kw in esp_branches.items():
        rf = os.path.join(WORK_TMP, f"esp_{bname}.json")
        hf = os.path.join(WORK_TMP, f"esp_{bname}.html")
        if os.path.exists(hf):
            os.remove(hf)
        d = ZE.toy(**kw)
        json.dump(Q.close(d, ZE.KIND, one_seal), open(rf, "w", encoding="utf-8"), ensure_ascii=False)
        p = run_tool("tools/zn/lines/esp_page.py", [rf, hf, "2026-12-31", "--day", "8", "--where", w_all, "--maps", esp_maps])
        raw = open(hf, encoding="utf-8").read() if os.path.exists(hf) else ""
        txt = strip_html(raw)
        caps = re.findall(r"<figcaption>(.*?)</figcaption>", raw, flags=re.S)
        esp_sweep[bname] = {
            "rc": p.returncode,
            "figcaption_has_0001": any("0.001" in c for c in caps),
            "fig2_caption_has_charge_minus1": (len(caps) >= 2 and ("−1" in caps[1] or "-1" in caps[1] or "charge" in caps[1])),
            "summary_claims_CO_most_neg": "가장 음인 값은 PVDF 의 F 쪽이 −21 kcal/mol, PAA 의 C=O 쪽이 −35 kcal/mol" in txt,
            "table_shows_OH_most_neg": "O–H 의 산소 쪽 −42" in txt,
            "has_rule8_lower_flag": "더 낮은 꼴" in txt or "더 안정한 모양" in txt,
        }
    report["part1_wording"]["esp_page_sweep"] = esp_sweep
    print(f"  esp_page.py: swept {len(esp_sweep)} branches — Fig captions have 0.001={any(v['figcaption_has_0001'] for v in esp_sweep.values())}, "
          f"Fig2 caption states net charge -1={any(v['fig2_caption_has_charge_minus1'] for v in esp_sweep.values())}, "
          f"hydroxyl_more_neg_than_CO FALSE summary={esp_sweep['hydroxyl_more_neg_than_CO']['summary_claims_CO_most_neg']} vs table={esp_sweep['hydroxyl_more_neg_than_CO']['table_shows_OH_most_neg']}")

    # Sweep iodine_page.py branches
    iod_branches = {
        "baseline": dict(),
        "all_tie": dict(i3_zn_paa3rr_m=dict(g=-0.04)),
        "unfavourable": dict(i3_paa3rr_m=dict(e=0.33, g=0.57)),
        "one_detached": dict(gone=("i3_paa3rr_m",)),
        "blind_with_split": dict(blind=("i3_zn_paa3rr_m",), split={"i3_zn_paa3rr_m": 3}),
        "mixed_with_split": dict(mixed=("i3_pvdf",), split={"i3_pvdf": 2}),
        "marked_winner": dict(mark=("zn_paa3rr_m",)),
        "marked_paa_h_winner": dict(mark=("paa3rr_h",)),
        "only_one_main_wins": dict(i3_paa3rr_h=dict(e=-0.20, g=0.05), i3_paa3rr_m=dict(e=-0.19, g=0.08)),
        "i2_pair_wins": dict(i2_paa3rr_m=dict(e=-0.95, g=-0.60)),
        "split_losing_cand": dict(split={"i3_cell": 3}),
    }
    iod_sweep = {}
    for bname, kw in iod_branches.items():
        rf = os.path.join(WORK_TMP, f"iod_{bname}.json")
        hf = os.path.join(WORK_TMP, f"iod_{bname}.html")
        d = ZI.toy(**kw)
        # Ensure mixed_with_split actually carries 갈라진_것=2 on the hold dict too
        if bname == "mixed_with_split":
            d["토막"][0]["결합"]["갈라진_것"] = 2
        if bname == "blind_with_split":
            for t in d["토막"]:
                if t["X"] == "i3" and t["토막"] == "zn_paa3rr_m":
                    t["결합"]["갈라진_것"] = 3
        json.dump(Q.close(d, ZI.KIND, one_seal), open(rf, "w", encoding="utf-8"), ensure_ascii=False)
        p = run_tool("tools/zn/lines/iodine_page.py", [rf, hf, "2026-12-31", "--day", "9", "--where", w_all])
        raw = open(hf, encoding="utf-8").read() if os.path.exists(hf) else ""
        txt = strip_html(raw)
        summary_html = re.search(r'<section class="summary".*?</section>', raw, flags=re.S)
        sum_txt = strip_html("<body>" + summary_html.group(0)) if summary_html else ""
        iod_sweep[bname] = {
            "rc": p.returncode,
            "has_split_count_text": "요오드가 갈라져서 뺐다" in txt,
            "has_rule18_exact_phrase": "가정한 흔들림" in txt,
            "has_rule18_pair_caveat": "더 유리하다" in txt and "흔들어 보는 것" in txt,
            "summary_mentions_i2_pairs": "I₂ 와의 접촉은" in sum_txt,
            "summary_has_flag_on_winner": ("*" in sum_txt or "남아 있을 수" in sum_txt),
            "summary_text": sum_txt,
        }
    report["part1_wording"]["iodine_page_sweep"] = iod_sweep
    print(f"  iodine_page.py: swept {len(iod_sweep)} branches — split count on blind={iod_sweep['blind_with_split']['has_split_count_text']}, "
          f"split count on mixed={iod_sweep['mixed_with_split']['has_split_count_text']}, "
          f"split count on normal={iod_sweep['split_losing_cand']['has_split_count_text']}, "
          f"marked_paa_h_winner summary flagged={iod_sweep['marked_paa_h_winner']['summary_has_flag_on_winner']}, "
          f"i2_pair_wins summary mentions I2 pairs={iod_sweep['i2_pair_wins']['summary_mentions_i2_pairs']}")

    # Sweep strip_page.py (Rule 21 check!) — build toy JSON directly (strip_page.py runs CLI on import!)
    import zn_strip as ZS
    def make_step4_toy(first=(-0.22, -0.20, 0.05, -0.22, -0.11), wide=0.02):
        K4 = ("기체E", "물속E", "물속G", "반지름E", "혼성E")
        far = []
        for line, n0, g in (("바인더 없음", 6, [1.25, 1.31, 1.92, 2.58, 3.93, 4.41]),
                            ("–COO⁻ 있음", 5, [0.74, 0.88, 1.31, 1.72, 2.36])):
            tot = 0.0
            for i, e in enumerate(g):
                r4 = {"줄": line, "물": [n0 - i, n0 - i - 1], **dict.fromkeys(K4, 0.6 + 0.2 * i),
                      "기체E": e, "폭": [0.0, 0.0],
                      "토막_산소": [None, None] if n0 == 6 else [1 if n0 - i > 3 else 2, 1 if n0 - i > 4 else 2]}
                tot += e
                far.append(dict(r4, 누적={"기체E": tot}))
        d4 = {"먼": dict(zip(K4, (-0.5, *first[:4]))), "곁": dict.fromkeys(K4, first[4])}
        return {"세트": "s", "봉인": "0" * 64, "종": [],
                "표": {"먼": far, "곁": [], "첫_단계의_차 (–COO⁻ 있음 − 없음)": d4,
                       "첫_단계_종의_가장_넓은_훑기_폭": wide, "첫_단계의_말": ZS.verdict(d4, wide)}}
    rf4 = os.path.join(WORK_TMP, "step4_rzn.json")
    hf4 = os.path.join(WORK_TMP, "step4_rzn.html")
    json.dump(make_step4_toy(), open(rf4, "w", encoding="utf-8"), ensure_ascii=False)
    p4 = run_tool("tools/zn/lines/strip_page.py", [rf4, hf4, "2026-12-31", "--day", "4", "--where", w_all])
    raw4 = open(hf4, encoding="utf-8").read() if os.path.exists(hf4) else ""
    txt4 = strip_html(raw4)
    report["part1_wording"]["strip_page_rule21"] = {
        "rc": p4.returncode,
        "has_rule21_exact": "용매 모형에 따라 부호가 바뀌어 방향을 정할 수 없었다" in txt4,
        "still_promises_chain3_followup": "카복실기가 셋인 토막으로 첫 물만 한 번 더 확인한다" in txt4,
        "actual_summary_bullet2": re.findall(r"<li>(PAA 의 –COO⁻ .*?)</li>", raw4),
    }
    print(f"  strip_page.py (Rule 21): exact Rule 21 sentence={report['part1_wording']['strip_page_rule21']['has_rule21_exact']}, "
          f"contradictory chain-3 promise={report['part1_wording']['strip_page_rule21']['still_promises_chain3_followup']}")

    # =========================================================================
    # PART 2: RED-TEAM GATE BYPASSES & FAILURE-MODE PROBES (Q1 / P0s)
    # =========================================================================
    print("\n[PART 2] Red-Team Gate, Security & Failure-Mode Probes")
    rt = {}

    # 2.1 Rule 2 bypass in order_page.py, zn_pack.py step3, zn_draw.py fig_against
    kept3_ok = make_synthetic_step3_kept(os.path.join(WORK_TMP, "kept3_rt"))
    valid_s3 = Q.close(ZR.toy(five=ALL5), ZR.KIND, one_seal)
    # Void it via zn_rules.void!
    void_dir = os.path.join(WORK_TMP, "rt_void_s3")
    os.makedirs(void_dir, exist_ok=True)
    f_void = os.path.join(void_dir, "zn_step3_reading_2099_01_01.json")
    Q.dump(f_void, valid_s3)
    voided_files = Q.void(void_dir, "zn_step3_reading_", ZR.KIND, list(one_seal), "덜 끝난 자료로 다시 읽었다")
    # Also create unclosed, wrong-rule, tampered
    f_unclosed = os.path.join(WORK_TMP, "rt_s3_unclosed.json")
    json.dump(ZR.toy(five=ALL5), open(f_unclosed, "w", encoding="utf-8"), ensure_ascii=False)
    f_wrong_rule = os.path.join(WORK_TMP, "rt_s3_wrong_rule.json")
    wr = copy.deepcopy(valid_s3)
    wr["확정"]["규칙"] = "D-2026-12-23-old-rule"
    json.dump(wr, open(f_wrong_rule, "w", encoding="utf-8"), ensure_ascii=False)
    f_tampered = os.path.join(WORK_TMP, "rt_s3_tampered.json")
    tp = copy.deepcopy(valid_s3)
    tp["황산_이온"]["글"] = "TAMPERED POST-SEAL"
    json.dump(tp, open(f_tampered, "w", encoding="utf-8"), ensure_ascii=False)

    s3_bypass = {}
    for label, fpath in (("voided", f_void), ("unclosed", f_unclosed), ("wrong_rule", f_wrong_rule), ("tampered", f_tampered)):
        out_h = os.path.join(WORK_TMP, f"rt_ord_{label}.html")
        p_ord = run_tool("tools/zn/lines/order_page.py", [fpath, out_h, "2099-01-01", "--day", "6", "--where", w_all])
        # zn_pack.step3
        try:
            rec3 = ZP.step3(os.path.relpath(fpath, "/"), os.path.relpath(kept3_ok, "/"), "2099-01-01", root="/")
            pack_ok = len(ZP.files(rec3, root="/")) > 0
        except Exception as e:
            pack_ok = f"REFUSED: {e}"
        # zn_draw.fig_against
        d_one = os.path.join(WORK_TMP, f"rt_draw_{label}")
        os.makedirs(d_one, exist_ok=True)
        shutil.copy(fpath, os.path.join(d_one, "zn_step3_reading_2099_01_01.json"))
        try:
            svg_a = ZD.fig_against(where=d_one)
            draw_ok = "<svg" in svg_a
        except Exception as e:
            draw_ok = f"REFUSED: {e}"
        # Confirm zn_rules.accept WOULD refuse it
        try:
            Q.accept(fpath, ZR.KIND)
            rules_refused = False
        except Q.Refuse as e:
            rules_refused = str(e)
        s3_bypass[label] = {
            "zn_rules_accept_refuses": rules_refused,
            "order_page_rc": p_ord.returncode,
            "zn_pack_step3_accepted": pack_ok,
            "zn_draw_fig_against_accepted": draw_ok,
        }
    rt["probe_2_1_rule2_step3_bypass"] = {"voided_by_zn_rules": voided_files, "results": s3_bypass}
    print("  [P2.1] Rule 2 Step 3 Bypass (voided/unclosed/wrong_rule/tampered):")
    for k, v in s3_bypass.items():
        print(f"    - {k}: order_page rc={v['order_page_rc']}, zn_pack={v['zn_pack_step3_accepted']}, zn_draw={v['zn_draw_fig_against_accepted']} (zn_rules would refuse: {v['zn_rules_accept_refuses']})")

    # Held reading {"말": "아직 — ...", "까닭": [...]} to order_page.py & zn_pack.py step3
    f_held_s3 = os.path.join(WORK_TMP, "rt_s3_held.json")
    json.dump({"말": "아직 — 안 끝난 종 1 개", "까닭": ["pvdf (다음 pvdf__A1_opt)"]}, open(f_held_s3, "w", encoding="utf-8"), ensure_ascii=False)
    p_held_ord = run_tool("tools/zn/lines/order_page.py", [f_held_s3, os.path.join(WORK_TMP, "rt_held.html"), "2099-01-01", "--day", "6", "--where", w_all])
    try:
        ZP.step3(os.path.relpath(f_held_s3, "/"), os.path.relpath(kept3_ok, "/"), "2099-01-01", root="/")
        held_pack_err = "UNEXPECTED_OK"
    except Exception as e:
        held_pack_err = f"{type(e).__name__}: {e}"
    rt["probe_2_1b_held_s3_crash"] = {
        "order_page_rc": p_held_ord.returncode,
        "order_page_stderr_last": p_held_ord.stderr.strip().splitlines()[-1] if p_held_ord.stderr.strip() else "",
        "zn_pack_step3_exc": held_pack_err,
    }
    print(f"  [P2.1b] Held Step 3 JSON: order_page={rt['probe_2_1b_held_s3_crash']['order_page_stderr_last']!r}, zn_pack={held_pack_err!r}")

    # 2.2 Rule 5 violation in order_page.py (mixed 다른_꼴 & 실패 accepted as FELL!)
    f_mix_fell = os.path.join(WORK_TMP, "rt_s3_mix_fell.json")
    d_mf = ZR.toy(five=ALL5, gone=("pvdf",))
    d_mf["바인더"]["PVDF"]["떨어짐"]["pvdf"] = {"본_것": 12, "남은_것": 0, "떨어진_것": 5, "다른_꼴": 4, "실패": 3}
    json.dump(d_mf, open(f_mix_fell, "w", encoding="utf-8"), ensure_ascii=False)
    h_mf = os.path.join(WORK_TMP, "rt_s3_mix_fell.html")
    p_mf = run_tool("tools/zn/lines/order_page.py", [f_mix_fell, h_mf, "2099-01-01", "--day", "6", "--where", w_all])
    txt_mf = strip_html(open(h_mf, encoding="utf-8").read()) if os.path.exists(h_mf) else ""
    rt["probe_2_2_rule5_mixed_fell"] = {
        "rc": p_mf.returncode,
        "emitted_FELL_despite_7_non_detached": "이 모델과 탐색 조건에서 PVDF 의 F 가 물 한 분자를 대신한 안정한 첫 배위권 구조를 찾지 못했다" in txt_mf,
        "counted_sentence": re.findall(r"이완해 본 구조 12개 가운데[^.]+", txt_mf)[:1],
    }
    print(f"  [P2.2] Rule 5 mixed failure in order_page.py: rc={p_mf.returncode}, emitted_FELL={rt['probe_2_2_rule5_mixed_fell']['emitted_FELL_despite_7_non_detached']}, text={rt['probe_2_2_rule5_mixed_fell']['counted_sentence']}")

    # 2.3 zn_pack.py weaker validation than page makers (step2, step5, step6)
    # step2: 3->4 exceeds 0.05 ("사용자에게 묻는다")
    f_c4_ask = os.path.join(WORK_TMP, "rt_c4_ask.json")
    json.dump(make_chain_reading(ex3=(0.0, -0.52), four=(0.08, -0.52)), open(f_c4_ask, "w", encoding="utf-8"), ensure_ascii=False)
    p_cp_ask = run_tool("tools/zn/lines/chain_page.py", [f_c4_ask, os.path.join(WORK_TMP, "rt_c4_ask.html"), "2099-01-01", "--day", "6", "--kept", kept2, "--where", w_all])
    try:
        r2_ask = ZP.step2(os.path.relpath(f_c4_ask, "/"), os.path.relpath(kept2, "/"), "2099-01-01", root="/")
        f2_ask = ZP.files(r2_ask, root="/")
        s2_pack_ok = len(f2_ask)
    except Exception as e:
        s2_pack_ok = f"REFUSED: {e}"

    # step5: PVDF more negative than PAA (esp_page refuses, zn_pack.step5 accepts!)
    d_e5_pvdf = ZE.toy(a=(-15.0, -16.0, -14.0), iso=(-16.0, -24.0), hybrid=(-14.0, -23.0))
    kept5_pvdf = make_synthetic_step5_kept(os.path.join(WORK_TMP, "kept5_pvdf"), d_e5_pvdf)
    f_e5_pvdf = os.path.join(WORK_TMP, "rt_e5_pvdf.json")
    json.dump(Q.close(d_e5_pvdf, ZE.KIND, one_seal), open(f_e5_pvdf, "w", encoding="utf-8"), ensure_ascii=False)
    p_ep_pvdf = run_tool("tools/zn/lines/esp_page.py", [f_e5_pvdf, os.path.join(WORK_TMP, "rt_e5_pvdf.html"), "2099-01-01", "--day", "8", "--where", w_all, "--maps", esp_maps])
    try:
        r5_pvdf = ZP.step5(os.path.relpath(f_e5_pvdf, "/"), os.path.relpath(kept5_pvdf, "/"), "2099-01-01", root="/")
        f5_pvdf = ZP.files(r5_pvdf, root="/")
        s5_pack_ok = len(f5_pvdf)
    except Exception as e:
        s5_pack_ok = f"REFUSED: {e}"

    # step6: old=0.005, SMD18_차=-0.05, broken=("cell",) — iodine_page refuses all 3, zn_pack.step6 accepts!
    kept6_ok = os.path.join(WORK_TMP, "kept6_rt")
    ZI.toy_kept(kept6_ok)
    s6_mismatch = {}
    for case, kw, mod in (
        ("old_gt_0001", dict(old=0.005), None),
        ("smd18_diff_gt_001", dict(), lambda d: d["SMD18_차_eV"].update(cell=-0.05)),
        ("broken_s8_hold", dict(broken=("cell",)), None),
    ):
        d6 = ZI.toy(**kw)
        if mod:
            mod(d6)
        f6 = os.path.join(WORK_TMP, f"rt_s6_{case}.json")
        json.dump(Q.close(d6, ZI.KIND, one_seal), open(f6, "w", encoding="utf-8"), ensure_ascii=False)
        p_ip = run_tool("tools/zn/lines/iodine_page.py", [f6, os.path.join(WORK_TMP, f"rt_s6_{case}.html"), "2099-01-01", "--day", "9", "--where", w_all])
        try:
            r6 = ZP.step6(os.path.relpath(f6, "/"), os.path.relpath(kept6_ok, "/"), "2099-01-01", root="/")
            f6_out = ZP.files(r6, root="/")
            pk6 = len(f6_out)
        except Exception as e:
            pk6 = f"REFUSED: {e}"
        s6_mismatch[case] = {"iodine_page_rc": p_ip.returncode, "iodine_page_err": (p_ip.stderr + p_ip.stdout).strip(), "zn_pack_step6_files": pk6}

    rt["probe_2_3_zn_pack_weaker_gates"] = {
        "step2_ask_user": {"chain_page_rc": p_cp_ask.returncode, "zn_pack_step2_files": s2_pack_ok},
        "step5_pvdf_wins": {"esp_page_rc": p_ep_pvdf.returncode, "zn_pack_step5_files": s5_pack_ok},
        "step6_cases": s6_mismatch,
    }
    print(f"  [P2.3] zn_pack weaker validation: step2 ask_user (page rc={p_cp_ask.returncode}, pack files={s2_pack_ok}); "
          f"step5 pvdf_wins (page rc={p_ep_pvdf.returncode}, pack files={s5_pack_ok}); "
          f"step6 cases={ {k: (v['iodine_page_rc'], v['zn_pack_step6_files']) for k, v in s6_mismatch.items()} }")

    # 2.4 esp_page.py unescaped HTML injection + missing ready class on "끝"
    w_xss = os.path.join(WORK_TMP, "where_xss.json")
    json.dump({"NEXT": '<b>RAW_HTML</b>', "S3": "끝남", "T3": "끝", "S4": "—", "T4": "—", "S6": "—", "T6": "—"}, open(w_xss, "w"))
    f_e5_ok = os.path.join(WORK_TMP, "rt_e5_ok.json")
    json.dump(Q.close(ZE.toy(), ZE.KIND, one_seal), open(f_e5_ok, "w", encoding="utf-8"), ensure_ascii=False)
    h_e5_xss = os.path.join(WORK_TMP, "rt_e5_xss.html")
    p_e5_xss = run_tool("tools/zn/lines/esp_page.py", [f_e5_ok, h_e5_xss, "2099-01-01", "--day", "8", "--where", w_xss, "--maps", esp_maps])
    raw_xss = open(h_e5_xss, encoding="utf-8").read() if os.path.exists(h_e5_xss) else ""
    rt["probe_2_4_esp_unescaped_and_ready_bug"] = {
        "rc": p_e5_xss.returncode,
        "unescaped_raw_html_injected": "<b>RAW_HTML</b>" in raw_xss,
        "T3_end_missing_ready_class": '<td class="state">끝</td>' in raw_xss,
    }
    print(f"  [P2.4] esp_page.py: unescaped HTML injected={rt['probe_2_4_esp_unescaped_and_ready_bug']['unescaped_raw_html_injected']}, "
          f"T3='끝' missing ready class={rt['probe_2_4_esp_unescaped_and_ready_bug']['T3_end_missing_ready_class']}")

    # 2.5 Silent overwrite behavior across all 5 page makers
    overwrite_res = {}
    for nm, cmd_fn in (
        ("order_page.py", lambda out: run_tool("tools/zn/lines/order_page.py", [f_unclosed, out, "2099-01-01", "--day", "6", "--where", w_all])),
        ("chain_page.py", lambda out: run_tool("tools/zn/lines/chain_page.py", [os.path.join(WORK_TMP, "ch_fix_chain3.json"), out, "2099-01-01", "--day", "5", "--kept", kept2, "--where", w_all])),
        ("iodine_page.py", lambda out: run_tool("tools/zn/lines/iodine_page.py", [os.path.join(WORK_TMP, "iod_baseline.json"), out, "2099-01-01", "--day", "9", "--where", w_all])),
        ("strip_page.py", lambda out: run_tool("tools/zn/lines/strip_page.py", [rf4, out, "2099-01-01", "--day", "4", "--where", w_all])),
        ("esp_page.py", lambda out: run_tool("tools/zn/lines/esp_page.py", [f_e5_ok, out, "2099-01-01", "--day", "8", "--where", w_all, "--maps", esp_maps])),
    ):
        sentinel = os.path.join(WORK_TMP, f"ow_{nm}.html")
        open(sentinel, "w").write("EXISTING_SENTINEL")
        p_ow = cmd_fn(sentinel)
        overwrite_res[nm] = {"rc": p_ow.returncode, "overwrote_existing": open(sentinel).read() != "EXISTING_SENTINEL"}
    rt["probe_2_5_silent_overwrite"] = overwrite_res
    print(f"  [P2.5] Silent overwrite of existing HTML: { {k: v['overwrote_existing'] for k, v in overwrite_res.items()} }")

    # 2.6 day_page.sh sandboxed failure-mode tests (completely isolated fake repo in WORK_TMP)
    fake_repo = os.path.join(WORK_TMP, "fake_day_page_repo")
    for sub in ("tools/zn/lines", "tools/design", "db/properties", "db/structures", "docs/collab", "w1", "w2", "out"):
        os.makedirs(os.path.join(fake_repo, sub), exist_ok=True)
    # Stub all python tools just like day_page.sh's own selftest, plus configurable failure & call logging
    stub_body = """import os, sys  # zn_rules
a = sys.argv[1:]
open(r'{log}', 'a').write(os.path.basename(__file__) + ' ' + ' '.join(a) + '\\n')
if os.environ.get('STUB_FAIL') == os.path.basename(__file__):
    print('SIMULATED_FAILURE', file=sys.stderr)
    sys.exit(2)
if '--json' in a:
    open(a[a.index('--json') + 1], 'w').write('{{}}')
if a and a[0] == 'keep':
    dest = a[a.index('--to') + 1] if '--to' in a else a[1] if 'order_page' in __file__ else a[-1]
    os.makedirs(dest, exist_ok=True)
if '--day' in a:
    open(a[1], 'w').write('<html>partial</html>')
print('stub_ok', os.path.basename(__file__))
""".format(log=os.path.join(fake_repo, "calls.log"))
    for x in ("zn_strip", "zn_funnel", "zn_again", "zn_chain", "zn_bind", "zn_rank", "zn_iodine", "zn_esp", "zn_draw", "zn_pack",
              "lines/shortlist_check", "lines/strip_page", "lines/chain_page", "lines/order_page", "lines/iodine_page", "lines/esp_page"):
        open(os.path.join(fake_repo, "tools/zn", x + ".py"), "w").write(stub_body)
    # Make ai_tell_check.js fail with exit 1!
    open(os.path.join(fake_repo, "tools/design/ai_tell_check.js"), "w").write("console.error('DESIGN_FAIL'); process.exit(1);\n")
    # Seed valid step4 & step2 readings PLUS a newer VOIDED step2 reading!
    open(os.path.join(fake_repo, "db/properties/zn_step4_reading_2099_01_01.json"), "w").write("{}")
    open(os.path.join(fake_repo, "db/properties/zn_step2_chain_reading_2099_01_02.json"), "w").write('{"확정": {}}')
    open(os.path.join(fake_repo, "db/properties/zn_step2_chain_reading_2099_01_03.json"), "w").write('{"무효": {"까닭": "bad"}}')
    fake_w = os.path.join(fake_repo, "w.json")
    open(fake_w, "w").write("{}")
    day_sh = os.path.join(REPO, "tools/zn/lines/day_page.sh")

    def run_day_sh(args, extra_env=None):
        open(os.path.join(fake_repo, "calls.log"), "w").close()
        env = dict(os.environ, ROOT=fake_repo, OUT=os.path.join(fake_repo, "out"), SHOTS="0")
        if extra_env:
            env.update(extra_env)
        p = subprocess.run(["bash", day_sh, *args], capture_output=True, text=True, env=env)
        calls = open(os.path.join(fake_repo, "calls.log")).read().splitlines()
        return p.returncode, p.stdout + p.stderr, calls

    # (a) DN=08 octal bug
    rc_oct, out_oct, _ = run_day_sh(["step4", "2099-01-08", "08", fake_w, f"zn_step4_x={fake_repo}/w1"])
    # (b) Mid-pipeline failure (zn_draw.py fails during order) -> check leftover dirty files
    rc_mid, out_mid, calls_mid = run_day_sh(
        ["order", "2099-01-10", "6", fake_w, f"zn_step3a_x={fake_repo}/w1", f"zn_step3b_x={fake_repo}/w2"],
        extra_env={"STUB_FAIL": "zn_draw.py"},
    )
    dirty_leftovers = [
        p for p in (
            "db/properties/zn_step3a_reading_2099_01_10.json",
            "db/properties/zn_step3_reading_2099_01_10.json",
            "db/structures/zn_step3_relaxed_2099_01_10",
            "docs/collab/zn_day06_2099_01_10.html",
        ) if os.path.exists(os.path.join(fake_repo, p))
    ]
    # Check which chain reading day_page.sh passed to zn_bind/zn_rank!
    picked_chain = [c for c in calls_mid if "--chain" in c]
    # (c) step4 with comma-separated extra work dirs -> check strip_page.py keep gets only w1
    rc_s4w, out_s4w, calls_s4w = run_day_sh(["step4", "2099-01-11", "7", fake_w, f"zn_step4_x={fake_repo}/w1,{fake_repo}/w2"])
    # (d) Real order_page.py docstring grep check
    op_real = open(os.path.join(REPO, "tools/zn/lines/am10/order_page.py"), encoding="utf-8").read().splitlines()
    zn_rules_lines = [(i + 1, line) for i, line in enumerate(op_real) if "zn_rules" in line]

    rt["probe_2_6_day_page_sh"] = {
        "octal_DN08": {"rc": rc_oct, "output": out_oct.strip()},
        "mid_pipeline_fail_dirty_leftovers": {"rc": rc_mid, "dirty_files": dirty_leftovers},
        "picked_voided_chain_reading": {"calls": picked_chain, "picked_2099_01_03_voided": any("2099_01_03" in c for c in picked_chain)},
        "step4_multi_work_keep_bug": {
            "rc": rc_s4w,
            "zn_strip_call": calls_s4w[0] if calls_s4w else "",
            "strip_page_keep_call": calls_s4w[1] if len(calls_s4w) > 1 else "",
            "ai_tell_exit1_swallowed_rc0": rc_s4w == 0 and "DESIGN_FAIL" in out_s4w,
        },
        "order_page_zn_rules_occurrences": zn_rules_lines,
    }
    print(f"  [P2.6] day_page.sh sandbox tests:")
    print(f"    - DN=08 octal crash: rc={rc_oct}, out={out_oct.strip()!r}")
    print(f"    - Mid-pipeline zn_draw fail leftovers ({len(dirty_leftovers)}): {dirty_leftovers}")
    print(f"    - Voided chain reading picked by ls|tail: {rt['probe_2_6_day_page_sh']['picked_voided_chain_reading']['picked_2099_01_03_voided']}")
    print(f"    - step4 keep drops w2: keep='{calls_s4w[1] if len(calls_s4w) > 1 else ''}' vs read='{calls_s4w[0] if calls_s4w else ''}'")
    print(f"    - ai_tell_check.js exit 1 swallowed (day_page rc=0): {rt['probe_2_6_day_page_sh']['step4_multi_work_keep_bug']['ai_tell_exit1_swallowed_rc0']}")
    print(f"    - order_page.py 'zn_rules' lines (ONLY docstring!): {zn_rules_lines}")

    report["part2_redteam"] = rt

    # =========================================================================
    # PART 3: Q8 UNSEPARATED PVDF VS PAA FULL RENDERING SUITE
    # =========================================================================
    print("\n[PART 3] Rendering Q8 Unseparated PVDF vs PAA Scenarios -> <HH_OUT>/rendered/")
    q8_summary = {}

    w_q8_ord = os.path.join(WORK_TMP, "where_q8_ord.json")
    json.dump({
        "NEXT": "요오드종 (I₂ · I₃⁻) 이 바인더에 닿는 계산을 읽는다.",
        "S2": "반복 단위 셋으로 정했다",
        "S4": "용매 모형에 따라 방향이 갈려 멈췄다", "T4": "끝",
        "S5": "계산 중", "T5": "1월 6일쯤",
        "S6": "계산 중", "T6": "1월 8일쯤",
    }, open(w_q8_ord, "w", encoding="utf-8"), ensure_ascii=False)

    q8_order_scenarios = [
        ("a1_below_thr", dict(five=ALL5, coo=dict(e=0.30), acid=dict(e=0.32), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
        ("a2_hybrid_fail", dict(five=ALL5, coo=dict(e=-0.45, hy=0.60), acid=dict(e=0.05, hy=0.60), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
        ("a3_rzn139_fail", dict(five=ALL5, coo=dict(e=-0.45, rz=0.40), acid=dict(e=0.05, rz=0.40), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
        ("a4_shift038_fail", dict(five=ALL5, coo=dict(e=-0.05), acid=dict(e=0.32), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
        ("a5_sulfate_fail", dict(five=ALL5, bias=0.75, acid=dict(e=0.32)), (), ()),
        ("a6a_five_plus_one_flips", dict(five={**ALL5, "PAA –COO⁻": 0.50, "PAA –COOH": 0.50}, coo=dict(e=-0.45), acid=dict(e=0.05), pvdf=dict(e=0.35)), (), ("paa3rr_m_w4_out1", "paa3rr_h_w4_out1", "pvdf_w4_out1", "cell_w4_out1")),
        ("a6b_five_plus_one_pvdf_lost", dict(five={**ALL5, "PVDF": None}, coo=dict(e=-0.45), acid=dict(e=0.05), pvdf=dict(e=0.35)), (), ("paa3rr_m_w4_out1", "paa3rr_h_w4_out1", "cell_w4_out1")),
        ("a7_five_plus_one_pending", dict(coo=dict(e=-0.45), acid=dict(e=0.05), pvdf=dict(e=0.35)), (), ()),
        ("b_pvdf_detaches", dict(five=ALL5, gone=("pvdf",)), ("pvdf_w5",), ()),
        ("c_paa_rr_mm_disagree", dict(five=ALL5, coo=dict(e=-0.45, other=0.02), acid=dict(e=0.28, other=0.03), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
        ("c2_both_paa_rr_mm_disagree", dict(five=ALL5, coo=dict(e=-0.10, other=0.04, w=0.04), acid=dict(e=0.28, other=0.03), pvdf=dict(e=0.35), cell=dict(e=0.12)), (), ()),
    ]

    for sc_name, kw, gone_kept, inc_five in q8_order_scenarios:
        sc_dir = os.path.join(RENDER_DIR, sc_name)
        os.makedirs(sc_dir, exist_ok=True)
        rdir = os.path.join(sc_dir, "reading")
        kdir = os.path.join(sc_dir, "zn_step3_relaxed_2026_12_31")
        os.makedirs(rdir, exist_ok=True)
        make_synthetic_step3_kept(kdir, gone=gone_kept, include_five=inc_five)
        d = Q.close(ZR.toy(**kw), ZR.KIND, one_seal)
        rf = os.path.join(rdir, "zn_step3_reading_2026_12_31.json")
        json.dump(d, open(rf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        hf = os.path.join(sc_dir, f"{sc_name}.html")
        p = run_tool("tools/zn/lines/order_page.py", [rf, hf, "2026-12-31", "--day", "6", "--where", w_q8_ord])
        assert p.returncode == 0, f"{sc_name} failed: {p.stderr} {p.stdout}"
        rec3 = ZP.step3(os.path.relpath(rf, "/"), os.path.relpath(kdir, "/"), "2026-12-31", root="/")
        fill_order_page_local(hf, rdir, sc_dir, rec3, "/")
        unpack_zip_to(hf, os.path.join(sc_dir, "pack"))
        raw = open(hf, encoding="utf-8").read()
        sum_m = re.search(r'<section class="summary".*?</section>', raw, flags=re.S)
        sum_txt = strip_html("<body>" + sum_m.group(0)) if sum_m else ""
        # Inspect Figure 2 (against) SVG
        fig2_m = re.search(r"<!-- zn_draw:against -->(.*?)<!-- /zn_draw -->", raw, flags=re.S)
        fig2_svg = fig2_m.group(1) if fig2_m else ""
        teal_dots = re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="6" fill="#0d9488"', fig2_svg)
        fig2_labels = extract_svg_texts(fig2_svg)
        # Inspect #checks and #pairs tables
        chk_m = re.search(r'<h2 id="checks">.*?</table>', raw, flags=re.S)
        chk_txt = strip_html("<body>" + chk_m.group(0)) if chk_m else ""
        pairs_m = re.search(r'<h2 id="pairs">.*?</table>', raw, flags=re.S)
        pairs_rows = [strip_html("<body>" + tr) for tr in re.findall(r"<tr>.*?</tr>", pairs_m.group(0), flags=re.S)] if pairs_m else []
        p1_csv = open(os.path.join(sc_dir, "pack/tables/1_pairs.csv")).read()
        q8_summary[sc_name] = {
            "html": hf,
            "h1": strip_html("<body>" + (re.search(r"<h1>.*?</h1>", raw, flags=re.S) or [""])[0]),
            "summary_found": re.findall(r"<strong>나온 것\.</strong> (.*?)</p>", raw, flags=re.S),
            "fig2_teal_dot_count": len(teal_dots),
            "fig2_aria": fig2_labels[0]["aria"] if fig2_labels else [],
            "checks_makim_count": chk_txt.count("막힘"),
            "pairs_rows": pairs_rows[1:],
            "csv_1_pairs_pvdf_rows": [r for r in list(csv.reader(io.StringIO(p1_csv)))[1:] if "PVDF" in r[:2]],
        }
        print(f"  Rendered {sc_name:28s} | teal dots={len(teal_dots)} | checks 막힘={chk_txt.count('막힘')} | found={q8_summary[sc_name]['summary_found'][0][:90]}...")

    # Scenario d1: Held Step 3 (missing width / incomplete)
    sc_d1 = os.path.join(RENDER_DIR, "d1_order_held_missing_width")
    os.makedirs(sc_d1, exist_ok=True)
    f_d1 = os.path.join(sc_d1, "zn_step3_reading_held.json")
    json.dump({"말": "아직 — 손으로 본다", "까닭": ["pvdf: 훑기 폭을 못 쟀다 (묶음 B 에 남은 구조가 없다)"]}, open(f_d1, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    p_d1 = run_tool("tools/zn/lines/order_page.py", [f_d1, os.path.join(sc_d1, "d1.html"), "2026-12-31", "--day", "6", "--where", w_q8_ord])
    q8_summary["d1_order_held_missing_width"] = {"order_page_rc": p_d1.returncode, "stderr": p_d1.stderr.strip()}
    print(f"  Rendered d1_order_held_missing_width  | order_page rc={p_d1.returncode} ({p_d1.stderr.strip().splitlines()[-1]})")

    # Scenario d2: Step 6 iodine_page.py (unseparated + detached + blind + mixed + Rule 18 blocked)
    sc_d2 = os.path.join(RENDER_DIR, "d2_iodine_unseparated_and_held")
    os.makedirs(sc_d2, exist_ok=True)
    rdir6 = os.path.join(sc_d2, "reading")
    kdir6 = os.path.join(sc_d2, "zn_step6_relaxed_2026_12_31")
    os.makedirs(rdir6, exist_ok=True)
    ZI.toy_kept(kdir6, gone=("i3_paa3rr_m",))
    d6_q8 = ZI.toy(
        gone=("i3_paa3rr_m",),
        blind=("i3_zn_paa3rr_m",),
        mixed=("i2_pvdf",),
        i3_pvdf=dict(e=-0.22, g=0.08),
        i3_paa3rr_h=dict(e=-0.24, g=0.06),
        i2_paa3rr_m=dict(e=-0.60, g=-0.30),  # blocked by Rule 18 0.38 shift!
        mark=("i3_paa3rr_h",),
        split={"i3_cell": 2},
    )
    rf6 = os.path.join(rdir6, "zn_step6_reading_2026_12_31.json")
    json.dump(Q.close(d6_q8, ZI.KIND, one_seal), open(rf6, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hf6 = os.path.join(sc_d2, "d2_iodine_unseparated_and_held.html")
    w_q8_i6 = os.path.join(WORK_TMP, "where_q8_i6.json")
    json.dump({"NEXT": "실험 결과와 맞대 본다.", "S3": "끝", "T3": "끝", "S4": "끝", "T4": "끝", "S5": "끝", "T5": "끝"}, open(w_q8_i6, "w", encoding="utf-8"), ensure_ascii=False)
    p6 = run_tool("tools/zn/lines/iodine_page.py", [rf6, hf6, "2026-12-31", "--day", "9", "--where", w_q8_i6])
    assert p6.returncode == 0, f"d2 iodine failed: {p6.stderr} {p6.stdout}"
    rec6 = ZP.step6(os.path.relpath(rf6, "/"), os.path.relpath(kdir6, "/"), "2026-12-31", root="/")
    fill_iodine_page_local(hf6, rdir6, sc_d2, rec6, "/")
    unpack_zip_to(hf6, os.path.join(sc_d2, "pack"))
    raw6 = open(hf6, encoding="utf-8").read()
    q8_summary["d2_iodine_unseparated_and_held"] = {
        "html": hf6,
        "summary_found": re.findall(r"<strong>나온 것\.</strong> (.*?)</p>", raw6, flags=re.S),
        "held_iodide_svg_present": "<svg" in (re.search(r"<!-- zn_draw:held_iodide -->(.*?)<!-- /zn_draw -->", raw6, flags=re.S) or [""])[0],
    }
    print(f"  Rendered d2_iodine_unseparated_and_held | found={q8_summary['d2_iodine_unseparated_and_held']['summary_found'][0][:90]}...")

    # Scenario d3: Step 5 esp_page.py (overlap + 1-shape Rule 20)
    sc_d3 = os.path.join(RENDER_DIR, "d3_esp_unseparated_and_one_shape")
    os.makedirs(sc_d3, exist_ok=True)
    d5_q8 = ZE.toy(f=(-21.0, -34.0, -17.0), once=[("paa_h", "O: COOH, C=O")])
    kdir5 = make_synthetic_step5_kept(os.path.join(sc_d3, "zn_step5_esp_2026_12_31"), d5_q8)
    rf5 = os.path.join(sc_d3, "zn_step5_reading_2026_12_31.json")
    json.dump(Q.close(d5_q8, ZE.KIND, one_seal), open(rf5, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hf5 = os.path.join(sc_d3, "d3_esp_unseparated_and_one_shape.html")
    w_q8_e5 = os.path.join(WORK_TMP, "where_q8_e5.json")
    json.dump({"NEXT": "요오드종 계산을 읽는다.", "S3": "끝", "T3": "끝", "S4": "끝", "T4": "끝", "S6": "계산 중", "T6": "1월 8일쯤"}, open(w_q8_e5, "w", encoding="utf-8"), ensure_ascii=False)
    p5 = run_tool("tools/zn/lines/esp_page.py", [rf5, hf5, "2026-12-31", "--day", "8", "--where", w_q8_e5, "--maps", esp_maps])
    assert p5.returncode == 0, f"d3 esp failed: {p5.stderr} {p5.stdout}"
    rec5 = ZP.step5(os.path.relpath(rf5, "/"), os.path.relpath(kdir5, "/"), "2026-12-31", root="/")
    ZP.fill(rec5, hf5, root="/")
    unpack_zip_to(hf5, os.path.join(sc_d3, "pack"))
    raw5 = open(hf5, encoding="utf-8").read()
    q8_summary["d3_esp_unseparated_and_one_shape"] = {
        "html": hf5,
        "summary_found": re.findall(r"<strong>나온 것\.</strong> (.*?)</p>", raw5, flags=re.S),
    }
    print(f"  Rendered d3_esp_unseparated_and_one_shape | found={q8_summary['d3_esp_unseparated_and_one_shape']['summary_found'][0][:90]}...")

    report["part3_q8"] = q8_summary

    # =========================================================================
    # PART 4: EXACT 1-INDEXED LINE-NUMBER VERIFICATION IN CANONICAL REPO
    # =========================================================================
    print("\n[PART 4] Exact 1-indexed line-number verification in <HH_REPO>")
    targets = [
        ("tools/zn/lines/am10/order_page.py", "개정 10 의 규칙 = zn_rules"),
        ("tools/zn/lines/am10/order_page.py", "r = json.load(open(a.reading"),
        ("tools/zn/lines/am10/order_page.py", "if s[\"남은_것\"] or"),
        ("tools/zn/lines/am10/order_page.py", "rest = [f\"{w} {s[q]}개\""),
        ("tools/zn/lines/am10/order_page.py", "표지를 하나 붙인다"),
        ("tools/zn/lines/am10/order_page.py", "col = {k: {n: (x, y)"),
        ("tools/zn/lines/am10/order_page.py", "밀어내는지"),
        ("tools/zn/lines/am10/order_page.py", "[Zn(H₂O)₆]²⁺ + 바인더 → [Zn(H₂O)₅(바인더)]²⁺ + H₂O"),
        ("tools/zn/lines/am10/order_page.py", "세게 붙는 것으로 낸다"),
        ("tools/zn/lines/am10/order_page.py", "open(a.out, \"w\""),
        ("tools/zn/lines/am10/chain_page.py", "{HAN[len(over)]}이"),
        ("tools/zn/lines/am10/chain_page.py", "처음에 0.07 eV 어긋나서"),
        ("tools/zn/lines/am10/chain_page.py", "음수가 클수록 잘 붙는다"),
        ("tools/zn/lines/am10/chain_page.py", "붙는 세기와"),
        ("tools/zn/lines/am10/chain_page.py", "[Zn(H₂O)₆]²⁺ + PAA → [Zn(H₂O)₅(PAA)]²⁺ + H₂O"),
        ("tools/zn/lines/am10/chain_page.py", "붙지 않는다"),
        ("tools/zn/lines/am10/chain_page.py", "더 안정한 모양이 남아 있을 수 있다"),
        ("tools/zn/lines/am10/esp_page.py", "가장 음인 값은 PVDF 의 F 쪽이"),
        ("tools/zn/lines/am10/esp_page.py", "Figure 1."),
        ("tools/zn/lines/am10/esp_page.py", "Figure 2."),
        ("tools/zn/lines/am10/esp_page.py", "반복 단위 셋으로 정했다"),
        ("tools/zn/lines/am10/esp_page.py", "t = t.replace(f\"@@{k}@@\", W[k])"),
        ("tools/zn/lines/am10/esp_page.py", "if os.path.exists(out):"),
        ("tools/zn/lines/am10/iodine_page.py", "if k == I.HOLD:"),
        ("tools/zn/lines/am10/iodine_page.py", "if b.get(\"갈라진_것\"):"),
        ("tools/zn/lines/am10/iodine_page.py", "vs = [(q, P[\"i3\", \"pvdf\", q])"),
        ("tools/zn/lines/am10/iodine_page.py", "main = \"\".join"),
        ("tools/zn/lines/am10/iodine_page.py", "요오드에서 잰 어긋남은 아니다"),
        ("tools/zn/lines/am10/iodine_page.py", "반복 단위 셋으로 정했다"),
        ("tools/zn/lines/am10/zn_pack.py", "def step4("),
        ("tools/zn/lines/am10/zn_pack.py", "def step2("),
        ("tools/zn/lines/am10/zn_pack.py", "def step3("),
        ("tools/zn/lines/am10/zn_pack.py", "def tables3("),
        ("tools/zn/lines/am10/zn_pack.py", "no value, a binder leaves"),
        ("tools/zn/lines/am10/zn_pack.py", "def step5("),
        ("tools/zn/lines/am10/zn_pack.py", "def step6("),
        ("tools/zn/lines/am10/zn_pack.py", "def tables6("),
        ("tools/zn/lines/am10/zn_draw.py", "def fig_chain("),
        ("tools/zn/lines/am10/zn_draw.py", "def order_reading("),
        ("tools/zn/lines/am10/zn_draw.py", "def fig_against("),
        ("tools/zn/lines/strip_page.py", "PAA 의 –COO⁻ 가 이것을 돕는지는 아직 모른다"),
        ("tools/zn/lines/strip_page.py", "카복실기가 셋인 토막으로 첫 물만 한 번 더 확인한다"),
        ("tools/zn/lines/day_page.sh", "printf %02d"),
        ("tools/zn/lines/day_page.sh", "grep -q zn_rules"),
        ("tools/zn/lines/day_page.sh", "zn_step2_chain_reading_*.json"),
        ("tools/zn/lines/day_page.sh", "strip_page.py keep"),
        ("tools/zn/lines/day_page.sh", "ai_tell_check.js"),
    ]
    line_hits = {}
    for rel, needle in targets:
        lines = open(os.path.join(REPO, rel), encoding="utf-8").read().splitlines()
        found_lines = [i + 1 for i, ln in enumerate(lines) if needle in ln]
        line_hits[f"{rel} :: {needle}"] = found_lines
        print(f"  {rel}:{found_lines} -> {needle}")
    report["part4_lines"] = line_hits

    out_json = os.path.join(OUT_ROOT, "audit_hh4_results.json")
    json.dump(report, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n" + "=" * 78)
    print(f"DONE. Full JSON report saved to {out_json}")
    print("=" * 78)


if __name__ == "__main__":
    main()
