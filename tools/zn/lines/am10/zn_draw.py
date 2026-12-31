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
3 일차의 그림 (bound · twice) 은 중간 기록 (INTERIM) 과 그 기록이 가리키는 구조를 읽는다 — 기록의 거리와 구조에서 잰 거리가 다르면 그리지 않는다. cell 은 손으로 그린 개념도다 (값 없음).

⛔ 이 도구가 못 하는 것
  · 투영 그림이다 — 앞뒤로 누운 결합은 짧아 보인다. 그림에서 거리 · 각을 재지 않는다 (숫자는 zn_orca.py read 가 낸다).
  · 결합은 거리로만 긋는다 (tools/zn/zn_starts.py 의 문턱 · Zn–O 는 첫 껍질 2.60 Å · I–I 3.30 Å). 이중 결합은 안 그린다.
  · 수소 결합은 bound 그림에만 점선으로 긋는다 (H···O 2.0 Å 안 · PAA 의 산소가 낀 것만). 에너지로 확인한 결합이 아니라 거리로 고른 것이다.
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
II_CUT = 3.40                                             # 이어진 요오드 사이 — zn_search.I_I_MAX 와 같다 (시험이 맞대 본다). 이보다 짧게 잡으면 판독이 온전하다고 본 I₃⁻ 가 그림에서 끊긴다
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
    if pair in ({"Zn", "O"}, {"Zn", "F"}):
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
GROWN4 = ("zn_paa4rrr_m", "Four units")                  # 사슬 4 까지 돌았으면 넷째 칸
KEPT = os.path.join(REPO, "db", "structures")            # 고른 구조 (zn_chain.py keep) 가 놓이는 곳 — zn_step2_relaxed_<날짜>


def fig_grown(starts=STARTS, where=KEPT):
    """PAA 를 1 · 2 · 3 (사슬 4 까지 돌았으면 4) 단위로 늘린 –COO⁻ 토막이 Zn²⁺ 에 붙은 구조 (물속에서 이완 · 종마다 자유 에너지가 가장 낮은 것). 모두 같은 눈금 — 넷이면 가장 큰 것이 칸에 들어가는 눈금으로 줄인다."""
    d = sorted(n for n in os.listdir(where) if n.startswith("zn_step2_relaxed_"))
    if not d:
        raise Refuse("고른 구조가 아직 없다 (db/structures/zn_step2_relaxed_*)")
    W, H, s, out, four = 300, 232, 23.0, [], os.path.exists(os.path.join(where, d[-1], GROWN4[0] + ".xyz")); get = lambda nm: load(nm, os.path.join(where, d[-1]))
    if four:
        for nm, _ in GROWN + [GROWN4]:
            at = get(nm); a, b, c, e = extent(place(at, VIEW.get(nm) or best_view(at))); s = min(s, (W - 8) / (b - a), (H - 8) / (e - c))
        s = math.floor(s * 10) / 10
        if s < 16:
            raise Refuse(f"넷을 한 눈금으로 그리면 너무 작다 ({s:.1f} px/Å)")
    for nm, title in GROWN + [GROWN4] * four:
        at = get(nm)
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
    return (f'<div class="mol-grid" style="grid-template-columns: repeat(2, minmax(0, 1fr))">\n' if four else '<div class="mol-grid three">\n') + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"])


GRID, BAND, REF = "#e5e7eb", "#e6f4f1", "#6b7280"        # 눈금 줄 · 맞다고 보는 범위 · 문헌 점


