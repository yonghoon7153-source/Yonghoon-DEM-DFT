"""재구축 실행기 · 하네스 샌드박스 시험의 공통 틀 (2026-12-22 · 원장 §197 · §198 — CG-B1 · B2 · IF1 정정 세대 · v5).
앞 세대 근거 폴더 (`evidence/reil_c4_env_rebuild_selftest_v4_20261221/sandbox_lib.py`) 의 틀을 그대로 잇는다.
v5 에서 더한 것: 대상 "v4" (요청 v4 의 실행기 · 하네스 바이트 · 커밋 90a915c8 — RED 용) · `tree_state` (경로 → 종류 · 크기 · 내용 sha — '바뀐 파일 전수
대조') · `home_with` (시험용 HOME — 사용자 git 설정 · 기본 무시 · 속성 파일). 아래는 앞 세대의 설명이다 (그대로).
v4 에서 더한 것: 대상 "v3" (요청 v3 커밋 b447eb7e 의 실행기 · 하네스 바이트 — RED 용) · 승인 블록 변형 (겹친 키 · 모르는 칸 · request 남는 칸 ·
공백 user_text 등 — CF-N2) · 계획 덮어쓰기 (plan_over — 게시 뒤 몫 상수 · 시각 축소) · harness(env=…) (시험 프로세스 env 를 그 호출 동안만 바꿈 ·
CF-B2) · run_direct 의 하네스 종료 시각 env (DEADLINE_ENV · CF-IF2 — 기본은 지금 + cfg 상한).
v4 판 3 차 (2026-12-21 · 주 세션 검토 MS-4): 계획에 approved_target (이 샌드박스 저장소의 경로 · 가지 전체 이름 — 운영 계획의 글자 고정값 자리 · plan_over 가
덮을 수 있다).
진짜 단계 (venv · pip · 내려받기 · 설치 · emit · check · 게이트) 는 0 — 단계 argv 는 모두 가짜 명령 (`/usr/bin/python3.11 -I -c …`) 이다.

- 대상 셋: "v2" (요청 커밋 f66aa5dd 의 재구축 실행기 · 하네스 바이트 — 앞 세대 RED 용) · "v3" (요청 v3 커밋 b447eb7e 의 바이트 — `git show
  b447eb7e:<경로>` · 이 세대 재현 시험의 RED 용) · "new" (작업트리의 고친 판).
  두 대상 모두 같은 경로 (NEW_RUN · NEW_HAR) 에 놓인다 — 같은 계획 틀 · 같은 샌드박스.
- 코드 거울 (code root): 저장소와 같은 상대 경로에 대상 실행기 · 하네스 · v3 실행기 · 하네스 · 대조기 · 프로필 · 게이트 · env_profile · 옛 봉인 11 · 10 월 실행기 사본과
  10 월 RECORD 원문으로 가는 읽기용 링크를 둔 임시 폴더. 저장소는 **읽기만** 한다 (`make_mirror` · git 은 `--no-optional-locks`). 변이 증명은 거울의 사본만 바꾼다.
- 샌드박스 = 임시 git 저장소 (로컬 설정 user.* · commit.gpgsign=false — 서명 도구를 부르지 않는다) + 가짜 요청서 · 원장 (승인 블록) · 보호 대상.
  S0 의 읽기 대조 (interpreter · dpkg-query · dpkg -V · ensurepip 묶음 · 소스 sha · 여유 디스크) 와 S0 의 대조기 bundled 는 진짜 시스템을 **읽기만** 한다.
  자식 env 는 최소 env (PATH · HOME · LANG) + 가짜 시험 값뿐이다 — 진짜 환경 변수 값을 파일에 옮기지 않는다.
- 가짜 S1 (01_venv) 은 설치 영역 둘 (R/venv/lib/python3.11/site-packages · R/pytest_t) 에 dist-info 하나씩 (RECORD: 해시 줄 1 · pyc 빈 해시 줄 1 ·
  RECORD 자기 줄 1) 을 만든다 — CE-B4 (해시 없는 등록 파일) 시험의 바탕.
- 주입 (CE-B1 · B3 · B5 · IF1 · IF2 재현): 실행기 프로세스 안에서만 바꾸는 래퍼 (`wrapper(pre)` — PATH 앞에 가짜 git · du 폴더, os.mkdir · subprocess.Popen
  훅) · 계획 (plan.json) 의 dpkg 명령 · 소스 경로. 가짜 git · du 는 진짜 /usr/bin/git · /usr/bin/du 로 넘기기 전에 argv 를 적고, 시험이 정한 때만 끼어든다.
- 진짜 SP₀ 는 만들지 않는다: 하네스는 늘 샌드박스 cfg 로만 부르고 (`harness()` 가 cfg 의 sp · outer 가 — 글자로도 실제 경로로도 — 샌드박스 뿌리 아래인지 본다),
  부르기 앞뒤로 SP₀ 가 없는지 확인한다. 새 하네스는 precheck 에서 SP₀ 한 단계를 만들므로 샌드박스는 sp 를 미리 만들지 않는다.
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SP0 = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"   # 진짜 SP₀ — 시험은 만들지 않는다
PY = "/usr/bin/python3.11"
FAKE_TOKEN = "sandbox-fake-token-0123456789"

V3_RUN = "bms-balancing/scripts/reil_c4_env_reseal_run.py"
V3_HAR = "bms-balancing/scripts/reil_c4_env_reseal_harness.py"
NEW_RUN = "bms-balancing/scripts/reil_c4_env_rebuild_run.py"
NEW_HAR = "bms-balancing/scripts/reil_c4_env_rebuild_harness.py"
K_REL = "bms-balancing/scripts/reil_c4_env_reseal_check.py"
PF_REL = "bms-balancing/scripts/reil_c6_profile.py"
G_REL = "bms-balancing/scripts/reil_c4a_env_gate.py"
ENVP_REL = "degradation-degeneracy/tools/env_profile.py"
OCT_REL = "bms-balancing/evidence/reil_c4_env_20261013"
NS_PROD = "bms-balancing/reil_c6_rebuild_20261124"
V2_COMMIT = "f66aa5dd"                                       # 요청 v2 커밋 (검토 대상 바이트)
REB3_COMMIT = "b447eb7e"                                     # 요청 v3 커밋 (재구축 v3 — 앞 세대 검토 대상 바이트 · 원장 §193)
REB4_COMMIT = "90a915c8"                                     # 재구축 v4 코드 (요청 v4 의 실행기 · 하네스 — 이 세대 검토 대상 바이트 · 원장 §197)
#: v4 대상 바이트 (커밋 90a915c8 · 요청 v4 §A) — 거울을 만들 때 git show 바이트가 이 값과 같아야 한다
REB4_PINNED = {"bms-balancing/scripts/reil_c4_env_rebuild_run.py": "e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4",
               "bms-balancing/scripts/reil_c4_env_rebuild_harness.py": "c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528"}
#: v3 대상 바이트 (요청 v3 커밋 b447eb7e · 원장 §193) — 거울을 만들 때 git show 바이트가 이 값과 같아야 한다
REB3_PINNED = {"bms-balancing/scripts/reil_c4_env_rebuild_run.py": "81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3",
               "bms-balancing/scripts/reil_c4_env_rebuild_harness.py": "55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e"}
DEADLINE_ENV = "REIL_C4ENV_HARNESS_DEADLINE_MONO"          # v4 · CF-IF2 — 하네스가 실행기에 주는 절대 종료 시각 (CLOCK_MONOTONIC)
REDIRECT_VARS = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                 "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")   # v4 · CF-B2 — git 재지정 env 일곱 (v5: 허용 목록 밖이라 거부 — 재현 시험이 그대로 쓴다)
#: v2 대상 바이트 (요청 커밋 f66aa5dd · 원장 §188) — 거울을 만들 때 git show 바이트가 이 값과 같아야 한다
V2_PINNED = {NEW_RUN: "8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5",
             NEW_HAR: "19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8"}
#: 고정 도구 · v3 코드 · 옛 봉인 — 거울을 만들 때 저장소 바이트가 이 값과 같아야 한다 (요청서 §1-1 · 원장 §143 · §146 · §150)
PINNED = {V3_RUN: "5641fb00249256a7391a85f0c34d0c3d4b9930835fe1c85e2888b52871c5aa08",
          V3_HAR: "4093622047c85b9480bf0c7a2852c1408397a383d94eaf531ebd8e4a75ac2efb",
          K_REL: "b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787",
          PF_REL: "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d",
          G_REL: "ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9",
          ENVP_REL: "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563",
          NS_PROD + "/MANIFEST.json": "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e",
          NS_PROD + "/COBYQA_OPTIONS.json": "0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14"}
NS_FILES = ("COBYQA_OPTIONS.json", "MANIFEST.json", "PROFILE.json", "REIL_C6.lock.txt", "SOBOL_PHASE_A.json",
            "sobol_A0_their_box_seed0.npy", "sobol_A0_their_box_seed1.npy", "sobol_A1_A2_wide_box_seed0.npy",
            "sobol_A1_A2_wide_box_seed1.npy", "sobol_unit_seed0.npy", "sobol_unit_seed1.npy")
GATE_NAMES = ("pins", "interpreter", "deb", "libc", "records", "installed", "unlisted", "seal")
MIRROR_FILES = (V3_RUN, V3_HAR, NEW_RUN, NEW_HAR, K_REL, PF_REL, G_REL, ENVP_REL, OCT_REL + "/00_runner.py",
                *(f"{NS_PROD}/{n}" for n in NS_FILES))
MIRROR_LINKS = (OCT_REL + "/09_records", OCT_REL + "/10_test_tool_records")   # 대조기 bundled 가 읽는 10월 원문 (읽기용 링크)

# 샌드박스 안의 상대 경로
E_NEW = "bms-balancing/evidence/reil_c4_env_rebuild_SANDBOX"
NS_SB = "bms-balancing/reil_c6_rebuild_SANDBOX"
NE_SB = "bms-balancing/evidence/reil_c4_env_NE_SANDBOX"
#: 가짜 11 월 RECORD 보존 원문 (NE) — 과학 3 · 시험 1 (바이트는 임의 · 대조만 본다)
NE_FAKE = {"09_records/numpy-2.4.6.dist-info.RECORD": b"numpy/__init__.py,sha256=AAAA,10\nnumpy-2.4.6.dist-info/RECORD,,\n",
           "09_records/scipy-1.17.1.dist-info.RECORD": b"scipy/__init__.py,sha256=BBBB,20\nscipy-1.17.1.dist-info/RECORD,,\n",
           "09_records/pip-24.0.dist-info.RECORD": b"pip/__init__.py,sha256=CCCC,30\n../../../bin/pip,sha256=DDDD,40\n",
           "09_test_tool_records/pytest-9.1.1.dist-info.RECORD": b"pytest/__init__.py,sha256=EEEE,50\n"}
#: 가짜 설치 영역 (R 기준) — 운영 계획의 install_areas 와 같은 상대 경로
SCI_AREA = "venv/lib/python3.11/site-packages"
TT_AREA = "pytest_t"
SCI_PYC = "numpy/__pycache__/__init__.cpython-311.pyc"
TT_PYC = "iniconfig/__pycache__/__init__.cpython-311.pyc"
SCI_REC = "numpy-2.4.6.dist-info/RECORD"
TT_REC = "iniconfig-2.3.0.dist-info/RECORD"


# ── 작은 도구 ──────────────────────────────────────────────────────────────────

def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(repo: Path, *a, check=True) -> str:
    return subprocess.run(["git", "-C", str(repo), "--no-optional-locks", *a], capture_output=True, text=True, check=check).stdout.strip()


def jload(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def leftover(marker: str) -> bool:
    return subprocess.run(["pgrep", "-f", marker], capture_output=True).returncode == 0


def cleanup(marker: str) -> None:
    subprocess.run(["pkill", "-9", "-f", marker], capture_output=True)


def sp0_absent() -> bool:
    return not os.path.lexists(SP0)


def assert_sp0_absent(where: str) -> None:
    if not sp0_absent():
        print(f"치명: 진짜 SP₀ 가 생겼다 ({where}) — 시험을 즉시 멈춘다", file=sys.stderr, flush=True)
        os._exit(99)


def snapshot(root: Path) -> list:
    """root 아래 모든 경로 (링크는 따라가지 않음) 의 종류 · 크기 · mtime — '쓰기 0' 대조용."""
    out = []
    if not os.path.lexists(root):
        return out
    for dp, dns, fns in os.walk(root, followlinks=False):
        for n in sorted(dns + fns):
            p = Path(dp) / n
            st = os.lstat(p)
            out.append((str(p.relative_to(root)), st.st_mode, st.st_size, st.st_mtime_ns))
    return sorted(out)


def tree_state(root: Path) -> dict:
    """root 아래 모든 경로 (.git 포함 · 링크는 따라가지 않음) → {상대 경로: (종류, 크기, 내용 sha 또는 링크 글자)} — '바뀐 파일 전수 대조' 용 (v5).
    시각은 넣지 않는다 (내용이 같은 것은 같은 것으로 본다 — 시각까지 보는 '쓰기 0' 대조는 snapshot)."""
    out = {}
    for dp, dns, fns in os.walk(root, followlinks=False):
        for n in dns + fns:
            p = Path(dp) / n
            st = os.lstat(p)
            rel = str(p.relative_to(root))
            if os.path.islink(p):
                out[rel] = ("link", 0, os.readlink(p))
            elif os.path.isdir(p):
                out[rel] = ("dir", 0, "")
            elif os.path.isfile(p):
                out[rel] = ("file", st.st_size, sha(p))
            else:
                out[rel] = (f"mode {st.st_mode:o}", st.st_size, "")
    return out


def tree_changes(a: dict, b: dict) -> dict:
    """tree_state 둘의 차이 → {"added": [...], "removed": [...], "changed": [...]} (정렬)."""
    return {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)), "changed": sorted(k for k in set(a) & set(b) if a[k] != b[k])}


def home_with(sb: dict, gitconfig: str = "", ignore: str = "", attributes: str = "") -> dict:
    """시험용 HOME (샌드박스 안 `home/`) — ~/.gitconfig · ~/.config/git/{ignore,attributes}. harness(env=…) · run_direct(env=…) 에 줄 env 를 돌려준다
    (XDG_CONFIG_HOME 은 지운다 — 기본 자리 = ~/.config). 진짜 사용자 설정을 읽지도 옮기지도 않는다."""
    h = sb["root"] / "home"
    (h / ".config/git").mkdir(parents=True, exist_ok=True)
    (h / ".gitconfig").write_text(gitconfig, encoding="utf-8")
    for n, t in (("ignore", ignore), ("attributes", attributes)):
        if t:
            (h / ".config/git" / n).write_text(t, encoding="utf-8")
    return {"HOME": str(h), "XDG_CONFIG_HOME": None}


def read_text(p: Path) -> str:
    try:
        return Path(p).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


# ── 코드 거울 ──────────────────────────────────────────────────────────────────

def target_bytes(src_repo: Path, target: str) -> dict:
    """대상 실행기 · 하네스 바이트 — v2 = 요청 커밋 f66aa5dd · v3 = 요청 v3 커밋 b447eb7e · v4 = 커밋 90a915c8 의 git 객체 (읽기만) · new = 작업트리."""
    out = {}
    pins = {"v2": (V2_COMMIT, V2_PINNED), "v3": (REB3_COMMIT, REB3_PINNED), "v4": (REB4_COMMIT, REB4_PINNED)}
    if target not in (*pins, "new"):
        raise ValueError(f"target_bytes: 모르는 대상 {target!r}")
    for rel in (NEW_RUN, NEW_HAR):
        if target in pins:
            commit, pinned = pins[target]
            b = subprocess.run(["git", "-C", str(src_repo), "--no-optional-locks", "show", f"{commit}:{rel}"], capture_output=True, check=True).stdout
            if hashlib.sha256(b).hexdigest() != pinned[rel]:
                raise ValueError(f"{rel}: {commit} 의 바이트가 {target} 고정값과 다르다")
        else:
            b = (src_repo / rel).read_bytes()
        out[rel] = b
    return out


def make_mirror(src_repo: Path, dst: Path, edits=(), target="new") -> dict:
    """저장소 (읽기만) → dst 에 시험 대상 파일 사본 · 읽기용 링크. 고정 값과 다르면 ValueError. edits = [(rel, 바꿀 원문, 바꿀 내용)] (변이 증명)."""
    src_repo = Path(src_repo).resolve()
    tb = target_bytes(src_repo, target)
    texts = {}
    for rel in MIRROR_FILES:
        b = tb[rel] if rel in tb else (src_repo / rel).read_bytes()
        if rel in PINNED and hashlib.sha256(b).hexdigest() != PINNED[rel]:
            raise ValueError(f"{rel}: 저장소 바이트가 고정값과 다르다")
        texts[rel] = b
    for rel, old, new in edits:
        t = texts[rel].decode("utf-8")
        n = t.count(old)
        if n != 1:
            raise ValueError(f"{rel}: 바꿀 원문이 {n} 번 나온다 — {old[:70]!r}")
        texts[rel] = t.replace(old, new).encode("utf-8")
    for rel, b in texts.items():
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        (dst / rel).write_bytes(b)
    for rel in MIRROR_LINKS:
        target_dir = (src_repo / rel).resolve()
        if not target_dir.is_dir():
            raise ValueError(f"{rel}: 읽기용 링크 대상이 없다")
        os.symlink(target_dir, dst / rel)
    return {rel: hashlib.sha256(b).hexdigest() for rel, b in texts.items()}


# ── 래퍼 · 가짜 명령 ───────────────────────────────────────────────────────────

WRAPPER = '''import importlib.util, json, sys
from pathlib import Path
plan = json.loads(Path(__file__).with_name("plan.json").read_text(encoding="utf-8"))
for k in ("repo", "sp", "R", "outer", "PR"):
    if k in plan:
        plan[k] = Path(plan[k])
plan["groups"] = [(g[0], g[1], [tuple(c) for c in g[2]]) for g in plan["groups"]]
spec = importlib.util.spec_from_file_location("runner_copy", plan["repo"] / plan["runner_rel"])
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
sys.exit(m.main(sys.argv[1:], plan=plan))
'''


def wrapper(pre: str) -> str:
    """WRAPPER 앞에 실행기 프로세스 안에서만 도는 주입 코드 (pre) 를 넣는다 — 시험 프로세스의 env · 모듈은 바꾸지 않는다."""
    return pre.rstrip("\n") + "\n" + WRAPPER


KILL_DROP = WRAPPER.replace("import importlib.util, json, sys\n",
                            "import importlib.util, json, os, signal, sys\n"
                            "_real_killpg = os.killpg\n"
                            "def _drop_kill(pid, sig):           # 시험용 흉내 (v3 T28 그대로): KILL 로도 끝나지 않는 자식 — 이 실행기 프로세스의 KILL 만 버린다\n"
                            "    if sig == signal.SIGKILL:\n"
                            "        return None\n"
                            "    return _real_killpg(pid, sig)\n"
                            "os.killpg = _drop_kill\n", 1)


def path_pre(fakebin: Path) -> str:
    return f"import os as _o\n_o.environ['PATH'] = {str(fakebin)!r} + ':' + _o.environ.get('PATH', '')\n"


def mkdir_hook_pre(target: str, action: str) -> str:
    """실행기 프로세스의 os.mkdir 를 감싼다 — target (절대 경로) 을 만들려 할 때 action (Python 코드 · 변수 T = target) 을 먼저 돌린다 (한 번만).
    dir_fd 로 부르는 새 실행기도 /proc/self/fd 로 전체 경로를 맞춘다."""
    return ("import os as _o\n"
            "_real_mkdir = _o.mkdir\n"
            f"_T = {target!r}\n"
            "_done = []\n"
            "def _mk(path, mode=0o777, *, dir_fd=None):\n"
            "    p = _o.fsdecode(path)\n"
            "    full = p if dir_fd is None or p.startswith('/') else _o.path.join(_o.readlink(f'/proc/self/fd/{dir_fd}'), p)\n"
            "    if full == _T and not _done:\n"
            "        _done.append(1)\n"
            "        T = _T\n"
            + "".join("        " + ln + "\n" for ln in action.splitlines()) +
            "    return _real_mkdir(path, mode, dir_fd=dir_fd) if dir_fd is not None else _real_mkdir(path, mode)\n"
            "_o.mkdir = _mk\n")


def slow_popen_pre(mark: str, delay: float) -> str:
    """실행기 프로세스의 subprocess.Popen 을 감싼다 — argv 에 mark 가 있는 자식만 시작 전에 delay 초 늦춘다 (준비 지연 흉내 · CE-IF2)."""
    return ("import subprocess as _sp, time as _t\n"
            "_RealPopen = _sp.Popen\n"
            "class _SlowPopen(_RealPopen):\n"
            "    def __init__(self, args, *a, **k):\n"
            f"        if any({mark!r} in str(x) for x in (args if isinstance(args, (list, tuple)) else [args])):\n"
            f"            _t.sleep({delay})\n"
            "        super().__init__(args, *a, **k)\n"
            "_sp.Popen = _SlowPopen\n")


def fake_bin(sb: dict, git_body: str = "", du_body: str = "") -> Path:
    """샌드박스 안 가짜 명령 폴더 — git (argv 를 sb['git_log'] 에 적고 git_body 뒤 진짜 /usr/bin/git) · du (du_body 뒤 진짜 /usr/bin/du).
    run_wrapper.py 를 PATH 주입 래퍼로 바꾼다 (실행기 프로세스만)."""
    d = sb["root"] / "fakebin"
    d.mkdir(exist_ok=True)
    log = sb["root"] / "git_argv.log"
    sb["git_log"] = log
    g = d / "git"
    g.write_text("#!/bin/sh\n" f"printf '%s\\n' \"$*\" >> '{log}'\n" + git_body + 'exec /usr/bin/git "$@"\n', encoding="utf-8")
    g.chmod(0o755)
    if du_body:
        u = d / "du"
        u.write_text("#!/bin/sh\n" + du_body + 'exec /usr/bin/du "$@"\n', encoding="utf-8")
        u.chmod(0o755)
    (sb["root"] / "run_wrapper.py").write_text(wrapper(path_pre(d)), encoding="utf-8")
    return d


def git_log_lines(sb: dict) -> list:
    return read_text(sb.get("git_log", Path("/nonexistent"))).splitlines()


def edit_plan(sb: dict, fn) -> None:
    """plan.json 을 고친다 (래퍼가 부를 때마다 읽는다 — precheck 뒤에 고치면 run 에만)."""
    p = sb["root"] / "plan.json"
    plan = json.loads(p.read_text(encoding="utf-8"))
    fn(plan)
    p.write_text(json.dumps(plan, ensure_ascii=False, default=str), encoding="utf-8")


# ── 가짜 단계 ──────────────────────────────────────────────────────────────────

#: 가짜 S1 — 설치 영역 둘 (과학 site-packages · 시험 도구 --target) 에 dist-info 하나씩. RECORD = 해시 줄 · pyc 빈 해시 줄 · RECORD 자기 줄 (11 월 RECORD 와 같은 꼴)
VENV_FAKE = ("import base64, hashlib, os, sys\n"
             "R = sys.argv[1]\n"
             "def area(base, pkg, dist):\n"
             "    os.makedirs(base + '/' + pkg + '/__pycache__')\n"
             "    os.makedirs(base + '/' + dist)\n"
             "    src = b'x = 1\\n'\n"
             "    open(base + '/' + pkg + '/__init__.py', 'wb').write(src)\n"
             "    open(base + '/' + pkg + '/__pycache__/__init__.cpython-311.pyc', 'wb').write(b'fake pyc ' + pkg.encode())\n"
             "    h = base64.urlsafe_b64encode(hashlib.sha256(src).digest()).rstrip(b'=').decode()\n"
             "    open(base + '/' + dist + '/RECORD', 'w').write(f'{pkg}/__init__.py,sha256={h},{len(src)}\\n'\n"
             "                                                f'{pkg}/__pycache__/__init__.cpython-311.pyc,,\\n{dist}/RECORD,,\\n')\n"
             f"area(R + '/{SCI_AREA}', 'numpy', 'numpy-2.4.6.dist-info')\n"
             f"area(R + '/{TT_AREA}', 'iniconfig', 'iniconfig-2.3.0.dist-info')\n")
EMIT = "import shutil, sys\nshutil.copytree(sys.argv[1], sys.argv[2])\nprint('emit OK', sys.argv[2])\n"   # 바이트 같은 emit 흉내 (NS → PR)
REC09A = ("import json, shutil, sys\n"
          "e, ne, o = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])\n"
          "for d in ('09_records', '09_test_tool_records'):\n"
          "    shutil.copytree(ne + '/' + d, e + '/' + d)\n"
          "if o.get('tamper'):\n"
          "    p = e + '/' + o['tamper']\n"
          "    b = bytearray(open(p, 'rb').read()); b[0] ^= 1; open(p, 'wb').write(bytes(b))\n"
          "json.dump({'allowed_only': True, 'adoption_hold': o['hold'], 'adoption_hold_reasons': o['reasons'],\n"
          "           'observations': {'science': {'files_not_in_any_record': o['sci'], 'unlisted': []},\n"
          "                            'test_tools': {'files_not_in_any_record': o['test'], 'unlisted': []}}},\n"
          "          open(e + '/09a_records.json', 'w'))\n"
          "print('records: allowed_only')\n")
SEAL09B = "import json, sys\njson.dump({'allowed_only': True}, open(sys.argv[1] + '/09b_seal.json', 'w'))\nprint('seal: allowed_only')\n"
GATE09D = ("import json, sys\n"
           "e, o = sys.argv[1], json.loads(sys.argv[2])\n"
           "json.dump({'kind': 'C4A_ENV_GATE', 'ok': o['ok'], 'checks': {n: {'ok': n not in o['bad'], 'n_problems': int(n in o['bad'])}\n"
           "           for n in o['names']}}, open(e + '/09d_env_gate.json', 'w'))\n"
           "sys.exit(o['rc'])\n")


def rec09a(sci=0, test=0, hold=False, reasons=(), tamper=None) -> list:
    return [REC09A, E_NEW, NE_SB, json.dumps({"sci": sci, "test": test, "hold": hold, "reasons": list(reasons), "tamper": tamper})]


def gate09d(ok=True, rc=0, bad=(), names=GATE_NAMES) -> list:
    return [GATE09D, E_NEW, json.dumps({"ok": ok, "rc": rc, "bad": list(bad), "names": list(names)})]


def emit_then(code: str) -> list:
    """NS → PR 사본 (바이트 같은 emit 흉내) 뒤에 code 를 돌린다 (code 안에서 pr = PR 경로)."""
    return [EMIT + "pr = sys.argv[2]\n" + code, NS_SB, "{PR}"]


# ── 샌드박스 ───────────────────────────────────────────────────────────────────

APPROVAL_KIND_SB = "C4ENV_REBUILD_EXECUTION"

SP_MODES = ("absent", "present", "symlink", "parent_missing", "nested", "parent_link_repo", "ancestor_link_out", "parent_in_repo", "dotdot")


def sandbox(T: str, ROOT: Path, code: Path, name: str, *, approval="ok", over=None, allot=None, total_s=180.0, s10_allot=60.0,
            hook=False, env_drop=(), harness_limit=None, fake_runner=None, prestage=False, disk_limit=None, disk_after=None,
            hook_script=None, nov_block=False, sp_mode="absent", git_config=None, plan_over=None, link=False) -> dict:
    """T = "v2" | "v3" | "v4" | "new" (같은 틀 · 거울의 대상 바이트만 다르다). code = 코드 거울. plan_over = 계획 덮어쓰기 (v4 · 게시 뒤 몫 상수 축소 등 —
    옛 대상은 모르는 칸을 읽지 않는다). link = 보호 폴더 protA 에 커밋된 심볼릭 링크 lnk → a.txt 를 하나 둔다 (v5 · R5-X7).
    sp_mode: absent (기본 · 하네스 precheck 가 만든다) · present · symlink · parent_missing · nested (sp = root/P/sp · P 는 진짜 폴더) ·
    parent_link_repo (sp = root/lnk/sp · lnk → 저장소 안 폴더) · ancestor_link_out (sp = root/a/b/sp · a → 저장소 밖 진짜 폴더 real_a) ·
    parent_in_repo (sp = repo/inner/sp · 저장소 안 진짜 폴더) · dotdot (sp = root/P/../P/sp · 부모 문자열 ≠ realpath)."""
    if T not in ("v2", "v3", "v4", "new") or sp_mode not in SP_MODES:
        raise ValueError(f"sandbox: T={T} sp_mode={sp_mode}")
    root = Path(tempfile.mkdtemp(prefix=f"{name}_", dir=ROOT))
    repo = root / "repo"
    sp = {"parent_missing": root / "no_such_parent" / "sp", "nested": root / "P" / "sp", "parent_link_repo": root / "lnk" / "sp",
          "ancestor_link_out": root / "a" / "b" / "sp", "parent_in_repo": repo / "inner" / "sp",
          "dotdot": Path(str(root) + "/P/../P/sp")}.get(sp_mode, root / "sp")
    repo.mkdir()
    if sp_mode == "present":
        sp.mkdir()
    if sp_mode == "symlink":
        (root / "elsewhere").mkdir()
        os.symlink(root / "elsewhere", sp)
    if sp_mode in ("nested", "dotdot"):
        (root / "P").mkdir()
    if sp_mode == "ancestor_link_out":
        (root / "real_a" / "b").mkdir(parents=True)
        os.symlink(root / "real_a", root / "a")
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    git(repo, "config", "user.email", "sandbox@example.invalid")
    git(repo, "config", "user.name", "sandbox")
    git(repo, "config", "commit.gpgsign", "false")          # 전역 서명 도구를 부르지 않는다 (네트워크 0)

    def put(rel, data: bytes):
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)

    for rel in (NEW_RUN, NEW_HAR, V3_RUN, K_REL, PF_REL, G_REL, ENVP_REL):
        put(rel, (code / rel).read_bytes())
    for rel in MIRROR_LINKS:
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        os.symlink((code / rel).resolve(), repo / rel)
    for n in NS_FILES:
        put(f"{NS_SB}/{n}", (code / NS_PROD / n).read_bytes())
    for rel, b in NE_FAKE.items():
        put(f"{NE_SB}/{rel}", b)
    put("bms-balancing/docs/REQ.md", b"# sandbox request\n")
    put("bms-balancing/docs/REQ_OLD.md", b"# sandbox superseded request (v1 \xec\x9e\x90\xeb\xa6\xac)\n")
    led0 = b"# sandbox ledger\n\n## \xc2\xa71 something\n"
    nov = {"kind": "C4ENV_RESEAL_EXECUTION", "decision": "APPROVED",
           "request": {"path": "bms-balancing/docs/REQ_OLD.md", "sha256": "0" * 64}, "request_commit": "1" * 40,
           "runner_sha256": "2" * 64, "harness_sha256": "3" * 64, "checker_sha256": "4" * 64, "user_text": "11 월 승인 (샌드박스 흉내)"}
    nov_text = "\n## \xc2\xa71b 11 월 승인 (흉내)\n\n```c4env-reseal-approval\n".encode() + json.dumps(nov, ensure_ascii=False).encode() + b"\n```\n"
    put("bms-balancing/docs/LEDGER.md", led0 + (nov_text if nov_block else b""))
    put("bms-balancing/protA/a.txt", b"protected tree\n")
    if link:                                   # v5 (R5-X7) — 보호 폴더에 커밋된 심볼릭 링크 하나
        os.symlink("a.txt", repo / "bms-balancing/protA/lnk")
    put("bms-balancing/protB.txt", b"protected file\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "request")
    req_commit = git(repo, "rev-parse", "HEAD")
    if approval == "req_changed_before":       # 요청 커밋 뒤 같은 경로 요청서를 고침 → 블록에는 새 sha (요청 커밋의 요청서와 다름)
        put("bms-balancing/docs/REQ.md", b"# sandbox request (edited after the request commit)\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "request edited after request commit")
    blk = {"kind": "C4ENV_REBUILD_EXECUTION", "decision": "APPROVED",
           "request": {"path": "bms-balancing/docs/REQ.md", "sha256": sha(repo / "bms-balancing/docs/REQ.md")},
           "request_commit": req_commit, "runner_sha256": sha(repo / NEW_RUN), "harness_sha256": sha(repo / NEW_HAR),
           "checker_sha256": sha(repo / K_REL), "user_text": "sandbox",
           "profile_sha256": sha(repo / PF_REL), "gate_sha256": sha(repo / G_REL), "env_profile_sha256": sha(repo / ENVP_REL)}
    if approval == "bad_runner_sha":
        blk["runner_sha256"] = "0" * 64
    if approval == "request_str":              # request 가 dict 가 아님
        blk["request"] = "bms-balancing/docs/REQ.md"
    if approval == "wrong_request":            # 경로 · sha 는 서로 맞지만 승인된 요청서 (plan 의 request_rel) 가 아님
        blk["request"] = {"path": "bms-balancing/docs/REQ_OLD.md", "sha256": sha(repo / "bms-balancing/docs/REQ_OLD.md")}
    if approval == "kind_reseal":              # 새 울타리에 11 월 kind
        blk["kind"] = "C4ENV_RESEAL_EXECUTION"
    if approval == "missing_tool":             # 고정 도구 sha 칸 하나가 없음
        blk.pop("gate_sha256", None)
    if approval == "bad_tool":                 # 프로필 스크립트 sha 가 틀림
        blk["profile_sha256"] = "0" * 64
    # v4 · CF-N2 — 승인 블록 꼴 (겹친 키 · 정확히 11 칸 · request 정확히 두 칸 · 비어 있지 않은 문자열 · 공백 아닌 user_text · hex 꼴)
    if approval == "extra_key":                # 모르는 칸 하나 더
        blk["note"] = "extra field"
    if approval == "request_extra":            # request 에 path · sha256 밖의 칸
        blk["request"] = dict(blk["request"], extra="x")
    if approval == "user_text_ws":             # user_text 가 공백뿐
        blk["user_text"] = " \t  "
    if approval == "user_text_int":            # user_text 가 문자열이 아님
        blk["user_text"] = 123
    if approval == "sha_upper":                # 도구 sha 칸이 대문자 hex (꼴 위반 · 값은 같은 sha)
        blk["gate_sha256"] = blk["gate_sha256"].upper()
    if approval == "request_sha_upper":        # 요청서 sha 가 대문자 hex
        blk["request"] = dict(blk["request"], sha256=blk["request"]["sha256"].upper())
    if approval == "kind_list":                # kind 가 문자열이 아님
        blk["kind"] = [APPROVAL_KIND_SB]
    body = [blk] if approval == "block_list" else blk
    raw_json = json.dumps(body, ensure_ascii=False)
    if approval == "dup_key":                  # 같은 키 둘 — 앞 값 REJECTED · 뒤 값 APPROVED (json.loads 는 뒤 값만 남긴다)
        raw_json = '{"decision": "REJECTED", ' + raw_json[1:]
    block = "\n```c4env-rebuild-approval\n" + raw_json + "\n```\n"
    if approval == "nov_only":                 # 새 울타리 없이 11 월 울타리만 (실행기 sha 등은 맞는 값)
        block = "\n```c4env-reseal-approval\n" + json.dumps(dict(blk, kind="C4ENV_RESEAL_EXECUTION"), ensure_ascii=False) + "\n```\n"
    if approval != "missing":
        with open(repo / "bms-balancing/docs/LEDGER.md", "a", encoding="utf-8") as f:
            f.write("\n## §2 승인\n" + block + (block if approval == "two" else ""))
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "approval")
        led = repo / "bms-balancing/docs/LEDGER.md"
        if approval == "changed_after":        # 도입 뒤 같은 경로 요청서 + 블록 안 sha 를 같이 바꿈 (머리줄 수 그대로 · Codex V2-N3 반례)
            old = blk["request"]["sha256"]
            put("bms-balancing/docs/REQ.md", b"# sandbox request R1 (changed after approval)\n")
            led.write_text(led.read_text(encoding="utf-8").replace(old, sha(repo / "bms-balancing/docs/REQ.md")), encoding="utf-8")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "request + block sha changed")
        if approval == "unrelated_after":      # 승인과 무관한 원장 덧붙임 (정상 대조)
            with open(led, "a", encoding="utf-8") as f:
                f.write("\n## §3 다른 기록 (승인과 무관)\n내용\n")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "unrelated ledger append")
    if hook or hook_script:
        h = repo / ".git/hooks/pre-commit"
        h.write_text(hook_script or "#!/bin/sh\nexit 1\n")
        h.chmod(0o755)
    for k, v in (git_config or {}).items():
        git(repo, "config", k, v)
    if prestage:                                # 실행 전 index 에 다른 파일 (범위 밖) 이 스테이지돼 있음
        put("notes/draft.txt", b"draft\n")
        git(repo, "add", "notes/draft.txt")
    if sp_mode in ("parent_link_repo", "parent_in_repo"):
        (repo / "inner").mkdir()                # 저장소 안 빈 폴더 (git 은 빈 폴더를 보지 않는다)
    if sp_mode == "parent_link_repo":
        os.symlink(repo / "inner", root / "lnk")
    cert = root / "cert.pem"
    cert.write_bytes(b"-----BEGIN CERTIFICATE-----\nsandbox\n-----END CERTIFICATE-----\n")
    environ = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(root), "LANG": "C.UTF-8",
               "PIP_CERT": str(cert), "PIP_INDEX_URL": "https://example.invalid/simple", "PIP_CONFIG_FILE": "/etc/should-be-replaced",
               "REQUESTS_CA_BUNDLE": "/x/requests.pem", "CURL_CA_BUNDLE": "/x/curl.pem", "SSL_CERT_FILE": "/x/ssl.pem",
               "SANDBOX_FAKE_TOKEN": FAKE_TOKEN, "https_proxy": "http://proxy.invalid:3128",
               "PYTHONPATH": "/x/fake_pythonpath", "PYTHONSTARTUP": "/x/fake_startup.py"}
    for k in env_drop:
        environ.pop(k, None)
    R = sp / "reil_env18"
    PR = R / "probe_emit"
    c = [PY, "-I", "-c"]
    prod = load(code / NEW_RUN, f"prod_{T}_{name}").production_plan()
    E_rel = E_NEW
    g = {
        "S1": [("01_venv", c + [VENV_FAKE, str(R)], {}, "0")],
        "S2": [("02_download_science", c + ["import os; print(sorted(os.environ))"], {"PIP_CONFIG_FILE": "/dev/null"}, "PyPI")],
        "S3": [("03_download_test", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "PyPI")],
        "S4": [("04a_wheels_science", c + ["pass"], {}, "0"), ("04b_wheels_test", c + ["pass"], {}, "0")],
        "S5": [("05_install_science", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "0")],
        "S6": [("06_install_test", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "0")],
        "S7": [("07_emit", c + [EMIT, NS_SB, str(PR)], {"PYTHONDONTWRITEBYTECODE": "1"}, "0")],
        "S8": [("08_check", c + ["print('check OK')", NS_SB], {"PYTHONDONTWRITEBYTECODE": "1"}, "0")],
        "S9": [("09a_records", c + rec09a(), {}, "0"),
               ("09b_seal", c + [SEAL09B, E_rel], {}, "0"),
               ("09d_env_gate", c + gate09d(), {}, "0")],
    }
    subst = {"{PR}": str(PR), "{R}": str(R), "{SP}": str(sp)}
    for sid, argv in (over or {}).items():
        argv = [x if x not in subst else subst[x] for x in argv]
        hit = False
        for gname, kids in g.items():
            hit |= any(k[0] == sid for k in kids)
            g[gname] = [(k[0], c + argv if k[0] == sid else k[1], k[2], k[3]) for k in kids]
        if not hit:
            raise ValueError(f"over: 없는 단계 {sid}")
    allots = {k: 10.0 for k in g}
    allots.update(allot or {})
    plan = dict(prod)
    plan.update({"repo": str(repo), "sp": str(sp), "R": str(R), "outer": str(sp / "c4env18r_outer"),
                 "E_rel": E_rel, "ledger_rel": "bms-balancing/docs/LEDGER.md", "request_rel": "bms-balancing/docs/REQ.md",
                 "guarded": ["bms-balancing/scripts", ENVP_REL],
                 "total_s": total_s, "s10_allot": s10_allot,
                 "s0": {"allot": 60.0, "bundled": prod["s0"]["bundled"][:-1] + [E_rel + "/00_bundled_check.json"]},
                 "groups": [(k, allots[k], g[k]) for k in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")],
                 "disk_after": ["S2", "S5", "S9"] if disk_after is None else disk_after, "environ": environ,
                 "PR": str(PR), "NS_rel": NS_SB, "NE_rel": NE_SB,
                 "protected_trees": {"bms-balancing/protA": git(repo, "rev-parse", "HEAD:bms-balancing/protA"),
                                     NS_SB: git(repo, "rev-parse", f"HEAD:{NS_SB}"), NE_SB: git(repo, "rev-parse", f"HEAD:{NE_SB}")},
                 "protected_files": {"bms-balancing/protB.txt": sha(repo / "bms-balancing/protB.txt"), PF_REL: sha(repo / PF_REL)}})
    if disk_limit is not None:
        plan["disk_limit"] = disk_limit
    plan["harness_limits"] = {"precheck": 90.0, "run": harness_limit or 600.0}   # v4 — 실행기가 아는 하네스 상한 (cfg limits 와 같게 · 옛 대상은 읽지 않음)
    # v4 판 3 차 (MS-4 · 주 세션 검토): 승인된 대상 = 이 샌드박스 저장소 (경로 · 지금 가지의 전체 이름) — 운영 계획의 글자 고정값 자리.
    # plan_over 가 덮을 수 있게 그 앞에 둔다 · 옛 대상 (v2 · v3 · ms_prev · ms4_prev 거울) 은 모르는 칸을 읽지 않는다.
    plan["approved_target"] = {"toplevel": str(repo), "branch": git(repo, "symbolic-ref", "HEAD")}
    plan.update(plan_over or {})
    (root / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, default=str), encoding="utf-8")
    (root / "run_wrapper.py").write_text(fake_runner or WRAPPER, encoding="utf-8")
    cfg = {"repo": repo, "py": PY, "runner_rel": str(root / "run_wrapper.py"), "outer": sp / "c4env18r_outer", "sp": sp,
           "limits": {"precheck": 90.0, "run": harness_limit or 600.0}, "grace": 2.0}
    return {"T": T, "root": root, "repo": repo, "sp": sp, "R": R, "PR": PR, "E": repo / E_rel, "cfg": cfg, "cert": cert,
            "head0": git(repo, "rev-parse", "HEAD"), "NS": repo / NS_SB, "NE": repo / NE_SB, "plan": plan}


def _inside(p, root) -> bool:
    return str(p).startswith(str(root) + os.sep)


def harness(H, sb: dict, mode: str, env=None) -> int:
    """하네스를 샌드박스 cfg 로만 부른다 (stdout 은 버리고 stderr 는 sb['harness_stderr'] 에). 앞뒤로 진짜 SP₀ 가 없는지 본다.
    cfg 의 sp · outer 는 글자로도 · 실제 경로 (realpath) 로도 샌드박스 뿌리 아래여야 하고 SP₀ 를 가리키면 안 된다.
    env (v4 · CF-B2 재현): {이름: 값 또는 None (지움)} — 이 호출 동안만 시험 프로세스의 os.environ 을 바꾸고 (하네스가 그대로 읽고 · 옛 하네스는
    실행기에 상속한다) 끝나면 되돌린다. 값은 샌드박스 경로뿐 (진짜 환경 변수 값을 옮기지 않는다)."""
    cfg = sb["cfg"]
    root, rroot = sb["root"], os.path.realpath(sb["root"])
    for k in ("outer", "sp"):
        v = str(cfg[k])
        if not _inside(v, root) or not _inside(os.path.realpath(v), rroot) or v.startswith(SP0) or os.path.realpath(v).startswith(SP0):
            raise RuntimeError("하네스 cfg 가 샌드박스 밖을 가리킨다 — 부르지 않는다")
    assert_sp0_absent("harness 앞")
    err = io.StringIO()
    saved = {k: os.environ.get(k) for k in (env or {})}
    try:
        for k, v in (env or {}).items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            return H.main([mode], cfg=cfg)
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        sb["harness_stderr"] = err.getvalue()
        assert_sp0_absent("harness 뒤")


def precheck_problems(sb) -> list:
    out = jload(sb["cfg"]["outer"] / "precheck" / "stdout.log") or {}
    return out.get("problems", ["<stdout 없음>"])


def run_full(H, sb) -> tuple[int, dict, dict]:
    harness(H, sb, "precheck")
    rc = harness(H, sb, "run")
    return rc, jload(sb["R"] / "11_after_commit.json") or {}, jload(sb["E"] / "STOP.json") or {}


def pre_outer(sb) -> None:
    """precheck 를 대신해 SP₀ · 출력 폴더만 만든다 (가짜 실행기로 run 상한을 보는 시험 — 하네스는 run 에서 출력 폴더를 만들지 않는다)."""
    sb["sp"].mkdir()
    sb["cfg"]["outer"].mkdir()


def run_direct(sb, mode: str, timeout=300, deadline="limit", env=None, stdout=None) -> subprocess.CompletedProcess:
    """하네스 없이 실행기 (래퍼) 를 바로 부른다 — 시험 T45 · R-B2c 꼴 (cwd = 샌드박스 저장소).
    v4 · CF-IF2: 하네스가 주는 종료 시각 env (DEADLINE_ENV) 를 흉내 낸다 — deadline="limit" (기본) = 지금 + cfg 상한[mode] · 수 = 지금 + 그 수 ·
    문자열 = 그 글자 그대로 · None = 주지 않음. env = {이름: 값 또는 None (지움)} 을 그 위에 (CF-B2 재현 — 샌드박스 경로 값만).
    stdout (v5 · R5-X8) = 실행기 stdout 을 보낼 열린 파일 (기본 = 받아서 돌려줌)."""
    assert_sp0_absent("run_direct 앞")
    e = dict(os.environ)
    e.pop(DEADLINE_ENV, None)
    if deadline == "limit":
        e[DEADLINE_ENV] = repr(time.monotonic() + float(sb["cfg"]["limits"][mode]))
    elif isinstance(deadline, (int, float)):
        e[DEADLINE_ENV] = repr(time.monotonic() + float(deadline))
    elif isinstance(deadline, str):
        e[DEADLINE_ENV] = deadline
    for k, v in (env or {}).items():
        if v is None:
            e.pop(k, None)
        else:
            e[k] = v
    try:
        return subprocess.run([PY, "-I", "-B", str(sb["root"] / "run_wrapper.py"), mode], cwd=str(sb["repo"]), stdout=stdout or subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True, timeout=timeout, env=e)
    finally:
        assert_sp0_absent("run_direct 뒤")


def committed(sb) -> list:
    head = git(sb["repo"], "rev-parse", "HEAD")
    return git(sb["repo"], "diff-tree", "--no-commit-id", "--name-only", "-r", sb["head0"], head).splitlines() if head != sb["head0"] else []


def n_commits(sb) -> int:
    return int(git(sb["repo"], "rev-list", "--count", f"{sb['head0']}..HEAD"))


def cached(sb) -> str:
    return git(sb["repo"], "diff", "--cached", "--name-only")
