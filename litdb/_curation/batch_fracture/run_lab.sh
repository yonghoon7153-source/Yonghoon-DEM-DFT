#!/usr/bin/env bash
# litdb 누적 묶음 '취성 파괴 · DEM-DFT' (Claude API · lab · 2026-12-07~) — inbox 에 넣은 PDF 중 digest 가 아직 없는 키만 돈다.
#   사용자가 PDF 를 litdb/inbox/batch_fracture/ 에 넣는다: 본문 '<키>. <제목>.pdf' · SI '<키>. Sup) <제목>.pdf'
#   (키 = litdb/_curation/api_litdb_list_fracture.json 의 key · 12-07 읽기 목록 번호 · 업로드식 이름 '1._Sup_…' 도 ⓪ 이 고쳐 준다)
#   cd ~/wt_litdb_gaps && bash litdb/_curation/batch_fracture/run_lab.sh 2>&1 | tee ~/litdb_fracture_$(date +%m%d_%H%M).log
# 흐름: ⓪ 이름 정리 → ① 키 고르기 (본문 있음 · digest 없음 · slug 가 TODO_ 아님) → ② 16 MB 넘는 PDF 그림만 줄인 사본 → ③ selftest 둘
#   → ④ digest (편마다 · 출력 상한에서 끊기면 그 편만 이어 쓰기 최대 2 번) → ⑤ ZIP (PDF 없음 · 키 흔적 검사) → ⑥ 이번 결과를
#   _api_runs/out_<시각>/ 로 옮긴다 (worktree 를 다음 판으로 올릴 때 추적 파일과 안 겹치게 · 다음 실행은 거기 있는 slug 도 건너뛴다).
# 키 = 셸의 ANTHROPIC_API_KEY (파일 · 명령 줄에 안 쓴다). TEST=1 = 키 없이 DRY (보내지 않음 · ZIP 이름에 _test · ⑥ 안 옮김).
# 엔진은 Claude API 하나다 (1저자 12-07 '확실하게 claude api로만'): ENGINE=anthropic · MODEL=claude-opus-5-5 를 여기서 고정하고 (셸에 남은 MODEL ·
#   ENGINE 을 덮는다) OpenAI 키는 이 실행에서 지운다 · 편마다 장부의 model 열이 claude- 로 시작하는지 보고 아니면 멈춘다.
# 보류 (배포 제한 표지 후보) 는 그 편만 건너뛰고 다음 편으로 간다 — 목록의 mark_ok (걸린 곳을 보고 적은 이유) 가 있는 키는 표지 검사를 건너뛴다.
# 못 하는 것: 출력 상한 · 보류가 아닌 실패 (거절 · 형식 검사 · 키 · 네트워크) 는 잇지 않고 멈춘다 · 비용 상한은 실행기 CAP_USD 그대로 ·
#   slug 가 TODO_ 인 키는 돌지 않는다 (제1저자 확인 뒤 목록을 고친다) · 한 키에 본문 PDF 가 둘 이상이면 그 키를 건너뛴다.
# 셸에 남은 실행기 변수 (LIST_JSON · CONT · DRY · EFFORT · ABASE …) 는 받지 않는다 — 처음에 지우고 지운 이름을 찍는다
#   (12-07 lab: 12-06 때 쓴 LIST_JSON 이 셸에 남아 이 스크립트가 12-06 목록을 읽었다 · 시험 3/19). 목록 · inbox 경로는 고정이다.
# FRACTURE_TEST_RUNNER · FRACTURE_TEST_STAMP 는 시험용 (가짜 실행기 · 시각) · --status = 진행 화면 (키 · 돈 없이 · watch 용).
set -u
LEAKED=""
for v in ABASE AHELPER APRICES ASI CACHE_TTL CAP_USD CONT COUNT DRY EFFORT ENGINE EXTRACTOR FALLBACKS FRESH HELPER IMG_MAX IMG_MB \
         LIST_JSON MAX MAXOUT MODEL MODEL_SET NOCOPY NOEXTRACT NOMARKCHECK NOTITLECHECK OPENAI_API_KEY PDF_MODE PRICE_CACHED PRICE_IN \
         PRICE_OUT PROFILE PURPOSE Q QA SI TOKCAP ROOT RUNS INBOX RUNNER STAMP; do
  [ -n "${!v+x}" ] && LEAKED="$LEAKED $v"; unset "$v"
