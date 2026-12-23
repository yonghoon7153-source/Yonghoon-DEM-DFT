import hashlib, json, os, re, shutil, subprocess

NEW_REPO = "/tmp/gv_agy_1957613ef"
OLD_REPO = "/tmp/gv_agy_old_39c993af3"
DOC = "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
IN_SRC = "db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25"

ROOT = "/tmp/gv_agy_probe_2/p3"
shutil.rmtree(ROOT, ignore_errors=True)
os.makedirs(ROOT, exist_ok=True)

def extract_fence(path, heading):
    t = open(path, encoding="utf-8").read()
    for s in re.split(r"(?m)^(?=## )", t):
        if s.startswith(heading):
            return re.search(r"```bash\n(.*?)\n```", s, re.S).group(1)
    raise RuntimeError(f"not found: {heading}")

OLD4 = extract_fence(f"{OLD_REPO}/{DOC}", "## 4. ")
NEW4 = extract_fence(f"{NEW_REPO}/{DOC}", "## 4. ")
NEW41 = extract_fence(f"{NEW_REPO}/{DOC}", "## 4-1. ")
NEW5 = extract_fence(f"{NEW_REPO}/{DOC}", "## 5. ")

assert hashlib.sha256((OLD4 + "\n").encode()).hexdigest()[:16] == "2f4e2bc8dea73e93"
assert hashlib.sha256((NEW4 + "\n").encode()).hexdigest()[:16] == "3653a2b472a84b68"
assert hashlib.sha256((NEW41 + "\n").encode()).hexdigest()[:16] == "0d22dd450a64a2eb"
assert hashlib.sha256((NEW5 + "\n").encode()).hexdigest()[:16] == "fd6ab14db1e8c64b"
print("Verified all 4 block fingerprints verbatim!")

DRV_SHA = "453321564222ef769f6cba98ef85366daa121319f69c023646e0469e3915fd56"
RUN_SHA = "e26c1da775374e9c0698be8b1a5f6853a460063f5ae03cc42ce92f6402b5b651"
CODE_SHA = "54c3da6244a69d5dcbbbbe1eef0712166169fde8412a3918f89ff51bd18f0418"
CK = "07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a"
VOID_ID = "gbthv1_20261218_091154"
VOID_SHA = "a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e"
VOID_SENTINEL = b"VOID_SEAL_SENTINEL_20261218_091154"

SC = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "9800e537e9"], text=True).strip()
EVAC_BASE = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "220390aeb23476227c0c86df8cc9e170413b95c6"], text=True).strip()
FRIENDLY_BASE = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "1957613ef222c36d6bb527d26259e782a9e34abe"], text=True).strip()
git_common = subprocess.check_output(["git", "-C", NEW_REPO, "rev-parse", "--git-common-dir"], text=True).strip()
if not os.path.isabs(git_common):
    git_common = os.path.abspath(os.path.join(NEW_REPO, git_common))

# Realistic dummy seal JSON (passes SJ; dummy fake energies — ZERO real separation-work values!)
RUN_ID = "20261221_063048"
seal_obj = {
    "schema": "gb_theta_uma_v1/v1", "card": CARD, "tool": "tools/wad/gb_theta_uma.py v1-run",
    "driver_sha256": DRV_SHA, "made_at": "2026-12-21 06:31:40", "src": f"~/work/runs/gbthv1_{RUN_ID}/in",
    "name": "010_0.25", "nat": 156, "area_A2": 100.0, "c0_A": 20.0,
    "calc": {
        "kind": "uma", "checkpoint_sha256": CK,
        "checkpoint": {"sha256": CK, "source": "loaded_calc", "path": "~/.cache/huggingface/hub/uma-s-1p1.pt"},
        "loaded_checkpoint_sha256": CK,
    },
    "settings": {"kind": "단일점 (이완 없음 · 셀 그대로 · pbc 3 축)", "corrections": "없음"},
    "points": [{"tag": "01_d00p00", "delta_A": 0.0, "E_eV": -100.0}],
    "⛔": "원자료 — 화면 · 로그 · kb 허브 · open_items 에 옮기지 않는다 · 판독은 1저자가 부를 때 (V1 = v1-judge · sha256 을 open_items · 카드에 먼저 적은 뒤)"
}
seal_bytes = json.dumps(seal_obj, ensure_ascii=False).encode("utf-8")
S1 = hashlib.sha256(seal_bytes).hexdigest()

