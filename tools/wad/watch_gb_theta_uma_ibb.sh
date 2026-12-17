#!/bin/bash
# watch_gb_theta_uma_ibb.sh — θ UMA 잡 (run_gb_theta_uma_ibb.sbatch · V1 단일점 | 훑기) 맞춤 감시 ('서버매니저' ⑤ 화면) · 값 (W · 에너지 · 힘) 을 안 찍는다.
#   watch -n 30 'bash $HOME/<worktree>/tools/wad/watch_gb_theta_uma_ibb.sh <JOBID>'
#   계산 폴더 = RUN (주면 그것) · 아니면 ~/work/ibb_jobs/*_<JOBID>. 머리 = '══ θ UMA <V1 단일점 | 훑기 면> · 잡 <JOBID> · <시각> ══'
#   --kgy <ID> = 공유 기계 kgy 의 V1 단독 (run_gb_theta_uma_kgy.sh · tmux gbthv1 · Slurm 없음 · θ 개정 4) — 폴더 ~/work/runs/gbthv1_<ID> ·
#   머리 '══ θ V1 (kgy) · <시각> ══' · Slurm 줄 대신 tmux 줄 (세션 · run.pid 의 실행기가 살아 있나 — /proc 인자로) · GPU 줄에 우리 프로세스 몫 · 판정 줄에 V1 문턱 (드라이버 상수) ·
#   제한 갈래 (사용자 결정 12-17 '합계와 사용률' — 계산 프로세스 조회가 막힌 기계): gates.txt 의 '제한 갈래 ✓' 줄 수를 'GPU    제한 갈래 ✓ n 번 — …' 한 줄로 ·
#   실행 중 표본이 카드 사용률 (gpu_util.csv) 이면 GPU 줄에 '사용률 지금 · 최대 %'.
# 보는 것: Slurm · 폴더 · 단계 표 [대기|진행|끝|멈춤] (드라이버 progress.txt 의 stage_order 대로) · 진행 (단계 · 개수 지금/전체 · 지금 잡 ·
#   FIRE 스텝 또는 단일점 수 (그 잡 폴더의 progress.json) · 벽시계) · 개수 (겹침 건너뜀 · ④ 기록 (게이트 아님 · θ 개정 2) · 미수렴 · 섞임 표지 · 표지) ·
#   GPU 메모리 지금/최대 (24 GB) ·
#   경고 (멈춤 · 단계 멈춤 · 미수렴 · 진행 파일이 10 분 넘게 그대로 · 큐에 없는데 done.txt 없음 · 로그의 ⛔ · 예외 줄) · 끝 · 판정.
#   판정 = 봉인 ✓/✗ (봉인 JSON 의 sha256 = 옆 .sha256) · V1 은 게이트 표 (v1_gates.json) 가 있으면 ① · ② 통과 / 못 넘음만 ·
#   훑기는 σ̄ 표지 ('두 입계 다름 (평균)' · 개정 2) · 입계마다 W① · W② 한 줄씩 — 엶 (근접 개수 · 두께 통과 / 걸림 (걸림 = 두꺼운 셀이 주 셀 · 실패 아님) ·
#   주 셀) 또는 못 엶 (그 입계 V3 판정 못 함 · 실패 아님) · 표지 개수 · 후보 0 · 수렴한 상태 없음.
# 못 하는 것: 봉인 JSON 을 열지 않는다 (sha256 만) — W · 에너지를 판독하지 않는다 (v1-judge · 판독은 1저자가 부를 때) · 잡을 내거나 멈추지 않는다 ·
#   ETA 없음 · 다른 기계의 폴더는 못 본다 · 경로는 ~ 로 줄이고 주소 · 계정은 찍지 않는다.
#   bash watch_gb_theta_uma_ibb.sh --selftest   # 가짜 squeue · sacct · 계산 폴더로 화면 길 확인 (음성 포함)
#   bash watch_gb_theta_uma_ibb.sh --mutants    # 화면 한 자리씩 깨서 selftest 가 빨간불인지
set +H
HOSTMODE=ibb   # --kgy 가 바꾼다 (환경 변수로 안 받는다)

cutu() { cut -c1-"$1" | LC_ALL=C sed -E 's/([\xC0-\xDF]|[\xE0-\xEF][\x80-\xBF]?|[\xF0-\xF7][\x80-\xBF]{0,2})$//'; }   # 바이트로 자른 뒤 끝의 반쪽 UTF-8 글자를 뺀다
hms() { awk -v s="${1:-0}" 'BEGIN { s = int(s); printf "%d:%02d:%02d", s / 3600, (s % 3600) / 60, s % 60 }'; }
gpu_max() { awk -F, '{ v = $2 + 0; if (v > m) m = v } END { printf "%.1f", m / 1024 }' "$1"; }   # GB · csv 둘째 칸 MiB
gpu_last() { tail -1 "$1" | awk -F, '{ printf "%.1f", ($2 + 0) / 1024 }'; }
util_max() { awk -F, '{ v = $2 + 0; if (v > m) m = v } END { printf "%d", m }' "$1"; }   # % · csv 둘째 칸 (제한 갈래의 카드 사용률 표본)
util_last() { tail -1 "$1" | awk -F, '{ printf "%d", $2 + 0 }'; }
runner_alive() {  # kgy: $1 = run.pid 의 PID · $2 = ID — 그 PID 가 이 런의 실행기 (bash …/run_gb_theta_uma_kgy.sh --run <ID>) 일 때만 0 (PID 재사용 · 남의 프로세스 거름)
  local a
  [[ ${1:-} =~ ^[0-9]+$ ]] && kill -0 "$1" 2>/dev/null || return 1
  mapfile -t a < <(tr '\0' '\n' 2>/dev/null < /proc/"$1"/cmdline)
  case ${a[1]:-} in */run_gb_theta_uma_kgy.sh) ;; *) return 1;; esac
  [ "${a[2]:-}" = --run ] && [ "${a[3]:-}" = "$2" ]
}
thr() { sed -nE "s/^$1 *= *([0-9.]+).*/\1/p" "${WATCH_DRV:-$(dirname "$0")/gb_theta_uma.py}" 2>/dev/null | head -1 | grep . || echo "?"; }   # 드라이버 문턱 상수 (없으면 ?)
sealed_ok() {  # $1 봉인 JSON — 옆 .sha256 과 같으면 0
  [ -s "$1" ] && [ -s "$1.sha256" ] && [ "$(cut -d' ' -f1 "$1.sha256")" = "$(sha256sum "$1" | cut -d' ' -f1)" ]
}

log_status_codes() {  # Q9: 자유 형식 예외/로그 문구를 화면에 복사하지 않고 허용된 고정 상태 코드만 출력
  [ -s "$1" ] || return 0
  python3 -I - "$1" <<'PY'
import re, sys
ALLOW = {
    "SlabError": "SLAB_ERROR", "Refuse": "INPUT_REFUSE", "BulkRefuse": "BULK_REFUSE",
    "CannotJudge": "CANNOT_JUDGE", "ValueError": "VALUE_ERROR", "RuntimeError": "RUNTIME_ERROR",
    "OSError": "OS_ERROR", "MemoryError": "MEMORY_ERROR", "TimeoutError": "TIMEOUT_ERROR",
    "FileNotFoundError": "FILE_NOT_FOUND", "KeyError": "KEY_ERROR", "TypeError": "TYPE_ERROR",
}
EXC_RE = re.compile(r"^([A-Za-z_.]*(?:Error|Exception))(?::|$)")
out = []
with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as fh:
    for ln in fh:
        s = ln.rstrip("\r\n")
        if s.startswith("⛔ 벌크 거부:"):
            out.append("⚠ 로그 ⛔ 벌크 거부 [BULK_REFUSE] (상세는 run.log)")
        elif s.startswith("⛔ 거부:"):
            out.append("⚠ 로그 ⛔ 거부 [INPUT_REFUSE] (상세는 run.log)")
        elif s.startswith("⛔ 멈춤:"):
            out.append("⚠ 로그 ⛔ 멈춤 [DRIVER_STOP] (상세는 run.log)")
        elif s.startswith("⛔"):
            out.append("⚠ 로그 ⛔ 중단 [DRIVER_HALT] (상세는 run.log)")
        elif s.startswith("Traceback"):
            out.append("⚠ 로그 [PYTHON_TRACEBACK] 예외 추적 기록됨 (상세는 run.log)")
        else:
            m = EXC_RE.match(s)
            if m:
                cls = m.group(1).rsplit(".", 1)[-1]
                code = ALLOW.get(cls, "UNCLASSIFIED_EXCEPTION")
                out.append(f"⚠ 로그 [{code}] 예외 기록됨 (상세는 run.log)")
for item in out[-2:]:
    print(item)
PY
}

