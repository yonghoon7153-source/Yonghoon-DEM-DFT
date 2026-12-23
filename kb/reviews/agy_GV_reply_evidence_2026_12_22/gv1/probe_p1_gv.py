import hashlib, os, re, subprocess, tempfile, shutil, json

md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
gv_m = re.search(r"^GV='(.*?)'$", md, re.M | re.S)
nmr_m = re.search(r"NMR='([^']*)'", md)
vwr_m = re.search(r"VWR='([^']*)'", md)
GV = gv_m.group(1)
NMR = nmr_m.group(1)
VWR = vwr_m.group(1)

gv_py = "/tmp/gv_agy_probe_1/extracted_gv.py"
open(gv_py, "w", encoding="utf-8").write(GV + "\n")

DST = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_999"

def make_commit(repo, entries, auto_raw=True):
    """entries: list of (relpath, mode, bytes_content) where mode is '100644'/'100755'/'120000'"""
    idx = os.path.join(repo, ".git", "tmp_idx")
    if os.path.exists(idx): os.remove(idx)
    env = dict(os.environ, GIT_INDEX_FILE=idx, GIT_AUTHOR_NAME="ibb", GIT_AUTHOR_EMAIL="ibb@localhost",
               GIT_COMMITTER_NAME="ibb", GIT_COMMITTER_EMAIL="ibb@localhost")
    lines = []
    raw_lines = []
    has_raw = any(r == "RAW_SHA256SUMS" for r, _, _ in entries)
    for rel, mode, data in entries:
        h = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=data).decode().strip()
        lines.append(f"{mode} {h}\t{DST}/{rel}\n".encode())
        if rel != "RAW_SHA256SUMS":
            raw_lines.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
    if auto_raw and not has_raw:
        raw_b = ("\n".join(sorted(raw_lines, key=lambda x: x.split("  ", 1)[1])) + "\n").encode()
        h = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=raw_b).decode().strip()
        lines.append(f"100644 {h}\t{DST}/RAW_SHA256SUMS\n".encode())
    subprocess.run(["git", "-C", repo, "update-index", "--index-info"], input=b"".join(lines), env=env, check=True)
    tr = subprocess.check_output(["git", "-C", repo, "write-tree"], env=env).decode().strip()
    com = subprocess.check_output(["git", "-C", repo, "commit-tree", tr, "-m", "test"], env=env).decode().strip()
    return com