# Build ONE template bare origin + ONE template worktree (sparse? no, normal once!) so cloning per case is instant!
TMPL_ORG = os.path.join(ROOT, "tmpl_origin.git")
subprocess.run(["git", "init", "--bare", "-q", TMPL_ORG], check=True)
open(os.path.join(TMPL_ORG, "objects/info/alternates"), "w").write(os.path.join(git_common, "objects") + "\n")

def commit_card(repo, parent_sha, ref_name, status_val, add_open_items=False, extra_parent=None):
    card_raw = subprocess.check_output(["git", "-C", repo, "cat-file", "blob", f"{parent_sha}:{CARD}"])
    cd = json.loads(card_raw.decode("utf-8"))
    k = [x for x in cd if x.startswith("V1_기록_봉인")][0]
    cd[k]["런"] = f"gbthv1_{RUN_ID}"; cd[k]["봉인_sha256"] = S1
    if status_val is not None: cd[k]["status"] = status_val
    elif "status" in cd[k]: del cd[k]["status"]
    new_card_blob = subprocess.check_output(
        ["git", "-C", repo, "hash-object", "-w", "--stdin"],
        input=json.dumps(cd, ensure_ascii=False, indent=2).encode("utf-8")
    ).decode().strip()
    idx = os.path.join(ROOT, "tmp_idx")
    if os.path.exists(idx): os.unlink(idx)
    env = dict(os.environ, GIT_INDEX_FILE=idx)
    subprocess.run(["git", "-C", repo, "read-tree", parent_sha], env=env, check=True)
    subprocess.run(["git", "-C", repo, "update-index", "--cacheinfo", f"100644,{new_card_blob},{CARD}"], env=env, check=True)
    if add_open_items:
        oi_raw = subprocess.check_output(["git", "-C", repo, "cat-file", "blob", f"{parent_sha}:kb/open_items.md"])
        oi_new = oi_raw + f"\n- test V1 seal {S1}\n".encode("utf-8")
        oi_blob = subprocess.check_output(["git", "-C", repo, "hash-object", "-w", "--stdin"], input=oi_new).decode().strip()
        subprocess.run(["git", "-C", repo, "update-index", "--cacheinfo", f"100644,{oi_blob},kb/open_items.md"], env=env, check=True)
    tree = subprocess.check_output(["git", "-C", repo, "write-tree"], env=env, text=True).strip()
    os.unlink(idx)
    cmd = ["git", "-C", repo, "-c", "user.name=tester", "-c", "user.email=t@example.invalid", "commit-tree", tree, "-p", parent_sha]
    if extra_parent: cmd += ["-p", extra_parent]
    cmd += ["-m", f"update card {ref_name}"]
    c = subprocess.check_output(cmd, text=True).strip()
    subprocess.run(["git", "-C", repo, "update-ref", ref_name, c], check=True)
    return c

evac_tip = commit_card(TMPL_ORG, EVAC_BASE, "refs/heads/claude/evac-2026-12-16", None)
friendly_ok = commit_card(TMPL_ORG, FRIENDLY_BASE, "refs/heads/claude/friendly-meitner-lldvar", None, add_open_items=True, extra_parent=evac_tip)
friendly_closed = commit_card(TMPL_ORG, FRIENDLY_BASE, "refs/heads/test_closed", "closed", add_open_items=True, extra_parent=evac_tip)
friendly_div = commit_card(TMPL_ORG, FRIENDLY_BASE, "refs/heads/test_div", None, add_open_items=True)

# Clone TMPL_WT once (using --shared -> super fast!)
TMPL_WT = os.path.join(ROOT, "tmpl_wt")
subprocess.run(["git", "clone", "-q", "--shared", "-b", "claude/evac-2026-12-16", TMPL_ORG, TMPL_WT], check=True)

