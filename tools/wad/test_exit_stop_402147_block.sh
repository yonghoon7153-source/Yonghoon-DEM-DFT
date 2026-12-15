#!/usr/bin/env bash
# =============================================================================
# test_exit_stop_402147_block.sh — 허브 §20 (402147 한도 전 EXIT 정지) 붙여넣기 블록 가짜 HOME 시험
#
#   bash tools/wad/test_exit_stop_402147_block.sh            # 양성 1 + 음성 6
#   bash tools/wad/test_exit_stop_402147_block.sh --mutate   # sha256 문턱을 끄면 빨개지는지
#
# 블록 원문은 kb/projects/dem_request03_lpscl_gb_2026_12_07.md '## 20.' 절 첫 ```bash 울타리에서 그대로 읽는다.
# 가짜: HOME · bare origin (claude/friendly-meitner-lldvar · 진짜 도구 파일) · squeue · tmux · date (지금을 12-15 17:30 KST 로 옮긴다 —
#       블록 시각이 박혀 있어 실제 시각과 무관하게 돌게) · 잡 폴더 (진짜 봉인 입력 02_open_relax.in · 가짜 .out · .bfgs)
# 진짜: bash · git · coreutils · 도구 tools/wad/exit_stop_relax_ibb.sh
# 못 보는 것: 'tmux 가 없다' 길 (이 컨테이너에 tmux 가 있다) · 띄운 뒤 19:15 의 실제 EXIT 동작 (도구 --selftest 몫) · ibb 의 NFS · Slurm
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/dem_request03_lpscl_gb_2026_12_07.md
HEADING='## 20. `402147` 한도'
BR=claude/friendly-meitner-lldvar
BLOCK0=$(awk -v h="$HEADING" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "⛔ 블록을 못 찾았다: $DOC '$HEADING'"; exit 2; }
pass=0; fail=0
ck(){ if [ "$2" = "$3" ]; then pass=$((pass+1)); echo "  ✓ $1"; else fail=$((fail+1)); echo "  ✗ $1 — 얻음 [$2] 기대 [$3]"; fi; }
REALDATE=$(command -v date)
NOW_FAKE=$(TZ=Asia/Seoul "$REALDATE" -d '2026-12-15T17:30' +%s)

setup(){   # $1 = 사례 폴더 · 나머지 = 바꿀 것 (badtool · nobranch · pending · exitthere · session)
  local C=$1; shift; local H=$C/home O=$C/origin.git S=$C/seed b=$C/bin
  rm -rf "$C"; mkdir -p "$H/work/ibb_jobs/gbrlx010_402147/tmp_02_open_relax" "$b" "$S/tools/wad"
  cp "$REPO/tools/wad/exit_stop_relax_ibb.sh" "$S/tools/wad/"
  case " $* " in *" badtool "*) echo "# 바뀐 줄" >> "$S/tools/wad/exit_stop_relax_ibb.sh" ;; esac
  git -C "$S" init -q && git -C "$S" add -A && git -C "$S" -c user.email=t@t -c user.name=t commit -qm seed
  git init -q --bare "$O"
  case " $* " in *" nobranch "*) git -C "$S" push -q "$O" HEAD:refs/heads/other 2>/dev/null ;; *) git -C "$S" push -q "$O" HEAD:refs/heads/$BR 2>/dev/null ;; esac
  git clone -q "$O" "$H/work/Yonghoon-DEM-DFT" 2>/dev/null
  local D=$H/work/ibb_jobs/gbrlx010_402147
  cp "$REPO/db/inputs/dem_req03_gb_relax_2026_12_08/010_0.25/02_open_relax.in" "$D/"
  printf '     number of bfgs steps    =   73\n     number of bfgs steps    =   74\n' > "$D/02_open_relax.out"
  echo bfgs > "$D/tmp_02_open_relax/02_open_relax.bfgs"
  case " $* " in *" exitthere "*) : > "$D/02_open_relax.EXIT" ;; esac
  case " $* " in *" pending "*) echo PENDING > "$C/sq" ;; *) echo RUNNING > "$C/sq" ;; esac
  cat > "$b/squeue" <<EOS
#!/usr/bin/env bash
s=\$(cat "$C/sq" 2>/dev/null); [ -n "\$s" ] && echo "\$s"; exit 0
EOS
  cat > "$b/tmux" <<EOS
#!/usr/bin/env bash
case "\$1" in
  has-session) [ -e "$C/tmux_session" ] ;;
  new-session) shift; while [ \$# -gt 1 ]; do shift; done; printf '%s\n' "\$1" > "$C/tmux_cmd"; : > "$C/tmux_session" ;;
  *) exit 1 ;;
esac
EOS
  cat > "$b/date" <<EOS
