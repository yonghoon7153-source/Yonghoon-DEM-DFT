#!/usr/bin/env bash
# GU 재현 — 2 단계 회수 · push 블록을 가짜 홈에서 끝까지 (우리 시험 도구 tools/wad/test_stage2_fetch_block_v2.sh 의 차림만 빌리고 칸은 여기 것)
#   bash gu_e2e_stage2.sh <저장소> <작업 폴더> ["x41 x42 …"]
# 문서는 커밋된 판 (HEAD) 을 꺼내 쓴다. 주소는 문서용 · 이름은 지어낸 것 · ibb 에 접속하지 않는다.
# 못 하는 것: 진짜 Slurm · 진짜 QE 출력 · 사람이 목록을 보고 판단하는 단계.
set -u
RP=$1; WK=$2; SEL=${3:-}
mkdir -p "$WK"; git -C "$RP" show "HEAD:kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md" > "$WK/doc.md" || exit 2
sed -e "s|^REPO=.*|REPO=$RP|" -e '/^CUR=""$/,$d' "$RP/tools/wad/test_stage2_fetch_block_v2.sh" > "$WK/h.sh" || exit 2
cat >> "$WK/h.sh" <<'CASES_EOF'
DL() { echo "$RAWP/${CN}_$CJ"; }
row() { printf '%s | %s | %s | %s\n' "$1" "$2" "$3" "$4"; }
coll() { if has "✅ 회수 커밋 끝"; then echo "회수 끝 (목록 $(sed -nE 's/^  ⚠ 서식 목록 ([0-9]+) 줄.*/\1/p' "$CUR/out.txt") 줄)"; else echo "멈춤 — $(grep -a '⛔' "$CUR/out.txt" | head -1 | cut -c1-90)"; fi; }
psh() { if phas "✅ 회수 push 끝"; then echo "push 됨"; else echo "push 안 됨 — $(grep -a '⛔\|cannot overwrite\|fatal' "$CUR/pout.txt" | head -1 | cut -c1-110)"; fi; }
onorigin() { git --git-dir="$CUR/origin.git" show "refs/heads/$BR:$(DL)/$1" 2>/dev/null; }
x01() { mk_case x01 gbrlx111 510111; run_block; run_push; row x01 "대조 (손 안 댐)" "$(coll)" "$(psh)"; }
orefs() { git --git-dir="$CUR/origin.git" for-each-ref --format='%(objectname) %(refname)' | sha256sum | cut -c1-16; }
x02() { mk_case x02 gbrlx111 510111; local a b c; a=$(orefs); run_block; b=$(orefs); run_push; c=$(orefs)
  row x02 "회수 블록만 — origin 이 그대로인가" "$(coll)" "$([ "$a" = "$b" ] && echo "회수 뒤 origin 의 ref 목록 그대로 (보낸 것 없음)" || echo "⚠ 회수 뒤 origin 이 바뀜") · 자 확인: push 블록 뒤에는 $([ "$b" = "$c" ] && echo "⚠ 안 바뀜" || echo 바뀜)"; }
inlist() { local z; z=$(grep -a '^    파일:줄 ' "$CUR/out.txt" | tr ' ' '\n' | grep "^$1" | tr '\n' ' '); echo "${z:-없음}"; }
x4() {  # $1 칸 · $2 = 대괄호 안 · $3 = 밖
  mk_case $1 gbrlx111 510111; local JD; JD=$(JDOF); mkdir "$JD/sub"; : > "$JD/sub/x"$'\n'"[$2]$3"$'\n\n'"> [$2]: example.invalid"$'\n''.EXIT'
  run_block; run_push; onorigin collect_510111.txt > "$CUR/collect.md"; cp "$CUR/collect.md" "$WK_OUT/$1_collect.md"
  row $1 "P1-4 ① .EXIT 이름에 줄바꿈 (하위 폴더 · '[$2]$3')" "$(coll) · 목록의 collect 줄: $(inlist collect_510111)" "$(psh) · origin 의 collect 에 그 줄 $(grep -cxF "[$2]$3" "$CUR/collect.md")"; }
