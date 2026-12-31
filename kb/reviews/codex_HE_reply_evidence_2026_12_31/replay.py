"""Offline, read-only verification of HE. Python 3.11+ recommended. Never use -O.
The default verifies the archived bytes, pins, selected assertions and cross-file equality.
Each optional repeat uses a disposable *new* output directory, never the supplied inputs.
No network access or electronic structure program is needed.
"""
import csv,os,hashlib,json,subprocess,sys,tempfile,math,argparse
from pathlib import Path
if not __debug__:raise SystemExit('Do not use -O or PYTHONOPTIMIZE.')
base=Path(__file__).resolve().parent
r=base/'snapshot';o=base/'out';refs=base/'references'
mp='db/raw/mp_snapshot_2026_09_28';raw='db/raw/cascade_neutral_recalc_2026_12_28'
pair='kb/reviews/claude_HE_repro_2026_12_30'
card='db/properties/cascade_neutral_recalc_estimand_2026_12_28.json'
def read(p):
    return json.loads(p.read_text('utf-8'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def compare(a,b,trail='',tol=1e-6):
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b),trail
        for k,v in a.items(): compare(v,b[k],trail+'/'+k,tol)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),trail
        for i,(q,z) in enumerate(zip(a,b)): compare(q,z,trail+'/'+str(i),tol)
    elif type(a) in [float,int] and type(b) in [float,int]:
        assert math.isclose(a,b,rel_tol=1e-8,abs_tol=tol),(trail,a,b)
    else:assert a==b,(trail,a,b)