def dots(rows, lo, hi, ticks, title, label, band=None, col=128, key=(), halo=False, note=""):
    """가로 점 그림 — 왼쪽 칸 (col px) 에 줄 이름 두 줄, 오른쪽에 표식. rows = (굵은 이름, 곁말 (둘이면 (윗줄, 아랫줄)), 표식 목록).
    표식 = ("our" | "ref" | "was", 값, 글, "left" | "right"[, 점 밑의 작은 글]) 점 ("was" 는 앞 값 — 빈 고리라 새 점과 겹쳐도 보인다) · ("range", 낮은 값, 높은 값, 글) 막대 · ("ok", 낮은 값, 높은 값) 그 줄에만 거는 맞다고 보는 범위 ·
    ("link", 값, 값[, "ref"]) 잇는 줄 (넷째가 있으면 회색) · ("spread", 낮은 값, 높은 값) 점 밑의 가는 줄 (확인마다 움직인 폭). band = (낮은 값, 높은 값, 글) 는 모든 줄에 거는 맞다고 보는 범위. key = ("our" | "ref" | "was", 글) 의 목록이면 맨 위에 점 색의 이름표를 둔다.
    halo = 숫자에 흰 테두리를 둘러 띠의 점선 위에서도 읽히게 한다. note = 맨 밑에 한 줄 (숫자에 붙은 표시의 뜻 — 그림만 떼어 가도 따라가게)."""
    W, L, R, top, step = 400, col, 390, (26 if band else 8) + (20 if key else 0), 42
    y1 = top + step * len(rows) + 2
    H = y1 + 40 + (18 if note else 0)

    def x(v):
        if not lo <= v <= hi:
            raise Refuse(f"{v:.3f} 이 축 [{lo}, {hi}] 밖이다")
        return L + (v - lo) * (R - L) / (hi - lo)

    def zone(a, b, ya, yb):
        return (f'<rect x="{n1(x(a))}" y="{n1(ya)}" width="{n1(x(b) - x(a))}" height="{n1(yb - ya)}" fill="{BAND}"/>'
                f'<path d="M{n1(x(a))} {n1(ya)}V{n1(yb)}M{n1(x(b))} {n1(ya)}V{n1(yb)}" stroke="{ACC}" stroke-width="1.5" stroke-dasharray="4 3.4" fill="none"/>')
    over = lambda t: t.replace("<text ", '<text stroke="#fff" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke" ', 1) if halo else t
    look = lambda kind, r: f'r="{r + 2}" fill="none" stroke="{REF}" stroke-width="2"' if kind == "was" else f'r="{r}" fill="{ACC if kind == "our" else REF}"'
    g = [f'<circle cx="{n1(L + 6 + 132 * k)}" cy="10" {look(kind, 5 - 2 * (kind == "was"))}/>' + text(L + 16 + 132 * k, 14, t, 11.5, INK, anchor="start") for k, (kind, t) in enumerate(key)]
    if band:
        g.append(zone(band[0], band[1], top, y1) + text((x(band[0]) + x(band[1])) / 2, top - 8, band[2], 11.5, MUT))
    g += [f'<path d="M{n1(x(t))} {top}V{y1}" stroke="{GRID}" stroke-width="1"/>' for t in ticks]
    g.append(f'<path d="M{L} {y1}H{R}" stroke="{REF}" stroke-width="1"/>')
    g += [f'<path d="M{n1(x(t))} {y1}v4" stroke="{REF}" stroke-width="1"/>' + text(min(x(t), W - 2 - 3.2 * len(f"{t:g}")), y1 + 16, ("−" if t < 0 else "") + f"{abs(t):g}", 11.5, MUT) for t in ticks]
    g.append(text((L + R) / 2, y1 + 35, title, 12, INK) + (text(2, H - 5, note, 11.5, MUT, anchor="start") if note else ""))
    for k, (name, sub, marks) in enumerate(rows):
        ym = top + step * (k + 0.5) + 1
        two = isinstance(sub, tuple); g.append(text(2, ym - 8 if two else ym - 1.5 if sub else ym + 4.5, name, 12.5, INK, True, "start") + (text(2, ym + 5.5, sub[0], 11.5, MUT, anchor="start") + text(2, ym + 18, sub[1], 11.5, MUT if sub[1] == "no claim" else INK, anchor="start") if two else text(2, ym + 13, sub, 11.5, MUT, anchor="start") if sub else "")); sub = ", ".join(sub) if two else sub
        for m in marks:
            tip = f"<title>{html.escape(name + (', ' + sub if sub else ''))}: "
            if m[0] == "ok":
                g.append(zone(m[1], m[2], ym - 13, ym + 13))
            elif m[0] == "link":
                g.append(f'<path d="M{n1(x(m[1]))} {n1(ym)}H{n1(x(m[2]))}" stroke="{REF if len(m) > 3 else ACC}" stroke-width="2" opacity=".5"/>')
            elif m[0] == "spread":
                g.append(f'<g>{tip}{signed(m[1])} to {signed(m[2])} eV over the checks</title><path d="M{n1(x(m[1]))} {n1(ym + 9)}v6M{n1(x(m[1]))} {n1(ym + 12)}H{n1(x(m[2]))}M{n1(x(m[2]))} {n1(ym + 9)}v6" stroke="{REF}" stroke-width="1.5" fill="none"/></g>')
            elif m[0] == "range":
                g.append(f'<g>{tip}{signed(m[1])} to {signed(m[2])} eV</title><rect x="{n1(x(m[1]))}" y="{n1(ym - 4)}" width="{n1(x(m[2]) - x(m[1]))}" height="8" rx="4" fill="{REF}" opacity=".6"/></g>'
                         + text(x(m[2]) + 7, ym + 4.5, m[3], 12.5, INK, True, "start"))
            else:
                kind, v, t, side, *under = m
                g.append(f'<g>{tip}{signed(v)} eV</title><circle cx="{n1(x(v))}" cy="{n1(ym)}" {look(kind, 6)}{'' if kind == "was" else ' stroke="#fff" stroke-width="2"'}/></g>'
                         + over(text(x(v) + (11 if side == "right" else -11), ym + 4.5, t, 12.5, INK, True, "start" if side == "right" else "end"))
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
    """PAA 사슬을 한 단위씩 늘릴 때 다섯 값이 얼마나 움직이나 (사슬 3 까지면 1 → 2 → 3 · 4 까지면 2 → 3 → 4), 그리고 결과 전에 정한 문턱. 판독에 적힌 마지막 변화와 여기서 셈한 것이 다르면 그리지 않는다."""
    import zn_chain as C
    import zn_rules as Q
    f = sorted(n for n in os.listdir(where) if n.startswith("zn_step2_chain_reading_"))
    if not f:
        raise Refuse("사슬 길이의 판독이 아직 없다 (db/properties/zn_step2_chain_reading_*.json)")
    try:
        d = Q.accept(os.path.join(where, f[-1]), C.KIND)      # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    T, A, B = d["표_eV"], C.STATE["h"], C.STATE["m"]

    def moved(n):
        g, i = ([T[f"사슬 {k} {s}"][c] for k in (n, n + 1) for s in (A, B)] for c in ("교환_ΔG", "I3_결합_E"))
        ex = [g[2] - g[0], g[3] - g[1]]
        return ex + [ex[1] - ex[0]] + [None if None in (i[k], i[k + 2]) else i[k + 2] - i[k] for k in (0, 1)]
    n = 3 if "변화_3→4_eV" in d else 2; a, b, said = moved(n - 1), moved(n), list(d[f"변화_{n}→{n + 1}_eV"].values())
    if len(said) != 5 or any((y is None) != isinstance(x, str) or y is not None and abs(x - y) > 1e-9 for x, y in zip(said, b)):
        raise Refuse(f"판독에 적힌 사슬 {n} → {n + 1} 의 변화가 표의 값에서 셈한 것과 다르다")
    v = [x for x in a + b if x is not None] + [-C.LIMIT, C.LIMIT]
    st = next(s for s in (0.05, 0.1, 0.2, 0.5, 1.0, 2.0) if (max(v) - min(v)) / s <= 5)
    lo, hi = st * math.floor(min(v) / st - 0.3), st * math.ceil(max(v) / st + 0.3)
    num = lambda x: f"{x:+.3f}".replace("-", "−") if abs(x) >= 5e-4 else "0.000"

    def sides(lo, hi):
        """점마다 숫자를 둘 쪽 — 앞 값의 고리와 축 끝을 피한다. 자리가 없는 줄이 있으면 None."""
        at, out = lambda v: 128 + (v - lo) * 262 / (hi - lo), []
        for p, q in zip(a, b):
            if q is None:
                out.append("right"); continue
            u = at(q); r = u + 999 if p is None else at(p)
            free = {"left": u - 55 >= 128 and not u - 64 < r < u - 2, "right": u + 55 <= 396 and not u + 2 < r < u + 64}
            got = [s for s in (("right", "left") if p is None or q >= p else ("left", "right")) if free[s]]
            if not got:
                return None
            out.append(got[0])
        return out
    lo, hi, where_ = next((lo - i * st, hi + j * st, s) for n in range(9) for i in range(n + 1) for j in [n - i] for s in [sides(lo - i * st, hi + j * st)] if s)
    low, U, rows = set((d.get("표지") or {}).get(Q.LOWER) or {}), {**C.CHAIN, **C.FOUR}, []
    star = ["*" if any(f"{p}{U[m]}_{s}" in low for m in (n, n + 1) for p in ("", q) for s in ss) else "" for q, ss in (("zn_", "h"), ("zn_", "m"), ("zn_", "hm"), ("i3_", "h"), ("i3_", "m"))]      # '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 종이 든 줄
    for k, (name, sub) in enumerate([("Water exchange", A), ("Water exchange", B), ("Gap of the two", f"{B} minus {A}"), ("I₃⁻ binding", A), ("I₃⁻ binding", B)]):
        side = where_[k]
        rows.append((name, sub + ("" if b[k] is not None else ", not bound" if "둘 다" in said[k] else ", one length only"),
                     ([("was", a[k], "", side)] if a[k] is not None else []) + ([("our", b[k], num(b[k]) + star[k], side)] if b[k] is not None else [])))
    return dots(rows, lo, hi, [round(lo + st * i, 2) for i in range(round((hi - lo) / st) + 1)], "Change when the PAA chain grows (eV)",
                f"Change of five energies when the PAA chain grows from {n} to {n + 1} units: " + "; ".join(f"{r[0]} {r[1]} {num(y) + ' eV' if y is not None else ''}".strip() for r, y in zip(rows, b))
                + f". The threshold fixed before the calculation is ±{C.LIMIT:g} eV.", (-C.LIMIT, C.LIMIT, f"threshold ±{C.LIMIT:g} eV, fixed beforehand"), key=[("was", f"{n - 1} to {n} units"), ("our", f"{n} to {n + 1} units")], halo=True,
                note="* a lower-energy shape may remain for one of the molecules" if any(s and y is not None for s, y in zip(star, b)) else "")


def fig_cell(starts=STARTS):
    """전지의 단면과 분리막 코팅의 확대 — 처음 보는 사람을 위한 모식도 (축척 없음 · 계산값 없음)."""
    W, H = 420, 372
    zinc, iod, bind = "#1d4ed8", "#6d28d9", "#c2410c"
    box = lambda x, y, w, h, f, c="none", r=0: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="1.2"/>'
    line = lambda d, c, w=1.4, dash="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
    tip = lambda x, y, c, k=-1: f'<path d="M{x} {y}l{-9 * k} -5v10z" fill="{c}"/>'
    ball = lambda x, y, r, c: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="#fff" stroke-width="1"/>'
    b = [box(66, 28, 288, 116, "#e0f2fe"), box(8, 28, 58, 116, "#cbd5e1", "#475569"), box(354, 28, 58, 116, "#ede9fe", "#7c3aed"),
         box(188, 28, 44, 116, "#fef3c7", "#b45309"), box(176, 28, 12, 116, "#99f6e4", "#0d9488"), box(232, 28, 12, 116, "#99f6e4", "#0d9488")]
    b += [line(f"M{x} 31Q{x + 6} 56 {x - 1} 84T{x + 1} 141", "#d97706", 1.3) for x in (197, 209, 221)]
    b += [text(37, 18, "Zn anode", 12.5, INK, True), text(210, 18, "Separator", 12.5, INK, True), text(381, 18, "I₂ cathode", 12.5, INK, True)]
    b += [line("M346 60H80", zinc, 2.4), tip(74, 60, zinc), text(299, 52, "Zn²⁺ should pass", 11.5, zinc, True),
          line("M346 108H262", iod, 2.4), tip(256, 108, iod), line("M247 101L256 115M256 101L247 115", "#b91c1c", 2.6), text(303, 100, "I₃⁻ should not", 11.5, iod, True),
          text(121, 134, "ZnSO₄ in water", 11.5, "#0c4a6e")]
    b += [line("M232 144L46 184", MUT, 1, "3 3"), line("M244 144L374 184", MUT, 1, "3 3")]
    # 양극 쪽 코팅의 확대: 셀룰로스 · 가루와 바인더 · 물 (위 단면과 같은 방향)
    b += [box(40, 184, 340, 136, "#f0fdfa", MUT, 8), box(41, 185, 46, 134, "#fef3c7"), box(300, 185, 79, 134, "#e0f2fe")]
    b += [line(f"M{x} 188Q{x + 7} 222 {x - 1} 254T{x + 1} 316", "#d97706", 1.5) for x in (50, 63, 76)]
    hexa = lambda x, y, r: '<path d="M' + "L".join(f"{n1(x + r * math.cos(math.pi * k / 3 + 0.3))} {n1(y + r * math.sin(math.pi * k / 3 + 0.3))}" for k in range(6)) + 'Z" fill="#5eead4" stroke="#0f766e" stroke-width="1.2"/>'
    b += [hexa(*g) for g in ((112, 208, 18), (160, 213, 19), (214, 208, 18), (260, 213, 17), (134, 256, 19), (189, 257, 20), (242, 257, 18), (112, 300, 16), (160, 302, 16), (216, 302, 16), (262, 298, 15))]
    b += [line("M92 236C104 226 118 238 134 234S156 238 168 235S184 230 194 234S214 229 226 234S246 238 258 235S288 226 304 237", bind, 2.6),
          line("M92 276C106 284 120 275 136 278S164 285 178 282S208 278 222 282S250 275 264 279S290 286 304 277", bind, 2.6)]
    b += [ball(319, 237, 6.5, zinc), text(345, 241, "Zn²⁺", 12, zinc, True), ball(317, 284, 4.6, iod), ball(326, 281, 4.6, iod), ball(335, 278, 4.6, iod), text(352, 288, "I₃⁻", 12, iod, True)]
    b += [f'<ellipse cx="322" cy="260" rx="53" ry="49" fill="none" stroke="{INK}" stroke-width="1.6" stroke-dasharray="5 4"/>', line("M322 309V333", INK, 1.2), text(322, 347, "What we calculate:", 12, INK, True), text(322, 362, "ions meeting the binder", 12, INK)]
    b += [line("M112 306L98 333", "#0f766e", 1.2), text(92, 347, "MOF-808", 12, "#0f766e", True), text(92, 362, "grains", 12, INK), line("M188 283V333", bind, 1.2), text(188, 347, "Binder", 12, bind, True), text(188, 362, "PVDF or PAA", 12, INK)]
    return f'<div class="chart">{svg(W, H, "Cross-section of an aqueous zinc–iodine cell and a close-up of the separator coating, where MOF-808 grains are held together by the binder. Zinc ions pass through the separator while triiodide should be kept out. The calculation looks at ions meeting the binder.", "".join(b))}</div>'


# ── 3 일차: 중간 기록 (12-29 까지 끝난 것) ────────────────────────────────────
INTERIM = os.path.join(REPO, "db", "properties", "zn_step2_interim_2026_12_29.json")      # 구조 넷의 자리 · 두 묶음의 어긋남 (뒤에 고른 구조가 바뀌어도 이 날의 그림은 그대로 남는다)
#: 구조 · 이름표 · 투영각 (수소 결합이 다른 원자에 안 가리는 각) · 칸 높이
BOUND = [("zn_paa1_h", "One unit, –COOH", (-48, 24, 0), 178), ("zn_paa1_m", "One unit, –COO⁻", (-40, 40, 0), 178),
         ("zn_paa2r_m", "Two units, –COO⁻", (-32, -32, 0), 230), ("zn_paa3rr_m", "Three units, –COO⁻", (40, 16, 0), 230)]


def h_links(at, cut=2.0):
    """PAA 의 산소가 낀 수소 결합 [(H 번호, 받는 O 번호)] — 물끼리는 안 센다. 주는 산소와 받는 산소가 같은 작용기면 뺀다."""
    C = [i for i, (e, _) in enumerate(at) if e == "C"]
    O = [i for i, (e, _) in enumerate(at) if e == "O"]
    d = lambda i, j: S.dist(at[i][1], at[j][1])
    host = {o: next((c for c in C if S.bonded("O", at[o][1], "C", at[c][1])), None) for o in O}
    own = {h: min(O, key=lambda o: d(h, o)) for h, (e, _) in enumerate(at) if e == "H" and min(d(h, o) for o in O) < 1.25}
    return [(h, o) for h, w in own.items() for o in O if o != w and d(h, o) < cut and (host[w], host[o]) != (None, None) and (host[w] is None or host[w] != host[o])]


def fig_bound(starts=STARTS, record=INTERIM):
    """PAA 토막이 Zn²⁺ 에 붙은 구조 넷 (물속에서 이완 · 12-29 까지 찾은 가장 낮은 것) 과 PAA 가 낀 수소 결합 (점선). 이름표의 거리는 구조에서 재고 기록과 맞대 본다."""
    import json
    rec = json.load(open(record, encoding="utf-8"))
    where, W, s, out = os.path.join(REPO, rec["구조_폴더"]), 300, 23.0, []
    for nm, title, view, H in BOUND:
        at = load(nm, where)
        sh = S.shell(at)
        if (sh["cn"], sh["carboxyl_o"]) != (6, 1):
            raise Refuse(f"{nm}: 붙은 산소 {sh['cn']} · 카복실 {sh['carboxyl_o']} — 물 다섯과 카복실 산소 하나가 아니다")
        zn = next(p for e, p in at if e == "Zn")
        k, o1, _ = carboxyl(at)
        wat = sorted(S.dist(p, zn) for i, (e, p) in enumerate(at) if e == "O" and i != o1 and S.dist(p, zn) < S.CUT_FIRST)
        said = rec["구조"][nm]
        if abs(said["Zn–O(PAA)_Å"] - S.dist(at[o1][1], zn)) > 6e-4 or abs(said["Zn–O(물)_Å"][0] - wat[0]) > 6e-4 or abs(said["Zn–O(물)_Å"][1] - wat[-1]) > 6e-4:
            raise Refuse(f"{nm}: 기록의 거리와 구조에서 잰 거리가 다르다")
        P = place(at, view)
        a, b, c, e = extent(P)
        if s * (b - a) > W - 8 or s * (e - c) > H - 8:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (e - c):.0f} px)")
        x0, y0 = W / 2 - s * (a + b) / 2, H / 2 + s * (c + e) / 2
        links = ""
        for h, o in h_links(at):
            (x1, y1), (x2, y2) = ((x0 + s * P[i][1][0], y0 - s * P[i][1][1]) for i in (h, o))
            L = math.hypot(x2 - x1, y2 - y1)
            t1, t2 = (s * ELEM["H"][1] + 2) / max(L, 1e-9), 1 - (s * ELEM["O"][1] + 2) / max(L, 1e-9)
            if t2 - t1 > 0.1:
                q = [n1(v) for v in (x1 + t1 * (x2 - x1), y1 + t1 * (y2 - y1), x1 + t2 * (x2 - x1), y1 + t2 * (y2 - y1))]
                links += f'<path d="M{q[0]} {q[1]}L{q[2]} {q[3]}" stroke="{ACC}" stroke-width="2.4" stroke-dasharray="3 3" fill="none"/>'
        mine, rest = f"{S.dist(at[o1][1], zn):.2f} Å", f"{wat[0]:.2f}–{wat[-1]:.2f} Å"
        out.append(f'<div class="mol">{svg(W, H, f"{title} of PAA on zinc with five waters. Zn–O(PAA) {mine}, Zn–O(water) {rest}", centered(P, s, W / 2, H / 2) + links)}'
                   f'<p class="mol-name">{title}</p><p class="mol-sub">Zn–O(PAA) <span class="nb">{mine}</span></p><p class="mol-sub">Zn–O(water) <span class="nb">{rest}</span></p></div>')
    return '<div class="mol-grid two">\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"])


