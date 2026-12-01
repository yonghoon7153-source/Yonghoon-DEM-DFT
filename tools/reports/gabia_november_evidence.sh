#!/usr/bin/env bash
# =============================================================================
# gabia_november_evidence.sh — 2026-11 서버 사용 데이터 결과지 (증빙용 · 5 번 서류)
#
# 용도설명서 11월판 (kb/reports/gabia_server_usage_2026_11.txt) ①–③ 트랙에 대응하는 **실제 산출 기록**을 db 에서 읽고,
# gabia 런 폴더에서 잡 수·실행 시간·대표 출력 파일을 실측해 찍는다. 양식은 10월판 (gabia_october_evidence.sh · 5.pdf) 과 같다:
# 머리 상자 → `>` 소제목 → 완료 표지 · 대표 파일 `ls -l` · 산출 수 → 기록 활동 → 기간 총 실행 시간.
#
#   cd <repo> && bash tools/reports/gabia_november_evidence.sh          # 전체
#   bash tools/reports/gabia_november_evidence.sh 2                     # 한 섹션만 (0–5)
#
# 트랙 (11월): ① B₂O₃ B·O 배치 · B 자리 · ② 10월에서 이어진 대형 계산 마감 (Li₂S NEB · 탄성) · ③ 다축 스크리닝 · 공동연구 계면.
# ⑤ 의 트랙 묶음은 tools/reports/tracks_2026_11.json 을 gpu_runtime_tally.py --tracks 로 넘긴다.
#
# ⚠ 값을 하드코딩하지 않는다 — db 파일·출력 파일에서 읽는다. 없으면 그 줄만 건너뛰고 무엇이 없는지 알린다.
# ⛔ 이 스크립트가 **못 하는 것**
#   · 값의 옳고 그름을 판정하지 않는다 — db 가 이미 내린 판정을 옮길 뿐이다.
#   · 판독 전 값 (B 자리 2 단계 에너지) · Li₂S 장벽 값 · 탄성 fit · 점착 W 값 · li2s 절대 수송값은 찍지 않는다 (허용 · 봉인 문장 · 상태 · 시간만).
#     Li₂S 사슬 로그는 'activation' · 'eV' 줄을 걸러서 찍는다.
#   · 공동연구자 · 회사 이름이 든 파일 경로를 찍지 않는다 — 그 기록은 값에서 ' · 원자료' / ' — ' 앞까지만 자른다 (jcut).
#   · 외주 VASP · kgy 계산 · DEM 쪽 계산은 다루지 않는다 (서버 밖이거나 DEM 쪽 서류 몫).
#   · 런 폴더 실측 (섹션 ①–③ 의 파일 목록 · 섹션 5) 은 gabia 에서만 의미가 있다 — 다른 기계에서는 '(없음)' 으로 끝난다.
#   · UMA 포논 · MP 조회 (CPU 몇 분) 는 ⑤ 실행 시간에 안 잡힌다 (출력에 실행 시간이 없다 — gpu_runtime_tally 의 한계).
# =============================================================================
set -u
cd "$(dirname "$0")/../.." || exit 1
export TZ=${TZ:-Asia/Seoul}            # 기간 경계·git 날짜를 KST 로 (gabia 현지 시각과 같다)
ONLY=${1:-0}
PY=${PY:-python3}
export SINCE=${SINCE:-2026-11-01}
export UNTIL=${UNTIL:-2026-12-01}
export ROOTS=${ROOTS:-"/data/work/runs /root/work/runs"}
TRACKS_JSON=${TRACKS_JSON:-tools/reports/tracks_2026_11.json}
MTAG="${SINCE:0:4}_${SINCE:5:2}"       # 2026_11 — 리뷰 파일 이름의 달 꼬리표
DPRE="D-${SINCE:0:7}-"                 # D-2026-11- — 결정 원장 ID 머리
bar(){ printf '%s\n' "=============================================================="; }
sec(){ [ "$ONLY" = 0 ] || [ "$ONLY" = "$1" ] || return 1; bar; echo "  $2"; bar; }
sub(){ echo; echo "> $*"; }
JMAX=${JMAX:-3}
# jpath FILE 'key' 'key/sub/…' — 레코드 안의 값 하나를 (중첩 경로 허용) 88 자로 접어 JMAX 줄까지 찍는다
#   CUT 를 주면 그 구분자 앞까지만 찍는다 (경로가 든 꼬리를 자른다) · 없을 때 · 잘릴 때 파일 경로는 찍지 않는다
jpath(){ JMAX=$JMAX CUT=${CUT:-} $PY - "$@" <<'PY'
import json, os, sys, textwrap
p, paths = sys.argv[1], sys.argv[2:]
if not os.path.exists(p):
    print("  (없음: 기록 파일)"); raise SystemExit
cap, cut = int(os.environ.get("JMAX", "3")), os.environ.get("CUT", "")
d = json.load(open(p, encoding="utf-8"))
for path in paths:
    v, ok = d, True
    for k in path.split("/"):
        if isinstance(v, dict) and k in v:
            v = v[k]
        else:
            ok = False; break
    if not ok:
        print(f"  (키 없음: {path.split('/')[-1][:40]})"); continue
    v = json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)
    if cut and cut in v:
        v = v.split(cut)[0]
    L = textwrap.wrap(v, 88) or [""]
    lab = path.split("/")[-1].split(" (")[0][:24]   # 긴 키는 괄호 앞까지만 (값과 붙어 보이지 않게)
    for i, ln in enumerate(L[:cap]):
        print(f"  {lab if i == 0 else '':24s} {ln}")
    if len(L) > cap:
        print(f"  {'':24s} … (+{len(L) - cap} 줄)")
