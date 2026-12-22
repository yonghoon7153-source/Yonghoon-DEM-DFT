"""CE 발견 재현 시험 (2026-12-16 · 원장 §188 의 CE-B1–B5 · CE-IF1–IF2 · CE-N1 ② ③ · §189 Y1–Y4 · CLAUDE.md 규율 2 · /finding) — 같은 시나리오 ·
같은 판정을 v2 (요청 커밋 f66aa5dd 의 재구축 실행기 · 하네스 바이트) 와 고친 판 (작업트리) 에 차례로 돌린다. 먼저 v2 에서 FAIL (RED) 을 본다.

  /usr/bin/python3.11 -I -B repro_ce_findings.py --target v2  --repo /home/user/Yonghoon-DEM-DFT     (RED 기대: 모두 FAIL · rc 1)
  /usr/bin/python3.11 -I -B repro_ce_findings.py --target new --repo /home/user/Yonghoon-DEM-DFT     (GREEN 기대: 모두 PASS · rc 0)
  (--code-root <거울> 을 주면 저장소 대신 그 거울을 쓴다 — 변이 증명 · selftest_runner.py 가 새 대상으로 같은 함수를 부른다)

반례는 두 검토 (Codex · agy) 의 것을 샌드박스로 옮겼다. 주입은 실행기 프로세스 안에서만 (래퍼: PATH 앞 가짜 git · du · os.mkdir · Popen 훅) 또는 plan.json ·
하네스 모듈 (시험 프로세스 안 · 부른 뒤 되돌림) 이다. 진짜 SP₀ 는 만들지 않는다 (sandbox_lib.harness · run_direct 가 앞뒤로 본다).

- CE-B1 (R · E2 소유): R-B1a 이미 있던 E2 + 앞선 예외 · R-B1b E2 생성 충돌 · R-B1c 생성 뒤 E2 바꿔치기 · R-B1d 생성 뒤 R 바꿔치기.
- CE-B2 (조상 링크): R-B2a 부모 = 저장소 안 폴더로 가는 링크 · R-B2b 조상 = 저장소 밖 진짜 폴더로 가는 링크 · R-B2c precheck 뒤 부모가 링크로 바뀜 (실행기 run 직접) ·
  R-B2d 같은 것 (하네스 run) · R-B2e 부모가 저장소 안 진짜 폴더 · R-B2f 같은 것 (실행기 precheck 직접) · R-B2g 부모 문자열에 '..' (하네스) · R-B2h 같은 것 (실행기) ·
  R-B2i 하네스 경로 확인 뒤 · 만들기 전에 부모가 링크로 바뀜 (경쟁) · R-B2j 실행기가 R 을 만드는 순간 부모가 링크로 바뀜 (경쟁).
- CE-B3 (precheck 사본): R-B3a 남는 파일 · b stderr.log 없음 · c 링크 · d stdout.log 바이트 바뀜 · e 하네스 sha 다름 · f 앞뒤가 맞는 위조 (다른 승인 identity) ·
  g 하드링크 (링크 수 2) · h argv 다름 · i 대조 뒤 · 사본 전에 바뀜 (사본 = 대조한 바이트) · j FIFO (읽지 않음).
- CE-B4 (해시 없는 등록 파일): R-B4a 과학 pyc 끊긴 링크 · b 같은 바이트로 가는 링크 · c 폴더 · d 없음 · e 시험 도구 영역 끊긴 링크 · f RECORD 자체가 링크 ·
  g '..' 탈출 · h 중간 경로 링크 · i RECORD 자기 줄 꼴이지만 없는 파일.
- CE-B5 (S10 시각 · 커밋 범위): R-B5a cached 조회 중 남은 시간이 5 s 아래로 → add 0 · b tree 를 만들기 직전 (v2: 커밋 직전) 남의 스테이지 → 커밋 = E2 만 · 남의 스테이지 그대로 ·
  c 커밋 직전 HEAD 이동 → 기대 HEAD CAS 로 거부 · d 게시 직후 HEAD 이동 → 게시 뒤 확인이 잡음.
- CE-IF1 (rc · 부분 출력): R-IF1a git diff --name-only 실패 + 빈 출력 · b 전체 git status 실패 (precheck) · c 같은 것 (S10) · d dpkg-query 실패 + 맞는 출력 ·
  e dpkg -V 실패 + 맞는 출력 · f du 실패 + 부분 합계 · g 실행기의 git 은 모두 --no-optional-locks (Run.git 경유).
- CE-IF2 (시각 · 남은 자손): R-IF2a 하네스 준비 지연이 상한에서 빠짐 · b 첫 표본 뒤에만 보인 자손 → rc 0 아님 · c 실행기 자식 준비 지연이 대기 몫에서 빠짐.
- CE-N1: R-N1b 하네스 폴더 만들기 OSError → 통제된 rc 2 (agy ②) · R-N1c RECORD 밖 수 False · 0.0 은 0 이 아님 (agy ③).

시험 고침 (첫 RED 기록 `red_repro_v2` 뒤 · 최종 RED 기록 `red_repro_v2_final` 은 이 바이트로 다시 돈다):
- R-B2j: 훅 래퍼를 precheck **앞에** 둔다 (CE-B3 의 '시작한 스크립트 sha' 대조를 precheck 와 run 이 같은 래퍼로 지나게).
- R-B5b: 끼어드는 자리를 새 판의 `commit-tree` 직전에서 `write-tree` 직전으로 (v2 의 `git commit` 직전은 그대로) — commit-tree 는 tree 를 만든 뒤라
  격리 index 를 시험하지 못한다 (변이 '격리 index 끔' 을 잡게).
- R-B2a · b · d · e · g · i · R-B3a–h · j · R-N1b: rc 2 에 더해 **그 장치의 거부 사유 조각**을 본다 (하네스 stderr · 실행기 run stdout) — 뒤 층
  (O_NOFOLLOW 열기 · 읽기 OSError) 이 대신 막은 rc 2 를 PASS 로 세지 않는다 (변이 증명이 장치 하나하나를 가르게).
- R-B4f: 첫 원인 조각을 'RECORD' 에서 'RECORD 를 열지 못함' 으로 — RECORD 를 링크 따라 열어도 자기 줄 (해시 없음) 의 lstat 이 같은 링크를
  잡아 'RECORD' 조각이 남았다 (개발 변이 점검이 찾음 · 변이 X33 'RECORD 를 링크 따라 읽음' 을 가렸다).

v4 바뀐 기대 (2026-12-21 · 이 사본은 v4 작업 폴더의 것 · RED 기록 red_repro_v2* 는 앞 바이트로 돌았다):
- R-B5c: update-ref 뒤 가지 = 남의 커밋 (새 커밋도 기대 HEAD 도 아님) → 게시 0 이 아니라 미상 (new_commit null · publish_state 미상 · 첫 원인에 '미상')
  — 원장 §194 Z1 (CF-B1 · IF3 의 세 갈래 판정). 앞 판의 new_commit 거짓은 '가지 = 기대 HEAD · update-ref 실패' 의 기대다.
"""
from __future__ import annotations

