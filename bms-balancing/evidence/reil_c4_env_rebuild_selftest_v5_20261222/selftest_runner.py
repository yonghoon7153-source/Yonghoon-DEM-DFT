"""재구축 실행기 · 하네스 샌드박스 자체 시험 (v5 판 2026-12-22 · 원장 §197 · §198 — CG 정정 세대 · 앞 판 v4 2026-12-21 · §193 · §194 CF · 2026-12-16 ·
§188 · §189 CE) — 진짜 단계 (venv · pip · 내려받기 · 설치 · emit · check · 게이트) 는 0.

v5 판 (2026-12-22 · README '바뀐 기대' · '새 사례'): v4 판의 228 사례를 **모두** 옮기고 (약하게 한 판정 0), CG 재현 시험 (repro_v5_findings.py · 새 대상 ·
RED = red_repro_v4.*) 과 v5 새 사례 (T119–T127) 를 더했다.
- 바뀐 기대: T27 (요청서 v5 · v5 근거 폴더 · 요청서 v4 를 보호 파일로) · T27d (재지정 일곱 이름의 목록 → 허용 목록 · 고정 인자 · env) · T29b (하네스가 종료
  시각을 넘기는 글자 꼴) · T103a (칸 이름 git_env_refused) · T103b (GIT_PAGER 는 이제 거부 — AA2 허용 목록 · 허용된 이름만 통과). 감시 (spy_pre) 와
  T91 은 하위 명령의 자리를 글자 수가 아니라 고정 인자를 건너뛰어 찾는다 (v5 의 고정 인자가 늘어서 · 보는 것은 그대로).
- 강해진 판정: 게시됨 · 미상인데 정상이 아닌 끝 (T77a–e · T78 · T79a · b · T84 · T85 · T104 · T105 · T107 · T109–T114) 은 모두 'push 하지 않는다' 가 있어야
  한다 · T81b · T84 · T85 · T107 · T114 는 맞춤 명령 (real_index_reset) 과 관측한 E2 차이 수 (real_index_e2_left) 도 본다 (CG-IF1).
- 시험 프로세스의 GIT_* 가운데 허용 목록 밖의 이름은 시작할 때 뺀다 (이름만 적음) — 부른 셸에 따라 판정이 달라지지 않게.
- 나눠 돌리기: `--shard k/n` (시험 함수 단위) · run_parallel.py 가 n 조각을 함께 돌리고 ID 를 합쳐 '전체 = 조각들의 합 · 겹침 0' 을 확인한다 (판정 식은 그대로).

v4 판 (2026-12-21 · README '바뀐 기대' · '새 사례'): v3 판의 150 사례를 **모두** 옮기고 (약하게 한 판정 0), CF 재현 시험 25 (repro_v4_findings.py · 새
대상 · RED = red_repro_v3.*) 와 v4 새 사례 (T27d · T29b · T79c · T81a–T97d · T101 · T103) 를 더했다.
- 바뀐 기대 (까닭은 README §7): T9b · T75b · T76a · T76b · T77a · T77b · T77c · T77d · T77e · T27 · T27c · R-B5c (repro_ce_findings.py 쪽). 모두 CF-B1 ·
  CF-IF2 · CF-IF3 의 설계 (게시 뒤 읽기는 어느 결과든 한 번 · 관측은 모든 길 · 미상 = new_commit null · update-ref timeout 고정 10 s) 를 따른 것이다.
- 감시 (spy_pre) 에 셋을 더했다: jump_s (정해진 만큼 시계를 앞으로 — update-ref 의 timeout 이 이제 고정 10 s 라 'timeout + 1' 로는 남은 몫을 다 쓰지
  못한다) · oserror_after (그 하위 명령을 본 뒤에만 OSError — 게시 직전 읽기와 게시 뒤 읽기가 같은 꼴이라) · snap_at (그 git 을 부르는 순간의
  Run.published · commit 상태를 적는다 — 미상을 update-ref 앞에 두는지).
- v4 판 2 차 (2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 — 검토 발견 아님 · 요청 전 · README §4-2): 새 사례 T107 (MS-1 이름 바꿈 뒤에 숨은 E2 삭제) ·
  T108 · T109 · T110 (MS-2 작업트리 · 다른 git 저장소) · T111 · T112 (MS-3 기록 쓰기 예외 뒤 게시 상태 줄) · T113 · T114 (시험 빈틈 — HEAD = 새 커밋인데
  HEAD 의 가지만 다름 · 관측 timeout · 앞 판에서도 PASS 인 대조). 바뀐 기대: T94 (읽기 꼴 일곱 줄 · 작업트리 · 공유 옵션) · T76a · T77a · T77b · T77d ·
  T77e (읽기 · 관측의 argv 꼴) · T81b (pre_publish_check · publish_check 에 worktree) · T84 (가짜 git 의 관측 꼴에 `--no-renames` 도). 감시에 args_exc
  (oserror_args 에 맞는 git 을 OSError 대신 TimeoutExpired 로) 를 더했다. RED = 보존 커밋 d738c91b 의 바이트 (make_prefix_mirror.py ms_prev · red_ms_prev.*).
- v4 판 3 차 (2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · 요청 전 · README §4-3): 새 사례 T115 (작업트리를 같은 커밋의 다른 가지 sideB 로 → 하네스
  precheck rc 2 · run 도 rc 2 · 게시 0) · T116 (계획의 approved_target 작업트리 ≠ 실제 저장소 → precheck rc 2) · T117 (못 읽은 가지 — 떨어진 HEAD — 도
  다름 · 하위 작업이 더함) · T118 (시험 빈틈 · 코드 고침 없음 · 하위 작업이 더함 — MS-4 가 R4-B1d 를 가려 'S0 의 identity 대조가 가지를 본다' 를 따로
  보는 사례가 없어짐 (변이 F02) → precheck 기록의 identity.branch 만 다름 · 기록 앞뒤 맞음 → run S0 rc 2 · 문제 하나). 바뀐 기대: T27 (운영 계획의
  approved_target 두 값 고정). 시험 도구: 단위 사례 (T27 · T27b · T27c · T29 · T91 · T92 · T93 · T94 · T95 · T96) 가 시험 대상 함수의 예외를 이름 붙은 FAIL (예외 형 · 글)
  로 적는다 — 변이가 그 함수를 판정 전에 던지게 만들어도 UNREACHED 가 아니라 FAIL (PASS 조건은 그대로). RED = 보존 커밋 c8ad40c9 의 바이트
  (make_prefix_mirror.py ms4_prev · red_ms4_prev.*).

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
RP4 = _load("repro_v4_findings")          # v4 · CF 재현 시험 25 (RED = red_repro_v3.* · GREEN = green_repro_new.*)
RP5 = _load("repro_v5_findings")          # v5 · CG 재현 시험 33 (RED = red_repro_v4.* · GREEN = green_repro_new.*)

#: v5 (CG-IF1) — 게시됨 · 미상인데 정상이 아닌 모든 끝의 문장에 있어야 하는 말 (실행기 상수를 빌려 오지 않는다)
HOLD = "push 하지 않는다"
#: v5 (CG-B1 · B2) — 실행기의 모든 git 이 받는 고정 인자 · env (글자로 고정 — 실행기 상수를 빌려 오지 않는다)
FLAGS_V5 = ["--no-optional-locks", "--no-replace-objects", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
            "-c", "core.attributesFile=/dev/null", "-c", "core.excludesFile=/dev/null", "-c", "core.checkStat=minimal", "-c", "core.trustctime=false",
            "-c", "core.ignoreCase=false", "-c", "core.fileMode=true", "-c", "core.symlinks=true", "-c", "log.showSignature=false"]
ENV_V5 = {"GIT_NO_LAZY_FETCH": "1", "GIT_ATTR_NOSYSTEM": "1", "GIT_TRACE2": "0", "GIT_TRACE2_PERF": "0", "GIT_TRACE2_EVENT": "0"}
CLOSED_V5 = {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
KNOWN_V5 = ("GIT_ASKPASS", "GIT_CONFIG_COUNT", "GIT_EDITOR", "GIT_SSL_CAINFO", "GIT_TERMINAL_PROMPT")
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


def _try(fn, *a, **k):
    """v4 판 3 차 시험 도구 — 단위 사례가 시험 대상 함수 (실행기 · 하네스를 이 프로세스에서 부른 것) 를 부를 때: (값, None) · 예외면 (None, '형: 글').
    판정 전 예외를 그 사례의 이름 붙은 FAIL 로 적게 한다 (변이 증명의 UNREACHED 0 — 판정을 돌린 FAIL). SystemExit · 실행기의 IdentityLost (BaseException)
    도 받는다 (KeyboardInterrupt 만 그대로). PASS 조건은 바꾸지 않는다 — 예외가 난 자리는 PASS 가 될 수 없다 (앞 판에서는 UNREACHED)."""
    try:
        return fn(*a, **k), None
    except KeyboardInterrupt:
        raise
    except BaseException as exc:          # noqa: BLE001 — 형 · 글을 판정 설명에 적는다
        return None, f"{type(exc).__name__}: {str(exc)[:200]}"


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
    # v4 바뀐 기대 (CF-B1 · IF3): update-ref 뒤에는 결과가 무엇이든 게시 뒤 읽기 한 번 → 마지막 두 단계 = update-ref 128 · 읽기 0 · 가지 = 기대 HEAD 라
    # 게시 0 (publish_state · publish_check.published 거짓).
    hold = ("import subprocess; b = subprocess.run(['git', 'symbolic-ref', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip(); "
            "open('.git/' + b + '.lock', 'x').write('held by another writer\\n')")
    sb = sb_new("t9b", over={"06_install_test": [hold]})
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    case("T9b 커밋 실패 (가지 ref 잠금 · update-ref rc 128) → 11_after_commit 에 실패 rc · 새 커밋 없음 (HEAD 그대로) · ok 아님 · 실행기 rc 1 · "
         "STOP.json 첫 원인 S10 (Codex V2-C2 · 2026-12-16 바뀐 꼴)",
         rc == 1 and c.get("attempted") is True and c.get("rc") == 128 and (c.get("steps") or [])[-2:] == [["update-ref", 128], ["rev-parse (게시 뒤)", 0]]
         and c.get("publish_state") == "게시 0" and g(c, "publish_check", "published") is False and g(c, "publish_check", "branch_value") == sb["head0"]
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


@ids("T11c", "T97a")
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
    note = str(outer.get("manual_check") or "")
    case("T97a (v4 · CF-IF2) 같은 실행 (run · rc 126) → 바깥 반환 manual_check (게시 상태 · 가지 · 기본 index · E2 · 자동 정리 없음) · stderr '손으로 확인'",
         rc == 126 and all(w in note for w in ("게시 상태", "가지", "기본 index", "E2", "자동 정리")) and "손으로 확인" in sb.get("harness_stderr", ""),
         f"rc={rc} note={note[:200]!r} stderr={sb.get('harness_stderr', '')[-200:]!r}")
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
    있는데 실제 index 에는 없어 'E2 삭제' 가 스테이지된 채 남는다 (다음 `git commit` 이 E2 를 지운다). update-ref 안에서 늦춰 reset 앞 남은 몫을 5 s
    아래로 만든다.
    v4 바뀐 기대: update-ref 의 timeout 이 고정 10 s (CF-IF2) 라 9 s 지연은 여유 1 s — 8 s 지연 · S10 배정 12.5 s 로 같은 목적 (reset 앞 남은 몫 < 5 s ·
    update-ref 앞 ≥ 10 s) · 게시 뒤 git = 읽기 (HEAD 확인 포함) · reset · 관측 (CF-B1 — 차례 바뀜) · 그 앞 = 게시 직전 읽기."""
    sb = sb_new("t75b", s10_allot=12.5)
    once = sb["root"] / "t75b.once"
    body = (f"case \"$*\" in\n  *\" update-ref \"*)\n"
            f"    if [ ! -e '{once}' ]; then : > '{once}'; sleep 8; fi ;;\nesac\n")
    L.fake_bin(sb, git_body=body)                  # precheck 앞 (T75a 와 같은 까닭)
    rc, after, stop = run_full(sb)
    steps = g(after, "commit", "steps") or []
    new = g(after, "commit", "new_sha")
    e2_status = L.git(sb["repo"], "status", "--porcelain=v1", "--untracked-files=all", "--", L.E_NEW)
    case("T75b (v3 판 · CE-B5 · 자체 검토 · v4 바뀐 기대) 게시 (update-ref 8 s 지연) 뒤 남은 몫 < 5 s → 게시 뒤 읽기 (HEAD 확인) · 실제 index 맞춤 (reset) · 관측은 그래도 함 → "
         "실제 index = 새 HEAD (스테이지된 E2 삭제 0) · E2 추적 · 깨끗 · run rc 0 · ok",
         once.exists() and rc == 0 and after.get("ok") is True
         and steps[-5:] == [["rev-parse (게시 직전)", 0], ["update-ref", 0], ["rev-parse (게시 뒤)", 0], ["reset", 0], ["diff --cached (관측)", 0]]
         and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.n_commits(sb) == 1 and L.cached(sb) == ""
         and e2_status == "" and (g(after, "s10", "elapsed_s") or 0) >= 8.0,
         f"rc={rc} delayed={once.exists()} stop={stop} steps={steps[-4:]} cached={L.cached(sb)[:120]!r} e2_status={e2_status[:120]!r} "
         f"s10={after.get('s10')}")


# ── 본 세션 검토 (2026-12-16 · v3 판 2 차) — S10-P2 · P2b · P3 · P4 · PC-1 ─────────────────────────────────────────
# RED = 고치기 전 판 (보존 커밋 aefc9cc2 의 실행기 3c6c583d… · 하네스 55e48f5c… — make_prefix_mirror.py s10p2) · PC-1 은 v2 에서도 (make_prefix_mirror.py v2).

