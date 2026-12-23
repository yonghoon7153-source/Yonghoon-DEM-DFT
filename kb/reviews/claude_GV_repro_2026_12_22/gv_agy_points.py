#!/usr/bin/env python3
"""GV · agy(⚑보조) 지적을 우리 자료로 다시 돌려 본다 — 문서에서 꺼낸 블록 글 그대로 (리뷰어 스크립트는 안 씀 · 주소는 문서용만).
사용: gv_agy_points.py <저장소 뿌리>   → 칸마다 '잡음 / 놓침' 과 바라는 값 · 끝 줄 '맞음 k/K'
못 하는 것: 블록을 끝까지 돌리지 않는다 (글자 검사 · 마지막 문 · 셸 머리만) — 끝까지 도는 것은 시험틀 · gv_push_after.sh."""
import json, os, re, subprocess, sys, tempfile
root = sys.argv[1]
S2 = open(os.path.join(root, "kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md"), encoding="utf-8").read()
TH = open(os.path.join(root, "kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md"), encoding="utf-8").read()
fence = lambda s: re.findall(r"^```bash\n(.*?)^```$", s, re.S | re.M)
C2, P2 = fence(S2)[:2]
T4 = fence(TH[TH.index("\n## 4. "):])[0]; T41 = fence(TH[TH.index("\n## 4-1. "):])[0]; T5 = fence(TH[TH.index("\n## 5. "):])[0]
good = tot = 0
def cell(name, got, want):
    global good, tot
    tot += 1; good += got == want
    print("  %s %-86s %s" % ("✓" if got == want else "✗", name, "잡음" if got else "지나감"))
def heredoc(b, f):
    return re.search(r'cat > "\$TMP/' + f + r"\" <<'PY' &&\n(.*?)\nPY\n", b, re.S).group(1)
def quoted(b, v):
    return re.search(r"^" + v + r"='(.*?)'$", b, re.S | re.M).group(1)
A8 = "2001:0db8:0000:0000:0000:0000:0000:0001"
HIT = ["peer node1.2001:db8::7", "peer node1.2001::7", "hosta.2001::7", "server0.fe80::1", "v6.::1", "x.::1", "2001:db8::1234cpu", "2001:db8::1234end", "2001:db8::1234err",
       "2001:db8::1234a", "2001:0db8:0:0:0:0:0:1234abc", "node" + A8, "cafe" + A8, "2001:db8::deadbeef", "2001:db8::1node", "[2001:db8::7]:22", "peer=2001:db8::7.conf", "FE80::1%eth0", "::ffff:192.0.2.1", "x2001::7"]
PASS = ["std::vector", "obj::add", "torch::jit::decode", "std::__cxx11::basic_string", "c10::Error", "12:34:56", "2026-12-23T01:05:47+0900", "f.f90:12:34: error", "v.7.4.1 starts", "at 1.0E-02: 3", "00:1a:2b:3c:4d:5e", "10:20:30:40"]
print("== ① 2 단계 글자 검사의 주소 (회수 rd.py · push lc.py)")
for lab, src in (("회수", heredoc(C2, "rd.py")), ("push", heredoc(P2, "lc.py"))):
    ns = {}
    exec(compile(src[:src.index("# ── 공통 끝")], lab, "exec"), ns)
    for s in HIT:
        cell("%s %r" % (lab, s), bool(ns["ip_hits"](s.encode(), [])), True)
    for s in PASS:
        cell("%s %r (주소 아님)" % (lab, s), bool(ns["ip_hits"](s.encode(), [])), False)
print("== ② θ 글자 검사 (RX scan · 진짜 부르는 꼴)")
HIT_T = HIT + ["ip" + A8, A8 + "z", "2001:db8::1z", "host::ffff:c000:0201", "peer_fe80::7", "ip192.0.2.1z"]
PASS_T = ["std::vector", "obj::add", "torch::jit::decode", "c10::Error", "c10d::TCPStore", "at::cuda::Device", "12:34:56", "2026-12-23T01:05:47+0900", "f.py:12:34: warning", "00:1a:2b:3c:4d:5e", "10:20:30:40"]
rx = quoted(T4, "RX")
print("  RX §4 = §4-1", rx == quoted(T41, "RX"))
with tempfile.TemporaryDirectory() as d:
    def scan(name, text):
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        r = subprocess.run([sys.executable, "-I", "-c", rx, "scan", "/home/alice", "/home/alice", "/home/alice", "alice alice", "hosta0 hosta0 hosta0", "192.0.2.99", p], capture_output=True, text=True)
        os.remove(p)
        if r.returncode not in (0, 1):
            print(r.stdout, r.stderr[-300:]); sys.exit(2)
        return r.returncode == 1
    for s in HIT_T:
        cell("run.log %r" % s, scan("run.log", s + "\n"), True)
    cell("progress.json 안 %r" % ("ip" + A8), scan("progress.json", json.dumps({"peer": "ip" + A8})), True)
    for s in PASS_T:
        cell("run.log %r (주소 아님)" % s, scan("run.log", s + "\n"), False)
