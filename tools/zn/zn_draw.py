#!/usr/bin/env python3
"""zn_draw.py — 분자 구조 (xyz) 를 그대로 투영하고, 계산 출력에서 읽은 에너지를 점으로 찍어 SVG 로 그린다 (Zn 배터리 N 일차 페이지의 그림).

  python3 tools/zn/zn_draw.py fill  docs/collab/zn_day01_2026_12_23.html   # 표식 사이의 그림을 구조 파일에서 다시 그려 넣는다
  python3 tools/zn/zn_draw.py check docs/collab/zn_day01_2026_12_23.html   # 페이지의 그림이 지금 구조 파일과 같은가 (다르면 종료 1)
  python3 tools/zn/zn_draw.py view  paa3_rr                                # 원자가 가장 덜 겹치는 투영각을 찾아 적는다 (VIEW 표에 옮겨 적는다)
  python3 tools/zn/zn_draw.py --selftest

페이지에는 <!-- zn_draw:이름 --> … <!-- /zn_draw --> 표식을 둔다. 이름은 아래 FIGS 의 열쇠다. 그림마다 구조 파일 이름과 투영각이
여기 한 곳에 적혀 있어서, 구조가 바뀌면 check 가 옛 그림을 잡는다 (손으로 고친 그림도 잡는다).
2 일차부터의 그림 (relaxed · exchange_gate · first_water) 은 올라온 원자료 (RAW · NWC · PYS) 를 읽는다. 그림에 찍히는 우리 값은 손으로 적지 않고
출력에서 셈하고, 문헌 값과 기준 범위만 아래 표 (LIT) 에 적혀 있다.

⛔ 이 도구가 못 하는 것
  · 투영 그림이다 — 앞뒤로 누운 결합은 짧아 보인다. 그림에서 거리 · 각을 재지 않는다 (숫자는 zn_orca.py read 가 낸다).
  · 결합은 거리로만 긋는다 (tools/zn/zn_starts.py 의 문턱 · Zn–O 는 첫 껍질 2.60 Å · I–I 3.30 Å). 이중 결합 · 수소 결합은 안 그린다.
  · 보기 좋은지는 판정하지 않는다 — 렌더해서 사람이 본다.
"""
import html
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_starts as S     # noqa: E402  (xyz 읽기 · 결합 문턱을 두 벌 만들지 않는다)

REPO = os.path.dirname(os.path.dirname(HERE))
STARTS = os.path.join(REPO, "db", "inputs", "zn_binder_cluster_2026_12_23", "starts")
RAW = os.path.join(REPO, "db", "raw", "zn_binder_cluster_2026_12_23", "hit2_1223_190905")       # ORCA 출력 · 이완된 구조
#: 다른 세트의 시작을 그리는 토막 — 봉인한 첫 자세 (starts/cellobiose_me2.xyz) 는 포도당 고리가 의자꼴이 아니라서, 3 단계에서 실제로 돌리는 의자꼴을 그린다 (12-28).
ELSE = {"cellobiose_me2": os.path.join(REPO, "db", "inputs", "zn_step3a_2026_12_28", "starts", "cell__A1.xyz")}
NWC = os.path.join(REPO, "db", "raw", "zn_nwchem_check_2026_12_23", "split.json")               # 같은 구조를 NWChem 으로
PYS = os.path.join(REPO, "db", "raw", "zn_pyscf_check_2026_12_24", "summary.json")              # 같은 구조를 PySCF 로 (Zn 반지름 둘)
EV = 27.211386245988
#: 문헌 값 · 결과 전에 정한 범위 (eV) — 카드 zn_binder_cluster_estimand_2026_12_23.json 의 값 그대로.
LIT = {"exchange": (-0.44, 0.10), "first_gas": (1.14, 0.15), "first_water": (0.00, 0.41)}
INK, MUT, ACC = "#1f2937", "#4b5563", "#0d9488"      # MUT 는 흰 바탕 작은 글씨라 하우스 #6b7280 보다 한 단 진하다
#: 원소 → (색 · 그림 반지름 Å). O · F 는 하우스 팔레트 (F 는 Cl 의 연두) · Zn · I 는 설계 안내 페이지와 같은 색.
ELEM = {"C": ("#4b5563", 0.34), "H": ("#f3f4f6", 0.21), "O": ("#be123c", 0.36), "F": ("#65a30d", 0.34),
        "Zn": ("#64748b", 0.62), "I": ("#7c3aed", 0.70)}
II_CUT = 3.30
#: 구조 → (x · y · z 축 회전, 도) — 아래 stand() 로 세운 뒤에 건다. best_view 가 찾은 값을 렌더로 보고 옮겨 적었다 (그림이 기계마다 같게).
VIEW = {"zn_w6": (25, 18, 0), "zn_w5_ac_mono": (0, -32, 0), "zn_w5_ac_mono2": (-40, -8, 0), "zn_w5_ac_chel": (56, -16, 0),
        "zn_w5_ac_mono_out": (32, -16, 0), "acetate": (-32, -32, 0), "h2o": (0, 0, 0), "paa3_rr": (56, 32, 0),
        "paa3_coo_rr": (-24, 32, 0), "pvdf3": (-24, -8, 0), "cellobiose_me2": (24, -24, 0), "i2": (0, 0, 0), "i3m": (0, 0, 0),
        "zn_w6_r2_smd": (25, 18, 0), "zn_w5_r2_smd": (-64, 0, 0), "zn_w5_pr_mono_b3g_smd": (0, 32, 0)}


class Refuse(Exception):
    pass


# ── 기하 ─────────────────────────────────────────────────────────────────────
def linked(a, b):
    (e1, p1), (e2, p2) = a, b
    pair = {e1, e2}
    d = S.dist(p1, p2)
    if pair == {"Zn", "O"}:
        return d < S.CUT_FIRST
    if e1 == e2 == "I":
        return d < II_CUT
    return S.bonded(e1, p1, e2, p2)


def bonds(atoms):
    return [(i, j) for i in range(len(atoms)) for j in range(i + 1, len(atoms)) if linked(atoms[i], atoms[j])]


def pieces(atoms, bs):
    """결합으로 이어진 덩어리 (원자 번호의 묶음) 목록 — 첫 원자가 앞선 순서."""
    par = list(range(len(atoms)))

    def find(i):
        while par[i] != i:
            i = par[i]
        return i
    for i, j in bs:
        a, b = find(i), find(j)
        par[max(a, b)] = min(a, b)
    out = {}
    for i in range(len(atoms)):
        out.setdefault(find(i), []).append(i)
    return [out[k] for k in sorted(out)]


def load(name, starts=STARTS, want_pieces=1):
    """xyz → 원자. 모르는 원소 · 겹친 원자 · 덩어리 수가 다르면 그리지 않는다. 이완된 구조는 starts 자리에 원자료 폴더를 준다."""
    f = ELSE[name] if starts == STARTS and name in ELSE else os.path.join(starts, name + ".xyz")
    atoms = S.read_xyz(f if os.path.isfile(f) else os.path.join(starts, name, name + "_final.xyz"))
    bad = sorted({e for e, _ in atoms} - set(ELEM))
    if bad:
        raise Refuse(f"{name}: 색이 없는 원소 {bad}")
    for i in range(len(atoms)):
        for j in range(i):
            if S.dist(atoms[i][1], atoms[j][1]) < 0.75:
                raise Refuse(f"{name}: 원자 {j} 와 {i} 가 겹쳤다")
    n = len(pieces(atoms, bonds(atoms)))
    if n != want_pieces:
        raise Refuse(f"{name}: 이어진 덩어리가 {want_pieces} 이어야 하는데 {n}")
    return atoms


