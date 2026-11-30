#!/usr/bin/env bash
# run_space_codex.sh — 우주배터리 자료를 OpenAI Codex CLI 로 litdb-curator 절차대로 digest 한다 (2026-11-29)
#
# 왜 파일인가: 긴 지시문을 터미널에 붙여 넣으면 가운데가 잘렸다 (2026-11-29 실측). 지시문은 이 스크립트가
#   _api_runs/codex_<key>.prompt.txt 로 만들고, codex exec 에 표준입력 ('-') 으로 넘긴다.
#
# 사용 (WSL · ~/litdb-api 에서):
#   DRY=1 bash run_space_codex.sh 5b        # 지시문만 만들어 보여 준다 (모델 호출 없음 · 돈 안 듦)
#   bash run_space_codex.sh 5b              # 한 편
#   MAX=4 bash run_space_codex.sh           # 기본 목록 (뒤에서부터) 에서 최대 4 편
#   MAX=2 bash run_space_codex.sh archive   # 기획 ZIP 묶음 (a1–a6) — PDF 는 QA 폴더 (기본 litdb/inbox/space_archive) 에
#   bash run_space_codex.sh --selftest      # 가짜 폴더 · 가짜 기록으로 양성 + 음성 시험
#   ENGINE=openai bash run_space_codex.sh V07   # Codex 대신 OpenAI API 직접 (2026-11-29 · Codex 사용 한도 뒤 · API 크레딧)
#     · 도우미 openai_digest.py 가 이 실행기 옆이나 tools/litdb/ 에 있어야 한다 (HELPER= 로 직접 줄 수도)
#     · 키는 OPENAI_API_KEY 환경 변수만 (read -rs) · 가격 (PRICE_IN · PRICE_OUT) 도 TOKCAP 도 없으면 한 번에 1 편만 돈다
#     · 순서: 표지 검사 → 그림 자르기 (extract_figures.py --clean · 돈 안 듦) → 도우미가 지시문 · 첨부를 묶어 보냄 →
#       답 형식 검사 → 통과한 것만 digest. 0 이 아닌 rc 면 바로 멈춘다 (도우미 종료 코드 = openai_digest.py 머리말).
#     · 끊겨도 _api_runs/openai_<key>.state.json 의 응답 id 로 같은 응답을 이어서 기다린다 (새 청구 없음 · FRESH=1 이면 새로).
# 환경 변수
#   MODEL (기본 gpt-6.2-astra) · EFFORT (기본 xhigh) · Q (바탕화면 자료 폴더) · QA (기획 ZIP 의 PDF 폴더) · MAX (편수 상한)
#   달러 브레이크 (가격을 알 때만): PRICE_IN · PRICE_CACHED · PRICE_OUT (달러 / 100만 토큰) · CAP_USD (기본 120)
#     → 다음 편 시작 전 '쓴 돈 + 여유 (지금까지 가장 비싼 편 × 1.25 · 최소 3 달러)' 가 CAP_USD 를 넘으면 멈춘다.
#   TOKCAP — 가격을 모를 때의 토큰 상한 (입력 + 출력 누적). 넘으면 멈춘다.
#   NOMARKCHECK=1 — 배포 제한 표지 검사를 건너뛴다. 사용자가 그 PDF 가 공개본임을 직접 확인한 편에만 쓴다.
#   ENGINE (codex 기본 · openai) · openai 만: MAXOUT (출력 상한 · 기본 100000 · 추론 토큰 포함) · PDF_MODE (auto · file · text) ·
#     IMG_MAX · IMG_MB (크롭 첨부 장수 · 크기 상한) · FRESH=1 (끝난 응답을 무시하고 다시 보낸다 — 다시 청구) · NOEXTRACT=1 (그림 자르기 건너뜀)
#   LIST_JSON — 읽기 목록 경로 (기본 litdb/_curation/space_reading_list.json · PROFILE=litdb 면 litdb/_curation/api_litdb_list.json)
#   PROFILE=litdb (2026-11-30 · 사용자 '기존에 있는 논문 에이전트를 codex api로') — 우주 아닌 논문을 기존 논문 에이전트 (litdb-curator 표준
#     digest) 로 · ENGINE=openai 만 · 도우미 --profile litdb (본보기 = DEM 프로필 [0] 7 · 12 · 13). 목록 항목 = key · slug · title · venue ·
#     purpose (읽는 목적 → digest '## 0.' 절) · dir (PDF 폴더 · 없으면 Q). PDF = 그 폴더의 '<key>. *.pdf' (SI = 이름에 Sup — 바탕화면 규칙 그대로).
#     예: PROFILE=litdb ENGINE=openai TOKCAP=… bash run_space_codex.sh 13 c1 c2   (인자 없으면 목록 순서 전부)
#
# 배포 제한 표지 검사 (2026-11-29 · Starlink 발표 덱의 숨은 'EXPORT-CONTROLLED … PROPRIETARY & CONFIDENTIAL' 뒤):
#   Codex 를 부르기 전에 그 편 PDF 글 층 (숨은 글 포함) 을 훑어 export-control · ITAR · EAR99 · proprietary ·
#   confidential · 'not for public release' · CUI 같은 표지가 있으면 digest 를 만들지 않고 _api_runs/codex_<key>.hold.txt
#   에 그 줄을 남긴 뒤 다음 편으로 간다 (공개 repo 에 올리기 전 사람이 판단). 검사 자체를 못 하면 멈춘다 (fail-closed).
#
# ⛔ 이 스크립트가 못 하는 것
#   · 가격표를 모른다 — 토큰만 센다. 달러는 PRICE_* 를 사용자가 넣을 때만 어림하고, 실제 청구는 OpenAI 대시보드가 정본이다.
#   · digest 품질을 판정하지 않는다 — 메인 세션이 Claude 판과 대조한다.
#   · 공유 표 · git 금지는 지시문으로만 막는다 (강제 못 함) — 끝나면 git status 로 본다.
#   · 표지 검사는 글 층만 본다 — 그림 속 글자 · 스캔본 (글 층 없음) 의 표지는 못 잡는다. 걸린 줄이 진짜 제한인지
#     ('proprietary software' 같은 본문 낱말일 수도 있다) 는 사람이 hold.txt 를 보고 정한다.
#   · OpenAI 엔진은 모델이 저장소를 못 읽는다 — 도우미가 고른 것 (절차서 · 틀 · 형식 예시 · 기준선 · 기획 정의 · 등록부 행 ·
#     크롭 목록) 만 본다. 글 모드 (큰 PDF) 에서는 쪽 그림을 못 보고 크롭으로만 본다.
#   · Claude 실행기 (run_space.sh) 가 이미 시작한 편 (_api_runs/space_<key>.json 있음) 과 digest 가 있는 편은 건너뛴다.
#     같은 편을 두 실행기가 같은 순간에 시작하는 경쟁은 막지 못한다 — 그래서 기본 순서는 목록의 뒤에서부터다.
set -u
shopt -s nullglob

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." 2>/dev/null && pwd)"
[ -f "$ROOT/litdb/_curation/space_reading_list.json" ] || ROOT="$HOME/litdb-api"
MODEL="${MODEL:-gpt-6.2-astra}"; EFFORT="${EFFORT:-xhigh}"
Q="${Q:-/mnt/c/Users/Administrator/Desktop/우주 관련}"
QA="${QA:-$ROOT/litdb/inbox/space_archive}"
MAX="${MAX:-99}"; CAP_USD="${CAP_USD:-120}"
RUNS="$ROOT/_api_runs"; ENGINE="${ENGINE:-codex}"; MAXOUT="${MAXOUT:-100000}"
case "$ENGINE" in
  codex) COSTS="$RUNS/codex_costs.tsv" ;;
  openai) COSTS="$RUNS/openai_costs.tsv" ;;
  *) echo "ENGINE 은 codex · openai 둘 중 하나 (받음: $ENGINE)"; exit 2 ;;
