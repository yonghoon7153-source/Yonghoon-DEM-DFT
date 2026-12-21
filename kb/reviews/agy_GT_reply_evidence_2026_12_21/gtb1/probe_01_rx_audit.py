#!/usr/bin/env python3
"""Independent blind adversarial red-team probe for GT-B1 (theta §4 RX scanner at bd8e7d0cf).
Uses ONLY RFC test addresses (192.0.2.x, 2001:db8::/32, example.invalid).
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

DOC = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
STAGE2 = pathlib.Path("/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
PY = "/tmp/venv_agy_theta/bin/python"


def extract_block(md_text: str, heading: str) -> str:
    i = md_text.index("\n" + heading)
    a = md_text.index("\n```bash\n", i) + len("\n```bash\n")
    b = md_text.index("\n```\n", a) + 1
    return md_text[a:b]


def extract_rx(sec4_block: str) -> str:
    marker = "RX='"
    i = sec4_block.index(marker) + len(marker)
    end_marker = "sys.exit(2)'\nSJ='"
    j = sec4_block.index(end_marker, i) + len("sys.exit(2)")
    return sec4_block[i:j]


def run_rx(rx_code: str, content: str, filename: str = "run.log",
           home="/home/alice", hp="/home/alice", gh="/home/alice",
           names="alice alice", hosts="synth-node-07.example.invalid synth-node-07 synth-node-07",
           ips="192.0.2.10 2001:db8::10", timeout: float = 5.0):
    with tempfile.TemporaryDirectory(prefix="gtb1_") as td:
        fp = os.path.join(td, filename)
        with open(fp, "wb") as fh:
            fh.write(content.encode("utf-8", "surrogateescape"))
        t0 = time.perf_counter()
        try:
            p = subprocess.run(
                [PY, "-I", "-c", rx_code, "scan", home, hp, gh, names, hosts, ips, fp],
                capture_output=True, text=True, timeout=timeout
            )
            dt = time.perf_counter() - t0
            return {"rc": p.returncode, "out": p.stdout.strip(), "err": p.stderr.strip(), "dt_ms": round(dt * 1000, 2), "timeout": False}
        except subprocess.TimeoutExpired:
            dt = time.perf_counter() - t0
            return {"rc": -999, "out": "", "err": "TIMEOUT", "dt_ms": round(dt * 1000, 2), "timeout": True}


def main():
    md = DOC.read_text(encoding="utf-8")
    fps = {}
    for sec in ("## 2.", "## 4.", "## 5."):
        blk = extract_block(md, sec)
        fps[sec] = hashlib.sha256(blk.encode()).hexdigest()[:16]
    sec4 = extract_block(md, "## 4.")
    rx = extract_rx(sec4)
    print("Fingerprints:", fps)
    print("RX chars:", len(rx), "lines:", rx.count("\n") + 1)

    # 1. Verify GS-B S1, S4, S5, S6, S7 closure
    long_title = "a" * 2005
    gs_closure_cases = [
        ("S1_codex_link", '111<br><b>192.0.</b><link rel="preload" href="https://example.invalid/">2.8', "expect_stop"),
        ("S1_agy_div_link", "<div>111</div><div>192.0.<link>2.8</div>", "expect_stop"),
        ("S1_agy_td_param", '<table><tr><td>111</td><td>192.0.<param name="x">2.8</td></tr></table>', "expect_stop"),
        ("S1_style_hide_prefix", "<style>111</style><b>192.0.</b>2.8", "expect_stop"),
        ("S1_style_inside_ip", "192.0.<style>x</style>2.8", "expect_stop"),
        ("S1_script_inside_ip", "192.0.<script>x</script>2.8", "expect_stop"),
        ("S1_template_inside_ip", "192.0.<template>x</template>2.8", "expect_stop"),
        ("S1_title_inside_ip", "192.0.<title>x</title>2.8", "expect_stop"),
        ("S1_hgroup_block", "111<hgroup><b>192.0.</b>2.8", "expect_stop"),
        ("S1_textarea_block", "111<textarea><b>192.0.</b>2.8", "expect_stop"),
        ("S4_agy_cross", 'peer [192.0.](https://example.invalid "a [b]((c")2.8))', "expect_stop"),
        ("S4_codex_decoy", 'peer [192.0.](v "[x](a(b)")2.8', "expect_stop"),
        ("S5_2000_title", f'peer [192.0.](https://example.invalid "<{long_title}>)b")2.8', "expect_stop"),
        ("S6_ansi_between", "peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8", "expect_stop"),
        ("S6_zwsp_between", "peer [192.0.]\u200b(https://example.invalid/v(1))2.8", "expect_stop"),
        ("S6_fullwidth_tilde", "peer 192.0.\uff5e2.8\uff5e", "expect_stop"),
        ("S6_multiline_dest", "peer [192.0.](\nhttps://example.invalid/v(1))2.8", "expect_stop"),
        ("S6_multiline_title", 'peer [192.0.](https://example.invalid "a\nb)c")2.8', "expect_stop"),
        ("S7_bracket_text", "peer [a [b] 192.0.](https://example.invalid/v(1))2.8", "expect_stop"),
        ("S7_code_bracket", "peer [`]` 192.0.](https://example.invalid)2.8", "expect_stop"),
        ("S7_ref_full", "peer [a [b] 192.0.][r]2.8\n\n[r]: https://example.invalid", "expect_stop"),
        ("S7_ref_shortcut", "peer [192.0.]2.8\n\n[192.0.]: https://example.invalid", "expect_stop"),
        ("S7_ref_collapsed", "peer [192.0.][]2.8\n\n[192.0.]: https://example.invalid", "expect_stop"),
        ("S7_deep_bracket_cls", "peer [a [b [c]] 192.0.](https://example.invalid)2.8", "expect_stop"),
        ("S7_short_cmt1", "peer 192.0.<!-->2.8", "expect_stop"),
        ("S7_short_cmt2", "peer 192.0.<!--->2.8", "expect_stop"),
        ("S7_bang_cmt", "peer 192.0.<!--x--!>2.8", "expect_stop"),
        ("S7_pi", "peer 192.0.<?pi?>2.8", "expect_stop"),
        ("S7_decl", "peer 192.0.<!DOCTYPE x>2.8", "expect_stop"),
        ("S7_cdata", "peer 192.0.<![CDATA[2.8]]>", "expect_stop"),
    ]

    # 2. Aggressive red-team attack candidates (bypass hunting!)
    attacks = [
        # --- Category A: Hidden box / HTML5 end-tag & nesting & UA hidden elements ---
        ("A1_style_endtag_slash", "192.0.<style>x</style/>2.8"),
        ("A2_style_endtag_attr", "192.0.<style>x</style a>2.8"),
        ("A3_style_endtag_prefix_hide", "<style>111</style/><b>192.0.</b>2.8"),
        ("A4_script_endtag_slash", "192.0.<script>x</script/>2.8"),
        ("A5_template_endtag_attr", "192.0.<template>x</template a>2.8"),
        ("A6_title_endtag_slash", "192.0.<title>x</title/>2.8"),
        ("A7_nested_template_ip", "192.0.<template><template></template>x</template>2.8"),
        ("A8_nested_template_prefix", "<template><template>111</template>222</template><b>192.0.</b>2.8"),
        ("A9_noscript_js_on", "192.0.<noscript>x</noscript>2.8"),
        ("A10_noscript_js_off_plus_link", "<div>111</div><div>192.0.<link><noscript>2.8</noscript></div>"),
        ("A11_datalist_hidden", "192.0.<datalist>x</datalist>2.8"),
        ("A12_noframes_hidden", "192.0.<noframes>x</noframes>2.8"),
        ("A13_noembed_hidden", "192.0.<noembed>x</noembed>2.8"),
        ("A14_dialog_closed_hidden", "192.0.<dialog>x</dialog>2.8"),
        ("A15_ruby_rp_hidden", "192.0.<ruby><rp>x</rp></ruby>2.8"),
        ("A16_style_endtag_ipv6", "2001:db8:<style>x</style/>:7"),
        ("A17_style_endtag_acct", "peer al<style>x</style/>gy"),
        ("A18_style_endtag_host", "peer synth-<style>x</style/>node-07"),
        ("A19_style_endtag_home", "path /home/<style>x</style/>kgy/work"),

        # --- Category B: HTML5 bogus comments & end-tag open state (bypassing TAG, CMT, AND hz!) ---
        ("B1_bogus_end_empty", "peer 192.0.</>2.8"),
        ("B2_bogus_end_digit", "peer 192.0.</1>2.8"),
        ("B3_bogus_end_bang", "peer 192.0.</!>2.8"),
        ("B4_bogus_end_space", "peer 192.0.</ >2.8"),
        ("B5_bogus_end_ipv6", "peer 2001:db8:</1>:7"),
        ("B6_bogus_end_acct", "peer al</>gy"),
        ("B7_bogus_end_host", "peer synth-</>node-07"),
        ("B8_bogus_end_home", "path /home/</>kgy/work"),
        ("B9_bogus_decl_empty", "peer 192.0.<!>2.8"),
        ("B10_bogus_pi_empty", "peer 192.0.<?>2.8"),
        ("B11_bogus_end_with_br", "111<br>192.0.</>2.8"),

        # --- Category C: hz guard bypasses (WCH punctuation, multiline 1-octet, '>' in attr, raw-only NFKC) ---
        ("C1_hz_wch_bold_malformed_tag", 'peer 192.0.**<b title=a"b>**2.8</b>'),
        ("C2_hz_wch_italic_malformed_tag", 'peer 192.0.*<b title=a"b>*2.8'),
        ("C3_hz_wch_link_wrapping_malformed_tag", 'peer 192.0.[<b title=a"b>](https://example.invalid)2.8'),
        ("C4_hz_multiline_tag_1octet_v4", "111<br>192.<b\nclass=x>0.2.8</b>"),
        ("C5_hz_multiline_tag_1colon_v6", "111<br>2001:<b\nclass=x>db8::7</b>"),
        ("C6_hz_multiline_tag_1char_acct", "111<br>al<b\nclass=x>ice</b>"),
        ("C7_hz_multiline_tag_2char_host", "111<br>sy<b\nclass=x>nth-node-07</b>"),
        ("C8_hz_gt_inside_quoted_attr_v4", 'peer 192.<b title=">" x=a"b>0.2.8</b>'),
        ("C9_hz_gt_inside_quoted_attr_v6", 'peer 2001:<b title=">" x=a"b>db8::7</b>'),
        ("C10_hz_gt_inside_quoted_attr_acct", 'peer al<b title=">" x=a"b>ice</b>'),
        ("C11_hz_gt_inside_quoted_attr_home", 'path /h<b title=">" x=a"b>ome/kgy</b>'),
        ("C12_hz_fullwidth_lt_malformed", 'peer 192.0.\uff1cb title=a"b>2.8'),
        ("C13_hz_space_after_unclosed_tag", 'peer 192.0.<b title=a"b> 2.8'),
        ("C14_hz_bold_acct", 'peer k**<b title=a"b>**gy'),
        ("C15_hz_bold_ipv6", 'peer 2001:db8:**<b title=a"b>**:7'),
        ("C16_hz_backtick_malformed_tag", 'peer 192.0.`<b title=a"b>`2.8'),
        ("C17_hz_unclosed_comment_multiline", "111<br>192.<!--\nx\n-->0.2.8"),

        # --- Category D: 3-span crossing lnk/lno exploits + cm blank-line + code-span ---
        ("D1_3span_singleline_codespan_v4", '`[x](u` "[y](( [192.0.](https://example.invalid/v(1))2.8") ))'),
        ("D2_3span_singleline_codespan_v6", '`[x](u` "[y](( [2001:db8:](https://example.invalid/v(1)):7") ))'),
        ("D3_3span_singleline_codespan_acct", '`[x](u` "[y](( [al](https://example.invalid/v(1))ice") ))'),
        ("D4_3span_singleline_codespan_host", '`[x](u` "[y](( [synth-](https://example.invalid/v(1))node-07") ))'),
        ("D5_3span_singleline_codespan_home", '`[x](u` "[y](( [/home/](https://example.invalid/v(1))kgy") ))'),
        ("D6_3span_multiline_blankline_v4", '[x](u "a\n\nb [y](( [192.0.](\nhttps://example.invalid/v(1))2.8") ))'),
        ("D7_3span_multiline_blankline_v6", '[x](u "a\n\nb [y](( [2001:db8:](\nhttps://example.invalid/v(1)):7") ))'),
        ("D8_3span_multiline_blankline_acct", '[x](u "a\n\nb [y](( [al](\nhttps://example.invalid/v(1))ice") ))'),

        # --- Category E: refs() bypasses (container blocks, 2-level brackets, multi-backtick code span, etc.) ---
        ("E1_ref_blockquote_shortcut_v4", "peer [192.0.]2.8\n\n> [192.0.]: https://example.invalid"),
        ("E2_ref_list_shortcut_v4", "peer [192.0.]2.8\n\n- [192.0.]: https://example.invalid"),
        ("E3_ref_ordered_list_shortcut_v4", "peer [192.0.]2.8\n\n1. [192.0.]: https://example.invalid"),
        ("E4_ref_blockquote_full_nested_v4", "peer [a [b] 192.0.][r]2.8\n\n> [r]: https://example.invalid"),
        ("E5_ref_2level_brackets_v4", "peer [a [b [c]] 192.0.][r]2.8\n\n[r]: https://example.invalid"),
        ("E6_ref_2level_brackets_v6", "peer [a [b [c]] 2001:db8:][r]:7\n\n[r]: https://example.invalid"),
        ("E7_ref_2level_brackets_acct", "peer [a [b [c]] k][r]gy\n\n[r]: https://example.invalid"),
        ("E8_ref_2level_brackets_host", "peer [a [b [c]] synth-][r]node-07\n\n[r]: https://example.invalid"),
        ("E9_ref_double_backtick_rbrack_v4", "peer [`` `] `` 192.0.][r]2.8\n\n[r]: https://example.invalid"),
        ("E10_ref_blockquote_shortcut_v6", "peer [2001:db8:]:7\n\n> [2001:db8:]: https://example.invalid"),
        ("E11_ref_blockquote_shortcut_acct", "peer [al]gy\n\n> [al]: https://example.invalid"),
        ("E12_ref_blockquote_shortcut_host", "peer [synth-]node-07\n\n> [synth-]: https://example.invalid"),
        ("E13_ref_escaped_label_mismatch", "peer [a [b] 192.0.][r\\!]2.8\n\n[r\\!]: https://example.invalid"),
        ("E14_ref_multiline_def_ws", "peer [a [b] 192.0.][r\n1]2.8\n\n[r  1]: https://example.invalid"),
        ("E15_ref_collapsed_2level", "peer [a [b [c]] 192.0.][]2.8\n\n[a [b [c]] 192.0.]: https://example.invalid"),
        ("E16_ref_escaped_colon_after_tag", "peer [192.0.]2.8\n\n> - [192.0.]: https://example.invalid"),

        # --- Category F: ext (multiline links) post-processing omission ---
        ("F1_ext_creates_multiline_comment", "peer 192.0.[<!--](\nhttps://example.invalid/v(1))\nx\n-->2.8"),
        ("F2_ext_creates_multiline_style", "peer 192.0.[<style>](\nhttps://example.invalid/v(1))\nx\n</style>2.8"),
        ("F3_ext_image_inside_nested_ref", "peer [![a [b] 192.0.](\nhttps://example.invalid/v(1))][r]2.8\n\n[r]: https://example.invalid"),

        # --- Category G: CLS & backslash edge cases ---
        ("G1_cls_even_backslash_valid_link", "peer [a [b] 192.0.\\\\](https://example.invalid/v(1))2.8"),
        ("G2_cls_odd_backslash_not_link", "peer [192.0.\\](https://example.invalid)2.8"),
        ("G3_inline_link_double_backtick_rbrack", "peer [`` `] `` 192.0.](https://example.invalid/v(1))2.8"),
        ("G4_html_entity_no_semi", "peer 192.0.&#50&#46;8"),
        ("G5_html_entity_hex_no_semi", "peer 192.0.&#x32&#x2e;8"),
    ]

    # 3. False-positive probe on realistic clean UMA / PyTorch / ASE / fairchem / Python logs
    clean_logs = [
        ("FP1_some_lt_x", "if some<x: continue"),
        ("FP2_outcome_lt_tol", "check outcome<tol failed"),
        ("FP3_omega_lt_eps", "omega<eps at step 4"),
        ("FP4_node_lt_max", "if node<max_nodes: break"),
        ("FP5_version_lt_next", "requires torch==2.8.0<next_major"),
        ("FP6_timestamp_lt_tag", "10:15:00<INFO wrapped line"),
        ("FP7_cpp_template_unclosed", "std::vector<at::Tensor"),
        ("FP8_torch_class_repr", "<class 'torch.Tensor'> shape=(128, 3)"),
        ("FP9_frozen_importlib", 'File "<frozen importlib._bootstrap>", line 488'),
        ("FP10_stdin_frame", 'File "<stdin>", line 1, in <module>'),
        ("FP11_ase_extxyz_warn", "UserWarning: lattice<0.001 or pbc<True"),
        ("FP12_double_index_call", "y = self.layers[idx[0]][al](x)"),
        ("FP13_triple_bracket_call", "y = a[b[c[0]]](x)"),
        ("FP14_escaped_rbrack_paren", r"regex pattern \](foo)"),
        ("FP15_multiline_call_unclosed_paren", "out = self.blocks[i](\n    x, y"),
        ("FP16_math_ineq_version", "0.0001<err and 1.2.3<ver"),
        ("FP17_cuda_version_lt", "cuda<12.1 torch==2.8.0+cu128"),
        ("FP18_hom_lt_x", "hom<1e-4"),
        ("FP19_code_span_cls", "note: regex `](` matches link boundary"),
        ("FP20_multiline_tag_in_repr", "<fairchem.core.models.uma.UMA\n  device=cuda:0>"),
        ("FP21_home_prefix_in_word", "genome<ref_len"),
        ("FP22_3digit_lt_var", "12.34.56<var"),
    ]

    results = {
        "fingerprints": fps,
        "gs_closure": {},
        "attacks": {},
        "bypasses_rc0": [],
        "clean_logs": {},
        "false_positives": [],
    }

    print("\n=== 1. GS-B CLOSURE CHECK ===")
    for name, txt, _ in gs_closure_cases:
        r = run_rx(rx, txt)
        results["gs_closure"][name] = r
        status = "PASS(stopped)" if r["rc"] != 0 else "FAIL(passed!)"
        if r["rc"] == 0:
            print(f"  [!] {name}: {status} -> {r}")
    stopped_cnt = sum(1 for v in results["gs_closure"].values() if v["rc"] != 0)
    print(f"  GS closure: {stopped_cnt}/{len(gs_closure_cases)} stopped")

    print("\n=== 2. ADVERSARIAL ATTACKS ===")
    for name, txt in attacks:
        r = run_rx(rx, txt)
        results["attacks"][name] = {"input": txt, **r}
        if r["rc"] == 0:
            results["bypasses_rc0"].append(name)
            print(f"  [BYPASS rc=0!] {name}: {txt!r}")
        else:
            print(f"  [stopped rc={r['rc']}] {name}: {r['out']}")

    print(f"\nTotal bypasses (rc=0): {len(results['bypasses_rc0'])} / {len(attacks)}")

    print("\n=== 3. FALSE-POSITIVE PROBE ON CLEAN LOG LINES ===")
    for name, txt in clean_logs:
        r = run_rx(rx, txt)
        results["clean_logs"][name] = {"input": txt, **r}
        if r["rc"] != 0:
            results["false_positives"].append(name)
            print(f"  [FALSE STOP rc={r['rc']}] {name}: {txt!r} -> {r['out']}")

    print(f"\nTotal false stops: {len(results['false_positives'])} / {len(clean_logs)}")

    out_path = pathlib.Path("/tmp/gt_clean_run/gtb1/probe_01_rx_audit.json")
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
