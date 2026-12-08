"""원장 §167 (C4-A 실행 승인 §) + 보존 규칙 한 줄 — HEAD 바이트가 앞머리 · 승인 블록은 §167 안에 정확히 하나 · c4env 울타리 1 회.
usage: /usr/bin/python3.11 -I build_ledger167.py <T_a> <r0> <r2> <status> <summary>"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
REL = "bms-balancing/docs/REIL_PREREQUISITES_STATUS_20261004.md"
GA = REPO / "bms-balancing/.gitattributes"
L = REPO / REL
REQ_SHA = "cb13b1e589a4da33e5220d300d1e51eb5a28bb9dcd1cacbe2e7014dbce216fce"
APPROVAL = {"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": "C4-A phase_a 실자료 실행 1 회",
            "execution_request": {"path": "docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md", "sha256": REQ_SHA}, "user_text": "ㄱㄱ"}
GA_LINES = ("# 2026-12-08: REIL C4-A phase_a 실자료 실행의 증거 폴더 (원장 §167 승인 · 실행 요청서 v2 · 요청서 §7 — 기록 · 복사본 · run/ 의 바이트 그대로)\n"
            "evidence/reil_c4a_20261208/** -text\n")


def section_bytes(lb: bytes, s: str):
    pt = lb.split(b"\n")
    ln = [x + b"\n" for x in pt[:-1]] + ([pt[-1]] if pt[-1] else [])
    at = [i for i, x in enumerate(ln) if x.startswith(("## " + s + " ").encode())]
    assert len(at) == 1, at
    k = next((q for q in range(at[0] + 1, len(ln)) if ln[q].startswith("## §".encode())), len(ln))
    return b"".join(ln[at[0]:k])


def main(argv):
    t_a, r0, r2, status, summary = int(argv[0]), argv[1], argv[2], argv[3], argv[4]
    utc = subprocess.run(["date", "-u", "-d", f"@{t_a}", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True, check=True).stdout.strip()
    blk = json.dumps(APPROVAL, ensure_ascii=False)
    sec = f"""
## §167 C4-A phase_a 실자료 실행 승인 — 1저자 원문 "ㄱㄱ" · 실행 요청서 v2 (`cb13b1e5…`) · T_a {t_a} ({utc} · 덧붙임 — 위 §0–§166 은 그대로)

- **1저자 원문 (2026-12-08):** "ㄱㄱ" — 주 세션의 물음 ("재검토 없이 v2 로 실행할까요? … 바로 실행: "ㄱㄱ" · 좁은 재검토: "좁게 다시 보내"") 에 대한 답이다. 그 앞:
  §165 (1저자 "ㅇㅇ ㄱㄱ" · "만약에 문제가 없다면" — 차단 0 이면 재검토 없이 실행) · §166 (agy `[agy · 대조 중]` `ACCEPT_IF` · 차단 0 · `EXR-IF1` 이 명령 줄을 바꿔 §165 규칙 1 의
  셋째 → 1저자에게 물음) · 1저자가 "다시 보내는 걸 이번에는 권고 안하는이유" 를 묻고 주 세션이 두 쪽의 까닭 (권고 · 그래도 다시 보낼 이유) 을 적어 답한 뒤의 답.
- **권한 상태 (요청서 §1-5 사람 · `EXR-N3`):** 주 세션이 "권한 설정을 바꾸지 않으셨다면 그대로 괜찮습니다 · 바꾸셨다면 답할 때 알려 주세요" 라고 물었고 1저자는 바꿨다는 말 없이 답했다 —
  이 세션의 셸 · 파일 도구는 카드 없이 돈다 (카드는 원격 도구 `add_repo` 에서만 — a0 앞).
- **승인 범위:** 실행 요청서 v2 (`docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md` · 115,589 B · sha256 `{REQ_SHA}`) §4 의 r0 → g3 · h1 · §7-3 의 커밋 관문 · 결과 § · 결과
  검토 발송문 — 첫 예상 밖 결과에서 멈춤 · 재시도 0 (g3 의 push 만 §8). C4-B 0 · COMSOL 보류 그대로.
