#!/usr/bin/env python3
"""zn3_ibb.py — Zn 3 단계부터의 묶음을 학교 클러스터 (ibb) 의 CPU 에서 돌릴 때의 부르기 · 감시 화면 · 올리기. zn3_ibb.sh 와 zn3_ibb.sbatch 가 부른다. 표준 라이브러리만 쓴다.

  python3 zn3_ibb.py run --mpi <OpenMPI 폴더> -- zn_bind.py run <세트> --work … --orca … --species …    그 단계의 러너를 이 잡의 몫 (랭크 · 메모리) 으로 부른다
  python3 zn3_ibb.py status --root <잡 폴더들이 든 곳> [--width 150]                                   잡마다 감시 화면 (JOBS 에 적힌 잡 · 로그인 노드에서 · 읽기만 · squeue 를 부른다)
  python3 zn3_ibb.py collect --work … --repo … --dest … --label …                                     끝난 잡의 결과를 올린다 (zn_collect.py --pack 과 같고, 계산 노드의 이름까지 가린다)

왜 따로인가: 계산은 단계마다의 도구 (zn_bind.py …) 가 하던 대로 한다. 잡의 몫만 보게 하는 zn_slurm.py 는 2 단계의 러너만 부르고, 돌고 있는 묶음들이 그 지문을 붙들고 있어 고치지 않는다.
  단계마다의 도구는 서로의 종 · 꼴을 바꿔 끼우므로 (zn_bind · zn_rank · zn_iodine 이 zn_strip 을 고쳐 쓴다) 화면은 잡마다 따로 부른 프로세스에서 만든다.
⛔ 못 하는 것: 잡을 내거나 거두지 않는다 (zn3_ibb.sh) · 결과를 판정하지 않는다 · 같은 종이 다른 기계에서도 돌고 있는지 모른다.
종료 코드: status — 0 됐다 · 2 거부. run · collect — 부른 도구의 것. 시험은 test_zn3_ibb.py (가짜 클러스터) 가 한다.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn2_ibb as I  # noqa: E402
import zn_collect as C  # noqa: E402
import zn_orca as Z  # noqa: E402
import zn_slurm as S  # noqa: E402

RUNNERS = ("zn_bind", "zn_rank", "zn_iodine", "zn_strip", "zn_again")


def run(argv):
    """이 잡의 몫으로 단계의 러너를 부른다 (몫 읽기 · MPI 길은 zn_slurm.py 의 것 그대로)."""
    S.TOOLS = RUNNERS; sys.argv = [os.path.join(HERE, "zn_slurm.py"), "run", *argv]
    return S.main()


def one(tool, root, work, live, width):
    """잡 하나의 러너 화면. 러너는 계산 노드에 있으므로 '살아 있나' 는 Slurm 의 답 (live) 을 쓴다."""
    if tool not in RUNNERS:
        raise Z.Refuse(f"모르는 도구 {tool!r}")
    Z.session_pids = lambda sid: []; Z.alive = lambda pid, start: live
    sys.argv = [os.path.join(HERE, tool + ".py"), "status", root, "--work", work, "--width", str(width)]
    return __import__(tool).main()


def status(top, width):
    """잡마다: Slurm 줄 + 러너 화면. 이 기계의 CPU · 부하 줄은 뺀다 (계산은 다른 기계에서 돈다)."""
    L, p = [f"══ Zn ORCA (CPU) · 3 단계부터 · ibb · {Z.now()} ══"], os.path.join(top, "JOBS")
    if not os.path.exists(p):
        return "\n".join(L + ["아직 낸 잡이 없다"])
    for k, j, st, tool in sorted(ln.split() for ln in open(p, encoding="utf-8").read().splitlines()):
        live, word = I.queue_line(j); w = os.path.join(top, k); L += ["", f"── {k} · 잡 {j} · {word}"]; T = []
        if os.path.isdir(w):
            q = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "one", tool, os.path.join(Z.REPO, st), w, str(int(bool(live))), str(width)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            T = q.stdout.rstrip("\n").split("\n")[1:] if q.returncode == 0 else ["⚠        화면을 못 만들었다 — " + (q.stdout.strip().split("\n") or [""])[-1][:width - 30]]
        if live is None:
            T = [x.replace("사라짐 — 끝 표시 없이 꺼졌다 (블록을 다시 붙이면 이어 돈다)", "모름 — 큐를 봐야 안다") for x in T]
        elif word.startswith("기다리는 중"):                      # 앞 잡이 남긴 '멈춤' · '사라짐' 은 이 잡의 것이 아니다
            T = ["러너     아직 — 시작하면 끝난 계산 다음부터 이어 돈다" if x.startswith("러너 ") else x for x in T if not x.startswith("멈춤 ")]
        L += [x.replace("CPU 줄이 0 % 근처면 멈춘 것이다", "이 화면을 보내 주세요") for x in T if not x.startswith(("CPU ", "기계 ", "판정 "))]
        log = os.path.join(os.path.expanduser("~"), "work/ibb_jobs", f"zn3_{k}_{j}.log")
        bad = [x for x in (open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(log) else []) if re.search(r"⛔|oom|out of memory|DUE TO TIME LIMIT|slurmstepd: error", x, re.I)]
        L += ["⚠        " + x.strip()[:width - 10] for x in bad[-2:]]
    return "\n".join(Z.cut(x, width) for x in L + ["", "판정     여기서는 안 한다 — 결과를 올린 뒤 정해 둔 규칙으로 읽는다"])


def collect(argv):
    """zn_collect.py 를 그대로 부르되, 계산 노드의 이름도 가리고 찾는다 (그 도구는 자기가 도는 기계의 이름만 안다)."""
    rc, out, _ = I.ask("sinfo", "-h", "-N", "-o", "%N")
    nodes = sorted(set(out.split()), key=len, reverse=True)
    if rc or not nodes:
        raise Z.Refuse("계산 노드의 이름을 못 읽었다 (sinfo) — 가렸는지 확인할 수 없어서 올리지 않는다")
    hit = [re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", re.I) for n in nodes]
    m0, l0 = C.masks, C.leaks
    C.masks = lambda home, user, host: [(r, "<host>") for r in hit] + m0(home, user, host)
    C.leaks = lambda name, text, home, user, host: l0(name, text, home, user, host) + [f"{name}: 계산 노드 이름"] * any(n.lower() in re.split(r"[^a-z0-9_-]+", text.lower()) for n in nodes)
    sys.argv = [os.path.join(HERE, "zn_collect.py"), *argv, "--pack"]
    return C.main()


def main():
    try:
        if sys.argv[1:2] == ["run"]:
            return run(sys.argv[2:])
        if sys.argv[1:2] == ["collect"]:
            return collect(sys.argv[2:])
        if sys.argv[1:2] == ["one"]:
            t, r, w, v, n = sys.argv[2:]; return one(t, r, w, v == "1", int(n))
        ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["run", "status", "collect"]); ap.add_argument("--root", required=True); ap.add_argument("--width", type=int, default=150); a = ap.parse_args()
        print(status(os.path.abspath(a.root), a.width)); return 0
    except Z.Refuse as x:
        print(f"⛔ {x}", flush=True); return 2


if __name__ == "__main__":
    sys.exit(main())
