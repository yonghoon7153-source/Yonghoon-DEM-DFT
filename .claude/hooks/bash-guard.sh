#!/usr/bin/env bash
# PreToolUse(Bash) 가드 — 원장에 적힌 사고 꼴 둘만 막는다 (exit 2 = 그 호출만 막고 이유를 Claude 에게 보인다).
#   ① 명령에서 GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE 을 정하거나 export 함 (SELF-169)
#   ② git commit 이 파일을 500 개 넘게 지움 = 색인에서 지운 파일 + (-a · --all 이면) 작업 트리에서 지운 파일 (SELF-200)
#   줄인 판 (1저자 12-15 · 유튜브 노트 제안 2): 커밋 때 원장 검사는 넣지 않았다.
#   풀기 = 1저자가 허락한 호출에만 명령 끝에 `# guard-ok: <이유>`.  훅 자신의 고장 · 시간 초과는 막지 않는다 (exit 0).
#   한계 = 명령 글자에 보이는 꼴만 본다: 스크립트 파일 안 · 변수로 만든 값 · 따옴표 바로 뒤 ("GIT_DIR=…") ·
#          --git-dir · --work-tree 옵션은 못 본다.  따옴표 안 문장도 글자로 본다 (grep "export GIT_DIR=" 은 막힌다).
#          커밋 저장소 = git -C 폴더 → 첫 줄 `cd 폴더 &&|;` → 훅 입력 cwd → 훅의 지금 폴더 순.
#   시험 = scripts/test_bash_guard.sh
in=$(cat)
case "$in" in *GIT_DIR=*|*GIT_WORK_TREE=*|*GIT_INDEX_FILE=*|*commit*) ;; *) exit 0 ;; esac
j=$(printf '%s' "$in" | python3 -I -c 'import json,sys
d=json.load(sys.stdin); sys.stdout.write(str(d.get("cwd") or "")+"\n"+str(d["tool_input"]["command"]))' 2>/dev/null) || exit 0
w=${j%%$'\n'*}; cmd=${j#*$'\n'}
case "$cmd" in *"# guard-ok:"*) exit 0 ;; esac
if printf '%s\n' "$cmd" | grep -Eq '(^|[;&|[:space:](`])GIT_(DIR|WORK_TREE|INDEX_FILE)='; then
  echo "⛔ 명령에서 GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE 을 정하지 · export 하지 않는다 (SELF-169) — git 이 필요하면 scratch 사본 안에서 git init" >&2; exit 2
fi
# git [-C 폴더 | -c 키=값 | --옵션[=값]]… commit
re='(^|[;&|[:space:](`])git([[:space:]]+-[Cc][[:space:]]+[^[:space:]]+|[[:space:]]+--[a-z-]+(=[^[:space:]]*)?)*[[:space:]]+commit([[:space:]]|$)'
line=$(printf '%s\n' "$cmd" | grep -E "$re" | head -1)
[ -n "$line" ] || exit 0
pre=$(printf '%s\n' "$line" | grep -oE "$re" | head -1)
rest=${line#*"$pre"}; args=" ${rest%%[;&|]*} "
d=$(printf '%s\n' "$pre" | sed -nE 's/.*[[:space:]]-C[[:space:]]+"?([^"[:space:]]+)"?.*/\1/p')
[ -n "$d" ] || d=$(printf '%s\n' "$cmd" | sed -nE '1s/^[[:space:]]*cd[[:space:]]+"?([^";&[:space:]]+)"?[[:space:]]*(&&|;).*/\1/p')
d=${d/#\~/$HOME}; case "$d" in /*) ;; "") d=${w:-$PWD} ;; *) d=${w:-$PWD}/$d ;; esac
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE   # 훅 자신의 git 은 상속된 값이 아니라 위 폴더를 본다
n=$(git --no-optional-locks -C "$d" diff --cached --diff-filter=D --name-only 2>/dev/null | wc -l)
m=0
if printf '%s\n' "$args" | grep -Eq '[[:space:]](-[A-Za-z]*a[A-Za-z]*|--all)[[:space:]]'; then
  m=$(git --no-optional-locks -C "$d" ls-files --deleted 2>/dev/null | wc -l)
fi
n=$(( ${n:-0} + ${m:-0} ))
if [ "$n" -gt 500 ]; then
  echo "⛔ 이 커밋은 파일 ${n} 개를 지운다 (${d} · SELF-200) — 색인 · 작업 트리부터 확인 (빈 색인 · sparse · rm).  의도한 것이면 1저자 확인 뒤 # guard-ok: <이유>" >&2; exit 2
fi
exit 0
