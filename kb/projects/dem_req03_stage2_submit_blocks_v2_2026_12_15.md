---
title: "DEM 03 2 단계 gbrlx111 · gbrlx110 제출 블록 v2 — 7 일 줄 · 잡 환경 셋 · 큐 먼저 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-17
tags: [dem, w_ad, grain-boundary, ibb, block]
status: 붙일 수 있는 판 (차례가 오면) — 가짜 HOME 시험 168/168 · 변이 119/119 · ① ✓ 줄 libmpi 는 파일 이름만 (리뷰 GL R15 · 12-16) · 큐 = bash 무늬 · 판 받기 = 이 세션 전용 ref (리뷰 GM P2-f · P2-b · 12-17) · 110 은 OK110=1 이 있어야 내요 · ibb 의 진짜 Slurm · 로그인 노드 ldd 는 아직 못 봤어요
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 gbrlx111 · gbrlx110 제출 블록 v2

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 허브 (`kb/projects/dem_request03_lpscl_gb_2026_12_07.md`) §19-2 · §19-3 블록을 고친 판이에요.
허브 · `kb/open_items.md` · 결정 원장 · 실행기 (`tools/wad/run_gb_relax_ibb.sbatch` · `a2c302fd…`) 는 안 고쳤어요 — 허브의 옛 블록을 이 판으로 바꿔 적는 건 메인 세션 몫이에요.
010 다시 돌리기 (`gbrlx010r1`) 블록도 같은 고침을 받았어요 → `kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md`.

## §19 블록에서 바뀐 것

1. **큐 검사가 맨 앞이에요** — worktree `~/work/wt_gbsep` 를 받거나 옮기기 전에 봐요. 이름이 `gbrlx` 나 `r0p` 로 시작하는 잡이 하나라도 큐에 있으면 멈춰요.
   §19 의 `grep -qxE 'gbrlx(010|111|110)'` 은 줄 전체 일치라 `gbrlx010r1` 을 못 잡았고, 판 받기가 큐 검사보다 먼저여서 010r1 이 기다리는 동안 붙이면 worktree 를 옮긴 뒤에야 멈췄어요.
   `r0p` 는 12-09 R0 탐침 잡 이름이에요 — 탐침도 같은 worktree 를 읽는데 핀 (`EXPECTED_*`) 없이 내서, 기다리는 동안 worktree 가 바뀌면 막을 길이 없어요.
