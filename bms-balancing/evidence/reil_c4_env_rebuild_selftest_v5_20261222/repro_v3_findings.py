"""V3-N1 · V3-N2 · V3-N3 재현 시험 (2026-12-15 · 원장 §144 의 비차단 P3 셋 · §184 D7 · CLAUDE.md 규율 2 · /finding) — 같은 시나리오 · 같은 판정을
v3 코드 (재봉인 v3 실행기 · 하네스의 샌드박스 사본) 와 새 코드 (재구축 실행기 · 하네스) 에 차례로 돌린다. 먼저 v3 에서 FAIL (RED) 을 본다.

  /usr/bin/python3.11 -I -B repro_v3_findings.py --target v3  --repo /home/user/Yonghoon-DEM-DFT     (RED 기대: 모두 FAIL)
  /usr/bin/python3.11 -I -B repro_v3_findings.py --target new --repo /home/user/Yonghoon-DEM-DFT     (GREEN 기대: 모두 PASS)
  (--code-root <거울> 을 주면 저장소 대신 그 거울을 쓴다 — 변이 증명)

- R-N1  (V3-N1 의 'x 모드' 쪽 · 시험할 수 있는 유일한 자리): 단계가 E/10_porcelain_end.txt 를 먼저 써 두면 v3 S10 은 일반 쓰기로 **덮고** 커밋까지 간다.
        기대 = 덮지 않고 (x 모드) 첫 원인 S10 · 커밋 없음. V3-N1 의 나머지 (낡은 주석 둘 · 00_* 일반 쓰기 셋) 는 시험할 효과가 없다 — README.
- R-N2a (V3-N2 앞쪽): S10 이 커밋 전에 멈추면 (비밀값 검사) v3 의 11_after_commit.json 에는 protected_changed 칸이 없다 (보호 경로가 바뀌었어도).
        기대 = 칸이 있고 10_end.json 의 값과 같다.
- R-N2b (V3-N2 뒤쪽 · precheck): index 를 읽을 수 없으면 (`git diff --cached` · `git status` rc 128) v3 precheck 는 '스테이지 0 · 변경 0' 으로 보고 rc 0.
        기대 = rc 2 · 두 실패를 문제로.
- R-N2c (같은 원인 · S0): 깨끗한 precheck 뒤 index 를 읽을 수 없게 되면 v3 는 S0 을 지나 전체 단계를 돌고 S10 의 git add 에서야 멈춘다 (기록 폴더 · 작업 뿌리 생김).
        기대 = S0 에서 쓰기 0 · rc 2.
- R-N2d (같은 원인 · S10): 실행 중 index 를 읽을 수 없게 되면 v3 첫 원인은 'git add rc 128' (그 앞의 `git diff --cached` 실패를 '스테이지 0' 으로 지나침).
        기대 = 첫 원인 = `git diff --cached` 실패 (add 전) · protected_changed 에 `git status` 실패.
- R-N3a (V3-N3 앞쪽 · 단위 시험): 정리 (sweep) 의 '이미 보냄' 이 pid 키 — 유예 중 같은 pid 를 새 프로세스 (다른 시작 시각) 가 쓰면 v3 는 그 단계의 TERM 을 건너뛴다.
        /proc 보기를 대본으로 바꿔 (PID 재사용은 진짜 프로세스로 만들 수 없다) 기대 = 새 프로세스에도 TERM.
- R-N3b (V3-N3 뒤쪽 · 단위 시험): `prctl` 을 argtypes 없이 부른다 (x86_64 에서는 정수 인자가 그대로 맞아 관측 결함은 없다 — 선언된 ABI 를 호출 시점에 본다).
        가짜 libc 로 기대 = argtypes [c_int, c_ulong ×4] · 인자 (36, 1, 0, 0, 0).
- R-W1  (V3-N1–N3 밖 · 새 발견 W1 · 합성 시험 T45 의 개발 실행이 찾음): precheck 의 `git status` 가 index 의 stat 캐시를 다시 써 `.git/index` 가 바뀐다.
        기대 = 저장소 안 (.git 포함) 바뀐 경로 0 (실행기의 git 은 `--no-optional-locks`).
(첫 RED 기록 red_repro_v3.* 은 R-W1 을 더하기 전의 이 파일 · R-W1 을 더한 판의 RED 는 red_repro_v3_b.*)

2026-12-16 (원장 §188 · §189 — CE 정정 세대) 에 옮기며 바꾼 것 (앞 세대 바이트 = evidence/reil_c4_env_rebuild_selftest_20261215/repro_v3_findings.py ·
sha 232c3c67…):
- 이 세대의 sandbox_lib.py 에는 v3 대상 (재봉인 v3 사본 틀) 이 없다 — 이 파일은 selftest_runner.py 가 새 대상 (작업트리의 고친 판) 으로만 부른다.
  명령줄의 --target 도 new 하나다 (v3 RED 기록 red_repro_v3*.* 은 앞 세대 근거 폴더에 그대로 있다).
- R-N2d 의 기대 첫 원인: `git diff --cached` 실패 → **전체 `git status` 실패** (CE-IF1 — S10 의 전체 작업트리 `git status` 가 rc 를 보게 되어,
  index 를 못 읽으면 `diff --cached` 보다 앞에서 잡힌다). 나머지 판정 (S10 · add · 커밋 시도 0 · protected_changed 에 `git status` 실패) 은 그대로이고,
  '`diff --cached` 로 지나침' 이 없어야 한다는 원래 뜻 (add 전에 멈춤) 도 그대로다 — README '바뀐 기대'.
- R-N2b 의 판정 강화 (약화 아님): 보호 경로 `git status` 의 rc 문제 ('보호 경로 작업트리를 확인하지 못함') 를 따로 요구한다 — CE-IF1 로 더한 전체
  `git status` 의 rc 문제도 'git status' 조각을 내므로, 보호 경로 쪽 rc 확인을 끈 변이 N22 가 가려졌다 (개발 변이 점검이 찾음 · README '시험 고침').

2026-12-22 (원장 §198 · v5) — R-N2b · R-N2d 는 두 갈래를 다 본다 (약화 아님 · README '바뀐 기대'): v5 는 첫 status 앞에서 index 목록 (`ls-files -s -v` ·
서브모듈 · 숨김 표시) 을 읽으므로, 깨진 index 는 그 읽기가 먼저 잡는다 (status · diff --cached 는 부르지 않음). 그래서 ① 깨진 index 는 첫 원인 = `ls-files -s -v`
실패로, ② `status` · `diff --cached` 만 rc 128 (가짜 git) 은 앞 판의 판정 식 그대로 본다.
"""
from __future__ import annotations

