#!/usr/bin/env python3
"""Independent V6 (reg/gq/seen/okrec) probe on §2 (L122-L186) and §4 ① (L285-L954) at 7c8400ae7.
Strict hygiene: RFC test addresses / fake users (alice) / fake paths only.
Runs with real DAC enforcement verified (non-root uid or setpriv drop) and strict 5s timeout per case.
"""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
import time

REPO = "/tmp/gu_review_7c8400ae7"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")

def extract_fences():
    lines = open(DOC, encoding="utf-8").read().splitlines(True)
    in_b, buf, out = False, [], []
    for ln in lines:
        if not in_b and ln == "```bash\n":
            in_b, buf = True, []
        elif in_b and ln == "```\n":
            in_b = False
            out.append("".join(buf))
        elif in_b:
            buf.append(ln)
    return out

FENCES = extract_fences()
S2_BLOCK = FENCES[0]
S4_BLOCK = FENCES[1]

VOID_NAME = "gbthv1_20261218_091154"
VOID_SEAL_ORIG = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
SEAL_BYTES = b'{"mock_void_seal": true}\n'
SEAL_SHA = hashlib.sha256(SEAL_BYTES).hexdigest()
OK_SEAL_BYTES = b'{"mock_live_seal": true}\n'
OK_SEAL_SHA = hashlib.sha256(OK_SEAL_BYTES).hexdigest()

# Patch only the void hash constant in test copy so mock void file passes VOID check cleanly
S2_TEST = S2_BLOCK.replace(VOID_SEAL_ORIG, SEAL_SHA)
S4_TEST = S4_BLOCK.replace(VOID_SEAL_ORIG, SEAL_SHA)
assert S2_TEST.count(SEAL_SHA) == 1
assert S4_TEST.count(SEAL_SHA) == 1

def verify_dac_blocks():
    d = tempfile.mkdtemp(prefix="gu_dac_")
    try:
        p = os.path.join(d, "f")
        open(p, "w").write("secret\n")
        os.chmod(p, 0)
        try:
            open(p, "r").read()
            return False
        except PermissionError:
            return True
    finally:
        for root, dirs, files in os.walk(d):
            for x in dirs + files:
                try:
                    os.chmod(os.path.join(root, x), 0o700)
                except OSError:
                    pass
        shutil.rmtree(d, ignore_errors=True)

