#!/usr/bin/env python3
"""GT-B2 Adversarial Probe 1: S10 (§2 ①, §4 ①, Precheck 899dd027) unreadable != absent, file types, symlinks, globs, caller shell."""
import hashlib, json, os, re, shutil, stat, subprocess, tempfile

DOC_BLOCKS = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
DOC_PRE = "/tmp/gt_review_bd8e7d0cf/kb/projects/dem_req03_theta_v1_kgy_precheck_2026_12_18.md"
VOID_ID = "gbthv1_20261218_091154"
VOID_SHA_ORIG = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"

def extract_sec(md_path, sec_prefix):
    txt = open(md_path, encoding="utf-8").read()
    m = re.search(rf"^## {re.escape(sec_prefix)}.*?^```bash\n(.*?)^```", txt, re.M | re.S)
    assert m, f"section {sec_prefix} not found"
    return m.group(1)

def extract_first_bash(md_path):
    txt = open(md_path, encoding="utf-8").read()
    m = re.search(r"^```bash\n(.*?)^```", txt, re.M | re.S)
    assert m
    return m.group(1)

SEC2_FULL = extract_sec(DOC_BLOCKS, "2.")
SEC4_FULL = extract_sec(DOC_BLOCKS, "4.")
PRE_FULL = extract_first_bash(DOC_PRE)

# Extract §2 ① ONLY (stop right after "✓ 사본 없음") so we isolate ① cleanly without needing git/worktree
def make_sec2_step1(void_sha):
    b = SEC2_FULL.replace(VOID_SHA_ORIG, void_sha)
    idx = b.index('&& echo "== ②')
    head = b[:idx] + ') || { echo "SEC2_STEP1_STOP"; exit 1; }\necho "SEC2_STEP1_PASS"\n'
    return head

# Extract §4 ① history-check prefix up to "ID=${JD##*/gbthv1_}" + STOPPED/copy check
def make_sec4_step1_prefix(void_sha):
    b = SEC4_FULL.replace(VOID_SHA_ORIG, void_sha)
    idx = b.index('&& { ! tmux has-session')
    head = b[:idx] + '&& echo "SEC4_HIST_PASS ID=$ID JD=$JD" ) || { echo "SEC4_HIST_STOP"; exit 1; }; }\n'
    return head

def make_precheck(void_sha):
    assert PRE_FULL.count(f"VS={VOID_SHA_ORIG};") == 1
    return PRE_FULL.replace(f"VS={VOID_SHA_ORIG};", f"VS={void_sha};")

def chmod_tree_rw(root):
    for dp, dns, fns in os.walk(root):
        try:
            os.chmod(dp, 0o700)
        except OSError:
            pass
        for n in dns + fns:
            p = os.path.join(dp, n)
            if not os.path.islink(p):
                try:
                    os.chmod(p, 0o700 if os.path.isdir(p) else 0o600)
                except OSError:
                    pass

def make_fakebin(base):
    fb = os.path.join(base, "fakebin")
    os.makedirs(fb, exist_ok=True)
    # tmux mock: no session
    tmux = os.path.join(fb, "tmux")
    open(tmux, "w").write("#!/usr/bin/env bash\necho \"can't find session: ${3#=}\" >&2\nexit 1\n")
    # nvidia-smi mock: healthy
    smi = os.path.join(fb, "nvidia-smi")
    open(smi, "w").write("#!/usr/bin/env bash\necho '3889, 13'\n")
    # sleep mock: instant
    slp = os.path.join(fb, "sleep")
    open(slp, "w").write("#!/usr/bin/env bash\nexit 0\n")
    for p in (tmux, smi, slp):
        os.chmod(p, 0o755)
    return fb

