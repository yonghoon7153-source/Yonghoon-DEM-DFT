#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 F0 — 연구실 PC (WSL) 에 붙여 넣는 블록을 만든다.  블록은 점검만 한다 (등록 런은 따로 치는 start 줄).

    python3 scripts/make_req04_f0_block.py              # 블록을 쓴다
    python3 scripts/make_req04_f0_block.py --check      # 커밋된 블록이 낡았거나 꼴이 틀리면 rc 1
    python3 scripts/make_req04_f0_block.py --selftest   # 가짜 집 · 가짜 원격 · 가짜 파이썬으로 끝까지 (LAMMPS 없음 · 등록 런 없음)

  docs/reviews/w_ad_req04_f0_runner_20261223/f0_block.txt    붙여 넣는 블록 (점검만)
  docs/reviews/w_ad_req04_f0_runner_20261223/f0_start.txt    따로 치는 줄들

꼴: 첫 줄 `set +H` · 느낌표 0 · 탭 0 · 따옴표로 묶은 here-doc · 주소 · 계정 · 개인 경로 0.
블록은 원격 가지에서 필요한 파일만 꺼내고, 여기 적힌 sha256 과 하나라도 다르면 멈춘다 (파일이 원격에 올라간 뒤에 쓸 수 있다).
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "docs/reviews/w_ad_req04_f0_runner_20261223"
BLOCK, START = ROOT / FOLDER / "f0_block.txt", ROOT / FOLDER / "f0_start.txt"
FILES = ("scripts/req04_f0_runner.py", "scripts/req04_f0_judge.py", "scripts/req04_f0_known.py", "scripts/test_req04_f0_runner.py",
         "scripts/req04_weak_boundary.py", "scripts/test_req04_weak_boundary.py", "scripts/req04_area_ratio.py", "scripts/check_req04_seal.py",
         "scripts/req03_trackb_bpm_mapping.py", "scripts/req03_trackb_twosphere.py", "scripts/req03_trackb_pellet_runner.py",
         "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md", "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md", "docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md",
         "docs/reviews/w_ad_req04_pellet_seal_20261223/SHA256SUMS", "docs/reviews/w_ad_req04_pellet_seal_20261223/seeds.tsv", FOLDER + "/choices_proposed.json")
BANG = chr(33)

