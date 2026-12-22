#!/usr/bin/env python3
"""Shared isolated read-only test harness for GU-A Stage-2 probes.
NEVER writes to /tmp/gu_review_7c8400ae7.
Uses ONLY RFC test addresses, fake user 'alice', fake home, generic host 'node01.box.example.invalid'.
"""
import hashlib
import os
import shutil
import stat
import subprocess
import tempfile

REPO = "/tmp/gu_review_7c8400ae7"
DOC = os.path.join(REPO, "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md")
INP_111 = os.path.join(REPO, "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45")
BR = "claude/evac-2026-12-16"
RT = "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53"

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(p):
    return sha256_bytes(open(p, "rb").read())

def extract_blocks():
    lines = open(DOC, "r", encoding="utf-8").read().splitlines()
    coll = "\n".join(lines[438:1312]) + "\n"
    push = "\n".join(lines[1319:1345]) + "\n"
    rd_py = "\n".join(lines[445:1229]) + "\n"
    assert sha256_bytes(coll.encode()).startswith("b940f561ac8b974b")
    assert sha256_bytes(push.encode()).startswith("b0903319a929267e")
    return coll, push, rd_py

def patch_coll(coll, n="gbrlx111", j="510111", n_raw=None, j_raw=None):
    target = "N=FILL_JOB_NAME; J=FILL_JOBID"
    assert target in coll
    repl = f"N={n_raw if n_raw is not None else n}; J={j_raw if j_raw is not None else j}"
    return coll.replace(target, repl, 1)

def patch_push(push, n="gbrlx111", j="510111", d="0"*64, n_raw=None, j_raw=None, d_raw=None):
    target = "N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST"
    assert target in push
    repl = f"N={n_raw if n_raw is not None else n}; J={j_raw if j_raw is not None else j}; D={d_raw if d_raw is not None else d}"
    return push.replace(target, repl, 1)

