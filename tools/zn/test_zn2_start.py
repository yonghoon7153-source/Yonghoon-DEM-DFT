#!/usr/bin/env python3
"""test_zn2_start.py — Zn 2 단계 첫 묶음의 줄들 (kb/projects/zn_step2_start_lines_2026_12_24.md → zn2_start.sh) 을 문서에서 뽑아 가짜 hit2 · gabia · kgy 에서 돌려 본다.

  python3 tools/zn/test_zn2_start.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn2_start.py --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다
  ZN_TEST_OLD_GIT=<git 2.25.1 설치 폴더> python3 …   (kgy 의 줄만 그 옛 git 으로 · 파일 열기 한도 256)      ZN_TEST_PY=<python3.8> python3 …   (kgy 의 줄을 그 파이썬으로)

가짜인 것: ORCA · MPI · ldd · 결정 원장 · git 서버 (폴더) · 집. 진짜인 것: tmux · git · 도구 · 봉인한 세트 · 카드 · 올린 hit2 결과.
  기다리는 간격 (5 초) 만 짧게 고친 사본으로 돌리고 줄의 지문도 그 사본의 것으로 바꾼다 — 다른 글자는 그대로다.
⛔ 못 하는 것: 진짜 기계의 셸 · ORCA · MPI · 속도 · 메모리는 모른다.
"""
import hashlib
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
ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "--hit2"]
sys.path.insert(0, HERE)
import test_zn_day1_block as t0  # noqa: E402
import zn_funnel as zf  # noqa: E402

DOC, SH, WT = os.path.join(REPO, "kb/projects/zn_step2_start_lines_2026_12_24.md"), "tools/zn/zn2_start.sh", "tools/zn/zn2_wait.sh"
RAW, SET, NAME = "db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905", "db/inputs/zn_step2a_2026_12_24", "zn2a_2026_12_24"
PROBE = ["h2o_r2_gas", "h2o_r2_smd", "h2o_b3g_smd", "h2o_r2_cpcm", "i2_r2_smd18"]
KIN = {"hit2": ["zn_paa3rr_m"], "gabia": ["i3", "paa1_h", "i3_paa1_h", "zn_paa1_m", "zn_paa1_h"], "kgy": ["paa1_m", "i3_paa1_m", "paa3rr_m"]}
OLD, OLDPY = os.environ.get("ZN_TEST_OLD_GIT"), os.environ.get("ZN_TEST_PY")
chk = t0.chk
rd = lambda rel: open(os.path.join(REPO, rel), encoding="utf-8").read()
fp = lambda t: hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)]
short = lambda: {m[0]: m[1:] for m in re.findall(r"^\| (\w+) \| `(bash [^`]+ upload)` \| `(bash [^`]+ stop)` \|$", open(DOC, encoding="utf-8").read(), re.M)}
FAST = [("sleep 5; new", "sleep 0.3; new"), ("seq 60); do sleep", "seq 200); do sleep")]
SLOW = [("sleep 60; done", "sleep 0.3; done"), ("sleep 300", "sleep 1"), ("다시 본다\"; sleep 600; continue", "다시 본다\"; sleep 1; continue"), ("다시 본다\"; sleep 600\n", "다시 본다\"; sleep 1\n"), ("sleep 5; [ $rc", "sleep 1; [ $rc")]        # zn2_wait.sh 의 기다림
DOC_HIT2, DOC_GABIA = t0.DOC, os.path.join(REPO, "kb/projects/zn_step0_gabia_block_2026_12_23.md")


def hit2_e(shift=None):
    return ",".join(f"{j}={json.load(open(os.path.join(REPO, RAW, j, 'receipt.json'), encoding='utf-8'))['summary']['E'] + 1e-9 + (shift or {}).get(j, 0):.12f}" for j in PROBE)


