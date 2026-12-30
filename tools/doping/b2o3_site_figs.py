#!/usr/bin/env python3
"""b2o3_site_figs.py — B 자리 비교 (B₂O₃-LPSCl1.6) 공유 페이지 셋의 그림 · 표를 원자료에서 그려 넣는다.

  python3 tools/doping/b2o3_site_figs.py fill  <페이지>     # 표식 사이의 그림을 다시 그려 넣는다
  python3 tools/doping/b2o3_site_figs.py check <페이지>     # 페이지의 그림 · 표 · 자료 묶음이 지금 원자료와 같은가 (다르면 종료 1)
    페이지 = docs/collab/b2o3_b_site_report_2026_12_30.html (보고서판) · …_easy_2026_12_29.html (쉬운 판) · …_dft_2026_12_28.html (첫 판)
  python3 tools/doping/b2o3_site_figs.py csv <폴더>                                          # 보고서판 그림 · 표의 값 (Origin 에서 바로 연다)
  python3 tools/doping/b2o3_site_figs.py numbers                                             # 페이지 글에 쓴 값의 출처를 한 번에 찍는다
  python3 tools/doping/b2o3_site_figs.py --selftest

페이지에는 <!-- site_fig:이름 --> … <!-- /site_fig --> 표식을 둔다. 이름은 FIGS 의 열쇠다.
  around_b  이온 이완이 끝난 두 자리의 최저 구조에서 B 둘레만 (relax_dft/<잡>/scf.in 의 셀 · scf.out.gz 의 마지막 좌표)
  gap       두 자리의 에너지 차이 D 와 결과 전에 정한 문턱 (판정 파일)
  oxygen    이완 전 후보 열둘의 에너지 — 산소를 어디에 두었나로 묶는다 (sp_read_v2.json + 기준상 전체 에너지)
  where     (쉬운 판) 붕소가 앉을 수 있는 두 곳 — 손으로 놓은 모식도다. Li 이 늘고 주는 수만 계산한 셀의 화학식에서 센다
  reach     (쉬운 판) 나온 차이의 크기와 결과 전에 그은 선 — gap 과 같은 값의 절댓값
  lean      (쉬운 판) 산소를 둔 곳에 따라 어느 자리가 낮은가 — oxygen 의 묶음 안 최저끼리의 차
  levels    (지금 쓰는 페이지가 없다) 자리 × 산소 위치마다 가장 낮은 후보의 에너지 (이완 전)
  t_values · t_cells  (보고서판) 표 — 숫자는 모두 원자료에서 센다. 보고서판은 12-30 오후부터 where · gap · t_cells · t_values 넷만 쓴다 (사용자 '값만')
  t_result · t_around · t_oxygen · t_twelve  지금 쓰는 페이지가 없다 (12-30 낮의 판에 있던 표)
  t_june    (지금 쓰는 페이지가 없다) 전자 구조를 계산해 온 6월 구조와 그 뒤에 만든 후보들 — 빠른 모델 (UMA) 의 셀 에너지. 6월 값은 kb/methodology/b2o3_doping_chemistry.md §6g 의 줄에서 읽는다
보고서판은 글 속의 숫자도 본다 (PROSE): 원자료에서 만든 숫자가 글에 없으면 check 가 다르다고 한다. 자료 묶음은 <!-- site_pack --> … <!-- /site_pack --> 자리에 넣는다.
그림에 찍히는 값은 손으로 적지 않는다. 그리는 부품 (분자 투영 · 글 · 색 섞기) 은 tools/zn/zn_draw.py 것을 쓰고, 색과 결합 문턱만 이 계의 것이다.

⛔ 이 도구가 못 하는 것
  · 구조 그림은 B 둘레 몇 원자만의 투영이다. Li 와 나머지 셀은 그리지 않는다 · 그림에서 거리를 재지 않는다 (숫자는 numbers 가 낸다).
  · 이완 전 값 (oxygen · levels) 과 이완 뒤 값 (gap) 은 다른 양이다 — 한 그림 · 한 표에 섞지 않는다. 산소 위치만 바꾼 다른 계산 (RELAX2) 은 셀이 달라 글에만 적는다.
  · t_june 은 UMA 값의 차이일 뿐이다. 6월 구조와 새 후보를 같은 조건의 DFT 로 견준 값은 아직 없다 — D 와 한 표에 섞지 않는다.
  · 판정하지 않는다. 판정은 db/properties/b2o3_site_dft_stage2_verdict_2026_12_22.json 이다.
"""
import base64
import collections
import csv
import gzip
import html
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools", "zn"))
import zn_draw as Z     # noqa: E402  (그리는 부품을 두 벌 만들지 않는다)
S = Z.S

RAW = os.path.join(REPO, "db", "raw", "b2o3_site_dft_stage2_2026_12_22")
VERDICT = os.path.join(REPO, "db", "properties", "b2o3_site_dft_stage2_verdict_2026_12_22.json")
READ = os.path.join(REPO, "db", "properties", "b2o3_site_dft_stage2_read_2026_12_22.json")
#: 6월 구조 (전자 구조를 계산해 온 것) · 그 에너지를 적은 글 · 11월에 새로 만들어 어닐한 후보
JUNE = os.path.join(REPO, "db", "structures", "b2o3_relaxV0.vasp")
JUNE_E = os.path.join(REPO, "kb", "methodology", "b2o3_doping_chemistry.md")
NOV = os.path.join(REPO, "db", "raw", "b2o3_bo_stage1_2026_11_13", "s8_anneal", "anneal_results.json")
#: 산소의 위치만 바꿔 이완까지 한 다른 계산 (B 는 P 자리 · 같은 조성 · 다른 모양의 셀)
RELAX2 = os.path.join(REPO, "db", "raw", "b2o3_bo_relax2_es_2026_12_27", "s9_relax2", "relax2_verdict.json")
INK, MUT, ACC, GRID, BAND, REF = Z.INK, Z.MUT, Z.ACC, Z.GRID, Z.BAND, Z.REF
#: 원소 → (색 = 하우스 팔레트 · 그림 반지름 Å)
ELEM = {"B": ("#0284c7", 0.40), "O": ("#be123c", 0.36), "S": ("#c05621", 0.50), "P": ("#7c3aed", 0.46)}
#: 결합으로 긋는 거리 (Å) — O 쪽은 끝 꼴 판정 (1.8) 과 같고, B–S 는 카드의 2.3, P 쪽은 PS₄ 껍질을 다 담는 값
CUT = {frozenset("BO"): 1.8, frozenset("BS"): 2.3, frozenset("PO"): 1.9, frozenset("PS"): 2.5}
#: 그림 1 의 네 칸 — (잡 폴더 · 자리 · 돌리는 각). 각은 view 로 찾아 렌더를 보고 옮겨 적었다.
PANELS = [("r3_BMP_00_OB", 0, "P site", (-24, 12, 0)), ("r3_BMP_00_OB", 1, "P site", (-24, 12, 0)),
          ("r2_BMLi_01_OB", 0, "Li site", (-8, -32, 0)), ("r2_BMLi_01_OB", 1, "Li site", (-16, 32, 0))]
#: 산소를 어디에 두고 시작했나 → (줄 묶음 이름 · 점 색)
OXY = {"O-B": ("Oxygen placed next to B", ELEM["O"][0]), "O-P": ("Oxygen placed next to P", ELEM["P"][0])}


class Refuse(Exception):
    pass


def linked(a, b):
    c = CUT.get(frozenset((a[0], b[0])))
    return c is not None and a[0] != b[0] and S.dist(a[1], b[1]) < c


# ── 읽기 ─────────────────────────────────────────────────────────────────────
def relaxed(job, raw=RAW):
    """→ (원소, 분수 좌표, 셀 Å). 이완이 끝나지 않은 출력은 거절한다."""
    d = os.path.join(raw, "relax_dft", job)
    t = open(os.path.join(d, "scf.in"), encoding="utf-8").read()
    m = re.search(r"CELL_PARAMETERS\s+angstrom\s*\n((?:[^\n]*\n){3})", t)
    if not m:
        raise Refuse(f"{job}: 입력에 Å 셀이 없다")
    C = [[float(x) for x in l.split()[:3]] for l in m.group(1).strip().splitlines()]
    o = gzip.open(os.path.join(d, "scf.out.gz"), "rt", encoding="utf-8", errors="replace").read()
    if "bfgs converged" not in o or "End final coordinates" not in o:
        raise Refuse(f"{job}: 이완이 끝나지 않았다")
    b = o[o.rfind("ATOMIC_POSITIONS"):].splitlines()
    if "crystal" not in b[0]:
        raise Refuse(f"{job}: 좌표가 분수 좌표가 아니다 ({b[0]})")
    el, F = [], []
    for l in b[1:]:
        p = l.split()
        if len(p) < 4 or not re.match(r"^[A-Z][a-z]?\d*$", p[0]):
            break
        el.append(re.sub(r"\d", "", p[0]))
        F.append([float(x) for x in p[1:4]])
    n = re.search(r"number of atoms/cell\s*=\s*(\d+)", o)
    if not n or int(n.group(1)) != len(el):
        raise Refuse(f"{job}: 좌표 {len(el)} 개 ≠ 출력의 원자 수")
    return el, F, C


def around(el, F, C, i):
    """원자 i 에 결합한 이웃 [(번호, 상대 위치 Å, 거리)] — 가까운 순 · 셀 경계를 넘는 이웃까지."""
    out = []
    for j, e in enumerate(el):
        c = CUT.get(frozenset((el[i], e))) if e != el[i] else None
        if c is None:
            continue
        d = [F[j][k] - F[i][k] for k in range(3)]
        d = [x - round(x) for x in d]
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                f = [d[0] + a, d[1] + b, d[2]]
                v = [sum(f[k] * C[k][m] for k in range(3)) for m in range(3)]
                if S.norm(v) < c:
                    out.append((j, v, S.norm(v)))
    return sorted(out, key=lambda t: t[2])


def piece(job, k, raw=RAW):
    """k 번째 B 의 둘레 — B · 거기 붙은 음이온 · 그 음이온이 P 에도 붙었으면 그 P 와 P 의 나머지 껍질. → (원자, B–O 거리, B–S 거리, 다리 수)"""
    el, F, C = relaxed(job, raw)
    Bs = [i for i, e in enumerate(el) if e == "B"]
    if len(Bs) != 2:
        raise Refuse(f"{job}: B 가 {len(Bs)} 개다 (둘이어야 한다)")
    atoms, seen, dist, bridge = [("B", [0.0, 0.0, 0.0])], {(Bs[k], (0, 0, 0))}, {"O": [], "S": []}, 0

    def put(e, j, v):
        key = (j, tuple(round(x, 1) for x in v))
        if key not in seen:
            seen.add(key)
            atoms.append((e, v))
    for j, v, L in around(el, F, C, Bs[k]):
        put(el[j], j, v)
        dist[el[j]].append(L)
        for p, w, _ in around(el, F, C, j):
            if el[p] == "P":
                bridge += 1
                put("P", p, S.add(v, w))
                for q, u, _ in around(el, F, C, p):
                    put(el[q], q, S.add(S.add(v, w), u))
    if len(dist["O"]) + len(dist["S"]) != 3:
        raise Refuse(f"{job} B{k + 1}: 이웃이 셋이 아니다 {dist}")
    return atoms, dist["O"], dist["S"], bridge


