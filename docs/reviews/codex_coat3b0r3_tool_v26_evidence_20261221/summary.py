"""Summary vs archive and repeat identity. No physical runs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import sys
from scripts import test_coating_mpm_stage3b0_r3 as t
d=t._drv()
print(sys.version.split()[0])
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    out=root/'out'
    suite={k:[t._v2_att(d,k,1)] for k in t.TAGS}
    t._v2_write(d,out,suite)
    data=d.load_out(out)
    s=d.make_summary(out,wall_s=0)
    for key in ('clean','wall_s','env','code_sha256','physics_result','wrong hash','missing code'):
        item=deepcopy(s)
        if key=='wall_s':
            item[key]={'gates':{}}
        if key in ('env','code_sha256'):
            item[key]['gates']={}
        if key=='physics_result':
            assert item[key] is False
            item[key]=0
        if key=='wrong hash':
            item['code_sha256']['files'][t.DRIVER_REL]='a'*64
        if key=='missing code':
            del item['code_sha256']
        d._atomic_write_json(out/d.SUMMARY_NAME,item)
        ok=d.verify_summary(item,data)['pass']
        rc,_=d.make_bundle(out_dir=out,run_dir=root,dest=root/(key+'.tgz'),partial=False,
                           extra_paths=[],deny_tokens=[])
        print('summary',key,ok,rc)
a=[t._v26_exc_att(d,t._v25_kx(),i,calls=t._R7_R5) for i in (1,2)]
for r in a:
    r['receipt']['status']='EXCEPTION:KeyError'
out=t._v25_r7(d,a)
print('status KeyError / type ArithmeticError',out['r7']['class'],out['verdict'],out['verify_rc'])
a=[]
for i in (1,2):
    r=t._v2_att(d,'R7',i,core_mut=lambda c:c['ledger_summary'].update(cum_D_c=float('inf')),
                extra_records=[t.nf_step(k,'PINCH',s,s,sign) for s in ([9] if i==1 else [9,10])
                               for k,sign in [('K_before','+inf'),('w_blade','-inf')]])
    a.append(r)
out=t._v25_r7(d,a)
print('same first, second step only in repeat',out['att'][0]['identity']==out['att'][1]['identity'],
      out['r7']['class'],out['verdict'],out['verify_rc'])
