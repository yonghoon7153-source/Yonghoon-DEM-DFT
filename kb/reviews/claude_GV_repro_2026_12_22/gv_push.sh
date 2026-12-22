#!/usr/bin/env bash
# GV 재현 ① — push 블록 둘 (2 단계 · θ) 을 문서에서 그대로 꺼내 임시 저장소에서 돌린다. 진짜 원격 · 장비 · 값은 안 쓴다 (다 합성).
#   bash gv_push.sh <저장소 뿌리> [커밋 (기본 1957613ef)]
#   칸: ok (멀쩡한 전송) · pushurl (읽는 곳 A · 보내는 곳 B) · two (보내는 곳 둘) · ip (안 보이는 파일에 주소) · cat0 · cat1 (보기를 못 찍음) · lock (전송 뒤 로컬 ref 를 못 지움)
set -u
ROOT=$(cd "$1" && pwd); REV=${2:-1957613ef}
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 LANG=C.UTF-8
T=$(mktemp -d); trap 'chmod -R u+w "$T"; rm -rf "$T"' EXIT
BR=claude/friendly-meitner-lldvar
S=kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md; H=kb/projects/dem_req03_theta_v1_kgy_blocks_2026_12_16.md
nth() { git -C "$ROOT" show "$REV:$1" | awk -v k="$2" '/^```bash$/ {n++; if (n == k) {b = 1; next}} b && /^```$/ {exit} b {print}'; }
nth $S 2 > "$T/s.push"; nth $H 3 > "$T/t.push"
echo "블록 지문  2단계 push $(sha256sum < "$T/s.push" | cut -c1-16) · θ push $(sha256sum < "$T/t.push" | cut -c1-16)  (커밋 $REV)"
REALCAT=$(command -v cat); REALGIT=$(command -v git)
mk() {  # $1 = s|t · $2 = 칸 → $W/home (가짜 홈) · $W/A.git (읽는 곳) · $W/B.git (다른 곳)
  W=$T/$1.$2; mkdir -p "$W/home" "$W/bin"
  git init -q -b "$BR" "$W/seed"; cd "$W/seed" || exit 2
  git config user.name x; git config user.email x@example.invalid
  if [ "$1" = s ]; then I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; mkdir -p "$I"; echo "seal" > "$I/SHA256SUMS"
  else mkdir -p db/properties; git -C "$ROOT" show "$REV:$CARD" > "$CARD"; fi
  echo base > base.txt; git add -A; git commit -q -m base
  git clone -q --bare . "$W/A.git"; git clone -q --bare . "$W/B.git"
  if [ "$1" = s ]; then M=$W/home/work/Yonghoon-DEM-DFT; else M=$W/home/lldvar; fi
  mkdir -p "$(dirname "$M")"; git clone -q "$W/A.git" "$M"; git -C "$M" config user.name x; git -C "$M" config user.email x@example.invalid
  case $2 in pushurl) git -C "$M" config remote.origin.pushurl "$W/B.git";; two) git -C "$M" config --add remote.origin.pushurl "$W/A.git"; git -C "$M" config --add remote.origin.pushurl "$W/B.git";; esac
}
raw() { ( cd "$1" && rm -f RAW_SHA256SUMS && find . -maxdepth 1 -type f -printf '%f\0' | LC_ALL=C sort -z | xargs -0 sha256sum -- > "$T/raw" && mv "$T/raw" RAW_SHA256SUMS ); }
run() {  # $1 = 블록 파일 · $2 = 머리 줄 (바꿔 끼울 셋째 줄 · θ 는 앞에 붙임) — 두 번: 입력 끝 → 확인 글자
  local b=$W/block.sh
  if [ "$K" = s ]; then sed "s|^N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST\$|$2|" "$1" > "$b"; else { echo "$2"; cat "$1"; } > "$b"; fi
  P="$W/bin:$PATH"
  ( cd "$W/home" && HOME=$W/home PATH=$P bash "$b" < /dev/null ) > "$W/o0" 2>&1; R0=$?
  V=$(grep -aoE '여덟 글자 [0-9a-f]{8}' "$W/o0" | tail -1 | awk '{print $NF}')
  if [ -n "$V" ]; then ( cd "$W/home" && printf '%s\n' "$V" | HOME=$W/home PATH=$P bash "$b" ) > "$W/o1" 2>&1; R1=$?; else R1=-; fi
}
rep() {  # 결과 한 줄
  local a0 a b ref; a0=$(git -C "$W/seed" rev-parse HEAD); a=$(git --git-dir="$W/A.git" rev-parse "refs/heads/$BR"); b=$(git --git-dir="$W/B.git" rev-parse "refs/heads/$BR")
  ref=$(git -C "$M" for-each-ref --format='%(refname)' refs/gbrlx refs/gbthv1 | wc -l)
  printf '%-3s %-8s 끝 코드 %s · 확인 글자 %-4s · 읽는 곳 A %-8s · 다른 곳 B %-8s · 로컬 회수 ref %s · 본문이 화면에 %s 줄\n' "$K" "$C" "$R1" "$([ -n "$V" ] && echo 나옴 || echo 없음)" "$([ "$a" = "$a0" ] && echo 그대로 || echo 바뀜)" "$([ "$b" = "$a0" ] && echo 그대로 || echo 바뀜)" "$([ "$ref" = 0 ] && echo 지움 || echo 남음)" "$(grep -aoE '^(run|chain|warn)[A-Za-z0-9_]*\.(log|txt):[0-9]+ ' "$W/o0" | wc -l)"
}
CARD=$(nth $H 3 | grep -aoE 'db/properties/[A-Za-z0-9_]+\.json' | head -1)
shim() {  # 칸마다 끼우는 가짜 명령
  case $1 in
    cat0|cat1) n=${1#cat}; printf '#!/bin/bash\ncase "$*" in */view) head -n %s "$1"; exit 7;; esac\nexec %s "$@"\n' "$n" "$REALCAT" > "$W/bin/cat"; chmod +x "$W/bin/cat";;
    lock) printf '#!/bin/bash\nif [[ " $* " == *" update-ref -d refs/gb"*"/collect/"* ]]; then echo "fatal: lock" >&2; exit 1; fi\nexec %s "$@"\n' "$REALGIT" > "$W/bin/git"; chmod +x "$W/bin/git";;
  esac
}
K=s; for C in ok pushurl two ip cat0 cat1 lock; do
  mk s "$C"; N=gbrlx111; J=999001; D=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; cd "$M" || exit 2
  git checkout -q --detach; mkdir -p "$D"; cp "$W/seed/$I/SHA256SUMS" "$D/"; echo "RC=0 WALL_S=10" > "$D/done.txt"; printf 'line one\nline two\n' > "$D/run.log"; echo "out body" > "$D/03_gb_relax.out"; echo 'x' > "$D/PSEUDO_SHA256"
  [ "$C" = ip ] && echo "peer 192.0.2.17 up" >> "$D/03_gb_relax.out"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git commit -q -m "DEM 03 stage 2: $J $N job folder raw (RC=0, home path redacted, redaction proof 0)"
  c=$(git rev-parse HEAD); git update-ref "refs/gbrlx/collect/${N}_$J" "$c"; git checkout -q "$BR"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  shim "$C"; run "$T/s.push" "N=$N; J=$J; D=$DG"; rep