def numbers(raw=RAW, verdict=VERDICT, read=READ):
    """그림과 글이 같이 쓰는 값. 판정 파일의 D 를 판독 파일 에너지로 다시 셈해 같은지 본다."""
    v = json.load(open(verdict, encoding="utf-8"))
    r = json.load(open(read, encoding="utf-8"))
    ref = r["reference_used"]["E_eV_per_fu"]
    link = 4 * ref["Li2S"] - ref["Li3PS4"]
    plain = {k: next(t for t in v[k] if t["B_GPa"] is None) for k in ("D_k331", "D_k441")}
    for key, rows in (("D_k331", r["relaxed"]), ("D_k441", v["kprobe"]["rows"])):              # 판정 파일의 D 를 전체 에너지로 다시 셈한다
        low = {u: min((t["E_eV"], t["name"]) for t in rows if t["site"] == u) for u in ("B-P", "B-Li")}
        if {u: x[1] for u, x in low.items()} != plain[key]["site_min"]:
            raise Refuse(f"{key}: 자리마다 가장 낮은 구조가 판정 파일과 다르다 {low}")
        mine = (low["B-P"][0] - low["B-Li"][0]) / 2 - link
        if abs(mine - plain[key]["D_eV_per_B"]) > 5e-4:
            raise Refuse(f"{key}: 다시 셈하면 {mine:.4f} 인데 판정 파일은 {plain[key]['D_eV_per_B']:.4f}")
    D, Dk = plain["D_k331"]["D_eV_per_B"], plain["D_k441"]["D_eV_per_B"]
    if v["verdict"]["code"] != "b":
        raise Refuse("판정이 '못 가른다' 가 아니다 — 이 그림의 글과 안 맞는다")
    drawn = {re.sub(r"^r\d+_", "", j) for j, *_ in PANELS}
    if drawn != set(plain["D_k331"]["site_min"].values()):
        raise Refuse(f"구조 그림이 쓰는 잡 {sorted(drawn)} 이 자리마다의 최저 구조가 아니다")
    P = sorted(t["D_eV_per_B"] for t in v["D_k331"] if t["B_GPa"])
    if len(P) != 4:
        raise Refuse(f"압력 어림이 {len(P)} 조합이다")
    s = json.load(open(os.path.join(raw, "sp_read_v2.json"), encoding="utf-8"))["rows"]
    zero = min(t["E_eV"] for t in s if t["site"] == "B-Li") / 2
    sp = {}
    for t in s:
        e = t["E_eV"] / 2 - zero - (link if t["site"] == "B-P" else 0.0)
        sp.setdefault((t["family"], t["site"]), []).append((e, t["name"]))
    if sorted(len(x) for x in sp.values()) != [3, 3, 3, 3]:
        raise Refuse(f"이완 전 후보가 넷 × 셋이 아니다: { {k: len(x) for k, x in sp.items()} }")
    for x in sp.values():
        x.sort()
    g = v["G3_single_point"]
    for fam, key in (("O-B", "D_O-B_only"), ("O-P", "D_O-P_only")):
        d = sp[(fam, "B-P")][0][0] - sp[(fam, "B-Li")][0][0]
        if abs(d - g[key]) > 5e-4:
            raise Refuse(f"이완 전 {fam} 의 차이 {d:.4f} ≠ 판정 파일 {g[key]:.4f}")
    return {"D": D, "D_dense_k": Dk, "D_volume": P, "limit": 0.10, "single_point": sp, "lean": {"O-B": g["D_O-B_only"], "O-P": g["D_O-P_only"]},
            "P_max_GPa": v["pressure"]["max_abs_GPa"]}


# ── 그림 ─────────────────────────────────────────────────────────────────────
def sig(v, n=3):
    return ("+" if round(v, n) > 0 else "−" if round(v, n) < 0 else "") + f"{abs(v):.{n}f}"


def own_parts():
    """zn_draw 의 색 · 결합 규칙을 이 계의 것으로 바꿔 끼운다 (이 프로그램 안에서만). 끝나면 되돌린다."""
    class Swap:
        def __enter__(self):
            self.old = (Z.ELEM, Z.linked)
            Z.ELEM, Z.linked = ELEM, linked

        def __exit__(self, *a):
            Z.ELEM, Z.linked = self.old
    return Swap()


def fig_around_b(raw=RAW):
    with own_parts():
        got = [(piece(j, k, raw), site, view) for j, k, site, view in PANELS]
        P = [Z.place(a, view) for (a, *_), _, view in got]
        X = [Z.extent(p) for p in P]
        s = 26.0
        W = s * max(b - a for a, b, _, _ in X) + 12                                             # 폭이 같아야 네 칸의 축척이 같다
        row = {t: s * max(x[3] - x[2] for x, (_, u, _) in zip(X, got) if u == t) + 12 for t in ("P site", "Li site")}
        cards = []
        for i, (p, ((_, o, su, br), site, _)) in enumerate(zip(P, got)):
            H = row[site]
            rng = lambda q: f"{min(q):.2f}" if round(min(q), 2) == round(max(q), 2) else f"{min(q):.2f}–{max(q):.2f}"     # noqa: E731
            name = f"{site}, {('first', 'second')[i % 2]} B"
            lab = f"{name}: boron bonded to {len(o)} oxygen and {len(su)} sulfur; {br} of these three also bonded to phosphorus."
            cards.append(f'<div class="mol">{Z.svg(W, H, lab, Z.centered(p, s, W / 2, H / 2))}<p class="mol-name">{name}</p>'
                         f'<p class="mol-sub">B–O <span class="nb">{rng(o)} Å</span></p><p class="mol-sub">B–S <span class="nb">{rng(su)} Å</span></p></div>')
        dots = "".join(f'<span class="dot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.4" fill="{ELEM[e][0]}" '
                       f'stroke="{Z.mix(ELEM[e][0], "#000000", 0.28)}"/></svg>{e}</span>' for e in ("B", "O", "S", "P"))
    return '<div class="mol-grid two">\n' + "\n".join(cards) + f'\n</div>\n<p class="mol-legend">{dots}</p>'


def halo(t):
    """글 뒤를 흰 테두리로 비운다 — 눈금 줄이 글을 가르지 않게."""
    return t.replace("<text ", '<text stroke="#fff" stroke-width="5" paint-order="stroke" ', 1)


def frame(lo, hi, ticks, top, y1, L, R, title):
    def x(v):
        if not lo <= v <= hi:
            raise Refuse(f"{v:.3f} 이 축 [{lo}, {hi}] 밖이다")
        return L + (v - lo) * (R - L) / (hi - lo)
    g = [f'<path d="M{Z.n1(x(t))} {top}V{y1}" stroke="{GRID}" stroke-width="1"/>' for t in ticks]
    g.append(f'<path d="M{L} {y1}H{R}" stroke="{REF}" stroke-width="1"/>')
    g += [f'<path d="M{Z.n1(x(t))} {y1}v4" stroke="{REF}" stroke-width="1"/>' + Z.text(x(t), y1 + 16, ("−" if t < 0 else "") + f"{abs(t):g}", 11.5, MUT) for t in ticks]
    g.append(Z.text((L + R) / 2, y1 + 35, title, 12, INK))
    return x, g


def fig_gap(raw=RAW):
    """D 세 줄과 문턱. 음수 = P 자리 쪽이 낮다."""
    n = numbers(raw)
    W, L, R, top, step, lim = 400, 122, 396, 42, 40, n["limit"]
    y1 = top + 3 * step + 2
    x, g = frame(-0.125, 0.125, (-0.1, -0.05, 0, 0.05, 0.1), top, y1, L, R, "Energy difference between the two sites (eV per B)")
    a, b = x(-lim), x(lim)
    band = (f'<rect x="{Z.n1(a)}" y="{top}" width="{Z.n1(b - a)}" height="{y1 - top}" fill="{BAND}"/>'
            f'<path d="M{Z.n1(a)} {top}V{y1}M{Z.n1(b)} {top}V{y1}" stroke="{ACC}" stroke-width="1.5" stroke-dasharray="4 3.4" fill="none"/>')
    head = (Z.text((a + b) / 2, top - 7, "too small to tell apart (set beforehand)", 11.5, MUT)
            + Z.text(L, 13, "← P site lower", 12, INK, anchor="start") + Z.text(R, 13, "Li site lower →", 12, INK, anchor="end"))
    zero = f'<path d="M{Z.n1(x(0))} {top}V{y1}" stroke="{REF}" stroke-width="1"/>'
    lo, hi = min(n["D_volume"]), max(n["D_volume"])
    rows = [("After relaxation", "3 × 3 × 1 k-points", ("dot", n["D"])), ("Denser k-points", "4 × 4 × 1", ("dot", n["D_dense_k"])),
            ("Volume corrected", "four estimates", ("bar", lo, hi))]
    for i, (name, sub, m) in enumerate(rows):
        ym = top + step * (i + 0.5) + 1
        g.append(Z.text(2, ym - 1.5, name, 12.5, INK, True, "start") + Z.text(2, ym + 13, sub, 11.5, MUT, anchor="start"))
        if m[0] == "dot":
            g.append(f'<g><title>{html.escape(name)}: {sig(m[1])} eV per B</title><circle cx="{Z.n1(x(m[1]))}" cy="{Z.n1(ym)}" r="6" fill="{ACC}" stroke="#fff" stroke-width="2"/></g>'
                     + Z.text(x(0) + 6, ym + 4.5, sig(m[1]), 12.5, INK, True, "start"))
        else:
            g.append(f'<g><title>{html.escape(name)}: {sig(m[1])} to {sig(m[2])} eV per B</title><rect x="{Z.n1(x(m[1]))}" y="{Z.n1(ym - 4)}" width="{Z.n1(x(m[2]) - x(m[1]))}" height="8" rx="4" fill="{ACC}" opacity=".55"/>'
                     + "".join(f'<circle cx="{Z.n1(x(q))}" cy="{Z.n1(ym)}" r="3.4" fill="{ACC}" stroke="#fff" stroke-width="1"/>' for q in n["D_volume"]) + "</g>"
                     + Z.text(x(0) + 6, ym + 4.5, f"{sig(m[1])} to {sig(m[2])}", 12.5, INK, True, "start"))
    lab = (f"Energy difference between boron on the P site and on the Li site, per boron atom: {sig(n['D'])} eV after relaxation, {sig(n['D_dense_k'])} eV with denser k-points, "
           f"{sig(lo)} to {sig(hi)} eV after four volume corrections. Differences smaller than {lim:.2f} eV were set beforehand to count as not distinguishable. Negative means the P site is lower.")
    return f'<div class="chart">{Z.svg(W, y1 + 42, lab, band + zero + head + "".join(g))}</div>'


def fig_oxygen(raw=RAW):
    """이완 전 후보 열둘 — 산소를 둔 곳으로 묶고, 묶음마다 두 자리의 최저를 견준다."""
    n = numbers(raw)
    W, L, R, top, step, gap = 400, 60, 392, 24, 27, 30
    y1 = top + 2 * (2 * step + gap) - 4
    x, g = frame(-0.2, 1.4, (0, 0.5, 1.0), top, y1, L, R, "Energy before relaxation (eV per B)")
    words = []
    for i, fam in enumerate(("O-B", "O-P")):
        name, col = OXY[fam]
        y0 = top + i * (2 * step + gap)
        g.append(halo(Z.text(2, y0 - 6, name, 12.5, INK, True, "start")))
        low = {}
        for k, site in enumerate(("B-P", "B-Li")):
            ym = y0 + step * (k + 0.5)
            g.append(Z.text(2, ym + 4.5, "P site" if site == "B-P" else "Li site", 12, INK, anchor="start"))
            g.append(f'<path d="M{L} {Z.n1(ym)}H{R}" stroke="{GRID}" stroke-width="1"/>')
            for q, (e, _) in reversed(list(enumerate(n["single_point"][(fam, site)]))):
                tip = f"<title>{html.escape(name)}, {'P site' if site == 'B-P' else 'Li site'}: {sig(e)} eV per B</title>"
                g.append(f'<g>{tip}<circle cx="{Z.n1(x(e))}" cy="{Z.n1(ym)}" r="5" fill="{col if q == 0 else "#fff"}" stroke="{"#fff" if q == 0 else col}" stroke-width="2"/></g>')
            low[site] = (x(n["single_point"][(fam, site)][0][0]), ym)
        d = n["lean"][fam]
        win = "P site" if d < 0 else "Li site"
        words.append(f"{name.lower()}, the {win} is lower by {abs(d):.3f} eV")
        (xa, ya), (xb, yb) = low["B-P"], low["B-Li"]
        g.append(f'<path d="M{Z.n1(xa)} {Z.n1(ya + 7)}L{Z.n1(xb)} {Z.n1(yb - 7)}" stroke="{col}" stroke-width="1.5" stroke-dasharray="3 3"/>')
        g.append(halo(Z.text(R, y0 - 6, f"{win} lower by {abs(d):.3f} eV", 12.5, INK, True, "end")))
    lab = "Energies of twelve candidate structures before relaxation, three for each site and oxygen position. With " + "; with ".join(words) + ". Zero is the lowest Li-site structure."
    return f'<div class="chart">{Z.svg(W, y1 + 42, lab, "".join(g))}</div>'