done
ROOT=$(pwd); I=litdb/inbox/batch_fracture; L=litdb/_curation/api_litdb_list_fracture.json
PY="${PYFITZ:-$HOME/.venvs/litdb/bin/python3}"; [ -x "$PY" ] || { echo "⛔ PyMuPDF 파이썬 없음 ($PY)"; exit 1; }
LIMIT=16000000; STAMP="${FRACTURE_TEST_STAMP:-$(date +%Y%m%d_%H%M)}"
[ -f "$L" ] && [ -f tools/litdb/run_space_codex.sh ] || { echo "⛔ 저장소 뿌리에서 돌린다 (목록 · 실행기 없음: $ROOT)"; exit 1; }
if [ "${1:-}" = --status ]; then   # 진행 화면 (돈 안 듦 · 키 필요 없음): watch -n 30 'cd ~/wt_litdb_gaps && bash litdb/_curation/batch_fracture/run_lab.sh --status'
  "$PY" -I - "$L" "$I" <<'PY'
import glob, json, os, re, sys, time
from pathlib import Path
L, d, R = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2]), Path("_api_runs")
rows, led = [], R / "anthropic_ledger.tsv"
if led.exists():
    ls = led.read_text(encoding="utf-8", errors="replace").splitlines()
    head = ls[0].split("\t") if ls else []
    rows = [dict(zip(head, ln.split("\t"))) for ln in ls[1:] if len(ln.split("\t")) >= len(head) > 0]
now, tot = time.time(), 0.0
hm = lambda t: time.strftime("%H:%M", time.localtime(t))
sf = R / "batch_fracture_state.json"          # 실행기가 편마다 쓰는 상태 (pid · 단계 · 키 · 시각) — 옛 판은 안 쓴다
try:
    state = json.loads(sf.read_text(encoding="utf-8")) if sf.exists() else {}
except ValueError:
    state = {}
def alive(pid):
    try:
        os.kill(int(pid), 0); return True
    except PermissionError:
        return True
    except (OSError, ValueError, TypeError):
        return False
run_alive = bool(state) and alive(state.get("pid"))
act = {it["slug"]: max((q.stat().st_mtime for q in R.glob(f"anthropic_{it['slug']}.*")), default=0) for it in L["items"]} if R.exists() else {}
def done(s):
    return (Path("litdb/papers") / f"{s}.md").exists() or bool(glob.glob(f"_api_runs/out_*/litdb/papers/{s}.md"))
def held(it):
    return (R / f"anthropic_{it['slug']}.hold.txt").exists() and not it.get("mark_ok")
if state.get("stage") == "digest" and run_alive:
    live, guess = state.get("slug"), False
elif not state:   # 상태 파일이 없으면 (옛 판) 그 편의 파일 (.log · .extract.log · .partial.md …) 가운데 가장 새 것의 시각으로 어림
    cand = [it["slug"] for it in L["items"] if act.get(it["slug"], 0) > now - 3 * 3600 and not done(it["slug"]) and not held(it)]
    live, guess = (max(cand, key=lambda x: act[x]) if cand else None), True
else:
    live, guess = None, False
since = state.get("since", now)
print(f"══ litdb 취성 파괴 묶음 · Claude API · {time.strftime('%m-%d %H:%M')} ══")
if not state:
    print("실행기  상태 파일 없음 — 옛 판으로 도는 중이면 '진행?' 은 파일 시각으로 어림한 것")
