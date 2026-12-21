"""Diagnostic only. Re-evaluate the static text projection of the cases in gt_cases.json.
python3 -IB C/gt_projection.py SOURCE
No changes to the shipped scanner. The projection is not a full HTML renderer, not
an implementation suggestion for untrusted production input and not exhaustive."""
from pathlib import Path
import contextlib,io,json,sys,tempfile
sys.path.insert(0,str(Path(__file__).parent))
from gt_mock import collect,report
src=json.loads(Path(__file__).with_name('gt_cases.json').read_text())
assert src['sha']==report['sha256']
T={}
exec(collect.split("\nRX='",1)[1].split("'\nSJ=",1)[0].rsplit("\ntry:\n    sys.exit(main(",1)[0],T)
out={'new_stops':[],'new_clean_stops':[],'lost_if_only_rendered':[],'controls_stopped_before':[]}
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'run.log'
    for k,r in src['samples'].items():
        p.write_text(r['display'])
        with contextlib.redirect_stdout(io.StringIO()):
            projected=T['main']('scan',tmp,tmp,tmp,'synthetic_acct','syntheticnode','2001:db8::77',str(p))
        if r['scanner']==0 and projected:
            out['new_stops'].append(k)
            if k.startswith('clean') or k.endswith('clean'):out['new_clean_stops'].append(k)
        if r['scanner']!=0 and k.startswith('clean'):out['controls_stopped_before'].append(k)
        if r['scanner']!=0 and not projected:out['lost_if_only_rendered'].append(k)
print(json.dumps(out,indent=2))