def fig_twice(starts=STARTS, record=INTERIM):
    """시작 모양을 둘로 나눠 따로 찾은 가장 낮은 자유 에너지가 서로 얼마나 다른가 — 종 하나가 점 하나 · 결과 전에 정한 문턱."""
    import json
    G = json.load(open(record, encoding="utf-8"))["두_묶음의_어긋남_eV"]
    W, L, R, hi, lim, top, r = 400, 128, 388, 0.08, 0.05, 28, 5.5
    x = lambda v: L + v * (R - L) / hi
    rows, y, body = [("PAA alone", "PAA 만"), ("PAA with I₃⁻", "I₃⁻ 와 함께"), ("PAA on Zn²⁺", "Zn²⁺ 에 붙은 것")], top, []
    said = []
    for name, key in rows:
        v = sorted(G[key].values())
        if not v or v[-1] > hi or v[0] < 0:
            raise Refuse(f"{key}: 어긋남이 축 [0, {hi}] 밖이다")
        spot, tall = [], 0
        for a in v:                                             # 겹치는 점은 위로 쌓는다
            k = 0
            while any(abs(x(a) - px) < 2 * r + 0.5 and k == pk for px, pk in spot):
                k += 1
            spot.append((x(a), k))
            tall = max(tall, k)
        h = max(56 if v[-1] > lim else 40, 22 + (2 * r + 1.5) * tall + 14)
        base = y + h - 13
        body.append(text(2, y + h / 2 - 1.5, name, 12.5, INK, True, "start") + text(2, y + h / 2 + 13, f"{len(v)} species", 11.5, MUT, anchor="start"))
        for a, (px, k) in zip(v, spot):
            py = base - k * (2 * r + 1.5)
            body.append(f'<g><title>{name}: {a:.3f} eV</title><circle cx="{n1(px)}" cy="{n1(py)}" r="{r}" fill="{ACC}" stroke="#fff" stroke-width="1.5"/></g>')
            if a > lim:
                body.append(text(px, py - 25, f"{a:.2f}", 12.5, INK, True) + text(px, py - 11, "searched again", 11, MUT))
        said.append(f"{name}, {len(v)} species, up to {v[-1]:.3f} eV")
        y += h
    y1 = y + 2
    band = (f'<rect x="{L}" y="{top}" width="{n1(x(lim) - L)}" height="{n1(y1 - top)}" fill="{BAND}"/><path d="M{n1(x(lim))} {top}V{n1(y1)}" stroke="{ACC}" stroke-width="1.5" stroke-dasharray="4 3.4" fill="none"/>'
            + text((L + x(lim)) / 2, top - 9, "accepted, fixed beforehand", 11.5, MUT))
    grid = "".join(f'<path d="M{n1(x(t))} {top}V{n1(y1)}" stroke="{GRID}" stroke-width="1"/>' for t in (0.02, 0.04, 0.06, 0.08))
    axis = f'<path d="M{L} {n1(y1)}H{R}" stroke="{REF}" stroke-width="1"/>' + "".join(f'<path d="M{n1(x(t))} {n1(y1)}v4" stroke="{REF}" stroke-width="1"/>' + text(x(t), y1 + 16, f"{t:g}", 11.5, MUT) for t in (0, 0.02, 0.04, 0.06, 0.08))
    axis += text((L + R) / 2, y1 + 35, "Difference between two separate searches (eV)", 12, INK)
    return (f'<div class="chart">{svg(W, y1 + 40, "Difference between the lowest free energies found by two separate searches. " + "; ".join(said) + f". The limit fixed before the calculation is {lim:g} eV.", band + grid + axis + "".join(body))}</div>')


# ── 4 단계 (물을 하나씩 떼기) ─────────────────────────────────────────────────
STRIP = [("w6", "Six waters", (6, 0)), ("w4", "Four waters", (4, 0)), ("w2", "Two waters", (2, 0)),
         ("coo_w5", "–COO⁻ and five waters", (5, 1)), ("coo_w3", "–COO⁻ and three waters", (3, 1)), ("coo_w1", "–COO⁻ and one water", (1, 1))]


def newest(where, head, tail=""):
    d = sorted(n for n in os.listdir(where) if n.startswith(head) and n.endswith(tail))
    if not d:
        raise Refuse(f"아직 없다: {where}/{head}*{tail}")
    return os.path.join(where, d[-1])


def fig_stripped(starts=STARTS, where=None):
    """물 여섯 · 넷 · 둘만 남은 Zn²⁺ 과, –COO⁻ 가 함께 붙은 것 (물 다섯 · 셋 · 하나) — 물속에서 이완 · 종마다 자유 에너지가 가장 낮은 것 · 모두 같은 눈금. 거리는 그 구조에서 잰다."""
    d, out = newest(where or KEPT, "zn_step4_relaxed_"), []
    W, H, s = 300, 190, 23.5
    for nm, title, (nw, acid) in STRIP:
        at = load(nm, d); zn = next(p for e, p in at if e == "Zn"); C = [p for e, p in at if e == "C"]
        near = [(S.dist(p, zn), any(S.bonded("O", p, "C", c) for c in C)) for e, p in at if e == "O" and S.dist(p, zn) < S.CUT_FIRST]
        wat, coo = sorted(x for x, a in near if not a), sorted(x for x, a in near if a)
        if len(wat) != nw or bool(coo) != bool(acid) or len(coo) > 2:
            raise Refuse(f"{nm}: 붙은 물 {len(wat)} · 카복실 산소 {len(coo)} — 이름표와 다르다")
        span = lambda v: f"{v[0]:.2f} Å" if f"{v[0]:.2f}" == f"{v[-1]:.2f}" else f"{v[0]:.2f}–{v[-1]:.2f} Å"
        sub = [("Zn–O(water)", span(wat))] + ([("Zn–O(–COO⁻)", span(coo))] if coo else [])
        P = place(at, VIEW.get("step4_" + nm) or best_view(at)); a, b, c, e = extent(P)
        if s * (b - a) > W - 8 or s * (e - c) > H - 8:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (e - c):.0f} px)")
        out.append(f'<div class="mol">{svg(W, H, "Zinc with " + title + ", " + ", ".join(" ".join(x) for x in sub), centered(P, s, W / 2, H / 2))}'
                   f'<p class="mol-name">{html.escape(title)}</p>' + "".join(f'<p class="mol-sub">{k} <span class="nb">{v}</span></p>' for k, v in sub) + "</div>")
    return '<div class="mol-grid three">\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"])


def strip_table(where=None):
    import json
    return json.load(open(newest(where or CHAINS, "zn_step4_reading_", ".json"), encoding="utf-8"))["표"]


def fig_strip_steps(starts=STARTS, where=None):
    """단계마다 물 하나를 떼는 에너지 (용매 없이) — 물만 있을 때와 –COO⁻ 가 있을 때."""
    t = strip_table(where)["먼"]; line = {k: [(r["물"][0], r["기체E"]) for r in t if r["줄"] == k] for k in ("바인더 없음", "–COO⁻ 있음")}
    if [[n for n, _ in v] for v in line.values()] != [[6, 5, 4, 3, 2, 1], [5, 4, 3, 2, 1]]:
        raise Refuse("단계의 차례가 다르다")
    v = [y for x in line.values() for _, y in x if y is not None]; st = next(s for s in (0.5, 1, 2, 5) if max(v) / s <= 5.2); hi = st * math.ceil(max(v) / st + 0.12)
    if min(v) < 0:
        raise Refuse("떼는 에너지가 음수다 — 그림의 축을 다시 본다")
    W, H, L, R, T, B = 400, 290, 46, 392, 58, 242; x = lambda n: L + 26 + (6 - n) * (R - L - 44) / 5; y = lambda e: B - e * (B - T) / hi
    g = [f'<path d="M{L} {n1(y(k * st))}H{R}" stroke="{GRID}" stroke-width="1"/>' + text(L - 7, y(k * st) + 4, f"{k * st:g}", 11.5, MUT, anchor="end") for k in range(round(hi / st) + 1)]
    g += [f'<path d="M{L} {B}H{R}" stroke="{REF}" stroke-width="1"/>'] + [text(x(n), B + 17, f"{n} → {n - 1}", 11.5, MUT) for n in range(6, 0, -1)] + [text((L + R) / 2, B + 38, "Waters on Zn²⁺, before and after", 12, INK), text(2, 13, "Energy to remove one water (eV)", 12, INK, anchor="start")]
    g += [f'<circle cx="{n1(a)}" cy="32" r="5" fill="{c}"/>' + text(a + 10, 36, s, 11.5, INK, anchor="start") for a, c, s in ((L + 6, REF, "Water only"), (L + 106, ACC, "With one –COO⁻"))]
    said = []
    for (key, name, col, up) in (("바인더 없음", "Water only", REF, True), ("–COO⁻ 있음", "With one –COO⁻", ACC, False)):
        pts = [(n, e) for n, e in line[key] if e is not None]; g.append(f'<path d="M' + "L".join(f"{n1(x(n))} {n1(y(e))}" for n, e in pts) + f'" fill="none" stroke="{col}" stroke-width="2"/>')
        for n, e in pts:
            g.append(f'<g><title>{name}, {n} to {n - 1}: {e:.2f} eV</title><circle cx="{n1(x(n))}" cy="{n1(y(e))}" r="5" fill="{col}" stroke="#fff" stroke-width="2"/></g>' + text(x(n) - 5 * up, y(e) + (-11 if up else 20), f"{e:.2f}", 11.5, INK, True))
        said.append(f"{name}: " + ", ".join(f"{n} to {n - 1} waters {e:.2f}" for n, e in pts))
    return f'<div class="chart">{svg(W, H, "Energy to remove one water molecule from zinc without solvent, in eV. " + "; ".join(said) + ".", "".join(g))}</div>'


def fig_strip_first(starts=STARTS, where=None):
    """첫 단계의 차 (–COO⁻ 있음 − 물만) — 결과 전에 정한 다섯 가지 확인과 문턱."""
    t = strip_table(where); d = t["첫_단계의_차 (–COO⁻ 있음 − 없음)"]; thr = max(0.10, t["첫_단계_종의_가장_넓은_훑기_폭"])
    rows = [("In water", "energy", d["먼"]["물속E"]), ("In water", "free energy", d["먼"]["물속G"]), ("Smaller zinc", "radius 1.39 Å", d["먼"]["반지름E"]), ("Second method", "ωB97X-D4", d["먼"]["혼성E"]), ("Water stays near", "second shell", d["곁"]["물속E"])]
    if any(v is None for _, _, v in rows):
        raise Refuse("확인 값이 다 모이지 않았다")
    v = [z for _, _, z in rows] + [-thr, thr]; st = next(s for s in (0.1, 0.2, 0.5, 1.0) if (max(v) - min(v)) / s <= 5); lo, hi = st * math.floor(min(v) / st - 0.3), st * math.ceil(max(v) / st + 0.3)
    side = lambda z: "left" if (z - lo) / (hi - lo) > 0.72 else "right"
    return dots([(a, b, [("our", z, signed(z), side(z))]) for a, b, z in rows], lo, hi, [round(lo + st * i, 2) for i in range(round((hi - lo) / st) + 1)], "First water: with –COO⁻ minus water only (eV)",
                "Difference in the energy to remove the first water, with one carboxylate minus water only: " + "; ".join(f"{a} {b} {signed(z)} eV" for a, b, z in rows) + f". The threshold fixed before the calculation is ±{thr:.2f} eV.",
                (-thr, thr, f"too close to call, ±{thr:.2f} eV"), col=122)


BINDER = (("PAA –COO⁻", "PAA, –COO⁻", "Zn–O(–COO⁻)"), ("PAA –COOH", "PAA, –COOH", "Zn–O(–COOH)"), ("PVDF", "PVDF", "Zn–F"), ("셀룰로스", "Cellulose", "Zn–O(cellulose)"))      # 3 단계의 바인더 → 영어 이름 · 거리의 이름


def order_reading(where=None):
    """3 단계의 가장 새 판독 — 개정 10 의 확정 기록만 (zn_rules.accept). 가장 새것이 못 쓰게 된 것이면 앞의 것으로 물러서지 않고 멈춘다."""
    import zn_rank as R
    import zn_rules as Q
    try:
        r = Q.accept(newest(where or CHAINS, "zn_step3_reading_", ".json"), R.KIND)
    except Q.Refuse as x:
        raise Refuse(str(x))
    late = [k for k, x in r["바인더"].items() if "아직" in x]
    if late or any(p["말"] == "아직" for p in r["순서"]):                    # 아직 안 온 바인더를 '떨어졌다' 로 그리지 않는다
        raise Refuse(f"값이 다 모이지 않았다: {late}")
    if off := [k for k, x in r["바인더"].items() if x["토막"] and any(x[c] != x["배열"][x["토막"]][c] for c in (*R.K, "폭"))]:
        raise Refuse(f"{off[0]}: 고른 배열의 값과 바인더의 값이 다르다")
    return r


