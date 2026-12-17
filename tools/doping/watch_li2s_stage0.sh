#!/usr/bin/env bash
# watch_li2s_stage0.sh — Li₂S 양극 도핑 0 단계 kgy 런 감시 ('서버매니저' ⑤ 화면 꼴 · 러너 run_li2s_stage0_kgy.sh 의 실행 폴더를 읽기만 한다).
#   watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s0_kgy_run1'
#   watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s03_kgy_run1'   (S0-3 — 폴더를 보고 알아서 S0-3 화면)
#   bash tools/doping/watch_li2s_stage0.sh --selftest        (가짜 실행 폴더 · 음성 포함)
#   환경: TMUX_SESSION (기본 S0-1 li2s_s0 · S0-3 li2s_s03) · COLS (줄 자르기 · 기본 150)
# 보는 것: tmux · 러너 PID (kill -0 — pgrep 로 세지 않는다) · 단계 표 [대기|진행|끝|멈춤] (UMA 묶음 다섯 · 고르기 · 풀어낸 · QE 1–11 · 회수) ·
#          UMA 기록 수 / 계획 · 실패 · 자리바뀜 · 최근 배치 중간값 · 남은 시간 어림 · QE 지금 역할 (반복 · 정확도 · 에너지 · k · 메모리 어림 · 경과) ·
#          GPU 지금 / 최대 (gpumem.csv) · ⚠ 경고 (⛔ 줄 · Traceback · QE 오류 · 미수렴 · 메모리 · 러너가 끝 표시 없이 사라짐) · 끝 · 판정 (verdict.txt).
#          U 단계에서 기록이 아직 0 인 묶음은 [대기] (조각이 그 묶음에 아직 안 왔다 · 12-17 고침 — 전에는 [진행] 으로 찍혔다).
#          S0-3 (run.mode = S03 · neb_meta.json): 단계 표 CHECK · NEB · 회수 + 묶음마다 경로 수 [대기|진행|끝|멈춤] (실패 경로는 '실패 n' 을 붙인다 —
#          failed 는 적고 넘어가서 그 묶음도 [끝] 이 되고, 멈춤은 회수 C 에서 · N 에서 멈춘 런만 덜 끝난 묶음이 [멈춤]) · 경로 기록 / 계획 · 실패 ·
#          표지 (안장점 하나 아님 · site_reconstructed) · 최근 경로 중간값 · 남은 시간 어림 · 조각마다 지금 경로 (단계 · NEB 걸음 · fmax · CI 켬/끔) ·
#          GPU 문 (프로세스별 조회가 막혀 합계 + 사용률로 판단했으면 러너가 쓴 gpu_gate.txt 의 마지막 줄) · nvidia-smi 는 10 초 안에 안 끝나면 끊는다.
# ⛔ 이 도구가 못 하는 것: 판정하지 않는다 (판정 줄은 구동기가 쓴 verdict.txt 를 옮길 뿐) · 아무것도 고치거나 끄지 않는다 ·
#    남은 시간은 최근 배치 (경로) 중간값 × 남은 수 ÷ 조각 수 어림이다 (QE 는 어림 없음) · 경고 문자열 목록 밖의 고장은 못 잡는다 ·
#    S0-3 의 걸음 · fmax · CI 표시는 조각 상태 파일 (FIRE 로그 줄을 읽은 것) 이라 판정 값이 아니다.
set +H

cutu() { cut -c1-"$1" | LC_ALL=C sed -E 's/([\xC0-\xDF]|[\xE0-\xEF][\x80-\xBF]?|[\xF0-\xF7][\x80-\xBF]{0,2})$//'; }
short() { local h="${HOME%/}"; if [ -n "$h" ]; then sed "s#${h}/#~/#g; s#${h}\$#~#g"; else cat; fi; }

cell() {   # $1 끝 조건 (0/1) · $2 진행 조건 · $3 멈춤 조건
  if [ "$1" = 1 ]; then echo "[끝]"; elif [ "$3" = 1 ]; then echo "[멈춤]"; elif [ "$2" = 1 ]; then echo "[진행]"; else echo "[대기]"; fi; }