print("== ③ 마지막 문 (GV) 의 JSON · 이름 규칙")
def gate(gv, nmr, vwr, files):
    with tempfile.TemporaryDirectory() as d:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}; env.update(GIT_CONFIG_NOSYSTEM="1", HOME=d)
        g = lambda *a: subprocess.run(("git", "-C", d) + a, env=env, check=True, capture_output=True, text=True).stdout.strip()
        g("init", "-q"); os.makedirs(d + "/f")
        import hashlib
        for n, t in files.items():
            open(d + "/f/" + n, "w", encoding="utf-8").write(t)
        open(d + "/f/RAW_SHA256SUMS", "w").write("".join("%s  %s\n" % (hashlib.sha256(t.encode()).hexdigest(), n) for n, t in sorted(files.items())))
        g("add", "-A", "f"); g("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "x")
        r = subprocess.run([sys.executable, "-I", "-c", gv, d, g("rev-parse", "HEAD"), "f", nmr, vwr], env=env, capture_output=True, text=True)
        return r.returncode != 0
print("  GV 네 자리 같음", len({quoted(b, "GV") for b in (C2, P2, T4, T41)}) == 1)
for lab, b, js, log in (("2 단계", P2, "manifest.json", "chain.log"), ("θ", T41, "progress.json", "chain.log")):
    gv, line = quoted(b, "GV"), re.search(r"^NMR='(.*?)'; VWR='(.*?)'$", b, re.M)
    n, v = line.group(1), line.group(2)
    base = {log: "a\n"}
    cell(lab + " 맞는 JSON", gate(gv, n, v, dict(base, **{js: '{"x": 1, "y": {"x": 2}}'})), False)
    cell(lab + " JSON 배열", gate(gv, n, v, dict(base, **{js: '[1, 2]'})), False)
    for t in ('{"x": NaN}', '{"x": Infinity}', '{"x": 1, "x": 2}', '{"a": [{"k": 1, "k": 1}]}', '"freeform text"', '3', 'null'):
        cell("%s %s = %s" % (lab, js, t), gate(gv, n, v, dict(base, **{js: t})), True)
gv, line = quoted(P2, "GV"), re.search(r"^NMR='(.*?)'; VWR='(.*?)'$", P2, re.M)
n, v = line.group(1), line.group(2)
print("  NMR 회수 = push", re.search(r"^NMR=.*$", C2, re.M).group(0) == re.search(r"^NMR=.*$", P2, re.M).group(0))
for f in ("notes.json", "people.csv", "01_x.in.incomplete_20261223_010101", "01_x.tainted.incomplete_20261223_010101", "resume.json"):
    cell("2 단계 이름 %s" % f, gate(gv, n, v, {"chain.log": "a\n", f: "{}"}), True)
for f in ("manifest.json", "gpumem.csv", "01_x.in", "01_x.out.incomplete_20261223_010101", "01_x.err.incomplete_20261223_010101", "01_x.receipt.incomplete_20261223_010101", "01_x.postcheck", "01_x.tainted", "node.txt", "R0.txt", "collect_1.txt", "SHA256SUMS", "exit_stop.log"):
    cell("2 단계 이름 %s (쓰는 이름)" % f, gate(gv, n, v, {"chain.log": "a\n", f: "{}"}), False)
print("== ④ 셸 머리가 물려받은 GIT_CONFIG_GLOBAL · SYSTEM · NOSYSTEM 을 푸나 (블록 다섯)")
for lab, b in (("2 단계 회수", C2), ("2 단계 push", P2), ("θ §4", T4), ("θ §4-1", T41), ("θ §5", T5)):
    m = re.search(r"\{ unset (?:-v )?GLOBIGNORE .*?\|\| \{", b).group(0)[2:-5].replace(" 2>/dev/null", "")
    r = subprocess.run(["bash", "-c", m + '; echo "${GIT_CONFIG_GLOBAL-}${GIT_CONFIG_SYSTEM-}${GIT_CONFIG_NOSYSTEM-}"'], env={"PATH": os.environ["PATH"], "HOME": "/", "GIT_CONFIG_GLOBAL": "/x/evil", "GIT_CONFIG_SYSTEM": "/x/evil2", "GIT_CONFIG_NOSYSTEM": "1"}, capture_output=True, text=True)
    cell(lab, r.stdout.strip() == "" and r.returncode == 0, True)
print("== ⑤ 여러 줄 J · D · EXP (꼴 검사)")
for lab, b, var, val in (("2 단계 회수 J", C2, "J", "412183\nfoo"), ("2 단계 push J", P2, "J", "412183\nfoo"), ("2 단계 push D", P2, "D", "a" * 64 + "\nfoo")):
    m = re.search(r"&& \{ ((?:printf '%s\\n' \"\$" + var + r"\" \| grep -qxE '[^']*')|(?:\[\[ \$" + var + r" =~ [^ ]* \]\])) \|\|", b).group(1)
    r = subprocess.run(["bash", "-c", m], env={"PATH": os.environ["PATH"], var: val})
    cell(lab, r.returncode != 0, True)
print("== ⑥ 옛 $USER — 회수 글자 검사가 진짜 계정 (id -un) 을 보나")
for lab, b in (("2 단계 회수", C2), ("2 단계 push", P2)):
    m = re.search(r"[ {]((?:U=\$\{USER:-\$\(id -un(?: 2>/dev/null)?\)\})|(?:U=\$\(id -un 2>/dev/null\)(?: \|\| U=\$\{USER:-\})?))", b).group(1)
    r = subprocess.run(["bash", "-c", "id() { echo realacct; }; " + m + '; echo "$U"'], env={"PATH": os.environ["PATH"], "USER": "staleuser"}, capture_output=True, text=True)
    cell(lab, "realacct" in r.stdout, True)
print("맞음 %d/%d" % (good, tot))
sys.exit(good != tot)
