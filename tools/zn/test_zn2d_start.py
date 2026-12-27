#!/usr/bin/env python3
"""test_zn2d_start.py — Zn 2 단계 둘째 묶음을 '두 고르기 다' 로 잇는 줄들 (kb/projects/zn_step2d_both_selections_2026_12_28.md → zn2d_start.sh) 을 문서에서 뽑아 가짜 gabia · hit2 · kgy 에서 돌려 본다.

  python3 tools/zn/test_zn2d_start.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn2d_start.py --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다
  ZN_TEST_OLD_GIT=<git 2.25.1 설치 폴더> · ZN_TEST_PY=<python3.8> python3 …   (kgy 의 줄을 그 옛 git · 그 파이썬으로)

가짜 집 · ORCA · MPI · 원장 · git 서버는 test_zn2_start.py 의 것이고, gabia · hit2 의 '도는 둘째 묶음' 은 진짜 옛 줄 (zn2b_start.sh) 을 가짜 ORCA 로 돌리다가 이완 하나에 매달아 둔 것이다.
⛔ 못 하는 것: 진짜 기계의 셸 · ORCA · 속도 · 메모리 · 디스크는 모른다. 하드 링크가 안 되는 파일 시스템은 함수를 막아서만 흉내 낸다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
ARGS = sys.argv[1:]
sys.path.insert(0, HERE)
import test_zn2b_start as t2  # noqa: E402

t1, t0, chk, rd, fp = t2.t1, t2.t0, t2.chk, t2.rd, t2.fp
DOC, SH, SET, AMEND4 = "kb/projects/zn_step2d_both_selections_2026_12_28.md", "tools/zn/zn2d_start.sh", "db/inputs/zn_step2d_2026_12_28", "D-2026-12-28-zn-binder-cluster-amend4"
KIN = {"gabia": ["paa2r_m", "paa2r_h", "paa3rr_h", "zn_paa2r_m"], "hit2": ["i3_paa2r_m", "i3_paa2r_h", "i3_paa3rr_m"], "kgy": ["i3_paa3rr_h", "zn_paa2r_h", "zn_paa3rr_h"]}
AWAY = {"gabia": ["zn_paa2r_h", "zn_paa3rr_h"], "hit2": ["i3_paa3rr_h"], "kgy": []}
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", rd(DOC), re.S | re.M)]
short = lambda: {m[0]: m[1:] for m in re.findall(r"^\| (\w+) \| `(bash [^`]+ upload)` \| `(bash [^`]+ stop)` \|$", rd(DOC), re.M)}
FAST = [("sleep 5; new", "sleep 0.3; new"), ("for i in $(seq 60); do sleep 0.3", "for i in $(seq 200); do sleep 0.3"), ("sleep 300\n", "sleep 1\n"), ("live || break; sleep 1", "live || break; sleep 0.1"),
        ("다시 본다\"; sleep 600; continue", "다시 본다\"; sleep 1; continue"), ("다시 본다\"; sleep 600\n", "다시 본다\"; sleep 1\n"), ("sleep 5; [ $rc", "sleep 1; [ $rc")]
tally = lambda s: sum(not t["same_as"] for x in json.loads(rd(SET + "/FUNNEL.json"))["species"] if x["name"] == s for t in x["tags"])


class Both(t2.Two):
    """둘째 묶음의 옛 줄까지 갖춘 기계 + 새 줄."""
    def __init__(self, T, who, patch=(), **env):
        super().__init__(T, who, **env)
        self.oldline, self.Rold = self.line, self.R; self.R = os.path.join(self.K, "runs", "zn2d_2026_12_28")
        shutil.copytree(os.path.join(REPO, SET), os.path.join(self.src, SET)); self.amend4(); fix = lambda x: x.replace("/data/", self.root + "/data/"); fs, i = fences(), list(KIN).index(who)
        self.line, self.watch = fix(fs[i]), fix(fs[3 + i]); self.load, self.halt = (fix(x) for x in short()[who]); t = fix(rd(SH))
        for a, b in [*FAST, *((a, b) for rel, a, b in patch if rel == SH)]:
            assert t.count(a) == 1, (t.count(a), a)
            t = t.replace(a, b)
        self.put(SH, t); self.line = self.line.replace(fp(rd(SH)), fp(t)); self.push("both selections")

    def amend4(self, state="active", rat="ratified", where=None):
        p = os.path.join(self.src, "db/governance/decisions.json"); d = json.load(open(p, encoding="utf-8")); d["decisions"] = [x for x in d["decisions"] if x["id"] != AMEND4]
        d["decisions"].append({"id": AMEND4, "decision_state": state, "ratification": {"state": rat}, "machine": {"where": where or KIN}}); self.put("db/governance/decisions.json", json.dumps(d))

    def finish(self, t=240):
        return self.until(lambda: self.has("END.txt") or self.has("STOPPED.txt"), t) and self.until(lambda: not self.alive("zn2d"), 20)

    def hung(self, job):
        """진짜 옛 줄로 둘째 묶음을 돌리다가 이 잡에 매달아 둔다 — 화면에서 도는 것과 같은 상태."""
        self.setenv(FAKE_ORCA_PLAN=f"{job}=hang"); self.go(self.oldline); assert self.until(lambda: self.calls()[-1:] == [job], 240) and self.alive("zn2b"), self.calls()[-2:]
        self.env["FAKE_ORCA_PLAN"] = ""; self.tm("set-environment", "-g", "FAKE_ORCA_PLAN", "")

    def fake_old(self, **states):
        """도는 둘째 묶음을 이름만 같은 세션과 폴더로 흉내 낸다 (빠른 음성 시험)."""
        self.tm("new-session", "-d", "-s", "zn2b", "sleep 900")
        for j, st in (states or {"paa2r_m__A1_sp": "done"}).items():
            self.job(j, st)

    def job(self, j, st, R=None):
        d = os.path.join(R or self.Rold, j); os.makedirs(d, exist_ok=True); json.dump({"job": j, "state": st}, open(os.path.join(d, "receipt.json"), "w")); open(os.path.join(d, j + ".out"), "w").write("x\n")

    def tree(self, R):
        return {os.path.relpath(os.path.join(b, f), R): os.stat(os.path.join(b, f)).st_ino for b, _, q in os.walk(R) for f in q}

    def up(self):
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); d = os.path.join(C, "db/raw", os.path.basename(SET)); out = []
        for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
            t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_funnel.py"), "read", os.path.join(REPO, SET), "--work", to, "--json", to + ".json"]); J = json.load(open(to + ".json", encoding="utf-8"))["species"]
            out.append((r, t1.done(J), [x["종"] for x in J if set(x["고른_것"]) == {"줄임", "카드"}]))
        return out


def rest(H, who, o, again=()):
    """시작한 뒤 → 끝 → 화면 → 올리기 → 다시 붙이기. again = 두 번 불려야 하는 잡 (세울 때 돌던 것)"""
    chk(H.finish() and H.has("END.txt"), f"{who}: 끝까지 간다"); k, n = H.kinds(); c = H.calls()
    chk(sorted(k) == sorted(KIN[who]) and all(sum(x.startswith(s + "__") and x.endswith("_sp") for x in set(c)) == tally(s) for s in k), f"{who}: 맡은 {len(KIN[who])} 종만 · 단일점 수가 세트와 같다")
    chk(sorted(x for x in set(c) if c.count(x) > 1) == sorted(again) and all(c.count(x) == 2 for x in again), f"{who}: 두 번 돈 잡 = 세울 때 돌던 {len(again)} 개뿐")
    s = H.screen(); chk("러너     끝" in s and f"종       {len(k)}/{len(k)} 끝" in s and "zn2d_2026_12_28" in s and "옛 줄" not in s, f"{who}: watch 줄이 이 묶음의 화면을 보여 준다"); o = H.go(H.load); up = H.up()
    chk("✅ 올렸다" in o and len(up) == 1 and re.fullmatch(who + r"_\d{4}_\d{6}", up[0][0]) and sorted(up[0][1]) == sorted(up[0][2]) == sorted(KIN[who]), f"{who}: 올리는 줄 → 새 세트의 폴더 → 판독기가 종마다 두 고르기를 다 읽는다")
    o = H.go(); chk("다 끝나 있다" in o and H.calls() == c and "⛔" not in o and H.load.replace("$HOME", "/home").replace(H.root, "") in o, f"{who}: 끝난 뒤 다시 붙이면 새로 도는 것이 없다 · 올리는 줄을 알려 준다")


def t_gabia(H, who="gabia", hang="zn_paa2r_m__A1_opt"):
    H.hung(hang); before, n = H.tree(H.Rold), len(H.calls()); o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("⛔" not in o and "을 세웠다" in o and f"끝난 잡 {n - 1} 개를 옮겨 담았다" in o and "멈춘 자리에서 돌던 잡 1 개" in o and "✅ 걸어 뒀다 — 부하가 가라앉게 5 분 뒤에" in o and not H.alive("zn2b") and w == [H.watch.replace("$HOME", H.env["HOME"]).replace(H.root, "")], f"{who}: 도는 것을 세우고 끝난 잡 {n - 1} 개를 옮겨 담아 걸어 둔다 · 준 watch 줄 = 문서의 줄")
    chk("세트 확인 · 종 10" in o and f"도는 곳: {who} — 개정 4" in o and not subprocess.run(["pgrep", "-f", H.root + "/.*_opt.inp"], capture_output=True, text=True).stdout.strip(), f"{who}: 비준과 표를 확인하고 옛 ORCA 가 꺼졌다")
    rest(H, who, o, [hang]); after = H.tree(H.Rold); chk(all(after.get(f) == i for f, i in before.items() if f.count("/") and not f.startswith((hang, ".lock", "_jobs"))) and not any(s in x for x in after for s in AWAY[who]), f"{who}: 옛 폴더의 끝난 잡은 그대로다")
    m = os.path.join(H.R, "RUNNER.json"); chk(H.calm() and json.load(open(m, encoding="utf-8"))["todo"] == KIN[who], f"{who}: 남의 tmux 세션 · 저장소 사본은 그대로 · 차례 = 표의 차례")


def t_hit2(H):
    t_gabia(H, "hit2", "i3_paa2r_m__A1_opt")


def t_kgy(H):
    o = H.go(); chk("⛔" not in o and ("✅ 돌고 있다" in o or "✅ 이 기계의 몫이" in o) and "세웠다" not in o and o.count("\n== ") == 4, "kgy: 한 줄로 바로 시작한다 — 세울 것이 없다" + (" (옛 git)" if t1.OLD else "") + (" (옛 파이썬)" if t1.OLDPY else ""))
    rest(H, "kgy", o); chk(H.calm(), "kgy: 남의 tmux 세션 · ~/lldvar 는 그대로다")
    t0.sh(["git", "config", "remote.origin.promisor", "true"], H.repo, H.env); o = H.go(); chk("파일 내용을 빼고 받은 사본이다" in o and "보내 주세요" in o, "⛔음성: ~/lldvar 가 파일 내용 없는 사본이면 풀지 않는다")


def t_busy(H):
    host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=8,load={x},mem=30000,disk=100"); put(6)
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {t1.OLDPY or sys.executable} "$@"\n')
    H.setenv(PATH=f"{H.root}/hostpy:" + (f"{t1.OLD}/bin:" if t1.OLD else "") + H.env["PATH"], **({"GIT_EXEC_PATH": f"{t1.OLD}/libexec/git-core"} if t1.OLD else {})); o = H.go(H.line, plain=True)
    chk("비켜서 쓸 코어가 1 개뿐이다 (최소 3)" in o and "✅ 걸어 뒀다 — 10 분마다" in o and "보내 주세요" not in o and H.alive("zn2dwait") and not H.calls(), "바쁨: 시작 줄이 바쁘면 스스로 걸어 둔다"); s = H.screen(); o = H.go(H.line, plain=True)
    chk("[기다림]" in s and "기록" in s and "이미 걸려 있다" in o and H.log().count("걸었다") == 1, "바쁨: 기다리는 화면이 뜬다 · ⛔음성: 두 번 걸리지 않는다")
    chk(H.until(lambda: H.log().count("아직 바쁘다") >= 2, 60) and not H.calls(), "바쁨: 바쁜 동안 되풀이해 본다"); put(1); chk(H.until(lambda: H.alive("zn2d") or H.has("END.txt"), 60) and H.finish() and H.has("END.txt") and "✅ 시작했다" in H.log(), "바쁨: 비면 저절로 시작해 끝까지")


def t_stop(H):
    s0, s1 = KIN["kgy"][:2]; j, k = f"{s0}__A1_opt", f"{s1}__A1_sp"; H.setenv(FAKE_ORCA_PLAN=f"{j}=hang"); H.go(); chk(H.until(lambda: H.calls()[-1:] == [j], 90) and H.alive("zn2d"), "세우기: 이완이 도는 중")
    s = H.screen(); n = len(H.calls()); o = H.go(); chk("러너     도는 중" in s and f"[진행] {s0}" in s and "이미 있다" in o and "== ②" not in o and "보내 주세요" in o and len(H.calls()) == n and H.alive("zn2d"), "watch 에 지금 잡이 보인다 · ⛔음성: 도는 중에 다시 붙이면 아무것도 안 한다")
    H.tm("new-session", "-d", "-s", "zn2b", "sleep 900"); s = H.screen(); H.tm("kill-session", "-t", "=zn2b"); chk("⚠ 옛 줄 (zn2b) 이 같이 떠 있다" in s, "⛔음성: 옛 줄이 같이 떠 있으면 watch 가 알린다"); o = H.go(H.load); chk("아직 돌고 있다" in o and not H.up(), "⛔음성: 도는 중에는 올리지 않는다"); o = H.go(H.halt)
    chk("✅ 멈췄다" in o and not H.alive("zn2d") and H.alive("b2o3_chain") and not subprocess.run(["pgrep", "-f", H.root + "/.*_opt.inp"], capture_output=True, text=True).stdout.strip(), "세우는 줄: 러너와 ORCA 가 꺼지고 남의 세션은 그대로다")
    H.setenv(FAKE_ORCA_PLAN=f"{k}=mpi"); H.go(); chk(H.finish() and "MPI" in open(os.path.join(H.R, "STOPPED.txt")).read() and H.calls().count(j) == 2, "같은 줄로 이어 돌면 꺼진 잡만 처음부터 · ⛔음성: 통신 오류를 만나면 멈춘다"); H.setenv(FAKE_ORCA_PLAN="*=ok"); n = len(H.calls()); o = H.go()
    chk("러너가 멈췄다" in o and len(H.calls()) == n and "보내 주세요" in o and not H.alive("zn2dwait"), "⛔음성: 그대로 다시 붙이면 새로 돌리지도 걸지도 않는다"); H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.finish() and H.has("END.txt") and H.calls().count(k) == 2, "RETRY=1 이면 그 잡만 한 번 더")
    H.tm("new-session", "-d", "-s", "zn2", "sleep 900"); o = H.go(); chk("첫 묶음이 아직 떠 있다" in o and "== ①" not in o, "⛔음성: 첫 묶음이 떠 있으면 시작하지 않는다")


def t_retry(H):
    """걸어 두는 길에서도 RETRY 가 살아 있다 · 걸어 둔 것을 푼다."""
    k = "paa2r_m__A1_sp"; H.setenv(FAKE_ORCA_PLAN=f"{k}=mpi"); H.go(H.oldline); chk(H.until(lambda: os.path.exists(os.path.join(H.Rold, "STOPPED.txt")), 60) and H.until(lambda: not H.alive("zn2b"), 20), "RETRY: 옛 런이 통신 오류로 멈춰 있다"); H.setenv(FAKE_ORCA_PLAN="*=ok"); H.tm("new-session", "-d", "-s", "zn2b", "sleep 900")
    o = H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk("✅ 걸어 뒀다" in o and "끝난 잡 1 개를 옮겨 담았다" in o and H.finish() and H.has("END.txt") and H.calls().count(k) == 2, "RETRY: 옮겨 담아 걸어 둔 길에서도 그 잡만 한 번 더 돈다")


def t_pins(H):
    H.fake_old(); still = lambda o: H.alive("zn2b") and not H.alive("zn2dwait") and not H.alive("zn2d") and not H.calls() and "보내 주세요" in o
    for rel in ("tools/zn/zn_funnel.py", "tools/sdcp/orca_mpi_env.sh", SET + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "시작하지 않았다" in o and still(o), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 도는 것을 세우지도 않는다"); H.put(rel, t); H.push("back")
    x = sorted(os.listdir(os.path.join(H.src, SET, "starts")))[3]; p = f"{SET}/starts/{x}"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and still(o), "⛔음성: 시작 구조 하나가 바뀌어 있어도 세우지 않는다"); H.put(p, t)
    H.amend4("proposed", "none"); H.push("a"); o = H.go(); chk("개정 4 (도는 곳) 가 비준돼 있지 않다" in o and still(o), "⛔음성: 개정 4 가 비준돼 있지 않으면 세우지 않는다"); H.amend4(where={**KIN, "gabia": KIN["gabia"][:3]}); H.push("b"); o = H.go(); chk("표와 이 기계의 종이 다르다" in o and still(o), "⛔음성: 원장의 표와 종이 다르면 세우지 않는다")
    H.both("proposed", "none"); H.amend4(); H.push("c"); o = H.go(); chk("비준되지 않았다" in o and still(o), "⛔음성: 개정 1 이 비준돼 있지 않으면 세우지 않는다"); H.both("active", "ratified"); H.amend4(); H.push("d")
    H.job("zn_paa3rr_h__A1_sp", "done"); o = H.go(); chk("kgy 로 옮길 종 (zn_paa3rr_h) 이 여기서 이미 시작됐다" in o and "== ①" not in o and still(o), "⛔음성: 옮길 종이 여기서 시작돼 있으면 아무것도 세우지 않는다"); shutil.rmtree(os.path.join(H.Rold, "zn_paa3rr_h__A1_sp"))
    o = H.go(H.line.replace("bash $F gabia", "bash $F")); chk("기계 이름이 없다" in o and still(o), "⛔음성: 기계 이름이 없으면 멈춘다"); o = H.go(H.line.replace("bash $F gabia", "bash $F gabia strat")); chk("start · watch · stop · upload" in o and still(o), "⛔음성: 모르는 할 일이면 멈춘다")
    os.rename(H.Rold, H.Rold + "x"); o = H.go(); chk("둘째 묶음의 폴더가 없다" in o and still(o), "⛔음성: 옛 폴더가 없으면 멈춘다"); os.rename(H.Rold + "x", H.Rold)
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# x\n"); H.push("e"); o = H.go(); chk("FAILED" in o and "CPU ORCA" not in o and still(o), "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다")


def t_carry(H):
    """옮겨 담기만 따로 — 걸어 둔 것이 시작하기 전에 폴더를 본다."""
    H.fake_old(paa2r_m__A1_sp="done", paa2r_m__A2_sp="failed", paa2r_m__A3_sp="running", paa2r_m__A4_sp="interrupted"); H.job("paa2r_m__A5_sp.failed_1", "failed"); os.makedirs(os.path.join(H.Rold, "paa2r_m__A6_sp"))
    for k in ("inputs", "starts"):
        os.makedirs(os.path.join(H.Rold, "_jobs", k))
        for a in ("A1", "A3"):
            open(os.path.join(H.Rold, "_jobs", k, f"paa2r_m__{a}_sp" + (".inp" if k == "inputs" else ".xyz")), "w").write("x\n")
    lock = os.path.join(H.Rold, ".lock"); os.makedirs(lock); put = lambda pid: open(os.path.join(lock, "pid"), "w").write(json.dumps({"pid": pid, "start": 1}, indent=1)); q = subprocess.Popen(["sleep", "600"]); put(q.pid); o = H.go()
    chk("옛 러너가 아직 남아 있다" in o and not os.path.exists(H.R) and "보내 주세요" in o and not H.alive("zn2dwait"), "⛔음성: 옛 러너가 살아 있으면 옮겨 담지 않는다"); q.kill(); q.wait(); H.tm("new-session", "-d", "-s", "zn2b", "sleep 900"); o = H.go(); got = sorted(x for x in os.listdir(H.R) if "__" in x)
    chk("끝난 잡 2 개를 옮겨 담았다" in o and "멈춘 자리에서 돌던 잡 2 개" in o and got == ["paa2r_m__A1_sp", "paa2r_m__A2_sp"] and "✅ 걸어 뒀다" in o, "옮기기: 끝난 것 (됨 · 안 됨) 만 · 도는 것 · 끊긴 것 · 옆으로 치운 것 · 영수증 없는 것은 두고 온다 · 꺼진 러너의 잠금에 막히지 않는다")
    a, b = H.tree(H.Rold), H.tree(H.R); f = "paa2r_m__A1_sp/paa2r_m__A1_sp.out"; link = "try: raise OSError" not in open(os.path.join(H.src, SH), encoding="utf-8").read()
    chk((a[f] == b[f]) == link and len({open(os.path.join(x, f)).read() for x in (H.Rold, H.R)}) == 1 and [sorted(os.listdir(os.path.join(H.R, "_jobs", k))) for k in ("inputs", "starts")] == [["paa2r_m__A1_sp.inp"], ["paa2r_m__A1_sp.xyz"]], "옮기기: " + ("파일은 하드 링크 (자리를 안 쓴다)" if link else "링크가 안 되는 디스크에서는 복사한다") + " · 입력 · 시작 구조는 옮긴 잡의 것만")
    H.go(H.halt); open(os.path.join(H.R, "paa2r_m__A1_sp", "mark"), "w").write("mine\n"); H.job("paa2r_m__A3_sp", "done"); os.makedirs(os.path.join(H.R, "paa2r_m__A3_sp.part", "half")); H.tm("new-session", "-d", "-s", "zn2b", "sleep 900"); o = H.go()
    chk("끝난 잡 1 개를 옮겨 담았다" in o and "이미 있던 것 2" in o and os.path.exists(os.path.join(H.R, "paa2r_m__A1_sp", "mark")) and not os.path.exists(os.path.join(H.R, "paa2r_m__A3_sp.part")) and sorted(os.listdir(os.path.join(H.R, "paa2r_m__A3_sp"))) == ["paa2r_m__A3_sp.out", "receipt.json"], "옮기기: 다시 붙이면 새로 끝난 것만 더하고 있던 것은 안 건드린다 · 반쪽 폴더는 새로 만든다")
    o = H.go(H.halt); chk("걸어 둔 것을 풀었다" in o and "✅ 멈췄다" in o and not H.alive("zn2dwait") and H.alive("b2o3_chain"), "세우는 줄: 걸어 둔 것이 풀린다")


LONG = [(SH, "부하가 가라앉게)\"; sleep 1\n", "부하가 가라앉게)\"; sleep 900\n")]
CASES = {"gabia": ("gabia", t_gabia), "hit2": ("hit2", t_hit2), "kgy": ("kgy", t_kgy), "바쁨": ("kgy", t_busy), "세우기": ("kgy", t_stop), "RETRY": ("gabia", t_retry), "지문": ("gabia", t_pins), "옮기기": ("gabia", t_carry, LONG),
         "링크 없이": ("gabia", t_carry, [*LONG, (SH, "try: os.link(a, b)", "try: raise OSError")])}
MUT = {
    "이미 도나": ('has $T && stop "tmux $T', 'has $T && echo "tmux $T', ["세우기"]), "한 번만 걸기": ('has $W && stop "이미', 'has $W && echo "이미', ["바쁨"]), "첫 묶음": ('has zn2wait; } && stop', 'has zn2wait; } && echo', ["세우기"]),
    "옛 폴더": ('[ -d "$OD" ] || stop', '[ -d "$OD" ] || echo', ["지문"]), "옮길 종이 시작됐나": ('> /dev/null && stop "kgy 로', '> /dev/null && echo "kgy 로', ["지문"]), "지문 목록": ('&& sha256sum -c --quiet ZN2_PINS && "$PY"', '&& "$PY"', ["지문"]),
    "세트 · 비준": (' && "$PY" tools/zn/zn2_ibb.py gate "$SET" && "$PY"', ' && "$PY"', ["지문"]), "개정 4": ('!= "ratified": sys.exit(', '!= "ratified": print(', ["지문"]), "개정 4 의 표": ("!= sys.argv[2:]: sys.exit(", "!= sys.argv[2:]: print(", ["지문"]),
    "먼저 확인하고 세우기": ('      prep "$1"\n', "", ["지문"]), "옛 런 세우기": ('tmux kill-session -t "=zn2b" 2> /dev/null && ran=1', "ran=1", ["gabia"]), "살아 있는 러너": ('done; live && stop "옛', 'done; live && echo "옛', ["옮기기"]), "꺼진 잠금": ('&& [ -d "/proc/$x" ]; }', "; }", ["옮기기"]),
    "끝난 것만": ('in ("done", "failed"); there', 'in ("done", "failed", "running", "interrupted"); there', ["옮기기"]), "치운 폴더": ('"." in j or not', "not", ["옮기기"]), "있던 것은 두기": ("if done and not there: tree(", "if done: shutil.rmtree(os.path.join(new, j), ignore_errors=True); tree(", ["옮기기"]),
    "옮기지 않기": ("if done and not there: tree(", "if False: tree(", ["gabia"]), "반쪽 폴더": ("t = b + \".part\"; shutil.rmtree(t, ignore_errors=True); ", 't = b + ".part"; ', ["옮기기"]), "입력도": ('for k in ("inputs", "starts"):', "for k in ():", ["옮기기"]), "옮긴 잡의 입력만": ("if os.path.isdir(os.path.join(new, f.rsplit(\".\", 1)[0])) and not", "if not", ["옮기기"]),
    "링크": ("try: os.link(a, b)", "try: shutil.copy2(a, b)", ["옮기기"]), "식힌 뒤 시작": ('[ -n "$ran" ] && { arm', '[ -n "" ] && { arm', ["옮기기"]), "RETRY 넘기기": (" RETRY=${RETRY:-0} exec", " exec", ["RETRY"]), "RETRY": ("= 1 ] && echo --retry", "= 2 ] && echo --retry", ["세우기"]),
    "바쁘면 걸기": ('grep -aqE \'비켜서 쓸 코어가 -?[0-9]+ 개뿐이다\' "$R/start.txt" || exit 1', "exit 1", ["바쁨"]), "바쁘면 다시": ('[ -n "$x" ] || {', "{", ["바쁨"]), "종 나눔": ('SP="paa2r_m paa2r_h', 'SP="paa2r_m', ["gabia"]), "올리기의 기계 이름": ('--label "$1" --pack', "--label hit2 --pack", ["gabia"]),
    "올릴 세트": ('"db/raw/${SET##*/}"', '"db/raw/zn_step2b_2026_12_24"', ["kgy"]), "풀기": ('tmux kill-session -t "=$W" 2> /dev/null && say', "false && say", ["옮기기"]), "세우기": ('tmux kill-session -t "=$T" 2> /dev/null ||', "false ||", ["세우기"]), "옛 줄 알리기": ("{ has zn2b || has zn2bwait; } && echo", "false && echo", ["세우기"]),
    "사본 꼴": ('> /dev/null && stop "~/lldvar', '> /dev/null && echo "~/lldvar', ["kgy"]), "멈춤을 말하기": ('else stop "러너가 멈췄다', 'else echo "러너가 멈췄다', ["세우기"]),
}


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="zn2d_")
    try:
        for k, (who, f, *x) in CASES.items():
            if names and k not in names:
                continue
            H = None
            try:
                H = Both(T, who, [*(x[0] if x else []), *patch]); f(H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:200]}")
            finally:
                H and H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def repin():
    s = rd(SH); s2 = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(REPO, m[1].strip()), "rb").read()) + m[1], s); d = rd(DOC); d2 = re.sub(r"[0-9a-f]{64}(?=  \$F)", fp(s2), d)
    for f, x in ((SH, s2), (DOC, d2)):
        open(os.path.join(REPO, f), "w", encoding="utf-8").write(x)
    print("스크립트", fp(s2)[:16], "· 문서의 줄", d2.count(fp(s2)))


def main():
    if "--repin" in ARGS:
        return repin()
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__)]
    if "--mutate" in ARGS:
        pick = {k: v for k, v in MUT.items() if not names or k in names}
        for k, (a, b, cs) in pick.items():
            assert rd(SH).count(a) == 1, (k, rd(SH).count(a))
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(pick, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, pick)))
        for k, rc in R:
            print(("  빨강 " if rc else "  ⛔ 초록 ") + k)
        red = sum(rc != 0 for _, rc in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    if "--one-mutant" in ARGS:
        a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, [(SH, a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(DOC); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))
    chk(len(fs) == 6 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 1, 1, 0, 0, 0] and [re.findall(r"bash \$F (\w+)", x) for x in fs[:3]] == [[k] for k in KIN] and [re.findall(r"zn2d_start.sh (\w+) watch", x) for x in fs[3:]] == [[k] for k in KIN]
        and list(short()) == list(KIN) and all(x.split()[2] == k for k, v in short().items() for x in v) and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins), "문서: 줄마다 한 줄 · 기계 이름 · 지문이 맞다 (안 맞으면 --repin)")
    F = json.loads(rd(SET + "/FUNNEL.json"))["species"]; O = {s["name"]: s for st in (t2.SB, t2.SC) for s in json.loads(rd(st + "/FUNNEL.json"))["species"]}; allk = [x for v in KIN.values() for x in v]
    chk(sorted(s["name"] for s in F) == sorted(allk) == sorted(O) and all(s["mode"] == "both" and {**s, "mode": "reduced"} == O[s["name"]] for s in F) and all(f'SP="{" ".join(v)}"' in rd(SH) for v in KIN.values()) and all(f'AWAY="{" ".join(v)}"' in rd(SH) for v in AWAY.values() if v)
        and all([s["name"] for s in F if s["name"] in v] == v for v in KIN.values()) and all(x in doc for x in allk), "세트: 열 종이 다 '두 고르기' 이고 그것 말고는 옛 두 세트와 같다 · 표의 차례 = 세트의 차례")
    L = {x["id"]: x for x in json.loads(rd("db/governance/decisions.json"))["decisions"]}.get(AMEND4) or {}; chk(L.get("decision_state") == "active" and L["machine"]["where"] == KIN, "진짜 원장의 개정 4 가 active 이고 표가 같다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn2d_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn2d_start: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