import argparse
import ctypes
import importlib.util
import signal
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _lib():
    spec = importlib.util.spec_from_file_location("sandbox_lib", HERE / "sandbox_lib.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = _lib()


def _E(T):
    if T != "new":                     # 2026-12-16 — 이 세대의 샌드박스에는 v3 대상이 없다 (위 docstring)
        raise ValueError(f"repro_v3_findings: 대상 {T!r} 는 이 세대에서 쓰지 않는다 (new 만)")
    return L.E_NEW


def r_n1(ctx):
    T = ctx["T"]
    code = f"open('{_E(T)}/10_porcelain_end.txt', 'w').write('step-wrote\\n')"
    sb = L.sandbox(T, ctx["ROOT"], ctx["code"], "rn1", over={"06_install_test": [code]})
    rc, after, stop = L.run_full(ctx["H"], sb)
    p = sb["E"] / "10_porcelain_end.txt"
    content = p.read_text(encoding="utf-8") if p.is_file() else None
    head = L.git(sb["repo"], "rev-parse", "HEAD")
    ctx["case"]("R-N1 단계가 먼저 쓴 E/10_porcelain_end.txt → 덮지 않음 (x 모드) · 첫 원인 S10 FileExistsError · 커밋 없음 · ok 아님 (V3-N1)",
                rc == 1 and stop.get("step") == "S10" and "FileExistsError" in stop.get("reason", "") and content == "step-wrote\n"
                and head == sb["head0"] and after.get("ok") is False,
                f"rc={rc} stop={stop} content={content[:60] if content else None!r} new_commit={head != sb['head0']}")


def r_n2a(ctx):
    T, E = ctx["T"], _E(ctx["T"])
    leak = f"open('{E}/leak.txt', 'w').write('{L.FAKE_TOKEN}')"
    tamper = "open('bms-balancing/protA/a.txt', 'a').write('tampered\\n')"
    sb = L.sandbox(T, ctx["ROOT"], ctx["code"], "rn2a", over={"04a_wheels_science": [leak], "06_install_test": [tamper]})
    rc, after, stop = L.run_full(ctx["H"], sb)
    end = L.jload(sb["E"] / "10_end.json") or {}
    pc = after.get("protected_changed", "<칸 없음>")
    ctx["case"]("R-N2a S10 이 커밋 전에 멈춤 (비밀값 검사) + 보호 경로 변경 → 11_after_commit 에 protected_changed 칸 = 10_end 의 값 (V3-N2)",
                rc == 1 and (after.get("commit") or {}).get("attempted") is False and isinstance(pc, list) and bool(pc)
                and pc == end.get("protected_changed") and any("protA" in str(x) for x in pc),
                f"rc={rc} protected_changed={pc} end.protected_changed={end.get('protected_changed')} stop={stop}")


#: 가짜 git — {when} 이 참일 때 status · diff --cached 만 rc 128 (다른 명령은 진짜)
INDEX_READ_FAIL = "case \"$*\" in\n  *\" status \"*|*\" diff --cached \"*) if {when}; then echo 'fatal: simulated index' >&2; exit 128; fi ;;\nesac\n"


def r_n2b(ctx):
    sb0 = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rn2b")
    (sb0["repo"] / ".git/index").write_bytes(b"garbage")         # ① index 를 읽을 수 없게 (ls-files · status · diff --cached 모두 rc 128)
    rc0 = L.harness(ctx["H"], sb0, "precheck")
    probs0 = " ".join(map(str, L.precheck_problems(sb0)))
    sb = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rn2b")
    L.fake_bin(sb, git_body=INDEX_READ_FAIL.format(when="true"))  # ② status · diff --cached 만 rc 128
    rc = L.harness(ctx["H"], sb, "precheck")
    probs = " ".join(map(str, L.precheck_problems(sb)))
    ctx["case"]("R-N2b precheck 에서 index 를 읽을 수 없음 → rc 2 · ① 깨진 index = 첫 읽기 (`ls-files`) 실패로 거부 · ② `git diff --cached` 실패와 `git status` 실패를 "
                "문제로 ('스테이지 0 · 변경 0' 으로 보지 않음 · V3-N2)",
                rc0 == 2 and "git ls-files -s -v 실패 (rc 128)" in probs0
                and rc == 2 and "git diff --cached" in probs and "git status" in probs
                and "보호 경로 작업트리를 확인하지 못함" in probs,          # 2026-12-16 강화 — 보호 경로 status 의 rc 문제를 따로 (CE-IF1 의 전체 status 문제가 가리지 않게)
                f"① rc={rc0} problems={probs0[:300]} ② rc={rc} problems={probs[:600]}")


def r_n2c(ctx):
    sb = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rn2c")
    rc_p = L.harness(ctx["H"], sb, "precheck")
    (sb["repo"] / ".git/index").write_bytes(b"garbage")
    rc = L.harness(ctx["H"], sb, "run")
    ctx["case"]("R-N2c 깨끗한 precheck 뒤 index 를 읽을 수 없게 됨 → S0 에서 rc 2 · 기록 폴더 · 작업 뿌리 만들지 않음 (V3-N2)",
                rc_p == 0 and rc == 2 and not sb["E"].exists() and not sb["R"].exists(),
                f"rc_p={rc_p} rc={rc} E={sb['E'].exists()} R={sb['R'].exists()}")


def r_n2d(ctx):
    sb0 = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rn2d", over={"06_install_test": ["open('.git/index', 'wb').write(b'garbage')"]})   # ①
    rc0, after0, stop0 = L.run_full(ctx["H"], sb0)
    com0 = after0.get("commit") or {}
    sb = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rn2d", over={"06_install_test": ["open('../index_read_fail', 'w')"]})                 # ② S6 뒤로만
    L.fake_bin(sb, git_body=INDEX_READ_FAIL.format(when=f"[ -e '{sb['root']}/index_read_fail' ]"))
    rc, after, stop = L.run_full(ctx["H"], sb)
    pc = after.get("protected_changed") or []
    steps = [s[0] for s in (after.get("commit") or {}).get("steps") or []]
    ctx["case"]("R-N2d 실행 중 index 를 읽을 수 없게 됨 → ① 깨진 index = S10 첫 원인 `ls-files` 실패 · ② S10 첫 원인 = 전체 `git status` 실패 (CE-IF1 · git add 전 · "
                "2026-12-16 바뀐 기대) · protected_changed 에 `git status` 실패 · 둘 다 index 를 바꾸는 git 0 (V3-N2)",
                rc0 == 1 and stop0.get("step") == "S10" and "git ls-files -s -v 실패 (rc 128)" in stop0.get("reason", "")
                and com0.get("attempted") is False and com0.get("steps") == [] and L.git(sb0["repo"], "rev-parse", "HEAD") == sb0["head0"]
                and rc == 1 and stop.get("step") == "S10" and "git status (전체 작업트리) 실패 (rc 128)" in stop.get("reason", "")
                and (after.get("commit") or {}).get("attempted") is False and steps == [] and any("git status" in str(x) for x in pc)
                and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"],
                f"① rc={rc0} stop={stop0} ② rc={rc} stop={stop} steps={steps} protected_changed={pc}")


def r_n3a(ctx):
    H = ctx["H"]
    s1 = {"ppid": 1, "pgrp": 1, "sid": 1, "state": "S", "comm": "old", "start": 1000}
    s2 = dict(s1, comm="new_same_pid", start=2000)
    views = iter([{100: s1}, {100: s1}, {100: s2}, {}, {}, {}, {}, {}])     # found · TERM 1 회 · TERM 2 회 (pid 재사용) · 그 뒤 없음
    calls = []

    class FakeTime:
        monotonic = staticmethod(time.monotonic)
        sleep = staticmethod(lambda s: None)

    class FakeRunner:
        pid = 99

        def poll(self):
            return 0

    saved = (H.live_descendants, H.signal_exact, H.reap_orphans, H.time)
    try:
        H.live_descendants = lambda me: next(views, {})
        H.signal_exact = lambda pid, start, sig: calls.append((pid, start, int(sig))) or True
        H.reap_orphans = lambda me, keep: None
        H.time = FakeTime
        rec = H.sweep(4242, FakeRunner(), 30.0)
    finally:
        H.live_descendants, H.signal_exact, H.reap_orphans, H.time = saved
    ctx["case"]("R-N3a 정리 유예 중 같은 pid 를 새 프로세스 (다른 시작 시각) 가 씀 → 새 프로세스에도 TERM ((pid, 시작 시각) 키 · V3-N3 · 단위 시험)",
                (100, 2000, int(signal.SIGTERM)) in calls and (100, 1000, int(signal.SIGTERM)) in calls and rec.get("complete") is True,
                f"calls={calls} term_sent={rec.get('term_sent')}")


def r_n3b(ctx):
    H = ctx["H"]
    seen = {}

    class FakePrctl:
        def __init__(self):
            self.argtypes, self.restype = None, ctypes.c_int       # 진짜 foreign 함수의 기본값과 같게 (argtypes 없음 · restype c_int)

        def __call__(self, *args):
            seen.update({"argtypes": self.argtypes, "restype": self.restype, "args": args})
            return 0

    class FakeLibc:
        def __init__(self):
            self.prctl = FakePrctl()

    class FakeCtypes:
        CDLL = staticmethod(lambda *a, **k: FakeLibc())
        c_int, c_ulong = ctypes.c_int, ctypes.c_ulong

    saved = H.ctypes
    try:
        H.ctypes = FakeCtypes
        ok = H.set_subreaper(True)
    finally:
        H.ctypes = saved
    want = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_ulong]
    ctx["case"]("R-N3b prctl 을 argtypes (int · unsigned long ×4) 를 밝혀 부름 · 인자 (36, 1, 0, 0, 0) · 반환 0 → True (V3-N3 · 단위 시험)",
                ok is True and seen.get("argtypes") == want and seen.get("args") == (36, 1, 0, 0, 0),
                f"ok={ok} seen={seen}")


