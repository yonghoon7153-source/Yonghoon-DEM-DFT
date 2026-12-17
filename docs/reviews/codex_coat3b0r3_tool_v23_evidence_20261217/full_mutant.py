"""Independent line mutants. Use a scratch tree containing only the paths from the request."""
import ast, re, tempfile, runpy, json, subprocess, sys
from pathlib import Path
h=runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py')
D,R,M,B=[h[k] for k in ('DRV','RUN','MK','BLK')]
# Read the cases without executing the first run.
cases=eval(ast.get_source_segment((src:=Path(__file__).with_name("extra_mutants.py" if len(sys.argv)>2 else "mutants.py").read_text()),next(z.value for z in ast.parse(src).body if isinstance(z,ast.Assign) and getattr(z.targets[0],"id","")=="cases")))
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    h['_copy_tree'](dest)
    saved={p:(dest/p).read_bytes() for p in (D,R,M,B)}
    names=re.findall(r'def (test_\d+_\w+)\(',(dest/h['TEST_REL']).read_text())
    for n,a,b,tests,*rel in cases:
        if n!=int(sys.argv[1]):continue
        tests='all'
        p=rel[0] if rel else D
        rows=saved[p].decode().splitlines(True)
        assert a in rows[n-1],n
        rows[n-1]=rows[n-1].replace(a,b,1)
        src=''.join(rows)
        if p!=R:ast.parse(src)
        (dest/p).write_text(src)
        mk=h['_maker'](dest)
        if tests=='all':
            x=subprocess.run([sys.executable,'-B','-m','unittest','-q',h['TEST_MOD']],cwd=dest,env=h['_env'](),capture_output=True,text=True)
            rc,tail=x.returncode,x.stderr.splitlines()[-1]
        else:
            sel=tuple(s for s in names if s.split('_')[1] in tests.split(','))
            assert sel,tests
            rc,_,tail=h['_run_tests'](dest,sel,300)
        if n==2223:
            env=h['_env']()
            env['PYTHONPATH']=str(dest)
            x=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name("signals.py"))],cwd=dest,env=env,capture_output=True,text=True,check=True)
            print(next(line for line in x.stdout.splitlines() if line.startswith('matching prefix')))
        print(json.dumps(dict(file=p,line=n,tests=tests,build=mk,rc=rc,result=tail.split(' (scripts.')[0])),flush=True)
        for file,blob in saved.items():(dest/file).write_bytes(blob)
