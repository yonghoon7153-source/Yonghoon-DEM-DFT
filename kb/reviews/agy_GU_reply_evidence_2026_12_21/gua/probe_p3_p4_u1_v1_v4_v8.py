#!/usr/bin/env python3
"""GU-A Stage-2 Probe P3 (U1) & P4 (V1, V4, V8)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, "/tmp/gu_probe_A")
import _gu_harness as H

OUT_JSON = "/tmp/gu_probe_A/probe_p3_p4_u1_v1_v4_v8.json"
DST_111 = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_510111"

def main():
    coll, push, rd_py = H.extract_blocks()
    results = {"P3_U1": {}, "P4_V1": {}, "P4_V4": {}, "P4_V8": {}}

    # =========================================================================
    # P3 · U1 One-to-One Receipt List
    # =========================================================================
    # U1a: find fails mid-way after printing 1 receipt (exit 1)
    with tempfile.TemporaryDirectory(prefix="gup3_findfail_") as td:
        sb = H.make_sandbox(td)
        real_find = shutil.which("find")
        wrap = os.path.join(sb["fbin"], "find")
        open(wrap, "w").write(
            f'#!/usr/bin/env bash\n'
            f'if [[ "$*" == *"*.receipt"* && "$*" == *"%f\\0"* ]]; then\n'
            f'  printf "01_rigid_d08p00.receipt\\0"\n'
            f'  exit 1\n'
            f'fi\n'
            f'exec "{real_find}" "$@"\n'
        )
        os.chmod(wrap, 0o755)
        rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
        results["P3_U1"]["find_partial_rc1"] = {"rc": rc, "out_tail": out.splitlines()[-3:]}

    # U1b: broken find prints 1 of 2 receipts and exits 0 -> rd.py one must catch!
    with tempfile.TemporaryDirectory(prefix="gup3_findpart0_") as td:
        sb = H.make_sandbox(td)
        real_find = shutil.which("find")
        wrap = os.path.join(sb["fbin"], "find")
        open(wrap, "w").write(
            f'#!/usr/bin/env bash\n'
            f'if [[ "$*" == *"*.receipt"* && "$*" == *"%f\\0"* ]]; then\n'
            f'  printf "01_rigid_d08p00.receipt\\0"\n'
            f'  exit 0\n'
            f'fi\n'
            f'exec "{real_find}" "$@"\n'
        )
        os.chmod(wrap, 0o755)
        rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
        results["P3_U1"]["find_partial_rc0_caught_by_one"] = {"rc": rc, "out_tail": out.splitlines()[-3:]}

    # U1c: find outputs without trailing NUL (exits 0) -> rd.py one must catch!
    with tempfile.TemporaryDirectory(prefix="gup3_nonul_") as td:
        sb = H.make_sandbox(td)
        real_find = shutil.which("find")
        wrap = os.path.join(sb["fbin"], "find")
        open(wrap, "w").write(
            f'#!/usr/bin/env bash\n'
            f'if [[ "$*" == *"*.receipt"* && "$*" == *"%f\\0"* ]]; then\n'
            f'  printf "01_rigid_d08p00.receipt"\n'
            f'  exit 0\n'
            f'fi\n'
            f'exec "{real_find}" "$@"\n'
        )
        os.chmod(wrap, 0o755)
        rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
        results["P3_U1"]["find_missing_nul_caught_by_one"] = {"rc": rc, "out_tail": out.splitlines()[-3:]}

    # U1d: extra receipt with missing .out / .in; weird receipt filename with space; symlink receipt in JD; subdir named x.receipt in JD; 0 receipts (early crash)
    for name, mod in [
        ("missing_out", lambda jd: os.remove(os.path.join(jd, "02_rigid_d10p00.out"))),
        ("weird_space_receipt", lambda jd: open(os.path.join(jd, "bad name.receipt"), "w").write("STEP=bad name\n")),
        ("dot_receipt", lambda jd: (open(os.path.join(jd, ".in"), "w").write("a\n"), open(os.path.join(jd, ".out"), "w").write("b\n"),
                                    open(os.path.join(jd, ".receipt"), "w").write("x\n"))),
        ("symlink_receipt_in_jd", lambda jd: os.symlink("01_rigid_d08p00.receipt", os.path.join(jd, "03_gb_relax.receipt"))),
        ("subdir_named_receipt", lambda jd: os.makedirs(os.path.join(jd, "03_gb_relax.receipt"))),
    ]:
        with tempfile.TemporaryDirectory(prefix=f"gup3_{name}_") as td:
            sb = H.make_sandbox(td)
            mod(sb["jd"])
            rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
            results["P3_U1"][name] = {"rc": rc, "out_tail": out.splitlines()[-3:]}

    # U1e: direct unit test of rd.py one mismatch between S, G, rl, bound
    with tempfile.TemporaryDirectory(prefix="gup3_unit_") as td:
        rd_p = os.path.join(td, "rd.py")
        open(rd_p, "w").write(rd_py)
        s, g = os.path.join(td, "s"), os.path.join(td, "g")
        os.makedirs(s); os.makedirs(g)
        open(os.path.join(s, "a.receipt"), "w").write("x")
        open(os.path.join(s, "b.receipt"), "w").write("x")
        open(os.path.join(g, "a.receipt"), "w").write("x")
        # G missing b.receipt
        rl = os.path.join(td, "rl"); open(rl, "wb").write(b"a.receipt\0b.receipt\0")
        bf = os.path.join(td, "bound"); open(bf, "w").write("a.receipt a.out " + "0"*64 + "\nb.receipt b.out " + "0"*64 + "\n")
        p1 = subprocess.run(["python3", "-I", rd_p, "one", s, g, rl, bf], capture_output=True, text=True)
        # G has symlink for b.receipt
        os.symlink(os.path.join(s, "b.receipt"), os.path.join(g, "b.receipt"))
        p2 = subprocess.run(["python3", "-I", rd_p, "one", s, g, rl, bf], capture_output=True, text=True)
        # Duplicate in rl & bound
        os.unlink(os.path.join(g, "b.receipt")); open(os.path.join(g, "b.receipt"), "w").write("x")
        open(rl, "wb").write(b"a.receipt\0a.receipt\0b.receipt\0")
        open(bf, "w").write("a.receipt a.out " + "0"*64 + "\na.receipt a.out " + "0"*64 + "\nb.receipt b.out " + "0"*64 + "\n")
        p3 = subprocess.run(["python3", "-I", rd_p, "one", s, g, rl, bf], capture_output=True, text=True)
        results["P3_U1"]["rd_one_unit"] = {
            "g_missing_rc": p1.returncode,
            "g_symlink_rc": p2.returncode,
            "dup_in_rl_bound_rc": p3.returncode,
        }

    # =========================================================================
    # P4 · V1 Proof (only changed outputs; 0 changed -> no proof file; accepted by gb_relax_parent_proofs.py)
    # =========================================================================
    sys.path.insert(0, os.path.join(H.REPO, "tools/wad"))
    import gb_relax_parent_proofs as pp_mod
    import gb_rigid_separation as g_mod

    for case_name, home_in_out, rc_val, postcheck_last in [
        ("v1_mixed_one_changed_one_unchanged", {"01_rigid_d08p00"}, 4, True),
        ("v1_zero_changed_early_crash", set(), 4, True),
        ("v1_zero_receipts_immediate_crash", set(), 4, False),
    ]:
        with tempfile.TemporaryDirectory(prefix=f"gup4_{case_name}_") as td:
            steps = () if case_name == "v1_zero_receipts_immediate_crash" else ("01_rigid_d08p00", "02_rigid_d10p00")
            sb = H.make_sandbox(td, home_in_out=home_in_out, steps=steps, rc=rc_val, postcheck_last=postcheck_last,
                                stopped_line="STOP 01_rigid_d08p00 rc=4 (early crash)")
            rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), sb["env"])
            d = H.parse_digest(out_c)
            rc_p = None
            has_proof = None
            proof_lines = []
            reader_res = None
            if rc_c == 0 and d:
                rc_p, out_p, err_p = H.run_bash(H.patch_push(push, d=d), sb["env"])
                if rc_p == 0:
                    # Export pushed folder to temp dir and verify with gb_relax_parent_proofs.check_redaction_folder
                    exp_dir = os.path.join(td, "exported", "gbrlx111_510111")
                    os.makedirs(exp_dir)
                    ls = subprocess.check_output(
                        [sb["git"], "-C", sb["origin"], "ls-tree", "-r", "--name-only", f"refs/heads/{H.BR}:{DST_111}"],
                        text=True,
                    ).splitlines()
                    for fn in ls:
                        blob = subprocess.check_output([sb["git"], "-C", sb["origin"], "show", f"refs/heads/{H.BR}:{DST_111}/{fn}"])
                        open(os.path.join(exp_dir, fn), "wb").write(blob)
                    has_proof = os.path.exists(os.path.join(exp_dir, "redaction_proof.txt"))
                    if has_proof:
                        proof_lines = open(os.path.join(exp_dir, "redaction_proof.txt")).read().splitlines()
                    reader_res = pp_mod.check_redaction_folder(g_mod, exp_dir)
            results["P4_V1"][case_name] = {
                "coll_rc": rc_c, "push_rc": rc_p, "has_proof_file": has_proof,
                "proof_lines": proof_lines, "reader_check_redaction_folder": reader_res,
            }

    # =========================================================================
    # P4 · V4 Shell Options (BOTH collection v2 AND push block)
    # =========================================================================
    v4_preludes = [
        ("readonly_GLOBIGNORE_nonempty", "readonly GLOBIGNORE=foo"),
        ("readonly_GLOBIGNORE_empty", "readonly GLOBIGNORE="),
        ("writable_GLOBIGNORE", "GLOBIGNORE='*'"),
        ("set_e", "set -e"),
        ("set_u", "set -u"),
        ("set_o_pipefail", "set -o pipefail"),
        ("set_euo_pipefail", "set -euo pipefail"),
        ("set_C_noclobber", "set -C"),
        ("shopt_all_dangerous", "shopt -s nocasematch nullglob failglob nocaseglob extglob dotglob"),
        ("IFS_colon", "IFS=:"),
        ("set_f_noglob", "set -f"),
        ("combined_euo_shopt_IFS", "set -euo pipefail -f; shopt -s nocasematch nullglob failglob nocaseglob extglob dotglob; IFS=:"),
    ]
    for pname, prelude in v4_preludes:
        with tempfile.TemporaryDirectory(prefix=f"gup4_v4_{pname}_") as td:
            sb = H.make_sandbox(td)
            rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll), sb["env"], prelude=prelude)
            d = H.parse_digest(out_c)
            # For push block test, always test push block on a cleanly collected sandbox!
        with tempfile.TemporaryDirectory(prefix=f"gup4_v4p_{pname}_") as td2:
            sb2 = H.make_sandbox(td2)
            rc_pre, out_pre, _ = H.run_bash(H.patch_coll(coll), sb2["env"])
            assert rc_pre == 0
            d2 = H.parse_digest(out_pre)
            rc_p, out_p, err_p = H.run_bash(H.patch_push(push, d=d2), sb2["env"], prelude=prelude)
            results["P4_V4"][pname] = {
                "coll_rc": rc_c, "coll_err": err_c.strip()[:200], "coll_tail": out_c.splitlines()[-2:],
                "push_rc": rc_p, "push_err": err_p.strip()[:200], "push_tail": out_p.splitlines()[-2:],
            }

    # Special V4 bug test: shopt -s nocasematch + uppercase N=GBRLX111 (L443 runs BEFORE shopt -u nocasematch on L444!)
    with tempfile.TemporaryDirectory(prefix="gup4_v4_nocasematch_N_") as td:
        sb = H.make_sandbox(td, job_name="GBRLX111")
        rc_c, out_c, err_c = H.run_bash(H.patch_coll(coll, n="GBRLX111"), sb["env"], prelude="shopt -s nocasematch")
        d = H.parse_digest(out_c)
        rc_p, out_p, err_p = (None, "", "")
        if rc_c == 0 and d:
            rc_p, out_p, err_p = H.run_bash(H.patch_push(push, n="GBRLX111", d=d), sb["env"], prelude="shopt -s nocasematch")
        results["P4_V4"]["nocasematch_uppercase_N_L443"] = {
            "coll_rc": rc_c, "coll_created_uppercase_ref": rc_c == 0,
            "push_rc": rc_p, "push_tail": out_p.splitlines()[-2:] if out_p else [],
        }

    # =========================================================================
    # P4 · V8 Proof Dups / Stem / NAMEOK
    # =========================================================================
    with tempfile.TemporaryDirectory(prefix="gup4_v8_") as td:
        rd_p = os.path.join(td, "rd.py")
        open(rd_p, "w").write(rd_py)
        g = os.path.join(td, "g")
        os.makedirs(g)
        open(os.path.join(g, "01_a.out"), "wb").write(b"redacted\n")
        open(os.path.join(g, "02_b.out"), "wb").write(b"redacted2\n")
        raw1 = "1" * 64
        red1 = H.sha256_file(os.path.join(g, "01_a.out"))
        red2 = H.sha256_file(os.path.join(g, "02_b.out"))

        def test_proof(bound_txt, proof_txt=None):
            bf = os.path.join(td, "bound")
            open(bf, "w").write(bound_txt)
            pf = os.path.join(g, "redaction_proof.txt")
            if os.path.lexists(pf):
                os.unlink(pf)
            if proof_txt is not None:
                open(pf, "w").write(proof_txt)
            p = subprocess.run(["python3", "-I", rd_p, "proof", g, bf, "510111", "gbrlx111"], capture_output=True, text=True)
            return p.returncode, p.stdout.strip()

        results["P4_V8"]["proof_dup_receipt"] = test_proof(
            f"01_a.receipt 01_a.out {raw1}\n01_a.receipt 01_a.out {raw1}\n",
            f"SCHEMA=gb_relax redaction-proof v1\nJOB=510111 gbrlx111\nBOUND 01_a.receipt OUT_SHA256 01_a.out raw={raw1} red={red1}\nBOUND 01_a.receipt OUT_SHA256 01_a.out raw={raw1} red={red1}\n",
        )
        results["P4_V8"]["proof_stem_mismatch"] = test_proof(
            f"01_a.receipt 02_b.out {raw1}\n",
            f"SCHEMA=gb_relax redaction-proof v1\nJOB=510111 gbrlx111\nBOUND 01_a.receipt OUT_SHA256 02_b.out raw={raw1} red={red2}\n",
        )
        results["P4_V8"]["proof_leading_dash"] = test_proof(
            f"-01.receipt -01.out {raw1}\n",
        )
        results["P4_V8"]["proof_leading_dot"] = test_proof(
            f".01.receipt .01.out {raw1}\n",
        )
        results["P4_V8"]["proof_spurious_file_when_0_changed"] = test_proof(
            f"01_a.receipt 01_a.out {red1}\n",
            "SCHEMA=gb_relax redaction-proof v1\nJOB=510111 gbrlx111\n",
        )

    # NAMEOK end-to-end via collection v2 for leading '-', '.hidden', '.env', '.git'
    for bad_fn in ["-note.txt", ".hidden", ".env", ".git", "notes(1).log"]:
        with tempfile.TemporaryDirectory(prefix="gup4_v8nm_") as td:
            sb = H.make_sandbox(td, extra_files={bad_fn: "plain\n"})
            rc, out, err = H.run_bash(H.patch_coll(coll), sb["env"])
            results["P4_V8"][f"NAMEOK_{bad_fn}"] = {"rc": rc, "out_tail": out.splitlines()[-3:]}

    open(OUT_JSON, "w", encoding="utf-8").write(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print("WROTE", OUT_JSON)
    for sec, d in results.items():
        print(f"=== {sec} ===")
        for k, v in d.items():
            print(f"  {k}: {v}")

if __name__ == "__main__":
    main()
