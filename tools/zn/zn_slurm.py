#!/usr/bin/env python3
"""zn_slurm.py — 학교 클러스터 (Slurm) 의 잡 안에서 Zn ORCA 도구를 부른다. 표준 라이브러리만 쓴다.

  python3 zn_slurm.py check --mpi <OpenMPI 폴더> --orca <ORCA> --src <올린 hit2 결과> --want <그 SHA256SUMS 의 sha256> --work <새 폴더>
        새 기계 점검 — 물 넷 · I2 · Zn(H2O)6 을 이 잡의 몫으로 돌려 hit2 의 에너지 · 시간과 맞댄다 (본 계산 아님)
  python3 zn_slurm.py run --mpi <OpenMPI 폴더> -- zn_funnel.py run <세트> --work … --orca … --species …
        2 단계 러너를 이 잡의 몫으로 부른다
  python3 zn_slurm.py --selftest

왜: 러너 둘 (zn_orca.py · zn_funnel.py) 은 시작할 때 기계 전체의 코어와 부하를 보고 남의 몫을 비켜 간다. 클러스터의 CPU 노드에는 남의 잡이 늘 있어서
  그대로 부르면 '기계가 바쁘다' 로 시작하지 않는다. 여기서는 Slurm 이 이미 자리를 나눠 줬으니 그 몫만 본다: 랭크 = 작업 수 (SLURM_NTASKS) · 메모리 = 이 잡이 받은 양.
러너 파일은 안 고친다 (끝난 단계의 지문이 붙들고 있다) — 기계 사정을 묻는 함수 둘 (host_facts · rank_budget) 만 이 프로세스 안에서 바꾼다.
점검 기준 (돌리기 전에 정했다): 물 넷 · I2 는 1e-6 Eh, Zn(H2O)6 은 1e-5 Eh (0.0003 eV) 안. 뒤의 것은 마흔 바퀴 넘게 이완하는 무른 분자라 반올림이 쌓여서 느슨하게 둔다.
⛔ 못 하는 것: Slurm 밖 · 노드 둘 이상 · --ntasks 나 --mem 을 안 적은 잡은 거부한다 · 잡을 내거나 끄지 않는다 · 큰 분자의 속도는 모른다 (원자 19 개까지만 돌린다).
종료 코드: check — 0 통과 · 2 거부 · 3 hit2 와 다르다 · 4 계산이 안 됐다. run — 부른 도구의 것.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zn_orca as Z  # noqa: E402

SMALL = ("h2o_r2_gas", "h2o_r2_smd", "h2o_b3g_smd", "h2o_r2_cpcm", "i2_r2_smd18")
BIG, BIG_TOL = "zn_w6_r2_smd", 1e-5
TOOLS = ("zn_orca", "zn_funnel")


def share(env=None):
    """이 잡이 받은 몫 → (랭크, 메모리 MB)."""
    env = os.environ if env is None else env
    if not env.get("SLURM_JOB_ID"):
        raise Z.Refuse("Slurm 잡 안이 아니다 — 다른 기계에서는 러너를 바로 부른다")
    nodes, n, mem = env.get("SLURM_JOB_NUM_NODES") or env.get("SLURM_NNODES"), env.get("SLURM_NTASKS") or "", env.get("SLURM_MEM_PER_NODE") or ""
    if nodes != "1":
        raise Z.Refuse(f"노드 하나짜리 잡이 아니다 (노드 {nodes})")
    if not re.fullmatch(r"[1-9]\d*", n):
        raise Z.Refuse("작업 수를 안 적은 잡이다 (--ntasks)")
    if not re.fullmatch(r"[1-9]\d*", mem):                       # --mem=0 은 노드 전체라는 뜻이다 — 그것도 안 받는다
        raise Z.Refuse("메모리를 안 적은 잡이다 (--mem)")
    return int(n), int(mem)


def lend(n, mem):
    """러너가 보는 기계 사정을 이 잡의 몫으로 바꾼다."""
    real = Z.host_facts
    Z.host_facts = lambda: (n, 0.0, min(mem, real()[2]))
    Z.rank_budget = lambda cap, cores, load: min(cap, n)


def use_mpi(d):
    """이 폴더의 OpenMPI 만 쓰게 한다 (자식 프로세스의 라이브러리 길 · 앞의 길은 버린다)."""
    if not os.path.exists(os.path.join(d, "lib", "libmpi.so.40")) or not os.access(os.path.join(d, "bin", "mpirun"), os.X_OK):
        raise Z.Refuse(f"OpenMPI 폴더가 아니다: {d}")
    os.environ["LD_LIBRARY_PATH"] = os.path.join(os.path.abspath(d), "lib")


def check(a):
    import zn_seed
    n, mem = share(); lend(n, mem); use_mpi(a.mpi)
    if os.path.lexists(a.work):
        raise Z.Refuse("점검 폴더가 이미 있다 — 새 폴더로 부른다")
    R = Z.Runner(os.path.join(Z.REPO, "db/inputs/zn_binder_cluster_2026_12_23"), os.path.abspath(a.work), a.orca, cap=n, min_np=1)
    try:
        by = {j["job"]: j for j in R.jobs}
        print(f"── 새 기계 점검 · {n} 랭크 · 메모리 {mem / 1024:.0f} GB · MPI {R.mpi['btl']}\n   (i2_r2_smd18 은 ⛔ 로 나와도 된다 — hit2 에서도 계산은 끝났고 읽기 도구만 열화학 절을 못 읽었다)", flush=True)
        for k in (*SMALL, BIG):
            r = R.run_job(by[k], n)
            if not r["ok"] and k != "i2_r2_smd18":               # I2 는 hit2 에서도 읽기 도구만 멈췄다 — 아래에서 끝난 꼴까지 맞댄다
                print(f"⛔ {k} 가 안 됐다 — 이 기계의 ORCA 를 아직 쓰지 않는다", flush=True); return 4
        if os.path.dirname(os.path.dirname(os.path.realpath(R.mpi["mpirun"]))) != os.path.realpath(a.mpi):
            print("⛔ ORCA 가 다른 MPI 로 돌았다", flush=True); return 4
    finally:
        R.unlock()
    ok1, L1, w1 = zn_seed.same(a.src, a.work, SMALL, a.want); ok2, L2, w2 = zn_seed.same(a.src, a.work, [BIG], a.want, BIG_TOL)
    print("── hit2 의 에너지와 맞대기 (물 넷 · I2 는 1e-06 Eh · Zn(H2O)6 은 1e-05 Eh 안)\n" + "\n".join(L1 + L2), flush=True)
    if not (ok1 and ok2):
        print("⛔ hit2 와 다르다 — 이 기계의 ORCA 를 아직 쓰지 않는다", flush=True); return 3
    s, h = (json.load(open(os.path.join(d, BIG, "receipt.json"), encoding="utf-8")) for d in (a.work, a.src))
    print(f"✅ 점검 통과 — 가장 큰 차이 {max(w1, w2):.1e} Eh · Zn(H2O)6 이완 {s['summary']['cycles']} 바퀴 (hit2 {h['summary']['cycles']})")
    print(f"   속도: Zn(H2O)6 이 여기 {s['np']} 랭크로 {s['wall_s'] / 60:.1f} 분 · hit2 {h['np']} 랭크로 {h['wall_s'] / 60:.1f} 분 → hit2 의 {h['wall_s'] / max(s['wall_s'], 0.1):.2f} 배 빠르기", flush=True)
    return 0


def run(a):
    n, mem = share(); lend(n, mem); use_mpi(a.mpi)
    name = re.sub(r"\.py$", "", a.rest[0]) if a.rest else ""
    if name not in TOOLS:
        raise Z.Refuse(f"부를 수 있는 도구는 {' · '.join(t + '.py' for t in TOOLS)} 뿐이다 (받은 것: {name or '없음'})")
    sys.argv = [os.path.join(HERE, name + ".py"), *a.rest[1:]]
    return (Z if name == "zn_orca" else __import__(name)).main()


def selftest():
    import shutil
    import subprocess
    import tempfile
    ok = bad = 0

    def chk(c, m):
        nonlocal ok, bad
        print(("  ⭕ " if c else "  ⛔ ") + m); ok, bad = (ok + 1, bad) if c else (ok, bad + 1)

    def refuses(f, frag):
        try:
            f()
        except Z.Refuse as x:
            return frag in str(x)
        return False
    G = {"SLURM_JOB_ID": "7", "SLURM_JOB_NUM_NODES": "1", "SLURM_NTASKS": "10", "SLURM_MEM_PER_NODE": "40960"}
    chk(share(G) == (10, 40960), "몫: 작업 열 · 40 GB")
    chk(share({**G, "SLURM_JOB_NUM_NODES": "", "SLURM_NNODES": "1"}) == (10, 40960), "몫: 옛 이름 (SLURM_NNODES) 도 읽는다")
    for ch, frag in (({"SLURM_JOB_ID": ""}, "잡 안이 아니다"), ({"SLURM_JOB_NUM_NODES": "2"}, "노드 하나짜리"), ({"SLURM_JOB_NUM_NODES": ""}, "노드 하나짜리"), ({"SLURM_NTASKS": ""}, "--ntasks"),
                     ({"SLURM_NTASKS": "0"}, "--ntasks"), ({"SLURM_MEM_PER_NODE": ""}, "--mem"), ({"SLURM_MEM_PER_NODE": "0"}, "--mem")):
        chk(refuses(lambda: share({**G, **ch}), frag), f"⛔음성: {ch} → 거부 ({frag})")
    kept = Z.host_facts, Z.rank_budget
    try:
        Z.host_facts = lambda: (76, 151.0, 300000)                 # 남의 잡으로 꽉 찬 노드
        chk(Z.rank_budget(12, *Z.host_facts()[:2]) < 1, "꽉 찬 노드에서는 러너가 그냥은 시작하지 않는다 (그래서 이 도구가 있다)")
        lend(10, 40960); c, load, mem = Z.host_facts()
        chk((c, load, mem) == (10, 0.0, 40960) and Z.rank_budget(12, c, load) == 10 and Z.rank_budget(6, c, load) == 6, "몫으로 바꾸면 랭크 열 (러너의 상한이 더 작으면 그쪽)")
        chk(Z.plan_job(45, Z.rank_budget(12, c, load), mem) == (10, 2500) and Z.plan_job(3, 10, mem)[0] == 4, "큰 분자는 랭크 열 · 물은 넷")
        Z.host_facts = lambda: (76, 151.0, 9000); lend(10, 40960)
        chk(Z.host_facts()[2] == 9000, "노드에 남은 메모리가 몫보다 적으면 그쪽을 쓴다")
    finally:
        Z.host_facts, Z.rank_budget = kept
    T = tempfile.mkdtemp(prefix="zn_slurm_")
    try:
        inst = Z.fake_install(os.path.join(T, "apps")); mpi = os.path.join(T, "apps/ompi"); SET = "db/inputs/zn_binder_cluster_2026_12_23"
        src = os.path.join(Z.REPO, "db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905"); want = Z.sha(os.path.join(src, "SHA256SUMS"))
        E = {k: json.load(open(os.path.join(src, k, "receipt.json"), encoding="utf-8"))["summary"]["E"] for k in (*SMALL, BIG)}
        old = os.environ.pop("LD_LIBRARY_PATH", None); os.environ["LD_LIBRARY_PATH"] = "/nowhere"; use_mpi(mpi); got = os.environ.pop("LD_LIBRARY_PATH"); os.environ.update({"LD_LIBRARY_PATH": old} if old is not None else {})
        chk(got == os.path.join(mpi, "lib"), "MPI 길: 앞의 길은 버리고 준 폴더만 남긴다")

        def go(*argv, shift=None, plan="i2_r2_smd18=nothermo", **ch):
            e = {**os.environ, **G, "PATH": os.path.join(T, "apps/bin") + os.pathsep + os.environ["PATH"], "FAKE_ORCA_PLAN": plan, "FAKE_ORCA_CYCLES": "2", "FAKE_ORCA_SLEEP": "0", "FAKE_ORCA_LOG": os.path.join(T, "log"),
                 "FAKE_ORCA_E": ",".join(f"{k}={v + 1e-9 + (shift or {}).get(k, 0):.12f}" for k, v in E.items()), "ZN_ORCA_TEST_HOST": "cores=76,load=151,mem=300000,disk=100", **ch}
            p = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), *argv], env={k: v for k, v in e.items() if v is not None}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=300)
            return p.returncode, p.stdout

        def ck(name, mpi=mpi, **k):
            return go("check", "--mpi", mpi, "--orca", inst, "--src", src, "--want", want, "--work", os.path.join(T, name), **k)
        rc, o = ck("a"); rec = {k: json.load(open(os.path.join(T, "a", k, "receipt.json"), encoding="utf-8")) for k in (*SMALL, BIG)} if rc == 0 else {}
        chk(rc == 0 and "✅ 점검 통과" in o and o.count("   같다  ") == 6 and "배 빠르기" in o, "점검: 여섯 잡이 다 hit2 와 같다")
        chk({k: r["np"] for k, r in rec.items()} == {**dict.fromkeys(SMALL, 4), BIG: 10} and rec[BIG]["mpi"]["mpirun"] == os.path.join(mpi, "bin/mpirun") and not os.path.exists(os.path.join(T, "a/.lock")), "점검: 물 · I2 는 넷 · Zn(H2O)6 은 열 랭크 · 준 MPI 로 · 잠금을 푼다")
        rc, o = ck("a"); chk(rc == 2 and "이미 있다" in o, "⛔음성: 있는 폴더에는 안 쓴다")
        rc, o = ck("b", shift={"h2o_r2_smd": 3e-6}); chk(rc == 3 and "⛔ 다르다 h2o_r2_smd" in o and "✅" not in o, "⛔음성: 물 하나가 3e-6 Eh 다르면 통과가 아니다")
        rc, o = ck("c", shift={BIG: 3e-6}); chk(rc == 0 and "✅ 점검 통과" in o, "Zn(H2O)6 은 3e-6 Eh 까지는 같은 것으로 본다")
        rc, o = ck("d", shift={BIG: 3e-5}); chk(rc == 3 and f"⛔ 다르다 {BIG}" in o and "✅" not in o, "⛔음성: Zn(H2O)6 이 3e-5 Eh 다르면 통과가 아니다")
        rc, o = ck("e", plan="h2o_r2_smd=scf,i2_r2_smd18=nothermo"); chk(rc == 4 and "안 됐다" in o and "✅" not in o and not os.path.exists(os.path.join(T, "e", BIG)), "⛔음성: 물 계산이 안 되면 거기서 멈춘다")
        rc, o = ck("f", plan=""); chk(rc == 3 and "끝난 꼴이 다르다" in o, "⛔음성: I2 의 끝난 꼴이 hit2 와 다르면 통과가 아니다")
        rc, o = ck("g", SLURM_JOB_ID=None); chk(rc == 2 and "잡 안이 아니다" in o and not os.path.exists(os.path.join(T, "g")), "⛔음성: Slurm 밖에서는 거부")
        rc, o = ck("h", mpi=T); chk(rc == 2 and "OpenMPI 폴더가 아니다" in o, "⛔음성: MPI 폴더가 아니면 거부")
        two = os.path.join(T, "two"); shutil.copytree(mpi, two); rc, o = ck("i", mpi=two); chk(rc == 4 and "다른 MPI 로" in o, "⛔음성: ORCA 가 준 것과 다른 MPI 를 물면 통과가 아니다")
        rc, o = go("run", "--mpi", mpi, "--", "zn_orca.py", "run", os.path.join(Z.REPO, SET), "--work", os.path.join(T, "r"), "--orca", inst, "--stages", "probe")
        chk(rc == 0 and "랭크 상한 10" in o and "══ 끝 ══" in o, "러너를 부른다: 꽉 찬 노드에서도 이 잡의 몫으로 돈다")
        rc, o = go("run", "--mpi", mpi, "--", "zn_orca.py", "check", os.path.join(Z.REPO, SET), SLURM_NTASKS=None); chk(rc == 2 and "--ntasks" in o, "⛔음성: 작업 수를 안 적은 잡에서는 러너도 안 부른다")
        rc, o = go("run", "--mpi", mpi, "--", "zn_collect.py"); chk(rc == 2 and "부를 수 있는 도구" in o, "⛔음성: 다른 도구는 안 부른다")
        rc, o = go("run", "--mpi", mpi, "--", "zn_funnel.py", "check", os.path.join(T, "none")); chk(rc != 0 and "부를 수 있는" not in o and "Traceback" not in o, "2 단계 러너 (zn_funnel.py) 도 이 길로 불린다")
    finally:
        shutil.rmtree(T, ignore_errors=True)
    print(f"  zn_slurm: ⭕ {ok} · ⛔ {bad}")
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv[1:2]:
        return selftest()
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["check", "run"]); ap.add_argument("--mpi", required=True)
    for k in ("orca", "src", "want", "work"):
        ap.add_argument("--" + k)
    i = sys.argv.index("--") if "--" in sys.argv else len(sys.argv)
    a = ap.parse_args(sys.argv[1:i]); a.rest = sys.argv[i + 1:]
    if a.cmd == "check" and not (a.orca and a.src and a.want and a.work):
        ap.error("check 는 --orca · --src · --want · --work 가 다 있어야 한다")
    try:
        return check(a) if a.cmd == "check" else run(a)
    except Z.Refuse as x:
        print(f"⛔ {x}", flush=True); return 2
    except Exception as x:
        import zn_seed
        if isinstance(x, zn_seed.Refuse):
            print(f"⛔ {x}", flush=True); return 2
        raise


if __name__ == "__main__":
    sys.exit(main())
