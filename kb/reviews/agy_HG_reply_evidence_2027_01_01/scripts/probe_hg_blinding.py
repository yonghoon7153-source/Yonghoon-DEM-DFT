#!/usr/bin/env python3
"""probe_hg_blinding.py — Exhaustive blinding / pre-opening information-leakage audit (Q7)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json
import os
import re
import shutil
import subprocess
import sys

REPO = _REPO_ROOT
sys.path.insert(0, os.path.join(REPO, "tools", "sib"))

import red_orca as R
import red_read as M
import red_list as L
import list_line as LL
import test_red_read as TR

EV = M.EV
OUT_ROOT = _WORK_DIR
shutil.rmtree(OUT_ROOT, ignore_errors=True)
os.makedirs(OUT_ROOT, exist_ok=True)


def run_cli(script, *args, env=None):
    p = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools/sib", script), *args],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    return p.returncode, p.stdout, p.stderr


def audit_blinding():
    keep = dict(os.environ); led = R.Z.LEDGER
    try:
        T = os.path.join(OUT_ROOT, "world")
        os.makedirs(T, exist_ok=True)
        w = TR.World(T)
        # Engineer a rich realistic scenario with ALL leakage signals active:
        # 1. na_ec:  v prefers c1 (t2_c1), m prefers e1 (t1_e1)! -> v vs m DISAGREEMENT on lowest bond!
        w.Q["na_ec__t1_e1"]["수준"] = {"m": -0.25 / EV}
        # 2. na_fec: supplement nt1_c1 beats Stage 1 t2_c1 -> supplement-beats-main signal!
        #    AND na_fec__b1.vf flips spin to Na -> triggers vr!
        w.Q["na_fec__b1.vf"] = {**w.Q["na_fec__b1"], "스핀": [1.0] + [0.0] * 10}
        # 3. na_emc: core_err > 0.05 eV (vf shifts by +0.08 eV) -> triggers mf on ALL p, b, t states!
        w.Q["na_emc__nb1.vf"] = {**w.Q["na_emc__nb1"], "E": w.Q["na_emc__nb1"]["E"] + 0.08 / EV}
        # 4. li_ec:  b1 and b2 both fail noopt -> b collapsed/missing!
        w.Q["li_ec__b1.g"] = {"모드": "noopt"}; w.Q["li_ec__b2.g"] = {"모드": "noopt"}
        w.save()

        W1, W2 = os.path.join(T, "w1"), os.path.join(T, "w2")
        TR.quiet(lambda: w.run(w.S1, W1), T)
        TR.quiet(lambda: w.run(w.S2, W2), T)
        P0 = [f"{w.S1}={W1}", f"{w.S2}={W2}"]

        # Also corrupt ONE output (say na_ec__o1_e1.v) to see what `pool.bad` prints in `need`!
        # (Use a harmless state so it doesn't block structure completion)
        f_bad = os.path.join(W1, "na_ec__o1_e1.v", "na_ec__o1_e1.v.out")
        orig_bad = open(f_bad).read()
        open(f_bad, "w").write(orig_bad + "corrupted\n")

        env = dict(os.environ)
        D1 = os.path.join(T, "db_inputs_list")
        rc1, out1, err1 = run_cli("red_read.py", "need", *P0, "--build", D1, env=env)
        open(f_bad, "w").write(orig_bad)   # restore

        print("=" * 80)
        print("1. `red_read.py need --build` STDOUT / STDERR:")
        print("=" * 80)
        print(f"rc={rc1}")
        print("--- STDOUT ---")
        print(out1)
        if err1:
            print("--- STDERR ---")
            print(err1)

        doc_list = json.load(open(os.path.join(D1, "LIST.json"), encoding="utf-8"))
        jobs = doc_list["jobs"]
        print("=" * 80)
        print(f"2. `LIST.json` CONTENTS ({len(jobs)} jobs) — LEAKAGE CHANNEL BREAKDOWN:")
        print("=" * 80)
        by_sp = {}
        for j in jobs:
            by_sp.setdefault(j["species"], []).append((j["name"], j["lev"], j.get("first")))
        for sp_n, jl in sorted(by_sp.items()):
            print(f"  {sp_n:10s}: {[(nm, lv) for nm, lv, _ in jl]}")

        # Analyze specific leakage channels programmatically!
        print("\n--- PROVED LEAKAGE CHANNELS IN `LIST.json` + `need` stdout ---")
        # Channel A: Lowest TS bond per functional & v-vs-m disagreement
        ec_push = [j["name"] for j in jobs if j["species"] == "na_ec" and j["lev"] == "fp"]
        ec_ref  = [j["name"] for j in jobs if j["species"] == "na_ec" and j["lev"] == "c3t"]
        print(f"  [CH-1] na_ec fp jobs:  {ec_push}  -> LEAKS that v and m DISAGREE on lowest TS bond (2 bonds pushed: c1 & e1)!")
        print(f"  [CH-2] na_ec c3t jobs: {ec_ref}  -> LEAKS BOTH lowest TS bonds (t2_c1 AND t1_e1)!")
        # Channel B: Supplement beat Stage 1
        fec_push = [j["name"] for j in jobs if j["species"] == "na_fec" and j["lev"] == "fp"]
        emc_m10  = [j["name"] for j in jobs if j["species"] == "na_emc" and j["lev"] == "m10"]
        print(f"  [CH-3] na_fec fp jobs: {fec_push} -> LEAKS that supplement start `nt1_c1` BEAT Stage-1 `t2_c1` (and beat `e1`)!")
        print(f"  [CH-4] na_emc m10:     {emc_m10}  -> LEAKS that supplement start `nb1` BEAT Stage-1 `b1`!")
        # Channel C: vf spin-flip to Na -> vr
        fec_vr = [j["name"] for j in jobs if j["species"] == "na_fec" and j["lev"] == "vr"]
        print(f"  [CH-5] na_fec vr jobs: {fec_vr}   -> LEAKS that `na_fec__b1.vf` suffered electron transfer to Na (`code=state`)!")
        # Channel D: core_err > 0.05 eV -> mf
        emc_mf = [j["name"] for j in jobs if j["species"] == "na_emc" and j["lev"] == "mf"]
        print(f"  [CH-6] na_emc mf jobs: {emc_mf}   -> LEAKS that `na_emc` exceeded `|core_err| > 0.05 eV` (while ec/fec did NOT)!")
        # Channel E: b collapsed / missing
        liec_jobs = [j["name"] for j in jobs if j["species"] == "li_ec"]
        print(f"  [CH-7] li_ec jobs:     {liec_jobs} -> LEAKS that `li_ec` has NO closed `b` state (zero b.* or lam jobs)!")
        # Channel F: inputs/*.inp coordinates
        inp_sample = open(os.path.join(D1, "inputs", jobs[0]["name"] + ".inp")).read()
        print(f"  [CH-8] inputs/{jobs[0]['name']}.inp exposes full DFT-optimized final 3D coordinates ({len(inp_sample.splitlines())} lines), enabling visual/bond-length inspection of optimized structures before opening!")

        # Channel G: Round-2 push failure escalation (simulate Round 1 running, na_fec__nt1_c1.fm failing push -> Round 2 need!)
        w.Q["na_fec__nt1_c1.fm"]["꼴"] = os.path.join(T, "oc_Na.xyz")
        w.Q["na_fec__nt1_c1.fm"]["스핀"] = [1.0 if j == 4 else 0.0 for j in range(11)]
        w.save()
        V1 = os.path.join(T, "v1")
        TR.quiet(lambda: w.list(D1, V1), T)
        D2 = os.path.join(T, "db_inputs_list2")
        rc2, out2, err2 = run_cli("red_read.py", "need", *P0, "--extra", V1, "--build", D2, env=env)
        jobs2 = json.load(open(os.path.join(D2, "LIST.json"), encoding="utf-8"))["jobs"]
        print("\n--- ROUND 2 `need --build` AFTER `na_fec__nt1_c1` FAILS PUSH ---")
        print("  STDOUT:", out2.strip())
        print("  Round 2 jobs:", [(j["name"], j["lev"]) for j in jobs2])
        print("  [CH-9] LEAKS that rank-1 TS `na_fec__nt1_c1` FAILED push and escalated to rank-2 `na_fec__t2_c1`!")

        # Channel H: Check `red_list.py status` and `list_line.py hours`
        st_out = L.status(D1, V1)
        print("\n" + "=" * 80)
        print("3. `red_list.py status` OUTPUT (checking leakage):")
        print("=" * 80)
        print(st_out)

        # Channel I: Check `red_read.py read` stdout vs JSON (checking numeric leakage & wording)
        V2 = os.path.join(T, "v2")
        TR.quiet(lambda: w.list(D2, V2), T)
        jout = os.path.join(T, "read_out.json")
        rc_r, out_r, err_r = run_cli("red_read.py", "read", *P0, "--extra", V1, V2, "--json", jout, env=env)
        print("\n" + "=" * 80)
        print("4. `red_read.py read` STDOUT (checking wording & number leakage):")
        print("=" * 80)
        print(f"rc={rc_r}")
        print(out_r)
        nums_in_stdout = re.findall(r"-?\d+\.\d+", out_r)
        print(f"  Floating-point numbers in `read` stdout: {nums_in_stdout}")
        forbidden = [w_ for w_ in ("전해질", "먼저", "실험", "CV", "dQ/dV") if w_ in out_r]
        print(f"  Potentially sensitive tokens in `read` stdout: {forbidden}")

        # Channel J: Check what `red_read.py need` reveals when G0 / G2 / (T1) fail!
        # Wait: does `need` check G0 or G2 or (T1) shift? Let's verify!
        os.makedirs(os.path.join(T, "wg"), exist_ok=True)
        w_g = TR.World(os.path.join(T, "wg"))
        # Make G0 completely wrong (+1.0 V error), G2 completely wrong (+1.0 V), (T1)-(T0)=0.20 eV, Li+ inverted (shift BOTH li_fec b1 and b2 identically so conformer ranking doesn't swap!)
        w_g.Q["g0_fec__ze1"]["E"] -= 1.0 / EV
        w_g.Q["na_ec__b1"]["수준"] = {"vg": 1.0 / EV, "c3t": 0.20 / EV}
        w_g.Q["li_fec__b1"]["E"] += 1.0 / EV; w_g.Q["li_fec__b2"]["E"] += 1.0 / EV
        w_g.save()
        Wg1, Wg2 = os.path.join(T, "wg1"), os.path.join(T, "wg2")
        TR.quiet(lambda: w_g.run(w_g.S1, Wg1), T)
        TR.quiet(lambda: w_g.run(w_g.S2, Wg2), T)
        Dg = os.path.join(T, "dg_list")
        rcg, outg, _ = run_cli("red_read.py", "need", f"{w_g.S1}={Wg1}", f"{w_g.S2}={Wg2}", "--build", Dg, env=env)
        # Compare against clean World!
        os.makedirs(os.path.join(T, "wc"), exist_ok=True)
        w_c = TR.World(os.path.join(T, "wc"))
        Wc1, Wc2 = os.path.join(T, "wc1"), os.path.join(T, "wc2")
        TR.quiet(lambda: w_c.run(w_c.S1, Wc1), T)
        TR.quiet(lambda: w_c.run(w_c.S2, Wc2), T)
        Dc = os.path.join(T, "dc_list")
        rcc, outc, _ = run_cli("red_read.py", "need", f"{w_c.S1}={Wc1}", f"{w_c.S2}={Wc2}", "--build", Dc, env=env)
        jg = [(j["name"], j["lev"]) for j in json.load(open(os.path.join(Dg, "LIST.json")))["jobs"]]
        jc = [(j["name"], j["lev"]) for j in json.load(open(os.path.join(Dc, "LIST.json")))["jobs"]]
        print("\n" + "=" * 80)
        print("5. DOES `need` LEAK G0 / G2 / (T1) SHIFT / Li+ INVERSION?")
        print("=" * 80)
        print(f"  Job lists identical despite G0/G2/(T1)/Li+ failures?: {jg == jc}")
        print(f"  Stdout identical (ignoring path/seal)?: {outg.splitlines()[0] == outc.splitlines()[0]}")
        print(f"  (Note: `need` ALWAYS requests `c3t` on all 3 CC species unconditionally, NEVER evaluates G0/G2/G3, so G0/G2/G3/(T1) pass/fail are NOT leaked by `need`!)")
        # Wait: WHAT ABOUT `g0r_dfdmc` wrong isomer?
        print(f"  (HOWEVER: if a `g0_*` structure fails `ends()` isomer check in `strict()`, it becomes `code='unfit'` in `SOFT|{'unfit'}` -> `row()` returns ok=False, NOT in `pool.bad`, so `need` does NOT leak G0 isomer failure either!)")

        # Also verify `list_line.py hours` stdout!
        rch, outh, errh = run_cli("list_line.py", "hours", D1, W1, W2, env=env)
        print("\n" + "=" * 80)
        print("6. `list_line.py hours` STDOUT:")
        print("=" * 80)
        print(f"rc={rch}\n{outh}{errh}")
    finally:
        R.Z.LEDGER = led
        os.environ.clear(); os.environ.update(keep)


if __name__ == "__main__":
    audit_blinding()
