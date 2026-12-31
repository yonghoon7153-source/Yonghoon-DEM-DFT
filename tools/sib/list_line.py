#!/usr/bin/env python3
"""list_line.py — SIB 환원 차례 1 단계의 마지막 묶음 (red_read.py need --build 가 지어 봉인한 목록) 을 ibb 에서 돌릴 줄을 만든다. 표준 라이브러리만 쓴다.

  python3 tools/sib/list_line.py hours <db/inputs/sib_reduction_list_날짜> <모은 폴더 …>                          잡 넷의 시간을 어림한다 (끝난 영수증의 벽시계에서)
  python3 tools/sib/list_line.py fill <db/inputs/sib_reduction_list_날짜> --date YYYY-MM-DD --hours "8 8 9 9"      스크립트 (red_list_ibb.sh) 와 문서 (kb/projects/sib_reduction_list_<날짜>.md) 를 쓴다
  python3 tools/sib/list_line.py --selftest                                                                  지어낸 목록으로 임시 사본에서 채우고, 줄의 시험 (test_red_ibb.py --line=list) 까지 돌린다

차례: 1 단계와 보충 세트를 모은다 (red_ibb.py merge) → red_read.py need … --build <목록> → hours → fill → python3 tools/sib/test_red_ibb.py --line=list → 커밋 → 문서의 줄을 드린다.
어림: 같은 종 · 같은 수준의 끝난 계산이 있으면 그 시간, 없으면 그 종의 한 점 (ωB97X-V) 에 red_list.py 의 비용 비를 곱한다. (T1) 은 재 본 적이 없어 잰 CCSD(T) 에 비를 곱한다 — 두 배쯤 어긋날 수 있다.
⛔ 못 하는 것: 목록을 짓지 않는다 · 값을 읽지 않는다 · 붙인 뒤에는 쓰지 않는다 (지문이 바뀐다) — 있는 스크립트를 덮어쓰지 않는다.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_list as L  # noqa: E402

REPO, Refuse = L.R.REPO, L.Refuse
SH, TMPL, SB = (os.path.join(HERE, x) for x in ("red_list_ibb.sh", "red_list_ibb.tmpl.sh", "red_list_ibb.sbatch"))
JOBS = {"i": "1/4", "j": "2/4", "k": "3/4", "l": "4/4"}
KIND = (("한 점", lambda v: v not in ("fp", "fm") and v not in ("c3", "c3t", "x3", "x4", "vg", "mg")), ("고비를 민 것", lambda v: v in ("fp", "fm")), ("기준 계산", lambda v: v in ("c3", "c3t", "x3", "x4", "vg", "mg")))
DOC = """---
title: "SIB — 카보네이트와 염이 깨지는 차례: 1 단계의 마지막 묶음 (모자란 한 점과 기준 계산) 을 ibb 의 CPU 에서 도는 줄"
date: @DATE@
updated: @DATE@
tags: [sib, SIB, sodium-ion, orca, ibb, slurm, cpu, reduction, runbook]
status: 줄을 냈다 (@DATE@) · 결과 0 건
kind: runbook
system: SIB (소듐 이온전지 음극의 SEI)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# SIB 환원 차례 1 단계의 마지막 묶음

1 단계와 보충 세트에서 가장 낮은 구조가 정해져야 할 수 있는 계산만 모은 거예요. 구조를 새로 찾지 않아요. 무엇이 모자란지는 결과 전에 정한 규칙 (`D-2026-12-30-sib-reduction-order-amend1`) 이 골랐고, 값은 아직 열지 않았어요. 이 묶음이 올라오면 1 단계를 읽어요 (`tools/sib/red_read.py read`).

## 크기

- 목록 `@SET@`: 계산 @N@ 개. ibb 의 CPU 에서 잡 넷 (칸 열씩 · 다 해서 40 · GPU 안 씀) 이 나눠 돌아요. 상한은 잡마다 120 시간이에요.
- 큐에 앞선 소듐의 잡이나 Zn 의 잡이 있으면 그것이 끝난 뒤에 저절로 시작해요.

| 어디 | 몫 | 하는 계산 | 어림 (시간) |
|---|---|---|---|
@ROWS@

