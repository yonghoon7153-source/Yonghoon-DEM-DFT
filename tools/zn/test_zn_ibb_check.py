#!/usr/bin/env python3
"""test_zn_ibb_check.py — ibb 점검 한 줄 (kb/projects/zn_step2_ibb_check_2026_12_24.md → zn_ibb_check.sh → zn_ibb_check.sbatch → zn_slurm.py) 을 문서에서 뽑아 가짜 ibb 에서 돌려 본다.

  python3 tools/zn/test_zn_ibb_check.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn_ibb_check.py --repin         도구를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다

가짜인 것: Slurm (sbatch · squeue — 낸 잡을 이 컴퓨터에서 바로 돌린다 · 넘긴 변수만 준다) · ssh (kgy 의 집) · ORCA · MPI · ldd · curl · 결정 원장 · git 서버 (폴더) · 집.
진짜인 것: 도구 · 봉인 입력 · 카드 · 올린 hit2 결과 · git (파일 내용을 빼고 받은 메인 사본에서 필요한 것만 받는다).
⛔ 못 하는 것: 진짜 Slurm 의 자리 배정 · ORCA 가 Slurm 안에서 MPI 를 띄우는 것 · 속도 · ssh 로 kgy 에 닿는지는 모른다.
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
ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "--hit2"]
sys.path.insert(0, HERE)
import test_zn_day1_block as t0  # noqa: E402
import zn_slurm as sl  # noqa: E402

DOC = os.path.join(REPO, "kb/projects/zn_step2_ibb_check_2026_12_24.md"); SH, SB = "tools/zn/zn_ibb_check.sh", "tools/zn/zn_ibb_check.sbatch"
RAW = "db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905"; JOBS = [*sl.SMALL, sl.BIG]
chk = t0.chk; KGY = "kgy" + "@test"                       # 지어낸 주소 — test_zn_day1_block 의 가짜 ssh 가 아는 것
rd = lambda rel: open(os.path.join(REPO, rel), encoding="utf-8").read()
fp = lambda t: hashlib.sha256(t.encode() if isinstance(t, str) else t).hexdigest()
line = lambda: re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)


def hit2_e(shift=None):
    return ",".join(f"{j}={json.load(open(os.path.join(REPO, RAW, j, 'receipt.json'), encoding='utf-8'))['summary']['E'] + 1e-9 + (shift or {}).get(j, 0):.12f}" for j in JOBS)


SBATCH = r'''#!@PY@
import json, os, re, subprocess, sys
R = "@R@"; a = sys.argv[1:]; open(R + "/sbatch.log", "a").write(json.dumps(a, ensure_ascii=False) + "\n")
if os.path.exists(R + "/reject"): print("sbatch: error: AssocMaxWallDurationPerJobLimit", file=sys.stderr); sys.exit(1)
if os.path.exists(R + "/odd"): print("Submitted?"); sys.exit(0)
n = 500000 + sum(1 for _ in open(R + "/sbatch.log")); name = a[a.index("-J") + 1]; script = a[-1]; t = open(script).read(); opt = dict(re.findall(r"^#SBATCH --?([\w-]+)[ =](\S+)", t, re.M))
env = dict(x.split("=", 1) for x in [y[9:] for y in a if y.startswith("--export=")][0].split(","))
env.update({k: v for k, v in os.environ.items() if k.startswith(("FAKE_", "ZN_ORCA_TEST_"))}); env.update(SLURM_JOB_ID=str(n), SLURM_JOB_NAME=name, SLURM_JOB_NUM_NODES=opt["N"], SLURM_NTASKS=opt["ntasks"], SLURM_MEM_PER_NODE=str(int(opt["mem"][:-1]) * 1024), OMPI_MCA_btl="tcp", LD_LIBRARY_PATH="/nowhere")
if os.path.exists(R + "/before_job"): subprocess.run(["bash", R + "/before_job", env["REPO"]])
log = [x[9:] for x in a if x.startswith("--output=")][0].replace("%x", name).replace("%j", str(n))
job = R + f"/job_{n}.sh"; open(job, "w").write(t.replace("export PATH=", "export PATH=" + R + "/data/apps/bin:", 1))      # 가짜 ldd 가 보이게
open(R + "/queue", "a").write(f"{name} RUNNING 20\n"); subprocess.run(["bash", job], env=env, cwd="/", stdin=subprocess.DEVNULL, stdout=open(log, "w"), stderr=subprocess.STDOUT)
left = [x for x in open(R + "/queue") if not x.startswith(name + " ")]; open(R + "/queue", "w").writelines(left)
print(f"{n};cluster" if os.path.exists(R + "/semi") else n)
'''


class Ibb(t0.Home):
    def __init__(self, T, name, patch=None, **env):
        super().__init__(T, name, FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="i2_r2_smd18=nothermo", USER="tester", ZN_ORCA_TEST_HOST="cores=76,load=151,mem=300000,disk=100", **env)
        home = self.env["HOME"]; self.apps = os.path.join(home, "apps"); self.M = os.path.join(home, "work/Yonghoon-DEM-DFT")
        shutil.copytree(os.path.join(REPO, RAW), os.path.join(self.src, RAW)); self.line = line()[0].strip().replace("<kgy 주소>", KGY)
        for rel, a, b in patch or []:                                     # 변이 — 지문까지 다시 맞춰서 (지문이 아니라 그 검사가 잡는지 본다)
            self.put(rel, open(os.path.join(self.src, rel), encoding="utf-8").read().replace(a, b, 1))
        if patch:
            t = open(os.path.join(self.src, SH), encoding="utf-8").read(); t = re.sub(r"[0-9a-f]{64}(  tools/zn/\S+)", lambda m: fp(open(os.path.join(self.src, m[1].strip().rstrip('"')), "rb").read()) + m[1], t); self.put(SH, t); self.line = self.line.replace(fp(rd(SH)), fp(t))
        self.push("with raw")
        t0.sh(["git", "clone", "-q", "--filter=blob:none", "--sparse", "-b", t0.BR, "file://" + self.origin, self.M], env=self.env)
        with open(os.path.join(self.M, "README.md"), "a") as f:
            f.write("user edit\n")
        os.makedirs(os.path.join(self.apps, "miniforge3/envs/uma/bin")); os.symlink(sys.executable, os.path.join(self.apps, "miniforge3/envs/uma/bin/python"))
        self.exe("bin/sbatch", SBATCH.replace("@PY@", sys.executable).replace("@R@", self.root)); open(os.path.join(self.root, "queue"), "w").write("mixer RUNNING 9\n")
        self.exe("bin/squeue", f"#!/bin/sh\n[ -e {self.root}/noqueue ] && {{ echo 'slurm_load_jobs error' >&2; exit 1; }}\ncat {self.root}/queue\n")
        s = open(os.path.join(self.root, "bin/ssh")).read(); self.exe("bin/ssh", s.replace("#!/bin/sh\n", f"#!/bin/sh\necho ssh >> {self.root}/ssh.log; [ -e {self.root}/nossh ] && {{ echo 'Permission denied (publickey,password).' >&2; exit 255; }}\n", 1))
        self.state = self.main_state()

    def main_state(self):
        g = lambda *a: t0.sh(["git", *a], self.M, self.env)
        return g("rev-parse", "HEAD") + g("status", "--porcelain") + g("for-each-ref", "refs/heads", "refs/znfetch") + g("config", "-l", "--local")

    def go(self):
        o = self.paste(self.line); L = os.path.join(self.env["HOME"], "work/ibb_jobs"); logs = sorted(os.listdir(L)) if os.path.isdir(L) else []
        self.log = open(os.path.join(L, logs[-1]), encoding="utf-8").read().replace(self.root, "") if logs else ""
        t0.SCREENS.append(self.log)
        if t0.SHOW:
            print(self.log)
        return o

    def flag(self, n, text=""):
        open(os.path.join(self.root, n), "w").write(text)

    def unflag(self, n):
        os.remove(os.path.join(self.root, n))

    def count(self, n):
        p = os.path.join(self.root, n); return sum(1 for _ in open(p)) if os.path.exists(p) else 0

    def repin(self, rel, text):
        self.put(rel, text); self.push("touch " + rel)


def t_normal(H):
    o = H.go(); a = json.loads(open(os.path.join(H.root, "sbatch.log")).read()) if H.count("sbatch.log") else []
    chk(o.count("\n== ") == 5 and "✅ ORCA 옮김" in o and "✅ 냈다 — 점검 잡 500001" in o and "⛔" not in o and "CPU ORCA 점검" in o, "보통: ORCA 를 옮기고 점검 잡 하나를 낸다")
    chk(H.count("sbatch.log") == 1 and a[:4] == ["--parsable", "-J", "zncheck", "--no-requeue"] and "지금 쓰는 칸 9 (한도 60)" in o, "보통: 한 번만 내고 이 계정이 쓰는 칸을 보여 준다")
    sb = rd(SB); chk(all(f"#SBATCH {x}\n" in sb for x in ("-p cpu", "--qos=cpu-60", "-N 1", "--ntasks=10", "--cpus-per-task=2", "--mem=40G", "-t 02:00:00")) and "gres" not in sb, "잡: CPU 파티션 · 작업 열 × 칸 둘 · 메모리 · 시간을 적었고 GPU 는 안 달라고 한다")
    chk("✅ 점검 통과" in H.log and H.log.count("   같다  ") == 6 and "== 끝 (종료 코드 0" in H.log and H.calls() == JOBS, "보통: 잡이 여섯 계산을 돌려 hit2 와 같다고 한다")
    chk(all("self,vader" in ln and "OMP=1" in ln for ln in open(H.env["FAKE_ORCA_LOG"])), "보통: ORCA 는 노드의 다른 MPI 설정 (tcp) 이 아니라 우리 설정으로 돈다")
    w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]; s = t0.sh(["sh", "-c", w[0][len("watch -n 30 '"):-1]], cwd="/", env=H.env) if len(w) == 1 else ""
    chk("잡 500001 ·" in s and "[끝] 물 4/4 → [끝] I2 → [끝] Zn(H2O)6 → [끝] hit2 와 맞대기" in s and "폴더     ~/work/runs/zn_ibb_check_" in s and "판정     ✅ 점검 통과" in s and "⚠" not in s, "보통: 화면이 준 watch 줄이 이 잡의 단계와 판정을 보여 준다")
    pk = len([x for x in os.listdir(os.path.join(H.M, ".git/objects/pack")) if x.endswith(".pack")]); chk(H.main_state() == H.state and pk <= 6, f"보통: 메인 사본의 판 · 고친 파일 · 가지 · 설정이 그대로다 · 파일은 한 번에 받는다 (꾸러미 {pk})")
    v = os.listdir(os.path.join(H.env["HOME"], "work/zn_ibb")); fs = {os.path.relpath(os.path.join(b, f), os.path.join(H.env["HOME"], "work/zn_ibb", v[0])) for b, _, q in os.walk(os.path.join(H.env["HOME"], "work/zn_ibb", v[0])) for f in q}
    chk(len(v) == 1 and len(v[0]) == 12 and "tools/zn/zn_slurm.py" in fs and not any(x.startswith(("litdb", "kb")) or "zn_collect" in x for x in fs), "보통: 필요한 파일만 판 이름 폴더에 푼다")
    H.put("kb/note.md", "v7\n"); H.push("moved on"); o = H.go(); chk("✅ 냈다 — 점검 잡 500002" in o and "ORCA 옮김" not in o and H.count("ssh.log") == 1 and "moved on" in o and "✅ 점검 통과" in H.log, "다시 붙임: ORCA 는 또 옮기지 않고 새 폴더에서 다시 본다")


def t_queue(H):
    H.flag("queue", "zncheck PENDING 20\nmixer RUNNING 9\n"); o = H.go(); chk("이미 큐에 있다" in o and not H.count("sbatch.log") and "보내 주세요" in o, "⛔음성: 점검 잡이 큐에 있으면 또 내지 않는다")
    H.flag("queue", "zncheck2 PENDING 20\n"); H.flag("noqueue"); o = H.go(); chk("큐를 못 본다" in o and not H.count("sbatch.log"), "⛔음성: 큐를 못 보면 내지 않는다")
    H.unflag("noqueue"); H.flag("semi"); o = H.go(); chk("✅ 냈다 — 점검 잡 500001." in o, "이름이 비슷한 잡은 남의 것으로 본다 · '번호;클러스터' 꼴의 응답도 읽는다")


def t_ssh(H):
    H.flag("nossh"); o = H.go(); chk("Permission denied" in o and "보내 주세요" in o and "== ①" not in o and not os.path.exists(H.apps + "/orca-6.1.1") and not H.count("sbatch.log"), "⛔음성: kgy 에 못 붙으면 아무것도 안 낸다")
    H.unflag("nossh"); o = H.go(); chk("✅ ORCA 옮김" in o and "✅ 냈다" in o and not os.path.exists(H.apps + "/.zn_copy"), "그 뒤 다시 붙이면 옮기고 낸다")


def t_mpi(H):
    H.exe("far/apps/openmpi-4.1.6/lib/BROKEN", ""); mm = f'#!/bin/sh\necho "$*" >> {H.root}/mm.log\nwhile [ $# -gt 0 ]; do [ "$1" = -p ] && p=$2; shift; done\nmkdir -p $p/bin $p/lib && : > $p/lib/libmpi.so.40 && cp {H.root}/far/apps/openmpi-4.1.6/bin/mpirun $p/bin/\n'
    H.exe("mm", mm); o = H.go(); chk("micromamba: FAILED" in o and "MPI 를 못 받았다" in o and not H.count("sbatch.log") and not H.count("mm.log"), "⛔음성: 받은 micromamba 의 지문이 다르면 안 부른다")
    H2 = Ibb(os.path.dirname(H.root), H.name + "b", [(SH, "443d1d661dae658b6759b11202ab3f914678e4a0fff571d27c0d574182d1b520", fp(mm))])
    try:
        H2.exe("far/apps/openmpi-4.1.6/lib/BROKEN", ""); H2.exe("mm", mm.replace(H.root, H2.root))
        t = open(os.path.join(H2.src, SH), encoding="utf-8").read(); t2 = t.replace(fp(mm), fp(open(os.path.join(H2.root, "mm"), "rb").read())); H2.line = H2.line.replace(fp(t), fp(t2)); H2.repin(SH, t2); H2.exe("far/apps/orca-6.1.1/BROKEN", "")
        ldd = os.path.join(H2.root, "data/apps/bin/ldd"); x = open(ldd).read(); H2.exe("data/apps/bin/ldd", x.replace("#!/bin/sh\n", f"#!/bin/sh\ncase \"$1\" in */orca_*_mpi) [ -e {H2.apps}/orca-6.1.1/BROKEN ] && {{ echo '\tlibgone.so.1 => not found'; exit 0; }};; esac\n", 1)); o = H2.go()
        chk("안 쓴다: ~/apps/openmpi-4.1.6 — 빠진 라이브러리 libhwloc.so.15" in o and "MPI 를 새로 받는다" in o and "openmpi=4.1.6" in open(H2.root + "/mm.log").read(), "옮긴 MPI 가 안 맞으면 까닭을 말하고 conda-forge 의 같은 판을 받는다")
        chk("안 쓴다: ~/apps/openmpi-4.1.6-conda — orca_leanscf_mpi 에 빠진 라이브러리 libgone.so.1" in o and "ORCA 와 맞는 MPI 를 못 찾았다" in o and not H2.count("sbatch.log"), "⛔음성: ORCA 에 빠진 라이브러리가 있으면 어느 MPI 로도 내지 않는다")
        os.remove(H2.apps + "/orca-6.1.1/BROKEN"); o = H2.go(); chk("MPI = ~/apps/openmpi-4.1.6-conda" in o and "✅ 점검 통과" in H2.log and H2.count("mm.log") == 1, "받아 둔 MPI 로 점검이 끝까지 간다 (또 받지 않는다)")
    finally:
        H2.close()


def t_tools(H):
    for rel in ("tools/zn/zn_slurm.py", SB, "tools/zn/zn_seed.py", t0.SETDIR + "/SHA256SUMS", RAW + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.repin(rel, t + "\n"); o = H.go(); chk(f"{rel}: FAILED" in o and "내지 않았다" in o and not H.count("sbatch.log"), f"⛔음성: {rel.split('/')[-1]} ({rel.split('/')[1]}) 가 바뀌어 있으면 내지 않는다"); H.repin(rel, t)
    H.ledger("proposed"); H.push("not ratified"); o = H.go(); chk("지문이나 비준이 안 맞는다" in o and not H.count("sbatch.log"), "⛔음성: 카드가 비준돼 있지 않으면 내지 않는다"); H.ledger("active", "ratified"); H.push("back")
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.repin(SH, t + "# changed\n"); o = H.go(); chk("zn_ibb_check.sh: FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다"); H.repin(SH, t)
    os.rename(H.origin, H.origin + ".gone"); o = H.go(); chk("== ①" not in o and "보내 주세요" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_slurm(H):
    H.flag("reject"); o = H.go(); chk("sbatch 가 거절했다" in o and "AssocMax" in o and "✅ 냈다" not in o and "응답이 이상하다" not in o, "⛔음성: Slurm 이 거절하면 그 까닭을 보여 준다")
    H.unflag("reject"); H.flag("odd"); o = H.go(); chk("응답이 이상하다" in o and "다시 붙이지 말고" in o and "✅ 냈다" not in o, "⛔음성: 응답을 못 읽으면 다시 붙이지 말라고 한다")
    H.unflag("odd"); H.flag("before_job", 'echo "# x" >> "$1/tools/zn/zn_orca.py"\n'); o = H.go(); chk("받아 둔 파일이 바뀌었다" in H.log and not H.calls() and "종료 코드" not in H.log, "⛔음성: 기다리는 사이 도구가 바뀌면 잡이 돌리지 않는다")


def t_watch(H):
    p = os.path.join(REPO, "tools/zn/watch_zn_ibb_check.sh"); r = subprocess.run(["bash", p, "--selftest"], capture_output=True, text=True); chk(r.returncode == 0 and "⛔ 0" in r.stdout, "감시 화면의 시험 — " + (r.stdout.strip().split("\n") or [""])[-1].strip())
    H.setenv(FAKE_ORCA_PLAN="zn_w6_r2_smd=noopt"); o = H.go(); w = [x for x in o.split("\n") if x.startswith("watch")][0]; s = t0.sh(["sh", "-c", w[len("watch -n 30 '"):-1]], cwd="/", env=H.env); chk("[멈춤] Zn(H2O)6" in s and "판정     ⛔ zn_w6_r2_smd 가 안 됐다" in s, "⛔음성: 진짜 러너가 Zn 에서 멈춘 화면")


def t_differ(H):
    H.setenv(FAKE_ORCA_E=hit2_e({"h2o_b3g_smd": 3e-6})); H.go(); chk("⛔ 다르다 h2o_b3g_smd" in H.log and "✅" not in H.log and "종료 코드 3" in H.log, "⛔음성: 물 하나가 3e-6 Eh 다르면 통과가 아니다")
    H.setenv(FAKE_ORCA_E=hit2_e(), FAKE_ORCA_PLAN="zn_w6_r2_smd=noopt"); H.go(); chk("zn_w6_r2_smd 가 안 됐다" in H.log and "✅" not in H.log and "종료 코드 4" in H.log, "⛔음성: Zn 계산이 안 되면 통과가 아니다")


def t_missing(H):
    os.rename(H.apps + "/miniforge3", H.apps + "/x"); o = H.go(); chk("python 3.8 이상이 없다" in o and not H.count("sbatch.log"), "⛔음성: 쓸 python 이 없으면 멈춘다"); os.rename(H.apps + "/x", H.apps + "/miniforge3")
    os.rename(H.root + "/bin/sbatch", H.root + "/bin/x"); o = H.go(); chk("sbatch 가 없다" in o and "로그인 노드" in o, "⛔음성: 다른 기계에 붙이면 멈춘다"); os.rename(H.root + "/bin/x", H.root + "/bin/sbatch")
    os.rename(H.root + "/far/apps/openmpi-4.1.6/lib/libmpi.so.40", H.root + "/far/x"); shutil.rmtree(H.apps + "/orca-6.1.1"); shutil.rmtree(H.apps + "/openmpi-4.1.6"); o = H.go(); chk("MPI 를 못 받았다" in o and not H.count("sbatch.log"), "⛔음성: 쓸 MPI 가 없고 새로 받지도 못하면 멈춘다")


CASES = {"보통": t_normal, "큐": t_queue, "옮기기": t_ssh, "MPI": t_mpi, "지문": t_tools, "제출": t_slurm, "감시": t_watch, "다름": t_differ, "없는것": t_missing}
MUT = {
    "python": (SH, '"$PYX" -I -c', 'true "$PYX" -I -c', ["없는것"]), "sbatch 있나": (SH, "for x in sbatch squeue", "for x in squeue", ["없는것"]),
    "큐 조회": (SH, '|| stop "squeue 조회 실패', '|| echo "squeue 조회 실패', ["큐"]), "이미 큐에": (SH, "END { exit !f }' && stop", "END { exit !f }' && echo", ["큐"]),
    "지문 목록": (SH, "sha256sum -c --quiet ZN_PINS && ", "", ["지문"]), "비준": (SH, ' && "$PYX" -B tools/zn/zn_orca.py check --approved )', " )", ["지문"]),
    "받은 가지 지우기": (SH, ' && git -C "$M" update-ref -d "$FR"', "", ["보통"]), "MPI 시험": (SH, 'if mpi_ok "$c" && orca_ok "$c"', "if true", ["MPI"]),
    "micromamba 지문": (SH, '| sha256sum -c --quiet - && chmod', "> /dev/null && chmod", ["MPI"]), "sbatch 거절": (SH, '|| stop "sbatch 가 거절했다', '|| echo "sbatch 가 거절했다', ["제출"]),
    "이상한 응답": (SH, "grep -qxE '[0-9]+' || stop", "grep -qxE '[0-9]+' || echo", ["제출"]), "홈 넘기기": (SH, 'HOME="$HOME",PYX', "PYX", []),
    "잡: 지문": (SB, "cd \"$REPO\" && sha256sum -c --quiet ZN_PINS ||", 'cd "$REPO" ||', ["제출"]), "잡: 종료 코드": (SB, '; rc=$?\n', "; rc=0\n", ["다름"]),
    "잡: MPI 설정 지우기": (SB, "for v in $(compgen", "for v in $(true; false && compgen", []),
}


def run(names, patch=None):
    T = tempfile.mkdtemp(prefix="zn_ibb_")
    try:
        for i, (k, f) in enumerate(CASES.items()):
            if names and k not in names:
                continue
            H = Ibb(T, f"i{i}", patch)
            try:
                f(H)
            except Exception as x:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(x).__name__} {str(x)[:160]}")
            finally:
                H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def repin():
    s = rd(SH); s2 = re.sub(r"[0-9a-f]{64}(  (?:tools|db)/[^\s\"]+)", lambda m: fp(open(os.path.join(REPO, m[1].strip()), "rb").read()) + m[1], s)
    d = rd(os.path.relpath(DOC, REPO)); d2 = d.replace(fp(s), fp(s2)); old = re.findall(r"[0-9a-f]{64}(?=  \$F)", d2); d2 = d2.replace(old[0], fp(s2)) if len(old) == 1 else d2
    open(os.path.join(REPO, SH), "w", encoding="utf-8").write(s2); open(DOC, "w", encoding="utf-8").write(d2); print("스크립트", fp(s2)[:16], "· 문서", "맞음" if fp(s2) in d2 else "⛔")


def main():
    if "--repin" in ARGS:
        return repin()
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]; me = [sys.executable, "-B", os.path.abspath(__file__)]
    if "--mutate" in ARGS:
        red, todo = 0, {k: v for k, v in MUT.items() if v[3]}
        for k, (rel, a, b, cs) in MUT.items():
            assert rd(rel).count(a) == 1, (k, rd(rel).count(a))
        with ThreadPoolExecutor(3) as ex:
            for k, rc in zip(todo, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, todo)):
                red += rc != 0; print(("  빨강 " if rc else "  ⛔ 초록 ") + k, flush=True)
        print(f"  변이 {red}/{len(todo)} 빨강"); return 0 if red == len(todo) else 1
    if "--one-mutant" in ARGS:
        rel, a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, [(rel, a, b)]); return 1 if t0.BAD else 0
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(ARGS[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    fs, doc = line(), rd(os.path.relpath(DOC, REPO))
    chk(len(fs) == 1 and fs[0].strip().count("\n") == 0 and fs[0].count(fp(rd(SH))) == 1 and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))), "문서: 붙이는 것은 한 줄 · 지문이 맞다 (줄 → 스크립트 → 도구)")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (fs[0], rd(SH), rd(SB))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH) + rd(SB)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="zn_ibb_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x) and x != "Connection timed out"]
        chk(len(q) >= 6 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_zn_ibb_check: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
