#!/usr/bin/env python3
"""test_start_zn_kgy.py — kgy 의 두 줄 (점검 · 이어 돌리기 · kb/projects/zn_step0_kgy_block_2026_12_23.md → tools/zn/start_zn_kgy.sh) 을 문서에서 뽑아 가짜 집에서 돌려 본다.

  python3 tools/zn/test_start_zn_kgy.py [이름 …]      (진짜 tmux 가 있어야 한다)
  python3 tools/zn/test_start_zn_kgy.py --show 이름    (화면을 그대로 찍는다)
  python3 tools/zn/test_start_zn_kgy.py --mutate       (시작 스크립트의 검사를 하나씩 꺼 보고 빨강이 되는지)
  ZN_TEST_OLD_GIT=<git 2.25.1 설치 폴더> python3 …      (붙이는 줄만 그 옛 git 으로 · 파일 열기 한도 256 — kgy 는 우분투 20.04 라 git 이 2.25 다. 12-23 첫 줄은 새 git 으로만 시험해서 놓쳤다)

진짜인 것: 저장소에 올린 hit2 결과 · 도구 · 봉인 입력 · 카드. 가짜인 것: ORCA · MPI · ldd · 결정 원장 · git 서버 (폴더) · 집.
시험 도구는 test_zn_day1_block.py 의 가짜 집을 그대로 쓴다.
⛔ 못 하는 것: 진짜 kgy 의 셸 · MPI · 속도 · 메모리는 모른다. 1 단계 판정 값은 진짜 결과와 가짜 출력이 섞여서 아무 뜻이 없다 (끝까지 가는지만 본다).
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
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "--hit2"]                  # 가짜 집을 '저장소 사본이 없는 기계' 꼴로
sys.path.insert(0, HERE)
import test_zn_day1_block as t0  # noqa: E402

DOC = os.path.join(REPO, "kb/projects/zn_step0_kgy_block_2026_12_23.md")
SCRIPT = os.path.join(HERE, "start_zn_kgy.sh")
RAW = re.search(r"SRC=(\S+);", open(SCRIPT, encoding="utf-8").read()).group(1)
OLD = os.environ.get("ZN_TEST_OLD_GIT")
PROBE = ["h2o_r2_gas", "h2o_r2_smd", "h2o_b3g_smd", "h2o_r2_cpcm", "i2_r2_smd18"]
TODO = ["zn_w5_pr_mono2_b3g_smd", "acetate_r2_smd", "zn_w5_ac_mono_r2_smd", "zn_w5_ac_mono2_r2_smd", "zn_w5_ac_chel_r2_smd", "zn_w5_ac_mono_out_r2_smd"]
chk = t0.chk


def hit2_e(shift=None):
    """가짜 ORCA 가 낼 에너지 — 올린 hit2 결과의 수에 1e-9 를 더한 것 (다른 CPU 흉내). shift = {잡: 더 옮길 Eh}"""
    return ",".join(f"{j}={json.load(open(os.path.join(REPO, RAW, j, 'receipt.json'), encoding='utf-8'))['summary']['E'] + 1e-9 + (shift or {}).get(j, 0):.12f}" for j in PROBE)


class Kgy(t0.Home):
    def __init__(self, T, name, script=None, **env):
        super().__init__(T, name, **env)
        home = self.env["HOME"]; ap = os.path.join(home, "apps")
        os.rename(os.path.join(self.root, "far/apps"), ap)                # ORCA 와 MPI 는 처음부터 이 기계에 있다
        shutil.copytree(os.path.join(REPO, RAW), os.path.join(self.src, RAW))
        self.main = os.path.join(home, "Yonghoon-DEM-DFT"); self.lld = os.path.join(home, "lldvar")          # kgy: 큰 사본 하나와 거기 딸린 작업 폴더 (.git 이 파일이다)
        t0.sh(["git", "clone", "-q", self.origin, self.main], env=self.env); t0.sh(["git", "worktree", "add", "-q", "--detach", self.lld, "HEAD"], self.main, self.env)
        for d in (self.main, self.lld):
            with open(os.path.join(d, "README.md"), "a") as f:            # 사용자가 고쳐 둔 줄
                f.write("user edit\n")
        self.head0 = self.heads()
        fs = re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)
        self.check, self.block, self.watch, self.halt = [x.strip() for x in fs]
        if script is not None:                                            # 변이 — 줄의 지문도 같이 바꾼다
            old, new = (hashlib.sha256(x).hexdigest() for x in (open(SCRIPT, "rb").read(), script.encode()))
            self.put("tools/zn/start_zn_kgy.sh", script); self.check, self.block = (x.replace(old, new) for x in (self.check, self.block))
        self.push("with raw")

    def heads(self):
        return [t0.sh(["git", "rev-parse", "HEAD"], d, self.env) + t0.sh(["git", "status", "--porcelain"], d, self.env) + t0.sh(["git", "rev-parse", "--is-shallow-repository"], d, self.env) for d in (self.main, self.lld)]

    def paste(self, block=None, wait=None):
        pre = f"export PATH={OLD}/bin:$PATH GIT_EXEC_PATH={OLD}/libexec/git-core; unset GIT_CONFIG_COUNT; ulimit -n 256; " if OLD else ""
        return super().paste(pre + (block or self.block))

    def untouched(self):
        """남의 tmux 세션 · 큰 사본과 ~/lldvar 의 판 · 사용자가 고쳐 둔 파일 · 얕은 사본으로 안 바뀌었나."""
        return self.alive("b2o3_chain") and self.heads() == self.head0

    def packs(self):
        return len([x for x in os.listdir(os.path.join(self.W, ".git/objects/pack")) if x.endswith(".pack")])

    def checks(self):
        d = os.path.dirname(self.R); return sorted(x for x in (os.listdir(d) if os.path.isdir(d) else []) if x.startswith("zn_kgy_check_"))

    def repin(self, rel, text):
        """시작 스크립트는 그대로 두고 다른 파일만 바꾼다."""
        self.put(rel, text); self.push("touch " + rel)


def t_check(H):
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check)
    chk(o.split("\n")[0].startswith("검사용 (CPU ORCA") and "✅ kgy 점검 통과" in o and "⛔ 여기까지" not in o, "점검: 첫 줄이 검사용이라고 말하고 끝까지 간다")
    chk(H.calls() == PROBE and o.count("   같다  ") == 5 and "양쪽 다 읽기에서 멈춤 (열화학 절을 못 읽었다)" in o and "1.0e-09 Eh (기준 1e-06)" in o, "점검: 물 넷 · I2 만 돌고 다섯 다 hit2 와 같다")
    chk(len(H.checks()) == 1 and not os.path.exists(H.R) and not H.alive() and H.untouched(), "점검: 계산 폴더 · tmux 를 안 만들고 사용자의 사본과 고친 파일은 그대로다")
    cfg = t0.sh(["git", "config", "-l", "--local"], H.W, H.env); chk("promisor" not in cfg and "partial" not in cfg and "remote.origin.url=" + H.origin in cfg and H.packs() <= 3, f"점검: 사본에 파일 내용이 다 있고 (꾸러미 {H.packs()}) 원격은 GitHub 자리다")
    H.put("kb/note.md", "v8\n"); H.push("moved on"); o = H.paste(H.check)
    chk("✅ kgy 점검 통과" in o and "moved on" in o and "새로 만들었다" not in o and len(H.checks()) == 2, "점검 다시: 있는 사본으로 새 판을 받고 새 폴더에서 다시 본다")
    H.setenv(FAKE_ORCA_E="", FAKE_ORCA_PLAN=""); n = len(H.calls()); o = H.paste(); H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt"))
    chk("가져온 잡 16" in o and H.calls()[n:] == TODO, "점검 뒤 이어 돌리기: 같은 사본으로 남은 여섯이 돈다")


def t_other(H):
    H.setenv(FAKE_ORCA_E=hit2_e({"h2o_b3g_smd": 3e-6}), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check)
    chk("⛔ 다르다 h2o_b3g_smd" in o and "hit2 와 다르다" in o and "✅" not in o and o.count("   같다  ") == 4, "⛔음성: 하나라도 에너지가 3e-6 Eh 다르면 통과가 아니다")
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN=""); o = H.paste(H.check)
    chk("⛔ 다르다 i2_r2_smd18" in o and "끝난 꼴이 다르다" in o and "✅" not in o, "⛔음성: 끝난 꼴이 hit2 와 다르면 통과가 아니다")
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="h2o_r2_smd=scf"); o = H.paste(H.check)
    chk("ORCA 점검이 멈췄다" in o and "✅" not in o and "== ④" not in o, "⛔음성: 물 계산이 안 되면 맞대기 전에 멈춘다")


def t_half(H):
    """12-23 첫 줄이 kgy 에 남긴 것 — 파일 내용을 빼고 받은 사본."""
    os.makedirs(os.path.dirname(H.W)); t0.sh(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--single-branch", "-b", t0.BR, "file://" + H.origin, H.W], env=H.env)
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check); side = [x for x in os.listdir(os.path.dirname(H.W)) if ".blobless_" in x]
    chk("✅ kgy 점검 통과" in o and "옆으로 옮겼다" in o and len(side) == 1 and "promisor" not in t0.sh(["git", "config", "-l", "--local"], H.W, H.env), "만들다 만 사본: 옆으로 옮기고 새로 만든다 (지우지 않는다)")
    t0.sh(["git", "config", "remote.origin.promisor", "true"], H.main, H.env); t0.sh(["git", "config", "remote.origin.partialclonefilter", "blob:none"], H.main, H.env); n = len(H.calls()); o = H.paste(H.check)
    chk("파일 내용을 빼고 받은 사본이다" in o and "✅" not in o and len(H.calls()) == n, "⛔음성: ~/lldvar 도 그런 사본이면 멈춘다")


def t_guard(H):
    H.tm("new-session", "-d", "-s", "zn_day1", "sleep 900"); o = H.paste(H.check)
    chk("tmux zn_day1 가 이미 있다" in o and "== ①" not in o and not os.path.exists(H.W) and not H.calls() and H.alive(), "⛔음성: Zn 계산이 돌고 있으면 점검도 사본을 안 건드린다"); H.tm("kill-session", "-t", "=zn_day1")
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=6.5,mem=26000,disk=100"); o = H.paste(H.check); chk("기계가 바쁘다" in o and "지금 CPU 를 쓰는 것: " in o and "✅" not in o and not H.calls(), "⛔음성: 기계가 바쁘면 점검도 안 돌고 무엇이 쓰는지 보여 준다")
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=1.0,mem=26000,disk=100"); H.repin(t0.SETDIR + "/SHA256SUMS", open(os.path.join(H.src, t0.SETDIR, "SHA256SUMS"), encoding="utf-8").read() + "\n"); o = H.paste(H.check)
    chk("지문이나 비준이 안 맞는다" in o and "✅" not in o and not H.calls(), "⛔음성: 봉인 목록이 hit2 와 다르면 점검도 안 돈다")
    H.repin(t0.SETDIR + "/SHA256SUMS", open(os.path.join(REPO, t0.SETDIR, "SHA256SUMS"), encoding="utf-8").read()); H.repin("tools/zn/zn_orca.py", open(os.path.join(H.src, "tools/zn/zn_orca.py"), encoding="utf-8").read() + "# changed\n"); o = H.paste(H.check)
    chk("tools/zn/zn_orca.py: FAILED" in o and "지문이나 비준이 안 맞는다" in o and "✅" not in o and not H.calls(), "⛔음성: 러너가 hit2 의 것과 다르면 점검도 안 돈다")


def t_shared(H):
    """12-23 kgy 의 실제 상태 — 코어 여덟 · 부하 3.4 (다른 계정의 잡)."""
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=3.4,mem=49000,disk=100", FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check)
    np_ = {json.load(open(os.path.join(os.path.dirname(H.R), H.checks()[0], j, "receipt.json"), encoding="utf-8"))["np"] for j in PROBE} if H.calls() == PROBE else None
    chk("✅ kgy 점검 통과" in o and np_ == {3}, f"나눠 쓰는 기계: 남는 코어 셋으로 점검이 끝까지 간다 (랭크 {np_})")
    n = len(H.calls()); o = H.paste(); chk("기계가 바쁘다" in o and len(H.calls()) == n and not H.alive(), "⛔음성: 이어 돌리기는 남는 코어가 넷이 안 되면 시작하지 않는다")


def t_mpi(H):
    a = H.env["HOME"] + "/apps/"; shutil.copytree(a + "openmpi-4.1.6", a + "other"); p = os.path.join(H.root, "data/apps/bin/ldd"); s = open(p).read()
    with open(p, "w") as f:                                               # ldd 가 다른 자리의 libmpi 를 가리킨다
        f.write(s.replace("#!/bin/sh\n", f"#!/bin/sh\necho '\tlibmpi.so.40 => {a}other/lib/libmpi.so.40 (0x1)'; exit 0\n"))
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check)
    chk("다른 MPI 로 돌았다" in o and "✅" not in o, "⛔음성: 에너지가 같아도 다른 MPI 로 돌았으면 통과가 아니다")


def t_normal(H):
    o = H.paste(); H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt"))
    chk("CPU ORCA" in o.split("\n")[0] and "kgy" in o.split("\n")[0], "보통: 첫 줄이 CPU ORCA · kgy 라고 말한다")
    chk("가져온 잡 16 (끝 15 · 멈춤 1) · 처음부터 다시 돌 잡 1 (zn_w5_pr_mono2_b3g_smd)" in o and "== ④" in o, "보통: hit2 결과 열여섯을 가져오고 꺼진 잡만 처음부터 돌린다")
    log = open(os.path.join(H.R, "runner.log"), encoding="utf-8").read()
    chk(H.calls() == TODO, f"보통: 남은 여섯만 · 차례대로 돈다 ({len(H.calls())})")
    chk(log.count("이미 끝남") == 15 and "멈춘 잡    i2_r2_smd18" in log and "0 단계 판정" in log and "판정: 통과" in log.split("══ 1 단계")[0], "보통: 끝난 열다섯은 다시 안 돌고 0 단계는 가져온 결과로 통과한다")
    chk(H.has("END.txt") or "1 단계 판정" in open(os.path.join(H.R, "STOPPED.txt"), encoding="utf-8").read(), "보통: 1 단계 판정까지 간다 (값은 가짜라 뜻이 없다)")
    r = json.load(open(os.path.join(H.R, "zn_w6_r2_gas/receipt.json"), encoding="utf-8")); n = json.load(open(os.path.join(H.R, TODO[0], "receipt.json"), encoding="utf-8"))
    chk(r["seeded"]["from"] == os.path.basename(RAW) and "seeded" not in n and n["mpi"]["mpirun"] == H.env["HOME"] + "/apps/openmpi-4.1.6/bin/mpirun", "보통: 가져온 잡과 여기서 돈 잡을 영수증으로 가른다 · 이 기계의 MPI 를 쓴다")
    s = H.screen(); chk("프로브 4/5" in s and "0 단계 8/8" in s and "1 단계 9/9" in s, "보통: watch 줄이 이어진 표를 보여 준다")
    chk(H.untouched(), "보통: 남의 tmux 세션이 그대로다")


def t_stop(H):
    H.setenv(FAKE_ORCA_SLEEP="1.0", FAKE_ORCA_CYCLES="4"); o = H.paste()
    chk("돌고 있다" in o and H.alive(), "도는 중: 시작하고 빠져나온다")
    n = H.calls(); tip = t0.sh(["git", "rev-parse", "HEAD"], H.W, H.env); H.repin("kb/note.md", "v9\n"); o = H.paste()
    chk("tmux zn_day1 가 이미 있다" in o and "계산 폴더" not in o and "== ④" not in o and H.calls()[:len(n)] == n and t0.sh(["git", "rev-parse", "HEAD"], H.W, H.env) == tip, "⛔음성: 도는 중에 또 붙이면 도구도 안 건드리고 물러난다")
    o = H.paste(H.halt); chk("✅ 멈췄다" in o and not H.alive() and H.has("STOPPED.txt") and not H.has(".lock"), "세우는 줄: 멈추고 그렇다고 말한다")
    H.setenv(FAKE_ORCA_SLEEP="0", FAKE_ORCA_CYCLES="2"); done = [j for j in TODO if H.has(f"{j}/receipt.json") and json.load(open(os.path.join(H.R, j, "receipt.json")))["state"] == "done"]; n = len(H.calls()); o = H.paste()
    H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt")); again = H.calls()[n:]
    chk("이미 있다 — 그대로 이어 간다" in o and "가져온 잡" not in o and not set(done) & set(again) and set(H.calls()) == set(TODO), f"다시 붙임: 폴더를 다시 만들지 않고 꺼진 잡부터 이어 돈다 (끝나 있던 {len(done)})")


def t_noorca(H):
    os.rename(H.env["HOME"] + "/apps/orca-6.1.1", H.env["HOME"] + "/apps/x"); o = H.paste()
    chk("ORCA 가 없다" in o and "화면을 그대로" in o and not os.path.exists(H.R) and not H.alive(), "⛔음성: ORCA 가 없으면 폴더도 안 만든다")
    o = H.paste(H.check); chk("ORCA 가 없다" in o and "✅" not in o and not H.checks(), "⛔음성: 점검도 ORCA 가 없으면 멈춘다")


def t_raw(H):
    k = RAW + "/zn_w6_r2_gas/zn_w6_r2_gas.out"; t = open(os.path.join(H.src, k), encoding="utf-8").read(); H.repin(k, t + "\n"); o = H.paste()
    chk("올린 파일이 지문과 다르다" in o and "hit2 결과를 못 가져왔다" in o and not os.path.exists(H.R) and not H.calls(), "⛔음성: 저장소의 결과가 바뀌어 있으면 시작하지 않는다")


def t_resealed(H):
    k = RAW + "/zn_w6_r2_gas/zn_w6_r2_gas.out"; p = os.path.join(H.src, k); t = open(p, encoding="utf-8").read() + "\n"; a = hashlib.sha256(open(p, "rb").read()).hexdigest()
    s = open(os.path.join(H.src, RAW, "SHA256SUMS"), encoding="utf-8").read(); H.put(k, t); H.repin(RAW + "/SHA256SUMS", s.replace(a, hashlib.sha256(t.encode()).hexdigest())); o = H.paste()
    chk("기대한 것과 다르다" in o and not os.path.exists(H.R) and not H.calls(), "⛔음성: 지문 목록까지 맞춰 고쳐도 폴더 지문에서 걸린다")
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.paste(H.check); chk("기대한 것과 다르다" in o and "✅" not in o, "⛔음성: 점검도 바뀐 hit2 결과와는 안 맞댄다")


def t_tools(H):
    for rel, why in (("tools/zn/zn_seed.py", "가져오기 도구"), ("tools/zn/start_zn_hit2.sh", "시작 스크립트")):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.repin(rel, t + "# changed\n"); o = H.paste()
        chk("FAILED" in o and "아는 것과 다르다" in o and not os.path.exists(H.R) and not H.calls(), f"⛔음성: {why} 가 바뀌어 있으면 시작하지 않는다"); H.repin(rel, t)


def t_line(H):
    t = open(os.path.join(H.src, "tools/zn/start_zn_kgy.sh"), encoding="utf-8").read(); H.repin("tools/zn/start_zn_kgy.sh", t + "# changed\n"); o = H.paste()
    chk("FAILED" in o and "CPU ORCA" not in o and "화면을 그대로" in o and not os.path.exists(H.R), "⛔음성: 이 스크립트가 줄의 지문과 다르면 부르지 않는다")
    o = H.paste(H.check); chk("FAILED" in o and "검사용" not in o and "화면을 그대로" in o and not H.calls(), "⛔음성: 점검 줄도 지문이 다르면 부르지 않는다")
    os.rename(H.origin, H.origin + ".gone"); o = H.paste(); chk("CPU ORCA" not in o and "화면을 그대로" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_busy(H):
    o = H.paste(); chk("기계가 바쁘다" in o and not H.calls() and not H.alive() and H.has("zn_w6_r2_gas"), "⛔음성: 기계가 바쁘면 시작하지 않는다")
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=1.0,mem=26000,disk=100"); H.paste(); H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt"))
    r = json.load(open(os.path.join(H.R, TODO[0], "receipt.json"), encoding="utf-8")); chk(H.calls() == TODO and r["np"] == 6, f"한가해진 뒤 다시 붙이면 이어 돈다 · 코어 여덟에서 랭크 {r['np']}")


def t_pty(H):
    """사람이 붙이는 꼴 — 여기서는 1 단계 판정까지 가면 끝까지 간 것으로 친다 (진짜 결과와 가짜 출력이 섞여 판정 값은 뜻이 없다)."""
    has = H.has
    H.has = lambda rel: has(rel) or (rel == "END.txt" and has("STOPPED.txt") and "1 단계 판정" in open(os.path.join(H.R, "STOPPED.txt"), encoding="utf-8").read())
    t0.t_pty(H); chk(H.calls() == TODO, "사람처럼 붙이기: 남은 여섯이 다 돌았다")


def t_pty_check(H):
    """점검 줄을 사람이 붙이는 꼴 — 대화형 bash · 붙여넣기 (bracketed paste)."""
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); pid, fd = pty.fork()
    if pid == 0:
        os.chdir(H.env["HOME"]); os.execvpe("bash", ["bash", "--norc", "-i"], {**H.env, "PS1": "$ ", "TERM": "xterm"})
    buf, t1, sent = b"", time.time(), False
    while time.time() - t1 < 60 and not re.search(rb"\n(\xe2\x9c\x85 kgy|\xe2\x9b\x94 \xec\x97\xac\xea\xb8\xb0)[^\n]*\n", buf):      # '✅ kgy …' 나 '⛔ 여기 …' 가 줄 머리에 나올 때까지
        if select.select([fd], [], [], 0.2)[0]:
            try:
                buf += os.read(fd, 65536)
            except OSError:
                break
        if not sent and time.time() - t1 > 1.0:
            data = b"\x1b[200~" + H.check.encode() + b"\x1b[201~\n"; sent = True; buf = b""
            for i in range(0, len(data), 512):
                os.write(fd, data[i:i + 512]); time.sleep(0.02)
    os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0); os.close(fd); o = buf.decode("utf-8", "replace")
    chk("\n✅ kgy 점검 통과" in o and "event not found" not in o and "syntax error" not in o and H.calls() == PROBE, "점검 줄을 사람처럼 붙이기: 대화형 셸에 붙여도 그대로 돈다")


CASES = {"점검": (t_check, {}), "점검사람처럼": (t_pty_check, {}), "점검다름": (t_other, {}), "만들다만사본": (t_half, {}), "점검막기": (t_guard, {}), "점검나눠쓰기": (t_shared, {}), "점검MPI": (t_mpi, {}), "보통": (t_normal, {}), "세우기": (t_stop, {}), "ORCA없음": (t_noorca, {}), "결과바뀜": (t_raw, {}), "목록까지": (t_resealed, {}), "도구": (t_tools, {}), "줄": (t_line, {}),
         "바쁨": (t_busy, {"ZN_ORCA_TEST_HOST": "cores=8,load=6.5,mem=26000,disk=100"}), "사람처럼": (t_pty, {"FAKE_ORCA_SLEEP": "0.8", "FAKE_ORCA_CYCLES": "3"})}
MUT = {
    "이미 도나": ('tmux has-session -t "=zn_day1" 2>/dev/null && stop', 'false && stop', ["세우기"]),
    "이미 도나 (점검)": ('tmux has-session -t "=zn_day1" 2>/dev/null && stop', '[ "${RUN:-0}" = 1 ] && tmux has-session -t "=zn_day1" 2>/dev/null && stop', ["점검막기"]),
    "ORCA": ('[ -x "$O/orca" ] || stop', 'true || stop', ["ORCA없음"]),
    "~/lldvar 도 빈 사본": ('blobless "$M" && stop', 'false && stop', ["만들다만사본"]),
    "만들다 만 사본": ('if [ -e "$W" ] && blobless "$W"; then', 'if false; then', ["만들다만사본"]),
    "원격 자리": ('git -C "$W" remote set-url origin "$(git -C "$M" remote get-url origin)" && ', '', ["점검"]),
    "새 판 받기": ('git -C "$W" fetch -q origin "$B" ||', 'git -C "$W" fetch -q origin "$B~1" ||', ["점검"]),
    "점검: 지문 · 비준": ('sha256sum -c --quiet .git/zn_pins && ', '', ["점검막기"]),
    "점검: ORCA 멈춤": (' --min_np 2 ) || stop', ' --min_np 2 ) || echo', ["점검다름"]),
    "점검: 맞대기": (' --jobs "$JOBS" --want "$WANT" || stop', ' --jobs "$JOBS" --want "$WANT" || echo', ["점검다름"]),
    "점검: 맞댈 잡 목록": (',i2_r2_smd18\n', '\n', ["점검"]),
    "점검: 프로브만": (' --stages probe --min_np 2 )', ' --min_np 2 )', ["점검"]),
    "점검: 코어 문턱": (' --min_np 2 )', ' )', ["점검나눠쓰기"]),
    "점검: MPI 자리": (' = "$P/bin/mpirun" ] || stop', ' = "$P/bin/mpirun" ] || echo', ["점검MPI"]),
    "가져오기 도구 지문": ('"$SEED  $W/tools/zn/zn_seed.py" ', '', ["도구"]),
    "시작 스크립트 지문": (' "$START  $W/tools/zn/start_zn_hit2.sh"', '', ["도구"]),
    "폴더 지문": (' --work "$R" --want "$WANT"', ' --work "$R"', ["목록까지"]),
    "점검: 폴더 지문": (' --jobs "$JOBS" --want "$WANT"', ' --jobs "$JOBS"', ["목록까지"]),
    "가져오기 실패": (' || stop "hit2 결과를 못 가져왔다 — 시작하지 않았다"', '', ["결과바뀜"]),
    "있는 폴더": ('if [ -e "$R" ]; then', 'if false; then', ["세우기"]),
    "결과 풀기": (' db/governance/decisions.json "$SRC" || stop', ' db/governance/decisions.json || stop', ["보통"]),
    "이어 돌리기 갈래": ('if [ "${RUN:-0}" = 1 ]; then\n  if [ -e "$R" ]', 'if true; then\n  if [ -e "$R" ]', ["점검"]),
}


def run(names, script=None):
    T = tempfile.mkdtemp(prefix="zn_kgy_")
    try:
        for i, (k, (f, env)) in enumerate(CASES.items()):
            if names and k not in names:
                continue
            H = Kgy(T, f"k{i}", script, **env)
            try:
                f(H)
            except Exception as x:                                       # 변이가 시험을 깨뜨린 것도 빨강이다
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(x).__name__} {str(x)[:120]}")
            finally:
                H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def main():
    if not shutil.which("tmux"):
        print("⛔ tmux 가 없다"); return 2
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]
    src = open(SCRIPT, encoding="utf-8").read()
    if "--mutate" in ARGS:
        red = 0
        for k, (a, b, cs) in MUT.items():
            assert src.count(a) == 1, (k, src.count(a))
        with ThreadPoolExecutor(3) as ex:
            for k, rc in zip(MUT, ex.map(lambda k: subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, MUT)):
                red += rc != 0; print(("  빨강 " if rc else "  ⛔ 초록 ") + k, flush=True)
        print(f"  변이 {red}/{len(MUT)} 빨강"); return 0 if red == len(MUT) else 1
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]])
        with open(ARGS[i + 1], "w", encoding="utf-8") as f:
            json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, f)
        return 1 if t0.BAD else 0
    if "--one-mutant" in ARGS:
        a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, src.replace(a, b)); return 1 if t0.BAD else 0
    fs = re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M); fp = hashlib.sha256(src.encode()).hexdigest()
    chk(len(fs) == 4 and fp in fs[0] and fp in fs[1] and all(x.strip().count("\n") == 0 for x in fs) and "RUN=1" not in fs[0] and "RUN=1 bash" in fs[1] and "filter=" not in "".join(fs) + src.replace("partialclonefilter", ""),
        f"문서: 붙이는 것 넷이 다 한 줄 · 스크립트의 지문 = 두 줄 ({fp[:16]}) · 파일 내용을 빼고 받지 않는다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 and "git push" not in x and "pkill" not in x for x in (*fs, src)) and not re.search(r"\d+\.\d+\.\d+\.\d+", open(DOC, encoding="utf-8").read() + src), "문법 · push · pkill 없음 · 주소 없음")
    if names:
        run(names)
    else:                                                                # 경우마다 가짜 집 · tmux 서버가 따로라 셋씩 나란히 돌린다
        with tempfile.TemporaryDirectory(prefix="zn_kgy_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k)))
                return subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600).stdout, f
            for o, f in ex.map(one, sorted(CASES, key=lambda k: k not in ("점검", "바쁨", "사람처럼", "보통", "세우기"))):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = t0.re.findall(r"^\| `([^`]+)`", open(DOC, encoding="utf-8").read(), re.M); lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 다 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_start_zn_kgy: ⭕ {t0.OK} · ⛔ {t0.BAD}")
    return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
