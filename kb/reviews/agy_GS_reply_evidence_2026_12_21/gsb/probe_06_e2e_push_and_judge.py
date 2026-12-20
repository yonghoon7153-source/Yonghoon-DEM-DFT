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
drv_sha = re.search(r"^DRV_SHA=([0-9a-f]{64})", F4, re.M).group(1)
run_sha = re.search(r"^RUN_SHA=([0-9a-f]{64})", F4, re.M).group(1)
code_sha = re.search(r"^CODE_SHA=([0-9a-f]{64})", F4, re.M).group(1)
ck_sha = re.search(r"^CK=([0-9a-f]{64})", F4, re.M).group(1)

VOID_ID = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"

# Part A: Full §4 end-to-end push proof of P1 leaks into a bare git remote
# Part B: Full 12-21 V1 rerun end-to-end (§2 -> runner e26c1da7 with 62/65/57% util -> §4 collect -> §5 v1-judge check)

with tempfile.TemporaryDirectory(prefix="gs_e2e_") as base:
    origin = os.path.join(base, "origin.git")
    subprocess.run(["git", "init", "--bare", "-q", origin], check=True)
    seed = os.path.join(base, "seed")
    subprocess.run(["git", "init", "-q", seed], check=True)
    subprocess.run(["git", "-C", seed, "checkout", "-q", "-b", "claude/evac-2026-12-16"], check=True)
    subprocess.run(["git", "-C", seed, "config", "user.name", "t"], check=True)
    subprocess.run(["git", "-C", seed, "config", "user.email", "t@example.invalid"], check=True)
    for r in (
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
    ):
        dst = os.path.join(seed, r)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(REPO, r), dst)
    for drel in ("db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25", "db/raw/dem_req03_gb_sep_010_398866"):
        shutil.copytree(os.path.join(REPO, drel), os.path.join(seed, drel))
    subprocess.run(["git", "-C", seed, "add", "."], check=True)
    subprocess.run(["git", "-C", seed, "commit", "-q", "-m", "seed"], check=True)
    subprocess.run(["git", "-C", seed, "remote", "add", "origin", origin], check=True)
    subprocess.run(["git", "-C", seed, "push", "-q", "origin", "claude/evac-2026-12-16"], check=True)
    commit_sha = subprocess.check_output(["git", "-C", seed, "rev-parse", "HEAD"], text=True).strip()

    void_marker = os.path.join(base, "void_seal_bytes")
    open(void_marker, "w").write('{"void_standin": true}\n')

    fbin = os.path.join(base, "fbin")
    os.makedirs(fbin)
    open(os.path.join(fbin, "tmux"), "w").write("#!/bin/bash\nexit 1\n")
    open(os.path.join(fbin, "id"), "w").write("#!/bin/bash\nif [ \"$1\" = -un ]; then echo alice; else exec /usr/bin/id \"$@\"; fi\n")
    open(os.path.join(fbin, "hostname"), "w").write("#!/bin/bash\ncase \"$1\" in -s) echo box;; -I) echo '192.0.2.10 2001:db8::10';; *) echo box.example.invalid;; esac\n")
    open(os.path.join(fbin, "getent"), "w").write("#!/bin/bash\necho \"alice:x:1000:1000::${HOME}:/bin/bash\"\n")
    open(os.path.join(fbin, "sha256sum"), "w").write(f"""#!/bin/bash
if [ $# -eq 0 ]; then
  tmp=$(mktemp)
  cat > "$tmp"
  if cmp -s "$tmp" "{void_marker}" 2>/dev/null; then
    rm -f "$tmp"
    echo "{VOID_SHA}  -"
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

    def run_s4_with_log(name, log_content, run_id="20261221_063048"):
        orig = os.path.join(base, f"orig_{name}.git")
        shutil.copytree(origin, orig)
        H = os.path.join(base, f"H_{name}")
        vd = os.path.join(H, "work/runs", VOID_ID)
        os.makedirs(os.path.join(vd, "out"), exist_ok=True)
        shutil.copy2(void_marker, os.path.join(vd, "out/v1_uma_energies.json"))
        open(os.path.join(vd, "done.txt"), "w").write("RC=0\n")

        rd = os.path.join(H, "work/runs", f"gbthv1_{run_id}")
        os.makedirs(os.path.join(rd, "out"), exist_ok=True)
        shutil.copytree(os.path.join(REPO, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"), os.path.join(rd, "in"))
        seal_obj = {
            "driver_sha256": drv_sha,
            "calc": {"checkpoint_sha256": ck_sha, "checkpoint": {"sha256": ck_sha, "source": "loaded_calc"}, "loaded_checkpoint_sha256": ck_sha},
        }
        sb = (json.dumps(seal_obj) + "\n").encode()
        open(os.path.join(rd, "out/v1_uma_energies.json"), "wb").write(sb)
        s1 = hashlib.sha256(sb).hexdigest()
        open(os.path.join(rd, "out/v1_uma_energies.json.sha256"), "w").write(f"{s1}  v1_uma_energies.json\n")
        open(os.path.join(rd, "done.txt"), "w").write("RC=0 WALL_S=60 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:48+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
        open(os.path.join(rd, "node.txt"), "w").write(
            f"공유 RTX 3090 한 장\n"
            f"commit {commit_sha} · 드라이버 sha256 {drv_sha}\n"
            f"실행기 sha256 {run_sha}\n"
            f"코드 사본 sha256 목록 {code_sha} (블록 핀 · 시작 직전 다시 대조)\n"
            f"MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
            f"GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · 'Process-level GPU information is restricted.') · 카드 합계 ≤ 8000 MiB · 표본 3 개 (5 초 간격 · 메모리 + 사용률 한 조회) 마다 메모리 ≤ 8000 MiB · 사용률 ≤ 100 % (사용자 결정 12-17 '합계와 사용률' · 12-21 V1 한 번 사용률 조건 뺌 = 100 · D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off)\n"
            f"GPU 제한 갈래 (드라이버 직전) — 계산 프로세스 조회 막힘 (종료 1 · 'Process-level GPU information is restricted.')\n"
        )
        open(os.path.join(rd, "gates.txt"), "w").write("  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 4152 / 24576 MiB · 계산 프로세스 조회 막힘 → 표본 3 개 (메모리 MiB / 사용률 %: 4152/61 · 4152/60 · 4152/59)\n")
        open(os.path.join(rd, "chain.log"), "w").write("ok\n")
        open(os.path.join(rd, "run.log"), "w", encoding="utf-8").write(log_content)
        open(os.path.join(rd, "preflight.log"), "w").write("ok\n")
        open(os.path.join(rd, "gpu_util.csv"), "w").write("0, 61\n5, 60\n10, 59\n")
        open(os.path.join(rd, "gpumem.csv"), "w").write("0, 4152\n5, 6420\n10, 6420\n")
        open(os.path.join(rd, "out/progress.txt"), "w").write(f"sealed_sha256={s1}\nverdict=봉인 끝\n")
        open(os.path.join(rd, "run.pid"), "w").write("999999\n")

        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", orig, os.path.join(H, "work/wt_gbth")], check=True)
        env = {"HOME": H, "USER": "alice", "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        p = subprocess.run(["bash", "--norc", "--noprofile", "-c", F4], cwd=H, env=env, capture_output=True, text=True, timeout=60)
        pushed_blob = None
        if p.returncode == 0:
            pushed_blob = subprocess.check_output(
                ["git", "--git-dir", orig, "show", f"claude/evac-2026-12-16:db/raw/dem_req03_gb_theta_v1_kgy_{run_id}/run.log"],
                text=True
            )
        return {
            "name": name, "rc": p.returncode,
            "pushed_to_remote": pushed_blob is not None,
            "payload_verbatim_in_remote": pushed_blob == log_content,
            "stdout_tail": (p.stdout + p.stderr).strip().splitlines()[-3:],
            "orig": orig, "s1": s1, "run_id": run_id, "H": H,
        }

    leak_proofs = []
    for lname, payload in [
        ("L01_overlap_title_ipv4", 'peer [192.0.](https://example.invalid "a [b]((c")2.8))\n'),
        ("L02_overlap_title_ipv6", 'peer [2001:db8:](https://example.invalid "a [b]((c"):77))\n'),
        ("L03_overlap_title_user", 'peer [ali](https://example.invalid "a [b]((c")ce))\n'),
        ("L04_overlap_title_host", 'peer [bo](https://example.invalid "a [b]((c")x))\n'),
        ("L05_title_2001_rparen", 'peer [192.0.](https://example.invalid "' + "a"*2005 + ')b")2.8\n'),
        ("L06_ansi_between_bracket_paren", "peer [192.0.]\x1b[0m(https://example.invalid/v(1))2.8\n"),
        ("L07_zwsp_between_bracket_paren", "peer [192.0.]\u200b(https://example.invalid/v(1))2.8\n"),
        ("L08_nested_brackets_link", "peer [a [b] 192.0.](https://example.invalid/v(1))2.8\n"),
        ("L09_multiline_valid_link_dest", "peer [192.0.](\nhttps://example.invalid/v(1))2.8\n"),
        ("L10_multiline_valid_link_title", 'peer [192.0.](https://example.invalid "a\nb)c")2.8\n'),
        ("L11_short_html_comment", "peer 192.0.<!-->2.8\n"),
        ("L12_hgroup_block_tag", "111<hgroup><b>192.0.</b>2.8</hgroup>\n"),
        ("L13_clean_1221_rerun", "step 1/15 ok\nstep 15/15 ok\n"),
    ]:
        r = run_s4_with_log(lname, payload)
        leak_proofs.append({k: v for k, v in r.items() if k not in ("orig", "H")})
        if lname == "L13_clean_1221_rerun":
            clean_res = r

    # Part B: Now test §5 (9a581990...) on the collected 12-21 V1 rerun!
    # Record seal sha256 in open_items.md and card, commit, and run §5 up through v1-judge invocation!
    wt5 = os.path.join(base, "wt5_clean")
    subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", clean_res["orig"], wt5], check=True)
    subprocess.run(["git", "-C", wt5, "config", "user.name", "judge_tester"], check=True)
    subprocess.run(["git", "-C", wt5, "config", "user.email", "judge@example.invalid"], check=True)
    # Record SHA in open_items.md & card (as required by §5 step ②)
    s1 = clean_res["s1"]
    with open(os.path.join(wt5, "kb/open_items.md"), "a", encoding="utf-8") as fh:
        fh.write(f"\n- test v1 seal {s1}\n")
    card_p = os.path.join(wt5, "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json")
    cj = json.load(open(card_p, encoding="utf-8"))
    cj["test_recorded_seal"] = s1
    json.dump(cj, open(card_p, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run(["git", "-C", wt5, "add", "kb/open_items.md", card_p], check=True)
    subprocess.run(["git", "-C", wt5, "commit", "-q", "-m", "record seal sha256"], check=True)
    env5 = {
        "HOME": clean_res["H"], "USER": "alice",
        "ID": clean_res["run_id"], "SHA": s1,
        "PATH": "/tmp/venv_agy_theta/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
    }
    p5 = subprocess.run(["bash", "--norc", "--noprofile", "-c", F5], cwd=wt5, env=env5, capture_output=True, text=True, timeout=60)
    # Note: our synthetic seal only has driver_sha256 & calc (no energies), so §5 should pass ALL of ① and ②,
    # invoke real gb_theta_uma.py v1-judge in ③, and v1-judge should exit 2 (incomplete synthetic seal) cleanly!
    # NEVER print any W/sigma values (there aren't any here anyway).
    sec5_e2e = {
        "rc": p5.returncode,
        "passed_step1_and_step2": "== ③ v1-judge" in p5.stdout,
        "invoked_real_v1_judge": "v1-judge 종료" in p5.stdout,
        "stdout": p5.stdout,
        "stderr": p5.stderr,
    }

    report = {"leak_proofs": leak_proofs, "sec5_e2e_1221_rerun": sec5_e2e}
    open("/tmp/gs_probe_B/probe_06_e2e_push_and_judge.json", "w", encoding="utf-8").write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print("=== END-TO-END §4 PUSH PROOFS ===")
    for lp in leak_proofs:
        print(f"  {lp['name']:34s} rc={lp['rc']} pushed={lp['pushed_to_remote']} verbatim={lp['payload_verbatim_in_remote']}")
    print("\n=== END-TO-END §5 12-21 RERUN JUDGEABILITY ===")
    print(json.dumps(sec5_e2e, indent=2, ensure_ascii=False))
