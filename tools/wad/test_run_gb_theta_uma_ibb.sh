#!/bin/bash
# test_run_gb_theta_uma_ibb.sh — run_gb_theta_uma_ibb.sbatch 를 가짜 홈 (가짜 nvidia-smi · 가짜 uma python = 시스템 python3 + ase LJ · CPU) 에서 돌려 본다.
#   bash tools/wad/test_run_gb_theta_uma_ibb.sh            → '시험 N/N' (GPU · Slurm · UMA · 네트워크 없음 · 1 분 안팎)
#   bash tools/wad/test_run_gb_theta_uma_ibb.sh --mutants  → 실행기를 한 자리씩 깨서 이 시험이 빨간불인지 ('돌연변이 N/N 잡음')
# 보는 것: ① V1 끝 (1 단계 입력 17 사본 · 봉인 + .sha256 · 실행기는 --device cuda · HF_HUB_OFFLINE=1 로 부른다) ② V1 이어 돌리기 → RC 2 (음성)
#   ③ V1 입력 sha256 불일치 → RC 3 · 드라이버 안 돎 (음성) ④ 보이는 GPU 2 장 → RC 2 (음성) ⑤ uma env 가져오기 실패 → RC 2 (음성)
#   ⑥ 탐침 기하 바뀜 (sha256 은 맞춤) → 드라이버 preflight 거부 RC 2 (음성) ⑦ 같은 출력 폴더로 도는 드라이버 → RC 5 · 그 폴더 안 건드림 (음성) ·
#   다른 폴더의 드라이버는 안 막음 ⑧ MODE · PLANE · 후보 파일 없음 → RC 2 (음성) ⑨ 훑기 끝 (gb_theta_uma 시험 고정물 · 후보 sha256 을 넘김)
#   ⑩ ⑧ 뒤 멈춤 → 비정상 종료 · STOPPED → 이어 돌리기 (이완 이어 3 · 새 잡 폴더 = 옛 폴더 링크) ⑪ 후보 sha256 불일치 → RC 3 (음성)
#   ⑫ 이어 돌리기에 다른 후보 → RC 3 (음성) ⑬ 후보 0 → RC 6 · 멈춤 아님 ⑭ 드라이버 rc 4 · 7 · 8 → STOPPED 뜻 · rc 6 → 멈춤 없음
#   ⑮ 새 파일에 홈 경로 · 주소 없음 ⑯ 실행 로그 · progress 에 소수 셋째 자리 숫자 없음 (값이 화면에 안 나온다)
#   ⑰ 후보 파일 벌크 sha256 ≠ 카드 벌크 comp1 V0 (θ 개정 1 ①) → 드라이버 preflight 종료 8 → RC 8 · 본 실행 안 함 (음성) ·
#     ⑨ 는 실행기가 --bulk_sha256 <카드 값> 을 넘기는지 · 입계마다 V3 입력 (W1 · W2) 이 봉인 폴더에 있는지도 본다
#   ⑱ 개정 1 후보 파일 (gb_csl_candidates/v1) → 드라이버 preflight 거부 → RC 2 · 본 실행 안 함 (음성 · θ 개정 2)
#   ⑲ rot 꼴 후보가 든 후보 파일 → 드라이버 preflight 거부 → RC 2 (음성 · 개정 2 ② ref 꼴만)
# 못 하는 것: 진짜 UMA · GPU · Slurm (--gres · 시간 한도) 을 시험하지 않는다 (흐름 · 멈춤 규칙만) · 다른 노드의 중복 실행은 못 본다.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
RUNNER=${RUNNER:-$HERE/run_gb_theta_uma_ibb.sbatch}
PY3=$(command -v python3)
V1SRC=$REPO/db/raw/dem_req03_gb_sep_010_398866
BULK=9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332   # θ 개정 1 ① 카드 벌크 comp1 V0 sha256 (실행기 BULK_SHA256 · gb_csl_bicrystal.COMP1_SHA256 와 같아야)

if [ "${1:-}" = --mutants ]; then   # 실행기 돌연변이 — 이름 · 옛 문자열 · 새 문자열 (옛 문자열은 실행기에 꼭 한 번)
  M=$(mktemp -d); caught=0; tot=0
  while IFS=$'\t' read -r name old new; do
    [ -n "$name" ] || continue
    tot=$((tot+1))
    n=$("$PY3" -I - "$HERE/run_gb_theta_uma_ibb.sbatch" "$M/r.sbatch" "$old" "$new" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
n = s.count(sys.argv[3])
open(sys.argv[2], "w", encoding="utf-8").write(s.replace(sys.argv[3], sys.argv[4]))
print(n)
PY
)
    if [ "$n" != 1 ]; then echo "  무효 (자리 $n 번)  $name"; continue; fi
    if RUNNER=$M/r.sbatch bash "$0" > "$M/log" 2>&1; then echo "  초록 ✗ (시험이 못 잡음)  $name"
    else caught=$((caught+1)); echo "  빨강 ✓  $name · $(grep -m1 '^FAIL' "$M/log" | cut -c1-90)"; fi
  done <<'TAB'
