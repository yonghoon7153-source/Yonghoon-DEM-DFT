"""주 세션 — run 뒤의 확인 (v5 §E-3 6 + 정정 기록 §4 · 읽기만 · 고치지 않음). 모두 맞을 때만 push 한다."""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
REPO = Path("/home/user/Yonghoon-DEM-DFT"); S = Path(sys.argv[1]); O = Path(sys.argv[2]); A = (S / "approval_commit.txt").read_text().strip(); B = "refs/heads/claude/14-gate-code-review-9qkx05"
E2 = "bms-balancing/evidence/" + [x for x in sys.argv[3:]][0]
def git(*a): return subprocess.run(["git", "--no-replace-objects", "-C", str(REPO), "--no-optional-locks", *a], capture_output=True)
txt = lambda *a: git(*a).stdout.decode("utf-8", "replace").strip()
sha = lambda b: hashlib.sha256(b).hexdigest()
P = O / "c4env18r_outer/run"; o = json.loads((P / "outer_return.json").read_text(encoding="utf-8")); ex = int((S / "run.exit.txt").read_text())
ac = sorted(O.rglob("11_after_commit.json")); a = json.loads(ac[0].read_text(encoding="utf-8")) if len(ac) == 1 else {}
logs = {n: (P / n).read_bytes() for n in ("stdout.log", "stderr.log")}; js = json.dumps(o)
c = a.get("commit") or {}; new = c.get("new_sha"); files = txt("diff", "--name-only", "--no-renames", A, "HEAD").split("\n"); tree = txt("ls-tree", "-r", "HEAD", "--", E2).split("\n")
disk = {str(p.relative_to(REPO)): p for p in (REPO / E2).rglob("*") if p.is_file()}
blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
same = {t.split("\t", 1)[1]: t.split()[2] for t in tree if t} == {k: blob(p.read_bytes()) for k, p in disk.items()}
C = [("하네스 프로세스 종료 상태 0", ex == 0), ("바깥 기록 rc = 종료 상태", o["rc"] == ex), ("rc_runner 0", o["rc_runner"] == 0), ("log_hash_missing 빈 목록", o["log_hash_missing"] == []), ("manual_check 없음", o.get("manual_check") is None), ("상한에서 끊기지 않음 · 남은 자손 0", o["killed_at_limit"] is False),
     ("로그 둘의 sha = 기록", all(sha(b) in js for b in logs.values())), ("로그 둘의 크기 = 기록", all(str(len(b)) in js for b in logs.values())), ("11_after_commit.json 하나", len(ac) == 1), ("ok 참", a.get("ok") is True), ("publish_state 게시됨", c.get("publish_state") == "게시됨"),
     ("real_index_reset 참", c.get("real_index_reset") is True), ("real_index_e2_left 0", c.get("real_index_e2_left") == 0), ("real_index_staged_after 목록", isinstance(c.get("real_index_staged_after"), list)),
     ("대체 ref 0 · 접붙임 없음", not txt("for-each-ref", "refs/replace/") and not os.path.lexists(REPO / ".git/info/grafts")), ("new_sha = 가지 값 = HEAD", bool(new) and new == txt("rev-parse", B) == txt("rev-parse", "HEAD")), ("HEAD 의 가지 = 승인된 가지", txt("symbolic-ref", "HEAD") == B),
     ("부모 = 승인 커밋 (하나)", txt("rev-list", "--parents", "-n", "1", "HEAD").split()[1:] == [A]), ("바뀐 파일 = E2 뿐", bool(files) and all(f.startswith(E2 + "/") for f in files)), ("E2 디스크 = 커밋", same and len(disk) == len(files)),
     ("기본 index 의 스테이지 0", git("diff", "--cached", "--no-renames", "--name-only").stdout == b""), ("작업트리 깨끗", git("status", "--porcelain", "--untracked-files=all").stdout == b""), ("잠금 파일 0", not [p for p in (REPO / ".git/index.lock", REPO / ".git/HEAD.lock", REPO / ".git" / (B + ".lock")) if os.path.lexists(p)]),
     ("commit 칸: 새 커밋 참 · 서명 참 · 바뀐 파일 집합 같음 · 시간 초과 아님", c.get("new_commit") is True and c.get("signed") is True and c.get("changed_files_match") is True and c.get("timed_out") is False), ("stopped 없음 · followups 0 · 보호 경로 변경 0 · 보류 아님", a.get("stopped") is None and a.get("followups") == [] and a.get("protected_changed") == [] and a.get("adoption_hold") == {"hold": False, "reasons": []}),
     ("STOP.json 없음", not (REPO / E2 / "STOP.json").exists())]
print(time.strftime("%FT%TZ", time.gmtime()), "· 새 커밋", new, "· E2 파일", len(files), "· 기록 자리", [str(x.relative_to(O)) for x in ac])
for k, ok in C: print("OK " if ok else "BAD", k)
print({k: v for k, v in a.items() if k not in ("staged", "files")} if len(json.dumps(a)) < 4000 else {k: (v if len(json.dumps(v, ensure_ascii=False)) < 200 else "…") for k, v in a.items()})
print({k: o.get(k) for k in ("mode", "rc", "rc_runner", "killed_at_limit", "elapsed_s", "t_rel")})
bad = [k for k, ok in C if not ok]; print("BAD", bad); sys.exit(bool(bad))
