#!/usr/bin/env python3
"""Probe 04: Audit rd.py proof (raw == red legitimate failed job!), h64, IFS, shell options
(set -f, nullglob, failglob, nocaseglob, nocasematch, GLOBIGNORE, set -u, set -e, pipefail),
NAMEOK edge cases, and differential check vs gb_relax_parent_proofs.py.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

DOC = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
REPO = "/tmp/gt_review_bd8e7d0cf"
RD_PATH = "/tmp/gt_probe_A/rd_bd8e7d0cf.py"
OUT_JSON = "/tmp/gt_probe_A/probe_04_proof_ifs_shell.json"

def extract_block():
    txt = open(DOC, encoding="utf-8").read()
    m = re.search(r"```bash\n(.*?)\n```", txt, re.S)
    assert m
    return m.group(1)

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def test_rd_proof_raw_eq_red_and_diff():
    """Unit & differential tests of rd.py proof vs gb_relax_parent_proofs.py."""
    results = []
    # Case 1: Legitimate failed step (02_open_relax.out has NO $HOME because pw.x/mpirun crashed before printing PseudoPot)
    # while 01_gb_relax succeeded (raw != red) and 02_open_relax wrote 02_open_relax.postcheck (raw == red)!
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510111")
        os.mkdir(g)
        out1_raw = b"     Program PWSCF v.7.4.1 starts\n     /home/alice/work/ibb_jobs/gbrlx111_510111/pseudo_local/cl.UPF\n"
        out1_red = b"     Program PWSCF v.7.4.1 starts\n     ~/work/ibb_jobs/gbrlx111_510111/pseudo_local/cl.UPF\n"
        out2_raw = b"     Program PWSCF v.7.4.1 starts\n     Error in routine read_namelists (1): bad input\n"
        out2_red = out2_raw  # NO $HOME in 02_open_relax.out!
        h1_raw, h1_red = sha_bytes(out1_raw), sha_bytes(out1_red)
        h2_raw, h2_red = sha_bytes(out2_raw), sha_bytes(out2_red)
        open(os.path.join(g, "01_gb_relax.out"), "wb").write(out1_red)
        open(os.path.join(g, "02_open_relax.out"), "wb").write(out2_red)
        open(os.path.join(g, "01_gb_relax.receipt"), "w").write(f"STEP=01_gb_relax\nRC=0\nOUT_SHA256={h1_raw}\n")
        open(os.path.join(g, "02_open_relax.postcheck"), "w").write(f"STEP=02_open_relax\nRC=1\nPOSTCHECK=ok\nOUT_SHA256={h2_raw}\n")
        bf = os.path.join(d, "bound")
        open(bf, "w").write(f"01_gb_relax.receipt 01_gb_relax.out {h1_raw}\n02_open_relax.postcheck 02_open_relax.out {h2_raw}\n")
        pf = os.path.join(g, "redaction_proof.txt")
        open(pf, "w").write(
            "SCHEMA=gb_relax redaction-proof v1\n"
            "JOB=510111 gbrlx111\n"
            f"BOUND 01_gb_relax.receipt OUT_SHA256 01_gb_relax.out raw={h1_raw} red={h1_red}\n"
            f"BOUND 02_open_relax.postcheck OUT_SHA256 02_open_relax.out raw={h2_raw} red={h2_red}\n"
        )
        # Write RAW_SHA256SUMS so gb_relax_parent_proofs.py can also inspect it
        names = sorted(os.listdir(g))
        open(os.path.join(g, "RAW_SHA256SUMS"), "w").write(
            "".join(f"{sha_bytes(open(os.path.join(g, n), 'rb').read())}  {n}\n" for n in names)
        )
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510111", "gbrlx111"], capture_output=True, text=True)
        p_pp = subprocess.run([sys.executable, "-B", f"{REPO}/tools/wad/gb_relax_parent_proofs.py", "redaction", "--dir", g], capture_output=True, text=True)
        results.append({
            "case": "legit_step2_early_crash_raw_eq_red",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
            "parent_proofs_rc": p_pp.returncode,
            "parent_proofs_stdout": p_pp.stdout.strip(),
            "note": "Step 01 redacted (raw!=red), Step 02 crashed before PseudoPot so no $HOME in 02_open_relax.out (raw==red). gb_relax_parent_proofs ACCEPTS (rc=0: 01 가림 증명, 02 직접 일치), while rd.py proof ABORTS (rc=3) blocking collection of a real failed job!",
        })

    # Case 2: Step 01 itself crashed immediately (empty 01_gb_relax.out, 01_gb_relax.postcheck)
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510112")
        os.mkdir(g)
        out1 = b""  # empty output on immediate mpirun crash
        h1 = sha_bytes(out1)
        open(os.path.join(g, "01_gb_relax.out"), "wb").write(out1)
        open(os.path.join(g, "01_gb_relax.postcheck"), "w").write(f"STEP=01_gb_relax\nRC=139\nPOSTCHECK=ok\nOUT_SHA256={h1}\n")
        bf = os.path.join(d, "bound")
        open(bf, "w").write(f"01_gb_relax.postcheck 01_gb_relax.out {h1}\n")
        open(os.path.join(g, "redaction_proof.txt"), "w").write(
            "SCHEMA=gb_relax redaction-proof v1\nJOB=510112 gbrlx111\n"
            f"BOUND 01_gb_relax.postcheck OUT_SHA256 01_gb_relax.out raw={h1} red={h1}\n"
        )
        names = sorted(os.listdir(g))
        open(os.path.join(g, "RAW_SHA256SUMS"), "w").write(
            "".join(f"{sha_bytes(open(os.path.join(g, n), 'rb').read())}  {n}\n" for n in names)
        )
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510112", "gbrlx111"], capture_output=True, text=True)
        p_pp = subprocess.run([sys.executable, "-B", f"{REPO}/tools/wad/gb_relax_parent_proofs.py", "redaction", "--dir", g], capture_output=True, text=True)
        results.append({
            "case": "legit_step1_immediate_crash_empty_out",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
            "parent_proofs_rc": p_pp.returncode,
            "parent_proofs_stdout": p_pp.stdout.strip(),
        })

    # Case 3: 0 receipts/postchecks (no bound rows)
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510113")
        os.mkdir(g)
        bf = os.path.join(d, "bound")
        open(bf, "w").write("")
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510113", "gbrlx111"], capture_output=True, text=True)
        results.append({
            "case": "zero_bound_no_proof_file",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
        })

    # Case 4: Duplicate receipt in bound -> does rd.py proof reject or accept?
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510114")
        os.mkdir(g)
        out1_red = b"redacted\n"
        h1_raw = "a"*64
        h1_red = sha_bytes(out1_red)
        open(os.path.join(g, "01_gb_relax.out"), "wb").write(out1_red)
        open(os.path.join(g, "01_gb_relax.receipt"), "w").write(f"STEP=01_gb_relax\nRC=0\nOUT_SHA256={h1_raw}\n")
        bf = os.path.join(d, "bound")
        open(bf, "w").write(f"01_gb_relax.receipt 01_gb_relax.out {h1_raw}\n01_gb_relax.receipt 01_gb_relax.out {h1_raw}\n")
        open(os.path.join(g, "redaction_proof.txt"), "w").write(
            "SCHEMA=gb_relax redaction-proof v1\nJOB=510114 gbrlx111\n"
            f"BOUND 01_gb_relax.receipt OUT_SHA256 01_gb_relax.out raw={h1_raw} red={h1_red}\n"
            f"BOUND 01_gb_relax.receipt OUT_SHA256 01_gb_relax.out raw={h1_raw} red={h1_red}\n"
        )
        names = sorted(os.listdir(g))
        open(os.path.join(g, "RAW_SHA256SUMS"), "w").write(
            "".join(f"{sha_bytes(open(os.path.join(g, n), 'rb').read())}  {n}\n" for n in names)
        )
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510114", "gbrlx111"], capture_output=True, text=True)
        p_pp = subprocess.run([sys.executable, "-B", f"{REPO}/tools/wad/gb_relax_parent_proofs.py", "redaction", "--dir", g], capture_output=True, text=True)
        results.append({
            "case": "duplicate_bound_row_differential",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
            "parent_proofs_rc": p_pp.returncode,
            "parent_proofs_stdout": p_pp.stdout.strip(),
        })

    # Case 5: Receipt filename doesn't match .out stem (01_gb_relax.receipt -> 02_open_relax.out)
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510115")
        os.mkdir(g)
        out2_red = b"redacted2\n"
        h2_raw = "c"*64
        h2_red = sha_bytes(out2_red)
        open(os.path.join(g, "02_open_relax.out"), "wb").write(out2_red)
        open(os.path.join(g, "01_gb_relax.receipt"), "w").write(f"STEP=01_gb_relax\nRC=0\nOUT_SHA256={h2_raw}\n")
        bf = os.path.join(d, "bound")
        open(bf, "w").write(f"01_gb_relax.receipt 02_open_relax.out {h2_raw}\n")
        open(os.path.join(g, "redaction_proof.txt"), "w").write(
            "SCHEMA=gb_relax redaction-proof v1\nJOB=510115 gbrlx111\n"
            f"BOUND 01_gb_relax.receipt OUT_SHA256 02_open_relax.out raw={h2_raw} red={h2_red}\n"
        )
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510115", "gbrlx111"], capture_output=True, text=True)
        results.append({
            "case": "mismatched_stem_in_bound",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
        })

    # Case 6: Leading dash in receipt name (-01.receipt)
    with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
        g = os.path.join(d, "gbrlx111_510116")
        os.mkdir(g)
        out_red = b"redacted3\n"
        h_raw = "d"*64
        h_red = sha_bytes(out_red)
        open(os.path.join(g, "-01.out"), "wb").write(out_red)
        bf = os.path.join(d, "bound")
        open(bf, "w").write(f"-01.receipt -01.out {h_raw}\n")
        open(os.path.join(g, "redaction_proof.txt"), "w").write(
            "SCHEMA=gb_relax redaction-proof v1\nJOB=510116 gbrlx111\n"
            f"BOUND -01.receipt OUT_SHA256 -01.out raw={h_raw} red={h_red}\n"
        )
        p_rd = subprocess.run([sys.executable, "-I", RD_PATH, "proof", g, bf, "510116", "gbrlx111"], capture_output=True, text=True)
        results.append({
            "case": "leading_dash_in_rd_proof_only",
            "rd_proof_rc": p_rd.returncode,
            "rd_proof_stdout": p_rd.stdout.strip(),
            "note": "rd.py proof allows leading '-' in receipt/.out regex, though rd.py check NAMEOK later rejects leading '-'",
        })

    return results

def test_nameok_edge_cases():
    cases = [
        ".hidden", "..double", "a..b", "01_gb_relax.out", "-note.txt",
        "notes(1).log", "has space.txt", "a+b.txt", "foo@bar.txt", "foo:bar.txt",
        "a\tb.txt", "foo\x00"[:3], ".git", ".env",
    ]
    res = []
    for name in cases:
        with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as d:
            g = os.path.join(d, "g")
            os.mkdir(g)
            open(os.path.join(g, name), "w").write("clean\n")
            env = dict(os.environ, HOME="/home/alice")
            p = subprocess.run([sys.executable, "-I", RD_PATH, "check", "gbrlx111_510111", g, "alice", "/home/alice", "login01.example.invalid"],
                               capture_output=True, text=True, env=env)
            # Also test if gb_relax_parent_proofs raw_sums accepts this filename
            g2 = os.path.join(d, "g2")
            os.mkdir(g2)
            open(os.path.join(g2, name), "w").write("clean\n")
            h = sha_bytes(b"clean\n")
            open(os.path.join(g2, "RAW_SHA256SUMS"), "w").write(f"{h}  {name}\n")
            p_rs = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, '{REPO}/tools/wad'); import gb_relax_parent_proofs as p; print(p.raw_sums({g2!r}))"],
                                  capture_output=True, text=True)
            res.append({
                "filename": name,
                "rd_check_rc": p.returncode,
                "rd_check_stdout": p.stdout.strip(),
                "raw_sums_accepts": "None)" in p_rs.stdout.strip(),
            })
    return res

def test_shell_env_harnesses():
    """Run real extracted Stage-2 bash block inside a minimal fake HOME/origin sandbox under hostile caller shell settings!"""
    block = extract_block()
    # We'll harness the real block using a self-contained bash driver that sets up a valid fake gbrlx111 job
    # using the exact real inputs from /tmp/gt_review_bd8e7d0cf/db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45
    inp_dir = f"{REPO}/db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"
    rt = "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53"

    def run_e2e_variant(variant_name, shell_prefix, step2_no_home=False, extra_file=None, job_name_override=None):
        with tempfile.TemporaryDirectory(dir="/tmp/gt_probe_A") as root:
            H = os.path.join(root, "home")
            BIN = os.path.join(root, "bin")
            ORIGIN = os.path.join(root, "origin.git")
            MAIN = os.path.join(H, "work", "Yonghoon-DEM-DFT")
            N = job_name_override or "gbrlx111"
            J = "510999"
            JD = os.path.join(H, "work", "ibb_jobs", f"{N}_{J}")
            os.makedirs(BIN)
            os.makedirs(os.path.join(JD, "pseudo_local"))

            # Fake squeue, sacct, hostname, getent
            for cmd, body in [
                ("squeue", "#!/usr/bin/env bash\nexit 0\n"),
                ("sacct", "#!/usr/bin/env bash\necho 'JobID|JobName|State|ExitCode|Elapsed|Start|End'\necho '510999|gbrlx111|COMPLETED|0:0|00:01:00|2026-12-21T06:00:00|2026-12-21T06:01:00'\n"),
                ("hostname", "#!/usr/bin/env bash\necho 'login01.example.invalid'\n"),
                ("getent", f"#!/usr/bin/env bash\necho 'alice:x:1000:1000:::{H}:/bin/bash'\n"),
            ]:
                p = os.path.join(BIN, cmd)
                open(p, "w").write(body)
                os.chmod(p, 0o755)

            # Create bare origin + MAIN clone with real 111_0.45 inputs
            subprocess.run(["git", "init", "--bare", "-q", "-b", "claude/evac-2026-12-16", ORIGIN], check=True)
            subprocess.run(["git", "clone", "-q", ORIGIN, MAIN], check=True)
            dst_in = os.path.join(MAIN, "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45")
            os.makedirs(dst_in)
            for fn in os.listdir(inp_dir):
                shutil.copy2(os.path.join(inp_dir, fn), os.path.join(dst_in, fn))
                shutil.copy2(os.path.join(inp_dir, fn), os.path.join(JD, fn))
            subprocess.run(["git", "-C", MAIN, "add", "."], check=True)
            subprocess.run(["git", "-C", MAIN, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "init"], check=True)
            subprocess.run(["git", "-C", MAIN, "push", "-q", "origin", "HEAD:refs/heads/claude/evac-2026-12-16"], check=True)

            # Create fake UPFs in pseudo_local and PSEUDO_SHA256
            upfs = ["cl_pbe_v1.4.uspp.F.UPF", "li_pbe_v1.4.uspp.F.UPF", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "s_pbe_v1.4.uspp.F.UPF"]
            pp_lines = []
            for u in sorted(upfs):
                b = f"fake upf {u}\n".encode()
                open(os.path.join(JD, "pseudo_local", u), "wb").write(b)
                pp_lines.append(f"{sha_bytes(b)}  {u}\n")
            pp_txt = "".join(pp_lines).encode()
            open(os.path.join(JD, "PSEUDO_SHA256"), "wb").write(pp_txt)
            hpp = sha_bytes(pp_txt)

            # Create 03_gb_relax.out + receipt
            pl = os.path.join(os.path.realpath(JD), "pseudo_local")
            out1 = (
                "     Program PWSCF v.7.4.1 starts on 21Dec2026 at  6:00:00 \n"
                f"     PseudoPot. # 1 for Cl read from file:\n     {pl}/cl_pbe_v1.4.uspp.F.UPF\n"
                f"     PseudoPot. # 2 for Li read from file:\n     {pl}/li_pbe_v1.4.uspp.F.UPF\n"
                f"     PseudoPot. # 3 for P read from file:\n     {pl}/P.pbe-n-rrkjus_psl.1.0.0.UPF\n"
                f"     PseudoPot. # 4 for S read from file:\n     {pl}/s_pbe_v1.4.uspp.F.UPF\n"
                "     bfgs converged in 1 scf cycles\n   JOB DONE.\n"
            ).encode()
            open(os.path.join(JD, "03_gb_relax.out"), "wb").write(out1)
            hi1 = sha_bytes(open(os.path.join(JD, "03_gb_relax.in"), "rb").read())
            ho1 = sha_bytes(out1)
            open(os.path.join(JD, "03_gb_relax.receipt"), "w").write(
                f"STEP=03_gb_relax\nRC=0\nIN_SHA256={hi1}\nPP_SHA256={hpp}\nOUT_SHA256={ho1}\nRUNTIME_SHA256={rt}\n"
            )

            if step2_no_home:
                # Step 04 crashed before QE printed PseudoPot -> no $HOME in 04_open_relax.out!
                out2 = b"     Program PWSCF v.7.4.1 starts on 21Dec2026 at  6:00:10 \n     Error in routine iosys (1): out of memory\n"
                open(os.path.join(JD, "04_open_relax.out"), "wb").write(out2)
                hi2 = sha_bytes(open(os.path.join(JD, "04_open_relax.in"), "rb").read())
                ho2 = sha_bytes(out2)
                open(os.path.join(JD, "04_open_relax.postcheck"), "w").write(
                    f"STEP=04_open_relax\nRC=1\nPOSTCHECK=ok\nIN_SHA256={hi2}\nPP_SHA256={hpp}\nOUT_SHA256={ho2}\nRUNTIME_SHA256={rt}\n"
                )
                open(os.path.join(JD, "done.txt"), "w").write("RC=1 WALL_S=15\n")
                open(os.path.join(JD, "STOPPED.txt"), "w").write("STOP 04_open_relax rc=1 (early crash)\n")
            else:
                open(os.path.join(JD, "done.txt"), "w").write("RC=0 WALL_S=10\n")

            if extra_file:
                efn, ebody = extra_file
                open(os.path.join(JD, efn), "wb").write(ebody)

            # Substitute N and J in the real block
            b_run = block.replace("N=FILL_JOB_NAME; J=FILL_JOBID", f"N={N}; J={J}")
            script = shell_prefix + "\n" + b_run + "\n"
            sp = os.path.join(root, "run.sh")
            open(sp, "w", encoding="utf-8").write(script)

            env = {
                "PATH": f"{BIN}:/tmp/venv_agy_theta/bin:/usr/bin:/bin",
                "HOME": H,
                "USER": "alice",
                "LC_ALL": "C.UTF-8",
            }
            p = subprocess.run(["bash", sp], env=env, capture_output=True, text=True, cwd=root)
            return {
                "variant": variant_name,
                "rc": p.returncode,
                "pushed": "✅ 회수 push 끝" in p.stdout,
                "stdout_tail": "\n".join(p.stdout.strip().splitlines()[-6:]),
                "stderr_tail": "\n".join(p.stderr.strip().splitlines()[-6:]),
            }

    variants = [
        ("baseline_clean", "", False, None, None),
        ("e2e_step2_early_crash_raw_eq_red", "", True, None, None),
        ("caller_IFS_nl_tab", "IFS=$'\\n\\t'", False, None, None),
        ("caller_IFS_colon", "IFS=':'", False, None, None),
        ("caller_IFS_empty", "IFS=''", False, None, None),
        ("caller_IFS_slash", "IFS='/'", False, None, None),
        ("caller_IFS_zero", "IFS='0'", False, None, None),
        ("caller_set_f_noglob", "set -f", False, None, None),
        ("caller_shopt_nullglob", "shopt -s nullglob", False, None, None),
        ("caller_shopt_failglob", "shopt -s failglob", False, None, None),
        ("caller_shopt_nocaseglob", "shopt -s nocaseglob", False, None, None),
        ("caller_shopt_nocasematch", "shopt -s nocasematch", False, None, None),
        ("caller_shopt_nocasematch_upperN", "shopt -s nocasematch", False, None, "GBRLX111"),
        ("caller_GLOBIGNORE_star", "GLOBIGNORE='*'", False, None, None),
        ("caller_set_u_nounset", "set -u", False, None, None),
        ("caller_set_e_errexit", "set -e", False, None, None),
        ("caller_set_o_pipefail", "set -o pipefail", False, None, None),
        ("caller_set_euo_pipefail", "set -euo pipefail", False, None, None),
        ("caller_set_e_plus_sacct_fail", "set -e\nrm -f " + "NONEXIST", False, None, None),
        ("caller_shopt_nullglob_glob_receipt", "shopt -s nullglob", False, ("[a].receipt", b"STEP=x\n"), None),
        ("caller_shopt_failglob_glob_receipt", "shopt -s failglob", False, ("[a].receipt", b"STEP=x\n"), None),
        ("caller_dotfile_hidden", "", False, (".hidden", b"clean\n"), None),
    ]

    out = []
    for args in variants:
        out.append(run_e2e_variant(*args))
    return out

def main():
    proof_res = test_rd_proof_raw_eq_red_and_diff()
    name_res = test_nameok_edge_cases()
    shell_res = test_shell_env_harnesses()

    summary = {
        "proof_tests": proof_res,
        "nameok_tests": name_res,
        "e2e_shell_tests": shell_res,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("=== PROOF TESTS ===")
    for r in proof_res:
        print(f"  {r['case']:40s} rd_rc={r['rd_proof_rc']} pp_rc={r.get('parent_proofs_rc')} | {r['rd_proof_stdout'][:90]}")
    print("\n=== NAMEOK EDGE CASES ===")
    for r in name_res:
        print(f"  {r['filename']!r:18s} rd_rc={r['rd_check_rc']} raw_sums_accepts={r['raw_sums_accepts']}")
    print("\n=== E2E SHELL & REAL BLOCK TESTS ===")
    for r in shell_res:
        print(f"  {r['variant']:36s} rc={r['rc']} pushed={r['pushed']} | {r['stdout_tail'].splitlines()[-1] if r['stdout_tail'] else r['stderr_tail']}")

if __name__ == "__main__":
    main()
