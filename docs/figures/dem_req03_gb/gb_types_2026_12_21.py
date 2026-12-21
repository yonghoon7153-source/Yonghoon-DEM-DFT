"""Discussion figure (2026-12-21): what the Xie LPSCl boundary models are, what the theta card adds,
what a mixed-plane boundary would be, and what a cold-pressed contact is.

Panel (a) uses real atom positions of the Xie 010_0.25 bicrystal (relaxed_structures only; no energy key is read).
Panels (b)-(d) are schematics. English labels only (house style).
Limits: 2-D projections; panel (b)-(c) lattices are square-lattice cartoons of the cubic [001] / <110> projections,
not argyrodite structures; panel (d) is not to scale.
"""
import json
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle, FancyBboxPatch
from scipy.spatial import ConvexHull

from pathlib import Path
REPO = str(Path(__file__).resolve().parents[3])   # docs/figures/dem_req03_gb/<this file> -> repo root
sys.path.insert(0, REPO)
from tools.figures.house_style import INK, MUT, ELEM  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_suffix(".png"))
GA, GB = "#f5f3ff", "#ecfeff"          # grain tints (violet-50, cyan-50)
ACC = "#2563eb"                         # coincidence / boundary accent
plt.rcParams.update({"font.size": 9.5, "font.family": "DejaVu Sans"})

fig, axs = plt.subplots(2, 2, figsize=(12.4, 10.2))
for ax in axs.flat:
    ax.set_axis_off()

# ───────────────────────── (a) real atoms: Xie 010_0.25 ─────────────────────────
ax = axs[0, 0]
d = json.load(open(f"{REPO}/db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json", encoding="utf-8"))
s = d["relaxed_structures"]
L = np.array(s["lattice"]["matrix"])
inv = np.linalg.inv(L)
el = np.array([x["species"][0]["element"] for x in s["sites"]])
X = np.array([x["xyz"] for x in s["sites"]])
e1 = L[1] / np.linalg.norm(L[1])            # view direction = 7.107 A in-plane vector (cubic <110>)
e3 = L[2] / np.linalg.norm(L[2])            # boundary normal
e2 = np.cross(e3, e1)
Ph = abs(L[0] @ e2)                         # projected period along e2 (~ cubic a, <001>)
C = np.linalg.norm(L[2])
h_all, v_all = X @ e2, X @ e3

P_idx = np.where(el == "P")[0]
S_idx = np.where(el == "S")[0]
tets = []
for i in P_idx:
    dv = X[S_idx] - X[i]
    f = dv @ inv
    f -= np.round(f)
    dv = f @ L
    dist = np.linalg.norm(dv, axis=1)
    nb = np.argsort(dist)[:4]
    assert dist[nb].max() < 2.4, "PS4 not found"
    tets.append((i, dv[nb], S_idx[nb]))
bonded_S = set(int(j) for _, _, js in tets for j in js)
free_S = np.array([j for j in S_idx if j not in bonded_S])

# grains from the two largest P gaps along the normal
vp = np.sort(v_all[P_idx] % C)
gaps = np.diff(np.r_[vp, vp[0] + C])
g2 = np.argsort(gaps)[-2:]
bounds = sorted(((vp[k] + gaps[k] / 2) % C) for k in g2)
shift = C / 4 - bounds[0]                   # put boundary 1 at C/4
vv = lambda v: (v + shift) % C
b1, b2 = vv(bounds[0]), vv(bounds[1])
lo, hi = sorted([b1, b2])
in_mid = lambda v: lo < vv(v) < hi           # middle grain (between the two boundaries)

NP = 3
ax.add_patch(Rectangle((0, lo), NP * Ph, hi - lo, color=GB, zorder=0))
ax.add_patch(Rectangle((0, 0), NP * Ph, lo, color=GA, zorder=0))
ax.add_patch(Rectangle((0, hi), NP * Ph, C - hi, color=GA, zorder=0))
signs = {True: [], False: []}
for i, dvs, js in tets:
    hp, vp_ = h_all[i] % Ph, vv(v_all[i])
    ph, pv = dvs @ e2, dvs @ e3
    m = np.sum((ph - ph.mean()) * (pv - pv.mean()) ** 2)   # >0: apex on the left
    signs[in_mid(v_all[i])].append(np.sign(m))
    for k in range(NP + 2):
        hh = hp + (k - 1) * Ph
        pts = np.c_[hh + ph, vp_ + pv]
        hull = ConvexHull(pts)
        ax.add_patch(Polygon(pts[hull.vertices], closed=True, fc="#c4b5fd", ec=ELEM["P"], lw=0.8, zorder=3))
        ax.plot(hh, vp_, "o", ms=2.2, color=ELEM["P"], zorder=4)
