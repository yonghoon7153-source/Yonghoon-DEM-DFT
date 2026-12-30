"""Synthetic number tests through the offline judge with its real plan.
No beds, no GPU or simulations. Curves, fit, settings and map are test data.
Every temporary fixture is labelled synthetic and removed after the check.
"""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import c_compare as comp
from c_blind import grade, cases, make

j,p,r=comp.j,comp.p,comp.r
def raw(o):
    return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(b):
    return hashlib.sha256(b).hexdigest()
meta=dict(label=p['label'],physics_result=False,synthetic=True,plan_sha256=sha(raw(p)))
h=9.
area=p['box']['lx_um']*p['box']['ly_um']
def toy_map(pack):
    m=io.BytesIO()
    v=p['map_voxel_um']
    shape=tuple(round(x/v) for x in [p['box']['lx_um'],p['box']['ly_um'],h])
    np.savez_compressed(m,grain=np.ones(shape,dtype=np.uint16),
                        is_am=np.arange(pack['n_am']+pack['n_se'])<pack['n_am'],
                        voxel_um=v,height_um=h,synthetic=True)
    return m.getvalue()
maps={k:toy_map(v) for k,v in p['packs'].items()}
def fixture(d,path):
    seen=comp.translate(d)
    recorded={}
    files={'plan.json':raw(p),'MANIFEST.json':raw(dict(meta,stage=p['stage'],ending=None)),
           'out/fit.json':raw(dict(meta,run=p[r.FIT]['run'],status='FITS',attempts=[]))}
    for spec in p['walk']['runs']:
        k=spec['run']
        b,pack,lid=p['beds'][r.key(spec)],p['packs'][spec['pack']],p['lids'][spec['lid']]
        still=p['still'][str(spec['cells'])]
        steps=still['steps']
        assert not seen[k]['failed']
        m=maps[spec['pack']]
        sh,sf=seen[k]['share'],seen[k]['solid']
        por=1-b['solid_um']/h
        row=dict.fromkeys(r.CURVE,0)
        row.update(phase='hold',lid_height_um=h,p_lid_gpa=.3,p_floor_gpa=.3,p_lid_max_gpa=.3,
                   p_inside_gpa=.3,am_share_inside=sh,solid_fraction=sf,porosity=por,am_share_lid=sh,
                   am_share_floor=sh,am_lid_gpa=[.3*sh/16]*16,am_floor_gpa=[.3*sh/16]*16)
        load=[dict(row,phase='load',steps=20*(i+1),p_lid_gpa=pressure,lid_v=-lid['mach']*(lid['slow_factor'] if i else 1.))
              for i,pressure in enumerate((.04,.3,.3,.3))]
        hold=[dict(row,steps=80+20*(i+1)) for i in range(steps//20)]
        files[f'out/curves/{k}.csv']=(','.join(r.CURVE)+'\n'+''.join(','.join(str(f[a]) for a in r.CURVE)+'\n' for f in load+hold)).encode()
        files[f'out/windows/{k}.txt']=b''.join(raw(f) for f in hold)
        files[f'out/maps/{k}.npz']=m
        vol=area*h
        table=dict(height_um=h,am=[sh*.3*vol/20]*20,se=[(1-sh)*.3*vol/20]*20,am_um3=[sf*vol/40]*20,
                   se_um3=[sf*vol/40]*20,grains_band=[v*.3*vol/2 for v in seen[k]['grains']],
                   grains_whole=[v*.3*vol for v in seen[k]['grains']],behind={'am':0},behind_um3={'am':0,'se':0})
        settings=dict(code_sha256=p['code']['files'][j.mk.ENGINE],old_program_sha256=p['code']['files'][j.OLD],
                      transfer=p['engine']['transfer'],contact=p['engine']['contact_rule'],touch=p['engine']['touch_rule'],
                      wall_touch=p['engine']['wall_touch_rule'],friction=[[spec['mu_am']]*2,[spec['mu_am'],spec['mu']]],
                      target_gpa=p['target_gpa'],platen_mach=lid['mach'],slow_at=lid['slow_at'],slow_factor=lid['slow_factor'],
                      servo_kp=lid['servo_kp'],damp_hold=p['damp_hold'],hold_steps=p['hold_steps'],
                      **{'material_0_AM_'+q:v for q,v in j.AM.items()},
                      **{'material_1_SE_'+q:v for q,v in dict(j.SE,sigma_y_gpa=spec['sy']).items()})
        common=dict(meta,engine_name=k,run=k,spec=spec)
        files[f'out/runs/{k}.json']=raw(dict(common,attempts=[],status='DONE',failed=0))
        obs=dict(common,window=r.window_of(hold,steps)[1],loads=table,at_end=dict(share=sh,lost=0),map={'sha256':sha(m)},
                 pairs=[],points=b['points'],surface_points=b['marks'],steps=steps+80,steps_hold=steps,
                 still=dict(met=True,lid_mpa=300.,floor_mpa=300.,porosity_change_pct=0),slowed=None,
                 start_porosity_pct=55,bed_sha256=sha(('fixture_'+k).encode()),pack_sha256=pack['sha256'],
                 engine_sha256=settings['code_sha256'],fast_math=False,transfer=settings['transfer'])
        recorded[k]=dict(failed=0,**r.told(obs))
        files[f'out/readings/{k}.json']=raw(obs)
        bed=dict(kind='packing',pack=spec['pack'],pack_sha256=pack['sha256'],seed=pack['seed'],n_se=pack['n_se'],n_am=pack['n_am'],
                 cells_per_d_se=spec['cells'],shifted_cells=spec['shift'] if any(spec['shift']) else None)
        sched=dict(ended='hold',steps_hold=steps,still_rule=still,servo_mean_frames=p['servo_mean_frames'])
        part=dict(settings=settings,fast_math=False,arch=p['arch'],last_step=steps+80,schedule=sched)
        files[f'out/beds/{k}.json']=raw(dict(synthetic=True,bed=bed,points=b['points'],surface_points=b['marks'],
                                              grid=b['grid'],bed_sha256=obs['bed_sha256'],parts=[part]))
    files['MANIFEST.json']=raw(dict(meta,stage=p['stage'],ending=r.walk(p,recorded)['ending']))
    files['SHA256SUMS']=''.join(sha(buf)+'  '+name+'\n' for name,buf in files.items()).encode()
    with tarfile.open(path,'w:gz',compresslevel=1) as tf:
        for name,buf in files.items():
            info=tarfile.TarInfo(name)
            info.size=len(buf)
            tf.addfile(info,io.BytesIO(buf))

if __name__=='__main__':
    examples=cases()
    tests={k:examples[k] for k in ('fixed','inside8','outside8','inside12','outside12','fallback_fail6')}
    tests['slope_022']=make(('.90','.91281','.92000'),spread='.00139')
    for g in ('.0282','.0565','.0843'):
        tests['seeds_'+g]=make(('.80','.83','.83'),offset=g)
    print('SYNTHETIC ONLY, DEVELOPMENT_DATA_ONLY, physics_result false. No simulation or existing return.')
    for name,d in tests.items():
        expected=grade(d)
        with tempfile.TemporaryDirectory() as tmp:
            tgz=Path(tmp)/'fixture.tgz'
            fixture(d,tgz)
            run=subprocess.run([sys.executable,'-B','scripts/suyoung_3d_stage4_judge.py',str(tgz),'--save',tmp],
                               stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            if run.returncode not in (0,1):
                raise RuntimeError(run.stderr.decode())
            result=json.loads((Path(tmp)/'judge_stage4.json').read_bytes())
            assert len(result['readings'])==14
            tag=result['ending']
            assert run.returncode==int(tag not in ('EIGHT','TWELVE'))
            assert j.SAYS[tag] in run.stdout.decode()
            print(name,'text',expected['result'],expected.get('runs','-'),'cli',tag,result['packings'],'rc',run.returncode,'n',len(result['readings']))
            print('  both-packing max error 8,12: text',' '.join('%.10g'%float(x) for x in expected['err']),'cli',
                  ' '.join('%.10g'%max(v['share']['on'][k] for v in result['left'].values()) for k in ('8','12')))
            print('  actual next',result['next'])
