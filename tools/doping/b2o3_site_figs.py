#!/usr/bin/env python3
"""b2o3_site_figs.py — B 자리 비교 (B₂O₃-LPSCl1.6) 공유 페이지 둘의 그림을 원자료에서 그려 넣는다.

  python3 tools/doping/b2o3_site_figs.py fill  <페이지>     # 표식 사이의 그림을 다시 그려 넣는다
  python3 tools/doping/b2o3_site_figs.py check <페이지>     # 페이지의 그림이 지금 원자료와 같은가 (다르면 종료 1)
    페이지 = docs/collab/b2o3_b_site_easy_2026_12_29.html (쉬운 판) · docs/collab/b2o3_b_site_dft_2026_12_28.html (앞 판)
  python3 tools/doping/b2o3_site_figs.py numbers                                             # 페이지 글에 쓴 값의 출처를 한 번에 찍는다
  python3 tools/doping/b2o3_site_figs.py --selftest

페이지에는 <!-- site_fig:이름 --> … <!-- /site_fig --> 표식을 둔다. 이름은 FIGS 의 열쇠다.
  around_b  이온 이완이 끝난 두 자리의 최저 구조에서 B 둘레만 (relax_dft/<잡>/scf.in 의 셀 · scf.out.gz 의 마지막 좌표)
  gap       두 자리의 에너지 차이 D 와 결과 전에 정한 문턱 (판정 파일)
  oxygen    이완 전 후보 열둘의 에너지 — 산소를 어디에 두었나로 묶는다 (sp_read_v2.json + 기준상 전체 에너지)
  where     (쉬운 판) 붕소가 앉을 수 있는 두 곳 — 손으로 놓은 모식도다. Li 이 늘고 주는 수만 계산한 셀의 화학식에서 센다
  reach     (쉬운 판) 나온 차이의 크기와 결과 전에 그은 선 — gap 과 같은 값의 절댓값
  lean      (쉬운 판) 산소를 둔 곳에 따라 어느 자리가 낮은가 — oxygen 의 묶음 안 최저끼리의 차
그림에 찍히는 값은 손으로 적지 않는다. 그리는 부품 (분자 투영 · 글 · 색 섞기) 은 tools/zn/zn_draw.py 것을 쓰고, 색과 결합 문턱만 이 계의 것이다.

⛔ 이 도구가 못 하는 것
  · 구조 그림은 B 둘레 몇 원자만의 투영이다. Li 와 나머지 셀은 그리지 않는다 · 그림에서 거리를 재지 않는다 (숫자는 numbers 가 낸다).
  · 이완 전 값 (oxygen) 과 이완 뒤 값 (gap) 은 다른 양이다 — 한 그림에 섞지 않는다.
  · 판정하지 않는다. 판정은 db/properties/b2o3_site_dft_stage2_verdict_2026_12_22.json 이다.
"""
import gzip
import html
import json
import math
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "tools", "zn"))
import zn_draw as Z     # noqa: E402  (그리는 부품을 두 벌 만들지 않는다)
S = Z.S

RAW = os.path.join(REPO, "db", "raw", "b2o3_site_dft_stage2_2026_12_22")
VERDICT = os.path.join(REPO, "db", "properties", "b2o3_site_dft_stage2_verdict_2026_12_22.json")
READ = os.path.join(REPO, "db", "properties", "b2o3_site_dft_stage2_read_2026_12_22.json")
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


FIGS = {"around_b": fig_around_b, "gap": fig_gap, "oxygen": fig_oxygen, "where": fig_where, "reach": fig_reach, "lean": fig_lean}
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


def main():
    a = sys.argv[1:]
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
            open(a[1], "w", encoding="utf-8").write(new)
            print(f"그림 {len(names)} 장을 넣었다: {', '.join(names)}")
            return 0
        print(f"그림 {len(names)} 장이 원자료와 {'같다' if new == t else '다르다'}")
        return 0 if new == t else 1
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
    print("b2o3_site_figs selftest", "PASS" if not bad else f"FAIL {len(bad)}")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Refuse as e:
        print(f"⛔ {e}")
        sys.exit(3)
