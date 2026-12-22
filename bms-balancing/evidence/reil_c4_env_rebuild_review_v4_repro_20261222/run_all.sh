#!/bin/bash
# 주 세션 — 재현 둘을 같은 상태에서 한 번씩 돌리고 앞뒤 저장소 상태를 적는다 (재구축 실행 아님)
set -u
REPO=/home/user/Yonghoon-DEM-DFT; W=$(cd "$(dirname "$0")" && pwd)
SP0=/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad
state() { echo "HEAD $(git -C $REPO --no-optional-locks rev-parse HEAD) · index $(sha256sum $REPO/.git/index | cut -c1-16) · status 줄 $(git -C $REPO --no-optional-locks status --porcelain | wc -l) · SP0 $([ -e $SP0 ] && echo 있음 || echo 없음)"; }
{ echo "start $(date -u +%FT%TZ)"; state
  for s in "repro_cg $REPO $W/work" "git_env_probe $REPO $W/work /usr/local/bin/python3"; do set -- $s; n=$1; shift
    /usr/bin/python3.11 -I -B $W/$n.py "$@" > $W/$n.out.txt 2> $W/$n.err.txt; echo "$n rc $? · stdout $(stat -c %s $W/$n.out.txt) B · stderr $(stat -c %s $W/$n.err.txt) B"; done
  state; echo "end $(date -u +%FT%TZ)"; echo "work 폴더에 남은 것 $(ls -A $W/work | wc -l)"
  sha256sum $W/repro_cg.py $W/git_env_probe.py $REPO/bms-balancing/scripts/reil_c4_env_rebuild_run.py $REPO/bms-balancing/scripts/reil_c4_env_rebuild_harness.py $REPO/bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221/sandbox_lib.py | sed "s|$W/||; s|$REPO/||"; } | tee $W/meta.txt