r01 V1 입력 sha256 대조 끔	(cd in && sha256sum -c --quiet SHA256SUMS) > /dev/null 2>&1 || stop 3	true || stop 3
r02 GPU 장 수 검사 끔	[ "$NV" = 1 ] || stop 2	true || stop 2
r03 중복 실행 가드 끔	| grep -qxF -- "$R/out"; then	| false; then
r04 V1 이어 돌리기 허용	if [ "$MODE" = v1-run ] && [ -n "${RUN_DIR:-}" ]; then	if false; then
r05 이어 돌리기 후보 대조 끔	[ "$H" = "$HS" ] || stop 3	true || stop 3
r06 uma env 검사 끔	"$PY" -c "import fairchem.core, torch, ase, numpy" > /dev/null 2>&1 || stop 2	true || stop 2
r07 preflight 끔	"$PY" -u "$DRV" "${ARGS[@]}" --preflight > preflight.log 2>&1; prc=$?	prc=0
r08 후보 0 을 멈춤으로	  6) echo "[$(date '+%F %T')] 끝 (후보 0 · 봉인)" >> chain.log;;	  6x) ;;
r09 HF_HUB_OFFLINE 끔	export HF_HUB_OFFLINE=1 	export HF_HUB_OFFLINE=0
r10 GPU 아닌 CPU 로	--device cuda >> run.log	--device cpu >> run.log
r11 후보 sha256 안 넘김	--candidates_sha256 "$H" --out	--out
r12 PLANE 글자 검사 끔	''|*[!0-9a-z_]*) stop 2	'') stop 2
r13 후보 파일 sha256 대조 끔	[ "$(sha256sum "in/$CF" | cut -d' ' -f1)" = "$H" ] || stop 3	true || stop 3
r14 멈춤 때 done.txt 안 씀	echo "STOP: $2" > STOPPED.txt; echo "RC=$1 WALL_S	echo "STOP: $2" > STOPPED.txt; echo "X=$1 WALL_S
r15 카드 벌크 sha256 값 바꿈	BULK_SHA256=9754324c	BULK_SHA256=8754324c
r16 --bulk_sha256 안 넘김	--out "$R/out" --bulk_sha256 "$BULK_SHA256")	--out "$R/out")
r17 벌크 거부를 RC 2 로	  8) stop 8 "벌크	  8) stop 2 "벌크
r18 본 실행 rc 8 뜻 지움	8) why="벌크 거부 (θ 개정 1 ①)";;	8x) why="벌크 거부 (θ 개정 1 ①)";;
r19 preflight 거부를 RC 8 로	  *) stop 2 "드라이버 preflight 거부 (preflight.log)";;	  *) stop 8 "드라이버 preflight 거부 (preflight.log)";;
r20 Q9 V1 RUN_DIR 거부 전 done.txt 삭제	echo "STOP: V1 은 이어 돌리지 않는다	rm -f "$RUN_DIR/done.txt"; echo "STOP: V1 은 이어 돌리지 않는다
r21 Q9 원자적 mkdir 잠금 끔	if ! mkdir "$LOCKDIR" 2>/dev/null; then	if false; then
r22 FJ P2-9 V1 RUN_DIR==JOBDIR 기존 표지 보존 분기 끔	if [ "$_rd_real" = "$_jd_real" ] || [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ] || [ -e "$JOBDIR/out/v1_uma_energies.json" ] || [ -e "$JOBDIR/in" ] || [ -e "$JOBDIR/out" ]; then	if false; then
r23 FM P2-7 V1 재시작 (RUN_DIR 없음) 기존 표지 보존 분기 끔	if [ "$MODE" = v1-run ] && { [ -e "$R/out/v1_uma_energies.json" ] || [ -e "$R/done.txt" ] || [ -e "$R/STOPPED.txt" ] || [ -e "$R/in" ] || [ -e "$R/out" ] || [ -e "$R/run.log" ] || [ -e "$R/preflight.log" ] || [ -e "$R/chain.log" ]; }; then	if false; then
r24 FM P2-7 완료된 훑기 재개 시 기존 표지 보존 분기 끔	if [ "$MODE" = sweep ] && { [ "$_has_any_seal" = 1 ] || grep -qE '^RC=(0|6|7)([[:space:]]|$)' "$R/done.txt" 2>/dev/null; }; then	if false; then
r25 FP P1-1 V1 PLANE 금지 가드 끔	if [ "$MODE" = v1-run ] && [ -n "$PLANE" ]; then	if false; then
r26 FP P1-1 V1 PY 명시 필수 가드 끔	if [ "$MODE" = v1-run ] && [ -z "$PY_EXPLICIT" ]; then	if false; then
r27 FP P1-1 V1 부분 폴더 (in/out) 재개 금지 끔	|| [ -e "$R/in" ] || [ -e "$R/out" ] ||	|| false ||
r28 FP P2 잘못된 MODE 선검사 끔	*) _refuse_early "MODE='$MODE' (v1-run | sweep 만)" "${RUN_DIR:-}" "refused_attempts.log" ;;	*) ;;
r29 FP P2 다른 면 봉인 존재 시 sweep 재개 보호 끔	[ -e "$_sf" ] && [ "$(basename "$_sf")" != sweep_meta.json ] && { _has_any_seal=1; break; }	[ -e "$R/out/sweep_${PLANE}.json" ] && { _has_any_seal=1; break; }
r30 FS P2 V1 완료 시 봉인·SHA 확인 끔	if [ "$_v1_ok" != 1 ]; then	if false; then
r31 FS P2 V1 모드 rc=6 멈춤 처리 끔	elif [ "$rc" = 6 ]; then	elif false; then
r32 FS P2 V1 RUN_DIR 거부 시 현재 잡 봉인 보호 끔	if [ "$_rd_real" = "$_jd_real" ] || [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ] || [ -e "$JOBDIR/out/v1_uma_energies.json" ] || [ -e "$JOBDIR/in" ] || [ -e "$JOBDIR/out" ]; then	if [ "$_rd_real" = "$_jd_real" ] || [ -e "$JOBDIR/done.txt" ] || [ -e "$JOBDIR/STOPPED.txt" ]; then
TAB
  rm -rf "$M"; echo "$([ $caught = $tot ] && echo ✅ || echo ⛔) 돌연변이 $caught/$tot 잡음"; [ $caught = $tot ]; exit
