#!/usr/bin/env python3
"""red_list.py — SIB 환원 차례 · 목록의 계산 (끝난 구조 위의 한 점 · 고비를 양쪽으로 민 것 · 기준 계산) 을 ORCA 로 돌리고 감시한다. 표준 라이브러리만 쓴다.
목록은 red_read.py need --build 가 규칙으로 짓고 봉인한다 (입력 글이 다 들어 있어 앞 결과가 필요 없다). 여기서는 계산이 됐는지만 본다 — 판정은 결과를 올린 뒤 red_read.py 가 한다.

  python3 tools/sib/red_list.py check  <목록> [--approved]                 봉인 대조 (--approved: 카드와 개정 1 이 승인됐는지까지)
  python3 tools/sib/red_list.py run    <목록> --work W --orca /절대/orca [--part 1/4] [--cap_h 시간] [--np_cap 12] [--min_np 4] [--retry]
  python3 tools/sib/red_list.py slurm  --mpi <OpenMPI 폴더> -- run <목록> …   학교 클러스터의 잡 안에서 (그 잡이 받은 몫으로)
  python3 tools/sib/red_list.py status <목록> --work W [--part 1/4]        감시 화면 (영수증만 읽는다)
  python3 tools/sib/red_list.py board  <목록> --work <잡 폴더들이 든 곳>      ibb 의 잡마다 큐의 형편과 감시 화면 (로그인 노드에서 · 읽기만)
  python3 tools/sib/red_list.py --selftest

차례: 프로브 (작은 라디칼로, 이 몫에 든 수준마다 하나) → 목록의 차례대로 (기준 계산은 맨 뒤). 궤도를 이어받는 한 점은 앞 계산 하나를 먼저 돈다. 멈췄다 다시 붙이면 끝난 것 다음부터 돈다.
몫 (--part i/n): 어림한 비용이 고르게 나눠지도록 도구가 정한다 (같은 목록 · 같은 n 이면 늘 같다).
종료 코드: 0 끝 · 2 시작 거부 · 3 기계가 바쁨 · 4 기술적으로 멈춤 · 5 상한에 걸려 멈춤.
⛔ 못 하는 것: 구조가 맞는 상태인지 · 전자가 옮겨 앉았는지 보지 않는다 (판독의 일) · 목록을 고치지 않는다.
"""
import argparse
import os
import re
import signal
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import red_job as J  # noqa: E402
import red_orca as R  # noqa: E402

Z, Refuse, load, dump, say = R.Z, R.Refuse, R.load, R.dump, R.say
AMEND = "D-2026-12-30-sib-reduction-order-amend1"
SOFT = {"scf", "noopt"}                                        # 그 계산만 못 낸 것 — 나머지는 잇는다 (판독이 '모른다' 로 읽는다)
COST = {"c3": 60, "c3t": 140, "x3": 6, "x4": 25, "fp": 25, "fm": 25}      # 어림한 비용의 비 (한 점 = 1 · 몫을 고르게 나누는 데만 쓴다)
WORD = {"v": "ωB97X-V", "m": "M06-2X", "v10": "ωB97X-V · ε 10", "v65": "ωB97X-V · ε 65", "m10": "M06-2X · ε 10", "m65": "M06-2X · ε 65", "vf": "온전한 기저", "mf": "온전한 기저 · M06-2X", "vr": "온전한 기저 (궤도 이어받음)", "mr": "온전한 기저 · M06-2X (궤도 이어받음)",
        "lam": "꺾인 꼴의 +1", "vg": "기체 ωB97X-V", "mg": "기체 M06-2X", "x3": "MP2 삼중", "x4": "MP2 사중", "c3": "CCSD(T)", "c3t": "CCSD(T1)", "fp": "고비에서 앞으로", "fm": "고비에서 뒤로"}


def check(root):
    p = os.path.join(root, "SHA256SUMS")
    if not os.path.exists(p):
        raise Refuse(f"봉인 (SHA256SUMS) 이 없다: {root}")
    if not os.path.isfile(os.path.join(root, "LIST.json")) or not os.path.isdir(os.path.join(root, "inputs")):
        raise Refuse(f"계산의 목록이 아니다 (LIST.json 과 inputs 가 있어야 한다): {root}")
    want = dict(reversed(ln.split("  ", 1)) for ln in open(p, encoding="ascii").read().splitlines()); have = ["LIST.json"] + sorted("inputs/" + n for n in os.listdir(os.path.join(root, "inputs")))
    if sorted(want) != sorted(have):
        raise Refuse(f"봉인 목록과 파일이 다르다: {sorted(set(want) ^ set(have))[:3]}")
    bad = [r for r in have if R.sha(os.path.join(root, r)) != want[r]]
    if bad:
        raise Refuse(f"봉인된 파일이 바뀌었다: {bad[:3]}")
    d = load(os.path.join(root, "LIST.json"))
    if not d or d.get("schema") != "sib_red_list/v1" or d.get("결정") != AMEND:
        raise Refuse("LIST.json 을 못 읽었다")
    N = [n for j in d["jobs"] for n in (j["name"], j.get("first")) if n]
    if len(set(N)) != len(N) or sorted("inputs/" + n + ".inp" for n in N) != have[1:]:
        raise Refuse("목록과 입력 파일이 안 맞는다")
    return d, R.sha(p)


