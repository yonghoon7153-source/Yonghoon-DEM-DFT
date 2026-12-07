#!/usr/bin/env bash
# run_lab.sh 갈래 시험 — 가짜 실행기 (돈 · 키 · 네트워크 없음) 로 본다 (2026-12-07):
#   ⓪ 업로드식 이름 정리 · ① TODO_ · 지난 out_ 에 있는 키 건너뛰기 · 보류 한 편은 건너뛰고 다음 편 · mark_ok 면제는 그 키에만 ·
#   출력 상한 → 이어 쓰기 · 실패하면 그 편에서 멈춤 · 엔진 · 모델을 Claude 로 고정 (셸에 OpenAI 값이 남아 있어도) · 장부 모델이 claude- 가 아니면 멈춤 ·
#   ⑥ out_<시각>/ 이동 · 출처 색인 되돌림 (사본 남김).
# bash litdb/_curation/batch_fracture/test_run_lab.sh      (SCRIPT= 로 고친 사본을 넣으면 변이 시험 — 빨간불이 나와야 한다)
# 못 하는 것: 진짜 실행기 · 도우미 · API 는 안 부른다 (그쪽 시험은 각자의 --selftest) · 16 MB 줄이기 (②) 는 안 탄다.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); SCRIPT="${SCRIPT:-$HERE/run_lab.sh}"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
pass=0; fail=0
chk() { if eval "$2"; then pass=$((pass + 1)); else fail=$((fail + 1)); echo "  ✗ $1"; fi; }
cd "$T" || exit 1
git init -q . && git config user.email t@t && git config user.name t
mkdir -p tools/litdb litdb/_curation litdb/papers litdb/figures litdb/inbox/batch_fracture _api_runs/out_old/litdb/papers home
printf '[ "${1:-}" = --selftest ] && echo "selftest 69/69"\n' > tools/litdb/run_space_codex.sh
printf 'import sys\nif "--selftest" in sys.argv: print("claude 70/70")\n' > tools/litdb/anthropic_digest.py
printf '{\n "old": {"figures": 1}\n}\n' > litdb/figures/_sources.json
git add -A && git commit -qm base
L=litdb/_curation/api_litdb_list_fracture.json
python3 - "$L" <<'PY'
import json, sys
it = [("1", "ok_one"), ("2", "hold_two"), ("3", "maxtok_three"), ("4", "TODO_four"), ("5", "done_five"), ("6", "fail_six"), ("7", "ok_seven")]
json.dump({"note": "t", "items": [{"key": k, "slug": s, "title": s, "venue": "v", "purpose": "p", "dir": "litdb/inbox/batch_fracture"} for k, s in it]},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
PY
I=litdb/inbox/batch_fracture
for f in "1._Main one.pdf" "2. Main two.pdf" "3. Main three.pdf" "3._Sup1_x.pdf" "3._Sup2_movie.mp4" "4. Main.pdf" "5. Main.pdf" "6. Main.pdf" "7. Main.pdf"; do : > "$I/$f"; done
echo x > _api_runs/out_old/litdb/papers/done_five.md
cat > fake.sh <<'SH'
k=$1; L=litdb/_curation/api_litdb_list_fracture.json
s=$(python3 -c 'import json,sys; print(next(i["slug"] for i in json.load(open(sys.argv[1]))["items"] if i["key"]==sys.argv[2]))' "$L" "$k")
echo "k=$k CONT=${CONT:-} NMC=${NOMARKCHECK:-} ENGINE=${ENGINE:-} MODEL=${MODEL:-} OAI=${OPENAI_API_KEY:-}" >> calls.log
led() { f=_api_runs/anthropic_ledger.tsv; [ -f "$f" ] || printf 'key\tslug\ti\tc\to\tr\trc\tid\tcr\tcw\tusd\tmodel\tstop_reason\twhen\n' > "$f"
        m=$MODEL; [ "$s" = "${FAKE_BAD_MODEL_SLUG:-}" ] && m=gpt-6.2-astra
        printf '%s\t%s\t1\t0\t1\t0\t0\tr\t0\t0\t0.1\t%s\t%s\tnow\n' "$k" "$s" "$m" "$1" >> "$f"; }
case "$s" in
  hold_*) [ -z "${NOMARKCHECK:-}" ] && { echo hit > "_api_runs/anthropic_$s.hold.txt"; exit 0; } ;;
  maxtok_*) [ -z "${CONT:-}" ] && { echo part > "_api_runs/anthropic_$s.partial.md"; led max_tokens; exit 6; } ;;
  fail_*) [ -z "${FAKE_FAIL_OFF:-}" ] && { led refusal; exit 1; } ;;
esac
mkdir -p "litdb/figures/$s" && echo png > "litdb/figures/$s/f1.png"
python3 - "$s" <<'PY'
import json, sys
import os
p = "litdb/figures/_sources.json"; d = json.load(open(p)); d[sys.argv[1]] = {"figures": 1}
if os.environ.get("FAKE_TOUCH_OLD"): d["old"] = {"figures": 2}
json.dump(d, open(p, "w"), indent=1)
PY
echo "# $s" > "litdb/papers/$s.md"; led end_turn
SH
run() { STAMP="2099010${1}_0000" HOME="$T/home" ENGINE=openai MODEL=gpt-6.2-astra MODEL_SET=gpt-6.2-astra OPENAI_API_KEY=oai-dummy ANTHROPIC_API_KEY=dummy \
        RUNNER="$T/fake.sh" PYFITZ="$(command -v python3)" bash "$SCRIPT" > "out$1.txt" 2>&1; }

