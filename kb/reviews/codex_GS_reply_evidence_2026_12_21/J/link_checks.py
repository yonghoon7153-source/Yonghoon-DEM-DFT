"""Cross-check memo lists and synthetic rendered text. No git, network or real science data."""
from pathlib import Path
import re,json,io,contextlib,tempfile,sys,hashlib,html,time,statistics
from markdown_it import MarkdownIt
exec(Path(__file__).with_name("forms.py").read_text().split('def rows():')[0])
md=MarkdownIt("commonmark")
out={}
for tag,d in [('stage2',A),('theta',T)]:
 b=d['BRK'].pattern.split('(?:',1)[1].split(')',1)[0].split('|')
 out[tag]={'total':len(b),'distinct':len(set(b)),'sorted_sha256':hashlib.sha256((' '.join(sorted(b))).encode()).hexdigest()}
assert out['theta']==out['stage2']
def test_one(x):
    vs,odd=A['forms'](x.encode())
    a=bool(odd or any(A['ip_hits'](q,[]) for q in [x.encode(),*vs]))
    f.write_text(x)
    rc=scan_theta(f)['rc']
    parsed=md.render(x)
    spaced=re.sub(r'(?i)<(?:br|td|th|tr|div|p)\b[^>]*>', ' ',parsed)
    visible=html.unescape(re.sub('<[^>]*>','',spaced)).strip()
    return {'source':x,'stage2_flag':a,'rendered_text':visible,'theta_rc':rc,'unresolved':T['links'](x)[1],'unwrapped':T['lnk'](x)}
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'run.log'
 out['samples']={k:test_one(x) for k,x in {
  'balanced':'peer [192.0.](https://example.invalid/v(1))2.8',
  'title':'peer [192.0.](https://example.invalid/v(1) "a)")2.8',
  'escaped':r'peer [192.0.](https://example.invalid/a\)b)2.8',
  'empty_text':'peer 192.0.[](https://example.invalid/v(1))2.8',
  'image':'peer 192.0.![logo](https://example.invalid/image.png)2.8',
  'angle':'peer [192.0.](<./v)1>)2.8',
  'endpoint':'peer [192.0.](example.invalid/'+32*'('+32*')'+')2.8',
  'depth_33':'[label](example.invalid/'+33*'('+33*')'+')',
  'unclosed':'event [t](pending',
  'closed':'start [a](example.invalid/r(1)) done',
  'normal_home':'the files are in ~/work/run',
  'tilde':'peer 192.0.~2.8~',
  'esc_tilde':'peer 192.0.&#126;2.8&#126;',
  'wrapped':'peer [192.0.](example.invalid/a\n"title")2.8',
  'example_link_in_title':'peer [192.0.](example.invalid "try [x](v(1))")2.8',
  'term':'peer [192.0.]\x1b[31m(example.invalid/x(1))2.8',
  'md_inline':'peer 192.0.[2](example.invalid/v(1)).8',
  'formatted_label':'job_111_192.0._2.8_',
  'markup_span':'111<br><b>192.0.</b><span>2.8</span>',
  'normal_label':'111<br><b>task</b>',
  'br_stop':'111<br><b>192.0.</b>2.8',
  'tilde_home':'~/work/line1|~/work/line2',
  'br_no_proc':'job [1] (no file)',
  'hidden_between':'111<br><b>192.0.</b><link rel="preload" href="https://example.invalid/">2.8',
  'hidden_base':'111<br><b>192.0.</b><base>2.8',
  'split_escape':'[192.0.](<a)>)2.8',
  'escaped_before':r'peer \[192.0.](example.invalid/r(1))2.8',
  'multi':'peer [192.0.](v1)[2.8](v2)',
  'angle_inside':'peer [192.0.](<a(b>)2.8',
 }.items()}
# Deterministic work count of the parser per input length; wall time recorded for context only.
out['scaling']={}
for mode in ['nested','unclosed','siblings','close_at_end']:
 trials=[]
 for n in (128,256,512,1024,2048):
  data={'nested':'[x]('*n+')'*n,'unclosed':'[x]('*n,'siblings':'[x](v(1))'*n,
        'close_at_end':'[x](<v)'*n+'>'}[mode]
  q=[]
  for _ in range(3):
   start=time.process_time()
   pairs,bad=T['links'](data)
   q.append(time.process_time()-start)
  trials.append([n,len(data),len(pairs),bad,round(statistics.median(q),6)])
 out['scaling'][mode]=trials
print(json.dumps(out,indent=2))
