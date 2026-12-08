"""C4-A 실행 요청서 (v2) 의 정적 검사 — v1 판 check_request.py 를 v2 (EXR-IF1 · N1–N3) 에 맞춘 사본 (stdlib · 대상 저장소 코드를 import · 실행하지 않는다 · 쓰기는 SP/c4a_exec/fixture 아래만).

usage: /usr/bin/python3.11 -I check_request.py <consts.json> <request.md> <template.md>

검사:
  L  명령 블록 (§4 · §7-3) 의 물리 줄 — 이름표 하나 + 공백 둘 + 완전한 명령 · 줄 끝 `\\` 없음 · here-document 없음 · `→` 없음 · 이름표 중복 0
  F  §8 의 고정 명령 다섯 — 이름 · `/usr/bin/python3.11 -I -c '…'` 꼴 · `<확인>` = 템플릿 §8 의 글자
  P  python `-c` 본문 — 모두 ast.parse 통과 (r3 = 템플릿 d3 의 글자)
  B  자리표시자를 시험 값으로 펼친 줄 — `bash -n` 통과 · 남은 자리표시자 0
  T  합성 시험 — <자료 검사> · <비밀 검사> · <무자격 git> (exec 대신 이름) · b6 printf → 외곽 overall 규칙 · h1
  S  파일 집합 · 상수 결합 · 판정기 항목 수 (AST) · 줄 번호 인용 표본
  X  § 절단의 덧붙임 민감성 (원장 바이트로 메모리 안에서만)
"""
import ast
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BMS = REPO / "bms-balancing"
SP = "/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad"
FIX = Path(SP) / "c4a_exec" / "fixture"
EV = str(BMS / "evidence" / "reil_c4a_20261208")
PY = "/usr/bin/python3.11"
RESULTS = []


def rec(cat, name, ok, detail=""):
    RESULTS.append({"cat": cat, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'OK' if ok else 'FAIL'}] {cat} {name}" + (f" — {detail}" if detail else ""))


def blocks(text):
    """``` 블록 → [(시작 줄 번호, 태그, [줄])] 와 각 블록 앞의 가장 가까운 제목."""
    out, lines, i, head = [], text.split("\n"), 0, None
    while i < len(lines):
        s = lines[i].strip()
        if lines[i].startswith("#"):
            head = lines[i]
        if s.startswith("```"):
            tag = s[3:].strip()
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            out.append((i + 1, tag, lines[i + 1:j], head))
            i = j + 1
            continue
        i += 1
    return out


def py_codes(line):
    """줄 안의 `python3.11 … -c '<본문>'` 본문들 (본문에 작은따옴표 없음을 전제 — 있으면 FAIL)."""
    codes = []
    for m in re.finditer(r"/usr/bin/python3\.11 -I(?: -B)? -c '", line):
        start = m.end()
        end = line.find("'", start)
        codes.append(line[start:end] if end > 0 else None)
    return codes