echo "== 1 회: 보류 · 이어 쓰기 · 실패 멈춤"
run 1
O1=$(ls -d _api_runs/out_2* 2>/dev/null | head -1)
chk "⓪ 업로드식 이름 → '1. …' · '3. Sup1) …' · 영상 '3. Sup2) …'" '[ -f "$I/1. Main one.pdf" ] && [ -f "$I/3. Sup1) x.pdf" ] && [ -f "$I/3. Sup2) movie.mp4" ]'
chk "① TODO_ 는 안 돈다" '! grep -q "^k=4 " calls.log && grep -q "slug 가 아직 자리표시" out1.txt'
chk "① 지난 out_ 에 있는 키는 안 돈다" '! grep -q "^k=5 " calls.log'
chk "보류 (키 2) 뒤에도 다음 편 (키 3) 이 돈다" 'grep -q "^k=3 CONT= " calls.log && grep -q "⏸ 키 2 보류" out1.txt'
chk "출력 상한 → 키 3 이어 쓰기 (CONT=1)" 'grep -q "^k=3 CONT=1 " calls.log'
chk "실패 (키 6) 에서 멈추고 키 7 은 안 돈다" 'grep -q "■ 6 digest 없음" out1.txt && ! grep -q "^k=7 " calls.log'
chk "모든 호출이 ENGINE=anthropic · MODEL=claude-opus-5-5 · OpenAI 키 없음" '! grep -vq "ENGINE=anthropic MODEL=claude-opus-5-5 OAI=$" calls.log'
chk "mark_ok 없는 키 2 는 표지 검사를 한다 (NMC 빈칸)" 'grep -q "^k=2 CONT= NMC= " calls.log'
chk "⑥ 끝난 둘은 out_<시각>/ 로 · litdb/papers 에는 없다" '[ -n "$O1" ] && [ -f "$O1/litdb/papers/ok_one.md" ] && [ -f "$O1/litdb/papers/maxtok_three.md" ] && [ ! -e litdb/papers/ok_one.md ] && [ -f "$O1/litdb/figures/ok_one/f1.png" ]'
chk "⑥ 출처 색인은 되돌리고 사본을 남긴다" 'git diff --quiet -- litdb/figures/_sources.json && grep -q ok_one "$O1/_sources.after.json"'
chk "⑤ ZIP 에 끝난 digest" '[ -n "$(ls home/claude_batch_fracture_*.zip 2>/dev/null)" ] && python3 -c "import zipfile,sys,glob; n=zipfile.ZipFile(glob.glob(\"home/*.zip\")[0]).namelist(); sys.exit(0 if \"litdb/papers/ok_one.md\" in n else 1)"'

bash "$SCRIPT" --status > st1.txt 2>&1
chk "--status: 끝 · 보류 · 멈춤 · 자리표시 · 지난 out_ 도 끝" 'grep -qE "^ +1 +끝 .*ok_one" st1.txt && grep -qE "^ +2 +보류 .*hold_two" st1.txt && grep -qE "^ +6 +멈춤 .*fail_six · refusal" st1.txt && grep -qE "^ +4 +자리표시 slug" st1.txt && grep -qE "^ +5 +끝 .*done_five" st1.txt'

echo "== 2 회: 키 2 에 mark_ok → 면제는 그 키에만 · 끝난 키는 건너뜀"
python3 - "$L" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); d["items"][1]["mark_ok"] = "시험: 걸린 곳은 본문 낱말"; json.dump(d, open(sys.argv[1], "w"), indent=1)
PY
: > calls.log; run 2
chk "키 2 는 NMC=1 로 돈다" 'grep -q "^k=2 CONT= NMC=1 " calls.log'
chk "키 6 은 면제 없음 (NMC 빈칸)" 'grep -q "^k=6 CONT= NMC= " calls.log'
chk "끝난 키 1 · 3 은 다시 안 돈다" '! grep -qE "^k=(1|3) " calls.log'
bash "$SCRIPT" --status > st2.txt 2>&1
chk "--status: mark_ok 뒤 키 2 끝" 'grep -qE "^ +2 +끝 .*hold_two" st2.txt'

echo "== 3 회: 장부 모델이 claude- 가 아니면 멈추고 digest 를 치운다"
: > calls.log; FAKE_FAIL_OFF=1 FAKE_BAD_MODEL_SLUG=ok_seven run 3
chk "키 6 은 이번엔 끝난다" 'grep -q "^k=6 " calls.log && ls _api_runs/out_*/litdb/papers/fail_six.md >/dev/null 2>&1'
chk "키 7 장부 모델 gpt → 멈춤 · digest 는 not_claude 로 치움" 'grep -q "■ 7 장부의 모델이 .gpt-6.2-astra." out3.txt && [ -f _api_runs/anthropic_ok_seven.not_claude.md ] && ! ls _api_runs/out_*/litdb/papers/ok_seven.md >/dev/null 2>&1'

echo "== 4 회: 출처 색인의 옛 항목이 바뀌었으면 되돌리지 않는다 (음성)"
python3 - "$L" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); d["items"].append({"key": "8", "slug": "ok_eight", "title": "t", "venue": "v", "purpose": "p", "dir": "litdb/inbox/batch_fracture"})
json.dump(d, open(sys.argv[1], "w"), indent=1)
PY
: > "$I/8. Main.pdf"; git checkout -q -- litdb/figures/_sources.json; : > calls.log; FAKE_TOUCH_OLD=1 run 4
chk "옛 항목이 바뀐 색인은 그대로 둔다 · 경고" 'grep -q "옛 항목이 바뀌었다" out4.txt && ! git diff --quiet -- litdb/figures/_sources.json'

echo "시험 $pass/$((pass + fail))"
[ "$fail" -eq 0 ]
