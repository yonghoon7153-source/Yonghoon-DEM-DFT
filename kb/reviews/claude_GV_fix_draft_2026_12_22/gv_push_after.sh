#!/usr/bin/env bash
# GV 재현 ③ — 고친 push 블록 둘을 우리 쪽에서 따로 확인한다 (고친 사람의 시험 도구를 안 쓴다).
#   진짜 git 그대로 · origin = 우리 GitHub 저장소의 SSH 주소 · PATH 의 가짜 ssh 가 임시 bare 저장소로 이어 준다 (git 의 출력을 바꾸지 않는다). 진짜 원격 · 장비 · 값은 안 쓴다 (다 합성).
#   bash gv_push_after.sh <저장소 뿌리> <커밋 | 폴더 (문서 두 개가 그 아래 kb/projects 에)>
set -u
ROOT=$(cd "$1" && pwd); SRC=$2
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 LANG=C.UTF-8
T=$(mktemp -d); trap 'chmod -R u+w "$T"; [ -n "${KEEP:-}" ] && echo "남김 $T" || rm -rf "$T"' EXIT
BR=claude/friendly-meitner-lldvar; OURS=git@github.com:yonghoon7153-source/Yonghoon-DEM-DFT.git; OTHER=git@github.com:someone-else/copy.git
SD=kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md; H=kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md
doc() { if [ -d "$SRC" ]; then cat "$SRC/$1"; else git -C "$ROOT" show "$SRC:$1"; fi; }
nth() { doc "$1" | awk -v k="$2" '/^```bash$/ {n++; if (n == k) {b = 1; next}} b && /^```$/ {exit} b {print}'; }
nth $SD 2 > "$T/s.push"; nth $H 3 > "$T/t.push"
echo "블록 지문  2단계 push $(sha256sum < "$T/s.push" | cut -c1-16) · θ push $(sha256sum < "$T/t.push" | cut -c1-16)"
CARD=$(grep -aoE 'db/properties/[A-Za-z0-9_]+\.json' "$T/t.push" | head -1)
sshim() { cat > "$W/bin/ssh" <<EOS
#!/bin/bash
# 가짜 ssh — git@github.com '<명령> <저장소>' 만 안다
c=\${!#}; v=\${c%% *}; r=\${c#* }; r=\${r//\'/}; echo "\$v \$r" >> "$W/ssh.log"
case \$r in yonghoon7153-source/Yonghoon-DEM-DFT.git) d=$W/A.git;; someone-else/copy.git) d=$W/B.git;; *) exit 9;; esac
[ "\$v" = git-upload-pack ] && [ -e "$W/lsfail" ] && [ -e "$W/pushed" ] && exit 1
\$v "\$d"; rc=\$?
if [ "\$v" = git-receive-pack ]; then : > "$W/pushed"; if [ -e "$W/move" ]; then n=\$(git --git-dir="\$d" -c user.name=o -c user.email=o@example.invalid commit-tree "refs/heads/$BR^{tree}" -p "refs/heads/$BR" -m other < /dev/null) && git --git-dir="\$d" update-ref "refs/heads/$BR" "\$n"; fi; fi
exit \$rc
EOS
chmod +x "$W/bin/ssh"; }
raw() { ( cd "$1" && rm -f RAW_SHA256SUMS && find . -maxdepth 1 -type f -printf '%f\0' | LC_ALL=C sort -z | xargs -0 sha256sum -- > "$T/raw" && mv "$T/raw" RAW_SHA256SUMS ); }
clone() { git clone -q "$W/A.git" "$M" && git -C "$M" remote set-url origin "$OURS" && git -C "$M" config user.name x && git -C "$M" config user.email x@example.invalid
  case $C in
    pushurl) git -C "$M" config remote.origin.pushurl "$OTHER";;
    two) git -C "$M" config --add remote.origin.pushurl "$OURS"; git -C "$M" config --add remote.origin.pushurl "$OTHER";;
    twofetch) git -C "$M" config --add remote.origin.url "$OTHER"; git -C "$M" config remote.origin.pushurl "$OURS";;
    pushinstead) git -C "$M" config "url.$OTHER.pushInsteadOf" "$OURS";;
    fetchother) git -C "$M" config remote.origin.url "$OTHER"; git -C "$M" config remote.origin.pushurl "$OURS";;
  esac; }
