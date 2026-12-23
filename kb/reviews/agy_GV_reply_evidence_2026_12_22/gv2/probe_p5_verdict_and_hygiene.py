import hashlib, json, os, re, shutil, stat, subprocess, sys

NEW_REPO = "/tmp/gv_agy_1957613ef"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
LEDGER = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
DFTR = "db/properties/dem_req03_gb_separation_010_result_2026_12_08.json"
DFTC = "db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv"
V1R = "db/raw/dem_req03_gb_sep_010_398866"
BRANCH = "claude/friendly-meitner-lldvar"
RUN_ID = "20261221_063048"
DST = f"db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}"
PIN_PATHS = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]

ROOT = "/tmp/gv_agy_probe_2/p5"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT, exist_ok=True)

t = open(f"{NEW_REPO}/{DOC}", encoding="utf-8").read()
secs = re.split(r"(?m)^(?=## )", t)
NEW4 = re.search(r"```bash\n(.*?)\n```", [s for s in secs if s.startswith("## 4. ")][0], re.S).group(1)
NEW5 = re.search(r"```bash\n(.*?)\n```", [s for s in secs if s.startswith("## 5. ")][0], re.S).group(1)
assert hashlib.sha256((NEW4 + "\n").encode()).hexdigest()[:16] == "3653a2b472a84b68"
assert hashlib.sha256((NEW5 + "\n").encode()).hexdigest()[:16] == "fd6ab14db1e8c64b"

def git(repo, *args, env=None):
    e = dict(os.environ, **(env or {}))
    p = subprocess.run(["git", "-C", repo] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e)
    if p.returncode != 0:
        raise RuntimeError(f"git {args} failed: {p.stderr.decode('utf-8','replace')}")
    return p.stdout

def sha_b(b): return hashlib.sha256(b).hexdigest()

