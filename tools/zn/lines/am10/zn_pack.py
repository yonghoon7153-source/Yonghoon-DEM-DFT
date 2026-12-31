#!/usr/bin/env python3
"""zn_pack.py — N 일차 페이지와 함께 보내는 자료 묶음 (CSV · CIF · XYZ · 읽는 법) 을 기록 파일에서 만든다.

  python3 tools/zn/zn_pack.py build db/properties/zn_step2_interim_2026_12_29.json --out <새 폴더>
  python3 tools/zn/zn_pack.py page  db/properties/zn_step2_interim_2026_12_29.json docs/collab/zn_day03_2026_12_29.html
  python3 tools/zn/zn_pack.py check db/properties/zn_step2_interim_2026_12_29.json docs/collab/zn_day03_2026_12_29.html
  python3 tools/zn/zn_pack.py step4 db/properties/zn_step4_reading_<날짜>.json db/structures/zn_step4_relaxed_<날짜> --date <YYYY-MM-DD> --json db/properties/zn_step4_pack_<날짜>.json
      → 물을 하나씩 떼는 단계의 기록. 그다음은 위의 page · check 와 같다
  python3 tools/zn/zn_pack.py step2 db/properties/zn_step2_chain_reading_<날짜>.json db/structures/zn_step2_relaxed_<날짜> --date <YYYY-MM-DD> --json db/properties/zn_step2_pack_<날짜>.json
      → 사슬 길이의 기록
  python3 tools/zn/zn_pack.py step3 db/properties/zn_step3_reading_<날짜>.json db/structures/zn_step3_relaxed_<날짜> --date <YYYY-MM-DD> --json db/properties/zn_step3_pack_<날짜>.json
      → 바인더끼리 견준 기록
  python3 tools/zn/zn_pack.py step5 db/properties/zn_step5_reading_<날짜>.json db/structures/zn_step5_esp_<날짜> --date <YYYY-MM-DD> --json db/properties/zn_step5_pack_<날짜>.json
      → 겉면의 정전 퍼텐셜의 기록 (그림과 cube 는 커서 zn_esp.py bundle 로 따로 묶는다)
  python3 tools/zn/zn_pack.py step6 db/properties/zn_step6_reading_<날짜>.json db/structures/zn_step6_relaxed_<날짜> --date <YYYY-MM-DD> --json db/properties/zn_step6_pack_<날짜>.json
      → I₂ 와 I₃⁻ 가 토막에 닿은 기록
  python3 tools/zn/zn_pack.py --selftest

기록에는 '자료' (이름 · 구조 파일 · 전하 · 설명 · 방법 · 상태) · '방법_확인' · '물_모형' · '두_묶음의_어긋남_eV' 가 있다. 거리와 수소 결합은
구조에서 바로 잰다 (zn_starts · zn_draw 의 문턱 그대로). build 는 폴더와 ZIP 을 만들고, page 는 같은 ZIP 을 페이지의
<!-- zn_pack --> … <!-- /zn_pack --> 사이에 내려받는 단추로 넣는다 (파일 하나만 보내도 자료가 따라간다). check 는 페이지에 든 ZIP 이 지금 기록과 같은지 본다.
표와 구조의 글은 ASCII 영어다 — 엑셀 · Origin · VESTA 가 글자를 깨뜨리지 않게. ZIP 은 같은 기록에서 언제나 같은 바이트가 나온다.

⛔ 이 도구가 못 하는 것
  · CIF 의 상자는 분자 둘레에 여백을 둔 것일 뿐이다. 결정 구조가 아니고, 격자 상수 · 밀도 · 회절 무늬를 읽을 수 없다.
  · 전체 에너지는 넣지 않는다 (4 단계의 묶음에는 단계마다의 차이만 있다). 구조 파일의 둘째 줄 (ORCA 가 에너지를 적는 자리) 은 버리고 우리 설명으로 바꾼다. 결합 · 교환 에너지는 정한 순서대로 읽은 뒤에 따로 싣는다.
  · 구조가 맞는지는 판정하지 않는다 — 기록이 가리키는 파일을 옮길 뿐이다 (원자 수 · 전자 수의 짝 · 화학식만 본다).
"""
import argparse
import base64
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_draw as W       # noqa: E402  (수소 결합 · 구조 읽기)
import zn_starts as S     # noqa: E402  (결합 문턱)

REPO = os.path.dirname(os.path.dirname(HERE))
Z = {"H": 1, "C": 6, "O": 8, "F": 9, "S": 16, "Zn": 30, "I": 53}
PAD = 5.0                                       # 분자와 상자 벽 사이 (Å)
MARK = re.compile(r"(<!-- zn_pack -->).*?(<!-- /zn_pack -->)", re.S)
STAMP = (2026, 1, 1, 0, 0, 0)                   # ZIP 안의 시각 — 늘 같게 (같은 기록 = 같은 바이트)


class Refuse(Exception):
    pass


def plain(t, where):
    """ASCII 가 아니면 거절 — 표와 구조의 글자가 다른 프로그램에서 깨진다."""
    try:
        t.encode("ascii")
    except UnicodeEncodeError as e:
        raise Refuse(f"{where}: ASCII 가 아닌 글자 {t[e.start:e.end]!r}")
    return t


def formula(at):
    n = {}
    for e, _ in at:
        n[e] = n.get(e, 0) + 1
    o = [e for e in ("C", "H") if e in n and "C" in n] + sorted(e for e in n if not ("C" in n and e in ("C", "H")))
    return " ".join(f"{e}{n[e] if n[e] > 1 else ''}" for e in o)


def structures(rec, root=REPO):
    """기록의 '자료' → [(줄, 원자)]. 이름이 겹치거나 전자 수가 홀수면 거절 (여기 것은 모두 닫힌 껍질이다)."""
    out, seen = [], set()
    for r in rec["자료"]:
        nm = plain(r["이름"], "이름")
        if not re.fullmatch(r"[A-Za-z0-9_+\-]+", nm) or nm in seen:
            raise Refuse(f"파일 이름으로 못 쓰거나 겹친다: {nm}")
        seen.add(nm)
        L = open(os.path.join(root, r["구조"]), encoding="utf-8").read().split("\n")
        w = [x.split() for x in L[2:] if x.strip()]
        if len(w) != int(L[0]) or any(len(x) < 4 for x in w):
            raise Refuse(f"{nm}: 원자 수가 첫 줄과 다르다")
        at = [(x[0], tuple(float(v) for v in x[1:4])) for x in w]
        if {e for e, _ in at} - set(Z):
            raise Refuse(f"{nm}: 모르는 원소 {sorted({e for e, _ in at} - set(Z))}")
        if (sum(Z[e] for e, _ in at) - r["전하"]) % 2:
            raise Refuse(f"{nm}: 전하 {r['전하']:+d} 이면 전자 수가 홀수다")
        for k in ("설명", "방법", "상태"):
            if re.search(r"-?\d{2,}\.\d{4,}", plain(r[k], nm)):
                raise Refuse(f"{nm}: {k} 에 에너지로 보이는 수가 있다")
        out.append((r, at))
    return out


def xyz(r, at):
    return (f"{len(at)}\n{r['설명']} | net charge {r['전하']:+d} | {r['방법']} | {r['상태']}\n"
            + "".join(f"{e:<2s} {p[0]:14.8f} {p[1]:14.8f} {p[2]:14.8f}\n" for e, p in at))


def cif(r, at):
    """P1 상자 안의 분자 하나 — VESTA 가 바로 연다."""
    lo = [min(p[k] for _, p in at) - PAD for k in range(3)]
    box = [max(p[k] for _, p in at) + PAD - lo[k] for k in range(3)]
    n, rows = {}, []
    for e, p in at:
        n[e] = n.get(e, 0) + 1
        rows.append(f"{e}{n[e]:<4d} {e:<2s} " + " ".join(f"{(p[k] - lo[k]) / box[k]:.8f}" for k in range(3)) + " 1.0")
    return (f"data_{r['이름']}\n"
            f"# {r['설명']}\n# net charge {r['전하']:+d} | {r['방법']}\n# {r['상태']}\n"
            "# One molecule, not a crystal. The box only holds the molecule and has no physical meaning.\n"
            f"_chemical_formula_sum '{formula(at)}'\n"
            + "".join(f"_cell_length_{k} {v:.6f}\n" for k, v in zip("abc", box)) + "".join(f"_cell_angle_{k} 90.0\n" for k in ("alpha", "beta", "gamma"))
            + f"_cell_volume {math.prod(box):.4f}\n_symmetry_space_group_name_H-M 'P 1'\n_symmetry_Int_Tables_number 1\n"
            "loop_\n_symmetry_equiv_pos_as_xyz\n'x, y, z'\n"
            "loop_\n_atom_site_label\n_atom_site_type_symbol\n_atom_site_fract_x\n_atom_site_fract_y\n_atom_site_fract_z\n_atom_site_occupancy\n" + "\n".join(rows) + "\n")


def back(t):
    """우리 CIF 를 다시 읽어 직교 좌표로 — 확인용."""
    L = [float(re.search(rf"_cell_length_{k} (\S+)", t).group(1)) for k in "abc"]
    return [(w[1], tuple(float(x) * l for x, l in zip(w[2:5], L))) for w in (x.split() for x in t.split("_atom_site_occupancy\n")[1].strip().split("\n"))]


def around(at):
    """Zn 의 첫 껍질 — [(거리, 물인가)] 가까운 차례."""
    zn = [p for e, p in at if e == "Zn"]
    if len(zn) != 1:
        return []
    C = [p for e, p in at if e == "C"]
    return sorted((S.dist(p, zn[0]), not any(S.bonded("O", p, "C", c) for c in C)) for e, p in at if e == "O" and S.dist(p, zn[0]) < S.CUT_FIRST)


def bonds(at):
    """PAA 가 낀 수소 결합 — [(주는 쪽, 받는 쪽, H···O 거리)]. 산소가 어느 작용기 것인지 이름을 붙인다."""
    O = [i for i, (e, _) in enumerate(at) if e == "O"]
    C = [i for i, (e, _) in enumerate(at) if e == "C"]
    H = [i for i, (e, _) in enumerate(at) if e == "H"]
    d = lambda i, j: S.dist(at[i][1], at[j][1])
    zn = next((p for e, p in at if e == "Zn"), None)
    own = {min(O, key=lambda o: d(h, o)) for h in H if any(d(h, o) < 1.25 for o in O)}          # 수소를 가진 산소 — H 마다 가장 가까운 산소 하나

    def name(o):
        c = next((c for c in C if S.bonded("O", at[o][1], "C", at[c][1])), None)
        if c is None:
            return "water"
        acid = any(x in own for x in O if S.bonded("O", at[x][1], "C", at[c][1]))
        return ("-COOH" if acid else "-COO-") + (" (O bound to Zn2+)" if zn and S.dist(at[o][1], zn) < S.CUT_FIRST else "")
    return sorted(((name(min(O, key=lambda o: d(h, o))), name(o), d(h, o)) for h, o in W.h_links(at)), key=lambda t: t[2])


def table(head, rows):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\r\n")
    w.writerow(head)
    w.writerows([["" if x is None else x for x in r] for r in rows])
    return plain(f.getvalue(), head[0])


SETS = {"PAA 만": "PAA alone", "I₃⁻ 와 함께": "PAA with I3-", "Zn²⁺ 에 붙은 것": "PAA on Zn2+"}


def words(s):
    """종 이름 → 영어 설명 (paa3rr_m → three units, -COO-)."""
    m = re.fullmatch(r"(?:i3_|zn_)?paa(\d)(?:r|rr)?_([hm])", s)
    if not m:
        raise Refuse(f"모르는 종 이름: {s}")
    return ["one unit", "two units", "three units", "four units"][int(m[1]) - 1], "-COOH" if m[2] == "h" else "-COO-"


def tables(rec, got):
    if rec.get("schema") == "zn_pack/step5":
        return tables5(rec, got)
    if rec.get("schema") == "zn_pack/step6":
        return tables6(rec, got)
    if rec.get("schema") == "zn_pack/step3":
        return tables3(rec, got)
    if rec.get("schema") == "zn_pack/step4":
        return tables4(rec, got)
    if rec.get("schema") == "zn_pack/step2":
        return tables2(rec, got)
    g = rec["두_묶음의_어긋남_eV"]
    sh = [(r, around(at)) for r, at in got]
    two = [(SETS[k], *words(s), f"{v:.4f}", 0.05, "yes" if v <= 0.05 else "no, being searched again") for k in SETS for s, v in g[k].items()]
    out = {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state"],
                                       [(r["이름"], r["설명"], r["전하"], len(at), formula(at), r["방법"], r["상태"]) for r, at in got]),
        "1_method_checks.csv": table(["check", "our_value", "unit", "accepted_low", "accepted_high", "reference_value", "result", "reference"],
                                     [(c["check"], c["our"], c["unit"], c["low"], c["high"], c["ref"], c["result"], c["source"]) for c in rec["방법_확인"]]),
        "2_water_model.csv": table(["quantity", "environment", "program", "Zn_radius_Angstrom", "energy_eV"],
                                   [(c["quantity"], c["environment"], c["program"], c["zn_radius_A"], f"{c['energy_eV']:.3f}") for c in rec["물_모형"]]),
        "3_Zn_O_distances.csv": table(["file", "Zn_O_binder_Angstrom"] + [f"Zn_O_water{i}_Angstrom" for i in range(1, 7)],
                                      [(r["이름"], next((f"{d:.3f}" for d, w in s if not w), None), *([f"{d:.3f}" for d, w in s if w] + [None] * 6)[:6]) for r, s in sh if s]),
        "4_hydrogen_bonds.csv": table(["file", "donor", "acceptor", "H_O_distance_Angstrom"], [(r["이름"], a, b, f"{d:.2f}") for r, at in got for a, b, d in bonds(at)]),
        "5_two_searches.csv": table(["set", "PAA_length", "PAA_form", "difference_eV", "accepted_up_to_eV", "accepted"], two)}
    return out


# ── 4 단계 (물을 하나씩 떼기) 의 묶음 ───────────────────────────────────────────
NAMES4 = [("w6", 2, 6, 0, 0), ("w5", 2, 5, 0, 0), ("w4", 2, 4, 0, 0), ("w3", 2, 3, 0, 0), ("w2", 2, 2, 0, 0), ("w1", 2, 1, 0, 0), ("w5_out1", 2, 5, 1, 0), ("w4_out2", 2, 4, 2, 0),
          ("coo_w5", 1, 5, 0, 1), ("coo_w4", 1, 4, 0, 1), ("coo_w3", 1, 3, 0, 1), ("coo_w2", 1, 2, 0, 1), ("coo_w1", 1, 1, 0, 1), ("coo_w0", 1, 0, 0, 1), ("coo_w4_out1", 1, 4, 1, 1), ("coo_w3_out2", 1, 3, 2, 1), ("h2o", 0, 1, 0, 0)]
N_WORD = ["no water", "one water", "two waters", "three waters", "four waters", "five waters", "six waters"]


def step4(reading, kept, date, root=REPO, pinned=True):
    """4 단계의 기록 — 판독의 표와, 종마다의 구조 파일. 표 안의 수는 판독 그대로다 (셈하지 않는다). 4 단계는 끝난 물음이라 (개정 10 의 규칙 21) 정해 둔 판독 하나만 받는다 (pinned — zn_bind.py 의 STEP4 · 만든 판독으로 시험할 때만 끈다)."""
    import zn_bind as B
    if pinned and hashlib.sha256(open(os.path.join(root, reading), "rb").read()).hexdigest() != B.STEP4:
        raise Refuse("4 단계의 판독이 정해 둔 것과 다르다 (지문) — 4 단계는 끝났고 다시 읽지 않는다")
    d = json.load(open(os.path.join(root, reading), encoding="utf-8"))
    t, rows = d["표"], []
    if t["첫_단계의_말"].startswith("아직"):
        raise Refuse("판독이 아직이다: " + t["첫_단계의_말"])
    for k, (sp, q, n, out, coo) in enumerate(NAMES4, 1):
        nm = "H2O" if sp == "h2o" else "Zn" + (f"_{n}H2O" if n else "") + ("_COO-" if coo else "") + (f"_plus_{out}_outside" if out else "")
        say = "one water molecule" if sp == "h2o" else "Zn2+ with " + (" and ".join((["one carboxylate (isobutyrate)"] if coo else []) + ([N_WORD[n]] if n or not coo else [])) + (f", {N_WORD[out]} in the second shell" if out else ""))
        f = os.path.join(kept, sp + ".xyz")
        if not os.path.exists(os.path.join(root, f)):
            raise Refuse(f"구조가 없다: {f}")
        rows.append({"이름": f"{k:02d}_{nm}", "종": sp, "구조": f, "전하": q, "설명": say, "방법": "r2SCAN-3c, SMD water, ORCA 6.1.1", "상태": "final"})
    return {"schema": "zn_pack/step4", "date": date, "title": "Zn²⁺ 에서 물을 하나씩 떼는 에너지 — 페이지와 함께 보내는 자료", "판독": reading, "봉인": d["봉인"], "자료": rows,
            "표": {k: t[k] for k in ("먼", "곁", "첫_단계의_차 (–COO⁻ 있음 − 없음)", "첫_단계_종의_가장_넓은_훑기_폭")}}


