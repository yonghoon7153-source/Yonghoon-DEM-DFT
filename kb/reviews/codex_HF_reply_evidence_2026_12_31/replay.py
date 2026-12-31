#!/usr/bin/env python3
"""HF offline reproduction. No network, submission or real quantum calculations."""
from pathlib import Path
import sys,os,tempfile,math,hashlib,subprocess,json,argparse
if not __debug__: raise RuntimeError("Please run without -O")
here=Path(__file__).resolve().parent
snap=here/'snapshot'
sys.dont_write_bytecode=True
def filehash(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def verify():
    h=here/'SHA256SUMS'
    lines=h.read_text('utf8').splitlines()
    entries={row[66:]:row[:64] for row in lines};assert len(entries)==len(lines)
    for n,d in entries.items():
        path=(here/n).resolve()
        assert here in path.parents and path.is_file() and d==filehash(path),n
    pins=json.loads((here/'references/pins.json').read_text('utf8'))
    assert pins['commit']=='7f405becf6950106249a529f33aaef05f2c2f258'
    blobs={**pins['files'],**json.loads((here/'references/imports.json').read_text('utf8'))}
    for n,info in blobs.items():
        b=(snap/n).read_bytes()
        assert len(b)==info['bytes'] and hashlib.sha256(b).hexdigest()==info['sha256'],n
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==info['git_blob'],n
    print('OK SHA256SUMS', len(lines),'entries,',len(blobs),'snapshot blobs. No Git/remote needed.',flush=True)
    sys.path.insert(0,str(snap/'tools/sib'))
    import red_orca as red
    path=here/'references/decision_extract.json'
    red.Z.LEDGER=str(path)
    j=json.loads(path.read_text('utf8'))['decisions'][0]
    assert filehash(Path(red.CARD))==j['card_sha256']
    assert j['decision_state']=='proposed'
    try:red.approved()
    except red.Refuse as e:
        assert 'proposed' in str(e)
    else:raise RuntimeError('Proposed card accepted')
    print('OK ratification gate refused proposed decision (limited status extract).',flush=True)
def same(a,b,label=''):
    if isinstance(a,float) and isinstance(b,(int,float)):
        assert math.isfinite(a) and math.isclose(a,b,abs_tol=2e-8,rel_tol=1e-8),(label,a,b)
    elif isinstance(a,dict):
        assert a.keys()==b.keys(),label
        for k in a:same(a[k],b[k],label+'.'+str(k))
    elif isinstance(a,list):
        assert len(a)==len(b),label
        for i,v in enumerate(a):same(v,b[i],label+'['+str(i)+']')
    else:assert a==b,(label,a,b)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--quick',action='store_true',help='Skip the 578-output synthetic reader test')
    p.add_argument('--scan',action='store_true',help='Run the mock red_starts tests too. Requires numpy')
    p.add_argument('--selftest',action='store_true',help='Run repository fake CLI tests too. Linux with Bash recommended')
    p.add_argument('--temp-parent',type=Path,default=here,help='Write temporary files here; by default alongside replay.py')
    a=p.parse_args()
    verify()
    with tempfile.TemporaryDirectory(prefix='.offline_hf_',dir=a.temp_parent.resolve()) as td:
        t=Path(td)
        env=os.environ.copy()
        for k in ('FAKE_RED','FAKE_RED_LOG','ZN_ORCA_TEST_HOST','PYTHONOPTIMIZE'):
            env.pop(k,None)
        env.update(TMPDIR=td,TEMP=td,TMP=td,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
        def call(args,cwd=here,timeout=1350):
            result=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=cwd,env=env,
                capture_output=True,encoding='utf8',timeout=timeout)
            if result.returncode:
                print(result.stdout[-1700:],result.stderr[-1200:],file=sys.stderr)
                result.check_returncode()
            return result.stdout
        msg=call(['tools/sib/red_orca.py','check','db/inputs/sib_reduction_2026_12_30'],snap)
        assert (here/'out/check.log').read_text('utf8').strip()==msg.strip()
        print('OK check 20 species / 171 sealed starts.',flush=True)
        tests=['audit','g0_isomers','g0_control','kinetics']
        if a.scan:tests.append('scan_probes')
        if not a.quick:tests.append('probes')
        for k in tests:
            call(['tools/'+k+'.py',t])
            a1=json.loads((here/'out'/(k+'.json')).read_text('utf8'))
            a2=json.loads((t/(k+'.json')).read_text('utf8'))
            same(a1,a2,k)
            print('MATCH',k+'.json',flush=True)
        if a.selftest:
            if sys.platform!='linux':raise SystemExit('Run --selftest on Linux/WSL. Windows can run the default checks.')
            s=call(['tools/sib/red_orca.py','--selftest'],snap,1350)
            assert '통과 58 · 실패 0' in s
            print('OK repository --selftest: 58, failed 0.',flush=True)
    print('REPRODUCED baseline behavior. Success here includes showing the defects. No production calculations.')
if __name__=='__main__':
    main()