def principal(P):
    """주축 셋 (긴 쪽부터) — 야코비 회전. 부호는 성분 절댓값이 가장 큰 쪽을 + 로 고정한다 (늘 같은 그림)."""
    A = [[sum(p[a] * p[b] for p in P) for b in range(3)] for a in range(3)]
    V = [[float(a == b) for b in range(3)] for a in range(3)]
    for _ in range(60):
        p, q = max(((0, 1), (0, 2), (1, 2)), key=lambda t: abs(A[t[0]][t[1]]))
        if abs(A[p][q]) < 1e-10:
            break
        t = 0.5 * math.atan2(2 * A[p][q], A[q][q] - A[p][p])
        c, s = math.cos(t), math.sin(t)
        for M in (A, V):
            for k in range(3):
                x, y = M[k][p], M[k][q]
                M[k][p], M[k][q] = c * x - s * y, s * x + c * y
        for k in range(3):
            x, y = A[p][k], A[q][k]
            A[p][k], A[q][k] = c * x - s * y, s * x + c * y
    ax = []
    for i in sorted(range(3), key=lambda i: -A[i][i]):
        v = [V[k][i] for k in range(3)]
        m = max(v, key=abs)
        ax.append(v if m > 0 else [-x for x in v])
    x, y = ax[0], ax[1]
    return [x, y, S.cross(x, y)]


def turn(p, deg):
    for axis, d in zip(([1, 0, 0], [0, 1, 0], [0, 0, 1]), deg):
        if d:
            p = S.rot(axis, math.radians(d), p)
    return p


def stand(atoms):
    """돌리기 앞의 자세. Zn 착물 = Zn 에서 카복실 C 쪽을 오른쪽 · 카복실기 면을 화면에 (안 붙은 O 가 위) · 물만 두른 Zn = 만든 축 그대로 ·
    나머지 = 긴 주축을 가로로."""
    w = [0.4 if e == "H" else 1.0 for e, _ in atoms]
    c = [sum(wi * p[k] for wi, (_, p) in zip(w, atoms)) / sum(w) for k in range(3)]
    Q = [S.sub(p, c) for _, p in atoms]
    zn = next((p for e, p in atoms if e == "Zn"), None)
    acid = carboxyl(atoms)
    if zn is not None and acid:
        k, o1, o2 = acid                                                       # o1 = Zn 에 가까운 쪽
        E1 = S.unit(S.sub(atoms[k][1], zn))
        v = S.sub(atoms[o2][1], atoms[o1][1])
        E2 = S.unit(S.sub(v, S.mul(E1, S.dot(v, E1))))
        E = [E1, E2, S.cross(E1, E2)]
    elif zn is not None:
        E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    else:
        E = principal([S.mul(q, wi ** 0.5) for wi, q in zip(w, Q)])
    return [(e, [S.dot(q, ax) for ax in E]) for (e, _), q in zip(atoms, Q)]


def carboxyl(atoms):
    """(C · 가까운 O · 먼 O) — Zn 이 있으면 Zn 까지의 거리로 가르고, 카복실기가 없으면 None. 여럿이면 (사슬 2 · 3) Zn 에 가장 가까운 것."""
    zn, hit = next((p for e, p in atoms if e == "Zn"), None), []
    for k, (e, p) in enumerate(atoms):
        if e == "C" and zn is not None:
            o = sorted((i for i, (f, q) in enumerate(atoms) if f == "O" and S.bonded("O", q, "C", p)), key=lambda i: S.dist(atoms[i][1], zn))
            if len(o) == 2:
                hit.append((S.dist(atoms[o[0]][1], zn), (k, *o)))
    return min(hit)[1] if hit else None


def place(atoms, view):
    """세운 자세를 view 만큼 돌린 좌표 (x 오른쪽 · y 위 · z 보는 사람 쪽)."""
    return [(e, turn(p, view)) for e, p in stand(atoms)]


def crowd(P):
    """화면에서 겹친 정도 (작을수록 좋다) — 무거운 원자끼리의 겹침이 크고 H 가 낀 겹침은 가볍다. O · F 가 앞 · 위에 오면 아주 조금 낫다."""
    v = 0.0
    for i in range(len(P)):
        e1, a = P[i]
        for j in range(i):
            e2, b = P[j]
            gap = 1.12 * (ELEM[e1][1] + ELEM[e2][1]) - math.hypot(a[0] - b[0], a[1] - b[1])
            if gap > 0:
                v += gap * gap * (0.12 if "H" in (e1, e2) else 1.0)
        if e1 in ("O", "F"):
            v -= 0.002 * (a[2] + a[1])
    return v


def best_view(atoms, rx=range(-80, 81, 8), ry=range(-32, 33, 8)):
    """→ (rx, ry, 0) — 긴 축을 가로로 둔 채 가장 덜 겹치는 각."""
    P = stand(atoms)
    return min(((round(crowd([(e, turn(p, (x, y, 0))) for e, p in P]), 5), abs(x) + abs(y), x, y) for x in rx for y in ry))[2:] + (0,)


# ── 그리기 ───────────────────────────────────────────────────────────────────
def mix(c, d, t):
    a, b = [[int(x[i:i + 2], 16) for i in (1, 3, 5)] for x in (c, d)]
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(a, b))


def n1(x):
    s = f"{x:.1f}"
    return "0" if s in ("-0.0", "0.0") else s.rstrip("0").rstrip(".") if "." in s else s


def molecule(P, s, cx, cy, ring=None):
    """돌려 놓은 원자 P → SVG 조각. 멀리 있는 것부터 그리고 뒤쪽은 옅게 한다. ring = 점선 동그라미로 묶을 원자 번호."""
    z = [p[2] for _, p in P]
    lo, span = min(z), max(max(z) - min(z), 1e-6)
    flat = span < 0.6

    def tint(e, zz):
        return ELEM[e][0] if flat else mix(ELEM[e][0], "#ffffff", 0.34 * (1 - (zz - lo) / span))

    def xy(p):
        return cx + s * p[0], cy - s * p[1]
    items = []
    for i, j in bonds(P):
        (e1, a), (e2, b) = P[i], P[j]
        u = S.unit(S.sub(b, a))
        a2 = S.add(a, S.mul(u, 0.82 * ELEM[e1][1]))
        b2 = S.sub(b, S.mul(u, 0.82 * ELEM[e2][1]))
        m = S.mul(S.add(a2, b2), 0.5)
        (x1, y1), (x2, y2), (xm, ym) = xy(a2), xy(b2), xy(m)
        dative = "Zn" in (e1, e2)
        wd = s * (0.10 if dative else 0.17)
        ln = []
        (xa, ya), (xb, yb) = xy(a), xy(b)                                      # 흰 테두리는 두 원자의 동그라미 밖에만 (원자를 파먹지 않게)
        L = math.hypot(xb - xa, yb - ya)
        t1, t2 = (s * ELEM[e1][1] + 1) / max(L, 1e-9), 1 - (s * ELEM[e2][1] + 1) / max(L, 1e-9)
        if t2 - t1 > 0.05:
            q = [n1(v) for v in (xa + t1 * (xb - xa), ya + t1 * (yb - ya), xa + t2 * (xb - xa), ya + t2 * (yb - ya))]
            ln.append(f'<path d="M{q[0]} {q[1]}L{q[2]} {q[3]}" stroke="#fff" stroke-width="{n1(wd + 2.4)}"/>')
        if dative or e1 == e2:                                                 # 한 색이면 한 줄로 (반씩 그으면 가운데 틈이 보인다)
            ln.append(f'<path d="M{n1(x1)} {n1(y1)}L{n1(x2)} {n1(y2)}" stroke="{tint("Zn" if dative else e1, m[2])}" stroke-width="{n1(wd)}"/>')
        else:
            for (e, q, xs, ys, over) in ((e1, a, x1, y1, 0.06), (e2, b, x2, y2, 0)):
                col = tint(e, q[2]) if e != "H" else mix("#9ca3af", "#ffffff", 0 if flat else 0.3 * (1 - (q[2] - lo) / span))
                ln.append(f'<path d="M{n1(xs)} {n1(ys)}L{n1(xm + over * (xm - xs))} {n1(ym + over * (ym - ys))}" stroke="{col}" stroke-width="{n1(wd)}"/>')
        items.append(((a[2] + b[2]) / 2 - 0.01, "".join(ln)))
    for e, p in P:
        x, y = xy(p)
        r = s * ELEM[e][1]
        col = tint(e, p[2])
        edge = "#9ca3af" if e == "H" else mix(col, "#000000", 0.28)
        g = f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(r)}" fill="{col}" stroke="{edge}" stroke-width="{0.9 if e == "H" else 1}"/>'
        if e != "H":
            g += f'<circle cx="{n1(x - 0.3 * r)}" cy="{n1(y - 0.34 * r)}" r="{n1(0.3 * r)}" fill="#fff" opacity=".38"/>'
        items.append((p[2], g))
    items.sort(key=lambda t: t[0])
    out = '<g stroke-linecap="butt" fill="none">' + "".join(t for _, t in items) + "</g>"
    if ring:
        X = [xy(P[i][1]) for i in ring]
        gx, gy = sum(x for x, _ in X) / len(X), sum(y for _, y in X) / len(X)
        rr = max(math.hypot(x - gx, y - gy) + s * ELEM[P[i][0]][1] for (x, y), i in zip(X, ring)) + 4
        out += f'<circle cx="{n1(gx)}" cy="{n1(gy)}" r="{n1(rr)}" fill="none" stroke="{ACC}" stroke-width="1.8" stroke-dasharray="4 3.4"/>'
    return out


