import hashlib, json, os, re, shutil, subprocess

NEW_REPO = "/tmp/gv_agy_1957613ef"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
IN_SRC = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"
BRANCH = "claude/friendly-meitner-lldvar"
RUN_ID = "20261221_063048"
DST = f"db/raw/dem_req03_gb_theta_v1_kgy_{RUN_ID}"

DRV_SHA = "453321564222ef769f6cba98ef85366daa121319f69c023646e0469e3915fd56"
RUN_SHA = "e26c1da775374e9c0698be8b1a5f6853a460063f5ae03cc42ce92f6402b5b651"
CODE_SHA = "54c3da6244a69d5dcbbbbe1eef0712166169fde8412a3918f89ff51bd18f0418"
CK = "07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a"
VOID_ID = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_SENTINEL = b"VOID_SEAL_SENTINEL_20261218_091154\n"

t = open(f"{NEW_REPO}/{DOC}", encoding="utf-8").read()
secs = re.split(r"(?m)^(?=## )", t)
NEW4 = re.search(r"```bash\n(.*?)\n```", [s for s in secs if s.startswith("## 4. ")][0], re.S).group(1)
RX = re.search(r"(?m)^RX='(.*?)'$", NEW4, re.S).group(1)
GV = re.search(r"(?m)^GV='(.*?)'$", NEW4, re.S).group(1)
CR = re.search(r"(?m)^CR='(.*?)'$", NEW4, re.S).group(1)
SJ = re.search(r"(?m)^SJ='(.*?)'$", NEW4, re.S).group(1)

ROOT = "/tmp/gv_agy_probe_2/p5_extra"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT, exist_ok=True)

print("=== 1. Re-check ok_name in gates.txt when host=kgy & user=kgy ===")
fp = os.path.join(ROOT, "gates.txt")
open(fp, "w", encoding="utf-8").write("  tools/wad/run_gb_theta_uma_kgy.sh ✓\n")
for names, hosts in [("testuser", "kgy.example.invalid kgy"), ("kgy", "kgy.example.invalid kgy")]:
    p = subprocess.run(["python3", "-I", "-c", RX, "scan", "/tmp/gv_agy_probe_2/fh", "/tmp/gv_agy_probe_2/fh", "/tmp/gv_agy_probe_2/fh",
                        names, hosts, "192.0.2.10", fp], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print(f"  gates.txt (names={names!r}, hosts={hosts!r}) -> rc={p.returncode} {p.stdout.strip()}")

print("\n=== 2. Check raw bytes of RX red with CR ===")
src_d = os.path.join(ROOT, "red_src"); dst_d = os.path.join(ROOT, "red_dst")
os.makedirs(src_d); os.makedirs(dst_d)
open(os.path.join(src_d, "run.log"), "wb").write(b"a=/tmp/gv_agy_probe_2/fh/x\rb=/tmp/gv_agy_probe_2/fh/y\n")
p = subprocess.run(["python3", "-I", "-c", RX, "red", "/tmp/gv_agy_probe_2/fh", "/tmp/gv_agy_probe_2/fh", "/tmp/gv_agy_probe_2/fh",
                    "testuser", "kgy", "192.0.2.10", src_d, dst_d], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
print("  red raw bytes:", repr(open(os.path.join(dst_d, "run.log"), "rb").read()))

print("\n=== 3. Simulate Python 3.6 LC_ALL=C (without -I so PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 takes effect) ===")
c_env = dict(os.environ, LC_ALL="C", LANG="C", PYTHONCOERCECLOCALE="0", PYTHONUTF8="0")
chk = subprocess.run(["python3", "-c", "import sys; print(sys.stdout.encoding, sys.getfilesystemencoding())"], env=c_env, stdout=subprocess.PIPE, text=True)
print("  True C-locale python encodings:", chk.stdout.strip())
# Test gv() wrapper without -I under true C-locale!
gv_py = os.path.join(ROOT, "gv.py")
open(gv_py, "w", encoding="utf-8").write(GV + "\n")
# Use p1_p2's gv_repo if available
p1_repo = "/tmp/gv_agy_probe_2/p1_p2/gv_repo"
if os.path.isdir(p1_repo):
    # find first commit (c_ok)
    c_ok = subprocess.check_output(["git", "-C", p1_repo, "rev-list", "--max-parents=0", "HEAD"], text=True).strip()
    NMR = re.search(r"NMR='([^']*)'", NEW4).group(1)
    VWR = re.search(r"VWR='([^']*)'", NEW4).group(1)
    pgv = subprocess.run(["python3", "-c",
        'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))',
        gv_py, p1_repo, c_ok, DST, NMR, VWR], env=c_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"  gv() under true ANSI_X3.4-1968 stdout: rc={pgv.returncode}, stdout_len={len(pgv.stdout)}, err={pgv.stderr.decode('utf-8','replace')!r}")
# Test CR under true ANSI_X3.4-1968 stdout (when CR prints Korean error message!)
card_p = os.path.join(ROOT, "card.json")
open(card_p, "w", encoding="utf-8").write(json.dumps({"V1_기록_봉인": {"런": f"gbthv1_{RUN_ID}", "봉인_sha256": "0"*64, "status": "closed"}}))
pcr = subprocess.run(["python3", "-c", CR, card_p, f"gbthv1_{RUN_ID}", "0"*64], env=c_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
print(f"  CR (fail print) under true ANSI_X3.4-1968: rc={pcr.returncode}, out={pcr.stdout!r}, err={pcr.stderr.decode('utf-8','replace').splitlines()[-1] if pcr.stderr else ''!r}")

print("\n=== 4. §4 Failed-gate cleanup tests (fail at ⑤ GV vs fail at ④ commit gpgsign/hook) ===")
SC = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "9800e537e9"], text=True).strip()
FRIENDLY_BASE = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "1957613ef222c36d6bb527d26259e782a9e34abe"], text=True).strip()
git_common = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "--git-common-dir"], text=True).strip()
if not os.path.isabs(git_common): git_common = os.path.abspath(os.path.join(NEW_REPO, git_common))

