#!/bin/bash
# watch_qe_chain_ibb.sh — ibb 의 QE 잡 맞춤 감시 ('서버매니저' ⑤ 화면): 사슬 (01_* → 02_* → 03_* : vc-relax/relax · scf · nscf) 이나 단일 scf (scf.in · 벤치).
#   watch -n 30 'bash ~/work/ibb_jobs/watch_qe_chain_ibb.sh 383558'
#   계산 폴더 = RUN (주면 그것) · 아니면 ~/ahj/runs/*_<JOBID> · ~/work/ibb_jobs/*_<JOBID>.
#   재현 판정 기준 (결과 전에 정한 값 · 환경변수):
#     띠틈 사슬  GAP_REF eV · GAP_TOL eV · VOL_TOL % (기본 = LZO_gap 3.9345 · 0.005 · 0.1)
#     에너지     E_REF Ry · E_TOL Ry (기본 1e-7) — E_REF 를 주면 이쪽으로 판정 · WALL_REF s · MEM_REF GB 는 나란히 보이기만 (합격선 아님)
# 보는 것: Slurm 상태 · 단계 표 · 이완 (BFGS 스텝 · 에너지 · 힘 · 압력 · 부피) · scf (반복 · 정확도) · nscf (k 점)
#          · GPU 메모리 (장 수 · 지금 / 최대 — 장마다) · 경고 (QE 오류 · 미수렴 · 최대 스텝 · 메모리) · 끝나면 판정.
# 못 하는 것: 계산이 옳은지는 판정하지 않는다 (정해 둔 기준과 대조만) · ETA 없음 · 0N_*.in · scf.in 밖의 입력은 못 본다
#            · 큐를 떠난 잡은 sacct 한 줄만 · 경고 문자열 목록에 없는 고장은 못 잡는다 · nscf 가 k 점 줄을 안 찍으면 0 으로 보인다.
#   단계 이름 = 두 자리 번호 NN_*.in (00–99) · 9 개 넘으면 한 줄로 센다 · VERDICT=none 이면 끝나도 판정하지 않는다 (값은 판독 도구로) · STOPPED.txt 를 보인다
#   bash watch_qe_chain_ibb.sh --selftest   # 가짜 출력으로 단계 · 판정 · 경고 길 확인 (음성 포함)
set +H

