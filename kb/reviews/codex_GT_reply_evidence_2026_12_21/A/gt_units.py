"""Linux Python 3: python3 -IB A/gt_units.py SOURCE. Offline scanner-only checks."""
import importlib.util
import sys, json, time, statistics
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import gt_stage2 as gm
q=gm.helpers()
md=gm.markdown_it.MarkdownIt("commonmark")
def scan(text):
    b=text.encode()
    vs,bad=q['forms'](b)
    return bool(bad or q['guard'](text,{"ibb"}) or any(q['ip_hits'](v,[]) or b"IBBTESTUSER" in v for v in [b,*vs]))
out={}
for name,txt in [('wrapped', '192.0.'+chr(96)+' 2.8 '+chr(96)),('one_side','192.0.'+chr(96)+' 2.8'+chr(96)),('two_spaces','192.0.'+chr(96)+'  2.8  '+chr(96)),('double_tick','IBB'+chr(96)*2+' TEST '+chr(96)*2+'USER'),('brackets','peer [192.0.][a\\]]2.8\n\n[a\\]]: v')]:
    tokens=[g for t in md.parse(txt) for g in (t.children or [])]
    normalized=''.join(t.content for t in tokens if t.type in ('text','code_inline'))
    out[name]={'input':txt,'rendered_inline_text':normalized,'actual_original_stop':scan(txt),'if_also_examining_rendered_text':scan(normalized),'lk':q['lnk'](txt)}
out['timing_cpu_s']={}
for key in ('nested','mixed','control'):
    rows=[]
    for n in (128,256,512,1024,2048):
        test={'nested':'['*n+'x'+']'*n+'(v)', 'mixed':'[**q**](v)'*n,'control':'[q](v)'*n}[key]
        ts=[]
        for _ in range(3):
            t0=time.process_time()
            q['lnk'](test)
            t1=time.process_time()
            q['guard'](test,set())
            ts.append((t1-t0,time.process_time()-t1))
        rows.append({'n':n,'chars':len(test),'lnk':round(statistics.median(x[0] for x in ts),6),'guard':round(statistics.median(x[1] for x in ts),6)})
    out['timing_cpu_s'][key]=rows
print(json.dumps(out,indent=2))