def spy_pre(log: Path, *, jump_after=None, timeout_after=None, timeout_before=None, oserror_args=None, jump_s=None, oserror_after=None,
            snap_at=None, args_exc="oserror") -> str:
    """실행기 프로세스 (래퍼 안) 의 subprocess.run 을 감싼다 — 시험 프로세스 · 하네스는 그대로. git 호출마다 하위 명령 · 인자 · 받은 timeout 을 log 에
    JSON 한 줄로 적고, 고른 하위 명령에서만:
    - jump_after: 그 호출이 끝난 뒤 실행기의 시계 (time.monotonic) 를 (그 호출이 받은 timeout + 1) s 앞으로 — 그 git 이 timeout 직전까지 걸린 것과 같은
      남은 몫 (전체 · 단계 배정 끝 → Run.left() = 최소 1 s). 진짜 시간은 흐르지 않는다 (subprocess 의 timeout 은 진짜 시계).
    - timeout_after: 진짜 명령을 돌린 뒤 TimeoutExpired (부작용은 일어났는데 실행기는 timeout 을 받음 — 예: 가지를 옮긴 update-ref).
    - timeout_before: 돌리지 않고 TimeoutExpired (끊긴 git — 부작용 0).
    - oserror_args (3 차 · D-c): 인자 앞부분이 이 목록과 같은 git 은 돌리지 않고 OSError (EIO · 부르지 못한 git — 부작용 0 · 예: 가지 읽기
      ["rev-parse", "--verify"]).
    - (v4) jump_s: jump_after 의 앞으로 가는 몫을 (timeout + 1) 대신 이 수로 (update-ref 의 timeout 이 고정 10 s 라서).
    - (v4) oserror_after: 이 하위 명령을 한 번 본 뒤에만 oserror_args 를 적용 (게시 직전 읽기와 게시 뒤 읽기가 같은 꼴이라).
    - (v4) snap_at: 이 하위 명령을 부르는 순간 (돌리기 전) 실행기의 Run.published 와 commit 기록의 (publish_state · new_commit · new_sha) 를 log 에 한 줄.
    - (v4 판 2 차) args_exc: oserror_args 에 맞는 git 에서 던질 것 — "oserror" (앞 그대로 · OSError EIO) 또는 "timeout" (돌리지 않고 TimeoutExpired ·
      부작용 0 · 예: 관측 diff --cached 의 끊김 — T114)."""
    if args_exc not in ("oserror", "timeout"):
        raise ValueError(f"spy_pre: 모르는 args_exc {args_exc!r}")
    cfg = {"log": str(log), "jump_after": jump_after, "timeout_after": timeout_after, "timeout_before": timeout_before,
           "oserror_args": list(oserror_args) if oserror_args else None, "jump_s": jump_s, "oserror_after": oserror_after, "snap_at": snap_at,
           "args_exc": args_exc}
    return ("import json as _sj, subprocess as _ssp, time as _st\n"
            f"_SPY = {cfg!r}\n"
            "_spy_run, _spy_mono, _spy_off, _spy_seen = _ssp.run, _st.monotonic, [0.0], set()\n"
            "_st.monotonic = lambda: _spy_mono() + _spy_off[0]\n"
            "def _spy(args, *a, **k):\n"
            "    argv = [str(x) for x in args] if isinstance(args, (list, tuple)) else [str(args)]\n"
            "    n = 3                                         # git -C <저장소> 뒤의 고정 인자 (--no-… · -c x=y) 를 건너뛴다 (v5)\n"
            "    while argv[0] == 'git' and n < len(argv) and (argv[n] == '-c' or argv[n].startswith('--')):\n"
            "        n += 2 if argv[n] == '-c' else 1\n"
            "    sub = argv[n] if argv[0] == 'git' and n < len(argv) else None\n"
            "    if sub is not None:\n"
            "        with open(_SPY['log'], 'a', encoding='utf-8') as f:\n"
            "            f.write(_sj.dumps({'sub': sub, 'args': argv[n:], 'timeout': k.get('timeout')}) + '\\n')\n"
            "    if sub is not None and sub == _SPY['snap_at']:\n"
            "        import gc as _gc\n"
            "        _runs = [o for o in _gc.get_objects() if type(o).__name__ == 'Run' and hasattr(o, 'published')]\n"
            "        _cs = [o for o in _gc.get_objects() if isinstance(o, dict) and 'publish_state' in o and 'update_ref_timeout_s' in o]\n"
            "        with open(_SPY['log'], 'a', encoding='utf-8') as f:\n"
            "            f.write(_sj.dumps({'snap': sub, 'published': [r.published for r in _runs],\n"
            "                               'commit': [[c.get('publish_state'), c.get('new_commit'), c.get('new_sha')] for c in _cs]}, default=str) + '\\n')\n"
            "    if sub is not None and sub == _SPY['timeout_before']:\n"
            "        raise _ssp.TimeoutExpired(argv, k.get('timeout'))\n"
            "    if (sub is not None and _SPY['oserror_args'] and argv[n:n + len(_SPY['oserror_args'])] == _SPY['oserror_args']\n"
            "            and (not _SPY['oserror_after'] or _SPY['oserror_after'] in _spy_seen)):\n"
            "        if _SPY['args_exc'] == 'timeout':\n"
            "            raise _ssp.TimeoutExpired(argv, k.get('timeout'))\n"
            "        raise OSError(5, 'simulated I/O error (spy)')\n"
            "    if sub is not None:\n"
            "        _spy_seen.add(sub)\n"
            "    r = _spy_run(args, *a, **k)\n"
            "    if sub is not None and sub == _SPY['timeout_after']:\n"
            "        raise _ssp.TimeoutExpired(argv, k.get('timeout'))\n"
            "    if sub is not None and sub == _SPY['jump_after'] and k.get('timeout') is not None:\n"
            "        _spy_off[0] += float(_SPY['jump_s']) if _SPY['jump_s'] is not None else float(k['timeout']) + 1.0\n"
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


def read_args(br: str) -> list:
    """v4 판 2 차 (MS-2 · 주 세션 검토) — 게시 직전 · 게시 뒤 읽기의 argv 꼴: git_target 과 같은 작업트리 옵션 넷 + <가지> HEAD --symbolic-full-name HEAD
    (정확히 일곱 줄). 시험이 꼴을 글자로 고정한다 (실행기의 TARGET_ARGS 를 빌려 오지 않는다 — 꼴이 바뀌면 이 시험들이 잡게)."""
    return ["rev-parse", "--show-toplevel", "--absolute-git-dir", "--path-format=absolute", "--git-common-dir", "--git-path", "index",
            br, "HEAD", "--symbolic-full-name", "HEAD"]


#: v4 판 2 차 (MS-1 · 주 세션 검토) — 게시 뒤 관측의 argv 꼴 (이름 바꿈 찾기 끔 · S0 · S10 시작의 diff --cached 는 그대로)
OBS_ARGS = ["diff", "--cached", "--name-only", "--no-renames", "-z"]


def open_fail_pre(name: str, err: int = 28) -> str:
    """v4 판 2 차 (MS-3) — 실행기 프로세스 (래퍼 안) 의 os.open 을 감싼다: 이름 (끝 조각) 이 name 인 파일을 열 때만 OSError(err) — 그 파일은 생기지
    않는다 (열기 전에 던짐) · 다른 열기는 그대로. 기본 28 = ENOSPC (디스크 가득)."""
    return ("import os as _ofp\n"
            "_ofp_real = _ofp.open\n"
            f"_OFP = ({name!r}, {int(err)})\n"
            "def _ofp_open(path, flags, mode=0o777, *, dir_fd=None):\n"
            "    if _ofp.path.basename(_ofp.fsdecode(path)) == _OFP[0]:\n"
            "        raise OSError(_OFP[1], _ofp.strerror(_OFP[1]) + ' (simulated)')\n"
            "    return _ofp_real(path, flags, mode, dir_fd=dir_fd)\n"
            "_ofp.open = _ofp_open\n")


def ms3_line(err: str) -> str:
    """v4 판 2 차 (MS-3) — 실행기 stderr 에서 'S10 의 기록 쓰기가 예외로 끝났다' 줄 (정확히 하나일 때만 그 줄 · 아니면 빈 문자열)."""
    lines = [ln for ln in err.splitlines() if "S10 의 기록 쓰기가 예외로 끝났다" in ln]
    return lines[0] if len(lines) == 1 else ""


@ids("T76a", "T76b")
def t_post_publish_timeout():
    """S10-P2: 게시 뒤 git 의 timeout 은 Run.left() (최소 1 s) 가 아니라 정해진 post_publish_timeout_s (15 s). update-ref 가 끝난 뒤 실행기의 시계를
    150 s 앞으로 (전체 배정 끝 — total_s 150 · S10 배정 200 s) · reset 은 가짜 git 에서 3 s 늦춘다. 앞 판: reset 을 1 s 로 끊어 실제 index 에 'D ' 가
    남고 첫 원인 S10 (timeout).
    v4 바뀐 기대: update-ref 의 timeout 은 이제 고정 update_ref_timeout_s 10 s (CF-IF2 — v3 는 남은 전체 ≈ 149 s) 라 감시의 'timeout + 1' 로는 11 s 만
    간다 → 앞으로 가는 몫을 v3 의 실제 몫과 같은 150 s 로 고정 (jump_s). 게시 뒤 git 의 차례 = 읽기 (`rev-parse <가지> HEAD --symbolic-full-name HEAD` ·
    HEAD 확인 포함) · reset · 관측 (CF-B1) · 모두 15 s · update-ref 의 timeout = 10 s.
    v4 판 2 차 바뀐 기대 (MS-2 · MS-1 · 주 세션 검토): 읽기의 argv = read_args (작업트리 옵션 넷 더함 · 일곱 줄) · 관측의 argv = OBS_ARGS (`--no-renames`
    더함 · 앞 판의 앞 세 낱말 대조를 argv 전체 대조로)."""
    sb = sb_new("t76", total_s=150.0, s10_allot=200.0)
    log = spy_setup(sb, git_body="case \"$*\" in\n  *\" reset -q \"*) sleep 3 ;;\nesac\n", jump_after="update-ref", jump_s=150.0)
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    rc, after, stop = run_full(sb)
    calls = spy_calls(log)
    k = next((i for i, x in enumerate(calls) if x.get("sub") == "update-ref"), None)
    post = calls[k + 1:] if k is not None else []
    new = g(after, "commit", "new_sha")
    case("T76a (S10-P2 · v4 바뀐 기대) 게시 뒤 git (읽기 · reset · 관측 diff --cached) 의 timeout = post_publish_timeout_s 15 s — update-ref 뒤 전체 배정이 "
         "끝나 Run.left() 가 최소 1 s 여도 (앞 판: reset 의 timeout = 1 s) · update-ref 의 timeout = 10 s 고정 (CF-IF2)",
         k is not None and [x.get("sub") for x in post] == ["rev-parse", "reset", "diff"] and all(x.get("timeout") == 15.0 for x in post)
         and post[0].get("args") == read_args(br) and post[2].get("args") == OBS_ARGS
         and calls[k].get("timeout") == 10.0,
         f"rc={rc} update_ref_at={k} update_ref_timeout={calls[k].get('timeout') if k is not None else None} "
         f"post={[(x.get('sub'), x.get('timeout')) for x in post]}")
    case("T76b (S10-P2 · v4 바뀐 기대: 앞으로 가는 몫 150 s 고정) 같은 실행 — 3 s 걸린 reset 이 끝까지 감 → 실제 index = 새 HEAD ('D ' 0) · HEAD 확인 · 관측 [] · 첫 원인 없음 · 전체 배정 넘김은 "
         "전처럼 total.within 거짓 → ok 아님 → rc 1 (11_after_commit.json 에)",
         rc == 1 and stop == {} and after.get("stopped") is None and g(after, "commit", "rc") == 0 and g(after, "commit", "timed_out") is False
         and g(after, "commit", "new_commit") is True and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.cached(sb) == ""
         and staged_deletions(sb) == [] and g(after, "commit", "real_index_staged_after") == [] and g(after, "commit", "head_after") == new
         and g(after, "total", "within") is False and after.get("ok") is False,
         f"rc={rc} stop={stop} commit={str(after.get('commit'))[:300]} total={after.get('total')} cached={L.cached(sb)[:120]!r}")


#: v4 (CF-B1): 3 차 D-a 의 길 B 표지 (PATH_B_MARK — 관측 생략) 는 없어졌다 — 모든 길에서 관측이 정상 판정의 일부다 (게시 뒤 git = 읽기 · reset · 관측).


def _published_after_fail(tid: str, label: str, sb, how: str, log: Path) -> None:
    """T77a · T77b 의 공통 판정 — update-ref 가 성공을 알리지 않았지만 가지는 새 커밋. 감시 log 로 update-ref 뒤 git 의 차례와 timeout = 15 s 고정
    (S10-P2 — 가지 읽기도 Run.left() 아님) 을 함께 본다.
    v4 바뀐 기대 (CF-B1): update-ref 뒤 git 은 정확히 셋 = 읽기 (`rev-parse <가지> HEAD --symbolic-full-name HEAD` · HEAD 확인 포함) · reset · 관측
    diff --cached — 길 B 도 관측한다 (real_index_staged_after = [] · 3 차의 표지 없음).
    v4 판 2 차 바뀐 기대 (MS-2 · MS-1): 읽기의 argv = read_args · 관측의 argv = OBS_ARGS (T76a 와 같은 까닭)."""
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    calls = spy_calls(log)
    k = next((i for i, x in enumerate(calls) if x.get("sub") == "update-ref"), None)
    post = calls[k + 1:] if k is not None else []
    shape = [(x.get("sub"), x.get("timeout")) for x in post]
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    case(f"{tid} (S10-P2b · v4 바뀐 기대) {label} → 가지 값 = 새 커밋 → 게시됨 (new_commit 참 · publish_check) → HEAD 확인 (같은 읽기) → 실제 index 맞춤 "
         "(reset · 'D ' 0) → 관측 → 첫 원인 S10 (update-ref 가 성공을 알리지 않음 · 게시됨 · 검토) · ok 아님 · rc 1 · update-ref 뒤 git 은 정확히 셋 (읽기 → "
         "reset → 관측 diff --cached · timeout 15 s 고정) · real_index_staged_after = []",
         rc == 1 and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and L.n_commits(sb) == 1 and L.cached(sb) == ""
         and staged_deletions(sb) == [] and c.get("new_commit") is True and pc.get("published") is True and pc.get("branch_value") == new
         and str(pc.get("update_ref", "")).startswith(how) and ["reset", 0] in (c.get("steps") or []) and c.get("head_after") == new
         and stop.get("step") == "S10" and "update-ref" in reason and "게시" in reason and new in reason and after.get("ok") is False
         and HOLD in reason and c.get("real_index_reset") is True and c.get("real_index_e2_left") == 0 and shape == [("rev-parse", 15.0), ("reset", 15.0), ("diff", 15.0)] and c.get("publish_state") == "게시됨"
         and post[0].get("args") == read_args(br) and post[2].get("args") == OBS_ARGS
         and c.get("real_index_staged_after") == [],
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
    """S10-P2b: update-ref 가 rc 1 이고 그 사이 남이 가지를 다른 커밋으로 옮김 → 가지 값이 기대 HEAD 도 새 커밋도 아님 → '알 수 없음' 으로 멈춤 · reset 0.
    v4 바뀐 기대 (CF-IF3): 이름이 '미상' · new_commit = null (거짓 아님 — 정해지지 않았다) · publish_state 미상."""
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
    case("T77c (S10-P2b · v4 바뀐 기대) update-ref rc 1 · 그 사이 가지가 다른 커밋으로 → 가지 값이 기대 HEAD 도 새 커밋도 아님 → 미상으로 멈춤 (첫 원인 S10 · "
         "'알 수 없다' · '미상' · update-ref · 가지) · 실제 index 맞춤 (reset) 0 · new_commit null · publish_state 미상 · publish_check.published null · rc 1",
         rc == 1 and bool(mv) and L.git(sb["repo"], "rev-parse", "HEAD") == mv and resets == [] and L.cached(sb) == ""
         and "new_commit" in c and c.get("new_commit") is None and c.get("publish_state") == "미상"
         and "published" in pc and pc.get("published") is None and pc.get("branch_value") == mv
         and stop.get("step") == "S10" and "알 수 없다" in reason and "미상" in reason and "update-ref" in reason and after.get("ok") is False
         and HOLD in reason and "real_index_reset" in c and c["real_index_reset"] is None,
         f"rc={rc} moved={mv[:12]} resets={resets[:2]} stop={stop} commit={str(c)[:300]}")


#: 3 차 T77d · T77e — 가짜 git 의 update-ref: 진짜 git 을 부르지 않고 rc 1 (가지 그대로 · 실패를 알림).
UR_FAIL_NO_MOVE = "    echo 'error: simulated update-ref failure' >&2; exit 1 ;;\n"


def _index_sha(sb) -> str:
    """샌드박스 저장소의 실제 index 바이트 sha256 ('실제 index 그대로' 판정 — 시험 쪽 git 읽기는 --no-optional-locks 라 index 를 쓰지 않는다)."""
    p = sb["repo"] / ".git" / "index"
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else "<index 없음>"


@ids("T77d")
def t_publish_read_oserror():
    """3 차 (주 세션 결정 D-c): update-ref rc 1 (가지 그대로) 뒤 가지 읽기를 감시가 OSError 로 끊음 → 가지 값을 못 읽음 → '알 수 없음' 길 (첫 원인
    '게시 여부를 알 수 없다' · publish_check.read 에 OSError · Run.published 남김 — T77e) · update-ref 뒤 git = 읽기 하나 (D-a) · reset 0 · 실제 index
    바이트 그대로 · rc 1. 앞 판 (39c3ef9d): OSError 가 branch_value 밖으로 올라가 첫 원인 'OSError: …' · publish_check 없음.
    v4 바뀐 기대: 읽기의 꼴이 `rev-parse <가지> HEAD --symbolic-full-name HEAD` (게시 직전 읽기와 같은 꼴) 라 감시를 그 꼴 · update-ref 를 본 뒤에만으로
    (oserror_after) · new_commit = null (CF-IF3 — 미상) · publish_state 미상.
    v4 판 2 차 바뀐 기대 (MS-2): 읽기의 꼴이 read_args (작업트리 옵션 넷 더함) — 감시의 꼴 · argv 대조를 그것으로 (판정은 그대로)."""
    sb = sb_new("t77d")
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    log = spy_setup(sb, git_body="case \"$*\" in\n  *\" update-ref \"*)\n" + UR_FAIL_NO_MOVE + "esac\n",
                    oserror_args=read_args(br), oserror_after="update-ref")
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
    case("T77d (D-c · 3 차 · v4 바뀐 기대) update-ref rc 1 (가지 그대로) 뒤 읽기가 OSError → 미상으로 멈춤 (첫 원인 S10 '게시 여부를 알 수 없다' · "
         "publish_check: update_ref rc 1 · branch_value null · read 에 OSError · published null) · update-ref 뒤 git = 읽기 하나 (15 s) · reset 0 · "
         "실제 index 바이트 그대로 · 가지 그대로 · new_commit null · publish_state 미상 · ok 아님 · rc 1",
         rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and L.n_commits(sb) == 0 and resets == [] and idx1 == idx0
         and L.cached(sb) == "" and staged_deletions(sb) == [] and "new_commit" in c and c.get("new_commit") is None and c.get("publish_state") == "미상"
         and "published" in pc and pc.get("published") is None and "branch_value" in pc and pc.get("branch_value") is None
         and "OSError" in str(pc.get("read")) and str(pc.get("update_ref", "")).startswith("rc 1")
         and stop.get("step") == "S10" and "게시 여부를 알 수 없다" in reason and "update-ref" in reason and after.get("ok") is False
         and HOLD in reason
         and shape == [("rev-parse", 15.0)] and post[0].get("args") == read_args(br),
         f"rc={rc} stop={stop} commit={str(c)[:400]} post={shape} resets={resets[:2]} index_same={idx1 == idx0}")


@ids("T77e")
def t_publish_read_oserror_rc3():
    """3 차 (D-c 의 까닭 그대로): T77d 의 OSError 에 더해 update-ref 때 E2 를 바꿔치기 → 첫 원인을 적을 STOP.json 쓰기 앞 정체 대조에서 IdentityLost →
    rc 3 · stderr (rc3_message) = '게시 여부를 알 수 없다' (새 커밋 sha · 가지) · 실제 index 는 맞추지 않음. 앞 판 (39c3ef9d): Run.published 가 None
    이라 '가지에 게시한 커밋 0 (게시 전)' 이라고 잘못 적는다.
    v4 바뀐 기대: 감시의 꼴을 T77d 와 같이 (v4 읽기 꼴 · update-ref 를 본 뒤에만) — 판정은 그대로.
    v4 판 2 차 바뀐 기대 (MS-2): 감시의 꼴 = read_args (T77d 와 같은 까닭 · 판정은 그대로)."""
    import re
    sb = sb_new("t77e")
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    E, Es = sb["E"], Path(str(sb["E"]) + ".swapped")
    spy_setup(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    mv '{E}' '{Es}' && mkdir '{E}'\n" + UR_FAIL_NO_MOVE + "esac\n"),
              oserror_args=read_args(br), oserror_after="update-ref")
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
         rc == 3 and "게시 여부를 알 수 없다" in err and "게시 전" not in err and "맞추지 않았다" in err and HOLD in err and bool(new) and new != sb["head0"]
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
         and not (sb["R"] / "11_after_commit.json").exists() and ls(E) == [] and head in err and "게시됐다" in err and "맞춤 끝남" in err
         and HOLD in err and "커밋 없이" not in err,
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
         and hint in reason and "게시됐다" in reason and new in reason and hint in err and "게시됐다" in err and HOLD in reason and HOLD in err
         and c.get("real_index_reset") is False and "real_index_e2_left" in c and c["real_index_e2_left"] is None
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
                 "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md": "5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640",
                 # 2026-12-21 (§194 · v4 바뀐 기대) — 재구축 요청서 v3 (승인 대상이 v4 로 바뀌며 같은 꼴로 보호 파일에)
                 "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md": "c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2",
                 # 2026-12-22 (§198 · v5 바뀐 기대) — 재구축 요청서 v4 (승인 대상이 v5 로 바뀌며 같은 꼴로 보호 파일에)
                 "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md": "b1e7cf18ae4493dda88d78ef24119508f5d9ce6c407bfbdf3038f423f0543634"}
    options = {"profile_rel": Pf, "profile_sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
               "file": "COBYQA_OPTIONS.json", "sha256": "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14",
               "option": "initial_tr_radius", "planned": "1.0",
               "impl_files": ["scipy/_lib/cobyqa/framework.py", "scipy/_lib/cobyqa/main.py", "scipy/_lib/cobyqa/problem.py", "scipy/_lib/cobyqa/settings.py"]}
    want = {"sp": sp0, "R": R, "PR": PR, "outer": sp0 + "/c4env18r_outer", "E_rel": E, "NS_rel": NS, "NE_rel": NE, "py": "/usr/bin/python3.11",
            "ledger_rel": "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md",
            "request_rel": "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_20261222.md",     # 2026-12-22 (§198) — v5 (v5 바뀐 기대)
            "runner_rel": L.NEW_RUN, "harness_rel": L.NEW_HAR, "base_runner_rel": L.V3_RUN,
            "tools": {"checker_sha256": K, "profile_sha256": Pf, "gate_sha256": G, "env_profile_sha256": ENVP},
            "total_s": 1800.0, "disk_limit": 2_000_000_000, "free_min": 4_000_000_000, "precheck_s": 60.0, "s10_allot": 90.0,
            "s0": {"allot": 60.0, "bundled": P + [K, "bundled", "--bundled", "/usr/lib/python3.11/ensurepip/_bundled", "--out", E + "/00_bundled_check.json"]},
            "disk_after": ["S2", "S3", "S5", "S6", "S8", "S9"], "check_ok_step": "08_check", "records_step": "09a_records", "seal_step": "09b_seal",
            "gate_step": "09d_env_gate", "options_guard_before": ["07_emit", "08_check"], "record_dirs": ["09_records", "09_test_tool_records"],
            "options": options, "gate_checks": list(L.GATE_NAMES), "environ": None,
            "install_areas": {"science": L.SCI_AREA, "test_tools": L.TT_AREA},                    # 2026-12-16 (CE-B4 · S9e)
            # 2026-12-21 (v4 · CF-IF2 — 새 칸 · 값 고정): 게시 뒤 timeout · update-ref timeout · du · 쓰기 몫 · 하네스 상한 (= 하네스 production)
            "post_publish_timeout_s": 15.0, "update_ref_timeout_s": 10.0, "du_reserve_s": 3.0, "write_reserve_s": 2.0,
            "harness_limits": {"precheck": 90.0, "run": 1860.0},
            # 2026-12-21 (v4 판 3 차 · 주 세션 검토 MS-4 — 새 칸 · 값 고정): 승인된 작업트리 · 가지 전체 이름 (글자 — 실행기 위치에서 끌어내지 않는다)
            "approved_target": {"toplevel": "/home/user/Yonghoon-DEM-DFT", "branch": "refs/heads/claude/14-gate-code-review-9qkx05"}}
    def verdict(p) -> dict:
        """v4 판 3 차 시험 도구: 판정을 함수로 — production_plan() 이나 그 값의 꼴이 던지면 _try 가 이름 붙은 FAIL 로 (PASS 조건 그대로)."""
        bad = {k: (p.get(k) if not hasattr(p.get(k), "parts") else str(p.get(k))) for k, w in want.items()
               if (str(p.get(k)) if hasattr(p.get(k), "parts") else p.get(k)) != w}
        got_groups = [(n, a, [(c[0], [str(x) for x in c[1]], c[2], c[3]) for c in kids]) for n, a, kids in p["groups"]]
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
                "bms-balancing/evidence/reil_c4_env_rebuild_selftest_20261216",
                "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221",                          # 2026-12-21 (§194) — v4 근거 (앞의 둘도)
                "bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222"} - set(p["guarded"])     # 2026-12-22 (§198) — v5 근거
        if miss:
            bad["guarded"] = sorted(miss)
        for k in ("interpreter", "deb", "dpkg_verify", "source_sha", "dpkg_query", "dpkg_v"):
            if p[k] != v3p[k]:
                bad.setdefault("same_as_v3", []).append(k)
        if (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND) != ("```c4env-rebuild-approval", "C4ENV_REBUILD_EXECUTION") \
                or set(rmod.BLOCK_SHA_KEYS) != {"runner_sha256", "harness_sha256", "checker_sha256", "profile_sha256", "gate_sha256", "env_profile_sha256"}:
            bad["approval"] = (rmod.APPROVAL_FENCE, rmod.APPROVAL_KIND, rmod.BLOCK_SHA_KEYS)
        # v4 바뀐 기대 (2026-12-21 · 세션의 커밋 귀속 규칙이 바뀜 — 검토 발견 아님 · 주 세션 지시): 첫 줄 `Co-Authored-By: Claude Code <noreply@anthropic.com>` ·
        # `Claude-Session:` 줄은 바이트 그대로 (v3 sha 2fefdda0… → ef505021…). 값은 sha 로만 · 끝 두 줄은 T81e 가 커밋 메시지에서 본다.
        if hashlib.sha256(rmod.TRAILER.encode("utf-8")).hexdigest() != "ef5050210b595c7fbe202524da3443b1e3744b115ad3a8f8712436b9e2c3a2fb":
            bad["trailer"] = "TRAILER 가 v4 고정값과 다르다 (2026-12-21 — 첫 줄 Claude Code · Claude-Session 줄 그대로)"
        return bad
    p, exc = _try(rmod.production_plan)
    bad, exc = (None, exc) if exc else _try(verdict, p)
    if exc:
        bad = {"예외 (시험 대상 · 판정 전)": exc}
    case("T27 운영 계획 고정 — 경로 (SP₀ · R · PR · c4env18r_outer · E2 · NS · NE) · 요청서 (v5 · §198) · 단계 argv 전부 · 배정 합 1,800 · 네트워크 S2 · S3 만 · "
         "보호 tree · 파일 (v3 목록 + §3-5 의 3 + 재구축 요청서 v1 · v2 · v3 · v4) · guarded (네 세대 근거) · 옵션 장치 (§4-4) · 게이트 대상 8 · 설치 영역 둘 (S9e) · "
         "새 울타리 · kind · 블록 칸 · TRAILER (sha · v4 첫 줄 바뀜) · interpreter 등 v3 값 그대로 · v4 새 칸 (게시 뒤 · update-ref timeout · du · 쓰기 몫 · 하네스 상한) · "
         "v4 판 3 차 approved_target (승인된 작업트리 · 가지 전체 이름 — MS-4)",
         not bad, json.dumps(bad, ensure_ascii=False, default=str)[:600])


@ids("T27b")
def t_prod_pins_harness():
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins")
    want = {"py": "/usr/bin/python3.11", "sp": L.SP0, "runner_rel": L.NEW_RUN, "outer": L.SP0 + "/c4env18r_outer",
            "limits": {"precheck": 90.0, "run": 1860.0}, "grace": 10.0}

    def got_of() -> dict:                 # v4 판 3 차 시험 도구 — production() · 그 값의 꼴이 던지면 이름 붙은 FAIL (PASS 조건 그대로)
        c = hm.production()
        return {k: (str(v) if hasattr(v, "parts") else v) for k, v in c.items() if k != "repo"}
    got, exc = _try(got_of)
    case("T27b 하네스 운영 고정 — SP₀ · 출력 c4env18r_outer · 실행기 경로 · 상한 90 / 1,860 s · 유예 10 s", exc is None and got == want,
         (f"예외 (시험 대상 · 판정 전) {exc}" if exc else str(got))[:400])


