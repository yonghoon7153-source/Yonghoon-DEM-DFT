#!/usr/bin/env python3
"""test_red_start.py — SIB 환원 차례의 시작 줄 (kb/projects/sib_reduction_line_2026_12_30.md → red_start.sh) 을 문서에서 뽑아 가짜 kgy 에서 돌려 본다.

  python3 tools/sib/test_red_start.py [이름 …]      … --show 이름 (화면 그대로)      … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/sib/test_red_start.py --repin        도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다 (붙인 뒤에는 쓰지 않는다)
  ZN_TEST_OLD_GIT=<git 2.25.1 설치 폴더> · ZN_TEST_PY=<python3.8>   그 옛 git · 그 파이썬으로

가짜 집 · MPI · git 서버는 tools/zn/test_zn2_start.py 의 것이고, ORCA 는 fake_red.py 다. 세트는 진짜 세트에서 종 둘만 떼어 새로 봉인한 것이라, 시작 구조 전부가 도는지는 여기서 안 본다 (러너의 시험이 본다).
⛔ 못 하는 것: 진짜 기계의 셸 · ORCA · 속도 · 메모리는 모른다. ORCA 6.1.1 이 우리 낱말을 다 받는지도 모른다 — 그것은 줄의 첫 단계 (프로브) 가 본다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); ARGS = sys.argv[1:]
sys.path[:0] = [os.path.join(REPO, "tools", "zn"), HERE]
import test_zn2_start as t1  # noqa: E402
import red_orca as R  # noqa: E402

t0, chk, rd, fp = t1.t0, t1.chk, t1.rd, t1.fp
SH, DOC, SET, CARD = "tools/sib/red_start.sh", "kb/projects/sib_reduction_line_2026_12_30.md", "db/inputs/sib_reduction_2026_12_30", os.path.relpath(R.CARD, REPO)
TM, AHEAD, PICK, OTHER = "sibred", "zn3a", ("na_ec", "bare_ec"), "g0_fec"            # PICK = 시험에서 이 기계의 몫 · OTHER = 세트에는 있지만 남의 몫인 종
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", rd(DOC), re.S | re.M)]
FAST = [("sleep 5; new", "sleep 0.3; new"), ("for i in $(seq 60); do sleep 0.3", "for i in $(seq 200); do sleep 0.3"), ("x0=$WHY; sleep 600", "x0=$WHY; sleep 0.5"), ("x0=; sleep 300", "x0=; sleep 0.5"), ("다시 본다\"; sleep 600\n", "다시 본다\"; sleep 1\n"), ("sleep 5; [ $rc", "sleep 1; [ $rc")]
FILES = re.findall(r"^(?:PINS=\")?[0-9a-f]{64}  ((?:tools|db)/\S+?)\"?$", rd(SH), re.M)
J0, J1, J2 = "na_ec__p1.g", "na_ec__b1.g", "na_ec__b2.g"


class Box(t1.Box):
    def __init__(self, T, patch=()):
        super().__init__(T, "kgy"); os.makedirs(self.K, exist_ok=True); self.R = os.path.join(self.K, "runs", os.path.basename(SET)); s = os.path.join(self.src, SET); shutil.rmtree(s, ignore_errors=True); os.makedirs(s + "/starts")
        d = json.loads(rd(SET + "/SET.json")); d["species"] = [x for x in d["species"] if x["name"] in (*PICK, OTHER)]; d["starts"] = [x for x in d["starts"] if x["species"] in (*PICK, OTHER)]; R.dump(s + "/SET.json", d)
        for x in d["starts"]:
            shutil.copy(os.path.join(REPO, SET, "starts", x["id"] + ".xyz"), s + "/starts/")
        R.seal(s); self.names = [x["id"] for x in d["starts"] if x["species"] in PICK]; t = rd(SH); m = re.search(r'^MINE="[^"]+"$', t, re.M)[0]; t = t.replace(m, f'MINE="{" ".join(PICK)}"')
        for r in [f for f in FILES if f.startswith("tools/")]:
            self.put(r, rd(r))
        for a, b in [*FAST, *patch]:
            assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
        t = t.replace(fp(open(os.path.join(REPO, SET, "SHA256SUMS"), "rb").read()), fp(open(s + "/SHA256SUMS", "rb").read())); self.put(SH, t); fs = fences(); self.line, self.watch, self.load, self.halt = fs[0].replace(fp(rd(SH)), fp(t)), *fs[1:4]
        # 가짜 ORCA 의 첫 줄 = 기계 이름과 집 폴더 — 진짜 출력에도 적혀 있고, 올릴 때 가려져서 지문이 달라진다
        o = os.path.join(self.env["HOME"], "apps/orca-6.1.1/orca"); open(o, "w").write(f"#!/usr/bin/env bash\necho \"job on $(hostname) in $HOME\"\nexec {sys.executable} -B {HERE}/fake_red.py \"$@\"\n"); self.plan = os.path.join(self.root, "plan.json"); self.setenv(FAKE_RED=self.plan, FAKE_RED_LOG=self.root + "/red.log"); self.fake(); self.push("the set")

    def fake(self, **k):
        json.dump(k, open(self.plan, "w"))

    def both(self, state, rat):
        c = os.path.join(self.src, CARD); os.makedirs(os.path.dirname(c), exist_ok=True); shutil.copy(os.path.join(REPO, CARD), c); self.put("db/governance/decisions.json", json.dumps({"decisions": [{"id": R.DECISION, "decision_state": state, "card_sha256": R.sha(c), "ratification": {"state": rat}}]}))

    def ran(self):
        p = self.root + "/red.log"; return open(p).read().split() if os.path.exists(p) else []

    def finish(self, t=300):
        return self.until(lambda: self.has("END.txt") or self.has("STOPPED.txt"), t) and self.until(lambda: not self.alive(TM), 20)

    def log(self):
        p = os.path.join(self.R, "wait.log"); return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def up(self):
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); d = os.path.join(C, "db/raw", os.path.basename(SET)); out = []; msg = t0.sh(["git", "log", "-1", "--format=%s"], C, self.env)
        for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(REPO, "tools/zn/zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to]); o = t0.sh([sys.executable, "-B", os.path.join(REPO, "tools/sib/red_orca.py"), "read", os.path.join(self.src, SET), "--work", to, "--json", to + ".json"]); out.append((r, json.load(open(to + ".json", encoding="utf-8")), o, msg))
        return out


def t_wait(H):
    H.tm("new-session", "-d", "-s", AHEAD, "sleep 900"); o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk("✅ 걸어 뒀다 — Zn 3 단계 앞부분 (tmux zn3a) 이 아직 돈다" in o and "⛔" not in o and f"종 {len(PICK) + 1}" in o and "맡은 종: " + " ".join(PICK) in o and "승인 D-2026-12-30" in o and o.count("\n== ") == 3 and w == [H.watch.replace("$HOME", "/home")] and H.alive(TM + "wait"), "기다림: Zn 이 도는 동안 붙이면 확인만 하고 걸어 둔다 · 준 watch 줄 = 문서의 줄")
    s = H.screen(); o = H.go(); chk("[기다림] Zn 3 단계 앞부분 (tmux zn3a) 이 아직 돈다" in s and "SIB 환원 차례" in s and "이미 걸려 있다" in o and "== ①" not in o and not H.ran(), "기다림: 화면에 까닭이 보이고 · ⛔음성: 두 번 걸지 않는다")
    p = "tools/sib/red_orca.py"; H.put(p, rd(p) + "\n# later\n"); H.push("tool changed later"); t0.sh(["git", "fetch", "-q", "origin", t0.BR], H.repo, H.env); H.tm("kill-session", "-t", "=" + AHEAD)
    chk(H.until(lambda: H.alive(TM) or H.has("END.txt"), 60) and H.finish() and H.has("END.txt") and "✅ 시작했다" in H.log() and "Zn 이 내려갔다" in H.log(), "기다림: Zn 이 내려가면 저절로 시작해 끝까지 — 그 사이 저장소의 도구가 바뀌어도 풀어 둔 것으로")
    if not H.has("END.txt"):
        return
    c = H.ran(); s = H.screen(); o = H.go(H.load); up = H.up()
    chk(c[0] == "probe.g" and len(c) == len(set(c)) and {f"{n}.{'t' if '__t' in n else 'g'}" for n in H.names} <= set(c) and c.index("bare_ec__b1.g") < min(i for i, x in enumerate(c) if x.startswith("na_ec") and x.endswith(".c3")) and not any(x.startswith(OTHER) for x in c), "끝: 시작 구조를 다 돌고 · 기준 계산은 맨 뒤에 · 남의 몫인 종은 안 돈다")
    chk("러너     끝" in s and "종       2/2 끝" in s and "✅ 올렸다" in o and len(up) == 1 and re.fullmatch(r"kgy_\d{4}_\d{6}", up[0][0]) and "SIB 환원 차례 회수" in up[0][3] and "Zn" not in up[0][3], "끝: 화면 · 올리는 줄 → 새 폴더 하나 (커밋 글에 다른 계산의 이름이 없다)")
    chk({k for k, v in up[0][1]["남은_잡"].items() if v == 0} == set(PICK) == set(up[0][1]["전위"]) and not re.search(r"-?\d+\.\d{2,}", up[0][2].split("적었다")[0]), "끝: 올린 것을 다시 풀어 읽으면 두 종이 다 읽히고 · 화면에 숫자가 없다")
    t0.sh(["git", "pull", "-q", "--rebase", H.origin, t0.BR], H.src, H.env); H.put(p, rd(p)); H.push("back"); o = H.go(); chk("다 끝나 있다" in o and H.ran() == c and H.load.replace("$HOME", "/home") in o and H.calm(), "끝: 다시 붙이면 새로 도는 것이 없다 · 남의 세션과 저장소 사본은 그대로다")
    os.remove(os.path.join(H.R, "END.txt")); o = H.go(H.line.replace("bash $F", "ALL=1 bash $F")); H.finish(); n = H.ran()[len(c):]; chk("맡은 종: 전부" in o and H.has("END.txt") and n and all(x.startswith(OTHER) for x in n), "ALL=1 이면 나머지 종까지 여기서 돈다 (끝난 것은 다시 안 돈다)")


def t_stop(H):
    H.fake(**{J1: {"모드": "hang"}}); o = H.go(); chk(H.until(lambda: H.ran()[-1:] == [J1], 90) and H.alive(TM) and "✅ 돌고 있다" in o and "걸었다" not in H.log(), "세우기: 앞 계산이 없으면 바로 시작한다")
    s = H.screen(); n = len(H.ran()); o = H.go(); chk("러너     도는 중" in s and "[진행] na_ec" in s and J1 in s and "이미 있다" in o and "== ①" not in o and "보내 주세요" in o and len(H.ran()) == n, "watch 에 지금 잡이 보인다 · ⛔음성: 도는 중에 다시 붙이면 아무것도 안 한다")
    o = H.go(H.load); chk("아직 돌고 있다" in o and not H.up(), "⛔음성: 도는 중에는 올리지 않는다"); o = H.go(H.halt); chk("✅ 멈췄다" in o and not H.alive(TM) and H.alive("b2o3_chain") and not subprocess.run(["pgrep", "-f", H.root + f"/.*{J1}.inp"], capture_output=True, text=True).stdout.strip(), "세우는 줄: 러너와 ORCA 가 꺼지고 남의 세션은 그대로다")
    if H.alive(TM):
        return
    H.fake(**{J2: {"모드": "mpi"}}); H.go(); chk(H.finish() and "MPI" in open(os.path.join(H.R, "STOPPED.txt")).read() and H.ran().count(J1) == 2 and H.ran().count(J0) == 1, "같은 줄로 이어 돌면 꺼진 잡만 처음부터 · ⛔음성: 통신 오류를 만나면 멈춘다")
    H.fake(); n = len(H.ran()); o = H.go(); chk("러너가 멈췄다" in o and len(H.ran()) == n and "보내 주세요" in o and not H.alive(TM + "wait"), "⛔음성: 그대로 다시 붙이면 새로 돌리지도 걸지도 않는다")
    H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.finish() and H.has("END.txt") and H.ran().count(J2) == 2 and H.ran().count(J1) == 2, "RETRY=1 이면 그 잡만 한 번 더 돌고 끝까지 간다")


def t_busy(H):
    host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=8,load={x},mem=30000,disk=100"); put(7); H.fake(**{J0: {"모드": "hang"}})
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {sys.executable} "$@"\n'); H.setenv(PATH=f"{H.root}/hostpy:" + H.env["PATH"]); o = H.go(H.line.replace("bash $F", "ALL=1 bash $F"), plain=True)
    chk(re.search(r"비켜서 쓸 코어가 -?\d+ 개뿐이다 \(최소 3\)", o) and "✅ 걸어 뒀다 — 10 분마다" in o and H.alive(TM + "wait") and not H.ran(), "바쁨: 다른 프로그램이 바쁘면 스스로 걸어 둔다")
    chk(H.until(lambda: H.log().count("아직 바쁘다") >= 2, 60) and not H.ran(), "바쁨: 바쁜 동안 되풀이해 본다"); put(1); chk(H.until(lambda: H.ran()[-1:] == [J0], 90) and H.until(lambda: "✅ 시작했다" in H.log(), 60) and H.alive(TM), "바쁨: 비면 저절로 시작한다"); chk(re.findall(r"· 종 (\d+) ·", open(os.path.join(H.R, "runner.log"), encoding="utf-8").read())[-1:] == [str(len(PICK) + 1)], "바쁨: 걸어 둘 때 붙인 ALL=1 이 저절로 시작할 때도 남아 있다")
    H.until(lambda: not H.alive(TM + "wait"), 20); H.go(H.halt); H.tm("new-session", "-d", "-s", AHEAD, "sleep 900"); H.go(H.line, plain=True); o = H.go(H.halt); chk("걸어 둔 것을 풀었다" in o and not H.alive(TM + "wait") and H.alive(AHEAD) and H.alive("b2o3_chain"), "세우는 줄: 걸어 둔 것이 풀리고 Zn 의 세션은 그대로다")


def t_pins(H):
    still = lambda o: not H.alive(TM + "wait") and not H.alive(TM) and not H.ran() and "보내 주세요" in o
    for rel in ("tools/sib/red_orca.py", "tools/zn/zn_orca.py", "tools/sdcp/orca_mpi_env.sh", SET + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "시작하지 않았다" in o and still(o), f"⛔음성: {rel.split('/')[-1]} 가 바뀌어 있으면 시작하지 않는다"); H.put(rel, t); H.push("back")
    p = f"{SET}/starts/{H.names[3]}.xyz"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and still(o), "⛔음성: 시작 구조 하나가 바뀌어 있어도 시작하지 않는다"); H.put(p, t)
    H.both("proposed", "none"); H.push("a"); o = H.go(); chk("카드가 아직 승인되지 않았다" in o and still(o), "⛔음성: 카드가 승인돼 있지 않으면 시작하지 않는다"); H.both("active", "ratified"); H.put(CARD, rd(CARD) + "\n"); H.push("b"); o = H.go(); chk("카드가 승인한 판과 다르다" in o and still(o), "⛔음성: 승인한 뒤에 카드가 바뀌어 있어도 시작하지 않는다"); H.both("active", "ratified"); H.push("c")
    x = os.path.join(H.env["HOME"], "apps/orca-6.1.1/orca"); os.rename(x, x + "x"); o = H.go(); chk("ORCA 가 없다" in o and still(o), "⛔음성: ORCA 가 없으면 멈춘다"); os.rename(x + "x", x); o = H.go(H.line.replace("bash $F", "bash $F strat")); chk("start · watch · stop · upload" in o and still(o), "⛔음성: 모르는 말에는 아무것도 안 한다")
    H.tm("new-session", "-d", "-s", AHEAD, "sleep 900"); H.go(); f = os.path.join(open(os.path.join(H.R, "TOOLS")).read().strip(), "tools/sib/red_orca.py"); open(f, "a").write("\n"); H.tm("kill-session", "-t", "=" + AHEAD)
    chk(H.until(lambda: "⛔ 시작이 멈췄다" in H.log(), 40) and not H.ran() and H.until(lambda: "[멈춤] 걸려 있지 않다" in H.screen(), 10), "⛔음성: 기다리는 사이 풀어 둔 도구가 바뀌면 시작하지 않는다 — 화면이 알린다")
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# x\n"); H.push("e"); o = H.go(); chk("FAILED" in o and "CPU ORCA" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다")


CASES = {"기다림": t_wait, "세우기": t_stop, "바쁨": t_busy, "지문": t_pins}
MUT = {"이미 도나": ('has $T && stop "tmux $T', 'has $T && echo "tmux $T', "세우기"), "한 번만 걸기": ('has $W && stop "이미', 'has $W && echo "이미', "기다림"), "ORCA": ('[ -x "$O" ] || stop', '[ -x "$O" ] || echo', "지문"), "Zn 기다리기": ("{ has zn3a || has zn3await; } &&", "false &&", "기다림"),
       "지문 목록": ('sha256sum -c --quiet SIB_PINS && "$PY" tools/sib/red_orca.py', '"$PY" tools/sib/red_orca.py', "지문"), "승인": ('check "$SET" --approved', 'check "$SET"', "지문"), "풀어 둔 것으로": ('D=$(cat "$R/TOOLS" 2> /dev/null) && check "$D" || stop "풀어', 'prep; check "$D" || stop "풀어', "기다림"), "다시 확인": ('&& check "$D" || stop "풀어', '|| stop "풀어', "지문"),
       "바쁘면 걸기": ("grep -aqE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다' \"$R/start.txt\" || exit 1", "exit 1", "바쁨"), "바쁘면 다시": ('[ -n "$x" ] || {', "{", "바쁨"), "RETRY": ("= 1 ] && echo --retry", "= 2 ] && echo --retry", "세우기"), "올리기의 기계 이름": ("--label kgy", "--label ibb", "기다림"), "제 몫만": ('|| echo "--species $MINE"', "|| true", "기다림"), "걸어 둔 전부": (' ALL=${ALL:-0} exec bash', " exec bash", "바쁨"), "전부": ('$([ "${ALL:-0}" = 1 ] || echo "--species $MINE")', "--species $MINE", "기다림"),
       "풀기": ('tmux kill-session -t "=$W" 2> /dev/null && say', "false && say", "바쁨"), "세우기": ('tmux kill-session -t "=$T" 2> /dev/null ||', "false ||", "세우기")}


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="sibred_")
    try:
        for k in names or CASES:
            H = None
            try:
                H = Box(T, patch); CASES[k](H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:120]} … {str(e)[-400:]}")
            finally:
                H and H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def repin():
    s2 = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(REPO, m[1].strip()), "rb").read()) + m[1], rd(SH)); d2 = re.sub(r"[0-9a-f]{64}(?=  \$F)", fp(s2), rd(DOC))
    for f, x in ((SH, s2), (DOC, d2)):
        open(os.path.join(REPO, f), "w", encoding="utf-8").write(x)
    print("스크립트", fp(s2)[:16], "· 문서의 줄", d2.count(fp(s2)))


def main():
    if "--repin" in ARGS:
        return repin()
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__)]
    if "--mutate" in ARGS:
        pick = {k: v for k, v in MUT.items() if not names or k in names}; bad = [k for k, v in pick.items() if rd(SH).count(v[0]) != 1]; assert not bad, bad
        with ThreadPoolExecutor(3) as ex:
            Q = list(zip(pick, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1500), pick)))
        good = lambda r: r.returncode == 1 and "끝까지 못 갔다" not in r.stdout; red = sum(good(r) for _, r in Q)
        for k, r in Q:
            print(("  빨강 " if good(r) else "  ⛔ 확인 ") + k + ("" if good(r) else "\n" + r.stdout[-600:]))
        print(f"  변이 {red}/{len(Q)} 빨강"); return 0 if red == len(Q) else 1
    if "--one-mutant" in ARGS:
        a, b, c = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run([c], [(a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(DOC); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH)); chk(len(fs) == 4 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 0, 0, 0] and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins) and len(pins) == 8, "문서: 줄마다 한 줄 · 지문이 맞다 (안 맞으면 --repin)")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="sibred_all_") as D, ThreadPoolExecutor(3) as ex:
            Q = list(ex.map(lambda k: subprocess.run([*me, "--case", os.path.join(D, k + ".json"), k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True), CASES)); [print(r.stdout, end="") for r in Q]
            for k in CASES:
                j = json.load(open(os.path.join(D, k + ".json"), encoding="utf-8")) if os.path.exists(os.path.join(D, k + ".json")) else {"ok": 0, "bad": 1, "screens": []}; t0.OK += j["ok"]; t0.BAD += j["bad"]
    print(f"통과 {t0.OK} · 실패 {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
