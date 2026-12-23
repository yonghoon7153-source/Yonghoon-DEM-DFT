#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p5_deep_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

echo "=== A. TEST git rev-parse --local-env-vars UNDER HOSTILE GIT_* ENV ==="
for envstr in \
  "GIT_DIR=/nonexistent" \
  "GIT_CONFIG_COUNT=bad" \
  "GIT_CONFIG_COUNT=-1" \
  "GIT_CONFIG_PARAMETERS='invalid" \
  "GIT_CONFIG=/nonexistent/file" \
  "GIT_CONFIG_GLOBAL=/tmp/evil.cfg"
do
  set +e
  out=$(env $envstr git rev-parse --local-env-vars 2>&1)
  rc=$?
  set -e
  nlines=$(printf '%s\n' "$out" | wc -l)
  echo "  [$envstr] rc=$rc lines=$nlines first=$(printf '%s\n' "$out" | head -n 1)"
done

echo ""
echo "=== B. TEST unset GLOBIGNORE \$(git rev-parse --local-env-vars) WHEN GIT_CONFIG_COUNT=bad + GIT_DIR=/tmp/evil ==="
bash -c '
  export GIT_DIR=/tmp/evil_git_dir
  export GIT_CONFIG_COUNT=bad
  unset GLOBIGNORE $(git rev-parse --local-env-vars) 2>/dev/null
  urc=$?
  echo "  unset_rc=$urc | GIT_DIR=${GIT_DIR:-UNSET} | GIT_CONFIG_COUNT=${GIT_CONFIG_COUNT:-UNSET}"
'

echo ""
echo "=== C. TEST MULTILINE \$J AND \$D AGAINST grep -qxE ==="
J=$'412183\nevil'
printf '%s\n' "$J" | grep -qxE '[0-9]+' && echo "  MULTILINE J PASSED grep -qxE!" || echo "  MULTILINE J rejected"
D=$(printf '%064d\nevil' 0)
printf '%s\n' "$D" | grep -qxE '[0-9a-f]{64}' && echo "  MULTILINE D PASSED grep -qxE!" || echo "  MULTILINE D rejected"

echo ""
echo "=== D. TEST GV RENDERING WITH VALID STEP .err & ESCAPES ==="
python3 - "$BASE" <<'PY'
import sys, os, re, hashlib, subprocess

md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
gv = re.search(r"^GV='(.*?)'$", md, re.M | re.S).group(1)
NMR = re.search(r"NMR='([^']*)'", md).group(1)
VWR = re.search(r"VWR='([^']*)'", md).group(1)
gv_py = sys.argv[1] + "/gv.py"
open(gv_py, "w").write(gv + "\n")
DST = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_777"

repo = sys.argv[1] + "/r"
os.makedirs(repo)
subprocess.run(["git", "init", "-q", repo], check=True)
files = [
    ("01_empty.err", b""),
    ("02_one_nl.err", b"\n"),
    ("no_nl.log", b"no-trailing-nl"),
    ("two_nl.log", b"a\n\n"),
    ("escapes.log", b"rawCR:\rEND\tTAB\\litCR:\\r\n== fake.log (1 line)\ndone.txt:1  spoof\n"),
    ("done.txt", b"RC=0 WALL_S=1\n"),
    ("01_empty.out", b"hidden machine output\n"),
]
idx = repo + "/.git/tidx"
env = dict(os.environ, GIT_INDEX_FILE=idx, GIT_AUTHOR_NAME="ibb", GIT_AUTHOR_EMAIL="ibb@localhost",
           GIT_COMMITTER_NAME="ibb", GIT_COMMITTER_EMAIL="ibb@localhost")
lines, raw = [], []
for rel, data in files:
    h = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=data).decode().strip()
    lines.append(f"100644 {h}\t{DST}/{rel}\n".encode())
    raw.append(f"{hashlib.sha256(data).hexdigest()}  {rel}")
raw_b = ("\n".join(sorted(raw, key=lambda x: x.split("  ", 1)[1])) + "\n").encode()
rh = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=raw_b).decode().strip()
lines.append(f"100644 {rh}\t{DST}/RAW_SHA256SUMS\n".encode())
subprocess.run(["git", "-C", repo, "update-index", "--index-info"], input=b"".join(lines), env=env, check=True)
tr = subprocess.check_output(["git", "-C", repo, "write-tree"], env=env).decode().strip()
com = subprocess.check_output(["git", "-C", repo, "commit-tree", tr, "-m", "m"], env=env).decode().strip()
p = subprocess.run(
    ["python3", "-I", "-c",
     'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
     gv_py, repo, com, DST, NMR, VWR],
    env=dict(os.environ, LC_ALL="C"), stdout=subprocess.PIPE, stderr=subprocess.PIPE
)
print(f"rc={p.returncode}")
print(p.stdout.decode("utf-8"))
PY

echo "=== E. CHECK ALL REAL QE .out AND .err FILES IN db/raw AGAINST SYM ==="
python3 - <<'PY'
import os
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return sorted(set("U+%04X(%s)" % (ord(c), repr(c)) for c in t if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)))
n_files, n_bad = 0, 0
for root, _, files in os.walk("/tmp/gv_agy_1957613ef/db/raw"):
    for f in sorted(files):
        if f.endswith((".out", ".err")):
            n_files += 1
            p = os.path.join(root, f)
            b = open(p, "rb").read()
            try:
                t = b.decode("utf-8")
            except UnicodeDecodeError as e:
                n_bad += 1
                print(f"  NON-UTF8: {os.path.relpath(p, '/tmp/gv_agy_1957613ef')} @{e.start}")
                continue
            oc = odd(t)
            if oc:
                n_bad += 1
                print(f"  ODD CHARS: {os.path.relpath(p, '/tmp/gv_agy_1957613ef')} -> {oc[:10]}")
print(f"Scanned {n_files} .out/.err files in db/raw: {n_bad} had odd chars or non-UTF8")
PY

echo "=== F. CHECK REAL 402147 FOLDER AGAINST GV ==="
python3 - "$BASE" <<'PY'
import sys, os, re, subprocess
md = open("/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md", encoding="utf-8").read()
NMR = re.search(r"NMR='([^']*)'", md).group(1)
VWR = re.search(r"VWR='([^']*)'", md).group(1)
gv_py = sys.argv[1] + "/gv.py"
p = subprocess.run(
    ["python3", "-I", "-c",
     'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
     gv_py, "/tmp/gv_agy_1957613ef", "1957613ef", "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147", NMR, VWR],
    env=dict(os.environ, LC_ALL="C"), stdout=subprocess.PIPE, stderr=subprocess.PIPE
)
lines = p.stdout.decode("utf-8").splitlines()
print(f"402147 GV rc={p.returncode}, stdout_lines={len(lines)}")
for l in lines[:5]: print("  ", l[:100])
print("  ...")
for l in lines[-3:]: print("  ", l[:100])
PY