# ── 쉬운 판의 그림 (2026-12-29 · 사용자 '도저히 이해 안돼서 좀더 쉽게') ─────────────────
LI = "#0d9488"
#: 모식도의 자리 (그림 좌표) — PS₄ 덩어리 여섯 · 원래 Li 일곱 · 비어 있던 곳 둘. 실제 결정의 좌표가 아니다.
UNITS = [(x, y) for y in (36, 138) for x in (44, 120, 196)]
LIS, FREE = [(82, 36), (158, 36), (44, 87), (120, 87), (196, 87), (82, 138), (158, 138)], [(82, 87), (158, 87)]


def lithium(raw=RAW):
    """계산한 두 셀에서 붕소 하나에 Li 이 몇 개 늘고 주나 — 바탕은 Li₅.₄PS₄.₄Cl₁.₆ 의 Li · P 수 (54 · 10). → (P 자리, Li 자리)"""
    out = []
    for site in ("P site", "Li site"):
        el, *_ = relaxed(next(j for j, _, t, _ in PANELS if t == site), raw)
        d = (el.count("Li") - 54) / el.count("B")
        if d != int(d) or el.count("P") != (8 if site == "P site" else 10):
            raise Refuse(f"{site}: 셀의 Li · P 수가 뜻밖이다 (Li {el.count('Li')} · P {el.count('P')})")
        out.append(int(d))
    return tuple(out)


def fig_where(raw=RAW):
    """모식도 셋 — 넣기 전 · B 가 P 자리 · B 가 Li 자리."""
    up, down = lithium(raw)
    if (up, down) != (len(FREE), -3):
        raise Refuse(f"모식도의 Li 수 (+{len(FREE)} · −3) 가 계산한 셀 ({up:+d} · {down:+d}) 과 다르다")
    ball = lambda x, y, r, c, t="": (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{Z.mix(c, "#000000", 0.25)}"/>'                                              # noqa: E731
                                     + (Z.text(x, y + 4.6, t, 13, "#fff", True) if t else ""))
    ring = lambda x, y, r, c: f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="2.4"/>'                                                         # noqa: E731

    def panel(b=None, more=(), gone=()):
        g = []
        for x, y in UNITS:
            S4 = [(x + a, y + c) for a in (-15, 15) for c in (-15, 15)]
            g += [f'<path d="M{x} {y}L{p} {q}" stroke="#9ca3af" stroke-width="3"/>' for p, q in S4] + [ball(p, q, 8, ELEM["S"][0]) for p, q in S4]
            g.append(ball(x, y, 11, ELEM["B"][0], "B") + ring(x, y, 15.5, ELEM["B"][0]) if (x, y) == b else ball(x, y, 11, ELEM["P"][0], "P"))
        for x, y in LIS:
            if (x, y) == b:
                g.append(ball(x, y, 11, ELEM["B"][0], "B") + ring(x, y, 15.5, ELEM["B"][0]))
            elif (x, y) in gone:
                g.append(f'<circle cx="{x}" cy="{y}" r="7.5" fill="#fff" stroke="{LI}" stroke-width="1.8" stroke-dasharray="3 2.6"/>')
            else:
                g.append(ball(x, y, 7.5, LI))
        g += [ball(x, y, 7.5, LI) + ring(x, y, 11.5, LI) for x, y in more]
        return "".join(g)
    cards = [("Before adding boron", "P in every group of four S", "Schematic of the electrolyte before adding boron: phosphorus atoms each surrounded by four sulfur atoms, with lithium between the groups.", panel()),
             ("Boron on a P site", f"{up} more Li per B", f"Schematic: one phosphorus is replaced by boron and {up} lithium atoms are added.", panel(UNITS[1], FREE)),
             ("Boron on a Li site", f"{-down} fewer Li per B", f"Schematic: one lithium between the groups is replaced by boron and {-down - 1} more lithium atoms leave.", panel(LIS[3], (), (LIS[2], LIS[4])))]
    body = "\n".join(f'<div class="mol">{Z.svg(240, 174, lab, g)}<p class="mol-name">{t}</p><p class="mol-sub">{u}</p></div>' for t, u, lab, g in cards)
    key = "".join(f'<span class="dot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.4" fill="{c}" stroke="{Z.mix(c, "#000000", 0.25)}"/></svg>{e}</span>'
                  for e, c in (("B", ELEM["B"][0]), ("P", ELEM["P"][0]), ("S", ELEM["S"][0]), ("Li", LI)))
    key += (f'<span class="dot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="4.4" fill="{LI}"/><circle cx="8" cy="8" r="6.9" fill="none" stroke="{LI}" stroke-width="1.6"/></svg>Li added</span>'
            f'<span class="dot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6" fill="#fff" stroke="{LI}" stroke-width="1.6" stroke-dasharray="2.6 2.2"/></svg>Li gone</span>')
    return f'<div class="mol-grid three">\n{body}\n</div>\n<p class="mol-legend">{key}</p>'


def fig_reach(raw=RAW):
    """차이의 크기 (절댓값) 가 결과 전에 그은 선까지 왔나. 어느 쪽이 낮은지는 일부러 안 보인다."""
    n = numbers(raw)
    v = [abs(q) for q in (n["D"], n["D_dense_k"], *n["D_volume"])]
    lo, hi, lim = min(v), max(v), n["limit"]
    W, L, R, top, y1 = 400, 12, 388, 40, 104
    x, g = frame(0, 0.2, (0, 0.05, 0.1, 0.15, 0.2), top, y1, L, R, "Energy difference between the two sites (eV per B)")
    a = x(lim)
    band = f'<rect x="{L}" y="{top}" width="{Z.n1(a - L)}" height="{y1 - top}" fill="{BAND}"/>'
    line = f'<path d="M{Z.n1(a)} {top - 8}V{y1}" stroke="{ACC}" stroke-width="2" stroke-dasharray="5 4"/>'
    words = (Z.text((L + a) / 2, top - 13, "too close to call", 13, INK, True) + Z.text((a + R) / 2, top - 13, "clear difference", 13, INK, True)
             + halo(Z.text(a + 8, top + 18, "0.10, set beforehand", 12, INK, anchor="start")))
    bar = (f'<g><title>Our result: {lo:.2f} to {hi:.2f} eV per B</title><rect x="{Z.n1(x(lo))}" y="{top + 26}" width="{Z.n1(x(hi) - x(lo))}" height="16" rx="4" fill="{ACC}"/></g>'
           + Z.text(x(lo), top + 19, "our result", 12.5, INK, anchor="start") + Z.text(x(hi) + 7, top + 38.5, f"{lo:.2f} to {hi:.2f}", 13, INK, True, "start"))
    lab = f"The energy difference between the two sites is {lo:.2f} to {hi:.2f} eV per boron atom. The line set beforehand for calling it a clear difference is {lim:.2f} eV."
    return f'<div class="chart">{Z.svg(W, y1 + 42, lab, band + "".join(g) + line + words + bar)}</div>'


def fig_lean(raw=RAW):
    """산소를 둔 곳마다 어느 자리가 낮은가 — 가운데 줄에서 낮은 자리 쪽으로 막대를 낸다 (이완 전)."""
    n = numbers(raw)
    W, mid, s, top, step, h = 400, 200, 1000.0, 30, 44, 20
    y1 = top + 2 * step
    g = [Z.text(mid - 10, 15, "P site lower", 13, INK, True, "end"), Z.text(mid + 10, 15, "Li site lower", 13, INK, True, "start"),
         f'<path d="M{mid} 4V{y1}" stroke="{REF}" stroke-width="1.5"/>']
    said = []
    for i, (fam, name) in enumerate((("O-B", "O next to B"), ("O-P", "O next to P"))):
        d = n["lean"][fam]
        if abs(d) * s > mid - 60:
            raise Refuse(f"{fam}: 막대가 그림 밖이다")
        y, w, side = top + step * i + (step - h) / 2, abs(d) * s, -1 if d < 0 else 1
        col = OXY[fam][1]
        g.append(f'<g><title>{name}: {"P" if d < 0 else "Li"} site lower by {abs(d):.2f} eV per B</title><rect x="{Z.n1(mid - w if d < 0 else mid)}" y="{Z.n1(y)}" width="{Z.n1(w)}" height="{h}" rx="3" fill="{col}"/></g>'
                 + Z.text(mid + side * (w + 7), y + 14.5, f"{abs(d):.2f} eV", 13, INK, True, "end" if d < 0 else "start") + Z.text(mid - side * 10, y + 14.5, name, 13, INK, anchor="start" if d < 0 else "end"))
        said.append(f"With {name.replace('O ', 'oxygen ', 1)}, the {'P' if d < 0 else 'Li'} site is lower by {abs(d):.2f} eV per boron atom")
    return f'<div class="chart">{Z.svg(W, y1 + 8, ". ".join(said) + ". Energies before relaxation.", "".join(g))}</div>'


# ── 보고서판의 그림 · 표 (2026-12-30 · 사용자 '더 보고용으로 수치랑 함께') ───────────────
SITES = (("B-P", "P 자리", "P site"), ("B-Li", "Li 자리", "Li site"))
#: 이완한 셋 — (잡 폴더, 자료 묶음에서의 이름)
KEPT = (("r3_BMP_00_OB", "b_on_p_site_lowest"), ("r2_BMLi_01_OB", "b_on_li_site_lowest"), ("r1_BMP_04_OB", "b_on_p_site_second"))
HOST = {"Li": 54, "P": 10, "S": 44, "Cl": 16}
ORDER = ("Li", "P", "B", "S", "O", "Cl")
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
PACK = re.compile(r"(<!-- site_pack -->).*?(<!-- /site_pack -->)", re.S)
STAMP = (2026, 12, 30, 0, 0, 0)


def fig_levels(raw=RAW):
    """이완 전 — 자리 × 산소 위치마다 가장 낮은 후보. 산소 위치가 같은 둘을 잇는다."""
    n = numbers(raw)
    W, L, xa, xb, top, y1, lo, hi = 400, 34, 124, 306, 30, 246, -0.2, 0.7

    def y(v):
        if not lo <= v <= hi:
            raise Refuse(f"{v:.3f} 이 축 [{lo}, {hi}] 밖이다")
        return y1 - (v - lo) * (y1 - top) / (hi - lo)
    g = [Z.text(2, 13, "Energy before relaxation (eV per B)", 12, INK, anchor="start")]
    for t in (0, 0.2, 0.4, 0.6):
        g.append(f'<path d="M{L} {Z.n1(y(t))}H396" stroke="{GRID}" stroke-width="1"/>' + Z.text(L - 6, y(t) + 4, f"{t:g}", 11.5, MUT, anchor="end"))
    low = {(f, s): n["single_point"][(f, s)][0][0] for f in ("O-P", "O-B") for s, *_ in SITES}
    for x, s in ((xa, "B-P"), (xb, "B-Li")):
        a, b = y(low[("O-P", s)]) + 9, y(low[("O-B", s)]) - 9
        side = 1 if s == "B-P" else -1
        g.append(f'<path d="M{x} {Z.n1(a)}V{Z.n1(b)}" stroke="{REF}" stroke-width="1.3" stroke-dasharray="3 3"/>'
                 + halo(Z.text(x + side * 8, (a + b) / 2 + 4.5, f"{low[('O-P', s)] - low[('O-B', s)]:.2f}", 13, INK, True, "start" if side > 0 else "end")))
    said = []
    for fam, up in (("O-P", True), ("O-B", False)):
        name, col = "O next to " + fam[-1], OXY[fam][1]
        p, q = low[(fam, "B-P")], low[(fam, "B-Li")]
        win = f"{'P' if p < q else 'Li'} site lower by {abs(p - q):.3f}"
        if abs((p - q) - n["lean"][fam]) > 5e-4:
            raise Refuse(f"{fam}: 자리 차이가 판정 파일과 다르다")
        g.append(f'<path d="M{xa} {Z.n1(y(p))}L{xb} {Z.n1(y(q))}" stroke="{col}" stroke-width="2.4"/>')
        for x, v, a, d in ((xa, p, "end", -11), (xb, q, "start", 11)):
            g.append(f'<g><title>{name}, {"P" if x == xa else "Li"} site: {sig(v)} eV per B</title><circle cx="{x}" cy="{Z.n1(y(v))}" r="6" fill="{col}" stroke="#fff" stroke-width="2"/></g>'
                     + halo(Z.text(x + d, y(v) + 4.5, sig(v), 12.5, INK, True, a)))
        ym = (y(p) + y(q)) / 2
        g.append(halo(Z.text((xa + xb) / 2, ym - 27 if up else ym + 21, name, 12.5, INK, True)) + halo(Z.text((xa + xb) / 2, ym - 13 if up else ym + 35, win, 11.5, MUT)))
        said.append(f"with {name.replace('O ', 'oxygen ', 1)}, {sig(p)} on the P site and {sig(q)} on the Li site")
    g += [Z.text(xa, y1 + 18, "B on a P site", 12.5, INK, True), Z.text(xb, y1 + 18, "B on a Li site", 12.5, INK, True)]
    lab = "Lowest energy before relaxation for each boron site and oxygen position, in eV per boron: " + "; ".join(said) + ". Zero is the lowest Li-site structure."
    return f'<div class="chart">{Z.svg(W, y1 + 26, lab, "".join(g))}</div>'


