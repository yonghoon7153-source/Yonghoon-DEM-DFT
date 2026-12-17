#!/bin/bash
# test_gbrlx111_preserve_block.sh — DEM 03 2 단계 111 (412183) 현장 원본 보존 블록의 가짜 HOME 시험.
#   블록 = kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md 의 첫 ```bash 울타리 (그대로 꺼낸다 · 고쳐 쓰지 않는다)
#   bash tools/wad/test_gbrlx111_preserve_block.sh        → '보존 블록 시험 N/N'
#   --mutate : 블록의 검사를 한 자리씩 끄고 그 사례가 빨개지는지 → '보존 블록 변이 k/K 빨강'
# 가짜: HOME · squeue (QUEUE 파일 내용을 찍음 · SQFAIL 이면 실패) · sacct · 잡 폴더 (맨 위 파일 · pseudo_local · tmp_ 폴더)
# 진짜: bash · find · tar · sha256sum · xargs · du
# ⛔ 이 도구가 못 하는 것: 진짜 ibb 의 Slurm 출력 꼴 · tar 판 · 실제 파일 크기 · 실제 계정을 시험하지 않는다 (가짜 이름 tuser).
set -u
REPO=$(cd "$(dirname "$0")/../.." && pwd); DOC=$REPO/kb/projects/dem_req03_gbrlx111_preserve_block_2026_12_17.md
BLOCK0=$(awk '/^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC")
[ -n "$BLOCK0" ] || { echo "블록을 못 찾았다: $DOC"; exit 2; }
MODE=${1:-test}; case $MODE in test|--mutate) ;; *) echo "쓰는 법: bash $0 [--mutate]"; exit 2;; esac
T=$(mktemp -d); trap 'chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"' EXIT
ok=0; bad=0
chk() { if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "  ✗ $1"; return 1; fi; echo "  ✓ $1"; }

mk() {  # $1 = 사례 이름 — 가짜 HOME 하나
  C=$T/$1; rm -rf "$C"; mkdir -p "$C/home/work/ibb_jobs/gbrlx111_412183/pseudo_local" "$C/home/work/ibb_jobs/gbrlx111_412183/tmp_03_gb_relax" "$C/bin"
  local J=$C/home/work/ibb_jobs/gbrlx111_412183
  printf '&CONTROL\n/\n' > "$J/03_gb_relax.in"; printf '     JOB DONE.\n' > "$J/03_gb_relax.out"; : > "$J/03_gb_relax.err"
  printf 'STEP=03_gb_relax\nRC=0\n' > "$J/03_gb_relax.receipt"; printf 'RC=0\n' > "$J/done.txt"; echo x > "$J/02.EXIT"
  printf 'fake UPF\n' > "$J/pseudo_local/Li.pbe.UPF"; chmod 0444 "$J/pseudo_local/Li.pbe.UPF"; chmod 0500 "$J/pseudo_local"
  dd if=/dev/zero of="$J/tmp_03_gb_relax/wfc1.dat" bs=1024 count=64 2>/dev/null
  printf '#!/bin/bash\n[ -e "%s/SQFAIL" ] && exit 1\ncat "%s/QUEUE" 2>/dev/null; exit 0\n' "$C" "$C" > "$C/bin/squeue"
  printf '#!/bin/bash\necho "412183|gbrlx111|COMPLETED|0:0|1-02:03:04"\n' > "$C/bin/sacct"
  printf '#!/bin/bash\necho tuser\n' > "$C/bin/id"
  chmod +x "$C/bin/"*; : > "$C/QUEUE"
}
run() { ( cd "$C/home" && env -i HOME="$C/home" PATH="$C/bin:/usr/bin:/bin" LC_ALL=C.UTF-8 bash -c "$BLOCK" ) > "$C/out.txt" 2>&1; }
pv() { ls "$C/home/work/preserve"/gbrlx111_412183_*.tar 2>/dev/null | head -1; }