for k in range(NP + 2):
    for idx, col, ms, a in ((np.where(el == "Li")[0], ELEM["Li"], 1.6, 0.55), (free_S, ELEM["S"], 3.4, 1.0), (np.where(el == "Cl")[0], ELEM["Cl"], 3.8, 1.0)):
        ax.plot(h_all[idx] % Ph + (k - 1) * Ph, [vv(v) for v in v_all[idx]], "o", ms=ms, color=col, alpha=a, zorder=2, mec="none")
for b in (b1, b2):
    ax.axhline(b, color=INK, lw=1.1, ls=(0, (5, 3)), zorder=5)
ax.set_xlim(0, NP * Ph)
ax.set_ylim(0, C)
ax.set_aspect("equal")
sA = np.mean(signs[False])
sB = np.mean(signs[True])
word = lambda sg: "apex left" if sg > 0 else "apex right"
ax.text(NP * Ph + 0.8, (lo + hi) / 2, f"grain B\nPS$_4$ {word(sB)}\n({sum(1 for x in signs[True] if np.sign(x) == np.sign(sB))}/{len(signs[True])})",
        va="center", fontsize=9, color=INK)
ax.text(NP * Ph + 0.8, lo / 2 - 0.5, f"grain A\nPS$_4$ {word(sA)}\n({sum(1 for x in signs[False] if np.sign(x) == np.sign(sA))}/{len(signs[False])})",
        va="center", fontsize=9, color=INK)
ax.text(NP * Ph + 0.8, (hi + C) / 2 + 0.5, "grain A\n(periodic image)", va="center", fontsize=9, color=INK)
ax.text(NP * Ph + 0.8, b1, "GB", va="center", fontsize=9, color=INK, fontweight="bold")
ax.text(NP * Ph + 0.8, b2, "GB", va="center", fontsize=9, color=INK, fontweight="bold")
ax.plot([0.5, 5.5], [-1.6, -1.6], color=INK, lw=2, clip_on=False)
ax.text(3.0, -3.2, "5 Å", ha="center", fontsize=8.5, color=INK)
ax.set_title("(a) Xie model 010_0.25, real atoms\ncubic {110} plane, \u03a31 inversion boundary",
             loc="left", fontsize=10.5, color=INK, pad=8)
ax.text(0, -6.0, "Viewed along an in-plane cubic <110>; vertical = boundary normal.\n"
        "Same lattice on both sides (misorientation 0\u00b0), PS$_4$ tetrahedra inverted.\n"
        "111_0.45 is the same type; 110_0.47 is a cubic {100} interface with the\n"
        "same orientation on both sides. Paper labels are not cubic indices.\n"
        "Violet triangles PS$_4$, sienna free S, lime Cl, small teal Li.",
        fontsize=8.6, color=MUT, va="top")
for nm, col in (("PS$_4$", "#c4b5fd"), ("free S", ELEM["S"]), ("Cl", ELEM["Cl"]), ("Li", ELEM["Li"])):
    pass


# ───────────────────────── helpers for lattice cartoons ─────────────────────────
def lattice(ax, ang_deg, half, rng=7, col=INK, box=(-4.6, 4.6, 0, 4.2), cells=True, hollow=False):
    t = np.radians(ang_deg)
    R = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
    pts = []
    for i in range(-rng, rng + 1):
        for j in range(-rng, rng + 1):
            p = R @ np.array([i, j], float)
            x0, x1, y0, y1 = box
            if x0 <= p[0] <= x1 and (half > 0 and y0 <= p[1] <= y1 or half < 0 and -y1 <= p[1] <= -y0):
                pts.append(p)
    pts = np.array(pts)
    if cells:
        for p in pts:
            for q in (R @ np.array([1, 0.0]), R @ np.array([0, 1.0])):
                r = p + q
                x0, x1, y0, y1 = box
                if x0 <= r[0] <= x1 and (half > 0 and y0 <= r[1] <= y1 or half < 0 and -y1 <= r[1] <= -y0):
                    ax.plot([p[0], r[0]], [p[1], r[1]], color=col, lw=0.5, alpha=0.35, zorder=1)
    if hollow:
        ax.plot(pts[:, 0], pts[:, 1], "o", ms=4.6, mfc="white", mec=col, mew=1.1, zorder=3)
    else:
        ax.plot(pts[:, 0], pts[:, 1], "o", ms=4.4, color=col, zorder=3, mec="white", mew=0.4)
    return pts