def extent(P):
    """그림이 차지하는 폭 (x 최소 · 최대 · y 최소 · 최대 · Å) — 원자 반지름까지."""
    x = [(p[0] - ELEM[e][1], p[0] + ELEM[e][1], p[1] - ELEM[e][1], p[1] + ELEM[e][1]) for e, p in P]
    return min(t[0] for t in x), max(t[1] for t in x), min(t[2] for t in x), max(t[3] for t in x)


def svg(w, h, label, body, extra=""):
    return (f'<svg viewBox="0 0 {n1(w)} {n1(h)}" role="img" aria-label="{html.escape(label, quote=True)}"{extra} '
            f'font-family="Arial, Helvetica, sans-serif">{body}</svg>')


def text(x, y, t, size=13, col=INK, bold=False, anchor="middle"):
    return (f'<text x="{n1(x)}" y="{n1(y)}" text-anchor="{anchor}" font-size="{size}"'
            f'{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""} fill="{col}">{html.escape(t)}</text>')


def centered(P, s, x, y, ring=None):
    """그림 폭의 가운데가 (x, y) 에 오게."""
    a, b, c, d = extent(P)
    return molecule(P, s, x - s * (a + b) / 2, y + s * (c + d) / 2, ring)


def water_of(P, pick):
    """Zn 에 붙은 물 가운데 하나의 원자 번호 (O · H · H) — pick(원자들) 이 고른 O."""
    zn = next(p for e, p in P if e == "Zn")
    C = [p for e, p in P if e == "C"]
    Os = [i for i, (e, p) in enumerate(P) if e == "O" and S.dist(p, zn) < S.CUT_FIRST and not any(S.bonded("O", p, "C", c) for c in C)]
    o = pick([(i, P[i][1]) for i in Os])
    return [o] + [j for j, (e, p) in enumerate(P) if e == "H" and S.dist(p, P[o][1]) < 1.25]


# ── 그림 셋 (페이지의 표식 이름) ──────────────────────────────────────────────
CARDS = [("zn_w6", "Zn²⁺ with six waters", "[Zn(H₂O)₆]²⁺"),
         ("paa3_rr", "PAA, –COOH form", "C₁₀H₁₆O₆"),
         ("paa3_coo_rr", "PAA, –COO⁻ form", "C₁₀H₁₅O₆⁻"),
         ("pvdf3", "PVDF", "C₇H₁₀F₆"),
         ("cellobiose_me2", "Cellulose, –OH only", "C₁₄H₂₆O₁₁"),
         (("i2", "i3m"), "Iodine species", "I₂ and I₃⁻")]


def fig_molecules(starts=STARTS):
    """여섯 칸 — 모두 같은 눈금 (한 칸의 viewBox 와 Å 당 픽셀이 같다). 글자는 그림 밖 HTML 이라 폰에서도 안 작아진다."""
    W, H, s = 300, 160, 20.6
    out = []
    for names, title, formula in CARDS:
        group = names if isinstance(names, tuple) else (names,)
        body = ""
        for k, nm in enumerate(group):
            P = place(load(nm, starts), VIEW[nm])
            a, b, c, d = extent(P)
            if s * (b - a) > W - 8 or s * (d - c) > H - 8:
                raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (d - c):.0f} px)")
            body += centered(P, s, W / 2, H / 2 if len(group) == 1 else H * (0.29 + 0.42 * k), coo_minus(P) if nm == "paa3_coo_rr" else None)
        out.append(f'<div class="mol">{svg(W, H, title + ", " + formula, body)}'
                   f'<p class="mol-name">{html.escape(title)}</p><p class="mol-sub">{html.escape(formula)}</p></div>')
    return '<div class="mol-grid">\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "F", "I", "H"])


def coo_minus(P):
    """수소가 없는 카복실기의 원자 (C · O · O) — 하나가 아니면 그리지 않는다."""
    hit = []
    for k, (e, p) in enumerate(P):
        o = [i for i, (f, q) in enumerate(P) if e == "C" and f == "O" and S.bonded("O", q, "C", p)]
        if len(o) == 2 and not any(f == "H" and S.dist(q, P[i][1]) < 1.25 for i in o for f, q in P):
            hit.append([k] + o)
    if len(hit) != 1:
        raise Refuse(f"수소 없는 카복실기가 {len(hit)} 개다 (하나여야 한다)")
    return hit[0]


def legend(els):
    names = {"Zn": "Zn", "O": "O", "C": "C", "F": "F", "I": "I", "H": "H"}
    dots = "".join(f'<span class="dot"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.4" fill="{ELEM[e][0]}" '
                   f'stroke="{"#9ca3af" if e == "H" else mix(ELEM[e][0], "#000000", 0.28)}"/></svg>{names[e]}</span>' for e in els)
    return f'<p class="mol-legend">{dots}</p>'


def fig_exchange(starts=STARTS):
    """물 하나가 작용기로 바뀌는 식 — 왼쪽 · 오른쪽 두 판. 점선 동그라미 = 나가는 물 · 들어온 카복실기."""
    s = 23.0
    W, H, y = 330, 196, 86
    w6 = place(load("zn_w6", starts), VIEW["zn_w6"])
    ac = place(load("acetate", starts), VIEW["acetate"])
    cx = place(load("zn_w5_ac_mono", starts), VIEW["zn_w5_ac_mono"])
    wa = place(load("h2o", starts), VIEW["h2o"])
    out_w = water_of(w6, lambda c: max(c, key=lambda t: t[1][0])[0])          # 가장 오른쪽 물
    zn = next(p for e, p in cx if e == "Zn")
    lig = [i for i, (e, p) in enumerate(cx) if e == "C"]
    lig += [i for i, (e, p) in enumerate(cx) if e == "O" and any(S.bonded("O", p, "C", cx[j][1]) for j in lig)]
    if S.shell(load("zn_w5_ac_mono", starts))["carboxyl_o"] != 1 or not zn:
        raise Refuse("zn_w5_ac_mono: 카복실 산소가 하나 붙은 꼴이 아니다")
    left = (centered(w6, s, 88, y, out_w) + text(180, y + 6, "+", 20, MUT) + centered(ac, s, 252, y)
            + text(88, H - 22, "Zn²⁺ with six waters", 13.5) + text(252, H - 22, "binder group", 13.5)
            + text(252, H - 5, "(acetate shown)", 12, MUT))
    arrow = f'<path d="M4 {y}H34" stroke="{MUT}" stroke-width="2.4" fill="none"/><path d="M34 {y - 6}l10 6l-10 6z" fill="{MUT}"/>'
    right = (arrow + centered(cx, s, 146, y, [i for i in lig if cx[i][0] != "C"] + [i for i in lig if cx[i][0] == "C"][:1])
             + text(249, y + 6, "+", 20, MUT) + centered(wa, s, 290, y, [0, 1, 2])
             + text(146, H - 22, "group bound, five waters left", 13.5) + text(290, H - 22, "one water", 13.5) + text(290, H - 5, "released", 12, MUT))
    a = svg(W, H, "Before: Zn2+ with six water molecules, and a separate carboxylate", left)
    b = svg(W, H, "After: the carboxylate has taken the place of one water molecule, which is released", right)
    return f'<div class="fig-panels">\n{a}\n{b}\n</div>'