PY
}
# gabia 런 폴더의 대표 항목 (최근 것부터 N 개) — 다른 기계에서 옮겨 온 파일 (주인 uid ≠ 이 계정) 은 뺀다 · 폴더는 한 줄 (ls -ld)
ME=$(id -u)
lsrun(){ local n=$1; shift; local found=0
  for g in "$@"; do
    for d in $ROOTS; do
      for f in $(ls -1td $d/$g 2>/dev/null | while read -r x; do [ "$(stat -c %u "$x" 2>/dev/null)" = "$ME" ] && echo "$x"; done | head -"$n"); do
        found=1; ls -ld --time-style=+"%b %d %H:%M" "$f" 2>/dev/null | sed "s#$d/##; s/^/  /"
      done
    done
  done
  [ $found = 1 ] || echo "  (없음: 이 기계에 ${*} 가 없다 — gabia 에서 돌릴 것)"; }
P=db/properties
RL=$P/b2o3_bo_placement_stage1_runlog_2026_11_09.json

# ═══ 0 머리 상자 ════════════════════════════════════════════════════════════
if sec 0 "ASSB Sulfide SE — Additive Digital-Twin Screening Platform"; then
echo "  Run: $SINCE ~ $(date -d "$UNTIL -1 day" +%F 2>/dev/null || echo 2026-11-30)  (GABIA GPU SERVER · RTX A6000 48 GB)"
echo "  host: $(hostname) · GPU: $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader 2>/dev/null | head -1 || echo '—')"
echo "  repo: $(git rev-parse --short HEAD 2>/dev/null) · 용도설명서 kb/reports/gabia_server_usage_${MTAG}.txt"
bar
fi

# ═══ ① B₂O₃ B·O 배치 · B 자리 ═══════════════════════════════════════════════
if sec 1 "① B2O3 B·O placement · B site — UMA anneal → DFT ranking → stability"; then
sub "UMA anneal on this server (stage 8 · 54 structures × 100 ps · 500 K) + 50 ps diagnostic — run lines"
JMAX=2 jpath $RL "8단계_발사_2026_11_10/시작" "8단계_끝_2026_11_13_1040/비용_어림" "8b_판독_⑤_2026_11_13/④b"
JMAX=2 jpath $RL "8b_판독_⑤_2026_11_13/확정_문장 (개정 4 판정_사유 ③ · 이대로만)"
sub "DFT stage 9 on this server (QE-GPU · single points 6 · k-probe 3 · fixed-cell ion relax 3) — run lines"
JMAX=2 jpath $RL "9단계_단일점_끝_2026_11_14/끝" "9단계_k탐침_끝_2026_11_16/끝" "9단계_이완_끝_2026_11_20/끝"
sub "Stage 9 read-out — EOS skipped by the pressure estimate (allowed sentence)"
JMAX=3 jpath $RL "9단계_판독_2026_11_20/EOS_생략_문장 (CLAUDE.md 압력 어림 규칙 · 보정 전 · 후 같이)"
sub "Stability on this server — UMA Γ harmonic check (11a) · framework MD 32 runs × 400 ps (11b) — allowed / sealed sentences"
JMAX=2 jpath $RL "11a_판정_2026_11_23/허용_문장"
JMAX=2 jpath $RL "11b_끝_2026_11_29 (사용자가 붙인 감시 v2 화면 11-29 10:10)/끝"
JMAX=3 jpath $P/b2o3_bo_stage11b_framework_result_2026_11_29.json "판정" "봉인_문장 (개정_1 봉인_문장_2단계_개정.셋_다_움직임 · 그대로)"
sub "B site DFT stage 2 on this server (from 11-28 · running · no energies read) — progress lines only"
CUT=" · 에너지는" JMAX=2 jpath $P/b2o3_site_dft_runlog_2026_11_23.json "gabia_단계2_진행_2026_11_29_1010 (사용자가 붙인 감시 화면)/시작" "gabia_단계2_진행_2026_11_29_1010 (사용자가 붙인 감시 화면)/기준상"
CUT=" · 사용자" JMAX=2 jpath $P/b2o3_site_dft_runlog_2026_11_23.json "gabia_단계2_진행_2026_12_01_0740 (사용자가 붙인 감시 화면 · 반복 수 · 시간만)/화면"
sub "Key output folders (gabia run folders · newest first)"
lsrun 3 'b2o3_bo_2026_11_09/*' 'b2o3_site_dft_2026_11_23/*'
fi