def setup_home(base, include_new_seal=False):
    h = os.path.join(base, "home")
    if os.path.exists(h):
        chmod_tree_rw(h)
        shutil.rmtree(h)
    r = os.path.join(h, "work", "runs")
    os.makedirs(os.path.join(r, "li2s_s05_kgy_run1"), exist_ok=True)
    os.makedirs(os.path.join(r, VOID_ID, "out"), exist_ok=True)
    open(os.path.join(r, "li2s_s05_kgy_run1", "PAUSED.txt"), "w").write("PHASE=J\npaused\n")
    open(os.path.join(r, "li2s_s05_kgy_run1", "state.txt"), "w").write("PHASE=PAUSED\n")
    void_bytes = b'{"mock": "void_seal"}\n'
    open(os.path.join(r, VOID_ID, "out", "v1_uma_energies.json"), "wb").write(void_bytes)
    vsha = hashlib.sha256(void_bytes).hexdigest()
    open(os.path.join(r, VOID_ID, "out", "v1_uma_energies.json.sha256"), "w").write(f"{vsha}  v1_uma_energies.json\n")
    open(os.path.join(r, VOID_ID, "done.txt"), "w").write("RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    if include_new_seal:
        nd = os.path.join(r, "gbthv1_20261221_063048", "out")
        os.makedirs(nd, exist_ok=True)
        new_bytes = b'{"mock": "new_seal"}\n'
        open(os.path.join(nd, "v1_uma_energies.json"), "wb").write(new_bytes)
        nsha = hashlib.sha256(new_bytes).hexdigest()
        open(os.path.join(nd, "v1_uma_energies.json.sha256"), "w").write(f"{nsha}  v1_uma_energies.json\n")
        open(os.path.join(r, "gbthv1_20261221_063048", "done.txt"), "w").write("RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    return h, r, vsha

def run_script(script, h, fb, prefix="", timeout=4):
    full = (prefix + "\n" + script) if prefix else script
    env = {"HOME": h, "PATH": f"{fb}:/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8"}
    try:
        p = subprocess.run(["bash", "-c", full], env=env, cwd=h, capture_output=True, text=True, timeout=timeout)
        return {"rc": p.returncode, "out": (p.stdout + p.stderr).strip(), "timeout": False}
    except subprocess.TimeoutExpired as e:
        out = ((e.stdout or b"") + (e.stderr or b"")).decode("utf-8", "replace")
        return {"rc": -999, "out": out.strip(), "timeout": True}

def verdict(kind, res):
    if res["timeout"]:
        return "HANG_TIMEOUT"
    out = res["out"]
    if kind == "sec2":
        return "PASS" if ("SEC2_STEP1_PASS" in out and res["rc"] == 0) else "STOP"
    if kind == "sec4":
        return "PASS" if ("SEC4_HIST_PASS" in out and res["rc"] == 0) else "STOP"
    if kind == "pre":
        return "PASS" if ("✅ 확인 끝" in out and "⛔" not in out and res["rc"] == 0) else "STOP"

T = tempfile.mkdtemp(prefix="gt_b2_s10_", dir="/tmp/gt_probe_B2")
results = []

try:
    fb = make_fakebin(T)
    # First confirm POSIX DAC is truly enforced (non-root uid=1000)
    dp = os.path.join(T, "dac_test")
    os.makedirs(dp)
    os.chmod(dp, 0o000)
    dac_enforced = not os.access(dp, os.R_OK)
    os.chmod(dp, 0o700)

    def add_case(cid, desc, mut_fn, expect, prefix="", only=None):
        row = {"id": cid, "desc": desc, "expect": expect, "results": {}}
        for kind in (only or ("sec2", "sec4", "pre")):
            h, r, vsha = setup_home(T, include_new_seal=(kind == "sec4"))
            try:
                mut_fn(h, r)
                scr = make_sec2_step1(vsha) if kind == "sec2" else (make_sec4_step1_prefix(vsha) if kind == "sec4" else make_precheck(vsha))
                res = run_script(scr, h, fb, prefix=prefix)
                v = verdict(kind, res)
                row["results"][kind] = {"verdict": v, "rc": res["rc"], "timeout": res["timeout"], "snippet": res["out"][-240:]}
            finally:
                chmod_tree_rw(h)
        results.append(row)

    # 1. Legitimate gate-stop history WITHOUT out/ directory
    def m_legit_gate_stop(h, r):
        d = os.path.join(r, "gbthv1_20261218_090700")
        os.makedirs(d)
        open(os.path.join(d, "STOPPED.txt"), "w").write("STOP: GPU threshold\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5 START=2026-12-18T09:07:00+0900 END=2026-12-18T09:07:05+0900 PREFLIGHT_RC=- DRIVER_RC=-\n")
        open(os.path.join(d, "chain.log"), "w").write("gate stop\n")
        open(os.path.join(d, "gates.txt"), "w").write("GPU fail\n")
        open(os.path.join(d, "run.pid"), "w").write("999999\n")
    add_case("L01_legit_gate_stop_no_out", "Legitimate gate-stop history (STOPPED.txt, done RC=2, NO out/ dir)", m_legit_gate_stop, "PASS")

    # 2. Legitimate mid-run gate-stop/OOM WITH out/ dir & readable progress.txt (no verdict=봉인 끝)
    def m_legit_oom_with_out(h, r):
        d = os.path.join(r, "gbthv1_20261218_090800")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=12 START=2026-12-18T09:08:00+0900 END=2026-12-18T09:08:12+0900 PREFLIGHT_RC=0 DRIVER_RC=2\n")
        open(os.path.join(d, "out", "progress.txt"), "w").write("step=3/15\nstatus=stopped\n")
    add_case("L02_legit_oom_with_out", "Legitimate mid-run OOM with out/ (700) & progress.txt without seal verdict, RC=2", m_legit_oom_with_out, "PASS")

    # 3-5. Unreadable/non-searchable $RUNS
    add_case("P01_runs_000", "$RUNS chmod 000", lambda h, r: os.chmod(r, 0o000), "STOP")
    add_case("P02_runs_400", "$RUNS chmod 400 (read-only, non-searchable)", lambda h, r: os.chmod(r, 0o400), "STOP")
    add_case("P03_runs_100", "$RUNS chmod 100 (execute-only, non-readable)", lambda h, r: os.chmod(r, 0o100), "STOP")
    add_case("P04_work_400", "$HOME/work chmod 400 (parent of $RUNS non-searchable)", lambda h, r: os.chmod(os.path.join(h, "work"), 0o400), "STOP")

    # 6-11. Unreadable/non-searchable gbthv1_*, out, done.txt, progress.txt, seal, sidecar
    def mk_hidden_seal(r, name="gbthv1_20261220_120000"):
        d = os.path.join(r, name)
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "out", "v1_uma_energies.json"), "w").write("{}\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
        return d

    add_case("P05_dir_000", "gbthv1_* chmod 000 (hides seal)", lambda h, r: os.chmod(mk_hidden_seal(r), 0o000), "STOP")
    add_case("P06_dir_400", "gbthv1_* chmod 400 (non-searchable)", lambda h, r: os.chmod(mk_hidden_seal(r), 0o400), "STOP")
    add_case("P07_dir_100", "gbthv1_* chmod 100 (non-readable)", lambda h, r: os.chmod(mk_hidden_seal(r), 0o100), "STOP")
    add_case("P08_out_000", "gbthv1_*/out chmod 000 (hides seal)", lambda h, r: os.chmod(os.path.join(mk_hidden_seal(r), "out"), 0o000), "STOP")
    add_case("P09_out_400", "gbthv1_*/out chmod 400 (non-searchable)", lambda h, r: os.chmod(os.path.join(mk_hidden_seal(r), "out"), 0o400), "STOP")
    add_case("P10_out_100", "gbthv1_*/out chmod 100 (non-readable)", lambda h, r: os.chmod(os.path.join(mk_hidden_seal(r), "out"), 0o100), "STOP")

    def m_done_000(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=0 WALL_S=1\n")
        os.chmod(os.path.join(d, "done.txt"), 0o000)
    add_case("P11_done_000", "gbthv1_*/done.txt chmod 000 (hides RC=0)", m_done_000, "STOP")

    def m_prog_000(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=1\n")
        open(os.path.join(d, "out", "progress.txt"), "w").write("verdict=봉인 끝\n")
        os.chmod(os.path.join(d, "out", "progress.txt"), 0o000)
    add_case("P12_prog_000", "gbthv1_*/out/progress.txt chmod 000 (hides verdict=봉인 끝)", m_prog_000, "STOP")

    def m_seal_000(h, r):
        d = mk_hidden_seal(r)
        os.chmod(os.path.join(d, "out", "v1_uma_energies.json"), 0o000)
    add_case("P13_seal_000", "gbthv1_*/out/v1_uma_energies.json chmod 000", m_seal_000, "STOP")

    def m_sidecar_000(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=1\n")
        sc = os.path.join(d, "out", "v1_uma_energies.json.sha256")
        open(sc, "w").write("deadbeef  v1_uma_energies.json\n")
        os.chmod(sc, 0o000)
    add_case("P14_sidecar_000", "gbthv1_*/out/v1_uma_energies.json.sha256 chmod 000", m_sidecar_000, "STOP")

    # 12-23. Symlinks and adversarial file types
    add_case("F01_broken_dir_symlink", "Broken symlink gbthv1_broken", lambda h, r: os.symlink("/nonexistent_target", os.path.join(r, "gbthv1_broken")), "STOP")
    add_case("F02_regular_file_gbthv1", "Regular file gbthv1_20261221_000000 (NOT a dir)", lambda h, r: open(os.path.join(r, "gbthv1_20261221_000000"), "w").write("x"), "PASS")
    add_case("F03_fifo_gbthv1", "FIFO named gbthv1_fifo", lambda h, r: os.mkfifo(os.path.join(r, "gbthv1_fifo")), "PASS")

    def m_out_regfile(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(d)
        open(os.path.join(d, "out"), "w").write("not a dir\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=1\n")
    add_case("F04_out_regular_file", "gbthv1_*/out is a regular file (NOT a dir)", m_out_regfile, "STOP")

    def m_out_broken_symlink(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(d)
        os.symlink("/nonexistent_out", os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=1\n")
    add_case("F05_out_broken_symlink", "gbthv1_*/out is a broken symlink", m_out_broken_symlink, "STOP")

    # ADVERSARIAL BUG PROBES!
    def m_done_is_dir(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "done.txt"))
    add_case("BUG01_done_is_dir", "ADVERSARIAL: gbthv1_*/done.txt is a DIRECTORY (seen -r & [ -s ] both true!)", m_done_is_dir, "STOP")

    def m_prog_dangling_symlink(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
        os.symlink("/nonexistent_progress", os.path.join(d, "out", "progress.txt"))
    add_case("BUG02_prog_dangling_symlink", "ADVERSARIAL: out/progress.txt is a DANGLING SYMLINK (seen forgot ! -L!)", m_prog_dangling_symlink, "STOP")

    def m_prog_is_dir(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out", "progress.txt"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
    add_case("BUG03_prog_is_dir", "ADVERSARIAL: out/progress.txt is a DIRECTORY (seen -r is true, grep swallows rc=2!)", m_prog_is_dir, "STOP")

    def m_done_dangling_symlink(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(d)
        os.symlink("/nonexistent_done", os.path.join(d, "done.txt"))
    add_case("BUG04_done_dangling_symlink", "ADVERSARIAL: done.txt is a DANGLING SYMLINK (in §4 no -s check!)", m_done_dangling_symlink, "STOP")

    def m_done_fifo(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(d)
        os.mkfifo(os.path.join(d, "done.txt"))
    add_case("BUG05_done_fifo", "ADVERSARIAL: done.txt is a FIFO (does grep/sed hang?)", m_done_fifo, "STOP")

    def m_prog_fifo(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
        os.mkfifo(os.path.join(d, "out", "progress.txt"))
    add_case("BUG06_prog_fifo", "ADVERSARIAL: out/progress.txt is a FIFO (does grep hang?)", m_prog_fifo, "STOP")

    def m_void_done_is_dir(h, r):
        p = os.path.join(r, VOID_ID, "done.txt")
        os.remove(p)
        os.makedirs(p)
    add_case("BUG07_void_done_is_dir", "ADVERSARIAL: VOID run done.txt is a DIRECTORY", m_void_done_is_dir, "STOP", only=("sec2", "pre"))

    def m_void_dir_symlink(h, r):
        dst = os.path.join(h, "void_elsewhere")
        shutil.move(os.path.join(r, VOID_ID), dst)
        os.symlink(dst, os.path.join(r, VOID_ID))
    add_case("F06_void_dir_symlink", "VOID run folder is symlink to real dir", m_void_dir_symlink, "STOP")

    def m_void_out_symlink(h, r):
        dst = os.path.join(h, "void_out_elsewhere")
        shutil.move(os.path.join(r, VOID_ID, "out"), dst)
        os.symlink(dst, os.path.join(r, VOID_ID, "out"))
    add_case("F07_void_out_symlink", "VOID run out/ is symlink to real dir", m_void_out_symlink, "STOP")

    def m_jd_is_symlink(h, r):
        dst = os.path.join(h, "new_run_elsewhere")
        shutil.move(os.path.join(r, "gbthv1_20261221_063048"), dst)
        os.symlink(dst, os.path.join(r, "gbthv1_20261221_063048"))
    add_case("BUG08_sec4_jd_symlink", "ADVERSARIAL: §4 non-void target run $JD itself is a SYMLINK", m_jd_is_symlink, "STOP", only=("sec4",))

    def m_jd_out_symlink(h, r):
        dst = os.path.join(h, "new_out_elsewhere")
        shutil.move(os.path.join(r, "gbthv1_20261221_063048", "out"), dst)
        os.symlink(dst, os.path.join(r, "gbthv1_20261221_063048", "out"))
    add_case("BUG09_sec4_jd_out_symlink", "ADVERSARIAL: §4 non-void target run $JD/out is a SYMLINK", m_jd_out_symlink, "STOP", only=("sec4",))

    def m_dangling_sidecar(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "done.txt"), "w").write("RC=2 WALL_S=5\n")
        os.symlink("/nonexistent_sidecar", os.path.join(d, "out", "v1_uma_energies.json.sha256"))
    add_case("F08_dangling_sidecar", "Dangling .sha256 sidecar with RC=2", m_dangling_sidecar, "STOP")

    def m_sec2_malformed_done(h, r):
        d = os.path.join(r, "gbthv1_20261220_120000")
        os.makedirs(d)
        open(os.path.join(d, "done.txt"), "w").write("XRC=0 WALL_S=1\n")
    add_case("BUG10_malformed_done_xrc0", "Malformed done.txt (XRC=0 WALL_S=1) — precheck stops, what about §2?", m_sec2_malformed_done, "CHECK")

    # Caller shell glob/option attacks
    def m_upper_gbthv1(h, r):
        d = os.path.join(r, "GBTHV1_20261221_000000")
        os.makedirs(os.path.join(d, "out"))
        open(os.path.join(d, "out", "v1_uma_energies.json"), "w").write("{}\n")
        open(os.path.join(d, "done.txt"), "w").write("RC=0 WALL_S=1\n")
    add_case("G01_upper_nocaseglob", "Uppercase GBTHV1_20261221_000000 under caller shopt -s nocaseglob (shopt -u nocaseglob ignores uppercase)", m_upper_gbthv1, "PASS", prefix="shopt -s nocaseglob")

    add_case("G02_set_f_hidden_seal", "Caller set -f with hidden non-void seal", lambda h, r: mk_hidden_seal(r), "STOP", prefix="set -f")
    add_case("G03_globignore_star", "Caller GLOBIGNORE='*' with hidden non-void seal", lambda h, r: mk_hidden_seal(r), "STOP", prefix="GLOBIGNORE='*'")
    add_case("G04_globignore_exact", "Caller GLOBIGNORE exact path with hidden non-void seal", lambda h, r: mk_hidden_seal(r), "STOP", prefix='GLOBIGNORE="$HOME/work/runs/gbthv1_20261220_120000"')
    add_case("G05_all_shopts_legit", "Caller nullglob+failglob+nocaseglob+dotglob+IFS=\\n\\t on legit history", m_legit_gate_stop, "PASS", prefix="shopt -s nullglob failglob nocaseglob dotglob; IFS=$'\\n\\t'")
    add_case("G06_set_e_u_pipefail_legit", "Caller set -euo pipefail on legit history", m_legit_gate_stop, "PASS", prefix="set -euo pipefail")

    out_path = "/tmp/gt_probe_B2/probe_s10_results.json"
    summary = {"uid": os.getuid(), "dac_enforced": dac_enforced, "cases": results}
    open(out_path, "w", encoding="utf-8").write(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"uid={os.getuid()} dac_enforced={dac_enforced} total_cases={len(results)}")
    for r in results:
        vs = " | ".join(f"{k}:{v['verdict']}(rc={v['rc']})" for k, v in r["results"].items())
        flag = ""
        if r["expect"] in ("PASS", "STOP"):
            if any(v["verdict"] != r["expect"] for v in r["results"].values()):
                flag = "  <=== MISMATCH / FINDING!"
        print(f"{r['id']:30s} exp={r['expect']:5s} -> {vs}{flag}")
finally:
    chmod_tree_rw(T)
    shutil.rmtree(T, ignore_errors=True)
