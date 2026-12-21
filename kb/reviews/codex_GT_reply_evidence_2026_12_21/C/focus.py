"""GT collection §4 probes. Run python3 -IB C/focus.py PATH_TO_SOURCE.
Requires markdown-it-py for the CommonMark controls. No remote or production data.
Each case is sent through the full collection block in an isolated local git fixture.
Test addresses are reserved. Controls distinguish text the renderer sees from a
two-stage ANSI / normalization / Markdown transform."""
from pathlib import Path
import html, json, re, sys
sys.path.insert(0,str(Path(__file__).parent))
from gt_mock import collection
import markdown_it

cases={
    'clean_table':'<table><tr><td>192.0.</td><td>clean</td></tr></table>',
    'home_clean':'~/checkpoints/uma.pt ~/cache/model.pt',
    'br':'111<br><b>192.0.</b>2.8',
    'hidden_between':'111<br><b>192.0.</b><link rel="preload" href="https://example.invalid/">2.8',
    'td':'<td>111</td><td>192.0.<b>2.8</b></td>',
    'p':'<p>111</p><p>192.0.<b>2.8</b></p>',
    'div':'<div>111</div><div>192.0.<b>2.8</b></div>',
    'div6':'<div>111</div><div>2001:db8:<b>:7</b></div>',
    'comment_between':'111<br><!--9--><b>192.0.</b>2.8',
    'br_ansi':'111<BR class=x/>\x1b[31m192.0.<b>2.8</b>',
    'tilde':'peer 192.0.~2.8~',
    'tilde6':'peer 2001:db8:~:77~',
    'tilde_home':'see ~/run and peer 192.0.~2.8~',
    'balanced':'peer [192.0.](https://example.invalid/v(1))2.8',
    'angle':'peer [192.0.](<./v)1>)2.8',
    'quoted_title':'peer [192.0.](https://example.invalid/v(1) "one)")2.8',
    'unbalanced':'peer [text](https://example.invalid',
    'deep':'peer [text](https://example.invalid/'+'('*33+'q'+')'*33+')',
    'simple_nested_title':'peer [192.0.](v "[x](a(b)")2.8',
    'nested_title':'peer [192.0.](https://example.invalid/ "[x](a(b)")2.8',
    'nested_title6':'peer [2001:db8:](https://example.invalid/ "[x](a(b)"):7',
    'nested_closed_title':'peer [192.0.](https://example.invalid/ "[x](a(b))")2.8',
    'nested_parentheses':'peer [192.0.](v(a(b)))2.8',
    'long_title':'peer [192.0.](v "'+'a'*2000+') b")2.8',
    'ansi_in_opener':'peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8',
    'zw_in_opener':'peer [192.0.]\u200b(https://example.invalid/v(1))2.8',
    'fullwidth_tilde':'peer 192.0.～2.8～',
    'encoded_tilde':'peer 192.0.&#126;2.8&#126;',
    'encoded_br':'111&lt;br&gt;&lt;b&gt;192.0.&lt;/b&gt;2.8',
    'home_only':'peer [192.0.]\x1b[0m(~/v(1))2.8',
}

md=markdown_it.MarkdownIt('commonmark')
def visible(s):
    rendered=md.render(s)
    return html.unescape(re.sub('<[^>]+>','',rendered)).strip()

def run():
    results={}
    for name,text in cases.items():
        result=collection(name,text)
        row={k:result.get(k,False) for k in ('rc','mock_push','extra_in_blob','ip_stopped','format_stopped')}
        if any(z in name for z in ['title','opener','angle','nested','balanced','home_only']):
            rendered=visible(text)
            row['commonmark_text']=rendered
            row['ansi_then_commonmark_text']=visible(text.replace('\x1b[0m',''))
        results[name]=row
    assert all(results[n]['ip_stopped'] for n in ('br','td','p','div','tilde','balanced','angle'))
    print(json.dumps(dict(markdown_it=markdown_it.__version__,collection=results),indent=2))
if __name__=='__main__':
    run()