import argparse
import hashlib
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


def ids(*names):
    def deco(fn):
        fn.ids = names
        return fn
    return deco


def SB(ctx, name, **kw):
    return L.sandbox(ctx["T"], ctx["ROOT"], ctx["code"], name, **kw)


def HR(ctx, sb, mode):
    return L.harness(ctx["H"], sb, mode)


def HRX(ctx, sb, mode):
    """하네스 호출 — 대상이 예외로 끝나면 (rc 대신) 예외 이름을 돌려준다 (그것도 판정 대상)."""
    try:
        return HR(ctx, sb, mode), None
    except Exception as exc:          # noqa: BLE001 — 대상의 예외를 판정 근거로 남긴다
        return None, f"{type(exc).__name__}: {str(exc)[:160]}"


def full(ctx, sb):
    return L.run_full(ctx["H"], sb)


def pre(sb) -> Path:
    return sb["cfg"]["outer"] / "precheck"


def head(sb) -> str:
    return L.git(sb["repo"], "rev-parse", "HEAD")


def mk(ctx, base: str) -> str:
    return base + ctx.get("salt", "")


def _ls(p: Path):
    return sorted(os.listdir(p)) if p.is_dir() else None


# ── CE-B1 — R · E2 소유 ───────────────────────────────────────────────────────────

@ids("R-B1a")
def r_b1a(ctx):
    sb = SB(ctx, "rb1a")
    rc_p = HR(ctx, sb, "precheck")
    E = sb["E"]
    E.mkdir()
    (E / "memo.txt").write_bytes(b"pre-existing E2 memo (not this call's)\n")
    before = L.snapshot(E)
    missing = str(sb["root"] / "no_such_source.py")
    L.edit_plan(sb, lambda p: p["source_sha"].update({missing: "0" * 64}))      # S0 의 읽기 예외 (경로 확인 · E2 있음 대조보다 앞)
    rc = HR(ctx, sb, "run")
    ctx["case"]("R-B1a 이미 있던 E2 (남의 것) + S0 의 앞선 읽기 예외 → rc 2 · E2 바이트 그대로 (STOP.json 0) · R 없음 · add 0 · 커밋 0 (CE-B1)",
                rc_p == 0 and rc == 2 and L.snapshot(E) == before and not sb["R"].exists() and head(sb) == sb["head0"] and L.cached(sb) == "",
                f"rc_p={rc_p} rc={rc} E={_ls(E)} R={sb['R'].exists()} new_commits={L.n_commits(sb)} cached={L.cached(sb)!r}")


@ids("R-B1b")
def r_b1b(ctx):
    sb = SB(ctx, "rb1b")
    E = sb["E"]
    act = "_real_mkdir(T)\nopen(T + '/memo.txt', 'w').write('foreign E2 memo\\n')"          # 실행기가 E2 를 만들기 바로 앞에 남이 먼저 만든다
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.mkdir_hook_pre(str(E), act)), encoding="utf-8")
    rc_p = HR(ctx, sb, "precheck")
    rc = HR(ctx, sb, "run")
    memo = L.read_text(E / "memo.txt")
    ctx["case"]("R-B1b E2 생성 충돌 (남이 먼저 만듦) → rc 2 · 남의 E2 = memo 하나 그대로 (STOP.json · 기록 0) · add 0 · 커밋 0 (CE-B1)",
                rc_p == 0 and rc == 2 and _ls(E) == ["memo.txt"] and memo == "foreign E2 memo\n" and head(sb) == sb["head0"] and L.cached(sb) == "",
                f"rc_p={rc_p} rc={rc} E={(_ls(E) or [])[:8]} new_commits={L.n_commits(sb)} cached={L.cached(sb)!r}")


@ids("R-B1c")
def r_b1c(ctx):
    code = ("import os; e = " + repr(L.E_NEW) + "; os.rename(e, e + '_moved'); os.mkdir(e); "
            "open(e + '/memo.txt', 'w').write('swapped-in E2\\n')")
    sb = SB(ctx, "rb1c", over={"06_install_test": [code]})
    rc, after, stop = full(ctx, sb)
    E = sb["E"]
    ctx["case"]("R-B1c 만든 뒤 E2 를 바꿔치기 (단계 06) → rc 3 · 바꿔 넣은 E2 = memo 하나 그대로 (쓰기 0) · 11_after_commit 0 · add 0 · 커밋 0 (CE-B1)",
                rc == 3 and _ls(E) == ["memo.txt"] and head(sb) == sb["head0"] and L.cached(sb) == "" and not (sb["R"] / "11_after_commit.json").exists(),
                f"rc={rc} E={(_ls(E) or [])[:8]} new_commits={L.n_commits(sb)} after={bool(after)} cached={L.cached(sb)[:80]!r}")


@ids("R-B1d")
def r_b1d(ctx):
    code = "import os, sys; r = sys.argv[1]; os.rename(r, r + '_moved'); os.mkdir(r)"
    sb = SB(ctx, "rb1d", over={"06_install_test": [code, "{R}"]})
    rc, after, stop = full(ctx, sb)
    ctx["case"]("R-B1d 만든 뒤 R 을 바꿔치기 (단계 06) → rc 3 · 바꿔 넣은 R 은 빈 채 (11_after_commit · probe_emit 0) · 커밋 0 (CE-B1)",
                rc == 3 and _ls(sb["R"]) == [] and head(sb) == sb["head0"] and L.cached(sb) == "",
                f"rc={rc} R={(_ls(sb['R']) or [])[:8]} new_commits={L.n_commits(sb)}")


# ── CE-B2 — SP₀ 조상 링크 ─────────────────────────────────────────────────────────
# 하네스 stderr 의 거부 사유 조각 — 그 장치가 첫 거부임을 본다 (첫 RED 기록 뒤 더한 판정 — README '시험 고침')
H_LINK = "SP₀ 의 조상이 링크다"

@ids("R-B2a")
def r_b2a(ctx):
    sb = SB(ctx, "rb2a", sp_mode="parent_link_repo")
    tgt = sb["repo"] / "inner"
    before = L.snapshot(sb["root"])
    rc, exc = HRX(ctx, sb, "precheck")
    ctx["case"]("R-B2a SP₀ 의 부모가 저장소 안 폴더로 가는 링크 → 하네스 precheck rc 2 · 첫 쓰기 전 · 링크 대상 쓰기 0 · 사유 '조상이 링크' (CE-B2)",
                rc == 2 and _ls(tgt) == [] and L.snapshot(sb["root"]) == before and H_LINK in sb.get("harness_stderr", ""),
                f"rc={rc} exc={exc} link_target={_ls(tgt)} stderr={sb.get('harness_stderr', '')[:160]!r}")


