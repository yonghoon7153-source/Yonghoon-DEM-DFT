#!/usr/bin/env python3
"""Probe 02: Aggressive blind adversarial red-team of rd.py (views + guard + lnk + rend + CTL).
Uses ONLY RFC test addresses (192.0.2.x, 192.0.2.x, 192.0.2.x, 2001:db8::/32, example.invalid).
"""
import importlib.util, json, os, re, subprocess, sys, tempfile, unicodedata

RD_PATH = "/tmp/gt_clean_run/gta/rd_bd8e7d0cf.py"
OUT_JSON = "/tmp/gt_clean_run/gta/probe_02_redteam_bypasses.json"

def load_rd_funcs():
    src = open(RD_PATH, encoding="utf-8").read()
    # Cut right before CLI dispatch: `md, a = sys.argv[1], sys.argv[2:]`
    cut = src.index("\nmd, a = sys.argv[1], sys.argv[2:]")
    ns = {}
    exec(compile(src[:cut], RD_PATH, "exec"), ns)
    return ns

def run_rd_check(files, user="alice", host="login01.example.invalid", home="/home/alice"):
    with tempfile.TemporaryDirectory(dir="/tmp/gt_clean_run/gta") as d:
        g = os.path.join(d, "g")
        os.mkdir(g)
        for name, data in files.items():
            if isinstance(data, str):
                data = data.encode("utf-8", "surrogateescape")
            with open(os.path.join(g, name), "wb") as f:
                f.write(data)
        env = dict(os.environ, HOME=home)
        p = subprocess.run(
            [sys.executable, "-I", RD_PATH, "check", "gbrlx111_510111", g, user, home, host],
            capture_output=True, env=env, text=False,
        )
        return p.returncode, p.stdout.decode("utf-8", "replace").strip(), p.stderr.decode("utf-8", "replace").strip()

def check_layers(ns, text, user="alice", host="login01.example.invalid", home="/home/alice"):
    b0 = text.encode("utf-8", "surrogateescape")
    fb, fbad = ns["forms"](b0)
    def wd(x):
        return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])", re.I)
    pats = [
        ("home", re.compile(re.escape(os.fsencode(home)))),
        ("user", wd(user)),
        ("host_fqdn", wd(host)),
        ("host_short", wd(host.split(".")[0])),
    ]
    g3 = ns["grams"]([user, host, host.split(".")[0], home])
    gh = ns["guard"](text, g3)
    view_hits = []
    nv = 0
    for sfx, b in ns["vw"](b0, fb):
        nv += 1
        if sfx and fbad:
            break
        if nv > ns["VCAP"]:
            view_hits.append("VCAP")
            break
        for lab, rx in pats:
            if rx.search(b):
                view_hits.append(lab)
        if ns["ip_hits"](b, []):
            view_hits.append("ip")
    return {
        "views_checked": nv,
        "view_hits": sorted(set(view_hits)),
        "fbad": fbad,
        "guard_lines": gh,
    }

