"""Narrow checks of the preregistration against named source files. Synthetic SE only."""
import ast
from hashlib import sha256
from pathlib import Path
import math
import numpy as np
from band import seed

D = Path('docs/reviews/suyoung_3d_w1h_fam_diag_20261221')
draft = (D/'preregistration_draft_v1.md').read_text(encoding='utf-8')
p = Path('scripts')
src = {}
for name in ['suyoung_3d_am_benchmark','suyoung_3d_stage4_dev','additives','suyoung_3d_wave1g','suyoung_3d_wave1h']:
    bs = (p/(name+'.py')).read_bytes()
    src[name] = bs.decode('utf8')
    size = 0 if name.endswith('1h') else 8 if name.endswith('1g') else 64
    if size:
        assert sha256(bs).hexdigest()[:size] in draft.splitlines()[8]
    print(name,'hash checked digits',size)
for f,lo,hi,role in [('1g',140,151,'G0'),('1h',229,242,'G1'),('1h',244,257,'G3')]:
    chunk = src['suyoung_3d_wave'+f].splitlines()[lo-1:hi]
    fields = {'npz_bytes', 'npz_sha256', 'receipt_sha256'} if f=='1g' else {
        'npz_bytes','npz_sha256','raw_receipt_sha256','repo_masked_receipt_sha256'}
    for line in chunk:
        key,sep,v = line.strip().partition(': ')
        key = key.strip('"')
        if key in fields:
            value = ast.literal_eval(v.rstrip(','))
            n = 8 if f=='1h' and 'receipt' in key else 64
            assert (format(value,',') if isinstance(value,int) else value[:n]) in draft
            print(role,key,'match',n if isinstance(value,str) else value)
            fields.remove(key)
    assert not fields
a = src['suyoung_3d_am_benchmark'].splitlines()
for line,part in [(3491,'+ 0.5'),(3504,'n_pts_am'),(3638,'se_fids='),
                  (3672,'am_gids'),(3696,'is not None'),(4328,'floor'),(4330,'0.75'),
                  (4443,'0.5 - z_lid'),(4444,'gv[2] > v_plate_z'),(4965,'float(n_sub_h)'),
                  (4968,'pt_am / max(p_top_hold, 1e-12)'),(4976,'steps_load_done + steps_hold_done'),
                  (4979,'round(f_am_top_hold, 4)'),(5170,'_sha256_file_hex(saved_npz_p)'),
                  (5249,'steps_load='),(5250,'steps_hold='),(5274,'f_am_top_hold_end')]:
    assert part in a[line-1], line
    print('producer',line,part)
def cp(e, nu, rho):
    return math.sqrt(e*(1-nu)/((1+nu)*(1-2*nu)*rho))
cs, ca = cp(22.06,.36,1.), cp(140.,.25,4.85/1.64)
target = 400*.2/(20*6*cs)
print('target',target)
# Extract one pure seeding function. Do not import or run any producer workflow.
fn = next(x for x in ast.parse(src['suyoung_3d_stage4_dev']).body if isinstance(x,ast.FunctionDef)
          and x.name=='seed_3d_spheres_points')
scope = {'np':np,'math':math}
exec(compile(ast.Module(body=[fn],type_ignores=[]),'synthetic_se','exec'),scope)
for c in (10,12,14):
    dt = .2/(20*c*max(cs,ca))
    n = round(target/dt)
    xyz,vol,_,m = scope[fn.name](np.array([[5.,5.,14.5]]),np.array([.5]),20.,20.,18.,c)
    z,cnt,expected,mass = seed(c,False,'code')
    assert expected==m and mass==vol
    print('cells',c,'hold',n,n*dt,'SE count',m,'top gap',float((.75-xyz[:,2].max())*20),
          'AM nominal setback',.25/c,'total pts',16*seed(c,True,'code')[2]+2555*m)