def run_gv(repo, com, lc="C"):
    env = dict(os.environ, LC_ALL=lc)
    p = subprocess.run(
        ["python3", "-I", "-c",
         'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
         gv_py, repo, com, DST, NMR, VWR],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

repo = tempfile.mkdtemp(prefix="gv_probe_repo_", dir="/tmp/gv_agy_probe_1")
try:
    subprocess.run(["git", "init", "-q", repo], check=True)
    base_entries = [
        ("done.txt", "100644", b"RC=0 WALL_S=10\n"),
        ("chain.log", "100644", b"[2026-12-22 12:00:00] ok\n"),
    ]

    cases = [
        # 1. Valid baseline
        ("valid_baseline", base_entries, True),
        # 2. Dangerous chars (should all FAIL)
        ("char_nul", base_entries + [("bad.log", "100644", b"a\x00b\n")], True),
        ("char_esc_ansi", base_entries + [("bad.log", "100644", b"\x1b[31mred\x1b[0m\n")], True),
        ("char_bs", base_entries + [("bad.log", "100644", b"ab\x08c\n")], True),
        ("char_vt_ff", base_entries + [("bad.log", "100644", b"a\x0bb\x0cc\n")], True),
        ("char_c1_csi", base_entries + [("bad.log", "100644", "a\u009b31mb\n".encode())], True),
        ("char_c1_nel", base_entries + [("bad.log", "100644", "a\u0085b\n".encode())], True),
        ("char_bidi_rlo", base_entries + [("bad.log", "100644", "a\u202eb\n".encode())], True),
        ("char_bidi_lri", base_entries + [("bad.log", "100644", "a\u2066b\n".encode())], True),
        ("char_zwsp", base_entries + [("bad.log", "100644", "a\u200bb\n".encode())], True),
        ("char_bom", base_entries + [("bad.log", "100644", "\ufeffhello\n".encode())], True),
        ("char_ls_ps", base_entries + [("bad.log", "100644", "a\u2028b\u2029c\n".encode())], True),
        ("char_nbsp", base_entries + [("bad.log", "100644", "a\u00a0b\n".encode())], True),
        ("char_fullwidth_digit", base_entries + [("bad.log", "100644", "１９２\n".encode())], True),
        ("char_var_sel_fe0f", base_entries + [("bad.log", "100644", "⚠\ufe0f\n".encode())], True),
        ("char_cr_progress_allowed", base_entries + [("ok.log", "100644", b"10%\r50%\r100%\n")], True),
        ("char_tab_allowed", base_entries + [("ok.log", "100644", b"a\tb\n")], True),
        ("char_combining_macron", base_entries + [("bad.log", "100644", "σ\u0304\n".encode())], True),
        ("char_invalid_utf8", base_entries + [("bad.log", "100644", b"hi \xff\xfe\n")], True),
        # 3. Tricky filenames & modes
        ("fn_leading_dash", base_entries + [("-bad.log", "100644", b"x\n")], True),
        ("fn_leading_dot", base_entries + [(".hidden.log", "100644", b"x\n")], True),
        ("fn_double_dot_txt", base_entries + [("a.b.txt", "100644", b"x\n")], True),
        ("fn_upper_LOG", base_entries + [("chain.LOG", "100644", b"x\n")], True),
        ("fn_upper_JSON", base_entries + [("data.JSON", "100644", b"not json\n")], True),
        ("fn_subdir", base_entries + [("sub/a.log", "100644", b"x\n")], True),
        ("fn_exec_mode_100755", base_entries + [("a.log", "100755", b"x\n")], True),
        ("fn_symlink_120000", base_entries + [("a.log", "120000", b"done.txt")], True),
        ("fn_arbitrary_csv_hidden", base_entries + [("secret.csv", "100644", b"freeform secret text not csv!\n")], True),
        ("fn_arbitrary_json_string_hidden", base_entries + [("secret.json", "100644", b'"freeform secret string"\n')], True),
        ("fn_step_dot_dot_out", base_entries + [("01_..out", "100644", b"x\n")], True),
        ("fn_step_in_incomplete", base_entries + [("01_step.in.incomplete_20261222_120000", "100644", b"secret\n")], True),
        ("fn_step_receipt_incomplete", base_entries + [("01_step.receipt.incomplete_20261222_120000", "100644", b"secret\n")], True),
        ("fn_step_tainted_incomplete", base_entries + [("01_step.tainted.incomplete_20261222_120000", "100644", b"shown\n")], True),
        ("fn_pseudo_local_tainted", base_entries + [("pseudo_local.tainted", "100644", b"shown\n")], True),
        ("fn_slurm_default_out", base_entries + [("slurm-412183.out", "100644", b"x\n")], True),
        ("fn_MANIFEST_bare", base_entries + [("MANIFEST", "100644", b"x\n")], True),
        # 4. JSON edge cases
        ("json_nan", base_entries + [("manifest.json", "100644", b'{"x": NaN}\n')], True),
        ("json_inf", base_entries + [("manifest.json", "100644", b'{"x": Infinity, "y": -Infinity}\n')], True),
        ("json_dup_keys", base_entries + [("manifest.json", "100644", b'{"x": 1, "x": 2}\n')], True),
        ("json_trailing_bytes", base_entries + [("manifest.json", "100644", b'{"x": 1} extra\n')], True),
        ("json_broken", base_entries + [("manifest.json", "100644", b'{"x": }\n')], True),
        # 5. RAW_SHA256SUMS edge cases
        ("raw_missing", base_entries, False),
        ("raw_star_binary", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()} *chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n".encode())], False),
        ("raw_dot_slash", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  ./chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n".encode())], False),
        ("raw_backslash_esc", base_entries + [("RAW_SHA256SUMS", "100644",
            f"\\{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n".encode())], False),
        ("raw_dup_line", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n".encode())], False),
        ("raw_upper_hex", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest().upper()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n".encode())], False),
        ("raw_crlf", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\r\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\r\n".encode())], False),
        ("raw_no_trailing_nl", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt".encode())], False),
        ("raw_extra_blank_nl", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n\n".encode())], False),
        ("raw_self_entry", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n{'0'*64}  RAW_SHA256SUMS\n".encode())], False),
        ("raw_unsorted_valid", base_entries + [("RAW_SHA256SUMS", "100644",
            f"{hashlib.sha256(b'RC=0 WALL_S=10\\n').hexdigest()}  done.txt\n{hashlib.sha256(b'[2026-12-22 12:00:00] ok\\n').hexdigest()}  chain.log\n".encode())], False),
        # 6. No viewable logs at all
        ("no_viewable_logs", [("01_a.in", "100644", b"x\n")], True),
    ]

    for name, entries, auto_raw in cases:
        com = make_commit(repo, entries, auto_raw=auto_raw)
        rc, out, err = run_gv(repo, com)
        first = out.splitlines()[0] if out else ""
        hid_line = [l for l in out.splitlines() if l.startswith("== 안 보인")]
        print(f"  {name:35s} rc={rc} | {first[:75]} | {hid_line[0][:60] if hid_line else ''}")
        if err:
            print(f"      STDERR: {err[:120]}")
finally:
    shutil.rmtree(repo, ignore_errors=True)