show_s03() {   # $1 = S0-3 실행 폴더 (run.mode = S03 · neb_meta.json)
  local R="$1" S="${TMUX_SESSION:-li2s_s03}" now phase since msg stop_phase
  now=$(date '+%F %T')
  echo "══ Li₂S 0 단계 S0-3 · UMA NEB · kgy · $now ══"
  phase=$(sed -n 's/^PHASE=//p' "$R/state.txt" 2>/dev/null); since=$(sed -n 's/^SINCE=//p' "$R/state.txt" 2>/dev/null)
  msg=$(sed -n 's/^MSG=//p' "$R/state.txt" 2>/dev/null)
  stop_phase=""; [ -e "$R/STOPPED.txt" ] && stop_phase=$(sed -n 's/^PHASE=//p' "$R/STOPPED.txt" | head -1)
  local tm="없음" rp rl="PID 파일 없음"
  command -v tmux >/dev/null 2>&1 && tmux has-session -t "$S" 2>/dev/null && tm="$S 살아 있음"
  rp=$(cat "$R/runner.pid" 2>/dev/null)
  if [ -n "$rp" ]; then if kill -0 "$rp" 2>/dev/null; then rl="러너 PID $rp 살아 있음"; else rl="러너 PID $rp 없음"; fi; fi
  echo "tmux    $tm · $rl"
  echo "폴더    $R" | short
  echo "단계    지금 ${phase:-—} (${since:-—}) · ${msg:-—}"

  # 경로 기록 (줄마다 한 경로 — 판정은 구동기가 한다)
  local -A N C F G
  local fam total tot=0 failed=0 flg=0 saddle=0 site=0 files curfam=""
  for fam in CuI Zr8c Zr4b; do N[$fam]=$(sed -n "s/^N_${fam}=//p" "$R/plan.txt" 2>/dev/null); C[$fam]=0; F[$fam]=0; G[$fam]=0; done
  total=$(sed -n 's/^PATHS=//p' "$R/plan.txt" 2>/dev/null)
  files=$(ls "$R"/neb/paths.s*of*.jsonl 2>/dev/null)
  if [ -n "$files" ]; then
    while IFS=' ' read -r fam c f g sd sr; do C[$fam]=$c; F[$fam]=$f; G[$fam]=$g; saddle=$((saddle + sd)); site=$((site + sr)); done < <(
      cat $files | awk '
        { if (match($0, /"family": "[A-Za-z0-9]+"/)) { fm = substr($0, RSTART + 11, RLENGTH - 12) } else next
          c[fm]++
          if ($0 ~ /"state": "failed"/) f[fm]++
          if ($0 ~ /"state": "flagged"/) g[fm]++
          if ($0 ~ /"flags": \[[^]]*안장점 하나 아님/) sd[fm]++
          if ($0 ~ /"flags": \[[^]]*site_reconstructed/) sr[fm]++ }
        END { for (k in c) print k, c[k], f[k] + 0, g[k] + 0, sd[k] + 0, sr[k] + 0 }')
  fi
  for fam in CuI Zr8c Zr4b; do tot=$((tot + ${C[$fam]:-0})); failed=$((failed + ${F[$fam]:-0})); flg=$((flg + ${G[$fam]:-0})); done
  local cf; for cf in "$R"/neb/cur.s*of*.txt; do [ -e "$cf" ] && curfam="$curfam $(sed -n 's/^PATH=[0-9]* \([A-Za-z0-9]*\):.*/\1/p' "$cf")"; done
  local ck=0 cp=0 cs=0 ne=0 np=0 ns=0 ce=0 cc=0 cx=0
  [ -e "$R/neb_meta.json" ] && ck=1; [ "$phase" = CHECK ] && cp=1; [ "$stop_phase" = CHECK ] && cs=1
  [ -n "$total" ] && [ "$tot" -ge "$total" ] && ne=1; [ "$phase" = N ] && np=1; [ "$stop_phase" = N ] && ns=1   # failed 도 기록 — 다 적었으면 NEB 끝
  [ -d "$R/neb_collect" ] && [ "$stop_phase" != C ] && ce=1; [ "$phase" = C ] && cc=1; [ "$stop_phase" = C ] && cx=1
  echo "단계표  CHECK $(cell $ck $cp $cs) · NEB $(cell $ne $np $ns) · 회수 $(cell $ce $cc $cx)"
  local line="" e p s
  for fam in CuI Zr8c Zr4b; do
    e=0; p=0; s=0
    [ -n "${N[$fam]}" ] && [ "${C[$fam]:-0}" -ge "${N[$fam]}" ] && e=1
    [ "$phase" = N ] && { [ "${C[$fam]:-0}" -gt 0 ] || case " $curfam " in *" $fam "*) true;; *) false;; esac; } && p=1
    [ "$stop_phase" = N ] && [ "${C[$fam]:-0}" -gt 0 ] && s=1   # N 에서 멈춘 런 — 기록이 있는데 덜 끝난 묶음 (끝난 묶음은 [끝])
    line="$line $fam ${C[$fam]:-0}/${N[$fam]:-?} $(cell $e $p $s)$([ "${F[$fam]:-0}" -gt 0 ] && printf ' 실패 %s' "${F[$fam]}") ·"
  done
  echo "        경로${line% ·}"
  if [ -n "$files" ]; then
    local med rem eta nsh
    med=$(cat $files | tail -n 100 | awk '{ if (match($0, /"wall_s": [0-9.]+/)) print substr($0, RSTART + 10, RLENGTH - 10) }' | sort -n \
          | awk '{a[NR]=$1} END {if (NR) printf "%.1f", a[int((NR+1)/2)]}')
    nsh=$(ls "$R"/neb_s*.pid 2>/dev/null | wc -l); [ "$nsh" -ge 1 ] || nsh=1
    rem=$(( ${total:-0} - tot )); [ "$rem" -lt 0 ] && rem=0
    eta="—"; [ -n "$med" ] && [ "$rem" -gt 0 ] && eta=$(awk -v m="$med" -v r="$rem" -v n="$nsh" 'BEGIN {printf "%.1f h", m * r / n / 3600}')
    [ "$rem" -eq 0 ] && eta="0"
    echo "NEB     경로 $tot/${total:-?} · 실패 $failed · 표지 $flg (안장점 하나 아님 $saddle · site $site) · 최근 중간값 ${med:-—} s/경로 · 남은 ≈ $eta (조각 $nsh)"
  else
    echo "NEB     경로 0/${total:-?} (아직)"
  fi
  local sh pth stg stp fm tt info
  for cf in "$R"/neb/cur.s*of*.txt; do
    [ -e "$cf" ] || continue
    sh=$(basename "$cf" .txt | sed 's/^cur\.s\([0-9]*\)of\([0-9]*\)$/\1\/\2/')
    pth=$(sed -n 's/^PATH=//p' "$cf"); stg=$(sed -n 's/^STAGE=//p' "$cf"); stp=$(sed -n 's/^STEP=//p' "$cf")
    fm=$(sed -n 's/^FMAX=//p' "$cf"); tt=$(sed -n 's/^TIME=//p' "$cf")
    info="${stg:-—}"; [ -n "$stp" ] && info="$info · 걸음 $stp"; [ -n "$fm" ] && info="$info · fmax $fm"
    echo "지금    조각 $sh — ${pth:-—} · $info (${tt:-—})"
  done

  local gnow gmax
  gnow=$(timeout -k 2 10 nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1 | sed 's/, */ \/ /')
  gmax=$(awk -F', *' '$2 ~ /^[0-9]+$/ && $2 + 0 > m {m = $2 + 0} END {if (m) print m}' "$R/gpumem.csv" 2>/dev/null)
  echo "GPU     지금 ${gnow:-—} MiB · 최대 ${gmax:-—} MiB (이 런 동안)"
  if [ -s "$R/gpu_gate.txt" ]; then   # 러너가 프로세스별 조회가 막힌 계정에서 합계 + 사용률로 판단했을 때만 있다 (사용자 12-17)
    local gl; gl=$(tail -n 1 "$R/gpu_gate.txt")
    echo "        GPU 문   $(printf '%s' "$gl" | cut -f2) 단계 $(printf '%s' "$gl" | cut -f1) — 러너가 막힌 갈래로 판단 (gpu_gate.txt 마지막 줄)"
    echo "        $(printf '%s' "$gl" | cut -f3)"   # 판단 한 줄 그대로 (줄 자르기에 안 잘리게 따로)
  fi

  local w=""
  [ "$failed" -gt 0 ] && w="$w 실패 경로 $failed (적고 넘어감 · 회수 C 에서 멈춘다 — 사용자 결정) ·"
  w="$w$(cat "$R"/logs/neb_s*.log "$R/logs/check.log" "$R/logs/neb_plan.log" "$R/logs/driver.log" "$R/logs/neb_collect.log" 2>/dev/null \
         | grep -a -m2 -E '⛔|Traceback' | tr '\n' ' ' | cut -c1-200)"
  case "$msg" in *"GPU 대기"*) w="$w $msg ·";; esac
  if [ -n "$rp" ] && ! kill -0 "$rp" 2>/dev/null && [ ! -e "$R/END.txt" ] && [ ! -e "$R/STOPPED.txt" ]; then
    w="$w 러너가 끝 · 멈춤 표시 없이 사라졌다 (S0-3 노트 '다시 붙는 법') ·"
  fi
  [ -n "$w" ] && echo "⚠ 경고  ${w% ·}"
  if [ -e "$R/END.txt" ]; then echo "끝      $(cat "$R/END.txt") — 회수 블록을 붙인다"
  elif [ -e "$R/STOPPED.txt" ]; then echo "끝      멈춤 ($stop_phase) — $(tail -n +2 "$R/STOPPED.txt" | tr '\n' ' ' | cut -c1-200)"
  fi
  if [ -e "$R/verdict.txt" ]; then   # 구동기가 쓴 판정 줄을 나눠서 (S0-3 · G0 ⑥ · G0 · 멈춘 자리 — 줄 자르기에 안 잘리게) · 글자는 그대로
    sed -e 's/^판정 /판정    /' -e 's/) · G0 ⑥ /)\n        G0 ⑥ /' -e 's/ — G0 숫자/\n        G0 숫자/' \
        -e 's/ · 멈춘 자리: /\n        멈춘 자리: /' "$R/verdict.txt"
  fi
}