#!/usr/bin/env bash
for a in "\$@"; do case "\$a" in -d|-d*|--date*) exec "$REALDATE" "\$@" ;; esac; done
exec "$REALDATE" -d "@\$(( $NOW_FAKE + \$("$REALDATE" +%s) - $("$REALDATE" +%s) ))" "\$@"
EOS
  case " $* " in *" session "*) : > "$C/tmux_session" ;; esac
  chmod +x "$b"/*
}
runb(){   # $1 = 사례 폴더 · $2 = 블록 → rc
  local C=$1
  ( cd "$C" && HOME="$C/home" PATH="$C/bin:$PATH" GIT_CONFIG_NOSYSTEM=1 bash -c "$2" ) > "$C/out.txt" 2>&1; echo $?
}

T=$(mktemp -d)
cases(){   # $1 = 블록
  local B=$1 C
  echo "[블록 시험] 양성"
  C=$T/p; setup "$C"
  ck "양성: rc 0" "$(runb "$C" "$B")" 0
  ck "양성: '✅ 띄움'" "$(grep -c '✅ 띄움' "$C/out.txt")" 1
  ck "양성: 도구가 sha256 그대로 깔렸다" "$(sha256sum "$C/home/work/ibb_jobs/exit_stop_relax_ibb.sh" 2>/dev/null | awk '{print $1}')" "$(sha256sum "$REPO/tools/wad/exit_stop_relax_ibb.sh" | awk '{print $1}')"
  ck "양성: tmux 명령에 --at 2026-12-15T19:15 · --stage 02_open_relax · 잡 402147" "$(grep -c -- '--job 402147 .*--stage 02_open_relax --at 2026-12-15T19:15 --late 2026-12-15T19:40 --end 2026-12-15T19:58' "$C/tmux_cmd" 2>/dev/null)" 1
  ck "양성: 점검만 했지 EXIT 는 안 만들었다" "$([ -e "$C/home/work/ibb_jobs/gbrlx010_402147/02_open_relax.EXIT" ] && echo yes || echo no)" no
  echo "[블록 시험] 음성"
  C=$T/n1; setup "$C" badtool
  ck "⛔음성: origin 도구가 다르다 → 멈춤 (rc≠0)" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)" stop
  ck "⛔음성: 그때 'sha256 이 다르다' · tmux 안 띄움 · .new 안 남음" "$(grep -c 'sha256 이 다르다' "$C/out.txt")$([ -e "$C/tmux_cmd" ] && echo L || echo -)$([ -e "$C/home/work/ibb_jobs/exit_stop_relax_ibb.sh.new" ] && echo N || echo -)" "1--"
  C=$T/n2; setup "$C" nobranch
  ck "⛔음성: 브랜치 없음 → 멈춤 · tmux 안 띄움" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)$([ -e "$C/tmux_cmd" ] && echo L || echo -)" "stop-"
  C=$T/n3; setup "$C" pending
  ck "⛔음성: 잡 RUNNING 아님 → 점검 거부 · tmux 안 띄움" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)$([ -e "$C/tmux_cmd" ] && echo L || echo -)" "stop-"
  C=$T/n4; setup "$C" exitthere
  ck "⛔음성: EXIT 가 이미 있음 → 거부 · 남의 EXIT 그대로" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)$([ -e "$C/home/work/ibb_jobs/gbrlx010_402147/02_open_relax.EXIT" ] && echo E || echo -)" "stopE"
  C=$T/n5; setup "$C" session
  ck "⛔음성: tmux 세션 x402147 이 이미 있음 → 안 띄움" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)$([ -e "$C/tmux_cmd" ] && echo L || echo -)" "stop-"
  C=$T/n6; setup "$C"; sed -i "s/^exec \"$(printf '%s' "$REALDATE" | sed 's/[\/&]/\\&/g')\" -d \"@\\\$(( $NOW_FAKE /exec \"$(printf '%s' "$REALDATE" | sed 's/[\/&]/\\&/g')\" -d \"@\\\$(( $((NOW_FAKE + 8100)) /" "$C/bin/date"
  ck "⛔음성: 지금이 19:45 (≥ 19:40) → 점검 거부 · tmux 안 띄움" "$([ "$(runb "$C" "$B")" != 0 ] && echo stop || echo go)$([ -e "$C/tmux_cmd" ] && echo L || echo -)$(grep -c '너무 늦다' "$C/out.txt")" "stop-1"
}
if [ "${1:-}" = --mutate ]; then
  MB=${BLOCK0/'= "$EXP" ]'/'!= "x$EXP" ]'}
  [ "$MB" != "$BLOCK0" ] || { echo "⛔ 변이 대상 글이 없다"; exit 2; }
  cases "$MB"; rm -rf "$T"
  echo "[변이: sha256 문턱 끔] 통과 $pass · 실패 $fail (실패가 있어야 한다)"; [ "$fail" -gt 0 ]; exit $?
fi
[ "$(head -1 <<< "$BLOCK0")" = "set +H" ] && pass=$((pass+1)) && echo "  ✓ 구조: 첫 줄 set +H" || { fail=$((fail+1)); echo "  ✗ 구조: 첫 줄 set +H"; }
grep -q 'agy/evac' <<< "$BLOCK0" && { fail=$((fail+1)); echo "  ✗ 구조: agy/evac 브랜치를 쓴다"; } || { pass=$((pass+1)); echo "  ✓ 구조: friendly 에서 받는다 (agy/evac 아님)"; }
grep -q 'wt_gbsep' <<< "$(grep -v '^#\|echo' <<< "$BLOCK0")" && { fail=$((fail+1)); echo "  ✗ 구조: 402147 의 worktree 를 건드린다"; } || { pass=$((pass+1)); echo "  ✓ 구조: ~/work/wt_gbsep 를 안 건드린다"; }
cases "$BLOCK0"; rm -rf "$T"
echo "[블록 시험] 통과 $pass · 실패 $fail"; [ "$fail" = 0 ]
