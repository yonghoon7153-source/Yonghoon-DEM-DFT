#!/usr/bin/env bash
# GV 재현 ④ — 고친 2 단계 회수 블록의 목록 줄 (제외 · 스냅숏 · 크기 · 색인) 을 문서에서 그대로 꺼내, 조회가 실패할 때 멈추는지 (고친 사람의 시험 도구를 안 쓴다)
#   bash gv_lists_after.sh <저장소 뿌리> <커밋 | 폴더>
set -u
ROOT=$(cd "$1" && pwd); SRC=$2; P=kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; ok=0; bad=0
{ if [ -d "$SRC" ]; then cat "$SRC/$P"; else git -C "$ROOT" show "$SRC:$P"; fi; } | awk '/^```bash$/ {b = 1; next} b && /^```$/ {exit} b {print}' > "$T/blk"
line() { grep -aF -- "$1" "$T/blk" | head -1 | sed -E 's/^ *&& //; s/ *\\$//'; }   # 그 줄 하나
A=$(line '{ X=$(cd "$JD" && find'); C=$(line 'cp -P -t "$S"'); B=$(line '{ BIG=$(cd "$S"'); I=$(line 'ls-files -z >')
for v in "$A" "$B" "$C" "$I"; do [ -n "$v" ] || { echo "✗ 줄을 못 찾았다"; bad=1; }; done
F=$(command -v find); G=$(command -v git); mkdir -p "$T/bin"
printf '#!/bin/bash\nn=$(( $(cat "%s/c" 2>/dev/null || echo 0) + 1 )); echo $n > "%s/c"; [ "$n" = "$(cat "%s/at" 2>/dev/null)" ] && exit 7\nexec %s "$@"\n' "$T" "$T" "$T" "$F" > "$T/bin/find"   # at 번째 부름만 실패 (아무것도 안 찍음)
printf '#!/bin/bash\nfor a in "$@"; do [ "$a" = ls-files ] && [ -e "%s/lsf" ] && { [ "$(cat "%s/lsf")" = part ] && printf "a\\0"; exit 7; }; done\nexec %s "$@"\n' "$T" "$T" "$G" > "$T/bin/git"; chmod +x "$T/bin/"*
go() { rm -f "$T/c"; echo "${2:-0}" > "$T/at"; rm -rf "$T/S" "$T/TMP"; mkdir -p "$T/S" "$T/TMP"; [ -z "${SEED:-}" ] || cp "$T/jd/"*.out "$T/S/"; o=$(cd "$T" && PATH=$T/bin:$PATH JD=$T/jd S=$T/S TMP=$T/TMP CAP=4096 W=$T/r J=1 bash -c "$1"' && echo "이어감 SK=[${SK:-}]"' 2>&1); }
is() { if [ "$2" = "$3" ]; then ok=$((ok + 1)); echo "✓ $1"; else bad=$((bad + 1)); echo "✗ $1 — $o"; fi; }
cont() { [[ $o == *이어감* ]] && echo 이어감 || echo 멈춤; }
mkdir -p "$T/jd/sub"; echo x > "$T/jd/a.out"; echo x > "$T/jd/late.EXIT"; "$G" init -q "$T/r"; echo a > "$T/r/a"; echo b > "$T/r/b"; "$G" -C "$T/r" add a b
go "$A"; is "제외 목록 — 정상이면 이어감 (sub · late.EXIT 가 적힌다)" "$(cont) $([[ $o == *'late.EXIT(f) sub(d)'* ]] && echo 둘다)" "이어감 둘다"
for n in 1 2; do go "$A" $n; is "제외 목록 — find $n 번째 부름이 실패하면 멈춤" "$(cont)" 멈춤; done
go "$C"; is "스냅숏 — 정상이면 이어감" "$(cont)" 이어감
for n in 1 2; do go "$C" $n; is "스냅숏 — find $n 번째 부름이 실패하면 멈춤" "$(cont)" 멈춤; done
SEED=1; go "$B"; is "크기 — 다 작으면 이어감" "$(cont)" 이어감; go "$B" 1; is "크기 — find 가 실패하면 멈춤" "$(cont)" 멈춤
head -c 4097 /dev/zero > "$T/jd/big.out"; go "$B"; is "크기 — 상한보다 1 바이트 큰 파일이면 멈춤" "$(cont)" 멈춤; rm "$T/jd/big.out"; SEED=
go "$I"; is "색인 — 정상이면 이어감 · 둘 다 표시" "$(cont) $("$G" -C "$T/r" ls-files -v | grep -c '^S')" "이어감 2"
"$G" -C "$T/r" update-index --no-skip-worktree a b; for w in none part; do echo $w > "$T/lsf"; go "$I"; is "색인 — ls-files 가 실패 (찍은 것: $w) 하면 멈춤 · 표시 0" "$(cont) $("$G" -C "$T/r" ls-files -v | grep -c '^S')" "멈춤 0"; done
echo "맞음 $ok · 어긋남 $bad"; [ "$bad" = 0 ]