MODES = [("zn_w5_ac_mono", "One oxygen bound", "five waters", (6, 1)), ("zn_w5_ac_mono2", "One oxygen bound", "five waters, other pose", (6, 1)),
         ("zn_w5_ac_chel", "Both oxygens bound", "one water pushed out", (6, 2)), ("zn_w5_ac_mono_out", "One oxygen bound", "one water pushed out", (5, 1))]


def fig_modes(starts=STARTS):
    """아세트산 이온의 시작 꼴 넷 (1 단계). 둘째 껍질로 나간 물은 결합 선 없이 떨어져 있다."""
    W, H, s = 250, 168, 22.0
    out = []
    for nm, title, sub, (cn, nc) in MODES:
        raw = load(nm, starts, want_pieces=1 if (cn, nc) == (6, 1) else 2)
        sh = S.shell(raw)
        if (sh["cn"], sh["carboxyl_o"]) != (cn, nc):
            raise Refuse(f"{nm}: 붙은 산소 {sh['cn']} · 카복실 {sh['carboxyl_o']} — 이름표 ({cn}, {nc}) 와 다르다")
        P = place(raw, VIEW[nm])
        a, b, c, d = extent(P)
        if s * (b - a) > W - 6 or s * (d - c) > H - 6:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (d - c):.0f} px)")
        out.append(f'<div class="mol">{svg(W, H, title + ", " + sub, centered(P, s, W / 2, H / 2))}'
                   f'<p class="mol-name">{html.escape(title)}</p><p class="mol-sub">{html.escape(sub)}</p></div>')
    return '<div class="mol-grid four">\n' + "\n".join(out) + "\n</div>"


# ── 2 일차: 이완된 구조와 에너지 점 그림 ──────────────────────────────────────
def orca_energy(name, raw=RAW):
    """정상으로 끝난 ORCA 출력의 마지막 총에너지 (Eh). 안 끝난 출력은 읽지 않는다."""
    t = open(os.path.join(raw, name, name + ".out"), encoding="utf-8", errors="replace").read()
    e = re.findall(r"^FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)\s*$", t, re.M)
    if "****ORCA TERMINATED NORMALLY****" not in t or not e:
        raise Refuse(f"{name}: 정상으로 끝난 출력이 아니다")
    return float(e[-1])


def exchange_ev(raw=RAW):
    """[Zn(H₂O)₆]²⁺ + 프로판산 이온 → [Zn(H₂O)₅(프로판산)]⁺ + H₂O 의 ΔE (eV · B3LYP/def2-TZVPP · SMD)."""
    a, b, c, d = (orca_energy(n + "_b3g_smd", raw) for n in ("zn_w5_pr_mono", "h2o", "zn_w6", "propionate"))
    return EV * (a + b - c - d)


def first_water_ev(env, raw=RAW):
    """[Zn(H₂O)₆]²⁺ → [Zn(H₂O)₅]²⁺ + H₂O 의 ΔE (eV · r2SCAN-3c · env = gas · smd · cpcm)."""
    a, b, c = (orca_energy(f"{n}_r2_{env}", raw) for n in ("zn_w5", "h2o", "zn_w6"))
    return EV * (a + b - c)


def signed(v):
    return ("+" if round(v, 2) > 0 else "−" if round(v, 2) < 0 else "") + f"{abs(v):.2f}"


RELAXED = [("zn_w6_r2_smd", "Six waters", (6, 0)), ("zn_w5_r2_smd", "One water removed", (5, 0)),
           ("zn_w5_pr_mono_b3g_smd", "One water replaced", (6, 1))]


def fig_relaxed(starts=STARTS, raw=RAW):
    """물속에서 이완된 구조 셋 — 이름표의 Zn–O 거리는 그 구조에서 잰 값이다."""
    W, H, s = 300, 176, 25.0
    out = []
    for nm, title, (cn, nc) in RELAXED:
        at = load(nm, raw)
        sh = S.shell(at)
        if (sh["cn"], sh["carboxyl_o"]) != (cn, nc):
            raise Refuse(f"{nm}: 붙은 산소 {sh['cn']} · 카복실 {sh['carboxyl_o']} — 이름표 ({cn}, {nc}) 와 다르다")
        zn = next(p for e, p in at if e == "Zn")
        C = [p for e, p in at if e == "C"]
        near = [(S.dist(p, zn), any(S.bonded("O", p, "C", c) for c in C)) for e, p in at if e == "O" and S.dist(p, zn) < S.CUT_FIRST]
        wat = sorted(d for d, acid in near if not acid)
        sub = [("Zn–O(water)", f"{wat[0]:.2f}–{wat[-1]:.2f} Å")] + [("Zn–O(propionate)", f"{d:.2f} Å") for d, acid in near if acid]
        P = place(at, VIEW[nm])
        a, b, c, d = extent(P)
        if s * (b - a) > W - 8 or s * (d - c) > H - 8:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (d - c):.0f} px)")
        out.append(f'<div class="mol">{svg(W, H, title + ", " + ", ".join(" ".join(t) for t in sub), centered(P, s, W / 2, H / 2))}'
                   f'<p class="mol-name">{html.escape(title)}</p>' + "".join(f'<p class="mol-sub">{k} <span class="nb">{v}</span></p>' for k, v in sub) + "</div>")
    return '<div class="mol-grid three">\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"])


GROWN = [("zn_paa1_m", "One unit"), ("zn_paa2r_m", "Two units"), ("zn_paa3rr_m", "Three units")]
KEPT = os.path.join(REPO, "db", "structures")            # 고른 구조 (zn_chain.py keep) 가 놓이는 곳 — zn_step2_relaxed_<날짜>


def fig_grown(starts=STARTS, where=KEPT):
    """PAA 를 1 · 2 · 3 단위로 늘린 –COO⁻ 토막이 Zn²⁺ 에 붙은 구조 (물속에서 이완 · 종마다 자유 에너지가 가장 낮은 것). 모두 같은 눈금."""
    d = sorted(n for n in os.listdir(where) if n.startswith("zn_step2_relaxed_"))
    if not d:
        raise Refuse("고른 구조가 아직 없다 (db/structures/zn_step2_relaxed_*)")
    W, H, s, out = 300, 232, 23.0, []
    for nm, title in GROWN:
        at = load(nm, os.path.join(where, d[-1]))
        sh = S.shell(at)
        if (sh["cn"], sh["carboxyl_o"]) != (6, 1):
            raise Refuse(f"{nm}: 붙은 산소 {sh['cn']} · 카복실 {sh['carboxyl_o']} — 물 다섯과 카복실 산소 하나가 아니다")
        zn = next(p for e, p in at if e == "Zn")
        k, o1, _ = carboxyl(at)
        P = place(at, VIEW.get(nm) or best_view(at))
        a, b, c, e = extent(P)
        if s * (b - a) > W - 8 or s * (e - c) > H - 8:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (e - c):.0f} px)")
        sub = f"{S.dist(at[o1][1], zn):.2f} Å"
        out.append(f'<div class="mol">{svg(W, H, f"{title} of PAA on zinc with five waters, Zn–O(carboxylate) {sub}", centered(P, s, W / 2, H / 2))}'
                   f'<p class="mol-name">{title}</p><p class="mol-sub">Zn–O(–COO⁻) <span class="nb">{sub}</span></p></div>')
    return '<div class="mol-grid three">\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"])


GRID, BAND, REF = "#e5e7eb", "#e6f4f1", "#6b7280"        # 눈금 줄 · 맞다고 보는 범위 · 문헌 점