parse_v1_gates() {  # Q9: JSON 파싱 (들여쓰기 무관) + 현재 봉인 SHA 대조 + strict bool + 개별/종합 정합성
  python3 -I - "$1" "$2" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("UNVERIFIED:JSON_PARSE_ERROR")
    sys.exit(0)
if not isinstance(d, dict):
    print("UNVERIFIED:INVALID_SCHEMA")
    sys.exit(0)
inp = d.get("inputs_sha256")
sealed_ref = inp.get("sealed") if isinstance(inp, dict) else None
if not isinstance(sealed_ref, str) or sealed_ref != sys.argv[2]:
    print("UNVERIFIED:SEALED_SHA_MISMATCH")
    sys.exit(0)
gates = d.get("gates")
if not isinstance(gates, dict):
    print("UNVERIFIED:MISSING_GATES")
    sys.exit(0)
g1 = gates.get("V1①").get("pass") if isinstance(gates.get("V1①"), dict) else None
g2 = gates.get("V1②").get("pass") if isinstance(gates.get("V1②"), dict) else None
vp = d.get("V1_pass")
if not (isinstance(g1, bool) and isinstance(g2, bool) and isinstance(vp, bool)):
    print("UNVERIFIED:INVALID_BOOL")
    sys.exit(0)
if vp != (g1 and g2):
    print("UNVERIFIED:INCONSISTENT_VERDICT")
    sys.exit(0)
w = lambda b: "통과" if b else "못 넘음"
print(f"OK:{w(g1)}|{w(g2)}|{w(vp)}")
PY
}

parse_sweep_gb() {  # FM P1-4: 검증된 봉인 sweep JSON 실제 키 (① · ②) 에서 v3_ready · main_cell · 보류만 판독 (누락/충돌 시 progress.txt 대체 금지 → 보류)
  python3 -I - "$1" "$2" <<'PY'
import json, sys
GBS = {"1": "①", "2": "②"}
gb = GBS.get(sys.argv[2])
if not gb:
    print("SEALED:보류|0||1")
    sys.exit(0)
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("SEALED:보류|0||1")
    sys.exit(0)
if not isinstance(d, dict):
    print("SEALED:보류|0||1")
    sys.exit(0)
w_all = d.get("W") if isinstance(d.get("W"), dict) else {}
mc_all = d.get("main_cell") if isinstance(d.get("main_cell"), dict) else {}
v3_all = d.get("v3_inputs") if isinstance(d.get("v3_inputs"), dict) else {}
w_obj = w_all.get(gb) if isinstance(w_all.get(gb), dict) else None
v3_obj = v3_all.get(gb) if isinstance(v3_all.get(gb), dict) else None
has_mc = gb in mc_all
mc_raw = mc_all.get(gb) if has_mc else None
w_st = w_obj.get("status") if isinstance(w_obj, dict) else None
v3_st = v3_obj.get("status") if isinstance(v3_obj, dict) else None
if (w_st == "못 엶" and (v3_obj is None or (v3_st == "못 엶" and v3_obj.get("ready") is False)) and mc_raw is None):
    print("SEALED:못 엶|0||0")
    sys.exit(0)
w_ready_ok = isinstance(w_obj, dict) and w_obj.get("v3_ready") is True and w_obj.get("thick_promotion_blocked") is not True
v3_ready_ok = isinstance(v3_obj, dict) and v3_obj.get("ready") is True and v3_st == "엶"
mc_ok = has_mc and mc_raw in ("thin", "thick") and (w_obj.get("main_cell", mc_raw) == mc_raw if isinstance(w_obj, dict) else False) and (v3_obj.get("main_cell", mc_raw) == mc_raw if isinstance(v3_obj, dict) else False)
if w_st == "엶" and w_ready_ok and v3_ready_ok and mc_ok:
    print(f"SEALED:엶|1|{mc_raw}|0")
    sys.exit(0)
print("SEALED:보류|0||1")
PY
}

