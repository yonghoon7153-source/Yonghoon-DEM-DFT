#!/usr/bin/env bash
# =============================================================================
# agc_li_queue_gabia.sh — W_ad Ag–C|Li U 단계 (UMA + D3 · 모든 쌍 · 모든 위치) 를 gabia 에서 **한 번에 하나씩**
#                         (B 자리 2 단계 GPU pw.x 옆 공존 · 2026-12-01)
#
# 근거 결정: D-2026-12-01-gabia-uma-coexist-bsite-wad-u (공존 예외) + D-2026-12-01-wad-agc-li-interfaces-prereg · -amend3
#   (사전등록 · 개정 3) — 원장 (이 repo) 에서 셋 다 active 가 아니면 시작하지 않는다.
#   잡 = tools/wad/agc_li.py 의 --next_jobs (준비된 잡 하나 · 파생 잡은 그 도구가 만든다) → --run_job (UMA + D3 · 원자료는 파일에만).
#
# 쓰는 법
#   bash tools/wad/agc_li_queue_gabia.sh --selftest        # 가짜 nvidia-smi · tmux · pw.x · 도구 — 음성 포함
#   bash tools/wad/agc_li_queue_gabia.sh --mutate          # 가드마다 끄고 (sed) 그 시험이 빨개지는지 (빠른 변이 시험)
#   DRY_RUN=1 bash tools/wad/agc_li_queue_gabia.sh         # 결정 · B 자리 생존 · 감시 파일 · 다음 잡 · GPU/host 만 본다
#   bash tools/wad/agc_li_queue_gabia.sh                   # tmux wad_u 안에서 — 끝까지 · 멈추면 종료 코드 · $RUN/queue_STOPPED.txt
#
# 왜 형제 파일인가 (glass_main_queue_gabia.sh 를 넓히지 않은 까닭): 그 러너는 li2s 유리 MD 전용 (120 원자 구조 값 게이트 · run_meta ·
#   dt 대조 · msd.json 완료 · 시드 큐) 이고 li2s 트랙은 닫혔다 (2026-11-16). 이 큐는 잡 모형이 다르다 (이질 잡 목록 · raw_result 완료 ·
#   도구가 파생 잡을 만든다 · B 자리 잡이 끝나면 멈춤). 넓히면 봉인된 li2s 러너의 selftest 경로를 건드린다. 가드 함수 (gpu_total ·
#   tree_pids · gpu_tree · host_mib · kill_tree · decision_state_of · 감시 파일 오프셋) 는 그 파일에서 그대로 옮겼다 (같은 판정 · 같은 종료 뜻).
#
# 가드 (결정 문구 ①–⑥ · SAMPLE 초마다 — ⚠ 확률적 보호: 표본 간격보다 빠른 VRAM 급등은 못 막는다)
#   ① 시작 = GPU 합계 ≤ START_MAX (38,000 MiB) 그리고 host MemAvailable ≥ HOST_START (12,288 MiB) — 아니면 기다린다
#   ② GPU 합계 > TOTALCAP (45,500 MiB)                 → 우리 UMA 만 kill
#   ③ 우리 UMA (PID 트리) > OURCAP (6,000 MiB)          → kill (+ 잡 안에서 --vram_cap_mib 6000 · torch 상한)
#   ④ host MemAvailable < HOSTFLOOR (8,192 MiB)        → kill
#   ⑤ B 자리 작업방 (BSITE_DIR) 의 *.out 에 우리 시작 뒤 새로 GPU 메모리 오류 → kill 하고 예외를 닫는다
#   ⑥ ②–⑤ 가 한 번이라도 걸리면 큐를 멈추고 $RUN/queue_STOPPED.txt 에 이유를 남긴다 (자동 재시작 없음)
#   ⑦ B 자리 잡이 끝나면 (tmux BSITE_TMUX 없음 · BSITE_DIR 아래 pw.x 없음) 예외 소멸 — 새 잡을 띄우지 않는다 (도는 잡은 끝까지)
#   잡 안 (agc_li.py --run_job) 에도 같은 문턱 둘 (시작 38,000 · 합계 45,500 감시 = 이 프로세스만 종료 3) 과 torch 상한이 걸린다.
#
# 종료 코드: 0 U 단계 끝 (준비된 잡 없음) · 2 가드 ②③④ 또는 잡 안 감시 (예외 닫힘) · 3 우리 UMA CUDA OOM (예외 닫힘)
#            · 4 잡 실패 MAX_CRASH 번 (큐 멈춤) · 5 가드 ⑤ B 자리 GPU 메모리 오류 (예외 닫힘) · 6 결정 비활성 · 7 도구 sha 불일치
#            · 10 이미 실행 중 (flock) · 14 B 자리 작업방에 *.out 이 없다 (가드 ⑤ 가 말없이 무력해진다) · 15 B 자리 잡 끝 (예외 소멸)
#            · 16 next_jobs 거부 (모형 · 파생 규칙이 멈춤 — 사용자 결정) 또는 같은 잡이 끝난 뒤 다시 나옴
#
# 이 러너가 **못 하는 것**
#   · 표본 간격 (2 s) 보다 빠른 VRAM 급등을 막지 못한다 — B 자리 pw.x 가 스스로 OOM 날 수 있다 (그때 ⑤ 가 예외를 닫는다).
#   · B 자리 잡을 멈추거나 늦추지 않는다 (SM 을 나눠 쓰니 그쪽 반복이 느려질 수 있다).
#   · 값을 보지 않는다 — W · 에너지는 잡 원자료 파일에만 있고 이 러너는 진행 (잡 id · 벽시계 · GPU/host) 만 찍는다.
#   · S0 (DFT bulk EOS) 를 돌리지 않는다 — 그건 kgy (결정: gabia 에 GPU pw.x 둘을 만들지 않는다).
# =============================================================================
set -u