def approved():
    a = R.approved(); L = [e for e in (load(Z.LEDGER) or {}).get("decisions") or [] if e.get("id") == AMEND]
    if len(L) != 1 or L[0].get("decision_state") != "active" or (L[0].get("ratification") or {}).get("state") != "ratified":
        raise Refuse("개정 1 이 아직 승인되지 않았다")
    return f"{a} · {AMEND.rsplit('-', 1)[1]}"


def split(jobs, part):
    """몫 'i/n' 의 잡들 — 비싼 것부터 가장 가벼운 몫에 넣는다. 차례는 목록의 차례 그대로."""
    if not part:
        return jobs
    m = re.fullmatch(r"([1-9]\d*)/([1-9]\d*)", part)
    if not m or int(m[1]) > int(m[2]):
        raise Refuse(f"몫을 못 읽었다: {part} (예: 1/4)")
    i, n = int(m[1]) - 1, int(m[2]); w = [0.0] * n; who = {}
    for j in sorted(jobs, key=lambda j: (-cost(j), j["name"])):
        k = min(range(n), key=lambda q: (w[q], q)); w[k] += cost(j); who[j["name"]] = k
    return [j for j in jobs if who[j["name"]] == i]


def cost(j):
    return COST.get(j["lev"], 1) * (j["natoms"] / 11) ** 3 * (2 if j.get("first") else 1)