main() {
  local J=$1 q alive R f n m line="" cur="" o calc
  GAP_REF=${GAP_REF:-3.9345}; GAP_TOL=${GAP_TOL:-0.005}; VOL_TOL=${VOL_TOL:-0.1}
  echo "══ QE 사슬 · 잡 $J · $(date '+%m-%d %H:%M:%S') ══"
  q=$(squeue -j "$J" -h -o "%j %T · 경과 %M / 한도 %l · %R" 2>/dev/null)
  if [ -n "$q" ]; then echo "Slurm  $q"
  else echo "Slurm  큐에 없음 · sacct: $(sacct -j "$J" -X -n -o State,Elapsed,ExitCode 2>/dev/null | head -1 | xargs)"; fi
  case $q in *RUNNING*) alive=1;; *) alive=0;; esac
  R=${RUN:-$(ls -d "$HOME"/ahj/runs/*_"$J" "$HOME"/work/ibb_jobs/*_"$J" 2>/dev/null | head -1)}
  [ -d "$R" ] || { echo "폴더   아직 없음 — 잡이 시작하면 생긴다"; return 0; }
  case $R in "$HOME"/*) echo "폴더   ~${R#$HOME}";; *) echo "폴더   $R";; esac
  cd "$R" || return 0
  local ntot=0 nd=0 nw=0 nbad=0 run_n="" bad_n=""
  for f in $(ls [0-9][0-9]_*.in scf.in 2>/dev/null); do
    n=${f%.in}; ntot=$((ntot+1))
    if [ ! -s "$n.out" ]; then m="대기"; nw=$((nw+1))
    elif grep -aq "convergence NOT achieved" "$n.out"; then m="미수렴"; nbad=$((nbad+1)); bad_n=$n; cur=$n   # QE 는 미수렴에도 JOB DONE 을 찍는다
    elif grep -aq "JOB DONE" "$n.out"; then m="끝"; nd=$((nd+1))
    elif [ $alive = 1 ]; then m="진행"; cur=$n; run_n=$n
    else m="멈춤"; cur=$n; nbad=$((nbad+1)); bad_n=$n; fi
    line="$line  $n[$m]"
  done
  if [ $ntot -gt 8 ]; then echo "단계   $ntot 개 · 끝 $nd · 진행 ${run_n:--} · 대기 $nw · 멈춤/미수렴 $nbad${bad_n:+ ($bad_n)}"   # 긴 사슬은 한 줄로 센다 (watch 폭)
  else echo "단계 $line"; fi
  if [ -n "$cur" ]; then
    o=$cur.out
    calc=$(grep -aoE "calculation *= *'[a-z-]+'" "$cur.in" | grep -oE "[a-z-]+'$" | tr -d "'")
    calc=${calc:-scf}   # 줄이 없으면 QE 기본값
    case $calc in
      vc-relax|relax)
        echo "이완   $calc · BFGS $(grep -a 'number of bfgs steps' "$o" | tail -1 | awk '{print $NF}') 스텝 · SCF $(grep -ac '^!' "$o") 번 · E $(grep -a '^!' "$o" | tail -1 | awk '{print $(NF-1)}') Ry"
        echo "       힘 $(grep -a 'Total force' "$o" | tail -1 | awk '{print $4}') · P $(grep -a 'P=' "$o" | tail -1 | awk '{print $NF}') kbar · V $(grep -a 'new unit-cell volume' "$o" | tail -1 | sed -E 's/.*\( *([0-9.]+) Ang.*/\1/') Å³ · 정확도 $(grep -a 'estimated scf accuracy' "$o" | tail -1 | awk '{print $(NF-1)}')"
        grep -aq "bfgs converged" "$o" && echo "       ✅ bfgs converged — 마지막 scf 중";;
      scf)
        echo "scf    반복 $(grep -ac 'iteration #' "$o") · 정확도 $(grep -a 'estimated scf accuracy' "$o" | tail -1 | awk '{print $(NF-1)}') Ry";;
      nscf)
        echo "nscf   k 점 $(grep -ac 'Computing kpt #' "$o") / $(grep -a 'number of k points=' "$o" | head -1 | awk '{print $5}')";;
      *) echo "계산   ${calc:-?} · 줄 $(wc -l < "$o")";;
    esac
  fi
  if [ -s gpumem.csv ]; then
    local ng; ng=$(awk -F, '{print $1}' gpumem.csv | sort -u | wc -l)
    local now=""; [ -s done.txt ] || now=" · 지금 $(tail -n "$ng" gpumem.csv | sort -t, -k2 -n | tail -1 | awk -F, '{printf "%.1f", $2/1024}') GB"   # 끝난 잡엔 '지금' 이 없다
    echo "GPU    ${ng} 장${now} · 최대 $(sort -t, -k2 -n gpumem.csv | tail -1 | awk -F, '{printf "%.1f", $2/1024}') GB / 24 (장마다)${MEM_REF:+ · 기준 $MEM_REF GB}"
  fi
  grep -aiE "Error in routine|convergence NOT achieved|maximum number of steps|cannot allocate|out of memory|CUDA error" [0-9][0-9]_*.out scf.out 2>/dev/null | head -3 | cut -c1-110 | sed 's/^/⚠ 경고 /'
  # 정상 종료에도 stderr 에 찍히는 줄은 거른다: IEEE 예외 알림 · NVHPC 의 'FORTRAN STOP' (코드 없는 것만)
  local BENIGN='IEEE|ieee_|floating-point|^ *FORTRAN STOP *$|^ *$'
  for f in [0-9][0-9]_*.err scf.err; do [ -s "$f" ] && grep -avqE "$BENIGN" "$f" && echo "err    $f: $(grep -avE "$BENIGN" "$f" | tail -1 | cut -c1-90)"; done
  [ -s volume.txt ] && echo "부피   $(cat volume.txt)"
  [ -s STOPPED.txt ] && echo "⚠ 멈춤 $(head -1 STOPPED.txt | cut -c1-100)"
  if [ -s done.txt ]; then
    echo "끝     $(cat done.txt)"
    local g dv e w
    if [ "${VERDICT:-}" = none ]; then
      echo "판정   없음 — 이 사슬의 값은 판독 도구로 본다 (사용자가 판독을 부를 때)"
    elif [ -n "${E_REF:-}" ]; then
      e=$(grep -ah '^!' [0-9][0-9]_*.out scf.out 2>/dev/null | tail -1 | awk '{print $(NF-1)}')
      w=$(sed -nE 's/.*WALL_S=([0-9]+).*/\1/p' done.txt)
      if [ -n "$e" ]; then
        awk -v e="$e" -v r="$E_REF" -v t="${E_TOL:-1e-7}" -v w="$w" -v wr="${WALL_REF:-}" 'BEGIN{d=e-r; a=(d<0?-d:d); s=(wr!="" && w>0) ? sprintf(" · 시간 %d s (기준 %d s · 빠르기 ×%.2f)", w, wr, wr/w) : ""; printf "판정   E %s Ry (기준 %s · 차 %+.1e)%s → %s\n", e, r, d, s, (a<=t) ? "재현 ✅" : "기준 넘음 ⚠ (원인 보고 · 실패 아님)"}'
      else echo "판정   — 에너지 줄이 없다 (RC 확인)"; fi
    else
      g=$(grep -a "highest occupied, lowest unoccupied" [0-9][0-9]_*.out 2>/dev/null | tail -1 | awk '{printf "%.4f", $NF-$(NF-1)}')
      dv=$(sed -nE 's/.*diff_percent=(-?[0-9.]+).*/\1/p' volume.txt 2>/dev/null)
      if [ -n "$g" ] && [ -n "$dv" ]; then
        awk -v g="$g" -v r="$GAP_REF" -v gt="$GAP_TOL" -v dv="$dv" -v vt="$VOL_TOL" 'BEGIN{dg=g-r; a=(dg<0?-dg:dg); b=(dv<0?-dv:dv); printf "판정   띠틈 %.4f eV (기준 %s · 차 %+.4f) · 부피 차 %+.3f %% → %s\n", g, r, dg, dv, (a<=gt && b<=vt) ? "재현 ✅" : "기준 넘음 ⚠ (원인 보고 · 실패 아님)"}'
      else echo "판정   — 띠틈 또는 부피 줄이 없다 (RC 확인)"; fi
    fi
  fi
}