@ids("R-B2b")
def r_b2b(ctx):
    sb = SB(ctx, "rb2b", sp_mode="ancestor_link_out")
    tgt = sb["root"] / "real_a" / "b"
    before = L.snapshot(sb["root"])
    rc, exc = HRX(ctx, sb, "precheck")
    ctx["case"]("R-B2b SP₀ 의 조상 (부모의 부모) 이 저장소 밖 진짜 폴더로 가는 링크 → 하네스 precheck rc 2 · 링크 대상 쓰기 0 · 사유 '조상이 링크' (CE-B2)",
                rc == 2 and _ls(tgt) == [] and L.snapshot(sb["root"]) == before and H_LINK in sb.get("harness_stderr", ""),
                f"rc={rc} exc={exc} link_target={_ls(tgt)} stderr={sb.get('harness_stderr', '')[:160]!r}")


def _swap_parent_to_link(sb):
    P = sb["root"] / "P"
    os.rename(P, sb["root"] / "P_real")
    os.symlink(sb["root"] / "P_real", P)
    return sb["root"] / "P_real" / "sp"


@ids("R-B2c")
def r_b2c(ctx):
    sb = SB(ctx, "rb2c", sp_mode="nested")
    rc_p = HR(ctx, sb, "precheck")
    real_sp = _swap_parent_to_link(sb)                  # precheck 는 진짜 부모로 · 그 뒤 부모 자리를 (옮긴) 진짜 폴더로 가는 링크로
    before = L.snapshot(real_sp)
    r = L.run_direct(sb, "run")
    ctx["case"]("R-B2c precheck 뒤 SP₀ 의 부모가 링크로 바뀜 → 실행기 run (하네스 없이) rc 2 · 첫 쓰기 전 (R · E2 없음 · 링크 대상 쓰기 0) · sp_ancestor_link (CE-B2)",
                rc_p == 0 and r.returncode == 2 and L.snapshot(real_sp) == before and not sb["E"].exists() and "sp_ancestor_link" in r.stdout,
                f"rc_p={rc_p} rc={r.returncode} R={(real_sp / 'reil_env18').exists()} E={sb['E'].exists()} out={r.stdout[-200:]!r}")


@ids("R-B2d")
def r_b2d(ctx):
    sb = SB(ctx, "rb2d", sp_mode="nested")
    rc_p = HR(ctx, sb, "precheck")
    real_sp = _swap_parent_to_link(sb)
    before = L.snapshot(real_sp)
    rc, exc = HRX(ctx, sb, "run")
    ctx["case"]("R-B2d precheck 뒤 SP₀ 의 부모가 링크로 바뀜 → 하네스 run rc 2 · 출력 폴더 run/ · R · E2 만들지 않음 · 사유 '조상이 링크' (CE-B2)",
                rc_p == 0 and rc == 2 and L.snapshot(real_sp) == before and not sb["E"].exists() and H_LINK in sb.get("harness_stderr", ""),
                f"rc_p={rc_p} rc={rc} exc={exc} run_dir={(real_sp / 'c4env18r_outer' / 'run').exists()} R={(real_sp / 'reil_env18').exists()} "
                f"stderr={sb.get('harness_stderr', '')[:160]!r}")


@ids("R-B2e")
def r_b2e(ctx):
    sb = SB(ctx, "rb2e", sp_mode="parent_in_repo")
    tgt = sb["repo"] / "inner"
    before = L.snapshot(sb["root"])
    rc, exc = HRX(ctx, sb, "precheck")
    ctx["case"]("R-B2e SP₀ 의 부모가 저장소 안 진짜 폴더 → 하네스 precheck rc 2 · 저장소 안 쓰기 0 · 사유 '저장소 안' (CE-B2)",
                rc == 2 and _ls(tgt) == [] and L.snapshot(sb["root"]) == before and "SP₀ 의 부모가 저장소 안이다" in sb.get("harness_stderr", ""),
                f"rc={rc} exc={exc} inner={_ls(tgt)} stderr={sb.get('harness_stderr', '')[:160]!r}")


@ids("R-B2f")
def r_b2f(ctx):
    sb = SB(ctx, "rb2f", sp_mode="parent_in_repo")
    L.pre_outer(sb)                                     # 하네스 대신 SP₀ · 출력 폴더 (저장소 안) — 실행기 자신의 확인을 본다
    r = L.run_direct(sb, "precheck")
    ctx["case"]("R-B2f (하네스 없이) 실행기 precheck — SP₀ 의 부모가 저장소 안 → rc 2 · sp_parent_in_repo (CE-B2)",
                r.returncode == 2 and "sp_parent_in_repo" in r.stdout, f"rc={r.returncode} out={r.stdout[-300:]!r}")


@ids("R-B2g")
def r_b2g(ctx):
    sb = SB(ctx, "rb2g", sp_mode="dotdot")
    before = L.snapshot(sb["root"])
    rc, exc = HRX(ctx, sb, "precheck")
    ctx["case"]("R-B2g SP₀ 의 부모 문자열에 '..' (realpath ≠ 고정 문자열) → 하네스 precheck rc 2 · 쓰기 0 · 사유 '실제 경로' (CE-B2)",
                rc == 2 and L.snapshot(sb["root"]) == before and "실제 경로가 고정 문자열과 다르다" in sb.get("harness_stderr", ""),
                f"rc={rc} exc={exc} P={_ls(sb['root'] / 'P')} stderr={sb.get('harness_stderr', '')[:160]!r}")


@ids("R-B2h")
def r_b2h(ctx):
    sb = SB(ctx, "rb2h", sp_mode="dotdot")
    L.pre_outer(sb)
    r = L.run_direct(sb, "precheck")
    ctx["case"]("R-B2h (하네스 없이) 실행기 precheck — SP₀ 의 부모 문자열에 '..' → rc 2 · sp_parent_realpath (CE-B2)",
                r.returncode == 2 and "sp_parent_realpath" in r.stdout, f"rc={r.returncode} out={r.stdout[-300:]!r}")


@ids("R-B2i")
def r_b2i(ctx):
    H = ctx["H"]
    sb = SB(ctx, "rb2i", sp_mode="nested")
    alt = sb["root"] / "alt"
    alt.mkdir()
    P = sb["root"] / "P"
    real = H.refusal

    def racing(cfg, mode):                              # 경로 확인은 통과 · 그 직후 (첫 mkdir 전) 부모 자리를 다른 폴더로 가는 링크로
        why = real(cfg, mode)
        if why is None:
            os.rename(P, sb["root"] / "P_real")
            os.symlink(alt, P)
        return why
    H.refusal = racing
    try:
        rc, exc = HRX(ctx, sb, "precheck")
    finally:
        H.refusal = real
    ctx["case"]("R-B2i 하네스 경로 확인 뒤 · 첫 쓰기 전에 부모가 링크로 바뀜 (경쟁) → 링크를 따라가지 않는 생성 (O_NOFOLLOW · dir_fd) 이 rc 2 · 링크 대상 쓰기 0 · 사유 '만들지 못함' (CE-B2)",
                rc == 2 and _ls(alt) == [] and _ls(sb["root"] / "P_real") == [] and "출력 폴더를 만들지 못함" in sb.get("harness_stderr", ""),
                f"rc={rc} exc={exc} alt={_ls(alt)} P_real={_ls(sb['root'] / 'P_real')} stderr={sb.get('harness_stderr', '')[:160]!r}")


