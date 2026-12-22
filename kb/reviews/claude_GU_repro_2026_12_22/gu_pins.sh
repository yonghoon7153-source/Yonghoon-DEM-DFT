#!/usr/bin/env bash
# GU 재현 — 핀 만드는 도구 (tools/wad/theta_v1_kgy_pins.py --check) 를 커밋된 판의 사본 폴더에서 돌린다 (우리가 바꾼 줄만 다르다)
#   bash gu_pins.sh <저장소> <작업 폴더>
# 칸: 종료 0 = 신선 · 1 = 낡음 · 2 = 거부. '셸이 읽는 값' = 고친 실행기의 VOID_RUNS 줄들만 bash 로 읽었을 때 끝에 남는 값.
# 못 하는 것: 실행기를 돌리지 않는다 · 카드 · 결정 쪽 변이는 안 본다.
set -u
RP=$1; W=$2; rm -rf "$W"; mkdir -p "$W/r0"; export PYTHONDONTWRITEBYTECODE=1
git -C "$RP" archive HEAD tools/wad db/inputs/dem_req03_gb_sep_2026_12_07 db/properties/uma_checkpoint_provenance_2026_09_13.json db/governance/decisions.json kb/reviews/codex_GK_evidence_2026_12_15/pins.json \
  db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md | tar -x -C "$W/r0" || exit 2
RUN=tools/wad/run_gb_theta_uma_kgy.sh; GK=kb/reviews/codex_GK_evidence_2026_12_15/pins.json; P=$W/r0/tools/wad/theta_v1_kgy_pins.py
one() {  # $1 이름 · $2 = python 으로 사본을 고치는 글 (R = 사본 폴더)
  rm -rf "$W/r"; cp -r "$W/r0" "$W/r"; R=$W/r python3 -I -c "$2" || { echo "⛔ 차림 실패: $1"; return; }
  python3 "$P" --repo "$W/r" --write > "$W/w.txt" 2>&1; local a=$?; python3 "$P" --repo "$W/r" --check > "$W/c.txt" 2>&1; local b=$?   # 실행기 sha256 이 바뀌니 다시 쓴 뒤 검사 = 도구가 '맞다' 고 하나
  local v; v=$(grep -a 'VOID_RUNS' "$W/r/$RUN" | grep -aE '^[^#]*VOID_RUNS(\+?=)|printf -v VOID_RUNS|^[^#]*unset VOID_RUNS' | sed -n '1,9p' > "$W/v.sh"; bash --norc -c '. "$1" 2>/dev/null; x=${VOID_RUNS-(없음)}; x=${x//$'"'\\n'"'/⏎}; printf "%s%s" "${x:0:22}" "$([ ${#x} -gt 22 ] && printf " … %s" "${x: -12}")"' _ "$W/v.sh")
  printf '%s | 다시 쓰기 종료 %s · 검사 종료 %s | %s | 셸이 읽는 값: %s\n' "$1" "$a" "$b" "$(grep -aE '⛔|Traceback|Error|✓' "$W/c.txt" | tail -1 | cut -c1-110)" "$v"; }
IMP='import os,re,json; R=os.environ["R"]; f=R+"/tools/wad/run_gb_theta_uma_kgy.sh"; s=open(f,encoding="utf-8").read(); m=re.search(r"(?m)^VOID_RUNS=\x27[^\x27]*\x27[^\n]*$", s); L=m.group(0); q=re.match(r"VOID_RUNS=\x27[^\x27]*\x27", L).group(0)
def w(t): open(f,"w",encoding="utf-8").write(t)
'
one "대조 — 그대로" 'pass'
one "대조 — 같은 꼴 대입이 다른 줄에 하나 더" "$IMP"'w(s.replace(L, L+"\nVOID_RUNS=\x27other\x27",1))'
one "Codex P3 ① — 따옴표에 붙은 #note" "$IMP"'w(s.replace(L, q+"#note",1))'
one "Codex P3 ② — 다음 줄 export" "$IMP"'w(s.replace(L, L+"\nexport VOID_RUNS=\x27other\x27",1))'
one "agy P2-9 — 같은 줄 아닌 && 대입" "$IMP"'w(s.replace(L, L+"\ntrue && VOID_RUNS=\x27other\x27",1))'
one "agy P2-9 — declare" "$IMP"'w(s.replace(L, L+"\ndeclare VOID_RUNS=\x27other\x27",1))'
one "agy P2-9 — +=" "$IMP"'w(s.replace(L, L+"\nVOID_RUNS+=\x27other\x27",1))'
one "agy P2-9 — printf -v" "$IMP"'w(s.replace(L, L+"\nprintf -v VOID_RUNS other",1))'
one "agy P2-9 — unset" "$IMP"'w(s.replace(L, L+"\nunset VOID_RUNS",1))'
one "agy P2-9 — if 한 줄 꼴" "$IMP"'w(s.replace(L, L+"\nif true; then VOID_RUNS=\x27other\x27; fi",1))'
one "agy P2-9 — 들여 쓴 대입 (if 안)" "$IMP"'w(s.replace(L, L+"\nif true; then\n  VOID_RUNS=\x27other\x27\nfi",1))'
one "agy P2-9 — CK 를 export 로 다시" "$IMP"'c=re.search(r"(?m)^.*\bCK=[0-9a-f]{64}.*$", s).group(0); w(s.replace(c, c+"\nexport CK=other",1))'
one "agy P2-10 — GK 핀 sha256 값이 수" 'import os,json; f=os.environ["R"]+"/'$GK'"; j=json.load(open(f,encoding="utf-8")); k="tools/wad/gb_theta_uma.py"; j["sha256"][k]=5; json.dump(j,open(f,"w",encoding="utf-8"))'
one "agy P2-10 — GK 핀 sha256 값이 null" 'import os,json; f=os.environ["R"]+"/'$GK'"; j=json.load(open(f,encoding="utf-8")); k="tools/wad/gb_theta_uma.py"; j["sha256"][k]=None; json.dump(j,open(f,"w",encoding="utf-8"))'
