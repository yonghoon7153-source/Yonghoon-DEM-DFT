import sys
sys.path.insert(0, sys.argv[2])
import recheck as R
from pathlib import Path
NEW = Path(sys.argv[1])
r72 = R.load(NEW / "curve_run72_7x7_m26_c1e6.csv")
r74 = R.load(NEW / "curve_run74_7x7_m26_hht30_trim1.csv")
r71 = R.load(NEW / "curve_run71_7x7_m20_load_unload.csv")
for u in (0.0070992, 0.007137, 0.018, 0.020, 0.022, 0.0224145, 0.025, 0.0278):
    print('u=%.4f mm  phi72=%.5f' % (u*1e3, R.phi_at_u(r72, u)), ' phi71=%.5f' % R.phi_at_u(r71, u))
# LR #74: first row where LR > 4 %, and count rows LR>4 from there
lr = [r for r in r74 if r['phase']=='load']
first = next(r for r in lr if r['LR_asym_pct'] > 4.0 and r['u_m'] > 0.002)
print('74 first LR>4%%: u=%.4f mm LR=%.2f' % (first['u_m']*1e3, first['LR_asym_pct']))
seq = [(round(r['u_m']*1e3,3), round(r['LR_asym_pct'],2)) for r in lr if r['u_m'] >= first['u_m']]
print('74 LR seq from there:', seq)
inc = all(b[1] >= a[1] for a, b in zip(seq, seq[1:]))
print('monotone increasing?', inc, 'max', max(s[1] for s in seq), 'last', seq[-1])
# #72 and #73 when LR first > 1 %
for name, rr in (('72', r72), ('73', R.load(NEW / "curve_run73_7x7_m26_c1e5_nl35.csv"))):
    l = [r for r in rr if r['phase']=='load' and r['u_m'] > 0.002]
    f1 = next((r for r in l if r['LR_asym_pct'] > 1.0), None)
    f4 = next((r for r in l if r['LR_asym_pct'] > 4.0), None)
    print(name, 'first LR>1%% at u=%.3f mm' % (f1['u_m']*1e3), ' first LR>4%% at u=%.6f mm' % (f4['u_m']*1e3), ' rows after first>4:', sum(1 for r in l if r['u_m'] >= f4['u_m']), 'time span s', l[-1]['time_s']-f4['time_s'])
