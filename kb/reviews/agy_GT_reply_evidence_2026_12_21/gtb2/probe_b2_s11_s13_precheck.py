#!/usr/bin/env python3
"""GT-B2 Adversarial Probe 2: S11-S13 Precheck (899dd027ce9b9245) red-team."""
import hashlib, json, os, re, shutil, subprocess, tempfile

DOC_PRE = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md"
DOC_BLK = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
VS0 = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_ID = "gbthv1_20261218_091154"

pre_md = open(DOC_PRE, encoding="utf-8").read()
blk_md = open(DOC_BLK, encoding="utf-8").read()
PRE_BLOCK = re.search(r"^```bash\n(.*?)^```", pre_md, re.M | re.S).group(1)

# Check okrec exact parity across Precheck, §2, §4
m_pre_ok = re.search(r"okrec\(\) \{[^}]+\}", PRE_BLOCK)
s2_block = re.search(r"^## 2\..*?^```bash\n(.*?)^```", blk_md, re.M | re.S).group(1)
s4_block = re.search(r"^## 4\..*?^```bash\n(.*?)^```", blk_md, re.M | re.S).group(1)
m_s2_ok = re.search(r"okrec\(\) \{[^}]+\}", s2_block)
m_s4_ok = re.search(r"okrec\(\) \{[^}]+\}", s4_block)
m_pre_seen = re.search(r"seen\(\) \{[^\n]+\}", PRE_BLOCK)
m_s2_seen = re.search(r"seen\(\) \{[^\n]+\}", s2_block)
m_s4_seen = re.search(r"seen\(\) \{[^\n]+\}", s4_block)

parity = {
    "okrec_pre": m_pre_ok.group(0) if m_pre_ok else None,
    "okrec_s2": m_s2_ok.group(0) if m_s2_ok else None,
    "okrec_s4": m_s4_ok.group(0) if m_s4_ok else None,
    "okrec_all_identical": bool(m_pre_ok and m_s2_ok and m_s4_ok and m_pre_ok.group(0) == m_s2_ok.group(0) == m_s4_ok.group(0)),
    "seen_all_identical": bool(m_pre_seen and m_s2_seen and m_s4_seen and m_pre_seen.group(0) == m_s2_seen.group(0) == m_s4_seen.group(0)),
}

T = tempfile.mkdtemp(prefix="gt_b2_pre_", dir="/tmp/gt_probe_B2")
results = []

def snapshot(h):
    items = []
    for dp, dns, fns in os.walk(h):
        dns.sort()
        fns.sort()
        for n in dns + fns:
            p = os.path.join(dp, n)
            st = os.lstat(p)
            items.append((os.path.relpath(p, h), st.st_mode, st.st_size, int(st.st_mtime_ns)))
    return items

def chmod_rw(root):
    for dp, dns, fns in os.walk(root):
        try: os.chmod(dp, 0o700)
        except OSError: pass
        for n in dns + fns:
            p = os.path.join(dp, n)
            if not os.path.islink(p):
                try: os.chmod(p, 0o700 if os.path.isdir(p) else 0o600)
                except OSError: pass

