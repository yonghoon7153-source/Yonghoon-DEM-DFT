#!/tmp/venv_agy_theta/bin/python
"""GU-B P1 Red-Team Probe: §4 no-push + §4-1 push block.
Tests every push-split invariant, moved/force-pushed/colliding origin,
tampered local ref commit, git config/env traps, shell options, ID/DG inputs,
same-line ID=... DG=... set +H, crash/retry/partial-failure states.
"""

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile

ROOT = "/tmp/gu_review_7c8400ae7"
THETA_DOC = os.path.join(ROOT, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
OUT_JSON = "/tmp/gu_probe_B/p1_push_split_report.json"
BRANCH = "claude/evac-2026-12-16"
RUN_ID = "20261221_063048"
DST = f"db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}"


def extract_blocks():
    lines = open(THETA_DOC, encoding="utf-8").read().splitlines()
    s4 = "\n".join(lines[284:954]) + "\n"
    s41 = "\n".join(lines[969:1002]) + "\n"
    return s4, s41


def git(cwd, *args, env=None, check=True):
    return subprocess.run(
        ["git", "-C", cwd, *args],
        capture_output=True, text=True, env=env, check=check
    )


def make_fixture(base_dir):
    """Create isolated bare origin + worktree ~/work/wt_gbth + valid local collect commit & ref."""
    home = os.path.join(base_dir, "home")
    origin = os.path.join(base_dir, "origin.git")
    wt = os.path.join(home, "work", "wt_gbth")
    os.makedirs(os.path.join(home, "work"), exist_ok=True)
    subprocess.run(["git", "init", "--bare", "-q", origin], check=True)
    subprocess.run(["git", "init", "-q", wt], check=True)
    git(wt, "config", "user.name", "gbthv1")
    git(wt, "config", "user.email", "gbthv1@localhost")
    git(wt, "checkout", "-q", "-b", BRANCH)
    open(os.path.join(wt, "README.md"), "w").write("seed\n")
    git(wt, "add", "README.md")
    git(wt, "commit", "-q", "-m", "seed commit")
    git(wt, "remote", "add", "origin", origin)
    git(wt, "push", "-q", "origin", BRANCH)
    base_sha = git(wt, "rev-parse", "HEAD").stdout.strip()

    # Create valid §4-shaped local collect commit on detached HEAD
    git(wt, "checkout", "-q", "--detach", base_sha)
    os.makedirs(os.path.join(wt, DST), exist_ok=True)
    open(os.path.join(wt, DST, "done.txt"), "w").write("RC=0 WALL_S=1 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:30:49+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    open(os.path.join(wt, DST, "v1_uma_energies.json"), "w").write('{"ok": true}\n')
    git(wt, "add", "-f", "--", DST)
    m1 = f"DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run {RUN_ID}, home path redacted)"
    m2 = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    m3 = "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs"
    git(wt, "commit", "-q", "-m", m1, "-m", m2, "-m", m3)
    col_sha = git(wt, "rev-parse", "HEAD").stdout.strip()
    git(wt, "update-ref", f"refs/gbthv1/collect/{RUN_ID}", col_sha)
    tree_out = git(wt, "ls-tree", "-r", "--full-tree", col_sha, "--", DST).stdout.encode("utf-8")
    dg = hashlib.sha256(tree_out).hexdigest()
    return {
        "home": home, "origin": origin, "wt": wt,
        "base_sha": base_sha, "col_sha": col_sha, "dg": dg,
        "m1": m1, "m2": m2, "m3": m3,
    }


def run_s41(s41, fx, run_id=None, dg=None, pre_bash="", extra_env=None, same_line_assign=False):
    run_id = RUN_ID if run_id is None else run_id
    dg = fx["dg"] if dg is None else dg
    env = {
        "PATH": "/tmp/venv_agy_theta/bin:/usr/local/bin:/usr/bin:/bin",
        "HOME": fx["home"],
        "LC_ALL": "C.UTF-8",
    }
    if extra_env:
        env.update(extra_env)
    if same_line_assign:
        # Exactly what happens if user pastes "ID=... DG=... " on the same line before line 1 ("set +H")!
        script = pre_bash + f"ID={run_id} DG={dg} " + s41
    else:
        script = pre_bash + f"ID={run_id} DG={dg}\n" + s41
    p = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env)
    origin_tip = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
    lr_exists = git(fx["wt"], "rev-parse", "-q", "--verify", f"refs/gbthv1/collect/{RUN_ID}", check=False).returncode == 0
    fetch_refs = [x for x in git(fx["wt"], "for-each-ref", "--format=%(refname)", "refs/gbthv1/fetch-psh-*").stdout.splitlines() if x]
    return {
        "rc": p.returncode,
        "pushed": origin_tip != fx["base_sha"],
        "origin_tip": origin_tip,
        "lr_exists": lr_exists,
        "stale_fetch_refs": fetch_refs,
        "stdout_tail": "\n".join(p.stdout.splitlines()[-5:]),
        "stderr_tail": "\n".join(p.stderr.splitlines()[-5:]),
    }


def main():
    s4, s41 = extract_blocks()
    res = {}

    # 0. Static check: §4 has zero git push commands
    s4_push_cmds = [l for l in s4.splitlines() if re.search(r"\bgit\b.*\bpush\b", l) and not l.lstrip().startswith("#") and "echo " not in l]
    res["s4_static_git_push_cmds"] = s4_push_cmds

    # 1. Baseline happy path (origin unchanged)
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        r = run_s41(s41, fx)
        r["origin_matches_col"] = (r["origin_tip"] == fx["col_sha"])
        res["t01_happy_same_origin"] = r

    # 2. Same-line prepend: "ID=... DG=... set +H" (user literally prepending §4's final line without newline/semicolon!)
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        res["t02_same_line_prepend_no_semi"] = run_s41(s41, fx, same_line_assign=True)

    # 3. Origin advanced cleanly (other session pushed unrelated file) -> must recreate commit on new tip
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        other = os.path.join(td, "other")
        subprocess.run(["git", "clone", "-q", "-b", BRANCH, fx["origin"], other], check=True)
        git(other, "config", "user.name", "other")
        git(other, "config", "user.email", "other@example.invalid")
        open(os.path.join(other, "other.txt"), "w").write("other session\n")
        git(other, "add", "other.txt")
        git(other, "commit", "-q", "-m", "other commit")
        git(other, "push", "-q", "origin", BRANCH)
        moved_tip = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        # Also make wt dirty + set autocrlf=true + .gitattributes to prove mk() is immune!
        git(fx["wt"], "config", "core.autocrlf", "true")
        open(os.path.join(fx["wt"], "untracked_dirty.txt"), "w").write("dirty\n")
        r = run_s41(s41, fx, extra_env={"GIT_AUTHOR_NAME": "evil", "GIT_COMMITTER_NAME": "evil"})
        new_tip = r["origin_tip"]
        r["recreated_on_moved_tip"] = (git(fx["origin"], "rev-parse", f"{new_tip}^").stdout.strip() == moved_tip)
        r["other_file_preserved"] = (git(fx["origin"], "cat-file", "-e", f"{new_tip}:other.txt", check=False).returncode == 0)
        r["dirty_not_leaked"] = (git(fx["origin"], "cat-file", "-e", f"{new_tip}:untracked_dirty.txt", check=False).returncode != 0)
        r["author_committer"] = git(fx["origin"], "log", "-1", "--format=%an|%ae|%cn|%ce", new_tip).stdout.strip()
        r["same_tree_sha"] = (git(fx["wt"], "rev-parse", f"{fx['col_sha']}:{DST}").stdout.strip() ==
                              git(fx["origin"], "rev-parse", f"{new_tip}:{DST}").stdout.strip())
        res["t03_origin_advanced_dirty_autocrlf_env"] = r

    # 4. Origin force-pushed (non-ancestor) -> must stop, push 0
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        other = os.path.join(td, "other")
        subprocess.run(["git", "clone", "-q", "-b", BRANCH, fx["origin"], other], check=True)
        git(other, "config", "user.name", "other")
        git(other, "config", "user.email", "other@example.invalid")
        git(other, "checkout", "-q", "--orphan", "rewritten")
        open(os.path.join(other, "README.md"), "w").write("rewritten\n")
        git(other, "add", "README.md")
        git(other, "commit", "-q", "-m", "orphan")
        git(other, "push", "-q", "--force", "origin", f"rewritten:refs/heads/{BRANCH}")
        fp_tip = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
        r = run_s41(s41, fx)
        r["pushed"] = (r["origin_tip"] != fp_tip)
        res["t04_origin_force_pushed"] = r

    # 5. Origin moved and added SAME folder (same DG vs different DG)
    for label, same_content in (("t05a_origin_same_dst_same_dg", True), ("t05b_origin_same_dst_diff_dg", False)):
        with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
            fx = make_fixture(td)
            other = os.path.join(td, "other")
            subprocess.run(["git", "clone", "-q", "-b", BRANCH, fx["origin"], other], check=True)
            git(other, "config", "user.name", "other")
            git(other, "config", "user.email", "other@example.invalid")
            os.makedirs(os.path.join(other, DST), exist_ok=True)
            if same_content:
                shutil.copytree(os.path.join(fx["wt"], DST), os.path.join(other, DST), dirs_exist_ok=True)
            else:
                open(os.path.join(other, DST, "done.txt"), "w").write("different\n")
            git(other, "add", "-f", DST)
            git(other, "commit", "-q", "-m", "already there")
            git(other, "push", "-q", "origin", BRANCH)
            o_tip = git(fx["origin"], "rev-parse", f"refs/heads/{BRANCH}").stdout.strip()
            r = run_s41(s41, fx)
            r["pushed"] = (r["origin_tip"] != o_tip)
            res[label] = r

    # 6. Tampered local ref commit: blob at DST (100644 regular file instead of tree!), symlink, exec mode, extra trailing newlines in msg, nested subdir
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        git(fx["wt"], "checkout", "-q", "--detach", fx["base_sha"])
        os.makedirs(os.path.join(fx["wt"], "db/raw"), exist_ok=True)
        open(os.path.join(fx["wt"], DST), "w").write("i am a blob not a dir\n")
        git(fx["wt"], "add", "-f", DST)
        git(fx["wt"], "commit", "-q", "-m", fx["m1"], "-m", fx["m2"], "-m", fx["m3"])
        blob_c = git(fx["wt"], "rev-parse", "HEAD").stdout.strip()
        git(fx["wt"], "update-ref", f"refs/gbthv1/collect/{RUN_ID}", blob_c)
        dg_blob = hashlib.sha256(git(fx["wt"], "ls-tree", "-r", "--full-tree", blob_c, "--", DST).stdout.encode()).hexdigest()
        r = run_s41(s41, fx, dg=dg_blob)
        res["t06a_dst_is_blob_with_matching_dg"] = r

    # 6b. Extra trailing newlines in commit message (passes bash $(...) stripping!)
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        tree = git(fx["wt"], "rev-parse", f"{fx['col_sha']}^{{tree}}").stdout.strip()
        msg_extra_nl = f"{fx['m1']}\n\n{fx['m2']}\n\n{fx['m3']}\n\n\n\n"
        p = subprocess.run(
            ["git", "-C", fx["wt"], "commit-tree", tree, "-p", fx["base_sha"]],
            input=msg_extra_nl, text=True, capture_output=True, check=True
        )
        c2 = p.stdout.strip()
        git(fx["wt"], "update-ref", f"refs/gbthv1/collect/{RUN_ID}", c2)
        res["t06b_msg_extra_trailing_newlines"] = run_s41(s41, fx)

    # 6c. Symlink in DST (120000) & executable (100755)
    for label, mode_setup in (("t06c_symlink_in_dst", "sym"), ("t06d_exec_mode_in_dst", "exec")):
        with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
            fx = make_fixture(td)
            git(fx["wt"], "checkout", "-q", "--detach", fx["base_sha"])
            os.makedirs(os.path.join(fx["wt"], DST), exist_ok=True)
            if mode_setup == "sym":
                os.symlink("/etc/passwd", os.path.join(fx["wt"], DST, "evil"))
            else:
                fp = os.path.join(fx["wt"], DST, "run.sh")
                open(fp, "w").write("echo hi\n")
                os.chmod(fp, 0o755)
            git(fx["wt"], "add", "-f", DST)
            git(fx["wt"], "commit", "-q", "-m", fx["m1"], "-m", fx["m2"], "-m", fx["m3"])
            c2 = git(fx["wt"], "rev-parse", "HEAD").stdout.strip()
            git(fx["wt"], "update-ref", f"refs/gbthv1/collect/{RUN_ID}", c2)
            dg2 = hashlib.sha256(git(fx["wt"], "ls-tree", "-r", "--full-tree", c2, "--", DST).stdout.encode()).hexdigest()
            res[label] = run_s41(s41, fx, dg=dg2)

    # 7. Shell options: nocasematch, set -e, set -u, set -f, nullglob, failglob, nocaseglob, IFS, readonly GLOBIGNORE
    shell_cases = [
        ("t07a_nocasematch_upper_dg", "shopt -s nocasematch\n", None, "UPPER"),
        ("t07b_set_e", "set -e\n", None, None),
        ("t07c_set_u", "set -u\n", None, None),
        ("t07d_set_eu_pipefail", "set -euo pipefail\n", None, None),
        ("t07e_set_f_globs_ifs", "set -f; shopt -s nullglob failglob nocaseglob; IFS=$'\\n\\t'; GLOBIGNORE='*'\n", None, None),
        ("t07f_readonly_globignore", "readonly GLOBIGNORE='*'\n", None, None),
        ("t07g_id_injection", "", "'20261221_063048;echo_PWN'", None),
        ("t07h_id_trailing_nl", "", "$'20261221_063048\\n'", None),
        ("t07i_dg_bad_len", "", None, "abcd"),
    ]
    for label, pre, rid, dg_mode in shell_cases:
        with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
            fx = make_fixture(td)
            dg_val = fx["dg"].upper() if dg_mode == "UPPER" else (dg_mode if dg_mode else fx["dg"])
            res[label] = run_s41(s41, fx, run_id=rid, dg=dg_val, pre_bash=pre)

    # 8. Git config traps: log.showSignature=true, commit.gpgsign=true, core.commentChar=D, core.quotePath=false
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        git(fx["wt"], "config", "log.showSignature", "true")
        res["t08a_log_showSignature"] = run_s41(s41, fx)

    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        # Advance origin so mk() runs commit-tree with commit.gpgsign=true!
        other = os.path.join(td, "other")
        subprocess.run(["git", "clone", "-q", "-b", BRANCH, fx["origin"], other], check=True)
        git(other, "config", "user.name", "other")
        git(other, "config", "user.email", "other@example.invalid")
        open(os.path.join(other, "o.txt"), "w").write("o\n")
        git(other, "add", "o.txt")
        git(other, "commit", "-q", "-m", "o")
        git(other, "push", "-q", "origin", BRANCH)
        git(fx["wt"], "config", "commit.gpgsign", "true")
        git(fx["wt"], "config", "gpg.program", "/bin/false")
        res["t08b_commit_gpgsign_on_recreate"] = run_s41(s41, fx)

    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        # Push fails (pre-receive hook rejects), verify LR stays intact, then remove hook and retry -> succeeds!
        hook = os.path.join(fx["origin"], "hooks", "pre-receive")
        open(hook, "w").write("#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        r_fail = run_s41(s41, fx)
        os.unlink(hook)
        r_retry = run_s41(s41, fx)
        res["t09_push_fail_then_retry"] = {"first_fail": r_fail, "retry_ok": r_retry}

    # 10. Partial failure: annotated tag at LR -> push succeeds, update-ref -d fails!
    with tempfile.TemporaryDirectory(prefix="gu_p1_") as td:
        fx = make_fixture(td)
        # Create annotated tag object pointing to col_sha
        tag_content = f"object {fx['col_sha']}\ntype commit\ntag coltag\ntagger gbthv1 <gbthv1@localhost> 1700000000 +0000\n\ntag\n"
        t_sha = subprocess.run(["git", "-C", fx["wt"], "hash-object", "-t", "tag", "-w", "--stdin"], input=tag_content, text=True, capture_output=True, check=True).stdout.strip()
        git(fx["wt"], "update-ref", f"refs/gbthv1/collect/{RUN_ID}", t_sha)
        r_tag = run_s41(s41, fx)
        res["t10_annotated_tag_at_lr"] = r_tag

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=2)

    for k, v in res.items():
        if isinstance(v, dict) and "rc" in v:
            print(f"{k:40s} | rc={v['rc']} pushed={v.get('pushed')} lr={v.get('lr_exists')} stale_fr={v.get('stale_fetch_refs')} | {v.get('stdout_tail','').splitlines()[-1] if v.get('stdout_tail') else v.get('stderr_tail','')}")
        else:
            print(f"{k:40s} | {v}")
    print("WROTE:", OUT_JSON)


if __name__ == "__main__":
    main()
