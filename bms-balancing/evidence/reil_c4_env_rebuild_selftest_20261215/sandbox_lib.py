"""재구축 실행기 · 하네스 샌드박스 시험의 공통 틀 (2026-12-15 · 원장 §184 D3 · D7) — v3 근거 폴더
(`evidence/reil_c4_env_reseal_v3_selftest_20261130/selftest_runner.py`) 의 sandbox() · WRAPPER · harness() 틀을 그대로 잇는다.
진짜 단계 (venv · pip · 내려받기 · 설치 · emit · check · 게이트) 는 0 — 단계 argv 는 모두 가짜 명령 (`/usr/bin/python3.11 -I -c …`) 이다.

- 대상 둘: "v3" (재봉인 v3 실행기 · 하네스 — 재현 시험의 RED 용 · 샌드박스 사본) · "new" (재구축 실행기 · 하네스).
- 코드 거울 (code root): 저장소와 같은 상대 경로에 v3 · 새 실행기 · 하네스 · 대조기 · 프로필 · 게이트 · env_profile · 옛 봉인 11 · 10월 실행기 사본과
  10월 RECORD 원문으로 가는 읽기용 링크를 둔 임시 폴더. 저장소는 **읽기만** 한다 (`make_mirror`). 변이 증명은 거울의 사본만 바꾼다.
- 샌드박스 = 임시 git 저장소 (로컬 설정 user.* · commit.gpgsign=false — 서명 도구를 부르지 않는다) + 가짜 요청서 · 원장 (승인 블록) · 보호 대상.
  S0 의 읽기 대조 (interpreter · dpkg-query · dpkg -V · ensurepip 묶음 · 소스 sha · 여유 디스크) 와 S0 의 대조기 bundled 는 진짜 시스템을 **읽기만** 한다 (v3 와 같음).
  자식 env 는 최소 env (PATH · HOME · LANG) + 가짜 시험 값뿐이다 — 진짜 환경 변수 값을 파일에 옮기지 않는다.
- 진짜 SP₀ 는 만들지 않는다: 하네스는 늘 샌드박스 cfg 로만 부르고 (`harness()` 가 cfg 의 sp 가 샌드박스 뿌리 아래인지 본다), 부르기 앞뒤로 SP₀ 가 없는지 확인한다.
  새 하네스는 precheck 에서 SP₀ 한 단계를 만드므로 샌드박스는 sp 를 미리 만들지 않는다 (v3 대상은 v3 틀대로 미리 만든다).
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

# 샌드박스 안의 상대 경로 (새 대상)
E_NEW = "bms-balancing/evidence/reil_c4_env_rebuild_SANDBOX"
NS_SB = "bms-balancing/reil_c6_rebuild_SANDBOX"
NE_SB = "bms-balancing/evidence/reil_c4_env_NE_SANDBOX"
E_V3, N_V3 = "bms-balancing/evidence/reil_c4_env_SANDBOX", "bms-balancing/reil_c6_rebuild_SANDBOX"
#: 가짜 11 월 RECORD 보존 원문 (NE) — 과학 3 · 시험 1 (바이트는 임의 · 대조만 본다)
NE_FAKE = {"09_records/numpy-2.4.6.dist-info.RECORD": b"numpy/__init__.py,sha256=AAAA,10\nnumpy-2.4.6.dist-info/RECORD,,\n",
           "09_records/scipy-1.17.1.dist-info.RECORD": b"scipy/__init__.py,sha256=BBBB,20\nscipy-1.17.1.dist-info/RECORD,,\n",
           "09_records/pip-24.0.dist-info.RECORD": b"pip/__init__.py,sha256=CCCC,30\n../../../bin/pip,sha256=DDDD,40\n",
           "09_test_tool_records/pytest-9.1.1.dist-info.RECORD": b"pytest/__init__.py,sha256=EEEE,50\n"}


# ── 작은 도구 ──────────────────────────────────────────────────────────────────

def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(repo: Path, *a, check=True) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=check).stdout.strip()


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None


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
    for dp, dns, fns in os.walk(root, followlinks=False):
        for n in sorted(dns + fns):
            p = Path(dp) / n
            st = os.lstat(p)
            out.append((str(p.relative_to(root)), st.st_mode, st.st_size, st.st_mtime_ns))
    return sorted(out)


# ── 코드 거울 ──────────────────────────────────────────────────────────────────

def make_mirror(src_repo: Path, dst: Path, edits=()) -> dict:
    """저장소 (읽기만) → dst 에 시험 대상 파일 사본 · 읽기용 링크. 고정 값과 다르면 ValueError. edits = [(rel, 바꿀 원문, 바꿀 내용)] (변이 증명)."""
    src_repo = Path(src_repo).resolve()
    texts = {}
    for rel in MIRROR_FILES:
        b = (src_repo / rel).read_bytes()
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
        target = (src_repo / rel).resolve()
        if not target.is_dir():
            raise ValueError(f"{rel}: 읽기용 링크 대상이 없다")
        os.symlink(target, dst / rel)
    return {rel: hashlib.sha256(b).hexdigest() for rel, b in texts.items()}


# ── 샌드박스 ───────────────────────────────────────────────────────────────────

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

KILL_DROP = WRAPPER.replace("import importlib.util, json, sys\n",
                            "import importlib.util, json, os, signal, sys\n"
                            "_real_killpg = os.killpg\n"
                            "def _drop_kill(pid, sig):           # 시험용 흉내 (v3 T28 그대로): KILL 로도 끝나지 않는 자식 — 이 실행기 프로세스의 KILL 만 버린다\n"
                            "    if sig == signal.SIGKILL:\n"
                            "        return None\n"
                            "    return _real_killpg(pid, sig)\n"
                            "os.killpg = _drop_kill\n", 1)

#: 가짜 단계 (새 대상) — 인자로 경로를 받는다 (cwd = 샌드박스 저장소)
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


def sandbox(T: str, ROOT: Path, code: Path, name: str, *, approval="ok", over=None, allot=None, total_s=180.0, s10_allot=60.0,
            hook=False, env_drop=(), harness_limit=None, fake_runner=None, prestage=False, disk_limit=None, disk_after=None,
            hook_script=None, nov_block=False, sp_mode="absent") -> dict:
    """T = "v3" | "new". code = 코드 거울. sp_mode (새 대상만): absent (기본 · 하네스 precheck 가 만든다) · present · symlink · parent_missing."""
    root = Path(tempfile.mkdtemp(prefix=f"{name}_", dir=ROOT))
    repo = root / "repo"
    sp = root / "sp" if sp_mode != "parent_missing" else root / "no_such_parent" / "sp"
    repo.mkdir()
    if T == "v3" or sp_mode == "present":
        sp.mkdir()
    if sp_mode == "symlink":
        (root / "elsewhere").mkdir()
        os.symlink(root / "elsewhere", sp)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    git(repo, "config", "user.email", "sandbox@example.invalid")
    git(repo, "config", "user.name", "sandbox")
    git(repo, "config", "commit.gpgsign", "false")          # 전역 서명 도구를 부르지 않는다 (네트워크 0)

    def put(rel, data: bytes):
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)

    run_rel, har_rel = (V3_RUN, V3_HAR) if T == "v3" else (NEW_RUN, NEW_HAR)
    for rel in ((run_rel, har_rel, K_REL, OCT_REL + "/00_runner.py") if T == "v3" else
                (NEW_RUN, NEW_HAR, V3_RUN, K_REL, PF_REL, G_REL, ENVP_REL)):
        put(rel, (code / rel).read_bytes())
    for rel in MIRROR_LINKS:
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        os.symlink((code / rel).resolve(), repo / rel)
    if T == "new":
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
    put("bms-balancing/protB.txt", b"protected file\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "request")
    req_commit = git(repo, "rev-parse", "HEAD")
    if approval == "req_changed_before":       # 요청 커밋 뒤 같은 경로 요청서를 고침 → 블록에는 새 sha (요청 커밋의 요청서와 다름)
        put("bms-balancing/docs/REQ.md", b"# sandbox request (edited after the request commit)\n")
        git(repo, "add", "-A")
        git(repo, "commit", "-q", "-m", "request edited after request commit")
    fence = "```c4env-reseal-approval" if T == "v3" else "```c4env-rebuild-approval"
    blk = {"kind": "C4ENV_RESEAL_EXECUTION" if T == "v3" else "C4ENV_REBUILD_EXECUTION", "decision": "APPROVED",
           "request": {"path": "bms-balancing/docs/REQ.md", "sha256": sha(repo / "bms-balancing/docs/REQ.md")},
           "request_commit": req_commit, "runner_sha256": sha(repo / run_rel), "harness_sha256": sha(repo / har_rel),
           "checker_sha256": sha(repo / K_REL), "user_text": "sandbox"}
    if T == "new":
        blk.update({"profile_sha256": sha(repo / PF_REL), "gate_sha256": sha(repo / G_REL), "env_profile_sha256": sha(repo / ENVP_REL)})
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
    body = [blk] if approval == "block_list" else blk
    block = "\n" + fence + "\n" + json.dumps(body, ensure_ascii=False) + "\n```\n"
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
    if prestage:                                # 실행 전 index 에 다른 파일 (범위 밖) 이 스테이지돼 있음
        put("notes/draft.txt", b"draft\n")
        git(repo, "add", "notes/draft.txt")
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
    prod = load(code / run_rel, f"prod_{T}_{name}").production_plan()
    if T == "v3":
        E_rel, N_rel = E_V3, N_V3
        g = {
            "S1": [("01_venv", c + ["import os,sys; os.makedirs(sys.argv[1])", str(R / "venv")], {}, "0")],
            "S2": [("02_download_science", c + ["import os; print(sorted(os.environ))"], {"PIP_CONFIG_FILE": "/dev/null"}, "PyPI")],
            "S3": [("03_download_test", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "PyPI")],
            "S4": [("04a_wheels_science", c + ["pass"], {}, "0"), ("04b_wheels_test", c + ["pass"], {}, "0")],
            "S5": [("05_install_science", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "0")],
            "S6": [("06_install_test", c + ["pass"], {"PIP_CONFIG_FILE": "/dev/null"}, "0")],
            "S7": [("07_emit", c + ["import os,sys; os.makedirs(sys.argv[1]); open(sys.argv[1] + '/MANIFEST.json', 'w').write('{}\\n')", N_rel],
                    {"PYTHONDONTWRITEBYTECODE": "1"}, "0")],
            "S8": [("08_check", c + ["print('check OK')"], {"PYTHONDONTWRITEBYTECODE": "1"}, "0")],
            "S9": [("09a_records", c + ["import json,os,sys; os.makedirs(sys.argv[1] + '/09_records'); "
                                        "json.dump({'allowed_only': True, 'adoption_hold': False, 'adoption_hold_reasons': []}, "
                                        "open(sys.argv[1] + '/09a_records.json', 'w'))", E_rel], {}, "0"),
                   ("09b_seal", c + ["import json,sys; json.dump({'allowed_only': True}, open(sys.argv[1] + '/09b_seal.json', 'w'))", E_rel], {}, "0")],
        }
    else:
        E_rel = E_NEW
        g = {
            "S1": [("01_venv", c + ["import os,sys; os.makedirs(sys.argv[1])", str(R / "venv")], {}, "0")],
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
    common = {"repo": str(repo), "sp": str(sp), "R": str(R), "outer": str(sp / ("c4env18_outer" if T == "v3" else "c4env18r_outer")),
              "E_rel": E_rel, "ledger_rel": "bms-balancing/docs/LEDGER.md", "request_rel": "bms-balancing/docs/REQ.md",
              "guarded": ["bms-balancing/scripts"] + ([] if T == "v3" else [ENVP_REL]),
              "total_s": total_s, "s10_allot": s10_allot,
              "s0": {"allot": 60.0, "bundled": prod["s0"]["bundled"][:-1] + [E_rel + "/00_bundled_check.json"]},
              "groups": [(k, allots[k], g[k]) for k in ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")],
              "disk_after": ["S2", "S5", "S9"] if disk_after is None else disk_after, "environ": environ}
    plan.update(common)
    if T == "v3":
        plan.update({"N_rel": N_V3, "oct_runner_rel": OCT_REL + "/00_runner.py",
                     "protected_trees": {"bms-balancing/protA": git(repo, "rev-parse", "HEAD:bms-balancing/protA")},
                     "protected_files": {"bms-balancing/protB.txt": sha(repo / "bms-balancing/protB.txt")}})
    else:
        plan.update({"PR": str(PR), "NS_rel": NS_SB, "NE_rel": NE_SB,
                     "protected_trees": {"bms-balancing/protA": git(repo, "rev-parse", "HEAD:bms-balancing/protA"),
                                         NS_SB: git(repo, "rev-parse", f"HEAD:{NS_SB}"), NE_SB: git(repo, "rev-parse", f"HEAD:{NE_SB}")},
                     "protected_files": {"bms-balancing/protB.txt": sha(repo / "bms-balancing/protB.txt"), PF_REL: sha(repo / PF_REL)}})
    if disk_limit is not None:
        plan["disk_limit"] = disk_limit
    (root / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, default=str), encoding="utf-8")
    (root / "run_wrapper.py").write_text(fake_runner or WRAPPER, encoding="utf-8")
    cfg = {"repo": repo, "py": PY, "runner_rel": str(root / "run_wrapper.py"), "outer": sp / ("c4env18_outer" if T == "v3" else "c4env18r_outer"),
           "limits": {"precheck": 90.0, "run": harness_limit or 600.0}, "grace": 2.0}
    if T == "new":
        cfg["sp"] = sp
    return {"T": T, "root": root, "repo": repo, "sp": sp, "R": R, "PR": PR, "E": repo / E_rel, "cfg": cfg, "cert": cert,
            "head0": git(repo, "rev-parse", "HEAD"), "NS": repo / NS_SB, "NE": repo / NE_SB, "plan": plan}


def harness(H, sb: dict, mode: str) -> int:
    """하네스를 샌드박스 cfg 로만 부른다 (stdout 은 버리고 stderr 는 sb['harness_stderr'] 에). 앞뒤로 진짜 SP₀ 가 없는지 본다."""
    cfg = sb["cfg"]
    inside = [str(cfg[k]).startswith(str(sb["root"]) + os.sep) for k in ("outer", "sp") if k in cfg]
    if not inside or not all(inside) or str(cfg["outer"]).startswith(SP0) or str(cfg.get("sp", "")).startswith(SP0):
        raise RuntimeError("하네스 cfg 가 샌드박스 밖을 가리킨다 — 부르지 않는다")
    assert_sp0_absent("harness 앞")
    err = io.StringIO()
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            return H.main([mode], cfg=cfg)
    finally:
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
    """precheck 를 대신해 SP₀ · 출력 폴더만 만든다 (가짜 실행기로 run 상한을 보는 시험 — 새 하네스는 run 에서 출력 폴더를 만들지 않는다)."""
    if sb["T"] == "new":
        sb["sp"].mkdir()
        sb["cfg"]["outer"].mkdir()
