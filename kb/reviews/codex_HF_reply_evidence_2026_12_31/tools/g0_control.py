"""HF. Is completion of all four G0s with a rejected potential an actual control-flow barrier?
Call the pinned Runner.go with an inert receiver. No authorisation is granted, no
Runner is initialised, no child is started. Run.check, plan, table, text, gates are real.
Fresh z rows and job boundaries ONLY are simulated. Stop before first non-G0 work.
"""
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import patch
import sys, tempfile, json
if not __debug__:raise RuntimeError("Do not run with -O")
root=Path(__file__).resolve().parents[1]/'snapshot'
sys.path.insert(0,str(root/'tools/sib'))
import red_orca as r
src=root/'db/inputs/sib_reduction_2026_12_30'
out=Path(sys.argv[1]).resolve();out.mkdir(exist_ok=True,parents=True)
class ReachedProductionBoundary(Exception):pass
class Inert(r.Run):
    cap=8
    min_np=4
    decision='SIMULATION_ONLY'
    def __init__(self,w,case):
        super().__init__(str(src),str(w))
        self.case=case
        self.requests=[]
    def on_signal(self,*a):raise AssertionError()
    def probe(self,budget):return None
    def board(self,**kw):pass
    def stop(self,rc,msg):return rc
    def mark(self,*a):pass
    def one(self,name,*a,**kw):
        self.requests.append(name)
        if not name.startswith('g0_'):
            raise ReachedProductionBoundary(name)
        return {'wall_s':0}
    def read(self,x,lv,rec):
        assert x['kind']==lv=='z'
        name=x['species'][3:]
        assert name in r.RULE['g0']
        if self.case=='technical_error':
            assert 'version' not in r.SOFT
            return dict(state=None,ok=False,G=None,code='version',why=['mock'])
        delta=.2 if name=='fec' and self.case=='bad_G0' else 0.0
        G=0.0 if x['q']==0 else -(r.RULE['g0_ref']+r.RULE['g0'][name]+delta)/r.EV
        return dict(ok=True,code=None,state='z',G=G)
    def after(self,*a):pass
def check(case):
    with tempfile.TemporaryDirectory(dir=out) as w, ExitStack() as st:
        sim=Inert(w,case)
        # Force no machine probe, no signal changes and no subprocess use.
        for obj,key,val in [(r,'say',lambda *a:None),(r.Z,'host_facts',lambda:(8,0.,100000)),
                            (r.Z,'rank_budget',lambda *a:8),(r.Z,'proc_start',lambda *a:0),
                            (r.Z,'disk_free_gb',lambda *a:100),(r.signal,'signal',lambda *a:None)]:
            st.enter_context(patch.object(obj,key,val))
        st.enter_context(patch.object(r.signal,'SIGHUP',getattr(r.signal,'SIGHUP',-10),create=True))
        st.enter_context(patch.object(r.subprocess,'Popen',side_effect=AssertionError('no subprocess allowed')))
        called=st.enter_context(patch.object(r,'gates',wraps=r.gates))
        rc=next_job=None
        try:rc=r.Runner.go(sim)
        except ReachedProductionBoundary as e:next_job=e.args[0]
        count=called.call_count
        gate=r.gates(sim,{},{}).get('G0',{}).get('ok')
        nz=sum(q.startswith('g0_') for q in sim.requests)
        if case=='technical_error':assert rc==4 and nz==1 and next_job is None
        else:assert gate is (case=='good_G0') and next_job.startswith('na_ec__') and nz==15 and count==0
        return dict(simulated_z_calls=nz,independent_G0_result=gate,
                    gates_called_during_go=count,go_rc=rc,first_non_G0_requested=next_job)
report={'scope':'Synthetic rows and stub machine; reachability AFTER assumed preflight only. No live process. A null go_rc means we intercepted the next request, not a successful exit.',
        'cases':{k:check(k) for k in ('good_G0','bad_G0','technical_error')}}
s=json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)
(out/'g0_control.json').write_text(s+'\n',encoding='utf8',newline='\n')
print(s)
