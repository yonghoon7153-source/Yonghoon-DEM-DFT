"""주 세션 재현 (2026-12-22 · Codex v4 회신 [C] 의 CG-B1 · CG-B2 · CG-IF1) — v4 실행기 · 하네스 (고치지 않은 사본) 와 v4 근거 폴더의 시험 틀 (sandbox_lib.py) 로
임시 샌드박스에서만 돌린다. 진짜 저장소는 읽기만 · 옛 경로 SP₀ 를 만들지 않음 · 재구축 실행 아님. 검토자가 준 코드는 없다 (정적 반례를 우리가 샌드박스로 옮긴 것).
usage: python3.11 -I -B repro_cg.py REPO WORKDIR   (WORKDIR = 있는 빈 폴더 · 저장소 밖)"""
import importlib.util, json, os, subprocess, sys, tempfile, time
from pathlib import Path

REPO, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EV = REPO / "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221"


def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


L = load(EV / "sandbox_lib.py", "sandbox_lib")
NR = ["--no-replace-objects"]
sha = lambda p: L.sha(p) if Path(p).is_file() else None


def show(tag, **k):
    print(tag + " · " + " · ".join(f"{a}={v}" for a, v in k.items()), flush=True)


def rawgit(repo, *a, check=True):
    return subprocess.run(["git", "-C", str(repo), "--no-optional-locks", *a], capture_output=True, text=True, check=check).stdout.strip()


