import hashlib, json, os, re, shutil, subprocess, sys
sys.path.insert(0, "/tmp/gv_agy_probe_2")
import probe_p5_verdict_and_hygiene as P5

print("=== Extra §5 edge-case probes ===")

# 1. Origin deleted/modified $D after $CC while local HEAD is stale
def origin_tamper_dst(work, org, s1):
    open(os.path.join(work, P5.DST, "run.log"), "w").write("tampered on origin\n")
    P5.git(work, "add", P5.DST)
    P5.git(work, "commit", "-q", "-m", "tamper DST on origin")
    P5.git(work, "push", "-q", "origin", P5.BRANCH)

_, _, _, j, s1 = P5.build_s5_case("s5x_origin_dst_changed_stale_head", post_origin_mut=origin_tamper_dst)
rc, out, err = P5.run_s5(j, s1)
print(f"  origin_DST_modified_stale_HEAD -> rc={rc} | {P5.brief(out, err)[:100]}")

# 2. Card status variants on HEAD
for st_label, st_val in [("closed", "closed"), ("null", None), ("int1", 1), ("active_pending", "active_pending")]:
    def mut(judge, s1, v=st_val):
        cd = json.loads(open(os.path.join(judge, P5.CARD), encoding="utf-8").read())
        k = list(cd.keys())[0]; cd[k]["status"] = v
        open(os.path.join(judge, P5.CARD), "w", encoding="utf-8").write(json.dumps(cd, ensure_ascii=False))
        P5.git(judge, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", P5.CARD)
        P5.git(judge, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "st")
    _, _, _, j, s1 = P5.build_s5_case(f"s5x_head_st_{st_label}", post_local_mut=mut)
    rc, out, err = P5.run_s5(j, s1)
    print(f"  HEAD_status_{st_label:16s} -> rc={rc} | {P5.brief(out, err)[:90]}")

# 3. Wrong branch & detached HEAD
_, _, _, j, s1 = P5.build_s5_case("s5x_wrong_branch")
P5.git(j, "checkout", "-q", "-b", "other-branch")
rc, out, err = P5.run_s5(j, s1)
print(f"  wrong_branch                   -> rc={rc} | {P5.brief(out, err)[:90]}")

_, _, _, j, s1 = P5.build_s5_case("s5x_detached_head")
P5.git(j, "checkout", "-q", "--detach", "HEAD")
rc, out, err = P5.run_s5(j, s1)
print(f"  detached_HEAD                  -> rc={rc} | {P5.brief(out, err)[:90]}")

# 4. $O already exists as broken symlink
_, _, _, j, s1 = P5.build_s5_case("s5x_o_broken_symlink")
import datetime
today = subprocess.check_output(["bash", "-c", "TZ=Asia/Seoul date +%Y_%m_%d"], text=True).strip()
odir = os.path.join(j, f"{P5.DST}_judge_{today}")
os.symlink("/nonexistent_target", odir)
rc, out, err = P5.run_s5(j, s1)
print(f"  O_broken_symlink               -> rc={rc} | {P5.brief(out, err)[:90]} | stderr={err.strip()[:60]}")

# 5. $CC committed only locally (not pushed to origin)
_, _, _, j, s1 = P5.build_s5_case("s5x_cc_unpushed")
# Rewind origin back 1 commit so CC is not ancestor of origin
P5.git(os.path.join(os.path.dirname(j), "origin.git"), "update-ref", f"refs/heads/{P5.BRANCH}", P5.git(j, "rev-parse", "HEAD^").decode().strip())
rc, out, err = P5.run_s5(j, s1)
print(f"  CC_not_on_origin               -> rc={rc} | {P5.brief(out, err)[:90]}")

# 6. $D modified in a later commit on HEAD
def later_mod_dst(judge, s1):
    open(os.path.join(judge, P5.DST, "run.log"), "w").write("changed\n")
    P5.git(judge, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "add", P5.DST)
    P5.git(judge, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "mod dst")
_, _, _, j, s1 = P5.build_s5_case("s5x_dst_mod_later", post_local_mut=later_mod_dst)
rc, out, err = P5.run_s5(j, s1)
print(f"  DST_modified_after_CC          -> rc={rc} | {P5.brief(out, err)[:90]}")

# 7. RAW_SHA256SUMS missing a file & dup line
def cc_rawsums_missing(work, dst, files, s1):
    raw_lines = []
    for k in sorted(files):
        open(os.path.join(work, dst, k), "wb").write(files[k])
        if k != "run.log":
            raw_lines.append(f"{P5.sha_b(files[k])}  {k}\n")
    open(os.path.join(work, dst, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
    P5.git(work, "add", "-f", "--", dst)

_, _, _, j, s1 = P5.build_s5_case("s5x_rawsums_missing", cc_mut=cc_rawsums_missing)
rc, out, err = P5.run_s5(j, s1)
print(f"  RAW_SHA256SUMS_missing_line    -> rc={rc} | {P5.brief(out, err)[:90]}")

# 8. Duplicate JSON key in seal
def cc_dup_seal(work, dst, files, s1):
    # Replace seal with dup-key JSON and update .sha256 + RAW_SHA256SUMS + card + open_items? Easier: test SJ directly on dup key!
    pass
# Verify dup key in LEDGER in working tree
def wt_dup_ledger(judge, dst, s1):
    open(os.path.join(judge, P5.LEDGER), "w", encoding="utf-8").write('{"기준_체크포인트": {"sha256": "%s", "sha256": "%s"}}' % ("b"*64, "a"*64))
_, _, _, j, s1 = P5.build_s5_case("s5x_dup_ledger", wt_mut=wt_dup_ledger)
rc, out, err = P5.run_s5(j, s1)
print(f"  dup_key_in_LEDGER              -> rc={rc} | {P5.brief(out, err)[:90]} | stderr={err.strip()[:60]}")