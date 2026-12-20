"""Verify HTML rendering behavior, w-in-bs non-redundancy mutant, and minimal proposed fixes."""
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

DOC = Path("/tmp/gs_review_4a09b2d70/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
body = DOC.read_text(encoding="utf-8").split("```bash\n", 1)[1].split("```", 1)[0]
assert hashlib.sha256(body.encode()).hexdigest().startswith("ba381f6618699818")
rd_src = body.split("cat > \"$TMP/rd.py\" <<'PY' &&\n", 1)[1].split("\nPY\n", 1)[0]
helper_src = rd_src.split("def species(", 1)[0]

# 1. Test whether removing `+ w` on line 356 (`for z in [t, c, o] + w:` -> `for z in [t, c, o]:`)
#    is actually observable!
ns_orig = {}
exec(helper_src, ns_orig)

mut_src = helper_src.replace("for z in [t, c, o] + w:", "for z in [t, c, o]:", 1)
assert mut_src != helper_src
ns_mut = {}
exec(mut_src, ns_mut)

witnesses = [
    b"111<td id=* class=_ title=~><b>192.0.</b>2.8</td>",
    b"111<td id=* class=_ title=~ data=`><b>192.0.</b>2.8</td>",
    b"111<div id=* class=_ title=~><b>192.0.</b>2.8</div>",
    b"111<td id=* class=_ title=~>IBB<b>TEST</b>USER</td>",
]

def hits_any(ns, raw: bytes) -> bool:
    fb, bad = ns["forms"](raw)
    if bad:
        return True
    for v in [raw] + list(fb):
        if ns["ip_hits"](v, []):
            return True
        if re.search(rb"(?<![A-Za-z0-9])IBBTESTUSER(?![A-Za-z0-9])", v, re.I):
            return True
    return False

mut_results = {}
for w in witnesses:
    mut_results[w.decode()] = {
        "orig_stops": hits_any(ns_orig, w),
        "mut_without_w_stops": hits_any(ns_mut, w),
    }

# 2. Check HTML5 rendering via stdlib HTMLParser for each HTML probe
# Classify the 64 BRK tags by HTML5 visual rendering behavior
NON_BREAKING_METADATA_OR_INVISIBLE_IN_BRK = [
    "base", "basefont", "col", "colgroup", "frame", "frameset",
    "head", "html", "body", "link", "menuitem", "noframes",
    "param", "title", "track",
]
# Note: `option` and `optgroup` render as inline text when placed outside <select> in browsers!
INLINE_OUTSIDE_SELECT_IN_BRK = ["option", "optgroup"]

class BrowserLikeText(HTMLParser):
    """Approximates browser innerText for single-line HTML fragments."""
    HIDDEN = {"style", "script", "template", "title", "head"}
    BLOCK = {
        "address", "article", "aside", "blockquote", "br", "caption", "center",
        "dd", "details", "dialog", "dir", "div", "dl", "dt", "fieldset",
        "figcaption", "figure", "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6",
        "header", "hgroup", "hr", "legend", "li", "listing", "main", "menu",
        "nav", "ol", "p", "pre", "search", "section", "summary", "table",
        "tbody", "td", "tfoot", "th", "thead", "tr", "ul", "xmp",
    }
    REPLACED = {"textarea", "select", "button", "input", "img", "iframe", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.hide_depth = 0

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t in self.HIDDEN:
            self.hide_depth += 1
        elif self.hide_depth == 0 and (t in self.BLOCK or t in self.REPLACED):
            self.out.append(" ")

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in self.HIDDEN and self.hide_depth > 0:
            self.hide_depth -= 1
            self.out.append(" ")
        elif self.hide_depth == 0 and (t in self.BLOCK or t in self.REPLACED):
            self.out.append(" ")

    def handle_data(self, data):
        if self.hide_depth == 0:
            self.out.append(data)

    def handle_pi(self, data):
        pass  # ignored as bogus comment in HTML5

    def handle_decl(self, decl):
        pass  # ignored in HTML5

    def unknown_decl(self, data):
        pass  # CDATA in HTML5 body treated as bogus comment

def render_browser_text(html_s: str) -> str:
    p = BrowserLikeText()
    p.feed(html_s)
    p.close()
    return " ".join("".join(p.out).split())

html_samples = [
    "<div>111</div><div>192.0.<link>2.8</div>",
    '<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>',
    "<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>",
    "<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>",
    "111<br/><i>192.0.</i><link>2.8",
    "<style>111</style><b>192.0.</b>2.8",
    "<script>111</script><b>192.0.</b>2.8",
    "<textarea>111</textarea><b>192.0.</b>2.8",
    "<template>111</template><b>192.0.</b>2.8",
    "<hgroup>111</hgroup><b>192.0.</b>2.8",
    "<xmp>111</xmp><b>192.0.</b>2.8",
    "192.0.<?pi?>2.8",
    "192.0.<!A x>2.8",
    "192.0.<![CDATA[]]>2.8",
    '192.0.<b class="x"id="y">2.8</b>',
    "192.0.<b/class=x>2.8</b>",
    "192.0.<b/ >2.8</b>",
]

rendered = {s: render_browser_text(s) for s in html_samples}

out = {
    "w_in_bs_mutant_check": mut_results,
    "non_breaking_metadata_in_brk_64": NON_BREAKING_METADATA_OR_INVISIBLE_IN_BRK,
    "inline_outside_select_in_brk_64": INLINE_OUTSIDE_SELECT_IN_BRK,
    "html5_browser_like_text": rendered,
}
Path("/tmp/gs_probe_A/render_and_mutants.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