SCRIPT = r'''# f0.sh — W_ad 요청문_04 펠릿 F0 (400 MPa 에 닿는가 · 힘 판독이 맞는가) · 연구실 PC
#   check   bash ~/req04_f0_20261223/f0.sh check                               점검만 (등록 런 없음 · 약 3 분)
#   start   bash ~/req04_f0_20261223/f0.sh start f01 "1저자 GO 2026-12-24"      등록 런 하나 (차례 = f01 f02 f03 f04 f05 f06 f07)
#   status  bash ~/req04_f0_20261223/f0.sh status                              판정 · 도는 침대의 마지막 기록
#   bundle  bash ~/req04_f0_20261223/f0.sh bundle                              돌려줄 묶음 하나
#   실행본이 다른 자리에 있으면 앞에 LMP=<자리> 를 붙인다 · 앞 항목이 넘음이 아닌데 가려면 끝에 --despite f04 처럼 이름을 댄다
set -u
RUN=$HOME/req04_f0_20261223
CODE=$RUN/code
OUT=$RUN/out
LMP=${LMP:-$HOME/src/lammps/src/lmp_serial}
MPI=${MPI:-}
PY=${PY:-python3}
REF=claude/stoic-knuth-NObVQ
export PYTHONDONTWRITEBYTECODE=1
BAD=0
ok(){ echo "  ✅ $*"; }
bad(){ echo "  ⛔ $*"; BAD=$((BAD + 1)); }

sums(){
  cat <<'F0_SHA_EOF'
@SUMS@
F0_SHA_EOF
}
same(){ (cd "$1" 2> /dev/null && sums | sha256sum -c --quiet - > /dev/null 2>&1); }

get_code(){
  local d url repo="" ref got=0
  if same "$CODE"; then ok "코드 @N@ 파일 sha256 모두 맞음 (이미 있음)"; return; fi
  for d in "$HOME"/*/; do
    url=$(git -C "$d" remote get-url origin 2> /dev/null) || continue
    case "$url" in *DEM-DFT|*DEM-DFT.git|*DEM-DFT/) repo=$d; break;; esac
  done
  if [ -z "$repo" ]; then bad "리포 사본을 집 폴더에서 못 찾음"; return; fi
  for ref in "$REF" "$REF-backup"; do
    git -C "$repo" fetch -q origin "$ref" 2> /dev/null || continue
    got=1
    rm -rf "$RUN/code.new"
    mkdir -p "$RUN/code.new"
    git -C "$repo" archive FETCH_HEAD $(sums | awk '{print $2}') 2> /dev/null | tar -x -C "$RUN/code.new" 2> /dev/null
    if same "$RUN/code.new"; then
      rm -rf "$CODE"
      mv "$RUN/code.new" "$CODE"
      ok "코드 @N@ 파일을 꺼냄 · sha256 모두 맞음"
      return
    fi
  done
  rm -rf "$RUN/code.new"
  if [ "$got" = 0 ]; then bad "원격에서 가지를 받지 못했다 ($REF) — 인터넷 · 권한을 보고 다시"; return; fi
  bad "원격 가지의 파일이 이 블록의 sha256 과 다르다 — 바꾸지 말고 세션에 알려 주세요"
}

step(){
  local name=$1 want=$2 log
  shift 2
  log=$RUN/logs/check_$name.log
  if (cd "$CODE" && "$@") > "$log" 2>&1 && grep -q "$want" "$log"; then ok "$name: $(grep "$want" "$log" | tail -1)"; else bad "$name: $(tail -1 "$log")  (전체 = $log)"; fi
}

check(){
  echo "펠릿 F0 점검 — 등록 런은 하나도 돌리지 않는다"
  mkdir -p "$RUN/logs"
  rm -f "$RUN/checked"
  get_code
  if [ "$BAD" -gt 0 ]; then return 1; fi
  step 봉인 "그대로" "$PY" scripts/check_req04_seal.py
  step 봉인모듈시험 "^OK" "$PY" scripts/test_req04_weak_boundary.py
  step 실행기시험 "^OK" "$PY" scripts/test_req04_f0_runner.py
  if [ -x "$LMP" ]; then
    step 실행본 "^실행본" "$PY" scripts/req04_f0_runner.py check --lmp "$LMP"
    rm -rf "$RUN/known"
    step 알려진답 "^알려진 답 시험" "$PY" scripts/req04_f0_runner.py known --lmp "$LMP" --out "$RUN/known" --mpi "$MPI"
  else
    bad "실행본이 없다: $LMP — LMP=<자리> 를 앞에 붙여 다시"
  fi
  local cores free disk
  cores=$(nproc)
  free=$(awk '/MemAvailable/{printf "%d", $2/1048576}' /proc/meminfo)
  disk=$(df -Pk "$RUN" | awk 'NR==2{printf "%d", $4/1048576}')
  if [ "$cores" -ge 3 ] && [ "$free" -ge 4 ] && [ "$disk" -ge 5 ]; then ok "코어 $cores · 남은 메모리 $free GB · 남은 디스크 $disk GB"; else bad "코어 $cores · 남은 메모리 $free GB · 남은 디스크 $disk GB (셋 · 4 · 5 이상이어야 함)"; fi
  (cd "$CODE" && "$PY" scripts/req04_f0_runner.py plan) > "$RUN/logs/plan.log" 2>&1 && ok "숫자와 등록에 없는 선택 = $RUN/logs/plan.log (시작 전에 끝의 선택 줄을 읽어 주세요)" || bad "plan 실패"
  if [ "$BAD" -gt 0 ]; then echo "⛔ $BAD 곳이 걸렸다 — 시작하지 않는다"; return 1; fi
  sums | sha256sum | awk '{print $1}' > "$RUN/checked"
  echo "✅ 점검 끝.  등록 런은 아직 없다.  시작 = start 줄 (1저자)"
}

start(){
  local item=${1:-} go=${2:-} hours log
  if [ $# -ge 2 ]; then shift 2; else shift $#; fi
  case "$item" in f01|f02|f05) hours=0.5;; f06) hours=1;; f03|f04|f07) hours=8;; *) echo "⛔ 항목은 f01–f07 가운데 하나"; return 2;; esac
  if [ "$(cat "$RUN/checked" 2> /dev/null)" = "$(sums | sha256sum | awk '{print $1}')" ] && same "$CODE"; then :; else echo "⛔ 먼저 check 를 끝까지 통과해야 한다"; return 2; fi
  if [ -e "$OUT/$item" ]; then echo "⛔ $item 결과 폴더가 이미 있다 — 다시 돌리지 않는다"; return 2; fi
  mkdir -p "$OUT" "$RUN/logs"
  log=$RUN/logs/$item.log
  set -- "$PY" scripts/req04_f0_runner.py "$item" --lmp "$LMP" --mpi "$MPI" --out "$OUT" --choices @CHOICES@ --go "$go" --cap-hours "$hours" --cap-gb 4 "$@"
  cd "$CODE" || return 2
  case "$item" in
    f03|f04|f07) nohup nice "$@" > "$log" 2>&1 &
      sleep 3
      if [ -e "$OUT/$item" ]; then echo "▶ $item 을 뒤에서 시작했다 (상한 $hours 시간) — 이 창은 닫지 마세요 · 보기 = f0.sh status"; else cat "$log"; return 2; fi;;
    *) nice "$@" 2>&1 | tee "$log";;
  esac
}

case "${1:-}" in
  check) check;;
  start) shift; start "$@";;
  status) (cd "$CODE" && "$PY" scripts/req04_f0_runner.py status --out "$OUT");;
  bundle) (cd "$CODE" && "$PY" scripts/req04_f0_runner.py bundle --out "$OUT");;
  *) echo "check · start <항목> \"1저자 GO 날짜\" · status · bundle";;
esac
'''

