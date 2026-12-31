#!/usr/bin/env bash
# red_more_ibb.sh [start|stop|upload] — SIB 환원 차례 1 단계의 보충 세트 (개정 1 ㄹ · 열 종 · 시작 서른셋) 를 학교 클러스터 (ibb) 의 CPU 에서 돌린다 (분자 계산 ORCA). 로그인 노드에서 부른다.
#   start (안 적으면 이것)  아래 표의 잡 넷을 낸다 (칸 열씩 = 40 · DEM 몫 20 을 남긴다). 1 단계의 잡 (sib_a – sib_d) 이 큐에 있으면 표에 적은 그 잡이 끝난 뒤에 저절로 시작한다 — 넷이 한꺼번에 돌아 칸을 넘기지 않게.
#                           꺼지거나 시간 한도에 걸린 뒤 이어 돌릴 때도 같은 줄이다 (끝난 계산은 다시 안 돈다 · 큐에 있는 잡은 또 안 낸다)
#   stop                    표의 잡만 거둔다 — 돌던 계산 하나씩만 버려진다
#   upload                  잡이 다 끝나면 결과를 저장소의 새 폴더 하나로 올린다 (GitHub 아이디 · 토큰을 한 번 묻는다 · 계산 노드의 이름도 가린다). 끝난 것만 먼저 올리려면 PART=1
#   붙이는 줄 = kb/projects/sib_reduction_more_2026_12_31.md. 바꿀 수 있는 것 (환경 변수): RETRY=1 — 기계 탓으로 멈춘 계산을 한 번 더 · TL=5-00:00:00 — 잡의 시간 한도 (기본 7 일).
# 돌리는 도구와 잡 파일은 1 단계의 것 (red_orca.py · red_ibb.py · red_ibb.sbatch) 그대로다. 이 스크립트도 red_ibb.sh 와 세트 · 표 · 기다릴 잡 · 개정 1 의 승인 확인만 다르다.
# 순서: ① 프로그램 · 큐 → ② 필요한 파일만 받기 (~/work/sib_more/<판>) → ③ 지문 · 세트 · 승인 → ④ MPI → ⑤ 제출.
# ⛔ 못 하는 것: ORCA 와 MPI 를 깔지 않는다 · 자리가 언제 나는지는 Slurm 이 정한다 · 1 단계의 잡이 멈춰서 끝난 것인지는 안 본다 (그래도 시작한다 — 이 세트는 1 단계의 결과를 안 쓴다) · 결과를 판정하지 않는다.
set +H; set -o pipefail; export GIT_TERMINAL_PROMPT=0 PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
B=claude/friendly-meitner-lldvar; M=$HOME/work/Yonghoon-DEM-DFT; A=$HOME/apps; L=$HOME/work/ibb_jobs; PYX=$A/miniforge3/envs/uma/bin/python
O=$A/orca-6.1.1/orca; P=$A/openmpi-4.1.6-conda; CARD=db/properties/sib_reduction_order_estimand_2026_12_30.json; SET=db/inputs/sib_reduction_more_2026_12_31; CAP=120; AMEND=D-2026-12-30-sib-reduction-order-amend1
R=$HOME/work/runs/sib_more_2026_12_31
# 잡 | 종 | 기다릴 1 단계의 잡
T="e|na_emc|a
f|na3_pf6_2 na_vc|b
g|g0r_dfdmc g0r_tfdmc na_ec_a na_fec_a|c
h|na_fec li_fec li_ec|d"
PINS="2a4062dcd868e8437ac321879d24219109b4c64d553588a53ad14eb85a0a7082  tools/sib/red_orca.py
40d3d29f670bb80e049955b0a32689242e1b0a7997ebfadc08279e9ad3fcba34  tools/sib/red_ibb.py
c198fb52a444a31ca0243818a5ba80ed2c3f8e595225e2922336ae60ad921cf9  tools/sib/red_ibb.sbatch
faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py
552d9f23a1632d5c2bc38e2565c43219b5c1ac7912d2dc1ba1f1bc5ba7d0122b  tools/zn/zn_funnel.py
9cc0104f790ee95e5e3b19158e2e7d19b59a07e40c505b25e2ef4b7a326bae93  tools/zn/zn_search.py
7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py
49947b780f6eb217a9a69f466138695f6046afd91ec6b5fc107f31b5788d2dd6  tools/zn/zn_slurm.py
27e222ca6e248356fadf4d22754fb691b1074677ebeb5026aae63bb86799ffea  tools/zn/zn_seed.py
458d188dcbb34bf55c089578aff47813600460df5966ece6a0fc0fa26f2c7865  tools/zn/zn2_ibb.py
e309153e7bd05ea4b5f3e2bf5b6aa63e61b03541420643c9e5b892ae7e040f74  tools/zn/zn3_ibb.py
ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  tools/zn/zn_collect.py
cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh
b9de4c82f375f559cdb24cf9f5ad7559e13dfbbb102875b6f19cb28c51cf9981  db/inputs/sib_reduction_more_2026_12_31/SHA256SUMS"
for v in $(compgen -e | grep -E '^(OMPI|PMIX|PRTE|OPAL)_'); do unset "$v"; done      # 이 기계의 다른 MPI 설정이 섞이지 않게 (이 스크립트 안에서만)