seal_obj = {
    "schema": "gb_theta_uma_v1/v1", "card": CARD, "tool": "tools/wad/gb_theta_uma.py v1-run",
    "driver_sha256": DRV_SHA, "made_at": "2026-12-21 06:31:40", "src": f"~/work/runs/gbthv1_{RUN_ID}/in",
    "name": "010_0.25", "nat": 156, "area_A2": 100.0, "c0_A": 20.0,
    "calc": {"kind": "uma", "checkpoint_sha256": CK, "checkpoint": {"sha256": CK, "source": "loaded_calc"}, "loaded_checkpoint_sha256": CK},
    "settings": {"kind": "단일점", "corrections": "없음"}, "points": [{"tag": "01_d00p00", "delta_A": 0.0, "E_eV": -100.0}],
}
seal_b = json.dumps(seal_obj, ensure_ascii=False).encode("utf-8")
s1 = hashlib.sha256(seal_b).hexdigest()

def setup_s4_fail(name, run_log_extra="", wt_config=None, pre_commit_fail=False):
    cd = os.path.join(ROOT, name)
    home = os.path.join(cd, "home"); shim = os.path.join(cd, "bin"); org = os.path.join(cd, "origin.git")
    os.makedirs(home); os.makedirs(shim)
    def wshim(nm, body):
        p = os.path.join(shim, nm); open(p, "w").write("#!/bin/bash\n" + body); os.chmod(p, 0o755)
    wshim("id", 'if [ "$1" = "-un" ]; then echo "testuser"; else exec /usr/bin/id "$@"; fi\n')
    wshim("hostname", 'case "$1" in -s) echo "kgy";; -I) echo "192.0.2.10 2001:db8::10";; "") echo "kgy.example.invalid";; *) exit 1;; esac\n')
    wshim("getent", f'if [ "$1" = "passwd" ] && [ "$2" = "testuser" ]; then echo "testuser:x:1000:1000::"{home}":/bin/bash"; else exec /usr/bin/getent "$@"; fi\n')
    wshim("tmux", 'exit 1\n')
    wshim("sha256sum", f'''python3 -c '
import hashlib, subprocess, sys
if len(sys.argv) == 1:
    d = sys.stdin.buffer.read()
    print(("{VOID_SHA}" if d == b"VOID_SEAL_SENTINEL_20261218_091154\\n" else hashlib.sha256(d).hexdigest()) + "  -")
    sys.exit(0)
sys.exit(subprocess.call(["/usr/bin/sha256sum"] + sys.argv[1:]))
' "$@"
''')
    subprocess.run(["git", "init", "--bare", "-q", org], check=True)
    open(os.path.join(org, "objects/info/alternates"), "w").write(os.path.join(git_common, "objects") + "\n")
    card_raw = subprocess.check_output(["git", "-C", org, "cat-file", "blob", f"{FRIENDLY_BASE}:{CARD}"])
    cd_json = json.loads(card_raw.decode("utf-8"))
    k = [x for x in cd_json if x.startswith("V1_기록_봉인")][0]
    cd_json[k]["런"] = f"gbthv1_{RUN_ID}"; cd_json[k]["봉인_sha256"] = s1
    blob = subprocess.check_output(["git", "-C", org, "hash-object", "-w", "--stdin"], input=json.dumps(cd_json, ensure_ascii=False).encode()).decode().strip()
    idx = os.path.join(cd, "idx"); env_i = dict(os.environ, GIT_INDEX_FILE=idx)
    subprocess.run(["git", "-C", org, "read-tree", FRIENDLY_BASE], env=env_i, check=True)
    subprocess.run(["git", "-C", org, "update-index", "--cacheinfo", f"100644,{blob},{CARD}"], env=env_i, check=True)
    tree = subprocess.check_output(["git", "-C", org, "write-tree"], env=env_i, text=True).strip(); os.unlink(idx)
    tip = subprocess.check_output(["git", "-C", org, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit-tree", tree, "-p", FRIENDLY_BASE, "-m", "card"], text=True).strip()
    subprocess.run(["git", "-C", org, "update-ref", f"refs/heads/{BRANCH}", tip], check=True)

    wt = os.path.join(home, "work/wt_gbth"); os.makedirs(os.path.dirname(wt), exist_ok=True)
    subprocess.run(["git", "clone", "-q", "-b", BRANCH, org, wt], check=True)
    if wt_config:
        for ck_, cv_ in wt_config:
            subprocess.run(["git", "-C", wt, "config", ck_, cv_], check=True)
    if pre_commit_fail:
        hk = os.path.join(wt, ".git/hooks/pre-commit")
        open(hk, "w").write("#!/bin/bash\necho 'hook blocked' >&2; exit 1\n"); os.chmod(hk, 0o755)

    runs = os.path.join(home, "work/runs")
    os.makedirs(os.path.join(runs, VOID_ID, "out"), exist_ok=True)
    open(os.path.join(runs, VOID_ID, "out/v1_uma_energies.json"), "wb").write(VOID_SENTINEL)
    open(os.path.join(runs, VOID_ID, "done.txt"), "w").write("RC=0 WALL_S=1 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:11:55+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    jd = os.path.join(runs, f"gbthv1_{RUN_ID}")
    os.makedirs(os.path.join(jd, "out"), exist_ok=True)
    shutil.copytree(os.path.join(NEW_REPO, IN_SRC), os.path.join(jd, "in"))
    open(os.path.join(jd, "out/v1_uma_energies.json"), "wb").write(seal_b)
    open(os.path.join(jd, "out/v1_uma_energies.json.sha256"), "w").write(f"{s1}  v1_uma_energies.json\n")
    open(os.path.join(jd, "done.txt"), "w").write("RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    open(os.path.join(jd, "node.txt"), "w", encoding="utf-8").write(
        f"MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\ncommit {SC} · 드라이버 sha256 {DRV_SHA}\n실행기 sha256 {RUN_SHA}\n코드 사본 sha256 목록 {CODE_SHA} (블록 핀 · 시작 직전 다시 대조)\n"
    )
    open(os.path.join(jd, "gates.txt"), "w").write("ok\n")
    open(os.path.join(jd, "chain.log"), "w").write("ok\n")
    open(os.path.join(jd, "run.log"), "w", encoding="utf-8").write("ok\n" + run_log_extra)
    open(os.path.join(jd, "preflight.log"), "w").write("ok\n")
    open(os.path.join(jd, "out/progress.txt"), "w", encoding="utf-8").write(f"sealed_sha256={s1}\nverdict=봉인 끝\n")

    env = {"HOME": home, "USER": "testuser", "PATH": shim + ":" + os.environ["PATH"], "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}
    return cd, wt, jd, env

# 4a) Fail at ⑤ GV (ANSI ESC in run.log)
cd, wt, jd, env = setup_s4_fail("s4_fail_gv", run_log_extra="\x1b[31mred\x1b[0m\n")
p = subprocess.run(["bash", "-c", NEW4], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
refs = subprocess.check_output(["git", "-C", wt, "for-each-ref", "--format=%(refname)", "refs/gbthv1/"], text=True).strip()
st = subprocess.check_output(["git", "-C", wt, "status", "--porcelain"], text=True).strip()
dst_on_disk = os.path.exists(os.path.join(wt, DST))
print(f"  fail_at_5_gv -> rc={p.returncode}, gbthv1_refs={refs!r}, wt_dirty={bool(st)}, rejected_DST_on_disk={dst_on_disk}")
# Now fix run.log and re-run §4!
open(os.path.join(jd, "run.log"), "w").write("ok\n")
p2 = subprocess.run(["bash", "-c", NEW4], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
print(f"  re-run after fix -> rc={p2.returncode}")

# 4b) Fail at ④ commit (commit.gpgsign=true / pre-commit hook)
cd, wt, jd, env = setup_s4_fail("s4_fail_commit_gpgsign", wt_config=[("commit.gpgsign", "true"), ("gpg.program", "/bin/false")])
p = subprocess.run(["bash", "-c", NEW4], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
refs = subprocess.check_output(["git", "-C", wt, "for-each-ref", "--format=%(refname)", "refs/gbthv1/"], text=True).strip()
st = subprocess.check_output(["git", "-C", wt, "status", "--porcelain"], text=True).strip()
print(f"  fail_at_4_gpgsign -> rc={p.returncode}, gbthv1_refs={refs!r}, wt_dirty={bool(st)}, dirty_lines={len(st.splitlines())}")
# Disable gpgsign and re-run §4 as instructed by L572!
subprocess.run(["git", "-C", wt, "config", "--unset", "commit.gpgsign"], check=True)
p2 = subprocess.run(["bash", "-c", NEW4], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
err_line = [l for l in p2.stdout.splitlines() if "⛔" in l][:2]
print(f"  re-run after disabling gpgsign -> rc={p2.returncode}, msg={err_line}")