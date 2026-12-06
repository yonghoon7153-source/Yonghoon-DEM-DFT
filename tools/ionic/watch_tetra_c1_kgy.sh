#!/usr/bin/env bash
# watch_tetra_c1_kgy.sh — ③ 사면체 자리 카드 (D-2026-12-01 · 개정 3 = kgy) 블록 1 의 comp1 MD 감시 (서버매니저 ⑤ 꼴).
#   watch -n 30 'bash $HOME/work/runs/watch_tetra_c1_kgy.sh'           # 단계 1 (600 K · 200 ps · 시드 2 3 4)
#   watch -n 30 'TK=800 PROD_PS=100 bash $HOME/work/runs/watch_tetra_c1_kgy.sh'   # 단계 2 는 온도마다
#   bash watch_tetra_c1_kgy.sh --selftest    # 가짜 런 폴더로 단계 · 끝 · 판정 · 경고 길 (음성 포함)
# 읽는 것 (쓰지 않는다 · 상태 파일 $OUT/.watch/ 만 쓴다): 러너 (tools/modelc_v3/run_highT_reseed.sh) 가 만든
#   <OUT>/comp1/s<N>/run_meta.json (드라이버가 시작 즉시 씀 = '시작' 신호) · d0.00_cfg0/T<K>/{md.log, traj.xyz, aimd_results.json,
#   msd.json, run_meta.json (러너 사본)} · <OUT>/logs/run_s<N>.log · nvidia-smi · tmux 세션 tetra_c1_s<N>.
# 판정 (결과 전에 정함 · 2026-12-06): 런마다 끝 = msd.json + aimd_results (T · prod_ps · dt 2 fs · save 100 fs · 프레임 =
#   prod_ps×10) + traj.xyz 프레임 같은 수 + T<K>/run_meta.json 사본. 다 끝 → '완주 n/n' 이고 다음은 g6 · occupancy (G6 · G4).
#   최근 4 ps 평균 T 가 목표 ± 30 K 밖이면 ⚠ (기준 넘음 ≠ 실패 · 카드 게이트 아님).
# 못 하는 것: 물리 판정 (G1–G6 · p_k · q) 은 안 한다 — tools/ionic/tetra_site_occupancy.py 가 한다. msd.json 의 D 는
#   드라이버의 옛 정의라 읽지도 찍지도 않는다. 속도는 이 감시가 처음 본 때부터 잰다 (감시를 늦게 켜면 그때부터).
set -u
NAT_DEFAULT=52

parse_table() {  # nvidia-smi 표의 Processes 칸 → "pid, MiB" (kgy 는 프로세스 조회가 막혀 있다: 'Process-level GPU information is restricted' · rc 1)
  awk '/Processes:/{p=1} p && $1=="|" && $2 ~ /^[0-9]+$/ && $5 ~ /^[0-9]+$/ {m=$(NF-1); sub(/MiB$/,"",m); if (m ~ /^[0-9]+$/) print $5", "m}'
}

gpu_lines() {   # 우리 PID 들의 GPU 메모리 (MiB) 합 · 다른 프로세스 수 · 카드 사용/전체
  local pids="$1" smi="${FAKE_SMI:-}"
  if [ -z "$smi" ]; then command -v nvidia-smi >/dev/null || { echo "GPU    nvidia-smi 없음"; return; }; fi
  local apps card
  if [ -n "$smi" ]; then apps=$(sed -n '1,/^--$/p' "$smi" | grep -v '^--$'); card=$(sed -n '/^--$/,$p' "$smi" | grep -v '^--$')
       [ -n "${FAKE_RESTRICTED:-}" ] && apps=$(parse_table < "$FAKE_RESTRICTED")
  else apps=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null) || apps=$(nvidia-smi 2>/dev/null | parse_table)
       card=$(nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1); fi
  local ours=0 n=0 other=0 pid mem
  while IFS=', ' read -r pid mem; do
    case "$pid$mem" in ''|*[!0-9]*) continue;; esac
    if printf ' %s ' $pids | grep -q " $pid "; then ours=$((ours + mem)); n=$((n + 1)); else other=$((other + 1)); fi
  done <<< "$apps"
  local mx=0 f="$ST/gpu_max_mib"; [ -f "$f" ] && mx=$(cat "$f"); [ "$ours" -gt "$mx" ] && { mx=$ours; echo "$mx" > "$f"; }
  local now=" · 지금 $(awk -v m="$ours" 'BEGIN{printf "%.1f", m/1024}') GB"; [ "$n" = 0 ] && now=" · 지금 0"
  echo "GPU    우리 ${n} 개${now} · 최대 $(awk -v m="$mx" 'BEGIN{printf "%.1f", m/1024}') GB · 카드 $(echo "$card" | awk -F', *' '{printf "%.1f / %.0f GB", $1/1024, $2/1024}') · 다른 프로세스 ${other}"
}