show() {   # $1 = 실행 폴더
  local R="$1" S="${TMUX_SESSION:-li2s_s0}" now phase since msg sp stop_phase
  if [ -d "$R" ] && { [ -e "$R/neb_meta.json" ] || [ "$(cat "$R/run.mode" 2>/dev/null)" = S03 ]; }; then show_s03 "$R"; return 0; fi
  now=$(date '+%F %T')
  echo "══ Li₂S 0 단계 · kgy · $now ══"
  if [ ! -d "$R" ]; then echo "폴더    $R — 없다 (블록이 아직 안 돌았다)" | short; return 0; fi
  phase=$(sed -n 's/^PHASE=//p' "$R/state.txt" 2>/dev/null); since=$(sed -n 's/^SINCE=//p' "$R/state.txt" 2>/dev/null)
  msg=$(sed -n 's/^MSG=//p' "$R/state.txt" 2>/dev/null)
  stop_phase=""; [ -e "$R/STOPPED.txt" ] && stop_phase=$(sed -n 's/^PHASE=//p' "$R/STOPPED.txt" | head -1)

  # tmux · 러너
  local tm="없음" rp rl="PID 파일 없음"
  command -v tmux >/dev/null 2>&1 && tmux has-session -t "$S" 2>/dev/null && tm="$S 살아 있음"
  rp=$(cat "$R/runner.pid" 2>/dev/null)
  if [ -n "$rp" ]; then if kill -0 "$rp" 2>/dev/null; then rl="러너 PID $rp 살아 있음"; else rl="러너 PID $rp 없음"; fi; fi
  echo "tmux    $tm · $rl"
  echo "폴더    $R" | short
  echo "단계    지금 ${phase:-—} (${since:-—}) · ${msg:-—}"

  # UMA 기록
  local -A N C F X
  local fam tot=0 done_all=0 failed=0 recon=0 total=0
  for fam in undoped Se CuI Zr8c Zr4b; do N[$fam]=$(sed -n "s/^N_${fam}=//p" "$R/plan.txt" 2>/dev/null); C[$fam]=0; F[$fam]=0; X[$fam]=0; done
  total=$(sed -n 's/^TOTAL=//p' "$R/plan.txt" 2>/dev/null)
  local files; files=$(ls "$R"/uma/enum.s*of*.jsonl 2>/dev/null)
  if [ -n "$files" ]; then
    while IFS=' ' read -r fam c f x; do C[$fam]=$c; F[$fam]=$f; X[$fam]=$x; done < <(
      cat $files | awk '
        { if (match($0, /"family": "[A-Za-z0-9]+"/)) { fm = substr($0, RSTART + 11, RLENGTH - 12) } else next
          c[fm]++
          if ($0 ~ /"state": "failed"/) f[fm]++
          if ($0 ~ /"reconstructed": true/) x[fm]++ }
        END { for (k in c) print k, c[k], f[k] + 0, x[k] + 0 }')
  fi
  for fam in undoped Se CuI Zr8c Zr4b; do done_all=$((done_all + ${C[$fam]:-0})); failed=$((failed + ${F[$fam]:-0})); recon=$((recon + ${X[$fam]:-0})); done

  local line="" e p s
  for fam in undoped Se CuI Zr8c Zr4b; do
    e=0; p=0; s=0
    [ -n "${N[$fam]}" ] && [ "${C[$fam]:-0}" -ge "${N[$fam]}" ] && e=1
    [ "$phase" = U ] && [ "${C[$fam]:-0}" -gt 0 ] && p=1      # 기록이 아직 0 이면 [대기] (조각이 그 묶음에 아직 안 왔다)
    [ "$stop_phase" = U ] && s=1
    line="$line $fam $(cell $e $p $s) ·"
  done
  echo "단계표  UMA${line% ·}"
  local pk=0 pp=0 ps=0 nrel=0 rel_total
  rel_total=$(sed -n 's/^REL_TOTAL=//p' "$R/plan.txt" 2>/dev/null); rel_total=${rel_total:-8}
  [ -d "$R/picks" ] && pk=1; [ "$phase" = P ] && pp=1; [ "$stop_phase" = P ] && ps=1
  [ -e "$R/uma/released.jsonl" ] && nrel=$(grep -c . "$R/uma/released.jsonl")
  local re=0; [ "$nrel" -ge "$rel_total" ] && re=1
  local qline="" k=0 role cur="" qd qp qs
  cur=$(cat "$R/qe_role.txt" 2>/dev/null)
  local roles=""; [ -e "$R/picks/qe/roles.txt" ] && roles=$(cat "$R/picks/qe/roles.txt")
  [ -z "$roles" ] && roles="1 2 3 4 5 6 7 8 9 10 11"
  for role in $roles; do
    k=$((k + 1)); qd=0; qp=0; qs=0
    [ -e "$R/qe_ok.txt" ] && grep -qx "$role" "$R/qe_ok.txt" && qd=1
    [ "$phase" = D ] && [ "$role" = "$cur" ] && qp=1
    [ "$stop_phase" = D ] && [ "$role" = "$cur" ] && qs=1
    qline="$qline $k$(cell $qd $qp $qs | tr -d '[]' | sed 's/^/:/')"
  done
  local ce=0 cp=0 cs=0; [ -d "$R/collect" ] && ce=1; [ "$phase" = C ] && cp=1; [ "$stop_phase" = C ] && cs=1
  echo "        고르기 $(cell $pk $pp $ps) · 풀어낸 $(cell $re $pp $ps) $nrel/$rel_total · 회수 $(cell $ce $cp $cs)"
  echo "        QE$qline"

  # UMA 진행
  if [ -n "$files" ]; then
    local med rem eta nsh
    med=$(cat $files | tail -n 400 | grep -aoE '"wall_s": [0-9.]+' | awk '{print $2}' | sort -n | awk '{a[NR]=$1} END {if (NR) printf "%.1f", a[int((NR+1)/2)]}')
    nsh=$(ls "$R"/uma_s*.pid 2>/dev/null | wc -l); [ "$nsh" -ge 1 ] || nsh=1
    rem=$(( ${total:-0} - done_all )); [ "$rem" -lt 0 ] && rem=0
    eta="—"; [ -n "$med" ] && [ "$rem" -gt 0 ] && eta=$(awk -v m="$med" -v r="$rem" -v n="$nsh" 'BEGIN {printf "%.1f h", m * r / n / 3600}')
    [ "$rem" -eq 0 ] && eta="0"
    echo "UMA     기록 $done_all/${total:-?} · 실패 $failed · 자리바뀜 $recon · 최근 중간값 ${med:-—} s/배치 · 남은 ≈ $eta (조각 $nsh)"
    echo "        무도핑 ${C[undoped]:-0}/${N[undoped]:-?} · Se ${C[Se]:-0}/${N[Se]:-?} · CuI ${C[CuI]:-0}/${N[CuI]:-?} · Zr8c ${C[Zr8c]:-0}/${N[Zr8c]:-?} · Zr4b ${C[Zr4b]:-0}/${N[Zr4b]:-?}"
  else
    echo "UMA     기록 0/${total:-?} (아직)"
  fi
  if [ -e "$R/picks/picks.json" ]; then
    echo "picks   $(awk '/"cstar": \{/{f=1; next} f && /\}/{exit} f' "$R/picks/picks.json" | tr -d ' "\n' | sed 's/,/ · /g' | sed 's/:/ C* /g')"
  fi

  # QE 지금
  if [ -n "$cur" ] && [ -e "$R/picks/qe/$cur/scf.out" ]; then
    local o="$R/picks/qe/$cur/scf.out" it acc en nk ram el t0
    it=$(grep -aoE 'iteration # *[0-9]+' "$o" | tail -1 | grep -oE '[0-9]+$')
    acc=$(grep -a 'estimated scf accuracy' "$o" | tail -1 | awk '{print $5}')
    en=$(grep -a '^!' "$o" | tail -1 | awk '{print $5}'); [ -z "$en" ] && en=$(grep -a 'total energy  *=' "$o" | tail -1 | awk '{print $4}')
    nk=$(grep -a -m1 'number of k points=' "$o" | awk '{print $5}')
    ram=$(grep -a -m1 'Estimated max dynamical RAM' "$o" | awk '{print $(NF-1), $NF}')
    if [ "$phase" = D ]; then   # 도는 중일 때만 경과 (끝 · 멈춤 뒤에는 '마지막' 역할)
      t0=$(stat -c %Y "$R/qe.pid" 2>/dev/null); el="—"
      [ -n "$t0" ] && el=$(awk -v s=$(( $(date +%s) - t0 )) 'BEGIN {printf "%d:%02d", s / 3600, (s % 3600) / 60}')
      echo "QE      $cur · 반복 ${it:-—} · 정확도 < ${acc:-—} Ry · E ${en:-—} Ry · k ${nk:-—} · 메모리 어림 ${ram:-—} · 경과 $el"
    else
      echo "QE      마지막 $cur · 반복 ${it:-—} · 정확도 < ${acc:-—} Ry · E ${en:-—} Ry · k ${nk:-—} · 메모리 어림 ${ram:-—}"
    fi
  fi
  if [ -e "$R/qe_wall.tsv" ]; then
    echo "        $(awk -F'\t' '{n++; s += $2; if (n == 1) f = $1 "=" $2; l = $1 "=" $2} END {if (n) printf "끝난 scf 실행 %d · 첫 %s s · 마지막 %s s · 합 %.2f h", n, f, l, s / 3600}' "$R/qe_wall.tsv")"
  fi

  # GPU
  local gnow gmax
  gnow=$(timeout -k 2 10 nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader,nounits 2>/dev/null | head -1 | sed 's/, */ \/ /')
  gmax=$(awk -F', *' '$2 ~ /^[0-9]+$/ && $2 + 0 > m {m = $2 + 0} END {if (m) print m}' "$R/gpumem.csv" 2>/dev/null)
  echo "GPU     지금 ${gnow:-—} MiB · 최대 ${gmax:-—} MiB (이 런 동안)"

  # 경고
  local w=""
  [ "$failed" -gt 0 ] && w="$w 실패 배치 $failed (고르기에서 멈춘다) ·"
  w="$w$(cat "$R"/logs/uma_s*.log "$R/logs/picks.log" "$R/logs/check.log" "$R/logs/collect.log" 2>/dev/null | grep -a -m2 -E '⛔|Traceback' | tr '\n' ' ' | cut -c1-200)"
  if [ -n "$cur" ] && [ -e "$R/picks/qe/$cur/scf.out" ]; then
    w="$w$(grep -a -m1 -oiE 'Error in routine [a-z_]+|convergence NOT achieved|cannot allocate|out of memory|CUDA error' "$R/picks/qe/$cur/scf.out")"
  fi
  case "$msg" in *"GPU 대기"*) w="$w $msg ·";; esac
  if [ -n "$rp" ] && ! kill -0 "$rp" 2>/dev/null && [ ! -e "$R/END.txt" ] && [ ! -e "$R/STOPPED.txt" ]; then
    w="$w 러너가 끝 · 멈춤 표시 없이 사라졌다 (노트 '다시 붙는 법') ·"
  fi
  [ -n "$w" ] && echo "⚠ 경고  ${w% ·}"

  # 끝 · 판정
  if [ -e "$R/END.txt" ]; then echo "끝      $(cat "$R/END.txt") — 회수 블록을 붙인다"
  elif [ -e "$R/STOPPED.txt" ]; then echo "끝      멈춤 ($stop_phase) — $(tail -n +2 "$R/STOPPED.txt" | tr '\n' ' ' | cut -c1-200)"
  fi
  if [ -e "$R/verdict.txt" ]; then   # 구동기가 쓴 판정 줄을 나눠서 (S0-1 · S0-2 · G0 · 멈춘 자리 — 줄 자르기에 안 잘리게) · 글자는 그대로
    sed -e 's/^판정 /판정    /' -e 's/ · 고르기 /\n        · 고르기 /' -e 's/ · S0-2 /\n        S0-2 /' -e 's/ — G0 /\n        G0 /' \
        -e 's/ · 멈춘 자리: /\n        멈춘 자리: /' "$R/verdict.txt"
  fi
}