def table(head, rows, cls=""):
    """머리 · 줄 → HTML 표. 줄의 첫 칸은 줄 이름. 폰에서는 칸마다 머리 글을 앞에 붙인다 (data-k)."""
    plain = [re.sub(r"<[^>]+>", "", h) for h in head]
    t = [f'<table class="{cls}">' if cls else "<table>", "<thead><tr>" + "".join(f'<th scope="col">{h}</th>' for h in head) + "</tr></thead>", "<tbody>"]
    for r in rows:
        if len(r) != len(head):
            raise Refuse(f"표의 칸 수가 머리와 다르다: {r}")
        t.append(f'<tr><th scope="row">{r[0]}</th>' + "".join(f'<td class="num" data-k="{html.escape(k, quote=True)}">{c}</td>' for k, c in zip(plain[1:], r[1:])) + "</tr>")
    return "\n".join(t + ["</tbody>", "</table>"])


def d_rows(verdict=VERDICT):
    """D 여섯 — [(무엇, D, 체적 탄성률 둘 또는 None)]"""
    v = json.load(open(verdict, encoding="utf-8"))
    plain = {k: next(t["D_eV_per_B"] for t in v[k] if t["B_GPa"] is None) for k in ("D_k331", "D_k441")}
    out = [("ions relaxed, k 3x3x1", plain["D_k331"], None), ("ions relaxed, k 4x4x1", plain["D_k441"], None)]
    for t in v["D_k331"]:
        if t["B_GPa"]:
            out.append(("volume corrected, k 3x3x1", t["D_eV_per_B"], (t["B_GPa"]["B-P"], t["B_GPa"]["B-Li"])))
    return out


def tab_result(raw=RAW):
    numbers(raw)                                          # 판정 파일의 D 를 전체 에너지로 다시 셈해 본다
    R, lim = d_rows(), 0.10
    pc = lambda d: f"{abs(d) / lim * 100:.0f} %"                                                                       # noqa: E731
    rows = [["원자 위치를 이완한 값, k 점 3 × 3 × 1", f"<strong>{sig(R[0][1])}</strong>", pc(R[0][1])], ["k 점을 4 × 4 × 1로 늘린 값", sig(R[1][1]), pc(R[1][1])]]
    rows += [[f"부피 보정, 체적 탄성률 {b[0]} / {b[1]} GPa", sig(d), pc(d)] for _, d, b in sorted(R[2:], key=lambda t: t[1])]
    return table(["계산", "D (eV/B)", "기준 0.10의 몇 %"], rows, "grid")


def tab_values(raw=RAW):
    """값만 남긴 판의 표 — tab_result 에서 기준에 대한 비율을 뺀 것."""
    numbers(raw)
    R = d_rows()
    rows = [["원자 위치를 이완한 값, k 점 3 × 3 × 1", f"<strong>{sig(R[0][1])}</strong>"], ["k 점을 4 × 4 × 1로 늘린 값", sig(R[1][1])]]
    rows += [[f"부피 보정, 체적 탄성률 {b[0]} / {b[1]} GPa", sig(d)] for _, d, b in sorted(R[2:], key=lambda t: t[1])]
    return table(["계산", "D (eV/B)"], rows, "grid")


def count(job, raw=RAW):
    el, *_ = relaxed(job, raw)
    return {e: el.count(e) for e in ORDER}


def formula(c):
    return "".join(e + (str(c[e]).translate(SUB) if c[e] > 1 else "") for e in ORDER if c.get(e))


def tab_cells(raw=RAW):
    c = {s: count(PANELS[i][0], raw) for i, s in ((0, "P"), (2, "Li"))}
    def mix(*parts):
        z = dict.fromkeys(ORDER, 0)
        for k, p in parts:
            for e, q in p.items():
                z[e] += k * q
        return z
    b2o3, li2s, li3ps4 = {"B": 2, "O": 3}, {"Li": 2, "S": 1}, {"Li": 3, "P": 1, "S": 4}
    if mix((1, HOST), (1, b2o3), (5, li2s)) != mix((1, c["P"]), (2, li3ps4)) or mix((1, HOST), (1, b2o3)) != mix((1, c["Li"]), (3, li2s)):
        raise Refuse(f"반응식의 원자 수가 안 맞는다 {c}")
    up, down = lithium(raw)
    rows = [["B 하나가 대신하는 원자", "P 하나", "Li 하나"], ["전하를 맞추려고 바꾼 Li의 수", f"B 하나당 {up}개를 더 넣음", f"B 하나당 {-down - 1}개를 더 뺌"],
            ["셀의 조성", formula(c["P"]), formula(c["Li"])], ["셀의 원자 수", str(sum(c["P"].values())), str(sum(c["Li"].values()))],
            ["셀을 만드는 반응", "바탕 + B₂O₃ + 5 Li₂S → 셀 + 2 Li₃PS₄", "바탕 + B₂O₃ → 셀 + 3 Li₂S"]]
    return table(["", "P 자리 모델", "Li 자리 모델"], rows, "two")


def corner(job, k, raw=RAW):
    """k 번째 B 의 둘레 (shell)."""
    el, F, C = relaxed(job, raw)
    return shell(el, F, C, [i for i, e in enumerate(el) if e == "B"][k])


def shell(el, F, C, b):
    """원자 b 의 둘레를 숫자로 — 이웃 (원소, 거리 Å, 그 이웃이 붙은 P 의 수) 셋 · 각의 합 ° · 세 이웃의 평면에서 b 까지 Å · 넷째 음이온까지 Å."""
    nb = around(el, F, C, b)
    if len(nb) != 3:
        raise Refuse(f"이웃이 셋이 아니라 {len(nb)} 개다")
    v = [x for _, x, _ in nb]
    dot = lambda p, q: sum(a * c for a, c in zip(p, q))                                                                 # noqa: E731
    turn = sum(math.degrees(math.acos(dot(v[i], v[j]) / S.norm(v[i]) / S.norm(v[j]))) for i, j in ((0, 1), (1, 2), (0, 2)))
    u, w = S.sub(v[1], v[0]), S.sub(v[2], v[0])
    n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
    far = []
    for j, e in enumerate(el):
        if e in ("S", "O", "Cl"):
            d = [F[j][m] - F[b][m] for m in range(3)]
            d = [x - round(x) for x in d]
            far += [S.norm([(d[0] + p) * C[0][m] + (d[1] + q) * C[1][m] + d[2] * C[2][m] for m in range(3)]) for p in (-1, 0, 1) for q in (-1, 0, 1)]
    return [(el[j], L, sum(1 for p, *_ in around(el, F, C, j) if el[p] == "P")) for j, _, L in nb], turn, abs(dot(v[0], n)) / S.norm(n), sorted(far)[3]


def tab_around(raw=RAW):
    c = [corner(j, k, raw) for j, k, *_ in PANELS]
    of = lambda x, e: [L for q, L, _ in x[0] if q == e]                                                                 # noqa: E731
    rng = lambda q: ", ".join(f"{x:.2f}" for x in q)                                                                    # noqa: E731
    rows = [["이웃", *(f"O {len(of(x, 'O'))}, S {len(of(x, 'S'))}" for x in c)], ["B–O (Å)", *(rng(of(x, "O")) for x in c)], ["B–S (Å)", *(rng(of(x, "S")) for x in c)],
            ["세 각의 합 (°)", *(f"{x[1]:.1f}" for x in c)], ["평면에서 벗어난 거리 (Å)", *(f"{x[2]:.2f}" for x in c)], ["넷째 음이온까지 (Å)", *(f"{x[3]:.1f}" for x in c)],
            ["P에도 붙은 이웃", *(f"{sum(1 for *_, p in x[0] if p)}개" for x in c)]]
    return table(["", "P 자리, 첫째 B", "P 자리, 둘째 B", "Li 자리, 첫째 B", "Li 자리, 둘째 B"], rows, "grid wide")


def tab_oxygen(raw=RAW):
    sp = numbers(raw)["single_point"]
    low = {k: r[0][0] for k, r in sp.items()}
    rows = [[f"산소가 {k} 옆", sig(low[(f, "B-P")]), sig(low[(f, "B-Li")]), f"{abs(low[(f, 'B-P')] - low[(f, 'B-Li')]):.3f} ({'P' if low[(f, 'B-P')] < low[(f, 'B-Li')] else 'Li'} 자리가 낮다)"]
            for f, k in (("O-B", "B"), ("O-P", "P"))]
    d = [low[("O-P", s)] - low[("O-B", s)] for s, *_ in SITES]
    return table(["이완 전 에너지 (eV/B)", "P 자리", "Li 자리", "자리에 따른 차이"], rows + [["산소 위치에 따른 차이", f"<strong>{d[0]:.3f}</strong>", f"<strong>{d[1]:.3f}</strong>", "–"]], "grid")


def tab_twelve(raw=RAW):
    sp = numbers(raw)["single_point"]
    rows = [[f"{ko}, 산소가 {f[-1]} 옆", *(sig(e) for e, _ in sp[(f, s)])] for s, ko, _ in SITES for f in ("O-B", "O-P")]
    return table(["이완 전 에너지 (eV/B)", "가장 낮은 것", "둘째", "셋째"], rows, "grid")


def placed():
    """산소의 위치만 바꾼 다른 계산 → (P 에 붙은 것 − B 에 붙은 것 eV/B₂O₃, 부피 보정한 가장 작은 값, 가장 큰 값, 어디에도 안 붙은 것 − B 에 붙은 것). 원자료의 에너지 · 압력으로 다시 셈해 판정 파일과 맞댄다."""
    v = json.load(open(RELAX2, encoding="utf-8"))
    fam = {f: [t for t in v["rows_stage9_representative"] + v["rows_second"] if t["family"] == f] for f in ("F_B", "F_P", "F_free")}
    if v["case"] != "a" or any(len(x) != 2 for x in fam.values()):
        raise Refuse("산소 위치 계산의 판정이 (a) 가 아니거나 후보가 둘씩이 아니다")
    cor = lambda t, B: t["E_eV"] - (t["P_GPa"] ** 2 * t["V_A3"] / (2 * B) / 160.21766 if B else 0.0)                     # noqa: E731
    val = lambda f, B: min(cor(t, B) for t in fam[f])                                                                   # noqa: E731
    gap = val("F_P", None) - val("F_B", None)
    c = [val("F_P", p) - val("F_B", b) for p in (21.7, 32.5) for b in (21.7, 32.5)]
    want = [v["robust"]["baseline_gap"], *v["corrected_gap_range_eV"]]
    if max(abs(a - b) for a, b in zip((gap, min(c), max(c)), want)) > 5e-4 or val("F_free", None) < val("F_P", None):
        raise Refuse(f"산소 위치 계산을 다시 셈하면 {gap:.4f} ({min(c):.4f} – {max(c):.4f}) 인데 판정 파일은 {want}")
    return gap, min(c), max(c), val("F_free", None) - val("F_B", None)