main() {
  local J=$1 q="" alive=0 R P mode plane kind rp=""
  if [ "$HOSTMODE" = kgy ]; then
    [[ $J =~ ^[0-9]{8}_[0-9]{6}$ ]] || { echo "⛔ 런 ID 꼴이 아니다 (YYYYmmdd_HHMMSS · 블록 ⑤ 가 찍은 것)"; return 2; }
    R=${RUN:-$HOME/work/runs/gbthv1_$J}
    rp=$(head -1 "$R/run.pid" 2>/dev/null); runner_alive "$rp" "$J" && alive=1
  else
    q=$(squeue -j "$J" -h -o "%j %T · 경과 %M / 한도 %l · %R" 2>/dev/null)
    case $q in *RUNNING*) alive=1;; *) alive=0;; esac
    R=${RUN:-$(ls -d "$HOME"/work/ibb_jobs/*_"$J" 2>/dev/null | head -1)}
  fi
  P=$R/out/progress.txt
  kv() { [ -f "$P" ] && grep -a "^$1=" "$P" | tail -1 | cut -d= -f2-; }
  kd() { local v; v=$(kv "$1"); echo "${v:-${2:-—}}"; }   # 값이 없으면 (열쇠 없는 옛 progress 포함) 대신 — 또는 $2
  mode=$(kv mode); plane=$(kv plane)
  case $mode in v1-run) kind="V1 단일점";; sweep) kind="훑기 ${plane:-?}";; *) kind="잡";; esac
  if [ "$HOSTMODE" = kgy ]; then
    echo "══ θ V1 (kgy) · $(date '+%m-%d %H:%M:%S') ══"
    local tm="없음" rl="실행기 없음"
    tmux has-session -t =gbthv1 2>/dev/null && tm="있음"
    [ $alive = 1 ] && rl="실행기 살아 있음 (PID $rp · 경과 $(hms $(( $(date +%s) - $(stat -c %Y "$R/run.pid") ))))"
    echo "tmux   gbthv1 $tm · 런 $J · $rl"
    [ -d "$R" ] || { echo "폴더   아직 없음 — 블록 ⑤ 가 띄우면 생긴다 (~/work/runs/gbthv1_$J · ID 확인)"; return 0; }
  else
  echo "══ θ UMA $kind · 잡 $J · $(date '+%m-%d %H:%M:%S') ══"
  if [ -n "$q" ]; then echo "Slurm  $q"
  else echo "Slurm  큐에 없음 · sacct: $(sacct -j "$J" -X -n -o State,Elapsed,ExitCode 2>/dev/null | head -1 | xargs)"; fi
  [ -n "$R" ] && [ -d "$R" ] || { echo "폴더   아직 없음 — 잡이 시작하면 생긴다 (~/work/ibb_jobs/*_$J)"; return 0; }
  fi
  case $R in "$HOME"/*) echo "폴더   ~${R#$HOME}";; *) echo "폴더   $R";; esac
  cd "$R" || return 0
  if [ ! -f "$P" ]; then
    echo "단계   드라이버 시작 전 (out/progress.txt 없음 — 입력 대조 · 가져오기 검사 · preflight 중이거나 그 전에 멈춤)"
  else
    local line="" k lab st n=0 stall="" so
    so=$(kv stage_order)   # 없으면 (옛 progress.txt) stage.* 줄 순서 · 이름 = 열쇠
    [ -n "$so" ] || so=$(grep -a '^stage\.' "$P" | cut -d= -f1 | sed 's/^stage\.//' | awk '{ printf "%s%s:%s", (NR > 1 ? "," : ""), $1, $1 }')
    for e in $(echo "$so" | tr ',' '\n' | sed 's/ /_/g'); do
      k=${e%%:*}; lab=${e#*:}; lab=${lab//_/ }; st=$(kv "stage.$k"); n=$((n+1))
      [ "$st" = 멈춤 ] && stall="$stall $lab"
      if [ $n = 5 ]; then echo "단계  $line"; line=""; fi
      line="$line ${lab}[${st:-?}]"
    done
    if [ $n -le 4 ]; then echo "단계  $line"; else echo "      $line"; fi
    if [ ! -s done.txt ]; then
      local cd pj step js sst sl
      cd=$(kv current_dir); pj=out/${cd:-.}/progress.json
      if [ -n "$cd" ] && [ -s "$pj" ]; then
        step=$(grep -aoE '"step": *[0-9]+' "$pj" | grep -oE '[0-9]+$'); js=$(grep -aoE '"wall_s": *[0-9]+' "$pj" | grep -oE '[0-9]+$')
        sst=$(grep -aoE '"state": *"[a-z_]+"' "$pj" | sed -E 's/.*"([a-z_]+)"$/\1/')
        case $sst in relax) sl="FIRE 스텝 ${step:-?} (이 잡 $(hms "$js"))";; single_points) sl="단일점 ${step:-?} (이 잡 $(hms "$js"))";; done) sl="끝 (스텝 ${step:-?})";; *) sl="—";; esac
        if [ $alive = 1 ] && [ $(( $(date +%s) - $(stat -c %Y "$pj") )) -gt 600 ]; then
          echo "⚠ 경고 진행 파일이 $(( ($(date +%s) - $(stat -c %Y "$pj")) / 60 )) 분째 그대로 ($pj — 한 스텝이 10 분 넘거나 멈춤)"
        fi
      fi
      echo "진행   $(kv stage) · $(kv done)/$(kv total) · 지금 $(kv current | cutu 40) · ${sl:-—} · 벽시계 $(hms "$(kv wall_s)")"
    fi
    if [ "$mode" = sweep ]; then
      echo "개수   겹침 건너뜀 $(kv n_skip_overlap) · ④ 기록 $(kd n_eq4) (0.05 Å 넘음 $(kd n_eq4_fail) · 게이트 아님) · 미수렴 $(kv n_unconv) · 섞임 표지 $(kd n_mixing) · 표지 $(kv n_flags | sed 's/^$/—/')"
    else
      echo "개수   탐침 $(kv probes) = 주 점 기하 (좌표 대조 · 단일점 안 함)"
    fi
    [ -n "$stall" ] && echo "⚠ 경고 단계 멈춤:$stall"
    local nu; nu=$(kv n_unconv); [ -n "$nu" ] && [ "$nu" != 0 ] && echo "⚠ 경고 미수렴 이완 $nu (고르기에서 뺀다 · 봉인에 적힌다)"
  fi
  if [ -s gpumem.csv ]; then
    local mx now="" lab="" ours=""
    mx=$(gpu_max gpumem.csv)
    [ -s done.txt ] || now="지금 $(gpu_last gpumem.csv) GB · "
    if [ -s gpu_ours.csv ]; then   # kgy 실행기만 쓴다 — 카드 합계에는 남의 몫 (화면 앱 등) 도 들어 있다
      lab="카드 "; ours=" · 우리 $([ -s done.txt ] || echo "지금 $(gpu_last gpu_ours.csv) GB · ")최대 $(gpu_max gpu_ours.csv) GB"
    fi
    if [ -s gpu_util.csv ]; then   # kgy 제한 갈래 (사용자 결정 12-17) — 우리 프로세스 표본 대신 카드 사용률 (우리 몫 · 남의 몫이 같이 든다)
      lab="카드 "; ours="$ours · 사용률 $([ -s done.txt ] || echo "지금 $(util_last gpu_util.csv) % · ")최대 $(util_max gpu_util.csv) %"
    fi
    echo "GPU    ${lab}${now}최대 $mx GB / 24$ours"
  fi
  if [ "$HOSTMODE" = kgy ] && [ -s gates.txt ]; then   # 제한 갈래로 넘은 GPU 문턱 (실행기 gpu_ok 의 '제한 갈래 ✓' 줄 · 검사 · 시작 직전) — 거부 줄은 세지 않는다
    local nr; nr=$(grep -ac '^  GPU    제한 갈래 ✓ — ' gates.txt)
    [ "$nr" -gt 0 ] && echo "GPU    제한 갈래 ✓ $nr 번 — 계산 프로세스 조회가 막힌 기계라 카드 합계 · 사용률 표본으로 남의 계산이 없다고 봤다 (사용자 결정 12-17 '합계와 사용률')"
  fi
  log_status_codes run.log
  [ -s STOPPED.txt ] && echo "⚠ 멈춤 $(head -1 STOPPED.txt | cutu 160)"
  if [ "$HOSTMODE" = kgy ]; then
    [ -s done.txt ] || [ $alive = 1 ] || echo "⚠ 경고 실행기가 없는데 done.txt 없음 (끊겼을 수 있다 — 다시 내지 않는다 · 이 화면을 보내 주세요)"
  elif [ ! -s done.txt ] && [ $alive = 0 ] && [ -z "$q" ] && [ -f "$P" ]; then
    echo "⚠ 경고 큐에 없는데 done.txt 없음 (시간 한도 · 노드 문제로 잘렸을 수 있다 — 훑기는 RUN_DIR 로 이어 돌리기)"
  fi
  [ -s done.txt ] || return 0
  echo "끝     $(cat done.txt)"
  local sj ver
  if [ "$mode" = v1-run ]; then
    sj=out/v1_uma_energies.json
    # GL R18 (agy C-P2-1): 봉인 파일이 있어도 실행기가 거부했으면 (STOPPED.txt · done.txt RC ≠ 0 — 예: 봉인의 체크포인트 ≠ 원장 = RC 4) ✓ 를 안 찍는다
    if [ ! -e STOPPED.txt ] && grep -q '^RC=0 ' done.txt && sealed_ok "$sj"; then
      local g="게이트 (V1 ① · ②) 는 v1-judge 로 (sha256 을 open_items · 카드에 먼저 적은 뒤)"
      [ "$HOSTMODE" = kgy ] && g="게이트 (V1 ① |ΔW(δ 10)| ≤ $(thr V1_TOL) · ② RMSE 15 점 ≤ $(thr V1_RMSE_MAX) J/m²) 는 v1-judge 로 (회수 뒤 클라우드 · sha256 을 open_items · 카드에 먼저 적은 뒤)"
      if [ -s out/v1_gates.json ]; then
        local cur_sha gres
        cur_sha=$(sha256sum "$sj" | cut -d' ' -f1)
        gres=$(parse_v1_gates out/v1_gates.json "$cur_sha")
        case $gres in
          OK:*)
            local rest=${gres#OK:} a b c
            a=${rest%%|*}; rest=${rest#*|}; b=${rest%%|*}; c=${rest#*|}
            g="V1 ① $a · ② $b → V1 $c (게이트 표 v1_gates.json)";;
          UNVERIFIED:*)
            g="판정 미확인 (v1_gates.json ${gres#UNVERIFIED:} — 현재 봉인 SHA 불일치/손상)";;
          *)
            g="판정 미확인 (v1_gates.json 판독 불가)";;
        esac
      fi
      echo "판정   V1 봉인 ✓ · 단일점 $(kv done)/$(kv total) · sha256 $(cut -c1-16 "$sj.sha256")… · $g"
    elif [ -s "$sj" ] && { [ -e STOPPED.txt ] || ! grep -q '^RC=0 ' done.txt; }; then
      echo "판정   ⚠ 봉인은 있지만 실행기가 멈췄다 ($(grep -o '^RC=[0-9]*' done.txt | head -1)$([ -e STOPPED.txt ] && echo ' · STOPPED.txt') — 쓰지 않는다 · 회수 블록을 내지 않는다 · 이 화면을 보내 주세요)"
    elif [ -s "$sj" ]; then echo "판정   ⚠ 봉인 ✗ — v1_uma_energies.json sha256 이 옆 .sha256 과 다르다 (쓰지 않는다)"
    else echo "판정   봉인 없음 — 멈춤 (위 ⚠ · run.log)"; fi
  elif [ "$mode" = sweep ]; then
    sj=out/sweep_${plane}.json; ver=$(kv verdict)
    if sealed_ok "$sj"; then
      case $ver in
        "후보 0") echo "판정   후보 0 (봉인 ✓) — 만들기 규칙 (① ② ③ ⑤ · ④ 는 기록만 · θ 개정 2) 을 넘은 후보가 없다 (실패 아님 · 다음은 카드 결정)";;
        "봉인 끝")
          gb_meta() { parse_sweep_gb "$sj" "$1"; }
          wst() {
            local meta rest sst ready mc held
            meta=$(gb_meta "$1")
            case $meta in
              SEALED:*)
                rest=${meta#SEALED:}; sst=${rest%%|*}; rest=${rest#*|}
                ready=${rest%%|*}; rest=${rest#*|}; mc=${rest%%|*}; held=${rest#*|}
                if [ "$held" = 1 ]; then echo "보류"
                elif [ -n "$sst" ]; then echo "$sst"
                else echo "보류"; fi;;
              *) echo "보류";;
            esac
          }
          wline() {  # $1 = 1 · 2 (입계 ① 셀 가운데 · ② 셀 경계 · θ 개정 2 ③) — 봉인 JSON 의 실제 키 (① · ②) · v3_ready · main_cell 기준 (누락/충돌 시 progress.txt 대체 금지 → 보류)
            local st th mc meta rest sst ready smc held
            st="보류"; mc=""; held=1
            meta=$(gb_meta "$1")
            case $meta in
              SEALED:*)
                rest=${meta#SEALED:}; sst=${rest%%|*}; rest=${rest#*|}
                ready=${rest%%|*}; rest=${rest#*|}; smc=${rest%%|*}; held=${rest#*|}
                [ -n "$sst" ] && st="$sst"; mc="$smc";;
            esac
            case $st in
              엶|보류)
                th=$(kv "thick_W$1")
                if [ "$held" = 1 ] || [ "$st" = 보류 ] || [ "$mc" = "—" ] || [ -z "$mc" ]; then
                  case $th in 걸림) th="두께 걸림 → 보류 (승격·V3 인계 차단)";; 통과) th="두께 통과 → 보류 (V3 인계 차단)";; *) th="두께 ${th:-?} → 보류";; esac
                  echo "근접 (σ̄ 차 ≤ 0.01) $(kv "n_near_W$1") · $th · 주 셀 보류"
                else
                  case $th in
                    걸림)
                      if [ "$mc" = thick ]; then th="두께 걸림 → 두꺼운 셀이 주 셀 (실패 아님)"
                      else th="두께 걸림 → 보류 (주 셀 불일치)"; mc="보류"; fi;;
                    통과) th="두께 통과";;
                    *) th="두께 ${th:-?}";;
                  esac
                  echo "근접 (σ̄ 차 ≤ 0.01) $(kv "n_near_W$1") · $th · 주 셀 $mc"
                fi;;
              "못 엶") echo "못 엶 (그 입계 V3 판정 못 함 · 실패 아님)";;
              *) echo "${st:-?}";;
            esac
          }
          echo "판정   봉인 ✓ · sha256 $(cut -c1-16 "$sj.sha256")… · σ̄ 표지 $(kd sigma_bar ?) · W① $(wst 1) · W② $(wst 2) · 표지 $(kv n_flags) — 값은 봉인 파일에만"
          echo "입계   W① $(wline 1)"
          echo "       W② $(wline 2)";;
        *) echo "판정   ${ver:-?} (봉인 ✓) — 고르지 못함";;
      esac
    elif [ -s "$sj" ]; then echo "판정   ⚠ 봉인 ✗ — sweep_${plane}.json sha256 이 옆 .sha256 과 다르다 (쓰지 않는다)"
    else echo "판정   봉인 없음 — 멈춤 (위 ⚠ · run.log)"; fi
  else
    echo "판정   봉인 없음 — 드라이버가 시작 전에 멈췄다 (위 ⚠ 멈춤)"
  fi
}

selftest() {
  local T ok=0 bad=0 out
  T=$(mktemp -d)
  squeue() { [ -n "${FAKE_Q:-}" ] && echo "$FAKE_Q"; }
  sacct() { echo "COMPLETED 01:00:00 0:0"; }
  chk() { if echo "$out" | grep -q -- "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "FAIL [$1] '$2' 없음"; echo "$out" | sed 's/^/    /'; fi; }
  nchk() { if echo "$out" | grep -q -- "$2"; then bad=$((bad+1)); echo "FAIL [$1] '$2' 가 있으면 안 됨"; echo "$out" | sed 's/^/    /'; else ok=$((ok+1)); fi; }
  SO='s6:⑥ 강체,s7:⑦ 거르기,s8:⑧ 이완,s8c:⑧ c 다듬기,s9:⑨ 고르기,s10:⑩ 열기,s12:⑫ 두께,seal:봉인'
  pg() {  # $1 폴더 · 나머지 = key=value 줄 (훑기 기본 위에 덮는다)
    local d=$1; shift; mkdir -p "$d/out"
    { echo "mode=sweep"; echo "stage_order=$SO"; for s in s6 s7 s8 s8c s9 s10 s12 seal; do echo "stage.$s=대기"; done
      echo "plane=111"; echo "done=0"; echo "total=10"; echo "n_unconv=0"; echo "n_skip_overlap=3"; echo "n_eq4=7"; echo "n_eq4_fail=7"; echo "n_mixing=1"
      echo "sigma_bar=두 입계 다름 (평균)"; echo "wall_s=5025"
      for x in "$@"; do echo "$x"; done; } > "$d/out/progress.txt"
  }
  seal() { echo '{"W_sep_uma_J_m2": 0.4123456, "E_eV": -1234.567891}' > "$1"; (cd "$(dirname "$1")" && sha256sum "$(basename "$1")" > "$(basename "$1").sha256"); }
  # A 훑기 ⑧ 이완 진행 중 — 단계 표 · 스텝 · 개수 · GPU 지금/최대 · 판정 없음
  pg "$T/A" stage.s6=끝 stage.s7=끝 stage.s8=진행 "stage=⑧ 이완" done=4 current=rot_t0_i0_j1 current_dir=s8/rot_t0_i0_j1
  mkdir -p "$T/A/out/s8/rot_t0_i0_j1"; echo '{"job": "rot_t0_i0_j1", "step": 123, "wall_s": 45.2, "state": "relax", "at": "x"}' > "$T/A/out/s8/rot_t0_i0_j1/progress.json"
  printf '0, 3000\n0, 3482\n0, 3174\n' > "$T/A/gpumem.csv"
  out=$(FAKE_Q="gbth111 RUNNING · 경과 1:23:45 / 한도 6-00:00:00 · gpu02" RUN=$T/A main 7); chk A "══ θ UMA 훑기 111 · 잡 7 · "
  chk A "⑥ 강체\[끝\] ⑦ 거르기\[끝\] ⑧ 이완\[진행\] ⑧ c 다듬기\[대기\]"; chk A "⑨ 고르기\[대기\] ⑩ 열기\[대기\] ⑫ 두께\[대기\] 봉인\[대기\]"
  chk A "진행   ⑧ 이완 · 4/10 · 지금 rot_t0_i0_j1 · FIRE 스텝 123 (이 잡 0:00:45) · 벽시계 1:23:45"
  chk A "겹침 건너뜀 3 · ④ 기록 7 (0.05 Å 넘음 7 · 게이트 아님) · 미수렴 0 · 섞임 표지 1"; nchk A "④ 로 뺌"
  chk A "GPU    지금 3.1 GB · 최대 3.4 GB / 24"; nchk A "판정"; nchk A "⚠"
  # B 훑기 끝 · 봉인 ✓ · 두께 통과 — 봉인 JSON 의 값은 화면에 없다 (음성: 그 값이 보이면 안 됨)
  pg "$T/B" stage.s6=끝 stage.s7=끝 stage.s8=끝 stage.s8c=끝 stage.s9=끝 stage.s10=끝 stage.s12=끝 stage.seal=끝 "verdict=봉인 끝" W1=엶 W2=엶 n_near_W1=2 n_near_W2=1 \
     thick_W1=통과 thick_W2=걸림 main_cell_W1=thin main_cell_W2=thick n_flags=5
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"엶","v3_ready":true,"main_cell":"thin","W_sep_uma_J_m2":0.4123456},"②":{"status":"엶","v3_ready":true,"main_cell":"thick","E_eV":-1234.567891}},"main_cell":{"①":"thin","②":"thick"},"v3_inputs":{"①":{"status":"엶","ready":true,"main_cell":"thin"},"②":{"status":"엶","ready":true,"main_cell":"thick"}}}\n' > "$T/B/out/sweep_111.json"
  (cd "$T/B/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  echo "RC=0 WALL_S=9000" > "$T/B/done.txt"; printf '0, 3000\n' > "$T/B/gpumem.csv"
  out=$(FAKE_Q="" RUN=$T/B main 8); chk B "판정   봉인 ✓ · sha256 "; chk B "σ̄ 표지 두 입계 다름 (평균) · W① 엶 · W② 엶 · 표지 5"; chk B "GPU    최대 2.9 GB"
  chk B "입계   W① 근접 (σ̄ 차 ≤ 0.01) 2 · 두께 통과 · 주 셀 thin"; chk B "       W② 근접 (σ̄ 차 ≤ 0.01) 1 · 두께 걸림 → 두꺼운 셀이 주 셀 (실패 아님) · 주 셀 thick"
  nchk B "지금 2.9"; nchk B "0.4123"; nchk B "1234.56"; nchk B "진행   "; nchk B "⚠"; nchk B "못 엶"
  # B2 W① 못 엶 (그 입계 V3 판정 못 함 · 실패 아님) · W② 는 따로 / B3 옛 progress (σ̄ 표지 없음) → '?'
  pg "$T/B" stage.seal=끝 "verdict=봉인 끝" W1="못 엶" W2=엶 n_near_W2=1 thick_W2=통과 main_cell_W2=thin n_flags=0
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"못 엶"},"②":{"status":"엶","v3_ready":true,"main_cell":"thin","W_sep_uma_J_m2":0.4123456}},"main_cell":{"①":null,"②":"thin"},"v3_inputs":{"①":{"status":"못 엶","ready":false},"②":{"status":"엶","ready":true,"main_cell":"thin"}}}\n' > "$T/B/out/sweep_111.json"
  (cd "$T/B/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  out=$(FAKE_Q="" RUN=$T/B main 8)
  chk B2 "W① 못 엶 · W② 엶 · 표지 0"; chk B2 "입계   W① 못 엶 (그 입계 V3 판정 못 함 · 실패 아님)"; chk B2 "       W② 근접 (σ̄ 차 ≤ 0.01) 1 · 두께 통과 · 주 셀 thin"
  nchk B2 "W① 근접"; nchk B2 "⚠"
  grep -v '^sigma_bar=' "$T/B/out/progress.txt" > "$T/B/p3" && mv "$T/B/p3" "$T/B/out/progress.txt"; out=$(FAKE_Q="" RUN=$T/B main 8); chk B3 "σ̄ 표지 ? · W① 못 엶"
  # B4 FM P1-4: 실제 드라이버 키 (① · ②) 로 보류 봉인 (v3_ready=false, main_cell=null) → 상단·상세 모두 '보류' · '두꺼운 셀이 주 셀' 절대 금지
  pg "$T/B4" stage.seal=끝 "verdict=봉인 끝" W1=엶 W2="못 엶" n_near_W1=1 thick_W1=걸림 main_cell_W1="—" n_flags=2
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"엶","v3_ready":false,"thick_promotion_blocked":true,"W_sep_uma_J_m2":0.4123456},"②":{"status":"못 엶"}},"main_cell":{"①":null,"②":null},"v3_inputs":{"①":{"status":"보류","ready":false},"②":{"status":"못 엶","ready":false}}}\n' > "$T/B4/out/sweep_111.json"
  (cd "$T/B4/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  echo "RC=0 WALL_S=100" > "$T/B4/done.txt"
  out=$(FAKE_Q="" RUN=$T/B4 main 84)
  chk B4 "W① 보류"; chk B4 "두께 걸림 → 보류"; chk B4 "주 셀 보류"
  nchk B4 "두꺼운 셀이 주 셀"; nchk B4 "주 셀 —"; nchk B4 "0.4123"
  # B4b FM P1-4: thick_W1=통과 이어도 봉인 v3_ready=false 이면 보류 (두께 통과 → 보류 · 주 셀 보류)
  pg "$T/B4b" stage.seal=끝 "verdict=봉인 끝" W1=엶 W2="못 엶" n_near_W1=1 thick_W1=통과 main_cell_W1=thin n_flags=1
  cp "$T/B4/out/sweep_111.json" "$T/B4b/out/sweep_111.json"; cp "$T/B4/out/sweep_111.json.sha256" "$T/B4b/out/sweep_111.json.sha256"
  echo "RC=0 WALL_S=100" > "$T/B4b/done.txt"
  out=$(FAKE_Q="" RUN=$T/B4b main 84)
  chk B4b "W① 보류"; chk B4b "두께 통과 → 보류"; chk B4b "주 셀 보류"; nchk B4b "주 셀 thin"
  # B5 FM P1-4: progress.txt 가 main_cell_W1=thick 이라고 해도 실제 키 봉인 JSON 이 v3_ready=false · main_cell=null 이면 봉인 JSON 우선 (보류)
  pg "$T/B5" stage.seal=끝 "verdict=봉인 끝" W1=엶 W2="못 엶" n_near_W1=1 thick_W1=걸림 main_cell_W1=thick n_flags=2
  cp "$T/B4/out/sweep_111.json" "$T/B5/out/sweep_111.json"; cp "$T/B4/out/sweep_111.json.sha256" "$T/B5/out/sweep_111.json.sha256"
  echo "RC=0 WALL_S=100" > "$T/B5/done.txt"
  out=$(FAKE_Q="" RUN=$T/B5 main 85)
  chk B5 "W① 보류"; chk B5 "주 셀 보류"; nchk B5 "두꺼운 셀이 주 셀"; nchk B5 "주 셀 thick"
  # B6 FM P1-4: main_cell=thick 이어도 봉인 W.v3_ready=false 또는 v3_ready 누락 또는 v3_inputs 충돌이면 보류 (progress.txt 대체 금지)
  pg "$T/B6" stage.seal=끝 "verdict=봉인 끝" W1=엶 W2="못 엶" n_near_W1=1 thick_W1=걸림 main_cell_W1=thick n_flags=1
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"엶","v3_ready":false}},"main_cell":{"①":"thick"},"v3_inputs":{"①":{"status":"엶","ready":true}}}\n' > "$T/B6/out/sweep_111.json"
  (cd "$T/B6/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  echo "RC=0 WALL_S=100" > "$T/B6/done.txt"
  out=$(FAKE_Q="" RUN=$T/B6 main 86)
  chk B6 "W① 보류"; chk B6 "주 셀 보류"; nchk B6 "두꺼운 셀이 주 셀"
  # B7 FM P1-4: v3_ready 누락 (미확인 준비) → 보류
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"엶"}},"main_cell":{"①":"thick"},"v3_inputs":{"①":{"status":"엶","ready":true}}}\n' > "$T/B6/out/sweep_111.json"
  (cd "$T/B6/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  out=$(FAKE_Q="" RUN=$T/B6 main 86)
  chk B7 "W① 보류"; chk B7 "주 셀 보류"; nchk B7 "두꺼운 셀이 주 셀"
  # B8 FM P1-4: W.v3_ready=true 지만 v3_inputs.status=못 엶 충돌 → 보류
  printf '{"schema":"gb_theta_uma_sweep/v2","verdict":"봉인 끝","W":{"①":{"status":"엶","v3_ready":true}},"main_cell":{"①":"thick"},"v3_inputs":{"①":{"status":"못 엶"}}}\n' > "$T/B6/out/sweep_111.json"
  (cd "$T/B6/out" && sha256sum sweep_111.json > sweep_111.json.sha256)
  out=$(FAKE_Q="" RUN=$T/B6 main 86)
  chk B8 "W① 보류"; chk B8 "주 셀 보류"; nchk B8 "두꺼운 셀이 주 셀"
  # D 봉인 JSON 이 .sha256 과 다름 → 봉인 ✗ (음성)
  echo " " >> "$T/B/out/sweep_111.json"; out=$(FAKE_Q="" RUN=$T/B main 8); chk D "⚠ 봉인 ✗"; nchk D "봉인 ✓"
  # C V1 끝 · 봉인 ✓ · 게이트 표 없음 → v1-judge 안내 / C2 게이트 표 ① 못 넘음 · ② 통과 / C3 다 통과
  mkdir -p "$T/C/out"; printf 'mode=v1-run\nstage_order=s6:V1 단일점,seal:봉인\nstage.s6=끝\nstage.seal=끝\ndone=15\ntotal=15\nprobes=2/2\nwall_s=300\nverdict=봉인 끝\n' > "$T/C/out/progress.txt"
  seal "$T/C/out/v1_uma_energies.json"; echo "RC=0 WALL_S=320" > "$T/C/done.txt"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C "══ θ UMA V1 단일점 · 잡 9"; chk C "단계   V1 단일점\[끝\] 봉인\[끝\]"; chk C "판정   V1 봉인 ✓ · 단일점 15/15"; chk C "v1-judge"
  chk C "탐침 2/2 = 주 점 기하"; nchk C "→ V1"; nchk C "0.4123"
  local csha; csha=$(cut -d' ' -f1 "$T/C/out/v1_uma_energies.json.sha256")
  echo "{\"inputs_sha256\": {\"sealed\": \"$csha\"}, \"gates\": {\"V1①\": {\"metric\": \"x\", \"value_J_m2\": 0.0612, \"threshold_J_m2\": 0.05, \"pass\": false}, \"V1②\": {\"metric\": \"y\", \"value_J_m2\": 0.0311, \"threshold_J_m2\": 0.05, \"pass\": true, \"n\": 15}}, \"V1_pass\": false}" > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C2 "V1 ① 못 넘음 · ② 통과 → V1 못 넘음"; nchk C2 "0.061"; nchk C2 "0.031"
  echo "{\"inputs_sha256\": {\"sealed\": \"$csha\"}, \"gates\": {\"V1①\": {\"pass\": true}, \"V1②\": {\"pass\": true, \"n\": 15}}, \"V1_pass\": true}" > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C3 "V1 ① 통과 · ② 통과 → V1 통과"; nchk C3 "못 넘음"
  # C4 Q9 다른 봉인을 가리키는 게이트 표 (SHA 불일치 · 누락) → 판정 미확인 (통과 금지)
  echo '{"inputs_sha256": {"sealed": "0000000000000000000000000000000000000000000000000000000000000000"}, "gates": {"V1①": {"pass": true}, "V1②": {"pass": true}}, "V1_pass": true}' > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C4 "판정 미확인"; chk C4 "SEALED_SHA_MISMATCH"; nchk C4 "V1 ① 통과"; nchk C4 "→ V1 통과"
  echo '{"gates": {"V1①": {"pass": true}, "V1②": {"pass": true}}, "V1_pass": true}' > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C4b "판정 미확인"; nchk C4b "→ V1 통과"
  # C5 Q9 들여쓰기 (pretty-print) JSON 도 compact JSON 과 동일 판정 (개별/종합 불일치 없음)
  printf '{\n  "inputs_sha256": {\n    "sealed": "%s"\n  },\n  "gates": {\n    "V1①": {\n      "value_J_m2": 0.0123,\n      "pass": true\n    },\n    "V1②": {\n      "value_J_m2": 0.0234,\n      "pass": true\n    }\n  },\n  "V1_pass": true\n}\n' "$csha" > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C5 "V1 ① 통과 · ② 통과 → V1 통과"; nchk C5 "못 넘음"; nchk C5 "0.012"; nchk C5 "0.023"
  # C6 Q9 개별·종합 불일치 및 비불리언 문자열 → 판정 미확인
  echo "{\"inputs_sha256\": {\"sealed\": \"$csha\"}, \"gates\": {\"V1①\": {\"pass\": false}, \"V1②\": {\"pass\": true}}, \"V1_pass\": true}" > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C6 "판정 미확인"; chk C6 "INCONSISTENT_VERDICT"; nchk C6 "→ V1 통과"
  echo "{\"inputs_sha256\": {\"sealed\": \"$csha\"}, \"gates\": {\"V1①\": {\"pass\": \"true\"}, \"V1②\": {\"pass\": true}}, \"V1_pass\": true}" > "$T/C/out/v1_gates.json"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C6b "판정 미확인"; chk C6b "INVALID_BOOL"; nchk C6b "→ V1 통과"
  # C7 GL R18 — ibb 꼴도 같다: 봉인 + RC 4 · STOPPED.txt → ✓ 아님 (게이트 표가 있어도)
  echo "STOP: 봉인의 체크포인트 ≠ 원장" > "$T/C/STOPPED.txt"; echo "RC=4 WALL_S=320" > "$T/C/done.txt"
  out=$(FAKE_Q="" RUN=$T/C main 9); chk C7 "판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=4 · STOPPED.txt"; nchk C7 "V1 봉인 ✓"; nchk C7 "→ V1"
  rm -f "$T/C/STOPPED.txt"; echo "RC=0 WALL_S=320" > "$T/C/done.txt"
  # C3 원복 (아래 L 검사용)
  echo "{\"inputs_sha256\": {\"sealed\": \"$csha\"}, \"gates\": {\"V1①\": {\"pass\": true}, \"V1②\": {\"pass\": true}}, \"V1_pass\": true}" > "$T/C/out/v1_gates.json"
  # E 멈춤 (STOPPED · RC 4 · 단계 멈춤 · 로그 ⛔) → 봉인 없음 (음성)
  pg "$T/E" stage.s6=멈춤 "stage=⑥ 강체" done=2; echo "STOP rc=4 · 드라이버 멈춤 (유한하지 않은 에너지 · 구조 오류) (run.log)" > "$T/E/STOPPED.txt"; echo "RC=4 WALL_S=50" > "$T/E/done.txt"
  printf '[12:00:00] 훑기 111 시작\n⛔ 멈춤: ⑥ rot_t0_i0_j0 δ 0.25: 유한하지 않은 에너지\n' > "$T/E/run.log"
  out=$(FAKE_Q="" RUN=$T/E main 10); chk E "⚠ 멈춤 STOP rc=4"; chk E "⚠ 경고 단계 멈춤: ⑥ 강체"; chk E "⚠ 로그 ⛔ 멈춤"; chk E "DRIVER_STOP"; chk E "판정   봉인 없음"; nchk E "봉인 ✓"; nchk E "rot_t0_i0_j0"
  # E2 Q9 자유 형식 예외 문구 (값 · 시험 마커 · 임의 클래스명) 는 절대 화면에 복사되지 않고 허용 상태 코드만 출력
  mkdir -p "$T/E2/out"; cp "$T/E/out/progress.txt" "$T/E2/out/"; cp "$T/E/done.txt" "$T/E2/"
  printf 'ValueError: SYNTHETIC_LEAK_MARKER_XYZ 0.987654\nCustomSecretLeakError: SECRET_PAYLOAD_999 1.234567\n' > "$T/E2/run.log"
  out=$(FAKE_Q="" RUN=$T/E2 main 10)
  chk E2 "VALUE_ERROR"; chk E2 "UNCLASSIFIED_EXCEPTION"
  nchk E2 "SYNTHETIC_LEAK_MARKER_XYZ"; nchk E2 "CustomSecretLeakError"; nchk E2 "SECRET_PAYLOAD_999"; nchk E2 "0.987"; nchk E2 "1.234"
  # F 후보 0 → 봉인 ✓ · 실패 아님 · 멈춤 아님
  pg "$T/F" stage.s6=멈춤 "verdict=후보 0"; seal "$T/F/out/sweep_111.json"; echo "RC=6 WALL_S=3" > "$T/F/done.txt"
  out=$(FAKE_Q="" RUN=$T/F main 11); chk F "판정   후보 0 (봉인 ✓)"; nchk F "⚠ 멈춤"
  # G 수렴한 상태 없음 (봉인됨) · 미수렴 경고 (음성)
  pg "$T/G" stage.s9=멈춤 "verdict=수렴한 상태 없음 — 고르지 못함" n_unconv=2; seal "$T/G/out/sweep_111.json"; echo "RC=7 WALL_S=30" > "$T/G/done.txt"
  echo "STOP rc=7 · 수렴한 상태 없음 (봉인됨 · 고르지 못함) (run.log)" > "$T/G/STOPPED.txt"
  out=$(FAKE_Q="" RUN=$T/G main 12); chk G "⚠ 경고 미수렴 이완 2"; chk G "수렴한 상태 없음 — 고르지 못함 (봉인 ✓)"; chk G "⚠ 경고 단계 멈춤: ⑨ 고르기"
  # H 진행 파일이 오래 그대로 (40 분) · 달리는 중 → 경고 (음성) / 큐에 없는데 done.txt 없음 → 경고 (음성)
  touch -d "40 minutes ago" "$T/A/out/s8/rot_t0_i0_j1/progress.json"
  out=$(FAKE_Q="gbth111 RUNNING · 경과 2:00:00 / 한도 6-00:00:00 · gpu02" RUN=$T/A main 7); chk H "⚠ 경고 진행 파일이 40 분째 그대로"
  out=$(FAKE_Q="" RUN=$T/A main 7); chk H2 "⚠ 경고 큐에 없는데 done.txt 없음"; nchk H2 "분째 그대로"
  # A2 옛 progress.txt (stage_order 없음) → stage.* 줄 순서 · 열쇠 이름으로
  grep -v '^stage_order=' "$T/A/out/progress.txt" > "$T/A/p2" && mv "$T/A/p2" "$T/A/out/progress.txt"
  out=$(FAKE_Q="gbth111 RUNNING · 경과 1:23:45 / 한도 6-00:00:00 · gpu02" RUN=$T/A main 7); chk A2 "단계   s6\[끝\] s7\[끝\] s8\[진행\] s8c\[대기\]"; chk A2 "s12\[대기\] seal\[대기\]"
  # I 폴더 없음 · J 폴더는 있는데 progress.txt 없음 (시작 전 멈춤 · STOPPED)
  out=$(FAKE_Q="gbth111 PENDING · 경과 0:00 / 한도 6-00:00:00 · (Resources)" RUN=$T/none main 13); chk I "폴더   아직 없음"
  mkdir -p "$T/J"; echo "STOP: 보이는 GPU 2 장 ≠ 1 (sbatch --gres=gpu:rtx3090:1)" > "$T/J/STOPPED.txt"; echo "RC=2 WALL_S=0" > "$T/J/done.txt"
  out=$(FAKE_Q="" RUN=$T/J main 14); chk J "드라이버 시작 전"; chk J "⚠ 멈춤 STOP: 보이는 GPU 2 장"; chk J "판정   봉인 없음 — 드라이버가 시작 전에 멈췄다"; nchk J "큐에 없는데"
  # K 홈 경로는 ~ 로 (계정 이름을 안 찍는다)
  mkdir -p "$T/home/work/ibb_jobs/gbth111_15/out"; cp "$T/A/out/progress.txt" "$T/home/work/ibb_jobs/gbth111_15/out/"
  out=$(FAKE_Q="" HOME=$T/home main 15); chk K "폴더   ~/work/ibb_jobs/gbth111_15"; nchk K "$T/home"
  # L 화면 전체에 값 꼴 숫자 (소수 셋째 자리) 없음 — 봉인 JSON · 게이트 표의 값이 새지 않는다 (음성: 일부러 넣은 0.4123456 · 0.0612)
  for d in A B B4 B5 B6 C E F G; do out=$(FAKE_Q="" RUN=$T/$d main 16); nchk "L$d" "[0-9]\.[0-9][0-9][0-9]"; done
  # ── kgy (--kgy <ID>) — tmux 줄 · run.pid 의 실행기 (/proc 인자) · 폴더 ~/work/runs/gbthv1_<ID> · 우리 GPU 몫 · 판정 줄 문턱 (드라이버 상수)
  tmux() { [ "$1" = has-session ] && [ "$2" = -t ] && [ "$3" = "=${FAKE_TMUX:-없음}" ]; }
  local KI=20261216_101500 KH=$T/kh KR KP KQ
  KR=$KH/work/runs/gbthv1_$KI; mkdir -p "$KR/out" "$T/kbin"
  printf 'sleep 60; :\n' > "$T/kbin/run_gb_theta_uma_kgy.sh"; printf 'sleep 60; :\n' > "$T/kbin/other.sh"
  bash "$T/kbin/run_gb_theta_uma_kgy.sh" --run "$KI" 2>/dev/null & KP=$!
  echo "$KP" > "$KR/run.pid"
  printf 'mode=v1-run\nstage_order=s6:V1 단일점,seal:봉인\nstage.s6=진행\nstage.seal=대기\nstage=V1 단일점\ndone=7\ntotal=15\nprobes=2/2\ncurrent=08_d03p00\ncurrent_dir=.\nwall_s=95\n' > "$KR/out/progress.txt"
  echo '{"job": "v1", "step": 7, "wall_s": 80, "state": "single_points", "at": "x"}' > "$KR/out/progress.json"
  printf '0, 5000\n0, 6100\n0, 5900\n' > "$KR/gpumem.csv"; printf 'ours, 1400\nours, 2300\nours, 2100\n' > "$KR/gpu_ours.csv"
  printf '%s\n' 'V1_TOL = 0.05                      # J/m²' 'V1_RMSE_MAX = 0.05' > "$T/drv.py"
  # KA 도는 중 — 머리 · tmux 줄 · 폴더 ~ · 단계 · 진행 · 카드/우리 GPU · 경고 없음 · Slurm 없음
  out=$(HOSTMODE=kgy HOME=$KH FAKE_TMUX=gbthv1 WATCH_DRV=$T/drv.py main "$KI")
  chk KA "══ θ V1 (kgy) · "; chk KA "tmux   gbthv1 있음 · 런 $KI · 실행기 살아 있음 (PID $KP · 경과 0:00:"
  chk KA "폴더   ~/work/runs/gbthv1_$KI"; chk KA "단계   V1 단일점\[진행\] 봉인\[대기\]"
  chk KA "진행   V1 단일점 · 7/15 · 지금 08_d03p00 · 단일점 7 (이 잡 0:01:20) · 벽시계 0:01:35"
  chk KA "GPU    카드 지금 5.8 GB · 최대 6.0 GB / 24 · 우리 지금 2.1 GB · 최대 2.2 GB"
  nchk KA "⚠"; nchk KA "Slurm"; nchk KA "판정"; nchk KA "$KH"
  # KF · KF2 · KF3 run.pid 가 살아 있지만 이 런의 실행기가 아님 (PID 재사용 · 다른 ID · 다른 스크립트) → 실행기 없음 + 끊김 경고
  sleep 60 & KQ=$!; echo "$KQ" > "$KR/run.pid"; out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); { kill "$KQ"; wait "$KQ"; } 2>/dev/null
  chk KF "· 실행기 없음"; chk KF "⚠ 경고 실행기가 없는데 done.txt 없음"; nchk KF "살아 있음"
  bash "$T/kbin/run_gb_theta_uma_kgy.sh" --run 20261216_999999 2>/dev/null & KQ=$!; echo "$KQ" > "$KR/run.pid"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); { pkill -P "$KQ"; kill "$KQ"; wait "$KQ"; } 2>/dev/null
  chk KF2 "· 실행기 없음"; nchk KF2 "살아 있음"
  bash "$T/kbin/other.sh" --run "$KI" 2>/dev/null & KQ=$!; echo "$KQ" > "$KR/run.pid"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); { pkill -P "$KQ"; kill "$KQ"; wait "$KQ"; } 2>/dev/null
  chk KF3 "· 실행기 없음"; nchk KF3 "살아 있음"
  { pkill -P "$KP"; kill "$KP"; wait "$KP"; } 2>/dev/null; echo "$KP" > "$KR/run.pid"
  # KB 끝 · 봉인 ✓ — 문턱은 드라이버 상수 · 우리 GPU 최대 · 지금 없음 · 값 없음 / KB2 드라이버 못 찾음 → ?
  printf 'mode=v1-run\nstage_order=s6:V1 단일점,seal:봉인\nstage.s6=끝\nstage.seal=끝\nstage=봉인\ndone=15\ntotal=15\nprobes=2/2\ncurrent_dir=.\nwall_s=300\nverdict=봉인 끝\n' > "$KR/out/progress.txt"
  seal "$KR/out/v1_uma_energies.json"; echo "RC=0 WALL_S=320 START=2026-12-16T10:15:00+0900 END=2026-12-16T10:20:20+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$KR/done.txt"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KB "tmux   gbthv1 없음 · 런 $KI · 실행기 없음"; chk KB "판정   V1 봉인 ✓ · 단일점 15/15 · sha256 "
  chk KB "게이트 (V1 ① |ΔW(δ 10)| ≤ 0.05 · ② RMSE 15 점 ≤ 0.05 J/m²) 는 v1-judge 로 (회수 뒤 클라우드"
  chk KB "GPU    카드 최대 6.0 GB / 24 · 우리 최대 2.2 GB"; chk KB "끝     RC=0 WALL_S=320"
  nchk KB "⚠"; nchk KB "큐에 없는데"; nchk KB "0.4123"; nchk KB "지금 5.8"; nchk KB "[0-9]\.[0-9][0-9][0-9]"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/none main "$KI"); chk KB2 "게이트 (V1 ① |ΔW(δ 10)| ≤ ? · ② RMSE 15 점 ≤ ? J/m²)"
  # KJ GL R18 — 봉인 파일은 맞는데 실행기가 거부 (봉인 체크포인트 ≠ 원장 → RC 4 · STOPPED.txt) → ✓ 아님 · 회수 신호 아님 (KJ2 RC 4 만 · KJ3 STOPPED.txt 만)
  echo "STOP: 봉인의 체크포인트 sha256 (calc.checkpoint_sha256 · calc.checkpoint) ≠ 원장 07068e9c76702ca1… — 봉인은 그대로 두고 쓰지 않는다" > "$KR/STOPPED.txt"
  echo "RC=4 WALL_S=320 START=2026-12-16T10:15:00+0900 END=2026-12-16T10:20:20+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$KR/done.txt"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KJ "판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=4 · STOPPED.txt — 쓰지 않는다 · 회수 블록을 내지 않는다"; chk KJ "⚠ 멈춤 STOP: 봉인의 체크포인트"
  nchk KJ "V1 봉인 ✓"; nchk KJ "v1-judge 로"; nchk KJ "봉인 ✗"
  rm -f "$KR/STOPPED.txt"; out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KJ2 "판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=4 — 쓰지 않는다"; nchk KJ2 "V1 봉인 ✓"
  echo "RC=0 WALL_S=320 START=2026-12-16T10:15:00+0900 END=2026-12-16T10:20:20+0900 PREFLIGHT_RC=0 DRIVER_RC=0" > "$KR/done.txt"; : > "$KR/STOPPED.txt"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KJ3 "판정   ⚠ 봉인은 있지만 실행기가 멈췄다 (RC=0 · STOPPED.txt"; nchk KJ3 "V1 봉인 ✓"
  rm -f "$KR/STOPPED.txt"; out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); chk KJ4 "판정   V1 봉인 ✓ · 단일점 15/15"; nchk KJ4 "실행기가 멈췄다"
  # KG 사용자 결정 12-17 제한 갈래 — gates.txt 의 '제한 갈래 ✓' 줄 수 · 카드 사용률 표본 (지금 · 최대) · 거부 줄은 안 셈 · 끝나면 지금 없음 / KG2 ✓ 줄 없이 거부 줄만 → 제한 갈래 줄 없음
  printf '  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 3817 / 24576 MiB · 계산 프로세스 조회 막힘 → 사용률 표본 3 개 (0 · 0 · 0 %%) (…)\n— 시작 직전 GPU 다시\n  GPU    제한 갈래 ✓ — NVIDIA GeForce RTX 3090 · 합계 3820 / 24576 MiB · 계산 프로세스 조회 막힘 → 사용률 표본 3 개 (1 · 0 · 0 %%) (…)\n' > "$KR/gates.txt"
  printf '0, 5\n0, 37\n0, 21\n' > "$KR/gpu_util.csv"; mv "$KR/gpu_ours.csv" "$KR/gpu_ours.keep"; mv "$KR/done.txt" "$KR/done.keep"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KG "GPU    카드 지금 5.8 GB · 최대 6.0 GB / 24 · 사용률 지금 21 % · 최대 37 %"; chk KG "GPU    제한 갈래 ✓ 2 번 — 계산 프로세스 조회가 막힌 기계라 카드 합계 · 사용률 표본으로"
  nchk KG "우리 지금"; nchk KG "[0-9]\.[0-9][0-9][0-9]"
  mv "$KR/done.keep" "$KR/done.txt"; out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KG1 "GPU    카드 최대 6.0 GB / 24 · 사용률 최대 37 %"; nchk KG1 "사용률 지금"; chk KG1 "GPU    제한 갈래 ✓ 2 번"
  printf '  GPU    제한 갈래 ✓ — x\n⛔ 다른 계산이 이 GPU 를 쓰고 있다 (NVIDIA GeForce RTX 3090 · 합계 3817 / 24576 MiB · 계산 프로세스 조회 막힘 → 사용률 표본 3 개 (0 · 55 · 0 %%) · 제한 갈래 문턱: 사용률 표본마다 ≤ 30 %%) — 빌 때 다시\n' > "$KR/gates.txt"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); chk KG3 "GPU    제한 갈래 ✓ 1 번"
  printf '⛔ 다른 계산이 이 GPU 를 쓰고 있다 (… 계산 프로세스 조회 막힘 → … · 제한 갈래 문턱: 사용률 표본마다 ≤ 30 %%) — 빌 때 다시\n' > "$KR/gates.txt"
  out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI"); nchk KG2 "제한 갈래 ✓"
  rm -f "$KR/gates.txt" "$KR/gpu_util.csv"; mv "$KR/gpu_ours.keep" "$KR/gpu_ours.csv"
  # KC 실행기 없음 · done.txt 없음 → 끊김 경고 (큐 문구 아님)
  rm -f "$KR/done.txt"; out=$(HOSTMODE=kgy HOME=$KH WATCH_DRV=$T/drv.py main "$KI")
  chk KC "⚠ 경고 실행기가 없는데 done.txt 없음 (끊겼을 수 있다 — 다시 내지 않는다"; nchk KC "큐에 없는데"; nchk KC "판정"
  # KD 폴더 없음 · KE 드라이버 전 멈춤 (GPU 문턱) · KI 런 ID 꼴 아님
  out=$(HOSTMODE=kgy HOME=$KH main 20261216_000000); chk KD "폴더   아직 없음 — 블록 ⑤ 가 띄우면 생긴다 (~/work/runs/gbthv1_20261216_000000"; nchk KD "$KH"
  mkdir -p "$KH/work/runs/gbthv1_20261216_000001"; echo "STOP: 검사 거부 — ⛔ 다른 계산이 이 GPU 를 쓰고 있다" > "$KH/work/runs/gbthv1_20261216_000001/STOPPED.txt"
  echo "RC=2 WALL_S=9" > "$KH/work/runs/gbthv1_20261216_000001/done.txt"
  out=$(HOSTMODE=kgy HOME=$KH main 20261216_000001)
  chk KE "드라이버 시작 전"; chk KE "⚠ 멈춤 STOP: 검사 거부 — ⛔ 다른 계산이"; chk KE "판정   봉인 없음 — 드라이버가 시작 전에 멈췄다"; nchk KE "실행기가 없는데"
  out=$(HOSTMODE=kgy HOME=$KH main ../x); chk KI "⛔ 런 ID 꼴이 아니다"; nchk KI "폴더"
  out=$(bash "$0" --kgy 2>&1); chk KI2 "⛔ 런 ID 꼴이 아니다"
  rm -rf "$T"; echo "selftest ${ok}/$((ok+bad))"; [ $bad = 0 ]
}

mutants() {  # 감시 화면 한 자리씩 깨서 selftest 가 빨간불인지 (옛 문자열은 이 파일에 꼭 한 번 · 표는 이 함수 아래 TAB 만)
  local M caught=0 tot=0 name old new n
  M=$(mktemp -d)
  while IFS=$'\t' read -r name old new; do
    [ -n "$name" ] || continue; tot=$((tot+1))
    n=$(python3 -I - "$0" "$M/w.sh" "$old" "$new" <<'PY'
import sys
s = open(sys.argv[1], encoding="utf-8").read()
code, sep, tab = s.partition("\nmutants() {")
n = code.count(sys.argv[3])
open(sys.argv[2], "w", encoding="utf-8").write(code.replace(sys.argv[3], sys.argv[4]) + sep + tab)
print(n)
PY
)
    if [ "$n" != 1 ]; then echo "  무효 (자리 $n 번)  $name"; continue; fi
    if bash "$M/w.sh" --selftest > "$M/log" 2>&1; then echo "  초록 ✗ (시험이 못 잡음)  $name"
    else caught=$((caught+1)); echo "  빨강 ✓  $name · $(grep -m1 '^FAIL' "$M/log" | cut -c1-70)"; fi
  done <<'TAB'
w01 봉인 sha256 대조 끔	[ "$(cut -d' ' -f1 "$1.sha256")" = "$(sha256sum "$1" | cut -d' ' -f1)" ]	true
w02 단계 멈춤 경고 끔	[ "$st" = 멈춤 ] && stall="$stall $lab"	:
w03 미수렴 경고 끔	[ "$nu" != 0 ] && echo	[ "$nu" = x ] && echo
w04 진행 파일 10 분 → 1000 분	-gt 600 ]; then	-gt 60000 ]; then
w05 GPU 최대 = 마지막 줄	if (v > m) m = v } END { printf "%.1f"	m = v } END { printf "%.1f"
w06 두께 걸림을 통과로	if [ "$mc" = thick ]; then th="두께 걸림 → 두꺼운 셀이 주 셀 (실패 아님)"	if [ "$mc" = thick ]; then th="두께 통과"
w21 FJ P1-8 봉인 JSON 보류 상태 무시	if [ "$held" = 1 ] || [ "$st" = 보류 ] || [ "$mc" = "—" ] || [ -z "$mc" ]; then	if false; then
w22 FJ P1-8 봉인 JSON v3_ready=false 판독 끔	w_ready_ok = isinstance(w_obj, dict) and w_obj.get("v3_ready") is True and w_obj.get("thick_promotion_blocked") is not True	w_ready_ok = True
w23 FM P1-4 실제 키 ①/② 대신 구형 긴 키 사용	GBS = {"1": "①", "2": "②"}	GBS = {"1": "① 셀 가운데", "2": "② 셀 경계"}
w24 FM P1-4 v3_inputs 준비/충돌 검사 끔	v3_ready_ok = isinstance(v3_obj, dict) and v3_obj.get("ready") is True and v3_st == "엶"	v3_ready_ok = True
w25 FM P1-4 누락/충돌 시 progress.txt 로 대체	                [ -n "$sst" ] && st="$sst"; mc="$smc";;	                st=$(kv "W$1"); mc=$(kv "main_cell_W$1"); held=0;;
w13 못 엶을 근접 줄로	"못 엶") echo "못 엶 (그 입계 V3 판정 못 함 · 실패 아님)";;	"못 엶") echo "근접 ?";;
w14 σ̄ 표지 빠짐	 · σ̄ 표지 $(kd sigma_bar ?)
w15 ④ 기록을 뺌으로	· ④ 기록 $(kd n_eq4	· ④ 로 뺌 $(kd n_eq4
w16 W② 줄이 W1 열쇠	echo "       W② $(wline 2)"	echo "       W② $(wline 1)"
w07 V1 게이트 통과 판독 느슨하게	w = lambda b: "통과" if b else "못 넘음"	w = lambda b: "통과"
w17 Q9 V1 게이트 표 봉인 SHA 대조 끔	if not isinstance(sealed_ref, str) or sealed_ref != sys.argv[2]:	if False:
w18 Q9 V1 게이트 표 개별/종합 정합성 검사 끔	if vp != (g1 and g2):	if False:
w19 Q9 V1 게이트 표 strict bool 검사 끔	if not (isinstance(g1, bool) and isinstance(g2, bool) and isinstance(vp, bool)):	if False:
w20 Q9 로그 자유 형식 예외 원문 그대로 출력	out.append(f"⚠ 로그 [{code}] 예외 기록됨 (상세는 run.log)")	out.append(f"⚠ 로그 {s}")
w08 홈 경로를 그대로	echo "폴더   ~${R#$HOME}"	echo "폴더   $R"
w09 큐에 없는데 done.txt 없음 경고 끔	[ $alive = 0 ] && [ -z "$q" ]	false
w10 멈춤 줄 끔	[ -s STOPPED.txt ] && echo "⚠ 멈춤	[ -s STOPPED.x ] && echo "⚠ 멈춤
w11 끝난 잡에도 진행 줄	if [ ! -s done.txt ]; then	if true; then
w12 V1 과 훑기 판정 바꿈	if [ "$mode" = v1-run ]; then	if [ "$mode" = sweep ]; then
w26 kgy 실행기 판독이 ID 를 안 봄	[ "${a[2]:-}" = --run ] && [ "${a[3]:-}" = "$2" ]	[ "${a[2]:-}" = --run ]
w27 kgy 실행기 판독이 스크립트 이름을 안 봄	case ${a[1]:-} in */run_gb_theta_uma_kgy.sh) ;; *) return 1;; esac	:
w28 kgy 끊김 경고 끔	|| [ $alive = 1 ] ||	|| true ||
w29 kgy 판정 문턱을 못 읽음	s/^$1 *= *([0-9.]+).*/\1/p	s/^$1 *= *([0-9.]+).*/?/p
w30 kgy 우리 GPU 몫 빠짐	if [ -s gpu_ours.csv ]; then	if false; then
w31 kgy 머리가 ibb 꼴	echo "══ θ V1 (kgy) · $(date	echo "══ θ UMA V1 · $(date
w32 kgy 폴더 기본 경로 틀림	R=${RUN:-$HOME/work/runs/gbthv1_$J}	R=${RUN:-$HOME/work/runs/$J}
w33 kgy tmux 세션 앞자리 맞춤 (= 빠짐)	has-session -t =gbthv1	has-session -t gbthv1
w34 kgy 런 ID 꼴 검사 끔	[[ $J =~ ^[0-9]{8}_[0-9]{6}$ ]] ||	true ||
w35 kgy 판정 줄이 ibb 문구	[ "$HOSTMODE" = kgy ] && g=	[ "$HOSTMODE" = xx ] && g=
w36 kgy 실행기 살아 있어도 없음	runner_alive "$rp" "$J" && alive=1	runner_alive "$rp" "$J" && alive=0
w37 GL R18 STOPPED.txt 가 있어도 V1 봉인 ✓	if [ ! -e STOPPED.txt ] && grep -q '^RC=0 ' done.txt && sealed_ok "$sj"; then	if grep -q '^RC=0 ' done.txt && sealed_ok "$sj"; then
w38 GL R18 done.txt RC ≠ 0 이어도 V1 봉인 ✓	if [ ! -e STOPPED.txt ] && grep -q '^RC=0 ' done.txt && sealed_ok "$sj"; then	if [ ! -e STOPPED.txt ] && sealed_ok "$sj"; then
w39 GL R18 거부된 봉인 줄 대신 봉인 ✗ 줄	elif [ -s "$sj" ] && { [ -e STOPPED.txt ] || ! grep -q '^RC=0 ' done.txt; }; then	elif false; then
w40 결정 12-17 제한 갈래 줄 끔	[ "$nr" -gt 0 ] && echo "GPU    제한 갈래 ✓	[ "$nr" -gt 999 ] && echo "GPU    제한 갈래 ✓
w41 결정 12-17 제한 갈래 거부 줄도 셈	grep -ac '^  GPU    제한 갈래 ✓ — ' gates.txt	grep -ac '제한 갈래' gates.txt
w42 결정 12-17 카드 사용률 표본 안 찍음	if [ -s gpu_util.csv ]; then	if false; then
w43 결정 12-17 사용률 최대 = 마지막	'{ v = $2 + 0; if (v > m) m = v } END { printf "%d", m }'	'{ m = $2 + 0 } END { printf "%d", m }'
TAB
  rm -rf "$M"; echo "$([ $caught = $tot ] && echo ✅ || echo ⛔) 돌연변이 $caught/$tot 잡음"; [ $caught = $tot ]
}

case ${1:-} in
  --selftest) selftest;;
  --mutants) mutants;;
  --kgy) HOSTMODE=kgy; main "${2:-}";;
  ''|-h|--help) sed -n '2,15p' "$0";;
  *) main "$1";;
esac
