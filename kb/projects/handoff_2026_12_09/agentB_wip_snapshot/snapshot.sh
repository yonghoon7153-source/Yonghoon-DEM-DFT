#!/usr/bin/env bash
# 에이전트 B 작업 폴더 스냅숏 → kb/projects/handoff_2026_12_09/agentB_wip_snapshot/ → 그 폴더만 커밋 → 대피 브랜치 push
#   한 번:  bash agentB_snapshot.sh once      · 되풀이: bash agentB_snapshot.sh loop [초=600]
#   바뀐 게 없으면 커밋하지 않는다 · B 의 index 는 안 건드린다 (B index 를 복사한 임시 index — 빈 index 로 시작하면 작업 폴더 3 GB 를 다 다시 해시한다) · 내 커밋과는 flock 으로 줄 세운다
set -u
REPO=/home/user/Yonghoon-DEM-DFT
WT=$REPO/.claude/worktrees/agent-aa9b9a87e9f276db1
SCR=/tmp/claude-0/s/202744465932/scratchpad/agentB_1209
REL=kb/projects/handoff_2026_12_09/agentB_wip_snapshot
OUT=$REPO/$REL
BR=claude/evac-2026-12-09
LOCK=$REPO/.git/wip_snapshot.lock
snap() {
  [ -d "$WT" ] || { echo "[$(date '+%H:%M:%S')] 작업 폴더 없음 — 건너뜀"; return 0; }
  mkdir -p "$OUT"; local T; T=$(mktemp -d)
  cp "$REPO/.git/worktrees/$(basename "$WT")/index" "$T/idx" && GIT_INDEX_FILE=$T/idx git -C "$WT" add -A \
    && GIT_INDEX_FILE=$T/idx git -C "$WT" diff --cached --binary HEAD > "$T/worktree.patch" || { echo "diff 실패"; rm -rf "$T"; return 1; }
  GIT_INDEX_FILE=$T/idx git -C "$WT" diff --cached --stat HEAD | tail -40 > "$T/stat.txt"
  if [ -d "$SCR" ]; then
    tar --sort=name --owner=0 --group=0 --numeric-owner --mtime='2026-12-09 00:00Z' --exclude=venv --exclude=__pycache__ \
        -C "$(dirname "$SCR")" -cf - "$(basename "$SCR")" | gzip -n > "$T/scratch.tar.gz"
  fi
  local changed=0 f
  for f in worktree.patch scratch.tar.gz; do
    [ -f "$T/$f" ] || continue
    cmp -s "$T/$f" "$OUT/$f" || { cp "$T/$f" "$OUT/$f"; changed=1; }
  done
  if [ "$changed" = 1 ]; then
    local now base ps ss
    now=$(TZ=Asia/Seoul date '+%Y-%m-%d %H:%M:%S KST'); base=$(git -C "$WT" rev-parse HEAD)
    ps=$(sha256sum < "$OUT/worktree.patch" | cut -c1-64); ss=$( [ -f "$OUT/scratch.tar.gz" ] && sha256sum < "$OUT/scratch.tar.gz" | cut -c1-64 )
    python3 - "$OUT/MANIFEST.json" "$now" "$base" "$ps" "$ss" "$T/stat.txt" <<'PY'
import json, sys
p, now, base, ps, ss, stat = sys.argv[1:]
json.dump({"what": "에이전트 B (DEM 03 2 단계 도구) 작업 폴더의 커밋 전 변경 스냅숏 — 컨테이너 재시작 · 회수 대비 (사용자 12-09 '재시작돼도 휘발되지 않게')",
           "taken_at": now, "base_commit": base, "worktree": ".claude/worktrees/agent-aa9b9a87e9f276db1 (로컬 · 저장소 밖)",
           "files": {"worktree.patch": {"sha256": ps, "what": "git diff --binary HEAD (추적 + 새 파일 · .gitignore 존중)"},
                     "scratch.tar.gz": {"sha256": ss or None, "what": "B 의 scratch (venv · __pycache__ 뺌)"}},
           "diff_stat_tail": open(stat).read().splitlines(),
           "restore": ["git worktree add --detach <새 폴더> " + base, "git -C <새 폴더> apply --binary worktree.patch",
                       "tar -xzf scratch.tar.gz -C <scratch 상위 폴더>"],
           "⚠": "적용 안 한 참고용 · 미완성일 수 있다 · 메인이 리뷰 · 시험 뒤에만 커밋한다 (이 스냅숏은 그 커밋이 아니다)"},
          open(p, "w"), ensure_ascii=False, indent=1)
PY
    ( cd "$REPO" && flock "$LOCK" bash -c "git add -A '$REL' && git commit -q --only '$REL' -m 'WIP 스냅숏 — 에이전트 B 작업 폴더 ($now · 적용 안 한 참고용 · 재시작 대비)' -m 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Er41drwDRfvL6hhZbVtBiw' && for i in 1 2 3 4; do timeout 120 git push -q origin $BR && break; sleep \$((2**i)); done" ) \
      && echo "[$(date '+%H:%M:%S')] 스냅숏 커밋 · push ($(git -C "$REPO" log -1 --format=%h))" || echo "[$(date '+%H:%M:%S')] ⚠ 커밋 · push 실패"
  else echo "[$(date '+%H:%M:%S')] 바뀐 것 없음"; fi
  rm -rf "$T"
}
case "${1:-once}" in
  once) snap ;;
  loop) while :; do snap; sleep "${2:-600}"; done ;;
esac
