#!/usr/bin/env python3
"""test_zn2_ibb.py — Zn 2 단계 둘째 묶음의 ibb 줄들 (kb/projects/zn_step2b_ibb_lines_2026_12_24.md → zn2_ibb.sh → zn2_ibb.sbatch → zn_slurm.py · zn2_ibb.py) 을 문서에서 뽑아 가짜 클러스터에서 돌려 본다.

  python3 tools/zn/test_zn2_ibb.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn2_ibb.py --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다

가짜인 것: Slurm (잡이 따로 돈다 · 기다리기 · 앞 잡 · 시간 한도 · 거두기 · 노드가 꺼지는 것까지) · ORCA · MPI · ldd · 결정 원장 · git 서버 (폴더) · 집.
진짜인 것: 도구 · 카드 · git (파일 내용을 빼고 받은 메인 사본에서 필요한 것만 받는다) · 봉인한 세트에서 묶음마다 시작 둘씩만 남기고 다시 봉인한 것.
  기다리는 간격만 짧게 고친 사본으로 돌리고 줄의 지문도 그 사본의 것으로 바꾼다 — 다른 글자는 그대로다.
⛔ 못 하는 것: 진짜 Slurm 의 자리 배정 · 파티션의 시간 한도 · ORCA 가 Slurm 안에서 MPI 를 띄우는 것 (12-24 의 점검 잡이 봤다) · 속도는 모른다.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "--hit2"]
sys.path.insert(0, HERE)
import test_zn_day1_block as t0  # noqa: E402
import zn_funnel as zf  # noqa: E402

DOC, SH, SB, PY, SL = os.path.join(REPO, "kb/projects/zn_step2b_ibb_lines_2026_12_24.md"), "tools/zn/zn2_ibb.sh", "tools/zn/zn2_ibb.sbatch", "tools/zn/zn2_ibb.py", "tools/zn/zn_slurm.py"
chk = t0.chk; NODES = ["cnode01", "cnode02", "cnode-03"]              # 지어낸 이름
rd = lambda rel: open(os.path.join(REPO, rel), encoding="utf-8").read()
fp = lambda t: hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()
fences = lambda: [x.strip() for x in re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)]
table = lambda t: {f[0]: (f[1], f[2].split(), f[3]) for f in (ln.split("|") for ln in re.search(r'^T="(.*?)"$', t, re.S | re.M)[1].split("\n"))}
KALL = table(rd(SH)); SALL = sorted({v[0] for v in KALL.values()})
KIN = dict(list(KALL.items())[:2]); SETS = sorted({v[0] for v in KIN.values()})      # 처음 준 두 잡 — 시험은 거의 다 이 둘만 남긴 스크립트로 한다. 그 뒤에 더한 줄은 '더하기' · '한번에' 가 본다
FAST = [("sleep 5; for x in $N", "sleep 0.6; for x in $N"), ("sleep 2; done; stop", "sleep 0.5; done; stop")]

SLURM = r'''#!@PY@
import glob, json, os, re, signal, subprocess, sys, time
R = "@R@"; J = R + "/jobs"; me, a = os.path.basename(sys.argv[0]), sys.argv[1:]; os.makedirs(J, exist_ok=True); flag = lambda n: os.path.exists(R + "/" + n); text = lambda n: open(R + "/" + n).read().strip()
def jobs():
    out = []
    for p in sorted(glob.glob(J + "/*.json")):
        try: out.append(json.load(open(p)))
        except (OSError, ValueError): pass
    return out
def save(d):
    json.dump(d, open(J + f"/{d['i']}.tmp", "w")); os.replace(J + f"/{d['i']}.tmp", J + f"/{d['i']}.json")
def secs(t):
    m = re.fullmatch(r"(?:(\d+)-)?(\d+):(\d\d):(\d\d)", t); return (((int(m[1] or 0) * 24 + int(m[2])) * 60) + int(m[3])) * 60 + int(m[4])
def mine(i):                                    # 이 잡의 프로세스 전부 (cgroup 흉내)
    out = []
    for p in filter(str.isdigit, os.listdir("/proc")):
        try: e = open(f"/proc/{p}/environ", "rb").read()
        except OSError: continue
        if f"FAKE_SLURM={R}:{i}\0".encode() in e: out.append(int(p))
    return out
def kill(i, s):
    for q in mine(i):
        try: os.kill(q, s)
        except OSError: pass
if me == "sbatch":
    open(R + "/sbatch.log", "a").write(json.dumps(a, ensure_ascii=False) + "\n")
    if flag("reject"): print("sbatch: error: Batch job submission failed: Requested time limit is invalid (missing or exceeds some limit)", file=sys.stderr); sys.exit(1)
    if flag("odd"): print("Submitted?"); sys.exit(0)
    n = str(600000 + sum(1 for _ in open(R + "/sbatch.log"))); t = open(a[-1]).read(); o = dict(re.findall(r"^#SBATCH --?([\w-]+)[ =](\S+)", t, re.M)); o["t"] = a[a.index("-t") + 1] if "-t" in a else o["t"]
    env = dict(x.split("=", 1) for x in [y[9:] for y in a if y.startswith("--export=")][0].split(",")); name = a[a.index("-J") + 1]; env.update({k: v for k, v in os.environ.items() if k.startswith(("FAKE_ORCA", "ZN_ORCA_TEST_"))})
    env.update(SLURM_JOB_ID=n, SLURM_JOB_NAME=name, SLURM_JOB_NUM_NODES=o["N"], SLURM_NTASKS=o["ntasks"], SLURM_MEM_PER_NODE=str(int(o["mem"][:-1]) * 1024), OMPI_MCA_btl="tcp", LD_LIBRARY_PATH="/nowhere", FAKE_SLURM=f"{R}:{n}")
    s = J + f"/{n}.sh"; open(s, "w").write(t.replace("export PATH=", "export PATH=" + R + "/data/apps/bin:", 1))      # 가짜 ldd 가 보이게
    save({"i": n, "j": name, "T": "PENDING", "C": int(o["ntasks"]) * int(o["cpus-per-task"]), "l": o["t"], "dep": [y for x in a if x.startswith("--dependency=afterany:") for y in x.split(":")[1:]], "script": s, "env": env,
          "log": [x[9:] for x in a if x.startswith("--output=")][0].replace("%x", name).replace("%j", n)})
    subprocess.Popen([R + "/bin/slurmd", n], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print(f"{n};cluster" if flag("semi") else n)
elif me == "slurmd":
    i = a[0]; P, C = J + f"/{i}.json", J + f"/{i}.cancel"; d = json.load(open(P)); t0 = time.time()
    while not os.path.exists(C) and flag("up") and (flag("hold") or any(x["i"] in d["dep"] for x in jobs())): time.sleep(0.1)
    if os.path.exists(C) or not flag("up"): os.remove(P); sys.exit()
    open(R + "/order.log", "a").write(f"start {d['j']}\n"); d.update(T="RUNNING", t0=time.time()); save(d); log = open(d["log"], "a")
    if flag("before_job"): subprocess.run(["bash", R + "/before_job", d["env"]["REPO"]])
    p = subprocess.Popen(["bash", d["script"]], env=d["env"], cwd="/", stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    while p.poll() is None:
        why = "" if os.path.exists(C) else "crash" if flag("crash") else " DUE TO TIME LIMIT" if time.time() - d["t0"] > (float(text("limit")) if flag("limit") else secs(d["l"])) else None if flag("up") else "crash"
        if why is not None:
            if why != "crash":
                log.write(f"slurmstepd: error: *** JOB {i} ON cnode02 CANCELLED AT 2026-12-25T00:00:00{why} ***\n"); log.flush(); kill(i, signal.SIGTERM); t = time.time()
                while p.poll() is None and time.time() - t < 8: time.sleep(0.05)
            kill(i, signal.SIGKILL); p.wait(); break
        time.sleep(0.05)
    kill(i, signal.SIGKILL); open(R + "/order.log", "a").write(f"end {d['j']}\n"); os.remove(P)
elif me == "squeue":
    if flag("noqueue"): print("slurm_load_jobs error: Unable to contact slurm controller (connect failure)", file=sys.stderr); sys.exit(1)
    o = dict(zip(a, a[1:])); L = jobs() + [{"i": "7", "j": "mixer", "T": "RUNNING", "C": 9, "l": "1-12:00:00", "t0": time.time() - 90, "dep": []}] + (json.loads(text("others")) if flag("others") else [])
    if "-j" in o:
        L = [x for x in L if x["i"] == o["-j"]]
        if not L: print("slurm_load_jobs error: Invalid job id specified", file=sys.stderr); sys.exit(1)
    for x in L:
        if o.get("-n", x["j"]) == x["j"]:
            r = "None" if x["T"] == "RUNNING" else text("hold") if flag("hold") else "Dependency" if x["dep"] else "Priority"; m = int(time.time() - x.get("t0", time.time()))
            print(o["-o"].replace("%j", x["j"]).replace("%i", x["i"]).replace("%T", x["T"]).replace("%C", str(x["C"])).replace("%r", r).replace("%M", f"{m // 60}:{m % 60:02d}").replace("%l", x["l"]))
elif me == "scancel":
    open(R + "/scancel.log", "a").write(" ".join(a) + "\n"); open(J + f"/{a[0]}.cancel", "w").close()
elif me == "sinfo":
    if flag("nosinfo"): print("slurm_load_partitions: Unable to contact slurm controller", file=sys.stderr); sys.exit(1)
    print("\n".join(@NODES@ + @NODES@[:1]))
'''


def mini(a, b, n=2):
    """봉인한 세트 → 묶음마다 앞의 시작 n 개만 남기고 다시 봉인한 것 (가짜 ORCA 로도 마흔여덟 개씩은 오래 걸린다)."""
    d = json.load(open(os.path.join(a, "FUNNEL.json"), encoding="utf-8")); os.makedirs(os.path.join(b, "starts"))
    for s in d["species"]:
        s["tags"] = [t for k in "AB" for t in [t for t in s["tags"] if t["batch"] == k and not t["same_as"]][:n]]
        for t in s["tags"]:
            shutil.copy(os.path.join(a, "starts", f"{s['name']}__{t['tag']}.xyz"), os.path.join(b, "starts"))
    zf.dump(os.path.join(b, "FUNNEL.json"), d)
    with open(os.path.join(b, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{t0.z.sha(os.path.join(b, r))}  {r}\n" for r in zf.files(b))
    zf.check(b)


def first(t):
    """스크립트에서 더한 줄 (셋째 잡부터) 과 그 세트의 지문을 뺀 것 = 처음 준 두 잡의 꼴."""
    rows = re.search(r'^T="(.*?)"$', t, re.S | re.M)[1]; t = t.replace(rows, "\n".join(rows.split("\n")[:2]))
    for s in set(SALL) - set(SETS):
        t, n = re.subn(r"\n[0-9a-f]{64}  " + re.escape(s) + "/SHA256SUMS", "", t); assert n == 1, s
    return t


class Ibb(t0.Home):
    def __init__(self, T, name, patch=(), full=False, **env):
        super().__init__(T, name, USER="tester", **{"FAKE_ORCA_CYCLES": "1", "ZN_ORCA_TEST_HOST": "cores=76,load=151,mem=300000,disk=100", **env})
        home = self.env["HOME"]; self.M, self.R, self.A = (os.path.join(home, x) for x in ("work/Yonghoon-DEM-DFT", "work/runs/zn2b_2026_12_24", "apps")); os.makedirs(os.path.join(home, "work"))
        os.makedirs(self.A); os.rename(os.path.join(self.root, "far/apps/orca-6.1.1"), self.A + "/orca-6.1.1"); os.rename(os.path.join(self.root, "far/apps/openmpi-4.1.6"), self.A + "/openmpi-4.1.6-conda")      # 12-24 의 점검 줄이 두고 간 것
        o = open(self.A + "/orca-6.1.1/orca").read(); self.exe("home/apps/orca-6.1.1/orca", o.replace("\nexec ", "\n[ $# -gt 0 ] && echo 'job on CNODE02.cluster (cnode-03)'\nexec ", 1))      # 출력에 계산 노드의 이름이 섞이는 꼴
        os.makedirs(self.A + "/miniforge3/envs/uma/bin"); os.symlink(sys.executable, self.A + "/miniforge3/envs/uma/bin/python")
        for n in ("sbatch", "slurmd", "squeue", "scancel", "sinfo"):
            self.exe("bin/" + n, SLURM.replace("@PY@", sys.executable).replace("@R@", self.root).replace("@NODES@", json.dumps(NODES)))
        self.flag("up")
        self.patch = patch
        for s in SALL:
            shutil.rmtree(os.path.join(self.src, s), ignore_errors=True); mini(os.path.join(REPO, s), os.path.join(self.src, s))
        for rel, a, b in patch:                                            # 변이 — 지문까지 다시 맞춰서 (지문이 아니라 그 검사가 잡는지 본다)
            if rel != SH:
                x = open(os.path.join(self.src, rel), encoding="utf-8").read(); assert x.count(a) == 1, a
                self.put(rel, x.replace(a, b))
        self.both(); self.line = self.script(full); self.push("with set"); self.watch, self.load, self.halt = fences()[1:]
        t0.sh(["git", "clone", "-q", "--filter=blob:none", "--sparse", "-b", t0.BR, "file://" + self.origin, self.M], env=self.env)
        with open(os.path.join(self.M, "README.md"), "a") as g:
            g.write("user edit\n")
        self.before = self.state()

    def script(self, full):
        """우리 스크립트 (full = 표를 다 · 아니면 처음 준 두 잡만) 를 이 가짜 저장소에 맞춰 넣는다 → 붙이는 줄."""
        t = rd(SH) if full else first(rd(SH))
        for a, b in [*FAST, *((a, b) for rel, a, b in self.patch if rel == SH)]:
            assert t.count(a) == 1, a
            t = t.replace(a, b)
        for rel in [s + "/SHA256SUMS" for s in (SALL if full else SETS)] + sorted({rel for rel, _, _ in self.patch if rel != SH}):
            t = self.swap(t, rel)
        self.put(SH, t); return fences()[0].replace(fp(rd(SH)), fp(t))

    def swap(self, t, rel):
        t2, n = re.subn(r"[0-9a-f]{64}(?=  " + re.escape(rel) + r"\b)", t0.z.sha(os.path.join(self.src, rel)), t); assert n == 1, rel
        return t2

    def both(self, state="active", rat="ratified", species=None, amend1="ratified"):
        """지어낸 원장 — 카드 · 개정 1 · 개정 2."""
        sp = species if species is not None else [x for v in KALL.values() for x in v[1]] + ["i3_later"]
        self.put("db/governance/decisions.json", json.dumps({"decisions": [
            {"id": t0.z.DECISION, "decision_state": "active", "card_sha256": t0.z.sha(os.path.join(self.src, t0.CARD)), "ratification": {"state": "ratified"}},
            {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": amend1}, "machine": {"rule": zf.RULE}},
            {"id": "D-2026-12-24-zn-binder-cluster-amend2", "decision_state": state, "ratification": {"state": rat}, "machine": {"species": sp}}]}))

    def state(self):
        g = lambda *a: t0.sh(["git", *a], self.M, self.env)
        return g("rev-parse", "HEAD") + g("status", "--porcelain") + g("for-each-ref", "refs/heads", "refs/znfetch") + g("config", "-l", "--local")

    def flag(self, n, text=""):
        open(os.path.join(self.root, n), "w").write(text)

    def unflag(self, n):
        os.remove(os.path.join(self.root, n))

    def go(self, line=None):
        return self.paste(line or self.line)

    def sub(self):
        p = os.path.join(self.root, "sbatch.log"); return [json.loads(x) for x in open(p, encoding="utf-8")] if os.path.exists(p) else []

    def live(self):
        d = os.path.join(self.root, "jobs"); return sorted(json.load(open(os.path.join(d, f)))["j"] for f in os.listdir(d) if f.endswith(".json")) if os.path.isdir(d) else []

    def idle(self, t=150):
        return self.until(lambda: not self.live(), t)

    def end(self, x):
        return os.path.exists(os.path.join(self.R, x, "END.txt"))

    def text(self, rel):
        p = os.path.join(self.R, rel); return open(p, encoding="utf-8").read() if os.path.exists(p) else ""

    def ran(self, x):
        """잡 x 의 폴더에 있는 종"""
        d = os.path.join(self.R, x); return {n.split("__")[0] for n in os.listdir(d) if "__" in n} if os.path.isdir(d) else set()

    def uploaded(self):
        """올린 것을 새로 받아 → 풀고 → 판독기로 읽는다: [(런 이름, 끝까지 읽힌 종들, 올린 글)]"""
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); out = []
        for s in SALL:
            d = os.path.join(C, "db/raw", os.path.basename(s))
            for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
                t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_funnel.py"), "read", os.path.join(self.src, s), "--work", to, "--json", to + ".json"])
                txt = "".join(open(os.path.join(b, f), encoding="utf-8", errors="replace").read() for b, _, q in os.walk(to) for f in q)
                out.append((r, sorted(x["종"] for x in json.load(open(to + ".json", encoding="utf-8"))["species"] if not x["남은_잡"] and x.get("답")), txt))
        return out

    def close(self):
        if os.path.exists(os.path.join(self.root, "up")):
            self.unflag("up")                                            # 남은 가짜 잡을 끈다
        self.idle(20); super().close()


OUR = lambda x: f"zn2b_{x}"


def t_normal(H):
    o = H.go(); a = H.sub(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk(o.count("\n== ") == 5 and "✅ 냈다" in o and "⛔" not in o and o.count(": 돌기 시작했다") == 2 and "GPU 를 안 쓴다" in o.split("\n")[0] and "지금 쓰는 칸 9 (한도 60)" in o and "비준" in o, "보통: 한 줄로 낸다 — 다섯 걸음 · 비준 확인 · 이 계정이 쓰는 칸을 보여 준다")
    exp = [next(x for x in c if x.startswith("--export="))[9:] for c in a]
    chk(len(a) == len(KIN) and [c[:4] for c in a] == [["--parsable", "-J", OUR(x), "--no-requeue"] for x in KIN] and all(c[c.index("-t") + 1] == "7-00:00:00" and not any("dependency" in y for y in c) for c in a[:2])
        and all(f"SPECIES={':'.join(KIN[x][1])}," in e and f"SET={KIN[x][0]}," in e and e.endswith("RETRY=0") for x, e in zip(KIN, exp)), "보통: 표의 잡을 한 번씩 · 7 일 · 앞의 둘은 서로 기다리지 않는다 · 종과 세트를 그대로 넘긴다")
    sb = rd(SB); chk(all(f"#SBATCH {x}\n" in sb for x in ("-p cpu", "--qos=cpu-60", "-N 1", "--ntasks=10", "--cpus-per-task=2", "--mem=40G", "-t 7-00:00:00")) and "gres" not in sb, "잡: CPU 파티션 · 작업 열 × 칸 둘 · 메모리 · 시간을 적었고 GPU 는 안 달라고 한다")
    chk(H.idle() and all(H.end(x) for x in KIN) and all(H.ran(x) == set(KIN[x][1]) for x in KIN) and len(H.calls()) == len(set(H.calls())), "보통: 잡마다 맡은 종을 끝까지 돈다 · 같은 계산을 두 번 안 한다")
    np_ = {json.load(open(os.path.join(H.R, x, n, "receipt.json"), encoding="utf-8"))["np"] for x in KIN for n in os.listdir(os.path.join(H.R, x)) if os.path.exists(os.path.join(H.R, x, n, "receipt.json"))}
    chk(np_ == {10} and all("self,vader" in ln and "OMP=1" in ln for ln in open(H.env["FAKE_ORCA_LOG"])), "보통: 남의 잡으로 꽉 찬 노드에서도 랭크 열 · MPI 는 우리 설정 (노드의 tcp 가 아니다)")
    s = H.screen(); chk(len(w) == 1 and w[0] == H.watch and all(f"── {x} · 잡 6000" in s for x in KIN) and s.count("큐에 없다 (끝났거나 꺼졌다)") == len(KIN) and s.count("러너     끝") == len(KIN) and all(f"[끝] {n}" in s for v in KIN.values() for n in v[1])
                          and not re.search(r"^(CPU|기계)  ", s, re.M) and s.count("판정     ") == 1 and "첫 묶음" in s and "⚠" not in s, "보통: 화면이 준 watch 줄 = 문서의 줄 · 잡마다 큐와 종의 상태를 보여 주고 로그인 노드의 부하는 안 보여 준다")
    v = os.listdir(os.path.join(H.env["HOME"], "work/zn_ibb")); D = os.path.join(H.env["HOME"], "work/zn_ibb", v[0]); fs = {os.path.relpath(os.path.join(b, f), D) for b, _, q in os.walk(D) for f in q}; pk = len([x for x in os.listdir(H.M + "/.git/objects/pack") if x.endswith(".pack")])
    chk(H.state() == H.before and pk <= 6 and len(v) == 1 and len(v[0]) == 12 and SL in fs and not any(x.startswith(("litdb", "kb", "db/raw")) for x in fs), f"보통: 메인 사본의 판 · 고친 파일 · 가지 · 설정이 그대로다 · 필요한 파일만 한 번에 받는다 (꾸러미 {pk})")
    n = len(a); H.put("kb/note.md", "v7\n"); H.push("moved on"); o = H.go(); chk(o.count("맡은 종이 다 끝나 있다") == len(KIN) and "새로 낼 잡이 없다" in o and len(H.sub()) == n and "⛔" not in o, "끝난 뒤 다시 붙이면 아무것도 안 낸다")


def t_upload(H):
    H.go(); H.idle(); o = H.go(H.load); up = H.uploaded()
    chk(o.count("✅ 올렸다") == len(KIN) and "눌러서" in o and [re.sub(r"_\d{4}_\d{6}$", "", r) for r, _, _ in up] == ["ibb" + x for x in KIN] and [d for _, d, _ in up] == [sorted(KIN[x][1]) for x in KIN], "올리기: 잡마다 새 폴더로 올리고 판독기가 맡은 종을 끝까지 읽는다")
    chk(not any(n.lower() in t.lower() for _, _, t in up for n in NODES) and all("<host>" in t for _, _, t in up) and not any(n.lower() in o.lower() for n in NODES) and not any(H.root in t for _, _, t in up), "올리기: 계산 노드의 이름과 집 폴더를 가린다")
    chk("가장 낮은 것" not in o and o.count("여기서는 안 보여 준다") == len(KIN) and all("가장 낮은 것" in t for _, _, t in up), "올리기: 결과 글은 올리기만 하고 화면에는 안 찍는다 (첫 묶음을 읽기 전에는 안 본다)")
    o = H.go(H.load); chk(o.count("이미 올라가 있다") == len(KIN) and len(H.uploaded()) == len(up) and H.state().split("\n")[0] == H.before.split("\n")[0], "올리는 줄을 또 붙이면 새로 올리지 않는다")
    H.flag("nosinfo"); shutil.rmtree(H.R + "/" + list(KIN)[0]); o = H.go(H.load); chk("결과 폴더가 없다" in o and "sinfo" in o and "못 올렸다" in o, "⛔음성: 노드의 이름을 못 읽으면 올리지 않는다")


def t_watch(H):
    a, b = list(KIN)[:2]; one, two = KIN[a][1][0], KIN[b][1][0]; H.flag("hold", "Resources"); H.setenv(FAKE_ORCA_PLAN=f"{one}__A1_opt=hang,{two}__A2_opt=hang"); o = H.go(); s = H.screen()
    chk(o.count("기다리는 중 (Resources)") == 2 and "✅ 냈다" in o and s.count("기다리는 중 (Resources)") == 2 and "러너 " not in s, "기다림: 자리가 날 때까지 까닭과 함께 보여 준다")
    H.unflag("hold"); ok = H.until(lambda: {f"{one}__A1_opt", f"{two}__A2_opt"} <= set(H.calls()), 60); s = H.screen(); chk(ok and s.count("도는 중 · 0:") == 2 and s.count("칸 20") == 2 and s.count("[진행]") == 2 and f"지금     {one}__A1_opt" in s and "프로세스" not in s, "도는 중: 잡 둘이 함께 돌고 지금 하는 계산이 보인다")
    H.flag("noqueue"); s = H.screen(); chk(s.count("큐를 못 봤다") == 2 and s.count("모름 — 큐를 봐야 안다") == 2 and "사라짐" not in s, "⛔음성: 큐를 못 보면 꺼졌다고 하지 않는다"); H.unflag("noqueue")
    n = len(H.calls()); o = H.go(); chk(o.count("또 내지 않는다") == 2 and "새로 낼 잡이 없다" in o and len(H.sub()) == 2 and len(H.calls()) == n, "⛔음성: 도는 중에 다시 붙이면 아무것도 안 낸다")
    o = H.go(H.load); chk(o.count("아직 큐에 있다") == 2 and "올릴 것이 없다" in o and not H.uploaded(), "⛔음성: 도는 중에는 올리지 않는다")
    H.flag("crash"); H.idle(); H.unflag("crash"); s = H.screen(); chk(s.count("사라짐") == 2 and s.count("큐에 없다") == 2 and os.path.exists(H.R + f"/{a}/.lock"), "노드가 갑자기 꺼지면 화면이 '사라짐' 이라고 한다")
    H.setenv(FAKE_ORCA_PLAN=""); H.flag("hold", "Priority"); H.go(); s = H.screen(); chk(s.count("끝난 계산 다음부터 이어 돈다") == 2 and "사라짐" not in s, "다시 낸 잡이 기다리는 동안에는 앞 잡의 '사라짐' 을 안 보여 준다"); H.unflag("hold")
    chk(H.idle() and H.end(a) and H.end(b) and H.calls().count(f"{one}__A1_opt") == 2 and H.calls().count(f"{one}__A1_sp") == 1 and "죽은 러너의 잠금을 치운다" in H.text(f"{a}/runner.log"), "꺼진 뒤 같은 줄을 붙이면 돌던 계산 하나만 다시 돌고 끝까지 간다")


def t_limit(H):
    a, b = list(KIN)[:2]; one = KIN[a][1][0]; H.setenv(FAKE_ORCA_PLAN=f"{one}__A1_opt=hang"); H.go(); H.until(lambda: f"{one}__A1_opt" in H.calls(), 60); H.until(lambda: OUR(b) not in H.live(), 90); H.flag("limit", "1"); H.idle(); H.unflag("limit"); s = H.screen()
    chk(not H.end(a) and H.end(b) and "신호" in H.text(f"{a}/STOPPED.txt") and "러너     멈춤" in s and "DUE TO TIME LIMIT" in s and "CNODE" not in H.text(f"{a}/STOPPED.txt"), "시간 한도: 돌던 계산을 거두고 멈춘 표시를 남긴다 · 화면이 까닭을 보여 준다")
    H.setenv(FAKE_ORCA_PLAN=""); o = H.go(); chk(o.count("맡은 종이 다 끝나 있다") == 1 and len(H.sub()) == 3 and H.idle() and H.end(a) and H.calls().count(f"{one}__A1_opt") == 2 and len(H.calls()) == len(set(H.calls())) + 1, "시간 한도 뒤 같은 줄: 안 끝난 잡만 내고 그 계산 하나만 다시 돈다")


def t_stop(H):
    a, b = list(KIN)[:2]; H.setenv(FAKE_ORCA_PLAN="*=hang"); H.go(); H.until(lambda: sum(c.endswith("_opt") for c in H.calls()) == 2, 90); o = H.go(H.halt)
    chk(o.count("를 거뒀다") == 2 and "✅ 멈췄다" in o and not H.live() and open(H.root + "/scancel.log").read().split() == ["600002", "600001"], "거두는 줄: 우리 잡 둘만 거둔다 (뒤엣것부터 · 남의 잡은 안 건드린다)")
    chk(all("신호" in H.text(f"{x}/STOPPED.txt") for x in (a, b)) and not subprocess.run(["pgrep", "-f", H.root + "/.*_opt.inp"], capture_output=True, text=True).stdout.strip(), "거두는 줄: 멈춘 표시가 남고 남은 ORCA 가 없다")
    o = H.go(H.halt); chk(o.count("는 큐에 없다") == 2 and "✅ 멈췄다" in o, "거두는 줄을 또 붙여도 괜찮다"); o = H.go(H.load); chk(o.count("✅ 올렸다") == 2 and [d for _, d, _ in H.uploaded()] == [[], []], "멈춘 잡도 올릴 수 있다 (끝난 종은 없다고 읽힌다)")


def t_lane(H):
    a, b = list(KIN)[:2]; H.setenv(FAKE_ORCA_PLAN=f"{KIN[a][1][0]}__A1_opt=hang"); o = H.go(); H.until(lambda: sum(c.endswith("_opt") for c in H.calls()) == 1, 60); s = H.screen()
    chk([y for y in H.sub()[1] if "dependency" in y] == ["--dependency=afterany:600001"] and "앞 잡 600001 이 끝난 뒤" in o and "기다리는 중 (Dependency)" in o and "기다리는 중 (Dependency)" in s and H.ran(b) == set(), "같은 줄의 잡: 앞 잡이 끝날 때까지 기다린다")
    o = H.go(H.halt); chk("✅ 멈췄다" in o and open(H.root + "/scancel.log").read().split() == ["600002", "600001"] and open(H.root + "/order.log").read().split("\n")[:2] == [f"start {OUR(a)}", f"end {OUR(a)}"] and H.ran(b) == set(), "거두는 줄: 기다리던 잡부터 거둬서 그 사이 시작하지 않는다")
    H.setenv(FAKE_ORCA_PLAN=""); H.go(); chk(H.idle() and H.end(a) and H.end(b) and open(H.root + "/order.log").read().split("\n")[2:6] == [f"start {OUR(a)}", f"end {OUR(a)}", f"start {OUR(b)}", f"end {OUR(b)}"], "같은 줄의 잡: 하나가 끝난 뒤 저절로 다음이 돈다")


def deps(c):
    return [y.split(":", 1)[1] for y in c if y.startswith("--dependency=afterany:")]


def t_more(H):
    """처음 준 줄로 낸 잡 가운데 하나는 끝났고 하나는 도는 동안, 표에 줄을 더한 새 줄을 붙인다."""
    a, b = KIN; c, d = [x for x in KALL if x not in KIN]; one = KIN[b][1][0]; H.setenv(FAKE_ORCA_PLAN=f"{one}__A1_opt=hang"); H.go(); ok = H.until(lambda: H.end(a) and OUR(a) not in H.live() and f"{one}__A1_opt" in H.calls(), 90)
    H.line = H.script(True); H.push("rows added"); o = H.go(); s = H.sub()
    chk(ok and [x[2] for x in s] == [OUR(x) for x in KALL] and "맡은 종이 다 끝나 있다" in o and o.count("또 내지 않는다") == 1 and "✅ 냈다" in o and all(f"SET={KALL[x][0]}," in y and f"SPECIES={':'.join(KALL[x][1])}," in y for x, z in zip((c, d), s[2:]) for y in z if y.startswith("--export=")), "줄을 더한 뒤: 끝난 잡과 도는 잡은 그대로 두고 새 잡 둘만 제 세트 · 종으로 낸다")
    chk([deps(x) for x in s[2:]] == [[], ["600002"]] and "앞 잡 600002 이 끝난 뒤" in o, "줄을 더한 뒤: 앞 잡이 끝난 줄은 바로 돌고, 앞 잡이 도는 줄은 그 잡을 기다린다")
    ok = H.until(lambda: H.end(c) and OUR(c) not in H.live(), 90); s = H.screen(); q = [x for x in s.split("\n") if x.startswith("── ")]
    chk(ok and len(q) == 4 and "큐에 없다" in q[0] and "도는 중" in q[1] and "큐에 없다" in q[2] and "기다리는 중 (Dependency)" in q[3] and H.ran(d) == set() and "⚠" not in s and all(f"[끝] {n}" in s for n in KALL[c][1]) and f"지금     {one}__A1_opt" in s, "줄을 더한 뒤: 같은 watch 줄이 네 잡을 다 보여 준다 (세트가 달라도)")
    o = H.go(H.halt); chk(o.count("를 거뒀다") == 2 and o.count("는 큐에 없다") == 2 and open(H.root + "/scancel.log").read().split() == ["600004", "600002"] and not H.live() and H.ran(d) == set(), "거두는 줄: 더한 잡까지 뒤엣것부터 거둔다")
    H.setenv(FAKE_ORCA_PLAN=""); H.go(); s = H.sub(); chk([x[2] for x in s[4:]] == [OUR(b), OUR(d)] and deps(s[5]) == ["600005"] and H.idle() and all(H.end(x) for x in KALL) and H.calls().count(f"{one}__A1_opt") == 2 and len(H.calls()) == len(set(H.calls())) + 1, "다시 붙이면 남은 두 잡만 차례로 이어 돈다")
    o = H.go(H.load); up = H.uploaded(); chk(o.count("✅ 올렸다") == 4 and [d for _, d, _ in up] == [sorted(KALL[x][1]) for x in KALL] and [re.sub(r"_\d{4}_\d{6}$", "", r) for r, _, _ in up] == ["ibb" + x for x in KALL], "올리는 줄: 네 잡을 제 세트의 폴더로 올린다")


def t_four(H):
    """처음 준 줄을 아직 안 붙였어도 새 줄 하나로 넷이 다 돈다."""
    L = list(KALL); o = H.go(); s = H.sub(); j = {x: str(600001 + i) for i, x in enumerate(L)}; want = [[j[y] for y in L[:i] if KALL[y][2] == KALL[x][2]] for i, x in enumerate(L)]
    chk([x[2] for x in s] == [OUR(x) for x in L] and [deps(x) for x in s] == [[":".join(w)] if w else [] for w in want] and o.count(": 돌기 시작했다") == 2 and o.count("기다리는 중 (Dependency)") == len(L) - 2 and "⛔" not in o, "한 번에: 네 잡을 다 내고 줄마다 앞 잡만 기다리게 한다")
    ok = H.idle(); e = open(H.root + "/order.log").read().split("\n"); chk(ok and all(H.end(x) and H.ran(x) == set(KALL[x][1]) for x in L) and all(e.index(f"start {OUR(x)}") > e.index(f"end {OUR(y)}") for x in L for y in L[:L.index(x)] if KALL[y][2] == KALL[x][2]) and len(H.calls()) == len(set(H.calls())), "한 번에: 한 번에 둘씩 끝까지 돈다 · 같은 계산을 두 번 안 한다")


def t_queue(H):
    a, b = list(KIN)[:2]; other = lambda *n: H.flag("others", json.dumps([{"i": str(90 + i), "j": x, "T": "PENDING", "C": 20, "l": "1:00:00", "dep": []} for i, x in enumerate(n)]))
    H.flag("noqueue"); o = H.go(); chk("큐를 못 본다" in o and not H.sub() and "보내 주세요" in o, "⛔음성: 큐를 못 보면 내지 않는다"); H.unflag("noqueue")
    other(OUR(a), OUR(b)); o = H.go(); chk("새로 낼 잡이 없다" in o and not H.sub() and "== ②" not in o, "⛔음성: 둘 다 큐에 있으면 내지 않는다")
    other(OUR(a), OUR(b) + "2"); H.flag("semi"); o = H.go(); chk([c[2] for c in H.sub()] == [OUR(b)] and "✅ 냈다" in o and "잡 90 · PENDING" in o and H.idle() and H.end(b) and not H.ran(a), "큐에 있는 잡만 건너뛴다 · 이름이 비슷한 잡은 남의 것으로 본다 · '번호;클러스터' 꼴의 응답도 읽는다")


def t_pins(H):
    for rel in ("tools/zn/zn_funnel.py", "tools/zn/zn_orca.py", PY, SL, SB, "tools/zn/zn_collect.py", "tools/sdcp/orca_mpi_env.sh", SETS[0] + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "내지 않았다" in o and not H.sub(), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 내지 않는다"); H.put(rel, t)
    x = sorted(os.listdir(os.path.join(H.src, SETS[0], "starts")))[3]; p = f"{SETS[0]}/starts/{x}"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and not H.sub(), "⛔음성: 시작 구조 하나가 바뀌어 있어도 내지 않는다"); H.put(p, t)
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# changed\n"); H.push("script changed"); o = H.go(); chk("zn2_ibb.sh: FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다"); H.put(SH, t); H.push("back")
    H.flag("before_job", 'echo "# x" >> "$1/tools/zn/zn_orca.py"\n'); H.go(); H.idle(); s = H.screen(); chk("받아 둔 파일이 바뀌었다" in s and not H.calls() and s.count("⚠") >= 2, "⛔음성: 기다리는 사이 도구가 바뀌면 잡이 돌리지 않고 화면이 까닭을 보여 준다"); H.unflag("before_job")
    os.rename(H.origin, H.origin + ".gone"); o = H.go(); chk("== ①" not in o and "보내 주세요" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_ledger(H):
    for kw, frag, m in (({"state": "proposed", "rat": "none"}, "개정 2", "개정 2 가 비준돼 있지 않으면"), ({"state": "active", "rat": "none"}, "개정 2", "개정 2 에 비준 기록이 없으면"), ({"species": [x for v in KIN.values() for x in v[1]][1:]}, "적지 않은 종", "개정 2 가 적지 않은 종이 세트에 있으면"), ({"amend1": "none"}, "개정", "개정 1 이 비준돼 있지 않으면")):
        H.both(**kw); H.push("ledger"); o = H.go(); chk(frag in o and "지문이나 비준이 안 맞는다" in o and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 내지 않는다")
    H.both(); H.push("back"); led = "$1/db/governance/decisions.json"; H.flag("before_job", f"sed -i 's/amend2/amend9/' {led}\n"); H.go(); H.idle(); s = H.screen(); chk("봉인이나 비준이 안 맞는다 — 돌리지 않았다" in s and not H.calls() and len(H.sub()) == 2, "⛔음성: 잡이 시작할 때도 비준을 다시 본다"); H.unflag("before_job"); n = len(H.sub())
    H.both(); H.ledger("proposed"); H.push("card"); o = H.go(); chk("지문이나 비준이 안 맞는다" in o and len(H.sub()) == n, "⛔음성: 카드가 비준돼 있지 않으면 내지 않는다")


def t_submit(H):
    H.flag("reject"); o = H.go(); chk("sbatch 가 거절했다" in o and "time limit is invalid" in o and "✅ 냈다" not in o and "응답이 이상하다" not in o and len(H.sub()) == 1, "⛔음성: Slurm 이 거절하면 그 까닭을 보여 주고 다음 잡도 내지 않는다"); H.unflag("reject")
    H.flag("odd"); o = H.go(); chk("응답이 이상하다" in o and "다시 붙이지 말고" in o and "✅ 냈다" not in o and len(H.sub()) == 2, "⛔음성: 응답을 못 읽으면 다시 붙이지 말라고 한다"); H.unflag("odd")
    H.flag("hold", "PartitionTimeLimit"); o = H.go(H.line.replace("bash $F", "TL=6-00:00:00 RETRY=1 bash $F")); chk(o.count("시간 한도에 걸려 시작하지 않는다") == 2 and all(c[c.index("-t") + 1] == "6-00:00:00" and any(y.endswith("RETRY=1") for y in c) for c in H.sub()[2:]), "시간 한도가 안 맞아 못 시작하면 알린다 · 한도는 TL 로 바꾼다")


def t_retry(H):
    a = list(KIN)[0]; one = KIN[a][1][0]; H.setenv(FAKE_ORCA_PLAN=f"{one}__A2_sp=mpi"); H.go(); H.idle(); s = H.screen(); chk("MPI" in H.text(f"{a}/STOPPED.txt") and "러너     멈춤" in s and not H.end(a) and H.end(list(KIN)[1]), "⛔음성: 통신 오류면 그 잡은 멈추고 다른 잡은 끝까지 간다")
    H.setenv(FAKE_ORCA_PLAN=""); n = len(H.calls()); H.go(); H.idle(); chk(len(H.calls()) == n and not H.end(a), "⛔음성: 그대로 다시 붙이면 같은 자리에서 멈추고 새로 돌리지 않는다")
    H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.idle() and H.end(a) and H.calls().count(f"{one}__A2_sp") == 2, "RETRY=1 이면 멈춘 계산부터 끝까지 간다")


def t_missing(H):
    for p, frag, m in ((H.A + "/miniforge3", "python 3.8 이상이 없다", "쓸 python"), (H.A + "/orca-6.1.1", "ORCA 나 MPI 가 없다", "ORCA"), (H.A + "/openmpi-4.1.6-conda", "ORCA 나 MPI 가 없다", "MPI"), (H.root + "/bin/sinfo", "sinfo 가 없다", "Slurm 명령")):
        os.rename(p, H.root + "/away"); o = H.go(); chk(frag in o and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 이 없으면 멈춘다"); os.rename(H.root + "/away", p)
    H.exe("home/apps/openmpi-4.1.6-conda/lib/BROKEN", ""); o = H.go(); chk("빠진 라이브러리: libhwloc" in o and not H.sub(), "⛔음성: MPI 에 빠진 라이브러리가 있으면 내지 않는다"); os.remove(H.A + "/openmpi-4.1.6-conda/lib/BROKEN")
    m = open(H.A + "/openmpi-4.1.6-conda/bin/mpirun").read(); H.exe("home/apps/openmpi-4.1.6-conda/bin/mpirun", m.replace("echo rank1", "exit 1")); o = H.go(); chk("랭크 둘이 안 뜬다" in o and not H.sub(), "⛔음성: 랭크 둘이 안 뜨면 내지 않는다"); H.exe("home/apps/openmpi-4.1.6-conda/bin/mpirun", m)
    o = H.go(H.load); chk("올릴 폴더나 도구가 없다" in o, "⛔음성: 낸 적이 없으면 올리지 않는다"); o = H.go("bash $HOME/work/zn2_ibb.sh again"); chk("할 일은" in o, "⛔음성: 모르는 할 일은 안 한다")


LANE = [(SH, rd(SH)[re.search(r'^T="', rd(SH), re.M).start():].split('"')[1].split("\n")[1], re.sub(r"\|\d$", "|1", rd(SH)[re.search(r'^T="', rd(SH), re.M).start():].split('"')[1].split("\n")[1]))]      # 둘째 잡을 첫 잡과 같은 줄에
CASES = {"보통": (t_normal,), "올리기": (t_upload,), "감시": (t_watch,), "한도": (t_limit,), "거두기": (t_stop,), "차례": (t_lane, LANE), "큐": (t_queue,), "지문": (t_pins,), "비준": (t_ledger,), "제출": (t_submit,), "다시": (t_retry,), "없는것": (t_missing,)}
if len(KALL) > 2:
    CASES.update({"더하기": (t_more,), "한번에": (t_four, (), True)})
MUT = {
    "이미 큐에": (SH, 'if [ -n "$j" ]; then echo "   zn2b_$x: 이미', 'if false; then echo "   zn2b_$x: 이미', ["큐"]), "끝난 잡": (SH, 'elif [ -e "$R/$x/END.txt" ]', "elif false", ["보통"]), "큐 조회": (SH, '|| stop "squeue 조회 실패', '|| echo "squeue 조회 실패', ["큐"]),
    "지문 목록": (SH, 'ZN_PINS && for s in', "ZN_PINS; for s in", ["지문"]), "비준": (SH, '"$PYX" -B tools/zn/zn2_ibb.py gate "$s" || exit 1;', 'true "$s";', ["비준"]), "빠진 라이브러리": (SH, '[ -z "$x" ] || stop "빠진', '[ -z "$x" ] || echo "빠진', ["없는것"]), "랭크 둘": (SH, '] || stop "랭크 둘', '] || echo "랭크 둘', ["없는것"]),
    "거절": (SH, '|| stop "sbatch 가 거절했다', '|| echo "sbatch 가 거절했다', ["제출"]), "이상한 응답": (SH, "grep -qxE '[0-9]+' || stop", "grep -qxE '[0-9]+' || echo", ["제출"]), "같은 줄": (SH, "${d:+--dependency=afterany$d}", "", ["차례"]), "거두는 차례": (SH, "$(printf '%s\\n' $ALL | tac)", "$ALL", ["거두기"]),
    "올릴 때 큐": (SH, 'if [ -n "$j" ]; then echo "── zn2b_$x: 아직', 'if false; then echo "── zn2b_$x: 아직', ["감시"]), "시간 한도 알림": (SH, "*TimeLimit*|*WallDuration*)", "*Nothing*)", ["제출"]), "RETRY": (SB, '= 1 ] && echo --retry', "= 2 ] && echo --retry", ["다시"]), "잡의 지문": (SB, 'cd "$REPO" && sha256sum -c --quiet ZN_PINS ||', 'cd "$REPO" ||', ["지문"]),
    "잡의 비준": (SB, '|| { echo "⛔ 봉인이나 비준이', '|| true || { echo "⛔ 봉인이나 비준이', ["비준"]), "개정 2": (PY, 'if len(e) != 1 or e[0].get("decision_state") != "active" or (e[0].get("ratification") or {}).get("state") != "ratified":', "if len(e) != 1:", ["비준"]), "개정 2 의 종": (PY, "        if more:\n", "        if False:\n", ["비준"]),
    "노드 이름 가리기": (PY, '[(r, "<host>") for r in hit] + m0(home, user, host)', "m0(home, user, host)", ["올리기"]), "노드 이름 못 읽음": (PY, "if rc or not nodes:", "if False:", ["올리기"]), "결과 글": (PY, "            hide.append(1)\n", "            pass\n", ["올리기"]),
    "큐를 못 봄": (PY, 'if rc and "invalid job id" not in err.lower():', "if False:", ["감시"]), "기다리는 잡의 화면": (PY, 'elif word.startswith("기다리는 중"):', "elif False:", ["감시"]), "로그의 까닭": (PY, 'for x in bad[-2:]]', "for x in []]", ["한도"]), "줄 가르기": (SH, '[ "$(col $y 4)" = "$(col $x 4)" ] && read', '[ -n "$y" ] && read', ["한번에"]), "몫": (SL, "    n, mem = share(); lend(n, mem); use_mpi(a.mpi)\n    name", "    n, mem = share(); use_mpi(a.mpi)\n    name", ["보통"]),
}


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="zn2ibb_")
    try:
        for i, (k, (f, *x)) in enumerate(CASES.items()):
            if names and k not in names:
                continue
            H = None
            try:
                H = Ibb(T, f"i{i}", [*patch, *(x[0] if x else [])], full=len(x) > 1); f(H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:200]}")
            finally:
                if H:
                    H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def repin():
    s = rd(SH); s2 = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(REPO, m[1].strip()), "rb").read()) + m[1], s)
    d = rd(os.path.relpath(DOC, REPO)); d2 = re.sub(r"[0-9a-f]{64}(?=  \$F)", fp(s2), d)
    open(os.path.join(REPO, SH), "w", encoding="utf-8").write(s2); open(DOC, "w", encoding="utf-8").write(d2); print("스크립트", fp(s2)[:16], "· 문서의 줄", d2.count(fp(s2)))


def main():
    if "--repin" in ARGS:
        return repin()
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__)]
    if "--mutate" in ARGS:
        for k, (rel, a, b, cs) in MUT.items():
            assert rd(rel).count(a) == 1, (k, rd(rel).count(a))
        todo = [k for k in MUT if not names or k in names]
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(todo, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, todo)))
        for k, rc in R:
            print(("  빨강 " if rc else "  ⛔ 초록 ") + k)
        red = sum(rc != 0 for _, rc in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    if "--one-mutant" in ARGS:
        rel, a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, [(rel, a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = fences(), rd(os.path.relpath(DOC, REPO)); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))
    chk(len(fs) == 4 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 0, 0, 0] and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins) and {r for _, r in pins} >= {PY, SB, SL, *(s + "/SHA256SUMS" for s in SALL)}, "문서: 줄마다 한 줄 · 지문이 맞다 (안 맞으면 --repin)")
    for s in SALL:
        have = sorted(x["name"] for x in json.loads(rd(s + "/FUNNEL.json"))["species"]); chk(have == sorted(n for v in KALL.values() if v[0] == s for n in v[1]), f"세트 {os.path.basename(s)} 의 종 {len(have)} 을 잡들이 겹치지 않게 하나씩 맡는다")
    chk(len({v[2] for v in KALL.values()}) <= 2 and all(re.search(rf"^\| zn2b_{x} \| {re.escape(' · '.join(v[1]))} ", doc, re.M) for x, v in KALL.items()), "줄은 둘뿐이다 (한 번에 칸 마흔까지) · 문서의 표가 스크립트의 표와 같다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH), rd(SB))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH) + rd(SB)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn2ibb_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn2_ibb: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
