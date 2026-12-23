#!/usr/bin/env python3
"""test_zn_day1_block.py — gabia 블록 (kb/projects/zn_step0_gabia_block_2026_12_23.md) 을 문서에서 뽑아 가짜 집에서 돌려 본다.
  --hit2 를 주면 hit2 판 (kb/projects/zn_step0_hit2_block_2026_12_23.md 의 붙이는 한 줄 → tools/zn/start_zn_hit2.sh) 을 같은 경우들로 돌린다.

  python3 tools/zn/test_zn_day1_block.py            (전부 + 도구 넷의 자체 시험 · 진짜 tmux 가 있어야 한다)
  python3 tools/zn/test_zn_day1_block.py 이름 …      (고른 것만)
  python3 tools/zn/test_zn_day1_block.py --show 이름  (그 자리의 화면을 그대로 찍는다)
  python3 tools/zn/test_zn_day1_block.py --hit2 [이름 …]   (hit2 판 · 가짜 ssh 로 ORCA 를 옮기는 것부터)

가짜 집: `/data/` 를 임시 폴더로 바꾼다 — 작은 git 저장소 (가지 이름 같음) · 사용자가 고쳐 둔 메인 폴더 · GPU 체인 흉내 tmux 세션 ·
  가짜 ORCA (tools/zn/fake_orca.py) · 가짜 ldd · mpirun. tmux 서버는 이 시험 전용 폴더 (TMUX_TMPDIR) 에 띄우고 그것만 닫는다.
⛔ 못 하는 것: 진짜 ORCA 의 문법 · 속도 · 메모리, 진짜 git 서버의 인증, gabia 의 셸 설정은 모른다.
"""
import hashlib
import json
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import zn_orca as z  # noqa: E402

DOC = os.environ.get("ZN_BLOCK_DOC") or os.path.join(REPO, "kb", "projects", "zn_step0_gabia_block_2026_12_23.md")      # 변이 시험만 다른 문서를 준다
SETDIR = "db/inputs/zn_binder_cluster_2026_12_23"
CARD = "db/properties/zn_binder_cluster_estimand_2026_12_23.json"
BR = "claude/friendly-meitner-lldvar"
HIT2 = "--hit2" in sys.argv
if HIT2:
    DOC = os.environ.get("ZN_BLOCK_DOC") or os.path.join(REPO, "kb", "projects", "zn_step0_hit2_block_2026_12_23.md")
URL = "https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT"
OK = BAD = 0
SHOW = False
SCREENS = []          # 시험이 본 화면 전부 — 문서의 '멈췄을 때' 표가 옮긴 글과 맞댄다


def chk(c, m):
    global OK, BAD
    print(("  ⭕ " if c else "  ⛔ ") + m, flush=True)
    OK, BAD = (OK + 1, BAD) if c else (OK, BAD + 1)


def fences():
    return re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)


def sh(cmd, cwd=None, env=None, check=True):
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, shell=isinstance(cmd, str), timeout=300)
    if check and p.returncode:
        raise RuntimeError(f"{cmd}: {p.stdout}")
    return p.stdout


