"""CF 발견 재현 시험 (2026-12-21 · 원장 §193 · §194 Z1–Z5 · Codex 검토 review_reil_c4_env_rebuild_v3_20261216 의 CF-B1 · B2 · IF2 · IF3 · IF4 · N2 ·
CLAUDE.md 규율 2 · /finding) — 같은 시나리오 · 같은 판정을 v3 (요청 v3 커밋 b447eb7e 의 재구축 실행기 · 하네스 바이트) 와 고친 판 (작업트리 · v4) 에
차례로 돌린다. 먼저 v3 에서 FAIL (RED) 을 본다.

  /usr/bin/python3.11 -I -B repro_v4_findings.py --target v3  --repo /home/user/Yonghoon-DEM-DFT     (RED 기대: 모두 FAIL · rc 1)
  /usr/bin/python3.11 -I -B repro_v4_findings.py --target new --repo /home/user/Yonghoon-DEM-DFT     (GREEN 기대: 모두 PASS · rc 0)
  (--code-root <거울> 을 주면 저장소 대신 그 거울을 쓴다 — 변이 증명 · selftest_runner.py 가 새 대상으로 같은 함수를 부른다)

반례는 Codex 검토의 정적 반례 (CF-B1 · B2 · IF2 · IF3 · IF4 · N2) 를 샌드박스로 옮겼다. 주입은 실행기 프로세스 안 (래퍼: PATH 앞 가짜 git · du ·
시작 지연) · 단계 자식 (가짜 단계 argv) · plan.json · 시험 프로세스의 env (sandbox_lib.harness(env=…) — 그 호출 동안만 · 값은 샌드박스 경로뿐) 이다.
진짜 SP₀ 는 만들지 않는다 (sandbox_lib.harness · run_direct 가 앞뒤로 본다). 진짜 환경 변수 값은 어디에도 적지 않는다.

- CF-B1 (묶음 — 작업트리 · 가지 · HEAD): R4-B1a S0 뒤 같은 H 의 다른 가지로 전환 · R4-B1b S0 뒤 HEAD 이동 (같은 보호 tree) · R4-B1c update-ref 와
  index 맞춤 사이 전환 · R4-B1d precheck 와 run 사이 가지 전환 · R4-B1e precheck 와 run 사이 HEAD 이동.
- CF-B2 (재지정): R4-B2a 상속한 GIT_INDEX_FILE (같은 HEAD 의 대체 index) · R4-B2b 하네스 거부 (7 이름) · R4-B2c 실행기 거부 (7 이름 · precheck ·
  run) · R4-B2d 실제 대상 (core.worktree → 사본 작업트리) · R4-B2e 실제 대상 (.git 이 gitfile → 다른 git 폴더).
- CF-IF2 (공통 종료 시각): R4-IF2a 하네스 + 실행기 시작 지연 δ (충실 재현 · 시각 축소) · R4-IF2b 실행기의 종료 시각 env 요구 (없음 · 글자 · nan ·
  inf · 지남 · 너무 멂) · R4-IF2c 비정상 끝 (rc 124) 의 손 확인 안내 · R4-IF2d 마지막 du 가 종료 시각을 넘지 않음 (하네스).
- CF-IF3 (게시 결과 미상): R4-IF3a update-ref 가 가지를 옮기고 해석 불가 stderr · rc 1 · R4-IF3b 게시 뒤 가지 읽기가 해석 불가 바이트 ·
  R4-IF3c 제3의 값 (new_commit) · R4-IF3d 해석 예외 + 정체 잃음 → rc 3 문구.
- CF-IF4 (du 필수 경로): R4-IF4a S0 뒤 outer 이름 바뀜 · R4-IF4b outer 가 링크로 바뀜.
- CF-N2 (승인 블록 꼴): R4-N2a 겹친 키 · b 모르는 칸 · c request 남는 칸 · d 공백 user_text · e 문자열 아닌 user_text.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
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


def mk(ctx, base: str) -> str:
    return base + ctx.get("salt", "")


def head(sb) -> str:
    return L.git(sb["repo"], "rev-parse", "HEAD")


def sym(sb) -> str:
    return L.git(sb["repo"], "symbolic-ref", "-q", "HEAD", check=False)


def ref(sb, name: str) -> str:
    return L.git(sb["repo"], "rev-parse", "-q", "--verify", name, check=False)


def idx(p: Path):
    return L.sha(p) if p.is_file() else None


def name_status(sb) -> list:
    """기본 index ↔ HEAD 의 스테이지 차이 (시험 프로세스 env — 재지정 없음)."""
    return [ln for ln in L.git(sb["repo"], "diff", "--cached", "--name-status").splitlines() if ln]


def e2_staged(sb) -> list:
    return [ln for ln in name_status(sb) if L.E_NEW + "/" in ln]


def stage_git(code: str) -> str:
    """가짜 단계 (자식 · cwd = 샌드박스 저장소) 가 부르는 git — 단계 env 는 최소 env (PATH 는 시험 프로세스의 것)."""
    return "import subprocess as _s\ndef G(*a):\n    return _s.run(['git', *a], capture_output=True, text=True, check=True).stdout.strip()\n" + code


def move_head_code(out: Path, msg: str) -> str:
    """같은 tree 로 새 커밋을 만들어 HEAD (가지) 를 옮긴다 — 보호 tree · 승인 · 요청서 모두 그대로."""
    return stage_git(f"t = G('rev-parse', 'HEAD^{{tree}}')\nn = G('commit-tree', t, '-p', 'HEAD', '-m', {msg!r})\nG('update-ref', 'HEAD', n)\n"
                     f"open({str(out)!r}, 'w').write(n + '\\n')\n")


def _move_head_sh(repo, msg, out):
    g = f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}'"
    return (f"t=$({g} rev-parse 'HEAD^{{tree}}'); n=$(printf '{msg}\\n' | {g} commit-tree \"$t\" -p HEAD); "
            f"{g} update-ref HEAD \"$n\"; printf '%s\\n' \"$n\" > '{out}'")


def _mono_sh(out: Path) -> str:
    return f"{L.PY} -I -c 'import time; print(time.monotonic())' >> '{out}'"


# ── CF-B1 — 작업트리 · 가지 · HEAD 묶음 ────────────────────────────────────────────────

@ids("R4-B1a")
def r4_b1a(ctx):
    """S0 뒤 (S6 자식) 같은 H 의 다른 가지 sideB 로 전환 → v3 는 S10 에서 가지를 다시 읽어 sideB 에 게시 · rc 0."""
    sb = SB(ctx, "r4b1a", over={"06_install_test": [stage_git("G('branch', 'sideB')\nG('symbolic-ref', 'HEAD', 'refs/heads/sideB')\n")]})
    main_ref = sym(sb)
    i0 = idx(sb["repo"] / ".git/index")
    rc_p, rc, after, stop = full(ctx, sb)
    c = after.get("commit") or {}
    ctx["case"]("R4-B1a S0 뒤 같은 H 의 다른 가지로 전환 → 게시 직전 확인 (HEAD · 묶은 가지) 이 다름 → 게시 0 (묶은 가지 · 전환한 가지 모두 H) · "
                "기본 index 바이트 그대로 · 첫 원인 S10 '게시 직전 확인' · new_commit 거짓 · rc 1 (CF-B1)",
                rc_p == 0 and rc == 1 and ref(sb, main_ref) == sb["head0"] and ref(sb, "refs/heads/sideB") == sb["head0"]
                and sym(sb) == "refs/heads/sideB" and idx(sb["repo"] / ".git/index") == i0 and stop.get("step") == "S10"
                and "게시 직전 확인" in stop.get("reason", "") and c.get("new_commit") is False and after.get("ok") is False,
                f"rc_p={rc_p} rc={rc} {main_ref}={ref(sb, main_ref)[:12]} sideB={ref(sb, 'refs/heads/sideB')[:12]} head0={sb['head0'][:12]} "
                f"HEAD→{sym(sb)} index_same={idx(sb['repo'] / '.git/index') == i0} stop={stop} new_commit={c.get('new_commit')}")


@ids("R4-B1b")
def r4_b1b(ctx):
    """S0 뒤 (S6 자식) 같은 tree 로 새 커밋 H2 를 만들어 가지를 옮김 → v3 는 S10 시작 HEAD (H2) 를 기대 HEAD 로 다시 읽어 H2 위에 게시 · rc 0."""
    sb = SB(ctx, "r4b1b")
    moved = sb["root"] / "b1b.moved"
    L.edit_plan(sb, lambda p: p.update({"groups": [(gn, al, [(k[0], [L.PY, "-I", "-c", move_head_code(moved, "moved after S0")] if k[0] == "06_install_test"
                                                             else k[1], k[2], k[3]) for k in kids]) for gn, al, kids in p["groups"]]}))
    main_ref = sym(sb)
    i0 = idx(sb["repo"] / ".git/index")
    rc_p, rc, after, stop = full(ctx, sb)
    h2 = L.read_text(moved).strip()
    ctx["case"]("R4-B1b S0 뒤 같은 보호 tree 의 새 커밋 H2 로 HEAD 이동 → S10 시작 HEAD ≠ 묶은 HEAD → 게시 0 (가지 = H2 그대로 · 그 위 커밋 0) · "
                "기본 index 그대로 · 첫 원인 S10 '묶은 HEAD' · rc 1 (CF-B1)",
                rc_p == 0 and rc == 1 and bool(h2) and ref(sb, main_ref) == h2 and idx(sb["repo"] / ".git/index") == i0
                and stop.get("step") == "S10" and "묶은 HEAD" in stop.get("reason", "") and (after.get("commit") or {}).get("attempted") is False,
                f"rc_p={rc_p} rc={rc} h2={h2[:12]} branch={ref(sb, main_ref)[:12]} index_same={idx(sb['repo'] / '.git/index') == i0} stop={stop}")


@ids("R4-B1c")
def r4_b1c(ctx):
    """update-ref (진짜 · 성공) 직후 HEAD 를 같은 H 의 다른 가지 sideB 로 전환 → v3 는 reset 으로 기본 index 의 E2 를 새 커밋 것으로 바꾼 뒤 (sideB 기준
    E2 가 'A' 로 스테이지) HEAD ≠ 새 커밋을 보고 rc 1."""
    sb = SB(ctx, "r4b1c")
    L.git(sb["repo"], "branch", "sideB")
    main_ref = sym(sb)
    once = sb["root"] / "b1c.once"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; /usr/bin/git \"$@\"; rc=$?; if [ $rc -eq 0 ]; then "
            f"/usr/bin/git -C '{sb['repo']}' symbolic-ref HEAD refs/heads/sideB; fi; exit $rc; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    i0 = idx(sb["repo"] / ".git/index")
    rc_p, rc, after, stop = full(ctx, sb)
    new = ref(sb, main_ref)
    c = after.get("commit") or {}
    reason = stop.get("reason", "")
    ctx["case"]("R4-B1c update-ref 직후 같은 H 의 다른 가지로 전환 → 게시됨 (묶은 가지 = 새 커밋) 이지만 HEAD ≠ 새 커밋 · 묶은 가지 아님 → reset 0 "
                "(기본 index 바이트 그대로 · sideB 기준 스테이지 0) · 첫 원인 S10 에 새 sha · 'reset 0' · new_commit 참 · rc 1 (CF-B1)",
                once.exists() and rc_p == 0 and rc == 1 and new != sb["head0"] and sym(sb) == "refs/heads/sideB" and head(sb) == sb["head0"]
                and idx(sb["repo"] / ".git/index") == i0 and name_status(sb) == [] and stop.get("step") == "S10" and new in reason
                and "reset 0" in reason and c.get("new_commit") is True and (c.get("publish_check") or {}).get("published") is True,
                f"rc_p={rc_p} rc={rc} branch={new[:12]} HEAD→{sym(sb)} index_same={idx(sb['repo'] / '.git/index') == i0} "
                f"staged_vs_HEAD={name_status(sb)[:4]} stop={stop} new_commit={c.get('new_commit')}")


@ids("R4-B1d")
def r4_b1d(ctx):
    """precheck 뒤 · run 전에 같은 H 의 다른 가지로 전환 → v3 S0 은 가지를 묶지 않아 통과 · sideB 에 게시 · rc 0."""
    sb = SB(ctx, "r4b1d")
    rc_p = HR(ctx, sb, "precheck")
    L.git(sb["repo"], "branch", "sideB")
    L.git(sb["repo"], "symbolic-ref", "HEAD", "refs/heads/sideB")
    rc = HR(ctx, sb, "run")
    ctx["case"]("R4-B1d precheck 와 run 사이 가지 전환 (같은 H) → S0 의 identity (가지) 대조가 거부 · rc 2 · R · E2 없음 · 커밋 0 (CF-B1)",
                rc_p == 0 and rc == 2 and not sb["R"].exists() and not sb["E"].exists() and ref(sb, "refs/heads/sideB") == sb["head0"]
                and head(sb) == sb["head0"],
                f"rc_p={rc_p} rc={rc} R={sb['R'].exists()} E={sb['E'].exists()} sideB={ref(sb, 'refs/heads/sideB')[:12]} head0={sb['head0'][:12]}")


@ids("R4-B1e")
def r4_b1e(ctx):
    """precheck 뒤 · run 전에 같은 tree 의 새 커밋으로 HEAD 이동 → v3 S0 은 HEAD 를 묶지 않아 통과 · 새 HEAD 위에 게시 · rc 0."""
    sb = SB(ctx, "r4b1e")
    rc_p = HR(ctx, sb, "precheck")
    t = L.git(sb["repo"], "rev-parse", "HEAD^{tree}")
    h2 = L.git(sb["repo"], "commit-tree", t, "-p", "HEAD", "-m", "moved between precheck and run")
    L.git(sb["repo"], "update-ref", "HEAD", h2)
    rc = HR(ctx, sb, "run")
    ctx["case"]("R4-B1e precheck 와 run 사이 같은 보호 tree 의 새 커밋으로 HEAD 이동 → S0 의 identity (HEAD) 대조가 거부 · rc 2 · R · E2 없음 · "
                "그 위 커밋 0 (CF-B1)",
                rc_p == 0 and rc == 2 and not sb["R"].exists() and not sb["E"].exists() and head(sb) == h2,
                f"rc_p={rc_p} rc={rc} R={sb['R'].exists()} E={sb['E'].exists()} head={head(sb)[:12]} h2={h2[:12]}")


# ── CF-B2 — git 재지정 env · 실제 대상 ─────────────────────────────────────────────────

def _redirect_values(sb) -> dict:
    """같은 대상을 가리키는 재지정 값 (샌드박스 경로뿐) — 옛 판은 이것으로도 정상처럼 돈다 (거부하지 않는다)."""
    alt = sb["root"] / "alt_index"
    if not alt.exists():
        shutil.copyfile(sb["repo"] / ".git/index", alt)
    empty = sb["root"] / "alt_objects"
    empty.mkdir(exist_ok=True)
    g = str(sb["repo"] / ".git")
    return {"GIT_DIR": g, "GIT_WORK_TREE": str(sb["repo"]), "GIT_INDEX_FILE": str(alt), "GIT_COMMON_DIR": g,
            "GIT_OBJECT_DIRECTORY": g + "/objects", "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(empty), "GIT_NAMESPACE": "sandbox"}


@ids("R4-B2a")
def r4_b2a(ctx):
    """하네스 (그리고 실행기) 가 같은 HEAD 의 대체 index 를 GIT_INDEX_FILE 로 상속 → v3 는 게시 뒤 맞춤 · 관측이 대체 index 를 향해 rc 0 · 기본 index 에는
    E2 삭제가 스테이지된 채 남는다."""
    sb = SB(ctx, "r4b2a")
    alt = sb["root"] / "alt_index"
    shutil.copyfile(sb["repo"] / ".git/index", alt)
    i0, a0 = idx(sb["repo"] / ".git/index"), idx(alt)
    env = {"GIT_INDEX_FILE": str(alt)}
    rc_p = HR(ctx, sb, "precheck", env=env)
    err_p = sb.get("harness_stderr", "")
    rc = HR(ctx, sb, "run", env=env)
    d = e2_staged(sb)
    ctx["case"]("R4-B2a 상속한 GIT_INDEX_FILE (같은 HEAD 의 대체 index) → 하네스가 precheck · run 모두 시작에서 거부 (rc 2 · SP₀ · 출력 폴더 쓰기 0 · "
                "stderr 에 GIT_INDEX_FILE) · 기본 · 대체 index 바이트 그대로 · 커밋 0 (CF-B2)",
                rc_p == 2 and rc == 2 and not os.path.lexists(sb["sp"]) and "GIT_INDEX_FILE" in err_p and idx(sb["repo"] / ".git/index") == i0
                and idx(alt) == a0 and head(sb) == sb["head0"] and d == [],
                f"rc_p={rc_p} rc={rc} sp={os.path.lexists(sb['sp'])} new_commits={L.n_commits(sb)} default_index_E2_staged={d[:3]} "
                f"default_same={idx(sb['repo'] / '.git/index') == i0} alt_same={idx(alt) == a0} stderr={err_p[-160:]!r}")


@ids("R4-B2b")
def r4_b2b(ctx):
    res = {}
    for name in L.REDIRECT_VARS:
        sb = SB(ctx, f"r4b2b_{name.lower()}")
        val = _redirect_values(sb)[name]
        rc = HR(ctx, sb, "precheck", env={name: val})
        res[name] = (rc, os.path.lexists(sb["sp"]), name in sb.get("harness_stderr", ""))
    ok = all(rc == 2 and not made and named for rc, made, named in res.values())
    ctx["case"]("R4-B2b 하네스가 git 재지정 env 7 이름 (같은 대상 값) 각각을 main 시작에서 거부 → rc 2 · SP₀ 쓰기 0 · stderr 에 그 이름 (CF-B2)", ok,
                f"{ {k: v for k, v in res.items() if not (v[0] == 2 and not v[1] and v[2])} }")


@ids("R4-B2c")
def r4_b2c(ctx):
    """실행기를 바로 부름 (precheck — SP₀ · 출력 폴더는 미리 만들어 둠: 옛 판은 재지정 env 로도 rc 0 · run — 하네스 precheck 뒤: 옛 판은 상속한
    GIT_INDEX_FILE 로 끝까지 돌아 게시한다)."""
    res = {}
    for name in L.REDIRECT_VARS:
        sb = SB(ctx, f"r4b2c_{name.lower()}")
        L.pre_outer(sb)
        val = _redirect_values(sb)[name]
        snap = L.snapshot(sb["root"])
        p = L.run_direct(sb, "precheck", env={name: val})
        try:
            out = json.loads(p.stdout)
        except json.JSONDecodeError:
            out = {}
        res[name] = (p.returncode, out.get("stage"), name in " ".join(map(str, out.get("problems") or [])), L.snapshot(sb["root"]) == snap)
    sb = SB(ctx, "r4b2c_run")
    rc_p = HR(ctx, sb, "precheck")
    val = _redirect_values(sb)["GIT_INDEX_FILE"]
    snap = L.snapshot(sb["root"])
    p = L.run_direct(sb, "run", env={"GIT_INDEX_FILE": val})
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        out = {}
    res["run:GIT_INDEX_FILE"] = (p.returncode if rc_p == 0 else f"precheck rc {rc_p}", out.get("stage"),
                                 "GIT_INDEX_FILE" in " ".join(map(str, out.get("problems") or [])), L.snapshot(sb["root"]) == snap)
    ok = all(rc == 2 and st == "start" and named and same for rc, st, named, same in res.values())
    ctx["case"]("R4-B2c 실행기가 git 재지정 env 를 main 시작에서 거부 (precheck 7 이름 · run 1) → rc 2 · stdout JSON 하나 (stage start · 이름 붙은 문제) · "
                "git 호출 · 쓰기 0 (샌드박스 그대로) (CF-B2)", ok,
                f"{ {k: v for k, v in res.items() if not (v[0] == 2 and v[1] == 'start' and v[2] and v[3])} }")


@ids("R4-B2d")
def r4_b2d(ctx):
    """core.worktree 가 저장소의 사본 작업트리를 가리킴 (내용 같음) → v3 precheck 는 사본에서 status 를 보고 rc 0."""
    sb = SB(ctx, "r4b2d")
    wt2 = sb["root"] / "wt2"
    wt2.mkdir()
    L.git(sb["repo"], f"--work-tree={wt2}", "checkout-index", "-a", "-f")
    L.git(sb["repo"], "config", "core.worktree", str(wt2))
    rc = HR(ctx, sb, "precheck")
    p = " ".join(map(str, L.precheck_problems(sb)))
    ctx["case"]("R4-B2d 설정 재지정 (core.worktree → 내용이 같은 사본 작업트리) → precheck 의 실제 대상 대조 (toplevel = 저장소) 가 거부 · rc 2 · "
                "문제 'git 대상' (CF-B2)", rc == 2 and "git 대상" in p and str(wt2) in p, f"rc={rc} problems={p[:400]}")


@ids("R4-B2e")
def r4_b2e(ctx):
    """저장소의 .git 이 gitfile (gitdir: 다른 폴더) → v3 precheck 는 git 폴더를 보지 않아 rc 0."""
    sb = SB(ctx, "r4b2e")
    gd = sb["root"] / "gd.git"
    os.rename(sb["repo"] / ".git", gd)
    (sb["repo"] / ".git").write_text(f"gitdir: {gd}\n", encoding="utf-8")
    rc = HR(ctx, sb, "precheck")
    p = " ".join(map(str, L.precheck_problems(sb)))
    ctx["case"]("R4-B2e .git 이 gitfile (다른 git 폴더) → precheck 의 실제 대상 대조 (git 폴더 = 공통 폴더 = 저장소/.git) 가 거부 · rc 2 · 문제 'git 대상' (CF-B2)",
                rc == 2 and "git 대상" in p and str(gd) in p, f"rc={rc} problems={p[:400]}")


# ── CF-IF2 — 공통 종료 시각 ────────────────────────────────────────────────────────────

IF2A = {"total_s": 20.0, "s10_allot": 15.0, "harness_limit": 14.0, "delta": 9.0, "reset_sleep": 8.0,
        "plan_over": {"post_publish_timeout_s": 10.0, "update_ref_timeout_s": 1.0, "du_reserve_s": 0.5, "write_reserve_s": 0.5}}


@ids("R4-IF2a")
def r4_if2a(ctx):
    """충실 재현 (시각 축소): 진짜 샌드박스 하네스 (run 상한 14 s) + 실행기 시작 지연 δ = 9 s (래퍼 · run 에서만 · 실행기 t0 전) · 게시 뒤 몫 상수 축소
    (게시 뒤 git timeout 10 · update-ref 1 · du 0.5 · 쓰기 0.5 → 필요 32 s) · 가짜 git 의 reset 8 s 지연. 실행기 자기 예산 (total 20 · S10 15) 은 δ 를 모른다.
    v3: 자기 예산만 보고 게시 (하네스 남은 몫 ≈ 4 s < v3 의 게시 뒤 몫 3 × 10 + 10) → reset 도중 하네스가 끊음 (rc 124 · 가지 = 새 커밋 · 기본 index 에 E2 'D')."""
    a = IF2A
    sb = SB(ctx, "r4if2a", total_s=a["total_s"], s10_allot=a["s10_allot"], harness_limit=a["harness_limit"], plan_over=a["plan_over"])
    ts = sb["root"] / "update_ref.mono"
    body = (f"case \"$*\" in\n  *\" update-ref \"*) {_mono_sh(ts)} ;;\n  *\" reset -q \"*) sleep {a['reset_sleep']} ;;\nesac\n")
    d = L.fake_bin(sb, git_body=body)
    delay = f"import sys as _sy, time as _tm\nif _sy.argv[1:] == ['run']:\n    _tm.sleep({a['delta']})\n"
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + delay), encoding="utf-8")
    main_ref = sym(sb)
    rc_p = HR(ctx, sb, "precheck")
    i0 = idx(sb["repo"] / ".git/index")
    t_call = time.monotonic()
    rc = HR(ctx, sb, "run")
    after, stop = L.jload(sb["R"] / "11_after_commit.json") or {}, L.jload(sb["E"] / "STOP.json") or {}
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    t_ur = [float(x) for x in L.read_text(ts).split()]
    left_at_ur = round(t_call + a["harness_limit"] - t_ur[0], 2) if t_ur else None
    c = after.get("commit") or {}
    ctx["case"]("R4-IF2a 하네스 + 실행기 시작 지연 δ (하네스 시작 기준 종료 시각까지 남은 몫 < 게시 뒤 몫) → 게시 직전 종료 시각 대조가 게시 0 · update-ref 0 · "
                "기본 index 그대로 · 첫 원인 S10 '하네스 종료 시각' · 실행기가 상한 안에 rc 1 로 끝남 (하네스 rc 1 · 끊지 않음) (CF-IF2 · 충실 재현)",
                rc_p == 0 and rc == 1 and outer.get("killed_at_limit") is False and not t_ur and ref(sb, main_ref) == sb["head0"]
                and idx(sb["repo"] / ".git/index") == i0 and stop.get("step") == "S10" and "하네스 종료 시각" in stop.get("reason", "")
                and c.get("new_commit") is False and after.get("ok") is False,
                f"rc_p={rc_p} rc={rc} killed={outer.get('killed_at_limit')} update_ref_calls={len(t_ur)} harness_left_at_update_ref={left_at_ur}s "
                f"(v3 의 게시 뒤 몫 {3 * a['plan_over']['post_publish_timeout_s'] + 10:g}s) published={ref(sb, main_ref) != sb['head0']} "
                f"default_index_E2_staged={e2_staged(sb)[:2]} stop={stop} deadline_check={c.get('deadline_check')}")


@ids("R4-IF2b")
def r4_if2b(ctx):
    res = {}
    for label, dl in (("없음", None), ("글자", "abc"), ("nan", "nan"), ("inf", "inf"), ("지남", -5.0), ("너무 멂", 300.0)):
        sb = SB(ctx, f"r4if2b_{len(res)}")
        L.pre_outer(sb)                       # SP₀ · 출력 폴더 (하네스 precheck 가 만드는 것) — 옛 판은 종료 시각 env 와 무관하게 rc 0
        p = L.run_direct(sb, "precheck", deadline=dl)
        try:
            out = json.loads(p.stdout)
        except json.JSONDecodeError:
            out = {}
        res[label] = (p.returncode, L.DEADLINE_ENV in " ".join(map(str, out.get("problems") or [])))
    ok = all(rc == 2 and named for rc, named in res.values())
    ctx["case"]("R4-IF2b 실행기가 하네스 종료 시각 env 를 요구 — 없음 · 수 아님 · nan · inf · 지남 · 하네스 상한보다 멂 각각 → precheck rc 2 · 문제에 그 env 이름 "
                "(CF-IF2)", ok, f"{res}")


@ids("R4-IF2c")
def r4_if2c(ctx):
    H = ctx["H"]
    m = mk(ctx, "R4IF2C_")
    sb = SB(ctx, "r4if2c", harness_limit=3.0, fake_runner=f"import time\ntime.sleep(60)  # {m}\n")
    L.pre_outer(sb)
    try:
        rc = HR(ctx, sb, "run")
    finally:
        L.cleanup(m)
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    note = str(outer.get("manual_check") or "")
    err = sb.get("harness_stderr", "")
    ctx["case"]("R4-IF2c run 에서 실행기가 정상으로 끝나지 않음 (상한에서 끊음 rc 124) → outer_return.json 에 손 확인 안내 (게시 상태 · 가지 · 기본 index · E2) · "
                "stderr 에도 (자동 정리 · 복구 0) (CF-IF2)",
                rc == 124 and all(w in note for w in ("게시", "가지", "index", "E2")) and "손으로 확인" in err,
                f"rc={rc} manual_check={note[:200]!r} stderr={err[-200:]!r}")


IF2D = {"total_s": 30.0, "s10_allot": 25.0, "harness_limit": 16.0,
        "plan_over": {"post_publish_timeout_s": 2.0, "update_ref_timeout_s": 1.0, "du_reserve_s": 0.5, "write_reserve_s": 2.0}}


@ids("R4-IF2d")
def r4_if2d(ctx):
    """게시 뒤 마지막 du 가 느림 (가짜 du 40 s · 게시 뒤에만) → v3 의 du timeout 은 자기 남은 몫 (≈ 24 s) 이라 하네스 상한 (16 s) 을 넘겨 끊긴다 (rc 124 ·
    11_after_commit.json 없음)."""
    a = IF2D
    sb = SB(ctx, "r4if2d", total_s=a["total_s"], s10_allot=a["s10_allot"], harness_limit=a["harness_limit"], plan_over=a["plan_over"])
    mark = sb["root"] / "published.mark"
    body = f"case \"$*\" in\n  *\" update-ref \"*) /usr/bin/git \"$@\"; rc=$?; : > '{mark}'; exit $rc ;;\nesac\n"
    L.fake_bin(sb, git_body=body, du_body=f"if [ -e '{mark}' ]; then exec sleep 40; fi\n")
    main_ref = sym(sb)
    rc_p = HR(ctx, sb, "precheck")
    rc = HR(ctx, sb, "run")
    after = L.jload(sb["R"] / "11_after_commit.json") or {}
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    disk = after.get("disk") or {}
    ctx["case"]("R4-IF2d 게시 뒤 마지막 du 가 느림 → du 를 하네스 종료 시각 − 쓰기 몫까지로 끊음 → 미관측 (after_commit · within null · 오류 기록) · ok 아님 · "
                "실행기가 상한 안에 rc 1 (하네스가 끊지 않음 · 11_after_commit.json 있음 · 게시는 정상) (CF-IF2)",
                rc_p == 0 and rc == 1 and outer.get("killed_at_limit") is False and bool(after) and disk.get("after_commit") is None
                and disk.get("within") is None and "du" in str(disk.get("error", "")) and after.get("ok") is False
                and ref(sb, main_ref) != sb["head0"] and (after.get("commit") or {}).get("new_commit") is True,
                f"rc_p={rc_p} rc={rc} killed={outer.get('killed_at_limit')} after={bool(after)} disk={disk} published={ref(sb, main_ref) != sb['head0']}")


# ── CF-IF3 — 게시 결과 미상 ────────────────────────────────────────────────────────────

@ids("R4-IF3a")
def r4_if3a(ctx):
    sb = SB(ctx, "r4if3a")
    once = sb["root"] / "if3a.once"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; /usr/bin/git \"$@\"; printf '\\377\\376 simulated undecodable stderr\\n' >&2; exit 1; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    main_ref = sym(sb)
    rc_p, rc, after, stop = full(ctx, sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    new = ref(sb, main_ref)
    ctx["case"]("R4-IF3a update-ref 가 가지를 옮기고 해석할 수 없는 stderr · rc 1 → 바이트로 받음 · 가지 읽기 = 새 커밋 → 게시됨 (new_commit 참 · publish_check) · "
                "기본 index 맞춤 (E2 'D' 0) · 관측 [] · 첫 원인 S10 'update-ref 가 성공을 알리지 않았다' · rc 1 (CF-IF3)",
                once.exists() and rc_p == 0 and rc == 1 and new != sb["head0"] and c.get("new_commit") is True and pc.get("published") is True
                and pc.get("branch_value") == new and e2_staged(sb) == [] and c.get("real_index_staged_after") == []
                and stop.get("step") == "S10" and "성공을 알리지 않았다" in stop.get("reason", ""),
                f"rc_p={rc_p} rc={rc} published={new != sb['head0']} new_commit={c.get('new_commit')} publish_check={pc} "
                f"default_index_E2_staged={e2_staged(sb)[:2]} stop={stop}")


@ids("R4-IF3b")
def r4_if3b(ctx):
    sb = SB(ctx, "r4if3b")
    once, mark = sb["root"] / "if3b.once", sb["root"] / "if3b.mark"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; /usr/bin/git \"$@\"; : > '{mark}'; echo 'error: simulated' >&2; exit 1; fi ;;\n"
            f"  *\" rev-parse \"*)\n    if [ -e '{mark}' ]; then printf '\\377\\376garbage\\n'; exit 0; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    main_ref = sym(sb)
    i0 = idx(sb["repo"] / ".git/index")
    rc_p, rc, after, stop = full(ctx, sb)
    c = after.get("commit") or {}
    new = ref(sb, main_ref)
    reason = stop.get("reason", "")
    ctx["case"]("R4-IF3b update-ref (가지 옮김 · rc 1) 뒤 가지 읽기가 해석할 수 없는 바이트 → 미상 (new_commit null · publish_state 미상) · reset 0 (기본 index "
                "바이트 그대로) · 첫 원인 S10 에 '미상' · 새 sha · 가지 · rc 1 (CF-IF3)",
                once.exists() and rc_p == 0 and rc == 1 and new != sb["head0"] and c.get("new_commit") is None and c.get("publish_state") == "미상"
                and idx(sb["repo"] / ".git/index") == i0 and stop.get("step") == "S10" and "미상" in reason and new in reason and main_ref in reason,
                f"rc_p={rc_p} rc={rc} published={new != sb['head0']} new_commit={c.get('new_commit')} state={c.get('publish_state')} "
                f"index_same={idx(sb['repo'] / '.git/index') == i0} stop={stop}")


@ids("R4-IF3c")
def r4_if3c(ctx):
    sb = SB(ctx, "r4if3c")
    once, moved = sb["root"] / "if3c.once", sb["root"] / "if3c.moved"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; {_move_head_sh(sb['repo'], 'third value', moved)}; echo 'error: simulated' >&2; exit 1; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    main_ref = sym(sb)
    i0 = idx(sb["repo"] / ".git/index")
    rc_p, rc, after, stop = full(ctx, sb)
    c = after.get("commit") or {}
    h3 = L.read_text(moved).strip()
    ctx["case"]("R4-IF3c update-ref rc 1 뒤 가지 = 제3의 값 → 미상 (new_commit null — 거짓 아님 · publish_state 미상) · reset 0 · 기본 index 그대로 · "
                "첫 원인 S10 '미상' · rc 1 (CF-IF3)",
                once.exists() and bool(h3) and rc_p == 0 and rc == 1 and ref(sb, main_ref) == h3 and c.get("new_commit") is None
                and c.get("publish_state") == "미상" and idx(sb["repo"] / ".git/index") == i0 and "미상" in stop.get("reason", ""),
                f"rc_p={rc_p} rc={rc} h3={h3[:12]} branch={ref(sb, main_ref)[:12]} new_commit={c.get('new_commit')} state={c.get('publish_state')} "
                f"stop={stop}")


@ids("R4-IF3d")
def r4_if3d(ctx):
    sb = SB(ctx, "r4if3d")
    once, E = sb["root"] / "if3d.once", sb["E"]
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; /usr/bin/git \"$@\"; mv '{E}' '{E}.swapped'; mkdir '{E}'; "
            f"printf '\\377\\376 undecodable\\n' >&2; exit 1; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    main_ref = sym(sb)
    rc_p, rc, after, stop = full(ctx, sb)
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    new = ref(sb, main_ref)
    ctx["case"]("R4-IF3d update-ref 가 가지를 옮기고 해석 불가 stderr + E2 바꿔치기 → rc 3 · stderr 에 새 sha · '게시됐다' · '게시 전' 0 (update-ref 를 시도한 뒤에는 "
                "'게시 전' 이라고 적지 않는다) (CF-IF3)",
                once.exists() and rc_p == 0 and rc == 3 and new != sb["head0"] and new in err and "게시됐다" in err and "게시 전" not in err,
                f"rc_p={rc_p} rc={rc} published={new != sb['head0']} stderr_tail={err[-300:]!r}")


# ── CF-IF4 — du 필수 경로 ─────────────────────────────────────────────────────────────

@ids("R4-IF4a")
def r4_if4a(ctx):
    sb = SB(ctx, "r4if4a")
    outer = sb["cfg"]["outer"]
    moved = Path(str(outer) + "_moved")
    L.edit_plan(sb, lambda p: p.update({"groups": [(gn, al, [(k[0], [L.PY, "-I", "-c", f"import os; os.rename({str(outer)!r}, {str(moved)!r})"]
                                                             if k[0] == "06_install_test" else k[1], k[2], k[3]) for k in kids]) for gn, al, kids in p["groups"]]}))
    rc_p, rc, after, stop = full(ctx, sb)
    disk = after.get("disk") or {}
    ctx["case"]("R4-IF4a S0 뒤 outer 이름 바뀜 (R · E2 그대로) → 다음 디스크 표본 (S9) 에서 멈춤 (필수 경로 없음 · 부분 합계를 세지 않음) · 마지막 du 미관측 "
                "(within null) · ok 아님 · rc 1 (CF-IF4)",
                rc_p == 0 and rc == 1 and moved.is_dir() and stop.get("step") == "S9" and "필수 경로" in stop.get("reason", "")
                and disk.get("within") is None and after.get("ok") is False,
                f"rc_p={rc_p} rc={rc} moved={moved.is_dir()} stop={stop} disk={disk} ok={after.get('ok')}")


@ids("R4-IF4b")
def r4_if4b(ctx):
    sb = SB(ctx, "r4if4b")
    outer = sb["cfg"]["outer"]
    real = Path(str(outer) + "_real")
    code = f"import os; os.rename({str(outer)!r}, {str(real)!r}); os.symlink({str(real)!r}, {str(outer)!r})"
    L.edit_plan(sb, lambda p: p.update({"groups": [(gn, al, [(k[0], [L.PY, "-I", "-c", code] if k[0] == "06_install_test" else k[1], k[2], k[3])
                                                             for k in kids]) for gn, al, kids in p["groups"]]}))
    rc_p, rc, after, stop = full(ctx, sb)
    disk = after.get("disk") or {}
    ctx["case"]("R4-IF4b S0 뒤 outer 가 링크로 바뀜 (링크 → 진짜 폴더) → 다음 디스크 표본 (S9) 에서 멈춤 (필수 경로가 링크 아닌 폴더가 아님) · 마지막 du 미관측 · "
                "ok 아님 · rc 1 (CF-IF4)",
                rc_p == 0 and rc == 1 and os.path.islink(outer) and stop.get("step") == "S9" and "필수 경로" in stop.get("reason", "")
                and disk.get("within") is None and after.get("ok") is False,
                f"rc_p={rc_p} rc={rc} link={os.path.islink(outer)} stop={stop} disk={disk} ok={after.get('ok')}")


# ── CF-N2 — 승인 블록 꼴 ──────────────────────────────────────────────────────────────

def _n2(ctx, tid, approval, label, needle):
    sb = SB(ctx, f"r4n2_{approval}", approval=approval)
    rc = HR(ctx, sb, "precheck")
    p = " ".join(map(str, L.precheck_problems(sb)))
    ctx["case"](f"{tid} 승인 블록 {label} → precheck rc 2 · 문제 '{needle}' (CF-N2)", rc == 2 and needle in p, f"rc={rc} problems={p[:300]}")


@ids("R4-N2a")
def r4_n2a(ctx):
    _n2(ctx, "R4-N2a", "dup_key", "의 겹친 키 (decision 앞 REJECTED · 뒤 APPROVED)", "겹친 키")


@ids("R4-N2b")
def r4_n2b(ctx):
    _n2(ctx, "R4-N2b", "extra_key", "에 모르는 칸 (note)", "모르는 칸")


@ids("R4-N2c")
def r4_n2c(ctx):
    _n2(ctx, "R4-N2c", "request_extra", "의 request 에 path · sha256 밖의 칸", "request 가 정확히")


@ids("R4-N2d")
def r4_n2d(ctx):
    _n2(ctx, "R4-N2d", "user_text_ws", "의 user_text 가 공백뿐", "user_text 가 공백")


@ids("R4-N2e")
def r4_n2e(ctx):
    _n2(ctx, "R4-N2e", "user_text_int", "의 user_text 가 문자열이 아님 (수)", "비어 있지 않은 문자열")


TESTS = [r4_b1a, r4_b1b, r4_b1c, r4_b1d, r4_b1e,
         r4_b2a, r4_b2b, r4_b2c, r4_b2d, r4_b2e,
         r4_if2a, r4_if2b, r4_if2c, r4_if2d,
         r4_if3a, r4_if3b, r4_if3c, r4_if3d,
         r4_if4a, r4_if4b,
         r4_n2a, r4_n2b, r4_n2c, r4_n2d, r4_n2e]


def main() -> int:
    ap = argparse.ArgumentParser(description="CF 발견 재현 시험 (v3 = RED · new = GREEN)")
    ap.add_argument("--target", choices=("v3", "new"), required=True)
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
    with tempfile.TemporaryDirectory(prefix=f"repro_v4_{a.target}_") as tmp:
        tmp = Path(tmp)
        code = a.code_root
        if code is None:
            code = tmp / "code"
            shas = L.make_mirror(a.repo, code, target=a.target)
        else:
            shas = {rel: L.sha(code / rel) for rel in L.MIRROR_FILES}
        print(f"target {a.target} · runner {L.NEW_RUN} sha256 {shas[L.NEW_RUN]} · harness {L.NEW_HAR} sha256 {shas[L.NEW_HAR]}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode}")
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
