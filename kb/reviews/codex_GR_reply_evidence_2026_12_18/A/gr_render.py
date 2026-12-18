"""Illustrate three cases from extra.json without a browser or network.
Usage: python3 -IB A/gr_render.py SOURCE. Requires markdown-it-py.
Evaluates the unmodified helper defs embedded in the pinned collection block.
Alternative views are computed separately, not applied to the block under test.
"""
from pathlib import Path
from html.parser import HTMLParser
import hashlib, json, sys, re
import markdown_it
src=Path(sys.argv[1]).resolve()
doc=(src/"kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md").read_text()
body=doc.split("\x60\x60\x60bash\n",1)[1].split("\x60\x60\x60",1)[0]
assert hashlib.sha256(body.encode()).hexdigest()=="a93de97bf362ce7fffda146cadac367b52d733aa733403bd376774f4cb7d7344"
q={}
exec(doc.split('cat > "$TMP/rd.py"')[1].split('\n',1)[1].split('def species(')[0],q)
class Boundaries(HTMLParser):
 def __init__(self):
    super().__init__()
    self.fragments=[]
 def handle_data(self,data):
    self.fragments.append(data)
 def handle_starttag(self,tag,attrs):
    if tag in ('br','td','tr','th'):self.fragments.append(' ')
cases=json.loads(Path(__file__).with_name('extra.json').read_text())['cases']
md=markdown_it.MarkdownIt('commonmark')
out={}
for k in ['break_prefix','table_bold','tag_break','md_full_v6','break_suffix','md_mixed']:
 txt=cases[k]['log_line']
 b=txt.encode()
 f,bad=q['forms'](b)
 views=[b]+list(f)
 parser=Boundaries()
 parser.feed(md.render(txt))
 display=''.join(parser.fragments).strip()
 # One hypothetical additional scanner view, preserving structural boundaries.
 x=q['TAG'].sub(lambda m:" " if re.match(r'</?(?:br|td|th|tr)\b',m.group(),re.I) else "",txt)
 extra=q['em'](x,(1,2,1,1))
 out[k]=dict(source=txt,commonmark_html=md.render(txt).strip(),text_with_explicit_html_cell_or_line_breaks=display,seen=[v.decode() for v in views],current_stop=bool(bad) or any(q['ip_hits'](v,[]) for v in views),extra_view=extra,extra_view_detects=bool(q['ip_hits'](extra.encode(),[])))
print(json.dumps(dict(markdown_it_py=markdown_it.__version__,cases=out),indent=2))
