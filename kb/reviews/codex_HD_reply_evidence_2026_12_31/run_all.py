"""Reproduce this review offline. No original repository or computational chemistry programs required."""
from pathlib import Path
import hashlib,json,os,sys,shutil,tempfile,subprocess
P=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Do not pass -O. Tests need assertions.')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def check():
    todo=(P/'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    paths=set()
    for row in todo:
        h,p=row.split('  ',1)
        assert p not in paths and (P/p).resolve().is_relative_to(P) and sha(P/p)==h,p
        paths.add(p)
    d=load(P/'data/source_pins.json')
    count=slim=0
    for s,b in d['files'].items():
        if b['in_snapshot']:
            f=P/'snapshot'/s
            assert sha(f)==b['sha256']
            assert hashlib.sha1(b'blob '+str(f.stat().st_size).encode()+b'\x00'+f.read_bytes()).hexdigest()==b['git_blob']
            count+=1
        if 'slim_snapshot_sha256' in b:
            assert sha(P/'snapshot'/s)==b['slim_snapshot_sha256']
            slim+=1
    print('integrity',len(todo),'files;',count,'Git copies,',slim,'water-only receipt extracts')
    assert {b['ratification'] for b in load(P/'data/amendments.json')}=={'ratified'}
    assert len(load(P/'data/amendments.json'))==9
def run(w,args):
    env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',PYTHONHASHSEED='0',OPENBLAS_NUM_THREADS='1',MPLBACKEND='Agg',MPLCONFIGDIR=str(w/'mpl'),TEMP=str(w),TMP=str(w),TMPDIR=str(w))
    a=subprocess.run([sys.executable,'-X','utf8','-B',*args],cwd=w,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if a.returncode:
        print(a.stderr.decode('utf-8',errors='replace'))
        raise RuntimeError(args)
    return a.stdout.replace(b'\r\n',b'\n')
def main():
    check()
    with tempfile.TemporaryDirectory(prefix='HD_replay_',dir=P.parent) as wd:
        w=Path(wd)
        for s in ['snapshot','tools','data']:shutil.copytree(P/s,w/s)
        (w/'out').mkdir()
        base=Path('snapshot/kb/reviews/claude_HD_repro_2026_12_30')
        for s in ['chain_noise','judges']:
            result=run(w,[str(base/(s+'.py'))])
            assert result==(w/base/(s+'.out')).read_bytes().replace(b'\r\n',b'\n')
            (w/'out'/(s+'_baseline.txt')).write_bytes(result)
            print(s,'provided control reproduced',flush=True)
        for mod in ('chain','rank','iodine','esp'):
            print(run(w,['tools/probes.py',mod]).decode().strip(),flush=True)
        for mod in ('chain','esp'):
            for mode in ('lf','crlf'):
                run(w,['tools/check_newlines.py',mod,mode])
                print('selftest',mod,mode,'expected behaviour matched',flush=True)
        for test in ('check_binding','noise','check_geometry','check_step4','check_sources'):
            run(w,['tools/'+test+'.py'])
            print(test,'OK',flush=True)
        actual={p.name for p in (w/'out').glob('*')};want={p.name for p in (P/'out').glob('*')}
        assert actual==want,actual^want
        for n in sorted(actual):
            a,b=w/'out'/n,P/'out'/n
            if n.endswith('.json'):
                assert load(a)==load(b),n
            elif n.startswith('test_'):
                # Timing, platform and rendering library warnings are not checks.
                # check_newlines.py independently asserts exit + reason for CRLF.
                aa,bb=(q.read_text(encoding='utf-8').splitlines() for q in (a,b))
                assert aa[0]==bb[0] and aa[-1].rstrip()==bb[-1].rstrip(),n
            else:
                assert a.read_text(encoding='utf-8')==b.read_text(encoding='utf-8'),n
        print('PASS',len(want),'result files. PASS here means reproduction only, not scientific approval.')
if __name__=='__main__':main()
