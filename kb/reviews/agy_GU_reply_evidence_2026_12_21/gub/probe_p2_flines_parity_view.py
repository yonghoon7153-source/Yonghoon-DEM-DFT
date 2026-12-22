#!/tmp/venv_agy_theta/bin/python
"""GU-B / GU-C P2 Audit: Stage-2 vs theta flines AST & behavioral parity,
CommonMark/HTML5 bypasses (neither stopped nor listed), and theta viewcmd / exclusions."""

import ast
import bisect
import html
import ipaddress
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unicodedata

ROOT = "/tmp/gu_review_7c8400ae7"
THETA_DOC = os.path.join(ROOT, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
STAGE2_DOC = os.path.join(ROOT, "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
OUT_JSON = "/tmp/gu_probe_B/p2_parity_view_report.json"


def extract_theta_rx():
    lines = open(THETA_DOC, encoding="utf-8").read().splitlines()
    # Lines 314..820 (1-based) contain RX='...'
    rx_lines = lines[313:820]
    assert rx_lines[0].startswith("RX='"), rx_lines[0][:40]
    assert rx_lines[-1].endswith("'"), rx_lines[-1][-40:]
    code = "\n".join([rx_lines[0][4:]] + rx_lines[1:-1] + [rx_lines[-1][:-1]])
    return code


def extract_stage2_rd():
    text = open(STAGE2_DOC, encoding="utf-8").read()
    m = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", text, re.S)
    assert m, "rd.py not found in stage2 doc"
    return m.group(1)


def extract_defs(src, names):
    tree = ast.parse(src)
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            found[node.name] = node
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in names:
                    found[t.id] = node
    return found


def norm_ast_dump(node, rename_pun=False):
    node = ast.fix_missing_locations(ast.parse(ast.unparse(node)))
    if rename_pun:
        for n in ast.walk(node):
            if isinstance(n, ast.Name) and n.id == "PUN":
                n.id = "PCT"
    return ast.dump(node, include_attributes=False)


def check_ast_parity(theta_src, s2_src):
    names = ["FXN", "FXT", "FXB", "FXL", "FXD", "PCT", "EMR", "LCAP", "cws", "cpu", "dest", "empair", "hspan", "lspan", "flines"]
    td = extract_defs(theta_src, names)
    sd = extract_defs(s2_src, names)
    res = {}
    for name in names:
        t_node = td.get(name)
        s_node = sd.get(name)
        if not t_node or not s_node:
            res[name] = {"equal": False, "missing": [x for x, n in (("theta", t_node), ("stage2", s_node)) if not n]}
            continue
        t_dump = norm_ast_dump(t_node, rename_pun=False)
        s_dump = norm_ast_dump(s_node, rename_pun=(name == "dest"))
        res[name] = {
            "equal": t_dump == s_dump,
            "theta_unparse": ast.unparse(t_node) if t_dump != s_dump else None,
            "stage2_unparse": ast.unparse(s_node) if t_dump != s_dump else None,
        }
    return res


def load_theta_ns(theta_src):
    ns = {}
    # Strip trailing try: sys.exit(main(...))
    cut = theta_src.rfind("\ntry:\n    sys.exit(main(")
    assert cut > 0
    exec(compile(theta_src[:cut], "<theta_rx>", "exec"), ns)
    return ns


def load_stage2_flines_ns(s2_src):
    ns = {}
    cut = s2_src.find("\ndef say(m):")
    assert cut > 0
    exec(compile(s2_src[:cut], "<stage2_rd>", "exec"), ns)
    return ns


def run_theta_rx_cli(theta_src, mode, target, *extra):
    env_home = "/home/alice"
    args = [
        "/tmp/venv_agy_theta/bin/python", "-I", "-c", theta_src,
        mode, env_home, env_home, env_home, "alice", "node01 box.example.invalid", "192.0.2.1 2001:db8::1", target,
        *extra
    ]
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def check_cmark_available():
    for mod in ("markdown_it", "cmarkgfm", "commonmark", "mistune", "markdown"):
        try:
            __import__(mod)
            return mod
        except ImportError:
            pass
    return None


def main():
    theta_src = extract_theta_rx()
    s2_src = extract_stage2_rd()

    ast_res = check_ast_parity(theta_src, s2_src)
    t_ns = load_theta_ns(theta_src)
    s_ns = load_stage2_flines_ns(s2_src)

    # Check behavioral parity across diverse adversarial inputs
    parity_cases = {
        "plain_ascii": "hello world\n12345\n",
        "ucx_log_line": "[node01:12345:0]: UCX WARN something\n",
        "pcie_log_line": "[0000:01:00.0]: PCIe link speed\n",
        "container_refdef_bq": "> [192.0.]: http://example.invalid\n>\n> [192.0.]2.1\n",
        "container_refdef_list": "- [192.0.]: http://example.invalid\n\n  [192.0.]2.1\n",
        "multiline_refdef": "[192.0.\n]: http://example.invalid\n\n[192.0.]2.1\n",
        "fxd_bypass_escaped_dquote": '> [192.0.\n> ]: /x "a\\"b"\n>\n> [192.0.]2.1\n',
        "fxd_bypass_escaped_squote": "> [192.0.\n> ]: /x 'a\\'b'\n>\n> [192.0.]2.1\n",
        "fxd_bypass_escaped_paren": "> [192.0.\n> ]: /x (a\\(b)\n>\n> [192.0.]2.1\n",
        "fxd_bypass_escaped_angle": "> [192.0.\n> ]: <http://example.invalid/\\<>\n>\n> [192.0.]2.1\n",
        "fxd_bypass_user_alice": '> [ali\n> ]: /x "a\\"b"\n>\n> [ali]ce\n',
        "fxd_bypass_host_node01": '> [nod\n> ]: /x "a\\"b"\n>\n> [nod]e01\n',
        "fxd_bypass_v6": '> [2001:db8\n> ]: /x "a\\"b"\n>\n> [2001:db8]::1\n',
        "hspan_quote_desync_cm_html5": '<a " 192.<b y="\n>\n">0.2.1\n',
        "hspan_quote_desync_unquoted_attr": '<a x=a"b> 192.<b y="\n>\n">0.2.1\n',
        "hspan_quote_desync_user": '<a " al<b y="\n>\n">ice\n',
        "hspan_quote_desync_bogus_endtag": '</1" > 192.<b y="\n>\n">0.2.1\n',
        "hspan_comment_bang_close": "192.<!--\n--!>\n-->0.2.1\n",
        "hspan_blank_line_comment": "192.0.<!--\n\n-->2.1\n",
        "lspan_bq_paren_in_title": '> [192.](http://example.invalid\n> "a)b\n> ")0.2.1\n',
        "lspan_bq_paren_user": '> [al](http://example.invalid\n> "a)b\n> ")ice\n',
        "lspan_plain_paren_in_title": '[192.](http://example.invalid\n"a)b\n")0.2.1\n',
        "emphasis_same_line": "192.0.*a*2.1\n",
        "emphasis_underscore_inner": "energy _new < energy _old\n",
        "emphasis_cross_line": "*open\nmid\nclose*\n",
        "emphasis_tilde_single": "192.0.~a~2.1\n",
        "html5_entity_no_semi": "192&period;0.2.1\n192&copy0.2.1\n",
        "unicode_cf_zwsp": "192.\u200b0.2.1\n",
        "ctrl_cr": "192.0.2.1\rharmless\n",
        "ctrl_vt_ff_nul": "a\x0bb\nc\x0cd\ne\x00f\n",
        "unicode_line_seps": "a\u0085b\nc\u2028d\ne\u2029f\n",
        "backtick_code": "192.`0.`2.1\n",
        "backslash_eol": "192.0.\\\n2.1\n",
    }

    parity_results = {}
    parity_diffs = []
    for name, text in parity_cases.items():
        tf = t_ns["flines"](text)
        sf = s_ns["flines"](text)
        parity_results[name] = {"theta": tf, "stage2": sf, "match": tf == sf}
        if tf != sf:
            parity_diffs.append(name)

    # Full scan + fmt tests on the real bypass candidates (testing BOTH theta scan+fmt AND stage2 forms+guard)
    bypass_tests = {}
    with tempfile.TemporaryDirectory(prefix="gu_p2_") as td:
        for name in (
            "fxd_bypass_escaped_dquote",
            "fxd_bypass_escaped_squote",
            "fxd_bypass_escaped_paren",
            "fxd_bypass_escaped_angle",
            "fxd_bypass_user_alice",
            "fxd_bypass_host_node01",
            "fxd_bypass_v6",
            "hspan_quote_desync_cm_html5",
            "hspan_quote_desync_unquoted_attr",
            "hspan_quote_desync_user",
            "hspan_quote_desync_bogus_endtag",
            "hspan_comment_bang_close",
            "lspan_bq_paren_in_title",
            "lspan_bq_paren_user",
            "lspan_plain_paren_in_title",
        ):
            text = parity_cases[name]
            fp = os.path.join(td, name + ".log")
            with open(fp, "wb") as fh:
                fh.write(text.encode("utf-8"))
            rc_scan, out_scan, err_scan = run_theta_rx_cli(theta_src, "scan", fp)
            rc_fmt, out_fmt, err_fmt = run_theta_rx_cli(theta_src, "fmt", fp, "0" * 40, "db/raw/test_run")
            # Check stage-2 forms + ip_hits + host/user detection
            raw_b = text.encode("utf-8")
            s2_views_gen, s2_bad = s_ns["forms"](raw_b)
            s2_views = [raw_b] + list(s2_views_gen)
            s2_ip_hit = any(s_ns["ip_hits"](v, []) for v in s2_views)
            s2_name_hit = any(
                (b"alice" in v.lower() or b"node01" in v.lower() or b"192.0.2.1" in v or b"2001:db8::1" in v.lower())
                for v in s2_views
            )
            s2_g3 = s_ns["grams"](["/home/alice", "alice", "node01", "box.example.invalid"])
            s2_guard_lines = s_ns["guard"](text, s2_g3)
            bypass_tests[name] = {
                "lines": text.splitlines(),
                "theta_scan_rc": rc_scan,
                "theta_scan_out": out_scan.strip(),
                "theta_fmt_rc": rc_fmt,
                "theta_fmt_out": out_fmt.strip(),
                "theta_flines": t_ns["flines"](text),
                "stage2_flines": s_ns["flines"](text),
                "stage2_bad_lines": s2_bad,
                "stage2_guard_lines": s2_guard_lines,
                "stage2_any_view_ip_hit": s2_ip_hit,
                "stage2_any_view_secret_hit": s2_name_hit,
            }

        # Test viewcmd edge cases against real git repo + sed/grep/awk!
        viewcmd_tests = {}
        repo = os.path.join(td, "wt_gbth")
        os.makedirs(os.path.join(repo, "db/raw/test_run"))
        subprocess.run(["git", "init", "-q", repo], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.name", "gbthv1"], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.email", "gbthv1@localhost"], check=True)

        vfiles = {
            "cr_hide.log": b"line1_ok\n192.0.2.1\rharmless_overwrite\nline3_ok\n",
            "crlf.log": b"line1\r\n<b>line2</b>\r\nline3\r\n",
            "ansi_hide.log": b"ok\n\x1b[8mhidden\x1b[0m\nok\n",
            "u_linesep.log": "ok\na\u0085b\nc\u2028d\ne\u2029f\n".encode("utf-8"),
            "nul_bytes.log": b"ok\nbefore\x00after\nok\n",
            "no_trail_nl.log": b"ok\n<b>last</b>",
            "bad_multiline.json": b'{"note": "line1\nsecret_unmatched_by_grep"}\nunquoted_outside_quotes\n',
            "bad_utf8.json": b'{"k": "valid_before_\x80_after"}\n',
            "many_lines.log": "".join(f"<b>line{i}</b>\n" for i in range(1, 215)).encode("utf-8"),
            "suppress_whole.log": b"`ok`\n" + b"a" * 10 + b"\n" + b"[x](" + b"(" * 35 + b"z" + b")" * 35 + b")\n",
        }
        out_dir = os.path.join(repo, "db/raw/test_run")
        for fn, data in vfiles.items():
            with open(os.path.join(out_dir, fn), "wb") as fh:
                fh.write(data)
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-q", "-m", "test"], check=True)
        commit_sha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()

        for fn in sorted(vfiles):
            fp = os.path.join(out_dir, fn)
            rc_fmt, out_fmt, err_fmt = run_theta_rx_cli(theta_src, "fmt", fp, commit_sha, "db/raw/test_run")
            # Extract printed viewcmd
            m = re.search(r"\): (\(.*\))$", out_fmt, re.M)
            vcmd = m.group(1) if m else None
            vcmd_run = None
            if vcmd:
                # Replace ~/work/wt_gbth with our temp repo path
                cmd_local = vcmd.replace("~/work/wt_gbth", shlex.quote(repo))
                p = subprocess.run(["bash", "-c", cmd_local], capture_output=True)
                vcmd_run = {
                    "rc": p.returncode,
                    "stdout_repr": repr(p.stdout),
                    "stderr_repr": repr(p.stderr),
                }
            viewcmd_tests[fn] = {
                "fmt_rc": rc_fmt,
                "fmt_out_head": "\n".join(out_fmt.splitlines()[:15]),
                "fmt_out_tail": "\n".join(out_fmt.splitlines()[-5:]),
                "viewcmd": vcmd,
                "viewcmd_exec": vcmd_run,
            }

        # Specifically test suppress_whole: multiline odd where l is non-empty vs empty!
        # Construct case where raw has odd(s)=True ONLY across lines (not on any single line) and line 1 has backtick!
        # e.g., line 1: `x` ; line 2: \<!--\n ; line 3: -->u001b (Wait: line 2 has <!-- so flines lists 2 and 3)
        # Better: line 1: `x` ; line 2: [a ; line 3: ](http://example.invalid ; line 4: "a)b ; line 5: ")(...) with 35 nested parens?
        # Let's test both with and without line 1 backtick!
        supp_with = "`ok`\n[a\nb](" + "(" * 34 + "\n" + ")" * 34 + ")\n"
        supp_without = "ok\n[a\nb](" + "(" * 34 + "\n" + ")" * 34 + ")\n"
        supp_res = {}
        for tag, txt in (("with_line1_fmt", supp_with), ("without_line1_fmt", supp_without)):
            fp = os.path.join(td, tag + ".log")
            open(fp, "w", encoding="utf-8").write(txt)
            rc_f, out_f, _ = run_theta_rx_cli(theta_src, "fmt", fp, commit_sha, "db/raw/test_run")
            supp_res[tag] = {"rc": rc_f, "out": out_f.strip(), "any_odd_vws": any(t_ns["odd"](s) for s in t_ns["vws"](txt))}

    report = {
        "cmark_module": check_cmark_available(),
        "ast_parity": ast_res,
        "ast_all_equal": all(v["equal"] for v in ast_res.values()),
        "behavioral_parity_diffs": parity_diffs,
        "behavioral_parity_count": len(parity_cases),
        "bypass_tests": bypass_tests,
        "viewcmd_tests": viewcmd_tests,
        "suppress_whole_test": supp_res,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)
    print("AST ALL EQUAL:", report["ast_all_equal"])
    print("AST DIFFS:", [k for k, v in ast_res.items() if not v["equal"]])
    print("BEHAVIORAL PARITY DIFFS:", parity_diffs)
    print("\n=== BYPASS CANDIDATE SUMMARY ===")
    for k, v in bypass_tests.items():
        print(f"  {k}: theta_scan_rc={v['theta_scan_rc']} theta_flines={v['theta_flines']} s2_flines={v['stage2_flines']} s2_secret_hit={v['stage2_any_view_secret_hit']} s2_guard={v['stage2_guard_lines']} s2_bad={v['stage2_bad_lines']}")
    print("\n=== VIEWCMD SUMMARY ===")
    for k, v in viewcmd_tests.items():
        ex = v["viewcmd_exec"]
        print(f"  {k}: rc={ex['rc'] if ex else None} stdout={ex['stdout_repr'][:120] if ex else None}")
    print("\nWROTE:", OUT_JSON)


if __name__ == "__main__":
    main()