@ids("T27c")
def t_prod_post_publish():
    """S10-P2 (본 세션 검토 · 2026-12-16) 고정 관계: 게시 뒤 git 의 정해진 timeout 이 하네스 여유 (run 상한 − total_s) 안에 든다. 3 차 (주 세션
    결정 D-a): 게시 뒤 git 은 어느 길에서도 셋 이하 → 여유 ≥ 3 × timeout + 10 (2 차의 꼴 2 × timeout + 10 도 그대로).
    v4 바뀐 기대 (CF-IF2): 게시 앞 하네스 몫 need = update_ref_timeout_s (10) + 3 × post_publish_timeout_s (15) + du_reserve_s (3) + write_reserve_s (2)
    = 60 = 하네스 run 상한 − total_s (그 자리에서 멈추는 몫이 하네스 여유를 다 쓴다 — 시작 지연 δ ≤ 10 s 면 실행기 예산 대조 (10 s) 가 먼저) ·
    harness_limits = 하네스 production 상한 (값 · 형 float)."""
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_pins_post")
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins_post")

    def verdict() -> tuple:               # v4 판 3 차 시험 도구 — production_plan() · production() · 그 값의 꼴이 던지면 이름 붙은 FAIL (PASS 조건 그대로)
        p, h = rmod.production_plan(), hm.production()
        t, u, d, w = (p.get(k) for k in ("post_publish_timeout_s", "update_ref_timeout_s", "du_reserve_s", "write_reserve_s"))
        margin = h["limits"]["run"] - p["total_s"]
        floats = all(type(x) is float for x in (t, u, d, w))
        need = u + 3 * t + d + w if floats else None
        hl = p.get("harness_limits")
        ok = (floats and (t, u, d, w) == (15.0, 10.0, 3.0, 2.0) and margin == 60.0 and need == margin and margin >= 3 * t + 10 and margin >= 2 * t + 10
              and hl == h["limits"] and all(type(v) is float for v in (hl or {}).values()))
        return ok, f"t={t!r} u={u!r} d={d!r} w={w!r} margin={margin} need={need} harness_limits={hl} harness={h['limits']}"
    r, exc = _try(verdict)
    ok, detail = r if exc is None else (False, f"예외 (시험 대상 · 판정 전) {exc}")
    case("T27c (S10-P2 · 3 차 D-a · v4 CF-IF2) 운영 고정 — post_publish_timeout_s 15.0 · update_ref_timeout_s 10.0 · du_reserve_s 3.0 · write_reserve_s 2.0 · "
         "게시 앞 몫 10 + 3 × 15 + 3 + 2 = 60 = 하네스 run 상한 − total_s (1,860 − 1,800) · ≥ 3 × 15 + 10 · ≥ 2 × 15 + 10 · harness_limits = 하네스 상한",
         ok, detail)


@ids("T29")
def t_no_test_switch():
    import contextlib
    import io
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_cli")
    hmod = L.load(CTX["code"] / L.NEW_HAR, "harness_cli")
    with contextlib.redirect_stderr(io.StringIO()):          # v4 판 3 차 시험 도구 — main 의 예외 (SystemExit 포함) 는 이름 붙은 FAIL (PASS 조건 그대로)
        r1, e1 = _try(rmod.main, ["precheck", "--plan=x"])          # 사용 오류 → production_plan() 도 부르지 않는다
        r2, e2 = _try(hmod.main, ["run", "--cfg=x"])                # 사용 오류 → production() 도 부르지 않는다 (SP₀ 를 만들지 않는다)
    tails = [(CTX["code"] / rel).read_text(encoding="utf-8").rstrip("\n").splitlines()[-2:] for rel in (L.NEW_RUN, L.NEW_HAR)]
    case("T29 시험용 계획 · 경로 바꾸기는 main(…, plan= / cfg=) 뿐 — 명령줄 여분 인자는 rc 2 (아무것도 읽지 않음) · 두 파일 끝 = `sys.exit(main())` (환경 변수 스위치 없음)",
         r1 == 2 and r2 == 2 and all(t == ['if __name__ == "__main__":', "    sys.exit(main())"] for t in tails)
         and "environ.get(\"REIL" not in (CTX["code"] / L.NEW_RUN).read_text(encoding="utf-8"),
         f"r1={r1} r2={r2} tails={tails}" + (f" 예외 (시험 대상) 실행기 {e1} · 하네스 {e2}" if e1 or e2 else ""))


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


# ── v4 판 (2026-12-21 · 원장 §193 · §194 · CF-B1 · B2 · IF2 · IF3 · IF4 · N2) — RP4 밖의 대조 · 단위 시험 ─────────────────────────
# RED 대상: 이 사례들은 v4 에서 새로 생긴 장치 (게시 직전 · 뒤 읽기 · 미상 · 관측 · 하네스 몫 · 바이트 · 단위 함수) 를 겨눈 GREEN 대조다 — 같은 시나리오의
# RED 는 repro_v4_findings.py (red_repro_v3.*) 가 맡는다. 변이 증명 (mutation_proof_runner.py) 이 장치마다 이 사례들이 실제로 잡는지 본다.

#: S10 커밋 메시지의 끝 (v4 — 첫 줄 바뀜 · 2026-12-21 커밋 귀속 규칙 · 검토 발견 아님). 실행기 상수와 따로 고정 (상수와 함께 바뀌는 변이도 잡게).
TRAILER_V4 = ("Co-Authored-By: Claude Code <noreply@anthropic.com>\n"
              "Claude-Session: https://claude.ai/code/session_0157zrP6GFu6cJF5x8CwZaEm\n")


def raw_message(sb, rev="HEAD") -> str:
    """커밋 객체의 메시지 원문 (머리 뒤 첫 빈 줄 다음 · 끝 줄바꿈 그대로 — L.git 은 앞뒤 공백을 지운다)."""
    r = subprocess.run(["git", "-C", str(sb["repo"]), "--no-optional-locks", "cat-file", "commit", rev], capture_output=True)
    raw = r.stdout.decode("utf-8", "replace") if r.returncode == 0 else ""
    return raw.split("\n\n", 1)[1] if "\n\n" in raw else ""


def _unit_plan(sb) -> dict:
    plan = dict(sb["plan"])
    for k in ("repo", "sp", "R", "outer", "PR"):
        plan[k] = Path(plan[k])
    return plan


class _FakeGit:
    """단위 시험용 Run 대역 — plan 의 repo 와 정해 둔 git 결과 ((rc, stdout 바이트) 또는 던질 예외) 만."""

    def __init__(self, repo, *outs):
        self.plan = {"repo": Path(repo)}
        self.outs = list(outs)
        self.calls = []                   # v4 판 2 차 — 받은 git 인자 (T94 가 읽기 · git_target 의 argv 꼴을 본다)

    def git(self, *args, **kw):
        self.calls.append(list(args))
        o = self.outs.pop(0)
        if isinstance(o, BaseException):
            raise o
        rc, out = o
        return subprocess.CompletedProcess(["git", *args], rc, out, b"")


def _fn_src(path: Path, name: str) -> str:
    """파일의 최상위 함수 하나 — 설명 글을 뺀 구문 (두 파일의 같은 함수를 견준다 · v5)."""
    import ast
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.dump(ast.Module(body=node.body[1:] if ast.get_docstring(node) else node.body, type_ignores=[]))
    return f"<{name} 없음: {path.name}>"


@ids("T27d")
def t_prod_v4_constants():
    """v5 바뀐 기대 (CG-B1 · AA2): 막는 이름 일곱 (REDIRECT_VARS) 대신 허용 목록 · 두 파일이 같은 상수 · 같은 함수. 고정 인자 · env (CG-B1 · B2) 도 글자로."""
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_pins_v5")
    hm = L.load(CTX["code"] / L.NEW_HAR, "harness_pins_v5")
    pat = lambda m, n: getattr(getattr(m, n, None), "pattern", None)      # noqa: E731
    got = {"known": [getattr(m, "GIT_ENV_KNOWN", None) for m in (rmod, hm)], "pair": [pat(m, "GIT_ENV_PAIR") for m in (rmod, hm)],
           "key": [pat(m, "GIT_KEY_KNOWN") for m in (rmod, hm)], "same_fn": _fn_src(CTX["code"] / L.NEW_RUN, "foreign_git_env")
           == _fn_src(CTX["code"] / L.NEW_HAR, "foreign_git_env"), "redirect": hasattr(rmod, "REDIRECT_VARS") or hasattr(hm, "REDIRECT_VARS"),
           "flags": getattr(rmod, "GIT_FLAGS", None), "env": getattr(rmod, "GIT_ENV", None), "closed": getattr(rmod, "GIT_ENV_CLOSED", None),
           "log": getattr(rmod, "LOG_NAMES", None), "py_keep": getattr(rmod, "PY_KEEP", None), "runs": pat(rmod, "RUNS_PROGRAM"), "hold": getattr(rmod, "PUSH_HOLD", ""),
           "run_deadline": getattr(rmod, "DEADLINE_ENV", None), "har_deadline": getattr(hm, "DEADLINE_ENV", None),
           "block_keys": getattr(rmod, "BLOCK_KEYS", None), "sha40": getattr(getattr(rmod, "SHA40", None), "pattern", None),
           "path_b_mark": hasattr(rmod, "OBS_SKIPPED_PATH_B"), "manual": getattr(hm, "MANUAL_CHECK", "")}
    ok = (got["known"] == [KNOWN_V5] * 2 and got["pair"] == [r"GIT_CONFIG_(KEY|VALUE)_[0-9]+"] * 2
          and got["key"] == [r"credential\.interactive|url\.[^\x00-\x1f\x7f]+\.insteadof"] * 2 and got["same_fn"] and not got["redirect"]
          and list(got["flags"] or ()) == FLAGS_V5 and got["env"] == ENV_V5 and got["closed"] == CLOSED_V5 and got["log"] == ("SSLKEYLOGFILE",)
          and got["py_keep"] == ("PYTHONUNBUFFERED",)
          and got["runs"] == r"(?is)filter\..+\.(clean|process)|diff\..+\.textconv" and HOLD in got["hold"]
          and got["run_deadline"] == got["har_deadline"] == "REIL_C4ENV_HARNESS_DEADLINE_MONO"
          and got["block_keys"] == ("kind", "decision", "request", "request_commit", *rmod.BLOCK_SHA_KEYS, "user_text") and len(got["block_keys"]) == 11
          and got["sha40"] == rb"[0-9a-f]{40}" and got["path_b_mark"] is False
          and all(w in got["manual"] for w in ("게시 상태", "가지", "기본 index", "E2", "손으로", "자동 정리", HOLD)))
    case("T27d (v4 · CF-B2 · IF2 · IF3 · N2 · v5 바뀐 기대 CG-B1 · B2 · IF1) 고정 상수 — git env 허용 목록 (이름 다섯 · 키 칸 꼴 · 설정 키 둘) 이 실행기 = 하네스 · "
         "판정 함수도 같은 구문 · 모든 git 의 고정 인자 · env · 자식에서 빼는 로그 이름 · 자식에 남기는 PYTHON* 이름 하나 · 거르는 프로그램 꼴 · 종료 시각 env 이름 (둘이 같음) · 승인 블록 칸 11 · "
         "SHA40 = ASCII 40 자 소문자 hex (바이트) · 길 B 표지 없음 · 하네스 손 확인 안내의 낱말 (push 보류 포함)", ok, str(got)[:900])


@ids("T29b")
def t_v4_env_reads():
    import re as _re
    rt = (CTX["code"] / L.NEW_RUN).read_text(encoding="utf-8")
    ht = (CTX["code"] / L.NEW_HAR).read_text(encoding="utf-8")
    lits_r = sorted(set(_re.findall(r'"(REIL_[A-Z0-9_]+)"', rt)))
    lits_h = sorted(set(_re.findall(r'"(REIL_[A-Z0-9_]+)"', ht)))
    ok = (lits_r == ["REIL_C4ENV_HARNESS_DEADLINE_MONO"] and lits_h == ["REIL_C4ENV_HARNESS_DEADLINE_MONO"]
          and rt.count("os.environ.get(DEADLINE_ENV)") == 1 and "environ[DEADLINE_ENV]" not in rt
          and "env = {**os.environ, DEADLINE_ENV: repr(deadline)}" in ht and "deadline = t_start + limit" in ht
          and 'environ.get("REIL' not in rt and 'environ["REIL' not in rt)
    case("T29b (v4 · CF-IF2) 실행기가 읽는 REIL_* env 는 하네스 종료 시각 하나뿐 (상수 DEADLINE_ENV · os.environ.get 한 곳) · 하네스가 그 값을 "
         "t_start + 상한으로 준다 — 다른 시험용 env 스위치 없음", ok, f"runner={lits_r} harness={lits_h}")


@ids("T81a", "T81b", "T81c", "T81d", "T81e")
def t_v4_normal():
    """v4 정상 경로의 기록 — precheck identity 의 묶음 · S0 묶음 · 게시 직전 확인 · 하네스 몫 대조 · 게시 뒤 git 셋 · 넘긴 env · TRAILER."""
    sb = sb_new("t81")
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    repo = str(sb["repo"])
    rc_p = harness(sb, "precheck")
    out_p = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    ident = out_p.get("identity") or {}
    pre_outer = L.jload(sb["cfg"]["outer"] / "precheck" / "outer_return.json") or {}
    want_wt = {"toplevel": repo, "git_dir": repo + "/.git", "common_dir": repo + "/.git", "index": repo + "/.git/index"}
    left = g(out_p, "info", "deadline", "left_s")
    case("T81a (v4 · CF-B1 · B2 · IF2) precheck — identity 에 작업트리 넷 (toplevel · git 폴더 · 공통 폴더 · index = 저장소 · .git · .git · .git/index) · "
         "가지 전체 이름 · HEAD (40 자) · 문제 0 · 하네스 종료 시각 (env 이름 · 0 < 남은 몫 ≤ precheck 상한 90 s)",
         rc_p == 0 and out_p.get("problems") == [] and ident.get("worktree") == want_wt and ident.get("branch") == br
         and ident.get("head") == sb["head0"] and isinstance(left, float) and 0 < left <= 90.0 and g(out_p, "info", "deadline", "env") == L.DEADLINE_ENV,
         f"rc={rc_p} ident={str(ident)[:400]} deadline={g(out_p, 'info', 'deadline')} problems={str(out_p.get('problems'))[:200]}")
    rc = harness(sb, "run")
    after = L.jload(sb["R"] / "11_after_commit.json") or {}
    c = after.get("commit") or {}
    new = c.get("new_sha")
    steps = c.get("steps") or []
    k = next((i for i, s in enumerate(steps) if s and s[0] == "update-ref"), None)
    case("T81b (v4 · CF-B1 · IF2 · IF3) 정상 run — 게시 직전 확인 (읽기 ok · 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은 가지) · 하네스 몫 대조 "
         "(need 60 = 10 + 3 × 15 + 3 + 2 · 남은 몫 ≥ need) · 게시됨 (publish_state · publish_check · new_commit 참) · update-ref 바로 앞 git = 게시 직전 "
         "읽기 · 뒤 git = 읽기 · reset · 관측 (정확히 셋) · real_index_staged_after [] · rc 0 · ok · (v4 판 2 차 바뀐 기대 · MS-2) 두 읽기에 작업트리 넷 "
         "(= precheck identity 의 작업트리)",
         rc == 0 and after.get("ok") is True and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new
         and c.get("pre_publish_check") == {"rc": 0, "worktree": want_wt, "branch_value": sb["head0"], "head_value": sb["head0"], "head_symbolic": br,
                                            "read": "ok"}
         and g(c, "deadline_check", "need_s") == 60.0 and (g(c, "deadline_check", "harness_left_s") or 0) >= 60.0
         and c.get("publish_state") == "게시됨" and c.get("new_commit") is True
         and c.get("publish_check") == {"update_ref": "rc 0", "worktree": want_wt, "branch_value": new, "head_value": new, "head_symbolic": br, "read": "ok",
                                        "published": True}
         and c.get("branch") == br and c.get("expected_head") == sb["head0"] and c.get("head_at_s10_start") == sb["head0"]
         and k is not None and k >= 1 and steps[k - 1] == ["rev-parse (게시 직전)", 0]
         and steps[k:] == [["update-ref", 0], ["rev-parse (게시 뒤)", 0], ["reset", 0], ["diff --cached (관측)", 0]]
         and c.get("real_index_staged_after") == [] and c.get("update_ref_timeout_s") == 10.0 and c.get("head_after") == new
         and c.get("real_index_reset") is True and c.get("real_index_e2_left") == 0,      # v5 · CG-IF1
         f"rc={rc} commit={str(c)[:700]}")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    names = outer.get("env_names") or []
    case("T81c (v4 · CF-B2 · IF2) 하네스가 넘긴 env 의 이름 — 종료 시각 env 있음 · 재지정 env 0 · deadline 기록 (env 이름 · CLOCK_MONOTONIC 수) · "
         "manual_check 없음 (precheck · run 정상 끝)",
         L.DEADLINE_ENV in names and not set(names) & set(L.REDIRECT_VARS) and g(outer, "deadline", "env") == L.DEADLINE_ENV
         and isinstance(g(outer, "deadline", "monotonic"), float) and "manual_check" in outer and outer.get("manual_check") is None
         and "manual_check" in pre_outer and pre_outer.get("manual_check") is None and L.DEADLINE_ENV in (pre_outer.get("env_names") or []),
         f"names={names[-6:]} deadline={outer.get('deadline')} manual={outer.get('manual_check')!r} pre_manual={pre_outer.get('manual_check')!r}")
    s0 = L.jload(sb["E"] / "00_s0_precheck.json") or {}
    case("T81d (v4 · CF-B1) S0 기록의 identity = precheck identity (묶음 포함 · strict) — S0 가 같은 가지 · HEAD · 작업트리로 묶었다",
         bool(ident) and s0.get("identity") == ident, f"s0={str(s0.get('identity'))[:300]} pre={str(ident)[:300]}")
    msg = raw_message(sb)
    case("T81e (v4 · 2026-12-21 커밋 귀속 규칙 — 검토 발견 아님) S10 커밋 메시지의 끝 = TRAILER 두 줄 (`Co-Authored-By: Claude Code <noreply@anthropic.com>` · "
         "`Claude-Session:` 줄 그대로) · 그 앞은 빈 줄",
         rc == 0 and msg.endswith("\n\n" + TRAILER_V4), f"tail={msg[-220:]!r}")


@ids("T82")
def t_v4_moved_before_publish():
    """v4 · CF-B1: S10 시작 HEAD 대조를 지난 뒤 (commit-tree 중) 남이 가지를 옮김 → 게시 직전 읽기가 잡아 게시 0 — update-ref 를 부르지 않는다."""
    sb = sb_new("t82")
    once, moved = sb["root"] / "t82.once", sb["root"] / "t82.moved"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" commit-tree \"*)\n"
                             f"    if [ ! -e '{once}' ]; then : > '{once}'; {RC._move_head(sb['repo'], 'moved during commit-tree', moved)}; fi ;;\nesac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    mv = L.read_text(moved).strip()
    urs = [ln for ln in L.git_log_lines(sb) if " update-ref " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T82 (v4 · CF-B1) S10 시작 대조 뒤 (commit-tree 중) 남이 가지를 옮김 → 게시 직전 읽기 (가지 · HEAD ≠ 묶은 HEAD) 가 잡아 게시 0 — update-ref 호출 0 · "
         "가지 = 옮긴 커밋 · 기본 index 바이트 그대로 · new_commit 거짓 · publish_state 없음 · 첫 원인 S10 '게시 직전 확인' · rc 1",
         once.exists() and bool(mv) and rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == mv and urs == [] and _index_sha(sb) == idx0
         and c.get("new_commit") is False and c.get("publish_state") is None and g(c, "pre_publish_check", "branch_value") == mv
         and stop.get("step") == "S10" and "게시 직전 확인" in reason and after.get("ok") is False,
         f"rc={rc} moved={mv[:12]} urs={urs[:1]} stop={stop} pre={c.get('pre_publish_check')}")


@ids("T83")
def t_v4_success_old_value():
    sb = sb_new("t83")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" update-ref \"*) exit 0 ;;\nesac\n")
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T83 (v4 · CF-IF3) update-ref 가 rc 0 인데 가지 = 기대 HEAD (옛 값) → 게시 0 이 아니라 미상 (성공 + 옛 값) · new_commit null · publish_state 미상 · "
         "publish_check (update_ref rc 0 · branch_value = 기대 HEAD · published null) · reset 0 · 기본 index 바이트 그대로 · 첫 원인 S10 '미상' · rc 1",
         rc == 1 and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and "new_commit" in c and c.get("new_commit") is None
         and c.get("publish_state") == "미상" and pc.get("update_ref") == "rc 0" and pc.get("branch_value") == sb["head0"] and "published" in pc
         and pc.get("published") is None and resets == [] and _index_sha(sb) == idx0 and stop.get("step") == "S10" and "미상" in reason
         and after.get("ok") is False,
         f"rc={rc} stop={stop} commit={str(c)[:400]} resets={resets[:2]}")


@ids("T84")
def t_v4_observe_fail():
    sb = sb_new("t84")
    mark = sb["root"] / "t84.reset_done"
    # v4 판 2 차 (MS-1): 관측의 꼴에 `--no-renames` 가 더해졌다 — 가짜 git 이 두 꼴 모두에 걸리게 (판정은 그대로 · 앞 판에도 같은 판정)
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" reset -q \"*) /usr/bin/git \"$@\" || exit $?; : > '{mark}'; exit 0 ;;\n"
                             f"  *\" diff --cached --name-only -z\"|*\" diff --cached --name-only --no-renames -z\")\n"
                             f"    if [ -e '{mark}' ]; then echo 'fatal: simulated observe failure' >&2; exit 1; fi ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    case("T84 (v4 · CF-B1) 게시 · 맞춤 뒤 관측 (기본 index `diff --cached`) 이 실패 (rc 1) → 정상 아님 — 첫 원인 S10 '관측하지 못함' (새 sha) · 게시됨 (HEAD = "
         "새 커밋 · new_commit 참) · 맞춤 끝 (스테이지 0) · real_index_staged_after null · 마지막 단계 = 관측 rc 1 · ok 아님 · rc 1",
         mark.exists() and rc == 1 and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and c.get("new_commit") is True
         and L.cached(sb) == "" and "real_index_staged_after" in c and c.get("real_index_staged_after") is None
         and (c.get("steps") or [])[-1:] == [["diff --cached (관측)", 1]] and stop.get("step") == "S10" and "관측하지 못함" in reason
         and HOLD in reason and c.get("real_index_reset") is True and "real_index_e2_left" in c and c["real_index_e2_left"] is None
         and new in reason and after.get("ok") is False,
         f"rc={rc} stop={stop} steps={(c.get('steps') or [])[-3:]} cached={L.cached(sb)[:80]!r}")