2. **`-t 7-00:00:00` 을 제출 줄에 넣고, 내기 전에 파티션 한도를 봐요** (결정 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` ③ — 111 · 110 도 같은 줄) — `sinfo -h -p rtx3090 -o %l` 이 7-00:00:00 이상이어야 해요 (`infinite` 통과 · 못 읽는 꼴이면 멈춤). 실행기 머리의 6 일은 코드 그대로예요.
3. **`--export` 목록에 `HOME` · `PATH` · `LD_LIBRARY_PATH` 를 넣었어요** (`ALL` 은 여전히 안 써요) — 아래 '잡 환경 셋' 절.
4. **브랜치를 `claude/friendly-meitner-lldvar` 로 바꿨어요** — `agy/evac-2026-12-09` 는 12-15 에 friendly 로 합쳐졌고, 입력 세 폴더의 `SHA256SUMS` sha256 은 friendly 에서도 같아요 (`efee2118…` · `42f4aa1e…` · `8a90c717…`).
5. **110 은 메모리 위험 줄을 찍고 `OK110=1` 이 있어야 내요** — 아래 110 절.
6. 감시 줄에 `KIND="입계 이완"` 을 붙였어요 (화면 머리가 'QE 사슬' 대신 '입계 이완').
   (12-17 대피) 두 블록의 `B=` 를 `claude/evac-2026-12-16` 으로 — 대피 동안 원격 블록은 friendly 로 받지 않아요 (새 커밋이 안 보여요) · 복귀 뒤에는 friendly 로 되돌려요 (4. 는 12-15 기록 그대로).
7. **(12-16 · 리뷰 GL R15) ① ✓ 줄의 libmpi 는 파일 이름만 찍어요** (`libmpi libmpi.so.40` 꼴). 12-15 밤 판은 `$HOME` 과 실제 경로 (`cd ~ && pwd -P`) 를 `~` 로 줄였는데,
   HOME 끝에 `/` 가 붙거나 (`HOME=/…/acct/`) 중간 폴더가 링크 (`~/apps` → 다른 곳) 면 계정 이름이 든 경로를 그대로 찍었어요 (시험 c28d · c28e 가 옛 판에서 빨개요).

8. **(12-17 · 리뷰 GM P2-f) 큐 이름 대조를 bash 무늬로 해요** — `case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*)` (조회에 성공한 목록의 줄 머리). 전 판 `! printf … | grep -qE '^(gbrlx|r0p)'` 은
   grep 이 깨지면 (끝 코드 2) `!` 가 그것을 '없음' 으로 바꿔 큐에 2 단계 잡이 있어도 냈어요. 지금은 '무늬에 안 걸림' 만 '없음' 이고, `squeue` 조회 실패는 전처럼 멈춰요 (grep 은 멈춤 줄에 이름을 찍는 데만 써요).
9. **(12-17 · 리뷰 GM P2-b) 판 받기를 이 세션 전용 ref 로 해요** — `refs/gbfetch/s<셸 번호>-<난수>` 로 받아 그 SHA (`REV`) 를 잡고 ref 는 바로 지운 뒤 worktree 를 `REV` 로 (있으면 `checkout --detach "$REV"` · 없으면 `worktree add … "$REV"`).
   전 판은 공용 `FETCH_HEAD` 를 읽어서, 같은 저장소 (worktree) 에서 다른 세션이 그사이 fetch 하면 남의 판으로 옮길 수 있었어요. 가지 (`claude/evac-2026-12-16`) 는 그대로예요.

봉인 검사 (세 폴더 `SHA256SUMS` · 그 폴더 입력 · R0 줄 · 정본 PP 목록 `c307ced3…` · `~/work/pseudo` · 실행기 `a2c302fd…`) 는 §19 와 한 글자도 안 바꿨어요 (시험이 §19 의 줄 그대로인지 봐요).

## 쓰는 차례

- 한 번에 하나예요. 블록은 차례를 강제하지 않고 '큐에 2 단계 잡이 없을 때만 낸다' 만 지켜요 — 차례는 1저자가 정해요.
- ⏩ **12-15 차례 개정 = 111 → 010r1 → 110** (사용자 *'a로 해'* · `D-2026-12-15-dem-req03-gbrlx010-rerun-r1-amend1-order` · 처음 차례는 010r1 → 111 → 110 이었어요).
  111 은 바로 붙여요. 010r1 은 리뷰가 끝나고 111 이 큐에서 빠진 뒤 붙여요 — 두 잡이 같은 `~/work/wt_gbsep` 을 써서 블록이 큐에 2 단계 잡이 있으면 멈춰요 (미리 줄 세우지 않아요).
- 110 은 앞 잡이 끝나고 회수 · 1저자 확인 뒤에 붙여요. 거기에 `OK110=1` 이 더 있어야 해요.
- DEM 12-08 조건 그대로 — 2 단계를 ibb 에서 돌리면 시작 전에 1저자에게 먼저 (블록 둘째 줄).

## 잡 환경 셋 (HOME · PATH · LD_LIBRARY_PATH)

- `--export` 에 `ALL` 이 없으면 Slurm 은 적은 변수와 `SLURM_*` 만 잡에 넘겨요. 그래서 셋을 적어 넘겨요:
  `HOME` (실행기가 `set -u` 로 `$HOME/apps/…` · `$HOME/work/…` 를 써요 — 없으면 48 줄에서 바로 멈춰요) ·
  `PATH` (`nvidia-smi` · `ldd` · `sha256sum` 같은 도구) · `LD_LIBRARY_PATH` (pw.x 가 찾는 라이브러리 — `module` 함수는 `ALL` 없이 안 넘어와서 실행기 안의 `module load gnu12` 는 건너뛰어요).
- Slurm 은 `--export` 를 쉼표로 잘라요. 셋 중 하나에 쉼표가 있으면 값이 잘려 들어가니, 블록이 먼저 보고 멈춰요 (어느 변수인지 이름만 찍어요).
- 내기 전에 로그인 셸에서 `env -i HOME PATH LD_LIBRARY_PATH ldd ~/apps/qe-7.4.1-gpu/bin/pw.x` (잡이 받을 셋만으로) 를 돌려요.
  `not found` 가 하나라도 있으면 그 라이브러리 이름을 찍고 멈추고, `libmpi` 가 절대 경로로 안 풀려도 멈춰요 (실행기 `qe_gpu_setup` 이 MPI 를 못 정하면 시작을 안 해요).
  pw.x 경로는 실행기 기본값 (`PW=${PW:-$HOME/apps/qe-7.4.1-gpu/bin/pw.x}`) 과 같아요 — 블록은 `PW` 를 넘기지 않아요.
- ⚠ 아직 못 본 것: 이 목록 꼴 (`ALL` 없음) 로 ibb 에서 돈 잡은 없어요 (12-09 의 R0 탐침 넷 · 402147 은 `ALL,…` 로 냈어요).
- `libcuda.so.1` (GPU 드라이버) 하나만은 `not found` 여도 넘어가요 — 드라이버는 `LD_LIBRARY_PATH` 가 아니라 노드의 시스템 경로에서 오고, 로그인 노드에는 없는 곳이 많아요.
  그때는 ✓ 줄 끝에 `(libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다 · …)` 가 붙어요. GPU 노드에는 드라이버가 있어요 (402147 · R0 탐침이 같은 pw.x 로 돌았어요). 그 밖의 `not found` 는 전처럼 멈춰요.

## gbrlx111 블록

- 111_0.45 · RTX 3090 3 장 · CPU 12 · `01_rigid_d08p00 → 02_rigid_d10p00 → 03_gb_relax → 04_open_relax` · R0 16.62 GB/장 ≤ 23.

```bash
set +H
# DEM 03 2단계 — 111 카드 gbrlx111 (3 장 · -t 7-00:00:00) 제출 v2 · DEM 12-08 조건 = 시작 전에 1저자에게 먼저 (1저자 = 사용자 · 12-09 비준 D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions) · 7 일 줄 = D-2026-12-15-dem-req03-gbrlx010-rerun-r1
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_2026_12_08; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
EXP_SUMS=42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2; EXP_PP=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d
( echo "== ① 손대기 전 확인 (worktree 는 아직 안 건드림) — 큐에 2단계 잡 없음 (gbrlx* · r0p*) · 파티션 rtx3090 한도 ≥ 7 일 · 잡에 넘길 HOME · PATH · LD_LIBRARY_PATH (쉼표 · ldd)" \
 && { SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
 && { TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; } \
 && { printf '%s\n' "$TL" | awk 'NF { n++; s = $1; if (s == "infinite" || s == "UNLIMITED") next; d = 0; if (s ~ /^[0-9]+-[0-9]+:[0-9]+:[0-9]+$/) { d = substr(s, 1, index(s, "-") - 1); s = substr(s, index(s, "-") + 1) } else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }; split(s, t, ":"); if (d * 86400 + t[1] * 3600 + t[2] * 60 + t[3] < 604800) bad = 1 } END { exit !(n > 0 && !bad) }' || { echo "⛔ 파티션 rtx3090 시간 한도 '$(printf '%s' "$TL" | tr '\n' ' ')' 가 7-00:00:00 보다 짧거나 못 읽는다 — -t 7-00:00:00 제출 불가"; false; }; } \
 && { C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; [ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 은 --export 를 쉼표로 자른다 · 그 경로를 빼거나 쉼표 없는 경로로 옮긴 셸에서 다시 붙인다"; false; }; } \
 && { LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || { echo "⛔ ldd 가 pw.x 를 못 읽는다 (없거나 동적 링크 실행 파일이 아니다 · 실행기 기본 PW = ~/apps/qe-7.4.1-gpu/bin/pw.x)"; false; }; } \
 && { NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' '); [ -z "$NF" ] || { echo "⛔ 잡에 넘길 환경 (HOME · PATH · LD_LIBRARY_PATH) 으로는 pw.x 라이브러리를 못 찾는다: $NF— 그 라이브러리 폴더를 LD_LIBRARY_PATH 에 넣은 셸에서 다시 붙인다"; false; }; } \
 && { CU=""; ! printf '%s\n' "$LDO" | grep -qE '^[[:space:]]*libcuda\.so\.1 => not found' || CU=" (libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다 · 잡은 GPU 노드의 드라이버를 쓴다)"; } \
 && { LM=$(printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { print $3; exit }'); [ -n "$LM" ] || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi 가 안 풀린다 — 실행기 런타임 (qe_gpu_setup) 이 MPI 를 못 정해 시작하지 않는다"; false; }; } \
 && { LM=${LM##*/}; echo "  ✓ 큐에 2단계 잡 없음 · 파티션 한도 $(printf '%s\n' "$TL" | sort -u | tr '\n' ' ')· 잡 환경 쉼표 없음 · ldd not found 0$CU · libmpi $LM"; } \
 && echo "== ② 판 받기 — worktree ~/work/wt_gbsep 깨끗함 확인 · $B 끝으로 (이 세션 전용 ref 로 받아 SHA 고정 · 메인 저장소 체크아웃은 안 바꾼다)" \
 && { ! git -C "$W" rev-parse --git-dir >/dev/null 2>&1 || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbsep 에 커밋 안 된 변경이 있다"; false; }; } \
 && FR=refs/gbfetch/s$$-$RANDOM && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then GR=$W; else GR=$MAIN; fi; } && git -C "$GR" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$GR" rev-parse --verify -q "$FR^{commit}") && git -C "$GR" update-ref -d "$FR" \
 && { if [ "$GR" = "$W" ]; then git -C "$W" checkout -q --detach "$REV"; else git -C "$MAIN" worktree add -q --detach "$W" "$REV"; fi; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 = r0-fill 뒤 검수본 (세 폴더 SHA256SUMS) · 111_0.45 입력 · R0 통과 (NGPU=3 16.62 GB) · 정본 PP 목록 · pseudo · 실행기 sha256" \
 && ( cd "$I" && printf '%s\n' "efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a  010_0.25/SHA256SUMS" "42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2  111_0.45/SHA256SUMS" "8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5  110_0.47/SHA256SUMS" | sha256sum -c --quiet - ) \
 && ( cd "$I/111_0.45" && sha256sum -c --quiet SHA256SUMS ) \
 && { grep -qE '^NGPU=3 PER_CARD_GB=16\.62 ' "$I/111_0.45/R0.txt" || { echo "⛔ 111_0.45 R0.txt 에 NGPU=3 16.62 줄이 없다"; false; }; } \
 && ( cd "$I/111_0.45" && printf '%s\n' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - ) \
 && ( cd "$P" && sha256sum -c --quiet "$I/111_0.45/PSEUDO_SHA256" ) \
 && ( cd "$W" && printf '%s\n' "a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - ) && echo "  ✓ 봉인 · 입력 · R0 (16.62 GB ≤ 23) · 정본 PP 목록 · pseudo · 실행기" \
 && echo "== ④ 제출 — gbrlx111 (111_0.45 · RTX 3090 3 장 · CPU 12 · -t 7-00:00:00 · 01_rigid_d08p00 → 02_rigid_d10p00 → 03_gb_relax → 04_open_relax · 잡 전용 새 폴더 ~/work/ibb_jobs/gbrlx111_<JOBID>)" \
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbrlx111 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 --export=NGPU=3,SRC="$I/111_0.45",REPO="$W",EXPECTED_SUMS_SHA256="$EXP_SUMS",EXPECTED_PP_SUMS_SHA256="$EXP_PP",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_relax_ibb.sbatch") \
 && J=${J_RAW%%;*} && { JRE='^[0-9]+(;[A-Za-z0-9_.-]+)?$'; [[ "$J_RAW" =~ $JRE ]] || { echo "⛔ sbatch 응답 비정상 ($J_RAW) — 접수 여부 미확인, squeue 로 실제 접수 여부 확인 뒤 재제출"; exit 11; }; } && echo "  JOBID gbrlx111 $J" \
 && echo "✅ 냈다 (gbrlx111 $J) — 감시: watch -n 30 'KIND=\"입계 이완\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh $J'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (접수 여부 미확인, 큐 확인 후 재제출)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)"; fi; false; }
```

## gbrlx110 블록

- 110_0.47 · RTX 3090 4 장 · CPU 16 · 단계는 111 과 같은 넷 · R0 19.76 GB/장 ≤ 23 (3 장은 25.78 로 넘어서 4 장 고정).
- ⚠ **메모리 위험** — 010 (402147) 은 실측 GPU 21.5 GB/장으로 R0 어림 16.94 보다 +4.6 GB 컸어요. 같은 차이가 110 에도 나면 19.76 + 4.6 ≈ 24.3 GB/장으로 RTX 3090 24 GB 를 넘을 수 있어요.
  카드 · 장 수는 안 바꿨어요. 블록은 이 줄을 늘 찍고, 셸에 `OK110=1` 이 없으면 큐도 안 보고 멈춰요.
  1저자가 알고 내기로 정했으면 `OK110=1` 을 먼저 치고 블록을 붙여요. 블록이 `OK110` 을 바로 지워서, 다시 붙일 때마다 새로 쳐야 해요.

```bash
set +H
# DEM 03 2단계 — 110 카드 gbrlx110 (4 장 · -t 7-00:00:00) 제출 v2 · DEM 12-08 조건 = 시작 전에 1저자에게 먼저 (1저자 = 사용자 · 12-09 비준 D-2026-12-09-dem-req03-gb-sep-amend6-b-decisions) · 7 일 줄 = D-2026-12-15-dem-req03-gbrlx010-rerun-r1 · 메모리 위험 확인 = 셸의 OK110=1 (붙이면 지워짐)
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_2026_12_08; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
EXP_SUMS=8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5; EXP_PP=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d; OKV=${OK110:-}; unset OK110
( echo "== ① 손대기 전 확인 (worktree 는 아직 안 건드림) — 110 메모리 위험 확인 (OK110=1) · 큐에 2단계 잡 없음 (gbrlx* · r0p*) · 파티션 rtx3090 한도 ≥ 7 일 · 잡에 넘길 HOME · PATH · LD_LIBRARY_PATH (쉼표 · ldd)" \
 && echo "  ⚠ 메모리 위험 — 110 R0 어림 19.76 GB/장 (4 장) · 010 (402147) 은 실측 21.5 GB/장으로 R0 어림 16.94 보다 +4.6 GB 컸다 · 같은 차이면 110 은 ≈ 24.3 GB/장 = RTX 3090 24 GB 를 넘을 수 있다 (카드 · 장 수는 안 바꿨다)" \
 && { [ "$OKV" = 1 ] || { echo "⛔ OK110=1 이 없다 — 위 위험을 알고 내기로 1저자가 정했으면 셸에 OK110=1 을 친 다음 블록을 다시 붙인다 (블록을 붙이면 OK110 은 지워진다)"; false; }; } \
 && { SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
 && { TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; } \
 && { printf '%s\n' "$TL" | awk 'NF { n++; s = $1; if (s == "infinite" || s == "UNLIMITED") next; d = 0; if (s ~ /^[0-9]+-[0-9]+:[0-9]+:[0-9]+$/) { d = substr(s, 1, index(s, "-") - 1); s = substr(s, index(s, "-") + 1) } else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }; split(s, t, ":"); if (d * 86400 + t[1] * 3600 + t[2] * 60 + t[3] < 604800) bad = 1 } END { exit !(n > 0 && !bad) }' || { echo "⛔ 파티션 rtx3090 시간 한도 '$(printf '%s' "$TL" | tr '\n' ' ')' 가 7-00:00:00 보다 짧거나 못 읽는다 — -t 7-00:00:00 제출 불가"; false; }; } \
 && { C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; [ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 은 --export 를 쉼표로 자른다 · 그 경로를 빼거나 쉼표 없는 경로로 옮긴 셸에서 다시 붙인다"; false; }; } \
 && { LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || { echo "⛔ ldd 가 pw.x 를 못 읽는다 (없거나 동적 링크 실행 파일이 아니다 · 실행기 기본 PW = ~/apps/qe-7.4.1-gpu/bin/pw.x)"; false; }; } \
 && { NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' '); [ -z "$NF" ] || { echo "⛔ 잡에 넘길 환경 (HOME · PATH · LD_LIBRARY_PATH) 으로는 pw.x 라이브러리를 못 찾는다: $NF— 그 라이브러리 폴더를 LD_LIBRARY_PATH 에 넣은 셸에서 다시 붙인다"; false; }; } \
 && { CU=""; ! printf '%s\n' "$LDO" | grep -qE '^[[:space:]]*libcuda\.so\.1 => not found' || CU=" (libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다 · 잡은 GPU 노드의 드라이버를 쓴다)"; } \
 && { LM=$(printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { print $3; exit }'); [ -n "$LM" ] || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi 가 안 풀린다 — 실행기 런타임 (qe_gpu_setup) 이 MPI 를 못 정해 시작하지 않는다"; false; }; } \
 && { LM=${LM##*/}; echo "  ✓ OK110=1 · 큐에 2단계 잡 없음 · 파티션 한도 $(printf '%s\n' "$TL" | sort -u | tr '\n' ' ')· 잡 환경 쉼표 없음 · ldd not found 0$CU · libmpi $LM"; } \
 && echo "== ② 판 받기 — worktree ~/work/wt_gbsep 깨끗함 확인 · $B 끝으로 (이 세션 전용 ref 로 받아 SHA 고정 · 메인 저장소 체크아웃은 안 바꾼다)" \
 && { ! git -C "$W" rev-parse --git-dir >/dev/null 2>&1 || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbsep 에 커밋 안 된 변경이 있다"; false; }; } \
 && FR=refs/gbfetch/s$$-$RANDOM && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then GR=$W; else GR=$MAIN; fi; } && git -C "$GR" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$GR" rev-parse --verify -q "$FR^{commit}") && git -C "$GR" update-ref -d "$FR" \
 && { if [ "$GR" = "$W" ]; then git -C "$W" checkout -q --detach "$REV"; else git -C "$MAIN" worktree add -q --detach "$W" "$REV"; fi; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 = r0-fill 뒤 검수본 (세 폴더 SHA256SUMS) · 110_0.47 입력 · R0 통과 (NGPU=4 19.76 GB) · 정본 PP 목록 · pseudo · 실행기 sha256" \
 && ( cd "$I" && printf '%s\n' "efee2118a967ad469458b16ddb2471f75319c78e24861f177ad49c0f100afe8a  010_0.25/SHA256SUMS" "42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2  111_0.45/SHA256SUMS" "8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5  110_0.47/SHA256SUMS" | sha256sum -c --quiet - ) \
 && ( cd "$I/110_0.47" && sha256sum -c --quiet SHA256SUMS ) \
 && { grep -qE '^NGPU=4 PER_CARD_GB=19\.76 ' "$I/110_0.47/R0.txt" || { echo "⛔ 110_0.47 R0.txt 에 NGPU=4 19.76 줄이 없다"; false; }; } \
 && ( cd "$I/110_0.47" && printf '%s\n' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - ) \
 && ( cd "$P" && sha256sum -c --quiet "$I/110_0.47/PSEUDO_SHA256" ) \
 && ( cd "$W" && printf '%s\n' "a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - ) && echo "  ✓ 봉인 · 입력 · R0 (19.76 GB ≤ 23) · 정본 PP 목록 · pseudo · 실행기" \
 && echo "== ④ 제출 — gbrlx110 (110_0.47 · RTX 3090 4 장 · CPU 16 · -t 7-00:00:00 · 01_rigid_d08p00 → 02_rigid_d10p00 → 03_gb_relax → 04_open_relax · 잡 전용 새 폴더 ~/work/ibb_jobs/gbrlx110_<JOBID>)" \
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbrlx110 --gres=gpu:rtx3090:4 -c 16 -t 7-00:00:00 --export=NGPU=4,SRC="$I/110_0.47",REPO="$W",EXPECTED_SUMS_SHA256="$EXP_SUMS",EXPECTED_PP_SUMS_SHA256="$EXP_PP",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_relax_ibb.sbatch") \
 && J=${J_RAW%%;*} && { JRE='^[0-9]+(;[A-Za-z0-9_.-]+)?$'; [[ "$J_RAW" =~ $JRE ]] || { echo "⛔ sbatch 응답 비정상 ($J_RAW) — 접수 여부 미확인, squeue 로 실제 접수 여부 확인 뒤 재제출"; exit 11; }; } && echo "  JOBID gbrlx110 $J" \
 && echo "✅ 냈다 (gbrlx110 $J) — 감시: watch -n 30 'KIND=\"입계 이완\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh $J'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (접수 여부 미확인, 큐 확인 후 재제출)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)"; fi; false; }
```

## 사용자가 보는 것

- 붙이면 `== ①` … `== ④` 네 줄 머리와 `✓` 줄, 끝에 `✅ 냈다 (gbrlx111 <JOBID>) — 감시: watch -n 30 '…'` 가 나와요 (110 은 `gbrlx110`). 그 감시 줄을 그대로 복사해 붙이면 돼요.
- ① 이 통과하면 이렇게 나와요 (시험 출력 · libmpi 는 경로 없이 파일 이름만 찍혀요 — 시험은 호스트에 없을 가짜 이름 `libmpi.so.9999` 이고 ibb 에서는 pw.x 가 링크된 이름 (예: `libmpi.so.40`) 이 찍혀요 · 한도는 ibb 의 실제 값이 찍혀요):

```text
== ① 손대기 전 확인 (worktree 는 아직 안 건드림) — 큐에 2단계 잡 없음 (gbrlx* · r0p*) · 파티션 rtx3090 한도 ≥ 7 일 · 잡에 넘길 HOME · PATH · LD_LIBRARY_PATH (쉼표 · ldd)
  ✓ 큐에 2단계 잡 없음 · 파티션 한도 14-00:00:00 · 잡 환경 쉼표 없음 · ldd not found 0 · libmpi libmpi.so.9999
```

- ① 에서 멈추면 worktree 는 그대로예요 (받지도 옮기지도 않아요). 멈춤 줄은 시험에서 본 그대로 이런 꼴이에요 (라이브러리 이름은 ibb 꼴로 적었어요 — 시험은 호스트에 없을 가짜 이름 `….so.9999` 를 써요):
  - `⛔ 2단계 잡이 큐에 있다 (gbrlx010r1 ) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다`
  - `⛔ 파티션 rtx3090 시간 한도 '6-00:00:00 ' 가 7-00:00:00 보다 짧거나 못 읽는다 — -t 7-00:00:00 제출 불가` (`n/a` 처럼 못 읽는 꼴도 같은 줄)
  - `⛔ 잡에 넘길 변수에 쉼표가 있다 ( PATH ) — Slurm 은 --export 를 쉼표로 자른다 · …` (변수 이름만 찍고 값은 안 찍어요)
  - `⛔ 잡에 넘길 환경 (HOME · PATH · LD_LIBRARY_PATH) 으로는 pw.x 라이브러리를 못 찾는다: libcudart.so.12 — …` (못 찾은 라이브러리 이름이 다 찍혀요)
  - `⛔ 잡에 넘길 환경으로는 ldd 에 libmpi 가 안 풀린다 — …` · `⛔ ldd 가 pw.x 를 못 읽는다 (…)`
  - 110 만: 위험 줄 다음에 `⛔ OK110=1 이 없다 — …` (큐도 안 봐요)

  그다음 줄은 늘 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)` 예요. sbatch 응답이 이상하면 '접수 여부 미확인' 으로 따로 말해요 (그때는 `squeue` 로 먼저 봐요).
- 라이브러리 줄에서 멈추면 우회하지 말고 그 줄을 가져와요. `libcuda.so.1` 은 멈춤 줄에 안 나와요 (✓ 줄에 '빼고' 로만 적혀요).
- 같은 qos (5 장) 를 θ V1 이나 DEM 잡이 쓰고 있으면 Slurm 줄이 한동안 PENDING 일 수 있어요 — 실패가 아니에요.
- 잡이 시작하자마자 멈추면 실행기가 까닭을 낸 폴더 (블록을 붙인 셸의 현재 폴더) 의 `gbrlx111_<JOBID>.log` 와 잡 폴더 `STOPPED.txt` 에 남겨요 (HOME 이 안 넘어온 꼴은 잡 폴더를 만들기 전이라 `.log` 에만 있어요) — 다시 내지 말고 그 줄을 가져와요.
- 감시 화면 — 시험이 가짜 HOME 에서 실제 실행기 · 실제 감시 도구로 그린 꼴이에요 (경과 · GPU 숫자는 가짜라 `…` 로 가렸어요 · 가짜 QE 출력이 짧아서 이완 · 쌍극자 줄의 세부는 시험에서 비어 나왔어요 — 그 줄의 꼴은 r1 문서의 화면과 같아요). 도는 중:

```text
══ 입계 이완 · 잡 <JOBID> · <시각> ══
Slurm  gbrlx111 RUNNING · 경과 <경과> / 한도 7-00:00:00 · <노드>
폴더   ~/work/ibb_jobs/gbrlx111_<JOBID>
단계   01_rigid_d08p00[끝]  02_rigid_d10p00[끝]  03_gb_relax[끝]  04_open_relax[진행]
이완   relax · BFGS … 스텝 · SCF … 번 · E … Ry
       힘 최대 … · … eV/Å (크기 · 성분 · 문턱 성분 0.0257) · Total force … · P — · 정확도 …
쌍극자 Dipole … · 장 보정 … Ry (마지막 · dipfield)
R0     NGPU=3 PER_CARD_GB=16.62 LIMIT_GB=23 RESULT=통과 (실행기 · 시작 전 어림 · 힘 할당까지 · 장마다)
GPU    3 장 · 지금 … GB · 최대 … GB / 24 (장마다) · R0 문턱 23 GB
```

  끝 (수렴):

```text
══ 입계 이완 · 잡 <JOBID> · <시각> ══
Slurm  큐에 없음 · sacct: COMPLETED <경과> 0:0
폴더   ~/work/ibb_jobs/gbrlx111_<JOBID>
단계   01_rigid_d08p00[끝]  02_rigid_d10p00[끝]  03_gb_relax[끝]  04_open_relax[끝]
R0     NGPU=3 PER_CARD_GB=16.62 LIMIT_GB=23 RESULT=통과 (실행기 · 시작 전 어림 · 힘 할당까지 · 장마다)
GPU    3 장 · 최대 … GB / 24 (장마다) · R0 문턱 23 GB
끝     RC=0 WALL_S=…
판정   단계 수렴 (카드 R1 꼴) 4/4 ✅ · R0 통과 · 값 · 나머지 게이트는 판독 도구로 (gb_rigid_separation.py read --relax)
```

  110 은 `gbrlx110` · `NGPU=4 PER_CARD_GB=19.76` · `4 장` 으로 바뀌어요. 110 은 GPU 줄의 '최대' 를 특히 봐요 — 24 GB 에 가까워지면 위 위험이 실제로 온 거예요.

## 시험

`bash tools/wad/test_stage2_submit_blocks_v2.sh` → **168/168** (구조 32 · gbrlx111 51 경우 · gbrlx110 54 경우 — 12-15 19:12 `libcuda.so.1` 예외 경우 셋 c26g · c26h · c26i · 12-15 밤 링크 홈 경우 셋 c28 · c28b · c28c ·
12-16 리뷰 GL R15 경우 둘 c28d (링크 HOME 끝에 `/`) · c28e (중간 폴더 링크) 와 구조 '✓ 줄은 libmpi 파일 이름만' 더함 — 12-15 밤 판 블록으로 돌리면 c28d · c28e 가 계정 폴더가 든 경로를 찍어 빨개요 ·
12-17 리뷰 GM 경우 셋 c08h (큐에 gbrlx111 · 큐 이름 grep 이 깨짐 → 멈춤) · c01f · c02f (fetch 직후 다른 세션이 `FETCH_HEAD` 를 옛 판으로 덮음 → 끝 판으로 냄) 와 구조 '공용 FETCH_HEAD 안 씀 · 이 세션 전용 ref' 더함 —
12-16 판 블록 (`S2V2_DOC=`) 으로 돌리면 168 중 10 이 빨개요: 새 경우 셋 × 두 면 · 구조 넷) ·
`--mutate` → **변이 119/119 빨강** (111 58 · 110 61 — 블록 검사를 하나씩 끄거나 바꾸면 그 검사를 겨눈 경우가 다 빨개져요 · 파일 이름만 찍기 빼기 ×5 (c28 – c28e) · `${LM#*/}` 로 바꾸기 · 12-15 밤 판 가림으로 되돌리기 ×2 (c28d · c28e) ·
큐 무늬 끄기 · 이름 셋만 · `r0p` 빼기 · `gbrlx0` 만 · 첫 줄 못 봄 · 전 판 grep 줄로 되돌리기 · 판 받기를 전 판 `FETCH_HEAD` 줄로 되돌리기 ×2 · checkout 빼기) ·
공용 부품 `bash tools/wad/stage2_submit_testkit.sh --selftest` → **20/20** (s16 · s17 = 드라이버에도 링크된 진짜 ELF · 로그인 노드엔 없음 / GPU 노드엔 있음 · s18 = 시험 ldd 가 진짜 ldd 와 같은 출력 · s19 = 호스트 흉내 캐시 안에서도 가짜 이름이 안 풀림) (음성 포함 · 부품을 일부러 깬 꼴마다 빨강 확인).
리뷰 GL R20 (A-P2-4) 확인: 시스템 캐시에 `libmpi.so.40` · `libcudart.so.12` · `libcuda.so.1` 이 있는 호스트를 흉내 (`unshare -m` 안에서 ld.so.cache 바꿔 끼움) 내면 12-15 판 시험은 154 중 144 (c26 · c26b · c26f · c26g · c26h 가 두 면 다 거짓 빨강) 이고, 지금 판은 160/160 이에요.

- 가짜 HOME · 가짜 origin (friendly 브랜치 · 옛 판 → 입력 판) · 가짜 squeue · sinfo · sbatch 에서 블록 원문을 그대로 돌려요. 입력 세 폴더는 저장소 그대로이고, PP 목록의 P/Cl 두 줄만 가짜 지문이라 정본 PP 목록 sha256 도 시험 안에서만 바꿔 끼워요.
- pw.x 는 진짜 ELF 예요 (가짜 `libmpi.so.9999` · `libcudart.so.9999` 에 링크 · RPATH 없음 — 호스트에 없을 이름이라 시험 기계의 시스템 라이브러리가 대신 풀지 못해요 · 리뷰 GL R20) — 블록의 `ldd` 검사를 진짜 동적 링커가 답해요
  (시험 ldd = 진짜 ldd 와 같은 출력 · 호스트 캐시 (`/etc/ld.so.cache`) 만 끔 · 가짜 ldd 로는 그 검사가 헛것을 재요).
- 종단: 블록이 낸 sbatch 인자를 그대로 받아 Slurm 처럼 `--export` 를 쉼표로 잘라 그 변수 + `SLURM_*` 만 넘겨 실제 실행기 (`a2c302fd…`) 를 돌려요 — 하네스의 다른 변수는 안 새요.
  111 · 110 둘 다 4 단계 rc 0 · pw.x 4 회 · R0 통과 · `pseudo_local` 0500/0444 · 실행기 런타임이 잡이 받은 `LD_LIBRARY_PATH` 로 libmpi 를 풀었고, 실제 감시 도구가 위 두 화면을 그렸어요.
- 셋 중 하나를 뺀 꼴은 실행기가 pw.x 를 한 번도 안 돌리고 멈춰요: `HOME` → 48 줄 `HOME: unbound variable` (잡 폴더도 안 만듦) · `PATH` → 이 하네스에서는 가짜 `nvidia-smi` 를 못 찾아 'GPU 0 장' rc 2 · `LD_LIBRARY_PATH` → 런타임 (ldd) 이 libmpi 를 못 풀어 rc 2.
  핀 둘 중 하나가 빠지거나 대기 중에 입력 + 합계표 · PP + PP 목록이 같이 바뀌면 rc 3 이에요 (§19 와 같아요).
- 음성: 쉼표 — PATH · LD_LIBRARY_PATH · HOME 하나씩 · ldd — cudart 폴더 없음 · LD 없음 · 블록 셸에만 있는 `LD_PRELOAD` (잡에는 안 가니 `env -i` 로 잡혀요) · pw.x 없음 · libmpi 없는 pw.x ·
  파티션 한도 — 6 일 · 6-23:59:59 · 두 줄 중 하나 6 일 · `n/a` · `10080` · 빈 출력 · sinfo 실패 · 큐 — `gbrlx010r1` (worktree 안 건드림) · `gbrlx010` · `gbrlx111` · `gbrlx110` · `gbrlx111r1` · `r0p110b` · squeue 실패 ·
  110 — `OK110` 없음 · `OK110=yes` (둘 다 큐도 안 봐요). 양성: 한도 `infinite` · 경계 7-00:00:00 · θ V1 · DEM · 앞머리가 아닌 `xgbrlx9` 만 큐에 · `OK110=1` 은 붙인 뒤 셸에서 지워져요.
- root 로 돌리면 실행기는 `setpriv --bounding-set -dac_override,-dac_read_search,-fowner` 아래에서 돌아요 (안 빼면 root 에게 읽기 전용 `pseudo_local` 검사가 안 걸려요).

## 못 본 것 (ibb 에서만 알 수 있어요)

- **목록 꼴 `--export` 로 ibb 에서 돈 잡이 아직 없어요.** 시험은 '목록 + `SLURM_*` 만' 이라는 가장 좁은 꼴을 흉내내요. 진짜 Slurm 이 더 넣는 것 (slurmstepd 가 HOME · USER 를 채우는지 · TaskProlog · 사이트 설정) 은 몰라요 —
  더 넣어 주면 해가 없고, 셋 중 하나라도 안 들어가면 실행기가 pw.x 를 돌리기 전에 멈춰요 (시험 c14 의 음성 셋).
- **로그인 노드 ldd ≠ GPU 노드 ldd.** 블록은 로그인 노드에서 보고, 잡은 GPU 노드에서 돌아요. `libcuda.so.1` (드라이버) 하나는 그래서 빼고 봐요 — 시험은 드라이버에도 링크된 진짜 ELF 로 '로그인 노드엔 없음' 을 흉내내요 (testkit s16 · s17 · 경우 c26g · c26h).
  반대로 로그인 노드에서 통과해도 GPU 노드에서 실행기 런타임 검사가 멈출 수 있어요. ibb 의 pw.x 가 `libcuda.so.1` 을 직접 찾는지 (링크 목록) 는 아직 안 봤어요 (ibb 빌드 잡의 ldd 는 GPU 노드에서 libmpi · libnvomp 줄만 골라 찍었어요).
- **`module load gnu12/12.2.0`** — `module` 함수는 `ALL` 없이 잡에 안 넘어와서 실행기가 건너뛰어요. pw.x 가 gnu12 쪽 라이브러리를 쓴다면, 블록을 붙이는 셸에서 그 모듈이 이미 올라가 `LD_LIBRARY_PATH` 에 들어 있어야 해요 —
  아니면 블록의 ldd 검사가 `not found` (판이 안 맞으면 `version … not found`) 로 멈춰요. NVHPC · OpenMPI 쪽이 RPATH 로 풀리는지도 ibb 에서만 알아요.
- 블록이 넘기는 `PATH` · `LD_LIBRARY_PATH` 는 **붙이는 셸의 값 그대로**예요. 다른 셸 (모듈을 다르게 올린 셸) 에서 붙이면 다른 값이 가요 — ldd 검사도 그 값으로 봐요.
- 파티션 한도 출력 꼴 — 시험은 Slurm 의 꼴 (`D-HH:MM:SS` · `HH:MM:SS` · `infinite`) 을 흉내내요. ibb 의 실제 `sinfo -h -p rtx3090 -o %l` 은 아직 안 찍어 봤어요.
  블록은 파티션 한도만 봐요 — qos `rtx3090-5` 에 따로 시간 한도가 있고 7 일보다 짧으면, sbatch 가 거절하거나 (그때 블록은 '제출 안 함' 으로 멈춰요) 잡이 PENDING 에 머물 수 있어요 (감시 화면의 Slurm 줄에 까닭이 나와요).
- GPU 메모리 — 110 의 24 GB 위험은 시험으로 못 재요. 진짜 pw.x · 진짜 BFGS 도 없어요 (가짜 QE 출력은 짧은 꼴이라, 실행기 게이트 · 감시 판정의 세부는 그 도구들 자체 시험 몫이에요).
- `PATH` 를 뺀 꼴의 음성은 이 하네스에서 'GPU 0 장' 으로 멈춰요 — ibb 에서는 다른 곳에서 멈출 수 있어요 (하네스가 PATH 를 새지 않는다는 증거로만 써요).
