"""Full synthetic GU handoffs. Use the same local fixtures as A and T; no network or real logs."""
from pathlib import Path
import json,sys,io,contextlib,re
folder=Path(__file__).resolve().parent.parent
def run(f,s):
    o=io.StringIO()
    with contextlib.redirect_stdout(o):exec(compile(s,str(f),'exec'),dict(__file__=str(f),__name__='__main__'))
    return json.loads(o.getvalue())
tests={'email_link':'peer 192.0.2.<8@example.invalid>', 'escaped_title':'peer 192.0.[2].8\n\n> [2]: /x "say \\"Hi\\""','control':'peer 192.0.'+chr(96)+' 2.8 '+chr(96)}
f=folder/'A/gu_stage.py'
x=f.read_text()
x=re.sub('for probe in normal .*?; do','for probe in '+' '.join(tests)+'; do',x,count=1)
x=x.replace('  run_block "$b";', '  case "$probe" in\n'+''.join("  "+k+") printf '%s\\n' '"+v+"' > \"$g/03_gb_relax.err\" ;;\n" for k,v in tests.items())+'  esac\n  run_block "$b";',1)
x=x.replace('  before=$(origin_sha)','  if listedx 03_gb_relax.err:1; then echo "LIST $probe yes"; else echo "LIST $probe no"; fi\n  before=$(origin_sha)',1)
x=x.split('assert len(results)')[0]
x=x.replace('print(json.dumps(dict(blocks=blocks,results=results),indent=2))',r'''
  row['line1_listed']=('LIST '+key+' yes') in p.stdout.splitlines()
  row['text_in_remote']=(folder/'03_gb_relax.err').read_text().strip()==tests[key]
print(json.dumps(results))''')
a=run(f,'tests='+repr(tests)+'\n'+x)
f=folder/'T/judge.py'
x=f.read_text().split('\nmodes=')[0]
x=x.replace("        put(j/'run.pid',","        put(j/'run.log',tests[mode]+'\\n')\n        put(j/'run.pid',")
x=x.replace('        def reg(at):',r'''        status.update(line1_listed='서식 run.log:1' in cc.stdout, view_mentions_log=any('run.log' in l for l in cc.stdout.splitlines() if '보기 (' in l),text_in_remote=git('show',top+':'+dst_real+'/run.log')==tests[mode])
        return status
        def reg(at):''')
t=run(f,'tests='+repr(tests)+'\n'+x+'\nprint(json.dumps({k:one(k) for k in tests}))')
print(json.dumps(dict(stage2=a,theta=t),indent=2))
for dd in (a,t):
 for k,row in dd.items():
  assert row['text_in_remote'] and row['line1_listed']==(k=='control')
