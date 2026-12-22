#!/usr/bin/env python3
"""GU-A Stage-2 Follow-up Verification Probe:
1. P1: two DISTINCT parents + 0 parents (root commit) + GIT_DIR on collection v2 + GIT_WORK_TREE on both.
2. P2: flat (no-slash) .EXIT newline injection at depth 1 & depth 2; zero-newline cross-line collect_<J>.txt link split;
   fbad L1106 + FCAP=200 verifying exact absence of 'note.txt:206' from 파일:줄 and gbv.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, "/tmp/gu_probe_A")
import _gu_harness as H

OUT_JSON = "/tmp/gu_probe_A/probe_verify_edge.json"
DST_111 = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_510111"
CR_111 = "refs/gbrlx/collect/gbrlx111_510111"

def git(sb, repo, *args, input_bytes=None, extra_env=None):
    env = dict(sb["env"])
    if extra_env:
        env.update(extra_env)
    kw = {"input": input_bytes} if input_bytes is not None else {"stdin": subprocess.DEVNULL}
    return subprocess.run([sb["git"], "-C", repo, *args], env=env, capture_output=True, timeout=30, **kw)

def commit_tree_custom(sb, repo, tree, parents, msg):
    env = {
        "GIT_AUTHOR_NAME": "ibb", "GIT_AUTHOR_EMAIL": "ibb@localhost",
        "GIT_COMMITTER_NAME": "ibb", "GIT_COMMITTER_EMAIL": "ibb@localhost",
    }
    args = ["commit-tree", tree]
    for p in parents:
        args += ["-p", p]
    r = git(sb, repo, *args, input_bytes=(msg + "\n").encode("utf-8"), extra_env=env)
    assert r.returncode == 0, r.stder
    return r.stdout.decode().strip()

def main():
    coll, push, rd_py = H.extract_blocks()
    res = {}

    # 1a. Two DISTINCT parents & 0 parents (root commit) in push block
    for kind in ("two_distinct_parents", "zero_parents"):
        with tempfile.TemporaryDirectory(prefix=f"guve_{kind}_") as td:
            sb = H.make_sandbox(td)
            rc_c, out_c, _ = H.run_bash(H.patch_coll(coll), sb["env"])
            assert rc_c == 0
            d = H.parse_digest(out_c)
            c = git(sb, sb["main"], "rev-parse", CR_111).stdout.decode().strip()
            p = git(sb, sb["main"], "rev-parse", f"{c}^1").stdout.decode().strip()
            tr = git(sb, sb["main"], "rev-parse", f"{c}^{{tree}}").stdout.decode().strip()
            msg = git(sb, sb["main"], "cat-file", "commit", c).stdout.decode().split("\n\n", 1)[1].rstrip("\n")
            if kind == "two_distinct_parents":
                p2 = commit_tree_custom(sb, sb["main"], git(sb, sb["main"], "rev-parse", f"{p}^{{tree}}").stdout.decode().strip(), [], "other root")
                fc = commit_tree_custom(sb, sb["main"], tr, [p, p2], msg)
            else:
                fc = commit_tree_custom(sb, sb["main"], tr, [], msg)
            git(sb, sb["main"], "update-ref", CR_111, fc)
            rc_p, out_p, _ = H.run_bash(H.patch_push(push, d=d), sb["env"])
            orig = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
            res[kind] = {"rc": rc_p, "pushed": orig == fc, "out_tail": out_p.splitlines()[-2:]}

    # 1b. GIT_DIR and GIT_WORK_TREE on collection v2 & push block
    with tempfile.TemporaryDirectory(prefix="guve_gd_coll_") as td:
        sb = H.make_sandbox(td)
        evil_orig = os.path.join(td, "evil_origin.git")
        evil_main = os.path.join(td, "evil_main")
        shutil.copytree(sb["origin"], evil_orig)
        shutil.copytree(sb["main"], evil_main)
        git(sb, evil_main, "remote", "set-url", "origin", evil_orig)
        env_gd = dict(sb["env"], GIT_DIR=os.path.join(evil_main, ".git"))
        rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), env_gd)
        in_evil = git(sb, evil_main, "rev-parse", "--verify", "-q", CR_111).returncode == 0
        in_real = git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode == 0
        res["env_GIT_DIR_coll"] = {"rc": rc_c, "cr_in_evil": in_evil, "cr_in_real": in_real, "out_tail": out_c.splitlines()[-2:]}

    with tempfile.TemporaryDirectory(prefix="guve_gwt_") as td:
        sb = H.make_sandbox(td)
        wt_dir = os.path.join(td, "other_wt")
        os.makedirs(wt_dir)
        env_wt = dict(sb["env"], GIT_WORK_TREE=wt_dir)
        rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), env_wt)
        res["env_GIT_WORK_TREE_coll"] = {"rc": rc_c, "out_tail": out_c.splitlines()[-2:], "err_tail": err_c.splitlines()[-2:]}

    # 2a. Flat (no-slash) .EXIT newline injection at depth 1 and depth 2
    for kind, fname in [
        ("flat_exit_newline_ip", "x\n[192].0.2.8\n\n> [192]: example.invalid\n.EXIT"),
        ("flat_exit_newline_user", "x\n[al]ice\n\n> [al]: example.invalid\n.EXIT"),
        ("depth2_exit_newline_ip", "sub_dir/x\n[192].0.2.8\n\n> [192]: example.invalid\n.EXIT"),
    ]:
        with tempfile.TemporaryDirectory(prefix=f"guve_{kind}_") as td:
            sb = H.make_sandbox(td, extra_files={fname: b""})
            rc_c, out_c, _ = H.run_bash(H.patch_coll(coll), sb["env"])
            d = H.parse_digest(out_c)
            rc_p, out_p, _ = H.run_bash(H.patch_push(push, d=d), sb["env"]) if rc_c == 0 and d else (None, "", "")
            pushed_collect = subprocess.check_output(
                [sb["git"], "-C", sb["origin"], "show", f"refs/heads/{H.BR}:{DST_111}/collect_510111.txt"], text=True
            ) if rc_p == 0 else ""
            res[kind] = {
                "coll_rc": rc_c, "fmt_empty": "서식 목록 비었음" in out_c, "push_rc": rc_p,
                "collect_exit_and_skipped": pushed_collect.splitlines()[9:],
            }

    # 2b. ZERO-newline cross-line link split inside collect_<J>.txt (EXIT_LEFT + SKIPPED)
    with tempfile.TemporaryDirectory(prefix="guve_zero_nl_collect_") as td:
        sb = H.make_sandbox(td, extra_files={'s/[al](example.invalid "a.EXIT': b""})
        os.makedirs(os.path.join(sb["jd"], '")ice'))
        rc_c, out_c, _ = H.run_bash(H.patch_coll(coll), sb["env"])
        d = H.parse_digest(out_c)
        rc_p, out_p, _ = H.run_bash(H.patch_push(push, d=d), sb["env"]) if rc_c == 0 and d else (None, "", "")
        pushed_collect = subprocess.check_output(
            [sb["git"], "-C", sb["origin"], "show", f"refs/heads/{H.BR}:{DST_111}/collect_510111.txt"], text=True
        ) if rc_p == 0 else ""
        # Check whether line 11 (SKIPPED=) is listed in fmt output!
        res["zero_newline_collect_crossline_link"] = {
            "coll_rc": rc_c, "push_rc": rc_p,
            "line10_listed": "collect_510111.txt:10" in out_c,
            "line11_listed": "collect_510111.txt:11" in out_c,
            "collect_tail": pushed_collect.splitlines()[9:],
            "fmt_lines": [ln for ln in out_c.splitlines() if "서식 목록" in ln or "파일:줄" in ln or "gbv " in ln],
        }

    # 2c. fbad L1106 + FCAP=200 exact check of 'note.txt:206' absence
    with tempfile.TemporaryDirectory(prefix="guve_fbad206_") as td:
        rd_p = os.path.join(td, "rd.py")
        open(rd_p, "w", encoding="utf-8").write(rd_py)
        g = os.path.join(td, "g"); os.makedirs(g)
        leak_line = "192.0.<b>2.8</b> al<b>ice</b> nod<b>e01</b> 192.0.\x1b[31m2.8\x1b[0m\n"
        big = (
            "1.2<b>x</b>\r1\n3.4<b>x</b>\r2\n5.6<b>x</b>\r3\n"
            + "".join(f"step {i}\r100%\n" for i in range(4, 206))
            + leak_line
        )
        open(os.path.join(g, "note.txt"), "wb").write(big.encode("utf-8"))
        env = dict(os.environ, HOME="/home/alice")
        pc = subprocess.run(["python3", "-I", rd_p, "check", "gbrlx111_510111", g, "alice", "/home/alice", "node01.box.example.invalid"],
                            capture_output=True, text=True, env=env)
        pf = subprocess.run(["python3", "-I", rd_p, "fmt", g, "gbrlx111_510111", os.path.join(td, "fx"),
                             os.path.join(td, "fmt.txt"), CR_111, DST_111],
                            capture_output=True, text=True, env=env)
        fmt_txt = open(os.path.join(td, "fmt.txt"), encoding="utf-8").read()
        gbv_lines = [ln for ln in fmt_txt.splitlines() if ln.strip().startswith("gbv ")]
        res["fbad_l1106_plus_fcap200"] = {
            "check_rc": pc.returncode,
            "note_206_in_check_out": "note.txt:206" in pc.stdout,
            "note_206_in_fmt_file_line": "note.txt:206" in fmt_txt,
            "206_in_gbv_args": any(" 206" in ln for ln in gbv_lines),
            "file_count_line": [ln for ln in fmt_txt.splitlines() if "파일별" in ln],
        }

    # Check repo cleanliness
    res["review_checkout_status"] = subprocess.check_output(["git", "-C", H.REPO, "status", "--porcelain"], text=True)

    open(OUT_JSON, "w", encoding="utf-8").write(json.dumps(res, ensure_ascii=False, indent=2) + "\n")
    print("WROTE", OUT_JSON)
    for k, v in res.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