START_TEXT = '''# 등록 런 — 한 줄씩, 앞 줄이 '넘음' 으로 끝난 뒤에 (날짜는 치는 날로)
bash ~/req04_f0_20261223/f0.sh start f01 "1저자 GO 2026-12-24"
bash ~/req04_f0_20261223/f0.sh start f02 "1저자 GO 2026-12-24"
bash ~/req04_f0_20261223/f0.sh start f03 "1저자 GO 2026-12-24"
# 아래 --set 은 1저자가 정하는 것이다 (README 의 결정 2 · 4 · 5) — 빼면 등록 글 그대로 돈다
bash ~/req04_f0_20261223/f0.sh start f04 "1저자 GO 2026-12-24" --set plate_slowdown=from_start
bash ~/req04_f0_20261223/f0.sh start f05 "1저자 GO 2026-12-24"
bash ~/req04_f0_20261223/f0.sh start f06 "1저자 GO 2026-12-24" --set energy_check_break=no
bash ~/req04_f0_20261223/f0.sh start f07 "1저자 GO 2026-12-24" --set plate_slowdown=from_start --set s4_Z_over_solid=0.35
# 결정 1 을 개정하면 f05 · f06 · f07 세 줄 끝에 모두 --set zero_area_contact=leave_unbonded 를 더한다
# 보기 · 묶기
watch -n 30 bash ~/req04_f0_20261223/f0.sh status
bash ~/req04_f0_20261223/f0.sh bundle
'''


def build(root: Path = ROOT) -> str:
    sums = "\n".join(f"{hashlib.sha256((root / f).read_bytes()).hexdigest()}  {f}" for f in FILES)
    body = SCRIPT.replace("@SUMS@", sums).replace("@N@", str(len(FILES))).replace("@CHOICES@", FOLDER + "/choices_proposed.json")
    return "set +H\nmkdir -p ~/req04_f0_20261223\ncat > ~/req04_f0_20261223/f0.sh <<'F0_SH_EOF'\n" + body + "F0_SH_EOF\nbash ~/req04_f0_20261223/f0.sh check\n"


