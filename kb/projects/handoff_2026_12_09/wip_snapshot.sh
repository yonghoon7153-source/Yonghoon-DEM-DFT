#!/usr/bin/env bash
# 에이전트 작업 폴더 스냅숏 (커밋 전 변경 + scratch) → kb/projects/handoff_2026_12_09/<이름>_wip_snapshot/ → 바뀐 폴더만 한 커밋 → 대피 브랜치 push
#   bash wip_snapshot.sh once | loop [초=600]   · 대상 = 아래 TARGETS (이름|worktree|scratch)
#   바뀐 게 없으면 커밋하지 않는다 · 에이전트 index 는 안 건드린다 (그 index 를 복사한 임시 index — 빈 index 로 시작하면 작업 폴더 3 GB 를 다 다시 해시한다)
#   메인 커밋과는 flock .git/wip_snapshot.lock 으로 줄 세운다
set -u
REPO=/home/user/Yonghoon-DEM-DFT
BASE=kb/projects/handoff_2026_12_09
BR=claude/evac-2026-12-09
LOCK=$REPO/.git/wip_snapshot.lock
SP=/tmp/claude-0/s/202744465932/scratchpad
TARGETS=(
  "agentB|$REPO/.claude/worktrees/agent-aa9b9a87e9f276db1|$SP/agentB_1209"
  "agentC|$REPO/.claude/worktrees/agent-abfdf96ccf00298de|$SP/agentC_1209"
)
snap_one() {  # 이름 worktree scratch → 바뀌면 0 (그 폴더 경로를 CHANGED 에 더함)
  local name=$1 WT=$2 SCR=$3 REL=$BASE/$1_wip_snapshot; local OUT=$REPO/$REL T
  [ -d "$WT" ] || return 1
  mkdir -p "$OUT"; T=$(mktemp -d)
  cp "$REPO/.git/worktrees/$(basename "$WT")/index" "$T/idx" && GIT_INDEX_FILE=$T/idx git -C "$WT" add -A \
    && GIT_INDEX_FILE=$T/idx git -C "$WT" diff --cached --binary HEAD > "$T/worktree.patch" || { echo "$name diff 실패"; rm -rf "$T"; return 1; }
  GIT_INDEX_FILE=$T/idx git -C "$WT" diff --cached --stat HEAD | tail -40 > "$T/stat.txt"
  [ -d "$SCR" ] && tar --sort=name --owner=0 --group=0 --numeric-owner --mtime='2026-12-09 00:00Z' --exclude=venv --exclude=__pycache__ \
      -C "$(dirname "$SCR")" -cf - "$(basename "$SCR")" | gzip -n > "$T/scratch.tar.gz"
  local changed=1 f; changed=0
  for f in worktree.patch scratch.tar.gz; do [ -f "$T/$f" ] || continue; cmp -s "$T/$f" "$OUT/$f" || { cp "$T/$f" "$OUT/$f"; changed=1; }; done
  if [ "$changed" = 1 ]; then
    python3 - "$OUT/MANIFEST.json" "$name" "$(TZ=Asia/Seoul date '+%Y-%m-%d %H:%M:%S KST')" "$(git -C "$WT" rev-parse HEAD)" "$WT" "$T/stat.txt" <<'PY'
import json, sys, hashlib, os
p, name, now, base, wt, stat = sys.argv[1:]
d = os.path.dirname(p)
sha = lambda f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest() if os.path.exists(os.path.join(d, f)) else None
json.dump({"what": f"{name} 작업 폴더의 커밋 전 변경 스냅숏 — 컨테이너 재시작 · 회수 대비 (사용자 12-09 '재시작돼도 휘발되지 않게')",
           "taken_at": now, "base_commit": base, "worktree": os.path.relpath(wt, "/home/user/Yonghoon-DEM-DFT") + " (로컬 · 저장소 밖)",
           "files": {"worktree.patch": {"sha256": sha("worktree.patch"), "what": "git diff --binary HEAD (추적 + 새 파일 · .gitignore 존중)"},
                     "scratch.tar.gz": {"sha256": sha("scratch.tar.gz"), "what": "scratch (venv · __pycache__ 뺌)"}},
           "diff_stat_tail": open(stat).read().splitlines(),
           "restore": ["git worktree add --detach <새 폴더> " + base, "git -C <새 폴더> apply --binary worktree.patch", "tar -xzf scratch.tar.gz -C <scratch 상위 폴더>"],
           "⚠": "적용 안 한 참고용 · 미완성일 수 있다 · 메인이 리뷰 · 시험 뒤에만 커밋한다 (이 스냅숏은 그 커밋이 아니다)"},
          open(p, "w"), ensure_ascii=False, indent=1)
PY
    CHANGED+=("$REL")
  fi
  rm -rf "$T"; return 0
}
cycle() {
  CHANGED=(); local t name wt scr
  for t in "${TARGETS[@]}"; do IFS='|' read -r name wt scr <<< "$t"; snap_one "$name" "$wt" "$scr"; done
  if [ "${#CHANGED[@]}" -gt 0 ]; then
    local now; now=$(TZ=Asia/Seoul date '+%H:%M KST'); local list="${CHANGED[*]}"
    ( cd "$REPO" && flock "$LOCK" bash -c "git add -A $list && git commit -q --only $list -m 'WIP 스냅숏 — 에이전트 작업 폴더 ($now · $(printf '%s ' "${CHANGED[@]##*/}" | sed 's/_wip_snapshot//g;s/ $//') · 적용 안 한 참고용 · 재시작 대비)' -m 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Er41drwDRfvL6hhZbVtBiw' && for i in 1 2 3 4; do timeout 120 git push -q origin $BR && break; sleep \$((2**i)); done" ) \
      && echo "[$(date '+%H:%M:%S')] 커밋 · push ($(git -C "$REPO" log -1 --format=%h)) ${CHANGED[*]##*/}" || echo "[$(date '+%H:%M:%S')] ⚠ 커밋 · push 실패"
  else echo "[$(date '+%H:%M:%S')] 바뀐 것 없음"; fi
}
case "${1:-once}" in once) cycle ;; loop) while :; do cycle; sleep "${2:-600}"; done ;; esac
