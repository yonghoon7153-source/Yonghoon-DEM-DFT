"""Generator-only tests, simulated scans. No executable is launched.
Runs with NumPy only. The sealed structures and repository are read-only."""
from pathlib import Path
import sys,json,tempfile,math,unittest.mock as mock,subprocess
import numpy as np
if not __debug__:raise RuntimeError("run without -O")
root=Path(__file__).resolve().parents[1]/'snapshot'
sys.path.insert(0,str(root/'tools/sib'))
import red_starts as g
out=Path(sys.argv[1]).resolve();out.mkdir(exist_ok=True,parents=True)
class Scans:
    def __init__(self):self.starts=[]
    def scan(self,Z,X,q,uhf,i,j,lo,hi,n):
        self.starts.append(float(np.linalg.norm(X[i]-X[j])))
        d=np.linspace(lo,hi,n)
        # E_fwd and E_rev are strictly separated at every common distance.
        ee=-(d-1.8)**2*.001+(.002 if lo>hi else .0)
        return ee,[np.array([[0.,0.,0.],[v,0.,0.]]) for v in d]
    def opt(self,Z,X,q,uhf):
        return -1.,np.array([[0.,0.,0.],[3.7,0.,0.]]),[]
X=np.array([[0.,0.,0.],[1.3,0.,0.]])
Z=['C','F']
x=Scans();m=g.meet(x,Z,X,0,'f',0,1,1.3)
op=float(np.linalg.norm(m['o'][0][1][1]-m['o'][0][1][0]))
r={'scope':'Synthetic geometry paths only. No g-xTB process.',
   'reverse_source':{'optimized_open_distance_A':op,'forward_last_distance_A':2.3,'reverse_starts_A':x.starts[1]},
   'crossing':{'min_gap_mock_Eh':.002,'sign_changes':0,'returns_t_seed':m['t'] is not None,'location_A':m['t'][1]}}
assert m['t'] is not None and op==3.7 and x.starts[1]==2.3
# The next test creates residue in a disposable folder. It stubs subprocess.run to exit 7.
with tempfile.TemporaryDirectory(dir=out,prefix='.scan_') as folder:
    f=Path(folder)/'x00001';f.mkdir()
    gtot=21
    frames=''.join('2\nenergy: -1.000\nC 0.0 0 0\nF 4.2 0 0\n' for _ in range(gtot))
    (f/'xtbscan.log').write_text(frames,encoding='ascii')
    with mock.patch.object(g.subprocess,'run',return_value=subprocess.CompletedProcess([],7,stdout='')) as sub:
        res=g.XTB('NO_BINARY',folder,1).scan(Z,X,0,1,0,1,1.3,2.3,gtot)
    assert sub.call_count==1 and res is not None
    r['stale_after_error']={'mock_returncode':7,'requested_range_A':[1.3,2.3],'read_frames':len(res[1]),'first_distance_A':float(np.linalg.norm(res[1][0][0]-res[1][0][1]))}
# Actual local Na-FEC geometries. No energy evaluation.
src=root/'db/inputs/sib_reduction_2026_12_30'
doc,seal=g.R.check(str(src))
s=next(s for s in doc['species'] if s['name']=='na_fec')
r['FEC_sealed_start_lengths']={}
for a in doc['starts']:
    if not (a['species']=='na_fec' and a['kind']=='t' and a['bond']=='f'):continue
    atoms=g.R.read_xyz(src/'starts'/(a['id']+'.xyz'))
    sh=g.R.shape(s,atoms)
    def metric(k):
        i,j,r0=s['bonds'][k]
        return math.dist(atoms[i][1],atoms[j][1]),r0
    d,r0=metric('c2');f,r0f=metric('f')
    r['FEC_sealed_start_lengths'][a['id']]={'d_c2_A':d,'d_f_A':f,'limit_c2_A':1.30*r0,'limit_f_A':1.30*r0f,
        'above_1p3_c2':d>1.30*r0,'above_generator_2p6_c2':d>2.60,'state_shape_flag':sh['끊김']}
    assert 'c2' in sh['끊김'] and d<2.6
assert len(r['FEC_sealed_start_lengths'])==3
(out/'scan_probes.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
print(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False))
