import hashlib, json, os, re, shutil, subprocess, tempfile

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
md = open(DOC, encoding="utf-8").read()

def extract_fence(heading):
    idx = md.find(heading)
    return re.search(r"```bash\n(.*?)\n```", md[idx:], re.S).group(1) + "\n"

F2 = extract_fence("## 2. ")
F4 = extract_fence("## 4. ")
F5 = extract_fence("## 5. ")

# Inspect ALL lines outside the subshell in F2, F4, F5 statically first
def split_subshell(block):
    lines = block.splitlines()
    sub_idx = next(i for i, l in enumerate(lines) if "IFS=$' \\t\\n'" in l)
    return {"before_subshell": lines[:sub_idx], "subshell_start_line": sub_idx + 1, "last_line": lines[-1]}

static = {"sec2": split_subshell(F2), "sec4": split_subshell(F4), "sec5": split_subshell(F5)}

# Build a clean fake HOME + bare git repo + fake tools to test IFS on §2, §4, §5!
results = []

def run_bash_with_ifs(script, ifs_setup, cwd, env_extra):
    env = os.environ.copy()
    env["PATH"] = env_extra.pop("PATH", "/tmp/venv_agy_theta/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin")
    env.update(env_extra)
    full = f"{ifs_setup}\n{script}"
    proc = subprocess.run(["bash", "--norc", "--noprofile", "-c", full], cwd=cwd, env=env, capture_output=True, text=True, timeout=60)
    return proc.returncode, proc.stdout, proc.stderr

# Test 1: Check §2, §4, §5 VOID parsing & subshell behavior under hostile IFS (both unexported and exported)
ifs_variants = [
    ("nl_tab", "IFS=$'\\n\\t'"),
    ("comma", "IFS=','"),
    ("colon", "IFS=':'"),
    ("empty", "IFS=''"),
    ("zero", "IFS='0'"),
    ("slash", "IFS='/'"),
    ("exported_comma", "export IFS=','"),
    ("exported_slash", "export IFS='/'"),
    ("exported_nl_tab", "export IFS=$'\\n\\t'"),
    ("exported_zero", "export IFS='0'"),
]

# Build a minimal test fixture for §2 (check ① VOID walk + ② git fetch/worktree + ③ pin check -> stop at mocked ④ runner)
# and §4 (full end-to-end collection to bare remote!)
# and §5 (check ① VOID rejection + normal judge path up to v1-judge!)

def setup_git_env(base):
    origin = os.path.join(base, "origin.git")
    subprocess.run(["git", "init", "--bare", "-q", origin], check=True)
    # Create a tiny repo with real pinned files from REPO on branch claude/evac-2026-12-16
    work = os.path.join(base, "seed")
    subprocess.run(["git", "init", "-q", work], check=True)
    subprocess.run(["git", "-C", work, "checkout", "-q", "-b", "claude/evac-2026-12-16"], check=True)
    subprocess.run(["git", "-C", work, "config", "user.name", "tester"], check=True)
    subprocess.run(["git", "-C", work, "config", "user.email", "tester@example.invalid"], check=True)
    # Copy required files from REPO
    rels = [
        "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md",
        "tools/wad/run_gb_theta_uma_kgy.sh",
        "tools/wad/gb_theta_uma.py",
        "tools/wad/gb_csl_bicrystal.py",
        "tools/wad/gb_rigid_separation.py",
        "tools/wad/relax_uma_d3.py",
        "tools/wad/se_sym_slab.py",
        "db/properties/uma_checkpoint_provenance_2026_09_13.json",
        "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json",
        "db/properties/dem_req03_gb_separation_010_result_2026_12_08.json",
        "db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv",
        "kb/open_items.md",
    ]
    for r in rels:
        dst = os.path.join(work, r)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(REPO, r), dst)
    for drel in ("db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25", "db/raw/dem_req03_gb_sep_010_398866"):
        shutil.copytree(os.path.join(REPO, drel), os.path.join(work, drel))
    subprocess.run(["git", "-C", work, "add", "."], check=True)
    subprocess.run(["git", "-C", work, "commit", "-q", "-m", "seed"], check=True)
    subprocess.run(["git", "-C", work, "remote", "add", "origin", origin], check=True)
    subprocess.run(["git", "-C", work, "push", "-q", "origin", "claude/evac-2026-12-16"], check=True)
    commit_sha = subprocess.check_output(["git", "-C", work, "rev-parse", "HEAD"], text=True).strip()
    return origin, commit_sha

