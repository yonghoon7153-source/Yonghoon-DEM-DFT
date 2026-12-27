"""The seminar figure: one packed bed pressed with the old and with the new contact rule, cut by the same vertical plane.  Scratch."""
import json, logging, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Rectangle
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Aptos", "Inter", "Segoe UI", "Arial", "Liberation Sans", "DejaVu Sans"], "svg.fonttype": "none", "svg.hashsalt": "bed", "pdf.fonttype": 42})

INK, AM_FILL, AM_EDGE, SE_EDGE, WALL, WALL_BODY = "#1f1f24", "#9b9da1", "#55575b", "#2b1245", "#2c2d31", "#b9bbc0"


# --- shades of purple -----------------------------------------------------------------------------------------------------------------------------------------------
def lab_to_rgb(L, a, b):
    fy = (L + 16) / 116; fx = fy + a / 500; fz = fy - b / 200
    f = lambda t: np.where(t > 6 / 29, t ** 3, 3 * (6 / 29) ** 2 * (t - 4 / 29))
    X, Y, Z = 0.95047 * f(fx), f(fy), 1.08883 * f(fz)
    M = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
    lin = np.stack([X, Y, Z], -1) @ M.T
    ok = bool((lin > -1e-3).all() and (lin < 1.001).all())
    lin = lin.clip(0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055), ok


def purples(n):
    """n different purples in Lab: even steps of lightness, three hues side by side; the strongest colour the screen can show there, up to a limit."""
    out = []
    for i, L in enumerate(np.linspace(29, 87, n)):
        h = np.deg2rad([307, 313, 319][i % 3])
        C = 57.0
        while True:
            rgb, ok = lab_to_rgb(np.array(L), np.array(C * np.cos(h)), np.array(C * np.sin(h)))
            if ok or C < 8:
                break
            C -= 1.0
        C = min(C, 57 - 0.56 * max(0, L - 46))
        rgb, _ = lab_to_rgb(np.array(L), np.array(C * np.cos(h)), np.array(C * np.sin(h)))
        out.append((L, C * np.cos(h), C * np.sin(h), *rgb))
    return np.array(out)


def give_shades(se_ids, pairs, seed=3, rounds=60000):
    """Every grain its own purple, such that the least alike neighbours are as different as possible.  pairs: {(a, b)} seen side by side in a panel."""
    P = purples(len(se_ids))
    rng = np.random.default_rng(seed)
    pos = {b: i for i, b in enumerate(se_ids)}
    pr = np.array([(pos[a], pos[b]) for a, b in pairs if a in pos and b in pos])
    lab = P[:, :3]
    D = np.linalg.norm(lab[:, None] - lab[None], axis=-1)
    order = rng.permutation(len(se_ids))
    cost = lambda o: float(np.exp(-D[o[pr[:, 0]], o[pr[:, 1]]] / 4.0).sum())
    now, best, T = cost(order), None, 0.05
    best = (now, order.copy())
    for r in range(rounds):
        i, j = rng.integers(0, len(order), 2)
        o = order.copy(); o[i], o[j] = o[j], o[i]
        c = cost(o)
        if c < now or rng.random() < np.exp(-(c - now) / T):
            order, now = o, c
            if c < best[0]:
                best = (c, o.copy())
        T *= 0.9998
    o = best[1]
    return {b: P[o[i], 3:] for b, i in pos.items()}, float(D[o[pr[:, 0]], o[pr[:, 1]]].min())


# --- drawing ---------------------------------------------------------------------------------------------------------------------------------------------------------
class Sheet:
    """A page in cm; panels have the same scale (cm per um)."""
    def __init__(self, w, h):
        self.w, self.h, self.fig = w, h, plt.figure(figsize=(w / 2.54, h / 2.54), facecolor="white")

    def text(self, x, y, s, size, **k):
        return self.fig.text(x / self.w, y / self.h, s, fontsize=size, color=k.pop("color", INK), **k)

    def panel(self, x, y, scale, state, cut, shades, top, edge=0.8, wall_um=0.10, lid=True, below=0.10):
        """Panel with its floor line at height y (cm) and its left side at x."""
        axis, at, x0 = cut
        bed = state.bed
        W = bed.period[1 - axis]
        a = self.fig.add_axes([x / self.w, (y - below * scale) / self.h, W * scale / self.w, (top + below) * scale / self.h])
        a.set_xlim(x0, x0 + W); a.set_ylim(-below, top); a.axis("off")
        for z, way in ((0.0, -1),) + (((state.lid, 1),) if lid else ()):
            a.add_patch(Rectangle((x0, min(z, z + way * wall_um)), W, wall_um, fc=WALL_BODY, ec="none", zorder=400, alpha=0.72))      # in front, but what reaches behind it shows through
            a.plot([x0, x0 + W], [z, z], color=WALL, lw=1.6 * edge / 0.8, zorder=500, solid_capstyle="butt")      
        ids = [b for b in range(bed.n) if not bed.is_am[b]] + [b for b in range(bed.n) if bed.is_am[b]]
        for z, b in enumerate(ids):
            for q in state.loops(b, axis, at):
                if len(q) < 3:
                    continue
                for sh in (-W, 0.0, W):
                    px = q[:, 0] + sh
                    if min(px.max(), x0 + W) - max(px.min(), x0) < min(0.02, 0.5 * np.ptp(px)):      # not in the window, or only a sliver of its periodic copy at the edge
                        continue
                    v = np.column_stack([px, q[:, 1]])
                    p = MPath(np.vstack([v, v[:1]]), [MPath.MOVETO] + [MPath.LINETO] * (len(v) - 1) + [MPath.CLOSEPOLY])
                    a.add_patch(PathPatch(p, fc=AM_FILL if bed.is_am[b] else shades[b], ec=AM_EDGE if bed.is_am[b] else SE_EDGE, lw=edge, joinstyle="round", zorder=10 + z))
        return a

    def bar(self, x, y, scale, size, um=1.0):
        a = self.fig.add_axes([x / self.w, y / self.h, um * scale / self.w, 0.13 / self.h])
        a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
        a.add_patch(Rectangle((0, 0), 1, 1, fc=INK, ec="none"))
        self.text(x + 0.5 * um * scale, y + 0.28, f"{um:g} µm", size, ha="center", va="bottom")

    def swatch(self, x, y, colours, words, size, w=0.62, h=0.42, edge=SE_EDGE):
        n = len(colours)
        a = self.fig.add_axes([x / self.w, (y - 0.5 * h) / self.h, n * w / self.w, h / self.h])
        a.set_xlim(0, n); a.set_ylim(0, 1); a.axis("off")
        for i, c in enumerate(colours):
            a.add_patch(Rectangle((i, 0), 1, 1, fc=c, ec=edge, lw=0.8))
        return self.text(x + n * w + 0.22, y, words, size, ha="left", va="center")

    def save(self, stem):
        self.fig.savefig(f"{stem}.png", dpi=300)
        self.fig.savefig(f"{stem}.svg", metadata={"Date": None})
        plt.close(self.fig)