def make_case(name, friendly_sha=friendly_ok, extra_run_log="", broken_progress_json=False, host_short="kgy"):
    cd = os.path.join(ROOT, name)
    home = os.path.join(cd, "home"); shim = os.path.join(cd, "bin"); org = os.path.join(cd, "origin.git")
    os.makedirs(home); os.makedirs(shim)
    shutil.copytree(TMPL_ORG, org)
    subprocess.run(["git", "-C", org, "update-ref", "refs/heads/claude/friendly-meitner-lldvar", friendly_sha], check=True)
    wt = os.path.join(home, "work/wt_gbth")
    os.makedirs(os.path.dirname(wt), exist_ok=True)
    shutil.copytree(TMPL_WT, wt)
    subprocess.run(["git", "-C", wt, "remote", "set-url", "origin", org], check=True)

    # Shims
    def wshim(nm, body):
        p = os.path.join(shim, nm); open(p, "w", encoding="utf-8").write(body); os.chmod(p, 0o755)
    wshim("id", '#!/bin/bash\nif [ "$1" = "-un" ]; then echo "testuser"; else exec /usr/bin/id "$@"; fi\n')
    wshim("hostname", f'#!/bin/bash\ncase "$1" in -s) echo "{host_short}";; -I) echo "192.0.2.10 2001:db8::10";; "") echo "{host_short}.example.invalid";; *) exit 1;; esac\n')
    wshim("getent", f'#!/bin/bash\nif [ "$1" = "passwd" ] && [ "$2" = "testuser" ]; then echo "testuser:x:1000:1000::{home}:/bin/bash"; else exec /usr/bin/getent "$@"; fi\n')
    wshim("tmux", '#!/bin/bash\nexit 1\n')
    wshim("sha256sum", f'''#!/usr/bin/env python3
import hashlib, subprocess, sys
if len(sys.argv) == 1:
    data = sys.stdin.buffer.read()
    if data == {VOID_SENTINEL!r}:
        print("{VOID_SHA}  -")
    else:
        print(hashlib.sha256(data).hexdigest() + "  -")
    sys.exit(0)
sys.exit(subprocess.call(["/usr/bin/sha256sum"] + sys.argv[1:]))
''')

    runs = os.path.join(home, "work/runs")
    os.makedirs(os.path.join(runs, VOID_ID, "out"), exist_ok=True)
    open(os.path.join(runs, VOID_ID, "out/v1_uma_energies.json"), "wb").write(VOID_SENTINEL)
    open(os.path.join(runs, VOID_ID, "done.txt"), "w").write("RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")

    jd = os.path.join(runs, f"gbthv1_{RUN_ID}")
    os.makedirs(os.path.join(jd, "out"), exist_ok=True)
    shutil.copytree(os.path.join(NEW_REPO, IN_SRC), os.path.join(jd, "in"))
    open(os.path.join(jd, "out/v1_uma_energies.json"), "wb").write(seal_bytes)
    open(os.path.join(jd, "out/v1_uma_energies.json.sha256"), "w").write(f"{S1}  v1_uma_energies.json\n")
    open(os.path.join(jd, "done.txt"), "w").write("RC=0 WALL_S=52 START=2026-12-21T06:30:48+0900 END=2026-12-21T06:31:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n")
    open(os.path.join(jd, "node.txt"), "w", encoding="utf-8").write(
        f"기계   공유 RTX 3090 한 장 (Slurm 없음 · tmux gbthv1)\n"
        f"0, NVIDIA GeForce RTX 3090, 550.54.14, 24576 MiB\n"
        f"MODE=v1-run PLANE=- CPU=4 HF_HUB_OFFLINE=1\n"
        f"python 3.11.15 · torch 2.8.0+cu128 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6\n"
        f"commit {SC} · 드라이버 sha256 {DRV_SHA}\n"
        f"실행기 sha256 {RUN_SHA}\n"
        f"코드 사본 sha256 목록 {CODE_SHA} (블록 핀 · 시작 직전 다시 대조)\n"
        f"체크포인트 ~/.cache/huggingface/hub/uma-s-1p1.pt · 1173759575 B · sha256 {CK} (원장 기준_체크포인트)\n"
        f"GPU 문턱 합계 ≤ 8000 MiB · 계산 프로세스마다 < 1024 MiB · 시작 때 ok\n"
        f"GPU 제한 갈래 (드라이버 직전) — 계산 프로세스 조회 막힘 (종료 1 · 'Process-level GPU information is restricted.') · ok\n"
        f"시작 2026-12-21T06:30:48+0900\n"
    )
    open(os.path.join(jd, "gates.txt"), "w", encoding="utf-8").write(
        "  홈     실제 경로 ✓\n"
        "  사본   tmux gbthv1 · 도는 θ V1 드라이버 · 실행기 · 봉인된 폴더 (무효 런 1 빼고) · 끝나지 않은 폴더 없음 ✓\n"
        f"  체크포인트 uma-s-1p1.pt 1 개 · 1173759575 B · sha256 {CK[:16]}… = 원장 ✓\n"
        "  GPU    제한 갈래 ✓ — RTX 3090 · 합계 100 / 24576 MiB → 표본 3 개\n"
        "— 코드 사본 (code/ · 핀 여섯 = 블록 핀)\n"
        "  tools/wad/run_gb_theta_uma_kgy.sh ✓\n"
    )
    open(os.path.join(jd, "chain.log"), "w", encoding="utf-8").write(
        f"[2026-12-21 06:30:48] 시작 — 검사 (판 · 체크포인트 · 홈 · GPU · 사본)\n"
        f"[2026-12-21 06:30:49] 코드 사본 code/ (핀 여섯 = 블록 핀 {CODE_SHA[:16]}…)\n"
        f"[2026-12-21 06:31:40] 끝 (봉인)\n"
    )
    open(os.path.join(jd, "run.log"), "w", encoding="utf-8").write(
        f"[06:31:10] v1 · 단일점 4/15 · 22 s\n"
        f"0%|▏▎▍▌▋▊▉█| 1/15\r100%|████████| 15/15\n"
        f"봉인 → {home}/work/runs/gbthv1_{RUN_ID}/out/v1_uma_energies.json · sha256 {S1}\n" + extra_run_log
    )
    open(os.path.join(jd, "preflight.log"), "w", encoding="utf-8").write(
        "preflight ✓ · 주 점 15 · 탐침 2 = 주 점 기하 (16_kp_d00p00→01_d00p00, 17_kp_d10p00→15_d10p00) · 단일점 15 · 넓이 · c · SHA256SUMS 대조 통과\n"
    )
    open(os.path.join(jd, "out/progress.txt"), "w", encoding="utf-8").write(
        f"mode=v1-run\nstage_order=s6:V1 단일점,seal:봉인\nstage.s6=끝\nstage.seal=끝\nsealed_sha256={S1}\nverdict=봉인 끝\n"
    )
    open(os.path.join(jd, "gpumem.csv"), "w").write("0, 2500\n0, 5700\n")
    open(os.path.join(jd, "gpu_ours.csv"), "w").write("ours, 2100\nours, [N/A]\n")
    open(os.path.join(jd, "gpu_util.csv"), "w").write("0, 61\n")
    open(os.path.join(jd, "out/progress.json"), "w").write(
        '{"job": "v1", "step": ' if broken_progress_json else json.dumps({"job": "v1", "step": 15, "wall_s": 50.1, "state": "single_points", "at": "06:31:39"})
    )
    env = {"HOME": home, "USER": "testuser", "PATH": shim + ":" + os.environ["PATH"], "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}
    return cd, home, wt, org, env

def run_block(script, env, cwd=None):
    p = subprocess.run(["bash", "-c", script], env=env, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return p.returncode, p.stdout, p.stderr

def parse_id_dg(stdout):
    m = re.search(r"ID=([0-9_]+)\s+DG=([0-9a-f]{64})", stdout)
    return (m.group(1), m.group(2)) if m else (None, None)

def run_41(env, rid, dg):
    script = f"ID={rid} DG={dg}\n" + NEW41
    p = subprocess.Popen(["bash", "-c", script], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    out = []; sent = False
    while True:
        l = p.stdout.readline()
        if not l: break
        out.append(l)
        if not sent and "여덟 글자 " in l:
            m = re.search(r"여덟 글자 ([0-9a-f]{8}) 를", l)
            p.stdin.write(m.group(1) + "\n"); p.stdin.flush(); sent = True
    p.stdin.close()
    err = p.stderr.read()
    return p.wait(), "".join(out), err

def show(tag, rc, out, err):
    key = [l.strip() for l in out.splitlines() if any(k in l for k in ("✓", "✅", "⛔", "origin 이 앞섰다", "== 안 보인", "U+", "JSON", "v1-judge", "→ push"))]
    print(f"  {tag}: rc={rc} | " + " | ".join(key[:4]))
    if err.strip(): print(f"    stderr: {err.strip()[:140]}")

print("\n=== CASE 1: Happy path — OLD §4 -> NEW §4-1 -> NEW §5 (real gb_theta_uma.py) ===")
cd1, h1, wt1, org1, env1 = make_case("c1_happy")
rc4, o4, e4 = run_block(OLD4, env1)
rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
assert rc4 == 0 and rid and dg, o4 + e4
rc41, o41, e41 = run_41(env1, rid, dg)
show("NEW §4-1", rc41, o41, e41)
assert rc41 == 0, o41 + e41
# Run NEW §5 on cloned friendly branch!
cl1 = os.path.join(cd1, "cloud_clone")
subprocess.run(["git", "clone", "-q", "--shared", "-b", "claude/friendly-meitner-lldvar", org1, cl1], check=True)
rc5, o5, e5 = run_block(f"ID={rid}; SHA={S1};\n" + NEW5, env1, cwd=cl1)
show("NEW §5 (expect ①+② pass, ③ v1-judge refuses synthetic seal)", rc5, o5, e5)
for l in o5.splitlines():
    if l.startswith(("==", "⛔")): print("   ", l[:120])

print("\n=== CASE 2: OLD §4 with ANSI ESC -> NEW §4-1 must BLOCK ===")
_, _, _, _, env2 = make_case("c2_ansi", extra_run_log="\x1b[31mwarn\x1b[0m\n")
rc4, o4, e4 = run_block(OLD4, env2); rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
if rc4 == 0:
    rc41, o41, e41 = run_41(env2, rid, dg); show("NEW §4-1", rc41, o41, e41)

print("\n=== CASE 3: OLD §4 with ZWSP U+200B -> NEW §4-1 must BLOCK ===")
_, _, _, _, env3 = make_case("c3_zwsp", extra_run_log="zero\u200bwidth\n")
rc4, o4, e4 = run_block(OLD4, env3); rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
if rc4 == 0:
    rc41, o41, e41 = run_41(env3, rid, dg); show("NEW §4-1", rc41, o41, e41)

print("\n=== CASE 4: OLD §4 with broken progress.json -> NEW §4-1 must BLOCK ===")
_, _, _, _, env4 = make_case("c4_badjson", broken_progress_json=True)
rc4, o4, e4 = run_block(OLD4, env4); rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
if rc4 == 0:
    rc41, o41, e41 = run_41(env4, rid, dg); show("NEW §4-1", rc41, o41, e41)

print("\n=== CASE 5: OLD §4 succeeds, friendly card status=closed -> NEW §4-1 must BLOCK ===")
_, _, _, _, env5 = make_case("c5_closed", friendly_sha=friendly_closed)
rc4, o4, e4 = run_block(OLD4, env5); rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
if rc4 == 0:
    rc41, o41, e41 = run_41(env5, rid, dg); show("NEW §4-1", rc41, o41, e41)

print("\n=== CASE 6: OLD §4 when evac diverged from friendly -> NEW §4-1 must BLOCK ===")
_, _, _, _, env6 = make_case("c6_diverge", friendly_sha=friendly_div)
rc4, o4, e4 = run_block(OLD4, env6); rid, dg = parse_id_dg(o4)
show("OLD §4", rc4, o4, e4)
if rc4 == 0:
    rc41, o41, e41 = run_41(env6, rid, dg); show("NEW §4-1", rc41, o41, e41)

print("\n=== CASE 7: NEW §4 (1957613ef) with hostname=kgy + 13 realistic files ===")
_, _, _, _, env7 = make_case("c7_new4_kgy", host_short="kgy")
rc4n, o4n, e4n = run_block(NEW4, env7); ridn, dgn = parse_id_dg(o4n)
show("NEW §4 (hostname=kgy)", rc4n, o4n, e4n)
if rc4n == 0:
    rc41n, o41n, e41n = run_41(env7, ridn, dgn); show("NEW §4-1", rc41n, o41n, e41n)