"""Exercise the unmodified check CLI on temp data. No energy engine, no network."""
from pathlib import Path
import tempfile, subprocess, json, sys
r=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'source').resolve()
p=r/'db/properties'
def run(*a):
    return subprocess.run([sys.executable,'-IB',str(r/'tools/space/htcs_designs.py'),*map(str,a)],capture_output=True, text=True, encoding='utf8',cwd=r)
C=p/'space_htcs_estimand_2026_12_22.json'
D=p/'space_htcs_designs.json'
load=lambda f: json.loads(f.read_text(encoding='utf8'))
def probe(name,op):
    c,d=load(C),load(D)
    op(c['machine (도구가 읽는 칸)'],d)
    with tempfile.TemporaryDirectory() as t:
        a,b=Path(t)/'C.json',Path(t)/'D.json'
        for f,obj in [(a,c),(b,d)]:
            f.write_text(json.dumps(obj,ensure_ascii=False),encoding='utf8')
        x=run('check','--card',a,'--designs',b)
        print(name,x.returncode,(x.stdout+x.stderr).strip()[:110])
with tempfile.TemporaryDirectory() as t:
    temp=Path(t)/'rebuilt.json'
    x=run('build','--out',temp)
    assert x.returncode==0,x.stderr
    print("regeneration via temporary --out, decoded equality",load(temp)==load(D),"byte equality",temp.read_bytes()==D.read_bytes())
probe('unchanged',lambda m,d:None)
probe('control: bad quote',lambda m,d:m['controls'][0].update(quote='not in source GW-test!'))
probe('control: corrupt G4 probability',lambda m,d:m['G4'].update(p_joint=[1,2]))
probe('T_mix_K=1, TS entries unchanged',lambda m,d:m['thresholds'].update(T_mix_K=1))
probe('near=99, one start, 0 anneals, duplicate seed',lambda m,d:m['thresholds'].update(near_M_A=99,starts_per_batch=1,anneals=0,seeds=[1,1]))
probe('no thresholds, no caps',lambda m,d:(m.pop('thresholds'),m.pop('caps_gpu_h')))
probe('no geometry/TS/shape/sealed_exact',lambda m,d:[m.pop(k) for k in ('geometry','TS_eV_per_M','shape','sealed_exact')])
probe('Ag control refers to Zn quote + Zn digest',lambda m,d:m['controls'][0].update({k:m['controls'][3][k] for k in ('digest','quote')}))
probe('Ag count Li=999, formula unchanged',lambda m,d:d['designs'][0]['cells'][0]['counts'].update(Li=999))
probe('Ag shortlist flag flipped',lambda m,d:d['designs'][0].update(shortlist_ok=False))
