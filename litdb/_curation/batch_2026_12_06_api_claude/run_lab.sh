#!/usr/bin/env bash
# litdb 12-06 묶음 (Claude API · lab) — 키 1 · 4 · 5 · 7 · 8 을 한 번에: PDF 확인 → 16 MB 넘는 본문은 그림 해상도만 줄인 사본
# → selftest 둘 → digest 다섯 편 (실패하면 실행기가 그 편에서 멈춘다) → 결과 ZIP (PDF 없음 · 키 흔적 검사).
# 돌리는 곳: lab ~/wt_litdb_gaps (대피 브랜치 worktree) · 키 = 셸의 ANTHROPIC_API_KEY (파일 · 명령 줄에 안 쓴다).
#   cd ~/wt_litdb_gaps && bash litdb/_curation/batch_2026_12_06_api_claude/run_lab.sh 2>&1 | tee ~/litdb_1206.log
# TEST=1 = 키 없이 DRY (보내지 않음 · ZIP 은 만들되 이름에 _test) — 이 세션에서 돌려 본 꼴.
# 못 하는 것: 출력 상한이 아닌 실패 (거절 · 형식 검사 · 키 · 네트워크) 는 잇지 않고 멈춘다 · 비용 상한은 실행기 CAP_USD 그대로.
# RUNNER= 는 시험용 (가짜 실행기로 이어 쓰기 길을 본다).
# 줄이는 까닭: 실행기는 본문 + SI 누적 16 MB · 100 쪽까지만 쪽 그림을 보낸다 — 넘으면 그 PDF 는 글 층만 간다 (7 번 본문 20.9 MB · 7 쪽).
#   줄인 사본 = PyMuPDF rewrite_images (220 dpi 넘는 그림만 200 dpi · JPEG 80) · 글 층 · 쪽 수가 같을 때만 쓴다 · 원본은 orig/.
set -u
ROOT=$(pwd); I=litdb/inbox/batch_20261206; L=litdb/_curation/api_litdb_list_20261206_evac.json
PY="${PYFITZ:-$HOME/.venvs/litdb/bin/python3}"; [ -x "$PY" ] || { echo "⛔ PyMuPDF 파이썬 없음 ($PY)"; exit 1; }
KEYS="1 4 5 7 8"; SIKEYS="5 7"; LIMIT=16000000
[ -f "$L" ] && [ -f tools/litdb/run_space_codex.sh ] || { echo "⛔ 저장소 뿌리에서 돌린다 (목록 · 실행기 없음: $ROOT)"; exit 1; }
if [ -z "${TEST:-}" ] && [ -z "${ANTHROPIC_API_KEY:-}" ]; then echo "⛔ 키 없음 — 먼저: read -rs ANTHROPIC_API_KEY && export ANTHROPIC_API_KEY"; exit 1; fi
SLUGS=$("$PY" -I -c 'import json,sys; print(" ".join(i["slug"] for i in json.load(open(sys.argv[1], encoding="utf-8"))["items"]))' "$L")

echo "== ① PDF ($I)"
for k in $KEYS; do
  m=(); s=()
  for f in "$I/$k. "*.pdf "$I/$k. "*.PDF; do [ -e "$f" ] || continue; case "$f" in "$I/$k. Sup)"*|"$I/$k. Sup"[0-9]")"*|"$I/$k. Sup"[0-9][0-9]")"*) s+=("$f");; *) m+=("$f");; esac; done
  [ "${#m[@]}" -eq 1 ] || { echo "⛔ 키 $k 본문 PDF ${#m[@]} 개 — '$k. <제목>.pdf' 하나여야 한다"; exit 1; }
  case " $SIKEYS " in *" $k "*) [ "${#s[@]}" -ge 1 ] || { echo "⛔ 키 $k SI 없음 — '$k. Sup) <제목>.pdf'"; exit 1; };; esac
  for f in "${m[@]}" "${s[@]}"; do printf '   %-6s %6.1f MB  %s\n' "$k" "$(($(stat -c %s "$f")/100000))e-1" "${f#$I/}"; done
done

echo "== ② 16 MB 넘는 PDF → 그림 해상도만 줄인 사본 (원본 orig/)"
"$PY" -I -W ignore - "$I" "$LIMIT" <<'PY' || exit 1
import hashlib, os, shutil, sys
from pathlib import Path
import pymupdf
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
        for q in (p.with_suffix(".tmp"),):
            q.unlink(missing_ok=True)
        shutil.move(o, p); print(f"   ⚠ {p.name}: 줄이지 못함 ({e}) — 원본 그대로 (이 PDF 는 글 층만 간다)")
PY
( cd "$I" && for f in *.pdf orig/*.pdf; do [ -e "$f" ] && echo "$(sha256sum "$f" | cut -c1-64)  $(stat -c %s "$f")  $f"; done ) > "$ROOT/_api_runs_pdfs_1206.txt" 2>/dev/null || true

echo "== ③ selftest (돈 안 듦)"
A=$(PYFITZ="$PY" bash tools/litdb/run_space_codex.sh --selftest 2>&1 | tail -1); echo "   실행기 $A"
E=$("$PY" -I tools/litdb/anthropic_digest.py --selftest 2>&1 | tail -1); echo "   엔진 $E"
for x in "$A" "$E"; do n=$(echo "$x" | grep -oE '[0-9]+/[0-9]+' | head -1); [ -n "$n" ] && [ "${n%/*}" = "${n#*/}" ] || { echo "⛔ selftest 가 다 통과하지 않았다"; exit 1; }; done