selftest() {
  local T ok=0 bad=0 out
  T=$(mktemp -d)
  squeue() { [ -n "$FAKE_Q" ] && echo "$FAKE_Q"; }
  sacct() { echo "FAILED 00:10:00 2:0"; }
  mk() { mkdir -p "$T/$1"; for s in 01_vcrelax:vc-relax 02_scf:scf 03_nscf_gap:nscf; do echo "  calculation = '${s#*:}'" > "$T/$1/${s%%:*}.in"; done; }
  chk() { if echo "$out" | grep -q -- "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] '$2' 없음"; echo "$out" | sed 's/^/    /'; fi; }
  nchk() { if echo "$out" | grep -q -- "$2"; then bad=$((bad+1)); echo "FAIL [$1] '$2' 가 있으면 안 됨"; else ok=$((ok+1)); fi; }
  done_case() {  # $1 폴더 · $2 VBM · $3 CBM · $4 부피 차
    mk "$1"; for s in 01_vcrelax 02_scf; do echo "JOB DONE" > "$T/$1/$s.out"; done
    printf "highest occupied, lowest unoccupied level (ev):     %s   %s\nJOB DONE\n" "$2" "$3" > "$T/$1/03_nscf_gap.out"
    echo "volume_A3 new=120.1 ref=120.0 diff_percent=$4" > "$T/$1/volume.txt"; echo "RC=0 WALL_S=900" > "$T/$1/done.txt"; }
  # A 이완 진행 중
  mk A; printf '!    total energy              =    -500.12345678 Ry\n     number of bfgs steps   =    3\n          total   stress  (Ry/bohr**3)    (kbar)     P=       -1.23\n     new unit-cell volume =    810.0 a.u.^3 (   120.06965 Ang^3 )\n     Total force =     0.012300     Total SCF correction =     0.000010\n     estimated scf accuracy    <       0.00001234 Ry\n' > "$T/A/01_vcrelax.out"
  printf '0, 10240\n0, 15360\n0, 12288\n' > "$T/A/gpumem.csv"
  out=$(FAKE_Q="LZO_gap RUNNING · 경과 5:00 / 한도 4:00:00 · gpu03" RUN=$T/A main 1); chk A "01_vcrelax\[진행\]"; chk A "BFGS 3 스텝"; chk A "P -1.23 kbar"; chk A "V 120.06965"; chk A "최대 15.0 GB"; nchk A "판정"
  # B 끝 · 기준 안 (양성)
  done_case B 6.7420 10.6765 0.010; out=$(FAKE_Q="" RUN=$T/B main 1); chk B "03_nscf_gap\[끝\]"; chk B "재현 ✅"
  # C 띠틈 0.01 eV 어긋남 (음성)
  done_case C 6.7420 10.6865 0.010; out=$(FAKE_Q="" RUN=$T/C main 1); chk C "기준 넘음"
  # D 부피 0.2 % 어긋남 (음성)
  done_case D 6.7420 10.6765 -0.200; out=$(FAKE_Q="" RUN=$T/D main 1); chk D "기준 넘음"
  # E QE 오류 줄 · 큐에 없음 → 멈춤 (음성)
  mk E; printf ' Error in routine cdiaghg (12):\n problems computing cholesky\n' > "$T/E/01_vcrelax.out"; echo "Note: The following floating-point exceptions are signalling: IEEE_UNDERFLOW_FLAG" > "$T/E/01_vcrelax.err"
  out=$(FAKE_Q="" RUN=$T/E main 1); chk E "01_vcrelax\[멈춤\]"; chk E "⚠ 경고"; nchk E "err "
  # G 진짜 오류 줄은 err 로 보인다 · B 의 FORTRAN STOP 은 안 보인다 (음성 · 양성)
  mk G; echo "MPI_ABORT was invoked on rank 0" > "$T/G/01_vcrelax.err"; out=$(FAKE_Q="" RUN=$T/G main 1); chk G "err    01_vcrelax.err: MPI_ABORT"
  echo "FORTRAN STOP" > "$T/B/01_vcrelax.err"; out=$(FAKE_Q="" RUN=$T/B main 1); nchk B2 "err "; chk B2 "재현 ✅"
  # H 이완 끝 · scf 진행 중 → 부피 줄은 보이고 판정은 아직 없다
  mk H; echo "JOB DONE" > "$T/H/01_vcrelax.out"; echo "iteration #  3" > "$T/H/02_scf.out"; echo "volume_A3 new=123.844 ref=123.869 diff_percent=-0.020" > "$T/H/volume.txt"
  out=$(FAKE_Q="LZO_gap RUNNING · 경과 9:00 / 한도 4:00:00 · gpu02" RUN=$T/H main 1); chk H "부피   volume_A3"; chk H "02_scf\[진행\]"; nchk H "판정"
  # I 단일 scf 벤치 · 4 장 · 에너지 기준 안 (양성)
  mkdir -p "$T/I"; echo "  calculation = 'scf'" > "$T/I/scf.in"; printf '!    total energy              =   -2428.95718261 Ry\nJOB DONE\n' > "$T/I/scf.out"; echo "RC=0 WALL_S=900" > "$T/I/done.txt"
  printf '0, 15000\n1, 14000\n2, 14500\n3, 13000\n0, 12000\n1, 11000\n2, 10000\n3, 9000\n' > "$T/I/gpumem.csv"
  out=$(FAKE_Q="" E_REF=-2428.95718263 WALL_REF=1234 MEM_REF=14.4 RUN=$T/I main 1); chk I "scf\[끝\]"; chk I "재현 ✅"; chk I "빠르기 ×1.37"; chk I "4 장 · 최대 14.6 GB"; nchk I "지금"; chk I "기준 14.4 GB"
  # J 에너지 1e-6 Ry 어긋남 (음성) · 에너지 모드에선 띠틈 줄을 안 찾는다
  mkdir -p "$T/J"; cp "$T/I/scf.in" "$T/I/done.txt" "$T/J/"; printf '!    total energy              =   -2428.95718163 Ry\nJOB DONE\n' > "$T/J/scf.out"
  out=$(FAKE_Q="" E_REF=-2428.95718263 RUN=$T/J main 1); chk J "기준 넘음"; nchk J "띠틈"
  # K 단일 scf · calculation 줄 없음 · 진행 중 → scf 로 읽는다
  mkdir -p "$T/K"; echo "  ecutwfc = 52" > "$T/K/scf.in"; printf ' iteration #  4\n     estimated scf accuracy    <       0.00031 Ry\n' > "$T/K/scf.out"; printf '0, 8000\n1, 9000\n2, 8500\n3, 7000\n' > "$T/K/gpumem.csv"
  out=$(FAKE_Q="K_G4p RUNNING · 경과 3:00 / 한도 1:30:00 · gpu02" RUN=$T/K main 1); chk K "scf\[진행\]"; chk K "scf    반복 1"; chk K "4 장 · 지금 8.8 GB · 최대 8.8 GB"
  # L 긴 사슬 (12 단계 · 두 자리) · 5 끝 · 06 진행 → 한 줄 셈 (양성)
  mkdir -p "$T/L"; for i in 01 02 03 04 05 06 07 08 09 10 11 12; do echo "  calculation = 'scf'" > "$T/L/${i}_d.in"; done
  for i in 01 02 03 04 05; do printf 'convergence has been achieved\nJOB DONE.\n' > "$T/L/${i}_d.out"; done; printf ' iteration #  7\n' > "$T/L/06_d.out"
  out=$(FAKE_Q="gbsep010 RUNNING · 경과 9:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/L main 1); chk L "단계   12 개 · 끝 5 · 진행 06_d · 대기 6"; chk L "scf    반복 1"; nchk L "01_d\["
  # M 미수렴인데 JOB DONE → '끝' 이 아니라 미수렴 · 멈춤 파일 · VERDICT=none 은 판정 안 함 (음성)
  printf 'convergence NOT achieved after 300 iterations\nJOB DONE.\n' > "$T/L/06_d.out"; echo "STOP 06_d rc=4 (수렴 실패)" > "$T/L/STOPPED.txt"; echo "RC=4 WALL_S=100" > "$T/L/done.txt"
  out=$(FAKE_Q="" VERDICT=none RUN=$T/L main 1); chk M "멈춤/미수렴 1 (06_d)"; chk M "⚠ 멈춤 STOP 06_d"; chk M "판정   없음"; nchk M "띠틈"; nchk M "끝 6"
  # N 짧은 사슬에서 미수렴 칸 (음성 · 옛 화면 꼴)
  mk N; printf 'JOB DONE\n' > "$T/N/01_vcrelax.out"; printf 'convergence NOT achieved\nJOB DONE\n' > "$T/N/02_scf.out"
  out=$(FAKE_Q="" RUN=$T/N main 1); chk N "02_scf\[미수렴\]"; nchk N "02_scf\[끝\]"
  # F 폴더 없음
  out=$(FAKE_Q="LZO_gap PENDING · 경과 0:00 / 한도 4:00:00 · (Resources)" RUN=$T/none main 1); chk F "아직 없음"
  rm -rf "$T"; echo "selftest ${ok}/$((ok+bad))"; [ $bad = 0 ]
}

case ${1:-} in
  --selftest) selftest;;
  ''|-h|--help) sed -n '2,12p' "$0";;
  *) main "$1";;
esac
