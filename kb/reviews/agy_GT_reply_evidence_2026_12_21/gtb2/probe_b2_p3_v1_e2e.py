#!/usr/bin/env python3
"""GT-B2 Adversarial Probe 4: Fast P3 E2E simulation of 12-21 V1 run (gbthv1_20261221_063048)
produced at exact 4a09b2d70 blobs (§2 c382d2de11c1db4e, runner e26c1da775374e9c, amendment 6, 61% max util),
collected with UNMODIFIED §4 f126e98aca496fec, and judged with UNMODIFIED §5 9a5819908f2797a4.
Uses ONLY RFC test addresses (192.0.2.10, 2001:db8::10, box.example.invalid) and synthetic 0.0 eV energies.
NEVER reads or prints any W / ΔW / σ̄ numerical values.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

GIT_REPO = "/tmp/gt_review_repo"
WD_GT = "/tmp/gt_review_bd8e7d0cf"
DOC_REL = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
SRC_REL = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"
V1R_REL = "db/raw/dem_req03_gb_sep_010_398866"
CARD_REL = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
LED_REL = "db/properties/uma_checkpoint_provenance_2026_09_13.json"
DFTR_REL = "db/properties/dem_req03_gb_separation_010_result_2026_12_08.json"
DFTC_REL = "db/properties/dem_req03_gb_separation_010_result_2026_12_08_points.csv"
OPEN_REL = "kb/open_items.md"
VOID_ID = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
RUN_ID = "20261221_063048"
RUN_DIR = f"gbthv1_{RUN_ID}"
BR = "claude/evac-2026-12-16"

CODE_RELS = [
    "tools/wad/run_gb_theta_uma_kgy.sh",
    "tools/wad/gb_theta_uma.py",
    "tools/wad/gb_csl_bicrystal.py",
    "tools/wad/gb_rigid_separation.py",
    "tools/wad/relax_uma_d3.py",
    "tools/wad/se_sym_slab.py",
]

sys.path.insert(0, os.path.join(WD_GT, "tools", "wad"))
import relax_uma_d3 as U
import gb_rigid_separation as G

def extract_sec(md_text, sec_prefix):
    m = re.search(rf"^## {re.escape(sec_prefix)}.*?^```bash\n(.*?)^```", md_text, re.M | re.S)
    assert m
    return m.group(1)

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def git_out(cwd, *args):
    return subprocess.check_output(["git", "-C", cwd, *args], text=True).strip()

def git_blob(rev, rel):
    return subprocess.check_output(["git", "-C", GIT_REPO, "cat-file", "blob", f"{rev}:{rel}"])

md_gt = open(os.path.join(WD_GT, DOC_REL), encoding="utf-8").read()
SEC4 = extract_sec(md_gt, "4.")
SEC5 = extract_sec(md_gt, "5.")
fp4 = sha256_bytes(SEC4.encode("utf-8"))[:16]
fp5 = sha256_bytes(SEC5.encode("utf-8"))[:16]
assert fp4 == "f126e98aca496fec", fp4
assert fp5 == "9a5819908f2797a4", fp5

DRV_SHA = re.search(r"^DRV_SHA=([0-9a-f]{64})$", SEC4, re.M).group(1)
RUN_SHA = re.search(r"^RUN_SHA=([0-9a-f]{64})$", SEC4, re.M).group(1)
CODE_SHA = re.search(r"^CODE_SHA=([0-9a-f]{64})$", SEC4, re.M).group(1)
CK = re.search(r"^CK=([0-9a-f]{64})$", SEC4, re.M).group(1)

T = tempfile.mkdtemp(prefix="gt_b2_e2e_", dir="/tmp/gt_probe_B2")
report = {"fp4": fp4, "fp5": fp5, "steps": {}}

try:
    # Verify 4a09b2d70 is ancestor of bd8e7d0cf in real git repo
    is_anc = subprocess.run(["git", "-C", GIT_REPO, "merge-base", "--is-ancestor", "4a09b2d70", "bd8e7d0cf"]).returncode == 0

    # Collect exact list of files in SRC_REL and V1R_REL at 4a09b2d70
    src_files = git_out(GIT_REPO, "ls-tree", "--name-only", "4a09b2d70", f"{SRC_REL}/").splitlines()
    v1r_files = git_out(GIT_REPO, "ls-tree", "--name-only", "4a09b2d70", f"{V1R_REL}/").splitlines()
    v1r_files = [f for f in v1r_files if re.search(r"/([0-9][0-9]_[^/]*\.in|manifest\.json|SHA256SUMS)$", f)]
    all_files = sorted(set(CODE_RELS + [DOC_REL, CARD_REL, LED_REL, DFTR_REL, DFTC_REL, OPEN_REL] + src_files + v1r_files))

    # Build lightweight bare origin + 2 exact commits (commit 1 = 4a09b2d70 blobs, commit 2 = bd8e7d0cf blobs)
    orig = os.path.join(T, "origin.git")
    seed = os.path.join(T, "seed")
    subprocess.check_call(["git", "init", "--bare", "-q", orig])
    subprocess.check_call(["git", "init", "-q", "-b", BR, seed])

    def populate_and_commit(rev, msg):
        for rel in all_files:
            dst = os.path.join(seed, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "wb").write(git_blob(rev, rel))
        subprocess.check_call(["git", "-C", seed, "add", "-A"])
        subprocess.check_call(["git", "-C", seed, "-c", "user.name=seed", "-c", "user.email=seed@example.invalid", "commit", "-q", "-m", msg])
        return git_out(seed, "rev-parse", "HEAD")

    sc_full = populate_and_commit("4a09b2d70", "exact 4a09b2d70 blobs (V1 execution snapshot)")
    gt_full = populate_and_commit("bd8e7d0cf", "exact bd8e7d0cf blobs (GT-B fix bundle)")
    subprocess.check_call(["git", "-C", seed, "remote", "add", "origin", orig])
    subprocess.check_call(["git", "-C", seed, "push", "-q", "origin", f"refs/heads/{BR}"])

    report["steps"]["origin_setup"] = {
        "real_repo_4a09_ancestor_of_bd8e": is_anc,
        "sim_sc_4a09": sc_full, "sim_gt_bd8e": gt_full,
        "sc_sec2_fp": sha256_bytes(extract_sec(git_blob("4a09b2d70", DOC_REL).decode(), "2.").encode())[:16],
        "gt_sec2_fp": sha256_bytes(extract_sec(git_blob("bd8e7d0cf", DOC_REL).decode(), "2.").encode())[:16],
        "files_in_snapshot": len(all_files),
    }

    # 2. Setup mock kgy HOME + ~/work/wt_gbth (real linked worktree from ~/lldvar at sc_full)
    h = os.path.join(T, "kgy_home")
    main_wt = os.path.join(h, "lldvar")
    wt = os.path.join(h, "work", "wt_gbth")
    runs = os.path.join(h, "work", "runs")
    os.makedirs(os.path.join(h, "work"), exist_ok=True)
    subprocess.check_call(["git", "clone", "-q", "-b", BR, orig, main_wt])
    subprocess.check_call(["git", "-C", main_wt, "worktree", "add", "-q", "--detach", wt, sc_full])

    # 3. Populate ~/work/runs: void run, legit gate-stop history (no out/), and synthetic 12-21 V1 run
    void_magic = b'{"synthetic_void_sentinel":"gbthv1_20261218_091154"}\n'
    void_dir = os.path.join(runs, VOID_ID)
    os.makedirs(os.path.join(void_dir, "out"), exist_ok=True)
    open(os.path.join(void_dir, "out", "v1_uma_energies.json"), "wb").write(void_magic)
    open(os.path.join(void_dir, "out", "v1_uma_energies.json.sha256"), "w").write(f"{VOID_SHA}  v1_uma_energies.json\n")
    open(os.path.join(void_dir, "done.txt"), "w").write("RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")

    gs_dir = os.path.join(runs, "gbthv1_20261218_090711")
    os.makedirs(gs_dir, exist_ok=True)
    open(os.path.join(gs_dir, "STOPPED.txt"), "w").write("STOP: GPU threshold\n")
    open(os.path.join(gs_dir, "done.txt"), "w").write("RC=2 WALL_S=5 START=2026-12-18T09:07:11+0900 END=2026-12-18T09:07:16+0900 PREFLIGHT_RC=- DRIVER_RC=-\n")
    open(os.path.join(gs_dir, "chain.log"), "w").write("gate stop\n")

    jd = os.path.join(runs, RUN_DIR)
    os.makedirs(os.path.join(jd, "out"), exist_ok=True)
    shutil.copytree(os.path.join(WD_GT, SRC_REL), os.path.join(jd, "in"))

    man = json.load(open(os.path.join(jd, "in", "manifest.json"), encoding="utf-8"))
    in_shas = {"manifest.json": sha256_bytes(open(os.path.join(jd, "in", "manifest.json"), "rb").read()),
               "SHA256SUMS": sha256_bytes(open(os.path.join(jd, "in", "SHA256SUMS"), "rb").read())}
    for fn in sorted(os.listdir(os.path.join(jd, "in"))):
        if fn.endswith(".in"):
            in_shas[fn] = sha256_bytes(open(os.path.join(jd, "in", fn), "rb").read())

    main_pts = [p for p in man["points"] if p.get("kind") == "main"]
    synth_w_sha = "1" * 64
    aux_loads = [{"relpath": rp, "sha256": U._UMA_AUX_PKG_SHA256[rp], "count": 1} for rp in sorted(U._UMA_AUX_PKG_RELPATHS)]
    seal_obj = {
        "schema": "gb_theta_uma_v1/v1",
        "area_A2": man["area_A2"],
        "driver_sha256": DRV_SHA,
        "calc": {
            "calc": "uma", "model": "uma-s-1p1", "task": "omat", "inference_settings": "default",
            "fairchem.core": U._UMA_PROVEN_FAIRCHEM_VERSION,
            "checkpoint": {"path": "~/.cache/fairchem/uma-s-1p1.pt", "sha256": CK, "source": "loaded_calc"},
            "checkpoint_sha256": CK, "loaded_checkpoint_sha256": CK, "loaded_checkpoint_conflicts": [],
            "loaded_checkpoint_evidence": {
                "successful_loads": 1, "failed_loads": 0, "verified_load_kind": "load_predict_unit+torch_load", "verified_read_sha256": CK,
                "checkpoint_weights_sha256": synth_w_sha, "active_model_weights_sha256": synth_w_sha,
                "weights_match": True, "weight_param_count": 10, "checkpoint_weight_key_count": 10,
                "missing_checkpoint_key_count": 0, "extra_live_buffer_keys": [],
                "weight_transform": "model_state_dict->module.state_dict:exact(strip=module.,_orig_mod.)",
                "pre_eval_weights_verified": True, "pre_eval_active_model_weights_sha256": synth_w_sha,
                "pre_seal_weights_verified": True, "pre_seal_active_model_weights_sha256": synth_w_sha,
                "aux_package_loads": aux_loads,
            },
        },
        "inputs_sha256": in_shas,
        "points": [{"tag": p["tag"], "delta_A": float(d), "in_sha256": in_shas[p["tag"] + ".in"], "E_eV": 0.0} for p, d in zip(main_pts, G.DELTAS)],
    }
    seal_bytes = (json.dumps(seal_obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    s1 = sha256_bytes(seal_bytes)
    open(os.path.join(jd, "out", "v1_uma_energies.json"), "wb").write(seal_bytes)
    open(os.path.join(jd, "out", "v1_uma_energies.json.sha256"), "w").write(f"{s1}  v1_uma_energies.json\n")
    open(os.path.join(jd, "out", "progress.txt"), "w").write(f"step=15/15\nsealed_sha256={s1}\nverdict=봉인 끝\n")
    open(os.path.join(jd, "out", "progress.json"), "w").write(json.dumps({"step": 15, "total": 15, "work": f"{h}/work/runs/{RUN_DIR}"}) + "\n")
    open(os.path.join(jd, "done.txt"), "w").write("RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    open(os.path.join(jd, "node.txt"), "w").write(
        "공유 RTX 3090 한 장\n"
        f"commit {sc_full} · 드라이버 sha256 {DRV_SHA}\n"
        f"실행기 sha256 {RUN_SHA}\n"
        f"코드 사본 sha256 목록 {CODE_SHA} (블록 핀 · 시작 직전 다시 대조)\n"
        "MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
        "GPU 제한 갈래 (드라이버 직전) — 카드 최대 5700 MiB · 사용률 최대 61 % (UTIL_MAX=100 · 개정 6)\n"
    )
    open(os.path.join(jd, "gates.txt"), "w").write("GPU    제한 갈래 ✓ — 4382 MiB · 61 %\n")
    open(os.path.join(jd, "chain.log"), "w").write(f"start {h}/work/runs/{RUN_DIR}\n")
    open(os.path.join(jd, "run.log"), "w").write(f"runner {h}/work/wt_gbth/tools/wad/run_gb_theta_uma_kgy.sh ok\n")
    open(os.path.join(jd, "preflight.log"), "w").write("preflight ok\n")
    open(os.path.join(jd, "gpumem.csv"), "w").write("ts,mem_mib\n2026-12-21T06:31:00+0900,5700\n")
    open(os.path.join(jd, "gpu_util.csv"), "w").write("ts,util_pct\n2026-12-21T06:31:00+0900,61\n")
    open(os.path.join(jd, "run.pid"), "w").write("999999\n")

    # 4. Mock RFC-only identity + void-sentinel sha256sum wrapper
    fb = os.path.join(T, "fakebin")
    os.makedirs(fb, exist_ok=True)
    real_sha = shutil.which("sha256sum")
    open(os.path.join(fb, "tmux"), "w").write("#!/usr/bin/env bash\necho \"can't find session: ${3#=}\" >&2\nexit 1\n")
    open(os.path.join(fb, "id"), "w").write("#!/usr/bin/env bash\n[ \"${1:-}\" = -un ] && { echo testacct; exit 0; }\nexec /usr/bin/id \"$@\"\n")
    open(os.path.join(fb, "hostname"), "w").write("#!/usr/bin/env bash\ncase \"${1:-}\" in\n  -s) echo box;;\n  -I) echo '192.0.2.10 2001:db8::10';;\n  *) echo box.example.invalid;;\nesac\n")
    open(os.path.join(fb, "getent"), "w").write(f"#!/usr/bin/env bash\necho \"testacct:x:1000:1000:Test:{h}:/bin/bash\"\n")
    open(os.path.join(fb, "sha256sum"), "w").write(f"""#!/usr/bin/env bash
