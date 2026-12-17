#!/usr/bin/env bash
# =============================================================================
# test_theta_v1_kgy_block.sh — DEM 03 θ 카드 V1 단독 kgy 블록 셋 (kgy 제출 · kgy 회수 · 클라우드 판정) 가짜 HOME 시험
#
#   bash tools/wad/test_theta_v1_kgy_block.sh            # 구조 + 제출 · 회수 · 판정 양성 · 음성 + 끝-끝 (제출 → 가짜 tmux 안 실제 실행기 (LJ · CPU) → 감시 → 회수 → 판정)
#   bash tools/wad/test_theta_v1_kgy_block.sh --mutate   # 블록 · 실행기 · 핀 생성기의 검사를 한 자리씩 깨서 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="k01 f03" · VERBOSE=1 · SCREENS=<폴더> (끝-끝 감시 화면 두 장) · MUT_ONLY="block runner gen" · DOC=<다른 md>
#
# 블록 원문은 kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md 의 세 절
# ('## 2. 제출 블록' · '## 4. 회수 블록' · '## 5. 판정 블록') 첫 ```bash 울타리에서 그대로 읽는다 (고치지 않는다).
#
# 가짜: HOME (메인 클론 ~/Yonghoon-DEM-DFT · 그 linked worktree ~/lldvar (다른 잡이 쓰는 판 · 표지) · bare origin ·
#   tmux (세션 표지 · has-session -t =이름 은 정확히 · = 없으면 앞자리 맞춤 · new-session 은 명령을 서버 환경 (다른 HOME · 짧은 PATH) 의 sh -c 로 뒤에서 돌림) ·
#   nvidia-smi (장 · 합계 · 계산 프로세스 · 도는 드라이버 PID 를 1,530 MiB 로) · sha256sum (1,173,759,575 B 파일 하나만 가짜 sha256 · 나머지는 진짜) ·
#   uma python (판 탐침 = 가짜 판 · 결박 탐침 = 가짜 줄 (mock/bind · 종료 mock/bind_rc · 부른 인자 mock/bind_calls) ·
#     드라이버 = 시스템 python3 + ase LJ · CPU 뒤 봉인에 체크포인트 기록 (sha256 = 원장 · source loaded_calc · 경로 ~)) ·
#   id -un · getent passwd · hostname (가짜 계정 · 홈 · 호스트 synth-node-07 · 주소 192.0.2.77 · 2001:db8::77 — 회수 블록의 가림 · 누출 검사가 읽는다 ·
#     mock/id_fail · hostname_fail + uname_fail · hostname_s_fail · hostname_I_fail · hostname_I_empty 로 조회 실패 꼴) · nvidia-smi 제한 갈래 (mock/apps_restricted · util — 사용자 결정 12-17) ·
#   체크포인트 (빈 희소 파일 · HF 캐시 꼴 링크) · 판정 흐름 시험 (j*) 의 python3 (v1-judge 부름만 흉내 · 원장 읽기는 진짜)
# 진짜: bash · coreutils · git · 실행기 run_gb_theta_uma_kgy.sh · 드라이버 gb_theta_uma.py (v1-run · v1-judge) · 감시 watch_gb_theta_uma_ibb.sh --kgy ·
#   핀 생성기 theta_v1_kgy_pins.py — 저장소 파일 그대로 가짜 origin 에 넣는다
# 못 하는 것: 진짜 tmux 서버 (이미 떠 있는 서버의 환경 · remain-on-exit) · 진짜 UMA · GPU · nvidia-smi 출력 꼴 · 1.17 GB 해시 · push 자격 증명 ·
#   진짜 UMA 봉인의 v1-judge 통과 / 못 넘음 (가짜 LJ 봉인은 v1-judge 가 거부 — 끝-끝은 그 거부까지 · 종료 0 / 1 길은 가짜 python3 로 블록 흐름만) ·
#   다른 θ V1 시험 (실행기 --selftest 등) 과 동시에 돌리면 안 된다 (사본 검사가 기계의 프로세스 표를 같이 본다)
# 블록 환경의 PATH = 가짜 bin + 이 시험을 부른 python3 의 폴더 (venv 를 떨구지 않는다 · GL R20) + /usr/local/bin:/usr/bin:/bin
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${DOC:-$REPO/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md}
BR=claude/evac-2026-12-16
INP=db/inputs/dem_req03_gb_sep_2026_12_07/010_0.25
RAW=db/raw/dem_req03_gb_sep_010_398866
CARD=db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json
RES=db/properties/dem_req03_gb_separation_010_result_2026_12_08
LEDGER=db/properties/uma_checkpoint_provenance_2026_09_13.json
RUNNER=tools/wad/run_gb_theta_uma_kgy.sh
WATCH=tools/wad/watch_gb_theta_uma_ibb.sh
GEN=tools/wad/theta_v1_kgy_pins.py
JID=20261216_093000
DSTR=db/raw/dem_req03_gb_theta_v1_kgy_$JID
TUSER=kgy   # 가짜 계정 이름 (회수 블록이 기록에서 찾는 낱말)
PY3=$(command -v python3); GITR=$(command -v git)
MODE=${1:-test}
CK=$("$PY3" -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["기준_체크포인트"]["sha256"])' "$REPO/$LEDGER")
CK_BYTES=$("$PY3" -I -c 'import json, sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["기준_체크포인트"]["bytes"])' "$REPO/$LEDGER")

blk() { awk -v h="$1" 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$DOC"; }
SUB0=$(blk '## 2. 제출 블록'); FET0=$(blk '## 4. 회수 블록'); JUD0=$(blk '## 5. 판정 블록')
for v in SUB0 FET0 JUD0; do [ -n "${!v}" ] || { echo "⛔ 블록을 못 찾았다 ($v): $DOC"; exit 2; }; done
SUB=$SUB0; FET=$FET0; JUD=$JUD0
CODE_FILES=$(grep -oE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$SUB0" | awk '{print $2}')
PCT=$(grep -oE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$SUB0" | sha256sum | cut -c1-64)   # 블록 ⑤ 가 실행기에 넘기는 PC (PIN_CODE 여섯 줄의 sha256 · GM P2-d)
DRV_SHA=$(sed -n 's/^DRV_SHA=//p' <<< "$FET0"); RUN_SHA=$(sed -n 's/^RUN_SHA=//p' <<< "$FET0")
[ "$(grep -c . <<< "$CODE_FILES")" -ge 2 ] && [[ $DRV_SHA =~ ^[0-9a-f]{64}$ ]] && [[ $RUN_SHA =~ ^[0-9a-f]{64}$ ]] && [[ $CK =~ ^[0-9a-f]{64}$ ]] ||
  { echo "⛔ 블록 핀 (PIN_CODE · DRV_SHA · RUN_SHA) 또는 원장 CK 를 못 읽었다"; exit 2; }

T=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/thv1k.XXXXXX")" && pwd -P)
reap() {  # 앞 사례가 남긴 프로세스 (실행기 · 드라이버 · 가짜 실행기) 를 이 시험 폴더 글자로만 끈다 (공용 이름으로 안 잡는다)
  local i; pkill -f -- "$T/case/" 2>/dev/null
  for i in $(seq 50); do pgrep -f -- "$T/case/" > /dev/null || return 0; sleep 0.1; done
}
trap 'reap; [ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+w "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
G() { "$GITR" -c user.name=t -c user.email=t@t "$@"; }

# ── 가짜 origin: 블록 · 실행기 · 드라이버 · 감시 · v1-judge 가 읽는 저장소 파일만 (그대로 복사 · 코드 = 블록 PIN_CODE 의 파일 + 감시)
mkorigin() {
  local S=$T/src f
  rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/$INP" "$S/$RAW" "$S/db/properties" "$S/kb"
  cp "$REPO/.gitignore" "$S/" && cp "$REPO/$INP"/* "$S/$INP/" || return 1
  cp "$REPO/$RAW"/[0-9][0-9]_*.in "$REPO/$RAW/manifest.json" "$REPO/$RAW/SHA256SUMS" "$S/$RAW/" || return 1
  cp "$REPO/$CARD" "$REPO/$RES.json" "$REPO/${RES}_points.csv" "$REPO/$LEDGER" "$S/db/properties/" || return 1
  for f in $CODE_FILES $WATCH; do cp "$REPO/$f" "$S/$f" || return 1; done
  printf '# open_items (가짜 · 시험)\n' > "$S/kb/open_items.md"
  "$GITR" -C "$S" init -q -b "$BR" && "$GITR" -C "$S" add -A && G -C "$S" commit -q -m "fake base" && "$GITR" clone -q --bare "$S" "$T/origin.git"
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local n=$1; shift
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED ${n%% *}"; echo "  ✗ $n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

origin_sha() { "$GITR" --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR" 2>/dev/null; }
# mk_case <이름> [wt] — 가짜 HOME 은 늘 같은 경로 ($T/case/home · 템플릿 잡 폴더 안 경로와 같게) · 메인 클론 + ~/lldvar (linked worktree · 다른 잡 표지) · [wt] 면 ~/work/wt_gbth
mk_case() {
  CASE=$1; CUR=$T/case; reap; rm -rf "$CUR"; local H=$CUR/home M C
  mkdir -p "$CUR/bin" "$CUR/mock" "$CUR/kbin" "$H/work" "$H/apps/miniforge3/envs/uma/bin"
  cp -r "$T/origin.git" "$CUR/origin.git"
  M=$H/Yonghoon-DEM-DFT
  "$GITR" clone -q "$CUR/origin.git" "$M" 2>/dev/null || return 1
  "$GITR" -C "$M" worktree add -q --detach "$H/lldvar" HEAD && echo "other job running" > "$H/lldvar/RUNNING_MARK"
  [ "${2:-}" = wt ] && "$GITR" -C "$M" worktree add -q --detach "$H/work/wt_gbth" HEAD
  cat > "$H/apps/miniforge3/envs/uma/bin/python" <<EOF
#!/bin/bash
# 가짜 uma python — 판 탐침 = $CUR/mock/versions (종료 = probe_rc) · 그 밖 -I -c = 시스템 python3 ·
#   드라이버 = 시스템 python3 + LJ · CPU 뒤 봉인에 체크포인트 기록 (sha256 = 원장 · source loaded_calc · 경로 ~) · 옆 .sha256 · progress 맞춤
M=$CUR/mock
if [ "\$1" = -I ] && [ "\$2" = -c ]; then case \$3 in *θV1-판-탐침*) cat "\$M/versions"; exit "\$(cat "\$M/probe_rc")";;
  *θV1-결박-탐침*) printf '%s|%s|%s|%s\n' "\$4" "\$5" "\${CUDA_VISIBLE_DEVICES-unset}" "\$#" >> "\$M/bind_calls"
    [ -e "\$M/bind_drift" ] && echo '# 검사 뒤 바뀜 (Codex C dispatch drift)' >> "$CUR/home/work/wt_gbth/tools/wad/relax_uma_d3.py"   # GM P2-d: ③ 핀 대조 뒤 · ⑤ 전에 worktree 가 바뀐 꼴
    cat "\$M/bind"; exit "\$(cat "\$M/bind_rc")";; esac; exec "$PY3" "\$@"; fi
pre=0; out=""; prev=""; for a in "\$@"; do [ "\$a" = --preflight ] && pre=1; [ "\$prev" = --out ] && out=\$a; prev=\$a; done
"$PY3" "\$@" --calc lj --device cpu; rc=\$?
if [ \$rc = 0 ] && [ \$pre = 0 ]; then "$PY3" -I - "\$out" "$CK" <<'PY' || exit 9
import hashlib, json, os, sys
o, ck = sys.argv[1:3]
p = os.path.join(o, "v1_uma_energies.json")
d = json.load(open(p, encoding="utf-8"))
d["calc"]["checkpoint"] = {"path": "~/.cache/fairchem/models--facebook--UMA/snapshots/r0/checkpoints/uma-s-1p1.pt", "sha256": ck, "MB": 1119, "source": "loaded_calc"}
d["calc"]["checkpoint_sha256"] = ck
d["calc"]["loaded_checkpoint_sha256"] = ck
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
h = hashlib.sha256(open(p, "rb").read()).hexdigest()
open(p + ".sha256", "w").write(h + "  v1_uma_energies.json\n")
q = os.path.join(o, "progress.txt")
s = "".join(f"sealed_sha256={h}\n" if ln.startswith("sealed_sha256=") else ln for ln in open(q, encoding="utf-8"))
open(q, "w", encoding="utf-8").write(s)
PY
fi
exit \$rc
EOF
  chmod +x "$H/apps/miniforge3/envs/uma/bin/python"
  printf 'bind_ckpt=%s\nbind_fairchem=2.21.0\nbind_weights_match=True\nbind_aux=Jd.pt ×2 b4059c45… · wigner_d_coefficients.pt ×1 f431b4f9…\nbind_secs=41\n' "$CK" > "$CUR/mock/bind"; echo 0 > "$CUR/mock/bind_rc"
  C=$H/.cache/fairchem/models--facebook--UMA
  mkdir -p "$C/blobs" "$C/snapshots/r0/checkpoints"; truncate -s "$CK_BYTES" "$C/blobs/b0"
  ln -s ../../../blobs/b0 "$C/snapshots/r0/checkpoints/uma-s-1p1.pt"
  printf 'python=3.11.15\ntorch=2.8.0+cu128\nfairchem-core=2.21.0\nase=3.29.0\nnumpy=2.4.6\ncuda=1\n' > "$CUR/mock/versions"; echo 0 > "$CUR/mock/probe_rc"
  echo "0, NVIDIA GeForce RTX 3090, 3812, 24576" > "$CUR/mock/gpu"; : > "$CUR/mock/apps"; echo "$CK" > "$CUR/mock/ck_sha"; : > "$CUR/mock/judge_calls"; echo 0 > "$CUR/mock/util"
  cat > "$CUR/bin/nvidia-smi" <<EOF
#!/bin/bash
M=$CUR/mock
case "\$*" in
  *--query-gpu=index,name,memory.used,memory.total*)
    [ -e "\$M/smi_fail" ] && exit 9
    n=\$(( \$(cat "\$M/qcount" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "\$M/qcount"
    if [ -s "\$M/busy_after" ] && [ "\$n" -gt "\$(cat "\$M/busy_after")" ]; then echo "0, NVIDIA GeForce RTX 3090, 9000, 24576"; else cat "\$M/gpu"; fi;;
  *--query-gpu=index,name,driver_version,memory.total*) awk -F', ' '{print \$1 ", " \$2 ", 550.00, " \$4 " MiB"}' "\$M/gpu";;
  *--query-gpu=index,memory.used*) awk -F', ' '{print \$1 ", " \$3}' "\$M/gpu";;
  *--query-gpu=utilization.gpu*) n=\$(( \$(cat "\$M/ucount" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "\$M/ucount"; sed -n "\${n}p" "\$M/util" | grep . || tail -1 "\$M/util";;
  *--query-gpu=index,utilization.gpu*) echo "0, \$(tail -1 "\$M/util" | tr -d ' ')";;
  *--query-compute-apps*) [ -e "\$M/apps_fail" ] && exit 9
    [ -s "\$M/apps_restricted" ] && { cat "\$M/apps_restricted"; exit 1; }   # 사용자 결정 12-17 — kgy 꼴 (종료 1 · 그 한 줄)
    cat "\$M/apps"
    for f in "$CUR"/*home/work/runs/gbthv1_*/driver.pid; do [ -s "\$f" ] && kill -0 "\$(cat "\$f")" 2>/dev/null && echo "\$(cat "\$f"), 1530"; done | sort -u; true;;
  *) exit 1;;
esac
EOF
  cat > "$CUR/bin/sha256sum" <<EOF
#!/bin/bash
# 1,173,759,575 B 파일 하나 (체크포인트) 만 가짜 sha256 ($CUR/mock/ck_sha) — 나머지는 진짜
if [ \$# = 1 ] && [ -f "\$1" ] && [ "\$(stat -L -c %s "\$1")" = "$CK_BYTES" ]; then echo "\$(cat "$CUR/mock/ck_sha")  \$1"; exit 0; fi
exec "$(command -v sha256sum)" "\$@"
EOF
  cat > "$CUR/bin/tmux" <<EOF
#!/bin/bash
# 가짜 tmux — 세션 = $CUR/mock/tmux_s_<이름> · has-session -t =이름 정확히 · -t 이름 앞자리 맞춤 ·
#   new-session -d -s 이름 "명령" = 서버 환경 (다른 HOME · 짧은 PATH) 의 sh -c 로 뒤에서 돌리고 끝나면 세션을 지운다 (remain-on-exit 없음)
M=$CUR/mock
case \$1 in
  has-session)
    [ "\$2" = -t ] || exit 1
    for f in "\$M"/tmux_s_*; do [ -e "\$f" ] || continue; s=\${f##*/tmux_s_}
      case \$3 in "=\$s") exit 0;; =*) ;; *) case \$s in "\$3"*) exit 0;; esac;; esac
    done
    exit 1;;
  new-session)
    [ "\$2" = -d ] && [ "\$3" = -s ] && [ \$# = 5 ] || { echo "가짜 tmux: 꼴이 다르다 (\$*)" >&2; exit 2; }
    [ -e "\$M/tmux_fail" ] && { echo "가짜 tmux: 서버 실패" >&2; exit 1; }
    [ -e "\$M/tmux_s_\$4" ] && { echo "duplicate session: \$4" >&2; exit 1; }
    printf '%s\n' "\$5" >> "\$M/tmux_cmds"; : > "\$M/tmux_s_\$4"
    [ -e "\$M/tmux_norun" ] && exit 0
    ( env -i HOME="\$M/serverhome" PATH=/usr/bin:/bin LANG=C.UTF-8 sh -c "\$5" > "\$M/tmux_log_\$4" 2>&1; rm -f "\$M/tmux_s_\$4" ) < /dev/null > /dev/null 2>&1 &
    exit 0;;
  *) exit 1;;
esac
EOF
  cat > "$CUR/bin/id" <<EOF
#!/bin/bash
# 가짜 id — -un 만 가짜 계정 ($TUSER) · 그 밖은 진짜
[ "\$*" = -un ] && { [ -e "$CUR/mock/id_fail" ] && exit 1; echo $TUSER; exit 0; }
exec "$(command -v id)" "\$@"
EOF
  cat > "$CUR/bin/getent" <<EOF
#!/bin/bash
# 가짜 getent — passwd $TUSER 만 (홈 = mock/pw_home · 없으면 $CUR/home) · mock/getent_fail 이면 없음 (종료 2)
[ "\$1" = passwd ] && [ "\$2" = $TUSER ] && [ \$# = 2 ] && [ ! -e "$CUR/mock/getent_fail" ] || exit 2
echo "$TUSER:x:1000:1000::\$(cat "$CUR/mock/pw_home" 2>/dev/null || echo "$CUR/home"):/bin/bash"
EOF
  cat > "$CUR/bin/hostname" <<EOF
#!/bin/bash
# 가짜 hostname — 이름 synth-node-07.lab.invalid · -s synth-node-07 · -I 192.0.2.77 2001:db8::77 (문서용 가짜 주소)
case "\$*" in "") [ -e "$CUR/mock/hostname_fail" ] && exit 1; echo synth-node-07.lab.invalid;; -s) [ -e "$CUR/mock/hostname_s_fail" ] && exit 1; echo synth-node-07;;
  -I) [ -e "$CUR/mock/hostname_I_fail" ] && exit 1; [ -e "$CUR/mock/hostname_I_empty" ] && { echo " "; exit 0; }; echo "192.0.2.77 2001:db8::77 ";; *) exit 1;; esac
EOF
  cat > "$CUR/bin/uname" <<EOF
#!/bin/bash
# 가짜 uname — mock/uname_fail 이면 실패 (회수 블록 호스트 이름 조회의 둘째 길 · f53) · 그 밖은 진짜
[ -e "$CUR/mock/uname_fail" ] && exit 1
exec "$(command -v uname)" "\$@"
EOF
  chmod +x "$CUR/bin/"*
  printf 'sleep 60; :\n' > "$CUR/kbin/run_gb_theta_uma_kgy.sh"   # 가짜 실행기 (이름 · 인자만 진짜 꼴)
  MAIN_HEAD0=$("$GITR" -C "$M" rev-parse HEAD); LLDVAR_HEAD0=$("$GITR" -C "$H/lldvar" rev-parse HEAD)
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
o_runner() { echo '# tampered' >> "$1/$RUNNER"; }
o_slab() { echo '# tampered' >> "$1/tools/wad/se_sym_slab.py"; }
o_dst() { mkdir -p "$1/$DSTR" && echo pre > "$1/$DSTR/x"; }

LAST_RC=0
ENVP() { echo "$CUR/bin:$(dirname "$PY3"):/usr/local/bin:/usr/bin:/bin"; }   # GL R20 (C-P2-3): 시험을 부른 python3 (venv) 를 떨구지 않는다 — 판정 블록의 python3 가 numpy 없는 시스템 python 으로 가지 않게
run_block() {  # run_block <블록 글> [KEY=VAL…] — 가짜 HOME 에서 (cd ~) · USER = 가짜 계정 이름
  local b=$1; shift
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=$TUSER PATH="$(ENVP)" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_cloud() {  # run_cloud <블록 글> [KEY=VAL…] — 클라우드 클론 뿌리에서
  local b=$1; shift
  mkdir -p "$CUR/cloudhome"
  ( cd "$CUR/cloud" && env -i HOME="$CUR/cloudhome" USER=cloud PATH="$(ENVP)" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_watch() {  # run_watch <감시 명령 (watch 따옴표 안)> <출력> [KEY=VAL…] — watch 가 하듯 sh -c 로
  local c=$1 o=$2; shift 2
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=$TUSER PATH="$(ENVP)" LANG=C.UTF-8 "$@" sh -c "$c" ) > "$o" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -a '^== ' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }
wline() { printf "watch -n 30 'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh --kgy %s'" "$1"; }
rid() { sed -nE 's/^✅ 시작했다 \(tmux gbthv1 · 런 ([0-9]{8}_[0-9]{6})\).*/\1/p' "$CUR/out.txt" | head -1; }
jdir() { echo "$CUR/home/work/runs/gbthv1_${1:-$JID}"; }
ntmux() { [ -s "$CUR/mock/tmux_cmds" ] && wc -l < "$CUR/mock/tmux_cmds" | tr -d ' ' || echo 0; }
tmux_cmd_is() { [ "$(ntmux)" = 1 ] && [ "$(cat "$CUR/mock/tmux_cmds")" = "env HOME='$1' PATH='$(ENVP)' bash '$1/work/wt_gbth/$RUNNER' --run $2 $PCT" ]; }
wait_session() { local i; for i in $(seq 240); do [ -e "$CUR/mock/tmux_s_gbthv1" ] || return 0; sleep 0.5; done; return 1; }   # 가짜 tmux 세션 (실행기) 끝 (≤ 2 분)
run_ok() { local jd; jd=$(jdir "$1"); grep -q "^RC=0 WALL_S=[0-9]* START=.* END=.* PREFLIGHT_RC=0 DRIVER_RC=0$" "$jd/done.txt" 2>/dev/null && [ -s "$jd/out/v1_uma_energies.json" ] && [ ! -e "$jd/STOPPED.txt" ]; }
wt_at() { [ "$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD 2>/dev/null)" = "$1" ]; }
no_sess_refs() { [ -z "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" for-each-ref refs/gbthv1)" ]; }   # 이 세션 전용 ref (refs/gbthv1/…) 가 저장소에 안 남았다 (GM P2-b)
lldvar_intact() {  # ~/lldvar (다른 잡 표지 · HEAD · 추적 파일) · 메인 클론 (HEAD · 브랜치 체크아웃) 그대로
  local H=$CUR/home
  [ -f "$H/lldvar/RUNNING_MARK" ] && [ "$("$GITR" -C "$H/lldvar" rev-parse HEAD)" = "$LLDVAR_HEAD0" ] &&
  [ -z "$("$GITR" -C "$H/lldvar" status --porcelain --untracked-files=no)" ] &&
  [ "$("$GITR" -C "$H/Yonghoon-DEM-DFT" rev-parse HEAD)" = "$MAIN_HEAD0" ] &&
  [ "$("$GITR" -C "$H/Yonghoon-DEM-DFT" symbolic-ref -q HEAD)" = "refs/heads/$BR" ]
}
no_runs() { [ -z "$(ls -d "$CUR"/home/work/runs/gbthv1_2026* 2>/dev/null)" ]; }   # 이 블록이 만든 런 폴더 없음 (사례가 둔 옛 폴더 = 19xx · 2000)
sub_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "(시작 안 함)" && ! has "✅ 시작했다" && last_stage "$1" && [ "$(ntmux)" = 0 ] && no_runs && no_sess_refs; }
fet_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "(push 안 함)" && last_stage "$1" && [ "$(origin_sha)" = "$BASE" ] && lldvar_intact && no_sess_refs; }
jud_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "$1" && [ -z "$(ls -d "$CUR/cloud"/db/raw/*_judge_* 2>/dev/null)" ] && [ -z "$("$GITR" -C "$CUR/cloud" for-each-ref refs/gbthv1)" ]; }
started() { [ "$LAST_RC" = 0 ] && [ -n "$1" ] && has "✅ 시작했다 (tmux gbthv1 · 런 $1)" && has "$(wline "$1")" && ! has "⛔"; }

