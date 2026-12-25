#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 — 연구실 PC (윈도 안의 리눅스) 에 붙여 넣는 블록을 만든다.  블록은 점검만 한다 (등록 침대는 따로 치는 start 줄).

    python3 scripts/make_req04_v8_block.py                      # 블록과 start 줄을 쓴다
    python3 scripts/make_req04_v8_block.py --check              # 커밋된 블록이 낡았거나 꼴이 틀리면 rc 1
    python3 scripts/make_req04_v8_block.py --seal "1저자의 말"    # 비준 뒤에만: 봉인 폴더 (지문 목록 + 그 말) 를 쓴다
    python3 scripts/make_req04_v8_block.py --selftest           # 가짜 집 · 가짜 원격 · 지어낸 침대로 끝까지 (LAMMPS 없음 · 등록 시드 없음)

블록에 적힌 지문 = 봉인 목록 = 원격 가지의 파일.  셋 가운데 하나라도 다르면 시작하지 않는다.
꼴: 첫 줄 `set +H` · 느낌표 0 · 탭 0 · 따옴표로 묶은 here-doc · 주소 · 계정 · 개인 경로 0.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_req04_f0_block as old  # noqa: E402
import req04_v8_run as run  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BLOCK, START = ROOT / run.FOLDER / "v8_block.txt", ROOT / run.FOLDER / "v8_start.txt"
SEAL = "docs/reviews/w_ad_req04_v8_seal"
FILES = run.SEALED_FILES
BANG = chr(33)