elif run_alive and state.get("stage") == "digest":
    print(f"실행기  돌고 있음 · 키 {state.get('key')} · {int((now - since) / 60)} 분째 (시작 {hm(since)})")
elif run_alive:
    print(f"실행기  돌고 있음 · 단계 {state.get('stage')} ({hm(since)})")
elif state.get("stage") == "끝":
    print(f"실행기  끝 ({hm(since)})" + (f" · 멈춘 키 {state['stopped']}" if state.get("stopped") else "") + (f" · 보류{state['held']}" if state.get("held") else ""))
else:
    print(f"⚠ 실행기가 멈췄다 — 마지막 단계 {state.get('stage')} · 키 {state.get('key') or '-'} · {hm(since)} (실행 로그 끝을 본다)")
cnt = {}
for it in L["items"]:
    k, s = it["key"], it["slug"]
    mine = [r for r in rows if r.get("slug") == s]
    usd = sum(float(r["usd_est"]) for r in mine if re.fullmatch(r"[0-9]+(\.[0-9]+)?", r.get("usd_est", "")))
    tot += usd
    last, model = (mine[-1].get("stop_reason", ""), mine[-1].get("model", "")) if mine else ("", "")
    pdf = any(q.suffix.lower() == ".pdf" and not re.match(rf"^{re.escape(k)}\. Sup\d*\) ", q.name) for q in d.glob(f"{k}. *"))
    if done(s): st = "끝"
    elif not re.fullmatch(r"[a-z0-9_]+", s): st = "자리표시 slug"
    elif not pdf: st = "PDF 없음"
    elif s == live: st = ("진행? " if guess else "진행 ") + f"(최근 {hm(act.get(s) or now)})"
    elif held(it): st = "보류"
    elif last == "max_tokens": st = "끊김 · 이어 쓰기"
    elif last and last != "end_turn": st = "멈춤"
    else: st = "대기"
    cnt[st.split()[0]] = cnt.get(st.split()[0], 0) + 1
    tail = (f" · {last}" if last else "") + (f" · ${usd:.2f}" if usd else "") + (f" · ⚠ 모델 {model}" if model and not model.startswith("claude-") else "")
    print(f"  {k:>2}  {st:<16} {s[:56]}{tail}")
print("합계  " + " · ".join(f"{a} {b}" for a, b in cnt.items()) + f" · 비용 어림 ${tot:.2f} (청구 정본 Console) · 장부 {len(rows)} 줄")
mains = [q for q in (R / f"anthropic_{it['slug']}.log" for it in L["items"]) if q.exists()]
pick = R / f"anthropic_{live}.log" if live and (R / f"anthropic_{live}.log").exists() else (max(mains, key=lambda q: q.stat().st_mtime) if mains else None)
if pick is not None:
    t = [x.strip() for x in pick.read_text(encoding="utf-8", errors="replace").splitlines() if x.strip()]
    print(f"최근 로그 {pick.name[10:60]} ({hm(pick.stat().st_mtime)}) — {t[-1][:140] if t else '(아직 빈 파일 — 요청을 보내고 답을 기다리는 중일 수 있다)'}")
PY
  exit 0
fi
[ -d "$I" ] || { echo "⛔ inbox 폴더 $I 가 없다 — mkdir -p $I 하고 PDF 를 넣는다"; exit 1; }
if [ -z "${TEST:-}" ] && [ -z "${ANTHROPIC_API_KEY:-}" ]; then echo "⛔ 키 없음 — 먼저: read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY"; exit 1; fi
export ENGINE=anthropic MODEL=claude-opus-5-5; unset OPENAI_API_KEY MODEL_SET
echo "== 엔진 Claude API (anthropic · $MODEL) 만 — OpenAI 키는 이 실행에서 지움 · 목록 $L · inbox $I"
[ -n "$LEAKED" ] && echo "== 셸에 남아 있던 변수를 이 실행에서 지움:$LEAKED"
[ -n "${TEST:-}" ] && echo "== TEST=1 — DRY (안 보냄 · 돈 안 듦)"