class Home:
    def __init__(self, T, name, **env):
        self.root = os.path.join(T, name); self.name = name
        for d in ("data/work/runs", "home", "tmux"):
            os.makedirs(os.path.join(self.root, d))
        self.origin = os.path.join(self.root, "origin.git"); self.src = os.path.join(self.root, "src"); self.main = os.path.join(self.root, "data/work/repo")
        self.W = os.path.join(self.root, "data/work/wt_zn_day1"); self.R = os.path.join(self.root, "data/work/runs/zn_binder_cluster_2026_12_23")
        g = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith(("OMPI", "FAKE_", "ZN_", "GIT_", "TMUX"))}, **g, "HOME": os.path.join(self.root, "home"),
                    "TMUX_TMPDIR": os.path.join(self.root, "tmux"), "LANG": "C.UTF-8", "ZN_ORCA_TEST_HOST": "cores=10,load=1.0,mem=40000,disk=100", "FAKE_ORCA_CYCLES": "2",
                    "FAKE_ORCA_LOG": os.path.join(self.root, "orca_calls.log"), **env}
        z.fake_install(os.path.join(self.root, "data/apps"))
        self.env["PATH"] = os.path.join(self.root, "data/apps/bin") + os.pathsep + os.environ["PATH"]
        sh(["git", "init", "-q", "--bare", "-b", BR, self.origin], env=self.env); sh(["git", "init", "-q", "-b", BR, self.src], env=self.env)
        for rel in ("tools/zn", "tools/sdcp/orca_mpi_env.sh", SETDIR, CARD):
            a, b = os.path.join(REPO, rel), os.path.join(self.src, rel)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            shutil.copytree(a, b, ignore=shutil.ignore_patterns("__pycache__")) if os.path.isdir(a) else shutil.copy(a, b)
        self.ledger("active", "ratified")                                    # 지어낸 원장 — 진짜 원장은 읽지 않는다
        self.put("db/properties/other.json", "{}\n"); self.put("README.md", "one\n"); self.put("litdb/figures/big.txt", "x\n" * 50); self.put("kb/note.md", "v1\n")
        self.push("start")
        sh(["git", "clone", "-q", self.origin, self.main], env=self.env)
        with open(os.path.join(self.main, "README.md"), "a") as f:          # 사용자가 고쳐 둔 줄 — 블록이 건드리면 안 된다
            f.write("user edit\n")
        self.block = fences()[0].replace("/data/", self.root + "/data/"); self.watch = fences()[1].strip().replace("/data/", self.root + "/data/")
        if HIT2:
            self.hit2()
        self.tm("new-session", "-d", "-s", "b2o3_chain", "sleep 900")          # 이미 도는 tmux 서버 · 남의 세션

    def exe(self, rel, text):
        p = os.path.join(self.root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
        os.chmod(p, 0o755)

    def hit2(self):
        """hit2 — 저장소 사본 없음 · ORCA 와 MPI 는 다른 기계 (가짜 ssh) 의 ~/apps 에 있다 · ldd · mpirun 은 가짜."""
        home = self.env["HOME"]; self.W = os.path.join(home, "work/zn_day1_repo"); self.R = os.path.join(home, "work/runs/zn_binder_cluster_2026_12_23")
        for k in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            sh(["git", "-C", self.origin, "config", k, "true"], env=self.env)
        far = os.path.join(self.root, "far/apps"); os.makedirs(far)
        os.rename(os.path.join(self.root, "data/apps/orca-6.1.1"), os.path.join(far, "orca-6.1.1"))
        mpirun = "#!/bin/sh\ncase \" $* \" in *' --version '*) echo 'mpirun (Open MPI) 4.1.6';; *) echo rank0; echo rank1;; esac\n"
        self.exe("far/apps/openmpi-4.1.6/bin/mpirun", mpirun); self.exe("far/apps/openmpi-4.1.6/lib/libmpi.so.40", "")
        self.exe("bin/ssh", f"#!/bin/sh\n[ \"$1\" = kgy@test ] || {{ echo 'ssh: no such host' >&2; exit 255; }}\nshift; HOME={self.root}/far exec sh -c \"$*\"\n")
        self.exe("data/apps/bin/ldd", "#!/bin/sh\nfor l in $(echo \"$LD_LIBRARY_PATH\" | tr ':' ' '); do [ -e $l/BROKEN ] && { echo '\tlibhwloc.so.15 => not found'; exit 0; }; [ -e $l/libmpi.so.40 ] && { echo \"\tlibmpi.so.40 => $l/libmpi.so.40 (0x1)\"; exit 0; }; done; echo '\tlibmpi.so.40 => not found'\n")
        self.exe("bin/curl", f"#!/bin/sh\necho curl >> {self.root}/curl.log; while [ $# -gt 0 ]; do [ \"$1\" = -o ] && o=$2; shift; done; [ -e {self.root}/mm ] || exit 22; cp {self.root}/mm $o\n")
        self.env["PATH"] = os.path.join(self.root, "bin") + os.pathsep + self.env["PATH"]
        fs = [x.strip().replace(URL, "file://" + self.origin).replace("<kgy 주소>", "kgy@test") for x in fences()]
        self.block, self.watch, self.collect = fs

    def put(self, rel, text):
        p = os.path.join(self.src, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)

    def ledger(self, state, rat=None):
        d = {"id": z.DECISION, "decision_state": state, "card_sha256": z.sha(os.path.join(self.src, CARD)), **({"ratification": {"state": rat}} if rat else {})}
        self.put("db/governance/decisions.json", json.dumps({"decisions": [{"id": "D-other", "decision_state": "active"}, d]}))

    def push(self, msg):
        sh(["git", "add", "-A"], self.src, self.env); sh(["git", "commit", "-q", "-m", msg], self.src, self.env); sh(["git", "push", "-q", self.origin, f"HEAD:{BR}"], self.src, self.env)

    def tm(self, *a, check=True):
        return sh(["tmux", *a], env=self.env, check=check)

    def alive(self, s="zn_day1"):
        return subprocess.run(["tmux", "has-session", "-t", "=" + s], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0

    def setenv(self, **k):
        for a, b in k.items():
            self.env[a] = b; self.tm("set-environment", "-g", a, b)

    def paste(self, block=None, wait=None):
        b = block or self.block
        if wait and HIT2:
            b = b.replace("bash $W/.git/start_zn_hit2.sh", f"sed -i 's/seq 36/seq {wait}/' $W/.git/start_zn_hit2.sh && bash $W/.git/start_zn_hit2.sh")
        elif wait:
            b = b.replace("seq 36", f"seq {wait}")
        p = subprocess.run(["bash", "-c", b], cwd=os.path.join(self.root, "home"), env=self.env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=400)
        o = p.stdout.replace(self.root, ""); SCREENS.append(o)
        if SHOW:
            print("─" * 30, self.name, "─" * 30); print(o)
        return o

    def screen(self):
        m = re.fullmatch(r"watch -n 30 '(.*)'", self.watch)
        o = sh(["sh", "-c", m.group(1)], cwd="/", env={**self.env, "COLUMNS": "170"}).replace(self.root, ""); SCREENS.append(o)
        if SHOW:
            print("·" * 30, "watch", "·" * 30); print(o)
        return o

    def until(self, f, t=90):
        t0 = time.time()
        while time.time() - t0 < t:
            if f():
                return True
            time.sleep(0.3)
        return False

    def calls(self):
        p = self.env["FAKE_ORCA_LOG"]
        return [ln.split()[0] for ln in open(p)] if os.path.exists(p) else []

    def has(self, rel):
        return os.path.exists(os.path.join(self.R, rel))

    def untouched(self):
        if HIT2:
            return self.alive("b2o3_chain")
        return sh(["git", "status", "--porcelain"], self.main, self.env).strip() == "M README.md" and self.alive("b2o3_chain")

    def close(self):
        subprocess.run(["tmux", "kill-server"], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def collected(H):
    """hit2 만 — 끝난 뒤 '결과 올리기' 한 줄: 가지에 새 폴더 하나 · 그 사본을 우리 도구가 똑같이 읽는다."""
    before = sh(["git", "rev-parse", BR], H.origin, H.env).strip(); o = H.paste(H.collect)
    chk("✅ 올렸다" in o and "⛔" not in o and o.count("판정: 통과") == 2 and "── 1 단계 판정" in o and "· 가린 곳" in o, "올리기: 한 줄로 끝까지 · 판정이 화면에 나온다")
    C = os.path.join(H.root, "check"); sh(["git", "clone", "-q", H.origin, C], env=H.env); D = os.path.join(C, "db/raw/zn_binder_cluster_2026_12_23"); runs = os.listdir(D)
    chk(len(runs) == 1 and sh(["git", "diff", "--name-status", before, "HEAD"], C, H.env).count("\n") == sum(len(f) for _, _, f in os.walk(D)) and sh(["git", "rev-parse", "HEAD~1"], C, H.env).strip() == before, "올리기: 가지 끝 판 위에 새 폴더 하나만")
    up = os.path.join(D, runs[0]); texts = [open(os.path.join(b, f), encoding="utf-8").read() for b, _, fs in os.walk(up) for f in fs]
    chk(not any(H.root in x for x in texts) and any("~/apps/orca-6.1.1/orca" in x for x in texts), "올리기: 홈 폴더 이름이 어디에도 없다")
    same = []
    for s in ("0", "1"):
        p = subprocess.run([sys.executable, os.path.join(C, "tools/zn/zn_orca.py"), "judge", os.path.join(C, SETDIR), "--work", up, "--step", s], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=H.env)
        same.append(p.returncode == 0 and open(os.path.join(H.R, f"VERDICT_{s}.txt"), encoding="utf-8").read().strip().split("\n")[0] in p.stdout)
    chk(all(same), f"올리기: 저장소 사본을 다시 판정해도 같은 판정이다 {same}")
    o = H.paste(H.collect); chk("이미 올라가 있다" in o and "⛔" not in o, "올리기: 다시 붙이면 아무것도 안 올린다")
    p = os.path.join(H.src, "tools/zn/zn_collect.py"); t = open(p, encoding="utf-8").read()
    sh(["git", "pull", "-q", "--rebase", H.origin, BR], H.src, H.env); H.put("tools/zn/zn_collect.py", t + "# changed\n"); H.push("touch collect"); o = H.paste(H.collect)
    chk("FAILED" in o and "== ①" not in o and "화면을 그대로" in o, "⛔음성: 올리기 도구가 줄의 지문과 다르면 부르지 않는다"); H.put("tools/zn/zn_collect.py", t); H.push("back")


def t_normal(H):
    H.tm("new-session", "-d", "-s", "zn_day1x", "sleep 900")            # 이름이 비슷한 남의 세션
    o = H.paste()
    chk("== 끝" in o and "⛔" not in o and "CPU ORCA" in (o.split("== ①")[0] if HIT2 else o.split("\n")[0]), "보통: 첫 줄이 CPU ORCA 라고 말하고 멈춤 없이 끝난다 (비슷한 이름의 세션이 있어도)")
    chk(H.until(lambda: H.has("END.txt")) and H.has("VERDICT_0.txt") and H.has("VERDICT_1.txt") and len(H.calls()) == 22, f"보통: 프로브 → 0 단계 → 1 단계 · 잡 {len(H.calls())} 개")
    chk(all("self,vader" in ln for ln in open(H.env["FAKE_ORCA_LOG"])), "보통: 모든 ORCA 가 self,vader 로 불렸다")
    chk(H.untouched(), "보통: 메인 폴더의 사용자 고침 · 남의 tmux 세션이 그대로다")
    chk(sorted(os.listdir(H.W)) == [".git", "db", "tools"] and os.listdir(os.path.join(H.W, "db/properties")) == [os.path.basename(CARD)] and os.listdir(os.path.join(H.W, "db/governance")) == ["decisions.json"], "보통: worktree 에 필요한 것만 풀렸다")
    chk(sh(["git", "diff", "--cached", "--name-only"], H.W, H.env).strip() == "", "보통: 색인이 HEAD 와 같다 (나중에 여기서 커밋해도 다른 파일이 지워지지 않는다)")
    s = H.screen()
    chk("[끝] 1 단계 9/9" in s and "판정: 통과" in s and "tmux     zn_day1 없음" in s, "보통: watch 줄이 끝난 화면을 보여 준다")
    if HIT2:
        collected(H)
    n = len(H.calls()); H.put("kb/note.md", "v2\n"); H.push("other work"); o = H.paste()
    chk("다 끝나 있다" in o and len(H.calls()) == n and "⛔" not in o and "other work" in o, "다시 붙임: 가지가 앞으로 가도 받아지고 · 끝난 잡은 다시 안 돈다")


def t_second(H):
    H.setenv(FAKE_ORCA_SLEEP="0.4", FAKE_ORCA_CYCLES="3")
    o = H.paste()
    chk("== 끝 — 돌고 있다" in o and H.alive(), "도는 중: 블록이 프로브까지 지켜보고 빠져나온다")
    s = H.screen(); pid = json.load(open(os.path.join(H.R, "RUNNER.json")))["pid"]
    chk("러너     도는 중" in s and "[진행]" in s and "zn_day1 살아 있음" in s and "CPU      ORCA" in s, "도는 중: watch 화면")
    if HIT2:
        o = H.paste(H.collect); chk("아직 돌고 있다" in o and "== ②" not in o and "✅" not in o and H.alive(), "⛔음성: 도는 중에 결과 올리기를 붙이면 아무것도 안 올리고 계산은 그대로 돈다")
    head = sh(["git", "rev-parse", "HEAD"], H.W, H.env); H.put("kb/note.md", "v3\n"); H.push("moved"); o = H.paste()
    chk("이미 있다" in o and "== ②" not in o and sh(["git", "rev-parse", "HEAD"], H.W, H.env) == head and json.load(open(os.path.join(H.R, "RUNNER.json")))["pid"] == pid, "⛔음성: 도는 중에 또 붙이면 아무것도 안 바꾸고 물러난다")
    # 일부러 세우기 → 다시 붙이기
    done = [j for j in H.calls() if H.has(f"{j}/receipt.json") and json.load(open(os.path.join(H.R, j, "receipt.json")))["state"] == "done"]
    H.tm("kill-session", "-t", "=zn_day1")
    chk(H.until(lambda: H.has("STOPPED.txt")) and "신호" in open(os.path.join(H.R, "STOPPED.txt")).read() and not H.has(".lock"), "세우기: 세션을 닫으면 러너가 ORCA 를 끄고 까닭을 적는다")
    left = [p for p in os.listdir("/proc") if p.isdigit() and H.root.encode() in (open(f"/proc/{p}/cmdline", "rb").read() if os.path.exists(f"/proc/{p}/cmdline") else b"") and b"fake_orca" in open(f"/proc/{p}/cmdline", "rb").read()]
    chk(not left and H.untouched(), "세우기: 남은 ORCA 가 없고 남의 세션은 그대로다")
    H.setenv(FAKE_ORCA_SLEEP="0", FAKE_ORCA_CYCLES="2"); n = H.calls(); o = H.paste()
    ok = H.until(lambda: H.has("END.txt")); again = H.calls()[len(n):]
    chk(ok and "== 끝" in o and not set(done) & set(again) and len(set(H.calls())) == 22, f"다시 붙임: 끝난 {len(done)} 잡은 그대로 · 꺼진 잡부터 이어 돈다")


def t_syntax(H):
    o = H.paste()
    chk("프로브가 멈췄다" in o and "입력 문법" in o and "⛔ 러너가 멈췄다" in o and "화면을 그대로" in o and not H.alive(), "⛔음성: SMD 문법이 안 되면 멈추고 까닭이 블록 화면에 나온다")
    chk(not any(c.startswith("zn_") for c in H.calls()) and "UNRECOGNIZED" in o, "⛔음성: 아연 잡은 하나도 안 돌았고 ORCA 의 말이 보인다")
    s = H.screen(); chk("러너     멈춤" in s and "프로브가 멈췄다" in s, "⛔음성: watch 화면도 멈춘 까닭을 보여 준다")


def t_nohess(H):
    o = H.paste()
    chk("NUMHESS 를 smd 로" in o and not any(c.startswith("zn_") for c in H.calls()), "⛔음성: SMD 해석 헤시안이 안 되면 멈추고 바꿀 낱말을 말한다")
    H.setenv(FAKE_ORCA_PLAN=""); b = "export NUMHESS=smd; " + H.block if HIT2 else H.block.replace("NUMHESS=none", "NUMHESS=smd"); o = H.paste(b)
    chk(b != H.block and H.until(lambda: H.has("END.txt")) and json.load(open(os.path.join(H.R, "zn_w6_r2_smd", "receipt.json")))["numhess"] == "smd", "NUMHESS=smd 로 바꿔 붙이면 이어 돈다")


def t_killed(H):
    o = H.paste(); H.until(lambda: H.has("STOPPED.txt"))
    chk("중간에 꺼졌다" in open(os.path.join(H.R, "STOPPED.txt")).read() and not H.has("zn_w5_r2_gas"), "⛔음성: 도는 잡이 꺼지면 멈추고 다음 잡으로 안 간다")
    H.setenv(FAKE_ORCA_PLAN=""); o = H.paste()
    chk("RETRY=1" in o and "⛔ 러너가 멈췄다" in o, "⛔음성: 그대로 다시 붙이면 멈춘 잡을 몰래 다시 돌리지 않는다")
    o = H.paste("export RETRY=1; " + H.block if HIT2 else H.block.replace("RETRY=0", "RETRY=1"))
    chk(H.until(lambda: H.has("END.txt")) and H.has("zn_w6_r2_gas.failed_1"), "RETRY=1 이면 앞 폴더를 옆에 두고 다시 돈다")


def t_busy(H):
    o = H.paste()
    chk("기계가 바쁘다" in o and "⛔ 러너가 멈췄다" in o and not H.calls() and not H.alive(), "⛔음성: 기계가 바쁘면 아무것도 시작하지 않고 그렇다고 말한다")


def t_version(H):
    o = H.paste()
    chk("ORCA 판이 6.0.0" in o and H.calls() == ["h2o_r2_gas"], "⛔음성: ORCA 판이 다르면 첫 프로브에서 멈춘다")


def t_judge(H):
    H.paste(); H.until(lambda: H.has("STOPPED.txt"))
    chk("0 단계 판정: 멈춤" in open(os.path.join(H.R, "STOPPED.txt")).read() and not H.has("zn_w6_b3g_smd"), "⛔음성: 0 단계가 기준을 벗어나면 1 단계를 열지 않는다")
    s = H.screen(); chk("[벗어남]" in s, "⛔음성: 벗어난 줄이 watch 화면에 보인다")


def t_approve(H):
    H.ledger("proposed"); H.push("not yet"); o = H.paste()
    chk("카드가 아직 비준되지 않았다 (원장: proposed)" in o and "== ④" not in o and not H.alive() and not H.calls() and not os.path.exists(H.R), "⛔음성: 비준 전이면 아무것도 시작하지 않고 그렇다고 말한다")
    H.ledger("active", "ratified"); H.push("approved"); o = H.paste()
    chk("비준 확인" in o and "== 끝" in o and H.until(lambda: H.has("END.txt")), "비준이 원장에 올라간 뒤 다시 붙이면 돈다")
    with open(os.path.join(H.src, CARD), "a") as f:
        f.write(" ")
    H.push("card touched"); n = len(H.calls()); o = H.paste()
    chk("비준한 판과 다르다" in o and "== ④" not in o and len(H.calls()) == n, "⛔음성: 비준한 뒤 카드가 바뀌면 시작하지 않는다")


def t_judge1(H):
    H.paste(); H.until(lambda: H.has("STOPPED.txt")); s = H.screen()
    chk("1 단계 판정: 멈춤" in s and H.has("VERDICT_0.txt") and not H.has("END.txt"), "⛔음성: 문헌 값을 못 되살리면 1 단계에서 멈춤으로 끝난다")


def t_mpi(H):
    H.paste(); H.until(lambda: H.has("STOPPED.txt")); s = H.screen()
    chk("MPI (병렬 통신) 오류" in s and not H.has("zn_w6_r2_cpcm"), "⛔음성: 전송층 오류로 죽으면 멈추고 그 까닭을 말한다")


def quotes():
    """문서의 '멈췄을 때' 표 첫 칸이 옮긴 화면 글 (`…` 는 사이에 다른 글이 있다는 뜻)."""
    t = open(DOC, encoding="utf-8").read().split("## 멈췄을 때")[1].split("\n## ")[0]
    return [q for ln in t.split("\n") if ln.startswith("| ") and not ln.startswith(("| 화면 글", "|---")) for q in re.findall(r"`([^`]+)`", ln.split(" | ")[0])]


def seen(q):
    return any(re.search(".*".join(re.escape(x.strip()) for x in q.split("…") if x.strip()), s) for s in SCREENS)


def t_tamper(H):
    p = os.path.join(H.src, SETDIR, "inputs", "zn_w6_r2_gas.inp")
    with open(p, "a") as f:
        f.write("# changed\n")
    H.push("touch input"); o = H.paste()
    chk("바뀌었다" in o and "== ④" not in o and not H.alive() and not H.calls(), "⛔음성: 봉인된 입력이 바뀌어 있으면 시작하지 않는다")


def t_tool(H):
    with open(os.path.join(H.src, "tools/zn/zn_orca.py"), "a") as f:
        f.write("# changed\n")
    H.push("touch tool"); o = H.paste()
    chk("tools/zn/zn_orca.py: FAILED" in o and "== ④" not in o and not H.alive(), "⛔음성: 도구가 블록의 지문과 다르면 시작하지 않는다")


def t_orphan(H):
    H.setenv(FAKE_ORCA_SLEEP="1.5", FAKE_ORCA_CYCLES="3"); H.paste(wait=1)
    b = json.load(open(os.path.join(H.R, "RUNNER.json"))); H.until(lambda: json.load(open(os.path.join(H.R, "RUNNER.json"))).get("job_sid")); b = json.load(open(os.path.join(H.R, "RUNNER.json")))
    os.kill(b["pid"], signal.SIGSTOP); os.kill(b["pid"], signal.SIGKILL)          # 러너만 죽는다 (이 시험이 띄운 것)
    H.until(lambda: not H.alive()); s = H.screen(); o = H.paste()
    chk("사라짐" in s, "⛔음성: 러너만 사라지면 watch 가 '사라짐' 이라고 말한다")
    chk("아직 돈다" in o and "kill " in o and "⛔ 러너가 멈췄다" in o, "⛔음성: 남은 ORCA 가 있으면 새로 시작하지 않고 끄는 줄을 알려 준다")
    H.until(lambda: not z.session_pids(b["job_sid"])); H.setenv(FAKE_ORCA_SLEEP="0", FAKE_ORCA_CYCLES="2"); H.paste()
    chk(H.until(lambda: H.has("END.txt")), "그 ORCA 가 끝난 뒤 다시 붙이면 이어 돈다")


def t_nofetch(H):
    sh(["git", "fetch", "-q", "origin"], H.main, H.env)                     # 앞서 받아 둔 옛 FETCH_HEAD 가 있어도 그것으로 시작하면 안 된다
    os.rename(H.origin, H.origin + ".gone"); o = H.paste()
    if HIT2:
        chk("== ①" not in o and "화면을 그대로" in o and not H.alive() and not os.path.exists(os.path.join(H.W, "tools")), "⛔음성: 받기가 안 되면 거기서 멈춘다"); return
    chk("== ②" in o and "== ③" not in o and "화면을 그대로" in o and not H.alive() and not os.path.exists(H.W), "⛔음성: 받기가 안 되면 거기서 멈춘다")


def t_pty(H):
    """사람이 붙이는 꼴 — 대화형 bash · 붙여넣기 (bracketed paste) · 뒤에 watch 줄까지."""
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(os.path.join(H.root, "home")); os.execvpe("bash", ["bash", "--norc", "-i"], {**H.env, "PS1": "$ ", "TERM": "xterm"})
    buf = b""

    def rd(t, pat=None):
        nonlocal buf
        t0 = time.time()
        while time.time() - t0 < t:
            if select.select([fd], [], [], 0.2)[0]:
                try:
                    buf += os.read(fd, 65536)
                except OSError:
                    return False
            if pat and re.search(pat, buf.decode("utf-8", "replace")):
                return True
        return False
    rd(1.5); buf = b""
    data = b"\x1b[200~" + H.block.rstrip("\n").encode() + b"\x1b[201~\n"
    for i in range(0, len(data), 512):
        os.write(fd, data[i:i + 512]); rd(0.02)
    a = rd(60, r"\n== 끝 — [^\n]*\r?\n|\n⛔ [^\n]*화면을 그대로")
    o = buf.decode("utf-8", "replace")
    chk(a and "\n== 끝 — " in o and "event not found" not in o and "syntax error" not in o, "사람처럼 붙이기: 대화형 셸에 붙여도 그대로 돈다")
    os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); os.close(fd)
    chk(H.until(lambda: H.has("END.txt")), "사람처럼 붙이기: 창을 닫아도 계산은 이어진다")


def t_copy(H):
    """hit2 만 — ORCA 옮기기."""
    ap = os.path.join(H.env["HOME"], "apps"); far = os.path.join(H.root, "far/apps")
    os.rename(far + "/openmpi-4.1.6", far + "/x"); o = H.paste()
    chk("== ①" not in o and "화면을 그대로" in o and not H.alive() and not os.path.exists(ap + "/orca-6.1.1") and not os.path.exists(H.R), "⛔음성: 저쪽에 폴더가 하나라도 없으면 반만 옮긴 채로 시작하지 않는다")
    os.rename(far + "/x", far + "/openmpi-4.1.6"); o = H.paste()
    chk("✅ ORCA 옮김" in o and "== 끝" in o and sorted(os.listdir(ap)) == ["openmpi-4.1.6", "orca-6.1.1"] and "/apps/openmpi-4.1.6 (랭크 둘 시험 ✓)" in o and H.until(lambda: H.has("END.txt")), "다시 붙이면 옮기고 바로 시작한다 (남은 임시 폴더 없음)")
    chk(json.load(open(os.path.join(H.R, "zn_w6_r2_gas", "receipt.json")))["mpi"]["mpirun"] == ap + "/openmpi-4.1.6/bin/mpirun", "러너가 고른 mpirun = 옮겨 온 것")
    os.rename(far, far + ".gone"); o = H.paste()
    chk("다 끝나 있다" in o and "ORCA 옮김" not in o, "다시 붙일 때는 ORCA 를 또 옮기지 않는다 (비밀번호도 안 묻는다)")


def t_nossh(H):
    H.block = H.block.replace("kgy@test", "kgy@wrong"); o = H.paste()
    chk("no such host" in o and "== ①" not in o and "화면을 그대로" in o and not H.alive() and not os.path.exists(H.R), "⛔음성: ORCA 를 못 옮기면 시작하지 않는다")


def t_mpifall(H):
    home = H.env["HOME"]; open(os.path.join(H.root, "far/apps/openmpi-4.1.6/lib/BROKEN"), "w").close(); o = H.paste()
    chk("안 쓴다: ~/apps/openmpi-4.1.6 — 빠진 라이브러리 libhwloc.so.15" in o and "MPI 를 못 받았다" in o and "== ④" not in o and not H.alive(), "⛔음성: 옮겨 온 MPI 가 안 맞고 새로 받기도 안 되면 멈춘다")
    with open(os.path.join(H.root, "mm"), "w") as f:
        f.write("#!/bin/sh\necho not the pinned file\n")
    o = H.paste(); chk("MPI 를 못 받았다" in o and not os.path.exists(os.path.join(home, "apps/openmpi-4.1.6-conda")) and not H.alive(), "⛔음성: 받은 파일의 지문이 다르면 실행하지 않는다")
    want = hashlib.sha256(open(os.path.join(H.root, "mm"), "rb").read()).hexdigest()
    mk = ("#!/bin/sh\nwhile [ $# -gt 0 ]; do [ \"$1\" = -p ] && p=$2; shift; done\nmkdir -p $p/bin $p/lib; : > $p/lib/libmpi.so.40; cp " + os.path.join(home, "apps/openmpi-4.1.6/bin/mpirun") + " $p/bin/\n")
    with open(os.path.join(H.root, "mm"), "w") as f:
        f.write(mk)
    s = os.path.join(H.src, "tools/zn/start_zn_hit2.sh"); t = open(s, encoding="utf-8").read(); a = hashlib.sha256(t.encode()).hexdigest()
    t = re.sub(r"(?m)^MM_SHA=.*$", "MM_SHA=" + hashlib.sha256(mk.encode()).hexdigest(), t); H.put("tools/zn/start_zn_hit2.sh", t); H.push("test pin")
    o = H.paste(H.block.replace(a, hashlib.sha256(t.encode()).hexdigest()))
    chk(want not in t and "MPI 를 새로 받는다" in o and "/apps/openmpi-4.1.6-conda (랭크 둘 시험 ✓)" in o and H.until(lambda: H.has("END.txt")), "옮겨 온 MPI 가 안 맞으면 새로 받아 그것으로 돈다")


def t_script(H):
    p = os.path.join(H.src, "tools/zn/start_zn_hit2.sh")
    with open(p, "a") as f:
        f.write("# changed\n")
    H.push("touch script"); o = H.paste()
    chk("FAILED" in o and "== ①" not in o and "화면을 그대로" in o and not H.alive(), "⛔음성: 시작 스크립트가 줄의 지문과 다르면 부르지 않는다")


CASES = {"보통": (t_normal, {}), "둘째": (t_second, {}), "문법": (t_syntax, {"FAKE_ORCA_PLAN": "h2o_r2_smd=syntax"}), "헤시안": (t_nohess, {"FAKE_ORCA_PLAN": "h2o_r2_smd=nohess"}),
         "꺼짐": (t_killed, {"FAKE_ORCA_PLAN": "zn_w6_r2_gas=killself"}), "바쁨": (t_busy, {"ZN_ORCA_TEST_HOST": "cores=10,load=7.5,mem=40000,disk=100"}), "판": (t_version, {"FAKE_ORCA_PLAN": "*=oldver"}),
         "판정": (t_judge, {"FAKE_ORCA_SHIFT": "d1_gas=0.30"}), "판정1": (t_judge1, {"FAKE_ORCA_SHIFT": "pr=0.30"}), "통신": (t_mpi, {"FAKE_ORCA_PLAN": "zn_w6_r2_smd=mpi"}), "비준": (t_approve, {}), "입력": (t_tamper, {}), "도구": (t_tool, {}), "고아": (t_orphan, {}), "받기": (t_nofetch, {}), "붙이기": (t_pty, {})}
if HIT2:
    CASES.update({"옮기기": (t_copy, {}), "못옮김": (t_nossh, {}), "MPI": (t_mpifall, {}), "스크립트": (t_script, {})})


def main():
    global SHOW
    a = [x for x in sys.argv[1:] if x not in ("--show", "--hit2")]; SHOW = "--show" in sys.argv
    if not shutil.which("tmux"):
        print("⛔ tmux 가 없다"); return 2
    fs = fences()
    if HIT2:
        st = open(os.path.join(HERE, "start_zn_hit2.sh"), encoding="utf-8").read(); fp = hashlib.sha256(st.encode()).hexdigest()
        cfp = hashlib.sha256(open(os.path.join(HERE, "zn_collect.py"), "rb").read()).hexdigest()
        chk(len(fs) == 3 and fp in fs[0] and cfp in fs[2] and all(x.strip().count("\n") == 0 for x in fs), f"문서: 붙이는 것 셋이 다 한 줄 · 올리기 도구의 지문 = 줄 ({cfp[:16]}) · 시작 스크립트의 지문 = 줄 ({fp[:16]})")
        chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 and "git push" not in x and "pkill" not in x for x in (*fs, st)) and not re.search(r"\d+\.\d+\.\d+\.\d+", open(DOC, encoding="utf-8").read() + st), "블록: 문법 · push · pkill 없음 · 주소 없음")
    else:
        fp = hashlib.sha256(fs[0].encode()).hexdigest()[:16]
        chk(len(fs) == 2 and fp in open(DOC, encoding="utf-8").read(), f"문서의 지문 = 블록 ({fp})")
        chk(subprocess.run(["bash", "-n", "-c", fs[0]]).returncode == 0 and "git push" not in fs[0] and "pkill" not in fs[0] and "\t" not in fs[0], "블록: 문법 · push · pkill 없음")
    T = tempfile.mkdtemp(prefix="zn_blk_")
    try:
        for k, (f, env) in CASES.items():
            if a and k not in a:
                continue
            H = Home(T, {n: f"c{i}" for i, n in enumerate(CASES)}[k], **env)
            try:
                f(H)
            finally:
                H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)
    if not a:                                                               # 표는 전부 돌렸을 때만 맞댄다 (화면이 다 모여야 한다)
        q = quotes(); lost = [x for x in q if not seen(x)]
        chk(len(q) >= 9 and not lost and not seen("이 글은 어느 화면에도 없다"), f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 다 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
        for ex, t in ((sys.executable, "zn_orca.py"), (sys.executable, "zn_starts.py"), (sys.executable, "zn_draw.py"), ("bash", "watch_zn_gabia.sh")):    # 러너를 고치고 옆 도구의 시험을 안 돌리는 일을 막는다
            p = subprocess.run([ex, os.path.join(HERE, t), "--selftest"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900)
            chk(p.returncode == 0, f"도구 자체 시험: {t} — {(p.stdout.strip().splitlines() or ['출력 없음'])[-1].strip()}")
    print(f"  test_zn_day1_block: ⭕ {OK} · ⛔ {BAD}")
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