SCRIPT = r'''# v8.sh — W_ad 요청문_04 펠릿 v8: 입계가 제작압마다 얼마나 세게 붙어 있나 · 연구실 PC
#   check    bash ~/req04_v8/v8.sh check                          점검만 (등록 침대 없음 · 약 4 분)
#   start    bash ~/req04_v8/v8.sh start "1저자 GO 2026-12-24"     등록 침대 아홉을 뒤에서 나란히 (끝난 침대는 건너뛴다)
#   status   bash ~/req04_v8/v8.sh status                         어디까지 왔나 · 남은 시간
#   stop     bash ~/req04_v8/v8.sh stop                           멈추기 (다시 start 하면 이어진다)
#   collect  bash ~/req04_v8/v8.sh collect                        판정하고 보낼 파일 하나로
#   LAMMPS 가 다른 자리에 있으면 check 앞에 LMP=<자리> 를 붙인다
set -u
RUN=$HOME/req04_v8
CODE=$RUN/code
OUT=$RUN/out
PY=${PY:-python3}
REF=claude/stoic-knuth-NObVQ
export PYTHONDONTWRITEBYTECODE=1
BAD=0
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }

sums(){
  cat <<'V8_SHA_EOF'
@SUMS@
V8_SHA_EOF
}
same(){ (cd "$1" 2> /dev/null && sums | sha256sum -c --quiet - > /dev/null 2>&1); }

repo(){
  local d url
  for d in "$HOME"/*/ "$HOME"/*/*/; do
    url=$(git -C "$d" remote get-url origin 2> /dev/null) || continue
    case "$url" in *DEM-DFT|*DEM-DFT.git|*DEM-DFT/) echo "$d"; return;; esac
  done
}

get_code(){
  local r ref got=0
  if same "$CODE"; then ok "코드 @N@ 파일 지문 모두 맞음 (이미 있음)"; return; fi
  r=$(repo)
  if [ -z "$r" ]; then bad "리포 사본을 집 폴더에서 못 찾음"; return; fi
  for ref in "$REF" "$REF-backup"; do
    git -C "$r" fetch -q origin "$ref" 2> /dev/null || continue
    got=1
    rm -rf "$RUN/code.new"
    mkdir -p "$RUN/code.new"
    git -C "$r" archive FETCH_HEAD $(sums | awk '{print $2}') 2> /dev/null | tar -x -C "$RUN/code.new" 2> /dev/null
    if same "$RUN/code.new"; then
      rm -rf "$CODE"
      mv "$RUN/code.new" "$CODE"
      ok "코드 @N@ 파일을 꺼냄 · 지문 모두 맞음"
      return
    fi
  done
  rm -rf "$RUN/code.new"
  if [ "$got" = 0 ]; then bad "원격에서 가지를 받지 못했다 ($REF) — 인터넷 · 권한을 보고 다시"; return; fi
  bad "원격 가지의 파일이 이 블록의 지문과 다르다 — 바꾸지 말고 세션에 알려 주세요"
}

get_seal(){
  local r ref
  r=$(repo)
  rm -f "$RUN/seal.txt"
  [ -n "$r" ] || return 1
  for ref in "$REF" "$REF-backup"; do
    git -C "$r" fetch -q origin "$ref" 2> /dev/null || continue
    if git -C "$r" show "FETCH_HEAD:@SEAL@/SHA256SUMS" > "$RUN/seal.new" 2> /dev/null && [ "$(cat "$RUN/seal.new")" = "$(sums)" ]; then mv "$RUN/seal.new" "$RUN/seal.txt"; return 0; fi
  done
  rm -f "$RUN/seal.new"
  return 1
}

find_lmp(){
  local p
  if [ -n "${LMP:-}" ]; then echo "$LMP"; return; fi
  for p in "$HOME"/src/lammps/src/lmp_serial "$HOME"/src/lammps/src/lmp_* "$HOME"/src/lammps/build*/lmp*; do
    if [ -f "$p" ] && [ -x "$p" ] && (cd "$CODE" && "$PY" scripts/req04_v8_run.py check --lmp "$p") > /dev/null 2>&1; then echo "$p"; return; fi
  done
}

step(){
  local name=$1 want=$2 log
  shift 2
  log=$RUN/logs/check_$name.log
  if (cd "$CODE" && "$@") > "$log" 2>&1 && grep -q "$want" "$log"; then ok "$name: $(grep "$want" "$log" | tail -1)"; else bad "$name: $(tail -1 "$log")  (전체 = $log)"; fi
}

check(){
  local lmp free disk
  if [ -f "$OUT/.lock" ]; then
    if flock -n "$OUT/.lock" true; then :; else echo "⛔ 침대가 도는 중이다 — 점검은 끝난 뒤에 (보기 = bash ~/req04_v8/v8.sh status)"; return 1; fi
  fi
  echo "펠릿 v8 점검 — 등록 침대는 하나도 누르지 않는다 (약 4 분)"
  mkdir -p "$RUN/logs"
  rm -f "$RUN/checked"
  get_code
  if [ "$BAD" -gt 0 ]; then return 1; fi
  if "$PY" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then ok "파이썬 $("$PY" -c 'import platform; print(platform.python_version())')"; else bad "파이썬 3.10 이상이어야 한다 — PY=<자리> 를 앞에 붙여 다시"; return 1; fi
  step 도구시험 "^OK" "$PY" scripts/test_req04_v8.py
  step 시작과판정시험 "^OK" "$PY" scripts/test_req04_v8_run.py
  lmp=$(find_lmp)
  if [ -n "$lmp" ]; then
    echo "  LAMMPS = $lmp"
    step 실행본 "^실행본" "$PY" scripts/req04_v8_run.py check --lmp "$lmp"
    rm -rf "$RUN/known"
    step 알려진답 "^알려진 답" "$PY" scripts/req04_v8_run.py known --lmp "$lmp" --out "$RUN/known"
  else
    bad "등록 판의 LAMMPS 를 ~/src/lammps 에서 못 찾음 — LMP=<자리> 를 앞에 붙여 다시"
  fi
  free=$(awk '/MemAvailable/{printf "%d", $2/1048576}' /proc/meminfo)
  disk=$(df -Pk "$RUN" | awk 'NR==2{printf "%d", $4/1048576}')
  if [ "$free" -ge 3 ] && [ "$disk" -ge 5 ]; then ok "남은 메모리 $free GB · 남은 디스크 $disk GB"; else bad "남은 메모리 $free GB · 남은 디스크 $disk GB (3 · 5 이상이어야 함)"; fi
  if [ "$BAD" -gt 0 ]; then echo "⛔ $BAD 곳이 걸렸다 — 시작하지 않는다"; return 1; fi
  grep "^기계" "$RUN/logs/check_실행본.log"
  echo "$lmp" > "$RUN/lmp.txt"
  sums | sha256sum | awk '{print $1}' > "$RUN/checked"
  echo "✅ 점검 끝.  등록 침대는 아직 없다.  시작 = start 줄 (1저자)"
}

start(){
  local go=${1:-} log
  if [ "$(cat "$RUN/checked" 2> /dev/null)" = "$(sums | sha256sum | awk '{print $1}')" ] && same "$CODE"; then :; else echo "⛔ 먼저 check 를 끝까지 통과해야 한다"; return 2; fi
  if get_seal; then :; else echo "⛔ 이 도구와 글의 봉인이 원격 가지에 없다 — 1저자가 비준하고 세션이 봉인을 올린 뒤에 시작한다"; return 2; fi
  mkdir -p "$RUN/logs"
  log=$RUN/logs/start_$(date +%m%d_%H%M%S).log
  cd "$CODE" || return 2
  setsid nohup nice "$PY" scripts/req04_v8_run.py all --lmp "$(cat "$RUN/lmp.txt")" --out "$OUT" --go "$go" --seal "$RUN/seal.txt" > "$log" 2>&1 < /dev/null &
  sleep 4
  cat "$log"
  if grep -q "^침대" "$log"; then :; else return 2; fi
  echo "▶ 뒤에서 돈다.  이 창은 닫아도 된다."
  echo "  다만 창을 모두 닫으면 윈도가 리눅스를 통째로 끌 수 있다 → 창 하나는 작게 남겨 두고, 윈도 절전을 꺼 두세요."
  echo "  꺼졌으면 같은 start 줄을 다시 치면 된다 (끝난 침대는 건너뛴다).  보기 = bash ~/req04_v8/v8.sh status"
}

case "${1:-}" in
  check) check;;
  start) shift; start "$@";;
  status|stop|collect) cd "$CODE" && "$PY" scripts/req04_v8_run.py "$1" --out "$OUT";;
  *) echo "check · start \"1저자 GO 날짜\" · status · stop · collect";;
esac
'''