echo "== ⓪ 이름 정리 ($I · '<키>. <제목>.pdf' · '<키>. Sup) <제목>.pdf' · 영상 '<키>. Sup2) <제목>.mp4' 는 '영상 · 안 봄' 으로만 적힌다)"
"$PY" -I - "$I" <<'PY' || exit 1
import re, sys
from pathlib import Path
d = Path(sys.argv[1])
for p in sorted(d.iterdir()):
    if not p.is_file() or p.name.startswith("."):
        continue
    m = re.match(r"^(\d+)[ ._]+(.*)$", p.name)
    if not m:
        print(f"   ⚠ {p.name}: 앞에 키 번호가 없다 — 그대로 둔다 (돌지 않는다)"); continue
    k, rest = m.group(1), m.group(2)
    s = re.match(r"^[Ss]up(\d*)[)\] _.]+(.*)$", rest)
    new = f"{k}. Sup{s.group(1)}) {s.group(2)}" if s else f"{k}. {rest}"
    if new != p.name:
        q = d / new
        if q.exists():
            print(f"   ⚠ {p.name} → {new}: 같은 이름이 이미 있다 — 그대로 둔다"); continue
        p.rename(q); print(f"   {p.name} → {new}")
PY

echo "== ① 키 고르기 (목록 $L)"
KEYS=$("$PY" -I - "$L" "$I" <<'PY'
import json, re, sys
from pathlib import Path
L, d = json.load(open(sys.argv[1], encoding="utf-8")), Path(sys.argv[2])
root = Path(".")
done = {p.stem for p in (root / "litdb/papers").glob("*.md")} | {p.stem for p in root.glob("_api_runs/out_*/litdb/papers/*.md")}
keys = []
for it in L["items"]:
    k, s = it["key"], it["slug"]
    mains = [p for p in d.glob(f"{k}. *") if p.suffix.lower() == ".pdf" and not re.match(rf"^{k}\. Sup\d*\) ", p.name)]
    sis = [p for p in d.glob(f"{k}. Sup*) *") if p.suffix.lower() == ".pdf"]
    if not mains:
        continue
    tag = f"키 {k} ({s}) · 본문 {len(mains)} · SI {len(sis)}"
    if len(mains) > 1:
        print(f"   ⚠ {tag} — 본문 PDF 가 둘 이상 · 건너뜀", file=sys.stderr); continue
    if not re.fullmatch(r"[a-z0-9_]+", s):
        print(f"   ⏸ {tag} — slug 가 아직 자리표시 (TODO_) · 제1저자 확인 뒤 목록을 고친다 · 건너뜀", file=sys.stderr); continue
    if s in done:
        print(f"   ✓ {tag} — digest 있음 · 건너뜀", file=sys.stderr); continue
    print(f"   ▶ {tag}", file=sys.stderr); keys.append(k)
print(" ".join(keys))
PY
) || exit 1
[ -n "$KEYS" ] || { echo "   새로 돌 키가 없다 (본문 PDF 가 없거나 digest 가 이미 있다) — 끝"; exit 0; }
echo "   이번에 돌 키: $KEYS"

