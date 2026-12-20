import hashlib
import json
import re
import time
from html.parser import HTMLParser
from pathlib import Path

doc_path = Path("/tmp/gs_review_4a09b2d70/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
doc = doc_path.read_text(encoding="utf-8")
bash_block = doc.split("```bash\n", 1)[1].split("```", 1)[0]
block_sha = hashlib.sha256(bash_block.encode("utf-8")).hexdigest()
assert block_sha.startswith("ba381f6618699818"), f"unexpected block sha {block_sha}"

rd_src = bash_block.split("cat > \"$TMP/rd.py\" <<'PY' &&\n", 1)[1].split("\nPY\n", 1)[0]
helper_src = rd_src.split("def species(", 1)[0]

ns = {}
exec(helper_src, ns)

try:
    import markdown_it
    md_cm = markdown_it.MarkdownIt("commonmark")
    md_gfm = markdown_it.MarkdownIt("gfm-like")
    md_ver = markdown_it.__version__
except Exception as e:
    md_cm = md_gfm = None
    md_ver = f"unavailable: {e}"

USER = "IBBTESTUSER"
HOST = "IBBTESTLOGIN"


def wd(x):
    return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(x.encode()) + rb"(?![A-Za-z0-9])", re.I)


PATS = [("user", wd(USER)), ("host", wd(HOST))]


def eval_line(raw: bytes):
    fb, bad = ns["forms"](raw)
    views = [raw] + list(fb)
    ip_hit = False
    pat_hits = []
    for v in views:
        if ns["ip_hits"](v, []):
            ip_hit = True
        for lab, rx in PATS:
            if rx.search(v) and lab not in pat_hits:
                pat_hits.append(lab)
    stopped = bool(bad) or ip_hit or bool(pat_hits)
    return {
        "stopped": stopped,
        "ip_hit": ip_hit,
        "pat_hits": pat_hits,
        "bad_lines": bad,
        "n_views": len(views),
        "views": [v.decode("utf-8", "surrogateescape") for v in views[:25]],
    }


# 1. Replay all GR A/extra.json cases
gr_extra = json.loads(
    Path("/tmp/gs_review_4a09b2d70/kb/reviews/codex_GR_reply_evidence_2026_12_18/A/extra.json").read_text()
)
gr_replay = {}
for k, v in gr_extra["cases"].items():
    if "log_line" not in v:
        continue
    res = eval_line(v["log_line"].encode("utf-8"))
    gr_replay[k] = {
        "log_line": v["log_line"],
        "old_gr_rc": v["rc"],
        "new_stopped": res["stopped"],
        "ip_hit": res["ip_hit"],
        "pat_hits": res["pat_hits"],
        "bad_lines": res["bad_lines"],
    }

# 2. Extract exact 64 BRK tag names and test EVERY ONE for address destruction
brk_m = re.search(r"\(\?:([a-z0-9|]+)\)", ns["BRK"].pattern)
brk_names = brk_m.group(1).split("|")
assert len(brk_names) == 64, f"expected 64 BRK names, got {len(brk_names)}"

brk_destruction_v4 = {}
brk_destruction_v6 = {}
brk_boundary_works = {}
for tag in brk_names:
    s4 = f"<div>111</div><div>192.0.<{tag}>2.8</div>"
    brk_destruction_v4[tag] = eval_line(s4.encode("utf-8"))["stopped"]
    s6 = f"<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<{tag}>7</td></tr></table>"
    brk_destruction_v6[tag] = eval_line(s6.encode("utf-8"))["stopped"]
    sb = f"<{tag}>111</{tag}><b>192.0.</b>2.8"
    brk_boundary_works[tag] = eval_line(sb.encode("utf-8"))["stopped"]

# 3. Missing HTML5 / CommonMark Condition-1 / hidden / block / replaced elements NOT in BRK
missing_candidates = [
    "script", "style", "textarea", "template", "noscript",
    "hgroup", "xmp", "listing", "plaintext",
    "select", "button", "input", "img", "svg", "math", "canvas",
    "video", "audio", "object", "embed", "picture", "marquee", "multicol",
    "wbr", "output", "meter", "progress", "rb", "rt", "rtc", "rp",
    "source", "meta", "area", "map", "slot", "portal", "fencedframe",
]
missing_results = {}
for tag in missing_candidates:
    if tag in brk_names:
        continue
    s_wrap = f"<{tag}>111</{tag}><b>192.0.</b>2.8"
    s_sep = f"<span>111</span><{tag}><b>192.0.</b>2.8"
    r_wrap = eval_line(s_wrap.encode("utf-8"))
    r_sep = eval_line(s_sep.encode("utf-8"))
    cm_html = md_cm.render(s_wrap).strip() if md_cm else None
    missing_results[tag] = {
        "wrap_input": s_wrap,
        "wrap_stopped": r_wrap["stopped"],
        "sep_stopped": r_sep["stopped"],
        "cm_html": cm_html,
    }

