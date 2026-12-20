import json, os, re, subprocess, tempfile, time

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
md = open(DOC, encoding="utf-8").read()
idx = md.find("## 4. ")
f4 = re.search(r"```bash\n(.*?)\n```", md[idx:], re.S).group(1)
rx_m = re.search(r"^RX='(.*?)'\nSJ=", f4, re.S | re.M)
assert rx_m, "RX not found"
RX_CODE = rx_m.group(1)

ns = {}
exec(RX_CODE.split("\ntry:\n    sys.exit")[0], ns)

def run_rx_scan(content, filename="run.log"):
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, filename)
        with open(p, "wb") as fh:
            fh.write(content.encode("utf-8") if isinstance(content, str) else content)
        t0 = time.perf_counter()
        proc = subprocess.run(
            ["/tmp/venv_agy_theta/bin/python", "-I", "-c", RX_CODE,
             "scan", "/home/alice", "/home/alice", "/home/alice",
             "alice alice", "box.example.invalid box box",
             "192.0.2.10 2001:db8::10", p],
            capture_output=True, text=True, timeout=30
        )
        dt = (time.perf_counter() - t0) * 1000.0
        return {"rc": proc.returncode, "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip(), "ms": round(dt, 2)}

cases = [
    # --- Category A: Per-line trigger bypasses ---
    ("A01_ansi_between_bracket_paren", "peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8\n"),
    ("A02_zwsp_between_bracket_paren", "peer [192.0.]\u200b(https://example.invalid/v(1))2.8\n"),
    ("A03_cgj_between_bracket_paren", "peer [192.0.]\u034f(https://example.invalid/v(1))2.8\n"),
    ("A04_bold_between_bracket_paren", "peer [192.0.]**(https://example.invalid/v(1))**2.8\n"),
    ("A05_dunder_between_bracket_paren", "peer [192.0.]__(https://example.invalid/v(1))__2.8\n"),
    ("A06_backtick_between_bracket_paren", "peer [192.0.]`(https://example.invalid/v(1))`2.8\n"),
    ("A07_cr_between_bracket_paren", "peer [192.0.]\r(https://example.invalid/v(1))2.8\n"),
    ("A08_fullwidth_bracket_paren", "peer [192.0.\uff3d\uff08https://example.invalid/v(1)\uff092.8\n"),
    ("A09_fullwidth_br_tag", "111\uff1cbr\uff1e192.0.**2.8**\n"),
    ("A10_entity_br_tag", "111&lt;br&gt;192.0.**2.8**\n"),
    ("A11_fullwidth_tilde", "peer 192.0.\uff5e2.8\uff5e\n"),
    ("A12_entity_tilde", "peer 192.0.&#126;2.8&#126;\n"),
    ("A13_entity_ipv4_no_triggers", "peer 192&#46;0.2.8\n"),
    ("A14_entity_br_dec_tag", "111&#60;br&#62;192.0.**2.8**\n"),
    ("A15_tilde_home_same_line_leak", "~/work/foo 192.0.~2.8~\n"),
    ("A16_tilde_slash_leak_1", "peer 192.0.~/2.8~\n"),
    ("A17_tilde_slash_leak_2", "peer ~192.0.2.8/\n"),
    ("A18_tilde_slash_leak_3", "peer 192.0.~2.8~/\n"),
    ("A19_tilde_slash_clean_home", "~/work/foo/bar\n"),
    ("A20_tilde_slash_user_name", "peer ~alice/\n"),
    ("A21_tilde_slash_split_user", "peer al~/ice~\n"),

    # --- Category B: lnk / cm CommonMark 0.31.2 attacks ---
    ("B01_gr_balanced_paren", "peer [192.0.](https://example.invalid/v(1))2.8\n"),
    ("B02_overlap_title_eats_ip_dquote", 'peer [192.0.](https://example.invalid "a [b]((c")2.8))\n'),
    ("B03_overlap_title_eats_ip_squote", "peer [192.0.](https://example.invalid 'a [b]((c')2.8))\n"),
    ("B04_overlap_title_eats_ip_angle", 'peer [192.0.](https://example.invalid "a [b](<c")2.8>))\n'),
    ("B05_nested_brackets_no_parens", "peer [a [b] 192.0.](https://example.invalid)2.8\n"),
    ("B06_nested_brackets_with_parens", "peer [a [b] 192.0.](https://example.invalid/v(1))2.8\n"),
    ("B07_escaped_brackets_in_text", r"peer [\[x\] 192.0.](https://example.invalid/v(1))2.8" + "\n"),
    ("B08_codespan_bracket_in_text", "peer [`]` 192.0.](https://example.invalid)2.8\n"),
    ("B09_title_over_2000_with_rparen", 'peer [192.0.](https://example.invalid "' + "a"*2005 + ')b")2.8\n'),
    ("B10_title_over_2000_balanced", 'peer [192.0.](https://example.invalid "' + "a"*2005 + '")2.8\n'),
    ("B11_escaped_rparen_dest", r"peer [192.0.](https://example.invalid/a\)b)2.8" + "\n"),
    ("B12_escaped_lparen_dest", r"peer [192.0.](https://example.invalid/a\(b)2.8" + "\n"),
    ("B13_escaped_bslash_dest", r"peer [192.0.](https://example.invalid/a\\)2.8" + "\n"),
    ("B14_angle_dest_rparen", "peer [192.0.](<https://example.invalid/a)b>)2.8\n"),
    ("B15_angle_dest_lparen", "peer [192.0.](<https://example.invalid/a(b>)2.8\n"),
    ("B16_angle_dest_esc_gt", r"peer [192.0.](<https://example.invalid/a\>b>)2.8" + "\n"),
    ("B17_angle_dest_space", "peer [192.0.](<https://example.invalid/a b>)2.8\n"),
    ("B18_angle_dest_empty_title", 'peer [192.0.](<> "a)b")2.8\n'),
    ("B19_title_dquote_rparen", 'peer [192.0.](https://example.invalid "a)b")2.8\n'),
    ("B20_title_dquote_lparen", 'peer [192.0.](https://example.invalid "a(b")2.8\n'),
    ("B21_title_squote_rparen", "peer [192.0.](https://example.invalid 'a)b')2.8\n"),
    ("B22_title_paren_esc_rparen", r"peer [192.0.](https://example.invalid (a\)b))2.8" + "\n"),
    ("B23_title_dquote_esc_quote_rparen", r'peer [192.0.](https://example.invalid "a\"b)c")2.8' + "\n"),
    ("B24_whitespace_dest_title", 'peer [192.0.]( https://example.invalid "t" )2.8\n'),
    ("B25_ref_link_full", "peer [192.0.][r]2.8\n\n[r]: https://example.invalid\n"),
    ("B26_ref_link_shortcut", "peer [192.0.]2.8\n\n[192.0.]: https://example.invalid\n"),
    ("B27_ref_link_nested_brackets", "peer [a [b] 192.0.][r]2.8\n\n[r]: https://example.invalid\n"),
    ("B28_image_link_parens", "peer ![192.0.](https://example.invalid/x(1).png)2.8\n"),
    ("B29_nested_links", "peer [[192.0.](https://example.invalid)2.8](https://example.invalid)\n"),
    ("B30_link_in_middle", "peer 192.0.[2.](https://example.invalid/v(1))8\n"),
    ("B31_nested_img_in_link", "peer [192.0.![2.](https://example.invalid/a(1))](https://example.invalid/b(1))8\n"),
    ("B32_clean_code_arr_call", "x = arr[0](bar)\n"),
    ("B33_clean_code_unclosed", "x = arr[i](y\n"),
    ("B34_clean_code_multiline_call", "x = arr[i](\n  y)\n"),
    ("B35_angle_dest_esc_bslash_gt", r"peer [192.0.](<https://example.invalid/a\\>)2.8" + "\n"),
    ("B36_title_newline_single", 'peer [192.0.](https://example.invalid "a\nb)c")2.8\n'),
    ("B37_title_with_inner_fake_link_dest_eat", 'peer [192.0.](https://example.invalid "a [b](x) c")2.8\n'),
    ("B38_overlap_title_eats_ipv6", 'peer [2001:db8:](https://example.invalid "a [b]((c"):77))\n'),
    ("B39_overlap_title_eats_user", 'peer [ali](https://example.invalid "a [b]((c")ce))\n'),
    ("B40_overlap_title_eats_host", 'peer [bo](https://example.invalid "a [b]((c")x))\n'),
    ("B41_overlap_title_plain_dest_lparen", 'peer [192.0.](https://example.invalid "a [b](c(d")2.8))\n'),

    # --- Category C: BRK / HTML / Multiline / Entities / Filenames ---
    ("C01_gr_br_bold", "111<br><b>192.0.</b>2.8\n"),
    ("C02_td_title_gt", '111<td title="a>b">192.0.<b>2.8</b>\n'),
    ("C03_short_comment_1", "peer 192.0.<!-->2.8\n"),
    ("C04_short_comment_2", "peer 192.0.<!--->2.8\n"),
    ("C05_bang_comment", "peer 192.0.<!--x--!>2.8\n"),
    ("C06_pi_html", "peer 192.0.<?x?>2.8\n"),
    ("C07_decl_html", "peer 192.0.<!DOCTYPE x>2.8\n"),
    ("C08_cdata_html", "peer 192.0.<![CDATA[2.8]]>\n"),
    ("C09_hgroup_block", "111<hgroup><b>192.0.</b>2.8</hgroup>\n"),
    ("C10_textarea_elem", "111<textarea></textarea><b>192.0.</b>2.8\n"),
    ("C11_script_elem", "111<script></script><b>192.0.</b>2.8\n"),
    ("C12_style_elem", "111<style></style><b>192.0.</b>2.8\n"),
    ("C13_svg_elem", "111<svg></svg><b>192.0.</b>2.8\n"),
    ("C14_button_elem", "111<button></button><b>192.0.</b>2.8\n"),
    ("C15_listing_elem", "111<listing><b>192.0.</b>2.8</listing>\n"),
    ("C16_multiline_inline_after_br", "111<br>192.0.<b\nclass=x>2.8</b>\n"),
    ("C17_multiline_td_tag", "111<td\nclass=x>192.0.<b>2.8</b>\n"),
    ("C18_multiline_link_dest", "peer [192.0.](\nhttps://example.invalid/v(1))2.8\n"),
    ("C19_multiline_link_dest_simple", "peer [192.0.](\nhttps://example.invalid)2.8\n"),
    ("C20_multiline_single_tilde", "peer 192.0.~2\n.8~\n"),
    ("C21_multiline_link_with_title_nl", 'peer [192.0.](https://example.invalid\n"t")2.8\n'),
    ("C22_raw_br_inline_tag_unquoted_quote", 'peer 192.0.<b title=a"b>2.8</b>\n'),
    ("C23_br_prefix_tag_then_ipv6", "111<br><b>2001:db8:</b>:77\n"),
    ("C24_div_prefix_user", "foo<div><b>ali</b>ce</div>\n"),
    ("C25_512_view_cap_clean_line", "<div><b>*a* _b_ ~c~ `d` [e](https://example.invalid) <!--f--> \x1b[31mg\x1b[0m &#65; __h__ ~~i~~</div>\n"),
]

results = []
for name, text in cases:
    r = run_rx_scan(text)
    results.append({"name": name, "input": text, **r})

# Filename cases (valid POSIX filenames without '/')
fn_cases = [
    ("F01_fn_br_ip", "ok\n", "111<br><b>192.0.<b>2.8.log"),
    ("F02_fn_link_paren", "ok\n", "peer_[192.0.](http:example.invalid_v(1))2.8.log"),
    ("F03_fn_single_tilde", "ok\n", "192.0.~2.8~.log"),
    ("F04_fn_overlap_link", "ok\n", 'p_[192.0.](u "a [b]((c")2.8)).log'),
]
for name, text, fn in fn_cases:
    r = run_rx_scan(text, filename=fn)
    results.append({"name": name, "filename": fn, **r})

# Timing / ReDoS adversarial probes
redos_cases = [
    ("T01_open_200_x", "[a]("*200 + "x"),
    ("T02_open_x_200", "[a](x"*200),
    ("T03_open_ll_200", "[a](("*200),
    ("T04_deep_500", "[a](" + "("*500 + ")"*500),
    ("T05_nested_brackets_500", "["*500 + "]("*500 + ")"*500),
    ("T06_open_2000_x", "[a]("*2000 + "x"),
    ("T07_open_500_title_chain", '[a](x "'*500 + '")'*500),
    ("T08_many_valid_links_300", "[a](https://example.invalid) "*300),
    ("T09_many_nested_300_links", "[a](x "*300 + ")"*300),
    ("T10_long_unclosed_title_100k", '[a](x "' + "a"*100000),
    ("T11_repeated_open_long_dest", "[a](" * 500 + "x" * 20000),
    ("T12_repeated_open_5000_long", "[a]( " * 5000 + "x"),
]
timings = []
for name, s in redos_cases:
    t0 = time.perf_counter()
    sp, odd = ns["links"](s)
    t1 = time.perf_counter()
    out_s = ns["lnk"](s)
    t2 = time.perf_counter()
    timings.append({
        "name": name, "len": len(s), "spans": len(sp), "odd": odd,
        "links_ms": round((t1 - t0) * 1000, 2),
        "lnk_ms": round((t2 - t1) * 1000, 2),
    })

scan_timings = []
for name, s in [
    ("T06_scan", "[a]("*2000 + "x\n"),
    ("T07_scan", '[a](x "'*500 + '")'*500 + "\n"),
    ("T08_scan", "[a](https://example.invalid) "*300 + "\n"),
    ("T11_scan", "[a]("*500 + "x"*20000 + "\n"),
    ("T12_scan", "[a]( " * 5000 + "x\n"),
]:
    r = run_rx_scan(s)
    scan_timings.append({"name": name, **r})

report = {"cases": results, "timings": timings, "scan_timings": scan_timings}
open("/tmp/gs_probe_B/probe_02_rx_redteam.json", "w", encoding="utf-8").write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")

print("=== RC=0 (PASSED WITHOUT STOP) ===")
for r in results:
    if r["rc"] == 0:
        print(f"  RC=0  {r['name']:40s}  ms={r['ms']}")
print("\n=== RC!=0 (STOPPED) ===")
for r in results:
    if r["rc"] != 0:
        print(f"  RC={r['rc']}  {r['name']:40s}  {r['stdout']}")
print("\n=== TIMINGS ===")
for t in timings:
    print(f"  {t['name']:30s} len={t['len']:7d} spans={t['spans']:4d} odd={str(t['odd']):5s} links={t['links_ms']:7.2f}ms lnk={t['lnk_ms']:7.2f}ms")
print("\n=== FULL SCAN TIMINGS ===")
for t in scan_timings:
    print(f"  {t['name']:20s} rc={t['rc']} ms={t['ms']} out={t['stdout']}")