alive_pids() {  # 그 시드의 드라이버 파이썬 PID (명령 줄에 --out_root <OUT>/comp1/s<N> · comm = python*)
  local s="$1" x
  if [ -n "${FAKE_ALIVE+x}" ]; then case " $FAKE_ALIVE " in *" $s "*) echo "9999$s";; esac; return; fi
  for x in $(pgrep -f -- "$OUT/comp1/s$s" 2>/dev/null); do
    case "$(cat /proc/$x/comm 2>/dev/null)" in python*) echo "$x";; esac
  done
}

show() {
  OUT="${1:-$HOME/work/runs/highT_reseed_traj_comp1}"; OUT="${OUT%/}"
  local TK="${TK:-600}" P="${PROD_PS:-200}" SEEDS="${SEEDS:-2 3 4}" EQ="${EQ_PS:-5}"
  local NFR=$((P * 10)) TEND; TEND=$(awk -v a="$EQ" -v b="$P" 'BEGIN{print a+b}')
  ST="$OUT/.watch"; mkdir -p "$ST" 2>/dev/null || ST=$(mktemp -d)
  local short="$OUT"; case $OUT in "$HOME"/*) short="~${OUT#$HOME}";; esac
  echo "══ comp1 사면체 자리 MD (③ 카드 · ${TK} K · 생산 ${P} ps) · tmux tetra_c1_s{${SEEDS// /,}} · $(date '+%m-%d %H:%M:%S') ══"
  local tl="" s
  for s in $SEEDS; do
    if [ -n "${FAKE_TMUX+x}" ]; then case " $FAKE_TMUX " in *" $s "*) tl="$tl · tetra_c1_s$s ✓";; *) tl="$tl · tetra_c1_s$s —";; esac
    elif tmux has-session -t "tetra_c1_s$s" 2>/dev/null; then tl="$tl · tetra_c1_s$s ✓"; else tl="$tl · tetra_c1_s$s —"; fi
  done
  echo "tmux   ${tl# · }"
  [ -d "$OUT/comp1" ] || { echo "폴더   $short/comp1 아직 없음 — 러너가 시작하면 생긴다"; return 0; }
  echo "폴더   $short/comp1/s<N>/d0.00_cfg0/T$TK"
  local stage="" warn=() ends=() mdl=() allp="" nfin=0 nok=0
  for s in $SEEDS; do
    local d="$OUT/comp1/s$s/d0.00_cfg0/T$TK" rm="$OUT/comp1/s$s/run_meta.json" pids st fr=0 nat line t tm
    pids=$(alive_pids "$s"); allp="$allp $pids"
    [ -f "$d/traj.xyz" ] && { nat=$(head -1 "$d/traj.xyz" | tr -d ' '); case "$nat" in ''|*[!0-9]*) nat=$NAT_DEFAULT;; esac
                              fr=$(grep -cx "[[:space:]]*$nat[[:space:]]*" "$d/traj.xyz"); }
    if [ -f "$d/msd.json" ]; then st="끝"
    elif [ -n "$pids" ]; then st="진행"
    elif [ -f "$rm" ] || [ -f "$d/md.log" ]; then st="멈춤"
    else st="대기"; fi
    stage="$stage s$s [$st] ·"
    line=""
    if [ -f "$d/md.log" ]; then
      line=$(grep -av 'Time\[ps\]' "$d/md.log" | tail -n 2000 | awk 'NF>=5{n++; s+=$5; t=$1; last=$5} END{if(n) printf "%s %.0f %s %d", t, s/n, last, n}')
    fi
    if [ "$st" = "진행" ] || [ "$st" = "멈춤" ]; then
      if [ -n "$line" ]; then
        set -- $line; t=$1; tm=$2
        local ph rate="" eta=""
        if awk -v t="$t" -v e="$EQ" 'BEGIN{exit !(t<e)}'; then ph="평형 $(printf '%.1f' "$t")/${EQ} ps"
        else ph="생산 ${fr}/${NFR} 프레임 ($(awk -v f="$fr" -v n="$NFR" 'BEGIN{printf "%.1f", 100*f/n}') %)"; fi
        local rf="$ST/rate_s${s}_T$TK" now e0 t0; now=$(date +%s)
        if [ -f "$rf" ]; then read -r e0 t0 < "$rf"; awk -v a="$t" -v b="$t0" 'BEGIN{exit !(a<b)}' && { echo "$now $t" > "$rf"; e0=$now; t0=$t; }
        else echo "$now $t" > "$rf"; e0=$now; t0=$t; fi
        if [ $((now - e0)) -ge 300 ]; then
          rate=$(awk -v a="$t" -v b="$t0" -v s=$((now - e0)) 'BEGIN{printf "%.2f", (a-b)/(s/3600)}')
          eta=$(awk -v r="$rate" -v t="$t" -v E="$TEND" 'BEGIN{if(r>0) printf "%.1f h", (E-t)/r; else printf "—"}')
          rate=" · 속도 ${rate} ps/h · 남은 ≈ ${eta}"
        else rate=" · 속도 재는 중 (감시 $(( (now - e0) / 60 )) 분째)"; fi
        mdl+=("MD s$s  ${ph} · t $(printf '%.1f' "$t") / ${TEND} ps · T 최근 $(awk -v n="$4" 'BEGIN{printf "%.1f", n*0.002}') ps 평균 ${tm} K${rate}")
        # T 검사는 평균 창 (최근 2,000 스텝 = 4 ps) 이 다 생산 구간에 들어온 뒤에만 — 평형 첫 ps 는 운동 → 위치 에너지 나눔으로
        #   T 가 한 번 떨어졌다 올라오는 게 정상이다 (12-06 첫 화면: 평형 1.8 ps 평균 557–564 K 를 잘못 경고했다).
        awk -v t="$t" -v e="$EQ" -v m="$tm" -v T="$TK" 'BEGIN{d=m-T; exit !(t>=e+4 && (d>30 || d<-30))}' \
          && warn+=("s$s 최근 평균 T ${tm} K — 목표 ${TK} ± 30 K 밖 (기준 넘음 ≠ 실패)")
        case "$3" in *nan*|*NaN*|*inf*) warn+=("s$s md.log 마지막 T = $3");; esac
      else mdl+=("MD s$s  시작함 (run_meta) · md.log 아직 없음 — UMA 올리는 중"); fi
      [ "$st" = "멈춤" ] && warn+=("s$s 멈춤 — 프로세스가 없는데 msd.json 이 없다 (로그 끝을 본다 · 다시 띄우면 그 온도는 처음부터)")
    fi
    if [ "$st" = "끝" ]; then
      nfin=$((nfin + 1))
      local chk; chk=$(python3 - "$d" "$TK" "$P" "$NFR" "$fr" <<'PY'
import json, sys
from pathlib import Path
d, T, P, N, fr = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
bad = []
try:
    a = json.loads((d / "aimd_results.json").read_text())
    for k, want in (("T_K", T), ("prod_ps", P), ("dt_fs", 2.0), ("save_fs", 100.0), ("n_frames", N)):
        if float(a.get(k, "nan")) != want:
            bad.append(f"{k} {a.get(k)} ≠ {want:g}")
except Exception as e:                                                   # noqa: BLE001
    bad.append(f"aimd_results 못 읽음 ({type(e).__name__})")
if fr != N:
    bad.append(f"traj 프레임 {fr} ≠ {N}")
if not (d / "run_meta.json").is_file():
    bad.append("T 폴더 run_meta.json 사본 없음")
print("✓" if not bad else "✗ " + " · ".join(bad))
PY
)
      case "$chk" in "✓") nok=$((nok + 1)); ends+=("s$s ✓ 프레임 $fr · prod $P ps · dt 2 · save 100 · run_meta 사본");;
                     *) ends+=("s$s $chk");; esac
    fi
  done
  echo "단계  ${stage% ·}"
  local m; for m in "${mdl[@]+"${mdl[@]}"}"; do echo "$m"; done
  gpu_lines "$allp"
  local lg
  for lg in "$OUT"/logs/run_s*.log; do
    [ -f "$lg" ] || continue
    grep -anE 'Traceback|[A-Za-z]+Error|out of memory|Killed|⛔' "$lg" | tail -2 | while IFS= read -r x; do echo "⚠      $(basename "$lg"):${x:0:150}"; done
  done
  local w; for w in "${warn[@]+"${warn[@]}"}"; do echo "⚠      $w"; done
  local e; for e in "${ends[@]+"${ends[@]}"}"; do echo "끝     $e"; done
  local ns; ns=$(echo $SEEDS | wc -w)
  if [ "$nfin" = "$ns" ]; then
    if [ "$nok" = "$ns" ]; then echo "판정   완주 ${nok}/${ns} (${TK} K · 생산 ${P} ps · 기록 갖춤) → 다음 = g6 · occupancy (G6 · G4 · 결과 전 규칙) — 끝에 찍히는 D 줄은 옛 정의라 안 쓴다"
    else echo "판정   ✗ 끝 ${nfin}/${ns} 중 기록 갖춤 ${nok} — '끝' 줄의 ✗ 를 먼저 본다 (판독하지 않는다)"; fi
  fi
}

selftest() {
  local T ok=0 bad=0 o; T=$(mktemp -d)
  chk() { if echo "$o" | grep -q -- "$2"; then ok=$((ok + 1)); else bad=$((bad + 1)); echo "  ✗ $1 — '$2' 없음"; echo "$o" | sed 's/^/      /'; fi; }
  nchk() { if echo "$o" | grep -q -- "$2"; then bad=$((bad + 1)); echo "  ✗ [음성] $1 — '$2' 가 나왔다"; else ok=$((ok + 1)); fi; }
  mkrun() {  # $1 시드 · $2 프레임 · $3 끝 (1/0) · $4 마지막 T · $5 마지막 t
    local d="$T/R/comp1/s$1/d0.00_cfg0/T600"; mkdir -p "$d"; echo '{}' > "$T/R/comp1/s$1/run_meta.json"
    { echo "Time[ps]      Etot[eV]     Epot[eV]     Ekin[eV]    T[K]"; for i in $(seq 1 50); do echo "1.0 -1.0 -2.0 1.0 600.0"; done
      echo "$5 -1.0 -2.0 1.0 $4"; } > "$d/md.log"
    : > "$d/traj.xyz"; for i in $(seq 1 "$2"); do printf '2\nLattice="1 0 0 0 1 0 0 0 1" step=%d\nLi 0 0 0\nS 1 1 1\n' "$i" >> "$d/traj.xyz"; done
    if [ "$3" = 1 ]; then echo '{"T_K": 600, "save_fs": 100, "n_frames": 2000, "prod_ps": 200, "dt_fs": 2.0}' > "$d/aimd_results.json"
                          echo '{"D_Li_cm2_s": 1e-6}' > "$d/msd.json"; cp "$T/R/comp1/s$1/run_meta.json" "$d/run_meta.json"; fi
  }
  printf '99992, 1500\n99993, 1400\n12345, 800\n--\n4096, 24576\n' > "$T/smi"
  # ① 진행 둘 (s2 생산 · s3 평형) + 대기 하나 (s4)
  mkrun 2 812 0 598.0 86.2; mkrun 3 0 0 605.0 3.1; rm -f "$T/R/comp1/s3/d0.00_cfg0/T600/traj.xyz"
  o=$(FAKE_ALIVE="2 3" FAKE_TMUX="2 3" FAKE_SMI="$T/smi" HOME="$T" show "$T/R")
  chk "머리" "══ comp1 사면체 자리 MD"; chk "tmux" "tetra_c1_s2 ✓"; chk "tmux 없음" "tetra_c1_s4 —"
  chk "단계" "s2 \[진행\] · s3 \[진행\] · s4 \[대기\]"; chk "생산 프레임" "생산 812/2000 프레임 (40.6 %)"; chk "평형" "평형 3.1/5 ps"
  chk "속도 대기" "속도 재는 중"; chk "GPU 우리" "GPU    우리 2 개 · 지금 2.8 GB"; chk "다른 프로세스" "다른 프로세스 1"; chk "경로 ~" "폴더   ~/R/comp1"
  nchk "끝 안 됨" "판정"; nchk "D 값 안 찍음" "1e-6"
  # ①b [음성] 평형 중 낮은 T 는 경고하지 않는다 (평형 1.8 ps 평균 557 K · 12-06 실측 꼴)
  mkrun 4 0 0 500.0 1.8; for i in $(seq 1 60); do echo "1.8 -1 -2 1 540.0"; done >> "$T/R/comp1/s4/d0.00_cfg0/T600/md.log"
  o=$(FAKE_ALIVE="2 3 4" FAKE_TMUX="2 3 4" FAKE_SMI="$T/smi" HOME="$T" show "$T/R"); nchk "[음성] 평형 중 T 경고 없음" "s4 최근 평균 T"
  rm -rf "$T/R/comp1/s4"
  # ② 속도: 상태 파일을 6 분 전으로 돌려 놓으면 ps/h 가 나온다
  echo "$(( $(date +%s) - 360 )) 80.2" > "$T/R/.watch/rate_s2_T600"
  o=$(FAKE_ALIVE="2 3" FAKE_TMUX="2 3" FAKE_SMI="$T/smi" HOME="$T" show "$T/R"); chk "속도" "속도 60.00 ps/h · 남은 ≈ 2.0 h"
  # ③ [음성] 멈춤 (프로세스 없음 · msd 없음) · T 벗어남 · nan · 로그 Traceback
  mkdir -p "$T/R/logs"; printf 'x\nTraceback (most recent call last):\nRuntimeError: CUDA error\n' > "$T/R/logs/run_s3.log"
  mkrun 3 10 0 nan 6.0
  o=$(FAKE_ALIVE="2" FAKE_TMUX="2" FAKE_SMI="$T/smi" HOME="$T" show "$T/R")
  chk "[음성] 멈춤" "s3 \[멈춤\]"; chk "[음성] 멈춤 경고" "s3 멈춤 — 프로세스가 없는데"; chk "[음성] nan" "md.log 마지막 T = nan"
  chk "[음성] 로그 오류" "⚠      run_s3.log:.*RuntimeError"
  mkrun 2 812 0 640.0 86.2; for i in $(seq 1 2000); do echo "86.2 -1 -2 1 650.0"; done >> "$T/R/comp1/s2/d0.00_cfg0/T600/md.log"
  o=$(FAKE_ALIVE="2" FAKE_TMUX="2" FAKE_SMI="$T/smi" HOME="$T" show "$T/R"); chk "[음성] T 벗어남" "s2 최근 평균 T 650 K — 목표 600 ± 30 K 밖"
  # ④ 다 끝 · 기록 갖춤 → 완주 3/3
  rm -rf "$T/R"; mkrun 2 2000 1 600 205.0; mkrun 3 2000 1 600 205.0; mkrun 4 2000 1 600 205.0
  o=$(FAKE_ALIVE="" FAKE_TMUX="" FAKE_SMI="$T/smi" HOME="$T" show "$T/R")
  chk "끝 셋" "s2 \[끝\] · s3 \[끝\] · s4 \[끝\]"; chk "끝 ✓" "s4 ✓ 프레임 2000"; chk "완주" "판정   완주 3/3"; chk "GPU 끝" "GPU    우리 0 개 · 지금 0"
  nchk "D 값 안 찍음 (끝)" "1e-6"
  # ⑤ [음성] 끝났지만 프레임 1999 · run_meta 사본 없음 · prod 100 → 완주 아님
  rm -rf "$T/R"; mkrun 2 1999 1 600 205.0; mkrun 3 2000 1 600 205.0; rm "$T/R/comp1/s3/d0.00_cfg0/T600/run_meta.json"
  mkrun 4 2000 1 600 205.0; sed -i 's/"prod_ps": 200/"prod_ps": 100/' "$T/R/comp1/s4/d0.00_cfg0/T600/aimd_results.json"
  o=$(FAKE_ALIVE="" FAKE_TMUX="" FAKE_SMI="$T/smi" HOME="$T" show "$T/R")
  chk "[음성] 프레임" "s2 ✗ traj 프레임 1999 ≠ 2000"; chk "[음성] run_meta 사본" "s3 ✗ T 폴더 run_meta.json 사본 없음"
  chk "[음성] prod" "s4 ✗ prod_ps 100 ≠ 200"; chk "[음성] 판정" "판정   ✗ 끝 3/3 중 기록 갖춤 0"; nchk "[음성] 완주 아님" "완주 3/3"
  # ⑦ 프로세스 조회가 막힌 기계 (kgy 12-06 실측 표) — 표에서 읽는다 · 숫자 아닌 칸은 건너뛴다
  mkrun 2 812 0 600.0 86.2
  cat > "$T/table" <<'TBL'
|   0  NVIDIA GeForce RTX 3090        Off |   00000000:01:00.0 Off |                  N/A |
| 50%   39C    P0            115W /  350W |    3861MiB /  24576MiB |     29%      Default |
| Processes:                                                                              |
|=========================================================================================|
|    0   N/A  N/A      1547      G   /usr/lib/xorg/Xorg                            130MiB |
|    0   N/A  N/A      2943      C   /home/kgy/miniconda3/bin/python                    306MiB |
|    0   N/A  N/A      99992      C   /home/kgy/apps/miniforge3/envs/uma/bin/python     1843MiB |
|    0   N/A  N/A   3110071      G   ...sp/apc-twin-grape/grape_twin.x86_64       2755MiB |
|    0   N/A  N/A      4444      C   /some/other/app                                   N/A |
TBL
  o=$(FAKE_ALIVE="2" FAKE_TMUX="2" FAKE_SMI="$T/smi" FAKE_RESTRICTED="$T/table" HOME="$T" show "$T/R")
  chk "막힌 조회 → 표" "GPU    우리 1 개 · 지금 1.8 GB"; chk "막힌 조회 → 다른 프로세스 (N/A 줄 빼고)" "다른 프로세스 3"
  # ⑥ 아직 폴더 없음
  rm -rf "$T/R"; mkdir -p "$T/R"; o=$(FAKE_ALIVE="" FAKE_TMUX="" FAKE_SMI="$T/smi" HOME="$T" show "$T/R"); chk "폴더 없음" "아직 없음 — 러너가 시작하면"
  rm -rf "$T"; echo "selftest ${ok}/$((ok + bad))"; [ "$bad" = 0 ]
}

case "${1:-}" in
  --selftest) selftest;;
  *) show "${1:-}";;
esac
