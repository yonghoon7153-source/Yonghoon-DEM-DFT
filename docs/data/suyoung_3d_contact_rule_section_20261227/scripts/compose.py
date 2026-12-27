"""Figures A and B out of five states and one cut.  Scratch."""
import numpy as np
from scipy import ndimage
from cuts import raster
from figure import Sheet, give_shades, AM_FILL, AM_EDGE, INK

ABOVE = 0.13                                                             # um kept free above the lid for its bar


def side_by_side(states, axis, at, near_um=0.22, px=50):
    """Pairs of SE grains that lie side by side in one of the panels."""
    out = set()
    for s in states:
        img, _ = raster(s, axis, at, s.lid + 0.15, px)
        img = np.concatenate([img, img[:, :px]], 1)                      # the picture closes on itself at the sides
        r = int(near_um * px)
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        disc = xx ** 2 + yy ** 2 <= r * r
        for b in [b for b in np.unique(img) if b >= 0 and not s.bed.is_am[b]]:
            for c in np.unique(img[ndimage.binary_dilation(img == b, disc)]):
                if c >= 0 and c != b and not s.bed.is_am[c]:
                    out.add((min(b, c), max(b, c)))
    return out


def legend(sh, x, y, shades, size, seen):
    order = sorted(seen, key=lambda b: float(np.dot(shades[b], (0.3, 0.59, 0.11))))
    pick = [shades[order[int(round(i))]] for i in np.linspace(0, len(order) - 1, 4)]
    sh.swatch(x, y, [AM_FILL], "Active material", size, edge=AM_EDGE)
    sh.swatch(x + 0.30 * size + 0.95, y, pick, "Solid electrolyte, one shade per grain", size)


def top_of(*states):
    return max(s.lid for s in states) + ABOVE


def figure_a(S, cut, shades, words, seen, type_pt=17):
    """One start for both rows, then held and released: old rule above, new rule below.  Legend and scale bar stand under the start."""
    W = S["poured"].bed.period[1 - cut[0]]
    k = 1.70                                                             # cm per um
    left, gap, label = 0.25, 0.75, 2.75
    xs = [left, left + W * k + label, left + 2 * W * k + label + gap]
    width = xs[2] + W * k + 0.25
    foot, line, head = 0.25, 0.95, 1.05
    t_new, t_old, t0 = top_of(S["new_held"], S["new_released"]), top_of(S["old_held"], S["old_released"]), top_of(S["poured"])
    y_new = foot + line
    y_old = y_new + t_new * k + 0.40 + line
    height = max(y_old + t_old * k, foot + 2.75 + line + t0 * k) + head
    y0 = height - head - t0 * k
    sh = Sheet(width, height)
    sh.panel(xs[0], y0, k, S["poured"], cut, shades, t0)
    sh.text(xs[0] + 0.5 * W * k, y0 - line, words["poured"], type_pt, va="bottom", ha="center")
    for r, y, t in (("old", y_old, t_old), ("new", y_new, t_new)):
        for c, x in (("held", xs[1]), ("released", xs[2])):
            sh.panel(x, y, k, S[f"{r}_{c}"], cut, shades, t)
            sh.text(x + 0.5 * W * k, y - line, words[f"{r}_{c}"], type_pt, va="bottom", ha="center")
        sh.text(xs[1] - 0.30, y + 0.5 * S[f"{r}_held"].lid * k, words[r].replace(" ", "\n"), type_pt, ha="right", va="center", weight="bold", linespacing=1.15)
    for x, w in zip(xs, ("As poured", "Held at 300 MPa", "After release")):
        sh.text(x + 0.5 * W * k, height - 0.22, w, type_pt + 1, ha="center", va="top", weight="bold")
    order = sorted(seen, key=lambda b: float(np.dot(shades[b], (0.3, 0.59, 0.11))))
    pick = [shades[order[int(round(i))]] for i in np.linspace(0, len(order) - 1, 4)]
    sh.swatch(left, 1.95, [AM_FILL], "Active material", type_pt - 2, edge=AM_EDGE)
    sh.swatch(left, 0.82, pick, "Solid electrolyte,\none shade per grain", type_pt - 2, w=0.50)
    sh.bar(left + W * k - k, 1.74, k, type_pt - 2)
    return sh


def figure_a_grid(S, cut, shades, words, seen, type_pt=17):
    """The same as a strict table: the start stands in both rows."""
    W = S["poured"].bed.period[1 - cut[0]]
    k = 1.30
    left, gap, label = 0.25, 0.9, 2.95
    xs = [left + label + i * (W * k + gap) for i in range(3)]
    width = xs[2] + W * k + 0.25
    foot, line, head = 1.35, 0.95, 1.05
    t0 = top_of(S["poured"])
    ys = dict(new=foot + line, old=foot + line + t0 * k + 0.35 + line)
    height = ys["old"] + t0 * k + head
    sh = Sheet(width, height)
    for r, y in ys.items():
        for c, x in zip(("poured", f"{r}_held", f"{r}_released"), xs):
            sh.panel(x, y, k, S[c], cut, shades, t0)
            sh.text(x + 0.5 * W * k, y - line, words[c], type_pt, va="bottom", ha="center")
        sh.text(left, y + 0.5 * S["poured"].lid * k, words[r].replace(" ", "\n"), type_pt, ha="left", va="center", weight="bold", linespacing=1.15)
    for x, w in zip(xs, ("As poured", "Held at 300 MPa", "After release")):
        sh.text(x + 0.5 * W * k, height - 0.22, w, type_pt, ha="center", va="top", weight="bold")
    sh.bar(xs[2] + W * k - k, 0.32, k, type_pt - 1)
    legend(sh, left, 0.55, shades, type_pt - 3, seen)
    return sh


def figure_b(S, cut, shades, words, seen, type_pt=20):
    """Only the two beds under load, large."""
    W = S["poured"].bed.period[1 - cut[0]]
    left, gap, width = 0.25, 1.2, 24.4
    k = (width - 2 * left - gap) / (2 * W)
    xs = [left, left + W * k + gap]
    foot, line, head = 1.45, 1.10, 1.25
    t = top_of(S["old_held"], S["new_held"])
    y = foot + line
    height = y + t * k + head
    sh = Sheet(width, height)
    for r, x in zip(("old", "new"), xs):
        s = S[f"{r}_held"]
        sh.panel(x, y, k, s, cut, shades, t, edge=1.1, wall_um=0.085)
        sh.text(x + 0.5 * W * k, height - 0.25, words[r], type_pt, ha="center", va="top", weight="bold")
        sh.text(x + 0.5 * W * k, y - line, words[f"{r}_held"], type_pt, va="bottom", ha="center")
    sh.bar(xs[1] + W * k - k, 0.36, k, type_pt - 2)
    legend(sh, left, 0.62, shades, type_pt - 3, seen)
    return sh