# ── 템플릿 잡 폴더: 실제 실행기 (--run · LJ) 로 한 번 만들고 회수 · 판정 사례가 복사해 쓴다
mk_template() {
  mk_case tmpl wt || return 1
  local W=$CUR/home/work/wt_gbth J; J=$(jdir "$JID")
  ( cd "$CUR/home" && env -i HOME="$CUR/home" PATH="$(ENVP)" LANG=C.UTF-8 bash "$W/$RUNNER" --run "$JID" "$PCT" ) > "$CUR/tmpl.log" 2>&1 \
    || { tail -20 "$CUR/tmpl.log"; tail -20 "$J/run.log" 2>/dev/null; cat "$J/STOPPED.txt" 2>/dev/null; return 1; }
  [ -s "$J/out/v1_uma_energies.json" ] && [ -s "$J/gpumem.csv" ] && [ -s "$J/gpu_ours.csv" ] && [ -s "$J/out/progress.json" ] &&
    grep -qx 'verdict=봉인 끝' "$J/out/progress.txt" || return 1
  rm -rf "$T/tmpl_job"; cp -a "$J" "$T/tmpl_job"
  TSHA=$(sha256sum < "$T/tmpl_job/out/v1_uma_energies.json" | cut -c1-64)
}
mk_template || { echo "⛔ 템플릿 잡 (실제 실행기 · LJ) 생성 실패"; exit 2; }
put_job() { mkdir -p "$CUR/home/work/runs" && cp -a "$T/tmpl_job" "$(jdir "${1:-$JID}")"; }
reseal() {  # reseal <sed 식> — 봉인을 고치고 옆 .sha256 · progress.txt 를 맞춘다 (봉인 안 검사만 남게 · 안 바뀌면 실패)
  local jd h0 h; jd=$(jdir); h0=$(sha256sum < "$jd/out/v1_uma_energies.json" | cut -c1-64); sed -i "$1" "$jd/out/v1_uma_energies.json"
  h=$(sha256sum < "$jd/out/v1_uma_energies.json" | cut -c1-64); [ "$h" != "$h0" ] || { echo "  (reseal 이 봉인을 안 바꿨다: $1)"; return 1; }
  printf '%s  v1_uma_energies.json\n' "$h" > "$jd/out/v1_uma_energies.json.sha256"
  sed -i "s/^sealed_sha256=.*/sealed_sha256=$h/" "$jd/out/progress.txt"
}
seal_py() {  # seal_py <봉인> <python 글 (d = 봉인 JSON · 그 자리에서 고침) | RAW:<python 글 (s = 봉인 글자)>> — 봉인을 고치고 옆 .sha256 을 맞춘다 (GM P2-c 사례 · 안 바뀌면 실패)
  "$PY3" -I - "$1" "$2" <<'PY'
import hashlib, json, sys
p, code = sys.argv[1], sys.argv[2]
s0 = open(p, encoding="utf-8").read()
if code.startswith("RAW:"):
    ns = {"s": s0}
    exec(code[4:], ns)
    s = ns["s"]
else:
    d = json.loads(s0)
    exec(code, {"d": d})
    s = json.dumps(d, ensure_ascii=False)
if s == s0:
    sys.exit("seal_py: 봉인이 안 바뀌었다")
open(p, "w", encoding="utf-8").write(s)
open(p + ".sha256", "w").write(hashlib.sha256(s.encode("utf-8")).hexdigest() + "  v1_uma_energies.json\n")
PY
}
reseal_py() {  # reseal_py <python 글> — 잡 폴더의 봉인을 seal_py 로 고치고 progress.txt 를 맞춘다
  local jd h; jd=$(jdir); seal_py "$jd/out/v1_uma_energies.json" "$1" || return 1
  h=$(cut -c1-64 "$jd/out/v1_uma_energies.json.sha256"); sed -i "s/^sealed_sha256=.*/sealed_sha256=$h/" "$jd/out/progress.txt"
}
relink_home() { mv "$CUR/home" "$CUR/realhome" && ln -s realhome "$CUR/home"; }   # 홈이 링크인 기계 (실제 경로 ≠ $HOME 글자)
relink_home3() {  # 홈이 3 단 링크 (home → l1/a → l2/b → realhome) — 기록에 가운데 단 경로가 남는 꼴 (GL R3)
  mv "$CUR/home" "$CUR/realhome" && mkdir -p "$CUR/l1" "$CUR/l2" && ln -s ../realhome "$CUR/l2/b" && ln -s ../l2/b "$CUR/l1/a" && ln -s l1/a "$CUR/home"
}
mk_git_hook() {  # mk_git_hook <git 부속 명령> <셸 글> — 그 부속 명령이 처음 불릴 때 진짜 git 앞에서 셸 글을 한 번 돈다 (그새 원본 · 사본이 바뀐 꼴 · GL R2 · R16)
  printf '%s\n' "$2" > "$CUR/mock/hook_sh"
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
if [ -e "$CUR/mock/hook_once" ] && printf '%s\n' "\$@" | grep -qx -- "$1"; then rm -f "$CUR/mock/hook_once"; GITR="$GITR" bash "$CUR/mock/hook_sh"; fi
exec "$GITR" "\$@"
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/hook_once"
}
mk_git_env() {  # mk_git_env <git 부속 명령> <VAR=값> [race] — 그 부속 명령에만 환경 변수를 다시 넣는다 (env -u 뒤에 다시 들어온 꼴) · race = commit 뒤 origin 이 앞선다
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
if printf '%s\n' "\$@" | grep -qx -- "$1"; then env "$2" "$GITR" "\$@"; else "$GITR" "\$@"; fi; rc=\$?
if [ "${3:-}" = race ] && [ \$rc = 0 ] && [ -e "$CUR/race" ] && printf '%s\n' "\$@" | grep -qx commit; then
  rm -f "$CUR/race"
  ( R=$CUR/racer; rm -rf "\$R"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "\$R" && echo race >> "\$R/kb/open_items.md" \\
    && "$GITR" -C "\$R" -c user.name=r -c user.email=r@r commit -qam race && "$GITR" -C "\$R" push -q origin "$BR" ) >/dev/null 2>&1
fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; [ "${3:-}" = race ] && touch "$CUR/race"; true
}
mk_git_after() {  # mk_git_after <git 부속 명령> <셸 글> — 그 부속 명령이 (진짜 git 으로) 끝난 뒤 셸 글을 부른다 (인자 "$@" · ONCE = 한 번 표지 — 셸 글이 할 때 지운다) ·
  #   다른 세션이 같은 worktree 의 FETCH_HEAD 를 바꾼 꼴 (GM P2-b)
  printf '%s\n' "$2" > "$CUR/mock/after_sh"
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
"$GITR" "\$@"; rc=\$?
if [ \$rc = 0 ] && [ -e "$CUR/mock/after_once" ] && printf '%s\n' "\$@" | grep -qx -- "$1"; then GITR="$GITR" ONCE="$CUR/mock/after_once" bash "$CUR/mock/after_sh" "\$@"; fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/after_once"
}
mk_git_pushfail() {  # 처음 한 번 push 가 실패한다 (인증 실패 꼴 · GM P2-a 다시 붙이기)
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
if [ -e "$CUR/mock/push_fail" ] && printf '%s\n' "\$@" | grep -qx push; then rm -f "$CUR/mock/push_fail"; echo "fatal: Authentication failed (가짜)" >&2; exit 128; fi
exec "$GITR" "\$@"
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/push_fail"
}
mk_side_commit() {  # 메인 클론에 origin 끝 위 옆 커밋 하나 (push 안 함 · 같은 봉인 · 같은 핀 — '같은 봉인을 가진 다른 후손' · GM P2-b) → OTHER
  local M=$CUR/home/Yonghoon-DEM-DFT
  "$GITR" -C "$M" fetch -q origin "$BR" && "$GITR" -C "$M" checkout -q -B side FETCH_HEAD && echo side > "$M/kb/side.txt" && "$GITR" -C "$M" add kb/side.txt &&
    G -C "$M" commit -q -m side && OTHER=$("$GITR" -C "$M" rev-parse HEAD) && "$GITR" -C "$M" checkout -q "$BR"
}
mk_py_scan_fail() {  # mk_py_scan_fail <file | dir> — 회수 블록의 누출 검사 (python3 -I -c "$RX" scan …) 가 마지막 인자가 파일 (봉인) · 폴더 (사본) 일 때 종료 2 (도구 오류 꼴)
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
if [ "\$1" = -I ] && [ "\$2" = -c ] && [ "\$4" = scan ]; then last=\${!#}
  if { [ "$1" = dir ] && [ -d "\$last" ]; } || { [ "$1" = file ] && [ -f "\$last" ]; }; then echo "⛔ 가림 · 누출 검사 오류 (가짜)"; exit 2; fi
fi
exec "$PY3" "\$@"
EOF
  chmod +x "$CUR/bin/python3"
}
acct_free() {  # acct_free <폴더> — 계정 낱말 (밑줄도 경계 · 대소문자 무시) 이 없다 — 실행기 파일 이름 run_gb_theta_uma_kgy.sh 만 빼고 (허용 목록)
  ! cat "$1"/* | sed 's/run_gb_theta_uma_kgy\.sh/ /g' | grep -qiE "(^|[^A-Za-z0-9])$TUSER([^A-Za-z0-9]|\$)"
}
FILES13="RAW_SHA256SUMS chain.log done.txt gates.txt gpu_ours.csv gpumem.csv node.txt preflight.log progress.json progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 "
verify_pushed() {  # verify_pushed [새 커밋 수] [파일 목록] [잡 폴더] — 회수 커밋: 파일 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0 · 커밋 이름 · 공동 작성 줄
  local V=$CUR/verify n=${1:-1} jd=${3:-$(jdir)} id D lg
  id=${jd##*/gbthv1_}; rm -rf "$V"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$V" || return 1
  D=$V/db/raw/dem_req03_gb_theta_v1_kgy_$id
  lg=$("$GITR" -C "$V" log -1 --format='%an|%ae|%cn|%ce%n%B' -- "db/raw/dem_req03_gb_theta_v1_kgy_$id")
  [ "$("$GITR" -C "$V" rev-list --count "$BASE..HEAD")" = "$n" ] &&
  ( cd "$D" && sha256sum -c --quiet RAW_SHA256SUMS ) &&
  cmp -s "$D/v1_uma_energies.json" "$jd/out/v1_uma_energies.json" && cmp -s "$D/v1_uma_energies.json.sha256" "$jd/out/v1_uma_energies.json.sha256" &&
  [ "$(ls "$D" | LC_ALL=C sort | tr '\n' ' ')" = "${2:-$FILES13}" ] &&
  ! grep -rqF "$T" "$D" && ! grep -rqw "$TUSER" "$D" && acct_free "$D" && ! grep -rqiE "synth-node|192\.0\.2\.77|2001:db8::77" "$D" &&
  grep -qF "~/work/runs/gbthv1_$id/out/v1_uma_energies.json" "$D/run.log" &&
  [ "$(head -1 <<< "$lg")" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && [ "$(tail -n +2 <<< "$lg" | grep -c .)" = 3 ] &&
  grep -qx "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" <<< "$lg" && grep -q "^Claude-Session: " <<< "$lg" &&
  grep -q "^DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $id, home path redacted)$" <<< "$lg" && no_sess_refs
}
mk_race_git() {  # mk_race_git [dst] — 회수 블록의 commit 뒤 · push 전에 origin 이 앞서게 (메인 세션이 그새 push 한 꼴) · dst = 그 커밋이 목적 폴더에 파일을 더한다 (GM P2-a)
  local add='echo race >> "$R/kb/open_items.md"'
  [ "${1:-}" = dst ] && add='mkdir -p "$R/'"$DSTR"'" && echo extra > "$R/'"$DSTR"'/extra.txt"'
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
"$GITR" "\$@"; rc=\$?
if [ \$rc = 0 ] && [ -e "$CUR/race" ] && printf '%s\n' "\$@" | grep -qx commit; then
  rm -f "$CUR/race"
  ( R=$CUR/racer; rm -rf "\$R"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "\$R" && $add && "$GITR" -C "\$R" add -A \\
    && "$GITR" -C "\$R" -c user.name=r -c user.email=r@r commit -qm race && "$GITR" -C "\$R" push -q origin "$BR" ) >/dev/null 2>&1
fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/race"
}
mk_judge_stub() {  # 판정 흐름 시험용 가짜 python3 — v1-judge 부름만 적고 MOCK_JR 로 끝 (0 · 1 이면 --json 에 표 · MOCK_EMPTY=1 이면 빈 표) · 그 밖 (원장 읽기) 은 진짜
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
case " \$* " in *" v1-judge "*) ;; *) exec "$PY3" "\$@";; esac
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
    both) "$GITR" -C "$C" add kb/open_items.md "$CARD" && G -C "$C" commit -q -m record;;
    oi_wt) "$GITR" -C "$C" add "$CARD" && G -C "$C" commit -q -m "card only";;
    card_wt) "$GITR" -C "$C" add kb/open_items.md && G -C "$C" commit -q -m "open_items only";;
  esac
}
GBN=(env GIT_AUTHOR_NAME=gbthv1 GIT_AUTHOR_EMAIL=gbthv1@localhost GIT_COMMITTER_NAME=gbthv1 GIT_COMMITTER_EMAIL=gbthv1@localhost)
mk_coll() {  # mk_coll <클론> [봉인 고치기 python 글] — 회수 꼴 폴더 (템플릿 봉인 · node.txt · done.txt · RAW_SHA256SUMS) 를 놓는다 (커밋 안 함)
  mkdir -p "$1/$DSTR"
  cp "$T/tmpl_job/out/v1_uma_energies.json" "$T/tmpl_job/out/v1_uma_energies.json.sha256" "$T/tmpl_job/done.txt" "$T/tmpl_job/node.txt" "$1/$DSTR/" || return 1
  if [ -n "${2:-}" ]; then seal_py "$1/$DSTR/v1_uma_energies.json" "$2" || return 1; fi
  ( cd "$1/$DSTR" && sha256sum done.txt node.txt v1_uma_energies.json v1_uma_energies.json.sha256 > RAW_SHA256SUMS )
}
mk_cloud() {  # mk_cloud <both | none | oi_wt | card_wt | wrong> [봉인 고치기 python 글] [push | local | untracked | other_author | extra_path | bad_raw] —
  #   회수 꼴 커밋 (gbthv1 · 부모 하나 · 회수 폴더만) 을 origin 에 push 한 뒤 클라우드 클론 (가지 위) + sha256 기록 (GM P2-b · 회수 커밋이 origin 가지의 조상) ·
  #   local = 클라우드 클론에서만 커밋 (push 안 함) · untracked = 커밋 안 함 · other_author = 이름이 gbthv1 이 아님 · extra_path = 회수 커밋이 다른 파일도 바꿈
  local C=$CUR/cloud P=$CUR/collector how=${3:-push}
  rm -rf "$C" "$P"
  if [ "$how" = push ] || [ "$how" = other_author ] || [ "$how" = extra_path ] || [ "$how" = bad_raw ]; then
    "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$P" && mk_coll "$P" "${2:-}" || return 1
    [ "$how" = extra_path ] && echo extra >> "$P/kb/open_items.md"
    [ "$how" = bad_raw ] && echo x >> "$P/$DSTR/done.txt"   # 회수 커밋 안의 파일이 그 커밋의 RAW_SHA256SUMS 와 다름 (j09)
    if [ "$how" = other_author ]; then "$GITR" -C "$P" add -A && G -C "$P" commit -q -m collect || return 1
    else "$GITR" -C "$P" add -A && "${GBN[@]}" "$GITR" -C "$P" commit -q -m collect || return 1; fi
    "$GITR" -C "$P" push -q origin "$BR" || return 1
  fi
  "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$C" || return 1
  if [ "$how" = local ] || [ "$how" = untracked ]; then mk_coll "$C" "${2:-}" || return 1; fi
  if [ "$how" = local ]; then "$GITR" -C "$C" add -A && "${GBN[@]}" "$GITR" -C "$C" commit -q -m collect || return 1; fi
  JSHA=$(sha256sum < "$C/$DSTR/v1_uma_energies.json" | cut -c1-64)
  case $1 in none) ;; wrong) JSHA=$(printf other | sha256sum | cut -c1-64); rec_sha "$C" "$JSHA" both;; *) rec_sha "$C" "$JSHA" "$1";; esac
}
set_ledger() {  # set_ledger <클론> <열쇠> <값 (JSON)> — 원장 기준_체크포인트 한 칸을 바꾼다 (작업 트리)
  "$PY3" -I - "$1/$LEDGER" "$2" "$3" <<'PY'
import json, sys
p, k, v = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
d = json.load(open(p, encoding="utf-8"))
d["기준_체크포인트"][k] = v
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY
}
JDATE=$(TZ=Asia/Seoul date +%Y_%m_%d)
OJ=${DSTR}_judge_$JDATE

# ───────────────────────────── 제출 블록 (§2) — ① 사본 · ② 판 받기 · ③ 핀 · ④ 실행기 검사 · ⑤ tmux
k01() { mk_case k01; push_origin adv o_adv; run_block "$SUB"; local id; id=$(rid)
  chk "k01 양성 (wt_gbth 새로 · origin 이 메인 클론보다 앞섬) — ✅ 시작했다 · 감시 줄 (ID 채움) · ⛔ 없음" started "$id"
  chk "k01 wt_gbth = origin 끝 (~/lldvar 에서 받고 worktree add) · ~/lldvar (표지 · HEAD · 파일) · 메인 체크아웃 그대로" eval 'wt_at "$(origin_sha)" && lldvar_intact && no_sess_refs'
  chk "k01 tmux 명령 하나 — HOME · PATH 를 박아 넘김 · 실행기 --run <ID> (서버 환경을 안 씀)" tmux_cmd_is "$CUR/home" "$id"
  chk "k01 ④ CPU 결박 탐침 (GL R11) — 한 번 (--check 만 · --run 은 안 부름) · 받은 판의 tools/wad · 원장 CK · CUDA_VISIBLE_DEVICES 빔 · 화면 줄" eval '[ "$(cat "$CUR/mock/bind_calls")" = "$CUR/home/work/wt_gbth/tools/wad|$CK||5" ] &&
    has "  결박   CPU 실물 make_calc_bound 1 회 (모델만 · 에너지 평가 없음 · 41 초) · 체크포인트 ${CK:0:16}… = 원장 · fairchem 2.21.0"'
  chk "k01 실행기 (가짜 tmux · 서버 환경 위에 넘긴 HOME · PATH) — RC 0 · 봉인 · STOPPED 없음" eval 'wait_session && run_ok "$id"'; }
k02() { mk_case k02 wt; push_origin adv o_adv; run_block "$SUB"; local id; id=$(rid)
  chk "k02 양성 (있는 깨끗한 wt_gbth · origin 이 앞섬) — 그 worktree 안에서 받아 origin 끝으로 · 시작 · RC 0" eval 'started "$id" && wt_at "$(origin_sha)" && lldvar_intact && no_sess_refs && wait_session && run_ok "$id"'; }
k03() { mk_case k03 wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); echo scratch > "$CUR/home/work/wt_gbth/scratch.txt"; push_origin adv o_adv; run_block "$SUB"
  chk "k03 음성 (wt_gbth 에 추적 안 된 파일) — ② 멈춤 · tmux 0 · 파일 · 판 그대로" eval 'sub_stop "②" && has "커밋 안 된 변경" && [ -f "$CUR/home/work/wt_gbth/scratch.txt" ] && wt_at "$h0" && lldvar_intact'; }
k04() { mk_case k04; "$GITR" --git-dir="$CUR/origin.git" branch -q -m "$BR" other-br; run_block "$SUB"
  chk "k04 음성 (origin 에 판 없음) — ② 멈춤 · wt_gbth 안 만듦" eval 'sub_stop "②" && [ ! -e "$CUR/home/work/wt_gbth" ] && lldvar_intact'; }
k05() { mk_case k05; push_origin inp_sums o_inp_sums; run_block "$SUB"
  chk "k05 음성 (origin 입력 + SHA256SUMS 같이 바뀜) — ③ 멈춤 '입력 sha256 ≠ 핀'" eval 'sub_stop "③" && has "1 단계 입력 sha256 ≠ 핀"'; }
k06() { mk_case k06; push_origin inp_only o_inp_only; run_block "$SUB"
  chk "k06 음성 (origin .in 만 바뀜) — ③ 멈춤" eval 'sub_stop "③" && has "1 단계 입력 sha256 ≠ 핀"'; }
k07() { mk_case k07; push_origin runner o_runner; run_block "$SUB"
  chk "k07 음성 (실행기 바뀜) — ③ 멈춤 '코드 ≠ 핀'" eval 'sub_stop "③" && has "실행기 · 드라이버 · 모듈 sha256 ≠ 핀"'; }
k08() { mk_case k08; push_origin slab o_slab; run_block "$SUB"
  chk "k08 음성 (드라이버가 읽는 se_sym_slab.py 바뀜 · GK 목록 밖 모듈) — ③ 멈춤" eval 'sub_stop "③" && has "실행기 · 드라이버 · 모듈 sha256 ≠ 핀"'; }
k09() { mk_case k09; rm -rf "$CUR/home/lldvar"; run_block "$SUB"
  chk "k09 음성 (~/lldvar 없음) — ② 멈춤 '~/lldvar 가 git worktree 가 아니다' · wt_gbth 안 만듦" eval 'sub_stop "②" && has "⛔ ~/lldvar 가 git worktree 가 아니다" && [ ! -e "$CUR/home/work/wt_gbth" ]'; }
k10() { mk_case k10; rm -rf "$CUR/home/lldvar"; mkdir -p "$CUR/home/lldvar"; echo x > "$CUR/home/lldvar/f"; run_block "$SUB"
  chk "k10 음성 (~/lldvar 가 그냥 폴더) — ② 멈춤 · 폴더 그대로" eval 'sub_stop "②" && has "⛔ ~/lldvar 가 git worktree 가 아니다" && [ -f "$CUR/home/lldvar/f" ]'; }
k10b() { mk_case k10b; mkdir -p "$CUR/home/work/wt_gbth"; echo keep > "$CUR/home/work/wt_gbth/keep.txt"; run_block "$SUB"
  chk "k10b 음성 (wt_gbth 가 그냥 폴더) — ② 멈춤 '지우지 않는다' · 폴더 그대로" eval 'sub_stop "②" && has "⛔ ~/work/wt_gbth 가 있는데 git worktree 가 아니다" && [ -f "$CUR/home/work/wt_gbth/keep.txt" ]'; }
k10c() { mk_case k10c; rm -rf "$CUR/home/lldvar"; mkdir -p "$CUR/home/lldvar"; "$GITR" init -q "$CUR/home"; run_block "$SUB"
  chk "k10c 음성 (홈 자체가 git 저장소 · ~/lldvar 는 그 안 그냥 폴더 — git 은 되지만 뿌리가 다르다) — ② 멈춤" eval 'sub_stop "②" && has "⛔ ~/lldvar 가 git worktree 가 아니다"'; }
k10d() { mk_case k10d; mkdir -p "$CUR/home/work/wt_gbth"; echo keep > "$CUR/home/work/wt_gbth/keep.txt"; "$GITR" init -q "$CUR/home"; run_block "$SUB"
  chk "k10d 음성 (홈 자체가 git 저장소 · wt_gbth 는 그 안 그냥 폴더) — ② 멈춤 · 홈 저장소를 안 건드림" eval 'sub_stop "②" && has "⛔ ~/work/wt_gbth 가 있는데 git worktree 가 아니다" && ! "$GITR" -C "$CUR/home" rev-parse -q --verify HEAD > /dev/null'; }
k11() { mk_case k11 wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv; : > "$CUR/mock/tmux_s_gbthv1"; run_block "$SUB"
  chk "k11 음성 (tmux 세션 gbthv1 있음) — ① 멈춤 · wt_gbth 안 옮김 (판 받기 전에)" eval 'sub_stop "①" && has "⛔ tmux 세션 gbthv1 이 이미 있다" && wt_at "$h0"'; }
k11b() { mk_case k11b; : > "$CUR/mock/tmux_s_gbthv1x"; run_block "$SUB"; local id; id=$(rid)
  chk "k11b 양성 (다른 이름 세션 gbthv1x 만 있음 — 이름 정확히 =gbthv1) — 시작 · RC 0" eval 'started "$id" && wait_session && run_ok "$id"'; }
k12() { mk_case k12 wt; local h0 d; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv
  d=$CUR/home/work/runs/gbthv1_20000101_000000; mkdir -p "$d/out"; echo '{}' > "$d/out/v1_uma_energies.json"; echo "RC=0 " > "$d/done.txt"; run_block "$SUB"
  chk "k12 음성 (봉인된 gbthv1 폴더 있음 — 봉인은 한 번) — ① 멈춤 · wt_gbth 안 옮김" eval 'sub_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 이미 있다" && wt_at "$h0"'; }
k13() { mk_case k13 wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv; mkdir -p "$CUR/home/work/runs/gbthv1_20000101_000000"; run_block "$SUB"
  chk "k13 음성 (done.txt 없는 gbthv1 폴더 — 도는 중이거나 끊김) — ① 멈춤 · 폴더 ~ · wt_gbth 안 옮김" eval 'sub_stop "①" && has "⛔ 끝나지 않은 gbthv1 폴더가 있다 (~/work/runs/gbthv1_20000101_000000)" && ! has "$CUR/home" && wt_at "$h0"'; }
