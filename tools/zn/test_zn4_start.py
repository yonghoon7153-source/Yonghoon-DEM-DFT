#!/usr/bin/env python3
"""test_zn4_start.py — '앞 묶음이 끝나면 저절로 시작하는' 줄들을 문서에서 뽑아 가짜 기계에서 돌려 본다.

  4 단계 (물을 하나씩 떼기 · gabia)            kb/projects/zn_step4_desolvation_2026_12_28.md → zn4_start.sh (아무것도 안 적으면 이것)
  3 단계 앞부분 (황산 이온 · 셀룰로스 · kgy)    kb/projects/zn_step3a_exchange_2026_12_28.md → zn3a_start.sh (--line=3a)
  4 단계의 한 종을 두 배로 (gabia)             kb/projects/zn_step4b_double_starts_….md → zn4b_start.sh (--line=4b)
  3 단계 나머지 (PVDF · PAA · hit2 와 gabia)    kb/projects/zn_step3b_binders_….md → zn3b_start.sh (--line=3b-hit2 · --line=3b-gabia)
  6 단계 (I₂ · I₃⁻ · 묶음 6a · 6b)             kb/projects/zn_step6a_iodine_….md → zn6a_start.sh (--line=6a-<기계>) · zn_step6b_… → zn6b_start.sh (--line=6b-<기계>)

  python3 tools/zn/test_zn4_start.py [--line=…] [이름 …]       … --show 이름 (화면 그대로)       … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn4_start.py [--line=…] --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다 (붙인 뒤에는 쓰지 않는다)

가짜 집 · ORCA · MPI · 원장 · git 서버는 test_zn2_start.py 의 것이다. 먼저 끝나야 하는 계산 (zn2d · zn2e · zn4) 은 이름만 같은 tmux 세션과 폴더로 흉내 낸다.
⛔ 못 하는 것: 진짜 기계의 셸 · ORCA · 속도 · 메모리는 모른다. ORCA 6.1.1 이 radius[30] 과 wB97X-D4 를 받는지도 모른다.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
ARGS = sys.argv[1:]
sys.path.insert(0, HERE)
import test_zn2_start as t1  # noqa: E402
import zn_strip as zs  # noqa: E402
import zn_bind as zb  # noqa: E402

t0, chk, rd, fp = t1.t0, t1.chk, t1.rd, t1.fp
LINE = next((x[7:] for x in ARGS if x.startswith("--line=")), "4")
KG, B3, I6, D4 = LINE == "3a", LINE.startswith("3b-"), LINE[:3] in ("6a-", "6b-"), LINE == "4b"; BX = B3 or I6           # 줄마다 다른 것: 기계 · 세션 이름 · 문서 · 세트 · 도구 · 비켜서 쓸 코어의 최소 · 먼저 끝나야 하는 계산
if B3:
    import zn_rank as zr  # noqa: E402 — 이 모듈은 zn_bind 의 이름 읽기를 바꾼다 — 다른 줄을 볼 때는 부르지 않는다
if I6:
    import zn_iodine as zi  # noqa: E402 — 이것도 러너의 종 · 꼴을 바꾼다
newest = lambda pat: sorted(glob.glob(os.path.join(REPO, pat)))[-1][len(REPO) + 1:]
G6 = LINE.split("-") if I6 else ["", ""]; SH6 = f"tools/zn/zn{G6[0]}_start.sh"      # 6 단계는 기계 · 앞 계산을 스크립트의 표에서 읽는다
A6 = (re.findall(rf"^  {G6[1]}\) QT=(\w+); Q=(\w+);", open(os.path.join(REPO, SH6), encoding="utf-8").read(), re.M) or [("", "")])[0] if I6 else ("", "")
WHO, TM, TOOL, MIN, AHEAD, WORD, SH = {"4": ("gabia", "zn4", "tools/zn/zn_strip.py", 4, "zn2d", "둘째 묶음", "tools/zn/zn4_start.sh"), "3a": ("kgy", "zn3a", "tools/zn/zn_bind.py", 3, "zn2d", "둘째 묶음", "tools/zn/zn3a_start.sh"),
    "4b": ("gabia", "zn4b", "tools/zn/zn_strip2x.py", 4, "zn4", "앞 계산", "tools/zn/zn4b_start.sh"),
    "3b-hit2": ("hit2", "zn3b", "tools/zn/zn_rank.py", 4, "zn2e", "앞 계산", "tools/zn/zn3b_start.sh"), "3b-gabia": ("gabia", "zn3b", "tools/zn/zn_rank.py", 4, "zn4", "앞 계산", "tools/zn/zn3b_start.sh"),
    LINE if I6 else "": (G6[1], "zn" + G6[0], "tools/zn/zn_iodine.py", 3 if G6[1] == "kgy" else 4, A6[0], "앞 계산", SH6)}[LINE]
DOC, SET = (newest("kb/projects/zn_step4b_double_starts_*.md"), newest("db/inputs/zn_step4b_*")) if D4 else (newest("kb/projects/zn_step3b_binders_*.md"), newest("db/inputs/zn_step3b_*")) if B3 else (newest(f"kb/projects/zn_step{G6[0]}_iodine_*.md"), newest(f"db/inputs/zn_step{G6[0]}_*")) if I6 else ("kb/projects/zn_step3a_exchange_2026_12_28.md", "db/inputs/zn_step3a_2026_12_28") if KG else ("kb/projects/zn_step4_desolvation_2026_12_28.md", "db/inputs/zn_step4_2026_12_28")
RUN = os.path.basename(SET).replace("zn_step", "zn"); ARG = f" {WHO}" if BX else ""       # ARG = 스크립트에 붙이는 기계 이름
SP = {m[0]: m[1].split() for m in re.findall(r'^  (\w+)\) .*? SP="([^"]+)"', open(os.path.join(REPO, SH), encoding="utf-8").read(), re.M)}
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", rd(DOC), re.S | re.M)]
FAST = [("sleep 5; new", "sleep 0.3; new"), ("for i in $(seq 60); do sleep 0.3", "for i in $(seq 200); do sleep 0.3"), ("x0=$WHY; sleep 600", "x0=$WHY; sleep 0.5"), ("x0=; sleep 300", "x0=; sleep 0.5"),
        ("다시 본다\"; sleep 600\n", "다시 본다\"; sleep 1\n"), ("sleep 5; [ $rc", "sleep 1; [ $rc")]
zf_K = lambda s: zs.F.RULE["starts"][s["kind"]]
NB = len(SP) if BX else 1
SPEC = json.loads(rd(SET + "/FUNNEL.json"))["species"] if os.path.exists(os.path.join(REPO, SET, "FUNNEL.json")) else []
JOBS = [f"{s['name']}__{t['tag']}" for s in SPEC if s["mode"] == "both" for t in s["tags"] if not t["same_as"]]
FULL = zb.SETS[os.path.basename(SET)] if KG else [s["name"] for s in SPEC] if I6 else list(zr.GIVEN) + zr.of(SET) if B3 else ["coo_w4_out1"] if D4 else zs.ORDER
ORDER = SP[WHO] if BX else FULL; JOBS = [x for x in JOBS if x.split("__")[0] in ORDER]
EXT = {s["name"]: s["extra"] for s in SPEC}; BAD1 = next(n for n in ORDER if "hy" in EXT[n]) if I6 else {"4": "h2o", "4b": "coo_w4_out1", "3a": "so4_w5", "3b-hit2": "paa3rr_m", "3b-gabia": "paa3rr_d_w4"}[LINE]      # ORCA 가 혼성 범함수의 낱말을 안 받는 첫 종
QUIET = KG or LINE == "3b-gabia" or I6 or D4      # 안 되는 확인 잡이 첫 잡이 아니어서, 시작하는 화면에는 나올 때도 안 나올 때도 있는 줄 (끝까지 도는지는 '기다림' 이 본다)
SKIP = ",".join(f"{x}_hy=syntax" for x in ([x for x in JOBS if x.startswith(BAD1 + "__")] or [BAD1 + "__R1"]))
TWO = [n for n in ORDER if any(s["name"] == n and s["mode"] == "both" and len(s["tags"]) > 1 for s in SPEC)]      # 훑은 것을 차례대로 도는 종
J1, J2, J3 = {"4": ("coo_w5__R1_go", "coo_w5__R1_gf", "w6__A1_opt"), "4b": tuple(f"coo_w4_out1__A{k}_opt" for k in (1, 2, 3)), "3a": ("so4_w5__A1_opt", "so4_w5__A1_fq", "so4__A1_opt"), "3b-hit2": ("pvdf_w5__A1_opt", "pvdf_w5__A1_fq", "pvdf__A1_opt"), "3b-gabia": ("paa3rr_d_w4__A1_opt", "paa3rr_d_w4__A1_fq", "paa3rr_d__A1_opt"), LINE if I6 else "": (TWO[0] + "__A1_opt", TWO[0] + "__A1_fq", TWO[1] + "__A1_opt") if I6 else ()}[LINE]      # 한 종의 잇따르는 두 잡 · 다음 종의 첫 이완

class Strip4(t1.Box):
    def __init__(self, T, patch=()):
        super().__init__(T, WHO); fix = lambda x: x if WHO != "gabia" else x.replace("/data/", self.root + "/data/")
        self.R, self.Q = (os.path.join(self.K, "runs", k) for k in (RUN, A6[1] or AHEAD + "_2026_12_28")); shutil.copytree(os.path.join(REPO, SET), os.path.join(self.src, SET)); t = fix(rd(SH))
        for a, b in [*FAST, *patch]:
            assert t.count(a) == 1, (t.count(a), a)
            t = t.replace(a, b)
        self.put(SH, t); fs = [fix(x) for x in fences()][4 * (LINE == "3b-gabia") + (4 * list(SP).index(WHO) if I6 else 0):]; self.line, self.watch, self.load, self.halt = fs[0].replace(fp(rd(SH)), fp(t)), *fs[1:4]; self.push("the set")

    def both(self, state, rat, early="active"):
        super().both(state, rat)
        if KG and early:                                 # 3 단계 앞부분은 개정 5 (사슬 길이보다 먼저 돌린다) 도 본다
            p = os.path.join(self.src, "db/governance/decisions.json"); d = json.load(open(p, encoding="utf-8"))
            d["decisions"].append({"id": zb.EARLY, "decision_state": early, "ratification": {"state": "ratified" if early == "active" else "none"}, "machine": {"set": SET, "species": ORDER}}); self.put("db/governance/decisions.json", json.dumps(d))

    def ahead(self, end=False, run=False):
        os.makedirs(self.Q, exist_ok=True)
        if end:
            open(os.path.join(self.Q, "END.txt"), "w").write("12-29 04:40:39 종 3 개 끝\n")
        if run:
            self.tm("new-session", "-d", "-s", AHEAD, "sleep 900")

    def finish(self, t=900):
        return self.until(lambda: self.has("END.txt") or self.has("STOPPED.txt"), t) and self.until(lambda: not self.alive(TM), 20)

    def extra(self):
        """3 단계 나머지의 판독은 앞 단계 둘과 사슬 길이의 판독 파일을 받는다 — 여기서는 빈 것과 굳은 척한 것."""
        f, g = (os.path.join(self.root, x) for x in ("none.json", "chain.json")); open(f, "w").write('{"종": []}'); open(g, "w", encoding="utf-8").write('{"말": "사슬 3 으로 굳힌다 — 시험용"}'); return ["--step3a", f, "--step4", f, "--chain", g] if B3 else []

    def log(self):
        p = os.path.join(self.R, "wait.log"); return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def up(self):
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); d = os.path.join(C, "db/raw", os.path.basename(SET)); out = []
        for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
            t0.sh([sys.executable, "-B", os.path.join(REPO, TOOL), "read", os.path.join(REPO, SET), "--work", to, *self.extra(), "--json", to + ".json"]); J = json.load(open(to + ".json", encoding="utf-8"))
            out.append((r, t1.done(J["종"]), [x["종"] for x in J["종"] if set(x["고른_것"]) == {"줄임", "카드"}], J["바인더" if B3 else "토막" if I6 else "표"]))
        return out


def t_wait(H):
    H.setenv(FAKE_ORCA_PLAN=SKIP); H.ahead(run=True); o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk(f"✅ 걸어 뒀다 — {WORD} (tmux {AHEAD}) 이 아직 돈다" in o and "⛔" not in o and f"세트 확인 · 종 {len(FULL)}" in o and "비준" in o and o.count("\n== ") == 3 and w == [H.watch.replace(H.root, "").replace("$HOME", "/home")] and H.alive(TM + "wait") and H.alive(AHEAD), "기다림: 앞 계산이 도는 동안 붙이면 확인만 하고 걸어 둔다 · 준 watch 줄 = 문서의 줄")
    s = H.screen(); o = H.go(); chk(f"[기다림] {WORD} (tmux {AHEAD}) 이 아직 돈다" in s and {"4": "4 단계 (물을 하나씩 떼기) · gabia", "4b": "4 단계의 한 종 다시 (시작 수 두 배) · gabia", "3a": "3 단계 앞부분 (황산 이온 · 셀룰로스) · kgy", "3b-hit2": "3 단계 나머지 (PVDF · PAA 사슬 3) · hit2", "3b-gabia": "3 단계 나머지 (이웃한 –COO⁻ 둘) · gabia"}.get(LINE, {"6a": "6 단계 앞 묶음 (", "6b": "6 단계 뒤 묶음 ("}.get(G6[0])) in s and f"· {WHO} ·" in s and "기록" in s and "이미 걸려 있다" in o and "== ①" not in o and H.log().count("걸었다") == 1, "기다림: 까닭이 화면에 나온다 · ⛔음성: 두 번 걸리지 않는다")
    p = TOOL; H.put(p, open(os.path.join(H.src, p), encoding="utf-8").read() + "\n# later\n"); H.push("tool changed later"); t0.sh(["git", "fetch", "-q", *["--depth", "1"] * (WHO == "hit2"), "origin", t0.BR], H.repo, H.env); H.tm("kill-session", "-t", "=" + AHEAD)
    chk(H.until(lambda: "끝나지 않은 채 꺼져 있다" in H.log(), 20) and "끝나지 않은 채 꺼져 있다" in H.screen() and H.alive(TM + "wait") and not H.calls() and not H.alive(TM), "⛔음성: 둘째 묶음이 끝나지 않고 꺼졌으면 시작하지 않는다 — 화면이 알린다")
    H.ahead(end=True); chk(H.until(lambda: H.alive(TM) or H.has("END.txt"), 60) and H.finish() and H.has("END.txt") and "✅ 시작했다" in H.log() and f"{WORD}이 끝났다" in H.log(), "기다림: 둘째 묶음이 끝나면 저절로 시작해 끝까지 — 그 사이 저장소의 도구가 바뀌고 다른 줄이 새 판을 받아 놔도 풀어 둔 것으로")
    if not H.has("END.txt"):
        return                                           # 끝까지 못 갔으면 위에서 이미 빨강이다
    c, end = H.calls(), lambda k: [x for x in c if x.endswith("_" + k)]; many = [s["name"] for s in SPEC if s["mode"] == "both" and s["name"] in ORDER]
    chk(sorted(x[:-3] for x in end("sp")) == sorted(JOBS) and list(dict.fromkeys(x.split("__")[0] for x in c)) == ORDER and len(c) == len(set(c)) and [len(end(k)) for k in ("go", "rz", "hy")] == ([0, sum("w" in n for n in ORDER), len(ORDER)] if KG else [0, sum(zr.has_zn(n) for n in ORDER), len(ORDER)] if B3 else [0, *(sum(k in EXT[n] for n in ORDER) for k in ("rz", "hy"))] if I6 else [1, 1, 1] if D4 else [len(many) + 1, len(many) + 2, len(zs.FIRST) + 2]), f"기다림: 종 {len(ORDER)} 개를 정한 차례로 · 단일점 {len(JOBS)} · 덧잡은 고른 구조 하나에만 · 같은 계산을 두 번 안 한다")
    s = H.screen(); o = H.go(H.load); up = H.up(); T = up[0][3]
    chk("러너     끝" in s and f"종       {len(ORDER)}/{len(ORDER)} 끝" in s and RUN in s and "(안 됨 1)" in s and "✅ 올렸다" in o and len(up) == 1 and re.fullmatch(WHO + r"_\d{4}_\d{6}", up[0][0]) and up[0][1] == ORDER and up[0][2] == many, f"끝: 화면 · 올리는 줄 → 새 세트의 폴더 → 판독기가 종 {len(ORDER)} 개를 다 읽는다")
    if B3:
        chk(set(T) == {x for x, _ in zr.BINDERS} and all(x["토막"] is None for x in T.values()), "끝: ⛔음성: 앞 단계의 값이 없으면 교환의 표는 '아직' 이다")
    elif I6:
        chk(len(T) == 10 and all(x["말"] in ("아직", "붙는다", "밀려난다", "가르지 못한다", "안 붙는다") or x["말"] for x in T), "끝: 토막 다섯 × 요오드종 둘의 말이 나온다 (다른 기계의 몫은 '아직')")
    elif KG:
        full = [[x[k] is not None for k in ("E", "G", "반지름E", "혼성E")] for x in T]
        chk(len(T) == 8 and all(x[:2] == [True, True] for x in full) and full[0] == [True] * 4 and full[1] == [True, True, True, False] and T[0]["식"].startswith("황산 이온: 물 낀 쌍 → 맞닿은 쌍 (나온"), "끝: 교환의 표 여덟 줄이 채워지고 · ⛔음성: ORCA 가 낱말을 안 받은 종이 낀 혼성 칸은 빈 채로")
    elif D4: chk(T is None, "끝: 앞 결과를 주지 않으면 표를 내지 않는다 (합치는 법은 zn_strip2x.py 의 시험이 본다)")
    else: chk([len(T[k]) for k in ("먼", "곁")] == [11, 4] and all(r[k] is not None for q in ("먼", "곁") for r in T[q] for k in ("물속E", "물속G")) and T["먼"][0]["혼성E"] is None and all(r["반지름E"] is not None for r in T["먼"]) and T["첫_단계의_말"].startswith(("갈리지", "Zn 반지름", "아직 — 확인 값이 없다 (혼성E)")), "끝: 단계별 표가 채워지고 · ⛔음성: ORCA 가 낱말을 안 받은 혼성 칸은 빈 채로 — 문장을 쓰지 않는다")
    t0.sh(["git", "pull", "-q", "--rebase", H.origin, t0.BR], H.src, H.env); H.put(p, open(os.path.join(REPO, p), encoding="utf-8").read()); H.push("back"); o = H.go()
    chk("다 끝나 있다" in o and H.calls() == c and "⛔" not in o.split("== ④")[0] and H.load.replace(H.root, "").replace("$HOME", "/home") in o and sorted(os.listdir(H.Q)) == ["END.txt"] and H.calm(), "끝: 다시 붙이면 새로 도는 것이 없다 · 둘째 묶음의 폴더 · 남의 세션 · 저장소 사본은 그대로다")


def t_stop(H):
    H.ahead(end=True); j, k = J1, J2; H.setenv(FAKE_ORCA_PLAN=f"{j}=hang" + ("" if QUIET else "," + SKIP)); o = H.go(); chk(H.until(lambda: H.calls()[-1:] == [j], 90) and H.alive(TM) and "걸었다" not in H.log() and "✅ 돌고 있다" in o and (QUIET or "못 냄: 입력 문법" in o), "세우기: 앞 계산이 끝나 있으면 한 줄로 바로 시작한다 · 확인 잡이 안 돼도 이어 돈다")
    s = H.screen(); n = len(H.calls()); o = H.go(); chk("러너     도는 중" in s and f"[진행] {j.split('__')[0]}" in s and "이미 있다" in o and "== ①" not in o and "보내 주세요" in o and len(H.calls()) == n, "watch 에 지금 잡이 보인다 · ⛔음성: 도는 중에 다시 붙이면 아무것도 안 한다")
    o = H.go(H.load); chk("아직 돌고 있다" in o and not H.up(), "⛔음성: 도는 중에는 올리지 않는다"); o = H.go(H.halt)
    chk("✅ 멈췄다" in o and not H.alive(TM) and H.alive("b2o3_chain") and not subprocess.run(["pgrep", "-f", H.root + f"/.*{j}.inp"], capture_output=True, text=True).stdout.strip(), "세우는 줄: 러너와 ORCA 가 꺼지고 남의 세션은 그대로다")
    if H.alive(TM):
        return                                           # 안 꺼졌으면 위에서 이미 빨강이다 — 매달린 잡을 끝까지 기다리지 않는다
    H.setenv(FAKE_ORCA_PLAN=f"{k}=mpi"); H.go(); chk(H.finish() and "MPI" in open(os.path.join(H.R, "STOPPED.txt")).read() and H.calls().count(j) == 2, "같은 줄로 이어 돌면 꺼진 잡만 처음부터 · ⛔음성: 통신 오류를 만나면 멈춘다"); H.setenv(FAKE_ORCA_PLAN=J3 + "=hang"); n = len(H.calls()); o = H.go()
    chk("러너가 멈췄다" in o and len(H.calls()) == n and "보내 주세요" in o and not H.alive(TM + "wait"), "⛔음성: 그대로 다시 붙이면 새로 돌리지도 걸지도 않는다"); H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.until(lambda: H.calls()[-1:] == [J3], 60) and H.calls().count(k) == 2 and H.calls().count(j) == 2, "RETRY=1 이면 그 잡만 한 번 더 돌고 다음 종으로 간다")


def t_busy(H):
    H.ahead(end=True); host = os.path.join(H.root, "host.txt"); put = lambda x: open(host, "w").write(f"cores=8,load={x},mem=30000,disk=100"); put(6 + (MIN == 3)); H.setenv(FAKE_ORCA_PLAN=J1 + "=hang")
    H.exe("hostpy/python3", f'#!/bin/sh\nZN_ORCA_TEST_HOST=$(cat {host}) exec {sys.executable} "$@"\n'); H.setenv(PATH=f"{H.root}/hostpy:" + H.env["PATH"]); o = H.go(H.line, plain=True)
    chk(re.search(rf"비켜서 쓸 코어가 -?\d+ 개뿐이다 \(최소 {MIN}\)", o) and "✅ 걸어 뒀다 — 10 분마다" in o and H.alive(TM + "wait") and not H.calls(), "바쁨: 다른 프로그램이 바쁘면 스스로 걸어 둔다")
    chk(H.until(lambda: H.log().count("아직 바쁘다") >= 2, 60) and not H.calls(), "바쁨: 바쁜 동안 되풀이해 본다"); put(1); chk(H.until(lambda: H.calls()[-1:] == [J1], 90) and H.until(lambda: "✅ 시작했다" in H.log(), 60) and H.alive(TM), "바쁨: 비면 저절로 시작한다")
    H.until(lambda: not H.alive(TM + "wait"), 20); H.go(H.halt); os.remove(os.path.join(H.Q, "END.txt")); H.ahead(run=True); H.go(H.line, plain=True); o = H.go(H.halt); chk("걸어 둔 것을 풀었다" in o and not H.alive(TM + "wait") and H.alive(AHEAD) and H.alive("b2o3_chain"), "세우는 줄: 걸어 둔 것이 풀리고 앞 계산은 그대로다")


def t_pins(H):
    os.makedirs(H.K, exist_ok=True); o = H.go(); still = lambda o: not H.alive(TM + "wait") and not H.alive(TM) and not H.calls() and "보내 주세요" in o; chk(f"{WORD}의 폴더가 없다" in o and still(o), "⛔음성: 앞 계산이 이 기계에 없으면 멈춘다"); H.ahead(end=True)
    for rel in (TOOL, "tools/zn/zn_orca.py", "tools/sdcp/orca_mpi_env.sh", SET + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "시작하지 않았다" in o and still(o), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 시작하지 않는다"); H.put(rel, t); H.push("back")
    p = f"{SET}/starts/{JOBS[3]}.xyz"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and still(o), "⛔음성: 시작 구조 하나가 바뀌어 있어도 시작하지 않는다"); H.put(p, t)
    H.both("proposed", "none"); H.push("a"); o = H.go(); chk("비준되지 않았다" in o and still(o), "⛔음성: 개정 1 이 비준돼 있지 않으면 시작하지 않는다")
    for early in ("proposed", None) if KG else ():
        H.both("active", "ratified", early); H.push(f"early {early}"); o = H.go(); chk(f"{zb.EARLY} 가 비준돼 있지 않거나" in o and still(o), f"⛔음성: 개정 5 가 {'제안일 뿐이면' if early else '원장에 없으면'} 시작하지 않는다")
    H.both("active", "ratified"); H.push("b")
    x = os.path.join(H.root + "/data" if WHO == "gabia" else H.env["HOME"], "apps/orca-6.1.1/orca"); os.rename(x, x + "x"); o = H.go(); chk("ORCA 가 없다" in o and still(o), "⛔음성: ORCA 가 없으면 멈춘다"); os.rename(x + "x", x); o = H.go(H.line.replace("bash $F" + ARG, f"bash $F{ARG} strat")); chk("start · watch · stop · upload" in o and still(o), "⛔음성: 모르는 할 일이면 멈춘다")
    os.remove(os.path.join(H.Q, "END.txt")); H.ahead(run=True); H.go(); f = os.path.join(open(os.path.join(H.R, "TOOLS")).read().strip(), TOOL); open(f, "a").write("\n"); H.tm("kill-session", "-t", "=" + AHEAD); H.ahead(end=True)
    chk(H.until(lambda: "⛔ 시작이 멈췄다" in H.log(), 40) and not H.calls() and H.until(lambda: "[멈춤] 걸려 있지 않다" in H.screen(), 10), "⛔음성: 기다리는 사이 풀어 둔 도구가 바뀌면 시작하지 않는다 — 화면이 알린다")
    if BX:
        o = H.go(H.line.replace("bash $F" + ARG, "bash $F")); chk("기계 이름이 없다" in o and "보내 주세요" in o and not H.calls(), "⛔음성: 기계 이름을 안 적으면 시작하지 않는다")
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# x\n"); H.push("e"); o = H.go(); chk("FAILED" in o and "CPU ORCA" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다")


CASES = {"기다림": t_wait, "세우기": t_stop, "바쁨": t_busy, "지문": t_pins}
MUT = {
    "이미 도나": ('has $T && stop "tmux $T', 'has $T && echo "tmux $T', "세우기"), "한 번만 걸기": ('has $W && stop "이미', 'has $W && echo "이미', "기다림"), "둘째 묶음의 폴더": ('[ -d "$Q" ] || stop', '[ -d "$Q" ] || echo', "지문"), "ORCA": ('[ -x "$O" ] || stop', '[ -x "$O" ] || echo', "지문"),
    "도는 것 기다리기": ("{ has $QT || has ${QT}wait; } &&" if BX else f"{{ has {AHEAD} || has {AHEAD}wait; }} &&", "false &&", "기다림"), "끝난 것만": ('[ -e "$Q/END.txt" ] && return 0', '[ -d "$Q" ] && return 0', "기다림"), "지문 목록": (f"sha256sum -c --quiet ZN2_PINS && \"$PY\" {TOOL}", f'"$PY" {TOOL}', "지문"), "세트": (f' && "$PY" {TOOL} check "$SET" --approved )', " )", "지문"), "비준": ('check "$SET" --approved )', 'check "$SET" )', "지문"),
    "풀어 둔 것으로": ('D=$(cat "$R/TOOLS" 2> /dev/null) && check "$D" || stop "풀어', 'prep; check "$D" || stop "풀어', "기다림"), "다시 확인": ('&& check "$D" || stop "풀어', '|| stop "풀어', "지문"), "바쁘면 걸기": ("grep -aqE '비켜서 쓸 코어가 -?[0-9]+ 개뿐이다' \"$R/start.txt\" || exit 1", "exit 1", "바쁨"), "바쁘면 다시": ('[ -n "$x" ] || {', "{", "바쁨"),
    "RETRY": ("= 1 ] && echo --retry", "= 2 ] && echo --retry", "세우기"), "올리기의 기계 이름": ('--label "$1" --pack' if BX else f"--label {WHO} --pack", "--label ibb --pack", "기다림"), "풀기": ('tmux kill-session -t "=$W" 2> /dev/null && say', "false && say", "바쁨"), "세우기": ('tmux kill-session -t "=$T" 2> /dev/null ||', "false ||", "세우기"), "못 냄을 멈춤으로 보지 않기": ("|^(\\[[^]]*\\] )?⛔'", "|⛔'", "기다림"), "멈춤을 말하기": ('else stop "러너가 멈췄다', 'else echo "러너가 멈췄다', "세우기"),
}
if LINE == "3b-gabia":
    del MUT["못 냄을 멈춤으로 보지 않기"]                  # hit2 줄과 같은 스크립트의 같은 줄이라 거기서 잡는다 — gabia 몫은 종이 넷뿐이라, 다시 붙인 러너가 첫 확인 (5 초) 전에 끝나 버려 깬 것과 안 깬 것이 같게 보인다


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="zn4_")
    try:
        for k in names or CASES:
            H = None
            try:
                H = Strip4(T, patch); CASES[k](H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:120]} … {str(e)[-400:]}")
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
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__), f"--line={LINE}"]
    if "--mutate" in ARGS:
        pick = {k: v for k, v in MUT.items() if not names or k in names}; bad = [k for k, v in pick.items() if rd(SH).count(v[0]) != 1]; assert not bad, bad
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(pick, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1500), pick)))
        good = lambda r: r.returncode == 1 and "끝까지 못 갔다" not in r.stdout
        for k, r in R:
            print(("  빨강 " if good(r) else "  ⛔ 확인 ") + k + ("" if good(r) else "\n" + r.stdout[-600:]))
        red = sum(good(r) for _, r in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    if "--one-mutant" in ARGS:
        a, b, c = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run([c], [(a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(DOC); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH)); F = json.loads(rd(SET + "/FUNNEL.json")); O = json.loads(rd("db/inputs/zn_step2a_2026_12_24/FUNNEL.json"))
    chk(len(fs) == 4 * NB and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 0, 0, 0] * NB and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins) and len(pins) == 10 + KG + D4 + 3 * BX, "문서: 줄마다 한 줄 · 지문이 맞다 (안 맞으면 --repin)")
    chk([s["name"] for s in F["species"]] == FULL and F["orca"] == O["orca"] and F["rule"] == (dict(O["rule"], starts=dict(O["rule"]["starts"], ZnL=960)) if D4 else O["rule"]) and all(F["levels"][k] == v for k, v in O["levels"].items() if k in F["levels"]) and all(s["K"] == zf_K(s) * (1 + D4) and s["mode"] == "both" for s in F["species"] if s["name"] not in (zr.GIVEN if B3 else zs.GIVEN) and not (I6 and s["mode"] != "both" or s["name"] in ("i2", "i3"))), "세트: 첫 묶음과 규칙 · ORCA 판 · 계산 수준 · 시작 수가 같다 — 고르기 둘 다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH)), "문법 · 주소 · push · pkill 없음")
    if BX:
        chk((I6 or sorted(SP) == ["gabia", "hit2"]) and sorted(sum(SP.values(), [])) == sorted(FULL) and all(v == [n for n in FULL if n in v] for v in SP.values()), "나눔: 두 기계의 종을 합치면 세트의 종이고 겹치지 않는다 · 도는 차례 = 세트의 차례")
    if KG:
        chk(zb.allowed(os.path.basename(SET)) == zb.EARLY, "진짜 원장의 개정 5 가 active 이고 이 세트 · 이 종과 같다")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn4_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1500).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc.split("멈췄을 때\n", 1)[1], re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 6 + BX and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn4_start ({LINE}): ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