# 4. Targeted adversarial probe bank (RFC test addresses only!)
probes = {
    # A. Markdown links (GR P1-2 parity check!)
    "md_link_simple": b"peer [192.0.](https://example.invalid)2.8",
    "md_link_paren": b"peer [192.0.](https://example.invalid/v(1))2.8",
    "md_link_ref": b"peer [192.0.][r]2.8\n\n[r]: https://example.invalid",
    "md_link_img": b"peer ![192.0.](https://example.invalid/a.png)2.8",
    "md_link_br": b"111<br>[192.0.](https://example.invalid/v(1))2.8",
    "md_link_user": b"peer [IBB](https://example.invalid)TESTUSER",
    "md_link_host": b"peer [IBB](https://example.invalid)TESTLOGIN",
    "md_link_v6": b"peer [2001:db8:](https://example.invalid)0:0:0:0:0:7",
    "md_link_short_v6": b"peer [2001:db8:](https://example.invalid):7",
    "md_link_in_filename": b"peer_[192.0.](x)2.8.txt",

    # B. Non-breaking / invisible metadata tags in BRK destroying address in cells()
    "brk_destroy_link_v4": b"<div>111</div><div>192.0.<link>2.8</div>",
    "brk_destroy_base_v4": b"<div>111</div><div>192.0.<base>2.8</div>",
    "brk_destroy_param_v4": b"<table><tr><td>111</td><td>192.0.<param name=\"x\">2.8</td></tr></table>",
    "brk_destroy_track_v4": b"<table><tr><td>111</td><td>192.0.<track>2.8</td></tr></table>",
    "brk_destroy_col_v4": b"<table><tr><td>111</td><td>192.0.<col>2.8</td></tr></table>",
    "brk_destroy_colgroup_v4": b"<table><tr><td>111</td><td>192.0.<colgroup>2.8</td></tr></table>",
    "brk_destroy_head_v4": b"<div>111</div><div>192.0.<head>2.8</div>",
    "brk_destroy_basefont_v4": b"<div>111</div><div>192.0.<basefont>2.8</div>",
    "brk_destroy_link_v6": b"<table><tr><td>111</td><td>2001:db8:0:0:0:0:0:<link>7</td></tr></table>",
    "brk_destroy_link_user": b"<table><tr><td>111</td><td>IBB<link>TESTUSER</td></tr></table>",
    "brk_destroy_param_host": b"<table><tr><td>111</td><td>IBB<param name=\"a\">TESTLOGIN</td></tr></table>",
    "brk_destroy_br_plus_link": b"111<br/><i>192.0.</i><link>2.8",
    "brk_destroy_opt_v4": b"<div>111</div><div>192.0.<option>2.8</option></div>",
    "brk_destroy_title_v4": b"<div>111</div><div>192.0.<title>x</title>2.8</div>",

    # C. Missing CommonMark Cond-1 / HTML5 hidden / block tags
    "cond1_style_v4": b"<style>111</style><b>192.0.</b>2.8",
    "cond1_script_v4": b"<script>111</script><b>192.0.</b>2.8",
    "cond1_textarea_v4": b"<textarea>111</textarea><b>192.0.</b>2.8",
    "cond1_style_user": b"<style>111</style>IBB<b>TEST</b>USER",
    "cond1_script_host": b"<script>111</script>IBB<b>TEST</b>LOGIN",
    "cond1_style_v6": b"<style>111</style>2001:db8:0:0:0:0:0:<b>7</b>",
    "html5_template_v4": b"<template>111</template><b>192.0.</b>2.8",
    "html5_noscript_v4": b"<noscript>111</noscript><b>192.0.</b>2.8",
    "html5_hgroup_v4": b"<hgroup>111</hgroup><b>192.0.</b>2.8",
    "html5_xmp_v4": b"<xmp>111</xmp><b>192.0.</b>2.8",
    "html5_listing_v4": b"<listing>111</listing><b>192.0.</b>2.8",
    "html5_select_v4": b"<select>111</select><b>192.0.</b>2.8",
    "html5_button_v4": b"<button>111</button><b>192.0.</b>2.8",
    "html5_img_sep_v4": b"<span>111</span><img src=\"x\"><b>192.0.</b>2.8",
    "html5_input_sep_v4": b"<span>111</span><input><b>192.0.</b>2.8",
    "html5_svg_v4": b"<svg>111</svg><b>192.0.</b>2.8",
    "html5_wbr_v4": b"<span>111</span><wbr><b>192.0.</b>2.8",

    # D. CTL whitespace deletion (\x0c FF, \x0b VT, \x85 NEL) gluing prefix to address/user/host
    "ctl_ff_tag_v4": b"111\x0c192.0.<b>2.8</b>",
    "ctl_ff_em_v4": b"111\x0c192.0.*2.8*",
    "ctl_ff_user": b"111\x0cIBB*TEST*USER",
    "ctl_ff_host": b"111\x0cIBB<b>TEST</b>LOGIN",
    "ctl_vt_em_v4": b"111\x0b192.0.*2.8*",
    "ctl_nel_em_v4": "111\u0085192.0.*2.8*".encode("utf-8"),
    "ctl_ff_in_tag": b"192.0.<b\x0cclass=\"x\">2.8</b>",
    "ansi_cuf_em_v4": b"111\x1b[1C192.0.*2.8*",
    "ansi_cud_tag_v4": b"111\x1b[1B192.0.<b>2.8</b>",

    # E. TAG / CMT / CommonMark 0.31.2 §6.6 Raw HTML gaps
    "cm_pi_v4": b"192.0.<?pi?>2.8",
    "cm_decl_v4": b"192.0.<!DOCTYPE x>2.8",
    "cm_decl_short_v4": b"192.0.<!A x>2.8",
    "cm_cdata_v4": b"192.0.<![CDATA[]]>2.8",
    "cm_pi_user": b"IBB<?pi?>TESTUSER",
    "cm_decl_host": b"IBB<!A x>TESTLOGIN",
    "cm_short_cmt1": b"111<!-->192.0.<b>2.8</b>",
    "cm_short_cmt2": b"111<!--->192.0.<b>2.8</b>",
    "html5_cmt_bang": b"111<!-- x --!>192.0.<b>2.8</b>",
    "html5_attr_nospace": b"192.0.<b class=\"x\"id=\"y\">2.8</b>",
    "html5_slash_attr_inline": b"192.0.<b/class=x>2.8</b>",
    "html5_slash_space_inline": b"192.0.<b/ >2.8</b>",
    "html5_td_slash_attr": b"111<td/class=x>192.0.<b>2.8</b></td>",
    "tag_quoted_gt": b"111<td title=\"a>b\">192.0.<b>2.8</b></td>",
    "tag_quoted_gt_inline": b"192.0.<b title=\"a>b\">2.8</b>",
    "tag_multiline_td": b"111<td\nclass=x>192.0.<b>2.8</b></td>",
    "tag_multiline_inline": b"192.0.<b\nclass=x>2.8</b>",
    "tag_unclosed_eof": b"111<br",
    "tag_attr_eq_space_unquoted": b"192.0.<b class = x>2.8</b>",
    "tag_attr_backtick_in_quoted": b"192.0.<b title=\"a`b\">2.8</b>",
    "tag_cmt_in_attr": b"<b title=\"<!--\">192.0.2.8",
    "tag_cmt_in_attr_clean": b"<b title=\"<!--\">ok</b>",

    # F. EMS + TAG / emphasis interaction bypasses
    "ems_tag_underscore_bypass_v4": b"<b>111</b>_<i>1</i><b>__92__</b>.0.2.8",
    "ems_tag_underscore_bypass_v4_sgl": b"<b>111</b>_<i>1</i><b>_92_</b>.0.2.8",
    "ems_tag_underscore_bypass_v6": b"<b>111</b>_<i>2001</i>:d**b**8:0:0:0:0:0:<b>__7__</b>",
    "ems_tag_underscore_user": b"<b>111</b>_<i>IBB</i><b>__TEST__</b>USER",
    "ems_tag_tilde_bypass": b"job~111~192.0.~~2.8~~",
    "ems_br_u1": b"111<br>192.0._2.8_",
    "ems_br_u2": b"111<br>192.0.__2.8__",
    "ems_br_s1": b"111<br>192.0.*2.8*",
    "ems_br_s2": b"111<br>192.0.**2.8**",
    "ems_br_t1": b"111<br>192.0.~2.8~",
    "ems_br_bt": b"111<br>192.0.`2.8`",
    "ems_a_u1": b"a_192.0._2.8_",
    "ems_td_u1": b"111<td>_192.0._2.8</td>",
    "ems_star_label_star_split": b"job*111*192.0.**2.8**",
    "ems_star_label_under_split": b"job*111*192.0._2.8_",
    "ems_gfm_pipe_table": b"| 111 | 192.0.<b>2.8</b> |",
    "ems_backslash": b"192\\.0\\.2\\.8",
    "ems_entity_dec": b"192&#46;0.2.8",
    "ems_entity_hex": b"&#x31;92.0.2.8",
    "ems_under_star_tilde_mix": b"job_111_192.0._**~2.8~**_",
    "ems_double_under_inner_label": b"job_111_192._0_.2.8",
    "ems_br_then_under_label_star": b"999<br>job_111_2001:d**b**8:0:0:0:0:0:_7_",
    "ems_code_span_with_tag": b"111<br>`192.0.`<b>2.8</b>",
}