def make_sandbox(root, job_name="gbrlx111", job_id="510111", user="alice", host="node01.box.example.invalid",
                 home_in_out=True, steps=("01_rigid_d08p00", "02_rigid_d10p00"), rc=0, stopped_line=None,
                 extra_files=None, postcheck_last=False, real_git=None):
    """Create fake HOME, bare origin, MAIN clone, fake bin (squeue, sacct, hostname, getent, optional git wrapper), and valid job dir."""
    home = os.path.join(root, "home", user)
    fbin = os.path.join(root, "bin")
    origin = os.path.join(root, "origin.git")
    main = os.path.join(home, "work", "Yonghoon-DEM-DFT")
    jd = os.path.join(home, "work", "ibb_jobs", f"{job_name}_{job_id}")
    pl = os.path.join(jd, "pseudo_local")
    os.makedirs(fbin, exist_ok=True)
    os.makedirs(pl, exist_ok=True)
    os.makedirs(os.path.dirname(main), exist_ok=True)

    # Fake tools
    def mkbin(name, content):
        p = os.path.join(fbin, name)
        open(p, "w", encoding="utf-8").write(content)
        os.chmod(p, 0o755)

    mkbin("squeue", "#!/usr/bin/env bash\nexit 0\n")
    mkbin("sacct", f"#!/usr/bin/env bash\necho 'JobID|JobName|State|ExitCode|Elapsed|Start|End'\necho '{job_id}|{job_name}|COMPLETED|0:0|00:01:00|2026-12-21T00:00:00|2026-12-21T00:01:00'\n")
    mkbin("hostname", f"#!/usr/bin/env bash\necho '{host}'\n")
    mkbin("getent", f"#!/usr/bin/env bash\necho '{user}:x:1000:1000::{home}:/bin/bash'\n")

    # Initialize bare origin + MAIN clone with sealed inputs for 111_0.45
    git_bin = real_git or shutil.which("git")
    git_env = {
        "PATH": os.environ["PATH"],
        "HOME": home,
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "init",
        "GIT_AUTHOR_EMAIL": "init@example.invalid",
        "GIT_COMMITTER_NAME": "init",
        "GIT_COMMITTER_EMAIL": "init@example.invalid",
    }
    subprocess.run([git_bin, "init", "--bare", "-q", "-b", BR, origin], check=True, env=git_env)
    seed = os.path.join(root, "seed")
    subprocess.run([git_bin, "init", "-q", "-b", BR, seed], check=True, env=git_env)
    inp_dst = os.path.join(seed, "db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45")
    shutil.copytree(INP_111, inp_dst)
    subprocess.run([git_bin, "-C", seed, "add", "."], check=True, env=git_env)
    subprocess.run([git_bin, "-C", seed, "commit", "-q", "-m", "seed"], check=True, env=git_env)
    subprocess.run([git_bin, "-C", seed, "remote", "add", "origin", origin], check=True, env=git_env)
    subprocess.run([git_bin, "-C", seed, "push", "-q", "origin", f"{BR}:{BR}"], check=True, env=git_env)
    subprocess.run([git_bin, "clone", "-q", "-b", BR, origin, main], check=True, env=git_env)

    # Populate job dir with sealed inputs + canonical PSEUDO_SHA256 + fake UPFs in pseudo_local
    for fn in os.listdir(INP_111):
        src_f = os.path.join(INP_111, fn)
        if os.path.isfile(src_f):
            shutil.copy2(src_f, os.path.join(jd, fn))

    # Build synthetic UPFs & matching PSEUDO_SHA256 (matching ATOMIC_SPECIES in 111_0.45 .in)
    upfs = [
        ("Cl", "cl_pbe_v1.4.uspp.F.UPF"),
        ("Li", "li_pbe_v1.4.uspp.F.UPF"),
        ("P", "P.pbe-n-rrkjus_psl.1.0.0.UPF"),
        ("S", "s_pbe_v1.4.uspp.F.UPF"),
    ]
    ps_lines = []
    for el, ufn in sorted(upfs, key=lambda t: t[1]):
        data = f"FAKE UPF {el} {ufn}\n".encode("utf-8")
        open(os.path.join(pl, ufn), "wb").write(data)
        ps_lines.append(f"{sha256_bytes(data)}  {ufn}\n")
    open(os.path.join(jd, "PSEUDO_SHA256"), "w", encoding="utf-8").write("".join(ps_lines))
    hpp = sha256_file(os.path.join(jd, "PSEUDO_SHA256"))

    # Create step .out + .receipt / .postcheck
    real_pl = os.path.join(os.path.realpath(jd), "pseudo_local")
    for idx, st in enumerate(steps):
        if home_in_out is True or (isinstance(home_in_out, (set, list, tuple)) and st in home_in_out):
            pp_block = "".join(
                f"     PseudoPot. # {i+1} for {el:<2s} read from file:\n     {real_pl}/{ufn}\n"
                f"     MD5 check sum: 0000000000000000000000000000000{i}\n\n"
                for i, (el, ufn) in enumerate(upfs)
            )
            out_txt = f"     Program PWSCF v.7.4.1 starts on 21Dec2026\n\n{pp_block}     bfgs converged in 1 scf cycles\n   JOB DONE.\n"
        else:
            out_txt = "     Program PWSCF v.7.4.1 starts on 21Dec2026\n     early crash before pseudo read\n"
        out_p = os.path.join(jd, f"{st}.out")
        open(out_p, "w", encoding="utf-8").write(out_txt)
        hi = sha256_file(os.path.join(jd, f"{st}.in"))
        ho = sha256_file(out_p)
        if postcheck_last and idx == len(steps) - 1:
            rec_txt = f"STEP={st}\nRC={rc}\nPOSTCHECK=ok\nIN_SHA256={hi}\nPP_SHA256={hpp}\nOUT_SHA256={ho}\nRUNTIME_SHA256={RT}\n"
            open(os.path.join(jd, f"{st}.postcheck"), "w", encoding="utf-8").write(rec_txt)
        else:
            rec_txt = f"STEP={st}\nRC=0\nIN_SHA256={hi}\nPP_SHA256={hpp}\nOUT_SHA256={ho}\nRUNTIME_SHA256={RT}\n"
            open(os.path.join(jd, f"{st}.receipt"), "w", encoding="utf-8").write(rec_txt)

    open(os.path.join(jd, "done.txt"), "w", encoding="utf-8").write(f"RC={rc} WALL_S=42\n")
    if rc != 0:
        sl = stopped_line or f"STOP {steps[-1]} rc={rc} (test stop)"
        open(os.path.join(jd, "STOPPED.txt"), "w", encoding="utf-8").write(sl + "\n")

    if extra_files:
        for rel, data in extra_files.items():
            p = os.path.join(jd, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            mode = "wb" if isinstance(data, bytes) else "w"
            with open(p, mode) as f:
                f.write(data)

    env = {
        "PATH": f"{fbin}:{os.environ['PATH']}",
        "HOME": home,
        "USER": user,
        "LC_ALL": "C.UTF-8",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_NOSYSTEM": "1",
    }
    return {
        "root": root,
        "home": home,
        "fbin": fbin,
        "origin": origin,
        "main": main,
        "seed": seed,
        "jd": jd,
        "env": env,
        "git": git_bin,
    }

def run_bash(script, env, prelude="", cwd=None, timeout=30):
    full = (prelude + "\n" if prelude else "") + script
    p = subprocess.run(["bash", "-c", full], env=env, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr

def parse_digest(stdout):
    for ln in stdout.splitlines():
        if "push 블록 셋째 줄:" in ln and "D=" in ln:
            return ln.split("D=", 1)[1].strip()
    return None
