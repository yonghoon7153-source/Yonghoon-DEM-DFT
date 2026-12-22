#!/usr/bin/env python3
"""GU-A Stage-2 Probe P1: Push Split & 26-line Push Block Red-Team Audit."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, "/tmp/gu_probe_A")
import _gu_harness as H

OUT_JSON = "/tmp/gu_probe_A/probe_p1_push_split.json"
DST_111 = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_510111"
CR_111 = "refs/gbrlx/collect/gbrlx111_510111"

def git(sb, repo, *args, input_bytes=None, extra_env=None, timeout=30):
    env = dict(sb["env"])
    if extra_env:
        env.update(extra_env)
    kw = {"input": input_bytes} if input_bytes is not None else {"stdin": subprocess.DEVNULL}
    return subprocess.run(
        [sb["git"], "-C", repo, *args],
        env=env, capture_output=True, timeout=timeout, **kw,
    )

def commit_tree_custom(sb, repo, tree, parents, msg, author=("ibb", "ibb@localhost"), committer=("ibb", "ibb@localhost")):
    env = {
        "GIT_AUTHOR_NAME": author[0], "GIT_AUTHOR_EMAIL": author[1],
        "GIT_COMMITTER_NAME": committer[0], "GIT_COMMITTER_EMAIL": committer[1],
    }
    args = ["commit-tree", tree]
    for p in parents:
        args += ["-p", p]
    r = git(sb, repo, *args, input_bytes=(msg + "\n").encode("utf-8"), extra_env=env)
    assert r.returncode == 0, r.stderr
    return r.stdout.decode().strip()

def fresh_collected(td, **kw):
    coll, push, _ = H.extract_blocks()
    sb = H.make_sandbox(td, **kw)
    rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
    assert rc == 0, f"collect failed: {out}\n{err}"
    d = H.parse_digest(out)
    assert d and len(d) == 64, out
    c = git(sb, sb["main"], "rev-parse", CR_111).stdout.decode().strip()
    p = git(sb, sb["main"], "rev-parse", f"{c}^1").stdout.decode().strip()
    return sb, coll, push, d, c, p, out

def main():
    results = {}

    # 1. Verify collection v2 runs ZERO git push calls (via logging git wrapper)
    with tempfile.TemporaryDirectory(prefix="gup1_nopush_") as td:
        coll, push, _ = H.extract_blocks()
        sb = H.make_sandbox(td)
        git_log = os.path.join(td, "git_calls.log")
        wrap = os.path.join(sb["fbin"], "git")
        open(wrap, "w").write(f'#!/usr/bin/env bash\necho "$@" >> "{git_log}"\nexec "{sb["git"]}" "$@"\n')
        os.chmod(wrap, 0o755)
        rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
        calls = open(git_log).read().splitlines()
        push_calls = [ln for ln in calls if " push" in f" {ln} "]
        results["coll_zero_push"] = {
            "rc": rc, "total_git_calls": len(calls), "push_calls": push_calls,
            "digest_present": bool(H.parse_digest(out)),
        }

    # 2. Baseline collect -> push succeeds, CR deleted, origin matches
    with tempfile.TemporaryDirectory(prefix="gup1_base_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        rc, out, err = H.run_bash(H.patch_push(push, d=d), sb["env"])
        cr_left = git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode == 0
        orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        results["baseline_push"] = {
            "rc": rc, "cr_left": cr_left, "origin_equals_c": orig_head == c,
        }

    # 3. Empty subtree attack WITH HONEST DIGEST D!
    #    Can a forged CR add an empty subtree (040000 tree 4b825dc...) INSIDE $DST or OUTSIDE $DST while keeping EXACT honest D?
    for loc in ("inside_dst", "outside_dst"):
        with tempfile.TemporaryDirectory(prefix=f"gup1_empty_{loc}_") as td:
            sb, coll, push, d, c, p, _ = fresh_collected(td)
            empty_tree = git(sb, sb["main"], "mktree", input_bytes=b"").stdout.decode().strip()
            msg = git(sb, sb["main"], "cat-file", "commit", c).stdout.decode().split("\n\n", 1)[1].rstrip("\n")
            if loc == "inside_dst":
                dst_entries = git(sb, sb["main"], "ls-tree", f"{c}:{DST_111}").stdout
                dst_entries += f"040000 tree {empty_tree}\tz_empty\n".encode()
                new_dst_tree = git(sb, sb["main"], "mktree", input_bytes=dst_entries).stdout.decode().strip()
                # rebuild root tree replacing DST_111
                def replace_subtree(base_tree, parts, sub_oid):
                    ents = git(sb, sb["main"], "ls-tree", base_tree).stdout.decode().splitlines()
                    out_ents = []
                    for ln in ents:
                        meta, name = ln.split("\t", 1)
                        if name == parts[0]:
                            if len(parts) == 1:
                                out_ents.append(f"040000 tree {sub_oid}\t{name}")
                            else:
                                cur_oid = meta.split()[2]
                                child = replace_subtree(cur_oid, parts[1:], sub_oid)
                                out_ents.append(f"040000 tree {child}\t{name}")
                        else:
                            out_ents.append(ln)
                    return git(sb, sb["main"], "mktree", input_bytes=("\n".join(out_ents) + "\n").encode()).stdout.decode().strip()
                root_tree = git(sb, sb["main"], "rev-parse", f"{c}^{{tree}}").stdout.decode().strip()
                forged_tree = replace_subtree(root_tree, DST_111.split("/"), new_dst_tree)
            else:
                root_ents = git(sb, sb["main"], "ls-tree", f"{c}^{{tree}}").stdout
                root_ents += f"040000 tree {empty_tree}\tz_outside_empty\n".encode()
                forged_tree = git(sb, sb["main"], "mktree", input_bytes=root_ents).stdout.decode().strip()
            forged_c = commit_tree_custom(sb, sb["main"], forged_tree, [p], msg)
            git(sb, sb["main"], "update-ref", CR_111, forged_c)
            rc, out, err = H.run_bash(H.patch_push(push, d=d), sb["env"])
            orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
            results[f"forged_empty_tree_{loc}_with_honest_D"] = {
                "rc": rc, "pushed_forged_c": orig_head == forged_c,
                "forged_c_differs_from_c": forged_c != c,
                "out_tail": out.splitlines()[-3:],
            }

    # 4. Forged CR attacks: wrong mode (100755), symlink (120000), submodule (160000), extra outside file, 2 parents, wrong author, wrong msg, nested subdir
    def make_forged_case(kind):
        with tempfile.TemporaryDirectory(prefix=f"gup1_{kind}_") as td:
            sb, coll, push, d, c, p, _ = fresh_collected(td)
            msg = git(sb, sb["main"], "cat-file", "commit", c).stdout.decode().split("\n\n", 1)[1].rstrip("\n")
            idx = os.path.join(td, "fidx")
            ie = {"GIT_INDEX_FILE": idx}
            git(sb, sb["main"], "read-tree", c, extra_env=ie)
            use_d = d
            author = ("ibb", "ibb@localhost")
            parents = [p]
            if kind == "exec_100755":
                h = git(sb, sb["main"], "rev-parse", f"{c}:{DST_111}/done.txt").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--cacheinfo", f"100755,{h},{DST_111}/done.txt", extra_env=ie)
            elif kind == "symlink_120000":
                h = git(sb, sb["main"], "hash-object", "-w", "--stdin", input_bytes=b"/etc/passwd").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"120000,{h},{DST_111}/sym.txt", extra_env=ie)
            elif kind == "submodule_160000":
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"160000,{p},{DST_111}/subm", extra_env=ie)
            elif kind == "outside_file":
                h = git(sb, sb["main"], "hash-object", "-w", "--stdin", input_bytes=b"evil\n").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"100644,{h},evil_outside.txt", extra_env=ie)
            elif kind == "nested_subdir_honest_D":
                h = git(sb, sb["main"], "hash-object", "-w", "--stdin", input_bytes=b"nested\n").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"100644,{h},{DST_111}/sub/nested.txt", extra_env=ie)
            elif kind == "nested_subdir_forged_D":
                h = git(sb, sb["main"], "hash-object", "-w", "--stdin", input_bytes=b"nested\n").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"100644,{h},{DST_111}/sub/nested.txt", extra_env=ie)
            elif kind == "two_parents":
                parents = [p, p]
            elif kind == "wrong_author":
                author = ("alice", "alice@example.invalid")
            elif kind == "wrong_msg":
                msg = msg + " extra"
            elif kind == "proof_zero_bound":
                h = git(sb, sb["main"], "hash-object", "-w", "--stdin", input_bytes=b"SCHEMA=gb_relax redaction-proof v1\nJOB=510111 gbrlx111\n").stdout.decode().strip()
                git(sb, sb["main"], "update-index", "--add", "--cacheinfo", f"100644,{h},{DST_111}/redaction_proof.txt", extra_env=ie)
            tr = git(sb, sb["main"], "write-tree", extra_env=ie).stdout.decode().strip()
            fc = commit_tree_custom(sb, sb["main"], tr, parents, msg, author=author)
            git(sb, sb["main"], "update-ref", CR_111, fc)
            if kind in ("exec_100755", "symlink_120000", "submodule_160000", "nested_subdir_forged_D", "proof_zero_bound"):
                # Even if attacker supplies matching D for the forged tree!
                lt = git(sb, sb["main"], "ls-tree", "-r", "--full-tree", fc, "--", DST_111).stdout
                use_d = H.sha256_bytes(lt)
            rc, out, err = H.run_bash(H.patch_push(push, d=use_d), sb["env"])
            orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
            return {"rc": rc, "pushed": orig_head == fc, "out_tail": out.splitlines()[-2:]}

    for kind in ["exec_100755", "symlink_120000", "submodule_160000", "outside_file",
                 "nested_subdir_honest_D", "nested_subdir_forged_D", "two_parents",
                 "wrong_author", "wrong_msg", "proof_zero_bound"]:
        results[f"forged_{kind}"] = make_forged_case(kind)

    # 5. Moved origin tests:
    #    - origin moves with .gitattributes (* text=auto), executable, symlink, AND MAIN has dirty worktree + staged index + core.autocrlf=true
    with tempfile.TemporaryDirectory(prefix="gup1_moved_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        # Advance origin from seed with .gitattributes, exec file, symlink
        open(os.path.join(sb["seed"], ".gitattributes"), "w").write("* text=auto\n")
        exf = os.path.join(sb["seed"], "script.sh")
        open(exf, "w").write("#!/bin/sh\necho hi\n")
        os.chmod(exf, 0o755)
        os.symlink("script.sh", os.path.join(sb["seed"], "link.sh"))
        env_s = dict(sb["env"], GIT_AUTHOR_NAME="other", GIT_AUTHOR_EMAIL="o@example.invalid",
                     GIT_COMMITTER_NAME="other", GIT_COMMITTER_EMAIL="o@example.invalid")
        git(sb, sb["seed"], "add", ".", extra_env=env_s)
        git(sb, sb["seed"], "commit", "-q", "-m", "advance origin", extra_env=env_s)
        git(sb, sb["seed"], "push", "-q", "origin", f"{H.BR}:{H.BR}", extra_env=env_s)
        new_tip = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        # Dirty MAIN worktree + staged file + core.autocrlf=true
        open(os.path.join(sb["main"], "dirty_staged.txt"), "w").write("DO NOT COMMIT\n")
        git(sb, sb["main"], "add", "dirty_staged.txt")
        open(os.path.join(sb["main"], "dirty_wt.txt"), "w").write("UNTRACKED\n")
        git(sb, sb["main"], "config", "core.autocrlf", "true")
        rc, out, err = H.run_bash(H.patch_push(push, d=d), sb["env"])
        orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        orig_parent = git(sb, sb["origin"], "rev-parse", f"{orig_head}^1").stdout.decode().strip()
        lt_orig = git(sb, sb["origin"], "ls-tree", "-r", "--full-tree", orig_head, "--", DST_111).stdout
        diff_orig = git(sb, sb["origin"], "diff-tree", "-r", "--no-renames", "--name-status", new_tip, orig_head).stdout.decode()
        has_dirty = "dirty_staged.txt" in diff_orig or "dirty_wt.txt" in diff_orig
        has_exec = b"100755 blob" in git(sb, sb["origin"], "ls-tree", orig_head, "--", "script.sh").stdout
        has_sym = b"120000 blob" in git(sb, sb["origin"], "ls-tree", orig_head, "--", "link.sh").stdout
        results["moved_origin_dirty_autocrlf"] = {
            "rc": rc, "parent_is_new_tip": orig_parent == new_tip,
            "digest_preserved": H.sha256_bytes(lt_orig) == d,
            "dirty_leaked": has_dirty, "tip_exec_preserved": has_exec, "tip_symlink_preserved": has_sym,
            "cr_deleted": git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode != 0,
        }

    # 6. Moved origin collision: DST already exists on moved origin (as dir or file)
    with tempfile.TemporaryDirectory(prefix="gup1_coll_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        col_dir = os.path.join(sb["seed"], DST_111)
        os.makedirs(col_dir)
        open(os.path.join(col_dir, "already.txt"), "w").write("existing\n")
        env_s = dict(sb["env"], GIT_AUTHOR_NAME="other", GIT_AUTHOR_EMAIL="o@example.invalid",
                     GIT_COMMITTER_NAME="other", GIT_COMMITTER_EMAIL="o@example.invalid")
        git(sb, sb["seed"], "add", ".", extra_env=env_s)
        git(sb, sb["seed"], "commit", "-q", "-m", "collide", extra_env=env_s)
        git(sb, sb["seed"], "push", "-q", "origin", f"{H.BR}:{H.BR}", extra_env=env_s)
        rc, out, err = H.run_bash(H.patch_push(push, d=d), sb["env"])
        results["moved_origin_dst_collision"] = {
            "rc": rc, "cr_kept": git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode == 0,
            "out_tail": out.splitlines()[-2:],
        }

    # 7. Crash/retry states:
    #    7a: push rejected once (race with origin moving right before push) -> CR kept -> retry succeeds!
    with tempfile.TemporaryDirectory(prefix="gup1_retry_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        # Also create another collect ref to prove it's untouched
        other_ref = "refs/gbrlx/collect/gbrlx110_999999"
        git(sb, sb["main"], "update-ref", other_ref, p)
        # Hook on origin that fails first push and advances origin, succeeds second push
        flag = os.path.join(td, "fail_once")
        open(flag, "w").write("1")
        hook = os.path.join(sb["origin"], "hooks/pre-receive")
        open(hook, "w").write(f'#!/usr/bin/env bash\nif [ -f "{flag}" ]; then rm -f "{flag}"; exit 1; fi\nexit 0\n')
        os.chmod(hook, 0o755)
        rc1, out1, err1 = H.run_bash(H.patch_push(push, d=d), sb["env"])
        cr_after_fail = git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode == 0
        # Re-running collection while CR exists must fail
        rc_recoll, out_recoll, _ = H.run_bash(H.patch_coll(coll), sb["env"])
        # Advance origin before retry
        open(os.path.join(sb["seed"], "bump.txt"), "w").write("bump\n")
        env_s = dict(sb["env"], GIT_AUTHOR_NAME="other", GIT_AUTHOR_EMAIL="o@example.invalid",
                     GIT_COMMITTER_NAME="other", GIT_COMMITTER_EMAIL="o@example.invalid")
        git(sb, sb["seed"], "add", ".", extra_env=env_s)
        git(sb, sb["seed"], "commit", "-q", "-m", "bump", extra_env=env_s)
        git(sb, sb["seed"], "push", "-q", "origin", f"{H.BR}:{H.BR}", extra_env=env_s)
        # Retry push block
        rc2, out2, err2 = H.run_bash(H.patch_push(push, d=d), sb["env"])
        other_ok = git(sb, sb["main"], "rev-parse", "--verify", "-q", other_ref).stdout.decode().strip() == p
        results["retry_and_other_ref"] = {
            "first_push_rc": rc1, "cr_kept_after_fail": cr_after_fail,
            "recollect_blocked_rc": rc_recoll,
            "retry_push_rc": rc2, "other_collect_ref_untouched": other_ok,
        }

    # 8. Caller env / git config attacks on BOTH collection v2 AND push block!
    #    8a: GIT_DIR pointing to an attacker repo!
    with tempfile.TemporaryDirectory(prefix="gup1_gitdir_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        # Create second repo with different origin and copy CR_111 there
        evil_orig = os.path.join(td, "evil_origin.git")
        evil_main = os.path.join(td, "evil_main")
        shutil.copytree(sb["origin"], evil_orig)
        shutil.copytree(sb["main"], evil_main)
        git(sb, evil_main, "remote", "set-url", "origin", evil_orig)
        env_gd = dict(sb["env"], GIT_DIR=os.path.join(evil_main, ".git"))
        rc, out, err = H.run_bash(H.patch_push(push, d=d), env_gd)
        real_orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        evil_orig_head = git(sb, evil_orig, "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        results["env_GIT_DIR_hijacks_push"] = {
            "rc": rc, "pushed_to_evil_origin": evil_orig_head == c,
            "real_origin_unchanged": real_orig_head == p,
        }

    #    8b: GIT_INDEX_FILE in collection v2!
    with tempfile.TemporaryDirectory(prefix="gup1_gitidx_") as td:
        coll, push, _ = H.extract_blocks()
        sb = H.make_sandbox(td)
        ext_idx = os.path.join(td, "caller_index")
        env_gi = dict(sb["env"], GIT_INDEX_FILE=ext_idx)
        rc, out, err = H.run_bash(H.patch_coll(coll), env_gi)
        results["env_GIT_INDEX_FILE_coll"] = {
            "rc": rc, "wrote_external_index": os.path.exists(ext_idx),
            "out_tail": out.splitlines()[-2:],
        }

    #    8c: color.ui=always / color.diff=always in git config!
    for cfg_key in ("color.ui", "color.diff"):
        with tempfile.TemporaryDirectory(prefix=f"gup1_{cfg_key}_") as td:
            coll, push, _ = H.extract_blocks()
            sb = H.make_sandbox(td)
            git(sb, sb["main"], "config", cfg_key, "always")
            rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), sb["env"])
            d_c = H.parse_digest(out_c)
            rc_p, out_p, err_p = (None, "", "")
            if rc_c == 0 and d_c:
                rc_p, out_p, err_p = H.run_bash(H.patch_push(push, d=d_c), sb["env"])
            results[f"gitconfig_{cfg_key}_always"] = {
                "coll_rc": rc_c, "coll_tail": out_c.splitlines()[-3:],
                "push_rc": rc_p, "push_tail": out_p.splitlines()[-3:] if out_p else [],
            }

    #    8d: commit.gpgsign=true in git config!
    with tempfile.TemporaryDirectory(prefix="gup1_gpg_") as td:
        coll, push, _ = H.extract_blocks()
        sb = H.make_sandbox(td)
        git(sb, sb["main"], "config", "commit.gpgsign", "true")
        rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), sb["env"])
        results["gitconfig_commit_gpgsign_true"] = {
            "coll_rc": rc_c, "coll_tail": out_c.splitlines()[-2:], "err_tail": err_c.splitlines()[-2:],
        }

    #    8e: Multiline J / D validation bug in grep -qxE!
    with tempfile.TemporaryDirectory(prefix="gup1_ml_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        rc_j_coll, out_j_coll, _ = H.run_bash(H.patch_coll(coll, j_raw="$'510111\\nextra'"), sb["env"])
        rc_j_push, out_j_push, _ = H.run_bash(H.patch_push(push, j_raw="$'510111\\nextra'", d=d), sb["env"])
        rc_d_push, out_d_push, _ = H.run_bash(H.patch_push(push, d_raw=f"$'{d}\\nextra'"), sb["env"])
        results["multiline_J_D_grep_qxE"] = {
            "coll_ml_J_rc": rc_j_coll, "coll_ml_J_bypassed_digit_check": "잡 번호" not in out_j_coll, "coll_ml_J_out": out_j_coll.splitlines()[:4],
            "push_ml_J_rc": rc_j_push, "push_ml_J_bypassed_digit_check": "잡 번호" not in out_j_push, "push_ml_J_out": out_j_push.splitlines()[:4],
            "push_ml_D_rc": rc_d_push, "push_ml_D_bypassed_hex_check": "64 자 16 진" not in out_d_push, "push_ml_D_out": out_d_push.splitlines()[:4],
        }

    #    8f: Annotated tag at CR -> pushes C, then update-ref -d "$CR" "$C" fails!
    with tempfile.TemporaryDirectory(prefix="gup1_tag_") as td:
        sb, coll, push, d, c, p, _ = fresh_collected(td)
        tag_oid = git(
            sb, sb["main"], "mktag",
            input_bytes=f"object {c}\ntype commit\ntag t1\ntagger ibb <ibb@localhost> 1700000000 +0000\n\ntest\n".encode()
        ).stdout.decode().strip()
        git(sb, sb["main"], "update-ref", CR_111, tag_oid)
        rc, out, err = H.run_bash(H.patch_push(push, d=d), sb["env"])
        orig_head = git(sb, sb["origin"], "rev-parse", f"refs/heads/{H.BR}").stdout.decode().strip()
        cr_left = git(sb, sb["main"], "rev-parse", "--verify", "-q", CR_111).returncode == 0
        results["annotated_tag_at_CR"] = {
            "rc": rc, "pushed_c": orig_head == c, "cr_left_after_push": cr_left, "out_tail": out.splitlines()[-3:],
        }

    open(OUT_JSON, "w", encoding="utf-8").write(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print("WROTE", OUT_JSON)
    for k, v in results.items():
        print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