stop() { echo "⛔ $1"; exit 1; }          # 붙이는 줄이 이어서 '화면을 그대로 보내 주세요' 를 찍는다
short() { echo "${1/#$HOME/\~}"; }
lost() { grep 'not found' | sed -E 's/^[[:space:]]+//; s/ =>.*//' | sort -u | head -3 | tr '\n' ' '; }
queue() { Q=$(squeue -u "$USER" -h -p cpu -o '%j %i %T %C') || stop "squeue 조회 실패 — 큐를 못 본다"; }
inq() { printf '%s\n' "$Q" | awk -v n="sib_$1" '$1 == n { print $2, $3; exit }'; }      # 큐에 있는 우리 잡 → 번호 상태
before() { printf '%s\n' "$Q" | awk -v k="sib_$1" '$1 == k || $1 ~ /^zn[0-9]/ { printf ":%s", $2 }'; }      # 기다릴 잡 — 표에 적은 1 단계의 잡과, 큐에 있는 Zn 잡 전부 (DEM 몫의 칸을 쓰지 않게)
col() { printf '%s\n' "$T" | awk -F'|' -v x="$1" -v c="$2" '$1 == x { print $c }'; }
ALL=$(printf '%s\n' "$T" | cut -d'|' -f1)
what=${1:-start}
case "$what" in start|stop|upload) ;; *) stop "할 일은 start · stop · upload 가운데 하나다";; esac
for x in sbatch squeue scancel sinfo git tar sha256sum ldd awk; do command -v "$x" > /dev/null 2>&1 || stop "$x 가 없다 (ibb 로그인 노드에서 붙인다)"; done
"$PYX" -I -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2> /dev/null || stop "python 3.8 이상이 없다 ($(short "$PYX"))"

if [ "$what" = stop ]; then
  queue; for x in $(printf '%s\n' $ALL | tac); do read -r j st <<< "$(inq $x)"; if [ -n "$j" ]; then scancel "$j" && echo "   sib_$x (잡 $j · $st) 를 거뒀다"; else echo "   sib_$x 는 큐에 없다"; fi; done
  for i in $(seq 30); do queue; y=; for x in $ALL; do y=$y$(inq $x); done; [ -z "$y" ] && { echo "✅ 멈췄다 — 끝난 계산은 그대로 있다 (이어 돌릴 때는 제출한 줄을 다시 붙인다)"; exit 0; }; sleep 2; done; stop "1 분이 지나도 큐에 남아 있다"
fi
if [ "$what" = upload ]; then
  W=$(cat "$R/TOOLS" 2> /dev/null) && ( cd "$W" && sha256sum -c --quiet SIB_PINS ) || stop "올릴 폴더나 도구가 없다 ($(short "$R"))"
  queue; y=; for x in $ALL; do read -r j st <<< "$(inq $x)"; [ -n "$j" ] && { y="$y $x"; echo "── sib_$x: 아직 큐에 있다 (잡 $j · $st)"; }; done
  [ -z "$y" ] || [ "${PART:-0}" = 1 ] || stop "다 끝난 뒤에 한 번에 올린다 (아이디와 토큰을 한 번만 넣게). 끝난 것만 먼저 올리려면 줄 앞에 PART=1 을 붙인다"
  exec "$PYX" -I -X utf8 -B "$W/tools/sib/red_ibb.py" collect --root "$R" --repo "$M" --dest "db/raw/$(basename "$SET")" --label ibb --skip $y
fi

echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — ibb · SIB 환원 차례 1 단계의 보충 세트 · 잡 넷 (칸 열씩) · 다른 잡은 건드리지 않는다"
echo "== ① 프로그램 · 큐"
case "$HOME" in *,*) stop "홈 폴더 이름에 쉼표가 있다 — Slurm 이 잡에 넘길 변수를 쉼표로 자른다";; esac
[ -x "$O" ] && [ -x "$P/bin/mpirun" ] || stop "ORCA 나 MPI 가 없다 ($(short "$A"))"
queue; echo "   이 계정의 CPU 잡: $(printf '%s\n' "$Q" | awk 'NF == 4 { n++; if ($3 == "RUNNING") c += $4 } END { printf "%d 개 · 지금 쓰는 칸 %d (한도 60)", n, c }')"
N=; for x in $ALL; do read -r j st <<< "$(inq $x)"
  if [ -n "$j" ]; then echo "   sib_$x: 이미 큐에 있다 (잡 $j · $st) — 또 내지 않는다"
  elif [ -e "$R/$x/END.txt" ]; then echo "   sib_$x: 맡은 종이 다 끝나 있다 — 올리는 줄을 붙인다"
  else N="$N $x"; fi; done
[ -n "$N" ] || { echo "✅ 새로 낼 잡이 없다"; exit 0; }

