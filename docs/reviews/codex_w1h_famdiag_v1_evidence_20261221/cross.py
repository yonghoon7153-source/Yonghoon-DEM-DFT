"""Q-B and Q-D, layer fixtures only. Rows are clouds. Columns are grids."""
import numpy as np
from band import cells, decide, overlap


def ratio(a, d):
    if not np.isfinite([a, d]).all():
        raise ArithmeticError('NONFINITE_MEASURE')
    if not d:
        raise ArithmeticError('ZERO_DENOMINATOR')
    q = float(a/d)
    if not np.isfinite(q):
        raise ArithmeticError('NONFINITE_MEASURE')
    return q


def share(m, am, weight):
    return ratio(np.sum(m[am]*weight[am]), np.sum(m*weight))


def layer(a, b, m, am):
    return a+(b-a)*(np.arange(200)+.5)/200, np.full(200, m/200), np.full(200, am)


def profile(*layers):
    return tuple(np.concatenate(v) for v in zip(*layers))


def band(cloud, c):
    g, m, am = cloud
    s = .5/c
    return np.array([share(m, am, overlap(g, b, s)) for b in [.1-s/2, .1, .1+s/2]])


def static(cloud, v, lid):
    g, m, am = cloud
    L = lid*v
    z = (lid - g)*v
    k = np.floor(z-.5)
    f = z-k
    w = (.5*(1.5-f)**2, .75-(f-1)**2, .5*(f-.5)**2)
    assert np.max(abs(sum(w)-1)) < 1e-14
    e = sum(a*np.clip(k+j+.5-L, 0, 1) for j,a in enumerate(w))
    return share(m, am, e)


def split(rep, geo, ctrl='absent'):
    if any(abs(x) >= .025 for x in geo):
        return 'inseparable'
    if all(abs(x) < .025 for x in rep):
        return 'not_met'
    if min(abs(x) for x in rep) < .025 or rep[0]*rep[1] <= 0:
        return 'uncertain'
    return {'absent':'met','present':'shared','uncertain':'uncertain'}[ctrl]


def check(clouds, lids, grid_phase=False):
    # cx fixtures assign phases to grids. New fixtures use lid(p) as in section 3-5.
    r = np.array([[static(cloud, v, (1000+lids[j])/v if grid_phase else lids[i])
                   for j, v in enumerate(cells)] for i,cloud in enumerate(clouds)])
    rep, geo = r[:,1]-r[:,0], r[1]-r[0]
    assert np.allclose(r[1,1]-r[0,0], rep+geo[::-1], rtol=0, atol=2e-15)
    d,t,b = decide([band(cl,c) for cl,c in zip(clouds,cells)])
    # All fixtures have N_flip=0. For negative controls use the same shallow
    # AM and SE depth and the same mass ratio on each grid (rep=0, delta=0).
    print('lids/phases', lids, 'd %.10f theta %.10f' % (d,t), 'ii', b,
          'S', r.ravel(), 'rep', rep, 'geo', geo, 'iii', 'blocked' if b else split(rep,geo))
    return r,rep,geo


def two(L, r=1.):
    z = np.float32((L-np.array([.01,.05]))/20)
    return L - 20*z.astype(np.float64), np.array([r,1.]), np.array([True,False])


if __name__ == '__main__':
    np.set_printoptions(precision=13, linewidth=180)
    for v in [(0,0), (1,np.nan), (np.inf,1)]:
        try:
            ratio(*v)
        except ArithmeticError as err:
            print('invalid',v,err)
    a = layer(0,.1,2,True)
    se = layer(0,.5,120,False)
    base = profile(a, layer(0,.1,24,False), layer(.1,.5,96,False))
    moved = profile(a, layer(0,.05,20,False), layer(.05,.1,4,False), layer(.1,.5,96,False))
    print('cx02 and cx03 synthetic phases by v')
    for lp in [(.25,.75),(.5,.5),(0.,0.)]:
        check([profile(a,se),profile(a,se,layer(-.02,0,1.2,True))],lp,True)
    for lp in [(.25,.75),(.5,.5),(0.,0.),(.75,.25)]:
        check([base,moved],lp,True)
    print('phase by p, fixed relative depths, equal mass')
    for pair in [(15.,15.),(15.07,15.07),(15.292,15.292),(15.,15.07)]:
        check([two(L) for L in pair],pair)
    print('two concurrent thresholds, shared changes in the same cloud')
    rs = [.39358177272426176, .4351071789856938]
    r,rep,geo = check([two(15.,m) for m in rs], (15.,15.))
    assert np.all((geo>.025)&(geo<.025+1e-9))
    for change in [(0,0),(1,0),(0,1),(1,1)]:
        print('flip',change,split(rep,geo-np.array(change)*9e-10))
    q = r[1].copy()
    q = q*(1-3e-9)/(1-3e-9*q)
    print('joint: reduce AM in p14 by 3e-9 relative. max cell change',max(abs(q-r[1])),
          'geo',q-r[0],split([rep[0],q[1]-q[0]],q-r[0]))
    assert split(rep,geo)=='inseparable' and split([rep[0],q[1]-q[0]],q-r[0])=='met'
    print('two identical near-threshold AM tops, 14 deeper AM grains; other points beyond band')
    # AM top z and SE near points stored in box units as float32, lid in float64.
    from band import seed
    def flip_case(delta):
        shares, gaps = [], []
        for c,dist in [(12,.10+delta),(14,.30)]:
            lid = .75+dist/20
            tops = np.array([.75]*2+[.70]*14+[lid-.02/20]*400,dtype=np.float32)
            g = (lid-tops.astype(np.float64))*20
            m = np.array([seed(c,True,'code')[-1]]*16 + [seed(c,False,'code')[-1]]*400)
            gaps.append(g[:16])
            shares.append(band((g,m,np.arange(len(m))<16),c))
        flips = (gaps[0] <= .10) & (gaps[1] > .25)
        print('gap',gaps[0][0],gaps[1][0],'flips',int(flips.sum()), 'share-only',decide(shares),
              'ii',decide(shares, int(flips.sum()))[2])
        assert not decide(shares)[2]
        return flips
    flips = flip_case(-4e-10)
    assert flips.sum()==2 and not flip_case(4e-10).any()
    print('remove 1st only',bool(flips[1:].any()),'remove 2nd only',bool(flips[0]),'remove both',bool(flips[2:].any()))