@ids("T85")
def t_v4_observe_e2_left():
    sb = sb_new("t85")
    one = f"{L.E_NEW}/10_end.json"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" reset -q \"*) /usr/bin/git \"$@\" || exit $?; "
                             f"/usr/bin/git -C '{sb['repo']}' rm -q --cached -- '{one}' >/dev/null 2>&1; exit 0 ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    case("T85 (v4 · CF-B1) 맞춤 (reset) 뒤에도 기본 index 에 E2 아래 스테이지 (남이 E2 파일 하나를 index 에서 뺌) → 관측이 잡음 — 첫 원인 S10 '게시 뒤 기본 "
         "index 에 E2 차이' (새 sha) · real_index_e2_after = [그 경로] · 게시됨 (HEAD = 새 커밋 · new_commit 참) · ok 아님 · rc 1",
         rc == 1 and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and c.get("new_commit") is True
         and c.get("real_index_e2_after") == [one] and one in (c.get("real_index_staged_after") or []) and stop.get("step") == "S10"
         and "게시 뒤 기본 index 에 E2 차이" in reason and new in reason and after.get("ok") is False
         and HOLD in reason and c.get("real_index_reset") is True and c.get("real_index_e2_left") == 1,
         f"rc={rc} stop={stop} e2_after={c.get('real_index_e2_after')} staged_after={c.get('real_index_staged_after')} left={c.get('real_index_e2_left')}")


@ids("T86")
def t_v4_foreign_recorded():
    sb = sb_new("t86")
    once, repo = sb["root"] / "t86.once", sb["repo"]
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" write-tree\")\n"
                             f"    if [ ! -e '{once}' ]; then : > '{once}'; printf 'foreign\\n' > '{repo}/notes_foreign.txt'; "
                             f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}' add notes_foreign.txt; fi ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    files = committed(sb)
    case("T86 (v4 · CF-B1 관측) 게시 뒤 기본 index 의 남의 스테이지 (E2 밖 · write-tree 직전 남이 add) 는 기록만 — real_index_staged_after = [그 경로] · "
         "실패 아님 (rc 0 · ok · 첫 원인 없음) · 남의 스테이지 그대로 · 새 커밋 = E2 만",
         once.exists() and rc == 0 and after.get("ok") is True and stop == {} and c.get("real_index_staged_after") == ["notes_foreign.txt"]
         and L.cached(sb) == "notes_foreign.txt" and L.n_commits(sb) == 1 and bool(files) and all(f.startswith(L.E_NEW + "/") for f in files),
         f"rc={rc} stop={stop} staged_after={c.get('real_index_staged_after')} cached={L.cached(sb)[:80]!r} files={files[:3]}")


@ids("T87")
def t_v4_rc3_after_publish0():
    import re
    sb = sb_new("t87")
    E, Es = sb["E"], Path(str(sb["E"]) + ".swapped")
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    mv '{E}' '{Es}' && mkdir '{E}'\n" + UR_FAIL_NO_MOVE + "esac\n"))
    idx0 = _index_sha(sb)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    m = re.search(r"새 커밋 ([0-9a-f]{40})", err)
    case("T87 (v4 · CF-IF3) update-ref 실패 (가지 그대로 → 게시 0) + 그때 E2 바꿔치기 → STOP.json 쓰기 앞 정체 대조에서 rc 3 · stderr = '가지에 게시한 커밋 0 "
         "(update-ref 실패' · 새 커밋 sha · '게시 전' 아님 · 가지 · 기본 index 바이트 그대로 · 쓰기 0 (11_after_commit 없음 · 바꿔 넣은 E2 빔)",
         rc == 3 and "가지에 게시한 커밋 0 (update-ref 실패" in err and "게시 전" not in err and m is not None and m.group(1) != sb["head0"]
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and _index_sha(sb) == idx0
         and not (sb["R"] / "11_after_commit.json").exists() and ls(E) == [],
         f"rc={rc} err={err[-400:]!r}")


@ids("T88")
def t_v4_unknown_before_update_ref():
    sb = sb_new("t88")
    log = spy_setup(sb, snap_at="update-ref")
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    snaps = [x for x in spy_calls(log) if x.get("snap") == "update-ref"]
    case("T88 (v4 · CF-IF3) update-ref 를 부르는 순간 Run.published = 미상 (새 sha · 묶은 가지) · commit 기록 = (미상 · new_commit null · 새 sha) — 정해진 "
         "뒤 (정상) 게시됨 · new_commit 참 · rc 0",
         rc == 0 and bool(new) and len(snaps) == 1 and snaps[0].get("published") == [{"state": "미상", "sha": new, "branch": br}]
         and snaps[0].get("commit") == [["미상", None, new]] and c.get("publish_state") == "게시됨" and c.get("new_commit") is True,
         f"rc={rc} snaps={snaps} state={c.get('publish_state')}")


@ids("T89")
def t_v4_detached():
    sb = sb_new("t89")
    L.git(sb["repo"], "checkout", "-q", "--detach")
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    out = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    case("T89 (v4 · CF-B1) 떨어진 HEAD (같은 H) → precheck rc 2 · 문제 'refs/heads/ 가지를 가리키지 않는다' (묶을 가지 없음) · identity 의 branch null · R · E2 없음",
         rc == 2 and "refs/heads/ 가지를 가리키지 않는다" in p and "identity" in out and g(out, "identity", "branch") is None
         and not sb["R"].exists() and not sb["E"].exists(), p[:300])


@ids("T90")
def t_v4_head_not_sha():
    sb = sb_new("t90")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" rev-parse HEAD\") echo 'abc123'; exit 0 ;;\nesac\n")
    rc = harness(sb, "precheck")
    p = probs_of(sb)
    out = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    case("T90 (v4 · CF-B1) `rev-parse HEAD` 의 출력이 40 자 sha 가 아님 (가짜 git) → precheck rc 2 · 문제 'HEAD 가 40 자 sha 가 아님' · identity 의 head null",
         rc == 2 and "HEAD 가 40 자 sha 가 아님" in p and "identity" in out and g(out, "identity", "head") is None, p[:300])


@ids("T91a", "T91b")
def t_v4_git_env_unit():
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_git")
    sb = sb_new("t91")
    run, e0 = _try(rmod.Run, _unit_plan(sb), "precheck")          # v4 판 3 차 시험 도구 — 시험 대상의 예외는 이름 붙은 FAIL (PASS 조건 그대로)
    repo = str(sb["repo"])
    iso = str(sb["root"] / "iso_index")
    planted = {"GIT_INDEX_FILE": str(sb["root"] / "planted_index"), "GIT_DIR": str(sb["root"] / "planted.git"),
               "GIT_WORK_TREE": str(sb["root"]), "GIT_COMMON_DIR": str(sb["root"] / "planted.git")}
    saved = {k: os.environ.get(k) for k in planted}
    try:
        os.environ.update(planted)
        a, ea = _try(run.git, "rev-parse", "--show-toplevel", "--path-format=absolute", "--git-path", "index", timeout=30) if e0 is None else (None, e0)
        b, eb = _try(run.git, "rev-parse", "--path-format=absolute", "--git-path", "index", timeout=30, index=iso) if e0 is None else (None, e0)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    case("T91a (v4 · CF-B2 단위) Run.git 은 env 를 밝혀 준다 — 시험 프로세스 env 에 GIT_INDEX_FILE · GIT_DIR · GIT_WORK_TREE · GIT_COMMON_DIR 를 심어도 "
         "git 은 이 저장소 · 기본 index 를 본다 (v5: GIT_* 를 하나도 물려주지 않는다)",
         ea is None and a.returncode == 0 and a.stdout.split("\n")[:2] == [repo, repo + "/.git/index"],
         f"예외 (시험 대상 · 판정 전) {ea}" if ea else f"rc={a.returncode} out={a.stdout[:200]!r} err={a.stderr[:200]!r}")
    case("T91b (v4 · CF-B2 단위) index= 를 준 단계 (격리 index) 만 GIT_INDEX_FILE 을 더한다 — 심은 값이 아니라 준 값",
         eb is None and b.returncode == 0 and b.stdout.strip() == iso, f"예외 (시험 대상 · 판정 전) {eb}" if eb else f"rc={b.returncode} out={b.stdout[:200]!r}")


@ids("T92")
def t_v4_git_target_unit():
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_target")
    R = os.path.realpath(CTX["ROOT"]) + "/unit_repo"
    good = f"{R}\n{R}/.git\n{R}/.git\n{R}/.git/index\n".encode()
    variants = {"toplevel": f"{R}_other\n{R}/.git\n{R}/.git\n{R}/.git/index\n".encode(),
                "git_dir": f"{R}\n{R}/.git/worktrees/w\n{R}/.git\n{R}/.git/index\n".encode(),
                "common_dir": f"{R}\n{R}/.git\n{R}_other.git\n{R}/.git/index\n".encode(),
                "index": f"{R}\n{R}/.git\n{R}/.git\n{R}_alt_index\n".encode()}
    bad_shape = {"3 줄": f"{R}\n{R}/.git\n{R}/.git\n".encode(), "5 줄": good + b"x\n", "끝 줄바꿈 없음": good[:-1],
                 "utf-8 아님": good.replace(b"unit_repo", b"unit_\xffrepo")}
    res, errs = {}, {}

    def gt(key, out):
        """v4 판 3 차 시험 도구 — git_target 의 예외 · 두 칸 아닌 결과는 이름 붙은 FAIL 로 (그 자리 판정 거짓 · PASS 조건 그대로)."""
        r, e = _try(rmod.git_target, _FakeGit(R, out))
        if e is None and not (isinstance(r, tuple) and len(r) == 2):
            e = f"결과가 두 칸 tuple 아님 ({type(r).__name__})"
        if e is not None:
            errs[key] = e
            return None, None
        return r
    got, prob = gt("good", (0, good))
    res["good"] = prob is None and got == {"toplevel": R, "git_dir": R + "/.git", "common_dir": R + "/.git", "index": R + "/.git/index"}
    for k, out in variants.items():
        got, prob = gt(k, (0, out))
        res[k] = isinstance(prob, dict) and "git 대상이 이 저장소가 아니다" in json.dumps(prob, ensure_ascii=False)
    for k, out in bad_shape.items():
        got, prob = gt(k, (0, out))
        res[k] = got is None and isinstance(prob, str) and "git 대상을 읽지 못함" in prob
    got, prob = gt("rc 128", (128, good))
    res["rc 128"] = got is None and isinstance(prob, str) and "rc 128" in prob
    case("T92 (v4 · CF-B1 · B2 단위) git_target — 네 값 모두 맞을 때만 문제 0 · toplevel · git 폴더 · 공통 폴더 · index 하나라도 다르면 'git 대상이 이 저장소가 "
         "아니다' · 꼴이 틀리면 (3 · 5 줄 · 끝 줄바꿈 없음 · utf-8 아님 · rc ≠ 0) 'git 대상을 읽지 못함'",
         all(res.values()) and len(res) == 10 and not errs,
         str({k: v for k, v in res.items() if not v}) + (f" 예외 (시험 대상 · 판정 전) {errs}" if errs else ""))


@ids("T93")
def t_v4_bound_branch_unit():
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_branch")
    R = os.path.realpath(CTX["ROOT"]) + "/unit_repo"
    errs = {}

    def bb(key, out):
        """v4 판 3 차 시험 도구 — bound_branch 의 예외 · 두 칸 아닌 결과는 이름 붙은 FAIL 로 (그 자리 판정 거짓 · PASS 조건 그대로)."""
        r, e = _try(rmod.bound_branch, _FakeGit(R, out))
        if e is None and not (isinstance(r, tuple) and len(r) == 2):
            e = f"결과가 두 칸 tuple 아님 ({type(r).__name__})"
        if e is not None:
            errs[key] = e
            return None, None
        return r
    ok_b, ok_p = bb("ok", (0, b"refs/heads/main\n"))
    bad = {"떨어진 HEAD (rc 1)": (1, b""), "refs/tags": (0, b"refs/tags/v1\n"), "두 줄": (0, b"refs/heads/a\nrefs/heads/b\n"),
           "끝 줄바꿈 없음": (0, b"refs/heads/a"), "빈칸": (0, b"refs/heads/a b\n"), "utf-8 아님": (0, b"refs/heads/\xff\n"), "이름 없음": (0, b"refs/heads/\n")}
    res = {k: bb(k, v) for k, v in bad.items()}
    case("T93 (v4 · CF-B1 단위) bound_branch — `refs/heads/<이름>` 한 줄일 때만 그 이름 · 떨어진 HEAD · refs/tags · 두 줄 · 끝 줄바꿈 없음 · 빈칸 · utf-8 아님 · "
         "이름 없음 → 문제 ('refs/heads/ 가지를 가리키지 않는다')",
         ok_b == "refs/heads/main" and ok_p is None
         and all(b is None and isinstance(p, str) and "refs/heads/ 가지를 가리키지 않는다" in p for b, p in res.values()) and not errs,
         str({k: v for k, v in res.items() if v[0] is not None or not v[1]}) + (f" 예외 (시험 대상 · 판정 전) {errs}" if errs else ""))


@ids("T94")
def t_v4_read_refs_unit():
    """v4 · CF-B1 · IF3 단위 — v4 판 2 차 바뀐 기대 (MS-2 · 주 세션 검토): 읽기가 작업트리 넷 (git_target 과 같은 옵션 · 공유 튜플 TARGET_ARGS) 도
    함께 읽는다 → 정확히 일곱 줄 (경로 넷 utf-8 · sha 둘 · refs/… 또는 HEAD) 일 때만 read ok · 아니면 값 모두 null (worktree 포함). 앞 판의 세 줄 꼴은
    이제 못 읽음. 마지막 줄 (HEAD 의 가지) 이 utf-8 아님 · 경로 줄이 utf-8 아님도 못 읽음. 읽기는 비교하지 않는다 (다른 작업트리도 read ok · 값 그대로 —
    비교는 commit_e2). 읽기 · git_target 의 argv 는 글자로 고정한 옵션 넷과 같다 (둘이 어긋나지 않게)."""
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_refs")
    R = os.path.realpath(CTX["ROOT"]) + "/unit_repo"
    a, b = "a" * 40, "b" * 40
    opts = ["--show-toplevel", "--absolute-git-dir", "--path-format=absolute", "--git-common-dir", "--git-path", "index"]
    wt_b = f"{R}\n{R}/.git\n{R}/.git\n{R}/.git/index\n".encode()
    want_wt = {"toplevel": R, "git_dir": R + "/.git", "common_dir": R + "/.git", "index": R + "/.git/index"}
    tail = f"{a}\n{b}\nrefs/heads/main\n".encode()
    good = wt_b + tail
    errs = {}

    def rr(key, fake):
        """v4 판 3 차 시험 도구 — read_refs 의 예외 · dict 아닌 결과는 이름 붙은 FAIL 로 (그 자리는 {'예외': …} — 판정 거짓 · PASS 조건 그대로)."""
        r, e = _try(rmod.read_refs, fake, "refs/heads/main", 5)
        if e is None and not isinstance(r, dict):
            e = f"결과가 dict 아님 ({type(r).__name__})"
        if e is not None:
            errs[key] = e
            return {"예외": e}
        return r
    fg = _FakeGit(R, (0, good))
    r_ok = rr("ok", fg)
    r_det = rr("떨어진 HEAD", _FakeGit(R, (0, wt_b + f"{a}\n{a}\nHEAD\n".encode())))
    r_other = rr("다른 작업트리", _FakeGit(R, (0, wt_b.replace(f"{R}\n".encode(), f"{R}_other\n".encode(), 1) + tail)))
    bad = {"대문자 hex": (0, wt_b + f"{a.upper()}\n{b}\nrefs/heads/main\n".encode()), "39 자": (0, wt_b + f"{a[:39]}\n{b}\nrefs/heads/main\n".encode()),
           "여덟째 줄": (0, good + b"x\n"), "여섯 줄 (경로 셋)": (0, good.split(b"\n", 1)[1]), "앞 판 세 줄 꼴": (0, tail),
           "끝 줄바꿈 없음": (0, good[:-1]), "rc 128": (128, good),
           "빈칸 ref": (0, wt_b + f"{a}\n{b}\nrefs/heads/a b\n".encode()), "마지막 줄 utf-8 아님": (0, wt_b + f"{a}\n{b}\n".encode() + b"refs/heads/\xff\n"),
           "경로 줄 utf-8 아님": (0, good.replace(b"unit_repo", b"unit_\xffrepo", 1)),
           "refs 아님": (0, wt_b + f"{a}\n{b}\nmain\n".encode()), "끊김": subprocess.TimeoutExpired(["git"], 5), "OSError": OSError(5, "unit")}
    res = {k: rr(k, _FakeGit(R, v)) for k, v in bad.items()}
    fg_t = _FakeGit(R, (0, wt_b))
    _, e_t = _try(rmod.git_target, fg_t)
    if e_t is not None:
        errs["git_target"] = e_t

    def none_all(r):
        return (r.get("worktree"), r.get("branch_value"), r.get("head_value"), r.get("head_symbolic")) == (None, None, None, None) and "worktree" in r
    argv = {"read_refs": fg.calls[:1], "git_target": fg_t.calls[:1], "TARGET_ARGS": getattr(rmod, "TARGET_ARGS", None)}
    case("T94 (v4 · CF-B1 · IF3 단위 · v4 판 2 차 바뀐 기대 MS-2) read_refs — rc 0 · 정확히 일곱 줄 (경로 넷 utf-8 · ASCII 40 자 소문자 hex 둘 · refs/… 또는 "
         "HEAD) 일 때만 read ok (작업트리 · 값 셋) · 대문자 · 39 자 · 여덟째 줄 · 여섯 줄 · 앞 판 세 줄 꼴 · 끝 줄바꿈 없음 · rc ≠ 0 · 빈칸 · 마지막 줄 utf-8 "
         "아님 · 경로 줄 utf-8 아님 · refs 아님 · 끊김 · OSError → 못 읽음 (작업트리 · 값 셋 null · 예외 0) · 다른 작업트리도 읽기는 ok (비교는 commit_e2) · "
         "읽기 · git_target 의 argv = 같은 옵션 넷 (TARGET_ARGS)",
         r_ok == {"rc": 0, "worktree": want_wt, "branch_value": a, "head_value": b, "head_symbolic": "refs/heads/main", "read": "ok"}
         and r_det.get("read") == "ok" and r_det.get("head_symbolic") == "HEAD" and r_det.get("worktree") == want_wt
         and r_other.get("read") == "ok" and g(r_other, "worktree", "toplevel") == R + "_other"
         and all(r.get("read") != "ok" and bool(r.get("read")) and none_all(r) for r in res.values())
         and "timeout" in str(res["끊김"].get("read")) and "OSError" in str(res["OSError"].get("read"))
         and argv["read_refs"] == [["rev-parse", *opts, "refs/heads/main", "HEAD", "--symbolic-full-name", "HEAD"]]
         and argv["git_target"] == [["rev-parse", *opts]] and argv["TARGET_ARGS"] == tuple(opts) and not errs,
         (f"예외 (시험 대상 · 판정 전) {errs} · " if errs else "")
         + str({k: v for k, v in res.items() if v.get("read") == "ok" or not none_all(v)})[:400] + f" ok={r_ok} det={r_det} other={r_other} argv={argv}")


@ids("T95a", "T95b", "T95c", "T95d")
def t_v4_du_unit():
    import time as _t
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_du")
    sb = sb_new("t95")
    plan = _unit_plan(sb)
    root = sb["root"]
    plan["R"], plan["outer"] = root / "uR", root / "uO"
    for d in (plan["R"], plan["outer"], sb["repo"] / plan["E_rel"]):
        d.mkdir(parents=True, exist_ok=True)
    run, e_run = _try(rmod.Run, plan, "run")        # v4 판 3 차 시험 도구 — Run 을 못 만들면 네 사례 모두 이름 붙은 FAIL (du 의 예외는 아래 call() 이 형까지 본다)
    if e_run is not None:
        for cid in ("T95a", "T95b", "T95c", "T95d"):
            case(f"{cid} (v4 · CF-IF2 · IF4 단위) du — Run 을 만들지 못함 (판정 전 예외 · 시험 대상)", False, e_run)
        return

    def call():
        try:
            return run.du(), None
        except Exception as exc:          # noqa: BLE001 — 형까지 판정한다
            return None, exc
    d1, e1 = call()
    run.owned = {"R": (0, 0), "E": (0, 0)}
    d2, e2 = call()
    case("T95a (v4 · CF-IF4 · IF2 단위) du — R · E2 를 소유하기 전 표본은 없다 (CmdFailed '소유하기 전') · 하네스 종료 시각을 모르면 부르지 않는다 (CmdFailed)",
         isinstance(e1, rmod.CmdFailed) and "소유하기 전" in str(e1) and isinstance(e2, rmod.CmdFailed) and "종료 시각" in str(e2), f"e1={e1!r} e2={e2!r}")
    seen = []
    real = rmod.subprocess.run

    def spy(argv, *a, **k):
        if argv and argv[0] == "du":
            seen.append(k.get("timeout"))
        return real(argv, *a, **k)
    rmod.subprocess.run = spy
    try:
        run.deadline = _t.monotonic() + plan["write_reserve_s"] - 0.5
        d3, e3 = call()
        n3 = len(seen)
        run.deadline = _t.monotonic() + plan["write_reserve_s"] + 3.0
        d4, e4 = call()
    finally:
        rmod.subprocess.run = real
    case("T95b (v4 · CF-IF2 단위) du — 하네스 종료 시각 − 쓰기 몫까지 남은 것이 없으면 du 를 부르지 않는다 (CmdFailed '남은 시간이 없다' · du 호출 0)",
         isinstance(e3, rmod.CmdFailed) and "남은 시간이 없다" in str(e3) and n3 == 0, f"e3={e3!r} calls={seen[:3]}")
    case("T95c (v4 · CF-IF2 단위) du — 하나하나의 timeout ≤ 하네스 종료 시각 − 쓰기 몫 − 지금 (여기 ≤ 3 s · 0 보다 큼) · 셋 모두 재고 합계를 낸다",
         e4 is None and isinstance(d4, dict) and len(seen) - n3 == 3 and all(isinstance(x, float) and 0 < x <= 3.0 for x in seen[n3:])
         and sorted(d4.get("du_sb_parts") or {}) == sorted(str(x) for x in (plan["R"], run.E, plan["outer"])),
         f"e4={e4!r} timeouts={seen[n3:]} parts={sorted((d4 or {}).get('du_sb_parts') or {})}")
    run.deadline = _t.monotonic() + 60.0
    plan["outer"].rmdir()
    d5, e5 = call()
    (root / "uO_real").mkdir()
    os.symlink(root / "uO_real", plan["outer"])
    d6, e6 = call()
    case("T95d (v4 · CF-IF4 단위) du — 필수 경로 (outer) 가 없으면 · 링크면 아무것도 재지 않고 CmdFailed ('필수 경로' · '없음' / '링크 아닌 폴더가 아님')",
         isinstance(e5, rmod.CmdFailed) and "필수 경로" in str(e5) and "없음" in str(e5)
         and isinstance(e6, rmod.CmdFailed) and "필수 경로" in str(e6) and "링크 아닌 폴더가 아님" in str(e6), f"e5={e5!r} e6={e6!r}")