# ───────────────────────── (b) symmetric CSL tilt (theta card class) ─────────────────────────
ax = axs[0, 1]
phi = np.degrees(np.arctan(0.5))           # Sigma5 (210)[001]: +/- 26.57 deg, theta = 53.13 deg
ax.add_patch(Rectangle((-4.8, 0), 9.6, 4.4, color=GB, zorder=0))
ax.add_patch(Rectangle((-4.8, -4.4), 9.6, 4.4, color=GA, zorder=0))
lattice(ax, +phi, +1, col=INK)
lattice(ax, -phi, -1, col=MUT, hollow=True)
ax.axhline(0, color=INK, lw=1.1, ls=(0, (5, 3)), xmin=0.02, xmax=0.98)
for k in range(-2, 3):
    ax.add_patch(Circle((k * np.sqrt(5), 0), 0.30, fc="none", ec=ACC, lw=1.6, zorder=4))
ax.set_xlim(-4.8, 4.8)
ax.set_ylim(-4.6, 4.6)
ax.set_aspect("equal")
ax.annotate("coincidence sites\n(every \u221a5 a)", xy=(np.sqrt(5), 0.3), xytext=(2.3, 2.85), fontsize=8.6, color=ACC,
            bbox=dict(fc="white", ec="none", alpha=0.9, pad=1.5), arrowprops=dict(arrowstyle="-", color=ACC, lw=0.8))