def dots(rows, lo, hi, ticks, title, label, band=None, col=128, key=()):
    """가로 점 그림 — 왼쪽 칸 (col px) 에 줄 이름 두 줄, 오른쪽에 표식. rows = (굵은 이름, 곁말, 표식 목록).
    표식 = ("our" | "ref" | "was", 값, 글, "left" | "right"[, 점 밑의 작은 글]) 점 ("was" 는 앞 값 — 빈 고리라 새 점과 겹쳐도 보인다) · ("range", 낮은 값, 높은 값, 글) 막대 · ("ok", 낮은 값, 높은 값) 그 줄에만 거는 맞다고 보는 범위 ·
    ("link", 값, 값) 잇는 줄. band = (낮은 값, 높은 값, 글) 는 모든 줄에 거는 맞다고 보는 범위. key = ("our" | "ref" | "was", 글) 의 목록이면 맨 위에 점 색의 이름표를 둔다."""
    W, L, R, top, step = 400, col, 390, (26 if band else 8) + (20 if key else 0), 42
    y1 = top + step * len(rows) + 2
    H = y1 + 40

    def x(v):
        if not lo <= v <= hi:
            raise Refuse(f"{v:.3f} 이 축 [{lo}, {hi}] 밖이다")
        return L + (v - lo) * (R - L) / (hi - lo)

    def zone(a, b, ya, yb):
        return (f'<rect x="{n1(x(a))}" y="{n1(ya)}" width="{n1(x(b) - x(a))}" height="{n1(yb - ya)}" fill="{BAND}"/>'
                f'<path d="M{n1(x(a))} {n1(ya)}V{n1(yb)}M{n1(x(b))} {n1(ya)}V{n1(yb)}" stroke="{ACC}" stroke-width="1.5" stroke-dasharray="4 3.4" fill="none"/>')
    look = lambda kind, r: f'r="{r + 2}" fill="none" stroke="{REF}" stroke-width="2"' if kind == "was" else f'r="{r}" fill="{ACC if kind == "our" else REF}"'
    g = [f'<circle cx="{n1(L + 6 + 132 * k)}" cy="10" {look(kind, 5 - 2 * (kind == "was"))}/>' + text(L + 16 + 132 * k, 14, t, 11.5, INK, anchor="start") for k, (kind, t) in enumerate(key)]
    if band:
        g.append(zone(band[0], band[1], top, y1) + text((x(band[0]) + x(band[1])) / 2, top - 8, band[2], 11.5, MUT))
    g += [f'<path d="M{n1(x(t))} {top}V{y1}" stroke="{GRID}" stroke-width="1"/>' for t in ticks]
    g.append(f'<path d="M{L} {y1}H{R}" stroke="{REF}" stroke-width="1"/>')
    g += [f'<path d="M{n1(x(t))} {y1}v4" stroke="{REF}" stroke-width="1"/>' + text(min(x(t), W - 2 - 3.2 * len(f"{t:g}")), y1 + 16, ("−" if t < 0 else "") + f"{abs(t):g}", 11.5, MUT) for t in ticks]
    g.append(text((L + R) / 2, H - 5, title, 12, INK))
    for k, (name, sub, marks) in enumerate(rows):
        ym = top + step * (k + 0.5) + 1
        g.append(text(2, ym - 1.5 if sub else ym + 4.5, name, 12.5, INK, True, "start") + (text(2, ym + 13, sub, 11.5, MUT, anchor="start") if sub else ""))
        for m in marks:
            tip = f"<title>{html.escape(name + (', ' + sub if sub else ''))}: "
            if m[0] == "ok":
                g.append(zone(m[1], m[2], ym - 13, ym + 13))
            elif m[0] == "link":
                g.append(f'<path d="M{n1(x(m[1]))} {n1(ym)}H{n1(x(m[2]))}" stroke="{ACC}" stroke-width="2" opacity=".5"/>')
            elif m[0] == "range":
                g.append(f'<g>{tip}{signed(m[1])} to {signed(m[2])} eV</title><rect x="{n1(x(m[1]))}" y="{n1(ym - 4)}" width="{n1(x(m[2]) - x(m[1]))}" height="8" rx="4" fill="{REF}" opacity=".6"/></g>'
                         + text(x(m[2]) + 7, ym + 4.5, m[3], 12.5, INK, True, "start"))
            else:
                kind, v, t, side, *under = m
                g.append(f'<g>{tip}{signed(v)} eV</title><circle cx="{n1(x(v))}" cy="{n1(ym)}" {look(kind, 6)}{'' if kind == "was" else ' stroke="#fff" stroke-width="2"'}/></g>'
                         + text(x(v) + (11 if side == "right" else -11), ym + 4.5, t, 12.5, INK, True, "start" if side == "right" else "end")
                         + "".join(text(x(v) + (-6 if side == "right" else 6), ym + 19, u, 11, MUT, anchor="start" if side == "right" else "end") for u in under))
    return f'<div class="chart">{svg(W, H, label, "".join(g))}</div>'


def fig_exchange_gate(starts=STARTS, raw=RAW, nwc=NWC):
    """프로판산 이온의 교환 에너지 — 문헌 · 같은 프로그램으로 다시 셈한 값 · 우리 값, 그리고 결과 전에 정한 범위."""
    import json
    c, w = LIT["exchange"]
    ours, nw = exchange_ev(raw), json.load(open(nwc, encoding="utf-8"))["dE_eV"]["NWChem"]["total"]
    rows = [("Published value", "NWChem", [("ref", c, signed(c), "right")]),
            ("Our structures", "NWChem", [("ref", nw, signed(nw), "right")]),
            ("Our calculation", "ORCA", [("our", ours, signed(ours), "left")])]
    return dots(rows, -0.70, -0.28, (-0.7, -0.6, -0.5, -0.4, -0.3), "Exchange energy (eV)",
                f"Exchange energy of propionate with one water on zinc: published {signed(c)} eV, our structures in NWChem {signed(nw)} eV, our calculation in ORCA {signed(ours)} eV. "
                f"The accepted range fixed before the calculation is {signed(c - w)} to {signed(c + w)} eV.",
                (c - w, c + w, "accepted range, fixed beforehand"))


def fig_first_water(starts=STARTS, raw=RAW, pys=PYS):
    """첫 물을 떼는 에너지 — 용매를 뺀 값과, 물속에서 Zn 반지름 하나만 바꾼 두 값, 문헌의 폭. 2.10 Å 의 값은 ORCA 것 (PySCF 도 0.01 eV 안에서 같아야 그린다)."""
    import json
    S1 = next(v for k, v in json.load(open(pys, encoding="utf-8")).items() if k.startswith("첫_물_떼기"))
    gas, big, small = first_water_ev("gas", raw), first_water_ev("smd", raw), S1["smd_rZn_1.39"]["PySCF"]
    for env, o in (("gas", gas), ("smd_rZn_2.10", big)):
        if abs(S1[env]["PySCF"] - o) > 0.01:
            raise Refuse(f"첫 물 떼기 ({env}): 두 프로그램이 {S1[env]['PySCF'] - o:+.3f} eV 다르다 — 반지름만 바꾼 그림이라고 말할 수 없다")
    c, w = LIT["first_gas"]
    a, b = LIT["first_water"]
    rows = [("Without solvent", "gas phase", [("ok", c - w, c + w), ("our", gas, signed(gas), "left")]),
            ("In water", "continuum model", [("link", small, big), ("our", big, signed(big), "right", "Zn 2.10 Å"), ("our", small, signed(small), "left", "Zn 1.39 Å")]),
            ("Published, in water", "four solvent models", [("range", a, b, f"{a:.2f} to {signed(b)}")])]
    return dots(rows, -0.05, 1.4, (0, 0.5, 1.0), "Energy to remove the first water (eV)",
                f"Energy to remove the first water from zinc: {signed(gas)} eV without solvent (accepted range {signed(c - w)} to {signed(c + w)}); in the water model {signed(big)} eV "
                f"with a zinc radius of 2.10 Å and {signed(small)} eV with 1.39 Å; published values in water run from {a:.2f} to {signed(b)} eV.", col=126)


CHAINS = os.path.join(REPO, "db", "properties")         # 사슬 길이의 판독 (zn_chain.py read --json) 이 놓이는 곳