def _fence(blk_or_raw) -> str:
    raw = blk_or_raw if isinstance(blk_or_raw, str) else json.dumps(blk_or_raw, ensure_ascii=False)
    return f"# 원장\n\n```c4env-rebuild-approval\n{raw}\n```\n"


@ids("T96a", "T96b", "T96c", "T96d")
def t_v4_block_unit():
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_unit_block")
    base = {"kind": rmod.APPROVAL_KIND, "decision": "APPROVED", "request": {"path": "bms-balancing/docs/REQ.md", "sha256": "a" * 64},
            "request_commit": "b" * 40, **{k: "c" * 64 for k in rmod.BLOCK_SHA_KEYS}, "user_text": "승인합니다"}

    errs = {}

    def probs(edit=None, raw=None, key="맞는 블록"):
        """문제 글 (이어 붙임) — v4 판 3 차 시험 도구: find_approval 의 예외 · 세 칸 아닌 결과는 None (그 자리 판정 거짓) + errs[key] = 형 · 글 (이름 붙은
        FAIL · PASS 조건 그대로)."""
        blk = json.loads(json.dumps(base))
        if edit:
            edit(blk)

        def call():
            _, P, _ = rmod.find_approval(_fence(raw if raw is not None else blk))
            return " ".join(map(str, P))
        out, e = _try(call)
        if e is not None:
            errs[key] = e
        return out
    p0 = probs()
    ok0 = p0 == ""
    hexes = {"runner_sha256 대문자": (lambda b: b.update(runner_sha256="C" * 64), "runner_sha256 이 64 자 소문자 hex 가 아님"),
             "gate_sha256 63 자": (lambda b: b.update(gate_sha256="c" * 63), "gate_sha256 이 64 자 소문자 hex 가 아님"),
             "request.sha256 대문자": (lambda b: b["request"].update(sha256="A" * 64), "request.sha256 이 64 자 소문자 hex 가 아님"),
             "request_commit 대문자": (lambda b: b.update(request_commit="B" * 40), "request_commit 이 40 자 sha 가 아님"),
             "request_commit 41 자": (lambda b: b.update(request_commit="b" * 41), "request_commit 이 40 자 sha 가 아님")}
    types = {"kind 목록": (lambda b: b.update(kind=[rmod.APPROVAL_KIND]), "kind 가 비어 있지 않은 문자열이 아님"),
             "checker_sha256 목록": (lambda b: b.update(checker_sha256=["c" * 64]), "checker_sha256 가 비어 있지 않은 문자열이 아님"),
             "request.path 수": (lambda b: b["request"].update(path=123), "request.path 가 비어 있지 않은 문자열이 아님"),
             "request.path 공백": (lambda b: b["request"].update(path="  "), "request.path 가 비어 있지 않은 문자열이 아님"),
             "user_text 빈 문자열": (lambda b: b.update(user_text=""), "승인 블록에 user_text 없음"),
             "user_text 공백뿐": (lambda b: b.update(user_text="\n\t "), "user_text 가 공백뿐")}
    shapes = {"request 문자열": (lambda b: b.update(request="bms-balancing/docs/REQ.md"), "request 가 정확히 path · sha256 두 칸의 객체가 아님"),
              "request 한 칸": (lambda b: b["request"].pop("sha256"), "request 가 정확히 path · sha256 두 칸의 객체가 아님"),
              "모르는 칸 둘": (lambda b: b.update(note="x", extra=1), "모르는 칸 ['extra', 'note']")}
    dup_raw = json.dumps(base, ensure_ascii=False).replace('"request": {"path": ', '"request": {"path": "x", "path": ', 1)

    def run_set(d):
        return {k: (p is not None and n in p) for k, (e, n) in d.items() for p in (probs(edit=e, key=k),)}
    r_hex, r_types, r_shapes = run_set(hexes), run_set(types), run_set(shapes)
    p_dup = probs(raw=dup_raw, key="request 안 겹친 키")
    r_dup = p_dup is not None and "겹친 키 ['path']" in p_dup

    def ex(keys) -> str:
        """그 사례의 자리에서 난 예외 (형 · 글) — 판정 설명에."""
        hit = {k: v for k, v in errs.items() if k in keys}
        return f" 예외 (시험 대상 · 판정 전) {hit}" if hit else ""
    case("T96a (v4 · CF-N2 단위) 승인 블록 — 맞는 블록 (11 칸 · 꼴 · 형 · hex) 은 문제 0", ok0, str(p0)[:300] + ex({"맞는 블록"}))
    case("T96b (v4 · CF-N2 단위) sha 칸 · request.sha256 = 64 자 소문자 hex · request_commit = 40 자 소문자 hex (대문자 · 길이 틀림 → 이름 붙은 문제)",
         all(r_hex.values()), str(r_hex) + ex(hexes))
    case("T96c (v4 · CF-N2 단위) 값의 형 — 문자열 아닌 kind · sha 칸 · request.path · 공백뿐 path · 빈 user_text (없음) · 공백뿐 user_text → 이름 붙은 문제",
         all(r_types.values()), str(r_types) + ex(types))
    case("T96d (v4 · CF-N2 단위) 꼴 — request 가 문자열 · 한 칸 · 모르는 최상위 칸 · request 안의 겹친 키 → 이름 붙은 문제 (겹친 키는 어느 값도 쓰지 않음)",
         all(r_shapes.values()) and r_dup, str({**r_shapes, "request 안 겹친 키": r_dup}) + ex({*shapes, "request 안 겹친 키"}))


@ids("T97b")
def t_v4_manual_signal():
    sb = sb_new("t97b", fake_runner="import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n")
    L.pre_outer(sb)
    rc = harness(sb, "run")
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    note = str(outer.get("manual_check") or "")
    case("T97b (v4 · CF-IF2) run 에서 실행기가 신호로 죽음 (rc −9 · 하네스가 끊지 않음) → 바깥 반환 manual_check (게시 상태 · 가지 · 기본 index · E2) · "
         "stderr '손으로 확인'",
         rc == -9 and outer.get("killed_at_limit") is False and all(w in note for w in ("게시 상태", "가지", "기본 index", "E2"))
         and "손으로 확인" in sb.get("harness_stderr", ""), f"rc={rc} note={note[:200]!r}")


@ids("T97c")
def t_v4_manual_125():
    Hm = CTX["H"]
    real = Hm.sweep

    def incomplete(*a, **k):
        r = real(*a, **k)
        r["complete"] = False
        return r
    sb = sb_new("t97c", fake_runner="print('fake runner ok')\n")
    L.pre_outer(sb)
    Hm.sweep = incomplete
    try:
        rc = harness(sb, "run")
    finally:
        Hm.sweep = real
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    note = str(outer.get("manual_check") or "")
    case("T97c (v4 · CF-IF2) run 의 정리가 끝을 확인하지 못함 (rc 125 · 정리 표본을 '미완' 으로 바꿈) → manual_check (게시 상태 · 가지 · 기본 index · E2) · "
         "stderr '손으로 확인'",
         rc == 125 and all(w in note for w in ("게시 상태", "가지", "기본 index", "E2")) and "손으로 확인" in sb.get("harness_stderr", ""),
         f"rc={rc} note={note[:200]!r}")


@ids("T97d")
def t_v4_manual_precheck_none():
    sb = sb_new("t97d", fake_runner="import time\ntime.sleep(30)\n")
    sb["cfg"]["limits"]["precheck"] = 2.0
    rc = harness(sb, "precheck")
    outer = L.jload(sb["cfg"]["outer"] / "precheck" / "outer_return.json") or {}
    case("T97d (v4 · CF-IF2) precheck 가 상한에서 끊겨도 (rc 124) manual_check 없음 (precheck 는 게시 · index 를 건드리지 않는다) · stderr 에 '손으로 확인' 없음",
         rc == 124 and "manual_check" in outer and outer.get("manual_check") is None and "손으로 확인" not in sb.get("harness_stderr", ""),
         f"rc={rc} manual={outer.get('manual_check')!r}")


@ids("T100")
def t_v4_deadline_reserves():
    """v4 · CF-IF2: 게시 앞 몫에 du · 쓰기 몫도 든다 — update-ref + 3 × 게시 뒤 timeout (4 s) 만이면 남지만 du · 쓰기 몫까지 (24 s) 는 안 남는 자리.
    하네스 run 상한 30 s · 실행기 시작 지연 10 s (래퍼 · run 에서만 · R4-IF2a 꼴) → 게시 앞 남은 몫 ≈ 19 s (넓은 창 [4, 24) · 아래 판정이 창을 본다)."""
    sb = sb_new("t100", harness_limit=30.0,
                plan_over={"post_publish_timeout_s": 1.0, "update_ref_timeout_s": 1.0, "du_reserve_s": 10.0, "write_reserve_s": 10.0})
    d = L.fake_bin(sb)
    delay = "import sys as _sy, time as _tm\nif _sy.argv[1:] == ['run']:\n    _tm.sleep(10.0)\n"
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + delay), encoding="utf-8")
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    urs = [ln for ln in L.git_log_lines(sb) if " update-ref " in f" {ln} "]
    outer = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    left = g(c, "deadline_check", "harness_left_s")
    case("T100 (v4 · CF-IF2) 게시 앞 하네스 몫 = update-ref + 3 × 게시 뒤 timeout + du 몫 + 쓰기 몫 (1 + 3 + 10 + 10 = 24 s) · 남은 몫 4–24 s → 게시 0 "
         "(update-ref 0) · 가지 · 기본 index 그대로 · 첫 원인 S10 '하네스 종료 시각' · 실행기가 상한 안에 rc 1 (하네스가 끊지 않음)",
         rc == 1 and outer.get("killed_at_limit") is False and urs == [] and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and _index_sha(sb) == idx0
         and g(c, "deadline_check", "need_s") == 24.0 and isinstance(left, float) and 4.0 <= left < 24.0
         and stop.get("step") == "S10" and "하네스 종료 시각" in stop.get("reason", "") and c.get("new_commit") is False,
         f"rc={rc} killed={outer.get('killed_at_limit')} urs={urs[:1]} deadline_check={c.get('deadline_check')} stop={stop}")


@ids("T101")
def t_v4_update_ref_bytes():
    sb = sb_new("t101")
    L.fake_bin(sb, git_body=("case \"$*\" in\n  *\" update-ref \"*)\n"
                             "    /usr/bin/git \"$@\" || exit $?; printf 'error: \\377\\376 after the ref update\\n' >&2; exit 1 ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    case("T101 (v4 · CF-IF3) update-ref 의 stderr 가 utf-8 아님 (가지는 옮김 · rc 1) → 바이트로 받아 rc 를 그대로 적음 (steps ['update-ref', 1] · "
         "publish_check.update_ref 'rc 1' · commit rc 1 · stderr_tail 에 대체 문자) · 게시됨 · rc 1",
         rc == 1 and ["update-ref", 1] in (c.get("steps") or []) and g(c, "publish_check", "update_ref") == "rc 1" and c.get("rc") == 1
         and "\ufffd" in str(c.get("stderr_tail")) and c.get("publish_state") == "게시됨" and c.get("new_commit") is True,
         f"rc={rc} steps={(c.get('steps') or [])[-5:]} pc={c.get('publish_check')} tail={str(c.get('stderr_tail'))[:80]!r}")


@ids("T79c")
def t_v4_reset_bytes():
    sb = sb_new("t79c")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" reset -q \"*) printf 'fatal: \\377 simulated reset failure\\n' >&2; exit 1 ;;\nesac\n")
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    case("T79c (v4 · CF-IF3) 게시 뒤 reset 실패의 stderr 가 utf-8 아님 → 바이트로 받아 단계 rc 를 적음 (steps ['reset', 1] · stderr_tail 에 대체 문자) · "
         "손 맞춤 안내 (`git reset -q HEAD --`) · 게시됨 (new_commit 참) · rc 1",
         rc == 1 and ["reset", 1] in (c.get("steps") or []) and "\ufffd" in str(c.get("stderr_tail")) and c.get("new_commit") is True
         and "git reset -q HEAD --" in stop.get("reason", ""), f"rc={rc} steps={(c.get('steps') or [])[-4:]} stop={stop}")


@ids("T103a", "T103b")
def t_v4_plan_environ_redirect():
    sb = sb_new("t103")
    L.pre_outer(sb)
    L.edit_plan(sb, lambda p: p["environ"].update({"GIT_DIR": str(sb["repo"] / ".git")}))
    snap0 = L.snapshot(sb["root"])
    r = L.run_direct(sb, "precheck")
    try:
        out = json.loads(r.stdout)
    except json.JSONDecodeError:
        out = {}
    case("T103a (v4 · CF-B2) 계획의 자식 env (plan environ) 에 GIT_DIR → 실행기 시작에서 거부 (rc 2 · stage start · git_env_refused [GIT_DIR] · 쓰기 0)",
         r.returncode == 2 and out.get("stage") == "start" and out.get("git_env_refused") == ["GIT_DIR"] and L.snapshot(sb["root"]) == snap0,
         f"rc={r.returncode} out={r.stdout[:200]!r}")
    sb2 = sb_new("t103b")
    sb3 = sb_new("t103c")
    rc3 = L.harness(CTX["H"], sb3, "precheck", env={"GIT_TERMINAL_PROMPT": "0", "GIT_PAGER": "cat"})
    err3 = sb3.get("harness_stderr", "")
    rc2 = L.harness(CTX["H"], sb2, "precheck", env={"GIT_TERMINAL_PROMPT": "0"})
    case("T103b (v4 · CF-B2 · v5 바뀐 기대 AA2) 허용된 GIT_* (GIT_TERMINAL_PROMPT) 만 있으면 거부하지 않는다 — 하네스 precheck rc 0 · 문제 0 · 재지정이 아니어도 허용 "
         "목록 밖 (GIT_PAGER) 이면 거부 (rc 2 · 그 이름만 · SP₀ 0)",
         rc2 == 0 and L.precheck_problems(sb2) == [] and rc3 == 2 and "GIT_PAGER" in err3 and "GIT_TERMINAL_PROMPT" not in err3
         and not os.path.lexists(sb3["sp"]),
         f"rc={rc2}/{rc3} problems={str(L.precheck_problems(sb2))[:200]} stderr={err3[-200:]!r}")


@ids("T104")
def t_v4_rc3_unknown_value():
    """v4 · CF-IF3: 미상 길의 rc 3 줄이 읽은 가지 값을 적는다 (Run.published 의 branch_value) — update-ref 때 남이 가지를 제3의 커밋으로 옮김 (CAS 거부) +
    E2 바꿔치기 → STOP.json 쓰기 앞 정체 대조에서 rc 3."""
    import re
    sb = sb_new("t104")
    E, Es = sb["E"], Path(str(sb["E"]) + ".swapped")
    moved = sb["root"] / "t104.moved"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    mv '{E}' '{Es}' && mkdir '{E}'; "
                             f"{RC._move_head(sb['repo'], 'moved by another writer', moved)} ;;\nesac\n"))
    br = L.git(sb["repo"], "symbolic-ref", "HEAD")
    idx0 = _index_sha(sb)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    mv = L.read_text(moved).strip()
    m = re.search(r"새 커밋 ([0-9a-f]{40})", err)
    case("T104 (v4 · CF-IF3) update-ref 때 남이 가지를 제3의 커밋으로 옮김 (CAS 거부) + E2 바꿔치기 → 미상 → STOP.json 쓰기 앞 정체 대조에서 rc 3 · stderr = "
         "'게시 여부를 알 수 없다' · 새 커밋 sha · 가지 = 그 제3의 값 · '게시 전' 아님 · reset 0 (기본 index 바이트 그대로) · 쓰기 0",
         rc == 3 and bool(mv) and HOLD in err and "게시 여부를 알 수 없다" in err and f"가지 {br} = {mv})" in err and "게시 전" not in err and m is not None
         and m.group(1) not in (sb["head0"], mv) and L.git(sb["repo"], "rev-parse", "HEAD") == mv and _index_sha(sb) == idx0
         and not (sb["R"] / "11_after_commit.json").exists() and ls(E) == [],
         f"rc={rc} mv={mv[:12]} err={err[-400:]!r}")


@ids("T105")
def t_v4_switch_before_update_ref():
    """v4 · CF-B1: update-ref 는 묶은 가지에만 — 게시 직전 확인 뒤 · update-ref 직전에 HEAD 를 같은 H 의 다른 가지로 바꿔도 묶은 가지만 움직인다."""
    sb = sb_new("t105")
    repo = sb["repo"]
    br = L.git(repo, "symbolic-ref", "HEAD")
    gp = f"env -u GIT_INDEX_FILE /usr/bin/git -C '{repo}'"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    {gp} branch sideX && {gp} symbolic-ref HEAD refs/heads/sideX ;;\nesac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    side = L.git(repo, "rev-parse", "-q", "--verify", "refs/heads/sideX", check=False)
    case("T105 (v4 · CF-B1) 게시 직전 확인 뒤 · update-ref 직전에 HEAD 를 같은 H 의 다른 가지로 전환 → update-ref 는 묶은 가지에만 (묶은 가지 = 새 커밋 · "
         "다른 가지 = H 그대로) → 게시됨이지만 HEAD 의 가지 ≠ 묶은 가지 → reset 0 · 기본 index 바이트 그대로 · 첫 원인 S10 '게시됐지만' (새 sha) · rc 1",
         rc == 1 and bool(new) and L.git(repo, "rev-parse", br) == new and side == sb["head0"] and L.git(repo, "symbolic-ref", "HEAD") == "refs/heads/sideX"
         and c.get("publish_state") == "게시됨" and c.get("new_commit") is True and g(c, "publish_check", "head_symbolic") == "refs/heads/sideX"
         and resets == [] and _index_sha(sb) == idx0 and stop.get("step") == "S10" and "게시됐지만" in reason and new in reason and after.get("ok") is False
         and HOLD in reason and "real_index_reset" in c and c["real_index_reset"] is None,
         f"rc={rc} stop={stop} pc={c.get('publish_check')} resets={resets[:1]} side={side[:12]}")


@ids("T106")
def t_v4_update_ref_oserror():
    """v4 · CF-IF3: update-ref 를 부르지 못함 (OSError) 도 예외로 빠져나가지 않는다 — 게시 뒤 읽기 한 번으로 정한다 (가지 = 기대 HEAD · 성공 아님 → 게시 0)."""
    sb = sb_new("t106")
    spy_setup(sb, oserror_args=["update-ref"])
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    steps = c.get("steps") or []
    urs = [ln for ln in L.git_log_lines(sb) if " update-ref " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T106 (v4 · CF-IF3) update-ref 를 부르지 못함 (감시가 OSError · git 은 돌지 않음) → 예외가 빠져나가지 않고 게시 뒤 읽기로 정함 (가지 = 기대 HEAD · "
         "update-ref 성공 아님 → 게시 0) · steps ['update-ref', null] → ['rev-parse (게시 뒤)', 0] · publish_check.update_ref 에 OSError · new_commit 거짓 · "
         "가지 · 기본 index 그대로 · 첫 원인 S10 '게시 실패' · rc 1",
         rc == 1 and urs == [] and steps[-2:] == [["update-ref", None], ["rev-parse (게시 뒤)", 0]]
         and str(pc.get("update_ref", "")).startswith("OSError") and c.get("publish_state") == "게시 0" and c.get("new_commit") is False
         and L.git(sb["repo"], "rev-parse", "HEAD") == sb["head0"] and _index_sha(sb) == idx0
         and stop.get("step") == "S10" and "게시 실패" in reason and after.get("ok") is False,
         f"rc={rc} steps={steps[-3:]} pc={pc} stop={stop}")


# ── v4 판 2 차 (2026-12-21) — 주 세션 검토 MS-1 · MS-2 · MS-3 (검토 발견 아님 · 요청 전) · 시험 빈틈 둘 ─────────────────────────────────────────
# RED = 보존 커밋 d738c91b 의 실행기 270e721d… · 하네스 c9e7219e… (make_prefix_mirror.py ms_prev · red_ms_prev.*): MS 사례 (T94 · T107–T112) 는 이름
# 붙은 FAIL · 시험 빈틈 둘 (T113 · T114) 은 대조 (앞 판에서도 PASS — 코드는 이미 맞았고 그 길을 보는 사례가 없었다).

def _gp(sb) -> str:
    """가짜 git 안에서 진짜 git 을 이 샌드박스 저장소에 (격리 index env 없이)."""
    return f"env -u GIT_INDEX_FILE /usr/bin/git -C '{sb['repo']}'"


@ids("T107")
def t_ms1_rename_hidden():
    """MS-1 (주 세션 검토): 관측이 `diff --cached --name-only -z` (이름 바꿈 찾기 켜짐 · git 기본) 이면, 맞춤 (reset) 뒤 남이 E2 파일 하나를 기본 index
    에서 빼고 같은 바이트의 남의 파일을 스테이지했을 때 git 이 둘을 이름 바꿈 하나로 보고 남의 이름만 낸다 — E2 삭제가 숨는다. 관측은 `--no-renames`."""
    sb = sb_new("t107")
    repo, gp = sb["repo"], _gp(sb)
    one, foreign = f"{L.E_NEW}/10_end.json", "notes_copy_of_10_end.json"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" reset -q \"*) /usr/bin/git \"$@\" || exit $?; "
                             f"{gp} rm -q --cached -- '{one}' >/dev/null 2>&1 && cp '{repo}/{one}' '{repo}/{foreign}' && {gp} add -- '{foreign}'; "
                             "exit 0 ;;\nesac\n"))
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    staged = c.get("real_index_staged_after") or []
    case("T107 (v4 판 2 차 · MS-1 주 세션 검토) 맞춤 뒤 남이 E2 파일 하나를 기본 index 에서 빼고 같은 바이트의 남의 파일을 스테이지 (이름 바꿈으로 보이는 "
         "꼴) → 관측 (`--no-renames`) 이 E2 삭제를 잡음 — 첫 원인 S10 '게시 뒤 기본 index 에 E2 차이' (새 sha) · real_index_e2_after = [그 경로] · "
         "real_index_staged_after 에 남의 경로도 · 게시됨 (HEAD = 새 커밋 · new_commit 참) · ok 아님 · rc 1",
         rc == 1 and bool(new) and L.git(repo, "rev-parse", "HEAD") == new and c.get("new_commit") is True and c.get("publish_state") == "게시됨"
         and c.get("real_index_e2_after") == [one] and one in staged and foreign in staged and stop.get("step") == "S10"
         and "게시 뒤 기본 index 에 E2 차이" in reason and new in reason and after.get("ok") is False and HOLD in reason
         and c.get("real_index_e2_left") == 1,
         f"rc={rc} stop={stop} e2_after={c.get('real_index_e2_after')} staged_after={staged} cached={L.cached(sb)[:160]!r}")