def june(raw=RAW, note=JUNE_E, cell=JUNE, anneal=NOV):
    """전자 구조 (ELF · ICOHP · 띠틈) 를 구한 6월 구조와, 그 뒤에 새로 만든 후보들 — 빠른 모델 (UMA) 의 셀 에너지 (어닐 · 셀까지 이완 · 같은 조성 128 원자).
    → {"B": [B 마다 (O 수, S 수)], "P": [O 가 붙은 P 마다 (O 수, S 수)], "rows": [(말, 6월 구조와의 차 eV/셀)]}"""
    el, F, C = reread(open(cell, encoding="utf-8").read(), "vasp")
    near = lambda i: tuple(sum(el[j] == q for j, _, _ in around(el, F, C, i)) for q in "OS")                              # noqa: E731
    B, P = [near(i) for i, e in enumerate(el) if e == "B"], [t for i, e in enumerate(el) if e == "P" and (t := near(i))[0]]
    m = re.search(r"\*\*−544\.(\d+)\*\* \| \*\*cfg0000 o019 ← V0\*\*", open(note, encoding="utf-8").read())
    if not m or collections.Counter(el) != collections.Counter({"Li": 58, "P": 8, "B": 2, "S": 41, "O": 3, "Cl": 16}):
        raise Refuse("6월 구조의 에너지 줄이나 조성이 기록과 다르다")
    E0 = -float("544." + m[1])
    r = json.load(open(anneal, encoding="utf-8"))["results"]
    fam = {k: [x["E_post_relax"] for x in r if x["name"].endswith("_O-" + k)] for k in ("bo4", "distributed")}
    if any(len(v) != 18 for v in fam.values()):
        raise Refuse("11월 후보가 꼴마다 열여덟이 아니다")
    dec = [x["E_uma_eV"] for x in json.load(open(os.path.join(raw, "sp_read_v2.json"), encoding="utf-8"))["rows"] if x["site"] == "B-P"]
    return {"B": sorted(B), "P": sorted(P), "rows": [("6월 구조, 산소가 P 옆 (ELF, ICOHP, 띠틈을 계산한 구조)", 0.0), ("11월 후보, 산소가 B 옆", min(fam["bo4"]) - E0),
                                                       ("11월 후보, 산소가 P 옆", min(fam["distributed"]) - E0), ("표 4의 P 자리 후보, 산소가 B 옆", min(dec) - E0)]}


def tab_june(raw=RAW):
    return table(["가장 낮은 것의 에너지 (셀당, 빠른 모델)", "6월 구조와의 차이 (eV)"], [[w, sig(d, 2) if i else "0"] for i, (w, d) in enumerate(june(raw)["rows"])])


def prose(raw=RAW):
    """보고서판의 글에 있어야 하는 숫자들 — 12-30 오후부터 이 판은 두 자리의 차이만 적는다 (사용자 '값만 좀 해서 넣어')."""
    numbers(raw)
    R = d_rows()
    cor = [abs(d) for _, d, b in R if b]
    if max(abs(d) for _, d, _ in R) >= 0.05:
        raise Refuse("글은 '여섯 값의 크기가 모두 0.05 eV보다 작다' 고 하는데 그보다 큰 값이 있다")
    return [f"B 하나당 {abs(R[0][1]):.3f} eV", f"{min(cor):.3f}–{max(cor):.3f} eV"]


PROSE = {"b2o3_b_site_report_": prose}


# ── 자료 묶음 (보고서판) ────────────────────────────────────────────────────────
def lines(head, rows):
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\r\n")
    w.writerow(head)
    w.writerows(rows)
    return f.getvalue()


def tables(raw=RAW):
    """→ {파일 이름: CSV 글}. 열 이름은 영어 · 값은 반올림 전 것에 가깝게."""
    n = numbers(raw)
    a = [[w, *(b or ("", "")), f"{d:.4f}", "0.10"] for w, d, b in d_rows()]
    s = [[en, {"O-B": "next to B", "O-P": "next to P"}[f], i + 1, f"{e:.4f}"] for k, _, en in SITES for f in ("O-B", "O-P") for i, (e, _) in enumerate(n["single_point"][(f, k)])]
    c = []
    for j, k, site, _ in PANELS:
        nb, turn, off, far = corner(j, k, raw)
        c += [[site, k + 1, e, f"{L:.3f}", p, f"{turn:.1f}", f"{off:.3f}", f"{far:.2f}"] for e, L, p in nb]
    return {"energy_difference.csv": lines(["calculation", "bulk_modulus_P_site_cell_GPa", "bulk_modulus_Li_site_cell_GPa", "D_eV_per_B (E_P_site - E_Li_site)", "limit_eV_per_B"], a),
            "candidates_before_relaxation.csv": lines(["boron_site", "oxygen_position", "rank", "energy_eV_per_B (lowest Li-site structure = 0)"], s),
            "boron_surroundings.csv": lines(["boron_site", "boron_number", "neighbor", "distance_A", "P_atoms_bonded_to_neighbor", "sum_of_three_angles_deg", "B_out_of_plane_A", "distance_to_fourth_anion_A"], c)}


def crystal(name, el, F, C, note):
    """이완한 셀 하나 → {확장자: 글}. CIF · VASP 는 분수 좌표, XYZ 는 직교 좌표 (Å)."""
    k = sorted(range(len(el)), key=lambda i: ORDER.index(el[i]))
    f = [(el[i], [x - math.floor(x) for x in F[i]]) for i in k]
    L = [S.norm(c) for c in C]
    ang = lambda p, q: math.degrees(math.acos(sum(a * b for a, b in zip(C[p], C[q])) / L[p] / L[q]))                     # noqa: E731
    tag, seen = [], {}
    for e, _ in f:
        seen[e] = seen.get(e, 0) + 1
        tag.append(f"{e}{seen[e]}")
    comp = " ".join(f"{e}{seen[e]}" for e in ORDER if e in seen)
    cif = (f"data_{name}\n# {note}\n_chemical_formula_sum '{comp}'\n" + "".join(f"_cell_length_{a} {v:.6f}\n" for a, v in zip("abc", L))
           + "".join(f"_cell_angle_{a} {v:.4f}\n" for a, v in (("alpha", ang(1, 2)), ("beta", ang(0, 2)), ("gamma", ang(0, 1))))
           + "_symmetry_space_group_name_H-M 'P 1'\n_symmetry_Int_Tables_number 1\nloop_\n_symmetry_equiv_pos_as_xyz\n'x, y, z'\n"
             "loop_\n_atom_site_label\n_atom_site_type_symbol\n_atom_site_fract_x\n_atom_site_fract_y\n_atom_site_fract_z\n_atom_site_occupancy\n"
           + "".join(f"{t:<5s} {e:<2s} {p[0]:.8f} {p[1]:.8f} {p[2]:.8f} 1.0\n" for t, (e, p) in zip(tag, f)))
    vasp = (f"{name} | {note}\n1.0\n" + "".join("  " + " ".join(f"{x:16.10f}" for x in c) + "\n" for c in C) + "  " + " ".join(e for e in ORDER if e in seen) + "\n  "
            + " ".join(str(seen[e]) for e in ORDER if e in seen) + "\nDirect\n" + "".join(f"  {p[0]:.10f} {p[1]:.10f} {p[2]:.10f}\n" for _, p in f))
    xyz = (f"{len(f)}\n" + 'Lattice="' + " ".join(f"{x:.8f}" for c in C for x in c) + f'" Properties=species:S:1:pos:R:3 pbc="T T T" | {name} | {note}\n'
           + "".join(f"{e:<2s} " + " ".join(f"{sum(p[m] * C[m][q] for m in range(3)):14.8f}" for q in range(3)) + "\n" for e, p in f))
    return {"cif": cif, "vasp": vasp, "xyz": xyz}


def reread(t, ext):
    """우리가 쓴 CIF · VASP · XYZ 를 다시 읽는다 (확인용) → (원소, 분수 좌표, 격자)."""
    if ext == "cif":
        a, b, c = (float(re.search(rf"_cell_length_{k} (\S+)", t)[1]) for k in "abc")
        ca, cb, cg = (math.cos(math.radians(float(re.search(rf"_cell_angle_{k} (\S+)", t)[1]))) for k in ("alpha", "beta", "gamma"))
        sg = math.sqrt(1 - cg * cg)
        y = (ca - cb * cg) / sg
        C = [[a, 0.0, 0.0], [b * cg, b * sg, 0.0], [c * cb, c * y, c * math.sqrt(1 - cb * cb - y * y)]]
        rows = [w.split() for w in t.split("_atom_site_occupancy\n")[1].strip().split("\n")]
        return [r[1] for r in rows], [[float(x) for x in r[2:5]] for r in rows], C
    L = t.split("\n")
    if ext == "vasp":
        C = [[float(x) for x in L[k].split()] for k in (2, 3, 4)]
        el = [e for e, k in zip(L[5].split(), L[6].split()) for _ in range(int(k))]
        return el, [[float(x) for x in w.split()] for w in L[8:8 + len(el)]], C
    v = [float(x) for x in re.search(r'Lattice="([^"]+)"', L[1])[1].split()]
    C = [v[:3], v[3:6], v[6:]]
    rows = [w.split() for w in L[2:2 + int(L[0])]]
    det = lambda m: sum(m[0][i] * (m[1][(i + 1) % 3] * m[2][(i + 2) % 3] - m[1][(i + 2) % 3] * m[2][(i + 1) % 3]) for i in range(3))   # noqa: E731
    part = lambda r: [det([r if i == k else C[i] for i in range(3)]) / det(C) for k in range(3)]                          # noqa: E731
    return [r[0] for r in rows], [part([float(x) for x in r[1:4]]) for r in rows], C


def files(raw=RAW):
    """자료 묶음의 속 {경로: 바이트}."""
    out = {k: v.encode("ascii") for k, v in tables(raw).items()}
    for job, name in KEPT:
        for x, t in crystal(name, *relaxed(job, raw), "PBE, ions relaxed in a fixed cell (2436.33 A^3)").items():
            out[f"structures/{name}.{x}"] = t.encode("ascii")
    out["README.txt"] = ("B2O3를 넣은 Li5.4PS4.4Cl1.6에서 B의 자리 비교 (2026-12-30)\r\n\r\n"
                         "energy_difference.csv             두 자리의 에너지 차이 D와 구분 기준 (eV/B)\r\n"
                         "candidates_before_relaxation.csv  원자 위치를 이완하기 전 후보 12개의 에너지 (eV/B)\r\n"
                         "boron_surroundings.csv            가장 낮은 구조에서 B 둘레의 거리와 각\r\n"
                         "structures/                       이완한 셀 셋 (CIF, VASP, XYZ). b_on_p_site_lowest와 b_on_li_site_lowest가 D에 쓴 구조다\r\n\r\n"
                         "D는 P 자리 모델의 에너지에서 Li 자리 모델의 에너지를 뺀 값이다. 크기가 0.10 eV/B보다 작으면 구분하지 않는다.\r\n"
                         "이완 전 값과 D는 다른 양이라 직접 비교하지 않는다.\r\n").encode("utf-8-sig")
    return out


def button(raw=RAW):
    b, name = io.BytesIO(), "b2o3_b_site_data_2026_12_30"
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for k, v in sorted(files(raw).items()):
            i = zipfile.ZipInfo(f"{name}/{k}", STAMP)
            i.compress_type, i.external_attr, i.create_system = zipfile.ZIP_DEFLATED, 0o644 << 16, 3
            z.writestr(i, v)
    d = b.getvalue()
    return f'\n<p><a class="get" download="{name}.zip" href="data:application/zip;base64,{base64.b64encode(d).decode()}">자료 내려받기 (ZIP, {len(d) / 1024:.0f} KB)</a></p>\n'


