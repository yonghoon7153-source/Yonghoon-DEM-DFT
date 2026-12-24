#!/usr/bin/env bash
# watch_zn_ibb_check.sh — ibb 의 Zn ORCA 점검 잡 (zn_ibb_check.sh 가 낸 것) 감시 화면. 로그인 노드에서 본다 · 읽기만 한다.
#   watch -n 30 'bash <이 파일> <JOBID>'        bash watch_zn_ibb_check.sh --selftest   (가짜 로그 · 음성 포함)
# 보는 것: Slurm 상태 · 폴더 · 단계 [대기|진행|끝|멈춤] · 지금 계산 (이완 바퀴 · 에너지 · 출력이 멈췄나) · 끝난 계산의 시간 · ⚠ · 판정 (잡이 쓴 줄을 옮긴다).
# ⛔ 못 하는 것: 판정하지 않는다 (기준과 판정은 tools/zn/zn_slurm.py) · 남은 시간을 어림하지 않는다 · 계산 노드의 CPU · 메모리는 여기서 안 보인다.
set +H
JOBS="h2o_r2_gas h2o_r2_smd h2o_b3g_smd h2o_r2_cpcm i2_r2_smd18 zn_w6_r2_smd"

screen() {   # $1 = JOBID
  local J=$1 L=$HOME/work/ibb_jobs/zncheck_$1.log q st why el lim c W= now= t0 out n e x s=() a b v i
  has() { [ -r "$L" ] && grep -aqF -- "$1" "$L"; }
  echo "══ Zn ORCA 점검 (CPU) · 잡 $J · $(date '+%m-%d %H:%M:%S') ══"
  if q=$(squeue -h -j "$J" -o '%T|%r|%M|%l|%C' 2> /dev/null | head -1) && [ -n "$q" ]; then
    IFS='|' read -r st why el lim c <<< "$q"
    case "$st" in PENDING) st="기다리는 중 ($why) — 자리가 나면 저절로 시작한다";; RUNNING) st="도는 중 · $el 째 (한도 $lim) · 칸 $c";; esac; echo "Slurm    $st"
  else q=; echo "Slurm    큐에 없다 (끝났거나 꺼졌다)"; fi
  [ -r "$L" ] && W=$(sed -n 's/^   폴더: ~//p' "$L" | head -1); [ -n "$W" ] && echo "폴더     ~$W"
  n=$(grep -acE '\]   끝 h2o_' "$L" 2> /dev/null); n=${n:-0}
  a=대기; has "▶ h2o_" && a=진행; [ "$n" = 4 ] && a=끝; has "⛔ h2o_" && a=멈춤; s+=("[$a] 물 $n/4")
  a=대기; has "▶ i2_r2" && a=진행; { has "끝 i2_r2" || has "⛔ i2_r2_smd18: 열화학 절을 못 읽었다"; } && a=끝; s+=("[$a] I2")      # hit2 에서도 이 꼴로 끝났다
  a=대기; has "▶ zn_w6" && a=진행; has "끝 zn_w6" && a=끝; has "⛔ zn_w6" && a=멈춤; s+=("[$a] Zn(H2O)6")
  a=대기; has "── hit2 의 에너지와 맞대기" && a=끝; s+=("[$a] hit2 와 맞대기")
  echo "단계     ${s[0]} → ${s[1]} → ${s[2]} → ${s[3]}"
  if [ -n "$q" ] && ! has "── hit2 의"; then
    x=$(grep -aE '\]   ▶ ' "$L" 2> /dev/null | tail -1); now=$(printf '%s' "$x" | sed -E 's/.*▶ ([a-z0-9_]+).*/\1/')
    if [ -n "$now" ]; then
      t0=$(date -d "$(date +%Y)-$(printf '%s' "$x" | sed -E 's/^\[([^]]+)\].*/\1/')" +%s 2> /dev/null); out=$HOME$W/$now/$now.out; i=$(grep -ac 'GEOMETRY OPTIMIZATION CYCLE' "$out" 2> /dev/null); e=$(grep -a 'FINAL SINGLE POINT ENERGY' "$out" 2> /dev/null | tail -1 | awk '{ print $NF }')
      b="이완 ${i:-0} 바퀴째"; grep -aq 'THE OPTIMIZATION HAS CONVERGED' "$out" 2> /dev/null && b="이완 끝 (${i} 바퀴) · 진동수"
      echo "지금     $now · $b · E ${e:-—} Eh${t0:+ · $(( ($(date +%s) - t0) / 60 )) 분째}"
      [ -e "$out" ] && v=$(( ($(date +%s) - $(stat -c %Y "$out")) / 60 )) && [ "$v" -ge 20 ] && echo "⚠        출력이 $v 분째 그대로다"
    fi
  fi
  x=; for i in $JOBS; do v=$(grep -aE "\]   끝 $i " "$L" 2> /dev/null | tail -1 | sed -E 's/.*  ([0-9.]+ 분).*/\1/'); [ -n "$v" ] && x="$x · $i $v"; done; [ -n "$x" ] && echo "끝난 것  ${x# · }"
  grep -aiE 'oom|out of memory|slurmstepd: error|DUE TO TIME LIMIT' "$L" 2> /dev/null | tail -2 | cut -c1-160 | sed 's/^/⚠        /'
  if has "✅ 점검 통과"; then sed -n -e 's/^✅ 점검 통과/판정     ✅ 점검 통과/p' -e 's/^   속도: /속도     /p' "$L"
  elif x=$(grep -aE '^⛔ ' "$L" 2> /dev/null | tail -1) && [ -n "$x" ]; then echo "판정     $x"
  elif [ -z "$q" ] && ! has "== 끝 (종료 코드"; then echo "⚠        끝 표시 없이 꺼졌다 — 로그 끝: $(tail -n 1 "$L" 2> /dev/null | cut -c1-120)"; echo "판정     못 했다 — 이 화면을 보내 주세요"
  else echo "판정     아직 (기준: 물 · I2 는 1e-6 Eh · Zn(H2O)6 은 1e-5 Eh 안)"; fi
}