class Box(t0.Home):
    def __init__(self, T, who, patch=(), **env):
        self.who = who; t0.HIT2, t0.DOC = who != "gabia", DOC_GABIA if who == "gabia" else DOC_HIT2
        super().__init__(T, f"{who}{len(os.listdir(T))}", **{"FAKE_ORCA_CYCLES": "1", "FAKE_ORCA_PLAN": "i2_r2_smd18=nothermo", "FAKE_ORCA_E": hit2_e(), **env})
        home = self.env["HOME"]
        for rel in (SET, RAW):
            shutil.rmtree(os.path.join(self.src, rel), ignore_errors=True); shutil.copytree(os.path.join(REPO, rel), os.path.join(self.src, rel))
        self.both("active", "ratified")
        self.K = os.path.join(self.root, "data/work") if who == "gabia" else os.path.join(home, "work"); self.R = os.path.join(self.K, "runs", NAME)
        if who != "gabia":
            os.rename(os.path.join(self.root, "far/apps"), os.path.join(home, "apps"))      # ORCA 와 MPI 는 이미 옮겨 와 있다
        self.push("with set")
        url = "file://" + self.origin
        if who == "hit2":                                                 # 첫날 줄이 만든 사본 그대로 — 얕고 · 파일 내용 없이
            self.repo = os.path.join(home, "work/zn_day1_repo"); os.makedirs(os.path.dirname(self.repo))
            t0.sh(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--single-branch", "-b", t0.BR, url, self.repo], env=self.env)
        elif who == "kgy":                                                # 큰 사본 하나와 거기 딸린 작업 폴더 (.git 이 파일이다)
            big, self.repo = os.path.join(home, "Yonghoon-DEM-DFT"), os.path.join(home, "lldvar")
            t0.sh(["git", "clone", "-q", self.origin, big], env=self.env); t0.sh(["git", "worktree", "add", "-q", "--detach", self.repo, "HEAD"], big, self.env)
        else:
            self.repo = self.main; t0.sh(["git", "checkout", "-q", "--", "README.md"], self.repo, self.env); t0.sh(["git", "pull", "-q"], self.repo, self.env)
        if who != "hit2":
            with open(os.path.join(self.repo, "README.md"), "a") as f:    # 사용자가 고쳐 둔 줄
                f.write("user edit\n")
        fs = fences(); i = list(KIN).index(who); fix = lambda x: x.replace("/data/", self.root + "/data/")
        self.line, self.watch = fix(fs[i]), fix(fs[4 if who == "gabia" else 3]); self.load, self.halt = (fix(x) for x in short()[who])
        t = fix(rd(SH))
        for a, b in [*FAST, *((a, b) for rel, a, b in patch if rel == SH)]:
            assert t.count(a) == 1, a
            t = t.replace(a, b)
        for rel, a, b in patch:
            if rel not in (SH, WT):
                x = open(os.path.join(self.src, rel), encoding="utf-8").read(); self.put(rel, x.replace(a, b, 1)); t = t.replace(fp(x), fp(x.replace(a, b, 1)))
        w = rd(WT).replace(fp(rd(SH)), fp(t)); assert fp(t) in w
        for a, b in [*SLOW, *((a, b) for rel, a, b in patch if rel == WT)]:
            assert w.count(a) == 1, a
            w = w.replace(a, b)
        self.wait, self.wwatch, self.again = fix(fs[5]).replace(fp(rd(WT)), fp(w)), fix(fs[6]), fix(fs[7]).replace("sleep 180", "sleep 1")
        self.put(SH, t); self.put(WT, w); self.line = self.line.replace(fp(rd(SH)), fp(t)); self.push("start script"); self.before = self.state()
        if who == "kgy" and OLDPY:
            self.exe("oldpy/python3", f'#!/bin/sh\nexec {OLDPY} "$@"\n')

    def both(self, state, rat):
        """지어낸 원장 — 카드와 개정 1."""
        base = {"id": t0.z.DECISION, "decision_state": "active", "card_sha256": t0.z.sha(os.path.join(self.src, t0.CARD)), "ratification": {"state": "ratified"}}
        self.put("db/governance/decisions.json", json.dumps({"decisions": [base, {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": state, "ratification": {"state": rat}, "machine": {"rule": zf.RULE}}]}))

    def state(self):
        g = lambda *a: t0.sh(["git", *a], self.repo, self.env)
        return "" if self.who == "hit2" else g("rev-parse", "HEAD") + g("status", "--porcelain") + g("for-each-ref", "refs/heads") + g("config", "-l", "--local") + g("rev-parse", "--is-shallow-repository")

    def go(self, line=None, pre="", plain=False):
        if plain:
            return self.paste(pre + line)                                     # 옛 git · 옛 파이썬은 부르는 쪽이 정해 둔다
        if self.who != "gabia" and OLD:
            pre += f"export PATH={OLD}/bin:$PATH GIT_EXEC_PATH={OLD}/libexec/git-core; unset GIT_CONFIG_COUNT; ulimit -n {256 if self.who == 'kgy' else 1024}; "
        if self.who == "kgy" and OLDPY:
            pre += f"export PATH={self.root}/oldpy:$PATH; "
        return self.paste(pre + (line or self.line))

    def screen(self, line=None):
        m = re.fullmatch(r"watch -n 30 '(.*)'", line or self.watch)
        o = t0.sh(["sh", "-c", m.group(1)], cwd="/", env={**self.env, "COLUMNS": "170"}).replace(self.root, ""); t0.SCREENS.append(o)
        if t0.SHOW:
            print("·" * 30, "watch", "·" * 30); print(o)
        return o

    def kinds(self, calls=None):
        """부른 잡을 종의 차례로 — [종 …], {종: 잡 수}"""
        seen, n = [], {}
        for c in calls if calls is not None else self.calls():
            s = c.split("__")[0]
            seen += [s] * (s not in seen); n[s] = n.get(s, 0) + 1
        return seen, n

    def finish(self, t=120):
        return self.until(lambda: self.has("END.txt") or self.has("STOPPED.txt"), t) and self.until(lambda: not self.alive("zn2"), 20)

    def calm(self):
        """남의 tmux 세션과 사용자의 사본 (판 · 고친 파일 · 가지 · 설정 · 얕음) 이 그대로인가."""
        return self.alive("b2o3_chain") and self.state() == self.before

    def uploaded(self):
        """올린 것을 새로 받아 → 풀고 → 판독기로 읽는다: [(런 이름, 종들의 답)]"""
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); d = os.path.join(C, "db/raw", os.path.basename(SET)); out = []
        for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
            t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_funnel.py"), "read", os.path.join(REPO, SET), "--work", to, "--json", to + ".json"]); out.append((r, json.load(open(to + ".json", encoding="utf-8"))["species"]))
        return out

    def tools(self):
        d = os.path.join(self.K, "zn2_tools"); return sorted(os.listdir(d)) if os.path.isdir(d) else []


def uniq(s):
    return sum(not t["same_as"] for x in json.loads(rd(SET + "/FUNNEL.json"))["species"] if x["name"] == s for t in x["tags"])


def done(J):
    """판독 결과 (종마다 기록) 에서 남은 잡 없이 답이 나온 종"""
    return [x["종"] for x in J if not x["남은_잡"] and x.get("답")]


def t_hit2(H):
    o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("⛔" not in o and "✅" in o and o.count("\n== ") == 4 and "GPU 를 안 쓴다" in o.split("\n")[0] and "비준 확인" in o, "hit2: 한 줄로 시작한다 — 네 걸음 · 비준 확인 · 멈춤 없음")
    chk(H.finish() and H.has("END.txt"), "hit2: 끝까지 간다"); k, n = H.kinds()
    chk(k == KIN["hit2"] and sum(c.endswith("_sp") for c in H.calls()) == uniq("zn_paa3rr_m") and len(H.calls()) == len(set(H.calls())), f"hit2: 맡은 종만 돈다 — 단일점 {uniq('zn_paa3rr_m')} · 같은 잡을 두 번 안 돈다")
    chk(H.has("VERDICT_zn_paa3rr_m.txt") and "self,vader" in open(H.env["FAKE_ORCA_LOG"]).read(), "hit2: 종의 기록이 남고 ORCA 는 정한 MPI 설정으로 돈다")
    s = H.screen(); chk("러너     끝" in s and "[끝] zn_paa3rr_m" in s and "종       1/1 끝" in s and len(w) == 1 and w[0] == H.watch.replace("$HOME", H.env["HOME"]).replace(H.root, ""), "hit2: watch 줄이 이 기계의 몫을 보여 준다 · 화면이 준 줄과 문서의 줄이 같다")
    v = H.tools(); D = os.path.join(H.K, "zn2_tools", v[0]); fs = {os.path.relpath(os.path.join(b, f), D) for b, _, q in os.walk(D) for f in q}
    pk = len([x for x in os.listdir(os.path.join(H.repo, ".git/objects/pack")) if x.endswith(".pack")])
    chk(len(v) == 1 and "tools/zn/zn_funnel.py" in fs and not any(x.startswith(("litdb", "kb", "db/raw")) for x in fs) and (pk <= 6 or OLD), f"hit2: 필요한 파일만 풀고 한 번에 받는다 (꾸러미 {pk}" + (" — 옛 git 은 하나씩 받는다)" if OLD else ")"))
    o = H.go(H.load); up = H.uploaded(); chk("✅ 올렸다" in o and "눌러서" in o and len(up) == 1 and re.fullmatch(r"hit2_\d{4}_\d{6}", up[0][0]) and done(up[0][1]) == KIN["hit2"], "hit2: 올리는 줄 → 풀고 → 판독기가 이 기계의 종을 끝까지 읽는다")
    o = H.go(H.load); chk("이미 올라가 있다" in o and len(H.uploaded()) == 1, "hit2: 올리는 줄을 또 붙이면 새로 올리지 않는다")
    c = H.calls(); o = H.go(); chk("다 끝나 있다" in o and H.calls() == c and "⛔" not in o and H.load.replace("$HOME", "/home") in o, "hit2: 끝난 뒤 다시 붙이면 새로 도는 것이 없다")
    t0.sh(["git", "pull", "-q", "--rebase", H.origin, t0.BR], H.src, H.env); H.put("kb/note.md", "v7\n"); H.push("moved on"); o = H.go(); chk("다 끝나 있다" in o and H.calls() == c and len(H.tools()) == 3 and "moved on" in o, "hit2: 저장소가 앞으로 가도 같은 계산 폴더를 잇는다")


def t_gabia(H):
    o = H.go(); chk("③-1" in o and o.count("   같다  ") == 5 and "⛔ 여기까지" not in o and "✅" in o, "gabia: 처음 한 번은 물 넷 · I2 를 hit2 와 맞대고 시작한다")
    chk(H.finish() and H.has("END.txt") and H.calls()[:5] == PROBE and H.kinds(H.calls()[5:])[0] == KIN["gabia"] and H.calls()[5] == "i3__R1_opt", "gabia: 맡은 다섯만 정한 차례로 끝까지 간다 (기준 I₃⁻ 먼저)")
    s = H.screen(); chk("종       5/5 끝" in s and "[끝] zn_paa1_h" in s, "gabia: watch 줄 (기계에 맞는 자리)")
    o = H.go(H.load); up = H.uploaded(); chk("✅ 올렸다" in o and len(up) == 1 and up[0][0].startswith("gabia_") and sorted(done(up[0][1])) == sorted(KIN["gabia"]), "gabia: 올리는 줄 → 판독기가 다섯을 읽는다")
    chk(H.calm(), "gabia: 남의 tmux 세션 · 저장소 사본의 판 · 고친 파일 · 얕지 않음은 그대로다"); c = H.calls(); o = H.go(); chk("③-1" not in o and H.calls() == c and "다 끝나 있다" in o, "gabia: 두 번째부터는 맞대기를 건너뛴다")


def t_differ(H):
    H.setenv(FAKE_ORCA_E=hit2_e({"h2o_b3g_smd": 3e-6})); o = H.go(); chk("⛔ 다르다 h2o_b3g_smd" in o and "hit2 와 다르다" in o and "보내 주세요" in o and not os.path.exists(H.R) and H.calls() == PROBE, "⛔음성: 물 하나가 3e-6 Eh 다르면 시작하지 않는다")
    time.sleep(1.1)      # 점검 폴더 이름이 초 단위다 — 같은 초에 두 번 붙이면 앞의 점검을 이어받는다 (사람은 그럴 수 없다)
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="h2o_r2_smd=scf"); o = H.go(); chk("점검이 멈췄다" in o and "hit2 와 다르다" not in o and not os.path.exists(H.R), "⛔음성: 점검의 물 계산이 안 되면 시작하지 않는다")


def t_kgy(H):
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=3.6,mem=30000,disk=100"); o = H.go()
    chk("⛔" not in o and "✅" in o and H.finish() and H.kinds()[0] == KIN["kgy"], "kgy: 비켜서 쓸 코어가 셋이어도 맡은 셋이 끝까지 간다" + (" (옛 git)" if OLD else "") + (" (옛 파이썬)" if OLDPY else ""))
    o = H.go(H.load); up = H.uploaded(); chk("✅ 올렸다" in o and len(up) == 1 and up[0][0].startswith("kgy_") and sorted(done(up[0][1])) == sorted(KIN["kgy"]), "kgy: 올리는 줄 → 판독기가 셋을 읽는다")
    chk(H.calm() and "종       3/3 끝" in H.screen(), "kgy: 큰 사본과 ~/lldvar 의 판 · 고친 파일 · 설정이 그대로다 · watch 줄")
    t0.sh(["git", "config", "remote.origin.promisor", "true"], H.repo, H.env); o = H.go(); chk("파일 내용을 빼고 받은 사본이다" in o and "보내 주세요" in o, "⛔음성: ~/lldvar 가 파일 내용 없는 사본이면 풀지 않는다 (옛 git 이 멈춘다)")


def t_busy(H):
    H.setenv(ZN_ORCA_TEST_HOST="cores=10,load=8,mem=30000,disk=100"); o = H.go(); chk("기계가 바쁘다" in o and "러너가 멈췄다" in o and not H.calls() and "보내 주세요" in o, "⛔음성: 남이 코어를 쓰고 있으면 시작하지 않고 까닭을 말한다")
    H.setenv(ZN_ORCA_TEST_HOST="cores=10,load=1,mem=30000,disk=100", FAKE_ORCA_PLAN="zn_paa3rr_m__A2_sp=mpi"); H.go(); chk(H.finish() and "MPI" in open(os.path.join(H.R, "STOPPED.txt")).read() and "러너     멈춤" in H.screen(), "⛔음성: 통신 오류면 멈춘다")
    H.setenv(FAKE_ORCA_PLAN=""); n = len(H.calls()); o = H.go(); chk("러너가 멈췄다" in o and len(H.calls()) == n, "⛔음성: 그대로 다시 붙이면 같은 자리에서 멈추고 새로 돌리지 않는다")
    o = H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk("✅" in o and H.finish() and H.has("END.txt") and H.calls().count("zn_paa3rr_m__A2_sp") == 2, "RETRY=1 이면 멈춘 잡부터 끝까지 간다")


def t_halt(H):
    H.setenv(FAKE_ORCA_PLAN="paa1_m__A1_opt=hang"); H.go(); chk(H.until(lambda: H.calls()[-1:] == ["paa1_m__A1_opt"], 60) and H.alive("zn2"), "세우기: 이완이 도는 중"); n = len(H.calls())
    o = H.go(); chk("이미 있다" in o and "== ②" not in o and "보내 주세요" in o and len(H.calls()) == n and H.alive("zn2"), "⛔음성: 도는 중에 다시 붙이면 아무것도 안 한다")
    s = H.screen(); chk("러너     도는 중" in s and "[진행] paa1_m" in s and "지금     paa1_m__A1_opt" in s, "watch: 지금 도는 잡이 보인다")
    o = H.go(H.load); chk("아직 돌고 있다" in o and not H.uploaded(), "⛔음성: 도는 중에는 올리지 않는다")
    o = H.go(H.halt); chk("✅ 멈췄다" in o and not H.alive("zn2") and H.alive("b2o3_chain") and "신호" in open(os.path.join(H.R, "STOPPED.txt")).read(), "세우는 줄: 러너와 ORCA 가 꺼지고 남의 세션은 그대로다")
    chk(not subprocess.run(["pgrep", "-f", H.root + "/.*paa1_m__A1_opt.inp"], capture_output=True, text=True).stdout.strip(), "세우는 줄: 남은 ORCA 가 없다")
    H.setenv(FAKE_ORCA_PLAN=""); o = H.go(); chk("✅" in o and H.finish() and H.has("END.txt") and H.calls().count("paa1_m__A1_opt") == 2 and H.calls().count("paa1_m__A1_sp") == 1, "이어 돌리기: 꺼진 잡만 처음부터 다시 돈다")


def t_pins(H):
    for rel in ("tools/zn/zn_funnel.py", "tools/zn/zn_orca.py", "tools/zn/zn_search.py", "tools/sdcp/orca_mpi_env.sh", SET + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "시작하지 않았다" in o and not os.path.exists(H.R), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 시작하지 않는다"); H.put(rel, t)
    x = sorted(os.listdir(os.path.join(H.src, SET, "starts")))[3]; p = f"{SET}/starts/{x}"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and not os.path.exists(H.R), "⛔음성: 시작 구조 하나가 바뀌어 있어도 시작하지 않는다"); H.put(p, t)
    H.both("proposed", "none"); H.push("not ratified"); o = H.go(); chk("비준되지 않았다" in o and "시작하지 않았다" in o and not os.path.exists(H.R), "⛔음성: 개정 1 이 비준돼 있지 않으면 시작하지 않는다"); H.both("active", "ratified")
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# changed\n"); H.push("script changed"); o = H.go(); chk("zn2_start.sh: FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다"); H.put(SH, t); H.push("back")
    o = H.go(H.line.replace("bash $F hit2", "bash $F")); chk("기계 이름이 없다" in o and not H.calls(), "⛔음성: 기계 이름이 없으면 멈춘다"); o = H.go(H.line.replace("bash $F hit2", "bash $F hit2 strat")); chk("start · stop · upload" in o and "== ①" not in o, "⛔음성: 모르는 할 일이면 멈춘다"); o = H.go(H.load); chk("올릴 폴더나 도구가 없다" in o, "⛔음성: 돌린 적이 없으면 올리지 않는다"); o = H.go(H.line.replace("bash $F hit2", "bash $F gabia")); chk("ORCA 가 없다" in o and "맞는 기계인가" in o and "== ②" not in o and not H.calls(), "⛔음성: 다른 기계의 이름으로 부르면 멈춘다")
    os.rename(H.origin, H.origin + ".gone"); o = H.go(); chk("== ①" not in o and "보내 주세요" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_wait(H):
    host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=8,load={x},mem=30000,disk=100"); put(6); log = lambda: open(os.path.join(H.R, "wait.log"), encoding="utf-8").read()
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {OLDPY or sys.executable} "$@"\n')
    H.setenv(PATH=f"{H.root}/hostpy:" + (f"{OLD}/bin:" if OLD else "") + H.env["PATH"], **({"GIT_EXEC_PATH": f"{OLD}/libexec/git-core"} if OLD else {}))
    H.tm("new-session", "-d", "-s", "li2s_s08", "sleep 900"); o = H.go(H.wait, plain=True); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("✅ 걸어 뒀다 — Li₂S" in o and "⛔" not in o and H.alive("zn2wait") and w == [H.wwatch.replace("$HOME", H.env["HOME"]).replace(H.root, "")], "걸어 두기: 앞 잡이 도는 동안 걸린다 · 화면이 준 watch 줄이 문서의 줄과 같다"); time.sleep(3)
    s = H.screen(H.wwatch); chk(not H.alive("zn2") and not H.calls() and "[기다림]" in s and "Li₂S 띠틈 (tmux li2s_s08) 이 도는 중" in s and "끝나기를 기다린다" in s, "걸어 두기: 앞 잡이 끝날 때까지 시작하지 않는다 · 화면이 까닭을 말한다")
    o = H.go(H.wait, plain=True); chk("이미 걸려 있다" in o and "보내 주세요" in o and "못 띄웠다" not in o and log().count("걸었다") == 1, "⛔음성: 두 번 걸리지 않는다")
    H.tm("kill-session", "-t", "=li2s_s08"); chk(H.until(lambda: log().count("아직 바쁘다") >= 2, 60) and "비켜서 쓸 코어가 1 개뿐이다 (최소 3)" in log() and not H.calls() and H.alive("zn2wait"), "걸어 두기: 앞 잡이 끝나도 바쁘면 다시 기다린다 (최소는 그대로)")
    s = H.screen(H.wwatch); chk("앞 잡    없다" in s and "아직 바쁘다" in s, "걸어 두기: 바빠서 기다리는 화면"); put(2.6)
    chk(H.until(lambda: H.alive("zn2") or H.has("END.txt"), 60) and H.finish() and H.has("END.txt") and H.kinds()[0] == KIN["kgy"] and "랭크 상한 4" in open(os.path.join(H.R, "runner.log"), encoding="utf-8").read(), "걸어 두기: 비면 저절로 시작해 맡은 셋을 끝까지 (랭크 상한 4)" + (" (옛 git)" if OLD else ""))
    chk(H.until(lambda: not H.alive("zn2wait"), 30) and "✅ 시작했다" in log() and "종       3/3 끝" in H.screen(H.wwatch), "걸어 두기: 시작한 뒤에는 기다림이 닫히고 같은 watch 줄이 계산 화면을 보여 준다")
    chk(H.calm(), "걸어 두기: 남의 세션과 ~/lldvar 의 판 · 고친 파일 · 설정이 그대로다")


def t_wait_bad(H):
    log = lambda: open(os.path.join(H.R, "wait.log"), encoding="utf-8").read(); H.setenv(FAKE_ORCA_PLAN="paa1_m__A1_opt=hang")
    H.both("proposed", "none"); H.push("not ratified"); H.go(H.wait, plain=True)
    chk(H.until(lambda: "⛔ 시작이 멈췄다" in log(), 60) and "비준되지 않았다" in log() and H.until(lambda: not H.alive("zn2wait"), 20) and not H.calls(), "⛔음성: 바쁜 것 말고 다른 까닭이면 되풀이하지 않고 끝낸다")
    s = H.screen(H.wwatch); chk("[멈춤]" in s and "보내 주세요" in s and "비준되지 않았다" in s, "⛔음성: 그 까닭이 화면에 나온다"); H.both("active", "ratified"); H.push("ratified")
    H.tm("new-session", "-d", "-s", "li2s_s08", "sleep 900"); H.go(H.wait, plain=True); o = H.go(f"bash {H.K}/zn2_wait.sh kgy off", plain=True); chk("✅ 풀었다" in o and not H.alive("zn2wait") and not H.calls(), "걸어 두기: 풀기"); H.tm("kill-session", "-t", "=li2s_s08")
    H.go(H.wait, plain=True); chk(H.until(lambda: H.calls()[-1:] == ["paa1_m__A1_opt"], 90) and H.alive("zn2"), "걸어 두기: 앞 잡이 없으면 조금 뒤 바로 시작한다"); H.until(lambda: not H.alive("zn2wait"), 60); o = H.go(H.wait, plain=True); chk("벌써 돌고 있다" in o and "✅" not in o and "이미 걸려" not in o, "⛔음성: 도는 중에는 걸리지 않는다"); H.go(H.halt)
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# x\n"); H.push("start changed"); o = H.go(H.wait, plain=True); chk("시작 스크립트가 없거나 다르다" in o and not H.alive("zn2wait"), "⛔음성: 시작 스크립트가 다르면 걸지 않는다"); H.put(SH, t)
    t = open(os.path.join(H.src, WT), encoding="utf-8").read(); H.put(WT, t + "# x\n"); H.push("wait changed"); o = H.go(H.wait, plain=True); chk("FAILED" in o and "걸어 뒀다" not in o and "보내 주세요" in o, "⛔음성: 기다리는 스크립트가 줄의 지문과 다르면 부르지 않는다")


def t_wait_race(H):
    """시작 스크립트가 꺼지는 러너를 '돌고 있다' 로 잘못 읽는 순간 (거짓 ✅) · 저장소를 잠깐 못 받는 것."""
    host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=8,load={x},mem=30000,disk=100"); put(6); log = lambda: open(os.path.join(H.R, "wait.log"), encoding="utf-8").read()
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {OLDPY or sys.executable} "$@"\n'); H.setenv(PATH=f"{H.root}/hostpy:" + H.env["PATH"]); H.go(H.wait, plain=True)
    chk(H.until(lambda: log().count("아직 바쁘다") >= 2, 60) and "✅ 시작했다" not in log() and H.alive("zn2wait"), "⛔음성: 시작 스크립트가 거짓으로 ✅ 라고 해도 도는 것이 없으면 시작으로 적지 않고 다시 본다")
    os.rename(H.origin, H.origin + ".gone"); chk(H.until(lambda: "저장소를 못 받았다" in log(), 60) and H.alive("zn2wait"), "⛔음성: 저장소를 잠깐 못 받아도 걸어 둔 것이 풀리지 않는다"); put(2.6); os.rename(H.origin + ".gone", H.origin)
    chk(H.until(lambda: "✅ 시작했다" in log(), 90) and H.finish() and H.has("END.txt"), "걸어 두기: 다시 받아지면 시작한다")


def t_again(H):
    H.setenv(ZN_ORCA_TEST_HOST="cores=10,load=3.9,mem=40000,disk=100", FAKE_ORCA_PLAN="i2_r2_smd18=nothermo,paa1_h__A1_opt=hang"); log = lambda: open(os.path.join(H.R, "runner.log"), encoding="utf-8").read()
    H.go(); chk(H.until(lambda: H.calls()[-1:] == ["paa1_h__A1_opt"], 90) and "랭크 상한 5" in log(), "gabia 다시 잡기: 점검 때문에 랭크 다섯으로 시작한 꼴"); n = len(H.calls())
    H.setenv(ZN_ORCA_TEST_HOST="cores=10,load=1.4,mem=40000,disk=100", FAKE_ORCA_PLAN="i2_r2_smd18=nothermo"); o = H.go(H.again)
    chk("✅ 멈췄다" in o and "③-1" not in o and "✅" in o.split("✅ 멈췄다")[1] and "⛔" not in o and H.finish() and "랭크 상한 7" in log(), "gabia 다시 잡기: 세우고 → 가라앉기를 기다렸다가 → 랭크 일곱으로 다시 (점검은 되풀이하지 않는다)")
    c = H.calls(); chk(H.has("END.txt") and c.count("paa1_h__A1_opt") == 2 and all(c.count(x) == 1 for x in set(c) if x not in ("paa1_h__A1_opt",)) and len(c) > n and H.calm(), "gabia 다시 잡기: 돌던 잡 하나만 처음부터 · 나머지는 한 번씩")


CASES = {"걸어 두기": ("kgy", t_wait), "걸기 멈춤": ("kgy", t_wait_bad), "거짓 시작": ("kgy", t_wait_race, [(SH, 'else stop "러너가 멈췄다 — 바로 위의 ⛔ 줄이 까닭이다"; fi', 'else echo "✅ 돌고 있다 (거짓)"; fi')]), "다시 잡기": ("gabia", t_again), "hit2": ("hit2", t_hit2), "gabia": ("gabia", t_gabia), "다름": ("gabia", t_differ), "kgy": ("kgy", t_kgy), "바쁨": ("hit2", t_busy), "세우기": ("kgy", t_halt), "지문": ("hit2", t_pins)}
MUT = {
    "이미 도나": ('2> /dev/null && stop "tmux $T', '2> /dev/null && echo "tmux $T', ["세우기"]), "ORCA 있나": ('[ -x "$O" ] || stop', '[ -x "$O" ] || echo', ["지문"]),
    "지문 목록": ("sha256sum -c --quiet ZN2_PINS && ", "", ["지문"]), "비준": (' check "$SET" --approved', ' check "$SET"', ["지문"]), "gabia 맞대기": ('"$PY" "$D/tools/zn/zn_seed.py" --src', 'true "$PY" "$D/tools/zn/zn_seed.py" --src', ["다름"]),
    "세운 뒤 확인": ('[ -e "$R/.lock" ] && stop "아직', '[ -e "$R/.lock.x" ] && stop "아직', []), "올릴 도구의 지문": ('&& ( cd "$D" && sha256sum -c --quiet ZN2_PINS ) || stop "올릴', '|| stop "올릴', []), "올리기의 기계 이름": ('--label "$1" --pack', '--label hit2 --pack', ["gabia"]),
    "맞대기는 처음만": (' && [ ! -e "$R/RUNNER.json" ]', "", ["gabia"]), "점검 멈춤": ('--min_np 2 ) || stop', "--min_np 2 ) || echo", ["다름"]), "kgy 의 코어 셋": ("MIN=3", "MIN=4", ["kgy"]), "RETRY": ('= 1 ] && echo --retry', "= 2 ] && echo --retry", ["바쁨"]),
    "종 나눔": ('SP="zn_paa3rr_m"', 'SP="zn_paa3rr_m paa3rr_m"', ["hit2"]), "사본 꼴": ('> /dev/null && stop "~/lldvar', '> /dev/null && echo "~/lldvar', ["kgy"]),
    "앞 잡 기다리기": ("while has $PREV; do", "while false; do", ["걸어 두기"], WT), "바쁘면 다시": ('[ -n "$x" ] || {', '{', ["걸어 두기"], WT), "한 번만 걸기": ('has $T && stop "이미', 'has $T && echo "이미', ["걸어 두기"], WT),
    "거짓 ✅": ("{ has $RUN || [ -e \"$R/END.txt\" ]; } && ", "", ["거짓 시작"], WT), "못 받으면 다시": ('{ say "저장소를 못 받았다', '{ exit 1; say "저장소를 못 받았다', ["거짓 시작"], WT), "도는 중이면": ('has $RUN && stop', 'has $RUN && echo', ["걸기 멈춤"], WT), "시작 스크립트의 지문": ('sha256sum -c --quiet - > /dev/null 2>&1 || stop', 'sha256sum -c --quiet - > /dev/null 2>&1 || echo', ["걸기 멈춤"], WT), "다른 까닭이면 끝": ("tail -n 1)\n      [ -n", "tail -n 1); x=${x:-모름}\n      [ -n", ["걸기 멈춤"], WT),
    "멈춤을 말하기": ('else stop "러너가 멈췄다', 'else echo "러너가 멈췄다', ["바쁨"]), "gabia 의 다른 이름": ('*) stop "기계 이름이 없다', '*) M=$HOME/work/zn_day1_repo; K=$HOME/work; A=$HOME/apps; echo "기계 이름', ["지문"]),
}


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="zn2go_")
    try:
        for k, (who, f, *x) in CASES.items():
            if names and k not in names:
                continue
            H = Box(T, who, [*patch, *(x[0] if x else [])])
            try:
                f(H)
            except Exception as x:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(x).__name__} {str(x)[:200]}")
            finally:
                H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def repin():
    s = rd(SH); s2 = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(REPO, m[1].strip()), "rb").read()) + m[1], s)
    d = rd(os.path.relpath(DOC, REPO)); d2 = re.sub(r"[0-9a-f]{64}(?=  \$F)", fp(s2), d)
    w = rd(WT); w2 = re.sub(r"(?<=^START=)[0-9a-f]{64}", fp(s2), w, flags=re.M); d2 = re.sub(r"[0-9a-f]{64}(?=  \$W)", fp(w2), d2)
    for f, x in ((os.path.join(REPO, SH), s2), (os.path.join(REPO, WT), w2), (DOC, d2)):
        open(f, "w", encoding="utf-8").write(x)
    print("스크립트", fp(s2)[:16], "· 문서의 줄", d2.count(fp(s2)), "· 기다리는 것", fp(w2)[:16], d2.count(fp(w2)))


