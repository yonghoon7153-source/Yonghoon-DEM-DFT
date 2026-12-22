"""CG 발견 재현 시험 (2026-12-22 · 원장 §197 · §198 AA1–AA5 · Codex 검토 review_reil_c4_env_rebuild_v4_20261221 의 CG-B1 · B2 · IF1 + 주 세션이 더한 것 ·
CLAUDE.md 규율 2 · /finding) — 같은 시나리오 · 같은 판정을 v4 (커밋 90a915c8 의 재구축 실행기 · 하네스 바이트) 와 고친 판 (작업트리 · v5) 에 차례로
돌린다. 먼저 v4 에서 FAIL (RED) 을 본다.

  /usr/bin/python3.11 -I -B repro_v5_findings.py --target v4  --repo /home/user/Yonghoon-DEM-DFT     (RED 기대: 대조 둘만 PASS · 나머지 FAIL · rc 1)
  /usr/bin/python3.11 -I -B repro_v5_findings.py --target new --repo /home/user/Yonghoon-DEM-DFT     (GREEN 기대: 모두 PASS · rc 0)
  (--code-root <거울> 을 주면 저장소 대신 그 거울을 쓴다 — 변이 증명 · selftest_runner.py 가 새 대상으로 같은 함수를 부른다)

반례는 Codex 검토의 정적 반례 (CG-B1 · B2 · IF1) 를 샌드박스로 옮겼다 (검토자가 준 코드는 없다). 주입은 실행기 프로세스 안 (래퍼: PATH 앞 가짜 git ·
열기 실패) · 단계 자식 · plan.json · 샌드박스 저장소의 설정 · 훅 · 시험용 HOME (sandbox_lib.home_with) · 시험 프로세스의 env (그 호출 동안만 · 값은
샌드박스 경로뿐) 이다. 진짜 SP₀ 는 만들지 않는다. 진짜 환경 변수 값 · 사용자 설정은 어디에도 옮기지 않는다.

- CG-B1 (git 이 실행 · 출력하는 길): R5-B1a 하네스 (파일을 가리키는 추적 이름 셋 → 첫 쓰기 전 거부 · 진단 파일 크기 · 해시 그대로) · R5-B1b 실행기 (같은
  이름 셋 → 첫 git 전 거부 · git 호출 0) · R5-B1c run 모드 (하네스 · 실행기) · R5-B1d 주입한 설정 키 (허용 밖 → 거부 · 키 내용은 적지 않음) ·
  R5-B1e 정상 컨테이너 이름 (대조) · R5-B1f 훅 (저장소 .git/hooks · 사용자 core.hooksPath) · R5-B1g fsmonitor (저장소 · 사용자 설정) · R5-B1h 사용자
  무시 목록이 보호 경로의 새 파일을 숨김 · R5-B1i 실행 · 출력 설정을 모두 켠 사용자 설정 (trace2 셋 · 훅 · fsmonitor · 필터 · textconv · 서명 확인 ·
  페이저 …) 으로 precheck + run → 아무것도 돌지 않음 · R5-B1j 같은 샌드박스의 바뀐 파일 전수 대조 (.git 포함).
- CG-B2 (대체 객체): R5-B2a 시작 전 대체 ref (원장 한 줄이 다른 H′) · R5-B2b precheck 와 run 사이에 생김 · R5-B2c 실행 중 (S0 뒤) 대체 + 기본 index 도
  H′ · R5-B2d 실행 중 대체만 생김 → 게시 = 진짜 부모 대비 E2 정확 · 남의 스테이지 보존 · R5-B2e 대체 없음 + 남의 스테이지 (대조) · R5-B2f 묶인
  대체 ref (packed-refs) · R5-B2g 접붙임 파일 (.git/info/grafts).
- CG-IF1 (판정 · 안내): R5-IF1a 관측 실패 + 기록 쓰기 실패 · R5-IF1b E2 차이 남음 + 기록 쓰기 실패 · R5-IF1c 맞춤 · 관측의 상태 칸 · R5-IF1d 하네스:
  상한에서 끊김 + 바깥 기록 쓰기 실패 · R5-IF1e 하네스: 정상 끝 + 바깥 기록 쓰기 실패 · R5-IF1f 하네스: 로그 해시 누락 (run) · R5-IF1g 같은 것
  (precheck).
- 주 세션이 더한 것 (검토 지적 아님): R5-X1 SSLKEYLOGFILE 이 자식에 넘어감 · R5-X2 서명 임시 파일의 자리 · R5-X3 저장소 자신의 필터 · textconv 설정 ·
  R5-X4 서브모듈 (gitlink — status 가 안쪽 저장소의 git 을 부르고 그쪽 필터가 돈다) · R5-X5 index 의 숨김 표시 (status 가 그 파일의 변경을 말하지
  않는다) · R5-X6 X3 · X4 · X5 의 상태가 실행 중 (S0 뒤) 에 생김 · R5-X7 저장소 자신의 설정이 status 의 비교를 느슨하게 함 (대소문자 · 실행 권한 · 링크) ·
  R5-X8 precheck 의 JSON 을 쓰지 못했는데 rc 0 (파이썬이 스크립트 끝의 출력 실패를 지운다) · R5-X9 물려받은 PYTHON* 이 격리 (-I) 없이 도는 안쪽 파이썬에 닿음
  (PYTHONPYCACHEPREFIX 는 컴파일 결과를 R 밖에 쓰게 한다).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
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
LED = "bms-balancing/docs/LEDGER.md"
SEED = b"seed\n"
KEY_MARK = "KEY-CONTENT-NOT-TO-PRINT"      # 주입한 설정 키의 내용 표지 — 거부 문장 · JSON 에 나오면 안 된다 (진짜 비밀 아님)
#: 정상 컨테이너의 이름 (AA2 의 허용 목록 · 값은 가짜) — 이것만 있으면 통과해야 한다 (대조)
NORMAL_ENV = {"GIT_ASKPASS": "/bin/true", "GIT_EDITOR": "true", "GIT_SSL_CAINFO": "/x/ca.pem", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_COUNT": "3",
              "GIT_CONFIG_KEY_0": "credential.interactive", "GIT_CONFIG_VALUE_0": "false",
              "GIT_CONFIG_KEY_1": "url.https://example.invalid/.insteadOf", "GIT_CONFIG_VALUE_1": "git@example.invalid:",
              "GIT_CONFIG_KEY_2": "url.https://example.invalid/.insteadOf", "GIT_CONFIG_VALUE_2": "ssh://git@example.invalid/"}


def ids(*names):
    def deco(fn):
        fn.ids = names
        return fn
    return deco


def SB(ctx, name, **kw):
    return L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], name, **kw)


def HR(ctx, sb, mode, env=None):
    return L.harness(ctx["H"], sb, mode, env=env)


def full(ctx, sb, env=None):
    rc_p = HR(ctx, sb, "precheck", env=env)
    rc = HR(ctx, sb, "run", env=env)
    return rc_p, rc, L.jload(sb["R"] / "11_after_commit.json") or {}, L.jload(sb["E"] / "STOP.json") or {}


def head(sb) -> str:
    return L.git(sb["repo"], "rev-parse", "HEAD")


def true_diff(sb, a, b) -> list:
    """대체를 끈 (원본 부모 대비) 변경 집합."""
    return L.git(sb["repo"], "--no-replace-objects", "diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-r", a, b).splitlines()


def true_parent(sb, c) -> str:
    return L.git(sb["repo"], "--no-replace-objects", "rev-parse", f"{c}^")


def e2_files(sb) -> list:
    return sorted(str(p.relative_to(sb["repo"])) for p in sb["E"].rglob("*") if p.is_file()) if sb["E"].is_dir() else []


def diag(sb, name="cg.log") -> Path:
    """무해한 임시 진단 파일 (저장소/.git 안 · 5 B) — Codex 의 반례와 같은 자리."""
    f = sb["repo"] / ".git" / name
    f.write_bytes(SEED)
    return f


def same_diag(f: Path) -> bool:
    return f.is_file() and f.read_bytes() == SEED


def pjson(p) -> dict:
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {}
    return d if isinstance(d, dict) else {}


def outer(sb, mode) -> dict:
    return L.jload(sb["cfg"]["outer"] / mode / "outer_return.json") or {}


def runner_err(sb) -> str:
    return L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")


def script(p: Path, body: str) -> Path:
    p.write_text("#!/bin/sh\n" + body, encoding="utf-8")
    p.chmod(0o755)
    return p


# ── CG-B1 — git 이 프로그램을 돌리거나 파일을 쓰는 길 ─────────────────────────────────────

FILE_NAMES = ("GIT_TRACE", "GIT_TRACE_SETUP", "GIT_TRACE2_EVENT")      # v4 에서 실제로 그 파일이 커진다 (§197 재현)


@ids("R5-B1a")
def r5_b1a(ctx):
    res = {}
    for n in FILE_NAMES:
        sb = SB(ctx, "r5b1a")
        f = diag(sb)
        rc = HR(ctx, sb, "precheck", env={n: str(f)})
        err = sb.get("harness_stderr", "")
        res[n] = (rc == 2, not os.path.lexists(sb["sp"]), same_diag(f), n in err, str(f) not in err, f.stat().st_size)
    ctx["case"]("R5-B1a 진단 파일을 가리키는 git 추적 env 셋 각각 → 하네스 precheck 가 첫 쓰기 전에 거부 (rc 2 · SP₀ 0 · stderr 에 이름만 · 값 0) · 진단 "
                "파일의 크기 · 해시 그대로 (CG-B1)", all(all(v[:5]) for v in res.values()),
                f"(rc 2, SP₀ 없음, 파일 그대로, 이름, 값 없음, 크기) {res}")


@ids("R5-B1b")
def r5_b1b(ctx):
    res = {}
    for n in FILE_NAMES:
        sb = SB(ctx, "r5b1b")
        L.pre_outer(sb)
        L.fake_bin(sb)
        f = diag(sb)
        snap = L.snapshot(sb["root"])
        p = L.run_direct(sb, "precheck", env={n: str(f)})
        o = pjson(p)
        res[n] = (p.returncode == 2, o.get("stage") == "start", n in str(o.get("problems")), str(f) not in p.stdout + p.stderr,
                  L.git_log_lines(sb) == [], L.snapshot(sb["root"]) == snap, f.stat().st_size)
    ctx["case"]("R5-B1b 같은 env 셋 각각 → 실행기를 바로 불러도 (precheck) 첫 git 전에 거부 (rc 2 · stdout JSON 하나 · stage start · 이름만) · git 호출 0 · "
                "쓰기 0 (샌드박스 그대로 · 진단 파일 포함) (CG-B1)", all(all(v[:6]) for v in res.values()),
                f"(rc 2, start, 이름, 값 없음, git 0, 그대로, 크기) {res}")


@ids("R5-B1c")
def r5_b1c(ctx):
    """run 모드 — 정상 precheck 뒤에 추적 env 가 생긴 경우 (하네스 · 실행기)."""
    sb = SB(ctx, "r5b1c")
    rc_p = HR(ctx, sb, "precheck")
    f = diag(sb)
    env = {"GIT_TRACE": str(f)}
    snap = L.snapshot(sb["root"])
    p = L.run_direct(sb, "run", env=env)
    o = pjson(p)
    ok_r = p.returncode == 2 and o.get("stage") == "start" and "GIT_TRACE" in str(o.get("problems")) and L.snapshot(sb["root"]) == snap
    rc = HR(ctx, sb, "run", env=env) if ok_r else None
    ok_h = rc == 2 and "GIT_TRACE" in sb.get("harness_stderr", "") and L.snapshot(sb["root"]) == snap
    ctx["case"]("R5-B1c 정상 precheck 뒤 run 에만 추적 env → 실행기 · 하네스 모두 거부 (rc 2) · 샌드박스 전체 그대로 (run 폴더 · R · E2 · 진단 파일 · 커밋 0) (CG-B1)",
                rc_p == 0 and ok_r and ok_h and head(sb) == sb["head0"],
                f"rc_p={rc_p} 실행기 rc={p.returncode} stage={o.get('stage')} 하네스 rc={rc} 진단 {f.stat().st_size} B new={head(sb) != sb['head0']}")


@ids("R5-B1d")
def r5_b1d(ctx):
    """GIT_CONFIG_COUNT · KEY_n · VALUE_n 은 허용 이름이지만, 주입하는 설정 키는 credential.interactive · url.….insteadOf 만 — 나머지는 거부."""
    res = {}
    for i, key in enumerate(("trace2.normalTarget", "include.path", "core.hooksPath", f"url.https://{KEY_MARK}@example.invalid/.pushInsteadOf",
                             "credential.helper", "url.https://example.invalid/.insteadOf\nx", "")):
        sb = SB(ctx, "r5b1d")
        f = diag(sb)
        env = dict(NORMAL_ENV, GIT_CONFIG_KEY_1=key, GIT_CONFIG_VALUE_1=str(f))
        rc = HR(ctx, sb, "precheck", env=env)
        err = sb.get("harness_stderr", "")
        ok = [rc == 2, not os.path.lexists(sb["sp"]), same_diag(f), "GIT_CONFIG_KEY_1" in err, "GIT_CONFIG_KEY_0" not in err, "GIT_CONFIG_KEY_2" not in err]
        if ok[1]:
            L.pre_outer(sb)
            p = L.run_direct(sb, "precheck", env=env)
            o, both = pjson(p), err + p.stdout + p.stderr
            ok += [p.returncode == 2, o.get("stage") == "start", "GIT_CONFIG_KEY_1" in str(o.get("problems")), same_diag(f),
                   KEY_MARK not in both and "normalTarget" not in both and str(f) not in both]
        res[f"{i}"] = ok
    ctx["case"]("R5-B1d 주입한 git 설정 키가 허용 둘 (credential.interactive · url.….insteadOf) 밖 (trace2 · include · hooksPath · pushInsteadOf · helper · 줄바꿈 · "
                "빈 키) → 하네스 · 실행기 모두 거부 (rc 2 · 쓰기 0) · env 이름 (GIT_CONFIG_KEY_1) 만 적고 키의 내용 · 값은 적지 않음 (CG-B1)",
                all(len(v) == 11 and all(v) for v in res.values()), f"{res}")


@ids("R5-B1e")
def r5_b1e(ctx):
    sb = SB(ctx, "r5b1e")
    rc_p, rc, after, stop = full(ctx, sb, env=NORMAL_ENV)
    ctx["case"]("R5-B1e (대조) 정상 컨테이너의 git 이름 (ASKPASS · EDITOR · SSL_CAINFO · TERMINAL_PROMPT · 설정 셋) 만 있으면 precheck · run 모두 rc 0 · ok · "
                "커밋 = E2 (CG-B1 닫힘 조건의 대조군)",
                rc_p == 0 and rc == 0 and after.get("ok") is True and true_diff(sb, sb["head0"], head(sb)) == e2_files(sb) != [],
                f"rc_p={rc_p} rc={rc} stop={stop} problems={str(L.precheck_problems(sb))[:200]} stderr={sb.get('harness_stderr', '')[-200:]!r}")


HOOKS = ("reference-transaction", "post-index-change", "pre-commit", "post-commit", "post-checkout", "pre-auto-gc")


def _hook_dir(d: Path, marks: Path) -> None:
    d.mkdir(parents=True, exist_ok=True)
    for h in HOOKS:
        script(d / h, f"echo {h} \"$1\" >> '{marks}'\nexit 0\n")


@ids("R5-B1f")
def r5_b1f(ctx):
    res = {}
    for how in ("저장소 .git/hooks", "사용자 core.hooksPath"):
        sb = SB(ctx, "r5b1f")
        marks = sb["root"] / "hooks_ran"
        env = None
        if how.startswith("저장소"):
            _hook_dir(sb["repo"] / ".git/hooks", marks)
        else:
            _hook_dir(sb["root"] / "hk", marks)
            env = L.home_with(sb, f"[core]\n\thooksPath = {sb['root'] / 'hk'}\n")
        rc_p, rc, after, stop = full(ctx, sb, env=env)
        ran = sorted({ln.split()[0] for ln in L.read_text(marks).splitlines()})
        res[how] = (rc_p, rc, after.get("ok"), ran, stop.get("reason"))
    ctx["case"]("R5-B1f 훅 (reference-transaction · post-index-change 등 여섯 · 저장소 .git/hooks 와 사용자 설정 core.hooksPath 각각) 이 precheck · run 에서 "
                "하나도 돌지 않음 · rc 0 · ok (CG-B1 · 앞 판의 '훅은 돌지 않는다' 는 틀린 설명이었다)",
                all(v[:4] == (0, 0, True, []) for v in res.values()), f"{res}")


@ids("R5-B1g")
def r5_b1g(ctx):
    res = {}
    for how in ("저장소 설정", "사용자 설정"):
        sb = SB(ctx, "r5b1g")
        mark = sb["root"] / "fsm_ran"
        prog = script(sb["root"] / "fsm.sh", f"echo called >> '{mark}'\nexit 1\n")
        env = None
        if how.startswith("저장소"):
            L.git(sb["repo"], "config", "core.fsmonitor", str(prog))
        else:
            env = L.home_with(sb, f"[core]\n\tfsmonitor = {prog}\n")
        rc_p, rc, after, stop = full(ctx, sb, env=env)
        res[how] = (rc_p, rc, after.get("ok"), len(L.read_text(mark).splitlines()), stop.get("reason"))
    ctx["case"]("R5-B1g core.fsmonitor 프로그램 (저장소 설정 · 사용자 설정 각각) 이 precheck · run 에서 한 번도 돌지 않음 · rc 0 · ok (CG-B1)",
                all(v[:4] == (0, 0, True, 0) for v in res.values()), f"{res}")


@ids("R5-B1h")
def r5_b1h(ctx):
    """사용자 무시 목록 (~/.config/git/ignore · core.excludesFile) 이 보호 경로의 새 파일을 가린다 → v4 precheck 는 문제 0."""
    res = {}
    for how in ("기본 자리", "core.excludesFile"):
        sb = SB(ctx, "r5b1h")
        name = "bms-balancing/scripts/HIDDEN_BY_USER.txt"
        (sb["repo"] / name).write_text("x\n", encoding="utf-8")
        ign = sb["root"] / "ign"
        ign.write_text("HIDDEN_BY_USER.txt\n", encoding="utf-8")
        env = (L.home_with(sb, ignore="HIDDEN_BY_USER.txt\n") if how.startswith("기본") else
               L.home_with(sb, f"[core]\n\texcludesFile = {ign}\n"))
        rc = HR(ctx, sb, "precheck", env=env)
        res[how] = (rc, name in str(L.precheck_problems(sb)))
    ctx["case"]("R5-B1h 사용자 무시 목록 (~/.config/git/ignore · core.excludesFile 각각) 이 보호 경로의 새 파일을 가리지 못한다 → precheck rc 2 · 문제에 그 "
                "파일 (CG-B1 — 사용자 설정을 읽지 않음)", all(v == (2, True) for v in res.values()), f"{res}")


def _all_on(ctx, sb) -> tuple[dict, Path]:
    """실행 · 출력 설정을 모두 켠 사용자 설정 (시험용 HOME) → (env, 표지 폴더). 승인 커밋을 가짜 서명으로 다시 만들어 log.showSignature 의 길도 산다."""
    root, repo, marks = sb["root"], sb["repo"], sb["root"] / "marks"
    marks.mkdir()

    def m(name, body="exit 0\n"):
        return script(root / f"mark_{name}.sh", f"echo ran >> '{marks / name}'\n{body}")
    signer = script(root / "fake_gpg_sign.sh", "cat > /dev/null\nprintf -- '-----BEGIN PGP SIGNATURE-----\\n\\nZmFrZQ==\\n-----END PGP SIGNATURE-----\\n'\n"
                                               "echo '[GNUPG:] SIG_CREATED x' >&2\n")
    L.git(repo, "-c", "gpg.format=openpgp", "-c", f"gpg.program={signer}", "-c", "user.signingkey=x",     # 진짜 서명 도구를 부르지 않는다
          "commit", "-q", "--amend", "--no-edit", "-S")
    sb["head0"] = head(sb)
    _hook_dir(root / "hk", marks / "hooks")
    pager = m("pager", "cat\n")
    cfg = ("[trace2]\n" + "".join(f"\t{n}Target = {marks / ('trace2_' + n)}\n" for n in ("normal", "perf", "event"))
           + f"[core]\n\thooksPath = {root / 'hk'}\n\tfsmonitor = {m('fsmonitor', 'exit 1' + chr(10))}\n\tpager = {pager}\n\teditor = {m('editor')}\n"
             f"\tsshCommand = {m('ssh')}\n\taskPass = {m('askpass')}\n\talternateRefsCommand = {m('altrefs')}\n\tautocrlf = input\n"
           + f"[filter \"zz\"]\n\tclean = {m('filter_clean', 'cat' + chr(10))}\n\tsmudge = {m('filter_smudge', 'cat' + chr(10))}\n\trequired = true\n"
           + f"[diff]\n\texternal = {m('extdiff')}\n[diff \"zz\"]\n\ttextconv = {m('textconv', 'cat ' + chr(34) + '$1' + chr(34) + chr(10))}\n\tcommand = {m('extdiff2')}\n"
           + f"[log]\n\tshowSignature = true\n[gpg]\n\tprogram = {m('gpg')}\n"
           + "[pager]\n" + "".join(f"\t{c} = {pager}\n" for c in ("log", "show", "status", "diff", "config"))
           + f"[credential]\n\thelper = {m('credential')}\n[gc]\n\tauto = 1\n")
    return L.home_with(sb, cfg, attributes="* filter=zz diff=zz\n"), marks


@ids("R5-B1i", "R5-B1j")
def r5_b1i(ctx):
    sb = SB(ctx, "r5b1i")
    env, marks = _all_on(ctx, sb)
    root, repo, base = sb["root"], sb["repo"], sb["head0"]
    br = L.git(repo, "symbolic-ref", "HEAD")
    # 표지 확인 — 시험이 켠 설정이 살아 있는가 (진짜 git 으로 사본 저장소에서 한 번씩 · 없으면 이 시험은 아무것도 보지 않는다)
    live = _live_routes(sb, env, marks)
    s0 = L.tree_state(root)
    rc_p = HR(ctx, sb, "precheck", env=env)
    s1 = L.tree_state(root)
    rc = HR(ctx, sb, "run", env=env)
    s2 = L.tree_state(root)
    after = L.jload(sb["R"] / "11_after_commit.json") or {}
    stop = L.jload(sb["E"] / "STOP.json") or {}
    ran = sorted(p.name for p in marks.iterdir())
    ctx["case"]("R5-B1i 실행 · 출력 설정을 모두 켠 사용자 설정 (trace2 셋 · 훅 · fsmonitor · 필터 · textconv · 서명 확인 · 페이저 · 바깥 diff …) 으로 precheck + "
                "run → rc 0 · ok · 돌거나 쓴 것 0 (켠 설정이 산 것은 따로 확인) (CG-B1)",
                {"filter_clean", "textconv", "gpg", "hooks", "fsmonitor", "trace2_normal", "trace2_perf", "trace2_event"} <= set(live)
                and rc_p == 0 and rc == 0 and after.get("ok") is True and ran == [],
                f"live={live} rc_p={rc_p} rc={rc} ran={ran} stop={stop} problems={str(L.precheck_problems(sb))[:200]}")
    new = head(sb)
    d1, d2 = L.tree_changes(s0, s1), L.tree_changes(s1, s2)
    want1 = {"sp", "sp/c4env18r_outer", *(f"sp/c4env18r_outer/precheck{x}" for x in ("", "/outer_return.json", "/stderr.log", "/stdout.log"))}
    objs = L.git(repo, "rev-list", "--objects", "--no-object-names", f"{base}..HEAD").split() if new != base else []
    e_files = {f"repo/{x}" for x in e2_files(sb)}
    e_dirs = {"repo/" + str(p.relative_to(repo)) for p in (sb["E"], *sb["E"].rglob("*")) if p.is_dir()} if sb["E"].is_dir() else set()
    allowed = lambda x: (x == "sp/reil_env18" or x.startswith(("sp/reil_env18/", "sp/c4env18r_outer/run")) or x in e_files or x in e_dirs)  # noqa: E731
    rest = [x for x in d2["added"] if not allowed(x)]
    want_obj = {f"repo/.git/objects/{o[:2]}/{o[2:]}" for o in objs}
    got_obj = {x for x in rest if d2_kind(s2, x) == "file"}
    want_chg = {"repo/.git/index", "repo/.git/logs/HEAD", f"repo/.git/logs/{br}", f"repo/.git/{br}"}
    ctx["case"]("R5-B1j 같은 샌드박스의 바뀐 파일 전수 대조 (.git 포함) — precheck: 생김 = SP₀ · 출력 폴더 · precheck 셋뿐 · 바뀜 0 / run: 바뀜 = 기본 index · 가지 "
                "ref · 그 기록 둘뿐 · 없어짐 0 · 생김 = E2 · R · run 출력 · 새 커밋이 닿는 객체와 정확히 같은 객체 파일뿐 (CG-B1)",
                new != base and set(d1["added"]) == want1 and d1["removed"] == [] and d1["changed"] == [] and d2["removed"] == []
                and set(d2["changed"]) == want_chg and got_obj == want_obj and all(d2_kind(s2, x) == "dir" and x.startswith("repo/.git/objects/")
                                                                                    for x in rest if x not in got_obj)
                and true_diff(sb, base, new) == e2_files(sb),
                f"precheck +{sorted(set(d1['added']) - want1)[:4]} ~{d1['changed'][:4]} / run ~{sorted(set(d2['changed']) ^ want_chg)[:6]} "
                f"-{d2['removed'][:3]} 객체 {len(got_obj)}/{len(want_obj)} 그 밖 {sorted(got_obj - want_obj)[:4]}")


def d2_kind(state: dict, path: str) -> str:
    return (state.get(path) or ("?",))[0]


def _live_routes(sb, env, marks) -> list:
    """켠 설정이 정말 사는가 — 같은 HOME 으로 진짜 git 을 사본 저장소에서 한 번씩 부르고 생긴 표지를 적은 뒤 지운다 (시험 대상과 무관)."""
    import shutil
    import subprocess
    cp = sb["root"] / "live_copy"
    shutil.copytree(sb["repo"], cp, symlinks=True)
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "XDG_CONFIG_HOME"}
    e["HOME"] = env["HOME"]

    def g(*a):
        subprocess.run(["git", "-C", str(cp), *a], capture_output=True, env=e)
    (cp / "live.txt").write_text("x\n", encoding="utf-8")
    g("add", "live.txt")
    g("status", "--porcelain=v1")
    g("log", "--format=%H", "-Sc4env-rebuild-approval", "--", LED)
    g("update-ref", "refs/heads/live", "HEAD")
    live = sorted(p.name for p in marks.iterdir())
    for p in marks.iterdir():
        p.unlink()
    shutil.rmtree(cp)
    return live


# ── CG-B2 — 대체 객체 · 접붙임 ──────────────────────────────────────────────────────────

ALT_CODE = ("import subprocess\n"
            "def G(*a, i=None):\n"
            "    return subprocess.run(['/usr/bin/git', '-C', {repo!r}, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', *a], input=i,\n"
            "                          capture_output=True, text=True, check=True).stdout.strip()\n"
            "H = {h!r}\n"
            "def alt(stage):\n"
            "    '''H 를 원장 한 줄이 더 있는 H′ 로 바꿔 읽게 한다. stage = True 면 작업트리 · 기본 index 도 H′ 와 같게.'''\n"
            "    p = {repo!r} + '/' + {led!r}\n"
            "    old = open(p, 'rb').read()\n"
            "    open(p, 'ab').write('\\n(일반 설명 한 줄 · 원래 H 에는 없음)\\n'.encode())\n"
            "    G('add', {led!r})\n"
            "    t = G('write-tree')\n"
            "    if not stage:\n"
            "        open(p, 'wb').write(old)\n"
            "        G('add', {led!r})\n"
            "    G('replace', H, G('commit-tree', t, '-p', G('rev-parse', H + '^'), '-m', 'alt'))\n")


def alt_code(sb, stage: bool) -> str:
    return ALT_CODE.format(repo=str(sb["repo"]), h=sb["head0"], led=LED) + f"alt({stage})\n"


def _alt_now(sb, stage: bool) -> None:
    exec(compile(alt_code(sb, stage), "alt", "exec"), {"__name__": "alt"})     # noqa: S102 — 이 파일의 글자 그대로 (샌드박스 저장소에서만)


def _step(sb, sid: str, code: str) -> None:
    L.edit_plan(sb, lambda p: p.update({"groups": [(gn, al, [(k[0], [L.PY, "-I", "-c", code] if k[0] == sid else k[1], k[2], k[3]) for k in kids])
                                                   for gn, al, kids in p["groups"]]}))


@ids("R5-B2a")
def r5_b2a(ctx):
    sb = SB(ctx, "r5b2a")
    _alt_now(sb, True)
    rc_p = HR(ctx, sb, "precheck")
    probs = str(L.precheck_problems(sb))
    rc = HR(ctx, sb, "run")
    new = head(sb)
    out = [x for x in true_diff(sb, sb["head0"], new) if not x.startswith(L.E_NEW)] if new != sb["head0"] else []
    ctx["case"]("R5-B2a 시작 전에 HEAD 를 바꿔 읽게 하는 대체 ref (원장 한 줄이 다름 · 작업트리 · index 도 같음) → precheck 거부 (rc 2 · 문제에 refs/replace) · run 도 "
                "rc 2 · R · E2 0 · 게시 0 (CG-B2)",
                rc_p == 2 and "refs/replace/" in probs and rc == 2 and new == sb["head0"] and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
                f"rc_p={rc_p} rc={rc} 게시={new != sb['head0']} E2 밖 진짜 차이={out} problems={probs[:200]}")


@ids("R5-B2b")
def r5_b2b(ctx):
    sb = SB(ctx, "r5b2b")
    rc_p = HR(ctx, sb, "precheck")
    _alt_now(sb, True)
    rc = HR(ctx, sb, "run")
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
    new = head(sb)
    ctx["case"]("R5-B2b 정상 precheck 뒤 · run 전에 대체 ref (index 도 같음) → S0 이 거부 (rc 2 · refs/replace) · R · E2 0 · 게시 0 (CG-B2)",
                rc_p == 0 and rc == 2 and "refs/replace/" in out and new == sb["head0"] and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
                f"rc_p={rc_p} rc={rc} 게시={new != sb['head0']} out={out[-200:]!r}")


@ids("R5-B2c")
def r5_b2c(ctx):
    sb = SB(ctx, "r5b2c")
    _step(sb, "06_install_test", alt_code(sb, True))
    rc_p, rc, after, stop = full(ctx, sb)
    new = head(sb)
    out = [x for x in true_diff(sb, sb["head0"], new) if not x.startswith(L.E_NEW)] if new != sb["head0"] else []
    ctx["case"]("R5-B2c 실행 중 (S0 뒤) 대체 ref 가 생기고 기본 index 도 그 내용으로 스테이지됨 → 원본 부모로 보아 범위 밖 스테이지로 멈춤 (게시 0 · 첫 원인 S10) · "
                "그 스테이지는 그대로 (CG-B2)",
                rc_p == 0 and rc == 1 and new == sb["head0"] and stop.get("step") == "S10" and "범위 밖 스테이지" in stop.get("reason", "")
                and L.git(sb["repo"], "--no-replace-objects", "diff", "--cached", "--name-only") == LED,
                f"rc_p={rc_p} rc={rc} 게시={new != sb['head0']} E2 밖 진짜 차이={out} ok={after.get('ok')} stop={stop}")


FOREIGN = "notes_foreign.txt"


def foreign_git_body(sb) -> str:
    """가짜 git — write-tree 바로 앞에 남이 기본 index 에 E2 밖 파일을 스테이지한다 (시험 T86 과 같은 꼴 · 한 번)."""
    once = sb["root"] / "foreign.once"
    return (f"case \"$*\" in\n  *\" write-tree\"*) if [ ! -e '{once}' ]; then : > '{once}'; echo n > '{sb['repo']}/{FOREIGN}'; "
            f"env -u GIT_INDEX_FILE /usr/bin/git -C '{sb['repo']}' add {FOREIGN}; fi ;;\nesac\n")


@ids("R5-B2d", "R5-B2e")
def r5_b2d(ctx):
    for cid, label, with_alt in (("R5-B2d", "실행 중 (S0 뒤) 대체 ref 만 생김 (index · 작업트리는 그대로)", True), ("R5-B2e", "(대조) 대체 없음", False)):
        sb = SB(ctx, "r5b2d")
        if with_alt:
            _step(sb, "06_install_test", alt_code(sb, False))
        L.fake_bin(sb, git_body=foreign_git_body(sb))
        rc_p, rc, after, stop = full(ctx, sb)
        new = head(sb)
        moved = new != sb["head0"]
        diff = true_diff(sb, sb["head0"], new) if moved else []
        staged = L.git(sb["repo"], "--no-replace-objects", "diff", "--cached", "--name-only").splitlines()
        has_alt = bool(L.git(sb["repo"], "for-each-ref", "--format=%(refname)", "refs/replace/"))
        ctx["case"](f"{cid} {label} + 남이 E2 밖 파일을 스테이지 → 게시 = 원본 부모 대비 정확히 E2 · 부모 = 원래 HEAD · 남의 스테이지 그대로 · ok · rc 0 (CG-B2)",
                    rc_p == 0 and rc == 0 and after.get("ok") is True and moved and has_alt == with_alt and true_parent(sb, new) == sb["head0"]
                    and diff == e2_files(sb) != [] and staged == [FOREIGN],
                    f"rc_p={rc_p} rc={rc} 게시={moved} 대체={has_alt} 진짜 차이={len(diff)} E2={len(e2_files(sb))} 스테이지={staged[:3]} stop={stop}")


@ids("R5-B2f", "R5-B2g")
def r5_b2f(ctx):
    for cid, label, needle in (("R5-B2f", "묶인 대체 ref (packed-refs 에만 · 지금 HEAD 와 무관한 커밋)", "refs/replace/"),
                               ("R5-B2g", "접붙임 파일 (.git/info/grafts · 진짜 부모 그대로 적음)", "info/grafts")):
        sb = SB(ctx, "r5b2f")
        repo, h = sb["repo"], sb["head0"]
        par = L.git(repo, "rev-parse", f"{h}^")
        if cid == "R5-B2f":
            t = L.git(repo, "rev-parse", f"{h}^{{tree}}")
            a, b = (L.git(repo, "commit-tree", t, "-m", m) for m in ("unrelated a", "unrelated b"))
            L.git(repo, "replace", a, b)
            L.git(repo, "pack-refs", "--all")
            planted = not any((repo / ".git/refs/replace").rglob("*")) if (repo / ".git/refs/replace").is_dir() else True
        else:
            (repo / ".git/info").mkdir(exist_ok=True)
            (repo / ".git/info/grafts").write_text(f"{h} {par}\n", encoding="utf-8")
            planted = True
        rc = HR(ctx, sb, "precheck")
        probs = str(L.precheck_problems(sb))
        ctx["case"](f"{cid} {label} → precheck 거부 (rc 2 · 문제에 {needle}) (CG-B2)", planted and rc == 2 and needle in probs,
                    f"planted={planted} rc={rc} problems={probs[:240]}")


# ── CG-IF1 — 맞춤 · 관측의 판정과 비정상 끝의 안내 ─────────────────────────────────────

OPEN_FAIL = ("import os as _q\n_ro = _q.open\n"
             "def _op(path, flags, mode=0o777, *, dir_fd=None):\n"
             "    if isinstance(path, str) and path == {name!r} and flags & _q.O_CREAT:\n        raise OSError(28, 'No space left on device')\n"
             "    return _ro(path, flags, mode, dir_fd=dir_fd)\n_q.open = _op\n")


def _s10_line(sb) -> str:
    ls = [ln for ln in runner_err(sb).splitlines() if "S10 의 기록 쓰기가 예외로" in ln]
    return ls[-1] if ls else ""


def _obs_sandbox(ctx, name: str, how: str, write_fail: bool) -> tuple[dict, Path]:
    """how = "실패" (게시 뒤 관측 diff --cached 가 rc 1) · "잔류" (맞춤 뒤 기본 index 에서 E2 파일 둘을 뺌 → 관측이 E2 차이 2 를 봄)."""
    sb = SB(ctx, name)
    ur = sb["root"] / "ur.done"
    g = f"env -u GIT_INDEX_FILE /usr/bin/git -C '{sb['repo']}'"
    body = (f"case \"$*\" in\n  *\" update-ref \"*) /usr/bin/git \"$@\"; r=$?; : > '{ur}'; exit $r ;;\n"
            + (f"  *\" diff --cached --name-only --no-renames -z\") if [ -e '{ur}' ]; then echo boom >&2; exit 1; fi ;;\n" if how == "실패" else
               f"  *\" reset \"*) /usr/bin/git \"$@\"; r=$?; {g} update-index --force-remove {L.E_NEW}/00_runner.py {L.E_NEW}/00_harness.py; exit $r ;;\n")
            + "esac\n")
    d = L.fake_bin(sb, git_body=body)
    if write_fail:
        (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + OPEN_FAIL.format(name="11_after_commit.json")), encoding="utf-8")
    return sb, ur


@ids("R5-IF1a", "R5-IF1b")
def r5_if1a(ctx):
    for cid, how, need in (("R5-IF1a", "실패", "관측하지 못함"), ("R5-IF1b", "잔류", "E2 차이 2 건")):
        sb, ur = _obs_sandbox(ctx, "r5if1a", how, True)
        rc_p, rc, after, _ = full(ctx, sb)
        line, new = _s10_line(sb), head(sb)
        ctx["case"](f"{cid} 게시 · 맞춤 명령 성공 뒤 관측 {how} + 11_after_commit.json 쓰기 실패 → stderr 한 줄이 '맞춤 끝남' · '차이 0' 이라 적지 않고 '{need}' · "
                    "손 확인 명령 · push 보류를 적음 · 새 sha · rc 1 (CG-IF1)",
                    rc_p == 0 and rc == 1 and ur.exists() and after == {} and new != sb["head0"] and new in line and "게시됐다" in line
                    and need in line and "맞춤 끝남" not in line and "차이 0" not in line and "git diff --cached" in line and "push" in line,
                    f"rc_p={rc_p} rc={rc} 게시={new != sb['head0']} line={line[:420]!r}")


@ids("R5-IF1c")
def r5_if1c(ctx):
    """기록이 남은 때에도 '맞춤 명령' 과 '관측' 이 다른 칸이고, 관측을 못 하면 차이 수가 null 이다 (0 이 아니다)."""
    res = {}
    for how in ("정상", "실패", "잔류"):
        if how == "정상":
            sb = SB(ctx, "r5if1c")
        else:
            sb, _ = _obs_sandbox(ctx, "r5if1c", how, False)
        _, rc, after, stop = full(ctx, sb)
        c = after.get("commit") or {}
        res[how] = (rc, c.get("real_index_reset", "칸 없음"), c.get("real_index_e2_left", "칸 없음"), "맞춤은 끝났다" in stop.get("reason", ""))
    ctx["case"]("R5-IF1c 11_after_commit.json 이 맞춤 명령 (real_index_reset) 과 관측한 E2 차이 수 (real_index_e2_left) 를 따로 적음 — 정상 (참 · 0) · 관측 실패 "
                "(참 · null) · 잔류 (참 · 2) · 첫 원인에 '맞춤은 끝났다' 없음 (CG-IF1)",
                res == {"정상": (0, True, 0, False), "실패": (1, True, None, False), "잔류": (1, True, 2, False)}, f"(rc, 명령, 차이 수, '끝났다') {res}")


def _outer_write_fails(H):
    real = H.write_new

    def boom(dir_fd, name, data):
        if name == "outer_return.json":
            raise OSError(28, "No space left on device")
        return real(dir_fd, name, data)
    H.write_new = boom
    return real


def _hr_catch(ctx, sb, mode, fail: bool):
    H, real = ctx["H"], None
    if fail:
        real = _outer_write_fails(H)
    try:
        return HR(ctx, sb, mode)
    except BaseException as exc:          # noqa: BLE001 — v4 는 여기서 예외로 끝난다 (안내 전)
        return f"예외 {type(exc).__name__}"
    finally:
        if real is not None:
            H.write_new = real


@ids("R5-IF1d", "R5-IF1e")
def r5_if1d(ctx):
    for cid, label, fake, lim, want_rc in (
            ("R5-IF1d", "run 이 상한에서 끊김 + 바깥 기록 (outer_return.json) 쓰기 실패", "import time\ntime.sleep(60)\n", 2.0, 124),
            ("R5-IF1e", "run 의 실행기는 rc 0 + 바깥 기록 쓰기 실패", "print('fake ok')\n", 60.0, 1)):
        sb = SB(ctx, "r5if1d", fake_runner=fake, harness_limit=lim)
        L.pre_outer(sb)
        rc = _hr_catch(ctx, sb, "run", True)
        err = sb.get("harness_stderr", "")
        ctx["case"](f"{cid} 하네스: {label} → rc {want_rc} (0 아님 · 예외로 빠져나가지 않음) · stderr 에 쓰기 실패 사유 · 손 확인 안내 (게시 상태 · 가지 · 기본 index · "
                    "E2) · push 보류 (CG-IF1)",
                    rc == want_rc and "outer_return.json" in err and "No space left" in err
                    and all(w in err for w in ("게시 상태", "가지", "기본 index", "E2", "손으로", "push")),
                    f"rc={rc} stderr={err[-300:]!r}")


@ids("R5-IF1f", "R5-IF1g")
def r5_if1f(ctx):
    """실행기가 끝난 뒤 하네스가 로그를 다시 읽지 못한다 (해시 null) — v4 는 rc 0 · 안내 없음."""
    for cid, mode in (("R5-IF1f", "run"), ("R5-IF1g", "precheck")):
        sb = SB(ctx, "r5if1f", fake_runner="import os, sys\nos.unlink(os.readlink('/proc/self/fd/1'))\nprint('gone')\n")
        if mode == "run":
            L.pre_outer(sb)
        rc = HR(ctx, sb, mode)
        o, err = outer(sb, mode), sb.get("harness_stderr", "")
        note = o.get("manual_check")
        manual = (bool(note) and "push" in str(note) and "손으로" in err and "push" in err) if mode == "run" else note is None
        ctx["case"](f"{cid} 하네스 {mode}: 실행기 rc 0 이지만 stdout.log 의 해시를 얻지 못함 → rc 1 (0 아님) · 바깥 기록에 rc 1 · 해시 null"
                    + (" · 손 확인 안내 · push 보류 (기록 · stderr)" if mode == "run" else " (precheck 는 게시가 없어 손 확인 안내 없음)") + " (CG-IF1)",
                    rc == 1 and o.get("rc") == 1 and o.get("rc_runner") == 0 and (o.get("stdout") or {"sha256": 0}).get("sha256") is None and manual,
                    f"rc={rc} 기록 rc={o.get('rc')} runner={o.get('rc_runner')} stdout={o.get('stdout')} manual={str(note)[:80]!r} stderr={err[-160:]!r}")


# ── 주 세션이 더한 것 (검토 지적 아님) ─────────────────────────────────────────────────

@ids("R5-X1")
def r5_x1(ctx):
    sb = SB(ctx, "r5x1")
    f = sb["root"] / "tls_keys.log"
    L.edit_plan(sb, lambda p: p["environ"].update({"SSLKEYLOGFILE": str(f)}))
    rc_p, rc, _, _ = full(ctx, sb)
    s2 = L.read_text(sb["E"] / "02_download_science.stdout.log")
    meta = (L.jload(sb["E"] / "02_download_science.meta.json") or {}).get("env") or {}
    ctx["case"]("R5-X1 SSLKEYLOGFILE (TLS 키를 파일에 쓰게 하는 이름) 은 자식 (pip) 에 넘어가지 않는다 · 뺀 이름을 기록 (이름만 · 값 0) (주 세션이 더함)",
                rc_p == 0 and rc == 0 and "'PATH'" in s2 and "'SSLKEYLOGFILE'" not in s2 and meta.get("removed_log_names") == ["SSLKEYLOGFILE"]
                and "SSLKEYLOGFILE" not in (meta.get("names_passed") or []) and str(f) not in json.dumps(meta),
                f"rc_p={rc_p} rc={rc} passed={'SSLKEYLOGFILE' in (meta.get('names_passed') or [])} removed={meta.get('removed_log_names')}")


@ids("R5-X2")
def r5_x2(ctx):
    """서명할 때 git 이 만드는 임시 파일의 자리 — 소유한 R/tmp (v4 는 실행기의 TMPDIR 또는 /tmp)."""
    sb = SB(ctx, "r5x2")
    log, other = sb["root"] / "sign_dir.log", sb["root"] / "other_tmp"
    other.mkdir()
    signer = script(sb["root"] / "fake_ssh_sign.sh",
                    f"for last; do :; done\ndirname \"$last\" >> '{log}'\n"
                    "printf -- '-----BEGIN SSH SIGNATURE-----\\nU1NIU0lHZmFrZQ==\\n-----END SSH SIGNATURE-----\\n' > \"$last.sig\"\nexit 0\n")
    L.git(sb["repo"], "config", "--unset", "commit.gpgsign")                       # 서명 설정은 사용자 설정 (시험용 HOME) 에서만 온다
    env = L.home_with(sb, f"[commit]\n\tgpgsign = true\n[gpg]\n\tformat = ssh\n[gpg \"ssh\"]\n\tprogram = {signer}\n[user]\n\tsigningkey = {sb['root'] / 'nokey'}\n")
    rc_p, rc, after, stop = full(ctx, sb, env=dict(env, TMPDIR=str(other)))
    dirs = sorted(set(L.read_text(log).split()))
    obj = L.git(sb["repo"], "cat-file", "-p", "HEAD", check=False)
    tmp = sorted(os.listdir(sb["R"] / "tmp")) if (sb["R"] / "tmp").is_dir() else None
    ctx["case"]("R5-X2 사용자 설정의 서명은 그대로 되고 (커밋에 gpgsig · signed 참) 서명 임시 파일은 소유한 R/tmp 에만 생겼다가 없어짐 (R/tmp 에 남는 것 = 격리 index "
                "하나 · 다른 TMPDIR 0) (주 세션이 더함)",
                rc_p == 0 and rc == 0 and (after.get("commit") or {}).get("signed") is True and "gpgsig -----BEGIN SSH SIGNATURE-----" in obj
                and dirs == [str(sb["R"] / "tmp")] and tmp == ["s10_index"] and os.listdir(other) == [],
                f"rc_p={rc_p} rc={rc} signed={(after.get('commit') or {}).get('signed')} dirs={dirs} R/tmp={tmp} stop={stop}")


@ids("R5-X3")
def r5_x3(ctx):
    """저장소 자신의 설정 (.git/config) 이 파일 내용을 거르는 프로그램을 부르게 함 — 인자로 끌 수 없으므로 status 앞에서 시작을 거부한다."""
    res = {}
    for key in ("filter.zz.clean", "filter.zz.process", "diff.zz.textconv"):
        sb = SB(ctx, "r5x3")
        mark = sb["root"] / "ran"
        prog = script(sb["root"] / "prog.sh", f"echo ran >> '{mark}'\ncat ${{1:+\"$1\"}}\n")
        L.git(sb["repo"], "config", key, str(prog))
        (sb["repo"] / ".git/info").mkdir(exist_ok=True)
        (sb["repo"] / ".git/info/attributes").write_text("* filter=zz diff=zz\n", encoding="utf-8")
        led = sb["repo"] / LED
        os.utime(led, (1, 1))                                                     # index 의 시각과 어긋나 status 가 내용을 다시 읽는다 (필터가 살 자리)
        rc = HR(ctx, sb, "precheck")
        probs = str(L.precheck_problems(sb))
        res[key] = (rc, key in probs, mark.exists(), str(prog) not in probs)
    ctx["case"]("R5-X3 저장소 자신의 필터 · textconv 설정 (.git/config + .git/info/attributes) 이 있으면 precheck 가 그 이름을 적고 거부 (rc 2 · 값은 적지 않음) · "
                "그 프로그램은 한 번도 돌지 않음 (주 세션이 더함)", all(v == (2, True, False, True) for v in res.values()), f"(rc, 이름, 돎, 값 없음) {res}")



PROT = "bms-balancing/protA/a.txt"          # 보호 폴더의 파일 (sha 를 따로 고정하지 않는다 — 작업트리 변경은 status 로만 본다)
#: 저장소 상태 하나를 만드는 코드 — 시작 전 (시험이 바로) · 실행 중 (S6 자식이) 둘 다 이 글자 그대로 쓴다
STATE_CODE = """import os, subprocess
from pathlib import Path
repo, prog = Path({repo!r}), {prog!r}
def G(at, *a):
    subprocess.run(['/usr/bin/git', '-C', str(at), '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', '-c', 'commit.gpgsign=false', *a],
                   capture_output=True, check=True)