echo "== ② 파일 받기"
FR=refs/znfetch/x$$-$RANDOM
git -C "$M" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$M" rev-parse --verify -q "$FR^{commit}") && git -C "$M" update-ref -d "$FR" || stop "GitHub 에서 $B 를 못 받았다"
W=$HOME/work/sib_more/${REV:0:12}; F="$(printf '%s\n' "$PINS" | awk '$2 !~ /SHA256SUMS$/ { print $2 }' | tr '\n' ' ')$SET $CARD db/governance/decisions.json"
git -C "$M" ls-tree -r "$REV" -- $F | awk '{ print $3 }' | sort -u | git -C "$M" -c fetch.negotiationAlgorithm=noop fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin 2> /dev/null      # 한 번에 받아 둔다 (안 되면 아래에서 하나씩 받는다)
mkdir -p "$W" && git -C "$M" archive "$REV" $F | tar -x -C "$W" || stop "파일을 못 풀었다"
echo "   판: $(git -C "$M" --no-pager log -1 --format='%h · %ci' "$REV")"

echo "== ③ 지문 · 세트 · 승인"
printf '%s\n' "$PINS" > "$W/SIB_PINS" && ( cd "$W" && sha256sum -c --quiet SIB_PINS && "$PYX" -B tools/sib/red_orca.py check "$SET" --approved ) || stop "지문이나 승인이 안 맞는다 — 내지 않았다"
"$PYX" -I -c 'import json, sys; d = [x for x in json.load(open(sys.argv[1], encoding="utf-8"))["decisions"] if x["id"] == sys.argv[2]]; sys.exit(not (len(d) == 1 and d[0]["decision_state"] == "active" and d[0]["ratification"]["state"] == "ratified"))' "$W/db/governance/decisions.json" $AMEND 2> /dev/null || stop "개정 1 이 승인되지 않았다 — 내지 않았다"

echo "== ④ MPI — ~${P#"$HOME"}"
x=$(LD_LIBRARY_PATH=$P/lib:${O%/*}:${O%/*}/lib ldd "$P/bin/mpirun" "$(ls "${O%/*}"/orca_*_mpi | head -1)" 2>&1 | lost); [ -z "$x" ] || stop "빠진 라이브러리: $x"
x=$(OPAL_PREFIX=$P PATH=$P/bin:$PATH LD_LIBRARY_PATH=$P/lib OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_hwloc_base_binding_policy=none timeout 60 mpirun --oversubscribe -np 2 sh -c 'echo rank$OMPI_COMM_WORLD_RANK' 2>&1 | grep -E '^rank[01]$' | sort | tr '\n' ' ')
[ "$x" = "rank0 rank1 " ] || stop "랭크 둘이 안 뜬다"; echo "   랭크 둘 시험 ✓"

echo "== ⑤ 제출 — 잡마다 랭크 다섯 (칸 열) · 메모리 40 GB · 한도 ${TL:-7-00:00:00}"
mkdir -p "$L" "$R" && touch "$R/JOBS" && echo "$W" > "$R/TOOLS" && cat > "$R/watch.sh" <<W2 || stop "실행 폴더를 못 만들었다"
export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
exec "$PYX" "$W/tools/sib/red_ibb.py" status --root "$R" --set "$SET" --width "\${COLUMNS:-150}"
W2
for x in $N; do
  d=$(before $(col $x 3))
  raw=$(sbatch --parsable -J sib_$x --no-requeue ${d:+--dependency=afterany$d} -t "${TL:-7-00:00:00}" "--output=$L/%x_%j.log" --export=REPO="$W",HOME="$HOME",PYX="$PYX",MPI="$P",ORCA="$O",SET="$SET",WORK="$R/$x",SPECIES="$(col $x 2 | tr ' ' :)",CAP="$CAP",RETRY="${RETRY:-0}" "$W/tools/sib/red_ibb.sbatch") || stop "sbatch 가 거절했다 (위 줄)"
  j=${raw%%;*}; printf '%s\n' "$j" | grep -qxE '[0-9]+' || stop "sbatch 응답이 이상하다 ('$raw') · 접수됐는지 모른다 — 다시 붙이지 말고 이 화면을 보내 주세요"
  { grep -v "^$x " "$R/JOBS"; echo "$x $j"; } > "$R/JOBS.new"; mv "$R/JOBS.new" "$R/JOBS"; echo "   sib_$x = 잡 $j · 종 $(col $x 2)${d:+ · 앞 잡 ${d#:} 이 끝난 뒤}"
done
sleep 5; for x in $N; do y=$(squeue -h -n sib_$x -u "$USER" -o '%T %r' | head -1); case "$y" in RUNNING*) z="돌기 시작했다";; PENDING*) z="기다리는 중 (${y#PENDING }) — 자리가 나면 저절로 시작한다";; "") z="큐에 없다 (벌써 끝났거나 꺼졌다 — 아래 화면으로 본다)";; *) z=$y;; esac; echo "   sib_$x: $z"
  case "$y" in *TimeLimit*|*WallDuration*) echo "   ⚠ 시간 한도에 걸려 시작하지 않는다 — 이 화면을 보내 주세요 (한도를 줄여 다시 낸다)";; esac; done
echo "✅ 냈다. 볼 때:"; echo "watch -n 30 'bash \$HOME${R#"$HOME"}/watch.sh'"