fi

T=$(mktemp -d); ok=0; bad=0
trap 'rm -rf "$T"' EXIT
chk() { if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] $2"; fi; }
mkdir -p "$T/bin"
printf '#!/bin/bash\nfor i in $(seq 0 $(( ${FAKE_NGPU:-1} - 1 ))); do echo "$i, 1234"; done\n' > "$T/bin/nvidia-smi"   # 보이는 GPU = FAKE_NGPU 장
cat > "$T/bin/py" <<EOF
#!/bin/bash
# 가짜 uma python — 가져오기 검사 (-c) 는 FAKE_IMPORT_FAIL · 본 실행은 FAKE_MAIN_RC 가 있으면 그 값으로 끝 · 아니면 python3 + LJ · CPU 로 바꿔 돈다
echo "HF=\${HF_HUB_OFFLINE:-} \$*" >> "$T/py_args.txt"
if [ "\$1" = -c ]; then exit "\${FAKE_IMPORT_FAIL:-0}"; fi
case " \$* " in *" --preflight "*) ;; *) [ -n "\${FAKE_MAIN_RC:-}" ] && exit "\$FAKE_MAIN_RC";; esac
exec "$PY3" -I "\$@" --calc lj --device cpu
EOF
chmod +x "$T/bin/"*
fresh() { [ "${KEEP_HOME:-0}" = 1 ] || rm -rf "$T/home"; mkdir -p "$T/home"; : > "$T/py_args.txt"; }
mkv1() { rm -rf "$T/src_v1"; mkdir -p "$T/src_v1"; cp "$V1SRC"/[0-9][0-9]_*.in "$V1SRC/manifest.json" "$V1SRC/SHA256SUMS" "$T/src_v1/"; }
mktoy() {  # $1 폴더 · $2 = empty (후보 0 판) | old (개정 1 꼴 v1) | rot (rot 후보 묶음) | 빈칸 · $3 = 벌크 sha256 칸 (없으면 카드 값)
  rm -rf "$1"; "$PY3" -I -c "import sys; sys.path.insert(0, sys.argv[1]); import gb_theta_uma as G; G.write_toy_candidates(sys.argv[2], empty=sys.argv[3] == 'empty', bulk_sha=sys.argv[4] or None, old=sys.argv[3] == 'old', with_rot=sys.argv[3] == 'rot')" "$HERE" "$1" "${2:-}" "${3:-}"
}
run() {  # $1 잡 id · 나머지 = 추가 export
  local id=$1; shift
  (cd "$T" && env -i PATH="$T/bin:/usr/bin:/bin" HOME="$T/home" SLURM_JOB_NAME=gbth SLURM_JOB_ID="$id" SLURM_CPUS_PER_TASK=4 \
     REPO="$REPO" PY="$T/bin/py" "$@" bash "$RUNNER" > "$T/log_$id.txt" 2>&1); echo $?
}
J=$T/home/work/ibb_jobs
# ① V1 끝
fresh; mkv1; rc=$(run 101 MODE=v1-run SRC="$T/src_v1"); R=$J/gbth_101
chk 1 '[ "$rc" = 0 ]'; chk 1 'grep -q "^RC=0 " "$R/done.txt"'; chk 1 '[ ! -e "$R/STOPPED.txt" ]'; chk 1 'grep -q "끝 (봉인)" "$R/chain.log"'
chk 1 '[ "$(cut -d" " -f1 "$R/out/v1_uma_energies.json.sha256")" = "$(sha256sum "$R/out/v1_uma_energies.json" | cut -d" " -f1)" ]'
chk 1 'grep -q "^verdict=봉인 끝" "$R/out/progress.txt"'; chk 1 '[ $(ls "$R"/in/*.in | wc -l) = 17 ]'; chk 1 'grep -q "^MODE=v1-run " "$R/node.txt"'
chk 1 'grep -q "^HF=1 -u .*gb_theta_uma.py v1-run --src $R/in --out $R/out --device cuda" "$T/py_args.txt"'
chk 1 '[ -s "$R/gpumem.csv" ]'; chk 1 '[ -s "$R/preflight.log" ] && grep -q "preflight ✓" "$R/preflight.log"'
novals() { for f in "$@"; do [ -s "$f" ] && ! grep -qE -- "[0-9]\.[0-9]{3,}" "$f" || return 1; done; }   # ⑯ 파일이 없으면 통과가 아니다
chk 16 'novals "$R/run.log" "$R/out/progress.txt" "$R/chain.log"'
# ② V1 이어 돌리기 → 거부 · 기존 완료 표지 (done.txt · STOPPED.txt 부재) · 봉인 100% 보존 (Q9)
KEEP_HOME=1 fresh; h0=$(sha256sum "$R/out/v1_uma_energies.json"); d_v1=$(cat "$R/done.txt"); rc=$(run 102 MODE=v1-run SRC="$T/src_v1" RUN_DIR="$R")
chk 2 '[ "$rc" = 2 ]'; chk 2 '[ "$(cat "$R/done.txt")" = "$d_v1" ]'; chk 2 '[ ! -e "$R/STOPPED.txt" ]'; chk 2 '[ ! -L "$J/gbth_102" ]'
chk 2 'grep -q "V1 은 이어 돌리지 않는다" "$J/gbth_102/STOPPED.txt"'; chk 2 '[ "$(sha256sum "$R/out/v1_uma_energies.json")" = "$h0" ]'; chk 2 '[ ! -s "$T/py_args.txt" ]'
# ②b FJ P2-9: 같은 잡 ID (RUN_DIR == JOBDIR) 로 V1 이어 돌리기 거부 시 기존 done.txt · STOPPED.txt 모두 보존 · 별도 시도 로그만 추가
KEEP_HOME=1 fresh; printf 'previous stop marker\n' > "$R/STOPPED.txt"; s_v1=$(cat "$R/STOPPED.txt")
rc=$(run 101 MODE=v1-run SRC="$T/src_v1" RUN_DIR="$R")
chk 2b '[ "$rc" = 2 ]'; chk 2b '[ "$(cat "$R/done.txt")" = "$d_v1" ]'; chk 2b '[ "$(cat "$R/STOPPED.txt")" = "$s_v1" ]'
chk 2b '[ -s "$R/v1_refused_attempts.log" ] && grep -q "V1 RUN_DIR 거부" "$R/v1_refused_attempts.log"'; chk 2b '[ ! -s "$T/py_args.txt" ]'
rm -f "$R/STOPPED.txt" "$R/v1_refused_attempts.log"
# ②c FM P2-7: RUN_DIR 없이 같은 잡 ID 로 V1 재시작 (requeue) 시 기존 done.txt · STOPPED.txt 부재 · 봉인 100% 보존 · 별도 시도 로그만 기록
KEEP_HOME=1 fresh; rc=$(run 101 MODE=v1-run SRC="$T/src_v1")
chk 2c '[ "$rc" = 2 ]'; chk 2c '[ "$(cat "$R/done.txt")" = "$d_v1" ]'; chk 2c '[ ! -e "$R/STOPPED.txt" ]'
chk 2c '[ "$(sha256sum "$R/out/v1_uma_energies.json")" = "$h0" ]'; chk 2c '[ -s "$R/v1_refused_attempts.log" ] && grep -q "V1 재시작 거부" "$R/v1_refused_attempts.log"'
chk 2c '[ ! -s "$T/py_args.txt" ]'
rm -f "$R/v1_refused_attempts.log"
# ②d FP P1-1: 실행기 헤더/예시에 --export=ALL 없음 · 명시 목록 (--export=MODE=v1-run,SRC=...,REPO=...,PY=...) 고정
chk 2d '! grep -q -- "--export=ALL" "$RUNNER" && grep -q -- "--export=MODE=v1-run,SRC=" "$RUNNER"'
# ②e FP P1-1: MODE=v1-run 에 비어 있지 않은 PLANE 전달 → RC 2 거부 · 드라이버 미실행
KEEP_HOME=1 fresh; rc=$(run 131 MODE=v1-run PLANE=111 SRC="$T/src_v1")
chk 2e '[ "$rc" = 2 ]'; chk 2e 'grep -q "PLANE" "$J/gbth_131/STOPPED.txt"'; chk 2e '[ ! -s "$T/py_args.txt" ]'
# ②f FP P1-1: MODE=v1-run 에 PY 미명시 (기본 $HOME/.../uma/bin/python 이 실존해도) → RC 2 거부 · 드라이버 미실행
KEEP_HOME=1 fresh; mkdir -p "$T/home/apps/miniforge3/envs/uma/bin"; cp "$T/bin/py" "$T/home/apps/miniforge3/envs/uma/bin/python"
rc=$(run 132 MODE=v1-run SRC="$T/src_v1" PY="")
rm -rf "$T/home/apps"
chk 2f '[ "$rc" = 2 ]'; chk 2f 'grep -q "PY 를 명시" "$J/gbth_132/STOPPED.txt"'; chk 2f '[ ! -e "$J/gbth_132/in" ]'; chk 2f '[ ! -s "$T/py_args.txt" ]'
# ②g FP P1-1: 중단된 V1 부분 폴더 (in/ · out/progress.txt 만 존재 · done.txt/봉인 없음) 재실행 → RC 2 거부 · 봉인 미생성
KEEP_HOME=1 fresh; RPART=$J/gbth_133; mkdir -p "$RPART/out"; cp -a "$R/in" "$RPART/in"; printf 'mode=v1-run\n' > "$RPART/out/progress.txt"
rc=$(run 133 MODE=v1-run SRC="$T/src_v1")
chk 2g '[ "$rc" = 2 ]'; chk 2g '[ ! -e "$RPART/out/v1_uma_energies.json" ]'; chk 2g '[ ! -e "$RPART/done.txt" ]'; chk 2g '[ ! -s "$T/py_args.txt" ]'
# ②h FP P2: 잘못된 MODE + 완료된 V1 RUN_DIR → RC 2 거부 · 기존 done.txt 보존 · RUN_DIR 에 STOPPED.txt 미생성 · 심볼릭 링크 미생성
KEEP_HOME=1 fresh; rc=$(run 134 MODE=swep SRC="$T/src_v1" RUN_DIR="$R")
chk 2h '[ "$rc" = 2 ]'; chk 2h '[ "$(cat "$R/done.txt")" = "$d_v1" ]'; chk 2h '[ ! -e "$R/STOPPED.txt" ]'; chk 2h '[ ! -L "$J/gbth_134" ]'; chk 2h '[ ! -s "$T/py_args.txt" ]'
# ②i FS P2: 현재 잡 폴더에 이미 봉인만 있는 구간(done.txt 전) + 별도 RUN_DIR → RC 2 거부 · 현재 잡에 STOPPED.txt/done.txt 미생성 · 봉인 보존
KEEP_HOME=1 fresh; RISO=$J/gbth_136; mkdir -p "$RISO"; cp -a "$R/out" "$RISO/out"; h_iso=$(sha256sum "$RISO/out/v1_uma_energies.json")
rc=$(run 136 MODE=v1-run SRC="$T/src_v1" RUN_DIR="$R")
chk 2i '[ "$rc" = 2 ]'; chk 2i '[ ! -e "$RISO/STOPPED.txt" ]'; chk 2i '[ ! -e "$RISO/done.txt" ]'
chk 2i '[ "$(sha256sum "$RISO/out/v1_uma_energies.json")" = "$h_iso" ]'; chk 2i '[ -s "$RISO/v1_refused_attempts.log" ]'; chk 2i '[ ! -s "$T/py_args.txt" ]'
# ②j FS P2: V1 드라이버가 봉인 없이 rc=0 반환 → RC 4 멈춤 · done.txt RC=4 (RC=0 아님) · STOPPED.txt 생성
KEEP_HOME=1 fresh; rc=$(run 137 MODE=v1-run SRC="$T/src_v1" FAKE_MAIN_RC=0); RNS0=$J/gbth_137
chk 2j '[ "$rc" = 4 ]'; chk 2j '[ -s "$RNS0/STOPPED.txt" ]'; chk 2j 'grep -q "^RC=4 " "$RNS0/done.txt"'; chk 2j '[ ! -e "$RNS0/out/v1_uma_energies.json" ]'
# ②k FS P2: V1 드라이버가 봉인 없이 rc=6 반환 → RC 6 멈춤 · STOPPED.txt 생성 · 봉인 표시 없음
KEEP_HOME=1 fresh; rc=$(run 139 MODE=v1-run SRC="$T/src_v1" FAKE_MAIN_RC=6); RNS6=$J/gbth_139
chk 2k '[ "$rc" = 6 ]'; chk 2k '[ -s "$RNS6/STOPPED.txt" ]'; chk 2k 'grep -q "^RC=6 " "$RNS6/done.txt"'; chk 2k '! grep -q "끝 (후보 0" "$RNS6/chain.log"'
# ③ V1 입력 sha256 불일치 → RC 3 · 드라이버 안 돎
fresh; mkv1; echo "! 바뀜" >> "$T/src_v1/03_d00p50.in"; rc=$(run 103 MODE=v1-run SRC="$T/src_v1"); R=$J/gbth_103
chk 3 '[ "$rc" = 3 ]'; chk 3 'grep -q "sha256 불일치" "$R/STOPPED.txt"'; chk 3 'grep -q "^RC=3 " "$R/done.txt"'; chk 3 '[ ! -s "$T/py_args.txt" ]'
# ④ 보이는 GPU 2 장 → RC 2
fresh; mkv1; rc=$(run 104 MODE=v1-run SRC="$T/src_v1" FAKE_NGPU=2); R=$J/gbth_104
chk 4 '[ "$rc" = 2 ]'; chk 4 'grep -q "보이는 GPU 2 장 ≠ 1" "$R/STOPPED.txt"'; chk 4 '[ ! -e "$R/out/progress.txt" ]'
# ⑤ uma env 가져오기 실패 → RC 2
fresh; mkv1; rc=$(run 105 MODE=v1-run SRC="$T/src_v1" FAKE_IMPORT_FAIL=1); R=$J/gbth_105
chk 5 '[ "$rc" = 2 ]'; chk 5 'grep -q "uma env" "$R/STOPPED.txt"'; chk 5 '! grep -q "gb_theta_uma.py" "$T/py_args.txt"'
# ⑥ 탐침 기하 바뀜 (SHA256SUMS 다시 냄) → preflight 거부 · 본 실행 안 함
fresh; mkv1; "$PY3" -I - "$T/src_v1/16_kp_d00p00.in" <<'PY'
import sys, re
p = sys.argv[1]; L = open(p).read().splitlines()
i = next(k for k, x in enumerate(L) if x.strip().startswith("ATOMIC_POSITIONS")) + 1
t = L[i].split(); L[i] = f"  {t[0]}  {t[1]}  {t[2]}  {float(t[3]) + 1e-3:.10f}"
open(p, "w").write("\n".join(L) + "\n")
PY
(cd "$T/src_v1" && sha256sum [0-9][0-9]_*.in > SHA256SUMS); rc=$(run 106 MODE=v1-run SRC="$T/src_v1"); R=$J/gbth_106
chk 6 '[ "$rc" = 2 ]'; chk 6 'grep -q "preflight" "$R/STOPPED.txt"'; chk 6 'grep -q "탐침" "$R/preflight.log"'; chk 6 '! grep -q -- "--device cuda" "$T/py_args.txt"'
# ⑨ 훑기 끝 (시험 고정물)
fresh; mktoy "$T/src_toy"; H=$(cut -d" " -f1 "$T/src_toy/SHA256SUMS"); rc=$(run 109 MODE=sweep PLANE=toy SRC="$T/src_toy"); R9=$J/gbth_109
chk 9 '[ "$rc" = 0 ]'; chk 9 'grep -q "^RC=0 " "$R9/done.txt"'; chk 9 '[ ! -e "$R9/STOPPED.txt" ]'; chk 9 '[ -s "$R9/out/sweep_toy.json.sha256" ]'
chk 9 '[ -s "$R9/out/states/toy_W1_main_bound.json" ] && [ -s "$R9/out/states/toy_W2_main_bound.json" ] && [ -s "$R9/out/states/toy_W1_main_open.vasp" ]'
chk 9 'grep -q "^verdict=봉인 끝" "$R9/out/progress.txt"'; chk 9 'grep -q "^W1=엶" "$R9/out/progress.txt" && grep -q "^sigma_bar=두 입계 다름 (평균)" "$R9/out/progress.txt"'
chk 9 'grep -q -- "sweep --candidates $R9/in/candidates_toy.json --candidates_sha256 $H --out $R9/out --bulk_sha256 $BULK --device cuda" "$T/py_args.txt"'
chk 16 'novals "$R9/run.log" "$R9/out/progress.txt" "$R9/chain.log"'
# ⑦ 같은 출력 폴더로 도는 드라이버 → RC 5 · 그 폴더 안 건드림 / 다른 폴더의 드라이버는 안 막음
KEEP_HOME=1 fresh; d0=$(cat "$R9/done.txt")
"$PY3" -c "import time; time.sleep(60)" gb_theta_uma.py --out "$(cd "$R9" && pwd -P)/out" & BG=$!
sleep 0.5; rc=$(run 107 MODE=sweep PLANE=toy SRC="$T/src_toy" RUN_DIR="$R9"); kill $BG 2>/dev/null; wait $BG 2>/dev/null
chk 7 '[ "$rc" = 5 ]'; chk 7 '[ "$(cat "$R9/done.txt")" = "$d0" ]'; chk 7 '[ ! -e "$R9/STOPPED.txt" ]'; chk 7 '[ ! -s "$T/py_args.txt" ]'; chk 7 'grep -q "PID $BG" "$T/log_107.txt"'
KEEP_HOME=1 fresh; mkv1; "$PY3" -c "import time; time.sleep(60)" gb_theta_uma.py --out "$T/elsewhere/out" & BG=$!
sleep 0.5; rc=$(run 117 MODE=v1-run SRC="$T/src_v1"); kill $BG 2>/dev/null; wait $BG 2>/dev/null
chk 7 '[ "$rc" = 0 ]'
# ⑦b 원자적 mkdir 잠금 (.run.lock) 충돌 → RC 5 · 기존 done.txt 보존 · 정상 종료 뒤 .run.lock 자동 정리 (Q9)
KEEP_HOME=1 fresh; chk 7 '[ ! -e "$R9/.run.lock" ]'
d_lk=$(cat "$R9/done.txt"); mkdir "$R9/.run.lock"; echo "HOST=other-node PID=99999 JOB=999" > "$R9/.run.lock/owner.txt"
rc=$(run 122 MODE=sweep PLANE=toy SRC="$T/src_toy" RUN_DIR="$R9")
chk 7 '[ "$rc" = 5 ]'; chk 7 '[ "$(cat "$R9/done.txt")" = "$d_lk" ]'; chk 7 '[ ! -e "$R9/STOPPED.txt" ]'; chk 7 '[ ! -s "$T/py_args.txt" ]'; chk 7 'grep -q ".run.lock" "$T/log_122.txt"'
rm -rf "$R9/.run.lock"
# ⑧ MODE · PLANE · 후보 파일 없음 → RC 2
fresh; rc=$(run 108 MODE=relax SRC="$T/src_toy"); chk 8 '[ "$rc" = 2 ] && grep -q "MODE=" "$J/gbth_108/STOPPED.txt"'
rc=$(run 118 MODE=sweep SRC="$T/src_toy"); chk 8 '[ "$rc" = 2 ] && grep -q "PLANE=" "$J/gbth_118/STOPPED.txt"'
rc=$(run 128 MODE=sweep PLANE='toy;x' SRC="$T/src_toy"); chk 8 '[ "$rc" = 2 ] && grep -q "PLANE=" "$J/gbth_128/STOPPED.txt"'
rc=$(run 138 MODE=sweep PLANE=111 SRC="$T/src_toy"); chk 8 '[ "$rc" = 2 ] && grep -q "candidates_111.json" "$J/gbth_138/STOPPED.txt"'
chk 8 '[ ! -s "$T/py_args.txt" ]'
# ⑩ ⑧ 뒤 멈춤 (드라이버 시험 고리 · 종료 9) → 비정상 종료 → 이어 돌리기
fresh; rc=$(run 110 MODE=sweep PLANE=toy SRC="$T/src_toy" GB_THETA_TEST_STOP=s8); R10=$J/gbth_110
chk 10 '[ "$rc" = 9 ]'; chk 10 'grep -q "비정상 종료" "$R10/STOPPED.txt"'; chk 10 '[ ! -e "$R10/out/sweep_toy.json" ]'
rm -rf "$T/r10_inc"; cp -a "$R10" "$T/r10_inc"
KEEP_HOME=1 fresh; rc=$(run 111 MODE=sweep PLANE=toy SRC="$T/src_toy" RUN_DIR="$R10")
chk 10 '[ "$rc" = 0 ]'; chk 10 '[ -L "$J/gbth_111" ]'; chk 10 '[ ! -e "$R10/STOPPED.txt" ]'; chk 10 'grep -q "^RC=0 " "$R10/done.txt"'
chk 10 'grep -q "이어 5" "$R10/run.log"'; chk 10 '[ -s "$R10/out/sweep_toy.json.sha256" ]'; chk 16 'novals "$R10/run.log" "$R10/out/progress.txt" "$R10/chain.log"'
# ⑩b FM P2-7: 이미 완료 · 봉인된 훑기 폴더 재개 → RC 2 · 기존 done.txt · STOPPED.txt 부재 보존 · 새 잡 폴더는 심볼릭 링크 대신 별도 거부 기록
KEEP_HOME=1 fresh; d_sw=$(cat "$R10/done.txt"); h_sw=$(sha256sum "$R10/out/sweep_toy.json")
rc=$(run 116 MODE=sweep PLANE=toy SRC="$T/src_toy" RUN_DIR="$R10")
chk 10b '[ "$rc" = 2 ]'; chk 10b '[ "$(cat "$R10/done.txt")" = "$d_sw" ]'; chk 10b '[ ! -e "$R10/STOPPED.txt" ]'; chk 10b '[ ! -L "$J/gbth_116" ]'
chk 10b '[ "$(sha256sum "$R10/out/sweep_toy.json")" = "$h_sw" ]'; chk 10b '[ -s "$R10/sweep_refused_attempts.log" ] && grep -q "완료된 훑기 재개 거부" "$R10/sweep_refused_attempts.log"'
chk 10b 'grep -q "이어 돌리지 않는다" "$J/gbth_116/STOPPED.txt"'; chk 10b '[ ! -s "$T/py_args.txt" ]'
# ⑩c FP P2: 이미 sweep_toy.json 봉인이 있는 폴더 (done.txt RC=4 + STOPPED.txt) 에 다른 PLANE=111 로 재개 시도 → RC 2 · 기존 done.txt · STOPPED.txt · 봉인 100% 보존
KEEP_HOME=1 fresh; cp -a "$R10" "$T/r10_sealed_fail"; printf 'RC=4 WALL_S=1\n' > "$T/r10_sealed_fail/done.txt"; printf 'STOPPED\n' > "$T/r10_sealed_fail/STOPPED.txt"
d_sf=$(cat "$T/r10_sealed_fail/done.txt"); s_sf=$(cat "$T/r10_sealed_fail/STOPPED.txt"); h_sf=$(sha256sum "$T/r10_sealed_fail/out/sweep_toy.json")
rc=$(run 135 MODE=sweep PLANE=111 SRC="$T/src_toy" RUN_DIR="$T/r10_sealed_fail")
chk 10c '[ "$rc" = 2 ]'; chk 10c '[ "$(cat "$T/r10_sealed_fail/done.txt")" = "$d_sf" ]'; chk 10c '[ "$(cat "$T/r10_sealed_fail/STOPPED.txt")" = "$s_sf" ]'
chk 10c '[ "$(sha256sum "$T/r10_sealed_fail/out/sweep_toy.json")" = "$h_sf" ]'; chk 10c '[ ! -L "$J/gbth_135" ]'; chk 10c '[ ! -s "$T/py_args.txt" ]'
# ⑪ 후보 sha256 불일치 → RC 3
KEEP_HOME=1 fresh; mktoy "$T/src_bad"; echo " " >> "$T/src_bad/candidates_toy.json"; rc=$(run 112 MODE=sweep PLANE=toy SRC="$T/src_bad")
chk 11 '[ "$rc" = 3 ] && grep -q "sha256 불일치" "$J/gbth_112/STOPPED.txt"'; chk 11 '[ ! -s "$T/py_args.txt" ]'
# ⑫ 미완료 이어 돌리기에 다른 후보 (SRC 의 SHA256SUMS 줄이 계산 폴더 사본과 다름) → RC 3
KEEP_HOME=1 fresh; mktoy "$T/src_other"; echo " " >> "$T/src_other/candidates_toy.json"; (cd "$T/src_other" && sha256sum candidates_toy.json > SHA256SUMS)
rc=$(run 113 MODE=sweep PLANE=toy SRC="$T/src_other" RUN_DIR="$T/r10_inc"); chk 12 '[ "$rc" = 3 ] && grep -q "같은 후보로만" "$T/r10_inc/STOPPED.txt"'; chk 12 '[ ! -s "$T/py_args.txt" ]'
# ⑬ 후보 0 → RC 6 · 멈춤 아님 · 봉인
fresh; mktoy "$T/src_empty" empty; rc=$(run 114 MODE=sweep PLANE=toy SRC="$T/src_empty"); R=$J/gbth_114
chk 13 '[ "$rc" = 6 ]'; chk 13 '[ ! -e "$R/STOPPED.txt" ]'; chk 13 'grep -q "후보 0" "$R/chain.log"'; chk 13 'grep -q "^RC=6 " "$R/done.txt"'; chk 13 '[ -s "$R/out/sweep_toy.json.sha256" ]'
# ⑭ 드라이버 rc → STOPPED 뜻
for c in 4:드라이버 7:수렴한 8:벌크 6:없음; do
  fresh; rc=$(run 115 MODE=sweep PLANE=toy SRC="$T/src_toy" FAKE_MAIN_RC=${c%%:*}); R=$J/gbth_115
  if [ "${c%%:*}" = 6 ]; then chk 14 '[ "$rc" = 6 ] && [ ! -e "$R/STOPPED.txt" ]'
  else chk 14 "[ \"\$rc\" = ${c%%:*} ] && grep -q \"${c#*:}\" \"\$R/STOPPED.txt\" && grep -q \"^RC=${c%%:*} \" \"\$R/done.txt\""; fi