class ListRunner(R.Runner):
    def __init__(self, root, work, orca, cap=12, retry=False, min_np=4, part=None):
        self.root, self.work, self.look = root, work, None; self.doc, self.seal = check(root); self.jobs = split(self.doc["jobs"], part); self.part = part
        self.cap, self.retry, self.min_np, self.orca, self.child, self.cur = cap, retry, min_np, orca, None, None; self.decision = approved()
        if not orca.startswith("/") or not os.access(orca, os.X_OK):
            raise Refuse(f"ORCA 를 절대경로로 실행할 수 없다: {orca}")
        self.env, self.mpi = Z.orca_env(orca); old = load(os.path.join(work, "RUNNER.json")) or {}
        if old.get("seal", self.seal) != self.seal or (old and old.get("part") != part):
            raise Refuse("이 작업 폴더는 다른 목록이나 다른 몫의 것이다 — 새 폴더로 돌린다")
        os.makedirs(work, exist_ok=True); self.lock()

    def look_at(self, name, lev, want, rec):
        """끝난 잡 하나 — 판독기와 같은 자 (red_job.py) 로 증거와 계산이 됐는지를 본다. 상태는 안 본다."""
        d = os.path.join(self.work, name); raw = open(os.path.join(d, name + ".out"), encoding="utf-8", errors="replace").read(); exe = open(os.path.join(d, name + ".inp"), encoding="ascii").read(); r = {"ok": False, "why": [], "code": None, "state": None}
        L = want.split("\n"); k = next(i for i, ln in enumerate(L) if ln.startswith("* xyz")); q, m = map(int, L[k].split()[2:4]); a = [(f[0], [float(v) for v in f[1:4]]) for f in (ln.split() for ln in L[k + 1:L.index("*", k + 1)])]
        s = {"atoms": [e for e, _ in a]}; x = {"kind": "sp", "mult": m}; t, why = J.one_run(raw); p = Z.parse_out(t); why += J.evidence(t, p, exe, want, lev, s, x, None if lev in J.PUSH else a)
        if J.FULL.get(lev) and not name.endswith("_a") and p["normal"] and "INITIAL GUESS: MOREAD" not in t:
            why.append("궤도를 이어받은 자취가 출력에 없다")
        if not why and p["normal"] and m > 1 and lev != "lam" and len(J.spins(t, lev) or []) != len(a):
            why.append("스핀 절을 못 읽었다")
        if why:
            r.update(why=why, code="evidence"); return r
        w = J.technical(t, p, rec, lev)
        if w:
            r.update(why=[w[1]], code=w[0]); return r
        r["ok"] = True; return r

    def do(self, name, lev, text, natoms, budget, big=False, keep=False, donor=None):
        """잡 하나를 돌리고 적는다. keep = 궤도 파일을 남긴다 (이어받을 계산이 끝날 때까지) · donor = 그 궤도를 낸 앞 계산. 두 영수증에 궤도 파일의 지문을 남겨 판독기가 이어진 것을 확인한다."""
        h = lambda n: R.sha(os.path.join(self.work, n, n + ".gbw")) if os.path.exists(os.path.join(self.work, n, n + ".gbw")) else None; given = h(donor) if donor else None
        rec = self.one(name, text, natoms, budget, big); r = self.look_at(name, lev, text, rec); g = os.path.join(self.work, name, name + ".gbw")
        rec.update({"앞": donor, "앞_gbw_sha256": given} if donor else {}); rec.update({"gbw_sha256": h(name)} if keep else {})
        if keep and os.path.exists(g):
            os.rename(g, g + ".keep")
        self.after(name, rec, r)
        if keep and os.path.exists(g + ".keep"):
            os.rename(g + ".keep", g)
        return r, rec

    def after(self, name, rec, r):
        """영수증을 적고 화면에 알린다 — 실패한 출력의 꼬리에 에너지가 있을 수 있어 소수점 셋째 자리가 넘는 수는 가린다 (결과를 열기 전이다)."""
        class Mask:
            def __init__(self, o):
                self.o = o

            def write(self, w):
                return self.o.write(re.sub(r"-?\d+\.\d{3,}", "…", w))

            def flush(self):
                self.o.flush()
        o = sys.stdout; sys.stdout = Mask(o)
        try:
            super().after(name, rec, r)
        finally:
            sys.stdout = o

    def clean(self, name):
        g = os.path.join(self.work, name, name + ".gbw")
        if os.path.exists(g):
            os.remove(g)

    def sealed(self, name):
        return open(os.path.join(self.root, "inputs", name + ".inp"), encoding="ascii").read()

    def probe(self, budget, levs):
        """작은 라디칼 (금속 이온 + CO₂) 로 이 몫의 수준마다 하나 — 낱말을 ORCA 가 받는지 · 궤도를 이어받는 길이 되는지. → 멈출 까닭 또는 None."""
        a = [("Na", [0.0, 0.0, 0.0]), ("O", [2.05, 1.12, 0.0]), ("C", [2.50, 0.0, 0.0]), ("O", [2.05, -1.12, 0.0])]
        for lv in levs:
            n = f"probe.{lv}"; f = J.FULL.get(lv); q, m = (1, 1) if lv == "lam" else (0, 2); T = [(n, R.input_text(n, lv, q, m, a, lv not in J.FULL))]
            if f:
                T = [(n + "_a", R.input_text(n + "_a", f, q, m, a)), (n, T[0][1].replace("%scf MaxIter 300 end", f'%moinp "../{n}_a/{n}_a.gbw"\n%scf MaxIter 300 end'))]
            for i, (k, t) in enumerate(T):
                if Z.job_state(self.work, k)[0] == "done":
                    continue
                r, _ = self.do(k, lv, t, 4, budget, big=lv[0] in "cx", keep=bool(f) and i == 0, donor=n + "_a" if f and i else None)
                if not r["ok"] and not (lv in J.PUSH and r["code"] == "noopt"):
                    return f"프로브 {k}: {r['why'][0]}"
            if f:
                self.clean(n + "_a")
        return None

    def go(self, cap_h=None):
        for z in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(z, self.on_signal)
        used = lambda: sum((load(os.path.join(self.work, d, "receipt.json")) or {}).get("wall_s") or 0 for d in os.listdir(self.work)) / 3600; cores, load1, mem = Z.host_facts(); budget = Z.rank_budget(self.cap, cores, load1); spent = used()
        say(f"봉인 {self.seal[:16]} · {self.decision} · 몫 {self.part or '전부'} · 잡 {len(self.jobs)} · 물리 코어 {cores} · 부하 {load1:.1f} · 남은 메모리 {mem / 1024:.1f} GB → 랭크 상한 {budget} · 지금까지 {spent:.1f} h" + (f" (상한 {cap_h:g} h)" if cap_h else ""))
        if budget < self.min_np:
            say(f"⛔ 기계가 바쁘다 — 비켜서 쓸 코어가 {max(0, budget)} 개뿐이다 (최소 {self.min_np}). 아무것도 시작하지 않았다."); return 3
        for n in ("END.txt", "STOPPED.txt"):
            if os.path.exists(os.path.join(self.work, n)):
                os.remove(os.path.join(self.work, n))
        self.board(pid=os.getpid(), start=Z.proc_start(os.getpid()), started=Z.now(), t0=time.time(), budget=budget, cores=cores, seal=self.seal, part=self.part, cap_h=cap_h, job=None)
        say("══ 프로브 ══"); w = self.probe(budget, list(dict.fromkeys(j["lev"] for j in self.jobs)))
        if w:
            return self.stop(4, w)
        lost, row_, spent = [], 0, used()
        for j in self.jobs:
            for k in filter(None, (j.get("first"), j["name"])):
                st, rec = Z.job_state(self.work, k); first = k == j.get("first")
                if first and Z.job_state(self.work, j["name"])[0] == "done":
                    continue                                   # 뒤의 것이 끝났으면 궤도는 이미 썼다
                if st == "done" and not (first and not os.path.exists(os.path.join(self.work, k, k + ".gbw"))):
                    continue
                if st == "done":                               # 앞 계산은 끝났는데 궤도 파일이 없다 — 다시 낸다
                    Z.set_aside(os.path.join(self.work, k), "failed")
                if st == "failed" and not self.retry and rec.get("code") in SOFT | R.TECH:
                    lost.append(k); break
                if cap_h and spent >= cap_h:
                    return self.stop(5, f"시간 상한 {cap_h:g} h 에 닿았다 (쓴 시간 {spent:.1f} h)")
                if Z.disk_free_gb(self.work) < 5:
                    return self.stop(4, "디스크 여유가 5 GB 가 안 된다")
                r, rec = self.do(k, j["lev"], self.sealed(k), j["natoms"], budget, j["big"], keep=first, donor=None if first else j.get("first")); spent += (rec.get("wall_s") or 0) / 3600
                if r["ok"]:
                    row_ = 0; continue
                if r["code"] not in SOFT | R.TECH:
                    return self.stop(4, f"{k}: {' · '.join(r['why'])}")
                lost.append(k); row_ += r["code"] in R.TECH; say(f"  ⚠ {k}: {r['why'][0]} — 이 계산만 못 낸 것으로 두고 나머지를 잇는다")
                if row_ >= 2:
                    return self.stop(4, f"ORCA 가 잇달아 둘에서 스스로 꺼졌다 ({' · '.join(lost)}) — 이 화면을 보내 주세요")
                break
            if j.get("first"):
                self.clean(j["first"])
        self.mark("END.txt", f"잡 {len(self.jobs)} 개 끝 · 쓴 시간 {spent:.1f} h" + (f" · 못 낸 것 {len(lost)}: {' · '.join(lost)}" if lost else "")); say("══ 끝 ══")
        return 0