mk() { W=$T/$1.$2; mkdir -p "$W/home/work" "$W/bin"; git init -q -b "$BR" "$W/seed"; cd "$W/seed" || exit 2
  git config user.name x; git config user.email x@example.invalid; echo base > base.txt; }
after_seed() { git add -A; git commit -q -m base; git clone -q --bare . "$W/A.git"; git clone -q --bare . "$W/B.git"; A0=$(git rev-parse HEAD); sshim; }
run() { local b=$W/block.sh
  if [ "$K" = s ]; then sed "s|^N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST\$|$2|" "$1" > "$b"; else { echo "$2"; cat "$1"; } > "$b"; fi
  P="$W/bin:$PATH"; L0=$(git -C "$M" for-each-ref | sha256sum)
  ( cd "$W/home" && HOME=$W/home PATH=$P bash "$b" < /dev/null ) > "$W/o0" 2>&1; R0=$?
  V=$(grep -aoE '여덟 글자 [0-9a-f]{8}' "$W/o0" | tail -1 | awk '{print $NF}'); O=$W/o0; R1=$R0
  [ "$(git --git-dir="$W/A.git" rev-parse "refs/heads/$BR")$(git --git-dir="$W/B.git" rev-parse "refs/heads/$BR")" = "$A0$A0" ] || echo "  ✗ 입력 없이도 원격이 바뀌었다"
  if [ -n "$V" ]; then ( cd "$W/home" && printf '%s\n' "$V" | HOME=$W/home PATH=$P bash "$b" ) > "$W/o1" 2>&1; R1=$?; O=$W/o1; fi; }
rep() { local a b ref last w; a=$(git --git-dir="$W/A.git" rev-parse "refs/heads/$BR"); b=$(git --git-dir="$W/B.git" rev-parse "refs/heads/$BR"); ref=$(git -C "$M" for-each-ref --format='%(refname)' refs/gbrlx refs/gbthv1 | wc -l)
  last=$(grep -aE '^(✅|⚠|⛔)' "$O" | grep -av '멈췄다 — 마지막' | cut -c1-64 | paste -sd'|')
  w="$R1 $([ -n "$V" ] && echo 글자 || echo 없음) $([ "$a" = "$A0" ] && echo A0 || echo A1) $([ "$b" = "$A0" ] && echo B0 || echo B1) $([ "$ref" = 0 ] && echo 지움 || echo 남음)"
  if [ "$w" = "$1" ]; then ok=$((ok + 1)); m=✓; else bad=$((bad + 1)); m=✗; fi
  printf '%s %-2s %-11s %s%s · %s\n' "$m" "$K" "$C" "$w" "$([ "$m" = ✗ ] && echo " (기대 $1)")" "$last"; [ "$m" = ✗ ] && tail -4 "$O" | cut -c1-300 | sed 's/^/     │ /'; }
view() { case $C in cat0|cat1) printf '#!/bin/bash\ncase "$*" in */view) head -n %s "$1"; exit 7;; esac\nexec %s "$@"\n' "${C#cat}" "$(command -v cat)" > "$W/bin/cat"; chmod +x "$W/bin/cat";; move) : > "$W/move";; lsfail) : > "$W/lsfail";; esac; }
ok=0; bad=0
declare -A X=([ok]="0 글자 A1 B0 지움" [pushurl]="1 글자 A0 B0 남음" [two]="1 글자 A0 B0 남음" [twofetch]="1 글자 A0 B0 남음" [pushinstead]="1 글자 A0 B0 남음" [fetchother]="1 글자 A0 B0 남음" \
  [ip]="1 없음 A0 B0 남음" [home]="1 없음 A0 B0 남음" [acct]="1 없음 A0 B0 남음" [cat0]="1 없음 A0 B0 남음" [cat1]="1 없음 A0 B0 남음" [lock]="0 글자 A1 B0 남음" [move]="0 글자 A1 B0 남음" [lsfail]="0 글자 A1 B0 남음")
