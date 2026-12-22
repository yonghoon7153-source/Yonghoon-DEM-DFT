#!/usr/bin/env python3
"""Independent V9 (symlinks & ${USER:-}), V11 (h64 across §2/§4/§4-1/§5), and Caller Shell Options probe at 7c8400ae7.
Strict hygiene: RFC test addresses (192.0.2.x, 2001:db8::/32, example.invalid), fake users (alice), fake paths only.
"""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

REPO = "/tmp/gu_review_7c8400ae7"
DOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md")
PREDOC = os.path.join(REPO, "kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md")

def extract_fences(path):
    lines = open(path, encoding="utf-8").read().splitlines(True)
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

FENCES = extract_fences(DOC)
S2, S4, S41, S5 = FENCES[0], FENCES[1], FENCES[2], FENCES[3]
PRE = extract_fences(PREDOC)[0]

VOID_NAME = "gbthv1_20261218_091154"
VOID_SEAL_ORIG = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
SEAL_BYTES = b'{"mock_void_seal": true}\n'
SEAL_SHA = hashlib.sha256(SEAL_BYTES).hexdigest()
LIVE_ID = "20261221_063048"
LIVE_SEAL_BYTES = b'{"mock_live_seal": true}\n'
LIVE_SEAL_SHA = hashlib.sha256(LIVE_SEAL_BYTES).hexdigest()

# Extract exact h64 definition from each of the 4 blocks
H64_DEFS = {}
for name, blk in [("§2", S2), ("§4", S4), ("§4-1", S41), ("§5", S5)]:
    ln = [l.strip() for l in blk.splitlines() if "h64()" in l]
    H64_DEFS[name] = ln