try:
    fb = os.path.join(T, "fakebin")
    qb = os.path.join(T, "qbin")
    os.makedirs(fb); os.makedirs(qb)
    real_pgrep = shutil.which("pgrep")
    real_id = shutil.which("id")
    real_sleep = shutil.which("sleep")
    for q in ("pw.x", "neb.x", "mpirun", "mpiexec", "orterun", "prterun", "mpirun.openmpi", "mpiexec.hydra", "mpiexec.openmpi", "hydra_pmi_proxy"):
        shutil.copy2(real_sleep, os.path.join(qb, q))
        os.chmod(os.path.join(qb, q), 0o755)

    # Mock tools driven by FAKE_DIR files
    open(os.path.join(fb, "sleep"), "w").write("#!/usr/bin/env bash\nexit 0\n")
    open(os.path.join(fb, "pgrep"), "w").write(f"""#!/usr/bin/env bash
if [ -f "$FAKE_DIR/pgrep_rc" ]; then
  [ -f "$FAKE_DIR/pgrep_out" ] && cat "$FAKE_DIR/pgrep_out"
  exit "$(cat "$FAKE_DIR/pgrep_rc")"
fi
exec "{real_pgrep}" "$@"
""")
    open(os.path.join(fb, "id"), "w").write(f"""#!/usr/bin/env bash
if [ -f "$FAKE_DIR/id_out" ] && [ "${{1:-}}" = "-u" ]; then
  cat "$FAKE_DIR/id_out"
  exit "$(cat "$FAKE_DIR/id_rc" 2>/dev/null || echo 0)"
fi
exec "{real_id}" "$@"
""")
    open(os.path.join(fb, "tmux"), "w").write("""#!/usr/bin/env bash
if [ -f "$FAKE_DIR/tmux_err" ]; then
  cat "$FAKE_DIR/tmux_err" >&2
  exit "$(cat "$FAKE_DIR/tmux_rc" 2>/dev/null || echo 1)"
fi
echo "can't find session: ${3#=}" >&2
exit 1
""")
    open(os.path.join(fb, "nvidia-smi"), "w").write("""#!/usr/bin/env bash
c=$FAKE_DIR/smi.n
n=$(cat "$c" 2>/dev/null || echo 0); n=$((n+1)); echo "$n" > "$c"
if [ -f "$FAKE_DIR/smi_raw_$n" ]; then
  cat "$FAKE_DIR/smi_raw_$n"
  exit "$(cat "$FAKE_DIR/smi_rc_$n" 2>/dev/null || echo 0)"
fi
if [ -f "$FAKE_DIR/smi_raw" ]; then
  cat "$FAKE_DIR/smi_raw"
  exit "$(cat "$FAKE_DIR/smi_rc" 2>/dev/null || echo 0)"
fi
printf '3889, 13\\n'
exit 0
""")
    for f in ("sleep", "pgrep", "id", "tmux", "nvidia-smi"):
        os.chmod(os.path.join(fb, f), 0o755)

    def run_case(cid, desc, setup_fn, expect, spawn_proc=None):
        cdir = os.path.join(T, "c")
        if os.path.exists(cdir):
            chmod_rw(cdir)
            shutil.rmtree(cdir)
        h = os.path.join(cdir, "home")
        fdir = os.path.join(cdir, "fake")
        r = os.path.join(h, "work", "runs")
        os.makedirs(os.path.join(r, "li2s_s05_kgy_run1"))
        os.makedirs(os.path.join(r, VOID_ID, "out"))
        os.makedirs(fdir)
        open(os.path.join(r, "li2s_s05_kgy_run1", "PAUSED.txt"), "w").write("PHASE=J\npaused\n")
        open(os.path.join(r, "li2s_s05_kgy_run1", "state.txt"), "w").write("PHASE=PAUSED\n")
        vb = b'{"mock":"void"}\n'
        open(os.path.join(r, VOID_ID, "out", "v1_uma_energies.json"), "wb").write(vb)
        vsha = hashlib.sha256(vb).hexdigest()
        open(os.path.join(r, VOID_ID, "done.txt"), "w").write("RC=0 WALL_S=46\n")
        setup_fn(h, r, fdir)
        s0 = snapshot(h)
        blk = PRE_BLOCK.replace(f"VS={VS0};", f"VS={vsha};")
        proc = None
        try:
            if spawn_proc:
                proc = subprocess.Popen([os.path.join(qb, spawn_proc), "30"])
            env = {"HOME": h, "PATH": f"{fb}:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "FAKE_DIR": fdir}
            p = subprocess.run(["bash", "-c", blk], env=env, cwd=h, capture_output=True, text=True, timeout=10)
            s1 = snapshot(h)
            ro_ok = (s0 == s1)
            out = (p.stdout + p.stderr).strip()
            has_ok = "✅ 확인 끝" in out and "⛔" not in out and p.returncode == 0
            has_warn = "GPU ⚠" in out
            has_stop = "⛔ 걸림" in out and "✅ 확인 끝" not in out
            if has_stop:
                v = "STOP"
            elif has_ok and has_warn:
                v = "PASS_WARN"
            elif has_ok:
                v = "PASS_CLEAN"
            else:
                v = "OTHER"
            results.append({"id": cid, "desc": desc, "expect": expect, "verdict": v, "rc": p.returncode, "readonly_ok": ro_ok, "snippet": out[-260:]})
        finally:
            if proc:
                proc.terminate()
                proc.wait()
            chmod_rw(cdir)

    # tmux edge cases
    run_case("T01_tmux_perm_denied", "tmux rc=1 with error connecting (Permission denied) -> must STOP!", lambda h, r, f: (open(f+"/tmux_err","w").write("error connecting to /tmp/tmux-1000/default (Permission denied)\n"), open(f+"/tmux_rc","w").write("1")), "STOP")
    run_case("T02_tmux_eperm", "tmux rc=1 with error connecting (Operation not permitted) -> must STOP!", lambda h, r, f: (open(f+"/tmux_err","w").write("error connecting to /tmp/tmux-1000/default (Operation not permitted)\n"), open(f+"/tmux_rc","w").write("1")), "STOP")
    run_case("T03_tmux_enoent", "tmux rc=1 with error connecting (No such file or directory) -> PASS", lambda h, r, f: (open(f+"/tmux_err","w").write("error connecting to /tmp/tmux-1000/default (No such file or directory)\n"), open(f+"/tmux_rc","w").write("1")), "PASS_CLEAN")
    run_case("T04_tmux_econnrefused", "tmux rc=1 with error connecting (Connection refused) -> PASS", lambda h, r, f: (open(f+"/tmux_err","w").write("error connecting to /tmp/tmux-1000/default (Connection refused)\n"), open(f+"/tmux_rc","w").write("1")), "PASS_CLEAN")
    run_case("T05_tmux_empty_err_rc1", "tmux rc=1 with empty stderr -> must STOP!", lambda h, r, f: (open(f+"/tmux_err","w").write(""), open(f+"/tmux_rc","w").write("1")), "STOP")
    run_case("T06_tmux_cfs_rc2", "tmux rc=2 with can't find session -> must STOP!", lambda h, r, f: (open(f+"/tmux_err","w").write("can't find session: gbthv1\n"), open(f+"/tmux_rc","w").write("2")), "STOP")
    run_case("T07_tmux_rc127", "tmux missing rc=127 -> must STOP!", lambda h, r, f: (open(f+"/tmux_err","w").write(""), open(f+"/tmux_rc","w").write("127")), "STOP")

    # pgrep / id -u / launchers
    run_case("Q01_pgrep_rc2", "pgrep rc=2 -> STOP", lambda h, r, f: open(f+"/pgrep_rc","w").write("2"), "STOP")
    run_case("Q02_pgrep_rc127", "pgrep rc=127 -> STOP", lambda h, r, f: open(f+"/pgrep_rc","w").write("127"), "STOP")
    run_case("Q03_id_non_numeric", "id -u prints non-numeric 'root' with rc=0 -> STOP", lambda h, r, f: (open(f+"/id_out","w").write("root\n"), open(f+"/id_rc","w").write("0")), "STOP")
    run_case("Q04_id_empty", "id -u prints empty with rc=0 -> STOP", lambda h, r, f: (open(f+"/id_out","w").write(""), open(f+"/id_rc","w").write("0")), "STOP")
    for launcher in ("mpirun.openmpi", "mpiexec.hydra", "mpiexec.openmpi", "orterun", "prterun", "neb.x"):
        run_case(f"Q05_{launcher}", f"Launcher {launcher} running -> STOP", lambda h, r, f: None, "STOP", spawn_proc=launcher)
    run_case("Q06_hydra_pmi_proxy", "Out-of-scope launcher hydra_pmi_proxy (documented limitation)", lambda h, r, f: None, "PASS_CLEAN", spawn_proc="hydra_pmi_proxy")

    # GPU sample edge cases
    run_case("G01_gpu_0800_09", "Leading-zero decimal '0800, 09' (octal trap check!) -> PASS_CLEAN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"0800, 09\n"), "PASS_CLEAN")
    run_case("G02_gpu_000010_0100", "Leading-zero '000010, 0100' (6 digits, <=8000 & <=100) -> PASS_CLEAN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"000010, 0100\n"), "PASS_CLEAN")
    run_case("G03_gpu_no_nl", "No trailing newline '3889, 13' -> PASS_CLEAN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"3889, 13"), "PASS_CLEAN")
    run_case("G04_gpu_extra_blank_nl", "Extra blank line '3889, 13\\n\\n' -> PASS_WARN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"3889, 13\n\n"), "PASS_WARN")
    run_case("G05_gpu_cr_lf", "CRLF '3889, 13\\r\\n' -> PASS_WARN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"3889, 13\r\n"), "PASS_WARN")
    run_case("G06_gpu_nul_end", "Trailing NUL '3889, 13\\x00\\n' -> PASS_WARN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"3889, 13\x00\n"), "PASS_WARN")
    run_case("G07_gpu_hash_inject_rc1", "Output '3889, 13#0\\n' with rc=1 (hash spoofing attempt) -> PASS_WARN", lambda h, r, f: (open(f+"/smi_raw","wb").write(b"3889, 13#0\n"), open(f+"/smi_rc","w").write("1")), "PASS_WARN")
    run_case("G08_gpu_101", "Utilization 101% -> PASS_WARN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"3889, 101\n"), "PASS_WARN")
    run_case("G09_gpu_8001", "Memory 8001 MiB -> PASS_WARN", lambda h, r, f: open(f+"/smi_raw","wb").write(b"8001, 50\n"), "PASS_WARN")
    run_case("G10_gpu_lead_space", "Leading space ' 3889, 13\\n' -> PASS_WARN (stricter than runner)", lambda h, r, f: open(f+"/smi_raw","wb").write(b" 3889, 13\n"), "PASS_WARN")

    # S20 residual checks on precheck
    def m_paused_dir(h, r, f):
        p = os.path.join(r, "li2s_s05_kgy_run1", "PAUSED.txt")
        os.remove(p); os.makedirs(p)
    run_case("S20_01_paused_is_dir", "S20: PAUSED.txt is a DIRECTORY (reg() has no -f!)", m_paused_dir, "STOP")

    def m_paused_000(h, r, f):
        os.chmod(os.path.join(r, "li2s_s05_kgy_run1", "PAUSED.txt"), 0o000)
    run_case("S20_02_paused_000", "S20: PAUSED.txt chmod 000 (reg() checks -s only, not -r!)", m_paused_000, "STOP")

    def m_state_symlink(h, r, f):
        p = os.path.join(r, "li2s_s05_kgy_run1", "state.txt")
        dst = os.path.join(h, "ext_state.txt")
        shutil.move(p, dst); os.symlink(dst, p)
    run_case("S20_03_state_symlink", "S20: state.txt is a SYMLINK (no ! -L check!)", m_state_symlink, "STOP")

    # S20 set +H caller shell mutation check
    p_hist = subprocess.run(["bash", "-c", "set -H; before=$-; " + PRE_BLOCK.splitlines()[0] + "; after=$-; echo \"$before -> $after\""], capture_output=True, text=True)
    hist_mut = p_hist.stdout.strip()

    out_path = "/tmp/gt_probe_B2/probe_precheck_results.json"
    summary = {"parity": parity, "set_plus_H_mutation": hist_mut, "cases": results}
    open(out_path, "w", encoding="utf-8").write(json.dumps(summary, indent=2, ensure_ascii=False))
    print("PARITY:", json.dumps(parity, ensure_ascii=False))
    print("set +H caller mutation:", hist_mut)
    for row in results:
        flag = "  <=== MISMATCH / FINDING!" if row["verdict"] != row["expect"] or not row["readonly_ok"] else ""
        print(f"{row['id']:26s} exp={row['expect']:10s} got={row['verdict']:10s} ro={row['readonly_ok']}{flag}")
finally:
    chmod_rw(T)
    shutil.rmtree(T, ignore_errors=True)