REPO=${REPO:-$(cd "$(dirname "$(realpath "$0")")/../.." 2>/dev/null && pwd)}
RUN=${RUN:-/data/work/runs/wad_agc_li_u_2026_12_01}
PY=${PY:-/data/apps/miniforge3/envs/uma/bin/python}
TOOL=${TOOL:-$REPO/tools/wad/agc_li.py}
TOOL_SHA16=${TOOL_SHA16:-}
EXCEPTION_ID=${EXCEPTION_ID:-D-2026-12-01-gabia-uma-coexist-bsite-wad-u}
CARD_DECISIONS=${CARD_DECISIONS:-"D-2026-12-01-wad-agc-li-interfaces-prereg D-2026-12-01-wad-agc-li-interfaces-amend3"}
BSITE_DIR=${BSITE_DIR:-/data/work/runs/b2o3_site_dft_2026_11_23}
BSITE_TMUX=${BSITE_TMUX:-bsite_s2}
START_MAX=${START_MAX:-38000}; HOST_START=${HOST_START:-12288}; TOTALCAP=${TOTALCAP:-45500}; OURCAP=${OURCAP:-6000}; HOSTFLOOR=${HOSTFLOOR:-8192}
SAMPLE=${SAMPLE:-2}; POLL=${POLL:-30}; WARM=${WARM:-0}; KILL_GRACE=${KILL_GRACE:-10}; MAX_CRASH=${MAX_CRASH:-3}; PROGRESS_S=${PROGRESS_S:-60}

ts(){ date '+%F %T'; }
say(){ echo "[$(ts)] $*"; }
note(){ mkdir -p "$RUN"; printf '[%s] %s\n' "$(ts)" "$*" >> "$RUN/queue_STOPPED.txt"; say "$*"; }
# ── 가드 함수 (glass_main_queue_gabia.sh 에서 그대로) ──
gpu_total(){ nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 0 2>/dev/null | head -1 | tr -d ' '; }
tree_pids(){ echo "$1"; local c; for c in $(pgrep -P "$1" 2>/dev/null); do tree_pids "$c"; done; }
gpu_tree(){ local apps s=0 p v; apps=$(nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader,nounits 2>/dev/null)
  for p in $(tree_pids "$1"); do v=$(echo "$apps" | awk -F', *' -v p="$p" '$1==p{s+=$2} END{print s+0}'); s=$((s+v)); done; echo "$s"; }
host_mib(){ [ -n "${FAKE_HOST_MIB_FILE:-}" ] && { cat "$FAKE_HOST_MIB_FILE"; return; }   # selftest 전용 훅
  awk '/MemAvailable/{printf "%d", $2/1024}' /proc/meminfo; }
kill_tree(){ local ps i=0; ps=$(tree_pids "$1"); kill -TERM $ps 2>/dev/null
  while [ "$i" -lt "$KILL_GRACE" ]; do kill -0 "$1" 2>/dev/null || break; sleep 1; i=$((i+1)); done
  kill -KILL $ps 2>/dev/null; return 0; }
decision_state_of(){ python3 - "$REPO/db/governance/decisions.json" "$1" <<'PY'
import json, sys
try:
    D = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(0)
L = D["decisions"] if isinstance(D, dict) else D
x = [e for e in L if e.get("id") == sys.argv[2]]
print(x[0].get("decision_state", "") if x else "")
PY
}
decisions_active(){ local d s; for d in "$EXCEPTION_ID" $CARD_DECISIONS; do s=$(decision_state_of "$d")
    [ "$s" = active ] || { echo "$d=${s:-없음}"; return 1; }; done; return 0; }   # MUT:dec