def use_filter(at, f):
    G(at, 'config', 'filter.zz.clean', prog)
    (at / '.git/info').mkdir(exist_ok=True)
    (at / '.git/info/attributes').write_text('* filter=zz\\n')
    os.utime(f, (1, 1))
def config():
    use_filter(repo, repo / {led!r})
def submodule(commit):
    sub = repo / 'inner_sub'
    sub.mkdir()
    (sub / 'f').write_text('x\\n')
    G(sub, 'init', '-q')
    G(sub, 'add', 'f')
    G(sub, 'commit', '-q', '-m', 's')
    G(repo, '-c', 'advice.addEmbeddedRepo=false', 'add', 'inner_sub')
    if commit:
        G(repo, 'commit', '-q', '-m', 'gitlink')
    use_filter(sub, sub / 'f')
def hide(flag):
    G(repo, 'update-index', flag, {prot!r})
    with open(repo / {prot!r}, 'a') as h:
        h.write('changed but hidden\\n')
"""


def state_code(sb, call: str) -> tuple[str, Path]:
    mark = sb["root"] / "ran"
    prog = script(sb["root"] / "prog.sh", f"echo ran >> '{mark}'\ncat\n")
    return STATE_CODE.format(repo=str(sb["repo"]), prog=str(prog), led=LED, prot=PROT) + call + "\n", mark


def _state_now(sb, call: str) -> Path:
    code, mark = state_code(sb, call)
    exec(compile(code, "state", "exec"), {"__name__": "state"})                # noqa: S102 — 이 파일의 글자 그대로 (샌드박스 저장소에서만)
    return mark


@ids("R5-X4")
def r5_x4(ctx):
    """커밋된 서브모듈 — status 는 안쪽 저장소의 git 을 따로 부르고, 그쪽 설정의 필터는 바깥에서 준 인자로 꺼지지 않는다."""
    sb = SB(ctx, "r5x4")
    mark = _state_now(sb, "submodule(True)")
    snap = L.snapshot(sb["repo"])
    rc = HR(ctx, sb, "precheck")
    probs = str(L.precheck_problems(sb))
    ctx["case"]("R5-X4 저장소에 서브모듈 (gitlink) 이 있으면 precheck 가 수와 경로를 적고 거부 (rc 2) · 안쪽 저장소 설정의 필터 프로그램은 한 번도 돌지 않음 · 저장소 "
                "그대로 (주 세션이 더함)", rc == 2 and "서브모듈" in probs and "inner_sub" in probs and not mark.exists() and L.snapshot(sb["repo"]) == snap,
                f"rc={rc} 돎={mark.exists()} problems={probs[:240]}")


@ids("R5-X5")
def r5_x5(ctx):
    """index 의 숨김 표시 — status 는 표시된 파일의 작업트리 변경을 말하지 않는다 (보호 폴더의 바뀐 파일을 못 본다)."""
    res = {}
    for flag in ("--assume-unchanged", "--skip-worktree"):
        sb = SB(ctx, "r5x5")
        _state_now(sb, f"hide({flag!r})")
        silent = L.git(sb["repo"], "status", "--porcelain=v1", "--untracked-files=all", "--", PROT) == ""      # 시험의 전제: git 은 말하지 않는다
        rc = HR(ctx, sb, "precheck")
        probs = str(L.precheck_problems(sb))
        res[flag] = (rc, silent, "index 의 숨김" in probs and PROT in probs)
    ctx["case"]("R5-X5 보호 폴더의 파일이 바뀌었는데 index 의 숨김 표시 (assume-unchanged · skip-worktree 각각) 로 status 가 말하지 않음 → precheck 가 표시의 수와 "
                "경로를 적고 거부 (rc 2) (주 세션이 더함)", all(v == (2, True, True) for v in res.values()), f"(rc, status 조용함, 문제에 있음) {res}")


@ids("R5-X6")
def r5_x6(ctx):
    """X3 · X4 · X5 의 상태가 실행 중 (S0 뒤 · S6 자식이 만든다) 에 생김 — S10 의 status 앞에서 다시 본다."""
    res = {}
    for call, needle in (("config()", "filter.zz.clean"), ("submodule(False)", "서브모듈"), ("hide('--assume-unchanged')", "index 의 숨김")):
        sb = SB(ctx, "r5x6")
        code, mark = state_code(sb, call)
        _step(sb, "06_install_test", code)
        rc_p, rc, after, stop = full(ctx, sb)
        res[needle] = (rc_p, rc, stop.get("step"), needle in stop.get("reason", ""), mark.exists(), head(sb) != sb["head0"], after.get("ok"))
    ctx["case"]("R5-X6 실행 중 (S0 뒤) 에 저장소 자신의 필터 설정 · 서브모듈 · 숨김 표시 (바뀐 보호 파일) 가 생김 → S10 이 status 앞에서 멈춤 (rc 1 · 첫 원인 S10 에 "
                "이름) · 프로그램 0 · 게시 0 (주 세션이 더함)", all(v == (0, 1, "S10", True, False, False, False) for v in res.values()),
                f"(rc_p, rc, 멈춘 단계, 원인에 이름, 돎, 게시, ok) {res}")


@ids("R5-X7")
def r5_x7(ctx):
    """저장소 자신의 설정이 status 의 비교를 느슨하게 함 — 보통 git 은 보호 폴더의 바뀐 것을 말하지 않는다. 인자로 고정할 수 있으니 거부하지 않고 고정한다:
    바뀐 것이 있으면 그대로 말하고, 설정만 있고 바뀐 것이 없으면 통과한다 (대조)."""
    protA, res = "bms-balancing/protA", {}
    loose = {"core.ignoreCase": ("true", "A.TXT", lambda d: (d / "A.TXT").write_bytes(b"new file\n")),
             "core.fileMode": ("false", "a.txt", lambda d: os.chmod(d / "a.txt", 0o755)),
             "core.symlinks": ("false", "lnk", lambda d: (os.unlink(d / "lnk"), (d / "lnk").write_bytes(b"a.txt")))}
    for key, (value, name, change) in loose.items():
        sb = SB(ctx, "r5x7", link=True)
        L.git(sb["repo"], "config", key, value)
        change(sb["repo"] / protA)
        silent = L.git(sb["repo"], "status", "--porcelain=v1", "--untracked-files=all", "--", protA) == ""       # 시험의 전제: git 은 말하지 않는다
        rc = HR(ctx, sb, "precheck")
        probs = str(L.precheck_problems(sb))
        res[key] = (rc, silent, "보호 경로 작업트리 변경" in probs and f"{protA}/{name}" in probs)
    sb = SB(ctx, "r5x7", link=True)
    for key, (value, _, _) in loose.items():
        L.git(sb["repo"], "config", key, value)
    rc_same = HR(ctx, sb, "precheck")
    ctx["case"]("R5-X7 저장소 자신의 설정이 status 의 비교를 느슨하게 함 (대소문자만 다른 새 파일 · 실행 권한 · 링크가 파일로 — 각각) → 그래도 보호 폴더의 바뀐 것을 "
                "적고 거부 (rc 2) · 설정만 있고 바뀐 것이 없으면 통과 (rc 0) (주 세션이 더함)",
                all(v == (2, True, True) for v in res.values()) and rc_same == 0, f"(rc, status 조용함, 문제에 있음) {res} · 설정만 rc={rc_same}")


@ids("R5-X8")
def r5_x8(ctx):
    """precheck 의 JSON 을 쓰지 못함 (출력 자리가 꽉 참 · /dev/full). 파이썬 3.11 은 스크립트 본문이 끝날 때 난 출력 실패를 지운다 — 출력이 4,097–8,191 B 면
    두 번째 내보내기에는 남은 것이 없어 rc 도 그대로 0 이다 (더 짧으면 120 · 더 길면 print 가 바로 예외). 그러면 기록 (stdout.log) 은 비어 있는데 '문제 0' 이다."""
    sb = SB(ctx, "r5x8")
    L.pre_outer(sb)
    snap = L.snapshot(sb["root"])
    good = L.run_direct(sb, "precheck")                                   # 대조: 쓸 수 있으면 rc 0 · JSON 하나 · 문제 0
    n = len(good.stdout.encode("utf-8"))
    with open("/dev/full", "w") as f:
        p = L.run_direct(sb, "precheck", stdout=f)
    ctx["case"]("R5-X8 precheck 의 JSON 을 쓰지 못함 (출력 자리가 꽉 참) → rc 0 이 아님 · stderr 에 사유 · 쓰기 0 · 같은 샌드박스에서 쓸 수 있으면 rc 0 · 문제 0 (주 세션이 더함)",
                p.returncode in (1, 120) and "No space left" in p.stderr and good.returncode == 0 and pjson(good).get("problems") == [] and good.stderr == ""
                and 4096 < n < 8192 and L.snapshot(sb["root"]) == snap,
                f"rc={p.returncode} stderr={p.stderr[-120:]!r} · 쓸 수 있을 때 rc={good.returncode} {n} B 문제={pjson(good).get('problems')} · 그대로={L.snapshot(sb['root']) == snap}")


X9_INNER = """
import shutil, subprocess
d = os.path.join(R, 'tmp', 'x9_inner')
os.mkdir(d)
with open(os.path.join(d, 'mod_x9.py'), 'w') as h:
    h.write('x = 1\\n')
