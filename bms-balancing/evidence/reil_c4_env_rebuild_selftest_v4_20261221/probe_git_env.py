"""git 동작 탐침 (주 세션 · 2026-12-22 · 요청서 v4 §C ④ · Q20 의 재료) — 실행기가 거부하지 않는 GIT_* 이름이 게시 대상이나 기본 index 를 바꾸는가.

  /usr/bin/python3.11 -I -B probe_git_env.py        (임시 저장소만 · 진짜 저장소 · 네트워크 0)

- 대상 이름 = `git rev-parse --local-env-vars` 가 내는 이름 가운데 실행기 · 하네스의 재지정 거부 목록 (REDIRECT_VARS 일곱) 에 없는 것 전부. 이름마다 그럴듯한 값
  하나 이상을 넣고 실행기의 읽기 (`rev-parse <작업트리 넷> <가지> HEAD --symbolic-full-name HEAD` — read_refs 와 같은 argv) · 기본 index 관측 (`diff --cached
  --name-only --no-renames -z`) · 조상 판정 (`merge-base --is-ancestor <앞 커밋> HEAD` — 승인 블록 대조가 쓴다) 을 아무것도 안 넣은 값과 견준다.
- 견주는 짝으로 거부 목록 일곱도 같은 방식으로 본다 (왜 거부하는지 — 읽기나 index 경로가 바뀌는 것).
- rc 0 = 거부하지 않는 이름 가운데 읽기 · 관측을 바꾼 것 0. 조상 판정만 바꾼 것은 따로 적는다 (판정이 달라지면 precheck 의 승인 대조가 달라질 수 있다).
"""
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REDIRECT = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE")
TARGET_ARGS = ("--show-toplevel", "--absolute-git-dir", "--path-format=absolute", "--git-common-dir", "--git-path", "index")
BASE_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def git(repo, *a, extra=None, check=False):
    return subprocess.run(["git", "-C", str(repo), "--no-optional-locks", *a], capture_output=True, text=True, env={**BASE_ENV, **(extra or {})},
                          check=check, timeout=60)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="probe_git_env_") as tmp:
        tmp = Path(tmp)
        repo, other = tmp / "r", tmp / "other"
        for d in (repo, other):
            subprocess.run(["git", "init", "-q", str(d)], check=True, env=BASE_ENV)
            for k, v in (("user.email", "probe@example.invalid"), ("user.name", "probe"), ("commit.gpgsign", "false")):
                git(d, "config", k, v, check=True)
            for n in ("a", "b"):
                (d / n).write_text(f"{n} in {d.name}\n", encoding="utf-8")
                git(d, "add", n, check=True)
                git(d, "commit", "-q", "-m", n, check=True)
        br = git(repo, "symbolic-ref", "HEAD", check=True).stdout.strip()
        head, prev = (git(repo, "rev-parse", x, check=True).stdout.strip() for x in ("HEAD", "HEAD~1"))
        (tmp / "shallow").write_text(head + "\n", encoding="utf-8")
        (tmp / "graft").write_text(head + "\n", encoding="utf-8")               # HEAD 를 부모 없는 커밋으로 보는 접붙임
        (tmp / "wt").mkdir()

        def look(extra):
            r = git(repo, "rev-parse", *TARGET_ARGS, br, "HEAD", "--symbolic-full-name", "HEAD", extra=extra)
            c = git(repo, "diff", "--cached", "--name-only", "--no-renames", "-z", extra=extra)
            a = git(repo, "merge-base", "--is-ancestor", prev, "HEAD", extra=extra)
            return {"read": (r.returncode, r.stdout), "cached": (c.returncode, c.stdout), "ancestor": a.returncode}

        base = look({})
        print(f"probe_git_env.py sha256 {hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}")
        print(subprocess.run(["git", "--version"], capture_output=True, text=True, env=BASE_ENV).stdout.strip())
        print(f"기준: 읽기 rc {base['read'][0]} · {len(base['read'][1].splitlines())} 줄 · 관측 rc {base['cached'][0]} · 스테이지 {base['cached'][1]!r} · 조상 rc {base['ancestor']}")
        local = subprocess.run(["git", "rev-parse", "--local-env-vars"], capture_output=True, text=True, env=BASE_ENV, cwd=str(repo)).stdout.split()
        rest = [n for n in local if n not in REDIRECT]
        print(f"--local-env-vars {len(local)} · 그 가운데 거부 목록 밖 {len(rest)}: {' · '.join(rest)}")
        wt = str(tmp / "wt")
        trials = {
            "GIT_CONFIG": [{"GIT_CONFIG": "/dev/null"}],
            "GIT_CONFIG_PARAMETERS": [{"GIT_CONFIG_PARAMETERS": f"'core.worktree'='{wt}'"}, {"GIT_CONFIG_PARAMETERS": "'core.bare'='true'"}],
            "GIT_CONFIG_COUNT": [{"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": k, "GIT_CONFIG_VALUE_0": v}
                                 for k, v in (("core.worktree", wt), ("core.bare", "true"), ("diff.renames", "true"), ("diff.external", "/bin/false"))],
            "GIT_IMPLICIT_WORK_TREE": [{"GIT_IMPLICIT_WORK_TREE": "0"}],
            "GIT_GRAFT_FILE": [{"GIT_GRAFT_FILE": str(tmp / "graft")}],
            "GIT_NO_REPLACE_OBJECTS": [{"GIT_NO_REPLACE_OBJECTS": "1"}],
            "GIT_REPLACE_REF_BASE": [{"GIT_REPLACE_REF_BASE": "refs/other/"}],
            "GIT_PREFIX": [{"GIT_PREFIX": "sub/"}],
            "GIT_SHALLOW_FILE": [{"GIT_SHALLOW_FILE": str(tmp / "shallow")}],
        }
        missing = [n for n in rest if n not in trials]
        bad, anc = [], []
        for n in rest:
            for extra in trials.get(n, []):
                got = look(extra)
                changed = [k for k in ("read", "cached") if got[k] != base[k]]
                note = "같음" if not changed else f"바뀜 {changed}"
                if got["ancestor"] != base["ancestor"]:
                    note += f" · 조상 판정 rc {base['ancestor']} → {got['ancestor']}"
                    anc.append(n)
                if changed:
                    bad.append(n)
                shown = " ".join(f"{k}={v}" for k, v in extra.items()).replace(str(tmp), "<임시>")
                print(f"거부 안 함 {n}: {shown} → {note}")
        git_other = str(other / ".git")
        pairs = {"GIT_DIR": git_other, "GIT_WORK_TREE": wt, "GIT_INDEX_FILE": str(tmp / "alt_index"), "GIT_COMMON_DIR": git_other,
                 "GIT_OBJECT_DIRECTORY": str(other / ".git/objects"), "GIT_ALTERNATE_OBJECT_DIRECTORIES": str(other / ".git/objects"), "GIT_NAMESPACE": "ns"}
        for n in REDIRECT:
            got = look({n: pairs[n]})
            changed = [k for k in ("read", "cached", "ancestor") if got[k] != base[k]]
            print(f"거부함 {n}: {pairs[n]} → ".replace(str(tmp), "<임시>") + (f"바뀜 {changed}" if changed else "이 탐침에서는 같음 (그래도 거부 — §194 Z3)"))
        print(f"거부 목록 밖 {len(rest)} 이름 · 시험하지 않은 이름 {missing} · 읽기 · 관측을 바꾼 이름 {sorted(set(bad))} · 조상 판정만 바꾼 이름 {sorted(set(anc) - set(bad))}")
        return 0 if not bad and not missing else 1


if __name__ == "__main__":
    sys.exit(main())