x41() { x4 x41 198 .51.100.4; }
x41b() { x4 x41b 198.51. 100.4; }
x42() { mk_case x42 gbrlx111 510111; local JD; JD=$(JDOF); mkdir "$JD/s" "$JD/\").51.100.4"; : > "$JD/s/[198](example.invalid \"a.EXIT"
  run_block; run_push; onorigin collect_510111.txt > "$CUR/collect.md"; cp "$CUR/collect.md" "$WK_OUT/x42_collect.md"
  row x42 "P1-4 ② EXIT_LEFT · SKIPPED 두 줄에 걸친 링크" "$(coll) · 목록의 collect 줄: $(inlist collect_510111) (SKIPPED = $(grep -n '^SKIPPED=' "$CUR/collect.md" | cut -d: -f1) 째 줄)" "$(psh)"; }
x51() { mk_case x51 gbrlx111 510111; local JD; JD=$(JDOF); python3 -I -c 'import sys; open(sys.argv[1], "wb").write(b"".join(b"step %3d  10%%\rstep %3d 100%%\n" % (i, i) for i in range(205)))' "$JD/00_progress.log"
  printf 'progress 10%%\rprogress 100%%\nnode peer 198.51.<b>100.7</b>\n' > "$JD/zz_note.txt"; run_block; run_push
  local l g=없음; l=$(inlist zz_note.txt); grep -aq '^      gbv zz_note.txt ' "$CUR/out.txt" && g=있음
  row x51 "P1-5 앞 파일 205 줄 (줄 가운데 CR) + 뒤 파일" "$(coll) · zz_note.txt 가 파일:줄에: $l · gbv 에: $g · 파일별 수에: $(grep -a '^    파일별 ' "$CUR/out.txt" | grep -o 'zz_note.txt [0-9]*')" "$(psh)"; }
x52() { mk_case x52 gbrlx111 510111; local JD; JD=$(JDOF); printf 'node peer 198.51.<b>100.7</b>\n' > "$JD/zz_note.txt"; run_block; row x52 "P1-5 대조 — CR 없는 같은 줄" "$(coll)" "—"; }
x12b() { mk_case x12b gbrlx111 510111; run_block; local M=$CH/work/Yonghoon-DEM-DFT r=refs/gbrlx/collect/gbrlx111_510111 c t n; c=$(git -C "$M" rev-parse "$r")
  t=$(printf '100644 blob %s\tchain.log\n' "$(printf 'other text\n' | git -C "$M" hash-object -w --stdin)" | git -C "$M" mktree); for n in gbrlx111_510111 "${RAWP##*/}" raw db; do t=$(printf '040000 tree %s\t%s\n' "$t" "$n" | git -C "$M" mktree); done
  git -C "$M" update-ref "$r" "$(git -C "$M" -c user.name=t -c user.email=t@t commit-tree "$t" -p "$c^" -m moved)"
  { sed -n 's/^      \(gbv() .*\)$/\1/p' "$CUR/out.txt"; echo 'gbv chain.log 1'; } > "$CUR/gbv.sh"
  local s; s=$(HOME=$CH bash --norc "$CUR/gbv.sh" 2>&1 | head -1); run_push
  row x12b "Codex P1-2b 회수 뒤 로컬 ref 가 옮겨짐" "$(coll) · gbv 가 보인 것: '$s'" "$(psh)"; }