q = subprocess.run([sys.executable, '-c', 'import os, sys; sys.path.insert(0, sys.argv[1]); import mod_x9; '
                    'print(sorted(k for k in os.environ if k.lstrip("_").startswith("PYTHON")))', d], capture_output=True, text=True, check=True)
print('안쪽 파이썬이 본 이름', q.stdout.strip(), '· R 안의 .pyc', os.listdir(d + '/__pycache__') if os.path.isdir(d + '/__pycache__') else [])
shutil.rmtree(d)
"""


@ids("R5-X9")
def r5_x9(ctx):
    """물려받은 PYTHON* — 단계의 명령은 -I 라도 S1 의 venv 는 안쪽에서 파이썬 (ensurepip · pip) 을 -I 없이 다시 부르고 (표준 라이브러리 venv · ensurepip), S7 · S8 은 처음부터
    -I 가 없다. PYTHONPYCACHEPREFIX 가 있으면 그 안쪽 파이썬이 컴파일 결과 (.pyc) 를 그 이름이 가리키는 자리 (승인한 R · E2 밖) 에 쓴다. 가짜 S1 도 안쪽에서 -I 없이 부른다."""
    sb = SB(ctx, "r5x9")
    out = sb["root"] / "pyc_outside"
    more = {"PYTHONPYCACHEPREFIX": str(out), "PYTHONWARNINGS": "ignore", "PYTHONOPTIMIZE": "1", "_PYTHON_HOST_PLATFORM": "x9", "PYTHONUNBUFFERED": "1"}
    L.edit_plan(sb, lambda p: p["environ"].update(more))
    _step(sb, "01_venv", L.VENV_FAKE.replace("sys.argv[1]", repr(str(sb["R"]))) + X9_INNER)
    rc_p, rc, after, stop = full(ctx, sb)
    said = L.read_text(sb["E"] / "01_venv.stdout.log")
    metas = {p.name[:-len(".meta.json")]: (L.jload(p) or {}).get("env") or {} for p in sorted(sb["E"].glob("*.meta.json"))} if sb["E"].is_dir() else {}
    is_py = lambda k: k.lstrip("_").startswith("PYTHON")                          # noqa: E731
    want = sorted([k for k in more if k != "PYTHONUNBUFFERED"] + ["PYTHONPATH", "PYTHONSTARTUP"])      # 샌드박스가 늘 주는 둘 + 이 시험의 넷
    passed = {sid: [k for k in e.get("names_passed") or [] if is_py(k)] for sid, e in metas.items()}
    good = {sid: (["PYTHONDONTWRITEBYTECODE"] if sid in ("07_emit", "08_check") else []) + ["PYTHONUNBUFFERED"] for sid in metas}
    ctx["case"]("R5-X9 물려받은 PYTHON* (PYTHONPYCACHEPREFIX 등 · _PYTHON* 포함) 은 PYTHONUNBUFFERED 하나 말고 어느 단계에도 넘어가지 않는다 → 격리 (-I) 없이 도는 안쪽 파이썬이 R 밖에 "
                ".pyc 를 쓰지 않음 (R 안에만) · 뺀 이름을 단계마다 기록 (이름만 · 값 0) (주 세션이 더함)",
                rc_p == 0 and rc == 0 and not out.exists() and "이름 ['PYTHONUNBUFFERED'] · R 안의 .pyc ['mod_x9.cpython-311.pyc']" in said
                and len(metas) >= 12 and passed == good and all(e.get("removed_py_names") == want for e in metas.values())
                and str(out) not in json.dumps(metas),
                f"rc_p={rc_p} rc={rc} R 밖에 생김={sorted(str(x.relative_to(out))[-40:] for x in out.rglob('*.pyc')) if out.exists() else []} 안쪽={said.strip()[-200:]!r} "
                f"뺀 이름={[e.get('removed_py_names') for e in metas.values()][:1]} 단계={len(metas)} stop={stop}")


TESTS = [r5_b1a, r5_b1b, r5_b1c, r5_b1d, r5_b1e, r5_b1f, r5_b1g, r5_b1h, r5_b1i,
         r5_b2a, r5_b2b, r5_b2c, r5_b2d, r5_b2f,
         r5_if1a, r5_if1c, r5_if1d, r5_if1f,
         r5_x1, r5_x2, r5_x3, r5_x4, r5_x5, r5_x6, r5_x7, r5_x8, r5_x9]
#: v4 에서도 PASS 인 대조 (고침이 정상 길을 막지 않는지 본다)
CONTROLS = ("R5-B1e", "R5-B2e")


def main() -> int:
    ap = argparse.ArgumentParser(description="CG 발견 재현 시험 (v4 = RED · new = GREEN)")
    ap.add_argument("--target", choices=("v4", "new"), required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", type=Path, help="저장소 뿌리 (읽기만 — 임시 거울을 만든다)")
    src.add_argument("--code-root", type=Path, help="이미 만든 코드 거울")
    ap.add_argument("--only", default="", help="쉼표로 고른 ID (개발용)")
    a = ap.parse_args()
    results = []

    def case(name, ok, detail=""):
        results.append((name, bool(ok)))
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail and not ok else ""), flush=True)

    L.assert_sp0_absent("시작")
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"repro_v5_{a.target}_") as tmp:
        tmp = Path(tmp)
        code = a.code_root
        if code is None:
            code = tmp / "code"
            shas = L.make_mirror(a.repo, code, target=a.target)
        else:
            shas = {rel: L.sha(code / rel) for rel in L.MIRROR_FILES}
        print(f"target {a.target} · runner {L.NEW_RUN} sha256 {shas[L.NEW_RUN]} · harness {L.NEW_HAR} sha256 {shas[L.NEW_HAR]}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode} · 대조 {CONTROLS}")
        H = L.load(code / L.NEW_HAR, f"harness_{a.target}")
        (tmp / "sb").mkdir()
        ctx = {"T": a.target, "ROOT": tmp / "sb", "code": code, "H": H, "case": case, "salt": ""}
        for fn in TESTS:
            if a.only and not set(fn.ids) & set(a.only.split(",")):
                continue
            n0 = len(results)
            try:
                fn(ctx)
            except Exception as exc:          # noqa: BLE001
                case(f"{','.join(fn.ids)} 예외 ({fn.__name__})", False, f"{type(exc).__name__}: {exc}")
            if len(results) == n0:
                case(f"{','.join(fn.ids)} 판정 없음 ({fn.__name__})", False)
            L.assert_sp0_absent(fn.__name__)
    n_ok = sum(ok for _, ok in results)
    print(f"{n_ok} / {len(results)} PASS · {time.monotonic() - t0:.1f} s")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