def r_w1(ctx):
    """W1 (V3-N1–N3 밖 · 이번 합성 시험 T45 의 개발 실행이 찾음 · v3 에도 같은 경로): precheck '쓰기 0' 은 실행기의 기록 파일만이 아니라
    저장소 안 (.git 포함) 에도 맞아야 한다. 추적 파일의 mtime 만 바꿔 두면 (내용 그대로) `git status` 는 index 의 stat 캐시를 다시 쓴다."""
    import os
    sb = L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], "rw1")
    p = sb["repo"] / "bms-balancing/protB.txt"
    st = os.stat(p)
    os.utime(p, ns=(st.st_atime_ns + 10**10, st.st_mtime_ns + 10**10))      # 내용 그대로 · mtime +10 s
    before = L.snapshot(sb["repo"])
    rc = L.harness(ctx["H"], sb, "precheck")
    after = L.snapshot(sb["repo"])
    changed = sorted({x[0] for x in set(before) ^ set(after)})
    ctx["case"]("R-W1 precheck → rc 0 · 저장소 안 (.git 포함) 바뀐 경로 0 (git status 의 index stat 캐시 다시 쓰기 없음 · '쓰기 0')",
                rc == 0 and not changed, f"rc={rc} changed={changed[:5]}")


TESTS = [r_n1, r_n2a, r_n2b, r_n2c, r_n2d, r_n3a, r_n3b, r_w1]


