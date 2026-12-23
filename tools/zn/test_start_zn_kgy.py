#!/usr/bin/env python3
"""test_start_zn_kgy.py — kgy 에서 이어 돌리는 한 줄 (kb/projects/zn_step0_kgy_block_2026_12_23.md → tools/zn/start_zn_kgy.sh) 을 문서에서 뽑아 가짜 집에서 돌려 본다.

  python3 tools/zn/test_start_zn_kgy.py [이름 …]      (진짜 tmux 가 있어야 한다)
  python3 tools/zn/test_start_zn_kgy.py --show 이름    (화면을 그대로 찍는다)
  python3 tools/zn/test_start_zn_kgy.py --mutate       (시작 스크립트의 검사를 하나씩 꺼 보고 빨강이 되는지)

진짜인 것: 저장소에 올린 hit2 결과 · 도구 · 봉인 입력 · 카드. 가짜인 것: ORCA · MPI · ldd · 결정 원장 · git 서버 (폴더) · 집.
시험 도구는 test_zn_day1_block.py 의 가짜 집을 그대로 쓴다.
⛔ 못 하는 것: 진짜 kgy 의 셸 · MPI · 속도 · 메모리는 모른다. 1 단계 판정 값은 진짜 결과와 가짜 출력이 섞여서 아무 뜻이 없다 (끝까지 가는지만 본다).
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
ARGS, sys.argv = sys.argv[1:], [sys.argv[0], "--hit2"]                  # 가짜 집을 '저장소 사본이 없는 기계' 꼴로
sys.path.insert(0, HERE)
import test_zn_day1_block as t0  # noqa: E402

DOC = os.path.join(REPO, "kb/projects/zn_step0_kgy_block_2026_12_23.md")
SCRIPT = os.path.join(HERE, "start_zn_kgy.sh")
RAW = re.search(r"SRC=(\S+);", open(SCRIPT, encoding="utf-8").read()).group(1)
TODO = ["zn_w5_pr_mono2_b3g_smd", "acetate_r2_smd", "zn_w5_ac_mono_r2_smd", "zn_w5_ac_mono2_r2_smd", "zn_w5_ac_chel_r2_smd", "zn_w5_ac_mono_out_r2_smd"]
chk = t0.chk


class Kgy(t0.Home):
    def __init__(self, T, name, script=None, **env):
        super().__init__(T, name, **env)
        home = self.env["HOME"]; ap = os.path.join(home, "apps")
        os.rename(os.path.join(self.root, "far/apps"), ap)                # ORCA 와 MPI 는 처음부터 이 기계에 있다
        shutil.copytree(os.path.join(REPO, RAW), os.path.join(self.src, RAW))
        fs = re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M)
        self.block, self.watch, self.halt = [x.strip().replace(t0.URL, "file://" + self.origin) for x in fs]
        if script is not None:                                            # 변이 — 줄의 지문도 같이 바꾼다
            old = hashlib.sha256(open(SCRIPT, "rb").read()).hexdigest()
            self.put("tools/zn/start_zn_kgy.sh", script); self.block = self.block.replace(old, hashlib.sha256(script.encode()).hexdigest())
        self.push("with raw")

    def paste(self, block=None, wait=None):
        return super().paste(block or self.block)

    def repin(self, rel, text):
        """시작 스크립트는 그대로 두고 다른 파일만 바꾼다."""
        self.put(rel, text); self.push("touch " + rel)


def t_normal(H):
    o = H.paste(); H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt"))
    chk("CPU ORCA" in o.split("\n")[0] and "kgy" in o.split("\n")[0], "보통: 첫 줄이 CPU ORCA · kgy 라고 말한다")
    chk("가져온 잡 16 (끝 15 · 멈춤 1) · 처음부터 다시 돌 잡 1 (zn_w5_pr_mono2_b3g_smd)" in o and "== ④" in o, "보통: hit2 결과 열여섯을 가져오고 꺼진 잡만 처음부터 돌린다")
    log = open(os.path.join(H.R, "runner.log"), encoding="utf-8").read()
    chk(H.calls() == TODO, f"보통: 남은 여섯만 · 차례대로 돈다 ({len(H.calls())})")
    chk(log.count("이미 끝남") == 15 and "멈춘 잡    i2_r2_smd18" in log and "0 단계 판정" in log and "판정: 통과" in log.split("══ 1 단계")[0], "보통: 끝난 열다섯은 다시 안 돌고 0 단계는 가져온 결과로 통과한다")
    chk(H.has("END.txt") or "1 단계 판정" in open(os.path.join(H.R, "STOPPED.txt"), encoding="utf-8").read(), "보통: 1 단계 판정까지 간다 (값은 가짜라 뜻이 없다)")
    r = json.load(open(os.path.join(H.R, "zn_w6_r2_gas/receipt.json"), encoding="utf-8")); n = json.load(open(os.path.join(H.R, TODO[0], "receipt.json"), encoding="utf-8"))
    chk(r["seeded"]["from"] == os.path.basename(RAW) and "seeded" not in n and n["mpi"]["mpirun"] == H.env["HOME"] + "/apps/openmpi-4.1.6/bin/mpirun", "보통: 가져온 잡과 여기서 돈 잡을 영수증으로 가른다 · 이 기계의 MPI 를 쓴다")
    s = H.screen(); chk("프로브 4/5" in s and "0 단계 8/8" in s and "1 단계 9/9" in s, "보통: watch 줄이 이어진 표를 보여 준다")
    chk(H.untouched(), "보통: 남의 tmux 세션이 그대로다")


def t_stop(H):
    H.setenv(FAKE_ORCA_SLEEP="1.0", FAKE_ORCA_CYCLES="4"); o = H.paste()
    chk("돌고 있다" in o and H.alive(), "도는 중: 시작하고 빠져나온다")
    n = H.calls(); tip = t0.sh(["git", "rev-parse", "HEAD"], H.W, H.env); H.repin("kb/note.md", "v9\n"); o = H.paste()
    chk("tmux zn_day1 가 이미 있다" in o and "계산 폴더" not in o and "== ④" not in o and H.calls()[:len(n)] == n and t0.sh(["git", "rev-parse", "HEAD"], H.W, H.env) == tip, "⛔음성: 도는 중에 또 붙이면 도구도 안 건드리고 물러난다")
    o = H.paste(H.halt); chk("✅ 멈췄다" in o and not H.alive() and H.has("STOPPED.txt") and not H.has(".lock"), "세우는 줄: 멈추고 그렇다고 말한다")
    H.setenv(FAKE_ORCA_SLEEP="0", FAKE_ORCA_CYCLES="2"); done = [j for j in TODO if H.has(f"{j}/receipt.json") and json.load(open(os.path.join(H.R, j, "receipt.json")))["state"] == "done"]; n = len(H.calls()); o = H.paste()
    H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt")); again = H.calls()[n:]
    chk("이미 있다 — 그대로 이어 간다" in o and "가져온 잡" not in o and not set(done) & set(again) and set(H.calls()) == set(TODO), f"다시 붙임: 폴더를 다시 만들지 않고 꺼진 잡부터 이어 돈다 (끝나 있던 {len(done)})")


def t_noorca(H):
    os.rename(H.env["HOME"] + "/apps/orca-6.1.1", H.env["HOME"] + "/apps/x"); o = H.paste()
    chk("ORCA 가 없다" in o and "화면을 그대로" in o and not os.path.exists(H.R) and not H.alive(), "⛔음성: ORCA 가 없으면 폴더도 안 만든다")


def t_raw(H):
    k = RAW + "/zn_w6_r2_gas/zn_w6_r2_gas.out"; t = open(os.path.join(H.src, k), encoding="utf-8").read(); H.repin(k, t + "\n"); o = H.paste()
    chk("올린 파일이 지문과 다르다" in o and "hit2 결과를 못 가져왔다" in o and not os.path.exists(H.R) and not H.calls(), "⛔음성: 저장소의 결과가 바뀌어 있으면 시작하지 않는다")


def t_resealed(H):
    k = RAW + "/zn_w6_r2_gas/zn_w6_r2_gas.out"; p = os.path.join(H.src, k); t = open(p, encoding="utf-8").read() + "\n"; a = hashlib.sha256(open(p, "rb").read()).hexdigest()
    s = open(os.path.join(H.src, RAW, "SHA256SUMS"), encoding="utf-8").read(); H.put(k, t); H.repin(RAW + "/SHA256SUMS", s.replace(a, hashlib.sha256(t.encode()).hexdigest())); o = H.paste()
    chk("기대한 것과 다르다" in o and not os.path.exists(H.R) and not H.calls(), "⛔음성: 지문 목록까지 맞춰 고쳐도 폴더 지문에서 걸린다")


def t_tools(H):
    for rel, why in (("tools/zn/zn_seed.py", "가져오기 도구"), ("tools/zn/start_zn_hit2.sh", "시작 스크립트")):
        t = open(os.path.join(H.src, rel), encoding="utf-8").read(); H.repin(rel, t + "# changed\n"); o = H.paste()
        chk("FAILED" in o and "아는 것과 다르다" in o and not os.path.exists(H.R) and not H.calls(), f"⛔음성: {why} 가 바뀌어 있으면 시작하지 않는다"); H.repin(rel, t)


def t_line(H):
    t = open(os.path.join(H.src, "tools/zn/start_zn_kgy.sh"), encoding="utf-8").read(); H.repin("tools/zn/start_zn_kgy.sh", t + "# changed\n"); o = H.paste()
    chk("FAILED" in o and "CPU ORCA" not in o and "화면을 그대로" in o and not os.path.exists(H.R), "⛔음성: 이 스크립트가 줄의 지문과 다르면 부르지 않는다")
    os.rename(H.origin, H.origin + ".gone"); o = H.paste(); chk("CPU ORCA" not in o and "화면을 그대로" in o, "⛔음성: 저장소를 못 받으면 멈춘다")


def t_busy(H):
    o = H.paste(); chk("기계가 바쁘다" in o and not H.calls() and not H.alive() and H.has("zn_w6_r2_gas"), "⛔음성: 기계가 바쁘면 시작하지 않는다")
    H.setenv(ZN_ORCA_TEST_HOST="cores=8,load=1.0,mem=26000,disk=100"); H.paste(); H.until(lambda: H.has("END.txt") or H.has("STOPPED.txt"))
    r = json.load(open(os.path.join(H.R, TODO[0], "receipt.json"), encoding="utf-8")); chk(H.calls() == TODO and r["np"] == 6, f"한가해진 뒤 다시 붙이면 이어 돈다 · 코어 여덟에서 랭크 {r['np']}")


def t_pty(H):
    """사람이 붙이는 꼴 — 여기서는 1 단계 판정까지 가면 끝까지 간 것으로 친다 (진짜 결과와 가짜 출력이 섞여 판정 값은 뜻이 없다)."""
    has = H.has
    H.has = lambda rel: has(rel) or (rel == "END.txt" and has("STOPPED.txt") and "1 단계 판정" in open(os.path.join(H.R, "STOPPED.txt"), encoding="utf-8").read())
    t0.t_pty(H); chk(H.calls() == TODO, "사람처럼 붙이기: 남은 여섯이 다 돌았다")


CASES = {"보통": (t_normal, {}), "세우기": (t_stop, {}), "ORCA없음": (t_noorca, {}), "결과바뀜": (t_raw, {}), "목록까지": (t_resealed, {}), "도구": (t_tools, {}), "줄": (t_line, {}),
         "바쁨": (t_busy, {"ZN_ORCA_TEST_HOST": "cores=8,load=6.5,mem=26000,disk=100"}), "사람처럼": (t_pty, {"FAKE_ORCA_SLEEP": "0.8", "FAKE_ORCA_CYCLES": "3"})}
MUT = {
    "이미 도나": ('tmux has-session -t "=zn_day1" 2>/dev/null && stop', 'false && stop', ["세우기"]),
    "ORCA": ('[ -x "$HOME/apps/orca-6.1.1/orca" ] || stop', 'true || stop', ["ORCA없음"]),
    "가져오기 도구 지문": ('"$SEED  $W/tools/zn/zn_seed.py" ', '', ["도구"]),
    "시작 스크립트 지문": (' "$START  $W/tools/zn/start_zn_hit2.sh"', '', ["도구"]),
    "폴더 지문": (' --want "$WANT"', '', ["목록까지"]),
    "가져오기 실패": (' || stop "hit2 결과를 못 가져왔다 — 시작하지 않았다"', '', ["결과바뀜"]),
    "있는 폴더": ('if [ -e "$R" ]; then', 'if false; then', ["세우기"]),
    "결과 풀기": (' -- tools/zn "$SRC" ||', ' -- tools/zn ||', ["보통"]),
}


def run(names, script=None):
    T = tempfile.mkdtemp(prefix="zn_kgy_")
    try:
        for i, (k, (f, env)) in enumerate(CASES.items()):
            if names and k not in names:
                continue
            H = Kgy(T, f"k{i}", script, **env)
            try:
                f(H)
            except Exception as x:                                       # 변이가 시험을 깨뜨린 것도 빨강이다
                chk(False, f"{k}: 시험이 끝까지 못 갔다 — {type(x).__name__} {str(x)[:120]}")
            finally:
                H.close()
    finally:
        shutil.rmtree(T, ignore_errors=True)


def main():
    if not shutil.which("tmux"):
        print("⛔ tmux 가 없다"); return 2
    t0.SHOW = "--show" in ARGS; names = [x for x in ARGS if not x.startswith("--")]
    src = open(SCRIPT, encoding="utf-8").read()
    if "--mutate" in ARGS:
        red = 0
        for k, (a, b, cs) in MUT.items():
            assert src.count(a) == 1, (k, src.count(a))
        with ThreadPoolExecutor(3) as ex:
            for k, rc in zip(MUT, ex.map(lambda k: subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--one-mutant", k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900).returncode, MUT)):
                red += rc != 0; print(("  빨강 " if rc else "  ⛔ 초록 ") + k, flush=True)
        print(f"  변이 {red}/{len(MUT)} 빨강"); return 0 if red == len(MUT) else 1
    if "--case" in ARGS:
        i = ARGS.index("--case"); run([ARGS[i + 2]])
        with open(ARGS[i + 1], "w", encoding="utf-8") as f:
            json.dump({"ok": t0.OK, "bad": t0.BAD, "screens": t0.SCREENS}, f)
        return 1 if t0.BAD else 0
    if "--one-mutant" in ARGS:
        a, b, cs = MUT[ARGS[ARGS.index("--one-mutant") + 1]]; run(cs, src.replace(a, b)); return 1 if t0.BAD else 0
    fs = re.findall(r"^```bash\n(.*?)^```$", open(DOC, encoding="utf-8").read(), re.S | re.M); fp = hashlib.sha256(src.encode()).hexdigest()
    chk(len(fs) == 3 and fp in fs[0] and all(x.strip().count("\n") == 0 for x in fs), f"문서: 붙이는 것 셋이 다 한 줄 · 스크립트의 지문 = 줄 ({fp[:16]})")
    chk(all(subprocess.run(["bash", "-n", "-c", x]).returncode == 0 and "git push" not in x and "pkill" not in x for x in (*fs, src)) and not re.search(r"\d+\.\d+\.\d+\.\d+", open(DOC, encoding="utf-8").read() + src), "문법 · push · pkill 없음 · 주소 없음")
    if names:
        run(names)
    else:                                                                # 경우마다 가짜 집 · tmux 서버가 따로라 셋씩 나란히 돌린다
        with tempfile.TemporaryDirectory(prefix="zn_kgy_all_") as D, ThreadPoolExecutor(3) as ex:
            def one(k):
                f = os.path.join(D, str(list(CASES).index(k)))
                return subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--case", f, k], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=600).stdout, f
            for o, f in ex.map(one, sorted(CASES, key=lambda k: k not in ("바쁨", "사람처럼", "보통", "세우기"))):
                print(o, end="", flush=True); r = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {"ok": 0, "bad": 1, "screens": []}
                t0.OK += r["ok"]; t0.BAD += r["bad"]; t0.SCREENS += r["screens"]
        q = t0.re.findall(r"^\| `([^`]+)`", open(DOC, encoding="utf-8").read(), re.M); lost = [x for x in q if not t0.seen(x)]
        chk(len(q) >= 5 and not lost, f"문서의 '멈췄을 때' 표가 옮긴 화면 글 {len(q)} 개가 다 진짜 화면에 있다" + (f" — 없는 것: {lost}" if lost else ""))
    print(f"  test_start_zn_kgy: ⭕ {t0.OK} · ⛔ {t0.BAD}")
    return 1 if t0.BAD else 0


if __name__ == "__main__":
    sys.exit(main())
