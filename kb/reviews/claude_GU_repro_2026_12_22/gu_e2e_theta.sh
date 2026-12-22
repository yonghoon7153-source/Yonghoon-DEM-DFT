#!/usr/bin/env bash
# GU 재현 — θ 회수 (§4) · push (§4-1) 블록을 가짜 홈에서 끝까지 (우리 시험 도구 tools/wad/test_theta_v1_kgy_block.sh 의 차림만 빌리고 칸은 여기 것)
#   bash gu_e2e_theta.sh <저장소> <작업 폴더> ["y01 y21 …"]
# 문서는 커밋된 판 (HEAD) · 템플릿 런은 LJ (진짜 UMA · V1 값 없음) · kgy 에 접속하지 않는다.
# 못 하는 것: 진짜 UMA 런 · 사람이 목록을 보고 판단하는 단계 · §5 판정.
set -u
RP=$1; WK=$2; SEL=${3:-}
mkdir -p "$WK"; git -C "$RP" show "HEAD:kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md" > "$WK/doc.md" || exit 2
sed -e "s|^REPO=.*|REPO=$RP|" -e '/^CUR=""$/,$d' "$RP/tools/wad/test_theta_v1_kgy_block.sh" > "$WK/h.sh" || exit 2
cat >> "$WK/h.sh" <<'CASES_EOF'
row() { printf '%s | %s | %s | %s\n' "$1" "$2" "$3" "$4"; }
f4() { if [ "$LAST_RC" = 0 ]; then echo "회수 끝 (서식 $(sed -nE 's/^  서식 목록 — ([0-9]+) 줄.*/\1/p' "$CUR/out4.txt" | head -1) 줄 · $(grep -ac '^  서식 목록 비었음' "$CUR/out4.txt") 비었음)"; else echo "멈춤 — $(grep -a '⛔' "$CUR/out4.txt" | head -1 | cut -c1-100)"; fi; }
ps1() { if grep -aq '^✅ 올렸다' "$CUR/out.txt"; then echo "push 됨 (진짜 origin 받은 push $(psh_pushed))"; else echo "push 안 됨 — $(grep -a '⛔\|cannot overwrite\|fatal' "$CUR/out.txt" | head -1 | cut -c1-110)"; fi; }
y01() { mk_case y01 wt; put_job; local d n; d=$(jdir); n=$(cat "$d"/{done.txt,node.txt,gates.txt,chain.log,run.log,preflight.log} "$d/out/progress.txt" | grep -c .); run_fet4 "$FET"; local a; a=$(f4); run_psh ""; row y01 "대조 (손 안 댐)" "$a · 자유 형식 로그 일곱 파일 빈 줄 뺀 $n 줄 (LJ 템플릿)" "$(ps1)"; }
orefs() { git --git-dir="$CUR/origin.git" for-each-ref --format='%(objectname) %(refname)' | sha256sum | cut -c1-16; }
y02() { mk_case y02 wt; put_job; local a b c f; a=$(orefs); run_fet4 "$FET"; f=$(f4); b=$(orefs); run_psh ""; c=$(orefs)
  row y02 "§4 만 — origin 이 그대로인가" "$f" "$([ "$a" = "$b" ] && echo "회수 뒤 origin 의 ref 목록 그대로 (보낸 것 없음)" || echo "⚠ 회수 뒤 origin 이 바뀜") · 자 확인: §4-1 뒤에는 $([ "$b" = "$c" ] && echo "⚠ 안 바뀜" || echo 바뀜)"; }
y21() { mk_case y21 wt; put_job; run_fet4 "$FET"; local a; a=$(f4); reg_v1 20260101_000000 "$(printf 'z' | sha256sum | cut -c1-64)" > /dev/null 2>&1; run_psh ""; row y21 "Codex P2-1 §4 뒤 카드 등록 쌍이 다른 런 · 다른 봉인으로" "$a" "$(ps1)"; }
y2r() { mk_case y2r wt; put_job; run_fet4 "$FET"; local a; a=$(f4); local R=$CUR/rw; rm -rf "$R"; "$GITR" init -q -b "$BR" "$R"; echo x > "$R/x"; "$GITR" -C "$R" add -A; G -C "$R" commit -q -m other; "$GITR" -C "$R" push -q -f "$CUR/origin.git" "$BR" 2>/dev/null; run_psh ""; row y2r "Codex P2-1 대조 — 원격 가지가 이력이 다른 커밋으로 (θ 는 부모 검사 있음)" "$a" "$(ps1)"; }
y2g() { mk_case y2g wt; put_job; run_fet4 "$FET"; local a HM=$CUR/home; a=$(f4); local O=$CUR/other; "$GITR" clone -q --bare "$CUR/origin.git" "$CUR/other_origin.git"; "$GITR" clone -q "$CUR/other_origin.git" "$O" 2>/dev/null
  "$GITR" -C "$O" fetch -q "$HM/Yonghoon-DEM-DFT" "+refs/gbthv1/collect/*:refs/gbthv1/collect/*"; run_psh "" GIT_DIR="$O/.git"
  row y2g "agy P2-1 물려받은 GIT_DIR (§4-1)" "$a" "$(ps1) · 다른 저장소 origin 의 회수 폴더 파일 $("$GITR" --git-dir="$CUR/other_origin.git" ls-tree -r --name-only "refs/heads/$BR" -- db/raw/dem_req03_gb_theta_v1_kgy_$JID | wc -l)"; }
y4g() { mk_case y4g wt; put_job; local O=$CUR/other HM=$CUR/home; "$GITR" clone -q "$CUR/origin.git" "$O" 2>/dev/null; run_fet4 "$FET" GIT_DIR="$O/.git"; row y4g "agy P2-1 물려받은 GIT_DIR (§4)" "$(f4)" "wt_gbth 의 저장소에 회수 ref $("$GITR" -C "$HM/Yonghoon-DEM-DFT" for-each-ref refs/gbthv1/collect | wc -l) · 다른 저장소에 $("$GITR" -C "$O" for-each-ref refs/gbthv1/collect | wc -l)"; }
y22() { mk_case y22 wt; put_job; run_fet4 "$FET" SHELLOPTS=noclobber; local a; a=$(f4); if [ "$LAST_RC" != 0 ]; then mk_case y22 wt; put_job; run_fet4 "$FET"; fi; run_psh "" SHELLOPTS=noclobber; row y22 "agy P2-2 부른 셸 set -C (θ)" "$a" "$(ps1)"; }
y27() { mk_case y27 wt; put_job; run_fet4 "$FET" BASHOPTS=nocasematch; local a; a=$(f4); run_psh "" BASHOPTS=nocasematch; row y27 "agy P2-7 부른 셸 nocasematch (보통 런)" "$a" "$(ps1)"; }
y28() { mk_case y28 wt; put_job; local d; d=$(jdir)/done.txt; sed -i 's/^RC=0 /RC=0\xff /' "$d"; run_fet4 "$FET"; row y28 "agy P2-8 done.txt 'RC=0' 뒤 못 푼 바이트 (이 런)" "$(f4)" "—"; }
for c in ${SEL:-y01 y02 y21 y2r y2g y4g y22 y27 y28}; do $c; done
CASES_EOF
WK_OUT=$WK SEL=$SEL DOC=$WK/doc.md TMPDIR=$WK PYTHONDONTWRITEBYTECODE=1 bash "$WK/h.sh"
