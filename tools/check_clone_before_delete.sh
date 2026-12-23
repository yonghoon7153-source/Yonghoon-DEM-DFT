#!/usr/bin/env bash
# check_clone_before_delete.sh — git 사본 폴더 (worktree · 따로 받은 clone) 를 지워도 되는지 읽기만 해서 본다.
#   쓰기:  bash tools/check_clone_before_delete.sh <폴더> …        시험:  bash tools/check_clone_before_delete.sh --selftest
#   폴더마다: 종류 · 고친 파일 · 새 파일 · git 이 무시하는 파일 · 다른 데 없는 커밋 · stash · 이 폴더에 기대는 것 (작업 폴더 · 객체를 빌린 사본 · 도는 프로그램 · 링크 · 설정 파일) → 판정 한 줄.
#   판정: ✅ 지워도 된다 (지우는 줄까지) · ⚠ 사람이 볼 것 (git 이 모르는 파일이 거기만 있을 수 있다) · ⛔ 지우지 않는다 (까닭).
# ⛔ 못 하는 것: 지우지 않는다 · GitHub 에 새로 묻지 않는다 (마지막으로 받은 원격 표시로 본다) · 무시된 파일이 중요한지는 모른다 (이름 · 크기만) ·
#    링크 · 설정은 홈 안만 본다 · 가지에서 이미 떨어져 reflog 에만 남은 커밋은 안 센다. 화면에 컴퓨터 이름 · 원격 주소는 안 찍고 홈은 ~ 로 줄인다.
set -u; export GIT_OPTIONAL_LOCKS=0 GIT_NO_LAZY_FETCH=1 GIT_TERMINAL_PROMPT=0 LC_ALL=C.UTF-8
H=$(cd "$HOME" && pwd -P)
t() { sed "s|$H|~|g"; }                                                    # 홈 → ~
sz() { du -sk "$1" 2>/dev/null | awk '{s=$1; printf (s>=1048576 ? "%.1f GB" : "%.1f MB"), (s>=1048576 ? s/1048576 : s/1024)}'; }
inside() { case "$1/" in "$2"/*) return 0;; esac; return 1; }               # $1 이 폴더 $2 이거나 그 안인가
show() { head -n 6 | cut -c1-150 | sed 's/^/       /' | t; }

scan() {   # 한 번만 훑는다 — git 사본 목록 · 폴더 이름이 든 링크 목록 (밖에서 폴더로 들어가는 링크는 그 이름을 꼭 쓴다) · 프로그램마다 연 자리
  local a names=""
  for a in "$@"; do [ -d "$a" ] && names="$names$(basename "$(cd "$a" && pwd -P)")"$'\n'; done
  GITS=$(find "$H" -xdev -maxdepth 6 \( -name node_modules -o -name miniforge -o -name miniforge3 \) -prune -o -name .git -print -prune 2>/dev/null)
  LINKS=$(find "$H" -xdev \( -name .git -o -name node_modules -o -name pkgs \) -prune -o -type l -printf '%p\t%l\n' 2>/dev/null | grep -F -f <(printf %s "$names") | while IFS=$'\t' read -r l x; do printf '%s\t%s\n' "$l" "$(readlink -m -- "$l")"; done)
  PROCS=$(find /proc/[0-9]*/cwd /proc/[0-9]*/exe /proc/[0-9]*/fd -maxdepth 1 -type l -printf '%p\t%l\n' 2>/dev/null)
}