START_TEXT = '''# 등록 침대 아홉 — 점검이 ✅ 로 끝나고 봉인이 올라간 뒤에, 1저자가 날짜를 치는 날로 바꿔 한 번 친다
bash ~/req04_v8/v8.sh start "1저자 GO 2026-12-24"
# 보기 · 끊겼으면 위의 start 줄을 그대로 다시
watch -n 30 bash ~/req04_v8/v8.sh status
# 다 끝나면 보낼 파일 하나
bash ~/req04_v8/v8.sh collect
'''


def sums_text(root: Path = ROOT) -> str:
    return "\n".join(f"{hashlib.sha256((root / f).read_bytes()).hexdigest()}  {f}" for f in FILES)


def build(root: Path = ROOT) -> str:
    body = SCRIPT.replace("@SUMS@", sums_text(root)).replace("@N@", str(len(FILES))).replace("@SEAL@", SEAL)
    return "set +H\nmkdir -p ~/req04_v8\ncat > ~/req04_v8/v8.sh <<'V8_SH_EOF'\n" + body + "V8_SH_EOF\nbash ~/req04_v8/v8.sh check\n"


def lint(text: str) -> list:
    bad = old.lint(text)
    for d in ("V8_SH_EOF", "V8_SHA_EOF"):
        if sum(ln == d for ln in text.split("\n")) != (1 if d in text else 0):
            bad.append(f"here-doc 끝말 {d}")
    return bad


def write_seal(words: str, root: Path = ROOT) -> Path:
    """비준한 1저자의 말과 지문 목록.  있는 봉인은 덮어쓰지 않는다."""
    folder = root / SEAL
    if folder.exists():
        raise SystemExit(f"이미 봉인이 있다: {SEAL} — 바꾸려면 새 판으로 등록한다")
    if "1저자" not in words or len(words) < 8:
        raise SystemExit('봉인에는 1저자의 비준 말이 있어야 한다: --seal "1저자 2026-12-24 … 비준"')
    folder.mkdir(parents=True)
    run.R.write_text(folder / "SHA256SUMS", sums_text(root) + "\n")
    run.R.write_text(folder / "SEAL.md", f"# 펠릿 등록 v8 봉인\n\n- 비준: {words}\n- 등록 글: `{run.press.REG_DOC}`\n- 지문 {len(FILES)} 개 = `SHA256SUMS` (도구 · 글 · 시드 · 시험).  붙여 넣는 블록의 지문과 같다.\n- 등록 침대는 이 봉인이 원격 가지에 있고 1저자가 GO 를 친 뒤에만 시작한다.\n")
    return folder


FAKE_PY = """import os, runpy, sys
a = sys.argv[1:]
if a and a[0] == "-c":
    exec(a[1]); sys.exit(0)
name = os.path.basename(a[0]) if a else ""
if name in ("test_req04_v8.py", "test_req04_v8_run.py"):
    print("OK"); sys.exit(0)
if name != "req04_v8_run.py":
    sys.argv = a; runpy.run_path(a[0], run_name="__main__"); sys.exit(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(a[0])))
import req04_v8_press, req04_v8_run as run, test_req04_v8_run as made_up
req04_v8_press.press_bed = made_up.stand_in
run.SELF = [sys.executable, "-B", __file__, os.path.abspath(a[0])]
if a[1] == "known":
    print("알려진 답: 1 / 1 맞음 · 1 초"); sys.exit(0)
if a[1] == "all" and "--go" in a:
    try:
        run.R.read_go(a[a.index("--go") + 1]); run.need_seal(a[a.index("--seal") + 1])
    except run.R.Refuse as exc:
        print("거부: " + str(exc)); sys.exit(2)
    for w in ("--go", "--seal"):
        k = a.index(w); del a[k:k + 2]
    a += ["--rehearsal", "200:2", "--workers", "2"]
sys.exit(run.main(a[1:]))
"""