# ⑦ B 자리 생존 — tmux 세션 또는 BSITE_DIR 아래에서 도는 pw.x (comm 정확히 pw.x · cwd 로 가린다 — 이름으로 남의 잡을 잡지 않는다)
bsite_alive(){ tmux has-session -t "=$BSITE_TMUX" 2>/dev/null && return 0         # MUT:alive · "=" = 정확한 이름 (12-02 앞글자 일치 결함 — bsite_s2 로 bsite_s2… 를 잡지 않는다)
  local x; for x in $(pgrep -x pw.x 2>/dev/null); do case "$(readlink "/proc/$x/cwd" 2>/dev/null)" in "$BSITE_DIR"|"$BSITE_DIR"/*) return 0;; esac; done
  return 1; }
# ⑤ B 자리 작업방 *.out — 파일별 오프셋 (우리 잡 시작 뒤 새로 쓰인 부분만 · 시작 뒤 새로 생긴 파일은 처음부터)
EL_F=""; declare -A EL_OFFS=()
el_files(){ find "$BSITE_DIR" -maxdepth 3 -type f -name '*.out' 2>/dev/null | sort; }
el_mark(){ EL_OFFS=(); local f; while IFS= read -r f; do [ -n "$f" ] && EL_OFFS["$f"]=$(stat -c %s "$f"); done < <(el_files); return 0; }
el_gpu_error(){ local f o
  while IFS= read -r f; do [ -n "$f" ] || continue; o=${EL_OFFS["$f"]:-0}
    if grep -aqiE "out of memory|ALLOC_FAILED|cudaErrorMemoryAllocation" < <(tail -c +$((o + 1)) "$f" 2>/dev/null); then EL_F=$f; return 0; fi   # MUT:g5
  done < <(el_files); return 1; }
versions(){ "$PY" -c "import torch, ase; import fairchem.core as f; print('torch', torch.__version__, '· fairchem', getattr(f, '__version__', '?'), '· ase', ase.__version__)" 2>/dev/null | tail -1; }

# ── selftest (음성 포함 · SELFTEST_ONLY="태그 …" 면 그 묶음만 — 변이 시험이 쓴다) ──────────────────────────
if [ "${1:-}" = "--selftest" ]; then
  T=$(mktemp -d); f=0; nchk=0; SELF=$(realpath "$0"); ONLY=${SELFTEST_ONLY:-}
  on(){ [ -z "$ONLY" ] && return 0; local w; for w in $ONLY; do [ "$w" = "$1" ] && return 0; done; return 1; }
  ck(){ nchk=$((nchk+1)); if [ "$2" = "$3" ]; then echo "  ✔ $1"; else echo "  ✘ $1 — 기대 [$3] · 실제 [$2]"; f=1; fi; }
  mkdir -p "$T/bin" "$T/repo/db/governance" "$T/bsite/relax_dft/r1" "$T/run"
  echo 30000 > "$T/base"; : > "$T/apps"; echo 50000 > "$T/host"; : > "$T/bsite/relax_dft/r1/scf.out"; touch "$T/tmux_alive"
  cat > "$T/bin/nvidia-smi" <<EOF
#!/bin/bash
live(){ while IFS= read -r l; do p=\${l%%,*}; [ -n "\$p" ] && kill -0 "\$p" 2>/dev/null && echo "\$l"; done < "$T/apps"; }
case "\$*" in
  *query-gpu=memory.used*) echo \$(( \$(cat "$T/base") + \$(live | awk -F', *' '{s+=\$2} END{print s+0}') ));;
  *query-compute-apps*) live;;
esac
EOF
  cat > "$T/bin/tmux" <<EOF
#!/bin/bash
# 가짜 tmux (has-session -t 만) — 진짜 tmux 처럼 '=이름' 은 정확히 · 아니면 정확히 → 앞글자 순으로 찾는다 (12-02 앞글자 일치 결함을 재려고)
# 세션 목록 = $T/tmux_sessions 줄마다 + ($T/tmux_alive 가 있으면) bsite_test
[ "\$1" = has-session ] || exit 1
t=\$3; L=\$( { cat "$T/tmux_sessions" 2>/dev/null; [ -e "$T/tmux_alive" ] && echo bsite_test; } )
case "\$t" in =*) printf '%s\n' "\$L" | grep -qxF -- "\${t#=}";; *) printf '%s\n' "\$L" | grep -qxF -- "\$t" || printf '%s\n' "\$L" | grep -q -- "^\$t";; esac
EOF
  chmod +x "$T/bin/nvidia-smi" "$T/bin/tmux"
  # 가짜 도구 — next_jobs 는 fake_queue 에서 아직 안 끝난 첫 잡 · run_job 은 FAKE_* 에 따라
  cat > "$T/tool.py" <<'EOF'
import json, os, sys, time
a = sys.argv[1:]; E = os.environ
if a[0] == "--next_jobs":
    run = a[1]
    if E.get("FAKE_NEXT_RC"):
        print("⛔ 모형 거부 (시험)"); sys.exit(int(E["FAKE_NEXT_RC"]))
    for jid in open(os.path.join(run, "fake_queue")).read().split():
        d = os.path.join(run, "jobs", jid)
        if E.get("FAKE_REOFFER") or not (os.path.exists(os.path.join(d, "raw_result.json")) or os.path.exists(os.path.join(d, "failed.json"))):
            print(jid); break
    sys.exit(0)
if a[0] == "--status":
    print("P1: 끝 1/2 · 실패 0"); sys.exit(0)
if a[0] == "--run_job":
    run, jid = a[1], a[2]; d = os.path.join(run, "jobs", jid); os.makedirs(d, exist_ok=True)
    with open(E["FAKE_APPS"], "a") as fh: fh.write(f"{os.getpid()}, {E.get('FAKE_OURS', '2000')}\n")
    beh = E.get("FAKE_BEH_" + jid, E.get("FAKE_BEH", "ok"))
    if beh == "gate4" and not os.path.exists(os.path.join(d, ".g4")):
        open(os.path.join(d, ".g4"), "w").write("1"); print("⛔ 시작 문턱"); sys.exit(4)
    time.sleep(float(E.get("FAKE_SLEEP", "1")))
    if beh == "oom":
        print("torch.OutOfMemoryError: CUDA out of memory. Tried to allocate 2.00 GiB"); sys.exit(1)
    if beh == "crash":
        print("RuntimeError: 시험 실패"); sys.exit(1)
    if beh == "watchdog":
        json.dump({"killed_by": "gpu_watchdog"}, open(os.path.join(d, "gpu_guard.json"), "w")); sys.exit(3)
    json.dump({"job": jid, "kind": "relax"}, open(os.path.join(d, "raw_result.json"), "w")); print(f"■ {jid} 끝"); sys.exit(0)
EOF
  printf '%s' '{"decisions":[{"id":"D-EX","decision_state":"active"},{"id":"D-C1","decision_state":"active"},{"id":"D-C2","decision_state":"active"},{"id":"D-PROP","decision_state":"proposed"}]}' \
    > "$T/repo/db/governance/decisions.json"
  newrun(){ rm -rf "$T/run"; mkdir -p "$T/run"; echo "$1" > "$T/run/fake_queue"; : > "$T/apps"; echo 30000 > "$T/base"; echo 50000 > "$T/host"; touch "$T/tmux_alive"; rm -f "$T/tmux_sessions"; }
  run(){ ( timeout 120 env RUN="$T/run" PY=python3 TOOL="$T/tool.py" REPO="$T/repo" EXCEPTION_ID=D-EX CARD_DECISIONS="D-C1 D-C2" \
      BSITE_DIR="$T/bsite" BSITE_TMUX=bsite_test SAMPLE=0.2 POLL=0.5 WARM=0 KILL_GRACE=2 FAKE_APPS="$T/apps" FAKE_HOST_MIB_FILE="$T/host" \
      PATH="$T/bin:$PATH" "$@" bash "$SELF" > "$T/out" 2>&1 ); echo $?; }
  started(){ local i=0; while [ ! -s "$T/apps" ] && [ "$i" -lt 300 ]; do sleep 0.1; i=$((i+1)); done; }
  if on pos; then
    newrun "j1 j2"
    ck "양성: 두 잡 끝까지 → 0 (U 단계 끝)"                 "$(run)" 0
    ck "양성: 원자료 둘 · 장부 두 줄 done=1"                 "$(ls "$T"/run/jobs/j*/raw_result.json | wc -l)/$(awk -F'\t' 'NR>1 && $3==1' "$T/run/queue_coexist.tsv" | wc -l)" 2/2
    ck "양성: 큐 로그에 '끝' 줄 · 값 (eV · J/m²) 없음"          "$(grep -c '■ U 단계 잡 끝' "$T/out")/$(grep -cE 'eV|J/m' "$T/out")" 1/0
    ck "이어 돌리기: 끝난 잡은 안 띄운다 (다시 0 · 새 줄 0)"    "$(run)/$(awk -F'\t' 'NR>1' "$T/run/queue_coexist.tsv" | wc -l)" 0/2
  fi
  if on dec; then
    newrun "j1"
    ck "⛔음성 예외 결정이 proposed → 6"                        "$(run EXCEPTION_ID=D-PROP)" 6
    ck "⛔음성 예외 결정이 원장에 없음 → 6"                      "$(run EXCEPTION_ID=D-NONE)" 6
    ck "⛔음성 카드 결정 하나가 proposed → 6"                    "$(run CARD_DECISIONS='D-C1 D-PROP')" 6
    ck "⛔음성 결정 비활성이면 잡을 안 띄운다"                    "$(ls "$T"/run/jobs 2>/dev/null | wc -l)" 0
    ck "⛔음성 도구 sha16 다름 → 7"                             "$(run TOOL_SHA16=0000000000000000)" 7
  fi
  if on alive; then
    newrun "j1"; rm -f "$T/tmux_alive"
    ck "⛔음성 B 자리 잡이 이미 끝 (tmux 없음 · pw.x 없음) → 15 · 안 띄움" "$(run)/$(ls "$T"/run/jobs 2>/dev/null | wc -l)" 15/0
    ck "B 자리 끝 → queue_STOPPED.txt 에 이유"                  "$(grep -c '예외 소멸' "$T/run/queue_STOPPED.txt" 2>/dev/null)" 1
    newrun "j1"; rm -f "$T/tmux_alive"; echo bsite_test_other > "$T/tmux_sessions"
    ck "⛔음성 이름 앞글자만 같은 세션 (bsite_test_other) 은 B 자리가 아니다 → 15 · 안 띄움" "$(run)/$(ls "$T"/run/jobs 2>/dev/null | wc -l)" 15/0
    newrun "j1"; rm -f "$T/tmux_alive"; echo bsite_test > "$T/tmux_sessions"
    ck "정확한 이름의 B 자리 세션 (목록에서) 은 살아 있다 → 0"            "$(run FAKE_SLEEP=0.5)" 0
    newrun "j1"; rm -f "$T/tmux_alive"; cp /bin/sleep "$T/bin/pw.x"
    ( cd "$T/bsite/relax_dft/r1" && exec "$T/bin/pw.x" 30 ) & PW=$!
    ck "B 자리 tmux 없어도 그 작업방의 pw.x 가 살아 있으면 돈다 → 0" "$(run FAKE_SLEEP=0.5)" 0
    kill "$PW" 2>/dev/null; wait "$PW" 2>/dev/null
    newrun "j1 j2"; touch "$T/tmux_alive"
    ( started; sleep 0.3; rm -f "$T/tmux_alive" ) &
    ck "⛔음성 B 자리가 잡 도중 끝남 → 그 잡은 끝까지 · 다음 잡 안 띄움 → 15" "$(run FAKE_SLEEP=2)/$(ls "$T"/run/jobs | tr '\n' ' ')" "15/j1 "
    wait
  fi
  if on g2; then
    newrun "j1 j2"
    ( started; echo 44000 > "$T/base" ) &
    ck "⛔음성 가드② 합계 46,000 > 45,500 → 2"                   "$(run FAKE_SLEEP=20)" 2
    wait
    ck "⛔음성 가드② 뒤 다음 잡 안 띄움 · 기록 남김"              "$(ls "$T"/run/jobs | tr '\n' ' ')/$(grep -c '가드 발동: ②' "$T/run/queue_STOPPED.txt")" "j1 /1"
  fi
  if on g3; then
    newrun "j1"
    ck "⛔음성 가드③ 우리 7,000 > 6,000 MiB → 2"                 "$(run FAKE_OURS=7000 FAKE_SLEEP=20)" 2
    newrun "j1"
    ck "가드③: 우리 5,500 ≤ 6,000 이면 끝까지 → 0"               "$(run FAKE_OURS=5500 FAKE_SLEEP=1)" 0
  fi
  if on g4; then
    newrun "j1"
    ( started; echo 7000 > "$T/host" ) &
    ck "⛔음성 가드④ host 7,000 < 8,192 MiB → 2"                 "$(run FAKE_SLEEP=20)" 2
    wait
  fi
  if on g5; then
    newrun "j1"; printf 'old: out of memory (지난 일)\n' > "$T/bsite/relax_dft/r1/scf.out"
    ck "가드⑤: 우리 시작 전 옛 오류로는 안 뜬다 → 0"              "$(run FAKE_SLEEP=1)" 0
    newrun "j1"
    ( started; sleep 0.3; printf '     0: ALLOCATE: 1 bytes requested; status = 2(out of memory)\n' >> "$T/bsite/relax_dft/r1/scf.out" ) &
    ck "⛔음성 가드⑤ B 자리 새 출력에 OOM → 5"                    "$(run FAKE_SLEEP=20)" 5
    wait
    newrun "j1"; mkdir -p "$T/bsite/relax_dft/r2"
    ( started; sleep 0.3; printf 'cudaErrorMemoryAllocation\n' > "$T/bsite/relax_dft/r2/scf.out" ) &
    ck "⛔음성 가드⑤ 시작 뒤 새로 생긴 *.out (다음 이완) 의 OOM → 5" "$(run FAKE_SLEEP=20)" 5
    wait; rm -rf "$T/bsite/relax_dft/r2"
    newrun "j1"; mkdir -p "$T/bsite_empty"
    ck "⛔음성 B 자리 작업방에 *.out 없음 → 14 (가드⑤ 무력 방지)"   "$(run BSITE_DIR="$T/bsite_empty")" 14
  fi
  if on start; then
    newrun "j1"; echo 39000 > "$T/base"
    ( i=0; while ! grep -q '대기 — GPU' "$T/out" 2>/dev/null && [ "$i" -lt 300 ]; do sleep 0.1; i=$((i+1)); done; echo 30000 > "$T/base" ) &
    ck "시작 문턱: 합계 39,000 > 38,000 이면 기다렸다 → 내려가면 띄움 → 0" "$(run FAKE_SLEEP=0.5)" 0
    ck "시작 문턱: '대기' 를 남겼다"                              "$(grep -c '대기 — GPU' "$T/out" | awk '{print ($1>0)}')" 1
    wait
    newrun "j1"; echo 39000 > "$T/base"
    ck "⛔음성 시작 문턱: 합계가 안 내려가면 안 띄운다 (timeout · 잡 0)" "$( ( timeout 4 env RUN="$T/run" PY=python3 TOOL="$T/tool.py" REPO="$T/repo" EXCEPTION_ID=D-EX CARD_DECISIONS="D-C1 D-C2" \
        BSITE_DIR="$T/bsite" BSITE_TMUX=bsite_test SAMPLE=0.2 POLL=0.5 FAKE_APPS="$T/apps" FAKE_HOST_MIB_FILE="$T/host" PATH="$T/bin:$PATH" bash "$SELF" > "$T/out" 2>&1 ); ls "$T"/run/jobs 2>/dev/null | wc -l)" 0
  fi
  if on hoststart; then
    newrun "j1"; echo 12000 > "$T/host"
    ck "⛔음성 시작 문턱: host 12,000 < 12,288 이면 안 띄운다 (timeout · 잡 0)" "$( ( timeout 4 env RUN="$T/run" PY=python3 TOOL="$T/tool.py" REPO="$T/repo" EXCEPTION_ID=D-EX CARD_DECISIONS="D-C1 D-C2" \
        BSITE_DIR="$T/bsite" BSITE_TMUX=bsite_test SAMPLE=0.2 POLL=0.5 FAKE_APPS="$T/apps" FAKE_HOST_MIB_FILE="$T/host" PATH="$T/bin:$PATH" bash "$SELF" > "$T/out" 2>&1 ); ls "$T"/run/jobs 2>/dev/null | wc -l)" 0
  fi
  if on misc; then
    newrun "j1"
    ck "⛔음성 우리 CUDA OOM → 3"                                 "$(run FAKE_BEH=oom)" 3
    newrun "j1"
    ck "⛔음성 잡 안 감시 (gpu_guard.json · 종료 3) → 2 (예외 닫힘)" "$(run FAKE_BEH=watchdog)" 2
    newrun "j1 j2"
    ck "잡 실패 → failed.json · 다음 잡 이어 감 → 0"              "$(run FAKE_BEH_j1=crash)/$(ls "$T/run/jobs/j1/failed.json" 2>/dev/null | wc -l)/$(ls "$T/run/jobs/j2/raw_result.json" 2>/dev/null | wc -l)" 0/1/1
    newrun "j1 j2 j3"
    ck "⛔음성 잡 실패 MAX_CRASH (2) 번 → 4"                       "$(run FAKE_BEH=crash MAX_CRASH=2)" 4
    newrun "j1"
    ck "잡 안 시작 문턱 (종료 4) 은 실패로 안 센다 · 다시 띄움 → 0" "$(run FAKE_BEH=gate4)/$(ls "$T/run/jobs/j1/raw_result.json" 2>/dev/null | wc -l)" 0/1
    newrun "j1"
    ck "⛔음성 next_jobs 거부 → 16"                               "$(run FAKE_NEXT_RC=2)" 16
    newrun "j1"
    ck "⛔음성 끝난 잡이 다시 나옴 → 16 (같은 잡 두 번 안 돈다)"      "$(run FAKE_REOFFER=1)" 16
    newrun "j1"; ( flock -x 9; sleep 4 ) 9>"$T/run/.queue.lock" & sleep 0.5
    ck "⛔음성 큐가 이미 돈다 (lock) → 10"                         "$(run)" 10
    wait
    newrun "j1"
    ck "DRY_RUN 은 띄우지 않는다 (0 · 잡 폴더 0)"                  "$(run DRY_RUN=1)/$(ls "$T"/run/jobs 2>/dev/null | wc -l)" 0/0
  fi
  rm -rf "$T"; [ "$f" = 0 ] && echo "selftest ✅ ($nchk 검사)" || echo "selftest ⛔"; exit "$f"
