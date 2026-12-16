#!/usr/bin/env bash
# =============================================================================
# test_theta_v1_block.sh — DEM 03 θ 카드 V1 단독 블록 셋 (ibb 제출 · ibb 회수 · 클라우드 판정) 가짜 HOME 시험
#
#   bash tools/wad/test_theta_v1_block.sh           # 구조 + 제출 · 회수 · 판정 양성 · 음성 + 끝-끝 (제출 → 실제 실행기 (LJ · CPU) → 감시 → 회수 → 판정)
#   bash tools/wad/test_theta_v1_block.sh --mutate  # 블록의 검사를 한 자리씩 끄고 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="s01 f03" · VERBOSE=1 · SCREENS=<폴더> (끝-끝 감시 화면 두 장을 거기에 남김) · DOC=<다른 md>
#
# 블록 원문은 kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md 의 세 절
# ('## 2. 제출 블록' · '## 4. 회수 블록' · '## 5. 판정 블록') 첫 ```bash 울타리에서 그대로 읽는다 (고치지 않는다).
#
# 가짜: HOME · bare origin (claude/friendly-meitner-lldvar) · squeue · sacct · sbatch · uma python (= 시스템 python3 + ase LJ · CPU) ·
#   nvidia-smi · hostname · UMA 체크포인트 (HF 캐시 꼴 링크) · 판정 흐름 시험 (j*) 의 python3 (v1-judge 종료 코드만 흉내)
# 진짜: bash · coreutils · git · sha256sum · 실행기 run_gb_theta_uma_ibb.sbatch · 드라이버 gb_theta_uma.py (v1-run · v1-judge) ·
#   감시 watch_gb_theta_uma_ibb.sh — 저장소 파일 그대로 가짜 origin 에 넣는다. ⏹ 2026-12-16 은퇴 블록 (V1 은 kgy 블록 · θ 개정 4):
#   코드 여섯 (실행기 · 드라이버 · 모듈 넷) 은 제출 블록이 핀한 판 — 지금 파일이 핀과 다르면 git blob 으로 재생 (아래 PINNED_BLOBS · 얕은 클론이면 exit 2)
# 못 하는 것: 진짜 Slurm (--export 전달 · 큐 · 시간 한도 · 장 배정) · 진짜 UMA · GPU · fairchem 체크포인트 로드 · ibb 인증 · push 자격 증명 ·
#   진짜 체크포인트 경로가 봉인에서 ~ 로 줄어드는지 (LJ 라 안 읽음 · 링크 홈은 s21 · e03 · e03p 가 실제 경로 셸 길만 본다) · 진짜 UMA 봉인의 v1-judge 통과 / 못 넘음 — 가짜 LJ 봉인은 v1-judge 가
#   거부한다 (끝-끝은 그 거부까지 · 종료 0 / 1 길은 가짜 python3 로 블록 흐름만 본다)
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${DOC:-$REPO/kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md}
BR=claude/friendly-meitner-lldvar
INP=db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25
RAW=db/raw/dem_req03_gb_sep_010_398866
CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json
RES=db/properties/dem_req03_gb_separation_010_result_2026_12_08
GK=kb/reviews/codex_GK_evidence_2026_12_15/pins.json
JID=520001
DSTR=db/raw/dem_req03_gb_theta_v1_$JID
PY3=$(command -v python3); GITR=$(command -v git)
MODE=${1:-test}

blk() { awk -v h="$1" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC"; }
SUB0=$(blk '## 2. 제출 블록'); FET0=$(blk '## 4. 회수 블록'); JUD0=$(blk '## 5. 판정 블록')
for v in SUB0 FET0 JUD0; do [ -n "${!v}" ] || { echo "⛔ 블록을 못 찾았다 ($v): $DOC"; exit 2; }; done
SUB=$SUB0; FET=$FET0; JUD=$JUD0

T=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/thv1.XXXXXX")" && pwd -P)
trap '[ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
G() { "$GITR" -c user.name=t -c user.email=t@t "$@"; }