if [ "${1:-}" = "--selftest" ]; then
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; ok=0; n=0; SELF="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
  t() { n=$((n + 1)); if printf '%s\n' "$OUT" | grep -qF -- "$2"; then r=0; else r=1; fi; [ "$1" = '!' ] && r=$((1 - r))
        if [ $r = 0 ]; then ok=$((ok + 1)); echo "  ✓ $3"; else echo "  ✗ $3"; printf '%s\n' "$OUT" | sed 's/^/      | /'; fi; }
  mkdir -p "$T/bin"; printf '#!/bin/sh\necho "5000, 24576"\n' > "$T/bin/nvidia-smi"; printf '#!/bin/sh\nexit 1\n' > "$T/bin/tmux"
  chmod +x "$T/bin/nvidia-smi" "$T/bin/tmux"; export PATH="$T/bin:$PATH"
  rec() { printf '{"schema": "li2s_s0_uma/v1", "family": "%s", "state": "%s", "reconstructed": %s, "wall_s": %s}\n' "$@"; }
  R1="$T/run1"; mkdir -p "$R1/uma" "$R1/logs"
  printf 'TOTAL=8\nN_undoped=1\nN_Se=1\nN_CuI=3\nN_Zr8c=2\nN_Zr4b=1\nREL_TOTAL=8\n' > "$R1/plan.txt"
  printf 'PHASE=U\nSINCE=2026-12-16 10:00:00\nMSG=UMA 이완 — 조각 2 도는 중\n' > "$R1/state.txt"
  { rec undoped ok false 1.0; rec Se ok false 2.0; rec CuI ok false 3.0; rec CuI flagged true 5.0; } > "$R1/uma/enum.s0of2.jsonl"
  { rec Zr8c failed false 9.0; } > "$R1/uma/enum.s1of2.jsonl"
  : > "$R1/uma_s0.pid"; : > "$R1/uma_s1.pid"
  echo $$ > "$R1/runner.pid"
  printf '1700000000, 3000\n1700000030, 7300\n1700000060, oops\n' > "$R1/gpumem.csv"
  OUT=$(HOME="$T" bash "$SELF" "$R1")
  t = "══ Li₂S 0 단계 · kgy ·" "머리 줄"
  t = "기록 5/8 · 실패 1 · 자리바뀜 1" "UMA 기록 · 실패 · 자리바뀜 셈"
  t = "CuI 2/3" "묶음별 셈"
  t = "undoped [끝] · Se [끝] · CuI [진행]" "단계표 — 다 된 묶음은 끝 · 도는 묶음은 진행"
  t = "Zr8c [진행] · Zr4b [대기]" "단계표 — U 단계라도 기록 0 인 묶음은 [대기] (12-17 고침)"
  t ! "Zr4b [진행]" "음성: 기록 0 인 묶음을 [진행] 으로 찍지 않는다"
  t = "최근 중간값 3.0 s/배치 · 남은 ≈ 0.0 h (조각 2)" "중간값 · 남은 시간 어림 (조각 수로 나눔)"
  t = "최대 7300 MiB" "GPU 최대 — 숫자 아닌 줄은 버림"
  t = "폴더    ~/run1" "경로는 ~ 로 줄인다"
  t = "실패 배치 1 (고르기에서 멈춘다)" "⚠ 실패 배치 경고"
  t = "러너 PID $$ 살아 있음" "러너 PID kill -0"
  t ! "판정" "음성: verdict.txt 가 없으면 판정 줄 없음"
  # 멈춤 + 러너 죽음
  R2="$T/run2"; cp -r "$R1" "$R2"; ( exit 0 ) & DP=$!; wait "$DP"; echo "$DP" > "$R2/runner.pid"
  printf 'PHASE=P\n고르기 멈춤 — Zr8c: 미수렴 · 실패 1 개\n' > "$R2/STOPPED.txt"
  printf 'PHASE=STOP\nSINCE=x\nMSG=고르기 멈춤\n' > "$R2/state.txt"
  echo "판정 S0-1 멈춤 (사용자 결정) (U 5/8 · 실패 1 · 자리바뀜 표지 1) · S0-2 안 감 — G0 숫자 판정은 아직" > "$R2/verdict.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R2")
  t = "고르기 [멈춤]" "멈춘 단계는 [멈춤]"
  t = "끝      멈춤 (P) — 고르기 멈춤" "끝 줄 — 멈춘 자리"
  t = "판정    S0-1 멈춤 (사용자 결정) (U 5/8 · 실패 1 · 자리바뀜 표지 1)" "판정 — verdict.txt 의 S0-1 부분"
  t = "        S0-2 안 감" "판정 — S0-2 는 다음 줄 (줄 자르기에 안 잘린다)"
  t = "        G0 숫자 판정은 아직" "판정 — G0 는 그다음 줄"
  t = "러너 PID $DP 없음" "죽은 러너 PID"
  t ! "끝 · 멈춤 표시 없이 사라졌다" "음성: STOPPED 가 있으면 '사라짐' 경고를 안 낸다"
  rm -f "$R2/STOPPED.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R2")
  t = "러너가 끝 · 멈춤 표시 없이 사라졌다" "러너가 표시 없이 죽으면 경고"
  # QE 도는 중
  R3="$T/run3"; cp -r "$R1" "$R3"; rm -f "$R3/runner.pid"
  mkdir -p "$R3/picks/qe/CuI_cstar" "$R3/picks/qe/CuI_second"
  printf 'CuI_cstar\nCuI_second\nCuI_released\nZr8c_cstar\nZr8c_second\nZr8c_released\nZr4b_cstar\nZr4b_second\nZr4b_released\nSe_cstar\nundoped\n' > "$R3/picks/qe/roles.txt"
  printf '{\n "cstar": {\n  "undoped": "undoped",\n  "CuI": "8c+4a+1V|n3|X13|V28"\n },\n "second": {}\n}\n' > "$R3/picks/picks.json"
  echo CuI_cstar > "$R3/qe_ok.txt"; echo CuI_second > "$R3/qe_role.txt"; : > "$R3/qe.pid"
  printf 'CuI_cstar\t3723\t0\n' > "$R3/qe_wall.tsv"
  printf 'PHASE=D\nSINCE=x\nMSG=QE 2/11 CuI_second — 도는 중\n' > "$R3/state.txt"
  cat > "$R3/picks/qe/CuI_second/scf.out" <<'EOF'
     number of k points=    14  gaussian smearing, width (Ry)=  0.0050
     Estimated max dynamical RAM per process >       6.10 GB
     iteration #  6     ecut=    60.00 Ry     beta= 0.30
     iteration #  7     ecut=    60.00 Ry     beta= 0.30
     total energy              =   -2500.12345678 Ry
     estimated scf accuracy    <       0.00012345 Ry
     convergence NOT achieved after 200 iterations: stopping
