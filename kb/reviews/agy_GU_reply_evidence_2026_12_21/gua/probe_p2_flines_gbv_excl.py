#!/usr/bin/env python3
"""GU-A Stage-2 Probe P2: flines, rd.py check/fmt, gbv view command, and exclusions.
Strictly uses RFC test addresses (192.0.2.x, 2001:db8::/32, example.invalid),
fake user (alice), fake home (/home/alice), generic hostname (node01.box.example.invalid).
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile

REPO = "/tmp/gu_review_7c8400ae7"
DOC = os.path.join(REPO, "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
OUT_JSON = "/tmp/gu_probe_A/probe_p2_flines_gbv_excl.json"

def extract_blocks():
    lines = open(DOC, "r", encoding="utf-8").read().splitlines()
    # Collection block: L439-L1312 (1-based)
    coll = "\n".join(lines[438:1312]) + "\n"
    # rd.py heredoc: L446-L1229 (1-based)
    rd_py = "\n".join(lines[445:1229]) + "\n"
    assert rd_py.startswith("import bisect,")
    assert rd_py.rstrip().endswith('die("rd.py 모드 \'%s\' 를 모른다" % md)')
    return coll, rd_py

def run_rd_check_and_fmt(rd_path, files, user="alice", host="node01.box.example.invalid", home="/home/alice", job="gbrlx111_510111"):
    with tempfile.TemporaryDirectory(prefix="gup2_") as td:
        g = os.path.join(td, "g")
        os.makedirs(g)
        for name, data in files.items():
            raw = data.encode("utf-8") if isinstance(data, str) else data
            with open(os.path.join(g, name), "wb") as f:
                f.write(raw)
        env = dict(os.environ)
        env["HOME"] = home
        p_chk = subprocess.run(
            ["python3", "-I", rd_path, "check", job, g, user, home, host],
            capture_output=True, text=True, env=env,
        )
        fxp = os.path.join(td, "fx")
        fmt_out = os.path.join(td, "fmt.txt")
        p_fmt = subprocess.run(
            ["python3", "-I", rd_path, "fmt", g, job, fxp, fmt_out, f"refs/gbrlx/collect/{job}", f"db/raw/test/{job}"],
            capture_output=True, text=True, env=env,
        )
        fmt_txt = open(fmt_out, "r", encoding="utf-8").read() if os.path.exists(fmt_out) else ""
        fmtn = open(os.path.join(td, "fmtn"), "r", encoding="utf-8").read().strip() if os.path.exists(os.path.join(td, "fmtn")) else ""
        fx_txt = open(fxp, "r", encoding="utf-8").read() if os.path.exists(fxp) else ""
        return {
            "check_rc": p_chk.returncode,
            "check_stdout": p_chk.stdout,
            "fx": fx_txt,
            "fmt_rc": p_fmt.returncode,
            "fmt_txt": fmt_txt,
            "fmtn": fmtn,
        }

def load_rd_funcs(rd_py):
    # Execute only the function definitions (before md, a = sys.argv[1], sys.argv[2:])
    cut = rd_py.index("md, a = sys.argv[1], sys.argv[2:]")
    ns = {}
    exec(rd_py[:cut], ns)
    return ns

def run_gbv_view(view_code, content_bytes, line_nums):
    p = subprocess.run(
        ["python3", "-I", "-c", view_code] + [str(n) for n in line_nums],
        input=content_bytes, capture_output=True,
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

def main():
    coll, rd_py = extract_blocks()
    ns = load_rd_funcs(rd_py)
    flines = ns["flines"]
    VIEW = ns["VIEW"]

    with tempfile.TemporaryDirectory(prefix="gup2rd_") as td:
        rd_path = os.path.join(td, "rd.py")
        open(rd_path, "w", encoding="utf-8").write(rd_py)

        results = {
            "rd_py_sha256": hashlib.sha256(rd_py.encode("utf-8")).hexdigest()[:16],
            "cases": {},
            "gbv_tests": {},
            "fcap_tests": {},
            "fbad_downgrade_tests": {},
            "collect_exclusion_tests": {},
            "ucx_pcie_refdef_tests": {},
        }

        # 1. Targeted bypass tests (neither stopped nor target line listed)
        cases = {
            # Control: simple container refdef (should be listed by FXD)
            "ctrl_blockquote_refdef_simple": (
                "[192.0.]2.8\n\n> [192.0.]: https://example.invalid\n",
                1,
            ),
            "ctrl_bullet_refdef_simple": (
                "[192.0.]2.8\n\n- [192.0.]: https://example.invalid\n",
                1,
            ),
            "ctrl_ordered_refdef_simple": (
                "[192.0.]2.8\n\n1. [192.0.]: https://example.invalid\n",
                1,
            ),
            "ctrl_multiline_label_refdef_simple": (
                "[192.0.]2.8\n\n[192.0.\n]: https://example.invalid\n",
                1,
            ),
            # BYPASS A1: container refdef + escaped quote in title -> FXD fails -> target line 1 NOT listed, NOT stopped
            "bypass_blockquote_refdef_escaped_dquote_ip": (
                '[192].0.2.8\n\n> [192]: https://example.invalid "a\\"b"\n',
                1,
            ),
            "bypass_blockquote_refdef_escaped_squote_ip": (
                "[192].0.2.8\n\n> [192]: https://example.invalid 'a\\'b'\n",
                1,
            ),
            "bypass_blockquote_refdef_escaped_paren_ip": (
                "[192].0.2.8\n\n> [192]: https://example.invalid (a\\)b)\n",
                1,
            ),
            "bypass_blockquote_refdef_escaped_angle_dest_ip": (
                "[192].0.2.8\n\n> [192]: <https://example.invalid/\\>>\n",
                1,
            ),
            "bypass_blockquote_refdef_crlf_title_ip": (
                '[192].0.2.8\n\n> [192]: https://example.invalid "t"\r\n',
                1,
            ),
            "bypass_blockquote_refdef_crlf_nextline_dest_ip": (
                "[192].0.2.8\n\n> [192]:\r\n> https://example.invalid\n",
                1,
            ),
            "bypass_blockquote_refdef_ff_title_ip": (
                '[192].0.2.8\n\n> [192]: https://example.invalid "t"\x0c\n',
                1,
            ),
            "bypass_blockquote_refdef_escaped_dquote_user": (
                '[al]ice\n\n> [al]: https://example.invalid "a\\"b"\n',
                1,
            ),
            "bypass_bullet_refdef_escaped_dquote_user": (
                '[al]ice\n\n- [al]: https://example.invalid "a\\"b"\n',
                1,
            ),
            "bypass_ordered_refdef_escaped_dquote_host": (
                '[nod]e01\n\n1. [nod]: https://example.invalid "a\\"b"\n',
                1,
            ),
            "bypass_multiline_label_refdef_escaped_dquote_ip": (
                '[192].0.2.8\n\n[192\n]: https://example.invalid "a\\"b"\n',
                1,
            ),
            "bypass_blockquote_refdef_escaped_dquote_ipv6": (
                '2001:db8:0:0:0:[0:0:]7\n\n> [0:0:]: https://example.invalid "a\\"b"\n',
                1,
            ),
            # BYPASS B: lspan breaks on ')' inside title or balanced parens in destination on line 2 -> line 3 NOT listed, NOT stopped!
            "bypass_lspan_title_rparen_ip": (
                '[192](https://example.invalid\n"note (1)"\n).0.2.8\n',
                3,
            ),
            "bypass_lspan_title_rparen_user": (
                '[al](https://example.invalid\n"note (1)"\n)ice\n',
                3,
            ),
            "bypass_lspan_dest_balanced_parens_ip": (
                "[192](\nhttps://example.invalid/a(1)\n).0.2.8\n",
                3,
            ),
            "bypass_lspan_dest_balanced_parens_user": (
                "[al](\nhttps://example.invalid/a(1)\n)ice\n",
                3,
            ),
            "bypass_lspan_angle_dest_rparen_ip": (
                "[192](\n<https://example.invalid/)>\n).0.2.8\n",
                3,
            ),
            # BYPASS C: HTML5 comment across blank line -> hspan stops at blank line -> closing line 3 NOT listed
            "bypass_hspan_html5_comment_blankline_ip": (
                "192.0.<!--\n\n-->2.8\n",
                3,
            ),
            # BYPASS D: Multiline full reference link label [192][a\nb].0.2.8 + escaped title refdef -> line 2 NOT listed
            "bypass_multiline_fullref_label_ip": (
                '[192][a\nb].0.2.8\n\n> [a b]: https://example.invalid "x\\"y"\n',
                2,
            ),
            # Edge cases for emphasis, backslash, controls, entities
            "edge_empair_cross_line_star": (
                "foo *192.0.\n2.8*\n",
                1,
            ),
            "edge_empair_intraword_underscore": (
                "foo_bar_baz 192_0_2_8\n",
                1,
            ),
            "edge_empair_gfm_tilde": (
                "192.0.~2.8~\n",
                1,
            ),
            "edge_empair_gfm_tilde_crossline": (
                "~192.0.\n2.8~\n",
                1,
            ),
            "edge_backslash_nonpunct": (
                "192.0.\\a2.8\n",
                1,
            ),
            "edge_backslash_eol": (
                "192.0.\\\n2.8\n",
                1,
            ),
            "edge_unicode_cf_zwsp": (
                "192.0.\u200b2.8\n",
                1,
            ),
            "edge_unicode_u0085_nel": (
                "192.0.\u00852.8\n",
                1,
            ),
            "edge_unicode_u2028_ls": (
                "192.0.\u20282.8\n",
                1,
            ),
            "edge_unicode_u2029_ps": (
                "192.0.\u20292.8\n",
                1,
            ),
            "edge_ascii_vt_ff_nul_del": (
                "a\x0bb\nc\x0cd\ne\x00f\ng\x7fh\n",
                1,
            ),
            "edge_html5_bogus_tag": (
                "192.0.<!- x ->2.8\n",
                1,
            ),
            "edge_html5_entity_legacy": (
                "192.0&period;2.8\n",
                1,
            ),
        }

        for name, (txt, target_line) in cases.items():
            res = run_rd_check_and_fmt(rd_path, {"note.txt": txt})
            fl = flines(txt)
            results["cases"][name] = {
                "target_line": target_line,
                "check_rc": res["check_rc"],
                "flines": fl,
                "target_listed": target_line in fl,
                "stopped_or_target_listed": (res["check_rc"] != 0) or (target_line in fl),
                "fx": res["fx"].strip(),
                "fmtn": res["fmtn"],
                "check_stdout": res["check_stdout"].strip(),
            }

        # 2. UCX/PCIe exclusion check
        ucx_cases = {
            "ucx_normal": "[node01:12345:0]: UCX WARN transport error\n",
            "pcie_normal": "[0000:3b:00.0]: PCIe link degraded\n",
            "ucx_single_word_after_colon": "[node01:12345:0]: WARN\n",
            "ucx_two_words_quoted": '[node01:12345:0]: UCX "WARN"\n',
            "refdef_escaped_quote_looks_like_ucx": '> [192]: https://example.invalid "a\\"b"\n',
        }
        for name, line in ucx_cases.items():
            results["ucx_pcie_refdef_tests"][name] = {
                "fxd_match": bool(ns["FXD"].search(line.rstrip("\n"))),
                "flines": flines(line),
            }

        # 3. gbv VIEW tests (line numbering alignment with flines across weird line endings/controls/binary)
        gbv_payloads = {
            "crlf": b"line1\r\nline2 <b>x</b>\r\nline3\r\n",
            "bare_cr": b"line1\rstill1\nline2 `code`\nline3",
            "vt_ff_nel_ls_ps": "line1\x0bmore\nline2\x0cmore\nline3\u0085more\nline4\u2028more\nline5\u2029more\nline6 *a*".encode("utf-8"),
            "nul_and_invalid_utf8": b"line1\x00mid\nline2\xff\xfe\nline3 `ok`",
            "no_trailing_newline": b"ok1\n<b>hit2</b>",
            "hangul_and_bidi": "ok1\n한글 \u202e192.0.2.8\n".encode("utf-8"),
        }
        for name, raw in gbv_payloads.items():
            t = raw.decode("utf-8", "surrogateescape")
            fl = flines(t)
            rc, out, err = run_gbv_view(VIEW, raw, fl)
            out_lines = [ln for ln in out.splitlines() if ln]
            out_nums = [int(ln.split(":", 1)[0]) for ln in out_lines]
            results["gbv_tests"][name] = {
                "flines": fl,
                "gbv_rc": rc,
                "gbv_line_nums": out_nums,
                "aligned": fl == out_nums,
                "gbv_out": out_lines,
                "gbv_err": err,
            }

        # 4. FCAP = 200 truncation hiding a second file completely from 파일:줄 and gbv
        big_file = "".join(f"row {i}\r\n" for i in range(1, 206))
        second_file = "clean\n[192].0.2.8\n\n> [192]: https://example.invalid\n"
        res_fcap = run_rd_check_and_fmt(rd_path, {"01_gb_relax.out": big_file, "zz_note.txt": second_file})
        results["fcap_tests"]["205_lines_hides_second_file"] = {
            "check_rc": res_fcap["check_rc"],
            "fmtn": res_fcap["fmtn"],
            "zz_in_gbv": "gbv zz_note.txt" in res_fcap["fmt_txt"],
            "zz_line_shown": "zz_note.txt:" in res_fcap["fmt_txt"],
            "zz_count_shown": "zz_note.txt " in res_fcap["fmt_txt"],
            "fmt_txt_tail": res_fcap["fmt_txt"].splitlines()[-6:],
        }

        # 5. fbad downgrade disables stripped-form hard-stop across entire file (L1106)
        # 5a: Single \r on line 1 disables <b> IP and home-path hard-stop on line 5
        fbad_simple = "progress 10%\rprogress 100%\nline2\nline3\nline4\n192.0.<b>2.8</b> /home/<b>alice</b>\n"
        res_fbad1 = run_rd_check_and_fmt(rd_path, {"note.txt": fbad_simple})
        # Control without \r on line 1:
        no_fbad = "progress 100%\nline2\nline3\nline4\n192.0.<b>2.8</b> /home/<b>alice</b>\n"
        res_nofbad = run_rd_check_and_fmt(rd_path, {"note.txt": no_fbad})
        # 5b: Combined with 205 \r lines + 3 early guard hits -> line 206 is NOT stopped, NOT in check stdout, NOT in 파일:줄, NOT in gbv!
        fbad_205 = (
            "1.2<b>x</b>\r1\n"
            "3.4<b>x</b>\r2\n"
            "5.6<b>x</b>\r3\n"
            + "".join(f"step {i}\r\n" for i in range(4, 206))
            + "192.0.<b>2.8</b> /home/<b>alice</b>\n"
        )
        res_fbad2 = run_rd_check_and_fmt(rd_path, {"note.txt": fbad_205})
        results["fbad_downgrade_tests"] = {
            "control_no_fbad_check_rc": res_nofbad["check_rc"],
            "control_no_fbad_stdout": res_nofbad["check_stdout"].strip(),
            "with_single_cr_check_rc": res_fbad1["check_rc"],
            "with_single_cr_stdout": res_fbad1["check_stdout"].strip(),
            "with_205_cr_and_3_early_guards": {
                "check_rc": res_fbad2["check_rc"],
                "check_stdout": res_fbad2["check_stdout"].strip(),
                "line_206_in_check": "206" in res_fbad2["check_stdout"],
                "line_206_in_fmt": "206" in res_fbad2["fmt_txt"],
                "fmtn": res_fbad2["fmtn"],
            },
        }

        # 6. collect_<J>.txt exclusion bypass via newline in .EXIT filename (simulated exact L1291 output)
        collect_injected = "\n".join([
            "JOB=510111 gbrlx111 · 회수 2026-12-21T00:00:00Z",
            "RUNNER=현행 실행기 꼴 (receipt · postcheck · pseudo_local)",
            "DONE=RC=0 WALL_S=10",
            "STOPPED=없음",
            "SEAL=SHA256SUMS sha256 " + "0" * 64 + " · sha256sum -c 통과",
            "PP_LOCAL=ok",
            "PP_SOURCE=ok",
            "BOUND=0",
            "TAINTED=없음",
            "EXIT_LEFT=x",
            "[192].0.2.8",
            "",
            "> [192]: https://example.invalid",
            ".EXIT ",
            "SKIPPED=x [192].0.2.8  > [192]: https://example.invalid .EXIT(f) ",
        ]) + "\n"
        res_coll_ip = run_rd_check_and_fmt(rd_path, {"collect_510111.txt": collect_injected})
        collect_injected_user = collect_injected.replace("[192].0.2.8", "[al]ice").replace("> [192]:", "> [al]:")
        res_coll_user = run_rd_check_and_fmt(rd_path, {"collect_510111.txt": collect_injected_user})
        results["collect_exclusion_tests"] = {
            "exit_newline_ip": {
                "check_rc": res_coll_ip["check_rc"],
                "check_stdout": res_coll_ip["check_stdout"].strip(),
                "fmtn": res_coll_ip["fmtn"],
                "fmt_txt": res_coll_ip["fmt_txt"].strip(),
            },
            "exit_newline_user": {
                "check_rc": res_coll_user["check_rc"],
                "check_stdout": res_coll_user["check_stdout"].strip(),
                "fmtn": res_coll_user["fmtn"],
                "fmt_txt": res_coll_user["fmt_txt"].strip(),
            },
        }

    open(OUT_JSON, "w", encoding="utf-8").write(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print("WROTE", OUT_JSON)
    # Print concise summary
    print("=== P2 BYPASSES (not stopped AND target line not listed) ===")
    for k, v in results["cases"].items():
        if not v["stopped_or_target_listed"]:
            print(f"  BYPASS {k}: check_rc={v['check_rc']} flines={v['flines']} target={v['target_line']} fx={v['fx']!r}")
    print("=== P2 GBV ALIGNMENT ===")
    for k, v in results["gbv_tests"].items():
        print(f"  {k}: aligned={v['aligned']} flines={v['flines']} gbv={v['gbv_line_nums']}")
    print("=== P2 FCAP ===")
    print(" ", results["fcap_tests"])
    print("=== P2 FBAD DOWNGRADE ===")
    print("  no_fbad rc:", results["fbad_downgrade_tests"]["control_no_fbad_check_rc"],
          "single_cr rc:", results["fbad_downgrade_tests"]["with_single_cr_check_rc"],
          "205_cr:", results["fbad_downgrade_tests"]["with_205_cr_and_3_early_guards"])
    print("=== P2 COLLECT EXCLUSION ===")
    print(" ", results["collect_exclusion_tests"])

if __name__ == "__main__":
    main()