CELLS=${CELLS:-ok pushurl two twofetch pushinstead fetchother ip home acct cat0 cat1 lock move lsfail}
bodytext() { case $C in ip) echo "peer 192.0.2.17 up";; home) echo "wfc in $W/home/x/y";; acct) echo "owner $(id -un) x";; *) echo "plain";; esac; }
K=s; for C in $CELLS; do
  mk s "$C"; I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; mkdir -p "$I"; echo seal > "$I/SHA256SUMS"; after_seed
  M=$W/home/work/Yonghoon-DEM-DFT; clone; N=gbrlx111; J=999001; D=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; cd "$M" || exit 2
  git checkout -q --detach; mkdir -p "$D"; cp "$W/seed/$I/SHA256SUMS" "$D/"; echo "RC=0 WALL_S=10" > "$D/done.txt"; printf 'line one\nline two\n' > "$D/run.log"; bodytext > "$D/03_gb_relax.out"; echo 'x' > "$D/PSEUDO_SHA256"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git commit -q -m "DEM 03 stage 2: $J $N job folder raw (RC=0, home path redacted, redaction proof 0)"
  c=$(git rev-parse HEAD); git update-ref "refs/gbrlx/collect/${N}_$J" "$c"; git checkout -q "$BR"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  [ "$C" = lock ] && : > "$M/.git/refs/gbrlx/collect/${N}_$J.lock"
  view; run "$T/s.push" "N=$N; J=$J; D=$DG"; rep "${X[$C]}"
done
K=t; ID=20261222_010101; for C in $CELLS; do
  mk t "$C"; D=db/raw/dem_req03_gb_theta_v1_kgy_$ID; SEAL='{"a": 1}'; SS=$(printf '%s\n' "$SEAL" | sha256sum | cut -c1-64)
  mkdir -p db/properties; printf '{"V1_기록_봉인 (시험)": {"런": "gbthv1_%s", "봉인_sha256": "%s", "status": "active"}}\n' "$ID" "$SS" > "$CARD"; after_seed
  M=$W/home/work/wt_gbth; clone; cd "$M" || exit 2
  git checkout -q --detach; mkdir -p "$D"; printf '%s\n' "$SEAL" > "$D/v1_uma_energies.json"; echo "$SS  v1_uma_energies.json" > "$D/v1_uma_energies.json.sha256"; printf 'one\ntwo\n' > "$D/run.log"; printf 'c\n' > "$D/chain.log"
  printf '{"stage": "%s"}\n' "$(bodytext)" > "$D/progress.json"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=gbthv1 GIT_AUTHOR_EMAIL=gbthv1@localhost GIT_COMMITTER_NAME=gbthv1 GIT_COMMITTER_EMAIL=gbthv1@localhost git commit -q -m "DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" -m "$(sed -nE 's/.* M2="([^"]*)".*/\1/p' "$T/t.push")" -m "$(sed -nE 's/.* M3="([^"]*)".*/\1/p' "$T/t.push")"
  c=$(git rev-parse HEAD); git update-ref "refs/gbthv1/collect/$ID" "$c"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  [ "$C" = lock ] && : > "$M/.git/refs/gbthv1/collect/$ID.lock"
  view; run "$T/t.push" "ID=$ID DG=$DG"; rep "${X[$C]}"
done
echo "맞음 $ok · 어긋남 $bad"; [ "$bad" = 0 ]
