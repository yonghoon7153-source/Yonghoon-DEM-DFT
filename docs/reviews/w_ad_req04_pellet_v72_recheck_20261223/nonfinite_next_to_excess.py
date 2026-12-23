import sys
sys.dont_write_bytecode = True
root = sys.argv[1]; sys.path.insert(0, root + '/scripts')
import req04_weak_boundary as wb, test_req04_weak_boundary as t
bed = {k: r for k, r in t.campaign().items() if k[1:3] == ('10', '211')}
full = bed['main', '10', '211', '0.56']
for k in bed:                                   # nobody breaks
    r = bed[k]._replace(breaks=())
    for s in ('hold_2p5', 'hold_3p0'): r = t.with_hold(r, s, forces=dict(full.holds[s].forces))
    bed[k] = r
edge = {p.pid for p in full.particles if p.boundary}
print('boundary bonds', [b.bond_id for b in full.bonds if b.i in edge or b.j in edge])
def change(what):
    out = dict(bed); k = ('main', '10', '211', '0.28'); r = out[k]; f = dict(r.holds['hold_2p5'].forces)
    for b, c, x in what: f[b] = f[b][:c] + (x,) + f[b][c + 1:]
    out[k] = t.with_hold(r, 'hold_2p5', forces=f); return out
for name, what in (('exceed alone (bond 33 Fs +0.5)', [(33, 1, '1.1')]), ('nonfinite alone (bond 37 Fs nan)', [(37, 1, 'nan')]), ('both, same component', [(33, 1, '1.1'), (37, 1, 'nan')]), ('both, other component', [(33, 1, '1.1'), (37, 2, 'nan')])):
    cells = [c for c in wb.decide(t.PLAN, list(change(what).values()), t.TESTS) if c.key in bed]
    print(name, '|', sorted({c.verdict for c in cells}), '|', sorted({w for c in cells for w in c.why}))