# ── 은퇴 블록 재생 (2026-12-16 · θ 개정 4 — V1 은 kgy 블록 kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md 가 맡는다):
#   이 블록 셋은 더 안 고친다. 코드 여섯은 '제출 블록이 핀한 판' 으로 가짜 origin 에 넣는다 — 지금 파일 sha256 = 핀이면 그 파일 ·
#   다르면 (결박 고침 등으로 바뀜) 아래 git blob (12-16 에 핀 sha256 과 대조한 개체) · blob 이 없으면 (얕은 클론) 멈춘다 (exit 2 · fetch --deepen).
#   그래서 이 시험은 '은퇴 블록이 자기가 핀한 코드로 도는가' 를 본다 — 지금 코드가 바뀌어도 빨개지지 않고, 블록 · 핀이 바뀌면 빨개진다.
#   감시 스크립트는 핀 밖이라 지금 판 (ibb 화면은 그대로 — --kgy 를 넓혀도 같은지 이 시험이 본다).
PINNED="run_gb_theta_uma_ibb.sbatch gb_theta_uma.py relax_uma_d3.py gb_csl_bicrystal.py gb_rigid_separation.py se_sym_slab.py"
PINNED_BLOBS="run_gb_theta_uma_ibb.sbatch:4564cbe259f33d4ece0a0da59c0148038e9a3be0 gb_theta_uma.py:6f90a9589e15c2b3e68806432f417fd2c6e814bb
relax_uma_d3.py:1ef5bf338f392d33de6232280df6a9b63c61fdc3 gb_csl_bicrystal.py:e1299f403688f3f3020e8aaa759706ef05f8d91c
gb_rigid_separation.py:c4353e889a250ab238e9658202f42e66913d858f se_sym_slab.py:31576c70aa6c35673252d79f748a0ee934a10dc3"
REPLAYED=""
pin_of() { grep -oE "[0-9a-f]{64}  tools/wad/${1//./\\.}\"" <<< "$SUB0" | head -1 | cut -c1-64; }   # 블록 ③ 의 "<sha>  tools/wad/<파일>" 한 칸
pinned_copy() {  # pinned_copy <파일> <목적> — 핀 판을 쓴다 (지금 파일 = 핀이면 그것 · 아니면 blob) · blob 에서 온 파일은 REPLAYED 에
  local f=$1 dst=$2 pin b
  pin=$(pin_of "$f"); [[ $pin =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ 제출 블록에 tools/wad/$f 핀이 없다"; return 1; }
  if [ "$(sha256sum < "$REPO/tools/wad/$f" | cut -c1-64)" = "$pin" ]; then cp "$REPO/tools/wad/$f" "$dst"; return; fi
  b=$(tr ' ' '\n' <<< "$PINNED_BLOBS" | sed -n "s/^$f://p")
  "$GITR" -C "$REPO" cat-file -e "${b:-x}" 2>/dev/null ||
    { echo "⛔ tools/wad/$f 가 핀과 다르고 핀 판 blob (${b:-표에 없음}) 을 못 찾는다 — git -C <저장소> fetch --deepen=500 (또는 --unshallow) 뒤 다시"; return 2; }
  "$GITR" -C "$REPO" cat-file blob "$b" > "$dst" && [ "$(sha256sum < "$dst" | cut -c1-64)" = "$pin" ] ||
    { echo "⛔ tools/wad/$f blob ${b:0:12} 의 sha256 ≠ 블록 핀"; return 1; }
  REPLAYED="$REPLAYED $f"
}

# ── 가짜 origin: 블록 · 실행기 · 드라이버 · 감시 · v1-judge 가 읽는 저장소 파일만 (코드 여섯은 핀 판 · 나머지는 그대로 복사)
mkorigin() {
  local S=$T/src f
  rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/$INP" "$S/$RAW" "$S/db/properties" "$S/kb"
  cp "$REPO/.gitignore" "$S/" && cp "$REPO/$INP"/* "$S/$INP/" || return 1
  cp "$REPO/$RAW"/[0-9][0-9]_*.in "$REPO/$RAW/manifest.json" "$REPO/$RAW/SHA256SUMS" "$S/$RAW/" || return 1
  cp "$REPO/$CARD" "$REPO/$RES.json" "$REPO/${RES}_points.csv" "$S/db/properties/" || return 1
  for f in $PINNED; do pinned_copy "$f" "$S/tools/wad/$f" || return 1; done
  cp "$REPO/tools/wad/watch_gb_theta_uma_ibb.sh" "$S/tools/wad/" || return 1
  printf '# open_items (가짜 · 시험)\n' > "$S/kb/open_items.md"
  "$GITR" -C "$S" init -q -b "$BR" && "$GITR" -C "$S" add -A && G -C "$S" commit -q -m "fake base" && "$GITR" clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED $n"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

origin_sha() { "$GITR" --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR" 2>/dev/null; }
# mk_case <이름> [wt] — 가짜 HOME 은 늘 같은 경로 ($T/case/home · 템플릿 잡 폴더 안 경로와 같게) · 돌고 있는 잡의 worktree (wt_gbsep · 커밋 안 된 표지) 를 둔다
mk_case() {
  CASE=$1; CUR=$T/case; rm -rf "$CUR"; local H=$CUR/home M C
  mkdir -p "$CUR/bin" "$CUR/mock" "$H/work" "$H/apps/miniforge3/envs/uma/bin"
  cp -r "$T/origin.git" "$CUR/origin.git"
  M=$H/work/Yonghoon-DEM-DFT
  "$GITR" clone -q "$CUR/origin.git" "$M" 2>/dev/null || return 1
  "$GITR" -C "$M" worktree add -q --detach "$H/work/wt_gbsep" HEAD && echo "402147 running" > "$H/work/wt_gbsep/RUNNING_MARK"
  [ "${2:-}" = wt ] && "$GITR" -C "$M" worktree add -q --detach "$H/work/wt_gbth" HEAD
  cat > "$H/apps/miniforge3/envs/uma/bin/python" <<EOF
#!/bin/bash
# 가짜 uma python — 가져오기 검사 (-c) 는 통과 · 본 실행은 시스템 python3 + LJ · CPU (봉인 calc = lj)
if [ "\$1" = -c ]; then exit 0; fi
exec "$PY3" -I "\$@" --calc lj --device cpu
EOF
  chmod +x "$H/apps/miniforge3/envs/uma/bin/python"
  C=$H/.cache/fairchem/models--facebook--UMA
  mkdir -p "$C/blobs" "$C/snapshots/r0/checkpoints"; printf 'fake uma weights\n' > "$C/blobs/b0"
  ln -s ../../../blobs/b0 "$C/snapshots/r0/checkpoints/uma-s-1p1.pt"
  printf '402147 gbrlx010 RUNNING\n' > "$CUR/mock/queue"; : > "$CUR/mock/sbatch_calls"; : > "$CUR/mock/judge_calls"
  cat > "$CUR/bin/squeue" <<EOF
#!/bin/bash
[ -n "\${MOCK_SQ_RC:-}" ] && { echo "squeue: error: fake rc \$MOCK_SQ_RC" >&2; exit "\$MOCK_SQ_RC"; }
fmt=""; job=""
while [ \$# -gt 0 ]; do case \$1 in -o) fmt=\$2; shift;; -j) job=\$2; shift;; esac; shift; done
while read -r id name st; do
  [ -n "\$id" ] || continue
  [ -n "\$job" ] && [ "\$id" != "\$job" ] && continue
  case \$fmt in
    "%i") echo "\$id";; "%j") echo "\$name";; "%i %j") echo "\$id \$name";;
    *) echo "\$name \${st:-RUNNING} · 경과 0:42 / 한도 2:00:00 · gpu02";;
  esac
done < "$CUR/mock/queue"
EOF
  printf '#!/bin/bash\necho "COMPLETED 00:00:09 0:0"\n' > "$CUR/bin/sacct"
  cat > "$CUR/bin/sbatch" <<EOF
#!/bin/bash
[ "\${MOCK_SB_FAIL:-0}" = 1 ] && { echo "sbatch: error: fake failure" >&2; exit 1; }
printf '%s\n' "\$*" >> "$CUR/mock/sbatch_calls"
[ "\${MOCK_SB_EMPTY:-0}" = 1 ] && exit 0
echo "\${MOCK_SB_OUT:-$JID}"
EOF
  chmod +x "$CUR/bin/"*
  MAIN_HEAD0=$("$GITR" -C "$M" rev-parse HEAD); GBSEP_HEAD0=$("$GITR" -C "$H/work/wt_gbsep" rev-parse HEAD)
  BASE=$(origin_sha)
}
# push_origin <메시지> <함수> — origin 을 클론해 <함수> <클론> 을 부르고 커밋 · push (판이 앞으로 간다)
push_origin() {
  local R=$T/pusher; rm -rf "$R"
  "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$R" && "$2" "$R" && "$GITR" -C "$R" add -A && G -C "$R" commit -q -m "$1" && "$GITR" -C "$R" push -q origin "$BR"
}
resum() { ( cd "$1" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS ); }
o_adv() { echo adv >> "$1/kb/open_items.md"; }
o_inp_sums() { echo '! changed' >> "$1/$INP/01_d00p00.in" && resum "$1/$INP"; }
o_inp_only() { echo '! changed' >> "$1/$INP/01_d00p00.in"; }
o_runner() { echo '# tampered' >> "$1/tools/wad/run_gb_theta_uma_ibb.sbatch"; }
o_slab() { echo '# tampered' >> "$1/tools/wad/se_sym_slab.py"; }
o_dst() { mkdir -p "$1/$DSTR" && echo pre > "$1/$DSTR/x"; }

LAST_RC=0
run_block() {  # run_block <블록 글> [KEY=VAL…] — 가짜 HOME 에서 (cd ~)
  local b=$1; shift
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=ibbtestuser PATH="$CUR/bin:$(dirname "$PY3"):/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_cloud() {  # run_cloud <블록 글> [KEY=VAL…] — 클라우드 클론 뿌리에서
  local b=$1; shift
  mkdir -p "$CUR/cloudhome"
  ( cd "$CUR/cloud" && env -i HOME="$CUR/cloudhome" USER=cloud PATH="$CUR/bin:$(dirname "$PY3"):/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_runner() {  # run_runner <JOBID> <실행기> KEY=VAL… — 실제 실행기를 Slurm 대신 env -i 로 (가짜 nvidia-smi · hostname · uma python)
  local id=$1 rn=$2; shift 2
  mkdir -p "$CUR/qbin"
  printf '#!/bin/bash\necho "0, 1234"\n' > "$CUR/qbin/nvidia-smi"
  printf '#!/bin/bash\necho gpu02\n' > "$CUR/qbin/hostname"
  chmod +x "$CUR/qbin/"*
  ( cd "$CUR/home" && env -i PATH="$CUR/qbin:/usr/bin:/bin" SLURM_JOB_NAME=gbthv1 SLURM_JOB_ID="$id" SLURM_CPUS_PER_TASK=4 "$@" \
      bash "$rn" ) > "$CUR/qrun_$id.log" 2>&1
}
run_watch() {  # run_watch <감시 명령 (watch 따옴표 안)> <출력> [KEY=VAL…] — watch 가 하듯 sh -c 로
  local c=$1 o=$2; shift 2
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=ibbtestuser PATH="$CUR/bin:$(dirname "$PY3"):/usr/local/bin:/usr/bin:/bin" LANG=C.UTF-8 "$@" sh -c "$c" ) > "$o" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
nsb() { wc -l < "$CUR/mock/sbatch_calls" | tr -d ' '; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
wline() { printf "watch -n 30 'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh %s'" "$1"; }
exp_args() { local W=$CUR/home/work/wt_gbth; echo "--parsable -J gbthv1 -p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 --gres=gpu:rtx3090:1 -t 02:00:00 --export=MODE=v1-run,SRC=$W/$INP,REPO=$W,PY=$CUR/home/apps/miniforge3/envs/uma/bin/python,HOME=$CUR/home $W/tools/wad/run_gb_theta_uma_ibb.sbatch"; }
expect_one() { [ "$(nsb)" = 1 ] && [ "$(cat "$CUR/mock/sbatch_calls")" = "$(exp_args)" ]; }
wt_at() { [ "$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD 2>/dev/null)" = "$1" ]; }
gbsep_intact() {
  local H=$CUR/home
  [ -f "$H/work/wt_gbsep/RUNNING_MARK" ] && [ "$("$GITR" -C "$H/work/wt_gbsep" rev-parse HEAD)" = "$GBSEP_HEAD0" ] &&
  [ "$("$GITR" -C "$H/work/Yonghoon-DEM-DFT" rev-parse HEAD)" = "$MAIN_HEAD0" ] &&
  [ "$("$GITR" -C "$H/work/Yonghoon-DEM-DFT" symbolic-ref -q HEAD)" = "refs/heads/$BR" ]
}
sub_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && ! has "✅ 냈다" && last_stage "$1"; }
fet_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "$1" && [ "$(origin_sha)" = "$BASE" ] && gbsep_intact; }
jud_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "$1" && [ -z "$(ls -d "$CUR/cloud"/db/raw/*_judge_* 2>/dev/null)" ]; }

# ── 템플릿 잡 폴더: 실제 실행기 (MODE=v1-run · LJ) 로 한 번 만들고 회수 · 판정 사례가 복사해 쓴다
mk_template() {
  mk_case tmpl wt || return 1
  local W=$CUR/home/work/wt_gbth J=$CUR/home/work/ibb_jobs/gbthv1_$JID
  run_runner "$JID" "$W/tools/wad/run_gb_theta_uma_ibb.sbatch" MODE=v1-run SRC="$W/$INP" REPO="$W" PY="$CUR/home/apps/miniforge3/envs/uma/bin/python" HOME="$CUR/home" \
    || { tail -20 "$CUR/qrun_$JID.log"; tail -20 "$J/run.log" 2>/dev/null; return 1; }
  [ -s "$J/out/v1_uma_energies.json" ] && [ -s "$J/gpumem.csv" ] && [ -s "$J/out/progress.json" ] || return 1
  rm -rf "$T/tmpl_job"; cp -a "$J" "$T/tmpl_job"
  TSHA=$(sha256sum < "$T/tmpl_job/out/v1_uma_energies.json" | cut -c1-64)
}
mk_template || { echo "⛔ 템플릿 잡 (실제 실행기 · LJ) 생성 실패"; exit 2; }
put_job() { mkdir -p "$CUR/home/work/ibb_jobs" && cp -a "$T/tmpl_job" "$CUR/home/work/ibb_jobs/gbthv1_${1:-$JID}"; }
JDIR() { echo "$CUR/home/work/ibb_jobs/gbthv1_${1:-$JID}"; }
reseal() {  # reseal <sed 식> — 봉인을 고치고 옆 .sha256 · progress.txt 를 맞춘다 (봉인 안 검사만 남게)
  local jd; jd=$(JDIR); sed -i "$1" "$jd/out/v1_uma_energies.json"
  local h; h=$(sha256sum < "$jd/out/v1_uma_energies.json" | cut -c1-64)
  printf '%s  v1_uma_energies.json\n' "$h" > "$jd/out/v1_uma_energies.json.sha256"
  sed -i "s/^sealed_sha256=.*/sealed_sha256=$h/" "$jd/out/progress.txt"
}
relink_home() { mv "$CUR/home" "$CUR/realhome" && ln -s realhome "$CUR/home"; }   # 홈이 링크인 기계 (실제 경로 ≠ $HOME 글자)
verify_pushed() {  # verify_pushed [새 커밋 수] — 회수 커밋: 목적 폴더 파일 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0
  local V=$CUR/verify n=${1:-1} D jd; rm -rf "$V"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  D=$V/$DSTR; jd=$(JDIR)
  [ "$("$GITR" -C "$V" rev-list --count "$BASE..HEAD")" = "$n" ] &&
  ( cd "$D" && sha256sum -c --quiet RAW_SHA256SUMS ) &&
  cmp -s "$D/v1_uma_energies.json" "$jd/out/v1_uma_energies.json" && cmp -s "$D/v1_uma_energies.json.sha256" "$jd/out/v1_uma_energies.json.sha256" &&
  [ "$(ls "$D" | LC_ALL=C sort | tr '\n' ' ')" = "${2:-RAW_SHA256SUMS chain.log done.txt gpumem.csv node.txt preflight.log progress.json progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 }" ] &&
  ! grep -rqF "$T" "$D" && ! grep -rqwF ibbtestuser "$D" &&
  grep -qF "~/work/ibb_jobs/gbthv1_$JID/out/v1_uma_energies.json" "$D/run.log"
}
mk_race_git() {  # 회수 블록의 commit 뒤 · push 전에 origin 이 앞서게 (메인 세션이 그새 push 한 꼴)
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
"$GITR" "\$@"; rc=\$?
if [ \$rc = 0 ] && [ -e "$CUR/race" ] && printf '%s\n' "\$@" | grep -qx commit; then
  rm -f "$CUR/race"
  ( R=$CUR/racer; rm -rf "\$R"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "\$R" && echo race >> "\$R/kb/open_items.md" \\
    && "$GITR" -C "\$R" -c user.name=r -c user.email=r@r commit -qam race && "$GITR" -C "\$R" push -q origin "$BR" ) >/dev/null 2>&1
fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/race"
}
mk_judge_stub() {  # 판정 흐름 시험용 가짜 python3 — 인자를 적고 MOCK_JR 로 끝 (0 · 1 이면 --json 에 표 · MOCK_EMPTY=1 이면 빈 표)
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
printf '%s\n' "\$*" >> "$CUR/mock/judge_calls"
out=""; prev=""; for a in "\$@"; do [ "\$prev" = --json ] && out=\$a; prev=\$a; done
case \${MOCK_JR:-0} in
  0|1) if [ "\${MOCK_EMPTY:-0}" = 1 ]; then : > "\$out"; else echo '{"V1_pass": true}' > "\$out"; fi
       echo "V1 ① 통과 · ② 통과 → V1 통과 · 게이트 표 → \$out";;
  *) echo "판정 못 함: 가짜";;
esac
exit \${MOCK_JR:-0}
EOF
  chmod +x "$CUR/bin/python3"
}
rec_sha() {  # rec_sha <클론> <sha> <both | oi_wt | card_wt> — open_items 줄 + 카드 JSON 열쇠 (메인 세션 몫을 흉내) · 커밋 꼴
  local C=$1 s=$2 m=$3
  printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$s" >> "$C/kb/open_items.md"
  "$PY3" -I - "$C/$CARD" "$s" <<'PY' || return 1
import json, sys
p, s = sys.argv[1], sys.argv[2]
d = json.load(open(p, encoding="utf-8"))
d["시험_V1_봉인_sha256"] = s
with open(p, "w", encoding="utf-8") as fh:
    json.dump(d, fh, ensure_ascii=False, indent=1)
PY
  case $m in
    both) "$GITR" -C "$C" add -A && G -C "$C" commit -q -m record;;
    oi_wt) "$GITR" -C "$C" add "$CARD" && G -C "$C" commit -q -m "card only";;
    card_wt) "$GITR" -C "$C" add kb/open_items.md && G -C "$C" commit -q -m "open_items only";;
  esac
}
mk_cloud() {  # mk_cloud <both | none | oi_wt | card_wt | wrong> — 회수 꼴 커밋 (템플릿 봉인 · done.txt · RAW_SHA256SUMS) + sha256 기록
  local C=$CUR/cloud
  rm -rf "$C"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$C" || return 1
  mkdir -p "$C/$DSTR"
  cp "$T/tmpl_job/out/v1_uma_energies.json" "$T/tmpl_job/out/v1_uma_energies.json.sha256" "$T/tmpl_job/done.txt" "$C/$DSTR/"
  ( cd "$C/$DSTR" && sha256sum done.txt v1_uma_energies.json v1_uma_energies.json.sha256 > RAW_SHA256SUMS )
  "$GITR" -C "$C" add -A && G -C "$C" commit -q -m collect
  JSHA=$TSHA
  case $1 in none) ;; wrong) JSHA=$(printf other | sha256sum | cut -c1-64); rec_sha "$C" "$JSHA" both;; *) rec_sha "$C" "$JSHA" "$1";; esac
}
JDATE=$(TZ=Asia/Seoul date +%Y_%m_%d)
OJ=${DSTR}_judge_$JDATE

