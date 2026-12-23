import hashlib, os, re, subprocess, tempfile, shutil

md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
GV = re.search(r"^GV='(.*?)'$", md, re.M | re.S).group(1)
NMR = re.search(r"NMR='([^']*)'", md).group(1)
VWR = re.search(r"VWR='([^']*)'", md).group(1)
gv_py = "/tmp/gv_agy_probe_1/extracted_gv.py"
DST = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_999"

repo = tempfile.mkdtemp(prefix="gv_raw_recheck_", dir="/tmp/gv_agy_probe_1")
try:
    subprocess.run(["git", "init", "-q", repo], check=True)
    b1 = b"[2026-12-22 12:00:00] ok\n"
    b2 = b"RC=0 WALL_S=10\n"
    h1 = hashlib.sha256(b1).hexdigest()
    h2 = hashlib.sha256(b2).hexdigest()
    for name, raw_b in [
        ("raw_no_trailing_nl", f"{h1}  chain.log\n{h2}  done.txt".encode()),
        ("raw_unsorted_valid", f"{h2}  done.txt\n{h1}  chain.log\n".encode()),
        ("raw_extra_blank_nl", f"{h1}  chain.log\n{h2}  done.txt\n\n".encode()),
        ("raw_dup_line", f"{h1}  chain.log\n{h1}  chain.log\n{h2}  done.txt\n".encode()),
        ("raw_star_binary", f"{h1} *chain.log\n{h2}  done.txt\n".encode()),
        ("raw_dot_slash", f"{h1}  ./chain.log\n{h2}  done.txt\n".encode()),
        ("raw_backslash", f"\\{h1}  chain.log\n{h2}  done.txt\n".encode()),
        ("raw_upper_hex", f"{h1.upper()}  chain.log\n{h2}  done.txt\n".encode()),
        ("raw_crlf", f"{h1}  chain.log\r\n{h2}  done.txt\r\n".encode()),
        ("raw_empty", b""),
        ("raw_two_trailing_spaces", f"{h1}  chain.log  \n{h2}  done.txt\n".encode()),
    ]:
        idx = os.path.join(repo, ".git", "tmp_idx")
        if os.path.exists(idx): os.remove(idx)
        env = dict(os.environ, GIT_INDEX_FILE=idx, GIT_AUTHOR_NAME="ibb", GIT_AUTHOR_EMAIL="ibb@localhost",
                   GIT_COMMITTER_NAME="ibb", GIT_COMMITTER_EMAIL="ibb@localhost")
        lines = []
        for rel, data in [("chain.log", b1), ("done.txt", b2), ("RAW_SHA256SUMS", raw_b)]:
            h = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=data).decode().strip()
            lines.append(f"100644 {h}\t{DST}/{rel}\n".encode())
        subprocess.run(["git", "-C", repo, "update-index", "--index-info"], input=b"".join(lines), env=env, check=True)
        tr = subprocess.check_output(["git", "-C", repo, "write-tree"], env=env).decode().strip()
        com = subprocess.check_output(["git", "-C", repo, "commit-tree", tr, "-m", "t"], env=env).decode().strip()
        p = subprocess.run(
            ["python3", "-I", "-c",
             'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
             gv_py, repo, com, DST, NMR, VWR],
            env=dict(os.environ, LC_ALL="C"), stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        print(f"  {name:25s} rc={p.returncode} | {p.stdout.decode().splitlines()[0][:70]}")
finally:
    shutil.rmtree(repo, ignore_errors=True)