fi

# ── 변이 시험 — 가드를 하나씩 끄고 그 묶음 selftest 가 빨개지는지 ─────────────────────────────────
if [ "${1:-}" = "--mutate" ]; then
  SELF=$(realpath "$0"); D=$(mktemp -d); red=0; tot=0
  mut(){ local name="$1" tag="$2" expr="$3" c="$D/m_$1.sh"
    sed -e "$expr" "$SELF" > "$c"
    if cmp -s "$c" "$SELF"; then echo "  ⚠ $name: 변이가 안 걸렸다 (sed 식 확인)"; tot=$((tot+1)); return; fi
    tot=$((tot+1))
    if SELFTEST_ONLY="$tag" bash "$c" --selftest > "$D/o_$name" 2>&1; then echo "  ✘ $name ($tag) 를 꺼도 초록 — 시험이 이 가드를 안 잰다"
    else red=$((red+1)); echo "  ✔ $name ($tag) 끄면 빨강 ($(grep -c '✘' "$D/o_$name") 칸)"; fi; }
  mut g2      g2        '/MUT:g2/s/\[ "\$u" -gt "\$TOTALCAP" \]/false/'
  mut g3      g3        '/MUT:g3/s/\[ "\$o" -gt "\$OURCAP" \]/false/'
  mut g4      g4        '/MUT:g4/s/\[ "\$h" -lt "\$HOSTFLOOR" \]/false/'
  mut g5      g5        '/MUT:g5/s/grep -aqiE/false \&\& grep -aqiE/'
  mut g5miss  g5        '/MUT:g5miss/s/\[ -n "\$(el_files)" \]/true/'
  mut start   start     '/MUT:start/s/\[ "\$u" -le "\$START_MAX" \]/true/'
  mut hostst  hoststart '/MUT:start/s/\[ "\$h" -ge "\$HOST_START" \]/true/'
  mut alive   alive     '/MUT:alive/s/^bsite_alive(){ tmux has-session/bsite_alive(){ return 0; tmux has-session/'
  mut aliveq  alive     '/MUT:alive/s/has-session -t "=\$BSITE_TMUX"/has-session -t "\$BSITE_TMUX"/'
  mut dec     dec       '/MUT:dec/s/\[ "\$s" = active \] ||/true ||/'
  mut stop    g2        '/MUT:stop/s/exit "\$kcode"/continue/'
  mut oom     misc      '/MUT:oom/s/grep -aqiE "CUDA out of memory|OutOfMemoryError"/false/'
  mut reoffer misc      '/MUT:reoffer/s/\[ "\$ID" = "\$LAST_DONE" \]/false/'
  rm -rf "$D"; echo "변이 $red/$tot 빨강"; [ "$red" = "$tot" ]; exit $?
