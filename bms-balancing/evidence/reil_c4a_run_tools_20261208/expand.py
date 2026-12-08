"""C4-A 실행 요청서 v2 의 펼침 도구 (stdlib · 요청서 §4 머리 — E1 §115 · §120 의 꼴).

요청서 바이트의 sha256 = 승인 블록의 값을 먼저 대조하고, §4 · §7-3 · §8 의 코드 블록에서 이름표 줄을 찾아 자리표시자만 바꾼 문자열을
도구 출력에 먼저 남긴 뒤 그대로 `bash -c` 로 실행한다 (cwd = 저장소 루트 · env 는 받은 그대로). 다른 글자는 바꾸지 않는다.

usage: /usr/bin/python3.11 -I expand.py <show|run> <이름표> [KEY=VALUE ...]
KEY: T_a · NN (예 §167) · i · x · list (절대 경로를 공백으로) · r0 · r2 · status · summary · title (커밋 제목 — 작은따옴표 없이)
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BMS = REPO / "bms-balancing"
SP = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"
REQ = BMS / "docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md"
REQ_SHA = "cb13b1e589a4da33e5220d300d1e51eb5a28bb9dcd1cacbe2e7014dbce216fce"
E = str(BMS / "evidence/reil_c4a_20261208")
R = SP + "/c4a_restore"
BRANCH = "claude/14-gate-code-review-9qkx05"
ATTR = "<세션의 속성 줄 두 줄 (Co-Authored-By · Claude-Session) — 커밋 메시지 끝에만 · 저장소 파일에는 적지 않아 이 사본에서 가림>"
FIXED = ("<확인>", "<비밀 검사>", "<무자격 git>", "<git 사전 확인>", "<자료 검사>")


def blocks(text):
    out, lines, i, head = [], text.split("\n"), 0, None
    while i < len(lines):
        if lines[i].startswith("#"):
            head = lines[i]
        if lines[i].strip().startswith("```"):
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            out.append((head, lines[i + 1:j]))
            i = j + 1
            continue
        i += 1
    return out


def sq(v):
    return v.replace("'", "'\\''")


def main(argv):
    if len(argv) < 2 or argv[0] not in ("show", "run"):
        sys.stderr.write(__doc__)
        return 2
    mode, lab, kv = argv[0], argv[1], dict(a.split("=", 1) for a in argv[2:])
    b = REQ.read_bytes()
    got = hashlib.sha256(b).hexdigest()
    if got != REQ_SHA:
        sys.stderr.write(f"거부: 요청서 sha {got} ≠ 승인 블록의 {REQ_SHA}\n")
        return 2
    bl = blocks(b.decode("utf-8"))
    cmd_blocks = [ls for h, ls in bl if h and (h.startswith("## 4.") or h.startswith("### 7-3."))]
    fix_blocks = [ls for h, ls in bl if h and h.startswith("## 8.")]
    cmd, fixed = {}, {}
    for ls in cmd_blocks:
        for ln in ls:
            m = re.fullmatch(r"([a-z][0-9]{1,2})  (\S.*)", ln)
            if m:
                cmd[m.group(1)] = m.group(2)
    for ls in fix_blocks:
        for ln in ls:
            m = re.fullmatch(r"\s*(<[^>]+>)\s+(/usr/bin/python3\.11 -I -c '.*')", ln)
            if m:
                fixed[m.group(1)] = m.group(2)
    if sorted(fixed) != sorted(FIXED) or lab not in cmd:
        sys.stderr.write(f"거부: 이름표 {lab!r} 없음 또는 고정 명령 {sorted(fixed)}\n")
        return 2
    s = cmd[lab]
    if s.startswith("[세션 도구]"):
        sys.stderr.write(f"거부: {lab} 는 세션 도구 호출이다 (셸 명령 아님)\n")
        return 2
    if "git commit …" in s:
        t = kv.get("title", "")
        if not t or "'" in t:
            sys.stderr.write("거부: title (작은따옴표 없는 커밋 제목) 이 필요하다\n")
            return 2
        s = s.replace("git commit …", f"git commit -q -m '{t}' -m $'{ATTR}'")
    for k in FIXED:
        s = s.replace(k, fixed[k])
    sub = {"<E>": E, "<R>": R, "<브랜치>": BRANCH, "<요청서 sha>": REQ_SHA}
    for key, ph in (("T_a", "<T_a>"), ("NN", "§NN"), ("i", "<i>"), ("x", "<x>"), ("list", "<목록 x>")):
        if key in kv:
            sub[ph] = kv[key]
    for key, ph in (("r0", "<r0 의 출력>"), ("r2", "<r2 의 출력>"), ("status", "<status>"), ("summary", "<요약>")):
        if key in kv:
            sub[ph] = sq(kv[key])
    for k in sorted(sub, key=len, reverse=True):
        s = s.replace(k, sub[k])
    s = re.sub(r"(?<![A-Za-z0-9_])BMS/", str(BMS) + "/", s)
    s = re.sub(r"(?<![A-Za-z0-9_/])SP/", SP + "/", s)
    left = re.findall(r"<[가-힣A-Za-z_ ]+>", s.replace("< /dev/null", "").replace("2>&1", ""))
    if left or "§NN" in s or re.search(r"(?<![A-Za-z0-9_/.-])(BMS|SP)/", s):
        sys.stderr.write(f"거부: 남은 자리표시자 {left} · §NN {'§NN' in s}\n")
        return 2
    print(f"=== {lab} · 요청서 sha {REQ_SHA[:12]}… 대조 일치 · 펼친 줄 ===", flush=True)
    print(s, flush=True)
    if mode == "show":
        return 0
    print("=== 실행 (bash -c · cwd = 저장소 루트) ===", flush=True)
    r = subprocess.run(["bash", "-c", s], cwd=str(REPO))
    print(f"=== {lab} rc={r.returncode} ===", flush=True)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