esac
PROFILE="${PROFILE:-space}"
case "$PROFILE" in
  space) LIST_JSON="${LIST_JSON:-$ROOT/litdb/_curation/space_reading_list.json}" ;;
  litdb) LIST_JSON="${LIST_JSON:-$ROOT/litdb/_curation/api_litdb_list.json}" ;;
  *) echo "PROFILE 은 space · litdb 둘 중 하나 (받음: $PROFILE)"; exit 2 ;;
esac
PYX="${PYFITZ:-$HOME/.venvs/litdb/bin/python3}"; [ -x "$PYX" ] || PYX=python3
EXTRACTOR="${EXTRACTOR:-$ROOT/tools/litdb/extract_figures.py}"
HELPER="${HELPER:-}"
if [ -z "$HELPER" ]; then
  for _h in "$(dirname "${BASH_SOURCE[0]}")/openai_digest.py" "$ROOT/tools/litdb/openai_digest.py"; do [ -f "$_h" ] && { HELPER="$_h"; break; }; done
fi

declare -A KEY=(
  [1]=miyazawa2025_iss_assb_demo [2]=spencerjolly2021_li_anode_voiding_temperature
  [3]=kim2026_agc_anodeless_lowtemp_pouch [4]=pei2025_assb_abnormal_thermal_crack_dendrite
  [5a]=peng2023_ebeam_charging_li_growth [5b]=zhang2023_cryotem_tm_interdiffusion_se_poisoning
  [5c]=aktekin2024_operando_xps_lpscl_decomposition [6a]=lu2024_ligand_channel_ultrafast_li_conduction
  [6b]=rustomji2017_liquefied_gas_electrolytes [7a]=qin2025_self_pressure_sic_anode
  [7b]=yan2026_lif_libo2_si_anode_no_external_pressure [7c]=kim2025_si_sulfide_ssb_energy_density
  [V04]=nasa_spears_2026 [V05]=nasa_sabers_patents [V07]=ascend_horizon
  [V18]=nasa_jsc20793_revD [V22]=jeio_tc3_me_065 [V28]=ttu_ices_lunar_night )
# 기획 ZIP 묶음 (2026-11-29 사용자 '권고대로' — V 번호 없는 6 편은 Codex) · 파일 이름은 읽기 목록 files 칸에서 읽는다
declare -A ARCH=(
  [a1]=turyshev2026a_space_ai_dc_physics [a2]=nasa_jpl_d101146_energy_storage [a3]=perseverance_ingenuity_battery
  [a4]=bargatin2025_tether_2512_09044 [a5]=thummala2025_when_compute_2512_17054 [a6]=vanberkel2026_interconnect_bottlenecks )
ARCH_ORDER="a1 a2 a3 a4 a5 a6"
# 기본 순서 = Claude 실행기 목록의 뒤에서부터 (경쟁을 줄인다)
DEFAULT_ORDER="V28 V22 V18 V07 V05 V04 5b 5a 6b 6a 5c 7c 7b 7a 4 2 3 1"

meta() {  # key → 줄1 주석 값 · 줄2 제목 · 줄3 서지 (읽기 목록에서만 — 손으로 안 적는다)
  python3 -I - "$1" "$LIST_JSON" <<'PY'
import json, sys
key, path = sys.argv[1], sys.argv[2]
d = json.load(open(path, encoding="utf-8"))
it = next((i for i in d["items"] if i["key"] == key), None)
if it is None:
    sys.exit(3)
print("scenario=%s · hyp=%s · claim=%s" % (",".join(it["scenario"]), ",".join(it["hyp"]), ",".join(it["claim"])))
print(it["title"])
print(it.get("venue") or "")
print("|".join(it.get("files") or []))
PY
}

collect_archive() {  # key · files('|') → 전역 MAIN · SI (QA 폴더에서 · litdb/inbox/space_archive 로 복사) · 본문 PDF 가 없으면 1
  local key="$1" f; MAIN=""; SI=""; APDF=()
  local dst="$ROOT/litdb/inbox/space_archive"
  [ -n "${NOCOPY:-}" ] || mkdir -p "$dst"
  IFS='|' read -r -a _fs <<< "$2"
  for f in "${_fs[@]}"; do
    [ -n "$f" ] && [ -f "$QA/$f" ] || continue
    if [ -z "${NOCOPY:-}" ] && [ "$QA" != "$dst" ]; then cp --update=none "$QA/$f" "$dst/" 2>/dev/null || cp -n "$QA/$f" "$dst/"; fi
    case "$f" in
      *.pdf|*.PDF) MAIN="$MAIN · litdb/inbox/space_archive/$f"; APDF+=("$QA/$f") ;;
      *) SI="$SI · litdb/inbox/space_archive/$f" ;;
    esac
  done
  [ -n "$MAIN" ]
}

marks() {  # PDF 들 → 배포 제한 표지 줄 (표준출력) · 0 = 표지 있음 (보류) · 1 = 없음 · 그 밖 = 검사 못 함
  local py="${PYFITZ:-$HOME/.venvs/litdb/bin/python3}"
  [ -x "$py" ] || py=python3
  "$py" -I -W ignore - "$@" <<'PY'
import re, sys
try:
    import fitz
except Exception as e:
    print("PyMuPDF 없음:", e); sys.exit(4)
PAT = re.compile(r"export[\s\-–]*control|\bITAR\b|Export Administration Regulations|\bEAR\s*99\b|proprietary|"
                 r"confidential|not\s+for\s+(?:public\s+)?(?:release|distribution)|distribution\s+(?:is\s+)?(?:limited|restricted|authorized\s+to)|"
                 r"sensitive\s+but\s+unclassified|controlled\s+unclassified|(?-i:\bCUI\b)|do\s+not\s+(?:distribute|copy)", re.I)
# 표지가 '없다 · 공개 승인 · 뺐다' 는 문장 안이면 표지가 아니다 (JPL '… determined not to contain export controlled …' · NASA 편집 방침 등)
EXC = re.compile(r"not\s+(?:to\s+)?contain|does\s+not\s+contain|free\s+of|cleared\s+for\s+public|approved\s+for\s+public|"
                 r"not\s+appropriate\s+for\s+public\s+dissemination|no\s+export[\s\-–]*control", re.I)
hits = 0
for p in sys.argv[1:]:
    try:
        d = fitz.open(p)
    except Exception as e:
        print(f"열기 실패 {p}: {e}"); sys.exit(5)
    for i, pg in enumerate(d):
        t = pg.get_text()
        for m in PAT.finditer(t):
            win = t[max(0, m.start() - 80):m.end() + 60].replace(chr(10), ' ')
            if EXC.search(win):
                continue
            print(f"{p.rsplit('/', 1)[-1]} p{i + 1} [{m.group(0)}]: …{win}…")
            hits += 1
    d.close()
sys.exit(0 if hits else 1)
PY
}