def lint(text: str) -> list:
    bad = []
    if BANG in text:
        bad.append("느낌표")
    if "\t" in text or "\r" in text:
        bad.append("탭이나 CR")
    if not text.endswith("\n"):
        bad.append("끝 줄바꿈")
    for d in ("F0_SH_EOF", "F0_SHA_EOF"):
        if len(re.findall(rf"^{d}$", text, re.M)) != (1 if d in text else 0):
            bad.append(f"here-doc 끝말 {d}")
    if re.search(r"<<\s*[A-Za-z]", text):
        bad.append("따옴표 없는 here-doc")
    if re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b|[\w.]+@[\w.]+\.\w+|https?://|/home/|/mnt/|/root/", text):
        bad.append("주소 · 계정 · 개인 경로")
    p = subprocess.run(["bash", "-n"], input=text, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if p.returncode:
        bad.append("bash 문법: " + p.stdout.strip())
    return bad


FAKE_PY = """import sys, runpy, os
a = sys.argv[1:]
name = os.path.basename(a[0]) if a else ""
if name in ("test_req04_weak_boundary.py", "test_req04_f0_runner.py"):
    print("OK"); sys.exit(0)
if name == "req04_f0_runner.py" and a[1] in ("check", "known"):
    print("실행본 가짜" if a[1] == "check" else "알려진 답 시험: 1 / 1 맞음 · 1 s"); sys.exit(0)
if name == "req04_f0_runner.py" and os.environ.get("FAKE_RUN"):
    d = os.path.join(a[a.index("--out") + 1], a[1]); os.makedirs(d); open(os.path.join(d, "argv.txt"), "w", encoding="utf-8").write(chr(10).join(a[1:])); sys.exit(0)
sys.argv = a
sys.path.insert(0, os.path.dirname(os.path.abspath(a[0])))
runpy.run_path(a[0], run_name="__main__")
"""


def selftest() -> int:
    """가짜 집에서: 파일이 원격에 없으면 멈춤 → 올리면 점검 통과 → GO 없이는 시작 안 함 → 파일 하나를 고치면 거부."""
    text, checks = build(), []

    def note(name, ok, more=""):
        checks.append(bool(ok))
        print(("  맞음  " if ok else "  틀림  ") + name + (f" — {more}" if more and not ok else ""))
    note("블록 꼴", not lint(text), str(lint(text)))
    note("꼴 검사가 느낌표 · 탭 · 주소를 잡는다", all(lint(text + x) for x in ("echo hi" + BANG + "\n", "a\tb\n", "# 10.1.2.3\n", "cat <<X\nX\n")))
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    with tempfile.TemporaryDirectory() as t:
        home, origin = Path(t) / "home", Path(t) / "x-DEM-DFT.git"
        work = home / "clone"
        home.mkdir()
        run = lambda *a, cwd=None: subprocess.run(list(a), cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)  # noqa: E731
        branch = "claude/stoic-knuth-NObVQ"
        run("git", "init", "-q", "--bare", str(origin))
        run("git", "init", "-q", "-b", branch, str(work))
        run("git", "remote", "add", "origin", str(origin), cwd=work)
        (work / "a.txt").write_text("1")
        commit = lambda m: (run("git", "add", "-A", cwd=work), run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", m, cwd=work), run("git", "push", "-q", "origin", branch, cwd=work))  # noqa: E731
        commit("first")
        fake, lmp = Path(t) / "fakepy.py", Path(t) / "lmp"
        fake.write_text(FAKE_PY, encoding="utf-8")
        wrap = Path(t) / "py"
        wrap.write_text("#" + BANG + f"/bin/sh\nexec {sys.executable} {fake} \"$@\"\n")
        lmp.write_text("#" + BANG + "/bin/sh\necho no\n")
        for p in (wrap, lmp):
            p.chmod(0o755)
        env.update(HOME=str(home), PY=str(wrap), LMP=str(lmp))
        sh = lambda s: subprocess.run(["bash"], input=s, env=env, cwd=str(home), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)  # noqa: E731
        f0 = "bash ~/req04_f0_20261223/f0.sh "
        moved = origin.rename(origin.with_name("gone"))
        r = sh(text)
        note("원격에 닿지 못하면 그렇게 말한다", "받지 못했다" in r.stdout and "✅ 점검 끝" not in r.stdout, r.stdout)
        moved.rename(origin)
        r = sh(text)
        note("원격에 파일이 없으면 멈춘다", "sha256 과 다르다" in r.stdout and "✅ 점검 끝" not in r.stdout, r.stdout)
        r = sh(f0 + 'start f01 "1저자 GO 2026-12-24"')
        note("점검 전에는 시작하지 않는다", "먼저 check" in r.stdout and not (home / "req04_f0_20261223/out").exists(), r.stdout)
        for f in FILES:
            (work / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, work / f)
        commit("files")
        r = sh(text)
        note("올린 뒤에는 점검 통과 · 등록 런 0", "✅ 점검 끝" in r.stdout and not (home / "req04_f0_20261223/out").exists(), r.stdout)
        for go in ("", '"GO"', '"1저자 GO"'):
            r = sh(f0 + "start f01 " + go)
            note(f"GO 글이 {go or '없으면'} → 거부", "거부" in r.stdout and not (home / "req04_f0_20261223/out/f01").exists(), r.stdout)
        r = sh(f0 + 'start f03 "1저자 GO 2026-12-24"')
        note("앞 항목이 없으면 거부", "앞 항목 f01" in r.stdout and not (home / "req04_f0_20261223/out/f03").exists(), r.stdout)
        env["FAKE_RUN"] = "1"
        for item in ("f01", "f03"):
            r = sh(f0 + f'start {item} "1저자 GO 2026-12-24" --set plate_slowdown=from_start --set s4_Z_over_solid=0.35')
            p = home / "req04_f0_20261223/out" / item / "argv.txt"
            got = p.read_text(encoding="utf-8").split("\n") if p.is_file() else []
            note(f"{item} 의 start 줄이 GO · 상한 · --set 을 그대로 넘긴다", got[:1] == [item] and "1저자 GO 2026-12-24" in got and got[-4:] == ["--set", "plate_slowdown=from_start", "--set", "s4_Z_over_solid=0.35"]
                 and got[got.index("--cap-gb") + 1] == "4" and (item != "f03" or "뒤에서 시작했다" in r.stdout), r.stdout + " ".join(got))
        r = sh(f0 + 'start f03 "1저자 GO 2026-12-24"')
        note("결과 폴더가 있으면 다시 돌리지 않는다", "이미 있다" in r.stdout, r.stdout)
        del env["FAKE_RUN"]
        code = home / "req04_f0_20261223/code/scripts/req04_f0_judge.py"
        code.write_text(code.read_text(encoding="utf-8").replace("95, 100", "99, 100"), encoding="utf-8")
        r = sh(f0 + 'start f01 "1저자 GO 2026-12-24"')
        note("코드 한 글자가 바뀌면 거부", "먼저 check" in r.stdout, r.stdout)
    print(f"블록 자기 시험: {sum(checks)} / {len(checks)}")
    return 0 if all(checks) else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    text = build()
    bad = lint(text) + (["start 줄: " + BANG] if BANG in START_TEXT or "\t" in START_TEXT else [])
    if bad:
        print("⛔ 꼴이 틀리다: " + " · ".join(bad))
        return 1
    if "--check" in sys.argv:
        ok = BLOCK.is_file() and BLOCK.read_text(encoding="utf-8") == text and START.is_file() and START.read_text(encoding="utf-8") == START_TEXT
        print("블록: " + ("그대로" if ok else "낡았다 — 다시 만든다"))
        return 0 if ok else 1
    for path, body in ((BLOCK, text), (START, START_TEXT)):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    print(f"썼다: {BLOCK.relative_to(ROOT)} ({len(text.encode())} 바이트) · {START.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