probe_results = {}
for k, raw in probes.items():
    r = eval_line(raw)
    txt = raw.decode("utf-8", "surrogateescape")
    cm_html = None
    gfm_html = None
    if md_cm and "\x00" not in txt:
        try:
            cm_html = md_cm.render(txt).strip()
            gfm_html = md_gfm.render(txt).strip()
        except Exception:
            pass
    probe_results[k] = {
        "input": txt,
        "stopped": r["stopped"],
        "ip_hit": r["ip_hit"],
        "pat_hits": r["pat_hits"],
        "bad_lines": r["bad_lines"],
        "n_views": r["n_views"],
        "cm_html": cm_html,
        "gfm_html": gfm_html,
        "views": r["views"] if not r["stopped"] else [],
    }

# 5. Adversarial view count & timing benchmark (3 MB synthetic worst-case log)
worst_line = (
    "<div>a_1*2~3`4<!--c--><b>5</b></div> "
    "<p>b_6*7~8`9<!--d--><i>0</i></p> "
    "<tr><td>x_1_y*2*z~3~w`4`</td></tr>\n"
).encode("utf-8")
big_3mb = worst_line * (3 * 1024 * 1024 // len(worst_line))
t0 = time.perf_counter()
fb_big, bad_big = ns["forms"](big_3mb)
n_big_views = 0
for v in fb_big:
    n_big_views += 1
    _ = ns["ip_hits"](v, [])
t1 = time.perf_counter()
timing_3mb = {
    "bytes": len(big_3mb),
    "n_views": n_big_views,
    "bad": bad_big,
    "elapsed_s": round(t1 - t0, 3),
}

out = {
    "block_sha256": block_sha,
    "markdown_it_py": md_ver,
    "gr_replay": gr_replay,
    "brk_count": len(brk_names),
    "brk_names": brk_names,
    "brk_all_64_boundary_work": all(brk_boundary_works.values()),
    "brk_all_64_destroy_v4_when_inside_addr": all(not v for v in brk_destruction_v4.values()),
    "brk_all_64_destroy_v6_when_inside_addr": all(not v for v in brk_destruction_v6.values()),
    "missing_tags_bypass_count": sum(1 for v in missing_results.values() if not v["wrap_stopped"]),
    "missing_tags": missing_results,
    "probes": probe_results,
    "timing_3mb_worst_case": timing_3mb,
}

Path("/tmp/gs_probe_A/adversarial_views.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

print("=== GR REPLAY ===")
for k, v in gr_replay.items():
    print(f"  {k:20s} old_rc={v['old_gr_rc']} new_stopped={v['new_stopped']} line={v['log_line']!r}")

print("\n=== BYPASSES (stopped=False) IN PROBE BANK ===")
for k, v in probe_results.items():
    if not v["stopped"]:
        print(f"  [BYPASS] {k:34s} input={v['input']!r}")
        if v["cm_html"]:
            print(f"           CM : {v['cm_html']!r}")

print("\n=== STOPPED (stopped=True) IN PROBE BANK ===")
for k, v in probe_results.items():
    if v["stopped"]:
        print(f"  [STOP]   {k:34s} ip={v['ip_hit']} pat={v['pat_hits']} bad={v['bad_lines']}")

print("\n=== TIMING 3MB WORST-CASE ===")
print(json.dumps(timing_3mb, indent=2))