echo "== ④ digest $KEYS (Opus 5.5 · 출력 상한 128000 · 편마다 · 상한에 닿으면 그 편만 이어 쓰기 최대 2 번 · 실패하면 거기서 멈춘다 · 편당 약 15–25 분)"
export PROFILE=litdb ENGINE=anthropic LIST_JSON="$L" MAXOUT=128000 PYFITZ="$PY"
RUNNER="${RUNNER:-tools/litdb/run_space_codex.sh}"
# 12-06 첫 실행: 1 번이 출력 상한 (128,000 · 생각 78,233) 에 닿아 rc 5 → 실행기가 묶음 전체를 멈췄다. 이어 쓰기 (CONT=1) 는 한 편씩만 되고
#   이은 글이 또 끊기면 한 번 더 이을 수 있다 (anthropic_digest.py 머리) → 편마다 돌리고 마지막 기록의 stop_reason 이 max_tokens 일 때만 잇는다.
slug_of() { "$PY" -I -c 'import json,sys; d=json.load(open(sys.argv[1],encoding="utf-8")); print(next(i["slug"] for i in d["items"] if i["key"]==sys.argv[2]))' "$L" "$1"; }
last_stop() { awk -F'\t' -v s="$1" '$2==s {r=$13} END{print r}' _api_runs/anthropic_ledger.tsv 2>/dev/null; }
if [ -n "${TEST:-}" ]; then DRY=1 bash "$RUNNER" $KEYS
else
  for k in $KEYS; do
    s=$(slug_of "$k"); n=0
    if [ -f "litdb/papers/$s.md" ]; then echo "   ✓ $k digest 있음 — 건너뜀 ($s)"; continue; fi
    if [ -f "_api_runs/anthropic_$s.partial.md" ] && [ "$(last_stop "$s")" = max_tokens ]; then
      n=1; echo "   ↻ $k 앞 실행이 출력 상한에서 끊겼다 — 이어 쓰기 1/2 (CONT=1 · 입력 다시 + 남은 출력만)"; CONT=1 bash "$RUNNER" "$k"
    else bash "$RUNNER" "$k"; fi
    while [ ! -f "litdb/papers/$s.md" ] && [ "$(last_stop "$s")" = max_tokens ] && [ -f "_api_runs/anthropic_$s.partial.md" ] && [ "$n" -lt 2 ]; do
      n=$((n + 1)); echo "   ↻ $k 출력 상한 — 이어 쓰기 $n/2 (CONT=1 · 입력 다시 + 남은 출력만)"; CONT=1 bash "$RUNNER" "$k"
    done
    [ -f "litdb/papers/$s.md" ] || { echo "■ $k digest 없음 — 멈춘다 (마지막 stop_reason '$(last_stop "$s")' · 로그 _api_runs/anthropic_$s.log)"; break; }
  done
fi

echo "== ⑤ 결과"
mkdir -p _api_runs; mv -f "$ROOT/_api_runs_pdfs_1206.txt" _api_runs/batch_20261206_pdfs.txt
F=(); miss=""
for s in $SLUGS; do
  if [ -f "litdb/papers/$s.md" ]; then echo "   ✓ $s — $(wc -l < "litdb/papers/$s.md") 줄"; F+=("litdb/papers/$s.md"); else echo "   ✗ $s — digest 없음"; miss="$miss $s"; fi
  [ -d "litdb/figures/$s" ] && F+=("litdb/figures/$s")
  for r in _api_runs/anthropic_"$s".*; do [ -e "$r" ] && F+=("$r"); done
done
[ -f _api_runs/anthropic_ledger.tsv ] && F+=(_api_runs/anthropic_ledger.tsv); F+=(_api_runs/batch_20261206_pdfs.txt "$L")
if grep -rl 'sk-ant' "${F[@]}" 2>/dev/null; then echo "⛔ 키 흔적 — ZIP 을 만들지 않는다"; exit 1; fi
Z="$HOME/claude_batch_20261206${TEST:+_test}.zip"; rm -f "$Z"
if command -v zip >/dev/null; then zip -qr "$Z" "${F[@]}"; else "$PY" -I -c 'import sys,zipfile,os
z=zipfile.ZipFile(sys.argv[1],"w",zipfile.ZIP_DEFLATED)
for a in sys.argv[2:]:
    for r,_,fs in (os.walk(a) if os.path.isdir(a) else [(os.path.dirname(a),[],[os.path.basename(a)])]):
        [z.write(os.path.join(r,f)) for f in fs]
z.close()' "$Z" "${F[@]}"; fi
echo "   ZIP $(du -h "$Z" | cut -f1) — $(command -v wslpath >/dev/null && wslpath -w "$Z" || echo "$Z") (PDF 없음 · 이걸 올려 준다)"
[ -n "$miss" ] && echo "   ⚠ 빠진 편:$miss — 위 ■ 줄의 이유를 본다 · 이 스크립트를 다시 돌리면 digest 가 있는 편은 건너뛰고 끊긴 편은 이어 쓴다"
tail -6 _api_runs/anthropic_ledger.tsv 2>/dev/null | cut -c1-160
true
