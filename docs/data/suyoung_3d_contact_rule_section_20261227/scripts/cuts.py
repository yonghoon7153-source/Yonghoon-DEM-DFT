"""Area shares of vertical cuts (all planes along x and along y): which part of a cut is empty, what lies in it.  Scratch."""
import numpy as np
from PIL import Image, ImageDraw
from grains import area

PX = 120                                                          # pixels per um


def raster(state, axis, at, top, px=PX, order=None):
    """Picture of the cut as grain numbers (-1 empty), row 0 = floor; AM drawn last (it hardly deforms), and how much was drawn twice."""
    bed = state.bed
    w, h = int(round(bed.period[1 - axis] * px)), int(round(top * px))
    img = np.full((h, w), -1, np.int16)
    cover = np.zeros((h, w), np.int16)
    ids = [b for b in range(bed.n) if not bed.is_am[b]] + [b for b in range(bed.n) if bed.is_am[b]]
    for b in ids:
        for q in state.loops(b, axis, at):
            for sh in (-bed.period[1 - axis], 0.0, bed.period[1 - axis]):
                x = q[:, 0] + sh
                if x.max() <= 0 or x.min() >= bed.period[1 - axis] or len(q) < 3:
                    continue
                m = Image.new("1", (w, h), 0)
                ImageDraw.Draw(m).polygon(list(zip(x * px - 0.5, q[:, 1] * px - 0.5)), fill=1, outline=0)
                m = np.asarray(m)
                img[m] = b
                cover[m] += 1
    return img, cover


def shares(state, axis, at, height):
    """Of the area between floor and height: empty, AM, SE; area covered twice; sum of the polygon areas (a grain counts whole, also what lies behind a wall)."""
    img, cover = raster(state, axis, at, height)
    n = img.size
    am = np.isin(img, np.flatnonzero(state.bed.is_am))
    return dict(empty=float((img < 0).sum() / n), am=float(am.sum() / n), se=float(((img >= 0) & ~am).sum() / n), twice=float((cover - 1).clip(0).sum() / n), grains=[int(b) for b in np.unique(img[img >= 0])])