x21() { mk_case x21 gbrlx111 510111; run_block; local D2; D2=$(dgst); git clone -q --bare "$T/origin.git" "$CUR/other_origin.git"; git clone -q "$CUR/other_origin.git" "$CUR/other" 2>/dev/null
  local c; c=$(git -C "$CH/work/Yonghoon-DEM-DFT" rev-parse refs/gbrlx/collect/gbrlx111_510111); git -C "$CUR/other" fetch -q "$CH/work/Yonghoon-DEM-DFT" "$c" 2>/dev/null || git -C "$CUR/other" fetch -q "$CH/work/Yonghoon-DEM-DFT" "+refs/gbrlx/collect/*:refs/gbrlx/collect/*"
  git -C "$CUR/other" update-ref refs/gbrlx/collect/gbrlx111_510111 "$c"; XENV=(GIT_DIR="$CUR/other/.git"); run_push "" "$D2"
  local o; o=$(git --git-dir="$CUR/other_origin.git" ls-tree --name-only "refs/heads/$BR:$RAWP" 2>/dev/null | tr '\n' ' ')
  row x21 "P2-1 물려받은 GIT_DIR (push 블록)" "$(coll)" "$(psh) · 진짜 origin 에 회수 폴더 $(onorigin done.txt | grep -c '^RC=') · 다른 저장소 origin 에: ${o:-없음}"; }
x22() { mk_case x22 gbrlx111 510111; XENV=(SHELLOPTS=noclobber); run_block; local a; a=$(coll); XENV=(); mk_case x22 gbrlx111 510111; run_block; XENV=(SHELLOPTS=noclobber); run_push; row x22 "P2-2 부른 셸 set -C" "$a" "$(psh)"; }
x23() { mk_case x23 gbrlx111 510111; local JD; JD=$(JDOF); cp -a "$JD" "${JD%/*}/GBRLX111_510111"; CN=GBRLX111; XENV=(BASHOPTS=nocasematch); run_block; row x23 "P2-3 nocasematch + 대문자 이름 (그 이름 폴더도 있음)" "$(coll)" "—"; }
x2a() { mk_case x2a gbrlx111 510111; run_block; local R=$CUR/rw; rm -rf "$R"; git init -q -b "$BR" "$R"; mkdir -p "$R/$INP/111_0.45"; echo changed > "$R/$INP/111_0.45/SHA256SUMS"; git -C "$R" add -A; git -C "$R" -c user.name=t -c user.email=t@t commit -q -m unrelated
  git -C "$R" push -q -f "$CUR/origin.git" "$BR" 2>/dev/null; run_push; row x2a "Codex P2-1 회수 뒤 원격 가지가 이력이 다른 커밋 · 다른 입력 봉인으로" "$(coll)" "$(psh)"; }
x2b() { mk_case x2b gbrlx111 510111; cat > "$CUR/bin/find" <<'FIND'
#!/bin/bash
if [ "$*" = '. -maxdepth 1 -type f -printf %f\n' ]; then /usr/bin/find "$@" | LC_ALL=C sort | head -1; exit 1; fi
exec /usr/bin/find "$@"
FIND
  chmod +x "$CUR/bin/find"; run_block; run_push; row x2b "Codex P2-2 RAW 목록 find 가 일부만 내고 실패 (고장 넣음)" "$(coll)" "$(psh) · origin RAW_SHA256SUMS $(onorigin RAW_SHA256SUMS | wc -l) 줄 / 파일 $(git --git-dir="$CUR/origin.git" ls-tree -r --name-only "refs/heads/$BR" -- "$(DL)" | wc -l) 개"; }
x2c() { mk_case x2c gbrlx111 510111; cat > "$CUR/bin/find" <<'FIND'
#!/bin/bash
case "$*" in *"-name *.receipt") exit 1;; esac
exec /usr/bin/find "$@"
FIND
  chmod +x "$CUR/bin/find"; run_block; row x2c "Codex P3 영수증 수 find 실패 (고장 넣음)" "$(coll) · 화면 '$(grep -ao '영수증 [0-9]* · 사후 검사 [0-9]*' "$CUR/out.txt" | head -1)' · 결속 '$(grep -ao '결속 [0-9]* 개' "$CUR/out.txt" | head -1)'" "—"; }
for c in ${SEL:-x01 x02 x41 x41b x42 x51 x52 x12b x21 x22 x23 x2a x2b x2c}; do $c; done
CASES_EOF
WK_OUT=$WK SEL=$SEL S2_FETCH_DOC=$WK/doc.md TMPDIR=$WK bash "$WK/h.sh"