ax.text(-4.6, 3.75, "grain B  (+26.6\u00b0)", fontsize=8.8, color=INK, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
ax.text(-4.6, -4.1, "grain A  (\u221226.6\u00b0)", fontsize=8.8, color=INK, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
ax.set_title("(b) Symmetric CSL tilt boundary (theta card type)\n\u03a35 (210)[001], misorientation 53.1\u00b0",
             loc="left", fontsize=10.5, color=INK, pad=8)
ax.text(-4.8, -5.0, "Same plane, (210), on both sides; the two grains are mirror images.\n"
        "Theta card: \u03a33 (111), \u03a33 (112), \u03a35 (210) by UMA, reported only if\nUMA passes the DFT gates V1\u2013V3.\n"
        "Cartoon: square lattice = projection of cubic [001].",
        fontsize=8.6, color=MUT, va="top")

# ───────────────────────── (c) mixed-plane (asymmetric) boundary ─────────────────────────
ax = axs[1, 0]
ax.add_patch(Rectangle((-4.8, 0), 9.6, 4.4, color=GB, zorder=0))
ax.add_patch(Rectangle((-4.8, -4.4), 9.6, 4.4, color=GA, zorder=0))
lattice(ax, 45, +1, col=INK)
lattice(ax, 0, -1, col=MUT, hollow=True)
ax.axhline(0, color=INK, lw=1.1, ls=(0, (5, 3)), xmin=0.02, xmax=0.98)
# period brackets
for x0, x1, y, lab in ((-np.sqrt(2) / 2, np.sqrt(2) / 2, 1.05, "a\u221a2"), (-0.5, 0.5, -1.25, "a")):
    pass
ax.annotate("", xy=(np.sqrt(2) / 2 * 0 + np.sqrt(2), 0.95), xytext=(0, 0.95),
            arrowprops=dict(arrowstyle="<->", color=INK, lw=1.0))
ax.text(np.sqrt(2) / 2, 1.18, "period a\u221a2", ha="center", fontsize=8.6, color=INK,
        bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
ax.annotate("", xy=(1.0, -1.0), xytext=(0, -1.0), arrowprops=dict(arrowstyle="<->", color=INK, lw=1.0))
ax.text(0.5, -1.42, "period a", ha="center", fontsize=8.6, color=INK, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
ax.text(-4.6, 3.75, "grain B: cubic {110} faces the boundary", fontsize=8.8, color=INK, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
ax.text(-4.6, -4.1, "grain A: cubic {100} faces the boundary", fontsize=8.8, color=INK, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
ax.set_xlim(-4.8, 4.8)
ax.set_ylim(-4.6, 4.6)
ax.set_aspect("equal")
ax.set_title("(c) Mixed-plane (asymmetric) boundary, not in any card\ncubic {110} | {100}",
             loc="left", fontsize=10.5, color=INK, pad=8)
ax.text(-4.8, -5.0, "Period ratio \u221a2 is irrational: no exact periodic cell (non-CSL).\n"
        "Periodic models need strain: 2:3 cell \u00b13 % (~300 atoms), 5:7 cell \u00b10.5 % (~730 atoms),\n"
        "grains 2 \u00d7 20 \u00c5 (our DFT cells so far: 156\u2013208 atoms).\n"
        "The face pair fixes 4 of the 5 macroscopic DOF; still free: twist about the normal,\n"
        "rigid shift (3), the two terminations, local composition.\n"
        "Paper labels (111)|(110) and (010)|(110) both map here;\n(111)|(010) is {110}|{110}, a twist family.",
        fontsize=8.6, color=MUT, va="top")

# ───────────────────────── (d) cold-pressed contact ─────────────────────────
ax = axs[1, 1]
cx = 0.92
for sgn, tint, th in ((-1, GA, 20), (1, GB, -35)):
    circ = Circle((sgn * cx, 0), 1.0, fc=tint, ec=INK, lw=1.0, zorder=1)
    ax.add_patch(circ)
    for a in (th, th + 90):      # one square grid per particle = one crystal orientation
        t = np.radians(a)
        dvec = np.array([np.cos(t), np.sin(t)])
        nvec = np.array([-np.sin(t), np.cos(t)])
        for off in np.arange(-1.2, 1.25, 0.13):
            p0 = np.array([sgn * cx, 0]) + nvec * off - dvec * 1.3
            p1 = np.array([sgn * cx, 0]) + nvec * off + dvec * 1.3
            ln, = ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=MUT, lw=0.45, alpha=0.6, zorder=2)
            ln.set_clip_path(circ)
yc = np.sqrt(1 - cx ** 2)
ax.plot([0, 0], [-yc, yc], color=INK, lw=3.0, zorder=4)
ax.annotate("contact radius a", xy=(0.02, yc * 0.6), xytext=(0.45, 1.25), fontsize=8.6, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK, lw=0.8))
ax.text(-1.9, 1.15, "particle D \u2248 1 \u00b5m,\nrandom orientations", fontsize=8.6, color=INK)
# zoom box
zx0, zy0, zw, zh = 0.35, -2.95, 1.75, 1.55
ax.add_patch(Rectangle((-0.08, -0.25), 0.16, 0.5, fc="none", ec=ACC, lw=1.0, zorder=5))
ax.plot([0.08, zx0], [-0.25, zy0 + zh], color=ACC, lw=0.8)
ax.add_patch(Rectangle((zx0, zy0), zw, zh, fc="white", ec=ACC, lw=1.0, zorder=5))
xs = np.linspace(zx0 + 0.05, zx0 + zw - 0.05, 400)
top = zy0 + zh / 2 + 0.07 + 0.05 * np.sin(18 * xs) + 0.03 * np.sin(41 * xs + 1.0)
bot = zy0 + zh / 2 - 0.07 - 0.05 * np.sin(18 * xs + 0.6) - 0.03 * np.sin(37 * xs)
ax.fill_between(xs, top, zy0 + zh - 0.05, color=GB, zorder=6)
ax.fill_between(xs, zy0 + 0.05, bot, color=GA, zorder=6)
ax.plot(xs, top, color=MUT, lw=3.2, alpha=0.55, zorder=7)
ax.plot(xs, bot, color=MUT, lw=3.2, alpha=0.55, zorder=7)
touch = np.abs(top - bot) < 0.155
for seg_on, x in zip(touch, xs):
    pass
mid = (top + bot) / 2
ax.plot(np.where(touch, xs, np.nan), np.where(touch, mid, np.nan), color=INK, lw=2.6, zorder=8)
ax.text(zx0 + zw + 0.06, zy0 + zh - 0.02, "surface layer\n(reaction, amorphous)", fontsize=8.2, color=MUT, va="top")
ax.text(zx0 + zw + 0.06, zy0 + zh / 2 + 0.02, "bonded patches\n(bonded fraction)", fontsize=8.2, color=INK, va="center")
ax.text(zx0 + zw + 0.06, zy0 + 0.05, "gaps, roughness", fontsize=8.2, color=MUT, va="bottom")
ax.set_xlim(-2.1, 3.3)
ax.set_ylim(-3.1, 1.65)
ax.set_aspect("equal")
ax.set_title("(d) Cold-pressed powder contact\nDEM scale, not to scale", loc="left", fontsize=10.5, color=INK, pad=8)
ax.text(-2.1, -3.3, "No diffusion at room temperature: the contact is not an equilibrated\n"
        "grain boundary. DFT W$_{sep}$ assumes full atomic contact of clean, relaxed\n"
        "surfaces at 0 K, so it is an upper-end estimate for such contacts.",
        fontsize=8.6, color=MUT, va="top")

fig.subplots_adjust(left=0.03, right=0.93, top=0.93, bottom=0.13, wspace=0.30, hspace=0.70)
fig.savefig(OUT, dpi=300)
print("saved", OUT, "| PS4 signs: grain A", np.unique(signs[False], return_counts=True), "grain B", np.unique(signs[True], return_counts=True),
      "| Ph %.3f C %.3f bounds %.2f %.2f" % (Ph, C, b1, b2))
