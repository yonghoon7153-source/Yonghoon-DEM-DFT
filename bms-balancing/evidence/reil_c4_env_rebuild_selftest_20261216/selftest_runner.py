"""재구축 실행기 · 하네스 샌드박스 자체 시험 (2026-12-16 · 원장 §188 · §189 — CE 정정 세대) — 진짜 단계 (venv · pip · 내려받기 · 설치 · emit · check ·
게이트) 는 0.

앞 세대 (evidence/reil_c4_env_rebuild_selftest_20261215/selftest_runner.py · 74 사례 · sha 6ccb0031…) 의 사례를 **모두** 옮기고 (적용 안 되는 것 0 ·
약하게 한 판정 0), CE 재현 시험 49 (repro_ce_findings.py · 새 대상) 와 새 사례를 더했다.
- 새 사례: T1i (바깥 반환의 v3 칸 — argv · cwd · 하네스 · 시작 스크립트 sha · 원점 기준 시각 · 정리 표본 모음) · T9c (서명 설정 짝 — `commit.gpgsign`
  true 면 `commit-tree -S` · 가짜 ssh 서명기) · T26c (plumbing 커밋이라 pre-commit 훅이 돌지 않음 · 그래도 커밋 = E2 만) · T71 (S9e 표 · 정상 경로) ·
  T72 (precheck 파일을 lstat 뒤 · 열기 전에 바꿔치기 → fstat ≠ lstat 거부) · T73a–f (바깥 반환의 칸 하나만 앞뒤 맞게 바꿈 — kind · mode · rc (거짓 0) ·
  cwd · 시작 스크립트 sha · stderr sha) · T74 (S10 의 git add 전 실제 index `git diff --cached` 만 실패 → 첫 원인 S10 · index 를 바꾸는 git 0 —
  R-N2d 의 옛 기대 (S10 의 cached rc 확인) 를 옮겨 받는 사례 · R-N2d 는 이제 그 앞의 전체 `git status` 에서 멈춘다) · T75a · T75b (자체 검토 —
  게시 (update-ref) 는 게시 뒤 두 단계 몫 10 s 가 남았을 때만 · 게시한 뒤의 실제 index 맞춤 (reset) · HEAD 확인은 시간으로 건너뛰지 않음. 고친 판
  개발 중 찾음 · v2 에는 없는 단계라 v2 RED 대신 고치기 전 판 (실행기 831ed5ce…) 에서 RED — README '자체 검토').
- 새 사례 (v3 판 2 차 · 본 세션 검토 · README '2 차'): T27c (post_publish_timeout_s = 15.0 · 하네스 run 상한 − total_s = 60 ≥ 2 × 15 + 10 고정) ·
  T76a · T76b (S10-P2 — 게시 뒤 git 셋의 timeout = 15 s 고정 · Run.left() 가 1 s 여도 3 s 걸린 reset 이 끝까지 · 배정 넘김은 rc 1) · T77a · T77b · T77c
  (S10-P2b — update-ref 가 rc 1 · timeout 이어도 가지 값 = 새 커밋이면 게시됨 → 실제 index 맞춤 · 그 밖이면 '알 수 없음' · reset 0) · T78 (S10-P3 —
  게시 직후 E2 바꿔치기 → 맞춤은 함 · 쓰기 0 · rc 3 의 stderr 에 sha · 맞춤 끝) · T79a · T79b (S10-P4 — 게시 뒤 reset 실패 · 끊김 → 손 맞춤 안내 ·
  안내대로 하면 깨끗) · T80a · T80b (PC-1 — precheck 의 대조 중 예외 → JSON 하나 · rc 2 · traceback 0 · run 의 rc 2 줄에 원인). RED = 고치기 전 판
  (보존 커밋 aefc9cc2 의 실행기 3c6c583d… · make_prefix_mirror.py s10p2) · PC-1 은 v2 에서도 (make_prefix_mirror.py v2).
- 3 차 (주 세션 결정 D-a · D-c · README '3 차'): T77a · T77b 의 기대를 바꿈 (길 B 는 관측 생략 — update-ref 뒤 git 은 정확히 셋 · 표지) · 새 사례
  T77d (가지 읽기 OSError → '알 수 없음' · publish_check.read 에 OSError · reset 0 · index 그대로 · rc 1) · T77e (같은 OSError + 정체 잃음 → rc 3 의
  stderr 가 '게시 여부를 알 수 없다' · '게시 전' 아님) · T27c 의 주 판정 = 60 ≥ 3 × 15 + 10. RED = 보존 커밋 39c3ef9d 의 실행기 f637b8d1…
  (make_prefix_mirror.py s10p2c).
- 바뀐 기대 (README '바뀐 기대' 에 까닭): T9b (pre-commit 훅 → 가지 ref 잠금 · update-ref 실패 · 커밋은 가지에 없음) · T26 (pre-commit 훅이 끼워 넣기 →
  격리 index 의 write-tree 앞 끼워 넣기 · 변경 집합 대조가 게시 **전에** 잡음 — 앞 세대는 커밋이 가지에 남음) · T27 (요청서 v3 경로 · guarded 에 _20261216 ·
  보호 파일에 재구축 요청서 v1 · v2 · install_areas) · R-N2d (repro_v3_findings.py 쪽 — 첫 원인 = 전체 `git status` 실패).
- 판정 꼴 (Codex CE-N1 의 변이 증명 지적): 사례 ID 마다 PASS · FAIL (판정을 돌렸고 거짓) · UNREACHED (함수가 판정 전에 예외 · 판정 없음) 를 따로 적는다
  (`--status-out` 의 JSON · 끝 줄 합계). T1 묶음 · 다른 사례의 읽기는 예외 대신 FAIL 이 되게 (없으면 빈 값 · None) 바꿨다 — 판정 내용은 그대로.

  /usr/bin/python3.11 -I -B selftest_runner.py --repo /home/user/Yonghoon-DEM-DFT     (저장소를 읽기만 해서 임시 거울을 만든다 · 고정값 대조)
  /usr/bin/python3.11 -I -B selftest_runner.py --code-root <거울> [--salt NNN] [--status-out F]   (변이 증명 — 거울의 사본만 바뀐다)

임시 git 저장소 (샌드박스) 에 실행기 · 하네스 · 대조기 · 프로필 · 게이트 · env_profile 사본 + 가짜 요청서 · 원장 (승인 블록) + 옛 봉인 11 파일 사본 +
가짜 11 월 RECORD 를 두고, 단계 argv 를 가짜 명령으로 바꾼 계획으로 하네스 → 실행기를 끝까지 돌린다 (sandbox_lib.py). 진짜 SP₀ 는 만들지 않는다
(sandbox_lib.harness · run_direct 가 부르기 앞뒤로 · 이 파일이 사례마다 본다).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


L = _load("sandbox_lib")
RP = _load("repro_v3_findings")
RC = _load("repro_ce_findings")
RESULTS = []          # (ID, 이름, ok)
STATUS: dict = {}     # ID → "PASS" | "FAIL" | "UNREACHED" (Codex CE-N1 — 판정을 돌린 FAIL 과 판정에 이르지 못한 것을 가른다)
ERRORS: list = []     # 선언한 ID 를 다 판정한 뒤의 예외 · 선언 밖 ID (rc 1)
CTX: dict = {}
SALT = ""


def case(name: str, ok: bool, detail="") -> None:
    cid = name.split()[0]
    RESULTS.append((cid, name, bool(ok)))
    STATUS[cid] = "PASS" if ok and STATUS.get(cid, "PASS") == "PASS" else "FAIL"
    print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" — {detail}" if detail and not ok else ""), flush=True)


def g(d, *keys):
    """겹친 dict 에서 값 — 칸이 없거나 dict 가 아니면 None (판정이 예외 대신 FAIL 이 되게 · 판정 내용은 그대로)."""
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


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

def ls(p):
    """폴더 목록 (정렬) — 폴더가 아니면 None (판정이 예외 대신 FAIL 이 되게)."""
    try:
        return sorted(os.listdir(p)) if os.path.isdir(p) else None
    except OSError:
        return None


def sha_or_none(p):
    try:
        return L.sha(p)
    except OSError:
        return None


def size_or_none(p):
    try:
        return os.stat(p).st_size
    except OSError:
        return None


@ids("T1a", "T1b", "T1c", "T1d", "T1e", "T1f", "T1g", "T1h", "T1i", "T71", "T14")
def t_happy():
    sb = sb_new("t1")
    rc_p = harness(sb, "precheck")
    probs = L.precheck_problems(sb)
    case("T1a precheck → rc 0 · 문제 0 · 실행기 쓰기 0 (기록 폴더 · 작업 뿌리 없음) · SP₀ 에는 하네스 출력 하나뿐",
         rc_p == 0 and probs == [] and not sb["E"].exists() and not sb["R"].exists() and ls(sb["sp"]) == ["c4env18r_outer"],
         str(probs)[:300])
    pre_outer = L.jload(sb["cfg"]["outer"] / "precheck" / "outer_return.json") or {}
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
         end.get("phase") == "PRE_COMMIT" and g(end, "s10", "status") == "PENDING" and "commit" not in end)
    case("T1d 11_after_commit.json (커밋 밖) = 커밋 rc 0 · 새 커밋 · HEAD 일치 · S10 · 전체 · 디스크 한도 안 · protected_changed [] · ok",
         after.get("ok") is True and g(after, "commit", "rc") == 0 and g(after, "commit", "head_after") == head and g(after, "s10", "within")
         and g(after, "total", "within") and g(after, "disk", "within") and after.get("protected_changed") == []
         and after.get("kind") == "C4ENV_REBUILD_AFTER_COMMIT" and not (sb["E"] / "11_after_commit.json").exists(), str(after)[:300])
    case("T1e 바깥 반환 outer_return.json = rc 0 · 상한 안 · stdout / stderr sha · kind",
         outer.get("rc") == 0 and outer.get("killed_at_limit") is False and outer.get("kind") == "C4ENV_REBUILD_OUTER_RETURN"
         and g(outer, "stdout", "sha256") == sha_or_none(sb["cfg"]["outer"] / "run" / "stdout.log") is not None)
    s2 = L.read_text(sb["E"] / "02_download_science.stdout.log")
    meta = L.jload(sb["E"] / "02_download_science.meta.json") or {}
    bad = [n for n in ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSL_CERT_FILE", "PIP_INDEX_URL", "SANDBOX_FAKE_TOKEN", "PYTHONPATH", "PYTHONSTARTUP")
           if f"'{n}'" in s2]
    case("T1f 자식 env — CA 변수 넷 · PIP_CERT 밖 PIP_* · 비밀 형태 이름 · PYTHONPATH · PYTHONSTARTUP 빠짐 · PIP_CERT · PIP_CONFIG_FILE=/dev/null 있음 (ENV18-N1)",
         not bad and "'PIP_CERT'" in s2 and "'PIP_CONFIG_FILE'" in s2 and g(meta, "env", "removed_ca_names") == ["CURL_CA_BUNDLE", "REQUESTS_CA_BUNDLE", "SSL_CERT_FILE"]
         and g(meta, "env", "runner_set", "PIP_CONFIG_FILE") == "/dev/null" and "SANDBOX_FAKE_TOKEN" in (g(meta, "env", "removed_secret_names") or [])
         and "PIP_INDEX_URL" in (g(meta, "env", "removed_pip_names") or []) and g(meta, "env", "removed_py_names") == ["PYTHONPATH", "PYTHONSTARTUP"],
         f"bad={bad} meta.env={meta.get('env')}")
    s0 = L.jload(sb["E"] / "00_s0_precheck.json") or {}
    diff = sb["E"] / "00_runner_vs_v3.diff"
    appr = L.jload(sb["E"] / "00_approval.json") or {}
    case("T1g S0 기록 — PIP_CERT 파일의 크기 · sha (경로는 안 적음) · precheck 원문 사본 · 실행기 사본 · v3 실행기 대비 diff · 승인 블록 사본 (새 kind)",
         g(s0, "pip_cert", "sha256") == L.sha(sb["cert"]) and bool(s0) and str(sb["cert"]) not in L.read_text(sb["E"] / "00_s0_precheck.json")
         and (sb["E"] / "00_precheck_before_t0" / "outer_return.json").is_file() and sha_or_none(sb["E"] / "00_runner.py") == L.sha(CTX["code"] / L.NEW_RUN)
         and sha_or_none(sb["E"] / "00_harness.py") == L.sha(CTX["code"] / L.NEW_HAR)
         and diff.is_file() and L.read_text(diff).startswith(f"--- {L.V3_RUN}\n+++ {L.NEW_RUN}\n") and diff.stat().st_size > 1000
         and (appr.get("approval_block") or {}).get("kind") == "C4ENV_REBUILD_EXECUTION" and g(s0, "sp", "entries") == ["c4env18r_outer"],
         f"diff={diff.is_file()} appr={str(appr)[:200]} sp={s0.get('sp')}")
    r9a = L.jload(sb["E"] / "09a_records_vs_nov.json") or {}
    r9c = L.jload(sb["E"] / "09c_probe_vs_seal.json") or {}
    r9d = L.jload(sb["E"] / "09d_env_gate.json") or {}
    dirs = r9a.get("dirs", {})
    case("T1h S9 기록 — S9a 바이트 (3 + 1 같음 · 다름 0) · RECORD 밖 0 · 0 · S9c 11 / 11 · 옵션 장치 문제 0 · S9d 대상 8 · 07_probe_diff 없음 · PR 은 저장소 밖 (봉인 아님)",
         r9a.get("ok") is True and g(dirs, "09_records", "same") == 3 and g(dirs, "09_test_tool_records", "same") == 1
         and r9a.get("unlisted") == {"science": 0, "test_tools": 0} and r9c.get("ok") is True and g(r9c, "compare", "n_same") == 11
         and g(r9c, "compare", "n_seal") == 11 and g(r9c, "options_guard", "problems") == [] and r9d.get("ok") is True
         and sorted(r9d.get("checks") or {}) == sorted(L.GATE_NAMES) and not (sb["E"] / "07_probe_diff").exists()
         and sb["PR"].is_dir() and not str(sb["PR"]).startswith(str(sb["repo"])) and ls(sb["PR"]) is not None and len(ls(sb["PR"])) == 11,
         f"r9a={str(r9a)[:200]} r9c.ok={r9c.get('ok')} r9d={str(r9d)[:120]}")
    tr = outer.get("t_rel") or {}
    order = ["prepare_end_rel", "runner_start_rel", "runner_exit_rel", "terminate_attempt_rel", "cleanup_end_rel", "return_rel"]
    times = [tr.get(k) for k in order]
    wrap = sb["root"] / "run_wrapper.py"
    pcopy = g(s0, "precheck_copy") or {}
    case("T1i (v3 판 · CE-B3 · CE-IF2) 바깥 반환 — mode · argv (-I -B · 시작 스크립트 · mode) · cwd · 하네스 · 시작 스크립트 sha · stderr 크기 · sha · "
         "원점 기준 시각 6 (차례) · elapsed = 반환 직전 · 정리 표본 모음 0 · 남은 자손 없음 — precheck 사본 = 바깥 반환이 적은 크기 · sha · "
         "서명 설정 꺼짐 (샌드박스 commit.gpgsign false) → 서명 안 함 (T9c 의 짝)",
         outer.get("mode") == "run" and outer.get("argv") == [L.PY, "-I", "-B", str(wrap), "run"] and outer.get("cwd") == str(sb["repo"])
         and outer.get("harness_sha256") == L.sha(CTX["code"] / L.NEW_HAR) and outer.get("runner_sha256_at_launch") == L.sha(wrap)
         and g(outer, "stderr", "bytes") == size_or_none(sb["cfg"]["outer"] / "run" / "stderr.log") is not None
         and g(outer, "stderr", "sha256") == sha_or_none(sb["cfg"]["outer"] / "run" / "stderr.log")
         and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in times) and times == sorted(times)
         and outer.get("elapsed_s") == tr.get("return_rel") and g(outer, "sweep", "seen") == [] and outer.get("leftover_after_exit") is False
         and pre_outer.get("mode") == "precheck" and pre_outer.get("argv") == [L.PY, "-I", "-B", str(wrap), "precheck"]
         and all(pcopy.get(n) == {"bytes": g(pre_outer, n.split(".")[0], "bytes"), "sha256": g(pre_outer, n.split(".")[0], "sha256")}
                 for n in ("stdout.log", "stderr.log"))
         and sha_or_none(sb["E"] / "00_precheck_before_t0" / "stdout.log") == g(pre_outer, "stdout", "sha256")
         and g(after, "commit", "signed") is False and "gpgsig" not in L.git(sb["repo"], "cat-file", "-p", "HEAD", check=False),
         f"t_rel={tr} mode={outer.get('mode')} argv={outer.get('argv')} seen={g(outer, 'sweep', 'seen')} pcopy={str(pcopy)[:160]} "
         f"signed={g(after, 'commit', 'signed')}")
    rep = L.jload(sb["E"] / "09e_hashless_rows.json") or {}
    areas = {k: (g(v, "rel"), g(v, "records"), g(v, "rows_hashless"), g(v, "problems")) for k, v in (rep.get("areas") or {}).items()}
    case("T71 (v3 판 · CE-B4) S9e 표 (정상) — 설치 영역 둘 (과학 site-packages · 시험 도구 --target) 마다 RECORD 1 · 해시 없는 줄 2 (pyc · RECORD 자기 줄) · "
         "문제 0 · ok · 단계 기록 09e rc 0 · 표가 커밋에 듦",
         rep.get("ok") is True and rep.get("problems") == []
         and areas == {"science": (L.SCI_AREA, 1, 2, []), "test_tools": (L.TT_AREA, 1, 2, [])}
         and any(s.get("step") == "09e_hashless_rows" and s.get("rc") == 0 for s in end.get("steps") or [])
         and f"{L.E_NEW}/09e_hashless_rows.json" in files, f"areas={areas} ok={rep.get('ok')} steps={[s.get('step') for s in end.get('steps') or []][-4:]}")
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
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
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
         and not L.leftover(f"sleep {m}") and after.get("ok") is False and g(after, "commit", "rc") == 0 and "정지 기록" in msg_of(sb),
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
         and any("비밀값" in f.get("reason", "") for f in after.get("followups") or []) and g(after, "commit", "attempted") is False
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"], f"stop={stop} followups={after.get('followups')}")


@ids("T9b")
def t_commit_hook():
    # 2026-12-16 바뀐 기대 (README): 커밋은 plumbing (commit-tree · update-ref) 이라 pre-commit 훅이 돌지 않는다 (T26c) — 커밋 실패를 가지 ref 잠금
    # (`<가지>.lock` · 단계 06 이 만든다) 으로 낸다 → 게시 (update-ref) rc 128. 앞 세대 판정 (시도함 · 실패 rc · 새 커밋 없음 · ok 아님 · rc 1 ·
    # 첫 원인 S10 · 'commit') 은 그대로 · 실패 rc 는 그 단계의 rc (128) 와 정확히 같아야 하고 HEAD 는 그대로여야 한다 (새 커밋 객체는 가지에 없음).
    hold = ("import subprocess; b = subprocess.run(['git', 'symbolic-ref', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip(); "
            "open('.git/' + b + '.lock', 'x').write('held by another writer\\n')")
    sb = sb_new("t9b", over={"06_install_test": [hold]})
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    case("T9b 커밋 실패 (가지 ref 잠금 · update-ref rc 128) → 11_after_commit 에 실패 rc · 새 커밋 없음 (HEAD 그대로) · ok 아님 · 실행기 rc 1 · "
         "STOP.json 첫 원인 S10 (Codex V2-C2 · 2026-12-16 바뀐 꼴)",
         rc == 1 and c.get("attempted") is True and c.get("rc") == 128 and (c.get("steps") or [[None, None]])[-1] == ["update-ref", 128]
         and c.get("new_commit") is False and after.get("ok") is False and stop.get("step") == "S10" and "commit" in stop.get("reason", "")
         and "update-ref" in stop.get("reason", "") and (after.get("stopped") or {}).get("step") == "S10"
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and bool(c.get("new_sha")) and c.get("head_after") is None,
         f"stop={stop} commit={str(c)[:300]}")


@ids("T10")
def t_total():
    slow = ["import time; time.sleep(1.5)"]
    sb = sb_new("t10", total_s=6.0, s10_allot=60.0, over={k: slow for k in ("01_venv", "02_download_science", "03_download_test", "04a_wheels_science",
                                                                          "05_install_science")})
    rc, after, stop = run_full(sb)
    case("T10 전체 1,800 s 의 축소판 (6 s) 소진 → 자식을 시작하지 않거나 timeout · S10 은 5 s 미만이면 커밋 시작 안 함 · ok 아님",
         rc == 1 and bool(stop) and after.get("ok") is False and g(after, "total", "within") is False, f"stop={stop} commit={after.get('commit')}")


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
         rc == 1 and g(after, "commit", "attempted") is False and "5 s 미만" in (g(after, "commit", "skipped_reason") or "")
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
    err = L.read_text(sb["cfg"]["outer"] / "precheck" / "stderr.log")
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
    names = {h.get("env_name") for h in after.get("secret_scan_hits") or []}
    case("T23 단계 출력에 PIP_CERT 경로 · 프록시 값이 찍힘 → S10 비밀값 검사가 잡음 (이름만 기록) · 커밋 안 함 (agy N3)",
         rc == 1 and g(after, "commit", "attempted") is False and {"PIP_CERT", "https_proxy"} <= names
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"], f"rc={rc} names={names} commit={after.get('commit')}")


@ids("T24")
def t_broken_precheck():
    sb = sb_new("t24")
    harness(sb, "precheck")
    (sb["cfg"]["outer"] / "precheck" / "stdout.log").write_text("{ 깨진 기록", encoding="utf-8")
    rc = harness(sb, "run")
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    case("T24 precheck 기록이 깨짐 → run rc 2 · 통제된 거부 (traceback 0) · 기록 폴더 없음 (agy N5)",
         rc == 2 and "precheck 기록" in out and "Traceback" not in err and not sb["E"].exists(), f"rc={rc} err={err[-200:]!r}")


@ids("T18b")
def t_block_list():
    sb = sb_new("t18b", approval="block_list")
    rc = harness(sb, "precheck")
    err = L.read_text(sb["cfg"]["outer"] / "precheck" / "stderr.log")
    p = probs_of(sb)
    case("T18b 승인 블록 JSON 이 객체가 아님 (배열) → precheck rc 2 · 통제된 거부 (traceback 0)",
         rc == 2 and "JSON 객체가 아님" in p and "Traceback" not in err, f"rc={rc} probs={p[:200]} err={err[-200:]!r}")


@ids("T26")
def t_hook_stages():
    # 2026-12-16 바뀐 기대 (README): 커밋은 격리 index 의 plumbing 이라 pre-commit 훅이 돌지 않는다 (T26c). 같은 위험 (커밋 직전 범위 밖 파일이
    # 커밋 tree 에 끼어듦) 을 격리 index 의 write-tree 바로 앞 끼워 넣기 (가짜 git · 실행기 프로세스만) 로 낸다. 앞 세대 판정 (변경 집합 ≠ 기록 파일 →
    # 첫 원인 S10 · changed_files_match 거짓 · ok 아님 · rc 1) 은 그대로 · 앞 세대의 '커밋이 가지에 남음' 은 '게시하지 않음' (HEAD 그대로) 으로 바뀐다.
    sb = sb_new("t26")
    inject = ('case "$*" in *" write-tree"*) if [ -n "$GIT_INDEX_FILE" ]; then '
              f'R={str(sb["repo"])!r}; mkdir -p "$R/notes" && echo hook > "$R/notes/hook.txt" && '
              '/usr/bin/git -C "$R" --no-optional-locks add -f notes/hook.txt; fi;; esac\n')
    L.fake_bin(sb, git_body=inject)                       # precheck 앞 (CE-B3 — 시작 스크립트가 precheck · run 에서 같아야 한다)
    rc, after, stop = run_full(sb)
    files = committed(sb)
    c = after.get("commit") or {}
    case("T26 커밋 tree 를 만들기 직전 범위 밖 파일이 (격리) index 에 끼어듦 → 새 커밋의 변경 집합 ≠ 기록 파일 → 게시하지 않음 (HEAD 그대로 · "
         "실제 index 그대로) · 첫 원인 S10 · ok 아님 · rc 1 (2026-12-16 바뀐 꼴)",
         rc == 1 and files == [] and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and stop.get("step") == "S10"
         and "변경 집합" in stop.get("reason", "") and c.get("changed_files_match") is False and c.get("new_commit") is False
         and after.get("ok") is False and L.cached(sb) == "" and any("write-tree" in ln for ln in L.git_log_lines(sb)),
         f"rc={rc} stop={stop} committed={files[:5]} commit={str(c)[:200]} cached={L.cached(sb)!r}")


@ids("T26c")
def t_hooks_not_run():
    sb = sb_new("t26c")
    marks = {}
    for h in ("pre-commit", "commit-msg", "prepare-commit-msg", "post-commit"):
        m = sb["root"] / f"hook_ran_{h}.txt"
        marks[h] = m
        p = sb["repo"] / ".git" / "hooks" / h
        p.write_text(f"#!/bin/sh\necho ran > {str(m)!r}\nexit 1\n", encoding="utf-8")
        p.chmod(0o755)
    rc, after, stop = run_full(sb)
    files = committed(sb)
    ran = sorted(h for h, m in marks.items() if m.exists())
    case("T26c (v3 판 · CE-B5) 커밋은 plumbing (commit-tree · update-ref) — pre-commit · commit-msg · prepare-commit-msg · post-commit 훅 (모두 exit 1) 이 "
         "돌지 않음 · run rc 0 · 새 커밋 1 = E2 만 (README: 훅을 돌리지 않는 것이 v2 의 `git commit` 과 다른 점)",
         rc == 0 and ran == [] and bool(files) and all(f.startswith(L.E_NEW + "/") for f in files) and L.n_commits(sb) == 1 and after.get("ok") is True,
         f"rc={rc} ran={ran} n={len(files)} stop={stop}")


@ids("T9c")
def t_signing_parity():
    log = CTX["ROOT"] / f"t9c_sign{SALT}.log"
    signer = CTX["ROOT"] / f"t9c_fake_ssh_sign{SALT}.sh"
    signer.write_text("#!/bin/sh\n"
                      f"echo \"FAKE_SIGN $*\" >> {str(log)!r}\n"
                      "for last; do :; done\n"
                      "printf -- '-----BEGIN SSH SIGNATURE-----\\nU1NIU0lHZmFrZQ==\\n-----END SSH SIGNATURE-----\\n' > \"$last.sig\"\n"
                      "exit 0\n", encoding="utf-8")
    signer.chmod(0o755)
    sb = sb_new("t9c", git_config={"commit.gpgsign": "true", "gpg.format": "ssh", "gpg.ssh.program": str(signer),
                                   "user.signingkey": str(CTX["ROOT"] / "t9c_no_such_key")})
    rc, after, stop = run_full(sb)
    obj = L.git(sb["repo"], "cat-file", "-p", "HEAD", check=False)
    calls = L.read_text(log)
    case("T9c (v3 판 · CE-B5) 서명 설정 짝 — 저장소 설정 commit.gpgsign = true 면 commit-tree -S (git commit 과 같은 서명 도구 · 가짜 ssh 서명기) → "
         "새 커밋에 gpgsig · after.commit.signed 참 · run rc 0 (꺼져 있으면 서명 안 함 = T1i)",
         rc == 0 and after.get("ok") is True and g(after, "commit", "signed") is True and "gpgsig -----BEGIN SSH SIGNATURE-----" in obj
         and "-Y sign" in calls and L.n_commits(sb) == 1,
         f"rc={rc} signed={g(after, 'commit', 'signed')} gpgsig={'gpgsig' in obj} calls={calls[:120]!r} stop={stop}")


@ids("T72")
def t_precheck_swap_after_lstat():
    sb = sb_new("t72")
    pre = ("import os as _o\n"
           "_real_open = _o.open\n"
           "_done = []\n"
           "def _op(path, flags, mode=0o777, *, dir_fd=None):\n"
           "    if (not _done and dir_fd is not None and path == 'stderr.log'\n"
           "            and _o.readlink(f'/proc/self/fd/{dir_fd}').endswith('/c4env18r_outer/precheck')):\n"
           "        _done.append(1)\n"
           "        _o.unlink('stderr.log', dir_fd=dir_fd)\n"
           "        _o.mkfifo('stderr.log', dir_fd=dir_fd)\n"
           "    return _real_open(path, flags, mode) if dir_fd is None else _real_open(path, flags, mode, dir_fd=dir_fd)\n"
           "_o.open = _op\n")
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(pre), encoding="utf-8")    # precheck 앞 (precheck 에서는 돌지 않는다)
    rc_p = harness(sb, "precheck")
    err_size = size_or_none(sb["cfg"]["outer"] / "precheck" / "stderr.log")
    rc = harness(sb, "run")
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
    case("T72 (v3 판 · CE-B3) precheck 의 stderr.log (빈 일반 파일) 를 lstat 뒤 · 열기 전에 FIFO 로 바꿔치기 → 연 fd 의 fstat ≠ lstat → run rc 2 · "
         "E2 · R 없음 (크기 0 · sha 같아도 정체로 거부)",
         rc_p == 0 and err_size == 0 and rc == 2 and "lstat 과 연 파일 사이에 바뀌었다" in out and not sb["E"].exists() and not sb["R"].exists()
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"],
         f"rc_p={rc_p} err_size={err_size} rc={rc} E={sb['E'].exists()} out={out[-200:]!r}")


def _t73(label, field, edit):
    @ids(label.split()[0])
    def fn():
        sb = sb_new(f"t73_{field}")
        rc_p = harness(sb, "precheck")
        p = sb["cfg"]["outer"] / "precheck" / "outer_return.json"
        j = L.jload(p) or {}
        edit(j, sb)
        p.write_text(json.dumps(j, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
        rc = harness(sb, "run")
        out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
        needle = f'"precheck 바깥 반환이 지금 값 · 읽은 바이트와 다르다": "{field}"'
        case(label, rc_p == 0 and rc == 2 and needle in out and not sb["E"].exists() and not sb["R"].exists()
             and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"], f"rc_p={rc_p} rc={rc} needle={needle in out} out={out[-200:]!r}")
    fn.__name__ = f"t_t73_{field}"
    return fn


T73 = [
    _t73("T73a (v3 판 · CE-B3) 바깥 반환의 kind 만 바꿈 (앞뒤 맞음) → run rc 2 · E2 · R 없음", "kind",
         lambda j, sb: j.update({"kind": "C4ENV_RESEAL_OUTER_RETURN"})),
    _t73("T73b (v3 판 · CE-B3) 바깥 반환의 mode 를 run 으로 → run rc 2 · E2 · R 없음", "mode", lambda j, sb: j.update({"mode": "run"})),
    _t73("T73c (v3 판 · CE-B3) 바깥 반환의 rc 가 false (JSON 거짓 · 형까지 대조 — 0 과 다름) → run rc 2 · E2 · R 없음", "rc",
         lambda j, sb: j.update({"rc": False})),
    _t73("T73d (v3 판 · CE-B3) 바깥 반환의 cwd 가 다른 폴더 → run rc 2 · E2 · R 없음", "cwd", lambda j, sb: j.update({"cwd": str(sb["root"])})),
    _t73("T73e (v3 판 · CE-B3) 바깥 반환의 시작 스크립트 sha 가 다름 → run rc 2 · E2 · R 없음", "runner_sha256_at_launch",
         lambda j, sb: j.update({"runner_sha256_at_launch": "0" * 64})),
    _t73("T73f (v3 판 · CE-B3) 바깥 반환의 stderr 크기 · sha 가 읽은 바이트와 다름 (1 B · 'x') → run rc 2 · E2 · R 없음", "stderr",
         lambda j, sb: j.update({"stderr": {"bytes": 1, "sha256": hashlib.sha256(b"x").hexdigest()}})),
]


@ids("T74")
def t_s10_cached_fail():
    sb = sb_new("t74")
    body = (f"case \"$*\" in\n  *\" diff --cached --name-only -z\")\n"
            f"    if [ -e '{sb['E']}/10_end.json' ] && [ -z \"$GIT_INDEX_FILE\" ]; then echo 'fatal: simulated index read' >&2; exit 128; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)                  # precheck 앞 (래퍼 = 시작 스크립트가 precheck · run 에서 같게) · 10_end.json 뒤 (S10) 에만 실패
    rc, after, stop = run_full(sb)
    steps = g(after, "commit", "steps") or []
    touch = [ln for ln in L.git_log_lines(sb) if any(f" {w} " in f" {ln} " for w in ("add", "read-tree", "write-tree", "commit-tree", "update-ref", "reset"))]
    case("T74 (v3 판 · V3-N2 · CE-IF1) S10 의 git add 전 실제 index `git diff --cached` 만 실패 (rc 128 · 빈 출력) → '스테이지 0' 으로 보지 않음 · "
         "첫 원인 S10 · 커밋 시도 0 · index 를 바꾸는 git 0 · HEAD · index 그대로 · ok 아님 (R-N2d 의 옛 기대를 옮김)",
         rc == 1 and stop.get("step") == "S10" and "git diff --cached 실패 (rc 128)" in stop.get("reason", "")
         and g(after, "commit", "attempted") is False and steps == [["diff --cached", 128]] and touch == []
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and L.cached(sb) == "" and after.get("ok") is False,
         f"rc={rc} stop={stop} steps={steps} touch={touch[:3]}")


@ids("T75a")
def t_publish_reserve():
    """자체 검토 (2026-12-16 · 고친 판 개발 중 · v2 에는 없는 단계): 게시 (update-ref) 는 게시 뒤 실제 index 맞춤 (reset) · HEAD 확인까지 할 몫
    (10 s) 이 남았을 때만. commit-tree 안에서 4 s 늦춰 update-ref 앞 남은 몫을 5–10 s 로 → 게시하지 않음 (5 s 규칙만이면 게시한다)."""
    sb = sb_new("t75a", s10_allot=12.0)
    once = sb["root"] / "t75a.once"
    body = (f"case \"$*\" in\n  *\" commit-tree \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; sleep 4; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)                  # precheck 앞 (래퍼 = 시작 스크립트가 precheck · run 에서 같게)
    rc, after, stop = run_full(sb)
    touch = [ln for ln in L.git_log_lines(sb) if any(f" {w} " in f" {ln} " for w in ("update-ref", "reset"))]
    reason = stop.get("reason", "")
    case("T75a (v3 판 · CE-B5 · 자체 검토) update-ref 앞 남은 몫 5–10 s (commit-tree 4 s 지연 · S10 배정 12 s) → 게시하지 않음 (게시 + 게시 뒤 index 맞춤 몫 "
         "10 s) · update-ref · reset 0 · HEAD · 실제 index 그대로 · 첫 원인 S10 · ok 아님 · 기록은 작업트리에",
         once.exists() and rc == 1 and stop.get("step") == "S10" and "10 s 미만" in reason and "git update-ref 앞" in reason
         and "update-ref" in (g(after, "commit", "skipped_reason") or "") and g(after, "commit", "attempted") is True
         and g(after, "commit", "new_commit") is False and touch == [] and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"]
         and L.cached(sb) == "" and sb["E"].is_dir() and after.get("ok") is False,
         f"rc={rc} delayed={once.exists()} stop={stop} touch={touch[:2]} commit={str(after.get('commit'))[:300]}")


@ids("T75b")
def t_post_publish_sync():
    """자체 검토 (같은 날): 게시한 뒤의 두 단계 (실제 index 의 E2 맞춤 reset · HEAD 확인) 는 남은 시간으로 건너뛰지 않는다 — 건너뛰면 가지에는 E2 가
    있는데 실제 index 에는 없어 'E2 삭제' 가 스테이지된 채 남는다 (다음 `git commit` 이 E2 를 지운다). update-ref 안에서 9 s 늦춰 (S10 배정 13.5 s)
    reset 앞 남은 몫을 5 s 아래로 (≤ 4.5 s) 만든다."""
    sb = sb_new("t75b", s10_allot=13.5)
    once = sb["root"] / "t75b.once"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; sleep 9; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)                  # precheck 앞 (T75a 와 같은 까닭)
    rc, after, stop = run_full(sb)
    steps = g(after, "commit", "steps") or []
    new = g(after, "commit", "new_sha")
    e2_status = L.git(sb["repo"], "status", "--porcelain=v1", "--untracked-files=all", "--", L.E_NEW)
    case("T75b (v3 판 · CE-B5 · 자체 검토) 게시 (update-ref 9 s 지연) 뒤 남은 몫 < 5 s → 실제 index 맞춤 (reset) · HEAD 확인은 그래도 함 → "
         "실제 index = 새 HEAD (스테이지된 E2 삭제 0) · E2 추적 · 깨끗 · run rc 0 · ok",
         once.exists() and rc == 0 and after.get("ok") is True and steps[-3:] == [["update-ref", 0], ["reset", 0], ["rev-parse HEAD", 0]]
         and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.n_commits(sb) == 1 and L.cached(sb) == ""
         and e2_status == "" and (g(after, "s10", "elapsed_s") or 0) >= 9.0,
         f"rc={rc} delayed={once.exists()} stop={stop} steps={steps[-4:]} cached={L.cached(sb)[:120]!r} e2_status={e2_status[:120]!r} "
         f"s10={after.get('s10')}")


# ── 본 세션 검토 (2026-12-16 · v3 판 2 차) — S10-P2 · P2b · P3 · P4 · PC-1 ─────────────────────────────────────────
# RED = 고치기 전 판 (보존 커밋 aefc9cc2 의 실행기 3c6c583d… · 하네스 55e48f5c… — make_prefix_mirror.py s10p2) · PC-1 은 v2 에서도 (make_prefix_mirror.py v2).

def spy_pre(log: Path, *, jump_after=None, timeout_after=None, timeout_before=None, oserror_args=None) -> str:
    """실행기 프로세스 (래퍼 안) 의 subprocess.run 을 감싼다 — 시험 프로세스 · 하네스는 그대로. git 호출마다 하위 명령 · 인자 · 받은 timeout 을 log 에
    JSON 한 줄로 적고, 고른 하위 명령에서만:
    - jump_after: 그 호출이 끝난 뒤 실행기의 시계 (time.monotonic) 를 (그 호출이 받은 timeout + 1) s 앞으로 — 그 git 이 timeout 직전까지 걸린 것과 같은
      남은 몫 (전체 · 단계 배정 끝 → Run.left() = 최소 1 s). 진짜 시간은 흐르지 않는다 (subprocess 의 timeout 은 진짜 시계).
    - timeout_after: 진짜 명령을 돌린 뒤 TimeoutExpired (부작용은 일어났는데 실행기는 timeout 을 받음 — 예: 가지를 옮긴 update-ref).
    - timeout_before: 돌리지 않고 TimeoutExpired (끊긴 git — 부작용 0).
    - oserror_args (3 차 · D-c): 인자 앞부분이 이 목록과 같은 git 은 돌리지 않고 OSError (EIO · 부르지 못한 git — 부작용 0 · 예: 가지 읽기
      ["rev-parse", "--verify"])."""
    cfg = {"log": str(log), "jump_after": jump_after, "timeout_after": timeout_after, "timeout_before": timeout_before,
           "oserror_args": list(oserror_args) if oserror_args else None}
    return ("import json as _sj, subprocess as _ssp, time as _st\n"
            f"_SPY = {cfg!r}\n"
            "_spy_run, _spy_mono, _spy_off = _ssp.run, _st.monotonic, [0.0]\n"
            "_st.monotonic = lambda: _spy_mono() + _spy_off[0]\n"
            "def _spy(args, *a, **k):\n"
            "    argv = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]\n"
            "    sub = argv[4] if len(argv) > 4 and argv[0] == 'git' else None\n"
            "    if sub is not None:\n"
            "        with open(_SPY['log'], 'a', encoding='utf-8') as f:\n"
            "            f.write(_sj.dumps({'sub': sub, 'args': argv[4:], 'timeout': k.get('timeout')}) + '\\n')\n"
            "    if sub is not None and sub == _SPY['timeout_before']:\n"
            "        raise _ssp.TimeoutExpired(argv, k.get('timeout'))\n"
            "    if sub is not None and _SPY['oserror_args'] and argv[4:4 + len(_SPY['oserror_args'])] == _SPY['oserror_args']:\n"
            "        raise OSError(5, 'simulated I/O error (spy)')\n"
            "    r = _spy_run(args, *a, **k)\n"
            "    if sub is not None and sub == _SPY['timeout_after']:\n"
            "        raise _ssp.TimeoutExpired(argv, k.get('timeout'))\n"
            "    if sub is not None and sub == _SPY['jump_after'] and k.get('timeout') is not None:\n"
            "        _spy_off[0] += float(k['timeout']) + 1.0\n"
            "    return r\n"
            "_ssp.run = _spy\n")


def spy_setup(sb, git_body="", **kw) -> Path:
    """가짜 git (sandbox_lib.fake_bin · argv 기록) + 위 감시를 래퍼에 — precheck 앞에 (래퍼 = 시작 스크립트가 precheck · run 에서 같게). 돌려줌 = 감시 log."""
    log = sb["root"] / "spy.jsonl"
    d = L.fake_bin(sb, git_body=git_body)
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + spy_pre(log, **kw)), encoding="utf-8")
    return log


def spy_calls(log: Path) -> list:
    out = []
    for ln in L.read_text(log).splitlines():
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            out.append({"sub": "<깨진 줄>", "args": [], "timeout": None})
    return out


def staged_deletions(sb) -> list:
    """실제 index 에 스테이지된 E2 삭제 (HEAD 에는 있고 실제 index 에는 없는 E2 경로) — 게시 뒤 맞춤이 안 된 표지. `status --porcelain` 의 'D ' 줄로
    세지 않는다: L.git 이 출력 앞뒤 공백을 지워 첫 줄의 ' D' (작업트리에서만 지움 — T78 의 바꿔치기) 가 'D' 로 보인다 (dev15 에서 잡음)."""
    st = L.git(sb["repo"], "diff", "--cached", "--name-only", "--diff-filter=D", "--", L.E_NEW)
    return [ln for ln in st.splitlines() if ln]


@ids("T76a", "T76b")
def t_post_publish_timeout():
    """S10-P2: 게시 뒤 git 의 timeout 은 Run.left() (최소 1 s) 가 아니라 정해진 post_publish_timeout_s (15 s). update-ref 가 끝난 뒤 실행기의 시계를 그
    호출의 timeout + 1 s 앞으로 (전체 배정 끝 — S10 배정 200 s > 남은 전체라 update-ref 의 timeout = 남은 전체) · reset 은 가짜 git 에서 3 s 늦춘다.
    앞 판: reset 을 1 s 로 끊어 실제 index 에 'D ' 가 남고 첫 원인 S10 (timeout)."""
    sb = sb_new("t76", total_s=150.0, s10_allot=200.0)
    log = spy_setup(sb, git_body="case \"$*\" in\n  *\" reset -q \"*) sleep 3 ;;\nesac\n", jump_after="update-ref")
    rc, after, stop = run_full(sb)
    calls = spy_calls(log)
    k = next((i for i, x in enumerate(calls) if x.get("sub") == "update-ref"), None)
    post = calls[k + 1:] if k is not None else []
    new = g(after, "commit", "new_sha")
    case("T76a (S10-P2) 게시 뒤 git (reset · rev-parse HEAD · 관측 diff --cached) 의 timeout = post_publish_timeout_s 15 s — update-ref 뒤 전체 배정이 "
         "끝나 Run.left() 가 최소 1 s 여도 (앞 판: reset 의 timeout = 1 s)",
         k is not None and [x.get("sub") for x in post] == ["reset", "rev-parse", "diff"] and all(x.get("timeout") == 15.0 for x in post)
         and post[1].get("args") == ["rev-parse", "HEAD"],
         f"rc={rc} update_ref_at={k} post={[(x.get('sub'), x.get('timeout')) for x in post]}")
    case("T76b (S10-P2) 같은 실행 — 3 s 걸린 reset 이 끝까지 감 → 실제 index = 새 HEAD ('D ' 0) · HEAD 확인 · 관측 [] · 첫 원인 없음 · 전체 배정 넘김은 "
         "전처럼 total.within 거짓 → ok 아님 → rc 1 (11_after_commit.json 에)",
         rc == 1 and stop == {} and after.get("stopped") is None and g(after, "commit", "rc") == 0 and g(after, "commit", "timed_out") is False
         and g(after, "commit", "new_commit") is True and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.cached(sb) == ""
         and staged_deletions(sb) == [] and g(after, "commit", "real_index_staged_after") == [] and g(after, "commit", "head_after") == new
         and g(after, "total", "within") is False and after.get("ok") is False,
         f"rc={rc} stop={stop} commit={str(after.get('commit'))[:300]} total={after.get('total')} cached={L.cached(sb)[:120]!r}")


#: 3 차 (주 세션 결정 D-a) — 길 B (update-ref 가 성공을 알리지 않았지만 가지 = 새 커밋) 는 관측 diff --cached 를 생략하고 이 표지를 남긴다.
PATH_B_MARK = "생략 — 길 B (게시 뒤 git 셋 이내 · T27c)"


def _published_after_fail(tid: str, label: str, sb, how: str, log: Path) -> None:
    """T77a · T77b 의 공통 판정 — update-ref 가 성공을 알리지 않았지만 가지는 새 커밋. 감시 log 로 update-ref 뒤 git 의 차례와 timeout = 15 s 고정
    (S10-P2 — 가지 읽기도 Run.left() 아님) 을 함께 본다. 3 차 (D-a): update-ref 뒤 git 은 정확히 셋 (가지 읽기 `rev-parse --verify -q` · reset ·
    rev-parse HEAD) — 관측 diff --cached 0 · real_index_staged_after = 표지 (2 차의 기대는 넷 · 관측 포함이었다)."""
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    calls = spy_calls(log)
    k = next((i for i, x in enumerate(calls) if x.get("sub") == "update-ref"), None)
    post = calls[k + 1:] if k is not None else []
    shape = [(x.get("sub"), x.get("timeout")) for x in post]
    case(f"{tid} (S10-P2b · 3 차 D-a) {label} → 가지 값 = 새 커밋 → 게시됨 (new_commit 참 · publish_check) → 실제 index 맞춤 (reset · 'D ' 0) · HEAD "
         "확인 → 첫 원인 S10 (update-ref 가 성공을 알리지 않음 · 게시됨 · 검토) · ok 아님 · rc 1 · update-ref 뒤 git 은 정확히 셋 (가지 읽기 → reset → "
         "rev-parse HEAD · timeout 15 s 고정) · 관측 diff --cached 0 · real_index_staged_after = 길 B 표지",
         rc == 1 and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.n_commits(sb) == 1 and L.cached(sb) == ""
         and staged_deletions(sb) == [] and c.get("new_commit") is True and pc.get("published") is True and pc.get("branch_value") == new
         and str(pc.get("update_ref", "")).startswith(how) and ["reset", 0] in (c.get("steps") or []) and c.get("head_after") == new
         and stop.get("step") == "S10" and "update-ref" in reason and "게시" in reason and new in reason and after.get("ok") is False
         and shape == [("rev-parse", 15.0), ("reset", 15.0), ("rev-parse", 15.0)]
         and post[0].get("args", [])[:3] == ["rev-parse", "--verify", "-q"] and post[2].get("args") == ["rev-parse", "HEAD"]
         and c.get("real_index_staged_after") == PATH_B_MARK,
         f"rc={rc} stop={stop} commit={str(c)[:400]} cached={L.cached(sb)[:120]!r} post={shape} "
         f"real_index_staged_after={c.get('real_index_staged_after')!r}")


@ids("T77a")
def t_publish_rc_after_move():
    sb = sb_new("t77a")
    log = spy_setup(sb, git_body=("case \"$*\" in\n  *\" update-ref \"*)\n"
                                  "    /usr/bin/git \"$@\" || exit $?; echo 'error: simulated failure after the ref update' >&2; exit 1 ;;\nesac\n"))
    _published_after_fail("T77a", "update-ref 가 가지를 옮긴 뒤 rc 1", sb, "rc 1", log)


@ids("T77b")
def t_publish_timeout_after_move():
    sb = sb_new("t77b")
    log = spy_setup(sb, timeout_after="update-ref")
    _published_after_fail("T77b", "update-ref 가 가지를 옮긴 뒤 timeout (실행기는 TimeoutExpired)", sb, "timeout", log)


@ids("T77c")
def t_publish_unknown():
    """S10-P2b: update-ref 가 rc 1 이고 그 사이 남이 가지를 다른 커밋으로 옮김 → 가지 값이 기대 HEAD 도 새 커밋도 아님 → '알 수 없음' 으로 멈춤 · reset 0."""
    sb = sb_new("t77c")
    moved = sb["root"] / "t77c.moved"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n"
                             f"    {RC._move_head(sb['repo'], 'moved by another writer', moved)}; echo 'error: simulated' >&2; exit 1 ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    mv = L.read_text(moved).strip()
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T77c (S10-P2b) update-ref rc 1 · 그 사이 가지가 다른 커밋으로 → 가지 값이 기대 HEAD 도 새 커밋도 아님 → '알 수 없음' 으로 멈춤 (첫 원인 S10 · "
         "update-ref · 가지) · 실제 index 맞춤 (reset) 0 · new_commit 거짓 · publish_check.published null · rc 1",
         rc == 1 and bool(mv) and L.git(sb["repo"], "rev-parse", "HEAD") == mv and resets == [] and L.cached(sb) == ""
         and c.get("new_commit") is False and "published" in pc and pc.get("published") is None and pc.get("branch_value") == mv
         and stop.get("step") == "S10" and "알 수 없다" in reason and "update-ref" in reason and after.get("ok") is False,
         f"rc={rc} moved={mv[:12]} resets={resets[:2]} stop={stop} commit={str(c)[:300]}")


#: 3 차 T77d · T77e — 가짜 git 의 update-ref: 진짜 git 을 부르지 않고 rc 1 (가지 그대로 · 실패를 알림).
UR_FAIL_NO_MOVE = "    echo 'error: simulated update-ref failure' >&2; exit 1 ;;\n"


def _index_sha(sb) -> str:
    """샌드박스 저장소의 실제 index 바이트 sha256 ('실제 index 그대로' 판정 — 시험 쪽 git 읽기는 --no-optional-locks 라 index 를 쓰지 않는다)."""
    p = sb["repo"] / ".git" / "index"
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "<index 없음>"


@ids("T77d")
def t_publish_read_oserror():
    """3 차 (주 세션 결정 D-c): update-ref rc 1 (가지 그대로) 뒤 가지 읽기 (`rev-parse --verify`) 를 감시가 OSError 로 끊음 → 가지 값을 못 읽음 →
    '알 수 없음' 길 (첫 원인 '게시 여부를 알 수 없다' · publish_check.read 에 OSError · Run.published 남김 — T77e) · update-ref 뒤 git = 가지 읽기
    하나 (D-a) · reset 0 · 실제 index 바이트 그대로 · rc 1. 앞 판 (39c3ef9d): OSError 가 branch_value 밖으로 올라가 첫 원인 'OSError: …' ·
    publish_check 없음."""
    sb = sb_new("t77d")
    log = spy_setup(sb, git_body="case \"$*\" in\n  *\" update-ref \"*)\n" + UR_FAIL_NO_MOVE + "esac\n", oserror_args=["rev-parse", "--verify"])
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    idx1 = _index_sha(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    calls = spy_calls(log)
    k = next((i for i, x in enumerate(calls) if x.get("sub") == "update-ref"), None)
    post = calls[k + 1:] if k is not None else []
    shape = [(x.get("sub"), x.get("timeout")) for x in post]
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T77d (D-c · 3 차) update-ref rc 1 (가지 그대로) 뒤 가지 읽기가 OSError → '알 수 없음' 으로 멈춤 (첫 원인 S10 '게시 여부를 알 수 없다' · "
         "publish_check: update_ref rc 1 · branch_value null · read 에 OSError · published null) · update-ref 뒤 git = 가지 읽기 하나 (15 s) · reset 0 · "
         "실제 index 바이트 그대로 · 가지 그대로 · new_commit 거짓 · ok 아님 · rc 1",
         rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and L.n_commits(sb) == 0 and resets == [] and idx1 == idx0
         and L.cached(sb) == "" and staged_deletions(sb) == [] and c.get("new_commit") is False
         and "published" in pc and pc.get("published") is None and "branch_value" in pc and pc.get("branch_value") is None
         and "OSError" in str(pc.get("read")) and str(pc.get("update_ref", "")).startswith("rc 1")
         and stop.get("step") == "S10" and "게시 여부를 알 수 없다" in reason and "update-ref" in reason and after.get("ok") is False
         and shape == [("rev-parse", 15.0)] and post[0].get("args", [])[:3] == ["rev-parse", "--verify", "-q"],
         f"rc={rc} stop={stop} commit={str(c)[:400]} post={shape} resets={resets[:2]} index_same={idx1 == idx0}")


@ids("T77e")
def t_publish_read_oserror_rc3():
    """3 차 (D-c 의 까닭 그대로): T77d 의 OSError 에 더해 update-ref 때 E2 를 바꿔치기 → 첫 원인을 적을 STOP.json 쓰기 앞 정체 대조에서 IdentityLost →
    rc 3 · stderr (rc3_message) = '게시 여부를 알 수 없다' (새 커밋 sha · 가지) · 실제 index 는 맞추지 않음. 앞 판 (39c3ef9d): Run.published 가 None
    이라 '가지에 게시한 커밋 0 (게시 전)' 이라고 잘못 적는다."""
    import re
    sb = sb_new("t77e")
    E, Es = sb["E"], Path(str(sb["E"]) + ".swapped")
    spy_setup(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    mv '{E}' '{Es}' && mkdir '{E}'\n" + UR_FAIL_NO_MOVE + "esac\n"),
              oserror_args=["rev-parse", "--verify"])
    idx0 = _index_sha(sb)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    idx1 = _index_sha(sb)
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    m = re.search(r"새 커밋 ([0-9a-f]{40})", err)
    new = m.group(1) if m else ""
    kind = L.git(sb["repo"], "cat-file", "-t", new, check=False) if new else ""
    case("T77e (D-c · 3 차) 같은 OSError + update-ref 때 E2 바꿔치기 → STOP.json 쓰기 앞 정체 대조에서 rc 3 · stderr = '게시 여부를 알 수 없다' (새 커밋 "
         "sha = 만든 커밋 · 가지) · '게시 전' 아님 · '실제 index 는 맞추지 않았다' · 가지 그대로 · 실제 index 바이트 그대로 · 쓰기 0 (11_after_commit · "
         "STOP.json 없음 · 바꿔 넣은 E2 빔)",
         rc == 3 and "게시 여부를 알 수 없다" in err and "게시 전" not in err and "맞추지 않았다" in err and bool(new) and new != sb["head0"]
         and kind == "commit" and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and idx1 == idx0 and L.cached(sb) == ""
         and staged_deletions(sb) == [] and not (sb["R"] / "11_after_commit.json").exists() and ls(E) == [],
         f"rc={rc} new={new[:12]} kind={kind!r} index_same={idx1 == idx0} E={ls(E)} "
         f"after={(sb['R'] / '11_after_commit.json').exists()} err={err[-400:]!r}")


@ids("T78")
def t_identity_lost_after_publish():
    """S10-P3: 게시 (update-ref) 직후 E2 를 바꿔치기 → 게시 뒤 단계는 R · E2 에 쓰지 않으므로 정체와 무관하게 실제 index 를 맞춘다 · 그 뒤의 쓰기 (11_after_commit
    · STOP.json) 는 정체 대조에서 IdentityLost → rc 3 · stderr 에 게시한 sha · 맞춤 여부. 앞 판: reset 앞 정체 대조로 맞춤을 건너뛰어 'D ' 가 남고
    stderr 는 '커밋 없이'."""
    sb = sb_new("t78")
    E, Es = sb["E"], Path(str(sb["E"]) + ".swapped")
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n"
                             f"    /usr/bin/git \"$@\" || exit $?; mv '{E}' '{Es}' && mkdir '{E}'; exit 0 ;;\nesac\n"))
    harness(sb, "precheck")
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    head = L.git(sb["repo"], "rev-parse", "HEAD")
    case("T78 (S10-P3) 게시 직후 E2 바꿔치기 → 실제 index 맞춤은 함 ('D ' 0 · 실제 index = 새 HEAD) · 그 뒤 쓰기 0 (11_after_commit · STOP.json 없음 · 바꿔 "
         "넣은 E2 빔) · rc 3 · stderr 에 게시한 sha · '게시됐다' · 맞춤 끝 ('커밋 없이' 아님)",
         rc == 3 and head != sb["head0"] and L.n_commits(sb) == 1 and L.cached(sb) == "" and staged_deletions(sb) == []
         and not (sb["R"] / "11_after_commit.json").exists() and ls(E) == [] and head in err and "게시됐다" in err and "맞춤 끝" in err
         and "커밋 없이" not in err,
         f"rc={rc} head={head[:12]} cached={L.cached(sb)[:120]!r} E={ls(E)} after={(sb['R'] / '11_after_commit.json').exists()} err={err[-400:]!r}")


def _reset_fail(tid: str, label: str, sb) -> None:
    """T79a · T79b 의 공통 판정 — 게시 뒤 실제 index 맞춤 실패 → 손 맞춤 안내 (그대로 하면 깨끗)."""
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha") or "<없음>"
    hint = f"git reset -q HEAD -- {L.E_NEW}"
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    reason = stop.get("reason", "")
    d_before = staged_deletions(sb)
    L.git(sb["repo"], "reset", "-q", "HEAD", "--", L.E_NEW, check=False)          # 안내대로 손 맞춤 (샌드박스 저장소)
    d_after, cached_after = staged_deletions(sb), L.cached(sb)
    case(f"{tid} (S10-P4) {label} → 첫 원인 S10 · 첫 원인과 stderr 에 '커밋은 게시됐다' (sha) + 손 맞춤 `git reset -q HEAD -- <E2>` · 게시는 남음 (HEAD = 새 "
         "커밋 · new_commit 참) · 실제 index 에 E2 'D ' 가 남음 → 안내대로 하면 깨끗 · ok 아님 · rc 1",
         rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == new and c.get("new_commit") is True and stop.get("step") == "S10"
         and hint in reason and "게시됐다" in reason and new in reason and hint in err and "게시됐다" in err
         and bool(d_before) and d_after == [] and cached_after == "" and after.get("ok") is False,
         f"rc={rc} stop={stop} d_before={len(d_before)} d_after={d_after[:2]} err_tail={err[-300:]!r}")


@ids("T79a")
def t_reset_fail_hint():
    sb = sb_new("t79a")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" reset -q \"*) echo 'fatal: simulated reset failure' >&2; exit 1 ;;\nesac\n")
    _reset_fail("T79a", "게시 뒤 실제 index 맞춤 (reset) 실패 (rc 1)", sb)


@ids("T79b")
def t_reset_timeout_hint():
    sb = sb_new("t79b")
    spy_setup(sb, timeout_before="reset")
    _reset_fail("T79b", "게시 뒤 실제 index 맞춤 (reset) 이 끊김 (timeout · 부작용 0)", sb)


@ids("T80a")
def t_precheck_exception():
    """PC-1: precheck 의 대조 중 예외 → traceback (rc 1) 이 아니라 통제된 거부 (stdout = JSON · mode precheck · 이름 붙은 문제 · rc 2)."""
    sb = sb_new("t80a")
    missing = str(sb["root"] / "no_such_source.py")
    L.edit_plan(sb, lambda p: p["source_sha"].update({missing: "0" * 64}))
    rc = harness(sb, "precheck")
    pre = sb["cfg"]["outer"] / "precheck"
    raw, err = L.read_text(pre / "stdout.log"), L.read_text(pre / "stderr.log")
    try:
        out = json.loads(raw)
    except json.JSONDecodeError:
        out = None
    probs = " ".join(map(str, (out.get("problems") or []) if isinstance(out, dict) else []))
    case("T80a (PC-1) precheck 의 대조 중 예외 (source_sha 의 파일 없음) → 통제된 거부: stdout = JSON 하나 (mode precheck · 이름 붙은 문제 — 예외 이름 · "
         "경로) · rc 2 · stderr 에 Traceback 0 · R · E2 없음",
         rc == 2 and isinstance(out, dict) and out.get("mode") == "precheck" and "FileNotFoundError" in probs and missing in probs
         and "Traceback" not in err and not sb["R"].exists() and not sb["E"].exists(),
         f"rc={rc} stdout={raw[:200]!r} stderr_tail={err[-200:]!r}")


@ids("T80b")
def t_run_exception_named():
    """PC-1 (run): S0 의 같은 대조 중 예외 → 전처럼 E2 소유 전 rc 2 (쓰기 · 커밋 0) — stderr 의 rc 2 줄이 원인 (예외 이름 · 경로) 을 적는다."""
    sb = sb_new("t80b")
    missing = str(sb["root"] / "no_such_source.py")
    harness(sb, "precheck")
    L.edit_plan(sb, lambda p: p["source_sha"].update({missing: "0" * 64}))     # precheck 뒤에만 — run 의 S0 대조가 예외
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    line = [ln for ln in err.splitlines() if "소유하지 못했다" in ln]
    case("T80b (PC-1 · run) S0 대조 중 같은 예외 → E2 소유 전 rc 2 (STOP.json · S10 · 커밋 0 · R · E2 없음) · stderr 의 rc 2 줄에 원인 (예외 이름 · 경로)",
         rc == 2 and len(line) == 1 and "원인" in line[0] and "FileNotFoundError" in line[0] and missing in line[0]
         and not sb["R"].exists() and not sb["E"].exists() and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"],
         f"rc={rc} line={line} stderr_tail={err[-300:]!r}")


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
                 "bms-balancing/docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md": "4c87812c1e69af6b9e6a27c0db954ac4f451793f0b658854fa3485bd5fbff5f8",
                 # 2026-12-16 (§189 · 바뀐 기대) — 재구축 요청서 v1 · v2 (승인 대상이 v3 로 바뀌며 앞 판을 보호 파일로)
                 "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md": "eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7",
                 "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md": "5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640"}
    options = {"profile_rel": Pf, "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
               "file": "COBYQA_OPTIONS.json", "sha256": "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14",
               "option": "initial_tr_radius", "planned": "1.0",
               "impl_files": ["scipy/_lib/cobyqa/framework.py", "scipy/_lib/cobyqa/main.py", "scipy/_lib/cobyqa/problem.py", "scipy/_lib/cobyqa/settings.py"]}
    want = {"sp": sp0, "R": R, "PR": PR, "outer": sp0 + "/c4env18r_outer", "E_rel": E, "NS_rel": NS, "NE_rel": NE, "py": "/usr/bin/python3.11",
            "ledger_rel": "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md",
            "request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md",     # 2026-12-16 (§189) — v3
            "runner_rel": L.NEW_RUN, "harness_rel": L.NEW_HAR, "base_runner_rel": L.V3_RUN,
            "tools": {"checker_sha256": K, "profile_sha256": Pf, "gate_sha256": G, "env_profile_sha256": ENVP},
            "total_s": 1800.0, "disk_limit": 2_000_000_000, "free_min": 4_000_000_000, "precheck_s": 60.0, "s10_allot": 90.0,
            "s0": {"allot": 60.0, "bundled": P + [K, "bundled", "--bundled", "/usr/lib/python3.11/ensurepip/_bundled", "--out", E + "/00_bundled_check.json"]},
            "disk_after": ["S2", "S3", "S5", "S6", "S8", "S9"], "check_ok_step": "08_check", "records_step": "09a_records", "seal_step": "09b_seal",
            "gate_step": "09d_env_gate", "options_guard_before": ["07_emit", "08_check"], "record_dirs": ["09_records", "09_test_tool_records"],
            "options": options, "gate_checks": list(L.GATE_NAMES), "environ": None,
            "install_areas": {"science": L.SCI_AREA, "test_tools": L.TT_AREA}}                    # 2026-12-16 (CE-B4 · S9e)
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
    miss = {"bms-balancing/scripts", ENVP, "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261215",
            "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216"} - set(p["guarded"])          # 2026-12-16 (§189) — 이 세대 근거
    if miss:
        bad["guarded"] = sorted(miss)
    for k in ("interpreter", "deb", "dpkg_verify", "source_sha", "dpkg_query", "dpkg_v"):
        if p[k] != v3p[k]:
            bad.setdefault("same_as_v3", []).append(k)
    if (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND) != ("```c4env-rebuild-approval", "C4ENV_REBUILD_EXECUTION") \
            or set(rmod.BLOCK_SHA_KEYS) != {"runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256"}:
        bad["approval"] = (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND, rmod.BLOCK_SHA_KEYS)
    if hashlib.sha256(rmod.TRAILER.encode("utf-8")).hexdigest() != "2fefdda03d84636c22a08763b5aa7e3dbb64825f4e515f8cc43bb98ad75adebf":
        bad["trailer"] = "TRAILER 가 v2 (f66aa5dd) 의 것과 다르다 (§189 — 바꾸지 않는다)"                 # 2026-12-16 — 값은 sha 로만
    case("T27 운영 계획 고정 — 경로 (SP₀ · R · PR · c4env18r_outer · E2 · NS · NE) · 요청서 (v3 · §189) · 단계 argv 전부 · 배정 합 1,800 · 네트워크 S2 · S3 만 · "
         "보호 tree · 파일 (v3 목록 + §3-5 의 3 + 재구축 요청서 v1 · v2) · guarded (두 세대 근거) · 옵션 장치 (§4-4) · 게이트 대상 8 · 설치 영역 둘 (S9e) · "
         "새 울타리 · kind · 블록 칸 · TRAILER (sha) · interpreter 등 v3 값 그대로",
         not bad, json.dumps(bad, ensure_ascii=False, default=str)[:600])


@ids("T27b")
def t_prod_pins_harness():
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins")
    c = hm.production()
    want = {"py": "/usr/bin/python3.11", "sp": L.SP0, "runner_rel": L.NEW_RUN, "outer": L.SP0 + "/c4env18r_outer",
            "limits": {"precheck": 90.0, "run": 1860.0}, "grace": 10.0}
    got = {k: (str(v) if hasattr(v, "parts") else v) for k, v in c.items() if k != "repo"}
    case("T27b 하네스 운영 고정 — SP₀ · 출력 c4env18r_outer · 실행기 경로 · 상한 90 / 1,860 s · 유예 10 s", got == want, str(got)[:400])


@ids("T27c")
def t_prod_post_publish():
    """S10-P2 (본 세션 검토 · 2026-12-16) 고정 관계: 게시 뒤 git 의 정해진 timeout 이 하네스 여유 (run 상한 − total_s) 안에 든다. 3 차 (주 세션
    결정 D-a): 게시 뒤 git 은 어느 길에서도 셋 이하 (A = reset · rev-parse HEAD · 관측 / B = 가지 읽기 · reset · rev-parse HEAD — 관측 생략 (T77a · T77b) /
    알 수 없음 · 게시 0 = 가지 읽기 하나 (T77d) / reset 실패 = 거기서 멈춤) → 주 판정 여유 ≥ 3 × timeout + 10 (2 차에 요청된 꼴 2 × timeout + 10 도 그대로)."""
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_pins_post")
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins_post")
    p, h = rmod.production_plan(), hm.production()
    t = p.get("post_publish_timeout_s")
    margin = h["limits"]["run"] - p["total_s"]
    ok = type(t) is float and t == 15.0 and margin == 60.0 and margin >= 3 * t + 10 and margin >= 2 * t + 10
    case("T27c (S10-P2 · 3 차 D-a) 운영 고정 — post_publish_timeout_s = 15.0 · 하네스 run 상한 − total_s = 1,860 − 1,800 = 60 s ≥ 3 × 15 + 10 = 55 "
         "(게시 뒤 git 은 어느 길에서도 셋 이하) · ≥ 2 × 15 + 10 (2 차에 요청된 꼴)", ok, f"post_publish_timeout_s={t!r} margin={margin}")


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
         rc == 2 and L.snapshot(sb["root"]) == before and ls(sb["sp"]) == [] and "이미 있다" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r} sp={ls(sb['sp'])}")


@ids("T42")
def t_sp_symlink():
    sb = sb_new("t42", sp_mode="symlink")
    before = L.snapshot(sb["root"])
    rc = harness(sb, "precheck")
    case("T42 SP₀ 가 링크 (다른 폴더로) → 하네스 precheck rc 2 · 쓰기 0 (링크 안 기각 · §3-2)",
         rc == 2 and L.snapshot(sb["root"]) == before and ls(sb["root"] / "elsewhere") == [] and "이미 있다" in sb.get("harness_stderr", ""),
         f"rc={rc} stderr={sb.get('harness_stderr', '')[:200]!r}")


@ids("T44")
def t_sp_extra_entry():
    sb = sb_new("t44")
    rc_p = harness(sb, "precheck")
    (sb["sp"] / "c4e1").mkdir()                    # precheck 뒤 SP₀ 아래에 다른 것이 생김 (§6 — 재구축은 c4e1 · c4a 를 만들지 않는다)
    rc = harness(sb, "run")
    out = L.read_text(sb["cfg"]["outer"] / "run" / "stdout.log")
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
         and "봉인 아님" in L.read_text(d / "README.txt") and tab.get("copied") == ["REIL_C6.lock.txt"]
         and copy.is_file() and (sb["PR"] / "REIL_C6.lock.txt").is_file()
         and copy.read_bytes() == (sb["PR"] / "REIL_C6.lock.txt").read_bytes() != (sb["NS"] / "REIL_C6.lock.txt").read_bytes()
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
         and g(tab, "compare", "n_same") == 11, f"rc={rc} stop={stop} tab={str(tab)[:200]}")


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
    """repro_v3_findings.py 의 사례를 새 대상으로 (같은 판정 · R-N2d 만 2026-12-16 바뀐 기대 · RED 는 앞 세대의 red_repro_v3*.*)."""
    def wrapped():
        fn(CTX)
    wrapped.__name__ = fn.__name__
    wrapped.ids = ({"r_n1": "R-N1", "r_n2a": "R-N2a", "r_n2b": "R-N2b", "r_n2c": "R-N2c", "r_n2d": "R-N2d", "r_n3a": "R-N3a", "r_n3b": "R-N3b",
                    "r_w1": "R-W1"}[fn.__name__],)
    return wrapped


def repro_ce(fn):
    """repro_ce_findings.py 의 사례 (CE 재현 · RED = red_repro_v2*.* · GREEN = green_repro_new.*) 를 새 대상으로 — 같은 함수 · 같은 판정."""
    def wrapped():
        fn(CTX)
    wrapped.__name__ = fn.__name__
    wrapped.ids = fn.ids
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
    # V3-N1–N3 재현 시험 (새 대상 · RED = 앞 세대 red_repro_v3*.*)
    *[repro(f) for f in RP.TESTS],
    # 2026-12-16 — CE 재현 시험 49 (repro_ce_findings.py · 새 대상) · 새 사례
    *[repro_ce(f) for f in RC.TESTS],
    t_hooks_not_run, t_signing_parity, t_precheck_swap_after_lstat, *T73, t_s10_cached_fail,
    t_publish_reserve, t_post_publish_sync,           # 자체 검토 (2026-12-16) — 게시 뒤 index 맞춤
    # 본 세션 검토 (2026-12-16 · v3 판 2 차) — S10-P2 · P2b · P3 · P4 · PC-1
    t_prod_post_publish, t_post_publish_timeout, t_publish_rc_after_move, t_publish_timeout_after_move, t_publish_unknown,
    t_identity_lost_after_publish, t_reset_fail_hint, t_reset_timeout_hint, t_precheck_exception, t_run_exception_named,
    # 3 차 (주 세션 결정 D-c · 2026-12-16) — 가지 읽기 OSError
    t_publish_read_oserror, t_publish_read_oserror_rc3,
]


def all_ids() -> list:
    out = []
    for fn in TESTS:
        out += list(getattr(fn, "ids", ()))
    return out


def main() -> int:
    global SALT
    ap = argparse.ArgumentParser(description="재구축 실행기 · 하네스 샌드박스 자체 시험")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--repo", type=Path, help="저장소 뿌리 (읽기만 — 임시 거울을 만든다 · 고정값 대조)")
    src.add_argument("--code-root", type=Path, help="이미 만든 코드 거울 (변이 증명)")
    ap.add_argument("--salt", default="", help="표지 프로세스 이름에 붙이는 세 자리 (변이 증명)")
    ap.add_argument("--status-out", type=Path, help="사례 ID 별 판정 (PASS · FAIL · UNREACHED) JSON 을 쓸 곳 (변이 증명)")
    ap.add_argument("--only", default="", help="쉼표로 고른 사례 ID (개발용 — 기록 실행은 전부)")
    a = ap.parse_args()
    if a.salt and not (len(a.salt) == 3 and a.salt.isdigit()):
        print("--salt 는 세 자리 숫자", file=sys.stderr)
        return 2
    ids_all = all_ids()
    dup = sorted({i for i in ids_all if ids_all.count(i) > 1})
    if dup:
        print(f"사례 ID 가 겹친다: {dup}", file=sys.stderr)
        return 2
    only = set(x for x in a.only.split(",") if x)
    if only - set(ids_all):
        print(f"--only 에 없는 ID: {sorted(only - set(ids_all))}", file=sys.stderr)
        return 2
    SALT = a.salt
    L.assert_sp0_absent("시작")
    t_begin = time.monotonic()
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
        for name in ("selftest_runner", "sandbox_lib", "repro_v3_findings", "repro_ce_findings"):
            print(f"{name}.py sha256 {L.sha(HERE / (name + '.py'))}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode} · salt {SALT or '-'}"
              f" · 사례 ID {len(ids_all)}" + (f" · --only {len(only)}" if only else ""))
        (tmp / "sb").mkdir()
        CTX.update({"T": "new", "ROOT": tmp / "sb", "code": code, "H": L.load(code / L.NEW_HAR, "harness_under_test"), "case": case, "salt": SALT})
        for fn in TESTS:
            want = list(getattr(fn, "ids", ()))
            if only and not set(want) & only:
                continue
            before = set(STATUS)
            err = None
            try:
                fn()
            except Exception as exc:          # noqa: BLE001 — 판정 전 예외는 그 ID 들의 UNREACHED 사유로 남긴다
                err = f"{type(exc).__name__}: {str(exc)[:300]}"
            for i in want:
                if i not in STATUS:
                    STATUS[i] = "UNREACHED"
                    print(f"UNREACHED {i} ({fn.__name__}) — {err or '판정에 이르지 못함 (예외 없음)'}", flush=True)
            stray = sorted(set(STATUS) - before - set(want))
            if stray:
                ERRORS.append(f"{fn.__name__}: 선언 밖 ID 판정 {stray}")
                print(f"ERROR {fn.__name__} — 선언 밖 ID 판정 {stray}", flush=True)
            if err and all(STATUS.get(i) in ("PASS", "FAIL") for i in want):
                ERRORS.append(f"{fn.__name__}: 판정 뒤 예외 {err}")
                print(f"ERROR {fn.__name__} — 판정을 다 한 뒤 예외 {err}", flush=True)
            L.assert_sp0_absent(fn.__name__)
        chosen = [i for i in ids_all if not only or i in only]
        n = {k: sum(STATUS.get(i) == k for i in chosen) for k in ("PASS", "FAIL", "UNREACHED")}
        missing = [i for i in chosen if i not in STATUS]
        if a.status_out:
            a.status_out.write_text(json.dumps({"ids": {i: STATUS.get(i, "MISSING") for i in chosen}, "errors": ERRORS, "counts": n,
                                                "elapsed_s": round(time.monotonic() - t_begin, 1)}, ensure_ascii=False, indent=1) + "\n",
                                    encoding="utf-8")
        print(f"{n['PASS']} / {len(chosen)} PASS · FAIL {n['FAIL']} · UNREACHED {n['UNREACHED']} · 예외 {len(ERRORS)}"
              f" · {round(time.monotonic() - t_begin, 1)} s")
        return 0 if n["PASS"] == len(chosen) and not ERRORS and not missing else 1


if __name__ == "__main__":
    sys.exit(main())