def chosen(folder, r, names):
    """그리거나 싣는 구조가 판독 r 이 고른 바로 그것인가 — INDEX.json 의 세트 · 이름표 · 잡 · 파일의 지문 (zn_chain.bound)."""
    import zn_chain as C
    import zn_rules as Q
    try:
        if names:                                                          # 빈 목록을 주면 zn_chain.bound 는 '다' 로 읽는다
            C.bound(folder, r, names)
    except Q.Refuse as x:
        raise Refuse(str(x))


def fig_binders(starts=STARTS, where=None, kept=None, s=19.5):
    """바인더의 원자 하나가 물 하나를 대신해 Zn²⁺ 에 붙은 구조 — 물속에서 이완 · 바인더마다 답이 된 것 · 모두 같은 눈금. 이완하면 떨어지는 바인더는 그릴 모양이 없어서 뺀다."""
    import zn_rank as R
    full, d, out = order_reading(where), newest(kept or KEPT, "zn_step3_relaxed_"), []; r = full["바인더"]; chosen(d, full, [R.cplx(x["토막"]) for x in r.values() if x["토막"]])
    W, H = 300, 226
    for ko, en, lab in BINDER:
        if not r[ko]["토막"]:
            continue
        nm = R.cplx(r[ko]["토막"]); at = load(nm, d); zn = next(p for e, p in at if e == "Zn"); C = [p for e, p in at if e == "C"]
        near = [(S.dist(p, zn), e, any(S.bonded(e, p, "C", c) for c in C)) for e, p in at if e in ("O", "F") and S.dist(p, zn) < S.CUT_FIRST]
        own = [(x, e) for x, e, b in near if b]
        if len(near) - len(own) != 5 or len(own) != 1 or own[0][1] != ("F" if ko == "PVDF" else "O"):
            raise Refuse(f"{nm}: 붙은 물 {len(near) - len(own)} · 바인더의 원자 {[e for _, e in own]} — 물 다섯과 바인더 하나가 아니다")
        P = place(at, VIEW.get("step3_" + nm) or best_view(at)); a, b, c, e = extent(P)
        if e - c > b - a:                                                 # 긴 쪽을 가로로
            P = [(k, (p[1], -p[0], p[2])) for k, p in P]; a, b, c, e = extent(P)
        if s * (b - a) > W - 6 or s * (e - c) > H - 6:
            raise Refuse(f"{nm}: 칸보다 크다 ({s * (b - a):.0f} × {s * (e - c):.0f} px)")
        dist = f"{own[0][0]:.2f} Å"
        out.append(f'<div class="mol">{svg(W, H, f"{en} on zinc with five waters, {lab} {dist}", centered(P, s, W / 2, H / 2))}<p class="mol-name">{en}</p><p class="mol-sub">{lab} <span class="nb">{dist}</span></p></div>')
    if not out:
        raise Refuse("붙은 채로 남은 바인더가 없다")
    return f'<div class="mol-grid{" three" if len(out) == 3 else ""}"{"" if len(out) == 3 else " style=" + chr(34) + "grid-template-columns: repeat(2, 1fr)" + chr(34)}>\n' + "\n".join(out) + "\n</div>\n" + legend(["Zn", "O", "C", "H"] + ["F"] * bool(r["PVDF"]["토막"]))


WAY = {"rr": "alternating groups", "mm": "groups on one side"}               # PAA 토막의 두 배열


def fig_against(starts=STARTS, where=None):
    """바인더로 물 하나를 바꾸는 자유 에너지를 PVDF 의 것과 견준 차 (음수 = PVDF 보다 유리하다) — 점은 그 차, 점 밑의 가는 줄은 확인마다 움직인 폭, 띠는 결과 전에 정한 '말하지 않는' 범위 (짝마다 다르다).
    채운 점은 확인을 다 넘어 순서를 말하는 짝뿐이다. 갈리지 않는 짝과 확인이 남은 짝은 회색 고리로 그리고 이름 밑에 그렇게 적는다. PAA 의 두 배열을 다 견줬으면 배열마다 한 줄이다. '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 종이 든 줄에는 별표를 단다.
    PVDF 가 이완에서 떨어졌으면 셀룰로스와 견준다. 확인마다의 차는 판독이 적은 것 (짝의 '확인' · 개정 10) 이고, 판독에 적힌 차와 바인더의 값이 서로 안 맞으면 그리지 않는다."""
    import zn_rank as R
    r = order_reading(where); t = r["바인더"]; ref = next((k for k in ("PVDF", "셀룰로스") if t[k]["토막"]), None); en = {k: e for k, e, _ in BINDER}
    if not ref:
        raise Refuse("견줄 바인더가 없다 (PVDF 도 셀룰로스도 떨어졌다)")
    got = []
    for ko, name, _ in BINDER:
        p = next((x for x in r["순서"] if {x["앞"], x["뒤"]} == {ko, ref}), None)
        if ko == ref or not t[ko]["토막"]:
            continue
        if p is None or p["차"] is None:
            raise Refuse(f"{ko} ↔ {ref}: 값이 다 모이지 않았다")
        sg, every = 1 if p["앞"] == ko else -1, p.get("배열마다") or [p]
        for e in every:
            a, b = e["토막"]
            if any(abs(e["차"][k] - (t[p["앞"]]["배열"][a][k] - t[p["뒤"]]["배열"][b][k])) > 1e-9 for k in R.K):
                raise Refuse(f"{ko} ↔ {ref}: 적힌 차와 바인더의 값이 다르다")
            if e["말"] not in (*R.WIN, "갈리지 않는다", R.LEFT):
                raise Refuse(f"{ko} ↔ {ref}: 모르는 말이다 ({e['말']})")
            v = [sg * x for _, x, _ in e["확인"] if x is not None]; state = "" if e["말"] in R.WIN else "one check left" if e["말"] == R.LEFT else "cannot tell"; turn = WAY[(a if sg > 0 else b)[4:6]] if len(every) > 1 else f"minus {en[ref]}"
            got.append((name + "*" * bool(R.marked(r, e["토막"])), (turn, state) if state else turn, sg * e["차"]["G"], min(v), max(v), e["문턱"], state))
    v = [y for g in got for y in (g[3], g[4], -g[5], g[5])]; st = next((s for s in (0.05, 0.1, 0.2, 0.5, 1.0, 2.0) if (max(v) - min(v)) / s <= 5.5), None)
    if st is None:
        raise Refuse(f"값이 {min(v):.1f} 에서 {max(v):.1f} eV 까지 벌어졌다 — 손으로 본다")
    lo, hi = st * math.floor(min(v) / st - 0.25), st * math.ceil(max(v) / st + 0.25); col = 120
    px = lambda z: col + (z - lo) * (390 - col) / (hi - lo); hits = lambda z, w, s: (lambda a, b: a < col + 2 or b > 396 or a < px(w) + 2 and b > px(-w) - 2)(*((px(z) + 9, px(z) + 52) if s == "right" else (px(z) - 52, px(z) - 9)))
    side = lambda z, w: next((s for s in (("left", "right") if z < 0 else ("right", "left")) if not hits(z, w, s)), "right" if px(z) < 250 else "left")      # 숫자가 띠와 축 끝을 피하는 쪽 (띠 안에 든 점은 넓은 쪽)
    return dots([(n, sub, [("ok", -w, w), ("spread", a, b), ("was" if state else "our", g, signed(g), side(g, w))]) for n, sub, g, a, b, w, state in got], lo, hi, [round(lo + st * i, 2) for i in range(round((hi - lo) / st) + 1)], f"Water exchange, difference from {en[ref]} (eV)",
                f"Free energy of replacing one water on zinc by a binder, minus the same energy for {en[ref]}: " + "; ".join(f"{n}{'' if sub == f'minus {en[ref]}' else ', ' + (sub[0] + ', ' + sub[1] if isinstance(sub, tuple) else sub)} {signed(g)} eV, {signed(a)} to {signed(b)} over the checks, too close to call within {w:.2f} eV" for n, sub, g, a, b, w, _ in got) + ".", col=col,
                key=(("our", "Passed every check"), ("was", "No order claimed")) if any(g[6] for g in got) else (), note="* a lower-energy shape may remain for one of the molecules" if any(g[0].endswith("*") for g in got) else "")


HOLD = (("pvdf", "PVDF", ""), ("paa3rr_h", "PAA, –COOH", ""), ("paa3rr_m", "PAA, –COO⁻", ""), ("zn_paa3rr_m", "PAA, –COO⁻", "with Zn²⁺"), ("cell", "Cellulose", ""))      # 6 단계의 토막 → 영어 이름 두 줄
HALO = {"i3": "I₃⁻", "i2": "I₂"}


def iodine_reading(where=None, whole=False):
    """6 단계의 가장 새 판독 — 개정 10 의 확정 기록만. whole = 판독 전체 (아니면 {(요오드종, 토막): 줄})."""
    import zn_iodine as I
    import zn_rules as Q
    try:
        r = Q.accept(newest(where or CHAINS, "zn_step6_reading_", ".json"), I.KIND)      # 개정 10 의 확정 기록만
    except Q.Refuse as x:
        raise Refuse(str(x))
    return r if whole else {(t["X"], t["토막"]): t for t in r["토막"]}


def star6(t, en):
    """토막의 이름 — '더 낮은 꼴이 남아 있을 수 있다' 가 붙은 줄이면 별표를 단다 (규칙 8: 그 종이 든 모든 그림과 표에)."""
    return en + "*" * bool(t["표지"])


def fig_touch(x, where=None, kept=None, most=19.5):
    """요오드종 x 가 토막에 닿은 구조 — 물속에서 이완 · 토막마다 답이 된 것 · 모두 같은 눈금 (칸에 다 들어가는 가장 큰 것). 떨어진 토막은 그릴 모양이 없어서, 보류인 토막은 값이 없어서 뺀다."""
    import zn_iodine as I
    r, d, got = iodine_reading(where), newest(kept or KEPT, "zn_step6_relaxed_"), []
    W, H = 300, 226; near = {"H (O–H)": "I···H–O", "H (C–H)": "I···H–C", "O": "I···O", "C": "I···C", "F": "I···F", "Zn": "I···Zn"}; chosen(d, iodine_reading(where, whole=True), [f"{x}_{p}" for p, _, _ in HOLD if "없음" not in r[x, p]["결합"]])
    for p, en, more in HOLD:
        b = r[x, p]["결합"]
        if "없음" in b:
            continue
        nm = f"{x}_{p}"; at = load(nm, d, 2); f = I.facts(at); k, v = next(iter(f["닿은_원자_Å"].items()))
        if I.shape(at) != I.parse(nm)["main"]:
            raise Refuse(f"{nm}: 꼴이 {I.shape(at)} — 닿은 모양이 아니다")
        if f["닿은_원자_Å"] != b["요오드"]["닿은_원자_Å"]:
            raise Refuse(f"{nm}: 남긴 구조의 거리가 판독의 것과 다르다")
        P = place(at, VIEW.get("step6_" + nm) or best_view(at)); a, b_, c, e = extent(P)
        if e - c > b_ - a:                                                # 긴 쪽을 가로로
            P = [(q, (y[1], -y[0], y[2])) for q, y in P]; a, b_, c, e = extent(P)
        got.append((star6(r[x, p], en + (" " + more if more else "")), near[k], f"{v:.2f} Å", P, min((W - 6) / (b_ - a), (H - 6) / (e - c)), {q for q, _ in at}))
    if not got:
        raise Refuse(f"{HALO[x]} 가 닿은 채로 남은 토막이 없다")
    s, out = min(most, *(g[4] for g in got)), []
    for en, k, v, P, _, _ in got:
        out.append(f'<div class="mol">{svg(W, H, f"{HALO[x]} next to {en}, closest contact {k} {v}", centered(P, s, W / 2, H / 2))}<p class="mol-name">{en}</p><p class="mol-sub">{k} <span class="nb">{v}</span></p></div>')
    return '<div class="mol-grid three">\n' + "\n".join(out) + "\n</div>\n" + legend([e for e in ("I", "Zn", "O", "C", "H", "F") if any(e in g[5] for g in got)])