@ids("T108")
def t_ms2_worktree_before_publish():
    """MS-2 (a): 격리 index 단계 뒤 (S10 의 ls-tree 뒤) · 게시 직전 읽기 앞에 core.worktree 를 다른 폴더로 → 게시 직전 읽기의 작업트리 (toplevel) 가
    묶은 것과 다름 → 게시 0 (update-ref 0) · 기본 index 바이트 그대로. 판정 전에 core.worktree 를 되돌린다."""
    sb = sb_new("t108")
    repo, gp = sb["repo"], _gp(sb)
    other = sb["root"] / "t108_other_worktree"
    other.mkdir()
    once = sb["root"] / "t108.once"
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" ls-tree \"*)\n    /usr/bin/git \"$@\" || exit $?\n"
                             f"    if [ -e '{sb['E']}/10_end.json' ] && [ ! -e '{once}' ]; then : > '{once}'; {gp} config core.worktree '{other}'; fi\n"
                             "    exit 0 ;;\nesac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    idx1 = _index_sha(sb)
    L.git(repo, "config", "--unset", "core.worktree", check=False)          # 샌드박스를 되돌린 뒤 판정
    c = after.get("commit") or {}
    urs = [ln for ln in L.git_log_lines(sb) if " update-ref " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T108 (v4 판 2 차 · MS-2 (a) 주 세션 검토) 격리 index 단계 뒤 · 게시 직전 읽기 앞에 core.worktree 를 다른 폴더로 → 게시 직전 읽기의 작업트리 "
         "(toplevel = 그 폴더) 가 묶은 것과 다름 → 게시 0 — update-ref 호출 0 · 가지 그대로 · 기본 index 바이트 그대로 · new_commit 거짓 · publish_state 없음 · "
         "pre_publish_check 에 읽은 작업트리 · 첫 원인 S10 '게시 직전 확인' · '작업트리' · '게시 0' · rc 1",
         once.exists() and rc == 1 and urs == [] and L.git(repo, "rev-parse", "HEAD") == sb["head0"] and idx1 == idx0
         and c.get("new_commit") is False and c.get("publish_state") is None and g(c, "pre_publish_check", "read") == "ok"
         and g(c, "pre_publish_check", "worktree", "toplevel") == os.path.realpath(other) and stop.get("step") == "S10"
         and "게시 직전 확인" in reason and "작업트리" in reason and "게시 0" in reason and after.get("ok") is False,
         f"rc={rc} once={once.exists()} urs={urs[:1]} index_same={idx1 == idx0} stop={stop} pre={c.get('pre_publish_check')}")


@ids("T109")
def t_ms2_worktree_after_publish():
    """MS-2 (b): update-ref (진짜 · 가지 = 새 커밋) 바로 뒤 core.worktree 를 다른 폴더로 → 게시 뒤 읽기: 가지 = HEAD = 새 커밋 · HEAD 의 가지 = 묶은 가지인데
    작업트리 (toplevel) 만 다름 → 게시됨이지만 reset 0 · 손 확인 (HEAD 가 움직였을 때와 같은 길) · 기본 index 바이트 그대로."""
    sb = sb_new("t109")
    repo, gp = sb["repo"], _gp(sb)
    other = sb["root"] / "t109_other_worktree"
    other.mkdir()
    br = L.git(repo, "symbolic-ref", "HEAD")
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    /usr/bin/git \"$@\" || exit $?\n"
                             f"    {gp} config core.worktree '{other}'; exit 0 ;;\nesac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    idx1 = _index_sha(sb)
    L.git(repo, "config", "--unset", "core.worktree", check=False)          # 샌드박스를 되돌린 뒤 판정
    c = after.get("commit") or {}
    new = c.get("new_sha")
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T109 (v4 판 2 차 · MS-2 (b) 주 세션 검토) update-ref 바로 뒤 core.worktree 를 다른 폴더로 → 게시됨 (가지 = 새 커밋 · new_commit 참) 이지만 게시 뒤 "
         "읽기의 작업트리 (toplevel) 가 묶은 것과 다름 → reset 0 · 기본 index 바이트 그대로 · publish_check 에 읽은 작업트리 · 첫 원인 S10 '게시됐지만' · "
         "'작업트리' (새 sha) · ok 아님 · rc 1",
         rc == 1 and bool(new) and L.git(repo, "rev-parse", br) == new and c.get("publish_state") == "게시됨" and c.get("new_commit") is True
         and resets == [] and idx1 == idx0 and g(c, "publish_check", "worktree", "toplevel") == os.path.realpath(other)
         and g(c, "publish_check", "head_value") == new and g(c, "publish_check", "head_symbolic") == br
         and stop.get("step") == "S10" and "게시됐지만" in reason and "작업트리" in reason and new in reason and after.get("ok") is False and HOLD in reason,
         f"rc={rc} resets={resets[:1]} index_same={idx1 == idx0} stop={stop} pc={c.get('publish_check')}")


@ids("T110")
def t_ms2_other_store():
    """MS-2 (c): update-ref (진짜 · 가지 = 새 커밋) 바로 뒤 저장소/.git 을 다른 git 폴더를 가리키는 gitfile 로 바꿈 — 그 폴더는 그 순간의 .git 사본이라
    가지 = HEAD = 새 커밋 · HEAD 의 가지 = 묶은 가지로 읽힌다. 게시 뒤 읽기의 git 폴더 · 공통 폴더가 묶은 것과 다름 → 미상 (다른 저장소의 가지 값은 이
    저장소의 게시 근거가 아니다) · new_commit null · reset 0 · 두 index (원래 · 사본) 바이트 그대로. 판정 전에 샌드박스를 되돌린다."""
    sb = sb_new("t110")
    repo = sb["repo"]
    other = sb["root"] / "t110_other.git"
    real = Path(str(repo) + "/.git.t110_real")
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    /usr/bin/git \"$@\" || exit $?\n"
                             f"    cp -a '{repo}/.git' '{other}' && mv '{repo}/.git' '{real}' && printf 'gitdir: %s\\n' '{other}' > '{repo}/.git'; exit 0 ;;\n"
                             "esac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    swapped = real.is_dir() and (repo / ".git").is_file()
    if swapped:                                                               # 샌드박스를 되돌린 뒤 판정
        (repo / ".git").unlink()
        real.rename(repo / ".git")
    idx_real = _index_sha(sb)
    oi = other / "index"
    idx_other = hashlib.sha256(oi.read_bytes()).hexdigest() if oi.is_file() else "<사본 index 없음>"
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    case("T110 (v4 판 2 차 · MS-2 (c) 주 세션 검토) update-ref 바로 뒤 .git 을 다른 git 폴더 (그 순간의 사본 — 가지 = 새 커밋) 를 가리키는 gitfile 로 → 게시 "
         "뒤 읽기의 git 폴더 · 공통 폴더 ≠ 묶은 것 → 미상 (publish_state 미상 · new_commit null · publish_check.published null · 읽은 git 폴더 = 사본) · "
         "reset 0 · 원래 index · 사본 index 바이트 그대로 · 첫 원인 S10 '미상' · '다른 git 저장소' · ok 아님 · rc 1",
         swapped and rc == 1 and c.get("publish_state") == "미상" and "new_commit" in c and c.get("new_commit") is None
         and "published" in pc and pc.get("published") is None and g(pc, "worktree", "git_dir") == os.path.realpath(other)
         and resets == [] and idx_real == idx0 and idx_other == idx0 and stop.get("step") == "S10" and "미상" in reason
         and "다른 git 저장소" in reason and after.get("ok") is False and HOLD in reason,
         f"rc={rc} swapped={swapped} resets={resets[:1]} real_same={idx_real == idx0} other_same={idx_other == idx0} stop={stop} pc={pc}")


@ids("T111")
def t_ms3_after_write_fail():
    """MS-3 (주 세션 검토): 정상 게시 · 맞춤 · 관측 뒤 11_after_commit.json 쓰기 (여는 순간) 가 OSError(28 · 디스크 가득) → 앞 판은 traceback 만 남기고
    rc 1 (게시 상태를 stderr 에 적지 않음). 고친 판: traceback 뒤 stderr 한 줄 'S10 의 기록 쓰기가 예외로 끝났다' — 11_after_commit.json 이 없거나 불완전할
    수 있음 · 게시 상태 (rc 3 줄과 같은 꼴: 새 sha · 가지 · 게시됐다 · 맞춤 끝남) · 예외. 다시 쓰지 않음 (11_after_commit · STOP.json 없음) · rc 1."""
    sb = sb_new("t111")
    repo = sb["repo"]
    d = L.fake_bin(sb)
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + open_fail_pre("11_after_commit.json")), encoding="utf-8")
    br = L.git(repo, "symbolic-ref", "HEAD")
    harness(sb, "precheck")
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    line = ms3_line(err)
    head = L.git(repo, "rev-parse", "HEAD")
    e2_status = L.git(repo, "status", "--porcelain=v1", "--untracked-files=all", "--", L.E_NEW)
    case("T111 (v4 판 2 차 · MS-3 주 세션 검토) 정상 게시 뒤 11_after_commit.json 쓰기가 OSError(28) → rc 1 · stderr 한 줄 'S10 의 기록 쓰기가 예외로 끝났다' "
         "(11_after_commit.json · 새 sha · 가지 · '게시됐다' · '맞춤 끝남' · OSError · Errno 28) · 다시 쓰지 않음 (11_after_commit · STOP.json 없음 · E2 에 "
         "커밋 밖 파일 0) · git 은 정상 (HEAD = 새 커밋 · 커밋 1 · 스테이지 0 · E2 삭제 스테이지 0)",
         rc == 1 and head != sb["head0"] and L.n_commits(sb) == 1 and L.cached(sb) == "" and staged_deletions(sb) == [] and e2_status == ""
         and not (sb["R"] / "11_after_commit.json").exists() and not (sb["E"] / "STOP.json").exists()
         and bool(line) and "11_after_commit.json" in line and head in line and br in line and "게시됐다" in line and "맞춤 끝남 (관측: E2 차이 0)" in line
         and HOLD in line and "OSError" in line and "Errno 28" in line,
         f"rc={rc} head={head[:12]} line={line[:400]!r} err_tail={err[-300:]!r}")


@ids("T112")
def t_ms3_stop_write_fail_unknown():
    """MS-3 (주 세션 검토): update-ref 가 rc 0 인데 가지 = 기대 HEAD (옛 값 · T83 꼴) → 미상 → 첫 원인 STOP.json 쓰기 (여는 순간) 가 OSError(28) → 앞 판은
    traceback 만 (게시 상태 줄 0). 고친 판: 그 줄이 미상 꼴 ('게시 여부를 알 수 없다 (미상 · 새 커밋 <sha> · 가지 <가지> = <읽은 값>)') · rc 1 · 다시 쓰지
    않음 (STOP.json · 11_after_commit 없음) · reset 0 · 가지 · 기본 index 그대로."""
    import re
    sb = sb_new("t112")
    repo = sb["repo"]
    d = L.fake_bin(sb, git_body="case \"$*\" in\n  *\" update-ref \"*) exit 0 ;;\nesac\n")
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + open_fail_pre("STOP.json")), encoding="utf-8")
    br = L.git(repo, "symbolic-ref", "HEAD")
    idx0 = _index_sha(sb)
    harness(sb, "precheck")
    rc = harness(sb, "run")
    err = L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log")
    line = ms3_line(err)
    m = re.search(r"\(미상 · 새 커밋 ([0-9a-f]{40}) · ", line)
    new = m.group(1) if m else ""
    kind = L.git(repo, "cat-file", "-t", new, check=False) if new else ""
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    case("T112 (v4 판 2 차 · MS-3 주 세션 검토) 미상 뒤 첫 원인 STOP.json 쓰기가 OSError(28) → rc 1 · stderr 한 줄이 미상 꼴 ('게시 여부를 알 수 없다 (미상 · "
         "새 커밋 <만든 커밋> · 가지 <가지> = <기대 HEAD>)' · '맞추지 않았다' · OSError) · 다시 쓰지 않음 (STOP.json · 11_after_commit 없음) · reset 0 · 가지 · "
         "기본 index 바이트 그대로",
         rc == 1 and bool(line) and bool(new) and kind == "commit" and new != sb["head0"] and f"가지 {br} = {sb['head0']})" in line
         and "맞추지 않았다" in line and "OSError" in line and "11_after_commit.json" in line and HOLD in line
         and not (sb["E"] / "STOP.json").exists() and not (sb["R"] / "11_after_commit.json").exists()
         and resets == [] and L.git(repo, "rev-parse", "HEAD") == sb["head0"] and _index_sha(sb) == idx0,
         f"rc={rc} new={new[:12]} kind={kind!r} resets={resets[:1]} line={line[:400]!r} err_tail={err[-300:]!r}")


@ids("T113")
def t_gap_head_branch_after_publish():
    """시험 빈틈 (주 세션 검토 · 코드 고침 없음): 게시됨 · HEAD = 새 커밋인데 HEAD 의 가지 ≠ 묶은 가지 — update-ref (진짜) 바로 뒤 새 커밋에 새 가지를 만들고
    HEAD 를 그리로 (symbolic-ref). T105 는 HEAD 를 update-ref 앞에 바꿔 HEAD ≠ 새 커밋 쪽만 본다 — 이 사례는 조건의 'HEAD 의 가지' 쪽만 참인 자리."""
    sb = sb_new("t113")
    repo, gp = sb["repo"], _gp(sb)
    br = L.git(repo, "symbolic-ref", "HEAD")
    L.fake_bin(sb, git_body=(f"case \"$*\" in\n  *\" update-ref \"*)\n    /usr/bin/git \"$@\" || exit $?\n"
                             f"    {gp} branch sideY && {gp} symbolic-ref HEAD refs/heads/sideY; exit 0 ;;\nesac\n"))
    idx0 = _index_sha(sb)
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    pc = c.get("publish_check") or {}
    new = c.get("new_sha")
    resets = [ln for ln in L.git_log_lines(sb) if " reset " in f" {ln} "]
    reason = stop.get("reason", "")
    side = L.git(repo, "rev-parse", "-q", "--verify", "refs/heads/sideY", check=False)
    case("T113 (시험 빈틈 · 대조) 게시됨 · HEAD = 새 커밋 · HEAD 의 가지 = 새로 만든 sideY (≠ 묶은 가지) → reset 0 · 기본 index 바이트 그대로 · 첫 원인 S10 "
         "'게시됐지만' · 'HEAD 의 가지' · 'reset 0' (새 sha) · publish_check (head_value = 새 커밋 · head_symbolic = sideY) · ok 아님 · rc 1",
         rc == 1 and bool(new) and L.git(repo, "rev-parse", br) == new and side == new and L.git(repo, "symbolic-ref", "HEAD") == "refs/heads/sideY"
         and c.get("publish_state") == "게시됨" and c.get("new_commit") is True and pc.get("head_value") == new
         and pc.get("head_symbolic") == "refs/heads/sideY" and resets == [] and _index_sha(sb) == idx0 and stop.get("step") == "S10"
         and "게시됐지만" in reason and "HEAD 의 가지" in reason and "reset 0" in reason and new in reason and after.get("ok") is False and HOLD in reason,
         f"rc={rc} stop={stop} pc={pc} resets={resets[:1]} side={side[:12]}")


@ids("T114")
def t_gap_observe_timeout():
    """시험 빈틈 (주 세션 검토 · 코드 고침 없음): 관측 (`diff --cached` · 맞춤 뒤) 이 TimeoutExpired → 정상 아님 — real_index_staged_after null ·
    '관측하지 못함' (T84 는 rc 1 쪽만 본다). 감시가 reset 을 본 뒤의 diff --cached 를 돌리지 않고 TimeoutExpired 로 (부작용 0)."""
    sb = sb_new("t114")
    spy_setup(sb, oserror_args=["diff", "--cached", "--name-only"], oserror_after="reset", args_exc="timeout")
    rc, after, stop = run_full(sb)
    c = after.get("commit") or {}
    new = c.get("new_sha")
    reason = stop.get("reason", "")
    case("T114 (시험 빈틈 · 대조) 맞춤 뒤 관측이 TimeoutExpired → 정상 아님 — 첫 원인 S10 '관측하지 못함' · 'timeout' (새 sha) · real_index_staged_after "
         "null · 마지막 단계 = 관측 (rc null) · 게시됨 (HEAD = 새 커밋 · new_commit 참) · 맞춤 끝 (스테이지 0) · ok 아님 · rc 1",
         rc == 1 and bool(new) and L.git(sb["repo"], "rev-parse", "HEAD") == new and c.get("new_commit") is True and L.cached(sb) == ""
         and "real_index_staged_after" in c and c.get("real_index_staged_after") is None
         and (c.get("steps") or [])[-1:] == [["diff --cached (관측)", None]] and stop.get("step") == "S10" and "관측하지 못함" in reason
         and "timeout" in reason and new in reason and after.get("ok") is False
         and HOLD in reason and c.get("real_index_reset") is True and "real_index_e2_left" in c and c["real_index_e2_left"] is None,
         f"rc={rc} stop={stop} steps={(c.get('steps') or [])[-3:]} cached={L.cached(sb)[:80]!r}")


# ── v4 판 3 차 (2026-12-21) — 주 세션 검토 MS-4 (검토 발견 아님 · 요청 전): 묶을 작업트리 · 가지 = 계획에 글자로 고정한 승인된 대상 ──────────

MS4_KEY = "승인된 대상이 아니다"          # 실행기 checks 의 MS-4 문제 이름 (dict 키) 에 든 말 — 값 = {want, got}


def _ms4(problems) -> list:
    """문제 목록에서 MS-4 문제의 값 ({want, got}) 만 — 없으면 []."""
    return [v for p in (problems if isinstance(problems, list) else []) if isinstance(p, dict) for k, v in p.items() if MS4_KEY in str(k)]


def _lead_json(p: Path) -> dict:
    """stdout 의 앞 JSON 객체 (run 의 S0 거부는 JSON 뒤에 로그 한 줄이 붙는다) — 없거나 깨졌으면 {}."""
    try:
        v, _ = json.JSONDecoder().raw_decode(L.read_text(p))
    except ValueError:
        return {}
    return v if isinstance(v, dict) else {}


@ids("T115")
def t_ms4_other_branch():
    """MS-4 (v4 판 3 차 · 주 세션 검토): precheck 앞에 작업트리를 같은 커밋의 새 가지 sideB 로 → 하네스 precheck rc 2 · 문제 하나 = MS-4 (want 가지 =
    승인된 가지 (샌드박스의 처음 가지) · got 가지 = refs/heads/sideB · 작업트리는 같다) · 두 가지 값 그대로 · R · E2 0. 이어 하네스 run 도 S0 에서 거부
    (rc 2 · 같은 MS-4 문제 · 게시 0 — 두 가지 값 · HEAD 의 가지 · 기본 index 그대로 · R · E2 0). 앞 판 (c8ad40c9) 은 precheck rc 0 → run 이 sideB 에 게시."""
    sb = sb_new("t115")
    repo = sb["repo"]
    br0 = L.git(repo, "symbolic-ref", "HEAD")
    L.git(repo, "checkout", "-q", "-b", "sideB")          # 같은 커밋의 새 가지 (샌드박스 저장소에서만)
    side = L.git(repo, "symbolic-ref", "HEAD")
    idx0 = _index_sha(sb)
    rc_p = harness(sb, "precheck")
    pre = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    m_pre = _ms4(pre.get("problems"))
    vals_p = (L.git(repo, "rev-parse", br0), L.git(repo, "rev-parse", side))
    no_rp = not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"])
    rc_r = harness(sb, "run")
    out_r = _lead_json(sb["cfg"]["outer"] / "run" / "stdout.log")
    m_run = _ms4(out_r.get("problems"))
    vals_r = (L.git(repo, "rev-parse", br0), L.git(repo, "rev-parse", side))
    want = {"want": {"toplevel": str(repo), "branch": br0}, "got": {"toplevel": str(repo), "branch": "refs/heads/sideB"}}
    case("T115 (v4 판 3 차 · MS-4 주 세션 검토) 작업트리가 같은 커밋의 다른 가지 (sideB) → 하네스 precheck rc 2 · 문제 하나 = MS-4 (want 가지 = 승인된 가지 · "
         "got = refs/heads/sideB) · info.approved_target = 계획 값 (identity 에는 없음) · 두 가지 값 그대로 · R · E2 0 → 하네스 run 도 rc 2 (S0 · 같은 MS-4 "
         "문제) · 게시 0 (두 가지 값 · HEAD 의 가지 · 기본 index 그대로 · R · E2 0)",
         side == "refs/heads/sideB" and br0 != side and rc_p == 2 and len(pre.get("problems") or []) == 1 and m_pre == [want]
         and g(pre, "info", "approved_target") == want["want"] and "approved_target" not in (pre.get("identity") or {"approved_target": "?"})
         and vals_p == (sb["head0"], sb["head0"]) and no_rp
         and rc_r == 2 and out_r.get("stage") == "S0" and m_run == [want] and vals_r == (sb["head0"], sb["head0"])
         and L.git(repo, "symbolic-ref", "HEAD") == side and _index_sha(sb) == idx0 and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
         f"side={side} rc_p={rc_p} problems={str(pre.get('problems'))[:300]} rc_r={rc_r} stage={out_r.get('stage')} run_ms4={m_run} "
         f"vals={vals_p}/{vals_r} head0={sb['head0'][:12]} R/E={os.path.lexists(sb['R'])}/{os.path.lexists(sb['E'])}")