echo "== ② 16 MB 넘는 PDF → 그림 해상도만 줄인 사본 (원본 orig/)"
"$PY" -I -W ignore - "$I" "$LIMIT" <<'PY' || exit 1
import hashlib, shutil, sys
from pathlib import Path
d, lim = Path(sys.argv[1]), int(sys.argv[2])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for p in sorted(d.glob("*.pdf")) + sorted(d.glob("*.PDF")):
    if p.stat().st_size <= lim:
        continue
    o = d / "orig" / p.name
    if o.exists():
        print(f"   ⚠ {p.name}: orig/ 에 같은 이름이 있는데 큰 파일이 또 있다 — 그대로 둔다 (이 PDF 는 글 층만 간다)"); continue
    o.parent.mkdir(exist_ok=True); shutil.move(p, o)
    try:
        import pymupdf                                                  # 큰 PDF 가 있을 때만 (없으면 PyMuPDF 없이도 돈다)
        doc = pymupdf.open(o); t0 = [pg.get_text() for pg in doc]
        doc.rewrite_images(dpi_threshold=220, dpi_target=200, quality=80)
        tmp = p.with_suffix(".tmp"); doc.save(tmp, garbage=3, deflate=True)
        new = pymupdf.open(tmp); t1 = [pg.get_text() for pg in new]; new.close()
        if t0 != t1 or tmp.stat().st_size > lim:
            raise RuntimeError(f"글 층 같음 {t0 == t1} · 크기 {tmp.stat().st_size/1e6:.1f} MB")
        tmp.rename(p)
        print(f"   {p.name}: {o.stat().st_size/1e6:.1f} → {p.stat().st_size/1e6:.1f} MB · 쪽 {len(t1)} · 글 층 같음 · "
              f"sha256 원본 {sha(o)[:16]} → 사본 {sha(p)[:16]}")
    except Exception as e:                                            # noqa: BLE001
        p.with_suffix(".tmp").unlink(missing_ok=True)
        shutil.move(o, p); print(f"   ⚠ {p.name}: 줄이지 못함 ({e}) — 원본 그대로 (이 PDF 는 글 층만 간다)")
PY
mkdir -p _api_runs
state() { printf '{"pid": %d, "stage": "%s", "key": "%s", "slug": "%s", "since": %d, "stopped": "%s", "held": "%s"}\n' \
          "$$" "$1" "${2:-}" "${3:-}" "$(date +%s)" "${STOPPED:-}" "${HELD:-}" > _api_runs/batch_fracture_state.json; }   # --status 가 읽는다
state 준비
( cd "$I" && for f in *.pdf orig/*.pdf *.mp4 *.mov *.avi; do [ -e "$f" ] && echo "$(sha256sum "$f" | cut -c1-64)  $(stat -c %s "$f")  $f"; done ) > "_api_runs/batch_fracture_pdfs_$STAMP.txt" 2>/dev/null || true

echo "== ③ selftest (돈 안 듦)"
CLEAN=(env -u ENGINE -u MODEL -u MODEL_SET -u PROFILE -u LIST_JSON -u MAXOUT -u CONT -u DRY -u NOMARKCHECK)   # 실행기 selftest 는 셸 변수를 물려받아서 고정한 엔진 · 모델에 깨진다 (12-07 66/69)
A=$("${CLEAN[@]}" PYFITZ="$PY" bash tools/litdb/run_space_codex.sh --selftest 2>&1 | tail -1); echo "   실행기 $A"
E=$("${CLEAN[@]}" "$PY" -I tools/litdb/anthropic_digest.py --selftest 2>&1 | tail -1); echo "   엔진 $E"
for x in "$A" "$E"; do n=$(echo "$x" | grep -oE '[0-9]+/[0-9]+' | head -1); [ -n "$n" ] && [ "${n%/*}" = "${n#*/}" ] || { echo "⛔ selftest 가 다 통과하지 않았다"; exit 1; }; done