def selftest() -> int:
    """가짜 집에서 1저자가 칠 줄들을 그대로: 붙여 넣기 → 시작 거부 (봉인 없음) → 봉인 → 시작 → 창 닫음 → 전원 끊김 → 다시 시작 → 모으기."""
    import test_req04_v8_run as made_up
    text, checks = build(), []

    def note(name, good, more=""):
        checks.append(bool(good))
        print(("  맞음  " if good else "  틀림  ") + name + (f" — {more}" if more and not good else ""), flush=True)
    note("블록 꼴 · start 줄 꼴", not lint(text) and BANG not in START_TEXT and "\t" not in START_TEXT, str(lint(text)))
    note("꼴 검사가 느낌표 · 탭 · 주소를 잡는다", all(lint(text + x) for x in ("echo hi" + BANG + "\n", "a\tb\n", "# 10.1.2.3\n", "cat <<X\nX\n")))
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "V8_TEST_", "LMP"))}
    with tempfile.TemporaryDirectory() as t:
        home, origin = Path(t) / "home", Path(t) / "x-DEM-DFT.git"
        work, base = home / "work" / "clone", home / "req04_v8"
        work.parent.mkdir(parents=True)
        sh1 = lambda *a, cwd=None: subprocess.run(list(a), cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)  # noqa: E731
        branch = "claude/stoic-knuth-NObVQ"
        sh1("git", "init", "-q", "--bare", str(origin))
        sh1("git", "init", "-q", "-b", branch, str(work))
        sh1("git", "remote", "add", "origin", str(origin), cwd=work)

        def push(message):
            sh1("git", "add", "-A", cwd=work)
            sh1("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", message, cwd=work)
            sh1("git", "push", "-q", "origin", branch, cwd=work)
        fake, wrap = Path(t) / "fakepy.py", Path(t) / "py"
        fake.write_text(FAKE_PY, encoding="utf-8")
        wrap.write_text("#" + BANG + f"/bin/sh\nexec {sys.executable} -B {fake} \"$@\"\n")
        wrap.chmod(0o755)
        lammps = home / "src/lammps/src"
        lammps.mkdir(parents=True)
        env.update(HOME=str(home), PY=str(wrap))
        sh = lambda s, **more: subprocess.run(["bash"], input=s, env=dict(env, **more), cwd=str(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)  # noqa: E731
        v8 = "bash ~/req04_v8/v8.sh "
        go = START_TEXT.split("\n")[1] + "\n"
        (work / "a.txt").write_text("1")
        push("first")
        r = sh(text)
        note("원격에 파일이 없으면 멈춘다", "지문과 다르다" in r.stdout and "✅ 점검 끝" not in r.stdout, r.stdout)
        for f in FILES:
            (work / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, work / f)
        push("files")
        r = sh(text)
        note("LAMMPS 가 없으면 그렇게 말한다", "못 찾음" in r.stdout and "✅ 점검 끝" not in r.stdout, r.stdout)
        shutil.copy(made_up.fake_lmp(t, version="22 Jul 2025"), lammps / "lmp_serial")
        r = sh(text)
        note("다른 판의 LAMMPS 는 받지 않는다", "못 찾음" in r.stdout and "✅ 점검 끝" not in r.stdout, r.stdout)
        shutil.copy(made_up.fake_lmp(t), lammps / "lmp_mpi")
        r = sh(go)
        note("점검 전에는 시작하지 않는다", "먼저 check" in r.stdout and not (base / "out").exists(), r.stdout)
        r = sh(text)
        note("점검 통과 (다른 이름의 등록 판을 찾아냄) · 침대 0", "✅ 점검 끝" in r.stdout and "lmp_mpi" in r.stdout and "나란히" in r.stdout and not (base / "out").exists(), r.stdout)
        r = sh(go)
        note("봉인이 없으면 시작하지 않는다", "봉인이 원격 가지에 없다" in r.stdout and not (base / "out").exists(), r.stdout)
        write_seal("1저자 2026-12-24 비준 (시험)", work)
        p = work / SEAL / "SHA256SUMS"
        good = p.read_text(encoding="utf-8")
        p.write_text(("0" if good[0] != "0" else "1") + good[1:], encoding="utf-8")
        push("bad seal")
        r = sh(go)
        note("봉인이 블록과 다르면 시작하지 않는다", "봉인이 원격 가지에 없다" in r.stdout and not (base / "out").exists(), r.stdout)
        p.write_text(good, encoding="utf-8")
        push("seal")
        r = sh(v8 + 'start "GO"\n')
        note("GO 글이 꼴이 아니면 거부", "거부" in r.stdout and not (base / "out").exists(), r.stdout)
        #  끊는 때를 시계에 맞추지 않는다 (SELF-280): 8 초짜리 가짜 침대는 기계가 바쁘면 끊기 전에 끝난다 → 끊을 때까지 끝나지 않게 둔다
        r = sh(go, V8_TEST_SLOW="600")
        note("시작 — 뒤에서 돈다고 말한다", "뒤에서 돈다" in r.stdout, r.stdout)
        r = sh(v8 + "status\n")
        note("그 창이 닫힌 뒤에도 돈다", "도는 중" in r.stdout.split("\n")[0], r.stdout)
        r = sh(go)
        note("두 번 시작하지 않는다", "이미 도는 중" in r.stdout, r.stdout)
        r = sh(text)
        note("도는 동안 블록을 다시 붙여도 코드를 바꾸지 않는다", "침대가 도는 중" in r.stdout and (base / "checked").exists(), r.stdout)
        for x in (fake, lammps):                               # 전원이 나간 것처럼 — 가짜 LAMMPS 도 함께
            sh1("pkill", "-9", "-f", str(x))
        for _ in range(120):
            r = sh(v8 + "status\n")
            if "도는 중" not in r.stdout.split("\n")[0]:
                break
            time.sleep(0.5)
        note("끊기면 그렇게 말하고 할 일을 말한다", "끊긴 침대 2" in r.stdout and "start 줄을 다시" in r.stdout, r.stdout)
        sh(go)
        for _ in range(600):
            time.sleep(0.5)
            r = sh(v8 + "status\n")
            if "다 끝났다" in r.stdout:
                break
        note("같은 줄을 다시 치면 이어져 끝난다", "다 끝났다" in r.stdout and len(list((base / "out/beds").glob("*/try2"))) == 2, r.stdout)
        r = sh(v8 + "collect\n")
        note("한 파일로 모으고 지문을 적는다", "완결" in r.stdout and "sha256" in r.stdout and len(list(base.glob("req04_v8_result_*.tar.gz"))) == 1, r.stdout)
        one = base / "code/scripts/req04_v8_table.py"
        one.write_text(one.read_text(encoding="utf-8").replace("0.01", "0.02", 1), encoding="utf-8")
        r = sh(go)
        note("코드 한 글자가 바뀌면 거부", "먼저 check" in r.stdout, r.stdout)
        try:
            write_seal("1저자 다시 비준", work)
            again = False
        except SystemExit:
            again = True
        note("봉인은 덮어쓰지 않는다", again)
    print(f"블록 자기 시험: {sum(checks)} / {len(checks)}")
    return 0 if all(checks) else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    text = build()
    bad = lint(text) + (["start 줄"] if BANG in START_TEXT or "\t" in START_TEXT else [])
    if bad:
        print("⛔ 꼴이 틀리다: " + " · ".join(bad))
        return 1
    if "--seal" in sys.argv:
        if not (BLOCK.is_file() and BLOCK.read_text(encoding="utf-8") == text):
            print("⛔ 블록이 낡았다 — 먼저 다시 만든다")
            return 1
        print(f"봉인을 썼다: {write_seal(sys.argv[sys.argv.index('--seal') + 1]).relative_to(ROOT)} (지문 {len(FILES)} 개)")
        return 0
    if "--check" in sys.argv:
        good = BLOCK.is_file() and BLOCK.read_text(encoding="utf-8") == text and START.is_file() and START.read_text(encoding="utf-8") == START_TEXT
        print("블록: " + ("그대로" if good else "낡았다 — 다시 만든다"))
        return 0 if good else 1
    for path, body in ((BLOCK, text), (START, START_TEXT)):
        run.R.write_text(path, body)
    print(f"썼다: {BLOCK.relative_to(ROOT)} ({len(text.encode())} 바이트) · {START.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