def tables4(rec, got):
    t, ev = rec["표"], lambda v: None if v is None else f"{v:.3f}"
    line = {"바인더 없음": "water only", "–COO⁻ 있음": "with one -COO-"}
    K = ("기체E", "물속E", "물속G", "반지름E", "혼성E")
    head = ["gas_phase_dE_eV", "in_water_dE_eV", "in_water_dG_eV", "in_water_dE_Zn_radius_1.39_eV", "in_water_dE_wB97X-D4_eV"]
    first = lambda r: r["물"][0] == {"바인더 없음": 6, "–COO⁻ 있음": 5}[r["줄"]]
    D = t["첫_단계의_차 (–COO⁻ 있음 − 없음)"]
    thr = max(0.10, t["첫_단계_종의_가장_넓은_훑기_폭"])
    five = [("water removed to infinity", "energy in water", D["먼"]["물속E"]), ("water removed to infinity", "free energy in water", D["먼"]["물속G"]), ("water removed to infinity", "energy in water, Zn radius 1.39 Angstrom", D["먼"]["반지름E"]),
            ("water removed to infinity", "energy in water, wB97X-D4", D["먼"]["혼성E"]), ("water kept in the second shell", "energy in water", D["곁"]["물속E"])]
    sh = [(r, around(at)) for r, at in got]
    zn_far = lambda at: sum(1 for e, p in at if e == "O" and S.dist(p, next(q for x, q in at if x == "Zn")) >= S.CUT_FIRST and not any(S.bonded("O", p, "C", c) for x, c in at if x == "C"))
    return {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state"], [(r["이름"], r["설명"], r["전하"], len(at), formula(at), r["방법"], r["상태"]) for r, at in got]),
        "1_steps.csv": table(["series", "waters_before", "waters_after", *head, "how_to_use_the_in_water_columns"],
                             [(line[r["줄"]], *r["물"], *[ev(r[k]) for k in K], "yes" if first(r) else "for reference only, the value follows the Zn radius of the water model") for r in t["먼"]]),
        "2_first_water.csv": table(["where_the_water_goes", "quantity", "with_COO_minus_water_only_eV", "threshold_eV"], [(a, b, ev(v), f"{thr:.2f}" if i < 4 else "sign only") for i, (a, b, v) in enumerate(five)]),
        "3_Zn_O_distances.csv": table(["file", "Zn_O_carboxylate1_Angstrom", "Zn_O_carboxylate2_Angstrom"] + [f"Zn_O_water{i}_Angstrom" for i in range(1, 7)] + ["waters_in_second_shell"],
                                      [(r["이름"], *([f"{d:.3f}" for d, w in s if not w] + [None] * 2)[:2], *([f"{d:.3f}" for d, w in s if w] + [None] * 6)[:6], zn_far(at)) for (r, at), (_, s) in zip(got, sh) if s])}


def readme4(rec, got):
    return f"""Zn 분리막 바인더 계산 — 물을 하나씩 떼는 에너지, 자료 묶음 ({rec['date']})

함께 보낸 페이지에 나온 표와 그림의 숫자, 그리고 계산한 분자 구조가 들어 있다.

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어다.
  0_structures_list.csv   구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법
  1_steps.csv             단계마다 물 하나를 떼는 에너지. 떼는 데 에너지가 들면 양수다
  2_first_water.csv       첫 물의 차이 (-COO- 가 붙어 있을 때에서 물만 있을 때를 뺀 값) 를 다섯 조건에서 견준 것
  3_Zn_O_distances.csv    Zn 과 산소 사이의 거리. carboxylate 는 -COO- 의 산소, water 는 물의 산소

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 plus_1_outside 는 떼어 낸 물이 둘째 껍질에 남아 있다는 뜻이다.

[쓰기 전에]
  · 떼기 전과 뗀 뒤의 에너지 차이다. 떼는 도중에 넘어야 하는 장벽이 아니다.
  · 크기를 말할 때는 gas_phase 열을 쓴다. in_water 열은 첫 물만 쓰고, 그다음부터는 참고로만 본다.
  · 분자 여러 모양 가운데 찾은 가장 안정한 것 하나씩이다. 물속에서 이완한 구조다.
"""


# ── 2 단계 (사슬 길이) 의 묶음 ─────────────────────────────────────────────────
CHAIN2 = {1: "paa1", 2: "paa2r", 3: "paa3rr", 4: "paa4rrr"}         # 넷은 사슬 4 까지 읽은 판독에만 있다
FORM2 = {"h": ("–COOH", "COOH"), "m": ("–COO⁻", "COO-")}
KIND2 = [("", 0, "{F}", "PAA fragment, {u}, {f}"), ("zn_", 2, "Zn_5H2O_{F}", "Zn2+ with five water molecules and a PAA fragment, {u}, bound through {f}"), ("i3_", -1, "I3-_{F}", "I3- next to a PAA fragment, {u}, {f}")]
QUANTITY2 = {"교환 ΔG –COOH": "exchange free energy, -COOH", "교환 ΔG –COO⁻": "exchange free energy, -COO-", "그 둘의 차 (–COO⁻ − –COOH)": "exchange free energy, -COO- minus -COOH",
             "I₃⁻ 결합 –COOH": "I3- binding energy, -COOH", "I₃⁻ 결합 –COO⁻": "I3- binding energy, -COO-"}
U_WORD = {1: "one unit", 2: "two units", 3: "three units", 4: "four units"}
STEP2 = {"변화_2→3_eV": "two to three units", "변화_3→4_eV": "three to four units"}


def step2(reading, kept, date, root=REPO):
    """사슬 길이의 기록 — 판독의 표 · 변화와, 종마다 답이 된 구조. I₃⁻ 가 떨어진 종은 구조가 없다."""
    import zn_chain as C
    import zn_rules as Q
    try:
        d = Q.accept(os.path.join(root, reading), C.KIND)      # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    if d["말"].startswith("사용자에게 묻는다"):
        raise Refuse("3 → 4 도 문턱을 넘었다 — 자료를 묶기 전에 사용자에게 먼저 여쭙는다")
    top = 4 if "변화_3→4_eV" in d else 3
    if set(d["표_eV"]) != {f"사슬 {u} {ko}" for u in range(1, top + 1) for ko, _ in FORM2.values()}:
        raise Refuse(f"사슬 1 – {top} 의 판독이 아니다 — 길이마다 두 꼴이 다 있어야 한다")
    try:
        ix = C.bound(os.path.join(root, kept), d)              # 모은 구조가 이 판독이 고른 것인가
    except Q.Refuse as x:
        raise Refuse(str(x))
    rows = []
    for pre, q0, nm, words2 in KIND2:
        for u, c in list(CHAIN2.items())[:top]:
            for s, (_, F) in FORM2.items():
                sp = f"{pre}{c}_{s}"
                if "없음" in ix[sp]:
                    continue
                want = (q0 - (s == "m"), "smd18" if pre == "i3_" else "smd", hashlib.sha256(open(os.path.join(root, kept, sp + ".xyz"), "rb").read()).hexdigest())
                if want != (ix[sp]["전하"], ix[sp]["용매"], ix[sp]["파일_sha256"]):
                    raise Refuse(f"{sp}: 전하 · 용매 · 구조 파일이 INDEX.json 과 다르다")
                rows.append({"이름": f"{len(rows) + 1:02d}_" + nm.format(F=f"PAA{u}_{F}"), "종": sp, "구조": os.path.join(kept, sp + ".xyz"), "전하": want[0], "설명": words2.format(u=U_WORD[u], f="-" + F),
                             "방법": f"r2SCAN-3c, {'SMD18' if pre == 'i3_' else 'SMD'} water, ORCA 6.1.1", "상태": "final"})
    return {"schema": "zn_pack/step2", "date": date, "title": "PAA 를 얼마나 길게 잡아야 하나 — 페이지와 함께 보내는 자료", "판독": reading, "자료": rows, "표_eV": d["표_eV"], **{k: d[k] for k in STEP2 if k in d},
            "고르기": d["고르기"]["말"], "더_낮은_꼴이_남아_있을_수_있는_종": sorted(d["표지"][Q.LOWER]), "떨어진_종": {n: d["센_수"][n] for n in sorted(n for n, x in ix.items() if "없음" in x)}}


CHANGE2 = {False: "2_change_from_two_to_three_units.csv", True: "2_change_when_one_unit_is_added.csv"}


def tables2(rec, got):
    ev = lambda v: None if v is None else f"{v:.3f}"
    low = set(rec["더_낮은_꼴이_남아_있을_수_있는_종"])
    val = [(U_WORD[u], "-" + F, ev(r["교환_ΔE"]), ev(r["교환_ΔG"]), ev(r["I3_결합_E"]) if r["I3_결합_E"] is not None else "not bound", *[ev(r["폭"][k]) for k in ("토막", "Zn", "I3")], "; ".join([f"a lower shape may exist for the {w}" for w, k in (("PAA", ""), ("Zn complex", "zn_"), ("I3 pair", "i3_")) if f"{k}{CHAIN2[u]}_{s}" in low]
                      + [f"no lasting contact found: {x['본_것']} relaxed, {x['남은_것']} kept, {x['떨어진_것']} left, {x['다른_꼴']} changed shape, {x['실패']} failed" for x in [rec.get("떨어진_종", {}).get(f"i3_{CHAIN2[u]}_{s}")] if x]))
           for u in CHAIN2 for s, (ko, F) in FORM2.items() if f"사슬 {u} {ko}" in rec["표_eV"] for r in [rec["표_eV"][f"사슬 {u} {ko}"]]]
    steps = [k for k in STEP2 if k in rec]; four = len(steps) > 1
    if any(set(rec[j]) != set(QUANTITY2) for j in steps):
        raise Refuse("변화의 줄이 다르다")
    chg = [(*([STEP2[j]] * four), QUANTITY2[k], {"둘 다 안 붙음": "not bound at either length", "하나만 붙음": "bound at one length only"}[v] if isinstance(v, str) else ev(v), "0.05", "not evaluated" if v == "둘 다 안 붙음" else "no" if v == "하나만 붙음" or not isinstance(v, str) and abs(v) > 0.05 else "yes") for j in steps for k, v in rec[j].items()]
    sh = [(r, around(at)) for r, at in got]
    return {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state"], [(r["이름"], r["설명"], r["전하"], len(at), formula(at), r["방법"], r["상태"]) for r, at in got]),
        "1_values_by_length.csv": table(["PAA_length", "PAA_form", "exchange_dE_eV", "exchange_dG_eV", "I3_binding_dE_eV", "difference_between_two_searches_PAA_eV", "difference_between_two_searches_Zn_eV", "difference_between_two_searches_I3_eV", "note"], val),
        CHANGE2[four]: table([*(["growth"] * four), "quantity", "change_eV", "threshold_eV", "within_threshold"], chg),
        "3_Zn_O_distances.csv": table(["file", "Zn_O_PAA_Angstrom"] + [f"Zn_O_water{i}_Angstrom" for i in range(1, 7)], [(r["이름"], next((f"{d:.3f}" for d, w in s if not w), None), *([f"{d:.3f}" for d, w in s if w] + [None] * 6)[:6]) for r, s in sh if s]),
        "4_hydrogen_bonds.csv": table(["file", "donor", "acceptor", "H_O_distance_Angstrom"], [(r["이름"], a, b, f"{d:.2f}") for r, at in got for a, b, d in bonds(at)])}


def readme2(rec, got):
    four = "변화_3→4_eV" in rec
    return f"""Zn 분리막 바인더 계산 — PAA 의 길이를 정한 계산, 자료 묶음 ({rec['date']})

함께 보낸 페이지에 나온 표와 그림의 숫자, 그리고 계산이 끝난 분자 구조가 들어 있다.
{"앞서 보낸 5일차 묶음에 반복 단위 넷을 더한 것이다. 5일차 묶음 대신 이것을 쓴다." if four else "앞서 보낸 3일차 묶음의 PAA 구조는 이것으로 바꿔 쓴다."}

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어다.
  0_structures_list.csv                  구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법
  1_values_by_length.csv                 길이마다의 값. exchange 는 물 하나와 자리를 바꾸는 에너지, I3_binding 은 I3- 가 붙는 에너지
  {CHANGE2[four]:<38} {"둘에서 셋, 셋에서 넷으로" if four else "둘에서 셋으로"} 늘릴 때의 변화와, 미리 정한 문턱
  3_Zn_O_distances.csv                   Zn 과 산소 사이의 거리. PAA 는 바인더의 산소, water 는 물의 산소
  4_hydrogen_bonds.csv                   PAA 가 만든 수소 결합

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 PAA 뒤 숫자는 반복 단위의 수다. COOH 는 수소가 붙은 꼴, COO- 는 수소 하나가 떨어진 꼴이다.

[쓰기 전에]
  · 값은 길이를 정하는 데에만 쓴다. PVDF 와 견준 값은 아직 없다.
  · 음수일수록 붙는 쪽이 유리하다. COO- 는 우리 방법에서 실험보다 0.38 eV 세게 붙는 것으로 나온다.
  · 분자 여러 모양 가운데 찾은 가장 안정한 것 하나씩이다. 물속에서 이완한 구조다.
""" + ("  · note 에 'a lower shape may exist' 가 있는 분자는 더 낮은 꼴이 남아 있을 수 있다.\n" if rec["더_낮은_꼴이_남아_있을_수_있는_종"] else "") + ("  · within_threshold 의 not evaluated 는 두 길이에서 다 떨어져 견주지 못했다는 뜻이다.\n" if any(v == "둘 다 안 붙음" for j in STEP2 if j in rec for v in rec[j].values()) else "") + ("" if rec["고르기"] == "고르기를 바꿔도 같다" else "  · 길이의 결론은 두 묶음에서 찾은 답 가운데 어느 쪽을 쓰느냐에 따라 달라질 수 있다. 가장 안정한 답으로 정했다.\n")


# ── 3 단계 (바인더끼리 견주기) 의 묶음 ─────────────────────────────────────────
_P3 = "PAA fragment, three units, {t}, "
_T3 = {"rr": "side groups alternating", "mm": "side groups on one side"}
_ON = "Zn2+ with five water molecules and a "
#: 종 → (전하, 파일 이름, 설명, 붙은 물, 붙은 바인더 원자)
NAMES3 = {**{f"zn_paa3{t}_{s}": (2 - (s == "m"), f"Zn_5H2O_PAA3{t}_{F}", _ON + _P3.format(t=_T3[t]) + f"bound through -{F}", 5, 1) for s, F in (("m", "COO-"), ("h", "COOH")) for t in _T3},
          "pvdf_w5": (2, "Zn_5H2O_PVDF3", _ON + "PVDF fragment, three units, bound through F", 5, 1), "cell_w5": (2, "Zn_5H2O_cellulose", _ON + "cellulose fragment, two rings, bound through O", 5, 1),
          **{f"paa3{t}_{s}": (-(s == "m"), f"PAA3{t}_{F}", _P3.format(t=_T3[t]) + f"-{F}", 0, 0) for s, F in (("m", "COO-"), ("h", "COOH")) for t in _T3},
          "pvdf": (0, "PVDF3", "PVDF fragment, three units", 0, 0), "cell": (0, "cellulose", "cellulose fragment, two rings", 0, 0),
          **{f"paa3{t}_d_w4": (0, f"Zn_4H2O_PAA3{t}_2COO-", "Zn2+ with four water molecules and a " + _P3.format(t=_T3[t]) + "bound through two neighbouring -COO-", 4, 2) for t in _T3}, **{f"paa3{t}_d": (-2, f"PAA3{t}_2COO-", _P3.format(t=_T3[t]) + "two neighbouring -COO-", 0, 0) for t in _T3},
          **{n + "_w4_out1": (q, f"Zn_4H2O_{F}_plus_1_outside", "Zn2+ with four water molecules and a " + say + ", one water in the second shell", 4, 1) for n, q, F, say in
             [(f"paa3{t}_{s}", 2 - (s == "m"), f"PAA3{t}_{F}", _P3.format(t=_T3[t]) + f"bound through -{F}") for s, F in (("m", "COO-"), ("h", "COOH")) for t in _T3] + [("pvdf", 2, "PVDF3", "PVDF fragment, three units, bound through F"), ("cell", 2, "cellulose", "cellulose fragment, two rings, bound through O")]},
          "so4_w5_out1": (0, "Zn_5H2O_SO4_plus_1_outside", "Zn2+ with five water molecules and a sulfate ion in contact, one water in the second shell", 5, 1), "so4_w6x": (0, "Zn_6H2O_SO4_outside", "Zn2+ with six water molecules, sulfate ion in the second shell", 6, 0)}
_MOVE = (("+", "less favourable"), ("−", "more favourable"))
BINDER3 = {"PAA –COO⁻": "PAA -COO-", "PAA –COOH": "PAA -COOH", "PVDF": "PVDF F", "셀룰로스": "cellulose O"}
CHECK3 = {"자유 에너지": "free energy", "에너지": "energy", "다른 방법": "energy with wB97X-D4", "Zn 반지름": "free energy with Zn radius 1.39 Angstrom", **{f"–COO⁻ {x}0.38": f"free energy with -COO- made {w} by 0.38 eV" for x, w in _MOVE}, **{f"Zn 반지름 · –COO⁻ {x}0.30": f"free energy with Zn radius 1.39 Angstrom and -COO- made {w} by 0.30 eV" for x, w in _MOVE},
          "다섯 + 하나": "free energy with one water kept in the second shell"}
OTHER3 = {**{f"{k}: {x}": f"{e}: {y}" for k, e in (("황산 이온", "sulfate ion"), ("–COO⁻ (사슬 1)", "isobutyrate ion")) for x, y in (("물 낀 쌍 → 맞닿은 쌍 (나온 물은 둘째 껍질에)", "from water-separated to contact pair, released water stays in the second shell"), ("물 낀 쌍 → 맞닿은 쌍 + 물", "from water-separated to contact pair plus free water"), ("교환 (떨어진 이온에서)", "exchange starting from separated ions"))},
          "–COO⁻ (사슬 1): 교환 (물 둘을 단 이온에서)": "isobutyrate ion: exchange starting from the ion with two water molecules", **{f"이웃한 –COO⁻ 둘 ({t}): 물 둘을 바꾸기": f"PAA, two neighbouring -COO- ({_T3[t]}): replaces two waters" for t in _T3}}


def near3(at):
    """Zn 의 첫 껍질 — [(거리, 물인가)] 가까운 차례. 물 = 수소가 둘 달린 O · 나머지 O 와 F 는 바인더 (황산 이온) 의 것."""
    zn = next((p for e, p in at if e == "Zn"), None)
    return [] if zn is None else sorted((S.dist(p, zn), e == "O" and sum(x == "H" and S.dist(p, q) < 1.2 for x, q in at) == 2) for e, p in at if e in ("O", "F") and S.dist(p, zn) < S.CUT_FIRST)


def bound3(folder, d, names):
    """실을 구조가 판독이 고른 바로 그것인가 (세트 · 이름표 · 잡 · 파일의 지문 — zn_chain.bound). 답이 된 구조가 없는 종은 '없음' 이어야 한다."""
    import zn_chain as C
    import zn_rules as Q
    try:
        return C.bound(folder, d, names)
    except Q.Refuse as x:
        raise Refuse(str(x))


