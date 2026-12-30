#!/usr/bin/env python3
"""red_ibb.py — SIB 환원 차례를 학교 클러스터 (ibb) 의 CPU 에서 돌릴 때의 부르기 · 감시 화면 · 올리기, 그리고 기계마다 올린 것을 읽을 폴더 하나로 모으기. 표준 라이브러리만 쓴다.

  python3 tools/sib/red_ibb.py run --mpi <OpenMPI 폴더> -- red_orca.py run <세트> --work … --orca … --species …     러너를 이 잡의 몫 (랭크 · 메모리) 으로 부른다 (red_ibb.sbatch 가 부른다)
  python3 tools/sib/red_ibb.py status --root <잡 폴더들이 든 곳> --set <세트> [--width 150]                       잡마다 감시 화면 (로그인 노드에서 · 읽기만 · squeue 를 부른다)
  python3 tools/sib/red_ibb.py collect --root … --repo … --dest … --label ibb [--skip a …]                       끝난 잡들의 결과를 새 폴더 하나로 올린다 (아이디 · 토큰을 한 번만 묻는다 · 계산 노드의 이름도 가린다)
  python3 tools/sib/red_ibb.py merge <새 폴더> <올린 폴더> …                                                     (이 저장소에서) 기계마다 올린 것을 풀어 한 폴더로 — red_orca.py read 가 그 폴더를 읽는다

몫 읽기 · MPI 길 · 큐 줄 · 노드 이름 가리기는 Zn 의 도구 (zn_slurm.py · zn2_ibb.py · zn3_ibb.py · zn_collect.py) 의 것을 그대로 쓴다.
⛔ 못 하는 것: 잡을 내거나 거두지 않는다 (red_ibb.sh) · 결과를 판정하지 않는다 · 같은 종을 두 기계가 돌았으면 어느 쪽을 쓸지 고르지 않는다 (모으기가 멈추고 알린다).
종료 코드: status · merge — 0 됐다 · 2 거부. run · collect — 부른 도구의 것. 시험은 test_red_ibb.py (가짜 클러스터) 가 한다.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE)); ZN = os.path.join(REPO, "tools", "zn")
sys.path[:0] = [HERE, ZN]
import red_orca as R  # noqa: E402
import zn2_ibb as I  # noqa: E402
import zn3_ibb as B  # noqa: E402
import zn_slurm as S  # noqa: E402

Z = R.Z


def run(argv):
    """이 잡의 몫으로 러너를 부른다 (몫 읽기 · MPI 길은 zn_slurm.py 의 것 그대로)."""
    S.TOOLS = ("red_orca",); sys.argv = [os.path.join(ZN, "zn_slurm.py"), "run", *argv]
    return S.main()


def status(top, root, width):
    """잡마다: Slurm 줄 + 러너 화면. 러너는 계산 노드에 있으므로 '살아 있나' 를 Slurm 에 묻고, 이 기계의 CPU · 부하 줄은 뺀다."""
    L, p = [f"══ SIB 환원 차례 · 1 단계 · ORCA (CPU) · ibb · {Z.now()} ══"], os.path.join(top, "JOBS")
    if not os.path.exists(p):
        return "\n".join(L + ["아직 낸 잡이 없다"])
    Z.session_pids = lambda sid: []
    for k, j in sorted(ln.split() for ln in open(p, encoding="utf-8").read().splitlines()):
        live, word = I.queue_line(j); w = os.path.join(top, k); Z.alive = lambda pid, start, r=live: bool(r); L += ["", f"── {k} · 잡 {j} · {word}"]
        T = R.status(root, w, width).split("\n")[1:] if os.path.isdir(w) else []
        if live is None:
            T = [re.sub(r"사라짐 — 끝 표시 없이 꺼졌다 \([^)]*\)", "모름 — 큐를 봐야 안다", x) for x in T]
        elif word.startswith("기다리는 중"):                      # 앞 잡이 남긴 '멈춤' · '사라짐' 은 이 잡의 것이 아니다
            T = ["러너     아직 — 시작하면 끝난 계산 다음부터 이어 돈다" if x.startswith("러너 ") else x for x in T if not x.startswith("멈춤 ")]
        L += [x.replace("CPU 줄이 0 % 근처면 멈춘 것이다", "이 화면을 보내 주세요") for x in T if not x.startswith(("CPU ", "기계 ", "판정 "))]
        log = os.path.join(os.path.expanduser("~"), "work/ibb_jobs", f"sib_{k}_{j}.log")
        bad = [x for x in (open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(log) else []) if re.search(r"⛔|oom|out of memory|DUE TO TIME LIMIT|slurmstepd: error", x, re.I)]
        L += ["⚠        " + x.strip()[:width - 10] for x in bad[-2:]]
    return "\n".join(Z.cut(x, width) for x in L + ["", "판정     여기서는 안 한다 — 결과를 올린 뒤 읽는다 (규칙은 계산 전에 정했다 = 카드 2 · 4 절)"])


def gather(top, skip, to):
    """잡 폴더 넷의 계산을 폴더 하나로 (하드 링크 — 자리를 안 쓴다). 프로브는 잡마다 있으니 처음 것만."""
    who, mark, log = {}, [], []
    os.makedirs(to)
    for k in sorted(x for x in os.listdir(top) if re.fullmatch(r"[a-z]", x) and os.path.isdir(os.path.join(top, x)) and x not in skip):
        w = os.path.join(top, k)
        for n in sorted(os.listdir(w)):
            p = os.path.join(w, n)
            if os.path.isdir(p) and not n.startswith("."):
                if n in who and not n.startswith("probe."):
                    raise Z.Refuse(f"{n} 을 잡 둘 ({who[n]} · {k}) 이 돌았다 — 올리지 않는다")
                if n not in who:
                    who[n] = k; shutil.copytree(p, os.path.join(to, n), copy_function=os.link, symlinks=True)
        end = [n for n in ("END.txt", "STOPPED.txt") if os.path.exists(os.path.join(w, n))]
        mark.append((end[0], f"{k}: " + open(os.path.join(w, end[0]), encoding="utf-8").read().strip()) if end else ("STOPPED.txt", f"{k}: 끝 표시 없이 꺼졌다"))
        if os.path.exists(os.path.join(w, "runner.log")):
            log.append(f"── {k}\n" + open(os.path.join(w, "runner.log"), encoding="utf-8", errors="replace").read())
        if os.path.exists(os.path.join(w, "RUNNER.json")):
            shutil.copyfile(os.path.join(w, "RUNNER.json"), os.path.join(to, "RUNNER.json"))
    if not who:
        raise Z.Refuse("올릴 결과가 없다")
    bad = any(n == "STOPPED.txt" for n, _ in mark)
    open(os.path.join(to, "STOPPED.txt" if bad else "END.txt"), "w", encoding="utf-8").write("\n".join(t for _, t in mark) + "\n")
    open(os.path.join(to, "runner.log"), "w", encoding="utf-8").write("".join(log))
    return sorted({*who.values()})


def collect(a):
    """zn_collect.py 를 커밋 글의 이름만 바꿔 부르고, 계산 노드의 이름은 zn3_ibb.collect 가 가린다."""
    f = os.path.join(ZN, "zn_collect.py"); t = open(f, encoding="utf-8").read(); x = "raw: Zn ORCA {'2 단계' if pack else '첫 점검'} 회수"
    if t.count(x) != 1:
        raise Z.Refuse("올리는 도구의 커밋 글을 못 찾았다 — 올리지 않는다")
    m = types.ModuleType("zn_collect"); m.__file__ = f; exec(compile(t.replace(x, "raw: SIB 환원 차례 회수"), f, "exec"), m.__dict__); B.C = m
    up = os.path.join(a.root, ".up"); shutil.rmtree(up, ignore_errors=True)
    try:
        print("   올리는 잡: " + " · ".join(gather(a.root, a.skip or [], up)), flush=True)
        return B.collect(["--work", up, "--repo", a.repo, "--dest", a.dest, "--label", a.label])
    finally:
        shutil.rmtree(up, ignore_errors=True)


def merge(to, raws):
    """올린 폴더 몇 개 → 읽을 폴더 하나 (출력의 지문 목록도 함께 모은다)."""
    if os.path.lexists(to):
        raise Z.Refuse(f"{to} 가 이미 있다 — 새 폴더로 부른다")
    who, lists, n0 = {}, {"RAW_SHA256SUMS": [], "SHA256SUMS": []}, []
    os.makedirs(to)
    try:
        for raw in raws:
            with tempfile.TemporaryDirectory(prefix="red_merge_", dir=os.path.dirname(os.path.abspath(to))) as T:
                d = os.path.join(T, "u"); p = subprocess.run([sys.executable, "-B", os.path.join(ZN, "zn_collect.py"), "--unpack", raw, "--to", d], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                if p.returncode:
                    raise Z.Refuse(f"{raw}: 못 풀었다 — {p.stdout.strip()[-200:]}")
                mine = sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n))); two = [n for n in mine if n in who and not n.startswith("probe.")]
                if two:
                    raise Z.Refuse(f"같은 계산이 두 곳에 있다: {two[0]} 외 {len(two) - 1} ({who[two[0]]} · {raw}) — 어느 쪽을 쓸지 정하고 하나만 준다")
                new = {n for n in mine if n not in who}
                for n in new:
                    shutil.move(os.path.join(d, n), os.path.join(to, n)); who[n] = raw
                for k, v in lists.items():
                    v += [ln for ln in open(os.path.join(d, k), encoding="utf-8").read().splitlines() if ln[66:].split("/")[0] in new]
                n0.append((os.path.basename(raw.rstrip("/")), len(new)))
        for k, v in lists.items():
            open(os.path.join(to, k), "w", encoding="utf-8").write("".join(x + "\n" for x in v))
    except BaseException:
        shutil.rmtree(to, ignore_errors=True); raise
    return n0


def main():
    try:
        if sys.argv[1:2] == ["run"]:
            return run(sys.argv[2:])
        ap = argparse.ArgumentParser(description="SIB 환원 차례 — ibb"); sub = ap.add_subparsers(dest="cmd", required=True)
        a = sub.add_parser("status"); a.add_argument("--root", required=True); a.add_argument("--set", required=True); a.add_argument("--width", type=int, default=150)
        a = sub.add_parser("collect"); [a.add_argument("--" + k, required=True) for k in ("root", "repo", "dest", "label")]; a.add_argument("--skip", nargs="*")
        a = sub.add_parser("merge"); a.add_argument("to"); a.add_argument("raw", nargs="+")
        a = ap.parse_args()
        if a.cmd == "status":
            print(status(os.path.abspath(a.root), os.path.join(REPO, a.set), a.width)); return 0
        if a.cmd == "collect":
            return collect(a)
        for n, k in merge(a.to, a.raw):
            print(f"  {n}: 계산 {k} 개")
        print(f"✅ 모았다 — {a.to}"); return 0
    except Z.Refuse as x:
        print(f"⛔ {x}", flush=True); return 2


if __name__ == "__main__":
    sys.exit(main())
