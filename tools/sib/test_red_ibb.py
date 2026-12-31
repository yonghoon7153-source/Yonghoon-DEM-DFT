#!/usr/bin/env python3
"""test_red_ibb.py — SIB 환원 차례의 ibb 줄들 (kb/projects/sib_reduction_ibb_line_2026_12_31.md → red_ibb.sh → red_ibb.sbatch → red_ibb.py → red_orca.py) 을 문서에서 뽑아 가짜 클러스터에서 돌려 본다.

  python3 tools/sib/test_red_ibb.py [이름 …]      … --show 이름 (화면 그대로)      … --mutate [이름 …] (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/sib/test_red_ibb.py --repin        도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다 (붙인 뒤에는 쓰지 않는다)
  … --line=more   보충 세트의 줄 (kb/projects/sib_reduction_more_2026_12_31.md → red_more_ibb.sh) 을 같은 시험으로 (위의 모든 꼴에 붙일 수 있다)
  … --line=list   마지막 묶음의 줄 (list_line.py 가 채운 red_list_ibb.sh 와 그 문서) 을 같은 시험으로. 목록이 아직 없으면 list_line.py --selftest 가 지어낸 목록으로 돌린다

가짜 클러스터 (Slurm · MPI · git 서버 · 집) 는 tools/zn/test_zn2_ibb.py 의 것이고, ORCA 는 fake_red.py 다. 세트는 종마다 시작을 둘씩만 (목록은 수준마다 몇 개만) 남기고 다시 봉인한 것이다.
⛔ 못 하는 것: 진짜 Slurm 의 자리 배정 · 메모리 한도 · 속도, 진짜 ORCA 6.1.1 이 우리 낱말을 받는지는 모른다. kgy 가 정말 제 몫만 도는지는 test_red_start.py 가 본다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, "tools", "zn"), HERE]
import test_zn2_ibb as t2  # noqa: E402
import red_orca as R  # noqa: E402
import red_list as RL  # noqa: E402

t0, chk, rd, fp, A = t2.t0, t2.chk, t2.rd, t2.fp, t2.ARGS; MORE, LIST = "--line=more" in A, "--line=list" in A; AMEND = "D-2026-12-30-sib-reduction-order-amend1"
SET, CARD, KG = "db/inputs/" + ("sib_reduction_more_2026_12_31" if MORE else "sib_reduction_2026_12_30"), os.path.relpath(R.CARD, REPO), "tools/sib/red_start.sh"; RUNS, TD = ("sib_more_2026_12_31", "sib_more") if MORE else ("sib_ibb_2026_12_31", "sib_ibb")
t2.DOC, t2.SH, t2.SB, t2.PY = os.path.join(REPO, "kb/projects", "sib_reduction_more_2026_12_31.md" if MORE else "sib_reduction_ibb_line_2026_12_31.md"), "tools/sib/red_more_ibb.sh" if MORE else "tools/sib/red_ibb.sh", "tools/sib/red_ibb.sbatch", "tools/sib/red_ibb.py"
if LIST:                                                               # 목록의 이름과 문서는 채운 스크립트가 안다
    t2.SH, t2.SB = "tools/sib/red_list_ibb.sh", "tools/sib/red_list_ibb.sbatch"
    if not os.path.exists(os.path.join(REPO, t2.SH)):
        sys.exit("목록의 줄이 아직 없다 — python3 tools/sib/list_line.py --selftest 가 지어낸 목록으로 같은 시험을 돌린다")
    s_ = rd(t2.SH); SET = re.search(r"SET=(db/inputs/\S+?);", s_)[1]; RUNS, TD = re.search(r"^R=\$HOME/work/runs/(\S+)$", s_, re.M)[1], "sib_list"; t2.DOC = os.path.join(REPO, re.search(r"붙이는 줄 = (kb/projects/\S+?\.md)", s_)[1])
SH, SB, PY = t2.SH, t2.SB, t2.PY; t2.SALL = t2.SETS = [SET]
t2.FAST = [(a, """for _ in $(seq 60); do squeue -h -u "$USER" -o '%T %r' | grep -q '^PENDING Priority' || break; sleep 0.1; done; for x in $N""" if a.startswith("sleep 5;") else b) for a, b in t2.FAST]
FIN = "맡은 몫이 다 끝나 있다" if LIST else "맡은 종이 다 끝나 있다"


def few(jobs):
    """목록에서 시험에 쓸 것 — 고비를 민 것 넷과 한 점 여덟 (비용이 고르게 나뉘어 몫마다 셋이 된다)."""
    c, out = {}, []
    for j in jobs:
        c[j["lev"]] = c.get(j["lev"], 0) + 1
        if c[j["lev"]] <= {"m10": 5, "m65": 3, "fp": 2, "fm": 2}.get(j["lev"], 0):
            out.append(j)
    return out


K = {x: ([j["name"] for j in RL.split(few(json.loads(rd(SET + "/LIST.json"))["jobs"]), p)], p) for x, p in (ln.split("|") for ln in re.search(r'^T="(.*?)"$', rd(SH), re.S | re.M)[1].split("\n"))} if LIST else {f[0]: (f[1].split(), f[2]) for f in (ln.split("|") for ln in re.search(r'^T="(.*?)"$', rd(SH), re.S | re.M)[1].split("\n"))}; L = list(K); J = lambda x: f"sib_{x}"
FILES = re.findall(r"^(?:PINS=\")?[0-9a-f]{64}  ((?:tools|db)/\S+?)\"?$", rd(SH), re.M)
nat = {} if LIST else {s["name"]: len(s["atoms"]) for s in json.loads(rd(SET + "/SET.json"))["species"]}


def mini(a, b, n=2):
    """종마다 앞의 시작 n 개 (목록이면 few 의 것) 만 남기고 다시 봉인한 세트 (+ 이 줄이 쓰는 도구 · 카드)."""
    if LIST:
        d = json.load(open(os.path.join(a, "LIST.json"), encoding="utf-8")); d["jobs"] = few(d["jobs"]); os.makedirs(os.path.join(b, "inputs")); R.dump(os.path.join(b, "LIST.json"), d)
        [shutil.copy(os.path.join(a, "inputs", x + ".inp"), os.path.join(b, "inputs")) for j in d["jobs"] for x in (j["name"], j.get("first")) if x]
        open(os.path.join(b, "SHA256SUMS"), "w", encoding="ascii").write("".join(f"{R.sha(os.path.join(b, f))}  {f}\n" for f in ["LIST.json"] + sorted("inputs/" + x for x in os.listdir(os.path.join(b, "inputs")))))
    else:
        d = json.load(open(os.path.join(a, "SET.json"), encoding="utf-8")); c = {}; keep = []
        for x in d["starts"]:
            c[x["species"]] = c.get(x["species"], 0) + 1
            if c[x["species"]] <= n:
                keep.append(x)
        d["starts"] = keep; os.makedirs(os.path.join(b, "starts")); R.dump(os.path.join(b, "SET.json"), d)
        for x in keep:
            shutil.copy(os.path.join(a, "starts", x["id"] + ".xyz"), os.path.join(b, "starts"))
        R.seal(b)
    src = os.path.dirname(os.path.dirname(os.path.dirname(b)))
    for r in [f for f in FILES if f.startswith("tools/sib/")] + [CARD]:
        os.makedirs(os.path.dirname(os.path.join(src, r)), exist_ok=True); shutil.copy(os.path.join(REPO, r), os.path.join(src, r))


t2.mini = mini; X0 = {}; LV = lambda s: {"t": "t", "z": "z"}.get(s["kind"], "g")      # 시작 하나의 첫 수준 (고비 · 기준 분자 · 나머지)


class Ibb(t2.Ibb):
    def __init__(self, T, name, patch=()):
        super().__init__(T, name, patch, full=True)
        self.plan, self.elog = os.path.join(self.root, "plan.json"), os.path.join(self.root, "env.log"); self.fake()
        self.exe("home/apps/orca-6.1.1/orca", f"""#!/usr/bin/env bash