def step3(reading, kept, date, root=REPO):
    """바인더끼리 견준 기록 — 판독의 표와, 종마다의 구조. 확정 기록만 받고, 구조는 그 기록이 고른 것이어야 한다. 이완에서 떨어져 구조가 없는 종은 뺀다 (INDEX.json 의 '없음')."""
    import zn_rank as R
    import zn_rules as Q
    try:
        d = Q.accept(os.path.join(root, reading), R.KIND)                 # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    if any("아직" in x for x in d["바인더"].values()) or any(p["말"] == "아직" for p in d["순서"]):
        raise Refuse("판독이 아직이다")
    ix, rows = json.load(open(os.path.join(root, kept, "INDEX.json"), encoding="utf-8"))["종"], []; need = {n for x in d["바인더"].values() for m in x.get("쓰는_배열") or [] for n in (m, R.cplx(m))}
    if less := sorted(n for n in need if n not in ix or "없음" in ix[n]):
        raise Refuse(f"답이 된 구조가 없다: {less}")
    ix = bound3(os.path.join(root, kept), d, [n for n in NAMES3 if n in ix])
    for sp, (q, nm, say, _, _) in NAMES3.items():
        if sp not in ix or "없음" in ix[sp]:
            continue
        rows.append({"이름": f"{len(rows) + 1:02d}_{nm}", "종": sp, "구조": os.path.join(kept, sp + ".xyz"), "전하": q, "설명": say, "방법": "r2SCAN-3c, SMD water, ORCA 6.1.1", "상태": "final"})
    return {"schema": "zn_pack/step3", "date": date, "title": "물 하나를 바인더로 바꾸는 에너지 — 페이지와 함께 보내는 자료", "판독": reading, "봉인": d["봉인"], "자료": rows, **{k: d[k] for k in ("바인더", "황산_이온", "순서", "그_밖의_식", "표지", "물을_사이에_둔_쌍", "두_배로_늘린_종")}}


NONE3 = "no stable first-shell structure was found in which {} takes the place of one water (this model and this search)"      # 규칙 23 의 말
WHAT3 = {"pvdf": "the F of PVDF", "cell": "the O of cellulose", **{f"paa3{t}_{s}": f"the O of PAA -{F}" for t in _T3 for s, F in (("m", "COO-"), ("h", "COOH"))}}
WAITING3 = "one check still running, no answer yet"


def gone3(x):
    """떨어진 토막 {이름: 센 수} → 허락한 말과 센 수 다섯 (규칙 5 · 23)."""
    return "; ".join(NONE3.format(WHAT3[n]) + (f": {c['본_것']} relaxed, {c['남은_것']} kept the contact, {c['떨어진_것']} left the first shell, {c['다른_꼴']} took another shape, {c['실패']} failed" if c else "") for n, c in x.items())


def tables3(rec, got):
    import zn_rank as R
    import zn_rules as Q
    ev, T, wd = (lambda v: None if v is None else f"{v:.3f}"), rec["바인더"], {"앞이 낫다": "A is favoured", "뒤가 낫다": "B is favoured", "갈리지 않는다": "cannot tell", R.LEFT: WAITING3, "셈하지 않는다": "no value", R.APART: "depends on the arrangement of the side groups"}; ends = rec["황산_이온"]["옮길_두_끝_eV"]
    name3 = lambda k: CHECK3[k] if k in CHECK3 else f"free energy with -COO- made {'less' if (e := ends['①②'.index(k[-1])]) > 0 else 'more'} favourable by {abs(e):.2f} eV (from the sulfate test)"
    flag = lambda ns: "a lower structure may exist: " + ", ".join(NAMES3[n][1] for n in m) if (m := list(dict.fromkeys(ns))) else ""; low = lambda ns: flag(R.marked(rec, ns)); own = lambda ns: flag(n for n in ns if n in rec["표지"][Q.LOWER])      # low = 토막 (들) 의 착물 · 토막 · 여섯째 확인까지 · own = 적힌 종만
    who = lambda p: (BINDER3[p["앞"]], BINDER3[p["뒤"]]); every = lambda p: p.get("배열마다") or [p]; frag = lambda e: [NAMES3[n][1] for n in e["토막"]]; note = lambda *x: "; ".join(y for y in x if y); miss = lambda e: "; ".join(name3(k) for k, _, y in e["확인"] if y is False)
    one = lambda p: "only one arrangement of the side groups kept the contact; the answer holds for that arrangement only" * bool(p.get("배열_하나뿐")); away = lambda p: gone3({**(T[p["앞"]].get("떨어짐") or {}), **(T[p["뒤"]].get("떨어짐") or {})}) if p["차"] is None else ""
    val = []
    for k, x in T.items():
        if not x["토막"]:
            val.append((f"one water replaced by {BINDER3[k]}", None, *[None] * 7, gone3(x["떨어짐"]))); continue
        val += [(f"one water replaced by {BINDER3[k]}", NAMES3[n][1], *[ev(y[c]) for c in ("E", "G", "반지름E", "혼성E", "폭")], ev(x["배열_차"]), ev(y["다섯_더하기_하나"]), note("only for taking differences between binders", "not used: the other arrangement is lower" * (n not in x["쓰는_배열"]), "the arrangement with one water moved out does not survive relaxation" * bool(y.get("다섯_떨어짐")), low([n]))) for n, y in sorted(x["배열"].items(), key=lambda q: q[0] != x["토막"])]
        val += [(f"one water replaced by {BINDER3[k]}", NAMES3[n][1], *[None] * 7, gone3({n: c})) for n, c in x["떨어진_배열"].items()]
    val += [(OTHER3[x["식"]], None, ev(x["E"]), ev(x["G"]), ev(x["반지름E"]), ev(x["혼성E"]), ev(x["폭"]), None, None, note("not comparable with the rows above" if x["식"].startswith("이웃한") else "method check", own(x["종"]) if all(n in NAMES3 for n in x["종"] if n in rec["표지"][Q.LOWER]) else "a lower structure may exist")) for x in rec["그_밖의_식"] if x["G"] is not None]
    sh = [(r, near3(at)) for r, at in got]
    return {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state", "note"], [(r["이름"], r["설명"], r["전하"], len(at), formula(at), r["방법"], r["상태"], own([r["종"]])) for r, at in got]),
        "1_pairs.csv": table(["binder_A", "binder_B", "dG_A_minus_B_eV", "difference_between_two_searches_eV", "threshold_eV", "answer", "checks_not_passed", "note"], [(*who(p), ev(p["차"] and p["차"]["G"]), ev(p["차"] and p["차"]["폭"]), p["문턱"] and f"{p['문턱']:.2f}", wd[p["말"]], miss(p), note(away(p), one(p), low([n for e in every(p) for n in e.get("토막") or []]))) for p in rec["순서"]]),
        **({"5_pairs_for_each_arrangement.csv": table(["binder_A", "binder_B", "fragment_A", "fragment_B", "dG_A_minus_B_eV", "threshold_eV", "answer", "checks_not_passed", "note"], [(*who(p), *frag(e), ev(e["차"]["G"]), f"{e['문턱']:.2f}", wd[e["말"]], miss(e), low(e["토막"])) for p in rec["순서"] for e in p.get("배열마다") or []])} if any(p.get("배열마다") for p in rec["순서"]) else {}),
        "2_checks.csv": table(["binder_A", "binder_B", "fragment_A", "fragment_B", "quantity", "A_minus_B_eV", "passed", "note"], [(*who(p), *frag(e), name3(k), ev(x), "yes" if y else WAITING3 if y is None else "no" if x is not None else "no, this arrangement does not survive relaxation", low(e["토막"])) for p in rec["순서"] if p["차"] for e in every(p) for k, x, y in e["확인"] if y is not None or e["말"] == R.LEFT]),
        "3_values_behind_the_differences.csv": table(["reaction", "fragment", "dE_eV", "dG_eV", "dE_Zn_radius_1.39_eV", "dE_wB97X-D4_eV", "difference_between_two_searches_eV", "difference_between_two_arrangements_eV", "dG_one_water_kept_in_second_shell_eV", "how_to_use"], val),
        "4_Zn_distances.csv": table(["file", "Zn_binder1_Angstrom", "Zn_binder2_Angstrom"] + [f"Zn_O_water{i}_Angstrom" for i in range(1, 7)], [(r["이름"], *([f"{d:.3f}" for d, w in s if not w] + [None] * 2)[:2], *([f"{d:.3f}" for d, w in s if w] + [None] * 6)[:6]) for r, s in sh if s])}


def _low():
    import zn_rules as Q
    return Q.LOWER


def readme3(rec, got):
    EACH = "\n  5_pairs_for_each_arrangement.csv       PAA 의 두 배열이 비슷하게 안정할 때 배열마다 견준 답" * any(p.get("배열마다") for p in rec["순서"])
    return f"""Zn 분리막 바인더 계산 — 물 하나를 바인더로 바꾸는 에너지, 자료 묶음 ({rec['date']})

함께 보낸 페이지에 나온 표와 그림의 숫자, 그리고 계산한 분자 구조가 들어 있다.

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어다.
  0_structures_list.csv                  구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법
  1_pairs.csv                            바인더 둘씩 견준 답. answer 가 답이다. 차이의 부호만 보고 순서를 읽지 않는다
  2_checks.csv                           조건을 바꿨을 때의 차이 (PAA 의 두 배열을 다 견준 짝은 배열마다). 하나라도 no 면 cannot tell 로 적는다
  3_values_behind_the_differences.csv    차이를 낸 재료. 바인더 하나의 값은 따로 인용하지 않는다
  4_Zn_distances.csv                     Zn 과 산소 (PVDF 는 F) 사이의 거리. binder 는 바인더의 원자, water 는 물의 산소{EACH}

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 PAA3 은 반복 단위가 셋이라는 뜻이다. rr 은 곁가지가 양쪽으로 번갈아 놓인 배열, mm 은 한쪽에 놓인 배열이다.

[쓰기 전에]
  · 두 바인더의 차이로만 말한다. 물과 자리를 바꿀 때 어느 쪽이 유리한지를 본 것이고, 붙잡는 힘이 아니다.
  · cannot tell 은 두 값이 같다는 뜻이 아니다. 이 계산과 탐색 범위로는 어느 쪽이 더 유리한지 구분할 수 없다는 뜻이다.
  · 두 물을 내보내는 식 (two neighbouring -COO-) 은 물 하나를 내보내는 식과 견주지 않는다.
  · -COO- 를 0.38 eV (Zn 반지름을 바꾸면 0.30 eV) 옮겨 본 것은 잰 오차의 한계가 아니라 답이 버티는지 보는 값이다.
  · 분자 여러 모양 가운데 찾은 가장 안정한 것 하나씩이다. 물속에서 이완한 구조다.
  · 물만 두른 Zn 의 값은 따로 두 번 찾은 답 (자유 에너지로 0.03 eV 차) 가운데 낮은 쪽이다. 바인더끼리의 차에서는 지워지고, 한 줄짜리 교환 에너지에만 그만큼의 흔들림이 남는다.
""" + ("  · note 에 'a lower structure may exist' 가 있는 줄은 더 낮은 꼴이 남아 있을 수 있는 분자를 쓴 것이다.\n" if rec["표지"][_low()] else "") + "  · 황산 이온이 물 하나를 사이에 둔 구조는 첫 껍질의 물이 황산 이온과 수소 결합한 것 (H 와 O 사이 2.5 Å 아래, 각 130° 위) 만 셌다. " + ("각을 150° 로 조여도 같은 구조가 답이다.\n" if all(x["더_곧은_각에서도_같은_답"] for n, x in rec["물을_사이에_둔_쌍"].items() if n.startswith("so4")) else "각을 150° 로 조이면 답이 되는 구조가 달라진다.\n")


# ── 5 단계 (겉면의 정전 퍼텐셜) 의 묶음 ─────────────────────────────────────────
#: 종 → 화학식 (대표 구조가 제 것인지 본다) · 자리 → 영어 · 못 넘은 까닭 → 넷 가운데 몇째 조건
FORM5 = {"pvdf": "C7 H10 F6", "cell": "C14 H26 O11", **{f"paa3{t}_{s}": f"C10 H{15 + (s == 'h')} O6" for t in _T3 for s in "hm"}}
SITE5 = {"F: C–F": "F of C-F", "O: COOH, C=O": "O of C=O in -COOH", "O: COOH, O–H": "O of O-H in -COOH", "O: COO⁻": "O of -COO-", "O: C–OH": "O of C-OH", "O: C–O–C": "O of C-O-C",
         "H: COOH, O–H": "H of O-H in -COOH", "H: C–OH": "H of C-OH", "H: C–H": "H of C-H", "C: C": "C"}
PIECE5 = {"pvdf": "PVDF", "paa_h": "PAA -COOH form", "cell": "cellulose", "paa_m": "PAA -COO- form"}
CHECK5 = (("배좌 하나에서만 본 자리가 있다", "each site seen in at least two low-energy shapes"), ("배좌의 범위가 겹친다", "ranges over the shapes do not overlap"), ("차가 5 kcal/mol 을 넘지 않는다", "difference larger than 5 kcal/mol"),
          ("등치면 0.002 에서 순서가 다르다", "same order on the 0.002 e/bohr3 surface"), ("혼성 범함수의 밀도에서 순서가 다르다", "same order with the wB97X-D4/def2-TZVPP density"))
MORE5 = {"자유 에너지가 똑같은 다른 구조가 있다": "no other shape with the same lowest free energy", "견주는 자리의 극값이 없는 표가 있다": "the site has an extreme value in every map"}      # 있을 때만 적는 까닭


def step5(reading, kept, date, root=REPO):
    """겉면의 정전 퍼텐셜의 기록 — 판독의 표 셋과 모양마다의 값, 지도를 그린 대표 구조 넷."""
    import zn_esp as E
    import zn_rules as Q
    try:
        d = Q.accept(os.path.join(root, reading), E.KIND)                 # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    if set(d["토막"]) != set(PIECE5) or set(d["표"]) != set(PIECE5):
        raise Refuse(f"판독이 아직이다: 없는 토막 {sorted(set(PIECE5) - set(d['표']))}")
    far = E.wide(d["표"], E.ASK)[0]
    if far or d["벌어진_것"]:
        raise Refuse(f"모양 사이가 너무 벌어진 값이 있다 — 멈추고 사용자에게 묻는 때다: {far}")
    if E.lone(d["표"]) != d["한_배좌에서만_본_자리"]:
        raise Refuse("적힌 '한 배좌에서만 본 자리' 가 값과 다르다")
    w, why = E.order({"main": d["표"], "iso": d["표_0.002"], "hybrid": d["표_혼성"]}, *E.ASK, d["G 가 똑같은 다른 구조"])
    if (w, why) != (d["순서"]["말"], d["순서"]["까닭"]):
        raise Refuse(f"적힌 순서가 값과 다르다: {d['순서']} ↔ {w} {why}")
    if w not in (E.NONE, "paa_h 쪽이 더 음이다") or set(why) - {k for k, _ in CHECK5} - set(MORE5):      # 페이지와 같은 문 — 사용자에게 물을 답이면 자료도 내지 않는다
        raise Refuse(f"등록에 문장이 없는 답이거나 모르는 까닭이다 — 사용자에게 묻는다: {w} {why}")
    if any(d["배좌"][g]["창_안"] == d["표"][g]["창_밖의_대표"] or sum(x["창_안"] for x in v["배좌"].values()) != d["표"][g]["배좌"] for g, v in d["토막"].items()):
        raise Refuse("센 모양의 수가 목록과 안 맞는다")
    ix, rows = json.load(open(os.path.join(root, kept, "INDEX.json"), encoding="utf-8")), []
    if ix.get("판독") != d["확정"]["지문"]:
        raise Refuse("구조 폴더가 이 판독으로 남긴 것이 아니다")
    ix = ix["종"]
    for g in PIECE5:
        x, p = d["토막"][g]["배좌"][g], os.path.join(kept, g + ".xyz")
        h = hashlib.sha256(open(os.path.join(root, p), "rb").read()).hexdigest() if os.path.exists(os.path.join(root, p)) else None
        if h is None or h != x["파일_sha256"] or h != ix[g]["파일_sha256"]:
            raise Refuse(f"{g}: 지도를 그린 구조가 없거나, 판독이 적은 것과 다르다")
        q, nm, say = NAMES3[x["종"]][:3]
        rows.append({"이름": f"{len(rows) + 1:02d}_{nm}", "종": x["종"], "구조": p, "전하": q, "설명": say, "방법": "r2SCAN-3c, SMD water, ORCA 6.1.1", "상태": "final"})
    return {"schema": "zn_pack/step5", "date": date, "title": "바인더 겉면의 정전 퍼텐셜 — 페이지와 함께 보내는 자료", "판독": reading, "자료": rows, **{k: d[k] for k in ("표", "표_0.002", "표_혼성", "순서", "배좌", "표지")},
            "모양": {n: {"토막": g, **{k: s[k] for k in ("종", "최저에서_eV", "창_안")}} for g, v in d["토막"].items() for n, s in v["배좌"].items()}}