selftest() {
  local T ok=0 bad=0 o Y; T=$(mktemp -d); mkdir -p "$T/bin" "$T/work/ibb_jobs" "$T/work/runs/c/zn_w6_r2_smd"; Y=$(date '+%m-%d %H:%M:%S')
  printf '#!/bin/sh\ncat %s/q 2> /dev/null\n' "$T" > "$T/bin/squeue"; chmod +x "$T/bin/squeue"
  chk() { if [ "$1" = 0 ]; then ok=$((ok+1)); echo "  ⭕ $2"; else bad=$((bad+1)); echo "  ⛔ $2"; fi; }
  see() { case "$o" in *"$1"*) return 0;; *) return 1;; esac; }
  go() { o=$(HOME=$T PATH=$T/bin:$PATH bash "$0" 7 2>&1); }
  put() { printf '%s\n' "$@" > "$T/work/ibb_jobs/zncheck_7.log"; }
  local H="   폴더: ~/work/runs/c" w4="[$Y]   끝 h2o_r2_gas  0.3 분 · 이완 4 바퀴
[$Y]   끝 h2o_r2_smd  0.4 분 · 이완 4 바퀴
[$Y]   끝 h2o_b3g_smd  0.5 분 · 이완 4 바퀴
[$Y]   끝 h2o_r2_cpcm  0.6 분 · 이완 4 바퀴" i2="[$Y]   ⛔ i2_r2_smd18: 열화학 절을 못 읽었다" z="[$Y]   ▶ zn_w6_r2_smd  (10 랭크)" m="── hit2 의 에너지와 맞대기 (…)"
  echo 'PENDING|Priority|0:00|2:00:00|20' > "$T/q"; go; see "기다리는 중 (Priority)" && see "[대기] 물 0/4 → [대기] I2 → [대기] Zn(H2O)6 → [대기] hit2" && see "판정     아직" && ! see "⚠"; chk $? "자리를 기다리는 화면"
  echo 'RUNNING|None|3:10|2:00:00|20' > "$T/q"; put "$H" "[$Y]   ▶ h2o_r2_gas  (4 랭크)"; go; see "도는 중 · 3:10 째 (한도 2:00:00) · 칸 20" && see "[진행] 물 0/4" && see "지금     h2o_r2_gas · 이완 0 바퀴째 · E — Eh"; chk $? "막 시작한 화면 (출력이 아직 없어도 된다)"
  put "$H" "$w4" "$i2" "$z"; printf 'GEOMETRY OPTIMIZATION CYCLE   1\nFINAL SINGLE POINT ENERGY   -1.5\nGEOMETRY OPTIMIZATION CYCLE   2\nFINAL SINGLE POINT ENERGY   -2.5\n' > "$T/work/runs/c/zn_w6_r2_smd/zn_w6_r2_smd.out"; go
  see "[끝] 물 4/4 → [끝] I2 → [진행] Zn(H2O)6 → [대기]" && see "zn_w6_r2_smd · 이완 2 바퀴째 · E -2.5 Eh · 0 분째" && see "h2o_r2_gas 0.3 분 · h2o_r2_smd 0.4 분" && ! see "⚠" && see "판정     아직"; chk $? "Zn 을 도는 화면 (I2 는 읽기에서 멈춰도 끝으로 본다)"
  touch -d '-40 min' "$T/work/runs/c/zn_w6_r2_smd/zn_w6_r2_smd.out"; go; see "출력이 40 분째 그대로다"; chk $? "⛔음성: 출력이 안 자라면 알린다"
  : > "$T/q"; go; see "큐에 없다" && see "끝 표시 없이 꺼졌다" && see "판정     못 했다" && ! see "지금     "; chk $? "⛔음성: 끝 표시 없이 사라진 잡을 아직 도는 것처럼 보이지 않는다"
  put "$H" "$w4" "$i2" "$z" "[$Y]   끝 zn_w6_r2_smd  9.0 분 · 이완 42 바퀴" "$m" "✅ 점검 통과 — 가장 큰 차이 1.0e-07 Eh" "   속도: Zn(H2O)6 이 여기 10 랭크로 9.0 분" "== 끝 (종료 코드 0"; go
  see "[끝] Zn(H2O)6 → [끝] hit2" && see "판정     ✅ 점검 통과 — 가장 큰 차이" && see "속도     Zn(H2O)6" && ! see "⚠"; chk $? "통과한 화면"
  put "$H" "$w4" "$i2" "$z" "[$Y]   끝 zn_w6_r2_smd  9.0 분" "$m" "⛔ hit2 와 다르다 — 이 기계의 ORCA 를 아직 쓰지 않는다" "== 끝 (종료 코드 3"; go; see "판정     ⛔ hit2 와 다르다" && ! see "✅"; chk $? "⛔음성: 다르면 통과로 안 보인다"
  put "$H" "[$Y]   끝 h2o_r2_gas  0.3 분" "[$Y]   ⛔ h2o_r2_smd: SCF 가 안 풀렸다" "⛔ h2o_r2_smd 가 안 됐다 — 이 기계의 ORCA 를 아직 쓰지 않는다" "== 끝 (종료 코드 4"; go; see "[멈춤] 물 1/4" && see "판정     ⛔ h2o_r2_smd 가 안 됐다"; chk $? "⛔음성: 물이 안 되면 멈춤으로 보인다"
  put "$H" "$z" "slurmstepd: error: Detected 1 oom_kill event"; go; see "⚠        slurmstepd: error"; chk $? "⛔음성: 메모리로 꺼진 줄을 보여 준다"
  o=$(HOME=$T bash "$0" x7 2>&1); [ $? = 2 ] && see "JOBID"; chk $? "⛔음성: 잡 번호가 아니면 거부"
  rm -r "${T:?}"; echo "  watch_zn_ibb_check: ⭕ $ok · ⛔ $bad"; [ $bad = 0 ]
}

case "${1:-}" in
  --selftest) selftest; exit $?;;
  ''|*[!0-9]*) echo "쓰는 법: bash watch_zn_ibb_check.sh <JOBID>"; exit 2;;
esac
screen "$1"