done
# ⑰ 후보 파일 벌크 ≠ 카드 comp1 V0 → preflight 종료 8 → RC 8 · 본 실행 안 함
fresh; mktoy "$T/src_wb" "" 0000000000000000000000000000000000000000000000000000000000000000; rc=$(run 119 MODE=sweep PLANE=toy SRC="$T/src_wb"); R=$J/gbth_119
chk 17 '[ "$rc" = 8 ]'; chk 17 'grep -q "벌크 sha256 ≠ 카드 벌크 comp1 V0" "$R/STOPPED.txt"'; chk 17 'grep -q "^RC=8 " "$R/done.txt"'
chk 17 'grep -q "벌크 거부" "$R/preflight.log"'; chk 17 '! grep -q -- "--device cuda" "$T/py_args.txt"'; chk 17 '[ ! -e "$R/out/sweep_toy.json" ]'
# ⑱ 개정 1 후보 파일 (gb_csl_candidates/v1) → 드라이버 preflight 거부 → RC 2 · 본 실행 안 함
fresh; mktoy "$T/src_old" old; rc=$(run 120 MODE=sweep PLANE=toy SRC="$T/src_old"); R=$J/gbth_120
chk 18 '[ "$rc" = 2 ]'; chk 18 'grep -q "preflight" "$R/STOPPED.txt"'; chk 18 'grep -q "개정 2" "$R/preflight.log"'; chk 18 '! grep -q -- "--device cuda" "$T/py_args.txt"'
# ⑲ rot 꼴 후보가 든 후보 파일 → 드라이버 preflight 거부 → RC 2 (개정 2 ② ref 꼴만)
fresh; mktoy "$T/src_rot" rot; rc=$(run 121 MODE=sweep PLANE=toy SRC="$T/src_rot"); R=$J/gbth_121
chk 19 '[ "$rc" = 2 ]'; chk 19 'grep -q "ref 꼴만" "$R/preflight.log"'; chk 19 '! grep -q -- "--device cuda" "$T/py_args.txt"'; chk 19 '[ ! -e "$R/out/sweep_toy.json" ]'
# ⑮ 새 파일에 홈 경로 · 주소 없음 (패턴은 조각으로 — 이 파일이 자기 자신에 걸리지 않게)
B='(^|[[:space:]"=(:])'; PAT="${B}/ho""me/[a-z]|${B}/ro""ot/|([0-9]{1,3}\.){3}[0-9]{1,3}"
leak() { grep -nE "$PAT" "$1" | head -1 | cut -c1-80; }
printf 'PY=/ho''me/someone/x\n' > "$T/neg1"; printf 'J=$T/ho''me/work\n' > "$T/neg2"; printf 'ssh u@10.1.''2.3\n' > "$T/neg3"
chk 15 '[ -n "$(leak "$T/neg1")" ] && [ -z "$(leak "$T/neg2")" ] && [ -n "$(leak "$T/neg3")" ]'   # 패턴이 헛것이 아닌지 (음성 · 양성 대조)
for f in "$RUNNER" "$HERE/watch_gb_theta_uma_ibb.sh" "$HERE/gb_theta_uma.py" "$HERE/gb_csl_bicrystal.py" "$HERE/test_run_gb_theta_uma_ibb.sh"; do
  if [ -s "$f" ] && [ -z "$(leak "$f")" ]; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [15] $f: $(leak "$f")"; fi   # 파일이 없으면 통과가 아니다
done
echo "시험 $ok/$((ok+bad))"; [ $bad = 0 ]