collect() {  # prefix → 전역 MAIN · SI 를 채운다 (litdb/inbox 로 복사) · 본문이 없으면 1
  local p="$1" f b; MAIN=""; SI=""
  for f in "$Q/$p. "* "$Q/$p "*; do
    b=$(basename "$f")
    case "$b" in
      *.mp4|*.mov|*.avi) SI="$SI · (영상 · 안 봄) $b" ;;
      *Sup*) [ -n "${NOCOPY:-}" ] || cp --update=none "$f" "$ROOT/litdb/inbox/" 2>/dev/null || cp -n "$f" "$ROOT/litdb/inbox/"; SI="$SI · litdb/inbox/$b" ;;
      *) [ -n "${NOCOPY:-}" ] || cp --update=none "$f" "$ROOT/litdb/inbox/" 2>/dev/null || cp -n "$f" "$ROOT/litdb/inbox/"; MAIN="$MAIN · litdb/inbox/$b" ;;
    esac
  done
  [ -n "$MAIN" ]
}

prompt() {  # key · 주석 값 · 제목 · 서지 → 지시문 (표준출력)
  cat <<EOF
AGENTS.md → CLAUDE.md 를 읽고, .claude/agents/litdb-curator.md 의 절차 (1 → 3a → 3b → 3c → 4) 를 그대로 따라 이 자료를 digest 해 줘. 너는 Codex 지만 절차와 품질 기준은 같다 (깊이 기준 = litdb/papers/zuo2022_chlorination_cathode_interface.md).
- 서지 (우주배터리 읽기 목록 기준 · 원문으로 확인): $3 — $4
- 본문:${MAIN}
- SI · 부속:${SI:- 없음} (xlsx · zip 은 필요할 때만 열고, 영상은 있다는 것만 적는다)
- slug: $1 → litdb/papers/$1.md (우주배터리 읽기 목록 litdb/_curation/space_reading_list.json 의 같은 key 항목)
- 절차 3c 필수: 머리 태그 줄에 [우주] + 그 아래 한 줄 <!-- space: $2 --> (목록 값 그대로) + "## 우주 임무 관점" 절 + 주장 번호별 원문 대조 판정 (기획 등록부 kb/projects/space_battery/v3_1_final/knowledge/05_CLAIM_REGISTER.csv 의 그 행과 원문을 직접 대조한 것만).
- 그림: python3 tools/litdb/extract_figures.py --slug $1 --pdf <본문 PDF 경로> --clean 을 돌리고 (본문 PDF 가 여럿이면 하나씩), 크롭 그림을 이미지 보기 도구로 실제로 연다. 못 열면 digest 와 끝 보고에 '그림 못 봄' 이라고 적는다 (본 척 금지).
- digest 맨 위에 litdb-curator 표준 HTML 주석 한 덩어리를 둔다: 크롭 장수 · 이미지 보기 도구로 직접 연 그림 목록 · 안 연 그림 목록 (값을 어디서 읽었는지) · 손 크롭 · 다시 자른 사유.
- "## 우주 임무 관점" 은 네 소절로 쓴다: (a) 시나리오 · 가설 · 게이트 (b) 등록부 해당 행 (기획 원문 요약) (c) 원문 대조 판정 표 | V | 기획 주장 | 판정 | 근거 (쪽 · 그림) | (d) 온도 구분 · 우리 계산과의 연결. 판정 어휘는 지지 · 부분 지지 · 반박 · 원문에 없음 넷 (괄호 단서 하나까지).
- 근거는 로컬 파일뿐이다. 인터넷 · 발행사 페이지를 실제로 열지 않았으면 '확인했다' 고 쓰지 않는다 (확인 못 한 것은 '미확인' 으로 적는다).
- digest 머리 메타 줄 아래에 한 줄: > 작성: Codex CLI (모델 ${MODEL} · 추론 ${EFFORT}) · $(date +%F) · 메인 세션 대조 전
- digest 와 litdb/figures/$1/ 만 쓴다. 공유 표 (litdb/INDEX*.md · litdb/comparison_vs_ours*.md · litdb/figures/_sources.json · litdb/pdf_map.tsv · litdb/_curation/ 아래 전부) 와 git 은 건드리지 않는다.
- 문헌 수치는 소환값이다 — 우리 db 절대값과 섞지 않는다.
- 끝에 한 줄씩: slug · 그림 장수 (본 것 / 못 본 것) · 주장 번호별 판정 · 못 한 것.
EOF
}

toks() {  # JSONL → "입력<TAB>캐시<TAB>출력" · 못 읽으면 빈 줄 (브레이크)
  python3 -I - "$1" <<'PY'
import json, sys
tot = {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}
found, last = False, None
def walk(o):
    global last
    if isinstance(o, dict):
        if "input_tokens" in o and "output_tokens" in o:
            last = o
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
try:
    fh = open(sys.argv[1], encoding="utf-8", errors="replace")
except OSError:
    fh = []
for ln in fh:
    try:
        ev = json.loads(ln)
    except ValueError:
        continue
    if isinstance(ev, dict) and ev.get("type") == "turn.completed" and isinstance(ev.get("usage"), dict):
        found = True
        for k in tot:
            tot[k] += int(ev["usage"].get(k, 0) or 0)
    else:
        walk(ev)
if not found and last is not None:
    found = True
    for k in tot:
        tot[k] = int(last.get(k, 0) or 0)
print("%d\t%d\t%d" % (tot["input_tokens"], tot["cached_input_tokens"], tot["output_tokens"]) if found else "")
PY
}

usd() {  # 입력 캐시 출력 → 달러 (PRICE_* 가 없으면 빈 값)
  [ -n "${PRICE_IN:-}" ] && [ -n "${PRICE_OUT:-}" ] || { echo ""; return; }
  awk -v i="$1" -v c="$2" -v o="$3" -v pi="$PRICE_IN" -v pc="${PRICE_CACHED:-$PRICE_IN}" -v po="$PRICE_OUT" \
    'BEGIN{printf "%.4f", ((i-c)*pi + c*pc + o*po)/1e6}'
}

lmeta() {  # (litdb) key → 줄1 slug · 줄2 제목 · 줄3 서지 · 줄4 읽는 목적 · 줄5 PDF 폴더 (목록에서만 — 손으로 안 적는다) · 없으면 3
  python3 -I - "$1" "$LIST_JSON" <<'PY'
import json, re, sys
key, path = sys.argv[1], sys.argv[2]
d = json.load(open(path, encoding="utf-8"))
it = next((i for i in d.get("items", []) if i.get("key") == key), None)
if it is None or not re.match(r"^[a-z0-9_]+$", it.get("slug") or "") or not (it.get("title") or "").strip():
    sys.exit(3)
for k in ("slug", "title", "venue", "purpose", "dir"):
    print(" ".join(str(it.get(k) or "").split()))
PY
}