# ───────────────────────────── 제출 블록 (§2)
s01() { mk_case s01; push_origin adv o_adv; run_block "$SUB"
  chk "s01 양성 (wt_gbth 새로 · 402147 큐에 있음 · origin 이 메인 클론보다 앞섬) — 냈다 · rc 0" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbthv1 $JID)" && ! has "⛔"'
  chk "s01 sbatch 1 건 · 인자 그대로 (-p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 · 1 장 · 2 시간 · --export=MODE,SRC,REPO,PY,HOME)" expect_one
  chk "s01 감시 줄 (JOBID 채움) · wt_gbth = origin 끝 · ~/work/ibb_jobs 생김" eval 'has "$(wline $JID)" && wt_at "$(origin_sha)" && [ -d "$CUR/home/work/ibb_jobs" ]'
  chk "s01 wt_gbsep (표지 · HEAD) · 메인 체크아웃 그대로" gbsep_intact; }
s02() { mk_case s02 wt; push_origin adv o_adv; run_block "$SUB"
  chk "s02 양성 (있는 깨끗한 wt_gbth · origin 이 앞섬) — 냈다 · 그 worktree 안에서 받아 origin 끝으로" eval '[ "$LAST_RC" = 0 ] && expect_one && wt_at "$(origin_sha)" && gbsep_intact'; }
s03() { mk_case s03 wt; echo dirty >> "$CUR/home/work/wt_gbth/kb/open_items.md"; run_block "$SUB"
  chk "s03 음성 (wt_gbth 더러움) — ② 멈춤 · sbatch 0 · 변경 그대로" eval 'sub_stop "②" && [ "$(nsb)" = 0 ] && grep -q dirty "$CUR/home/work/wt_gbth/kb/open_items.md" && gbsep_intact'; }
s04() { mk_case s04; "$GITR" --git-dir="$CUR/origin.git" branch -q -m "$BR" other-br; run_block "$SUB"
  chk "s04 음성 (origin 에 판 없음) — ② 멈춤 · sbatch 0 · wt_gbth 안 만듦" eval 'sub_stop "②" && [ "$(nsb)" = 0 ] && [ ! -e "$CUR/home/work/wt_gbth" ]'; }
s05() { mk_case s05; push_origin inp_sums o_inp_sums; run_block "$SUB"
  chk "s05 음성 (origin 입력 + SHA256SUMS 같이 바뀜) — ③ 멈춤 · sbatch 0" eval 'sub_stop "③" && [ "$(nsb)" = 0 ]'; }
s06() { mk_case s06; push_origin inp_only o_inp_only; run_block "$SUB"
  chk "s06 음성 (origin .in 만 바뀜 · 핀 둘은 그대로) — ③ 멈춤 · sbatch 0" eval 'sub_stop "③" && [ "$(nsb)" = 0 ]'; }
s07() { mk_case s07; push_origin runner o_runner; run_block "$SUB"
  chk "s07 음성 (실행기 sbatch 바뀜) — ③ 멈춤 · sbatch 0" eval 'sub_stop "③" && [ "$(nsb)" = 0 ]'; }
s08() { mk_case s08; push_origin slab o_slab; run_block "$SUB"
  chk "s08 음성 (드라이버가 읽는 se_sym_slab.py 바뀜 · GK 목록 밖 모듈) — ③ 멈춤 · sbatch 0" eval 'sub_stop "③" && [ "$(nsb)" = 0 ]'; }
