#!/usr/bin/env bash
# GU 재현 — '보기' 명령 (사람이 목록을 보고 붙이는 줄) 을 검사기가 찍은 그대로 돌려 무엇이 보이고 무엇이 빠지나 · 카드 등록 쌍 (CR) · 이력 검사 (gq) · 대문자 칸
#   bash gu_view.sh <꺼낸 폴더> <작업 폴더>      (값은 지어낸 것 · 네트워크 안 씀)
set -u
X=$1; W=$2; rm -rf "$W"; mkdir -p "$W"
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 LANG=C.UTF-8
H=$W/home; mkdir -p "$H/work"; R=$H/work/wt_gbth; git init -q "$R"; D=db/raw/t; mkdir -p "$R/$D"
PV=("$H" "$H" "$H" "alice alice" "node01 node01 node01" "192.0.2.200")
fmt() { git -C "$R" add -A && git -C "$R" -c user.name=t -c user.email=t@t commit -q -m x; C=$(git -C "$R" rev-parse HEAD); python3 -I "$X/rx.py" scan "${PV[@]}" "$R/$D" >/dev/null; echo "  scan 종료 $?"; python3 -I "$X/rx.py" fmt "${PV[@]}" "$R/$D" "$C" "$D" > "$W/fmt.txt"; sed -n 's/^  보기 ([^)]*): //p' "$W/fmt.txt" > "$W/view.sh"; HOME=$H bash --norc "$W/view.sh" > "$W/view.out" 2>&1; }
seen() { LC_ALL=C grep -aqF -- "$1" "$W/view.out" && echo 보임 || echo "안 보임"; }
echo "== V1 θ JSON 보기 (agy P1-6) — 깨진 progress.json: 못 푼 바이트 · 여러 줄 문자열 · 따옴표 밖 꼬리"
printf '{"stage": "alpha_\x81_omega", "note": "first line\nsecond line hidden"}\ntail outside quotes 77\n' > "$R/$D/progress.json"; fmt
grep -a '^  서식' "$W/fmt.txt" | cut -c1-120 | sed 's/^/  /'
for s in alpha_ _omega "first line" "second line hidden" "tail outside quotes"; do echo "  '$s' → $(seen "$s")"; done
echo "== V1' 대조 — 온전한 JSON (UTF-8 · 한글)"; printf '{"stage": "가 alpha", "note": "beta"}\n' > "$R/$D/progress.json"; fmt; for s in "가 alpha" beta; do echo "  '$s' → $(seen "$s")"; done
echo "== V2 θ 글 로그 보기 (Codex P1-2c · agy P2-5) — 줄 가운데 CR · ESC 가 그대로 나오나"; rm "$R/$D/progress.json"
printf 'ok line\nsecret_word_shown_first\rprogress 100%% ........................\ncolor \033[8mhidden_text\033[0m end\n' > "$R/$D/run.log"; fmt
grep -a '^  서식' "$W/fmt.txt" | cut -c1-120 | sed 's/^/  /'
echo "  보기 출력의 날 CR $(LC_ALL=C grep -c $'\r' "$W/view.out") 줄 · 날 ESC $(LC_ALL=C grep -c $'\033' "$W/view.out") 줄 → 터미널에서는 CR 앞 글이 덮이고 ESC[8m 글은 안 보인다"
echo "== V3 2 단계 gbv (같은 글) — 이스케이프로 찍나"
mkdir -p "$W/s2/g"; cp "$R/$D/run.log" "$W/s2/g/note.log"; M=$H/work/Yonghoon-DEM-DFT; git init -q "$M"; mkdir -p "$M/$D"; cp "$W/s2/g/note.log" "$M/$D/"
python3 -I -c 'open(__import__("sys").argv[1], "wb").write(b"".join(b"step %d\r%d\n" % (i, i) for i in range(1, 204)))' "$W/s2/g/many.log"; cp "$W/s2/g/many.log" "$M/$D/"
git -C "$M" add -A && git -C "$M" -c user.name=t -c user.email=t@t commit -q -m x && git -C "$M" update-ref refs/gbrlx/collect/t HEAD
HOME=$H python3 -I "$X/rd.py" check gbrlx111_510111 "$W/s2/g" alice "$H" node01 > /dev/null; HOME=$H python3 -I "$X/rd.py" fmt "$W/s2/g" gbrlx111_510111 "$W/s2/fx" "$W/s2/fmt.txt" refs/gbrlx/collect/t "$D"
sed -n 's/^      \(gbv.*\)$/\1/p' "$W/s2/fmt.txt" > "$W/gbv.sh"; HOME=$H bash --norc "$W/gbv.sh" > "$W/view.out" 2>&1
echo "  날 CR $(LC_ALL=C grep -c $'\r' "$W/view.out") · 날 ESC $(LC_ALL=C grep -c $'\033' "$W/view.out") · 예: $(grep -m1 hidden_text "$W/view.out" | cut -c1-60)"
grep -a '서식 목록\|파일별' "$W/s2/fmt.txt" | cut -c1-90 | sed 's/^/  /'
echo "  many.log 는 203 줄 다 서식 줄 — gbv 가 찍은 many.log 줄 $(grep -c 'step' "$W/view.out") (200 상한은 두 파일 합 · Codex P1-2a) · 201–203 줄: $(grep -cE '^20[123]: ' "$W/view.out") · note.log 줄 $(grep -c 'hidden_text\|secret_word' "$W/view.out")"
echo "== V4 카드 등록 쌍 CR (agy P2-6) — 키 하나 · 쌍은 맞고 상태만 무효"
S=$(printf 'x' | sha256sum | cut -c1-64); for st in active void superseded draft; do printf '{"V1_기록_봉인_%s": {"런": "gbthv1_20260101_000000", "봉인_sha256": "%s", "status": "%s"}}\n' "$st" "$S" "$st" > "$W/card.json"; python3 -I "$X/cr.py" "$W/card.json" gbthv1_20260101_000000 "$S" > /dev/null; echo "  status=$st → 종료 $?"; done
echo "== V5 이력 검사 gq (agy P2-8) — 'RC=0' 바로 뒤 못 푼 바이트"
eval "$(sed -nE 's/^ && (reg\(\) \{.*\}) \\$/\1/p' "$X/th_collect.sh" | head -1)"; eval "$(sed -nE 's/^ && (gq\(\) \{.*\}) \\$/\1/p' "$X/th_collect.sh" | head -1)"
printf 'RC=0\xff WALL_S=1\n' > "$W/d1"; printf 'RC=0 WALL_S=1\n' > "$W/d2"; for f in d1 d2; do for l in C.UTF-8 C; do ( export LC_ALL=$l HOME=$H; gq '^RC=0([^0-9]|$)' "$W/$f" ) > /dev/null 2>&1; echo "  $f · $l → 종료 $? (0 = 성공 기록 있음)"; done; done
echo "== V6 nocasematch (agy P2-7) — §5 ① 의 두 검사 + 그 뒤 봉인 대조를 대문자 SHA 로"
VOID="gbthv1_20260101_000000 $S"; ID=20260102_000000; SHA=${S^^}; for o in u s; do ( shopt -$o nocasematch; a=막음; [[ "$ID" =~ ^[0-9]{8}_[0-9]{6}$ ]] && [[ "$SHA" =~ ^[0-9a-f]{64}$ ]] && a=통과; b=막음; ! ( while IFS=' ' read -r a1 b1; do { [ -n "$a1" ] && [ "$a1" = "gbthv1_$ID" ]; } || { [ -n "$b1" ] && [ "$b1" = "$SHA" ]; } && exit 0; done <<< "$VOID"; exit 1 ) && b=통과; c=막음; [ "$S" = "$SHA" ] && c=통과; echo "  nocasematch=$o · 꼴 검사 $a · VOID 검사 $b · 그 뒤 '봉인 sha256 = 적은 값' (소문자 대 대문자) $c" ); done
echo "  (두 줄이 §5 와 같은 글인지: $(grep -cF '[[ "$SHA" =~ ^[0-9a-f]{64}$ ]]' "$X/th_judge.sh") · $(grep -cF '&& [ "$b" = "$SHA" ]; } && exit 0; done <<< "$VOID"; exit 1 )' "$X/th_judge.sh") · $(grep -cF '[ "$(h64 "$D/v1_uma_energies.json")" = "$SHA" ]' "$X/th_judge.sh"))"