lkeys() {  # (litdb) 목록 순서대로 key
  python3 -I -c 'import json,sys; print(" ".join(i["key"] for i in json.load(open(sys.argv[1], encoding="utf-8")).get("items", [])))' "$LIST_JSON"
}

run_one_litdb() {  # key → 도우미 rc (litdb 프로필 · openai 엔진만 · 표지 검사는 우주 판과 같다)
  local p="$1" m key t v pu dir f mk mrc oldQ="$Q"; pdfs=()
  m=$(lmeta "$p") || { echo "== $p 목록 ($LIST_JSON) 에 없음 · 멈춤"; return 3; }
  key=$(sed -n 1p <<< "$m"); t=$(sed -n 2p <<< "$m"); v=$(sed -n 3p <<< "$m"); pu=$(sed -n 4p <<< "$m"); dir=$(sed -n 5p <<< "$m")
  [ -f "$ROOT/litdb/papers/$key.md" ] && { echo "== $key digest 이미 있음 · 건너뜀"; return 0; }
  [ -n "$dir" ] && Q="$dir"
  if ! collect "$p"; then echo "== $key 자료 파일 없음 ($Q/$p. *) · 건너뜀"; Q="$oldQ"; return 0; fi
  for f in "$Q/$p. "*.pdf "$Q/$p. "*.PDF; do pdfs+=("$f"); done
  Q="$oldQ"
  if [ -z "${NOMARKCHECK:-}" ] && [ "${#pdfs[@]}" -gt 0 ]; then
    mk=$(marks "${pdfs[@]}"); mrc=$?
    if [ "$mrc" -eq 0 ]; then
      printf '%s\n' "$mk" > "$RUNS/${ENGINE}_$key.hold.txt"
      echo "■ $key 보류 — PDF 글 층에 배포 제한 표지 · digest 안 만듦 (공개 repo 전 사람 확인) · $RUNS/${ENGINE}_$key.hold.txt"
      head -3 <<< "$mk"; return 0
    elif [ "$mrc" -ne 1 ]; then
      echo "■ $key 표지 검사를 못 했다 (rc=$mrc) — 멈춘다 · $(head -1 <<< "$mk")"; return 8
    fi
  fi
  PURPOSE="$pu" run_openai "$p" "$key" "" "$t" "$v"
}

run_one() {
  [ "$PROFILE" = litdb ] && { run_one_litdb "$1"; return $?; }
  local p="$1" key="${KEY[$1]:-${ARCH[$1]:-}}" m c t v fl
  [ -n "$key" ] || { echo "== $p 모르는 번호 · 건너뜀"; return 2; }
  [ -f "$ROOT/litdb/papers/$key.md" ] && { echo "== $key digest 이미 있음 · 건너뜀"; return 0; }
  [ -f "$RUNS/space_$key.json" ] && { echo "== $key Claude 실행기가 이미 시작 · 건너뜀"; return 0; }
  m=$(meta "$key") || { echo "== $key 읽기 목록에 없음 · 멈춤"; return 3; }
  c=$(sed -n 1p <<< "$m"); t=$(sed -n 2p <<< "$m"); v=$(sed -n 3p <<< "$m"); fl=$(sed -n 4p <<< "$m")
  local pdfs=() f mk mrc
  if [ -n "${ARCH[$p]:-}" ]; then
    collect_archive "$key" "$fl" || { echo "== $key 기획 ZIP PDF 없음 (QA=$QA · 필요: ${fl//|/ · }) · 건너뜀"; return 0; }
    pdfs=("${APDF[@]}")
  else
    collect "$p" || { echo "== $key 자료 파일 없음 ($p) · 건너뜀"; return 0; }
    for f in "$Q/$p. "*.pdf "$Q/$p. "*.PDF "$Q/$p "*.pdf "$Q/$p "*.PDF; do pdfs+=("$f"); done
  fi
  if [ -z "${NOMARKCHECK:-}" ]; then
    if [ "${#pdfs[@]}" -gt 0 ]; then
      mk=$(marks "${pdfs[@]}"); mrc=$?
      if [ "$mrc" -eq 0 ]; then
        printf '%s\n' "$mk" > "$RUNS/${ENGINE}_$key.hold.txt"
        echo "■ $key 보류 — PDF 글 층에 배포 제한 표지 · digest 안 만듦 (공개 repo 전 사람 확인) · $RUNS/${ENGINE}_$key.hold.txt"
        head -3 <<< "$mk"; return 0
      elif [ "$mrc" -ne 1 ]; then
        echo "■ $key 표지 검사를 못 했다 (rc=$mrc) — 멈춘다 · $(head -1 <<< "$mk")"; return 8
      fi
    fi
  fi
  if [ "$ENGINE" = openai ]; then run_openai "$p" "$key" "$c" "$t" "$v"; return $?; fi
  prompt "$key" "$c" "$t" "$v" > "$RUNS/codex_$key.prompt.txt"
  if [ -n "${DRY:-}" ]; then echo "== $key 지시문 (DRY · 호출 안 함):"; cat "$RUNS/codex_$key.prompt.txt"; return 0; fi
  echo "== $key 시작 $(date '+%m-%d %T') · 모델 $MODEL · 추론 $EFFORT"
  codex exec -s workspace-write --json --output-last-message="$RUNS/codex_${key}_last.txt" \
    -m "$MODEL" -c "model_reasoning_effort=\"$EFFORT\"" - < "$RUNS/codex_$key.prompt.txt" \
    > "$RUNS/codex_$key.jsonl" 2> "$RUNS/codex_$key.err"
  local rc=$? tk; tk=$(toks "$RUNS/codex_$key.jsonl")
  if [ -z "$tk" ]; then echo "■ $key 토큰을 못 읽었다 (rc=$rc) — 멈춘다 · $RUNS/codex_$key.err 를 봐 주세요"; return 9; fi
  local d; d=$(usd $tk)
  printf '%s\t%s\t%s\t%s\n' "$key" "$tk" "$rc" "${d:-}" >> "$COSTS"
  echo "   끝 rc=$rc · 토큰 (입력 캐시 출력) $(tr '\t' ' ' <<< "$tk")${d:+ · 어림 \$$d}"
  [ -f "$RUNS/codex_${key}_last.txt" ] && tail -8 "$RUNS/codex_${key}_last.txt"
  return 0
}