## 시작하는 줄 (ibb 로그인 노드)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/sib_red_list_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/sib/red_list_ibb.sh > $F && echo "@SHA@  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 잡은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/runs/@RUN@/watch.sh'
```

## 올리는 줄

잡 넷이 다 끝난 뒤에 한 번만 붙여요. GitHub 아이디와 토큰을 한 번 물어요. 끝난 것만 먼저 올리려면 줄 앞에 `PART=1 ` 을 붙여요.

```bash
bash $HOME/work/sib_red_list_ibb.sh upload
```

## 거두는 줄

이 묶음의 잡 넷만 거둬요. 돌던 계산 하나씩만 버려요. 이어 돌릴 때는 시작하는 줄을 다시 붙여요.

```bash
bash $HOME/work/sib_red_list_ibb.sh stop
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `기다리는 중 (Dependency)` | 앞선 소듐이나 Zn 의 잡이 끝나기를 기다려요. 할 일이 없어요 |
| `지문이나 승인이 안 맞는다` | 저장소의 도구나 승인 기록이 바뀐 거예요. 화면을 보내 주세요 |
| `또 내지 않는다` | 벌써 낸 잡이에요. 보는 줄을 붙여요 |
| `다 끝난 뒤에 한 번에 올린다` | 아직 도는 잡이 있어요. 끝난 것만 먼저 올리려면 `PART=1` 을 붙여요 |
| `못 낸 것` | 그 계산만 못 낸 거예요. 나머지는 이어서 돌아요. 다 끝난 뒤에 올려 주시면 읽을 때 '확인하지 못함' 으로 적어요 |
| `잇달아 둘에서 스스로 꺼졌다` | 기계 탓일 수 있어요. 화면을 보내 주세요 |
| `MPI (병렬 통신) 오류` | 기계 탓이에요. 화면을 보내 주시면 이어 돌리는 줄 (`RETRY=1`) 을 드려요 |
| `시간 한도에 걸려 시작하지 않는다` | 화면을 보내 주세요. 한도를 줄여 다시 내요 |

## 만든 법과 시험