cases() {
  mk p1; run
  chk "p1 양성 — 끝 줄 · 묶음 · 지문 줄" 'grep -q "^== 끝" "$C/out.txt" && [ -n "$(pv)" ] && grep -q "✓ 묶음" "$C/out.txt"'
  chk "p1 묶음 지문 = .tar.sha256 · 파일 목록 지문 대조 · 읽기 전용" 'P=$(pv) && ( cd "$(dirname "$P")" && sha256sum -c --quiet "$(basename "$P").sha256" ) && [ ! -w "$P" ] || [ "$(stat -c %a "$P")" = 444 ]'
  chk "p1 묶음 안 = 맨 위 파일 여섯 + pseudo_local 하나 · tmp_ 없음" 'P=$(pv) && [ "$(tar -tf "$P" | wc -l)" = 7 ] && tar -tf "$P" | grep -qx "pseudo_local/Li.pbe.UPF" && ! tar -tf "$P" | grep -q "tmp_" && tar -tf "$P" | grep -qx "02.EXIT"'
  chk "p1 .files = 파일마다 sha256 (7 줄) · .list 지움 · 폴더 0700" 'P=$(pv) && [ "$(wc -l < "${P%.tar}.files")" = 7 ] && [ ! -e "${P%.tar}.list" ] && [ "$(stat -c %a "$C/home/work/preserve")" = 700 ]'
  chk "p1 잡 폴더 그대로 (tmp_ · 파일 수)" '[ -e "$C/home/work/ibb_jobs/gbrlx111_412183/tmp_03_gb_relax/wfc1.dat" ] && [ "$(find "$C/home/work/ibb_jobs/gbrlx111_412183" -type f | wc -l)" = 8 ]'
  chk "p1 뺀 것 줄에 tmp_03_gb_relax(d) · 화면에 홈 실제 경로 없음" 'grep -q "뺀 것: tmp_03_gb_relax(d)" "$C/out.txt" && ! grep -qF "$C/home" "$C/out.txt"'
  mk n1; printf '412000\n412183\n' > "$C/QUEUE"; run
  chk "n1 음성 — 아직 큐에 있음 → ① 에서 멈춤 · 묶음 없음" 'grep -q "아직 큐에 있다" "$C/out.txt" && grep -q "⛔ 멈췄다" "$C/out.txt" && [ -z "$(pv)" ] && [ ! -e "$C/home/work/preserve" ]'
  mk n2; touch "$C/SQFAIL"; run
  chk "n2 음성 — squeue 조회 실패 → 멈춤 · 묶음 없음" 'grep -q "squeue 조회 실패" "$C/out.txt" && [ -z "$(pv)" ]'
  mk n3; chmod -R u+w "$C/home/work/ibb_jobs"; rm -rf "$C/home/work/ibb_jobs/gbrlx111_412183"; run
  chk "n3 음성 — 잡 폴더 없음 → 멈춤" 'grep -q "잡 폴더가 없다" "$C/out.txt" && [ -z "$(pv)" ]'
  mk n4; mv "$C/home/work/ibb_jobs/gbrlx111_412183" "$C/home/work/real111"; ln -s "$C/home/work/real111" "$C/home/work/ibb_jobs/gbrlx111_412183"; run
  chk "n4 음성 — 잡 폴더가 링크 → 멈춤" 'grep -q "잡 폴더가 없다 (또는 링크다)" "$C/out.txt" && [ -z "$(pv)" ]'
  mk n5; mkdir -p "$C/home/work/preserve"; echo old > "$C/home/work/preserve/gbrlx111_412183_20261218T000000Z.tar"; run
  chk "n5 음성 — 이미 보존함 → 멈춤 · 옛 묶음 그대로 · 새 묶음 없음" 'grep -q "이미 보존했다" "$C/out.txt" && [ "$(cat "$C/home/work/preserve/gbrlx111_412183_20261218T000000Z.tar")" = old ] && [ "$(ls "$C/home/work/preserve" | wc -l)" = 1 ]'
  mk n6; printf '412183_1\n' > "$C/QUEUE"; run
  chk "n6 양성 경계 — 다른 번호 (412183_1) 는 같은 잡이 아님 → 보존함" 'grep -q "^== 끝" "$C/out.txt" && [ -n "$(pv)" ]'
}

if [ "$MODE" = test ]; then
  echo "== 구조"
  chk "첫 줄 set +H · 보존용 · run 아님 · 전송 없음" '[[ "$(head -1 <<< "$BLOCK0")" == "set +H; echo \"ibb — 111"*"보존용"*"전송 없음 · run 아님"* ]]'
  chk "블록에 git · scp · ssh · curl 없음 (전송 0)" '! grep -qE "(^|[^a-z_])(git|scp|ssh|curl|rsync|wget) " <<< "$BLOCK0"'
  chk "bash -n 통과" 'bash -n <(printf "%s\n" "$BLOCK0")'
  chk "문서에 주소 · 계정 꼴 없음" '! grep -nE "/home/|/root/|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}|[A-Za-z0-9._-]+@[A-Za-z0-9.-]+" "$DOC"'
  BLOCK=$BLOCK0; cases
  echo "보존 블록 시험 $ok/$((ok+bad))"; [ "$bad" = 0 ]; exit $?
fi

# --mutate: 검사 한 자리씩 끔 → cases 중 하나라도 빨강이면 '빨강'
MUTS=(   # '옛⟫새' — 옛 글은 블록에 정확히 한 번
  'in *$'"'"'\n'"'"'"$J"$'"'"'\n'"'"'*) echo⟫in *XXXX*) echo'
  '|| { echo "⛔ squeue 조회 실패⟫; true || { echo "⛔ squeue 조회 실패'
  '[ -d "$JD" ] && [ ! -L "$JD" ]⟫[ -d "$JD" ]'
  '[ -z "$E" ] ||⟫true ||'
  '! -name pseudo_local -printf⟫-printf'
  'chmod 0444 "$T.tar"⟫chmod 0644 "$T.tar"'
  'rm -f "$T.list" && ⟫'
  '-mindepth 1 -maxdepth 1 -type f -printf⟫-mindepth 1 -type f -printf'
)
red=0; tot=0
for m in "${MUTS[@]}"; do
  old=${m%%⟫*}; new=${m#*⟫}; tot=$((tot+1))
  c=$(grep -cF -- "$old" <<< "$BLOCK0")
  if [ "$c" != 1 ]; then echo "  ⚠ 변이 $tot 대상 $c 곳 (정확히 하나여야) — $old"; continue; fi
  BLOCK=${BLOCK0/"$old"/"$new"}; ok=0; bad=0; cases > /dev/null 2>&1
  if [ "$bad" -gt 0 ]; then red=$((red+1)); echo "  ✓ 변이 $tot 빨강 — $old"; else echo "  ✗ 변이 $tot 초록 — $old"; fi
done
echo "보존 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]
