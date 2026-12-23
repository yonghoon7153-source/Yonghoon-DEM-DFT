import hashlib, json, os, re, shutil, subprocess, sys

NEW_REPO = "/tmp/gv_agy_1957613ef"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
BRANCH = "claude/friendly-meitner-lldvar"
RUN_ID = "20261221_063048"
DST = f"db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}"

ROOT = "/tmp/gv_agy_probe_2/p4"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT, exist_ok=True)

t = open(f"{NEW_REPO}/{DOC}", encoding="utf-8").read()
NEW41 = re.search(r"```bash\n(.*?)\n```", [s for s in re.split(r"(?m)^(?=## )", t) if s.startswith("## 4-1. ")][0], re.S).group(1)
assert hashlib.sha256((NEW41 + "\n").encode()).hexdigest()[:16] == "0d22dd450a64a2eb"

def git(repo, *args, env=None, input_b=None):
    e = dict(os.environ, **(env or {}))
    p = subprocess.run(["git", "-C", repo] + list(args), input=input_b, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e)
    if p.returncode != 0:
        raise RuntimeError(f"git {args} failed: {p.stderr.decode('utf-8','replace')}")
    return p.stdout

def setup_repo(case_name, card_mut=None, origin_advance=None, extra_origin_tree=None, pre_dst_mode=None):
    cd = os.path.join(ROOT, case_name)
    home = os.path.join(cd, "home")
    org = os.path.join(cd, "origin.git")
    wt = os.path.join(home, "work/wt_gbth")
    os.makedirs(home); os.makedirs(os.path.dirname(wt), exist_ok=True)
    subprocess.run(["git", "init", "--bare", "-q", org], check=True)

    # Create lightweight base repo with CARD
    seal_obj = {"schema": "gb_theta_uma_v1/v1", "driver_sha256": "0"*64, "calc": {"checkpoint_sha256": "1"*64}}
    seal_b = json.dumps(seal_obj).encode("utf-8")
    s1 = hashlib.sha256(seal_b).hexdigest()

    base_card = {"V1_기록_봉인 (12-21)": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": s1}}
    tmpw = os.path.join(cd, "seed")
    os.makedirs(tmpw)
    subprocess.run(["git", "-C", tmpw, "init", "-q", "-b", BRANCH], check=True)
    subprocess.run(["git", "-C", tmpw, "config", "user.name", "seed"], check=True)
    subprocess.run(["git", "-C", tmpw, "config", "user.email", "seed@example.invalid"], check=True)
    os.makedirs(os.path.join(tmpw, os.path.dirname(CARD)), exist_ok=True)
    open(os.path.join(tmpw, CARD), "w", encoding="utf-8").write(json.dumps(base_card, ensure_ascii=False))
    open(os.path.join(tmpw, "README.md"), "w").write("seed\n")
    git(tmpw, "add", "-A")
    git(tmpw, "commit", "-q", "-m", "base")
    p_sha = git(tmpw, "rev-parse", "HEAD").decode().strip()
    git(tmpw, "remote", "add", "origin", org)
    git(tmpw, "push", "-q", "origin", BRANCH)

    # Clone into ~/work/wt_gbth and create valid local collection commit R on P
    subprocess.run(["git", "clone", "-q", "-b", BRANCH, org, wt], check=True)
    os.makedirs(os.path.join(wt, DST), exist_ok=True)
    files = {
        "v1_uma_energies.json": seal_b,
        "v1_uma_energies.json.sha256": f"{s1}  v1_uma_energies.json\n".encode(),
        "done.txt": b"RC=0 WALL_S=10 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:30:58+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n",
        "node.txt": b"node ok\n",
        "gates.txt": b"gates ok\n",
        "chain.log": b"chain ok\n",
        "run.log": b"run ok\n",
        "preflight.log": b"preflight ok\n",
        "progress.txt": f"sealed_sha256={s1}\nverdict=봉인 끝\n".encode(),
    }
    raw_lines = []
    for k in sorted(files):
        open(os.path.join(wt, DST, k), "wb").write(files[k])
        raw_lines.append(f"{hashlib.sha256(files[k]).hexdigest()}  {k}\n")
    open(os.path.join(wt, DST, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
    git(wt, "add", "-f", "--", DST)
    m1 = f"DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run {RUN_ID}, home path redacted)"
    m2 = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
    m3 = "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs"
    git(wt, "-c", "user.name=gbthv1", "-c", "user.email=gbthv1@localhost",
        "-c", "author.name=gbthv1", "-c", "author.email=gbthv1@localhost",
        "-c", "committer.name=gbthv1", "-c", "committer.email=gbthv1@localhost",
        "commit", "-q", "-m", m1, "-m", m2, "-m", m3)
    r_sha = git(wt, "rev-parse", "HEAD").decode().strip()
    dg = hashlib.sha256(git(wt, "ls-tree", "-r", "--full-tree", r_sha, "--", DST)).hexdigest()
    git(wt, "update-ref", f"refs/gbthv1/collect/{RUN_ID}", r_sha)
    git(wt, "checkout", "-q", "--detach", p_sha)

    # Now mutate origin if requested
    if card_mut is not None:
        raw_card = card_mut(json.loads(json.dumps(base_card)), s1)
        if isinstance(raw_card, str):
            open(os.path.join(tmpw, CARD), "w", encoding="utf-8").write(raw_card)
        else:
            open(os.path.join(tmpw, CARD), "w", encoding="utf-8").write(json.dumps(raw_card, ensure_ascii=False))
        git(tmpw, "add", CARD)
        git(tmpw, "commit", "-q", "--allow-empty", "-m", "card mut")
        git(tmpw, "push", "-q", "origin", BRANCH)

    if origin_advance == "advance":
        open(os.path.join(tmpw, "other.txt"), "w").write("advance\n")
        git(tmpw, "add", "other.txt")
        git(tmpw, "commit", "-q", "-m", "advance")
        git(tmpw, "push", "-q", "origin", BRANCH)
    elif origin_advance == "rewrite":
        git(tmpw, "checkout", "-q", "--orphan", "rewritten")
        git(tmpw, "add", "-A")
        git(tmpw, "commit", "-q", "-m", "rewritten root")
        git(tmpw, "push", "-q", "--force", "origin", f"rewritten:refs/heads/{BRANCH}")

    if extra_origin_tree == "special":
        # Add symlink, non-ASCII Korean path, and gitlink (160000 submodule entry) on origin!
        os.symlink("README.md", os.path.join(tmpw, "link_to_readme"))
        os.makedirs(os.path.join(tmpw, "한글폴더"), exist_ok=True)
        open(os.path.join(tmpw, "한글폴더/메모.txt"), "w", encoding="utf-8").write("안녕\n")
        git(tmpw, "add", "link_to_readme", "한글폴더/메모.txt")
        # Insert a 160000 gitlink entry in index
        git(tmpw, "update-index", "--add", "--cacheinfo", f"160000,{p_sha},submod_dir")
        git(tmpw, "commit", "-q", "-m", "add symlink + korean + gitlink")
        git(tmpw, "push", "-q", "origin", BRANCH)

    if pre_dst_mode == "same_dg":
        git(wt, "push", "-q", "origin", f"{r_sha}:refs/heads/{BRANCH}")
    elif pre_dst_mode == "diff_content":
        os.makedirs(os.path.join(tmpw, DST), exist_ok=True)
        open(os.path.join(tmpw, DST, "other.txt"), "w").write("diff\n")
        git(tmpw, "add", DST)
        git(tmpw, "commit", "-q", "-m", "pre dst diff")
        git(tmpw, "push", "-q", "origin", BRANCH)
    elif pre_dst_mode == "file_at_dst":
        os.makedirs(os.path.join(tmpw, os.path.dirname(DST)), exist_ok=True)
        open(os.path.join(tmpw, DST), "w").write("file\n")
        git(tmpw, "add", DST)
        git(tmpw, "commit", "-q", "-m", "file at dst")
        git(tmpw, "push", "-q", "origin", BRANCH)
    elif pre_dst_mode == "file_at_parent":
        os.makedirs(os.path.join(tmpw, "db"), exist_ok=True)
        open(os.path.join(tmpw, "db/raw"), "w").write("file\n")
        git(tmpw, "add", "db/raw")
        git(tmpw, "commit", "-q", "-m", "file at db/raw")
        git(tmpw, "push", "-q", "origin", BRANCH)

    env = {"HOME": home, "PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}
    return cd, home, org, wt, tmpw, r_sha, dg, env

def run_41(env, dg, extra_env=None, before_confirm=None, bad_confirm=None):
    e = dict(env, **(extra_env or {}))
    script = f"ID={RUN_ID} DG={dg}\n" + NEW41
    p = subprocess.Popen(["bash", "-c", script], env=e, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out = []
    sent = False
    while True:
        l = p.stdout.readline()
        if not l: break
        out.append(l)
        if not sent and "여덟 글자 " in l:
            if before_confirm:
                before_confirm()
            m = re.search(r"여덟 글자 ([0-9a-f]{8}) 를", l)
            val = bad_confirm if bad_confirm is not None else m.group(1)
            p.stdin.write(val + "\n")
            p.stdin.flush()
            sent = True
    p.stdin.close()
    err = p.stderr.read()
    rc = p.wait()
    return rc, "".join(out), err

def last_err(out, err):
    lines = [l.strip() for l in (out + "\n" + err).splitlines() if "⛔" in l or "✅" in l or "stale info" in l or "rejected" in l]
    return " | ".join(lines[:3])

print("=== 1. CR status & schema variants on origin tip ===")
def mut_status(val):
    def f(d, s1):
        k = list(d.keys())[0]
        if val == "__DEL__":
            d[k].pop("status", None)
        else:
            d[k]["status"] = val
        return d
    return f

cr_cases = [
    ("status_omitted", mut_status("__DEL__")),
    ("status_active", mut_status("active")),
    ("status_closed", mut_status("closed")),
    ("status_void", mut_status("void")),
    ("status_superseded", mut_status("superseded")),
    ("status_active_pending", mut_status("active_pending")),
    ("status_empty", mut_status("")),
    ("status_null", mut_status(None)),
    ("status_bool_true", mut_status(True)),
    ("status_int_1", mut_status(1)),
    ("status_list", mut_status(["active"])),
    ("wrong_run", lambda d, s1: {"V1_기록_봉인": {"런": "gbthv1_20261221_000000", "봉인_sha256": s1}}),
    ("wrong_sha", lambda d, s1: {"V1_기록_봉인": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": "a"*64}}),
    ("missing_key", lambda d, s1: {"other": {}}),
    ("two_keys", lambda d, s1: {"V1_기록_봉인_1": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": s1}, "V1_기록_봉인_2": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": s1}}),
    ("nondict_val", lambda d, s1: {"V1_기록_봉인": "active"}),
    ("dup_json_key", lambda d, s1: '{"V1_기록_봉인": {"런": "gbthv1_%s", "봉인_sha256": "%s", "status": "closed", "status": "active"}}' % (RUN_ID, s1)),
]
for name, fn in cr_cases:
    _, _, _, _, _, _, dg, env = setup_repo(f"cr_{name}", card_mut=fn)
    rc, out, err = run_41(env, dg)
    print(f"  {name:24s} -> rc={rc} | {last_err(out, err)[:110]}")

print("\n=== 2. DST collision & remote rewrite / advance / TOCTOU lease ===")
for name, kw in [
    ("dst_same_dg", dict(pre_dst_mode="same_dg")),
    ("dst_diff_content", dict(pre_dst_mode="diff_content")),
    ("dst_file_at_dst", dict(pre_dst_mode="file_at_dst")),
    ("dst_file_at_parent", dict(pre_dst_mode="file_at_parent")),
    ("origin_rewritten", dict(origin_advance="rewrite")),
    ("origin_advanced_mk", dict(origin_advance="advance")),
]:
    _, _, _, _, _, _, dg, env = setup_repo(name, **kw)
    rc, out, err = run_41(env, dg)
    print(f"  {name:24s} -> rc={rc} | {last_err(out, err)[:110]}")

# TOCTOU: advance origin AFTER fetch? Wait: fetch happens AFTER confirm! So to test lease between fetch and push, use a pre-receive/update hook or wrap git? Even easier: put a git wrapper? No — even cleaner: use a server-side? No, pre-receive runs during push! Better: advance origin using a thin git shim ONLY on `fetch` (after real fetch finishes, advance bare origin before `push` runs!).
def test_toctou(mode):
    cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo(f"toctou_{mode}")
    shim = os.path.join(cd, "bin")
    os.makedirs(shim)
    # After fetch finishes, mutate origin (advance or rewind) so push hits lease!
    if mode == "advance":
        mutate = f'''
echo toctou > "{tmpw}/toctou.txt"
/usr/bin/git -C "{tmpw}" add toctou.txt
/usr/bin/git -C "{tmpw}" commit -q -m toctou
/usr/bin/git -C "{tmpw}" push -q origin "{BRANCH}"
'''
    else:
        # Advance origin once first so we can rewind back to parent after fetch!
        open(os.path.join(tmpw, "adv.txt"), "w").write("adv\n")
        git(tmpw, "add", "adv.txt"); git(tmpw, "commit", "-q", "-m", "adv"); git(tmpw, "push", "-q", "origin", BRANCH)
        prev = git(tmpw, "rev-parse", "HEAD^").decode().strip()
        mutate = f'/usr/bin/git -C "{org}" update-ref "refs/heads/{BRANCH}" "{prev}"\n'
    open(os.path.join(shim, "git"), "w").write(f'''#!/bin/bash
/usr/bin/git "$@"
rc=$?
for a in "$@"; do
  if [ "$a" = "fetch" ]; then
    {mutate}
    break
  fi
done
exit $rc
''')
    os.chmod(os.path.join(shim, "git"), 0o755)
    rc, out, err = run_41(env, dg, extra_env={"PATH": shim + ":" + env["PATH"]})
    print(f"  toctou_{mode:17s} -> rc={rc} | {last_err(out, err)[:110]}")

test_toctou("advance")
test_toctou("rewind")

print("\n=== 3. mk() tree preservation (symlink + non-ASCII Korean + gitlink 160000) ===")
cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo("mk_special", extra_origin_tree="special")
rc, out, err = run_41(env, dg)
tip = git(org, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
tree_ls = git(org, "ls-tree", tip).decode("utf-8", "replace")
wt_status = git(wt, "status", "--porcelain").decode()
print(f"  mk_special -> rc={rc}, wt_clean={wt_status == ''}")
for l in tree_ls.splitlines():
    print("   ", l)

print("\n=== 4. Wrong remote: pushurl / GIT_CONFIG_GLOBAL pushInsteadOf / remote.origin.push / commit.gpgsign ===")
# 4a) remote.origin.pushurl pointing to a DIFFERENT bare repo B at same commit U!
cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo("pushurl_hijack")
org_b = os.path.join(cd, "origin_B.git")
shutil.copytree(org, org_b)
u_before = git(org, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
git(wt, "config", "remote.origin.pushurl", org_b)
rc, out, err = run_41(env, dg)
u_org = git(org, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
u_orgb = git(org_b, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
print(f"  pushurl_hijack -> rc={rc} | real_origin_moved={u_org != u_before} | wrong_repo_B_moved={u_orgb != u_before} | {last_err(out, err)[:80]}")

# 4b) GIT_CONFIG_GLOBAL with url.<org_b>.pushInsteadOf = <org>
cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo("gitconfig_global_hijack")
org_b = os.path.join(cd, "origin_B.git")
shutil.copytree(org, org_b)
u_before = git(org, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
gcfg = os.path.join(cd, "evil.gitconfig")
open(gcfg, "w").write(f'[url "{org_b}"]\n\tpushInsteadOf = {org}\n')
rc, out, err = run_41(env, dg, extra_env={"GIT_CONFIG_GLOBAL": gcfg})
u_org = git(org, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
u_orgb = git(org_b, "rev-parse", f"refs/heads/{BRANCH}").decode().strip()
print(f"  GIT_CONFIG_GLOBAL hijack -> rc={rc} | real_origin_moved={u_org != u_before} | wrong_repo_B_moved={u_orgb != u_before} | {last_err(out, err)[:80]}")

# 4c) remote.origin.push refspec hijacked
cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo("push_refspec")
git(wt, "config", "remote.origin.push", "+refs/heads/*:refs/heads/hijack/*")
rc, out, err = run_41(env, dg)
refs = git(org, "for-each-ref", "--format=%(refname)").decode().splitlines()
print(f"  remote.origin.push -> rc={rc} | origin_refs={refs}")

# 4d) commit.gpgsign=true when U != P (mk() runs commit-tree!)
cd, home, org, wt, tmpw, r_sha, dg, env = setup_repo("gpgsign_mk", origin_advance="advance")
git(wt, "config", "commit.gpgsign", "true")
git(wt, "config", "gpg.program", "/bin/false")
rc, out, err = run_41(env, dg)
print(f"  commit.gpgsign=true in mk() -> rc={rc} | {last_err(out, err)[:110]}")