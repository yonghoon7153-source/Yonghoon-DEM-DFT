"""Only synthetic and registered short tests, in an isolated copy."""
from pathlib import Path
import runpy, sys, subprocess, tempfile, re, json, os
m = runpy.run_path('docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py')
name = 'scripts.test_coating_mpm_stage3b0_r3'
probe = """
from scripts import coating_mpm_stage3b0_r3 as d
v = {t: dict.fromkeys(d.LOADS, 1.) for t in d.spec_by_tag()}
v["R7"]["P_dwell"] = 1.06
t = d.hypothetical_table(dict(values=v,l_ok=True,l_c_ok={"all":True,"per_arm":{}},neg_ok=True,nonzero_ok=True))
s = next(r for r in t if r['id']=='S9')
print([x['pass'] for x in s['local_value']['pairs']],s['local'],s['full'])
"""
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    assert Path.cwd() not in root.parents
    m['_copy_tree'](root)
    def child(*args):
        return subprocess.run([sys.executable,'-B',*args],cwd=root,env=m['_env'](),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=900)
    p=root/m['DRV']
    src=p.read_text()
    cut='elif not p["pass"]:\n                ok = False'
    assert src.count(cut)==1 and not any(cut==row[2] for row in m['MUTATIONS'])
    print('S9 reference', child('-c',probe).stdout.strip(),flush=True)
    p.write_text(src.replace(cut,cut.replace('p["pass"]:', 'p["pass"] and seed != 202:')))
    assert m['_maker'](root)==0
    print('S9 remove s202 from AND', child('-c',probe).stdout.strip(),flush=True)
    r = child('-W','default','-m','unittest',name)
    print('light only, rc',r.returncode,'cases',re.findall(r'Ran (\d+) tests',r.stdout),'status', re.findall(r'^(?:OK|FAILED).*',r.stdout,re.M))
    assert 'OK (skipped=1)' in r.stdout and r.returncode==0
