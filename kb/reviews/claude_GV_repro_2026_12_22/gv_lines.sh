#!/usr/bin/env bash
# GV 재현 ⑤ — 사용자에게 줄 push 두 줄 (line_111.txt · line_theta.txt) 을 가짜 기계의 대화형 창 (tmux) 에 붙여 넣어 끝까지 돌린다.
#   진짜 git · 가짜 ssh (gv_push_after.sh 의 앞부분을 그대로 쓴다) · 진짜 GitHub 로는 아무것도 안 나간다 (GIT_ALLOW_PROTOCOL)
#   bash gv_lines.sh <저장소 뿌리> <커밋 | 폴더 (문서 두 개가 그 아래 kb/projects 에)>
HERE=$(cd "$(dirname "$0")" && pwd); A=$HERE/gv_push_after.sh
unset $(env | grep -oE "^GIT_CONFIG_(COUNT|KEY_[0-9]+|VALUE_[0-9]+|PARAMETERS)") 2>/dev/null; export GIT_ALLOW_PROTOCOL=ssh:file
C=ok
eval "$(sed -n '/^set -u/,/^ok=0; bad=0$/p' "$A" | sed '/^declare -A X/,$d')"
SK=gvline_$$; TM() { /usr/bin/tmux -L $SK "$@"; }; trap 'TM kill-server 2>/dev/null; chmod -R u+w "$T"; rm -rf "$T"' EXIT
seed_docs() { mkdir -p kb/projects; doc "$SD" > "$SD"; doc "$H" > "$H"; [ "$1" != badfp ] || sed -i 's/^set +H$/set +H /' "$SD" "$H"; }
paste_run() { # <줄 파일> <칸> — 붙여 넣고 · 여덟 글자를 보고 친다
  TM kill-server 2>/dev/null; sleep 0.6
  HOME=$W/home PATH="$W/bin:$PATH" TM -f /dev/null new-session -d -s p -x 200 -y 400 "cd; bash --norc -i"; sleep 0.6
  TM load-buffer "$1"; TM paste-buffer $PM -t p; [ -z "$PM" ] || TM send-keys -t p Enter
  local i V=; for i in $(seq 100); do TM capture-pane -p -J -S - -t p > "$W/scr"; V=$(grep -aoE '여덟 글자 [0-9a-f]{8}' "$W/scr" | tail -1 | awk '{print $NF}'); [ -n "$V" ] && break; grep -aqE '^⛔' "$W/scr" && break; sleep 0.2; done
  if [ -n "$V" ]; then [ "$2" = wrong ] && V=zzzzzzzz; TM send-keys -t p "$V" Enter; fi
  for i in $(seq 100); do TM capture-pane -p -J -S - -t p > "$W/scr"; grep -aqE '^(✅|⚠|⛔)' "$W/scr" && break; sleep 0.2; done; sleep 0.4; TM capture-pane -p -J -S - -t p > "$W/scr"; }
chk() { local a ref w; a=$(git --git-dir="$W/A.git" rev-parse "refs/heads/$BR"); ref=$(git -C "$M" for-each-ref --format='%(refname)' refs/gbrlx refs/gbthv1 | wc -l)
  w="$([ "$a" = "$A0" ] && echo A0 || echo A1) $([ "$ref" = 0 ] && echo 지움 || echo 남음)"; if [ "$w" = "$2" ]; then ok=$((ok+1)); m=✓; else bad=$((bad+1)); m=✗; fi
  echo "$m $1 — $w · $(grep -aE '^(✅|⚠|⛔)' "$W/scr" | head -2 | cut -c1-90 | paste -sd'|')"; [ "$m" = ✓ ] || tail -15 "$W/scr" | cut -c1-200; }
ok=0; bad=0
for PM in "-p" ""; do for cell in ok wrong badfp nofetch; do
  [ -n "$PM" ] || [ $cell = ok ] || continue
  K=s; mk s "$cell${PM:+b}"; I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; mkdir -p "$I"; echo seal > "$I/SHA256SUMS"; seed_docs $cell; after_seed
  M=$W/home/work/Yonghoon-DEM-DFT; clone; N=gbrlx111; J=412183; D=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; cd "$M" || exit 2
  git checkout -q --detach; mkdir -p "$D"; cp "$W/seed/$I/SHA256SUMS" "$D/"; echo "RC=0 WALL_S=10" > "$D/done.txt"; printf 'line one\nline two\n' > "$D/run.log"; echo plain > "$D/03_gb_relax.out"; echo x > "$D/PSEUDO_SHA256"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git commit -q -m "DEM 03 stage 2: $J $N job folder raw (RC=0, home path redacted, redaction proof 0)"
  c=$(git rev-parse HEAD); git update-ref "refs/gbrlx/collect/${N}_$J" "$c"; git checkout -q "$BR"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  sed "s/@COMMIT@/$A0/; s/D=14f6[0-9a-f]*/D=$DG/" "$HERE/line_111.txt" > "$W/line"; [ $cell = nofetch ] && git -C "$M" remote set-url origin git@github.com:nobody/none.git
  paste_run "$W/line" $cell; case $cell in ok) e="A1 지움";; *) e="A0 남음";; esac; chk "111 한 줄 · $cell (붙여넣기 ${PM:-괄호 없음})" "$e"
  K=t; ID=20261221_063048; mk t "$cell${PM:+b}"; D=db/raw/dem_req03_gb_theta_v1_kgy_$ID; SEAL='{"a": 1}'; SS=$(printf '%s\n' "$SEAL" | sha256sum | cut -c1-64)
  mkdir -p db/properties; printf '{"V1_기록_봉인 (시험)": {"런": "gbthv1_%s", "봉인_sha256": "%s", "status": "active"}}\n' "$ID" "$SS" > "$CARD"; seed_docs $cell; after_seed
  M=$W/home/work/wt_gbth; clone; cd "$M" || exit 2
  git checkout -q --detach; mkdir -p "$D"; printf '%s\n' "$SEAL" > "$D/v1_uma_energies.json"; echo "$SS  v1_uma_energies.json" > "$D/v1_uma_energies.json.sha256"; printf 'one\ntwo\n' > "$D/run.log"; printf 'c\n' > "$D/chain.log"; printf '{"stage": "plain"}\n' > "$D/progress.json"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=gbthv1 GIT_AUTHOR_EMAIL=gbthv1@localhost GIT_COMMITTER_NAME=gbthv1 GIT_COMMITTER_EMAIL=gbthv1@localhost git commit -q -m "DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" -m "$(sed -nE 's/.* M2="([^"]*)".*/\1/p' "$T/t.push")" -m "$(sed -nE 's/.* M3="([^"]*)".*/\1/p' "$T/t.push")"
  c=$(git rev-parse HEAD); git update-ref "refs/gbthv1/collect/$ID" "$c"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  sed "s/@COMMIT@/$A0/; s/DG=af06[0-9a-f]*/DG=$DG/" "$HERE/line_theta.txt" > "$W/line"; [ $cell = nofetch ] && git -C "$M" remote set-url origin git@github.com:nobody/none.git
  paste_run "$W/line" $cell; chk "θ 한 줄 · $cell (붙여넣기 ${PM:-괄호 없음})" "$e"
done; done
echo "한 줄 시험 맞음 $ok · 어긋남 $bad"; [ $bad = 0 ]