def fig_chain(starts=STARTS, where=CHAINS):
    """PAA 사슬을 1 → 2 → 3 단위로 늘릴 때 다섯 값이 얼마나 움직이나, 그리고 결과 전에 정한 문턱. 판독에 적힌 2 → 3 의 변화와 여기서 셈한 것이 다르면 그리지 않는다."""
    import json
    import zn_chain as C
    f = sorted(n for n in os.listdir(where) if n.startswith("zn_step2_chain_reading_"))
    if not f:
        raise Refuse("사슬 길이의 판독이 아직 없다 (db/properties/zn_step2_chain_reading_*.json)")
    d = json.load(open(os.path.join(where, f[-1]), encoding="utf-8"))
    T, A, B = d["표_eV"], C.STATE["h"], C.STATE["m"]

    def moved(n):
        g, i = ([T[f"사슬 {k} {s}"][c] for k in (n, n + 1) for s in (A, B)] for c in ("교환_ΔG", "I3_결합_E"))
        ex = [g[2] - g[0], g[3] - g[1]]
        return ex + [ex[1] - ex[0]] + [None if None in (i[k], i[k + 2]) else i[k + 2] - i[k] for k in (0, 1)]
    a, b, said = moved(1), moved(2), list(d["변화_2→3_eV"].values())
    if len(said) != 5 or any((y is None) != isinstance(x, str) or y is not None and abs(x - y) > 1e-9 for x, y in zip(said, b)):
        raise Refuse("판독에 적힌 사슬 2 → 3 의 변화가 표의 값에서 셈한 것과 다르다")
    v = [x for x in a + b if x is not None] + [-C.LIMIT, C.LIMIT]
    st = next(s for s in (0.05, 0.1, 0.2, 0.5, 1.0, 2.0) if (max(v) - min(v)) / s <= 5)
    lo, hi = st * math.floor(min(v) / st - 0.3), st * math.ceil(max(v) / st + 0.3)
    num = lambda x: f"{x:+.3f}".replace("-", "−") if abs(x) >= 5e-4 else "0.000"
    rows = []
    for k, (name, sub) in enumerate([("Water exchange", A), ("Water exchange", B), ("Gap of the two", f"{B} minus {A}"), ("I₃⁻ binding", A), ("I₃⁻ binding", B)]):
        side = "right" if a[k] is None or b[k] is None or b[k] >= a[k] else "left"
        if b[k] is not None and (b[k] - lo) / (hi - lo) > 0.78 - 0.56 * (side == "left") and side == "right" or b[k] is not None and side == "left" and (b[k] - lo) / (hi - lo) < 0.22:
            side = "left" if side == "right" else "right"
        rows.append((name, sub + ("" if b[k] is not None else ", not bound" if "둘 다" in said[k] else ", one length only"),
                     ([("was", a[k], "", side)] if a[k] is not None else []) + ([("our", b[k], num(b[k]), side)] if b[k] is not None else [])))
    return dots(rows, lo, hi, [round(lo + st * i, 2) for i in range(round((hi - lo) / st) + 1)], "Change when the PAA chain grows (eV)",
                "Change of five energies when the PAA chain grows from 2 to 3 units: " + "; ".join(f"{r[0]} {r[1]} {num(y) + ' eV' if y is not None else ''}".strip() for r, y in zip(rows, b))
                + f". The threshold fixed before the calculation is ±{C.LIMIT:g} eV.", (-C.LIMIT, C.LIMIT, f"threshold ±{C.LIMIT:g} eV, fixed beforehand"), key=[("was", "1 to 2 units"), ("our", "2 to 3 units")])


FIGS = {"molecules": fig_molecules, "exchange": fig_exchange, "modes": fig_modes, "relaxed": fig_relaxed, "exchange_gate": fig_exchange_gate,
        "first_water": fig_first_water, "chain": fig_chain, "grown": fig_grown}
MARK = re.compile(r"(<!-- zn_draw:([a-z_]+) -->\n?)(.*?)(\n?<!-- /zn_draw -->)", re.S)


def refill(t, starts=STARTS):
    """→ (새 글, 그림 이름 목록). 표식이 없거나 모르는 이름이면 멈춘다."""
    names = [m.group(2) for m in MARK.finditer(t)]
    if t.count("<!-- zn_draw:") != len(names) or not names:
        raise Refuse(f"그림 표식이 짝이 안 맞는다 (여는 표식 {t.count('<!-- zn_draw:')} · 읽은 짝 {len(names)})")
    bad = [n for n in names if n not in FIGS]
    if bad:
        raise Refuse(f"모르는 그림 이름 {bad} (아는 것: {sorted(FIGS)})")
    return MARK.sub(lambda m: f"<!-- zn_draw:{m.group(2)} -->\n{FIGS[m.group(2)](starts)}\n<!-- /zn_draw -->", t), names