@ids("T116")
def t_ms4_other_toplevel():
    """MS-4 (v4 판 3 차 · 주 세션 검토): 계획의 approved_target 작업트리가 실제 저장소가 아님 (실행기를 다른 클론에 두고 부른 자리 — 계획의 repo 는 실행기
    위치에서 끌어내므로 git_target 은 통과한다) → precheck rc 2 · 문제 하나 = MS-4 (want 작업트리 = 계획 값 · got = 이 저장소 · 가지는 같다) · 쓰기 0 ·
    가지 그대로. 계획 고침 = plan.json (plan_over 와 같은 자리 · 가지 값은 샌드박스가 읽은 것 그대로 두려고 edit_plan)."""
    sb = sb_new("t116")
    repo = sb["repo"]
    br0 = L.git(repo, "symbolic-ref", "HEAD")
    elsewhere = str(sb["root"] / "approved_clone")
    L.edit_plan(sb, lambda p: p["approved_target"].update(toplevel=elsewhere))
    rc_p = harness(sb, "precheck")
    pre = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    want = {"want": {"toplevel": elsewhere, "branch": br0}, "got": {"toplevel": str(repo), "branch": br0}}
    case("T116 (v4 판 3 차 · MS-4 주 세션 검토) 계획의 approved_target 작업트리 ≠ 실제 저장소 → precheck rc 2 · 문제 하나 = MS-4 (want 작업트리 = 계획 값 · "
         "got = 이 저장소 · 가지 같음) · info.approved_target = 계획 값 · 가지 그대로 · R · E2 0",
         rc_p == 2 and len(pre.get("problems") or []) == 1 and _ms4(pre.get("problems")) == [want] and g(pre, "info", "approved_target") == want["want"]
         and L.git(repo, "rev-parse", br0) == sb["head0"] and L.git(repo, "symbolic-ref", "HEAD") == br0
         and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
         f"rc_p={rc_p} problems={str(pre.get('problems'))[:300]} info_at={g(pre, 'info', 'approved_target')}")


@ids("T117")
def t_ms4_unreadable_branch():
    """MS-4 (v4 판 3 차 · 주 세션 검토 · 하위 작업이 더한 사례 — README §4-3): 못 읽은 값도 승인된 대상과 다름 — 같은 커밋에서 HEAD 를 떨어뜨림 (묶을 가지를
    못 읽음 · bound_branch = None) → precheck rc 2 · 문제 둘 = CF-B1 ('refs/heads/ 가지를 가리키지 않는다') + MS-4 (want 가지 = 승인된 가지 · got 가지 =
    None · 작업트리 같음) · 가지 · HEAD 값 그대로 · R · E2 0. (못 읽은 값을 건너뛰는 비교는 이 사례에서 MS-4 문제를 내지 않는다 — 변이 G13.)"""
    sb = sb_new("t117")
    repo = sb["repo"]
    br0 = L.git(repo, "symbolic-ref", "HEAD")
    L.git(repo, "checkout", "-q", "--detach")            # 같은 커밋 · 떨어진 HEAD (샌드박스 저장소에서만)
    rc_p = harness(sb, "precheck")
    pre = L.jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    probs = pre.get("problems") or []
    want = {"want": {"toplevel": str(repo), "branch": br0}, "got": {"toplevel": str(repo), "branch": None}}
    case("T117 (v4 판 3 차 · MS-4 주 세션 검토) 못 읽은 가지 (같은 커밋 · 떨어진 HEAD) 도 승인된 대상과 다름 → precheck rc 2 · 문제 둘 = CF-B1 (refs/heads/ "
         "가지 아님) + MS-4 (want 가지 = 승인된 가지 · got 가지 null · 작업트리 같음) · 가지 · HEAD 그대로 · R · E2 0",
         rc_p == 2 and len(probs) == 2 and _ms4(probs) == [want] and any("refs/heads/ 가지를 가리키지 않는다" in str(p) for p in probs)
         and L.git(repo, "rev-parse", br0) == sb["head0"] and L.git(repo, "rev-parse", "HEAD") == sb["head0"]
         and L.git(repo, "symbolic-ref", "-q", "HEAD", check=False) == "" and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
         f"rc_p={rc_p} problems={str(probs)[:400]}")