one() {
  local a=$1 d kind main br n k x g no="" ask="" st
  [ -d "$a" ] || { echo "— $(printf %s "$a" | t): 폴더가 없다"; return 0; }
  d=$(cd "$a" && pwd -P); echo "== $(printf %s "$d" | t) · $(sz "$d")"
  if [ "$(git -C "$d" rev-parse --show-toplevel 2>/dev/null)" != "$d" ]; then echo "   ⛔ 지우지 않는다 — git 사본의 맨 위 폴더가 아니다 (이 도구로는 못 본다)"; return 0; fi
  main=$(cd "$d" && cd "$(git rev-parse --git-common-dir)" && pwd -P)
  if inside "$main" "$d"; then kind=clone; else kind=worktree; fi
  br=$(git -C "$d" symbolic-ref -q --short HEAD || echo "없음 (떨어진 커밋)")
  if [ $kind = clone ]; then echo "   종류: 따로 받은 사본 (원격 저장소 이름: $(git -C "$d" config --get remote.origin.url 2>/dev/null | sed 's|/*$||; s|.*[/:]||; s|\.git$||' | grep . || echo 없음)) · 가지 $br"
  else echo "   종류: 곁가지 작업 폴더 — 원본 $(dirname "$main" | t) · 가지 $br"; fi
  echo "   마지막 커밋: $(git -C "$d" log -1 --format='%cs %h %s' 2>/dev/null | cut -c1-110 | t)"
  # 파일
  st=$(git -C "$d" -c status.renames=false -c core.quotePath=false status --porcelain=v1 --ignored=matching --untracked-files=all 2>/dev/null) || { echo "   ⛔ 지우지 않는다 — git status 를 못 읽었다"; return 0; }
  n=$(printf '%s\n' "$st" | grep -cE '^[^?! ].|^ [^ ]'); [ "$n" = 0 ] || { no="$no · 고친 파일 $n 개"; echo "   고친 파일 $n 개"; printf '%s\n' "$st" | grep -E '^[^?! ].|^ [^ ]' | cut -c4- | show; }
  n=$(printf '%s\n' "$st" | grep -c '^??'); [ "$n" = 0 ] || { no="$no · git 이 모르는 새 파일 $n 개"; echo "   새 파일 $n 개 (올린 적 없음)"; printf '%s\n' "$st" | grep '^??' | cut -c4- | show; }
  n=$(printf '%s\n' "$st" | grep -c '^!!'); [ "$n" = 0 ] || { ask="$ask · git 이 무시하는 파일 · 폴더 $n 개"
    echo "   git 이 무시하는 것 $n 개 — 큰 것부터:"; printf '%s\n' "$st" | grep '^!!' | cut -c4- | head -n 3000 | while IFS= read -r x; do printf '%s\t%s\n' "$(du -sk "$d/$x" 2>/dev/null | cut -f1)" "$x"; done | sort -rn | awk -F'\t' '{printf "%9.1f MB  %s\n", $1/1024, $2}' | show; }
  n=$(git -C "$d" ls-files -v 2>/dev/null | grep -E '^[a-zS] ' | cut -c3- | while IFS= read -r x; do [ -e "$d/$x" ] && echo x; done | wc -l); [ "$n" = 0 ] || { ask="$ask · 바뀐 것을 숨기는 표시가 붙은 파일 $n 개"; echo "   바뀌어도 안 보이게 표시된 파일 $n 개 (skip-worktree · assume-unchanged)"; }
  # 커밋
  if [ $kind = clone ]; then
    n=$(git -C "$d" rev-list --count --exclude=refs/stash --glob='*' HEAD --not --remotes 2>/dev/null) || n=못읽음
    [ "$n" = 0 ] || { no="$no · 원격에 없는 커밋 $n 개"; echo "   원격에 없는 커밋 $n 개"; git -C "$d" log --format='%cs %h %s' --exclude=refs/stash --glob='*' HEAD --not --remotes 2>/dev/null | show; }
    n=$(git -C "$d" stash list 2>/dev/null | wc -l); [ "$n" = 0 ] || { no="$no · stash $n 개"; echo "   stash $n 개"; }
    k=$(git -C "$d" worktree list --porcelain 2>/dev/null | sed -n 's/^worktree //p' | while IFS= read -r x; do [ -d "$x" ] && ! inside "$x" "$d" && echo "$x"; done); [ -z "$k" ] || { no="$no · 다른 작업 폴더가 이 .git 을 쓴다"; echo "   이 .git 을 쓰는 작업 폴더:"; printf '%s\n' "$k" | show; }
  else
    n=$(git -C "$d" rev-list --count HEAD --not --glob='*' 2>/dev/null) || n=못읽음
    [ "$n" = 0 ] || { no="$no · 어느 가지에도 없는 커밋 $n 개"; echo "   어느 가지에도 없는 커밋 $n 개 (지우면 잃는다)"; git -C "$d" log --format='%cs %h %s' HEAD --not --glob='*' 2>/dev/null | show; }
    n=$(git -C "$d" rev-list --count HEAD --not --remotes 2>/dev/null) || n=못읽음
    [ "$n" = 0 ] || echo "   참고: 원격에 없는 커밋 $n 개 — 가지에 달려 있으면 원본 .git 에 남는다"
  fi
  # 기대는 것
  k=$(printf '%s\n' "$GITS" | while IFS= read -r g; do inside "$g" "$d" && continue; [ -f "$g/objects/info/alternates" ] && grep -qF "$d/" "$g/objects/info/alternates" && dirname "$g"; done); [ -z "$k" ] || { no="$no · 다른 사본이 여기 객체를 빌려 쓴다"; echo "   객체를 빌려 쓰는 사본:"; printf '%s\n' "$k" | show; }
  k=$(printf '%s\n' "$PROCS" | awk -F'\t' -v d="$d" '$2 == d || index($2, d "/") == 1 {split($1, q, "/"); print q[3]}' | sort -un | while read -r x; do echo "$x $(cat "/proc/$x/comm" 2>/dev/null)"; done); [ -z "$k" ] || { no="$no · 여기서 도는 프로그램"; echo "   여기서 도는 프로그램 (PID 이름):"; printf '%s\n' "$k" | show; }
  k=$(printf '%s\n' "$LINKS" | while IFS=$'\t' read -r g x; do [ -n "$x" ] && inside "$x" "$d" && ! inside "$g" "$d" && echo "$g"; done); [ -z "$k" ] || { no="$no · 이 폴더를 가리키는 링크 $(printf '%s\n' "$k" | wc -l) 개"; echo "   이 폴더를 가리키는 링크:"; printf '%s\n' "$k" | show; }
  x=${d#"$H"/}; k=$( { grep -lF -- "$x" "$H"/.bashrc "$H"/.profile "$H"/.bash_profile "$H"/.bash_aliases "$H"/.zshrc "$H"/.tmux.conf "$H"/.config/systemd/user/* 2>/dev/null; crontab -l 2>/dev/null | grep -qF -- "$x" && echo crontab; } | grep .); [ -z "$k" ] || { ask="$ask · 설정 파일이 이 이름을 쓴다"; echo "   이 이름을 쓰는 설정:"; printf '%s\n' "$k" | show; }
  if [ -n "$no" ]; then echo "   ⛔ 지우지 않는다 —${no# ·}${ask:+ (그 밖에:${ask# ·})}"
  elif [ -n "$ask" ]; then echo "   ⚠ 사람이 볼 것 —${ask# ·}. 위 목록이 다 필요 없는 것이면 지워도 된다"
  else echo "   ✅ 지워도 된다"; fi
  if [ -z "$no" ]; then if [ $kind = worktree ]; then echo "      지우는 줄: git -C $(dirname "$main" | t) worktree remove $(printf %s "$d" | t)"; else echo "      지우는 줄: rm -rf -- $(printf %s "$d" | t)"; fi; fi
}

selftest() {
  local T ok=0 bad=0 o p; T=$(mktemp -d); T=$(cd "$T" && pwd -P); trap 'rm -rf "$T"' RETURN
  export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.invalid GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.invalid; local v; for v in $(compgen -e | grep '^GIT_CONFIG_\(COUNT\|KEY\|VALUE\)'); do unset "$v"; done
  local M=$T/home/main; mkdir -p "$T/home"; git init -q -b m "$T/src"; ( cd "$T/src"; echo a > a; printf 'big/\n*.log\n' > .gitignore; git add -A; git commit -qm one ); git clone -q --bare "$T/src" "$T/origin/Our-Repo.git" 2>/dev/null; git clone -q "$T/origin/Our-Repo.git" "$M"
  run() { HOME=$T/home bash "$0" "$@" 2>&1; }
  chk() { if eval "$2"; then ok=$((ok+1)); echo "  ⭕ $1"; else bad=$((bad+1)); echo "  ⛔ $1"; printf '%s\n' "$o" | sed 's/^/      | /' | head -30; fi; }
  w() { git -C "$M" worktree add -q --detach "$T/home/$1" 2>/dev/null; }; c() { git clone -q "$T/origin/Our-Repo.git" "$T/home/$1"; }
  w w1; o=$(run "$T/home/w1"); chk "깨끗한 곁가지 → ✅ · 지우는 줄 = worktree remove" 'grep -q "✅ 지워도 된다" <<<"$o" && grep -q "git -C ~/main worktree remove ~/w1$" <<<"$o"'
  chk "화면에 진짜 홈 경로 · 원격 주소가 없다" '! grep -qF "$T" <<<"$o"'
  c c1; o=$(run "$T/home/c1"); chk "깨끗한 사본 → ✅ · 지우는 줄 = rm · 저장소 이름만" 'grep -q "✅ 지워도 된다" <<<"$o" && grep -q "rm -rf -- ~/c1$" <<<"$o" && grep -q "이름: Our-Repo)" <<<"$o" && ! grep -qF "$T" <<<"$o"'
  touch -d '2020-01-01' "$T/home/c1/a"; p=$(stat -c %i.%y "$T/home/c1/.git/index"); o=$(run "$T/home/c1"); chk "색인을 안 건드린다 (읽기만 — 시각만 바뀐 파일이 있어도)" '[ "$p" = "$(stat -c %i.%y "$T/home/c1/.git/index")" ] && grep -q "✅ 지워도 된다" <<<"$o"'
  echo b >> "$T/home/c1/a"; o=$(run "$T/home/c1"); chk "⛔음성: 고친 파일" 'grep -q "⛔ 지우지 않는다 — 고친 파일 1 개" <<<"$o" && ! grep -q "지우는 줄" <<<"$o"'
  git -C "$T/home/c1" add a; o=$(run "$T/home/c1"); chk "⛔음성: add 만 한 것도 고친 파일" 'grep -q "⛔ 지우지 않는다 — 고친 파일 1 개" <<<"$o"'
  w w2; echo x > "$T/home/w2/메모 새 파일.txt"; o=$(run "$T/home/w2"); chk "⛔음성: 새 파일 (한글 · 빈칸 이름 그대로)" 'grep -q "⛔ 지우지 않는다 — git 이 모르는 새 파일 1 개" <<<"$o" && grep -q "메모 새 파일.txt" <<<"$o"'
  w w3; mkdir -p "$T/home/w3/big"; head -c 3000000 /dev/zero > "$T/home/w3/big/r"; echo l > "$T/home/w3/x.log"; o=$(run "$T/home/w3"); chk "무시된 파일만 → ⚠ · 큰 것부터" 'grep -q "⚠ 사람이 볼 것 — git 이 무시하는 파일 · 폴더 2 개" <<<"$o" && [ "$(grep -A1 "큰 것부터" <<<"$o" | tail -1 | grep -c "big/")" = 1 ] && ! grep -q "✅" <<<"$o"'
  w w4; ( cd "$T/home/w4"; echo z > z; git add z; git commit -qm only-here ); o=$(run "$T/home/w4"); chk "⛔음성: 가지 없는 곁가지의 커밋" 'grep -q "⛔ 지우지 않는다 — 어느 가지에도 없는 커밋 1 개" <<<"$o" && grep -q only-here <<<"$o"'
  git -C "$T/home/w4" switch -q -c keep; o=$(run "$T/home/w4"); chk "가지에 달린 커밋 → ✅ + 참고 줄" 'grep -q "✅ 지워도 된다" <<<"$o" && grep -q "참고: 원격에 없는 커밋 1 개" <<<"$o"'
  c c2; ( cd "$T/home/c2"; git switch -q -c side; echo s > s; git add s; git commit -qm side-only; git switch -q m ); o=$(run "$T/home/c2"); chk "⛔음성: 사본의 다른 가지에만 있는 커밋" 'grep -q "⛔ 지우지 않는다 — 원격에 없는 커밋 1 개" <<<"$o" && grep -q side-only <<<"$o"'
  c c3; ( cd "$T/home/c3"; echo q >> a; git stash -q ); o=$(run "$T/home/c3"); chk "⛔음성: stash" 'grep -q "⛔ 지우지 않는다 — stash 1 개" <<<"$o"'
  c c4; ( cd "$T/home/c4"; git update-ref refs/keep/one "$(git commit-tree -p HEAD -m hidden-ref HEAD^{tree})" ); o=$(run "$T/home/c4"); chk "⛔음성: 이름이 다른 ref 에만 있는 커밋" 'grep -q "⛔ 지우지 않는다 — 원격에 없는 커밋 1 개" <<<"$o"'
  c c5; git -C "$T/home/c5" worktree add -q --detach "$T/home/c5w" 2>/dev/null; o=$(run "$T/home/c5"); chk "⛔음성: 다른 작업 폴더가 이 .git 을 쓴다" 'grep -q "⛔ 지우지 않는다 — 다른 작업 폴더가 이 .git 을 쓴다" <<<"$o" && grep -q "~/c5w" <<<"$o"'
  c c6; git clone -q --shared "$T/home/c6" "$T/home/c6s"; o=$(run "$T/home/c6"); chk "⛔음성: 다른 사본이 객체를 빌려 쓴다" 'grep -q "⛔ 지우지 않는다 — 다른 사본이 여기 객체를 빌려 쓴다" <<<"$o"'
  c c7; ( cd "$T/home/c7" && exec sleep 60 ) & p=$!; sleep 0.3; o=$(run "$T/home/c7"); kill $p; wait $p 2>/dev/null; chk "⛔음성: 여기서 도는 프로그램" 'grep -q "⛔ 지우지 않는다 — 여기서 도는 프로그램" <<<"$o" && grep -q "$p sleep" <<<"$o"'
  c c71; ( cd "$T/home/c71" && exec sleep 60 ) & p=$!; sleep 0.3; o=$(run "$T/home/c7"); kill $p; wait $p 2>/dev/null; chk "이름이 비슷한 폴더 (c71) 에서 도는 프로그램은 c7 과 상관없다" 'grep -q "✅ 지워도 된다" <<<"$o"'
  c c8; ln -s "$T/home/c8/a" "$T/home/link_abs"; mkdir "$T/home/sub"; ln -s ../c8 "$T/home/sub/link_rel"; o=$(run "$T/home/c8"); chk "⛔음성: 가리키는 링크 (절대 · 상대)" 'grep -q "⛔ 지우지 않는다 — 이 폴더를 가리키는 링크 2 개" <<<"$o"'
  c c81; o=$(run "$T/home/c81"); chk "이름이 비슷한 폴더 (c8 · c81) 를 섞지 않는다" 'grep -q "✅ 지워도 된다" <<<"$o"'
  c c9; echo "alias x='cd ~/c9'" > "$T/home/.bashrc"; o=$(run "$T/home/c9"); chk "설정 파일이 쓰는 이름 → ⚠" 'grep -q "⚠ 사람이 볼 것 — 설정 파일이 이 이름을 쓴다" <<<"$o"'; rm "$T/home/.bashrc"
  c c10; ( cd "$T/home/c10"; git update-index --skip-worktree a; echo hid >> a ); o=$(run "$T/home/c10"); chk "숨긴 표시가 붙은 파일 → ⚠" 'grep -q "⚠ 사람이 볼 것 — 바뀐 것을 숨기는 표시가 붙은 파일 1 개" <<<"$o"'
  mkdir "$T/home/plain"; o=$(run "$T/home/plain" "$T/home/none"); chk "⛔음성: git 사본이 아닌 폴더 · 없는 폴더" 'grep -q "맨 위 폴더가 아니다" <<<"$o" && grep -q "none: 폴더가 없다" <<<"$o" && ! grep -q "✅" <<<"$o"'
  mkdir "$T/home/c9/in"; o=$(run "$T/home/c9/in"); chk "⛔음성: 사본 안의 하위 폴더" 'grep -q "맨 위 폴더가 아니다" <<<"$o"'
  o=$(run "$T/home/w1" "$T/home/c81"); chk "여러 폴더를 한 번에" '[ "$(grep -c "✅ 지워도 된다" <<<"$o")" = 2 ]'
  chk "지운 것이 없다" '[ -d "$T/home/w1" ] && [ -d "$T/home/c1" ] && [ "$(git -C "$M" worktree list | wc -l)" = 5 ]'
  echo "  check_clone_before_delete selftest: ⭕ $ok · ⛔ $bad"; [ $bad = 0 ]
}

case "${1:-}" in
  --selftest) selftest; exit $?;;
  ""|-h|--help) sed -n '2,7p' "$0"; exit 2;;
esac
echo "읽기만 한다 — 아무것도 지우지 않는다 (홈을 한 번 훑느라 몇 분 걸릴 수 있다)"
scan "$@"; for a in "$@"; do one "$a"; done; echo "== 끝"
