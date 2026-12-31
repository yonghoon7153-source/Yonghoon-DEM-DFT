#!/usr/bin/env python3
"""test_zn3_ibb.py — Zn 묶음의 ibb 줄들 (kb/projects/zn_step3_ibb_line_2026_12_29.md → zn3_ibb.sh → zn3_ibb.sbatch → zn3_ibb.py → 단계마다의 도구) 을 문서에서 뽑아 가짜 클러스터에서 돌려 본다.

  python3 tools/zn/test_zn3_ibb.py [이름 …]       python3 … --show 이름 (화면 그대로)       python3 … --mutate (검사를 하나씩 꺼 보고 빨강이 되는지)
  python3 tools/zn/test_zn3_ibb.py --repin         도구나 세트를 고친 뒤: 스크립트의 지문 목록과 문서의 지문을 다시 적는다 (붙인 뒤에는 쓰지 않는다)

가짜 클러스터 (Slurm · ORCA · MPI · git 서버 · 집) 와 시험의 대부분은 test_zn2_ibb.py 의 것이다. 여기서 다른 것: 세트 · 종 · 도구 · 비준 (개정 5 · 개정 7) · 판독기 · 메모리.
시험은 거의 다 처음 낸 두 잡 (셀룰로스) 만 남긴 스크립트로 한다. 그 뒤에 표에 더한 줄은 몇이든 '더하기' · '한번에' 가 같은 규칙으로 보고, 개정 7 의 네 종은 '비준7' 도 본다.
세트는 맡은 종의 시작을 묶음마다 둘씩만 남기고 다시 봉인한 것이다 (다른 종은 이름만 있다).
⛔ 못 하는 것: 진짜 Slurm 의 자리 배정 · 메모리 한도 · 속도는 모른다. kgy 에서 도는 같은 묶음과 겹치는지도 못 본다.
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
sys.path.insert(0, HERE)
import test_zn2_ibb as t2  # noqa: E402
import zn_again as za  # noqa: E402
import zn_bind as zb  # noqa: E402

t0, chk, rd, fp = t2.t0, t2.chk, t2.rd, t2.fp
t2.FAST = [(x, """for _ in $(seq 60); do squeue -h -u "$USER" -o '%T %r' | grep -q '^PENDING Priority' || break; sleep 0.1; done; for x in $N""" if x.startswith("sleep 5;") else y) for x, y in t2.FAST]   # 가짜 잡이 뜨는 대로 본다 — 시간을 박으면 컴퓨터가 바쁘거나 빠를 때 헛되이 빨개진다
t2.DOC, t2.SH, t2.SB, t2.PY = os.path.join(REPO, "kb/projects/zn_step3_ibb_line_2026_12_29.md"), "tools/zn/zn3_ibb.sh", "tools/zn/zn3_ibb.sbatch", "tools/zn/zn3_ibb.py"
SH, SB, PY, SL = t2.SH, t2.SB, t2.PY, t2.SL
t2.KALL = KALL = t2.table(rd(SH)); t2.KIN = KIN = dict(list(KALL.items())[:2])                  # 그 뒤에 더한 줄까지 · 처음 낸 두 잡
t2.SALL = SALL = sorted({v[0] for v in KALL.values()}); t2.SETS = SETS = sorted({v[0] for v in KIN.values()}); t2.OUR = OUR = lambda x: f"zn3_{x}"
TOOL = {ln.split("|")[0]: ln.split("|")[4] for ln in re.search(r'^T="(.*?)"$', rd(SH), re.S | re.M)[1].split("\n")}
BY = {v[0]: TOOL[x] for x, v in KALL.items()}                          # 세트 → 그 단계의 도구
of = lambda s: [x["name"] for x in json.loads(rd(s + "/FUNNEL.json"))["species"]]       # 봉인한 세트에 적힌 종
zb.adopt(zb.of(SETS[0]))


def mini(a, b, n=2):
    """봉인한 세트 → 묶음마다 앞의 시작 n 개만 남기고 다시 봉인한 것."""
    d = json.load(open(os.path.join(a, "FUNNEL.json"), encoding="utf-8")); os.makedirs(os.path.join(b, "starts"))
    ours = {x for v in KALL.values() for x in v[1]}                    # 다른 종은 돌지 않으니 그대로 둔다
    for s in d["species"]:
        if s["name"] in ours:
            s["tags"] = [t for k in "ABR" for t in [t for t in s["tags"] if t["batch"] == k and not t["same_as"]][:n]]
        for t in [t for t in s["tags"] if not t["same_as"]]:
            shutil.copy(os.path.join(a, "starts", f"{s['name']}__{t['tag']}.xyz"), os.path.join(b, "starts"))
    t2.zf.dump(os.path.join(b, "FUNNEL.json"), d)
    with open(os.path.join(b, "SHA256SUMS"), "w", encoding="ascii", newline="\n") as f:
        f.writelines(f"{t0.z.sha(os.path.join(b, r))}  {r}\n" for r in t2.zf.files(b))
    subprocess.run([sys.executable, "-B", os.path.join(HERE, BY[os.path.relpath(a, REPO)] + ".py"), "check", b], check=True, stdout=subprocess.DEVNULL)      # 도구끼리 서로의 규칙을 고쳐 쓰므로 따로 부른 프로세스에서 본다


t2.mini = mini
READ = """import json, sys; sys.path.insert(0, sys.argv[1]); import zn_rank as R; R.adopt(R.of(sys.argv[2])); json.dump({"종": R.P.F.read(sys.argv[2], [sys.argv[3]])[0]}, open(sys.argv[4], "w"), default=str)"""      # 바인더 순서의 판독은 앞 단계의 판독 파일들이 있어야 하므로 여기서는 종마다의 답까지만 읽는다


class Ibb(t2.Ibb):
    def __setattr__(self, k, v):                                       # 부모가 옛 실행 폴더를 적는다 → 이 줄의 폴더로
        super().__setattr__(k, v.replace("runs/zn2b_2026_12_24", "runs/zn3_ibb_2026_12_29") if k == "R" and isinstance(v, str) else v)

    def both(self, state="active", rat="ratified", species=None, amend1="ratified", seven=()):
        """지어낸 원장 — 카드 · 개정 1 · 개정 5 · 개정 7 (seven = 개정 7 에서 바꿔 볼 칸 · None 이면 그 항목이 없다) · 사슬 4 를 잇는 개정 9 · 10."""
        self.put("db/governance/decisions.json", json.dumps({"decisions": [
            {"id": t0.z.DECISION, "decision_state": "active", "card_sha256": t0.z.sha(os.path.join(self.src, t0.CARD)), "ratification": {"state": "ratified"}},
            {"id": "D-2026-12-24-zn-binder-cluster-amend1", "decision_state": "active", "ratification": {"state": amend1}, "machine": {"rule": t2.zf.RULE}},
            {"id": zb.EARLY, "decision_state": state, "ratification": {"state": rat}, "machine": {"set": SETS[0], "species": species or zb.of(SETS[0])}},
            *([] if seven is None else [{"id": za.AMEND, "decision_state": "active", "ratification": {"state": "ratified"}, "machine": za.rule(), **dict(seven)}]), *[{"id": i, "decision_state": "active", "ratification": {"state": "ratified"}} for i in za.FOUR_NEED[1:]]]}))

    def uploaded(self):
        C = os.path.join(self.root, f"clone{len(os.listdir(self.root))}"); t0.sh(["git", "clone", "-q", "-b", t0.BR, "file://" + self.origin, C], env=self.env); out = []
        for s in SALL:                                                 # 세트마다 제 폴더로 올라갔는지 · 그 단계의 판독기가 읽는지
            d = os.path.join(C, "db/raw", os.path.basename(s))
            for r in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                to = os.path.join(C, "un_" + r); t0.sh([sys.executable, "-B", os.path.join(HERE, "zn_collect.py"), "--unpack", os.path.join(d, r), "--to", to])
                t0.sh([sys.executable, "-B", *(["-c", READ, HERE, os.path.join(self.src, s), to, to + ".json"] if BY[s] == "zn_rank" else [os.path.join(HERE, BY[s] + ".py"), "read", os.path.join(self.src, s), "--work", to, "--json", to + ".json"])])
                txt = "".join(open(os.path.join(b, f), encoding="utf-8", errors="replace").read() for b, _, q in os.walk(to) for f in q); J = json.load(open(to + ".json", encoding="utf-8"))
                out.append((r, sorted(x["종"] for x in J.get("종") or J["species"] if not x["남은_잡"] and x.get("답")), txt))
        return sorted(out, key=lambda x: x[0])


t2.Ibb = Ibb


def t_normal(H):
    o = H.go(); a = H.sub(); w = [x for x in o.split("\n") if x.startswith("watch -n 30 '")]
    chk(o.count("\n== ") == 5 and "✅ 냈다" in o and "⛔" not in o and o.count(": 돌기 시작했다") == 2 and "GPU 를 안 쓴다" in o.split("\n")[0] and "지금 쓰는 칸 9 (한도 60)" in o and "비준" in o and zb.EARLY in o, "보통: 한 줄로 낸다 — 다섯 걸음 · 비준 (개정 5) 확인 · 이 계정이 쓰는 칸을 보여 준다")
    exp = [next(x for x in c if x.startswith("--export="))[9:] for c in a]
    chk(len(a) == len(KIN) and [c[:4] for c in a] == [["--parsable", "-J", OUR(x), "--no-requeue"] for x in KIN] and all(c[c.index("-t") + 1] == "7-00:00:00" and not any("dependency" in y for y in c) for c in a)
        and all(f"SPECIES={':'.join(KIN[x][1])}," in e and f"SET={KIN[x][0]}," in e and f"TOOL={TOOL[x]}," in e and e.endswith("RETRY=0") for x, e in zip(KIN, exp)), "보통: 표의 잡을 한 번씩 · 7 일 · 서로 기다리지 않는다 · 종 · 세트 · 도구를 그대로 넘긴다")
    sb = rd(SB); chk(all(f"#SBATCH {x}\n" in sb for x in ("-p cpu", "--qos=cpu-60", "-N 1", "--ntasks=10", "--cpus-per-task=2", "--mem=64G", "-t 7-00:00:00")) and "gres" not in sb, "잡: CPU 파티션 · 작업 열 × 칸 둘 · 메모리 · 시간을 적었고 GPU 는 안 달라고 한다")
    chk(H.idle() and all(H.end(x) for x in KIN) and all(H.ran(x) == set(KIN[x][1]) for x in KIN) and len(H.calls()) == len(set(H.calls())), "보통: 잡마다 맡은 종만 끝까지 돈다 (kgy 몫의 일곱 종은 안 돈다) · 같은 계산을 두 번 안 한다")
    c = H.calls(); chk({x.rsplit("_", 1)[1] for x in c if x.startswith("cell_w5__")} >= {"sp", "opt", "fq", "rz", "hy"} and {x.rsplit("_", 1)[1] for x in c if x.startswith("cell__")} >= {"sp", "opt", "fq", "hy"}, "보통: 단일점 · 이완 · 진동 · 확인 계산 (Zn 반지름 · 혼성) 까지 돈다")
    np_ = {json.load(open(os.path.join(H.R, x, n, "receipt.json"), encoding="utf-8"))["np"] for x in KIN for n in os.listdir(os.path.join(H.R, x)) if os.path.exists(os.path.join(H.R, x, n, "receipt.json"))}
    chk(np_ == {10} and all("self,vader" in ln and "OMP=1" in ln for ln in open(H.env["FAKE_ORCA_LOG"])), "보통: 남의 잡으로 꽉 찬 노드에서도 랭크 열 · MPI 는 우리 설정 (노드의 tcp 가 아니다)")
    s = H.screen(); chk(len(w) == 1 and w[0] == H.watch and all(f"── {x} · 잡 6000" in s for x in KIN) and s.count("큐에 없다 (끝났거나 꺼졌다)") == len(KIN) and s.count("러너     끝") == len(KIN) and all(f"[끝] {n}" in s for v in KIN.values() for n in v[1])
                          and not re.search(r"^(CPU|기계)  ", s, re.M) and s.count("판정     ") == 1 and "⚠" not in s, "보통: 화면이 준 watch 줄 = 문서의 줄 · 잡마다 큐와 종의 상태를 보여 주고 로그인 노드의 부하는 안 보여 준다")
    v = os.listdir(os.path.join(H.env["HOME"], "work/zn_ibb")); D = os.path.join(H.env["HOME"], "work/zn_ibb", v[0]); fs = {os.path.relpath(os.path.join(b, f), D) for b, _, q in os.walk(D) for f in q}; pk = len([x for x in os.listdir(H.M + "/.git/objects/pack") if x.endswith(".pack")])
    chk(H.state() == H.before and pk <= 6 and len(v) == 1 and len(v[0]) == 12 and SL in fs and not any(x.startswith(("litdb", "kb", "db/raw")) for x in fs), f"보통: 메인 사본의 판 · 고친 파일 · 가지 · 설정이 그대로다 · 필요한 파일만 한 번에 받는다 (꾸러미 {pk})")
    n = len(a); H.put("kb/note.md", "v7\n"); H.push("moved on"); o = H.go(); chk(o.count("맡은 종이 다 끝나 있다") == len(KIN) and "새로 낼 잡이 없다" in o and len(H.sub()) == n and "⛔" not in o, "끝난 뒤 다시 붙이면 아무것도 안 낸다")


def t_upload(H):
    H.go(); H.idle(); o = H.go(H.load); up = H.uploaded(); NODES = t2.NODES
    chk(o.count("✅ 올렸다") == len(KIN) and "눌러서" in o and [re.sub(r"_\d{4}_\d{6}$", "", r) for r, _, _ in up] == ["ibb" + x for x in KIN] and [d for _, d, _ in up] == [sorted(KIN[x][1]) for x in KIN], "올리기: 잡마다 새 폴더로 올리고 3 단계의 판독기가 맡은 종을 끝까지 읽는다")
    chk(not any(n.lower() in t.lower() for _, _, t in up for n in NODES) and all("<host>" in t for _, _, t in up) and not any(n.lower() in o.lower() for n in NODES) and not any(H.root in t for _, _, t in up), "올리기: 계산 노드의 이름과 집 폴더를 가린다")
    o = H.go(H.load); chk(o.count("이미 올라가 있다") == len(KIN) and len(H.uploaded()) == len(up) and H.state().split("\n")[0] == H.before.split("\n")[0], "올리는 줄을 또 붙이면 새로 올리지 않는다")
    H.flag("nosinfo"); shutil.rmtree(H.R + "/" + list(KIN)[0]); o = H.go(H.load); chk("결과 폴더가 없다" in o and "sinfo" in o and "못 올렸다" in o, "⛔음성: 노드의 이름을 못 읽으면 올리지 않는다")


def t_pins(H):
    for rel in ("tools/zn/zn_bind.py", *(["tools/zn/zn_again.py"] if "zn_again" in TOOL.values() else []), "tools/zn/zn_strip.py", "tools/zn/zn_orca.py", PY, SL, SB, "tools/zn/zn2_ibb.py", "tools/zn/zn_collect.py", "tools/sdcp/orca_mpi_env.sh", SETS[0] + "/SHA256SUMS"):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.put(rel, t + "\n"); H.push("touch"); o = H.go(); chk(f"{rel}: FAILED" in o and "내지 않았다" in o and not H.sub(), f"⛔음성: {'/'.join(rel.split('/')[-2:])} 가 바뀌어 있으면 내지 않는다"); H.put(rel, t)
    x = sorted(os.listdir(os.path.join(H.src, SETS[0], "starts")))[3]; p = f"{SETS[0]}/starts/{x}"; t = open(os.path.join(H.src, p)).read(); H.put(p, t.replace("0", "1", 1)); H.push("start changed"); o = H.go(); chk("봉인된 파일이 바뀌었다" in o and not H.sub(), "⛔음성: 시작 구조 하나가 바뀌어 있어도 내지 않는다"); H.put(p, t)
    t = open(os.path.join(H.src, SH), encoding="utf-8").read(); H.put(SH, t + "# changed\n"); H.push("script changed"); o = H.go(); chk("zn3_ibb.sh: FAILED" in o and "== ①" not in o and "보내 주세요" in o, "⛔음성: 스크립트가 줄의 지문과 다르면 부르지 않는다"); H.put(SH, t); H.push("back")
    H.flag("before_job", 'echo "# x" >> "$1/tools/zn/zn_orca.py"\n'); H.go(); H.idle(); s = H.screen(); chk("받아 둔 파일이 바뀌었다" in s and not H.calls() and s.count("⚠") >= 2, "⛔음성: 기다리는 사이 도구가 바뀌면 잡이 돌리지 않고 화면이 까닭을 보여 준다"); H.unflag("before_job")
    os.rename(H.origin, H.origin + ".gone"); o = H.go(); chk("== ①" not in o and "보내 주세요" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_ledger(H):
    for kw, m in (({"state": "proposed", "rat": "none"}, "개정 5 가 비준돼 있지 않으면"), ({"rat": "none"}, "개정 5 에 비준 기록이 없으면"), ({"species": ["cell"]}, "개정 5 의 종이 다르면"), ({"amend1": "none"}, "개정 1 에 비준 기록이 없으면")):
        H.both(**kw); H.push("ledger"); o = H.go(); chk("비준" in o and "지문이나 비준이 안 맞는다" in o and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 내지 않는다")
    H.both(); H.push("back"); led = "$1/db/governance/decisions.json"; H.flag("before_job", f"sed -i 's/amend5/amend9/' {led}\n"); H.go(); H.idle(); s = H.screen(); chk("봉인이나 비준이 안 맞는다 — 돌리지 않았다" in s and not H.calls() and len(H.sub()) == 2, "⛔음성: 잡이 시작할 때도 비준을 다시 본다"); H.unflag("before_job")


def t_missing(H):
    for p, frag, m in ((H.A + "/miniforge3", "python 3.8 이상이 없다", "쓸 python"), (H.A + "/orca-6.1.1", "ORCA 나 MPI 가 없다", "ORCA"), (H.A + "/openmpi-4.1.6-conda", "ORCA 나 MPI 가 없다", "MPI"), (H.root + "/bin/sinfo", "sinfo 가 없다", "Slurm 명령")):
        os.rename(p, H.root + "/away"); o = H.go(); chk(frag in o and not H.sub() and "보내 주세요" in o, f"⛔음성: {m} 이 없으면 멈춘다"); os.rename(H.root + "/away", p)
    o = H.go(H.load); chk("올릴 폴더나 도구가 없다" in o, "⛔음성: 낸 적이 없으면 올리지 않는다"); o = H.go("bash $HOME/work/zn3_ibb.sh again"); chk("할 일은" in o, "⛔음성: 모르는 할 일은 안 한다")


def in_turn(o, xs):
    """제출 뒤의 화면 — 잡마다 형편 (끝났다 · 돈다 · 앞 잡을 기다린다) 이 한 줄씩 있나. 누가 누구를 기다리는지는 낼 때의 앞 잡 번호로, 한 번에 둘만 도는지는 가짜 Slurm 의 시작 · 끝 기록으로 본다 (화면은 잡마다 따로 물어서, 가짜 잡이 빠르면 묻는 사이에 바뀐다)."""
    return all(re.search(rf"{OUR(x)}: (큐에 없다|돌기 시작했다|기다리는 중 \(\w*\))", o) for x in xs)


def t_four(H):
    """표의 줄을 다 낸 적이 없어도 새 줄 하나로 다 돈다."""
    L = list(KALL); o = H.go(); s = H.sub(); j = {x: str(600001 + i) for i, x in enumerate(L)}; want = [[j[y] for y in L[:i] if KALL[y][2] == KALL[x][2]] for i, x in enumerate(L)]
    chk([x[2] for x in s] == [OUR(x) for x in L] and [t2.deps(x) for x in s] == [[":".join(w)] if w else [] for w in want] and in_turn(o, L) and "⛔" not in o, "한 번에: 표의 잡을 다 내고 줄마다 앞 잡만 기다리게 한다")
    ok = H.idle(150 + 40 * len(L)); e = open(H.root + "/order.log").read().split("\n"); chk(ok and all(H.end(x) and H.ran(x) == set(KALL[x][1]) for x in L) and all(e.index(f"start {OUR(x)}") > e.index(f"end {OUR(y)}") for x in L for y in L[:L.index(x)] if KALL[y][2] == KALL[x][2]) and len(H.calls()) == len(set(H.calls())), "한 번에: 한 번에 둘씩 끝까지 돈다 · 같은 계산을 두 번 안 한다")


def t_more(H):
    """지금 ibb 의 형편 — b 는 끝났고 a 가 도는 동안, 표에 줄을 더한 새 줄을 붙인다. 더한 줄이 몇이든: 앞 잡이 끝난 쪽은 바로 돌고, a 가 도는 쪽은 a 부터 차례로 기다린다."""
    a, b = KIN; more = [x for x in KALL if x not in KIN]; one = KIN[a][1][0]; lane = lambda x: KALL[x][2]; free, busy = [x for x in more if lane(x) == lane(b)], [x for x in more if lane(x) == lane(a)]
    rows = lambda s: [re.sub(r"^── (\w+) · 잡 \d+ · ", r"\1 ", x) for x in s.split("\n") if x.startswith("── ")]; long = 150 + 40 * len(more)
    want = lambda new, q, n: [[d] if d else [] for i, x in enumerate(new) for d in [":".join(str(k) for y, k in [*q, *zip(new[:i], range(n, n + i))] if lane(y) == lane(x))]]      # 새 잡마다 기다릴 번호 (큐에 있는 것 + 먼저 낸 것 가운데 같은 줄)
    ups = lambda xs: [("ibb" + x, sorted(KALL[x][1])) for x in KALL if x in xs]; got = lambda up: [(re.sub(r"_\d{4}_\d{6}$", "", r), sorted(g)) for r, g, _ in up]
    H.setenv(FAKE_ORCA_PLAN=f"{one}__A1_opt=hang"); H.go(); ok = H.until(lambda: H.end(b) and OUR(b) not in H.live() and f"{one}__A1_opt" in H.calls(), 120)
    H.line = H.script(True); H.push("rows added"); o = H.go(); s = H.sub(); exp = [next(y for y in z if y.startswith("--export="))[9:] for z in s]
    chk(ok and [x[2] for x in s] == [OUR(x) for x in KALL] and o.count("맡은 종이 다 끝나 있다") == 1 and o.count("또 내지 않는다") == 1 and "✅ 냈다" in o and "⛔" not in o and zb.EARLY in o and (za.AMEND in o or "zn_again" not in TOOL.values())
        and all(f"SPECIES={':'.join(KALL[x][1])}," in y and f"SET={KALL[x][0]}," in y and f"TOOL={TOOL[x]}," in y for x, y in zip(KALL, exp)), "줄을 더한 뒤: 끝난 잡과 도는 잡은 건너뛰고 더한 것만 낸다 · 종 · 세트 · 도구를 그대로 넘긴다 · 세트마다의 비준을 본다")
    chk([t2.deps(x) for x in s[2:]] == want(more, [(a, 600001)], 600003) and in_turn(o, more) and all(f"{OUR(x)}: 기다리는 중 (Dependency)" in o for x in busy), "줄을 더한 뒤: 빈 줄의 첫 잡은 바로 돌고, 나머지는 제 줄의 앞 잡을 기다린다 (한 번에 둘을 넘지 않는다)")
    ok = H.until(lambda: all(H.end(x) for x in free) and OUR(free[-1]) not in H.live(), long); s = H.screen(); q = dict(x.split(" ", 1) for x in rows(s))
    chk(ok and list(q) == list(KALL) and "도는 중" in q[a] and all("큐에 없다" in q[x] for x in (b, *free)) and all("기다리는 중 (Dependency)" in q[x] and H.ran(x) == set() for x in busy) and all(H.ran(x) == set(KALL[x][1]) and all(f"[끝] {n}" in s for n in KALL[x][1]) for x in free) and "⚠" not in s,
        "줄을 더한 뒤: 같은 watch 줄이 표의 잡을 다 보여 준다 · 빈 줄의 잡이 차례로 끝난다")
    o = H.go(H.load); up = H.uploaded(); chk(o.count("✅ 올렸다") == 1 + len(free) and o.count("아직 큐에 있다") == 1 + len(busy) and got(up) == ups([b, *free]), "올리는 줄: 끝난 것만 제 세트의 폴더로 올리고 도는 것은 건너뛴다")
    o = H.go(H.halt); chk(o.count("를 거뒀다") == 1 + len(busy) and open(H.root + "/scancel.log").read().split() == [str(600003 + more.index(x)) for x in reversed(busy)] + ["600001"] and not H.live() and all(H.ran(x) == set() for x in busy), "거두는 줄: 더한 잡까지 뒤엣것부터 거둔다")
    n = 2 + len(more); H.setenv(FAKE_ORCA_PLAN=""); H.go(); s = H.sub(); chk([x[2] for x in s[n:]] == [OUR(x) for x in (a, *busy)] and [t2.deps(x) for x in s[n:]] == want([a, *busy], [], 600001 + n) and H.idle(long) and all(H.end(x) for x in KALL) and H.calls().count(f"{one}__A1_opt") == 2 and len(H.calls()) == len(set(H.calls())) + 1,
        "다시 붙이면 남은 잡만 차례로 이어 돈다 · 끊긴 계산 하나만 다시 한다")
    o = H.go(H.load); up = H.uploaded(); chk(o.count("✅ 올렸다") == 1 + len(busy) and o.count("이미 올라가 있다") == 1 + len(free) and got(up) == ups(KALL) and not any(n.lower() in t.lower() for _, _, t in up for n in t2.NODES), "올리는 줄: 표의 잡이 다 올라가고 단계마다의 판독기가 읽는다")


def t_seven(H):
    n = len(H.sub())
    for kw, m in ((None, "개정 7 이 원장에 없으면"), ({"decision_state": "proposed"}, "개정 7 이 비준 전이면"), ({"ratification": {"state": "none"}}, "개정 7 에 비준 기록이 없으면"), ({"machine": {**za.rule(), "seed_max": 5}}, "비준한 규칙이 도구와 다르면")):
        H.both(seven=kw); H.push("ledger"); o = H.go(); chk("지문이나 비준이 안 맞는다" in o and "비준" in o.split("== ③")[1] and len(H.sub()) == n and "보내 주세요" in o, f"⛔음성: {m} 하나도 내지 않는다")
    H.both(); H.push("back"); c = next(x for x in KALL if TOOL[x] == "zn_again"); led = "$1/db/governance/decisions.json"; H.flag("before_job", f"sed -i 's/{za.AMEND}/D-x/' {led}\n"); H.go(); H.idle(); s = H.screen()
    chk(not H.ran(c) and "봉인이나 비준이 안 맞는다 — 돌리지 않았다" in s, "⛔음성: 잡이 시작할 때도 개정 7 의 비준을 다시 본다")


t2.LANE = [(SH, "b|" + SETS[0] + "|cell|2|", "b|" + SETS[0] + "|cell|1|")]
def t_sodium(H):
    """큐에 소듐의 잡 (tools/sib/red_ibb.sh · red_more_ibb.sh) 이 있으면 같은 줄의 것이 끝난 뒤에 — 다른 줄의 것 · 이름이 비슷한 것은 기다리지 않고, 모르는 이름의 소듐 잡은 다 기다린다."""
    a, b = list(KIN); L = {r.split("|")[0]: r.split("|")[3] for r in re.search(r'^T="(.*?)"$', rd(SH), re.S | re.M)[1].split("\n")}
    H.flag("others", json.dumps([{"i": str(90 + i), "j": n, "T": s, "C": 10, "l": "1:00:00", "dep": []} for i, (n, s) in enumerate((("sib_a", "RUNNING"), ("sib_b", "PENDING"), ("sib_c", "RUNNING"), ("sib_d", "PENDING"), ("sib_e", "PENDING"), ("sib_f", "RUNNING"), ("sib_g", "RUNNING"), ("sib_h", "PENDING"), ("sib_i", "RUNNING"), ("sib_l", "PENDING"), ("sib_z", "RUNNING"), ("xsib_a", "RUNNING")))]))
    o = H.go(); want = {"1": ["90:91:94:95:98:100"], "2": ["92:93:96:97:99:100"]}
    chk([t2.deps(c) for c in H.sub()] == [want[L[x]] for x in (a, b)] and "앞 잡 90:91:94:95:98:100 이 끝난 뒤" in o, "소듐의 잡이 큐에 있으면 같은 줄의 것과 모르는 이름의 것이 끝난 뒤에 시작한다")
    H.unflag("others")


t2.CASES = {"보통": (t_normal,), "소듐": (t_sodium,), "올리기": (t_upload,), "감시": (t2.t_watch,), "한도": (t2.t_limit,), "거두기": (t2.t_stop,), "차례": (t2.t_lane, t2.LANE), "큐": (t2.t_queue,), "지문": (t_pins,), "비준": (t_ledger,), "제출": (t2.t_submit,), "다시": (t2.t_retry,), "없는것": (t_missing,), **({"더하기": (t_more,), "한번에": (t_four, (), True)} if len(KALL) > 2 else {}), **({"비준7": (t_seven, (), True)} if "zn_again" in TOOL.values() else {})}
KEEP = ("이미 큐에", "끝난 잡", "큐 조회", "지문 목록", "빠진 라이브러리", "랭크 둘", "거절", "이상한 응답", "같은 줄", "거두는 차례", "올릴 때 큐", "시간 한도 알림", "RETRY", "잡의 지문", "노드 이름 가리기", "노드 이름 못 읽음", "기다리는 잡의 화면", "로그의 까닭")
f3 = lambda x: x.replace("zn2b_", "zn3_")
t2.MUT = {k: ({"tools/zn/zn2_ibb.sh": SH, "tools/zn/zn2_ibb.sbatch": SB, "tools/zn/zn2_ibb.py": PY}[v[0]], f3(v[1]), f3(v[2]), v[3]) for k, v in t2.MUT.items() if k in KEEP and k not in ("빠진 라이브러리", "랭크 둘")}
t2.MUT["지문 목록"] = (SH, "ZN_PINS && for x in", "ZN_PINS; for x in", ["지문"])
t2.MUT.update({"비준": (SH, '--approved || exit 1; done )', '--approved || true; done )', ["비준"]), "세트마다의 도구": (SH, 'tools/zn/$(col $x 5).py', "tools/zn/zn_funnel.py", ["보통"]), "잡의 비준": (SB, '|| { echo "⛔ 봉인이나 비준이', '|| true || { echo "⛔ 봉인이나 비준이', ["비준"]),
               "종 고르기": (SB, "--species ${SPECIES//:/ }", "", ["보통"]), "큐를 못 봄": (PY, "        if live is None:", "        if False:", ["감시"]), "살아 있나": (PY, "Z.alive = lambda pid, start: live", "Z.alive = lambda pid, start: True", ["감시"]), "러너의 몫": (PY, "S.TOOLS = RUNNERS; ", "", ["보통"]),
               "세트마다의 대조": (SH, "awk -F'|' '!s[$2]++ { print $1 }'", "head -1 | cut -d'|' -f1", ["비준7"]), "더한 도구": (PY, ', "zn_again")', ")", ["더하기"]), "줄마다의 차례": (SH, '[ "$(col $y 4)" = "$(col $x 4)" ] && read', "read", ["더하기"]),
               "개정 7": ("tools/zn/zn_again.py", 'if len(e) != 1 or e[0].get("decision_state") != "active" or (e[0].get("ratification") or {}).get("state") != "ratified":', "if len(e) != 1:", ["비준7"]), "개정 7 의 규칙": ("tools/zn/zn_again.py", 'if i == AMEND and e[0].get("machine") != rule():', "if False:", ["비준7"])})
t2.MUT.update({"소듐의 잡": (SH, "$1 ~ /^sib_/", "$1 ~ /^none$/", ["소듐"]), "소듐의 줄": (SH, 'index("abefij"', 'index("cdghkl"', ["소듐"]), "소듐의 짝": (SH, 'index("abefij", substr($1, 5)) ? 1', 'index("ab", substr($1, 5)) ? 1', ["소듐"]), "모르는 소듐 잡": (SH, "? 2 : l) == l", "? 2 : 0) == l", ["소듐"])})
t2.MUT = {k: v for k, v in t2.MUT.items() if set(v[3]) <= set(t2.CASES)}

def main():
    A = [x for x in t2.ARGS]; me = [sys.executable, "-B", os.path.abspath(__file__)]; t0.SHOW = "--show" in A; names = [x for x in A if not x.startswith("--")]
    if "--repin" in A:
        return t2.repin()
    if "--case" in A:
        i = A.index("--case"); t2.run([A[i + 2]]); json.dump({"ok": t0.OK, "bad": t0.BAD}, open(A[i + 1], "w", encoding="utf-8")); return 1 if t0.BAD else 0
    if "--one-mutant" in A:
        rel, a, b, cs = t2.MUT[A[A.index("--one-mutant") + 1]]; t2.run(cs, [(rel, a, b)]); return 1 if t0.BAD else 0
    if "--mutate" in A:
        for k, (rel, a, b, cs) in t2.MUT.items():
            assert rd(rel).count(a) == 1, (k, rd(rel).count(a))
        todo = [k for k in t2.MUT if not names or k in names]
        with ThreadPoolExecutor(3) as ex:
            R = list(zip(todo, ex.map(lambda k: subprocess.run([*me, "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, todo)))
        for k, rc in R:
            print(("  빨강 " if rc else "  ⛔ 초록 ") + k)
        red = sum(rc != 0 for _, rc in R); print(f"  변이 {red}/{len(R)} 빨강"); return 0 if red == len(R) else 1
    fs, doc = t2.fences(), rd(os.path.relpath(t2.DOC, REPO)); pins = re.findall(r"([0-9a-f]{64})  ((?:tools|db)/[^\s\"]+)", rd(SH))
    chk(len(fs) == 4 and all("\n" not in x for x in fs) and [x.count(fp(rd(SH))) for x in fs] == [1, 0, 0, 0] and all(fp(open(os.path.join(REPO, r), "rb").read()) == h for h, r in pins)
        and {r for _, r in pins} >= {PY, SB, SL, "tools/zn/zn2_ibb.py", *(f"tools/zn/{x}.py" for x in TOOL.values()), *(s + "/SHA256SUMS" for s in SALL)}, "문서: 줄마다 한 줄 · 지문이 맞다 (안 맞으면 --repin)")
    chk(all(set(v[1]) <= set(of(v[0])) for v in KALL.values()) and len({(v[0], n) for v in KALL.values() for n in v[1]}) == sum(len(v[1]) for v in KALL.values()) and all({n for v in KALL.values() if v[0] == s for n in v[1]} == set(of(s)) for s in SALL if s != SETS[0]) and all(set(of(s)) == set(za.names(s)) for s in SALL if BY[s] == "zn_again"), "표: 세트에 있는 종만 · 한 종을 한 잡만 맡는다 · 나중에 더한 세트는 종이 다 있다 (개정 7 = 네 종 · 사슬 4 = 두 종)")
    chk(len({v[2] for v in KALL.values()}) <= 2 and all(re.search(rf"^\| zn3_{x} \| {re.escape(' · '.join(v[1]))} ", doc, re.M) for x, v in KALL.items()), "줄은 둘뿐이다 (한 번에 칸 마흔까지) · 문서의 표가 스크립트의 표와 같다")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 for x in (*fs, rd(SH), rd(SB))) and not re.search(r"\d+\.\d+\.\d+\.\d+|git push|pkill", doc + rd(SH) + rd(SB)), "문법 · 주소 · push · pkill 없음")
    todo = [k for k in t2.CASES if not names or k in names]
    if t0.SHOW:
        t2.run(todo)
    else:
        with tempfile.TemporaryDirectory(prefix="zn3ibb_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(t2.CASES).index(k))); return subprocess.run([*me, "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).stdout, f
            for o, f in ex.map(one, todo):
                print(o, end=""); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1}; t0.OK += r["ok"]; t0.BAD += r["bad"]
    print(f"  zn3_ibb 줄: ⭕ {t0.OK} · ⛔ {t0.BAD}"); return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