def main():
    C = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    req_path, tpl_path = Path(sys.argv[2]), Path(sys.argv[3])
    text, tpl = req_path.read_text(encoding="utf-8"), tpl_path.read_text(encoding="utf-8")
    B = blocks(text)
    sec4 = [b for b in B if b[1] == "" and b[3] and b[3].startswith("## 4.")]
    sec73 = [b for b in B if b[1] == "" and b[3] and b[3].startswith("### 7-3.")]
    sec8 = [b for b in B if b[1] == "" and b[3] and b[3].startswith("## 8.")]
    rec("L", "블록 위치", len(sec4) == 1 and len(sec73) == 1 and len(sec8) == 1, f"§4 {len(sec4)} · §7-3 {len(sec73)} · §8 {len(sec8)}")
    cmd = {}
    labels = []
    for blk in (sec4[0], sec73[0]):
        for ln in blk[2]:
            if not ln.strip():
                continue
            m = re.fullmatch(r"([a-z][0-9]{1,2})  (\S.*)", ln)
            if not m:
                rec("L", "이름표 꼴", False, ln[:80])
                continue
            lab, body = m.group(1), m.group(2)
            labels.append(lab)
            cmd[lab] = body
            if body.rstrip().endswith("\\") or "<<" in body or "→" in body:
                rec("L", f"{lab} 물리 줄", False, "줄 연속 · here-doc · → 가 있다")
    n4 = len([l for l in sec4[0][2] if l.strip()])
    n73 = len([l for l in sec73[0][2] if l.strip()])
    rec("L", "이름표 중복 0", len(labels) == len(set(labels)), f"줄 {len(labels)} (§4 {n4} · §7-3 {n73}) · 이름표 {sorted(set(labels))}")
    # 고정 명령
    fixed = {}
    for ln in sec8[0][2]:
        m = re.fullmatch(r"\s*(<[^>]+>)\s+(/usr/bin/python3\.11 -I -c '.*')", ln)
        if m:
            fixed[m.group(1)] = m.group(2)
    rec("F", "고정 명령 다섯", sorted(fixed) == sorted(["<확인>", "<비밀 검사>", "<무자격 git>", "<git 사전 확인>", "<자료 검사>"]), str(sorted(fixed)))
    frag = lambda b: b[b.index("s = re.compile("):b.index("e.update(S);") + len("e.update(S);")] if "s = re.compile(" in b and "e.update(S);" in b else None  # noqa: E731
    rec("F", "<무자격 git> · <git 사전 확인> 의 env 조각이 글자까지 같다", frag(fixed.get("<무자격 git>", "")) is not None
        and frag(fixed.get("<무자격 git>", "")) == frag(fixed.get("<git 사전 확인>", "")), str(len(frag(fixed.get("<무자격 git>", "")) or "")))
    tpl_confirm = re.search(r"^  (/usr/bin/python3\.11 -I -c 'import json, os, re, sys; n = sorted\(k for k in os\.environ.*)$", tpl, re.M).group(1)
    rec("F", "<확인> = 템플릿 §8 글자", fixed.get("<확인>") == tpl_confirm)
    tpl_d3 = re.search(r"^d3  (/usr/bin/python3\.11 -I -c '.*?') '<d0 의 출력>'", tpl, re.M).group(1)
    r3_code = cmd["r3"].split(" '<r0 의 출력>'")[0]
    rec("P", "r3 본문 = 템플릿 d3 본문", r3_code == tpl_d3)
    # python 본문의 AST
    n_py = 0
    for name, body in list(cmd.items()) + list(fixed.items()):
        for code in py_codes(body):
            n_py += 1
            try:
                ast.parse(code)
                ok = code is not None
            except SyntaxError as e:
                ok = False
                rec("P", f"{name} ast", False, str(e))
            if not ok:
                rec("P", f"{name} ast", False, "본문 추출 실패")
    rec("P", "python -c 본문 AST", True, f"{n_py} 개 (명령 줄 안 · 고정 명령 다섯 포함 — 펼치기 전)")
    # 펼침
    sub = {"<확인>": fixed["<확인>"], "<비밀 검사>": fixed["<비밀 검사>"], "<무자격 git>": fixed["<무자격 git>"], "<git 사전 확인>": fixed["<git 사전 확인>"], "<자료 검사>": fixed["<자료 검사>"],
           "<E>": EV, "<R>": SP + "/c4a_restore", "<T_a>": "1796000000", "§NN": "§199", "<요청서 sha>": "0" * 64,
           "<브랜치>": "claude/14-gate-code-review-9qkx05", "<i>": "1", "<x>": "b", "<목록 x>": f"{EV}/00_outer.py {EV}/00_overall.json",
           "<status>": "public_served", "<요약>": "status=read_available", "<r0 의 출력>": "2026-12-09T00:00:00Z", "<r2 의 출력>": "2026-12-09T00:01:00Z"}

    def expand(body):
        s = body.replace("git commit …", "git commit -q -m t")
        for k in sorted(sub, key=len, reverse=True):
            if k.startswith("<") and k in ("<확인>", "<비밀 검사>", "<무자격 git>", "<git 사전 확인>", "<자료 검사>"):
                s = s.replace(k, sub[k])
        for k in sorted(sub, key=len, reverse=True):
            if k not in ("<확인>", "<비밀 검사>", "<무자격 git>", "<git 사전 확인>", "<자료 검사>"):
                s = s.replace(k, sub[k])
        s = re.sub(r"(?<![A-Za-z0-9_])BMS/", str(BMS) + "/", s)
        s = re.sub(r"(?<![A-Za-z0-9_/])SP/", SP + "/", s)
        return s

    FIX.mkdir(parents=True, exist_ok=True)
    bad_left, bash_bad = [], []
    expanded = {}
    for lab, body in cmd.items():
        if body.startswith("[세션 도구]"):
            continue
        s = expand(body)
        expanded[lab] = s
        if re.search(r"<[가-힣A-Za-z_ ]+>", s.replace("< /dev/null", "").replace("2>&1", "")) or "§NN" in s or re.search(r"(?<![A-Za-z0-9_/.-])(BMS|SP)/", s):
            bad_left.append(lab)
        f = FIX / f"line_{lab}.sh"
        f.write_text(s + "\n", encoding="utf-8")
        r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            bash_bad.append((lab, r.stderr.strip()[:200]))
    rec("B", "남은 자리표시자 0", not bad_left, str(bad_left))
    rec("B", "bash -n", not bash_bad, f"{len(expanded)} 줄 · 실패 {bash_bad}")
    # 펼친 뒤의 python 본문도 AST (BMS · SP 가 문자열 안에서 바뀐 뒤)
    bad_ast = []
    for lab, s in expanded.items():
        for code in py_codes(s):
            try:
                ast.parse(code)
            except SyntaxError as e:
                bad_ast.append((lab, str(e)))
    rec("P", "펼친 뒤 python 본문 AST", not bad_ast, str(bad_ast))

    # ---------------------------------------------------------------- T 합성 시험
    def run_cmd(command, args, env=None):
        argv = shlex.split(command) + list(args)
        return subprocess.run(argv, capture_output=True, text=True, env=env)

    # <자료 검사>
    dc = fixed["<자료 검사>"]
    d1 = FIX / "dc_wrong"
    shutil.rmtree(d1, ignore_errors=True)
    d1.mkdir()
    (d1 / "LFP_Data.xlsx").write_bytes(b"not the data\n")
    (d1 / "util_LFP.py").write_bytes(b"# not util\n")
    out1 = FIX / "dc_wrong.json"
    out1.unlink(missing_ok=True)
    r = run_cmd(dc, [str(d1), str(out1)])
    j1 = json.loads(out1.read_text()) if out1.exists() else {}
    rec("T", "<자료 검사> 바이트 다름 → rc 1 · 기록", r.returncode == 1 and j1.get("ok") is False and j1.get("names") == ["LFP_Data.xlsx", "util_LFP.py"], r.stdout.strip()[:160])
    r2 = run_cmd(dc, [str(d1), str(out1)])
    rec("T", "<자료 검사> 기록이 이미 있으면 예외 (x 배타)", r2.returncode != 0 and "FileExistsError" in r2.stderr)
    d2 = FIX / "dc_extra"
    shutil.rmtree(d2, ignore_errors=True)
    shutil.copytree(d1, d2)
    (d2 / "git").mkdir()
    out2 = FIX / "dc_extra.json"
    out2.unlink(missing_ok=True)
    r = run_cmd(dc, [str(d2), str(out2)])
    rec("T", "<자료 검사> 여분 항목 → rc 1", r.returncode == 1)
    d3 = FIX / "dc_link"
    if d3.is_symlink() or d3.exists():
        d3.unlink()
    d3.symlink_to(d1)
    out3 = FIX / "dc_link.json"
    out3.unlink(missing_ok=True)
    r = run_cmd(dc, [str(d3), str(out3)])
    j3 = json.loads(out3.read_text()) if out3.exists() else {}
    rec("T", "<자료 검사> 폴더 링크 → rc 1", r.returncode == 1 and j3.get("dir_is_link") is True)
    # 기대값만 합성 파일의 값으로 바꾼 사본 → rc 0 (식의 참 경로)
    want = {n: [len((d1 / n).read_bytes()), hashlib.sha256((d1 / n).read_bytes()).hexdigest()] for n in ("LFP_Data.xlsx", "util_LFP.py")}
    dc_var = dc
    dc_var = dc_var.replace('[10841377, "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1"]', json.dumps(want["LFP_Data.xlsx"]))
    dc_var = dc_var.replace('[33754, "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76"]', json.dumps(want["util_LFP.py"]))
    out4 = FIX / "dc_ok.json"
    out4.unlink(missing_ok=True)
    r = run_cmd(dc_var, [str(d1), str(out4)])
    rec("T", "<자료 검사> 기대값만 바꾼 사본 → rc 0", dc_var != dc and r.returncode == 0 and json.loads(out4.read_text()).get("ok") is True)

    # <비밀 검사>
    sc = fixed["<비밀 검사>"]
    targets = [str(BMS / "docs/REIL_PREREQUISITES_STATUS_20261004.md"), str(BMS / ".gitattributes"), str(req_path),
               str(BMS / "evidence/reil_c4e1_20261106/04_fetch.stdout.log"), str(BMS / "evidence/reil_c4e1_20261106/04_fetch.meta.json"),
               str(BMS / "evidence/reil_c4e1_20261106/05_run.meta.json"), str(BMS / "evidence/reil_c4e1_20261106/00_start.txt"),
               str(BMS / "evidence/reil_c4e1_20261106/03_read_path.json")]
    notes = Path(req_path).with_name("DRAFT_NOTES.md")
    if notes.exists():
        targets.append(str(notes))
    r = run_cmd(sc, targets)
    rec("T", "<비밀 검사> 원장 · .gitattributes · 요청서 · E1 기록 · 노트 → hits 0", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:])
    tok = FIX / "fake_token.txt"
    fake = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
    tok.write_text(f"x = {fake}\n")
    r = run_cmd(sc, [str(tok)])
    rec("T", "<비밀 검사> 합성 토큰 → rc 1 · 값 출력 0", r.returncode == 1 and "gh_token" in r.stdout and fake not in r.stdout and fake not in r.stderr)
    envf = FIX / "fake_env_value.txt"
    envf.write_text("before C4A_FAKE_VALUE_0123456789 after\n")
    env = dict(os.environ, C4A_TEST_FAKE_TOKEN="C4A_FAKE_VALUE_0123456789")
    r = run_cmd(sc, [str(envf)], env=env)
    rec("T", "<비밀 검사> 환경의 비밀 형태 값 → env:<이름> · 값 출력 0", r.returncode == 1 and "env:C4A_TEST_FAKE_TOKEN" in r.stdout and "C4A_FAKE_VALUE_0123456789" not in r.stdout)
    r = run_cmd(sc, [])
    rec("T", "<비밀 검사> 파일 없음 → rc 1", r.returncode == 1)
    ua = FIX / "fake_url_account.txt"
    ua_val = "https://someone:" + "pw0rd1234" + "@example.invalid/x"   # 원천 글자에 계정 꼴이 생기지 않게 나눠 둔다 (커밋 관문의 <비밀 검사>)
    ua.write_text(f"url = {ua_val}\n")
    r = run_cmd(sc, [str(ua)])
    rec("T", "<비밀 검사> URL 계정 꼴 → rc 1 · url_account · 값 출력 0 (v2 · EXR-N2)", r.returncode == 1 and "url_account" in r.stdout and ua_val not in r.stdout and "pw0rd1234" not in r.stdout)
    ua2 = FIX / "plain_urls.txt"
    ua2.write_text("https://github.com/REIL-UConn/x.git ssh://git@github.com:22/x http://localhost:8080/a@b git@github.com:x/y.git\n")
    r = run_cmd(sc, [str(ua2)])
    rec("T", "<비밀 검사> 계정 없는 URL 넷 → hits 0", r.returncode == 0, r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:])
    envk = FIX / "fake_api_key_value.txt"
    envk.write_text("x C4A_FAKE_APIKEY_VALUE_987654 y\n")
    r = run_cmd(sc, [str(envk)], env=dict(os.environ, C4A_TEST_API_KEY="C4A_FAKE_APIKEY_VALUE_987654"))
    rec("T", "<비밀 검사> 환경 이름 *API_KEY 의 값 → env:<이름> · 값 출력 0 (v2 · EXR-N2)", r.returncode == 1 and "env:C4A_TEST_API_KEY" in r.stdout and "C4A_FAKE_APIKEY_VALUE_987654" not in r.stdout)
    wide = sorted(str(x) for d in ("evidence/reil_c4e1_20261106", "evidence/reil_c4a_impl_20261208", "evidence/reil_c4a_exec_request_20261208") for x in (BMS / d).rglob("*") if x.is_file())
    wide += [str(BMS / x) for x in ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt",
                                     "scripts/reil_c4a_launch.py", "scripts/reil_c4a_run.py", "scripts/reil_c4a_env_gate.py", "docs/REIL_PREREQUISITES_STATUS_20261004.md",
                                     "docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md", ".gitattributes")] + [str(req_path)]
    r = run_cmd(sc, wide)
    rec("T", f"<비밀 검사> (v2 무늬) 넓은 집합 {len(wide)} 파일 → hits 0 (E1 · 구현 · 요청서 증거 · 초안 셋 · launcher_a · run-a · RES-IF1 · 원장 · v1 · 이 요청서)", r.returncode == 0,
        r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr[-200:])

    # <무자격 git> — exec 대신 남길 env 의 이름을 출력하는 사본 (git 을 부르지 않는다)
    ng = fixed["<무자격 git>"]
    ng_var = ng.replace('os.execvpe("git", ["git", *sys.argv[1:]], e)', 'print(json.dumps(sorted(e)))')
    ng_val = ng.replace('os.execvpe("git", ["git", *sys.argv[1:]], e)', 'print(json.dumps({k: e[k] for k in sorted(e) if k.startswith("GIT_") and k != "GIT_SSL_CAINFO"}))')
    r = run_cmd(ng_var, ["-C", "/nonexistent", "status"])
    kept = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None
    line = json.loads(r.stderr.strip().splitlines()[-1]) if r.stderr.strip() else {}
    SECRET = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I)
    want_rm = sorted(k for k in os.environ if SECRET.search(k) or k in ("SSH_ASKPASS",) or (k.startswith("GIT_") and k not in ("GIT_SSL_CAINFO",)))
    git_left = sorted(k for k in (kept or []) if k.startswith("GIT_"))
    vals_leak = [k for k in want_rm if len(os.environ[k]) >= 6 and os.environ[k] in r.stderr]
    rec("T", "<무자격 git> 뺀 이름 = E1-2 의 규칙 (E1 launcher v6 child_env)", kept is not None and line.get("env_removed_names") == want_rm, f"뺀 {len(want_rm)} · 남는 GIT_* {git_left}")
    WANT_S = {"GIT_ALLOW_PROTOCOL": "https", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_COUNT": "1",
              "GIT_CONFIG_KEY_0": "http.proxyAuthMethod", "GIT_CONFIG_VALUE_0": "basic"}
    rv = run_cmd(ng_val, ["-C", "/nonexistent", "status"])
    vals = json.loads(rv.stdout) if rv.returncode == 0 and rv.stdout.strip() else None
    rec("T", "<무자격 git> 남는 GIT_* = SSL_CAINFO + 둔 설정 일곱 뿐 (E1-2 fetch_env · v2 EXR-IF1) · 값 = 고정값 · 비밀 형태 이름 0",
        kept is not None and set(git_left) <= {"GIT_SSL_CAINFO", *WANT_S} and vals == WANT_S
        and not any(SECRET.search(k) for k in kept if k not in WANT_S), f"{vals}")
    rec("T", "<무자격 git> stderr 의 env_set = 둔 설정 일곱 (k=v)", line.get("env_set") == sorted(f"{k}={v}" for k, v in WANT_S.items()), str(line.get("env_set")))

    # <git 사전 확인> — 합성 저장소 (진짜 git · 원격 접속 0 · 스크래치 폴더만)
    pre = fixed["<git 사전 확인>"]
    URL = "https://github.com/REIL-UConn/Multi-Objective-Optimization-for-Lithium-Ion-Battery-Degradation-Diagnostics.git"
    iso = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    iso.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")

    def mk_repo(name):
        g = FIX / "gp" / name / "git"
        shutil.rmtree(g.parent, ignore_errors=True)
        g.parent.mkdir(parents=True)
        a = run_cmd(ng, ["init", "-q", str(g)])
        b = run_cmd(ng, ["-C", str(g), "remote", "add", "origin", URL])
        return g, a.returncode == 0 and b.returncode == 0

    def run_pre(g, env=None):
        r = run_cmd(pre, [str(g)], env=env)
        try:
            j = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            j = None
        return r, j

    g, made = mk_repo("ok")
    r, j = run_pre(g)
    rec("T", "<git 사전 확인> init · remote add (<무자격 git> 으로) 뒤 → rc 0 · 원천 command + local 뿐 · 유효 출처 = 고정 URL",
        made and r.returncode == 0 and j is not None and j["ok"] is True and {c[0] for c in j["config"]} == {"command", "local"} and j["get_url"] == URL,
        (r.stdout.strip() or r.stderr.strip())[-300:])
    hg = FIX / "gp" / "home"
    shutil.rmtree(hg, ignore_errors=True)
    (hg / "xdg" / "git").mkdir(parents=True)
    (hg / ".gitconfig").write_text("[url \"https://example.invalid/\"]\n\tinsteadOf = https://github.com/\n[credential]\n\thelper = store\n")
    (hg / "xdg" / "git" / "config").write_text("[http]\n\tproxy = http://example.invalid:9\n[include]\n\tpath = /dev/null\n")
    r, j = run_pre(g, env=dict(os.environ, HOME=str(hg), XDG_CONFIG_HOME=str(hg / "xdg")))
    rec("T", "<git 사전 확인> 사용자 · XDG 설정에 insteadOf · 자격 도우미 · 프록시 · include 를 둔 HOME 에서도 → rc 0 (설정이 꺼진다 — FUTURE-01)",
        r.returncode == 0 and j is not None and j["ok"] is True and j["get_url"] == URL, (r.stdout.strip() or r.stderr.strip())[-300:])
    for name, args, key in (("insteadof", ["config", "url.https://example.invalid/.insteadOf", "https://github.com/"], "금지 키"),
                            ("include", ["config", "include.path", "/dev/null"], "허용 밖"),
                            ("sslverify", ["config", "http.sslVerify", "false"], "TLS 검증 끔"),
                            ("helper", ["config", "credential.helper", "store"], "금지 키"),
                            ("extraheader", ["config", "http.extraHeader", "X-A: b"], "허용 밖"),
                            ("url", ["remote", "set-url", "origin", "https://example.invalid/x.git"], "유효 출처")):
        g, made = mk_repo(name)
        m = subprocess.run(["git", "-C", str(g), *args], capture_output=True, text=True, env=iso)
        r, j = run_pre(g)
        rec("T", f"<git 사전 확인> 어긋남 {name} → rc 1 · 문제 '{key}'", made and m.returncode == 0 and r.returncode == 1 and j is not None and j["ok"] is False
            and any(key in p for p in j["problems"]), str((j or {}).get("problems"))[:200])
    r, j = run_pre(FIX / "gp" / "nonexistent")
    rec("T", "<git 사전 확인> 저장소 없음 → rc 1", r.returncode == 1 and (j is None or j["ok"] is False))
    leak = [k for k in os.environ if SECRET.search(k) and len(os.environ[k]) >= 6 and os.environ[k] in (r.stdout + r.stderr)]
    rec("T", "<git 사전 확인> 출력에 비밀 값 없음", not leak, str(leak))
    rec("T", "<무자격 git> stderr 에 값 없음 (이름 · argv 만)", not vals_leak and line.get("argv") == ["git", "-C", "/nonexistent", "status"], f"값 노출 {vals_leak}")

    # b6 printf → 외곽 v3 overall 규칙 (194–208 · 다시 구현)
    b6 = expanded["b6"].replace(EV + "/00_overall.json", str(FIX / "00_overall.json"))
    (FIX / "00_overall.json").unlink(missing_ok=True)
    r = subprocess.run(["bash", "-c", b6], capture_output=True, text=True)
    ov = json.loads((FIX / "00_overall.json").read_bytes()) if (FIX / "00_overall.json").exists() else {}
    is_int = lambda x: isinstance(x, int) and not isinstance(x, bool)  # noqa: E731
    arg_ok = lambda v: (isinstance(v, dict) and set(v) == {"path", "sha256"} and isinstance(v.get("path"), str) and Path(v["path"]).is_absolute()  # noqa: E731
                        and isinstance(v.get("sha256"), str) and re.fullmatch(r"[0-9a-f]{64}", v["sha256"]) is not None)
    ok_rule = (ov.get("kind") == "REIL_C4A_OVERALL" and ov.get("section") == "§199" and is_int(ov.get("T_a")) and is_int(ov.get("T_end"))
               and ov["T_end"] == ov["T_a"] + C["outer"]["values"]["TOTAL_S_A"] and is_int(ov.get("R")) and ov["R"] == C["outer"]["values"]["RESERVE_S"]
               and all(arg_ok(ov.get(k)) for k in ("execution_request", "sources_a", "sources_a_frame")))
    bb, _ = blocks_binding(text)
    same = (ov.get("sources_a") == bb.get("sources_a") and ov.get("sources_a_frame") == bb.get("sources_a_frame")
            and ov.get("execution_request", {}).get("path") == str(BMS / "docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md"))
    rec("T", "b6 → 외곽 overall 규칙 통과 · 목록 둘 = 결속 블록 · 요청서 경로", r.returncode == 0 and ok_rule and same, f"T_a {ov.get('T_a')} · T_end {ov.get('T_end')}")
    # 외곽 launch_argv (211–218) 를 같은 규칙으로 — 판정기 launch_argv_a (184–189) 와 같음
    argv = [PY, "-I", str(BMS / "scripts/reil_c4a_launch.py"), "phase_a", "--evidence", EV, "--approval-section", "§199"]
    for key, flag in (("execution_request", "--execution-request"), ("sources_a", "--sources"), ("sources_a_frame", "--frame-sources")):
        argv += [flag, ov[key]["path"], f"{flag}-sha256", ov[key]["sha256"]]
    rec("T", "launcher_a 인자 = main 의 규칙 (절대 · hex64 · 절 꼴)", all(Path(argv[i]).is_absolute() for i in (9, 13, 17))
        and all(re.fullmatch(r"[0-9a-f]{64}", argv[i]) for i in (11, 15, 19)) and re.match(r"^§[0-9]{2,3}$", argv[7]) is not None, " ".join(argv[3:9]))

    # h1 — 합성 기록 묶음
    h1_code = py_codes(cmd["h1"])[0]
    hroot = FIX / "h1"

    def build_h1(mut=None):
        shutil.rmtree(hroot, ignore_errors=True)
        (hroot / "run").mkdir(parents=True)
        ledger = b"# L\n\n## \xc2\xa7198 a\n\n- x\n\n## \xc2\xa7199 approval\n\n- y\n```c4a-approval\n{}\n```\n"
        (hroot / "ledger.md").write_bytes(ledger)
        lines_ = ledger.split(b"\n")
        sl = b"\n".join(lines_[lines_.index("## §199 approval".encode()):])
        sec_sha = hashlib.sha256(sl).hexdigest()
        store = {"schema": "reil-c4a-store-a-v1", "events": [{"seq": 1, "kind": "phase_a_complete", "key": "u1", "reasons": []}]}
        if mut == "event":
            store["events"].append({"seq": 2, "kind": "phase_a_incomplete", "key": "u1", "reasons": ["x"]})
        sb = json.dumps(store).encode()
        if mut != "store_missing":
            (hroot / "run/STORE_A.json").write_bytes(sb)
        er = {"validity": {"valid": True, "reasons": []}, "store_publish": {"ok": True, "sha256": hashlib.sha256(sb).hexdigest() if mut != "store" else "0" * 64},
              "handoff": {"units": ["u1"], "excluded": {}}}
        if mut == "store_missing":
            er = {"validity": {"valid": False, "reasons": ["store 게시 실패"]}, "store_publish": {"ok": False, "sha256": None, "error": "x"}, "handoff": {"units": [], "excluded": {}}}
        (hroot / "run/END_RECORD.json").write_text(json.dumps(er))
        pe = 400.0 if mut == "prep_long" else 250.25
        (hroot / "run/HEADER.json").write_text(json.dumps({"approval": {"section_sha256": sec_sha}, "start_utc": "2026-12-09T00:10:00.500Z", "prepare_elapsed_s": pe}))
        (hroot / "run/IDENTITY.json").write_text(json.dumps({} if mut == "identity" else {"section_sha256": sec_sha}))
        (hroot / "07_phase_a.precheck.json").write_text(json.dumps({"approval": {"section_sha256": sec_sha}}))
        import datetime as _dt
        s0 = _dt.datetime(2026, 12, 9, 0, 10, 0, 500000, tzinfo=_dt.timezone.utc).timestamp() - pe - (299.5 if mut == "time" else (-5.0 - pe if mut == "clock" else 10.0))
        (hroot / "07_phase_a.outer_start.json").write_text(json.dumps({"epoch": s0, "launch_epoch": int(s0) - 1}))
        (hroot / "07_phase_a.judge.json").write_text(json.dumps({"items": [{"id": "phase_a.section_unchanged", "ok": True, "observed": {"now": sec_sha}}]}))
        (hroot / "07_phase_a.meta.json").write_text(json.dumps({"start_utc": "x", "child": {"start_utc": "y"}}))
        return hroot / "ledger.md"

    def run_h1(mut=None):
        lg = build_h1(mut)
        out = hroot / "09_postrun.json"
        r = subprocess.run([PY, "-I", "-c", h1_code, str(hroot), "§199", str(lg), str(out)], capture_output=True, text=True)
        return r, (json.loads(out.read_text()) if out.exists() else None)

    r, j = run_h1()
    rec("T", "h1 합성 정상 → rc 0 · basis upper_bound", r.returncode == 0 and j and j["ok"] is True and j["t_a0_minus_S0"]["basis"] == "upper_bound",
        r.stdout.strip()[:200] or r.stderr[-300:])
    r, j = run_h1("prep_long")
    rec("T", "h1 준비 400 s (상한 > 300 · 추정 10 s) → rc 0 · basis estimate",
        r.returncode == 0 and j and j["ok"] is True and j["t_a0_minus_S0"]["basis"] == "estimate" and j["t_a0_minus_S0"]["upper_bound_s"] > 300.0,
        r.stdout.strip()[:200] or r.stderr[-300:])
    r, j = run_h1("store_missing")
    rec("T", "h1 STORE_A.json 없음 (무효 실행) → 예외 없이 기록 · rc 1 · store_a.present false (v2 · EXR-N1)",
        r.returncode == 1 and j is not None and j["store_a"]["present"] is False and j["store_a"]["ok"] is False, (r.stdout.strip() or r.stderr.strip())[-200:])
    r, j = run_h1("clock")
    rec("T", "h1 시계 역행 (S0 > start_utc) → rc 1 · order_ok false · basis null (v2 · EXR-N1)",
        r.returncode == 1 and j is not None and j["t_a0_minus_S0"]["order_ok"] is False and j["t_a0_minus_S0"]["basis"] is None, (r.stdout.strip() or r.stderr.strip())[-200:])
    for mut, key in (("identity", "section"), ("store", "store_a"), ("event", "store_a"), ("time", "t_a0_minus_S0")):
        r, j = run_h1(mut)
        rec("T", f"h1 어긋남 {mut} → rc 1 · {key} 거짓", r.returncode == 1 and j and j[key]["ok"] is False, r.stdout.strip()[:160] or r.stderr[-200:])

    # ---------------------------------------------------------------- S 파일 집합 · 상수
    run, la, ou, ju, en = (C[k]["values"] for k in ("run", "launch", "outer", "judge", "end"))
    run_files = sorted([run["STORE_A_NAME"], run["SUPERVISOR_NAME"], *run["RECORD_FILES_A"]])
    rec("S", "판정기 RUN_FILES_A = run-a 의 기록 열둘", sorted(ju["RUN_FILES_A"]) == run_files and len(run_files) == 12, str(run_files))
    rec("S", "launcher RECORD_FILES = 외곽 LAUNCHER_FILES", la["RECORD_FILES"] == ou["LAUNCHER_FILES"])
    rec("S", "복사본 셋 = 외곽 FRAME_COPIES = 판정기 FRAME_COPIES = 작성기 COPIES_A", sorted(ou["FRAME_COPIES"]) == sorted(ju["FRAME_COPIES"]) == sorted(en["COPIES_A"])
        and ou["FRAME_COPIES"] == ju["FRAME_COPIES"])
    rec("S", "FRAME_RELPATHS 세 곳 같음 · 목록 파일의 경로 집합", la["FRAME_RELPATHS"] == ou["FRAME_RELPATHS"] == ju["FRAME_RELPATHS"]
        and sorted(json.loads((BMS / "evidence/reil_c4a_impl_20261208/d/sources/SOURCES_A_FRAME.json").read_bytes())["files"]) == sorted(la["FRAME_RELPATHS"]))
    outer_names = set(ou["LAUNCHER_FILES"]) | {"outer_start.json", "outer_end.json", "outer_rc.txt", "outer_error.json", "outer_stdout.txt", "outer_stderr.txt",
                                               "outer_start.json.tmp", "outer_end.json.tmp", "outer_rc.txt.tmp", "outer_error.json.tmp"} | set(ou["SHELL_FILES"]) | set(ou["WATCH"])
    rec("S", "판정기 ABSENT ⊂ 외곽이 쓰는 이름 (+ kill · leftover_2)", set(ju["ABSENT"]) <= outer_names | {"kill.json", "leftover_2.json"})
    c_list = ([f"07_phase_a.{k}" for k in la["RECORD_FILES"]] + [f"07_phase_a.{k}" for k in ("launch_epoch.txt", "wrapper_output.txt", "outer_start.json", "outer_end.json",
                                                                                               "outer_rc.txt", "outer_stdout.txt", "outer_stderr.txt")])
    for n in range(1, 6):
        files = c_list + [f"07_phase_a.watch_{k}.begin.json" for k in range(1, n + 1)] + [f"07_phase_a.watch_{k}.slice.json" for k in range(1, n)] + \
            ["07_phase_a.watch.json", "07_phase_a.leftover_1.json", "07_phase_a.judge.json"] + [f"run/{x}" for x in run_files]
        if len(files) != 27 + 2 * n:
            rec("S", f"c 목록 수 n={n}", False, str(len(files)))
    rec("S", "c 목록 수 = 27 + 2n (n = 1–5)", True, "29 · 31 · 33 · 35 · 37")
    t = run["TIMES_S"]
    arith = (t == dict(la["TIMES_S"], child_wait=la["CHILD_WAIT_S"]) and ou["ALLOW_S"]["phase_a"] == 28800.0 == ju["ALLOW_S"]["phase_a"]
             and ou["TOTAL_S_A"] == 36000 == ju["TOTAL_S_A"] and ou["RESERVE_S"] == 1800 == ju["RESERVE_S"] and ou["SLICE_S_A"] == 6600.0
             and ou["START_WAIT_S"] == 60.0 and ju["MAX_CALLS"]["phase_a"] == 5
             and ou["TOTAL_S_A"] - ou["ALLOW_S"]["phase_a"] - ou["RESERVE_S"] == 5400
             and ou["SLICE_S_A"] * ju["MAX_CALLS"]["phase_a"] >= ou["ALLOW_S"]["phase_a"] + ou["START_WAIT_S"]
             and ou["SLICE_S_A"] * (ju["MAX_CALLS"]["phase_a"] - 1) < ou["ALLOW_S"]["phase_a"] + ou["START_WAIT_S"]
             and 300 + t["prep"] + t["measure"] + t["clean"] + t["record"] + 300 == ou["ALLOW_S"]["phase_a"]
             and ou["ALLOW_S"]["phase_a"] - 300 == t["child_wait"] == run["CHILD_WAIT_S"] == la["CHILD_WAIT_S"])
    rec("S", "U2 ↔ 상수 결합 (§1-2 · §9 의 산술)", arith)
    # 판정기 항목 수 (AST) — phase_a 경로의 item(...) 호출
    jsrc = (BMS / "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt").read_text(encoding="utf-8")
    jt = ast.parse(jsrc)
    fn = next(n for n in jt.body if isinstance(n, ast.FunctionDef) and n.name == "judge")
    count = 0

    def walk(stmts, mult, include):
        nonlocal count
        for s in stmts:
            if isinstance(s, ast.If):
                src = ast.unparse(s.test)
                if src in ("step == 'identity'", "step == 'fetch'", "step == 'run'", 'step == "identity"', 'step == "fetch"', 'step == "run"'):
                    continue
                walk(s.body, mult, include)
                if src != "is_a":
                    walk(s.orelse, mult, include)
                continue
            if isinstance(s, ast.For):
                it = ast.unparse(s.iter)
                m = {"ABSENT": len(ju["ABSENT"]), "('outer_stderr.txt', 'wrapper_output.txt')": 2}.get(it)
                walk(s.body, mult * (m or 1), include)
                continue
            if isinstance(s, ast.FunctionDef):
                continue
            for node in ast.walk(s):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "item":
                    count += mult
    walk(fn.body, 1, True)
    rec("S", "판정기 phase_a 항목 수 (AST)", count == 57, f"{count} (공통 43 · phase_a 14)")
    # 줄 번호 인용 표본 — (파일, 줄, 들어 있어야 할 글자)
    cites = [("scripts/reil_c4a_launch.py", 73, "wrapper 는 파일이 없다"), ("scripts/reil_c4a_launch.py", 954, "consumed = "),
             ("scripts/reil_c4a_launch.py", 956, "child_wait=child_wait_s"), ("scripts/reil_c4a_launch.py", 1104, "child_wait_s - clock()"),
             ("scripts/reil_c4a_launch.py", 412, "head_start"), ("scripts/reil_c4a_launch.py", 1178, "BMS / \"evidence\""),
             ("scripts/reil_c4a_launch.py", 150, "EVIDENCE_NAME"), ("scripts/reil_c4a_launch.py", 1066, "taken"),
             ("scripts/reil_c4a_launch.py", 1070, "pycache"), ("scripts/reil_c4a_launch.py", 1126, "check4([ev]"),
             ("scripts/reil_c4a_launch.py", 375, "removed = sorted"), ("scripts/reil_c4a_launch.py", 60, "DATA_FILES"),
             ("scripts/reil_c4a_run.py", 1718, "consumed = "), ("scripts/reil_c4a_run.py", 1715, "_binding_table(files, {})"),
             ("scripts/reil_c4a_run.py", 1608, "def _bound_frame_path"), ("scripts/reil_c4a_run.py", 1585, "def _input_files"),
             ("scripts/reil_c4a_run.py", 657, "def check_approval_a"), ("scripts/reil_c4a_run.py", 248, "def _canon"),
             ("scripts/reil_c4a_run.py", 66, "TIMES_S = "), ("scripts/reil_c4a_run.py", 71, "LIMITS_A = "), ("scripts/reil_c4a_run.py", 1798, "prepare_elapsed_s"),
             ("scripts/reil_c4a_run.py", 1787, "\"start_utc\": _utc()"), ("scripts/reil_c4a_run.py", 2041, "return 3"),
             ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 322, "deadline > ov[\"T_end\"] - ov[\"R\"]"),
             ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 85, "FRAME_COPIES"), ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 59, "TOTAL_S_A"),
             ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 47, "SLICE_S_A"), ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 692, "FIXED_COPIES"),
             ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 65, "FILE_MAX"), ("docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt", 525, "pycache_prefix="),
             ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 51, "MAX_CALLS"), ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 336, "handoff_allowed"),
             ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 581, "deep_values"), ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 600, "\"phase_a_complete\": True"),
             ("docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", 681, "뒤에 새 § 를 붙여도"), ("docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt", 169, "03_read_path.json"),
             ("docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt", 33, "COPIES_A"), ("scripts/reil_c4e_run.py", 690, "GIT_ALLOW_PROTOCOL"),
             ("scripts/reil_c4e_run.py", 62, "FETCH_TIMEOUT_S"), ("scripts/reil_c4e1_launch.py", 391, "removed = sorted"),
             ("scripts/reil_c4e1_launch.py", 116, "FETCH_GIT_CONFIG = ((\"http.proxyAuthMethod\", \"basic\"),)"), ("scripts/reil_c4e1_launch.py", 118, "FETCH_LOCAL_KEYS"),
             ("scripts/reil_c4e1_launch.py", 123, "SECRET = "), ("scripts/reil_c4e1_launch.py", 124, "GIT_KEEP"), ("scripts/reil_c4e1_launch.py", 125, "DROP"),
             ("scripts/reil_c4e1_launch.py", 128, "GIT_CONFIG_DENY"), ("scripts/reil_c4e1_launch.py", 130, "GIT_SSLVERIFY"), ("scripts/reil_c4e1_launch.py", 389, "def child_env"),
             ("scripts/reil_c4e1_launch.py", 398, "def fetch_env"), ("scripts/reil_c4e1_launch.py", 403, "GIT_CONFIG_NOSYSTEM=\"1\", GIT_CONFIG_GLOBAL=os.devnull"),
             ("scripts/reil_c4e1_launch.py", 462, "def fetch_source_precheck"), ("scripts/reil_c4e1_launch.py", 475, "return {\"config\""),
             ("scripts/reil_c4e1_launch.py", 478, "def fetch_source_postcheck"), ("scripts/reil_c4e1_launch.py", 504, "probs)"),
             ("scripts/reil_c4e1_launch.py", 846, "if step == \"fetch\""), ("scripts/reil_c4e1_launch.py", 847, "env = fetch_env(env)"),
             ("scripts/reil_c4a_env_gate.py", 31, "SP = ")]
    bad = []
    for rel, ln, needle in cites:
        lines_ = (BMS / rel).read_text(encoding="utf-8").split("\n")
        if not (0 < ln <= len(lines_) and needle in lines_[ln - 1]):
            bad.append(f"{rel}:{ln} '{needle}'")
    rec("S", f"줄 번호 인용 표본 {len(cites)}", not bad, str(bad))

    # ---------------------------------------------------------------- X § 절단의 덧붙임 민감성 (메모리 안)
    lb = (BMS / "docs/REIL_PREREQUISITES_STATUS_20261004.md").read_bytes()

    def section(data, s):
        pt = data.split(b"\n")
        ln = [x + b"\n" for x in pt[:-1]] + ([pt[-1]] if pt[-1] else [])
        hh = ("## " + s + " ").encode()
        at = [i for i, x in enumerate(ln) if x.startswith(hh)]
        if len(at) != 1:
            return None
        k = next((q for q in range(at[0] + 1, len(ln)) if ln[q].startswith("## §".encode())), len(ln))
        return hashlib.sha256(b"".join(ln[at[0]:k])).hexdigest()
    last = max(int(m) for m in re.findall(r"^## §([0-9]+) ", lb.decode("utf-8"), re.M))   # v2 — 마지막 § 를 원장에서 찾는다 (v1 판은 §163 고정)
    a0 = section(lb, f"§{last}")
    a1 = section(lb + f"\n## §{last + 1} 시험\n".encode(), f"§{last}")
    a2 = section(lb + f"## §{last + 1} 시험\n".encode(), f"§{last}")
    rec("X", "마지막 § 뒤에 '\\n## §' 덧붙임 → 원문 sha 바뀜 · 빈 줄 없는 덧붙임 → 같음", a0 != a1 and a0 == a2 and lb.endswith(b".\n") and not lb.endswith(b"\n\n"),
        f"마지막 §{last} · 끝 바이트 {lb[-2:]!r}")

    # ---------------------------------------------------------------- 요약
    print(json.dumps({"lines_total": len(labels), "lines_s4": n4, "lines_s73": n73, "python_bodies": n_py,
                      "failed": [x["name"] for x in RESULTS if not x["ok"]]}, ensure_ascii=False))
    (FIX.parent / "check_results.json").write_text(json.dumps(RESULTS, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if all(x["ok"] for x in RESULTS) else 1


def blocks_binding(text):
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if ln.strip() == "```c4a-binding":
            j = i + 1
            while lines[j].strip() != "```":
                j += 1
            return json.loads("\n".join(lines[i + 1:j])), i + 1
    return {}, None


if __name__ == "__main__":
    sys.exit(main())