run_openai() {  # p key 주석 제목 서지 → 도우미 rc (0 = digest 씀) · 돈을 쓰는 호출을 했거나 이어 기다렸으면 전역 RAN=1
  local p="$1" key="$2" f b ap=() a=() rc u
  for f in "${pdfs[@]}"; do   # digest 의 PDF 경로가 저장소 사본을 가리키게 — collect · collect_archive 가 복사해 둔 것을 쓴다
    b=$(basename "$f")
    if [ -n "${ARCH[$p]:-}" ] && [ -f "$ROOT/litdb/inbox/space_archive/$b" ]; then ap+=("$ROOT/litdb/inbox/space_archive/$b")
    elif [ -z "${ARCH[$p]:-}" ] && [ -f "$ROOT/litdb/inbox/$b" ]; then ap+=("$ROOT/litdb/inbox/$b")
    else ap+=("$f"); fi
  done
  [ "${#ap[@]}" -gt 0 ] || { echo "== $key 본문 PDF 없음 (API 엔진은 PDF 만 보낸다) · 건너뜀"; return 0; }
  [ -n "$HELPER" ] && [ -f "$HELPER" ] || { echo "■ openai_digest.py 를 못 찾았다 (실행기 옆 · tools/litdb · HELPER=) — 멈춘다"; return 8; }
  if [ -z "${NOEXTRACT:-}" ]; then   # API 는 도구를 못 돌린다 — 그림은 실행기가 자른다 (돈 안 듦 · DRY 에서도)
    "$PYX" -W ignore "$EXTRACTOR" --slug "$key" --pdf "${ap[@]}" --clean > "$RUNS/openai_$key.extract.log" 2>&1 \
      || { echo "■ $key 그림 자르기 실패 — 멈춘다 · $RUNS/openai_$key.extract.log"; tail -3 "$RUNS/openai_$key.extract.log"; return 8; }
    echo "   그림 자르기: $(grep -c '"file"' "$ROOT/litdb/figures/$key/figures.json" 2>/dev/null || echo 0) 장 · $RUNS/openai_$key.extract.log"
  fi
  a=(run --root "$ROOT" --runs "$RUNS" --slug "$key" --title "$4" --venue "$5" --note "SI · 부속:${SI:- 없음}"
     --model "$MODEL" --effort "$EFFORT" --max-output "$MAXOUT" --figures-dir "$ROOT/litdb/figures/$key")
  if [ "$PROFILE" = litdb ]; then a+=(--profile litdb); [ -n "${PURPOSE:-}" ] && a+=(--purpose "$PURPOSE"); else a+=(--space "$3"); fi
  for f in "${ap[@]}"; do a+=(--pdf "$f"); done
  [ -n "${PDF_MODE:-}" ] && a+=(--pdf-mode "$PDF_MODE")
  [ -n "${IMG_MAX:-}" ] && a+=(--img-max "$IMG_MAX")
  [ -n "${IMG_MB:-}" ] && a+=(--img-mb "$IMG_MB")
  [ -n "${FRESH:-}" ] && a+=(--fresh)
  [ -n "${DRY:-}" ] && a+=(--dry)
  echo "== $key 시작 $(date '+%m-%d %T') · OpenAI API · 모델 $MODEL · 추론 $EFFORT · 출력 상한 $MAXOUT${DRY:+ · DRY (안 보냄)}"
  "$PYX" -I -W ignore "$HELPER" "${a[@]}" 2>&1 | tee "$RUNS/openai_$key.log"; rc=${PIPESTATUS[0]}
  [ -z "${DRY:-}" ] && [ -f "$RUNS/openai_$key.state.json" ] && RAN=1
  u=$(grep -a '^USAGE' "$RUNS/openai_$key.log" | tail -1)
  if [ -n "$u" ]; then
    local tag i ca o r st id nw d=""
    IFS=$'\t' read -r tag i ca o r st id nw <<< "$u"
    if [ "$tag" = USAGE_UNKNOWN ]; then st="$i"; id="$ca"; i="?"; ca="?"; o="?"; r="?"; fi
    if ! awk -F'\t' -v id="$id" '$8==id{f=1} END{exit !f}' "$COSTS" 2>/dev/null; then   # 같은 응답은 한 번만 적는다 (재개 · 재검사)
      [ "$i" != "?" ] && d=$(usd "$i" "$ca" "$o")
      printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$key" "$i" "$ca" "$o" "$rc" "${d:-}" "$r" "$id" >> "$COSTS"
    fi
    echo "   끝 rc=$rc · 토큰 (입력 캐시 출력 · 그중 추론) $i $ca $o · $r${d:+ · 어림 \$$d}"
  fi
  return "$rc"
}

openai_max() {  # 가격도 토큰 상한도 없으면 브레이크가 없다 → 한 번에 1 편 (안내는 stderr)
  if [ -z "${TOKCAP:-}" ] && { [ -z "${PRICE_IN:-}" ] || [ -z "${PRICE_OUT:-}" ]; }; then
    [ "$MAX" -gt 1 ] && echo "■ 가격 (PRICE_IN · PRICE_OUT) 도 TOKCAP 도 없다 — 브레이크가 없으니 이번엔 1 편만" >&2
    echo 1
  else
    echo "$MAX"
  fi
}

brake() {  # 0 = 멈춰야 함
  [ -f "$COSTS" ] || return 1
  if [ -n "${TOKCAP:-}" ]; then
    awk -F'\t' -v cap="$TOKCAP" '{s+=$2+$4} END{exit !(s>=cap)}' "$COSTS" && { echo "■ 토큰 브레이크 — 누적이 TOKCAP $TOKCAP 이상"; return 0; }
  fi
  if [ -n "${PRICE_IN:-}" ] && [ -n "${PRICE_OUT:-}" ]; then
    awk -F'\t' -v cap="$CAP_USD" '{if($6!=""){s+=$6; if($6>m)m=$6}} END{r=m*1.25; if(r<3)r=3; exit !(s+r>cap)}' "$COSTS" \
      && { echo "■ 달러 브레이크 — 쓴 돈 + 여유가 CAP_USD \$$CAP_USD 를 넘는다"; return 0; }
  fi
  return 1
}

