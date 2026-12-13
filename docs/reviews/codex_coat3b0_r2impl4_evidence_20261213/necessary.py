"""Check a necessary relation for three positive-duration windows on the SAME nonnegative signal.
Independent arithmetic only. Read saved local evidence in cwd without importing the runner.
"""
from decimal import Decimal as D
from pathlib import Path
import json
def load(name):
    return json.loads(Path(name+'.json').read_bytes(),parse_float=D)
def band(name,x,y,z):
    lo,hi=max(x/2,z),min(x,z*2)
    close=D('1.0000000001')
    return dict(id=name,half=x,mean=y,double=z,lower=lo,upper=hi,possible_at_pair_test=lo<=y*close and y<=hi*close)
out=[]
data=load('bands')
assert data['n']*data['dt'] > data['W']*2 and data['k']*data['dt']<data['W']/2
for i,c in enumerate(data['cases']):
    a,b=c['normal'],c['mutated']
    analytical=(D(data['k']-1)+D(c['peak']))*data['dt']/data['W']
    assert abs(analytical-a['W_mean'])<=D('1e-10')*analytical
    for j,d in enumerate((a,b)):
        out.append(band('up_'+str(i)+'_'+str(j),d['W_half_mean'],d['W_mean'],d['W_double_mean']))
        assert out[-1]['possible_at_pair_test']==(j==0)
    assert a['verdict']=='3B0_R2_HOLD' and not a['child_calls']
    assert b['bundle_rc']==(2 if i==0 else 0) and b['child_calls']==i
    if i==1:
        assert b['W_mean']<=c['count_bound'] and b['W_mean']>c['double_window_bound']
        assert b['env_verdict']==b['verdict']=='3B0_R2_PASS' and b['cached'] and b['consistent']
        assert b['manifest_exact'] and b['sha256sum_rc']==0
for d in load('bound_export'):
    x,y,z=(d['windows'][name]['measured'] for name in ['P_bar_W_half','P_bar_W','P_bar_W_double'])
    for j,val in enumerate([y,d['replaced_P_bar_W']]):
        out.append(band('down_'+str(d['k'])+'_'+str(j),x,val,z))
        assert out[-1]['possible_at_pair_test']==(j==0)
    a,b=d['archive_tests'][-2:]
    assert a['verdict']=='3B0_R2_HOLD' and b['env_verdict']=='3B0_R2_PASS' and b['manifest_exact'] and b['rc']==0
for d in load('pinch_lower'):
    x,y,z=(d['true_windows'][name] for name in ['P_bar_W_half','P_bar_W','P_bar_W_double'])
    for j,val in enumerate([y,d['modified_only']['P_bar_W']]):
        out.append(band('middle_'+str(d['k'])+'_'+str(j),x,val,z))
        assert out[-1]['possible_at_pair_test']==(j==0)
    assert d['baseline']['eval_verdict']=='3B0_R2_HOLD' and d['altered']['eval_verdict']=='3B0_R2_PASS'
Path('necessary.json').write_bytes((json.dumps(dict(scope='necessary, not sufficient',normal=6,mutations_excluded=6,rows=out),indent=2,default=str)+'\n').encode())
print(len(out),'rows checked')