@ids("R-B2j")
def r_b2j(ctx):
    sb = SB(ctx, "rb2j", sp_mode="nested")
    P, P2 = sb["root"] / "P", sb["root"] / "P2"
    (P2 / "sp").mkdir(parents=True)
    act = f"import os as _x\n_x.rename({str(P)!r}, {str(P) + '_real'!r})\n_x.symlink({str(P2)!r}, {str(P)!r})"
    # 훅 래퍼는 precheck 앞에 둔다 — 훅은 R 을 만들 때만 돈다 (precheck 는 R 을 만들지 않음) · 시작한 스크립트 (래퍼) 가 precheck 와 run 에서 같아야
    # CE-B3 대조 (바깥 반환의 runner_sha256_at_launch) 를 지난다 (첫 RED 기록 뒤 고친 순서 — README '시험 고침')
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.mkdir_hook_pre(str(sb["R"]), act)), encoding="utf-8")
    rc_p = HR(ctx, sb, "precheck")
    rc, exc = HRX(ctx, sb, "run")
    ctx["case"]("R-B2j 실행기가 R 을 만드는 순간 SP₀ 의 부모가 링크로 바뀜 (경쟁) → R 은 확인한 폴더 안에만 · 바뀐 경로의 정체 다름 → rc 3 · 링크 대상 쓰기 0 · E2 없음 (CE-B2 · B1)",
                rc_p == 0 and rc == 3 and _ls(P2 / "sp") == [] and not sb["E"].exists() and head(sb) == sb["head0"],
                f"rc_p={rc_p} rc={rc} exc={exc} P2/sp={_ls(P2 / 'sp')} E={sb['E'].exists()}")


# ── CE-B3 — precheck 사본 ─────────────────────────────────────────────────────────

B3_SET = "precheck 기록 폴더가 정확히 셋"
B3_REG = "stderr.log 이 링크 아닌 일반 파일 (링크 수 1) 이 아니다"
B3_FIELD = '"precheck 바깥 반환이 지금 값 · 읽은 바이트와 다르다": '