- **읽기 경로 (r0–r3 · a0 앞 · 시계 밖):** r0 `{r0}` · r1 `add_repo` (owner `REIL-UConn` · access `read`) → `{status}` — {summary} · r2 `{r2}` · r3 → `SP/c4a_read_path.json` (rc 0 · 도구가 알려 준
  clone 명령 실행 0).
- **시각:** T_a = {t_a} ({utc}) · T_end = T_a + 36,000 = {t_a + 36000} · T_end − R = {t_a + 36000 - 1800} · 착수 상한 S0 ≤ T_a + 5,400 = {t_a + 5400}.
- **자리표시자 값:** `§NN` = §167 · `<요청서 sha>` = `{REQ_SHA}` · `<E>` = `/home/user/Yonghoon-DEM-DFT/bms-balancing/evidence/reil_c4a_20261208` · `<R>` = `SP/c4a_restore` ·
  `SP` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad` · `<브랜치>` = `claude/14-gate-code-review-9qkx05`.
- **보존 규칙:** `bms-balancing/.gitattributes` 에 `evidence/reil_c4a_20261208/** -text` (이 커밋 · `<E>` 의 바이트보다 먼저).
- **실행 방식 (요청서 §4 머리):** `SP/c4a_run/expand.py` (stdlib 펼침 도구) 가 요청서 바이트의 sha 를 대조하고, 이름표 줄의 자리표시자만 바꾼 문자열을 도구 출력에 먼저 남긴 뒤 `bash -c` 로
  실행한다 · cwd = 저장소 루트 · 줄마다 셸 도구의 새 호출 하나.
- **원장 불변:** 이 § 는 원장의 마지막 § 다 — a → h1 동안 원장을 바꾸지 않는다 · 실행 뒤의 재절단은 이 커밋의 원장 바이트에서 한다 (요청서 §1-4).

```c4a-approval
{blk}
```
"""
    head = subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:{REL}"], capture_output=True, check=True).stdout
    assert L.read_bytes() == head, "작업 파일이 HEAD 와 다르다"
    hs = head.decode("utf-8")
    assert head.endswith(b".\n") and not head.endswith(b"\n\n") and "## §167" not in hs and "## §166" in hs
    ga_head = subprocess.run(["git", "-C", str(REPO), "show", "HEAD:bms-balancing/.gitattributes"], capture_output=True, check=True).stdout
    assert GA.read_bytes() == ga_head and ga_head.endswith(b"\n") and b"evidence/reil_c4a_20261208/" not in ga_head
    with open(L, "ab") as f:
        f.write(sec.encode("utf-8"))
    with open(GA, "ab") as f:
        f.write(GA_LINES.encode("utf-8"))
    after = L.read_bytes()
    assert after == head + sec.encode("utf-8")
    assert after.decode("utf-8").count("```c4env-reseal-approval") == 1
    s167 = section_bytes(after, "§167")
    opens = [x for x in s167.decode("utf-8").split("\n") if x.strip().startswith("```c4a-approval")]
    assert len(opens) == 1 and opens[0].strip() == "```c4a-approval", opens
    body = s167.decode("utf-8").split("```c4a-approval\n", 1)[1].split("\n```", 1)[0]
    doc = json.loads(body, object_pairs_hook=lambda ps: dict(ps) if len({k for k, _ in ps}) == len(ps) else (_ for _ in ()).throw(ValueError("중복 키")))
    assert doc == APPROVAL and set(doc) == {"kind", "decision", "scope", "execution_request", "user_text"}
    print(json.dumps({"ok": True, "ledger_bytes": [len(head), len(after)], "section": "§167", "section_sha256": hashlib.sha256(s167).hexdigest(),
                      "section_bytes": len(s167), "ledger_sha256": hashlib.sha256(after).hexdigest(), "T_a": t_a, "utc": utc}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