def make_fake_env(root, extra_bin=None, add_live_sealed=False):
    home = os.path.join(root, "home_alice")
    runs = os.path.join(home, "work", "runs")
    fbin = os.path.join(root, "fakebin")
    os.makedirs(runs, exist_ok=True)
    os.makedirs(fbin, exist_ok=True)
    # Create valid void run
    vdir = os.path.join(runs, VOID_NAME)
    os.makedirs(os.path.join(vdir, "out"), exist_ok=True)
    open(os.path.join(vdir, "out", "v1_uma_energies.json"), "wb").write(SEAL_BYTES)
    open(os.path.join(vdir, "done.txt"), "w").write("RC=0 WALL_S=1\n")
    # Create optional live sealed run for §4 (so §4 passes NS=1 and reaches okrec / later stages)
    if add_live_sealed:
        ldir = os.path.join(runs, "gbthv1_20261221_063048")
        os.makedirs(os.path.join(ldir, "out"), exist_ok=True)
        os.makedirs(os.path.join(ldir, "in"), exist_ok=True)
        open(os.path.join(ldir, "out", "v1_uma_energies.json"), "wb").write(OK_SEAL_BYTES)
        open(os.path.join(ldir, "out", "v1_uma_energies.json.sha256"), "w").write(f"{OK_SEAL_SHA}  v1_uma_energies.json\n")
        open(os.path.join(ldir, "done.txt"), "w").write("RC=0 WALL_S=10 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:30:58+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
        open(os.path.join(ldir, "out", "progress.txt"), "w").write(f"sealed_sha256={OK_SEAL_SHA}\nverdict=봉인 끝\n")
    # Fake tmux (always no session)
    tmux = os.path.join(fbin, "tmux")
    open(tmux, "w").write("#!/usr/bin/env bash\necho \"can't find session\" >&2\nexit 1\n")
    os.chmod(tmux, 0o755)
    if extra_bin:
        for nm, content in extra_bin.items():
            p = os.path.join(fbin, nm)
            open(p, "w").write(content)
            os.chmod(p, 0o755)
    return home, runs, fbin

def run_block(block, home, fbin, extra_env=None, prefix="", timeout=5):
    env = {
        "HOME": home,
        "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
    }
    if extra_env:
        env.update(extra_env)
    script = prefix + block
    t0 = time.monotonic()
    try:
        p = subprocess.run(
            ["bash", "-c", script],
            cwd=home,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        dt = round(time.monotonic() - t0, 3)
        return {"rc": p.returncode, "timed_out": False, "elapsed_s": dt, "stdout": p.stdout, "stderr": p.stderr}
    except subprocess.TimeoutExpired as e:
        dt = round(time.monotonic() - t0, 3)
        return {
            "rc": -1,
            "timed_out": True,
            "elapsed_s": dt,
            "stdout": (e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")),
            "stderr": (e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")),
        }

def cleanup_tree(root):
    for r, ds, fs in os.walk(root):
        for x in ds + fs:
            p = os.path.join(r, x)
            if not os.path.islink(p):
                try:
                    os.chmod(p, 0o700)
                except OSError:
                    pass
    shutil.rmtree(root, ignore_errors=True)

def stage1_passed_s2(out):
    return "✓ 사본 없음" in out and "== ②" in out

def stage1_history_passed_s4(out):
    # In §4, after history/okrec checks pass, it prints "  런 20261221_063048"
    return "런 20261221_063048" in out

def run_cases():
    dac_ok = verify_dac_blocks()
    results = {"dac_enforced": dac_ok, "cases": []}
    if not dac_ok:
        raise RuntimeError("DAC 000 is not enforced!")

    other = "gbthv1_20261220_120000"

    def add_case(block_name, case_id, desc, setup_fn, expect_stop, extra_bin=None, extra_env=None, prefix=""):
        root = tempfile.mkdtemp(prefix="gu_v6_")
        try:
            is_s4 = (block_name == "§4")
            home, runs, fbin = make_fake_env(root, extra_bin=extra_bin, add_live_sealed=is_s4)
            od = os.path.join(runs, other)
            setup_fn(root, home, runs, od)
            r = run_block(S4_TEST if is_s4 else S2_TEST, home, fbin, extra_env=extra_env, prefix=prefix, timeout=5)
            passed_s1 = stage1_history_passed_s4(r["stdout"]) if is_s4 else stage1_passed_s2(r["stdout"])
            stopped_in_s1 = (not r["timed_out"]) and (not passed_s1) and (r["rc"] != 0)
            ok = (stopped_in_s1 if expect_stop else passed_s1) and (not r["timed_out"])
            first_err = next((ln for ln in r["stdout"].splitlines() if "⛔" in ln), "")
            results["cases"].append({
                "block": block_name,
                "id": case_id,
                "desc": desc,
                "expect_stop_in_s1": expect_stop,
                "actual_stopped_in_s1": stopped_in_s1,
                "actual_passed_s1": passed_s1,
                "timed_out": r["timed_out"],
                "elapsed_s": r["elapsed_s"],
                "rc": r["rc"],
                "ok": ok,
                "first_stop_line": first_err[:160],
                "stderr_head": r["stderr"][:160],
            })
        finally:
            cleanup_tree(root)

    for bname in ("§2", "§4"):
        # 1. Legitimate gate-stop without out/
        def s_legit_no_out(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            open(os.path.join(od, "STOPPED.txt"), "w").write("STOP: GPU gate\n")
        add_case(bname, "legit_no_out", "Legitimate gate-stop folder without out/ (RC=2)", s_legit_no_out, expect_stop=False)

        # 2. Legitimate OOM with out/ and progress.txt (no seal, RC=137)
        def s_legit_oom(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=137 WALL_S=12\n")
            open(os.path.join(od, "out", "progress.txt"), "w").write("step=3/15\n")
        add_case(bname, "legit_oom_with_out", "Legitimate OOM folder with out/ and progress.txt (no seal, RC=137)", s_legit_oom, expect_stop=False)

        # 3. FIFO at done.txt (must NOT hang!)
        def s_fifo_done(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            os.mkfifo(os.path.join(od, "done.txt"))
        add_case(bname, "fifo_done", "FIFO at done.txt (must fail closed, no hang)", s_fifo_done, expect_stop=True)

        # 4. FIFO at out/progress.txt (must NOT hang!)
        def s_fifo_prog(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            os.mkfifo(os.path.join(od, "out", "progress.txt"))
        add_case(bname, "fifo_progress", "FIFO at out/progress.txt (must fail closed, no hang)", s_fifo_prog, expect_stop=True)

        # 5. FIFO at out/v1_uma_energies.json (non-VOID)
        def s_fifo_seal(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            os.mkfifo(os.path.join(od, "out", "v1_uma_energies.json"))
        add_case(bname, "fifo_seal", "FIFO at out/v1_uma_energies.json (must fail closed, no hang)", s_fifo_seal, expect_stop=True)

        # 6. FIFO at out/v1_uma_energies.json.sha256
        def s_fifo_sidecar(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            os.mkfifo(os.path.join(od, "out", "v1_uma_energies.json.sha256"))
        add_case(bname, "fifo_sidecar", "FIFO at out/v1_uma_energies.json.sha256 (must fail closed, no hang)", s_fifo_sidecar, expect_stop=True)

        # 7. Directories at done.txt / progress.txt / seal / sidecar
        for sub, target in [("dir_done", "done.txt"), ("dir_progress", "out/progress.txt"),
                            ("dir_seal", "out/v1_uma_energies.json"), ("dir_sidecar", "out/v1_uma_energies.json.sha256")]:
            def make_dir_fn(tgt):
                def fn(root, home, runs, od):
                    os.makedirs(os.path.join(od, "out"), exist_ok=True)
                    if tgt != "done.txt":
                        open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
                    os.makedirs(os.path.join(od, tgt), exist_ok=True)
                return fn
            add_case(bname, sub, f"Directory at {target}", make_dir_fn(target), expect_stop=True)

        # 8. Symlinks and dangling symlinks at done.txt / progress.txt / seal / sidecar
        for kind in ("symlink", "dangling"):
            for sub, target in [(f"{kind}_done", "done.txt"), (f"{kind}_progress", "out/progress.txt"),
                                (f"{kind}_seal", "out/v1_uma_energies.json"), (f"{kind}_sidecar", "out/v1_uma_energies.json.sha256")]:
                def make_ln_fn(tgt, k):
                    def fn(root, home, runs, od):
                        os.makedirs(os.path.join(od, "out"), exist_ok=True)
                        if tgt != "done.txt":
                            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
                        dst = os.path.join(root, "real_target.txt")
                        if k == "symlink":
                            open(dst, "w").write("RC=2 WALL_S=3\n")
                        os.symlink(dst, os.path.join(od, tgt))
                    return fn
                add_case(bname, sub, f"{kind} at {target}", make_ln_fn(target, kind), expect_stop=True)

        # 9. chmod 000 at done.txt / progress.txt / seal / sidecar
        for sub, target in [("chmod000_done", "done.txt"), ("chmod000_progress", "out/progress.txt"),
                            ("chmod000_seal", "out/v1_uma_energies.json"), ("chmod000_sidecar", "out/v1_uma_energies.json.sha256")]:
            def make_000_fn(tgt):
                def fn(root, home, runs, od):
                    os.makedirs(os.path.join(od, "out"), exist_ok=True)
                    if tgt != "done.txt":
                        open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
                    p = os.path.join(od, tgt)
                    open(p, "w").write("RC=0 WALL_S=1\n")
                    os.chmod(p, 0)
                return fn
            add_case(bname, sub, f"chmod 000 at {target}", make_000_fn(target), expect_stop=True)

        # 10. gq when grep returns 2 or 127 (mock grep)
        for rc_val in (2, 127):
            add_case(
                bname,
                f"grep_rc_{rc_val}",
                f"gq when grep exits {rc_val} on done.txt (must fail closed)",
                s_legit_no_out,
                expect_stop=True,
                extra_bin={"grep": f"#!/usr/bin/env bash\nexit {rc_val}\n"},
            )

        # 11. NUL bytes in done.txt and progress.txt
        def s_nul_done_rc0(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "wb").write(b"junk\x00line\nRC=0 WALL_S=1\n")
        add_case(bname, "nul_done_rc0", "done.txt with NUL byte before RC=0 line (must stop)", s_nul_done_rc0, expect_stop=True)

        def s_nul_after_rc0(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "wb").write(b"RC=0\x00WALL_S=1\n")
        add_case(bname, "nul_after_rc0", "done.txt with RC=0 followed directly by NUL byte (must stop)", s_nul_after_rc0, expect_stop=True)

        def s_nul_prog_verdict(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            open(os.path.join(od, "out", "progress.txt"), "wb").write(b"a\x00b\nverdict=\xeb\xb4\x89\xec\x9d\xb8 \xeb\x81\x9d\n")
        add_case(bname, "nul_progress_verdict", "progress.txt with NUL byte before verdict=봉인 끝 (must stop)", s_nul_prog_verdict, expect_stop=True)

        # 12. INVALID UTF-8 right after RC=0 (RC=0\xff\n) under C.UTF-8!
        def s_bad_utf8_after_rc0(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "wb").write(b"RC=0\xffWALL_S=1\n")
        add_case(bname, "invalid_utf8_after_rc0", "done.txt with RC=0 followed by invalid UTF-8 0xff under C.UTF-8", s_bad_utf8_after_rc0, expect_stop=True)

        # 13. INVALID UTF-8 on preceding line + valid RC=0
        def s_bad_utf8_before_rc0(root, home, runs, od):
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "wb").write(b"\xff\xfe\nRC=0 WALL_S=1\n")
        add_case(bname, "invalid_utf8_before_rc0", "done.txt with invalid UTF-8 line before RC=0", s_bad_utf8_before_rc0, expect_stop=True)

        # 14. LC_ALL=C with progress.txt verdict=봉인 끝
        def s_prog_verdict_lc_c(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=3\n")
            open(os.path.join(od, "out", "progress.txt"), "w", encoding="utf-8").write("verdict=봉인 끝\n")
        add_case(bname, "lc_all_c_progress_verdict", "progress.txt verdict=봉인 끝 under LC_ALL=C", s_prog_verdict_lc_c, expect_stop=True, extra_env={"LC_ALL": "C", "LANG": "C"})

        # 15. Unsealed folder with NO done.txt at all (e.g. OOM killed before done.txt written)
        def s_no_done_oom(root, home, runs, od):
            os.makedirs(os.path.join(od, "out"), exist_ok=True)
            open(os.path.join(od, "out", "progress.txt"), "w").write("step=2/15\n")
        # In §2, missing done.txt MUST stop ("끝나지 않은 gbthv1 폴더"); in §4, other unfinished folder without okrec passes §4 ①!
        add_case(bname, "oom_no_done_txt", "Other folder with out/progress.txt (no seal, no done.txt)", s_no_done_oom, expect_stop=(bname == "§2"))

        # 16. VOID folder with FIFO seal (must NOT hang!)
        def s_void_fifo_seal(root, home, runs, od):
            p = os.path.join(runs, VOID_NAME, "out", "v1_uma_energies.json")
            os.remove(p)
            os.mkfifo(p)
        add_case(bname, "void_fifo_seal", "VOID folder seal replaced by FIFO (must stop, no hang)", s_void_fifo_seal, expect_stop=True)

        # 17. VOID folder with chmod 000 seal (must stop)
        def s_void_000_seal(root, home, runs, od):
            p = os.path.join(runs, VOID_NAME, "out", "v1_uma_energies.json")
            os.chmod(p, 0)
        add_case(bname, "void_chmod000_seal", "VOID folder seal chmod 000 (must stop)", s_void_000_seal, expect_stop=True)

        # 18. Symlink directory at other gbthv1_* pointing to sealed dir (trying to hide seal)
        def s_symlink_dir_sealed(root, home, runs, od):
            real = os.path.join(root, "hidden_sealed")
            os.makedirs(os.path.join(real, "out"), exist_ok=True)
            open(os.path.join(real, "out", "v1_uma_energies.json"), "wb").write(b"{}\n")
            open(os.path.join(real, "done.txt"), "w").write("RC=0 WALL_S=1\n")
            os.symlink(real, od)
        add_case(bname, "symlink_dir_with_seal", "Other gbthv1_* is symlink to dir with seal (must stop)", s_symlink_dir_sealed, expect_stop=True)

        # 19. Symlink at other/out pointing to dir with seal
        def s_symlink_out_sealed(root, home, runs, od):
            real = os.path.join(root, "hidden_out")
            os.makedirs(real, exist_ok=True)
            open(os.path.join(real, "v1_uma_energies.json"), "wb").write(b"{}\n")
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=1\n")
            os.symlink(real, os.path.join(od, "out"))
        add_case(bname, "symlink_out_with_seal", "Other gbthv1_*/out is symlink to dir with seal (must stop)", s_symlink_out_sealed, expect_stop=True)

        # 20. Symlink at other/out pointing to empty dir (no seal, RC=2) — does seen() reject symlinked dir/out?
        def s_symlink_out_clean(root, home, runs, od):
            real = os.path.join(root, "clean_out")
            os.makedirs(real, exist_ok=True)
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, "done.txt"), "w").write("RC=2 WALL_S=1\n")
            os.symlink(real, os.path.join(od, "out"))
        add_case(bname, "symlink_out_clean_info", "INFO: Other gbthv1_*/out is symlink to clean dir (check whether accepted or rejected)", s_symlink_out_clean, expect_stop=False)

    with open("/tmp/gu_probe_C/probe_v6_results.json", "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)

    fails = [c for c in results["cases"] if not c["ok"]]
    print(f"V6 probe: {len(results['cases']) - len(fails)}/{len(results['cases'])} matched expectations (DAC={dac_ok})")
    for c in fails:
        print("  DIFF:", c["block"], c["id"], "| expect_stop=", c["expect_stop_in_s1"], "| actual_stopped=", c["actual_stopped_in_s1"], "| timed_out=", c["timed_out"], "| msg=", c["first_stop_line"])

if __name__ == "__main__":
    run_cases()