def fig_held(x, where=None):
    """요오드종 x 가 토막에 닿을 때의 에너지 (채운 점) 와 1 M 자유 에너지 (빈 고리) — 음수면 닿은 쪽이 낮다. 띠는 결과 전에 정한 '말하지 않는' 범위 (토막마다 다르다). 떨어졌거나 보류인 토막은 뺀다.
    색이 있는 점은 확인을 다 넘어 유리하다 · 불리하다고 말하는 접촉뿐이다. 가르지 못한 것은 회색 점으로 그리고 이름 밑에 그렇게 적는다 (띠 밖에 있어도 다른 확인에서 막힌 것이 있다)."""
    import zn_iodine as I
    r = iodine_reading(where); got = [(en if more else star6(r[x, p], en), more and star6(r[x, p], more), r[x, p]) for p, en, more in HOLD if "없음" not in r[x, p]["결합"]]
    if not got:
        raise Refuse(f"{HALO[x]} 가 닿은 채로 남은 토막이 없다")
    v = [z for _, _, t in got for z in (t["결합"]["E"], t["결합"]["G"], -t["문턱"], t["문턱"])]; st = next((s for s in (0.05, 0.1, 0.2, 0.5, 1.0) if (max(v) - min(v)) / s <= 6), None)
    if st is None:
        raise Refuse(f"{HALO[x]}: 값이 {min(v):.1f} 에서 {max(v):.1f} eV 까지 벌어졌다 — 손으로 본다")
    lo, hi = st * math.floor(min(v) / st - 0.7), st * math.ceil(max(v) / st + 0.7)
    rows = []
    for en, more, t in got:
        E, G, w = t["결합"]["E"], t["결합"]["G"], t["문턱"]; a, b = ("left", "right") if E <= G else ("right", "left")
        said = t["말"] in (I.GOOD, I.BAD); rows.append((en, more if said else (more, "no claim") if more else "no claim", [("ok", -w, w), ("link", min(E, G), max(E, G), *(() if said else ("ref",))), ("our" if said else "ref", E, signed(E), a), ("was", G, signed(G), b)]))
    return dots(rows, lo, hi, [round(lo + st * i, 2) for i in range(round((hi - lo) / st) + 1)], f"Change when {HALO[x]} touches the binder (eV)",
                f"Energy and free energy change when {HALO[x]} touches a binder fragment in water: " + "; ".join(f"{en}{' ' + more if more else ''} {signed(t['결합']['E'])} and {signed(t['결합']['G'])} eV, too close to call within {t['문턱']:.2f} eV{'' if t['말'] in (I.GOOD, I.BAD) else ', no claim'}" for en, more, t in got) + ".",
                col=104, key=(("our" if any(t["말"] in (I.GOOD, I.BAD) for *_, t in got) else "ref", "Energy"), ("was", "Free energy at 1 M")), halo=True)