def _redump(p: Path, fn) -> None:
    j = json.loads(p.read_text(encoding="utf-8"))
    fn(j)
    p.write_text(json.dumps(j, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")


def _b3(ctx, name, label, tamper, need):
    """need = 실행기 run stdout (S0 문제 목록) 에 모두 있어야 할 거부 사유 조각 — 그 장치가 첫 거부임을 본다 (다른 층이 대신 막은 rc 2 를 PASS 로
    세지 않는다 · 첫 RED 기록 뒤 더한 판정 — README '시험 고침')."""
    sb = SB(ctx, name)
    rc_p = HR(ctx, sb, "precheck")
    note = tamper(sb, pre(sb))
    rc = HR(ctx, sb, "run")
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
    miss = [n for n in need if n not in out]
    ctx["case"](label, rc_p == 0 and rc == 2 and not sb["E"].exists() and not sb["R"].exists() and head(sb) == sb["head0"] and not miss,
                f"rc_p={rc_p} rc={rc} E={sb['E'].exists()} R={sb['R'].exists()} new_commits={L.n_commits(sb)} note={note} 없는_사유={miss} out={out[-160:]!r}")


def _t_extra(sb, d):
    (d / "extra.txt").write_text("extra\n")


def _t_missing(sb, d):
    (d / "stderr.log").unlink()


def _t_link(sb, d):
    m = sb["root"] / "marker_b3c.txt"
    m.write_text("MARKER-B3C outside\n")
    (d / "stderr.log").unlink()
    os.symlink(m, d / "stderr.log")


def _t_stdout(sb, d):
    j = json.loads((d / "stdout.log").read_text(encoding="utf-8"))
    (d / "stdout.log").write_text(json.dumps(j, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")   # 같은 내용 · 다른 바이트


def _t_harness_sha(sb, d):
    _redump(d / "outer_return.json", lambda j: j.update({"harness_sha256": "0" * 64}))


def _t_identity(sb, d):
    out = json.loads((d / "stdout.log").read_text(encoding="utf-8"))
    ident = dict(out.get("identity") or {}, approval_block_sha256="0" * 64, request_commit="1" * 40)
    out["identity"] = ident
    if isinstance((out.get("info") or {}).get("approval"), dict):
        out["info"]["approval"]["user_text"] = "forged other approval"
    b = (json.dumps(out, ensure_ascii=False, indent=1, default=str) + "\n").encode("utf-8")
    (d / "stdout.log").write_bytes(b)
    _redump(d / "outer_return.json", lambda j: j.update({"stdout": {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}}))
    return "stdout · outer_return 앞뒤 맞춤"


def _t_hardlink(sb, d):
    os.link(d / "stderr.log", sb["root"] / "hl_outside.log")      # 같은 바이트 · 링크 수 2 (밖에서 바꿀 수 있는 이름)


def _t_argv(sb, d):
    _redump(d / "outer_return.json", lambda j: j.update({"argv": [x for x in j.get("argv", []) if x != "-B"]}))


def _t_fifo(sb, d):
    (d / "stderr.log").unlink()
    os.mkfifo(d / "stderr.log")


@ids("R-B3a")
def r_b3a(ctx):
    _b3(ctx, "rb3a", "R-B3a precheck 폴더에 남는 파일 (extra.txt) → run rc 2 · 사본 · E2 · R 만들지 않음 · 사유 '정확히 셋' (CE-B3)", _t_extra, [B3_SET])


@ids("R-B3b")
def r_b3b(ctx):
    _b3(ctx, "rb3b", "R-B3b precheck 폴더에 stderr.log 없음 → run rc 2 · E2 · R 만들지 않음 · 사유 '정확히 셋' (CE-B3)", _t_missing, [B3_SET])


@ids("R-B3c")
def r_b3c(ctx):
    _b3(ctx, "rb3c", "R-B3c precheck 의 stderr.log 가 밖 파일로 가는 링크 → run rc 2 · 링크 대상 바이트를 사본으로 옮기지 않음 · E2 없음 · 사유 = lstat 링크 (CE-B3)",
        _t_link, [B3_REG, "mode 0o120"])


@ids("R-B3d")
def r_b3d(ctx):
    _b3(ctx, "rb3d", "R-B3d precheck stdout.log 바이트가 바깥 반환의 크기 · sha 와 다름 (같은 내용 · 다른 들여쓰기) → run rc 2 · E2 없음 · 사유 칸 stdout (CE-B3)",
        _t_stdout, [B3_FIELD + '"stdout"'])


@ids("R-B3e")
def r_b3e(ctx):
    _b3(ctx, "rb3e", "R-B3e 바깥 반환의 harness_sha256 이 지금 하네스와 다름 → run rc 2 · E2 없음 · 사유 칸 harness_sha256 (CE-B3)", _t_harness_sha,
        [B3_FIELD + '"harness_sha256"'])


@ids("R-B3f")
def r_b3f(ctx):
    _b3(ctx, "rb3f", "R-B3f 앞뒤가 맞는 위조 (다른 승인 identity · stdout sha 를 바깥 반환에 맞춤) → run rc 2 · E2 없음 · 사유 = identity 대조 (CE-B3)", _t_identity,
        ["precheck 의 요청 · 승인 identity 가 지금과 다르다"])


@ids("R-B3g")
def r_b3g(ctx):
    _b3(ctx, "rb3g", "R-B3g precheck 의 stderr.log 가 하드링크 (링크 수 2 · 같은 바이트) → run rc 2 · E2 없음 · 사유 = 링크 수 2 (CE-B3)", _t_hardlink,
        [B3_REG, "링크 수 2) — 열지 않는다"])


@ids("R-B3h")
def r_b3h(ctx):
    _b3(ctx, "rb3h", "R-B3h 바깥 반환의 argv 가 지금 호출과 다름 (-B 빠짐) → run rc 2 · E2 없음 · 사유 칸 argv (CE-B3)", _t_argv, [B3_FIELD + '"argv"'])


@ids("R-B3j")
def r_b3j(ctx):
    _b3(ctx, "rb3j", "R-B3j precheck 의 stderr.log 가 FIFO → run rc 2 · 열지 않고 (lstat) 거부 · E2 없음 · 사유 = lstat FIFO (CE-B3 '예상 밖 읽기 0')", _t_fifo,
        [B3_REG, "mode 0o10"])


@ids("R-B3i")
def r_b3i(ctx):
    sb = SB(ctx, "rb3i")
    p = pre(sb)
    act = f"open({str(p / 'stdout.log')!r}, 'ab').write(b'\\n')"     # E2 를 만드는 순간 (대조 뒤 · 사본 전) precheck stdout.log 끝에 한 줄
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.mkdir_hook_pre(str(sb["E"]), act)), encoding="utf-8")
    rc_p = HR(ctx, sb, "precheck")
    want = (L.jload(p / "outer_return.json") or {}).get("stdout", {}).get("sha256")
    rc = HR(ctx, sb, "run")
    cp = sb["E"] / "00_precheck_before_t0" / "stdout.log"
    got = L.sha(cp) if cp.is_file() else None
    ctx["case"]("R-B3i 대조 뒤 · 사본 전에 precheck stdout.log 가 바뀜 → E2 의 사본 = 대조한 바이트 (바깥 반환의 sha) · run rc 0 (CE-B3)",
                rc_p == 0 and rc == 0 and want is not None and got == want and L.sha(p / "stdout.log") != want,
                f"rc_p={rc_p} rc={rc} want={str(want)[:12]} copy={str(got)[:12]} now={L.sha(p / 'stdout.log')[:12]}")


# ── CE-B4 — 해시 없는 등록 파일 ──────────────────────────────────────────────────────

SCI = "r + '/" + L.SCI_AREA + "/'"
TT = "r + '/" + L.TT_AREA + "/'"


def _b4(ctx, name, label, code, must):
    sb = SB(ctx, name, over={"06_install_test": ["import os, sys; r = sys.argv[1]\n" + code, "{R}"]})
    rc, after, stop = full(ctx, sb)
    reason = stop.get("reason", "")
    rep = L.jload(sb["E"] / "09e_hashless_rows.json") or {}
    ctx["case"](label, rc == 1 and stop.get("step") == "09e_hashless_rows" and all(m in reason for m in must) and rep.get("ok") is False
                and after.get("ok") is False and "정지 기록" in L.git(sb["repo"], "log", "-1", "--format=%s"),
                f"rc={rc} stop={stop} rep_ok={rep.get('ok')}")


@ids("R-B4a")
def r_b4a(ctx):
    _b4(ctx, "rb4a", "R-B4a 과학 영역 pyc (해시 없는 줄) 가 끊긴 링크 → 09e 에서 멈춤 · 첫 원인 = 그 줄 (CE-B4)",
        f"p = {SCI} + {L.SCI_PYC!r}\nos.remove(p)\nos.symlink(p + '.nowhere', p)", ["science", "링크", L.SCI_PYC])


@ids("R-B4b")
def r_b4b(ctx):
    _b4(ctx, "rb4b", "R-B4b 과학 영역 pyc 가 같은 바이트의 다른 파일로 가는 링크 (lexists 는 통과) → 09e 멈춤 (링크 아닌 일반 파일 · CE-B4)",
        f"p = {SCI} + {L.SCI_PYC!r}\nb = open(p, 'rb').read()\nos.remove(p)\nopen(r + '/same.pyc', 'wb').write(b)\nos.symlink(r + '/same.pyc', p)",
        ["science", "링크"])


@ids("R-B4c")
def r_b4c(ctx):
    _b4(ctx, "rb4c", "R-B4c 과학 영역 pyc 자리가 폴더 → 09e 멈춤 (CE-B4)",
        f"p = {SCI} + {L.SCI_PYC!r}\nos.remove(p)\nos.mkdir(p)", ["science", "폴더"])


@ids("R-B4d")
def r_b4d(ctx):
    _b4(ctx, "rb4d", "R-B4d 과학 영역 pyc 가 없음 → 09e 멈춤 (CE-B4)", f"os.remove({SCI} + {L.SCI_PYC!r})", ["science", "없음"])


@ids("R-B4e")
def r_b4e(ctx):
    _b4(ctx, "rb4e", "R-B4e 시험 도구 영역 (pytest_t) pyc 가 끊긴 링크 → 09e 멈춤 (영역 둘 다 · CE-B4)",
        f"p = {TT} + {L.TT_PYC!r}\nos.remove(p)\nos.symlink(p + '.nowhere', p)", ["test_tools", "링크", L.TT_PYC])


@ids("R-B4f")
def r_b4f(ctx):
    _b4(ctx, "rb4f", "R-B4f RECORD 자체가 같은 바이트의 링크 → 09e 멈춤 (RECORD 는 O_NOFOLLOW 로 읽는다 · CE-B4)",
        f"q = {SCI} + {L.SCI_REC!r}\nb = open(q, 'rb').read()\nos.remove(q)\nopen(r + '/rec_copy', 'wb').write(b)\nos.symlink(r + '/rec_copy', q)",
        ["science", "RECORD 를 열지 못함"])         # 열기 (O_NOFOLLOW) 가 첫 원인 — 자기 줄 lstat 이 잡는 것과 가려 본다 (시험 고침 · 변이 X33)


@ids("R-B4g")
def r_b4g(ctx):
    _b4(ctx, "rb4g", "R-B4g 해시 없는 줄이 '..' 로 영역 밖 (있는 파일) → 09e 멈춤 (CE-B4)",
        f"open(r + '/venv/lib/python3.11/escape.pyc', 'wb').write(b'x')\nopen({SCI} + {L.SCI_REC!r}, 'a').write('../escape.pyc,,\\n')",
        ["science", "영역 밖", "../escape.pyc"])


@ids("R-B4h")
def r_b4h(ctx):
    _b4(ctx, "rb4h", "R-B4h pyc 의 중간 경로 (__pycache__) 가 진짜 폴더로 가는 링크 → 09e 멈춤 (CE-B4)",
        f"d = {SCI} + 'numpy/__pycache__'\nos.rename(d, r + '/pyc_real')\nos.symlink(r + '/pyc_real', d)", ["science", "중간 경로"])


@ids("R-B4i")
def r_b4i(ctx):
    _b4(ctx, "rb4i", "R-B4i RECORD 자기 줄 꼴 (….dist-info/RECORD · 해시 없음) 이 없는 파일 → 09e 멈춤 (자기 줄도 건너뛰지 않음 · CE-B4)",
        f"open({SCI} + {L.SCI_REC!r}, 'a').write('numpy-9.9.9.dist-info/RECORD,,\\n')", ["science", "없음", "numpy-9.9.9.dist-info/RECORD"])


# ── CE-B5 — S10 시각 · 커밋 범위 ─────────────────────────────────────────────────────

def _move_head(repo, msg, out):
    g = f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}'"
    return (f"t=$({g} rev-parse 'HEAD^{{tree}}'); n=$(printf '{msg}\\n' | {g} commit-tree \"$t\" -p HEAD); "
            f"{g} update-ref HEAD \"$n\"; printf '%s\\n' \"$n\" > '{out}'")


@ids("R-B5a")
def r_b5a(ctx):
    sb = SB(ctx, "rb5a", s10_allot=9.0)
    once = sb["root"] / "b5a.once"
    body = (f"case \"$*\" in\n  *\" diff --cached \"*)\n"
            f"    if [ -e '{sb['E']}/10_end.json' ] && [ ! -e '{once}' ]; then : > '{once}'; sleep 5.5; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    rc, after, stop = full(ctx, sb)
    adds = [ln for ln in L.git_log_lines(sb) if " add " in f" {ln} "]
    ctx["case"]("R-B5a S10 의 cached 조회 중 남은 시간이 5 s 아래로 (5.5 s 지연) → index 를 바꾸는 단계마다 바로 앞에서 다시 잼 → git add 0 · 커밋 0 · index 그대로 (CE-B5)",
                once.exists() and rc == 1 and not adds and head(sb) == sb["head0"] and L.cached(sb) == ""
                and "5 s 미만" in (after.get("commit") or {}).get("skipped_reason", ""),
                f"rc={rc} delayed={once.exists()} adds={adds[:2]} new_commits={L.n_commits(sb)} cached={L.cached(sb)[:80]!r} commit={str(after.get('commit'))[:200]}")


@ids("R-B5b")
def r_b5b(ctx):
    sb = SB(ctx, "rb5b")
    once, repo = sb["root"] / "b5b.once", sb["repo"]
    # 끼어드는 자리: v2 = `git commit -q -F -` 직전 · 새 판 = `write-tree` 직전 (격리 index 의 tree 를 만들기 바로 앞 — 격리가 없으면 남의 스테이지가
    # 그 tree 에 든다). 첫 RED 기록 뒤 commit-tree 에서 write-tree 로 옮김 (commit-tree 는 tree 를 만든 뒤라 격리를 시험하지 못함 — README '시험 고침')
    body = (f"case \"$*\" in\n  *\" commit -q -F -\"*|*\" write-tree\")\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; printf 'foreign\\n' > '{repo}/notes_foreign.txt'; "
            f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}' add notes_foreign.txt; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    rc, after, stop = full(ctx, sb)
    files = L.committed(sb)
    ctx["case"]("R-B5b tree 를 만들기 직전 (v2: 커밋 직전) 남이 실제 index 에 범위 밖 파일을 스테이지 → 새 커밋 = E2 만 (격리 index) · 남의 스테이지는 그대로 남음 (CE-B5)",
                once.exists() and L.n_commits(sb) == 1 and bool(files) and all(f.startswith(L.E_NEW + "/") for f in files)
                and L.cached(sb) == "notes_foreign.txt",
                f"rc={rc} staged_by_other={once.exists()} new_commits={L.n_commits(sb)} foreign_committed={'notes_foreign.txt' in files} "
                f"cached={L.cached(sb)[:80]!r} stop={stop}")


@ids("R-B5c")
def r_b5c(ctx):
    sb = SB(ctx, "rb5c")
    once, moved = sb["root"] / "b5c.once", sb["root"] / "b5c.moved"
    body = (f"case \"$*\" in\n  *\" commit -q -F -\"*|*\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; {_move_head(sb['repo'], 'moved by another writer', moved)}; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    rc, after, stop = full(ctx, sb)
    mv = L.read_text(moved).strip()
    c = after.get("commit") or {}
    # v4 바뀐 기대 (2026-12-21 · 원장 §194 Z1 · CF-IF3): update-ref 뒤 가지 값이 새 커밋도 기대 HEAD 도 아니다 (남의 커밋) → 게시 0 이 아니라 미상
    # (new_commit null · publish_state 미상 · reset 0 · 첫 원인에 '미상' 과 update-ref). 앞 판의 기대 (new_commit 거짓) 는 '가지 = 기대 HEAD 이고
    # update-ref 실패' 일 때만 맞다 (그 꼴은 T9b · T87 이 본다).
    ctx["case"]("R-B5c 커밋 게시 직전 남이 HEAD 를 옮김 → 기대 HEAD 대조 (update-ref CAS) 가 거부 · 실행기 커밋은 가지에 없음 · 첫 원인 S10 · rc 1 (CE-B5) · "
                "v4: 가지 = 남의 커밋 → 미상 (new_commit null · reset 0)",
                bool(mv) and head(sb) == mv and L.n_commits(sb) == 1 and rc == 1 and stop.get("step") == "S10"
                and "update-ref" in stop.get("reason", "") and "미상" in stop.get("reason", "") and "new_commit" in c and c.get("new_commit") is None
                and c.get("publish_state") == "미상",
                f"rc={rc} moved={mv[:12]} head={head(sb)[:12]} new_commits={L.n_commits(sb)} stop={stop} state={c.get('publish_state')}")


@ids("R-B5d")
def r_b5d(ctx):
    sb = SB(ctx, "rb5d")
    once, moved = sb["root"] / "b5d.once", sb["root"] / "b5d.moved"
    body = (f"case \"$*\" in\n  *\" commit -q -F -\"*|*\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; /usr/bin/git \"$@\"; rc=$?; if [ $rc -eq 0 ]; then "
            f"{_move_head(sb['repo'], 'right after publish', moved)}; fi; exit $rc; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    rc, after, stop = full(ctx, sb)
    mv = L.read_text(moved).strip()
    ctx["case"]("R-B5d 게시 직후 남이 HEAD 를 또 옮김 → 게시 뒤 확인 (HEAD = 새 커밋) 이 잡음 · 첫 원인 S10 · ok 아님 · rc 1 (커밋은 남김 · CE-B5)",
                bool(mv) and head(sb) == mv and L.n_commits(sb) == 2 and rc == 1 and stop.get("step") == "S10" and after.get("ok") is False,
                f"rc={rc} moved={mv[:12]} new_commits={L.n_commits(sb)} stop={stop} ok={after.get('ok')}")


# ── CE-IF1 — rc · 부분 출력 ────────────────────────────────────────────────────────

def _probs(sb) -> str:
    try:
        return " ".join(map(str, L.precheck_problems(sb)))
    except json.JSONDecodeError:
        return "<precheck stdout 이 JSON 아님>"


@ids("R-IF1a")
def r_if1a(ctx):
    sb = SB(ctx, "rif1a")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" diff --name-only \"*) exit 128 ;;\nesac\n")
    rc = HR(ctx, sb, "precheck")
    p = _probs(sb)
    ctx["case"]("R-IF1a 보호 경로 git diff --name-only 실패 (rc 128 · 빈 출력) → precheck rc 2 · 실패를 문제로 ('바뀐 경로 0' 으로 보지 않음 · CE-IF1)",
                rc == 2 and "diff --name-only" in p, f"rc={rc} probs={p[:300]}")


@ids("R-IF1b")
def r_if1b(ctx):
    sb = SB(ctx, "rif1b")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" status --porcelain=v1 --untracked-files=all\") echo 'fatal: simulated' >&2; exit 128 ;;\nesac\n")
    rc = HR(ctx, sb, "precheck")
    p = _probs(sb)
    ctx["case"]("R-IF1b 전체 git status 실패 (rc 128) → precheck rc 2 · 실패를 문제로 (CE-IF1)", rc == 2 and "git status" in p, f"rc={rc} probs={p[:300]}")


@ids("R-IF1c")
def r_if1c(ctx):
    sb = SB(ctx, "rif1c")
    body = (f"case \"$*\" in\n  *\" status --porcelain=v1 --untracked-files=all\")\n"
            f"    if [ -e '{sb['E']}/09d_env_gate.json' ]; then echo 'fatal: simulated' >&2; exit 128; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)
    rc, after, stop = full(ctx, sb)
    ctx["case"]("R-IF1c S10 의 전체 git status 실패 → 첫 원인 S10 · 커밋 시도 0 · HEAD 그대로 (빈 출력을 '변경 0' 으로 보지 않음 · CE-IF1)",
                rc == 1 and stop.get("step") == "S10" and "git status" in stop.get("reason", "") and head(sb) == sb["head0"]
                and (after.get("commit") or {}).get("attempted") is False, f"rc={rc} stop={stop} new_commits={L.n_commits(sb)}")


@ids("R-IF1d")
def r_if1d(ctx):
    sb = SB(ctx, "rif1d")
    L.edit_plan(sb, lambda p: p.update({"dpkg_query": ["/bin/sh", "-c", 'dpkg-query "$@"; exit 1', "sh", "-W", "-f=${Version}"]}))
    rc = HR(ctx, sb, "precheck")
    p = _probs(sb)
    ctx["case"]("R-IF1d dpkg-query 가 맞는 판 문자열을 내고 rc 1 → precheck rc 2 (rc 와 출력 둘 다 · CE-IF1)", rc == 2 and "deb" in p, f"rc={rc} probs={p[:300]}")


@ids("R-IF1e")
def r_if1e(ctx):
    sb = SB(ctx, "rif1e")
    L.edit_plan(sb, lambda p: p.update({"dpkg_v": ["/bin/sh", "-c", 'dpkg -V "$@"; exit 1', "sh"]}))
    rc = HR(ctx, sb, "precheck")
    p = _probs(sb)
    ctx["case"]("R-IF1e dpkg -V 가 11 월과 같은 stdout 을 내고 rc 1 → precheck rc 2 (rc 0 이어야 · CE-IF1)", rc == 2 and "dpkg_verify" in p,
                f"rc={rc} probs={p[:300]}")


@ids("R-IF1f")
def r_if1f(ctx):
    sb = SB(ctx, "rif1f")
    once = sb["root"] / "du.once"
    du = (f"if [ -e '{sb['E']}/02_download_science.meta.json' ] && [ ! -e '{once}' ]; then : > '{once}'; "
          "printf '123\\t%s\\n' \"$2\"; exit 1; fi\n")
    L.fake_bin(sb, du_body=du)
    rc, after, stop = full(ctx, sb)
    ctx["case"]("R-IF1f du 가 부분 합계 (123) 를 내고 rc 1 → 그 디스크 표본 (S2) 에서 멈춤 · 첫 원인에 du (부분 합계를 '한도 안' 으로 보지 않음 · CE-IF1)",
                once.exists() and rc == 1 and stop.get("step") == "S2" and "du" in stop.get("reason", ""), f"rc={rc} stop={stop}")


@ids("R-IF1g")
def r_if1g(ctx):
    sb = SB(ctx, "rif1g")
    L.fake_bin(sb)
    rc, after, stop = full(ctx, sb)
    lines = L.git_log_lines(sb)
    bad = [ln for ln in lines if "--no-optional-locks" not in ln.split()]
    ctx["case"]("R-IF1g 실행기의 git 은 모두 Run.git 경유 (--no-optional-locks · rc 확인) — 날 git show · commit 0 · run rc 0 (CE-IF1)",
                rc == 0 and bool(lines) and not bad, f"rc={rc} n={len(lines)} without_flag={[b[:90] for b in bad[:3]]}")


# ── CE-IF2 — 하네스 · 실행기 시각 · 남은 자손 ───────────────────────────────────────────

@ids("R-IF2a")
def r_if2a(ctx):
    H = ctx["H"]
    sb = SB(ctx, "rif2a", harness_limit=5.0, fake_runner=f"import time\ntime.sleep(60)  # {mk(ctx, 'RIF2A_')}\n")
    L.pre_outer(sb)
    real, calls = H.sha, []

    def slow_sha(p):                                      # 준비 (sha 계산) 가 4 s 늦어짐
        if not calls:
            time.sleep(4.0)
        calls.append(str(p))
        return real(p)
    H.sha = slow_sha
    t = time.monotonic()
    try:
        rc, exc = HRX(ctx, sb, "run")
    finally:
        H.sha = real
    wall = time.monotonic() - t
    left = L.leftover(mk(ctx, "RIF2A_"))
    L.cleanup(mk(ctx, "RIF2A_"))
    ctx["case"]("R-IF2a 하네스 준비가 4 s 늦어짐 (상한 5 s) → 실행기 대기는 남은 몫만 → rc 124 · 하네스 시작부터 반환까지 ≤ 상한 + 1.5 s (CE-IF2)",
                rc == 124 and wall <= 5.0 + 1.5 and not left, f"rc={rc} exc={exc} wall={wall:.2f}s sha_calls={len(calls)} left={left}")


@ids("R-IF2b")
def r_if2b(ctx):
    H = ctx["H"]
    sb = SB(ctx, "rif2b", fake_runner="import sys\nsys.exit(0)\n")
    L.pre_outer(sb)
    late = {"ppid": 1, "pgrp": 1, "sid": 1, "state": "S", "comm": "late_child", "start": 424242}
    views = iter([{}, {4242: late}])                       # 첫 표본엔 없고 둘째 표본에만 보이는 자손 (그 뒤 없음)
    saved = (H.live_descendants, H.signal_exact, H.reap_orphans)
    sent = []
    try:
        H.live_descendants = lambda me: next(views, {})
        H.signal_exact = lambda pid, start, sig: sent.append((pid, start, int(sig))) or True
        H.reap_orphans = lambda me, keep: None
        rc, exc = HRX(ctx, sb, "run")
    finally:
        H.live_descendants, H.signal_exact, H.reap_orphans = saved
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    ctx["case"]("R-IF2b 실행기는 rc 0 으로 끝났는데 첫 표본 뒤에만 보인 자손 → 정상 rc 0 아님 (126 · 정리 중 본 자손을 모두 모음 · CE-IF2)",
                rc == 126 and outer.get("leftover_after_exit") is True, f"rc={rc} exc={exc} sent={sent} leftover={outer.get('leftover_after_exit')}")


@ids("R-IF2c")
def r_if2c(ctx):
    m = mk(ctx, "RIF2C_SLOW")
    sb = SB(ctx, "rif2c", over={"05_install_science": [f"import time; time.sleep(30)  # {m}"]}, allot={"S5": 5.0})
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.slow_popen_pre(m, 3.0)), encoding="utf-8")
    rc, after, stop = full(ctx, sb)
    meta = L.jload(sb["E"] / "05_install_science.meta.json") or {}
    span = (meta.get("end_rel") or 0) - (meta.get("start_rel") or 0)
    left = L.leftover(m)
    L.cleanup(m)
    ctx["case"]("R-IF2c 실행기 자식의 준비 (Popen) 가 3 s 늦어짐 (S5 배정 5 s) → 대기는 Popen 뒤 다시 잰 남은 몫 → 시작 기록부터 끝까지 ≤ 배정 + 1.5 s · timeout 멈춤 (CE-IF2)",
                rc == 1 and stop.get("step") == "05_install_science" and "timeout" in stop.get("reason", "") and 0 < span <= 5.0 + 1.5 and not left,
                f"rc={rc} span={span:.2f}s stop={stop} left={left}")


# ── CE-N1 ② ③ ────────────────────────────────────────────────────────────────────

@ids("R-N1b")
def r_n1b(ctx):
    H = ctx["H"]
    real = os.mkdir
    res = {}
    for label, sp_pre, deny in (("precheck-sp", False, "sp"), ("run-out", True, "run")):
        sb = SB(ctx, f"rn1b_{label}")
        if sp_pre:
            L.pre_outer(sb)

        def denied(path, mode=0o777, *, dir_fd=None, _deny=deny, _root=str(sb["root"])):
            p = os.fsdecode(path)
            full_p = p if dir_fd is None or p.startswith("/") else os.path.join(os.readlink(f"/proc/self/fd/{dir_fd}"), p)
            if os.path.basename(p) == _deny and full_p.startswith(_root + os.sep):
                raise PermissionError(13, "simulated permission denied", p)
            return real(path, mode, dir_fd=dir_fd) if dir_fd is not None else real(path, mode)
        os.mkdir = denied
        try:
            rc, exc = HRX(ctx, sb, label.split("-")[0])
        finally:
            os.mkdir = real
        res[label] = (rc, exc, sb.get("harness_stderr", ""))
    ok = all(rc == 2 and exc is None and "출력 폴더를 만들지 못함" in err for rc, exc, err in res.values())
    ctx["case"]("R-N1b 하네스가 SP₀ (precheck) · run 출력 폴더를 만들다 OSError → 잡힌 예외 없이 통제된 rc 2 · stderr 사유 '만들지 못함' (agy CE-N1 ②)", ok,
                f"{ {k: (rc, exc, err[-160:]) for k, (rc, exc, err) in res.items()} }")


@ids("R-N1c")
def r_n1c(ctx):
    sb = SB(ctx, "rn1c", over={"09a_records": L.rec09a(sci=False, test=0.0)})
    rc, after, stop = full(ctx, sb)
    ctx["case"]("R-N1c K records 보고의 RECORD 밖 수가 False · 0.0 (정수 0 아님) → 09a 에서 멈춤 (type(k) is int and k == 0 · agy CE-N1 ③)",
                rc == 1 and stop.get("step") == "09a_records" and "RECORD 밖" in stop.get("reason", ""), f"rc={rc} stop={stop}")


TESTS = [r_b1a, r_b1b, r_b1c, r_b1d,
         r_b2a, r_b2b, r_b2c, r_b2d, r_b2e, r_b2f, r_b2g, r_b2h, r_b2i, r_b2j,
         r_b3a, r_b3b, r_b3c, r_b3d, r_b3e, r_b3f, r_b3g, r_b3h, r_b3i, r_b3j,
         r_b4a, r_b4b, r_b4c, r_b4d, r_b4e, r_b4f, r_b4g, r_b4h, r_b4i,
         r_b5a, r_b5b, r_b5c, r_b5d,
         r_if1a, r_if1b, r_if1c, r_if1d, r_if1e, r_if1f, r_if1g,
         r_if2a, r_if2b, r_if2c,
         r_n1b, r_n1c]


def main() -> int:
    ap = argparse.ArgumentParser(description="CE 발견 재현 시험 (v2 = RED · new = GREEN)")
    ap.add_argument("--target", choices=("v2", "new"), required=True)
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
    with tempfile.TemporaryDirectory(prefix=f"repro_ce_{a.target}_") as tmp:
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
    print(f"{n_ok} / {len(results)} PASS")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
