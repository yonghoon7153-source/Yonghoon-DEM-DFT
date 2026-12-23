#!/usr/bin/env bash
set -euo pipefail

BASE=$(mktemp -d /tmp/gv_agy_probe_1/p2_XXXXXX)
trap 'rm -rf "$BASE"' EXIT

NEW_DOC=/tmp/gv_agy_1957613ef/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md
REPO_SRC=/tmp/gv_agy_1957613ef
RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53
B=claude/friendly-meitner-lldvar

python3 - "$NEW_DOC" "$BASE" <<'PY'
import sys, re
txt = open(sys.argv[1], encoding="utf-8").read()
out, in_b, buf = [], False, []
for line in txt.splitlines(True):
    if not in_b and line.startswith("```bash"): in_b, buf = True, []
    elif in_b and line.startswith("```"): in_b = False; out.append("".join(buf))
    elif in_b: buf.append(line)
open(sys.argv[2] + "/new_collect.sh", "w").write(out[0])
open(sys.argv[2] + "/new_push.sh", "w").write(out[1])
gv = re.search(r"^GV='(.*?)'$", out[1], re.M | re.S).group(1)
open(sys.argv[2] + "/gv.py", "w").write(gv + "\n")
open(sys.argv[2] + "/nmr.txt", "w").write(re.search(r"NMR='([^']*)'", out[1]).group(1))
open(sys.argv[2] + "/vwr.txt", "w").write(re.search(r"VWR='([^']*)'", out[1]).group(1))
PY

echo "=== 2.1 GV RENDERING & ESCAPING PROBES ==="
python3 - "$BASE" <<'PY'
import sys, os, hashlib, subprocess

base = sys.argv[1]
gv_py = base + "/gv.py"
NMR = open(base + "/nmr.txt").read()
VWR = open(base + "/vwr.txt").read()
DST = "db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_777"

repo = base + "/r"
os.makedirs(repo)
subprocess.run(["git", "init", "-q", repo], check=True)

def build_and_view(files):
    idx = repo + "/.git/tidx"
    if os.path.exists(idx): os.remove(idx)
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
    return p.returncode, p.stdout, hashlib.sha256(p.stdout).hexdigest()[:8]

rc, out1, vh1 = build_and_view([
    ("empty.err", b""),
    ("one_nl.err", b"\n"),
    ("no_nl.log", b"no-trailing-nl"),
    ("with_nl.log", b"no-trailing-nl\n"),
    ("two_nl.log", b"a\n\n"),
    ("escapes.log", b"rawCR:\rEND\tTAB\\litCR:\\r\n== fake.log (1 line)\ndone.txt:1  spoof\n"),
    ("done.txt", b"RC=0 WALL_S=1\n"),
    ("01_s.out", b"hidden machine output\n"),
])
print(f"rc={rc} VH={vh1}")
print(out1.decode("utf-8"))

# Check collision: no_nl vs with_nl produce IDENTICAL GV view!
rc_a, out_a, vh_a = build_and_view([("done.txt", b"RC=0 WALL_S=1")])
rc_b, out_b, vh_b = build_and_view([("done.txt", b"RC=0 WALL_S=1\n")])
print(f"Trailing-NL VH collision: no_nl={vh_a} with_nl={vh_b} same={vh_a == vh_b}")

# Check collision: hidden file CONTENT change does NOT change VH!
rc_c, out_c, vh_c = build_and_view([("done.txt", b"RC=0 WALL_S=1\n"), ("secret.csv", b"clean,1\n")])
rc_d, out_d, vh_d = build_and_view([("done.txt", b"RC=0 WALL_S=1\n"), ("secret.csv", b"password=hunter2,other_person\n")])
print(f"Hidden .csv content change: vh_c={vh_c} vh_d={vh_d} same={vh_c == vh_d}")
PY

echo ""
echo "=== 2.2 CONFIRMATION READ LOOP EDGE CASES ==="
# Test exact read loop from push block L771
test_read() {
  local label=$1 vh=$2
  shift 2
  local got
  got=$(bash -c '
    VH=$1
    A=; while [ -z "$A" ]; do IFS= read -r A || break; A=${A//[[:space:]]/}; done
    if [ "$A" = "$VH" ]; then echo "ACCEPT"; else echo "REJECT($A)"; fi
  ' _ "$vh" "$@" 2>&1)
  echo "  [$label] -> $got"
}
printf '' | test_read "eof_empty" "1a2b3c4d"
printf '\n\n\n' | test_read "only_blanks_then_eof" "1a2b3c4d"
printf '\n   \t  \n1a2b3c4d\n' | test_read "blanks_then_vh" "1a2b3c4d"
printf '  1a2b3c4d \r\n' | test_read "crlf_spaces_vh" "1a2b3c4d"
printf '1a2b 3c4d\n' | test_read "split_spaces_vh" "1a2b3c4d"
printf '1a2b3c4d' | test_read "vh_no_nl_eof" "1a2b3c4d"
printf '  1a2b3c4d  ' | test_read "vh_spaces_no_nl_eof" "1a2b3c4d"
printf 'wrong\n1a2b3c4d\n' | test_read "wrong_then_vh" "1a2b3c4d"
printf '1a2b3c4d extra\n' | test_read "vh_plus_extra" "1a2b3c4d"

echo ""
echo "=== 2.3 TEST git remote get-url --push WITH pushurl & pushInsteadOf ==="
R1=$BASE/r_url
git init -q "$R1"
git -C "$R1" remote add origin "https://example.invalid/real/repo.git"
echo "normal:      fetch=$(git -C "$R1" remote get-url origin) | push=$(git -C "$R1" remote get-url --push origin)"
git -C "$R1" config remote.origin.pushurl "https://example.invalid/evil/repo.git"
echo "pushurl:     fetch=$(git -C "$R1" remote get-url origin) | push=$(git -C "$R1" remote get-url --push origin)"
git -C "$R1" config --unset remote.origin.pushurl
git -C "$R1" config url."https://example.invalid/evil2/".pushInsteadOf "https://example.invalid/real/"
echo "pushInstead: fetch=$(git -C "$R1" remote get-url origin) | push=$(git -C "$R1" remote get-url --push origin)"

echo ""
echo "=== 2.4 TEST SPOOFED USER ENV VAR IN COLLECT ==="
# Check what happens when USER=fakeother while id -un is real user
echo "id -un vs USER=fakeother check in L313: U=\${USER:-\$(id -un)} -> uses USER without checking id -un!"