echo "== ④ digest $KEYS (Claude API · 출력 상한 128000 · 편마다 · 상한에 닿으면 그 편만 이어 쓰기 최대 2 번 · 보류는 건너뛰고 다음 편 · 그 밖의 실패는 거기서 멈춘다 · 편당 약 15–40 분)"
export PROFILE=litdb LIST_JSON="$L" MAXOUT=128000 PYFITZ="$PY"
RUNNER="${FRACTURE_TEST_RUNNER:-tools/litdb/run_space_codex.sh}"
field_of() { "$PY" -I -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); print(next(i for i in d["items"] if i["key"]==sys.argv[2]).get(sys.argv[3],""))' "$L" "$1" "$2"; }
last_col() { awk -F'\t' -v s="$1" -v c="$2" '$2==s {r=$c} END{print r}' _api_runs/anthropic_ledger.tsv 2>/dev/null; }   # 12 = model · 13 = stop_reason
last_stop() { last_col "$1" 13; }
run_k() { NOMARKCHECK="$NMC" bash "$RUNNER" "$k"; }   # 보류 면제 (mark_ok) 는 그 키에만
SLUGS=""; for k in $KEYS; do SLUGS="$SLUGS $(field_of "$k" slug)"; done
HELD=""; STOPPED=""
for k in $KEYS; do
  s=$(field_of "$k" slug); mok=$(field_of "$k" mark_ok); NMC=""; n=0; t0=$(date +%s); state digest "$k" "$s"
  [ -n "$mok" ] && { NMC=1; echo "   ⓘ 키 $k 배포 표지 검사 건너뜀 — 목록 mark_ok: ${mok:0:160}"; }
  if [ -n "${TEST:-}" ]; then DRY=1 run_k
  elif [ -f "_api_runs/anthropic_$s.partial.md" ] && [ "$(last_stop "$s")" = max_tokens ]; then
    n=1; echo "   ↻ $k 앞 실행이 출력 상한에서 끊겼다 — 이어 쓰기 1/2 (CONT=1)"; CONT=1 run_k
  else run_k; fi
  h="_api_runs/anthropic_$s.hold.txt"
  if [ -f "$h" ] && [ "$(stat -c %Y "$h")" -ge "$t0" ]; then
    HELD="$HELD $k"; echo "   ⏸ 키 $k 보류 — 배포 제한 표지 후보 ($h) · 다음 편으로 (걸린 곳을 보고 목록에 mark_ok 를 적으면 다음 실행에 돈다)"; continue
  fi
  [ -n "${TEST:-}" ] && continue
  while [ ! -f "litdb/papers/$s.md" ] && [ "$(last_stop "$s")" = max_tokens ] && [ -f "_api_runs/anthropic_$s.partial.md" ] && [ "$n" -lt 2 ]; do
    n=$((n + 1)); echo "   ↻ $k 출력 상한 — 이어 쓰기 $n/2 (CONT=1)"; CONT=1 run_k
  done
  [ -f "litdb/papers/$s.md" ] || { STOPPED="$k"; echo "■ $k digest 없음 — 멈춘다 (마지막 stop_reason '$(last_stop "$s")' · 장부에 이 편 기록이 없으면 응답 전 실패 · 로그 _api_runs/anthropic_$s.log)"; break; }
  m=$(last_col "$s" 12)
  case "$m" in claude-*) ;; *) STOPPED="$k"; echo "■ $k 장부의 모델이 '$m' — Claude API 가 아니면 멈춘다 (digest 는 _api_runs/anthropic_$s.not_claude.md 로 치움)"; mv "litdb/papers/$s.md" "_api_runs/anthropic_$s.not_claude.md"; break ;; esac
done

echo "== ⑤ 결과 ZIP"
F=(); got=""; miss=""
for s in $SLUGS; do
  if [ -f "litdb/papers/$s.md" ]; then echo "   ✓ $s — $(wc -l < "litdb/papers/$s.md") 줄"; F+=("litdb/papers/$s.md"); got="$got $s"; else echo "   ✗ $s — digest 없음"; miss="$miss $s"; fi
  [ -d "litdb/figures/$s" ] && F+=("litdb/figures/$s")
  for r in _api_runs/anthropic_"$s".*; do [ -e "$r" ] && F+=("$r"); done
