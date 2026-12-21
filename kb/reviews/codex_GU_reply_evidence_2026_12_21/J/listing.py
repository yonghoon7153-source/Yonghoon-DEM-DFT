"""Try an additive human-review list in memory. No change to either collector."""
from pathlib import Path
import sys,json,re
from collections import Counter
root=Path(sys.argv[1]).resolve()
d=root/'kb/projects'
def get(glob,i):
    return re.findall(r'^\x60\x60\x60bash\n(.*?)^\x60\x60\x60',next(d.glob('dem_req03_'+glob+'*')).read_text(),re.S|re.M)[i]
a=get('stage2_fetch_block',0).split('cat > "$TMP/rd.py" <<\'PY\' &&\n',1)[1].split('\nmd, a = sys.argv',1)[0]
t=get('theta_v1_kgy_block',1).split("\nRX='",1)[1].split("'\nSJ=",1)[0].rsplit("\ntry:\n    sys.exit(main(",1)[0]
na={'__name__':'rd'};nt={'__name__':'RX'}
exec(a,na);exec(t,nt)
# List extra lines if a non-letter mail address opener or a potentially
# titled reference definition is present. No automatic release.
mail=re.compile(r'<[^<>\s]*@[^<>\s]*>')
possible=re.compile(r"""\]:[ \t]*(?:<[^<>]*>|\S+)[ \t]+["'(]""")
def add(s):
    lines=s.split('\n');refs=any(possible.search(l) for l in lines)
    return {i+1 for i,l in enumerate(lines) if mail.search(l) or (refs and ('[' in l or ']' in l))}
tests=json.loads((Path(__file__).resolve().parent.parent/'F/format_check.json').read_text())['cases']
result={}
for key in ('mail_autolink','mail_autolink_user','escaped_title','escaped_title_user','control_clean'):
    text=tests[key]['source']
    before=set(na['flines'](text))
    assert before==set(nt['flines'](text))
    result[key]=[sorted(before),sorted(before|add(text))]
    assert (1 in before|add(text))==(key!='control_clean')
ev=root/'kb/reviews'
corpus=[f for p in ev.glob('*_GT_reply_evidence_2026_12_21') for f in p.rglob('*') if f.is_file()]
assert len(corpus)==77
cnt=Counter()
for p in corpus:
    text=p.read_bytes().decode('utf-8','surrogateescape')
    a0,t0=set(na['flines'](text)),set(nt['flines'](text))
    cnt['different_flines_files']+=a0!=t0
    cnt['common_flines']+=len(a0 & t0)
    cnt['only_augmentation']+=len(add(text)-a0)
print(json.dumps(dict(samples=result,gt_files=len(corpus),core_flines_only=dict(cnt)),indent=2))