if [ "$#" = 0 ]; then
  tmp=$(mktemp); cat > "$tmp"
  if cmp -s "$tmp" "{void_dir}/out/v1_uma_energies.json"; then rm -f "$tmp"; echo "{VOID_SHA}  -"; exit 0; fi
  "{real_sha}" < "$tmp"; rc=$?; rm -f "$tmp"; exit $rc
fi
exec "{real_sha}" "$@"
""")
    for fn in ("tmux", "id", "hostname", "getent", "sha256sum"):
        os.chmod(os.path.join(fb, fn), 0o755)

    env_kgy = {"HOME": h, "USER": "testacct", "PATH": f"{fb}:/tmp/venv_agy_theta/bin:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"}

    # 4a. Negative: dangling STOPPED.txt in §4 must STOP before push
    stop_link = os.path.join(jd, "STOPPED.txt")
    os.symlink("/nonexistent_stop", stop_link)
    p_stop = subprocess.run(["bash", "-c", SEC4], env=env_kgy, cwd=h, capture_output=True, text=True, timeout=60)
    os.unlink(stop_link)
    report["steps"]["sec4_dangling_stopped"] = {
        "rc": p_stop.returncode, "stopped": p_stop.returncode != 0 and "STOPPED.txt" in (p_stop.stdout + p_stop.stderr),
        "origin_head_unchanged": git_out(orig, "rev-parse", f"refs/heads/{BR}") == gt_full,
    }

    # 4b. Negative: §4 under caller set -u with USER unset
    env_nouser = {k: v for k, v in env_kgy.items() if k != "USER"}
    p_setu = subprocess.run(["bash", "-c", "set -u\n" + SEC4], env=env_nouser, cwd=h, capture_output=True, text=True, timeout=60)
    report["steps"]["sec4_caller_set_u_no_user"] = {
        "rc": p_setu.returncode,
        "unbound_user": "USER: unbound variable" in (p_setu.stdout + p_setu.stderr),
        "snippet": (p_setu.stdout + p_setu.stderr)[-220:],
        "origin_head_unchanged": git_out(orig, "rev-parse", f"refs/heads/{BR}") == gt_full,
    }

    # 4c. MAIN E2E: Run UNMODIFIED §4 f126e98aca496fec!
    p4 = subprocess.run(["bash", "-c", SEC4], env=env_kgy, cwd=h, capture_output=True, text=True, timeout=60)
    col_head = git_out(orig, "rev-parse", f"refs/heads/{BR}")
    wt_refs = git_out(wt, "for-each-ref", "refs/gbthv1/")
    collected_chain = git_out(orig, "show", f"{col_head}:db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}/chain.log") if col_head != gt_full else ""
    report["steps"]["sec4_collect"] = {
        "rc": p4.returncode,
        "pushed_new_commit": col_head != gt_full,
        "collected_commit": col_head,
        "parent_is_gt": git_out(orig, "rev-parse", f"{col_head}^") == gt_full if col_head != gt_full else False,
        "home_redacted_in_chain_log": ("~/work/runs/" in collected_chain and h not in collected_chain),
        "leftover_session_refs": wt_refs,
        "sec4_lines": [ln for ln in (p4.stdout + p4.stderr).splitlines() if ln.startswith(("==", "  ✓", "  무효", "  런", "⛔"))],
    }
    assert p4.returncode == 0, f"§4 failed:\n{p4.stdout}\n{p4.stderr}"

    # 5. Mock cloud clone -> commit S1 to open_items.md & card -> run UNMODIFIED §5 9a5819908f2797a4
    cloud = os.path.join(T, "cloud")
    subprocess.check_call(["git", "clone", "-q", "-b", BR, orig, cloud])
    with open(os.path.join(cloud, OPEN_REL), "a", encoding="utf-8") as fh:
        fh.write(f"\n- synthetic V1 seal {RUN_DIR}: `{s1}`\n")
    card_p = os.path.join(cloud, CARD_REL)
    card_d = json.load(open(card_p, encoding="utf-8"))
    card_d["synthetic_v1_seal_record"] = {"run_id": RUN_DIR, "seal_sha256": s1}
    json.dump(card_d, open(card_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    subprocess.check_call(["git", "-C", cloud, "-c", "user.name=tester", "-c", "user.email=tester@example.invalid", "add", OPEN_REL, CARD_REL])
    subprocess.check_call(["git", "-C", cloud, "-c", "user.name=tester", "-c", "user.email=tester@example.invalid", "commit", "-q", "-m", "record synthetic V1 seal sha256"])

    env_cloud = {"HOME": h, "PATH": f"{fb}:/tmp/venv_agy_theta/bin:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "ID": RUN_ID, "SHA": s1}
    p5 = subprocess.run(["bash", "-c", SEC5], env=env_cloud, cwd=cloud, capture_output=True, text=True, timeout=60)
    cloud_refs = git_out(cloud, "for-each-ref", "refs/gbthv1/")
    judge_dirs = [d for d in os.listdir(os.path.join(cloud, "db", "raw")) if d.startswith(f"dem_req03_gb_theta_v1_kgy_{RUN_ID}_judge_")]
    judge_files = sorted(os.listdir(os.path.join(cloud, "db", "raw", judge_dirs[0]))) if judge_dirs else []
    p5_out = p5.stdout + p5.stderr
    # Verify judge log never prints numeric W/ΔW/σ̄ (it prints only pass/fail summary)
    report["steps"]["sec5_judge"] = {
        "rc": p5.returncode,
        "judge_done_banner": "✅ 판정 끝" in p5_out,
        "v1_judge_rc_0_or_1": ("v1-judge 종료 0" in p5_out or "v1-judge 종료 1" in p5_out),
        "judge_dir_count": len(judge_dirs),
        "judge_files": judge_files,
        "leftover_session_refs": cloud_refs,
        "sec5_lines": [ln for ln in p5_out.splitlines() if ln.startswith(("==", "✅", "⛔", "  v1-judge", "V1 ①", "Traceback", "  File", "ModuleNotFoundError", "ImportError", "FileNotFoundError", "KeyError", "ValueError", "AttributeError", "NameError", "RuntimeError")) or "Error" in ln or "거부" in ln or "못" in ln],
    }

    open("/tmp/gt_probe_B2/probe_p3_e2e_results.json", "w", encoding="utf-8").write(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, indent=2, ensure_ascii=False))
finally:
    shutil.rmtree(T, ignore_errors=True)