selftest() {
  local T ok=0 bad=0; T=$(mktemp -d)
  chk() { if eval "$2"; then ok=$((ok+1)); else bad=$((bad+1)); echo "  ✗ $1"; fi; }
  mkdir -p "$T/q" "$T/root/litdb/papers"; local TROOT="$T/root"   # run_one · main 시험용 빈 저장소 (실제 digest 유무와 무관하게)
  cat > "$T/fakehelper.py" <<'PY'
import os, sys
a = sys.argv[1:]
runs, slug = a[a.index("--runs") + 1], a[a.index("--slug") + 1]
if "--dry" not in a:
    open(os.path.join(runs, "openai_%s.state.json" % slug), "w").write("{}")
open(os.path.join(runs, "args_%s.txt" % slug), "w").write("\n".join(a))
u = os.environ.get("FAKE_USAGE", "")
if u:
    print(u.replace("|", "\t"))
sys.exit(int(os.environ.get("FAKE_RC", "0")))
PY
  printf 'import os, sys\nsys.exit(int(os.environ.get("FAKE_XRC", "0")))\n' > "$T/fakeextract.py"
  : > "$T/q/9z. Main paper.pdf"; : > "$T/q/9z. Sup) Main paper.pdf"; : > "$T/q/9z. Sup2) data.zip"
  : > "$T/q/V99 doc1.pdf"; : > "$T/q/V99 doc2.pdf"; : > "$T/q/V99 movie.mp4"
  KEY[9z]=miyazawa2025_iss_assb_demo; KEY[V99]=ascend_horizon; KEY[8x]=no_such_key_2026
  local oldQ="$Q"; Q="$T/q"; NOCOPY=1
  collect 9z; chk "본문 1 · SI 2 (PDF + zip)" '[ "$(grep -o "litdb/inbox/" <<< "$MAIN" | wc -l)" = 1 ] && [ "$(grep -o "litdb/inbox/" <<< "$SI" | wc -l)" = 2 ]'
  collect V99; chk "문서 본문 PDF 2 · 영상은 안 봄 표시" '[ "$(grep -o "\.pdf" <<< "$MAIN" | wc -l)" = 2 ] && grep -q "영상 · 안 봄" <<< "$SI"'
  chk "자료 없는 번호는 1 (음성)" '! collect 7q'
  chk "주석 값은 읽기 목록에서 (꼴 · claim 고정값)" 'meta miyazawa2025_iss_assb_demo | sed -n 1p | grep -qE "^scenario=[A-E,]* · hyp=[H0-9,]* · claim=V01,V02$"'
  chk "목록에 없는 key 는 실패 (음성)" '! meta no_such_key_2026 >/dev/null 2>&1'
  chk "meta 4 줄째 = 기획 파일 이름" '[ "$(meta nasa_jpl_d101146_energy_storage | sed -n 4p)" = "nasa_jpl_d101146_energy_storage.pdf" ]'
  local oldQA="$QA"; QA="$T/qa"; mkdir -p "$QA"; : > "$QA/nasa_jpl_d101146_energy_storage.pdf"
  chk "기획 묶음: QA 의 PDF 를 본문으로" 'collect_archive nasa_jpl_d101146_energy_storage "nasa_jpl_d101146_energy_storage.pdf" && grep -q "space_archive/nasa_jpl_d101146_energy_storage.pdf" <<< "$MAIN" && [ "${#APDF[@]}" = 1 ]'
  chk "기획 묶음: 파일이 없으면 1 (음성)" '! collect_archive perseverance_ingenuity_battery "perseverance_ingenuity_battery.pdf"'
  QA="$oldQA"
  collect 9z; chk "지시문에 표지 · 금지 · 작성 줄이 다 있다" 'prompt miyazawa2025_iss_assb_demo "scenario=B,C · hyp=H1,H3 · claim=V01,V02" t v | grep -q "<!-- space: scenario=B,C · hyp=H1,H3 · claim=V01,V02 -->" && prompt k c t v | grep -q "git 은 건드리지 않는다" && prompt k c t v | grep -q "작성: Codex CLI" && prompt k c t v | grep -q "(a) 시나리오" && prompt k c t v | grep -q "열지 않았으면" && ! prompt k c t v | grep -q "OpenAI API"'
  printf '%s\n' '{"type":"turn.completed","usage":{"input_tokens":100,"cached_input_tokens":40,"output_tokens":7}}' \
                '{"type":"turn.completed","usage":{"input_tokens":50,"cached_input_tokens":0,"output_tokens":3}}' > "$T/a.jsonl"
  chk "토큰 합 (turn.completed 두 번)" '[ "$(toks "$T/a.jsonl")" = "$(printf "150\t40\t10")" ]'
  printf '%s\n' '{"type":"item.completed","item":{"text":"no usage here"}}' > "$T/b.jsonl"
  chk "토큰이 없으면 빈 값 → 브레이크 (음성)" '[ -z "$(toks "$T/b.jsonl")" ]'
  chk "없는 파일도 빈 값 (음성)" '[ -z "$(toks "$T/none.jsonl")" ]'
  chk "가격 넣으면 달러 어림" '[ "$(PRICE_IN=2 PRICE_CACHED=1 PRICE_OUT=10 usd 1000000 500000 100000)" = "2.5000" ]'
  local PYF="${PYFITZ:-$HOME/.venvs/litdb/bin/python3}"
  if "$PYF" -I -c "import fitz" 2>/dev/null; then
    "$PYF" -I -W ignore - "$T" <<'PY'
import sys, fitz
t = sys.argv[1]
for name, txt, col in (("hot.pdf", "MAY CONTAIN U.S. EXPORT-CONTROLLED DATA – PROPRIETARY", (0.95, 0.95, 0.95)),
                       ("cold.pdf", "Approved for public release; distribution is unlimited.", (0, 0, 0)),
                       ("cui.pdf", "Yuhan Wu, Lang Huang & Guanglei Cui, Qingdao", (0, 0, 0)),
                       ("jpl.pdf", "This document has been reviewed and determined not to contain export controlled technical data.", (0, 0, 0))):
    d = fitz.open(); pg = d.new_page(); pg.insert_text((72, 72), txt, fontsize=5, color=col); d.save(f"{t}/{name}")
PY
    chk "표지 있는 PDF (거의 흰 글자) → 보류 0" 'marks "$T/hot.pdf" >/dev/null; [ $? -eq 0 ]'
    chk "공개 배포 문구만 있는 PDF → 없음 1 (음성)" 'marks "$T/cold.pdf" >/dev/null; [ $? -eq 1 ]'
    chk "저자 이름 Cui 는 CUI 가 아니다 → 없음 1" 'marks "$T/cui.pdf" >/dev/null; [ $? -eq 1 ]'
    chk "'수출통제 자료 없음' 승인 문장 → 없음 1" 'marks "$T/jpl.pdf" >/dev/null; [ $? -eq 1 ]'
    : > "$T/broken.pdf"
    chk "열 수 없는 PDF → 검사 못 함 (멈춤 · 음성)" 'marks "$T/broken.pdf" >/dev/null; r=$?; [ $r -ne 0 ] && [ $r -ne 1 ]'
    # 실행 경로: 표지 있으면 Codex 를 안 부르고 hold.txt 를 남긴 채 0 · 검사를 못 하면 8 (멈춤)
    local oldR="$RUNS"; RUNS="$T/runs"; mkdir -p "$RUNS"; cp "$T/hot.pdf" "$T/q/9h. hot.pdf"; KEY[9h]=ascend_horizon
    chk "run_one: 표지 있는 편은 보류 (hold.txt · 지시문 없음)" 'ROOT="$TROOT" run_one 9h >/dev/null; [ $? -eq 0 ] && [ -s "$RUNS/codex_ascend_horizon.hold.txt" ] && [ ! -f "$RUNS/codex_ascend_horizon.prompt.txt" ]'
    chk "run_one: 검사를 못 하면 8 · 지시문 없음 (음성)" 'rm -f "$RUNS"/codex_ascend_horizon.*; printf "#!/bin/sh\nexit 4\n" > "$T/fakepy"; chmod +x "$T/fakepy"; (ROOT="$TROOT" PYFITZ="$T/fakepy" run_one 9h >/dev/null 2>&1); r=$?; [ $r -eq 8 ] && [ ! -f "$RUNS/codex_ascend_horizon.prompt.txt" ]'
    chk "run_one (openai): 표지 있는 편은 보류 · 도우미 안 부름" 'rm -f "$RUNS"/*ascend_horizon*; (ROOT="$TROOT" ENGINE=openai HELPER="$T/fakehelper.py" EXTRACTOR="$T/fakeextract.py" PYX=python3 run_one 9h >/dev/null 2>&1); r=$?; [ $r -eq 0 ] && [ -s "$RUNS/openai_ascend_horizon.hold.txt" ] && ! compgen -G "$RUNS/args_*" >/dev/null'
    RUNS="$oldR"
  else
    echo "  (PyMuPDF 없음 — 표지 검사 시험 셋 건너뜀 · 실제 실행은 이 때 멈춘다)"; bad=$((bad+1))
  fi
  # OpenAI 엔진 (가짜 도우미 · 가짜 추출기 — 저장소 litdb/figures 와 _sources.json 을 안 건드린다)
  local oldR2="$RUNS" oldH="$HELPER" oldX="$EXTRACTOR" oldP="$PYX" oldE="$ENGINE" oldC2="$COSTS" r
  RUNS="$T/oruns"; mkdir -p "$RUNS"; COSTS="$RUNS/openai_costs.tsv"; ENGINE=openai; PYX=python3
  HELPER="$T/fakehelper.py"; EXTRACTOR="$T/fakeextract.py"
  collect 9z; local pdfs=("$T/q/9z. Main paper.pdf") A="$T/oruns/args_miyazawa2025_iss_assb_demo.txt"
  RAN=""; FAKE_USAGE="USAGE|10|2|5|1|completed|resp_t1|new" FAKE_RC=0 run_openai 9z miyazawa2025_iss_assb_demo "scenario=B · hyp=H1 · claim=V01" t v >/dev/null; r=$?
  chk "openai: rc 0 · 비용 한 줄 (응답 id 8 칸) · RAN" '[ $r -eq 0 ] && [ "$(wc -l < "$COSTS")" = 1 ] && [ "$(cut -f8 "$COSTS")" = resp_t1 ] && [ "$(cut -f2,4 "$COSTS")" = "$(printf "10\t5")" ] && [ -n "$RAN" ]'
  chk "openai: 도우미에 space · PDF · 그림 폴더 · 출력 상한을 넘김" 'grep -qx "scenario=B · hyp=H1 · claim=V01" "$A" && grep -qx "$T/q/9z. Main paper.pdf" "$A" && grep -qx -- "--figures-dir" "$A" && grep -qx "$MAXOUT" "$A"'
  FAKE_USAGE="USAGE|10|2|5|1|completed|resp_t1|resumed" FAKE_RC=0 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null
  chk "openai: 같은 응답 id 는 두 번 안 적는다 (재개)" '[ "$(wc -l < "$COSTS")" = 1 ]'
  FAKE_USAGE="USAGE|20|0|7|3|completed|resp_t2|new" FAKE_RC=6 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null; r=$?
  chk "openai: 형식 실패 rc 6 도 비용은 적는다 (rc 칸 6)" '[ $r -eq 6 ] && [ "$(tail -1 "$COSTS" | cut -f5,8)" = "$(printf "6\tresp_t2")" ]'
  FAKE_USAGE="" FAKE_RC=4 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null; r=$?
  chk "openai: 생성 거절 rc 4 → 비용 줄 없음 (음성)" '[ $r -eq 4 ] && [ "$(wc -l < "$COSTS")" = 2 ]'
  FAKE_USAGE="USAGE_UNKNOWN|completed|resp_t3" FAKE_RC=9 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null; r=$?
  chk "openai: 토큰 못 읽음 rc 9 · ? 로 적음" '[ $r -eq 9 ] && [ "$(tail -1 "$COSTS" | cut -f2,8)" = "$(printf "?\tresp_t3")" ]'
  rm -f "$RUNS"/args_*
  FAKE_XRC=1 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null; r=$?
  chk "openai: 그림 자르기 실패 → rc 8 · 도우미 안 부름 (음성)" '[ $r -eq 8 ] && ! compgen -G "$RUNS/args_*" >/dev/null'
  HELPER="$T/none.py"; run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null; r=$?
  chk "openai: 도우미 없음 → rc 8 (음성)" '[ $r -eq 8 ]'
  HELPER="$T/fakehelper.py"; RAN=""; rm -f "$RUNS"/openai_*.state.json
  DRY=1 FAKE_RC=0 run_openai 9z miyazawa2025_iss_assb_demo c t v >/dev/null
  chk "openai: DRY 는 --dry 를 넘기고 RAN 없음" 'grep -qx -- "--dry" "$A" && [ -z "$RAN" ]'
  chk "openai: 가격 · TOKCAP 없으면 1 편 · 있으면 MAX 그대로" '[ "$(MAX=5 openai_max 2>/dev/null)" = 1 ] && [ "$(MAX=5 TOKCAP=9 openai_max)" = 5 ] && [ "$(MAX=5 PRICE_IN=1 PRICE_OUT=2 openai_max)" = 5 ]'
  chk "openai (space): --space 를 넘기고 --profile litdb 는 안 넘김" 'grep -qx -- "--space" "$A" && ! grep -qx -- "litdb" "$A"'
  # litdb 프로필 (2026-11-30): 목록 → 폴더의 '<key>. *' (본문 + SI 둘 다 PDF 로) → 도우미 --profile litdb · --purpose · --space 없음
  mkdir -p "$T/ql"; : > "$T/ql/9L. Main lit.pdf"; : > "$T/ql/9L. Sup) Main lit.pdf"
  printf '{"items": [{"key": "9L", "slug": "toy_litdb_2026", "title": "Toy  lit", "venue": "J. 2026", "purpose": "압력 · 조성", "dir": "%s"},\n {"key": "9M", "slug": "Bad Slug", "title": "x"}]}\n' "$T/ql" > "$T/l.json"
  chk "lmeta: slug · 제목 (공백 정리) · 목적 · 폴더" '[ "$(LIST_JSON="$T/l.json" lmeta 9L | sed -n 1p)" = toy_litdb_2026 ] && [ "$(LIST_JSON="$T/l.json" lmeta 9L | sed -n 2p)" = "Toy lit" ] && [ "$(LIST_JSON="$T/l.json" lmeta 9L | sed -n 5p)" = "$T/ql" ]'
  chk "lmeta: 없는 key · 틀린 slug 는 실패 (음성)" '! (LIST_JSON="$T/l.json" lmeta 9Z >/dev/null) && ! (LIST_JSON="$T/l.json" lmeta 9M >/dev/null)'
  chk "lkeys: 목록 순서" '[ "$(LIST_JSON="$T/l.json" lkeys)" = "9L 9M" ]'
  rm -f "$RUNS"/args_*
  (PROFILE=litdb LIST_JSON="$T/l.json" ROOT="$TROOT" NOMARKCHECK=1 FAKE_RC=0 run_one 9L >/dev/null 2>&1); r=$?
  local AL="$RUNS/args_toy_litdb_2026.txt"
  chk "litdb run_one: rc 0 · --profile litdb · --purpose · --space 없음" '[ $r -eq 0 ] && grep -qx -- "--profile" "$AL" && grep -qx litdb "$AL" && grep -qx -- "--purpose" "$AL" && grep -qx "압력 · 조성" "$AL" && ! grep -qx -- "--space" "$AL"'
  chk "litdb run_one: 본문 · SI 둘 다 PDF 로 · 제목 · 서지" 'grep -qx "$T/ql/9L. Main lit.pdf" "$AL" && grep -qx "$T/ql/9L. Sup) Main lit.pdf" "$AL" && grep -qx "Toy lit" "$AL" && grep -qx "J. 2026" "$AL"'
  rm -f "$RUNS"/args_*
  (PROFILE=litdb LIST_JSON="$T/l.json" ROOT="$TROOT" NOMARKCHECK=1 run_one 9Z >/dev/null 2>&1); r=$?
  chk "litdb run_one: 목록에 없는 key 는 rc 3 · 도우미 안 부름 (음성)" '[ $r -eq 3 ] && ! compgen -G "$RUNS/args_*" >/dev/null'
  (PROFILE=litdb LIST_JSON="$T/l.json" ROOT="$TROOT" ENGINE=codex OPENAI_API_KEY=x NOMARKCHECK=1 main 9L >/dev/null 2>&1); r=$?
  chk "litdb main: ENGINE=codex 면 rc 2 · 도우미 안 부름 (음성)" '[ $r -eq 2 ] && ! compgen -G "$RUNS/args_*" >/dev/null'
  (PROFILE=litdb LIST_JSON="$T/l.json" ROOT="$TROOT" ENGINE=openai OPENAI_API_KEY=x TOKCAP=999999 NOMARKCHECK=1 FAKE_RC=0 main >/dev/null 2>&1)
  chk "litdb main: 인자 없으면 목록 순서 (9L 돌고 9M 에서 멈춤)" '[ -f "$AL" ]'
  rm -f "$RUNS"/args_* "$RUNS"/openai_*.state.json "$COSTS"
  # main 고리: digest 없는 실제 목록 key 두 편 (가짜 PDF · 표지 검사 건너뜀)
  : > "$T/q/9a. a.pdf"; : > "$T/q/9b. b.pdf"; KEY[9a]=ascend_horizon; KEY[9b]=nasa_spears_2026
  rm -f "$RUNS"/args_* "$RUNS"/openai_*.state.json "$COSTS"
  (ROOT="$TROOT" ENGINE=openai OPENAI_API_KEY=x TOKCAP=999999 NOMARKCHECK=1 FAKE_RC=6 FAKE_USAGE="USAGE|1|0|1|0|completed|resp_m1|new" main 9a 9b >/dev/null 2>&1)
  chk "openai main: rc 6 이면 다음 편으로 안 간다" '[ -f "$RUNS/args_ascend_horizon.txt" ] && [ ! -f "$RUNS/args_nasa_spears_2026.txt" ]'
  rm -f "$RUNS"/args_* "$RUNS"/openai_*.state.json "$COSTS"
  (ROOT="$TROOT" ENGINE=openai OPENAI_API_KEY=x MAX=5 NOMARKCHECK=1 FAKE_RC=0 FAKE_USAGE="USAGE|1|0|1|0|completed|resp_m2|new" main 9a 9b >/dev/null 2>&1)
  chk "openai main: 가격 · TOKCAP 없으면 MAX=5 여도 1 편만" '[ -f "$RUNS/args_ascend_horizon.txt" ] && [ ! -f "$RUNS/args_nasa_spears_2026.txt" ]'
  rm -f "$RUNS"/args_* "$RUNS"/openai_*.state.json "$COSTS"
  (ROOT="$TROOT" ENGINE=openai OPENAI_API_KEY=x TOKCAP=999999 NOMARKCHECK=1 FAKE_RC=0 main 9a 9b >/dev/null 2>&1)
  chk "openai main: 브레이크 있으면 두 편 다" '[ -f "$RUNS/args_ascend_horizon.txt" ] && [ -f "$RUNS/args_nasa_spears_2026.txt" ]'
  rm -f "$RUNS"/args_*
  (unset OPENAI_API_KEY; ROOT="$TROOT" ENGINE=openai NOMARKCHECK=1 main 9a >/dev/null 2>&1); r=$?   # 사용자가 키를 넣은 셸에서 돌려도 같은 시험
  chk "openai main: 키 없으면 rc 3 · 도우미 안 부름 (음성)" '[ $r -eq 3 ] && ! compgen -G "$RUNS/args_*" >/dev/null'
  RUNS="$oldR2"; EXTRACTOR="$oldX"; ENGINE="$oldE"; COSTS="$oldC2"; HELPER="$oldH"; PYX="$oldP"
  if [ -n "$HELPER" ] && [ -f "$HELPER" ]; then
    chk "도우미 selftest (가짜 로컬 서버 · 양성 + 음성)" '"$PYX" -I -W ignore "$HELPER" --selftest >/dev/null 2>&1'
  else
    echo "  (openai_digest.py 없음 — 도우미 selftest 건너뜀 · ENGINE=openai 는 이때 멈춘다)"
  fi
  local oldC="$COSTS"; COSTS="$T/c.tsv"
  printf 'k1\t100\t0\t50\t0\t1.00\nk2\t100\t0\t50\t0\t2.00\n' > "$COSTS"
  chk "달러 브레이크: 3 + 여유 3 > 5 → 멈춤" '(PRICE_IN=1 PRICE_OUT=1 CAP_USD=5 brake >/dev/null)'
  chk "달러 브레이크: 한도 넉넉하면 안 멈춤 (음성)" '! (PRICE_IN=1 PRICE_OUT=1 CAP_USD=50 brake >/dev/null)'
  chk "토큰 브레이크: 300 ≥ 250 → 멈춤" '(TOKCAP=250 brake >/dev/null)'
  COSTS="$oldC"; Q="$oldQ"; unset NOCOPY
  rm -rf "$T"
  echo "selftest $ok/$((ok+bad))"
  [ "$bad" -eq 0 ]
}