fi

# ── 본 실행 ────────────────────────────────────────────────────────────────────
say "════ W_ad Ag–C|Li U 단계 · gabia 공존 큐 · 예외 $EXCEPTION_ID · RUN $RUN ════"
bad=$(decisions_active) || { say "⛔ 결정 비활성: $bad — 원장($REPO)에서 active 가 아니면 시작하지 않는다"; exit 6; }
s=$(sha256sum "$TOOL" 2>/dev/null | cut -c1-16)
if [ -n "$TOOL_SHA16" ] && [ "$s" != "$TOOL_SHA16" ]; then say "⛔ 도구 sha16 ${s:-없음} ≠ $TOOL_SHA16 ($TOOL) — 시작하지 않는다"; exit 7; fi
[ -n "$(el_files)" ] || { say "⛔ B 자리 작업방 ($BSITE_DIR) 에 *.out 이 없다 — 가드 ⑤ 가 말없이 무력해진다 · 시작하지 않는다"; exit 14; }   # MUT:g5miss
if ! bsite_alive; then note "⛔ B 자리 잡 (tmux $BSITE_TMUX · $BSITE_DIR 의 pw.x) 이 없다 — 예외 소멸 · 새 잡 안 띄움 (종료 15 · 혼자 돌리려면 새 결정)"; exit 15; fi
say "결정 active ✓ (예외 + $CARD_DECISIONS) · 도구 sha16 $s · B 자리 살아 있음 ✓ · 가드 시작 ≤ $START_MAX · host ≥ $HOST_START · 합계 > $TOTALCAP · 우리 > $OURCAP · host < $HOSTFLOOR MiB"
if [ -n "${DRY_RUN:-}" ]; then
  nx=$("$PY" "$TOOL" --next_jobs "$RUN" --one 2>&1 | tail -1)
  say "  다음 잡: ${nx:-없음} · GPU $(gpu_total) MiB · host $(host_mib) MiB · 감시 파일 $(el_files | wc -l) 개"
  say "⇢ DRY_RUN — 띄우지 않았다"; exit 0; fi