def make_fake_bin(base, void_sha, void_seal_path):
    fbin = os.path.join(base, "fbin")
    os.makedirs(fbin, exist_ok=True)
    # Fake tmux (always no session, new-session fails so §2 stops cleanly at ⑤ or passes up to ④)
    open(os.path.join(fbin, "tmux"), "w").write("#!/bin/bash\nexit 1\n")
    # Fake hostname / id / getent for §4 (RFC test addresses only!)
    open(os.path.join(fbin, "id"), "w").write("#!/bin/bash\nif [ \"$1\" = -un ]; then echo testuser; else exec /usr/bin/id \"$@\"; fi\n")
    open(os.path.join(fbin, "hostname"), "w").write("#!/bin/bash\ncase \"$1\" in -s) echo testhost;; -I) echo '192.0.2.55 2001:db8::55';; *) echo testhost.example.invalid;; esac\n")
    open(os.path.join(fbin, "getent"), "w").write("#!/bin/bash\necho \"testuser:x:1000:1000::${HOME}:/bin/bash\"\n")
    # Wrapper sha256sum that returns real void_sha ONLY for the exact fake void seal content
    open(os.path.join(fbin, "sha256sum"), "w").write(f"""#!/bin/bash
if [ $# -eq 0 ]; then
  tmp=$(mktemp)
  cat > "$tmp"
  if cmp -s "$tmp" "{void_seal_path}" 2>/dev/null; then
    rm -f "$tmp"
    echo "{void_sha}  -"
    exit 0
  fi
  /usr/bin/sha256sum < "$tmp"
  rc=$?
  rm -f "$tmp"
  exit $rc
fi
exec /usr/bin/sha256sum "$@"
""")
    for fn in ("tmux", "id", "hostname", "getent", "sha256sum"):
        os.chmod(os.path.join(fbin, fn), 0o755)
    return fbin