def tables5(rec, got):
    import zn_esp as E
    v1, T = (lambda v: None if v is None else f"{v:.1f}"), rec["표"]
    if set(rec["모양"]) != set(rec["배좌"]):
        raise Refuse("모양의 목록이 값과 다르다")
    few = lambda c: c is None or c["보인_배좌"] < E.Q.SHAPES                                # 모양 하나에서만 보인 자리 — 범위가 아니라 예다 (규칙 20)
    low_ = {g: "a lower-energy shape may remain" * bool({m["종"] for m in rec["모양"].values() if m["토막"] == g} & set(rec["표지"][E.Q.LOWER])) for g in PIECE5}; both = lambda *x: "; ".join(y for y in x if y) or None      # noqa: E731
    site = [(PIECE5[g], T[g]["전하"], SITE5[s], {"낮은": "lowest", "높은": "highest"}[k], v1(c["값"]), *map(v1, c["배좌_사이"]), c["보인_배좌"], T[g]["배좌"], both("not seen in two low-energy shapes: an example, not a range" if few(c) else "", low_[g])) for g in PIECE5 for s in sorted(T[g]["자리"], key=list(SITE5).index) for k, c in T[g]["자리"][s].items()]
    shape = [(PIECE5[m["토막"]], NAMES3[m["종"]][1], (rec["배좌"][n]["등뼈"] or "").replace("′", "'") or None, f"{m['최저에서_eV']:.3f}", v1(rec["배좌"][n]["V_s,min"]), v1(rec["배좌"][n]["V_s,max"]), "yes" if n == m["토막"] else "no", "yes" if m["창_안"] else "no", low_[g] or None)
             for g in PIECE5 for n, m in rec["모양"].items() if m["토막"] == g]
    low = lambda k: [rec[k][g]["자리"].get(s, {}).get("낮은") for g, s in E.ASK]; v2 = lambda c: "no extreme" if c is None or c["값"] is None else v1(c["값"])      # noqa: E731
    a, b = low("표"); say = lambda c: "no extreme" if c is None else v1(c["배좌_사이"][0]) if c["배좌_사이"][0] == c["배좌_사이"][1] else f"{v1(c['배좌_사이'][0])} to {v1(c['배좌_사이'][1])}"
    none = {k: any(v2(c) == "no extreme" for c in low(k)) for k in ("표", "표_0.002", "표_혼성")}; names = [k for k, _ in CHECK5]
    skip = ({names[1]} if few(a) or few(b) else set()) | (set(names[1:]) if none["표"] else {n for n, k in zip(names[3:], ("표_0.002", "표_혼성")) if none[k]})      # 한쪽이 한 모양뿐이면 겹치는지는 시험이 아니다 · 극값이 없으면 견줄 것이 없다
    seen = lambda c: (lambda n: f"seen in {n} low-energy shape{'s' * (n != 1)}")(0 if c is None else c["보인_배좌"])      # noqa: E731
    val = [(seen(a), seen(b)), (say(a), say(b)), (v2(a), v2(b)), *[tuple(v2(c) for c in low(k)) for k in ("표_0.002", "표_혼성")]]
    return {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state", "note"], [(r["이름"], r["설명"], r["전하"], len(x), formula(x), r["방법"], r["상태"], "a lower-energy shape may remain" if r["종"] in rec["표지"][E.Q.LOWER] else None) for r, x in got]),
        "1_extremes_per_site.csv": table(["fragment", "net_charge", "site", "extreme", "shape_in_the_map_kcal_mol", "lowest_over_shapes_kcal_mol", "highest_over_shapes_kcal_mol", "shapes_where_the_site_is_seen", "shapes_looked_at", "note"], site),
        "2_shapes.csv": table(["fragment", "molecule", "backbone", "energy_above_lowest_eV", "most_negative_kcal_mol", "most_positive_kcal_mol", "shown_in_the_map", "within_0.10_eV_and_counted", "note"], shape),
        "3_PAA_against_PVDF.csv": table(["check", "PAA_O_of_C=O_kcal_mol", "PVDF_F_kcal_mol", "passed"], [(e, *v, "no" if k in rec["순서"]["까닭"] else "not tested" if k in skip else "yes") for (k, e), v in zip(CHECK5, val)] + [(e, None, None, "no") for k, e in MORE5.items() if k in rec["순서"]["까닭"]] + [("answer", None, None, "O of C=O in PAA -COOH is more negative than F of PVDF" if rec["순서"]["말"] == "paa_h 쪽이 더 음이다" else "cannot tell")])}


def readme5(rec, got):
    return f"""Zn 분리막 바인더 계산 — 바인더 겉면의 정전 퍼텐셜, 자료 묶음 ({rec['date']})

함께 보낸 페이지에 나온 표의 숫자와, 지도를 그린 분자 구조가 들어 있다.

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어고 값의 단위는 kcal/mol 이다.
  0_structures_list.csv     구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법
  1_extremes_per_site.csv   자리마다 겉면에서 가장 낮은 값과 높은 값. an example 이 적힌 줄은 모양 둘 이상에서 보이지 않은 자리라 예로만 쓴다
  2_shapes.csv              함께 본 모양마다의 값과, 가장 낮은 모양보다 에너지가 얼마나 높은지. counted 가 no 면 0.10 eV 밖이라 모양의 수에 안 센 것이다
  3_PAA_against_PVDF.csv    PAA 의 C=O 쪽과 PVDF 의 F 쪽을 견줄 때 본 조건과 답 (맨 아랫줄). 하나라도 no 면 순서를 말하지 않는다

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 PAA3 은 반복 단위가 셋이라는 뜻이다. rr 은 곁가지가 양쪽으로 번갈아 놓인 배열, mm 은 한쪽에 놓인 배열이다.

[쓰기 전에]
  · 이 겉면에서 본 정전 퍼텐셜의 분포다. 붙는 세기나 이온이 다가가는 차례는 이 값만으로 알 수 없다.
  · cannot tell 은 두 값이 같다는 뜻이 아니다. 이 계산과 찾아본 모양의 범위로는 구분할 수 없다는 뜻이다.
  · a lower-energy shape may remain 이 적힌 줄은 더 낮은 꼴이 남아 있을 수 있는 분자를 쓴 것이다.
  · 겉면은 전자 밀도가 0.001 e/bohr3 인 면이다. 물속에서 이완한 구조를 그대로 두고, 물을 뺀 r2SCAN/def2-mTZVPP 전자 밀도로 셈했다 (PySCF 2.15.1).
  · -COO- 토막은 전하가 -1 이라 나머지 셋과 값을 견주지 않는다.
  · 원고에 쓸 300 dpi 그림과 cube 파일은 용량이 커서 따로 보낸다.
"""


# ── 6 단계 (요오드종이 바인더에 붙나) 의 묶음 ──────────────────────────────────
#: 토막 → (전하, 파일 이름, 설명) · 요오드종 → 같은 꼴
_F6 = {"pvdf": (0, "PVDF3", "PVDF fragment, three units"), "paa3rr_h": (0, "PAA3_COOH", "PAA fragment, three units, -COOH"), "paa3rr_m": (-1, "PAA3_COO-", "PAA fragment, three units, one -COO-"),
       "zn_paa3rr_m": (1, "Zn_5H2O_PAA3_COO-", "PAA fragment, three units, -COO- bound to Zn2+ with five water molecules"), "cell": (0, "cellulose", "cellulose fragment, two rings")}
_X6 = {"i3": (-1, "I3-", "I3- ion"), "i2": (0, "I2", "I2 molecule")}
NAMES6 = {**_X6, **_F6, **{f"{x}_{p}": (_X6[x][0] + q, f"{n}_with_{_X6[x][1]}", f"{say}, one {_X6[x][2]} next to it") for x in _X6 for p, (q, n, say) in _F6.items()}, "i3_2paa3rr_h": (-1, "two_PAA3_COOH_with_I3-", "two PAA fragments, three units, -COOH, around one I3- ion")}
NEAR6 = "the error of the solvent model for two anions in contact was not measured"
WORD6 = {"접촉이 유리하다": "contact favourable", "접촉이 불리하다": "contact unfavourable", "이어지는 접촉을 찾지 못했다": "no lasting contact found", "가르지 못했다": "cannot tell", "보류": "on hold"}
CHECK6 = {"에너지": "energy", "자유 에너지": "free energy at 1 M", "다른 방법": "energy with wB97X-D4", "Zn 반지름": "Zn radius 1.39 Angstrom", "–COO⁻ 보정": "0.38 eV taken off the -COO- side"}
KIND6 = {"H (O–H)": "H of O-H", "H (C–H)": "H of C-H", "C": "C", "O": "O", "F": "F", "Zn": "Zn"}


def gate6(d):
    """페이지 (lines/iodine_page.py 의 ready) 와 같은 문 — 페이지를 짓지 않을 판독으로 자료만 나가지 않게: 기준의 값이 없거나 · 고치거나 손으로 볼 보류가 있거나 · 홀로인 요오드종이 앞 단계와 다르거나 · 두 물 모형이 어긋나면 거부한다."""
    import zn_iodine as I
    import zn_rules as Q
    fix = [f"{t['X']}_{t['토막']}: {t['까닭'][0]}" for t in d["토막"] if t["말"] == I.HOLD and not t["까닭"][0].startswith(("훑기 폭을 못 쟀다", "남은 구조가 없는데 다 떨어진 것도 아니다"))]
    if not d["기준"] or fix:
        raise Refuse("고치거나 손으로 볼 것이 있다: " + " / ".join(fix + ["I₂ + I⁻ → I₃⁻ 의 값이 없다"] * (not d["기준"])))
    if any(not Q.real(x) or abs(x) > Q.IODINE for x in d["앞_단계와의_차_eV"].values()) or any(abs(x) > 0.01 for x in d["SMD18_차_eV"].values()):
        raise Refuse("홀로인 요오드종이 앞 단계의 것과 다르거나, 요오드가 없는 토막에서 두 물 모형이 0.01 eV 넘게 어긋난다")


def step6(reading, kept, date, root=REPO):
    """요오드종의 기록 — 판독의 표와, 종마다의 구조. 이완하면 떨어진 종은 구조가 없어서 뺀다 (INDEX.json 의 '없음')."""
    import zn_iodine as I
    import zn_rules as Q
    try:
        d = Q.accept(os.path.join(root, reading), I.KIND)                 # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    gate6(d); ix, rows = json.load(open(os.path.join(root, kept, "INDEX.json"), encoding="utf-8"))["종"], []; ix = bound3(os.path.join(root, kept), d, [n for n in NAMES6 if n in ix])
    for sp, (q, nm, say) in NAMES6.items():
        if sp not in ix or "없음" in ix[sp]:
            continue
        rows.append({"이름": f"{len(rows) + 1:02d}_{nm}", "종": sp, "구조": os.path.join(kept, sp + ".xyz"), "전하": q, "설명": say, "방법": f"r2SCAN-3c, {'SMD18' if sp[:2] in _X6 else 'SMD'} water, ORCA 6.1.1", "상태": "final"})
    need = {f"{t['X']}_{t['토막']}" for t in d["토막"] if "없음" not in t["결합"]} | set(_X6) | set(_F6); have = {r["종"] for r in rows}
    if need - have or {f"{t['X']}_{t['토막']}" for t in d["토막"] if t["말"] == I.NONE} & have:      # 보류인 종은 구조가 있을 수도 없을 수도 있다
        raise Refuse(f"판독과 구조가 안 맞는다: 없는 구조 {sorted(need - have)}")
    return {"schema": "zn_pack/step6", "date": date, "title": "I₂ 와 I₃⁻ 가 바인더에 닿을 때 — 페이지와 함께 보내는 자료", "판독": reading, "봉인": d["봉인"], "자료": rows, **{k: d[k] for k in ("기준", "토막", "짝", "사슬_둘")}, "표지": d["표지"]}


def tables6(rec, got):
    import zn_iodine as I
    ev, T = (lambda v: None if v is None else f"{v:.3f}"), {(t["X"], t["토막"]): t for t in rec["토막"]}; at = {r["종"]: (r["이름"], a) for r, a in got}
    import zn_rules as Q
    X, P = (lambda x: _X6[x][1]), (lambda p: _F6[p][1]); low = lambda t: ["a lower structure may exist: " + ", ".join(NAMES6[n][1] for n in t["표지"])] * bool(t["표지"]); own = lambda n: "; ".join(low({"표지": [n] * (n in rec["표지"][Q.LOWER])})); CNT = ("본_것", "남은_것", "떨어진_것", "다른_꼴", "실패")

    def note(t):
        b = t["결합"]
        if t["말"] == I.NONE:
            return "; ".join(["no lasting contact was found in this model and this search: every relaxed shape moved farther than 5 Angstrom away; this does not measure a repulsion"] + low(t))
        if t["말"] == I.HOLD:
            return "; ".join(["a contact was left in only one of the two searches, so its reliability could not be measured" if "폭을 못 쟀다" in t["까닭"][0] else "no contact was left, but not every shape simply fell off"] + low(t))
        fail = [CHECK6[k] for k, _, y in I.checks(b, t["토막"], t["X"]) if y is False]
        return "; ".join(["did not pass: " + ", ".join(fail)] * bool(fail) + ["another shape has the same free energy, and the checks exist only for the chosen one"] * any(s.startswith("G 가 똑같은 다른 구조") for s in t["까닭"]) + [NEAR6] * bool(t["함께_적는_말"]) + low(t))
    bind = [(X(x), P(p), t["전하"], WORD6[t["말"]], *([ev(t["결합"][k]) for k in ("E", "G")] if "없음" not in t["결합"] else [None] * 2), t["문턱"] and f"{t['문턱']:.2f}",
             *([ev(t["결합"][k]) if k != "반지름E" or I.PIECE[p][2] else None for k in ("반지름E", "혼성E", "D4", "폭")] if "없음" not in t["결합"] else [None] * 4), *[(t["결합"].get("수") or {}).get(k) for k in CNT], *["not recorded" if t["결합"].get("수") and t["결합"].get(k) is None else t["결합"].get(k) for k in ("갈라진_것", "반응한_것")], note(t)) for (x, p), t in T.items()]
    two = rec["사슬_둘"]; v2 = two["둘이_감쌀_때 (2 L + I₃⁻)"]
    if v2 is not None:
        bind.append(("I3-", "two PAA3_COOH", -1, "no answer given", ev(v2), *[None] * 13, "one start shape only, hydrogen bonds between the two chains are mixed in; not used for any order"))
    WHY = ((r"차 .+", "difference within the threshold"), (r"ΔE 와 ΔG .+", "energy and free energy point to different sides"), (r"혼성 .+", "sign changes with wB97X-D4"), (r"Zn 반지름을 1\.39 Å 로 바꾸면 .+", "Zn radius 1.39 Angstrom"), (r"–COO⁻ 를 .+", "0.38 eV taken off the -COO- side"), (r"Zn 반지름을 1\.39 Å 로 바꾸고 .+", "Zn radius 1.39 Angstrom with 0.30 eV taken off the -COO- side"), (r"G 가 똑같은 다른 구조가 있다 .+", "another shape has the same free energy, and the checks exist only for the chosen one"))

    def why(s):
        w = next((e for k, e in WHY if re.fullmatch(k, s)), None)
        if w is None:
            raise Refuse(f"모르는 까닭: {s}")
        return w
    ans = {I.FRONT: "contact with A more favourable", I.BACK: "contact with B more favourable", I.TIE: "cannot tell", I.SKIP: "no value", I.HOLD: "on hold"}; WHY2 = {I.SKIP: "no lasting contact found with one of the two", I.HOLD: "one of the two is on hold"}
    pairs = [(X(t["X"]), P(t["앞"]), P(t["뒤"]), ev(t["차"] and t["차"]["E"]), ev(t["차"] and t["차"]["G"]), ev(t["폭"]), t["문턱"] and f"{t['문턱']:.2f}", ans[t["말"]], "; ".join(map(why, t["까닭"])) if t["말"] == I.TIE else WHY2.get(t["말"], ""), "; ".join([NEAR6] * bool(t["함께_적는_말"]) + low(t))) for t in rec["짝"]]
    checks = [(X(x), P(p), CHECK6[k], ev(v), "yes" if y else "no", "; ".join(low(t))) for (x, p), t in T.items() if "없음" not in t["결합"] for k, v, y in I.checks(t["결합"], p, x) if y is not None]
    touch = []
    for n, (nm, a) in at.items():
        if n[:2] in _X6:
            c = I.facts(a); near = [(KIND6[k], f"{d:.2f}") for k, d in c.get("닿은_원자_Å", {}).items()]; L = c["I–I_Å"]
            touch.append((nm, f"{L[0]:.3f}", f"{L[1]:.3f}" if len(L) > 1 else None, c.get("I–I–I_°") and f"{c['I–I–I_°']:.1f}", *[z for k in near[:3] for z in k] + [None] * (6 - 2 * len(near[:3])), own(n)))
    g = rec["기준"]
    return {
        "0_structures_list.csv": table(["file", "description", "net_charge", "atoms", "formula", "method", "state", "note"], [(r["이름"], r["설명"], r["전하"], len(a), formula(a), r["방법"], r["상태"], own(r["종"])) for r, a in got]),
        "1_binding.csv": table(["iodine_species", "fragment", "net_charge", "answer", "dE_eV", "dG_1M_eV", "threshold_eV", "dE_Zn_radius_1.39_eV", "dE_wB97X-D4_eV", "dispersion_part_eV", "difference_between_two_searches_eV", "shapes_relaxed", "stayed_in_contact", "moved_away", "changed_shape", "not_finished", "iodine_split", "iodine_bonded_to_fragment", "note"], bind),
        "2_pairs.csv": table(["iodine_species", "fragment_A", "fragment_B", "dE_A_minus_B_eV", "dG_A_minus_B_eV", "difference_between_two_searches_eV", "threshold_eV", "answer", "why_not", "note"], pairs),
        "3_checks.csv": table(["iodine_species", "fragment", "quantity", "value_eV", "passed", "note"], checks + [("I2 + I- -> I3-", "none", "free energy at 1 M, measured " + ev(g["잰_값"]) + " eV", ev(g["ΔG"]), "yes" if g["된다"] else "no", None)]),
        "4_contacts.csv": table(["file", "I_I_1_Angstrom", "I_I_2_Angstrom", "I_I_I_degree", "tightest_contact", "distance_1_Angstrom", "second_contact", "distance_2_Angstrom", "third_contact", "distance_3_Angstrom", "note"], touch)}


