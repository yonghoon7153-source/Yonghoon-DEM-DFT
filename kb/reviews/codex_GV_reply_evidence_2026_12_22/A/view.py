"""Offline reproduction for GV: only line display, digest and input check from both push blocks.
Run in Linux with python3 -IB A/view.py [source]. Requires Git and Bash. No remote or push.
Creates and removes only a new private TemporaryDirectory. No user repo operations.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import os, sys, subprocess as sp, re, hashlib, json
source=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
tests=[('stage2','dem_req03_stage2_fetch_block_v2_2026_12_15.md',698,769,'f8f44d03466603b7'),('theta','dem_req03_theta_v1_kgy_blocks_2026_12_16.md',593,695,'0d22dd450a64a2eb')]
def sha(b): return hashlib.sha256(b).hexdigest()
def emit(**kw):print(json.dumps(kw,sort_keys=True,ensure_ascii=True))
def git(*args):
    v=sp.run(['git',*args],stdin=sp.DEVNULL,capture_output=True,env=env,cwd=root)
    if v.returncode: raise RuntimeError(v.stderr)
    return v.stdout
def local_commit(files):
    folder=root/'sample'
    folder.mkdir(exist_ok=True)
    for f in folder.iterdir():f.unlink()
    for name,b in files.items():
        (folder/name).write_bytes(b)
    raw=''.join(sha(files[n])+'  '+n+'\n' for n in sorted(files))
    (folder/'RAW_SHA256SUMS').write_bytes(raw.encode())
    git('add','-A','--','sample')
    git('commit','-q','--allow-empty','-m','synthetic')
    return git('rev-parse','HEAD').decode().strip()
with TemporaryDirectory() as td:
    root=Path(td).resolve()
    env=dict(PATH=os.environ['PATH'],HOME=td,LC_ALL='C',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,
             GIT_TERMINAL_PROMPT='0',GIT_ALLOW_PROTOCOL='file',GIT_AUTHOR_NAME='fixture',
             GIT_COMMITTER_NAME='fixture',GIT_AUTHOR_EMAIL='fixture@example.invalid',GIT_COMMITTER_EMAIL='fixture@example.invalid')
    if os.name=='nt':
        for n_ in ('SYSTEMROOT','TEMP','TMP','COMSPEC','WINDIR'):
            if n_ in os.environ:env[n_]=os.environ[n_]
    git('init','-q')
    git('config','core.autocrlf','false')
    git('config','core.filemode','false')
    bodies=[]
    for tag,doc,n,display,pin in tests:
        src=(source/'kb/projects'/doc).read_bytes().decode('utf8')
        assert any(sha(t.encode()).startswith(pin) for t in re.findall(r'(?ms)^' + chr(96)*3 + r'bash\n(.*?)^'+chr(96)*3,src))
        ll=src.splitlines()
        pat=re.fullmatch(r"NMR='([^']+)'; VWR='([^']+)'",ll[n-1])
        assert pat
        gv='\n'.join(ll[n:]).split("GV='",1)[1].split("'\n",1)[0]
        bodies.append(gv)
        (root/'gv.py').write_text(gv+'\n',encoding='utf-8')
        def run(files):
            commit=local_commit(files)
            return sp.run([sys.executable,'-IB','-X','utf8',str(root/'gv.py'),td,commit,'sample',*pat.groups()],capture_output=True,cwd=root,env=env)
        # Real GV runs against an immutable local test commit, including 201 lines plus CR, tab and backslash.
        files={'run.log':b'a\n'*200+b'LAST_GV_LINE\r\t\\\n','done.txt':b'CLOSED\n'}
        if tag=='stage2':
            files['03_run.err.incomplete_20261222_123456']=b'ERR_MARKER\n'
            files['03_run.tainted']=b'TAINT_MARKER\n'
        p=run(files)
        assert p.returncode==0,repr(p.stdout[:200])
        expected=b'run.log:201  LAST_GV_LINE\\r\\t\\\\\n'
        assert expected in p.stdout.replace(b'\r\n',b'\n') and b'\r' not in p.stdout.replace(b'\r\n',b'') and b'\t' not in p.stdout
        if tag=='stage2':assert b'ERR_MARKER' in p.stdout and b'TAINT_MARKER' in p.stdout
        (root/'view').write_bytes(p.stdout)
        ack=sha(p.stdout)[:8].encode()
        # Extract the actual 3-line display + confirmation control flow. Stop before any origin operation.
        code='\n'.join(ll[display-1:display+2])
        assert 'git ' not in code and 'cat "' in code and code.endswith('\\')
        fixture='''TMP=$PWD; TP=$PWD; C=synthetic; R=synthetic
gv() { return 0; }
h64() { local o; o=$(sha256sum < "$1") && printf '%s' "${o%% *}"; }
cat() {
    case "$1" in
        */view) case "$DISPLAY_TEST" in
                    fail) return 7 ;;
                    partial) head -1 "$1"; return 7 ;;
                esac ;;
    esac
    command cat "$@"
}
true \\
'''
        for variant,data in [('ok',ack),('wrong',b'WRONG'),('no_input',b''),('partial',ack),('fail',ack)]:
            prompt=fixture+code+'\n && echo NEXT_STEP\n'
            v=sp.run([os.getenv('GV_BASH','bash'),'--noprofile','--norc','-c',prompt],input=data+b'\n',capture_output=True,
                     env=dict(env,DISPLAY_TEST=variant),cwd=root)
            hit=expected in v.stdout.replace(b'\r\n',b'\n')
            advanced=b'NEXT_STEP' in v.stdout
            emit(block=tag,display_line=display,display=variant,cat_rc=7 if variant in ('fail','partial') else 0,
                 last_line_shown=hit,shown_code=ack in v.stdout,entered_next_step=advanced)
            assert hit==(variant not in ('fail','partial'))
            assert advanced==(variant not in ('wrong','no_input'))
        for kind,payload in [('valid',b'{"ok":true}'),('broken',b'{'),('nonfinite',b'{"elapsed":NaN}')]:
            r=run(dict(files,**{'progress.json':payload}))
            emit(block=tag,parser='GV json.loads',input=kind,gv_rc=r.returncode)
    assert len(set(bodies))==1