def status(root, work, part=None, width=150):
    L = [f"══ SIB 환원 차례 · 목록의 계산 · ORCA (CPU) · 폴더 {os.path.basename(work.rstrip('/'))} · {Z.now()} ══"]; b = load(os.path.join(work, "RUNNER.json"))
    if b is None:
        return "\n".join(L + ["러너     아직 시작 전 (기록이 없다)"])
    J = split(check(root)[0]["jobs"], part if part is not None else b.get("part")); end, stop = (os.path.exists(os.path.join(work, n)) for n in ("END.txt", "STOPPED.txt")); run = Z.alive(b.get("pid"), b.get("start")) and not end and not stop
    st = {j["name"]: Z.job_state(work, j["name"])[0] for j in J}; spent = sum((load(os.path.join(work, n, "receipt.json")) or {}).get("wall_s") or 0 for n in os.listdir(work)) / 3600
    L.append("러너     " + ("도는 중" if run else "끝" if end else "멈춤" if stop else "사라짐 — 끝 표시 없이 꺼졌다 (시작한 줄을 다시 붙이면 이어 돈다)") + f" · 시작 {b.get('started')} · 계산 시간 합 {spent:.1f}" + (f" / 상한 {b['cap_h']:g} h" if b.get("cap_h") else " h"))
    L.append(f"잡       {sum(v == 'done' for v in st.values())}/{len(J)} 끝" + (f" · 못 낸 것 {sum(v == 'failed' for v in st.values())}" if "failed" in st.values() else "")); by = {}
    for j in J:
        o = by.setdefault(j["lev"], [0, 0]); o[1] += 1; o[0] += st[j["name"]] in ("done", "failed")
    n = b.get("job"); now = next((j["lev"] for j in J if n and n in (j["name"], j.get("first"))), None) if run else None
    L += [f"  [{'끝' if a == m else '진행' if a or k == now else '대기'}] {WORD.get(k, k):<24s} {a}/{m}" for k, (a, m) in by.items()]
    if run and n:
        f = os.path.join(work, n, n + ".out"); p = Z.parse_out(open(f, encoding="utf-8", errors="replace").read() if os.path.exists(f) else ""); rec = load(os.path.join(work, n, "receipt.json")) or {}
        L.append(f"지금     {n} ({WORD.get(re.sub('_a$', '', n.rsplit('.', 1)[1]), '')})" + (f" · 이완 {p['cycles']} 바퀴째" if p["cycles"] else "") + f" · {Z.hm(time.time() - rec.get('t0', time.time()))}"); ps = Z.session_pids(b.get("job_sid")); L.append(f"CPU      ORCA {b.get('np')} 랭크 · 프로세스 {len(ps)} 개 · 합계 {Z.cpu_of(ps):.0f} %")
        if os.path.exists(f) and time.time() - os.path.getmtime(f) > 7200:
            L.append("⚠        출력이 두 시간 넘게 그대로다 — CPU 줄이 0 % 근처면 멈춘 것이다")
    cores, load1, mem = Z.host_facts(); L.append(f"기계     부하 {load1:.1f} / 물리 코어 {cores} · 남은 메모리 {mem / 1024:.1f} GB")
    if end or stop:
        L.append(("끝       " if end else "멈춤     ") + open(os.path.join(work, "END.txt" if end else "STOPPED.txt"), encoding="utf-8").read().strip())
    return "\n".join(Z.cut(x, width) for x in L + ["판정     여기서는 안 한다 — 결과를 올린 뒤 읽는다"])


