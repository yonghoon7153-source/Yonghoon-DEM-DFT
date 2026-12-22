#!/usr/bin/env bash
# GV 재현 ② — 2 단계 회수 블록의 목록 조회 셋 (크기 · 제외 목록 · 색인 목록) 을 문서의 그 줄 그대로 꺼내, 조회가 끝 코드 7 로 끝날 때를 본다.
#   bash gv_lists.sh <저장소 뿌리> [커밋]
set -u
ROOT=$(cd "$1" && pwd); REV=${2:-1957613ef}; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
git -C "$ROOT" show "$REV:kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md" | awk '/^```bash$/ {b = 1; next} b && /^```$/ {exit} b {print}' > "$T/blk"
line() { grep -aF -- "$1" "$T/blk" | head -1 | sed -E 's/^ *&& //; s/ *\\$//'; }
mkdir -p "$T/bin" "$T/jd/sub"; F=$(command -v find); G=$(command -v git)
printf '#!/bin/bash\n[ -e "%s/on" ] && exit 7\nexec %s "$@"\n' "$T" "$F" > "$T/bin/find"
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = ls-files ] && [ -e "%s/on" ] && exit 7; done\nexec %s "$@"\n' "$T" "$G" > "$T/bin/git"; chmod +x "$T/bin/"*
run() { PATH=$T/bin:$PATH S=$T/jd JD=$T/jd CAP=4096 bash -c "$1"'; echo "    끝 코드 $? · BIG=[${BIG:-}] · SK=[${SK:-}]"'; }
head -c 4097 /dev/zero > "$T/jd/big.out"; echo x > "$T/jd/late.EXIT"
A=$(line 'BIG=$(cd "$S"'); B=$(line 'SK=$(cd "$JD"')
echo "크기 검사 줄 (4 KiB 로 줄인 상한 · 4097 B 파일이 있다)"; rm -f "$T/on"; echo "  find 정상:"; run "$A"; touch "$T/on"; echo "  find 끝 코드 7:"; run "$A"
echo "제외 목록 줄 (폴더 sub · late.EXIT 가 있다)"; rm -f "$T/on"; echo "  find 정상:"; run "$B"
#   앞쪽 (X=) 은 && 로 이어져 멈춘다 — 뒤쪽 (SK=) 만 실패하는 때를 보려고 두 번째 부름부터 실패시킨다
printf '#!/bin/bash\n[ -e "%s/on" ] && { [ -e "%s/once" ] && exit 7; : > "%s/once"; }\nexec %s "$@"\n' "$T" "$T" "$T" "$F" > "$T/bin/find"; touch "$T/on"; rm -f "$T/once"; echo "  두 번째 find 만 끝 코드 7:"; run "$B"
echo "색인 목록 줄 (ls-files | update-index)"; git init -q "$T/r"; cd "$T/r" || exit 2; echo a > a; git -c user.name=x -c user.email=x@example.invalid add a; rm -f "$T/on"
C='git -C . ls-files -z | git -C . update-index -z --skip-worktree --stdin'; grep -aqF 'git -C "$W" ls-files -z | git -C "$W" update-index -z --skip-worktree --stdin' "$T/blk" && echo "  문서에 그 꼴이 있다"
PATH=$T/bin:$PATH bash -c "$C"; echo "  정상 끝 코드 $? · 표시된 파일 $($G ls-files -v | grep -c '^S')"; $G update-index --no-skip-worktree a; touch "$T/on"; PATH=$T/bin:$PATH bash -c "$C"; echo "  ls-files 끝 코드 7 → 줄의 끝 코드 $? · 표시된 파일 $($G ls-files -v | grep -c '^S')"