with tempfile.TemporaryDirectory(prefix="cg_", dir=WORK) as td:
    td = Path(td); code = td / "code"; (td / "sb").mkdir()
    shas = L.make_mirror(REPO, code, target="new")
    print("runner", shas[L.NEW_RUN][:16], "harness", shas[L.NEW_HAR][:16], subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip())
    H = load(code / L.NEW_HAR, "harness_new")
    mk = lambda n, **k: L.sandbox("new", td / "sb", code, n, **k)

    print("\n== CG-B1 (a) 파일을 가리키는 추적 env — 하네스 precheck 한 번 (대상 = 저장소/.git/cg.log · 미리 'seed' 5 B)")
    names = ["GIT_TRACE", "GIT_TRACE_SETUP", "GIT_TRACE_PERFORMANCE", "GIT_TRACE_REFS", "GIT_TRACE_PACK_ACCESS", "GIT_TRACE_SHALLOW", "GIT_TRACE_PACKET",
             "GIT_TRACE_PACKFILE", "GIT_TRACE_CURL", "GIT_TRACE_FSMONITOR", "GIT_TRACE2", "GIT_TRACE2_EVENT", "GIT_TRACE2_PERF"]
    for n in names:
        sb = mk("b1a_" + n.lower()); f = sb["repo"] / ".git/cg.log"; f.write_bytes(b"seed\n"); h0 = sha(f)
        rc = L.harness(H, sb, "precheck", env={n: str(f)})
        show("  " + n, rc=rc, bytes=f.stat().st_size, changed=sha(f) != h0)

    print("\n== CG-B1 (b) 설정으로 같은 출력 — trace2.*Target (전역 설정 · env 이름은 추적 이름이 아님)")
    for key in ("normalTarget", "perfTarget", "eventTarget"):
        sb = mk("b1b_" + key.lower()); f = sb["repo"] / ".git/cg.log"; f.write_bytes(b"seed\n"); h0 = sha(f)
        gc = sb["root"] / "gitconfig"; gc.write_text(f"[trace2]\n\t{key} = {f}\n", encoding="utf-8")
        rc = L.harness(H, sb, "precheck", env={"GIT_CONFIG_GLOBAL": str(gc)})
        show(f"  GIT_CONFIG_GLOBAL → trace2.{key}", rc=rc, bytes=f.stat().st_size, changed=sha(f) != h0)
    sb = mk("b1b_home"); f = sb["repo"] / ".git/cg.log"; f.write_bytes(b"seed\n"); h0 = sha(f)
    hm = sb["root"] / "home"; hm.mkdir(); (hm / ".gitconfig").write_text(f"[trace2]\n\tnormalTarget = {f}\n", encoding="utf-8")
    rc = L.harness(H, sb, "precheck", env={"HOME": str(hm)})
    show("  ~/.gitconfig 의 trace2.normalTarget (GIT_* env 0)", rc=rc, bytes=f.stat().st_size, changed=sha(f) != h0)

    print("\n== CG-B1 (c) 프로그램을 부르는 길 — fsmonitor · 훅")
    sb = mk("b1c_fsm"); f = sb["repo"] / ".git/cg.log"; f.write_bytes(b"seed\n"); h0 = sha(f)
    prog = sb["root"] / "fsm.sh"; prog.write_text(f"#!/bin/sh\necho called >> '{f}'\nexit 1\n"); prog.chmod(0o755)
    L.git(sb["repo"], "config", "core.fsmonitor", str(prog))
    rc = L.harness(H, sb, "precheck")
    show("  core.fsmonitor = 프로그램 → precheck", rc=rc, bytes=f.stat().st_size, changed=sha(f) != h0)
    for hk in ("reference-transaction", "post-index-change"):
        for how in ("hooks", "hooksPath"):
            sb = mk("b1c_" + hk[:4] + how.lower()); f = sb["repo"] / ".git/cg.log"; f.write_bytes(b"seed\n"); h0 = sha(f)
            d = sb["repo"] / ".git/hooks" if how == "hooks" else sb["root"] / "hk"
            d.mkdir(exist_ok=True)
            h = d / hk; h.write_text(f"#!/bin/sh\necho {hk} \"$1\" >> '{f}'\nexit 0\n"); h.chmod(0o755)
            if how == "hooksPath":
                L.git(sb["repo"], "config", "core.hooksPath", str(d))
            f.write_bytes(b"seed\n"); rp = L.harness(H, sb, "precheck"); c1 = sha(f) != h0
            rc = L.harness(H, sb, "run")
            show(f"  {hk} ({how})", rc_p=rp, precheck_changed=c1, rc_run=rc, run_changed=sha(f) != h0, calls=len(f.read_text().splitlines()) - 1)

    print("\n== CG-B2 대체 객체 — H 를 H′ (원장 한 줄 더) 로 바꿔 읽음 · 작업트리 · index 도 H′")
    for with_replace in (True, False):
        sb = mk("b2_" + ("rep" if with_replace else "ctl")); repo = sb["repo"]; Hc = sb["head0"]; led = "bms-balancing/docs/LEDGER.md"
        if with_replace:
            with open(repo / led, "a", encoding="utf-8") as f:
                f.write("\n(일반 설명 한 줄 · 원래 H 에는 없음)\n")
            L.git(repo, "add", led); t = L.git(repo, "write-tree"); par = L.git(repo, "rev-parse", f"{Hc}^")
            msg = rawgit(repo, "log", "-1", "--format=%B", Hc)
            H2 = L.git(repo, "commit-tree", t, "-p", par, "-m", msg)
            L.git(repo, "replace", Hc, H2)
        rp = L.harness(H, sb, "precheck"); rc = L.harness(H, sb, "run")
        a = L.jload(sb["R"] / "11_after_commit.json") or {}
        new = rawgit(repo, "rev-parse", "HEAD")
        seen = [x for x in rawgit(repo, "diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-r", Hc, new).splitlines()] if new != Hc else []
        true = [x for x in rawgit(repo, *NR, "diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-r", Hc, new).splitlines()] if new != Hc else []
        parent = rawgit(repo, *NR, "rev-parse", f"{new}^") if new != Hc else None
        show("  대체 있음" if with_replace else "  대체 없음 (대조)", rc_p=rp, rc_run=rc, ok=a.get("ok"), parent_is_H=parent == Hc,
             changed_files_match=(a.get("commit") or {}).get("changed_files_match"), diff_seen=len(seen), diff_true=len(true),
             outside_E2_seen=[x for x in seen if not x.startswith(L.E_NEW)], outside_E2_true=[x for x in true if not x.startswith(L.E_NEW)])

    print("\n== CG-IF1 (a) 게시 · reset 성공 + 관측 실패 (rc 1) + 11_after_commit.json 쓰기 실패 → stderr 의 게시 상태 줄")
    sb = mk("if1a"); cnt = sb["root"] / "obs.cnt"; ur = sb["root"] / "ur.done"
    d = L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*) /usr/bin/git \"$@\"; r=$?; : > '{ur}'; exit $r ;;\n"
                                 f"  *\" diff --cached --name-only --no-renames -z\") if [ -e '{ur}' ]; then echo boom >&2; exit 1; fi ;;\nesac\n"))
    pre = ("import os as _q\n_ro = _q.open\n"
           "def _op(path, flags, mode=0o777, *, dir_fd=None):\n"
           "    if isinstance(path, str) and path == '11_after_commit.json' and flags & _q.O_CREAT:\n        raise OSError(28, 'No space left on device')\n"
           "    return _ro(path, flags, mode, dir_fd=dir_fd)\n_q.open = _op\n")
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + pre), encoding="utf-8")
    rp = L.harness(H, sb, "precheck"); rc = L.harness(H, sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    line = [ln for ln in err.splitlines() if "S10 의 기록 쓰기가 예외로" in ln]
    stop = L.jload(sb["E"] / "STOP.json") or {}
    show("  관측 실패 + 기록 실패", rc_p=rp, rc_run=rc, line=repr(line[-1][:420]) if line else None)
    show("    STOP.json (E2 · 미추적)", step=stop.get("step"), reason=repr(str(stop.get("reason"))[:160]))

    print("\n== CG-IF1 (b) 하네스: run 이 상한에서 끊김 (rc 124 쪽) + outer_return.json 쓰기 실패")
    fake = "import time\ntime.sleep(60)\n"
    for fail in (False, True):
        sb = mk("if1b_" + str(fail).lower(), fake_runner=fake, harness_limit=2.0); L.pre_outer(sb)
        real = H.write_new
        if fail:
            def boom(dir_fd, name, data, _r=real):
                if name == "outer_return.json":
                    raise OSError(28, "No space left on device")
                return _r(dir_fd, name, data)
            H.write_new = boom
        try:
            try:
                rc = L.harness(H, sb, "run")
            except BaseException as exc:                       # noqa: BLE001
                rc = f"예외 {type(exc).__name__}: {exc}"
        finally:
            H.write_new = real
        e = sb.get("harness_stderr", "")
        show("  쓰기 실패 " + ("있음" if fail else "없음 (대조)"), rc=rc, manual_check_on_stderr="손으로" in e, stderr_bytes=len(e.encode()))
print("SP0 absent:", L.sp0_absent())