# ── 시험 ─────────────────────────────────────────────────────────────────────
def selftest():
    n = [0, 0]

    def ok(c, m):
        n[0 if c else 1] += 1
        print(("  ✓ " if c else "  ⛔ ") + m)

    def refused(f, word):
        try:
            f()
        except Refuse as e:
            return word in str(e)
        return False
    want = {"zn_w6": (19, 18), "paa3_rr": (32, 31), "paa3_coo_rr": (31, 30), "pvdf3": (23, 22), "cellobiose_me2": (51, 52), "i2": (2, 1), "i3m": (3, 2)}
    for nm, (na, nb) in want.items():
        a = load(nm)
        ok((len(a), len(bonds(a))) == (na, nb), f"{nm}: 원자 {na} · 결합 {nb} (고리 수까지 맞는다)")
    import zn_bind as B      # 고리 꼴의 정의를 두 벌 만들지 않는다
    def six(at):
        """여섯 고리 (원자 번호를 도는 차례로) — 결합을 따라 여섯 걸음에 돌아오는 길."""
        nb = {i: [j for b in bonds(at) if i in b for j in b if j != i] for i in range(len(at))}
        go = lambda p: [p] if len(p) == 6 and p[0] in nb[p[-1]] else [] if len(p) == 6 else [q for j in nb[p[-1]] if j not in p for q in go(p + [j])]
        return list({frozenset(p): p for i in nb for p in go([i])}.values())
    pair = [load("cellobiose_me2"), S.read_xyz(os.path.join(STARTS, "cellobiose_me2.xyz"))]
    ch, old = [B.flat(a, six(a)) if len(six(a)) == 2 else 0.0 for a in pair]
    ok(ch > B.CHAIR > old, f"셀룰로스: 그린 것은 두 고리가 다 의자꼴이다 (곁가지의 각 {ch:.0f}° > {B.CHAIR:.0f}°) · ⛔음성: 봉인한 첫 자세는 아니다 ({old:.0f}°)")
    t = fig_molecules()
    ok(t.count("<svg") == 6 + 6 and t.count('class="mol"') == 6, "분자 그림: 여섯 칸 + 원소 이름표 여섯")
    atoms = sum(v[0] for v in want.values())
    ok(len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', t)) == atoms, f"그린 원자 수 = 구조 파일의 원자 수 ({atoms})")
    ok(t == fig_molecules(), "같은 구조면 늘 같은 그림이다")
    ok(t.count("stroke-dasharray") == 1 and refused(lambda: coo_minus(load("paa3_rr")), "0 개"), "점선 동그라미는 수소 없는 카복실기 하나에만 · ⛔음성: –COOH 뿐인 토막에는 없다")
    ok(not any(re.search("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]", f()) for k, f in FIGS.items() if k not in ("chain", "grown")), "그림 글자는 영어뿐이다 (한글 없음)")
    e = fig_exchange()
    ok(e.count("stroke-dasharray") == 3 and e.count("<svg") == 2, "교환 그림: 두 판 · 점선 동그라미 셋 (나갈 물 · 붙은 작용기 · 나온 물)")
    ok(fig_modes().count("<svg") == 4, "꼴 넷 그림: 이름표가 실제 배위 (붙은 산소 · 카복실 산소) 와 맞는다")
    # 2 일차 그림 — 값은 출력에서 셈하고, 점은 그 값의 자리에 찍힌다
    ok(abs(exchange_ev() + 0.5920) < 5e-4 and abs(first_water_ev("gas") - 1.2558) < 5e-4 and abs(first_water_ev("smd") - 0.5175) < 5e-4, "원자료의 총에너지로 셈한 교환 −0.592 · 첫 물 떼기 +1.256 (기체) · +0.518 (물속) eV")
    ok(refused(lambda: orca_energy("zn_w5_pr_mono2_b3g_smd"), "끝난 출력"), "⛔음성: 도는 중에 선 출력의 에너지는 읽지 않는다")
    ok((signed(-0.004), signed(0.0), signed(0.126), signed(-0.59)) == ("0.00", "0.00", "+0.13", "−0.59"), "부호 붙인 두 자리 수 (0 에는 부호가 없다)")
    r = fig_relaxed()
    ok(r.count('class="mol"') == 3 and "2.11–2.13 Å" in r and "2.03–2.09 Å" in r and "Zn–O(propionate) 2.04 Å" in r and '<span class="nb">2.04 Å</span>' in r and "2.14–2.19 Å" in r and len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', r)) == 19 + 16 + 26,
       "이완된 구조 셋: 이름표의 거리는 구조에서 잰 값 · 원자 수가 맞는다")

    def spots(t, col):
        return [float(v) for v in re.findall(rf'<circle cx="([\d.]+)" cy="[\d.]+" r="6" fill="{col}"', t)]

    def rings(t):
        return [float(v) for v in re.findall(rf'<circle cx="([\d.]+)" cy="[\d.]+" r="8" fill="none" stroke="{REF}"', t)]

    def inside(t):
        """축의 숫자가 그림 폭 (400) 안에 다 들어가나 — 한 글자를 6.4 px 로 본다."""
        return all(3.2 * len(s) <= float(x) <= 400 - 3.2 * len(s) for x, s in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="middle"[^>]*>(−?[\d.]+)</text>', t))

    def value(t, px, lo, hi, col=128):
        return lo + (px - col) * (hi - lo) / (390 - col)
    e2 = fig_exchange_gate()
    mine, refs = spots(e2, ACC), spots(e2, REF)
    ok(len(mine) == 1 and len(refs) == 2 and abs(value(e2, mine[0], -0.70, -0.28) + 0.592) < 2e-3 and [round(value(e2, v, -0.70, -0.28), 2) for v in refs] == [-0.44, -0.50], "교환 점 그림: 우리 점 하나 · 견줄 점 둘이 제 값의 자리에 있다")
    z = [float(v) for v in re.search(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', e2).groups()]
    ok(abs(value(e2, z[0], -0.70, -0.28) + 0.54) < 2e-3 and abs(value(e2, z[0] + z[1], -0.70, -0.28) + 0.34) < 2e-3, "맞다고 보는 범위 −0.54 … −0.34 가 제자리다")
    w1 = fig_first_water()
    got = [round(value(w1, v, -0.05, 1.4, 126), 2) for v in spots(w1, ACC)]
    ok(got == [1.26, 0.52, 0.25] and "Zn 2.10 Å" in w1 and "Zn 1.39 Å" in w1 and "0.00 to +0.41" in w1, f"첫 물 떼기 점 그림: 세 점이 제자리다 {got}")
    ok(refused(lambda: dots([("x", "", [("our", 2.0, "2", "left")])], 0, 1, (0, 1), "t", "l"), "밖이다"), "⛔음성: 축 밖의 값은 그리지 않는다")
    with tempfile.TemporaryDirectory() as tmp:                # 3 일차 — 사슬을 늘릴 때의 변화 (만든 판독으로)
        import json
        ex, i3 = {1: (0.10, -0.50), 2: (0.06, -0.44), 3: (0.03, -0.41)}, {1: (-0.13, 0.04), 2: (-0.14, 0.03), 3: (-0.28, None)}

        def put_chain(i3=i3, d=0.0, last="하나만 붙음"):
            t = {f"사슬 {n} {s}": {"교환_ΔG": ex[n][k], "I3_결합_E": i3[n][k]} for n in ex for k, s in enumerate(("–COOH", "–COO⁻"))}
            say = {"교환 ΔG –COOH": -0.03 + d, "교환 ΔG –COO⁻": 0.03, "차": 0.06, "I₃⁻ –COOH": i3[3][0] - i3[2][0], "I₃⁻ –COO⁻": last if None in (i3[2][1], i3[3][1]) else i3[3][1] - i3[2][1]}
            json.dump({"표_eV": t, "변화_2→3_eV": say}, open(os.path.join(tmp, "zn_step2_chain_reading_2026_01_01.json"), "w", encoding="utf-8"))
        ok(refused(lambda: fig_chain(where=tmp), "아직 없다"), "⛔음성: 판독 파일이 없으면 그리지 않는다")
        put_chain()
        c = fig_chain(where=tmp)
        ok([round(value(c, v, -0.2, 0.15), 2) for v in spots(c, ACC)] == [-0.03, 0.03, 0.06, -0.14] and [round(value(c, v, -0.2, 0.15), 2) for v in rings(c)] == [-0.04, 0.06, 0.10, -0.01, -0.01] and not spots(c, REF) and "−0.140" in c and "one length only" in c
           and not re.search("[\u3130-\u318f\uac00-\ud7a3]", c), "사슬 그림: 점 아홉이 제 값의 자리에 있다 · 한쪽만 붙은 것은 점을 안 찍고 글로 적는다 · 한글 없음")
        ok(all(inside(t) for t in (c, e2, w1)) and ">0.15</text>" in c, "점 그림 셋: 축의 숫자가 그림 밖으로 안 나간다")
        z = [float(v) for v in re.search(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', c).groups()]
        ok(abs(value(c, z[0], -0.2, 0.15) + 0.05) < 1e-3 and abs(value(c, z[0] + z[1], -0.2, 0.15) - 0.05) < 1e-3, "사슬 그림: 문턱 ±0.05 가 제자리다")
        put_chain({**i3, 2: (-0.14, None)}, last="둘 다 안 붙음")
        ok("not bound" in fig_chain(where=tmp), "사슬 그림: 둘 다 안 붙은 것도 글로 적는다")
        put_chain(d=0.01)
        ok(refused(lambda: fig_chain(where=tmp), "다르다"), "⛔음성: 판독에 적힌 변화가 표의 값과 다르면 그리지 않는다")
    with tempfile.TemporaryDirectory() as tmp:                # 3 일차 — 길어지는 사슬 (봉인한 시작 구조를 끝난 것처럼 놓고)
        import shutil
        ok(refused(lambda: fig_grown(where=tmp), "아직 없다"), "⛔음성: 고른 구조가 없으면 그리지 않는다")
        put_in, src = os.path.join(tmp, "zn_step2_relaxed_2026_01_01"), lambda n: os.path.join(REPO, "db", "inputs", *n)
        os.makedirs(put_in)
        for nm, d_ in (("zn_paa1_m", "zn_step2a_2026_12_24"), ("zn_paa2r_m", "zn_step2d_2026_12_28"), ("zn_paa3rr_m", "zn_step2a_2026_12_24")):
            shutil.copy(src((d_, "starts", nm + "__A1.xyz")), os.path.join(put_in, nm + ".xyz"))
        u = fig_grown(where=tmp)
        ok(u.count('class="mol"') == 3 and len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', u)) == 29 + 38 + 47 and len(re.findall(r'Zn–O\(–COO⁻\) <span class="nb">\d\.\d\d Å', u)) == 3 and not re.search("[\u3130-\u318f\uac00-\ud7a3]", u) and u == fig_grown(where=tmp),
           "길어지는 사슬: 세 칸 · 원자 수가 맞는다 · 붙은 산소까지의 거리를 적는다 · 늘 같은 그림 · 한글 없음")
        part = u.split('class="mol"')[1:]
        ok([len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', x)) for x in part] == [29, 38, 47] and [re.search(r'mol-name">([^<]+)<', x)[1] for x in part] == ["One unit", "Two units", "Three units"], "길어지는 사슬: 칸마다 이름과 원자 수가 맞는다")
        near = []
        for nm, _ in GROWN:
            t_ = S.read_xyz(os.path.join(put_in, nm + ".xyz")); z_ = next(p for e, p in t_ if e == "Zn")
            near.append(f"{min(S.dist(p, z_) for i, (e, p) in enumerate(t_) if e == 'O' and any(f == 'C' and S.bonded('O', p, 'C', q_) for f, q_ in t_)):.2f} Å")
        ok([re.search(r'class="nb">([^<]+)<', x)[1] for x in part] == near, "길어지는 사슬: 적은 거리는 Zn 에 가장 가까운 카복실 산소까지의 것이다")
        old_ = os.path.join(tmp, "zn_step2_relaxed_2025_12_31")
        os.makedirs(old_)
        for nm, _ in GROWN:
            shutil.copy(src(("zn_step2a_2026_12_24", "starts", "paa1_m__A1.xyz")), os.path.join(old_, nm + ".xyz"))
        ok(fig_grown(where=tmp) == u, "길어지는 사슬: 폴더가 둘이면 가장 새것을 쓴다")
        far = os.path.join(put_in, "zn_paa1_m.xyz")
        L_, t_ = open(far, encoding="utf-8").read().rstrip("\n").split("\n"), S.read_xyz(far)
        z_ = next(p for e, p in t_ if e == "Zn")
        e_ = max((p for _, p in t_), key=lambda p: S.dist(p, z_))
        tail = [[e_[i] + (e_[i] - z_[i]) / S.dist(e_, z_) * (1.1 + 1.5 * n) for i in range(3)] for n in range(8)]      # 가장 먼 원자에 탄소 여덟을 줄줄이 잇는다
        open(far, "w", encoding="utf-8").write("\n".join([str(int(L_[0]) + 8)] + L_[1:] + ["C " + " ".join(f"{x:.4f}" for x in p) for p in tail]) + "\n")
        ok(refused(lambda: fig_grown(where=tmp), "칸보다 크다"), "⛔음성: 칸보다 큰 구조는 그리지 않는다")
        three = S.read_xyz(os.path.join(put_in, "zn_paa3rr_m.xyz")); k_, o_, _ = carboxyl(three); zn_ = next(p for e, p in three if e == "Zn")
        ok(S.dist(three[o_][1], zn_) < S.CUT_FIRST and sum(1 for i, (e, p) in enumerate(three) if e == "C" and len([1 for f, q_ in three if f == "O" and S.bonded("O", q_, "C", p)]) == 2) == 3 and three[::-1][carboxyl(three[::-1])[1]] == three[o_], "카복실기가 셋이면 Zn 에 붙은 것을 고른다 (원자 차례를 뒤집어도 같다)")
        shutil.copy(src(("zn_step2a_2026_12_24", "starts", "paa1_m__A1.xyz")), os.path.join(put_in, "zn_paa1_m.xyz"))
        ok(refused(lambda: fig_grown(where=tmp), "물 다섯과"), "⛔음성: Zn 에 붙은 꼴이 아니면 그리지 않는다")
    with tempfile.TemporaryDirectory() as tmp:
        import json
        import shutil
        q = json.load(open(PYS, encoding="utf-8"))
        k = next(k for k in q if k.startswith("첫_물_떼기"))
        q[k]["smd_rZn_2.10"]["PySCF"] += 0.02
        json.dump(q, open(os.path.join(tmp, "s.json"), "w", encoding="utf-8"))
        ok(refused(lambda: fig_first_water(pys=os.path.join(tmp, "s.json")), "두 프로그램"), "⛔음성: 같은 반지름인데 두 프로그램이 0.01 eV 넘게 다르면 그리지 않는다")
        for a_ in ("zn_w6_r2_smd", "zn_w5_r2_smd", "zn_w5_pr_mono_b3g_smd"):
            os.makedirs(os.path.join(tmp, a_))
            shutil.copy(os.path.join(RAW, a_, a_ + "_final.xyz"), os.path.join(tmp, a_))
        ok(fig_relaxed(raw=tmp) == r, "같은 구조면 늘 같은 그림이다 (2 일차)")
        shutil.copy(os.path.join(RAW, "zn_w6_r2_smd", "zn_w6_r2_smd_final.xyz"), os.path.join(tmp, "zn_w5_r2_smd", "zn_w5_r2_smd_final.xyz"))
        ok(refused(lambda: fig_relaxed(raw=tmp), "이름표"), "⛔음성: 물이 여섯인 구조를 '하나 뗀 것' 으로 그리지 않는다")
    P = place(load("paa3_rr"), (0, 0, 0))
    a, b, c, d = extent(P)
    ok(b - a > d - c, "주축을 가로로 눕힌다")
    raw = load("paa3_rr")
    ok(all(abs(S.dist(P[i][1], P[j][1]) - S.dist(raw[i][1], raw[j][1])) < 1e-6 for i in range(32) for j in range(i)), "돌려도 원자 사이 거리가 그대로다")

    def chir(q, i=(0, 1, 5, 2)):
        u, v, w = (S.sub(q[k][1], q[i[0]][1]) for k in i[1:])
        return S.dot(u, S.cross(v, w))
    ok(chir(P) * chir(raw) > 0, "거울상으로 뒤집지 않는다 (입체 배열이 그대로다)")
    with tempfile.TemporaryDirectory() as tmp:
        import shutil
        for f in os.listdir(STARTS):
            shutil.copy(os.path.join(STARTS, f), tmp)
        page = "<p>x</p>\n<!-- zn_draw:molecules -->\n<!-- /zn_draw -->\n<!-- zn_draw:modes -->\nold\n<!-- /zn_draw -->\n"
        new, names = refill(page, tmp)
        ok(names == ["molecules", "modes"] and "old" not in new and refill(new, tmp)[0] == new, "표식 사이만 새로 채운다 · 두 번 해도 같다")
        L = open(os.path.join(tmp, "pvdf3.xyz"), encoding="utf-8").read().split("\n")

        def put(f):
            open(os.path.join(tmp, "pvdf3.xyz"), "w", encoding="utf-8").write("\n".join(f(list(L))))

        def sub(k, s):
            def f(M):
                M[k] = s
                return M
            return f
        x = L[4].split()
        put(sub(4, f"{x[0]} {float(x[1]) + 0.12:.8f} {x[2]} {x[3]}"))
        ok(refill(new, tmp)[0] != new, "⛔음성: 구조가 0.12 Å 바뀌면 옛 그림과 다르다고 나온다")
        put(sub(4, f"Xx {x[1]} {x[2]} {x[3]}"))
        ok(refused(lambda: load("pvdf3", tmp), "색이 없는 원소"), "⛔음성: 모르는 원소면 그리지 않는다")
        put(sub(4, f"{x[0]} {float(x[1]) + 30:.8f} {x[2]} {x[3]}"))
        ok(refused(lambda: load("pvdf3", tmp), "덩어리"), "⛔음성: 떨어져 나간 원자가 있으면 그리지 않는다")
        put(sub(4, L[3]))
        ok(refused(lambda: load("pvdf3", tmp), "겹쳤다"), "⛔음성: 원자 둘이 겹치면 그리지 않는다")
        shutil.copy(os.path.join(STARTS, "zn_w5_ac_mono.xyz"), os.path.join(tmp, "zn_w5_ac_chel.xyz"))
        ok(refused(lambda: fig_modes(tmp), "덩어리") or refused(lambda: fig_modes(tmp), "이름표"), "⛔음성: 이름표와 다른 꼴의 구조가 오면 그리지 않는다")
    ok(refused(lambda: refill("<p>no mark</p>"), "표식"), "⛔음성: 표식이 없는 페이지는 거부한다")
    ok(refused(lambda: refill("<!-- zn_draw:molecules -->\nx"), "표식"), "⛔음성: 닫는 표식이 없으면 거부한다")
    ok(refused(lambda: refill("<!-- zn_draw:nope -->\n<!-- /zn_draw -->"), "모르는 그림"), "⛔음성: 모르는 그림 이름은 거부한다")
    print(f"통과 {n[0]} · 실패 {n[1]}")
    return 1 if n[1] else 0


def main():
    a = sys.argv[1:]
    if a == ["--selftest"]:
        return selftest()
    if len(a) == 2 and a[0] == "view":
        at = S.read_xyz(ELSE.get(a[1], os.path.join(STARTS, a[1] + ".xyz")))
        v = best_view(at)
        print(f'"{a[1]}": {v}  · 겹침 {crowd(place(at, v)):.3f} (지금 {VIEW.get(a[1])}: {crowd(place(at, VIEW.get(a[1], (0, 0, 0)))):.3f})')
        return 0
    if len(a) != 2 or a[0] not in ("fill", "check"):
        print(__doc__)
        return 2
    t = open(a[1], encoding="utf-8").read()
    try:
        new, names = refill(t)
    except (Refuse, OSError, ValueError) as e:
        print(f"⛔ {e}")
        return 1
    if a[0] == "check":
        print(("같다" if new == t else "⛔ 다르다 — fill 로 다시 그린다") + f" · 그림 {len(names)} ({' · '.join(names)})")
        return 0 if new == t else 1
    if new != t:
        open(a[1], "w", encoding="utf-8").write(new)
    print(f"그림 {len(names)} 을 다시 그렸다 ({' · '.join(names)}) · {len(new.encode())} 바이트")
    return 0


if __name__ == "__main__":
    sys.exit(main())
