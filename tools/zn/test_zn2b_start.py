#!/usr/bin/env python3
"""test_zn2b_start.py — Zn 2 단계 둘째 묶음을 우리 기계에서 돌리는 줄들 (kb/projects/zn_step2b_own_machines_2026_12_27.md → zn2b_start.sh) 을 문서에서 뽑아 가짜 gabia · kgy · hit2 에서 돌려 본다.

  python3 tools/zn/test_zn2b_start.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn2b_start.py --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다
  ZN_TEST_OLD_GIT=<git 2.25.1 설치 폴더> · ZN_TEST_PY=<python3.8> python3 …   (kgy 의 줄을 그 옛 git · 그 파이썬으로)

가짜 집 · ORCA · MPI · 원장 · git 서버는 test_zn2_start.py 의 것을 그대로 쓴다. 첫 묶음은 가짜다 — 도는 것은 이름이 같은 tmux 세션으로, 끝난 것은 END.txt 로 흉내 낸다.
⛔ 못 하는 것: 진짜 기계의 셸 · ORCA · 속도 · 메모리는 모른다. 첫 묶음의 진짜 스크립트와 이어서 돌리는 것은 '첫 묶음부터' 경우 하나에서만 본다.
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
ARGS = sys.argv[1:]
sys.path.insert(0, HERE)
import test_zn2_start as t1  # noqa: E402

t0, chk, rd, fp = t1.t0, t1.chk, t1.rd, t1.fp
DOC, SH = "kb/projects/zn_step2b_own_machines_2026_12_27.md", "tools/zn/zn2b_start.sh"
SB, SC, AMEND2 = "db/inputs/zn_step2b_2026_12_24", "db/inputs/zn_step2c_2026_12_25", "D-2026-12-24-zn-binder-cluster-amend2"
L6, I4 = ["paa2r_m", "paa2r_h", "paa3rr_h", "zn_paa2r_m", "zn_paa2r_h", "zn_paa3rr_h"], ["i3_paa2r_m", "i3_paa2r_h", "i3_paa3rr_m", "i3_paa3rr_h"]
KIN, SETOF = {"gabia": L6, "kgy": I4, "hit2": I4}, {"gabia": SB, "kgy": SC, "hit2": SC}
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", rd(DOC), re.S | re.M)]
short = lambda: {m[0]: m[1:] for m in re.findall(r"^\| (\w+) \| `(bash [^`]+ upload)` \| `(bash [^`]+ stop)` \|$", rd(DOC), re.M)}
FAST = [("sleep 5; new", "sleep 0.3; new"), ("for i in $(seq 60); do sleep 0.3", "for i in $(seq 200); do sleep 0.3"), ("x=$y; sleep 60\n", "x=$y; sleep 0.3\n"), ("sleep 300\n", "sleep 1\n"),
        ("다시 본다\"; sleep 600; continue", "다시 본다\"; sleep 1; continue"), ("다시 본다\"; sleep 600\n", "다시 본다\"; sleep 1\n"), ("sleep 5; [ $rc", "sleep 1; [ $rc")]
tally = lambda s: sum(not t["same_as"] for x in json.loads(rd(SETOF_OF(s) + "/FUNNEL.json"))["species"] if x["name"] == s for t in x["tags"])
SETOF_OF = lambda s: SC if s.startswith("i3") else SB


class Two(t1.Box):
    def __init__(self, T, who, patch=(), first="end", **env):
        super().__init__(T, who, **env)
        for rel in (SB, SC):
            shutil.rmtree(os.path.join(self.src, rel), ignore_errors=True); shutil.copytree(os.path.join(REPO, rel), os.path.join(self.src, rel))
        self.R1, self.R = self.R, os.path.join(self.K, "runs", "zn2" + SETOF[who].split("zn_step2")[1]); self.first = self.line; self.amend2()
        fix = lambda x: x.replace("/data/", self.root + "/data/"); fs, i = fences(), list(KIN).index(who)
        self.line, self.watch = fix(fs[i]), fix(fs[3 + i]); self.load, self.halt = (fix(x) for x in short()[who])
        t = fix(rd(SH))
        for a, b in [*FAST, *((a, b) for rel, a, b in patch if rel == SH)]:
            assert t.count(a) == 1, (t.count(a), a)
            t = t.replace(a, b)
        self.put(SH, t); self.line = self.line.replace(fp(rd(SH)), fp(t)); t0.sh(["git", "pull", "-q", "--rebase", self.origin, t0.BR], self.src, self.env, check=False); self.push("second set")
        os.makedirs(self.R1, exist_ok=True)
        if first == "end":
            self.put1("END.txt")

    def put1(self, name):
        open(os.path.join(self.R1, name), "w").write("12-25 13:40:39 종 5 개 끝\n")

    def amend2(self, state="active", rat="ratified", species=None):
        p = os.path.join(self.src, "db/governance/decisions.json"); d = json.load(open(p, encoding="utf-8")); d["decisions"] = [x for x in d["decisions"] if x["id"] != AMEND2]
        d["decisions"].append({"id": AMEND2, "decision_state": state, "ratification": {"state": rat}, "machine": {"species": species or L6 + I4}}); self.put("db/governance/decisions.json", json.dumps(d))

    def finish(self, t=180):
        return self.until(lambda: self.has("END.txt") or self.has("STOPPED.txt"), t) and self.until(lambda: not self.alive("zn2b"), 20)

    def log(self):
        p = os.path.join(self.R, "wait.log"); return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def up(self):
        """올린 것을 새로 받아 → 풀고 → 판독기로 읽는다: [(런 이름, 답이 나온 종)]"""
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); st = SETOF[self.who]; d = os.path.join(C, "db/raw", os.path.basename(st)); out = []
        for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
            t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_funnel.py"), "read", os.path.join(REPO, st), "--work", to, "--json", to + ".json"]); out.append((r, t1.done(json.load(open(to + ".json", encoding="utf-8"))["species"])))
        return out


def whole(H, who):
    """시작 → 끝 → 화면 → 올리기 → 다시 붙이기."""
    o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("⛔" not in o and "✅ 돌고 있다" in o or "✅ 이 기계의 몫이" in o, f"{who}: 첫 묶음이 끝나 있으면 한 줄로 바로 시작한다"); chk("세트 확인 · 종 " in o and "zn-binder-cluster-amend2" in o and f"도는 곳: {who} — 사용자 12-27" in o and o.count("\n== ") == 4 and (not w or w[0] == H.watch.replace("$HOME", H.env["HOME"]).replace(H.root, "")), f"{who}: 네 걸음 · 비준 셋 · 준 watch 줄 = 문서의 줄")
    chk(H.finish() and H.has("END.txt"), f"{who}: 끝까지 간다"); k, n = H.kinds()
    chk(k == KIN[who] and all(sum(c == f"{s}__{t}_sp" for c in H.calls() for t in [c.split("__")[1].rsplit("_", 1)[0]]) == tally(s) for s in k) and len(H.calls()) == len(set(H.calls())), f"{who}: 맡은 {len(k)} 종만 정한 차례로 · 단일점 수가 세트와 같다 · 같은 계산을 두 번 안 한다")
    s = H.screen(); chk("러너     끝" in s and f"종       {len(k)}/{len(k)} 끝" in s, f"{who}: watch 줄이 이 묶음의 화면을 보여 준다"); o = H.go(H.load); up = H.up()
    chk("✅ 올렸다" in o and len(up) == 1 and re.fullmatch(who + r"_\d{4}_\d{6}", up[0][0]) and sorted(up[0][1]) == sorted(KIN[who]), f"{who}: 올리는 줄 → 이 세트의 폴더 → 판독기가 다 읽는다")
    chk(sorted(os.listdir(H.R1)) == ["END.txt"], f"{who}: 첫 묶음의 폴더를 건드리지 않는다"); c = H.calls(); o = H.go(); chk("다 끝나 있다" in o and H.calls() == c and "⛔" not in o and H.load.replace("$HOME", "/home").replace(H.root, "") in o, f"{who}: 끝난 뒤 다시 붙이면 새로 도는 것이 없다 · 올리는 줄을 알려 준다")


def t_gabia(H):
    whole(H, "gabia"); chk(H.calm(), "gabia: 남의 tmux 세션 · 저장소 사본의 판 · 고친 파일은 그대로다")


def t_hit2(H):
    whole(H, "hit2")


def t_kgy(H):
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=3.6,mem=30000,disk=100"); H.tm("new-session", "-d", "-s", "zn2wait", "sleep 900"); o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("✅ 걸어 뒀다 — 이 기계에서 첫 묶음이 끝나고 5 분 뒤에" in o and "⛔" not in o and H.alive("zn2bwait") and w == [H.watch.replace("$HOME", H.env["HOME"]).replace(H.root, "")], "kgy: 첫 묶음이 아직이면 걸린다 · 준 watch 줄 = 문서의 줄")
    H.tm("new-session", "-d", "-s", "zn2", "sleep 900"); H.tm("kill-session", "-t", "=zn2wait"); time.sleep(2.5); s = H.screen(); chk(not H.calls() and "[기다림]" in s and "첫 묶음이 이 기계에서 도는 중" in s and "첫 묶음이 끝나기를 기다린다" in s, "kgy: 첫 묶음이 도는 동안 시작하지 않는다 · 화면이 까닭을 말한다")
    o = H.go(); chk("이미 걸려 있다" in o and "보내 주세요" in o and H.log().count("걸었다") == 1, "⛔음성: 두 번 걸리지 않는다")
    H.tm("kill-session", "-t", "=zn2"); chk(H.until(lambda: "끝나지 않고 멈췄다" in H.log(), 30) and not H.calls() and "끝나지 않고 멈췄다 — 이 화면을 보내 주세요" in H.screen(), "⛔음성: 첫 묶음이 끝나지 않고 멈추면 앞지르지 않고 화면이 알린다")
    H.put1("END.txt"); chk(H.until(lambda: H.alive("zn2b") or H.has("END.txt"), 60) and H.finish() and H.has("END.txt") and H.kinds()[0] == I4, "kgy: 첫 묶음이 끝나면 저절로 시작해 요오드 네 종을 끝까지" + (" (옛 git)" if t1.OLD else "") + (" (옛 파이썬)" if t1.OLDPY else ""))
    chk(H.until(lambda: not H.alive("zn2bwait"), 30) and "✅ 시작했다" in H.log() and "종       4/4 끝" in H.screen(), "kgy: 시작한 뒤에는 기다림이 닫히고 같은 watch 줄이 계산 화면을 보여 준다")
    o = H.go(H.load); up = H.up(); chk("✅ 올렸다" in o and len(up) == 1 and up[0][0].startswith("kgy_") and sorted(up[0][1]) == sorted(I4) and H.calm(), "kgy: 올리는 줄 → 판독기가 넷을 읽는다 · ~/lldvar 는 그대로다")
    t0.sh(["git", "config", "remote.origin.promisor", "true"], H.repo, H.env); o = H.go(); chk("파일 내용을 빼고 받은 사본이다" in o and "보내 주세요" in o, "⛔음성: ~/lldvar 가 파일 내용 없는 사본이면 풀지 않는다")


def t_busy(H):
    host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=10,load={x},mem=30000,disk=100"); put(8)
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {sys.executable} "$@"\n'); H.setenv(PATH=f"{H.root}/hostpy:" + H.env["PATH"]); o = H.go()
    chk("비켜서 쓸 코어가 1 개뿐이다 (최소 4)" in o and "✅ 걸어 뒀다 — 10 분마다" in o and "보내 주세요" not in o and H.alive("zn2bwait") and not H.calls(), "바쁨: 시작 줄이 바쁘면 스스로 걸어 둔다 (줄을 하나 더 붙이지 않는다)")
    chk(H.until(lambda: H.log().count("아직 바쁘다") >= 2, 60) and not H.calls(), "바쁨: 바쁜 동안 되풀이해 본다"); put(1); chk(H.until(lambda: H.alive("zn2b") or H.has("END.txt"), 60) and H.finish() and H.has("END.txt"), "바쁨: 비면 저절로 시작해 끝까지")


def t_stop(H):
    s0, s1 = L6[:2]; j, k = f"{s0}__A1_opt", f"{s1}__A1_sp"; H.setenv(FAKE_ORCA_PLAN=f"{j}=hang"); H.go(); chk(H.until(lambda: H.calls()[-1:] == [j], 60) and H.alive("zn2b"), "세우기: 이완이 도는 중")
    s = H.screen(); chk("러너     도는 중" in s and f"[진행] {s0}" in s, "watch: 지금 도는 잡이 보인다"); n = len(H.calls()); o = H.go(); chk("이미 있다" in o and "== ②" not in o and "보내 주세요" in o and len(H.calls()) == n and H.alive("zn2b"), "⛔음성: 도는 중에 다시 붙이면 아무것도 안 한다")
    o = H.go(H.load); chk("아직 돌고 있다" in o and not H.up(), "⛔음성: 도는 중에는 올리지 않는다"); o = H.go(H.halt)
    chk("✅ 멈췄다" in o and not H.alive("zn2b") and H.alive("b2o3_chain") and not subprocess.run(["pgrep", "-f", H.root + "/.*_opt.inp"], capture_output=True, text=True).stdout.strip(), "세우는 줄: 러너와 ORCA 가 꺼지고 남의 세션은 그대로다")
    H.setenv(FAKE_ORCA_PLAN=f"{k}=mpi"); H.go(); chk(H.finish() and "MPI" in open(os.path.join(H.R, "STOPPED.txt")).read() and H.calls().count(j) == 2 and H.calls().count(f"{s0}__A1_sp") == 1, "같은 줄로 이어 돌면 꺼진 잡만 처음부터 돈다 · ⛔음성: 통신 오류를 만나면 멈춘다"); H.setenv(FAKE_ORCA_PLAN=""); n = len(H.calls()); o = H.go()
    chk("러너가 멈췄다" in o and len(H.calls()) == n and "보내 주세요" in o and not H.alive("zn2bwait"), "⛔음성: 그대로 다시 붙이면 새로 돌리지도 걸지도 않는다"); H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.finish() and H.has("END.txt") and H.calls().count(k) == 2, "RETRY=1 이면 멈춘 잡부터 끝까지 간다")
    H.tm("new-session", "-d", "-s", "zn2", "sleep 900"); H.go(); a = H.alive("zn2bwait"); o = H.go(H.halt); chk(a and "걸어 둔 것을 풀었다" in o and "✅ 멈췄다" in o and not H.alive("zn2bwait") and H.alive("zn2") and H.alive("b2o3_chain"), "세우는 줄: 걸어 둔 것이 풀리고 첫 묶음 · 남의 세션은 그대로다")


def t_pins(H):
    for rel in ("tools/zn/zn_funnel.py", "tools/sdcp/orca_mpi_env.sh", SB + "/SHA256SUMS", SC + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "시작하지 않았다" in o and not H.calls() and not H.alive("zn2bwait"), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 시작하지 않는다"); H.put(rel, t)
    x = sorted(os.listdir(os.path.join(H.src, SB, "starts")))[3]; p = f"{SB}/starts/{x}"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and not H.calls(), "⛔음성: 시작 구조 하나가 바뀌어 있어도 시작하지 않는다"); H.put(p, t)
    H.amend2("proposed", "none"); H.push("a"); o = H.go(); chk("개정 2" in o and "비준돼 있지 않다" in o and not H.calls(), "⛔음성: 개정 2 가 비준돼 있지 않으면 시작하지 않는다"); H.amend2(species=I4 + L6[:5]); H.push("b"); o = H.go(); chk("적지 않은 종이" in o and not H.calls(), "⛔음성: 개정 2 가 적지 않은 종이 있으면 시작하지 않는다")
    H.both("proposed", "none"); H.amend2(); H.push("c"); o = H.go(); chk("비준되지 않았다" in o and not H.calls(), "⛔음성: 개정 1 이 비준돼 있지 않으면 시작하지 않는다"); H.both("active", "ratified"); H.amend2(); H.push("d")
    os.remove(os.path.join(H.R1, "END.txt")); o = H.go(); chk("첫 묶음이 이 기계에서 끝나지 않았다" in o and not H.alive("zn2bwait") and "보내 주세요" in o, "⛔음성: 첫 묶음이 안 끝난 기계에서는 시작하지도 걸지도 않는다"); H.put1("END.txt")
    o = H.go(H.line.replace("bash $F gabia", "bash $F")); chk("기계 이름이 없다" in o and not H.calls(), "⛔음성: 기계 이름이 없으면 멈춘다"); o = H.go(H.line.replace("bash $F gabia", "bash $F gabia strat")); chk("start · watch · stop · upload" in o, "⛔음성: 모르는 할 일이면 멈춘다")
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# x\n"); H.push("e"); o = H.go(); chk("FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다")


def t_chain(H):
    """kgy 의 진짜 첫 묶음 줄 → 그 위에 둘째 묶음 줄 → 저절로 이어서 끝까지."""
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=2.6,mem=30000,disk=100"); o = H.go(H.first); chk("⛔" not in o and "✅" in o, "첫 묶음부터: 진짜 첫 줄이 시작한다"); o = H.go(); a = "✅ 걸어 뒀다" in o; chk(a or "✅" in o, "첫 묶음부터: 그 위에 둘째 줄을 붙인다" + (" (걸렸다)" if a else ""))
    chk(H.until(lambda: H.has("END.txt"), 240) and H.until(lambda: not H.alive("zn2b"), 20) and H.kinds()[0] == t1.KIN["kgy"] + I4 and os.path.exists(os.path.join(H.R1, "END.txt")) and len(H.calls()) == len(set(H.calls())), "첫 묶음부터: 첫 묶음 셋이 끝난 뒤 요오드 넷이 이어진다 (겹치지 않는다)")


CASES = {"gabia": ("gabia", t_gabia), "hit2": ("hit2", t_hit2), "kgy": ("kgy", t_kgy, "off"), "바쁨": ("gabia", t_busy), "세우기": ("gabia", t_stop), "지문": ("gabia", t_pins), "첫 묶음부터": ("kgy", t_chain, "off")}
MUT = {
    "첫 묶음 기다리기": ('while [ "$(first)" != end ]; do', "while false; do", ["kgy"]), "안 끝난 첫 묶음": ('off) stop "첫 묶음이 이', 'off) echo "첫 묶음이 이', ["지문"]), "이미 도나": ('has $T && stop "tmux $T', 'has $T && echo "tmux $T', ["세우기"]),
    "한 번만 걸기": ('has $W && stop "이미', 'has $W && echo "이미', ["kgy"]), "지문 목록": ('&& sha256sum -c --quiet ZN2_PINS && "$PY"', '&& "$PY"', ["지문"]), "비준": (' && "$PY" tools/zn/zn2_ibb.py gate "$SET" || stop', ' || stop', ["지문"]),
    "바쁘면 걸기": ('grep -aqE \'비켜서 쓸 코어가 -?[0-9]+ 개뿐이다\' "$R/start.txt" || exit 1', "exit 1", ["바쁨"]),
    "바쁘면 다시": ('[ -n "$x" ] || {', "{", ["바쁨"]), "종 나눔": ('SP="paa2r_m paa2r_h', 'SP="paa2r_m', ["gabia"]), "올리기의 기계 이름": ('--label "$1" --pack', "--label hit2 --pack", ["gabia"]), "풀기": ('tmux kill-session -t "=$W" 2> /dev/null && say', 'false && say', ["세우기"]),
    "사본 꼴": ('> /dev/null && stop "~/lldvar', '> /dev/null && echo "~/lldvar', ["kgy"]), "RETRY": ("= 1 ] && echo --retry", "= 2 ] && echo --retry", ["세우기"]), "멈춤을 말하기": ('else stop "러너가 멈췄다', 'else echo "러너가 멈췄다', ["세우기"]), "올릴 세트": ('"db/raw/${SET##*/}"', '"db/raw/${SB##*/}"', ["hit2"]),
}


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="zn2b_")
    try:
        for k, (who, f, *x) in CASES.items():
            if names and k not in names:
                continue
            H = Two(T, who, patch, *(x or ["end"]))
            try:
                f(H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:200]}")
            finally:
                H.close()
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
        for k, (a, b, cs) in MUT.items():
            assert rd(SH).count(a) == 1, (k, rd(SH).count(a))
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(MUT, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, MUT)))
        for k, rc in R:
            print(("  빨강 " if rc else "  ⛔ 초록 ") + k)
        red = sum(rc != 0 for _, rc in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    if "--one-mutant" in ARGS:
        a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, [(SH, a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(DOC); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))
    chk(len(fs) == 6 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 1, 1, 0, 0, 0] and [re.findall(r"bash \$F (\w+)", x) for x in fs[:3]] == [[k] for k in KIN] and [re.findall(r"zn2b_start.sh (\w+) watch", x) for x in fs[3:]] == [[k] for k in KIN]
        and list(short()) == list(KIN) and all(x.split()[2] == k for k, v in short().items() for x in v) and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins), "문서: 줄마다 한 줄 · 기계 이름 · 지문이 맞다 (안 맞으면 --repin)")
    both = {st: [s["name"] for s in json.loads(rd(st + "/FUNNEL.json"))["species"]] for st in (SB, SC)}; chk(sorted(both[SB]) == sorted(L6) and sorted(both[SC]) == sorted(I4) and f'SP="{" ".join(L6)}"' in rd(SH) and f'I4="{" ".join(I4)}"' in rd(SH) and all(x in doc for v in KIN.values() for x in v), "두 세트의 열 종을 겹치지 않게 맡는다 · 표와 문서가 같다")
    L = {x["id"]: x for x in json.loads(rd("db/governance/decisions.json"))["decisions"]}[AMEND2]; chk(L["decision_state"] == "active" and set(L6 + I4) == set(L["machine"]["species"]), "진짜 원장의 개정 2 가 active 이고 적은 열 종이 표와 같다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn2b_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn2b_start: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