- 목록: `python3 tools/sib/red_read.py need <세트=결과 …> --build @SET@`. 스크립트와 이 문서는 `tools/sib/list_line.py fill` 이 썼어요.
- 러너 `tools/sib/red_list.py` (잡 하나의 증거를 보는 자는 판독과 같은 `tools/sib/red_job.py`), 잡 파일 `tools/sib/red_list_ibb.sbatch`, 올리기는 1 단계의 것 (`tools/sib/red_ibb.py`) 이에요. 줄의 시험은 `python3 tools/sib/test_red_ibb.py --line=list` 예요.
- ⛔ 여기서 확인하지 못한 것: 진짜 ORCA 가 (T1) 과 궤도 이어받기의 낱말을 받는지. 잡이 시작하자마자 작은 라디칼로 수준마다 하나씩 먼저 봐요.
"""


def seconds(folders):
    """끝난 영수증 → {(종, 수준): 벽시계 초의 가운데 값}. 온전한 기저처럼 따로 낸 것도 제 수준으로."""
    got = {}
    for d in folders:
        for n in os.listdir(d):
            r = L.load(os.path.join(d, n, "receipt.json"))
            if r and r.get("state") == "done" and r.get("wall_s") is not None and "__" in n and "." in n:
                got.setdefault((n.split("__")[0], n.rsplit(".", 1)[1]), []).append(r["wall_s"])
    return {k: sorted(v)[len(v) // 2] for k, v in got.items()}


LIKE = {"m10": ("m", 1), "m65": ("m", 1), "v10": ("v", 1), "v65": ("v", 1), "vr": ("vf", 1), "mr": ("mf", 1), "c3t": ("c3", L.COST["c3t"] / L.COST["c3"])}      # 잰 적이 없는 수준 → (닮은 수준, 비): 유전율만 바꾸거나 궤도를 이어받은 것은 같은 시간이 든다


def guess(jobs, sec):
    """잡들의 어림한 시간 (h)."""
    v = {s: x for (s, lv), x in sec.items() if lv == "v"}
    if not v:
        raise Refuse("끝난 한 점 (ωB97X-V) 이 하나도 없다 — 어림할 수 없다")
    mid = sorted(v.values())[len(v) // 2]; one = lambda j: next((sec[j["species"], q] * f for q, f in ((j["lev"], 1), LIKE.get(j["lev"], (None, 1))) if (j["species"], q) in sec), v.get(j["species"], mid) * L.COST.get(j["lev"], 1)) * (2 if j.get("first") else 1)
    return sum(map(one, jobs)) / 3600


def fill(root, date, hours, repo=REPO, again=False):
    """목록 → 스크립트와 문서. 지문은 지금 저장소에 있는 파일의 것이다."""
    rel = os.path.relpath(os.path.abspath(root), repo); d, seal = L.check(os.path.join(repo, rel)); m = re.fullmatch(r"db/inputs/(sib_reduction_list_(\d{4}_\d\d_\d\d))", rel)
    if not m:
        raise Refuse(f"목록의 자리는 db/inputs/sib_reduction_list_<날짜> 다 (지금 {rel})")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", date) or len(hours) != len(JOBS):
        raise Refuse("날짜는 YYYY-MM-DD · 어림한 시간은 잡마다 하나씩 넷이다")
    sh, doc = os.path.join(repo, "tools/sib/red_list_ibb.sh"), os.path.join(repo, "kb/projects", m[1] + ".md"); run = "sib_list_" + m[2]
    if not again and (os.path.exists(sh) or os.path.exists(doc)):
        raise Refuse("스크립트나 문서가 이미 있다 — 벌써 드린 줄이면 고치지 않는다")
    t = open(TMPL, encoding="utf-8").read().replace("@SET@", rel).replace("@RUN@", run).replace("@DOC@", "kb/projects/" + m[1] + ".md")
    t = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda x: L.R.sha(os.path.join(repo, x[1].strip())) + x[1], t); assert "@" not in re.sub(r'"\$@"', "", t.split("\nset +H", 1)[0]), "덜 채운 자리"
    rows = []
    for (x, part), h in zip(JOBS.items(), hours):
        J = L.split(d["jobs"], part); rows.append(f"| ibb sib_{x} | {part} | " + " · ".join(f"{k} {n}" for k, f in KIND for n in [sum(f(j["lev"]) for j in J)] if n) + f" | {h} |")
    open(sh + ".new", "w", encoding="utf-8").write(t); os.chmod(sh + ".new", os.stat(TMPL).st_mode & 0o777); os.replace(sh + ".new", sh)
    y = DOC
    for a, b in (("@DATE@", date), ("@SET@", rel), ("@N@", str(len(d["jobs"]))), ("@ROWS@", "\n".join(rows)), ("@RUN@", run), ("@SHA@", L.R.sha(sh))):
        y = y.replace(a, b)
    open(doc, "w", encoding="utf-8").write(y)
    return sh, doc, len(d["jobs"]), seal


def selftest():
    """임시 사본에 지어낸 목록을 짓고 채운 뒤, 줄의 시험을 그 사본에서 돌린다."""
    import test_red_read as Q
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        ok += bool(c); bad += not c; print(("  ⭕ " if c else "  ⛔ ") + m, flush=True)

    def refuse(f, w):
        try:
            f(); return False
        except Refuse as e:
            return w in str(e)
    T = tempfile.mkdtemp(prefix="sib_listline_"); N = "db/inputs/sib_reduction_list_2099_01_02"; keep, led = dict(os.environ), Q.Z.LEDGER
    try:
        for x in ("tools/sib", "tools/zn", "tools/sdcp"):
            shutil.copytree(os.path.join(REPO, x), os.path.join(T, x), ignore=shutil.ignore_patterns("__pycache__", "red_list_ibb.sh"))
        os.makedirs(T + "/db/inputs"); os.makedirs(T + "/kb/projects")
        for x in sorted(os.listdir(os.path.join(REPO, "db/inputs"))):
            if x.startswith(("sib_", "zn_")) and "_2099_" not in x:
                os.symlink(os.path.join(REPO, "db/inputs", x), f"{T}/db/inputs/{x}")
        for x in ("properties", "governance", "structures"):
            os.symlink(os.path.join(REPO, "db", x), f"{T}/db/{x}")
        for x in os.listdir(os.path.join(REPO, "kb/projects")):
            if x.startswith("zn_"):
                shutil.copy(os.path.join(REPO, "kb/projects", x), T + "/kb/projects")
        W = T + "/w"; os.makedirs(W); w = Q.World(W); W1, W2 = W + "/w1", W + "/w2"; Q.quiet(lambda: w.run(w.S1, W1), W); Q.quiet(lambda: w.run(w.S2, W2), W); Q.M.build(Q.M.Pool([(w.S1, W1), (w.S2, W2)]), f"{T}/{N}")
        Q.Z.LEDGER = led; os.environ.clear(); os.environ.update(keep); H = ["6", "6", "7", "7"]; go = lambda **k: fill(k.get("root", f"{T}/{N}"), k.get("date", "2099-01-02"), k.get("hours", H), T)
        no = [refuse(lambda: go(date="01-02"), "날짜"), refuse(lambda: go(hours=["1"]), "넷"), refuse(lambda: go(root=f"{T}/db/inputs/sib_reduction_2026_12_30"), "목록이 아니다")]; shutil.copytree(f"{T}/{N}", f"{T}/db/inputs/x_list"); no.append(refuse(lambda: go(root=f"{T}/db/inputs/x_list"), "목록의 자리")); shutil.rmtree(f"{T}/db/inputs/x_list")
        chk(all(no) and not os.path.exists(T + "/tools/sib/red_list_ibb.sh"), f"⛔음성: 날짜 · 시간 · 봉인 · 자리가 다르면 아무것도 쓰지 않는다 ({no})")
        sh, doc, n, seal = go(); s, y = open(sh, encoding="utf-8").read(), open(doc, encoding="utf-8").read(); pins = dict(reversed(x.split("  ")) for x in re.search(r'^PINS="(.*?)"$', s, re.S | re.M)[1].split("\n"))
        chk(all(L.R.sha(os.path.join(T, p)) == h for p, h in pins.items()) and pins[N + "/SHA256SUMS"] == seal and "@" not in y.replace("@media", "") and y.count(L.R.sha(sh)) == 1 and f"계산 {n} 개" in y and "0" * 64 not in s and subprocess.run(["bash", "-n", sh]).returncode == 0 and os.stat(sh).st_mode & 0o777 == os.stat(TMPL).st_mode & 0o777, f"채우기: 지문이 다 맞고 빈자리가 없다 (잡 {n})")
        tot = [sum(int(x) for x in re.findall(r"(?:한 점|고비를 민 것|기준 계산) (\d+)", ln)) for ln in y.split("\n") if ln.startswith("| ibb sib_")]; chk(len(tot) == 4 and sum(tot) == n and min(tot) > 0, f"문서의 표: 몫 넷을 더하면 목록 전부다 {tot}")
        chk(refuse(go, "이미 있다"), "⛔음성: 있는 스크립트나 문서를 덮어쓰지 않는다")
        J = lambda s, v, **k: {"species": s, "lev": v, "natoms": 11, "name": "x", **k}; sec = {("a", "v"): 3600.0, ("a", "m"): 7200.0, ("a", "c3"): 36000.0, ("b", "v"): 1800.0}
        chk([round(guess([j], sec), 3) for j in (J("a", "m10"), J("a", "c3"), J("a", "c3t"), J("b", "fp"), J("c", "v10"), J("a", "vr", first="y"))] == [2.0, 10.0, 23.333, 12.5, 1.0, 2.0] and refuse(lambda: guess([J("a", "v")], {("a", "m"): 1.0}), "어림할 수 없다"), "어림: 같은 계산을 한 적이 있으면 그 시간 · 없으면 한 점에 비용 비를 곱한다 · 앞 계산이 있으면 두 배 · ⛔음성: 한 점이 없으면 거부")
        q = seconds([W1, W2]); chk(("na_ec", "v") in q and ("na_ec", "c3") in q and all(x >= 0 for x in q.values()) and not any(k[0].startswith("probe") for k in q), f"어림: 모은 폴더의 영수증에서 종과 수준마다의 시간을 읽는다 ({len(q)})")
        p = subprocess.run([sys.executable, "-B", T + "/tools/sib/test_red_ibb.py", "--line=list", *[a for a in sys.argv[1:] if a not in ("--selftest",)]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print(p.stdout, end=""); chk(p.returncode == 0, "줄의 시험")
    finally:
        Q.Z.LEDGER = led; os.environ.clear(); os.environ.update(keep); shutil.rmtree(T, ignore_errors=True)
    print(f"  list_line selftest: ⭕ {ok} · ⛔ {bad}"); return 1 if bad else 0


def main():
    if "--selftest" in sys.argv:
        return selftest()
    A = argparse.ArgumentParser(description="SIB 환원 차례 — 마지막 묶음의 ibb 줄"); A.add_argument("cmd", choices=["fill", "hours"]); A.add_argument("list"); A.add_argument("raw", nargs="*"); A.add_argument("--date"); A.add_argument("--hours"); a = A.parse_args()
    try:
        if a.cmd == "hours":
            d, sec = L.check(os.path.abspath(a.list))[0], seconds(a.raw); h = {x: guess(L.split(d["jobs"], p), sec) for x, p in JOBS.items()}
            print("어림 (시간 · 랭크 다섯): " + " · ".join(f"sib_{x} {v:.1f}" for x, v in h.items())); print('--hours "' + " ".join(str(max(1, round(v))) for v in h.values()) + '"'); return 0
        if not a.date or not a.hours:
            raise Refuse("fill 은 --date 와 --hours 가 있어야 한다")
        sh, doc, n, seal = fill(a.list, a.date, a.hours.split()); print(f"✅ 잡 {n} · 봉인 {seal[:16]} · {os.path.relpath(sh, REPO)} · {os.path.relpath(doc, REPO)}"); print("다음: python3 tools/sib/test_red_ibb.py --line=list"); return 0
    except Refuse as e:
        print(f"⛔ {e}"); return 2


if __name__ == "__main__":
    sys.exit(main())