main() {
  if [ "${1:-}" = "--selftest" ]; then selftest; exit $?; fi
  if [ "$PROFILE" = litdb ] && [ "$ENGINE" != openai ]; then
    echo "PROFILE=litdb 는 ENGINE=openai 만 된다 (codex 지시문은 우주 판)"; exit 2
  fi
  cd "$ROOT" || exit 1
  mkdir -p "$RUNS" litdb/inbox
  if [ -z "${DRY:-}" ]; then
    if [ "$ENGINE" = codex ]; then
      command -v codex >/dev/null || { echo "codex 가 없다 — npm 으로 먼저 설치"; exit 1; }
    else
      [ -n "${OPENAI_API_KEY:-}" ] || { echo "OPENAI_API_KEY 가 없다 — read -rs OPENAI_API_KEY 로 넣고 export (화면에 안 보인다 · 파일에 쓰지 않는다)"; exit 3; }
      MAX=$(openai_max)
    fi
    export PATH="$HOME/.venvs/litdb/bin:$PATH"
  fi
  local order="${*:-$DEFAULT_ORDER}" n=0 p rc
  [ "$PROFILE" = litdb ] && [ -z "$*" ] && order=$(lkeys)
  [ "$order" = "archive" ] && order="$ARCH_ORDER"
  for p in $order; do
    [ "$n" -ge "$MAX" ] && break
    if [ -z "${DRY:-}" ] && brake; then break; fi
    RAN=""
    run_one "$p"; rc=$?
    if [ "$ENGINE" = openai ]; then
      [ -n "$RAN" ] && n=$((n+1))
      [ "$rc" -eq 0 ] || { echo "■ $p rc=$rc — 멈춘다 (openai 엔진은 0 이 아니면 다음 편으로 안 간다)"; break; }
      continue
    fi
    [ "$rc" -eq 9 ] || [ "$rc" -eq 3 ] || [ "$rc" -eq 8 ] && break
    [ -f "$RUNS/codex_${KEY[$p]:-${ARCH[$p]:-x}}.jsonl" ] && [ -z "${DRY:-}" ] && n=$((n+1))
  done
  [ -f "$COSTS" ] && { echo "== 기록 ($COSTS):"; cat "$COSTS"; }
}

main "$@"