def board(root, top, width=150):
    """ibb 의 잡마다 큐의 형편과 러너 화면 — 1 단계의 화면 (red_ibb.py status) 에 이 목록의 것을 끼운다."""
    import red_ibb as G
    keep, G.R.status = G.R.status, lambda r, w, q: status(r, w, None, q)
    try:
        return G.status(top, root, width).replace("SIB 환원 차례 · 1 단계 ·", "SIB 환원 차례 · 1 단계의 마지막 묶음 ·", 1)
    finally:
        G.R.status = keep


def slurm(argv):
    """학교 클러스터의 잡 안에서 — 몫 읽기 · MPI 길은 zn_slurm.py 의 것 그대로."""
    import zn_slurm as S
    A = argparse.ArgumentParser(); A.add_argument("--mpi", required=True); A.add_argument("rest", nargs=argparse.REMAINDER); a = A.parse_args(argv); rest = a.rest[1:] if a.rest[:1] == ["--"] else a.rest
    n, mem = S.share(); S.lend(n, mem); S.use_mpi(a.mpi); return main(rest)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--selftest" in argv:
        import test_red_read
        return test_red_read.main(["list"])
    try:
        if argv[:1] == ["slurm"]:
            return slurm(argv[1:])
        A = argparse.ArgumentParser(description="SIB 환원 차례 — 목록의 계산"); A.add_argument("cmd", choices=["check", "run", "status", "board"]); A.add_argument("list"); A.add_argument("--work"); A.add_argument("--orca"); A.add_argument("--part"); A.add_argument("--cap_h", type=float)
        A.add_argument("--np_cap", type=int, default=12); A.add_argument("--min_np", type=int, default=4); A.add_argument("--retry", action="store_true"); A.add_argument("--approved", action="store_true"); A.add_argument("--width", type=int, default=150); a = A.parse_args(argv)
        root = a.list if os.path.isabs(a.list) else os.path.join(R.REPO, a.list) if os.path.isdir(os.path.join(R.REPO, a.list)) else os.path.abspath(a.list)
        if a.cmd == "check":
            d, h = check(root); print(f"목록 {os.path.basename(root)} · 잡 {len(d['jobs'])} · 봉인 {h[:16]}" + (f" · 승인 {approved()}" if a.approved else "")); return 0
        if not a.work:
            raise Refuse("--work 가 있어야 한다")
        if a.cmd == "status":
            print(status(root, a.work, a.part, a.width)); return 0
        if a.cmd == "board":
            print(board(root, os.path.abspath(a.work), a.width)); return 0
        r = ListRunner(root, os.path.abspath(a.work), a.orca or "", a.np_cap, a.retry, a.min_np, a.part)
        try:
            return r.go(a.cap_h)
        finally:
            r.unlock()
    except Refuse as e:
        print(f"⛔ {e}", flush=True); return 2


if __name__ == "__main__":
    sys.exit(main())