def readme6(rec, got):
    return f"""Zn 분리막 바인더 계산 — I2 와 I3- 가 바인더에 닿을 때, 자료 묶음 ({rec['date']})

함께 보낸 페이지에 나온 표와 그림의 숫자, 그리고 계산한 분자 구조가 들어 있다.

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어다.
  0_structures_list.csv   구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법
  1_binding.csv           토막마다의 결합 에너지 (dE) 와 자유 에너지 (dG, 1 M), 답, 이완해 본 모양의 수. answer 가 답이다. 음수라는 것만으로 유리하다고 읽지 않는다
                          not recorded 는 앞 단계에서 받은 것이라 그 수를 따로 재지 않았다는 뜻이다
  2_pairs.csv             같은 요오드종에서 토막 둘씩 견준 답. answer 가 답이고, 까닭은 why_not 에 있다
  3_checks.csv            조건을 바꿨을 때의 값. 하나라도 no 면 cannot tell 로 적는다. 마지막 줄은 잰 값과 맞대 본 반응이다
  4_contacts.csv          요오드와 토막이 닿은 원자와 거리, 요오드끼리의 거리와 각

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나나 둘이다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 PAA3 은 반복 단위가 셋이고 곁가지가 양쪽으로 번갈아 놓였다는 뜻이다.

[쓰기 전에]
  · contact favourable 은 에너지와 자유 에너지가 둘 다 정해 둔 폭보다 더 내려가고 나머지 확인도 넘었을 때만 쓴 말이다.
  · contact unfavourable 이나 no lasting contact found 는 밀어내는 힘을 쟀다는 뜻이 아니다.
  · cannot tell 은 두 값이 같다는 뜻이 아니다. 이 계산과 탐색 범위로는 구분할 수 없다는 뜻이다.
  · -COO- 쪽에서 0.38 eV (Zn 반지름을 바꾸면 0.30 eV) 를 덜어 낸 것은 가정한 흔들림이다. 잰 오차의 한계가 아니라 답이 버티는지 보는 값이고, -COO- 와의 접촉이 유리하다 · 더 유리하다는 말에만 걸었다.
  · a lower structure may exist 가 적힌 줄은 더 낮은 꼴이 남아 있을 수 있는 분자를 쓴 것이다.
  · {NEAR6} 가 적힌 줄은 -COO- 와 I3- 처럼 음이온 둘이 맞닿은 쪽이 불리하거나 덜 유리하다는 답이다. 그 모양에서 물 모형이 얼마나 틀리는지는 따로 재지 않았다.
  · 물속의 값이다. 용매 없이 계산한 논문의 값과 크기를 견주지 않는다.
  · 분리막을 지나는 양이나 속도, 전지의 수명은 이 값에 들어 있지 않다.
  · 분자 여러 모양 가운데 찾은 가장 안정한 것 하나씩이다. 물속에서 이완한 구조다.
"""


def readme(rec, got):
    if rec.get("schema") == "zn_pack/step5":
        return readme5(rec, got)
    if rec.get("schema") == "zn_pack/step6":
        return readme6(rec, got)
    if rec.get("schema") == "zn_pack/step3":
        return readme3(rec, got)
    if rec.get("schema") == "zn_pack/step4":
        return readme4(rec, got)
    if rec.get("schema") == "zn_pack/step2":
        return readme2(rec, got)
    d = rec["date"]
    return f"""Zn 분리막 바인더 계산 — 자료 묶음 ({d})

함께 보낸 페이지에 나온 표와 그림의 숫자, 그리고 계산이 끝난 분자 구조가 들어 있다.

[tables] 표 — CSV 파일. 엑셀이나 Origin 에서 바로 열린다. 글은 영어다.
  0_structures_list.csv   구조 파일마다 무엇인지, 전하, 원자 수, 화학식, 계산 방법, 확정인지
  1_method_checks.csv     계산 방법을 문헌과 실험에 맞대 본 결과
  2_water_model.csv       프로그램과 물 모형의 설정을 바꿨을 때 값이 움직이는 폭
  3_Zn_O_distances.csv    Zn 과 산소 사이의 거리. binder 는 바인더의 산소, water 는 물의 산소
  4_hydrogen_bonds.csv    PAA 가 만든 수소 결합
  5_two_searches.csv      가장 안정한 모양을 두 번 따로 찾았을 때 두 답의 차이

[structures] 구조 {len(got)} 개 — 같은 구조를 두 가지 꼴로 넣었다.
  .cif   VESTA 에서 바로 열린다. 결정이 아니라 분자 하나다.
         상자는 파일을 열려고 붙인 것이라 격자 상수와 부피에는 뜻이 없다.
  .xyz   좌표만 든 파일 (단위 Å). VESTA, Avogadro, Mercury 에서 열린다.
  이름의 PAA 뒤 숫자는 반복 단위의 수다. COOH 는 수소가 붙은 꼴, COO- 는 수소 하나가 떨어진 꼴이다.

[쓰기 전에]
  · 계산이 진행 중이라 PAA 구조는 바뀔 수 있다. 14_Zn_5H2O_PAA3_COO- 는 다시 찾는 중이다.
  · 분자 여러 모양 가운데 지금까지 찾은 가장 안정한 것 하나씩만 넣었다.
  · 교환 에너지와 결합 에너지는 아직 없다. 나오는 대로 같은 꼴로 보낸다.
  · 원고 그림에 쓰려면 확정된 구조로 바꿔야 한다. 그때 다시 보낸다.
"""


def files(rec, root=REPO):
    """묶음의 모든 파일 {경로: 바이트}."""
    got = structures(rec, root)
    t = readme(rec, got)
    if rec.get("schema") == "zn_pack/step4":
        bad = [(r["이름"], len(s)) for r, s in ((r, around(at)) for r, at in got) for n in [next(x for x in NAMES4 if x[0] == r["종"])] if r["종"] != "h2o" and (sum(w for _, w in s) != n[2] or bool(len(s) - sum(w for _, w in s)) != bool(n[4]))]
        if bad or len(got) != len(NAMES4):
            raise Refuse(f"이름과 붙은 물의 수가 다른 구조 {bad} · 구조 {len(got)} 개")
    if rec.get("schema") == "zn_pack/step3":
        bad = [r["이름"] for r, at in got for s in [near3(at)] if (sum(w for _, w in s), sum(not w for _, w in s)) != NAMES3[r["종"]][3:]]
        if bad:
            raise Refuse(f"이름과 붙은 원자의 수가 다른 구조 {bad}")
    if rec.get("schema") == "zn_pack/step5":
        bad = [r["이름"] for r, at in got if formula(at) != FORM5[r["종"]]]
        if bad:
            raise Refuse(f"이름과 다른 구조 {bad}")
    if rec.get("schema") == "zn_pack/step6":
        import zn_iodine as I
        main = lambda n: n if n in _X6 else "w5o0_O1" if n == "zn_paa3rr_m" else "free" if n in _F6 else I.parse(n)["main"]; bad = [r["이름"] for r, at in got if I.shape(at) != main(r["종"]) or len(at) != I.count(r["종"])]
        if bad:
            raise Refuse(f"이름과 다른 구조 {bad}")
    if rec.get("schema") == "zn_pack/step2":
        bad = [r["이름"] for r, at in got if (r["종"].startswith("zn_") and [w for _, w in around(at)].count(True) != 5) or (r["종"].startswith("i3_") and sum(e == "I" for e, _ in at) != 3)]
        if bad:
            raise Refuse(f"이름과 다른 구조 {bad}")
    elif "14_Zn_5H2O_PAA3_COO-" in t and "14_Zn_5H2O_PAA3_COO-" not in {r["이름"] for r, _ in got}:
        raise Refuse("읽는 법에 적은 구조가 묶음에 없다")
    out = {"README.txt": b"\xef\xbb\xbf" + t.replace("\n", "\r\n").encode("utf-8")}
    for k, v in tables(rec, got).items():
        out[f"tables/{k}"] = v.encode("ascii")
    for r, at in got:
        c = plain(cif(r, at), r["이름"])
        p, q = [x for _, x in at], [x for _, x in back(c)]
        if [e for e, _ in at] != [e for e, _ in back(c)] or max(abs(S.dist(p[0], p[i]) - S.dist(q[0], q[i])) for i in range(len(p))) > 1e-5:
            raise Refuse(f"{r['이름']}: CIF 를 되읽은 원소나 거리가 다르다")
        out[f"structures/{r['이름']}.cif"] = c.encode("ascii")
        out[f"structures/{r['이름']}.xyz"] = plain(xyz(r, at), r["이름"]).encode("ascii")
    return out


def name_of(rec):
    return {"zn_pack/step5": "zn_esp_data_", "zn_pack/step6": "zn_iodine_data_", "zn_pack/step3": "zn_binder_comparison_data_", "zn_pack/step4": "zn_water_steps_data_", "zn_pack/step2": "zn_paa_length_data_"}.get(rec.get("schema"), "zn_binder_data_") + rec["date"].replace("-", "_")


def pack(rec, root=REPO):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for k, v in files(rec, root).items():
            i = zipfile.ZipInfo(f"{name_of(rec)}/{k}", STAMP)
            i.compress_type, i.external_attr, i.create_system = zipfile.ZIP_DEFLATED, 0o644 << 16, 3
            z.writestr(i, v)
    return b.getvalue()


def button(rec, z):
    return (f'\n<p><a class="get" download="{name_of(rec)}.zip" href="data:application/zip;base64,{base64.b64encode(z).decode()}">자료 내려받기 (ZIP, {len(z) / 1024:.0f} KB)</a></p>\n')


def inside(t):
    """페이지에 든 ZIP 의 속 {경로: 바이트} — 압축 바이트는 zlib 판마다 달라서 속으로 견준다."""
    m = re.search(r'href="data:application/zip;base64,([A-Za-z0-9+/=]+)"', (MARK.search(t) or [""])[0])
    if not m:
        return None
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(m[1]))) as z:
        return {n.split("/", 1)[1]: z.read(n) for n in z.namelist()}


def fill(rec, page, root=REPO):
    t = open(page, encoding="utf-8").read()
    if len(MARK.findall(t)) != 1:
        raise Refuse("페이지에 <!-- zn_pack --> … <!-- /zn_pack --> 자리가 하나 있어야 한다")
    new = MARK.sub(lambda m: m[1] + button(rec, pack(rec, root)) + m[2], t)
    open(page, "w", encoding="utf-8").write(new)


def check(rec, page, root=REPO):
    """페이지에 든 자료가 지금 기록과 같은가 → 다른 파일의 이름들 (없으면 빈 목록)."""
    a, b = inside(open(page, encoding="utf-8").read()), files(rec, root)
    if a is None:
        raise Refuse("페이지에 자료 묶음이 없다")
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


