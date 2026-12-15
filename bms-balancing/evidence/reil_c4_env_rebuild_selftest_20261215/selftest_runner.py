"""재구축 실행기 · 하네스 샌드박스 자체 시험 (2026-12-15 · 원장 §184 D3 · D7) — 진짜 단계 (venv · pip · 내려받기 · 설치 · emit · check · 게이트) 는 0.

v3 근거 폴더의 selftest_runner.py (38 사례) 가운데 적용되는 것을 새 계획에 맞게 옮기고, 재구축 요청서 §3-5 의 시험 항목과 V3-N1–N3 재현 시험
(repro_v3_findings.py · 새 대상) 을 더했다. 바뀐 것: T2 (하네스가 먼저 거부 → T2a · 실행기 쪽 T2) · T11 · T11c (run 은 precheck 가 만든 출력 폴더가
있어야 하므로 pre_outer) · T13 (D5 — 채택 보류 표지가 멈춤으로 바뀜 → T64) · T27 (운영 계획 고정값 = 재구축 요청서 값) · T1b (커밋 집합 = E2 만 · 봉인 쓰기 0).

  /usr/bin/python3.11 -I -B selftest_runner.py --repo /home/user/Yonghoon-DEM-DFT     (저장소를 읽기만 해서 임시 거울을 만든다 · 고정값 대조)
  /usr/bin/python3.11 -I -B selftest_runner.py --code-root <거울> [--salt NNN]          (변이 증명 — 거울의 사본만 바뀐다)

임시 git 저장소 (샌드박스) 에 실행기 · 하네스 · 대조기 · 프로필 · 게이트 · env_profile 사본 + 가짜 요청서 · 원장 (승인 블록) + 옛 봉인 11 파일 사본 +
가짜 11 월 RECORD 를 두고, 단계 argv 를 가짜 명령으로 바꾼 계획으로 하네스 → 실행기를 끝까지 돌린다 (sandbox_lib.py). 진짜 SP₀ 는 만들지 않는다.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = _load("sandbox_lib")
RP = _load("repro_v3_findings")
RESULTS = []
CTX: dict = {}
SALT = ""


def case(name: str, ok: bool, detail="") -> None:
    RESULTS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail and not ok else ""), flush=True)


def ids(*names):
    def deco(fn):
        fn.ids = names
        return fn
    return deco


def mk(base: str) -> str:
    """표지 프로세스 이름 (sleep 길이 · 표지 문자열) — 변이 증명이 겹쳐 돌 때 서로 치지 않게 세 자리 salt 를 붙인다."""
    return base + SALT


def sb_new(name, **kw):
    return L.sandbox("new", CTX["ROOT"], CTX["code"], name, **kw)


def H():
    return CTX["H"]


def harness(sb, mode):
    return L.harness(CTX["H"], sb, mode)


def run_full(sb):
    return L.run_full(CTX["H"], sb)


def probs_of(sb) -> str:
    try:
        return " ".join(map(str, L.precheck_problems(sb)))
    except json.JSONDecodeError:
        return "<precheck stdout 이 JSON 아님>"


def msg_of(sb) -> str:
    return L.git(sb["repo"], "log", "-1", "--format=%s")


def committed(sb) -> list:
    head = L.git(sb["repo"], "rev-parse", "HEAD")
    return L.git(sb["repo"], "diff-tree", "--no-commit-id", "--name-only", "-r", sb["head0"], head).splitlines() if head != sb["head0"] else []


def ns_untouched(sb) -> bool:
    """옛 봉인 (샌드박스 NS) 의 HEAD tree · 작업트리가 그대로인가 — 봉인 폴더 쓰기 0."""
    return (L.git(sb["repo"], "rev-parse", f"HEAD:{L.NS_SB}") == L.git(sb["repo"], "rev-parse", f"{sb['head0']}:{L.NS_SB}")
            and L.git(sb["repo"], "status", "--porcelain=v1", "--untracked-files=all", "--", L.NS_SB) == "")


# ── v3 에서 옮긴 사례 (새 계획) ──────────────────────────────────────────────────

@ids("T1a", "T1b", "T1c", "T1d", "T1e", "T1f", "T1g", "T1h", "T14")
def t_happy():
    sb = sb_new("t1")
    rc_p = harness(sb, "precheck")
    probs = L.precheck_problems(sb)
    case("T1a precheck → rc 0 · 문제 0 · 실행기 쓰기 0 (기록 폴더 · 작업 뿌리 없음) · SP₀ 에는 하네스 출력 하나뿐",
         rc_p == 0 and probs == [] and not sb["E"].exists() and not sb["R"].exists() and sorted(os.listdir(sb["sp"])) == ["c4env18r_outer"],
         str(probs)[:300])
    rc = harness(sb, "run")
    after = L.jload(sb["R"] / "11_after_commit.json") or {}
    end = L.jload(sb["E"] / "10_end.json") or {}
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    head = L.git(sb["repo"], "rev-parse", "HEAD")
    msg = msg_of(sb)
    files = committed(sb)
    case("T1b run → rc 0 · 새 커밋 1 · 그 커밋에는 E2 기록만 (봉인 폴더 쓰기 0 · 옛 봉인 tree · 작업트리 그대로 · 재구축 §3-5 의 4)",
         rc == 0 and head != sb["head0"] and "재구축 실행 기록" in msg and bool(files) and all(f.startswith(L.E_NEW + "/") for f in files)
         and ns_untouched(sb) and L.git(sb["repo"], "rev-list", "--count", f"{sb['head0']}..HEAD") == "1",
         f"rc={rc} msg={msg} n={len(files)} other={[f for f in files if not f.startswith(L.E_NEW + '/')][:5]} after={after.get('stopped')}")
    case("T1c 10_end.json = PRE_COMMIT · S10 PENDING (커밋 결과를 담지 않음 · ENV18-N2)",
         end.get("phase") == "PRE_COMMIT" and end.get("s10", {}).get("status") == "PENDING" and "commit" not in end)
    case("T1d 11_after_commit.json (커밋 밖) = 커밋 rc 0 · 새 커밋 · HEAD 일치 · S10 · 전체 · 디스크 한도 안 · protected_changed [] · ok",
         after.get("ok") is True and after["commit"]["rc"] == 0 and after["commit"]["head_after"] == head and after["s10"]["within"]
         and after["total"]["within"] and after["disk"]["within"] and after.get("protected_changed") == [] and after.get("kind") == "C4ENV_REBUILD_AFTER_COMMIT"
         and not (sb["E"] / "11_after_commit.json").exists(), str(after)[:300])
    case("T1e 바깥 반환 outer_return.json = rc 0 · 상한 안 · stdout / stderr sha · kind",
         outer.get("rc") == 0 and outer.get("killed_at_limit") is False and outer.get("kind") == "C4ENV_REBUILD_OUTER_RETURN"
         and outer.get("stdout", {}).get("sha256") == L.sha(sb["cfg"]["outer"] / "run" / "stdout.log"))
    s2 = (sb["E"] / "02_download_science.stdout.log").read_text()
    meta = L.jload(sb["E"] / "02_download_science.meta.json") or {}
    bad = [n for n in ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE", "PIP_INDEX_URL", "SANDBOX_FAKE_TOKEN", "PYTHONPATH", "PYTHONSTARTUP")
           if f"'{n}'" in s2]
    case("T1f 자식 env — CA 변수 넷 · PIP_CERT 밖 PIP_* · 비밀 형태 이름 · PYTHONPATH · PYTHONSTARTUP 빠짐 · PIP_CERT · PIP_CONFIG_FILE=/dev/null 있음 (ENV18-N1)",
         not bad and "'PIP_CERT'" in s2 and "'PIP_CONFIG_FILE'" in s2 and meta.get("env", {}).get("removed_ca_names") == ["CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE", "SSL_CERT_FILE"]
         and meta["env"]["runner_set"].get("PIP_CONFIG_FILE") == "/dev/null" and "SANDBOX_FAKE_TOKEN" in meta["env"]["removed_secret_names"]
         and "PIP_INDEX_URL" in meta["env"]["removed_pip_names"] and meta["env"].get("removed_py_names") == ["PYTHONPATH", "PYTHONSTARTUP"],
         f"bad={bad} meta.env={meta.get('env')}")
    s0 = L.jload(sb["E"] / "00_s0_precheck.json") or {}
    diff = sb["E"] / "00_runner_vs_v3.diff"
    appr = L.jload(sb["E"] / "00_approval.json") or {}
    case("T1g S0 기록 — PIP_CERT 파일의 크기 · sha (경로는 안 적음) · precheck 원문 사본 · 실행기 사본 · v3 실행기 대비 diff · 승인 블록 사본 (새 kind)",
         s0.get("pip_cert", {}).get("sha256") == L.sha(sb["cert"]) and str(sb["cert"]) not in (sb["E"] / "00_s0_precheck.json").read_text()
         and (sb["E"] / "00_precheck_before_t0" / "outer_return.json").is_file() and L.sha(sb["E"] / "00_runner.py") == L.sha(CTX["code"] / L.NEW_RUN)
         and L.sha(sb["E"] / "00_harness.py") == L.sha(CTX["code"] / L.NEW_HAR)
         and diff.is_file() and diff.read_text(encoding="utf-8").startswith(f"--- {L.V3_RUN}\n+++ {L.NEW_RUN}\n") and diff.stat().st_size > 1000
         and (appr.get("approval_block") or {}).get("kind") == "C4ENV_REBUILD_EXECUTION" and s0.get("sp", {}).get("entries") == ["c4env18r_outer"],
         f"diff={diff.is_file()} appr={str(appr)[:200]} sp={s0.get('sp')}")
    r9a = L.jload(sb["E"] / "09a_records_vs_nov.json") or {}
    r9c = L.jload(sb["E"] / "09c_probe_vs_seal.json") or {}
    r9d = L.jload(sb["E"] / "09d_env_gate.json") or {}
    dirs = r9a.get("dirs", {})
    case("T1h S9 기록 — S9a 바이트 (3 + 1 같음 · 다름 0) · RECORD 밖 0 · 0 · S9c 11 / 11 · 옵션 장치 문제 0 · S9d 대상 8 · 07_probe_diff 없음 · PR 은 저장소 밖 (봉인 아님)",
         r9a.get("ok") is True and dirs.get("09_records", {}).get("same") == 3 and dirs.get("09_test_tool_records", {}).get("same") == 1
         and r9a.get("unlisted") == {"science": 0, "test_tools": 0} and r9c.get("ok") is True and r9c.get("compare", {}).get("n_same") == 11
         and r9c.get("compare", {}).get("n_seal") == 11 and r9c.get("options_guard", {}).get("problems") == [] and r9d.get("ok") is True
         and sorted(r9d.get("checks", {})) == sorted(L.GATE_NAMES) and not (sb["E"] / "07_probe_diff").exists()
         and sb["PR"].is_dir() and not str(sb["PR"]).startswith(str(sb["repo"])) and len(os.listdir(sb["PR"])) == 11,
         f"r9a={str(r9a)[:200]} r9c.ok={r9c.get('ok')} r9d={str(r9d)[:120]}")
    rc2 = harness(sb, "run")
    case("T14 같은 출력 폴더로 하네스 다시 → rc 2 (덮어쓰기 · 재시도 없음)", rc2 == 2 and "이미 있다" in sb.get("harness_stderr", ""))


@ids("T2a")
def t_no_precheck_harness():
    sb = sb_new("t2a")
    before = L.snapshot(sb["root"])
    rc = harness(sb, "run")
    case("T2a precheck 없이 run → 하네스가 rc 2 · 쓰기 0 (SP₀ · 출력 폴더를 만들지 않음 · 재구축 §4-3 16)",
         rc == 2 and L.snapshot(sb["root"]) == before and not os.path.lexists(sb["sp"]) and "precheck 가 만든" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r}")


@ids("T2")
def t_no_precheck_runner():
    sb = sb_new("t2")
    L.pre_outer(sb)                              # SP₀ · 출력 폴더는 있지만 precheck 의 바깥 반환은 없음
    rc = harness(sb, "run")
    out = (sb["cfg"]["outer"] / "run" / "stdout.log").read_text(encoding="utf-8")
    err = (sb["cfg"]["outer"] / "run" / "stderr.log").read_text(encoding="utf-8")
    case("T2 precheck 의 바깥 반환 없이 run (출력 폴더만 있음) → 실행기 rc 2 · 기록 폴더 · 작업 뿌리 만들지 않음 · 거부 사유를 stdout 에 · traceback 0",
         rc == 2 and not sb["E"].exists() and not sb["R"].exists() and "precheck 의 바깥 반환이 없다" in out and "Traceback" not in err,
         f"rc={rc} out={out[-200:]!r} err={err[-200:]!r}")


def t_approval(kind, label, needle, **kw):
    @ids(label.split()[0])
    def fn():
        sb = sb_new(f"t_{kind}", approval=kind, **kw)
        rc = harness(sb, "precheck")
        p = probs_of(sb)
        case(label, rc == 2 and needle in p, p[:300])
    fn.__name__ = f"t_approval_{kind}"
    return fn


@ids("T6")
def t_no_cert():
    sb = sb_new("t6", env_drop=("PIP_CERT",))
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    case("T6 PIP_CERT 없음 → precheck rc 2 (유효 CA 미고정 · ENV18-N1)", rc == 2 and "PIP_CERT" in p, p[:200])


@ids("T7")
def t_timeout_group():
    m = mk("31.4159")
    sb = sb_new("t7", over={"05_install_science": [f"import subprocess,time; subprocess.Popen(['sleep','{m}']); time.sleep(30)"]},
                allot={"S5": 2.0})
    rc, after, stop = run_full(sb)
    meta = L.jload(sb["E"] / "05_install_science.meta.json") or {}
    case("T7 자식 timeout → 프로세스 그룹째 끊음 (손주 sleep 도) · 첫 원인 = S5 timeout · 정지 기록 커밋 · ok 아님",
         rc == 1 and stop.get("step") == "05_install_science" and "timeout" in stop.get("reason", "") and meta.get("timed_out") is True
         and not L.leftover(f"sleep {m}") and after.get("ok") is False and after["commit"]["rc"] == 0 and "정지 기록" in msg_of(sb),
         f"rc={rc} stop={stop}")
    L.cleanup(m)


@ids("T8")
def t_survivor():
    m = mk("27.1828")
    sb = sb_new("t8", over={"03_download_test": [f"import subprocess; subprocess.Popen(['sleep','{m}'])"]})
    rc, after, stop = run_full(sb)
    case("T8 rc 0 인데 같은 그룹에 남은 자식 → 끊고 멈춤 (첫 원인 = S3)", rc == 1 and stop.get("step") == "03_download_test"
         and "남은 자식" in stop.get("reason", "") and not L.leftover(f"sleep {m}"), f"stop={stop}")
    L.cleanup(m)


@ids("T9")
def t_first_failure():
    sb = sb_new("t9", over={"04a_wheels_science": [f"open('{L.E_NEW}/leak.txt', 'w').write('{L.FAKE_TOKEN}')"],
                            "05_install_science": ["import sys; sys.exit(3)"]})
    rc, after, stop = run_full(sb)
    case("T9 첫 원인 보존 — S5 rc 3 뒤 S10 비밀값 검사 실패 → STOP.json 은 S5 그대로 · 뒤 오류는 followups · 커밋 안 함",
         rc == 1 and stop.get("step") == "05_install_science" and stop.get("reason") == "rc 3"
         and any("비밀값" in f.get("reason", "") for f in after.get("followups", [])) and after["commit"]["attempted"] is False
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"], f"stop={stop} followups={after.get('followups')}")


@ids("T9b")
def t_commit_hook():
    sb = sb_new("t9b", hook=True)
    rc, after, stop = run_full(sb)
    case("T9b 커밋 실패 (pre-commit hook) → 11_after_commit 에 rc 1 · 새 커밋 없음 · ok 아님 · 실행기 rc 1 · STOP.json 첫 원인 S10 (Codex V2-C2)",
         rc == 1 and after["commit"]["attempted"] is True and after["commit"]["rc"] == 1 and after["commit"]["new_commit"] is False
         and after["ok"] is False and stop.get("step") == "S10" and "commit" in stop.get("reason", "")
         and (after.get("stopped") or {}).get("step") == "S10", f"stop={stop} after={str(after)[:300]}")


@ids("T10")
def t_total():
    slow = ["import time; time.sleep(1.5)"]
    sb = sb_new("t10", total_s=6.0, s10_allot=60.0, over={k: slow for k in ("01_venv", "02_download_science", "03_download_test", "04a_wheels_science",
                                                                          "05_install_science")})
    rc, after, stop = run_full(sb)
    case("T10 전체 1,800 s 의 축소판 (6 s) 소진 → 자식을 시작하지 않거나 timeout · S10 은 5 s 미만이면 커밋 시작 안 함 · ok 아님",
         rc == 1 and bool(stop) and after.get("ok") is False and after["total"]["within"] is False, f"stop={stop} commit={after.get('commit')}")


@ids("T11")
def t_harness_kill():
    m = mk("41.4142")
    fake = f"import subprocess, time\nsubprocess.Popen(['sleep', '{m}'])\ntime.sleep(60)\n"
    sb = sb_new("t11", harness_limit=3.0, fake_runner=fake)
    L.pre_outer(sb)
    rc = harness(sb, "run")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    case("T11 바깥 하네스의 절대 상한 → 그룹째 끊음 · rc 124 · killed_at_limit · 손주 없음", rc == 124 and outer.get("killed_at_limit") is True
         and not L.leftover(f"sleep {m}") and outer.get("elapsed_s", 99) < 3.0 + 2.0 * 2 + 3.0, f"rc={rc} outer={str(outer)[:300]}")
    L.cleanup(m)


@ids("T12")
def t_s10_small():
    sb = sb_new("t12", s10_allot=1.0)
    rc, after, stop = run_full(sb)
    case("T12 S10 배정 1 s → git add · commit 을 시작하지 않음 (index.lock 위험 · 스테이지 0) · 기록은 작업트리에 · ok 아님",
         rc == 1 and after["commit"]["attempted"] is False and "5 s 미만" in after["commit"].get("skipped_reason", "")
         and sb["E"].exists() and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"]
         and L.git(sb["repo"], "diff", "--cached", "--name-only") == "", f"after={str(after)[:300]}")


@ids("T25")
def t_prestaged():
    sb = sb_new("t25", prestage=True)
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    case("T25 실행 전 index 에 범위 밖 파일이 스테이지됨 → precheck rc 2 · 사용자 스테이지는 그대로 (Codex V2-N1 · agy B5)",
         rc == 2 and "스테이지" in p and L.git(sb["repo"], "diff", "--cached", "--name-only") == "notes/draft.txt", p[:300])


@ids("T25b")
def t_staged_during_run():
    code = ("import pathlib, subprocess; pathlib.Path('notes').mkdir(exist_ok=True); pathlib.Path('notes/mid.txt').write_text('mid'); "
            "subprocess.run(['git', 'add', 'notes/mid.txt'], check=True)")
    sb = sb_new("t25b", over={"06_install_test": [code]})
    rc, after, stop = run_full(sb)
    idx = L.git(sb["repo"], "diff", "--cached", "--name-only")
    case("T25b 실행 중 범위 밖 파일이 스테이지됨 → S10 이 git add 전에 멈춤 (index 를 건드리지 않음 · 사용자 스테이지만 그대로) · 커밋 안 함 · 첫 원인 S10",
         rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and stop.get("step") == "S10" and "스테이지" in stop.get("reason", "")
         and idx == "notes/mid.txt", f"rc={rc} stop={stop} index={idx.splitlines()[:5]}")


@ids("T11b")
def t_runner_stopped():
    m = mk("51.6180")
    code = (f"import os, signal, subprocess, time; open('{L.E_NEW}/t11b_started.txt', 'w').write('x'); "
            f"subprocess.Popen(['sleep', '{m}']); os.kill(os.getppid(), signal.SIGSTOP); time.sleep(60)  # T11B_{m}")
    sb = sb_new("t11b", over={"02_download_science": [code]}, allot={"S2": 120.0}, total_s=600.0, harness_limit=8.0)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    sweep = outer.get("sweep") or {}
    started = (sb["E"] / "t11b_started.txt").is_file()
    left = L.leftover(f"sleep {m}") or L.leftover(f"T11B_{m}")
    case("T11b runner 가 멈춘 (SIGSTOP) 채 별도 세션의 단계 · 손주가 살아 있음 → 하네스 상한 → 정리가 모두 끝냄 · rc 124 · 남은 프로세스 0 (Codex V2-N2 · agy B4)",
         started and rc == 124 and outer.get("killed_at_limit") is True and sweep.get("complete") is True and not left,
         f"started={started} rc={rc} left={left} sweep={str(sweep)[:300]}")
    L.cleanup(m)


@ids("T11c")
def t_leftover_after_exit():
    m = mk("61.8034")
    fake = f"import subprocess\nsubprocess.Popen(['sleep', '{m}'], start_new_session=True)\n"
    sb = sb_new("t11c", fake_runner=fake)
    L.pre_outer(sb)
    rc = harness(sb, "run")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    sweep = outer.get("sweep") or {}
    left = L.leftover(f"sleep {m}")
    case("T11c runner 는 rc 0 으로 끝났는데 별도 세션의 자손이 남음 → 정리가 끝내고 rc 126 · 남은 자손을 기록 (정상 종료로 표시 안 함)",
         rc == 126 and sweep.get("complete") is True and len(sweep.get("found", [])) >= 1 and not left, f"rc={rc} left={left} sweep={str(sweep)[:300]}")
    L.cleanup(m)


@ids("T17")
def t_unrelated_after():
    sb = sb_new("t17", approval="unrelated_after")
    rc = harness(sb, "precheck")
    p = L.precheck_problems(sb)
    case("T17 승인 뒤 원장에 승인과 무관한 절을 덧붙임 → precheck 통과 (rc 0 · 문제 0) — 정상 대조", rc == 0 and p == [], str(p)[:300])


@ids("T18")
def t_request_str():
    sb = sb_new("t18", approval="request_str")
    rc = harness(sb, "precheck")
    err = (sb["cfg"]["outer"] / "precheck" / "stderr.log").read_text(encoding="utf-8")
    p = probs_of(sb)
    case("T18 승인 블록의 request 가 dict 가 아님 → precheck rc 2 · 통제된 거부 (traceback 0) (agy B3 (3))",
         rc == 2 and "request" in p and "Traceback" not in err, f"rc={rc} probs={p[:200]} err={err[-200:]!r}")


@ids("T20")
def t_protected_dirty():
    sb = sb_new("t20", over={"06_install_test": ["open('bms-balancing/protA/a.txt', 'a').write('tampered\\n')"]})
    rc, after, stop = run_full(sb)
    msg = msg_of(sb)
    case("T20 실행 중 보호 트리의 작업트리가 바뀜 → S10 이 잡음 (protected_changed) · 정지 기록 커밋 · ok 아님 · rc 1 (agy B2)",
         rc == 1 and after.get("ok") is False and bool(after.get("protected_changed")) and "정지 기록" in msg,
         f"rc={rc} pc={after.get('protected_changed')} msg={msg}")


@ids("T21")
def t_s10_precommit_stop():
    sb = sb_new("t21", disk_limit=1, disk_after=[])
    rc, after, stop = run_full(sb)
    msg = msg_of(sb)
    case("T21 S10-pre-commit 에서 디스크 한도 초과로 멈춤 → STOP.json · 정지 기록 제목 · 11_after_commit 의 stopped 기록 · ok 아님 (agy B6)",
         rc == 1 and stop.get("step") == "S10-pre-commit" and "정지 기록" in msg and (after.get("stopped") or {}).get("step") == "S10-pre-commit"
         and after.get("ok") is False, f"rc={rc} msg={msg} after.stopped={after.get('stopped')}")


@ids("T23")
def t_secret_values():
    code = (f"import os; p = '{L.E_NEW}/'; open(p + 'leak_cert.txt', 'w').write(os.environ['PIP_CERT']); "
            "open(p + 'leak_proxy.txt', 'w').write(os.environ['https_proxy'])")
    sb = sb_new("t23", over={"04a_wheels_science": [code]})
    rc, after, stop = run_full(sb)
    names = {h.get("env_name") for h in after.get("secret_scan_hits", [])}
    case("T23 단계 출력에 PIP_CERT 경로 · 프록시 값이 찍힘 → S10 비밀값 검사가 잡음 (이름만 기록) · 커밋 안 함 (agy N3)",
         rc == 1 and after["commit"]["attempted"] is False and {"PIP_CERT", "https_proxy"} <= names
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"], f"rc={rc} names={names} commit={after.get('commit')}")


@ids("T24")
def t_broken_precheck():
    sb = sb_new("t24")
    harness(sb, "precheck")
    (sb["cfg"]["outer"] / "precheck" / "stdout.log").write_text("{ 깨진 기록", encoding="utf-8")
    rc = harness(sb, "run")
    out = (sb["cfg"]["outer"] / "run" / "stdout.log").read_text(encoding="utf-8")
    err = (sb["cfg"]["outer"] / "run" / "stderr.log").read_text(encoding="utf-8")
    case("T24 precheck 기록이 깨짐 → run rc 2 · 통제된 거부 (traceback 0) · 기록 폴더 없음 (agy N5)",
         rc == 2 and "precheck 기록" in out and "Traceback" not in err and not sb["E"].exists(), f"rc={rc} err={err[-200:]!r}")


@ids("T18b")
def t_block_list():
    sb = sb_new("t18b", approval="block_list")
    rc = harness(sb, "precheck")
    err = (sb["cfg"]["outer"] / "precheck" / "stderr.log").read_text(encoding="utf-8")
    p = probs_of(sb)
    case("T18b 승인 블록 JSON 이 객체가 아님 (배열) → precheck rc 2 · 통제된 거부 (traceback 0)",
         rc == 2 and "JSON 객체가 아님" in p and "Traceback" not in err, f"rc={rc} probs={p[:200]} err={err[-200:]!r}")


@ids("T26")
def t_hook_stages():
    hook = "#!/bin/sh\nmkdir -p notes && echo hook > notes/hook.txt && git add notes/hook.txt\n"
    sb = sb_new("t26", hook_script=hook)
    rc, after, stop = run_full(sb)
    files = committed(sb)
    case("T26 pre-commit hook 이 범위 밖 파일을 끼워 넣음 → 새 커밋의 변경 집합 ≠ 기록 파일 → 첫 원인 S10 · ok 아님 · rc 1 (커밋은 남음 — 그대로 기록)",
         rc == 1 and "notes/hook.txt" in files and stop.get("step") == "S10" and "변경 집합" in stop.get("reason", "")
         and after.get("commit", {}).get("changed_files_match") is False and after.get("ok") is False,
         f"rc={rc} stop={stop} committed_has_hook={'notes/hook.txt' in files}")


@ids("T28")
def t_kill_unconfirmed():
    m = mk("71.0678")
    stage = f"import signal, time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(34)  # T28_{m}"
    sb = sb_new("t28", over={"05_install_science": [stage]}, allot={"S5": 2.0}, harness_limit=28.0, fake_runner=L.KILL_DROP)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    stop = L.jload(sb["E"] / "STOP.json") or {}
    meta = L.jload(sb["E"] / "05_install_science.meta.json") or {}
    after = L.jload(sb["R"] / "11_after_commit.json")
    left = L.leftover(f"T28_{m}")
    case("T28 TERM 도 KILL 도 듣지 않는 자식 (흉내) → 실행기가 KILL 뒤 5 s 만 더 기다리고 '종료 미확인' 으로 멈춤 · S10 기록까지 남김 · 하네스가 남은 자손을 정리 · rc 126 (v3 자체 검토)",
         rc == 126 and outer.get("killed_at_limit") is False and stop.get("step") == "05_install_science" and "종료 미확인" in stop.get("reason", "")
         and meta.get("kill_unconfirmed") is True and after is not None and not left,
         f"rc={rc} killed={outer.get('killed_at_limit')} stop={stop} unconfirmed={meta.get('kill_unconfirmed')} after={after is not None} left={left}")
    L.cleanup(m)


# ── 운영 계획 고정값 (재구축 요청서 §3-2 · §3-3 · §3-4 · §3-5 · §3-6 · §4-4 의 값 — 파일 읽기 없이 값만) ─────────────────────────

@ids("T27")
def t_prod_pins():
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_pins")
    v3p = L.load(CTX["code"] / L.V3_RUN, "v3_pins").production_plan()
    p = rmod.production_plan()
    sp0 = L.SP0
    R, PR = sp0 + "/reil_env18", sp0 + "/reil_env18/probe_emit"
    P = ["/usr/bin/python3.11", "-I", "-B"]
    K, Pf, G, ENVP = L.K_REL, L.PF_REL, L.G_REL, L.ENVP_REL
    V = R + "/venv/bin/python"
    C = "bms-balancing/evidence/reil_p0_20261006/01_venv_constraints.txt"
    OE, NE, NS = "bms-balancing/evidence/reil_c4_env_20261013", "bms-balancing/evidence/reil_c4_env_20261124", "bms-balancing/reil_c6_rebuild_20261124"
    E = "bms-balancing/evidence/reil_c4_env_rebuild_20261215"
    X = ["--no-cache-dir", "--disable-pip-version-check"]
    I = ["--index-url", "https://pypi.org/simple"]
    SCI = ["numpy==2.4.6", "scipy==1.17.1", "pandas==3.0.5", "openpyxl==3.1.5", "matplotlib==3.11.2", "seaborn==0.13.2", "pymoo==0.6.2"]
    TEST = ["pytest==9.1.1", "pluggy==1.6.0", "iniconfig==2.3.0", "pygments==2.21.0"]
    pip_env, py_env = {"PIP_CONFIG_FILE": "/dev/null"}, {"PYTHONDONTWRITEBYTECODE": "1"}
    groups = [
        ("S1", 120.0, [("01_venv", ["/usr/bin/python3.11", "-I", "-m", "venv", R + "/venv"], {}, "0")]),
        ("S2", 480.0, [("02_download_science", [V, "-I", "-m", "pip", "download", *X, *I, "--only-binary=:all:", "--dest", R + "/wheels", "-c", C, *SCI], pip_env, "PyPI")]),
        ("S3", 120.0, [("03_download_test", [V, "-I", "-m", "pip", "download", *X, *I, "--only-binary=:all:", "--no-deps", "--dest", R + "/wheels_test", *TEST], pip_env, "PyPI")]),
        ("S4", 30.0, [("04a_wheels_science", P + [K, "wheels", "--wheels", R + "/wheels", "--expect", OE + "/04_artifacts_science.json", "--out", E + "/04a_wheels_science.json"], {}, "0"),
                      ("04b_wheels_test", P + [K, "wheels", "--wheels", R + "/wheels_test", "--expect", OE + "/04_artifacts_test.json", "--out", E + "/04b_wheels_test.json"], {}, "0")]),
        ("S5", 300.0, [("05_install_science", [V, "-I", "-m", "pip", "install", *X, "--no-index", "--find-links", R + "/wheels", "-c", C, *SCI], pip_env, "0")]),
        ("S6", 120.0, [("06_install_test", [V, "-I", "-m", "pip", "install", *X, "--no-index", "--find-links", R + "/wheels_test", "--no-deps", "--target", R + "/pytest_t", *TEST], pip_env, "0")]),
        ("S7", 180.0, [("07_emit", [V, Pf, "emit", PR], py_env, "0")]),
        ("S8", 180.0, [("08_check", [V, Pf, "check", NS], py_env, "0")]),
        ("S9", 120.0, [("09a_records", P + [K, "records", "--venv", R + "/venv", "--target", R + "/pytest_t", "--records-out", E + "/09_records",
                                            "--test-records-out", E + "/09_test_tool_records", "--out", E + "/09a_records.json"], {}, "0"),
                       ("09b_seal", P + [K, "seal", "--new", PR, "--new-records", E + "/09_records", "--records-report", E + "/09a_records.json",
                                         "--out", E + "/09b_seal.json"], {}, "0"),
                       ("09d_env_gate", P + [G, "--out", E + "/09d_env_gate.json"], {}, "0")]),
    ]
    got_groups = [(n, a, [(c[0], [str(x) for x in c[1]], c[2], c[3]) for c in kids]) for n, a, kids in p["groups"]]
    trees_add = {NS: "26ddf79ad449eb0906cb38fd42e157d812d578df", NE: "c3360890de50ab257e081bbc31256e87fef33b18",
                 NE + "_after": "a549bace0d813492b44518aecd20962fa6ffa193",
                 "bms-balancing/evidence/reil_c4_env_reseal_v3_selftest_20261130": "dfa1a21a6b1d7541fd850e9c12cac6790ce2d064",
                 "bms-balancing/evidence/reil_c4a_20261208": "a0e845ce621397e4a1073fa90a7c117325673942"}
    files_add = {"bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_20261124.md": "ae25f895051ec28f06aebf0bf43f07a9e58b77cb24e3a7abb6448572ed0e0791",
                 "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v2_20261124.md": "a0b539a88a52173c8f80782f33c353b3e40818e2683420665987832ed753caf0",
                 "bms-balancing/docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md": "d5e2c18b5c04f7a415c9469f660097d9c39d25179b1c2dc26fe821480dc2de7e",
                 L.V3_RUN: "5641fb00249256a7391a85f0c34d0c3d4b9930835fe1c85e2888b52871c5aa08", L.V3_HAR: "4093622047c85b9480bf0c7a2852c1408397a383d94eaf531ebd8e4a75ac2efb",
                 K: "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787", G: "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",
                 Pf: "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d", ENVP: "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
                 "bms-balancing/docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md": "ecd18aeddb108f38aac22246bc7361f0c245a947e2640c54b28ebc12b8661f99",
                 "bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md": "4c87812c1e69af6b9e6a27c0db954ac4f451793f0b658854fa3485bd5fbff5f8"}
    options = {"profile_rel": Pf, "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
               "file": "COBYQA_OPTIONS.json", "sha256": "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14",
               "option": "initial_tr_radius", "planned": "1.0",
               "impl_files": ["scipy/_lib/cobyqa/framework.py", "scipy/_lib/cobyqa/main.py", "scipy/_lib/cobyqa/problem.py", "scipy/_lib/cobyqa/settings.py"]}
    want = {"sp": sp0, "R": R, "PR": PR, "outer": sp0 + "/c4env18r_outer", "E_rel": E, "NS_rel": NS, "NE_rel": NE, "py": "/usr/bin/python3.11",
            "ledger_rel": "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md",
            "request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md",
            "runner_rel": L.NEW_RUN, "harness_rel": L.NEW_HAR, "base_runner_rel": L.V3_RUN,
            "tools": {"checker_sha256": K, "profile_sha256": Pf, "gate_sha256": G, "env_profile_sha256": ENVP},
            "total_s": 1800.0, "disk_limit": 2_000_000_000, "free_min": 4_000_000_000, "precheck_s": 60.0, "s10_allot": 90.0,
            "s0": {"allot": 60.0, "bundled": P + [K, "bundled", "--bundled", "/usr/lib/python3.11/ensurepip/_bundled", "--out", E + "/00_bundled_check.json"]},
            "disk_after": ["S2", "S3", "S5", "S6", "S8", "S9"], "check_ok_step": "08_check", "records_step": "09a_records", "seal_step": "09b_seal",
            "gate_step": "09d_env_gate", "options_guard_before": ["07_emit", "08_check"], "record_dirs": ["09_records", "09_test_tool_records"],
            "options": options, "gate_checks": list(L.GATE_NAMES), "environ": None}
    bad = {k: (p.get(k) if not hasattr(p.get(k), "parts") else str(p.get(k))) for k, w in want.items()
           if (str(p.get(k)) if hasattr(p.get(k), "parts") else p.get(k)) != w}
    if got_groups != groups:
        bad["groups"] = [g for g, h in zip(got_groups, groups) if g != h][:2]
    if sum(a for _, a, _ in p["groups"]) + p["s0"]["allot"] + p["s10_allot"] != 1800.0:
        bad["allot_sum"] = sum(a for _, a, _ in p["groups"]) + p["s0"]["allot"] + p["s10_allot"]
    nets = {c[0]: c[3] for _, _, kids in p["groups"] for c in kids}
    if {k for k, v in nets.items() if v != "0"} != {"02_download_science", "03_download_test"} or set(nets.values()) != {"0", "PyPI"}:
        bad["network"] = nets
    for k, v in {**v3p["protected_trees"], **trees_add}.items():
        if p["protected_trees"].get(k) != v:
            bad.setdefault("trees", []).append(k)
    for k, v in {**v3p["protected_files"], **files_add}.items():
        if p["protected_files"].get(k) != v:
            bad.setdefault("files", []).append(k)
    miss = {"bms-balancing/scripts", ENVP, "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261215"} - set(p["guarded"])
    if miss:
        bad["guarded"] = sorted(miss)
    for k in ("interpreter", "deb", "dpkg_verify", "source_sha", "dpkg_query", "dpkg_v"):
        if p[k] != v3p[k]:
            bad.setdefault("same_as_v3", []).append(k)
    if (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND) != ("```c4env-rebuild-approval", "C4ENV_REBUILD_EXECUTION") \
            or set(rmod.BLOCK_SHA_KEYS) != {"runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256"}:
        bad["approval"] = (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND, rmod.BLOCK_SHA_KEYS)
    case("T27 운영 계획 고정 — 경로 (SP₀ · R · PR · c4env18r_outer · E2 · NS · NE) · 요청서 · 단계 argv 전부 · 배정 합 1,800 · 네트워크 S2 · S3 만 · 보호 tree · 파일 (v3 목록 + §3-5 의 3) · "
         "guarded · 옵션 장치 (§4-4) · 게이트 대상 8 · 새 울타리 · kind · 블록 칸 · interpreter 등 v3 값 그대로",
         not bad, json.dumps(bad, ensure_ascii=False, default=str)[:600])


@ids("T27b")
def t_prod_pins_harness():
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins")
    c = hm.production()
    want = {"py": "/usr/bin/python3.11", "sp": L.SP0, "runner_rel": L.NEW_RUN, "outer": L.SP0 + "/c4env18r_outer",
            "limits": {"precheck": 90.0, "run": 1860.0}, "grace": 10.0}
    got = {k: (str(v) if hasattr(v, "parts") else v) for k, v in c.items() if k != "repo"}
    case("T27b 하네스 운영 고정 — SP₀ · 출력 c4env18r_outer · 실행기 경로 · 상한 90 / 1,860 s · 유예 10 s", got == want, str(got)[:400])


@ids("T29")
def t_no_test_switch():
    import contextlib
    import io
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_cli")
    hmod = L.load(CTX["code"] / L.NEW_HAR, "harness_cli")
    with contextlib.redirect_stderr(io.StringIO()):
        r1 = rmod.main(["precheck", "--plan=x"])          # 사용 오류 → production_plan() 도 부르지 않는다
        r2 = hmod.main(["run", "--cfg=x"])                # 사용 오류 → production() 도 부르지 않는다 (SP₀ 를 만들지 않는다)
    tails = [(CTX["code"] / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()[-2:] for rel in (L.NEW_RUN, L.NEW_HAR)]
    case("T29 시험용 계획 · 경로 바꾸기는 main(…, plan= / cfg=) 뿐 — 명령줄 여분 인자는 rc 2 (아무것도 읽지 않음) · 두 파일 끝 = `sys.exit(main())` (환경 변수 스위치 없음)",
         r1 == 2 and r2 == 2 and all(t == ['if __name__ == "__main__":', "    sys.exit(main())"] for t in tails)
         and "environ.get(\"REIL" not in (CTX["code"] / L.NEW_RUN).read_text(encoding="utf-8"),
         f"r1={r1} r2={r2} tails={tails}")


# ── 재구축 요청서 §3-5 의 시험 항목 ──────────────────────────────────────────────────

@ids("T30")
def t_nov_block_ignored():
    sb = sb_new("t30", nov_block=True)
    rc = harness(sb, "precheck")
    out = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    info = out.get("info", {})
    case("T30 원장에 11 월 울타리 (```c4env-reseal-approval) + 새 울타리 하나 → 새 것만 셈 · precheck rc 0 · 문제 0 · 읽은 블록 = 새 kind",
         rc == 0 and out.get("problems") == [] and (info.get("approval") or {}).get("kind") == "C4ENV_REBUILD_EXECUTION"
         and info.get("approval_commit") == sb["head0"], str(out.get("problems"))[:300])


@ids("T40")
def t_sp_parent_missing():
    sb = sb_new("t40", sp_mode="parent_missing")
    before = L.snapshot(sb["root"])
    rc = harness(sb, "precheck")
    case("T40 SP₀ 의 부모가 없음 → 하네스 precheck rc 2 · 쓰기 0 (부모를 만들지 않음 · 다른 경로 fallback 없음 · §4-3 16)",
         rc == 2 and L.snapshot(sb["root"]) == before and not (sb["root"] / "no_such_parent").exists() and "부모가 없다" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r}")


@ids("T41")
def t_sp_present():
    sb = sb_new("t41", sp_mode="present")
    before = L.snapshot(sb["root"])
    rc = harness(sb, "precheck")
    case("T41 SP₀ 가 이미 있음 (빈 폴더) → 하네스 precheck rc 2 · 쓰기 0 (있던 것을 쓰지 않음)",
         rc == 2 and L.snapshot(sb["root"]) == before and os.listdir(sb["sp"]) == [] and "이미 있다" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r} sp={os.listdir(sb['sp']) if sb['sp'].is_dir() else None}")


@ids("T42")
def t_sp_symlink():
    sb = sb_new("t42", sp_mode="symlink")
    before = L.snapshot(sb["root"])
    rc = harness(sb, "precheck")
    case("T42 SP₀ 가 링크 (다른 폴더로) → 하네스 precheck rc 2 · 쓰기 0 (링크 안 기각 · §3-2)",
         rc == 2 and L.snapshot(sb["root"]) == before and os.listdir(sb["root"] / "elsewhere") == [] and "이미 있다" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r}")


@ids("T44")
def t_sp_extra_entry():
    sb = sb_new("t44")
    rc_p = harness(sb, "precheck")
    (sb["sp"] / "c4e1").mkdir()                    # precheck 뒤 SP₀ 아래에 다른 것이 생김 (§6 — 재구축은 c4e1 · c4a 를 만들지 않는다)
    rc = harness(sb, "run")
    out = (sb["cfg"]["outer"] / "run" / "stdout.log").read_text(encoding="utf-8")
    case("T44 precheck 뒤 SP₀ 아래에 하네스 출력 밖의 것 (c4e1) → S0 에서 rc 2 · 작업 뿌리 · 기록 폴더 만들지 않음",
         rc_p == 0 and rc == 2 and not sb["E"].exists() and not sb["R"].exists() and "sp_entries" in out, f"rc_p={rc_p} rc={rc} out={out[-300:]!r}")


@ids("T45")
def t_runner_sp_parent():
    sb = sb_new("t45", sp_mode="parent_missing")
    before = L.snapshot(sb["root"])
    r = subprocess.run([L.PY, "-I", "-B", str(sb["root"] / "run_wrapper.py"), "precheck"], cwd=str(sb["repo"]), capture_output=True, text=True, timeout=120)
    try:
        probs = json.loads(r.stdout).get("problems", [])
    except json.JSONDecodeError:
        probs = ["<stdout 이 JSON 아님>"]
    case("T45 (하네스 없이) 실행기 precheck 에서도 SP₀ 의 부모가 없으면 rc 2 · sp_parent_missing · 쓰기 0",
         r.returncode == 2 and any("sp_parent_missing" in str(x) for x in probs) and L.snapshot(sb["root"]) == before,
         f"rc={r.returncode} probs={str(probs)[:300]}")


@ids("T31")
def t_nov_only():
    sb = sb_new("t31", approval="nov_only")
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    case("T31 원장에 11 월 울타리만 (새 울타리 0 · 값은 맞음) → precheck rc 2 · 정확히 하나가 아님 (0)", rc == 2 and "정확히 하나가 아님 (0)" in p, p[:300])


@ids("T50")
def t_options_pf_runtime():
    sb = sb_new("t50", over={"06_install_test": [f"open('{L.PF_REL}', 'a').write('# tampered\\n')"]})
    rc, after, stop = run_full(sb)
    pc = after.get("protected_changed") or []
    case("T50 실행 중 프로필 스크립트 (Pf) 가 바뀜 → S7 시작 전 옵션 변경 0 장치가 멈춤 (07_emit 시작 0 · PR 없음) · 정지 기록 커밋 = E2 만 · protected_changed 에 Pf (§4-4)",
         rc == 1 and stop.get("step") == "07_emit" and "옵션 변경 0" in stop.get("reason", "") and not (sb["E"] / "07_emit.meta.json").exists()
         and not sb["PR"].exists() and "정지 기록" in msg_of(sb) and all(f.startswith(L.E_NEW + "/") for f in committed(sb))
         and any(L.PF_REL in str(x) for x in pc), f"rc={rc} stop={stop} pc={pc}")


@ids("T51")
def t_options_pf_before():
    sb = sb_new("t51")
    with open(sb["repo"] / L.PF_REL, "a", encoding="utf-8") as f:
        f.write("# tampered before precheck\n")
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    case("T51 precheck 전에 Pf 가 바뀜 (sha 다름) → precheck rc 2 · 보호 파일 · 승인 블록 (profile_sha256) 대조가 잡음",
         rc == 2 and "reil_c6_profile.py" in p and "profile_sha256" in p, p[:300])


COB = "import json\np = pr + '/COBYQA_OPTIONS.json'\nj = json.load(open(p, encoding='utf-8'))\n{edit}\nopen(p, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, sort_keys=True, indent=1) + '\\n')\n"


def _s9c_case(name, label, edit, must, must_not=()):
    @ids(label.split()[0])
    def fn():
        sb = sb_new(name, over={"07_emit": L.emit_then(COB.format(edit=edit))})
        rc, after, stop = run_full(sb)
        reason = stop.get("reason", "")
        case(label, rc == 1 and stop.get("step") == "09c_probe_vs_seal" and all(m in reason for m in must) and not any(m in reason for m in must_not)
             and not (sb["E"] / "09d_env_gate.meta.json").exists() and (L.jload(sb["E"] / "09c_probe_vs_seal.json") or {}).get("ok") is False
             and ns_untouched(sb), f"rc={rc} stop={stop}")
    fn.__name__ = f"t_{name}"
    return fn


@ids("T60")
def t_s8_fail():
    flip = "p = pr + '/REIL_C6.lock.txt'\nb = bytearray(open(p, 'rb').read()); b[-2] ^= 1; open(p, 'wb').write(bytes(b))\n"
    s8 = ["import sys; print('다름: REIL_C6.lock.txt'); print('check FAIL (1)'); sys.exit(1)", L.NS_SB]
    sb = sb_new("t60", over={"07_emit": L.emit_then(flip), "08_check": s8})
    rc, after, stop = run_full(sb)
    d = sb["E"] / "07_probe_diff"
    tab = L.jload(d / "07_probe_diff.json") or {}
    copy = d / "files" / "REIL_C6.lock.txt"
    files = committed(sb)
    case("T60 S8 이 check OK 가 아님 (rc 1) → 첫 원인 08_check · PR 의 다른 파일 사본 → E2/07_probe_diff/ (README 봉인 아님) · S9 시작 0 · 정지 기록 커밋 (E2 만) · 옛 봉인 그대로 (§4-3 17)",
         rc == 1 and stop.get("step") == "08_check" and stop.get("reason") == "rc 1" and (d / "README.txt").is_file()
         and "봉인 아님" in (d / "README.txt").read_text(encoding="utf-8") and tab.get("copied") == ["REIL_C6.lock.txt"]
         and copy.is_file() and copy.read_bytes() == (sb["PR"] / "REIL_C6.lock.txt").read_bytes() != (sb["NS"] / "REIL_C6.lock.txt").read_bytes()
         and not (sb["E"] / "09a_records.meta.json").exists() and f"{L.E_NEW}/07_probe_diff/files/REIL_C6.lock.txt" in files
         and all(f.startswith(L.E_NEW + "/") for f in files) and "정지 기록" in msg_of(sb) and ns_untouched(sb) and after.get("ok") is False,
         f"rc={rc} stop={stop} copied={tab.get('copied')} files_has_copy={f'{L.E_NEW}/07_probe_diff/files/REIL_C6.lock.txt' in files}")


@ids("T61")
def t_s8_no_ok():
    sb = sb_new("t61", over={"08_check": ["print('check FAIL (0)')", L.NS_SB]})
    rc, after, stop = run_full(sb)
    tab = L.jload(sb["E"] / "07_probe_diff" / "07_probe_diff.json") or {}
    case("T61 S8 rc 0 이지만 'check OK' 출력 없음 → 첫 원인 08_check · 07_probe_diff 표 (같은 11 · 사본 0)",
         rc == 1 and stop.get("step") == "08_check" and "check OK" in stop.get("reason", "") and tab.get("copied") == []
         and (tab.get("compare") or {}).get("n_same") == 11, f"rc={rc} stop={stop} tab={str(tab)[:200]}")


@ids("T62")
def t_s9a_bytes():
    sb = sb_new("t62", over={"09a_records": L.rec09a(tamper="09_records/pip-24.0.dist-info.RECORD")})
    rc, after, stop = run_full(sb)
    case("T62 S9a 의 RECORD 원문 하나가 11 월 보존 원문과 바이트가 다름 → 첫 원인 09a_records · S9b 시작 0 (§4-3 18)",
         rc == 1 and stop.get("step") == "09a_records" and "pip-24.0.dist-info.RECORD" in stop.get("reason", "")
         and not (sb["E"] / "09b_seal.meta.json").exists(), f"rc={rc} stop={stop}")


@ids("T63")
def t_d5_plain():
    sb = sb_new("t63", over={"09a_records": L.rec09a(sci=1)})
    rc, after, stop = run_full(sb)
    case("T63 RECORD 밖 파일 1 (실행 경로와 무관 · 채택 보류 표지 없음) → 멈춤 (D5 · §4-3 21) · 첫 원인 09a_records",
         rc == 1 and stop.get("step") == "09a_records" and "RECORD 밖 파일 science 1" in stop.get("reason", "") and after.get("ok") is False,
         f"rc={rc} stop={stop}")


@ids("T64")
def t_d5_hold():
    sb = sb_new("t64", over={"09a_records": L.rec09a(test=1, hold=True, reasons=["test_tools/evil.pth"])})
    rc, after, stop = run_full(sb)
    end = L.jload(sb["E"] / "10_end.json") or {}
    msg = msg_of(sb)
    case("T64 (v3 T13 대체) RECORD 밖 실행 경로 관련 파일 (채택 보류 표지) → 11 월과 달리 멈춤 (D5) · 정지 기록 제목 · 10_end 에 표지 그대로",
         rc == 1 and stop.get("step") == "09a_records" and "test_tools 1" in stop.get("reason", "") and "정지 기록" in msg and "채택 보류" in msg
         and (end.get("adoption_hold") or {}).get("hold") is True, f"rc={rc} stop={stop} msg={msg}")


@ids("T67")
def t_s9d_rc():
    sb = sb_new("t67", over={"09d_env_gate": L.gate09d(ok=False, rc=1, bad=["seal"])})
    rc, after, stop = run_full(sb)
    case("T67 S9d 게이트 rc 1 → 첫 원인 09d_env_gate · ok 아님 (§4-3 19)", rc == 1 and stop.get("step") == "09d_env_gate" and stop.get("reason") == "rc 1"
         and after.get("ok") is False, f"rc={rc} stop={stop}")


@ids("T68")
def t_s9d_report():
    sb = sb_new("t68", over={"09d_env_gate": L.gate09d(ok=True, rc=0, bad=["unlisted"])})
    rc, after, stop = run_full(sb)
    case("T68 S9d 게이트 rc 0 이지만 보고의 대상 하나가 다름 (unlisted) → 멈춤 (rc 와 보고가 어긋남 · 대상 8 모두 같음이 아님)",
         rc == 1 and stop.get("step") == "09d_env_gate" and "S9d" in stop.get("reason", "") and "unlisted" in stop.get("reason", ""),
         f"rc={rc} stop={stop}")


@ids("T69")
def t_s9d_names():
    sb = sb_new("t69", over={"09d_env_gate": L.gate09d(ok=True, rc=0, names=L.GATE_NAMES[:7])})
    rc, after, stop = run_full(sb)
    case("T69 S9d 게이트 rc 0 · ok 이지만 대상이 7 (seal 빠짐) → 멈춤 (대상 8 의 이름 집합)",
         rc == 1 and stop.get("step") == "09d_env_gate" and "S9d" in stop.get("reason", ""), f"rc={rc} stop={stop}")


def repro(fn):
    """repro_v3_findings.py 의 사례를 새 대상으로 (같은 판정 · RED 는 red_repro_v3.*)."""
    def wrapped():
        fn(CTX)
    wrapped.__name__ = fn.__name__
    wrapped.ids = ({"r_n1": "R-N1", "r_n2a": "R-N2a", "r_n2b": "R-N2b", "r_n2c": "R-N2c", "r_n2d": "R-N2d", "r_n3a": "R-N3a", "r_n3b": "R-N3b",
                    "r_w1": "R-W1"}[fn.__name__],)
    return wrapped


TESTS = [
    t_happy, t_no_precheck_harness, t_no_precheck_runner,
    t_approval("missing", "T3 승인 블록 없음 → precheck rc 2", "정확히 하나가 아님 (0)"),
    t_approval("two", "T5 승인 블록 둘 → precheck rc 2", "정확히 하나가 아님 (2)"),
    t_approval("bad_runner_sha", "T4 승인 블록의 실행기 sha 틀림 → precheck rc 2", "runner_sha256"),
    t_approval("wrong_request", "T15 승인 블록이 다른 요청서 (경로 · sha 는 서로 맞음 · 예: v1) 를 가리킴 → precheck rc 2", "요청서 경로"),
    t_no_cert, t_timeout_group, t_survivor, t_first_failure, t_commit_hook, t_total, t_harness_kill, t_s10_small,
    t_prestaged, t_staged_during_run, t_runner_stopped, t_leftover_after_exit,
    t_approval("changed_after", "T16 승인 블록 도입 뒤 같은 경로 요청서와 블록 안 sha 를 같이 바꿈 → precheck rc 2 (Codex V2-N3 · agy B3 (1))", "도입 커밋"),
    t_unrelated_after, t_request_str,
    t_approval("req_changed_before", "T19 요청 커밋 뒤 요청서를 고치고 블록에 새 sha → precheck rc 2 (요청 커밋의 요청서 ≠ 블록)", "요청 커밋의 요청서"),
    t_protected_dirty, t_s10_precommit_stop, t_secret_values, t_broken_precheck, t_block_list, t_hook_stages,
    t_prod_pins, t_prod_pins_harness, t_no_test_switch, t_kill_unconfirmed,
    # 재구축 §3-5 의 시험 항목
    t_nov_block_ignored, t_nov_only,
    t_approval("kind_reseal", "T32 새 울타리인데 kind 가 11 월 것 (C4ENV_RESEAL_EXECUTION) → precheck rc 2", "C4ENV_REBUILD_EXECUTION"),
    t_approval("missing_tool", "T33 승인 블록에 고정 도구 sha 칸 (gate_sha256) 이 없음 → precheck rc 2", "gate_sha256 없음"),
    t_approval("bad_tool", "T34 승인 블록의 프로필 스크립트 sha (profile_sha256) 틀림 → precheck rc 2", "reil_c6_profile.py 의 sha 가 승인 블록 (profile_sha256)"),
    t_sp_parent_missing, t_sp_present, t_sp_symlink, t_sp_extra_entry, t_runner_sp_parent,
    t_options_pf_runtime, t_options_pf_before,
    _s9c_case("t52", "T52 비교용 COBYQA_OPTIONS.json 의 initial_tr_radius planned 가 '0.1' → S9c 옵션 변경 0 장치가 멈춤 (§4-4 · §4-3 20)",
              "j['options']['initial_tr_radius']['planned'] = '0.1'", ["옵션 변경 0", "initial_tr_radius planned '0.1'"]),
    _s9c_case("t53", "T53 비교용 COBYQA_OPTIONS.json 의 구현 파일에 models.py 가 더해짐 (다섯 = 3 단계의 것) → S9c 멈춤 (§4-4)",
              "j['implementation_files_sha256']['scipy/_lib/cobyqa/models.py'] = '0' * 64", ["옵션 변경 0", "구현 파일"], ["planned"]),
    _s9c_case("t54", "T54 비교용 COBYQA_OPTIONS.json 의 바이트만 다름 (설명 한 줄 · planned · 구현 파일 그대로) → S9c 의 sha 대조가 멈춤 (§4-4)",
              "j['options']['initial_tr_radius']['description'] += ' (x)'", ["옵션 변경 0", "COBYQA_OPTIONS.json sha"], ["planned", "구현 파일"]),
    t_s8_fail, t_s8_no_ok, t_s9a_bytes, t_d5_plain, t_d5_hold,
    _s9c_case("t65", "T65 비교용 emit 의 .npy 하나가 옛 봉인과 바이트가 다름 → S9c 멈춤 (11 파일 바이트 · §4-3 18)",
              "b = bytearray(open(pr + '/sobol_unit_seed0.npy', 'rb').read()); b[-1] ^= 1; open(pr + '/sobol_unit_seed0.npy', 'wb').write(bytes(b))",
              ["비교용 ↔ 옛 봉인 다름", "sobol_unit_seed0.npy"], ["옵션 변경 0"]),
    _s9c_case("t66", "T66 비교용 emit 에 옛 봉인에 없는 파일이 하나 더 → S9c 멈춤 (이름 집합)",
              "open(pr + '/EXTRA.txt', 'w').write('x')", ["비교용 ↔ 옛 봉인 다름", "EXTRA.txt"], ["옵션 변경 0"]),
    t_s9d_rc, t_s9d_report, t_s9d_names,
    # V3-N1–N3 재현 시험 (새 대상 · RED = red_repro_v3.*)
    *[repro(f) for f in RP.TESTS],
]


def main() -> int:
    global SALT
    ap = argparse.ArgumentParser(description="재구축 실행기 · 하네스 샌드박스 자체 시험")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", type=Path, help="저장소 뿌리 (읽기만 — 임시 거울을 만든다 · 고정값 대조)")
    src.add_argument("--code-root", type=Path, help="이미 만든 코드 거울 (변이 증명)")
    ap.add_argument("--salt", default="", help="표지 프로세스 이름에 붙이는 세 자리 (변이 증명)")
    a = ap.parse_args()
    if a.salt and not (len(a.salt) == 3 and a.salt.isdigit()):
        print("--salt 는 세 자리 숫자", file=sys.stderr)
        return 2
    SALT = a.salt
    L.assert_sp0_absent("시작")
    with tempfile.TemporaryDirectory(prefix="rebuild_selftest_") as tmp:
        tmp = Path(tmp)
        if a.code_root is None:
            code = tmp / "code"
            shas = L.make_mirror(a.repo, code)
        else:
            code = a.code_root
            shas = {rel: L.sha(code / rel) for rel in L.MIRROR_FILES}
        for rel in (L.NEW_RUN, L.NEW_HAR, L.V3_RUN, L.V3_HAR, L.K_REL, L.PF_REL, L.G_REL, L.ENVP_REL):
            print(f"{rel} sha256 {shas[rel]}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode} · salt {SALT or '-'}")
        (tmp / "sb").mkdir()
        CTX.update({"T": "new", "ROOT": tmp / "sb", "code": code, "H": L.load(code / L.NEW_HAR, "harness_under_test"), "case": case})
        for fn in TESTS:
            try:
                fn()
            except Exception as exc:
                case(f"{','.join(getattr(fn, 'ids', (fn.__name__,)))} 예외 ({fn.__name__})", False, f"{type(exc).__name__}: {exc}")
            L.assert_sp0_absent(fn.__name__)
        n_ok = sum(ok for _, ok in RESULTS)
        print(f"{n_ok} / {len(RESULTS)} PASS")
        return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
