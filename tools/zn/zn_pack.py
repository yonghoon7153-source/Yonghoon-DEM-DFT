#!/usr/bin/env python3
"""zn_pack.py — N 일차 페이지와 함께 보내는 자료 묶음 (CSV · CIF · XYZ · 읽는 법) 을 기록 파일에서 만든다.

  python3 tools/zn/zn_pack.py build db/properties/zn_step2_interim_2026_12_29.json --out <새 폴더>
  python3 tools/zn/zn_pack.py page  db/properties/zn_step2_interim_2026_12_29.json docs/collab/zn_day03_2026_12_29.html
  python3 tools/zn/zn_pack.py check db/properties/zn_step2_interim_2026_12_29.json docs/collab/zn_day03_2026_12_29.html
  python3 tools/zn/zn_pack.py --selftest

기록에는 '자료' (이름 · 구조 파일 · 전하 · 설명 · 방법 · 상태) · '방법_확인' · '물_모형' · '두_묶음의_어긋남_eV' 가 있다. 거리와 수소 결합은
구조에서 바로 잰다 (zn_starts · zn_draw 의 문턱 그대로). build 는 폴더와 ZIP 을 만들고, page 는 같은 ZIP 을 페이지의
<!-- zn_pack --> … <!-- /zn_pack --> 사이에 내려받는 단추로 넣는다 (파일 하나만 보내도 자료가 따라간다). check 는 페이지에 든 ZIP 이 지금 기록과 같은지 본다.
표와 구조의 글은 ASCII 영어다 — 엑셀 · Origin · VESTA 가 글자를 깨뜨리지 않게. ZIP 은 같은 기록에서 언제나 같은 바이트가 나온다.

⛔ 이 도구가 못 하는 것
  · CIF 의 상자는 분자 둘레에 여백을 둔 것일 뿐이다. 결정 구조가 아니고, 격자 상수 · 밀도 · 회절 무늬를 읽을 수 없다.
  · 에너지는 넣지 않는다. 구조 파일의 둘째 줄 (ORCA 가 에너지를 적는 자리) 은 버리고 우리 설명으로 바꾼다. 결합 · 교환 에너지는 정한 순서대로 읽은 뒤에 따로 싣는다.
  · 구조가 맞는지는 판정하지 않는다 — 기록이 가리키는 파일을 옮길 뿐이다 (원자 수 · 전자 수의 짝 · 화학식만 본다).
"""
import argparse
import base64
import csv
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
Z = {"H": 1, "C": 6, "O": 8, "F": 9, "Zn": 30, "I": 53}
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


def readme(rec, got):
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
    if "14_Zn_5H2O_PAA3_COO-" in t and "14_Zn_5H2O_PAA3_COO-" not in {r["이름"] for r, _ in got}:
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
    return f"zn_binder_data_{rec['date'].replace('-', '_')}"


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
    a = ap.parse_args()
    rec = json.load(open(a.record, encoding="utf-8"))
    try:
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
