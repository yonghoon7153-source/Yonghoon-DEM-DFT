"""Q-A. Synthetic rigid caps only. Length unit um. No simulation or file input."""
from math import pi, ceil
from functools import lru_cache
import numpy as np

rho = 4.85 / 1.64
cells = (12, 14)


def overlap(g, b, s):
    return np.clip(.5 + (b - g) / s, 0., 1.)


def decide(pair, flips=0):
    x, y = pair
    delta = y[1] - x[1]
    nu = max(np.ptp(x), np.ptp(y))
    theta = max(.025, 3 * nu)
    return float(delta), float(theta), bool(flips or abs(delta) >= theta)


def layer_counts(axis, radius):
    xy = np.sort((axis[:, None]**2 + axis**2).ravel())
    # Count in each horizontal slice. Preserve floating point association of producer.
    return np.array([np.count_nonzero(xy + h*h <= radius**2 + (1e-12 if radius == .5 else 0.)) for h in axis])


@lru_cache(None)
def seed(c, am, mode):
    s = .5 / c
    r = 3. if am else .5
    k = ceil(r/s)
    axis = np.arange(-k, k+1)
    if mode == 'code':
        if am:
            z = (axis + .5) * (1. / (20*c) / 2)
            count = layer_counts(z, r/20)
            z = z * 20
        else:
            z = axis.astype(np.float32) * s
            count = layer_counts(z, r)
    else:
        z = axis + (.5 if am else 0.)
        count = layer_counts(z, k)
        z *= s
    n = count.sum()
    vol = (4*pi/3) * (r/20)**3 / n
    if not am:
        vol = float(np.float32(vol))
    mass = (vol if mode == 'code' else (s/20)**3) * (rho if am else 1.)
    sel = (count > 0) & (r - z < .20)
    return z[sel], count[sel], int(n), mass


def read(c, am, gap, mode, hard=False):
    z, cnt, _, mass = seed(c, am, mode)
    s = .5/c
    if mode == 'code':
        # Synthetic heights, not a packed bed. Lid = 15 um. Only z contributes.
        if am:
            pt = np.float32((15-gap-3)/20 + z/20)
        else:
            pt = (np.float32(15-gap-.5) + z) * np.float32(.05)
        g = (.75 - pt.astype(np.float64))*20
    else:
        g = gap + (3 if am else .5) - z
    w = []
    for b in .10 + np.array([-.5, 0., .5])*s:
        phi = overlap(g, b, s)
        if hard:
            phi *= (g <= b)
        w.append(np.sum(np.repeat(phi*mass, cnt), dtype=np.float64))
    return np.array(w), float(min(g))


def rigid(mode, ac, sc, hard=False, show=False):
    S, closest = [], []
    for c in cells:
        A = sum(n * read(c, True, g, mode, hard)[0] for n, g in ac)
        B = sum(n * read(c, False, g, mode, hard)[0] for n, g in sc)
        assert min(A+B) > 0
        S.append(A / (A+B))
        gaps = [read(c, True, g, mode, hard)[1] for n, g in ac for _ in range(n)]
        closest.append(np.array(gaps + [1.]*(16-len(gaps))))
        if show:
            print(c, 'S[-,0,+]', S[-1], 'nu', round(float(np.ptp(S[-1])), 10), 'top_AM_gaps', sorted(set(gaps)))
    g, h = closest
    flips = int(np.sum(((g <= .10) & (h > .25)) | ((h <= .10) & (g > .25))))
    assert flips == 0
    return decide(S, flips)


def cap(b):
    return pi*b*b*(3-b/3)


def micro(c, gap=0., shift=(0., 0., 0.)):
    s = .5/c
    a = np.arange(-6*c, 6*c+1) + .5
    x, y, z = [(a+v)*s for v in shift]
    xy = np.sort(((x[:, None]**2) + y**2).ravel())
    z = z[3+gap-z <= .10+s]
    counts = np.searchsorted(xy, 9-z*z, side='right')
    return overlap(3+gap-z, .10+s*np.array([[-.5], [0.], [.5]]), s) @ counts * s**3


def fill_rule(c, n, fill, plane=False, gap=0., rng=None):
    s = .5/c
    v = n*micro(c, gap) if rng is None else sum(micro(c, gap, rng.uniform(-.5, .5, 3)) for _ in range(n))
    b = .10+s*np.array([-.5, 0., .5])
    if plane:
        t = (np.arange(6)+.5)*s
        se = fill*s*(overlap(t, b[:, None], s) @ (400-n*pi*np.maximum(0., 6*(t-gap)-(t-gap)**2)))
    else:
        se = fill*(400*b - n*cap(b-gap))
    return rho*v / (rho*v + se)


def stats(label, samples):
    data = [decide(pair) for pair in samples]
    nu = [float(np.ptp(x)) for pair in samples for x in pair]
    d, t, f = zip(*data)
    print(label, 'signal', sum(f), '/', len(f), 'fixed', sum(abs(x)>=.025 for x in d),
          'max|d| %.8f nu %.8f..%.8f theta %.8f..%.8f' % (max(map(abs, d)), min(nu), max(nu), min(t), max(t)))
    return data


if __name__ == '__main__':
    np.set_printoptions(precision=10)
    fills = [.9, .6, .3, .15]
    stats('cx01', [[fill_rule(c, n, f, p) for c in cells] for n in (4, 8, 12) for f in fills for p in (False, True)])
    stats('scan n8 f.6', [[fill_rule(c, 8, .6, gap=t) for c in cells] for t in np.linspace(0, .06, 25)])
    rng = np.random.default_rng(20261221)
    stats('phase n8 f.6 seed20261221', [[fill_rule(c, 8, .6, rng=rng) for c in cells] for i in range(100)])
    extra = stats('8->9, share only', [[fill_rule(12, 8, f), fill_rule(14, 9, f)] for f in fills])
    print('extra', extra)
    for mode in ('cx', 'code'):
        for c in cells:
            print(mode, c, 'AM/SE n', *[seed(c, am, mode)[2] for am in (True,False)])
        print('8 + 100/200/400', [rigid(mode, [(8, 0.)], [(n, 0.)]) for n in (100,200,400)])
        control = rigid(mode, [(1, 0.)], [(1, 0.)])
        print('control', control)
        target = ([(1,.017),(4,.090)], [(45,.037)])
        main = rigid(mode, *target, show=True)
        print('same geometry, N_flip=0', main, 'ii target only?', main[2] and not control[2])
        print('pre-filter at g<=b', rigid(mode, *target, hard=True))
        assert not control[2] and main[2]

    # Falsify the universal statement about within-band change, L228.
    moved = []
    for c, gap in [(12,0.),(14,.08)]:
        a, m = read(c,True,gap,'code')
        b = 40*read(c,False,0.,'code')[0]
        print('moving one, point gap',c,m)
        assert m < .10
        moved.append(a/(a+b))
    print('one within band, N_flip=0',decide(moved))
    assert decide(moved)[2]
    # Single point width at g>b, with one SE point fully inside.
    print('g=.11 at 12c, phi',float(overlap(.11,.10,.5/12)))
