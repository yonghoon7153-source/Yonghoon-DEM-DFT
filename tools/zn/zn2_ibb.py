#!/usr/bin/env python3
"""zn2_ibb.py — Zn 2 단계 둘째 묶음을 학교 클러스터 (ibb) 에서 돌릴 때의 확인 · 감시 화면 · 올리기. zn2_ibb.sh 와 zn2_ibb.sbatch 가 부른다. 표준 라이브러리만 쓴다.

  python3 zn2_ibb.py gate <세트>                                    봉인 · 비준 (카드 · 개정 1 · 줄인 고르기만 있는 세트면 개정 2 까지)
  python3 zn2_ibb.py status --root <잡 폴더들이 든 곳> [--width 150]  잡마다 감시 화면 (JOBS 에 적힌 잡 · 로그인 노드에서 · 읽기만 · squeue 를 부른다)
  python3 zn2_ibb.py collect --work … --repo … --dest … --label …    끝난 잡의 결과를 올린다 (zn_collect.py --pack 과 같고, 계산 노드의 이름까지 가린다)
  python3 zn2_ibb.py --selftest

왜 따로인가: 계산 자체는 zn_slurm.py run → zn_funnel.py 가 하던 대로 한다. 러너가 다른 컴퓨터 (계산 노드) 에서 돌기 때문에 '살아 있나' 는 Slurm 에 묻고, 이름 가리기에 노드 이름을 더해야 한다.
  끝난 점검 줄 (zn_ibb_check.sh) 이 zn_slurm.py 의 지문을 붙들고 있어서 거기에 더하지 않았다.
⛔ 못 하는 것: 잡을 내거나 거두지 않는다 (zn2_ibb.sh) · 결과를 판정하지 않는다 — 이 묶음은 첫 묶음을 읽은 뒤에만 읽는다 (개정 2).
종료 코드: gate · status — 0 됐다 · 2 거부. collect — zn_collect.py 의 것.
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_collect as C  # noqa: E402
import zn_funnel as F  # noqa: E402
import zn_orca as Z  # noqa: E402

AMEND2 = "D-2026-12-24-zn-binder-cluster-amend2"


def gate(root):
    """봉인 · 비준 → 한 줄. 확인할 종 (both) 이 없는 세트는 '줄여도 되는지' 의 답보다 먼저 도는 것이라, 사용자가 그 종들을 적어 비준한 개정 2 가 있어야 한다."""
    sps, h = F.check(root); who = F.approved()
    cut = sorted(s["name"] for s in sps if s["mode"] == "reduced")
    if cut and not any(s["mode"] == "both" for s in sps):
        e = [x for x in Z.load(Z.LEDGER)["decisions"] if x.get("id") == AMEND2]
        if len(e) != 1 or e[0].get("decision_state") != "active" or (e[0].get("ratification") or {}).get("state") != "ratified":
            raise Z.Refuse(f"카드 개정 2 ({AMEND2}) 가 비준돼 있지 않다 — 확인이 끝나기 전에 먼저 돌리지 않는다")
        more = sorted(set(cut) - set((e[0].get("machine") or {}).get("species") or []))
        if more:
            raise Z.Refuse(f"개정 2 가 적지 않은 종이 세트에 있다: {more[:3]}")
        who += f" + {AMEND2}"
    return f"세트 확인 · 종 {len(sps)} · 봉인 {h[:16]} · 비준 {who}"


def ask(*cmd):
    """Slurm 에 묻는다 → (종료 코드, 출력, 오류). 명령이 없어도 멈추지 않는다."""
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return p.returncode, p.stdout, p.stderr
    except OSError as x:
        return 127, "", str(x)


def queue_line(j):
    """squeue 한 줄 → (도는 중인가, 글). 큐에서 사라진 것과 큐를 못 본 것을 가른다."""
    rc, out, err = ask("squeue", "-h", "-j", j, "-o", "%T|%r|%M|%l|%C")
    f = out.strip().split("\n")[0].split("|")
    if len(f) == 5:
        return f[0] == "RUNNING", {"RUNNING": f"도는 중 · {f[2]} 째 (한도 {f[3]}) · 칸 {f[4]}", "PENDING": f"기다리는 중 ({f[1]}) — 자리가 나면 저절로 시작한다"}.get(f[0], f[0])
    if rc and "invalid job id" not in err.lower():
        return None, "큐를 못 봤다 (squeue 가 답하지 않는다)"
    return False, "큐에 없다 (끝났거나 꺼졌다)"


def status(top, width):
    """잡마다: Slurm 줄 + 러너 화면 (zn_funnel.status). 러너는 계산 노드에 있으므로 '살아 있나' 를 Slurm 에 묻고, 이 기계의 CPU · 부하 줄은 뺀다."""
    L, p = [f"══ Zn ORCA (CPU) · 둘째 묶음 · ibb · {Z.now()} ══"], os.path.join(top, "JOBS")
    if not os.path.exists(p):
        return "\n".join(L + ["아직 낸 잡이 없다"])
    Z.session_pids = lambda sid: []
    for k, j, st in sorted(ln.split() for ln in open(p, encoding="utf-8").read().splitlines()):
        run, word = queue_line(j); w, root = os.path.join(top, k), os.path.join(Z.REPO, st); Z.alive = lambda pid, start, r=run: bool(r)
        L += ["", f"── {k} · 잡 {j} · {word}"]
        T = F.status(root, w, width).split("\n")[1:] if os.path.isdir(w) else []
        if run is None:
            T = [x.replace("사라짐 — 끝 표시 없이 꺼졌다 (블록을 다시 붙이면 이어 돈다)", "모름 — 큐를 봐야 안다") for x in T]
        elif word.startswith("기다리는 중"):                      # 앞 잡이 남긴 '멈춤' · '사라짐' 은 이 잡의 것이 아니다
            T = ["러너     아직 — 시작하면 끝난 계산 다음부터 이어 돈다" if x.startswith("러너 ") else x for x in T if not x.startswith("멈춤 ")]
        L += [x.replace("CPU 줄이 0 % 근처면 멈춘 것이다", "이 화면을 보내 주세요") for x in T if not x.startswith(("CPU ", "기계 ", "판정 "))]
        log = os.path.join(os.path.expanduser("~"), "work/ibb_jobs", f"zn2b_{k}_{j}.log")
        bad = [x for x in (open(log, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(log) else []) if re.search(r"⛔|oom|out of memory|DUE TO TIME LIMIT|slurmstepd: error", x, re.I)]
        L += ["⚠        " + x.strip()[:width - 10] for x in bad[-2:]]
    return "\n".join(Z.cut(x, width) for x in L + ["", "판정     여기서는 안 한다 — 첫 묶음 (줄여도 되는지) 을 읽은 뒤에 이 묶음을 읽는다 (카드 개정 2)"])


def collect(argv):
    """zn_collect.py 를 그대로 부르되, 계산 노드의 이름도 가리고 찾는다 (그 도구는 자기가 도는 기계의 이름만 안다). 종마다의 결과 글은 올리기만 하고 화면에는 안 찍는다 — 첫 묶음을 읽기 전에는 안 본다 (개정 2)."""
    rc, out, _ = ask("sinfo", "-h", "-N", "-o", "%N")
    nodes = sorted(set(out.split()), key=len, reverse=True)
    if rc or not nodes:
        raise Z.Refuse("계산 노드의 이름을 못 읽었다 (sinfo) — 가렸는지 확인할 수 없어서 올리지 않는다")
    hit = [re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])", re.I) for n in nodes]
    m0, l0 = C.masks, C.leaks
    C.masks = lambda home, user, host: [(r, "<host>") for r in hit] + m0(home, user, host)
    C.leaks = lambda name, text, home, user, host: l0(name, text, home, user, host) + [f"{name}: 계산 노드 이름"] * any(n.lower() in re.split(r"[^a-z0-9_-]+", text.lower()) for n in nodes)
    mc, hide = C.main_collect, []

    def say(t):                                                     # 결과 글은 '기계에 두고 가는 것' 줄과 ④ 사이에만 나온다 (그 도구의 지문이 걸려 있다)
        if t.startswith("== ④") and hide:
            print("   종마다의 결과 글은 올리되 여기서는 안 보여 준다 (첫 묶음을 읽은 뒤에 읽는다)"); hide.clear()
        if not hide:
            print(t)
        if t.startswith("   기계에 두고 가는 것"):
            hide.append(1)
    C.main_collect = lambda a: mc(a, say=say)
    sys.argv = [os.path.join(HERE, "zn_collect.py"), *argv, "--pack"]
    return C.main()


def selftest():
    import json
    import shutil
    import tempfile
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = (ok + 1, bad) if c else (ok, bad + 1)
    T = tempfile.mkdtemp(prefix="zn2_ibb_"); A = os.path.join(Z.REPO, "db/inputs/zn_step2a_2026_12_24"); led = Z.LEDGER
    try:
        def go(*argv, env=None):
            p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), *argv], env={**os.environ, "PATH": T + "/bin" + os.pathsep + os.environ["PATH"], **(env or {})}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120)
            return p.returncode, p.stdout

        def refuses(root, frag):
            try:
                gate(root)
            except (Z.Refuse, F.Refuse) as x:
                return frag in str(x)
            return False
        rc, o = go("gate", A); chk(rc == 0 and "amend1" in o and AMEND2 not in o, "gate: 확인할 종이 든 첫 묶음은 개정 2 를 묻지 않는다")
        rc, o = go("gate", os.path.join(T, "none")); chk(rc == 2 and "봉인" in o, "⛔음성: 봉인이 없는 폴더는 거부")
        B = os.path.join(T, "reduced"); shutil.copytree(A, B); d = F.load(os.path.join(B, "FUNNEL.json")); d["species"] = [{**s, "mode": "reduced"} for s in d["species"] if s["mode"] == "both"]; F.dump(os.path.join(B, "FUNNEL.json"), d)      # 확인할 종이 없는 세트 꼴
        os.remove(os.path.join(B, "starts/i3__R1.xyz"))
        with open(os.path.join(B, "SHA256SUMS"), "w", encoding="ascii") as f:
            f.writelines(f"{Z.sha(os.path.join(B, r))}  {r}\n" for r in F.files(B))
        doc = Z.load(led); base = [x for x in doc["decisions"] if x["id"] != AMEND2]; names = [s["name"] for s in d["species"]]
        for e, frag, m in ((None, "개정 2", "개정 2 가 원장에 없으면"), ({"decision_state": "proposed", "ratification": {"state": "ratified"}}, "개정 2", "개정 2 가 제안 상태면"), ({"decision_state": "active"}, "개정 2", "개정 2 에 비준 기록이 없으면"),
                           ({"decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"species": names[1:]}}, "적지 않은 종", "개정 2 가 적지 않은 종이 있으면"), ({"decision_state": "active", "ratification": {"state": "ratified"}, "machine": {"species": names}}, "", "")):
            Z.LEDGER = os.path.join(T, "led.json"); json.dump({"decisions": base + ([{"id": AMEND2, **e}] if e else [])}, open(Z.LEDGER, "w"))
            chk(refuses(B, frag) if m else AMEND2 in gate(B), f"⛔음성: 줄인 고르기만 있는 세트 — {m} 거부" if m else "줄인 고르기만 있는 세트 — 개정 2 가 종까지 맞게 비준돼 있으면 넘어간다")
        Z.LEDGER = led; top = os.path.join(T, "runs"); os.makedirs(top); os.makedirs(T + "/bin"); rc, o = go("status", "--root", top); chk(rc == 0 and "아직 낸 잡이 없다" in o, "status: 낸 잡이 없으면 없다고 한다")
        open(os.path.join(top, "JOBS"), "w").write("a 600001 db/inputs/zn_step2a_2026_12_24\n"); q = os.path.join(T, "bin/squeue")
        for body, frag in (("echo 'RUNNING|None|1:00|7-00:00:00|20'", "도는 중 · 1:00 째 (한도 7-00:00:00) · 칸 20"), ("echo 'PENDING|Resources|0:00|7-00:00:00|20'", "기다리는 중 (Resources)"), ("exit 0", "큐에 없다"),
                           ("echo 'slurm_load_jobs error: Invalid job id specified' >&2; exit 1", "큐에 없다"), ("echo 'Unable to contact slurm controller' >&2; exit 1", "큐를 못 봤다"), (None, "큐를 못 봤다")):
            if body is None:
                os.remove(q)
            else:
                open(q, "w").write("#!/bin/sh\n" + body + "\n"); os.chmod(q, 0o755)
            rc, o = go("status", "--root", top); chk(rc == 0 and frag in o, f"status: {(body or 'squeue 가 없다')[:40]} → {frag}")
        rc, o = go("collect", "--work", top, "--repo", T, "--dest", "db/raw/x", "--label", "ibba"); chk(rc == 2 and "sinfo" in o and "Traceback" not in o, "⛔음성: 노드의 이름을 못 읽으면 올리지 않는다")
        rc, o = go("status"); chk(rc == 2 and "--root" in o, "⛔음성: 볼 곳을 안 주면 거부")
    finally:
        Z.LEDGER = led; shutil.rmtree(T, ignore_errors=True)
    print(f"  zn2_ibb: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv[1:2]:
        return selftest()
    try:
        if sys.argv[1:2] == ["collect"]:
            return collect(sys.argv[2:])
        ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["gate", "status"]); ap.add_argument("set", nargs="?"); ap.add_argument("--root"); ap.add_argument("--width", type=int, default=150); a = ap.parse_args()
        if a.cmd == "gate" and not a.set or a.cmd == "status" and not a.root:
            ap.error("gate 는 세트가, status 는 --root 가 있어야 한다")
        print(gate(os.path.abspath(a.set)) if a.cmd == "gate" else status(os.path.abspath(a.root), a.width)); return 0
    except (Z.Refuse, F.Refuse) as x:
        print(f"⛔ {x}", flush=True); return 2


if __name__ == "__main__":
    sys.exit(main())