# ── 확인 ─────────────────────────────────────────────────────────────────────
def selftest():
    n, bad = 0, []

    def chk(c, m):
        nonlocal n
        n += 1
        if not c:
            bad.append(m)

    def refuses(f, word):
        try:
            f()
        except Refuse as e:
            return word in str(e)
        return False
    d = tempfile.mkdtemp(prefix="zn_pack_")
    # Zn 에 물 둘과 –COO⁻ (이웃에 –COOH) 가 붙은 장난감 — 손으로 센 답: 바인더 산소 2.00 Å · 물 2.10 · 2.20 Å
    toy = [("Zn", (0, 0, 0)), ("O", (2.0, 0, 0)), ("C", (2.75, 1.0, 0)), ("O", (2.2, 2.1, 0)), ("O", (-2.1, 0, 0)), ("H", (-2.4, 0.9, 0)), ("H", (-2.4, -0.9, 0)),
           ("O", (0, 2.2, 0)), ("H", (0.98, 2.2, 0)), ("H", (-0.4, 3.0, 0)), ("H", (3.8, 0.9, 0))]
    open(os.path.join(d, "a.xyz"), "w").write(f"{len(toy)}\nCoordinates from ORCA-job a E -1944.123456789\n" + "".join(f"{e} {p[0]} {p[1]} {p[2]}\n" for e, p in toy))
    q = 1 if (sum(Z[e] for e, _ in toy) - 1) % 2 == 0 else 0
    row = {"이름": "01_toy", "구조": "a.xyz", "전하": q, "설명": "toy", "방법": "r2SCAN-3c, ORCA 6.1.1", "상태": "final"}
    rec = {"date": "2026-01-02", "자료": [row, {**row, "이름": "14_Zn_5H2O_PAA3_COO-"}],
           "방법_확인": [dict(check="c", our=1.0, unit="eV", low=None, high=2, ref=1.5, result="within range", source="J. X 1, 2 (2026)")],
           "물_모형": [dict(quantity="q", environment="water", program="P", zn_radius_A=2.1, energy_eV=-0.5)],
           "두_묶음의_어긋남_eV": {"PAA 만": {"paa1_h": 0.0, "paa3rr_m": 0.0225}, "I₃⁻ 와 함께": {"i3_paa1_m": 0.01}, "Zn²⁺ 에 붙은 것": {"zn_paa3rr_m": 0.0684}}}
    F = files(rec, d)
    chk({k.split("/")[0] for k in F} == {"README.txt", "tables", "structures"} and len(F) == 1 + 6 + 4, f"파일의 수 {len(F)}")
    for k, v in F.items():
        chk(b"1944.12" not in v, f"{k}: ORCA 의 에너지가 새어 나갔다")
    T = {k: list(csv.reader(io.StringIO(v.decode()))) for k, v in F.items() if k.endswith(".csv")}
    r = T["tables/3_Zn_O_distances.csv"][1]
    chk(r[:4] == ["01_toy", "2.000", "2.100", "2.200"] and r[4:] == [""] * 4, f"거리 {r}")
    chk(T["tables/4_hydrogen_bonds.csv"][1:2] == [["01_toy", "water", "-COO-", "1.22"]], f"수소 결합 {T['tables/4_hydrogen_bonds.csv'][1:]}")
    two = T["tables/5_two_searches.csv"]
    chk(two[2][:4] == ["PAA alone", "three units", "-COO-", "0.0225"] and [x[-1] for x in two[1:]] == ["yes", "yes", "yes", "no, being searched again"], f"두 번 찾기 {two}")
    chk(T["tables/1_method_checks.csv"][1][3] == "", "없는 값은 빈칸이다")
    c = F["structures/01_toy.cif"].decode()
    B = back(c)
    chk([e for e, _ in B] == [e for e, _ in toy] and abs(S.dist(B[0][1], B[4][1]) - 2.1) < 1e-6, "CIF 를 되읽은 거리")
    chk("not a crystal" in c and "'P 1'" in c and formula(toy) == "C H5 O4 Zn", f"CIF 머리 · 화학식 {formula(toy)}")
    lo = [min(p[k] for _, p in B) for k in range(3)]
    chk(all(abs(x - PAD) < 1e-5 for x in lo), f"상자의 여백 {lo}")
    chk(F["README.txt"].startswith(b"\xef\xbb\xbf") and "구조 2 개" in F["README.txt"].decode("utf-8-sig"), "읽는 법의 머리와 수")
    chk(pack(rec, d) == pack(rec, d), "같은 기록이면 같은 ZIP")
    # 페이지
    pg = os.path.join(d, "p.html")
    open(pg, "w", encoding="utf-8").write("<p>a</p><!-- zn_pack --><!-- /zn_pack --><p>b</p>")
    chk(refuses(lambda: check(rec, pg, d), "자료 묶음이 없다"), "빈 페이지는 거절")
    fill(rec, pg, d)
    chk(check(rec, pg, d) == [] and open(pg, encoding="utf-8").read().endswith("<!-- /zn_pack --><p>b</p>"), "넣은 뒤에는 같다")
    fill(rec, pg, d)
    chk(open(pg, encoding="utf-8").read().count("data:application/zip") == 1, "두 번 넣어도 하나")
    chk(check({**rec, "물_모형": [{**rec["물_모형"][0], "energy_eV": -0.6}]}, pg, d) == ["tables/2_water_model.csv"], "바뀐 표를 이름으로 잡는다")
    open(pg, "w", encoding="utf-8").write("<p>자리가 없다</p>")
    chk(refuses(lambda: fill(rec, pg, d), "자리가 하나"), "자리 없는 페이지")
    # 거절
    one = lambda **k: {**rec, "자료": [{**row, **k}, rec["자료"][1]]}
    chk(refuses(lambda: files(one(전하=q + 1), d), "홀수"), "홀수 전자")
    chk(refuses(lambda: files(one(이름="14_Zn_5H2O_PAA3_COO-"), d), "겹친다"), "겹친 이름")
    chk(refuses(lambda: files(one(이름="a/b"), d), "파일 이름으로"), "길이 든 이름")
    chk(refuses(lambda: files(one(설명="–COO⁻"), d), "ASCII"), "ASCII 아닌 설명")
    chk(refuses(lambda: files(one(상태="E = -1944.123456"), d), "에너지로 보이는"), "에너지를 적은 상태")
    chk(refuses(lambda: files({**rec, "자료": [row]}, d), "읽는 법에 적은"), "읽는 법이 가리키는 구조가 없음")
    chk(refuses(lambda: words("pvdf"), "모르는 종"), "모르는 종")
    open(os.path.join(d, "short.xyz"), "w").write("5\nx\nZn 0 0 0\nO 2 0 0\n")
    chk(refuses(lambda: files(one(구조="short.xyz"), d), "원자 수"), "원자가 모자란 파일")
    # 4 단계 — 손으로 놓은 껍질 (물은 2.1 Å · –COO⁻ 는 1.9 와 2.0 Å · 밖의 물은 3.9 Å)
    import itertools
    k = os.path.join(d, "kept")
    os.makedirs(k)
    way = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

    def water(u, r):
        v = next(w for w in way if not any(a and b for a, b in zip(u, w)))
        o = [r * x for x in u]
        return [("O", tuple(o)), *[("H", tuple(o[i] + 0.6 * u[i] + s * 0.75 * v[i] for i in range(3))) for s in (1, -1)]]
    for sp, q, n_in, n_out, coo in NAMES4:
        at = [] if sp == "h2o" else [("Zn", (0.0, 0.0, 0.0))]
        W4 = way[:n_in] if not coo else way[1:1 + n_in]
        at += list(itertools.chain(*[water(u, 2.1 if sp != "h2o" else 0.0) for u in W4]))
        for u in ((-1, -1, -1), (-1, -1, 1))[:n_out]:
            o = [3.9 * x / math.sqrt(3) for x in u]
            at += [("O", tuple(o)), *[("H", tuple(o[i] + (0.96 * u[i] if i == j else 0.0) for i in range(3))) for j in (0, 1)]]
        if coo:
            at += [("O", (1.9, 0.0, 0.0)), ("O", (1.9, 2.2, 0.0) if n_in > 3 else (1.35, 1.475, 0.0)), ("C", (2.5, 1.1, 0.0)), ("H", (3.6, 1.1, 0.0))]
        open(os.path.join(k, sp + ".xyz"), "w").write(f"{len(at)}\nCoordinates from ORCA-job x E -2001.987654321\n" + "".join(f"{e} {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n" for e, p in at))
    zero = dict.fromkeys(("기체E", "물속E", "물속G", "반지름E", "혼성E"), 1.25)
    T4 = {"먼": [{"줄": a, "물": [m, m - 1], **zero, **({"기체E": None} if (a, m) == ("–COO⁻ 있음", 1) else {})} for a, top in (("바인더 없음", 6), ("–COO⁻ 있음", 5)) for m in range(top, 0, -1)],
          "곁": [], "첫_단계의_차 (–COO⁻ 있음 − 없음)": {"먼": dict(zero, 물속E=-0.2), "곁": dict(zero, 물속E=-0.1)}, "첫_단계_종의_가장_넓은_훑기_폭": 0.13, "첫_단계의_말": "갈리지 않는다 (문턱 0.13 eV)"}
    json.dump({"표": T4, "봉인": "0" * 64}, open(os.path.join(d, "r.json"), "w", encoding="utf-8"), ensure_ascii=False)
    chk(refuses(lambda: step4("r.json", "kept", "2026-01-02", d), "정해 둔 것과 다르다"), "4 단계: 정해 둔 판독이 아님"); r4 = step4("r.json", "kept", "2026-01-02", d, pinned=False)
    F4 = files(r4, d)
    T = {q: list(csv.reader(io.StringIO(v.decode()))) for q, v in F4.items() if q.endswith(".csv")}
    chk(len(F4) == 1 + 4 + 34 and {len(T["tables/1_steps.csv"]), len(T["tables/2_first_water.csv"])} == {12, 6}, f"4 단계: 파일 {len(F4)}")
    chk(not any(b"2001.98" in v or b"1944.12" in v for v in F4.values()), "4 단계: 전체 에너지가 새지 않는다")
    s = T["tables/1_steps.csv"]
    chk(s[1][:4] == ["water only", "6", "5", "1.250"] and s[-1][:5] == ["with one -COO-", "1", "0", "", "1.250"] and [x[-1] == "yes" for x in s[1:]] == [True] + [False] * 5 + [True] + [False] * 4, f"4 단계: 단계의 표 {s[-1]}")
    s = T["tables/2_first_water.csv"]
    chk([x[-1] for x in s[1:]] == ["0.13"] * 4 + ["sign only"] and s[1][2] == "-0.200" and s[5][2] == "-0.100", f"4 단계: 첫 물의 표 {s}")
    s = {x[0]: x[1:] for x in T["tables/3_Zn_O_distances.csv"][1:]}
    chk(s["01_Zn_6H2O"] == ["", ""] + ["2.100"] * 6 + ["0"] and s["08_Zn_4H2O_plus_2_outside"][-1] == "2" and s["10_Zn_4H2O_COO-"][:2] == ["1.900", ""] and s["14_Zn_COO-"] == ["1.900", "2.000", *[""] * 6, "0"] and "17_H2O" not in s, f"4 단계: 거리 {s['14_Zn_COO-']}")
    chk("구조 17 개" in F4["README.txt"].decode("utf-8-sig") and name_of(r4) == "zn_water_steps_data_2026_01_02", "4 단계: 읽는 법과 이름")
    open(pg, "w", encoding="utf-8").write("<!-- zn_pack --><!-- /zn_pack -->")
    fill(r4, pg, d)
    chk(check(r4, pg, d) == [] and check({**r4, "표": {**T4, "첫_단계_종의_가장_넓은_훑기_폭": 0.0}}, pg, d) == ["tables/2_first_water.csv"], "4 단계: 페이지에 넣고 견준다")
    os.rename(os.path.join(k, "w3.xyz"), os.path.join(k, "w3.bak"))
    chk(refuses(lambda: step4("r.json", "kept", "2026-01-02", d, pinned=False), "구조가 없다"), "4 단계: 없는 구조")
    open(os.path.join(k, "w3.xyz"), "w").write(open(os.path.join(k, "w4.xyz")).read())
    chk(refuses(lambda: files(r4, d), "붙은 물의 수가 다른"), "4 단계: 이름과 다른 구조")
    json.dump({"표": {**T4, "첫_단계의_말": "아직 — 값이 다 안 모였다"}, "봉인": "0" * 64}, open(os.path.join(d, "r2.json"), "w", encoding="utf-8"), ensure_ascii=False)
    chk(refuses(lambda: step4("r2.json", "kept", "2026-01-02", d, pinned=False), "아직이다"), "4 단계: 덜 끝난 판독")
    # 2 단계 — 실제 이완한 구조 (3일차 것) 를 답처럼 놓고, 없는 종은 같은 꼴로 채운다
    k2, src2 = os.path.join(d, "kept2"), os.path.join(REPO, "db", "structures", "zn_step2_interim_2026_12_29")
    os.makedirs(k2)
    sp2 = [f"{p}{c}_{s}" for p, *_ in KIND2 for c in list(CHAIN2.values())[:3] for s in FORM2]
    for sp in sp2:
        g = os.path.join(src2, sp + ".xyz")
        if not os.path.exists(g):
            g = os.path.join(src2, re.sub(r"paa\d(?:rr|r)?", "paa1", sp) + ".xyz")
        open(os.path.join(k2, sp + ".xyz"), "w").write(open(g, encoding="utf-8").read())
    I2 = {sp: {"없음": "x"} if sp == "i3_paa3rr_m" else {"파일": sp + ".xyz", "세트": "s", "이름표": "A1", "잡": sp + "__A1_opt", "전하": {"zn": 2, "i3": -1}.get(sp[:2], 0) - sp.endswith("_m"), "용매": "smd18" if sp[:2] == "i3" else "smd", "파일_sha256": hashlib.sha256(open(os.path.join(k2, sp + ".xyz"), "rb").read()).hexdigest()} for sp in sp2}
    seal2 = lambda **k: json.dump({"종": {**I2, **k}}, open(os.path.join(k2, "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)
    seal2()
    tab2 = {f"사슬 {u} {ko}": {"교환_ΔE": -0.1 * u, "교환_ΔG": 0.1 * u, "교환_ΔG_5+1": 0.0, "I3_결합_E": None if (u, s) == (3, "m") else -0.2, "폭": {"토막": 0.0, "Zn": 0.03, "I3": 0.01}} for u in (1, 2, 3) for s, (ko, _) in FORM2.items()}
    pick2 = lambda sps, off: {"고른_구조": {sp: {"고른_세트": "s", "이름표": "A1", "잡": "fq"} for sp in sps if sp not in off}, "센_수": {sp: {"본_것": 9, "남은_것": 0, "떨어진_것": 9, "다른_꼴": 0, "실패": 0} for sp in sps if sp[:3] == "i3_"}}
    D2 = {"말": "사슬 4 를 더한다 — x", **pick2(sp2, ("i3_paa3rr_m",)), "변화_2→3_eV": dict(zip(QUANTITY2, (0.1, 0.1, 0.0, -0.05, "하나만 붙음"))), "표_eV": tab2, "고르기": {"말": "고르기를 바꿔도 같다"}, "표지": {"더 낮은 꼴이 남아 있을 수 있다": {"i3_paa2r_h": "x", "paa1_m": "y", "zn_paa1_m": "z"}}}
    import zn_chain as C2
    import zn_rules as Q2
    put2 = lambda f_, x, seal=True: json.dump(Q2.close(x, C2.KIND, {n_: Q2.seal_of(n_) for n_ in list(Q2.CHAIN_SETS)[:1]}) if seal else x, open(os.path.join(d, f_), "w", encoding="utf-8"), ensure_ascii=False)
    put2("c.json", D2); r2 = step2("c.json", "kept2", "2026-01-03", d)
    F2 = files(r2, d)
    T = {q: list(csv.reader(io.StringIO(v.decode()))) for q, v in F2.items() if q.endswith(".csv")}
    chk(len(F2) == 1 + 5 + 34 and [x["이름"] for x in r2["자료"]][::6] == ["01_PAA1_COOH", "07_Zn_5H2O_PAA1_COOH", "13_I3-_PAA1_COOH"] and [x["전하"] for x in r2["자료"]] == [0, -1] * 3 + [2, 1] * 3 + [-1, -2] * 2 + [-1], f"2 단계: 파일 {len(F2)} · 이름과 전하")
    v2 = T["tables/1_values_by_length.csv"]
    chk(v2[1][:5] == ["one unit", "-COOH", "-0.100", "0.100", "-0.200"] and v2[6][4] == "not bound" and [x[-1] for x in v2[1:]] == ["", "a lower shape may exist for the PAA; a lower shape may exist for the Zn complex", "a lower shape may exist for the I3 pair", "", "", "no lasting contact found: 9 relaxed, 0 kept, 9 left, 0 changed shape, 0 failed"], f"2 단계: 길이마다의 값 {v2[1:]}")
    c2 = T["tables/2_change_from_two_to_three_units.csv"]
    chk([x[-1] for x in c2[1:]] == ["no", "no", "yes", "yes", "no"] and c2[5][1] == "bound at one length only", f"2 단계: 문턱 안인가 {c2}")
    chk(len(T["tables/3_Zn_O_distances.csv"]) == 7 and name_of(r2) == "zn_paa_length_data_2026_01_03" and all(w in F2["README.txt"].decode("utf-8-sig") for w in ("구조 17 개", "2_change_from_two_to_three_units.csv")) and not any(re.search(rb"-\d{3,}\.\d{5,}", v) for v in F2.values()), "2 단계: 거리 · 이름 · 읽는 법 · 전체 에너지가 없다")
    put2("s.json", {**D2, "고르기": {"말": "고르기에 민감하다"}}); chk("달라질 수 있다" in files(step2("s.json", "kept2", "2026-01-03", d), d)["README.txt"].decode("utf-8-sig") and "달라질 수 있다" not in F2["README.txt"].decode("utf-8-sig"), "2 단계: 고르기에 민감한 판독이면 읽는 법에 그렇게 적는다")
    for k, v in (("전하", 5), ("용매", "smd18"), ("파일_sha256", "0")):
        seal2(paa2r_h={**I2["paa2r_h"], k: v})
        chk(refuses(lambda: step2("c.json", "kept2", "2026-01-03", d), "INDEX.json"), f"2 단계: {k} 이 구조의 기록과 다름")
    for k, v in (("이름표", "B7"), ("세트", "other"), ("잡", "paa2r_h__A1_po")):
        seal2(paa2r_h={**I2["paa2r_h"], k: v}); chk(refuses(lambda: step2("c.json", "kept2", "2026-01-03", d), "고른 것이 아니다"), f"2 단계: 모은 구조의 {k} 이 판독이 고른 것과 다름")
    seal2(); put2("ask.json", {**D2, "말": "사용자에게 묻는다 — x"}); chk(refuses(lambda: step2("ask.json", "kept2", "2026-01-03", d), "먼저 여쭙는다"), "2 단계: 3 → 4 도 문턱을 넘은 판독은 묶지 않는다")
    put2("c2.json", D2, False); chk(refuses(lambda: step2("c2.json", "kept2", "2026-01-03", d), "확정 기록이 아니다"), "2 단계: 확정 기록이 아닌 판독")
    for more in ({"변화_3→4_eV": {}}, {"표_eV": {**tab2, "사슬 4 –COOH": tab2["사슬 3 –COOH"]}}):
        put2("c3.json", {**D2, **more}); chk(refuses(lambda: step2("c3.json", "kept2", "2026-01-03", d), "의 판독이 아니다"), "2 단계: 사슬 4 의 변화나 값이 하나만 든 판독")
    D4 = {**D2, "말": "사슬 3 으로 굳힌다 — x", "변화_3→4_eV": dict(zip(QUANTITY2, (0.01, 0.02, 0.01, -0.05, "둘 다 안 붙음"))), "표_eV": {**tab2, **{f"사슬 4 {ko}": {**tab2["사슬 3 " + ko], "교환_ΔG": 0.44} for ko, _ in FORM2.values()}}}; more4 = {}
    for sp in [f"{p}paa4rrr_{s}" for p, *_ in KIND2 for s in FORM2]:
        open(os.path.join(k2, sp + ".xyz"), "w").write(open(os.path.join(k2, sp.replace("4rrr", "1") + ".xyz")).read()); more4[sp] = {"없음": "x"} if sp == "i3_paa4rrr_m" else {**I2[sp.replace("4rrr", "1")]}
    D4.update(pick2(sp2 + list(more4), ("i3_paa3rr_m", "i3_paa4rrr_m"))); more4 = {sp: x if "없음" in x else {**x, "파일": sp + ".xyz", "잡": sp + "__A1_opt"} for sp, x in more4.items()}; seal2(**more4); put2("f.json", D4); r4 = step2("f.json", "kept2", "2026-01-04", d); F4 = files(r4, d); T4_ = {q: list(csv.reader(io.StringIO(v.decode()))) for q, v in F4.items() if q.endswith(".csv")}; rd4 = F4["README.txt"].decode("utf-8-sig"); g4 = T4_["tables/2_change_when_one_unit_is_added.csv"]
    chk(len(F4) == 1 + 5 + 34 + 10 and [x["이름"] for x in r4["자료"]][6:9] == ["07_PAA4_COOH", "08_PAA4_COO-", "09_Zn_5H2O_PAA1_COOH"] and "tables/2_change_from_two_to_three_units.csv" not in F4 and [x[:2] for x in T4_["tables/1_values_by_length.csv"][7:]] == [["four units", "-COOH"], ["four units", "-COO-"]] and T4_["tables/1_values_by_length.csv"][7][3] == "0.440", f"2 단계 · 사슬 4: 파일 {len(F4)} · 넷째 길이의 구조와 값이 들어 있다")
    chk(g4[0][0] == "growth" and [x[0] for x in g4[1:]] == ["two to three units"] * 5 + ["three to four units"] * 5 and [x[-1] for x in g4[6:]] == ["yes"] * 4 + ["not evaluated"] and g4[10][2] == "not bound at either length" and "not evaluated 는 두 길이에서 다 떨어져" in rd4 and "not evaluated" not in F2["README.txt"].decode("utf-8-sig") and "더 낮은 꼴이 남아 있을 수 있다" in rd4, "2 단계 · 사슬 4: 두 걸음의 변화가 한 표에 · 두 길이에서 다 떨어진 줄은 문턱 안이라고 적지 않는다")
    chk("2_change_when_one_unit_is_added.csv" in rd4 and "셋에서 넷으로" in rd4 and "5일차 묶음 대신" in rd4 and "3일차" not in rd4 and "3일차" in F2["README.txt"].decode("utf-8-sig") and "5일차" not in F2["README.txt"].decode("utf-8-sig"), "2 단계 · 사슬 4: 읽는 법이 어느 묶음을 바꿔 쓰는지 말한다"); seal2()
    chk(refuses(lambda: tables2({**r2, "변화_2→3_eV": {**r2["변화_2→3_eV"], "x": 0.0}}, []), "줄이 다르다"), "2 단계: 모르는 변화의 줄")
    chk(refuses(lambda: files({**r2, "자료": [dict(x, 구조="kept2/paa1_h.xyz", 전하=0) if x["종"] == "i3_paa1_h" else x for x in r2["자료"]]}, d), "이름과 다른 구조 ['13_"), "2 단계: I 가 없는 구조를 I₃⁻ 라고 적음")
    open(os.path.join(k2, "zn_paa1_h.xyz"), "w").write(open(os.path.join(REPO, "db/inputs/zn_step4_2026_12_28/starts/coo_w4__A1.xyz")).read())
    chk(refuses(lambda: files({**r2, "자료": [dict(x, 전하=1) if x["종"] == "zn_paa1_h" else x for x in r2["자료"]]}, d), "이름과 다른 구조"), "2 단계: 물이 넷인 구조를 다섯이라고 적음")
    # 3 단계 — 만든 판독과 시작 구조 (zn_rank.toy · toy_kept). PVDF 가 이완에서 떨어진 갈래도 본다
    import zn_rank as R
    five3 = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}; csv_ = lambda F_: {q: list(csv.reader(io.StringIO(v.decode("utf-8-sig")))) for q, v in F_.items() if q.endswith(".csv")}; of3 = lambda L_, *k_: [x for x in L_ if tuple(x[:len(k_)]) == k_]

    def put3(nm, gone=(), lost=(), edit=None, after=None, **k):
        R.toy_kept(os.path.join(d, "kept3" + nm), lost); doc = R.toy_closed(edit, gone=gone, **k); after and after(doc); json.dump(doc, open(os.path.join(d, f"o{nm}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        return lambda: step3(f"o{nm}.json", "kept3" + nm, "2026-01-05", d)
    r3 = put3("a", five=five3, acid={"hy": 0.33})(); F3 = files(r3, d); T3 = csv_(F3)
    chk(len(F3) == 1 + 5 + 36 and [x["전하"] for x in r3["자료"]] == [1, 1, 2, 2, 2, 2, -1, -1, 0, 0, 0, 0, 0, 0, -2, -2, 0, 0] and r3["자료"][4]["이름"] == "05_Zn_5H2O_PVDF3" and name_of(r3) == "zn_binder_comparison_data_2026_01_05", f"3 단계: 파일 {len(F3)} · 이름과 전하")
    p3, c3, v3, z3 = (T3[f"tables/{x}.csv"] for x in ("1_pairs", "2_checks", "3_values_behind_the_differences", "4_Zn_distances"))
    chk(p3[2] == ["PAA -COO-", "PVDF F", "-0.800", "0.032", "0.10", "A is favoured", "", ""] and p3[6][:6] == ["PVDF F", "cellulose O", "0.230", "0.032", "0.05", "B is favoured"] and p3[4][5:] == ["A is favoured", "", ""] and p3[5][5:] == ["cannot tell", "energy with wB97X-D4", ""], f"3 단계: 짝의 답과 못 넘은 확인 {p3[5]}")
    chk([x[2:] for x in of3(c3, "PAA -COOH", "PVDF F")] == [["PAA3rr_COOH", "PVDF3", w_, v_, "yes", ""] for w_, v_ in (("free energy", "-0.300"), ("energy", "-0.300"), ("energy with wB97X-D4", "-0.020"), ("free energy with Zn radius 1.39 Angstrom", "-0.300"), ("free energy with one water kept in the second shell", "-0.400"))] and [x[5:7] for x in of3(c3, "PAA -COOH", "cellulose O") if x[4] == "energy with wB97X-D4"] == [["0.210", "no"]], "3 단계: 확인마다의 차와 넘었는지 · 어느 토막의 것인지")
    chk([x[:4] for x in v3[1:7]] == [["one water replaced by PAA -COO-", "PAA3rr_COO-", "-0.450", "-0.450"], ["one water replaced by PAA -COO-", "PAA3mm_COO-", "-0.390", "-0.390"], ["one water replaced by PAA -COOH", "PAA3rr_COOH", "0.050", "0.050"], ["one water replaced by PAA -COOH", "PAA3mm_COOH", "0.110", "0.110"], ["one water replaced by PVDF F", "PVDF3", "0.350", "0.350"], ["one water replaced by cellulose O", "cellulose", "0.120", "0.120"]] and [x[-1] for x in v3[1:4]] == ["only for taking differences between binders", "only for taking differences between binders; not used: the other arrangement is lower", "only for taking differences between binders"] and v3[7][-1] == "method check" and len(v3) == 8, "3 단계: 차이를 낸 재료에는 배열마다의 값과 쓰는 법이 붙는다 · 셈하지 않은 식은 싣지 않는다")
    chk(len(z3) == 1 + 10 and [sum(bool(q) for q in x[3:]) for x in z3[1:]] == [5] * 6 + [4, 4, 5, 6] and [sum(bool(q) for q in x[1:3]) for x in z3[1:]] == [1] * 6 + [2, 2, 1, 0], "3 단계: 거리 표의 물과 바인더의 수")
    q3 = tables({**r3, "그_밖의_식": [*r3["그_밖의_식"][:-2], *(dict(x, E=-1.0, G=-1.2, 반지름E=-1.0, 혼성E=-1.0, 폭=0.01) for x in r3["그_밖의_식"][-2:])]}, [])["3_values_behind_the_differences.csv"]; q3 = list(csv.reader(io.StringIO(q3.decode("utf-8-sig") if isinstance(q3, bytes) else q3)))
    chk([x[-1] for x in q3[-2:]] == ["not comparable with the rows above"] * 2 and "side groups on one side" in q3[-1][0], "3 단계: 물 둘을 내보내는 식에는 견주지 말라고 적는다")
    m3 = F3["README.txt"].decode("utf-8-sig"); chk("구조 18 개" in m3 and "따로 두 번 찾은 답 (자유 에너지로 0.03 eV 차)" in m3 and all(q.split("/")[1] in m3 for q in F3 if q.startswith("tables/")) and "붙잡는 힘이 아니다" in m3 and "두 값이 같다는 뜻이 아니다" in m3 and "잰 오차의 한계가 아니라 답이 버티는지 보는 값" in m3 and "각을 150° 로 조여도 같은 구조가 답이다" in m3 and "차이의 부호만 보고 순서를 읽지 않는다" in m3 and "a lower structure may exist" not in m3, "3 단계: 설명 파일이 표와 구조를 다 말하고, 읽을 때 조심할 것을 적는다")
    none3 = "no stable first-shell structure was found in which the F of PVDF takes the place of one water (this model and this search): 12 relaxed, 0 kept the contact, 12 left the first shell, 0 took another shape, 0 failed"
    rb = put3("b", ("pvdf",), ("pvdf_w5",))(); Tb = csv_(files(rb, d)); v_ = Tb["tables/3_values_behind_the_differences.csv"]
    chk(len(rb["자료"]) == 17 and not any("Zn" in x["이름"] and "PVDF" in x["이름"] for x in rb["자료"]) and Tb["tables/1_pairs.csv"][2][2:] == ["", "", "", "no value", "", none3] and of3(v_, "one water replaced by PVDF F") == [["one water replaced by PVDF F"] + [""] * 8 + [none3]] and not any("PVDF F" in x[:2] for x in Tb["tables/2_checks.csv"]), "3 단계: 떨어진 바인더는 값 없이 허락한 말 (규칙 23) 과 본 구조의 수 다섯만 남는다")
    chk(Tb["tables/1_pairs.csv"][1][5] == WAITING3 and of3(Tb["tables/2_checks.csv"], "PAA -COO-", "PAA -COOH")[-1][5:7] == ["", WAITING3] and not any("favoured" in y for q, L_ in Tb.items() for x in L_[1:] for y in x), "3 단계: 다섯 + 하나가 남은 짝에는 어느 쪽이 낫다는 말이 어느 표에도 없다")
    ro = put3("o", ("paa3mm_h",), ("zn_paa3mm_h",), five=five3)(); To = csv_(files(ro, d)); chk([x[5:] for x in of3(To["tables/1_pairs.csv"], "PAA -COOH", "PVDF F")] == [["A is favoured", "", "only one arrangement of the side groups kept the contact; the answer holds for that arrangement only"]] and [x[-1] for x in of3(To["tables/3_values_behind_the_differences.csv"], "one water replaced by PAA -COOH", "PAA3mm_COOH")] == [none3.replace("the F of PVDF", "the O of PAA -COOH")], "3 단계: 배열 하나가 떨어졌으면 그 배열의 수를 적고, 답은 남은 배열의 것이라고 적는다")
    rf = put3("f", five=five3, bias=0.13, acid={"e": 0.284, "other": 0.025}, low=("zn_paa3rr_m", "so4_w6x"))(); Tf = csv_(files(rf, d)); one, each, chk_ = (Tf[f"tables/{x}.csv"] for x in ("1_pairs", "5_pairs_for_each_arrangement", "2_checks"))
    chk([x[5] for x in of3(one, "PAA -COOH", "PVDF F")] == ["depends on the arrangement of the side groups"] and [(x[2], x[3], x[6]) for x in of3(each, "PAA -COOH", "PVDF F")] == [("PAA3rr_COOH", "PVDF3", "A is favoured"), ("PAA3mm_COOH", "PVDF3", "cannot tell")] and "tables/5_pairs_for_each_arrangement.csv" not in F3 and "5_pairs_for_each_arrangement.csv" in files(rf, d)["README.txt"].decode("utf-8-sig"), "3 단계: 두 배열의 답이 갈리면 배열마다의 표를 더한다 (겹치지 않으면 없다)")
    chk([(x[2], x[6]) for x in of3(chk_, "PAA -COOH", "PVDF F") if x[4] == "free energy"] == [("PAA3rr_COOH", "yes"), ("PAA3mm_COOH", "no")] and [x[4] for x in of3(chk_, "PAA -COO-", "PVDF F") if "sulfate" in x[4]] == [f"free energy with -COO- made less favourable by {y} eV (from the sulfate test)" for y in ("0.14", "0.12")], "3 단계: 확인의 표에도 두 배열을 다 싣는다 · 황산 이온의 두 끝은 옮긴 쪽과 크기로 적는다")
    f1 = "a lower structure may exist: Zn_5H2O_PAA3rr_COO-"; chk([bool(x[7]) for x in one[1:]] == [True] * 3 + [False] * 3 and one[1][7] == f1 and p3[1][7] == "" and all(x[7] == f1 for x in of3(chk_, "PAA -COO-", "PVDF F")) and f1 in of3(Tf["tables/3_values_behind_the_differences.csv"], "one water replaced by PAA -COO-", "PAA3rr_COO-")[0][-1] and [x[-1] for x in Tf["tables/3_values_behind_the_differences.csv"] if x[0].startswith("sulfate ion: from") and "stays" in x[0]] == ["method check; a lower structure may exist: Zn_6H2O_SO4_outside"] and [x[-1] for x in Tf["tables/0_structures_list.csv"] if x[-1]][1:] == [f1, "a lower structure may exist: Zn_6H2O_SO4_outside"] and "a lower structure may exist" in files(rf, d)["README.txt"].decode("utf-8-sig"), "3 단계: 더 낮은 꼴이 남아 있을 수 있는 종은 그 종이 든 줄마다 적는다 (짝 · 확인 · 값 · 방법 확인 · 구조 목록)")
    R.toy_kept(os.path.join(d, "kept3e")); at5 = S.read_xyz(os.path.join(d, "kept3e", "pvdf_w5.xyz")); zn5 = next(p for e, p in at5 if e == "Zn"); o5 = next(p for e, p in at5 if e == "O"); u5 = [(a - b) / S.dist(o5, zn5) for a, b in zip(o5, zn5)]
    out5 = "".join(f"{e} {' '.join(str(c + 2.0 * k * (S.dist(p, o5) < 1.2)) for c, k in zip(p, u5))}\n" for e, p in at5); open(os.path.join(d, "kept3e", "pvdf_w4_out1.xyz"), "w").write(f"{len(at5)}\nx\n{out5}"); C5 = "zn_step3c_2099_01_02"
    ix5 = json.load(open(os.path.join(d, "kept3e", "INDEX.json"), encoding="utf-8")); ix5["종"].update(pvdf_w4_out1={"파일": "pvdf_w4_out1.xyz", "세트": C5, "이름표": "A3", "잡": "pvdf_w4_out1__A3_opt", "파일_sha256": hashlib.sha256(open(os.path.join(d, "kept3e", "pvdf_w4_out1.xyz"), "rb").read()).hexdigest()}, cell_w4_out1={"없음": "이완하면 꼴이 바뀐다"}); json.dump(ix5, open(os.path.join(d, "kept3e", "INDEX.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(R.toy_closed(lambda x: x["고른_구조"].update(pvdf_w4_out1={"고른_세트": C5, "이름표": "A3", "잡": "fq", "E": 0.0, "G": 0.0}), five={**five3, "셀룰로스": None}), open(os.path.join(d, "oe.json"), "w", encoding="utf-8"), ensure_ascii=False); re5 = step3("oe.json", "kept3e", "2026-01-05", d); T5 = csv_(files(re5, d))
    chk([(x["이름"][3:], x["전하"]) for x in re5["자료"] if "outside" in x["이름"] and "SO4" not in x["이름"]] == [("Zn_4H2O_PVDF3_plus_1_outside", 2)] and [x[1:] for x in T5["tables/4_Zn_distances.csv"] if "PVDF3_plus" in x[0]][0][-2:] == ["", ""], "3 단계: 여섯째 확인의 구조도 싣는다 · 물이 넷이다")
    six3 = "free energy with one water kept in the second shell"; v5_ = T5["tables/3_values_behind_the_differences.csv"]; chk([x[2:] for x in of3(T5["tables/1_pairs.csv"], "PAA -COO-", "cellulose O")] == [["-0.570", "0.032", "0.10", "cannot tell", six3, ""]] and ["PAA -COO-", "cellulose O", "PAA3rr_COO-", "cellulose", six3, "", "no, this arrangement does not survive relaxation", ""] in T5["tables/2_checks.csv"] and of3(v5_, "one water replaced by cellulose O")[0][-1].endswith("does not survive relaxation") and of3(v5_, "one water replaced by PVDF F")[0][-1] == "only for taking differences between binders", "3 단계: 여섯째 확인의 모양이 안 남은 짝은 빈칸이 아니라 그렇게 적는다")
    chk(refuses(put3("c", hole=("cell",)), "아직이다"), "3 단계: 덜 모인 판독")
    chk(refuses(put3("d", (), ("pvdf_w5",)), "답이 된 구조가 없다"), "3 단계: 값은 있는데 구조가 없는 바인더")
    chk(refuses(put3("g", five=five3, after=lambda x: x.pop("확정")), "확정 기록이 아니다") and refuses(put3("h", five=five3, after=lambda x: x.update(무효={"까닭": "x"})), "못 쓰게 된") and refuses(put3("i", five=five3, after=lambda x: x["바인더"]["PVDF"].update(G=9.0)), "지문이 다르다") and refuses(put3("j", five=five3, edit=lambda x: x["고른_구조"]["cell"].update(이름표="B4")), "판독이 고른 것이 아니다"), "3 단계: 확정 기록이 아니거나 · 못 쓰게 되었거나 · 손댄 판독 · 판독이 고른 것이 아닌 구조")
    open(os.path.join(d, "kept3a", "pvdf.xyz"), "a").write("\n"); chk(refuses(lambda: step3("oa.json", "kept3a", "2026-01-05", d), "INDEX.json 의 지문과 다르다"), "3 단계: 기록과 다른 구조 파일")
    chk(refuses(lambda: files({**r3, "자료": [dict(x, 구조="kept3a/zn_paa3rr_h.xyz") if x["종"] == "pvdf_w5" else x for x in r3["자료"]]}, d), "나눠떨어") or refuses(lambda: files({**r3, "자료": [dict(x, 구조="kept3a/so4_w6x.xyz") if x["종"] == "so4_w5_out1" else x for x in r3["자료"]]}, d), "붙은 원자의 수가 다른"), "3 단계: 둘째 껍질의 황산 이온을 맞닿았다고 적음")
    chk(near3([("Zn", (0, 0, 0)), ("O", (2.1, 0, 0)), ("H", (2.4, 0.9, 0)), ("H", (2.4, -0.9, 0)), ("O", (-2.0, 0, 0)), ("H", (-2.6, 0.8, 0)), ("F", (0, 2.45, 0)), ("O", (0, -2.7, 0))]) == [(2.0, False), (2.1, True), (2.45, False)], "3 단계: 물 = 수소가 둘 달린 산소 · 2.60 Å 밖은 세지 않는다")
    # 5 단계 — 만든 판독 (zn_esp.toy) 과, 위에서 만든 구조 폴더의 것을 대표로
    import zn_esp as E
    one5 = {n_: E.Q.seal_of(n_) for n_ in list(E.Q.CHAIN_SETS)[:1]}

    def put5(nm, change=None, wrong=None, seal=True, other=None, **k):
        q5 = os.path.join(d, "kept5" + nm); os.makedirs(q5); r_, ix_ = E.toy(**k), {}
        for g in PIECE5:
            sp = r_["토막"][g]["배좌"][g]["종"]; b5 = open(os.path.join(d, "kept3b" if g == "pvdf" else "kept3a", (wrong if wrong and g == "cell" else sp) + ".xyz"), "rb").read(); open(os.path.join(q5, g + ".xyz"), "wb").write(b5)
            ix_[g] = {"파일": g + ".xyz", "파일_sha256": hashlib.sha256(b5).hexdigest()}; r_["토막"][g]["배좌"][g]["파일_sha256"] = ix_[g]["파일_sha256"]
        change and change(r_, ix_); r_ = E.Q.close(r_, E.KIND, one5); json.dump({"판독": other or r_["확정"]["지문"], "종": ix_}, open(os.path.join(q5, "INDEX.json"), "w", encoding="utf-8")); json.dump(r_ if seal else {a_: b_ for a_, b_ in r_.items() if a_ != "확정"}, open(os.path.join(d, f"e{nm}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        return lambda: step5(f"e{nm}.json", "kept5" + nm, "2026-01-07", d)
    csv5 = lambda F_: {q[7:-4]: list(csv.reader(io.StringIO(v.decode()))) for q, v in F_.items() if q.endswith(".csv")}
    r5 = put5("a")(); F5 = files(r5, d); T5 = csv5(F5)
    chk(len(F5) == 1 + 4 + 8 and [(x["이름"], x["전하"]) for x in r5["자료"]] == [("01_PVDF3", 0), ("02_PAA3rr_COOH", 0), ("03_cellulose", 0), ("04_PAA3rr_COO-", -1)] and name_of(r5) == "zn_esp_data_2026_01_07" and [x[4] for x in T5["0_structures_list"][1:]] == ["C7 H10 F6", "C10 H16 O6", "C14 H26 O11", "C10 H15 O6"], f"5 단계: 파일 {len(F5)} · 이름 · 전하 · 화학식")
    s5 = {tuple(x[:4:2]) + (x[3],): x[4:] for x in T5["1_extremes_per_site"][1:]}
    chk(s5["PVDF", "F of C-F", "lowest"] == ["-21.0", "-28.0", "-17.0", "3", "3", ""] and s5["PAA -COOH form", "O of C=O in -COOH", "lowest"] == ["-35.0", "-38.0", "-33.0", "3", "3", ""] and s5["PAA -COO- form", "O of -COO-", "lowest"][:1] == ["-160.0"] and s5["cellulose", "H of C-OH", "highest"] == ["46.0", "44.0", "46.0", "3", "3", ""], "5 단계: 자리마다의 값과 모양 사이의 범위")
    T5b = csv5(files(put5("j", once=[("pvdf", "F: C–F")])(), d)); chk(["-21.0", "-21.0", "-21.0", "1", "3", "not seen in two low-energy shapes: an example, not a range"] in [x[4:] for x in T5b["1_extremes_per_site"] if x[2] == "F of C-F"] and [x[1:] for x in T5b["3_PAA_against_PVDF"][1:4]] == [["seen in 3 low-energy shapes", "seen in 1 low-energy shape", "no"], ["-38.0 to -33.0", "-21.0", "not tested"], ["-35.0", "-21.0", "yes"]], "5 단계: 모양 하나에서만 보인 자리는 예라고 적고, 겹치는지는 시험하지 않은 것으로 적는다")
    chk([x[:4] + x[6:7] for x in T5["2_shapes"][1:4]] == [["PVDF", "PVDF3", "TGTG'", "0.000", "yes"], ["PVDF", "PVDF3", "TTTT", "0.030", "no"], ["PVDF", "PVDF3", "TTTT", "0.060", "no"]] and len(T5["2_shapes"]) == 1 + 12 and [x[4] for x in T5["2_shapes"][1:4]] == ["-21.0", "-28.0", "-17.0"], "5 단계: 모양마다의 값 · 등뼈의 꼴 · 지도에 그린 것")
    T5c = csv5(files(put5("o", mark=("pvdf",), high=("pvdf",), same=("paa_h",), blank=(("iso", "pvdf"),))(), d)); LOW_ = "a lower-energy shape may remain"
    chk([x[7:] for x in T5c["2_shapes"][1:5]] == [["no", LOW_], ["yes", LOW_], ["yes", LOW_], ["yes", ""]] and {x[0] for x in T5c["1_extremes_per_site"][1:] if x[-1]} == {"PVDF"} and all(x[7:9] == ["2", "2"] for x in T5c["1_extremes_per_site"] if x[2] == "F of C-F") and [x[-1] for x in T5c["0_structures_list"][1:]] == [LOW_, "", "", ""]
        and [x[1:] for x in T5c["3_PAA_against_PVDF"][4:]] == [["-38.0", "no extreme", "not tested"], ["-36.0", "-23.0", "yes"], ["", "", "no"], ["", "", "no"], ["", "", "cannot tell"]] and T5c["3_PAA_against_PVDF"][6][0] == "no other shape with the same lowest free energy", "5 단계: 더 낮은 꼴의 표지 · 창 밖이라 안 센 대표 · 똑같은 자유 에너지 · 극값이 없는 표를 다 적는다")
    chk(refuses(put5("p", other="0" * 64), "이 판독으로 남긴 것이 아니다"), "5 단계: 다른 판독으로 남긴 구조 폴더")
    chk([x[1:] for x in T5["3_PAA_against_PVDF"][1:]] == [["seen in 3 low-energy shapes", "seen in 3 low-energy shapes", "yes"], ["-38.0 to -33.0", "-28.0 to -17.0", "yes"], ["-35.0", "-21.0", "yes"], ["-38.0", "-24.0", "yes"], ["-36.0", "-23.0", "yes"], ["", "", "O of C=O in PAA -COOH is more negative than F of PVDF"]] and [x[-1] for x in csv5(files(put5("b", iso=(-24, -26), hybrid=(-22, -23))(), d))["3_PAA_against_PVDF"][1:]] == ["yes", "yes", "yes", "no", "no", "cannot tell"], "5 단계: 다섯 조건의 값과 넘었는지")
    m5 = F5["README.txt"].decode("utf-8-sig"); chk("구조 4 개" in m5 and all(q.split("/")[1] in m5 for q in F5 if q.startswith("tables/")) and "붙는 세기나 이온이 다가가는 차례는 이 값만으로 알 수 없다" in m5 and "두 값이 같다는 뜻이 아니다" in m5, "5 단계: 설명 파일이 표와 구조를 다 말한다")
    chk(refuses(put5("c", lambda r_, i_: (r_["표"].pop("cell"), r_["토막"].pop("cell"))), "아직이다") and refuses(put5("e", f=(-21, -40, -17)), "묻는 때다") and refuses(put5("f", lambda r_, i_: r_["순서"].update(말="순서를 말하지 않는다")), "값과 다르다") and refuses(put5("m", a=(-15, -16, -14), iso=(-16, -24), hybrid=(-14, -23)), "사용자에게 묻는다") and refuses(put5("n", lambda r_, i_: r_["표"]["pvdf"].update(창_밖의_대표=True)), "목록과 안 맞는다"), "5 단계: 빠진 토막 · 벌어진 모양 · 값과 다른 순서")
    chk(refuses(put5("k", seal=False), "확정 기록이 아니다") and refuses(put5("l", lambda r_, i_: r_.update(한_배좌에서만_본_자리=[]), alone=True), "값과 다르다"), "5 단계: 확정 기록이 아님 · 한 모양에서만 본 자리를 빠뜨림")
    chk(refuses(put5("g", lambda r_, i_: r_["토막"]["cell"]["배좌"]["cell"].update(파일_sha256="0" * 64)), "다르다") and refuses(put5("h", lambda r_, i_: i_["cell"].update(파일_sha256="0" * 64)), "다르다") and refuses(lambda: files(put5("i", wrong="paa3rr_h")(), d), "이름과 다른 구조"), "5 단계: 판독이 적은 것과 다른 구조 · 다른 분자")
    chk(refuses(lambda: files({**r5, "모양": {k: v for k, v in r5["모양"].items() if k != "cell__A2"}}, d), "목록이 값과 다르다"), "5 단계: 모양의 목록과 값이 어긋남")
    # 6 단계 — 만든 판독과 구조 (zn_iodine.toy · toy_kept)
    import zn_iodine as I
    import zn_rules as Q6

    def put6(nm, gone=(), lost=None, change=None, seal=True, **k):
        I.toy_kept(os.path.join(d, "kept6" + nm), gone if lost is None else lost); r_ = I.toy_closed(change, gone=gone, **k); json.dump(r_ if seal else {a_: b_ for a_, b_ in r_.items() if a_ != "확정"}, open(os.path.join(d, f"i{nm}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        return lambda: step6(f"i{nm}.json", "kept6" + nm, "2026-01-06", d)
    csv6 = lambda F_: {q[7:-4]: list(csv.reader(io.StringIO(v.decode()))) for q, v in F_.items() if q.endswith(".csv")}
    r6 = put6("a", mark=("i2_paa3rr_h",), i3_paa3rr_h={"e": -0.60, "g": 0.20, "hy": -0.05}, i3_zn_paa3rr_m={"rz": -0.20})(); F6 = files(r6, d); T6 = csv6(F6)
    chk(len(F6) == 1 + 5 + 36 and [x["전하"] for x in r6["자료"]] == [-1, 0, 0, 0, -1, 1, 0, -1, -1, -2, 0, -1, 0, 0, -1, 1, 0, -1] and r6["자료"][10]["이름"] == "11_Zn_5H2O_PAA3_COO-_with_I3-" and [x["방법"].split(", ")[1] for x in r6["자료"]] == ["SMD18 water"] * 2 + ["SMD water"] * 5 + ["SMD18 water"] * 11 and name_of(r6) == "zn_iodine_data_2026_01_06", f"6 단계: 파일 {len(F6)} · 이름 · 전하 · 물 모형")
    b6 = {(x[0], x[1]): x[2:] for x in T6["1_binding"][1:]}
    N6 = ["9", "8", "1", "0", "0", "0", "0"]; NR = [*N6[:5], "not recorded", "not recorded"]; chk(len(b6) == 11 and b6["I3-", "PVDF3"] == ["-1", "cannot tell", "-0.180", "0.120", "0.10", "", "-0.180", "-0.200", "0.022", *N6, "did not pass: free energy at 1 M"] and b6["I3-", "PAA3_COOH"][-8:-1] == NR and b6["I3-", "Zn_5H2O_PAA3_COO-"] == ["0", "cannot tell", "-0.420", "-0.170", "0.10", "-0.200", "-0.420", "-0.200", "0.022", *N6, "did not pass: Zn radius 1.39 Angstrom"]
        and b6["I2", "PAA3_COOH"][-1] == "did not pass: free energy at 1 M; a lower structure may exist: PAA3_COOH_with_I2" and b6["I2", "PAA3_COO-"][4] == "0.10" and b6["I2", "cellulose"][4] == "0.05" and b6["I3-", "two PAA3_COOH"][1:3] == ["no answer given", "-0.350"] and all(len(x) == len(T6["1_binding"][0]) for x in T6["1_binding"]) and list(r6["표지"][Q6.LOWER]) == ["i2_paa3rr_h"], "6 단계: 토막마다의 값 · 답 · 못 넘은 확인 · 본 모양의 수 · 더 낮은 꼴의 표지 · 사슬 둘은 답 없이")
    p6 = {tuple(x[:3]): x[3:] for x in T6["2_pairs"][1:]}
    chk(len(p6) == 20 and p6["I3-", "PVDF3", "PAA3_COO-"] == ["-0.210", "-0.150", "0.032", "0.10", "contact with A more favourable", "", NEAR6] and p6["I3-", "PVDF3", "PAA3_COOH"] == ["0.420", "-0.080", "0.032", "0.05", "cannot tell", "energy and free energy point to different sides; sign changes with wB97X-D4", ""] and p6["I3-", "PAA3_COOH", "cellulose"][4:6] == ["cannot tell", "energy and free energy point to different sides; sign changes with wB97X-D4"]
        and p6["I2", "PVDF3", "PAA3_COO-"][4:] == ["cannot tell", "0.38 eV taken off the -COO- side", ""] and p6["I3-", "PVDF3", "Zn_5H2O_PAA3_COO-"][4:6] == ["cannot tell", "Zn radius 1.39 Angstrom"] and p6["I3-", "PAA3_COO-", "Zn_5H2O_PAA3_COO-"][4:] == ["contact with B more favourable", "", NEAR6] and {k_[:3] for k_, x_ in p6.items() if NEAR6 in x_[-1]} == {("I3-", "PVDF3", "PAA3_COO-"), ("I3-", "PAA3_COOH", "PAA3_COO-"), ("I3-", "PAA3_COO-", "Zn_5H2O_PAA3_COO-"), ("I3-", "PAA3_COO-", "cellulose")} and not any(NEAR6 in str(x_[-1]) for x_ in b6.values()) and p6["I2", "PVDF3", "PAA3_COOH"][-1] == "a lower structure may exist: PAA3_COOH_with_I2", "6 단계: 짝의 답과 까닭 다섯 가지")
    c6 = T6["3_checks"]; chk(["I3-", "Zn_5H2O_PAA3_COO-", "Zn radius 1.39 Angstrom", "0.050", "no", ""] in c6 and ["I2", "PAA3_COO-", "0.38 eV taken off the -COO- side", "0.080", "no", ""] in c6 and c6[-1] == ["I2 + I- -> I3-", "none", "free energy at 1 M, measured -0.168 eV", "-0.150", "yes", ""] and {x[1] for x in c6[1:] if x[5]} == {"PAA3_COOH"} and len(c6) == 1 + 10 * 3 + 2 + 1 + 1, f"6 단계: 확인마다의 값과 잰 값에 맞댄 줄 ({len(c6)})")
    t6 = {x[0][3:]: x[1:] for x in T6["4_contacts"][1:]}; chk(len(t6) == 13 and t6["I2"] == ["2.720"] + [""] * 9 and [k_ for k_, x in t6.items() if x[-1]] == ["PAA3_COOH_with_I2"] and [x[0][3:] for x in T6["0_structures_list"][1:] if x[7]] == ["PAA3_COOH_with_I2"] and t6["PVDF3_with_I3-"][:5] == ["2.930", "2.930", "180.0", "F", "3.45"] and t6["PAA3_COOH_with_I3-"][3:7] == ["O", "3.50", "H of O-H", "2.69"] and t6["two_PAA3_COOH_with_I3-"][3] == "O", "6 단계: 닿은 원자와 거리 · 홀로인 요오드에는 닿은 원자가 없다")
    m6 = F6["README.txt"].decode("utf-8-sig"); chk("구조 18 개" in m6 and all(q.split("/")[1] in m6 for q in F6 if q.startswith("tables/")) and "견주지 않는다" in m6 and "두 값이 같다는 뜻이 아니다" in m6 and "잰 오차의 한계가 아니라" in m6 and "not recorded" in m6 and NEAR6 in m6 and "셔틀" not in m6, "6 단계: 설명 파일이 표와 구조를 다 말한다")
    rg = put6("b", ("i3_paa3rr_m",), lost=("i3_paa3rr_m", "i3_2paa3rr_h"), two=None)(); Tg = csv6(files(rg, d)); chk(len(rg["자료"]) == 16 and refuses(put6("m", ("i3_paa3rr_m",), two=None), "고른 것이 아니다") and [x[2:] for x in Tg["1_binding"] if x[:2] == ["I3-", "PAA3_COO-"]] == [["-2", "no lasting contact found"] + [""] * 7 + ["12", "0", "12", "0", "0", "0", "0", "no lasting contact was found in this model and this search: every relaxed shape moved farther than 5 Angstrom away; this does not measure a repulsion"]] and len(Tg["1_binding"]) == 11 and [x[3:] for x in Tg["2_pairs"] if x[:3] == ["I3-", "PVDF3", "PAA3_COO-"]] == [["", "", "", "", "no value", "no lasting contact found with one of the two", ""]] and not any(x[:2] == ["I3-", "PAA3_COO-"] for x in Tg["3_checks"]), "6 단계: 떨어진 토막은 값 없이 그 말만 · 사슬 둘의 값이 없으면 그 줄도 없다")
    chk(csv6(files(put6("j", tri=-0.5)(), d))["3_checks"][-1][3:] == ["-0.500", "no", ""], "6 단계: 잰 값과 어긋나면 그 줄은 no 다")
    P6 = os.path.join(d, "kept6b", "i3_cell.xyz"); a6 = S.read_xyz(P6); open(P6, "w").write(f"{len(a6)}\nx\n" + "".join(f"{e} {p[0] + 9.0 * (e == 'I')} {p[1]} {p[2]}\n" for e, p in a6)); chk(refuses(lambda: files({**r6, "자료": [dict(x, 구조="kept6b/i3_cell.xyz") if x["종"] == "i3_cell" else x for x in r6["자료"]]}, d), "이름과 다른 구조"), "6 단계: 떨어진 모양을 닿았다고 적음")
    chk(refuses(put6("c", seal=False), "확정 기록이 아니다") and refuses(put6("e", change=lambda r_: r_.update(기준=None)), "값이 없다"), "6 단계: 확정 기록이 아니거나 견줄 기준이 없는 판독")
    rk = put6("k", lost=("i3_pvdf",), mixed=("i3_pvdf",), blind=("i3_cell",), same=("i3_zn_paa3rr_m",), split={"i2_cell": 1}, joined={"i2_cell": 2}, i3_paa3rr_m={"e": 0.33, "g": 0.57})(); Tk = {(x[0], x[1]): x[2:] for x in csv6(files(rk, d))["1_binding"][1:]}; pk = {tuple(x[:3]): x[3:] for x in csv6(files(rk, d))["2_pairs"][1:]}
    chk(Tk["I3-", "PVDF3"][1:] == ["on hold"] + [""] * 7 + ["12", "0", "10", "2", "0", "2", "0", "no contact was left, but not every shape simply fell off"] and Tk["I2", "cellulose"][-3:-1] == ["1", "2"] and Tk["I3-", "cellulose"][1] == "on hold" and "only one of the two searches" in Tk["I3-", "cellulose"][-1] and "i3_cell" in {x["종"] for x in rk["자료"]} and Tk["I3-", "PAA3_COO-"][1] == "contact unfavourable" and Tk["I3-", "PAA3_COO-"][-1] == NEAR6 and Tk["I3-", "Zn_5H2O_PAA3_COO-"][-1] == "another shape has the same free energy, and the checks exist only for the chosen one" and pk["I3-", "PVDF3", "PAA3_COOH"][4:6] == ["on hold", "one of the two is on hold"] and pk["I3-", "PAA3_COOH", "Zn_5H2O_PAA3_COO-"][5] == "another shape has the same free energy, and the checks exist only for the chosen one", "6 단계: 보류 · 불리함 · 자유 에너지가 똑같은 모양의 말")
    chk(refuses(put6("f", lost=("i3_pvdf",)), "고른 것이 아니다") and refuses(put6("g", ("i3_pvdf",), lost=()), "고른 것이 아니다") and refuses(put6("h", lost=("cell",)), "고른 것이 아니다"), "6 단계: 값은 있는데 구조가 없거나, 떨어졌다는데 구조가 있음")
    open(os.path.join(d, "kept6a", "i2.xyz"), "a").write("\n"); chk(refuses(lambda: step6("ia.json", "kept6a", "2026-01-06", d), "지문과 다르다"), "6 단계: 기록과 다른 구조 파일")
    for nm, ch, word in (("n", dict(broken=("cell",)), "고치거나 손으로 볼 것"), ("o", dict(change=lambda r_: r_["앞_단계와의_차_eV"].update(i2=0.0021)), "앞 단계의 것과 다르거나"), ("p", dict(change=lambda r_: r_["SMD18_차_eV"].update(cell=-0.02)), "0.01 eV 넘게"), ("q", dict(change=lambda r_: r_["앞_단계와의_차_eV"].update(i3=None)), "앞 단계의 것과 다르거나")):
        chk(refuses(put6(nm, **ch), word), f"6 단계: 페이지를 짓지 않을 판독이면 자료도 내지 않는다 ({word})")
    chk(refuses(lambda: files({**r6, "자료": [dict(x, 구조="kept6a/i3_paa3rr_h.xyz") if x["종"] == "i3_paa3rr_m" else x for x in r6["자료"]]}, d), "홀수") and refuses(lambda: files({**r6, "자료": [dict(x, 구조="kept6a/i3_cell.xyz") if x["종"] == "i3_paa3rr_h" else x for x in r6["자료"]]}, d), "이름과 다른 구조"), "6 단계: 다른 종의 구조를 그 이름으로 적음")
    r7 = json.loads(json.dumps(r6)); r7["짝"][0]["까닭"] = ["모르는 말"]; r7["짝"][0]["말"] = I.TIE; chk(refuses(lambda: files(r7, d), "모르는 까닭"), "6 단계: 모르는 까닭은 옮기지 않는다")
    print(f"{n - len(bad)} 통과 · {len(bad)} 실패" + "".join(f"\n  ✗ {m}" for m in bad))
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("build", "page", "check"):
        p = sub.add_parser(c)
        p.add_argument("record")
        if c == "build":
            p.add_argument("--out", required=True)
        else:
            p.add_argument("page")
    for c in ("step4", "step2", "step3", "step5", "step6"):
        p = sub.add_parser(c)
        p.add_argument("reading")
        p.add_argument("kept")
        p.add_argument("--date", required=True)
        p.add_argument("--json", required=True)
    a = ap.parse_args()
    try:
        if a.cmd in ("step4", "step2", "step3", "step5", "step6"):
            at_ = [os.path.relpath(x, REPO) for x in (a.reading, a.kept)]
            rec = {"step2": step2, "step4": step4, "step3": step3, "step5": step5, "step6": step6}[a.cmd](*at_, a.date)
            files(rec)
            open(a.json, "w", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
            print(f"기록을 적었다: {a.json} · 구조 {len(rec['자료'])} 개")
            return 0
        rec = json.load(open(a.record, encoding="utf-8"))
        if a.cmd == "build":
            if os.path.exists(a.out) and os.listdir(a.out):
                raise Refuse(f"{a.out} 이 비어 있지 않다")
            for k, v in files(rec).items():
                f = os.path.join(a.out, name_of(rec), k)
                os.makedirs(os.path.dirname(f), exist_ok=True)
                open(f, "wb").write(v)
            f = os.path.join(a.out, name_of(rec) + ".zip")
            open(f, "wb").write(pack(rec))
            print(f"만들었다: {f} ({os.path.getsize(f) / 1024:.0f} KB)")
        elif a.cmd == "page":
            fill(rec, a.page)
            print("넣었다")
        else:
            d = check(rec, a.page)
            print("같다" if not d else "다르다: " + ", ".join(d))
            return 1 if d else 0
    except Refuse as e:
        print(f"⛔ {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
