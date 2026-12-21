"""Offline synthetic GT-B tests. python3 -IB C/gt_cases.py SOURCE
Includes CommonMark controls, code-span padding, in-container references,
hidden/displayed HTML and log-shaped controls. No browser or external resources.
The static HTML projection below covers only the tested cases (not a general parser).
The guard tests use the RX function exactly as shipped. The full mock collection
uses substituted bytes for just the historical void digest (see gt_mock.py).
"""
from pathlib import Path
import contextlib,io,sys,html,re,json,tempfile,statistics,time
sys.path.insert(0,str(Path(__file__).parent))
from gt_mock import collect,collection,report
import markdown_it
from html.parser import HTMLParser
md=markdown_it.MarkdownIt('commonmark')
class Lite(HTMLParser):
    # Minimal visibility projection for controls in this file only.
    def __init__(self):
        super().__init__();self.text='';self.hidden=[]
    def handle_starttag(self,tag,attrs):
        if tag in ['br','p','hr','hgroup','div']: self.text+=' '
        if tag in ['style','script','template','title','noscript'] or 'hidden' in dict(attrs):
            self.hidden.append(tag)
    def handle_endtag(self,tag):
        if self.hidden and tag==self.hidden[-1]:self.hidden.pop()
        if tag in ['p','hgroup','div']:self.text+=' '
    def handle_data(self,x):
        if not self.hidden:self.text+=x
def display(x):
    raw=md.render(x)
    lite=Lite()
    lite.feed(raw);lite.close()
    return raw.strip(),lite.text.strip()

T={}
exec(collect.split("\nRX='",1)[1].split("'\nSJ=",1)[0].rsplit("\ntry:\n    sys.exit(main(",1)[0],T)
cases={
  'clean': 'Program PWSCF v.7.4.1 starts on synthetic data',
  'clean_floats': 'Epoch [12/20] elapsed=0.312s step=0.08',
  'clean_math': 'x = arr[i](\n  t , v)',
  'clean_tqdm': 'loading: 100%|##########| 15/15 [00:08<00:00, 1.78it/s]',
  'clean_gpu': 'Memory 4452 MiB / 24576 MiB | util 65%',
  'clean_eta': '100%|##########| 15/15 [00:08<00:00, 1.78it/s] (rank 0)',
  'clean_warn': 'NOTE: GPU load > 30% and <minimum 1.220s',
  'clean_trace': 'result = layers[i](x, k)\n  File "src/train.py", line 12',
  'clean_eta_float': '0.73<min 1.03, 4.05it/s',
  'clean_header': '<h2>4.5</h2>',
  'clean_time': 'clock 12:31:59<unknown',
  'clean_module': 'module 1.2.3<warning',
  'clean_ratio': 'fit residual 0.25<br/>0.47',
  'clean_number': 'job<local> 123.45',
  'code_pad': 'peer 192.0.'+chr(96)+' 2.8 '+chr(96),
  'code_pad6': 'peer 2001:db8:'+chr(96)+' :7 '+chr(96),
  'code_pad_host': 'host synthetic'+chr(96)+' node '+chr(96),
  'code_pad_user': 'who synthetic_'+chr(96)+' acct '+chr(96),
  'code_clean': 'peer 192.0.'+chr(96)+'2.8'+chr(96),
  'reference': 'peer [192.0.]2.8\n\n[192.0.]: /x',
  'reference_quote': 'peer [192.0.]2.8\n\n> [192.0.]: /x',
  'reference_list': 'peer [192.0.]2.8\n\n- [192.0.]: /x',
  'reference_host': 'host [synthetic]node\n\n> [synthetic]: /x',
  'reference_clean': '[workflow]\n\n> [workflow]: /x',
  'reference_full': 'peer [192.0.][abc]2.8\n\n> [abc]: /x',
  'mixed_html': '111<br><b>192.0.</b><link href="https://example.invalid/">2.8',
  'hidden': 'peer 192.0.<span hidden>x</span>2.8',
  'hidden6': 'peer 2001:db8:<span hidden>x</span>:7',
  'hidden_host': 'host synthetic<span hidden>x</span>node',
  'hidden_name': 'who synthetic_<span hidden>x</span>acct',
  'hidden_button': 'peer 192.0.<button hidden>x</button>2.8',
  'hidden_noscript': 'peer 192.0.<noscript>x</noscript>2.8',
  'hidden_style': 'peer 192.0.<style>x</style>2.8',
  'hidden_bis': '111<br><b>192.0.</b><style>x</style>2.8',
  'hidden_in_block': '111<br><b>192.0.</b><input type="hidden">2.8',
  'hidden_noscript2': '111<br><b>192.0.</b><noscript>x</noscript>2.8',
  'script_normal': 'peer 192.0.<script>x</script>2.8',
  'fragment': 'peer 192.0.<tag',
  'fragment6': 'peer 2001:db8:<tag',
  'fragment_user': 'who synthetic_<tag',
  'try1': 'peer 192.0.<span hidden class=test>x</span>2.8',
  'try2': 'peer 192.0.<!-- comment -->2.8',
  'try3': 'peer 192.0.<template><p>test</p></template>2.8',
  'try4': 'peer 192.0.<template><template>test</template>x</template>2.8',
  'plain4':'peer 192.0.2.8',
  'plain6':'peer 2001:db8::7',
  'plain_user':'who synthetic_acct',
  'plain_host':'host syntheticnode',
}
out=dict(markdown_it=markdown_it.__version__,sha=report['sha256'],samples={})
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'run.log'
    for k,x in cases.items():
        f.write_text(x)
        stream=io.StringIO()
        with contextlib.redirect_stdout(stream):
            rc=T['main']('scan',tmp,tmp,tmp,'synthetic_acct','syntheticnode','2001:db8::77',str(f))
        rawlog=stream.getvalue()
        payload,txt=display(x)
        rec=dict(source=x,html=payload,display=txt,scanner=rc,guard='다 못 푼 서식' in rawlog)
        out['samples'][k]=rec
        if k in ('clean','clean_tqdm','clean_math','clean_gpu','clean_time','clean_module','clean_ratio',
                 'code_pad','code_pad6','code_pad_host','code_pad_user','reference_quote','reference_list',
                 'reference_host','reference','hidden','hidden6','hidden_host','hidden_name','hidden_noscript',
                 'hidden_in_block','hidden_style','fragment6','plain4','plain6','plain_user','plain_host'):
            mock=collection(k,x)
            rec.update({z:mock[z] for z in ['rc','mock_push','extra_in_blob','guard_stopped','account_stopped','host_stopped','ip_stopped','format_stopped','alias_redacted'] if z in mock})
            assert rec['mock_push']==(rc==0),k
            assert not rec['mock_push'] or (rec['extra_in_blob'] and rec['alias_redacted'])
out['parser_cpu_median']={}
for label,fn,mk in [
 ('links',T['links'],lambda i:'[a]('*i+')'*i),
 ('refs',T['refs'],lambda i:'[abcdef]: v\n'+('[[a]'*i)),
 ('links_singles',T['links'],lambda i:'[x](abc(12))'*i),
 ('links_escapes',T['links'],lambda i:'[a](x)'+'\\'*i),
 ('links_flat',T['links'],lambda i:'[a](<foo'*i+'>)')]:
    rr=[]
    for n in (128,256,512,1024,2048):
        x=mk(n); times=[]
        for _ in range(3):
            t=time.process_time();fn(x);times.append(time.process_time()-t)
        rr.append([n,len(x),round(statistics.median(times),6)])
    out['parser_cpu_median'][label]=rr
print(json.dumps(out,indent=2))