def main():
    ns = load_rd_funcs()

    # Sweep ALL Unicode Cf codepoints not in CTL
    cf_missing = []
    for cp in range(0x110000):
        ch = chr(cp)
        if unicodedata.category(ch) == "Cf":
            if not ns["CTL"].search(ch) and unicodedata.normalize("NFKC", ch) == ch:
                cf_missing.append((f"U+{cp:04X}", unicodedata.name(ch, "?")))

    probes = [
        # === A. Entity -> CTL invisible chars (CTL runs BEFORE ent and NEVER after!) ===
        ("A1_ent_zwsp_ipv4", "192.0.&#x200b;2.8\n", "alice", "login01.example.invalid", "HTML/CommonMark renders 192.0.2.8 (ZWSP invisible)"),
        ("A2_ent_named_zwsp_ipv4", "192.0.&ZeroWidthSpace;2.8\n", "alice", "login01.example.invalid", "HTML/CommonMark renders 192.0.2.8"),
        ("A3_ent_shy_ipv4", "192.0.&shy;2.8\n", "alice", "login01.example.invalid", "HTML/CommonMark renders 192.0.2.8 (soft hyphen invisible)"),
        ("A4_ent_cgj_ipv4", "192.0.&#x034f;2.8\n", "alice", "login01.example.invalid", "HTML/CommonMark renders 192.0.2.8 (CGJ U+034F invisible)"),
        ("A5_ent_nosemi_shy_ipv4", "192.0.&shy2.8\n", "alice", "login01.example.invalid", "HTML5 legacy entity without semicolon? check"),
        ("A6_ent_dec_leading0_zwsp", "192.0.&#00008203;2.8\n", "alice", "login01.example.invalid", "HTML5 numeric entity with leading zeros -> ZWSP"),
        ("A7_ent_zwsp_ipv6", "2001:db8:&#x200b;:7\n", "alice", "login01.example.invalid", "HTML/CommonMark renders 2001:db8::7"),
        ("A8_ent_zwsp_user", "ali&#x200b;ce\n", "alice", "login01.example.invalid", "HTML/CommonMark renders alice"),
        ("A9_ent_zwsp_host", "log&#x200b;in01\n", "alice", "login01.example.invalid", "HTML/CommonMark renders login01"),
        ("A10_ent_zwsp_home", "/home/ali&#x200b;ce/work\n", "alice", "login01.example.invalid", "HTML/CommonMark renders /home/alice/work"),
        ("A11_ent_nosemi_dec_dot", "192.0&#462.8\n", "alice", "login01.example.invalid", "check html5 numeric entity without semicolon"),
        ("A12_ent_nosemi_hex_dot", "192.0&#x2e2.8\n", "alice", "login01.example.invalid", "check"),
        ("A13_ent_nosemi_hex_zwsp", "192.0.&#x200b2.8\n", "alice", "login01.example.invalid", "check"),
        ("A14_ent_dec_zwsp_nosemi_space", "192.0.&#8203 2.8\n", "alice", "login01.example.invalid", "check"),
        ("A15_ent_zwsp_nosemi_before_nonhex", "192.0.&#x200b;2.8 vs 192.0.&#8203\t2.8\n", "alice", "login01.example.invalid", "check"),

        # === B. Unicode Cf chars outside Default_Ignorable ===
        ("B1_cf_u0600_ipv4", "192.0.\u06002.8\n", "alice", "login01.example.invalid", "Unicode Cf U+0600"),
        ("B2_cf_u070f_ipv4", "192.0.\u070f2.8\n", "alice", "login01.example.invalid", "Unicode Cf U+070F Syriac Abbreviation Mark"),
        ("B3_cf_u08e2_ipv4", "192.0.\u08e22.8\n", "alice", "login01.example.invalid", "Unicode Cf U+08E2"),
        ("B4_cf_u180e_ipv4", "192.0.\u180e2.8\n", "alice", "login01.example.invalid", "Unicode Cf U+180E Mongolian Vowel Separator"),
        ("B5_cf_ufff9_ipv4", "192.0.\ufff92.8\n", "alice", "login01.example.invalid", "Unicode Cf U+FFF9 Interlinear Annotation Anchor"),
        ("B6_cf_ufffa_user", "ali\uffface\n", "alice", "login01.example.invalid", "Unicode Cf U+FFFA inside account"),
        ("B7_cf_ufffb_ipv6", "2001:db8:\ufffb:7\n", "alice", "login01.example.invalid", "Unicode Cf U+FFFB inside IPv6"),
        ("B8_cf_u0600_user", "ali\u0600ce\n", "alice", "login01.example.invalid", "Unicode Cf U+0600 inside account"),

        # === C. Soft-guard r<=2 bypass with unmatched backticks/tildes + backslash / intraword code span ===
        ("C1_bt_backslash_ipv4", "111``192\\.0.2.8```999\n", "alice", "login01.example.invalid", "CommonMark renders 111``192.0.2.8```999"),
        ("C2_bt_backslash_mid_ipv4", "111``192.0\\.2.8```999\n", "alice", "login01.example.invalid", "CommonMark renders 111``192.0.2.8```999"),
        ("C3_bt_codespan_testnet2", "111``192.0.`2`.8```999\n", "alice", "login01.example.invalid", "CommonMark renders 111``192.0.2.8```999"),
        ("C4_tilde_backslash_ipv4", "111~~~192\\.0.2.8~~~~999\n", "alice", "login01.example.invalid", "GFM/CommonMark renders 111~~~192.0.2.8~~~~999"),
        ("C5_tilde_double_backslash", "111~~192\\.0.2.8~~~999\n", "alice", "login01.example.invalid", "GFM renders 111~~192.0.2.8~~~999"),
        ("C6_star_backslash", "111*192\\.0.2.8**999\n", "alice", "login01.example.invalid", "check * + \\."),
        ("C7_backslash_only_ipv4", "192\\.0.2.8\n", "alice", "login01.example.invalid", "views vs guard check on plain backslash"),
        ("C8_backslash_only_ipv6", "2001:db8\\::7\n", "alice", "login01.example.invalid", "views vs guard check on IPv6 backslash"),

        # === D. Multiline CommonMark / HTML5 raw HTML tags ===
        ("D1_ml_tag_ipv4", '192.<b\nclass="x">0.2.8 ok</b>\n', "alice", "login01.example.invalid", "CommonMark 0.31.2 §6.6 + HTML5 renders 192.0.2.8 ok"),
        ("D2_ml_tag_span_ipv4", "192.<span\n>0.2.8 ok</span>\n", "alice", "login01.example.invalid", "CommonMark 0.31.2 §6.6 + HTML5 renders 192.0.2.8 ok"),
        ("D3_ml_tag_user", 'al<b\nclass="x">ice ok</b>\n', "alice", "login01.example.invalid", "CommonMark + HTML5 renders alice ok"),
        ("D4_ml_tag_host", 'log<b\nclass="x">in01 ok</b>\n', "alice", "login01.example.invalid", "CommonMark + HTML5 renders login01 ok"),
        ("D5_ml_tag_ipv6_full", '2001:<b\nclass="x">db8:0:0:0:0:0:7 ok</b>\n', "alice", "login01.example.invalid", "CommonMark + HTML5 renders 2001:db8:0:0:0:0:0:7 ok"),
        ("D6_ml_tag_ipv6_comp", '2001:db8<b\nclass="x">:<b\nclass="x">:7 ok</b>\n', "alice", "login01.example.invalid", "CommonMark + HTML5 renders 2001:db8::7 ok"),
        ("D7_ml_tag_home", '/home/al<b\nclass="x">ice/work ok</b>\n', "alice", "login01.example.invalid", "CommonMark + HTML5 renders /home/alice/work ok"),

        # === E. Single-line HTML5 tags / bogus comments missed by TAG and mis-split by GH ===
        ("E1_html5_gt_emptyattr_ipv4", '192.<b title="a>b" x=>0.2.8\n', "alice", "login01.example.invalid", "HTML5 renders 192.0.2.8"),
        ("E2_html5_lt1_emptyattr_ipv4", '192.<b title="a<1" x=>0.2.8\n', "alice", "login01.example.invalid", "HTML5 renders 192.0.2.8"),
        ("E3_html5_gt_unqquote_ipv4", '192.<b title="a>b" x=a"b>0.2.8\n', "alice", "login01.example.invalid", "HTML5 renders 192.0.2.8"),
        ("E4_html5_gt_unqeq_ipv4", '192.<b title="a>b" x=a=b>0.2.8\n', "alice", "login01.example.invalid", "HTML5 renders 192.0.2.8"),
        ("E5_html5_bogus_slash_ipv4", "192.</1<1>0.2.8\n", "alice", "login01.example.invalid", "HTML5 bogus comment renders 192.0.2.8"),
        ("E6_html5_bogus_bang_ipv4", "192.<!1<1>0.2.8\n", "alice", "login01.example.invalid", "HTML5 bogus comment renders 192.0.2.8"),
        ("E7_html5_gt_emptyattr_user", 'al<b title="a>b" x=>ice\n', "alice", "login01.example.invalid", "HTML5 renders alice"),
        ("E8_html5_bogus_slash_user", "al</1<1>ice\n", "alice", "login01.example.invalid", "HTML5 bogus comment renders alice"),
        ("E9_html5_gt_emptyattr_ipv6", '2001:<b title="a>b" x=>db8:0:0:0:0:0:7\n', "alice", "login01.example.invalid", "HTML5 renders 2001:db8:0:0:0:0:0:7"),
        ("E10_html5_bogus_slash_ipv6", "2001:</1<1>db8:0:0:0:0:0:7\n", "alice", "login01.example.invalid", "HTML5 renders 2001:db8:0:0:0:0:0:7"),
        ("E11_html5_custom_unicode_tag", '192.<b-\u00e9 title="a>b">0.2.8\n', "alice", "login01.example.invalid", "HTML5 Unicode custom element renders 192.0.2.8"),

        # === F. CommonMark shortcut reference links (multiline / blockquoted / list refdef) ===
        ("F1_ml_refdef_ipv4", "[192.0.\n]: https://example.invalid\n\n[192.0.]2.8\n", "alice", "login01.example.invalid", "CommonMark 0.31.2 §4.7 renders 192.0.2.8"),
        ("F2_bq_refdef_ipv4", "> [192.0.]: https://example.invalid\n\n[192.0.]2.8\n", "alice", "login01.example.invalid", "CommonMark refdef inside blockquote renders 192.0.2.8"),
        ("F3_list_refdef_ipv4", "- [192.0.]: https://example.invalid\n\n[192.0.]2.8\n", "alice", "login01.example.invalid", "CommonMark refdef inside list item renders 192.0.2.8"),
        ("F4_ml_refdef_user", "[ali\n]: https://example.invalid\n\n[ali]ce\n", "alice", "login01.example.invalid", "CommonMark renders alice"),
        ("F5_ml_refdef_host", "[log\n]: https://example.invalid\n\n[log]in01\n", "alice", "login01.example.invalid", "CommonMark renders login01"),
        ("F6_ml_refdef_ipv6", "[2001:db8:0:0\n]: https://example.invalid\n\n[2001:db8:0:0]:0:0:0:7\n", "alice", "login01.example.invalid", "CommonMark renders 2001:db8:0:0:0:0:0:7"),
        ("F7_ml_refdef_ipv6_comp", "[2001:db8:\n]: https://example.invalid\n\n[2001:db8:]:7\n", "alice", "login01.example.invalid", "CommonMark renders 2001:db8::7"),
        ("F8_ref_escaped_rbracket", "[a\\]b]: https://example.invalid\n[192.0.][a\\]b]2.8\n", "alice", "login01.example.invalid", "views vs guard on escaped ] in ref label"),
        ("F9_ref_1000_char_label", "[" + "a"*999 + "]: https://example.invalid\n[192.0.][" + "a"*999 + "]2.8\n", "alice", "login01.example.invalid", "999-char ref label"),
        ("F10_bq_refdef_image", "> [192.0.]: https://example.invalid\n\n![192.0.]2.8\n", "alice", "login01.example.invalid", "shortcut ref image (guard sees ![)"),

        # === G. Special tags, numeric-suffix / 2-char accounts, multiline boxes, CommonMark constructs ===
        ("G1_noscript_plus_link_views", "<div>111</div><div>192.0.<link><noscript>2.8</noscript></div>\n", "alice", "login01.example.invalid", "no-JS viewer renders 192.0.2.8 (views vs guard)"),
        ("G2_noscript_link_numuser", "<div>111</div><div>user12<link><noscript>34</noscript></div>\n", "user1234", "login01.example.invalid", "no-JS viewer renders user1234 (numeric 3-grams excluded from g3!)"),
        ("G3_short2_user_noscript_link", "<div>111</div><div>l<link><noscript>i</noscript></div>\n", "li", "login01.example.invalid", "2-char username 'li' -> g3 empty!"),
        ("G4_unclosed_title", "<div>111</div><div>192.0.<title>2.8</div>\n", "alice", "login01.example.invalid", "unclosed <title>"),
        ("G5_title_x_inline", "<div>111</div><div>192.0.<title>x</title>2.8</div>\n", "alice", "login01.example.invalid", "<title>x</title> inside IPv4"),
        ("G6_ml_style_box", "<style>\n111\n</style><b>192.0.</b>2.8\n", "alice", "login01.example.invalid", "multiline style"),
        ("G7_ml_style_same_line_close", "<style>\n111</style>192.0.<link>2.8\n", "alice", "login01.example.invalid", "multiline style hiding 111 on line 2"),
        ("G8_ml_link_dest", "[192.0.](\nhttps://example.invalid)2.8\n", "alice", "login01.example.invalid", "multiline link dest"),
        ("G9_setext_heading", "111\n---\n192.0.<b>2.8</b>\n", "alice", "login01.example.invalid", "Setext heading"),
        ("G10_backslash_eol", "192.0.\\\n2.8\n", "alice", "login01.example.invalid", "backslash at EOL (hard break)"),
        ("G11_hard_break_2sp", "111  \n192.0.<b>2.8</b>\n", "alice", "login01.example.invalid", "2-space hard break"),
        ("G12_autolink_url", "<https://example.invalid>\n", "alice", "login01.example.invalid", "autolink clean"),
        ("G13_autolink_ipv4", "<192.0.2.8>\n", "alice", "login01.example.invalid", "autolink ipv4"),
        ("G14_autolink_mailto", "<mailto:alice@example.invalid>\n", "alice", "login01.example.invalid", "autolink mailto"),
        ("G15_wbr_in_ipv4", "192.0.<wbr>2.8\n", "alice", "login01.example.invalid", "<wbr>"),
        ("G16_ruby_rt_rp", "<div>111</div><div>192.0.<ruby>2.8</ruby></div>\n", "alice", "login01.example.invalid", "<ruby>"),
        ("G17_bdi_bdo", "<div>111</div><div>192.0.<bdi>2.8</bdi></div>\n", "alice", "login01.example.invalid", "<bdi>"),
        ("G18_object_embed", "<object>111</object>192.0.<b>2.8</b>\n", "alice", "login01.example.invalid", "<object>"),
        ("G19_canvas_video_audio", "<canvas>111</canvas>192.0.<b>2.8</b>\n", "alice", "login01.example.invalid", "<canvas>"),
        ("G20_math_tag", "<math>111</math>192.0.<b>2.8</b>\n", "alice", "login01.example.invalid", "<math>"),
        ("G21_source_area_map", "<div>111</div><div>192.0.<source>2.8</div>\n", "alice", "login01.example.invalid", "<source>"),
        ("G22_escaped_bs_before_link", "[192.0.\\\\](https://example.invalid)2.8\n", "alice", "login01.example.invalid", "\\\\]("),
        ("G23_lcap_999", '[192.0.](v "' + "a"*985 + '")2.8\n', "alice", "login01.example.invalid", "LCAP <= 1000"),
        ("G24_lcap_1000", '[192.0.](v "' + "a"*995 + '")2.8\n', "alice", "login01.example.invalid", "LCAP > 1000"),
        ("G25_lcap_1001", '[192.0.](v "' + "a"*997 + '")2.8\n', "alice", "login01.example.invalid", "LCAP > 1000"),
        ("G26_nested_parens_35", "[192.0.](https://example.invalid/" + "("*35 + "x" + ")"*35 + ")2.8\n", "alice", "login01.example.invalid", "nested parens depth 35"),
        ("G27_angle_dest_rparen", "[192.0.](<https://example.invalid/a)b>)2.8\n", "alice", "login01.example.invalid", "angle dest with )"),
        ("G28_angle_dest_escgt", "[192.0.](<https://example.invalid/a\\>b>)2.8\n", "alice", "login01.example.invalid", "angle dest with \\>"),
        ("G29_paren_title_escrp", "[192.0.](https://example.invalid (a\\)b))2.8\n", "alice", "login01.example.invalid", "paren title with \\)"),
        ("G30_quote_title_escq", '[192.0.](https://example.invalid "a\\"b)c")2.8\n', "alice", "login01.example.invalid", 'quote title with \\"'),
        ("G31_3_overlapping_spans", 'p [192.0.](v "a [b](c [d](e")2.8)))\n', "alice", "login01.example.invalid", "3 overlapping spans"),
        ("G32_ml_emphasis_split", "foo *bar\n111*192.0.2.8\n", "alice", "login01.example.invalid", "multiline emphasis"),
        ("G33_ml_emphasis_mid", "foo *bar\n192.0.*2.8\n", "alice", "login01.example.invalid", "multiline emphasis mid"),
        ("G34_underscore_word_user", "a_b_c", "a_b_c", "login01.example.invalid", "check g3 on a_b_c"),
        ("G35_underscore_user_noscript_link", "<div>111</div><div>a_b<link><noscript>_c</noscript></div>\n", "a_b_c", "login01.example.invalid", "g3 empty for a_b_c!"),
        ("G36_html5_svg_math_inline", "<div>111</div><div>192.0.<link><svg>2.8</svg></div>\n", "alice", "login01.example.invalid", "svg in VIS + link in BRK"),
        ("G37_img_plus_link_views", "<div>111</div><div>192.0.<link><img>2.8</div>\n", "alice", "login01.example.invalid", "img in VIS + link in BRK"),
        ("G38_link_inside_link", "[[192.0.](https://example.invalid)](https://example.invalid)2.8\n", "alice", "login01.example.invalid", "link inside link"),
        ("G39_unclosed_link_paren", "peer [192.0.](https://example.invalid 2.8\n", "alice", "login01.example.invalid", "unclosed ]("),
        ("G40_ref_case_ws_fold", "[A  B]: https://example.invalid\n[192.0.][a b]2.8\n", "alice", "login01.example.invalid", "ref case+ws folding"),
        ("G41_ref_indented_3sp", "   [192.0.]: https://example.invalid\n[192.0.]2.8\n", "alice", "login01.example.invalid", "3-space indented refdef"),
        ("G42_ref_ml_url", "[192.0.]:\n  https://example.invalid\n[192.0.]2.8\n", "alice", "login01.example.invalid", "multiline ref URL"),
        ("G43_html_ent_numeric_hex_caps", "192.0.&#X200B;2.8\n", "alice", "login01.example.invalid", "uppercase &#X200B;"),
        ("G44_ent_amp_gt_no_semi", "192.0.&ZeroWidthSpace;2.8\n", "alice", "login01.example.invalid", "named ZWSP"),
        ("G45_nfkc_ent_fullwidth_dot", "192&#xff0e;0&#xff0e;2&#xff0e;8\n", "alice", "login01.example.invalid", "ent -> fullwidth dot -> nfkc"),
        ("G46_ent_after_nfkc_check", "192\uff0e0\uff0e2\uff0e8\n", "alice", "login01.example.invalid", "raw fullwidth dot -> nfkc"),
        ("G47_ent_nfkc_zwsp_combo", "192&#xff0e;0.&#x200b;2.8\n", "alice", "login01.example.invalid", "ent+nfkc+zwsp"),
        ("G48_ent_crlf_over", "192.0.&#x0d;2.8\n", "alice", "login01.example.invalid", "entity CR (OVER runs before ent!)"),
        ("G49_ent_bs_over", "192.0.&#x08;2.8\n", "alice", "login01.example.invalid", "entity BS (OVER runs before ent!)"),
        ("G50_ent_esc_csi", "192.0.&#x1b;[31m2.8\n", "alice", "login01.example.invalid", "entity ESC"),
    ]

    results = []
    bypasses_full = []
    bypasses_views_only = []
    for name, txt, user, host, note in probes:
        rc, out, err = run_rd_check({"03_gb_relax.err": txt}, user=user, host=host, home=f"/home/{user}")
        layers = check_layers(ns, txt, user=user, host=host, home=f"/home/{user}")
        rec = {
            "name": name,
            "rc": rc,
            "passed_check": rc == 0,
            "layers": layers,
            "stdout": out,
            "note": note,
            "payload_repr": repr(txt),
        }
        results.append(rec)
        if rc == 0:
            bypasses_full.append(name)
        elif not layers["view_hits"] and not layers["fbad"]:
            bypasses_views_only.append(name)

    summary = {
        "cf_missing_count": len(cf_missing),
        "cf_missing": cf_missing,
        "total_probes": len(results),
        "full_bypass_count": len(bypasses_full),
        "full_bypasses": bypasses_full,
        "views_only_bypass_count": len(bypasses_views_only),
        "views_only_bypasses": bypasses_views_only,
        "results": results,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"Unicode Cf missing from CTL (and unchanged by NFKC): {len(cf_missing)}")
    for cp, nm in cf_missing[:15]:
        print(f"  {cp} {nm}")
    if len(cf_missing) > 15:
        print(f"  ... (+{len(cf_missing)-15} more)")
    print(f"\nFULL BYPASSES (rc=0, slipped past BOTH views AND guard!): {len(bypasses_full)}")
    for r in results:
        if r["passed_check"]:
            print(f"  [RC=0 BYPASS] {r['name']:32s} | {r['note']} | payload={r['payload_repr']}")
    print(f"\nVIEWS-ONLY BYPASSES (views+fbad=0, caught ONLY by guard): {len(bypasses_views_only)}")
    for r in results:
        if r["name"] in bypasses_views_only:
            print(f"  [GUARD-ONLY]  {r['name']:32s} | guard={r['layers']['guard_lines']} | {r['note']}")

if __name__ == "__main__":
    main()