# Build a clean synthetic git repo (NO real separation-work values!) that runs verbatim NEW5 end-to-end to exit 0!
def build_s5_case(name, cc_mut=None, post_origin_mut=None, post_local_mut=None, wt_mut=None):
    cd = os.path.join(ROOT, name)
    org = os.path.join(cd, "origin.git")
    work = os.path.join(cd, "work")
    os.makedirs(work)
    subprocess.run(["git", "init", "--bare", "-q", org], check=True)
    subprocess.run(["git", "-C", work, "init", "-q", "-b", BRANCH], check=True)
    subprocess.run(["git", "-C", work, "config", "user.name", "tester"], check=True)
    subprocess.run(["git", "-C", work, "config", "user.email", "t@example.invalid"], check=True)

    ck = "a" * 64
    # Create synthetic pinned code files (stub gb_theta_uma.py verifies it runs from $JC, writes v1_gates.json, exits 0!)
    stub_driver = '''#!/usr/bin/env python3
import argparse, json, os, sys
ap = argparse.ArgumentParser()
ap.add_argument("cmd")
ap.add_argument("--sealed")
ap.add_argument("--sha256")
ap.add_argument("--driver_sha256")
ap.add_argument("--ckpt_sha256")
ap.add_argument("--json")
a = ap.parse_args()
# Prove we ran from extracted JC copy, not working tree!
here = os.path.abspath(__file__)
open(a.json, "w", encoding="utf-8").write(json.dumps({"V1_pass": True, "ran_from": here}))
print("V1 ① 통과 · ② 통과 → V1 통과")
sys.exit(0)
'''
    code_contents = {
        "tools/wad/run_gb_theta_uma_kgy.sh": "#!/bin/bash\necho runner\n",
        "tools/wad/gb_theta_uma.py": stub_driver,
        "tools/wad/gb_csl_bicrystal.py": "# stub\n",
        "tools/wad/gb_rigid_separation.py": "# stub\n",
        "tools/wad/relax_uma_d3.py": "# stub\n",
        "tools/wad/se_sym_slab.py": "# stub\n",
    }
    pcl_lines = []
    for p in PIN_PATHS:
        fp = os.path.join(work, p)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        b = code_contents[p].encode("utf-8")
        open(fp, "wb").write(b)
        pcl_lines.append(f"{sha_b(b)}  {p}")
    pcl_text = "\n".join(pcl_lines)
    pcs = sha_b((pcl_text + "\n").encode("utf-8"))
    drs = sha_b(code_contents["tools/wad/gb_theta_uma.py"].encode("utf-8"))
    rns = sha_b(code_contents["tools/wad/run_gb_theta_uma_kgy.sh"].encode("utf-8"))

    # Write $DOC with PIN_CODE
    os.makedirs(os.path.join(work, os.path.dirname(DOC)), exist_ok=True)
    open(os.path.join(work, DOC), "w", encoding="utf-8").write(f"PIN_CODE='{pcl_text}'\n")
    # Write $LEDGER, $DFTR, $DFTC, $V1R
    os.makedirs(os.path.join(work, os.path.dirname(LEDGER)), exist_ok=True)
    open(os.path.join(work, LEDGER), "w", encoding="utf-8").write(json.dumps({"기준_체크포인트": {"sha256": ck}}, ensure_ascii=False))
    open(os.path.join(work, DFTR), "w", encoding="utf-8").write('{"synthetic": true}\n')
    open(os.path.join(work, DFTC), "w", encoding="utf-8").write('delta_A,dE_per_A_J_m2\n0.0,0.0\n')
    os.makedirs(os.path.join(work, V1R), exist_ok=True)
    open(os.path.join(work, V1R, "manifest.json"), "w").write('{"synthetic": true}\n')
    open(os.path.join(work, V1R, "SHA256SUMS"), "w").write('')
    open(os.path.join(work, V1R, "01_d00p00.in"), "w").write('synthetic\n')

    # Write placeholder card & open_items
    os.makedirs(os.path.join(work, "kb"), exist_ok=True)
    open(os.path.join(work, "kb/open_items.md"), "w").write("# open items\n")
    open(os.path.join(work, CARD), "w").write("{}\n")

    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "exec commit SC")
    sc = git(work, "rev-parse", "HEAD").decode().strip()

    # Build seal & update card + open_items
    seal_obj = {
        "schema": "gb_theta_uma_v1/v1",
        "driver_sha256": drs,
        "calc": {
            "kind": "uma",
            "checkpoint_sha256": ck,
            "checkpoint": {"sha256": ck, "source": "loaded_calc"},
            "loaded_checkpoint_sha256": ck,
        },
    }
    seal_b = json.dumps(seal_obj).encode("utf-8")
    s1 = sha_b(seal_b)

    card_obj = {"V1_기록_봉인 (12-21)": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": s1}}
    open(os.path.join(work, CARD), "w", encoding="utf-8").write(json.dumps(card_obj, ensure_ascii=False))
    open(os.path.join(work, "kb/open_items.md"), "w", encoding="utf-8").write(f"# open items\n- seal {s1}\n")
    git(work, "add", CARD, "kb/open_items.md")
    git(work, "commit", "-q", "-m", "register seal")

    # Now create collection commit CC (author gbthv1)
    os.makedirs(os.path.join(work, DST), exist_ok=True)
    node_txt = (
        f"commit {sc} · 드라이버 sha256 {drs}\n"
        f"실행기 sha256 {rns}\n"
        f"코드 사본 sha256 목록 {pcs} (블록 핀 · 시작 직전 다시 대조)\n"
    ).encode("utf-8")
    files = {
        "v1_uma_energies.json": seal_b,
        "v1_uma_energies.json.sha256": f"{s1}  v1_uma_energies.json\n".encode(),
        "node.txt": node_txt,
        "done.txt": b"RC=0 WALL_S=10 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:30:58+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n",
        "progress.txt": f"sealed_sha256={s1}\nverdict=봉인 끝\n".encode(),
        "run.log": b"ok\n",
    }
    if cc_mut:
        cc_mut(work, DST, files, s1)
    else:
        raw_lines = []
        for k in sorted(files):
            open(os.path.join(work, DST, k), "wb").write(files[k])
            raw_lines.append(f"{sha_b(files[k])}  {k}\n")
        open(os.path.join(work, DST, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
        git(work, "add", "-f", "--", DST)
    git(work, "-c", "user.name=gbthv1", "-c", "user.email=gbthv1@localhost",
        "-c", "author.name=gbthv1", "-c", "author.email=gbthv1@localhost",
        "-c", "committer.name=gbthv1", "-c", "committer.email=gbthv1@localhost",
        "commit", "-q", "-m", "collect")
    git(work, "remote", "add", "origin", org)
    git(work, "push", "-q", "origin", BRANCH)

    # Make a separate judge clone
    judge = os.path.join(cd, "judge")
    subprocess.run(["git", "clone", "-q", "-b", BRANCH, org, judge], check=True)

    # Optional origin-only mutation AFTER judge cloned (tests stale HEAD / origin card closed!)
    if post_origin_mut:
        post_origin_mut(work, org, s1)
    # Optional local-only unpushed mutation in judge
    if post_local_mut:
        post_local_mut(judge, s1)
    # Optional working-tree mutation in judge
    if wt_mut:
        wt_mut(judge, DST, s1)

    return cd, org, work, judge, s1

def run_s5(judge, s1, prefix_sh="", env_extra=None):
    env = {"HOME": os.path.dirname(judge), "PATH": os.environ["PATH"], "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}
    if env_extra: env.update(env_extra)
    script = f"{prefix_sh}\nID={RUN_ID}; SHA={s1};\n" + NEW5
    p = subprocess.run(["bash", "-c", script], cwd=judge, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return p.returncode, p.stdout, p.stderr

def brief(out, err):
    ls = [l.strip() for l in (out + "\n" + err).splitlines() if any(k in l for k in ("✅", "⛔", "V1 ①", "v1-judge"))]
    return " | ".join(ls[:3])

print("=== 1. §5 Baseline happy path ===")
_, _, _, j, s1 = build_s5_case("s5_happy")
rc, out, err = run_s5(j, s1)
frefs = git(j, "for-each-ref", "--format=%(refname)", "refs/gbthv1/").decode().strip()
print(f"  happy -> rc={rc} | residual_refs={frefs!r} | {brief(out, err)[:110]}")

print("\n=== 2. §5 Adversarial bypass tests ===")
# 5A: Stale HEAD when origin closed V1_기록_봉인.status = "closed"
def close_origin_card(work, org, s1):
    cd = json.loads(open(os.path.join(work, CARD), encoding="utf-8").read())
    k = list(cd.keys())[0]; cd[k]["status"] = "closed"
    open(os.path.join(work, CARD), "w", encoding="utf-8").write(json.dumps(cd, ensure_ascii=False))
    git(work, "add", CARD); git(work, "commit", "-q", "-m", "close card on origin")
    git(work, "push", "-q", "origin", BRANCH)

_, _, _, j, s1 = build_s5_case("s5_stale_head_closed_origin", post_origin_mut=close_origin_card)
rc, out, err = run_s5(j, s1)
print(f"  5A stale_HEAD_origin_closed  -> rc={rc} | {brief(out, err)[:110]}")

# 5B: Origin has status=void, local unpushed commit on HEAD forges status=active + open_items!
def forge_local_card(judge, s1):
    cd = json.loads(open(os.path.join(judge, CARD), encoding="utf-8").read())
    k = list(cd.keys())[0]; cd[k]["status"] = "active"
    open(os.path.join(judge, CARD), "w", encoding="utf-8").write(json.dumps(cd, ensure_ascii=False))
    git(judge, "-c", "user.name=f", "-c", "user.email=f@example.invalid", "add", CARD)
    git(judge, "-c", "user.name=f", "-c", "user.email=f@example.invalid", "commit", "-q", "-m", "local forge")

_, _, _, j, s1 = build_s5_case("s5_local_forged_card", post_origin_mut=close_origin_card, post_local_mut=forge_local_card)
# Also pull origin first then forge locally so origin truly is void BEFORE local commit!
git(j, "reset", "--hard", "-q", f"origin/{BRANCH}")
git(j, "fetch", "-q", "origin", BRANCH)
git(j, "reset", "--hard", "-q", "FETCH_HEAD")
forge_local_card(j, s1)
rc, out, err = run_s5(j, s1)
print(f"  5B local_unpushed_forge_card -> rc={rc} | {brief(out, err)[:110]}")

# 5C: Working tree $D replaced by directory symlink to a copy
def wt_dir_symlink(judge, dst, s1):
    bak = os.path.join(os.path.dirname(judge), "dst_copy")
    shutil.move(os.path.join(judge, dst), bak)
    os.symlink(bak, os.path.join(judge, dst))

_, _, _, j, s1 = build_s5_case("s5_wt_dir_symlink", wt_mut=wt_dir_symlink)
rc, out, err = run_s5(j, s1)
print(f"  5C wt_dir_symlink            -> rc={rc} | {brief(out, err)[:110]}")

# 5D: Working tree $D/node.txt and $D/RAW_SHA256SUMS replaced by symlinks to copies
def wt_file_symlinks(judge, dst, s1):
    ext = os.path.join(os.path.dirname(judge), "ext_files")
    os.makedirs(ext, exist_ok=True)
    for fn in ("node.txt", "RAW_SHA256SUMS", "v1_uma_energies.json.sha256"):
        shutil.move(os.path.join(judge, dst, fn), os.path.join(ext, fn))
        os.symlink(os.path.join(ext, fn), os.path.join(judge, dst, fn))

_, _, _, j, s1 = build_s5_case("s5_wt_file_symlinks", wt_mut=wt_file_symlinks)
rc, out, err = run_s5(j, s1)
print(f"  5D wt_node_rawsums_symlinks  -> rc={rc} | {brief(out, err)[:110]}")

# 5E: $CC committed with mode 100755 on run.log
def cc_exec_mode(work, dst, files, s1):
    raw_lines = []
    for k in sorted(files):
        fp = os.path.join(work, dst, k)
        open(fp, "wb").write(files[k])
        if k == "run.log": os.chmod(fp, 0o755)
        raw_lines.append(f"{sha_b(files[k])}  {k}\n")
    open(os.path.join(work, dst, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
    git(work, "add", "-f", "--", dst)

_, _, _, j, s1 = build_s5_case("s5_cc_exec_100755", cc_mut=cc_exec_mode)
rc, out, err = run_s5(j, s1)
print(f"  5E cc_exec_mode_100755       -> rc={rc} | {brief(out, err)[:110]}")

# 5F: $CC committed with symlink 120000 at extra.txt -> "dummy_target" AND disk replaced by regular file "dummy_target"
def cc_symlink_120000(work, dst, files, s1):
    raw_lines = []
    for k in sorted(files):
        open(os.path.join(work, dst, k), "wb").write(files[k])
        raw_lines.append(f"{sha_b(files[k])}  {k}\n")
    os.symlink("dummy_target", os.path.join(work, dst, "extra.txt"))
    raw_lines.append(f"{sha_b(b'dummy_target')}  extra.txt\n")
    raw_lines.sort()
    open(os.path.join(work, dst, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
    git(work, "add", "-f", "--", dst)

def wt_replace_symlink_with_file(judge, dst, s1):
    p = os.path.join(judge, dst, "extra.txt")
    os.unlink(p)
    open(p, "wb").write(b"dummy_target")

_, _, _, j, s1 = build_s5_case("s5_cc_symlink_120000", cc_mut=cc_symlink_120000, wt_mut=wt_replace_symlink_with_file)
rc, out, err = run_s5(j, s1)
print(f"  5F cc_symlink_120000_on_disk -> rc={rc} | {brief(out, err)[:110]}")

# 5G: $CC committed missing done.txt & progress.txt (and omitted from RAW_SHA256SUMS)
def cc_missing_done_prog(work, dst, files, s1):
    files = {k: v for k, v in files.items() if k not in ("done.txt", "progress.txt")}
    raw_lines = []
    for k in sorted(files):
        open(os.path.join(work, dst, k), "wb").write(files[k])
        raw_lines.append(f"{sha_b(files[k])}  {k}\n")
    open(os.path.join(work, dst, "RAW_SHA256SUMS"), "w").write("".join(raw_lines))
    git(work, "add", "-f", "--", dst)

_, _, _, j, s1 = build_s5_case("s5_cc_missing_done_prog", cc_mut=cc_missing_done_prog)
rc, out, err = run_s5(j, s1)
print(f"  5G cc_missing_done_progress  -> rc={rc} | {brief(out, err)[:110]}")

# 5H: Tampered working tree tests (driver, DFT_CSV, LEDGER, extra file in $D, symlink seal)
def wt_tamper_driver_and_dft(judge, dst, s1):
    open(os.path.join(judge, "tools/wad/gb_theta_uma.py"), "w").write("import sys; print('TAMPERED'); sys.exit(99)\n")
    open(os.path.join(judge, DFTC), "w").write("tampered\n")

_, _, _, j, s1 = build_s5_case("s5_tamper_driver_dft", wt_mut=wt_tamper_driver_and_dft)
rc, out, err = run_s5(j, s1)
print(f"  5H wt_tampered_driver_dft    -> rc={rc} (should pass via $JC isolation) | {brief(out, err)[:90]}")

def wt_tamper_ledger(judge, dst, s1):
    open(os.path.join(judge, LEDGER), "w", encoding="utf-8").write(json.dumps({"기준_체크포인트": {"sha256": "b"*64}}, ensure_ascii=False))

_, _, _, j, s1 = build_s5_case("s5_tamper_ledger", wt_mut=wt_tamper_ledger)
rc, out, err = run_s5(j, s1)
print(f"  5I wt_tampered_ledger        -> rc={rc} (should fail) | {brief(out, err)[:90]}")

def wt_seal_symlink(judge, dst, s1):
    p = os.path.join(judge, dst, "v1_uma_energies.json")
    t2 = os.path.join(os.path.dirname(judge), "seal_copy.json")
    shutil.move(p, t2); os.symlink(t2, p)

_, _, _, j, s1 = build_s5_case("s5_wt_seal_symlink", wt_mut=wt_seal_symlink)
rc, out, err = run_s5(j, s1)
print(f"  5J wt_seal_symlink           -> rc={rc} (should fail at h64) | {brief(out, err)[:90]}")

def wt_extra_file(judge, dst, s1):
    open(os.path.join(judge, dst, "rogue.txt"), "w").write("x\n")

_, _, _, j, s1 = build_s5_case("s5_wt_extra_file", wt_mut=wt_extra_file)
rc, out, err = run_s5(j, s1)
print(f"  5K wt_extra_file             -> rc={rc} (should fail) | {brief(out, err)[:90]}")

print("\n=== 3. §5 Shell hygiene tests ===")
hygiene_cases = [
    ("IFS_colon_noclobber_noglob_nocasematch", "IFS=:; set -C -f; shopt -s nocasematch nullglob failglob nocaseglob dotglob", None),
    ("set_eu_pipefail", "set -e -u -o pipefail", None),
    ("LC_ALL_C", "", {"LC_ALL": "C", "LANG": "C"}),
    ("inherited_GIT_DIR", "", {"GIT_DIR": "/nonexistent_git_dir", "GIT_WORK_TREE": "/nonexistent_wt"}),
    ("readonly_GLOBIGNORE", "GLOBIGNORE='*'; readonly GLOBIGNORE", None),
]
for hname, psh, eex in hygiene_cases:
    _, _, _, j, s1 = build_s5_case(f"s5_hyg_{hname}")
    rc, out, err = run_s5(j, s1, prefix_sh=psh, env_extra=eex)
    print(f"  {hname:40s} -> rc={rc} | {brief(out, err)[:90]}")

# Test GIT_CONFIG_GLOBAL on §5 redirecting origin to an evil bare repo!
cd, org, work, j, s1 = build_s5_case("s5_gitconfig_global")
evil_org = os.path.join(cd, "evil_origin.git")
subprocess.run(["git", "init", "--bare", "-q", evil_org], check=True)
gcfg = os.path.join(cd, "evil.gitconfig")
open(gcfg, "w").write(f'[url "{evil_org}"]\n\tinsteadOf = {org}\n')
rc, out, err = run_s5(j, s1, env_extra={"GIT_CONFIG_GLOBAL": gcfg})
print(f"  {'GIT_CONFIG_GLOBAL_insteadOf':40s} -> rc={rc} (hijacked origin fetch!) | {brief(out, err)[:90]}")