def main() -> int:
    ap = argparse.ArgumentParser(description="V3-N1–N3 재현 시험 (이 세대: new 만 — v3 RED 는 앞 세대 근거 폴더)")
    ap.add_argument("--target", choices=("new",), required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", type=Path, help="저장소 뿌리 (읽기만 — 임시 거울을 만든다)")
    src.add_argument("--code-root", type=Path, help="이미 만든 코드 거울")
    a = ap.parse_args()
    results = []

    def case(name, ok, detail=""):
        results.append((name, bool(ok)))
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail and not ok else ""), flush=True)

    L.assert_sp0_absent("시작")
    with tempfile.TemporaryDirectory(prefix=f"repro_{a.target}_") as tmp:
        tmp = Path(tmp)
        code = a.code_root
        if code is None:
            code = tmp / "code"
            shas = L.make_mirror(a.repo, code)
        else:
            shas = {rel: L.sha(code / rel) for rel in L.MIRROR_FILES}
        run_rel, har_rel = (L.V3_RUN, L.V3_HAR) if a.target == "v3" else (L.NEW_RUN, L.NEW_HAR)
        print(f"target {a.target} · runner {run_rel} sha256 {shas[run_rel]} · harness {har_rel} sha256 {shas[har_rel]}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode}")
        H = L.load(code / har_rel, f"harness_{a.target}")
        (tmp / "sb").mkdir()
        ctx = {"T": a.target, "ROOT": tmp / "sb", "code": code, "H": H, "case": case}
        for fn in TESTS:
            try:
                fn(ctx)
            except Exception as exc:
                case(f"{fn.__name__} 예외", False, f"{type(exc).__name__}: {exc}")
            L.assert_sp0_absent(fn.__name__)
    n_ok = sum(ok for _, ok in results)
    print(f"{n_ok} / {len(results)} PASS")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