done
K=t; ID=20261222_010101
for C in ok pushurl two ip cat0 cat1 lock; do
  mk t "$C"; D=db/raw/dem_req03_gb_theta_v1_kgy_$ID; cd "$W/seed" || exit 2
  SEAL='{"a": 1}'; SS=$(printf '%s\n' "$SEAL" | sha256sum | cut -c1-64)
  printf '{"V1_기록_봉인 (시험)": {"런": "gbthv1_%s", "봉인_sha256": "%s", "status": "active"}}\n' "$ID" "$SS" > "$CARD"; git add -A; git commit -q -m card; git push -q "$W/A.git" "HEAD:$BR"; git push -q "$W/B.git" "HEAD:$BR"
  M=$W/home/work/wt_gbth; mkdir -p "$W/home/work"; rm -rf "$W/home/lldvar"; git clone -q "$W/A.git" "$M"; cd "$M" || exit 2
  case $C in pushurl) git config remote.origin.pushurl "$W/B.git";; two) git config --add remote.origin.pushurl "$W/A.git"; git config --add remote.origin.pushurl "$W/B.git";; esac
  git checkout -q --detach; mkdir -p "$D"; printf '%s\n' "$SEAL" > "$D/v1_uma_energies.json"; echo "$SS  v1_uma_energies.json" > "$D/v1_uma_energies.json.sha256"; printf 'one\ntwo\n' > "$D/run.log"; printf 'c\n' > "$D/chain.log"; echo '{"stage": "x"}' > "$D/progress.json"
  [ "$C" = ip ] && echo '{"stage": "peer 192.0.2.17 up"}' > "$D/progress.json"
  raw "$D"; git add -f -- "$D"; GIT_AUTHOR_NAME=gbthv1 GIT_AUTHOR_EMAIL=gbthv1@localhost GIT_COMMITTER_NAME=gbthv1 GIT_COMMITTER_EMAIL=gbthv1@localhost git commit -q -m "DEM 03 theta V1 (kgy RTX 3090): UMA single-point seal and run records (run $ID, home path redacted)" -m "$(sed -nE 's/.* M2="([^"]*)".*/\1/p' "$T/t.push")" -m "$(sed -nE 's/.* M3="([^"]*)".*/\1/p' "$T/t.push")"
  c=$(git rev-parse HEAD); git update-ref "refs/gbthv1/collect/$ID" "$c"; DG=$(git ls-tree -r --full-tree "$c" -- "$D" | sha256sum | cut -c1-64)
  shim "$C"; run "$T/t.push" "ID=$ID DG=$DG"; rep
  [ "${SHOW:-}" = "$C" ] && tail -8 "$W/o0"
done
# 짧은 확인 — RAW_SHA256SUMS 한 행에서 해시를 뺀 꼴 · JSON 의 NaN
cd "$T" && echo hi > f && echo yo > g && { sha256sum f; echo g; } > SUMS
sha256sum -c --quiet SUMS > /dev/null 2>&1; a=$?; sha256sum --strict -c --quiet SUMS > /dev/null 2>&1; b=$?
echo "해시 없는 행: sha256sum -c 끝 코드 $a · --strict $b"
python3 -I -c 'import json; print("json.loads 가 NaN 을 받는다:", json.loads("{\"x\": NaN}"))'
exit 0