def inside(t):
    """페이지에 든 ZIP 의 속 — 압축 바이트는 zlib 판마다 달라서 속으로 견준다."""
    m = re.search(r'href="data:application/zip;base64,([A-Za-z0-9+/=]+)"', (PACK.search(t) or [""])[0])
    if not m:
        return None
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(m[1]))) as z:
        return {n.split("/", 1)[1]: z.read(n) for n in z.namelist()}


FIGS = {"around_b": fig_around_b, "gap": fig_gap, "oxygen": fig_oxygen, "where": fig_where, "reach": fig_reach, "lean": fig_lean,
        "levels": fig_levels, "t_result": tab_result, "t_cells": tab_cells, "t_around": tab_around, "t_oxygen": tab_oxygen, "t_twelve": tab_twelve, "t_june": tab_june, "t_values": tab_values}
MARK = re.compile(r"(<!-- site_fig:([a-z_]+) -->\n?)(.*?)(\n?<!-- /site_fig -->)", re.S)


def refill(t, raw=RAW):
    """→ (새 글, 그림 이름 목록). 표식이 없거나 모르는 이름이면 멈춘다."""
    names = [m.group(2) for m in MARK.finditer(t)]
    if t.count("<!-- site_fig:") != len(names) or not names:
        raise Refuse(f"그림 표식이 짝이 안 맞는다 (여는 표식 {t.count('<!-- site_fig:')} · 읽은 짝 {len(names)})")
    bad = [n for n in names if n not in FIGS]
    if bad:
        raise Refuse(f"모르는 그림 이름 {bad} (아는 것: {sorted(FIGS)})")
    return MARK.sub(lambda m: f"<!-- site_fig:{m.group(2)} -->\n{FIGS[m.group(2)](raw)}\n<!-- /site_fig -->", t), names