FIGS = {"touch_iodide": lambda starts=STARTS: fig_touch("i3"), "touch_iodine": lambda starts=STARTS: fig_touch("i2"), "held_iodide": lambda starts=STARTS: fig_held("i3"), "held_iodine": lambda starts=STARTS: fig_held("i2"),
        "binders": fig_binders, "against": fig_against, "stripped": fig_stripped, "strip_steps": fig_strip_steps, "strip_first": fig_strip_first, "molecules": fig_molecules, "exchange": fig_exchange, "modes": fig_modes, "relaxed": fig_relaxed, "exchange_gate": fig_exchange_gate,
        "cell": fig_cell, "bound": fig_bound, "twice": fig_twice,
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
    ok(not any(re.search("[\u1100-\u11ff\u3130-\u318f\uac00-\ud7a3]", f()) for k, f in FIGS.items() if k not in ("chain", "grown", "stripped", "strip_steps", "strip_first", "binders", "against", "touch_iodide", "touch_iodine", "held_iodide", "held_iodine")), "그림 글자는 영어뿐이다 (한글 없음)")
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
        import zn_chain as C
        import zn_rules as Q
        ex, i3 = {1: (0.10, -0.50), 2: (0.06, -0.44), 3: (0.03, -0.41)}, {1: (-0.13, 0.04), 2: (-0.14, 0.03), 3: (-0.28, None)}; one = {n: Q.seal_of(n) for n in list(Q.CHAIN_SETS)[:1]}
        store = lambda x, seal=True: json.dump(Q.close(x, C.KIND, one) if seal else x, open(os.path.join(tmp, "zn_step2_chain_reading_2026_01_01.json"), "w", encoding="utf-8"))

        def put_chain(i3=i3, d=0.0, last="하나만 붙음"):
            t = {f"사슬 {n} {s}": {"교환_ΔG": ex[n][k], "I3_결합_E": i3[n][k]} for n in ex for k, s in enumerate(("–COOH", "–COO⁻"))}
            say = {"교환 ΔG –COOH": -0.03 + d, "교환 ΔG –COO⁻": 0.03, "차": 0.06, "I₃⁻ –COOH": i3[3][0] - i3[2][0], "I₃⁻ –COO⁻": last if None in (i3[2][1], i3[3][1]) else i3[3][1] - i3[2][1]}
            store({"표_eV": t, "변화_2→3_eV": say}); return {"표_eV": t, "변화_2→3_eV": say}
        ok(refused(lambda: fig_chain(where=tmp), "아직 없다"), "⛔음성: 판독 파일이 없으면 그리지 않는다")
        store(put_chain(), False); ok(refused(lambda: fig_chain(where=tmp), "확정 기록이 아니다"), "⛔음성: 확정 기록이 아닌 판독이면 그리지 않는다")
        put_chain()
        c = fig_chain(where=tmp)
        ok([round(value(c, v, -0.2, 0.15), 2) for v in spots(c, ACC)] == [-0.03, 0.03, 0.06, -0.14] and [round(value(c, v, -0.2, 0.15), 2) for v in rings(c)] == [-0.04, 0.06, 0.10, -0.01, -0.01] and not spots(c, REF) and "−0.140" in c and "one length only" in c
           and not re.search("[\u3130-\u318f\uac00-\ud7a3]", c), "사슬 그림: 점 아홉이 제 값의 자리에 있다 · 한쪽만 붙은 것은 점을 안 찍고 글로 적는다 · 한글 없음")
        ok(all(inside(t) for t in (c, e2, w1)) and ">0.15</text>" in c, "점 그림 셋: 축의 숫자가 그림 밖으로 안 나간다")
        z = [float(v) for v in re.search(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', c).groups()]
        ok(abs(value(c, z[0], -0.2, 0.15) + 0.05) < 1e-3 and abs(value(c, z[0] + z[1], -0.2, 0.15) - 0.05) < 1e-3, "사슬 그림: 문턱 ±0.05 가 제자리다")
        import random
        rg, hit = random.Random(7), 0                           # 아무 값이나 넣어도 숫자가 앞 값의 고리 · 축 끝 · 왼쪽 이름을 덮지 않는다
        for _ in range(150):
            w = rg.choice((0.01, 0.03, 0.06, 0.12, 0.4)); ex2, i32 = {n: (rg.gauss(0, w), rg.gauss(0, w)) for n in ex}, {n: (rg.gauss(0, w), rg.gauss(0, w)) for n in ex}
            m2 = [ex2[3][0] - ex2[2][0], ex2[3][1] - ex2[2][1]]; m2 += [m2[1] - m2[0], i32[3][0] - i32[2][0], i32[3][1] - i32[2][1]]
            store({"표_eV": {f"사슬 {n} {s}": {"교환_ΔG": ex2[n][k], "I3_결합_E": i32[n][k]} for n in ex2 for k, s in enumerate(("–COOH", "–COO⁻"))}, "변화_2→3_eV": dict(zip("가나다라마", m2))})
            q = fig_chain(where=tmp); P = lambda look: {float(b): float(a) for a, b in re.findall(rf'<circle cx="([\d.]+)" cy="([\d.]+)" {look}', q) if float(b) > 20}
            ring, dot = P('r="8" fill="none"'), P(f'r="6" fill="{ACC}"')
            for x_, y_, an, s_ in re.findall(r'<text [^>]*?x="([\d.]+)" y="([\d.]+)" text-anchor="(start|end)" font-size="12.5"[^>]*>([−+]?\d\.\d{3})</text>', q):
                y_, x_ = float(y_) - 4.5, float(x_); u_, v_ = (x_, x_ + 44) if an == "start" else (x_ - 44, x_)
                hit += u_ >= 128 and v_ <= 396 and not (u_ < ring[y_] + 9 and v_ > ring[y_] - 9) and abs(abs(x_ - dot[y_]) - 11) < 0.11
        ok(hit == 750, f"사슬 그림: 숫자가 앞 값의 고리나 축 끝을 덮지 않는다 ({hit}/750)")
        put_chain({**i3, 2: (-0.14, None)}, last="둘 다 안 붙음")
        ok("not bound" in fig_chain(where=tmp), "사슬 그림: 둘 다 안 붙은 것도 글로 적는다")
        import zn_rules as RULES
        z_ = put_chain(); plain = fig_chain(where=tmp); store({**z_, "표지": {RULES.LOWER: {"i3_paa3rr_h": "까닭", "paa1_m": "까닭"}}}); c7 = fig_chain(where=tmp)
        ok("*" not in plain and c7.count("*</text>") == 1 and "* a lower-energy shape may remain" in c7 and float(re.search(r'viewBox="0 0 400 (\d+)"', c7).group(1)) == float(re.search(r'viewBox="0 0 400 (\d+)"', plain).group(1)) + 18, "사슬 그림: 표지가 붙은 종이 든 줄의 숫자에만 별표와 뜻 한 줄 (이번에 견준 두 길이의 종만)")
        put_chain(d=0.01)
        ok(refused(lambda: fig_chain(where=tmp), "다르다"), "⛔음성: 판독에 적힌 변화가 표의 값과 다르면 그리지 않는다")
        q4 = put_chain(); q4["표_eV"].update({f"사슬 4 {s}": {"교환_ΔG": (0.05, -0.40)[k], "I3_결합_E": (-0.27, None)[k]} for k, s in enumerate(("–COOH", "–COO⁻"))}); say4 = dict(zip("가나다라마", (0.02, 0.01, -0.01, 0.01, "둘 다 안 붙음")))
        store({**q4, "변화_3→4_eV": say4}); c4 = fig_chain(where=tmp); z4 = [float(v) for v in re.search(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', c4).groups()]; at4 = lambda L_: [round((v - z4[0]) / z4[1] * 0.1 - 0.05, 2) for v in L_]
        ok("2 to 3 units" in c4 and "3 to 4 units" in c4 and "1 to 2 units" not in c4 and "grows from 3 to 4 units" in c4 and "+0.020" in c4 and "−0.010" in c4 and "not bound" in c4 and "−0.140" not in c4 and at4(spots(c4, ACC)) == [0.02, 0.01, -0.01, 0.01] and at4(rings(c4)) == [-0.03, 0.03, 0.06, -0.14], f"사슬 그림: 넷까지 읽은 판독이면 점은 3 → 4 · 고리는 2 → 3 이고 제자리에 있다 ({at4(spots(c4, ACC))} · {at4(rings(c4))})")
        store({**q4, "변화_3→4_eV": {**say4, "가": 0.03}}); ok(refused(lambda: fig_chain(where=tmp), "3 → 4 의 변화"), "⛔음성: 3 → 4 의 변화가 표의 값과 다르면 그리지 않는다")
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
        shutil.copy(src(("zn_step2g_2026_12_31", "starts", "zn_paa4rrr_m__A13.xyz")), os.path.join(put_in, "zn_paa4rrr_m.xyz")); u4 = fig_grown(where=tmp); p4 = u4.split('class="mol"')[1:]; atoms_ = [len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', x)) for x in p4]
        rad = lambda x: max(float(r_) for r_ in re.findall(r'<circle cx="[^"]+" cy="[^"]+" r="([\d.]+)"', x)); scale = [rad(x) / rad(y) for x, y in zip(p4, part)]
        ok(atoms_ == [29, 38, 47, 56] and [re.search(r'mol-name">([^<]+)<', x)[1] for x in p4] == ["One unit", "Two units", "Three units", "Four units"] and 'class="mol-grid" style="grid-template-columns: repeat(2,' in u4 and 'class="mol-grid three">' in u and max(scale) - min(scale) < 0.02 and 0.7 < scale[0] < 1, f"길어지는 사슬: 사슬 4 의 구조가 있으면 네 칸 · 넷을 같은 눈금으로 줄여 칸에 넣는다 ({scale[0]:.2f} 배)")
        os.remove(os.path.join(put_in, "zn_paa4rrr_m.xyz")); ok(fig_grown(where=tmp) == u, "길어지는 사슬: 넷째 구조가 없으면 세 칸 그대로다")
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
    with tempfile.TemporaryDirectory() as tmp:                # 4 단계 — 물을 하나씩 떼기 (만든 판독 · 봉인한 시작 구조)
        import copy
        import json
        import shutil
        ok(refused(lambda: fig_strip_steps(where=tmp), "아직 없다") and refused(lambda: fig_stripped(where=tmp), "아직 없다"), "⛔음성: 4 단계의 판독과 구조가 없으면 그리지 않는다")
        gw, gc = [1.25, 1.31, 1.92, 2.58, 3.93, 4.41], [0.74, 0.88, 1.31, 1.72, 2.36]
        T0 = {"먼": [{"줄": a, "물": [n0 - i, n0 - i - 1], "기체E": e} for a, n0, g_ in (("바인더 없음", 6, gw), ("–COO⁻ 있음", 5, gc)) for i, e in enumerate(g_)],
              "첫_단계의_차 (–COO⁻ 있음 − 없음)": {"먼": {"물속E": -0.22, "물속G": -0.17, "반지름E": 0.05, "혼성E": -0.31}, "곁": {"물속E": -0.11}}, "첫_단계_종의_가장_넓은_훑기_폭": 0.02}

        def put_strip(change=lambda t_: None, day="2026_01_01"):
            t_ = copy.deepcopy(T0); change(t_)
            json.dump({"표": t_}, open(os.path.join(tmp, f"zn_step4_reading_{day}.json"), "w", encoding="utf-8"), ensure_ascii=False)
        han = lambda x: re.search("[\u3130-\u318f\uac00-\ud7a3]", x)
        put_strip()
        s1 = fig_strip_steps(where=tmp)
        dot_ = lambda x, col: [(float(a), float(b)) for a, b in re.findall(rf'<circle cx="([\d.]+)" cy="([\d.]+)" r="5" fill="{col}" stroke', x)]
        y_ = lambda x: {float(m[1]): float(m[0]) - 4 for m in re.findall(r'<text x="39[\d.]*" y="([\d.]+)" text-anchor="end"[^>]*>([\d.]+)</text>', x)}
        ax = y_(s1); one_ = (ax[0.0] - ax[5.0]) / 5
        ok([round((ax[0.0] - b) / one_, 2) for _, b in dot_(s1, REF)] == gw and [round((ax[0.0] - b) / one_, 2) for _, b in dot_(s1, ACC)] == gc and dot_(s1, REF)[1][0] == dot_(s1, ACC)[0][0] and not han(s1), "단계 그림: 점 열하나가 제 값의 자리에 있다 · 같은 물의 수는 같은 자리 · 한글 없음")
        put_strip(lambda t_: t_["먼"][8].update(기체E=None))
        s2 = fig_strip_steps(where=tmp)
        ok(len(dot_(s2, ACC)) == 4 and len(dot_(s2, REF)) == 6 and "None" not in s2, "단계 그림: 빈 칸은 점을 안 찍는다")
        put_strip(lambda t_: t_["먼"][0].update(기체E=-0.1))
        ok(refused(lambda: fig_strip_steps(where=tmp), "음수"), "⛔음성: 떼는 에너지가 음수면 그리지 않는다")
        put_strip(lambda t_: t_["먼"].pop(3))
        ok(refused(lambda: fig_strip_steps(where=tmp), "차례가 다르다"), "⛔음성: 단계가 빠진 판독은 그리지 않는다")
        put_strip(lambda t_: t_["첫_단계의_차 (–COO⁻ 있음 − 없음)"]["먼"].update(혼성E=None))
        ok(refused(lambda: fig_strip_first(where=tmp), "모이지 않았다"), "⛔음성: 확인 값이 빠지면 첫 단계 그림을 그리지 않는다")

        def band_(x, px0=122):
            tk = [(float(a), float(b.replace("−", "-"))) for a, b in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="middle"[^>]*>(−?[\d.]+)</text>', x)][:3]
            a_ = (tk[1][1] - tk[0][1]) / (tk[1][0] - tk[0][0]); at_ = lambda p_: round(tk[0][1] + (p_ - tk[0][0]) * a_, 2)
            z_ = [float(v) for v in re.search(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', x).groups()]
            return [at_(z_[0]), at_(z_[0] + z_[1])], [at_(v) for v in spots(x, ACC)]
        put_strip()
        ok(band_(fig_strip_first(where=tmp)) == ([-0.1, 0.1], [-0.22, -0.17, 0.05, -0.31, -0.11]) and not han(fig_strip_first(where=tmp)), "첫 단계 그림: 다섯 점이 제 값의 자리에 있다 · 문턱 ±0.10")
        put_strip(lambda t_: t_.update(첫_단계_종의_가장_넓은_훑기_폭=0.16))
        s3 = fig_strip_first(where=tmp)
        ok(band_(s3)[0] == [-0.16, 0.16] and "±0.16 eV" in s3, "첫 단계 그림: 훑기 폭이 0.10 을 넘으면 그 폭이 문턱이다")
        put_strip(lambda t_: t_["첫_단계의_차 (–COO⁻ 있음 − 없음)"]["먼"].update(물속E=-0.9), day="2025_12_31")
        ok(fig_strip_first(where=tmp) == s3, "4 단계: 판독이 둘이면 가장 새것을 쓴다")
        k4, src4 = os.path.join(tmp, "zn_step4_relaxed_2026_01_01"), os.path.join(REPO, "db", "inputs", "zn_step4_2026_12_28", "starts")
        os.makedirs(k4)
        for nm, *_ in STRIP:
            shutil.copy(os.path.join(src4, sorted(x for x in os.listdir(src4) if x.startswith(nm + "__"))[0]), os.path.join(k4, nm + ".xyz"))
        u4 = fig_stripped(where=tmp); part = u4.split('class="mol"')[1:]
        ok([len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', x)) for x in part] == [len(S.read_xyz(os.path.join(k4, nm + ".xyz"))) for nm, *_ in STRIP] == [19, 13, 7, 29, 23, 17] and u4 == fig_stripped(where=tmp) and not han(u4), "물이 줄어드는 그림: 칸마다 원자 수가 맞는다 · 늘 같은 그림 · 한글 없음")
        near = []
        for nm, _, (_, acid) in STRIP:
            q_ = S.read_xyz(os.path.join(k4, nm + ".xyz")); z_ = next(p for e, p in q_ if e == "Zn"); C_ = [p for e, p in q_ if e == "C"]
            d_ = [[S.dist(p, z_) for e, p in q_ if e == "O" and S.dist(p, z_) < 2.6 and (min((S.dist(p, c_) for c_ in C_), default=9) < 1.6) == own] for own in (False, True)]
            near.append([f"{min(v):.2f} Å" if f"{min(v):.2f}" == f"{max(v):.2f}" else f"{min(v):.2f}–{max(v):.2f} Å" for v in d_ if v])
        ok([re.findall(r'class="nb">([^<]+)<', x) for x in part] == near and [len(x) for x in near] == [1, 1, 1, 2, 2, 2], "물이 줄어드는 그림: 거리는 구조에서 잰 값이다")
        shutil.copy(os.path.join(k4, "w6.xyz"), os.path.join(k4, "w4.xyz"))
        ok(refused(lambda: fig_stripped(where=tmp), "이름표와 다르다"), "⛔음성: 물이 여섯인 구조를 '물 넷' 으로 그리지 않는다")
    # 3 단계 — 바인더 넷의 모양 · PVDF 와 견준 차
    with tempfile.TemporaryDirectory() as tmp:
        import zn_rank as R
        k3 = os.path.join(tmp, "zn_step3_relaxed_2026_01_01"); R.toy_kept(k3)

        def put3(day="2026_01_01", change=None, **k):
            r_ = R.toy_closed(change, **k); json.dump(r_, open(os.path.join(tmp, f"zn_step3_reading_{day}.json"), "w", encoding="utf-8"), ensure_ascii=False); return r_

        def rows_(x):
            """그린 자리에서 되읽은 줄마다의 [점, 가는 줄의 두 끝, 띠의 두 끝] (eV). 맨 끝의 숫자는 폭 안으로 당겨 적어서 자로 쓰지 않는다."""
            tk = [(float(a), float(b.replace("−", "-"))) for a, b in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="middle"[^>]*>(−?[\d.]+)</text>', x)]; b_ = (tk[-2][1] - tk[0][1]) / (tk[-2][0] - tk[0][0]); at_ = lambda p_: round(tk[0][1] + (float(p_) - tk[0][0]) * b_, 2)      # noqa: E731
            dots_ = re.findall(rf'<circle cx="([\d.]+)" cy="[\d.]+" r="(?:6" fill="{ACC}"|8" fill="none")', x); band_ = re.findall(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', x); line_ = re.findall(r'<path d="M([\d.]+) [\d.]+v6M\1 [\d.]+H([\d.]+)M\2 [\d.]+v6"', x)
            return [[at_(d_), at_(l_[0]), at_(l_[1]), at_(b0), at_(float(b0) + float(b1))] for d_, l_, (b0, b1) in zip(dots_, line_, band_)]
        put3(five={"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}); a1, u1 = fig_against(where=tmp), fig_binders(where=tmp, kept=tmp); u2 = fig_binders(where=tmp, kept=tmp); near_ = lambda x, y: len(x) == len(y) and all(abs(p - q) <= 0.011 for l_, m_ in zip(x, y) for p, q in zip(l_, m_))      # noqa: E731
        ok(near_(rows_(a1), [[-0.80, -1.18, -0.42, -0.10, 0.10], [-0.30, -0.40, -0.30, -0.05, 0.05], [-0.23, -0.23, -0.20, -0.05, 0.05]]) and [w in a1 for w in ("PAA, –COO⁻", "PAA, –COOH", "Cellulose", "minus PVDF", "−0.80")] == [True] * 5 and not han(a1) and a1 == fig_against(where=tmp), "견준 그림: 점 · 확인마다 움직인 폭 · 말하지 않는 띠가 제 값의 자리에 있다 · 늘 같은 그림 · 한글 없음")
        full_ = lambda x: (len(re.findall(rf'r="6" fill="{ACC}"', x)), len(re.findall('r="8" fill="none"', x)), x.count(">cannot tell<"), x.count(">one check left<"), x.count(">No order claimed<")); all5 = {"PAA –COO⁻": -0.4, "PAA –COOH": 0.0, "PVDF": 0.4, "셀룰로스": 0.2}; s1 = full_(a1)      # noqa: E731
        put3(five={**all5, "PVDF": None}); a5 = fig_against(where=tmp); ok(near_(rows_(a5), [[-0.80, -1.18, -0.42, -0.10, 0.10], [-0.30, -0.30, -0.30, -0.05, 0.05], [-0.23, -0.23, -0.23, -0.05, 0.05]]), "견준 그림: 여섯째 확인의 모양이 안 남았으면 그 확인은 가는 줄에 넣지 않는다")
        put3(); a6 = fig_against(where=tmp); put3(five=all5, acid={"e": 0.284, "other": 0.025}, low=("cell_w5",)); a7 = fig_against(where=tmp)
        ok((s1, full_(a5), full_(a6)) == ((3, 0, 0, 0, 0), (0, 3, 3, 0, 1), (0, 3, 0, 3, 1)), f"견준 그림: 채운 점은 확인을 다 넘은 짝뿐 · 갈리지 않는 짝과 확인이 남은 짝은 회색 고리에 그 말이 붙는다 {(s1, full_(a5), full_(a6))}")
        ok(full_(a7) == (3, 1, 1, 0, 1) and a7.count(">alternating groups<") == 1 and a7.count(">groups on one side<") == 1 and len(rows_(a7)) == 4 and near_([[x[0]] for x in rows_(a7)], [[-0.80], [-0.07], [-0.04], [-0.23]]) and a7.count(">Cellulose*<") == 1 and "* a lower-energy shape may remain" in a7 and "*" not in a1, "견준 그림: 두 배열의 답이 갈리면 배열마다 한 줄 · 표지가 붙은 종이 든 줄에만 별표와 그 뜻")
        put3(five=all5, coo={"e": -14.0}); ok(refused(lambda: fig_against(where=tmp), "벌어졌다"), "⛔음성: 축에 못 담을 만큼 벌어진 값은 그리지 않고 멈춘다")
        import zn_rules as Q0
        for w_, f_ in (("확정 기록이 아니다", lambda d_: d_.pop("확정")), ("못 쓰게 된", lambda d_: d_.update(무효={"까닭": "x"})), ("지문이 다르다", lambda d_: d_["바인더"]["PVDF"].update(폭=9.0))):
            put3(five=all5); g_ = os.path.join(tmp, "zn_step3_reading_2026_01_01.json"); d_ = json.load(open(g_, encoding="utf-8")); f_(d_); Q0.dump(g_, d_); put3(day="2025_12_31", five=all5); ok(refused(lambda: fig_against(where=tmp), w_) and refused(lambda: fig_binders(where=tmp, kept=tmp), w_), f"⛔음성: {w_} — 앞의 멀쩡한 판독으로 물러서지 않고 멈춘다")
        import zn_search as ZS
        ok(II_CUT == ZS.I_I_MAX, "이어진 요오드 사이의 문턱은 훑기 도구의 것과 같다")
        put3(cell={"e": 0.60}); ok(near_([rows_(fig_against(where=tmp))[2]], [[0.25, 0.25, 0.25, -0.05, 0.05]]), "견준 그림: 판독에 PVDF 가 앞에 적힌 짝은 부호를 뒤집는다 (셀룰로스가 불리하면 양수)")
        put3(acid={"w": 0.13}); ok(rows_(fig_against(where=tmp))[1][3:] == [-0.14, 0.14], "견준 그림: 훑기 폭이 넓은 짝은 그 차의 폭 (네 종의 것을 모은 것) 이 띠다")
        put3(day="2025_12_31"); ok(rows_(fig_against(where=tmp))[1][3:] == [-0.14, 0.14], "3 단계: 판독이 둘이면 가장 새것을 쓴다")
        put3(gone=("pvdf",)); a2 = fig_against(where=tmp)
        ok(near_(rows_(a2), [[-0.57, -0.95, -0.19, -0.10, 0.10], [-0.07, -0.07, -0.07, -0.05, 0.05]]) and "minus cellulose" in a2.lower() and "PVDF" not in a2, "견준 그림: PVDF 가 이완에서 떨어졌으면 셀룰로스와 견준다")
        part = u1.split('class="mol"')[1:]; want_ = [len(S.read_xyz(os.path.join(k3, n_ + ".xyz"))) for n_ in ("zn_paa3rr_m", "zn_paa3rr_h", "pvdf_w5", "cell_w5")]
        ok([len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', x)) for x in part] == want_ == [47, 48, 39, 67] and u1 == u2 and [re.search(r'mol-sub">([^ ]+) ', x)[1] for x in part] == ["Zn–O(–COO⁻)", "Zn–O(–COOH)", "Zn–F", "Zn–O(cellulose)"] and not han(u1), "바인더의 모양: 칸마다 원자 수와 이름표가 맞는다 · 늘 같은 그림 · 한글 없음")
        near_z = []
        for n_ in ("zn_paa3rr_m", "zn_paa3rr_h", "pvdf_w5", "cell_w5"):
            q_ = S.read_xyz(os.path.join(k3, n_ + ".xyz")); z_ = next(p for e, p in q_ if e == "Zn"); C_ = [p for e, p in q_ if e == "C"]
            near_z.append(f"{min(S.dist(p, z_) for e, p in q_ if e == ('F' if n_ == 'pvdf_w5' else 'O') and min(S.dist(p, c_) for c_ in C_) < 1.6):.2f} Å")
        ok([re.search(r'class="nb">([^<]+)<', x)[1] for x in part] == near_z, "바인더의 모양: 거리는 구조에서 잰 바인더 원자의 것이다")
        el_ = lambda x: re.findall(r"</svg>\s*([A-Z][a-z]?)\s*</span>", x)      # noqa: E731
        ok(el_(u1) == ["Zn", "O", "C", "H", "F"] and el_(fig_binders(where=tmp, kept=tmp)) == ["Zn", "O", "C", "H"], "바인더의 모양: 원소의 이름표에 F 는 PVDF 가 있을 때만")
        ok(refused(lambda: fig_binders(where=tmp, kept=tmp, s=40), "칸보다 크다"), "⛔음성: 칸을 넘는 그림은 그리지 않는다")
        ok("PVDF" not in fig_binders(where=tmp, kept=tmp) and ' three"' in fig_binders(where=tmp, kept=tmp), "바인더의 모양: 떨어진 바인더의 칸은 없다")
        put3(gone=("pvdf", "cell")); ok(refused(lambda: fig_against(where=tmp), "견줄 바인더가 없다"), "⛔음성: 견줄 바인더가 없으면 그리지 않는다")
        put3(hole=("cell",)); ok(refused(lambda: fig_against(where=tmp), "모이지 않았다"), "⛔음성: 덜 모인 판독은 그리지 않는다")
        ok(refused(lambda: fig_binders(where=tmp, kept=tmp), "모이지 않았다"), "⛔음성: 덜 모인 판독이면 모양도 그리지 않는다 ('떨어졌다' 와 다르다)")
        put3(change=lambda r_: r_["순서"][1].update(차=None)); ok(refused(lambda: fig_against(where=tmp), "모이지 않았다"), "⛔음성: 짝의 차가 비어 있으면 그리지 않는다")
        put3(change=lambda r_: r_["바인더"]["PVDF"].update(G=0.0)); ok(refused(lambda: fig_against(where=tmp), "바인더의 값이 다르다"), "⛔음성: 적힌 차와 바인더의 값이 다르면 그리지 않는다")
        put3(); ix_ = os.path.join(k3, "INDEX.json"); i0_ = json.load(open(ix_, encoding="utf-8")); shutil.copy(os.path.join(k3, "zn_paa3rr_h.xyz"), os.path.join(k3, "pvdf_w5.xyz")); r1_ = refused(lambda: fig_binders(where=tmp, kept=tmp), "지문과 다르다"); i1_ = copy.deepcopy(i0_); i1_["종"]["pvdf_w5"]["파일_sha256"] = i0_["종"]["zn_paa3rr_h"]["파일_sha256"]; json.dump(i1_, open(ix_, "w", encoding="utf-8")); ok(r1_ and refused(lambda: fig_binders(where=tmp, kept=tmp), "물 다섯과 바인더 하나가 아니다"), "⛔음성: 기록과 다른 구조 파일 · 산소로 붙은 구조를 PVDF 라고 그리지 않는다")
        for c_ in ({"이름표": "B7"}, {"세트": "zn_step3d_2099_01_01"}, {"잡": "zn_paa3rr_m__A1_po"}):
            i2_ = copy.deepcopy(i0_); i2_["종"]["zn_paa3rr_m"].update(c_); json.dump(i2_, open(ix_, "w", encoding="utf-8")); ok(refused(lambda: fig_binders(where=tmp, kept=tmp), "판독이 고른 것이 아니다"), f"⛔음성: 모아 둔 구조가 판독이 고른 것과 다르면 그리지 않는다 {c_}")
    # 6 단계 — 요오드종이 닿은 모양 · 닿을 때의 에너지와 자유 에너지
    with tempfile.TemporaryDirectory() as tmp:
        import zn_iodine as I
        import zn_rules as Q
        k6 = os.path.join(tmp, "zn_step6_relaxed_2026_01_01"); I.toy_kept(k6)

        def put6(change=None, seal=True, **k):
            r_ = I.toy_closed(change, **k); json.dump(r_ if seal else {a_: b_ for a_, b_ in r_.items() if a_ != "확정"}, open(os.path.join(tmp, "zn_step6_reading_2026_01_01.json"), "w", encoding="utf-8"), ensure_ascii=False)

        def held_(x):
            """그린 자리에서 되읽은 줄마다의 [채운 점, 빈 고리, 띠의 두 끝, 이음줄의 두 끝] (eV)."""
            tk = [(float(a), float(b.replace("−", "-"))) for a, b in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="middle" font-size="11.5"[^>]*>(−?[\d.]+)</text>', x)]; b_ = (tk[-2][1] - tk[0][1]) / (tk[-2][0] - tk[0][0]); at_ = lambda p_: round(tk[0][1] + (float(p_) - tk[0][0]) * b_, 2)      # noqa: E731
            full = re.findall(rf'<circle cx="([\d.]+)" cy="[\d.]+" r="6" fill="(?:{ACC}|{REF})"', x); ring = re.findall(rf'<circle cx="([\d.]+)" cy="[\d.]+" r="8" fill="none" stroke="{REF}"', x); band_ = re.findall(rf'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" fill="{BAND}"', x); link_ = re.findall(rf'<path d="M([\d.]+) [\d.]+H([\d.]+)" stroke="(?:{ACC}|{REF})" stroke-width="2" opacity', x)
            return [[at_(e_), at_(g_), at_(b0), at_(float(b0) + float(b1)), at_(l0), at_(l1)] for e_, g_, (b0, b1), (l0, l1) in zip(full, ring, band_, link_)]
        near6 = lambda x, y: len(x) == len(y) and all(abs(p - q) <= 0.011 for l_, m_ in zip(x, y) for p, q in zip(l_, m_))      # noqa: E731
        put6(); h3, h2 = fig_held("i3", tmp), fig_held("i2", tmp); m3, m2 = fig_touch("i3", tmp, tmp), fig_touch("i2", tmp, tmp); want6 = lambda x, w: [[e, g, -w[i], w[i], min(e, g), max(e, g)] for i, (e, g) in enumerate(I.TOY[f"{x}_{p}"] for p, *_ in HOLD)]      # noqa: E731
        ok(near6(held_(h3), want6("i3", [0.1] * 5)) and near6(held_(h2), want6("i2", [0.05, 0.05, 0.1, 0.1, 0.05])), "닿을 때의 에너지: 점과 고리와 띠가 제 값의 자리에 있다 · 전하가 끼면 띠가 0.10")
        hue = lambda x: (len(re.findall(rf'r="6" fill="{ACC}"', x)), len(re.findall(rf'r="6" fill="{REF}"', x)), x.count(">no claim<")); put6(i2_paa3rr_m={"e": -0.60, "g": -0.30}); h5 = fig_held("i2", tmp); put6(i2_paa3rr_m={"e": -0.95, "g": -0.60}); h6 = fig_held("i2", tmp); put6(); ok(hue(h3) == (1, 4, 4) and hue(h2) == hue(h5) == (0, 5, 5) and hue(h6) == (1, 4, 4) and f'r="5" fill="{REF}"' in h5 and f'r="5" fill="{ACC}"' in h6, f"닿을 때의 에너지: 색이 있는 점은 말하는 접촉뿐 — –COO⁻ 는 띠 밖에 있어도 0.38 eV 를 못 견디면 회색이고 'no claim' 이 붙는다 {(hue(h3), hue(h2), hue(h5), hue(h6))}")
        ok(all(w in h3 for w in ("PVDF", "PAA, –COOH", "PAA, –COO⁻", "with Zn²⁺", "Cellulose", "Free energy at 1 M", "I₃⁻ touches", "−0.42", "+0.27")) and "I₂ touches" in h2 and h3.count('paint-order="stroke"') == 10 and h3 == fig_held("i3", tmp) and not any(han(q) for q in (h3, h2, m3, m2)), "닿을 때의 에너지: 이름표와 숫자 · 늘 같은 그림 · 한글 없음")
        part = [x.split('class="mol"')[1:] for x in (m3, m2)]; size = [[I.count(f"{x}_{p}") for p, *_ in HOLD] for x in ("i3", "i2")]
        ok([[len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', q)) for q in w] for w in part] == size == [[26, 35, 34, 50, 54], [25, 34, 33, 49, 53]] and m3 == fig_touch("i3", tmp, tmp), "닿은 모양: 칸마다 원자 수가 맞는다 · 늘 같은 그림")
        dist6 = [[next(iter(I.facts(I.toy_at(f"{x}_{p}"))["닿은_원자_Å"].items())) for p, *_ in HOLD] for x in ("i3", "i2")]; ok([[(re.search(r'mol-sub">(\S+)', q)[1], re.search(r'class="nb">([^<]+)<', q)[1]) for q in w] for w in part] == [[({"H (C–H)": "I···H–C", "H (O–H)": "I···H–O"}.get(k_, "I···" + k_), f"{v_:.2f} Å") for k_, v_ in w] for w in dist6], "닿은 모양: 적힌 원자와 거리는 구조에서 잰 가장 빡빡한 것이다")
        big = [[max(float(r_) for r_ in re.findall(r'r="([\d.]+)" fill="#\w+" stroke="#\w+" stroke-width="1"', q)) for q in w] for w in part]      # 칸마다 요오드 (가장 큰 원자) 의 반지름
        ok(all(len(set(w)) == 1 and w[0] > 9 for w in big) and legend(["I", "Zn", "O", "C", "H", "F"]) in m3, "닿은 모양: 칸이 달라도 한 눈금이다 · 원소의 이름표")
        put6(gone=("i3_pvdf", "i3_paa3rr_m")); ok(fig_touch("i3", tmp, tmp).count('class="mol"') == 3 and legend(["I", "Zn", "O", "C", "H"]) in fig_touch("i3", tmp, tmp) and len(held_(fig_held("i3", tmp))) == 3 and ">PVDF<" not in fig_held("i3", tmp), "떨어진 토막은 두 그림에서 다 빠진다 · F 의 이름표도")
        put6(i3_cell={"w": 0.25}); ok(held_(fig_held("i3", tmp))[4][2:4] == [-0.25, 0.25], "닿을 때의 에너지: 훑기 폭이 넓으면 그 폭이 띠다")
        put6(blind=("i3_cell",), mixed=("i2_pvdf",)); ok(fig_touch("i3", tmp, tmp).count('class="mol"') == 4 and len(held_(fig_held("i3", tmp))) == 4 and "Cellulose" not in fig_held("i3", tmp) and len(held_(fig_held("i2", tmp))) == 4, "보류인 토막은 두 그림에서 빠진다")
        put6(mark=("zn_paa3rr_m", "i3_pvdf")); q_ = fig_held("i3", tmp), fig_held("i2", tmp), fig_touch("i3", tmp, tmp); ok(q_[0].count("*") - q_[1].count("*") == q_[0].count("PVDF*") > 0 and "with Zn²⁺*" in q_[0] and "with Zn²⁺*" in q_[1] and "PVDF*" not in q_[1] and "PVDF*" in q_[2] and "PAA, –COO⁻ with Zn²⁺*" in q_[2] and "Cellulose*" not in q_[2], "'더 낮은 꼴이 남아 있을 수 있다' 가 붙은 줄은 두 그림의 이름에 별표 — 토막에 붙었으면 두 요오드종에 다")
        put6(i3_paa3rr_m={"e": 0.40, "g": 0.10}); q_ = fig_held("i3", tmp); ok(near6([held_(q_)[2]], [[0.40, 0.10, -0.1, 0.1, 0.10, 0.40]]) and re.search(r'text-anchor="start"[^>]*>\+0\.40<', q_) and re.search(r'text-anchor="end"[^>]*>\+0\.10<', q_), "닿을 때의 에너지: 자유 에너지가 더 낮으면 숫자의 자리를 바꾼다")
        put6(gone=tuple(f"i2_{p}" for p, *_ in HOLD)); ok(refused(lambda: fig_held("i2", tmp), "남은 토막이 없다") and refused(lambda: fig_touch("i2", tmp, tmp), "남은 토막이 없다"), "⛔음성: 다 떨어졌으면 그리지 않는다")
        put6(i3_cell={"e": 0.05, "g": 0.10, "w": 0.95}, i3_zn_paa3rr_m={"e": 0.0, "g": 0.1}); q_ = [float(b.replace("−", "-")) for b in re.findall(r'text-anchor="middle" font-size="11.5"[^>]*>(−?[\d.]+)</text>', fig_held("i3", tmp))]; ok(min(q_) <= -0.95 and max(q_) >= 0.95, "닿을 때의 에너지: 띠가 점보다 넓으면 축이 띠를 담는다")
        put6(i3_cell={"e": -7.0}); ok(refused(lambda: fig_held("i3", tmp), "벌어졌다"), "⛔음성: 한 축에 못 담을 만큼 벌어진 값은 까닭을 말하고 멈춘다")
        put6(seal=False); ok(refused(lambda: fig_held("i3", tmp), "확정 기록이 아니다") and refused(lambda: fig_touch("i3", tmp, tmp), "확정 기록이 아니다"), "⛔음성: 확정 기록이 아니면 그리지 않는다")
        put6(change=lambda r_: r_["토막"][0]["결합"]["요오드"]["닿은_원자_Å"].update(F=3.40)); ok(refused(lambda: fig_touch("i3", tmp, tmp), "판독의 것과 다르다"), "⛔음성: 남긴 구조의 거리가 판독과 다르면 그리지 않는다")
        far = [(e, [p[0] + 9.0 * (e == "I"), p[1], p[2]]) for e, p in I.toy_at("i3_pvdf")]; put6(change=lambda r_: r_["토막"][0]["결합"].update(요오드=I.facts(far))); open(os.path.join(k6, "i3_pvdf.xyz"), "w").write(S.xyz_text(far, "far")); r1_ = refused(lambda: fig_touch("i3", tmp, tmp), "지문과 다르다"); ix_ = os.path.join(k6, "INDEX.json"); i_ = json.load(open(ix_, encoding="utf-8")); i_["종"]["i3_pvdf"]["파일_sha256"] = Q.sha(os.path.join(k6, "i3_pvdf.xyz")); Q.dump(ix_, i_); ok(r1_ and refused(lambda: fig_touch("i3", tmp, tmp), "닿은 모양이 아니다"), "⛔음성: 기록과 다른 구조 파일 · 떨어진 구조를 닿은 모양이라고 그리지 않는다")
        i_["종"]["i3_cell"]["이름표"] = "B7"; Q.dump(ix_, i_); put6(); ok(refused(lambda: fig_touch("i3", tmp, tmp), "판독이 고른 것이 아니다"), "⛔음성: 모아 둔 구조가 판독이 고른 것과 다르면 그리지 않는다")
    # 3 일차 (중간 기록) — 전지의 단면 · 붙은 구조 넷 · 두 번 찾은 답의 어긋남
    c = fig_cell()
    ok(c.count("<svg") == 1 and all(w in c for w in ("Zn anode", "Separator", "I₂ cathode", "MOF-808", "PVDF or PAA", "Zn²⁺ should pass", "I₃⁻ should not")) and c == fig_cell(), "전지의 단면: 이름표가 다 있다 · 늘 같은 그림")
    O_ = lambda z: [("C", (0.0, 0.0, 0.0)), ("O", (1.22, 0.0, 0.0)), ("O", (-1.30, 0.0, 0.0)), ("H", (-1.60, 0.92, 0.0)), ("O", (z, 0.0, 0.0)), ("H", (z - 0.97, 0.0, 0.0)), ("H", (z + 0.3, 0.92, 0.0))]      # noqa: E731
    ok(h_links(O_(3.99)) == [(5, 1)] and h_links(O_(4.29)) == [], "수소 결합: 물의 H 에서 C=O 의 산소까지 1.80 Å 는 긋고 2.10 Å 는 안 긋는다")
    ok(h_links([("O", (0.0, 0, 0)), ("H", (0.97, 0, 0)), ("H", (-0.3, 0.92, 0)), ("O", (2.7, 0, 0)), ("H", (3.0, 0.92, 0)), ("H", (3.0, -0.92, 0))]) == [], "⛔음성: 물끼리의 수소 결합은 안 긋는다")
    ok(h_links([("C", (0.0, 0, 0)), ("O", (1.2, 0, 0)), ("O", (-0.66, 1.12, 0)), ("H", (0.10, 1.62, 0))]) == [], "⛔음성: 같은 카복실기 안의 O–H 와 C=O 는 수소 결합으로 안 센다")
    b_ = fig_bound()
    part = b_.split('class="mol"')[1:]
    size = [len(load(nm, os.path.join(REPO, "db", "structures", "zn_step2_interim_2026_12_29"))) for nm, *_ in BOUND]
    ok([len(re.findall(r'<circle[^>]*stroke-width="(?:0\.9|1)"/>', x)) for x in part] == size == [30, 29, 38, 47] and [x.count("stroke-dasharray") for x in part] == [1, 1, 2, 3], "붙은 구조 넷: 칸마다 원자 수가 맞는다 · 점선 1 · 1 · 2 · 3")
    ok([re.findall(r'class="nb">([^<]+)<', x) for x in part] == [["2.10 Å", "2.10–2.15 Å"], ["2.03 Å", "2.12–2.16 Å"], ["2.06 Å", "2.12–2.15 Å"], ["2.05 Å", "2.12–2.15 Å"]] and b_ == fig_bound(), "붙은 구조 넷: 거리는 구조에서 잰 값이다 · 늘 같은 그림")
    w = fig_twice()
    pt = sorted(float(v) for v in re.findall(r"<title>[^<]*: ([\d.]+) eV</title>", w))
    px = sorted((float(v) - 128) * 0.08 / 260 for v in re.findall(r'<circle cx="([\d.]+)"', w))
    ok(len(pt) == len(px) == 12 and all(abs(u - v) < 7e-4 for u, v in zip(pt, px)) and sum(v > 0.05 for v in pt) == 1 and w.count("searched again") == 1, "두 번 찾은 답: 점 열둘이 제 값의 자리에 있다 · 문턱을 넘은 하나에만 글을 단다")
    with tempfile.TemporaryDirectory() as tmp:
        import json
        rec = json.load(open(INTERIM, encoding="utf-8"))

        def bent(f):
            r_ = json.loads(json.dumps(rec))
            f(r_)
            json.dump(r_, open(os.path.join(tmp, "r.json"), "w", encoding="utf-8"))
            return os.path.join(tmp, "r.json")
        for k_, i_ in (("Zn–O(PAA)_Å", None), ("Zn–O(물)_Å", 0), ("Zn–O(물)_Å", 1)):
            def off(r_, k_=k_, i_=i_):
                g_ = r_["구조"]["zn_paa1_m"]
                g_[k_] = g_[k_] + 0.004 if i_ is None else [v + 0.004 * (j == i_) for j, v in enumerate(g_[k_])]
            ok(refused(lambda: fig_bound(record=bent(off)), "거리가 다르다"), f"⛔음성: 기록의 {k_}{'' if i_ is None else f'[{i_}]'} 가 구조와 0.004 Å 다르면 그리지 않는다")
        d_ = os.path.join(tmp, "s")
        os.makedirs(d_)
        for nm, *_ in BOUND:
            open(os.path.join(d_, nm + ".xyz"), "w", encoding="utf-8").write(open(os.path.join(REPO, rec["구조_폴더"], "paa1_m.xyz" if nm == "zn_paa1_h" else nm + ".xyz"), encoding="utf-8").read())
        ok(refused(lambda: fig_bound(record=bent(lambda r_: r_.update(구조_폴더=d_))), "물 다섯과"), "⛔음성: Zn 에 붙은 꼴이 아니면 그리지 않는다")
        ok(refused(lambda: fig_twice(record=bent(lambda r_: r_["두_묶음의_어긋남_eV"]["PAA 만"].update(paa1_m=0.081))), "밖이다") and refused(lambda: fig_twice(record=bent(lambda r_: r_["두_묶음의_어긋남_eV"].update({"PAA 만": {}}))), "밖이다"), "⛔음성: 축 밖의 어긋남이나 빈 줄은 그리지 않는다")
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