[ $# -gt 0 ] && echo 'job on CNODE02.cluster (cnode-03)' && echo "folder $HOME/x"
export FAKE_RED={self.plan} FAKE_RED_LOG={self.root}/red.log; echo "$1 btl=$OMPI_MCA_btl omp=$OMP_NUM_THREADS" >> {self.elog}; exec {sys.executable} -B {HERE}/fake_red.py "$@"
""")

    def __setattr__(self, k, v):                                       # 부모가 옛 실행 폴더를 적는다 → 이 줄의 폴더로
        super().__setattr__(k, v.replace("runs/zn2b_2026_12_24", "runs/" + RUNS) if k == "R" and isinstance(v, str) else v)

    def fake(self, **k):
        json.dump(k, open(self.plan + ".new", "w")); os.replace(self.plan + ".new", self.plan)

    def both(self, state="active", rat="ratified", card=None, more="active"):
        self.put("db/governance/decisions.json", json.dumps({"decisions": [{"id": R.DECISION, "decision_state": state, "card_sha256": card or R.sha(os.path.join(self.src, CARD)), "ratification": {"state": rat}}] + ([{"id": AMEND, "decision_state": more, "ratification": {"state": "ratified"}}] if more else [])}))

    def calls(self):
        p = os.path.join(self.root, "red.log"); return open(p).read().split() if os.path.exists(p) else []

    def job1(self, x):
        """잡 x 의 첫 계산 (프로브 다음)"""
        return K[x][0][0] if LIST else next(f"{s['id']}.{LV(s)}" for s in self.doc() if s["species"] == next(n for n in nat if n in K[x][0]))

    def ran(self, x):
        """잡 x 의 폴더에 있는 종 (목록이면 계산)"""
        d = os.path.join(self.R, x); return super().ran(x) if not LIST else {n for v in K.values() for n in v[0] if os.path.isdir(os.path.join(d, n))}

    def doc(self):
        return json.load(open(os.path.join(self.src, SET, "SET.json"), encoding="utf-8"))["starts"]

    def clone(self):
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); d = os.path.join(C, "db/raw", os.path.basename(SET))
        return [os.path.join(d, r) for r in sorted(os.listdir(d))] if os.path.isdir(d) else [], t0.sh(["git", "log", "-1", "--format=%s"], C, self.env)

    def merged(self, runs):
        """올린 폴더들 → 모으기 → 판독 (이 가짜 저장소의 도구로 — 변이도 여기까지 온다): (끝난 종, 판독 화면, 모은 폴더의 글 전부)"""
        to = os.path.join(self.root, f"m{len(os.listdir(self.root))}"); o = t0.sh([sys.executable, "-B", os.path.join(self.src, PY), "merge", to, *runs], check=False)
        if "✅ 모았다" not in o:
            return None, o, ""
        if LIST:                                                       # 값은 목록 전부가 있어야 읽는다 — 여기서는 계산마다 끝난 영수증과 원본 · 사본의 지문이 다 왔는지 본다
            raw, up = ({ln[66:]: ln[:64] for ln in open(os.path.join(to, f), encoding="utf-8").read().splitlines()} for f in ("RAW_SHA256SUMS", "SHA256SUMS")); f = lambda n: f"{n}/{n}.out"; done = lambda n: R.Z.job_state(to, n)
            got = [n for v in K.values() for n in v[0] if done(n)[0] == "done" and raw.get(f(n)) == done(n)[1]["out_sha256"] and up.get(f(n)) == R.sha(os.path.join(to, f(n)))]
            return sorted(got), "", "".join(open(os.path.join(b, f), encoding="utf-8", errors="replace").read() for b, _, q in os.walk(to) for f in q)
        r = t0.sh([sys.executable, "-B", os.path.join(self.src, "tools/sib/red_orca.py"), "read", os.path.join(self.src, SET), "--work", to, "--json", to + ".json"]); d = json.load(open(to + ".json", encoding="utf-8"))
        return sorted(k for k, v in d["남은_잡"].items() if v == 0), r, "".join(open(os.path.join(b, f), encoding="utf-8", errors="replace").read() for b, _, q in os.walk(to) for f in q)


ours = lambda: sorted(n for v in K.values() for n in v[0])


def t_normal(H):
    o = H.go(); a = H.sub(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]; exp = [next(x for x in c if x.startswith("--export="))[9:] for c in a]
    chk(o.count("\n== ") == 5 and "✅ 냈다" in o and "⛔" not in o and o.count(": 돌기 시작했다") + o.count(": 큐에 없다 (벌써 끝났거나") == len(K) and "GPU 를 안 쓴다" in o.split("\n")[0] and "지금 쓰는 칸 9 (한도 60)" in o and f"승인 {R.DECISION}" in o, "보통: 한 줄로 낸다 — 다섯 걸음 · 승인 확인 · 이 계정이 쓰는 칸을 보여 준다")
    chk([c[:4] for c in a] == [["--parsable", "-J", J(x), "--no-requeue"] for x in K] and all(c[c.index("-t") + 1] == "7-00:00:00" and not any("dependency" in y for y in c) for c in a) and all((f"PART={K[x][1]}," if LIST else f"SPECIES={':'.join(K[x][0])},") in e and f"SET={SET}," in e and "CAP=120," in e and e.endswith("RETRY=0") for x, e in zip(K, exp)), "보통: 표의 잡 넷을 한 번씩 · Zn 잡이 없으면 안 기다린다 · 종 · 세트 · 상한을 그대로 넘긴다")
    sb = rd(SB); n = int(re.search(r"--ntasks=(\d+)", sb)[1]) * int(re.search(r"--cpus-per-task=(\d+)", sb)[1]); chk(n * len(K) == 40 and all(f"#SBATCH {x}\n" in sb for x in ("-p cpu", "--qos=cpu-60", "-N 1", "--mem=40G", "-t 7-00:00:00")) and "gres" not in sb, "잡: CPU 파티션 · 넷이 칸 마흔 (DEM 몫 스물을 남긴다) · 메모리 · 시간을 적었고 GPU 는 안 달라고 한다")
    chk(H.idle(240) and all(H.end(x) for x in K) and all(H.ran(x) == set(K[x][0]) for x in K) and len([x for x in H.calls() if not x.startswith("probe.")]) == len({x for x in H.calls() if not x.startswith("probe.")}) and (LIST or len(H.calls()) == len(set(H.calls())) + 12 * (len(K) - 1)), "보통: 잡마다 맡은 종만 끝까지 돈다 · 프로브 말고는 같은 계산을 두 번 안 한다")
    np_ = {json.load(open(os.path.join(H.R, x, n, "receipt.json"), encoding="utf-8"))["np"] for x in K for n in os.listdir(os.path.join(H.R, x)) if "__" in n}; ln = open(H.elog).read().split("\n")[:-1]
    chk(np_ == {5} and all("btl=self,vader" in x and x.endswith("omp=1") for x in ln if ".inp" in x), "보통: 남의 잡으로 꽉 찬 노드에서도 랭크 다섯 · MPI 는 우리 설정 (노드의 tcp 가 아니다)")
    s = H.screen(); chk(len(w) == 1 and w[0] == H.watch and all(f"── {x} · 잡 6000" in s for x in K) and s.count("큐에 없다 (끝났거나 꺼졌다)") == len(K) and s.count("러너     끝") == len(K) and (s.count("[끝]") == sum(len({n.rsplit(".", 1)[1] for n in v[0]}) for v in K.values()) and "[대기]" not in s and "마지막 묶음" in s if LIST else all(f"[끝] {n:<10s}" in s for n in ours())) and not re.search(r"^(CPU|기계)  ", s, re.M) and s.count("판정     ") == 1 and "⚠" not in s and "na_ec " not in s, "보통: 화면이 준 watch 줄 = 문서의 줄 · 잡마다 큐와 제 종의 상태만 보여 주고 로그인 노드의 부하는 안 보여 준다")
    v = os.listdir(os.path.join(H.env["HOME"], "work", TD)); D = os.path.join(H.env["HOME"], "work", TD, v[0]); fs = {os.path.relpath(os.path.join(b, f), D) for b, _, q in os.walk(D) for f in q}
    chk(H.state() == H.before and len(v) == 1 and len(v[0]) == 12 and not any(x.startswith(("litdb", "kb", "db/raw")) for x in fs), "보통: 메인 사본의 판 · 고친 파일 · 가지 · 설정이 그대로다 · 필요한 파일만 받는다")
    n = len(a); H.put("kb/note.md", "v7\n"); H.push("moved on"); o = H.go(); chk(o.count(FIN) == len(K) and "새로 낼 잡이 없다" in o and len(H.sub()) == n and "⛔" not in o, "끝난 뒤 다시 붙이면 아무것도 안 낸다")
    o = H.go(H.load); up, msg = H.clone(); got, r, txt = H.merged(up)
    chk(o.count("✅ 올렸다") == 1 and "눌러서" in o and len(up) == 1 and re.fullmatch(r"ibb_\d{4}_\d{6}", os.path.basename(up[0])) and "raw: SIB 환원 차례 회수 — ibb" in msg and "Zn" not in msg and "올리는 잡: " + " · ".join(L) in o and not os.path.exists(H.R + "/.up"), "올리기: 넷을 새 폴더 하나로 한 번에 올린다 · 임시 폴더를 안 남긴다")
    if len(up) != 1:
        return
    chk(got == ours() and "바뀌었다" not in r, f"올리기: 다시 풀어 모아 읽으면 맡은 종이 다 끝까지 읽힌다 — 이름을 가린 출력도 읽는다 ({len(got or [])})")
    chk(not any(n.lower() in txt.lower() for n in t2.NODES) and "<host>" in txt and not any(n.lower() in o.lower() for n in t2.NODES) and H.root not in txt, "올리기: 계산 노드의 이름과 집 폴더를 가린다")
    n1 = len(up); o = H.go(H.load); chk("이미 올라가 있다" in o and len(H.clone()[0]) == n1, "올리는 줄을 또 붙이면 새로 올리지 않는다")
    got, r, _ = H.merged([up[0], up[0]]); chk(got is None and "같은 계산이 두 곳에 있다" in r, "⛔음성: 같은 계산이 두 곳에 있으면 모으지 않는다")
    D2 = os.path.join(H.env["HOME"], "work", TD, v[0], PY); col = lambda *skip: t0.sh([sys.executable, "-B", D2, "collect", "--root", H.R, "--repo", H.M, "--dest", "db/raw/" + os.path.basename(SET), "--label", "part" + skip[0], "--skip", *skip], env=H.env)
    col(*L[2:]); col(*L[:2]); two = [u for u in H.clone()[0] if os.path.basename(u).startswith("part")]; got, r, _ = H.merged(two); chk(len(two) == 2 and got == ours(), "모으기: 기계 (잡) 마다 따로 올린 것 둘을 모아도 다 읽힌다")


def t_zinc(H):
    other = lambda *n: H.flag("others", json.dumps([{"i": str(90 + i), "j": x, "T": "RUNNING", "C": 20, "l": "1:00:00", "dep": []} for i, x in enumerate(n)]))
    other("zn3_c", "zn3_d", "zn3_e", "zn3_f", "gbrlx"); o = H.go(); d = [t2.deps(c) for c in H.sub()]; one, two = "91:93", "90:92"
    chk(d == [[one if K[x][1] == "1" else two] for x in K] and o.count("이 끝난 뒤") == len(K) and "✅ 냈다" in o, "기다림: Zn 의 두 줄 가운데 제 줄의 잡만 기다린다 (남의 잡은 안 기다린다)")
    H.idle(240); shutil.rmtree(H.R); n = len(H.sub()); H.flag("others", json.dumps([{"i": str(90 + i), "j": "sib_" + x, "T": s, "C": 10, "l": "1:00:00", "dep": []} for i, (x, s) in enumerate((("e", "RUNNING"), ("f", "PENDING"), ("h", "RUNNING")))])); H.go(); q = H.sub()[n:]
    chk(["".join(t2.deps(c)) if any("dependency" in y for y in c) else "" for c in q] == ["90", "", "", "92"], "기다림: 보충 세트의 짝이 돌고 있으면 그것이 끝난 뒤에 (a ↔ e · d ↔ h) · 기다리는 중인 짝 (f) 은 안 기다린다")
    H.idle(240); shutil.rmtree(H.R); n = len(H.sub()); other("zn3_e", "zn3_g"); H.go(); d = [t2.deps(c) for c in H.sub()[n:]]
    chk(d == [["91" if K[x][1] == "1" else "90:91"] for x in K], "기다림: 어느 줄인지 모르는 Zn 잡이 있으면 넷 다 그것까지 기다린다"); H.idle(240); shutil.rmtree(H.R); H.unflag("others")
    f = H.root + "/zn.sbatch"; open(f, "w").write("#!/bin/bash\n#SBATCH -N 1\n#SBATCH --ntasks=10\n#SBATCH --cpus-per-task=2\n#SBATCH --mem=64G\n#SBATCH -t 7-00:00:00\nsleep 900\n"); z = t0.sh([H.root + "/bin/sbatch", "--parsable", "-J", "zn3_e", f"--output={H.root}/zn.log", "--export=REPO=x", f], env=H.env).strip()
    H.until(lambda: "zn3_e" in H.live(), 10); o = H.go(); late = [x for x in K if K[x][1] == "2"]; ok = H.until(lambda: H.live() == sorted([*map(J, late), "zn3_e"]), 240); s = H.screen()
    chk(ok and o.count("기다리는 중 (Dependency)") == 2 and s.count("기다리는 중 (Dependency)") == 2 and all(H.end(x) != (x in late) for x in K) and not any(H.ran(x) for x in late), "기다림: 도는 Zn 잡과 같은 줄의 둘만 기다리고 나머지 둘은 먼저 돈다")
    t0.sh([H.root + "/bin/scancel", z], env=H.env); chk(H.idle(240) and all(H.end(x) for x in K) and all(H.ran(x) == set(K[x][0]) for x in K), "기다림: Zn 잡이 끝나면 저절로 시작해 끝까지 간다")


def t_before(H):
    """보충 세트의 줄: 표에 적은 1 단계의 잡이 큐에 있으면 그것이 끝난 뒤에 · Zn 잡이 있으면 그것도."""
    other = lambda *n: H.flag("others", json.dumps([{"i": str(90 + i), "j": x, "T": "RUNNING", "C": 10, "l": "1:00:00", "dep": []} for i, x in enumerate(n)]))
    other("sib_a", "sib_b", "sib_c", "sib_d", "gbrlx"); o = H.go(); d = [t2.deps(c) for c in H.sub()]
    chk(d == [["90"], ["91"], ["92"], ["93"]] and o.count("이 끝난 뒤") == 4 and "✅ 냈다" in o, "기다림: 잡마다 표에 적은 1 단계의 잡 하나를 기다린다 (남의 잡은 안 기다린다)")
    H.idle(240); shutil.rmtree(H.R); n = len(H.sub()); other("sib_b", "zn3_g"); H.go(); d = [t2.deps(c) for c in H.sub()[n:]]; chk(d == [["91"], ["90:91"], ["91"], ["91"]], "기다림: 큐에 Zn 잡이 있으면 넷 다 그것까지 기다린다 (DEM 몫의 칸을 쓰지 않는다)"); H.idle(240); shutil.rmtree(H.R); H.unflag("others")
    f = H.root + "/s.sbatch"; open(f, "w").write("#!/bin/bash\n#SBATCH -N 1\n#SBATCH --ntasks=5\n#SBATCH --cpus-per-task=2\n#SBATCH --mem=40G\n#SBATCH -t 7-00:00:00\nsleep 900\n"); z = t0.sh([H.root + "/bin/sbatch", "--parsable", "-J", "sib_c", f"--output={H.root}/s.log", "--export=REPO=x", f], env=H.env).strip().split(";")[0]
    H.until(lambda: "sib_c" in H.live(), 10); o = H.go(); w = L[2]; ok = H.until(lambda: H.live() == sorted([J(w), "sib_c"]), 240); s = H.screen(); chk(ok and s.count("기다리는 중 (Dependency)") == 1 and all(H.end(x) != (x == w) for x in K) and not H.ran(w), "기다림: 도는 1 단계의 잡과 짝인 하나만 기다리고 나머지 셋은 먼저 돈다")
    t0.sh([H.root + "/bin/scancel", z], env=H.env); chk(H.idle(240) and all(H.end(x) for x in K) and all(H.ran(x) == set(K[x][0]) for x in K), "기다림: 앞 잡이 끝나면 저절로 시작해 끝까지 간다")
    for m in ("proposed", None):
        H.both(more=m); H.push("amend"); n = len(H.sub()); shutil.rmtree(H.R, ignore_errors=True); o = H.go(); chk("개정 1 이 승인되지 않았다" in o and len(H.sub()) == n and "보내 주세요" in o, "⛔음성: 개정 1 이 " + ("승인 전이면" if m else "원장에 없으면") + " 내지 않는다")


def t_after(H):
    """마지막 묶음의 줄: 앞선 소듐의 잡 (a – h) 이나 Zn 의 잡이 큐에 있으면 넷 다 그것이 끝난 뒤에."""
    other = lambda *n: H.flag("others", json.dumps([{"i": str(90 + i), "j": x, "T": "RUNNING", "C": 10, "l": "1:00:00", "dep": []} for i, x in enumerate(n)]))
    other("sib_a", "sib_h", "zn3_g", "gbrlx", "sib_z"); o = H.go(); d = [t2.deps(c) for c in H.sub()]; chk(d == [["90:91:92"]] * 4 and o.count("이 끝난 뒤") == 4 and "✅ 냈다" in o, "기다림: 앞선 소듐의 잡과 Zn 의 잡이 다 끝난 뒤에 시작한다 (남의 잡은 안 기다린다)")
    H.idle(240); shutil.rmtree(H.R); H.unflag("others"); f = H.root + "/s.sbatch"; open(f, "w").write("#!/bin/bash\n#SBATCH -N 1\n#SBATCH --ntasks=5\n#SBATCH --cpus-per-task=2\n#SBATCH --mem=40G\n#SBATCH -t 7-00:00:00\nsleep 900\n"); z = t0.sh([H.root + "/bin/sbatch", "--parsable", "-J", "sib_c", f"--output={H.root}/s.log", "--export=REPO=x", f], env=H.env).strip().split(";")[0]
    H.until(lambda: "sib_c" in H.live(), 10); o = H.go(); s = H.screen(); chk(s.count("기다리는 중 (Dependency)") == 4 and not any(H.ran(x) for x in K), "기다림: 앞 잡이 도는 동안에는 넷 다 시작하지 않고 화면이 까닭을 말한다")
    t0.sh([H.root + "/bin/scancel", z], env=H.env); chk(H.idle(240) and all(H.end(x) for x in K) and all(H.ran(x) == set(K[x][0]) for x in K), "기다림: 앞 잡이 끝나면 저절로 시작해 끝까지 간다")
    for m in ("proposed", None):
        H.both(more=m); H.push("amend"); n = len(H.sub()); shutil.rmtree(H.R, ignore_errors=True); o = H.go(); chk("개정 1 이 아직 승인되지 않았다" in o and "지문이나 승인이 안 맞는다" in o and len(H.sub()) == n and "보내 주세요" in o, "⛔음성: 개정 1 이 " + ("승인 전이면" if m else "원장에 없으면") + " 내지 않는다")


def t_watch(H):
    a, b = L[:2]; one, two = H.job1(a), H.job1(b); H.flag("hold", "Resources"); H.fake(**{one: {"모드": "hang"}, two: {"모드": "hang"}}); o = H.go(); s = H.screen()
    chk(o.count("기다리는 중 (Resources)") == len(K) and "✅ 냈다" in o and s.count("기다리는 중 (Resources)") == len(K) and "러너 " not in s, "기다림: 자리가 날 때까지 까닭과 함께 보여 준다")
    H.unflag("hold"); ok = H.until(lambda: {one, two} <= set(H.calls()) and H.live() == [J(a), J(b)], 240); s = H.screen()
    chk(ok and s.count("도는 중 · 0:") == 2 and s.count("칸 10") == 2 and s.count("[진행]") == 2 and f"지금     {one}" in s and "프로세스" not in s, "도는 중: 지금 하는 계산이 보인다")
    H.flag("noqueue"); s = H.screen(); chk(s.count("큐를 못 봤다") == len(K) and s.count("모름 — 큐를 봐야 안다") == 2 and "사라짐" not in s, "⛔음성: 큐를 못 보면 꺼졌다고 하지 않는다"); H.unflag("noqueue")
    n = len(H.calls()); o = H.go(); chk(o.count("또 내지 않는다") == 2 and "새로 낼 잡이 없다" in o and len(H.sub()) == len(K) and len(H.calls()) == n, "⛔음성: 도는 중에 다시 붙이면 아무것도 안 낸다")
    o = H.go(H.load); chk(o.count("아직 큐에 있다") == 2 and "PART=1" in o and "보내 주세요" not in o and not H.clone()[0], "⛔음성: 도는 잡이 있으면 올리지 않고 까닭을 말한다")
    o = H.go("PART=1 " + H.load); up = H.clone()[0]; got = H.merged(up)[0]; chk("올리는 잡: " + " · ".join(L[2:]) in o and len(up) == 1 and got == sorted(x for k in L[2:] for x in K[k][0]), "PART=1 이면 끝난 것만 먼저 올린다")
    H.flag("crash"); H.idle(); H.unflag("crash"); s = H.screen(); chk(s.count("사라짐") == 2 and s.count("큐에 없다") == len(K), "노드가 갑자기 꺼지면 화면이 '사라짐' 이라고 한다")
    H.fake(); H.flag("hold", "Priority"); H.go(); s = H.screen(); chk(s.count("끝난 계산 다음부터 이어 돈다") == 2 and "사라짐" not in s, "다시 낸 잡이 기다리는 동안에는 앞 잡의 '사라짐' 을 안 보여 준다"); H.unflag("hold")
    chk(H.idle(240) and all(H.end(x) for x in K) and H.calls().count(one) == 2 and "죽은 러너의 잠금을 치운다" in H.text(f"{a}/runner.log"), "꺼진 뒤 같은 줄을 붙이면 돌던 계산 하나만 다시 돌고 끝까지 간다")
    o = H.go(H.load); up = H.clone()[0]; got = H.merged(up[-1:])[0]; chk("✅ 올렸다" in o and len(up) == 2 and got == ours(), "먼저 올린 뒤에도 다 끝나면 한 번에 다 올린다 (나중 것이 앞의 것을 품는다)")


def t_limit(H):
    a = L[0]; one = H.job1(a); H.fake(**{one: {"모드": "hang"}}); H.go(); H.until(lambda: one in H.calls() and H.live() == [J(a)], 240); H.flag("limit", "1"); H.idle(); H.unflag("limit"); s = H.screen()
    chk(not H.end(a) and all(H.end(x) for x in L[1:]) and "신호" in H.text(f"{a}/STOPPED.txt") and "러너     멈춤" in s and "DUE TO TIME LIMIT" in s, "시간 한도: 돌던 계산을 거두고 멈춘 표시를 남긴다 · 화면이 까닭을 보여 준다")
    H.fake(); o = H.go(); chk(o.count(FIN) == len(K) - 1 and len(H.sub()) == len(K) + 1 and H.idle() and H.end(a) and H.calls().count(one) == 2, "시간 한도 뒤 같은 줄: 안 끝난 잡만 내고 그 계산 하나만 다시 돈다")


def t_stop(H):
    H.fake(**{H.job1(x): {"모드": "hang"} for x in K}); H.go(); H.until(lambda: {H.job1(x) for x in K} <= set(H.calls()), 120); o = H.go(H.halt)
    chk(o.count("를 거뒀다") == len(K) and "✅ 멈췄다" in o and not H.live() and open(H.root + "/scancel.log").read().split() == [str(600000 + len(K) - i) for i in range(len(K))] and all("신호" in H.text(f"{x}/STOPPED.txt") for x in K) and not subprocess.run(["pgrep", "-f", H.root + "/.*fake_red.py"], capture_output=True, text=True).stdout.strip(), "거두는 줄: 우리 잡만 거두고 (남의 잡은 안 건드린다) 멈춘 표시가 남고 남은 ORCA 가 없다")
    o = H.go(H.halt); chk(o.count("는 큐에 없다") == len(K) and "✅ 멈췄다" in o, "거두는 줄을 또 붙여도 괜찮다")
    H.flag("noqueue"); o = H.go(); n = len(H.sub()); chk("큐를 못 본다" in o and n == len(K) and "보내 주세요" in o, "⛔음성: 큐를 못 보면 내지 않는다"); H.unflag("noqueue")


def t_pins(H):
    for rel in FILES:
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "내지 않았다" in o and not H.sub(), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 내지 않는다"); H.put(rel, t)
    p = f"{SET}/inputs/{K[L[0]][0][0]}.inp" if LIST else f"{SET}/starts/{H.doc()[3]['id']}.xyz"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and not H.sub(), "⛔음성: 시작 구조 (목록이면 입력) 하나가 바뀌어 있어도 내지 않는다"); H.put(p, t)
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# changed\n"); H.push("script changed"); o = H.go(); chk(f"sib_{os.path.basename(SH)}: FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다"); H.put(SH, t); H.push("back")
    H.flag("before_job", 'echo "# x" >> "$1/tools/zn/zn_orca.py"\n'); H.go(); H.idle(); s = H.screen(); chk("받아 둔 파일이 바뀌었다" in s and not H.calls() and s.count("⚠") >= len(K), "⛔음성: 기다리는 사이 도구가 바뀌면 잡이 돌리지 않고 화면이 까닭을 보여 준다"); H.unflag("before_job")
    os.rename(H.origin, H.origin + ".gone"); o = H.go(); chk("== ①" not in o and "보내 주세요" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_ledger(H):
    for kw, m in (({"state": "proposed", "rat": "none"}, "카드가 승인 전이면"), ({"rat": "none"}, "승인 기록이 없으면"), ({"card": "0" * 64}, "카드가 승인한 것과 다르면")):
        H.both(**kw); H.push("ledger"); o = H.go(); chk("지문이나 승인이 안 맞는다" in o and "카드" in o.split("== ③")[1] and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 내지 않는다")
    H.both(); H.push("back"); H.flag("before_job", f"sed -i 's/{R.DECISION}/D-x/' $1/db/governance/decisions.json\n"); H.go(); H.idle(); s = H.screen(); chk("봉인이나 승인이 안 맞는다 — 돌리지 않았다" in s and not H.calls() and len(H.sub()) == len(K), "⛔음성: 잡이 시작할 때도 승인을 다시 본다")


def t_submit(H):
    H.flag("reject"); o = H.go(); chk("sbatch 가 거절했다" in o and "응답이 이상하다" not in o and "✅ 냈다" not in o and len(H.sub()) == 1, "⛔음성: Slurm 이 거절하면 다음 잡도 내지 않는다"); H.unflag("reject")
    H.flag("odd"); o = H.go(); chk("응답이 이상하다" in o and "다시 붙이지 말고" in o and "✅ 냈다" not in o and len(H.sub()) == 2, "⛔음성: 응답을 못 읽으면 다시 붙이지 말라고 한다"); H.unflag("odd")
    H.flag("hold", "PartitionTimeLimit"); o = H.go(H.line.replace("bash $F", "TL=6-00:00:00 RETRY=1 bash $F")); chk(o.count("시간 한도에 걸려 시작하지 않는다") == len(K) and all(c[c.index("-t") + 1] == "6-00:00:00" and any(y.endswith("RETRY=1") for y in c) for c in H.sub()[2:]), "시간 한도가 안 맞아 못 시작하면 알린다 · 한도는 TL 로 바꾼다")


def t_retry(H):
    a = L[0]; one = H.job1(a); H.fake(**{one: {"모드": "mpi"}}); H.go(); H.idle(240); s = H.screen(); chk("MPI" in H.text(f"{a}/STOPPED.txt") and "러너     멈춤" in s and not H.end(a) and all(H.end(x) for x in L[1:]), "⛔음성: 통신 오류면 그 잡은 멈추고 다른 잡은 끝까지 간다")
    H.fake(); n = len(H.calls()); H.go(); H.idle(); chk(len(H.calls()) == n and not H.end(a), "⛔음성: 그대로 다시 붙이면 같은 자리에서 멈추고 새로 돌리지 않는다")
    H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.idle() and H.end(a) and H.calls().count(one) == 2, "RETRY=1 이면 멈춘 계산부터 끝까지 간다")
    H.fake(**{f"probe.{v}": {"모드": "syntax"} for v in ({n.rsplit(".", 1)[1] for x in K for n in K[x][0]} if LIST else ("v",))}); shutil.rmtree(H.R); H.go(); H.idle(); s = H.screen(); chk(all("프로브 probe." in H.text(f"{x}/STOPPED.txt") for x in K) and s.count("러너     멈춤") == len(K) and not any(H.ran(x) for x in K), "⛔음성: ORCA 가 입력을 못 받으면 첫 시험에서 넷 다 멈춘다")


def t_missing(H):
    for p, frag, m in ((H.A + "/miniforge3", "python 3.8 이상이 없다", "쓸 python"), (H.A + "/orca-6.1.1", "ORCA 나 MPI 가 없다", "ORCA"), (H.A + "/openmpi-4.1.6-conda", "ORCA 나 MPI 가 없다", "MPI"), (H.root + "/bin/sinfo", "sinfo 가 없다", "Slurm 명령")):
        os.rename(p, H.root + "/away"); o = H.go(); chk(frag in o and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 이 없으면 멈춘다"); os.rename(H.root + "/away", p)
    H.exe("home/apps/openmpi-4.1.6-conda/lib/BROKEN", ""); o = H.go(); chk("빠진 라이브러리: libhwloc" in o and not H.sub(), "⛔음성: MPI 에 빠진 라이브러리가 있으면 내지 않는다"); os.remove(H.A + "/openmpi-4.1.6-conda/lib/BROKEN")
    m = open(H.A + "/openmpi-4.1.6-conda/bin/mpirun").read(); H.exe("home/apps/openmpi-4.1.6-conda/bin/mpirun", m.replace("echo rank1", "exit 1")); o = H.go(); chk("랭크 둘이 안 뜬다" in o and not H.sub(), "⛔음성: 랭크 둘이 안 뜨면 내지 않는다"); H.exe("home/apps/openmpi-4.1.6-conda/bin/mpirun", m)
    o = H.go(H.load); chk("올릴 폴더나 도구가 없다" in o, "⛔음성: 낸 적이 없으면 올리지 않는다"); o = H.go(H.halt.replace(" stop", " again")); chk("할 일은" in o, "⛔음성: 모르는 할 일은 안 한다")
    H.go(); H.idle(240); H.flag("nosinfo"); o = H.go(H.load); chk("계산 노드의 이름을 못 읽었다" in o and not H.clone()[0], "⛔음성: 노드의 이름을 못 읽으면 올리지 않는다")


def t_abort(H):
    a, b, c = L[:3]; g = lambda x: [f"{s['id']}.{LV(s)}" for n in K[x][0] for s in H.doc() if s["species"] == n]; one, two, pair = g(a)[0], g(b)[0], g(c)[:2]
    H.fake(**{one.rsplit(".", 1)[0]: {"모드": "cpscf"}, two: {"모드": "abort"}, **{x: {"모드": "abort"} for x in pair}}); H.go(); H.idle(240); s = H.screen()
    chk(H.end(a) and H.calls().count(one) == H.calls().count(one + "n") == 1, "진동의 식이 안 풀려 꺼진 구조는 수치 진동으로 바로 다시 내고, 그 잡은 끝까지 간다")
    chk(not H.end(b) and H.ran(b) == set(K[b][0]) and two in H.text(f"{b}/STOPPED.txt") and "나머지는 다 끝났다" in s and "ORCA 가 스스로 꺼져 못 낸 계산 1" in s, "ORCA 가 다른 데서 꺼진 계산 하나는 두고 나머지를 끝까지 돈다 · 화면은 '멈춤' 과 그 이름을 보여 준다")
    chk(not H.end(c) and "잇달아 둘에서 스스로 꺼졌다" in s and len(H.ran(c)) == 1, "⛔음성: 처음부터 잇달아 둘이 꺼지면 그 잡은 거기서 멈춘다")
    n = len(H.calls()); H.fake(); H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.idle(240) and all(H.end(x) for x in K) and H.calls().count(two) == 2 and one not in H.calls()[n:], "RETRY=1 이면 못 낸 것만 다시 돌아 넷 다 끝난다")


def t_lost(H):
    a, b, c = L[:3]; one, pair = K[a][0][0], K[b][0][:2]; H.fake(**{one: {"모드": "scf"}, **{x: {"모드": "abort"} for x in pair}}); H.go(); H.idle(240); s = H.screen()
    chk(H.end(a) and H.ran(a) == set(K[a][0]) and one in H.text(f"{a}/END.txt") and "못 낸 것 1" in s and "나머지를 잇는다" in H.text(f"{a}/runner.log"), "안 풀리는 계산 하나는 두고 나머지를 끝까지 돈다 · 화면이 그 이름을 보여 준다")
    chk(not H.end(b) and "잇달아 둘에서 스스로 꺼졌다" in s and H.ran(b) == set(pair) and H.end(c), "⛔음성: 잇달아 둘에서 꺼지면 그 잡은 거기서 멈추고 다른 잡은 끝까지 간다")
    n = len(H.calls()); H.fake(); H.go(H.line.replace("bash $F", "RETRY=1 bash $F")); chk(H.idle(240) and H.end(b) and H.ran(b) == set(K[b][0]) and all(H.calls()[n:].count(x) == 1 for x in pair), "RETRY=1 이면 꺼진 것부터 다시 돌아 끝난다")


CASES = {"보통": t_normal, "기다림": t_after if LIST else t_before if MORE else t_zinc, "감시": t_watch, "한도": t_limit, "거두기": t_stop, "지문": t_pins, "승인": t_ledger, "제출": t_submit, "다시": t_retry, "꺼짐": t_lost if LIST else t_abort, "없는것": t_missing}
RO = "tools/sib/red_list.py" if LIST else "tools/sib/red_orca.py"
WAIT = {"1 단계의 잡": (SH, "$1 == k || ", "", "기다림"), "개정의 승인": (SH, '$AMEND 2> /dev/null || stop', '$AMEND 2> /dev/null || echo', "기다림"), "Zn 잡도": (SH, " || $1 ~ /^zn[0-9]/", "", "기다림")} if MORE else {}
MUT = {
    "이미 큐에": (SH, 'if [ -n "$j" ]; then echo "   sib_$x: 이미', 'if false; then echo "   sib_$x: 이미', "감시"), "끝난 잡": (SH, 'elif [ -e "$R/$x/END.txt" ]', "elif false", "보통"), "큐 조회": (SH, '|| stop "squeue 조회 실패', '|| echo "squeue 조회 실패', "거두기"),
    "지문 목록": (SH, 'sha256sum -c --quiet SIB_PINS && "$PYX" -B tools', '"$PYX" -B tools', "지문"), "승인": (SH, 'check "$SET" --approved )', 'check "$SET" )', "승인"), "빠진 라이브러리": (SH, '[ -z "$x" ] || stop "빠진', '[ -z "$x" ] || echo "빠진', "없는것"), "랭크 둘": (SH, '] || stop "랭크 둘', '] || echo "랭크 둘', "없는것"),
    "거절": (SH, '|| stop "sbatch 가 거절했다', '|| echo "sbatch 가 거절했다', "제출"), "이상한 응답": (SH, "grep -qxE '[0-9]+' || stop", "grep -qxE '[0-9]+' || echo", "제출"), "Zn 을 기다림": (SH, "${d:+--dependency=afterany$d}", "", "기다림"), "Zn 의 줄": (SH, '? "^zn3_[ce]$" : "^zn3_[df]$"', '? "^x$" : "^x$"', "기다림"),
    "올릴 때 큐": (SH, '[ -z "$y" ] || [ "${PART:-0}" = 1 ] || stop', "true || stop", "감시"), "도는 잡은 빼고": (SH, "--skip $y", "--skip", "감시"), "시간 한도 알림": (SH, "*TimeLimit*|*WallDuration*)", "*Nothing*)", "제출"), "RETRY": (SB, '= 1 ] && echo --retry', "= 2 ] && echo --retry", "다시"),
    "잡의 지문": (SB, 'cd "$REPO" && sha256sum -c --quiet SIB_PINS ||', 'cd "$REPO" ||', "지문"), "잡의 승인": (SB, '|| { echo "⛔ 봉인이나 승인이', '|| true || { echo "⛔ 봉인이나 승인이', "승인"), "종 고르기": (SB, "--species ${SPECIES//:/ }", "", "보통"),
    "올린 사본": ("tools/sib/red_orca.py", "not self.same_output(n, rec)", "True", "보통"), "큐를 못 봄": (PY, "        if live is None:", "        if False:", "감시"), "기다리는 잡의 화면": (PY, 'elif word.startswith("기다리는 중"):', "elif False:", "감시"), "로그의 까닭": (PY, "for x in bad[-2:]]", "for x in []]", "한도"),
    "살아 있나": (PY, "Z.alive = lambda pid, start, r=live: bool(r)", "Z.alive = lambda pid, start, r=live: True", "감시"), "두 번 돈 계산": (PY, '                if two:\n', "                if False:\n", "보통"), "지문 목록 모으기": (PY, "if ln[66:].split(\"/\")[0] in new]", "if False]", "보통"), "커밋 글": (PY, 't.replace(x, "raw: SIB 환원 차례 회수")', "t", "보통"),
}

if LIST:
    MUT.pop("Zn 의 줄"); MUT.pop("올린 사본"); MUT.update({"종 고르기": (SB, ' --part "$PART"', "", "보통"), "앞선 소듐": (SH, "$1 ~ /^sib_[a-h]$/ || ", "", "기다림"), "Zn 잡도": (SH, " || $1 ~ /^zn[0-9]/", "", "기다림"), "화면의 목록": (RO, "lambda r, w, q: status(r, w, None, q)", 'lambda r, w, q: "x\\n러너     끝"', "보통"),
                                                       "도는 수준": (RO, "'진행' if a or k == now else", "'진행' if a else", "감시"), "개정 1": (RO, 'if len(L) != 1 or L[0].get("decision_state") != "active" or', "if False and", "기다림"), "남의 몫": (RO, "return [j for j in jobs if who[j[\"name\"]] == i]", "return jobs", "보통")})
elif MORE:
    MUT.pop("Zn 의 줄"); MUT.update(WAIT)
else:
    MUT.update({"보충의 짝": (SH, ")$(mate $x)", ")", "기다림"), "기다리는 짝까지": (SH, ' && $3 == "RUNNING" { printf', " { printf", "기다림")})


def run(names, patch=()):
    T = tempfile.mkdtemp(prefix="redibb_")
    try:
        for i, k in enumerate(names or CASES):
            H = None
            try:
                H = Ibb(T, f"i{i}", patch); CASES[k](H)
            except Exception as e:
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(e).__name__} {str(e)[:300]}")
            finally:
                H and H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def closure(names):
    """이 도구들이 저장소에서 불러오는 파일 전부 (짐작한 목록이 아니라 import 줄에서)."""
    seen, todo = set(), list(names)
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        for m in re.findall(r"^\s*(?:import|from) (\w+)", rd(f), re.M):
            todo += [os.path.join(d, m + ".py") for d in ("tools/sib", "tools/zn") if os.path.exists(os.path.join(REPO, d, m + ".py"))]
    return seen


def main():
    me = [sys.executable, "-B", os.path.abspath(__file__), *(["--line=more"] if MORE else ["--line=list"] if LIST else [])]; t0.SHOW = "--show" in A; names = [x for x in A if not x.startswith("--")]
    if "--repin" in A:
        return t2.repin()
    if "--case" in A:
        i = A.index("--case"); run([A[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, open(A[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    if "--one-mutant" in A:
        rel, a, b, c = MUT[A[A.index("--one-mutant") + 1]]; run([c], [(rel, a, b)]); return 1 if t0.BAD else 0
    if "--mutate" in A:
        todo = [k for k in MUT if not names or k in names]; bad = [k for k in todo if rd(MUT[k][0]).count(MUT[k][1]) != 1]; assert not bad, bad
        with ThreadPoolExecutor(3) as ex:
            Q = list(zip(todo, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1500), todo)))
        good = lambda r: r.returncode == 1 and "끝까지 못 갔다" not in r.stdout; red = sum(good(r) for _, r in Q)
        for k, r in Q:
            print(("  빨강 " if good(r) else "  ⛔ 확인 ") + k + ("" if good(r) else "\n" + r.stdout[-700:]))
        print(f"  변이 {red}/{len(Q)} 빨강"); return 0 if red == len(Q) else 1
    fs, doc = t2.fences(), rd(os.path.relpath(t2.DOC, REPO)); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH)); mine = [] if MORE or LIST else re.search(r'^MINE="([^"]+)"', rd(KG), re.M)[1].split(); allsp = [*mine, *(n for v in K.values() for n in v[0])]
    chk(len(fs) == 4 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 0, 0, 0] and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins), "문서: 줄마다 한 줄 · 지문이 맞다 (안 맞으면 --repin)")
    need = {f for f in closure([PY, RO]) if not os.path.basename(f).startswith(("test_", "fake_"))} | {SB, SET + "/SHA256SUMS", "tools/sdcp/orca_mpi_env.sh"}; chk(need <= {r for _, r in pins}, f"지문 목록에 불러오는 도구가 다 있다 {sorted(need - {r for _, r in pins})}")
    if LIST:
        J_ = json.loads(rd(SET + "/LIST.json"))["jobs"]; P_ = {x: RL.split(J_, v[1]) for x, v in K.items()}; row = {x: re.search(rf"^\| ibb sib_{x} \| {v[1]} \| (.*?) \| ", doc, re.M) for x, v in K.items()}
        chk(sorted(j["name"] for v in P_.values() for j in v) == sorted(j["name"] for j in J_) and min(len(v[0]) for v in K.values()) > 1 and all(row.values()) and all(sum(map(int, re.findall(r" (\d+)(?= ·|$)", row[x][1]))) == len(P_[x]) for x in K) and f"계산 {len(J_)} 개" in doc, f"목록 {len(J_)} 을 잡 넷이 겹치지 않게 나눠 맡는다 · 문서의 표가 그 몫과 같다")
    else:
        chk(sorted(allsp) == sorted(nat) and len(set(allsp)) == len(allsp), f"종 {len(nat)} 을 kgy 와 잡 넷이 겹치지 않게 하나씩 맡는다")
    chk(LIST or (MORE or f"| kgy | {' · '.join(mine)} |" in doc) and all(f"| ibb sib_{x} | {' · '.join(v[0])} |" in doc for x, v in K.items()) and ([v[1] for v in K.values()] == list("abcd") if MORE else {v[1] for v in K.values()} == {"1", "2"} and sum(v[1] == "1" for v in K.values()) == 2), "문서의 표가 두 스크립트의 표와 같다 · Zn 의 줄 하나 (칸 스물) 에 잡 둘씩")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH), rd(SB))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH) + rd(SB)), "문법 · 주소 · push · pkill 없음")
    if names:
        run(names)
    else:
        with tempfile.TemporaryDirectory(prefix="redibb_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(L and list(CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=1500).stdout, f
            for o, f in ex.map(one, CASES):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}; t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = [x for r in re.findall(r"^\| (`.*?) \|", doc, re.M) for x in re.findall(r"`([^`]+)`", r)]; lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_red_ibb: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