def main():
    if "--repin" in ARGS:
        return repin()
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__)]
    if "--mutate" in ARGS:
        for k, (a, b, cs, *f) in MUT.items():
            t = rd((f or [SH])[0]); assert t.count(a) == 1, (k, t.count(a))
        todo = [k for k in MUT if MUT[k][2]]
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(todo, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, todo)))
        for k, rc in R:
            print(("  빨강 " if rc else "  ⛔ 초록 ") + k)
        red = sum(rc != 0 for _, rc in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    if "--one-mutant" in ARGS:
        a, b, cs, *f = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, [((f or [SH])[0], a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(os.path.relpath(DOC, REPO)); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))
    chk(len(fs) == 8 and [x.count(fp(rd(WT))) for x in fs] == [0] * 5 + [1, 0, 0] and fp(rd(SH)) in rd(WT) and re.findall(r"bash \$W (\w+)", fs[5]) == ["kgy"] and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 1, 1, 0, 0, 0, 0, 0] and [re.findall(r"bash \$F (\w+)", x) for x in fs[:3]] == [[k] for k in KIN] and len(pins) == 8
        and list(short()) == list(KIN) and all(re.findall(r"F=(\S+);", fs[i])[0] in x and x.split()[2] == k for i, (k, v) in enumerate(short().items()) for x in v)
        and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins), "문서: 줄마다 한 줄 · 기계 이름 · 지문이 맞다 (안 맞으면 --repin)")
    sp = [s["name"] for s in json.loads(rd(SET + "/FUNNEL.json"))["species"]]; chk(sorted(sp) == sorted(x for v in KIN.values() for x in v) and all(f'SP="{" ".join(v)}"' in rd(SH) for v in KIN.values()) and all(f"| {k} |" in doc for k in KIN), "세트의 아홉 이름을 세 기계가 하나씩 겹치지 않게 맡는다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH), rd(WT))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH) + rd(WT)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn2go_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn2_start: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