with tempfile.TemporaryDirectory(prefix="gs_ifs_") as base:
    origin, commit_sha = setup_git_env(base)
    void_id = "gbthv1_20261218_091154"
    void_sha = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
    void_marker = os.path.join(base, "void_seal_bytes")
    open(void_marker, "w").write('{"void_standin": true}\n')
    fbin = make_fake_bin(base, void_sha, void_marker)

    # Extract pins from F4
    drv_sha = re.search(r"^DRV_SHA=([0-9a-f]{64})", F4, re.M).group(1)
    run_sha = re.search(r"^RUN_SHA=([0-9a-f]{64})", F4, re.M).group(1)
    code_sha = re.search(r"^CODE_SHA=([0-9a-f]{64})", F4, re.M).group(1)
    ck_sha = re.search(r"^CK=([0-9a-f]{64})", F4, re.M).group(1)

    for vname, ifs_setup in ifs_variants:
        # 1) Test §2 up through ③ (patch runner invocation at ④ to echo OK & exit 0 so we test ①②③ + IFS)
        H = os.path.join(base, f"H2_{vname}")
        os.makedirs(os.path.join(H, "work/runs", void_id, "out"), exist_ok=True)
        shutil.copy2(void_marker, os.path.join(H, "work/runs", void_id, "out/v1_uma_energies.json"))
        open(os.path.join(H, "work/runs", void_id, "done.txt"), "w").write("RC=0\n")
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", origin, os.path.join(H, "lldvar")], check=True)
        # Replace bash "$RN" --check with true so we test §2 ①②③ under hostile IFS (leaving §2 untouched up to ③)
        f2_probe = F2.replace('&& bash "$RN" --check', '&& echo "REACHED_STEP4" && exit 0')
        rc2, out2, err2 = run_bash_with_ifs(
            f2_probe, ifs_setup, H,
            {"HOME": H, "USER": "testuser", "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        )

        # 2) Test §4 full collection to a fresh bare remote copy under hostile IFS!
        orig4 = os.path.join(base, f"orig4_{vname}.git")
        shutil.copytree(origin, orig4)
        H4 = os.path.join(base, f"H4_{vname}")
        os.makedirs(os.path.join(H4, "work/runs", void_id, "out"), exist_ok=True)
        shutil.copy2(void_marker, os.path.join(H4, "work/runs", void_id, "out/v1_uma_energies.json"))
        open(os.path.join(H4, "work/runs", void_id, "done.txt"), "w").write("RC=0\n")
        # Create valid synthetic sealed run
        run_id = "20261221_063048"
        rd = os.path.join(H4, "work/runs", f"gbthv1_{run_id}")
        os.makedirs(os.path.join(rd, "out"), exist_ok=True)
        shutil.copytree(os.path.join(REPO, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"), os.path.join(rd, "in"))
        seal_obj = {
            "driver_sha256": drv_sha,
            "calc": {
                "checkpoint_sha256": ck_sha,
                "checkpoint": {"sha256": ck_sha, "source": "loaded_calc"},
                "loaded_checkpoint_sha256": ck_sha,
            },
            "note": "synthetic test seal",
        }
        seal_bytes = (json.dumps(seal_obj, indent=2) + "\n").encode()
        open(os.path.join(rd, "out/v1_uma_energies.json"), "wb").write(seal_bytes)
        s1 = hashlib.sha256(seal_bytes).hexdigest()
        open(os.path.join(rd, "out/v1_uma_energies.json.sha256"), "w").write(f"{s1}  v1_uma_energies.json\n")
        open(os.path.join(rd, "done.txt"), "w").write("RC=0 WALL_S=60 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:48+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
        open(os.path.join(rd, "node.txt"), "w").write(
            f"공유 RTX 3090 한 장\n"
            f"commit {commit_sha} · 드라이버 sha256 {drv_sha}\n"
            f"실행기 sha256 {run_sha}\n"
            f"코드 사본 sha256 목록 {code_sha} (블록 핀 · 시작 직전 다시 대조)\n"
            f"MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
            f"GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · 'Process-level GPU information is restricted.') · 카드 합계 ≤ 8000 MiB · 표본 3 개 (5 초 간격 · 메모리 + 사용률 한 조회) 마다 메모리 ≤ 8000 MiB · 사용률 ≤ 100 % (사용자 결정 12-17 '합계와 사용률' · 12-21 V1 한 번 사용률 조건 뺌 = 100 · D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off)\n"
        )
        open(os.path.join(rd, "gates.txt"), "w").write("GPU 제한 갈래 ✓\n")
        open(os.path.join(rd, "chain.log"), "w").write("ok\n")
        open(os.path.join(rd, "run.log"), "w").write("ok\n")
        open(os.path.join(rd, "preflight.log"), "w").write("ok\n")
        open(os.path.join(rd, "out/progress.txt"), "w").write(f"sealed_sha256={s1}\nverdict=봉인 끝\n")
        open(os.path.join(rd, "run.pid"), "w").write("999999\n")
        # Clone wt_gbth
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", orig4, os.path.join(H4, "work/wt_gbth")], check=True)
        rc4, out4, err4 = run_bash_with_ifs(
            F4, ifs_setup, H4,
            {"HOME": H4, "USER": "testuser", "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        )

        # 3) Test §5 void rejection & date expansion under hostile IFS
        # 3a) Forbidden void ID
        rc5_void_id, out5_vid, err5_vid = run_bash_with_ifs(
            F5, ifs_setup, os.path.join(H4, "work/wt_gbth"),
            {"HOME": H4, "USER": "testuser", "ID": "20261218_091154", "SHA": "0"*64, "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        )
        # 3b) Forbidden void SHA
        rc5_void_sha, out5_vsha, err5_vsha = run_bash_with_ifs(
            F5, ifs_setup, os.path.join(H4, "work/wt_gbth"),
            {"HOME": H4, "USER": "testuser", "ID": run_id, "SHA": void_sha, "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        )
        # 3c) Valid collected run on branch up to ② (check O= date expansion + PIN_PATHS split!)
        wt5 = os.path.join(base, f"wt5_{vname}")
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", orig4, wt5], check=True)
        rc5_valid, out5_val, err5_val = run_bash_with_ifs(
            F5, ifs_setup, wt5,
            {"HOME": H4, "USER": "testuser", "ID": run_id, "SHA": s1, "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        )
        # Note: rc5_valid should pass ① completely and stop at ② ("sha256 이 커밋된 open_items · 카드에 없다")!
        results.append({
            "ifs": vname,
            "sec2_rc": rc2, "sec2_reached_4": "REACHED_STEP4" in out2, "sec2_err": err2.strip(),
            "sec4_rc": rc4, "sec4_pushed": "== ⑥ push" in out4 and rc4 == 0, "sec4_tail": (out4 + err4).strip().splitlines()[-2:] if (out4 + err4).strip() else [],
            "sec5_void_id_stopped": rc5_void_id != 0 and "무효 런이다" in out5_vid,
            "sec5_void_sha_stopped": rc5_void_sha != 0 and "무효 런이다" in out5_vsha,
            "sec5_valid_reached_step2": "== ② 기록 먼저" in out5_val and "커밋된 open_items" in out5_val,
            "sec5_valid_rc": rc5_valid,
            "sec5_valid_err": err5_val.strip(),
        })

out = {"static_outside_subshell": static, "results": results}
open("/tmp/gs_probe_B/probe_03_ifs_redteam.json", "w", encoding="utf-8").write(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
for r in results:
    print(f"  {r['ifs']:18s} sec2={r['sec2_rc']}(s4={r['sec2_reached_4']}) sec4={r['sec4_rc']}(push={r['sec4_pushed']}) sec5(vid={r['sec5_void_id_stopped']},vsha={r['sec5_void_sha_stopped']},s2={r['sec5_valid_reached_step2']})")
    if r["sec4_rc"] != 0 or not r["sec2_reached_4"] or not r["sec5_valid_reached_step2"]:
        print("    DETAIL:", r)