def run_bash(script, env=None, cwd="/tmp", timeout=10):
    e = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    if env:
        e.update(env)
    p = subprocess.run(["bash", "-c", script], env=e, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return {"rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}

def probe_h64_unit():
    """Test exact h64() definition from the blocks under all adversarial conditions."""
    # Verify all 4 blocks define the exact same h64()
    h64_body = H64_DEFS["§2"][0].removeprefix("&& ").rstrip(" \\")
    all_identical = all(H64_DEFS[k][0].removeprefix("&& ").rstrip(" \\") == h64_body for k in H64_DEFS)
    cases = []
    tmp = tempfile.mkdtemp(prefix="gu_h64_")
    try:
        reg_f = os.path.join(tmp, "reg.txt")
        open(reg_f, "wb").write(b"hello world\n")
        want_sha = hashlib.sha256(b"hello world\n").hexdigest()

        # File with backslash & newline in filename (testing GNU sha256sum leading '\' escaping)
        weird_f = os.path.join(tmp, "a\\b\nc.txt")
        open(weird_f, "wb").write(b"hello world\n")

        sym_f = os.path.join(tmp, "sym.txt")
        os.symlink(reg_f, sym_f)

        dir_f = os.path.join(tmp, "adir")
        os.mkdir(dir_f)

        fifo_f = os.path.join(tmp, "afifo")
        os.mkfifo(fifo_f)

        no_read_f = os.path.join(tmp, "noread.txt")
        open(no_read_f, "wb").write(b"secret\n")
        os.chmod(no_read_f, 0)

        def mk_fake_sha(name, body):
            d = os.path.join(tmp, f"bin_{name}")
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, "sha256sum")
            open(p, "w").write(body)
            os.chmod(p, 0o755)
            return d

        b_upper = mk_fake_sha("upper", f"#!/usr/bin/env bash\necho '{want_sha.upper()}  -'\n")
        b_63 = mk_fake_sha("len63", f"#!/usr/bin/env bash\necho '{want_sha[:63]}  -'\n")
        b_65 = mk_fake_sha("len65", f"#!/usr/bin/env bash\necho '{want_sha}a  -'\n")
        b_rc7 = mk_fake_sha("rc7", f"#!/usr/bin/env bash\necho '{want_sha}  -'\nexit 7\n")
        b_bs = mk_fake_sha("leadbs", f"#!/usr/bin/env bash\nprintf '\\\\{want_sha}  -\\n'\n")

        def test(cid, desc, prefix, target, fbin=None, expect_ok=False, expect_out=""):
            path = (f"{fbin}:" if fbin else "") + "/usr/local/bin:/usr/bin:/bin"
            # Pass target via env var TARGET_F to preserve newlines/backslashes cleanly
            sc = f"{prefix}\n{h64_body}\nh64 \"$TARGET_F\"\n"
            r = run_bash(sc, env={"PATH": path, "TARGET_F": target})
            ok = (r["rc"] == 0) if expect_ok else (r["rc"] != 0 and r["stdout"] == "")
            if expect_ok and expect_out:
                ok = ok and (r["stdout"] == expect_out)
            cases.append({
                "id": cid, "desc": desc, "expect_ok": expect_ok,
                "actual_rc": r["rc"], "stdout": r["stdout"], "stderr": r["stderr"][:120], "ok": ok,
            })

        test("h_normal", "Normal regular file", "", reg_f, expect_ok=True, expect_out=want_sha)
        test("h_backslash_nl_fname", "Regular file with backslash & newline in filename (stdin < avoids GNU \\ escape)", "", weird_f, expect_ok=True, expect_out=want_sha)
        test("h_symlink", "Symlink to regular file -> reject", "", sym_f, expect_ok=False)
        test("h_dir", "Directory -> reject", "", dir_f, expect_ok=False)
        test("h_fifo", "FIFO -> reject without hanging", "", fifo_f, expect_ok=False)
        test("h_chmod000", "Unreadable chmod 000 regular file -> reject", "", no_read_f, expect_ok=False)
        test("h_upper_default", "Uppercase hex output (default shopt) -> reject", "", reg_f, fbin=b_upper, expect_ok=False)
        test("h_upper_nocasematch", "BUG: Uppercase hex output under shopt -s nocasematch -> ACCEPTED!", "shopt -s nocasematch", reg_f, fbin=b_upper, expect_ok=False)
        test("h_len63", "63-char hex output -> reject", "", reg_f, fbin=b_63, expect_ok=False)
        test("h_len65", "65-char hex output -> reject", "", reg_f, fbin=b_65, expect_ok=False)
        test("h_rc7_valid_out", "sha256sum prints valid 64-hex then exits 7 -> reject", "", reg_f, fbin=b_rc7, expect_ok=False)
        test("h_leading_backslash", "Leading backslash in sha256sum stdout -> reject", "", reg_f, fbin=b_bs, expect_ok=False)
    finally:
        for r, ds, fs in os.walk(tmp):
            for x in ds + fs:
                p = os.path.join(r, x)
                if not os.path.islink(p):
                    try:
                        os.chmod(p, 0o700)
                    except OSError:
                        pass
        shutil.rmtree(tmp, ignore_errors=True)
    return {"all_4_blocks_identical_h64": all_identical, "h64_def": h64_body, "cases": cases}

def probe_block_nocasematch_and_shopt():
    """End-to-end tests of nocasematch, readonly GLOBIGNORE, set -euo pipefail, IFS=:, V9 symlinks & unset USER on §2, §4, §4-1, §5, precheck."""
    cases = []

    # 1. §2 E2E with shopt -s nocasematch + uppercase sha256sum on VOID seal -> does h64 accept uppercase?
    # Better: test §4-1 L976 (DG uppercase accepted by regex!) and §5 L1113 (SHA uppercase accepted by regex AND bypasses VOID exact match at L1114!)
    tmp = tempfile.mkdtemp(prefix="gu_shopt_")
    try:
        home = os.path.join(tmp, "home_alice")
        runs = os.path.join(home, "work", "runs")
        fbin = os.path.join(tmp, "fakebin")
        os.makedirs(runs, exist_ok=True)
        os.makedirs(fbin, exist_ok=True)
        open(os.path.join(fbin, "tmux"), "w").write("#!/usr/bin/env bash\necho \"can't find session\" >&2\nexit 1\n")
        os.chmod(os.path.join(fbin, "tmux"), 0o755)

        # Test A: §5 under shopt -s nocasematch with UPPERCASE VOID SHA!
        # Without nocasematch: §5 L1113 rejects uppercase SHA immediately ("⛔ ID 가 ... SHA 가 64 자 sha256 이 아니다").
        # With nocasematch: §5 L1113 ACCEPTS uppercase SHA, AND L1114 VOID check compares lowercase $b = $SHA (FALSE for uppercase!),
        # so if ID is different, VOID seal check at L1114 is BYPASSED and §5 proceeds to git branch check!
        r_s5_default = run_bash(
            f"ID=20261221_063048; SHA={VOID_SEAL_ORIG.upper()}\n{S5}",
            env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
            cwd=home,
        )
        r_s5_nocase = run_bash(
            f"shopt -s nocasematch\nID=20261221_063048; SHA={VOID_SEAL_ORIG.upper()}\n{S5}",
            env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
            cwd=home,
        )
        cases.append({
            "id": "s5_nocasematch_upper_sha",
            "desc": "§5 under shopt -s nocasematch accepts UPPERCASE SHA past L1113 format check AND past L1114 VOID seal check",
            "default_stop": next((l for l in r_s5_default["stdout"].splitlines() if "⛔" in l), ""),
            "nocasematch_stop": next((l for l in r_s5_nocase["stdout"].splitlines() if "⛔" in l), ""),
            "bypassed_l1113_and_l1114": ("가지 claude/evac-2026-12-16 위가 아니다" in r_s5_nocase["stdout"]),
        })

        # Test B: §4-1 under shopt -s nocasematch with UPPERCASE DG!
        r_s41_default = run_bash(
            f"ID={LIVE_ID}; DG={LIVE_SEAL_SHA.upper()}\n{S41}",
            env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
            cwd=home,
        )
        r_s41_nocase = run_bash(
            f"shopt -s nocasematch\nID={LIVE_ID}; DG={LIVE_SEAL_SHA.upper()}\n{S41}",
            env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
            cwd=home,
        )
        cases.append({
            "id": "s41_nocasematch_upper_dg",
            "desc": "§4-1 under shopt -s nocasematch accepts UPPERCASE DG past L976 format guard",
            "default_stop": next((l for l in r_s41_default["stdout"].splitlines() if "⛔" in l), ""),
            "nocasematch_stop": next((l for l in r_s41_nocase["stdout"].splitlines() if "⛔" in l), ""),
            "bypassed_l976": ("~/work/wt_gbth 가 없거나" in r_s41_nocase["stdout"]),
        })

        # Test C: §2 under shopt -s nocasematch with UPPERCASE VOID name in VOID (if mutated) AND uppercase sha256sum in h64
        vdir = os.path.join(runs, VOID_NAME)
        os.makedirs(os.path.join(vdir, "out"), exist_ok=True)
        open(os.path.join(vdir, "out", "v1_uma_energies.json"), "wb").write(SEAL_BYTES)
        open(os.path.join(vdir, "done.txt"), "w").write("RC=0 WALL_S=1\n")

        # Test D: readonly GLOBIGNORE in §2, §4, §4-1, §5, and precheck!
        for nm, blk, pre_vars in [
            ("§2", S2.replace(VOID_SEAL_ORIG, SEAL_SHA), ""),
            ("§4", S4.replace(VOID_SEAL_ORIG, SEAL_SHA), ""),
            ("§4-1", S41, f"ID={LIVE_ID}; DG={LIVE_SEAL_SHA}\n"),
            ("§5", S5, f"ID={LIVE_ID}; SHA={LIVE_SEAL_SHA}\n"),
        ]:
            r_ro = run_bash(
                f"GLOBIGNORE='*'; readonly GLOBIGNORE\n{pre_vars}{blk}",
                env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
                cwd=home,
            )
            cases.append({
                "id": f"readonly_globignore_{nm}",
                "desc": f"{nm} with readonly GLOBIGNORE='*'",
                "rc": r_ro["rc"],
                "failed_closed": r_ro["rc"] != 0,
                "stdout_last": (r_ro["stdout"].splitlines()[-1] if r_ro["stdout"].splitlines() else "")[:140],
                "stderr_head": r_ro["stderr"][:140],
            })

        # Test E: Precheck with readonly GLOBIGNORE hiding a live sealed folder!
        pre_home = os.path.join(tmp, "pre_home")
        pre_runs = os.path.join(pre_home, "work", "runs")
        os.makedirs(os.path.join(pre_runs, "li2s_s05_kgy_run1"), exist_ok=True)
        open(os.path.join(pre_runs, "li2s_s05_kgy_run1", "PAUSED.txt"), "w").write("PHASE=J\npaused\n")
        open(os.path.join(pre_runs, "li2s_s05_kgy_run1", "state.txt"), "w").write("PHASE=PAUSED\n")
        os.makedirs(os.path.join(pre_runs, VOID_NAME, "out"), exist_ok=True)
        open(os.path.join(pre_runs, VOID_NAME, "out", "v1_uma_energies.json"), "wb").write(SEAL_BYTES)
        open(os.path.join(pre_runs, VOID_NAME, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        # Add a SECOND live sealed folder that MUST cause precheck to stop!
        hidden = os.path.join(pre_runs, "gbthv1_20261221_063048")
        os.makedirs(os.path.join(hidden, "out"), exist_ok=True)
        open(os.path.join(hidden, "out", "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
        open(os.path.join(hidden, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        # Fake nvidia-smi & sleep & pgrep (return 1 = no QE)
        pre_bin = os.path.join(tmp, "pre_bin")
        os.makedirs(pre_bin, exist_ok=True)
        open(os.path.join(pre_bin, "tmux"), "w").write("#!/usr/bin/env bash\necho \"can't find session\" >&2\nexit 1\n")
        open(os.path.join(pre_bin, "nvidia-smi"), "w").write("#!/usr/bin/env bash\necho '100, 5'\n")
        open(os.path.join(pre_bin, "sleep"), "w").write("#!/usr/bin/env bash\nexit 0\n")
        open(os.path.join(pre_bin, "pgrep"), "w").write("#!/usr/bin/env bash\nexit 1\n")
        for x in ("tmux", "nvidia-smi", "sleep", "pgrep"):
            os.chmod(os.path.join(pre_bin, x), 0o755)
        pre_mod = PRE.replace(f"VS={VOID_SEAL_ORIG};", f"VS={SEAL_SHA};")
        r_pre_ro = run_bash(
            f'GLOBIGNORE="$HOME/work/runs/gbthv1_20261221_063048"; readonly GLOBIGNORE\n{pre_mod}',
            env={"HOME": pre_home, "PATH": f"{pre_bin}:/usr/local/bin:/usr/bin:/bin"},
            cwd=pre_home,
        )
        cases.append({
            "id": "precheck_readonly_globignore_bypass",
            "desc": "Frozen precheck (899dd027) with readonly GLOBIGNORE pointing to live sealed folder -> FALSE PASS!",
            "rc": r_pre_ro["rc"],
            "false_pass": ("✅ 확인 끝" in r_pre_ro["stdout"] and r_pre_ro["rc"] == 0),
            "stdout_tail": "\n".join(r_pre_ro["stdout"].splitlines()[-3:]),
            "stderr_head": r_pre_ro["stderr"][:140],
        })

        # Test F: V9 symlinks on $JD, $JD/out, $JD/in in §4 + unset USER under set -u!
        for sym_kind in ("jd_symlink", "jd_out_symlink", "jd_in_symlink", "runs_symlink"):
            t2 = tempfile.mkdtemp(prefix="gu_v9_")
            try:
                h2 = os.path.join(t2, "home_alice")
                r2 = os.path.join(h2, "work", "runs")
                if sym_kind == "runs_symlink":
                    real_runs = os.path.join(t2, "real_runs")
                    os.makedirs(real_runs, exist_ok=True)
                    os.makedirs(os.path.join(h2, "work"), exist_ok=True)
                    os.symlink(real_runs, r2)
                else:
                    os.makedirs(r2, exist_ok=True)
                # Void run
                vd = os.path.join(r2, VOID_NAME)
                os.makedirs(os.path.join(vd, "out"), exist_ok=True)
                open(os.path.join(vd, "out", "v1_uma_energies.json"), "wb").write(SEAL_BYTES)
                open(os.path.join(vd, "done.txt"), "w").write("RC=0 WALL_S=1\n")
                # Live sealed run
                jd = os.path.join(r2, f"gbthv1_{LIVE_ID}")
                if sym_kind == "jd_symlink":
                    real_jd = os.path.join(t2, "real_jd")
                    os.makedirs(os.path.join(real_jd, "out"), exist_ok=True)
                    os.makedirs(os.path.join(real_jd, "in"), exist_ok=True)
                    open(os.path.join(real_jd, "out", "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
                    open(os.path.join(real_jd, "done.txt"), "w").write("RC=0 WALL_S=1\n")
                    os.symlink(real_jd, jd)
                else:
                    os.makedirs(jd, exist_ok=True)
                    open(os.path.join(jd, "done.txt"), "w").write("RC=0 WALL_S=1\n")
                    if sym_kind == "jd_out_symlink":
                        real_out = os.path.join(t2, "real_out")
                        os.makedirs(real_out, exist_ok=True)
                        open(os.path.join(real_out, "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
                        os.symlink(real_out, os.path.join(jd, "out"))
                        os.makedirs(os.path.join(jd, "in"), exist_ok=True)
                    elif sym_kind == "jd_in_symlink":
                        os.makedirs(os.path.join(jd, "out"), exist_ok=True)
                        open(os.path.join(jd, "out", "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
                        real_in = os.path.join(t2, "real_in")
                        os.makedirs(real_in, exist_ok=True)
                        os.symlink(real_in, os.path.join(jd, "in"))
                    else:
                        os.makedirs(os.path.join(jd, "out"), exist_ok=True)
                        open(os.path.join(jd, "out", "v1_uma_energies.json"), "wb").write(LIVE_SEAL_BYTES)
                        os.makedirs(os.path.join(jd, "in"), exist_ok=True)
                res_v9 = run_bash(
                    S4.replace(VOID_SEAL_ORIG, SEAL_SHA),
                    env={"HOME": h2, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
                    cwd=h2,
                )
                stop_ln = next((l for l in res_v9["stdout"].splitlines() if "⛔" in l), "")
                cases.append({
                    "id": f"v9_s4_{sym_kind}",
                    "desc": f"§4 target with {sym_kind}",
                    "rc": res_v9["rc"],
                    "stopped_at_link_guard": "링크가 있다" in stop_ln,
                    "stop_line": stop_ln[:160],
                })
            finally:
                shutil.rmtree(t2, ignore_errors=True)

        # Test G: Caller set -euo pipefail + IFS=: + unset USER on §2, §4, §4-1, §5 (verify no unbound variable error!)
        for nm, blk, pre_vars in [
            ("§2", S2.replace(VOID_SEAL_ORIG, SEAL_SHA), ""),
            ("§4", S4.replace(VOID_SEAL_ORIG, SEAL_SHA), ""),
            ("§4-1", S41, f"ID={LIVE_ID}; DG={LIVE_SEAL_SHA}\n"),
            ("§5", S5, f"ID={LIVE_ID}; SHA={LIVE_SEAL_SHA}\n"),
        ]:
            r_euo = run_bash(
                f"unset USER\nset -e -u -o pipefail\nIFS=:\n{pre_vars}{blk}",
                env={"HOME": home, "PATH": f"{fbin}:/usr/local/bin:/usr/bin:/bin"},
                cwd=home,
            )
            cases.append({
                "id": f"caller_euo_ifs_unset_user_{nm}",
                "desc": f"{nm} under unset USER + set -euo pipefail + IFS=:",
                "rc": r_euo["rc"],
                "unbound_var_err": "unbound variable" in r_euo["stderr"],
                "stop_line": next((l for l in r_euo["stdout"].splitlines() if "⛔" in l), "")[:140],
                "stderr_head": r_euo["stderr"][:140],
            })

        # Test H: Specifically verify §4 L912 PV=(... "${USER:-} $AC" ...) under set -u + unset USER
        r_pv = run_bash(
            'unset USER; set -u; AC=alice; HN=node01.example.invalid; HS=node01; IPS=192.0.2.10; HOME=/home/alice; HP=/home/alice; GH=/home/alice; PV=("$HOME" "$HP" "$GH" "${USER:-} $AC" "$HN $HS ${HN%%.*}" "$IPS"); printf "%s\\n" "${PV[3]}"',
            env={"PATH": "/usr/bin:/bin"},
        )
        cases.append({
            "id": "v9_pv_unset_user_set_u",
            "desc": "§4 L912 PV expansion under set -u with unset USER",
            "rc": r_pv["rc"],
            "stdout": r_pv["stdout"].strip(),
            "stderr": r_pv["stderr"].strip(),
            "ok": r_pv["rc"] == 0 and r_pv["stdout"].strip() == "alice",
        })

        # Test I: §4 L937 SIGPIPE under caller set -o pipefail when progress.txt is >128KB!
        r_pipe = run_bash(
            'set -o pipefail; python3 -c "print(\'sealed_sha256=abc\'); print(\'x\'*200000)" | grep -qx "sealed_sha256=abc"',
            env={"PATH": "/usr/bin:/bin"},
        )
        cases.append({
            "id": "s4_l937_pipefail_sigpipe_demo",
            "desc": "Demonstrate grep -q early exit causes SIGPIPE (rc 141) under caller set -o pipefail when input >64KB (cf. §4 L937)",
            "rc": r_pipe["rc"],
            "failed_under_pipefail": r_pipe["rc"] != 0,
        })

    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return cases

def main():
    res = {
        "h64_audit": probe_h64_unit(),
        "shopt_v9_v11_e2e": probe_block_nocasematch_and_shopt(),
    }
    with open("/tmp/gu_probe_C/probe_v9_v11_shopt_results.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)

    print("=== h64 unit audit ===")
    print("all_4_blocks_identical_h64:", res["h64_audit"]["all_4_blocks_identical_h64"])
    for c in res["h64_audit"]["cases"]:
        if not c["ok"]:
            print("  FAIL:", c["id"], c["desc"], "rc=", c["actual_rc"], "stdout=", c["stdout"])
    print(f"  total: {sum(1 for c in res['h64_audit']['cases'] if c['ok'])}/{len(res['h64_audit']['cases'])} ok")
    print("=== shopt / V9 / V11 E2E ===")
    for c in res["shopt_v9_v11_e2e"]:
        print(" ", c["id"], "->", {k: v for k, v in c.items() if k not in ("id", "desc")})

if __name__ == "__main__":
    main()
