#!/usr/bin/env bash
# =============================================================================
# test_theta_v1_kgy_block.sh — DEM 03 θ 카드 V1 단독 kgy 블록 넷 (kgy 제출 · kgy 회수 · kgy push · 클라우드 판정) 가짜 HOME 시험
#
#   bash tools/wad/test_theta_v1_kgy_block.sh            # 구조 + 제출 · 회수 · 판정 양성 · 음성 + 끝-끝 (제출 → 가짜 tmux 안 실제 실행기 (LJ · CPU) → 감시 → 회수 → push → 판정)
#   bash tools/wad/test_theta_v1_kgy_block.sh --mutate   # 블록 · 실행기 · 핀 생성기의 검사를 한 자리씩 깨서 빨개지는지 → '변이 k/K 빨강'
#   KEEP=1 · ONLY="k01 f03" · VERBOSE=1 · SCREENS=<폴더> (끝-끝 감시 화면 두 장) · MUT_ONLY="block runner gen" · DOC=<다른 md> · S2DOC=<다른 2 단계 회수 문서>
#
# 블록 원문은 kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md 의 네 절
# ('## 2. 제출 블록' · '## 4. 회수 블록' · '## 4-1. push 블록' · '## 5. 판정 블록') 첫 ```bash 울타리에서 그대로 읽는다 (고치지 않는다).
# x03 (GV) 은 2 단계 회수 문서 (kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md) 의 push 블록도 읽는다 — 마지막 문 · 보기 (GV) 가 세 곳 (θ §4 · §4-1 · 2 단계 push) 에서 같은 글인지.
# x05 (Codex · agy GV 회신) 도 읽는다 — IPv6 찾기 글이 네 곳 (2 단계 회수 rd.py · push lc.py · θ §4 · §4-1 의 RX) 에서 같은지 · 보낼 곳 대조 (ours) · 원격 끝 읽기 (rb) 줄이 2 단계 push 블록과 같은 글인지 (주소 꼴 하나하나의 사례는 2 단계 시험틀의 gvurl) · 글자 그대로 검사 (RX) 와 그 인자 줄이 §4 = §4-1 인지.
# x03b 는 기록을 찍는 코드 다섯 (gb_theta_uma · gb_rigid_separation · gb_csl_bicrystal · relax_uma_d3 · 실행기) 의 글자가 GV 의 정한 글자 (SYM) 안인지 본다.
#
# 가짜: HOME (메인 클론 ~/Yonghoon-DEM-DFT · 그 linked worktree ~/lldvar (다른 잡이 쓰는 판 · 표지) · bare origin ·
#   tmux (세션 표지 · has-session -t =이름 은 정확히 · = 없으면 앞자리 맞춤 · new-session 은 명령을 서버 환경 (다른 HOME · 짧은 PATH) 의 sh -c 로 뒤에서 돌림) ·
#   nvidia-smi (장 · 합계 · 계산 프로세스 · 도는 드라이버 PID 를 1,530 MiB 로) · sha256sum (1,173,759,575 B 파일 하나만 가짜 sha256 · 나머지는 진짜) ·
#   uma python (판 탐침 = 가짜 판 · 결박 탐침 = 가짜 줄 (mock/bind · 종료 mock/bind_rc · 부른 인자 mock/bind_calls) ·
#     드라이버 = 시스템 python3 + ase LJ · CPU 뒤 봉인에 체크포인트 기록 (sha256 = 원장 · source loaded_calc · 경로 ~)) ·
#   id -un · getent passwd · hostname (가짜 계정 · 홈 · 호스트 synth-node-07 · 주소 192.0.2.77 · 2001:db8::77 — 회수 블록의 가림 · 누출 검사가 읽는다 ·
#     mock/id_fail · hostname_fail + uname_fail · hostname_s_fail · hostname_I_fail · hostname_I_empty 로 조회 실패 꼴) · nvidia-smi 제한 갈래 (mock/apps_restricted · util — 사용자 결정 12-17) ·
#   체크포인트 (빈 희소 파일 · HF 캐시 꼴 링크) · 판정 흐름 시험 (j*) 의 python3 (v1-judge 부름만 흉내 — 표의 V1_pass 는 끝 코드에 맞춘다 · MOCK_V1P 로 어긋나게 · 원장 읽기는 진짜) ·
#   git (push 블록 앞에만 · $GSH) — 'remote get-url' 이 찍는 이 시험 origin 의 로컬 경로만 우리 GitHub 주소로 바꿔 찍는다 (블록 글은 그대로 · 그 밖의 주소는 진짜 git 이 찍은 그대로라 블록이 멈춘다 · 받기 · push 는 로컬 경로로) ·
#     + push 뒤 원격이 움직임 · ls-remote 실패 · 검사용 blob 꺼내기 실패 (Codex GV P0-1 · P1-1) ·
#   git 고장 (mk_git_fault — 이 세션 전용 ref 길: 받기 뒤 실패 · 지우기 전 바뀜 · for-each-ref 빈 값 · 실패 · GN P2-2) · 가짜 origin 에 이 문서도 (판정 블록이 실행 판의 PIN_CODE 를 읽는다 · GN P2-6)
#   진짜 무효 런 대역 봉인 (mk_realvoid · mock/void_standin — 가짜 sha256sum 이 표준 입력으로 그 글을 받으면 카드의 무효 봉인 sha256 · GS-B) · 실행기가 시작 검사의 GPU 문턱에서 멈춘 폴더 템플릿 (mk_gs_tmpl — 진짜 실행기 · GS-B) ·
#   보통 사례의 §2 · §4 는 VOID 를 비운 사본 (SUB · FET — 무효 런 먼저가 진짜 무효 런 폴더를 요구해서 · GS-B) · 진짜 VOID 줄은 구조 void_ok · k49e · f80e · j37c · k50 · f84f
# 진짜: bash · coreutils · git · 실행기 run_gb_theta_uma_kgy.sh · 드라이버 gb_theta_uma.py (v1-run · v1-judge) · 감시 watch_gb_theta_uma_ibb.sh --kgy ·
#   핀 생성기 theta_v1_kgy_pins.py — 저장소 파일 그대로 가짜 origin 에 넣는다
# 못 하는 것: 진짜 tmux 서버 (이미 떠 있는 서버의 환경 · remain-on-exit) · 진짜 UMA · GPU · nvidia-smi 출력 꼴 · 1.17 GB 해시 · push 자격 증명 ·
#   진짜 UMA 봉인의 v1-judge 통과 / 못 넘음 (가짜 LJ 봉인은 v1-judge 가 거부 — 끝-끝은 그 거부까지 · 종료 0 / 1 길은 가짜 python3 로 블록 흐름만) ·
#   KST 자정 (UTC 15:00) 을 넘어 돌리면 판정 사례의 폴더 날짜가 갈린다
# 블록 환경의 PATH = 가짜 bin + 이 시험을 부른 python3 의 폴더 (venv 를 떨구지 않는다 · GL R20) + /usr/local/bin:/usr/bin:/bin
# PID 이름공간 안에서 돈다 (확인 블록 시험과 같은 꼴 · GV) — 사본 검사가 기계의 다른 프로세스를 안 보게 · setpriv 로 DAC override 를 뺀다 (권한 000 사례가 진짜로 막히게 — 아니면 그 사례는 '준비 오류' 로 빨강)
# --mutate 는 과녁 사례가 고치지 않은 블록에서 초록일 때만 그 변이를 센다 (아니면 '빨강' 이 거짓이다)
# =============================================================================
set -u
if [ "${THV1_NS:-}" != 1 ]; then
  DROP=(); command -v setpriv > /dev/null 2>&1 && DROP=(setpriv --bounding-set -dac_override,-dac_read_search,-fowner)
  for NS in "unshare -Urfp --kill-child --mount-proc" "unshare -pf --kill-child --mount-proc"; do
    [ "${#DROP[@]}" -gt 0 ] && $NS "${DROP[@]}" true 2>/dev/null && exec $NS "${DROP[@]}" env THV1_NS=1 bash "$0" "$@"
    $NS true 2>/dev/null && exec $NS env THV1_NS=1 bash "$0" "$@"
  done
  echo "⚠ PID 이름공간을 못 만든다 — 같은 기계의 다른 θ V1 시험 · 실행기 프로세스가 사본 검사 사례를 빨갛게 할 수 있다"
fi
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=${DOC:-$REPO/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md}
BR=claude/friendly-meitner-lldvar   # 회수 (§4) · push (§4-1) · 판정 (§5) 이 받는 가지 (GV)
SBR=claude/evac-2026-12-16          # 제출 (§2 — 얼림 · V1 뒤로 안 고친다) 이 받는 옛 가지 — 가짜 origin 은 두 가지를 같은 끝으로 둔다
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
SUB0=$(blk '## 2. 제출 블록'); FET0=$(blk '## 4. 회수 블록'); JUD0=$(blk '## 5. 판정 블록'); PSH0=$(blk '## 4-1. push 블록')   # GU: §4 는 로컬 커밋까지 · push 는 §4-1
for v in SUB0 FET0 JUD0 PSH0; do [ -n "${!v}" ] || { echo "⛔ 블록을 못 찾았다 ($v): $DOC"; exit 2; }; done
JUD=$JUD0; PSH=$PSH0   # SUB · FET 는 아래 VOIDL 뒤에 (GS-B) · PSH 는 VOID 없음 (GU)
CODE_FILES=$(grep -oE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$SUB0" | awk '{print $2}')
PCT=$(grep -oE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$SUB0" | sha256sum | cut -c1-64)   # 블록 ⑤ 가 실행기에 넘기는 PC (PIN_CODE 여섯 줄의 sha256 · GM P2-d)
DRV_SHA=$(sed -n 's/^DRV_SHA=//p' <<< "$FET0"); RUN_SHA=$(sed -n 's/^RUN_SHA=//p' <<< "$FET0")
[ "$(grep -c . <<< "$CODE_FILES")" -ge 2 ] && [[ $DRV_SHA =~ ^[0-9a-f]{64}$ ]] && [[ $RUN_SHA =~ ^[0-9a-f]{64}$ ]] && [[ $CK =~ ^[0-9a-f]{64}$ ]] ||
  { echo "⛔ 블록 핀 (PIN_CODE · DRV_SHA · RUN_SHA) 또는 원장 CK 를 못 읽었다"; exit 2; }
VOIDC=$("$PY3" -I - "$REPO/$CARD" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
r = sorted((v["무효_런"]["id"], v["무효_런"]["봉인_sha256"]) for k, v in d.items() if k.startswith("⏩_개정_") and isinstance(v, dict) and "무효_런" in v)
print("\n".join(f"{a} {b}" for a, b in r))
PY
)
VOIDL="VOID='$VOIDC'"   # GR-B: 핀 생성기가 세 블록에 쓴 무효 런 줄 (카드 ⏩ 개정 5) — 기대값은 카드에서 따로 낸다 (생성기를 안 빌린다)
VOIDE="VOID=''"
with_void() { local b=$1; b=${b/"$VOIDL"/"$VOIDE"}; printf '%s' "${b/"$VOIDE"/"VOID='$2'"}"; }   # with_void <블록 글> <VOID 값> — 그 블록의 VOID 줄 (꼭 한 줄 · 진짜 목록이든 빈 목록이든) 을 시험 값으로
# GS-B (Codex GR P2-2): §2 · §4 ① 이 무효 런 목록을 먼저 돌아 폴더 · 봉인 (일반 파일 · 전체 sha256) 을 요구한다 — 진짜 무효 봉인 (a574dc3a…) 의 바이트는 만들 수 없어서
#   보통 사례의 §2 · §4 는 VOID 를 비운 사본 (SUB · FET) 으로 돌린다 (그 밖의 글자는 문서 그대로 · 변이도 이 사본에 건다).
#   진짜 VOID 줄은 구조 void_ok · 블록 그대로 사례 (k49e · f80e · j37c — 기록과 다른 봉인 · 멈춤) · 'kgy 지금 꼴' 양성 (k50 · f84f — 진짜 무효 런 이름에 대역 봉인 +
#   가짜 sha256sum 이 그 대역 글을 표준 입력으로 받으면 카드의 무효 봉인 sha256 을 낸다) 이 본다.
SUB=$(with_void "$SUB0" ""); FET=$(with_void "$FET0" "")
[ "$(grep -cxF "$VOIDE" <<< "$SUB")" = 1 ] && [ "$(grep -cxF "$VOIDE" <<< "$FET")" = 1 ] && [ "$(grep -c . <<< "$VOIDC")" = 1 ] || { echo "⛔ 블록 VOID 줄 · 카드 무효 런을 못 읽었다"; exit 2; }
RVN=${VOIDC%% *}; RVS=${VOIDC#* }   # 진짜 무효 런 (카드 · 하나) — 이름 · 봉인 sha256
V1P=$("$PY3" -I - "$REPO/$CARD" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
v, = [d[k] for k in d if k.startswith("V1_기록_봉인")]
print(v["런"], v["봉인_sha256"])
PY
)
V1N=${V1P%% *}; V1S=${V1P#* }   # GU U4: 카드 V1_기록_봉인 (진짜 V1 런 · 봉인 sha256 — 값은 안 읽는다 · 회수 가능 시험 f93b 가 대역 봉인으로 쓴다)
[[ $V1N =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [[ $V1S =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ 카드 V1_기록_봉인 을 못 읽었다"; exit 2; }
GLR='set +f && shopt -u nullglob failglob nocaseglob && unset GLOBIGNORE && '   # GT-B (GS S10): 제출 서브셸 첫머리 glob 설정 초기화 (붙여 넣는 셸의 set -f · failglob · nullglob · nocaseglob · GLOBIGNORE — 서브셸 안에서만 · §2 는 얼림)
HD='set +f +C && IFS=$'"'"' \t\n'"'"' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } && '   # GV (GU F13 · F14 · F15): 회수 · push · 판정 서브셸 첫머리 — 셸 옵션 (glob · noclobber · nocasematch) · IFS · 물려받은 GIT_* 를 맨 처음에 (어떤 맞춰 보기 · git 보다 먼저)
GVPY='python3 -I -c '"'"'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))'"'"' '   # 마지막 문 (GV) 을 부르는 파이썬 글 — 두 블록의 gv() · 2 단계 회수 문서 (커밋 847b01745) 와 같은 바이트

T=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/thv1k.XXXXXX")" && pwd -P)
reap() {  # 앞 사례가 남긴 프로세스 (실행기 · 드라이버 · 가짜 실행기) 를 이 시험 폴더 글자로만 끈다 (공용 이름으로 안 잡는다)
  local i; pkill -f -- "$T/case/" 2>/dev/null
  for i in $(seq 50); do pgrep -f -- "$T/case/" > /dev/null || return 0; sleep 0.1; done
}
trap 'reap; [ "${KEEP:-0}" = 1 ] && echo "  (임시 폴더 남김: $T)" || { chmod -R u+rwx "$T" 2>/dev/null; rm -rf "$T"; }' EXIT
G() { "$GITR" -c user.name=t -c user.email=t@t "$@"; }

# ── 핀 얼림 (12-23) — V1 은 끝났고 문서의 핀은 V1 을 낸 코드 그대로 둔다. 그 뒤 저장소 코드가 바뀌면 (12-23 판독기 gb_rigid_separation.py) 시험은 핀과 같은 판을 히스토리에서 꺼내 쓴다
code_at_pins() {   # $1 = 폴더 — 그 안의 코드 여섯을 문서 (§2 PIN_CODE) 의 핀과 같은 판으로 맞춘다 (지금 파일이 맞으면 그대로 · 히스토리에도 없으면 1)
  local h f c
  while read -r h f; do
    [ "$(sha256sum < "$REPO/$f" | cut -c1-64)" = "$h" ] && { cp "$REPO/$f" "$1/$f" || return 1; continue; }
    for c in $("$GITR" -C "$REPO" log --format=%H -n 200 -- "$f") none; do
      [ "$c" != none ] || { echo "⛔ 핀 ${h:0:16} 의 $f 가 이 클론 히스토리에 없다 (얕은 클론이면 fetch --deepen)" >&2; return 1; }
      [ "$("$GITR" -C "$REPO" show "$c:$f" 2>/dev/null | sha256sum | cut -c1-64)" = "$h" ] && { "$GITR" -C "$REPO" show "$c:$f" > "$1/$f" || return 1; break; }
    done
  done < <(sed -n "/^PIN_CODE='/,/'\$/p" "$DOC" | sed -e "s/^PIN_CODE='//" -e "s/'\$//")
}

# ── 가짜 origin: 블록 · 실행기 · 드라이버 · 감시 · v1-judge 가 읽는 저장소 파일만 (그대로 복사 · 코드 = 블록 PIN_CODE 의 파일 (핀과 같은 판) + 감시)
mkorigin() {
  local S=$T/src f
  rm -rf "$S"; mkdir -p "$S/tools/wad" "$S/$INP" "$S/$RAW" "$S/db/properties" "$S/kb/projects"
  cp "$REPO/.gitignore" "$S/" && cp "$REPO/$INP"/* "$S/$INP/" || return 1
  cp "$REPO/$RAW"/[0-9][0-9]_*.in "$REPO/$RAW/manifest.json" "$REPO/$RAW/SHA256SUMS" "$S/$RAW/" || return 1
  cp "$REPO/$CARD" "$REPO/$RES.json" "$REPO/${RES}_points.csv" "$REPO/$LEDGER" "$S/db/properties/" || return 1
  for f in $CODE_FILES $WATCH; do cp "$REPO/$f" "$S/$f" || return 1; done
  code_at_pins "$S" || return 1
  cp "$DOC" "$S/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md" || return 1   # GN P2-6: 판정 블록이 실행 판 (node.txt 의 commit) 의 PIN_CODE 를 이 문서에서 읽는다
  printf '# open_items (가짜 · 시험)\n' > "$S/kb/open_items.md"
  "$GITR" -C "$S" init -q -b "$BR" && "$GITR" -C "$S" add -A && G -C "$S" commit -q -m "fake base" && "$GITR" -C "$S" branch -q "$SBR" && "$GITR" clone -q --bare "$S" "$T/origin.git" &&
    printf '#!/bin/sh\ncat >> push.log\n' > "$T/origin.git/hooks/post-receive" && chmod +x "$T/origin.git/hooks/post-receive"   # GU: push 하나 = push.log 한 줄 (시험이 push 수를 센다)
}
mkorigin || { echo "⛔ 가짜 origin 생성 실패"; exit 2; }
# ── push 블록 앞에만 두는 git (Codex GV P0-1 · P1-1) — mock/url_rc_fetch · url_rc_push = 주소는 맞게 찍고 그 종료 · lsr_fail = ls-remote 종료 128 ·
#   push_after (move = push 뒤 다른 클론이 그 위에 커밋을 올림 · lsr = push 뒤 ls-remote 가 안 됨) · blob_fail · blob_lose = 검사용으로 blob 을 꺼내는 부름 (부른 것 = bash · 끝 인자 = 40 자 SHA) 이 종료 1 · 찍고도 그 파일이 사라지고 종료 0 (처음 하나)
GHU=https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT.git; GSH=$T/gitsh
cat > "$GSH" <<EOF
#!/bin/bash
M=$T/case/mock; G="$GITR"
case " \$* " in
  *" remote get-url "*) k=fetch; case " \$* " in *" --push "*) k=push;; esac
    o=\$("\$G" "\$@"); rc=\$?
    while IFS= read -r l; do case \$l in "$T/case/origin.git"|"file://$T/case/origin.git") echo "$GHU";; *) printf '%s\n' "\$l";; esac; done <<< "\$o"
    [ ! -e "\$M/url_rc_\$k" ] || exit "\$(cat "\$M/url_rc_\$k")"; exit \$rc;;
  *" ls-remote "*) [ ! -e "\$M/lsr_fail" ] || { echo "fatal: 가짜 ls-remote 고장" >&2; exit 128; };;
  *" push "*) if [ -s "\$M/push_after" ]; then
      "\$G" "\$@" || exit \$?
      case "\$(cat "\$M/push_after")" in lsr) : > "\$M/lsr_fail";;
        move) ( R=$T/case/after; rm -rf "\$R"; "\$G" clone -q -b "$BR" "$T/case/origin.git" "\$R" && echo after >> "\$R/kb/open_items.md" && "\$G" -C "\$R" -c user.name=r -c user.email=r@r commit -qam after && "\$G" -C "\$R" push -q origin "$BR" ) > /dev/null 2>&1;; esac
      exit 0; fi;;
  *" cat-file blob "*) if [ -e "\$M/blob_fail" ] || [ -e "\$M/blob_lose" ]; then l=\${!#}
      if [[ \$l =~ ^[0-9a-f]{40}\$ ]] && [ "\$(cat "/proc/\$PPID/comm")" = bash ]; then
        [ ! -e "\$M/blob_fail" ] || exit 1
        "\$G" "\$@"; rm -f "\$M/blob_lose" "\$(readlink "/proc/\$\$/fd/1")"; exit 0; fi; fi;;
esac
exec "\$G" "\$@"
EOF
chmod +x "$GSH"

ok=0; bad=0; FAILED=""
want() { [ -z "${ONLY:-}" ] || grep -qw -- "$1" <<< "$ONLY"; }
chk() {
  local _chk_n=$1; shift   # 이름이 사례의 n 을 가리지 않게 (조건 글은 eval 로 이 안에서 돈다)
  if "$@"; then ok=$((ok+1)); else
    bad=$((bad+1)); FAILED="$FAILED ${_chk_n%% *}"; echo "  ✗ $_chk_n"
    [ -n "${VERBOSE:-}" ] && [ -f "${CUR:-/x}/out.txt" ] && tail -12 "$CUR/out.txt" | sed 's/^/      │ /'
  fi
}

origin_sha() { "$GITR" --git-dir="$CUR/origin.git" rev-parse "refs/heads/$BR" 2>/dev/null; }
# mk_case <이름> [wt] — 가짜 HOME 은 늘 같은 경로 ($T/case/home · 템플릿 잡 폴더 안 경로와 같게) · 메인 클론 + ~/lldvar (linked worktree · 다른 잡 표지) · [wt] 면 ~/work/wt_gbth
mk_case() {
  CASE=$1; CUR=$T/case; PUSH0=""; F4_PUSHED=""; reap; [ -d "$CUR" ] && chmod -R u+rwx "$CUR" 2>/dev/null; rm -rf "$CUR"; local H=$CUR/home M C   # GT-B: 권한 000 사례가 남긴 폴더도 지운다
  mkdir -p "$CUR/bin" "$CUR/mock" "$CUR/kbin" "$H/work" "$H/apps/miniforge3/envs/uma/bin"
  if [ "${2:-}" = wt ] && [ -d "$T/origin_reg.git" ]; then cp -r "$T/origin_reg.git" "$CUR/origin.git"; else cp -r "$T/origin.git" "$CUR/origin.git"; fi   # GU U4: 회수 사례는 템플릿 런 (JID · TSHA) 을 카드 V1_기록_봉인 에 적은 origin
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
  *--query-gpu=memory.used,utilization.gpu*|*--query-gpu=utilization.gpu*) n=\$(( \$(cat "\$M/ucount" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "\$M/ucount"   # 표본 조회 (GN P1-2) · 옛 사용률 단독 조회 (고치기 전 판 시험용)
    u=\$(sed -n "\${n}p" "\$M/util" | grep . || tail -1 "\$M/util")
    case "\$*" in *memory.used,*) m=\$( { sed -n "\${n}p" "\$M/smem" 2>/dev/null | grep .; } || awk -F', ' '{print \$3}' "\$M/gpu"); echo "\$m, \$u";; *) echo "\$u";; esac;;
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
# 1,173,759,575 B 파일 하나 (체크포인트) 만 가짜 sha256 ($CUR/mock/ck_sha) · 표준 입력이 진짜 무효 런 봉인의 대역 글 (mock/void_standin · GS-B) 이면 카드의 무효 봉인 sha256 — 나머지는 진짜
if [ \$# = 1 ] && [ -f "\$1" ] && [ "\$(stat -L -c %s "\$1")" = "$CK_BYTES" ]; then echo "\$(cat "$CUR/mock/ck_sha")  \$1"; exit 0; fi
if [ \$# = 0 ] && { [ -s "$CUR/mock/void_standin" ] || [ -s "$CUR/mock/v1_standin" ] || [ -e "$CUR/mock/sha_fail_on" ]; }; then t=\$(mktemp) || exit 9; cat > "\$t"
  if [ -e "$CUR/mock/sha_fail_on" ] && cmp -s "\$t" "$CUR/mock/sha_fail_on"; then "$(command -v sha256sum)" < "\$t"; rm -f "\$t"; exit 7   # GU V11: 그 글이면 맞는 해시를 찍고 종료 7
  elif [ -s "$CUR/mock/void_standin" ] && cmp -s "\$t" "$CUR/mock/void_standin"; then echo "$RVS  -"; rc=0
  elif [ -s "$CUR/mock/v1_standin" ] && cmp -s "\$t" "$CUR/mock/v1_standin"; then echo "$V1S  -"; rc=0   # GU: 진짜 V1 런 대역 봉인 → 카드의 V1 봉인 sha256
  else "$(command -v sha256sum)" < "\$t"; rc=\$?; fi; rm -f "\$t"; exit \$rc; fi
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
# push_origin <메시지> <함수> — origin 을 클론해 <함수> <클론> 을 부르고 커밋 · push (판이 앞으로 간다 — 두 가지 같이)
push_origin() {
  local R=$T/pusher; rm -rf "$R"
  "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$R" && "$2" "$R" && "$GITR" -C "$R" add -A && G -C "$R" commit -q -m "$1" && "$GITR" -C "$R" push -q origin "$BR" "$BR:refs/heads/$SBR"
}
resum() { ( cd "$1" && L=$(awk '{print $2}' SHA256SUMS) && sha256sum $L > SHA256SUMS.n && mv SHA256SUMS.n SHA256SUMS ); }
o_adv() { echo adv >> "$1/kb/open_items.md"; }
o_inp_sums() { echo '! changed' >> "$1/$INP/01_d00p00.in" && resum "$1/$INP"; }
o_inp_only() { echo '! changed' >> "$1/$INP/01_d00p00.in"; }
o_runner() { echo '# tampered' >> "$1/$RUNNER"; }
o_slab() { echo '# tampered' >> "$1/tools/wad/se_sym_slab.py"; }
o_dst() { mkdir -p "$1/$DSTR" && echo pre > "$1/$DSTR/x"; }
o_drv_drift() { echo '# drift (핀을 안 고친 판)' >> "$1/tools/wad/gb_theta_uma.py"; }   # GN P2-6 j30: 그 판의 드라이버 ≠ 그 판 문서의 PIN_CODE

LAST_RC=0; BLK_T=${BLK_T:-900}   # 블록 한 번의 시간 한도 (초) — 고친 글이 끝없이 도는 변이에서 시험이 안 멈추게 (넘으면 124 · 그 칸은 빨강)
ENVP() { echo "$CUR/bin:$(dirname "$PY3"):/usr/local/bin:/usr/bin:/bin"; }   # GL R20 (C-P2-3): 시험을 부른 python3 (venv) 를 떨구지 않는다 — 판정 블록의 python3 가 numpy 없는 시스템 python 으로 가지 않게
run_block() {  # run_block <블록 글> [KEY=VAL…] — 가짜 HOME 에서 (cd ~) · USER = 가짜 계정 이름 · 표준 입력 = $STDIN 파일 (없으면 빈 입력)
  local b=$1; shift
  ( cd "$CUR/home" && timeout -k 5 "$BLK_T" env -i HOME="$CUR/home" USER=$TUSER PATH="$(ENVP)" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" < "${STDIN:-/dev/null}" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_cloud() {  # run_cloud <블록 글> [KEY=VAL…] — 클라우드 클론 뿌리에서
  local b=$1; shift
  mkdir -p "$CUR/cloudhome"
  ( cd "$CUR/cloud" && timeout -k 5 "$BLK_T" env -i HOME="$CUR/cloudhome" USER=cloud PATH="$(ENVP)" LANG=C.UTF-8 \
      GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 "$@" bash --norc --noprofile -c "$b" ) > "$CUR/out.txt" 2>&1
  LAST_RC=$?; return $LAST_RC
}
run_watch() {  # run_watch <감시 명령 (watch 따옴표 안)> <출력> [KEY=VAL…] — watch 가 하듯 sh -c 로
  local c=$1 o=$2; shift 2
  ( cd "$CUR/home" && env -i HOME="$CUR/home" USER=$TUSER PATH="$(ENVP)" LANG=C.UTF-8 "$@" sh -c "$c" ) > "$o" 2>&1
}
has() { grep -aqF -- "$1" "$CUR/out.txt"; }
last_stage() { [ "$(grep -aE '^== (①|②|③|④|⑤|⑥)' "$CUR/out.txt" | tail -1 | cut -c1-6)" = "== $1" ]; }   # 단계 줄만 (push 블록이 보여 주는 '== <파일> (N 줄)' 머리는 단계가 아니다)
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
no_srx_warn() { ! has "⚠ 이 세션 전용 ref"; }   # GN P2-2: 보통 멈춤 · 통과에서는 세션 ref 정리 경고가 없다 (경고는 고장 사례에서만)
sub_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "(시작 안 함)" && ! has "✅ 시작했다" && last_stage "$1" && [ "$(ntmux)" = 0 ] && no_runs && no_sess_refs && no_srx_warn; }
fet_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "push 안 함" && last_stage "$1" && [ "$(origin_sha)" = "$BASE" ] && lldvar_intact && no_sess_refs && no_srx_warn; }
jud_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "$1" && [ -z "$(ls -d "$CUR/cloud"/db/raw/*_judge_* 2>/dev/null)" ] && [ -z "$("$GITR" -C "$CUR/cloud" for-each-ref refs/gbthv1)" ] && no_srx_warn; }
started() { [ "$LAST_RC" = 0 ] && [ -n "$1" ] && has "✅ 시작했다 (tmux gbthv1 · 런 $1)" && has "$(wline "$1")" && ! has "⛔" && no_srx_warn; }
# ── §4 는 로컬 커밋 · 마지막 문 (GV) · 다이제스트까지 (push 안 함) · §4-1 push 블록이 기록을 보이고 확인 여덟 글자를 받아 올린다 (사용자 12-21 · 12-22)
FETHEAD=$'set +H\n# 검사용 · run 아님 (θ V1 kgy 런이 끝난 뒤'   # §4 첫 두 줄 머리 — 사례가 앞에 붙인 줄 (셸 설정) 을 push 블록에도 붙인다
mk_nopush() {  # §4 의 origin push 길을 막아 둔다 — 그 클론 설정의 pushurl 을 빈 bare 로 (받으면 mock/nopush_log 에 적고 거부) · §4 가 push 하려 하면 남는다 · 환경 변수 (GIT_CONFIG_*) 로는 못 막는다 (§4 가 첫머리에서 푼다 · F13)
  rm -rf "$CUR/nopush.git" "$CUR/mock/nopush_log"; "$GITR" init -q --bare "$CUR/nopush.git" &&
    printf '#!/bin/sh\necho push >> "%s/mock/nopush_log"\nexit 1\n' "$CUR" > "$CUR/nopush.git/hooks/pre-receive" && chmod +x "$CUR/nopush.git/hooks/pre-receive" &&
    "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" config remote.origin.pushurl "$CUR/nopush.git"; }
npush() { if [ -s "$CUR/origin.git/push.log" ]; then wc -l < "$CUR/origin.git/push.log" | tr -d ' '; else echo 0; fi; }   # origin 이 받은 push 수 (post-receive)
fet_line() { sed -nE 's/^→ push 블록 \(§4-1\) 앞에: ID=([0-9]{8}_[0-9]{6}) DG=([0-9a-f]{64})$/\1 \2/p' "$CUR/out4.txt" 2>/dev/null | tail -1; }   # §4 끝 줄의 ID · DG
run_fet4() {  # run_fet4 <§4 글> [KEY=VAL…] — §4 만 (push 길을 막고) · out4.txt 사본 · F4_PUSHED = §4 가 push 하려 한 수
  local b=$1; shift; mk_nopush
  run_block "$b" "$@"; local r=$LAST_RC; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" config --unset remote.origin.pushurl
  cp "$CUR/out.txt" "$CUR/out4.txt"; if [ -s "$CUR/mock/nopush_log" ]; then F4_PUSHED=$(wc -l < "$CUR/mock/nopush_log" | tr -d ' '); else F4_PUSHED=0; fi
  LAST_RC=$r; return $r
}
no_push4() { [ "${F4_PUSHED:-x}" = 0 ] && ! "$GITR" --git-dir="$CUR/origin.git" log --format=%an "$BASE..refs/heads/$BR" | grep -qx gbthv1; }   # §4 가 push 0 번 (막힌 길 시도 0 · origin 에 gbthv1 커밋 없음)
run_psh() {  # run_psh <앞 줄> [KEY=VAL…] — §4-1 push 블록 · ID · DG = out4.txt 끝 줄 (사례가 ID= · DG= 를 주면 그것) · PUSH0 = 그 앞 push 수
  #   두 번 돌린다 — 첫 번째는 빈 입력 (EOF) 이라 확인 글자에서 멈추고 push 0 번이어야 한다 (아니면 98) · 두 번째에 그 화면의 여덟 글자를 친다 (앞에 빈 줄 · 양옆 빈칸)
  #   VTYPE = 그 대신 칠 글 · VPRE = 그 앞에 더 칠 글 (printf %b) · VCODE = 화면이 보인 여덟 글자 · PSH1 = 첫 화면 사본 (확인 글자 앞에서 멈추면 두 번째는 안 돈다)
  local pre=$1 l; shift; l=$(fet_line); PUSH0=$(npush); [ -e "$CUR/bin/git" ] || cp "$GSH" "$CUR/bin/git"   # GV: push 블록이 보낼 곳을 주소로 본다 — 사례가 둔 git (mk_git_…) 도 마지막에 $GSH 로 넘긴다
  run_block "$pre$PSH" ID="${l%% *}" DG="${l#* }" "$@"; cp "$CUR/out.txt" "$CUR/psh1.txt"
  VCODE=$(sed -nE 's/^── 위 기록을 .* 여덟 글자 ([0-9a-f]{8}) 를 치고.*/\1/p' "$CUR/out.txt" | tail -1)
  [ -n "$VCODE" ] || return "$LAST_RC"
  [ "$LAST_RC" -ne 0 ] && [ "$(npush)" = "$PUSH0" ] && last_stage "②" || { echo "✗ 시험: 빈 입력인데 안 멈췄다" >> "$CUR/out.txt"; LAST_RC=98; return 98; }
  printf '%b\n %s \n' "${VPRE:-}" "${VTYPE:-$VCODE}" > "$CUR/mock/typed"
  STDIN=$CUR/mock/typed run_block "$pre$PSH" ID="${l%% *}" DG="${l#* }" "$@"
}
psh_pushed() { echo $(( $(npush) - ${PUSH0:-0} )); }
run_fet() {  # run_fet <§4 글 (앞 · 뒤 줄 가능)> [KEY=VAL…] — §4 (push 막음) → 멈추면 거기서 · §4 끝 줄의 ID · DG 로 push 블록 (같은 앞 줄 · 같은 환경) · out.txt = 둘 · LAST_RC = 마지막 (§4 가 push 하면 97)
  local b=$1 r; shift
  run_fet4 "$b" "$@" || return
  no_push4 || { echo "✗ 시험: §4 가 push 했다 (막힌 길 시도 $F4_PUSHED)" >> "$CUR/out.txt"; LAST_RC=97; return 97; }
  run_psh "${b%%"$FETHEAD"*}" "$@"; r=$LAST_RC
  cat "$CUR/out4.txt" "$CUR/out.txt" > "$CUR/out.c" && mv "$CUR/out.c" "$CUR/out.txt"; LAST_RC=$r; return $r
}
no_fetch_refs() { [ -z "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" for-each-ref --format='%(refname)' refs/gbthv1 | grep -v '^refs/gbthv1/collect/')" ]; }   # 세션 받기 ref 안 남음 (로컬 회수 ref 는 따로)
psh_stop() { [ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "push 안 함" && last_stage "$1" && [ "$(psh_pushed)" = 0 ] && no_fetch_refs && no_srx_warn; }   # push 블록이 그 단계에서 멈춤 · push 0 번
gate_stop() { fet_stop "⑤" && has "$1" && has "⛔ 마지막 문에서 멈췄다 — 로컬 회수 ref 안 적음" && [ -z "$(cref)" ] && [ "${F4_PUSHED:-x}" = 0 ] && ! has "→ push 블록 (§4-1) 앞에"; }   # gate_stop <글> — §4 ⑤ 마지막 문 (GV) 에서 멈춤 · 로컬 회수 ref 없음 · push 0 번 (run_fet4 · run_fet 뒤)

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
# GS-B (Codex GR P2-2): 실행기가 시작 검사의 GPU 문턱에서 멈춘 폴더 — 진짜 실행기 (--run · 카드 9,000 MiB) 가 쓴 그대로 (STOPPED.txt · done.txt RC=2 · 봉인 · 옆 .sha256 · progress 없음)
GSID=20261218_090711   # kgy 12-18 의 그 런 이름 (카드 개정 5 '해당_없음' — 시작 때 GPU 문턱 · 봉인 없음)
mk_gs_tmpl() {
  mk_case gstmpl wt || return 1
  local d=$CUR/home/work/runs/gbthv1_$GSID
  echo "0, NVIDIA GeForce RTX 3090, 9000, 24576" > "$CUR/mock/gpu"
  ( cd "$CUR/home" && env -i HOME="$CUR/home" PATH="$(ENVP)" LANG=C.UTF-8 bash "$CUR/home/work/wt_gbth/$RUNNER" --run "$GSID" "$PCT" ) > "$CUR/gs.log" 2>&1
  [ $? = 2 ] && grep -q "^STOP: 검사 거부 — ⛔ 다른 계산이" "$d/STOPPED.txt" && grep -qE '^RC=2 WALL_S=[0-9]+ START=[^ ]+ END=[^ ]+ PREFLIGHT_RC=- DRIVER_RC=-$' "$d/done.txt" &&
    [ ! -e "$d/out" ] || { tail -5 "$CUR/gs.log"; ls -la "$d"; return 1; }
  rm -rf "$T/tmpl_gs"; cp -a "$d" "$T/tmpl_gs"
}
mk_gs_tmpl || { echo "⛔ 멈춘 폴더 템플릿 (실제 실행기 · GPU 문턱) 생성 실패"; exit 2; }
put_gs() { mkdir -p "$CUR/home/work/runs" && cp -a "$T/tmpl_gs" "$CUR/home/work/runs/gbthv1_$GSID"; }
# GU U4 (Codex GT P1-4 · 사용자 12-21): 카드 V1_기록_봉인 (런 · 봉인_sha256) — 회수 (§4) · 판정 (§5) 이 그 두 칸을 직접 읽는다
set_pair() {  # set_pair <클론> <런 이름> <봉인 sha256> [extra=<칸 이름>=<값> | status=<값> | dup | drop | runint] — 카드의 V1_기록_봉인 키 (꼭 하나) 를 바꾼다 (작업 트리)
  "$PY3" -I - "$1/$CARD" "$2" "$3" "${4:-}" <<'PY'
import json, sys
p, rn, sh, how = sys.argv[1:5]
d = json.load(open(p, encoding="utf-8"))
k, = [x for x in d if x.startswith("V1_기록_봉인")]
d[k] = dict(d[k], 런=rn, 봉인_sha256=sh)
if how.startswith("extra="):
    a, b = how[6:].split("=", 1)
    d[a] = b
elif how.startswith("status="):
    d[k]["status"] = how[7:]
elif how == "dup":
    d["V1_기록_봉인 (시험 둘째)"] = dict(d[k])
elif how == "drop":
    del d[k]
elif how == "runint":
    d[k]["런"] = 20261216
s = json.dumps(d, ensure_ascii=False, indent=1)
open(p, "w", encoding="utf-8").write(s)
PY
}
reg_v1() {  # reg_v1 <런 ID> <봉인 sha256> [set_pair 넷째] — 이 사례 origin 의 카드에 V1_기록_봉인 을 적고 push (메인 세션이 회수 전에 먼저 적는 꼴)
  local R=$T/regger; rm -rf "$R"
  "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$R" && set_pair "$R" "gbthv1_$1" "$2" "${3:-}" && "$GITR" -C "$R" add -A && G -C "$R" commit -q --allow-empty -m "register V1 pair (test)" && "$GITR" -C "$R" push -q origin "$BR" "$BR:refs/heads/$SBR" && BASE=$(origin_sha)
}
mk_origin_reg() {  # 템플릿 런 (JID · TSHA) 을 V1_기록_봉인 에 적은 origin 템플릿 ($T/origin_reg.git) — mk_case … wt 가 쓴다
  local R=$T/regc; rm -rf "$R" "$T/origin_reg.git"; cp -r "$T/origin.git" "$T/origin_reg.git" || return 1
  "$GITR" clone -q -b "$BR" "$T/origin_reg.git" "$R" && set_pair "$R" "gbthv1_$JID" "$TSHA" && "$GITR" -C "$R" add -A && G -C "$R" commit -q -m "register V1 pair (test)" && "$GITR" -C "$R" push -q origin "$BR" "$BR:refs/heads/$SBR" &&
    : > "$T/origin_reg.git/push.log"
}
mk_origin_reg || { echo "⛔ V1_기록_봉인 을 적은 origin 템플릿 생성 실패"; exit 2; }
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
exec "$GSH" "\$@"
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/hook_once"
}
mk_git_env() {  # mk_git_env <git 부속 명령> <VAR=값> [race] — 그 부속 명령에만 환경 변수를 다시 넣는다 (env -u 뒤에 다시 들어온 꼴) · race = commit 뒤 origin 이 앞선다
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
if printf '%s\n' "\$@" | grep -qx -- "$1"; then env "$2" "$GSH" "\$@"; else "$GSH" "\$@"; fi; rc=\$?
if [ "${3:-}" = race ] && [ \$rc = 0 ] && [ -e "$CUR/race" ] && printf '%s\n' "\$@" | grep -qx commit; then
  rm -f "$CUR/race"
  ( unset GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0; R=$CUR/racer; rm -rf "\$R"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "\$R" && echo race >> "\$R/kb/open_items.md" \\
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
"$GSH" "\$@"; rc=\$?
if [ \$rc = 0 ] && [ -e "$CUR/mock/after_once" ] && printf '%s\n' "\$@" | grep -qx -- "$1"; then GITR="$GITR" ONCE="$CUR/mock/after_once" bash "$CUR/mock/after_sh" "\$@"; fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/after_once"
}
mk_git_pushfail() {  # 처음 한 번 push 가 실패한다 (인증 실패 꼴 · GM P2-a 다시 붙이기)
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
if [ -e "$CUR/mock/push_fail" ] && printf '%s\n' "\$@" | grep -qx push; then rm -f "$CUR/mock/push_fail"; echo "fatal: Authentication failed (가짜)" >&2; exit 128; fi
exec "$GSH" "\$@"
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/mock/push_fail"
}
mk_git_fault() {  # mk_git_fault <fetch_fail N | upd_swap | fer_empty N | fer_fail> — 이 세션 전용 ref (refs/gbthv1/…) 길의 고장 (GN P2-2):
  #   fetch_fail N = N 번째 받기가 ref 를 쓴 뒤 종료 1 · upd_swap = 처음 'update-ref -d <세션 ref>' 앞에 그 ref 를 받은 판의 부모로 바꿈 (남이 바꾼 꼴) ·
  #   fer_empty N = N 번째 세션 ref 'for-each-ref' 가 빈 값 (종료 0) · fer_fail = 세션 ref 'for-each-ref' 가 늘 종료 128
  printf '%s\n' "$1" > "$CUR/mock/gfault"; printf '%s\n' "${2:-1}" > "$CUR/mock/gfault_n"; rm -f "$CUR/mock/gfault_c" "$CUR/mock/gfault_done"
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
M=$CUR/mock; f=\$(cat "\$M/gfault")
has_arg() { printf '%s\n' "\${@:2}" | grep -qx -- "\$1"; }
sess() { printf '%s\n' "\$@" | grep -q '^refs/gbthv1/\|:refs/gbthv1/'; }
if [ "\$f" = fetch_fail ] && has_arg fetch "\$@"; then
  "$GITR" "\$@"; r=\$?; n=\$(( \$(cat "\$M/gfault_c" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "\$M/gfault_c"; [ "\$n" = "\$(cat "\$M/gfault_n")" ] && exit 1; exit \$r
fi
if [ "\$f" = upd_swap ] && [ ! -e "\$M/gfault_done" ] && has_arg update-ref "\$@" && has_arg -d "\$@" && sess "\$@"; then
  : > "\$M/gfault_done"; a=("\$@"); for i in "\${!a[@]}"; do [ "\${a[\$i]}" = update-ref ] && break; done; pre=("\${a[@]:0:\$i}")
  ref=\$(printf '%s\n' "\$@" | grep '^refs/gbthv1/' | head -1); "$GITR" "\${pre[@]}" update-ref "\$ref" "\$("$GITR" "\${pre[@]}" rev-parse "\$ref^")"
fi
if [ "\$f" = fer_empty ] && has_arg for-each-ref "\$@" && sess "\$@"; then n=\$(( \$(cat "\$M/gfault_c" 2>/dev/null || echo 0) + 1 )); echo "\$n" > "\$M/gfault_c"; [ "\$n" = "\$(cat "\$M/gfault_n")" ] && exit 0; fi
if [ "\$f" = fer_fail ] && has_arg for-each-ref "\$@" && sess "\$@"; then echo "fatal: 가짜 for-each-ref 고장" >&2; exit 128; fi
exec "$GSH" "\$@"
EOF
  chmod +x "$CUR/bin/git"
}
sess_left() { "$GITR" -C "${1:-$CUR/home/Yonghoon-DEM-DFT}" for-each-ref --format='%(objectname) %(refname)' refs/gbthv1; }   # 남은 세션 ref (고장 사례가 보고 지운다)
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
  grep -q "^DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $id, home path redacted)$" <<< "$lg" && no_sess_refs &&
  [ -n "${PUSH0:-}" ] && [ "$(psh_pushed)" = 1 ] && [ "${F4_PUSHED:-x}" = 0 ]   # GU: §4 는 push 0 번 (막힌 길 시도 0) · push 블록이 꼭 한 번
}
mk_race_git() {  # mk_race_git [dst] — 회수 블록의 commit 뒤 · push 전에 origin 이 앞서게 (메인 세션이 그새 push 한 꼴) · dst = 그 커밋이 목적 폴더에 파일을 더한다 (GM P2-a)
  local add='echo race >> "$R/kb/open_items.md"'
  [ "${1:-}" = dst ] && add='mkdir -p "$R/'"$DSTR"'" && echo extra > "$R/'"$DSTR"'/extra.txt"'
  cat > "$CUR/bin/git" <<EOF
#!/bin/bash
"$GSH" "\$@"; rc=\$?
if [ \$rc = 0 ] && [ -e "$CUR/race" ] && printf '%s\n' "\$@" | grep -qx commit; then
  rm -f "$CUR/race"
  ( unset GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0; R=$CUR/racer; rm -rf "\$R"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "\$R" && $add && "$GITR" -C "\$R" add -A \\
    && "$GITR" -C "\$R" -c user.name=r -c user.email=r@r commit -qm race && "$GITR" -C "\$R" push -q origin "$BR" ) >/dev/null 2>&1
fi
exit \$rc
EOF
  chmod +x "$CUR/bin/git"; touch "$CUR/race"
}
mk_judge_stub() {  # 판정 흐름 시험용 가짜 python3 — v1-judge 부름만 적고 MOCK_JR 로 끝 (0 · 1 이면 --json 에 표 — V1_pass = 끝 코드대로 · MOCK_V1P = 그 자리에 쓸 JSON 글 (none = 표를 안 씀) · MOCK_EMPTY=1 이면 빈 표) · 그 밖 (원장 · 표 읽기) 은 진짜
  #   GP P2-4: 부른 드라이버 스크립트의 경로 (judge_path) · sha256 (judge_drv) · 그 스크립트 뿌리 (tools/wad/../..) 의 파일 목록 + sha256 (judge_tree) 도 적는다
  cat > "$CUR/bin/python3" <<EOF
#!/bin/bash
case " \$* " in *" v1-judge "*) ;; *) exec "$PY3" "\$@";; esac
printf '%s\n' "\$*" >> "$CUR/mock/judge_calls"
printf '%s\n' "\$2" > "$CUR/mock/judge_path"; sha256sum < "\$2" 2>/dev/null | cut -c1-64 > "$CUR/mock/judge_drv"
( cd "\$(dirname "\$2")/../.." && find . -type f ! -path '*/__pycache__/*' ! -path './.git/*' -printf '%P\n' | LC_ALL=C sort | xargs -r -d '\n' sha256sum ) > "$CUR/mock/judge_tree" 2>/dev/null
out=""; prev=""; for a in "\$@"; do [ "\$prev" = --json ] && out=\$a; prev=\$a; done
case \${MOCK_JR:-0} in
  0|1) v=true; [ "\${MOCK_JR:-0}" = 1 ] && v=false; v=\${MOCK_V1P:-\$v}
       if [ "\${MOCK_EMPTY:-0}" = 1 ]; then : > "\$out"; elif [ "\$v" != none ]; then printf '{"V1_pass": %s}\n' "\$v" > "\$out"; fi
       echo "V1 ① 통과 · ② 통과 → V1 통과 · 게이트 표 → \$out";;
  *) echo "판정 못 함: 가짜";;
esac
exit \${MOCK_JR:-0}
EOF
  chmod +x "$CUR/bin/python3"
}
rec_sha() {  # rec_sha <클론> <sha> <both | oi_wt | card_wt> [런 ID] — open_items 줄 + 카드 V1_기록_봉인 (런 · 봉인_sha256 — GU U4 · 메인 세션 몫을 흉내) · 커밋 꼴
  local C=$1 s=$2 m=$3
  printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$s" >> "$C/kb/open_items.md"
  set_pair "$C" "gbthv1_${4:-$JID}" "$s" || return 1
  case $m in
    both) "$GITR" -C "$C" add kb/open_items.md "$CARD" && G -C "$C" commit -q -m record;;
    oi_wt) "$GITR" -C "$C" add "$CARD" && G -C "$C" commit -q -m "card only";;
    card_wt) "$GITR" -C "$C" add kb/open_items.md && G -C "$C" commit -q -m "open_items only";;
  esac
}
GBN=(env GIT_AUTHOR_NAME=gbthv1 GIT_AUTHOR_EMAIL=gbthv1@localhost GIT_COMMITTER_NAME=gbthv1 GIT_COMMITTER_EMAIL=gbthv1@localhost)
raw_all() { ( cd "$1" && for f in $(ls -A | grep -vx RAW_SHA256SUMS | LC_ALL=C sort); do sha256sum "$f" || exit 1; done > RAW_SHA256SUMS ); }   # raw_all <회수 폴더> — 그 폴더의 다른 파일 다로 RAW_SHA256SUMS 를 다시 낸다
mk_coll() {  # mk_coll <클론> [봉인 고치기 python 글] [node.txt 고치기] [회수 폴더 고치기 셸 글 ($d) — RAW 를 내기 바로 앞] — 회수 꼴 폴더 (템플릿 봉인 · node.txt · done.txt · progress.txt · RAW_SHA256SUMS) 를 놓는다 (커밋 안 함)
  #   node.txt 고치기 (GN P2-6 판정 사례): node_drv=<sha> (드라이버 칸) · node_add=<줄> (한 줄 더) · node_sed=<sed 식> · node_tip=1 (판 = 이 클론 끝 · 회수 커밋의 부모) ·
  #   node_side=1 (판 = origin 에 옆 가지로 올린 커밋 — 같은 트리 · 회수 커밋의 조상 아님)
  local nt=$1/$DSTR/node.txt d=$1/$DSTR sc h
  mkdir -p "$1/$DSTR"
  cp "$T/tmpl_job/out/v1_uma_energies.json" "$T/tmpl_job/out/v1_uma_energies.json.sha256" "$T/tmpl_job/done.txt" "$T/tmpl_job/node.txt" "$1/$DSTR/" || return 1
  if [ -n "${2:-}" ]; then seal_py "$1/$DSTR/v1_uma_energies.json" "$2" || return 1; fi
  h=$(cut -c1-64 "$d/v1_uma_energies.json.sha256") && sed "s/^sealed_sha256=.*/sealed_sha256=$h/" "$T/tmpl_job/out/progress.txt" > "$d/progress.txt" || return 1   # agy P2-5: 봉인을 고친 사례도 progress.txt 는 그 봉인을 가리킨다 (그 칸만 어긋나게)
  case ${3:-} in
    node_drv=*) sed -i "s/ · 드라이버 sha256 [0-9a-f]\{64\}\$/ · 드라이버 sha256 ${3#node_drv=}/" "$nt";;
    node_add=*) printf '%s\n' "${3#node_add=}" >> "$nt";;
    node_sed=*) sed -i "${3#node_sed=}" "$nt";;
    node_tip=1) sc=$("$GITR" -C "$1" rev-parse HEAD) && sed -i "s/^commit [0-9a-f]\{40\} · /commit $sc · /" "$nt";;
    node_side=1) sc=$(G -C "$1" commit-tree -p HEAD -m side "$("$GITR" -C "$1" rev-parse 'HEAD^{tree}')") && [ -n "$sc" ] && "$GITR" -C "$1" push -q origin "$sc:refs/heads/side-x" &&
      sed -i "s/^commit [0-9a-f]\{40\} · /commit $sc · /" "$nt" || { echo "mk_coll: 옆 가지 커밋 (node_side) 을 못 만들었다 — 시험 준비 오류"; return 1; };;   # GP P3: 임시 이름 · 메일 (G) — git 작성자 설정이 없는 기계에서도
    node_pcl=*) sc=$("$GITR" -C "$1" rev-parse HEAD) && sed -i -e "s/^commit [0-9a-f]\{40\} · /commit $sc · /" \
      -e "s/^코드 사본 sha256 목록 [0-9a-f]\{64\} /코드 사본 sha256 목록 ${3#node_pcl=} /" "$nt";;   # GP P2-4: 판 = 이 클론 끝 (PIN_CODE 를 바꾼 판) · 코드 사본 목록 = 그 PIN_CODE 의 sha256
    "") ;;
    *) echo "mk_coll: 모르는 node.txt 고치기 ($3)"; return 1;;
  esac
  eval "${4:-:}" && raw_all "$d"
}
mk_cloud() {  # mk_cloud <both | none | oi_wt | card_wt | wrong> [봉인 고치기 python 글] [push | local | untracked | other_author | extra_path | bad_raw | raw_miss | raw_dup | raw_nodig] [node.txt 고치기 (mk_coll)] [회수 폴더 고치기 셸 글 (mk_coll · push 꼴만)] —
  #   회수 꼴 커밋 (gbthv1 · 부모 하나 · 회수 폴더만) 을 origin 에 push 한 뒤 클라우드 클론 (가지 위) + sha256 기록 (GM P2-b · 회수 커밋이 origin 가지의 조상) ·
  #   local = 클라우드 클론에서만 커밋 (push 안 함) · untracked = 커밋 안 함 · other_author = 이름이 gbthv1 이 아님 · extra_path = 회수 커밋이 다른 파일도 바꿈
  #   끝에 origin 의 카드에도 V1_기록_봉인 (이 런 · JSHA) 을 적는다 (reg_v1 — 메인 세션이 회수 전에 올려 둔 꼴 · Codex GV P1-3: 판정이 origin 끝의 카드도 본다). 클라우드 클론은 그 앞에 받아서 HEAD 는 그대로다 — HEAD 만 어긋난 사례가 그 까닭으로만 멈춘다
  local C=$CUR/cloud P=$CUR/collector how=${3:-push}
  rm -rf "$C" "$P"
  if [ "$how" = push ] || [ "$how" = other_author ] || [ "$how" = extra_path ] || [ "$how" = bad_raw ] || [ "$how" = raw_miss ] || [ "$how" = raw_dup ] || [ "$how" = raw_nodig ]; then
    "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$P" && mk_coll "$P" "${2:-}" "${4:-}" "${5:-}" || return 1
    [ "$how" = extra_path ] && echo extra >> "$P/kb/open_items.md"
    [ "$how" = bad_raw ] && echo x >> "$P/$DSTR/done.txt"   # 회수 커밋 안의 파일이 그 커밋의 RAW_SHA256SUMS 와 다름 (j09)
    [ "$how" = raw_miss ] && sed -i '/  node\.txt$/d' "$P/$DSTR/RAW_SHA256SUMS"   # GU F12 (j41): 한 줄 빠짐
    [ "$how" = raw_dup ] && sed -i "s/^.*  node\.txt\$/$(grep '  done\.txt$' "$P/$DSTR/RAW_SHA256SUMS")/" "$P/$DSTR/RAW_SHA256SUMS"   # GU F12 (j41b): 그 자리에 다른 줄이 두 번
    [ "$how" = raw_nodig ] && sed -i 's/^[0-9a-f]\{64\}  node\.txt$/node.txt/' "$P/$DSTR/RAW_SHA256SUMS"   # Codex GV P2-2 (j45c): 이름만 있고 해시가 없는 줄
    if [ "$how" = other_author ]; then "$GITR" -C "$P" add -A && G -C "$P" commit -q -m collect || return 1
    else "$GITR" -C "$P" add -A && "${GBN[@]}" "$GITR" -C "$P" commit -q -m collect || return 1; fi
    "$GITR" -C "$P" push -q origin "$BR" || return 1
  fi
  "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$C" || return 1
  if [ "$how" = local ] || [ "$how" = untracked ]; then mk_coll "$C" "${2:-}" || return 1; fi
  if [ "$how" = local ]; then "$GITR" -C "$C" add -A && "${GBN[@]}" "$GITR" -C "$C" commit -q -m collect || return 1; fi
  JSHA=$(sha256sum < "$C/$DSTR/v1_uma_energies.json" | cut -c1-64)
  case $1 in none) ;; wrong) JSHA=$(printf other | sha256sum | cut -c1-64); rec_sha "$C" "$JSHA" both;; *) rec_sha "$C" "$JSHA" "$1";; esac || return 1
  reg_v1 "$JID" "$JSHA"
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
k04() { mk_case k04; "$GITR" --git-dir="$CUR/origin.git" branch -q -m "$SBR" other-br; run_block "$SUB"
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
  reg_v1 "$id" "$S"; run_fet "$FET"
  chk "e01 ④ 회수 블록 — push · 새 커밋 1 · 파일 13 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0 · 커밋 이름 · 공동 작성 줄" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$J" && lldvar_intact && ! has "$CUR/home"'
  rm -rf "$CUR/cloud"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$CUR/cloud" && rec_sha "$CUR/cloud" "$S" both "$id"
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
  reg_v1 "$id" "$(cut -c1-64 "$J/out/v1_uma_energies.json.sha256")"; run_fet "$FET"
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
  reg_v1 "$id2" "$(cut -c1-64 "$(jdir "$id2")/out/v1_uma_energies.json.sha256")"; run_fet "$FET"
  chk "e03 ⑤ 회수 — 봉인된 폴더 하나 (멈춘 폴더는 둠) · push · 파일 13" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$(jdir "$id2")" && [ -f "$J/STOPPED.txt" ]'; }
e04() { mk_case e04; echo 2 > "$CUR/mock/busy_after"; run_block "$SUB"; local id J; id=$(rid); wait_session; J=$(jdir "$id")
  chk "e04 시작 직전 GPU 문턱 (블록 ④ · 실행기 검사는 빔 · 드라이버 직전 바쁨) — STOPPED 'GPU 문턱 — 시작 직전' · PREFLIGHT_RC=0 DRIVER_RC=- · 드라이버 안 띄움" eval 'started "$id" &&
    grep -q "GPU 문턱 — 시작 직전" "$J/STOPPED.txt" && grep -q "^RC=2 .* PREFLIGHT_RC=0 DRIVER_RC=-$" "$J/done.txt" && [ ! -e "$J/driver.pid" ] && grep -q "— 시작 직전 GPU 다시" "$J/gates.txt"'; }

# ───────────────────────────── 회수 블록 (§4)
f01() { mk_case f01 wt; put_job; run_fet "$FET"
  chk "f01 양성 — push · 새 커밋 1 · 파일 13 · RAW_SHA256SUMS · 봉인 바이트 그대로 · 가림 · 누출 0 · 커밋 이름 · 공동 작성 줄" eval '[ "$LAST_RC" = 0 ] && verify_pushed'
  chk "f01 화면 (런 줄 ~ · 홈 경로 없음) · ~/lldvar · 메인 그대로 · 세션 ref 정리 경고 없음 (GN P2-2)" eval 'has "런 $JID · ~/work/runs/gbthv1_$JID" && ! has "$CUR/home" && lldvar_intact && no_srx_warn && has "== ④ 보내는 곳" && has "→ push 블록 (§4-1) 앞에: ID=$JID DG="'; }
f02() { mk_case f02 wt; put_job; : > "$CUR/mock/tmux_s_gbthv1"; run_block "$FET"
  chk "f02 음성 (tmux gbthv1 아직 있음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ tmux gbthv1 이 아직 있다"'; }
f02b() { mk_case f02b wt; put_job; : > "$CUR/mock/tmux_s_gbthv1x"; run_fet "$FET"
  chk "f02b 양성 (다른 이름 세션 gbthv1x — 이름 정확히) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f03() { mk_case f03 wt; put_job; bash "$CUR/kbin/run_gb_theta_uma_kgy.sh" --run "$JID" > /dev/null 2>&1 & local p=$!; echo "$p" > "$(jdir)/run.pid"; run_block "$FET"; { kill "$p"; wait "$p"; } 2>/dev/null
  chk "f03 음성 (run.pid 의 실행기 (--run 이 ID) 가 아직 돈다) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 실행기 (PID $p) 가 아직 돈다"'; }
f03b() { mk_case f03b wt; put_job; sleep 60 & local p=$!; echo "$p" > "$(jdir)/run.pid"; run_fet "$FET"; { kill "$p"; wait "$p"; } 2>/dev/null
  chk "f03b 양성 (run.pid 의 PID 가 살아 있지만 남의 프로세스 — PID 재사용) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f04() { mk_case f04 wt; put_job; echo "STOP: x" > "$(jdir)/STOPPED.txt"; run_block "$FET"
  chk "f04 음성 (STOPPED.txt 있음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ STOPPED.txt 가 있다"'; }
f05() { mk_case f05 wt; put_job; sed -i 's/^RC=0 /RC=4 /' "$(jdir)/done.txt"; run_block "$FET"
  chk "f05 음성 (done.txt RC=4) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f06() { mk_case f06 wt; put_job; printf '%064d  v1_uma_energies.json\n' 0 > "$(jdir)/out/v1_uma_energies.json.sha256"; run_block "$FET"
  chk "f06 음성 (봉인 ≠ 옆 .sha256) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 봉인 sha256 ≠ 옆 .sha256"'; }
f07() { mk_case f07 wt; put_job; sed -i 's/^sealed_sha256=.*/sealed_sha256=0000/' "$(jdir)/out/progress.txt"; run_block "$FET"
  chk "f07 음성 (progress.txt sealed_sha256 이 이 봉인이 아님) — ① 멈춤" eval 'fet_stop "①" && has "⛔ progress.txt 가 이 봉인을 가리키지 않는다"'; }
f08() { mk_case f08 wt; put_job; sed -i '/^verdict=/d' "$(jdir)/out/progress.txt"; run_block "$FET"
  chk "f08 음성 (progress.txt 에 'verdict=봉인 끝' 없음) — ① 멈춤" eval 'fet_stop "①" && has "⛔ progress.txt 가 이 봉인을 가리키지 않는다"'; }
f09() { mk_case f09 wt; put_job; echo '! x' >> "$(jdir)/in/01_d00p00.in"; run_block "$FET"
  chk "f09 음성 (런 in/ 사본 바뀜) — ① 멈춤" eval 'fet_stop "①" && has "⛔ 런의 입력 사본 ≠ 핀"'; }
f10() { mk_case f10 wt; put_job; sed -i "s/ · 드라이버 sha256 ${DRV_SHA:0:8}/ · 드라이버 sha256 00000000/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f10 음성 (node.txt 드라이버 sha256 ≠ 핀) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256"'; }
f11() { mk_case f11 wt; put_job; sed -i "s/^실행기 sha256 ${RUN_SHA:0:8}/실행기 sha256 00000000/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f11 음성 (node.txt 실행기 sha256 ≠ 핀) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256"'; }
f12() { mk_case f12 wt; put_job; sed -i 's/^MODE=v1-run /MODE=sweep /' "$(jdir)/node.txt"; run_block "$FET"
  chk "f12 음성 (node.txt MODE ≠ v1-run) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256 (또는 MODE)"'; }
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
f24() { mk_case f24 wt; put_job; mk_race_git; run_fet "$FET"
  chk "f24 양성 (commit 뒤 push 전에 origin 이 앞섬) — 받기 · rebase · push · 새 커밋 2" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2 && grep -qx race "$CUR/verify/kb/open_items.md"'; }
f25() { mk_case f25 wt; put_job; rm "$(jdir)/gpumem.csv" "$(jdir)/gpu_ours.csv" "$(jdir)/out/progress.json"; run_fet "$FET"
  chk "f25 양성 (선택 기록 gpumem · gpu_ours · progress.json 없음) — push · 파일 10" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "RAW_SHA256SUMS chain.log done.txt gates.txt node.txt preflight.log progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 "'; }
f26() { mk_case f26 wt; put_job; rm "$(jdir)/preflight.log"; run_block "$FET"
  chk "f26 음성 (필수 기록 preflight.log 없음) — ① 멈춤 (사본 한 번 · GL R2)" eval 'fet_stop "①" && has "⛔ 파일 없음: preflight.log"'; }
f27() { mk_case f27 wt; put_job; echo "y $CUR/home/work/runs/gbthv1_$JID/out" >> "$(jdir)/run.log"; run_fet "$FET"
  chk "f27 양성 (실행 기록에 홈 절대 경로) — ~ 로 가림 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "y ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log"'; }
f28() { mk_case f28 wt; put_job; relink_home; echo "y $CUR/realhome/work/runs/gbthv1_$JID/out" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_fet "$FET"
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
  run_fet "$FET"
  chk "f30 양성 (② 받기 때 원본의 봉인 · 옆 .sha256 · progress 를 서로 맞춘 다른 짝으로 바꿈 — GL R2) — 검사한 사본 (원래 짝) 을 올린다 · 올린 progress = S1" eval '[ "$LAST_RC" = 0 ] && [ ! -e "$CUR/mock/hook_once" ] &&
    verify_pushed 1 "" "$CUR/orig/gbthv1_$JID" && grep -qx "sealed_sha256=$S0" "$CUR/verify/$DSTR/progress.txt"'; }
f31() { mk_case f31 wt; put_job; mkdir -p "$CUR/tmpd" "$CUR/precious" "$CUR/precious2"; echo keep > "$CUR/precious/k"; echo keep > "$CUR/precious2/k"
  run_fet "trap 'echo USER_EXIT_TRAP' EXIT; TD=$CUR/precious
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
f35() { mk_case f35 wt; put_job; relink_home3; printf 'a %s/l1/a/work/runs/gbthv1_%s/out\nb %s/l2/b/work/x\nc %s/realhome/y\n' "$CUR" "$JID" "$CUR" "$CUR" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_fet "$FET"
  chk "f35 양성 (홈이 3 단 링크 · 기록에 가운데 단 경로 둘 · 실제 경로 — GL R3) — 단마다 ~ 로 가림 · push · 홈 글자 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qx "a ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" &&
    grep -qx "b ~/work/x" "$CUR/verify/$DSTR/run.log" && grep -qx "c ~/y" "$CUR/verify/$DSTR/run.log" && ! has "$CUR/home" && ! has "$CUR/realhome" && ! has "$CUR/l1" && ! has "$CUR/l2"'; }
f36() { mk_case f36 wt; put_job; relink_home; echo "y $CUR/home/work/runs/gbthv1_$JID/out" >> "$CUR/realhome/work/runs/gbthv1_$JID/run.log"; run_fet "$FET" HOME="$CUR/realhome"
  chk "f36 양성 (실제 경로 셸 (HOME = 실제 경로) · 기록에 논리 홈 경로 — getent passwd 의 홈으로 가림 · GL R3 대칭) — push · 홈 글자 0" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 "" "$CUR/realhome/work/runs/gbthv1_$JID" &&
    grep -qx "y ~/work/runs/gbthv1_$JID/out" "$CUR/verify/$DSTR/run.log" && ! has "$CUR/home" && ! has "$CUR/realhome"'; }
f37() { mk_case f37 wt; put_job; mk_py_scan_fail dir; run_block "$FET"
  chk "f37 음성 (③ 누출 검사 도구가 오류 · 종료 2 — '없음' 으로 안 읽는다) — ③ 멈춤 · 그 오류 줄 · '가린 뒤에도 남았다' 아님" eval 'fet_stop "③" && has "⛔ 가림 · 누출 검사 오류 (가짜)" && ! has "가린 뒤에도 남았다"'; }
f37b() { mk_case f37b wt; put_job; mk_py_scan_fail file; run_block "$FET"
  chk "f37b 음성 (① 봉인 누출 검사 도구가 오류 · 종료 2) — ① 멈춤 · '봉인 안에 … 있다' 아님" eval 'fet_stop "①" && has "⛔ 가림 · 누출 검사 오류 (가짜)" && ! has "봉인 안에"'; }
f37c() { mk_case f37c wt; put_job; touch "$CUR/mock/getent_fail"; run_block "$FET"
  chk "f37c 음성 (getent passwd 가 홈을 못 줌 — 별칭 하나를 모른다) — ① 멈춤 '홈 경로를 못 읽었다'" eval 'fet_stop "①" && has "⛔ 홈 경로를 못 읽었다"'; }
f38() { mk_case f38 wt; put_job; mk_race_git; run_fet "$FET" GIT_AUTHOR_NAME=inherited GIT_AUTHOR_EMAIL=inherited@example.invalid GIT_COMMITTER_NAME=inherited GIT_COMMITTER_EMAIL=inherited@example.invalid
  chk "f38 양성 (셸이 GIT_AUTHOR_* · GIT_COMMITTER_* 를 물려받음 + push 전 origin 이 앞섬 — GL R3) — commit · rebase 둘 다 이름 gbthv1 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2 && grep -qx race "$CUR/verify/kb/open_items.md"'; }
f38b() { mk_case f38b wt; put_job; mk_git_env commit GIT_AUTHOR_NAME=evil; run_block "$FET"
  chk "f38b 음성 (commit 에 작성자 이름이 다시 들어옴) — ④ 멈춤 '커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f38c() { mk_case f38c wt; put_job; mk_git_env commit-tree GIT_COMMITTER_NAME=evil race; run_fet "$FET"
  chk "f38c 음성 (§4 commit 뒤 origin 이 앞서 push 블록이 commit-tree 로 다시 씀 · 거기 커미터 이름이 다시 들어옴) — push 블록 ③ '⛔ 올릴 커밋 이름' · push 안 함 (origin 끝 = race)" eval 'psh_stop "③" && has "⛔ 올릴 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다 — push 안 함" &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" log -1 --format=%s "$BR")" = race ]'; }
f38d() { mk_case f38d wt; put_job; local M=$CUR/home/Yonghoon-DEM-DFT; "$GITR" -C "$M" config author.name other && "$GITR" -C "$M" config author.email other@example.invalid &&
  "$GITR" -C "$M" config committer.name other && "$GITR" -C "$M" config committer.email other@example.invalid; run_fet "$FET"
  chk "f38d 양성 (저장소 설정에 author · committer 이름이 남의 것) — 이름 gbthv1 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f38e() { mk_case f38e wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/commit-msg; printf '#!/bin/sh\nprintf "\\nSigned-off-by: %s <%s@synth-node-07>\\n" %s %s >> "$1"\n' "$TUSER" "$TUSER" "$TUSER" "$TUSER" > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f38e 음성 (commit-msg 훅이 메시지에 계정 · 호스트 줄을 더함) — ④ 멈춤 '커밋 이름 · 메시지' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f38f() { mk_case f38f wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/commit-msg; printf '#!/bin/sh\nsed -i "1s/^/[synth-node-07] /" "$1"\n' > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f38f 음성 (commit-msg 훅이 제목을 바꿈 · 줄 수는 같음) — ④ 멈춤 · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋 이름 · 메시지가 gbthv1"'; }
f39() { mk_case f39 wt; put_job; echo "runner ~/work/wt_gbth/tools/wad/run_gb_theta_uma_kgy.sh --run $JID" >> "$(jdir)/chain.log"; run_fet "$FET"
  chk "f39 양성 (기록에 실행기 파일 이름 run_gb_theta_uma_kgy.sh — 허용 목록) — push · 그 이름은 남음" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -qF "tools/wad/run_gb_theta_uma_kgy.sh --run $JID" "$CUR/verify/$DSTR/chain.log"'; }
f39b() { mk_case f39b wt; put_job; echo "runner /srv/$TUSER/run_gb_theta_uma_kgy.sh" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f39b 음성 (허용 목록은 그 파일 이름만 — 같은 줄의 /srv/<계정>/ 은 잡는다) — ③ 멈춤 '계정 이름 남음 (chain.log)'" eval 'fet_stop "③" && has "⛔ 계정 이름 남음 (chain.log)"'; }
f40() { mk_case f40 wt; put_job; printf '*.log\n*.txt\n' > "$CUR/gexcl"; printf '[core]\n\texcludesFile = %s\n' "$CUR/gexcl" > "$CUR/home/.gitconfig"; run_fet "$FET"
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
# 회수 블록의 가림 · 누출 도구 (RX) 단위 — 블록 글에서 꺼내 픽스처로 (GL R3 · 3 단 링크 · 옆 이름 · 경계 · 허용 목록 · 오류 종료 2 · GV: 글자 그대로만 — 서식은 풀지 않는다)
x01() {
  local RX="" F=$T/rx o rc
  eval "$(sed -n "/^RX='/,/'\$/p" <<< "$FET")"
  rm -rf "$F"; mkdir -p "$F/l1" "$F/l2" "$F/realhome" "$F/log" "$F/out" "$F/s"
  ln -s ../realhome "$F/l2/b"; ln -s ../l2/b "$F/l1/a"; ln -s l1/a "$F/home"
  printf 'p1 %s/home/w\np2 %s/l1/a/w\np3 %s/l2/b/w\np4 %s/realhome/w\nHOME=%s/home\nq "%s/home"\nPATH=%s/home/bin:%s/realhome/bin\n' "$F" "$F" "$F" "$F" "$F" "$F" "$F" "$F" > "$F/log/a.log"
  printf 'n1 %s/home2/w\nn2 %s/home.bak/w\n' "$F" "$F" > "$F/log/b.log"; printf '\xff\xfe raw %s/home/z\n' "$F" > "$F/log/c.bin"
  rx() { timeout -k 5 60 "$PY3" -I -c "$RX" "$@"; }
  PVX=("$F/home" "$F/realhome" "$F/home" "acctb $TUSER" "synth-node-07.lab.invalid synth-node-07" "192.0.2.77 2001:db8::77")
  rx red "${PVX[@]}" "$F/log" "$F/out"; rc=$?
  chk "x01 가림 — 종료 0 · 3 단 링크 별칭 · HOME= · 따옴표 · PATH 꼴 다 ~ · 옆 이름 <홈>2 · <홈>.bak 은 그대로 · 깨진 바이트 보존" eval '[ $rc = 0 ] && [ "$(cat "$F/out/a.log")" = "$(printf "p1 ~/w\np2 ~/w\np3 ~/w\np4 ~/w\nHOME=~\nq \"~\"\nPATH=~/bin:~/bin")" ] &&
    cmp -s "$F/log/b.log" "$F/out/b.log" && [ "$(head -c 2 "$F/out/c.bin" | od -An -tx1 | tr -d " ")" = fffe ] && grep -qF " raw ~/z" "$F/out/c.bin"'
  o=$(rx scan "${PVX[@]}" "$F/out"); rc=$?
  chk "x01 누출 — 가린 사본에서 옆 이름 '홈 경로 남음 (b.log)' · 종료 1 · 깨진 바이트 파일 (c.bin) 은 여기서 안 막는다 (마지막 문 GV 몫)" eval '[ $rc = 1 ] && [ "$o" = "⛔ 홈 경로 남음 (b.log)" ]'
  sc() { printf '%s\n' "$1" > "$F/s/t.txt"; o=$(rx scan "${PVX[@]}" "$F/s/t.txt"); rc=$?; }
  local miss="" w E=$'\e' CR=$'\r'
  for w in "/tmp/torchinductor_$TUSER/x|계정" "${TUSER^^} here|계정" "/srv/$TUSER/run_gb_theta_uma_kgy.sh|계정" "x SYNTH-NODE-07.LAB.INVALID|호스트" "at synth-node-07:22|호스트" \
           "192.0.2.9.|IP" "10.0.0.1:8080|IP" "[2001:db8::77]:22|IP" "$F/l2/b/q|홈" \
           "peer [2001:DB8::77]:22|IP" "x 2001:0db8:0000:0000:0000:0000:0000:0077.|IP" "fe80::1ff:fe23:4567:890a%eth0|IP" "2001:db8::778|IP" "::ffff:192.0.2.1|IP" \
           "ip_2001:db8::77|IP" "ip_2001:DB8::77|IP" "ip_2001:0db8:0000:0000:0000:0000:0000:0077|IP" "at 192.168.01.01|IP" "x_10.0.0.1|IP" \
           "${TUSER^}-HOST|계정" "~/x/run_gb_theta_uma_kgy.sh.bak|계정" "~/x/xrun_gb_theta_uma_kgy.sh|계정" "run_gb_theta_uma_kgy.sh_old|계정" \
           "peer fe80::2.|IP" "fe80::3: up|IP" \
           "peer:2001:db8::77|IP" "peer:2001:db8::88%eth0|IP" "node_2001:db8::88.txt|IP" "peer=2001:db8::7.conf|IP" "ip-2001:db8::77|IP" "2001:db8::7.csv|IP" \
           "addr 192.000.002.077|IP" "ver 1.192.0.2.77|IP" "peer=192.0.2.19.22|IP" "peer 192.0.2.8.22|IP" "1.192.0.2.8|IP" "1.2.3.4.5|IP" "2026-12-17 10:15:00,123 · 300.1.2.3.4|IP" \
           "<b>192.0.2.8</b>|IP" "peer=<2001:db8::88>|IP" "**$TUSER**|계정" "<a title=\"2001:db8::88\">|IP" "<!-- synth-node-07 -->|호스트" "3/15${CR}192.0.2.8|IP" "${E}[31m192.0.2.8${E}[0m|IP" "${E}[31m2001:db8::88${E}[0m|IP"; do
    sc "${w%|*}"; [ $rc = 1 ] && [ "$(grep -c . <<< "$o")" = 1 ] && grep -qE "^⛔ ${w##*|}[^(]* 남음 \(t\.txt\)$" <<< "$o" || miss="$miss [${w%|*}]"
  done
  chk "x01 누출 잡음 (종료 1 · 종류와 파일 이름만 찍음) — 밑줄 경계 · 대문자 · 허용 목록 밖 · FQDN · IPv4 (남의 것 · 포트 · 끝 마침표 · 0 채움 · 앞 · 뒤 마디) · IPv6 (대문자 · 확장형 · 남의 주소 · 영역 꼬리 · 사상 · 라벨 쌍점 · 밑줄 · 줄표 · 등호 뒤 · 확장자 앞) · 실행기 이름 경계 · 가운데 단 경로 (GM P1-1 · GN P1-1 · GP P1-2) ·
    서식 안에 통째로 든 주소 · 이름 (태그 · 꺾쇠 · 별표 · 주석 · CR · ANSI 색)${miss:+ — 못 잡음:$miss}" eval '[ -z "$miss" ]'
  miss=""
  for w in "${TUSER}2 x${TUSER} ${TUSER}x" "~/w/run_gb_theta_uma_kgy.sh" "synth-node-070" "256.1.1.1" "v 2.8.0+cu128 · 550.54.15" \
           "[12:00:00] c10::Error · std::vector · at::Tensor · 10:15:00.123 · 2.21.0 · aa:bb:cc:dd:ee:ff · 0.0512 J/m²" "sha 07068e9c76702ca1… · RC=0 · 2026-12-17T10:15:00+0900" \
           "uuid 123e4567-e89b-12d3-a456-426614174000 · at::native::add · c10::cuda::CUDAError" "torch.nn.Module._call_impl · x**2 · <b>bold</b> 2.8.0 · in <module>" "2026-12-17 10:15:00,123 · 1.2.3" \
           "std::vector c10::Error 12:45:30 3.11.15" "progress 3/15${CR}progress 4/15" "a < b > c · 1.2 < 3.4 · 0.2<G/B<1.0" "256.300.1.2.999" "v 1.2.3.0001 · 2001.1.2.3" \
           "File __init__.py, in _call_impl · self._fn · v1_uma_energies.json · __main__ · snake_case_10_20 · x_1.2.3" "== ① 사본 — 홈 · 판 ✓ · 3812 / 24576 MiB" "~/run ~label~ · ~/work/runs/gbthv1_x · a~b"; do
    sc "$w"; [ $rc = 0 ] && [ -z "$o" ] || miss="$miss [$w]"
  done
  chk "x01 누출 아님 (종료 0) — 이어진 낱말 · 허용 목록 · 이어진 호스트 · 범위 밖 · 판 번호 · 시각 · C++ 이름 · MAC 꼴 · 숫자 · 해시 · UUID · CR 진행 줄 · 부등호 · 다섯 마디라도 IPv4 창이 없음 · 밑줄 많은 줄${miss:+ — 잘못 잡음:$miss}" eval '[ -z "$miss" ]'
  miss=""; local A6=2001:0db8:0000:0000:0000:0000:0000:0001   # 12-23 agy (⚑보조) P2-2 · P1-1 — 2 단계 시험 gv30 과 같은 목록
  for w in "node1.2001:db8::7" "node1.2001::7" "hosta.2001::7" "server0.fe80::1" "v6.::1" "x.::1" "2001:db8::1234cpu" "2001:db8::1234end" "2001:db8::1234err" "2001:db8::1234a" "2001:0db8:0:0:0:0:0:1234abc" \
           "$A6" "node$A6" "cafe$A6" "ip$A6" "${A6}z" "2001:db8::1z" "2001:db8::1node" "2001:db8::deadbeef" "host::ffff:c000:0201" "addrfe80::7" "x2001::7" "std::1" "cub::0" "7fe80::abcd" \
           "peer_fe80::7" "peer_fe80::abcd" "peer.fe80::abcd" "xfe80::abcd:beef" "FE80::1%eth0" ":2001:db8::5" "addr:2001:db8::5/64" "2001:db8::7:zz" "peer c10:: up" "1:2:3:4:5:6:7:8" "a::b::" "::1"; do
    sc "$w"; [ $rc = 1 ] && [ "$o" = "⛔ IP 주소 남음 (t.txt)" ] || miss="$miss [$w → $rc]"
  done
  chk "x01 누출 잡음 (agy P2-2 · P1-1) — 글자가 바로 앞 · 뒤에 붙은 IPv6 (줄인 꼴 · 안 줄인 꼴) · 점 뒤 콜론 둘 · 이름과 못 가르는 꼴도 숫자로 시작하는 낱말이면 멈춤${miss:+ — 못 잡음:$miss}" eval '[ -z "$miss" ]'
  miss=""
  for w in "std::vector · std::bad_alloc · std::__cxx11::basic_string · obj::add · torch::jit::decode · at::cuda::Device · c10::Error · c10d::TCPStore · integer :: n" \
           "12:34:56 · 1-02:03:04 · f.f90:12:34: error · 00:1a:2b:3c:4d:5e · 10:20:30:40 · v.7.4.1 starts · 1.0E-02: 3" "xfe80::abcd" "x_2fe80::abcd" "bF0x2::"; do
    sc "$w"; [ $rc = 0 ] && [ -z "$o" ] || miss="$miss [$w]"
  done
  chk "x01 누출 아님 (agy P2-2 뒤) — C++ · Fortran 이름 · 시각 · MAC 은 그대로 지나가고, 못 잡는 것으로 적어 둔 셋 (앞 글자에 붙은 콜론 둘 · 두 낱말이 다 숫자로 시작하지 않음) 도 지나간다${miss:+ — 다름:$miss}" eval '[ -z "$miss" ]'
  miss=""
  for w in "peer 2001:db8:**:88**" "host 192.0.<b>2.8</b>" "192&#46;0&#46;2&#46;8" "peer 192.0._2.8_" "peer [192.0.](u)2.8" "peer 192.0.<!-- x -->2.8"; do
    sc "$w"; [ $rc = 0 ] && [ -z "$o" ] || miss="$miss [$w]"
  done
  chk "x01 계약 4 — 일부러 안 잡음 (종료 0): 마크다운 · HTML · 문자 참조 · 주석으로 쪼갠 주소 (그려야만 이어진다 — push 블록의 기록 보기에서 사람이 본다)${miss:+ — 잡음:$miss}" eval '[ -z "$miss" ]'
  # JSON — progress.json 의 문자열을 풀어서도 본다 (이스케이프 점 · 같은 키 둘 (앞 값) · 키 · 배열 안) · 못 읽는 JSON 은 여기서 안 막는다 (마지막 문 GV) · 실제 꼴은 지나간다
  rm -rf "$F/sj"; mkdir -p "$F/sj"; miss=""
  for w in '{"m": "192\u002e0\u002e2\u002e8"}|IP 주소' '{"m": "192\u002e0\u002e2\u002e8", "m": "x"}|IP 주소' '{"2001\u003adb8\u003a\u003a88": 1}|IP 주소' '{"a": ["x", {"z": "k\u0067y"}]}|계정 이름' '{"peer": "hosta.2001::7"}|IP 주소' '{"p": "2001\u003adb8::1234cpu"}|IP 주소'; do
    printf '%s\n' "${w%|*}" > "$F/sj/progress.json"; o=$(rx scan "${PVX[@]}" "$F/sj"); rc=$?
    [ $rc = 1 ] && [ "$o" = "⛔ ${w##*|} 남음 (progress.json)" ] || miss="$miss [${w%|*}]"
  done
  for w in '{"step": 3' '{"job": "v1", "step": 15, "wall_s": 27.3, "state": "done", "at": "2026-12-17 10:15:00"}'; do
    printf '%s\n' "$w" > "$F/sj/progress.json"; o=$(rx scan "${PVX[@]}" "$F/sj"); rc=$?; [ $rc = 0 ] && [ -z "$o" ] || miss="$miss [$w]"
  done
  chk "x01 JSON (GP P1-2) — 이스케이프 점 · 같은 키 둘의 앞 값 · 키 · 배열 안은 멈춤 · 못 읽는 JSON 은 안 막음 (GV 몫) · 실제 progress.json 꼴은 지나감${miss:+ — 어긋남:$miss}" eval '[ -z "$miss" ]'
  rm -rf "$F/fn"; mkdir -p "$F/fn"; : > "$F/fn/2001:db8::7.csv"; : > "$F/fn/node_2001:db8::88.txt"; o=$(rx scan "${PVX[@]}" "$F/fn"); rc=$?
  chk "x01 파일 이름 — 확장자 붙은 IPv6 · 밑줄 + 확장자 (Codex A ipv6file · C filename_style) → 'IP 주소 남음 (두 이름)'" eval '[ $rc = 1 ] && [ "$o" = "⛔ IP 주소 남음 (2001:db8::7.csv node_2001:db8::88.txt)" ]'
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
NTAB="게이트 표 (v1_gates.json) 가 없거나 끝 코드와 다르다"
j01() { mk_case j01; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j01 양성 (v1-judge 종료 0) — 판정 끝 · 게이트 표 · 로그 · SHA256SUMS · 세션 ref 없음 · 정리 경고 없음" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && has "v1-judge 종료 0" && ( cd "$CUR/cloud/$OJ" && sha256sum -c --quiet SHA256SUMS ) && [ -s "$CUR/cloud/$OJ/v1_gates.json" ] &&
    [ -z "$("$GITR" -C "$CUR/cloud" for-each-ref refs/gbthv1)" ] && no_srx_warn'
  chk "j01 v1-judge 인자 그대로 (-I · 실행 판 사본 드라이버 · --sealed · --sha256 · 실행 당시 핀 --driver_sha256 · --ckpt_sha256 (GN P2-6) · --json · 상대 경로) · 한 번 · 판정 사본 = 실행 판 blob · 끝나면 지움 (GP P2-4)" eval '
    [ "$(cat "$CUR/mock/judge_calls")" = "-I $(cat "$CUR/mock/judge_path" 2>/dev/null) v1-judge --sealed $DSTR/v1_uma_energies.json --sha256 $JSHA --driver_sha256 $DRV_SHA --ckpt_sha256 $CK --json $OJ/v1_gates.json" ] && judge_from_sc'; }
j02() { mk_case j02; mk_cloud none; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$TSHA"
  chk "j02 음성 (sha256 을 open_items · 카드에 안 적음 — 카드 V1_기록_봉인 은 진짜 V1 런 그대로) — ② 멈춤 (카드 두 칸을 직접 읽음 · GU U4) · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ HEAD 의 카드 V1_기록_봉인 (런 · 봉인_sha256) 이 이 런 · 이 sha256 이 아니다" && [ "$(jcalls)" = 0 ]'; }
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
  chk "j08 음성 (종료 0 인데 게이트 표가 빔) — ③ 멈춤 · 폴더 지움" eval 'jud_stop "③" && has "$NTAB"'; }
j09() { mk_case j09; mk_cloud both "" bad_raw; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j09 음성 (회수 커밋 안의 파일이 그 커밋의 RAW_SHA256SUMS 와 다름 — 작업 트리 = 커밋 blob) — ① 멈춤 (RAW_SHA256SUMS 대조)" eval 'jud_stop "①" && has "done.txt: FAILED" && [ "$(jcalls)" = 0 ]'; }
j10() { mk_case j10; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA=abc
  chk "j10 음성 (SHA 가 64 자 아님) — ① 멈춤" eval 'jud_stop "①" && has "64 자 sha256 이 아니다"'; }
j11() { mk_case j11; mk_cloud both; mk_judge_stub; set_ledger "$CUR/cloud" sha256 "\"$(printf '1%.0s' $(seq 64))\""; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j11 음성 (작업 파일 원장 기준_체크포인트 ≠ 실행 판의 원장 · 봉인) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 작업 파일 원장 기준_체크포인트가 실행 판" && [ "$(jcalls)" = 0 ]'; }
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
  chk "k43 양성 (제한 갈래 · 합계 3.8 GB · 사용률 18 · 30 · 13 % — kgy 바탕 + 경계 30 · 사용자 12-17 '30 % 로 올림') — ④ 화면에 '제한 갈래 ✓' (사용자 결정 12-17) · ✅ 시작" eval 'started "$id" && has "  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 3812 / 24576 MiB · 계산 프로세스 조회 막힘 → 표본 3 개 (메모리 MiB / 사용률 %: 3812/18 · 3812/30 · 3812/13)" &&
    has "사용자 결정 12-17 '"'"'합계와 사용률'"'"'"'
  wait_session; J=$(jdir "$id")
  chk "k43 실행기 (제한 갈래로 검사 · 시작 직전 둘 다) — RC 0 · gates '제한 갈래 ✓' 2 · node.txt · chain.log 에 적힘 · 표본은 사용률 (gpu_util.csv · 우리 프로세스 표본 없음)" eval 'run_ok "$id" &&
    [ "$(grep -c "^  GPU    제한 갈래 ✓ — " "$J/gates.txt")" = 2 ] && grep -q "^GPU 제한 갈래 — 계산 프로세스 조회 막힘 (종료 1 · " "$J/node.txt" && grep -qF "$RMSG" "$J/node.txt" &&
    [ "$(grep -c "GPU 제한 갈래 — 계산 프로세스 조회 막힘" "$J/chain.log")" = 2 ] && grep -q "^0, 13$" "$J/gpu_util.csv" && [ ! -s "$J/gpu_ours.csv" ]'
  run_watch "bash \$HOME/work/wt_gbth/$WATCH --kgy $id" "$CUR/watch_r.txt"
  chk "k43 감시 — 'GPU    제한 갈래 ✓ 2 번' · GPU 줄에 사용률 최대 · 판정 ✓" eval 'w=$CUR/watch_r.txt; grep -q "^GPU    제한 갈래 ✓ 2 번 — 계산 프로세스 조회가 막힌 기계라" "$w" &&
    grep -q "^GPU    카드 최대 3.7 GB / 24 · 사용률 최대 13 %$" "$w" && grep -q "^판정   V1 봉인 ✓ · 단일점 15/15" "$w" && ! grep -q "⚠" "$w"'
  reg_v1 "$id" "$(cut -c1-64 "$J/out/v1_uma_energies.json.sha256")"; run_fet "$FET"
  chk "k43 회수 (제한 갈래 런) — push · gpu_util.csv 도 올림 (우리 프로세스 표본 없음)" eval '[ "$LAST_RC" = 0 ] &&
    verify_pushed 1 "RAW_SHA256SUMS chain.log done.txt gates.txt gpu_util.csv gpumem.csv node.txt preflight.log progress.json progress.txt run.log v1_uma_energies.json v1_uma_energies.json.sha256 " "$J"'; }
k44() { mk_case k44; printf '%s\n' "$RMSG" > "$CUR/mock/apps_restricted"; printf '0\n101\n0\n' > "$CUR/mock/util"; run_block "$SUB"
  chk "k44 음성 (제한 갈래 · 사용률 표본 하나가 101 % — 0–100 밖 · 12-21 V1 한 번 사용률 조건 뺌 (UTIL_MAX 100) 뒤에도 비교는 살아 있다) — ④ 멈춤 · 결박 탐침 안 돎" eval 'sub_stop "④" && has "제한 갈래 문턱: 표본마다 메모리 ≤ 8000 MiB · 사용률 ≤ 100 %" && [ ! -s "$CUR/mock/bind_calls" ]'; }
k44b() { mk_case k44b; echo "Some other NVML error." > "$CUR/mock/apps_restricted"; run_block "$SUB"
  chk "k44b 음성 (계산 프로세스 조회가 종료 1 · 다른 문구) — ④ 멈춤 (제한 갈래 아님)" eval 'sub_stop "④" && has "계산 프로세스 조회 실패 (종료 1 " && ! has "제한 갈래 ✓"'; }
# 사용자 12-21 (결정 D-2026-12-21-dem-req03-gb-theta-uma-amend6-v1-util-gate-off · 이 V1 한 번): 제한 갈래 사용률 조건 뺌 — kgy 실측 (남의 잡 57–65 %) 이 ④ 를 지나 시작 · 메모리 문턱은 그대로 (k44d)
k44c() { mk_case k44c; printf '%s\n' "$RMSG" > "$CUR/mock/apps_restricted"; printf '62\n65\n57\n' > "$CUR/mock/util"; run_block "$SUB"; local id; id=$(rid)
  chk "k44c 양성 (제한 갈래 · 사용률 62 · 65 · 57 % — kgy 12-21 실측 · 사용률 조건 뺌) — ④ '제한 갈래 ✓' · ✅ 시작" eval 'started "$id" && has "12-21 V1 한 번 사용률 조건 뺌"'
  wait_session; }
k44d() { mk_case k44d; printf '%s\n' "$RMSG" > "$CUR/mock/apps_restricted"; printf '62\n65\n57\n' > "$CUR/mock/util"; echo "0, NVIDIA GeForce RTX 3090, 8001, 24576" > "$CUR/mock/gpu"; run_block "$SUB"
  chk "k44d 음성 (제한 갈래 · 카드 합계 8,001 MiB — 메모리 문턱은 그대로) — ④ 멈춤" eval 'sub_stop "④" && has "제한 갈래 문턱: 합계 ≤ 8000 MiB"'; }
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
f55() { mk_case f55 wt; put_job; mk_race_git dst; run_fet "$FET"
  chk "f55 음성 (§4 commit 뒤 origin 에 같은 목적 폴더의 다른 파일이 들어옴 — Codex concurrent) — push 블록 ③ 멈춤 '… 가 이미 있다 (다른 내용)' · push 안 함 (origin 끝 = race)" eval 'psh_stop "③" &&
    has "⛔ origin $BR 에 $DSTR 가 이미 있다 (다른 내용)" && [ "$("$GITR" --git-dir="$CUR/origin.git" log -1 --format=%s "$BR")" = race ] &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" ls-tree --name-only "$BR" "$DSTR/")" = "$DSTR/extra.txt" ]'; }
f56() { mk_case f56 wt; put_job; mk_git_pushfail; run_fet "$FET"
  chk "f56 ① push 블록 push 실패 (인증 꼴) — 멈춤 · origin 그대로 · 로컬 회수 ref 남음" eval '[ "$LAST_RC" -ne 0 ] && has "Authentication failed" && [ "$(origin_sha)" = "$BASE" ] && last_stage "④" &&
    "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" rev-parse -q --verify "refs/gbthv1/collect/$JID" > /dev/null'
  G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated1 && G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated2; run_psh ""
  chk "f56 ② 같은 push 블록을 다시 (worktree HEAD 위에 관계없는 커밋 둘 — Codex retry_with_unrelated_head) — push · 새 커밋 하나만 · 관계없는 커밋 안 올라감" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 &&
    ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -q "^unrelated"'; }
f56b() { mk_case f56b wt; put_job; G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated1 && G -C "$CUR/home/work/wt_gbth" commit -q --allow-empty -m unrelated2; run_fet "$FET"   # GU: §4 쪽 (옛 f56 ② 는 §4 를 다시 돌렸다)
  chk "f56b 양성 (§4 앞에 worktree HEAD 위에 관계없는 커밋 둘 — Codex retry_with_unrelated_head 의 §4 쪽) — §4 가 받은 판 (C0) 으로 옮겨 그 위에 커밋 · push 블록 push 한 번 · 새 커밋 하나만 · 관계없는 커밋 안 올라감" eval '[ "$LAST_RC" = 0 ] && verify_pushed 1 &&
    ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -q "^unrelated"'; }
f57() { mk_case f57 wt; put_job; mk_side_commit || { chk "f57 준비" false; return; }
  mk_git_after fetch 'rm -f "$ONCE"; printf "%s\t\tbranch x of y\n" "'"$OTHER"'" > "$("$GITR" -C "'"$CUR/home/work/wt_gbth"'" rev-parse --absolute-git-dir)/FETCH_HEAD"'
  run_fet "$FET"
  chk "f57 음성 (② 받기 뒤 FETCH_HEAD 가 다른 후손으로 바뀜 — GM P2-b) — 이 세션 전용 ref 로 옮김 · push · 새 커밋 하나 (옆 커밋 안 올라감)" eval '[ "$LAST_RC" = 0 ] && [ ! -e "$CUR/mock/after_once" ] &&
    verify_pushed 1 && ! "$GITR" --git-dir="$CUR/origin.git" log --format=%s "$BR" | grep -qx side'; }
f63() { mk_case f63 wt; put_job; mk_git_hook push "\"\$GITR\" -C '$CUR/home/work/wt_gbth' -c user.name=x -c user.email=x@x commit -q --allow-empty -m sneaky"; run_fet "$FET"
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
  chk "f64 음성 (node.txt 의 코드 사본 목록 sha256 ≠ 회수 핀 CODE_SHA — GM P2-d) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256"'; }

# 판정 — GM P2-b (가지 · 회수 커밋 · blob) · P2-c (봉인 칸)
j13() { mk_case j13; mk_cloud both; mk_judge_stub; "$GITR" -C "$CUR/cloud" checkout -q -b other-local-branch; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j13 음성 (클라우드가 다른 가지 위 — Codex cloud_shell_only other_branch) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 가지 $BR 위가 아니다" && [ "$(jcalls)" = 0 ]'; }
j14() { mk_case j14; mk_cloud both "" untracked; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j14 음성 (회수물이 커밋 안 됨 · 기록 둘은 커밋 — Codex cloud_shell_only) — ① 멈춤 '회수 커밋 … 꼭 하나가 아니다'" eval 'jud_stop "①" && has "⛔ 회수 커밋 (봉인 파일을 더한 커밋) 이 HEAD 에 꼭 하나가 아니다" && [ "$(jcalls)" = 0 ]'; }
j15() { mk_case j15; mk_cloud both "" local; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j15 음성 (회수 커밋이 이 클론에만 · origin 가지에 없음) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 회수 커밋이 origin $BR 에 없다" && [ "$(jcalls)" = 0 ]'; }
j16() { mk_case j16; mk_cloud both; mk_judge_stub; echo x >> "$CUR/cloud/$DSTR/done.txt"
  raw_all "$CUR/cloud/$DSTR"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j16 음성 (작업 트리의 회수 파일을 바꾸고 RAW_SHA256SUMS 도 맞춤 · 커밋 안 함) — ① 멈춤 '회수 커밋 blob 과 다르다'" eval 'jud_stop "①" && has "⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다" && [ "$(jcalls)" = 0 ]'; }
j17() { mk_case j17; mk_cloud both; mk_judge_stub; echo extra > "$CUR/cloud/$DSTR/extra.txt"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j17 음성 (회수 폴더에 커밋 안 된 파일 하나 더) — ① 멈춤" eval 'jud_stop "①" && has "⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다" && [ "$(jcalls)" = 0 ]'; }
j18() { mk_case j18; mk_cloud both; mk_judge_stub; local C=$CUR/cloud CC
  CC=$("$GITR" -C "$C" log --format=%H --diff-filter=A HEAD -- "$DSTR/v1_uma_energies.json"); echo y >> "$C/$DSTR/done.txt"
  raw_all "$C/$DSTR"; "$GITR" -C "$C" add -A && G -C "$C" commit -q -m later &&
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

# ───────────────────────────── GP-B (Codex GN · 사용자 결정 12-17 'GP 만들고 재확인') — 제출 · 회수 · 판정 (θ 쪽)
# GN P2-2: 이 세션 전용 ref — 지우기는 끝날 때 덫 (srx) 한 곳 · 받은 뒤 적은 값일 때만 (git update-ref -d 의 옛 값 대조) · 못 지우거나 못 읽으면 ⚠ 알림 ·
#   받기가 ref 를 쓴 뒤 실패 (k47 · f71 · f71b · j32 — 멈추고 안 남김) · 받기가 ref 없이 실패 (k04 · f71f · j32c — 경고 없음) · 끝에 지우기 직전 남이 바꿈 (k47b · f71c · j32b — 안 지움 · ⚠) ·
#   받은 값을 못 읽음 (k47c · f71d — 값 모르는 ref 는 안 지움 · ⚠) · 읽기 실패 (k47d · f71e — ⚠)
k47() { mk_case k47; push_origin adv o_adv; mk_git_fault fetch_fail 1; run_block "$SUB"
  chk "k47 음성 (받기가 세션 ref 를 쓴 뒤 종료 1) — ② 멈춤 · 세션 ref 안 남음 (끝날 때 그 값일 때만 지움) · 경고 없음 · tmux 0" eval 'sub_stop "②" && has "⛔ origin $SBR 를 못 받았다 (이 세션 전용 ref)"'; }
k47b() { mk_case k47b; push_origin adv o_adv; mk_git_fault upd_swap; run_block "$SUB"; local L id; id=$(rid)
  L=$(sess_left)
  chk "k47b 음성 (끝에 지우기 직전 남이 세션 ref 를 바꿈) — 시작은 됨 · 그 ref 는 안 지움 (받은 값이 아니다) · '⚠ … 못 지웠다' 알림" eval '[ "$LAST_RC" = 0 ] && has "✅ 시작했다 (tmux gbthv1 · 런 $id)" &&
    has "⚠ 이 세션 전용 ref refs/gbthv1/fetch-sub-" && has "를 못 지웠다 (지금 " && [ "$(grep -c . <<< "$L")" = 1 ] && [ "${L%% *}" = "$BASE" ]'
  wait_session; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "${L#* }" 2>/dev/null; }
k47c() { mk_case k47c; push_origin adv o_adv; mk_git_fault fer_empty 1; run_block "$SUB"; local L
  L=$(sess_left)
  chk "k47c 음성 (받은 값을 못 읽음 — for-each-ref 빈 값) — 값 모르는 ref 는 안 지움 · '받은 값 모름' 알림" eval '[ "$LAST_RC" = 0 ] && has "를 못 지웠다 (지금 " && has "받은 값 모름" && [ "$(grep -c . <<< "$L")" = 1 ]'
  wait_session; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "${L#* }" 2>/dev/null; }
k47d() { mk_case k47d; mk_git_fault fer_fail; run_block "$SUB"; local L
  L=$(sess_left)
  chk "k47d 음성 (세션 ref 읽기 실패) — '⚠ … 못 읽었다 — 남았는지 모른다' 알림" eval '[ "$LAST_RC" = 0 ] && has "⚠ 이 세션 전용 ref refs/gbthv1/fetch-sub-" && has "를 못 읽었다 — 남았는지 모른다"'
  wait_session; [ -z "$L" ] || "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "${L#* }" 2>/dev/null; }
k48() { chk "k48 구조 (GN P2-2) — 제출 블록 세션 ref 이름 = 괄호 안 mktemp 폴더 이름 (\$\$ · 초 단위 시각 아님) · 끝날 때 덫 (srx)" eval 'grep -qF "( IFS=\$'"'"' \t\n'"'"' && $GLR""ST=\$(mktemp -d) && readonly ST && FR=refs/gbthv1/fetch-sub-\${ST##*/} && srx() {" <<< "$SUB" &&
    grep -qF "trap '"'"'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- \"\$ST\"'"'"' EXIT" <<< "$SUB" && ! grep -qE "refs/gbthv1/[^ \";]*(\\\$\\\$|date )" <<< "$SUB"'; }

# 회수 — GN P1-1 주소 (글자 그대로 · 커밋 전 ③ 멈춤 · 원격 그대로): 조회한 IPv6 가 라벨 쌍점 뒤 (f66) · 남의 IPv6 + 영역 꼬리 + 라벨 (f66b) · 밑줄 + 확장자 (f66c) · 0 을 채운 IPv4 (f66h) ·
#   ANSI 로 갈린 IPv6 는 ⑤ 마지막 문이 ESC 글자로 (f66d) · 마크다운 · HTML 로 갈린 주소는 계약 4 — 안 잡고 push 블록의 기록 보기에 그 줄이 뜬다 (f66e · f66f)
f66() { mk_case f66 wt; put_job; echo "peer:2001:db8::77" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f66 음성 (조회한 주소가 라벨 쌍점 뒤 peer:2001:db8::77 — Codex own_labelled) — ③ 멈춤 'IP 주소 남음 (run.log)' · 전송 전 · 원격 그대로" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
f66b() { mk_case f66b wt; put_job; echo "peer:2001:db8::88%eth0" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f66b 음성 (남의 IPv6 + 영역 꼬리 · 라벨 쌍점 뒤 — Codex zone_labelled) — ③ 멈춤" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
f66c() { mk_case f66c wt; put_job; echo "saved node_2001:db8::88.txt" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f66c 음성 (밑줄 + 확장자 node_2001:db8::88.txt — Codex filename_style) — ③ 멈춤 'IP 주소 남음 (chain.log)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (chain.log)"'; }
f66d() { mk_case f66d wt; put_job; printf 'peer 2001:db8:\033[31m:88\033[0m\n' >> "$(jdir)/run.log"; local n; n=$(wc -l < "$(jdir)/run.log" | tr -d ' '); run_fet4 "$FET"
  chk "f66d 음성 (ANSI 색으로 갈린 IPv6 — Codex styled · GV: 정한 글자 밖) — ⑤ 마지막 문에서 멈춤 'run.log:$n — 정한 글자 밖 U+001B'" gate_stop "  run.log:$n — 정한 글자 밖 U+001B"; }
f66e() { mk_case f66e wt; put_job; echo "peer 2001:db8:**:88**" >> "$(jdir)/run.log"; local n; n=$(wc -l < "$(jdir)/run.log" | tr -d ' '); run_fet "$FET"
  chk "f66e 계약 4 — 안 잡음 (마크다운 굵게로 갈린 IPv6 — Codex inline) — 도구는 지나감 · push 블록 ② 기록 보기에 그 줄이 그대로 (run.log:$n) · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -aqxF "run.log:$n  peer 2001:db8:**:88**" "$CUR/psh1.txt"'; }
f66f() { mk_case f66f wt; put_job; echo "host 192.0.<b>2.8</b>" >> "$(jdir)/gates.txt"; local n; n=$(wc -l < "$(jdir)/gates.txt" | tr -d ' '); run_fet "$FET"
  chk "f66f 계약 4 — 안 잡음 (HTML 태그로 갈린 IPv4 — Codex A ipv4html 꼴) — 도구는 지나감 · 기록 보기에 그 줄이 그대로 (gates.txt:$n) · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && grep -aqxF "gates.txt:$n  host 192.0.<b>2.8</b>" "$CUR/psh1.txt"'; }
f66h() { mk_case f66h wt; put_job; echo "addr 192.000.002.077" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f66h 음성 (0 을 채운 IPv4 192.000.002.077) — ③ 멈춤" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
# 회수 — GN P2-1: push.followTags=true + 받은 판의 주석 태그 (로컬에만) → 지정 가지 하나만 바뀐다 (태그 안 감)
f67() { mk_case f67 wt; put_job; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1
  "$GITR" -C "$M" config push.followTags true && G -C "$M" tag -a -m "local only" t-local-ann "$BASE"
  R0=$("$GITR" --git-dir="$CUR/origin.git" for-each-ref --format='%(refname) %(objectname)' | grep -v "^refs/heads/$BR ")
  run_fet "$FET"; R1=$("$GITR" --git-dir="$CUR/origin.git" for-each-ref --format='%(refname) %(objectname)' | grep -v "^refs/heads/$BR ")
  chk "f67 양성 (push.followTags=true · 받은 판에 로컬 주석 태그 — Codex P2-1) — push · 새 커밋 1 · 원격 태그 0 · 가지 밖 ref 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed &&
    [ -z "$("$GITR" --git-dir="$CUR/origin.git" tag -l)" ] && [ "$R0" = "$R1" ]'; }
# 회수 — GN P2-5: done.txt 종료 상태 한 줄 · node.txt 전체 줄 · 줄마다 꼭 하나 (전송 전 멈춤)
f68() { mk_case f68 wt; put_job; echo "RC=4 WALL_S=1 START=x END=y PREFLIGHT_RC=0 DRIVER_RC=4" >> "$(jdir)/done.txt"; run_block "$FET"
  chk "f68 음성 (done.txt 에 RC=0 · RC=4 두 줄 — Codex disambiguated) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f68b() { mk_case f68b wt; put_job; sed -i 's/DRIVER_RC=0$/DRIVER_RC=0x/' "$(jdir)/done.txt"; run_block "$FET"
  chk "f68b 음성 (done.txt 끝에 한 글자 더 DRIVER_RC=0x) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f68c() { mk_case f68c wt; put_job; sed -i "s/ · 드라이버 sha256 $DRV_SHA\$/ · 드라이버 sha256 ${DRV_SHA}0/" "$(jdir)/node.txt"; run_block "$FET"
  chk "f68c 음성 (node.txt 드라이버 sha256 뒤 한 자리 더 — Codex node_extra) — ① 멈춤 (전송 전)" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버"'; }
f68d() { mk_case f68d wt; put_job; echo "commit 없음 · 드라이버 sha256 0" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f68d 음성 (node.txt 에 commit 줄 둘 — 맞는 줄 + 꼴 다른 줄) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버"'; }
f68e() { mk_case f68e wt; put_job; echo "실행기 sha256 $(printf '%064d' 0)" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f68e 음성 (node.txt 에 실행기 줄 둘 — 맞는 줄 + 다른 값) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버"'; }
f68f() { mk_case f68f wt; put_job; echo "코드 사본 sha256 목록 $(printf '%064d' 0) (블록 핀 · 시작 직전 다시 대조)" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f68f 음성 (node.txt 에 코드 사본 목록 줄 둘) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버"'; }
f68g() { mk_case f68g wt; put_job; echo "MODE=sweep PLANE=x" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f68g 음성 (node.txt 에 MODE 줄 둘 — v1-run + sweep) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버"'; }
# 회수 — node.txt 의 판 (commit) 이 origin 의 조상이 아님 (옆 가지 커밋) → ② 멈춤 (판정 블록이 거부할 회수물을 전송 전에)
f69() { mk_case f69 wt; put_job; mk_side_commit || { chk "f69 준비" false; return; }
  sed -i "s/^commit [0-9a-f]\{40\} · /commit $OTHER · /" "$(jdir)/node.txt"; run_block "$FET"
  chk "f69 음성 (node.txt 의 판이 origin 에 없는 옆 커밋) — ② 멈춤 'node.txt 의 판 (commit) 이 origin … 의 조상이 아니다'" eval 'fet_stop "②" && has "⛔ node.txt 의 판 (commit) 이 origin $BR 의 조상이 아니다"'; }
# 회수 — GN P3: 커밋 · rebase 뒤 트리 모드 100644 (훅이 로그를 실행 파일로 바꿈)
f70() { mk_case f70 wt; put_job; local hk=$CUR/home/Yonghoon-DEM-DFT/.git/hooks/pre-commit
  printf '#!/bin/sh\ngit update-index --chmod=+x -- %s/run.log\n' "$DSTR" > "$hk"; chmod +x "$hk"; run_block "$FET"
  chk "f70 음성 (pre-commit 훅이 run.log 모드만 100755 로 — Codex mode_flip) — ④ 멈춤 '파일 모드' · push 안 함" eval 'fet_stop "④" && has "⛔ 커밋의 파일 모드가 다 100644"'; }
f70b() { mk_case f70b wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 T0 T1 R1 DG1
  R0=$("$GITR" -C "$M" rev-parse "refs/gbthv1/collect/$JID") && T0=$("$GITR" -C "$M" rev-parse "$R0^{tree}") &&
    T1=$(export GIT_INDEX_FILE=$CUR/idx70; "$GITR" -C "$M" read-tree "$R0" && "$GITR" -C "$M" update-index --cacheinfo "100755,$("$GITR" -C "$M" rev-parse "$R0:$DSTR/run.log"),$DSTR/run.log" && "$GITR" -C "$M" write-tree) && [ "$T1" != "$T0" ] &&
    R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$T1" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" &&
    DG1=$("$GITR" -C "$M" ls-tree -r --full-tree "$R1" -- "$DSTR" | sha256sum | cut -c1-64) || { chk "f70b 준비 오류" false; return; }
  run_psh "" DG="$DG1"
  chk "f70b 음성 (로컬 회수 커밋을 run.log 모드만 100755 인 커밋으로 바꾸고 DG 도 그 꼴로 — 이름 · 메시지 · 바이트 그대로) — push 블록 ① 멈춤 '파일 모드' · push 안 함" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋의 파일 모드가 다 100644"'; }
# 회수 — GN P2-2 세션 ref (② · ⑤ 받기)
f71() { mk_case f71 wt; put_job; mk_git_fault fetch_fail 1; run_block "$FET"
  chk "f71 음성 (② 받기가 세션 ref 를 쓴 뒤 종료 1 — Codex fetch_stops_after_ref) — ② 멈춤 · 세션 ref 안 남음 · 경고 없음" eval 'fet_stop "②" && has "⛔ origin $BR 를 못 받았다"'; }
f71b() { mk_case f71b wt; put_job; mk_git_fault fetch_fail 2; run_fet "$FET"
  chk "f71b 음성 (push 블록의 받기가 세션 ref 를 쓴 뒤 종료 1 — §4 받기가 첫째) — push 블록 ③ 멈춤 · 세션 ref 안 남음 · push 안 함" eval 'psh_stop "③" && has "⛔ origin $BR 를 못 받았다"'; }
f71c() { mk_case f71c wt; put_job; push_origin adv o_adv; BASE=$(origin_sha); mk_git_fault upd_swap; run_fet "$FET"; local L
  L=$(sess_left)
  chk "f71c 음성 (끝에 지우기 직전 남이 세션 ref 를 바꿈) — push 는 됨 · 그 ref 는 안 지움 · '⚠ … 못 지웠다' 알림" eval '[ "$LAST_RC" = 0 ] && has "⚠ 이 세션 전용 ref refs/gbthv1/fetch-col-" && has "를 못 지웠다 (지금 " &&
    [ "$(grep -c . <<< "$L")" = 1 ] && [ "${L%% *}" = "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "$BASE^")" ] && [ "$("$GITR" --git-dir="$CUR/origin.git" rev-list --count "$BASE..$BR")" = 1 ]'
  for L in $(sess_left | awk '{print $2}'); do "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "$L" 2>/dev/null; done; }
f71d() { mk_case f71d wt; put_job; mk_git_fault fer_empty 1; run_fet "$FET"; local L
  L=$(sess_left)
  chk "f71d 음성 (§4 ② 받은 값을 못 읽음 — for-each-ref 빈 값) — 값 모르는 ref 는 안 지움 · '받은 값 모름' 알림" eval '[ "$LAST_RC" = 0 ] && has "받은 값 모름" && [ "$(grep -c . <<< "$L")" = 1 ]'
  for L in $(sess_left | awk '{print $2}'); do "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "$L" 2>/dev/null; done; }
f71e() { mk_case f71e wt; put_job; mk_git_fault fer_fail; run_fet "$FET"; local L
  L=$(sess_left)
  chk "f71e 음성 (세션 ref 읽기 실패) — '⚠ … 못 읽었다' 알림" eval '[ "$LAST_RC" = 0 ] && has "⚠ 이 세션 전용 ref refs/gbthv1/fetch-col-" && has "를 못 읽었다 — 남았는지 모른다"'
  for L in $(sess_left | awk '{print $2}'); do "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "$L" 2>/dev/null; done; }
f71f() { mk_case f71f wt; put_job; "$GITR" --git-dir="$CUR/origin.git" branch -q -m "$BR" other-br; BASE=$(origin_sha); run_block "$FET"
  chk "f71f 음성 (origin 에 판 없음 — 받기가 ref 없이 실패) — ② 멈춤 · 세션 ref 없음 · 정리 경고 없음" eval 'fet_stop "②" && has "⛔ origin $BR 를 못 받았다"'; }
f72() { chk "f72 구조 (GN P2-2) — 회수 · push 블록 세션 ref 이름 = 괄호 첫 줄 mktemp 폴더 이름 · 끝날 때 덫 (srx) · 옛 VR 없음" eval 'grep -qF "{ ( $HD""TD=\$(mktemp -d) && readonly TD && FR=refs/gbthv1/fetch-col-\${TD##*/} && srx() {" <<< "$FET" &&
    grep -qF "trap '"'"'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- \"\$TD\"'"'"' EXIT" <<< "$FET" && ! grep -qE "refs/gbthv1/[^ \";]*(\\\$\\\$|date )|VR=" <<< "$FET$PSH" &&
    grep -qF "( $HD""TP=\$(mktemp -d) && readonly TP && FR=refs/gbthv1/fetch-psh-\${TP##*/} && srx() {" <<< "$PSH" && grep -qF "trap '"'"'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- \"\$TP\"'"'"' EXIT" <<< "$PSH"'; }

# 판정 — GN P2-6 실행 당시 핀 (node.txt 의 판 · 그 판의 PIN_CODE · 그 판의 원장 blob) · P2-2 세션 ref
j25() { mk_case j25; local k=$(printf 'a%.0s' $(seq 64))
  mk_cloud both 'k = "'"$k"'"; c = d["calc"]; c["checkpoint_sha256"] = k; c["checkpoint"]["sha256"] = k; c["loaded_checkpoint_sha256"] = k'
  set_ledger "$CUR/cloud" sha256 "\"$k\""; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j25 음성 (커밋 안 된 원장 + 그에 맞춘 봉인 — Codex ledger_drift) — ① 멈춤 (원장은 실행 판의 blob · 작업 파일은 그 값과 같아야) · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 작업 파일 원장 기준_체크포인트가 실행 판" && [ "$(jcalls)" = 0 ]'; }
j26() { mk_case j26; local k=$(printf 'b%.0s' $(seq 64))
  mk_cloud both 'k = "'"$k"'"; c = d["calc"]; c["checkpoint_sha256"] = k; c["checkpoint"]["sha256"] = k; c["loaded_checkpoint_sha256"] = k'
  set_ledger "$CUR/cloud" sha256 "\"$k\"" && G -C "$CUR/cloud" commit -qam "ledger moved after the run"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j26 음성 (실행 뒤 커밋된 원장이 다른 체크포인트 + 그에 맞춘 봉인) — ① 멈춤 (실행 판의 원장 blob 기준) · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 작업 파일 원장 기준_체크포인트가 실행 판" && [ "$(jcalls)" = 0 ]'; }
j27() { mk_case j27; local x=$(printf '9%.0s' $(seq 64))
  mk_cloud both 'd["driver_sha256"] = "'"$x"'"' push node_drv="$x"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j27 음성 (봉인 드라이버 · node.txt 드라이버를 같이 바꾼 회수본 — Codex other_driver) — ① 멈춤 (실행 판 PIN_CODE 대조) · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256 ≠ 실행 판" && [ "$(jcalls)" = 0 ]'; }
j27b() { mk_case j27b; mk_cloud both "" push node_drv="$(printf '9%.0s' $(seq 64))"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j27b 음성 (node.txt 드라이버만 다름 · 봉인은 핀) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기 · 코드 사본 sha256 ≠ 실행 판" && [ "$(jcalls)" = 0 ]'; }
j28() { mk_case j28; mk_cloud both "" push node_side=1 || { chk "j28 시험 준비 오류 (옆 가지 커밋 · mk_cloud — 제품 검사가 아니다 · GP P3)" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j28 음성 (node.txt 의 판이 옆 가지 커밋 — 같은 코드 · 핀 · 회수 커밋의 조상 아님) — ① 멈춤 'node.txt 의 판 … 조상이 아니다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ node.txt 의 판 (commit 줄 꼭 하나) 이 회수 커밋의 조상이 아니다" && [ "$(jcalls)" = 0 ]'; }
j29() { mk_case j29; mk_cloud both "" push node_add="commit 없음 · 드라이버 sha256 0"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j29 음성 (node.txt commit 줄 둘 — 맞는 줄 + 꼴 다른 줄) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 판 (commit 줄 꼭 하나)" && [ "$(jcalls)" = 0 ]'; }
j30() { mk_case j30; push_origin drift o_drv_drift; mk_cloud both "" push node_tip=1; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j30 음성 (실행 판의 드라이버가 그 판 PIN_CODE 와 다름 — 핀을 안 고친 판 · node.txt · 봉인은 그 PIN_CODE 대로) — ① 멈춤 'PIN_CODE … 그 판의 코드와 다르다' · v1-judge 안 부름" eval 'jud_stop "①" && has "의 PIN_CODE 여섯 줄을 못 읽었거나 그 판의 코드와 다르다" && [ "$(jcalls)" = 0 ]'; }
j31() { mk_case j31; mk_cloud both "" push node_sed="s/^실행기 sha256 [0-9a-f]*/실행기 sha256 $(printf '%064d' 0)/"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j31 음성 (node.txt 실행기 sha256 ≠ 실행 판 핀) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기" && [ "$(jcalls)" = 0 ]'; }
j31b() { mk_case j31b; mk_cloud both "" push node_add="실행기 sha256 $(printf '%064d' 0)"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j31b 음성 (node.txt 실행기 줄 둘 — 맞는 줄 + 다른 값) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기" && [ "$(jcalls)" = 0 ]'; }
j31c() { mk_case j31c; mk_cloud both "" push node_sed="s/^코드 사본 sha256 목록 [0-9a-f]*/코드 사본 sha256 목록 $(printf '%064d' 0)/"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j31c 음성 (node.txt 코드 사본 목록 ≠ 실행 판 PIN_CODE 의 sha256) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기" && [ "$(jcalls)" = 0 ]'; }
j31d() { mk_case j31d; mk_cloud both "" push node_add="코드 사본 sha256 목록 $(printf '%064d' 0) (블록 핀 · 시작 직전 다시 대조)"; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j31d 음성 (node.txt 코드 사본 목록 줄 둘) — ① 멈춤" eval 'jud_stop "①" && has "⛔ node.txt 의 드라이버 · 실행기" && [ "$(jcalls)" = 0 ]'; }
j32() { mk_case j32; mk_cloud both; mk_judge_stub; mk_git_fault fetch_fail 1; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j32 음성 (받기가 세션 ref 를 쓴 뒤 종료 1) — ① 멈춤 · 세션 ref 안 남음 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ origin $BR 를 못 받았다" && [ "$(jcalls)" = 0 ]'; }
j32b() { mk_case j32b; mk_cloud both; mk_judge_stub; mk_git_fault upd_swap; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0; local L
  L=$(sess_left "$CUR/cloud")
  chk "j32b 음성 (끝에 지우기 직전 남이 세션 ref 를 바꿈) — 판정은 끝 · 그 ref 는 안 지움 · '⚠ … 못 지웠다'" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && has "⚠ 이 세션 전용 ref refs/gbthv1/fetch-jud-" && has "를 못 지웠다 (지금 " &&
    [ "$(grep -c . <<< "$L")" = 1 ]'
  "$GITR" -C "$CUR/cloud" update-ref -d "${L#* }" 2>/dev/null; }
j32c() { mk_case j32c; mk_cloud both; mk_judge_stub; "$GITR" --git-dir="$CUR/origin.git" branch -q -m "$BR" other-br; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j32c 음성 (origin 에 판 없음 — 받기가 ref 없이 실패) — ① 멈춤 · 세션 ref 없음 · 정리 경고 없음 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ origin $BR 를 못 받았다" && [ "$(jcalls)" = 0 ]'; }
j33() { chk "j33 구조 (GN P2-2 · P2-6) — 판정 블록 세션 ref 이름 = mktemp 폴더 · 덫 (srx) · v1-judge 에 실행 당시 핀 둘 (--driver_sha256 · --ckpt_sha256)" eval 'grep -qF "( $HD""JT=\$(mktemp -d) && readonly JT && FR=refs/gbthv1/fetch-jud-\${JT##*/} && srx() {" <<< "$JUD" &&
    grep -qF "trap '"'"'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- \"\$JT\"'"'"' EXIT" <<< "$JUD" && ! grep -qE "refs/gbthv1/[^ \";]*(\\\$\\\$|date )" <<< "$JUD" &&
    grep -qF -- "--driver_sha256 \"\$DRS\" --ckpt_sha256 \"\$CK\"" <<< "$JUD"'; }

# ───────────────────────────── GQ-B (Codex GP · 사용자 결정 12-17 'GQ 만들고 재확인') — 회수 · 판정 (θ 쪽)
# 회수 — GP P1-2 누출 (커밋 전 ③ 멈춤 · 원격 그대로 · 종류 줄까지 본다): 점 포트 · 앞 마디 (f76h · dot_prefix · f76i · dottedport · f76j · dotted_before) · JSON 이스케이프 점 (f76k) ·
#   ⑤ 마지막 문 (GV): 폭 없는 공백 (f76g) · 못 읽는 JSON (f76l) · 제어 글자 (f76m) · 깨진 바이트 (f76o) · 보통 기록 줄은 지나감 (f77 양성)
fet_kind() { fet_stop "$1" && has "⛔ $2 남음 ($3)"; }   # fet_kind <단계> <종류> <파일> — 전송 전 멈춤 · 원격 그대로 · 그 종류 줄
f76g() { mk_case f76g wt; put_job; printf 'peer 192.0.\xe2\x80\x8b2.8\n' >> "$(jdir)/chain.log"; local n; n=$(wc -l < "$(jdir)/chain.log" | tr -d ' '); run_fet4 "$FET"
  chk "f76g 음성 (폭 없는 공백으로 가른 IPv4 — Codex zero_width · GV: 정한 글자 밖) — ⑤ 멈춤 'chain.log:$n — 정한 글자 밖 U+200B'" gate_stop "  chain.log:$n — 정한 글자 밖 U+200B"; }
f76h() { mk_case f76h wt; put_job; echo "peer=192.0.2.19.22" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f76h 음성 (조회 밖 IPv4 + 점 포트 · 주소 문맥 — Codex dot_prefix) — ③ 멈춤 'IP 주소 남음 (run.log)'" fet_kind "③" "IP 주소" run.log; }
f76i() { mk_case f76i wt; put_job; echo "connect 192.0.2.8.22 refused" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f76i 음성 (조회 밖 IPv4 + 점 포트 · 라벨 없음 (tcpdump 꼴) — Codex dottedport) — ③ 멈춤 'IP 주소 남음 (run.log)'" fet_kind "③" "IP 주소" run.log; }
f76j() { mk_case f76j wt; put_job; echo "ver 1.192.0.2.8" >> "$(jdir)/node.txt"; run_block "$FET"
  chk "f76j 음성 (앞에 마디가 붙은 조회 밖 IPv4 — Codex dotted_before) — ③ 멈춤 'IP 주소 남음 (node.txt)'" fet_kind "③" "IP 주소" node.txt; }
f76k() { mk_case f76k wt; put_job; printf '%s\n' '{"m": "192\u002e0\u002e2\u002e8"}' > "$(jdir)/out/progress.json"; run_block "$FET"
  chk "f76k 음성 (progress.json 문자열의 JSON 이스케이프 점 — 원문에는 IPv4 꼴이 없다 · 풀어야 보인다) — ③ 멈춤 'IP 주소 남음 (progress.json)'" fet_kind "③" "IP 주소" progress.json; }
f76l() { mk_case f76l wt; put_job; printf '{"step": 3\n' > "$(jdir)/out/progress.json"; run_fet4 "$FET"
  chk "f76l 음성 (progress.json 이 JSON 으로 안 읽힘 — 풀어 볼 수 없다) — ⑤ 멈춤 'progress.json — JSON 으로 안 읽힌다'" gate_stop "  progress.json — JSON 으로 안 읽힌다"; }
f76m() { mk_case f76m wt; put_job; printf 'step 3\001 ok\n' >> "$(jdir)/run.log"; local n; n=$(wc -l < "$(jdir)/run.log" | tr -d ' '); run_fet4 "$FET"
  chk "f76m 음성 (제어 글자 0x01 · 주소 없음) — ⑤ 멈춤 'run.log:$n — 정한 글자 밖 U+0001'" gate_stop "  run.log:$n — 정한 글자 밖 U+0001"; }
f76o() { mk_case f76o wt; put_job; printf 'bytes \xff\xfe end\n' >> "$(jdir)/preflight.log"; local n; n=$(wc -l < "$(jdir)/preflight.log" | tr -d ' '); run_fet4 "$FET"
  chk "f76o 음성 (UTF-8 로 안 읽히는 바이트) — ⑤ 멈춤 'preflight.log:$n — UTF-8 글이 아니다'" gate_stop "  preflight.log:$n — UTF-8 글이 아니다"; }
f77() { mk_case f77 wt; put_job; { printf '✓ 단일점 15/15\nstep 1/15\rstep 2/15\rstep 15/15\n  0%%|▏▎▍▌▋▊▉█| 3/15 [00:01<00:04]\n\t들여 쓴 줄\n'
    printf '%s\n' 'std::vector c10::Error 12:45:30 3.11.15 · torch 2.8.0+cu128 · in <module> · x**2 · <b>ok</b> · a < b · 0.2<G/B<1.0' 'see [ready](https://example.invalid/v(1)) · self.layers[i](x, mask=m) · a[0]*(b + c) · <div>111</div><div>2.8.0</div>' '  File "~/x/__init__.py", in _call_impl · self._fn · __main__ · snake_case_10_20 · x_1.2.3'; } > "$CUR/add77"; cat "$CUR/add77" >> "$(jdir)/run.log"; run_fet "$FET"
  chk "f77 양성 (보통 기록 줄 — CR 진행 줄 · 진행 막대 · 탭 · 한글 · C++ 이름 · 시각 · 판 번호 · 꺾쇠 · 별표 · 링크 꼴 · 밑줄) — push · 그 줄들 바이트 그대로 · 보기에서 CR · 탭은 \\r · \\t" eval '[ "$LAST_RC" = 0 ] && verify_pushed &&
    tail -c "$(wc -c < "$CUR/add77")" "$CUR/verify/$DSTR/run.log" | cmp -s - "$CUR/add77" && grep -aqE "^run\\.log:[0-9]+  step 1/15\\\\rstep 2/15\\\\rstep 15/15$" "$CUR/psh1.txt" && grep -aqE "^run\\.log:[0-9]+  \\\\t들여 쓴 줄$" "$CUR/psh1.txt"'; }
# 회수 — GP P2-1: done.txt 는 파일 전체가 꼭 그 한 줄 (끝 줄바꿈 · 줄 하나) · MODE 줄은 끝까지 (전송 전 ① 멈춤)
f78() { mk_case f78 wt; put_job; printf 'RC=4' >> "$(jdir)/done.txt"; run_block "$FET"
  chk "f78 음성 (맞는 done.txt 줄 뒤 끝 줄바꿈 없는 RC=4 — wc -l 은 1 · Codex unterminated_rc) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f78b() { mk_case f78b wt; put_job; local d; d=$(jdir)/done.txt; { printf 'RC=4\n'; tr -d '\n' < "$d"; } > "$d.n" && mv "$d.n" "$d"; run_block "$FET"
  chk "f78b 음성 (RC=4 줄 뒤에 끝 줄바꿈 없는 맞는 줄 — Codex unterminated_first) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f78c() { mk_case f78c wt; put_job; local d; d=$(jdir)/done.txt; tr -d '\n' < "$d" > "$d.n" && mv "$d.n" "$d"; run_block "$FET"
  chk "f78c 음성 (맞는 줄 하나 · 끝 줄바꿈 없음 — 줄이 다 끝나지 않았다 · 회귀) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f78d() { mk_case f78d wt; put_job; printf 'RC=0 WALL_S=27 START=2026-12-16T09:30:00+0900\nRC=4 END=2026-12-16T09:30:27+0900 PREFLIGHT_RC=0 DRIVER_RC=0\n' > "$(jdir)/done.txt"; run_block "$FET"
  chk "f78d 음성 (RC=4 줄을 START 칸 안 줄바꿈 뒤에 숨김 — 칸이 줄바꿈을 받으면 두 줄이 한 꼴로 맞는다) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f79() { mk_case f79 wt; put_job; sed -i 's/^MODE=v1-run /MODE=v1-run MODE=other /' "$(jdir)/node.txt"; run_block "$FET"
  chk "f79 음성 (한 줄에 MODE 둘 MODE=v1-run MODE=other — Codex double_mode) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256 (또는 MODE)"'; }
f79b() { mk_case f79b wt; put_job; sed -i 's/^\(MODE=v1-run .*\)$/\1 PLANE=x/' "$(jdir)/node.txt"; run_block "$FET"
  chk "f79b 음성 (MODE 줄 끝에 칸이 더 붙음 — 줄 머리만 보던 옛 꼴) — ① 멈춤" eval 'fet_stop "①" && has "⛔ node.txt 의 판 · 드라이버 · 실행기 · 코드 사본 sha256 (또는 MODE)"'; }
# 판정 — GP P2-4: 실행 판 PIN_CODE 는 정해진 코드 여섯 (경로 · 차례 · 중복 없음) · 판정은 실행 판에서 꺼낸 사본 (코드 · 1 단계 정본 · DFT 결과 기록 · 점 CSV · 원장) 으로
o_pcl() {  # o_pcl <클론> — 문서 PIN_CODE 를 PCL_MODE 꼴로 (short = 앞 두 줄 · dup = 셋째 줄 한 번 더 · swap = 셋째 · 넷째 차례 바꿈 · tail = 셋째 줄 끝에 칸 하나 더) · 새 글 (줄마다 줄 끝) 의 sha256 → mock/pcl_sha
  "$PY3" -I - "$1/kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md" "$PCL_MODE" "$CUR/mock/pcl_sha" <<'PY'
import hashlib, re, sys
p, mode, out = sys.argv[1:4]
s = open(p, encoding="utf-8").read()
m = re.search(r"^PIN_CODE='([^']*)'$", s, re.M)
L = m.group(1).split("\n")
N = {"short": L[:2], "dup": L[:3] + [L[2]] + L[3:], "swap": L[:2] + [L[3], L[2]] + L[4:], "tail": L[:2] + [L[2] + " x"] + L[3:]}[mode]
open(p, "w", encoding="utf-8").write(s[:m.start(1)] + "\n".join(N) + s[m.end(1):])
open(out, "w").write(hashlib.sha256(("\n".join(N) + "\n").encode()).hexdigest())
PY
}
judge_from_sc() {  # 가짜 v1-judge 가 받은 드라이버 = 실행 판 (node.txt 의 commit) 에서 꺼낸 사본 — 클론 밖 임시 폴더 · 드라이버 sha256 = 핀 · 사본 파일 28 = 그 판 blob (코드 여섯 · 1 단계 정본 19 · DFT 결과 기록 · 점 CSV · 원장) · 블록이 끝나면 사본 폴더가 없다
  local C=$CUR/cloud sc p want
  sc=$(sed -n 's/^commit \([0-9a-f]\{40\}\) · .*/\1/p' "$C/${1:-$DSTR}/node.txt"); p=$(cat "$CUR/mock/judge_path" 2>/dev/null)
  want=$( { printf '%s\n' $CODE_FILES "$LEDGER" "$RES.json" "${RES}_points.csv"; "$GITR" -C "$C" ls-tree --name-only "$sc" -- "$RAW/" | grep -E '/([0-9][0-9]_[^/]*\.in|manifest\.json|SHA256SUMS)$'; } |
    LC_ALL=C sort | while read -r f; do printf '%s  %s\n' "$("$GITR" -C "$C" cat-file blob "$sc:$f" | sha256sum | cut -c1-64)" "$f"; done)
  [ -n "$sc" ] && case $p in "$C"/*|"") false;; /*) true;; *) false;; esac && [ "$(cat "$CUR/mock/judge_drv" 2>/dev/null)" = "$DRV_SHA" ] &&
    [ "$(grep -c . <<< "$want")" = 28 ] && [ "$(cat "$CUR/mock/judge_tree" 2>/dev/null)" = "$want" ] && [ ! -e "${p%/tools/wad/gb_theta_uma.py}" ]
}
j34() { mk_case j34; PCL_MODE=short; push_origin pcl o_pcl && mk_cloud both "" push "node_pcl=$(cat "$CUR/mock/pcl_sha")" || { chk "j34 시험 준비 오류" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j34 음성 (실행 판 PIN_CODE 가 두 줄 · node.txt · 봉인은 그에 맞춤 — Codex short_pins) — ① 멈춤 '정해진 코드 여섯' · v1-judge 안 부름" eval 'jud_stop "①" && has "의 PIN_CODE 가 정해진 코드 여섯" && [ "$(jcalls)" = 0 ]'; }
j34b() { mk_case j34b; PCL_MODE=dup; push_origin pcl o_pcl && mk_cloud both "" push "node_pcl=$(cat "$CUR/mock/pcl_sha")" || { chk "j34b 시험 준비 오류" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j34b 음성 (실행 판 PIN_CODE 일곱 줄 — 같은 줄 둘) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "의 PIN_CODE 가 정해진 코드 여섯" && [ "$(jcalls)" = 0 ]'; }
j34c() { mk_case j34c; PCL_MODE=swap; push_origin pcl o_pcl && mk_cloud both "" push "node_pcl=$(cat "$CUR/mock/pcl_sha")" || { chk "j34c 시험 준비 오류" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j34c 음성 (실행 판 PIN_CODE 여섯 줄 · 차례 바뀜) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "의 PIN_CODE 가 정해진 코드 여섯" && [ "$(jcalls)" = 0 ]'; }
j34d() { mk_case j34d; PCL_MODE=tail; push_origin pcl o_pcl && mk_cloud both "" push "node_pcl=$(cat "$CUR/mock/pcl_sha")" || { chk "j34d 시험 준비 오류" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j34d 음성 (실행 판 PIN_CODE 한 줄 끝에 칸이 더 — 경로 목록은 여섯 그대로) — ① 멈춤 '정해진 코드 여섯 … 줄 꼴' · v1-judge 안 부름" eval 'jud_stop "①" && has "의 PIN_CODE 가 정해진 코드 여섯" && [ "$(jcalls)" = 0 ]'; }
j35() { mk_case j35; mk_cloud both; mk_judge_stub; local C=$CUR/cloud
  echo '# 작업 트리에서만 바뀐 드라이버 (커밋 안 함 · Codex local_driver_drift)' >> "$C/tools/wad/gb_theta_uma.py"; printf ' \n' >> "$C/$RES.json"; printf '0,0\n' >> "$C/${RES}_points.csv"
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j35 양성 (작업 트리의 드라이버 · DFT 결과 기록 · 점 CSV 만 바뀜 · 커밋 안 함 — Codex local_driver_drift) — 판정은 실행 판에서 꺼낸 사본으로 (드라이버 sha256 = 핀 · 자료 = 그 판 blob) · 판정 끝" eval '
    [ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && judge_from_sc'; }

j36() { mk_case j36; mk_cloud both; mk_judge_stub; set_ledger "$CUR/cloud" 메모_시험 '"작업 트리에서만 더한 메모 (Codex ledger_other_field)"'
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j36 양성 (작업 트리 원장의 기준_체크포인트 안 다른 칸만 바뀜 · 커밋 안 함 — Codex ledger_other_field) — 원장 대조는 기준 체크포인트 지문 (sha256) 까지 · 판정 끝 · 판정 사본의 원장 = 실행 판 blob" eval '
    [ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && judge_from_sc'; }

# ───────────────────────────── GR-B (Codex GQ · 사용자 12-18 '셋 다 권고대로') — 무효 런 (카드 ⏩ 개정 5) · 회수 (done.txt 시각 꼴) · 판정
# 무효 런 — 블록의 VOID 줄 (핀 생성기가 카드에서 쓴다) 을 시험 값으로 바꿔 본다 (진짜 무효 봉인 a574dc3a… 의 바이트는 만들 수 없다) · 블록 그대로인 사례 (k49e · f80e · j37c) 는 진짜 목록이 걸렸는지 본다
VID=20000101_000002; VNAME=gbthv1_$VID; VSHA=""
VFM="의 봉인이 기록한 무효 봉인이 아니다 (폴더 · 봉인 없음"   # GS-B: 무효 런 먼저 (§2 · §4 ① 첫 고리) 의 멈춤 글 — 둘째 고리 (봉인된 폴더 세기) 의 옛 글 '(일반 파일 · sha256)' 과 가른다
mk_void() {  # mk_void [표지] — 가짜 HOME 에 무효 런 꼴 폴더 ($VNAME · 봉인 · 옆 .sha256 · done.txt RC=0 · 실행기 꼴 시각) · VSHA = 그 봉인 sha256
  local d=$CUR/home/work/runs/$VNAME
  mkdir -p "$d/out" && printf '{"void": "test seal %s"}\n' "${1:-0}" > "$d/out/v1_uma_energies.json" &&
    VSHA=$(sha256sum < "$d/out/v1_uma_energies.json" | cut -c1-64) && printf '%s  v1_uma_energies.json\n' "$VSHA" > "$d/out/v1_uma_energies.json.sha256" &&
    echo "RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$d/done.txt"
}
void_seal_now() { sha256sum < "$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json" | cut -c1-64; }
o_void_runner() { sed -i "s/^VOID_RUNS='[^']*'/VOID_RUNS='$VNAME $VSHA'/" "$1/$RUNNER"; }
sub_void() {  # origin 에 실행기 VOID_RUNS = 시험 무효 런인 판을 올리고 제출 블록의 실행기 핀 · VOID 줄을 그 판 · 시험 무효 런으로 → SUBV (④ 실행기 검사 · ⑤ 실행도 그 목록으로)
  push_origin void o_void_runner || return 1
  local nh oh; oh=$(sha256sum < "$REPO/$RUNNER" | cut -c1-64); nh=$("$GITR" --git-dir="$CUR/origin.git" show "$BR:$RUNNER" | sha256sum | cut -c1-64)
  SUBV=$(with_void "$SUB" "$VNAME $VSHA"); SUBV=${SUBV/"$oh  $RUNNER"/"$nh  $RUNNER"}
  [ "$nh" != "$oh" ] && grep -qF "$nh  $RUNNER" <<< "$SUBV" && grep -qxF "VOID='$VNAME $VSHA'" <<< "$SUBV"
}
real_void_dir() { local d=$CUR/home/work/runs/gbthv1_20261218_091154; mkdir -p "$d/out" && echo '{"not": "the recorded seal"}' > "$d/out/v1_uma_energies.json" && echo "RC=0 " > "$d/done.txt"; }   # 진짜 무효 런 이름 · 기록과 다른 봉인
# 제출 §2 ① — 무효 런은 이름 + 봉인 sha256 (일반 파일) 이 VOID 와 맞을 때만 뺀다 (사용자 12-18 · 다른 봉인이 숨지 못하게)
k49() { mk_case k49; mk_void; sub_void || { chk "k49 시험 준비 오류" false; return; }; run_block "$SUBV"; local id; id=$(rid)
  chk "k49 양성 (무효 런 폴더 — 이름 · 봉인 sha256 = VOID · 사용자 12-18) — ① '무효 런 … 빼고 본다' · ④ 실행기도 뺀다 · ✅ 시작 · RC 0 · 무효 런 봉인 그대로" eval 'started "$id" &&
    has "  무효 런 ~/work/runs/$VNAME — 봉인 = 기록한 무효 봉인 ${VSHA:0:16}… (카드 개정 5" && has "  무효   ~/work/runs/$VNAME — 봉인 = 기록한 무효 봉인 ${VSHA:0:16}…" &&
    wait_session && run_ok "$id" && [ "$(void_seal_now)" = "$VSHA" ]'; }
k49b() { mk_case k49b wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv; mk_void; run_block "$(with_void "$SUB" "$VNAME $(printf '%064d' 7)")"
  chk "k49b 음성 (무효 목록의 이름인데 봉인 sha256 이 기록과 다름 — 다른 봉인이 숨지 못하게) — ① 멈춤 (무효 런 먼저 · GS-B) · wt_gbth 안 옮김" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM" && wt_at "$h0"'; }
k49c() { mk_case k49c; mk_void; local d=$CUR/home/work/runs/gbthv1_20000101_000003; mkdir -p "$d/out"; echo '{}' > "$d/out/v1_uma_energies.json"; echo "RC=0 " > "$d/done.txt"
  run_block "$(with_void "$SUB" "$VNAME $VSHA")"
  chk "k49c 음성 (맞는 무효 런 + 다른 봉인된 폴더) — ① 멈춤 (그 폴더 이름) · 무효 런은 뺐다" eval 'sub_stop "①" && has "  무효 런 ~/work/runs/$VNAME — 봉인 = 기록한 무효 봉인" && has "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000003) — 다시 내지 않는다"'; }
k49d() { mk_case k49d; mk_void; local f=$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json; mv "$f" "$CUR/vseal.json"; ln -s "$CUR/vseal.json" "$f"; run_block "$(with_void "$SUB" "$VNAME $VSHA")"
  chk "k49d 음성 (무효 런 봉인이 링크 — 바이트는 기록과 같음 · 일반 파일이어야) — ① 멈춤 (무효 런 먼저 · GS-B)" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
k49e() { mk_case k49e; real_void_dir; run_block "$SUB0"
  chk "k49e 음성 (블록 그대로 — 진짜 무효 런 이름 gbthv1_20261218_091154 에 기록과 다른 봉인) — ① 멈춤 (무효 런 먼저 · 진짜 VOID 줄이 걸렸다) · tmux 0" eval '[ "$LAST_RC" -ne 0 ] && last_stage "①" &&
    has "⛔ 무효 런 ~/work/runs/gbthv1_20261218_091154 $VFM" && has "(시작 안 함)" && [ "$(ntmux)" = 0 ] && no_sess_refs'; }
k49f() { mk_case k49f; mk_void; run_block "$(with_void "$SUB" "$VNAME $VSHA
$VNAME $VSHA")"
  chk "k49f 음성 (VOID 에 같은 이름 두 줄 — 생성기는 안 쓰는 꼴 · 어느 봉인인지 모른다) — ① 멈춤" eval 'sub_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/$VNAME) — "'; }
# 회수 §4 ① — 무효 런은 빼고 세고 회수하지 않는다 · 이름만 같고 봉인이 다르면 · 회수할 봉인이 무효 봉인이면 · 회수할 런 이름이 무효 목록이면 멈춤
f80() { mk_case f80 wt; put_job; mk_void; run_fet "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f80 양성 (무효 런 폴더 + 새 봉인 런 — 사용자 12-18) — 무효 런은 빼고 세고 회수 안 함 · 새 런만 push · 무효 런 봉인 그대로 · 원격에 무효 런 없음" eval '[ "$LAST_RC" = 0 ] && verify_pushed &&
    has "  무효 런 ~/work/runs/$VNAME (봉인 ${VSHA:0:16}… · 카드 개정 5 · 사용자 12-18) — 회수하지 않는다 · 빼고 센다" && has "런 $JID · ~/work/runs/gbthv1_$JID" && [ "$(void_seal_now)" = "$VSHA" ] &&
    ! "$GITR" --git-dir="$CUR/origin.git" ls-tree -r --name-only "$BR" | grep -q "$VID"'; }
f80b() { mk_case f80b wt; mk_void; run_block "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f80b 음성 (봉인된 폴더가 무효 런 하나뿐) — ① 멈춤 '하나가 아니다' (무효 런은 회수하지 않는다)" eval 'fet_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 하나가 아니다 (무효 런은 빼고 센다"'; }
f80c() { mk_case f80c wt; put_job; mk_void; run_block "$(with_void "$FET" "$VNAME $(printf '%064d' 7)")"
  chk "f80c 음성 (무효 목록의 이름인데 봉인이 기록과 다름 + 새 봉인 런) — ① 멈춤 (무효 런 먼저 · GS-B)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
f80d() { mk_case f80d wt; put_job; local d=$CUR/home/work/runs/gbthv1_20000101_000009; mkdir -p "$d/out" && cp "$(jdir)/out/v1_uma_energies.json" "$d/out/"; run_block "$(with_void "$FET" "gbthv1_20000101_000009 $TSHA")"
  chk "f80d 음성 (회수할 런의 봉인 = 무효 봉인 — 무효 런 폴더 (같은 바이트) 는 보존됨 · GS-B 무효 런 먼저를 넘는 꼴) — ① 멈춤 '무효 런의 봉인이다'" eval 'fet_stop "①" && has "은 무효 런의 봉인이다 (카드 개정 5"'; }
f80e() { mk_case f80e wt; put_job; real_void_dir; run_block "$FET0"
  chk "f80e 음성 (블록 그대로 — 진짜 무효 런 이름에 다른 봉인 + 새 봉인 런) — ① 멈춤 (무효 런 먼저 · 진짜 VOID 줄이 걸렸다)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_20261218_091154 $VFM"'; }
f80f() { mk_case f80f wt; put_job; run_block "$(with_void "$FET" "gbthv1_$JID $TSHA
gbthv1_$JID $TSHA")"
  chk "f80f 음성 (회수할 런 이름이 무효 목록에 두 줄 — 무효 런 먼저는 넘고 (폴더 · 봉인 맞음) 이름이 겹쳐 빼지 못해 후보로 남은 꼴) — ① 멈춤 '무효 목록에 있다'" eval 'fet_stop "①" && has "⛔ 런 $JID 는 무효 목록에 있다"'; }
# 회수 §4 ① — GQ P3 done.txt 시각은 실행기 꼴 (date '+%Y-%m-%dT%H:%M:%S%z') 그대로만
f83() { mk_case f83 wt; put_job; sed -i -E 's/ START=[^ ]+ END=[^ ]+ / START=T END=- /' "$(jdir)/done.txt"; run_block "$FET"
  chk "f83 음성 (done.txt START=T END=- — Codex bad_time) — ① 멈춤 'done.txt …'" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f83b() { mk_case f83b wt; put_job; sed -i -E 's/ START=[^ ]+ END=[^ ]+ / START=20260101T000000 END=20260101T000027 /' "$(jdir)/done.txt"; run_block "$FET"
  chk "f83b 음성 (done.txt 시각이 실행기 꼴이 아님 — 기본 ISO 20260101T000000 · Codex C 픽스처 꼴) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f83c() { mk_case f83c wt; put_job; sed -i -E 's/ START=([0-9]{4})-[0-9]{2}-/ START=\1-13-/' "$(jdir)/done.txt"; run_block "$FET"
  chk "f83c 음성 (done.txt START 의 달이 13 — 자리 수는 맞고 값 범위 밖) — ① 멈춤" eval 'fet_stop "①" && has "⛔ done.txt 가 종료 상태 한 줄"'; }
f83d() { mk_case f83d wt; put_job
  chk "f83d 전제 (템플릿 done.txt = 실제 실행기가 쓴 꼴 — START · END 가 YYYY-mm-ddTHH:MM:SS±hhmm · f01 이 이 꼴로 push)" grep -qE "^RC=0 WALL_S=[0-9]+ START=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}[+-][0-9]{4} END=[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}[+-][0-9]{4} PREFLIGHT_RC=0 DRIVER_RC=0$" "$(jdir)/done.txt"; }
# 판정 §5 ① — 무효 런 ID · 무효 봉인 sha256 은 판정하지 않는다
j37() { mk_case j37; mk_cloud both; mk_judge_stub; run_cloud "$(with_void "$JUD" "gbthv1_$JID $(printf '%064d' 7)")" ID=$JID SHA="$JSHA"
  chk "j37 음성 (판정할 런 ID 가 무효 목록 — 사용자 12-18) — ① 멈춤 '무효 런이다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 무효 런이다 (런 ID 또는 봉인 sha256 이 무효 목록" && [ "$(jcalls)" = 0 ]'; }
j37b() { mk_case j37b; mk_cloud both; mk_judge_stub; run_cloud "$(with_void "$JUD" "gbthv1_20000101_000009 $JSHA")" ID=$JID SHA="$JSHA"
  chk "j37b 음성 (판정할 봉인 sha256 이 무효 봉인 — 런 이름만 다른 꼴) — ① 멈춤 '무효 런이다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 무효 런이다" && [ "$(jcalls)" = 0 ]'; }
j37c() { mk_case j37c; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=20261218_091154 SHA=a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e
  chk "j37c 음성 (블록 그대로 — 진짜 무효 런 ID · 봉인 sha256) — ① 멈춤 '무효 런이다' · v1-judge 안 부름 (진짜 VOID 줄이 걸렸다)" eval 'jud_stop "①" && has "⛔ 무효 런이다" && [ "$(jcalls)" = 0 ]'; }

k49g() { mk_case k49g; local d=$CUR/home/work/runs/gbthv1_20000101_000004; mkdir -p "$d/out"; ln -s "$CUR/nowhere.json" "$d/out/v1_uma_energies.json"; echo "RC=2 " > "$d/done.txt"; run_block "$SUB"
  chk "k49g 음성 (봉인 이름이 깨진 링크인 폴더 — 옛 ls -d 처럼 봉인된 폴더로 센다) — ① 멈춤" eval 'sub_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 이미 있다 (~/work/runs/gbthv1_20000101_000004)"'; }
f80g() { mk_case f80g wt; put_job; mk_void; run_block "$(with_void "$FET" "$VNAME $VSHA
$VNAME $VSHA")"
  chk "f80g 음성 (VOID 에 무효 런 이름 두 줄 — 어느 봉인인지 모른다 · 생성기는 안 쓰는 꼴) — 무효로 안 빼고 세어 ① 멈춤 '하나가 아니다'" eval 'fet_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 하나가 아니다"'; }
f80h() { mk_case f80h wt; put_job; local d=$CUR/home/work/runs/gbthv1_20000101_000004; mkdir -p "$d/out"; ln -s "$CUR/nowhere.json" "$d/out/v1_uma_energies.json"; run_block "$FET"
  chk "f80h 음성 (봉인 이름이 깨진 링크인 다른 폴더 + 새 봉인 런 — 옛 ls -d 처럼 센다) — ① 멈춤 '하나가 아니다'" eval 'fet_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 하나가 아니다"'; }
# ───────────────────────────── GS-B (Codex GR · 사용자 12-18 '둘 다 권고대로') — 무효 런 먼저 · 봉인 없이 성공 기록만 남은 폴더 (P2-2) · IFS (P2-1) · STOPPED.txt 링크 (P3)
SOK="⛔ 봉인 없이 성공 기록이 남은 gbthv1 폴더가 있다"
PRE="IFS=\$'\\n\\t'"   # 붙여 넣는 셸에 남은 IFS (Codex GR P2-1 strictifs) — 블록 앞 한 줄
mk_realvoid() {  # 진짜 무효 런 이름 ($RVN) 폴더 — 봉인은 대역 글 (가짜 sha256sum 이 표준 입력으로 받으면 카드의 무효 봉인 sha256 $RVS) · 옆 .sha256 · progress · done.txt (카드 꼴)
  local d=$CUR/home/work/runs/$RVN
  mkdir -p "$d/out" && printf '{"void": "stand-in for the recorded void seal (test only)"}\n' > "$d/out/v1_uma_energies.json" && cp "$d/out/v1_uma_energies.json" "$CUR/mock/void_standin" &&
    printf '%s  v1_uma_energies.json\n' "$RVS" > "$d/out/v1_uma_energies.json.sha256" && printf 'sealed_sha256=%s\nverdict=봉인 끝\n' "$RVS" > "$d/out/progress.txt" &&
    echo "RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$d/done.txt" &&
    [ "$("$CUR/bin/sha256sum" < "$d/out/v1_uma_energies.json" | cut -c1-64)" = "$RVS" ]
}
okdir() {  # okdir <종류: done | side | prog> — 봉인 없는 폴더 gbthv1_20000101_000005 에 성공 기록 하나만 (done = done.txt RC=0 · side = 옆 .sha256 · prog = progress '봉인 끝' — 뒤 둘은 STOPPED.txt · done.txt RC=2 와 같이)
  local d=$CUR/home/work/runs/gbthv1_20000101_000005; mkdir -p "$d/out"
  case $1 in
    done) echo "RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$d/done.txt";;
    side) echo "STOP: x" > "$d/STOPPED.txt"; echo "RC=2 WALL_S=1" > "$d/done.txt"; printf '%s  v1_uma_energies.json\n' "$(printf '%064d' 5)" > "$d/out/v1_uma_energies.json.sha256";;
    prog) echo "STOP: x" > "$d/STOPPED.txt"; echo "RC=2 WALL_S=1" > "$d/done.txt"; printf 'sealed_sha256=%s\nverdict=봉인 끝\n' "$(printf '%064d' 5)" > "$d/out/progress.txt";;
  esac
}
xdir() { local d=$CUR/home/work/runs/gbthv1_x; mkdir -p "$d/out" && echo '{"x": 1}' > "$d/out/v1_uma_energies.json" && echo "RC=0 " > "$d/done.txt" && sha256sum < "$d/out/v1_uma_energies.json" | cut -c1-64; }   # 이름 꼴이 아닌 폴더 (봉인 · sha256 은 맞춤)
# 제출 §2 ① — 무효 런 먼저 (목록을 먼저 돌아 폴더 · 봉인 (일반 파일 · 전체 sha256) · 이름 꼴) · 봉인 없이 성공 기록만 남은 폴더 · 정상적인 미봉인 실패 이력은 지나감 · IFS
k50() { mk_case k50 wt; put_gs; mk_realvoid || { chk "k50 시험 준비 오류" false; return; }; run_block "$SUB0"; local id; id=$(rid)
  chk "k50 양성 (kgy 지금 꼴 · 블록 그대로 — 진짜 무효 런 (대역 봉인 · 카드 sha256) + 실행기가 시작 검사의 GPU 문턱에서 멈춘 폴더 (진짜 실행기가 쓴 STOPPED.txt · done.txt RC=2 · 봉인 없음 — Codex GR P2-2 '정상적인 미봉인 실패 이력')) — ① 무효 런 보존 확인 · 멈춘 폴더 지나감 · ④ 실행기도 뺌 · ✅ 시작 · RC 0 · 두 폴더 그대로" eval 'started "$id" &&
    has "  무효 런 ~/work/runs/$RVN — 봉인 = 기록한 무효 봉인 ${RVS:0:16}… (카드 개정 5" && has "  무효   ~/work/runs/$RVN — 봉인 = 기록한 무효 봉인 ${RVS:0:16}…" &&
    wait_session && run_ok "$id" && diff -r "$T/tmpl_gs" "$CUR/home/work/runs/gbthv1_$GSID" > /dev/null && cmp -s "$CUR/mock/void_standin" "$CUR/home/work/runs/$RVN/out/v1_uma_energies.json"'; }
k50b() { mk_case k50b wt; local h0; h0=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); push_origin adv o_adv; run_block "$(with_void "$SUB" "gbthv1_20000101_000009 $(printf '%064d' 7)")"
  chk "k50b 음성 (무효 목록의 런 폴더가 없다 — 지워졌거나 옮겨짐 · Codex GR P2-2 absent_void_folder · 옛 꼴은 ✅ 시작) — ① 멈춤 (무효 런 먼저) · wt_gbth 안 옮김" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_20000101_000009 $VFM" && wt_at "$h0"'; }
k50c() { mk_case k50c; mk_void; rm "$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json"; run_block "$(with_void "$SUB" "$VNAME $VSHA")"
  chk "k50c 음성 (무효 런 폴더에 봉인이 없다 — done.txt · 옆 .sha256 만 · Codex missing_void_file) — ① 멈춤 (무효 런 먼저)" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
k50d() { mk_case k50d; okdir done; run_block "$SUB"
  chk "k50d 음성 (봉인 없는 폴더에 done.txt RC=0 만 — 봉인이 사라진 꼴) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
k50e() { mk_case k50e; okdir side; run_block "$SUB"
  chk "k50e 음성 (봉인 없는 폴더에 옆 .sha256 만 · STOPPED.txt · done.txt RC=2 — Codex lost_new_seal_with_sidecar) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
k50f() { mk_case k50f; okdir prog; run_block "$SUB"
  chk "k50f 음성 (봉인 없는 폴더에 progress '봉인 끝' 만 · STOPPED.txt · done.txt RC=2) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
k50g() { mk_case k50g; local h; h=$(xdir); run_block "$(with_void "$SUB" "gbthv1_x $h")"
  chk "k50g 음성 (VOID 이름이 gbthv1_YYYYmmdd_HHMMSS 꼴이 아님 — 그 폴더 · 봉인 · sha256 은 맞춤 · 옛 꼴은 ① 을 넘고 ④ 실행기에서 멈춤) — ① 멈춤 (무효 런 먼저 · 이름 꼴)" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_x $VFM"'; }
k51() { mk_case k51; mk_void; sub_void || { chk "k51 시험 준비 오류" false; return; }; run_block "$PRE"$'\n'"$SUBV"; local id; id=$(rid)
  chk "k51 양성 (붙여 넣는 셸에 IFS=\$'\\n\\t' — Codex GR P2-1 · 무효 런 폴더 맞음 · 옛 꼴은 VOID 를 한 칸으로 읽어 무효 런을 봉인된 폴더로 셈) — ① 무효 런을 빼고 ✅ 시작 · RC 0" eval 'started "$id" &&
    has "  무효 런 ~/work/runs/$VNAME — 봉인 = 기록한 무효 봉인 ${VSHA:0:16}…" && wait_session && run_ok "$id"'; }
# 회수 §4 ① — 무효 런 먼저 · 봉인 없이 성공 기록만 남은 폴더 · IFS · STOPPED.txt 링크
f84() { mk_case f84 wt; put_job; run_block "$(with_void "$FET" "gbthv1_20000101_000009 $(printf '%064d' 7)")"
  chk "f84 음성 (무효 목록의 런 폴더가 없다 + 새 봉인 런 — Codex absent_void_folder · 옛 꼴은 push) — ① 멈춤 (무효 런 먼저) · push 안 함" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_20000101_000009 $VFM"'; }
f84b() { mk_case f84b wt; put_job; mk_void; rm "$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json"; run_block "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f84b 음성 (무효 런 폴더에 봉인이 없다 + 새 봉인 런 — Codex missing_void_file · 옛 꼴은 push) — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
f84c() { mk_case f84c wt; put_job; okdir done; run_block "$FET"
  chk "f84c 음성 (다른 폴더에 봉인 없이 done.txt RC=0 + 새 봉인 런 — 봉인을 잃고 다시 돌린 꼴 · 옛 꼴은 push) — ① 멈춤 '봉인 없이 성공 기록'" eval 'fet_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
f84d() { mk_case f84d wt; put_job; okdir side; run_block "$FET"
  chk "f84d 음성 (다른 폴더에 봉인 없이 옆 .sha256 만 + 새 봉인 런 — Codex lost_new_seal_with_sidecar) — ① 멈춤 '봉인 없이 성공 기록'" eval 'fet_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
f84e() { mk_case f84e wt; put_job; okdir prog; run_block "$FET"
  chk "f84e 음성 (다른 폴더에 봉인 없이 progress '봉인 끝' 만 + 새 봉인 런) — ① 멈춤 '봉인 없이 성공 기록'" eval 'fet_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
f84f() { mk_case f84f wt; put_job; put_gs; mk_realvoid || { chk "f84f 시험 준비 오류" false; return; }; run_fet "$FET0"
  chk "f84f 양성 (kgy 지금 꼴 · 블록 그대로 — 진짜 무효 런 (대역 봉인) + GPU 문턱에서 멈춘 폴더 (진짜 실행기 기록) + 새 봉인 런) — 무효 런 보존 확인 · 빼고 셈 · 멈춘 폴더 지나감 · 새 런만 push · 원격에 무효 · 멈춘 런 없음" eval '[ "$LAST_RC" = 0 ] && verify_pushed &&
    has "  무효 런 ~/work/runs/$RVN (봉인 ${RVS:0:16}… · 카드 개정 5 · 사용자 12-18) — 회수하지 않는다 · 빼고 센다" && ! "$GITR" --git-dir="$CUR/origin.git" ls-tree -r --name-only "$BR" | grep -qE "$RVN|$GSID"'; }
f84i() { mk_case f84i wt; put_job; mk_void; local f=$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json; mv "$f" "$CUR/vseal.json"; ln -s "$CUR/vseal.json" "$f"; run_block "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f84i 음성 (무효 런 봉인이 링크 — 바이트는 기록과 같음 · 일반 파일이어야 · §4 첫 고리) + 새 봉인 런 — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
f84h() { mk_case f84h wt; put_job; local h; h=$(xdir); run_block "$(with_void "$FET" "gbthv1_x $h")"
  chk "f84h 음성 (VOID 이름 꼴이 아님 — 그 폴더 · 봉인은 맞춤 · 옛 꼴은 빼고 세어 새 런을 push) — ① 멈춤 (무효 런 먼저 · 이름 꼴)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_x $VFM"'; }
f85() { mk_case f85 wt; put_job; run_block "$PRE"$'\n'"$(with_void "$FET" "gbthv1_$JID $TSHA
gbthv1_$JID $TSHA")"
  chk "f85 음성 (IFS=\$'\\n\\t' 셸 — 회수할 런 이름이 무효 목록 (Codex GR P2-1 금지 ID · 옛 꼴은 한 칸으로 읽어 push)) — ① 멈춤 '무효 목록에 있다'" eval 'fet_stop "①" && has "⛔ 런 $JID 는 무효 목록에 있다"'; }
f85b() { mk_case f85b wt; put_job; local d=$CUR/home/work/runs/gbthv1_20000101_000009; mkdir -p "$d/out" && cp "$(jdir)/out/v1_uma_energies.json" "$d/out/"
  run_block "$PRE"$'\n'"$(with_void "$FET" "gbthv1_20000101_000009 $TSHA")"
  chk "f85b 음성 (IFS=\$'\\n\\t' 셸 — 회수할 봉인이 무효 봉인 (금지 SHA · 그 무효 런 폴더는 보존됨)) — ① 멈춤 '무효 런의 봉인이다'" eval 'fet_stop "①" && has "은 무효 런의 봉인이다 (카드 개정 5"'; }
f85c() { mk_case f85c wt; put_job; run_block "$PRE"$'\n'"$(with_void "$FET" "gbthv1_20000101_000009 $TSHA")"
  chk "f85c 음성 (IFS=\$'\\n\\t' 셸 — Codex 꼴 그대로: 무효 목록에 다른 이름 + 회수할 봉인 sha256 · 그 폴더 없음 · 옛 꼴은 push) — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/gbthv1_20000101_000009 $VFM"'; }
f85d() { mk_case f85d wt; put_job; mk_void; run_fet "$PRE"$'\n'"$(with_void "$FET" "$VNAME $VSHA")"
  chk "f85d 양성 (IFS=\$'\\n\\t' 셸 — 무효 런 + 새 봉인 런 · 옛 꼴은 무효 런을 세어 '하나가 아니다') — 무효 런 빼고 새 런만 push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && has "  무효 런 ~/work/runs/$VNAME (봉인 ${VSHA:0:16}…"'; }
f86() { mk_case f86 wt; put_job; ln -s "$CUR/nowhere_stop.txt" "$(jdir)/STOPPED.txt"; run_block "$FET"
  chk "f86 음성 (STOPPED.txt 가 깨진 링크 — Codex GR P3 · -e 만 보던 옛 꼴은 push) — ① 멈춤 'STOPPED.txt 가 있다'" eval 'fet_stop "①" && has "⛔ STOPPED.txt 가 있다"'; }
# 판정 §5 ① — IFS (P2-1)
j38() { mk_case j38; mk_cloud both; mk_judge_stub; run_cloud "$PRE"$'\n'"$(with_void "$JUD" "gbthv1_$JID $(printf '%064d' 7)")" ID=$JID SHA="$JSHA"
  chk "j38 음성 (IFS=\$'\\n\\t' 셸 — 판정할 런 ID 가 무효 목록 · Codex GR P2-1) — ① 멈춤 '무효 런이다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 무효 런이다" && [ "$(jcalls)" = 0 ]'; }
j38b() { mk_case j38b; mk_cloud both; mk_judge_stub; run_cloud "$PRE"$'\n'"$(with_void "$JUD" "gbthv1_20000101_000009 $JSHA")" ID=$JID SHA="$JSHA"
  chk "j38b 음성 (IFS=\$'\\n\\t' 셸 — 판정할 봉인 sha256 이 무효 봉인) — ① 멈춤 '무효 런이다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 무효 런이다" && [ "$(jcalls)" = 0 ]'; }
j38c() { mk_case j38c; mk_cloud both; mk_judge_stub; run_cloud "$PRE"$'\n'"$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j38c 양성 (IFS=\$'\\n\\t' 셸 — 무효 런 아님 · 옛 꼴은 PIN_PATHS 를 못 쪼개 판정 사본에서 멈춤) — 판정 끝 · v1-judge 한 번" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ]'; }
# 세 블록 글 (변이가 고친 사본 SUB · FET · JUD 를 본다) — IFS 두 겹 (P2-1)
ifs_ok() {  # ifs_ok <머리 글> <블록> — 서브셸 첫머리 (IFS 표준 · 셸 옵션) 가 그 글 그대로 한 번 · VOID 를 읽는 곳 (<<< "$VOID") 마다 while IFS=' ' read -r a b · 맨 while read 없음
  local n
  [ "$(grep -cF -- "( $1" <<< "$2")" = 1 ] || { echo "서브셸 첫머리 IFS"; return 1; }
  n=$(grep -o '<<< "$VOID"' <<< "$2" | wc -l)
  [ "$n" -ge 1 ] && [ "$(grep -o "while IFS=' ' read -r a b; do" <<< "$2" | wc -l)" = "$n" ] && ! grep -qE 'while read( |$)' <<< "$2" || { echo "VOID 읽기 IFS"; return 1; }
}
s01() { chk "s01 구조 (GS-B · Codex GR P2-1) — 세 블록 서브셸 첫머리 IFS=\$' \\t\\n' · VOID 를 읽는 곳마다 while IFS=' ' read -r a b (맨 read 없음 · 붙여 넣는 셸의 IFS 와 상관없이)" eval 'ifs_ok "IFS=\$'"'"' \t\n'"'"' && ${GLR}ST=\$(mktemp -d) && readonly ST && " "$SUB" && ifs_ok "${HD}TD=\$(mktemp -d) && readonly TD && " "$FET" && ifs_ok "${HD}JT=\$(mktemp -d) && readonly JT && " "$JUD"'; }

# ───────────────────────────── GT-B (GS 처분표 · Codex · agy GS 회신 · 사용자 12-21 '셋 다 권고대로') —
#   회수 ① · 제출 ① 이력 (S10 — 못 읽음 ≠ 없음 · 붙여 넣는 셸의 glob 설정 · 무효 런 폴더 · out 링크 · 끊긴 옆 .sha256 · 끊긴 링크 폴더) · V1 회수 가능 (§2 지문과 무관)
dac_blocks() {   # 권한 000 이 진짜로 막는가 (root 의 DAC override 가 빠졌나) — 권한 사례의 전제 · 아니면 그 사례는 '준비 오류' 로 빨강 (거짓 초록 대신)
  local d=$T/dacprobe; rm -rf "$d"; mkdir -p "$d/x" && chmod 000 "$d/x"; local r=0; [ -r "$d/x" ] && r=1; chmod 700 "$d/x"; return $r; }
nodac() { chk "$1 준비 오류 — 권한 000 이 안 막는다 (root 의 DAC override · setpriv --bounding-set -dac_override,-dac_read_search,-fowner 로 돌려야)" false; }
OSEAL=gbthv1_20000101_000006   # 다른 폴더 (봉인 · 성공 기록 · 권한 사례)
mk_other() {  # mk_other <seal | rc0 | rc2> — 다른 gbthv1 폴더 $OSEAL: seal = 템플릿 봉인 사본 + done RC=2 · rc0 = done RC=0 (봉인 없음) · rc2 = STOPPED + done RC=2 (봉인 없음)
  local d=$CUR/home/work/runs/$OSEAL; mkdir -p "$d/out"
  case $1 in
    seal) cp "$T/tmpl_job/out/v1_uma_energies.json" "$d/out/" && echo "RC=2 WALL_S=1" > "$d/done.txt";;
    rc0) echo "RC=0 WALL_S=46 START=2026-12-18T09:11:54+0900 END=2026-12-18T09:12:40+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$d/done.txt";;
    rc2) echo "STOP: x" > "$d/STOPPED.txt"; echo "RC=2 WALL_S=1" > "$d/done.txt";;
  esac
}
SEEN="⛔ 못 읽는 gbthv1 폴더가 있다 (~/work/runs/$OSEAL"; RUNSM="⛔ ~/work/runs 를 못 읽는다"
# 회수 §4 ① — 못 읽음 ≠ 없음 · glob 설정 · 링크 · 끊긴 옆 .sha256 (S10)
f92() { mk_case f92 wt; dac_blocks || { nodac f92; return; }; put_job; mk_other seal; chmod 000 "$CUR/home/work/runs/$OSEAL/out"; run_block "$FET"; chmod 755 "$CUR/home/work/runs/$OSEAL/out"
  chk "f92 음성 (다른 폴더 out 권한 000 — 그 안 봉인이 안 보인다 · Codex GS P1-3 · 옛 꼴은 봉인 폴더 하나로 세어 push) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f92b() { mk_case f92b wt; dac_blocks || { nodac f92b; return; }; put_job; mk_other seal; chmod 000 "$CUR/home/work/runs/$OSEAL"; run_block "$FET"; chmod 755 "$CUR/home/work/runs/$OSEAL"
  chk "f92b 음성 (다른 폴더 통째로 권한 000) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f92c() { mk_case f92c wt; dac_blocks || { nodac f92c; return; }; put_job; chmod 0311 "$CUR/home/work/runs"; run_block "$FET"; chmod 755 "$CUR/home/work/runs"
  chk "f92c 음성 (~/work/runs 찾기만 0311 — 목록이 안 보인다 · 옛 꼴은 '하나가 아니다' 로만) — ① 멈춤 '~/work/runs 를 못 읽는다'" eval 'fet_stop "①" && has "$RUNSM"'; }
f92d() { mk_case f92d wt; dac_blocks || { nodac f92d; return; }; put_job; mk_other rc0; chmod 000 "$CUR/home/work/runs/$OSEAL/done.txt"; run_block "$FET"; chmod 644 "$CUR/home/work/runs/$OSEAL/done.txt"
  chk "f92d 음성 (다른 폴더 done.txt 권한 000 — RC=0 성공 기록일 수 있다 · 옛 꼴은 grep 실패를 '기록 없음' 으로 push) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f92e() { mk_case f92e wt; put_job; run_fet 'set -f'$'\n'"$FET"
  chk "f92e 양성 (붙여 넣는 셸이 set -f — 서브셸 첫머리에서 set +f · 옛 꼴은 glob 이 안 퍼져 '하나가 아니다' 로 멈춤) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
GIG() { printf 'GLOBIGNORE="$HOME/work/runs/%s:$HOME/work/runs/%s/:$HOME/work/runs/%s/out/v1_uma_energies.json"' "$1" "$1" "$1"; }   # GIG <폴더 이름> — 붙여 넣는 셸의 GLOBIGNORE 가 그 폴더를 세 꼴 (폴더 · 폴더/ · 봉인) 다 숨김 (bash 의 GLOBIGNORE 는 * 가 / 를 못 넘어 정확한 경로로)
f92f() { mk_case f92f wt; put_job; mk_other seal; run_block "$(GIG "$OSEAL")"$'\n'"$FET"
  chk "f92f 음성 (붙여 넣는 셸의 GLOBIGNORE 가 다른 봉인 폴더 · 봉인을 숨김 — Codex GS P1-3 · 옛 꼴은 봉인 하나로 세어 push) — ① 멈춤 '하나가 아니다'" eval 'fet_stop "①" && has "⛔ 봉인된 gbthv1 폴더가 하나가 아니다"'; }
f92g() { mk_case f92g wt; put_job; mk_void; mv "$CUR/home/work/runs/$VNAME" "$CUR/vdir"; ln -s "$CUR/vdir" "$CUR/home/work/runs/$VNAME"; run_block "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f92g 음성 (무효 런 폴더가 링크 — 봉인 바이트는 기록과 같음 · agy GS P3-3 · Codex void_dir_link · 옛 꼴은 빼고 세어 push) — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
f92h() { mk_case f92h wt; put_job; mk_void; mv "$CUR/home/work/runs/$VNAME/out" "$CUR/vout"; ln -s "$CUR/vout" "$CUR/home/work/runs/$VNAME/out"; run_block "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f92h 음성 (무효 런 out 이 링크 — Codex void_out_link) — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
f92i() { mk_case f92i wt; put_job; mk_other rc2; ln -s "$CUR/nowhere.sha256" "$CUR/home/work/runs/$OSEAL/out/v1_uma_energies.json.sha256"; run_block "$FET"
  chk "f92i 음성 (다른 폴더의 옆 .sha256 이 끊긴 링크 — Codex history_broken_sha · agy P3-3 · 옛 꼴은 -e 만 봐 push) — ① 멈춤 '봉인 없이 성공 기록'" eval 'fet_stop "①" && has "$SOK (~/work/runs/$OSEAL"'; }
f92j() { mk_case f92j wt; put_job; ln -s "$CUR/nowhere_dir" "$CUR/home/work/runs/$OSEAL"; run_block "$FET"
  chk "f92j 음성 (gbthv1 이름의 끊긴 링크 — 옛 gbthv1_*/ 는 안 잡아 건너뜀) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f92k() { mk_case f92k wt; put_job; put_gs; run_fet 'shopt -s failglob nullglob nocaseglob dotglob'$'\n'"$FET"
  chk "f92k 양성 (붙여 넣는 셸이 failglob · nullglob · nocaseglob · dotglob + GPU 문턱에서 멈춘 폴더 — 서브셸 첫머리에서 되돌림) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
f92c2() { mk_case f92c2 wt; dac_blocks || { nodac f92c2; return; }; put_job; chmod 0644 "$CUR/home/work/runs"; run_block "$FET"; chmod 755 "$CUR/home/work/runs"
  chk "f92c2 음성 (~/work/runs 읽기만 0644 — 이름은 보이나 안을 못 본다) — ① 멈춤 '~/work/runs 를 못 읽는다'" eval 'fet_stop "①" && has "$RUNSM"'; }
f92d2() { mk_case f92d2 wt; dac_blocks || { nodac f92d2; return; }; put_job; mk_other rc2; printf 'sealed_sha256=%064d\nverdict=봉인 끝\n' 6 > "$CUR/home/work/runs/$OSEAL/out/progress.txt"; chmod 000 "$CUR/home/work/runs/$OSEAL/out/progress.txt"; run_block "$FET"; chmod 644 "$CUR/home/work/runs/$OSEAL/out/progress.txt"
  chk "f92d2 음성 (다른 폴더 progress.txt 권한 000 — '봉인 끝' 기록일 수 있다 · 옛 꼴은 grep 실패를 '기록 없음' 으로 push) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
# 제출 §2 ① — 같은 이력 검사 (S10)
k52() { mk_case k52; dac_blocks || { nodac k52; return; }; mk_other seal; chmod 000 "$CUR/home/work/runs/$OSEAL/out"; run_block "$SUB"; chmod 755 "$CUR/home/work/runs/$OSEAL/out"
  chk "k52 음성 (다른 폴더 out 권한 000 — 봉인이 안 보인다 · Codex GS P1-3 · 옛 꼴은 ① 을 넘고 실행기 사본 검사도 못 봐 시작) — ① 멈춤 '못 읽는 gbthv1 폴더' · 시작 안 함" eval 'sub_stop "①" && has "$SEEN"'; }
k52b() { mk_case k52b; dac_blocks || { nodac k52b; return; }; mk_other seal; chmod 000 "$CUR/home/work/runs/$OSEAL"; run_block "$SUB"; chmod 755 "$CUR/home/work/runs/$OSEAL"
  chk "k52b 음성 (다른 폴더 통째로 권한 000) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'sub_stop "①" && has "$SEEN"'; }
k52c() { mk_case k52c; dac_blocks || { nodac k52c; return; }; mk_other rc2; chmod 0311 "$CUR/home/work/runs"; run_block "$SUB"; chmod 755 "$CUR/home/work/runs"
  chk "k52c 음성 (~/work/runs 찾기만 0311 — 목록이 안 보인다) — ① 멈춤 '~/work/runs 를 못 읽는다'" eval 'sub_stop "①" && has "$RUNSM"'; }
k52c2() { mk_case k52c2; dac_blocks || { nodac k52c2; return; }; mk_other rc2; chmod 0644 "$CUR/home/work/runs"; run_block "$SUB"; chmod 755 "$CUR/home/work/runs"
  chk "k52c2 음성 (~/work/runs 읽기만 0644 — 이름은 보이나 안을 못 본다 · 옛 꼴은 glob 이 아무것도 못 찾아 ① 을 넘음) — ① 멈춤 '~/work/runs 를 못 읽는다'" eval 'sub_stop "①" && has "$RUNSM"'; }
k52d3() { mk_case k52d3; dac_blocks || { nodac k52d3; return; }; mk_other rc0; chmod 000 "$CUR/home/work/runs/$OSEAL/done.txt"; run_block "$SUB"; chmod 644 "$CUR/home/work/runs/$OSEAL/done.txt"
  chk "k52d3 음성 (다른 폴더 done.txt 권한 000 — RC=0 성공 기록일 수 있다 · 옛 꼴은 -s 만 보고 grep 실패를 '기록 없음' 으로 시작) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'sub_stop "①" && has "$SEEN"'; }
k52d4() { mk_case k52d4; dac_blocks || { nodac k52d4; return; }; mk_other rc2; printf 'sealed_sha256=%064d\nverdict=봉인 끝\n' 6 > "$CUR/home/work/runs/$OSEAL/out/progress.txt"; chmod 000 "$CUR/home/work/runs/$OSEAL/out/progress.txt"; run_block "$SUB"; chmod 644 "$CUR/home/work/runs/$OSEAL/out/progress.txt"
  chk "k52d4 음성 (다른 폴더 progress.txt 권한 000 — '봉인 끝' 기록일 수 있다) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'sub_stop "①" && has "$SEEN"'; }
k52d() { mk_case k52d; okdir done; run_block 'set -f'$'\n'"$SUB"
  chk "k52d 음성 (붙여 넣는 셸이 set -f + 봉인 없이 done.txt RC=0 — agy GS d1 · 옛 꼴은 glob 이 안 퍼져 ① 을 넘고 실행기는 성공 기록을 안 봐 시작) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
k52e() { mk_case k52e; run_block 'shopt -s failglob'$'\n'"$SUB"; local id; id=$(rid)
  chk "k52e 양성 (붙여 넣는 셸이 failglob · gbthv1 폴더 없음 — agy GS d3 · 옛 꼴은 맞는 것 없는 glob 에서 멈춤) — ✅ 시작 · RC 0" eval 'started "$id" && wait_session && run_ok "$id"'; }
k52f() { mk_case k52f; okdir done; run_block "$(GIG gbthv1_20000101_000005)"$'\n'"$SUB"
  chk "k52f 음성 (붙여 넣는 셸의 GLOBIGNORE 가 성공 기록 폴더를 숨김 — Codex GS P1-3 · 옛 꼴은 시작) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/gbthv1_20000101_000005"'; }
k52g() { mk_case k52g; mk_void; mv "$CUR/home/work/runs/$VNAME" "$CUR/vdir"; ln -s "$CUR/vdir" "$CUR/home/work/runs/$VNAME"; run_block "$(with_void "$SUB" "$VNAME $VSHA")"
  chk "k52g 음성 (무효 런 폴더가 링크 — agy GS P3-3 · Codex void_dir_link) — ① 멈춤 (무효 런 먼저)" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
k52h() { mk_case k52h; mk_void; mv "$CUR/home/work/runs/$VNAME/out" "$CUR/vout"; ln -s "$CUR/vout" "$CUR/home/work/runs/$VNAME/out"; run_block "$(with_void "$SUB" "$VNAME $VSHA")"
  chk "k52h 음성 (무효 런 out 이 링크 — Codex void_out_link) — ① 멈춤 (무효 런 먼저)" eval 'sub_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
k52i() { mk_case k52i; mk_other rc2; ln -s "$CUR/nowhere.sha256" "$CUR/home/work/runs/$OSEAL/out/v1_uma_energies.json.sha256"; run_block "$SUB"
  chk "k52i 음성 (다른 폴더의 옆 .sha256 이 끊긴 링크 — agy GS P3-3 · Codex rc2_dangling_sidecar · 옛 꼴은 시작) — ① 멈춤 '봉인 없이 성공 기록'" eval 'sub_stop "①" && has "$SOK (~/work/runs/$OSEAL"'; }
k52j() { mk_case k52j; mkdir -p "$CUR/home/work/runs"; ln -s "$CUR/nowhere_dir" "$CUR/home/work/runs/$OSEAL"; run_block "$SUB"
  chk "k52j 음성 (gbthv1 이름의 끊긴 링크 — 옛 gbthv1_*/ 는 건너뜀) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'sub_stop "①" && has "$SEEN"'; }
# V1 회수 가능 — 실행 판 문서의 §2 글 (지문) 이 지금 §2 와 달라도 지금 §4 가 회수하고 지금 §5 가 그 판의 PIN_CODE 로 판정 (§4 는 §2 지문을 안 본다)
DOCREL=kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md
fp2() { awk -v h='## 2.' 'BEGIN{t="``" "`"} index($0,h)==1{a=1} a&&$0==t"bash"{f=1;next} f&&$0==t{exit} f' | sha256sum | cut -c1-16; }
o_doc_now() { cp "$DOC" "$1/$DOCREL"; }
o_sec2_mod() { "$PY3" -I - "$1/$DOCREL" <<'PY'
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
i = s.index("\n## 2. "); j = s.index("\n```bash\nset +H\n", i) + len("\n```bash\nset +H\n")
open(p, "w", encoding="utf-8").write(s[:j] + "# (시험: 실행 판의 §2 — 글 한 줄 더 · 지문만 다름)\n" + s[j:])
PY
}
v1doc() {   # V1 (gbthv1_20261221_063048) 을 낸 §2 (지문 c382d2de11c1db4e) 가 든 문서의 커밋 — 이 클론 히스토리에서 (없으면 1)
  local c
  for c in $("$GITR" -C "$REPO" log --format=%H -n 80 -- "$DOCREL" 2>/dev/null); do
    [ "$("$GITR" -C "$REPO" show "$c:$DOCREL" 2>/dev/null | fp2)" = c382d2de11c1db4e ] && { echo "$c"; return 0; }
  done; return 1; }
o_sec2_v1() { "$GITR" -C "$REPO" show "$V1C:$DOCREL" > "$1/$DOCREL"; }
f93_run() {   # f93_run <id> <문서 고치기 함수> <설명> — 실행 판 X (그 문서 §2 지문 ≠ 지금 §2) 에서 낸 런 → 지금 판 Y (지금 문서) · 지금 §4 회수 · 지금 §5 판정 (가짜 v1-judge)
  local id=$1 X f2x f2now; mk_case "$id" wt
  push_origin "run commit (old §2)" "$2" || { chk "$id 시험 준비 오류 (실행 판)" false; return; }; X=$(origin_sha)
  push_origin "now (current doc)" o_doc_now || { chk "$id 시험 준비 오류 (지금 판)" false; return; }
  f2x=$("$GITR" --git-dir="$CUR/origin.git" show "$X:$DOCREL" | fp2); f2now=$(printf '%s\n' "$SUB0" | sha256sum | cut -c1-16)
  put_job; sed -i "s/^commit [0-9a-f]\{40\} · /commit $X · /" "$(jdir)/node.txt"; run_fet "$FET"
  chk "$id 양성 ($3 — 실행 판 §2 지문 $f2x ≠ 지금 §2 $f2now · 회수는 실행기 · 드라이버 · 코드 목록 · 입력 핀과 node.txt 판 = origin 조상만 본다) — push (커밋 셋 = 실행 판 · 지금 판 · 회수)" eval '[ -n "$f2x" ] && [ "$f2x" != "$f2now" ] && [ "$LAST_RC" = 0 ] && verify_pushed 3'
  rm -rf "$CUR/cloud"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$CUR/cloud" || { chk "$id 시험 준비 오류 (클라우드)" false; return; }
  JSHA=$(sha256sum < "$CUR/cloud/$DSTR/v1_uma_energies.json" | cut -c1-64); rec_sha "$CUR/cloud" "$JSHA" both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "$id 판정 (지금 §5 — 실행 판 X 의 PIN_CODE · 코드로 판정 사본) — 판정 끝 · v1-judge 한 번 · 실행 당시 핀 둘" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && grep -qF -- "--driver_sha256 $DRV_SHA --ckpt_sha256 $CK" "$CUR/mock/judge_calls" && judge_from_sc'; }
f93() { f93_run f93 o_sec2_mod "실행 판 문서 §2 에 한 줄을 더한 합성 판"; }
f93b() { V1C=$(v1doc) || { mk_case f93b; chk "f93b 준비 오류 — 이 클론 히스토리에 V1 을 낸 §2 (지문 c382d2de11c1db4e) 문서가 없다 (얕은 클론이면 fetch --deepen)" false; return; }
  f93_run f93b o_sec2_v1 "V1 을 낸 그 §2 문서 (지문 c382d2de11c1db4e · 히스토리 ${V1C:0:9}) — 실제 V1 회수 꼴"; }
glr_ok() {  # 서브셸 첫머리 셸 설정 초기화 — 제출 = GT-B 글 (§2 얼림) · 회수 · push · 판정 = HD (GV) · 괄호 밖 (붙여 넣는 셸) 은 안 건드림
  local b n h
  for b in SUB0 FET0 PSH0 JUD0; do
    if [ "$b" = SUB0 ]; then h="( IFS=\$' \\t\\n' && $GLR"; else h="( $HD"; fi; b=${!b}
    n=$(grep -nF -- "$h" <<< "$b" | cut -d: -f1)
    [[ $n =~ ^[0-9]+$ ]] && sed -n "${n}p" <<< "$b" | grep -qE '^(\{ )?\( ' || { echo "서브셸 첫머리 셸 설정 초기화"; return 1; }
    ! head -n "$((n - 1))" <<< "$b" | grep -qE 'set [+-][fC]|shopt|GLOBIGNORE|(^|[;&|({ ])unset ' || { echo "괄호 밖에서 셸 설정을 건드림"; return 1; }
  done
}
g01() { chk "g01 구조 (GT-B · GS S10 · GV) — 서브셸 첫머리 셸 설정 초기화: 제출 set +f · shopt -u nullglob failglob nocaseglob · unset GLOBIGNORE / 회수 · push · 판정은 set +f +C · IFS · shopt -u nocasematch … · GIT_* 풀기까지 (괄호 안에서만 · 붙여 넣는 셸은 그대로)" glr_ok; }
g02() { chk "g02 구조 (GT-B · V1 회수) — 회수 블록은 제출 블록 글 · 지문을 안 본다 (§2 지문 · '## 2.' 없음 — V1 은 그 판 §2 로 돌았다)" eval '! grep -qF "$(printf "%s\n" "$SUB0" | sha256sum | cut -c1-16)" <<< "$FET0" && ! grep -q c382d2de11c1db4e <<< "$FET0" && ! grep -qF "## 2." <<< "$FET0"'; }
# ───────────────────────────── GU-B (GT 처분표 · 사용자 12-21 '셋 다 권고대로') — §4 는 로컬 커밋 · 다이제스트까지 (push 안 함) · §4-1 push 블록 ·
#   카드 V1_기록_봉인 대조 (U4 — §4 · §5) · 이력 파일 일반 파일 · grep 읽기 오류 (V6) · 회수 대상 링크 (V9) · h64 (V11)
dgof() { "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" ls-tree -r --full-tree "$1" -- "${2:-$DSTR}" | sha256sum | cut -c1-64; }   # 시험 쪽 다이제스트 (블록과 따로 낸다)
cref() { "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" rev-parse -q --verify "refs/gbthv1/collect/${1:-$JID}" 2>/dev/null; }
f94() { mk_case f94 wt; put_job; run_fet4 "$FET"; local R L
  R=$(cref); L=$(fet_line); local L_ID=${L%% *} L_DG=${L#* }
  chk "f94 양성 (GU — §4 는 push 하지 않는다) — 종료 0 · 막힌 push 길 시도 0 · origin 그대로 · 로컬 회수 ref = worktree HEAD (부모 = origin 끝) · 다이제스트 = git ls-tree -r --full-tree <커밋> -- <폴더> 의 sha256 · 끝 줄 ID · DG" eval '[ "$LAST_RC" = 0 ] && no_push4 && [ "$(origin_sha)" = "$BASE" ] &&
    [ -n "$R" ] && [ "$R" = "$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD)" ] && [ "$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse "$R^")" = "$BASE" ] &&
    [ "$L" = "$JID $(dgof "$R")" ] && has "== ⑤ 마지막 문" && has "  다이제스트 DG $(dgof "$R")" && has "  ✓ 로컬 회수 커밋 $R (부모 ${BASE:0:12}" && no_fetch_refs && no_srx_warn'
  chk "f94 화면 — §4 는 기록 내용 · 값을 안 찍는다 (다음 = push 블록 (§4-1) 한 줄 · 마지막 문의 보기는 임시 파일에만)" eval 'has "  다음 = push 블록 (§4-1) — 실행 기록 글 (.log · .txt) 을 커밋에서 다 보여 주고" && [ "$(tail -1 "$CUR/out4.txt")" = "→ push 블록 (§4-1) 앞에: ID=$L_ID DG=$L_DG" ] &&
    ! grep -aqF "E_eV" "$CUR/out4.txt" && ! grep -aqE "[0-9]\.[0-9]{5,}" "$CUR/out4.txt" && ! grep -aqE "^== [a-z_]+\.(log|txt) \(" "$CUR/out4.txt" && ! grep -aqE "^(run|chain|preflight)\.log:[0-9]+  " "$CUR/out4.txt"'
  sleep 1   # 12-21 메인 세션 (GU 합친 트리 전수 변이 — f94 '그대로여도 다시 만듦' 초록): 회수 커밋과 같은 초에 다시 만든 커밋은 바이트까지 같아 SHA 대조가 못 가린다 — 사람이 목록을 보는 틈을 흉내
  run_psh ""
  chk "f94 push 블록 (§4 끝 줄의 ID · DG) — push 한 번 · 올린 커밋 = 로컬 회수 커밋 (origin 그대로라 그대로) · 로컬 회수 ref 지움 · 내용 = 사본" eval '[ "$LAST_RC" = 0 ] && [ "$(psh_pushed)" = 1 ] && [ "$(origin_sha)" = "$R" ] && [ -z "$(cref)" ] &&
    has "  origin 그대로 (${BASE:0:12})" && has "✅ 올렸다 — ${R:0:12}" && verify_pushed'; }
f94b() { mk_case f94b wt; put_job; run_fet4 "$FET"; run_fet4 "$FET"
  chk "f94b 음성 (§4 를 한 번 더 — 로컬 회수 ref 가 이미 있다) — ② 멈춤 · 그 ref 그대로 · push 0 번" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && has "push 안 함" && last_stage "②" && [ "$(origin_sha)" = "$BASE" ] && no_fetch_refs && no_srx_warn &&
    has "⛔ 로컬 회수 ref refs/gbthv1/collect/$JID 가 이미 있다" && [ -n "$(cref)" ] && [ "${F4_PUSHED:-x}" = 0 ]'; }
# U4 — §4 가 카드 (origin 끝) 의 V1_기록_봉인 과 맞대 본다 (Codex GT P1-4 · J/judge same_id_wrong_sha · prereg_only)
f95() { mk_case f95 wt; put_job; reseal 's/"made_at": "/"made_at": "X/'; run_fet4 "$FET"
  chk "f95 음성 (U4 — 같은 런 ID · 다른 봉인 (옆 .sha256 · progress 는 맞춤) — Codex same_id_wrong_sha) — ② 멈춤 '봉인_sha256' · 커밋 · ref 없음" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (봉인_sha256)" &&
    has "⛔ 이 런 · 봉인이 카드 (origin $BR 끝) 의 V1_기록_봉인 (런 · 봉인_sha256) 이 아니다" && [ -z "$(cref)" ]'; }
f95b() { mk_case f95b wt; put_job 20261216_093001; run_fet4 "$FET"
  chk "f95b 음성 (U4 — 다른 런 ID · 봉인 바이트는 카드 값 — Codex prereg_only 꼴) — ② 멈춤 '런'" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (런)" && [ -z "$(cref 20261216_093001)" ]'; }
f95c() { mk_case f95c wt; put_job; reg_v1 "$JID" "$TSHA" dup; run_fet4 "$FET"
  chk "f95c 음성 (U4 — 카드에 V1_기록_봉인 키 둘 (둘 다 맞는 쌍)) — ② 멈춤 '못 읽었다'" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError"'; }
f95d() { mk_case f95d wt; put_job; reg_v1 "$JID" "$TSHA" drop; run_fet4 "$FET"
  chk "f95d 음성 (U4 — 카드에 V1_기록_봉인 키 없음 · 해시는 다른 칸에도 없음) — ② 멈춤" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError"'; }
f95e() { mk_case f95e wt; put_job; reg_v1 "$JID" "$TSHA" runint; run_fet4 "$FET"
  chk "f95e 음성 (U4 — 런 이 글이 아님 (수)) — ② 멈춤" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError"'; }
f95f() { mk_case f95f wt; put_job; reg_v1 "$V1N" "$V1S" "extra=시험_다른_칸=$TSHA"; run_fet4 "$FET"
  chk "f95f 음성 (U4 — 카드 쌍은 진짜 V1 런 그대로 · 이 봉인 sha256 은 카드의 다른 칸에 — Codex registered_elsewhere 꼴) — ② 멈춤 '런 · 봉인_sha256'" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (런 · 봉인_sha256)"'; }
# V6 — 이력 파일 (done.txt · out/progress.txt) 은 있으면 (링크도) 일반 파일 · 링크 아님 · 읽기 · grep 읽기 오류 (2) ≠ 기록 없음 (1) · FIFO 는 안 연다
OSD=$T/osd   # 다른 폴더 이력 파일 꼴의 원본 (일반 파일)
hist_bad() {  # hist_bad <done | prog> <dir | link | dangling | fifo> — 다른 폴더 $OSEAL (실패 이력 · 봉인 없음) 의 그 이력 파일을 그 꼴로
  local d=$CUR/home/work/runs/$OSEAL f; mk_other rc2; case $1 in done) f=$d/done.txt;; prog) f=$d/out/progress.txt;; esac; rm -f "$f"
  case $2 in dir) mkdir -p "$f";; link) printf 'RC=2 WALL_S=1\n' > "$CUR/hist_target"; ln -s "$CUR/hist_target" "$f";; dangling) ln -s "$CUR/nowhere_hist" "$f";; fifo) mkfifo "$f";; esac
}
mk_grep2() {  # mk_grep2 <경로 끝> — 그 경로 (마지막 인자) 를 읽는 grep 은 종료 2 (읽기 오류) · 나머지는 진짜
  cat > "$CUR/bin/grep" <<EOF
#!/bin/bash
case "\$(printf '%s' "\${!#}" | tr -s /)" in *"$1") echo "grep: 가짜 읽기 오류" >&2; exit 2;; esac
exec "$(command -v grep)" "\$@"
EOF
  chmod +x "$CUR/bin/grep"
}
f96() { mk_case f96 wt; put_job; hist_bad done dir; run_block "$FET"
  chk "f96 음성 (V6 — 다른 폴더 done.txt 가 폴더 · Codex history · agy P2-7) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f96b() { mk_case f96b wt; put_job; hist_bad done link; run_block "$FET"
  chk "f96b 음성 (V6 — 다른 폴더 done.txt 가 링크 (일반 파일을 가리킴)) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f96c() { mk_case f96c wt; put_job; hist_bad prog dangling; run_block "$FET"
  chk "f96c 음성 (V6 — 다른 폴더 out/progress.txt 가 끊긴 링크) — ① 멈춤 '못 읽는 gbthv1 폴더'" eval 'fet_stop "①" && has "$SEEN"'; }
f96d() { mk_case f96d wt; put_job; hist_bad prog fifo; run_block "$FET"
  chk "f96d 음성 (V6 — 다른 폴더 out/progress.txt 가 FIFO — 열면 grep 이 기다린다) — ① 멈춤 (안 열고 · 블록이 끝난다)" eval 'fet_stop "①" && has "$SEEN"'; }
f96e() { mk_case f96e wt; put_job; mk_other rc0; rm -f "$CUR/home/work/runs/$OSEAL/done.txt"; echo "RC=2 WALL_S=1" > "$CUR/home/work/runs/$OSEAL/done.txt"; mk_grep2 "$OSEAL/done.txt"; run_block "$FET"
  chk "f96e 음성 (V6 — 다른 폴더 done.txt 를 grep 이 못 읽음 (종료 2) — 옛 꼴은 '기록 없음' 으로 지나감 · Codex B/history grep_rc2) — ① 멈춤 'grep 읽기 오류'" eval 'fet_stop "①" && has "⛔ 이력 파일을 못 읽었다 (~/work/runs/$OSEAL/done.txt — grep 읽기 오류"'; }
f96f() { mk_case f96f wt; put_job; mk_other rc2; mk_grep2 "gbthv1_20000101_000099/done.txt"; run_fet "$FET"
  chk "f96f 양성 (V6 대조 — grep 종료 2 를 내는 가짜 grep 이 다른 파일에만 · 정상 실패 이력 (RC=2)) — 지나감 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed' ; }
k53() { mk_case k53; hist_bad done dir; run_block "$SUB"
  chk "k53 음성 (V6 — 다른 폴더 done.txt 가 폴더) — ① 멈춤 '못 읽는 gbthv1 폴더' · 시작 안 함" eval 'sub_stop "①" && has "$SEEN"'; }
k53b() { mk_case k53b; hist_bad prog fifo; run_block "$SUB"
  chk "k53b 음성 (V6 — 다른 폴더 out/progress.txt 가 FIFO) — ① 멈춤 (안 열고)" eval 'sub_stop "①" && has "$SEEN"'; }
k53c() { mk_case k53c; mk_other rc2; echo "RC=2 WALL_S=1" > "$CUR/home/work/runs/$OSEAL/done.txt"; mk_grep2 "$OSEAL/done.txt"; run_block "$SUB"
  chk "k53c 음성 (V6 — 다른 폴더 done.txt 를 grep 이 못 읽음 (종료 2)) — ① 멈춤 'grep 읽기 오류' · 시작 안 함" eval 'sub_stop "①" && has "⛔ 이력 파일을 못 읽었다 (~/work/runs/$OSEAL/done.txt — grep 읽기 오류"'; }
k53d() { mk_case k53d; hist_bad done link; run_block "$SUB"
  chk "k53d 음성 (V6 — 다른 폴더 done.txt 가 링크) — ① 멈춤" eval 'sub_stop "①" && has "$SEEN"'; }
# V9 — 회수할 런 폴더 · out · in 이 링크면 멈춤 · ${USER:-} (붙여 넣는 셸이 set -u · USER 없음)
f97() { mk_case f97 wt; put_job; local d; d=$(jdir); mv "$d" "$CUR/jd_real"; ln -s "$CUR/jd_real" "$d"; run_block "$FET"
  chk "f97 음성 (V9 — 회수할 런 폴더가 링크 · agy GT P3-4) — ① 멈춤 '링크가 있다'" eval 'fet_stop "①" && has "⛔ 회수할 런 폴더 · out · in 가운데 링크가 있다"'; }
f97b() { mk_case f97b wt; put_job; local d; d=$(jdir); mv "$d/out" "$CUR/jd_out"; ln -s "$CUR/jd_out" "$d/out"; run_block "$FET"
  chk "f97b 음성 (V9 — 회수할 런의 out 이 링크) — ① 멈춤 '링크가 있다'" eval 'fet_stop "①" && has "⛔ 회수할 런 폴더 · out · in 가운데 링크가 있다"'; }
f97c() { mk_case f97c wt; put_job; local d; d=$(jdir); mv "$d/in" "$CUR/jd_in"; ln -s "$CUR/jd_in" "$d/in"; run_block "$FET"
  chk "f97c 음성 (V9 — 회수할 런의 in 이 링크 (입력은 핀과 같음)) — ① 멈춤 '링크가 있다'" eval 'fet_stop "①" && has "⛔ 회수할 런 폴더 · out · in 가운데 링크가 있다"'; }
f97d() { mk_case f97d wt; put_job; run_fet 'set -u; unset USER'$'\n'"$FET"
  chk "f97d 양성 (V9 — 붙여 넣는 셸이 set -u · USER 없음 · \${USER:-} · agy GT P3-4) — 회수 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
# V11 — 해시 명령이 맞는 꼴의 sha256 을 찍고 종료 0 이 아니면 멈춤 (가짜 sha256sum: mock/sha_fail_on 의 글이 표준 입력이면 진짜 해시를 찍고 종료 7)
f98() { mk_case f98 wt; put_job; cp "$(jdir)/out/v1_uma_energies.json" "$CUR/mock/sha_fail_on"; run_fet4 "$FET"
  chk "f98 음성 (V11 — 봉인 사본 해시가 맞는 글 + 종료 7 · Codex GT P3-2) — ① 멈춤 '봉인 사본의 sha256 을 못 냈다'" eval 'fet_stop "①" && has "⛔ 봉인 사본의 sha256 을 못 냈다"'; }
f98b() { mk_case f98b wt; put_job; mk_void; cp "$CUR/home/work/runs/$VNAME/out/v1_uma_energies.json" "$CUR/mock/sha_fail_on"; run_fet4 "$(with_void "$FET" "$VNAME $VSHA")"
  chk "f98b 음성 (V11 — 무효 런 봉인 해시가 맞는 글 + 종료 7) — ① 멈춤 (무효 런 먼저)" eval 'fet_stop "①" && has "⛔ 무효 런 ~/work/runs/$VNAME $VFM"'; }
k54() { mk_case k54; grep -oE '[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+' <<< "$SUB0" > "$CUR/mock/sha_fail_on"; run_block "$SUB"
  chk "k54 음성 (V11 — 제출 ⑤ 코드 핀 목록 해시가 맞는 글 + 종료 7) — ⑤ 멈춤 · tmux 안 띄움" eval '[ "$LAST_RC" -ne 0 ] && last_stage "⑤" && has "⛔ 코드 핀 목록 sha256 을 못 냈다" && [ "$(ntmux)" = 0 ] && no_runs'; }
j39() { mk_case j39; mk_cloud both; mk_judge_stub; cp "$CUR/cloud/$DSTR/v1_uma_energies.json" "$CUR/mock/sha_fail_on"; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j39 음성 (V11 — 판정 ① 봉인 해시가 맞는 글 + 종료 7) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ 봉인 sha256 이 적은 값" && [ "$(jcalls)" = 0 ]'; }
p08() { mk_case p08 wt; put_job; run_fet4 "$FET"; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" ls-tree -r --full-tree "$(cref)" -- "$DSTR" > "$CUR/mock/sha_fail_on"; run_psh ""
  chk "p08 음성 (V11 — push 블록 다이제스트 해시가 맞는 글 + 종료 7) — ① 멈춤 '다이제스트가 DG 와 다르다' · push 0 번" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋의 회수 폴더 다이제스트가 DG (§4 끝 줄) 와 다르다"'; }
# push 블록 (§4-1) — ref · 다이제스트 · 커밋 꼴 · origin 에 이미 있음 · origin 이 앞섬 (다시 만듦) · 가지가 다시 쓰임
p01() { mk_case p01 wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1 T1
  R0=$(cref) && T1=$(export GIT_INDEX_FILE=$CUR/idxp1; "$GITR" -C "$M" read-tree "$R0" && b=$(printf 'tampered\n' | "$GITR" -C "$M" hash-object -w --stdin) && "$GITR" -C "$M" update-index --cacheinfo "100644,$b,$DSTR/run.log" && "$GITR" -C "$M" write-tree) &&
    R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$T1" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p01 준비 오류" false; return; }
  run_psh ""
  chk "p01 음성 (로컬 회수 ref 가 다른 커밋 — run.log 를 바꾼 같은 꼴 · 이름 · 메시지) — ① 멈춤 '다이제스트가 DG 와 다르다' · push 0 번" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋의 회수 폴더 다이제스트가 DG (§4 끝 줄) 와 다르다" && [ "$(origin_sha)" = "$BASE" ]'; }
p01b() { mk_case p01b wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1
  R0=$(cref) && R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$R0^{tree}" -p "$R0^" -m "other message") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p01b 준비 오류" false; return; }
  run_psh ""
  chk "p01b 음성 (로컬 회수 ref 가 같은 트리 · 다른 메시지 커밋 — 다이제스트는 같다) — ① 멈춤 '이름 · 메시지' · push 0 번" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다"'; }
p01c() { mk_case p01c wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1
  R0=$(cref) && R1=$(G -C "$M" commit-tree "$R0^{tree}" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p01c 준비 오류" false; return; }
  run_psh ""
  chk "p01c 음성 (로컬 회수 ref 가 같은 트리 · 메시지 · 다른 이름 커밋) — ① 멈춤 '이름 · 메시지'" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋 이름 · 메시지가 gbthv1 · 정한 글이 아니다"'; }
p01d() { mk_case p01d wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1
  R0=$(cref) && R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$R0^{tree}" -p "$R0^" -p "$BASE^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p01d 준비 오류" false; return; }
  run_psh ""
  chk "p01d 음성 (로컬 회수 ref 가 부모 둘 커밋) — ① 멈춤 '그 판 바로 위 커밋 하나가 아니다'" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋이 그 판 바로 위 커밋 하나가 아니다"'; }
p01e() { mk_case p01e wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1 T1
  R0=$(cref) && T1=$(export GIT_INDEX_FILE=$CUR/idxp1e; "$GITR" -C "$M" read-tree "$R0" && b=$(printf 'extra\n' | "$GITR" -C "$M" hash-object -w --stdin) && "$GITR" -C "$M" update-index --add --cacheinfo "100644,$b,kb/extra_outside.txt" && "$GITR" -C "$M" write-tree) &&
    R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$T1" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p01e 준비 오류" false; return; }
  run_psh ""
  chk "p01e 음성 (로컬 회수 ref 가 회수 폴더 밖 파일도 더한 커밋 — 회수 폴더 다이제스트 · 이름 · 메시지는 같다) — ① 멈춤 '회수 폴더만 더한 꼴이 아니다' · push 0 번" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋이 회수 폴더만 더한 꼴이 아니다"'; }
p02() { mk_case p02 wt; put_job; run_fet4 "$FET"; run_psh "" DG="$(printf '%064d' 0)"
  chk "p02 음성 (DG 가 §4 끝 줄과 다름) — ① 멈춤 '다이제스트가 DG 와 다르다' · push 0 번 · 로컬 회수 ref 그대로" eval 'psh_stop "①" && has "⛔ 로컬 회수 커밋의 회수 폴더 다이제스트가 DG (§4 끝 줄) 와 다르다" && [ -n "$(cref)" ]'; }
p02b() { mk_case p02b wt; put_job; run_fet4 "$FET"; local l; l=$(fet_line); run_psh "" DG="${l#* }x"
  chk "p02b 음성 (DG 꼴 — 65 자) — ① 멈춤 'DG 가 64 자 16 진이 아니다'" eval 'psh_stop "①" && has "DG 가 64 자 16 진이 아니다"'; }
p02c() { mk_case p02c wt; put_job; run_fet4 "$FET"; run_psh "" ID=20261216_093001
  chk "p02c 음성 (ID 가 다른 런 — 그 이름의 로컬 회수 ref 없음) — ① 멈춤 '로컬 회수 ref … 가 없다'" eval 'psh_stop "①" && has "⛔ 로컬 회수 ref refs/gbthv1/collect/20261216_093001 가 없다"'; }
p03() { mk_case p03 wt; put_job; run_fet4 "$FET"; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref -d "refs/gbthv1/collect/$JID"; run_psh ""
  chk "p03 음성 (로컬 회수 ref 없음 — 지워짐) — ① 멈춤 · push 0 번" eval 'psh_stop "①" && has "⛔ 로컬 회수 ref refs/gbthv1/collect/$JID 가 없다"'; }
p04() { mk_case p04 wt; put_job; run_fet4 "$FET"; push_origin pre o_dst; local O0; O0=$(origin_sha); run_psh ""
  chk "p04 음성 (§4 뒤 origin 에 목적 폴더가 생김 (다른 내용)) — ③ 멈춤 '이미 있다 (다른 내용)' · push 0 번 · origin 그대로" eval 'psh_stop "③" && has "⛔ origin $BR 에 $DSTR 가 이미 있다 (다른 내용)" && [ "$(origin_sha)" = "$O0" ]'; }
p04b() { mk_case p04b wt; put_job; run_fet4 "$FET"; local R; R=$(cref); run_psh ""; "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" update-ref "refs/gbthv1/collect/$JID" "$R"; run_psh ""
  chk "p04b 음성 (올린 뒤 같은 push 블록을 다시 — origin 에 같은 내용) — ③ 멈춤 '이미 있다 (같은 다이제스트 — 이미 올라간 것)' · push 0 번 (두 번 안 올린다)" eval 'psh_stop "③" && has "⛔ origin $BR 에 $DSTR 가 이미 있다 (같은 다이제스트 — 이미 올라간 것)"'; }
p05() { mk_case p05 wt; put_job; run_fet4 "$FET"; local R; R=$(cref); push_origin adv o_adv; local U; U=$(origin_sha); run_psh ""; local N; N=$(origin_sha)
  chk "p05 양성 (§4 뒤 origin 이 앞섬 — litdb 세션 꼴) — 그 끝 위에 커밋 하나를 다시 · 같은 다이제스트 · 같은 회수 폴더 트리 · 부모 = 앞선 끝 · 회수 폴더만 더함 · push 한 번 · 로컬 회수 ref 지움" eval '[ "$LAST_RC" = 0 ] && [ "$N" != "$R" ] &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "$N^")" = "$U" ] && [ "$(dgof "$N")" = "$(dgof "$R")" ] && [ "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "$N:$DSTR")" = "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" rev-parse "$R:$DSTR")" ] &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" diff-tree --no-commit-id --name-only -r "$U" "$N" | grep -vc "^$DSTR/")" = 0 ] && has "  origin 이 앞섰다 (${BASE:0:12} → ${U:0:12})" && verify_pushed 2 && grep -qx adv "$CUR/verify/kb/open_items.md"'; }
p05b() { mk_case p05b wt; put_job; run_fet4 "$FET"; push_origin adv o_adv; run_psh "" GIT_AUTHOR_NAME=inherited GIT_AUTHOR_EMAIL=inherited@example.invalid GIT_COMMITTER_NAME=inherited GIT_COMMITTER_EMAIL=inherited@example.invalid
  chk "p05b 양성 (origin 이 앞섬 + 셸이 GIT_AUTHOR_* · GIT_COMMITTER_* 를 물려받음) — 다시 만든 커밋도 이름 gbthv1 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed 2'; }
p06() { mk_case p06 wt; put_job; run_fet4 "$FET"; local R0; R0=$(G -C "$CUR/home/Yonghoon-DEM-DFT" commit-tree "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" rev-parse "$BASE^{tree}")" -m rewritten) &&
    "$GITR" -c push.negotiate=false -C "$CUR/home/Yonghoon-DEM-DFT" push -q -f origin "$R0:refs/heads/$BR" || { chk "p06 준비 오류" false; return; }; run_psh ""
  chk "p06 음성 (§4 뒤 가지가 다시 쓰임 — origin 끝이 받은 판을 안 품음) — ③ 멈춤 '가지가 다시 쓰였다' · push 0 번" eval 'psh_stop "③" && has "⛔ origin $BR 끝이 로컬 회수 커밋의 부모 (§4 때 받은 판) 를 안 품는다"'; }
p07() { mk_case p07 wt; put_job; run_fet4 "$FET"; run_psh "$PRE"$'\n'"set -f"$'\n'"shopt -s failglob nullglob"$'\n'
  chk "p07 양성 (push 블록을 붙여 넣는 셸이 IFS=\$'\\n\\t' · set -f · failglob · nullglob) — push" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
p09() { chk "p09 구조 (GV) — push 블록 네 단계: ① 로컬 회수 ref · 다이제스트 → ② 마지막 문 · 글자 그대로 검사 (RX) · 기록 보기 · 확인 글자 → ③ 받기 (lease 값) · 회수 폴더 없음 · 가지 안 다시 씀 · 카드 · 다시 만들기 (read-tree --prefix · write-tree · commit-tree) → ④ 보낼 곳 (바로 앞 줄) · push 하나 · 원격 끝 다시 읽기 · 로컬 회수 ref 지우기 · VOID · SJ 없음 (§4 몫)" eval '
  [ "$(grep -c "^ && echo \"== " <<< "$PSH0")" = 4 ] && grep -qF "GIT_INDEX_FILE=\$TP/idx git -C \"\$W\" read-tree --prefix=\"\$DST/\" \"\$SB\"" <<< "$PSH0" && grep -qF "commit-tree \"\$T2\" -p \"\$U\" -m \"\$M1\" -m \"\$M2\" -m \"\$M3\"" <<< "$PSH0" &&
  [ "$(grep -o "M1=\"[^\"]*\" && M2=\"[^\"]*\" && M3=\"[^\"]*\"" <<< "$PSH0")" = "$(grep -o "M1=\"[^\"]*\" && M2=\"[^\"]*\" && M3=\"[^\"]*\"" <<< "$FET0")" ] && ! grep -qE "^(VOID|SJ)=" <<< "$PSH0" &&
  [ "$(pord <<< "$PSH0")" = "== ①|== ②|gv|MS|RX|view|read -r A|== ③|fetch -q origin|CR|read-tree --prefix|== ④|ours|--force-with-lease=|" ] &&
  [ "$(grep -nF " && { ours \"\$W\" && ours \"\$W\" --push || { " <<< "$PSH0" | cut -d: -f1)" = "$(( $(wc -l <<< "$PSH0") - 1 ))" ]'; }
pord() {  # push 블록 글에서 단계 줄 · 문 · 조회 · 글자 그대로 검사 · 보기 · 확인 글자 · 받기 · 카드 · 다시 만들기 · 보낼 곳 · push 의 차례 (한 줄에 하나)
  "$PY3" -I -c '
import sys
K = [("== ①", "== ①"), ("== ②", "== ②"), ("== ③", "== ③"), ("== ④", "== ④"), ("{ gv \"$R\" \"$TP\" || {", "gv"), ("{ MS=; AC=$(id -un", "MS"), ("python3 -I -c \"$RX\" scan \"${PV[@]}\" \"$TP/c\" || {", "RX"),
     ("{ cat \"$TP/view\" || {", "view"), ("read -r A", "read -r A"), ("fetch -q origin", "fetch -q origin"), ("python3 -I -c \"$CR\"", "CR"), ("read-tree --prefix", "read-tree --prefix"),
     ("{ ours \"$W\" && ours \"$W\" --push || {", "ours"), ("--force-with-lease=", "--force-with-lease=")]
sys.stdin.reconfigure(encoding="utf-8"); sys.stdout.reconfigure(encoding="utf-8")
print("".join(n + "|" for l in sys.stdin if l.startswith(" && ") for t, n in K if t in l and (not t.startswith("== ") or l.startswith(" && echo \"" + t))), end="")'; }
# §5 — 카드 V1_기록_봉인 두 칸을 직접 (Codex GT P1-4 · J/judge registered_elsewhere · same_id_wrong_sha · prereg_only)
j40() { mk_case j40; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "$V1N" "$V1S" "extra=시험_다른_칸=$JSHA" && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m registered_elsewhere || { chk "j40 준비 오류" false; return; }
  local OLDOK=0; "$GITR" -C "$C" grep -qF "$JSHA" HEAD -- "$CARD" && "$GITR" -C "$C" grep -qF "$JSHA" HEAD -- kb/open_items.md && OLDOK=1
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40 음성 (registered_elsewhere — 카드 쌍은 진짜 V1 런 · 이 해시는 카드의 다른 칸과 open_items 에 · 옛 git grep 은 통과하는 꼴) — ② 멈춤 '런 · 봉인_sha256' · v1-judge 안 부름" eval '[ "$OLDOK" = 1 ] && jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (런 · 봉인_sha256)" && [ "$(jcalls)" = 0 ]'; }
j40b() { mk_case j40b; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "gbthv1_$JID" "$(printf '%064d' 5)" "extra=시험_다른_칸=$JSHA" && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m same_id_wrong_sha || { chk "j40b 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40b 음성 (same_id_wrong_sha — 카드 런 = 이 런 · 봉인_sha256 은 다른 값 · 이 해시는 다른 칸과 open_items 에) — ② 멈춤 '봉인_sha256' · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (봉인_sha256)" && [ "$(jcalls)" = 0 ]'; }
j40c() { mk_case j40c; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m prereg_only || { chk "j40c 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40c 음성 (prereg_only — 카드 쌍은 진짜 V1 런 그대로 · 이 해시는 open_items 에만) — ② 멈춤 '런 · 봉인_sha256'" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (런 · 봉인_sha256)" && [ "$(jcalls)" = 0 ]'; }
j40d() { mk_case j40d; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "gbthv1_$JID" "$JSHA" dup && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m dup || { chk "j40d 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40d 음성 (카드에 V1_기록_봉인 키 둘 — 둘 다 맞는 쌍) — ② 멈춤 '못 읽었다'" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError" && [ "$(jcalls)" = 0 ]'; }
j40e() { mk_case j40e; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "gbthv1_$JID" "$JSHA" runint && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m runint || { chk "j40e 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40e 음성 (카드 V1_기록_봉인 의 런 이 글이 아님) — ② 멈춤" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError" && [ "$(jcalls)" = 0 ]'; }
j40g() { mk_case j40g; mk_cloud both; mk_judge_stub; local C=$CUR/cloud
  "$PY3" -I - "$C/$CARD" <<'PY' || { chk "j40g 준비 오류" false; return; }
import json, sys
p = sys.argv[1]; s = open(p, encoding="utf-8").read()
d = json.loads(s); k, = [x for x in d if x.startswith("V1_기록_봉인")]
a = json.dumps(k, ensure_ascii=False) + ":"
assert s.count(a) == 1
open(p, "w", encoding="utf-8").write(s.replace(a, a + ' {"런": "gbthv1_20000101_000000", "봉인_sha256": "' + "0" * 64 + '"}, ' + a, 1))
PY
  "$GITR" -C "$C" add -A && G -C "$C" commit -q -m dupkey; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40g 음성 (카드 JSON 에 같은 V1_기록_봉인 키가 두 번 — 앞 = 딴 쌍 · 뒤 = 맞는 쌍 · json 은 뒤를 읽는다) — ② 멈춤 '못 읽었다' · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 을 못 읽었다 (ValueError" && [ "$(jcalls)" = 0 ]'; }
j40f() { mk_case j40f; mk_cloud card_wt; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40f 음성 (카드 쌍은 작업 트리에만 · open_items 는 커밋 — HEAD 의 카드를 읽는다) — ② 멈춤 · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다" && [ "$(jcalls)" = 0 ]'; }
# V1 회수 가능 (GU) — 진짜 V1 런 (카드 V1_기록_봉인 의 이름 · 봉인 sha256 · V1 을 낸 §2 c382d2de11c1db4e 판 · 실행기 e26c1da7…) 꼴: 대역 봉인 (가짜 sha256sum 이 그 글을 표준 입력으로 받으면 카드의 V1 봉인 sha256) ·
#   지금 판 카드 = 진짜 쌍 → 새 §4 (마지막 문 · 로컬 커밋) → push 블록 → 새 §5 (그 판의 PIN_CODE · 카드 두 칸 · 가짜 v1-judge) / 같은 이름 · 다른 봉인이면 §4 ② 멈춤
V1ID=${V1N#gbthv1_}
o_now_real() { cp "$DOC" "$1/$DOCREL" && set_pair "$1" "$V1N" "$V1S"; }
f93v1() {  # f93v1 <사례 이름> <seal | mismatch>
  local id=$1 X jd
  V1C=$(v1doc) || { mk_case "$id"; chk "$id 준비 오류 — 이 클론 히스토리에 V1 을 낸 §2 (지문 c382d2de11c1db4e) 문서가 없다" false; return; }
  mk_case "$id" wt
  push_origin "run commit (V1 §2)" o_sec2_v1 || { chk "$id 준비 오류 (실행 판)" false; return; }; X=$(origin_sha)
  push_origin "now (current doc · real V1 pair)" o_now_real || { chk "$id 준비 오류 (지금 판)" false; return; }
  put_job "$V1ID"; jd=$(jdir "$V1ID")
  sed -i "s/gbthv1_$JID/gbthv1_$V1ID/g" "$jd"/*.txt "$jd"/*.log "$jd/out/v1_uma_energies.json" "$jd/out/progress.txt" "$jd/out/progress.json" && sed -i "s/^commit [0-9a-f]\{40\} · /commit $X · /" "$jd/node.txt" || { chk "$id 준비 오류 (런 폴더)" false; return; }
  if [ "$2" = seal ]; then cp "$jd/out/v1_uma_energies.json" "$CUR/mock/v1_standin"; printf '%s  v1_uma_energies.json\n' "$V1S" > "$jd/out/v1_uma_energies.json.sha256"; sed -i "s/^sealed_sha256=.*/sealed_sha256=$V1S/" "$jd/out/progress.txt"
  else local h; h=$(sha256sum < "$jd/out/v1_uma_energies.json" | cut -c1-64); printf '%s  v1_uma_energies.json\n' "$h" > "$jd/out/v1_uma_energies.json.sha256"; sed -i "s/^sealed_sha256=.*/sealed_sha256=$h/" "$jd/out/progress.txt"; fi
  if [ "$2" = mismatch ]; then BASE=$(origin_sha); run_fet4 "$FET"
    chk "$id 음성 (V1 이름 그대로 · 봉인이 카드 V1_기록_봉인 의 봉인_sha256 이 아님 — U4 · 실행 판 = V1 을 낸 §2 판) — §4 ② 멈춤 '봉인_sha256' · 커밋 · ref · push 없음" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (봉인_sha256)" && [ -z "$(cref "$V1ID")" ]'
    return; fi
  run_fet "$FET"
  chk "$id 양성 (V1 회수 — 이름 $V1N · 봉인 sha256 = 카드 V1_기록_봉인 (대역 봉인) · 실행 판 = V1 을 낸 §2 c382d2de11c1db4e 판 (${V1C:0:9}) · 실행기 ${RUN_SHA:0:16}) — 새 §4 마지막 문 · 로컬 커밋 → push 블록 → push · 커밋 셋 (실행 판 · 지금 판 · 회수)" eval '[ "$LAST_RC" = 0 ] &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" show "$X:$DOCREL" | fp2)" = c382d2de11c1db4e ] && has "→ push 블록 (§4-1) 앞에: ID=$V1ID DG=" && verify_pushed 3 "" "$jd"'
  rm -rf "$CUR/cloud"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$CUR/cloud" && rec_sha "$CUR/cloud" "$V1S" both "$V1ID" || { chk "$id 준비 오류 (클라우드)" false; return; }
  mk_judge_stub; run_cloud "$JUD" ID="$V1ID" SHA="$V1S" MOCK_JR=0
  chk "$id 판정 (새 §5 — 카드 V1_기록_봉인 두 칸 = 이 런 · 이 봉인 · 실행 판의 PIN_CODE · 코드로 판정 사본 · 가짜 v1-judge) — 판정 끝 · v1-judge 한 번 · --sha256 = 카드 봉인 · 실행 당시 핀 둘" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] &&
    grep -qF -- "--sha256 $V1S --driver_sha256 $DRV_SHA --ckpt_sha256 $CK" "$CUR/mock/judge_calls" && judge_from_sc "db/raw/dem_req03_gb_theta_v1_kgy_$V1ID"'; }
f93c() { f93v1 f93c seal; }
f93d() { f93v1 f93d mismatch; }
# ───────────────────────────── GV (GU 처분표 · 사용자 12-22 '모두 권고대로 진행') — 회수 검사 계약: 마지막 문 (정한 이름 · 글자 · JSON · RAW) · 기록 보기 · 확인 여덟 글자 ·
#   카드 재확인 · lease (§4-1) · 옛 §4 로 만든 로컬 커밋 · F12 (RAW 하나씩) · F13 (물려받은 GIT_*) · F14 (noclobber) · F15 (nocasematch) · F17 (카드 status) · F18 (UTF-8 아닌 바이트)
# x04 — 마지막 문 (GV) 단위: 작은 저장소에 회수 폴더 꼴 커밋을 만들고 블록 글의 GV 를 바로 부른다 (§4 를 거치면 이름 · RAW 가 늘 맞아서 못 보는 갈래까지)
x04() {
  local GV="" NMR="" VWR="" R=$T/x04 D=db/raw/x o rc miss="" c n
  eval "$(sed -n "/^GV='/,/'\$/p" <<< "$FET")"; eval "$(grep '^NMR=' <<< "$FET")"; eval "$(grep -F ' && gv() { ' <<< "$FET" | sed 's/^ && gv()/gvb()/; s/ \\$//')"   # gvb = 블록의 gv() 그대로 (W · DST 만 이 저장소)
  rm -rf "$R" "$R.out"; "$GITR" init -q "$R"; mkdir "$R.out"
  mkc() {  # mkc <셸 글 ($d = 회수 폴더 · RAW 를 다시 만들기 전)> [RAW 뒤 셸 글] — 바탕 꼴에서 고친 커밋 → c
    local d=$R/$D; "$GITR" -C "$R" rm -rq --cached . 2>/dev/null; rm -rf "$R/db" "$R/z"; mkdir -p "$d"
    printf 'RC=0\n' > "$d/done.txt"; printf 'a\tb\\c\r진행 ✓\n끝\n' > "$d/run.log"; printf '{"step": 1}\n' > "$d/progress.json"; printf 't,1\n' > "$d/gpumem.csv"
    eval "$1"; ( cd "$d" && for f in $(ls -A | grep -vx RAW_SHA256SUMS); do [ -f "$f" ] && [ ! -L "$f" ] && sha256sum "$f"; done > RAW_SHA256SUMS ); eval "${2:-:}"
    "$GITR" -C "$R" add -Af . && G -C "$R" commit -q --allow-empty -m x && c=$("$GITR" -C "$R" rev-parse HEAD); }
  gv() { local W=$R DST=$D; rm -f "$R.out/view"; o=$(gvb "${1:-$c}" "$R.out" 2>&1); rc=$?; o="$o${o:+$'\n'}$(cat "$R.out/view")"; }
  mkc :; gv
  chk "x04 마지막 문 양성 — 종료 0 · .txt · .log 를 줄마다 '파일:줄' 로 다 (CR · 탭 · 역슬래시는 \\r · \\t · \\\\) · 나머지는 이름만" eval '[ $rc = 0 ] && [ "$o" = "$(printf "%s\n" "== done.txt (1 줄)" "done.txt:1  RC=0" "== run.log (2 줄)" "run.log:1  a\\tb\\\\c\\r진행 ✓" "run.log:2  끝" "== 안 보인 파일 3 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): RAW_SHA256SUMS gpumem.csv progress.json")" ]'
  bad1() {  # bad1 <이름> <줄 글 (여러 줄 가능)> <셸 글> [RAW 뒤 셸 글] — 종료 1 · 머리 · 그 줄뿐 · 내용은 안 찍음
    mkc "$3" "${4:-}"; gv; [ $rc = 1 ] && [ "$o" = "⛔ 회수 폴더가 정한 꼴 밖이다 ($(wc -l <<< "$2") 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)"$'\n'"$(sed 's/^/  /' <<< "$2")" ] || miss="$miss [$1 → $rc · ${o:0:300}]"; }
  local RW="RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)"
  bad1 "글자 ESC" "run.log:3 — 정한 글자 밖 U+001B" 'printf "\033[31mx\033[0m 비밀\n" >> "$d/run.log"'
  bad1 "글자 둘 · 폭 없는 공백 · 결합 글자" "done.txt:2 — 정한 글자 밖 U+0304 U+200B" 'printf "x\xe2\x80\x8by\xcc\x84\n" >> "$d/done.txt"'
  bad1 "글자 NUL" "gpumem.csv:2 — 정한 글자 밖 U+0000" 'printf "a\0b\n" >> "$d/gpumem.csv"'
  bad1 "글자 전각" "progress.json:1 — 정한 글자 밖 U+FF11" 'printf "{\"m\": \"\xef\xbc\x91\"}\n" > "$d/progress.json"'
  bad1 "UTF-8 아님" "run.log:3 — UTF-8 글이 아니다"$'\n'"$RW" 'printf "x \xff y\n" >> "$d/run.log"'
  bad1 "JSON" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"step\": 1\n" > "$d/progress.json"'
  bad1 "JSON (NaN · Codex GV P3)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"e\": NaN}\n" > "$d/progress.json"'
  bad1 "JSON (Infinity)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"e\": [1, Infinity]}\n" > "$d/progress.json"'
  bad1 "JSON (-Infinity)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"e\": -Infinity}\n" > "$d/progress.json"'
  bad1 "JSON 같은 키 두 번 (agy P2-3)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"a\": 1, \"a\": 2}\n" > "$d/progress.json"'
  bad1 "JSON 안쪽 묶음에 같은 키 두 번" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "{\"x\": [{\"k\": 1, \"k\": 1}]}\n" > "$d/progress.json"'
  bad1 "묶음이 아닌 JSON (글 하나)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "\"free text\"\n" > "$d/progress.json"'
  bad1 "묶음이 아닌 JSON (수 하나)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "3\n" > "$d/progress.json"'
  bad1 "묶음이 아닌 JSON (null)" "progress.json — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" 'printf "null\n" > "$d/progress.json"'
  bad1 "이름" "'notes.md' — 정한 파일 이름 · 꼴이 아니다" ':' 'printf "x\n" > "$d/notes.md"'
  bad1 "이름 (꼬리)" "'run.log.1' — 정한 파일 이름 · 꼴이 아니다" ':' 'printf "x\n" > "$d/run.log.1"'
  bad1 "이름 (아래 폴더)" "'sub/run.log' — 정한 파일 이름 · 꼴이 아니다" ':' 'mkdir "$d/sub"; printf "x\n" > "$d/sub/run.log"'
  bad1 "이름 (한글은 ascii 로)" "'\\u3141.txt' — 정한 파일 이름 · 꼴이 아니다" ':' 'printf "x\n" > "$d/ㅁ.txt"'
  bad1 "꼴 (링크)" "'chain.log' — 정한 파일 이름 · 꼴이 아니다" ':' 'ln -s run.log "$d/chain.log"'
  bad1 "꼴 (실행 권한)" "'chain.log' — 정한 파일 이름 · 꼴이 아니다" ':' 'printf "x\n" > "$d/chain.log"; chmod +x "$d/chain.log"'
  bad1 "RAW 한 줄 빠짐" "$RW" : 'sed -i "/run\.log/d" "$d/RAW_SHA256SUMS"'
  bad1 "RAW 줄 겹침 (한 줄 빠진 자리에 다른 줄이 두 번)" "$RW" : 'n=$(sed "/run\.log/d" "$d/RAW_SHA256SUMS"); printf "%s\n%s\n" "$n" "$(head -1 <<< "$n")" > "$d/RAW_SHA256SUMS"'
  bad1 "RAW 같은 줄 하나 더" "$RW" : 'n=$(cat "$d/RAW_SHA256SUMS"); printf "%s\n%s\n" "$n" "$(head -1 <<< "$n")" > "$d/RAW_SHA256SUMS"'
  bad1 "RAW 해시 다름" "$RW" : 'printf "x\n" >> "$d/done.txt"'
  bad1 "RAW 없음" "$RW" : 'rm "$d/RAW_SHA256SUMS"'
  bad1 "보일 로그 없음" "보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다" 'rm "$d/run.log" "$d/done.txt"'
  chk "x04 마지막 문 음성 (종료 1 · 그 한 곳만 · 내용 안 찍음) — 정한 글자 밖 (ESC · 폭 없는 공백 · 결합 글자 · NUL · 전각) · UTF-8 아님 · 못 읽는 JSON · JSON 의 NaN · Infinity · -Infinity · 같은 키 두 번 · 묶음이 아닌 글 · 정한 이름 밖 (꼬리 · 아래 폴더 · 한글) · 링크 · 실행 권한 · RAW (빠짐 · 겹침 · 한 줄 더 · 해시 · 없음) · 보일 로그 없음${miss:+ — 어긋남:$miss}" eval '[ -z "$miss" ]'
  mkc 'printf "{\"note\": \"NaN Infinity\", \"e\": -1.5e3}\n" > "$d/progress.json"'; gv
  chk "x04 마지막 문 양성 (JSON 글 안의 NaN · Infinity 말 · 지수 꼴 수는 그대로 받는다)" eval '[ $rc = 0 ]'
  mkc 'printf "[{\"a\": 1}, {\"a\": {\"a\": 2}}]\n" > "$d/progress.json"'; gv
  chk "x04 마지막 문 양성 (agy P2-3 — 다른 묶음에 있는 같은 키 · 목록은 그대로 받는다)" eval '[ $rc = 0 ]'
  mkc 'for n in $(seq 45); do printf "é\n"; done >> "$d/run.log"'; gv
  chk "x04 마지막 문 음성 (45 곳) — 40 줄까지 찍고 '… +5'" eval '[ $rc = 1 ] && [ "$(wc -l <<< "$o")" = 42 ] && [ "$(head -1 <<< "$o")" = "⛔ 회수 폴더가 정한 꼴 밖이다 (45 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" ] && [ "$(tail -1 <<< "$o")" = "  … +5" ] && ! grep -q é <<< "$o"'
  gv 0123456789abcdef0123456789abcdef01234567
  chk "x04 마지막 문 오류는 종료 2 (그 커밋 없음)" eval '[ $rc = 2 ] && [ "$(tail -1 <<< "$o")" = "⛔ 마지막 문 오류 (CalledProcessError) — push 안 함" ]'
}
f99() { mk_case f99 wt; put_job; echo "caf"$'\xc3\xa9' >> "$(jdir)/run.log"; local n w="" H1; n=$(wc -l < "$(jdir)/run.log" | tr -d ' '); run_fet4 "$FET"
  gate_stop "  run.log:$n — 정한 글자 밖 U+00E9" && w=1; H1=$("$GITR" -C "$CUR/home/work/wt_gbth" rev-parse HEAD); run_fet4 "$FET"
  chk "f99 음성 (GV — 정한 글자 밖 é) — ⑤ 마지막 문에서 멈춤 '파일:줄 · U+00E9' · 로컬 회수 ref 없음 · 커밋은 worktree 에만 · push 0 번 · 다시 붙이면 처음부터 (② 에 안 걸리고 같은 자리)" eval '[ "$w" = 1 ] && [ "$H1" != "$BASE" ] && gate_stop "  run.log:$n — 정한 글자 밖 U+00E9" && ! grep -aqF "caf" "$CUR/out.txt"'; }
p10() { mk_case p10 wt; put_job; run_fet4 "$FET"; local M=$CUR/home/Yonghoon-DEM-DFT R0 R1 T1
  R0=$(cref) && T1=$(export GIT_INDEX_FILE=$CUR/idxp10; "$GITR" -C "$M" read-tree "$R0" && b=$( { "$GITR" -C "$M" cat-file blob "$R0:$DSTR/run.log"; printf 'peer 192.0.\033[31m2.8\033[0m\n'; } | "$GITR" -C "$M" hash-object -w --stdin) && "$GITR" -C "$M" update-index --cacheinfo "100644,$b,$DSTR/run.log" &&
      b=$("$GITR" -C "$M" cat-file blob "$R0:$DSTR/RAW_SHA256SUMS" | sed "s/^[0-9a-f]\{64\}  run\.log\$/$("$GITR" -C "$M" cat-file blob "$b" | sha256sum | cut -c1-64)  run.log/" | "$GITR" -C "$M" hash-object -w --stdin) && "$GITR" -C "$M" update-index --cacheinfo "100644,$b,$DSTR/RAW_SHA256SUMS" && "$GITR" -C "$M" write-tree) &&
    R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$T1" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0" || { chk "p10 준비 오류" false; return; }
  run_psh "" DG="$(dgof "$R1")"
  chk "p10 음성 (GV — 옛 §4 꼴 로컬 커밋: 정한 글자 밖 (ESC) 이 든 기록 · DG 는 맞음) — ② 멈춤 '정한 글자 밖 U+001B' 한 곳 · 기록 · 확인 글자 안 보임 · push 0 번 · 로컬 회수 ref 그대로" eval 'psh_stop "②" && has "정한 꼴 밖이다 (1 곳)" && has " — 정한 글자 밖 U+001B" && ! has "── 위 기록을" && ! has "peer 192" && [ "$(cref)" = "$R1" ] && [ "$(origin_sha)" = "$BASE" ]'; }
p10b() { mk_case p10b wt; put_job; run_fet4 "$FET"
  cat > "$CUR/bin/git" <<E
#!/bin/bash
case " \$* " in *" ls-tree -r -z --full-tree "*) echo "fatal: 가짜 ls-tree 고장" >&2; exit 128;; esac
exec "$GSH" "\$@"
E
  chmod +x "$CUR/bin/git"; run_psh ""
  chk "p10b 음성 (GV — 마지막 문이 오류 종료 2 (git 읽기 고장)) — ② 멈춤 '마지막 문 오류' · 확인 글자 안 보임 · push 0 번" eval 'psh_stop "②" && has "⛔ 마지막 문 오류 (CalledProcessError) — push 안 함" && ! has "── 위 기록을" && [ -n "$(cref)" ]'; }
p11() { mk_case p11 wt; put_job; run_fet4 "$FET"; VTYPE=00000000 run_psh ""; local a=0 b=0; psh_stop "②" && has "⛔ 확인 글자가 아니다 — push 안 함" && a=1
  VTYPE=${VCODE:0:7} run_psh ""; psh_stop "②" && has "⛔ 확인 글자가 아니다 — push 안 함" && b=1
  chk "p11 음성 (GV — 틀린 확인 글자: 다른 여덟 글자 · 맞는 글자의 앞 일곱) — ② 멈춤 · 받기 (③) 전 · push 0 번 · 로컬 회수 ref 그대로" eval '[ "$a$b" = 11 ] && [[ $VCODE =~ ^[0-9a-f]{8}$ ]] && ! has "== ③" && [ -n "$(cref)" ] && [ "$(origin_sha)" = "$BASE" ]'; }
p12() { mk_case p12 wt; put_job; run_fet4 "$FET"; local l f n=0 m=0 R; l=$(fet_line); R=$(cref); PUSH0=$(npush); run_block "$PSH" ID="${l%% *}" DG="${l#* }"
  for f in $("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" ls-tree --name-only "$R" "$DSTR/" | sed 's|.*/||' | grep -E '\.(log|txt)$'); do n=$((n+1)); m=$((m + $("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" cat-file blob "$R:$DSTR/$f" | wc -l)))
    [ "$(grep -acE "^${f//./\\.}:[0-9]+  " "$CUR/out.txt")" = "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" cat-file blob "$R:$DSTR/$f" | wc -l)" ] || m=-9999; done
  chk "p12 음성 (GV — 빈 입력 (EOF)) — 기록 글 ($n 파일 · $m 줄) 을 하나도 안 빼고 '파일:줄' 로 보인 뒤 ② 멈춤 '확인 글자가 아니다' · 봉인 · JSON · 표는 이름만 · push 0 번" eval 'psh_stop "②" && has "⛔ 확인 글자가 아니다 — push 안 함" && [ "$n" -ge 7 ] && [ "$m" -gt 20 ] &&
    grep -aq "^== 안 보인 파일 6 개 .*: RAW_SHA256SUMS gpu_ours.csv gpumem.csv progress.json v1_uma_energies.json v1_uma_energies.json.sha256$" "$CUR/out.txt" && ! grep -aqF "E_eV" "$CUR/out.txt" && ! grep -aqE "[0-9]\.[0-9]{5,}" "$CUR/out.txt" && [ -n "$(cref)" ]'; }
p13() { mk_case p13 wt; put_job; run_fet4 "$FET"; VPRE='\n\n  \t \n\r\n' run_psh ""
  chk "p13 양성 (GV — 빈 줄 · 빈칸 · 탭 · CR 뒤에 맞는 글자 (붙여넣기에 딸려 온 줄)) — 빈 줄은 넘기고 push 한 번" eval '[ "$LAST_RC" = 0 ] && verify_pushed'; }
p14() { mk_case p14 wt; put_job; run_fet4 "$FET"; reg_v1 "$JID" "$(printf '%064d' 5)"; run_psh ""
  chk "p14 음성 (GV · F11 — §4 뒤 origin 끝의 카드 쌍이 다른 봉인으로 바뀜) — ③ 멈춤 '봉인_sha256' · push 0 번 · 로컬 회수 ref 그대로" eval 'psh_stop "③" && has "⛔ 카드 V1_기록_봉인 과 다르다 (봉인_sha256)" && has "⛔ origin $BR 끝의 카드 V1_기록_봉인 이 이 런 · 이 봉인이 아니다 — push 안 함" && [ -n "$(cref)" ]'; }
p14b() { mk_case p14b wt; put_job; run_fet4 "$FET"; reg_v1 "$JID" "$TSHA" status=withdrawn; run_psh ""
  chk "p14b 음성 (GV · F17 — §4 뒤 origin 끝의 카드 쌍은 그대로 · status 가 active 아님) — ③ 멈춤 'status' · push 0 번" eval 'psh_stop "③" && has "⛔ 카드 V1_기록_봉인 과 다르다 (status)" && [ -n "$(cref)" ]'; }
f95g() { mk_case f95g wt; put_job; reg_v1 "$JID" "$TSHA" status=withdrawn; run_fet4 "$FET"
  chk "f95g 음성 (GV · F17 — 카드 쌍은 맞음 · status 가 active 아님) — §4 ② 멈춤 'status' · ref 없음" eval 'fet_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (status)" && [ -z "$(cref)" ]'; }
p15() { mk_case p15 wt; put_job; run_fet4 "$FET"; mk_git_hook push '"$GITR" --git-dir='"$CUR"'/origin.git update-ref refs/heads/'"$BR"' "$("$GITR" --git-dir='"$CUR"'/origin.git rev-parse refs/heads/'"$BR"'^)"'; run_psh ""
  chk "p15 음성 (GV · lease — 받은 뒤 push 전에 origin 끝이 뒤로 감 · lease 없는 push 는 빨리감기라 받아들여지는 꼴) — ④ 에서 push 거부 (stale info) · push 0 번 · 로컬 회수 ref 그대로 · '✅ 올렸다' 없음" eval '[ "$LAST_RC" -ne 0 ] && last_stage "④" && has "stale info" && has "⛔ 멈췄다" && ! has "✅ 올렸다" && [ "$(psh_pushed)" = 0 ] && [ -n "$(cref)" ] && [ "$(origin_sha)" = "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "$BASE^")" ] && no_fetch_refs && no_srx_warn'; }
OLDC=39c993af3   # 옛 §4 (서식 목록 판) 가 든 문서 커밋 — 이 기계 회수용으로 이미 건넨 블록
old_fet() { "$GITR" -C "$REPO" show "$OLDC:$DOCREL" 2>/dev/null | awk -v h='## 4. 회수 블록' 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}'; }
p16() { mk_case p16 wt; put_job; local O4 R U R9; O4=$(old_fet); [ "$(printf '%s\n' "$O4" | sha256sum | cut -c1-16)" = 2f4e2bc8dea73e93 ] || { chk "p16 준비 오류 — 이 클론 히스토리에 옛 §4 (커밋 $OLDC) 가 없다 (얕은 클론이면 fetch --deepen)" false; return; }
  run_fet4 "$(with_void "$O4" "")"; R=$(cref); local a=0; [ "$LAST_RC" = 0 ] && no_push4 && has "  서식 목록 — " && [ -n "$R" ] && a=1
  R9=$T/pusher; rm -rf "$R9"; "$GITR" clone -q -b "$BR" "$CUR/origin.git" "$R9" && echo adv >> "$R9/kb/open_items.md" && G -C "$R9" commit -qam "friendly only" && "$GITR" -C "$R9" push -q origin "$BR"; U=$(origin_sha); run_psh ""
  chk "p16 양성 (GV — 옛 §4 (커밋 $OLDC · evac 가지) 로 만든 로컬 회수 커밋 · 그새 friendly 만 앞섬 → 새 push 블록) — 마지막 문 통과 · friendly 끝 위에 같은 회수 폴더로 다시 · push 한 번 · evac 는 그대로" eval '[ "$a" = 1 ] && [ "$U" != "$BASE" ] && [ "$LAST_RC" = 0 ] && verify_pushed 2 && has "  origin 이 앞섰다 (${BASE:0:12} → ${U:0:12})" &&
    [ "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "refs/heads/$SBR")" = "$BASE" ] && [ "$("$GITR" --git-dir="$CUR/origin.git" rev-parse "$BR:$DSTR")" = "$("$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" rev-parse "$R:$DSTR")" ]'; }
mk_find() {  # mk_find <종료> — 회수 ③ 의 파일 목록 find (-printf) 가 마지막 한 줄을 빠뜨리고 그 종료로 끝난다 (GU F12)
  cat > "$CUR/bin/find" <<E
#!/bin/bash
case " \$* " in *" -printf "*) "$(command -v find)" "\$@" | head -n -1; exit $1;; esac
exec "$(command -v find)" "\$@"
E
  chmod +x "$CUR/bin/find"; }
f100() { mk_case f100 wt; put_job; mk_find 1; run_fet4 "$FET"
  chk "f100 음성 (GV · F12 — 파일 목록 find 가 한 줄 빠뜨리고 종료 1) — ③ 멈춤 'RAW_SHA256SUMS …' · 커밋 없음" eval 'fet_stop "③" && has "⛔ RAW_SHA256SUMS 가 사본 파일 다와 하나씩 맞지 않는다" && [ -z "$(cref)" ] && wt_at "$BASE"'; }
f100b() { mk_case f100b wt; put_job; mk_find 0; run_fet4 "$FET"
  chk "f100b 음성 (GV · F12 — find 가 한 줄 빠뜨리고 종료 0 — 줄 수 ≠ 파일 수) — ③ 멈춤" eval 'fet_stop "③" && has "⛔ RAW_SHA256SUMS 가 사본 파일 다와 하나씩 맞지 않는다" && [ -z "$(cref)" ] && wt_at "$BASE"'; }
mk_decoy() {  # 남의 저장소 $CUR/decoy (커밋 하나 · 받는 origin $CUR/decoy_origin.git) → DEC0 · GENV (물려받은 GIT_* · GU F13)
  "$GITR" init -q -b "$BR" "$CUR/decoy" && echo d > "$CUR/decoy/d" && "$GITR" -C "$CUR/decoy" add d && G -C "$CUR/decoy" commit -q -m decoy && "$GITR" clone -q --bare "$CUR/decoy" "$CUR/decoy_origin.git" && "$GITR" -C "$CUR/decoy" remote add origin "$CUR/decoy_origin.git" || return 1
  GENV=(GIT_DIR="$CUR/decoy/.git" GIT_WORK_TREE="$CUR/decoy" GIT_INDEX_FILE="$CUR/decoy_idx" GIT_OBJECT_DIRECTORY="$CUR/decoy/.git/objects" GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=remote.origin.pushurl GIT_CONFIG_VALUE_0="$CUR/decoy_origin.git"); DEC0=$(decoy_state); }
decoy_state() { "$GITR" -C "$CUR/decoy" for-each-ref; "$GITR" --git-dir="$CUR/decoy_origin.git" for-each-ref; "$GITR" -C "$CUR/decoy" status --porcelain; find "$CUR/decoy/.git/objects" -type f | wc -l; [ -e "$CUR/decoy_idx" ] && echo idx; true; }
f101() { mk_case f101 wt; put_job; mk_decoy || { chk "f101 준비 오류" false; return; }; run_fet "$FET" "${GENV[@]}"
  chk "f101 양성 (GV · F13 — 셸이 물려받은 GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE · GIT_OBJECT_DIRECTORY · GIT_CONFIG_* 가 남의 저장소를 가리킴) — §4 · push 블록이 서브셸 첫머리에서 풀고 제 저장소에 push · 남의 저장소 · 그 origin 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(decoy_state)" = "$DEC0" ]'; }
j42() { mk_case j42; mk_cloud both; mk_judge_stub; mk_decoy || { chk "j42 준비 오류" false; return; }; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 "${GENV[@]}"
  chk "j42 양성 (GV · F13 — 판정 셸이 물려받은 GIT_* 가 남의 저장소) — 풀고 이 클론에서 판정 끝 · v1-judge 한 번 · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && [ "$(decoy_state)" = "$DEC0" ]'; }
f101b() { mk_case f101b wt; put_job; run_fet4 'readonly GIT_DIR=/nonexistent'$'\n'"$FET"
  chk "f101b 음성 (GV · F13 — 못 푸는 (readonly) GIT_DIR) — 첫머리에서 멈춤 '못 풀었다' · 단계 줄 없음 · push 안 함" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎)" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && [ -z "$(cref)" ] && [ "$F4_PUSHED" = 0 ]'; }
f101c() { mk_case f101c wt; put_job; mk_decoy || { chk "f101c 준비 오류" false; return; }; run_fet $'IFS=:\n'"$FET" "${GENV[@]}"
  chk "f101c 양성 (GV · F13 + 부른 셸 IFS=: — 첫머리에서 IFS 를 먼저 되돌려야 GIT_* 이름 목록이 갈린다 · bash unset 은 줄바꿈 든 이름 하나를 조용히 넘긴다) — §4 · push 블록 다 제 저장소에 push · 남의 저장소 · 그 origin 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(decoy_state)" = "$DEC0" ]'; }
j42b() { mk_case j42b; mk_cloud both; mk_judge_stub; mk_decoy || { chk "j42b 준비 오류" false; return; }; run_cloud $'IFS=:\n'"$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 "${GENV[@]}"
  chk "j42b 양성 (GV · F13 + 부른 셸 IFS=:) — 풀고 이 클론에서 판정 끝 · v1-judge 한 번 · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && [ "$(decoy_state)" = "$DEC0" ]'; }
f105() {  # 마지막 문을 부를 때만 옛 python 꼴 (LC_ALL=C + UTF-8 모드 없음 — 3.6 처럼 '-c' 의 한글을 못 읽고 print 는 ascii 로 죽는다) 인 가짜 python3
  mk_case f105 wt; put_job; cat > "$CUR/bin/python3" <<E
#!/bin/bash
case "\$*" in *"회수 폴더 마지막 문"*|*"/gv.py"*) echo gv >> "$CUR/mock/pyold"; LC_ALL=C exec "$PY3" -X utf8=0 "\$@";; esac
exec "$PY3" "\$@"
E
  chmod +x "$CUR/bin/python3"; run_fet "$FET"
  chk "f105 양성 (GV — 마지막 문을 LC_ALL=C + UTF-8 모드 없는 python (3.6 꼴) 으로 부름) — §4 한 번 · push 블록 두 번 다 돌고 기록 · 확인 글자까지 정상 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(wc -l < "$CUR/mock/pyold")" = 3 ]'; }
SHO=$'set -C\nset -f\nshopt -s nocasematch failglob nullglob nocaseglob\n'   # 붙여 넣는 셸의 noclobber · noglob · 대소문자 무시 (GU F14 · F15)
f102() { mk_case f102 wt; put_job; run_fet "$SHO$FET"
  chk "f102 양성 (GV · F14 · F15 — 붙여 넣는 셸이 set -C · set -f · nocasematch · failglob · nullglob · nocaseglob) — §4 · push 블록 다 정상 · push" eval '[ "$LAST_RC" = 0 ] && verify_pushed && ! grep -aqi "cannot overwrite" "$CUR/out.txt"'; }
j43() { mk_case j43; mk_cloud both; mk_judge_stub; run_cloud "$SHO$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j43 양성 (GV · F14 · F15 — 판정 셸이 set -C · set -f · nocasematch …) — 판정 끝 · v1-judge 한 번" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && ! grep -aqi "cannot overwrite" "$CUR/out.txt"'; }
p17() { mk_case p17 wt; put_job; run_fet4 "$FET"; local l; l=$(fet_line); run_psh "$SHO" DG="$(tr a-f A-F <<< "${l#* }")"
  chk "p17 음성 (GV · F15 — nocasematch 셸에서 대문자 DG) — ① 첫 검사에서 멈춤 'DG 가 64 자 16 진이 아니다' (대소문자를 가린다)" eval 'psh_stop "①" && has "DG 가 64 자 16 진이 아니다" && ! has "다이제스트가 DG" && [ -n "$(cref)" ]'; }
j44() { mk_case j44; mk_cloud both; mk_judge_stub; run_cloud "$SHO$JUD" ID=$JID SHA="$(tr a-f A-F <<< "$JSHA")"
  chk "j44 음성 (GV · F15 — nocasematch 셸에서 대문자 SHA) — ① 첫 검사에서 멈춤 'SHA 가 64 자 sha256 이 아니다' · v1-judge 안 부름" eval 'jud_stop "①" && has "SHA 가 64 자 sha256 이 아니다" && [ "$(jcalls)" = 0 ]'; }
f104() { mk_case f104 wt; put_job; mk_other rc0; printf 'RC=0\xff WALL_S=46\n' > "$CUR/home/work/runs/$OSEAL/done.txt"; run_block "$FET"
  chk "f104 음성 (GV · F18 — 봉인 없는 다른 폴더의 done.txt 가 RC=0 + UTF-8 아닌 바이트 · C.UTF-8 셸의 grep [^0-9] 은 그 바이트를 못 맞춘다) — ① 멈춤 '봉인 없이 성공 기록'" eval 'fet_stop "①" && has "⛔ 봉인 없이 성공 기록이 남은 gbthv1 폴더가 있다 (~/work/runs/$OSEAL"'; }
j41() { mk_case j41; mk_cloud both "" raw_miss; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j41 음성 (GV · F12 — 회수 커밋의 RAW_SHA256SUMS 에 한 줄이 없음 (node.txt) · sha256sum -c 는 통과) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ RAW_SHA256SUMS 가 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다" && [ "$(jcalls)" = 0 ]'; }
j41b() { mk_case j41b; mk_cloud both "" raw_dup; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA"
  chk "j41b 음성 (GV · F12 — 그 자리에 다른 줄이 두 번 (줄 수는 맞음)) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ RAW_SHA256SUMS 가 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다" && [ "$(jcalls)" = 0 ]'; }
j40h() { mk_case j40h; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "gbthv1_$JID" "$JSHA" status=withdrawn && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m withdrawn || { chk "j40h 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40h 음성 (GV · F17 — 카드 쌍은 맞음 · status 가 active 아님) — ② 멈춤 'status' · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (status)" && [ "$(jcalls)" = 0 ]'; }
j40i() { mk_case j40i; mk_cloud none; mk_judge_stub; local C=$CUR/cloud
  set_pair "$C" "gbthv1_$JID" "$JSHA" status=active && printf -- '- θ V1 봉인 sha256 %s (시험)\n' "$JSHA" >> "$C/kb/open_items.md" && "$GITR" -C "$C" add -A && G -C "$C" commit -q -m active || { chk "j40i 준비 오류" false; return; }
  run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j40i 양성 (GV · F17 — status = active 를 적은 카드) — 판정 끝" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ]'; }
# ───────────────────────────── Codex GV 회신 (12-22) — push 블록: P0-1 보낼 곳 · 올린 뒤 원격 끝 다시 읽기 · P2-3 정리는 따로 · P1-1 push 직전 글자 그대로 검사 · P1-2 다 보여 줬을 때만 여덟 글자 /
#   판정 블록: P1-3 origin 끝의 카드 · 회수 폴더도 · P2-2 해시 없는 줄
mcfg() { "$GITR" -C "$CUR/home/Yonghoon-DEM-DFT" config "$@"; }   # 메인 클론 (worktree 가 같이 쓰는) 의 원격 설정
pdest() {  # pdest <사례> <설명> <원격 설정을 바꾸는 셸 글> — ④ 에서 '우리 GitHub 저장소 하나로 안 읽힌다' 로 멈춤 · 두 저장소 다 그대로 · 화면에 주소 없음 · 로컬 회수 ref 그대로
  mk_case "$1" wt; put_job; run_fet4 "$FET"; local O0 OTH; cp -r "$CUR/origin.git" "$CUR/other.git"; O0=$(origin_sha); OTH=$("$GITR" --git-dir="$CUR/other.git" for-each-ref)
  eval "$3" || { chk "$1 준비 오류" false; return; }; run_psh ""
  chk "$1 음성 (Codex GV P0-1 — $2) — ④ 멈춤 '보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다' · 두 저장소 다 그대로 · 화면에 주소 없음 · 로컬 회수 ref 그대로" eval 'psh_stop "④" && has "⛔ 보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다" &&
    [ "$(origin_sha)" = "$O0" ] && [ -n "$OTH" ] && [ "$("$GITR" --git-dir="$CUR/other.git" for-each-ref)" = "$OTH" ] && ! grep -aqiE "other\.git|origin\.git|github\.com" "$CUR/out.txt" && [ -n "$(cref)" ]'; }
p18() { pdest p18 "보내는 주소 (pushurl) 가 다른 저장소 — 받는 주소는 그대로" 'mcfg remote.origin.pushurl "$CUR/other.git"'; }
p18b() { pdest p18b "보내는 주소 둘 (우리 저장소 + 다른 저장소)" 'mcfg remote.origin.pushurl "$CUR/origin.git" && mcfg --add remote.origin.pushurl "$CUR/other.git"'; }
p18c() { pdest p18c "받는 주소 둘 (둘째 = 다른 저장소 · 보내는 주소는 우리 저장소 하나)" 'mcfg --add remote.origin.url "$CUR/other.git" && mcfg remote.origin.pushurl "$CUR/origin.git"'; }
p18d() { pdest p18d "받는 주소가 다른 저장소 · 보내는 주소는 우리 저장소" 'mcfg remote.origin.url "$CUR/other.git" && mcfg remote.origin.pushurl "$CUR/origin.git"'; }
p18e() { pdest p18e "받는 주소 조회가 종료 2 (글은 맞게 나옴)" 'echo 2 > "$CUR/mock/url_rc_fetch"'; }
p18f() { pdest p18f "보내는 주소 조회가 종료 2 (글은 맞게 나옴)" 'echo 2 > "$CUR/mock/url_rc_push"'; }
p18g() { pdest p18g "진짜 git 의 url.<다른 곳>.insteadOf 가 origin 주소를 바꿈" 'mcfg "url.$CUR/other.git.insteadOf" "$CUR/origin.git"'; }
p18h() { pdest p18h "진짜 git 의 url.<다른 곳>.pushInsteadOf 가 보내는 주소만 바꿈" 'mcfg "url.$CUR/other.git.pushInsteadOf" "$CUR/origin.git"'; }
p18i() { pdest p18i "url 둘 (둘째 = 다른 저장소 · pushurl 없음 — git push 는 둘 다에 보낸다)" 'mcfg --add remote.origin.url "$CUR/other.git"'; }
nopin() { [ "$LAST_RC" = 0 ] && has "⚠ push 는 받아들여졌다" && ! has "✅ 올렸다" && ! has "⛔" && [ "$(cref)" = "$1" ] && "$GITR" --git-dir="$CUR/origin.git" merge-base --is-ancestor "$1" "refs/heads/$BR" && no_fetch_refs && no_srx_warn; }   # nopin <보낸 커밋 = 로컬 회수 커밋> — push 는 받아들여졌는데 원격 끝을 확인 못 함
p19() { mk_case p19 wt; put_job; run_fet4 "$FET"; local R; R=$(cref); echo move > "$CUR/mock/push_after"; run_psh ""
  chk "p19 음성 (Codex GV P0-1 — push 직후 다른 세션이 그 위에 커밋을 올림 → 원격 끝 ≠ 보낸 SHA) — '받아들여졌다 · 확인 못 함' ⚠ · 종료 0 · '✅ 올렸다' · '⛔' 없음 · 로컬 회수 ref 그대로" nopin "$R"
  rm -f "$CUR/mock/push_after"; run_psh ""
  chk "p19 같은 push 블록을 다시 붙이면 ③ 에서 '이미 있다 (같은 다이제스트 …)' 로 멈춤 (두 번 안 올린다)" eval 'psh_stop "③" && has "이미 있다 (같은 다이제스트 — 이미 올라간 것)" && [ "$(cref)" = "$R" ]'; }
p19b() { mk_case p19b wt; put_job; run_fet4 "$FET"; local R; R=$(cref); echo lsr > "$CUR/mock/push_after"; run_psh ""
  chk "p19b 음성 (Codex GV P0-1 — push 뒤 ls-remote 실패) — '받아들여졌다 · 확인 못 함 (못 읽음)' ⚠ · 종료 0 · 로컬 회수 ref 그대로" eval 'nopin "$R" && has "(지금 못 읽음)" && [ "$(psh_pushed)" = 1 ]'; }
p20() { mk_case p20 wt; put_job; run_fet4 "$FET"; local R; R=$(cref); : > "$CUR/home/Yonghoon-DEM-DFT/.git/refs/gbthv1/collect/$JID.lock"; run_psh ""
  chk "p20 음성 (Codex GV P2-3 — 원격 끝 확인 뒤 로컬 회수 ref 를 못 지움 (진짜 git · 잠금 파일)) — '✅ 올렸다' + ⚠ 따로 · 종료 0 · '⛔ 멈췄다' 없음 · ref 그대로 · 화면에 홈 경로 없음" eval '[ "$LAST_RC" = 0 ] && has "✅ 올렸다 — ${R:0:12}" &&
    has "⚠ 로컬 회수 ref (refs/gbthv1/collect/$JID) 만 못 지웠다" && ! has "⛔" && [ "$(cref)" = "$R" ] && [ "$(origin_sha)" = "$R" ] && [ "$(psh_pushed)" = 1 ] && ! has "$CUR/home"'; }
tamp() {  # tamp <회수 폴더 파일> <글> [whole] — 로컬 회수 커밋의 그 파일 끝에 한 줄을 더한 (whole = 내용을 통째로 바꾼) 같은 꼴 커밋으로 ref 를 옮긴다 → R1 (RAW_SHA256SUMS 줄 · 이름 · 메시지 · 부모가 다 맞아 마지막 문은 통과하는 꼴 — 사람이 그 DG 를 붙임)
  local M=$CUR/home/Yonghoon-DEM-DFT R0 T1
  R0=$(cref) && T1=$(export GIT_INDEX_FILE=$CUR/idxt; "$GITR" -C "$M" read-tree "$R0" &&
      b=$( { [ "${3:-}" = whole ] || "$GITR" -C "$M" cat-file blob "$R0:$DSTR/$1"; printf '%s\n' "$2"; } | "$GITR" -C "$M" hash-object -w --stdin) && "$GITR" -C "$M" update-index --cacheinfo "100644,$b,$DSTR/$1" &&
      b=$("$GITR" -C "$M" cat-file blob "$R0:$DSTR/RAW_SHA256SUMS" | awk -v n="$1" -v h="$("$GITR" -C "$M" cat-file blob "$b" | sha256sum | cut -c1-64)" 'substr($0, 67) == n { print h "  " n; next } { print }' | "$GITR" -C "$M" hash-object -w --stdin) &&
      "$GITR" -C "$M" update-index --cacheinfo "100644,$b,$DSTR/RAW_SHA256SUMS" && "$GITR" -C "$M" write-tree) &&
    R1=$("${GBN[@]}" "$GITR" -C "$M" commit-tree "$T1" -p "$R0^" -m "$("$GITR" -C "$M" log -1 --format=%B "$R0")") && "$GITR" -C "$M" update-ref "refs/gbthv1/collect/$JID" "$R1" "$R0"; }
noview() { ! has "── 위 기록을" && ! grep -aqE '^(run|chain)\.log:[0-9]+  ' "$CUR/out.txt" && [ -n "$(cref)" ]; }   # 기록 글도 확인 글자도 안 보임 · 로컬 회수 ref 는 있다
plit() {  # plit <사례> <설명> <걸린 줄> <파일> <글> [whole] — push 직전 글자 그대로 검사에 걸림 · 걸린 글은 화면에 없음
  mk_case "$1" wt; put_job; run_fet4 "$FET"; local hl=$3 tx=$5; tamp "$4" "$5" "${6:-}" || { chk "$1 준비 오류" false; return; }; run_psh "" DG="$(dgof "$R1")"
  chk "$1 음성 (Codex GV P1-1 — $2 · 회수 뒤 바뀐 커밋 + 그 커밋의 DG) — ② 멈춤 '$3' · 기록 · 확인 글자 · 걸린 글 안 보임 · push 0 번" eval 'psh_stop "②" && has "$hl" && has "⛔ 글자 그대로 검사를 통과 못 했다" && noview && ! has "$tx" && [ "$(origin_sha)" = "$BASE" ]'; }
p21() { plit p21 "안 보이는 gpumem.csv 에 IPv4" "⛔ IP 주소 남음 (gpumem.csv)" gpumem.csv "peer 192.0.2.17 up"; }
p21b() { plit p21b "안 보이는 gpu_ours.csv 에 IPv6" "⛔ IP 주소 남음 (gpu_ours.csv)" gpu_ours.csv "peer 2001:db8::17 up"; }
p21c() { plit p21c "안 보이는 progress.json 에 홈 경로" "⛔ 홈 경로 남음 (progress.json)" progress.json "{\"p\": \"$CUR/home/work/x\"}" whole; }
p21d() { plit p21d "안 보이는 gpumem.csv 에 계정 이름" "⛔ 계정 이름 남음 (gpumem.csv)" gpumem.csv "owner=${TUSER}_grp"; }
p21e() { plit p21e "안 보이는 gpu_ours.csv 에 호스트 이름 (대소문자 다름)" "⛔ 호스트 이름 남음 (gpu_ours.csv)" gpu_ours.csv "on SYNTH-Node-07"; }
p21f() { plit p21f "안 보이는 progress.json 에 \\u 로 쓴 IPv4 (JSON 을 풀어야 보인다)" "⛔ IP 주소 남음 (progress.json)" progress.json '{"peer": "192\u002e0\u002e2\u002e17"}' whole; }
p21g() { mk_case p21g wt; put_job; run_fet4 "$FET"; mk_py_scan_fail dir; run_psh ""
  chk "p21g 음성 (Codex GV P1-1 — 글자 그대로 검사가 오류 종료 2) — ② 멈춤 (오류를 '없음' 으로 안 읽는다) · 기록 · 확인 글자 안 보임 · push 0 번" eval 'psh_stop "②" && has "⛔ 가림 · 누출 검사 오류 (가짜)" && has "⛔ 글자 그대로 검사를 통과 못 했다" && noview'; }
mk_cat_view() {  # mk_cat_view <줄 수> — 보기 파일 (…/view) 을 찍는 cat 이 그 줄 수만 찍고 종료 1 (화면이 끊긴 꼴) · 그 밖은 진짜 cat
  cat > "$CUR/bin/cat" <<E
#!/bin/bash
[ \$# = 1 ] && case \$1 in */view) head -n $1 "\$1"; echo "cat: 가짜 쓰기 오류" >&2; exit 1;; esac
exec "$(command -v cat)" "\$@"
E
  chmod +x "$CUR/bin/cat"; }
p22() { mk_case p22 wt; put_job; run_fet4 "$FET"; mk_cat_view 0; run_psh ""
  chk "p22 음성 (Codex GV P1-2 — 기록 보기 (cat) 가 한 줄도 못 찍고 실패) — ② 멈춤 '끝까지 못 보여 줬다' · 확인 글자를 안 낸다 · push 0 번" eval 'psh_stop "②" && has "⛔ 기록을 끝까지 못 보여 줬다" && noview'; }
p22b() { mk_case p22b wt; put_job; run_fet4 "$FET"; mk_cat_view 1; run_psh ""
  chk "p22b 음성 (Codex GV P1-2 — 기록 보기가 한 줄만 찍고 실패) — ② 멈춤 · 한 줄은 찍혔고 확인 글자를 안 낸다" eval 'psh_stop "②" && has "⛔ 기록을 끝까지 못 보여 줬다" && grep -aqE "^== [a-z]+\.(log|txt) \([0-9]+ 줄\)\$" "$CUR/out.txt" && noview'; }
plook() {  # plook <사례> <설명> <까닭 글> <mock 표지…> — 회수 (§4) 뒤 push 블록에서만 조회가 실패
  local id=$1 ds=$2 why=$3 f; shift 3; mk_case "$id" wt; put_job; run_fet4 "$FET"; for f in "$@"; do touch "$CUR/mock/$f"; done; run_psh ""
  chk "$id 음성 (Codex GV P1-1 — $ds) — ② 멈춤 '$why' · 기록 · 확인 글자 안 보임 · push 0 번" eval 'psh_stop "②" && has "⛔ $why" && noview'; }
p23() { plook p23 "계정 이름을 못 읽음 (id 실패)" "글자 그대로 검사에 쓸 것을 못 읽었다: 계정 — push 안 함" id_fail; }
p23b() { plook p23b "호스트 이름을 못 읽음 (hostname · uname 실패)" "글자 그대로 검사에 쓸 것을 못 읽었다: 호스트 — push 안 함" hostname_fail uname_fail; }
p23c() { plook p23c "짧은 호스트 이름을 못 읽음 (hostname -s 실패)" "글자 그대로 검사에 쓸 것을 못 읽었다: 짧은 호스트 — push 안 함" hostname_s_fail; }
p23d() { plook p23d "이 기계 주소를 못 읽음 (hostname -I 실패)" "글자 그대로 검사에 쓸 것을 못 읽었다: 주소 — push 안 함" hostname_I_fail; }
p23e() { plook p23e "이 기계 주소가 빈 줄 (hostname -I)" "글자 그대로 검사에 쓸 것을 못 읽었다: 주소 — push 안 함" hostname_I_empty; }
p23f() { plook p23f "홈 별칭을 못 읽음 (getent 가 계정을 못 찾음)" "홈 경로를 못 읽었다 (HOME · pwd -P · getent passwd)" getent_fail; }
p24() { plook p24 "검사할 파일을 커밋에서 못 꺼냄 (git cat-file 실패)" "커밋에서 파일을 못 꺼냈다" blob_fail; }
p24b() { plook p24b "꺼낸 파일 하나가 사라짐 (git 종료 0 · 파일 수 ≠ 목록)" "커밋에서 파일을 못 꺼냈다" blob_lose; }
j45() { mk_case j45; mk_cloud both; mk_judge_stub; reg_v1 "$JID" "$JSHA" status=withdrawn; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j45 음성 (Codex GV P1-3 — origin 끝에서만 카드 쌍을 철회함 (status) · 이 클론 HEAD 의 카드는 그대로 맞음) — ② 멈춤 'origin … 끝의 카드' · v1-judge 안 부름" eval 'jud_stop "②" && has "⛔ 카드 V1_기록_봉인 과 다르다 (status)" && has "⛔ origin $BR 끝의 카드 V1_기록_봉인" && ! has "⛔ HEAD 의 카드" && [ "$(jcalls)" = 0 ]'; }
o_cdirt() { echo x >> "$1/$DSTR/done.txt" && ( cd "$1/$DSTR" && L=$(awk '{print $2}' RAW_SHA256SUMS) && sha256sum $L > RAW.n && mv RAW.n RAW_SHA256SUMS ); }   # 회수 폴더의 한 파일 + 그 RAW 줄
o_cdrop() { rm -r "$1/$DSTR"; }
j45b() { mk_case j45b; mk_cloud both; mk_judge_stub; push_origin cdirt o_cdirt; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j45b 음성 (Codex GV P1-3 — origin 끝에서만 회수 폴더가 바뀜 (뒤 커밋) · 이 클론 HEAD 는 그대로) — ① 멈춤 'origin … 끝의 회수 폴더가 … 다르다' · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ origin $BR 끝의 회수 폴더가 회수 커밋의 폴더와 다르다" && [ "$(jcalls)" = 0 ]'; }
j45e() { mk_case j45e; mk_cloud both; mk_judge_stub; push_origin cdrop o_cdrop; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j45e 음성 (Codex GV P1-3 — origin 끝에서만 회수 폴더가 지워짐) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ origin $BR 끝의 회수 폴더가 회수 커밋의 폴더와 다르다" && [ "$(jcalls)" = 0 ]'; }
j45c() { mk_case j45c; mk_cloud both "" raw_nodig; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j45c 음성 (Codex GV P2-2 — 회수 커밋의 RAW_SHA256SUMS 한 줄이 이름만 있고 해시가 없음 (node.txt) · 이름 목록은 맞고 --strict 없는 sha256sum -c 는 종료 0) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "⛔ RAW_SHA256SUMS 가 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다" && [ "$(jcalls)" = 0 ]'; }
j45d() { mk_case j45d; mk_cloud both; mk_judge_stub; push_origin adv o_adv; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j45d 양성 (Codex GV P1-3 — origin 끝에 상관없는 커밋이 더 있음 · 카드 쌍 · 회수 폴더는 그대로) — 판정 끝 · v1-judge 한 번" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && [ "$(origin_sha)" != "$("$GITR" -C "$CUR/cloud" rev-parse HEAD)" ]'; }
# ───────────────────────────── agy GV 회신 (12-23 · ⚑보조) — P2-1 물려받은 git 설정 · P2-2 글이 바로 붙은 IPv6 · P2-5 판정이 보는 회수 폴더 (보통 파일 · 링크 · done.txt · progress.txt) · P2-6 서명 설정 · P3-7 판정 표
redir() { printf '[url "%s"]\n\tinsteadOf = %s\n' "$CUR/decoy_origin.git" "$CUR/origin.git" > "$1"; }   # redir <설정 파일> — 우리 origin 주소를 남의 저장소로 바꾸는 git 설정
badcfg() { printf '[bad\nx = \n' > "$1"; }   # badcfg <설정 파일> — git 이 못 읽는 설정 (git rev-parse 가 아무것도 안 찍고 128)
HMSG="⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"
f106() { mk_case f106 wt; put_job; mk_decoy && redir "$CUR/evil.cfg" || { chk "f106 준비 오류" false; return; }; run_fet "$FET" GIT_CONFIG_GLOBAL="$CUR/evil.cfg"
  chk "f106 양성 (agy P2-1 — 부른 셸이 GIT_CONFIG_GLOBAL 로 물려준 설정이 origin 주소를 남의 저장소로 바꿈) — §4 · push 블록이 첫머리에서 풀고 제 저장소에서 받아 제 저장소에 push · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(decoy_state)" = "$DEC0" ]'; }
f106b() { mk_case f106b wt; put_job; mk_decoy && redir "$CUR/evil.cfg" || { chk "f106b 준비 오류" false; return; }; run_fet "$FET" GIT_CONFIG_NOSYSTEM=0 GIT_CONFIG_SYSTEM="$CUR/evil.cfg"
  chk "f106b 양성 (agy P2-1 — 같은 설정을 GIT_CONFIG_SYSTEM 으로) — 제 저장소에 push · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(decoy_state)" = "$DEC0" ]'; }
f106c() { mk_case f106c wt; put_job; mk_decoy && badcfg "$CUR/bad.cfg" || { chk "f106c 준비 오류" false; return; }; run_fet "$FET" "${GENV[@]}" GIT_CONFIG_GLOBAL="$CUR/bad.cfg"
  chk "f106c 양성 (agy P2-1 확장 — 물려받은 설정 파일이 깨져 git 이 GIT_* 이름을 못 찍는 셸 + 남의 저장소를 가리키는 GIT_DIR …) — 설정 변수를 먼저 풀어 이름을 읽고 다 푼다 · 제 저장소에 push · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && verify_pushed && [ "$(decoy_state)" = "$DEC0" ]'; }
f106d() { mk_case f106d wt; put_job; badcfg "$CUR/home/.gitconfig"; run_fet4 "$FET" GIT_CONFIG_GLOBAL="$CUR/home/.gitconfig"
  chk "f106d 음성 (집의 ~/.gitconfig 가 깨져 git 이 안 돎 — GIT_* 이름을 못 읽으면 첫머리에서 멈춘다 · 조용히 안 넘어간다) — 단계 줄 없음 · 로컬 회수 ref 없음 · push 0 번" eval '[ "$LAST_RC" -ne 0 ] && has "$HMSG" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && [ -z "$(cref)" ] && [ "$F4_PUSHED" = 0 ] && wt_at "$BASE"'; }
f107() { mk_case f107 wt; put_job; printf '[commit]\n\tgpgsign = true\n[gpg]\n\tprogram = /bin/false\n[user]\n\tsigningkey = none\n' > "$CUR/home/.gitconfig"; run_fet4 "$FET" GIT_CONFIG_GLOBAL="$CUR/home/.gitconfig"; local r=$LAST_RC
  push_origin adv o_adv; run_psh "" GIT_CONFIG_GLOBAL="$CUR/home/.gitconfig"
  chk "f107 양성 (agy P2-6 — 집의 git 설정이 commit.gpgsign = true · 서명 프로그램은 늘 실패) — §4 커밋이 서명 없이 되고 (안 막힘) push 블록이 앞선 origin 위에 다시 만들어 push" eval '[ "$r" = 0 ] && [ "$LAST_RC" = 0 ] && verify_pushed 2'; }
f66k() { mk_case f66k wt; put_job; echo "peer ip2001:0db8:0000:0000:0000:0000:0000:0001z up" >> "$(jdir)/run.log"; run_block "$FET"
  chk "f66k 음성 (agy P2-2 — 앞뒤에 글자가 바로 붙은 안 줄인 IPv6) — ③ 멈춤 'IP 주소 남음 (run.log)' · 원격 그대로" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (run.log)"'; }
f66m() { mk_case f66m wt; put_job; echo "from 2001:db8::1234cpu 3" >> "$(jdir)/chain.log"; run_block "$FET"
  chk "f66m 음성 (agy P2-2 · P1-1 — 뒤에 16 진 글자로 시작하는 말이 바로 붙은 IPv6) — ③ 멈춤 'IP 주소 남음 (chain.log)'" eval 'fet_stop "③" && has "⛔ IP 주소 남음 (chain.log)"'; }
p21h() { plit p21h "안 보이는 gpumem.csv 에 글자가 바로 붙은 IPv6 (agy P2-2)" "⛔ IP 주소 남음 (gpumem.csv)" gpumem.csv "peer ip2001:0db8:0000:0000:0000:0000:0000:0001 up"; }
p21i() { plit p21i "안 보이는 progress.json 의 글에 말이 바로 붙은 IPv6 (agy P2-2)" "⛔ IP 주소 남음 (progress.json)" progress.json '{"peer": "2001:db8::1234cpu"}' whole; }
p25() { mk_case p25 wt; put_job; run_fet4 "$FET"; local R; R=$(cref); badcfg "$CUR/home/.gitconfig"; run_psh "" GIT_CONFIG_GLOBAL="$CUR/home/.gitconfig"
  chk "p25 음성 (push 블록 — 집의 ~/.gitconfig 가 깨져 git 이 안 돎) — 첫머리에서 멈춤 · 단계 줄 없음 · push 0 번 · 로컬 회수 ref 그대로" eval '[ "$LAST_RC" -ne 0 ] && has "$HMSG" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && [ "$(psh_pushed)" = 0 ] && [ -n "$R" ] && rm "$CUR/home/.gitconfig" && [ "$(cref)" = "$R" ]'; }
p25b() { pdest p25b "집의 ~/.gitconfig 가 origin 주소를 다른 저장소로 바꿈 (푸는 환경 변수가 아니라 설정 파일 — 보낼 곳 대조가 잡는다 · agy P2-1)" 'printf "[url \"%s\"]\n\tinsteadOf = %s\n" "$CUR/other.git" "$CUR/origin.git" > "$CUR/home/.gitconfig"'; }
NREG="⛔ 회수 커밋의 회수 폴더에 보통 파일 (100644) 이 아닌 것이 있다"; NTREE="⛔ 작업 트리의 회수 폴더가 회수 커밋 blob 과 다르다"; NEND="⛔ 회수본의 done.txt (RC=0 한 줄) · progress.txt (이 봉인 · 봉인 끝) 가 끝난 런의 꼴이 아니다"
jshape() {  # jshape <사례> <설명> <걸린 줄> <회수 폴더 고치기 셸 글 ($d)> — 회수 커밋 안의 폴더 꼴만 다르다 (RAW_SHA256SUMS · 봉인 · 카드는 다 맞음) → ① 멈춤 · v1-judge 안 부름
  mk_case "$1"; local hl=$3; mk_cloud both "" push "" "$4" || { chk "$1 준비 오류" false; return; }; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "$1 음성 (agy P2-5 — $2) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "$hl" && [ "$(jcalls)" = 0 ]'; }
j46() { jshape j46 "회수 커밋의 node.txt 가 실행 파일 (100755)" "$NREG" 'chmod +x "$d/node.txt"'; }
j46b() { jshape j46b "회수 커밋에 링크 run.log (가리키는 파일의 글 = 그 파일 이름이라 blob 대조 · RAW 는 다 맞는 꼴)" "$NREG" 'printf x.log > "$d/x.log"; ln -s x.log "$d/run.log"'; }
j46c() { mk_case j46c; mk_cloud both; mk_judge_stub; mv "$CUR/cloud/$DSTR/node.txt" "$CUR/node.real" && ln -s "$CUR/node.real" "$CUR/cloud/$DSTR/node.txt"; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j46c 음성 (agy P2-5 — 작업 트리의 회수 파일이 내용이 같은 링크 · 커밋은 보통 파일) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "$NTREE" && [ "$(jcalls)" = 0 ]'; }
j46d() { mk_case j46d; mk_cloud both; mk_judge_stub; mv "$CUR/cloud/$DSTR" "$CUR/dreal" && ln -s "$CUR/dreal" "$CUR/cloud/$DSTR"; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j46d 음성 (agy P2-5 — 작업 트리의 회수 폴더 자체가 내용이 같은 폴더로 가는 링크) — ① 멈춤 · v1-judge 안 부름" eval 'jud_stop "①" && has "$NTREE" && [ "$(jcalls)" = 0 ]'; }
j47() { jshape j47 "done.txt 가 RC=2" "$NEND" 'sed -i "s/^RC=0 /RC=2 /" "$d/done.txt"'; }
j47b() { jshape j47b "done.txt 에 맞는 줄이 두 번" "$NEND" 'l=$(cat "$d/done.txt"); printf "%s\n%s\n" "$l" "$l" > "$d/done.txt"'; }
j47c() { jshape j47c "progress.txt 의 sealed_sha256 이 다른 봉인" "$NEND" 'sed -i "s/^sealed_sha256=.*/sealed_sha256=$(printf "%064d" 7)/" "$d/progress.txt"'; }
j47d() { jshape j47d "progress.txt 에 sealed_sha256 줄이 둘 (맞는 것 + 다른 것)" "$NEND" 'printf "sealed_sha256=%064d\n" 7 >> "$d/progress.txt"'; }
j47e() { jshape j47e "progress.txt 에 'verdict=봉인 끝' 이 없음" "$NEND" 'sed -i "/^verdict=/d" "$d/progress.txt"'; }
j47f() { jshape j47f "progress.txt 가 없음" "$NEND" 'rm "$d/progress.txt"'; }
j47g() { jshape j47g "done.txt 의 PREFLIGHT_RC 가 0 이 아님" "$NEND" 'sed -i "s/ PREFLIGHT_RC=0 / PREFLIGHT_RC=2 /" "$d/done.txt"'; }
jtab() {  # jtab <사례> <설명> [KEY=VAL…] — v1-judge 는 0 · 1 로 끝났는데 게이트 표가 그 끝 코드와 안 맞는다 → ③ 멈춤 · 표 폴더 지움 · 통과 / 못 넘음 줄 없음
  local id=$1 ds=$2; shift 2; mk_case "$id"; mk_cloud both; mk_judge_stub; run_cloud "$JUD" ID=$JID SHA="$JSHA" "$@"
  chk "$id 음성 (agy P3-7 — $ds) — ③ 멈춤 '$NTAB' · 폴더 지움 · '(0 통과 · 1 못 넘음)' 줄을 안 찍음" eval 'jud_stop "③" && has "$NTAB" && ! has "(0 통과 · 1 못 넘음)" && ! has "✅ 판정 끝" && [ "$(jcalls)" = 1 ]'; }
j48() { jtab j48 "종료 1 인데 게이트 표가 없음" MOCK_JR=1 MOCK_V1P=none; }
j48b() { jtab j48b "종료 0 (통과) 인데 표의 V1_pass 는 false" MOCK_JR=0 MOCK_V1P=false; }
j48c() { jtab j48c "종료 1 (못 넘음) 인데 표의 V1_pass 는 true" MOCK_JR=1 MOCK_V1P=true; }
j48d() { jtab j48d "종료 0 인데 V1_pass 가 참값이 아니라 글 \"true\"" MOCK_JR=0 'MOCK_V1P="true"'; }
j48e() { jtab j48e "종료 1 인데 V1_pass 가 null" MOCK_JR=1 MOCK_V1P=null; }
j48f() { mk_case j48f; mk_cloud both; mk_judge_stub; ln -s "$CUR/nowhere" "$CUR/cloud/$OJ"; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0
  chk "j48f 음성 (agy P3-7 — 게이트 표 폴더 자리에 끊긴 링크) — ② 멈춤 '이미 있다 — 덮지 않는다' · 링크 그대로 · v1-judge 안 부름" eval '[ "$LAST_RC" -ne 0 ] && has "⛔ 멈췄다" && last_stage "②" && has "가 이미 있다 — 덮지 않는다" && [ -L "$CUR/cloud/$OJ" ] && [ ! -e "$CUR/nowhere" ] && [ "$(jcalls)" = 0 ]'; }
j49() { mk_case j49; mk_cloud both; mk_judge_stub; mk_decoy && redir "$CUR/evil.cfg" || { chk "j49 준비 오류" false; return; }; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 GIT_CONFIG_GLOBAL="$CUR/evil.cfg"
  chk "j49 양성 (agy P2-1 — 판정 셸이 GIT_CONFIG_GLOBAL 로 물려받은 설정이 origin 주소를 남의 저장소로 바꿈) — 풀고 우리 origin 끝으로 판정 끝 · v1-judge 한 번 · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && [ "$(decoy_state)" = "$DEC0" ]'; }
j49b() { mk_case j49b; mk_cloud both; mk_judge_stub; mk_decoy && badcfg "$CUR/bad.cfg" || { chk "j49b 준비 오류" false; return; }; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 "${GENV[@]}" GIT_CONFIG_GLOBAL="$CUR/bad.cfg"
  chk "j49b 양성 (agy P2-1 확장 — 물려받은 설정 파일이 깨짐 + 남의 저장소를 가리키는 GIT_DIR …) — 다 풀고 이 클론에서 판정 끝 · 남의 저장소 그대로" eval '[ "$LAST_RC" = 0 ] && has "✅ 판정 끝" && [ "$(jcalls)" = 1 ] && [ "$(decoy_state)" = "$DEC0" ]'; }
j49c() { mk_case j49c; mk_cloud both; mk_judge_stub; mkdir -p "$CUR/cloudhome"; badcfg "$CUR/cloudhome/.gitconfig"; run_cloud "$JUD" ID=$JID SHA="$JSHA" MOCK_JR=0 GIT_CONFIG_GLOBAL="$CUR/cloudhome/.gitconfig"
  chk "j49c 음성 (판정 — 집의 ~/.gitconfig 가 깨져 git 이 안 돎) — 첫머리에서 멈춤 · 단계 줄 없음 · v1-judge 안 부름" eval '[ "$LAST_RC" -ne 0 ] && has "$HMSG" && has "⛔ 멈췄다" && ! grep -aq "^== " "$CUR/out.txt" && [ "$(jcalls)" = 0 ]'; }
# x03 — 마지막 문 (GV) 은 구현 하나: 2 단계 push 블록 (S2DOC '## push 블록') = 이 문서 §4 = §4-1 글자 그대로 · 이름 규칙 줄 (NMR · VWR) 도 §4 = §4-1
# x03b — 정한 글자 (GV 의 SYM) 가 이 런의 로그를 쓰는 프로그램 글을 다 덮는지: 엔진 · 드라이버 넷의 문자열 상수 (독스트링 빼고) + 실행기 글 전체 — 밖에 남는 글자는 까닭을 적은 목록과 꼭 같아야
#   (목록: U+0304 (시그마 위 결합 줄) = 훑기 · V3b · 자체 시험 글 — 이 런의 명령 (v1-run) 은 안 거친다 · ESC · ü · 😀 · 짝 없는 대리 글자 = 자체 시험 픽스처 · NUL = 가중치 해시의 구분 글자 · 이름 검사 (안 찍는다).
#    그래도 로그에 나오면 마지막 문이 '파일:줄 · U+XXXX' 로 멈춘다)
S2DOC=${S2DOC:-$REPO/kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md}
gvof() { sed -n "/^GV='/,/'\$/p"; }
x03() {
  local S2P s f p a b n; S2P=$(awk -v h='## push 블록' 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$S2DOC")
  s=$(gvof <<< "$S2P"); f=$(gvof <<< "$FET0"); p=$(gvof <<< "$PSH0"); n="$(grep -c "^GV='" <<< "$S2P")$(grep -c "^GV='" <<< "$FET0")$(grep -c "^GV='" <<< "$PSH0")"
  a=$(grep '^NMR=' <<< "$FET0"); b=$(grep '^NMR=' <<< "$PSH0"); local h q; h=$(grep -F 'gv() {' <<< "$FET0"); q=$(grep -F 'gv() {' <<< "$PSH0")
  chk "x03 마지막 문 (GV) 은 구현 하나 — 2 단계 push 블록 = §4 = §4-1 글자 그대로 (블록마다 꼭 하나 · $(wc -l <<< "$f") 줄 · $(sha256sum <<< "$f" | cut -c1-12)) · 이름 규칙 줄 (NMR · VWR) · 부르는 gv() 줄 §4 = §4-1 · 그 파이썬 글 = 2 단계 (2 단계 문서가 합치기 전 판이면 거기는 -c 로 바로 부름)" eval '[ "$n" = 111 ] && [ "$(wc -l <<< "$f")" -gt 40 ] && [ "$s" = "$f" ] && [ "$p" = "$f" ] &&
    [ "$(grep -c . <<< "$a")" = 1 ] && [ "$a" = "$b" ] && [[ $a == *"; VWR="* ]] && [ "$(grep -c . <<< "$h")" = 1 ] && [ "$h" = "$q" ] && [[ $h == *"$GVPY"* ]] &&
    { [ "$(grep -cF -- "$GVPY" <<< "$S2P")" = 1 ] || { ! grep -qF "gv() {" <<< "$S2P" && grep -qF "{ python3 -I -c \"\$GV\" \"\$MAIN\" " <<< "$S2P"; }; }'
}
# x05 — Codex GV P1-1 · P0-1: 회수 때 본 검사를 push 직전에 그대로 — 글자 그대로 검사 (RX) 와 그 인자 두 줄 (HP · GH / PV) 은 §4 = §4-1 글자 그대로 · 보낼 곳 대조 (ours) · 원격 끝 읽기 (rb) 는 2 단계 push 블록 = §4-1 글자 그대로
x05() {
  local S2P a b v l r l0 m=""; S2P=$(awk -v h='## push 블록' 'index($0, h) == 1 {f=1; next} f && /^```bash$/ {b=1; next} b && /^```$/ {exit} b {print}' "$S2DOC")
  a=$(sed -n "/^RX='/,/'\$/p" <<< "$FET0"); b=$(sed -n "/^RX='/,/'\$/p" <<< "$PSH0")
  [ "$(grep -c "^RX='" <<< "$FET0")$(grep -c "^RX='" <<< "$PSH0")" = 11 ] && [ "$(wc -l <<< "$a")" -gt 90 ] && [ "$a" = "$b" ] || m="$m RX"
  l=$(sed -n '/^# ── IPv6 꼴 찾기/,/^# ── IPv6 끝/p' <<< "$a"); r=$(sed -n '/^# ── IPv6 꼴 찾기/,/^# ── IPv6 끝/p' "$S2DOC")   # agy P1-1 · P2-2: 2 단계 문서의 두 곳 (회수 rd.py · push lc.py) 과 글자 그대로
  l0=$l; [ "$(grep -c '' <<< "$l")" -gt 40 ] && [ "$r" = "$l"$'\n'"$l" ] || m="$m IPv6"
  for v in ' && HP=$(cd "$HOME" && pwd -P) && GH=' ' && PV=("$HOME" "$HP" "$GH" '; do l=$(grep -F -- "$v" <<< "$FET0"); r=$(grep -F -- "$v" <<< "$PSH0"); [ -n "$l" ] && [ "$(wc -l <<< "$l")" = 1 ] && [ "$l" = "$r" ] || m="$m [$v]"; done
  for v in ' && ours() { ' ' && rb() { '; do l=$(grep -F -- "$v" <<< "$S2P"); r=$(grep -F -- "$v" <<< "$PSH0"); [ -n "$l" ] && [ "$(wc -l <<< "$l")" = 1 ] && [ "$l" = "$r" ] || m="$m [$v]"; done
  chk "x05 같은 글 (Codex GV P1-1 · P0-1 · agy P1-1 · P2-2) — 글자 그대로 검사 (RX $(wc -l <<< "$a") 줄) · 그 인자 두 줄 §4 = §4-1 · IPv6 찾기 ($(grep -c '' <<< "$l0") 줄) 네 곳 · 보낼 곳 (ours) · 원격 끝 읽기 (rb) 2 단계 push = §4-1${m:+ — 어긋남:$m}" eval '[ -z "$m" ]'
}
x03b() {
  local GV="" o; eval "$(gvof <<< "$FET")"
  o=$(printf '%s' "$GV" | "$PY3" -I -c '
import ast, os, sys
w = sys.argv[1]
S = [ast.literal_eval(n.value) for n in ast.parse(sys.stdin.read()).body if isinstance(n, ast.Assign) and n.targets[0].id == "SYM"]
ok = lambda c: " " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in S[0]
def strs(p):
    t = ast.parse(open(p, encoding="utf-8").read())
    doc = {id(n.body[0].value) for n in ast.walk(t) if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
    return "".join(n.value for n in ast.walk(t) if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in doc)
if len(S) != 1 or len(S[0]) != len(set(S[0])):
    print("SYM 정의가 하나가 아니거나 글자가 겹친다"); sys.exit(0)
for f in ("gb_theta_uma.py", "gb_rigid_separation.py", "gb_csl_bicrystal.py", "relax_uma_d3.py", "run_gb_theta_uma_kgy.sh"):
    t = strs(os.path.join(w, f)) if f.endswith(".py") else open(os.path.join(w, f), encoding="utf-8").read()
    print("%s %d %s" % (f, len(t) > 5000, " ".join("U+%04X" % ord(c) for c in sorted(set(t)) if not ok(c)) or "-"))
' "$REPO/tools/wad" 2>&1)
  chk "x03b 정한 글자 — 엔진 · 드라이버 넷의 문자열 상수 (독스트링 빼고) · 실행기 글 전체가 다 안쪽 · 밖은 까닭 적은 것만 (U+0304 — v1-run 이 안 거치는 훑기 · V3b · 자체 시험 글 · ESC · ü · 😀 · 대리 글자 — 자체 시험 픽스처 · NUL — 해시 구분 글자)" eval '[ "$o" = "$(printf "%s\n" "gb_theta_uma.py 1 U+001B U+0304" "gb_rigid_separation.py 1 -" "gb_csl_bicrystal.py 1 U+0304" "relax_uma_d3.py 1 U+0000 U+00FC U+D800 U+D83D U+DC00 U+1F600" "run_gb_theta_uma_kgy.sh 1 -")" ]'
  [ -z "${VERBOSE:-}" ] || printf '%s\n' "$o" | sed 's/^/      /'
}
CASES="k01 k02 k03 k04 k05 k06 k07 k08 k09 k10 k10b k10c k10d k11 k11b k12 k13 k13b k14 k15 k16 k17 k18 k19 k20 k21 k22 k23 k24 k25 k26 k27 k28 k29 k30 k31 k32 k33 k34 k35 k36 k37 k38 k39 k40 k41 k42
k43 k44 k44b k44c k44d k45 k46
e01 e02 e03 e04 f01 f02 f02b f03 f03b f04 f05 f06 f07 f08 f09 f10 f11 f12 f13 f14 f15 f16 f17 f18 f19 f20 f21 f21b f22 f23 f24 f25 f26 f27 f28 f29
f30 f31 f31b f32 f32b f33 f34 f34b f35 f36 f37 f37b f37c f38 f38b f38c f38d f38e f38f f39 f39b f40 f41 f41b f41c f41d f41e f41f f41g f44 f44b f45 f45b x01
f46 f47 f48 f49 f49b f50 f51 f52 f53 f54 f55 f56 f56b f57 f58 f59 f60 f61 f62 f63 f64 f65
j01 j02 j03 j03b j04 j05 j06 j07 j08 j09 j10 j11 j11b j11c j12 j13 j14 j15 j16 j17 j18 j19 j19b j19c j20 j21 j22 j23 j24
k47 k47b k47c k47d k48 f66 f66b f66c f66d f66e f66f f66h f67 f68 f68b f68c f68d f68e f68f f68g f69 f70 f70b f71 f71b f71c f71d f71e f71f f72
j25 j26 j27 j27b j28 j29 j30 j31 j31b j31c j31d j32 j32b j32c j33
f76g f76h f76i f76j f76k f76l f76m f76o f77 f78 f78b f78c f78d f79 f79b j34 j34b j34c j34d j35 j36
k49 k49b k49c k49d k49e k49f k49g f80 f80b f80c f80d f80e f80f f80g f80h f83 f83b f83c f83d j37 j37b j37c
k50 k50b k50c k50d k50e k50f k50g k51 f84 f84b f84c f84d f84e f84f f84h f84i f85 f85b f85c f85d f86 j38 j38b j38c s01
f92 f92b f92c f92c2 f92d f92d2 f92e f92f f92g f92h f92i f92j f92k k52 k52b k52c k52c2 k52d k52d3 k52d4 k52e k52f k52g k52h k52i k52j f93 f93b g01 g02
f94 f94b f95 f95b f95c f95d f95e f95f f96 f96b f96c f96d f96e f96f k53 k53b k53c k53d f97 f97b f97c f97d f98 f98b k54 j39 p08 p01 p01b p01c p01d p01e p02 p02b p02c p03 p04 p04b p05 p05b p06 p07 p09
j40 j40b j40c j40d j40e j40f j40g f93c f93d
x03 x03b x04 f99 f95g p10 p10b p11 p12 p13 p14 p14b p15 p16 p17 f100 f100b f101 f101b f101c f102 f104 f105 j40h j40i j41 j41b j42 j42b j43 j44
x05 p18 p18b p18c p18d p18e p18f p18g p18h p18i p19 p19b p20 p21 p21b p21c p21d p21e p21f p21g p22 p22b p23 p23b p23c p23d p23e p23f p24 p24b j45 j45b j45c j45d j45e
f66k f66m f106 f106b f106c f106d f107 p21h p21i p25 p25b j46 j46b j46c j46d j47 j47b j47c j47d j47e j47f j47g j48 j48b j48c j48d j48e j48f j49 j49b j49c"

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
    MT=(); MV=(); MO=(); MN=(); MO2=(); MN2=()
    mut() { MT+=("$1"); MV+=("$2"); MO+=("$3"); MN+=("$4"); MO2+=("${5-}"); MN2+=("${6-}"); }   # 5 · 6 = 둘째 자리 (둘이 서로 뒷받침이라 같이 꺼야 빨개지는 곳)
    SLAB_LINE=$(grep -F "  tools/wad/se_sym_slab.py'" <<< "$SUB0")
    JRX=' || JR="$JR · '"$NTAB"'"'; JRS='sys.exit(0 if json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass") is (sys.argv[2] == "0") else 1)'   # 판정 표 = 끝 코드 (agy P3-7)
    # 제출 블록
    mut k11 SUB '! tmux has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션 gbthv1' 'true || { echo "⛔ tmux 세션 gbthv1'
    mut k11b SUB 'has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux 세션' 'has-session -t gbthv1 2>/dev/null || { echo "⛔ tmux 세션'
    mut k12 SUB '(봉인은 한 번)"; exit 1; done; }' '(봉인은 한 번)"; continue; done; }'
    mut k12 SUB '[ -e "$f" ] || [ -L "$f" ] || continue; n=' 'continue; n='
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
    mut k01 SUB "bash '\$RN' --run \$ID \$PC\"" "bash '\$RN' --run \$ID\""
    mut k01 SUB "printf '%s\\n' \"\$PIN_CODE\" > \"\$ST/pc\"" "printf '%s' \"\$PIN_CODE\" > \"\$ST/pc\""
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
    mut f18 FET '[ "$NS" = 1 ] ||' 'true ||'
    mut f19 FET '[ "$NS" = 1 ] ||' 'true ||'
    mut f29 FET '[[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "⛔ 런 ID' 'true || { echo "⛔ 런 ID'
    mut f02 FET '! tmux has-session -t =gbthv1 2>/dev/null ||' 'true ||'
    mut f02b FET 'has-session -t =gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직' 'has-session -t gbthv1 2>/dev/null || { echo "⛔ tmux gbthv1 이 아직'
    mut f03 FET '! { [ -n "$P" ] && kill -0 "$P" 2>/dev/null && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; } ||' 'true ||'
    mut f03b FET ' && grep -qx -- --run <<< "$A" && grep -qxF "$ID" <<< "$A"; }' '; }'
    mut f04 FET '{ [ ! -e "$JD/STOPPED.txt" ] && [ ! -L "$JD/STOPPED.txt" ]; } ||' 'true ||'
    mut f45 FET 'if [ -L "$JD/$f" ]; then echo "⛔ 기록이 링크다: $f — 회수하지 않는다"; exit 1' 'if false; then :'
    mut f26 FET '*) echo "⛔ 파일 없음: $f"; exit 1;;' '*) ;;'
    mut f05 FET '"$TD/raw/log/done.txt" || { echo "⛔ done.txt' '"$TD/raw/log/done.txt" || true || { echo "⛔ done.txt'
    mut f06 FET '[ "$(cat "$TD/raw/seal/v1_uma_energies.json.sha256")" = "$S1  v1_uma_energies.json" ] || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"' 'true || { echo "⛔ 봉인 sha256 ≠ 옆 .sha256"'
    mut f07 FET 'grep -qx "sealed_sha256=$S1" "$TD/raw/log/progress.txt" && ' ''
    mut f08 FET " && grep -qx 'verdict=봉인 끝' \"\$TD/raw/log/progress.txt\"" ''
    mut f09 FET '"$PIN_IN" | sha256sum -c --quiet - ) || { echo "⛔ 런의 입력' '"$PIN_IN" | true ) || { echo "⛔ 런의 입력'
    mut f10 FET 'grep -qxE "commit [0-9a-f]{40} · 드라이버 sha256 $DRV_SHA" "$NT" && ' ''
    mut f11 FET 'grep -qx "실행기 sha256 $RUN_SHA" "$NT" && ' ''
    mut f12 FET " && grep -qxE 'MODE=v1-run PLANE=- CPU=[0-9]+ HF_HUB_OFFLINE=1' \"\$NT\"" ''
    mut f64 FET ' && grep -qx "코드 사본 sha256 목록 $CODE_SHA (블록 핀 · 시작 직전 다시 대조)" "$NT"' ''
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
    mut f32b FET '"${USER:-} $AC"' '"${USER:-}"'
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
    mut f23 FET '    return 1 if hit else 0' '    return 0'
    mut f39 FET 't = ok_name.sub(" ", s)' 't = s'
    mut f52 FET 'run_gb_theta_uma_kgy\.sh(?![A-Za-z0-9_.-])")' 'run_gb_theta_uma_kgy\.sh")'
    mut x01 FET 'ok_name = re.compile(r"(?<![A-Za-z0-9_.-])run_gb' 'ok_name = re.compile(r"run_gb'
    mut f32 FET 'wd = lambda w: re.compile("(?<![A-Za-z0-9])"' 'wd = lambda w: re.compile("(?<![A-Za-z0-9_])"'
    mut f32 FET '+ "(?![A-Za-z0-9])", re.I)' '+ "(?![A-Za-z0-9])")'
    mut f33 FET '("호스트 이름", any(r.search(t) for r in hs))' '("호스트 이름", False)'
    mut f34 FET 'any(r.search(t) for r in ip) or v4_in(t)' 'any(r.search(t) for r in ip)'
    mut f34b FET 'any(r.search(t) for r in ip) or v4_in(t) or ips_in(t)' 'v4_in(t)'
    mut x01 FET ' or ips_in(t)' ''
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
    mut x01 FET 'with open(os.path.join(more[0], f), "xb") as fh:' 'with open(os.path.join(more[0], f), "wb") as fh:'
    mut x01 FET '.encode("utf-8", "surrogateescape"))' '.encode("utf-8", "replace"))'
    mut f01 FET 'xargs sha256sum < "$TD/names" > RAW_SHA256SUMS' 'xargs true < "$TD/names" > RAW_SHA256SUMS'
    mut f40 FET 'git -C "$W" add -f -- "$DST"' 'git -C "$W" add -- "$DST"'
    mut f41d FET '[ "$(git -C "$W" diff --cached --name-only | LC_ALL=C sort)" = "$L" ] ||' 'true ||'
    mut f41 FET 'git -C "$W" cat-file blob ":$DST/v1_uma_energies.json" > "$TD/blob" && [ "$(h64 "$TD/blob")" = "$S1" ] && ' ''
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
    mut f38 PSH 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit-tree' 'git -C "$W" "${GI[@]}" commit-tree'   # GU: rebase 대신 push 블록이 다시 만든다
    mut f38c PSH ' && vk "$N" "$U" "올릴 " \' ' \'   # GU: 다시 만든 커밋 다시 대조 (vk) 끔
    mut f38d FET ' -c author.name=gbthv1 -c author.email=gbthv1@localhost' ''
    mut f38d FET ' -c committer.name=gbthv1 -c committer.email=gbthv1@localhost' ''
    mut f01 FET 'git -C "$W" "${GI[@]}" commit' 'git -C "$W" commit'
    mut f31 FET '; rm -rf -- "$TD"'"'"' EXIT' "' EXIT"
    mut f24 PSH 'mk() { [ "$U" = "$P" ] && { N=$R; return 0; };' 'mk() { { N=$R; return 0; };'   # GU: origin 이 앞서도 다시 안 만듦 (옛 판 그대로 push → 거부)
    mut f24 PSH 'U=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")' 'U=$P'
    mut f55 PSH ' && { ! git -C "$W" cat-file -e "$U:$DST" 2>/dev/null || { if [ "$(dg "$U")" = "$DG" ];' ' && { true || { if [ "$(dg "$U")" = "$DG" ];'   # GU: push 블록 ② 회수 폴더가 이미 origin 에
    mut f56b FET ' && git -C "$W" checkout -q --detach "$C0"' ''
    mut f57 FET 'C0=$(git -C "$W" rev-parse -q --verify "$FR^{commit}")' 'C0=$(git -C "$W" rev-parse -q --verify FETCH_HEAD)'
    mut f63 PSH 'origin "$N:refs/heads/$B" && {' 'origin "HEAD:refs/heads/$B" && {'
    mut f01 FET ' -m "$M2"' ''
    # 판정 블록
    mut j01 JUD '( cd "$O" && sha256sum v1_gates.json v1_judge.log > SHA256SUMS )' 'true'
    mut j02 JUD 'git cat-file blob "HEAD:$CARD" > "$JT/card.json" && python3 -I -c "$CR" "$JT/card.json" "gbthv1_$ID" "$SHA" ||' 'true ||'   # GU U4: 카드 두 칸 대조 끔
    mut j03 JUD 'git grep -qF "$SHA" HEAD -- kb/open_items.md ||' 'true ||'   # GU: open_items 검사 끔
    mut j02 JUD '(게이트 표를 안 남겼다)"; false; }' '(게이트 표를 안 남겼다)"; true; }'
    mut j03 JUD 'HEAD -- kb/open_items.md' '-- kb/open_items.md'
    mut j03b JUD 'git cat-file blob "HEAD:$CARD" > "$JT/card.json"' 'cp -- "$CARD" "$JT/card.json"'   # GU: HEAD 대신 작업 트리 카드
    mut j04 JUD '|| { echo "⛔ 봉인 sha256 이 적은 값 · 옆 .sha256 과 다르다"; false; }' '|| true'
    mut j05 JUD '{ { [ ! -e "$O" ] && [ ! -L "$O" ]; } ||' '{ true ||'
    mut j06 JUD '*) rm -r "$O"; ' '*) '
    mut j07 JUD 'case $JR in 0|1) echo' 'case $JR in 0) echo'
    mut j08 JUD "$JRX" ' || true'
    mut j08 JUD '*) rm -r "$O"; ' '*) '
    mut j09 JUD ' && sha256sum --strict -c --quiet RAW_SHA256SUMS ) || {' ' ) || {'
    mut j10 JUD ' && [[ "$SHA" =~ ^[0-9a-f]{64}$ ]]' ''
    mut j19 JUD 'python3 -I -c "$SJ" "$D/v1_uma_energies.json" "$DRS" "$CK" ||' 'true ||'   # GP-B: j11 은 이제 원장 blob 대조 (CK = CKH) 가 먼저 막는다 → 봉인 칸만 다른 j19 로
    mut j11c JUD 'v = json.load(fh, object_pairs_hook=nodup)' 'v = json.load(fh)'
    mut j13 JUD '[ "$(git symbolic-ref -q HEAD)" = "refs/heads/$B" ] ||' 'true ||'
    mut j14 JUD '[[ "$CC" =~ ^[0-9a-f]{40}$ ]] ||' 'true ||'
    mut j15 JUD 'git merge-base --is-ancestor "$CC" "$OT" ||' 'true ||'
    mut j16 JUD ' && [ "$(git hash-object --no-filters -- "$f")" = "$(git rev-parse "$CC:$f")" ] || exit 1; done )' ' || exit 1; done )'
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
    mut j12 JUD '[[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] && ' ''
    # ── GP-B (Codex GN) — 새 검사마다 한 자리씩
    SRXC="trap 'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- "
    mut k47 SUB '; [ "$RF" = 0 ] && C=$(git -C "$GD" rev-parse' '; C=$(git -C "$GD" rev-parse'
    mut k47 SUB "${SRXC}\"\$ST\"' EXIT" "trap 'rm -rf -- \"\$ST\"' EXIT"
    mut k47b SUB 'git -C "$1" update-ref -d "$2" "$3" 2>/dev/null' 'git -C "$1" update-ref -d "$2" 2>/dev/null'
    mut k47c SUB '[ -n "$3" ] && git -C "$1" update-ref -d' 'git -C "$1" update-ref -d'
    mut k47d SUB 'echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0;' 'return 0;'
    mut k04 SUB '[ -n "$v" ] || return 0;' ''
    mut k11 SUB '[ -n "$1" ] || return 0;' ''
    mut k48 SUB 'FR=refs/gbthv1/fetch-sub-${ST##*/}' 'FR=refs/gbthv1/fetch-sub-$(date +%s)-$$'
    mut k48 SUB 'ST=$(mktemp -d) && readonly ST && ' 'ST=/tmp/gbthv1-sub && '
    mut f71 FET '; [ "$RF" = 0 ] && C0=$(git -C "$W" rev-parse' '; C0=$(git -C "$W" rev-parse'
    mut f71b PSH '; [ "$RF" = 0 ] && U=$(git -C "$W" rev-parse' '; U=$(git -C "$W" rev-parse'
    mut f71 FET "${SRXC}\"\$TD\"' EXIT" "trap 'rm -rf -- \"\$TD\"' EXIT"
    mut f71c FET 'git -C "$1" update-ref -d "$2" "$3" 2>/dev/null' 'git -C "$1" update-ref -d "$2" 2>/dev/null'
    mut f71d FET '[ -n "$3" ] && git -C "$1" update-ref -d' 'git -C "$1" update-ref -d'
    mut f71e FET 'echo "⚠ 이 세션 전용 ref $2 를 못 읽었다 — 남았는지 모른다 (이 화면을 보내 주세요)"; return 0;' 'return 0;'
    mut f71f FET '[ -n "$v" ] || return 0;' ''
    mut f02 FET '[ -n "$1" ] || return 0;' ''
    mut f72 FET 'FR=refs/gbthv1/fetch-col-${TD##*/}' 'FR=refs/gbthv1/fetch-col-$(date +%s)-$$'
    mut f66b FET 'for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):' 'for i in [s]:'   # 조회한 주소 (f66) 는 글자 대조가 따로 잡는다 → 남의 주소 (f66b)
    mut f66c FET 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = [e]'
    mut f66b FET '    return v6_at(' '    return False and v6_at('
    mut x01 FET 'all(len(o) <= 3 and int(o) <= 255 for o in f[i:i + 4])' 'True'
    mut f66h FET 'all(len(o) <= 3 and int(o) <= 255 for o in f[i:i + 4])' 'all(len(o) <= 3 and int(o) <= 255 and (o == "0" or o[0] != "0") for o in f[i:i + 4])'
    mut f68 FET 're.fullmatch(rb"RC=0 WALL_S' 're.match(rb"RC=0 WALL_S'
    mut f68c FET 'grep -qxE "commit [0-9a-f]{40} · 드라이버 sha256 $DRV_SHA" "$NT"' 'grep -qE "commit [0-9a-f]{40} · 드라이버 sha256 $DRV_SHA" "$NT"'
    mut f68d FET '[ "$(grep -c '"'"'^commit '"'"' "$NT")" = 1 ] && ' ''
    mut f68e FET '[ "$(grep -c '"'"'^실행기 sha256 '"'"' "$NT")" = 1 ] && ' ''
    mut f68f FET '[ "$(grep -c '"'"'^코드 사본 sha256 목록 '"'"' "$NT")" = 1 ] && ' ''
    mut f68g FET '[ "$(grep -c '"'"'MODE='"'"' "$NT")" = 1 ] && ' ''
    mut f69 FET 'git -C "$W" merge-base --is-ancestor "$SC" "$C0" ||' 'true ||'
    mut f70 FET '[ "$(git -C "$W" ls-tree -r "$1" -- "$DST" | awk '"'"'{print $1}'"'"' | LC_ALL=C sort -u)" = 100644 ] ||' 'true ||'
    mut f67 PSH 'push --no-follow-tags --force' 'push --force'
    mut f05 FET '처음부터 다시)"; false; }; }' '처음부터 다시)"; true; }; }'   # GP-B: push 가 괄호 안 ⑥ 으로 — 바깥 멈춤 처리가 종료 0 이면 멈춘 회수가 끝난 것처럼 보인다
    mut j25 JUD 'CK=$(git cat-file blob "$SC:$LEDGER" | python3 -I -c "$LG" /dev/stdin)' 'CK=$(python3 -I -c "$LG" "$LEDGER")'
    mut j11 JUD '{ [ "$CK" = "$CKH" ] ||' '{ true ||'
    mut j27b JUD 'grep -qxF "commit $SC · 드라이버 sha256 $DRS" "$D/node.txt" && ' ''
    mut j28 JUD 'git merge-base --is-ancestor "$SC" "$CC" ||' 'true ||'
    mut j29 JUD '[ "$(grep -c '"'"'^commit '"'"' "$D/node.txt")" = 1 ] && ' ''
    mut j31 JUD 'grep -qxF "실행기 sha256 $RNS" "$D/node.txt" && ' ''
    mut j31b JUD '[ "$(grep -c '"'"'^실행기 sha256 '"'"' "$D/node.txt")" = 1 ] && ' ''
    mut j31c JUD 'grep -qxF "코드 사본 sha256 목록 $PCS (블록 핀 · 시작 직전 다시 대조)" "$D/node.txt" ||' 'true ||'
    mut j31d JUD '[ "$(grep -c '"'"'^코드 사본 sha256 목록 '"'"' "$D/node.txt")" = 1 ] && ' ''
    mut j32 JUD '; [ "$RF" = 0 ] && OT=$(git rev-parse' '; OT=$(git rev-parse'
    mut j32 JUD "${SRXC}\"\$JT\"' EXIT" "trap 'rm -rf -- \"\$JT\"' EXIT"
    mut j32b JUD 'git -C "$1" update-ref -d "$2" "$3" 2>/dev/null' 'git -C "$1" update-ref -d "$2" 2>/dev/null'
    mut j32c JUD '[ -n "$v" ] || return 0;' ''
    mut j33 JUD 'FR=refs/gbthv1/fetch-jud-${JT##*/}' 'FR=refs/gbthv1/fetch-jud-$(date +%s)-$$'
    mut j01 JUD ' --driver_sha256 "$DRS"' ''
    mut j01 JUD ' --ckpt_sha256 "$CK"' ''
    # ── GQ-B (Codex GP) — 새 검사마다 한 자리씩
    mut f78 FET 're.fullmatch(rb"RC=0 WALL_S' 're.search(rb"RC=0 WALL_S'
    mut f78c FET 'PREFLIGHT_RC=0 DRIVER_RC=0\n", open(sys.argv[1]' 'PREFLIGHT_RC=0 DRIVER_RC=0\n?", open(sys.argv[1]'
    mut f78d FET 'T = rb"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9][+-](0[0-9]|1[0-4])[0-5][0-9]"' 'T = rb"[^ ]+"'
    mut f79b FET "grep -qxE 'MODE=v1-run PLANE=-" "grep -qE 'MODE=v1-run PLANE=-"
    mut x01 FET '            if k >= 0:' '            if k > 0:'
    mut f76k FET '        return list(strs(json.loads(raw, object_pairs_hook=lambda kv: kv)))' '        return []'
    mut x01 FET 'object_pairs_hook=lambda kv: kv)' 'object_pairs_hook=lambda kv: list(dict(kv).items()))'
    mut x01 FET 'for i in range(len(f) - 3))' 'for i in range(min(1, len(f) - 3)))'
    mut f76i FET 'DOTS = re.compile(r"[0-9]+(?:\.[0-9]+)+")' 'DOTS = re.compile(r"(?<![0-9])(?<![0-9]\.)[0-9]{1,3}(?:\.[0-9]{1,3}){3}(?![0-9])(?!\.[0-9])")'
    mut j34 JUD '[ "$(awk '"'"'{print $2}'"'"' <<< "$PCL" | paste -sd '"'"' '"'"' -)" = "$PIN_PATHS" ] && ' ''
    mut j34d JUD ' && ! grep -qvxE '"'"'[0-9a-f]{64}  tools/wad/[A-Za-z0-9_.]+'"'"' <<< "$PCL"' ''
    mut j35 JUD 'python3 -I "$JC/tools/wad/gb_theta_uma.py" v1-judge' 'python3 -I tools/wad/gb_theta_uma.py v1-judge'
    mut j30 JUD ' && ( cd "$JC" && printf '"'"'%s\n'"'"' "$PCL" | sha256sum -c --quiet - )' ''
    mut j01 JUD 'for f in $PIN_PATHS $LEDGER $DFTR $DFTC $(git ls-tree' 'for f in $PIN_PATHS $(git ls-tree'
    mut j35 JUD 'git cat-file blob "$SC:$f" > "$JC/$f"' 'cat -- "$f" > "$JC/$f"'
    mut j36 JUD 'CKH=$(python3 -I -c "$LG" "$LEDGER")' 'CKH=$(git cat-file blob "$SC:$LEDGER" | cmp -s - "$LEDGER" && echo "$CK")'
    # ── GR-B (Codex GQ · 사용자 12-18) — 무효 런 (§2 · §4 · §5) · done.txt 시각 꼴
    mut k49 SUB 'if [ -n "$v" ] && [ ! -L "$HOME/work/runs/$n" ]' 'if false && [ ! -L "$HOME/work/runs/$n" ]'
    mut k49b SUB '[ "$(h64 "$f")" = "$b" ]; } || { echo "⛔ 무효 런' 'true; } || { echo "⛔ 무효 런'   # GS-B: 무효 런 먼저 (첫 고리) 의 sha256 — 둘째 고리의 같은 대조는 뒷받침 (§8)
    mut k49f SUB '[ "$c" = 1 ] && [[ $v =~' '[ "$c" -ge 1 ] && [[ $v =~'
    mut k49g SUB '[ -e "$f" ] || [ -L "$f" ] || continue; n=' '[ -e "$f" ] || continue; n='
    mut k49e SUB0 "VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'" "VOID=''"
    mut f80 FET 'v=$(vseal "$n"); if [ -n "$v" ]; then' 'v=$(vseal "$n"); if false; then'
    mut f80c FET '[ "$(h64 "$f")" = "$b" ]; } || { echo "⛔ 무효 런' 'true; } || { echo "⛔ 무효 런'   # GS-B: 첫 고리로 옮김 (둘째 고리 대조는 뒷받침)
    mut f80d FET '{ ! ( while IFS='"' '"' read -r a b; do [ -n "$b" ] && [ "$b" = "$S1" ] && exit 0; done <<< "$VOID"; exit 1 ) ||' '{ true ||'
    mut f80f FET '{ ! ( while IFS='"' '"' read -r a b; do [ "$a" = "gbthv1_$ID" ] && exit 0; done <<< "$VOID"; exit 1 ) ||' '{ true ||'
    mut f80g FET '[ "$c" = 1 ] && [[ $v =~' '[ "$c" -ge 1 ] && [[ $v =~'
    mut f80h FET '[ -e "$f" ] || [ -L "$f" ] || continue; d=' '[ -e "$f" ] || continue; d='
    mut f80e FET0 "VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'" "VOID=''"
    mut j37 JUD '{ [ -n "$a" ] && [ "$a" = "gbthv1_$ID" ]; } ||' '{ false; } ||'
    mut j37b JUD '{ [ -n "$b" ] && [ "$b" = "$SHA" ]; } && exit 0' '{ false; } && exit 0'
    mut j37c JUD "VOID='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e'" "VOID=''"
    mut f83 FET 'T = rb"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9][+-](0[0-9]|1[0-4])[0-5][0-9]"' 'T = rb"[0-9T:+-]+"'
    mut f83b FET 'T = rb"[0-9]{4}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9][+-](0[0-9]|1[0-4])[0-5][0-9]"' 'T = rb"[0-9]{4}-?(0[1-9]|1[0-2])-?(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):?[0-5][0-9]:?[0-5][0-9]([+-](0[0-9]|1[0-4])[0-5][0-9])?"'   # 기본 ISO 꼴 (구분 글자 · 시간대 없는 20260101T000000) 도 받는 정규식
    mut f83c FET 'T = rb"[0-9]{4}-(0[1-9]|1[0-2])-' 'T = rb"[0-9]{4}-[0-9]{2}-'
    # ── GS-B (Codex GR) — 무효 런 먼저 · 성공 기록만 남은 폴더 (P2-2) · IFS (P2-1) · STOPPED.txt 링크 (P3)
    mut k50b SUB '[ -n "$a" ] || continue; f=$HOME' 'continue; f=$HOME'
    mut k50c SUB '{ [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; } ||' '{ [ ! -e "$f" ] || { [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; }; } ||'
    mut k50g SUB '{ [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ]' '{ [ ! -L "$HOME/work/runs/$a" ]'
    mut k50d SUB "okrec() { gq '^RC=0([^0-9]|\$)' \"\$1/done.txt\" || " 'okrec() { '
    mut k50e SUB ' || [ -e "$1/out/v1_uma_energies.json.sha256" ]' ''
    mut k50f SUB " || gq '^verdict=봉인 끝' \"\$1/out/progress.txt\"; }" '; }'
    mut k50d SUB '|| ! okrec "$d" || { echo "⛔ 봉인 없이' '|| true || { echo "⛔ 봉인 없이'
    mut k49 SUB '[ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec' '[ ! -d "$d" ] || ! okrec'
    mut k50 SUB0 '[ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec' '[ ! -d "$d" ] || ! okrec'
    mut f84 FET '[ -n "$a" ] || continue; f=$HOME' 'continue; f=$HOME'
    mut f84b FET '{ [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; } ||' '{ [ ! -e "$f" ] || { [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && [ -f "$f" ] && [ ! -L "$f" ] && [ "$(h64 "$f")" = "$b" ]; }; } ||'
    mut f84h FET '{ [[ $a =~ ^gbthv1_[0-9]{8}_[0-9]{6}$ ]] && [ ! -L "$HOME/work/runs/$a" ]' '{ [ ! -L "$HOME/work/runs/$a" ]'
    mut f84c FET "okrec() { gq '^RC=0([^0-9]|\$)' \"\$1/done.txt\" || " 'okrec() { '
    mut f84d FET ' || [ -e "$1/out/v1_uma_energies.json.sha256" ]' ''
    mut f84e FET " || gq '^verdict=봉인 끝' \"\$1/out/progress.txt\"; }" '; }'
    mut f84c FET '|| ! okrec "$d" || { echo "⛔ 봉인 없이' '|| true || { echo "⛔ 봉인 없이'
    mut f84f FET0 '[ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec' '[ ! -d "$d" ] || ! okrec'
    mut f80 FET '[ ! -d "$d" ] || [ -e "$d/out/v1_uma_energies.json" ] || [ -L "$d/out/v1_uma_energies.json" ] || ! okrec' '[ ! -d "$d" ] || ! okrec'
    mut f86 FET ' && [ ! -L "$JD/STOPPED.txt" ]; }' '; }'
    mut s01 SUB "( IFS=\$' \\t\\n' && set +f" '( set +f'
    mut s01 FET " && IFS=\$' \\t\\n'" ''
    mut s01 JUD " && IFS=\$' \\t\\n'" ''
    mut j38c JUD " && IFS=\$' \\t\\n'" ''
    mut s01 SUB "while IFS=' ' read -r a b; do [ -n \"\$a\" ] || continue;" "while read -r a b; do [ -n \"\$a\" ] || continue;"
    mut s01 SUB "while IFS=' ' read -r a b; do [ -n \"\$a\" ] && [ \"\$a\" = \"\$1\" ]" "while read -r a b; do [ -n \"\$a\" ] && [ \"\$a\" = \"\$1\" ]"
    mut s01 FET "while IFS=' ' read -r a b; do [ -n \"\$a\" ] || continue;" "while read -r a b; do [ -n \"\$a\" ] || continue;"
    mut s01 FET "while IFS=' ' read -r a b; do [ -n \"\$a\" ] && [ \"\$a\" = \"\$1\" ]" "while read -r a b; do [ -n \"\$a\" ] && [ \"\$a\" = \"\$1\" ]"
    mut s01 FET "while IFS=' ' read -r a b; do [ \"\$a\" = \"gbthv1_\$ID\" ]" "while read -r a b; do [ \"\$a\" = \"gbthv1_\$ID\" ]"
    mut s01 FET "while IFS=' ' read -r a b; do [ -n \"\$b\" ] && [ \"\$b\" = \"\$S1\" ]" "while read -r a b; do [ -n \"\$b\" ] && [ \"\$b\" = \"\$S1\" ]"
    mut s01 JUD "while IFS=' ' read -r a b; do { [ -n \"\$a\" ]" "while read -r a b; do { [ -n \"\$a\" ]"
    # ── GT-B (GS S10) — 이력 (못 읽음 ≠ 없음 · glob 설정 · 링크) · V1 회수 (§2 지문을 안 본다)
    mut k52d SUB '&& set +f && shopt' '&& shopt'
    mut k52e SUB 'shopt -u nullglob failglob nocaseglob' 'shopt -u nullglob nocaseglob'
    mut k52f SUB ' && unset GLOBIGNORE' ''
    mut k52c SUB '{ [ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; } ||' 'true ||'
    mut k52c SUB '[ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && ' '[ -d "$HOME/work/runs" ] && '
    mut k52c2 SUB '[ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; }' '[ -r "$HOME/work/runs" ]; }'
    mut k52b SUB 'seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] &&' 'seen() { [ -d "$1" ] &&'
    mut k52 SUB '{ [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }' '{ [ -d "$1/out" ]; }'
    mut k52d3 SUB ' && reg "$1/done.txt" && reg "$1/out/progress.txt"; }' ' && reg "$1/out/progress.txt"; }'
    mut k52d4 SUB ' && reg "$1/done.txt" && reg "$1/out/progress.txt"; }' ' && reg "$1/done.txt"; }'
    mut k52 SUB 'seen "$d" || { echo "⛔ 못 읽는 gbthv1 폴더가 있다' 'true || { echo "⛔ 못 읽는 gbthv1 폴더가 있다'
    mut k52j SUB '{ [ -d "$d" ] || [ -L "$d" ]; } || continue; seen' '[ -d "$d" ] || continue; seen'
    mut k52g SUB '[ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && ' '[ ! -L "$HOME/work/runs/$a/out" ] && '
    mut k52h SUB '[ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && ' '[ ! -L "$HOME/work/runs/$a" ] && '
    mut k52i SUB '|| [ -L "$1/out/v1_uma_energies.json.sha256" ] ||' '||'
    mut f92e FET '{ ( set +f +C' '{ ( set +C'
    mut f92f FET 'unset -v GLOBIGNORE GIT_CONFIG_GLOBAL' 'unset -v GIT_CONFIG_GLOBAL'
    mut f92c FET '{ [ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; } ||' 'true ||'
    mut f92c FET '[ -d "$HOME/work/runs" ] && [ -r "$HOME/work/runs" ] && ' '[ -d "$HOME/work/runs" ] && '
    mut f92c2 FET '[ -r "$HOME/work/runs" ] && [ -x "$HOME/work/runs" ]; }' '[ -r "$HOME/work/runs" ]; }'
    mut f92b FET 'seen() { [ -d "$1" ] && [ -r "$1" ] && [ -x "$1" ] &&' 'seen() { [ -d "$1" ] &&'
    mut f92 FET '{ [ -d "$1/out" ] && [ -r "$1/out" ] && [ -x "$1/out" ]; }' '{ [ -d "$1/out" ]; }'
    mut f92d FET ' && reg "$1/done.txt" && reg "$1/out/progress.txt"; }' ' && reg "$1/out/progress.txt"; }'
    mut f92d2 FET ' && reg "$1/done.txt" && reg "$1/out/progress.txt"; }' ' && reg "$1/done.txt"; }'
    mut f92 FET 'seen "$d" || { echo "⛔ 못 읽는 gbthv1 폴더가 있다' 'true || { echo "⛔ 못 읽는 gbthv1 폴더가 있다'
    mut f92j FET '{ [ -d "$d" ] || [ -L "$d" ]; } || continue; seen' '[ -d "$d" ] || continue; seen'
    mut f92g FET '[ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && ' '[ ! -L "$HOME/work/runs/$a/out" ] && '
    mut f92h FET '[ ! -L "$HOME/work/runs/$a" ] && [ ! -L "$HOME/work/runs/$a/out" ] && ' '[ ! -L "$HOME/work/runs/$a" ] && '
    mut f92i FET '|| [ -L "$1/out/v1_uma_energies.json.sha256" ] ||' '||'
    mut g01 SUB0 '&& set +f && shopt' '&& shopt'
    mut g01 FET0 'unset -v GLOBIGNORE GIT_CONFIG_GLOBAL' 'unset -v GIT_CONFIG_GLOBAL'
    mut g02 FET0 'DRV_SHA=' '# 제출 블록 (## 2.) 지문 대조'$'\n''DRV_SHA='
    # ── GU-B (GT 처분표 · 사용자 12-21): §4 push 안 함 · 카드 두 칸 (U4) · push 블록 · 이력 파일 (V6) · 대상 링크 (V9) · h64 (V11)
    mut f95 FET ' && { git -C "$W" cat-file blob "$C0:$CARD" > "$TD/card.json" && python3 -I -c "$CR" "$TD/card.json" "gbthv1_$ID" "$S1" || {' ' && { true || {'
    mut f93d FET ' && { git -C "$W" cat-file blob "$C0:$CARD" > "$TD/card.json" && python3 -I -c "$CR" "$TD/card.json" "gbthv1_$ID" "$S1" || {' ' && { true || {'
    mut f95c FET '    if len(ks) != 1:' '    if not ks:'
    mut f95d FET '    if len(ks) != 1:' '    if len(ks) > 1:'
    mut f95b FET '(("런", r == rn), ' '(("런", True), '
    mut f95 FET '("봉인_sha256", s == sh),' '("봉인_sha256", True),'
    mut f95e FET '    if not (isinstance(r, str) and isinstance(s, str)):' '    if False:'
    mut f95f FET '"$TD/card.json" "gbthv1_$ID" "$S1"' '"$TD/card.json" "$(sed -n '"'"'s/.*"런": "\([^"]*\)".*/\1/p'"'"' "$TD/card.json" | head -1)" "$S1"'
    mut f94b FET ' && { ! git -C "$W" rev-parse -q --verify "refs/gbthv1/collect/$ID" > /dev/null 2>&1 || {' ' && { true || {'
    mut f94 FET 'git -C "$W" ls-tree -r --full-tree "$V" -- "$DST" > "$TD/tree"' 'git -C "$W" ls-tree -r --full-tree "$V" > "$TD/tree"'
    mut f94 FET '&& echo "→ push 블록 (§4-1) 앞에: ID=$ID DG=$DG" )' '&& git -C "$W" push -q --no-follow-tags origin "$V:refs/heads/$B" && echo "→ push 블록 (§4-1) 앞에: ID=$ID DG=$DG" )'
    mut f94 FET ' && { git -C "$W" update-ref "refs/gbthv1/collect/$ID" "$V" "" ||' ' && { true ||'
    mut f96 FET 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; }' 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ ! -L "$1" ] && [ -r "$1" ]; }; }'
    mut f96b FET 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; }' 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ -r "$1" ]; }; }'
    mut f96c FET 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } ||' 'reg() { { [ ! -e "$1" ]; } ||'
    mut f92d FET 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; }' 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ]; }; }'
    mut f96e FET 'case $? in 0) return 0;; 1) return 1;; esac;' 'case $? in 0) return 0;; *) return 1;; esac;'
    mut k53 SUB 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; }' 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ ! -L "$1" ] && [ -r "$1" ]; }; }'
    mut k53d SUB 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ ! -L "$1" ] && [ -r "$1" ]; }; }' 'reg() { { [ ! -e "$1" ] && [ ! -L "$1" ]; } || { [ -f "$1" ] && [ -r "$1" ]; }; }'
    mut k53c SUB 'case $? in 0) return 0;; 1) return 1;; esac;' 'case $? in 0) return 0;; *) return 1;; esac;'
    mut f97 FET '{ [ ! -L "$JD" ] && [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ] ||' '{ [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ] ||'
    mut f97b FET '{ [ ! -L "$JD" ] && [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ] ||' '{ [ ! -L "$JD" ] && [ ! -L "$JD/in" ] ||'
    mut f97c FET '{ [ ! -L "$JD" ] && [ ! -L "$JD/out" ] && [ ! -L "$JD/in" ] ||' '{ [ ! -L "$JD" ] && [ ! -L "$JD/out" ] ||'
    mut f97d FET '"${USER:-} $AC"' '"$USER $AC"'
    mut f98 FET 'o=$(sha256sum < "$1") && o=${o%% *}' 'o=$(sha256sum < "$1"; true) && o=${o%% *}'
    mut k54 SUB 'o=$(sha256sum < "$1") && o=${o%% *}' 'o=$(sha256sum < "$1"; true) && o=${o%% *}'
    mut j39 JUD 'o=$(sha256sum < "$1") && o=${o%% *}' 'o=$(sha256sum < "$1"; true) && o=${o%% *}'
    mut p08 PSH 'o=$(sha256sum < "$1") && o=${o%% *}' 'o=$(sha256sum < "$1"; true) && o=${o%% *}'
    mut p01d PSH '[ "$(git -C "$W" rev-list --parents -n 1 "$1" | wc -w)" = 2 ] && [ "$(git -C "$W" rev-parse -q --verify "$1^")" = "$2" ] ||' 'true ||'
    mut p01e PSH '! git -C "$W" cat-file -e "$2:$DST" 2>/dev/null && [ -n "$(git -C "$W" ls-tree -r --name-only "$1" -- "$DST")" ] && [ "$(git -C "$W" diff-tree --no-commit-id --name-only -r "$2" "$1" | LC_ALL=C sort)" = "$(git -C "$W" ls-tree -r --name-only "$1" -- "$DST" | LC_ALL=C sort)" ] ||' 'true ||'
    mut f70b PSH '| LC_ALL=C sort -u)" = 100644 ] ||' '| LC_ALL=C sort -u)" ] ||'
    mut p01b PSH '[ "$(git -C "$W" log -1 --format=%B "$1")" = "$MSG" ] ||' 'true ||'
    mut p01c PSH '[ "$(git -C "$W" log -1 --format='"'"'%an|%ae|%cn|%ce'"'"' "$1")" = "gbthv1|gbthv1@localhost|gbthv1|gbthv1@localhost" ] &&' 'true &&'
    mut p01 PSH '[ "$(dg "$1")" = "$DG" ] ||' 'true ||'
    mut p02 PSH '[ "$(dg "$1")" = "$DG" ] ||' 'true ||'
    mut p02b PSH ' && [[ $DG =~ ^[0-9a-f]{64}$ ]] ||' ' ||'
    mut p03 PSH '{ R=$(git -C "$W" rev-parse -q --verify "$LR^{commit}") || {' '{ R=$(git -C "$W" rev-parse -q --verify "$LR^{commit}"); true || {'
    mut p04 PSH ' && { ! git -C "$W" cat-file -e "$U:$DST" 2>/dev/null || {' ' && { true || {'
    mut p04b PSH 'if [ "$(dg "$U")" = "$DG" ]; then' 'if false; then'
    mut p06 PSH '{ git -C "$W" merge-base --is-ancestor "$P" "$U" ||' '{ true ||'
    mut f94 PSH 'mk() { [ "$U" = "$P" ] && { N=$R; return 0; };' 'mk() { [ "$U" = "$P" ] && false;'
    mut p05 PSH 'commit-tree "$T2" -p "$U"' 'commit-tree "$T2" -p "$P"'
    mut f94 PSH 'elif git -C "$W" update-ref -d "$LR" "$R" 2>/dev/null; then' 'elif true; then'
    mut j40d JUD '    if len(ks) != 1:' '    if not ks:'
    mut j40b JUD '("봉인_sha256", s == sh),' '("봉인_sha256", True),'
    mut j40g JUD '            raise ValueError("같은 키 두 번")'$'\n''        d[k] = v'$'\n''    return d'$'\n''try:'$'\n''    p, rn, sh' '            pass'$'\n''        d[k] = v'$'\n''    return d'$'\n''try:'$'\n''    p, rn, sh'
    mut j40 JUD '"$JT/card.json" "gbthv1_$ID" "$SHA" ||' '"$JT/card.json" "gbthv1_$ID" "$SHA" || git grep -qF "$SHA" HEAD -- "$CARD" ||'
    # ── GV (GU 처분표 · 사용자 12-22): 마지막 문 (§4 · §4-1) · 기록 보기 · 확인 글자 · 카드 재확인 · status · lease · 옛 §4 커밋 · F12 – F15 · F18
    mut f99 FET '{ gv "$V" "$TD" || {' '{ gv "$V" "$TD" || true || {'                                 # §4 가 마지막 문의 종료를 안 봄
    mut f94 FET '{ gv "$V" "$TD" || {' '{ { gv "$V" "$TD" && cat "$TD/view"; } || {'                   # §4 화면에 기록이 다 찍힘
    mut f105 FET "$GVPY"'"$2/gv.py" ' 'python3 -I -c "$GV" '                                         # 문을 '-c' 로 바로 (옛 python + C 로캘에서 시작도 못 함)
    mut f105 PSH "$GVPY"'"$2/gv.py" ' 'python3 -I -c "$GV" '
    mut f105 FET "$GVPY" 'python3 -I '                                                               # 화면 글을 로캘 부호로 (print 가 죽음)
    mut f105 PSH "$GVPY" 'python3 -I '
    mut x03 PSH0 'sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); ' ''                    # 부르는 글이 한쪽 블록만 다름
    mut p10 PSH '{ gv "$R" "$TP" || { cat "$TP/view"; false; }; }' '{ gv "$R" "$TP" || true; }'                             # push 블록이 마지막 문의 종료를 안 봄
    mut p10b PSH '{ gv "$R" "$TP" || {' '{ gv "$R" "$TP" || [ $? = 2 ] || {'
    mut p11 PSH '[ "$A" = "$VH" ] ||' '[ -n "$A" ] ||'
    mut p11 PSH '[ "$A" = "$VH" ] ||' '[[ $VH == "$A"* ]] ||'
    mut p12 PSH '[ "$A" = "$VH" ] ||' '[ -z "$A" ] || [ "$A" = "$VH" ] ||'                       # 빈 입력 (EOF) 통과
    mut p12 PSH '{ cat "$TP/view" || {' '{ head -n 30 "$TP/view" || {'                                      # 기록을 자름
    mut p13 PSH 'while [ -z "$A" ]; do IFS= read -r A || break;' 'for _ in 1; do IFS= read -r A || break;'
    mut p13 PSH 'A=${A//[[:space:]]/}; done;' 'done;'
    mut p14 PSH '"$TP/card.json" "gbthv1_$ID" "$S1" || {' '"$TP/card.json" "gbthv1_$ID" "$S1" || true || {'
    mut p14 PSH 'cat-file blob "$U:$CARD"' 'cat-file blob "$P:$CARD"'                              # 받은 끝이 아니라 옛 판의 카드
    mut p14b PSH '("status", st == "active")' '("status", True)'
    mut f95g FET '("status", st == "active")' '("status", True)'
    mut j40h JUD '("status", st == "active")' '("status", True)'
    mut j40i JUD '("status", st == "active")' '("status", st is None)'
    mut j40 JUD 'v.get("status", "active")' 'v.get("status")'                                     # status 칸이 없는 카드 (지금 카드) 를 막음
    mut p15 PSH ' --force-with-lease="refs/heads/$B:$U"' ''
    mut p16 PSH 'M2="Co-Authored-By: Claude Opus 5.5 ' 'M2="Co-Authored-By: Claude '                  # 커밋 메시지를 바꾸면 옛 §4 로 만든 로컬 커밋을 못 올린다
    mut f100 FET ' > "$TD/names" && LC_ALL=C' ' > "$TD/names"; LC_ALL=C' '[ "$(wc -l < RAW_SHA256SUMS)" = "$(ls -A | grep -vcx RAW_SHA256SUMS)" ] && ' ''
    mut f100b FET '[ "$(wc -l < RAW_SHA256SUMS)" = "$(ls -A | grep -vcx RAW_SHA256SUMS)" ] && ' ''
    mut j41 JUD '[ "$(sed -E '"'"'s/^[0-9a-f]{64}  //'"'"' RAW_SHA256SUMS | LC_ALL=C sort)" = "$(ls -A | grep -vx RAW_SHA256SUMS | LC_ALL=C sort)" ] && ' ''
    mut j41b JUD '[ "$(sed -E '"'"'s/^[0-9a-f]{64}  //'"'"' RAW_SHA256SUMS | LC_ALL=C sort)" = "$(ls -A | grep -vx RAW_SHA256SUMS | LC_ALL=C sort)" ]' '[ "$(wc -l < RAW_SHA256SUMS)" = "$(ls -A | grep -vcx RAW_SHA256SUMS)" ]'
    mut f101 FET ' && unset -v $LEV 2>/dev/null' ''
    mut f101 PSH ' && unset -v $LEV 2>/dev/null' ''
    mut j42 JUD ' && unset -v $LEV 2>/dev/null' ''
    mut f101c FET 'set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' 'set +f +C && shopt' ' && TD=$(mktemp -d) &&' ' && IFS=$'"'"' \t\n'"'"' && TD=$(mktemp -d) &&'   # IFS 를 GIT_* 를 푼 뒤에 되돌림 (이름 목록이 안 갈려 조용히 그대로 남는다)
    mut f101c PSH 'set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' 'set +f +C && shopt' ' && TP=$(mktemp -d) &&' ' && IFS=$'"'"' \t\n'"'"' && TP=$(mktemp -d) &&'
    mut j42b JUD 'set +f +C && IFS=$'"'"' \t\n'"'"' && shopt' 'set +f +C && shopt' ' && JT=$(mktemp -d) &&' ' && IFS=$'"'"' \t\n'"'"' && JT=$(mktemp -d) &&'
    mut f101b FET '2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE' '2>/dev/null || true || { echo "⛔ 부른 셸의 GLOBIGNORE'
    mut g01 FET0 'set +f +C' 'set +f'                                                              # §4 · §5 는 같은 파일에 두 번 쓰는 > 가 없어 동작은 같다 — 구조로 본다
    mut f102 PSH 'set +f +C' 'set +f'
    mut g01 JUD0 'set +f +C' 'set +f'
    mut p17 PSH 'shopt -u nocasematch nullglob' 'shopt -u nullglob'
    mut j44 JUD 'shopt -u nocasematch nullglob' 'shopt -u nullglob'
    mut g01 FET0 'shopt -u nocasematch nullglob' 'shopt -u nullglob'
    mut g01 PSH0 'set +f +C' 'set +f'
    mut g01 JUD0 ' failglob nocaseglob' ' nocaseglob'
    mut f104 FET 'LC_ALL=C grep -aqE -- "$1" "$2"' 'grep -aqE -- "$1" "$2"'
    mut x01 FET 'for s in [raw, b] +' 'for s in [raw] +'                                            # 파일 이름은 안 봄
    mut x03 FET0 '⟂⟨⟩"' '⟂⟨⟩‽"'                                                                   # 한쪽만 고친 글자 목록
    mut x03 PSH0 'or c in "\t\r\n"' 'or c in "\t\r\n\x1b"'
    mut x03 PSH0 '|progress\.json|' '|[a-z]+\.json|'                                               # 이름 규칙이 §4 와 다름
    mut x03b FET 'SYM = "§' 'SYM = "'
    mut x04 FET 'm[:2] != [b"100644", b"blob"] or ' ''
    mut x04 FET 'm[:2] != [b"100644", b"blob"]' 'm[1] != b"blob"'
    mut x04 FET 'not re.fullmatch(nm, n)' 'not re.match(nm, n)'
    mut x04 FET ' or "\uac00" <= c <= "\ud7a3"' ''
    mut x04 FET 'or c in "\t\r\n"' 'or c in "\t\n"'
    mut x04 FET 'enumerate(ls, 1) if odd(l)]' 'enumerate(ls, 1) if odd(l) and re.fullmatch(vw, n)]'
    mut x04 FET 't = b.decode("utf-8")' 't = b.decode("utf-8", "ignore")'
    mut x04 FET '        if n.endswith(".json"):' '        if False:'
    mut x04 FET 'raw is None or sorted(raw) != sorted(' 'raw is not None and sorted(raw) != sorted('
    mut x04 FET 'sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items())' 'set(raw) != set("%s  %s" % (h, n) for n, h in has.items())'
    mut x04 FET '    if not out:' '    if False:'
    mut x04 FET 'for x in bad[:40])' 'for x in bad)'
    mut x04 FET $'        return 1\n    print("\\n".join(out))' $'        return 0\n    print("\\n".join(out))'
    mut x04 FET 'push 안 함" % type(e).__name__); sys.exit(2)' 'push 안 함" % type(e).__name__); sys.exit(0)'
    mut x04 FET 'l.replace("\\", "\\\\")' 'l'
    mut x04 FET '.replace("\r", "\\r")' ''
    mut x04 FET 'ascii(n))' 'n)'
    # Codex GV 회신 (12-22) — 보낼 곳 (P0-1)
    mut p18 PSH '{ ours "$W" && ours "$W" --push || {' '{ true || {'
    mut p18 PSH ' && ours "$W" --push || {' ' || {'                                                 # 받는 주소만 봄
    mut p18h PSH ' && ours "$W" --push || {' ' || {'
    mut p18d PSH '{ ours "$W" && ours "$W" --push || {' '{ ours "$W" --push || {'                   # 보내는 주소만 봄
    mut p18b PSH ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''                               # 한 줄인지 안 봄 (우리 주소가 한 줄이라도 있으면 통과)
    mut p18c PSH ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''
    mut p18i PSH ' && [ "$(printf '"'%s\n'"' "$o" | wc -l)" = 1 ]' ''
    mut p18e PSH '--all origin 2>/dev/null) && [' '--all origin 2>/dev/null); ['                    # 조회 종료를 안 봄
    mut p18f PSH '--all origin 2>/dev/null) && [' '--all origin 2>/dev/null); ['
    mut p18g PSH '{ ours "$W" && ours "$W" --push || {' '{ true || {'
    # 올린 뒤 원격 끝 다시 읽기 (P0-1) · 정리는 따로 (P2-3)
    mut p19 PSH 'if [ "$RB" != "$N" ]; then' 'if false; then'
    mut p19 PSH 'if [ "$RB" != "$N" ]; then' 'if [ -z "$RB" ]; then'                                # 읽히기만 하면 확인으로
    mut p19b PSH 'if [ "$RB" != "$N" ]; then' 'if [ -n "$RB" ] && [ "$RB" != "$N" ]; then'          # 못 읽음을 확인으로
    mut p19b PSH 'RB=$(rb "$W");' 'RB=$N;'                                                          # 다시 안 읽음
    mut p20 PSH '; fi; } ) ||' '; fi; ! git -C "$W" rev-parse -q --verify "$LR" > /dev/null; } ) ||'   # 못 지움을 push 실패로
    mut p20 PSH ' 2>/dev/null; then echo "✅ 올렸다' '; then echo "✅ 올렸다'                         # git 오류 글 (잠금 파일의 홈 경로) 을 화면에
    # push 직전 글자 그대로 검사 (P1-1)
    mut p21 PSH '{ python3 -I -c "$RX" scan "${PV[@]}" "$TP/c" || {' '{ true || {'
    mut p21 PSH ' or v4_in(t)' ''
    mut p21b PSH ' or ips_in(t)' ''
    mut p21c PSH '("홈 경로", any(a in s for a in al))' '("홈 경로", False)'
    mut p21d PSH '("계정 이름", any(r.search(t) for r in nm))' '("계정 이름", False)'
    mut p21e PSH '("호스트 이름", any(r.search(t) for r in hs))' '("호스트 이름", False)'
    mut p21f PSH '(jstrs(raw) if b.endswith(".json") else [])' '[]'                                 # JSON 을 안 풂
    mut p21g PSH 'scan "${PV[@]}" "$TP/c" || {' 'scan "${PV[@]}" "$TP/c" || [ $? = 2 ] || {'        # 도구 오류를 '없음' 으로
    mut p23 PSH '|| MS="$MS 계정"' '|| true'
    mut p23b PSH '|| MS="$MS 호스트"' '|| true'
    mut p23c PSH '|| MS="$MS 짧은 호스트"' '|| true'
    mut p23d PSH '|| MS="$MS 주소"' '|| true'
    mut p23e PSH ' && [ -n "${IPS//[[:space:]]/}" ] || MS=' ' || MS='
    mut p23f PSH 'if not x.startswith("/") or os.path.normpath(x) == "/":' 'if False:'
    mut p24 PSH ' || exit 1; done < "$TP/t" )' ' || true; done < "$TP/t" )'
    mut p24b PSH ' && [ "$(ls -A "$TP/c" | wc -l)" = "$(wc -l < "$TP/t")" ]' ''
    # 다 보여 줬을 때만 확인 글자 (P1-2)
    mut p22 PSH '{ cat "$TP/view" || {' '{ cat "$TP/view" || true || {'
    mut p22b PSH '{ cat "$TP/view" || {' '{ { cat "$TP/view" || :; } || {'
    # 차례 · 같은 글
    OUL=$(grep -F ' && { ours "$W" && ours "$W" --push || {' <<< "$PSH0")$'\n'; RXL=$(grep -F ' && { python3 -I -c "$RX" scan "${PV[@]}" "$TP/c" || {' <<< "$PSH0")$'\n'; VWL=$(grep -F ' && { cat "$TP/view" || {' <<< "$PSH0")$'\n'
    mut p09 PSH0 "$OUL" '' ' && git --no-pager -C "$W" log' "$OUL"' && git --no-pager -C "$W" log'  # 보낼 곳을 push 바로 앞 줄이 아니라 그 앞에서
    mut p09 PSH0 "$RXL" '' "$VWL" "$VWL$RXL"                                                        # 글자 그대로 검사 앞에 기록을 보임
    mut x05 PSH0 ' or v4_in(t)' ''
    mut x05 FET0 '.exploded for a in mine}' ' for a in mine}'
    mut x05 PSH0 '"${USER:-} $AC"' '"$AC"'
    mut x05 PSH0 '(\.git)?/?$' '(\.git)?'
    mut x05 PSH0 'length(s) != 40' 'length(s) < 40'
    # P3 (NaN · Infinity) · 판정: origin 끝도 (P1-3) · 해시 없는 줄 (P2-2)
    mut x04 FET ', parse_constant=nan' ''
    mut j45 JUD 'git cat-file blob "$OT:$CARD" > "$JT/card_ot.json" && python3 -I -c "$CR" "$JT/card_ot.json" "gbthv1_$ID" "$SHA" ||' 'true ||'
    mut j45 JUD 'cat-file blob "$OT:$CARD"' 'cat-file blob "HEAD:$CARD"'
    mut j45b JUD '{ OD=$(git rev-parse -q --verify "$OT:$D") && [ "$OD" = "$(git rev-parse -q --verify "$CC:$D")" ] || {' '{ true || {'
    mut j45e JUD '{ OD=$(git rev-parse -q --verify "$OT:$D") && [ "$OD" =' '{ OD=$(git rev-parse -q --verify "$OT:$D"); [ -z "$OD" ] || [ "$OD" ='   # origin 끝에 폴더가 없으면 통과
    mut j45c JUD 'sha256sum --strict -c' 'sha256sum -c'
    mut j45d JUD '{ OD=$(git rev-parse -q --verify "$OT:$D") &&' '{ [ "$OT" = "$(git rev-parse HEAD)" ] && OD=$(git rev-parse -q --verify "$OT:$D") &&'   # 상관없는 커밋에도 멈춤
    # agy GV 회신 (12-23 · ⚑보조) — IPv6 찾기 (P2-2 · P1-1) · 물려받은 git 설정 (P2-1) · 서명 (P2-6) · JSON (P2-3)
    mut x01 FET ' + [y - 4 for _, y in g5])):' ')):'                                              # 앞에 16 진 말이 붙은 주소
    mut x01 FET 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = sorted(set(cut + [e]))'     # 뒤에 16 진 말이 붙은 주소
    mut x01 FET 'if N0.match(b, a, k) or N0.match(b, k + 2):' 'if N0.match(b, k + 2):'               # 왼쪽 낱말이 숫자로 시작하는지 안 봄
    mut x01 FET 'if N0.match(b, a, k) or N0.match(b, k + 2):' 'if N0.match(b, a, k):'                # 오른쪽 낱말
    mut x01 FET 'return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))' 'return True'
    mut x01 FET 'return bool(i and AN.match(b, i - 1)) or (' 'return ('                              # C++ 이름을 주소로 (오탐)
    mut x01 FET 'if n > 5 or (n > 1 and' 'if n > 7 or (n > 1 and'                                    # 안 줄인 주소를 안 봄
    mut x01 FET 'if n > 2 or not cpp(b, i, j, i + z):' 'if n > 2:'                                   # 콜론이 꼭 둘이면 다 이름으로
    mut f66k FET 'if n > 5 or (n > 1 and' 'if (n > 1 and'
    mut f66m FET 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = sorted(set(cut + [e]))'
    mut p21h PSH 'if n > 5 or (n > 1 and' 'if (n > 1 and'
    mut p21i PSH 'en = sorted(set(cut + [e] + [x + 4 for x in gx]))' 'en = sorted(set(cut + [e]))'
    mut x05 FET0 'if n > 2 or not cpp(' 'if n > 3 or not cpp('                                       # 네 곳 가운데 하나만 다른 글
    mut x04 FET ', object_pairs_hook=one' ''
    mut x04 FET '    if len(d) != len(kv):' '    if False:'
    mut x04 FET ', (dict, list)):' ', object):'
    HDN=${HD#*'nocaseglob && '}; HDN=${HDN%' && '}; HDO='{ unset GLOBIGNORE $(git rev-parse --local-env-vars) 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용) — 새 셸에서 다시"; false; }; }'   # 한 걸음짜리 옛 머리
    mut f106 FET 'GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM' 'GLOBIGNORE GIT_CONFIG_SYSTEM'
    mut f106 PSH 'GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM' 'GLOBIGNORE GIT_CONFIG_SYSTEM'
    mut f106b FET 'GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>' 'GIT_CONFIG_GLOBAL GIT_CONFIG_NOSYSTEM 2>'
    mut f106b PSH 'GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>' 'GIT_CONFIG_GLOBAL GIT_CONFIG_NOSYSTEM 2>'
    mut f106c FET "$HDN" "$HDO"
    mut f106c PSH "$HDN" "$HDO"
    mut f106d FET "$HDN" "$HDO"
    mut p25 PSH "$HDN" "$HDO"
    mut p25b PSH '{ ours "$W" && ours "$W" --push || {' '{ true || {'
    mut f107 FET ' -c commit.gpgsign=false)' ')'
    # 판정이 보는 회수 폴더 (P2-5) · 판정 표 (P3-7)
    mut j46 JUD '[ "$(git ls-tree -r "$CC" -- "$D" | awk '"'{print \$1}'"' | LC_ALL=C sort -u)" = 100644 ] ||' 'true ||'
    mut j46b JUD '[ "$(git ls-tree -r "$CC" -- "$D" | awk '"'{print \$1}'"' | LC_ALL=C sort -u)" = 100644 ] ||' 'true ||'   '[ -f "$f" ] && [ ! -L "$f" ] && ' ''   # 둘이 서로 뒷받침 (작업 트리의 링크 검사도 잡는다)
    mut j46b JUD '[ "$(git ls-tree -r "$CC" -- "$D" | awk '"'{print \$1}'"' | LC_ALL=C sort -u)" = 100644 ] ||' '! git ls-tree -r "$CC" -- "$D" | grep -q "^100755" ||'   # 실행 파일만 봄
    mut j46c JUD '[ -f "$f" ] && [ ! -L "$f" ] && ' '[ -f "$f" ] && '
    mut j46d JUD '[ -d "$D" ] && [ ! -L "$D" ] && ' '[ -d "$D" ] && '
    mut j47 JUD "grep -qxE 'RC=0 WALL_S" "grep -qxE 'RC=[0-9]+ WALL_S"
    mut j47b JUD '[ "$(grep -c '"''"' "$D/done.txt")" = 1 ] && ' ''
    mut j47c JUD ' && grep -qxF "sealed_sha256=$SHA" "$D/progress.txt"' ''
    mut j47d JUD '[ "$(grep -c '"'^sealed_sha256='"' "$D/progress.txt")" = 1 ] && ' ''
    mut j47e JUD " && grep -qx 'verdict=봉인 끝' \"\$D/progress.txt\"" ''
    mut j47f JUD '"$D/progress.txt" || { echo "⛔ 회수본의' '"$D/progress.txt" || [ ! -e "$D/progress.txt" ] || { echo "⛔ 회수본의'   # 없으면 지나감
    mut j47g JUD ' PREFLIGHT_RC=0 DRIVER_RC=0'"'" ' PREFLIGHT_RC=[0-9]+ DRIVER_RC=0'"'"
    mut j48 JUD "$JRX" ' || true'
    mut j48b JUD "$JRS" 'json.load(open(sys.argv[1], encoding="utf-8"))'                             # 표가 읽히기만 하면
    mut j48c JUD "$JRS" 'json.load(open(sys.argv[1], encoding="utf-8"))'
    mut j48d JUD 'json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass") is' 'bool(json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass")) is'   # 참값 꼴이면 다
    mut j48e JUD 'json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass") is' 'bool(json.load(open(sys.argv[1], encoding="utf-8")).get("V1_pass")) is'
    mut j48f JUD '{ { [ ! -e "$O" ] && [ ! -L "$O" ]; } ||' '{ [ ! -e "$O" ] ||'
    mut j49 JUD 'GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM' 'GLOBIGNORE GIT_CONFIG_SYSTEM'
    mut j49b JUD "$HDN" "$HDO"
    mut j49c JUD "$HDN" "$HDO"
    red=0; tot=0; declare -A MB0=()
    for i in "${!MT[@]}"; do
      tgt=${MT[$i]}; var=${MV[$i]}; old=${MO[$i]}; new=${MN[$i]}
      want "$tgt" || continue
      tot=$((tot+1)); orig=${!var}; mb=${orig/"$old"/"$new"}
      if [ "$mb" = "$orig" ]; then echo "  ⚠ 변이 $tot ($tgt · $var) — 찾을 글이 블록에 없다: $(printf '%s' "$old" | head -c 60)"; continue; fi
      old2=${MO2[$i]}; new2=${MN2[$i]}
      if [ -n "$old2" ]; then mb2=${mb/"$old2"/"$new2"}; if [ "$mb2" = "$mb" ]; then echo "  ⚠ 변이 $tot ($tgt · $var) — 둘째 찾을 글이 블록에 없다: $(printf '%s' "$old2" | head -c 60)"; continue; fi; mb=$mb2; fi
      b0=$bad; ok0=$ok; F0=$FAILED
      if [ -z "${MB0[$tgt]+x}" ]; then $tgt > "$T/base_$tgt.log" 2>&1; MB0[$tgt]=$((bad-b0)); bad=$b0; ok=$ok0; FAILED=$F0; fi
      if [ "${MB0[$tgt]}" != 0 ]; then echo "  ⚠ 변이 $tot ($tgt · $var) — 고치지 않은 블록에서도 $tgt 가 빨강이다 (기준선) · 세지 않음"; continue; fi
      printf -v "$var" '%s' "$mb"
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
m15 계산 프로세스 조회 실패 무시 ‖ [ "$APPS_RC" = 0 ] || { say "⛔ nvidia-smi 계산 프로세스 조회 실패 (종료 $APPS_RC ‖ true || { say "⛔ nvidia-smi 계산 프로세스 조회 실패 (종료 $APPS_RC
m16 GPU 장 수 검사 끔 ‖ [ "$n" = 1 ] || { say "⛔ 보이는 GPU ‖ true || { say "⛔ 보이는 GPU
m17 GPU 이름 검사 끔 ‖ case $name in *"$GPU_NAME"*) ;; ‖ case $name in *) ;;
m18 카드 합계 문턱 끔 ‖ && [ "$used" -le "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; } ‖ && [ "$big" = 0 ]; }
m19 카드 합계 경계 (≤ → <) ‖ [ "$used" -le "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; } ‖ [ "$used" -lt "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; }
m20 프로세스 문턱 끔 ‖  && [ "$big" = 0 ]; } ‖ ; }
m21 프로세스 경계 (< → ≤) ‖ if (f[2] + 0 >= m) c++ ‖ if (f[2] + 0 > m) c++
m22 메모리 모름 검사 끔 ‖ if [ "$unk" != 0 ]; then ‖ if false; then
m23 카드 합계 정수 꼴 검사 끔 (프로세스 표 · 7 자리 0003812 통과 · GN P2-3) ‖ { int6 "$used" && [ "$used" -le "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; } ‖ { [ "$used" -le "$GPU_TOTAL_MAX" ] && [ "$big" = 0 ]; }
m24 tmux 사본 검사 끔 ‖ if [ "$1" = check ] && tmux has-session -t "=$SESSION" 2>/dev/null; then ‖ if false; then
m25 tmux 이름 앞자리 맞춤 (= 빠짐) ‖ tmux has-session -t "=$SESSION" ‖ tmux has-session -t "$SESSION"
m26 도는 드라이버 검사 끔 ‖ | grep -qE "/work/runs/${SESSION}_[^/]*/out$"; then ‖ | grep -q NEVER_MATCH; then
m27 드라이버 검사가 python 아닌 것도 셈 ‖ case "$(cat /proc/"$x"/comm 2>/dev/null)" in python*) ;; *) continue;; esac ‖ :
m28 다른 실행기 검사 끔 ‖ if argv_is "$x" /run_gb_theta_uma_kgy.sh --run; then ‖ if false; then
m29 실행기가 자기를 셈 ‖ [ "$x" = "$$" ] && continue ‖ :
m30 봉인된 폴더 검사 끔 (무효 런 아닌 봉인 폴더도 지나감) ‖ (봉인은 한 번)"; return 1 ‖ (봉인은 한 번)"; continue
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
m55 메모리 모름을 옛 꼴로 (쉼표 없는 줄을 못 봄 · GL R17) ‖ unk=$(printf '%s\n' "$APPS" | awk 'NF > 0 && !/^[ \t]*[0-9]+,[ \t]*[0-9]+[ \t]*$/ {c++} ‖ unk=$(printf '%s\n' "$APPS" | awk -F', *' 'NF >= 2 && $2 !~ /^[0-9]+$/ {c++}
m56 카드 조회 한도 빠짐 (GL R17) ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,memory.used,memory.total ‖ nvidia-smi --query-gpu=index,name,memory.used,memory.total
m57 계산 프로세스 조회 한도 빠짐 (GL R17 · 검사 · 실행 중 같은 apps_q) ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-compute-apps ‖ nvidia-smi --query-compute-apps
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
m70 실행 중 카드 표본 한도 빠짐 (GL R17) ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,memory.used ‖ nvidia-smi --query-gpu=index,memory.used
m72 node.txt GPU 줄 한도 빠짐 (GL R17) ‖     timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,driver_version ‖     nvidia-smi --query-gpu=index,name,driver_version
m73 제한 갈래가 종료 코드를 안 봄 (종료 2 + 그 문구도 통과) ‖ [ "$APPS_RC" = 1 ] && { [ "$APPS" ‖ { [ "$APPS"
m74 제한 갈래가 문구를 안 봄 (종료 1 다른 오류도 통과) ‖ { [ "$APPS" = "$RESTRICTED_MSG" ] || [ "$APPS" = "$RESTRICTED_MSG"$'\n' ]; } ‖ true
m75 제한 갈래 합계 문턱 끔 ‖ [ "$used" -le "$GPU_TOTAL_MAX" ]; } || ‖ true; } ||
m76 제한 갈래 사용률 문턱 끔 (표본마다) ‖  && [ "$u" -le "$UTIL_MAX" ]; } || ‖ ; } ||
m77 사용률 경계 (≤ → <) ‖ [ "$u" -le "$UTIL_MAX" ]; } || ‖ [ "$u" -lt "$UTIL_MAX" ]; } ||
m78 표본마다 메모리 문턱 끔 (첫 조회만 보던 옛 꼴 · GN P1-2) ‖ { [ "$m" -le "$GPU_TOTAL_MAX" ] && [ "$u" ‖ { [ "$u"
m79 표본 정수 꼴 검사 끔 (두 칸) ‖ { int6 "$m" && int6 "$u"; } || ‖ { true; } ||
m80 표본 조회 실패 무시 ‖ { say "⛔ GPU 표본 조회 실패 (표본 $i · 제한 갈래 · 메모리 + 사용률 · 오류 또는 ${SMI_T} 초 넘김) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1; } ‖ true
m81 표본 조회 한도 빠짐 ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=memory.used,utilization.gpu ‖ nvidia-smi --query-gpu=memory.used,utilization.gpu
m82 표본 수를 seq 로 (seq 실패 = 0 개 · 옛 꼴 · GN P1-2) ‖ for ((i = 1; i <= UTIL_N; i++)); do ‖ for i in $(seq "$UTIL_N"); do
m83 표본 간격 빠짐 ‖       if [ "$i" -gt 1 ]; then ‖       if false; then
m84 node.txt 에 제한 갈래 줄 안 적음 ‖     if [ "$GPU_MODE" = restricted ]; then ‖     if false; then
m85 chain.log 에 제한 갈래 줄 안 적음 ‖ [ "$GPU_MODE" = restricted ] || return 0 ‖ return 0
m86 실행 중 표본이 제한 문구에서 사용률로 안 감 ‖       if restricted; then ‖       if false; then
m87 실행 중 사용률 표본 한도 빠짐 ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,utilization.gpu ‖ nvidia-smi --query-gpu=index,utilization.gpu
m88 결박 탐침 KILL 빠짐 (GM P3) ‖ timeout -k "$BIND_K" "$BIND_T" ‖ timeout "$BIND_T"
m89 카드 조회 KILL 빠짐 (GM P3) ‖ timeout -k "$SMI_K" "$SMI_T" nvidia-smi --query-gpu=index,name,memory.used,memory.total ‖ timeout "$SMI_T" nvidia-smi --query-gpu=index,name,memory.used,memory.total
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
m102 표본 수 3 개 검사 끔 (UTIL_N 0 · 1 통과 · GN P1-2) ‖ [ "$nv" -ge 3 ] || ‖ [ "$nv" -ge 0 ] ||
m103 유효 표본 세기 끔 ‖       nv=$((nv + 1)) ‖       :
m104 간격 sleep 실패 무시 (GN P1-2) ‖ sleep "$UTIL_EVERY" || { say "⛔ 표본 간격 대기 (sleep $UTIL_EVERY) 실패 — 제한 갈래 표본을 못 모은다 · 계속이면 이 화면을 보내 주세요"; return 1; } ‖ sleep "$UTIL_EVERY"
m105 표본마다 메모리 경계 (≤ → <) ‖ { [ "$m" -le "$GPU_TOTAL_MAX" ] ‖ { [ "$m" -lt "$GPU_TOTAL_MAX" ]
m106 표본 메모리 칸 정수 꼴 안 봄 (7 자리 통과) ‖ { int6 "$m" && int6 "$u"; } || ‖ { int6 "$u"; } ||
m107 표본 사용률 칸 정수 꼴 안 봄 (7 자리 통과) ‖ { int6 "$m" && int6 "$u"; } || ‖ { int6 "$m"; } ||
m108 정수 꼴 자릿수 한도 끔 (^[0-9]+$ · GN P2-3) ‖ int6() { [[ $1 =~ ^[0-9]{1,6}$ ]]; } ‖ int6() { [[ $1 =~ ^[0-9]+$ ]]; }
m109 양끝 빈칸 안 뗌 ‖ trim_sp() { local x=$2; x=${x#"${x%%[! ]*}"}; printf -v "$1" '%s' "${x%"${x##*[! ]}"}"; } ‖ trim_sp() { printf -v "$1" '%s' "$2"; }
m110 빈칸을 다 지움 (옛 tr -d ' ' 꼴 · '2 1' → 21 · GN P2-3) ‖ trim_sp() { local x=$2; x=${x#"${x%%[! ]*}"}; printf -v "$1" '%s' "${x%"${x##*[! ]}"}"; } ‖ trim_sp() { printf -v "$1" '%s' "${2// /}"; }
m111 쉼표 없는 표본 (칸 하나) 허용 ‖       case $s in *,*) trim_sp m ‖       case $s in *) trim_sp m
m112 표본 끝 줄바꿈 둘 이상 지움 (명령 치환 꼴) ‖ 0) s=${s%$'\n'}   # ‖ 0) while [ "${s%$'\n'}" != "$s" ]; do s=${s%$'\n'}; done   #
m113 판독기가 끝 줄바꿈을 지움 (명령 치환 꼴 · 제한 문구 + 빈 줄 · 표본 + 빈 줄이 통과 · GN P2-3) ‖ printf -v "$1" '%b' "$_e" ‖ printf -v "$1" '%s' "$(printf '%b' "$_e")"
m114 제한 문구 끝 줄바꿈 하나도 거부 ‖  || [ "$APPS" = "$RESTRICTED_MSG"$'\n' ]; } ‖ ; }
m115 카드 합계 정수 꼴 검사 끔 (제한 갈래 · 7 자리 통과) ‖ { int6 "$used" && [ "$used" -le "$GPU_TOTAL_MAX" ]; } || ‖ { [ "$used" -le "$GPU_TOTAL_MAX" ]; } ||
m116 node.txt 에 드라이버 직전 갈래 안 적음 (GN P2-4) ‖   gpu_node_last   # GN P2-4 ‖   :   # GN P2-4
m117 드라이버 직전 제한 갈래를 프로세스 표로 적음 ‖       restricted) echo "GPU 제한 갈래 (드라이버 직전) ‖       xrestricted) echo "GPU 제한 갈래 (드라이버 직전)
m118 실행 중 카드 메모리 표본 실패 안 적음 (GN P2-4) ‖ else smp_fail "카드 메모리 ‖ else : "카드 메모리
m119 실행 중 사용률 표본 실패 안 적음 (GN P2-4) ‖ else smp_fail "카드 사용률 ‖ else : "카드 사용률
m120 실행 중 계산 프로세스 표본 실패 안 적음 (GN P2-4) ‖         smp_fail "계산 프로세스 (종료 $APPS_RC$( ‖         : "계산 프로세스 (종료 $APPS_RC$(
m121 표본 실패 줄을 안 씀 (시각 · 상태) ‖     echo "[$(date '+%F %T')] GPU 표본 실패 — $1 (실행 중 · 멈추지 않는다)" >> chain.log ‖     :
m122 실행 중 카드 메모리 표본 꼴 안 봄 (꼴 다른 줄을 그대로 적음) ‖ [ "$rd" = 0 ] && [[ $g =~ ^[0-9]+,\ *[0-9]{1,6}$ ]]; then printf '%s\n' "$g" >> gpumem.csv ‖ [ "$rd" = 0 ]; then printf '%s\n' "$g" >> gpumem.csv
m123 실행 중 사용률 표본 꼴 안 봄 ‖ [ "$rd" = 0 ] && [[ $g =~ ^[0-9]+,\ *[0-9]{1,6}$ ]]; then printf '%s\n' "$g" >> gpu_util.csv ‖ [ "$rd" = 0 ]; then printf '%s\n' "$g" >> gpu_util.csv
m124 판독기 바이트 검사 끔 (NUL 이 빠진 글이 문구 · 값으로 · GP P2-3) ‖ 0a|2[0-9a-f]|[3-6][0-9a-f]|7[0-9a-e]) _e+="\\x$_b";; *) return 2;; ‖ *) _e+="\\x$_b";;
m125 판독기가 od 실패에도 끝 표지를 붙임 (짧게 읽고 실패한 '8000, 3' 이 통과 · GQ P1-1 · GR P1-3) ‖ _h=$(LC_ALL=C od -An -v -tx1 2>/dev/null < "$2" && printf '#') || return 1 ‖ _h=$(LC_ALL=C od -An -v -tx1 2>/dev/null < "$2"; printf '#') || return 1
m126 카드 조회 판독 반환 안 봄 (GQ P1-1) ‖ smi_read q "$SMI_D/q"; rd=$? ‖ smi_read q "$SMI_D/q"; rd=0
m127 카드 조회 못 읽음을 따로 안 알림 (GQ P1-1) ‖ *) say "⛔ nvidia-smi 카드 조회 출력을 못 읽었다 (열기 · 읽기 실패 — 짧게 읽힌 값을 쓰지 않는다 · GQ P1-1) — GPU 를 못 본다 · 계속이면 이 화면을 보내 주세요"; return 1;; ‖ *) ;;
m128 계산 프로세스 판독 실패를 빈 표로 (드라이버가 뜬다 · GQ P1-1) ‖ *) say "⛔ nvidia-smi 계산 프로세스 조회 출력을 못 읽었다 (열기 · 읽기 실패 — 빈 표로 읽지 않는다 · GQ P1-1) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;; ‖ *) ;;
m129 계산 프로세스 NUL 출력을 빈 표로 (GP P2-3) ‖ 2) say "⛔ nvidia-smi 계산 프로세스 조회 출력에 NUL · 제어 바이트 (인쇄 가능한 ASCII · 줄바꿈 밖) 가 있다 — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;;   # GP P2-3 ‖ 2) ;;   # GP P2-3
m130 표본 못 읽음을 따로 안 알림 (GQ P1-1) ‖ *) say "⛔ GPU 표본 출력을 못 읽었다 (표본 $i · 제한 갈래 · 열기 · 읽기 실패 — 짧게 읽힌 값을 쓰지 않는다 · GQ P1-1) — 남의 계산을 못 가린다 · 계속이면 이 화면을 보내 주세요"; return 1;; ‖ *) ;;
m131 표본 판독 반환 안 봄 (실패해도 그 글을 칸으로 · GQ P1-1) ‖ smi_read s "$SMI_D/s"; rd=$?; m=""; u="" ‖ smi_read s "$SMI_D/s"; rd=0; m=""; u=""
m132 실행 중 실패 까닭에 '못 읽음' 안 적음 (GQ P1-1) ‖ case $2 in 1) printf ' · 못 읽음';; ‖ case $2 in 1) ;;
m133 실행 중 계산 프로세스 판독 반환 안 봄 (못 읽은 출력을 빈 표로 · 실패 줄 없음 · GQ P1-1) ‖ elif [ "$APPS_RC" = 0 ] && [ "$APPS_RD" = 0 ]; then ‖ elif [ "$APPS_RC" = 0 ]; then
m134 실행 중 계산 프로세스 실패 까닭 '못 읽음' 빠짐 ‖ *) echo ' · 못 읽음';; esac))" ‖ *) ;; esac))"
m135 무효 런 빼기 끔 (무효 런이 있으면 늘 멈춤 · 카드 개정 5) ‖ if [ -n "$v" ] && [ -f "$f" ] && [ ! -L "$f" ] ‖ if false && [ -f "$f" ] && [ ! -L "$f" ]
m136 무효 런 봉인 sha256 안 봄 (이름만 같으면 빼 다른 봉인이 숨는다) ‖ [ "$(sha256sum < "$f" 2>/dev/null | cut -c1-64)" = "$v" ]; then ‖ true; then
m137 무효 런 봉인이 링크여도 뺌 ‖ [ -f "$f" ] && [ ! -L "$f" ] && [ "$(sha256sum < "$f" 2>/dev/null ‖ [ -f "$f" ] && [ "$(sha256sum < "$f" 2>/dev/null
m138 무효 목록 같은 이름 두 줄도 뺌 ‖ [ "$c" = 1 ] && [[ $v =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$v" ‖ [ "$c" -ge 1 ] && [[ $v =~ ^[0-9a-f]{64}$ ]] && printf '%s' "$v"
m139 무효 런 목록 비움 (진짜 무효 런 이름이 그냥 봉인 폴더로) ‖ VOID_RUNS='gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e' ‖ VOID_RUNS=''
m140 깨진 링크 봉인을 안 셈 (옛 ls -d 는 셌다) ‖ [ -e "$f" ] || [ -L "$f" ] || continue ‖ [ -e "$f" ] || continue
m141 판독기 끝 표지 없음 (표지를 못 찾아 늘 못 읽음 — 정상 표도 멈춤 · GR P1-3) ‖ < "$2" && printf '#') || return 1 ‖ < "$2") || return 1
m142 판독기가 here-string 읽기 반환을 안 봄 (임시 입력 실패 → 빈 표 · GR P1-3 · 옛 꼴) ‖ read -r -d '#' -a _a <<< "$_h" || return 1 ‖ read -r -d '#' -a _a <<< "$_h"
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
g22 판정 핀 PIN_PATHS 차례를 바꿈 (GP P2-4) ‖ PIN_PATHS='{' '.join(b['code'])}' ‖ PIN_PATHS='{' '.join(sorted(b['code']))}'
g23 판정 핀 자리를 안 봄 (낡음 · 표지 없음을 못 알아봄 · GP P2-4) ‖ for k in ("submit", "collect", "judge", "table")} ‖ for k in ("submit", "collect", "table")}
g24 무효 런 개정 status active 검사 끔 (GR-B) ‖ if not (isinstance(st, str) and st.split(None, 1)[:1] == ["active"]): ‖ if False:
g25 무효 런 결정 active 검사 끔 ‖ if not isinstance(did, str) or len(hit) != 1 or hit[0].get("decision_state") != "active": ‖ if not isinstance(did, str) or len(hit) != 1:
g26 무효 런 결정 statement 대조 끔 (GS-B 결정당 한 쌍 줄) ‖ if names != [n] or shas != [h]: ‖ if False:
g27 실행기 VOID_RUNS = 카드 대조 끔 ‖ if rv[0] != void_text(voids): ‖ if False:
g29 제출 블록에 VOID 안 씀 ‖ PIN_CODE='{pin_code}'\n{void}\n{MARKS['submit'][1]}") ‖ PIN_CODE='{pin_code}'\n{MARKS['submit'][1]}")
g30 회수 블록에 VOID 안 씀 ‖ CK={b['ck']}\n{void}\n{MARKS['collect'][1]}") ‖ CK={b['ck']}\n{MARKS['collect'][1]}")
g31 판정 블록에 VOID 안 씀 ‖ PIN_PATHS='{' '.join(b['code'])}'\n{void}\n{MARKS['judge'][1]}" ‖ PIN_PATHS='{' '.join(b['code'])}'\n{MARKS['judge'][1]}"
g32 핀표에 무효 런 줄 안 씀 ‖ rows.append(f"| 무효 런 `{n}` | ‖ (f"| 무효 런 `{n}` |
g33 결정 원장을 같은 키 검사 없이 읽음 (GS-B · GR P2-3 — proposed 다음 active 를 마지막 값으로 · GU-C: GU-B V7 뒤 읽는 줄 dj = … 로 옮김) ‖ dj = json.load(open(p(DECISIONS_REL), encoding="utf-8"), object_pairs_hook=_nodup) ‖ dj = json.load(open(p(DECISIONS_REL), encoding="utf-8"))
g34 무효 런 개정 status 를 앞자리로 (active_pending 받음) ‖ st.split(None, 1)[:1] == ["active"] ‖ st.startswith("active")
g35 결정 statement 의 런 이름 개수 · 같음 안 봄 ‖ if names != [n] or shas != [h]: ‖ if shas != [h]:
g36 결정 statement 의 64 자 16 진 개수 · 같음 안 봄 ‖ if names != [n] or shas != [h]: ‖ if names != [n]:
g37 결정당 한 쌍 대신 옛 '문장 어딘가에 있다' (짝 맞바꿈 받음) ‖ if names != [n] or shas != [h]: ‖ if n not in stmt or h not in stmt:
g38 런 이름 토큰 뒤 경계 끔 (GT-B · 이름 뒤 숫자 · 글자 받음) ‖ [0-9]{6}(?![0-9A-Za-z_])", re.I) ‖ [0-9]{6}", re.I)
g39 런 이름 토큰 앞 경계 끔 (xgbthv1_… 받음) ‖ RUN_TOK = re.compile(r"(?<![0-9A-Za-z_])gbthv1_ ‖ RUN_TOK = re.compile(r"gbthv1_
g40 런 이름 대소문자 무시 끔 (대문자 다른 이름을 안 셈) ‖ [0-9]{6}(?![0-9A-Za-z_])", re.I) ‖ [0-9]{6}(?![0-9A-Za-z_])")
g41 64 자 16 진 토큰 앞 경계 끔 (65 자의 뒤 64 자 받음 · 경계 = 글자 · 숫자 · _ — GU-C: GU-B V7 뒤 글로 옮김) ‖ HEX_TOK = re.compile(r"(?<![0-9A-Za-z_])[0-9A-Fa-f]{64} ‖ HEX_TOK = re.compile(r"[0-9A-Fa-f]{64}
g42 64 자 16 진 토큰 뒤 경계 끔 (65 자의 앞 64 자 받음 · 경계 = 글자 · 숫자 · _ — GU-C: GU-B V7 뒤 글로 옮김) ‖ [0-9A-Fa-f]{64}(?![0-9A-Za-z_])") ‖ [0-9A-Fa-f]{64}")
g43 대문자 64 자 16 진을 안 셈 (둘째 해시 놓침 · GU-C: GU-B V7 뒤 글로 옮김) ‖ [0-9A-Fa-f]{64}(?![0-9A-Za-z_])") ‖ [0-9a-f]{64}(?![0-9A-Za-z_])")
g44 런 이름을 소문자로 모아 세지 않음 (같은 이름 대문자 = 둘) ‖ names = sorted({x.lower() for x in RUN_TOK.findall(stmt)}) ‖ names = sorted(set(RUN_TOK.findall(stmt)))
g45 봉인 sha256 을 소문자로 모아 세지 않음 (같은 해시 대문자 = 둘) ‖ shas = sorted({x.lower() for x in HEX_TOK.findall(stmt)}) ‖ shas = sorted(set(HEX_TOK.findall(stmt)))
g46 '무효_런' 빈 목록 받음 (무효 런 요구가 조용히 사라짐) ‖ if len(rows) != 1: ‖ if len(rows) > 1:
g47 체크포인트 원장을 같은 키 검사 없이 읽음 ‖ led = json.load(open(p(LEDGER_REL), encoding="utf-8"), object_pairs_hook=_nodup) ‖ led = json.load(open(p(LEDGER_REL), encoding="utf-8"))
g48 기준_체크포인트 꼴 검사 끔 (사전 아님 → AttributeError) ‖ if not isinstance(led, dict): ‖ if False:
g49 무효 런 결정 statement 글 검사 끔 (TypeError) ‖         if not isinstance(stmt, str): ‖         if False:
g50 판 결정 statement 글 검사 끔 (TypeError) ‖     if not isinstance(st, str): ‖     if False:
g51 VOID_RUNS 줄 끝 고정 끔 (GU V7 · agy GT P2-8) ‖ rv = re.findall(r"^VOID_RUNS='([^']*)'[ \t]*(?:#[^\n]*)?$", run_text, re.M) ‖ rv = re.findall(r"^VOID_RUNS='([^']*)'", run_text, re.M)
g52 VOID_RUNS 대입 수 검사 끔 (GU V7) ‖ if len(re.findall(r"(?m)^[ \t]*VOID_RUNS=|;[ \t]*VOID_RUNS=", run_text)) != 1: ‖ if False:
g53 카드 최상위 꼴 검사 끔 (GU V7 · agy GT P2-9) ‖     if not isinstance(card, dict): ‖     if False:
g54 결정 원장 최상위 · decisions 꼴 검사 끔 (GU V7) ‖     if not isinstance(decs, list): ‖     if False:
g55 GK 핀 파일 최상위 꼴 검사 끔 (GU V7) ‖         if not isinstance(gk, dict): ‖         if False:
g56 64 자 16 진 토큰 앞 경계에 _ 없음 (GU V7 · agy GT P3-6) ‖ HEX_TOK = re.compile(r"(?<![0-9A-Za-z_]) ‖ HEX_TOK = re.compile(r"(?<![0-9A-Za-z])
g57 64 자 16 진 토큰 뒤 경계에 _ 없음 (GU V7) ‖ [0-9A-Fa-f]{64}(?![0-9A-Za-z_])") ‖ [0-9A-Fa-f]{64}(?![0-9A-Za-z])")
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
chk "구조: 네 블록 (제출 · 회수 · push · 판정) 첫 줄 set +H" eval '[ "$(head -1 <<< "$SUB0")" = "set +H" ] && [ "$(head -1 <<< "$FET0")" = "set +H" ] && [ "$(head -1 <<< "$PSH0")" = "set +H" ] && [ "$(head -1 <<< "$JUD0")" = "set +H" ]'
chk "구조: 네 블록 bash -n" eval 'bash -n <(printf "%s\n" "$SUB0") && bash -n <(printf "%s\n" "$FET0") && bash -n <(printf "%s\n" "$PSH0") && bash -n <(printf "%s\n" "$JUD0")'
chk "구조: 둘째 줄 — 제출 'GPU run (CPU 계산 아님)' · 회수 '검사용 · run 아님' (push 안 함) · push 'push (kgy · 회수 블록 §4 뒤' · 판정 '클라우드'" eval 'sed -n 2p <<< "$SUB0" | grep -q "^# GPU run (CPU 계산 아님)" && sed -n 2p <<< "$FET0" | grep -q "^# 검사용 · run 아님 .* 로컬 커밋까지 · push 안 함" &&
  sed -n 2p <<< "$PSH0" | grep -q "^# push (kgy · 회수 블록 §4 뒤" && sed -n 2p <<< "$JUD0" | grep -q "^# 클라우드"'
chk "구조: 받는 가지 — 제출 (§2 · 얼림) = $SBR · 회수 · push · 판정 = $BR (GV)" eval 'grep -q "^B=$SBR;" <<< "$SUB0" && grep -q "^B=$BR;" <<< "$FET0" && grep -q "^B=$BR;" <<< "$PSH0" && grep -q "^B=$BR;" <<< "$JUD0" && ! grep -qF "$SBR" <<< "$FET0$PSH0$JUD0"'
chk "구조: 핀 = 생성기가 V1 을 낸 코드 판에서 낸 값 (핀과 같은 판을 꺼낸 폴더 · theta_v1_kgy_pins.py --check 0 — 손으로 쓴 핀 없음)" eval 'rm -rf "$T/pinrepo"; cp -a "$T/src" "$T/pinrepo" && cp "$REPO"/tools/wad/*.py "$T/pinrepo/tools/wad/" && code_at_pins "$T/pinrepo" &&
  for f in db/governance/decisions.json kb/reviews/codex_GK_evidence_2026_12_15/pins.json; do mkdir -p "$T/pinrepo/${f%/*}" && cp "$REPO/$f" "$T/pinrepo/$f" || false; done && "$PY3" -I "$REPO/$GEN" --check --repo "$T/pinrepo" > /dev/null'
chk "구조: push 는 push 블록 (§4-1) 마지막 줄에만 (인증 줄 뒤 다른 줄 없음 · 정리는 같은 줄 && · 괄호 안 · 대조한 SHA \$N · 태그 안 보냄 --no-follow-tags · GN P2-1 · 받은 끝 \$U 일 때만 --force-with-lease · GV) · 제출 · 회수 · 판정 블록엔 push 없음 (GU)" eval '[ "$(grep -cF "git -C \"\$W\" push" <<< "$PSH0")" = 1 ] &&
  tail -1 <<< "$PSH0" | grep -qF " && git -C \"\$W\" push --no-follow-tags --force-with-lease=\"refs/heads/\$B:\$U\" origin \"\$N:refs/heads/\$B\" && { RB=\$(rb \"\$W\"); if [ \"\$RB\" != \"\$N\" ]; then echo \"⚠ push 는 받아들여졌다 " &&
  tail -1 <<< "$PSH0" | grep -qF "; elif git -C \"\$W\" update-ref -d \"\$LR\" \"\$R\" 2>/dev/null; then echo \"✅ 올렸다 — " && tail -1 <<< "$PSH0" | grep -qF "; else echo \"✅ 올렸다 — " &&
  tail -1 <<< "$PSH0" | grep -qE "\) \|\| \{ echo \"⛔ 멈췄다 [^\"]*\"; false; \}\$" && ! grep -qE "git[^|;&]* push" <<< "$SUB0$FET0$JUD0"'
chk "구조: Slurm 명령 (sbatch · squeue · sacct · scancel) · --loop 없음 · CPU run 없음 (pw.x · mpirun)" eval '! grep -qE "(^|[^a-z])(sbatch|squeue|sacct|scancel|pw\.x|mpirun)([^a-z]|$)" <<< "$SUB0$FET0$PSH0$JUD0" && ! grep -q -- "--loop" <<< "$SUB0$FET0$PSH0$JUD0"'
chk "구조: tmux 는 이름 정확히 (has-session -t =gbthv1 만) · 새 세션 -s gbthv1 · 명령에 HOME · PATH" eval '[ "$(grep -o "has-session -t [^ ]*" <<< "$SUB0$FET0" | sort -u)" = "has-session -t =gbthv1" ] &&
  grep -qF "tmux new-session -d -s gbthv1 \"env HOME='"'"'\$HOME'"'"' PATH='"'"'\$PATH'"'"' bash '"'"'\$RN'"'"' --run \$ID \$PC\"" <<< "$SUB0"'
chk "구조: 감시 줄 — 문서 §3 = 제출 블록 끝 줄 (ID 자리만) · 감시 스크립트가 --kgy <ID> 를 받는다" eval 'grep -qxF -- "$WDOC" "$DOC" && grep -qF -- "$WSUB" <<< "$SUB0" && grep -qF -- "--kgy) HOSTMODE=kgy; main" "$REPO/$WATCH"'
chk "구조: ~/lldvar (MAIN) 는 받기 · worktree add 만 (체크아웃 · 파일 안 건드림) · 회수 · 판정 블록엔 MAIN 없음" eval '! grep -qE "git -C \"\\\$MAIN\" (checkout|switch|reset|pull|merge|rebase|clean|stash|add |commit)" <<< "$SUB0" && ! grep -q "MAIN" <<< "$FET0$PSH0$JUD0" &&
  [ "$(grep -oE "git -C \"\\\$MAIN\" [a-z-]+" <<< "$SUB0" | sort -u | tr "\n" " ")" = "git -C \"\$MAIN\" rev-parse git -C \"\$MAIN\" worktree " ] &&
  grep -qF "if [ -e \"\$W\" ]; then GD=\$W; else GD=\$MAIN; fi;" <<< "$SUB0" &&
  [ "$(grep -oE "git -C \"\\\$GD\" [a-z-]+" <<< "$SUB0" | sort -u | tr "\n" " ")" = "git -C \"\$GD\" fetch git -C \"\$GD\" for-each-ref git -C \"\$GD\" rev-parse " ]'
chk "구조: 문서에 주소 · 계정 꼴 · 홈 절대 경로 · 소수 셋째 자리 숫자 없음" doc_clean
chk "구조: §1 카드 인용 = 카드 글자 그대로 (조각 12 개 이상)" quotes_ok
chk "구조: 판정 블록 — HEAD 의 카드 V1_기록_봉인 두 칸을 직접 (CR · 카드 글자 찾기 없음 · GU U4) · open_items git grep · v1-judge 인자 · CARD · LEDGER" eval 'grep -qF "git cat-file blob \"HEAD:\$CARD\" > \"\$JT/card.json\" && python3 -I -c \"\$CR\" \"\$JT/card.json\" \"gbthv1_\$ID\" \"\$SHA\"" <<< "$JUD0" &&
  grep -qF "git grep -qF \"\$SHA\" HEAD -- kb/open_items.md ||" <<< "$JUD0" && ! grep -qF -- "-- \"\$CARD\"" <<< "$JUD0" &&
  grep -qF "v1-judge --sealed \"\$D/v1_uma_energies.json\" --sha256 \"\$SHA\" --driver_sha256 \"\$DRS\" --ckpt_sha256 \"\$CK\" --json \"\$O/v1_gates.json\"" <<< "$JUD0" && grep -qF "CARD=$CARD;" <<< "$JUD0" && grep -qF "LEDGER=$LEDGER;" <<< "$JUD0"'
fet_struct_ok() {  # 회수 블록 꼴 (GL R2 · R3 · R4 · R16) — 글자로 본다 (동작은 f 사례 · 변이가 본다)
  local first snap rest
  first=$(grep -nF "{ ( $HD" <<< "$FET0" | cut -d: -f1)
  [ "$(grep -cF "{ ( $HD" <<< "$FET0")" = 1 ] || { echo "부분 셸 첫 줄이 하나가 아니다"; return 1; }
  # R4: 임시 폴더 · trap 은 부분 셸 첫 줄 (IFS 표준 → mktemp → readonly → trap EXIT · GS-B P2-1) · 그 앞 (윗단 셸) 에 mktemp · trap · TMP 없음 · 블록 어디에도 $TMP 없음
  local srx1; srx1=$(grep -F "{ ( $HD" <<< "$FET0" | sed -n 's/.* && \(srx() {.*}\) && trap .*/\1/p')
  [ -n "$srx1" ] && grep -qxF '{ ( '"$HD"'TD=$(mktemp -d) && readonly TD && FR=refs/gbthv1/fetch-col-${TD##*/} && '"$srx1"' && trap '"'"'srx "${GF:-}" "$FR" "${XF:-}"; rm -rf -- "$TD"'"'"' EXIT && mkdir "$TD/raw" "$TD/raw/seal" "$TD/raw/log" "$TD/out" \' <<< "$FET0" || { echo "첫 줄 꼴 (임시 폴더 · 세션 ref 이름 · srx · 덫 · GN P2-2)"; return 1; }
  ! head -n "$((first - 1))" <<< "$FET0" | grep -qE '(^|[;&|({ ])(trap|mktemp)( |$)|(^|[^A-Za-z0-9_])TMP=' || { echo "윗단에 trap · mktemp · TMP"; return 1; }
  ! grep -qF '$TMP' <<< "$FET0" || { echo "\$TMP 남음"; return 1; }
  # R2: 런 폴더는 사본 고리에서 한 번만 읽는다 — 고리 뒤에 "$JD/…" 는 입력 사본 대조 (cd "$JD/in") 뿐
  snap=$(grep -n '^    done \\$' <<< "$FET0" | cut -d: -f1)
  [ "$(grep -c '^    done \\$' <<< "$FET0")" = 1 ] || { echo "사본 고리 끝이 하나가 아니다"; return 1; }
  grep -qF 'elif [ -f "$JD/$f" ]; then cp -- "$JD/$f" "$TD/raw/$d/${f#out/}" || exit 1' <<< "$FET0" || { echo "사본 cp 꼴"; return 1; }
  rest=$(tail -n "+$((snap + 1))" <<< "$FET0")
  [ "$(grep -oE '"\$JD/[^"]*"' <<< "$rest" | sort -u)" = '"$JD/in"' ] || { echo "고리 뒤 런 폴더 읽기: $(grep -oE '"\$JD/[^"]*"' <<< "$rest" | sort -u | tr '\n' ' ')"; return 1; }
  grep -qF 'cp -- "$TD/raw/seal/v1_uma_energies.json" "$TD/raw/seal/v1_uma_energies.json.sha256" "$TD/out/"' <<< "$rest" || { echo "봉인 사본 cp 꼴"; return 1; }
  # R3: 가림 · 누출 검사는 RX 하나 (python3 -I) — 봉인 훑기 · 가림 · 사본 훑기 세 번 · 마지막 문 (GV) 은 커밋 뒤 · 로컬 회수 ref 앞에 한 번 (보기는 임시 파일로)
  [ "$(grep -o 'python3 -I -c "$RX" [a-z]*' <<< "$FET0" | sort | uniq -c | tr -s ' ' | tr '\n' ' ')" = ' 1 python3 -I -c "$RX" red  2 python3 -I -c "$RX" scan ' ] || { echo "RX 부름 (봉인 훑기 · 가림 · 사본 훑기)"; return 1; }
  [ "$(grep -c ' gv "' <<< "$FET0")" = 1 ] && grep -qF ' && { gv "$V" "$TD" || { cat "$TD/view"; ' <<< "$FET0" || { echo "마지막 문 (GV) 부름"; return 1; }
  [ "$(grep -noE '\$\{GI\[@\]\}" commit|vc "\$V"|gv "\$V"|update-ref "refs/gbthv1/collect/\$ID" "\$V" ""' <<< "$FET0" | cut -d: -f2 | tr '\n' '|')" = '${GI[@]}" commit|vc "$V"|gv "$V"|update-ref "refs/gbthv1/collect/$ID" "$V" ""|' ] || { echo "마지막 문 차례 (커밋 · 대조 → GV → 로컬 회수 ref)"; return 1; }
  # R16: add -f · 커밋 · rebase 는 env -u (넷) + GI (이름 셋 다 gbthv1) · 이름은 gbthv1 만
  grep -qF 'git -C "$W" add -f -- "$DST"' <<< "$FET0" && ! grep -qE 'git -C "\$W" add( -- | [^-])' <<< "$FET0" || { echo "add -f"; return 1; }
  grep -qF 'GI=(-c user.name=gbthv1 -c user.email=gbthv1@localhost -c author.name=gbthv1 -c author.email=gbthv1@localhost -c committer.name=gbthv1 -c committer.email=gbthv1@localhost -c commit.gpgsign=false)' <<< "$FET0" || { echo "GI 꼴"; return 1; }
  [ "$(grep -o 'git -C "$W" "${GI\[@\]}" [a-z-]*' <<< "$FET0" | sort | tr '\n' ' ')" = 'git -C "$W" "${GI[@]}" commit ' ] || { echo "GI 쓰는 곳 (commit 만 · rebase 없음 — GU)"; return 1; }
  [ "$(grep -o 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI\[@\]}" [a-z-]*' <<< "$FET0" | sort | tr '\n' ' ')" = \
    'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit ' ] || { echo "env -u"; return 1; }
  [ "$(grep -o 'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI\[@\]}" [a-z-]*' <<< "$PSH0")" = \
    'env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" "${GI[@]}" commit-tree' ] && [ "$(sed -n 3p <<< "$PSH0" | grep -o 'GI=(.*)')" = "$(sed -n 3p <<< "$FET0" | grep -o 'GI=(.*)')" ] || { echo "push 블록 다시 만들기 = env -u + GI (회수 블록과 같은 이름 · GU)"; return 1; }
  [ "$(grep -oE "(user|author|committer)\.name=[A-Za-z0-9]+" <<< "$FET0" | sort -u | tr '\n' ' ')" = "author.name=gbthv1 committer.name=gbthv1 user.name=gbthv1 " ] || { echo "이름"; return 1; }
}
r20_ok() {  # GL R20 (C-P2-3): 시험이 블록에 주는 PATH 에서 python3 = 이 시험을 부른 python3 (venv 를 떨구면 판정 블록이 numpy 없는 시스템 python 으로 간다)
  local CUR=$T/r20 got
  mkdir -p "$CUR/bin"
  got=$(env -i PATH="$(ENVP)" bash -c 'command -v python3')
  [ "$got" = "$PY3" ] || [ "$(readlink -f "$got")" = "$(readlink -f "$PY3")" ] && [ "$(dirname "$got")" = "$(dirname "$PY3")" ] || { echo "블록 PATH 의 python3 = $got ≠ $PY3"; return 1; }
}
sess_ref_ok() {  # GM P2-b · GN P2-2: 받기는 다 이 세션 전용 ref (+refs/heads/$B:$FR) — FETCH_HEAD 를 안 읽는다 · 이름은 블록마다 mktemp 폴더에서 ($$ · 초 단위 시각 아님 · 옛 VR 없음) ·
  #   받은 뒤 for-each-ref 로 쓴 값을 적고 그 값으로만 지운다 · 끝날 때 덫 (srx · 세 블록 같은 글) · 문서에 옛 꼴 (push origin HEAD · rebase FETCH_HEAD · 가지 없는 pull) 없음
  local all="$SUB0"$'\n'"$FET0"$'\n'"$PSH0"$'\n'"$JUD0" bad
  ! grep -q FETCH_HEAD <<< "$all" || { echo "블록에 FETCH_HEAD"; return 1; }
  [ "$(grep -c 'fetch -q origin' <<< "$all")" = 4 ] && [ "$(grep -o 'fetch -q origin [^ ]*' <<< "$all" | sort -u)" = 'fetch -q origin "+refs/heads/$B:$FR";' ] || { echo "받기 꼴"; return 1; }
  [ "$(grep -oE 'FR=refs/gbthv1/fetch-[a-z]+-\$\{[A-Z]+##\*/\}' <<< "$all" | sort | tr '\n' ' ')" = 'FR=refs/gbthv1/fetch-col-${TD##*/} FR=refs/gbthv1/fetch-jud-${JT##*/} FR=refs/gbthv1/fetch-psh-${TP##*/} FR=refs/gbthv1/fetch-sub-${ST##*/} ' ] &&
    [ "$(grep -c 'FR=' <<< "$all")" = 4 ] || { echo "세션 ref 이름 (mktemp 폴더)"; return 1; }
  ! grep -qE 'refs/gbthv1/[^ ";]*(\$\$|date )|VR=|verified-' <<< "$all" || { echo "세션 ref 이름에 \$\$ · 시각 · 옛 VR"; return 1; }
  [ "$(grep -oF "for-each-ref --format='%(objectname)' \"\$FR\"" <<< "$all" | wc -l)" = 4 ] && [ "$(grep -o 'update-ref -d' <<< "$all" | wc -l)" = 6 ] &&
    [ "$(grep -c 'echo "⛔ 로컬 회수 ref refs/gbthv1/collect/$ID 가 이미 있다 — .* git -C ~/work/wt_gbth update-ref -d refs/gbthv1/collect/$ID 뒤 이 블록을 다시' <<< "$FET0")" = 1 ] &&
    [ "$(grep -oF 'update-ref -d "$2" "$3"' <<< "$all" | wc -l)" = 4 ] && [ "$(grep -oF 'git -C "$W" update-ref -d "$LR" "$R"' <<< "$PSH0" | wc -l)" = 1 ] || { echo "받은 값 적기 (받기마다) · 지우기는 덫 srx 의 옛 값 대조 · push 블록은 push 뒤 로컬 회수 ref 를 그 값일 때만"; return 1; }
  [ "$(grep -oF "trap 'srx \"\${GF:-}\" \"\$FR\" \"\${XF:-}\"; rm -rf -- " <<< "$all" | wc -l)" = 4 ] || { echo "끝날 때 덫 (srx)"; return 1; }
  [ "$(grep -oF 'srx() {' <<< "$all" | wc -l)" = 4 ] && [ "$(sed -n 's/.*\(srx() {.*}\) && trap .*/\1/p' <<< "$all" | sort -u | wc -l)" = 1 ] || { echo "srx 네 블록 같은 글"; return 1; }
  ! grep -qF "push origin HEAD" "$DOC" && ! grep -qF "rebase -q FETCH_HEAD" "$DOC" || { echo "옛 꼴 (push HEAD · rebase FETCH_HEAD)"; return 1; }
  bad=$(grep -n "git pull" "$DOC" | grep -vF "git pull --ff-only origin $BR")
  [ -z "$bad" ] || { echo "가지 없는 git pull: $bad"; return 1; }
  sed -n '/^## 5\. 판정 블록/,$p' "$DOC" | grep -qF "git pull --ff-only origin $BR" || { echo "§5 의 가지 적은 pull"; return 1; }
}
sj_same() {  # GM P2-c: 회수 · 판정 블록의 봉인 칸 검사 (SJ) 가 같은 글 — 첫 줄 (머리말) 만 다르다
  local a b
  a=$(sed -n "/^SJ='/,/'\$/p" <<< "$FET0" | tail -n +2); b=$(sed -n "/^SJ='/,/'\$/p" <<< "$JUD0" | tail -n +2)
  [ -n "$a" ] && [ "$a" = "$b" ] && [ "$(grep -c . <<< "$a")" -ge 20 ]
}
chk "구조: 받기는 이 세션 전용 ref 셋 (+refs/heads/\$B:\$FR · 이름 = 블록마다 mktemp 폴더 · 받은 값 적기 · 지우기는 끝날 때 덫 srx 한 곳 · 옛 VR 없음) · 블록에 FETCH_HEAD 없음 · 문서에 push origin HEAD · rebase FETCH_HEAD · 가지 없는 git pull 없음 (GM P2-b · P2-a · GN P2-2)" sess_ref_ok
chk "구조: 봉인 칸 검사 (SJ) — 회수 · 판정 블록이 같은 글 (GM P2-c)" sj_same
cr_same() {  # GU U4: 카드 V1_기록_봉인 읽기 (CR) — 회수 · push · 판정 블록이 같은 글 (머리말까지) · h64 — 네 블록 같은 글 · 블록 안 sha256 은 다 h64 로 (sha256sum < … | cut 없음 · GT V11)
  local a b c x
  a=$(sed -n "/^CR='/,/'\$/p" <<< "$FET0"); b=$(sed -n "/^CR='/,/'\$/p" <<< "$JUD0"); c=$(sed -n "/^CR='/,/'\$/p" <<< "$PSH0")
  [ -n "$a" ] && [ "$a" = "$b" ] && [ "$a" = "$c" ] && [ "$(grep -c . <<< "$a")" -ge 25 ] || { echo "CR 같은 글"; return 1; }
  [ "$(grep -h '^ && h64() {' <<< "$SUB0"$'\n'"$FET0"$'\n'"$PSH0"$'\n'"$JUD0" | sort -u | wc -l)" = 1 ] && [ "$(grep -c '^ && h64() {' <<< "$SUB0"$'\n'"$FET0"$'\n'"$PSH0"$'\n'"$JUD0")" = 4 ] || { echo "h64 네 블록 같은 글"; return 1; }
  # 회수 ③ 의 파일 목록 해시 (xargs sha256sum < 이름 목록) 는 옆 줄 수 · sha256sum -c 가 본다 — h64 밖의 유일한 예외
  for x in "$SUB0" "$FET0" "$PSH0" "$JUD0"; do [ -z "$(grep -v '^ && h64() {' <<< "$x" | sed 's/xargs sha256sum < "\$TD\/names" > RAW_SHA256SUMS//' | grep -E 'sha256sum *<|\| *sha256sum( *\||$| *\))|sha256sum *\| *cut')" ] || { echo "h64 밖 sha256 계산"; return 1; }; done
}
chk "구조: 카드 V1_기록_봉인 읽기 (CR) — 회수 · push · 판정 블록이 같은 글 · h64 네 블록 같은 글 · 블록 안 sha256 계산은 다 h64 (GU U4 · GT V11)" cr_same
chk "구조: 회수 블록 (GL R2 · R3 · R4 · R16) — trap · 임시 폴더는 부분 셸 첫 줄 · 런 폴더는 사본 고리에서 한 번 · 가림 RX 셋 · 마지막 문 (GV) 은 커밋 대조 뒤 · 로컬 회수 ref 앞 · add -f · env -u + 이름 gbthv1 (셋)" fet_struct_ok
chk "구조: 시험 PATH (GL R20 · C-P2-3) — 블록 환경의 python3 = 시험을 부른 python3" r20_ok
chk "구조: 제출 블록 둘째 줄 — CPU 결박 탐침은 검사용 · run 아님 · 실행기 BIND_T 초 뒤 자동 종료 (같은 값)" eval 'BT=$(sed -n "s/^BIND_T=\([0-9]*\).*/\1/p" "$REPO/$RUNNER") && [ -n "$BT" ] && sed -n 2p <<< "$SUB0" | grep -qF "CPU 결박 탐침은 검사용 · run 아님 · $BT 초 뒤 자동 종료"'
chk "구조: 제출 블록 — 사본 확인 (①) 이 판 받기 (②) 보다 먼저" eval '[ "$(grep -n "has-session" <<< "$SUB0" | head -1 | cut -d: -f1)" -lt "$(grep -n "fetch -q origin" <<< "$SUB0" | head -1 | cut -d: -f1)" ]'
void_ok() {  # GR-B: 세 블록 VOID 줄 = 카드 무효 런 (꼭 한 줄씩 · 같은 글) · 실행기 VOID_RUNS = 같은 목록 · 그 목록에 진짜 무효 런 (gbthv1_20261218_091154 · 봉인 a574dc3a…)
  local b
  for b in "$SUB0" "$FET0" "$JUD0"; do [ "$(grep -c "^VOID=" <<< "$b")" = 1 ] && [ "$(grep -cxF "$VOIDL" <<< "$b")" = 1 ] || { echo "블록 VOID 줄"; return 1; }; done
  grep -qxF "gbthv1_20261218_091154 a574dc3a9fa1f7eee4cdb2ab15bf6521600ea017a1421ce9cda3f7bf0260c08e" <<< "$VOIDC" || { echo "카드 무효 런"; return 1; }
  [ "$(grep -c "^VOID_RUNS=" "$REPO/$RUNNER")" = 1 ] && grep -q "^VOID_RUNS='$VOIDC'" "$REPO/$RUNNER" || { echo "실행기 VOID_RUNS"; return 1; }
}
chk "구조: 무효 런 (GR-B · 카드 ⏩ 개정 5 · 사용자 12-18) — 세 블록 VOID 줄 = 카드 (꼭 한 줄씩) · 실행기 VOID_RUNS = 같은 목록 · 진짜 무효 런 (gbthv1_20261218_091154 · 봉인 a574dc3a…) 이 든다" void_ok
chk "구조: 제출 블록 ④ = 실행기 --check · 실행기에 --check · --run 이 있다" eval 'grep -qF "bash \"\$RN\" --check" <<< "$SUB0" && grep -q "^  --check) check;;" "$REPO/$RUNNER" && grep -q "^  --run) " "$REPO/$RUNNER"'

for c in $CASES; do want "$c" && "$c"; done
echo "θ V1 kgy 블록 시험 $ok/$((ok+bad))${FAILED:+ · 실패:$FAILED}"
[ "$bad" = 0 ]