EOF
  OUT=$(HOME="$T" bash "$SELF" "$R3")
  t = "QE 1:끝 2:진행 3:대기" "QE 표 — 끝 · 진행 · 대기"
  t = "CuI_second · 반복 7 · 정확도 < 0.00012345 Ry · E -2500.12345678 Ry · k 14 · 메모리 어림 6.10 GB" "QE 지금 역할 진행 지표"
  t = "끝난 scf 실행 1 · 첫 CuI_cstar=3723 s · 마지막 CuI_cstar=3723 s · 합 1.03 h" "끝난 scf 벽시계 (첫 단일점 · 합)"
  t = "· 경과 " "도는 중이면 경과"
  t = "convergence NOT achieved" "⚠ QE 미수렴 경고"
  t = "CuI C* 8c+4a+1V|n3|X13|V28" "picks — C* 이름"
  t = "단계    지금 D" "지금 단계"
  printf 'PHASE=END\nSINCE=x\nMSG=끝\n' > "$R3/state.txt"; date > "$R3/END.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R3")
  t = "QE      마지막 CuI_second · 반복 7" "끝난 뒤에는 '마지막' 역할"
  t ! "· 경과 " "음성: 끝난 뒤에는 경과를 안 낸다 (멈춘 시계)"
  OUT=$(HOME="$T" bash "$SELF" "$T/none")
  t = "없다 (블록이 아직 안 돌았다)" "실행 폴더가 없으면 그렇게 말한다"
  # S0-3 — 도는 중 (조각 둘 · 경로 3/5 · 표지 하나)
  nrec() { printf '{"schema": "li2s_s03_neb/v1", "path_id": "%s", "idx": %s, "family": "%s", "kind": "escape", "state": "%s", "flags": [%s], "wall_s": %s, "profile": {}}\n' "$@"; }
  R4="$T/run4"; mkdir -p "$R4/neb" "$R4/logs"
  printf 'MODE=S03\nPATHS=5\nN_CuI=2\nN_Zr8c=2\nN_Zr4b=1\nESC=3\nFIRST=1\nFAR=1\nSPEC=x\n' > "$R4/plan.txt"; echo S03 > "$R4/run.mode"
  printf 'PHASE=N\nSINCE=2026-12-17 10:00:00\nMSG=UMA NEB — 조각 2 도는 중\n' > "$R4/state.txt"
  { nrec 'CuI:escape:28->7|o' 1 CuI ok '' 90.0; nrec 'CuI:far:53->14|o' 2 CuI flagged '"안장점 하나 아님"' 110.0; } > "$R4/neb/paths.s0of2.jsonl"
  { nrec 'Zr8c:escape:28->6|o' 3 Zr8c ok '' 100.0; } > "$R4/neb/paths.s1of2.jsonl"
  printf 'PATH=4 Zr8c:escape:28->7|o\nSTAGE=NEB CI 켬\nSTEP=312\nFMAX=0.0410\nTIME=10:20:00\n' > "$R4/neb/cur.s0of2.txt"
  printf 'PATH=5 Zr8c:far:12->42|o\nSTAGE=끝점 이완\nSTEP=\nFMAX=\nTIME=10:21:00\n' > "$R4/neb/cur.s1of2.txt"
  : > "$R4/neb_s0.pid"; : > "$R4/neb_s1.pid"; echo $$ > "$R4/runner.pid"; : > "$R4/neb_meta.json"
  printf "2026-12-17 10:00:05\tCHECK\tGPU 프로세스별 조회 막힘 → 합계 3803 MiB · 사용률 18/20/13 %% 로 판단 (사용자 12-17 '합계와 사용률')\n" > "$R4/gpu_gate.txt"
  printf "2026-12-17 10:00:40\tN\tGPU 프로세스별 조회 막힘 → 합계 3803 MiB · 사용률 13/15/14 %% 로 판단 (사용자 12-17 '합계와 사용률')\n" >> "$R4/gpu_gate.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R4")
  t = "══ Li₂S 0 단계 S0-3 · UMA NEB · kgy ·" "S0-3 폴더면 S0-3 화면 (run.mode · neb_meta)"
  t = "단계표  CHECK [끝] · NEB [진행] · 회수 [대기]" "S0-3 단계표 — CHECK 끝 · NEB 진행 · 회수 대기"
  t = "경로 CuI 2/2 [끝] · Zr8c 1/2 [진행] · Zr4b 0/1 [대기]" "S0-3 묶음마다 경로 수 — 끝 · 진행 · 기록 0 은 대기"
  t = "NEB     경로 3/5 · 실패 0 · 표지 1 (안장점 하나 아님 1 · site 0) · 최근 중간값 100.0 s/경로 · 남은 ≈ 0.0 h (조각 2)" "S0-3 경로 셈 · 표지 · 중간값 · 남은 어림"
  t = "지금    조각 0/2 — 4 Zr8c:escape:28->7|o · NEB CI 켬 · 걸음 312 · fmax 0.0410 (10:20:00)" "조각 지금 경로 — NEB 걸음 · fmax · CI 켬"
  t = "지금    조각 1/2 — 5 Zr8c:far:12->42|o · 끝점 이완 (10:21:00)" "조각 지금 경로 — 끝점 이완 (걸음 · fmax 없음)"
  t ! "⚠ 경고" "음성: 표지 (기록만) 는 경고가 아니다"
  t = "        GPU 문   N 단계 2026-12-17 10:00:40 — 러너가 막힌 갈래로 판단" "GPU 문 — 러너가 막힌 갈래로 판단한 마지막 줄의 단계 · 시각"
  t = "        GPU 프로세스별 조회 막힘 → 합계 3803 MiB · 사용률 13/15/14 % 로 판단 (사용자 12-17 '합계와 사용률')" "GPU 문 — 판단 한 줄 그대로 (줄 자르기에 안 잘린다)"
  # N 에서 멈춘 런 (HUP 같은 예외) — 기록이 있는데 덜 끝난 묶음은 [멈춤] · 기록 0 은 [대기]
  printf 'PHASE=N\n러너가 신호로 끝났다 (HUP) — 다시 붙이면 이어 돈다\n' > "$R4/STOPPED.txt"
  printf 'PHASE=STOP\nSINCE=x\nMSG=멈춤\n' > "$R4/state.txt"
  echo "판정 S0-3 멈춤 (사용자 결정) (경로 3/5 · 실패 0 · 표지 1 (안장점 하나 아님 1 · site_reconstructed 0)) — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤) · 멈춘 자리: 러너가 신호로 끝났다 (HUP)" > "$R4/verdict.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R4")
  t = "경로 CuI 2/2 [끝] · Zr8c 1/2 [멈춤] · Zr4b 0/1 [대기]" "N 에서 멈추면 덜 끝난 묶음은 [멈춤] · 끝난 묶음은 [끝] · 기록 0 은 [대기]"
  t = "NEB [멈춤]" "N 에서 멈추면 NEB [멈춤]"
  t = "끝      멈춤 (N) — 러너가 신호로 끝났다" "끝 줄 — 멈춘 자리"
  t = "        멈춘 자리: 러너가 신호로 끝났다 (HUP)" "판정 — 멈춘 자리는 그다음 줄"
  # 도는 중 failed 하나 — 적고 넘어간다 (묶음은 끝까지 · '실패 1' · 경고) · 멈춤은 아직 없다
  rm -f "$R4/STOPPED.txt" "$R4/verdict.txt"; printf 'PHASE=N\nSINCE=2026-12-17 10:00:00\nMSG=UMA NEB — 조각 2 도는 중\n' > "$R4/state.txt"
  { nrec 'Zr4b:escape:0->28|o' 5 Zr4b failed '' 50.0; } >> "$R4/neb/paths.s1of2.jsonl"
  OUT=$(HOME="$T" bash "$SELF" "$R4")
  t = "Zr4b 1/1 [끝] 실패 1" "failed 도 기록 — 그 묶음은 [끝] + '실패 1' (멈춤 아님)"
  t = "NEB [진행]" "도는 중이면 NEB [진행] (failed 로 멈추지 않는다)"
  t = "실패 경로 1 (적고 넘어감 · 회수 C 에서 멈춘다 — 사용자 결정)" "⚠ 실패 경로 경고 — 적고 넘어감 · C 에서 멈춘다"
  t ! "Zr4b 1/1 [멈춤]" "음성: 실패 경로가 있는 묶음을 [멈춤] 으로 찍지 않는다 (옛 규칙)"
  # 다 적은 뒤 회수 C 가 실패 경로로 멈춤 (E3 줄 · 고르기는 썼다)
  { nrec 'Zr8c:far:12->42|o' 4 Zr8c ok '' 30.0; } >> "$R4/neb/paths.s1of2.jsonl"
  mkdir -p "$R4/neb_collect"; printf 'PHASE=STOP\nSINCE=x\nMSG=멈춤\n' > "$R4/state.txt"
  printf 'PHASE=C\n회수 — ⛔ 실패 경로 1 (5 · Zr4b:escape:0->28|o · NEB 미수렴) · G0 ⑥ 고르기 됨 (사용자 결정)\n' > "$R4/STOPPED.txt"
  echo "판정 S0-3 멈춤 (사용자 결정) (경로 5/5 · 실패 1 · 표지 1 (안장점 하나 아님 1 · site_reconstructed 0)) · 실패 경로 1 (5 · Zr4b:escape:0->28|o · NEB 미수렴) · G0 ⑥ 고르기 됨 — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤) · 멈춘 자리: 회수 — ⛔ 실패 경로 1" > "$R4/verdict.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R4")
  t = "단계표  CHECK [끝] · NEB [끝] · 회수 [멈춤]" "C 에서 멈춘 런 — NEB 끝 (failed 도 기록) · 회수 멈춤"
  t = "판정    S0-3 멈춤 (사용자 결정) (경로 5/5 · 실패 1" "판정 — 멈춤 · 실패 셈"
  t = "        G0 ⑥ 고르기 됨" "판정 — G0 ⑥ 고르기 됨은 다음 줄"
  t = "끝      멈춤 (C) — 회수 — ⛔ 실패 경로 1" "끝 줄 — C 에서 멈춘 자리"
  rm -f "$R4/STOPPED.txt" "$R4/verdict.txt"; sed -i '/Zr4b:escape:0->28/d' "$R4/neb/paths.s1of2.jsonl"
  { nrec 'Zr4b:escape:0->28|o' 5 Zr4b ok '' 40.0; } >> "$R4/neb/paths.s1of2.jsonl"
  mkdir -p "$R4/neb_collect"; date > "$R4/END.txt"; printf 'PHASE=END\nSINCE=x\nMSG=끝\n' > "$R4/state.txt"
  echo "판정 S0-3 기준 채움 (경로 5/5 · 실패 0 · 표지 1 (안장점 하나 아님 1 · site_reconstructed 0) · 먼 경로 비대칭 0 — 기록만) · G0 ⑥ 고르기 됨 (Zr · Cu/I 탈출 홉 하나씩 → S0-5) — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤)" > "$R4/verdict.txt"
  OUT=$(HOME="$T" bash "$SELF" "$R4")
  t = "단계표  CHECK [끝] · NEB [끝] · 회수 [끝]" "끝난 S0-3 — 단계표 다 끝"
  t = "판정    S0-3 기준 채움 (경로 5/5" "판정 — S0-3 기준 채움"
  t = "        G0 ⑥ 고르기 됨 (Zr · Cu/I 탈출 홉 하나씩 → S0-5)" "판정 — G0 ⑥ 고르기는 다음 줄 (줄 자르기에 안 잘린다)"
  t = "남은 ≈ 0 (조각 2)" "다 끝나면 남은 0"
  PG="pg""rep"; n=$((n + 1)); if grep -v '^\s*#' "$SELF" | grep -q "$PG"; then echo "  ✗ 음성: 감시가 프로세스 이름 검색으로 센다 (자기 자신을 센다)"; else ok=$((ok + 1)); echo "  ✓ 프로세스 이름 검색을 안 쓴다 (PID 파일 · kill -0)"; fi
  echo "selftest: $ok/$n"; [ "$ok" = "$n" ]; exit $?
fi

R=${1:?실행 폴더 (예: \$HOME/work/runs/li2s_s0_kgy_run1)}
show "$R" 2>/dev/null | cutu "${COLS:-150}"