k13b() { mk_case k13b wt; local h0 d; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv; d=$CUR/home/work/runs/gbthv1_20000101_000000; mkdir -p "$d"; : > "$d/done.txt"; run_block "$SUB"
  chk "k13b 음성 (done.txt 가 빈 gbthv1 폴더 — 쓰다 끊김 · agy C-P3-4) — ① 멈춤 · wt_gbth 안 옮김" eval 'sub_stop "①" && has "⛔ 끝나지 않은 gbthv1 폴더가 있다 (~/work/runs/gbthv1_20000101_000000)" && wt_at "$h0"'; }
k14() { mk_case k14; local d=$CUR/home/work/runs/gbthv1_20000101_000000; mkdir -p "$d"; echo "STOP: 검사 거부" > "$d/STOPPED.txt"; echo "RC=2 WALL_S=1" > "$d/done.txt"; run_block "$SUB"; local id; id=$(rid)
  chk "k14 양성 (봉인 없이 멈춘 폴더 (done.txt) 는 막지 않음 — 다시 내도 됨) — 새 폴더 · RC 0 · 옛 폴더 그대로" eval 'started "$id" && wait_session && run_ok "$id" && [ -f "$d/STOPPED.txt" ]'; }
# ④ 실행기 검사 (블록이 부르는 --check) — 판 다섯 · 체크포인트 · GPU · 사본 · 홈
v_set() { sed -i "s/^$1=.*/$1=$2/" "$CUR/mock/versions"; }
k15() { mk_case k15; v_set fairchem-core 2.21.1; run_block "$SUB"
  chk "k15 음성 (fairchem-core 2.21.1) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ fairchem-core 2.21.1 ≠ 2.21.0"'; }
k16() { mk_case k16; v_set torch 2.8.1+cu128; run_block "$SUB"
  chk "k16 음성 (torch 2.8.1+cu128) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ torch 2.8.1+cu128 ≠ 2.8.0"'; }
k17() { mk_case k17; v_set python 3.11.14; run_block "$SUB"
  chk "k17 음성 (python 3.11.14) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ python 3.11.14 ≠ 3.11.15"'; }
k18() { mk_case k18; sed -i '/^numpy=/d' "$CUR/mock/versions"; run_block "$SUB"
  chk "k18 음성 (numpy 판 줄 없음) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ numpy 판을 못 읽었다"'; }
k19() { mk_case k19; v_set ase 3.30.0; run_block "$SUB"
  chk "k19 음성 (ase 3.30.0) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ ase 3.30.0 ≠ 3.29.0"'; }
k20() { mk_case k20; echo 1 > "$CUR/mock/probe_rc"; run_block "$SUB"
  chk "k20 음성 (uma env 가져오기 실패) — ④ 멈춤" eval 'sub_stop "④" && has "uma env 가져오기 실패"'; }
k21() { mk_case k21; v_set cuda 0; run_block "$SUB"
  chk "k21 음성 (CUDA 안 보임) — ④ 멈춤" eval 'sub_stop "④" && has "CUDA 를 못 본다"'; }
k22() { mk_case k22; rm "$CUR/home/apps/miniforge3/envs/uma/bin/python"; run_block "$SUB"
  chk "k22 음성 (uma python 없음) — ④ 멈춤" eval 'sub_stop "④" && has "uma python 이 없다"'; }
k23() { mk_case k23; echo 0000 > "$CUR/mock/ck_sha"; run_block "$SUB"
  chk "k23 음성 (체크포인트 sha256 ≠ 원장) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ 체크포인트 sha256 0000"'; }
k24() { mk_case k24; mkdir -p "$CUR/home/.cache/huggingface/hub/models--x/snapshots/s1"; : > "$CUR/home/.cache/huggingface/hub/models--x/snapshots/s1/uma-s-1p1.pt"; run_block "$SUB"
  chk "k24 음성 (체크포인트 둘 — fairchem · huggingface 캐시) — ④ 멈춤 '에 2 개'" eval 'sub_stop "④" && has "에 2 개"'; }
k25() { mk_case k25; rm -rf "$CUR/home/.cache/fairchem"; run_block "$SUB"
  chk "k25 음성 (체크포인트 없음 — 받지 않는다) — ④ 멈춤 '에 0 개'" eval 'sub_stop "④" && has "에 0 개"'; }
k26() { mk_case k26; local b=$CUR/home/.cache/fairchem/models--facebook--UMA/blobs/b0; rm "$b"; truncate -s 1000 "$b"; run_block "$SUB"
  chk "k26 음성 (체크포인트 크기 ≠ 원장) — ④ 멈춤" eval 'sub_stop "④" && has "체크포인트 크기 1000 B"'; }
k27() { mk_case k27; truncate -s "$CK_BYTES" "$CUR/outside_blob"
  ln -sfn "$CUR/outside_blob" "$CUR/home/.cache/fairchem/models--facebook--UMA/snapshots/r0/checkpoints/uma-s-1p1.pt"; run_block "$SUB"
  chk "k27 음성 (체크포인트 실제 경로가 홈 밖) — ④ 멈춤" eval 'sub_stop "④" && has "홈 밖"'; }
k28() { mk_case k28; rm "$CUR/home/.cache/fairchem/models--facebook--UMA/blobs/b0"; run_block "$SUB"
  chk "k28 음성 (체크포인트 링크 깨짐) — ④ 멈춤" eval 'sub_stop "④" && has "깨진 링크이거나"'; }
k29() { mk_case k29; echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$CUR/mock/gpu"; run_block "$SUB"
  chk "k29 음성 (GPU 카드 합계 9,000 MiB > 8,000) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ 다른 계산이 이 GPU 를 쓰고 있다"'; }
k30() { mk_case k30; echo "4242, 1024" > "$CUR/mock/apps"; run_block "$SUB"
  chk "k30 음성 (남의 계산 프로세스 1,024 MiB) — ④ 멈춤" eval 'sub_stop "④" && has "넘는 프로세스 1"'; }
k31() { mk_case k31; echo "4242, [N/A]" > "$CUR/mock/apps"; run_block "$SUB"
  chk "k31 음성 (계산 프로세스 메모리 모름 [N/A]) — ④ 멈춤" eval 'sub_stop "④" && has "메모리 모름 1"'; }
k32() { mk_case k32; printf '0, NVIDIA GeForce RTX 3090, 10, 24576\n1, NVIDIA GeForce RTX 3090, 10, 24576\n' > "$CUR/mock/gpu"; run_block "$SUB"
  chk "k32 음성 (보이는 GPU 2 장) — ④ 멈춤" eval 'sub_stop "④" && has "보이는 GPU 2 장"'; }
k33() { mk_case k33; touch "$CUR/mock/smi_fail"; run_block "$SUB"
  chk "k33 음성 (nvidia-smi 실패) — ④ 멈춤" eval 'sub_stop "④" && has "nvidia-smi 실패"'; }
k34() { mk_case k34; echo "0, NVIDIA A100-SXM4-40GB, 10, 40960" > "$CUR/mock/gpu"; run_block "$SUB"
  chk "k34 음성 (3090 아님) — ④ 멈춤" eval 'sub_stop "④" && has "RTX 3090 이 아니다"'; }
k35() { mk_case k35; "$PY3" -c 'import time; time.sleep(60)' "$CUR/kbin/gb_theta_uma.py" v1-run --out "$CUR/home/work/runs/gbthv1_19990101_000000/out" > /dev/null 2>&1 &
  local dp=$!; sleep 0.3; run_block "$SUB"; kill "$dp" 2>/dev/null; wait "$dp" 2>/dev/null
  chk "k35 음성 (θ V1 드라이버가 이미 돈다 — 다른 사본) — ④ 멈춤" eval 'sub_stop "④" && has "θ V1 드라이버가 이미 돈다"'; }
k36() { mk_case k36; bash "$CUR/kbin/run_gb_theta_uma_kgy.sh" --run 19990101_000001 > /dev/null 2>&1 &
  local dp=$!; sleep 0.3; run_block "$SUB"; kill "$dp" 2>/dev/null; wait "$dp" 2>/dev/null
  chk "k36 음성 (다른 θ V1 실행기가 돈다 — 두 번째 사본) — ④ 멈춤" eval 'sub_stop "④" && has "다른 θ V1 실행기가 돈다"'; }
k37() { mk_case k37; relink_home; run_block "$SUB"
  chk "k37 음성 (홈이 링크 · 원래 셸 = 논리 HOME) — ④ 멈춤 '홈이 링크다' · 실제 경로 안 찍음" eval 'sub_stop "④" && has "⛔ 홈이 링크다" && ! has "$CUR/realhome"'; }
k38() { mk_case k38; mkdir -p "$CUR/elsewhere/runs" && ln -s "$CUR/elsewhere/runs" "$CUR/home/work/runs"; run_block "$SUB"
  chk "k38 음성 (~/work/runs 가 링크) — ④ 멈춤" eval 'sub_stop "④" && has "~/work/runs 의 실제 경로"'; }
# ⑤ tmux — 띄우지 못함 · 띄웠는데 실행기가 폴더를 못 만듦 → 종료 11 (시작 여부 미확인 · 다시 내지 않음)
k39() { mk_case k39; touch "$CUR/mock/tmux_fail"; run_block "$SUB"
  chk "k39 음성 (tmux new-session 실패) — ⑤ 멈춤 · '시작 여부 미확인' (시작 안 함 단정 금지) · 런 폴더 없음" eval '[ "$LAST_RC" -ne 0 ] && last_stage "⑤" && has "⛔ tmux 세션을 못 띄웠다 — 시작 여부 미확인" &&
    has "(시작 여부 미확인 · 감시 화면을 먼저 · 다시 내지 않는다)" && ! has "(시작 안 함)" && ! has "✅" && no_runs'; }
k40() { mk_case k40; touch "$CUR/mock/tmux_norun"; run_block "$SUB"
  chk "k40 음성 (tmux 는 떴는데 30 초 안에 run.pid 없음) — ⑤ 멈춤 · '시작 여부 미확인' · ✅ 없음" eval '[ "$LAST_RC" -ne 0 ] && last_stage "⑤" && has "⛔ 30 초 안에 실행기가 계산 폴더를 못 만들었다" &&
    has "(시작 여부 미확인 · 감시 화면을 먼저 · 다시 내지 않는다)" && ! has "(시작 안 함)" && ! has "✅" && [ "$(ntmux)" = 1 ]'; }

# ④ CPU 결박 탐침 (GL R11 · Codex B7) — 실행기 --check 가 앞 검사 뒤에 부른다
k41() { mk_case k41; printf 'bind_why=Refuse: UMA 체크포인트 실제 로드 검증 충돌 — 보조 파일\n' > "$CUR/mock/bind"; echo 3 > "$CUR/mock/bind_rc"; run_block "$SUB"
  chk "k41 음성 (결박 탐침 거부 · 종료 3) — ④ 멈춤 '결박 탐침 못 넘음 (종료 3)' · 까닭 한 줄" eval 'sub_stop "④" && has "⛔ 결박 탐침 못 넘음 (종료 3) — Refuse: UMA 체크포인트 실제 로드 검증 충돌"'; }
k42() { mk_case k42; sed -i 's/^bind_weights_match=.*/bind_weights_match=False/' "$CUR/mock/bind"; run_block "$SUB"
  chk "k42 음성 (결박 탐침 종료 0 인데 weights_match 줄이 False) — ④ 멈춤" eval 'sub_stop "④" && has "⛔ 결박 탐침 못 넘음 (종료 0)"'; }

# ───────────────────────────── 끝-끝: 제출 → 가짜 tmux 안 실제 실행기 (LJ) → 감시 (도는 중 · 끝) → 회수 → 판정 (진짜 v1-judge)
e01() { mk_case e01; run_block "$SUB"; local id J S wl wc MIDID=20261216_101500 MID KP
  id=$(rid)
  chk "e01 ① 제출 블록 — ✅ 시작했다 · 감시 줄 · tmux 명령 (HOME · PATH 박음)" eval 'started "$id" && tmux_cmd_is "$CUR/home" "$id"'
  wait_session; J=$(jdir "$id")
  chk "e01 ② 실행기 (가짜 tmux · 서버 환경 위에 블록이 넘긴 HOME · PATH) — RC 0 · 봉인 + 옆 .sha256 · 판 · 실행기 sha256 · 우리 GPU 표본" eval 'run_ok "$id" && [ -s "$J/gpu_ours.csv" ] &&
    grep -qx "실행기 sha256 $(sha256sum < "$CUR/home/work/wt_gbth/$RUNNER" | cut -c1-64)" "$J/node.txt" && grep -qx "python 3.11.15 · torch 2.8.0+cu128 · fairchem-core 2.21.0 · ase 3.29.0 · numpy 2.4.6" "$J/node.txt" &&
    grep -qx "기계   공유 RTX 3090 한 장 (Slurm 없음 · tmux gbthv1)" "$J/node.txt" && ! grep -rqw "$TUSER" "$J" --exclude-dir=in --exclude-dir=code &&
    grep -qx "코드 사본 sha256 목록 $PCT (블록 핀 · 시작 직전 다시 대조)" "$J/node.txt"'
  S=$(cut -c1-64 "$J/out/v1_uma_energies.json.sha256")
  wl=$(grep -a "✅ 시작했다" "$CUR/out.txt" | sed -E 's/^.*감시: //'); wc=$(sed -E "s/^watch -n 30 '(.*)'\$/\1/" <<< "$wl")
  # 도는 중 꼴 — 끝난 폴더를 다른 ID 로 복사 · done.txt 지움 · 그 ID 의 가짜 실행기 (이름 · 인자만) · tmux 세션 표지
  MID=$(jdir "$MIDID"); cp -a "$J" "$MID"; rm -f "$MID/done.txt"
  bash "$CUR/kbin/run_gb_theta_uma_kgy.sh" --run "$MIDID" > /dev/null 2>&1 & KP=$!
  echo "$KP" > "$MID/run.pid"; : > "$CUR/mock/tmux_s_gbthv1"
  run_watch "${wc/$id/$MIDID}" "$CUR/watch_mid.txt"
  { kill "$KP"; wait "$KP"; } 2>/dev/null; rm -f "$CUR/mock/tmux_s_gbthv1"; rm -rf "$MID"
  chk "e01 ③ 감시 (도는 중 꼴) — 머리 · tmux 있음 · 실행기 살아 있음 · 진행 · 카드/우리 GPU 지금 · 판정 · ⚠ 없음 · 경로 ~ · 값 없음" eval '
    w=$CUR/watch_mid.txt; grep -q "^══ θ V1 (kgy) · " "$w" && grep -q "^tmux   gbthv1 있음 · 런 $MIDID · 실행기 살아 있음 (PID $KP · 경과 0:00:" "$w" &&
    grep -qx "폴더   ~/work/runs/gbthv1_$MIDID" "$w" && grep -q "^진행   V1 단일점 · 15/15 · " "$w" &&
    grep -qE "^GPU    카드 지금 3\.7 GB · 최대 3\.7 GB / 24 · 우리 지금 1\.5 GB · 최대 1\.5 GB$" "$w" &&
    ! grep -q "^판정" "$w" && ! grep -q "⚠" "$w" && ! grep -q "Slurm" "$w" && ! grep -qF "$T" "$w" && ! grep -qE "[0-9]\.[0-9]{3,}" "$w"'
  run_watch "$wc" "$CUR/watch_end.txt"
  chk "e01 ③ 감시 (끝 · 블록이 찍은 watch 줄 그대로) — tmux 없음 · 실행기 없음 · 폴더 ~ · 단계 · 탐침 · GPU 최대 · 끝 RC=0 · 판정 ✓ + V1 문턱 (드라이버 상수) · 경로 · 값 없음" eval '
    w=$CUR/watch_end.txt; grep -q "^══ θ V1 (kgy) · " "$w" && grep -qx "tmux   gbthv1 없음 · 런 $id · 실행기 없음" "$w" &&
    grep -qx "폴더   ~/work/runs/gbthv1_$id" "$w" && grep -q "^단계   V1 단일점\[끝\] 봉인\[끝\]" "$w" && grep -q "^개수   탐침 2/2 = 주 점 기하" "$w" &&
    grep -qx "GPU    카드 최대 3.7 GB / 24 · 우리 최대 1.5 GB" "$w" && grep -q "^끝     RC=0 WALL_S=" "$w" &&
    grep -qF "판정   V1 봉인 ✓ · 단일점 15/15 · sha256 ${S:0:16}… · 게이트 (V1 ① |ΔW(δ 10)| ≤ 0.05 · ② RMSE 15 점 ≤ 0.05 J/m²) 는 v1-judge 로 (회수 뒤 클라우드" "$w" &&
    ! grep -q "⚠" "$w" && ! grep -qF "$T" "$w" && ! grep -qE "[0-9]\.[0-9]{3,}" "$w"'
  [ -n "${SCREENS:-}" ] && mkdir -p "$SCREENS" && cp "$CUR/watch_mid.txt" "$CUR/watch_end.txt" "$SCREENS/"
  run_block "$FET"
  chk "e01 ④ 회수 블록 — push · 새 커밋 1 · 파일 13 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0 · 커밋 이름 · 공동 작성 줄" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$J" && lldvar_intact && ! has "$CUR/home"'
  rm -rf "$CUR/cloud"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$CUR/cloud" && rec_sha "$CUR/cloud" "$S" both
  run_cloud "$JUD" ID="$id" SHA="$S"
  chk "e01 ⑤ 판정 블록 (진짜 v1-judge · sha256 기록 커밋 뒤) — 원장 체크포인트 대조 통과 → LJ 봉인 거부 (종료 2) · ③ 멈춤 · 게이트 표 폴더 안 남김" eval '
    jud_stop "③" && has "== ③ v1-judge" && has "UMA 봉인만 판정한다" && has "⛔ v1-judge 종료 2"'; }
# 홈이 링크인 기계 — 원래 셸은 ④ 에서 멈추고, 같은 블록을 실제 경로 셸 (HOME="$(cd ~ && pwd -P)") 에서
e02() { mk_case e02; relink_home; run_block "$SUB"
  chk "e02 ① 홈이 링크 · 원래 셸 — ④ 멈춤 '홈이 링크다' · 실제 경로 안 찍음 · tmux 안 띄움" eval 'sub_stop "④" && has "⛔ 홈이 링크다" && ! has "$CUR/realhome"'
  run_block "$SUB" HOME="$CUR/realhome"; local id J; id=$(rid)
  chk "e02 ② 같은 블록 (안 고침) 을 실제 경로 셸에서 — ✅ · tmux 명령의 HOME = 실제 경로" eval 'started "$id" && tmux_cmd_is "$CUR/realhome" "$id"'
  wait_session; J=$CUR/realhome/work/runs/gbthv1_$id
  chk "e02 ③ 실행기 — RC 0 · 봉인 안 경로는 ~ 만 (실제 · 논리 홈 글자 0)" eval 'run_ok "$id" && ! grep -qF "$T" "$J/out/v1_uma_energies.json" && grep -qF "\"~/work/runs/gbthv1_$id/" "$J/out/v1_uma_energies.json"'
  run_watch "bash \$HOME/work/wt_gbth/$WATCH --kgy $id" "$CUR/watch_l.txt"
  run_watch "bash \$HOME/work/wt_gbth/$WATCH --kgy $id" "$CUR/watch_p.txt" HOME="$CUR/realhome"
  chk "e02 ④ 감시 (원래 셸 · 실제 경로 셸 둘 다) — 폴더 ~ · 판정 ✓ · 홈 글자 0" eval 'for w in "$CUR/watch_l.txt" "$CUR/watch_p.txt"; do
    grep -qx "폴더   ~/work/runs/gbthv1_$id" "$w" && grep -q "^판정   V1 봉인 ✓ · 단일점 15/15" "$w" && ! grep -qF "$T" "$w" || exit 1; done'
  run_block "$FET"
  chk "e02 ⑤ 회수 블록 (원래 셸 · 논리 HOME) — push · 파일 13 · 실제 경로도 ~ · 누출 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$J" &&
    ! grep -rqF realhome "$CUR/verify/db/raw/dem_req03_gb_theta_v1_kgy_$id" && ! has "$CUR/home" && ! has "$CUR/realhome"'; }
# GPU 문턱 — 블록 ④ 뒤 · 실행기 검사 때 바쁨 (e03) · 드라이버 시작 직전에 바쁨 (e04)
e03() { mk_case e03; echo 1 > "$CUR/mock/busy_after"; run_block "$SUB"; local id id2 J
  id=$(rid); wait_session; J=$(jdir "$id")
  chk "e03 ① 블록 ④ (GPU 빔) 뒤 실행기 검사에서 GPU 바쁨 — ✅ (run.pid) 뒤 STOPPED '검사 거부' · RC=2 · 드라이버 안 띄움" eval 'started "$id" &&
    grep -q "검사 거부 — ⛔ 다른 계산이 이 GPU" "$J/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$J/done.txt" && [ ! -e "$J/driver.pid" ]'
  run_watch "bash \$HOME/work/wt_gbth/$WATCH --kgy $id" "$CUR/watch_s.txt"
  chk "e03 ② 감시 — ⚠ 멈춤 · 드라이버 시작 전 · 판정 봉인 없음 · 끊김 경고 없음" eval 'w=$CUR/watch_s.txt; grep -q "^⚠ 멈춤 STOP: 검사 거부 — ⛔ 다른 계산이" "$w" &&
    grep -q "^단계   드라이버 시작 전" "$w" && grep -q "^판정   봉인 없음 — 드라이버가 시작 전에 멈췄다" "$w" && ! grep -q "실행기가 없는데" "$w"'
  run_block "$FET"
  chk "e03 ③ 회수 블록 — 봉인 없음 → ① 멈춤 '하나가 아니다' · push 안 함" eval 'fet_stop "①" && has "봉인된 gbthv1 폴더가 하나가 아니다"'
  rm -f "$CUR/mock/busy_after" "$CUR/mock/qcount"; sleep 1; run_block "$SUB"; id2=$(rid)
  chk "e03 ④ GPU 가 빈 뒤 같은 블록 다시 — 멈춘 폴더는 막지 않음 · 새 ID · RC 0" eval 'started "$id2" && [ "$id2" != "$id" ] && wait_session && run_ok "$id2"'
  run_block "$FET"
  chk "e03 ⑤ 회수 — 봉인된 폴더 하나 (멈춘 폴더는 둠) · push · 파일 13" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$(jdir "$id2")" && [ -f "$J/STOPPED.txt" ]'; }
e04() { mk_case e04; echo 2 > "$CUR/mock/busy_after"; run_block "$SUB"; local id J; id=$(rid); wait_session; J=$(jdir "$id")
  chk "e04 시작 직전 GPU 문턱 (블록 ④ · 실행기 검사는 빔 · 드라이버 직전 바쁨) — STOPPED 'GPU 문턱 — 시작 직전' · PREFLIGHT_RC=0 DRIVER_RC=- · 드라이버 안 띄움" eval 'started "$id" &&
    grep -q "GPU 문턱 — 시작 직전" "$J/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$J/done.txt" && [ ! -e "$J/driver.pid" ] && grep -q "— 시작 직전 GPU 다시" "$J/gates.txt"'; }

# ───────────────────────────── 회수 블록 (§4)
f01() { mk_case f01 wt; put_job; run_block "$FET"
  chk "f01 양성 — push · 새 커밋 1 · 파일 13 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0 · 커밋 이름 · 공동 작성 줄" eval '[ "$LAST_RC" = 0 ] && verify_pushed'
  chk "f01 화면 (런 줄 ~ · 홈 경로 없음) · ~/lldvar · 메인 그대로" eval 'has "런 $JID · ~/work/runs/gbthv1_$JID" && ! has "$CUR/home" && lldvar_intact'; }
f02() { mk_case f02 wt; put_job; : > "$CUR/mock/tmux_s_gbthv1"; run_block "$FET"
  chk "f02 음성 (tmux gbthv1 아직 있음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ tmux gbthv1 이 아직 있다"'; }
f02b() { mk_case f02b wt; put_job; : > "$CUR/mock/tmux_s_gbthv1x"; run_block "$FET"
  chk "f02b 양성 (다른 이름 세션 gbthv1x — 이름 정확히) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f03() { mk_case f03 wt; put_job; bash "$CUR/kbin/run_gb_theta_uma_kgy.sh" --run "$JID" > /dev/null 2>&1 & local p=$!; echo "$p" > "$(jdir)/run.pid"; run_block "$FET"; { kill "$p"; wait "$p"; } 2>/dev/null
  chk "f03 음성 (run.pid 의 실행기 (--run 이 ID) 가 아직 돈다) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 실행기 (PID $p) 가 아직 돈다"'; }
f03b() { mk_case f03b wt; put_job; sleep 60 & local p=$!; echo "$p" > "$(jdir)/run.pid"; run_block "$FET"; { kill "$p"; wait "$p"; } 2>/dev/null
  chk "f03b 양성 (run.pid 의 PID 가 살아 있지만 남의 프로세스 — PID 재사용) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f04() { mk_case f04 wt; put_job; echo "STOP: x" > "$(jdir)/STOPPED.txt"; run_block "$FET"
  chk "f04 음성 (STOPPED.txt 있음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ STOPPED.txt 가 있다"'; }
f05() { mk_case f05 wt; put_job; sed -i 's/^RC=0 /RC=4 /' "$(jdir)/done.txt"; run_block "$FET"
  chk "f05 음성 (done.txt RC=4) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 RC=0 이 아니다"'; }
f06() { mk_case f06 wt; put_job; printf '%064d  v1_uma_energies.json\n' 0 > "$(jdir)/out/v1_uma_energies.json.sha256"; run_block "$FET"
  chk "f06 음성 (봉인 ≠ 옆 .sha256) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 sha256 ≠ 옆 .sha256"'; }
f07() { mk_case f07 wt; put_job; sed -i 's/^sealed_sha256=.*/sealed_sha256=0000/' "$(jdir)/out/progress.txt"; run_block "$FET"
  chk "f07 음성 (progress.txt sealed_sha256 이 이 봉인이 아님) — ① 멈춤" eval 'fet_stop "①" && has "⛔ progress.txt 가 이 봉인을 가리키지 않는다"'; }
f08() { mk_case f08 wt; put_job; sed -i '/^verdict=/d' "$(jdir)/out/progress.txt"; run_block "$FET"
  chk "f08 음성 (progress.txt 에 'verdict=봉인 끝' 없음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ progress.txt 가 이 봉인을 가리키지 않는다"'; }
f09() { mk_case f09 wt; put_job; echo '! x' >> "$(jdir)/in/01_d00p00.in"; run_block "$FET"
  chk "f09 음성 (런 in/ 사본 바뀜) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 런의 입력 사본 ≠ 핀"'; }
f10() { mk_case f10 wt; put_job; sed -i "s/ · 드라이버 sha256 ${DRV_SHA:0:8}/ · 드라이버 sha256 00000000/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f10 음성 (node.txt 드라이버 sha256 ≠ 핀) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256"'; }
f11() { mk_case f11 wt; put_job; sed -i "s/^실행기 sha256 ${RUN_SHA:0:8}/실행기 sha256 00000000/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f11 음성 (node.txt 실행기 sha256 ≠ 핀) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256"'; }
f12() { mk_case f12 wt; put_job; sed -i 's/^MODE=v1-run /MODE=sweep /' "$(jdir)/node.txt"; run_block "$FET"
  chk "f12 음성 (node.txt MODE ≠ v1-run) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256 (또는 MODE)"'; }
f13() { mk_case f13 wt; put_job; reseal "s/\"driver_sha256\": \"${DRV_SHA:0:8}/\"driver_sha256\": \"00000000/g"; run_block "$FET"
  chk "f13 음성 (봉인의 드라이버 sha256 ≠ 핀 · 옆 .sha256 · progress 는 맞춤) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (최상위 driver_sha256)"'; }
f14() { mk_case f14 wt; put_job; reseal "s/\"checkpoint_sha256\": \"${CK:0:8}/\"checkpoint_sha256\": \"00000000/g"; run_block "$FET"
  chk "f14 음성 (봉인의 calc.checkpoint_sha256 만 ≠ 원장) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint_sha256)"'; }
f15() { mk_case f15 wt; put_job; reseal "s|\"path\": \"~/.cache/|\"path\": \"/srv/$TUSER/.cache/|"; run_block "$FET"
  chk "f15 음성 (봉인 안에 계정 이름) — ① 멈춤 · 봉인은 안 고침" eval 'fet_stop "①" && has "봉인은 고치지 않는다"'; }
f16() { mk_case f16 wt; put_job; reseal "s|\"path\": \"~/.cache/|\"path\": \"$CUR/home/.cache/|"; relink_home; echo "$CUR/realhome" > "$CUR/mock/pw_home"; run_block "$FET"
  chk "f16 음성 (홈이 링크 · 봉인 안에 \$HOME 글자 경로 — 실제 경로 검사로는 안 잡힘) — ① 멈춤" eval 'fet_stop "①" && has "봉인은 고치지 않는다"'; }
f17() { mk_case f17 wt; put_job; reseal "s|\"path\": \"~/.cache/|\"path\": \"$CUR/realhome/.cache/|"; relink_home; run_block "$FET"
  chk "f17 음성 (홈이 링크 · 봉인 안에 실제 경로) — ① 멈춤" eval 'fet_stop "①" && has "봉인은 고치지 않는다"'; }
f18() { mk_case f18 wt; put_job; rm "$(jdir)/out/v1_uma_energies.json"; run_block "$FET"
  chk "f18 음성 (봉인 없음 — 멈춘 런) — ① 멈춤 '하나가 아니다'" eval 'fet_stop "①" && has "봉인된 gbthv1 폴더가 하나가 아니다"'; }
f19() { mk_case f19 wt; put_job; put_job 20261216_093001; run_block "$FET"
  chk "f19 음성 (봉인된 gbthv1 폴더 둘) — ① 멈춤 '하나가 아니다'" eval 'fet_stop "①" && has "봉인된 gbthv1 폴더가 하나가 아니다"'; }
f20() { mk_case f20 wt; put_job; echo dirty > "$CUR/home/work/wt_gbth/scratch.txt"; run_block "$FET"
  chk "f20 음성 (wt_gbth 에 추적 안 된 파일) — ② 멈춤 · 파일 그대로" eval 'fet_stop "②" && has "커밋 안 된 변경" && [ -f "$CUR/home/work/wt_gbth/scratch.txt" ]'; }
f21() { mk_case f21; put_job; run_block "$FET"
  chk "f21 음성 (wt_gbth 없음) — ② 멈춤" eval 'fet_stop "②" && has "⛔ ~/work/wt_gbth 가 없거나"'; }
f22() { mk_case f22 wt; put_job; push_origin pre o_dst; BASE=$(origin_sha); run_block "$FET"
  chk "f22 음성 (목적 폴더가 origin 에 이미 있음) — ② 멈춤 · 덮지 않음" eval 'fet_stop "②" && has "이미 있다 — 덮지 않는다"'; }
f23() { mk_case f23 wt; put_job; echo "user $TUSER" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f23 음성 (실행 기록에 계정 이름) — ③ 멈춤 · 파일 이름 알림 · 커밋 안 함" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (node.txt"'; }
f24() { mk_case f24 wt; put_job; mk_race_git; run_block "$FET"
  chk "f24 양성 (commit 뒤 push 전에 origin 이 앞섬) — 받기 · rebase · push · 새 커밋 2" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2 && grep -qx race "$CUR/verify/kb/open_items.md"'; }
f25() { mk_case f25 wt; put_job; rm "$(jdir)/gpumem.csv" "$(jdir)/gpu_ours.csv" "$(jdir)/out/progress.json"; run_block "$FET"
  chk "f25 양성 (선택 기록 gpumem · gpu_ours · progress.json 없음) — push · 파일 10" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "RAW_SHA256SUMS chain.log done.txt gates.txt node.txt preflight.log progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 "'; }
f26() { mk_case f26 wt; put_job; rm "$(jdir)/preflight.log"; run_block "$FET"
  chk "f26 음성 (필수 기록 preflight.log 없음) — ① 멈춤 (사본 한 번 · GL R2)" eval 'fet_stop "①" && has "⛔ 파일 없음: preflight.log"'; }
f27() { mk_case f27 wt; put_job; echo "y $CUR/home/work/runs/gbthv1_$JID/out" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f27 양성 (실행 기록에 홈 절대 경로) — ~ 로 가림 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "y ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log"'; }
f28() { mk_case f28 wt; put_job; relink_home; echo "y $CUR/realhome/work/runs/gbthv1_$JID/out" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_block "$FET"
  chk "f28 양성 (홈이 링크 · 기록에 실제 경로) — 실제 경로도 ~ 로 가림 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "y ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" && ! grep -rqF realhome "$CUR/verify/$DSTR"'; }
f29() { mk_case f29 wt; put_job; mv "$(jdir)" "$CUR/home/work/runs/gbthv1_x1"; run_block "$FET"
  chk "f29 음성 (봉인된 폴더 이름이 ID 꼴이 아님) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 런 ID 를 못 읽었다"'; }

# ── GL 고침 (R2 · R3 · R4 · R16 · C-P3-4) — 사본 한 번 · 별칭 가림 · 누출 검사 · 올린 목록 · 커밋 이름 · 임시 폴더
f21b() { mk_case f21b; put_job; mkdir -p "$CUR/home/work/wt_gbth"; "$GITR" init -q "$CUR/home" && printf '*\n' > "$CUR/home/.git/info/exclude" && "$GITR" -C "$CUR/home" remote add origin "$CUR/origin.git"; run_block "$FET"
  chk "f21b 음성 (wt_gbth 가 홈 git 저장소 안 그냥 폴더 · 홈 저장소는 깨끗 · origin 있음 — agy C-P3-4) — ② 멈춤 · 홈 저장소를 안 옮김" eval 'fet_stop "②" && has "⛔ ~/work/wt_gbth 가 없거나 (git worktree 아님)" && ! "$GITR" -C "$CUR/home" rev-parse -q --verify HEAD > /dev/null'; }
f30() { mk_case f30 wt; put_job; local jd S0 h; jd=$(jdir); S0=$(sha256sum < "$jd/out/v1_uma_energies.json" | cut -c1-64)
  mkdir -p "$CUR/orig" "$CUR/swap" && cp -a "$jd" "$CUR/orig/" && cp "$jd/out/v1_uma_energies.json" "$jd/out/v1_uma_energies.json.sha256" "$jd/out/progress.txt" "$CUR/swap/" &&
    sed -i 's/"made_at": "/"made_at": "X/' "$CUR/swap/v1_uma_energies.json" && h=$(sha256sum < "$CUR/swap/v1_uma_energies.json" | cut -c1-64) && [ "$h" != "$S0" ] &&
    printf '%s  v1_uma_energies.json\n' "$h" > "$CUR/swap/v1_uma_energies.json.sha256" && sed -i "s/^sealed_sha256=.*/sealed_sha256=$h/" "$CUR/swap/progress.txt" || { echo "  (f30 준비 실패)"; }
  mk_git_hook fetch "cp -f '$CUR/swap/v1_uma_energies.json' '$CUR/swap/v1_uma_energies.json.sha256' '$CUR/swap/progress.txt' '$jd/out/'"
  run_block "$FET"
  chk "f30 양성 (② 받기 때 원본의 봉인 · 옆 .sha256 · progress 를 서로 맞춘 다른 짝으로 바꿈 — GL R2) — 검사한 사본 (원래 짝) 을 올린다 · 올린 progress = S1" eval '[ "$LAST_RC" = 0 ] && [ ! -e "$CUR/mock/hook_once" ] &&
    verify_pushed 1 "" "$CUR/orig/gbthv1_$JID" && grep -qx "sealed_sha256=$S0" "$CUR/verify/$DSTR/progress.txt"'; }
f31() { mk_case f31 wt; put_job; mkdir -p "$CUR/tmpd" "$CUR/precious" "$CUR/precious2"; echo keep > "$CUR/precious/k"; echo keep > "$CUR/precious2/k"
  run_block "trap 'echo USER_EXIT_TRAP' EXIT; TD=$CUR/precious
$FET
echo \"TD_AFTER=\$TD\"; TMP=$CUR/precious2" TMPDIR="$CUR/tmpd"
  chk "f31 양성 (GL R4 — 붙인 셸에 EXIT 덫 · TD 가 있고 · 블록 뒤 TMP 를 다른 폴더로) — push · 셸의 TD · EXIT 덫 그대로 · 그 폴더들 안 지움 · 임시 폴더 안 남음" eval 'verify_pushed && has "TD_AFTER=$CUR/precious" && has USER_EXIT_TRAP &&
    [ -f "$CUR/precious/k" ] && [ -f "$CUR/precious2/k" ] && [ -z "$(ls -A "$CUR/tmpd")" ]'; }
f31b() { mk_case f31b wt; put_job; echo "STOP: x" > "$(jdir)/STOPPED.txt"; mkdir -p "$CUR/tmpd" "$CUR/precious2"; echo keep > "$CUR/precious2/k"
  run_block "trap 'echo USER_EXIT_TRAP' EXIT
$FET
TMP=$CUR/precious2" TMPDIR="$CUR/tmpd"
  chk "f31b 음성 (GL R4 · 멈춤 길) — ① 멈춤 · 셸의 EXIT 덫 그대로 · 블록 뒤 TMP 폴더 안 지움 · 임시 폴더 안 남음" eval 'has "⛔ 멈췄다" && last_stage "①" && [ "$(origin_sha)" = "$BASE" ] && has USER_EXIT_TRAP &&
    [ -f "$CUR/precious2/k" ] && [ -z "$(ls -A "$CUR/tmpd")" ]'; }
f32() { mk_case f32 wt; put_job; echo "W cache /tmp/torchinductor_$TUSER/fx" >> "$(jdir)/run.log"; echo "owner ${TUSER^^}" >> "$(jdir)/gates.txt"; run_block "$FET"
  chk "f32 음성 (기록에 /tmp/torchinductor_<계정> (밑줄 경계) · 대문자 계정 — GL R3) — ③ 멈춤 '계정 이름 남음 (gates.txt run.log)' · 값 안 찍음" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (gates.txt run.log)" && ! has torchinductor'; }
f32b() { mk_case f32b wt; put_job; echo "W cache /tmp/torchinductor_$TUSER/fx" >> "$(jdir)/run.log"; run_block "$FET" USER=
  chk "f32b 음성 (셸에 USER 가 비었음 — id -un 으로 계정을 읽는다) — ③ 멈춤 '계정 이름 남음 (run.log)'" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (run.log)"'; }
f33() { mk_case f33 wt; put_job; echo "node synth-node-07 up" >> "$(jdir)/chain.log"; echo "fqdn SYNTH-NODE-07.lab.invalid" >> "$(jdir)/gates.txt"; run_block "$FET"
  chk "f33 음성 (기록에 호스트 짧은 이름 · 대문자 FQDN) — ③ 멈춤 '호스트 이름 남음 (chain.log gates.txt)' · 값 안 찍음" eval 'fet_stop "③" && has "⛔ 호스트 이름 남음 (chain.log gates.txt)" && ! grep -aqi "synth-node" "$CUR/out.txt"'; }
f34() { mk_case f34 wt; put_job; echo "bind 10.20.30.40:5000" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f34 음성 (기록에 IPv4 꼴 — hostname -I 밖 주소도) — ③ 멈춤 'IP 주소 남음 (run.log)' · 값 안 찍음" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)" && ! has 10.20.30.40'; }
f34b() { mk_case f34b wt; put_job; echo "peer [2001:db8::77]:22" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f34b 음성 (기록에 이 기계의 IPv6 주소 (hostname -I)) — ③ 멈춤 'IP 주소 남음 (node.txt)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (node.txt)"'; }
f35() { mk_case f35 wt; put_job; relink_home3; printf 'a %s/l1/a/work/runs/gbthv1_%s/out\nb %s/l2/b/work/x\nc %s/realhome/y\n' "$CUR" "$JID" "$CUR" "$CUR" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_block "$FET"
  chk "f35 양성 (홈이 3 단 링크 · 기록에 가운데 단 경로 둘 · 실제 경로 — GL R3) — 단마다 ~ 로 가림 · push · 홈 글자 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "a ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" &&
    grep -qx "b ~/work/x" "$CUR/verify/$DSTR/run.log" && grep -qx "c ~/y" "$CUR/verify/$DSTR/run.log" && ! has "$CUR/home" && ! has "$CUR/realhome" && ! has "$CUR/l1" && ! has "$CUR/l2"'; }
f36() { mk_case f36 wt; put_job; relink_home; echo "y $CUR/home/work/runs/gbthv1_$JID/out" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_block "$FET" HOME="$CUR/realhome"
  chk "f36 양성 (실제 경로 셸 (HOME = 실제 경로) · 기록에 논리 홈 경로 — getent passwd 의 홈으로 가림 · GL R3 대칭) — push · 홈 글자 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$CUR/realhome/work/runs/gbthv1_$JID" &&
    grep -qx "y ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" && ! has "$CUR/home" && ! has "$CUR/realhome"'; }
f37() { mk_case f37 wt; put_job; mk_py_scan_fail dir; run_block "$FET"
  chk "f37 음성 (③ 누출 검사 도구가 오류 · 종료 2 — '없음' 으로 안 읽는다) — ③ 멈춤 · 그 오류 줄 · '가린 뒤에도 남았다' 아님" eval 'fet_stop "③" && has "⛔ 가림 · 누출 검사 오류 (가짜)" && ! has "가린 뒤에도 남았다"'; }
f37b() { mk_case f37b wt; put_job; mk_py_scan_fail file; run_block "$FET"
  chk "f37b 음성 (① 봉인 누출 검사 도구가 오류 · 종료 2) — ① 멈춤 · '봉인 안에 … 있다' 아님" eval 'fet_stop "①" && has "⛔ 가림 · 누출 검사 오류 (가짜)" && ! has "봉인 안에"'; }
f37c() { mk_case f37c wt; put_job; touch "$CUR/mock/getent_fail"; run_block "$FET"
  chk "f37c 음성 (getent passwd 가 홈을 못 줌 — 별칭 하나를 모른다) — ① 멈춤 '홈 경로를 못 읽었다'" eval 'fet_stop "①" && has "⛔ 홈 경로를 못 읽었다"'; }
f38() { mk_case f38 wt; put_job; mk_race_git; run_block "$FET" GIT_AUTHOR_NAME=inherited GIT_AUTHOR_EMAIL=inherited@example.invalid GIT_COMMITTER_NAME=inherited GIT_COMMITTER_EMAIL=inherited@example.invalid
  chk "f38 양성 (셸이 GIT_AUTHOR_* · GIT_COMMITTER_* 를 물려받음 + push 전 origin 이 앞섬 — GL R3) — commit · rebase 둘 다 이름 gbthv1 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2 && grep -qx race "$CUR/verify/kb/open_items.md"'; }
f38b() { mk_case f38b wt; put_job; mk_git_env commit GIT_AUTHOR_NAME=evil; run_block "$FET"
  chk "f38b 음성 (commit 에 작성자 이름이 다시 들어옴) — ④ 멈춤 '커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f38c() { mk_case f38c wt; put_job; mk_git_env rebase GIT_COMMITTER_NAME=evil race; run_block "$FET"
  chk "f38c 음성 (rebase 에 커미터 이름이 다시 들어옴 · origin 이 앞서 rebase 가 다시 씀) — '⛔ rebase 뒤 커밋 이름' · push 안 함 (origin 끝 = race)" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ rebase 뒤 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다 — push 안 함" &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" log -1 --format=%s "$BR")" = race ]'; }
f38d() { mk_case f38d wt; put_job; local M=$CUR/home/Yonghoon-DEM-DFT; "$GITR" -C "$M" config author.name other && "$GITR" -C "$M" config author.email other@example.invalid &&
  "$GITR" -C "$M" config committer.name other && "$GITR" -C "$M" config committer.email other@example.invalid; run_block "$FET"
  chk "f38d 양성 (저장소 설정에 author · committer 이름이 남의 것) — 이름 gbthv1 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f38e() { mk_case f38e wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/commit-msg; printf '#!/bin/sh\nprintf "\\nSigned-off-by: %s <%s@synth-node-07>\\n" %s %s >> "$1"\n' "$TUSER" "$TUSER" "$TUSER" "$TUSER" > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f38e 음성 (commit-msg 훅이 메시지에 계정 · 호스트 줄을 더함) — ④ 멈춤 '커밋 이름 · 메시지' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f38f() { mk_case f38f wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/commit-msg; printf '#!/bin/sh\nsed -i "1s/^/[synth-node-07] /" "$1"\n' > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f38f 음성 (commit-msg 훅이 제목을 바꿈 · 줄 수는 같음) — ④ 멈춤 · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f39() { mk_case f39 wt; put_job; echo "runner ~/work/wt_gbth/tools/wad/run_gb_theta_uma_kgy.sh --run $JID" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f39 양성 (기록에 실행기 파일 이름 run_gb_theta_uma_kgy.sh — 허용 목록) — push · 그 이름은 남음" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qF "tools/wad/run_gb_theta_uma_kgy.sh --run $JID" "$CUR/verify/$DSTR/chain.log"'; }
f39b() { mk_case f39b wt; put_job; echo "runner /srv/$TUSER/run_gb_theta_uma_kgy.sh" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f39b 음성 (허용 목록은 그 파일 이름만 — 같은 줄의 /srv/<계정>/ 은 잡는다) — ③ 멈춤 '계정 이름 남음 (chain.log)'" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (chain.log)"'; }
f40() { mk_case f40 wt; put_job; printf '*.log\n*.txt\n' > "$CUR/gexcl"; printf '[core]\n\texcludesFile = %s\n' "$CUR/gexcl" > "$CUR/gcfg"; run_block "$FET" GIT_CONFIG_GLOBAL="$CUR/gcfg"
  chk "f40 양성 (전역 gitignore 가 *.log · *.txt 를 뺌 — GL R16) — git add -f 로 파일 13 다 올림" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f41() { mk_case f41 wt; put_job; mk_git_hook add "sed -i 's/\"made_at\": \"/\"made_at\": \"X/' '$CUR/home/work/wt_gbth/$DSTR/v1_uma_energies.json'"; run_block "$FET"
  chk "f41 음성 (④ git add 때 목적 폴더의 봉인이 바뀜 — GL R2) — ④ 멈춤 '올린 봉인 · progress 가 S1 이 아니다' · push 안 함" eval 'fet_stop "④" && has "⛔ 올린 봉인 · progress 가 S1 이 아니다"'; }
f41b() { mk_case f41b wt; put_job; mkdir -p "$CUR/tmpd"
  mk_git_hook add "for f in '$CUR/home/work/wt_gbth/$DSTR/progress.txt' '$CUR'/tmpd/*/out/progress.txt; do sed -i 's/^sealed_sha256=/sealed_sha256=0/' \"\$f\"; done"; run_block "$FET" TMPDIR="$CUR/tmpd"
  chk "f41b 음성 (④ git add 때 목적 폴더 · 사본의 progress 가 같이 바뀜 — 사본 대조로는 안 잡힘) — ④ 멈춤 '올린 봉인 · progress'" eval 'fet_stop "④" && has "⛔ 올린 봉인 · progress 가 S1 이 아니다"'; }
f41c() { mk_case f41c wt; put_job; mk_git_hook add "echo tampered >> '$CUR/home/work/wt_gbth/$DSTR/run.log'"; run_block "$FET"
  chk "f41c 음성 (④ git add 때 목적 폴더의 run.log 가 바뀜) — ④ 멈춤 '커밋의 파일 · 바이트가 사본과 다르다'" eval 'fet_stop "④" && has "⛔ 커밋의 파일 · 바이트가 사본과 다르다"'; }
f41d() { mk_case f41d wt; put_job; mk_git_hook add "echo extra > '$CUR/home/work/wt_gbth/$DSTR/extra.txt'"; run_block "$FET"
  chk "f41d 음성 (④ git add 때 목적 폴더에 파일이 하나 더) — ④ 멈춤 '올린 목록 ≠ 사본 목록'" eval 'fet_stop "④" && has "⛔ 올린 목록 ≠ 사본 목록"'; }
f41e() { mk_case f41e wt; put_job; mk_git_hook commit "echo extra > '$CUR/home/work/wt_gbth/$DSTR/extra2.txt' && \"\$GITR\" -C '$CUR/home/work/wt_gbth' add -- '$DSTR/extra2.txt'"; run_block "$FET"
  chk "f41e 음성 (④ commit 직전 다른 파일이 올라감) — ④ 멈춤 '커밋의 파일 · 바이트가 사본과 다르다'" eval 'fet_stop "④" && has "⛔ 커밋의 파일 · 바이트가 사본과 다르다"'; }
f41f() { mk_case f41f wt; put_job; mk_git_hook commit "echo extra > '$CUR/home/work/wt_gbth/kb/extra3.txt' && \"\$GITR\" -C '$CUR/home/work/wt_gbth' add -- kb/extra3.txt"; run_block "$FET"
  chk "f41f 음성 (④ commit 직전 목적 폴더 밖 파일이 올라감 — 목적 폴더 목록 · 바이트는 그대로 · GM P2-a) — ④ 멈춤 '커밋의 파일 · 바이트가 사본과 다르다'" eval 'fet_stop "④" && has "⛔ 커밋의 파일 · 바이트가 사본과 다르다"'; }
f41g() { mk_case f41g wt; put_job
  mk_git_hook commit "W='$CUR/home/work/wt_gbth'"'; t=$("$GITR" -C "$W" rev-parse "HEAD^{tree}") && c=$("$GITR" -C "$W" -c user.name=x -c user.email=x@x commit-tree -p HEAD -m pre "$t") && "$GITR" -C "$W" update-ref HEAD "$c"'
  run_block "$FET"
  chk "f41g 음성 (④ commit 직전 빈 커밋 하나가 끼어듦 — 부모 ≠ 받은 판 · GM P2-a) — ④ 멈춤 '받은 판 바로 위 커밋 하나가 아니다'" eval 'fet_stop "④" && has "⛔ 커밋이 받은 판 바로 위 커밋 하나가 아니다"'; }
f44() { mk_case f44 wt; put_job; printf 's1 %s/home2/w\ns2 %s/home.bak/w\n' "$CUR" "$CUR" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f44 음성 (기록에 홈 옆 이름 <홈>2 · <홈>.bak — 가리면 ~2 로 망가진다) — ③ 멈춤 '홈 경로 남음 (run.log)'" eval 'fet_stop "③" && has "⛔ 홈 경로 남음 (run.log)"'; }
f44b() { mk_case f44b wt; put_job; printf 'z /mnt%s/home/w\n' "$CUR" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f44b 음성 (기록에 홈 경로로 끝나는 다른 경로 /mnt<홈>) — ③ 멈춤 '홈 경로 남음 (run.log)'" eval 'fet_stop "③" && has "⛔ 홈 경로 남음 (run.log)"'; }
f45() { mk_case f45 wt; put_job; local jd; jd=$(jdir); echo "outside secret" > "$CUR/outside.txt"; rm "$jd/run.log"; ln -s "$CUR/outside.txt" "$jd/run.log"; run_block "$FET"
  chk "f45 음성 (run.log 가 링크 — 밖 파일을 끌어 오지 않는다) — ① 멈춤 '기록이 링크다: run.log'" eval 'fet_stop "①" && has "⛔ 기록이 링크다: run.log"'; }
f45b() { mk_case f45b wt; put_job; local jd; jd=$(jdir); mv "$jd/out/v1_uma_energies.json" "$CUR/seal_elsewhere.json"; ln -s "$CUR/seal_elsewhere.json" "$jd/out/v1_uma_energies.json"; run_block "$FET"
  chk "f45b 음성 (봉인이 링크) — ① 멈춤 '기록이 링크다: out/v1_uma_energies.json'" eval 'fet_stop "①" && has "⛔ 기록이 링크다: out/v1_uma_energies.json"'; }
# 회수 블록의 가림 · 누출 도구 (RX) 단위 — 블록 글에서 꺼내 픽스처로 (GL R3 · 3 단 링크 · 옆 이름 · 경계 · 허용 목록 · 오류 종료 2)
x01() {
  local RX="" F=$T/rx o rc
  eval "$(sed -n "/^RX='/,/'\$/p" <<< "$FET")"
  rm -rf "$F"; mkdir -p "$F/l1" "$F/l2" "$F/realhome" "$F/log" "$F/out" "$F/s"
  ln -s ../realhome "$F/l2/b"; ln -s ../l2/b "$F/l1/a"; ln -s l1/a "$F/home"
  printf 'p1 %s/home/w\np2 %s/l1/a/w\np3 %s/l2/b/w\np4 %s/realhome/w\nHOME=%s/home\nq "%s/home"\nPATH=%s/home/bin:%s/realhome/bin\n' "$F" "$F" "$F" "$F" "$F" "$F" "$F" "$F" > "$F/log/a.log"
  printf 'n1 %s/home2/w\nn2 %s/home.bak/w\n' "$F" "$F" > "$F/log/b.log"; printf '\xff\xfe raw %s/home/z\n' "$F" > "$F/log/c.bin"
  rx() { "$PY3" -I -c "$RX" "$@"; }
  PVX=("$F/home" "$F/realhome" "$F/home" "acctb $TUSER" "synth-node-07.lab.invalid synth-node-07" "192.0.2.77 2001:db8::77")
  rx red "${PVX[@]}" "$F/log" "$F/out"; rc=$?
  chk "x01 가림 — 종료 0 · 3 단 링크 별칭 · HOME= · 따옴표 · PATH 꼴 다 ~ · 옆 이름 <홈>2 · <홈>.bak 은 그대로 · 깨진 바이트 보존" eval '[ $rc = 0 ] && [ "$(cat "$F/out/a.log")" = "$(printf "p1 ~/w\np2 ~/w\np3 ~/w\np4 ~/w\nHOME=~\nq \"~\"\nPATH=~/bin:~/bin")" ] &&
    cmp -s "$F/log/b.log" "$F/out/b.log" && [ "$(head -c 2 "$F/out/c.bin" | od -An -tx1 | tr -d " ")" = fffe ] && grep -qF " raw ~/z" "$F/out/c.bin"'
  o=$(rx scan "${PVX[@]}" "$F/out"); rc=$?
  chk "x01 누출 — 가린 사본에서 옆 이름만 '홈 경로 남음 (b.log)' · 종료 1" eval '[ $rc = 1 ] && [ "$o" = "⛔ 홈 경로 남음 (b.log)" ]'
  sc() { printf '%s\n' "$1" > "$F/s/t.txt"; o=$(rx scan "${PVX[@]}" "$F/s/t.txt"); rc=$?; }
  local miss="" w
  for w in "/tmp/torchinductor_$TUSER/x|계정" "${TUSER^^} here|계정" "/srv/$TUSER/run_gb_theta_uma_kgy.sh|계정" "x SYNTH-NODE-07.LAB.INVALID|호스트" "at synth-node-07:22|호스트" \
           "192.0.2.9.|IP" "10.0.0.1:8080|IP" "[2001:db8::77]:22|IP" "$F/l2/b/q|홈" \
           "peer [2001:DB8::77]:22|IP" "x 2001:0db8:0000:0000:0000:0000:0000:0077.|IP" "fe80::1ff:fe23:4567:890a%eth0|IP" "2001:db8::778|IP" "::ffff:192.0.2.1|IP" \
           "ip_2001:db8::77|IP" "ip_2001:DB8::77|IP" "ip_2001:0db8:0000:0000:0000:0000:0000:0077|IP" "at 192.168.01.01|IP" "x_10.0.0.1|IP" \
           "${TUSER^}-HOST|계정" "~/x/run_gb_theta_uma_kgy.sh.bak|계정" "~/x/xrun_gb_theta_uma_kgy.sh|계정" "run_gb_theta_uma_kgy.sh_old|계정" \
           "peer fe80::2.|IP" "fe80::3: up|IP"; do
    sc "${w%|*}"; [ $rc = 1 ] && grep -q "^⛔ ${w##*|}" <<< "$o" || miss="$miss [${w%|*}]"
  done
  chk "x01 누출 잡음 (종료 1) — 밑줄 경계 · 대문자 · 허용 목록 밖 · FQDN · IPv4 · 남의 IPv4 · IPv6 (대문자 · 확장형 · 남의 주소 · 영역 꼬리 · 사상) · 조회한 주소 글자 (밑줄 뒤 · 대문자 · 확장형) · 앞자리 0 IPv4 · 실행기 이름 경계 (GM P1-1 · P3) · 가운데 단 경로 · 끝 마침표 · 쌍점 붙은 남의 IPv6${miss:+ — 못 잡음:$miss}" eval '[ -z "$miss" ]'
  miss=""
  for w in "${TUSER}2 x${TUSER} ${TUSER}x" "~/w/run_gb_theta_uma_kgy.sh" "synth-node-070" "1.2.3.4.5" "256.1.1.1" "v 2.8.0+cu128 · 550.54.15" \
           "[12:00:00] c10::Error · std::vector · at::Tensor · 10:15:00.123 · 2.21.0 · aa:bb:cc:dd:ee:ff · 0.0512 J/m²" "sha 07068e9c76702ca1… · RC=0 · 2026-12-17T10:15:00+0900" "std::1 · cub::0"; do
    sc "$w"; [ $rc = 0 ] && [ -z "$o" ] || miss="$miss [$w]"
  done
  chk "x01 누출 아님 (종료 0) — 이어진 낱말 · 허용 목록 · 이어진 호스트 · 다섯 칸 · 범위 밖 · 판 번호 · 시각 · C++ 이름 (std::1 · cub::0 · c10::Error) · MAC 꼴 · 숫자 · 해시${miss:+ — 잘못 잡음:$miss}" eval '[ -z "$miss" ]'
  miss=""
  local HM="⛔ 홈 경로를 못 읽었다 (HOME · pwd -P · getent passwd)"   # 주소는 읽히게 줘서 홈 검사만 본다 (GN-B — 주소 없음 거부가 가리지 않게)
  o=$(rx scan "" "$F/realhome" "$F/home" "$TUSER" "h" "192.0.2.77" "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$HM" ] || miss="$miss [빈 홈]"
  o=$(rx scan "$F/home" "$F/realhome" "/" "$TUSER" "h" "192.0.2.77" "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$HM" ] || miss="$miss [홈 /]"
  local LM="⛔ 계정 · 호스트 이름 · 주소를 못 읽었다 (주소는 ipaddress 로 읽혀야)"   # 조회 꼴 거부는 이 문구로 (GM P1-1 — 다른 오류 · 훑기로 새지 않는다)
  o=$(rx scan "$F/home" "$F/realhome" "$F/home" " " "h" "192.0.2.77" "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$LM" ] || miss="$miss [계정 없음]"
  o=$(rx scan "$F/home" "$F/realhome" "$F/home" "$TUSER" " " "192.0.2.77" "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$LM" ] || miss="$miss [호스트 없음]"
  o=$(rx scan "$F/home" "$F/realhome" "$F/home" "$TUSER" "h" " " "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$LM" ] || miss="$miss [주소 없음]"
  o=$(rx scan "$F/home" "$F/realhome" "$F/home" "$TUSER" "h" "192.0.2.77 not-an-ip" "$F/s/t.txt"); [ $? = 2 ] && [ "$o" = "$LM" ] || miss="$miss [주소 못 읽음]"
  rx scan "${PVX[@]}" "$F/nope" > /dev/null; [ $? = 2 ] || miss="$miss [없는 경로]"
  rx red "${PVX[@]}" "$F/log" "$F/out" > /dev/null; [ $? = 2 ] || miss="$miss [사본 덮어쓰기]"
  rx bogus "${PVX[@]}" "$F/log" > /dev/null; [ $? = 2 ] || miss="$miss [모드]"
  rx scan "${PVX[@]}" > /dev/null; [ $? = 2 ] || miss="$miss [인자 수]"
  chk "x01 오류는 종료 2 ('없음' 이 아니다) — 빈 홈 · 홈 / · 계정 · 호스트 · 주소 없음 · 주소 못 읽음 (GM P1-1) · 없는 경로 · 사본 덮어쓰기 · 모드 · 인자 수${miss:+ — 어긋남:$miss}" eval '[ -z "$miss" ]'
}

# ───────────────────────────── 판정 블록 (§5 · 클라우드) — j* 는 가짜 python3 로 블록 흐름만 (진짜 v1-judge 는 e01)
jcalls() { wc -l < "$CUR/mock/judge_calls" | tr -d ' '; }
j01() { mk_case j01; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j01 양성 (v1-judge 종료 0) — 판정 끝 · 게이트 표 · 로그 · SHA256SUMS" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && has "v1-judge 종료 0" && ( cd "$CUR/cloud/$OJ" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$CUR/cloud/$OJ/v1_gates.json" ] &&
    [ -z "$("$GITR" -C "$CUR/cloud" for-each-ref refs/gbthv1)" ]'
  chk "j01 v1-judge 인자 그대로 (-I · --sealed · --sha256 · --json · 상대 경로) · 한 번" eval '[ "$(cat "$CUR/mock/judge_calls")" = "-I tools/wad/gb_theta_uma.py v1-judge --sealed $DSTR/v1_uma_energies.json --sha256 $JSHA --json $OJ/v1_gates.json" ]'; }
j02() { mk_case j02; mk_cloud none; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$TSHA"
  chk "j02 음성 (sha256 을 open_items · 카드에 안 적음) — ② 멈춤 · v1-judge 안 부름" eval 'jud_stop "②" && has "커밋된 open_items · 카드에 없다" && [ "$(jcalls)" = 0 ]'; }
j03() { mk_case j03; mk_cloud oi_wt; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$TSHA"
  chk "j03 음성 (open_items 는 작업 트리에만) — ② 멈춤" eval 'jud_stop "②" && [ "$(jcalls)" = 0 ]'; }
j03b() { mk_case j03b; mk_cloud card_wt; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$TSHA"
  chk "j03b 음성 (카드는 작업 트리에만) — ② 멈춤" eval 'jud_stop "②" && [ "$(jcalls)" = 0 ]'; }
j04() { mk_case j04; mk_cloud wrong; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j04 음성 (적은 sha256 ≠ 봉인 · 기록은 커밋됨) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 봉인 sha256 이 적은 값" && [ "$(jcalls)" = 0 ]'; }
j05() { mk_case j05; mk_cloud both; mk_judge_stub; mkdir -p "$CUR/cloud/$OJ"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j05 음성 (게이트 표 폴더가 이미 있음) — ② 멈춤 · 덮지 않음" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "②" && [ -z "$(ls -A "$CUR/cloud/$OJ")" ] && [ "$(jcalls)" = 0 ]'; }
j06() { mk_case j06; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=3
  chk "j06 음성 (v1-judge 판정 못 함 3) — ③ 멈춤 · 폴더 지움" eval 'jud_stop "③" && has "⛔ v1-judge 종료 3"'; }
j07() { mk_case j07; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=1
  chk "j07 양성 (v1-judge 못 넘음 1 — 판정은 끝) — 게이트 표 남김 · rc 0" eval '[ "$LAST_RC" = 0 ] && has "v1-judge 종료 1" && [ -s "$CUR/cloud/$OJ/v1_gates.json" ] && ( cd "$CUR/cloud/$OJ" && sha256sum -c --quiet SHA256SUMS )'; }
j08() { mk_case j08; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 MOCK_EMPTY=1
  chk "j08 음성 (종료 0 인데 게이트 표가 빔) — ③ 멈춤 · 폴더 지움" eval 'jud_stop "③" && has "게이트 표 (v1_gates.json) 가 없다"'; }
j09() { mk_case j09; mk_cloud both "" bad_raw; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j09 음성 (회수 커밋 안의 파일이 그 커밋의 RAW_SHA256SUMS 와 다름 — 작업 트리 = 커밋 blob) — ① 멈춤 (RAW_SHA256SUMS 대조)" eval 'jud_stop "①" && has "done.txt: FAILED" && [ "$(jcalls)" = 0 ]'; }
j10() { mk_case j10; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA=abc
  chk "j10 음성 (SHA 가 64 자 아님) — ① 멈춤" eval 'jud_stop "①" && has "64 자 sha256 이 아니다"'; }
j11() { mk_case j11; mk_cloud both; mk_judge_stub; set_ledger "$CUR/cloud" sha256 "\"$(printf '1%.0s' $(seq 64))\""; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j11 음성 (원장 기준_체크포인트 ≠ 봉인의 체크포인트) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 봉인의 최상위 드라이버 (node.txt) · calc 체크포인트 칸 (원장 기준_체크포인트" && [ "$(jcalls)" = 0 ]'; }
j11b() { mk_case j11b; mk_cloud both; mk_judge_stub; rm "$CUR/cloud/$LEDGER"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j11b 음성 (원장 못 읽음) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && [ "$(jcalls)" = 0 ]'; }
j11c() { mk_case j11c; mk_cloud both; mk_judge_stub
  "$PY3" -I - "$CUR/cloud/$LEDGER" <<'PY'
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
i = s.index('"기준_체크포인트"'); j = s.index('"sha256"', i)
open(p, "w", encoding="utf-8").write(s[:j] + '"sha256": "' + "1" * 64 + '", ' + s[j:])
PY
  run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j11c 음성 (원장 기준_체크포인트 에 sha256 키 둘 — 앞 = 딴 값 · 뒤 = 원장 · json 은 뒤를 읽는다 · GM P2-c) — ① 멈춤 '원장 … 못 읽었다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 원장 기준_체크포인트.sha256 을 못 읽었다 (ValueError)" && [ "$(jcalls)" = 0 ]'; }
j12() { mk_case j12; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=../x SHA="$JSHA"
  chk "j12 음성 (ID 꼴 아님) — ① 멈춤" eval 'jud_stop "①" && has "ID 가 YYYYmmdd_HHMMSS 가 아니거나" && [ "$(jcalls)" = 0 ]'; }

# ───────────────────────────── GN-B (Codex GM · 사용자 결정 12-17) — 제출 · 실행기 · 회수 · 판정
RMSG='Process-level GPU information is restricted.'
# 사용자 결정 12-17 '합계와 사용률' — kgy 는 계산 프로세스 조회가 종료 1 · 그 한 줄 → 제한 갈래 (합계 · 사용률 표본) · 블록 ④ 화면 · 실행 기록 · 감시 · 회수까지 (k43)
k43() { mk_case k43; printf '%s\n' "$RMSG" > "$CUR/mock/apps_restricted"; printf '18\n30\n13\n' > "$CUR/mock/util"; run_block "$SUB"; local id J   # kgy 바탕 (13–20 %) + 경계 30
  id=$(rid)
  chk "k43 양성 (제한 갈래 · 합계 3.8 GB · 사용률 18 · 30 · 13 % — kgy 바탕 + 경계 30 · 사용자 12-17 '30 % 로 올림') — ④ 화면에 '제한 갈래 ✓' (사용자 결정 12-17) · ✅ 시작" eval 'started "$id" && has "  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 조회 막힘 → 사용률 표본 3 개 (18 · 30 · 13 %)" &&
    has "사용자 결정 12-17 '"'"'합계와 사용률'"'"'"'
  wait_session; J=$(jdir "$id")
  chk "k43 실행기 (제한 갈래로 검사 · 시작 직전 둘 다) — RC 0 · gates '제한 갈래 ✓' 2 · node.txt · chain.log 에 적힘 · 표본은 사용률 (gpu_util.csv · 우리 프로세스 표본 없음)" eval 'run_ok "$id" &&
    [ "$(grep -c "^  GPU    제한 갈래 ✓ — " "$J/gates.txt")" = 2 ] && grep -q "^GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · " "$J/node.txt" && grep -qF "$RMSG" "$J/node.txt" &&
    [ "$(grep -c "GPU 제한 갈래 — 계산 프로세스 조회 막힘" "$J/chain.log")" = 2 ] && grep -q "^0, 13$" "$J/gpu_util.csv" && [ ! -s "$J/gpu_ours.csv" ]'
  run_watch "bash \$HOME/work/wt_gbth/$WATCH --kgy $id" "$CUR/watch_r.txt"
  chk "k43 감시 — 'GPU    제한 갈래 ✓ 2 번' · GPU 줄에 사용률 최대 · 판정 ✓" eval 'w=$CUR/watch_r.txt; grep -q "^GPU    제한 갈래 ✓ 2 번 — 계산 프로세스 조회가 막힌 기계라" "$w" &&
    grep -q "^GPU    카드 최대 3.7 GB / 24 · 사용률 최대 13 %$" "$w" && grep -q "^판정   V1 봉인 ✓ · 단일점 15/15" "$w" && ! grep -q "⚠" "$w"'
  run_block "$FET"
  chk "k43 회수 (제한 갈래 런) — push · gpu_util.csv 도 올림 (우리 프로세스 표본 없음)" eval '[ "$LAST_RC" = 0 ] &&
    verify_pushed 1 "RAW_SHA256SUMS chain.log done.txt gates.txt gpu_util.csv gpumem.csv node.txt preflight.log progress.json progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 " "$J"'; }
k44() { mk_case k44; printf '%s\n' "$RMSG" > "$CUR/mock/apps_restricted"; printf '0\n31\n0\n' > "$CUR/mock/util"; run_block "$SUB"
  chk "k44 음성 (제한 갈래 · 사용률 표본 하나가 31 % > 30 % — 경계) — ④ 멈춤 · 결박 탐침 안 돎" eval 'sub_stop "④" && has "제한 갈래 문턱: 사용률 표본마다 ≤ 30 %" && [ ! -s "$CUR/mock/bind_calls" ]'; }
k44b() { mk_case k44b; echo "Some other NVML error." > "$CUR/mock/apps_restricted"; run_block "$SUB"
  chk "k44b 음성 (계산 프로세스 조회가 종료 1 · 다른 문구) — ④ 멈춤 (제한 갈래 아님)" eval 'sub_stop "④" && has "계산 프로세스 조회 실패 (종료 1 " && ! has "제한 갈래 ✓"'; }
# GM P2-d (Codex C dispatch drift): ③ 핀 대조 뒤 · ④ 결박 탐침 동안 worktree 의 relax_uma_d3.py 가 바뀜 → ⑤ 실행기가 전용 코드 사본 (code/) 대조에서 멈춤 · 드라이버 안 띄움
k45() { mk_case k45; touch "$CUR/mock/bind_drift"; run_block "$SUB"; local id J; id=$(rid); wait_session; J=$(jdir "$id")
  chk "k45 음성 (검사 뒤 worktree 코드가 바뀜 — Codex C drift) — 실행기 '코드 사본 sha256 목록 ≠ 블록 핀' · RC=2 · 드라이버 · preflight 안 띄움" eval 'started "$id" &&
    grep -q "코드 사본 sha256 목록 ≠ 블록 핀" "$J/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=- DRIVER_RC=-$" "$J/done.txt" && [ ! -e "$J/driver.pid" ] && [ ! -e "$J/preflight.log" ]'; }
# GM P2-b: 받기 뒤 다른 세션이 그 worktree 의 FETCH_HEAD 를 '같은 핀 · 다른 후손' 으로 바꿈 → 블록은 이 세션 전용 ref 의 SHA 로만 옮긴다 (FETCH_HEAD 를 안 읽는다)
k46() { mk_case k46 wt; push_origin adv o_adv; mk_side_commit || { chk "k46 준비" false; return; }
  mk_git_after fetch 'rm -f "$ONCE"; printf "%s\t\tbranch x of y\n" "'"$OTHER"'" > "$("$GITR" -C "'"$CUR/home/work/wt_gbth"'" rev-parse --absolute-git-dir)/FETCH_HEAD"'
  run_block "$SUB"; local id; id=$(rid)
  chk "k46 음성 (받기 뒤 FETCH_HEAD 가 다른 후손으로 바뀜) — wt_gbth = origin 끝 (옆 커밋 아님) · 시작" eval 'started "$id" && wt_at "$(origin_sha)" && ! wt_at "$OTHER" && [ ! -e "$CUR/mock/after_once" ] && wait_session'; }

# 회수 — GM P1-1 누출 (IPv6 대문자 · 확장형 · 남의 주소) · 이름 조회 실패 (주소 · 짧은 이름 · 계정 · 빈 주소) · 실행기 이름 경계 (P3)
f46() { mk_case f46 wt; put_job; echo "peer [2001:DB8::77]:22" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f46 음성 (조회한 IPv6 의 대문자 꼴 — Codex upper_ipv6) — ③ 멈춤 'IP 주소 남음 (node.txt)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (node.txt)" && ! has "DB8"'; }
f47() { mk_case f47 wt; put_job; echo "addr 2001:0db8:0000:0000:0000:0000:0000:0077" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f47 음성 (조회한 IPv6 의 확장형 — Codex long_ipv6) — ③ 멈춤 'IP 주소 남음 (run.log)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
f48() { mk_case f48 wt; put_job; echo "nccl fe80::1ff:fe23:4567:890a%eth0" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f48 음성 (남의 IPv6 · 영역 꼬리 — IPv4 처럼 IPv6 꼴 전부) — ③ 멈춤 'IP 주소 남음 (run.log)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
f49() { mk_case f49 wt; put_job; touch "$CUR/mock/hostname_I_fail"; echo "peer [2001:db8::77]:22" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f49 음성 (hostname -I 실패 · 기록에 IPv6 — Codex ip_query_failure) — ① 멈춤 '주소 조회 (hostname -I) 실패'" eval 'fet_stop "①" && has "⛔ 주소 조회 (hostname -I) 실패"'; }
f49b() { mk_case f49b wt; put_job; touch "$CUR/mock/hostname_I_empty"; run_block "$FET"
  chk "f49b 음성 (hostname -I 가 빈 결과 · 종료 0) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 주소 조회 (hostname -I) 실패 또는 빈 결과"'; }
f50() { mk_case f50 wt; put_job; touch "$CUR/mock/hostname_s_fail"; echo "node synth-node-07 up" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f50 음성 (hostname -s 실패 · 기록에 짧은 이름 — Codex short_hostname_failure) — ① 멈춤 '짧은 호스트 이름 조회 (hostname -s) 실패'" eval 'fet_stop "①" && has "⛔ 짧은 호스트 이름 조회 (hostname -s) 실패"'; }
f51() { mk_case f51 wt; put_job; touch "$CUR/mock/id_fail"; run_block "$FET"
  chk "f51 음성 (id -un 실패 · 셸 USER 는 있음) — ① 멈춤 '계정 이름 조회 (id -un) 실패'" eval 'fet_stop "①" && has "⛔ 계정 이름 조회 (id -un) 실패"'; }
f52() { mk_case f52 wt; put_job; echo "old ~/work/wt_gbth/tools/wad/run_gb_theta_uma_kgy.sh.bak" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f52 음성 (허용 이름 뒤에 글자가 붙음 run_gb_theta_uma_kgy.sh.bak — GM P3 경계) — ③ 멈춤 '계정 이름 남음 (chain.log)'" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (chain.log)"'; }
# 회수 — GM P2-a 최종 전송물 다시 대조 (메시지 전체 · 그새 목적 폴더에 파일 · 다시 붙이기 · push 는 검증한 SHA)
f54() { mk_case f54 wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/commit-msg
  printf '#!/bin/sh\nsed -i "s/^Claude-Session: .*/Signed-off-by: someone <someone@example.invalid>/" "$1"\n' > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f54 음성 (commit-msg 훅이 줄 수는 지키며 마지막 서명 줄을 바꿈 — Codex trailer) — ④ 멈춤 '커밋 이름 · 메시지' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다"'; }
f55() { mk_case f55 wt; put_job; mk_race_git dst; run_block "$FET"
  chk "f55 음성 (commit 뒤 origin 에 같은 목적 폴더의 다른 파일이 들어옴 — Codex concurrent) — ⑤ 멈춤 '그새 origin 에 … 생겼다' · push 안 함 (origin 끝 = race)" eval '[ "$LAST_RC" -ne 0 ] && last_stage "⑤" &&
    has "⛔ 그새 origin 에 $DSTR 가 생겼다" && has "(push 안 함)" && [ "$("$GITR" --git-dir="$CUR/origin.git" log -1 --format=%s "$BR")" = race ] &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" ls-tree --name-only "$BR" "$DSTR/")" = "$DSTR/extra.txt" ]'; }
f56() { mk_case f56 wt; put_job; mk_git_pushfail; run_block "$FET"
  chk "f56 ① push 실패 (인증 꼴) — 멈춤 · origin 그대로" eval '[ "$LAST_RC" -ne 0 ] && has "Authentication failed" && [ "$(origin_sha)" = "$BASE" ]'
  G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated1 && G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated2; run_block "$FET"
  chk "f56 ② 같은 블록을 다시 (worktree 에 관계없는 커밋 둘 — Codex retry_with_unrelated_head) — push · 새 커밋 하나만 · 관계없는 커밋 안 올라감" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 &&
    ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -q "^unrelated"'; }
f57() { mk_case f57 wt; put_job; mk_side_commit || { chk "f57 준비" false; return; }
  mk_git_after fetch 'rm -f "$ONCE"; printf "%s\t\tbranch x of y\n" "'"$OTHER"'" > "$("$GITR" -C "'"$CUR/home/work/wt_gbth"'" rev-parse --absolute-git-dir)/FETCH_HEAD"'
  run_block "$FET"
  chk "f57 음성 (② 받기 뒤 FETCH_HEAD 가 다른 후손으로 바뀜 — GM P2-b) — 이 세션 전용 ref 로 옮김 · push · 새 커밋 하나 (옆 커밋 안 올라감)" eval '[ "$LAST_RC" = 0 ] && [ ! -e "$CUR/mock/after_once" ] &&
    verify_pushed 1 && ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -qx side'; }
f63() { mk_case f63 wt; put_job; mk_git_hook push "\"\$GITR\" -C '$CUR/home/work/wt_gbth' -c user.name=x -c user.email=x@x commit -q --allow-empty -m sneaky"; run_block "$FET"
  chk "f63 음성 (push 바로 앞에 HEAD 위로 커밋이 하나 더 — GM P2-a) — 검증한 SHA 만 push · 새 커밋 하나 · sneaky 안 올라감" eval '[ "$LAST_RC" = 0 ] && [ ! -e "$CUR/mock/hook_once" ] &&
    verify_pushed 1 && ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -qx sneaky'; }
# 회수 — GM P2-c 봉인 칸 (JSON 을 펴서 · 같은 키 두 번 거부 · 최상위 driver_sha256 · calc 체크포인트 칸 셋 = 원장 · annotation 사본은 안 봄)
f58() { mk_case f58 wt; put_job
  reseal_py 'k = "9" * 64; c = d["calc"]; c["checkpoint_sha256"] = k; c["checkpoint"]["sha256"] = k; c["loaded_checkpoint_sha256"] = k; d["annotation"] = {"checkpoint_sha256": "'"$CK"'"}'; run_block "$FET"
  chk "f58 음성 (calc 칸 셋은 다른 체크포인트 · 원장 값은 annotation 에만 — Codex B/judge conflicting_annotation) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint_sha256 · calc.checkpoint · calc.loaded_checkpoint_sha256)"'; }
f59() { mk_case f59 wt; put_job; reseal_py 'd["driver_sha256"] = "0" * 64; d["annotation"] = {"driver_sha256": "'"$DRV_SHA"'"}'; run_block "$FET"
  chk "f59 음성 (최상위 driver_sha256 이 핀이 아니고 핀 값은 annotation 에만) — ① 멈춤 '(최상위 driver_sha256)'" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (최상위 driver_sha256)"'; }
f60() { mk_case f60 wt; put_job; reseal_py 'RAW:s = s.replace("\"calc\": {", "\"calc\": {\"checkpoint_sha256\": \"" + "9" * 64 + "\", ", 1)'; run_block "$FET"
  chk "f60 음성 (calc 에 checkpoint_sha256 키 둘 — 앞 = 딴 값 · 뒤 = 원장 · json 은 뒤를 읽는다) — ① 멈춤 '봉인 JSON 을 못 읽었다'" eval 'fet_stop "①" && has "⛔ 봉인 JSON 을 못 읽었다 (ValueError"'; }
f61() { mk_case f61 wt; put_job; reseal_py 'd["calc"]["loaded_checkpoint_sha256"] = "9" * 64'; run_block "$FET"
  chk "f61 음성 (calc.loaded_checkpoint_sha256 만 ≠ 원장) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.loaded_checkpoint_sha256)"'; }
f62() { mk_case f62 wt; put_job; reseal_py 'd["calc"]["checkpoint"]["sha256"] = "9" * 64'; run_block "$FET"
  chk "f62 음성 (calc.checkpoint.sha256 만 ≠ 원장) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint)"'; }
f53() { mk_case f53 wt; put_job; touch "$CUR/mock/hostname_fail" "$CUR/mock/uname_fail"; run_block "$FET"
  chk "f53 음성 (hostname · uname -n 둘 다 실패 — GM P1-1 호스트 조회) — ① 멈춤 '호스트 이름 조회 (hostname · uname -n) 실패'" eval 'fet_stop "①" && has "⛔ 호스트 이름 조회 (hostname · uname -n) 실패"'; }
f65() { mk_case f65 wt; put_job; reseal_py 'd["calc"]["checkpoint"]["source"] = "annotation"'; run_block "$FET"
  chk "f65 음성 (calc.checkpoint.source ≠ loaded_calc · sha256 은 원장) — ① 멈춤 '(calc.checkpoint)'" eval 'fet_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint)"'; }
f64() { mk_case f64 wt; put_job; sed -i "s/^코드 사본 sha256 목록 [0-9a-f]*/코드 사본 sha256 목록 $(printf '%064d' 0)/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f64 음성 (node.txt 의 코드 사본 목록 sha256 ≠ 회수 핀 CODE_SHA — GM P2-d) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256"'; }

# 판정 — GM P2-b (가지 · 회수 커밋 · blob) · P2-c (봉인 칸)
j13() { mk_case j13; mk_cloud both; mk_judge_stub; "$GITR" -C "$CUR/cloud" checkout -q -b other-local-branch; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j13 음성 (클라우드가 다른 가지 위 — Codex cloud_shell_only other_branch) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 가지 $BR 위가 아니다" && [ "$(jcalls)" = 0 ]'; }
j14() { mk_case j14; mk_cloud both "" untracked; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j14 음성 (회수물이 커밋 안 됨 · 기록 둘은 커밋 — Codex cloud_shell_only) — ① 멈춤 '회수 커밋 … 꼭 하나가 아니다'" eval 'jud_stop "①" && has "⛔ 회수 커밋 (봉인 파일을 더한 커밋) 이 HEAD 에 꼭 하나가 아니다" && [ "$(jcalls)" = 0 ]'; }
j15() { mk_case j15; mk_cloud both "" local; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j15 음성 (회수 커밋이 이 클론에만 · origin 가지에 없음) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 회수 커밋이 origin $BR 에 없다" && [ "$(jcalls)" = 0 ]'; }
j16() { mk_case j16; mk_cloud both; mk_judge_stub; echo x >> "$CUR/cloud/$DSTR/done.txt"
  ( cd "$CUR/cloud/$DSTR" && sha256sum done.txt node.txt v1_uma_energies.json v1_uma_energies.json.sha256 > RAW_SHA256SUMS ); run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j16 음성 (작업 트리의 회수 파일을 바꾸고 RAW_SHA256SUMS 도 맞춤 · 커밋 안 함) — ① 멈춤 '회수 커밋 blob 과 다르다'" eval 'jud_stop "①" && has "⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다" && [ "$(jcalls)" = 0 ]'; }
j17() { mk_case j17; mk_cloud both; mk_judge_stub; echo extra > "$CUR/cloud/$DSTR/extra.txt"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j17 음성 (회수 폴더에 커밋 안 된 파일 하나 더) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다" && [ "$(jcalls)" = 0 ]'; }
j18() { mk_case j18; mk_cloud both; mk_judge_stub; local C=$CUR/cloud CC
  CC=$("$GITR" -C "$C" log --format=%H --diff-filter=A HEAD -- "$DSTR/v1_uma_energies.json"); echo y >> "$C/$DSTR/done.txt"
  ( cd "$C/$DSTR" && sha256sum done.txt node.txt v1_uma_energies.json v1_uma_energies.json.sha256 > RAW_SHA256SUMS ); "$GITR" -C "$C" add -A && G -C "$C" commit -q -m later &&
    "$GITR" -C "$C" checkout -q "$CC" -- "$DSTR"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j18 음성 (뒤 커밋이 회수 폴더를 바꿈 · 작업 트리는 회수 커밋 꼴로 되돌림) — ① 멈춤 'HEAD 의 회수 폴더가 … 다르다'" eval 'jud_stop "①" && has "⛔ HEAD 의 회수 폴더가 회수 커밋의 폴더와 다르다" && [ "$(jcalls)" = 0 ]'; }
j19() { mk_case j19; mk_cloud both 'd["calc"]["checkpoint_sha256"] = "9" * 64; d["annotation"] = {"checkpoint_sha256": "'"$CK"'"}'; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j19 음성 (calc.checkpoint_sha256 ≠ 원장 · 원장 값은 annotation 에만 — Codex B/judge) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint_sha256)" && [ "$(jcalls)" = 0 ]'; }
j19b() { mk_case j19b; mk_cloud both 'd["calc"]["loaded_checkpoint_sha256"] = "9" * 64'; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j19b 음성 (calc.loaded_checkpoint_sha256 만 ≠ 원장) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.loaded_checkpoint_sha256)" && [ "$(jcalls)" = 0 ]'; }
j19c() { mk_case j19c; mk_cloud both 'd["calc"]["checkpoint"]["sha256"] = "9" * 64'; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j19c 음성 (calc.checkpoint.sha256 만 ≠ 원장) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (calc.checkpoint)" && [ "$(jcalls)" = 0 ]'; }
j20() { mk_case j20; mk_cloud both 'RAW:s = s.replace("\"calc\": {", "\"calc\": {\"checkpoint_sha256\": \"" + "9" * 64 + "\", ", 1)'; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j20 음성 (봉인 JSON 에 같은 키 둘 — 뒤 = 원장) — ① 멈춤 '봉인 JSON 을 못 읽었다'" eval 'jud_stop "①" && has "⛔ 봉인 JSON 을 못 읽었다 (ValueError" && [ "$(jcalls)" = 0 ]'; }
j21() { mk_case j21; mk_cloud both 'd["driver_sha256"] = "0" * 64; d["annotation"] = {"driver_sha256": "'"$DRV_SHA"'"}'; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j21 음성 (최상위 driver_sha256 ≠ node.txt 의 드라이버 · 그 값은 annotation 에만) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 봉인 칸이 핀 · 원장과 다르다 (최상위 driver_sha256)" && [ "$(jcalls)" = 0 ]'; }
j22() { mk_case j22; mk_cloud both "" other_author; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j22 음성 (회수 커밋 이름이 gbthv1 이 아님) — ① 멈춤 '회수 커밋 꼴'" eval 'jud_stop "①" && has "⛔ 회수 커밋 꼴 (이름 gbthv1" && [ "$(jcalls)" = 0 ]'; }
j23() { mk_case j23; mk_cloud both "" extra_path; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j23 음성 (회수 커밋이 회수 폴더 밖 파일도 바꿈) — ① 멈춤 '회수 커밋 꼴'" eval 'jud_stop "①" && has "⛔ 회수 커밋 꼴 (이름 gbthv1" && [ "$(jcalls)" = 0 ]'; }
j24() { mk_case j24; mk_cloud both; mk_judge_stub; local C=$CUR/cloud PB
  PB=$("$GITR" -C "$C" rev-parse "$("$GITR" -C "$C" log --format=%H --diff-filter=A HEAD -- "$DSTR/v1_uma_energies.json")^")
  mk_git_after fetch 'rm -f "$ONCE"; printf "%s\t\tbranch x of y\n" "'"$PB"'" > "'"$C"'/.git/FETCH_HEAD"'
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j24 양성 (받기 뒤 FETCH_HEAD 가 회수 커밋 앞 판으로 바뀜 — 다른 세션 꼴 · GM P2-b) — 이 세션 전용 ref 로 판정 · 판정 끝" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ ! -e "$CUR/mock/after_once" ] && [ "$(jcalls)" = 1 ] &&
    [ -z "$("$GITR" -C "$CUR/cloud" for-each-ref refs/gbthv1)" ]'; }

CASES="k01 k02 k03 k04 k05 k06 k07 k08 k09 k10 k10b k10c k10d k11 k11b k12 k13 k13b k14 k15 k16 k17 k18 k19 k20 k21 k22 k23 k24 k25 k26 k27 k28 k29 k30 k31 k32 k33 k34 k35 k36 k37 k38 k39 k40 k41 k42
k43 k44 k44b k45 k46
e01 e02 e03 e04 f01 f02 f02b f03 f03b f04 f05 f06 f07 f08 f09 f10 f11 f12 f13 f14 f15 f16 f17 f18 f19 f20 f21 f21b f22 f23 f24 f25 f26 f27 f28 f29
f30 f31 f31b f32 f32b f33 f34 f34b f35 f36 f37 f37b f37c f38 f38b f38c f38d f38e f38f f39 f39b f40 f41 f41b f41c f41d f41e f41f f41g f44 f44b f45 f45b x01
f46 f47 f48 f49 f49b f50 f51 f52 f53 f54 f55 f56 f57 f58 f59 f60 f61 f62 f63 f64 f65
j01 j02 j03 j03b j04 j05 j06 j07 j08 j09 j10 j11 j11b j11c j12 j13 j14 j15 j16 j17 j18 j19 j19b j19c j20 j21 j22 j23 j24"

# ───────────────────────────── 변이 — 블록 (사례 함수) · 실행기 (FAILFAST selftest) · 핀 생성기 (selftest)
grp() { [ -z "${MUT_ONLY:-}" ] || grep -qw -- "$1" <<< "$MUT_ONLY"; }
mut_file() {  # mut_file <원본> <사본> <머리 표지> — 표 (이름 ‖ 옛 ‖ 새) 를 stdin 으로 · 옛 글은 머리 표지 앞 (코드) 에 꼭 한 번 · 사본을 고쳐 시험 함수를 부른다
  local src=$1 dst=$2 cut=$3 line name old new n red=0 tot=0
  while IFS= read -r line; do
    [ -n "$line" ] || continue
    name=${line%% ‖ *}; line=${line#* ‖ }; old=${line%% ‖ *}; new=${line#* ‖ }
    [ "$new" = "∅" ] && new=""
    want "${name%% *}" || [ -z "${ONLY:-}" ] || continue
    tot=$((tot+1))
    n=$("$PY3" -I - "$src" "$dst" "$cut" "$old" "$new" <<'PY'
import sys
src, dst, cut, old, new = sys.argv[1:6]
s = open(src, encoding="utf-8").read()
i = s.find(cut)
code, rest = (s[:i], s[i:]) if i >= 0 else (s, "")
n = code.count(old)
open(dst, "w", encoding="utf-8").write(code.replace(old, new, 1) + rest)
print(n)
PY
)
    if [ "$n" != 1 ]; then echo "  ⚠ 변이 무효 (옛 글 $n 번) — $name"; continue; fi
    if mut_run "$dst" > "$T/mutlog" 2>&1 < /dev/null; then echo "  ✗ 초록으로 남음 — $name"
    elif grep -qE "^(FAIL|selftest 첫 실패)" "$T/mutlog"; then red=$((red+1)); echo "  ✓ 빨강 — $name · $(grep -m1 -E '^FAIL' "$T/mutlog" | cut -c1-60)"
    else echo "  ✗ 실패했지만 FAIL 줄 없음 (충돌 · 문법) — $name · $(tail -1 "$T/mutlog" | cut -c1-80)"; fi
  done
  MRED=$((MRED+red)); MTOT=$((MTOT+tot))
}
if [ "$MODE" = --mutate ]; then
  MRED=0; MTOT=0
  if grp block; then
    MT=(); MV=(); MO=(); MN=()
    mut() { MT+=("$1"); MV+=("$2"); MO+=("$3"); MN+=("$4"); }
    SLAB_LINE=$(grep -F "  tools/wad/se_sym_slab.py'" <<< "$SUB0")
    # 제출 블록
    mut k11 SUB '! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션 gbthv1' 'true || { echo "⛔ tmux 세션 gbthv1'
    mut k11b SUB 'has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션' 'has-session -t gbthv1 2>/dev/null || { echo "⛔ tmux 세션'
    mut k12 SUB '[ -z "$(ls -d "$HOME"/work/runs/gbthv1_*/out/v1_uma_energies.json 2>/dev/null)" ] ||' 'true ||'
    mut k13 SUB '[ ! -d "$d" ] || [ -s "$d/done.txt" ] ||' 'true ||'
    mut k13b SUB '[ ! -d "$d" ] || [ -s "$d/done.txt" ] ||' '[ ! -d "$d" ] || [ -e "$d/done.txt" ] ||'
    mut k41 SUB 'bash "$RN" --check' 'true'
    mut k09 SUB '{ TL=$(git -C "$MAIN" rev-parse --show-toplevel 2>/dev/null) && [ "$TL" = "$(cd "$MAIN" && pwd -P)" ]; } ||' 'true ||'
    mut k10c SUB '[ "$TL" = "$(cd "$MAIN" && pwd -P)" ]' 'true'
    mut k10b SUB '{ TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ]; } ||' 'true ||'
    mut k10d SUB '[ "$TW" = "$(cd "$W" && pwd -P)" ]' 'true'
    mut k03 SUB '|| [ -z "$(git -C "$W" status --porcelain)" ] ||' '|| true ||'
    mut k46 SUB 'C=$(git -C "$GD" rev-parse -q --verify "$FR^{commit}")' 'C=$(git -C "$GD" rev-parse -q --verify FETCH_HEAD)'
    mut k02 SUB 'if [ -e "$W" ]; then git -C "$W" checkout -q --detach "$C";' 'if [ -e "$W" ]; then true;'
    mut k01 SUB ' && git -C "$GD" update-ref -d "$FR"' ''
    mut k01 SUB "bash '\$RN' --run \$ID \$PC\"" "bash '\$RN' --run \$ID\""
    mut k01 SUB "PC=\$(printf '%s\\n' \"\$PIN_CODE\"" "PC=\$(printf '%s' \"\$PIN_CODE\""
    mut k01 SUB 'worktree add -q --detach "$W" "$C"' 'worktree add -q --detach "$W" HEAD'
    mut k01 SUB 'W=$HOME/work/wt_gbth;' 'W=$HOME/lldvar;'
    mut k05 SUB '| sha256sum -c --quiet - && sha256sum -c --quiet SHA256SUMS )' '| true && sha256sum -c --quiet SHA256SUMS )'
    mut k07 SUB '"$PIN_CODE" | sha256sum -c --quiet - )' '"$PIN_CODE" | true )'
    mut k08 SUB $'\n'"$SLAB_LINE" "'"
    mut k15 SUB 'bash "$RN" --check' 'true'
    mut k01 SUB "env HOME='\$HOME' PATH='\$PATH' bash" "env PATH='\$PATH' bash"
    mut k01 SUB "env HOME='\$HOME' PATH='\$PATH' bash" "env HOME='\$HOME' bash"
    mut k39 SUB '못 띄웠다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; exit 11;' '못 띄웠다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; false;'
    mut k39 SUB 'if [ "$RC" = 11 ]' 'if [ "$RC" = 12 ]'
    mut k40 SUB '[ -s "$R/run.pid" ] || { echo "⛔ 30 초' 'true || { echo "⛔ 30 초'
    mut k40 SUB '못 만들었다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; exit 11;' '못 만들었다 — 시작 여부 미확인 · 감시 줄로 먼저 본다 (다시 내지 않는다)"; false;'
    mut k03 SUB '(시작 안 함)"; fi; false; }' '(시작 안 함)"; fi; true; }'
    mut e01 SUB 'watch_gb_theta_uma_ibb.sh --kgy $ID' 'watch_gb_theta_uma_ibb.sh $ID'
    # 회수 블록
    mut f18 FET 'grep -c . | grep -qx 1 ||' 'true ||'
    mut f19 FET 'grep -c . | grep -qx 1 ||' 'true ||'
    mut f29 FET '[[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "⛔ 런 ID' 'true || { echo "⛔ 런 ID'
    mut f02 FET '! tmux has-session -t =gbthv1 2>/dev/null ||' 'true ||'
    mut f02b FET 'has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직' 'has-session -t gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직'
    mut f03 FET '! { [ -n "$P" ] && kill -0 "$P" 2>/dev/null && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; } ||' 'true ||'
    mut f03b FET ' && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; }' '; }'
    mut f04 FET '[ ! -e "$JD/STOPPED.txt" ] ||' 'true ||'
    mut f45 FET 'if [ -L "$JD/$f" ]; then echo "⛔ 기록이 링크다: $f — 회수하지 않는다"; exit 1' 'if false; then :'
    mut f26 FET '*) echo "⛔ 파일 없음: $f"; exit 1;;' '*) ;;'
    mut f05 FET "grep -q '^RC=0 ' \"\$TD/raw/log/done.txt\" ||" 'true ||'
    mut f06 FET '[ "$(cat "$TD/raw/seal/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"' 'true || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"'
    mut f07 FET 'grep -qx "sealed_sha256=$S1" "$TD/raw/log/progress.txt" && ' ''
    mut f08 FET " && grep -qx 'verdict=봉인 끝' \"\$TD/raw/log/progress.txt\"" ''
    mut f09 FET '"$PIN_IN" | sha256sum -c --quiet - ) || { echo "⛔ 런의 입력' '"$PIN_IN" | true ) || { echo "⛔ 런의 입력'
    mut f10 FET 'grep -qF " · 드라이버 sha256 $DRV_SHA" "$TD/raw/log/node.txt" && ' ''
    mut f11 FET 'grep -qx "실행기 sha256 $RUN_SHA" "$TD/raw/log/node.txt" && ' ''
    mut f12 FET " && grep -q '^MODE=v1-run ' \"\$TD/raw/log/node.txt\"" ''
    mut f64 FET ' && grep -qx "코드 사본 sha256 목록 $CODE_SHA (블록 핀 · 시작 직전 다시 대조)" "$TD/raw/log/node.txt"' ''
    mut f13 FET 'python3 -I -c "$SJ" "$TD/raw/seal/v1_uma_energies.json" "$DRV_SHA" "$CK" ||' 'true ||'
    mut f14 FET 'isinstance(c, dict) and c.get("checkpoint_sha256") == ck),' 'True),'
    mut f58 FET 'isinstance(c, dict) and c.get("checkpoint_sha256") == ck),' '(d.get("annotation") or {}).get("checkpoint_sha256") == ck),'
    mut f59 FET 'isinstance(d, dict) and d.get("driver_sha256") == drv),' '(d.get("annotation") or {}).get("driver_sha256", d.get("driver_sha256")) == drv),'
    mut f60 FET 'd = json.load(fh, object_pairs_hook=nodup)' 'd = json.load(fh)'
    mut f61 FET 'isinstance(c, dict) and c.get("loaded_checkpoint_sha256") == ck))' 'True))'
    mut f62 FET 'k.get("sha256") == ck and ' ''
    mut f65 FET ' and k.get("source") == "loaded_calc"' ''
    mut f15 FET 'python3 -I -c "$RX" scan "${PV[@]}" "$TD/raw/seal/v1_uma_energies.json" ||' 'true ||'
    mut f37b FET '"$TD/raw/seal/v1_uma_energies.json" || { [ $? = 1 ] && echo "⛔ 봉인 안에 홈 경로 · 계정 · 호스트 · IP 가 있다 — 봉인은 고치지 않는다 (sha256 이 바뀐다) · 커밋 안 함 · 이 화면을 보내 주세요"; false; }; }' '"$TD/raw/seal/v1_uma_energies.json" || { [ $? != 1 ] || { echo "⛔ 봉인 안에"; false; }; }; }'
    mut f16 FET 'PV=("$HOME" "$HP" "$GH"' 'PV=("$HP" "$HP" "$GH"'
    mut f36 FET 'PV=("$HOME" "$HP" "$GH"' 'PV=("$HOME" "$HP" "$HP"'
    mut f32b FET '"$USER $AC"' '"$USER"'
    mut f33 FET '"$HN $HS ${HN%%.*}"' '"$HN"'
    mut f51 FET '{ AC=$(id -un 2>/dev/null) && [ -n "$AC" ] ||' '{ AC=$(id -un 2>/dev/null || true); true ||'
    mut f53 FET '{ HN=$(hostname 2>/dev/null || uname -n 2>/dev/null) && [ -n "$HN" ] ||' '{ HN=$(hostname 2>/dev/null || uname -n 2>/dev/null || true); true ||'
    mut f50 FET '{ HS=$(hostname -s 2>/dev/null) && [ -n "$HS" ] ||' '{ HS=$(hostname -s 2>/dev/null || true); true ||'
    mut f49 FET '{ IPS=$(hostname -I 2>/dev/null) && [ -n "${IPS//[[:space:]]/}" ] ||' '{ IPS=$(hostname -I 2>/dev/null || true); true ||'
    mut f49b FET '[ -n "${IPS//[[:space:]]/}" ]' '[ -n "$IPS" ]'
    mut f34b FET '"$IPS")' '"")'
    mut f21b FET '[ "$TW" = "$(cd "$W" && pwd -P)" ]' 'true'
    mut f20 FET '{ TW=$(git -C "$W" rev-parse --show-toplevel 2>/dev/null) && [ "$TW" = "$(cd "$W" && pwd -P)" ] && ST=$(git -C "$W" status --porcelain 2>/dev/null) && [ -z "$ST" ]; } ||' 'true ||'
    mut f20 FET '[ -z "$ST" ]' 'true'
    mut f22 FET '[ ! -e "$W/$DST" ] ||' 'true ||'
    mut f30 FET 'cp -- "$TD/raw/seal/v1_uma_energies.json" "$TD/raw/seal/v1_uma_energies.json.sha256" "$TD/out/"' 'cp -- "$JD/out/v1_uma_energies.json" "$JD/out/v1_uma_energies.json.sha256" "$TD/out/"'
    mut f27 FET 'python3 -I -c "$RX" red "${PV[@]}" "$TD/raw/log" "$TD/out"' 'cp -- "$TD"/raw/log/* "$TD/out/"'
    mut f23 FET 'python3 -I -c "$RX" scan "${PV[@]}" "$TD/out" ||' 'true ||'
    mut f37 FET '"$TD/out" || { [ $? = 1 ] && echo "⛔ 가린 뒤에도 남았다 — 커밋 안 함 (이 화면을 보내 주세요)"; false; }; }' '"$TD/out" || { [ $? != 1 ] || { echo "⛔ 가린 뒤에도 남았다"; false; }; }; }'
    mut f23 FET 'return 1 if hit else 0' 'return 0'
    mut f39 FET 't = ok_name.sub(" ", s)' 't = s'
    mut f52 FET 'run_gb_theta_uma_kgy\.sh(?![A-Za-z0-9_.-])")' 'run_gb_theta_uma_kgy\.sh")'
    mut x01 FET 'ok_name = re.compile(r"(?<![A-Za-z0-9_.-])run_gb' 'ok_name = re.compile(r"run_gb'
    mut f32 FET 'wd = lambda w: re.compile("(?<![A-Za-z0-9])"' 'wd = lambda w: re.compile("(?<![A-Za-z0-9_])"'
    mut f32 FET '+ "(?![A-Za-z0-9])", re.I)' '+ "(?![A-Za-z0-9])")'
    mut f33 FET '("호스트 이름", any(r.search(t) for r in hs))' '("호스트 이름", False)'
    mut f34 FET 'any(r.search(t) for r in ip) or v4.search(t)' 'any(r.search(t) for r in ip)'
    mut f34b FET 'any(r.search(t) for r in ip) or v4.search(t) or ips_in(t)' 'v4.search(t)'
    mut x01 FET 'any(r.search(t) for r in ip) or v4.search(t)' 'v4.search(t)'
    mut x01 FET ' or ips_in(t)' ''
    mut x01 FET ' | {a.exploded for a in mine}' ''
    mut x01 FET '+ "(?![0-9A-Fa-f:])", re.I) for w in lit]' '+ "(?![0-9A-Fa-f:])") for w in lit]'
    mut x01 FET 'CAND = re.compile(r"(?<![0-9A-Za-z_:.])' 'CAND = re.compile(r"'
    mut x01 FET '[:.][0-9A-Fa-f:.]*(?![0-9A-Za-z_:.])")' '[:.][0-9A-Fa-f:.]*")'
    mut x01 FET '{w, w.strip("."), w.strip(":"), w.strip(".:")}' '{w}'
    mut f44 FET '("홈 경로", any(a in s for a in al))' '("홈 경로", False)'
    mut f44 FET '+ re.escape(a) + "(?![A-Za-z0-9._-])"' '+ re.escape(a)'
    mut f44b FET '"(?<![A-Za-z0-9._/-])" + re.escape(a)' 're.escape(a)'
    mut f35 FET 'al.update(hops(x))' 'al.add(x)'
    mut f37c FET 'if not x.startswith("/") or os.path.normpath(x) == "/":' 'if False:'
    mut x01 FET 'if not x.startswith("/") or os.path.normpath(x) == "/":' 'if not x:'
    mut x01 FET 'if not names.split() or not hosts.split() or not mine' 'if not hosts.split() or not mine'
    mut x01 FET ' or not hosts.split() or not mine' ' or not mine'
    mut x01 FET ' or not mine or None in mine:' ' or None in mine:'
    mut x01 FET ' or None in mine:' ':'
    mut x01 FET 'with open(os.path.join(dst, f), "xb") as fh:' 'with open(os.path.join(dst, f), "wb") as fh:'
    mut x01 FET '.encode("utf-8", "surrogateescape"))' '.encode("utf-8", "replace"))'
    mut f01 FET '| xargs sha256sum > RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS )' '| xargs true > RAW_SHA256SUMS )'
    mut f40 FET 'git -C "$W" add -f -- "$DST"' 'git -C "$W" add -- "$DST"'
    mut f41d FET '[ "$(git -C "$W" diff --cached --name-only | LC_ALL=C sort)" = "$L" ] ||' 'true ||'
    mut f41 FET '[ "$(git -C "$W" cat-file blob ":$DST/v1_uma_energies.json" | sha256sum | cut -c1-64)" = "$S1" ] && ' ''
    mut f41b FET ' && git -C "$W" cat-file blob ":$DST/progress.txt" | grep -qx "sealed_sha256=$S1"' ''
    mut f41f FET '[ "$(git -C "$W" diff-tree --no-commit-id --name-only -r "$1" | LC_ALL=C sort)" = "$L" ] && ' ''
    mut f41c FET ' && ( for f in "$TD"/out/*; do [ "$(git -C "$W" rev-parse "$1:$DST/${f##*/}")" = "$(git -C "$W" hash-object --no-filters -- "$f")" ] || exit 1; done )' ''
    mut f41g FET '[ "$(git -C "$W" rev-parse -q --verify "$1^")" = "$2" ] && [ "$(git -C "$W" rev-list --count "$2..$1")" = 1 ]' 'true'
    mut f38b FET '[ "$(git -C "$W" log -1 --format='"'"'%an|%ae|%cn|%ce'"'"' "$1")" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] && ' ''
    mut f38e FET ' && [ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ]' ''
    mut f38e FET '&& V=$(git -C "$W" rev-parse -q --verify HEAD) && vc "$V" "$C0" ""' '&& V=$(git -C "$W" rev-parse -q --verify HEAD)'
    mut f38f FET '[ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ]' '[ "$(git -C "$W" log -1 --format=%B "$1" | grep -c .)" = 3 ]'
    mut f54 FET '[ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ]' '[ "$(git -C "$W" log -1 --format=%B "$1" | head -1)" = "$M1" ] && [ "$(git -C "$W" log -1 --format=%B "$1" | grep -c .)" = 3 ]'
    mut f38 FET 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit' 'git -C "$W" "${GI[@]}" commit'
    mut f38 FET 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" rebase' 'git -C "$W" "${GI[@]}" rebase'
    mut f38c FET '&& N=$(git -C "$W" rev-parse -q --verify HEAD) && vc "$N" "$U" "rebase 뒤 "' '&& N=$(git -C "$W" rev-parse -q --verify HEAD)'
    mut f38d FET ' -c author.name=gbthv1 -c author.email=gbthv1@localhost' ''
    mut f38d FET ' -c committer.name=gbthv1 -c committer.email=gbthv1@localhost' ''
    mut f01 FET 'git -C "$W" "${GI[@]}" commit' 'git -C "$W" commit'
    mut f31 FET 'trap '"'"'rm -rf -- "$TD"'"'"' EXIT && ' ''
    mut f24 FET '{ [ "$U" = "$C0" ] ||' '{ true ||'
    mut f24 FET 'U=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")' 'U=$C0'
    mut f55 FET '{ ! git -C "$W" cat-file -e "$U:$DST" 2>/dev/null || { echo "⛔ 그새 origin 에 $DST 가 생겼다 — 덮지 않는다 (push 안 함 · 이 화면을 보내 주세요)"; false; }; } && ' ''
    mut f56 FET ' && git -C "$W" checkout -q --detach "$C0"' ''
    mut f57 FET 'C0=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")' 'C0=$(git -C "$W" rev-parse -q --verify FETCH_HEAD)'
    mut f63 FET 'git -C "$W" push origin "$P:refs/heads/$B"' 'git -C "$W" push origin "HEAD:refs/heads/$B"'
    mut f01 FET ' -m "$M2"' ''
    mut f01 FET ' && git -C "$W" update-ref -d "$VR" "$P"' ''
    mut f23 FET '&& C0=$(git -C "$W" rev-parse -q --verify "$FR^{commit}") && git -C "$W" update-ref -d "$FR"' '&& C0=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")'
    mut f01 FET '&& U=$(git -C "$W" rev-parse -q --verify "$FR^{commit}") && git -C "$W" update-ref -d "$FR"' '&& U=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")'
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
    mut j10 JUD ' && [[ "$SHA" =~ ^[0-9a-f]{64}$ ]]' ''
    mut j11 JUD 'python3 -I -c "$SJ" "$D/v1_uma_energies.json" "$DV" "$CK" ||' 'true ||'
    mut j11c JUD 'v = json.load(fh, object_pairs_hook=nodup)' 'v = json.load(fh)'
    mut j13 JUD '[ "$(git symbolic-ref -q HEAD)" = "refs/heads/$B" ] ||' 'true ||'
    mut j14 JUD '[[ "$CC" =~ ^[0-9a-f]{40}$ ]] ||' 'true ||'
    mut j15 JUD 'git merge-base --is-ancestor "$CC" "$OT" ||' 'true ||'
    mut j16 JUD ' && ( for f in $(git ls-tree -r --name-only "$CC" -- "$D"); do [ "$(git hash-object --no-filters -- "$f")" = "$(git rev-parse "$CC:$f")" ] || exit 1; done )' ''
    mut j17 JUD ' && [ "$(ls -A "$D" | LC_ALL=C sort)" = "$(git ls-tree --name-only "$CC" "$D/" | sed '"'"'s|.*/||'"'"' | LC_ALL=C sort)" ]' ''
    mut j18 JUD '[ "$(git rev-parse -q --verify "HEAD:$D")" = "$(git rev-parse -q --verify "$CC:$D")" ] ||' 'true ||'
    mut j19 JUD 'isinstance(c, dict) and c.get("checkpoint_sha256") == ck),' '(d.get("annotation") or {}).get("checkpoint_sha256") == ck),'
    mut j19b JUD 'isinstance(c, dict) and c.get("loaded_checkpoint_sha256") == ck))' 'True))'
    mut j19c JUD 'k.get("sha256") == ck and ' ''
    mut j20 JUD 'd = json.load(fh, object_pairs_hook=nodup)' 'd = json.load(fh)'
    mut j21 JUD 'isinstance(d, dict) and d.get("driver_sha256") == drv),' '(d.get("annotation") or {}).get("driver_sha256", d.get("driver_sha256")) == drv),'
    mut j22 JUD '[ "$(git log -1 --format='"'"'%an|%cn'"'"' "$CC")" = "gbthv1|gbthv1" ] && ' ''
    mut j23 JUD ' && [ "$(git diff-tree --no-commit-id --name-only -r "$CC" | LC_ALL=C sort)" = "$(git ls-tree -r --name-only "$CC" -- "$D" | LC_ALL=C sort)" ]' ''
    mut j24 JUD 'OT=$(git rev-parse -q --verify "$FR^{commit}")' 'OT=$(git rev-parse -q --verify FETCH_HEAD)'
    mut j02 JUD ' && git update-ref -d "$FR"' ''
    mut j12 JUD '[[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] && ' ''
    red=0; tot=0
    for i in "${!MT[@]}"; do
      tgt=${MT[$i]}; var=${MV[$i]}; old=${MO[$i]}; new=${MN[$i]}
      want "$tgt" || continue
      tot=$((tot+1)); orig=${!var}; mb=${orig/"$old"/"$new"}
      if [ "$mb" = "$orig" ]; then echo "  ⚠ 변이 $tot ($tgt · $var) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | head -c 60)"; continue; fi
      printf -v "$var" '%s' "$mb"
      b0=$bad; ok0=$ok; F0=$FAILED
      $tgt > "$T/mut_$tot.log" 2>&1
      if [ "$bad" -gt "$b0" ]; then red=$((red+1)); echo "  ✓ 변이 $tot ($tgt · $var) 빨강 — $(printf '%s' "$old" | tr '\n' ' ' | cut -c1-60)"
      else echo "  ✗ 변이 $tot ($tgt · $var) 초록으로 남음 — $(printf '%s' "$old" | tr '\n' ' ' | cut -c1-60)"; fi
      bad=$b0; ok=$ok0; FAILED=$F0; printf -v "$var" '%s' "$orig"
    done
    echo "블록 변이 $red/$tot 빨강"; MRED=$((MRED+red)); MTOT=$((MTOT+tot))
  fi
  if grp runner; then   # 실행기 사본 (임시 저장소 · tools/wad/*.py · 입력 · 정본 폴더) 에 한 자리씩 → FAILFAST=1 --selftest 가 빨강인지
    MR=$T/mrepo; mkdir -p "$MR/tools/wad" "$MR/$INP" "$MR/$RAW"
    cp "$REPO"/tools/wad/*.py "$MR/tools/wad/" && cp "$REPO/$INP"/* "$MR/$INP/" && cp "$REPO/$RAW"/[0-9][0-9]_*.in "$REPO/$RAW/manifest.json" "$REPO/$RAW/SHA256SUMS" "$MR/$RAW/" ||
      { echo "⛔ 변이용 저장소 사본 실패"; exit 2; }
    mut_run() { bash -n "$1" && FAILFAST=1 bash "$1" --selftest; }
    mut_file "$REPO/$RUNNER" "$MR/$RUNNER" $'\nselftest() {' <<'TAB'
m01 홈 링크 검사 끔 ‖ [ "$hp" = "$HOME" ] || ‖ true ||
m02 ~/work/runs 링크 검사 끔 ‖ if [ "$(readlink -m "$RUNS")" != "$RUNS" ]; then ‖ if false; then
m02b 아직 없는 ~/work/runs 를 안 봄 (옛 꼴 · GL R19) ‖ if [ "$(readlink -m "$RUNS")" != "$RUNS" ]; then ‖ if [ -e "$RUNS" ] && [ "$(cd "$RUNS" 2>/dev/null && pwd -P)" != "$RUNS" ]; then
m03 uma python 없음 검사 끔 ‖ [ -x "$PY" ] || ‖ true ||
m04 판 탐침 종료 코드 무시 ‖ [ "$rc" = 0 ] || { say "⛔ uma env ‖ true || { say "⛔ uma env
m05 탐침 줄 개수 안 봄 ‖ if [ "$n" != 1 ] || [ -z "$got" ]; then ‖ if [ -z "$got" ]; then
m06 torch 판 대조 끔 ‖ [ "${got%%+*}" = "$want" ] || ‖ true ||
m07 다른 판 대조 끔 ‖ else [ "$got" = "$want" ] || ‖ else true ||
m08 CUDA 검사 끔 ‖ [ "$cuda" = cuda=1 ] || ‖ true ||
m09 체크포인트 개수 검사 끔 ‖ [ "$n" = 1 ] || { say "⛔ 체크포인트 ‖ true || { say "⛔ 체크포인트
m10 체크포인트 일반 파일 검사 끔 ‖ [ -n "$real" ] && [ -f "$real" ] || ‖ true ||
m11 체크포인트 홈 안 검사 끔 ‖ case $real in "$hp"/*) ;; ‖ case $real in *) ;;
m12 체크포인트 크기 검사 끔 ‖ [ "$sz" = "$CK_BYTES" ] || ‖ true ||
m13 체크포인트 sha256 검사 끔 ‖ [ "$h" = "$CK" ] || ‖ true ||
m14 nvidia-smi 실패 무시 ‖ || { say "⛔ nvidia-smi 실패 (오류 또는 ${SMI_T} 초 넘김) — GPU 를 못 본다"; return 1; } ‖ || true
m15 계산 프로세스 조회 실패 무시 ‖ [ "$arc" = 0 ] || { say "⛔ nvidia-smi 계산 프로세스 조회 실패 (종료 $arc ‖ true || { say "⛔ nvidia-smi 계산 프로세스 조회 실패 (종료 $arc
m16 GPU 장 수 검사 끔 ‖ [ "$n" = 1 ] || { say "⛔ 보이는 GPU ‖ true || { say "⛔ 보이는 GPU
m17 GPU 이름 검사 끔 ‖ case $name in *"$GPU_NAME"*) ;; ‖ case $name in *) ;;
m18 카드 합계 문턱 끔 ‖  || [ "$used" -gt "$GPU_TOTAL_MAX" ] || [ "$big" != 0 ] ‖  || [ "$big" != 0 ]
m19 카드 합계 경계 (≤ → <) ‖ [ "$used" -gt "$GPU_TOTAL_MAX" ] || [ "$big" ‖ [ "$used" -ge "$GPU_TOTAL_MAX" ] || [ "$big"
m20 프로세스 문턱 끔 ‖  || [ "$big" != 0 ] ‖ ∅
m21 프로세스 경계 (< → ≤) ‖ if (f[2] + 0 >= m) c++ ‖ if (f[2] + 0 > m) c++
m22 메모리 모름 검사 끔 ‖ if [ "$unk" != 0 ]; then ‖ if false; then
m23 카드 합계 숫자 검사 끔 ‖ if ! [[ $used =~ ^[0-9]+$ ]] || [ "$used" -gt "$GPU_TOTAL_MAX" ] || [ "$big" ‖ if [ "$used" -gt "$GPU_TOTAL_MAX" ] || [ "$big"
m24 tmux 사본 검사 끔 ‖ if [ "$1" = check ] && tmux has-session -t "=$SESSION" 2>/dev/null; then ‖ if false; then
m25 tmux 이름 앞자리 맞춤 (= 빠짐) ‖ tmux has-session -t "=$SESSION" ‖ tmux has-session -t "$SESSION"
m26 도는 드라이버 검사 끔 ‖ | grep -qE "/work/runs/${SESSION}_[^/]*/out$"; then ‖ | grep -q NEVER_MATCH; then
m27 드라이버 검사가 python 아닌 것도 셈 ‖ case "$(cat /proc/"$x"/comm 2>/dev/null)" in python*) ;; *) continue;; esac ‖ :
m28 다른 실행기 검사 끔 ‖ if argv_is "$x" /run_gb_theta_uma_kgy.sh --run; then ‖ if false; then
m29 실행기가 자기를 셈 ‖ [ "$x" = "$$" ] && continue ‖ :
m30 봉인된 폴더 검사 끔 ‖ if [ -n "$(ls -d "$RUNS"/"${SESSION}"_*/out/v1_uma_energies.json 2>/dev/null)" ]; then ‖ if false; then
m31 끝나지 않은 폴더 검사 끔 ‖ [ -s "$d/done.txt" ] || { say "⛔ 끝나지 않은 ‖ true || { say "⛔ 끝나지 않은
m31b 빈 done.txt 를 끝으로 셈 (-s → -e) ‖ [ -s "$d/done.txt" ] || { say "⛔ 끝나지 않은 ‖ [ -e "$d/done.txt" ] || { say "⛔ 끝나지 않은
m32 실행 때 제 폴더를 셈 ‖ [ "$1" = run ] && [ "${d%/}" = "${R:-}" ] && continue ‖ :
m33 런 ID 꼴 검사 끔 ‖ [[ $ID =~ ^[0-9]{8}_[0-9]{6}$ ]] || { say "⛔ ID 꼴 ‖ true || { say "⛔ ID 꼴
m34 같은 ID 폴더 검사 끔 ‖ [ ! -e "$R" ] || { say "⛔ ~/work/runs/${SESSION}_$ID 가 이미 있다 ‖ true || { say "⛔ ~/work/runs/${SESSION}_$ID 가 이미 있다
m35 실행 때 검사 거부 무시 ‖ > gates.txt 2>&1 || stop 2 "검사 거부 ‖ > gates.txt 2>&1 || true "검사 거부
m36 실행 때 GPU 검사 빠짐 ‖ && ckpt_ok && gpu_ok; } > gates.txt ‖ && ckpt_ok; } > gates.txt
m37 입력 사본 대조 끔 ‖ (cd in && sha256sum -c --quiet SHA256SUMS) > /dev/null 2>&1 || stop 3 ‖ true || stop 3
m38 preflight 거부 무시 ‖ [ "$prc" = 0 ] || stop 2 ‖ true || stop 2
m39 시작 직전 GPU 다시 끔 ‖ { echo "— 시작 직전 GPU 다시"; gpu_ok; } ‖ { echo "— 시작 직전 GPU 다시"; true; }
m40 봉인 · 옆 .sha256 대조 끔 ‖ if ! [[ $want =~ ^[0-9a-f]{64}$ ]] || [ "$want" != "$h" ]; then ‖ if false; then
m41 progress 봉인 대조 끔 ‖ grep -qx "sealed_sha256=$h" out/progress.txt 2>/dev/null || stop 4 ‖ true || stop 4
m42 봉인 칸 대조 끔 ‖ "$PY" -I -c "$SEALCHK" out/v1_uma_energies.json "$CK" "$(sha256sum < "$CDRV" | cut -c1-64)" 2>/dev/null || ‖ true ||
m43 봉인 calc.checkpoint_sha256 안 봄 ‖ c.get("checkpoint_sha256") == sys.argv[2] and  ‖ ∅
m44 봉인 calc.checkpoint.sha256 안 봄 ‖  and ck.get("sha256") == sys.argv[2] ‖ ∅
m45 봉인 체크포인트 source 안 봄 ‖  and ck.get("source") == "loaded_calc" ‖ ∅
m46 드라이버 종료 코드를 4 로 뭉갬 ‖ stop "$rc" "rc=$rc · $got (run.log)" ‖ stop 4 "rc=$rc · $got (run.log)"
m47 종료 6 (훑기 전용) 따로 안 봄 ‖ elif [ "$rc" = 6 ]; then ‖ elif false; then
m48 한도 감시가 드라이버를 안 멈춤 ‖ term_kill "$DPID" ) & WD=$! ‖ true ) & WD=$!
m49 신호 때 드라이버를 안 멈춤 ‖ trap 'term_kill "$DPID"; stop 143 ‖ trap 'stop 143
m50 node.txt 실행기 sha256 안 적음 ‖ echo "실행기 sha256 $(sha256sum "$SELF" | cut -d' ' -f1)" ‖ echo "실행기 sha256 -"
m51 node.txt 판 줄 안 적음 ‖     echo "$VERS_LINE" ‖     echo "판"
m52 체크포인트 위치 변수 안 지움 ‖ unset FAIRCHEM_CACHE_DIR HF_HOME HF_HUB_CACHE HUGGINGFACE_HUB_CACHE XDG_CACHE_HOME ‖ :
m53 드라이버 python -I 빠짐 ‖ "$PY" -I -u "$CDRV" v1-run --src "$R/in" --out "$R/out" --device cuda ‖ "$PY" -u "$CDRV" v1-run --src "$R/in" --out "$R/out" --device cuda
m54 HF_HUB_OFFLINE 안 걸음 ‖ export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 ‖ export HF_HUB_OFFLINE=0 OMP_NUM_THREADS=4
m52b CUDA_VISIBLE_DEVICES 안 지움 (GL R17) ‖ XDG_CACHE_HOME CUDA_VISIBLE_DEVICES ‖ XDG_CACHE_HOME
m55 메모리 모름을 옛 꼴로 (쉼표 없는 줄을 못 봄 · GL R17) ‖ unk=$(printf '%s\n' "$apps" | awk 'NF > 0 && !/^[ \t]*[0-9]+,[ \t]*[0-9]+[ \t]*$/ {c++} ‖ unk=$(printf '%s\n' "$apps" | awk -F', *' 'NF >= 2 && $2 !~ /^[0-9]+$/ {c++}
m56 카드 조회 한도 빠짐 (GL R17) ‖ q=$(timeout -k "$SMI_K" "$SMI_T" nvidia-smi ‖ q=$(nvidia-smi
m57 계산 프로세스 조회 한도 빠짐 (GL R17) ‖ apps=$(timeout -k "$SMI_K" "$SMI_T" nvidia-smi ‖ apps=$(nvidia-smi
m58 결박 탐침 안 돎 (GL R11) ‖ bind_ok || bad=1 ‖ true || bad=1
m59 결박 탐침 종료 코드 안 봄 ‖ if [ "$rc" != 0 ] || [ -n "$why" ] || [ -n "$probs" ] ‖ if [ -n "$why" ] || [ -n "$probs" ]
m60 결박 체크포인트 줄 안 봄 ‖ [ "$(printf '%s\n' "$out" | grep -cxF "bind_ckpt=$CK")" != 1 ] ‖ false
m61 결박 fairchem 판 줄 안 봄 ‖ [ "$(printf '%s\n' "$out" | grep -cxF "bind_fairchem=$WANT_FAIRCHEM")" != 1 ] ‖ false
m62 결박 weights_match 줄 안 봄 ‖ [ "$(printf '%s\n' "$out" | grep -cxF 'bind_weights_match=True')" != 1 ] ‖ false
m63 결박 한도 넘김을 따로 안 알림 ‖ case $rc in 124|137) say "⛔ 결박 탐침이 ‖ case $rc in 999) say "⛔ 결박 탐침이
m64 결박 탐침에 CUDA 보임 ‖ CUDA_VISIBLE_DEVICES= timeout -k "$BIND_K" "$BIND_T" ‖ timeout -k "$BIND_K" "$BIND_T"
m65 앞 검사가 못 넘어도 결박 탐침 돎 ‖ if [ "$bad" = 0 ]; then bind_ok ‖ if true; then bind_ok
m66 TERM 뒤 KILL 안 함 (agy C-P3-2) ‖ kill -KILL "$1" 2>/dev/null; return 0 ‖ return 0
m67 링크된 캐시 하위 폴더 안 셈 (find -L 빠짐 · agy C-P3-3) ‖ find -L "$d" -name uma-s-1p1.pt ‖ find "$d" -name uma-s-1p1.pt
m68 같은 실제 파일을 두 번 셈 (겹침 제거 빠짐 · agy C-P3-3) ‖  | while IFS= read -r d; do readlink -f "$d" || printf '%s\n' "$d"; done | sort -u ‖  | sort -u
m69 결박 탐침을 홈 밖에서 돌림 ‖ out=$(cd "$HOME" && CUDA_VISIBLE_DEVICES= ‖ out=$(CUDA_VISIBLE_DEVICES=
m70 실행 중 카드 표본 한도 빠짐 (GL R17) ‖       timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,memory.used ‖       nvidia-smi --query-gpu=index,memory.used
m71 실행 중 계산 프로세스 표본 한도 빠짐 (GL R17) ‖       ap=$(timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-compute-apps ‖       ap=$(nvidia-smi --query-compute-apps
m72 node.txt GPU 줄 한도 빠짐 (GL R17) ‖     timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,driver_version ‖     nvidia-smi --query-gpu=index,name,driver_version
m73 제한 갈래가 종료 코드를 안 봄 (종료 2 + 그 문구도 통과) ‖ if [ "$arc" = 1 ] && [ "$apps" = "$RESTRICTED_MSG" ]; then ‖ if [ "$apps" = "$RESTRICTED_MSG" ]; then
m74 제한 갈래가 문구를 안 봄 (종료 1 다른 오류도 통과) ‖  && [ "$apps" = "$RESTRICTED_MSG" ]; then ‖ ; then
m75 제한 갈래 합계 문턱 끔 ‖ if ! [[ $used =~ ^[0-9]+$ ]] || [ "$used" -gt "$GPU_TOTAL_MAX" ]; then ‖ if false; then
m76 제한 갈래 사용률 문턱 끔 ‖ if [ "$umax" -gt "$UTIL_MAX" ]; then ‖ if false; then
m77 사용률 경계 (≤ → <) ‖ if [ "$umax" -gt "$UTIL_MAX" ]; then ‖ if [ "$umax" -ge "$UTIL_MAX" ]; then
m78 사용률 최대가 첫 표본만 ‖ [ "$u" -gt "$umax" ] && umax=$u ‖ [ "$i" = 1 ] && umax=$u
m79 사용률 정수 한 줄 검사 끔 ‖ [[ $u =~ ^[0-9]+$ ]] || { say "⛔ GPU 사용률 표본이 ‖ true || { say "⛔ GPU 사용률 표본이
m80 사용률 조회 실패 무시 ‖ { say "⛔ GPU 사용률 조회 실패 (제한 갈래 · 오류 또는 ${SMI_T} 초 넘김) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1; } ‖ true
m81 사용률 조회 한도 빠짐 ‖ u=$(timeout -k "$SMI_K" "$SMI_T" nvidia-smi ‖ u=$(nvidia-smi
m82 사용률 표본 하나만 ‖ for i in $(seq "$UTIL_N"); do ‖ for i in 1; do
m83 사용률 표본 간격 빠짐 ‖ [ "$i" = 1 ] || sleep "$UTIL_EVERY" ‖ :
m84 node.txt 에 제한 갈래 줄 안 적음 ‖     if [ "$GPU_MODE" = restricted ]; then ‖     if false; then
m85 chain.log 에 제한 갈래 줄 안 적음 ‖ [ "$GPU_MODE" = restricted ] || return 0 ‖ return 0
m86 실행 중 표본이 제한 문구에서 사용률로 안 감 ‖ if [ "$ac" = 1 ] && [ "$ap" = "$RESTRICTED_MSG" ]; then ‖ if false; then
m87 실행 중 사용률 표본 한도 빠짐 ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,utilization.gpu ‖ nvidia-smi --query-gpu=index,utilization.gpu
m88 결박 탐침 KILL 빠짐 (GM P3) ‖ timeout -k "$BIND_K" "$BIND_T" ‖ timeout "$BIND_T"
m89 카드 조회 KILL 빠짐 (GM P3) ‖ q=$(timeout -k "$SMI_K" "$SMI_T" nvidia-smi ‖ q=$(timeout "$SMI_T" nvidia-smi
m90 결박 한도 넘김이 KILL (137) 을 안 셈 ‖ case $rc in 124|137) ‖ case $rc in 124)
m91 봉인 loaded_checkpoint_sha256 안 봄 (GM P2-c) ‖ c.get("loaded_checkpoint_sha256") == sys.argv[2] and d.get("driver_sha256") ‖ d.get("driver_sha256")
m92 봉인 최상위 driver_sha256 안 봄 (GM P2-c) ‖  and d.get("driver_sha256") == sys.argv[3] ‖ ∅
m93 봉인 중복 키 허용 (GM P2-c) ‖ , object_pairs_hook=nodup) ‖ )
m94 드라이버가 코드 사본이 아닌 worktree 에서 (GM P2-d) ‖ CDRV=$R/code/tools/wad/gb_theta_uma.py ‖ CDRV=$DRV
m95 첫 코드 사본 대조 끔 (GM P2-d) ‖ { echo "— 코드 사본 (code/ · 핀 여섯 = 블록 핀)"; code_ok; } ‖ { echo "— 코드 사본 (code/ · 핀 여섯 = 블록 핀)"; true; }
m96 시작 직전 코드 사본 대조 끔 (GM P2-d) ‖ { echo "— 시작 직전 코드 사본 다시 (code/ · 핀 여섯 = 블록 핀)"; code_ok; } ‖ { echo "— 시작 직전 코드 사본 다시 (code/ · 핀 여섯 = 블록 핀)"; true; }
m97 코드 사본 목록을 PC 와 안 맞댐 (GM P2-d) ‖ [ "$(printf '%s\n' "$l" | sha256sum | cut -c1-64)" = "$PC" ] && return 0 ‖ return 0
m98 PC 꼴 검사 끔 (GM P2-d) ‖ [[ $PC =~ ^[0-9a-f]{64}$ ]] || ‖ true ||
m100 드라이버에 --ckpt_sha256 안 넘김 (GM P2-d) ‖  --device cuda --ckpt_sha256 "$CK" >> run.log ‖  --device cuda >> run.log
m101 정본 대조 폴더 사본 안 만듦 (GM P2-d) ‖   cp -- "$REPO/$V1REF"/[0-9][0-9]_*.in ‖   true || cp -- "$REPO/$V1REF"/[0-9][0-9]_*.in
TAB
    echo "실행기 변이 누계 $MRED/$MTOT 빨강"
  fi
  if grp gen; then   # 생성기 사본 — REPO_DEFAULT 를 이 저장소로 두고 selftest
    mkdir -p "$T/gen"
    mut_run() { "$PY3" -I -c 'import importlib.util, sys
s = importlib.util.spec_from_file_location("pins_mut", sys.argv[1]); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.REPO_DEFAULT = sys.argv[2]; sys.exit(m.selftest())' "$1" "$REPO"; }
    mut_file "$REPO/$GEN" "$T/gen/theta_v1_kgy_pins.py" $'\ndef selftest():' <<'TAB'
g01 .in 17 개 검사 끔 ‖ if len(ins) != 17: ‖ if len(ins) < 0:
g02 SHA256SUMS = 입력 파일 대조 끔 ‖ if sums != in_sha: ‖ if False:
g03 드라이버 STAGE1_MANIFEST 대조 끔 ‖ if _const(drv_text, "STAGE1_MANIFEST_SHA256", r'"[0-9a-f]{64}"') != man: ‖ if False:
g04 드라이버 STAGE1_SUMS 대조 끔 ‖ if _const(drv_text, "STAGE1_SUMS_SHA256", r'"[0-9a-f]{64}"') != sm: ‖ if False:
g05 원장 sha256 대조 끔 ‖ if led.get("sha256") != ck or led.get("bytes") != ck_bytes: ‖ if led.get("bytes") != ck_bytes:
g06 원장 bytes 대조 끔 ‖ if led.get("sha256") != ck or led.get("bytes") != ck_bytes: ‖ if led.get("sha256") != ck:
g07 판 = 결정 ⑤ 대조 끔 ‖ if got != [want[k]]: ‖ if False:
g08 결정 active 검사 끔 ‖ if len(hit) != 1 or hit[0].get("decision_state") != "active": ‖ if len(hit) != 1:
g09 결정 ⑤ 체크포인트 대조 끔 ‖ if ck[:16] not in five or f"{ck_bytes:,} B" not in five: ‖ if False:
g10 모듈 닫힘이 드라이버에서 멈춤 ‖ todo += [x for x in top if os.path.exists(os.path.join(wad, x + ".py"))] ‖ todo += []
g11 표지 두 번 허용 ‖ if len(idx) != 1: ‖ if not idx:
g12 다른 표지가 먼저여도 허용 ‖ if j is None or any(lines[k].startswith(MARKS[o][0]) for o in MARKS for k in range(idx[0] + 1, j)): ‖ if j is None:
g13 낡음을 못 알아봄 ‖ stale = [k for k, (i, j) in spans.items() if "\n".join(lines[i:j + 1]) != want[k]] ‖ stale = []
g14 GK 바뀜을 그대로로 ‖ return "GK 그대로" if gk[rel] == h else f"새 핀 (GK 뒤 바뀜 · GK `{gk[rel][:16]}…`)" ‖ return "GK 그대로"
g15 코드 핀에서 실행기 빠짐 ‖ code = [RUNNER_REL] + code ‖ code = code
g16 PIN_IN 에서 manifest 빠짐 ‖ pin_in = "\n".join([f"{b['man']}  manifest.json", f"{b['sums']}  SHA256SUMS"] ‖ pin_in = "\n".join([f"{b['sums']}  SHA256SUMS"]
g17 회수 핀에서 RUN_SHA 빠짐 ‖ f"RUN_SHA={b['code_sha'][RUNNER_REL]}\nCODE_SHA= ‖ f"CODE_SHA=
g18 SHA256SUMS 중복 줄 검사 끔 ‖ if not m or m.group(2) in sums: ‖ if not m:
g19 실행기 CODE_FILES = 코드 핀 목록 대조 끔 (GM P2-d) ‖ if run_code != code: ‖ if False:
g20 회수 핀에서 CODE_SHA 빠짐 (GM P2-d) ‖ \nCODE_SHA={code_list_sha(b)} ‖ ∅
g21 CODE_SHA 를 줄 끝 없이 (블록 printf '%s\n' 꼴과 다름) ‖ "".join(f"{b['code_sha'][r]}  {r}\n" for r in b["code"]) ‖ "\n".join(f"{b['code_sha'][r]}  {r}" for r in b["code"])
TAB
  fi
  echo "θ V1 kgy 변이 $MRED/$MTOT 빨강 (블록 · 실행기 · 생성기)"; [ "$MRED" = "$MTOT" ]; exit $?
fi

# ───────────────────────────── 구조 (블록 글 · 문서 · 핀)
CUR=""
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
WDOC='`watch -n 30 '"'"'bash $HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh --kgy <ID>'"'"'`'
WSUB='watch -n 30 '"'"'bash \$HOME/work/wt_gbth/tools/wad/watch_gb_theta_uma_ibb.sh --kgy $ID'"'"
chk "구조: 세 블록 첫 줄 set +H" eval '[ "$(head -1 <<< "$SUB0")" = "set +H" ] && [ "$(head -1 <<< "$FET0")" = "set +H" ] && [ "$(head -1 <<< "$JUD0")" = "set +H" ]'
chk "구조: 세 블록 bash -n" eval 'bash -n <(printf "%s\n" "$SUB0") && bash -n <(printf "%s\n" "$FET0") && bash -n <(printf "%s\n" "$JUD0")'
chk "구조: 둘째 줄 — 제출 'GPU run (CPU 계산 아님)' · 회수 '검사용 · run 아님' · 판정 '클라우드'" eval 'sed -n 2p <<< "$SUB0" | grep -q "^# GPU run (CPU 계산 아님)" && sed -n 2p <<< "$FET0" | grep -q "^# 검사용 · run 아님" && sed -n 2p <<< "$JUD0" | grep -q "^# 클라우드"'
chk "구조: 판 = claude/evac-2026-12-16" eval 'grep -q "^B=claude/evac-2026-12-16;" <<< "$SUB0" && grep -q "^B=claude/evac-2026-12-16;" <<< "$FET0"'
chk "구조: 핀 = 생성기가 지금 저장소에서 낸 값 (theta_v1_kgy_pins.py --check 0 — 손으로 쓴 핀 없음)" eval '"$PY3" -I "$REPO/$GEN" --check > /dev/null'
chk "구조: push 는 회수 블록 마지막 줄 끝에만 (인증 줄 뒤 없음) · 제출 · 판정 블록엔 push 없음" eval '[ "$(grep -cF "git -C \"\$W\" push" <<< "$FET0")" = 1 ] && tail -1 <<< "$FET0" | grep -qE "&& git -C \"\\\$W\" push origin \"\\\$P:refs/heads/\\\$B\"$" && ! grep -qE "git[^|;&]* push" <<< "$SUB0$JUD0"'
chk "구조: Slurm 명령 (sbatch · squeue · sacct · scancel) · --loop 없음 · CPU run 없음 (pw.x · mpirun)" eval '! grep -qE "(^|[^a-z])(sbatch|squeue|sacct|scancel|pw\.x|mpirun)([^a-z]|$)" <<< "$SUB0$FET0$JUD0" && ! grep -q -- "--loop" <<< "$SUB0$FET0$JUD0"'
chk "구조: tmux 는 이름 정확히 (has-session -t =gbthv1 만) · 새 세션 -s gbthv1 · 명령에 HOME · PATH" eval '[ "$(grep -o "has-session -t [^ ]*" <<< "$SUB0$FET0" | sort -u)" = "has-session -t =gbthv1" ] &&
  grep -qF "tmux new-session -d -s gbthv1 \"env HOME='"'"'\$HOME'"'"' PATH='"'"'\$PATH'"'"' bash '"'"'\$RN'"'"' --run \$ID \$PC\"" <<< "$SUB0"'
chk "구조: 감시 줄 — 문서 §3 = 제출 블록 끝 줄 (ID 자리만) · 감시 스크립트가 --kgy <ID> 를 받는다" eval 'grep -qxF -- "$WDOC" "$DOC" && grep -qF -- "$WSUB" <<< "$SUB0" && grep -qF -- "--kgy) HOSTMODE=kgy; main" "$REPO/$WATCH"'
chk "구조: ~/lldvar (MAIN) 는 받기 · worktree add 만 (체크아웃 · 파일 안 건드림) · 회수 · 판정 블록엔 MAIN 없음" eval '! grep -qE "git -C \"\\\$MAIN\" (checkout|switch|reset|pull|merge|rebase|clean|stash|add |commit)" <<< "$SUB0" && ! grep -q "MAIN" <<< "$FET0$JUD0" &&
  [ "$(grep -oE "git -C \"\\\$MAIN\" [a-z-]+" <<< "$SUB0" | sort -u | tr "\n" " ")" = "git -C \"\$MAIN\" rev-parse git -C \"\$MAIN\" worktree " ] &&
  grep -qF "if [ -e \"\$W\" ]; then GD=\$W; else GD=\$MAIN; fi;" <<< "$SUB0" &&
  [ "$(grep -oE "git -C \"\\\$GD\" [a-z-]+" <<< "$SUB0" | sort -u | tr "\n" " ")" = "git -C \"\$GD\" fetch git -C \"\$GD\" rev-parse git -C \"\$GD\" update-ref " ]'
chk "구조: 문서에 주소 · 계정 꼴 · 홈 절대 경로 · 소수 셋째 자리 숫자 없음" doc_clean
chk "구조: §1 카드 인용 = 카드 글자 그대로 (조각 12 개 이상)" quotes_ok
chk "구조: 판정 블록 — HEAD 의 open_items · 카드 git grep · v1-judge 인자 · CARD · LEDGER" eval 'grep -qF "git grep -qF \"\$SHA\" HEAD -- kb/open_items.md && git grep -qF \"\$SHA\" HEAD -- \"\$CARD\"" <<< "$JUD0" &&
  grep -qF "v1-judge --sealed \"\$D/v1_uma_energies.json\" --sha256 \"\$SHA\" --json \"\$O/v1_gates.json\"" <<< "$JUD0" && grep -qF "CARD=$CARD;" <<< "$JUD0" && grep -qF "LEDGER=$LEDGER;" <<< "$JUD0"'
fet_struct_ok() {  # 회수 블록 꼴 (GL R2 · R3 · R4 · R16) — 글자로 본다 (동작은 f 사례 · 변이가 본다)
  local first snap rest
  first=$(grep -n '^{ ( TD=' <<< "$FET0" | cut -d: -f1)
  [ "$(grep -c '^{ ( TD=' <<< "$FET0")" = 1 ] || { echo "부분 셸 첫 줄이 하나가 아니다"; return 1; }
  # R4: 임시 폴더 · trap 은 부분 셸 첫 줄 (mktemp → readonly → trap EXIT) · 그 앞 (윗단 셸) 에 mktemp · trap · TMP 없음 · 블록 어디에도 $TMP 없음
  grep -qxF '{ ( TD=$(mktemp -d) && readonly TD && trap '"'"'rm -rf -- "$TD"'"'"' EXIT && mkdir "$TD/raw" "$TD/raw/seal" "$TD/raw/log" "$TD/out" \' <<< "$FET0" || { echo "첫 줄 꼴"; return 1; }
  ! head -n "$((first - 1))" <<< "$FET0" | grep -qE '(^|[;&|({ ])(trap|mktemp)( |$)|(^|[^A-Za-z0-9_])TMP=' || { echo "윗단에 trap · mktemp · TMP"; return 1; }
  ! grep -qF '$TMP' <<< "$FET0" || { echo "\$TMP 남음"; return 1; }
  # R2: 런 폴더는 사본 고리에서 한 번만 읽는다 — 고리 뒤에 "$JD/…" 는 입력 사본 대조 (cd "$JD/in") 뿐
  snap=$(grep -n '^    done \\$' <<< "$FET0" | cut -d: -f1)
  [ "$(grep -c '^    done \\$' <<< "$FET0")" = 1 ] || { echo "사본 고리 끝이 하나가 아니다"; return 1; }
  grep -qF 'elif [ -f "$JD/$f" ]; then cp -- "$JD/$f" "$TD/raw/$d/${f#out/}" || exit 1' <<< "$FET0" || { echo "사본 cp 꼴"; return 1; }
  rest=$(tail -n "+$((snap + 1))" <<< "$FET0")
  [ "$(grep -oE '"\$JD/[^"]*"' <<< "$rest" | sort -u)" = '"$JD/in"' ] || { echo "고리 뒤 런 폴더 읽기: $(grep -oE '"\$JD/[^"]*"' <<< "$rest" | sort -u | tr '\n' ' ')"; return 1; }
  grep -qF 'cp -- "$TD/raw/seal/v1_uma_energies.json" "$TD/raw/seal/v1_uma_energies.json.sha256" "$TD/out/"' <<< "$rest" || { echo "봉인 사본 cp 꼴"; return 1; }
  # R3: 가림 · 누출 검사는 RX 하나 (python3 -I) — 봉인 훑기 · 가림 · 사본 훑기 세 번
  [ "$(grep -c 'python3 -I -c "$RX" ' <<< "$FET0")" = 3 ] || { echo "RX 부름 수"; return 1; }
  # R16: add -f · 커밋 · rebase 는 env -u (넷) + GI (이름 셋 다 gbthv1) · 이름은 gbthv1 만
  grep -qF 'git -C "$W" add -f -- "$DST"' <<< "$FET0" && ! grep -qE 'git -C "\$W" add( -- | [^-])' <<< "$FET0" || { echo "add -f"; return 1; }
  grep -qF 'GI=(-c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost)' <<< "$FET0" || { echo "GI 꼴"; return 1; }
  [ "$(grep -o 'git -C "$W" "${GI\[@\]}" [a-z]*' <<< "$FET0" | sort | tr '\n' ' ')" = 'git -C "$W" "${GI[@]}" commit git -C "$W" "${GI[@]}" rebase ' ] || { echo "GI 쓰는 곳"; return 1; }
  [ "$(grep -o 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI\[@\]}" [a-z]*' <<< "$FET0" | sort | tr '\n' ' ')" = \
    'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" rebase ' ] || { echo "env -u"; return 1; }
  [ "$(grep -oE "(user|author|committer)\.name=[A-Za-z0-9]+" <<< "$FET0" | sort -u | tr '\n' ' ')" = "author.name=gbthv1 committer.name=gbthv1 user.name=gbthv1 " ] || { echo "이름"; return 1; }
}
r20_ok() {  # GL R20 (C-P2-3): 시험이 블록에 주는 PATH 에서 python3 = 이 시험을 부른 python3 (venv 를 떨구면 판정 블록이 numpy 없는 시스템 python 으로 간다)
  local CUR=$T/r20 got
  mkdir -p "$CUR/bin"
  got=$(env -i PATH="$(ENVP)" bash -c 'command -v python3')
  [ "$got" = "$PY3" ] || [ "$(readlink -f "$got")" = "$(readlink -f "$PY3")" ] && [ "$(dirname "$got")" = "$(dirname "$PY3")" ] || { echo "블록 PATH 의 python3 = $got ≠ $PY3"; return 1; }
}
sess_ref_ok() {  # GM P2-b: 받기는 다 이 세션 전용 ref (+refs/heads/$B:$FR) — FETCH_HEAD 를 안 읽는다 · 문서에 옛 꼴 (push origin HEAD · rebase FETCH_HEAD · 가지 없는 pull) 없음
  local all="$SUB0"$'\n'"$FET0"$'\n'"$JUD0" bad
  ! grep -q FETCH_HEAD <<< "$all" || { echo "블록에 FETCH_HEAD"; return 1; }
  [ "$(grep -c 'fetch -q origin' <<< "$all")" = 4 ] && [ "$(grep -o 'fetch -q origin [^ ]*' <<< "$all" | sort -u)" = 'fetch -q origin "+refs/heads/$B:$FR"' ] || { echo "받기 꼴"; return 1; }
  [ "$(grep -c 'FR=refs/gbthv1/fetch-' <<< "$all")" = 3 ] && [ "$(grep -c 'VR=refs/gbthv1/verified-' <<< "$FET0")" = 1 ] || { echo "세션 ref 이름"; return 1; }
  ! grep -qF "push origin HEAD" "$DOC" && ! grep -qF "rebase -q FETCH_HEAD" "$DOC" || { echo "옛 꼴 (push HEAD · rebase FETCH_HEAD)"; return 1; }
  bad=$(grep -n "git pull" "$DOC" | grep -vF "git pull --ff-only origin claude/evac-2026-12-16")
  [ -z "$bad" ] || { echo "가지 없는 git pull: $bad"; return 1; }
  sed -n '/^## 5\. 판정 블록/,$p' "$DOC" | grep -qF "git pull --ff-only origin claude/evac-2026-12-16" || { echo "§5 의 가지 적은 pull"; return 1; }
}
sj_same() {  # GM P2-c: 회수 · 판정 블록의 봉인 칸 검사 (SJ) 가 같은 글 — 첫 줄 (머리말) 만 다르다
  local a b
  a=$(sed -n "/^SJ='/,/'\$/p" <<< "$FET0" | tail -n +2); b=$(sed -n "/^SJ='/,/'\$/p" <<< "$JUD0" | tail -n +2)
  [ -n "$a" ] && [ "$a" = "$b" ] && [ "$(grep -c . <<< "$a")" -ge 20 ]
}
chk "구조: 받기는 이 세션 전용 ref 셋 (+refs/heads/\$B:\$FR · 회수 검증 ref VR) · 블록에 FETCH_HEAD 없음 · 문서에 push origin HEAD · rebase FETCH_HEAD · 가지 없는 git pull 없음 (GM P2-b · P2-a)" sess_ref_ok
chk "구조: 봉인 칸 검사 (SJ) — 회수 · 판정 블록이 같은 글 (GM P2-c)" sj_same
chk "구조: 회수 블록 (GL R2 · R3 · R4 · R16) — trap · 임시 폴더는 부분 셸 첫 줄 · 런 폴더는 사본 고리에서 한 번 · 가림 RX 셋 · add -f · env -u + 이름 gbthv1 (셋)" fet_struct_ok
chk "구조: 시험 PATH (GL R20 · C-P2-3) — 블록 환경의 python3 = 시험을 부른 python3" r20_ok
chk "구조: 제출 블록 둘째 줄 — CPU 결박 탐침은 검사용 · run 아님 · 실행기 BIND_T 초 뒤 자동 종료 (같은 값)" eval 'BT=$(sed -n "s/^BIND_T=\([0-9]*\).*/\1/p" "$REPO/$RUNNER") && [ -n "$BT" ] && sed -n 2p <<< "$SUB0" | grep -qF "CPU 결박 탐침은 검사용 · run 아님 · $BT 초 뒤 자동 종료"'
chk "구조: 제출 블록 — 사본 확인 (①) 이 판 받기 (②) 보다 먼저" eval '[ "$(grep -n "has-session" <<< "$SUB0" | head -1 | cut -d: -f1)" -lt "$(grep -n "fetch -q origin" <<< "$SUB0" | head -1 | cut -d: -f1)" ]'
chk "구조: 제출 블록 ④ = 실행기 --check · 실행기에 --check · --run 이 있다" eval 'grep -qF "bash \"\$RN\" --check" <<< "$SUB0" && grep -q "^  --check) check;;" "$REPO/$RUNNER" && grep -q "^  --run) " "$REPO/$RUNNER"'

for c in $CASES; do want "$c" && "$c"; done
echo "θ V1 kgy 블록 시험 $ok/$((ok+bad))${FAILED:+ · 실패:$FAILED}"
[ "$bad" = 0 ]
