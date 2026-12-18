"""Validate visible output of the emphasis fixtures with markdown-it-py. Run after gq_c.py."""
from pathlib import Path
import re,json,markdown_it
p=Path(__file__).resolve().parent
res=json.loads((p/'gq_c.json').read_text())['collection']
md=markdown_it.MarkdownIt('commonmark')
out={'markdown_it_version':markdown_it.__version__}
for key,val in [('md_single','peer 192.0._2.8_'),('md_double','peer 192.0.__2.8__'),('md6','peer 2001:db8:_:77_')]:
    assert key+"='"+val+"'" in (p/'gq_c.py').read_text()
    plain=re.sub('<[^>]+>','',md.render(val)).strip()
    assert plain in ('peer 192.0.2.8','peer 2001:db8::77')
    out[key]={'test_log':val,'visible_text':plain,'mock_push':res[key]['mock_push'],'same_text_in_commit_blob':res[key].get('extra_in_blob',False)}
print(json.dumps(out,indent=2))
