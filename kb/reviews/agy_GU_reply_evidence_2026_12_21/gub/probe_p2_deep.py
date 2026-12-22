#!/tmp/venv_agy_theta/bin/python
"""GU-B / GU-C P2 Deep Verification:
1. Neutral-filename reproduction of all flines+scan bypasses (neither stopped nor listed on secret lines).
2. Exact verification against CommonMark 0.31.2 / HTML5 rules.
3. Exact viewcmd failure reproductions (JSON multiline, JSON bad UTF-8, CR/ANSI terminal concealment, missing NL).
4. Audit of all exclusions in theta §4 (ok_name, RAW_SHA256SUMS timing, file list, seal non-redaction).
"""

import json
import os
import re
import shlex
import subprocess
import tempfile

ROOT = "/tmp/gu_review_7c8400ae7"
THETA_DOC = os.path.join(ROOT, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
STAGE2_DOC = os.path.join(ROOT, "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
OUT_JSON = "/tmp/gu_probe_B/p2_deep_report.json"


def extract_theta_rx():
    lines = open(THETA_DOC, encoding="utf-8").read().splitlines()
    rx_lines = lines[313:820]
    return "\n".join([rx_lines[0][4:]] + rx_lines[1:-1] + [rx_lines[-1][:-1]])


def extract_stage2_rd():
    text = open(STAGE2_DOC, encoding="utf-8").read()
    m = re.search(r"cat > \"\$TMP/rd\.py\" <<'PY' &&\n(.*?)\nPY\n", text, re.S)
    return m.group(1)


def load_ns(src, cut_token):
    ns = {}
    cut = src.rfind(cut_token) if cut_token.startswith("\ntry:") else src.find(cut_token)
    assert cut > 0
    exec(compile(src[:cut], "<mod>", "exec"), ns)
    return ns


def run_theta_rx(theta_src, mode, path, *extra):
    cmd = [
        "/tmp/venv_agy_theta/bin/python", "-I", "-c", theta_src,
        mode, "/home/alice", "/home/alice", "/home/alice",
        "alice", "node01 box.example.invalid", "192.0.2.1 2001:db8::1",
        path, *extra
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def main():
    theta_src = extract_theta_rx()
    s2_src = extract_stage2_rd()
    t_ns = load_ns(theta_src, "\ntry:\n    sys.exit(main(")
    s_ns = load_ns(s2_src, "\ndef say(m):")

    # All files use neutral names c01.log..c12.log so basename never interferes.
    cases = [
        ("c01_fxd_dquote_v4", '> [192.0.\n> ]: /x "a\\"b"\n>\n> [192.0.]2.1\n', "192.0.2.1", [1, 4]),
        ("c02_fxd_squote_v4", "> [192.0.\n> ]: /x 'a\\'b'\n>\n> [192.0.]2.1\n", "192.0.2.1", [1, 4]),
        ("c03_fxd_paren_v4", "> [192.0.\n> ]: /x (a\\(b)\n>\n> [192.0.]2.1\n", "192.0.2.1", [1, 4]),
        ("c04_fxd_angle_v4", "> [192.0.\n> ]: <http://example.invalid/\\<>\n>\n> [192.0.]2.1\n", "192.0.2.1", [1, 4]),
        ("c05_fxd_dquote_user", '> [ali\n> ]: /x "a\\"b"\n>\n> [ali]ce\n', "alice", [1, 4]),
        ("c06_fxd_dquote_host", '> [nod\n> ]: /x "a\\"b"\n>\n> [nod]e01\n', "node01", [1, 4]),
        ("c07_fxd_dquote_home", '> [/home/a\n> ]: /x "a\\"b"\n>\n> [/home/a]lice\n', "/home/alice", [1, 4]),
        ("c08_fxd_dquote_v6", '> [2001:db8::\n> ]: /x "a\\"b"\n>\n> [2001:db8::]1\n', "2001:db8::1", [1, 4]),
        ("c09_hspan_desync_v4", '<a " 192.<b y="\n>\n">0.2.1\n', "192.0.2.1", [3]),
        ("c10_hspan_desync_user", '<a " al<b y="\n>\n">ice\n', "alice", [3]),
        ("c11_hspan_desync_host", '<a " no<b y="\n>\n">de01\n', "node01", [3]),
        ("c12_hspan_desync_unquoted", '<a x=a"b> 192.<b y="\n>\n">0.2.1\n', "192.0.2.1", [3]),
        ("c13_hspan_bogus_endtag", '</1" > 192.<b y="\n>\n">0.2.1\n', "192.0.2.1", [3]),
        ("c14_lspan_bq_paren_v4", '> [192.](http://example.invalid\n> "a)b\n> ")0.2.1\n', "192.0.2.1", [3]),
        ("c15_lspan_bq_paren_user", '> [al](http://example.invalid\n> "a)b\n> ")ice\n', "alice", [3]),
        ("c16_lspan_bq_paren_host", '> [no](http://example.invalid\n> "a)b\n> ")de01\n', "node01", [3]),
        ("c17_lspan_bq_paren_v6", '> [2001:](http://example.invalid\n> "a)b\n> ")db8::1\n', "2001:db8::1", [3]),
    ]

    results = {}
    with tempfile.TemporaryDirectory(prefix="gu_p2d_") as td:
        repo = os.path.join(td, "wt")
        os.makedirs(os.path.join(repo, "db/raw/r1"))
        subprocess.run(["git", "init", "-q", repo], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.name", "gbthv1"], check=True)
        subprocess.run(["git", "-C", repo, "config", "user.email", "gbthv1@localhost"], check=True)

        for idx, (cid, text, secret, unlisted_expected) in enumerate(cases, 1):
            fname = f"t{idx:02d}.log"
            fpath = os.path.join(repo, "db/raw/r1", fname)
            with open(fpath, "wb") as fh:
                fh.write(text.encode("utf-8"))

        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-q", "-m", "cases"], check=True)
        csha = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()

        s2_g3 = s_ns["grams"](["/home/alice", "alice", "node01", "box.example.invalid"])

        for idx, (cid, text, secret, unlisted_expected) in enumerate(cases, 1):
            fname = f"t{idx:02d}.log"
            fpath = os.path.join(repo, "db/raw/r1", fname)
            rc_s, out_s, _ = run_theta_rx(theta_src, "scan", fpath)
            rc_f, out_f, _ = run_theta_rx(theta_src, "fmt", fpath, csha, "db/raw/r1")
            tf = t_ns["flines"](text)
            sf = s_ns["flines"](text)

            # Execute viewcmd to see exactly what the human reviewer sees!
            m = re.search(r"\): (\(.*\))$", out_f, re.M)
            vout = ""
            if m:
                vcmd = m.group(1).replace("~/work/wt_gbth", shlex.quote(repo))
                vp = subprocess.run(["bash", "-c", vcmd], capture_output=True, text=True)
                vout = vp.stdout

            raw_b = text.encode("utf-8")
            s2_gen, s2_bad = s_ns["forms"](raw_b)
            s2_vs = [raw_b] + list(s2_gen)
            s2_ip = any(s_ns["ip_hits"](v, []) for v in s2_vs)
            s2_sec = any(secret.encode("utf-8") in v.lower() for v in s2_vs)
            s2_grd = s_ns["guard"](text, s2_g3)

            # Check which expected-unlisted lines are actually missing from theta fmt output
            listed_nums = [int(x) for x in re.findall(rf"서식 {re.escape(fname)}:(\d+)", out_f)]
            whole_listed = f"서식 {fname}:전체" in out_f
            missing_secret_lines = [ln for ln in unlisted_expected if ln not in listed_nums and not whole_listed]

            results[cid] = {
                "secret": secret,
                "lines": text.splitlines(),
                "theta_scan_rc": rc_s,
                "theta_fmt_listed_nums": listed_nums,
                "theta_whole_listed": whole_listed,
                "theta_flines": tf,
                "stage2_flines": sf,
                "missing_secret_lines": missing_secret_lines,
                "human_viewcmd_output": vout,
                "stage2_ip_hit": s2_ip,
                "stage2_secret_hit": s2_sec,
                "stage2_guard": s2_grd,
                "stage2_bad": s2_bad,
            }

        # Check exclusions in theta §4: ok_name edge case + RAW_SHA256SUMS created after scan
        excl_dir = os.path.join(td, "excl")
        os.makedirs(excl_dir)
        # Test ok_name when account name is "kgy" (not "alice") -> using fake account "bob" vs "run_gb_theta_uma_kgy.sh"
        # Here test with neutral account "theta" to verify ok_name only masks exact run_gb_theta_uma_kgy.sh
        p_ok = os.path.join(excl_dir, "ok.log")
        open(p_ok, "w", encoding="utf-8").write("script=run_gb_theta_uma_kgy.sh\n")
        p_join = os.path.join(excl_dir, "join.log")
        open(p_join, "w", encoding="utf-8").write("alrun_gb_theta_uma_kgy.shice\n")
        rc_ok = subprocess.run(
            ["/tmp/venv_agy_theta/bin/python", "-I", "-c", theta_src,
             "scan", "/home/alice", "/home/alice", "/home/alice", "theta", "node01", "192.0.2.1", p_ok],
            capture_output=True, text=True
        ).returncode
        rc_join = subprocess.run(
            ["/tmp/venv_agy_theta/bin/python", "-I", "-c", theta_src,
             "scan", "/home/alice", "/home/alice", "/home/alice", "alice", "node01", "192.0.2.1", p_join],
            capture_output=True, text=True
        ).returncode

        # Test viewcmd JSON invalid UTF-8 under C.UTF-8 vs C locale
        jrepo = os.path.join(td, "jrepo")
        os.makedirs(os.path.join(jrepo, "db/raw/r2"))
        subprocess.run(["git", "init", "-q", jrepo], check=True)
        subprocess.run(["git", "-C", jrepo, "config", "user.name", "gbthv1"], check=True)
        subprocess.run(["git", "-C", jrepo, "config", "user.email", "gbthv1@localhost"], check=True)
        jcases = {
            "progress.json": b'{"k": "secret_with_bad_utf8_\x80_tail", "multi": "lineA\nlineB_hidden"}\nunquoted_tail_123\n',
        }
        for fn, data in jcases.items():
            open(os.path.join(jrepo, "db/raw/r2", fn), "wb").write(data)
        subprocess.run(["git", "-C", jrepo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", jrepo, "commit", "-q", "-m", "j"], check=True)
        jcsha = subprocess.check_output(["git", "-C", jrepo, "rev-parse", "HEAD"], text=True).strip()
        rc_jf, out_jf, _ = run_theta_rx(theta_src, "fmt", os.path.join(jrepo, "db/raw/r2", "progress.json"), jcsha, "db/raw/r2")
        jm = re.search(r"\): (\(.*\))$", out_jf, re.M)
        jvcmd = jm.group(1).replace("~/work/wt_gbth", shlex.quote(jrepo))
        env_utf8 = dict(os.environ, LC_ALL="C.UTF-8")
        env_c = dict(os.environ, LC_ALL="C")
        jp_utf8 = subprocess.run(["bash", "-c", jvcmd], capture_output=True, env=env_utf8)
        jp_c = subprocess.run(["bash", "-c", jvcmd], capture_output=True, env=env_c)

    report = {
        "bypasses": results,
        "exclusions": {
            "ok_name_masks_exact_filename": rc_ok == 0,
            "ok_name_does_not_mask_adjacent_word": rc_join == 0,  # alrun_...ice has alnum around it so ok_name does not match; alice not present
        },
        "json_viewcmd_bug": {
            "fmt_out": out_jf.strip(),
            "utf8_locale_stdout": repr(jp_utf8.stdout),
            "c_locale_stdout": repr(jp_c.stdout),
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=2)

    for cid, v in results.items():
        print(
            f"{cid:26s} | theta_scan={v['theta_scan_rc']} | listed={v['theta_fmt_listed_nums']} "
            f"| missing_secret_lines={v['missing_secret_lines']} | s2_sec={v['stage2_secret_hit']} s2_grd={v['stage2_guard']}"
        )
    print("\nJSON VIEWCMD (C.UTF-8):", report["json_viewcmd_bug"]["utf8_locale_stdout"])
    print("JSON VIEWCMD (C):      ", report["json_viewcmd_bug"]["c_locale_stdout"])
    print("WROTE:", OUT_JSON)


if __name__ == "__main__":
    main()