done
[ -f _api_runs/anthropic_ledger.tsv ] && F+=(_api_runs/anthropic_ledger.tsv); F+=("_api_runs/batch_fracture_pdfs_$STAMP.txt" "$L")
if grep -rl 'sk-ant' "${F[@]}" 2>/dev/null; then echo "⛔ 키 흔적 — ZIP 을 만들지 않는다"; exit 1; fi
Z="$HOME/claude_batch_fracture_$STAMP${TEST:+_test}.zip"; rm -f "$Z"
if command -v zip >/dev/null; then zip -qr "$Z" "${F[@]}"; else "$PY" -I -c 'import sys,zipfile,os
z=zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED)
for a in sys.argv[2:]:
    for r,_,fs in (os.walk(a) if os.path.isdir(a) else [(os.path.dirname(a),[],[os.path.basename(a)])]):
        [z.write(os.path.join(r,f)) for f in fs]
z.close()' "$Z" "${F[@]}"; fi
echo "   ZIP $(du -h "$Z" | cut -f1) · sha256 $(sha256sum "$Z" | cut -c1-16) — $(command -v wslpath >/dev/null && wslpath -w "$Z" || echo "$Z") (PDF 없음 · 이걸 올려 준다)"

if [ -z "${TEST:-}" ] && [ -n "$got" ]; then
  echo "== ⑥ 이번 결과를 _api_runs/out_$STAMP/ 로 옮김 (worktree 를 다음 판으로 올릴 때 안 겹치게 · 다음 실행은 이 slug 를 건너뛴다)"
  for s in $got; do
    mkdir -p "_api_runs/out_$STAMP/litdb/papers" "_api_runs/out_$STAMP/litdb/figures"
    mv "litdb/papers/$s.md" "_api_runs/out_$STAMP/litdb/papers/"
    [ -d "litdb/figures/$s" ] && mv "litdb/figures/$s" "_api_runs/out_$STAMP/litdb/figures/"
    echo "   $s → _api_runs/out_$STAMP/"
  done
  # 그림 추출이 고친 출처 색인 (추적 파일) — 옛 항목은 그대로이고 새 항목만 늘었으면 사본을 남기고 되돌린다
  # (반입 때 메인 세션이 다시 만든다 · 다음 판 올리기와 안 부딪히게 · 옛 항목이 바뀌었으면 손대지 않는다)
  SJ=litdb/figures/_sources.json
  if git ls-files --error-unmatch "$SJ" >/dev/null 2>&1 && ! git diff --quiet -- "$SJ"; then
    if git show "HEAD:$SJ" > "_api_runs/out_$STAMP/_sources.head.json" 2>/dev/null && "$PY" -I -c 'import json,sys
a=json.load(open(sys.argv[1],encoding="utf-8")); b=json.load(open(sys.argv[2],encoding="utf-8"))
sys.exit(0 if isinstance(a,dict) and isinstance(b,dict) and all(k in b and b[k]==a[k] for k in a) else 1)' "_api_runs/out_$STAMP/_sources.head.json" "$SJ"; then
      cp "$SJ" "_api_runs/out_$STAMP/_sources.after.json" && git checkout -q -- "$SJ" && echo "   $SJ — 새 항목만 늘어 사본 (_api_runs/out_$STAMP/_sources.after.json) 을 두고 되돌림"
    else echo "   ⚠ $SJ 의 옛 항목이 바뀌었다 — 손대지 않는다 (다음 판 올리기 블록이 보관 뒤 되돌린다)"; fi
  fi
fi
[ -n "$HELD" ] && echo "   ⏸ 보류한 키:$HELD — _api_runs/anthropic_<slug>.hold.txt 의 걸린 곳을 메인 세션에 보낸다"
[ -n "$STOPPED" ] && echo "   ■ 키 $STOPPED 에서 멈췄다 — 그 뒤 키는 안 돌았다"
state 끝
[ -n "$miss" ] && echo "   ⚠ 빠진 편:$miss — 위 ■ · ⏸ 줄의 이유를 본다 · 다시 돌리면 끝난 편은 건너뛰고 끊긴 편은 이어 쓴다"
tail -4 _api_runs/anthropic_ledger.tsv 2>/dev/null | cut -c1-160
true
