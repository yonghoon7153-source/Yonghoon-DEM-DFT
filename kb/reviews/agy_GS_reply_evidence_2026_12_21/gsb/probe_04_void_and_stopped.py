import hashlib, json, os, re, shutil, subprocess, tempfile

REPO = "/tmp/gs_review_4a09b2d70"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
md = open(DOC, encoding="utf-8").read()

def extract_fence(heading):
    idx = md.find(heading)
    return re.search(r"```bash\n(.*?)\n```", md[idx:], re.S).group(1) + "\n"

F2 = extract_fence("## 2. ")
F4 = extract_fence("## 4. ")
drv_sha = re.search(r"^DRV_SHA=([0-9a-f]{64})", F4, re.M).group(1)
run_sha = re.search(r"^RUN_SHA=([0-9a-f]{64})", F4, re.M).group(1)
code_sha = re.search(r"^CODE_SHA=([0-9a-f]{64})", F4, re.M).group(1)
ck_sha = re.search(r"^CK=([0-9a-f]{64})", F4, re.M).group(1)

VOID_ID = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"

# Build base git repo + fake bin once
with tempfile.TemporaryDirectory(prefix="gs_void_") as base:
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
    ):
        dst = os.path.join(seed, r)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(REPO, r), dst)
    shutil.copytree(os.path.join(REPO, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"),
                    os.path.join(seed, "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"))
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
    open(os.path.join(fbin, "id"), "w").write("#!/bin/bash\nif [ \"$1\" = -un ]; then echo testuser; else exec /usr/bin/id \"$@\"; fi\n")
    open(os.path.join(fbin, "hostname"), "w").write("#!/bin/bash\ncase \"$1\" in -s) echo testhost;; -I) echo '192.0.2.55 2001:db8::55';; *) echo testhost.example.invalid;; esac\n")
    open(os.path.join(fbin, "getent"), "w").write("#!/bin/bash\necho \"testuser:x:1000:1000::${HOME}:/bin/bash\"\n")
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

    def add_void_folder(H):
        vd = os.path.join(H, "work/runs", VOID_ID)
        os.makedirs(os.path.join(vd, "out"), exist_ok=True)
        shutil.copy2(void_marker, os.path.join(vd, "out/v1_uma_energies.json"))
        open(os.path.join(vd, "done.txt"), "w").write("RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
        return vd

    def add_valid_new_run(H, run_id="20261221_063048"):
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
            f"공유 RTX 3090 한 장\ncommit {commit_sha} · 드라이버 sha256 {drv_sha}\n실행기 sha256 {run_sha}\n"
            f"코드 사본 sha256 목록 {code_sha} (블록 핀 · 시작 직전 다시 대조)\nMODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
        )
        for fn in ("gates.txt", "chain.log", "run.log", "preflight.log"):
            open(os.path.join(rd, fn), "w").write("ok\n")
        open(os.path.join(rd, "out/progress.txt"), "w").write(f"sealed_sha256={s1}\nverdict=봉인 끝\n")
        open(os.path.join(rd, "run.pid"), "w").write("999999\n")
        return rd

    def run_s2(H):
        # Stop cleanly at step ④ after passing ①②③
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", origin, os.path.join(H, "lldvar")], check=True)
        script = F2.replace('&& bash "$RN" --check', '&& echo "PASS_S2_STEP123" && exit 0')
        env = {"HOME": H, "USER": "testuser", "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        p = subprocess.run(["bash", "--norc", "--noprofile", "-c", script], cwd=H, env=env, capture_output=True, text=True, timeout=60)
        return p.returncode, "PASS_S2_STEP123" in p.stdout, (p.stdout + p.stderr).strip().splitlines()[-3:]

    def run_s4(H, name):
        orig = os.path.join(base, f"o4_{name}.git")
        shutil.copytree(origin, orig)
        subprocess.run(["git", "clone", "-q", "-b", "claude/evac-2026-12-16", orig, os.path.join(H, "work/wt_gbth")], check=True)
        env = {"HOME": H, "USER": "testuser", "PATH": f"{fbin}:/tmp/venv_agy_theta/bin:/usr/bin:/bin"}
        p = subprocess.run(["bash", "--norc", "--noprofile", "-c", F4], cwd=H, env=env, capture_output=True, text=True, timeout=60)
        return p.returncode, p.returncode == 0 and "== ⑥ push" in p.stdout, (p.stdout + p.stderr).strip().splitlines()[-3:]

    cases = []

    def test_case(name, expect_s2, expect_s4, setup_fn):
        H2 = os.path.join(base, f"H2_{name}")
        H4 = os.path.join(base, f"H4_{name}")
        os.makedirs(H2); os.makedirs(H4)
        setup_fn(H2, for_s4=False)
        setup_fn(H4, for_s4=True)
        rc2, ok2, tail2 = run_s2(H2)
        rc4, ok4, tail4 = run_s4(H4, name)
        cases.append({
            "name": name, "expect_s2": expect_s2, "expect_s4": expect_s4,
            "s2_pass": ok2, "s2_rc": rc2, "s2_tail": tail2,
            "s4_pass": ok4, "s4_rc": rc4, "s4_tail": tail4,
        })

    # V01: Legitimate gate-stop history (UTIL_MAX=30 & UTIL_MAX=100) + void folder -> PASS both
    def s_gatestop(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        for gid in ("gbthv1_20261218_090711", "gbthv1_20261221_061500"):
            d = os.path.join(H, "work/runs", gid)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "STOPPED.txt"), "w").write("GPU gate stop\n")
            open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=12 START=2026-12-18T09:07:11+0900 END=2026-12-18T09:07:23+0900 PREFLIGHT_RC=- DRIVER_RC=-\n")
            for fn in ("chain.log", "gates.txt", "run.pid", "node.txt"):
                open(os.path.join(d, fn), "w").write("x\n")
    test_case("V01_legit_gatestop_history", True, True, s_gatestop)

    # V02: Mid-run crash/OOM/timeout after preflight (has preflight.log, run.log, gpumem.csv, gpu_ours.csv, out/progress.txt without verdict=봉인 끝, done.txt RC=2)
    def s_midrun_crash(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "STOPPED.txt"), "w").write("driver OOM\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=90 START=2026-12-20T12:00:00+0900 END=2026-12-20T12:01:30+0900 PREFLIGHT_RC=0 DRIVER_RC=137\n")
        for fn in ("preflight.log", "run.log", "gpumem.csv", "gpu_ours.csv"):
            open(os.path.join(d, fn), "w").write("x\n")
        open(os.path.join(d, "out/progress.txt"), "w").write("step=5/15\nverdict=진행 중\n")
    test_case("V02_midrun_crash_after_preflight_RC2", True, True, s_midrun_crash)

    # V03: Mid-run crash killed abruptly (NO done.txt, has out/progress.txt)
    def s_abrupt_kill_no_done(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_120500")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "out/progress.txt"), "w").write("step=5/15\n")
    test_case("V03_abrupt_kill_no_done_txt", False, "check", s_abrupt_kill_no_done)

    # V04: VOID folder itself is a symlink to another dir containing valid seal bytes
    def s_void_dir_symlink(H, for_s4):
        real_vd = os.path.join(H, "elsewhere_void")
        os.makedirs(os.path.join(real_vd, "out"), exist_ok=True)
        shutil.copy2(void_marker, os.path.join(real_vd, "out/v1_uma_energies.json"))
        open(os.path.join(real_vd, "done.txt"), "w").write("RC=0\n")
        os.makedirs(os.path.join(H, "work/runs"), exist_ok=True)
        os.symlink(real_vd, os.path.join(H, "work/runs", VOID_ID))
        if for_s4: add_valid_new_run(H)
    test_case("V04_void_folder_is_symlink", "check_symlink", "check_symlink", s_void_dir_symlink)

    # V05: VOID's out/ subdir is a symlink
    def s_void_out_symlink(H, for_s4):
        real_out = os.path.join(H, "elsewhere_out")
        os.makedirs(real_out, exist_ok=True)
        shutil.copy2(void_marker, os.path.join(real_out, "v1_uma_energies.json"))
        vd = os.path.join(H, "work/runs", VOID_ID)
        os.makedirs(vd, exist_ok=True)
        os.symlink(real_out, os.path.join(vd, "out"))
        open(os.path.join(vd, "done.txt"), "w").write("RC=0\n")
        if for_s4: add_valid_new_run(H)
    test_case("V05_void_out_dir_is_symlink", "check_symlink", "check_symlink", s_void_out_symlink)

    # V06: VOID's seal is a hardlink (regular file, nlink=2)
    def s_void_seal_hardlink(H, for_s4):
        vd = add_void_folder(H)
        os.link(os.path.join(vd, "out/v1_uma_energies.json"), os.path.join(H, "hardlink_copy"))
        if for_s4: add_valid_new_run(H)
    test_case("V06_void_seal_hardlink", True, True, s_void_seal_hardlink)

    # V07: VOID's seal is a symlink -> MUST STOP both
    def s_void_seal_symlink(H, for_s4):
        vd = add_void_folder(H)
        p = os.path.join(vd, "out/v1_uma_energies.json")
        tgt = os.path.join(H, "real_void_seal")
        shutil.move(p, tgt)
        os.symlink(tgt, p)
        if for_s4: add_valid_new_run(H)
    test_case("V07_void_seal_symlink", False, False, s_void_seal_symlink)

    # V08: Non-void gbthv1_* folder with seal out/v1_uma_energies.json AND done.txt RC=1 (no .sha256, no verdict) -> MUST STOP both!
    def s_nonvoid_seal_rc1(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_130000")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "out/v1_uma_energies.json"), "w").write("{}\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=1\n")
    test_case("V08_nonvoid_seal_with_RC1", False, False, s_nonvoid_seal_rc1)

    # V09: Non-void gbthv1_* folder with seal out/v1_uma_energies.json AND NO done.txt -> MUST STOP both!
    def s_nonvoid_seal_nodone(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_130100")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "out/v1_uma_energies.json"), "w").write("{}\n")
    test_case("V09_nonvoid_seal_no_done", False, False, s_nonvoid_seal_nodone)

    # V10: Dangling STOPPED.txt symlink in new run (for §4) and in gate-stop folder (for §2)
    def s_dangling_stopped(H, for_s4):
        add_void_folder(H)
        if for_s4:
            rd = add_valid_new_run(H)
            os.symlink("/nonexistent_target", os.path.join(rd, "STOPPED.txt"))
        else:
            d = os.path.join(H, "work/runs/gbthv1_20261220_140000")
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "done.txt"), "w").write("RC=2\n")
            os.symlink("/nonexistent_target", os.path.join(d, "STOPPED.txt"))
    test_case("V10_dangling_STOPPED_symlink", "check", False, s_dangling_stopped)

    # V11: Dangling .sha256 sidecar symlink in unsealed non-void folder -> check okrec!
    def s_dangling_sha256_sidecar(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_150000")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "done.txt"), "w").write("RC=2\n")
        os.symlink("/nonexistent_sha256", os.path.join(d, "out/v1_uma_energies.json.sha256"))
    test_case("V11_dangling_sha256_sidecar_symlink", "check_okrec", "check_okrec", s_dangling_sha256_sidecar)

    # V12: VOID folder has done.txt deleted -> §2 checks [ -s "$d/done.txt" ]!
    def s_void_missing_done(H, for_s4):
        vd = add_void_folder(H)
        os.remove(os.path.join(vd, "done.txt"))
        if for_s4: add_valid_new_run(H)
    test_case("V12_void_folder_missing_done_txt", False, True, s_void_missing_done)

    # V13: Non-void folder with done.txt containing "RC=0" on LINE 2 (or after comment), no seal -> okrec checks ^RC=0!
    def s_okrec_rc0_line2(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_160000")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "done.txt"), "w").write("note\nRC=0 WALL_S=1\n")
    test_case("V13_okrec_rc0_on_line2", False, False, s_okrec_rc0_line2)

    # V14: Non-void folder missing seal, with done.txt RC=00 (octal/leading zero? grep ^RC=0([^0-9]|$))
    def s_okrec_rc00(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/gbthv1_20261220_170000")
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "done.txt"), "w").write("RC=00\n")
    test_case("V14_okrec_rc00", True, True, s_okrec_rc00)

    # V15: Non-gbthv1 folder with seal (e.g. li2s_foo/out/v1_uma_energies.json) -> ignored by glob
    def s_non_gbthv1_folder(H, for_s4):
        add_void_folder(H)
        if for_s4: add_valid_new_run(H)
        d = os.path.join(H, "work/runs/other_20261220_170000")
        os.makedirs(os.path.join(d, "out"), exist_ok=True)
        open(os.path.join(d, "out/v1_uma_energies.json"), "w").write("{}\n")
    test_case("V15_non_gbthv1_name_ignored", True, True, s_non_gbthv1_folder)

    # V16: VOID folder completely absent -> MUST STOP both!
    def s_void_absent(H, for_s4):
        os.makedirs(os.path.join(H, "work/runs"), exist_ok=True)
        if for_s4: add_valid_new_run(H)
    test_case("V16_void_folder_absent", False, False, s_void_absent)

    # V17: VOID folder present, seal tampered (1 byte changed) -> MUST STOP both!
    def s_void_seal_tampered(H, for_s4):
        vd = add_void_folder(H)
        open(os.path.join(vd, "out/v1_uma_energies.json"), "w").write('{"tampered": true}\n')
        if for_s4: add_valid_new_run(H)
    test_case("V17_void_seal_tampered", False, False, s_void_seal_tampered)

    open("/tmp/gs_probe_B/probe_04_void_and_stopped.json", "w", encoding="utf-8").write(json.dumps(cases, indent=2, ensure_ascii=False) + "\n")
    for c in cases:
        print(f"  {c['name']:36s} s2={str(c['s2_pass']):5s}(exp={c['expect_s2']})  s4={str(c['s4_pass']):5s}(exp={c['expect_s4']})")
