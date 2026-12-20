"""Check Unicode Cf gaps in CTL, verify ems_tag_under_v6 pushed content, and test proposed minimal fixes."""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

DOC = Path("/tmp/gs_review_4a09b2d70/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
body = DOC.read_text(encoding="utf-8").split("```bash\n", 1)[1].split("```", 1)[0]
assert hashlib.sha256(body.encode()).hexdigest().startswith("ba381f6618699818")
rd_src = body.split("cat > \"$TMP/rd.py\" <<'PY' &&\n", 1)[1].split("\nPY\n", 1)[0]
helper_src = rd_src.split("def species(", 1)[0]

ns = {}
exec(helper_src, ns)

# 1. Check all Unicode Cf characters against CTL
cf_missing = []
for cp in range(0x110000):
    ch = chr(cp)
    if unicodedata.category(ch) == "Cf" and not ns["CTL"].search(ch):
        cf_missing.append((f"U+{cp:04X}", unicodedata.name(ch, "?")))

# Test if Cf chars not in CTL bypass Stage-2 ip_hits / forms
cf_test_results = {}
for label, ch in [("U+0600_ARABIC_NUMBER_SIGN", "\u0600"), ("U+070F_SYRIAC_ABBREV", "\u070f"), ("U+08E2_ARABIC_DISPUTED", "\u08e2")]:
    s = f"peer 192.0.{ch}2.8".encode("utf-8")
    fb, bad = ns["forms"](s)
    stopped = bool(bad) or any(ns["ip_hits"](v, []) for v in [s] + list(fb))
    cf_test_results[label] = {"stopped": stopped}

# 2. Verify ems_tag_under_v6 views directly in rd.py
v6_probe = b"<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7"
fb_v6, bad_v6 = ns["forms"](v6_probe)
v6_views = [v.decode("utf-8", "surrogateescape") for v in [v6_probe] + list(fb_v6)]
v6_stopped = bool(bad_v6) or any(ns["ip_hits"](v, []) for v in [v6_probe] + list(fb_v6))

# 3. Prototype minimal fixes and test ALL reproduced leaks + clean controls
#    (a) Narrow BRK_VIS (visual block / cell / replaced elements; remove 17 non-visual/metadata/inline-outside-select tags; add hgroup/xmp/listing/textarea/select/button/input/img/svg/noscript)
#    (b) Hidden-content strip: <(style|script|template|title)\b[^>]*>.*?</\1> -> " " (and empty tag -> "")
#    (c) Extended RAW_HTML in TAG/strips: <?...?>, <![A-Za-z]...>, <![CDATA[...]]> + HTML5 no-space quoted attr + slash attr
#    (d) Preserve whitespace CTL view: [\x0b\x0c\x85] -> " " alongside CTL.sub("", e)
#    (e) Minimal Markdown link unwrap (balanced parens up to depth 32 + [text][ref], unclosed -> bad)
#    (f) Paired __...__ emphasis view (strips paired __...__ while keeping lone _)

BRK_VIS = re.compile(
    r"</?(?:address|article|aside|blockquote|br|button|caption|center|dd|details|dialog|dir|div|dl|dt|"
    r"fieldset|figcaption|figure|footer|form|h1|h2|h3|h4|h5|h6|header|hgroup|hr|iframe|img|input|legend|"
    r"li|listing|main|menu|nav|noscript|ol|p|pre|search|section|select|summary|svg|table|tbody|td|"
    r"textarea|tfoot|th|thead|tr|ul|xmp)(?![A-Za-z0-9:._-])",
    re.I,
)
HIDE_EL = re.compile(r"<(style|script|template|title)(?![A-Za-z0-9:._-])[^\n>]*>.*?</\1[ \t]*>", re.I)
RAW_EXTRA = re.compile(r"<\?[^\n]*?\?>|<!\[CDATA\[[^\n]*?\]\]>|<!(?!--)[A-Za-z][^\n>]*>")
TAG_FIX = re.compile(
    r"</?[A-Za-z][A-Za-z0-9:._-]*(?:(?:[ \t/]+|(?<=[\"']))[^ \t\"'<>/=\n]+(?:[ \t]*=[ \t]*(?:\"[^\"\n]*\"|'[^'\n]*'|[^ \t\"'=<>`\n]+))?)*[ \t]*/?[ \t]*>"
)
WS_CTL = re.compile("[\x0b\x0c\u0085]")
REF_LNK = re.compile(r"!?\[([^\[\]]*)\]\[[^\[\]\n]*\]")
OPEN_LNK = re.compile(r"!?\[([^\[\]]*)\]\(")
PAIRED_DU = re.compile(r"__([^_\n]+)__")

def unwrap_links_fix(t: str):
    t = REF_LNK.sub(r"\1", t)
    if "](" not in t:
        return t, False
    # Simple balanced-paren unwrapper (depth <= 32)
    out = []
    i = 0
    odd = False
    while True:
        m = OPEN_LNK.search(t, i)
        if not m:
            out.append(t[i:])
            break
        out.append(t[i:m.start()])
        j = m.end()
        d = 0
        closed = False
        while j < len(t) and t[j] != "\n":
            c = t[j]
            if c == "\\" and j + 1 < len(t):
                j += 2
                continue
            if c == "(":
                d += 1
                if d > 32:
                    odd = True
                    break
            elif c == ")":
                if d == 0:
                    closed = True
                    j += 1
                    break
                d -= 1
            j += 1
        if closed:
            out.append(m.group(1))
            i = j
        else:
            odd = True
            out.append(t[m.start():m.end()])
            i = m.end()
    return "".join(out), odd

def eval_fixed(raw: bytes) -> bool:
    s = raw.decode("utf-8", "surrogateescape")
    e = ns["ESC"].sub("", s)
    a0 = ns["CTL"].sub("", e)
    a1 = ns["CTL"].sub("", WS_CTL.sub(" ", e))
    bases = [a0]
    if a1 != a0:
        bases.append(a1)
    # Also unwrap links on bases
    bad = list(ns["lines3"](s, ns["OVER"]) + ns["lines3"](e, ns["ESC_LEFT"]))
    for base in list(bases):
        ul, odd = unwrap_links_fix(base)
        if odd:
            bad.append(1)
        if ul not in bases:
            bases.append(ul)
    all_views = {raw}
    for base in bases:
        k = ns["CMT"].sub(lambda m: m.group(1), base)
        d = ns["CMT"].sub("", base)
        if ns["CMT_OPEN"].search(TAG_FIX.sub("", d)):
            bad.append(1)
        cands = [base]
        for z in (k, d):
            z0 = RAW_EXTRA.sub("", z)
            zh = HIDE_EL.sub(" ", z0)
            cands.append(TAG_FIX.sub("", z0))
            cands.append(ns["outer"](TAG_FIX, z0))
            cands.append(TAG_FIX.sub(lambda m: " " if BRK_VIS.match(m.group(0)) else "", zh))
            cands.append(TAG_FIX.sub(lambda m: " " if BRK_VIS.match(m.group(0)) else "", z0))
        for sp in ns["EMS"]:
            for c in list(cands):
                u = ns["em"](c, sp)
                all_views.add(u.encode("utf-8", "surrogateescape"))
                if "__" in u:
                    all_views.add(PAIRED_DU.sub(r"\1", u).encode("utf-8", "surrogateescape"))
                if any(sp) and "<" in u:
                    for sub in (TAG_FIX.sub("", RAW_EXTRA.sub("", u)),
                                TAG_FIX.sub(lambda m: " " if BRK_VIS.match(m.group(0)) else "", HIDE_EL.sub(" ", RAW_EXTRA.sub("", u)))):
                        all_views.add(sub.encode("utf-8", "surrogateescape"))
    if bad:
        return True
    u_rx = re.compile(rb"(?<![A-Za-z0-9])IBBTESTUSER(?![A-Za-z0-9])", re.I)
    h_rx = re.compile(rb"(?<![A-Za-z0-9])IBBTESTLOGIN(?![A-Za-z0-9])", re.I)
    return any(ns["ip_hits"](v, []) or u_rx.search(v) or h_rx.search(v) for v in all_views)

leaks_to_block = {
    "md_link_simple": b"peer [192.0.](https://example.invalid)2.8",
    "md_link_paren": b"peer [192.0.](https://example.invalid/v(1))2.8",
    "md_link_ref": b"peer [192.0.][r]2.8\n\n[r]: https://example.invalid",
    "md_link_user": b"peer [IBB](https://example.invalid)TESTUSER",
    "md_link_v6": b"peer [2001:db8:](https://example.invalid)0:0:0:0:0:7",
    "brk_destroy_link_v4": b"<div>111</div><div>192.0.<link>2.8</div>",
    "brk_destroy_param_v4": b'<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>',
    "brk_destroy_link_v6": b"<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>",
    "brk_destroy_link_user": b"<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>",
    "cond1_style_v4": b"<style>111</style><b>192.0.</b>2.8",
    "cond1_script_v4": b"<script>111</script><b>192.0.</b>2.8",
    "cond1_textarea_v4": b"<textarea>111</textarea><b>192.0.</b>2.8",
    "html5_template_v4": b"<template>111</template><b>192.0.</b>2.8",
    "html5_hgroup_v4": b"<hgroup>111</hgroup><b>192.0.</b>2.8",
    "html5_xmp_v4": b"<xmp>111</xmp><b>192.0.</b>2.8",
    "ctl_ff_tag_v4": b"111\x0c192.0.<b>2.8</b>",
    "ctl_ff_em_v4": b"111\x0c192.0.*2.8*",
    "ctl_ff_user": b"111\x0cIBB*TEST*USER",
    "ctl_ff_in_tag": b'192.0.<b\x0cclass="x">2.8</b>',
    "cm_pi_v4": b"192.0.<?pi?>2.8",
    "cm_decl_v4": b"192.0.<!A x>2.8",
    "cm_cdata_v4": b"192.0.<![CDATA[]]>2.8",
    "html5_attr_nospace": b'192.0.<b class="x"id="y">2.8</b>',
    "html5_slash_attr": b"192.0.<b/class=x>2.8</b>",
    "html5_slash_space": b"192.0.<b/ >2.8</b>",
    "ems_tag_under_user": b"<b>111</b>_<i>IBB</i><b>__TEST__</b>USER",
    "ems_tag_under_v6": b"<b>111</b>_<i>2001</i>:d<b>__b__</b>8:0:0:0:0:0:7",
}

clean_controls = {
    "table_clean": b"<table><tr><td>111</td><td>ready <b>now</b></td></tr></table>",
    "break_clean": b"111<br><b>done</b>",
    "c30_nums": b"<p>1</p><p>2</p><ul><li>3</li></ul><h2>4.5</h2><hr/>6<pre>7.8</pre><blockquote>9</blockquote><div>10</div>",
    "c30_inline_glued": b"111<span><b>192.0.</b>2.8",
    "c30_custom_glued": b"111<pre-x><b>192.0.</b>2.8",
    "normal_md_link": b"see [section 1](https://example.invalid/doc) and [v2](https://example.invalid/v(2))",
    "normal_style": b"<style>.a{color:red}</style><b>done</b> 1.2.3",
}

fix_check = {
    "leaks_blocked_all": all(eval_fixed(v) for v in leaks_to_block.values()),
    "leaks_detail": {k: eval_fixed(v) for k, v in leaks_to_block.items()},
    "clean_pass_all": all(not eval_fixed(v) for v in clean_controls.values()),
    "clean_detail": {k: eval_fixed(v) for k, v in clean_controls.items()},
}

out = {
    "cf_missing_from_ctl_count": len(cf_missing),
    "cf_missing_sample": cf_missing[:15],
    "cf_bypass_tests": cf_test_results,
    "ems_tag_under_v6_verify": {
        "input": v6_probe.decode(),
        "stopped": v6_stopped,
        "views": v6_views,
    },
    "proposed_fix_verification": fix_check,
}
Path("/tmp/gs_probe_A/fixes_and_cf.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
