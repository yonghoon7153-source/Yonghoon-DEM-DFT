"""Synthetic fixtures for the two GV literal scans. No Git operations, jobs or network access.
Use python3 -IB A/literal.py [source]. Supports the Python-only check modes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,os,subprocess as sp,json,hashlib,re
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source'
base=base.resolve()/'kb/projects'
def getdoc(name,sha):
    s=(base/name).read_bytes().decode('utf-8')
    assert any(hashlib.sha256(t.encode()).hexdigest().startswith(sha) for t in re.findall(r'(?ms)^'+chr(96)*3+r'bash\n(.*?)^'+chr(96)*3,s))
    return s.splitlines()
s=getdoc('dem_req03_stage2_fetch_block_v2_2026_12_15.md','31e07e2d44790a0e')
t=getdoc('dem_req03_theta_v1_kgy_blocks_2026_12_16.md','3653a2b472a84b68')
assert s[313].endswith("<<'PY' &&") and s[602]=='PY'
run_s='\n'.join(s[314:602])+'\n'
run_t='\n'.join(t[278:382])
assert run_t.startswith("RX='") and run_t.endswith("'")
run_t=run_t[4:-1]+'\n'
gv=['\n'.join(d[start-1:]).split("GV='",1)[1].split("'\n",1)[0] for d,start in ((s,255),(s,699),(t,384),(t,594))]
assert len(set(gv))==1
print(json.dumps({'four_identical_gv_scripts':True,'gv_sha256_excluding_final_lf':hashlib.sha256(gv[0].encode()).hexdigest()}))
host='example.invalid'
fakehome='/example.invalid/testhome'
env=dict(os.environ,HOME=fakehome)
probes=[
    ('normal','run.log',b'elapsed=03:25:09\nOK\n',0),
    ('home','run.log',(fakehome+'/report\n').encode(),1),
    ('account','run.log',b'account=USERFIX\n',1),
    ('host','run.log',b'prefix-example.invalid\n',1),
    ('ipv4','run.log',b'peer=192.0.2.71\n',1),
    ('ipv6','run.log',b'peer=[2001:db8::7]:443\n',1),
    ('cr_ipv4','run.log',b'progress\r192.0.2.71\n',1),
    ('filename_stage2','02_192.0.2.17.err',b'done\n',1),
    ('filename_stage2_2','02_example.invalid.err',b'done\n',1),
    ('json_theta','progress.json',br'{"note":"192\u002e0.2.71"}',1),
    ('json_theta_host','progress.json',br'{"note":"example\u002einvalid"}',1)
]
with TemporaryDirectory() as td:
    p=Path(td)
    for mode,prog in [('stage2',run_s),('theta',run_t)]:
        src=p/(mode+'.py')
        src.write_bytes(prog.encode())
        d=p/'files';d.mkdir(exist_ok=True)
        arg=['check','jobname','files','userfix',fakehome,host] if mode=='stage2' else ['scan',fakehome,fakehome,fakehome,'userfix',host+' example','192.0.2.1','files']
        for tag,n,b,expect in probes:
            if ('_stage2' in tag and mode=='theta') or ('_theta' in tag and mode=='stage2'):continue
            f=d/n
            f.write_bytes(b)
            v=sp.run([sys.executable,'-IB','-X','utf8',str(src),*arg],cwd=td,env=env,capture_output=True)
            f.unlink()
            print(json.dumps({'collection':mode,'test':tag,'rc':v.returncode,'expected_rc':expect}))
            assert v.returncode==expect,(mode,tag,v.returncode)
