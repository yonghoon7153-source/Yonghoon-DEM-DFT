#!/usr/bin/env python3
"""Probe 06: Extra bypass checks (1-octet blockquote/list refdefs, single-line account/host/IPv6 bypasses)
AND full END-TO-END Stage-2 bash block (7564d9a086718064) push-to-origin reproduction of top P1 bypasses!
Uses ONLY RFC test addresses (192.0.2.x, 2001:db8::/32, example.invalid).
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile

DOC = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"
REPO = "/tmp/gt_review_bd8e7d0cf"
RD_PATH = "/tmp/gt_clean_run/gta/rd_bd8e7d0cf.py"
OUT_JSON = "/tmp/gt_clean_run/gta/probe_06_e2e_bypasses.json"

def extract_block():
    txt = open(DOC, encoding="utf-8").read()
    m = re.search(r"```bash\n(.*?)\n```", txt, re.S)
    assert m
    return m.group(1)

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def run_rd_check(txt, user="alice", host="login01.example.invalid"):
    with tempfile.TemporaryDirectory(dir="/tmp/gt_clean_run/gta") as d:
        g = os.path.join(d, "g")
        os.mkdir(g)
        open(os.path.join(g, "03_gb_relax.err"), "wb").write(txt.encode("utf-8", "surrogateescape"))
        home = f"/home/{user}"
        env = dict(os.environ, HOME=home)
        p = subprocess.run(
            [sys.executable, "-I", RD_PATH, "check", "gbrlx111_510111", g, user, home, host],
            capture_output=True, text=True, env=env,
        )
        return p.returncode, p.stdout.strip()

def run_e2e_push_with_payload(block, case_name, err_payload, user="alice", host="login01.example.invalid"):
    inp_dir = f"{REPO}/db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45"
    rt = "de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53"
    with tempfile.TemporaryDirectory(dir="/tmp/gt_clean_run/gta") as root:
        H = os.path.join(root, "home")
        BIN = os.path.join(root, "bin")
        ORIGIN = os.path.join(root, "origin.git")
        MAIN = os.path.join(H, "work", "Yonghoon-DEM-DFT")
        N, J = "gbrlx111", "510888"
        JD = os.path.join(H, "work", "ibb_jobs", f"{N}_{J}")
        os.makedirs(BIN)
        os.makedirs(os.path.join(JD, "pseudo_local"))

        for cmd, body in [
            ("squeue", "#!/usr/bin/env bash\nexit 0\n"),
            ("sacct", "#!/usr/bin/env bash\necho 'JobID|JobName|State|ExitCode|Elapsed|Start|End'\necho '510888|gbrlx111|COMPLETED|0:0|00:01:00|2026-12-21T06:00:00|2026-12-21T06:01:00'\n"),
            ("hostname", f"#!/usr/bin/env bash\necho '{host}'\n"),
            ("getent", f"#!/usr/bin/env bash\necho '{user}:x:1000:1000:::{H}:/bin/bash'\n"),
        ]:
            p = os.path.join(BIN, cmd)
            open(p, "w").write(body)
            os.chmod(p, 0o755)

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

        upfs = ["cl_pbe_v1.4.uspp.F.UPF", "li_pbe_v1.4.uspp.F.UPF", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "s_pbe_v1.4.uspp.F.UPF"]
        pp_lines = []
        for u in sorted(upfs):
            b = f"fake upf {u}\n".encode()
            open(os.path.join(JD, "pseudo_local", u), "wb").write(b)
            pp_lines.append(f"{sha_bytes(b)}  {u}\n")
        pp_txt = "".join(pp_lines).encode()
        open(os.path.join(JD, "PSEUDO_SHA256"), "wb").write(pp_txt)
        hpp = sha_bytes(pp_txt)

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
        open(os.path.join(JD, "03_gb_relax.err"), "wb").write(err_payload.encode("utf-8", "surrogateescape"))
        hi1 = sha_bytes(open(os.path.join(JD, "03_gb_relax.in"), "rb").read())
        ho1 = sha_bytes(out1)
        open(os.path.join(JD, "03_gb_relax.receipt"), "w").write(
            f"STEP=03_gb_relax\nRC=0\nIN_SHA256={hi1}\nPP_SHA256={hpp}\nOUT_SHA256={ho1}\nRUNTIME_SHA256={rt}\n"
        )
        open(os.path.join(JD, "done.txt"), "w").write("RC=0 WALL_S=10\n")

        b_run = block.replace("N=FILL_JOB_NAME; J=FILL_JOBID", f"N={N}; J={J}")
        sp = os.path.join(root, "run.sh")
        open(sp, "w", encoding="utf-8").write(b_run + "\n")
        env = {"PATH": f"{BIN}:/tmp/venv_agy_theta/bin:/usr/bin:/bin", "HOME": H, "USER": user, "LC_ALL": "C.UTF-8"}
        p = subprocess.run(["bash", sp], env=env, capture_output=True, text=True, cwd=root)

        # Verify pushed blob in bare origin!
        pushed_blob = None
        if p.returncode == 0:
            q = subprocess.run(
                ["git", "--git-dir", ORIGIN, "show", f"claude/evac-2026-12-16:db/raw/dem_req03_gb_relax_stage2_2026_12_15/{N}_{J}/03_gb_relax.err"],
                capture_output=True, text=False,
            )
            if q.returncode == 0:
                pushed_blob = q.stdout.decode("utf-8", "surrogateescape")

        return {
            "case": case_name,
            "rc": p.returncode,
            "pushed_to_origin": pushed_blob == err_payload,
            "payload_repr": repr(err_payload),
            "stdout_last": p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "",
        }

def main():
    block = extract_block()

    extra_unit = [
        ("X1_bq_1oct_refdef_ipv4", "> [192.]: https://example.invalid\n\n[192.]0.2.8\n"),
        ("X2_list_1oct_refdef_ipv4", "- [192.]: https://example.invalid\n\n[192.]0.2.8\n"),
        ("X3_bq_refdef_user", "> [ali]: https://example.invalid\n\n[ali]ce\n"),
        ("X4_list_refdef_user", "- [ali]: https://example.invalid\n\n[ali]ce\n"),
        ("X5_bq_refdef_host", "> [log]: https://example.invalid\n\n[log]in01\n"),
        ("X6_bq_refdef_ipv6_1col", "> [2001:]: https://example.invalid\n\n[2001:]db8:0:0:0:0:0:7\n"),
        ("X7_ent_named_zwnj", "192.0.&zwnj;2.8\n"),
        ("X8_ent_named_zwj", "192.0.&zwj;2.8\n"),
        ("X9_ent_feff_bom", "192.0.&#xfeff;2.8\n"),
        ("X10_ent_wj_2060", "192.0.&#x2060;2.8\n"),
        ("X11_ent_vs16_fe0f", "192.0.&#xfe0f;2.8\n"),
        ("X12_ent_vs_e0100", "192.0.&#xe0100;2.8\n"),
    ]
    unit_res = []
    for name, txt in extra_unit:
        rc, out = run_rd_check(txt)
        unit_res.append({"name": name, "rc": rc, "passed_check": rc == 0, "stdout": out, "payload_repr": repr(txt)})
        print(f"  [UNIT rc={rc}] {name:28s} payload={txt!r}")

    # Full E2E push-to-origin reproduction of each distinct P1 bypass family!
    e2e_cases = [
        ("E2E_P1_entity_zwsp_ipv4", "peer 192.0.&#x200b;2.8\n", "alice"),
        ("E2E_P1_entity_zwsp_ipv6_user_host", "host log&#x200b;in01 user ali&#x200b;ce addr 2001:db8:&#x200b;:7\n", "alice"),
        ("E2E_P1_cf_ufff9_ipv4_user", "peer 192.0.\ufff92.8 user ali\u0600ce\n", "alice"),
        ("E2E_P1_bt_backslash_ipv4", "111``192\\.0.2.8```999\n", "alice"),
        ("E2E_P1_tilde_backslash_ipv4", "111~~~192\\.0.2.8~~~~999\n", "alice"),
        ("E2E_P1_ml_commonmark_tag_ipv4_user", '192.<b\nclass="x">0.2.8 ok</b>\nal<b\nclass="x">ice ok</b>\n', "alice"),
        ("E2E_P1_html5_gt_emptyattr", '192.<b title="a>b" x=>0.2.8\n', "alice"),
        ("E2E_P1_html5_bogus_comment", "192.</1<1>0.2.8\n", "alice"),
        ("E2E_P1_cm_ml_refdef_shortcut", "[192.0.\n]: https://example.invalid\n\n[192.0.]2.8\n", "alice"),
        ("E2E_P1_cm_bq_1oct_refdef", "> [192.]: https://example.invalid\n\n[192.]0.2.8\n", "alice"),
        ("E2E_P1_noscript_link_numuser", "<div>111</div><div>user12<link><noscript>34</noscript></div>\n", "user1234"),
    ]
    e2e_res = []
    print("\n=== FULL E2E PUSH-TO-ORIGIN REPROS ===")
    for name, payload, user in e2e_cases:
        r = run_e2e_push_with_payload(block, name, payload, user=user)
        e2e_res.append(r)
        print(f"  [E2E rc={r['rc']} pushed={r['pushed_to_origin']}] {name:36s} | {r['stdout_last'][:70]}")

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"extra_unit": unit_res, "e2e_bypasses": e2e_res}, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