# ═══ ② 10월에서 이어진 대형 계산 마감 ══════════════════════════════════════════
if sec 2 "② carry-over close-out — Li2S 4x4x4 NEB (cell convergence) · elastic constants 12/12"; then
sub "Li2S 4x4x4 decision cell — automatic chain ended 11-03 · gates and verdict (no barrier values)"
CUT=" · absolute_citable" JMAX=2 jpath $P/li2s_neb_cellconv_runlog_2026_10_09.json "결과_4x4x4_2026_11_03/판정"
JMAX=2 jpath $P/li2s_neb_cellconv_runlog_2026_10_09.json "결과_4x4x4_2026_11_03/게이트/C3_경로"
$PY - <<'PY'
import json, os
p = "db/governance/decisions.json"
if os.path.exists(p):
    for x in json.load(open(p, encoding="utf-8")).get("decisions", []):
        if x.get("id") == "D-2026-11-03-li2s-neb-cellconv-promote":
            print(f"  {x['id']} · {x.get('decision_state')} (셀 수렴 판정 → 인용 자격 · 값은 원장에서만)")
PY
found=0
for d in $ROOTS; do
  R=$d/li2s_neb_cellconv_444_1027; [ -f "$R/chain.log" ] || continue; found=1
  echo "  chain.log (끝 · 'activation'·'eV' 줄 거름):"
  tail -n 6 "$R/chain.log" | grep -av "activation\|eV" | cut -c1-140 | sed 's/^/    /'
done
[ $found = 1 ] || echo "  (없음: li2s_neb_cellconv_444_1027/chain.log — gabia 에서 돌릴 것)"
sub "Elastic constants (relaxed-ion · 12 strains · QE-GPU) — point states on this server"
found=0
for d in $ROOTS; do
  D=$d/elastic_modelc_2x; [ -d "$D" ] || continue; found=1
  n_ok=$(grep -la "bfgs converged" $D/strain_*.out 2>/dev/null | wc -l)
  n_all=$(ls $D/strain_*.in 2>/dev/null | wc -l)
  n_seg=$(ls $D/strain_*.out* 2>/dev/null | wc -l)
  echo "  modelc_2x: converged $n_ok / $n_all strain points · output segments $n_seg (EXIT 로 세운 뒤 이어 돈 조각 포함)"
  ls -lt --time-style=+"%b %d %H:%M" $D/strain_*.out* 2>/dev/null | head -3 | sed "s#$d/##; s/^/  /"
done
[ $found = 1 ] || echo "  (없음: elastic_modelc_2x — gabia 에서 돌릴 것)"
sub "Elastic pair closure (11-03) — allowed sentences only"
JMAX=3 jpath $P/shear_b2o3_vs_lpscl16_2x_closed_2026_11_03.json "2_허용_서술_이대로만"
sub "Key output files (gabia run folders)"
lsrun 2 'li2s_neb_cellconv_444_1027/neb/li2s/neb.out' 'elastic_modelc_2x/strain_12_m.out*'
fi

