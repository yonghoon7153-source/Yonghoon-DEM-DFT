#!/usr/bin/env bash
# .claude/hooks/bash-guard.sh (PreToolUse Bash 가드 · 줄인 판) 파이프 시험.
#   쓰는 것 = 임시 폴더의 가짜 저장소뿐 · 실제 리포는 읽기만 (가드가 git diff --cached 를 본다).
#   가드에 먹이는 명령은 JSON 문자열일 뿐 실행하지 않는다 — 이 스크립트는 GIT_DIR 등을 정하지 않는다.
# 쓰는 법: bash scripts/test_bash_guard.sh [가드 경로] [실제 리포 경로]   (기본 = 이 리포의 가드 · 이 리포)
#   아무것도 안 하는 가드 (cat >/dev/null; exit 0) 를 넣으면 막아야 할 경우가 전부 실패해야 한다 (시험이 가드를 가려낸다).
set -uo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
G="${1:-$HERE/.claude/hooks/bash-guard.sh}"; REAL="${2:-$HERE}"
R=$(mktemp -d "${TMPDIR:-/tmp}/guardtest.XXXXXX"); trap 'rm -rf "$R"' EXIT
pass=0; fail=0
gt() { git -C "$R" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "$@"; }
mkdir -p "$R/docs/reviews" "$R/scripts" "$R/many"; gt init -q
echo '{"findings":[]}' > "$R/docs/reviews/findings.json"; echo '{}' > "$R/docs/reviews/claims.json"
printf 'import os,sys\nsys.exit(1 if os.path.exists(os.path.join(os.path.dirname(__file__),"FAIL")) else 0)\n' > "$R/scripts/check_review_findings.py"
for i in $(seq 1 600); do echo "$i" > "$R/many/f$i.txt"; done
gt add -A && gt commit -q -m init || { echo "가짜 저장소를 못 만들었다"; exit 1; }
# mk 명령 [cwd | - (cwd 칸 없음)] → 훅 입력 JSON
mk() { python3 -I -c 'import json,sys
d={"tool_name":"Bash","tool_input":{"command":sys.argv[1]}}
if sys.argv[2] != "-": d["cwd"]=sys.argv[2]
print(json.dumps(d))' "$1" "${2:-$R}"; }
# t 이름 기대rc JSON [가드를 돌릴 폴더]
t() { local rc; ( cd "${4:-$REAL}" && printf '%s' "$3" | CLAUDE_PROJECT_DIR="$REAL" bash "$G" >/dev/null 2>&1 ); rc=$?
      if [ "$rc" = "$2" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "✗ $1 rc=$rc 기대=$2"; fi; }
NL=$'\n'; BT='`'
# ── ① GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE ──
t ls 0 "$(mk 'ls -la')"
t gitdir-export 2 "$(mk 'export GIT_DIR=/x/.git && python3 t.py')"
t gitindex-prefix 2 "$(mk 'GIT_INDEX_FILE=/tmp/i git status')"
t worktree-env 2 "$(mk 'env GIT_WORK_TREE=/x git status')"
t second-line 2 "$(mk "cd /tmp${NL}export GIT_DIR=/x")"
t dollar-paren 2 "$(mk 'echo $(GIT_DIR=/x git rev-parse)')"
t backtick 2 "$(mk "echo ${BT}GIT_DIR=/x git rev-parse${BT}")"
t quoted-search 0 "$(mk 'grep -n "GIT_DIR=" scripts/x.sh')"
t unset 0 "$(mk 'unset GIT_DIR; git status')"
t other-var 0 "$(mk 'MY_GIT_DIR=/x make')"
t gitdir-guard-ok 0 "$(mk 'export GIT_DIR=/x  # guard-ok: test')"
# ── 원장 검사는 줄인 판에 없다 (원장이 바뀌고 원장 검사가 실패해도 통과) ──
t real-repo-commit 0 "$(mk 'git add -A && git commit -m x' "$REAL")"
echo '{"findings":[1]}' > "$R/docs/reviews/findings.json"; touch "$R/scripts/FAIL"
t no-ledger-check 0 "$(mk 'git add -A && git commit -m x')"
gt checkout -q -- docs/reviews/findings.json; rm -f "$R/scripts/FAIL"
# ── ② 색인에서 지운 파일 (경계 500 · 501) ──
gt rm -q --cached $(for i in $(seq 1 500); do printf 'many/f%s.txt ' "$i"; done)
t del-500-allowed 0 "$(mk "cd $R && git commit -m x" "$REAL")"
gt rm -q --cached many/f501.txt
t del-501-blocked 2 "$(mk "cd $R && git commit -m x" "$REAL")"
gt rm -r -q --cached --ignore-unmatch many
t C-commit 2 "$(mk "git -C $R commit -m x" "$REAL")"
t C-then-config 2 "$(mk "git -C $R -c user.name=t commit -m x" "$REAL")"
t config-then-C 2 "$(mk "git -c user.name=t -C $R commit -m x" "$REAL")"
t long-option 2 "$(mk "git --no-pager -C $R commit -m x" "$REAL")"
t relative-cd 2 "$(mk "cd ./$(basename "$R") && git commit -m x" "$(dirname "$R")")"
t cwd-only 2 "$(mk 'git commit -m x')"
t no-cwd-uses-pwd 2 "$(mk 'git commit -m x' -)" "$R"
t commit-guard-ok 0 "$(mk "cd $R && git commit -m x  # guard-ok: test")"
t commit-tree 0 "$(mk 'git commit-tree HEAD^{tree} -m x')"
t log-grep-commit 0 "$(mk 'git log --grep commit')"
t malformed-json 0 'not json { git commit -m x'
# ── ② 작업 트리에서 지운 파일 (-a · --all 일 때만 센다) ──
gt reset -q; rm -f "$R"/many/*.txt
t worktree-del-no-a 0 "$(mk "cd $R && git commit -m x" "$REAL")"
t worktree-del-amend 0 "$(mk "cd $R && git commit --amend -m x" "$REAL")"
t worktree-del-am 2 "$(mk "cd $R && git commit -am x" "$REAL")"
t worktree-del-all 2 "$(mk "cd $R && git commit --all -m x" "$REAL")"
echo "bash-guard 시험: $pass/$((pass+fail)) PASS"; [ "$fail" = 0 ]