mkdir -p "$RUN/queue_logs"; exec 9>"$RUN/.queue.lock"
flock -n 9 || { say "⛔ 큐가 이미 돌고 있다 (lock $RUN/.queue.lock) — 둘을 동시에 띄우지 않는다"; exit 10; }
say "판 — $(versions || true) · repo $(git -C "$REPO" rev-parse --short=9 HEAD 2>/dev/null || echo '?')"
TSV=$RUN/queue_coexist.tsv
[ -f "$TSV" ] || printf "job\trc\tdone\twall_s\tpeak_total_MiB\tpeak_ours_MiB\thost_min_MiB\tkilled\tstart\n" > "$TSV"
crash=0; LAST_DONE=""
while :; do
  if ! bsite_alive; then note "■ B 자리 잡이 끝났다 — 예외 소멸 · 새 잡 안 띄움 (종료 15)"; exit 15; fi
  ID=$("$PY" "$TOOL" --next_jobs "$RUN" --one 2> "$RUN/queue_logs/next.err"); rc=$?; ID=$(printf '%s\n' "$ID" | tail -1)
  if [ "$rc" != 0 ] || grep -aq '⛔' "$RUN/queue_logs/next.err" 2>/dev/null; then note "⛔ next_jobs 거부 (rc $rc): $(tail -2 "$RUN/queue_logs/next.err" | tr '\n' ' ') — 큐를 멈춘다 (종료 16)"; exit 16; fi
  case "$ID" in ⛔*) note "⛔ next_jobs 거부: $ID — 큐를 멈춘다 (종료 16)"; exit 16;; esac
  [ -n "$ID" ] || { say "■ U 단계 잡 끝 (준비된 잡 없음)"; "$PY" "$TOOL" --status "$RUN" 2>/dev/null | sed 's/^/  /'; exit 0; }
  [ "$ID" = "$LAST_DONE" ] && { note "⛔ 끝난 잡 $ID 가 다시 나왔다 — 같은 잡을 두 번 안 돌린다 (종료 16)"; exit 16; }   # MUT:reoffer
  n=0; while :; do u=$(gpu_total); h=$(host_mib)
    [ -n "$u" ] && [ "$u" -le "$START_MAX" ] && [ "$h" -ge "$HOST_START" ] && break                                     # MUT:start
    bsite_alive || { note "■ B 자리 잡이 끝났다 (대기 중) — 예외 소멸 · 새 잡 안 띄움 (종료 15)"; exit 15; }
    [ $((n % 10)) = 0 ] && say "대기 — GPU ${u:-?}/$START_MAX MiB · host $h/$HOST_START MiB · 다음 $ID"; n=$((n+1)); sleep "$POLL"; done
  L=$RUN/queue_logs/$ID.log; el_mark
  "$PY" "$TOOL" --run_job "$RUN" "$ID" --calc uma --device cuda --gpu_start_max_mib "$START_MAX" --gpu_wait_s 600 \
      --gpu_kill_total_mib "$TOTALCAP" --vram_cap_mib "$OURCAP" --progress_s "$PROGRESS_S" > "$L" 2>&1 &
  PID=$!; t0=$(date +%s); start=$(ts); say "▶ $ID · PID $PID · 시작 전 GPU $u MiB · host $h MiB · 로그 $L"
  peak=0; pko=0; hmin=999999; killed=""; kcode=0; last=-999
  while kill -0 "$PID" 2>/dev/null; do
    u=$(gpu_total); o=$(gpu_tree "$PID"); h=$(host_mib); el=$(( $(date +%s) - t0 ))
    [ -n "$u" ] && [ "$u" -gt "$peak" ] && peak=$u; [ "$o" -gt "$pko" ] && pko=$o; [ "$h" -lt "$hmin" ] && hmin=$h
    if   [ -n "$u" ] && [ "$u" -gt "$TOTALCAP" ]; then killed="② GPU 합계 $u > $TOTALCAP MiB"; kcode=2                  # MUT:g2
    elif [ "$el" -ge "$WARM" ] && [ "$o" -gt "$OURCAP" ]; then killed="③ 우리 UMA $o > $OURCAP MiB"; kcode=2          # MUT:g3
    elif [ "$h" -lt "$HOSTFLOOR" ]; then killed="④ host $h < $HOSTFLOOR MiB"; kcode=2                               # MUT:g4
    elif el_gpu_error; then killed="⑤ B 자리 출력에 GPU 메모리 오류 ($EL_F)"; kcode=5
    fi
    if [ -n "$killed" ]; then say "⛔ 가드 발동: $killed — 우리 UMA 만 멈춘다 (PID 트리 $PID)"; kill_tree "$PID"; break; fi
    sleep "$SAMPLE"
  done
  wait "$PID" 2>/dev/null; rc=$?; wall=$(( $(date +%s) - t0 )); dn=0; [ -s "$RUN/jobs/$ID/raw_result.json" ] && dn=1
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" "$ID" "$rc" "$dn" "$wall" "$peak" "$pko" "$hmin" "${killed:-}" "$start" >> "$TSV"
  if [ -z "$killed" ] && [ -s "$RUN/jobs/$ID/gpu_guard.json" ]; then killed="② 잡 안 감시 (gpu_guard.json · 합계 > $TOTALCAP)"; kcode=2; fi
  if [ -n "$killed" ]; then note "⛔ 가드 발동: $killed · 잡 $ID — 예외 닫힘 · 큐를 멈춘다 (종료 $kcode · 결정 $EXCEPTION_ID ⑥)"; exit "$kcode"; fi   # MUT:stop
  if [ "$dn" = 1 ]; then LAST_DONE=$ID; say "✅ $ID 끝 · ${wall} s · 피크 합계 $peak · 우리 $pko MiB · host 최저 $hmin MiB"; continue; fi
  if grep -aqiE "CUDA out of memory|OutOfMemoryError" "$L"; then note "⛔ 우리 UMA CUDA OOM ($ID) — 예외 닫힘 · 큐를 멈춘다 (종료 3)"; exit 3; fi   # MUT:oom
  if [ "$rc" = 4 ]; then say "⏸ $ID 잡 안 시작 문턱 (종료 4) — 실패로 안 센다 · 다시 기다린다"; sleep "$POLL"; continue; fi
  crash=$((crash+1)); mkdir -p "$RUN/jobs/$ID"
  printf '{"job": "%s", "rc": %s, "at": "%s", "log": "%s"}\n' "$ID" "$rc" "$(ts)" "$L" > "$RUN/jobs/$ID/failed.json"
  say "⛔ $ID 실패 (rc $rc · $crash/$MAX_CRASH) — failed.json · 로그 마지막 줄: $(tail -1 "$L" | cut -c1-160)"
  [ "$crash" -ge "$MAX_CRASH" ] && { note "⛔ 잡 실패 $crash 번 — 큐를 멈춘다 (종료 4 · 로그를 본다)"; exit 4; }
done