# ═══ ③ 다축 스크리닝 · 공동연구 계면 ═══════════════════════════════════════════
if sec 3 "③ multi-axis screening (91 designs · MP) · partner interfaces (coated cathode · Ag–C interlayer)"; then
sub "Dopant screening — bundle 1 (NCM interface · hydrolysis · Li metal · closed 11-05) — allowed sentences only"
JMAX=3 jpath $P/cascade_axes_bundle_closed_2026_11_05.json "2_허용_서술_이대로만"
sub "Dopant screening — bundle 2 (operating window · decomposition volume · wide-gap products · closed 11-11) — allowed sentences only"
JMAX=4 jpath $P/cascade_axes_bundle2_closed_2026_11_11.json "2_허용_서술_이대로만"
CUT=" · 기록기" JMAX=1 jpath $P/cascade_axes_bundle2_closed_2026_11_11.json "1_확정/원자료"
sub "Coated cathode | Li6PS5Cl interface — MP thermodynamics on this server (CPU) — run lines"
CUT=" · 원자료" JMAX=1 jpath $P/hyeokju_lzo_stage1_reactivity_card_2026_11_16.json "결과_2026_11_16/실행"
CUT=" · 원자료" JMAX=2 jpath $P/hyeokju_lzo_stage1b_li2zro3_window_card_2026_11_17.json "결과_2026_11_17/실행"
sub "Coated cathode interface — UMA check: memory probes (check only · CPU) · k-point DFT single point (GPU)"
JMAX=2 jpath $P/hyeokju_lzo_md0_memory_probe_2026_11_17.json "k_탐침_3_회차_2026_11_17/결과_GB"
CUT=" · 곁" JMAX=2 jpath $P/hyeokju_lzo_md0_runlog_2026_11_17.json "gabia_k탐침_끝_2026_11_20/끝"
sub "Ag–C interlayer — Ag2S potential window (MP grand potential · CPU on this server)"
JMAX=1 jpath $P/sdi_agc_ag2s_window_card_2026_11_16.json "9_비용"
CUT=" — " JMAX=1 jpath $P/sdi_agc_ag2s_window_card_2026_11_16.json "결과_2026_11_16/출처"
sub "Key output folders (gabia run folders)"
lsrun 2 'hj_md0k_1120/*' 'hj_md0_probe_1117/*'
fi

# ═══ ④ 기록 활동 ═════════════════════════════════════════════════════════════
if sec 4 "④ records — git · decision ledger · reviews · literature ($SINCE ~ $UNTIL)"; then
SHALLOW=false
if [ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = true ]; then
  for c in $(cat "$(git rev-parse --git-common-dir)/shallow" 2>/dev/null); do
    [[ "$(git log -1 --format=%cs "$c" 2>/dev/null)" < "$SINCE" ]] || SHALLOW=true
  done
fi
if [ "$SHALLOW" = true ]; then echo "  commits            : (얕은 clone 이라 셀 수 없다 — 전체 clone 에서 다시 돌릴 것)"
else echo "  commits            : $(git log --since="$SINCE 00:00" --until="$UNTIL 00:00" --oneline 2>/dev/null | wc -l)"; fi
DPRE=$DPRE $PY - <<'PY'
import json, os
from collections import Counter
p, pre = "db/governance/decisions.json", os.environ["DPRE"]
if os.path.exists(p):
    ds = json.load(open(p, encoding="utf-8")).get("decisions", [])
    mon = [x for x in ds if str(x.get("id", "")).startswith(pre)]
    c = Counter(x.get("decision_state", x.get("status", "?")) for x in mon)
    print(f"  decisions ({pre[2:9]}) : {len(mon)}  (" + " · ".join(f"{k} {v}" for k, v in sorted(c.items())) + ")")
PY
echo "  review letters     : prompts $(ls kb/reviews | grep -c "_prompt_.*${MTAG}") · replies $(ls kb/reviews | grep -c "_reply_.*${MTAG}")"
[ "$SHALLOW" = true ] && echo "  literature digests : (얕은 clone — 셀 수 없다)" || \
  echo "  literature digests : $(git log --since="$SINCE 00:00" --until="$UNTIL 00:00" --diff-filter=A --name-only --format= -- 'litdb/papers/*.md' 2>/dev/null | sort -u | grep -c .)"
$PY tools/db/validate_canonical.py 2>/dev/null | tail -2 | sed 's/^/  /'
fi

# ═══ ⑤ 기간 총 실행 시간 (gabia 런 폴더 실측) ═══════════════════════════════
if sec 5 "⑤ campaign total runtime — measured from the run folders on this server"; then
any=0; for d in $ROOTS; do [ -d "$d" ] && any=1; done
if [ $any = 1 ]; then
  $PY tools/reports/gpu_runtime_tally.py --roots $ROOTS --since "$SINCE" --until "$UNTIL" --keys 2 --tracks "$TRACKS_JSON"
else
  echo "  (없음: 런 폴더 ($ROOTS) — gabia 에서 돌릴 것)"
fi
fi
