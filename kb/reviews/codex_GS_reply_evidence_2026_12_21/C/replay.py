"""Offline scanner differential, /usr/bin/python3 -IB C/replay.py PATH_TO_SOURCE.
Run GS §4 RX from memory on one synthetic run.log, with and without localized
candidate changes. This is a regression control, not a production patch.
Only the displayed cases are checked. The normalized-line prototype needs
a separate resource benchmark before deployment on large logs."""
from pathlib import Path
import contextlib, io, json, re, sys, tempfile
sys.path.insert(0,str(Path(__file__).parent))
from gs_c import collect
from focus import cases

rx=re.search(r"^RX='(.*?)'\nSJ=",collect,re.M|re.S).group(1)
def change(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)

# Fail closed when two opener spans overlap, or a title exceeds the cap.
# -2 already means that plain parenthesis matching may not be used.
guard=change(rx,'    for m in OPEN.finditer(t):','''    for m in OPEN.finditer(t):
        if out and m.start() < out[-1][1]:
            odd = True
            continue''')
guard=change(guard,'if i - k > 2000:\n                return -1',
                   'if i - k > 2000:\n                return -2')

# Apply the trigger to each previously generated view. Deduplicate line work.
all_lines=change(guard,r'''            for ln in x.split("\n"):
                if "<" in ln or "](" in ln or TLD.search(ln):
                    lv |= views(ln, ALL)''',r'''            for y in vs:
                for ln in y.split("\n"):
                    if ln not in lv and ("<" in ln or "](" in ln or TLD.search(ln)):
                        lv |= views(ln, ALL)''')
# Add one optional view for the non-rendering <link> case. Retain the original.
mixed=change(all_lines,'def views(t, steps=STEPS):',r'''META_LINK = re.compile(r"</?link(?![A-Za-z0-9:._-])", re.I)
ALL += (lambda t: html.unescape(TAG.sub(lambda m: " " if BRK.match(m[0]) and not META_LINK.match(m[0]) else "", t)),)
def views(t, steps=STEPS):''')

def scan(src,logs):
    env={}
    exec(compile(src.split("try:\n    sys.exit(main(")[0],"RX","exec"),env)
    out={}
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'run.log'
        for label,s in logs.items():
            f.write_text(s+'\n')
            buf=io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc=env['main']('scan',tmp,tmp,tmp,'synthetic_acct','syntheticnode','2001:db8::77',str(f))
            assert rc in (0,1)
            out[label]=('ip' if 'IP 주소 남음' in buf.getvalue() else 'format' if rc else 'clear')
    return out

names=('simple_nested_title','nested_title','nested_title6','long_title',
       'ansi_in_opener','zw_in_opener','fullwidth_tilde','encoded_tilde','encoded_br',
       'home_only','hidden_between','tilde','balanced','nested_closed_title','br')
logs={k:cases[k] for k in names}
clean=dict(clean_title='peer [status](v "short (note)")',clean_parens='[ok](v(1))',
           clean_link='a<br>b<link rel="preload" href="https://example.invalid/">c',
           clean_table=cases['clean_table'],home_clean=cases['home_clean'])
logs.update(clean)
report={k:scan(s,logs) for k,s in (('original',rx),('overlap_and_cap',guard),
                                   ('also_normalized_lines',all_lines),('also_extra_view_for_link',mixed))}
for group in report.values():
    assert all(group[n]=='clear' for n in clean)
for n in names:
    assert report['also_extra_view_for_link'][n] in ('ip','format')
print(json.dumps(report,indent=2))