s09() { mk_case s09; rm "$CUR/home/apps/miniforge3/envs/uma/bin/python"; run_block "$SUB"
  chk "s09 음성 (uma python 없음) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "uma python 이 없다"'; }
s10() { mk_case s10; rm -rf "$CUR/home/.cache/fairchem"; run_block "$SUB"
  chk "s10 음성 (UMA 체크포인트 없음) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "체크포인트 uma-s-1p1.pt 가"'; }
s11() { mk_case s11; printf 'w\n' > "$CUR/outside_blob"
  ln -sfn "$CUR/outside_blob" "$CUR/home/.cache/fairchem/models--facebook--UMA/snapshots/r0/checkpoints/uma-s-1p1.pt"; run_block "$SUB"
  chk "s11 음성 (체크포인트 실제 경로가 홈 밖) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "홈 밖"'; }
s12() { mk_case s12; mkdir -p "$CUR/elsewhere/ibb_jobs" && ln -s "$CUR/elsewhere/ibb_jobs" "$CUR/home/work/ibb_jobs"; run_block "$SUB"
  chk "s12 음성 (~/work/ibb_jobs 가 링크 · 실제 경로 ≠ \$HOME/work/ibb_jobs) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "링크"'; }
s13() { mk_case s13 wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv
  printf '519999 gbthv1 PENDING\n' >> "$CUR/mock/queue"; run_block "$SUB"
  chk "s13 음성 (gbthv1 이 큐에 있음) — ① 멈춤 · sbatch 0 · wt_gbth 안 옮김 (판 받기 전에 멈춤)" eval 'sub_stop "①" && [ "$(nsb)" = 0 ] && wt_at "$h0"'; }
s13b() { mk_case s13b; printf '519998 gbth111 RUNNING\n' >> "$CUR/mock/queue"; run_block "$SUB"
  chk "s13b 음성 (다른 θ 잡 gbth111 이 큐에 있음) — ① 멈춤 · sbatch 0" eval 'sub_stop "①" && [ "$(nsb)" = 0 ]'; }
s14() { mk_case s14; run_block "$SUB" MOCK_SQ_RC=2
  chk "s14 음성 (squeue 실패) — ① 멈춤 · sbatch 0" eval 'sub_stop "①" && [ "$(nsb)" = 0 ] && has "squeue 조회 실패"'; }
s15() { mk_case s15; mkdir -p "$CUR/home/work/ibb_jobs/gbthv1_519000/out" && echo '{}' > "$CUR/home/work/ibb_jobs/gbthv1_519000/out/v1_uma_energies.json"; run_block "$SUB"
  chk "s15 음성 (봉인된 gbthv1 폴더가 이미 있음) — ① 멈춤 · sbatch 0" eval 'sub_stop "①" && [ "$(nsb)" = 0 ]'; }
s16() { mk_case s16; run_block "$SUB" MOCK_SB_FAIL=1
  chk "s16 음성 (sbatch 실패) — ⑤ 멈춤 · '제출 안 함'" eval 'sub_stop "⑤" && [ "$(nsb)" = 0 ] && has "제출 안 함"'; }
s17() { mk_case s17; run_block "$SUB" MOCK_SB_EMPTY=1
  chk "s17 음성 (sbatch 빈 응답) — ⑤ 멈춤 · 접수 여부 미확인" eval 'sub_stop "⑤" && has "접수 여부 미확인" && ! has "제출 안 함"'; }
s18() { mk_case s18; run_block "$SUB" MOCK_SB_OUT=malformed
  chk "s18 음성 (sbatch 응답 비정상) — ⑤ 멈춤 · 접수 여부 미확인 (제출 안 함 단정 금지)" eval 'sub_stop "⑤" && has "sbatch 응답 비정상" && has "접수 여부 미확인" && ! has "제출 안 함"'; }
s19() { mk_case s19; run_block "$SUB" "MOCK_SB_OUT=$JID;cluster"
  chk "s19 양성 (--parsable 클러스터 이름 붙음) — JOBID 만 · 감시 줄 JOBID" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbthv1 $JID)" && has "$(wline $JID)" && ! has "$JID;cluster"'; }
s20() { mk_case s20; rm "$CUR/home/.cache/fairchem/models--facebook--UMA/blobs/b0"; run_block "$SUB"
  chk "s20 음성 (체크포인트 링크 깨짐) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "깨졌거나"'; }

e02() { mk_case e02; run_block "$SUB"   # 블록이 넘기는 목록에서 HOME 만 뺀 꼴 = ALL 없이 HOME 을 안 넘기는 Slurm (12-15 더함)
  local call csv rn kvs k keep=() qrc
  call=$(head -1 "$CUR/mock/sbatch_calls"); csv=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' <<< "$call"); rn=${call##* }
  IFS=, read -ra kvs <<< "$csv"; for k in "${kvs[@]}"; do case "$k" in HOME=*) ;; *) keep+=("$k");; esac; done
  run_runner "$JID" "$rn" "${keep[@]}"; qrc=$?
  chk "e02 음성 (HOME 없이 넘긴 꼴) — 실행기가 set -u 에서 바로 멈춤 · 잡 폴더 없음 (그래서 블록이 HOME 을 넘긴다)" eval '[ "$qrc" -ne 0 ] && grep -q "HOME: unbound variable" "$CUR/qrun_$JID.log" && [ -z "$(ls -d "$CUR"/home/work/ibb_jobs/gbthv1_* 2>/dev/null)" ]'; }

# ───────────────────────────── 홈이 링크인 기계 (ibb 12-15 실측: 실제 경로 ≠ $HOME 글자 · 블록 ④ 멈춤) — 같은 블록을 실제 경로 HOME 셸에서 낸다
s21() { mk_case s21 wt; relink_home; run_block "$SUB"
  chk "s21 음성 (홈이 링크 · 원래 셸 = 논리 HOME — ibb 12-15 그대로) — ④ 멈춤 · sbatch 0" eval 'sub_stop "④" && [ "$(nsb)" = 0 ] && has "깨졌거나 실제 경로가 홈 밖"'; }
phys_run() {  # phys_run <이름> — 링크 홈 · 블록 (안 고침) 을 HOME=실제 경로로 → 넘긴 --export 그대로 실제 실행기 · 봉인
  mk_case "$1" wt; relink_home; run_block "$SUB" HOME="$CUR/realhome"
  chk "$1 ① 제출 블록 (그대로) 을 실제 경로 HOME 셸에서 — 냈다 · --export 의 SRC · REPO · PY · HOME 이 실제 경로" eval '[ "$LAST_RC" = 0 ] && has "✅ 냈다 (gbthv1 $JID)" && [ "$(nsb)" = 1 ] &&
    grep -qF ",HOME=$CUR/realhome $CUR/realhome/work/wt_gbth/tools/wad/run_gb_theta_uma_ibb.sbatch" "$CUR/mock/sbatch_calls" && grep -qF "SRC=$CUR/realhome/work/wt_gbth/$INP," "$CUR/mock/sbatch_calls" &&
    grep -qF ",PY=$CUR/realhome/apps/miniforge3/envs/uma/bin/python," "$CUR/mock/sbatch_calls"'
  local call csv rn kvs qrc J
  call=$(head -1 "$CUR/mock/sbatch_calls"); csv=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' <<< "$call"); rn=${call##* }
  IFS=, read -ra kvs <<< "$csv"
  run_runner "$JID" "$rn" "${kvs[@]}"; qrc=$?; J=$(JDIR)
  chk "$1 ② 실행기 (넘긴 --export 그대로) — RC 0 · 봉인 · 봉인 안 경로는 ~ 만 (계산 폴더 ~/work/… · 실제 · 논리 홈 글자 0 · LJ 라 체크포인트 경로는 안 적힘)" eval '[ "$qrc" = 0 ] && grep -q "^RC=0 " "$J/done.txt" && [ -s "$J/out/v1_uma_energies.json" ] &&
    ! grep -qF "$T" "$J/out/v1_uma_energies.json" && grep -qF "\"~/work/ibb_jobs/gbthv1_$JID/" "$J/out/v1_uma_energies.json"'
  printf '402147 gbrlx010 RUNNING\n' > "$CUR/mock/queue"
  run_watch "bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh $JID" "$CUR/watch_l.txt"
  run_watch "bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh $JID" "$CUR/watch_p.txt" HOME="$CUR/realhome"
  chk "$1 ③ 감시 (원래 셸 · 실제 경로 셸 둘 다) — 폴더 ~ · 판정 ✓ · 홈 글자 0" eval 'for w in "$CUR/watch_l.txt" "$CUR/watch_p.txt"; do
    grep -qx "폴더   ~/work/ibb_jobs/gbthv1_$JID" "$w" && grep -q "^판정   V1 봉인 ✓ · 단일점 15/15" "$w" && ! grep -qF "$T" "$w" || exit 1; done'
}
e03() { phys_run e03; run_block "$FET"
  chk "e03 ④ 회수 블록 (원래 셸 · 논리 HOME) — push · 파일 11 · 봉인 바이트 그대로 · 실제 경로도 ~ · 누출 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed && ! grep -rqF realhome "$CUR/verify/$DSTR" && ! has "$CUR/home" && ! has "$CUR/realhome"'; }
e03p() { phys_run e03p; run_block "$FET" HOME="$CUR/realhome"
  chk "e03p ④ 회수 블록 (실제 경로 셸에 남아서) — push · 파일 11 · 누출 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed && ! grep -rqF realhome "$CUR/verify/$DSTR" && ! has "$CUR/home" && ! has "$CUR/realhome"'; }

# ───────────────────────────── 끝-끝: 제출 → 실제 실행기 (LJ) → 감시 (끝 · 도는 중) → 회수 → 판정 (진짜 v1-judge)
e01() { mk_case e01; run_block "$SUB"
  chk "e01 ① 제출 블록 — 냈다" eval '[ "$LAST_RC" = 0 ] && expect_one'
  local call csv rn kvs qrc wl wc J S MID
  call=$(head -1 "$CUR/mock/sbatch_calls"); csv=$(sed -nE 's/.*--export=([^ ]+).*/\1/p' <<< "$call"); rn=${call##* }
  IFS=, read -ra kvs <<< "$csv"
  run_runner "$JID" "$rn" "${kvs[@]}"; qrc=$?; J=$(JDIR)
  chk "e01 ② 실행기 (블록이 넘긴 --export 그대로 · LJ · CPU) — RC 0 · 봉인 + 옆 .sha256" eval '[ "$qrc" = 0 ] && grep -q "^RC=0 " "$J/done.txt" && [ -s "$J/out/v1_uma_energies.json" ] && [ ! -e "$J/STOPPED.txt" ]'
  S=$(cut -c1-64 "$J/out/v1_uma_energies.json.sha256")
  wl=$(grep -a "✅ 냈다" "$CUR/out.txt" | sed -E 's/^.*감시: //'); wc=$(sed -E "s/^watch -n 30 '(.*)'\$/\1/" <<< "$wl")
  MID=$CUR/home/work/ibb_mid/gbthv1_$JID; mkdir -p "${MID%/*}"; cp -a "$J" "$MID"; rm -f "$MID/done.txt"
  printf '%s gbthv1 RUNNING\n' "$JID" > "$CUR/mock/queue"
  run_watch "$wc" "$CUR/watch_mid.txt" RUN="$MID"
  chk "e01 ③ 감시 (도는 중 꼴) — Slurm RUNNING · 진행 줄 · GPU 지금 · 판정 줄 없음 · 경로 ~ · 값 없음" eval '
    grep -q "^Slurm  gbthv1 RUNNING · 경과" "$CUR/watch_mid.txt" && grep -q "^진행   V1 단일점 · 15/15 · 지금 V1 단일점 · 단일점 15 (이 잡 " "$CUR/watch_mid.txt" &&
    grep -q "^GPU    지금 " "$CUR/watch_mid.txt" && ! grep -q "^판정" "$CUR/watch_mid.txt" && ! grep -qF "$T" "$CUR/watch_mid.txt" && ! grep -qE "[0-9]\.[0-9]{3,}" "$CUR/watch_mid.txt"'
  rm -rf "$CUR/home/work/ibb_mid"; printf '402147 gbrlx010 RUNNING\n' > "$CUR/mock/queue"
  run_watch "$wc" "$CUR/watch_end.txt"
  chk "e01 ③ 감시 (끝 · 제출 블록이 찍은 watch 줄 그대로) — 머리 · 큐에 없음 · 폴더 ~ · 단계 · 개수 · GPU · 끝 · 판정 ✓ · 경로 · 값 없음" eval '
    w=$CUR/watch_end.txt; grep -q "^══ θ UMA V1 단일점 · 잡 $JID · " "$w" && grep -q "^Slurm  큐에 없음 · sacct: COMPLETED" "$w" &&
    grep -qx "폴더   ~/work/ibb_jobs/gbthv1_$JID" "$w" && grep -q "^단계   V1 단일점\[끝\] 봉인\[끝\]" "$w" && grep -q "^개수   탐침 2/2 = 주 점 기하" "$w" &&
    grep -q "^GPU    최대 " "$w" && grep -q "^끝     RC=0 WALL_S=" "$w" &&
    grep -qF "판정   V1 봉인 ✓ · 단일점 15/15 · sha256 ${S:0:16}… · 게이트 (V1 ① · ②) 는 v1-judge 로" "$w" &&
    ! grep -qF "$T" "$w" && ! grep -qE "[0-9]\.[0-9]{3,}" "$w"'
  [ -n "${SCREENS:-}" ] && mkdir -p "$SCREENS" && cp "$CUR/watch_mid.txt" "$CUR/watch_end.txt" "$SCREENS/"
  run_block "$FET"
  chk "e01 ④ 회수 블록 — push · 새 커밋 1 · 파일 11 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 홈 경로 가림 · 누출 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed && gbsep_intact && ! has "$CUR/home"'
  rm -rf "$CUR/cloud"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$CUR/cloud" && rec_sha "$CUR/cloud" "$S" both
  run_cloud "$JUD" J=$JID SHA="$S"
  chk "e01 ⑤ 판정 블록 (진짜 v1-judge · sha256 기록 커밋 뒤) — LJ 봉인 거부 (종료 2) · ③ 멈춤 · 게이트 표 폴더 안 남김" eval '
    jud_stop "③" && has "UMA 봉인만 판정한다" && has "⛔ v1-judge 종료 2"'; }

# ───────────────────────────── 회수 블록 (§4)
f01() { mk_case f01 wt; put_job; run_block "$FET"
  chk "f01 양성 — push · 새 커밋 1 · 파일 11 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed'
  chk "f01 화면에 홈 경로 없음 (잡 줄 ~) · wt_gbsep · 메인 그대로" eval 'has "잡 $JID · ~/work/ibb_jobs/gbthv1_$JID" && ! has "$CUR/home" && gbsep_intact'; }
f02() { mk_case f02 wt; put_job; printf '%s gbthv1 RUNNING\n' "$JID" >> "$CUR/mock/queue"; run_block "$FET"
  chk "f02 음성 (그 잡이 아직 큐에 있음) — ① 멈춤 · push 안 함" eval 'fet_stop "①" && has "큐에 있다"'; }
f02b() { mk_case f02b wt; put_job; printf '520777 gbth111 PENDING\n' >> "$CUR/mock/queue"; run_block "$FET"
  chk "f02b 음성 (다른 θ 잡 gbth111 이 큐에 있음 · wt_gbth 를 옮기지 않는다) — ① 멈춤" eval 'fet_stop "①" && has "큐에 있다"'; }
f03() { mk_case f03 wt; put_job; echo "STOP: x" > "$(JDIR)/STOPPED.txt"; run_block "$FET"
  chk "f03 음성 (STOPPED.txt 있음) — ① 멈춤" fet_stop "①"; }
f04() { mk_case f04 wt; put_job; echo "RC=4 WALL_S=3" > "$(JDIR)/done.txt"; run_block "$FET"
  chk "f04 음성 (done.txt RC=4) — ① 멈춤" fet_stop "①"; }
f05() { mk_case f05 wt; put_job; printf '%064d  v1_uma_energies.json\n' 0 > "$(JDIR)/out/v1_uma_energies.json.sha256"; run_block "$FET"
  chk "f05 음성 (봉인 ≠ 옆 .sha256) — ① 멈춤" fet_stop "①"; }
f06() { mk_case f06 wt; put_job; echo '! x' >> "$(JDIR)/in/01_d00p00.in"; run_block "$FET"
  chk "f06 음성 (잡 in/ 사본 바뀜) — ① 멈춤" fet_stop "①"; }
f07() { mk_case f07 wt; put_job; sed -i 's/드라이버 sha256 b7230a7b/드라이버 sha256 c7230a7b/' "$(JDIR)/node.txt"; run_block "$FET"
  chk "f07 음성 (node.txt 드라이버 sha256 ≠ 핀) — ① 멈춤" fet_stop "①"; }
f08() { mk_case f08 wt; put_job; reseal 's/"driver_sha256": "b7230a7b/"driver_sha256": "c7230a7b/'; run_block "$FET"
  chk "f08 음성 (봉인의 드라이버 sha256 ≠ 핀 · 옆 .sha256 · progress 는 맞춤) — ① 멈춤" fet_stop "①"; }
f09() { mk_case f09 wt; put_job; reseal 's|"src": "~/work|"src": "/srv/ibbtestuser/work|'; run_block "$FET"
  chk "f09 음성 (봉인 안에 계정 이름) — ① 멈춤 · 봉인은 안 고침" eval 'fet_stop "①" && has "봉인은 고치지 않는다"'; }
f09b() { mk_case f09b wt; put_job; reseal "s|\"src\": \"~/work|\"src\": \"$CUR/home/work|"; relink_home; run_block "$FET"
  chk "f09b 음성 (홈이 링크 · 봉인 안에 \$HOME 글자 경로) — ① 멈춤" fet_stop "①"; }
f09c() { mk_case f09c wt; put_job; reseal "s|\"src\": \"~/work|\"src\": \"$CUR/realhome/work|"; relink_home; run_block "$FET"
  chk "f09c 음성 (홈이 링크 · 봉인 안에 실제 경로) — ① 멈춤" fet_stop "①"; }
f10() { mk_case f10 wt; put_job; rm "$(JDIR)/out/v1_uma_energies.json"; run_block "$FET"
  chk "f10 음성 (봉인 없음 — 멈춘 잡) — ① 멈춤 · '하나가 아니다'" eval 'fet_stop "①" && has "하나가 아니다"'; }
f11() { mk_case f11 wt; put_job; put_job 520002; run_block "$FET"
  chk "f11 음성 (봉인된 gbthv1 폴더 둘) — ① 멈춤 · '하나가 아니다'" eval 'fet_stop "①" && has "하나가 아니다"'; }
f12() { mk_case f12 wt; put_job; echo dirty >> "$CUR/home/work/wt_gbth/kb/open_items.md"; run_block "$FET"
  chk "f12 음성 (wt_gbth 더러움) — ② 멈춤" fet_stop "②"; }
f13() { mk_case f13 wt; put_job; push_origin pre o_dst; BASE=$(origin_sha); run_block "$FET"
  chk "f13 음성 (목적 폴더가 origin 에 이미 있음) — ② 멈춤 · 덮지 않음" fet_stop "②"; }
f14() { mk_case f14 wt; put_job; echo "user ibbtestuser" >> "$(JDIR)/node.txt"; run_block "$FET"
  chk "f14 음성 (잡 기록에 계정 이름) — ③ 멈춤 · 파일 이름 알림 · 커밋 안 함" eval 'fet_stop "③" && has "계정 이름 남음 (node.txt"'; }
f15() { mk_case f15 wt; put_job; mk_race_git; run_block "$FET"
  chk "f15 양성 (commit 뒤 push 전에 origin 이 앞섬) — 받기 · rebase · push · 새 커밋 2" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2 && grep -qx race "$CUR/verify/kb/open_items.md"'; }
f16() { mk_case f16 wt; put_job; sed -i 's/^sealed_sha256=.*/sealed_sha256=0000/' "$(JDIR)/out/progress.txt"; run_block "$FET"
  chk "f16 음성 (progress.txt 가 이 봉인을 안 가리킴) — ① 멈춤" fet_stop "①"; }
f17() { mk_case f17 wt; put_job; run_block "$FET" MOCK_SQ_RC=2
  chk "f17 음성 (squeue 실패) — ① 멈춤" eval 'fet_stop "①" && has "squeue 조회 실패"'; }
f18() { mk_case f18 wt; put_job; rm "$(JDIR)/preflight.log"; run_block "$FET"
  chk "f18 음성 (필수 기록 preflight.log 없음) — ③ 멈춤" eval 'fet_stop "③" && has "파일 없음: preflight.log"'; }
f19() { mk_case f19; put_job; run_block "$FET"
  chk "f19 음성 (wt_gbth 없음) — ② 멈춤" fet_stop "②"; }
f20() { mk_case f20 wt; put_job; relink_home
  echo "y $CUR/realhome/work/ibb_jobs/gbthv1_$JID/out" >> "$CUR/realhome/work/ibb_jobs/gbthv1_$JID/run.log"; run_block "$FET"
  chk "f20 양성 (홈이 링크 · 기록에 실제 경로) — 실제 경로도 ~ 로 가림 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "y ~/work/ibb_jobs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" && ! grep -rqF realhome "$CUR/verify/$DSTR"'; }
f21() { mk_case f21 wt; put_job; rm "$(JDIR)/gpumem.csv" "$(JDIR)/out/progress.json"; run_block "$FET"
  chk "f21 양성 (선택 기록 gpumem.csv · progress.json 없음) — push · 파일 9" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "RAW_SHA256SUMS chain.log done.txt node.txt preflight.log progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 "'; }

# ───────────────────────────── 판정 블록 (§5 · 클라우드) — j01–j10 은 가짜 python3 로 블록 흐름만 (진짜 v1-judge 는 e01)
jcalls() { wc -l < "$CUR/mock/judge_calls" | tr -d ' '; }
j01() { mk_case j01; mk_cloud both; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$JSHA" MOCK_JR=0
  chk "j01 양성 (v1-judge 종료 0) — 판정 끝 · 게이트 표 · 로그 · SHA256SUMS" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && has "v1-judge 종료 0" && ( cd "$CUR/cloud/$OJ" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$CUR/cloud/$OJ/v1_gates.json" ]'
  chk "j01 v1-judge 인자 그대로 (-I · --sealed · --sha256 · --json · 상대 경로)" eval '[ "$(cat "$CUR/mock/judge_calls")" = "-I tools/wad/gb_theta_uma.py v1-judge --sealed $DSTR/v1_uma_energies.json --sha256 $JSHA --json $OJ/v1_gates.json" ]'; }
j02() { mk_case j02; mk_cloud none; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$TSHA"
  chk "j02 음성 (sha256 을 open_items · 카드에 안 적음) — ② 멈춤 · v1-judge 안 부름" eval 'jud_stop "②" && has "커밋된 open_items · 카드에 없다" && [ "$(jcalls)" = 0 ]'; }
j03() { mk_case j03; mk_cloud oi_wt; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$TSHA"
  chk "j03 음성 (open_items 는 작업 트리에만 · 커밋 안 함) — ② 멈춤" eval 'jud_stop "②" && [ "$(jcalls)" = 0 ]'; }
j03b() { mk_case j03b; mk_cloud card_wt; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$TSHA"
  chk "j03b 음성 (카드는 작업 트리에만 · 커밋 안 함) — ② 멈춤" eval 'jud_stop "②" && [ "$(jcalls)" = 0 ]'; }
j04() { mk_case j04; mk_cloud wrong; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$JSHA"
  chk "j04 음성 (적은 sha256 ≠ 봉인 · 기록은 커밋됨) — ① 멈춤" eval 'jud_stop "①" && [ "$(jcalls)" = 0 ]'; }
j05() { mk_case j05; mk_cloud both; mk_judge_stub; mkdir -p "$CUR/cloud/$OJ"; run_cloud "$JUD" J=$JID SHA="$JSHA"
  chk "j05 음성 (게이트 표 폴더가 이미 있음) — ② 멈춤 · 덮지 않음" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "②" && [ -z "$(ls -A "$CUR/cloud/$OJ")" ] && [ "$(jcalls)" = 0 ]'; }
j06() { mk_case j06; mk_cloud both; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$JSHA" MOCK_JR=3
  chk "j06 음성 (v1-judge 판정 못 함 3) — ③ 멈춤 · 폴더 지움" eval 'jud_stop "③" && has "⛔ v1-judge 종료 3"'; }
j07() { mk_case j07; mk_cloud both; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$JSHA" MOCK_JR=1
  chk "j07 양성 (v1-judge 못 넘음 1 — 판정은 끝) — 게이트 표 남김 · rc 0" eval '[ "$LAST_RC" = 0 ] && has "v1-judge 종료 1" && [ -s "$CUR/cloud/$OJ/v1_gates.json" ] && ( cd "$CUR/cloud/$OJ" && sha256sum -c --quiet SHA256SUMS )'; }
j08() { mk_case j08; mk_cloud both; mk_judge_stub; run_cloud "$JUD" J=$JID SHA="$JSHA" MOCK_JR=0 MOCK_EMPTY=1
  chk "j08 음성 (종료 0 인데 게이트 표가 빔) — ③ 멈춤 · 폴더 지움" eval 'jud_stop "③" && has "게이트 표 (v1_gates.json) 가 없다"'; }
j09() { mk_case j09; mk_cloud both; mk_judge_stub; echo x >> "$CUR/cloud/$DSTR/done.txt"; run_cloud "$JUD" J=$JID SHA="$JSHA"
  chk "j09 음성 (회수물이 RAW_SHA256SUMS 와 다름) — ① 멈춤" eval 'jud_stop "①" && [ "$(jcalls)" = 0 ]'; }
j10() { mk_case j10; mk_cloud both; mk_judge_stub; run_cloud "$JUD" J=$JID SHA=abc
  chk "j10 음성 (SHA 가 64 자 아님) — ① 멈춤" eval 'jud_stop "①" && has "64 자 sha256 이 아니다"'; }

CASES="s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s13b s14 s15 s16 s17 s18 s19 s20 s21 e01 e02 e03 e03p f01 f02 f02b f03 f04 f05 f06 f07 f08 f09 f09b f09c f10 f11 f12 f13 f14 f15 f16 f17 f18 f19 f20 f21 j01 j02 j03 j03b j04 j05 j06 j07 j08 j09 j10"

if [ "$MODE" = --mutate ]; then
  MT=(); MV=(); MO=(); MN=()
  mut() { MT+=("$1"); MV+=("$2"); MO+=("$3"); MN+=("$4"); }
  # 제출 블록
  mut s01 SUB '-p rtx3090 --qos=rtx3090-5 -N 1 -n 1' '-n 1'
  mut s01 SUB '-t 02:00:00' '-t 6-00:00:00'
  mut s01 SUB ',PY="$PY"' ''
  mut e01 SUB ',PY="$PY"' ''
  mut s01 SUB ',HOME="$HOME"' ''
  mut e01 SUB ',HOME="$HOME"' ''
  mut s01 SUB 'W=$HOME/work/wt_gbth;' 'W=$HOME/work/wt_gbsep;'
  mut s02 SUB 'then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout' 'then git -C "$MAIN" fetch -q origin "$B" && git -C "$W" checkout'
  mut s03 SUB '|| [ -z "$(git -C "$W" status --porcelain)" ] ||' '|| true ||'
  mut s05 SUB '| sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS )' '| true && sha256sum -c --quiet SHA256SUMS )'
  mut s06 SUB '&& sha256sum -c --quiet SHA256SUMS )' ')'
  mut s07 SUB '| sha256sum -c --quiet - ) && echo "  ✓ 입력 17' '| true ) && echo "  ✓ 입력 17'
  mut s08 SUB '"bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" ' ''
  mut s09 SUB '[ -x "$PY" ] ||' 'true ||'
  mut s09 SUB '(제출 안 함)"; fi; false; }' '(제출 안 함)"; fi; true; }'
  mut s10 SUB '[ -n "$CK" ] ||' 'true ||'
  mut s11 SUB 'case "$(readlink -f "$c")" in "$HOME"/*) true;; *) false;; esac' 'true'
  mut s20 SUB '[ -f "$c" ] && ' ''
  mut s12 SUB '[ "$(cd "$HOME/work/ibb_jobs" && pwd -P)" = "$HOME/work/ibb_jobs" ] ||' 'true ||'
  mut s13 SUB "! printf '%s\n' \"\$SQ\" | grep -q '^gbth' ||" 'true ||'
  mut s13b SUB "grep -q '^gbth'" "grep -qx 'gbthv1'"
  mut s14 SUB 'SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; }' 'SQ=$(squeue -u "$USER" -h -o "%j") || true; }'
  mut s15 SUB '[ -z "$(ls -d "$HOME"/work/ibb_jobs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null)" ] ||' 'true ||'
  mut s17 SUB '[[ "$J_RAW" =~ $JRE ]]' 'true'
  mut s18 SUB 'exit 11; }; }' 'false; }; }'
  mut s19 SUB 'J=${J_RAW%%;*}' 'J=$J_RAW'
  # 회수 블록
  mut f01 FET 'sed -e "s|$HP|~|g" -e "s|$HOME|~|g" "$JD/$f"' 'cat "$JD/$f"'
  mut f02 FET "! printf '%s\n' \"\$SQ\" | awk -v j=\"\$J\" '\$1 == j || \$2 ~ /^gbth/' | grep -q . ||" 'true ||'
  mut f02b FET "'\$1 == j || \$2 ~ /^gbth/'" "'\$1 == j'"
  mut f03 FET '[ ! -e "$JD/STOPPED.txt" ] ||' 'true ||'
  mut f04 FET "grep -q '^RC=0 ' \"\$JD/done.txt\" 2>/dev/null ||" 'true ||'
  mut f05 FET '[ "$(cat "$JD/out/v1_uma_energies.json.sha256" 2>/dev/null)" = "$S1  v1_uma_energies.json" ] ||' 'true ||'
  mut f06 FET '&& sha256sum -c --quiet SHA256SUMS )' ')'
  mut f07 FET "grep -qF ' · 드라이버 sha256 b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2' \"\$JD/node.txt\" && " ''
  mut f08 FET "grep -qF '\"driver_sha256\": \"b7230a7bccc92cbbd9a8aa0075990d8f7b0c046075c7da21dda72c51d4f060a2\"' \"\$JD/out/v1_uma_energies.json\" && " ''
  mut f09 FET '&& ! grep -qwF "$USER" "$JD/out/v1_uma_energies.json" ||' ' ||'
  mut f09b FET '! grep -qF "$HOME" "$JD/out/v1_uma_energies.json" && ' ''
  mut f09c FET '&& ! grep -qF "$HP" "$JD/out/v1_uma_energies.json" ' ''
  mut f10 FET 'grep -c . | grep -qx 1 ||' 'true ||'
  mut f11 FET 'grep -c . | grep -qx 1 ||' 'true ||'
  mut f12 FET '[ -z "$(git -C "$W" status --porcelain)" ] ||' 'true ||'
  mut f13 FET '[ ! -e "$W/$DST" ] ||' 'true ||'
  mut f14 FET '! grep -rqwF "$USER" "$TMP" ||' 'true ||'
  mut f14 FET '(push 안 함)"; false; }; }' '(push 안 함)"; true; }; }'
  mut f15 FET '&& git -C "$W" fetch -q origin "$B" && git -C "$W" -c user.name=ibb -c user.email=ibb@localhost rebase -q FETCH_HEAD && git -C "$W" push' '&& git -C "$W" push'
  mut f16 FET 'grep -qx "sealed_sha256=$S1" "$JD/out/progress.txt" && ' ''
  mut f17 FET 'SQ=$(squeue -u "$USER" -h -o "%i %j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; }' 'SQ=$(squeue -u "$USER" -h -o "%i %j") || true; }'
  mut f18 FET '*) echo "⛔ 파일 없음: $f"; exit 1;;' '*) ;;'
  mut f20 FET '-e "s|$HP|~|g" ' ''
  # 판정 블록
  mut j01 JUD '( cd "$O" && sha256sum v1_gates.json v1_judge.log > SHA256SUMS )' 'true'
  mut j02 JUD 'git grep -qF "$SHA" HEAD -- kb/open_items.md && git grep -qF "$SHA" HEAD -- "$CARD" ||' 'true ||'
  mut j02 JUD '(게이트 표를 안 남겼다)"; false; }' '(게이트 표를 안 남겼다)"; true; }'
  mut j03 JUD 'HEAD -- kb/open_items.md' '-- kb/open_items.md'
  mut j03b JUD 'HEAD -- "$CARD"' '-- "$CARD"'
  mut j04 JUD '|| { echo "⛔ 봉인 sha256 이 적은 값 · 옆 .sha256 과 다르다"; false; }' '|| true'
  mut j05 JUD '[ ! -e "$O" ] ||' 'true ||'
  mut j06 JUD '*) rm -r "$O"; ' '*) '
  mut j07 JUD 'case $JR in 0|1)' 'case $JR in 0)'
  mut j08 JUD '[ -s "$O/v1_gates.json" ] ||' 'true ||'
  mut j08 JUD '{ rm -r "$O"; echo "⛔ 게이트 표' '{ echo "⛔ 게이트 표'
  mut j09 JUD '( cd "$D" && sha256sum -c --quiet RAW_SHA256SUMS )' 'true'
  red=0; tot=0
  for i in "${!MT[@]}"; do
    tgt=${MT[$i]}; var=${MV[$i]}; old=${MO[$i]}; new=${MN[$i]}
    want "$tgt" || continue
    tot=$((tot+1)); orig=${!var}; mb=${orig/"$old"/"$new"}
    if [ "$mb" = "$orig" ]; then echo "  ⚠ 변이 $tot ($tgt · $var) — 찾을 글이 블록에 없다: $old"; continue; fi
    printf -v "$var" '%s' "$mb"
    b0=$bad; ok0=$ok; F0=$FAILED
    $tgt > "$T/mut_$tot.log" 2>&1
    if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt · $var) 빨강 — $(printf '%s' "$old" | cut -c1-60)"
    else echo "  ✗ 변이 $tot ($tgt · $var) 초록으로 남음 — $(printf '%s' "$old" | cut -c1-60)"; fi
    bad=$b0; ok=$ok0; FAILED=$F0; printf -v "$var" '%s' "$orig"
  done
  echo "θ V1 블록 변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

# ───────────────────────────── 구조 (블록 글 · 문서)
CUR=""
pin_in() { local h; h=$(sha256sum < "$REPO/$1" | cut -c1-64); grep -qF "$h  $2" <<< "$3"; }
pins_ok() {  # 입력 핀 = 지금 저장소 (봉인된 1 단계 입력 — 안 바뀐다) · 코드 핀 여섯 = 가짜 origin 의 판 (지금 파일 또는 핀 blob — 은퇴 블록 재생) · 회수 블록 드라이버 핀 = 제출 블록 것
  local f p
  pin_in "$INP/manifest.json" manifest.json "$SUB0" && pin_in "$INP/SHA256SUMS" SHA256SUMS "$SUB0" &&
  pin_in "$INP/manifest.json" manifest.json "$FET0" && pin_in "$INP/SHA256SUMS" SHA256SUMS "$FET0" || return 1
  for f in $PINNED; do
    p=$(pin_of "$f"); [[ $p =~ ^[0-9a-f]{64}$ ]] && [ "$(sha256sum < "$T/src/tools/wad/$f" | cut -c1-64)" = "$p" ] || return 1
  done
  f=$(pin_of gb_theta_uma.py)
  grep -qF " · 드라이버 sha256 $f'" <<< "$FET0" && grep -qF "\"driver_sha256\": \"$f\"" <<< "$FET0"
}
gk_ok() {  # 입력 핀 = (핀 판) 드라이버 STAGE1_* · 코드 핀 넷 + SHA256SUMS = GK pins.json
  local m s
  m=$(grep -oE 'STAGE1_MANIFEST_SHA256 = "[0-9a-f]{64}"' "$T/src/tools/wad/gb_theta_uma.py" | grep -oE '[0-9a-f]{64}')
  s=$(grep -oE 'STAGE1_SUMS_SHA256 = "[0-9a-f]{64}"' "$T/src/tools/wad/gb_theta_uma.py" | grep -oE '[0-9a-f]{64}')
  [ -n "$m" ] && [ -n "$s" ] && grep -qF "$m  manifest.json" <<< "$SUB0" && grep -qF "$s  SHA256SUMS" <<< "$SUB0" &&
  "$PY3" -I - "$REPO/$GK" "$SUB0" <<'PY'
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8"))["sha256"]
blk = sys.argv[2]
ks = ("tools/wad/run_gb_theta_uma_ibb.sbatch", "tools/wad/gb_theta_uma.py", "tools/wad/relax_uma_d3.py", "tools/wad/gb_csl_bicrystal.py")
ok = all(f"{p[k]}  {k}" in blk for k in ks) and f"{p['db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25/SHA256SUMS']}  SHA256SUMS" in blk
sys.exit(0 if ok else 1)
PY
}
quotes_ok() {  # §1 의 카드 인용 (— 뒤 · … 로 끊은 조각) 이 카드 글자 그대로인지 — 기준을 지어내지 않았는지
  "$PY3" -I - "$REPO/$CARD" "$DOC" <<'PY'
import json, re, sys
strs = []
def walk(x):
    if isinstance(x, str):
        strs.append(x)
    elif isinstance(x, dict):
        for k, v in x.items():
            strs.append(k); walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)
walk(json.load(open(sys.argv[1], encoding="utf-8")))
doc = open(sys.argv[2], encoding="utf-8").read()
sec = doc.split("## 1. 결과 전 판정 기준", 1)[1].split("\n## 2.", 1)[0]
n = bad = 0
for ln in sec.splitlines():
    m = re.match(r"- \*\*(.+?)\*\* — (.+)$", ln)
    if not m:
        continue
    for frag in m.group(2).split("…"):
        frag = frag.strip().rstrip(".").strip()
        if len(frag) < 8:
            continue
        n += 1
        if not any(frag in s for s in strs):
            bad += 1
            print("  인용 불일치:", frag[:70])
sys.exit(0 if (bad == 0 and n >= 12) else 1)
PY
}
doc_clean() {  # 문서에 주소 · 계정 꼴 · 홈 절대 경로 · 소수 셋째 자리 숫자 (값) 없음 — 꼴은 조각으로 만든다
  local ip='[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}' at='[A-Za-z0-9_.-]+@[0-9]' hm='/'"home"'/|/'"root"'/|/'"data"'/|/'"Users"'/'
  ! grep -qE "$ip" "$DOC" && ! grep -qE "$at" "$DOC" && ! grep -qE "$hm" "$DOC" && ! grep -qE '[0-9]\.[0-9]{3,}' "$DOC"
}
WDOC='`watch -n 30 '"'"'bash $HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh <JOBID>'"'"'`'
WSUB='watch -n 30 '"'"'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh $J'"'"
chk "구조: 세 블록 첫 줄 set +H" eval '[ "$(head -1 <<< "$SUB0")" = "set +H" ] && [ "$(head -1 <<< "$FET0")" = "set +H" ] && [ "$(head -1 <<< "$JUD0")" = "set +H" ]'
chk "구조: 세 블록 bash -n" eval 'bash -n <(printf "%s\n" "$SUB0") && bash -n <(printf "%s\n" "$FET0") && bash -n <(printf "%s\n" "$JUD0")'
chk "구조: 회수 블록 둘째 줄 '검사용 · run 아님' · 판정 블록 둘째 줄 '클라우드'" eval 'sed -n 2p <<< "$FET0" | grep -q "검사용 · run 아님" && sed -n 2p <<< "$JUD0" | grep -q "클라우드"'
chk "구조: 판 = claude/friendly-meitner-lldvar (agy/evac 아님)" eval 'grep -q "^B=claude/friendly-meitner-lldvar;" <<< "$SUB0" && grep -q "^B=claude/friendly-meitner-lldvar;" <<< "$FET0" && ! grep -q "agy/evac" <<< "$SUB0$FET0$JUD0"'
chk "구조: 제출 블록 핀 8 · 회수 블록 핀 (입력 둘 · 드라이버) — 입력 = 지금 저장소 · 코드 여섯 = 재생한 핀 판 (지금 파일 또는 blob) · 두 블록 드라이버 핀 같음" pins_ok
chk "구조: 입력 핀 = 드라이버 STAGE1_* · 코드 핀 넷 + SHA256SUMS = GK pins.json" gk_ok
chk "구조: push 는 회수 블록 마지막 줄에만 (인증 줄 뒤 없음) · 제출 · 판정 블록엔 push 없음" eval '[ "$(grep -cF "git -C \"\$W\" push" <<< "$FET0")" = 1 ] && tail -1 <<< "$FET0" | grep -qE "&& git -C \"\\\$W\" push origin HEAD:refs/heads/\\\$B$" && ! grep -qE "git[^|;&]* push" <<< "$SUB0$JUD0"'
chk "구조: sbatch 줄 그대로 (-p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 --gres=gpu:rtx3090:1 -t 02:00:00 · --export 명시 목록 · ALL/NONE 없음)" eval 'grep -qF -- "sbatch --parsable \${ACCT:+-A \$ACCT} -J gbthv1 -p rtx3090 --qos=rtx3090-5 -N 1 -n 1 -c 4 --gres=gpu:rtx3090:1 -t 02:00:00 --export=MODE=v1-run,SRC=\"\$S\",REPO=\"\$W\",PY=\"\$PY\",HOME=\"\$HOME\" \"\$W/tools/wad/run_gb_theta_uma_ibb.sbatch\"" <<< "$SUB0" && ! grep -qE -- "--export=(ALL|NONE)" <<< "$SUB0"'
chk "구조: 감시 줄 — 문서 §3 = 제출 블록 끝 줄 (JOBID 자리만) · 감시 스크립트 인자 = JOBID 하나" eval 'grep -qxF -- "$WDOC" "$DOC" && grep -qF -- "$WSUB" <<< "$SUB0" && grep -qF "watch_gb_theta_uma_ibb.sh <JOBID>'"'"'" "$REPO/tools/wad/watch_gb_theta_uma_ibb.sh"'
chk "구조: 블록 셋에 wt_gbsep 없음 · 메인 저장소는 fetch · worktree add 만" eval '! grep -q "wt_gbsep" <<< "$SUB0$FET0$JUD0" && ! grep -qE "git -C \"\\\$MAIN\" (checkout|switch|reset|pull|merge|rebase)" <<< "$SUB0$FET0"'
chk "구조: 문서에 주소 · 계정 꼴 · 홈 절대 경로 · 소수 셋째 자리 숫자 없음" doc_clean
chk "구조: §1 카드 인용 = 카드 글자 그대로 (조각 12 개 이상)" quotes_ok
chk "구조: 판정 블록 — HEAD 의 open_items · 카드 git grep · v1-judge --sealed · --sha256 · --json" eval 'grep -qF "git grep -qF \"\$SHA\" HEAD -- kb/open_items.md && git grep -qF \"\$SHA\" HEAD -- \"\$CARD\"" <<< "$JUD0" && grep -qF "v1-judge --sealed \"\$D/v1_uma_energies.json\" --sha256 \"\$SHA\" --json \"\$O/v1_gates.json\"" <<< "$JUD0" && grep -qF "CARD=$CARD;" <<< "$JUD0"'
r20_ok() {  # GL R20 (C-P2-3): 블록 · 클라우드 · 감시를 부르는 PATH 에서 python3 = 이 시험을 부른 python3 (venv 를 떨구면 판정 블록이 numpy 없는 시스템 python 으로 간다)
  local CUR=$T/r20 o
  mkdir -p "$CUR/home" "$CUR/cloud" "$CUR/bin"
  run_block 'command -v python3' && o=$(cat "$CUR/out.txt") && [ "$(dirname "$o")" = "$(dirname "$PY3")" ] &&
    run_cloud 'command -v python3' && o=$(cat "$CUR/out.txt") && [ "$(dirname "$o")" = "$(dirname "$PY3")" ] &&
    run_watch 'command -v python3' "$CUR/w.out" && [ "$(dirname "$(cat "$CUR/w.out")")" = "$(dirname "$PY3")" ] ||
    { echo "블록 · 클라우드 · 감시 PATH 의 python3 ≠ $PY3"; return 1; }
}
chk "구조: 시험 PATH (GL R20 · C-P2-3) — 블록 · 클라우드 · 감시 환경의 python3 = 시험을 부른 python3" r20_ok
chk "구조: 회수 블록 — 봉인 둘은 cp (가림 고리 밖) · 가림 고리에 봉인 없음" eval 'grep -qF "cp \"\$JD/out/v1_uma_energies.json\" \"\$JD/out/v1_uma_energies.json.sha256\" \"\$TMP/\"" <<< "$FET0" && ! grep -qE "^ && for f in .*v1_uma_energies" <<< "$FET0"'
chk "구조: 제출 블록 — 큐 확인 (①) 이 판 받기 (②) 보다 먼저" eval '[ "$(grep -n "squeue" <<< "$SUB0" | head -1 | cut -d: -f1)" -lt "$(grep -n "fetch -q origin" <<< "$SUB0" | head -1 | cut -d: -f1)" ]'

for c in $CASES; do want "$c" && "$c"; done
[ -n "$REPLAYED" ] && echo "  (은퇴 블록 재생 — 지금 파일이 핀과 달라 핀 blob 으로 돌린 것:$REPLAYED)"
echo "θ V1 블록 시험 $ok/$((ok+bad))"
[ "$bad" = 0 ]