def wrong(path, t, raw=RAW):
    """페이지가 원자료와 다른 곳들 (없으면 빈 목록) — 그림 · 표 · 자료 묶음 · 글 속의 숫자."""
    out = [] if refill(t, raw)[0] == t else ["그림이나 표가 원자료와 다르다"]
    if "<!-- site_pack -->" in t:
        a, b = inside(t), files(raw)
        out += ["자료 묶음이 비어 있다"] if a is None else [f"자료 묶음의 {k}" for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
    say = html.unescape(re.sub(r"<[^>]+>", "", MARK.sub("", PACK.sub("", t))))
    for k, f in PROSE.items():
        if k in os.path.basename(path):
            out += [f"글에 '{x}' 가 없다" for x in f(raw) if x not in say]
    return out


def main(a=None):
    a = sys.argv[1:] if a is None else a
    if a == ["--selftest"]:
        return selftest()
    if a[:1] == ["numbers"]:
        n = numbers()
        print(f"D {sig(n['D'], 4)} · 촘촘한 k {sig(n['D_dense_k'], 4)} (변화 {sig(n['D_dense_k'] - n['D'], 4)}) · 부피 보정 {[sig(v, 4) for v in n['D_volume']]} · 압력 최대 {n['P_max_GPa']:.2f} GPa")
        for k, v in n["single_point"].items():
            print(k, [(sig(e), m) for e, m in v])
        print("묶음 안 최저끼리의 차", {k: sig(v) for k, v in n["lean"].items()})
        for j, k, site, _ in PANELS:
            _, o, s, br = piece(j, k)
            print(site, j, f"B{k + 1}", "B–O", [round(x, 3) for x in o], "B–S", [round(x, 3) for x in s], "P 에도 붙은 이웃", br)
        return 0
    if a[:1] == ["view"]:
        with own_parts():
            for j, k, site, v in PANELS:
                print(site, j, k, "지금", v, "덜 겹치는 각", Z.best_view(piece(j, k)[0]))
        return 0
    if len(a) == 2 and a[0] in ("fill", "check"):
        t = open(a[1], encoding="utf-8").read()
        new, names = refill(t)
        if a[0] == "fill":
            open(a[1], "w", encoding="utf-8").write(PACK.sub(lambda m: m[1] + button() + m[2], new))
            print(f"그림 · 표 {len(names)} 개를 넣었다: {', '.join(names)}")
            return 0
        bad = wrong(a[1], t)
        print(f"그림 · 표 {len(names)} 개가 원자료와 {'같다' if not bad else '다르다'}" + "".join(f"\n  · {x}" for x in bad))
        return 1 if bad else 0
    if len(a) == 2 and a[0] == "csv":
        for k, v in tables().items():
            p = os.path.join(a[1], "b2o3_b_site_" + k.replace(".csv", "_2026_12_30.csv"))
            open(p, "w", encoding="ascii", newline="").write(v)
            print(p)
        return 0
    print(__doc__)
    return 2


def selftest():
    global PANELS
    bad = []

    def chk(ok, what):
        print(("  ✓ " if ok else "  ✗ ") + what)
        if not ok:
            bad.append(what)

    def no(f, what):
        try:
            f()
        except Refuse:
            chk(True, "음성: " + what)
        else:
            chk(False, "음성: " + what)
    n = numbers()
    v = json.load(open(VERDICT, encoding="utf-8"))
    chk(abs(n["D"] - next(t for t in v["D_k331"] if t["B_GPa"] is None)["D_eV_per_B"]) < 1e-12 and max(map(abs, n["D_volume"])) < n["limit"], "판정 파일의 D 를 전체 에너지로 다시 셈해 같다")
    chk((sig(0.107), sig(-0.048), sig(0.0001)) == ("+0.107", "−0.048", "0.000"), "부호를 바로 적는다")
    chk(min(e for (_, u), r in n["single_point"].items() if u == "B-Li" for e, _ in r) == 0, "이완 전 에너지의 0 은 Li 자리의 가장 낮은 구조다")
    # 그림의 점이 값의 자리에 찍혔나 — 축을 그림에서 되읽는다 (그리는 식을 다시 쓰지 않는다)
    num = r"(-?[0-9.]+)"

    def axis(g):
        t = [(float(a), float(b.replace("−", "-"))) for a, b in re.findall(rf'<path d="M{num} [0-9.]+v4"[^>]*/><text [^>]*>(−?[0-9.]+)</text>', g)]
        (xa, va), (xb, vb) = t[0], t[-1]
        return lambda x: va + (float(x) - xa) * (vb - va) / (xb - xa)
    g = fig_gap()
    at = axis(g)
    dots = [at(x) for x in re.findall(rf'<circle cx="{num}"', g)]
    want = [n["D"], n["D_dense_k"], *n["D_volume"]]
    chk(len(dots) == 6 and all(abs(a - b) < 1e-3 for a, b in zip(dots, want)), "차이 그림: 점 여섯이 값의 자리에 있다")
    edge = re.search(rf'<path d="M{num} [0-9.]+V[0-9.]+M{num} [0-9.]+V[0-9.]+"[^>]*stroke-dasharray', g)
    chk(edge and abs(at(edge.group(1)) + 0.1) < 1e-3 and abs(at(edge.group(2)) - 0.1) < 1e-3, "차이 그림: 띠의 두 끝이 ±0.10 이다")
    chk(all(sig(x) in g for x in (n["D"], n["D_dense_k"], min(want[2:]), max(want[2:]))), "차이 그림: 적힌 숫자가 값과 같다")
    g = fig_oxygen()
    at = axis(g)
    got = sorted((round(at(x), 2), f == "#fff") for x, f in re.findall(rf'<circle cx="{num}"[^>]*? fill="([^"]+)"', g))
    want = sorted((round(e, 2), i > 0) for r in n["single_point"].values() for i, (e, _) in enumerate(r))
    chk(len(got) == 12 and all(abs(a[0] - b[0]) < 0.011 and a[1] == b[1] for a, b in zip(got, want)), "산소 그림: 점 열둘이 값의 자리에 있고 묶음마다 최저 하나만 찼다")
    chk("P site lower by 0.107 eV" in g and "Li site lower by 0.131 eV" in g and n["lean"]["O-B"] < 0 < n["lean"]["O-P"], "산소 그림: 어느 쪽이 낮은지가 부호와 맞는다")
    # 쉬운 판의 그림 셋
    up, down = lithium()
    g = fig_where()
    P = g.split('class="mol"')[1:]
    count = lambda q, c: len(re.findall(rf'<circle cx="[0-9]+" cy="[0-9]+" r="(?:7.5|8|11)" fill="{c}"', q))                                                           # noqa: E731
    got = [tuple(count(q.split("</svg>")[0], c) for c in (ELEM["B"][0], ELEM["P"][0], ELEM["S"][0], LI)) for q in P]
    chk(got == [(0, 6, 24, 7), (1, 5, 24, 7 + up), (1, 6, 24, 7 + down)] and (up, down) == (2, -3), f"모식도: 붕소가 밀어낸 원자와 Li 의 수가 계산한 셀과 같다 {got}")
    chk(all((g.count(f">{e}</text>") == n) for e, n in (("B", 2), ("P", 17))) and f"{up} more Li per B" in g and f"{-down} fewer Li per B" in g and P[2].count("stroke-dasharray") >= 2, "모식도: 글자와 빠진 Li 의 표시")
    g = fig_reach()
    at = axis(g)
    r = re.search(rf'<rect x="{num}" y="66" width="{num}" height="16"', g)
    v = [abs(q) for q in (n["D"], n["D_dense_k"], *n["D_volume"])]
    edge = re.search(rf'<path d="M{num} 32V104" stroke="{ACC}"', g)
    chk(r and abs(at(r.group(1)) - min(v)) < 1e-3 and abs(at(float(r.group(1)) + float(r.group(2))) - max(v)) < 1e-3 and edge and abs(at(edge.group(1)) - 0.1) < 1e-3, "쉬운 차이 그림: 막대의 두 끝과 기준 줄이 값의 자리에 있다")
    chk(f"{min(v):.2f} to {max(v):.2f}" in g and "0.01 to 0.05" in g and "P site" not in g and "−" not in g, "쉬운 차이 그림: 크기만 적고 어느 쪽이 낮은지는 적지 않는다")
    g = fig_lean()
    R = [(float(a), float(b)) for a, b in re.findall(rf'<rect x="{num}" y="[0-9.]+" width="{num}" height="20"', g)]
    chk(len(R) == 2 and abs(R[0][0] + R[0][1] - 200) < 0.06 and R[1][0] == 200 and all(abs(w / 1000 - abs(n["lean"][k])) < 1e-3 for (_, w), k in zip(R, ("O-B", "O-P"))), "산소 막대: 낮은 자리 쪽으로 값만큼 뻗는다")
    chk(g.index("0.11 eV</text>") < g.index("O next to B</text>") < g.index("0.13 eV</text>") < g.index("O next to P</text>") and "the P site is lower by 0.11" in g and "the Li site is lower by 0.13" in g, "산소 막대: 적힌 값과 읽어 주는 글이 부호와 맞는다")
    old = (Z.ELEM, Z.linked)
    g = fig_around_b()
    chk(g.count('class="mol"') == 4 and (Z.ELEM, Z.linked) == old, "구조 그림 넷 · 빌려 온 부품의 색과 결합 규칙을 되돌려 놓는다")
    pc = [piece(j, k) for j, k, _, _ in PANELS]
    chk([len(p[1]) for p in pc] == [1, 2, 2, 1] and [p[3] for p in pc] == [0, 0, 2, 2], "B 이웃의 수와 P 에도 붙은 이웃의 수")
    chk(all(f"{x:.2f}" in g for p in pc for x in (min(p[1]), max(p[1]), min(p[2]), max(p[2]))), "구조 그림: 적힌 거리가 구조의 거리와 같다")
    a = around(["B", "O", "S", "O", "S"], [[0.02, 0.5, 0.98], [0.93, 0.5, 0.98], [0.02, 0.5, 0.13], [0.02, 0.66, 0.98], [0.02, 0.3, 0.98]], [[12.0, 0, 0], [0, 12.0, 0], [0, 0, 12.0]], 0)
    chk([(j, round(L, 2)) for j, _, L in a] == [(1, 1.08), (2, 1.8)] and a[0][1][0] < 0 < a[1][1][2], "셀 경계를 넘는 이웃을 가까운 쪽으로 세고, 결합 거리 밖의 O (1.92 Å) · S (2.40 Å) 는 세지 않는다")
    page = "앞\n" + "\n".join(f"<!-- site_fig:{k} -->\n<!-- /site_fig -->" for k in FIGS) + "\n뒤\n"
    one, names = refill(page)
    chk(sorted(names) == sorted(FIGS) and one.count("<svg") > 5 and one.startswith("앞\n") and one.endswith("\n뒤\n") and refill(one)[0] == one, "표식 사이만 갈아 끼우고 두 번 해도 같다")
    chk(refill(one.replace(sig(n["D"]), "−0.148", 1))[0] == one, "음성: 손으로 고친 숫자는 check 가 다르다고 한다")
    no(lambda: refill("그림 없는 글"), "표식이 없으면 멈춘다")
    no(lambda: refill(page.replace("site_fig:gap", "site_fig:gapp")), "모르는 그림 이름이면 멈춘다")
    no(lambda: refill(page.replace("<!-- /site_fig -->", "", 1).replace("<!-- /site_fig -->", "", 1).replace("<!-- /site_fig -->", "", 1)), "닫는 표식이 없으면 멈춘다")
    no(lambda: frame(-1, 1, (0,), 0, 1, 0, 1, "")[0](1.2), "축 밖의 값은 그리지 않고 멈춘다")
    keep, PANELS = PANELS, [("r4_BMP_04_OB", *PANELS[0][1:]), *PANELS[1:]]
    no(numbers, "구조 그림의 잡이 자리마다의 최저 구조가 아니면 멈춘다")
    PANELS = keep
    with tempfile.TemporaryDirectory() as d:
        def twist(src, f):
            t = json.load(open(src, encoding="utf-8"))
            f(t)
            q = os.path.join(d, "t.json")
            json.dump(t, open(q, "w", encoding="utf-8"))
            return q
        no(lambda: numbers(verdict=twist(VERDICT, lambda t: t["verdict"].update(code="a"))), "판정이 '못 가른다' 가 아니면 멈춘다")
        no(lambda: numbers(verdict=twist(VERDICT, lambda t: t["D_k331"][0].update(D_eV_per_B=t["D_k331"][0]["D_eV_per_B"] + 0.01) if t["D_k331"][0]["B_GPa"] is None else 1 / 0)), "판정 파일의 D 가 에너지와 안 맞으면 멈춘다")
        no(lambda: numbers(verdict=twist(VERDICT, lambda t: t["D_k441"][0]["site_min"].update({"B-P": "BMP_04_OB"}))), "판정 파일이 댄 최저 구조가 에너지와 다르면 멈춘다")
        no(lambda: numbers(verdict=twist(VERDICT, lambda t: t["D_k331"].pop())), "압력 어림이 넷이 아니면 멈춘다")
        no(lambda: numbers(read=twist(READ, lambda t: t["relaxed"][0].update(E_eV=t["relaxed"][0]["E_eV"] - 1.0))), "더 낮은 구조가 따로 있으면 멈춘다")
        no(lambda: numbers(read=twist(READ, lambda t: t["relaxed"][1].update(E_eV=t["relaxed"][1]["E_eV"] - 0.01))), "이완 에너지가 조금만 달라도 멈춘다")
        raw = os.path.join(d, "raw")
        os.makedirs(raw)

        def rows(f):
            t = json.load(open(os.path.join(RAW, "sp_read_v2.json"), encoding="utf-8"))
            f(t["rows"])
            json.dump(t, open(os.path.join(raw, "sp_read_v2.json"), "w", encoding="utf-8"))
            return raw
        no(lambda: numbers(raw=rows(lambda r: r.pop())), "이완 전 후보가 열둘이 아니면 멈춘다")
        no(lambda: numbers(raw=rows(lambda r: min((x for x in r if x["site"] == "B-P"), key=lambda x: x["E_eV"]).update(E_eV=r[0]["E_eV"] - 99))), "이완 전 에너지가 판정 파일의 차이와 안 맞으면 멈춘다")
        job = PANELS[0][0]
        s, t = os.path.join(RAW, "relax_dft", job), os.path.join(raw, "relax_dft", job)
        os.makedirs(t)
        shutil.copy(os.path.join(s, "scf.in"), t)
        out = gzip.open(os.path.join(s, "scf.out.gz"), "rt", encoding="utf-8", errors="replace").read()

        def put(o):
            with gzip.open(os.path.join(t, "scf.out.gz"), "wt", encoding="utf-8", compresslevel=1) as f:
                f.write(o[-60000:] if o.find("number of atoms/cell") < 0 else o)
            return raw
        head = next(l for l in out.splitlines() if "number of atoms/cell" in l)
        tail = head + "\n" + out[out.rfind("bfgs converged") - 20:]
        chk(relaxed(job, put(tail)) == relaxed(job), "마지막 좌표를 읽는다 (출력의 끝만 있어도 같다)")
        no(lambda: relaxed(job, put(tail.replace("bfgs converged", "bfgs"))), "이완이 끝나지 않은 출력이면 멈춘다")
        k = tail.rfind("\nS")
        no(lambda: relaxed(job, put(tail[:k] + tail[tail.index("\n", k + 1):])), "좌표가 하나 모자라면 멈춘다")
        k = tail.rfind("\nB ")
        q = tail[:k + 1] + tail[k + 1:].replace("B ", "S ", 1)
        no(lambda: piece(job, 0, put(q)), "B 가 둘이 아니면 멈춘다")
    # ── 보고서판 (2026-12-30) ──
    g = fig_levels()
    t = [(float(b), float(v)) for b, v in re.findall(rf'<path d="M34 {num}H396"[^>]*/><text [^>]*>([0-9.]+)</text>', g)]
    at = lambda y: t[0][1] + (float(y) - t[0][0]) * (t[-1][1] - t[0][1]) / (t[-1][0] - t[0][0])                          # noqa: E731
    low = {k: r[0][0] for k, r in n["single_point"].items()}
    dot = [(float(x), at(y), c) for x, y, c in re.findall(rf'<circle cx="{num}" cy="{num}" r="6" fill="(#[0-9a-f]+)"', g)]
    want = [(x, low[(f, s)], OXY[f][1]) for f in ("O-P", "O-B") for x, s in ((124, "B-P"), (306, "B-Li"))]
    chk(len(t) == 4 and len(dot) == 4 and all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-3 and a[2] == b[2] for a, b in zip(dot, want)), "이완 전 그림: 점 넷이 값의 높이에 있고 왼쪽이 P 자리다")
    chk(all((a[0] - b[0]) * (a[1] - b[1]) < 0 for a, b in zip(t, t[1:])), "이완 전 그림: 큰 값이 위에 있다")
    line = re.findall(rf'<path d="M124 {num}L306 {num}" stroke="(#[0-9a-f]+)"', g)
    chk([(round(at(a), 3), round(at(b), 3), c) for a, b, c in line] == [(round(low[(f, "B-P")], 3), round(low[(f, "B-Li")], 3), OXY[f][1]) for f in ("O-P", "O-B")], "이완 전 그림: 줄은 산소 위치가 같은 둘을 잇는다")
    word = re.findall(r">([^<>]+)</text>", g)
    chk([word[word.index(k) + 1] for k in ("O next to P", "O next to B")] == ["Li site lower by 0.131", "P site lower by 0.107"] and word.index("0.62") < word.index("0.38") and {"+0.514", "+0.383", "−0.107", "0.000"} <= set(word), "이완 전 그림: 적힌 말과 숫자")
    cells = lambda h: [[re.sub(r"<[^>]+>", "", c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r)] for r in re.findall(r"<tr>(.*?)</tr>", h, re.S)]                                   # noqa: E731
    q = cells(tab_result())
    chk([r[1:] for r in q[1:]] == [["−0.048", "48 %"], ["−0.046", "46 %"], ["−0.031", "31 %"], ["−0.025", "25 %"], ["−0.014", "14 %"], ["−0.008", "8 %"]] and [r[0].split()[-4:] for r in q[3:]]
        == [["21.7", "/", "32.5", "GPa"], ["32.5", "/", "32.5", "GPa"], ["21.7", "/", "21.7", "GPa"], ["32.5", "/", "21.7", "GPa"]], "표 2: 값 여섯과 비율, 탄성률의 차례는 P 자리 셀이 앞이다")
    chk({(b["B-P"], b["B-Li"]): round(t["D_eV_per_B"], 3) for t in json.load(open(VERDICT, encoding="utf-8"))["D_k331"] if (b := t["B_GPa"])} == {(21.7, 32.5): -0.031, (32.5, 32.5): -0.025, (21.7, 21.7): -0.014, (32.5, 21.7): -0.008}, "표 2 의 짝이 판정 파일과 같다")
    q = cells(tab_cells())
    chk(q[3][1:] == ["Li₅₈P₈B₂S₄₁O₃Cl₁₆", "Li₄₈P₁₀B₂S₄₁O₃Cl₁₆"] and q[4][1:] == ["128", "120"] and q[2][1:] == ["B 하나당 2개를 더 넣음", "B 하나당 2개를 더 뺌"], "표 1: 조성 · 원자 수 · 더 넣고 뺀 Li")
    keep, HOST["S"] = HOST["S"], 43
    no(tab_cells, "반응식의 원자 수가 안 맞으면 멈춘다")
    HOST["S"] = keep
    q = cells(tab_around())                                     # 따로 만든 프로그램으로 잰 값 (2026-12-30) 과 견준다
    chk([list(c) for c in zip(*(r[1:] for r in q[1:]))] == [["O 1, S 2", "1.35", "1.87, 1.87", "359.9", "0.02", "3.7", "0개"], ["O 2, S 1", "1.36, 1.37", "1.92", "359.8", "0.04", "3.4", "0개"],
        ["O 2, S 1", "1.41, 1.41", "1.80", "359.9", "0.03", "3.5", "2개"], ["O 1, S 2", "1.38", "1.81, 1.88", "360.0", "0.00", "3.5", "2개"]], "표 3: B 둘레의 거리와 각")
    box, h, r = [[10.0, 0, 0], [0, 10.0, 0], [0, 0, 10.0]], 0.3, 1.8
    ring = [[0.5 + r * math.cos(a) / 10, 0.98 + r * math.sin(a) / 10, 0.5 - h / 10] for a in (0.2, 0.2 + 2 * math.pi / 3, 0.2 + 4 * math.pi / 3)]
    near, turn, off, far = shell(["B", "S", "S", "S", "Cl", "P"], [[0.5, 0.98, 0.5], *ring, [0.5, 0.98, 0.79], [ring[0][0] + 0.2, ring[0][1], ring[0][2]]], box, 0)
    want = 3 * math.degrees(math.acos((h * h - r * r / 2) / (h * h + r * r)))
    chk(abs(turn - want) < 1e-6 and abs(off - h) < 1e-9 and abs(far - 2.9) < 1e-9 and [(e, round(L, 4), p) for e, L, p in near].count(("S", round(math.hypot(h, r), 4), 1)) == 1, "만든 구조: 각의 합 · 평면에서 벗어난 거리 · 넷째 음이온 · P 에도 붙은 이웃 하나")
    up = [[a, c, (z + 0.48) % 1] for a, c, z in [[0.5, 0.98, 0.5], *ring, [0.5, 0.98, 0.79]]]
    chk(abs(shell(["B", "S", "S", "S", "Cl"], up, box, 0)[3] - 2.9) < 1e-9 and up[0][2] > 0.9 > 0.3 > up[4][2], "만든 구조: 셀 경계 너머의 넷째 음이온을 가까운 쪽으로 잰다")
    chk((formula({"Li": 3, "P": 1, "S": 4}), formula({"Li": 2, "S": 1})) == ("Li₃PS₄", "Li₂S"), "화학식: 하나뿐인 원소에는 1 을 적지 않는다")
    toy = [["S", "Li", "S", "P"], [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6], [0.7, 0.8, 0.9], [0.15, 0.25, 0.35]], box]
    back = {x: reread(w, x) for x, w in crystal("toy", *toy, "note").items()}
    chk(all(sorted((e, *(round(q, 6) for q in f)) for e, f in zip(b[0], b[1])) == sorted((e, *f) for e, f in zip(*toy[:2])) for b in back.values()), "구조 파일: 원소가 섞여 있어도 원소마다 제 좌표가 붙는다")
    no(lambda: shell(["B", "S", "S"], [[0.5, 0.98, 0.5], *ring[:2]], box, 0), "B 의 이웃이 셋이 아니면 멈춘다")
    q = cells(tab_oxygen())
    chk(q[1:] == [["산소가 B 옆", "−0.107", "0.000", "0.107 (P 자리가 낮다)"], ["산소가 P 옆", "+0.514", "+0.383", "0.131 (Li 자리가 낮다)"], ["산소 위치에 따른 차이", "0.621", "0.383", "–"]], "표 4: 자리 × 산소 위치")
    q = cells(tab_values())
    chk([r[1] for r in q[1:]] == ["−0.048", "−0.046", "−0.031", "−0.025", "−0.014", "−0.008"] and [r[:2] for r in cells(tab_result())[1:]] == q[1:] and all(len(r) == 2 for r in q), "값만 남긴 표: D 여섯 · 비율 칸이 없다")
    q = cells(tab_twelve())
    chk(q[1:] == [["P 자리, 산소가 B 옆", "−0.107", "0.000", "+0.095"], ["P 자리, 산소가 P 옆", "+0.514", "+0.558", "+0.599"], ["Li 자리, 산소가 B 옆", "0.000", "+0.508", "+0.730"], ["Li 자리, 산소가 P 옆", "+0.383", "+0.643", "+1.329"]], "표 5: 후보 열둘")
    no(lambda: table(["가", "나"], [["하나"]]), "표의 칸 수가 머리와 다르면 멈춘다")
    chk('data-k="가 나"' in table(["", "<b>가</b> 나"], [["하나", "1"]]) and 'class="grid"' in table(["", "가"], [["하나", "1"]], "grid"), "표: 폰에서 쓸 머리 글에는 꼬리표가 없다")
    chk([round(x, 3) for x in placed()] == [0.540, 0.518, 0.527, 3.680], "산소 위치 계산을 에너지 · 압력으로 다시 셈해 판정 파일과 같다")
    J = june()
    chk((J["B"], J["P"]) == ([(0, 3), (0, 3)], [(1, 3), (2, 2)]) and [sig(d, 2) for _, d in J["rows"]] == ["0.00", "−0.01", "+0.51", "−0.10"], "6월 구조: B 둘은 S 셋에만, 산소 셋은 P 에 붙고 (PS₂O₂ · PS₃O), 뒤에 만든 후보와의 차이 셋")
    q = cells(tab_june())
    chk([r[1] for r in q[1:]] == ["0", "−0.01", "+0.51", "−0.10"] and "ELF" in q[1][0], "표 5: 6월 구조가 0 이고 차이의 부호")
    with tempfile.TemporaryDirectory() as d:
        def other(src, f):
            q = os.path.join(d, os.path.basename(src))
            open(q, "w", encoding="utf-8").write(f(open(src, encoding="utf-8").read()))
            return q
        no(lambda: june(note=other(JUNE_E, lambda t: t.replace("cfg0000 o019 ← V0", "cfg0000 o018 ← V0"))), "6월 에너지의 줄이 없으면 멈춘다")
        no(lambda: june(cell=other(JUNE, lambda t: t.replace("58 8 2 41 3 16", "58 8 2 42 2 16"))), "6월 구조의 조성이 다르면 멈춘다")

        def fewer(t):
            t = json.loads(t)
            t["results"].remove(next(x for x in t["results"] if x["name"].endswith("_O-bo4")))
            return json.dumps(t)
        no(lambda: june(anneal=other(NOV, fewer)), "11월 후보가 하나 모자라면 멈춘다")
        swap = os.path.join(d, "s.vasp")
        L = open(JUNE, encoding="utf-8").read().split("\n")
        at, first = (lambda k: [float(x) for x in L[8 + k].split()[:3]]), 58 + 8 + 2 + 41
        b, sulfur = at(66), around(*reread("\n".join(L), "vasp"), 66)[0][0]
        L[8 + first], L[8 + sulfur] = " ".join(f"{x + 0.76 * (y - x - round(y - x)):.10f}" for x, y in zip(b, at(sulfur))), L[8 + first]
        open(swap, "w", encoding="utf-8").write("\n".join(L))
        chk(june(cell=swap)["B"] == [(0, 3), (1, 2)], "만든 구조: 산소 하나를 B 옆의 S 자리로 당겨 옮기면 B 의 이웃이 O 하나 S 둘이 된다")
    say = " ".join(prose())
    page = "글 " + say + "\n" + "\n".join(f"<!-- site_fig:{k} -->\n<!-- /site_fig -->" for k in ("levels", "t_result")) + "\n<!-- site_pack -->\n<!-- /site_pack -->\n"
    full = PACK.sub(lambda m: m[1] + button() + m[2], refill(page)[0])
    here = "/x/b2o3_b_site_report_2026_12_30.html"
    chk(wrong(here, full) == [], "보고서판: 글 · 표 · 그림 · 자료가 다 맞으면 걸리지 않는다")
    chk(prose() == ["B 하나당 0.048 eV", "0.008–0.031 eV"], "보고서판 글의 숫자 둘")
    global d_rows
    keep, d_rows = d_rows, lambda *a: [("x", -0.051, None)] + keep()[1:]
    try:
        no(prose, "글이 '0.05 eV보다 작다' 고 하는데 큰 값이 있으면 멈춘다")
    finally:
        d_rows = keep
    for a in prose():
        miss = wrong(here, full.replace(a, "빠짐", 1))
        if miss != [f"글에 '{a}' 가 없다"] and not (miss and all(m.startswith("글에 '") for m in miss)):
            chk(False, f"음성: 글에서 '{a}' 가 빠졌는데 {miss}")
    chk(wrong(here, full.replace("B 하나당 0.048 eV", "B 하나당 0.049 eV", 1)) == ["글에 'B 하나당 0.048 eV' 가 없다"], "음성: 글 속의 숫자를 손으로 고치면 그 숫자를 댄다")
    chk(wrong("/x/b2o3_b_site_easy_2026_12_29.html", full.replace("B 하나당 0.048 eV", "")) == [], "글 속의 숫자는 보고서판에서만 본다")
    chk(wrong(here, page) and "자료 묶음이 비어 있다" in wrong(here, page), "음성: 빈 자료 묶음")
    chk(wrong(here, full.replace("−0.048</strong>", "−0.058</strong>", 1)) == ["그림이나 표가 원자료와 다르다"], "음성: 표의 숫자를 손으로 고치면 걸린다")
    chk("글에 'B 하나당 0.048 eV' 가 없다" in wrong(here, full.replace("B 하나당 0.048 eV", "", 1).replace("<!-- site_fig:levels -->", "<!-- site_fig:levels -->B 하나당 0.048 eV", 1)), "음성: 그림 · 표 안에만 있는 숫자는 글에 있는 것으로 치지 않는다")
    other = io.BytesIO()
    with zipfile.ZipFile(other, "w") as z:
        for k, v in files().items():
            z.writestr("b/" + k, v.replace(b"-0.048", b"-0.058") if k == "energy_difference.csv" else v)
    fake = re.sub(r"base64,[A-Za-z0-9+/=]+", "base64," + base64.b64encode(other.getvalue()).decode(), full)
    chk(wrong(here, fake) == ["자료 묶음의 energy_difference.csv"], "음성: 자료 묶음 속의 숫자 하나가 다르면 그 파일을 댄다")
    f = files()
    chk(sorted(f) == sorted(["README.txt", "boron_surroundings.csv", "candidates_before_relaxation.csv", "energy_difference.csv", *(f"structures/{b}.{x}" for _, b in KEPT for x in ("cif", "vasp", "xyz"))]) and inside(full) == f, "자료 묶음의 속")
    rows = {k: list(csv.reader(io.StringIO(b.decode("ascii")))) for k, b in f.items() if k.endswith(".csv")}
    chk([len(r) for r in rows.values()] == [7, 13, 13] and [r[3] for r in rows["energy_difference.csv"][1:]] == [f"{d:.4f}" for _, d, _ in d_rows()] and all(len(x) == len(r[0]) for r in rows.values() for x in r), "CSV 의 줄 수와 D 여섯")
    chk({(a, b): [float(x[3]) for x in rows["candidates_before_relaxation.csv"][1:] if (x[0], x[1]) == (a, b)] for a in ("P site", "Li site") for b in ("next to B", "next to P")}
        == {(a, b): [round(e, 4) + 0.0 for e, _ in n["single_point"][(o, s)]] for a, s in (("P site", "B-P"), ("Li site", "B-Li")) for b, o in (("next to B", "O-B"), ("next to P", "O-P"))}, "CSV 의 후보 열둘")
    for job, name in KEPT:
        el, F, C = relaxed(job)
        full_len = sorted(L for i, e in enumerate(el) if e == "B" for _, _, L in around(el, F, C, i))
        got = []
        for ext in ("cif", "vasp", "xyz"):
            e2, F2, C2 = reread(f[f"structures/{name}.{ext}"].decode("ascii"), ext)
            got.append(sorted(e2) == sorted(el) and all(abs(a - b) < 2e-3 for a, b in zip(sorted(L for i, e in enumerate(e2) if e == "B" for _, _, L in around(e2, F2, C2, i)), full_len)))
        chk(got == [True] * 3, f"구조 {name}: CIF · VASP · XYZ 를 다시 읽어 B 둘레의 거리가 같다")
    chk(set(j for j, _ in KEPT) >= {j for j, *_ in PANELS} and [KEPT[0][0], KEPT[1][0]] == [PANELS[0][0], PANELS[2][0]], "자료 묶음의 앞 둘이 D 에 쓴 구조다")
    with tempfile.TemporaryDirectory() as d:
        global RELAX2
        was = RELAX2
        for what, turn_ in (("에너지", lambda t: t["rows_second"][0].update(E_eV=t["rows_second"][0]["E_eV"] - 1.0)), ("압력", lambda t: [x.update(P_GPa=x["P_GPa"] + 0.5) for x in t["rows_second"] + t["rows_stage9_representative"] if x["family"] == "F_P"]),
                            ("판정", lambda t: t.update(case="b")), ("후보 수", lambda t: t["rows_second"].pop())):
            t = json.load(open(was, encoding="utf-8"))
            turn_(t)
            RELAX2 = os.path.join(d, "r.json")
            json.dump(t, open(RELAX2, "w", encoding="utf-8"))
            no(placed, f"산소 위치 계산의 {what} 쪽을 바꾸면 멈춘다")
        RELAX2 = was
        old_out, sys.stdout = sys.stdout, io.StringIO()
        try:
            rc = main(["csv", d])
        finally:
            sys.stdout = old_out
        chk(rc == 0 and sorted(x for x in os.listdir(d) if x.endswith(".csv")) == [f"b2o3_b_site_{x}_2026_12_30.csv" for x in ("boron_surroundings", "candidates_before_relaxation", "energy_difference")]
            and open(os.path.join(d, "b2o3_b_site_energy_difference_2026_12_30.csv"), "rb").read() == f["energy_difference.csv"], "csv 명령이 자료 묶음과 같은 표를 쓴다")
        p = os.path.join(d, os.path.basename(here))
        open(p, "w", encoding="utf-8").write(page)
        old_out, sys.stdout = sys.stdout, io.StringIO()
        try:
            rc = [main(["check", p]), main(["fill", p]), main(["check", p])]
        finally:
            sys.stdout = old_out
        chk(rc == [1, 0, 0] and inside(open(p, encoding="utf-8").read()) == f, "fill 이 자료까지 넣고, check 는 넣기 전에 다르다고 한다")
    print("b2o3_site_figs selftest", "PASS" if not bad else f"FAIL {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refuse as e:
        print(f"⛔ {e}")
        sys.exit(3)
