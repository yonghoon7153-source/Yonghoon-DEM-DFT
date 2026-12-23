#!/bin/bash
# 주 세션 — 확인 스크립트를 한 번 돌리고 앞뒤 저장소 상태를 적는다 (재구축 실행 아님)
set -u
REPO=/home/user/Yonghoon-DEM-DFT; W=$(cd "$(dirname "$0")" && pwd); T=${1:-$W/work}
SP0=/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad
state() { echo "HEAD $(git -C $REPO --no-optional-locks rev-parse HEAD) · index $(sha256sum $REPO/.git/index | cut -c1-16) · status 줄 $(git -C $REPO --no-optional-locks status --porcelain | wc -l) · SP0 $([ -e $SP0 ] && echo 있음 || echo 없음)"; }
{ echo "start $(date -u +%FT%TZ)"; state
  /usr/bin/python3.11 -I -B $W/repro_ch.py $REPO $T > $W/repro_ch.out.txt 2> $W/repro_ch.err.txt; echo "repro_ch rc $? · stdout $(stat -c %s $W/repro_ch.out.txt) B · stderr $(stat -c %s $W/repro_ch.err.txt) B"
  state; echo "end $(date -u +%FT%TZ)"; echo "work 폴더에 남은 것 $(ls -A $T | wc -l)"
  sha256sum $W/repro_ch.py $REPO/bms-balancing/scripts/reil_c4_env_rebuild_run.py $REPO/bms-balancing/scripts/reil_c4_env_rebuild_harness.py $REPO/bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222/sandbox_lib.py | sed "s|$W/||; s|$REPO/||"; } | tee $W/meta.txt
