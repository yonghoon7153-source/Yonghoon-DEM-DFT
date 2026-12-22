#!/usr/bin/env python3
"""GU-A Stage-2 Probe P2 E2E:
1. End-to-end reproduction of collect_<J>.txt exclusion bypass via newline in .EXIT filename (0 format lines, check rc=0, pushes to origin!).
2. Clean proof of L1106 fbad downgrade disabling stripped-form hard-stop across an entire file (192.0.<b>2.8</b>, al<b>ice</b>, ANSI-split IP), and combined with FCAP=200 + 3 early guard hits.
"""
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, "/tmp/gu_probe_A")
import _gu_harness as H

OUT_JSON = "/tmp/gu_probe_A/probe_p2_e2e.json"
DST_111 = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_510111"

def main():
    coll, push, rd_py = H.extract_blocks()
    results = {}

    # 1. End-to-end .EXIT newline injection into collect_510111.txt -> 0 format lines, check rc=0, push succeeds!
    for kind, fname in [
        ("exit_newline_ip", "x\n[192].0.2.8\n\n> [192]: https://example.invalid\n.EXIT"),
        ("exit_newline_user", "x\n[al]ice\n\n> [al]: https://example.invalid\n.EXIT"),
        ("subdir_exit_newline_ip", "sub_dir/x\n[192].0.2.8\n\n> [192]: https://example.invalid\n.EXIT"),
    ]:
        with tempfile.TemporaryDirectory(prefix=f"gup2e2e_{kind}_") as td:
            sb = H.make_sandbox(td, extra_files={fname: b""})
            rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), sb["env"])
            d = H.parse_digest(out_c)
            rc_p, out_p, err_p = (None, "", "")
            pushed_collect = ""
            if rc_c == 0 and d:
                rc_p, out_p, err_p = H.run_bash(H.patch_push(push, d=d), sb["env"])
                if rc_p == 0:
                    pushed_collect = subprocess.check_output(
                        [sb["git"], "-C", sb["origin"], "show", f"refs/heads/{H.BR}:{DST_111}/collect_510111.txt"],
                        text=True,
                    )
            results[kind] = {
                "coll_rc": rc_c,
                "fmt_empty": "서식 목록 비었음" in out_c,
                "push_rc": rc_p,
                "pushed_collect_lines": pushed_collect.splitlines(),
                "coll_tail": out_c.splitlines()[-6:],
            }

    # 2. Clean L1106 fbad downgrade test (no literal 'alice', only stripped-form leaks: 192.0.<b>2.8</b>, al<b>ice</b>, ANSI IP)
    with tempfile.TemporaryDirectory(prefix="gup2_fbad_") as td:
        rd_path = os.path.join(td, "rd.py")
        open(rd_path, "w", encoding="utf-8").write(rd_py)

        def run_check_fmt(content):
            with tempfile.TemporaryDirectory(prefix="gup2f_") as sub:
                g = os.path.join(sub, "g")
                os.makedirs(g)
                open(os.path.join(g, "note.txt"), "wb").write(content.encode("utf-8"))
                env = dict(os.environ, HOME="/home/alice")
                pc = subprocess.run(["python3", "-I", rd_path, "check", "gbrlx111_510111", g, "alice", "/home/alice", "node01.box.example.invalid"],
                                    capture_output=True, text=True, env=env)
                pf = subprocess.run(["python3", "-I", rd_path, "fmt", g, "gbrlx111_510111", os.path.join(sub, "fx"),
                                     os.path.join(sub, "fmt.txt"), "refs/gbrlx/collect/gbrlx111_510111", DST_111],
                                    capture_output=True, text=True, env=env)
                fmt_txt = open(os.path.join(sub, "fmt.txt"), encoding="utf-8").read()
                return pc.returncode, pc.stdout.strip(), fmt_txt

        leak_line = "192.0.<b>2.8</b> al<b>ice</b> nod<b>e01</b> 192.0.\x1b[31m2.8\x1b[0m\n"
        rc0, out0, _ = run_check_fmt("ok\n" + leak_line)
        rc1, out1, fmt1 = run_check_fmt("progress 10%\rprogress 100%\n" + leak_line)
        # Combined with 205 \r lines and 3 early guard hits -> leak on line 206 is NOT stopped, NOT in check stdout, NOT in 파일:줄, NOT in gbv!
        big = (
            "1.2<b>x</b>\r1\n"
            "3.4<b>x</b>\r2\n"
            "5.6<b>x</b>\r3\n"
            + "".join(f"step {i}\r100%\n" for i in range(4, 206))
            + leak_line
        )
        rc2, out2, fmt2 = run_check_fmt(big)
        results["fbad_l1106_clean"] = {
            "control_no_fbad_rc": rc0,
            "control_no_fbad_out": out0,
            "with_single_cr_rc": rc1,
            "with_single_cr_out": out1,
            "with_205_cr_and_3_early_guards": {
                "check_rc": rc2,
                "check_out": out2,
                "line_206_in_check_out": "206" in out2,
                "line_206_in_fmt_txt": "206" in fmt2,
            },
        }

    open(OUT_JSON, "w", encoding="utf-8").write(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print("WROTE", OUT_JSON)
    for k, v in results.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