def verify():
    files={}
    for line in (base/'SHA256SUMS').read_text('utf8').splitlines():
        chk,nm=line.split('  ',1)
        assert nm not in files and '\\' not in nm and not (base/nm).is_symlink()
        assert base in (base/nm).resolve().parents and digest(base/nm)==chk,nm
        files[nm]=chk
    expected={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file() and p!=base/'SHA256SUMS' and '__pycache__' not in p.parts and p.name not in ['.DS_Store','Thumbs.db']}
    assert expected==set(files),expected.symmetric_difference(files)
    p=read(refs/'pins.json')
    assert p['reviewed_commit']=='eb3690640cbe9e03f5fb667e866f60e24bbbc469'
    assert p['request_sha256']==digest(refs/'HE_prompt_for_codex_and_agy.md')
    assert set(p['files'])=={k[9:] for k in files if k.startswith('snapshot/')}
    for n,m in p['files'].items():
        assert digest(r/n)==m['sha256'] and blob(r/n)==m['git_blob'] and (r/n).stat().st_size==m['size'],n
    actual=read(r/card)['3b_계산_설정_봉인']['지문']
    assert len(actual)==9 and actual=={k:v['sha256'] for k,v in p['all_9_card_pins_checked'].items()}
    for k,m in p['all_9_card_pins_checked'].items():
        if m['packaged']:assert digest(r/k)==actual[k]
    d=read(refs/'decision.json')
    assert d['card_sha256']==digest(r/card) and d['status']=='active' and d['id']==p['decision_id']
    assert (r/raw/'reading.json').read_bytes()==(o/'out.json').read_bytes()
    assert (r/'db/properties/cascade_neutral_recalc_2026_12_28_onset.csv').read_bytes()==(o/'original_onset.csv').read_bytes()
    assert all((r/pair/(k+'.out')).read_bytes()==(o/('author_'+k+'.log')).read_bytes() for k in ['own','metal_part'])
    a=read(o/'audit.json');u=read(o/'dual.json');ss=read(o/'synthesis.json');g=read(o/'g2_extend.json')
    expected=['29/29','36/36','29/29','25/25','20/29']
    assert [a['tests'][k]['count'] for k in sorted(a['tests'])]==expected
    assert read(o/'out.json')['control']==dict(n=195,worst_eV=5.e-6,where='LaF3 | Li')
    assert [g[k]['n'] for k in ['original_set','additional_swaps','missing_V2','r2_check']]==[2688,1491,70,206]
    assert len(g['points'])==4385 and max(t[-1] for t in g['points'])<2.e-5
    for key,n in [('values',4725),('r2scan',206)]:
        assert u[key]['summary']['N']==n and u[key]['summary']['max_abs_error_eV'][0]<5.01e-7
    assert ss['D_Li_adverse']['M_contribution_negative_and_larger_than_O']==['CrO3']
    assert ss['D_Li_adverse']['n_rest_negative_larger_than_O']==21 and a['D']['joint95']==14
    assert [ss['total_count_by_policy'][k]['both'] for k in ['policy_total','total_on_P','total_on_Li']]==[15,36,5]
    t=read(o/'noise_probe.json')
    assert sum(t[k]['changed'] for k in ['bands','bands_2x'])==0
    assert sum(t[k]['n'] for k in ['bands','bands_2x'])==202400
    assert all([t[method]['summary'][k] for k in ['V1_ge_27','V1_29','V2_ge_33','V2_36']]==e for method,e in [('by_formula',[22,9,50,31]),('by_structure',[51,36,61,45])])
    assert read(o/'interval.json')['summary']['oxygen']['uncertified']==0
    assert read(o/'perturbed.json')['summary']['n_unsupported_intervals']==0
    k=read(o/'contexts.json')['edgecheck']
    assert k['n_draw_energy_replays']==92800 and k['n_forced_no_electrode']==k['n_cases']==120
    assert k['any_endpoint_pair_draws']==111
    label=read(o/'annotations.json')
    assert label['V3_both_components_positive']==46289 and label['V3_below_190']=={'Sb2O5 ni@4.25':111}
    assert label['onset_policies']['base']['table']['same']==32
    assert label['onset_policies']['base']['opposite']['same']==35
    ft=read(o/'first_transition.json')['summary']
    assert ft['n_same_boundary']==ft['n_same_vector_of_same']==32 and ft['n_different_amount_at_same_boundary']==6
    assert len(ft['both_zero_width'])==9 and ft['n_finite_plateau_pairs']==27 and ft['n_same_when_finite']==23
    assert len(read(refs/'literature_index.json')['deduplicated'])==290
    print('PASS package (%d files), %d pinned repository blobs, stored cross-checks, and counts'% (len(files),len(p['files'])),flush=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name,help_ in [('quick','Audit results and test reader failures'),('core','Quick + 3 original commands, selftest, onset table, independent LPs and checks (Linux)'),('pymatgen','Repeat the extended G2 comparison with pymatgen'),('noise','Replay 200 + 200 perturbations and 400 shuffles with the original solver (Linux)'),('interval-draws','Compute independent interval bounds on 200 draws and verify endpoint support')]:
        parser.add_argument('--'+name,action='store_true',help=help_)
    a=parser.parse_args()
    verify()
    if not any(vars(a).values()):return
    if (a.core or a.noise) and not sys.platform.startswith('linux'):
        raise SystemExit('The author scripts use fork. Please run --core or --noise under Linux.')
    with tempfile.TemporaryDirectory(prefix='he_offline_',dir=base.parent) as k:
        t=Path(k)
        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1','TMPDIR':k,'TMP':k,'TEMP':k,'MPLCONFIGDIR':k,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONHASHSEED':'0'}
        def do(cmd,cwd=base):
            print('RUN',Path(cmd[0]).name,flush=True)
            x=subprocess.run([sys.executable,'-B',*cmd],cwd=cwd,env=env,capture_output=True)
            if x.returncode:
                print(x.stdout[-900:].decode('utf8','replace'));print(x.stderr[-2000:].decode('utf8','replace'));x.check_returncode()
            return x.stdout.decode('utf8').replace('\r\n','\n')
        def tool(n,folder=False):
            file=n+'.json'
            do([base/'tools'/(n+'.py'),t if folder else t/file])
            wanted=read(o/file);got=read(t/file)
            if n=='g2_extend':
                # Versions and the location of equally good near-ties can differ across builds.
                assert len(wanted['points'])==len(got['points'])
                for q,w in zip(wanted['points'],got['points']):
                    assert q[:3]==w[:3] and w[-1]<2e-5 and abs(q[-2]-w[-2])<2e-5
            elif n=='dual':
                for q in ['values','r2scan']:
                    assert got[q]['summary']['max_abs_error_eV'][0]<5.1e-7
                    del wanted[q]['summary']['max_abs_error_eV'],got[q]['summary']['max_abs_error_eV']
                compare(wanted,got,file,tol=2.e-6)
            else:compare(wanted,got,file,tol=2.e-6)
            print('PASS',file,flush=True)
        if a.quick or a.core:
            tool('audit');tool('negative')
        if a.core:
            cmd='tools/cascade/neutral_recalc.py'
            assert 'PASS' in do([cmd,'--selftest'],r)
            do([cmd,'read','--values',raw+'/values.json','--json',t/'out.json'],r)
            assert digest(t/'out.json')==digest(o/'out.json')
            for src,dst in [('own','own'),('metal_part','part')]:
                log=do([pair+'/'+src+'.py','.',t/(dst+'.json')],r)
                compare(read(o/(dst+'.json')),read(t/(dst+'.json')),src,tol=5e-5)
                assert log.strip()==(o/('author_'+src+'.log')).read_text('utf8').strip()
            do(['tools/cascade/neutral_report.py','onset','--mp',mp,'--stem',t/'original'],r)
            assert digest(t/'original_onset.csv')==digest(o/'original_onset.csv')
            print('PASS authors, selftest, first onset table',flush=True)
            for nm in ['dual','synthesis','height_bound','corrections','interval','annotations','first_transition']:
                tool(nm,nm in ['synthesis','height_bound'])
            with (t/'decomposition.csv').open(encoding='utf8') as f,(o/'decomposition.csv').open(encoding='utf8') as g:
                for i,(x,y) in enumerate(zip(csv.reader(f),csv.reader(g),strict=True)):
                    if not i:assert x==y
                    else:
                        assert x[:4]==y[:4]
                        compare(list(map(float,x[4:])),list(map(float,y[4:])),str(i),tol=3e-6)
        if a.pymatgen:tool('g2_extend')
        if a.noise:tool('noise_probe')
        if a.interval_draws:
            tool('perturbed');tool('contexts')
    print('PASS requested offline replays')
if __name__=='__main__':main()
