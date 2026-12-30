"""Read only. Create a minimal offline ledger from the byte-exact baseline (LF).
No imports from the project, no jobs, no networking. See README.md.
"""
import collections as co, hashlib, gzip, json, math, sys, re, ast
from pathlib import Path
from common import *
root=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
assert root != out and root not in out.parents
out.mkdir(exist_ok=True,parents=True)
stage=root/'db/raw/li2s_cathode_doping_stage1_2026_12_28'
s=stage/'kgy_END_0'
def lsums(folder,expect):
    sums=folder/'SHA256SUMS'
    assert sha(sums)==expect
    rows={q.removeprefix('./'):a for a,q in [r.split('  ',1) for r in sums.read_text('utf8').splitlines()]}
    assert all(sha(folder/q)==a for q,a in rows.items())
    return len(rows)
pins={}
pins['stage1_n']=lsums(s,'3251cf00a4e98822150464acd725aee1de150b08afd281d306139c1531e33d42')
p=jsonf(s/'stage1_plan.json')
s0,mp,s3=[root/p['sources'][k][0] for k in ('S0','MP','S03')]
for key,folder in zip(('S0','MP','S03'),[s0,mp,s3]):
    pins[key+'_n']=lsums(folder,p['sources'][key][1])
mfile=root/'db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json'
m=jsonf(mfile)
def digest(ob):return hashlib.sha256(json.dumps(ob,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
psha=digest(p)
assert psha==jsonf(s/'stage1_meta.json')['plan_sha256']
assert digest({k:v for k,v in m.items() if k!='seal'})==m['seal']['sha256']
seal=m['seal']['sha256']
assert p['manifest_sha256']==seal=='0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe'
g=root/'db/raw/li2s_cathode_doping_stage0_2026_12_24'
g0=jsonf(g/'g0/g0_verdict.json');g1=jsonf(g/'g1/g1_verdict.json')
assert g0['manifest_sha256']==g1['manifest_sha256']==seal
assert g0['g0']['pass'] is True and g1['g1']['state']=='pass'
for f in [s/'SHA256SUMS',s0/'SHA256SUMS',s3/'SHA256SUMS',mp/'SHA256SUMS',mfile,g/'g0/g0_verdict.json',g/'g1/g1_verdict.json',stage/'read/rank.json',
          *[root/'tools/doping'/('li2s_'+x+'.py') for x in ('stage1','stage2','stage0_run','stage0_refs','screen','orbits')],
          *[root/'kb/reviews/claude_HC_repro_2026_12_30'/x for x in ('checks.py','checks.out','memory.txt')],
          *[root/f for f in [
          'db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json',
          'db/properties/li2s_cathode_doping_stage0_g0_2026_12_24.json',
          'db/properties/li2s_cathode_doping_stage0_g1_2026_12_28.json',
          'db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json',
          'db/properties/li2s_cathode_doping_stage1_reading_2026_12_30.json',
          'db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json',
          'litdb/papers/agarwal2026_umlip_applicability_domain_ssb_interfaces.md',
          'litdb/papers/ahn2026_cej_agno3_pvp_li3n_anodefree.md',
          'litdb/papers/gao2024_cu_i_codoped_li2s_redox_kinetics.md',
          'litdb/papers/hong2026_high_valence_cation_lattice_expansion_li2s_cathode.md',
          'litdb/papers/miura2025_li2s_cus_disordered_antifluorite_cu_dual_site.md',
          'litdb/papers/pan2023_li2s_pi3_cation_anion_dual_doping_li_vacancy_tof_neutron_conductivity.md',
          'litdb/papers/panahianjand2017_li2s_superionic_phase_transition_defect_thermo_aimd.md',
          'litdb/papers/qu2026_chi0_empirical_scaling_laws_graph_free_mlip.md',
          'litdb/papers/sjolin2023_accelerated_workflow_antiperovskite_sse.md',
          'litdb/papers/wang2026_dual_conductivity_li2sexs1x_cathode.md',
          'litdb/papers/zhang2026_anode_free_asslsb_li2s_pi3_na_current_collector.md',
          ]]]:
    pins[f.relative_to(root).as_posix()]=sha(f)
pins['stage1_members']=(s/'SHA256SUMS').read_text('utf8').splitlines()
pins['commit']='623032829ba00c2586aed2ef34d26503ad0713bd'
assert sha(stage/'read/rank.json')=='c5775398f7ae7e317b4da8ca0e9e4460fd602fc32a4ca7cf70b801703b241104'
save(out/'reference_rank.json',jsonf(stage/'read/rank.json'))
def rows(f):
    with (gzip.open(f) if f.suffix=='.gz' else f.open('rb')) as h:
        for l in h:yield json.loads(l)
def stream(q):
    seen=set()
    for r in rows(s/(q+'.jsonl.gz')):
        assert r['task'] not in seen and r['plan']==psha[:16]
        seen.add(r['task']);yield r
def en(r):
    assert r['energy']['status']==r['state']
    return r['energy']['value']
def short(r,key,orbit):
    return [key,orbit,r['state'],en(r),r.get('stress_GPa') if r['state']=='ok' else None,bool(r.get('positions_A')),r.get('converged'),r.get('moved',r.get('reconstructed'))]
cfg=[short(r,*r['task'].split(':',2)[1:]) for r in stream('configs')]
refs={'Se':'Se_4a','CuI':'Cu+I_8c+4a','Zr8c':'Zr_8c','Zr4b':'Zr_4b'}
base0=[short(r,refs[r['family']],r['orbit_id']) for r in rows(s0/'uma/enum_records.jsonl.gz') if r['family'] in refs]
shell=jsonf(mp/'mp/manifest_shell.json')['chemsys']
phcount={}
for cs,ids in p['phases_of'].items():
    assert sorted(ids)==sorted(m['mp_snapshot']['entries'][cs]['selected'])==sorted(x['material_id'] for x in shell[cs]['selected'])
    for x in shell[cs]['selected']:
        pid=x['material_id']
        if pid in phcount: continue
        # Formula from explicit atoms, independent of the formula parser, MP pretty formula and the LP reader.
        content=(mp/x['xyz_file']).read_text('utf8').splitlines()
        atoms=[line.split()[0] for line in content[2:] if line.strip()]
        assert len(atoms)==int(content[0])
        cnt=co.Counter(atoms); n=math.gcd(*cnt.values())
        phcount[pid]=({e:v//n for e,v in cnt.items()},n)
phs={};host=None
for r in stream('phases'):
    if r['kind']=='host':host=en(r)
    elif r['kind']=='phase':
        pid=r['material_id'];ct,fu=phcount[pid];assert r['n_fu']==fu
        phs[pid]=[ct,fu,en(r),r['state'],r['volume_ratio'],r['formula']]
    else: assert r['kind']=='ctl' and r['same']
assert host is not None and len(phs)==len(phcount)==len(p['phases'])
def fil(r,wanted):return {k:r[k] for k in wanted if k in r}
large={};rel=[];neb=[]
for r in stream('released'):
    key=r['task'].split(':')[1]
    if r['kind']=='cs':
        large[key]=dict(fil(r,['orbit','V','stress_GPa','cstar','embed','state']),energy=en(r))
    else:
        rel.append([key,r['w'],r['to'],r['V'],r['state'],en(r),r['far']['d_min_A'],r['orbit']])
for r in rows(s0/'uma/released_records.jsonl'):
    rel.append([refs[r['family']]+'@3',r['w'],r['far_site']['site'],r['V'],r['state'],en(r),r['far_site']['d_min_A'],r['orbit_id']])
def addpath(r,key,kind,from0=False):
    q=r['hop'] if from0 else r['path']
    b=r.get('neb') or {}
    neb.append(dict(key=key,kind=kind,start=q['from'],end=q['to'],w=q.get('w'),hop=r.get('task',r.get('path_id')),
                    state=r['state'],flags=r['flags'],path=b.get('energies_eV'),converged=b.get('converged'),
                    max_force=b.get('fmax_final'),near=r.get('near',q.get('near'))))
for r in stream('paths'):addpath(r,r['task'].split(':')[1],r['path']['kind'])
for r in rows(s3/'neb/records.jsonl.gz'):addpath(r,refs[r['family']]+'@3',r['kind'],True)
data=dict(phase_ids_by_system=p['phases_of'],phases=phs,host=host,roster=m['enumeration']['roster'],families=p['families'],
          g2=m['g2'],decisions={d['id']:d['chosen'] for d in m['open_decisions']},threshold={k:v['value'] for k,v in m['thresholds'].items()},
          a=m['host']['uma']['a_conv_A'],B0=m['uma_li2s_B0']['B0_GPa'],config=cfg,reference=base0,big=large,release=rel,paths=neb,
          g0_pass=g0['g0']['pass'],g1=g1['g1']['state'],seal=seal,plan=psha)
compact=json.dumps(data,allow_nan=False,separators=(',',':'),ensure_ascii=False).encode()
(out/'ledger.json.gz').write_bytes(gzip.compress(compact,compresslevel=8,mtime=0))
pins['ledger_plain_sha256']=hashlib.sha256(compact).hexdigest()
save(out/'source_pins.json',pins)
print('pinned members', {k:v for k,v in pins.items() if k.endswith('_n')})
print('cfg, reference, phases, large C*, releases, paths',*[len(x) for x in (cfg,base0,phs,large,rel,neb)])
