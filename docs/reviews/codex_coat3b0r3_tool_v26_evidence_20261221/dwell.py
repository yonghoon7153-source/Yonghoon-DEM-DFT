"""Test 12 geometry on a short, unregistered smoke schedule only."""
import math
from scripts import test_coating_mpm_stage3b0_r3 as t
d = t._drv()
dt=t.cm.dt_cfl(12)
n=int(math.ceil(2*t.s3b.W_C309/dt))+12
p=[('PINCH',n,dt,0.,-t.cm.V_B), ('DWELL',20,dt,0.,0.),
   ('RELEASE',20,dt,0.,t.cm.V_B), ('HOLD_FREE',20,dt,0.,0.)]
eng=t.cm.load_engine(t.REPO)
g=t.r2.build_stage3b_r2_cluster_geometry(seed=202,cells=12)
class DropOnce(list):
    def append(self,x):
        if not hasattr(self,'did'):
            self.did=True
            raise MemoryError('one append')
        super().append(x)
for k in (0, 1, 10, 11, 20):
    def inject(o,**kw):
        if kw['phase']=='DWELL' and kw['phase_step']==k:
            o.dwell_ps=DropOnce(o.dwell_ps)
    r=d.run_smoke(eng,cells=12,seed=202,phases=p,y_blade0=float(g['y_top0']),y_b_end_snap=None,test_hook=inject)
    c=d.classify_attempt(r,None,None,check_identity=False,run_record_required=False)
    o=r['observer']
    print('smoke', n, 'DWELL drop', k,'errors',o['memory_errors'],
          'P_dwell core/obs',r['core_result_raw']['P_dwell'],o['loads_observed']['P_dwell'],
          c['class'],c['tech_reasons'][:3],d.resolve_arm([c]).get('next_action'))
