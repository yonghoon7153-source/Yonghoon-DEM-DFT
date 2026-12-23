"""주 세션 — precheck 뒤 · run 전의 확인 (v5 §E-2 ⑥ · 읽기만). 실행 때는 같은 내용을 셸에 바로 넣어 불렀고, 보존하려고 파일로 옮겨 같은 기록에 다시 불렀다."""
import hashlib, json, os, sys
from pathlib import Path
S, O = Path(sys.argv[1]), Path(sys.argv[2]); P = O / "c4env18r_outer/precheck"; A = (S / "approval_commit.txt").read_text().strip()
o = json.loads((P / "outer_return.json").read_text(encoding="utf-8")); so = (P / "stdout.log").read_bytes(); d = json.loads(so); i = d["info"]; idn = d["identity"]
sha = lambda b: hashlib.sha256(b).hexdigest(); se = (P / "stderr.log").read_bytes()
C = [("종료 상태 = 바깥 기록 rc = 0", int((S / "precheck.exit.txt").read_text()) == o["rc"] == 0), ("실행기 rc 0", o.get("rc_runner") == 0), ("문제 0", d["problems"] == []), ("⑥ identity.head = 승인 커밋", idn["head"] == A), ("승인 커밋 = 도입 커밋", idn["approval_commit"] == A),
     ("요청서 sha", idn["request_sha256"] == "19cc0b8ae670aa477fbc1e0c92c666bc17873e819a9176816159c428a4433224"), ("요청 커밋", idn["request_commit"] == "8857ebcd3d95fc2704289655ab297c3bee977d5d"), ("승인 블록 sha", idn["approval_block_sha256"] == "c5310291c3349b750324f819aabec2941f03b39848e97ed74de48e9aadd2f038"),
     ("실행기 · 하네스 sha", idn["runner_sha256"][:8] == "d3366812" and idn["harness_sha256"][:8] == "6e811441"), ("가지 · 작업트리", idn["branch"] == "refs/heads/claude/14-gate-code-review-9qkx05" and idn["worktree"]["toplevel"] == "/home/user/Yonghoon-DEM-DFT"),
     ("user_text", i["approval"]["user_text"] == "v5 실행 승인"), ("로그 크기 · sha = 기록", all(v in json.dumps(o) for v in (sha(so), sha(se)))), ("stderr 0 B", len(se) == 0), ("스테이지 0 · status 0 줄", i["staged_before"] == [] and i["porcelain_lines"] == 0)]
for k, ok in C: print("OK " if ok else "BAD", k)
print({k: o.get(k) for k in ("mode", "rc", "rc_runner", "killed_at_limit", "manual_check", "log_hash_missing", "elapsed_s")}, "· 여유", i["free_bytes"], "· 대조", i["elapsed_s"], "s")
bad = [k for k, ok in C if not ok]; print("BAD", bad); sys.exit(bool(bad))