@ids("T118")
def t_gap_identity_branch_record():
    """시험 빈틈 (v4 판 3 차 · 하위 작업이 더함 · 코드 고침 없음 — 변이 F02): MS-4 뒤에는 precheck 뒤 다른 가지로 바꾸면 S0 의 MS-4 대조가 먼저 거부해
    R4-B1d 로는 'S0 의 identity 대조가 가지를 본다' 를 따로 볼 수 없다 (F02 를 켜도 R4-B1d 는 MS-4 로 PASS). 이 사례는 저장소를 승인된 가지에 그대로
    두고 (MS-4 통과) precheck 기록 stdout.log 의 identity.branch 만 다른 가지 이름으로 바꾼다 — 바깥 반환의 stdout 크기 · sha 도 새 바이트에 맞춰 기록은
    앞뒤가 맞는다 (CE-B3 의 다른 대조는 통과 · T73 의 꼴). → run 은 S0 에서 rc 2 · 문제 하나 = 'precheck 의 요청 · 승인 identity 가 지금과 다르다'
    (precheck = 바꾼 가지 · now = 지금 identity = 바꾸기 전 precheck 값) · MS-4 문제 0 · 게시 0 (가지 · HEAD · 기본 index 그대로 · R · E2 0).
    앞 판 (c8ad40c9) 에도 있던 대조라 거기서도 PASS (대조)."""
    sb = sb_new("t118")
    repo = sb["repo"]
    br0 = L.git(repo, "symbolic-ref", "HEAD")
    idx0 = _index_sha(sb)
    rc_p = harness(sb, "precheck")
    pdir = sb["cfg"]["outer"] / "precheck"
    out_p = L.jload(pdir / "stdout.log") or {}
    ident_p = dict(out_p.get("identity") or {})
    forged = "refs/heads/sideB"
    setup = rc_p == 0 and out_p.get("problems") == [] and ident_p.get("branch") == br0 and br0 != forged
    if setup:
        b = (json.dumps(dict(out_p, identity=dict(ident_p, branch=forged)), ensure_ascii=False, indent=1) + "\n").encode("utf-8")
        (pdir / "stdout.log").write_bytes(b)
        r = L.jload(pdir / "outer_return.json") or {}
        r["stdout"] = dict(r.get("stdout") or {}, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
        (pdir / "outer_return.json").write_text(json.dumps(r, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    rc_r = harness(sb, "run") if setup else None
    out_r = _lead_json(sb["cfg"]["outer"] / "run" / "stdout.log") if setup else {}
    probs = out_r.get("problems") or []
    idp = [v for p in probs if isinstance(p, dict) for k, v in p.items() if "identity 가 지금과 다르다" in str(k)]
    want = {"precheck": dict(ident_p, branch=forged), "now": ident_p}
    case("T118 (v4 판 3 차 · 시험 빈틈 — MS-4 가 R4-B1d 를 가림 · 변이 F02) 저장소는 승인된 가지 그대로 · precheck 기록의 identity.branch 만 다른 이름 "
         "(바깥 반환의 stdout 크기 · sha 도 맞춤) → run rc 2 (S0) · 문제 하나 = identity 다름 (precheck = 바꾼 가지 · now = 바꾸기 전 값) · MS-4 문제 0 · "
         "게시 0 (가지 · HEAD · 기본 index 그대로 · R · E2 0)",
         setup and rc_r == 2 and out_r.get("stage") == "S0" and len(probs) == 1 and idp == [want] and _ms4(probs) == []
         and L.git(repo, "rev-parse", br0) == sb["head0"] and L.git(repo, "symbolic-ref", "HEAD") == br0 and _index_sha(sb) == idx0
         and not os.path.lexists(sb["R"]) and not os.path.lexists(sb["E"]),
         f"setup={setup} rc_p={rc_p} rc_r={rc_r} stage={out_r.get('stage')} n={len(probs)} idp_ok={idp == [want]} ms4={_ms4(probs)} "
         f"problems={str(probs)[:300]} R/E={os.path.lexists(sb['R'])}/{os.path.lexists(sb['E'])}")


# ── v5 판 (2026-12-22 · 원장 §197 · §198 · CG-B1 · B2 · IF1 + 주 세션이 더한 것) — RP5 밖의 단위 시험 · 대조 ────────────────────────────
# RED: 같은 시나리오의 RED 는 repro_v5_findings.py (red_repro_v4.*) 가 맡는다. 이 사례들은 v5 에서 새로 생긴 장치를 하나씩 겨눈다 (변이 증명이 실제로 잡는지 본다).

TRACE_NAMES = ("GIT_TRACE", "GIT_TRACE_SETUP", "GIT_TRACE_PERFORMANCE", "GIT_TRACE_REFS", "GIT_TRACE_PACK_ACCESS", "GIT_TRACE_SHALLOW",
               "GIT_TRACE_PACKET", "GIT_TRACE_PACKFILE", "GIT_TRACE_CURL", "GIT_TRACE_FSMONITOR", "GIT_TRACE2", "GIT_TRACE2_EVENT", "GIT_TRACE2_PERF")
REFUSED_NAMES = (*TRACE_NAMES, *L.REDIRECT_VARS, "GIT_CONFIG", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_PARAMETERS",
                 "GIT_EXTERNAL_DIFF", "GIT_SSH", "GIT_SSH_COMMAND", "GIT_PAGER", "GIT_EXEC_PATH", "GIT_ATTR_SOURCE", "GIT_REPLACE_REF_BASE",
                 "GIT_NO_REPLACE_OBJECTS", "GIT_GRAFT_FILE", "GIT_SHALLOW_FILE", "GIT_AUTHOR_NAME", "GIT_COMMITTER_DATE", "GIT_OPTIONAL_LOCKS",
                 "GIT_CURL_VERBOSE", "GIT_", "GIT_CONFIG_KEY_", "GIT_CONFIG_KEY_0x", "GIT_CONFIG_KEY_-1", "GIT_CONFIG_VALUE_", "GIT_CONFIG_KEY_\u0663",
                 "GIT_CONFIG_KEY_0\n", "GIT_CONFIG_VALUE_0x", "GIT_CONFIG_VALUE_0\n", "GIT_CONFIG_COUNT_0", "GIT_SOME_FUTURE_NAME", "GIT_\ud55c\uae00")
PASSED_KEYS = ("credential.interactive", "Credential.Interactive", "url.https://example.invalid/.insteadOf", "URL.https://u@example.invalid/a b/.INSTEADOF")
REFUSED_KEYS = ("", "trace2.eventtarget", "core.hookspath", "core.fsmonitor", "include.path", "credential.helper", "url..insteadof",
                "url.https://example.invalid/.pushinsteadof", "credential.https://example.invalid.interactive", "credential.interactive\n",
                "url.https://example.invalid/\nx.insteadof", "xcredential.interactive", "credentialXinteractive", "url.x.insteadof.y",
                "credent\u0131al.interactive", "url.x.in\u017fteadof")               # 대소문자만 같은 ASCII 밖 글자 (터키어 ı · 긴 s) 는 같은 이름이 아니다


def drop_unknown_git_env() -> list:
    """시험 프로세스의 env 에서 허용 목록 밖의 GIT_* 를 뺀다 (이름만 돌려줌) — 부른 셸이 달라도 판정이 같게."""
    names = sorted(k for k in os.environ if k.startswith("GIT_") and k not in KNOWN_V5 and not k.startswith(("GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")))
    for k in names:
        os.environ.pop(k)
    return names


def _env_rule(tid: str, rel: str) -> None:
    m = L.load(CTX["code"] / rel, f"env_rule_{tid}")
    f = getattr(m, "foreign_git_env", None)

    def table() -> dict:
        bad = {}
        for n in REFUSED_NAMES:
            v = "credential.interactive" if n.startswith("GIT_CONFIG_KEY_") else "secret-value"       # 이름의 꼴만으로 막아야 한다 (키 내용이 허용돼도)
            if f({"PATH": "/x", n: v}) != [ascii(n)[1:-1]]:
                bad[ascii(n)] = f({n: v})
        for k in REFUSED_KEYS:
            if f({"GIT_CONFIG_KEY_7": k, "GIT_CONFIG_VALUE_7": "v"}) != ["GIT_CONFIG_KEY_7"]:
                bad[f"key {k!r}"] = f({"GIT_CONFIG_KEY_7": k})
        ok_env = {**{n: "v" for n in KNOWN_V5}, **{f"GIT_CONFIG_KEY_{i}": k for i, k in enumerate(PASSED_KEYS)},
                  **{f"GIT_CONFIG_VALUE_{i}": "core.hookspath=/x" for i in range(4)}, "GITHUB_TOKEN": "x", "GITX": "x", "git_trace": "x", "XGIT_TRACE": "x"}
        if f(ok_env) != []:
            bad["허용"] = f(ok_env)
        many = f({**ok_env, "GIT_TRACE": "a", "GIT_DIR": "b", "GIT_CONFIG_KEY_2": "include.path"})
        if many != ["GIT_CONFIG_KEY_2", "GIT_DIR", "GIT_TRACE"]:
            bad["여럿"] = many
        return bad
    bad, exc = _try(table)
    case(f"{tid} (v5 · CG-B1 단위 · {'실행기' if rel == L.NEW_RUN else '하네스'}) git env 허용 목록 — 추적 13 · 재지정 7 · 그 밖 · 앞으로 생길 이름 ({len(REFUSED_NAMES)}) "
         f"은 이름만 돌려주고 막음 · 주입한 설정 키는 허용 둘의 꼴 ({len(PASSED_KEYS)}) 만 통과 · 나머지 ({len(REFUSED_KEYS)}) 는 키 칸 이름으로 막음 · GIT_ 로 시작하지 "
         "않는 이름은 보지 않음 · 정렬", exc is None and bad == {}, f"예외 {exc}" if exc else str(bad)[:500])


@ids("T119a")
def t_v5_env_rule_runner():
    _env_rule("T119a", L.NEW_RUN)


@ids("T119b")
def t_v5_env_rule_harness():
    _env_rule("T119b", L.NEW_HAR)


def _after_flags(a: list) -> list:
    """git 인자에서 -C <저장소> 와 그 뒤의 고정 인자 (--no-… · -c x=y) 를 건너뛴 나머지 (하위 명령부터)."""
    i = 2
    while i < len(a) and (a[i] == "-c" or a[i].startswith("--")):
        i += 2 if a[i] == "-c" else 1
    return a[i:]


@ids("T120a", "T120b")
def t_v5_git_table():
    """실행기의 git 호출 전부 (precheck + run) 를 가짜 git 이 받은 인자 · env 그대로 적어 고정 표와 견준다."""
    sb = sb_new("t120")
    log, other = sb["root"] / "t120.env", sb["root"] / "t120_tmp"
    other.mkdir()
    L.fake_bin(sb, git_body=(f"{{ printf 'CALL'; for a; do printf '\\037%s' \"$a\"; done; printf '\\n'; env | grep -E '^(GIT_|TMPDIR=)' | LC_ALL=C sort; }} >> '{log}'\n"))
    env = dict(RP5.NORMAL_ENV, TMPDIR=str(other))
    rc_p = L.harness(CTX["H"], sb, "precheck", env=env)
    n_pre = L.read_text(log).count("CALL")
    rc = L.harness(CTX["H"], sb, "run", env=env)
    calls = []
    for blk in L.read_text(log).split("CALL\x1f")[1:]:
        head, _, rest = blk.partition("\n")
        calls.append((head.split("\x1f"), dict(ln.split("=", 1) for ln in rest.splitlines() if "=" in ln)))
    want_head = ["-C", str(sb["repo"]), *FLAGS_V5]
    bad_flags = [c[0][:20] for c in calls if c[0][:len(want_head)] != want_head]
    case("T120a (v5 · CG-B1 · B2) precheck + run 의 실행기 git 호출이 모두 (60 넘게) 같은 고정 인자로 시작 — 잠금 없음 · 원본 객체 · 훅 · fsmonitor · 사용자 속성 · 무시 "
         "목록 · 서명 확인 끔 · 상태 비교 꼴 고정", rc_p == 0 and rc == 0 and n_pre >= 15 and len(calls) >= 60 and bad_flags == [],
         f"rc={rc_p}/{rc} precheck={n_pre} 전체={len(calls)} 다름={str(bad_flags[:2])[:400]}")
    iso, users, bad_env = [], [], []
    for a, e in calls:
        a = _after_flags(a) or ["?"]
        want = {**ENV_V5, "TMPDIR": str(other)}
        if a[:1] in (["commit-tree"], ["update-ref"]) or a == ["config", "--bool", "commit.gpgsign"]:
            users.append(a[0])
            want["TMPDIR"] = str(sb["R"] / "tmp")
        else:
            want.update(CLOSED_V5)
        if "GIT_INDEX_FILE" in e:
            iso.append(a[0])
            want["GIT_INDEX_FILE"] = str(sb["R"] / "tmp" / "s10_index")
        if e != want:
            bad_env.append((a[:3], {k: (e.get(k), want.get(k)) for k in set(e) | set(want) if e.get(k) != want.get(k)}))
    case("T120b (v5 · CG-B1) 같은 호출들이 받은 GIT_* · TMPDIR 이 고정 표와 같음 — 물려받은 GIT_* 0 (허용된 이름도) · 추적 셋 끔 · 자동 내려받기 끔 · 시스템 · 사용자 "
         "설정 닫음 · 셋 (config commit.gpgsign · commit-tree · update-ref) 만 사용자 설정을 열고 TMPDIR = R/tmp · GIT_INDEX_FILE 은 격리 index 다섯만",
         calls != [] and bad_env == [] and users == ["config", "commit-tree", "update-ref"]
         and iso == ["read-tree", "add", "ls-files", "diff", "write-tree"], f"users={users} iso={iso} bad={str(bad_env[:3])[:500]}")


@ids("T121")
def t_v5_publish_text():
    """게시 상태 문구 — 게시 상태 넷 × 맞춤 명령 셋 × 관측 셋. '맞춤 끝남' 은 (명령 참 · 관측 0) 한 자리에서만."""
    rmod = L.load(CTX["code"] / L.NEW_RUN, "runner_texts")

    class R:
        plan = {"E_rel": L.E_NEW}
    seen, bad = {}, []

    def table():
        for state in (None, "게시 0", "미상", "게시됨"):
            for reset in (None, True, False):
                for left in (None, 0, 3):
                    r = R()
                    r.published = state and {"state": state, "sha": "a" * 40, "branch": "refs/heads/x", "branch_value": None}
                    r.index_reset, r.index_e2_left = reset, left
                    x = rmod.publish_text(r)
                    seen[(state, reset, left)] = x
                    if ("맞춤 끝남" in x) != ((state, reset, left) == ("게시됨", True, 0)):
                        bad.append(((state, reset, left), x[:160]))
                    for f in (lambda: rmod.rc3_message(r, OSError(5, "x")), lambda: rmod.s10_write_message(r, OSError(28, "x"))):
                        if x not in f() or HOLD not in f():
                            bad.append(((state, reset, left), "줄에 상태 · push 보류가 없음"))
        for key, words in {("게시됨", True, None): ("관측하지 못함", "끝난 것으로 보지 않는다", "git diff --cached --"),
                           ("게시됨", True, 3): ("E2 차이 3 건", "끝난 것으로 보지 않는다", "git diff --cached --"),
                           ("게시됨", False, None): ("실패", "git reset -q HEAD --"), ("게시됨", None, None): ("하지 않음", "손으로 확인"),
                           ("미상", None, None): ("알 수 없다", "맞추지 않았다", "손으로 확인")}.items():
            if not all(w in seen[key] for w in words):
                bad.append((key, seen[key][:200]))
    _, exc = _try(table)
    case("T121 (v5 · CG-IF1 단위) 게시 상태 문구 36 조합 — '맞춤 끝남' 은 게시됨 · 맞춤 명령 rc 0 · 관측한 E2 차이 0 한 자리에서만 · 관측 못 함 · 차이 남음은 '끝난 것으로 "
         "보지 않는다' + 확인 명령 · rc 3 줄 · 기록 쓰기 실패 줄은 늘 상태 + push 보류", exc is None and bad == [] and len(seen) == 36,
         f"예외 {exc}" if exc else str(bad[:3])[:600])


def _harness_write_raises(sb, mode: str, exc: BaseException):
    """하네스의 바깥 기록 쓰기 (outer_return.json) 가 exc 를 던지게 하고 부른다 → rc 또는 '예외 <형>'."""
    H = CTX["H"]
    real = H.write_new

    def boom(dir_fd, name, data):
        if name == "outer_return.json":
            raise exc
        return real(dir_fd, name, data)
    H.write_new = boom
    try:
        return L.harness(H, sb, mode)
    except BaseException as e:            # noqa: BLE001 — 끊김 (KeyboardInterrupt) 을 흉내 낸 것도 여기서 받는다
        return f"예외 {type(e).__name__}"
    finally:
        H.write_new = real


@ids("T127")
def t_v5_reset_fail_and_write_fail():
    """맞춤 명령 실패 + 11_after_commit.json 쓰기 실패 — 남는 것은 stderr 한 줄과 STOP.json 뿐이라, 그 줄이 '실패' 와 손 맞춤 명령을 적어야 한다 ('하지 않음' 이 아니다)."""
    sb = sb_new("t127")
    d = L.fake_bin(sb, git_body="case \"$*\" in\n  *\" reset -q \"*) echo 'fatal: simulated reset' >&2; exit 1 ;;\nesac\n")
    (sb["root"] / "run_wrapper.py").write_text(L.wrapper(L.path_pre(d) + open_fail_pre("11_after_commit.json")), encoding="utf-8")
    harness(sb, "precheck")
    rc = harness(sb, "run")
    line = ms3_line(L.read_text(sb["cfg"]["outer"] / "run" / "stderr.log"))
    new = L.git(sb["repo"], "rev-parse", "HEAD")
    case("T127 (v5 · CG-IF1) 게시 뒤 맞춤 명령 실패 + 11_after_commit.json 쓰기 실패 → rc 1 · stderr 한 줄 = 게시됐다 · '맞춤 실패' · 손 맞춤 명령 (git reset -q HEAD "
         "-- E2) · push 보류 · '하지 않음' · '끝남' 이 아님",
         rc == 1 and new != sb["head0"] and new in line and "게시됐다" in line and f"맞춤 실패 — 손으로 (HEAD = 그 커밋 · 가지를 확인한 뒤): git reset -q HEAD -- {L.E_NEW}" in line
         and HOLD in line and "하지 않음" not in line and "맞춤 끝남" not in line and not (sb["R"] / "11_after_commit.json").exists(),
         f"rc={rc} 게시={new != sb['head0']} line={line[:420]!r}")


@ids("T122a")
def t_v5_guide_before_write():
    sb = sb_new("t122a", fake_runner="import time\ntime.sleep(60)\n", harness_limit=1.5)
    L.pre_outer(sb)
    rc = _harness_write_raises(sb, "run", KeyboardInterrupt())
    err = sb.get("harness_stderr", "")
    case("T122a (v5 · CG-IF1) 상한에서 끊긴 run 의 바깥 기록을 쓰는 도중 하네스까지 끊김 → 손 확인 안내 (push 보류) 는 그 쓰기보다 먼저 나가 stderr 에 이미 있음",
         rc == "예외 KeyboardInterrupt" and "손으로" in err and HOLD in err and "rc 124" in err, f"rc={rc} stderr={err[-300:]!r}")


@ids("T122b")
def t_v5_precheck_outer_fail():
    sb = sb_new("t122b", fake_runner="print('fake ok')\n")
    rc = _harness_write_raises(sb, "precheck", OSError(28, "No space left on device"))
    err = sb.get("harness_stderr", "")
    case("T122b (v5 · CG-IF1) precheck 의 바깥 기록 쓰기 실패 → rc 1 (0 아님) · 사유 한 줄 · 게시가 없는 모드라 손 확인 안내는 없음",
         rc == 1 and "outer_return.json" in err and "No space left" in err and "손으로" not in err, f"rc={rc} stderr={err[-300:]!r}")


@ids("T122c")
def t_v5_rc_kept():
    sb = sb_new("t122c", fake_runner="import os, sys\nos.unlink(os.readlink('/proc/self/fd/2'))\nsys.exit(2)\n")
    L.pre_outer(sb)
    rc = L.harness(CTX["H"], sb, "run")
    o = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    case("T122c (v5 · CG-IF1) 실행기 rc 2 + stderr.log 해시 누락 → rc 2 그대로 (1 로 덮지 않음) · log_hash_missing [stderr.log] · 손 확인 안내 있음",
         rc == 2 and o.get("rc") == 2 and o.get("log_hash_missing") == ["stderr.log"] and HOLD in str(o.get("manual_check")),
         f"rc={rc} 기록={o.get('rc')} 누락={o.get('log_hash_missing')} 안내={str(o.get('manual_check'))[:80]!r}")


@ids("T122d")
def t_v5_broken_stderr():
    """안내를 기록보다 먼저 내므로, 안내를 낼 곳 (stderr) 이 끊겨 있어도 바깥 기록은 쓰고 rc 도 그대로여야 한다."""
    import io

    class Broken(io.StringIO):
        def write(self, s):
            raise BrokenPipeError(32, "Broken pipe")
    sb = sb_new("t122d", fake_runner="import time\ntime.sleep(60)\n", harness_limit=1.5)
    L.pre_outer(sb)
    real = L.io.StringIO                                  # sandbox_lib.harness 가 stderr 를 받는 그릇만 '쓰면 던지는' 것으로 (stdout 은 그대로)
    made = []

    def pick(*a):
        made.append(1)
        return Broken() if len(made) == 1 else real(*a)
    L.io.StringIO = pick
    try:
        rc, exc = _try(L.harness, CTX["H"], sb, "run")
    finally:
        L.io.StringIO = real
    o = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
    case("T122d (v5 · CG-IF1) 상한에서 끊긴 run · stderr 도 끊김 (쓰면 BrokenPipeError) → 안내는 잃어도 바깥 기록은 남음 (rc 124 · manual_check 에 안내 · push 보류) · "
         "하네스 rc 124 그대로", exc is None and rc == 124 and o.get("rc") == 124 and HOLD in str(o.get("manual_check")),
         f"rc={rc} 예외={exc} 기록 rc={o.get('rc')} 안내={str(o.get('manual_check'))[:60]!r}")


@ids("T122e")
def t_v5_manual_for_every_bad_rc():
    """run 의 rc 0 · 2 밖의 모든 끝에 하네스 안내 — 실행기가 제 stderr 줄을 못 썼을 수 있어서 (디스크 가득). rc 2 (시작 전 거부) 에는 없다."""
    res = {}
    for code in (1, 2, 3, 120):
        sb = sb_new("t122e", fake_runner=f"import sys\nsys.exit({code})\n")
        L.pre_outer(sb)
        rc = L.harness(CTX["H"], sb, "run")
        o = L.jload(sb["cfg"]["outer"] / "run" / "outer_return.json") or {}
        res[code] = (rc == code, HOLD in str(o.get("manual_check")), HOLD in sb.get("harness_stderr", ""), "manual_check" in o)
    case("T122e (v5 · CG-IF1) run 의 실행기 rc 1 · 3 · 그 밖 (120) → 하네스 기록 · stderr 에 손 확인 안내 (push 보류) · rc 2 (시작 전 거부 — 게시 없음) 에는 없음 · rc 는 "
         "그대로", res == {1: (True, True, True, True), 2: (True, False, False, True), 3: (True, True, True, True), 120: (True, True, True, True)}, str(res))


@ids("T123a")
def t_v5_own_config_include():
    sb = sb_new("t123a")
    mark = sb["root"] / "ran"
    (sb["root"] / "more.cfg").write_text(f"[filter \"Zz.q\"]\n\tclean = \"echo ran >> '{mark}'; cat\"\n", encoding="utf-8")
    L.git(sb["repo"], "config", "include.path", str(sb["root"] / "more.cfg"))
    (sb["repo"] / ".git/info").mkdir(exist_ok=True)
    (sb["repo"] / ".git/info/attributes").write_text("* filter=Zz.q\n", encoding="utf-8")
    os.utime(sb["repo"] / "bms-balancing/docs/LEDGER.md", (1, 1))
    rc = harness(sb, "precheck")
    probs = str(L.precheck_problems(sb))
    case("T123a (v5 · 주 세션이 더함) 저장소 설정이 끌어온 (include) 파일의 필터도 이름으로 거부 (rc 2 · 이름의 대소문자 · 점 그대로) · 그 필터는 돌지 않음",
         rc == 2 and "filter.Zz.q.clean" in probs and not mark.exists(), f"rc={rc} ran={mark.exists()} problems={probs[:300]}")


@ids("T123b")
def t_v5_own_config_harmless():
    """(대조) 실행기의 git 이 돌리지 않는 드라이버 칸 (smudge · 바깥 diff 명령 · 이름 꼴 · 병합 …) 은 시작을 막지 않고, 실제로도 돌지 않는다."""
    sb = sb_new("t123b")
    mark = sb["root"] / "ran"
    prog = RP5.script(sb["root"] / "prog.sh", f"echo \"$0 $*\" >> '{mark}'\ncat\n")
    for k, v in (("filter.zz.smudge", prog), ("diff.zz.command", prog), ("diff.zz.xfuncname", "^x"), ("diff.external", prog), ("merge.zz.driver", prog),
                 ("core.pager", prog), ("core.editor", prog), ("alias.status", f"!{prog}"), ("filter.zz.required", "false")):
        L.git(sb["repo"], "config", k, str(v))
    (sb["repo"] / ".git/info").mkdir(exist_ok=True)
    (sb["repo"] / ".git/info/attributes").write_text("* filter=zz diff=zz merge=zz\n", encoding="utf-8")
    os.utime(sb["repo"] / "bms-balancing/docs/LEDGER.md", (1, 1))
    rc, after, stop = run_full(sb)
    case("T123b (v5 · 대조) 저장소 설정에 실행기의 git 이 부르지 않는 칸 (smudge · 바깥 diff · 병합 · 페이저 · 편집기 · 별칭) 만 있으면 정상 (rc 0 · ok · 커밋 1) · 그 "
         "프로그램은 한 번도 돌지 않음", rc == 0 and after.get("ok") is True and L.n_commits(sb) == 1 and not mark.exists(),
         f"rc={rc} ran={L.read_text(mark)[:200]!r} stop={stop} problems={str(L.precheck_problems(sb))[:200]}")


def _git_subs(sb) -> list:
    """가짜 git 의 기록에서 하위 명령만 (고정 인자를 건너뛴다)."""
    return [(_after_flags(ln.split()) or ["?"])[0] for ln in L.git_log_lines(sb)]


@ids("T124a")
def t_v5_config_read_fail():
    sb = sb_new("t124a")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" config --name-only --list -z\") echo 'fatal: simulated' >&2; exit 1 ;;\nesac\n")
    rc = harness(sb, "precheck")
    subs = _git_subs(sb)
    case("T124a (v5 · 주 세션이 더함) 저장소 설정을 읽지 못함 → precheck 거부 (rc 2 · 문제에 config --list) · 그 뒤의 git (status · log · diff) 은 부르지 않음",
         rc == 2 and "config --list" in str(L.precheck_problems(sb)) and subs[-1:] == ["config"] and not {"status", "log", "diff"} & set(subs),
         f"rc={rc} subs={subs} problems={str(L.precheck_problems(sb))[:200]}")


@ids("T124c")
def t_v5_index_list_fail():
    sb = sb_new("t124c")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" ls-files -s -v -z\") echo 'fatal: simulated' >&2; exit 1 ;;\nesac\n")
    rc = harness(sb, "precheck")
    subs = _git_subs(sb)
    case("T124c (v5 · 주 세션이 더함) index 목록 (서브모듈 · 숨김 표시) 을 읽지 못함 → 없는 것으로 보지 않고 거부 (rc 2 · 문제에 ls-files) · 그 뒤의 git (status · log · "
         "diff) 은 부르지 않음", rc == 2 and "ls-files -s -v" in str(L.precheck_problems(sb)) and subs[-1:] == ["ls-files"] and not {"status", "log", "diff"} & set(subs),
         f"rc={rc} subs={subs} problems={str(L.precheck_problems(sb))[:200]}")


@ids("T124b")
def t_v5_replace_read_fail():
    sb = sb_new("t124b")
    L.fake_bin(sb, git_body="case \"$*\" in\n  *\" for-each-ref \"*) echo 'fatal: simulated' >&2; exit 1 ;;\nesac\n")
    rc = harness(sb, "precheck")
    probs = L.precheck_problems(sb)
    case("T124b (v5 · CG-B2) 대체 ref 목록을 읽지 못함 (rc 1) → 없는 것으로 보지 않고 거부 (rc 2 · 문제 하나 = for-each-ref)",
         rc == 2 and len(probs) == 1 and "for-each-ref refs/replace/" in str(probs), f"rc={rc} problems={str(probs)[:300]}")


@ids("T125")
def t_v5_only_signer():
    """실행 · 출력 설정을 모두 켜고 서명까지 켠 사용자 설정 → 바깥 프로그램은 서명 도구 한 번뿐 · 이름은 사용자 설정의 것 (저장소에 이름 없음)."""
    sb = sb_new("t125")
    env, marks = RP5._all_on(CTX, sb)
    calls = sb["root"] / "signer_calls"
    signer = RP5.script(sb["root"] / "signer.sh", f"echo \"$*\" >> '{calls}'\ncat > /dev/null\n"
                        "printf -- '-----BEGIN PGP SIGNATURE-----\\n\\nZmFrZQ==\\n-----END PGP SIGNATURE-----\\n'\necho '[GNUPG:] SIG_CREATED x' >&2\n")
    with open(sb["root"] / "home" / ".gitconfig", "a", encoding="utf-8") as f:
        f.write(f"[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = {signer}\n[user]\n\tname = From Home\n\temail = home@example.invalid\n\tsigningkey = x\n")
    for k in ("commit.gpgsign", "user.name", "user.email"):
        L.git(sb["repo"], "config", "--unset", k)
    rc_p = L.harness(CTX["H"], sb, "precheck", env=env)
    rc = L.harness(CTX["H"], sb, "run", env=env)
    c = (L.jload(sb["R"] / "11_after_commit.json") or {}).get("commit") or {}
    obj = L.git(sb["repo"], "cat-file", "-p", "HEAD")
    reflog = L.read_text(sb["repo"] / ".git/logs" / L.git(sb["repo"], "symbolic-ref", "HEAD")).splitlines()
    who = "From Home <home@example.invalid>"
    n = L.read_text(calls).splitlines()
    case("T125 (v5 · CG-B1) 실행 · 출력 설정을 모두 켠 사용자 설정 + 서명 켬 → run rc 0 · 돌아간 바깥 프로그램 = 서명 도구 한 번 (서명 확인 0) · 다른 표지 0 · 커밋에 서명 · "
         "만든이 · ref 기록의 이름 = 사용자 설정의 것",
         rc_p == 0 and rc == 0 and len(n) == 1 and "--verify" not in n[0] and [p.name for p in marks.iterdir()] == [] and c.get("signed") is True
         and "gpgsig -----BEGIN PGP SIGNATURE-----" in obj and f"author {who}" in obj and f"committer {who}" in obj and reflog[-1:] != [] and who in reflog[-1],
         f"rc={rc_p}/{rc} signer={n} ran={sorted(p.name for p in marks.iterdir())} reflog={reflog[-1:]} problems={str(L.precheck_problems(sb))[:200]}")


@ids("T126")
def t_v5_graft_during_run():
    """(대조) 실행 중 (S0 뒤) 접붙임 파일이 생겨 HEAD 의 부모가 달리 읽혀도 S10 은 커밋 두 개의 내용만 견주므로 게시는 그대로다."""
    sb = sb_new("t126")
    h = sb["head0"]
    g0 = sb["repo"] / ".git/info/grafts"
    RP5._step(sb, "06_install_test", f"import os\nos.makedirs({str(g0.parent)!r}, exist_ok=True)\nopen({str(g0)!r}, 'w').write({h!r} + '\\n')\n")
    rc, after, stop = run_full(sb)
    planted = g0.is_file()
    if planted:
        g0.unlink()
    new = L.git(sb["repo"], "rev-parse", "HEAD")
    case("T126 (v5 · CG-B2 대조) 실행 중 접붙임 파일이 생김 (HEAD 를 부모 없는 커밋으로) → 게시 = 원래 부모 대비 정확히 E2 · 부모 = 원래 HEAD · ok · rc 0",
         planted and rc == 0 and after.get("ok") is True and new != h and RP5.true_parent(sb, new) == h
         and RP5.true_diff(sb, h, new) == RP5.e2_files(sb) != [], f"planted={planted} rc={rc} stop={stop} parent={RP5.true_parent(sb, new)[:12]}")


def repro_v5(fn):
    """repro_v5_findings.py 의 사례 (CG 재현 · RED = red_repro_v4.* · GREEN = green_repro_new.*) 를 새 대상으로 — 같은 함수 · 같은 판정."""
    def wrapped():
        fn(CTX)
    wrapped.__name__ = fn.__name__
    wrapped.ids = fn.ids
    return wrapped


def repro_v4(fn):
    """repro_v4_findings.py 의 사례 (CF 재현 · RED = red_repro_v3.* · GREEN = green_repro_new.*) 를 새 대상으로 — 같은 함수 · 같은 판정."""
    def wrapped():
        fn(CTX)
    wrapped.__name__ = fn.__name__
    wrapped.ids = fn.ids
    return wrapped


def repro(fn):
    """repro_v3_findings.py 의 사례를 새 대상으로 (같은 판정 · R-N2d 는 2026-12-16, R-N2b · R-N2d 는 2026-12-22 두 갈래 · RED 는 앞 세대의 red_repro_v3*.*)."""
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
    # v4 (2026-12-21 · §193 · §194) — CF 재현 시험 25 (repro_v4_findings.py · 새 대상 · RED = red_repro_v3.*) · 새 사례
    *[repro_v4(f) for f in RP4.TESTS],
    t_prod_v4_constants, t_v4_env_reads, t_v4_normal, t_v4_moved_before_publish, t_v4_success_old_value, t_v4_observe_fail,
    t_v4_observe_e2_left, t_v4_foreign_recorded, t_v4_rc3_after_publish0, t_v4_unknown_before_update_ref, t_v4_detached, t_v4_head_not_sha,
    t_v4_git_env_unit, t_v4_git_target_unit, t_v4_bound_branch_unit, t_v4_read_refs_unit, t_v4_du_unit, t_v4_block_unit,
    t_v4_manual_signal, t_v4_manual_125, t_v4_manual_precheck_none, t_v4_deadline_reserves, t_v4_update_ref_bytes, t_v4_reset_bytes,
    t_v4_plan_environ_redirect, t_v4_rc3_unknown_value, t_v4_switch_before_update_ref, t_v4_update_ref_oserror,
    # v4 판 2 차 (2026-12-21) — 주 세션 검토 MS-1 · MS-2 · MS-3 (검토 발견 아님 · 요청 전 · RED = red_ms_prev.*) · 시험 빈틈 둘 (대조)
    t_ms1_rename_hidden, t_ms2_worktree_before_publish, t_ms2_worktree_after_publish, t_ms2_other_store,
    t_ms3_after_write_fail, t_ms3_stop_write_fail_unknown, t_gap_head_branch_after_publish, t_gap_observe_timeout,
    # v4 판 3 차 (2026-12-21) — 주 세션 검토 MS-4 (검토 발견 아님 · 요청 전 · RED = red_ms4_prev.*) · T117 = 못 읽은 값도 다름 (하위 작업이 더함)
    t_ms4_other_branch, t_ms4_other_toplevel, t_ms4_unreadable_branch,
    # T118 = 시험 빈틈 (MS-4 가 R4-B1d 를 가림 · 변이 F02 · 코드 고침 없음 · 하위 작업이 더함 · 앞 판에서도 PASS = 대조)
    t_gap_identity_branch_record,
    # v5 (2026-12-22 · §197 · §198) — CG 재현 시험 33 (repro_v5_findings.py · 새 대상 · RED = red_repro_v4.*) · 새 사례
    *[repro_v5(f) for f in RP5.TESTS],
    t_v5_env_rule_runner, t_v5_env_rule_harness, t_v5_git_table, t_v5_publish_text, t_v5_reset_fail_and_write_fail, t_v5_guide_before_write, t_v5_precheck_outer_fail,
    t_v5_rc_kept, t_v5_broken_stderr, t_v5_manual_for_every_bad_rc, t_v5_own_config_include, t_v5_own_config_harmless, t_v5_config_read_fail, t_v5_index_list_fail,
    t_v5_replace_read_fail, t_v5_only_signer,
    t_v5_graft_during_run,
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
    ap.add_argument("--shard", default="0/1", help="k/n — 시험 함수를 n 조각으로 나눈 k 번째만 (v5 · run_parallel.py 가 n 조각을 함께 돌리고 합친다)")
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
    k, n_sh = (int(x) for x in a.shard.split("/"))
    if not 0 <= k < n_sh:
        print(f"--shard 가 바르지 않다: {a.shard}", file=sys.stderr)
        return 2
    tests = [fn for i, fn in enumerate(TESTS) if i % n_sh == k]        # 함수 단위 — 사례마다 자기 샌드박스라 서로 기대지 않는다
    ids_all = [i for fn in tests for i in getattr(fn, "ids", ())]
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
        for name in ("selftest_runner", "sandbox_lib", "repro_v3_findings", "repro_ce_findings", "repro_v4_findings", "repro_v5_findings"):
            print(f"{name}.py sha256 {L.sha(HERE / (name + '.py'))}")
        print(f"시험 프로세스에서 뺀 git env 이름 (허용 목록 밖): {drop_unknown_git_env()}")
        print(f"python {sys.version.split()[0]} · isolated {sys.flags.isolated} · dont_write_bytecode {sys.dont_write_bytecode} · salt {SALT or '-'}"
              f" · 사례 ID {len(ids_all)}" + (f" · --only {len(only)}" if only else "") + (f" · 조각 {a.shard}" if n_sh > 1 else ""))
        (tmp / "sb").mkdir()
        CTX.update({"T": "new", "ROOT": tmp / "sb", "code": code, "H": L.load(code / L.NEW_HAR, "harness_under_test"), "case": case, "salt": SALT})
        for fn in tests:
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
