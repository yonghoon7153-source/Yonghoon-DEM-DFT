"""Validate evidence and replay the two open decisions. Standard library only. Does not write files."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import json, hashlib, lzma
from collections import Counter
from read_five import COMMIT, load
from replay import evaluate, contrast
from widths_day05 import width_report
root=Path(__file__).resolve().parents[1]
out=root/'out'
if not __debug__:raise SystemExit('Use Python with assertions enabled.')
checks={}
for line in (root/'SHA256SUMS').read_text('ascii').splitlines():
    s,f=line.split('  ',1)
    assert f not in checks and '..' not in Path(f).parts and not Path(f).is_absolute()
    p=(root/f).resolve()
    assert root in p.parents and not (root/f).is_symlink()
    checks[f]=s
    assert hashlib.sha256(p.read_bytes()).hexdigest()==s,f
for p in root.rglob('*'):
    if not p.is_file() or p.name=='SHA256SUMS' or '__pycache__' in p.parts:continue
    assert p.relative_to(root).as_posix() in checks
print('SHA256SUMS OK:',len(checks))
x=json.loads(lzma.decompress((out/'jobs.json.xz').read_bytes()))
r=evaluate(x)
r['check']=contrast(r,load(out/'reported.json'))
# The evaluator uses pairs of tuples for ranges, stored as JSON arrays.
assert json.loads(json.dumps(r,ensure_ascii=False,allow_nan=False))==load(out/'recomputed.json')
assert r['check']['mismatches']=={} and sum(r['check']['comparisons'].values())==233
assert width_report(r)==load(out/'widths_day05.json')
a=load(out/'integrity.json'); assert not a['mismatches'] and a['baseline']==COMMIT
assert a['checked']['job_label']==r['audit']['out_xz_count']==2029
assert a['checked']['prior_receipt_inp']==sum(len(v) for v in a['prior_2d'].values())==188
q=load(out/'probes.json')
assert q['baseline']==COMMIT
stats=Counter(v['type'] for v in q['tests'].values())
assert stats=={'counterexample':49,'control':55,'boundary':7}
fs=load(out/'fixture_selftests.json')
assert len(fs)==5 and all(v['return_code']==0 for v in fs.values())
print('Replayed 233 comparisons. Mismatches: 0.')
print('Chain decision:',r['chain']['action'],'; crossing rows:',r['chain']['over_1based'])
print('Sulfate decision:',r['sulfate']['match'])
print('Archived synthetic tests, not re-run by this entry point:',dict(stats))
