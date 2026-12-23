"""주 세션 — precheck 직전의 사람 확인 (v5 §E-3 4 + 정정 기록 §2 · 읽기만 · 이름만). 하나라도 아니면 rc 1 → 부르지 않고 묻는다."""
import hashlib, importlib.util, os, re, subprocess, sys, time
from pathlib import Path
REPO = Path("/home/user/Yonghoon-DEM-DFT"); A = sys.argv[1]; COR = "bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v5_CORRECTION_20261223.md"
spec = importlib.util.spec_from_file_location("r", REPO / "bms-balancing/scripts/reil_c4_env_rebuild_run.py"); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M); plan = M.production_plan()
def git(*a): return subprocess.run(["git", "-C", str(REPO), "--no-optional-locks", *a], capture_output=True)
out = lambda *a: git(*a).stdout.decode("utf-8", "replace").strip()
names = [n for n in git("config", "--local", "--includes", "--name-only", "-z", "--list").stdout.decode().split("\0") if n]
ent = [e for e in git("ls-files", "-s", "-v", "-z").stdout.split(b"\0") if e]
locks = [str(p.relative_to(REPO)) for p in [REPO / ".git/index.lock", REPO / ".git/HEAD.lock", REPO / ".git/packed-refs.lock", REPO / ".git/config.lock", *(REPO / ".git/refs/heads").rglob("*.lock")] if os.path.lexists(p)]
doc = git("show", f"HEAD:{COR}").stdout; sp = plan["sp"]; b = "refs/heads/claude/14-gate-code-review-9qkx05"
R = [("작업트리 깨끗 (추적 안 된 것 포함)", git("status", "--porcelain", "--untracked-files=all").stdout == b""),
     ("HEAD = 승인 커밋", out("rev-parse", "HEAD") == A), ("가지 = 승인된 가지", out("symbolic-ref", "HEAD") == b), ("origin = 승인 커밋", out("rev-parse", "refs/remotes/origin/claude/14-gate-code-review-9qkx05") == A),
     ("잠금 파일 0", not locks), ("git 2.43.0", out("--version") == "git version 2.43.0"), ("허용 밖 GIT_* 0", M.foreign_git_env(os.environ) == []),
     ("LD_* 이름 0", not [k for k in os.environ if k.startswith("LD_")]), ("__pycache__ 없음 (도구 · 스크립트)", not any(os.path.lexists(REPO / p / "__pycache__") for p in ("degradation-degeneracy/tools", "bms-balancing/scripts"))),
     ("저장소 설정 filter.* 0 · diff.*.textconv 0", not [n for n in names if re.match(r"(?i)filter\.|diff\..+\.textconv$", n)]), ("서브모듈 0 · 숨김 표시 0", bool(ent) and all(e[:2] == b"H " and e[2:9] != b"160000 " for e in ent)),
     ("대체 ref 0 · 접붙임 없음", not out("for-each-ref", "refs/replace/") and not os.path.lexists(REPO / ".git/info/grafts")),
     ("정정 기록 HEAD 바이트 = 승인 § 의 sha", hashlib.sha256(doc).hexdigest() == "8c38ffc11276e86241877a57ea9d2f9b6ba3830c5229413cabb607ffcdeac70c" and f"`{hashlib.sha256(doc).hexdigest()}`" in git("show", f"HEAD:{plan['ledger_rel']}").stdout.decode().split("\n## §203 ")[1]),
     ("SP0 없음 · 부모는 진짜 폴더", not os.path.lexists(sp) and sp.parent.is_dir() and os.path.realpath(sp.parent) == str(sp.parent)), ("E2 없음", not os.path.lexists(REPO / plan["E_rel"]))]
print(time.strftime("%FT%TZ", time.gmtime()), "· index 칸", len(ent), "· 설정 이름", len(names))
for k, ok in R: print("OK " if ok else "BAD", k)
print("다른 프로세스 (이 저장소를 작업 폴더로 쓰는 것):")
for p in Path("/proc").iterdir():
    if p.name.isdigit() and int(p.name) != os.getpid():
        try: cwd = os.readlink(p / "cwd"); cmd = (p / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")[:110]
        except OSError: continue
        if cwd.startswith(str(REPO)): print("  ", p.name, cmd)
bad = [k for k, ok in R if not ok]; print("BAD", bad); sys.exit(bool(bad))
