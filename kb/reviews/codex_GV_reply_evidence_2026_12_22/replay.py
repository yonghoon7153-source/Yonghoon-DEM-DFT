"""GV offline replay, stdlib only. Neither check out nor alter a real repository."""
from pathlib import Path
import argparse, os, sys, tempfile, json, hashlib, subprocess, concurrent.futures
HERE=Path(__file__).resolve().parent
DOC=['kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md',
     'kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md']
REVS={'source':'1957613ef222c36d6bb527d26259e782a9e34abe','old':'39c993af304118fe7f011b4ce2821dc808cd8a2d'}
DOCSHA={'source':['4055c7c3131f8c5f71512f6e1b1e63b943a5dabb69acc82fd5ee9c14757561e6',
                  'e1c80ffc6ca20cacb4bc0ac9d37ad39c571f48db860b0c642349b16be2680f38'],
        'old':['1a803f3674ac78d9d55c45da8fd1b2e4d66f97a43652ed3c443f9f45b482e33e',
               '81a2dd3081bc05e8475d071d6c794ca092e72235dfd8e89652b5fcde04859431']}
CHECKS=[('A/literal.py',['source'],'A/literal.jsonl'),('A/view.py',['source'],'A/view.jsonl'),
        ('S/stage2_checks.py',['source','old'],'S/checks.jsonl'),
        ('V/theta_flow.py',['source/'+DOC[1],'old/'+DOC[1]],'V/results.txt'),
        ('T/transport.py',['source'],'T/transport.jsonl')]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    if not __debug__:sys.exit('Enable Python assertions.')
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--repo',type=Path,help='local repository with both commits already available')
    g.add_argument('--snapshots',type=Path,help='directory holding source/ and old/ trees with the two original Markdown files')
    a=p.parse_args()
    with tempfile.TemporaryDirectory(prefix='gv-replay-') as name:
        tmp=Path(name)
        env=dict(PATH='/usr/bin:/bin',HOME=name,LANG='C.UTF-8',GIT_ALLOW_PROTOCOL='file',GIT_NO_LAZY_FETCH='1',
                 GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_TERMINAL_PROMPT='0',GIT_OPTIONAL_LOCKS='0')
        for k,rev in REVS.items():
            for i,path in enumerate(DOC):
                if a.repo:
                    raw=subprocess.check_output(['git','-C',str(a.repo.resolve()),'cat-file','blob',rev+':'+path],env=env)
                else:
                    raw=(a.snapshots/k/path).read_bytes()
                if sha(raw)!=DOCSHA[k][i]:sys.exit('Pinned document mismatch: '+k+' '+path)
                out=tmp/k/path
                out.parent.mkdir(exist_ok=True,parents=True)
                out.write_bytes(raw)
                blocks=[sha(v.split(b'\n'+b'\x60'*3,1)[0]+b'\n')[:16] for v in raw.split(b'\x60'*3+b'bash\n')[1:]]
                print(k,Path(path).name,*blocks,flush=True)
        def check(item):
            script,args,expect=item
            z=subprocess.run([sys.executable,'-IB',str(HERE/script),*[str(tmp/v) for v in args]],cwd=tmp,env=env,
                              capture_output=True,timeout=240)
            if z.returncode:raise RuntimeError(script+' nonzero exit '+str(z.returncode))
            actual=z.stdout.decode('utf8').splitlines()
            expected=(HERE/expect).read_text(encoding='utf8').splitlines()
            if expect.endswith('.jsonl'):
                actual=list(map(json.loads,actual))
                expected=list(map(json.loads,expected))
            if actual!=expected:raise RuntimeError('result differs from evidence: '+script)
            return script+' matches '+expect+' ('+str(len(actual))+' lines)'
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as workers:
            for msg in workers.map(check,CHECKS):print(msg,flush=True)
        print('REPRODUCED. Matching output includes expected fault cases. Not a release approval.')
if __name__=='__main__':main()
