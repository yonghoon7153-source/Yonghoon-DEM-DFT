---
title: "DEM 03 2 단계 gbrlx010r1 제출 블록 — 010 카드 R1 다시 돌리기 (3 장 · 7 일) · 2026-12-15"
date: 2026-12-15
updated: 2026-12-15
tags: [dem, w_ad, grain-boundary, ibb, block, rerun]
status: ⛔ 아직 못 씀 — 옛 실행기 부모 분기 (허브 §21 ①) · HOME 넘기기 · EXP_SUMS 자리표시 셋이 먼저 · 가짜 HOME 시험 66/66 (지금 판)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 gbrlx010r1 제출 블록

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 결정 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` (사용자 12-15 '권고대로' · active) 의 셋째 걸음이에요:
회수 (`kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md`) → `prepare --rerun --tag 02_open_relax` → **이 블록**.
허브 · `kb/open_items.md` · 결정 원장 · 도구는 안 고쳤어요 — 기록은 메인 세션 몫이에요.

## 지금은 붙이지 않아요 — 앞에 끝나 있어야 할 것 둘

1. **`010_0.25_r1` 폴더가 아직 없어요.** 402147 은 옛 실행기 (`f39bac4b…` · 12-09 제출 때 고정한 판) 로 돌아서 `02_open_relax.postcheck` 가 없고,
   지금 `prepare --rerun` 은 그 사후 증명을 요구해서 거부해요. 같은 문구를 옛 실행기로 만든 부모에서 다시 확인했어요 (회수 블록 문서 '⚠ 회수 뒤 바로 알아야 할 것' 절과 같은 내용):
   `멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (실패 단계 사후 입력/PP 검증 증명(02_open_relax.postcheck) 없음) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)`.
   옛 실행기 부모를 받는 길이 정해지고 (허브 §21 발견 ①) 폴더가 커밋 · push 된 뒤에야 이 블록이 쓸모가 있어요.
2. **`EXP_SUMS` 가 자리표시 (`FILL_AFTER_PREPARE_RERUN`) 예요.** 그대로 붙이면 블록이 ① 에서 멈추고 아무것도 안 바꿔요.
3. **`--export` 목록에 HOME 이 없어요** (메인 세션 12-15 확인). ALL 없이 내면 Slurm 판에 따라 잡에 HOME 이 안 넘어와 실행기 48 줄 (`PW=${PW:-$HOME/…}` · `set -u`) 에서 바로 멈춰요.
   402147 · R0 탐침은 `ALL` 로 내서 이 꼴은 ibb 에서 돈 적이 없어요. θ V1 블록은 `HOME="$HOME"` 을 목록에 더했어요 — 이 블록도 고친 판에서 같이 더하고, pw.x 잡은 `LD_LIBRARY_PATH` 없이 `ldd` 가 풀리는지도 같이 봐요.

내고 난 뒤의 걸림 하나 (이 블록 밖): 010r1 은 지금 실행기로 돌아서 영수증이 가리기 전 `.out` 의 sha256 을 적어요.
회수 때 홈 경로를 가리면 그 값이 어긋나 판독이 거부해요 (허브 §21 발견 ② · 111 · 110 도 같아요) — 010r1 판독 전에 그 고침이 먼저예요.

## 메인 세션이 채울 것 (prepare --rerun 뒤 · 한 줄)

- 저장소 뿌리에서 `sha256sum db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/SHA256SUMS | cut -c1-64` 를 내고,
  블록 넷째 줄 `EXP_SUMS=FILL_AFTER_PREPARE_RERUN;` 의 자리표시를 그 64 자로 바꿔요. 다른 줄은 안 바꿔요.
- `010_0.25_r1` (입력 · manifest · R0.txt · PSEUDO_SHA256 · SHA256SUMS) 과 회수 폴더가 `claude/friendly-meitner-lldvar` 에 push 된 뒤에 사용자에게 줘요 (블록이 그 브랜치 끝을 받아요).
- 채운 뒤 시험을 다시 돌려요 — 구조 검사가 '채운 값 = 저장소 `010_0.25_r1` SHA256SUMS 의 sha256' 인지, 그 폴더의 PSEUDO_SHA256 이 `EXP_PP` 인지 봐요.

## 블록이 하는 일

- **① 손대기 전 확인 (worktree 는 아직 안 건드림)** — `EXP_SUMS` 가 64 자 sha256 인지 · 큐에 `gbrlx010` · `gbrlx010r1` · `gbrlx111` · `gbrlx110` 이 없는지 (402147 이 아직 남아 있어도 멈춰요 · θ V1 `gbthv1` 은 다른 worktree 라 상관없어요) ·
  `sinfo -h -p rtx3090 -o %l` 이 7-00:00:00 이상인지 (`infinite` 통과 · 못 읽거나 짧으면 멈춤).
- **② 판 받기** — `~/work/wt_gbsep` 이 깨끗한지 보고 `claude/friendly-meitner-lldvar` 끝으로 (FETCH_HEAD 는 그 worktree 안에서). 없으면 새로 만들어요 — 저장소 전체를 풀어서 크지만, 402147 을 낸 worktree 라 보통은 있어요.
- **③ 봉인** — `010_0.25_r1/SHA256SUMS` 의 sha256 = `EXP_SUMS` · 거기 적힌 파일 일치 · 봉인 단계가 `02_open_relax_r1.in` 하나 (01 은 manifest 에서 옮겨 온 상태라 이 잡에서 안 돌아요) ·
  `R0.txt` 의 `NGPU=3 PER_CARD_GB=16.94 … R0_SOURCE=parent_estimate` 와 `LIMIT_GB=23` (부모 어림 · 실행기 R0 게이트가 16.94 ≤ 23 으로 통과시켜요) · 정본 PP 목록 · `~/work/pseudo` · 실행기 sha256 `a2c302fd…`.
- **④ 제출** — `-J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00` (실행기 머리 6 일을 제출 줄로 덮어요 · 코드는 그대로) · `--export` 는 장 수 · 입력 · worktree · 두 핀만 (`ALL` 안 씀 · `RUN_DIR` 없음).

Codex GI (b) · FU P1-4 운영 조건이 걸리는 곳: 잡 전용 폴더 = 실행기가 `~/work/ibb_jobs/gbrlx010r1_<JOBID>` 를 새로 만들어요 (이어 돌리기 없음) ·
읽기 전용 `pseudo_local` (폴더 0500 · 파일 0444) 도 실행기가 만들어요 · 동시 동기화 · 복원 · 재개 금지 = 큐 검사를 worktree 손대기 전에 하고, 대기 중에 입력 · PP 목록이 바뀌면 실행기가 두 핀으로 rc 3 으로 멈춰요.

## 사용자가 보는 것

- 붙이면 `== ①` … `== ④` 네 줄 머리와 `✓` 줄, 끝에 `✅ 냈다 (gbrlx010r1 <JOBID>) — 감시: watch -n 30 '…'` 가 나와요. 그 감시 줄을 그대로 복사해 붙이면 돼요.
- 멈추면 `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)` 가 나와요. sbatch 응답이 이상하면 '접수 여부 미확인' 으로 따로 말해요 (그때는 `squeue` 로 먼저 봐요).
- 같은 qos (5 장) 를 θ V1 (1 장) 이나 DEM 잡이 쓰고 있으면 Slurm 줄이 한동안 PENDING 일 수 있어요 — 실패가 아니에요.
- `--export` 는 §19 블록과 같은 꼴 (변수 목록 · `ALL` 없음) 이에요. ibb 에서 이 꼴로 돈 잡은 아직 없어요 (12-09 의 R0 탐침 넷 · 402147 은 그때 블록대로 `ALL,…` 로 냈고, 허브 블록 글은 12-11 · 12-13 에 고쳐졌어요).
  잡 안에 HOME 이 안 넘어오면 실행기가 첫 몇 초에 멈추고 `gbrlx010r1_<JOBID>.log` (낸 폴더) 에 까닭이 찍혀요 — 그때는 다시 내지 말고 그 줄을 가져와요.
- 감시 화면 — 시험이 가짜 HOME 에서 실제 실행기 · 실제 감시 도구로 그린 그대로예요 (시험 출력의 에너지 · 힘 · 쌍극자 · GPU 숫자는 가짜라 `…` 로 가렸어요). 01 은 안 나오고 단계가 하나예요.
  도는 중:

```text
══ 입계 이완 R1 · 잡 <JOBID> · <시각> ══
Slurm  gbrlx010r1 RUNNING · 경과 <경과> / 한도 7-00:00:00 · <노드>
폴더   ~/work/ibb_jobs/gbrlx010r1_<JOBID>
단계   02_open_relax_r1[진행]
이완   relax · BFGS … 스텝 · SCF … 번 · E … Ry
       힘 최대 … · … eV/Å (크기 · 성분 · 문턱 성분 0.0257) · Total force … · P — · 정확도 …
쌍극자 Dipole … Ry au · … Debye · 장 보정 … Ry (마지막 · dipfield)
R0     NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 (실행기 · 시작 전 어림 · 힘 할당까지 · 장마다)
GPU    3 장 · 지금 … GB · 최대 … GB / 24 (장마다) · R0 문턱 23 GB
```

  끝 (수렴):

```text
══ 입계 이완 R1 · 잡 <JOBID> · <시각> ══
Slurm  큐에 없음 · sacct: COMPLETED <경과> 0:0
폴더   ~/work/ibb_jobs/gbrlx010r1_<JOBID>
단계   02_open_relax_r1[끝]
R0     NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 (실행기 · 시작 전 어림 · 힘 할당까지 · 장마다)
GPU    3 장 · 최대 … GB / 24 (장마다) · R0 문턱 23 GB
끝     RC=0 WALL_S=…
판정   단계 수렴 (카드 R1 꼴) 1/1 ✅ · R0 통과 · 값 · 나머지 게이트는 판독 도구로 (gb_rigid_separation.py read --relax)
```

- 수렴 못 하고 끝나면 판정 줄이 `⚠ 걸림: 02_open_relax_r1` 이나 `⚠ 보류/중단 (…)` 꼴로 바뀌고 `STOPPED.txt` 줄이 보여요.
  `gbrlx010r1` 도 한도 · R1 에 걸리면 카드대로 010 값 없음이고, 그때 결과 전 개정 여부를 사용자에게 물어요 (결정 ⑤ · 같은 폴더로 다시 내지 않아요).
- R0 는 부모 어림이에요 — 부모 폴더 R0.txt (탐침 잡 401922 · `02_open_relax` 16.94 GB/장 ≤ 23) 를 그대로 옮긴 값이고 r1 입력을 직접 탐침한 값이 아니에요
  (r1 입력은 mixing_beta 0.2 → 0.1 · prefix/outdir · 넘긴 좌표만 달라요). 402147 의 실제 GPU 최대는 회수한 `gpumem.csv` 로 판독 때 봐요.

## 시험

`bash tools/wad/test_stage2_gbrlx010r1_block.sh` → **66/66** (시험 폴더 확인 4 · 구조 16 · 양성 6 경우 (점검 8) · 음성 28 경우 · 실제 실행기 종단 · 감시 화면 10) ·
`--mutate` → **변이 35/35 빨강** (블록 검사를 하나씩 끄면 그 검사를 겨눈 경우가 다 빨개져요 — 큐 정규식에서 `010r1` 을 빼면 큐에 010r1 이 있어도 냈다로 바뀌는 것 포함).
시험 폴더는 임시 저장소 사본에서 실제 실행기 (가짜 pw.x · 01 수렴 · 02 EXIT 정지 꼴) → 회수 꼴 복사 → 실제 `prepare --rerun` 으로 만들어요 (실제 `db/inputs` 에는 안 써요).
`EXP_SUMS` 는 시험 안에서만 시험 폴더 값으로 바꿔 끼워요. root 로 돌리면 실행기는 setpriv 로 DAC 우회 권한을 뺀 채 돌아요 (그래야 읽기 전용 `pseudo_local` 검사가 root 에게도 걸려요).

종단에서 확인한 것: 실행기는 `010_0.25_r1` 봉인에서 단계 `02_open_relax_r1` 하나만 잡 폴더로 옮기고 그것만 돌려요 (01 입력 · 출력은 잡 폴더에 안 들어와요) ·
R0 게이트는 `NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=… · R0_SOURCE=parent_estimate` 로 통과해요 ·
`--export` 핀 하나가 빠지거나 대기 중에 입력 + 합계표 · PP + PP 목록이 같이 바뀌면 rc 3 · pw.x 0 회예요.

## 따로 고칠 곳 (메인 세션 몫 · 이 문서는 안 고침)

- 허브 §19 의 111 · 110 제출 블록은 큐 검사가 `grep -qxE 'gbrlx(010|111|110)'` 라 `gbrlx010r1` 을 못 잡고 (줄 전체 일치), 판 받기가 큐 검사보다 먼저예요.
  010r1 이 도는 중에 붙이면 `wt_gbsep` 을 옮기고 111 을 내요 (5 장 한도라 대기에 걸리고, 바뀐 입력은 실행기 핀이 막지만 '한 번에 하나' 가 깨져요).
  두 블록도 이 블록처럼 `010r1` 을 넣고, 결정 ③ 대로 `-t 7-00:00:00` · 파티션 한도 확인을 넣어야 해요.

```bash
set +H
# DEM 03 2단계 — 010 카드 R1 다시 돌리기 gbrlx010r1 (3 장 · -t 7-00:00:00 · 사슬당 한 번) 제출 · 결정 D-2026-12-15-dem-req03-gbrlx010-rerun-r1 (1저자 = 사용자 · 12-15 비준)
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; P=$HOME/work/pseudo
EXP_SUMS=FILL_AFTER_PREPARE_RERUN; EXP_PP=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d
( echo "== ① 손대기 전 확인 — 봉인 핀 채움 · 2단계 잡 큐 없음 (gbrlx010 · 010r1 · 111 · 110) · 파티션 rtx3090 시간 한도 ≥ 7 일 (worktree 는 아직 안 건드림)" \
 && { printf '%s\n' "$EXP_SUMS" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ EXP_SUMS 가 아직 자리표시다 — prepare --rerun 뒤 010_0.25_r1/SHA256SUMS 의 sha256 을 채운 판을 받아 붙인다"; false; }; } \
 && { SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { ! printf '%s\n' "$SQ" | grep -qxE 'gbrlx(010|010r1|111|110)' || { echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -xE 'gbrlx(010|010r1|111|110)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false; }; } \
 && { TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; } \
 && { printf '%s\n' "$TL" | awk 'NF { n++; s = $1; if (s == "infinite" || s == "UNLIMITED") next; d = 0; if (s ~ /^[0-9]+-[0-9]+:[0-9]+:[0-9]+$/) { d = substr(s, 1, index(s, "-") - 1); s = substr(s, index(s, "-") + 1) } else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }; split(s, t, ":"); if (d * 86400 + t[1] * 3600 + t[2] * 60 + t[3] < 604800) bad = 1 } END { exit !(n > 0 && !bad) }' || { echo "⛔ 파티션 rtx3090 시간 한도 '$(printf '%s' "$TL" | tr '\n' ' ')' 가 7-00:00:00 보다 짧거나 못 읽는다 — -t 7-00:00:00 제출 불가"; false; }; } \
 && echo "  ✓ 핀 채움 · 큐에 2단계 잡 없음 · 파티션 한도 $(printf '%s\n' "$TL" | sort -u | tr '\n' ' ')" \
 && echo "== ② 판 받기 — worktree ~/work/wt_gbsep 깨끗함 확인 · $B 끝으로 (메인 저장소 체크아웃은 안 바꾼다)" \
 && { ! git -C "$W" rev-parse --git-dir >/dev/null 2>&1 || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbsep 에 커밋 안 된 변경이 있다"; false; }; } \
 && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then git -C "$W" fetch -q origin "$B" && git -C "$W" checkout -q --detach FETCH_HEAD; else git -C "$MAIN" fetch -q origin "$B" && git -C "$MAIN" worktree add -q --detach "$W" FETCH_HEAD; fi; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-80 \
 && echo "== ③ 봉인 = prepare --rerun 이 만든 010_0.25_r1 (단계 02_open_relax_r1 하나 · 01 은 옮겨 옴) · R0 부모 어림 (NGPU=3 16.94 GB) · 정본 PP 목록 · pseudo · 실행기 sha256" \
 && ( cd "$I" && printf '%s\n' "$EXP_SUMS  SHA256SUMS" | sha256sum -c --quiet - ) \
 && ( cd "$I" && sha256sum -c --quiet SHA256SUMS ) \
 && { [ "$(grep -cE '^[0-9a-f]{64}  [0-9][0-9]_[^/ ]+\.in$' "$I/SHA256SUMS")" = 1 ] && grep -qxE '[0-9a-f]{64}  02_open_relax_r1\.in' "$I/SHA256SUMS" || { echo "⛔ 010_0.25_r1 봉인의 단계가 02_open_relax_r1.in 하나가 아니다"; false; }; } \
 && { grep -qE '^NGPU=3 PER_CARD_GB=16\.94 .* R0_SOURCE=parent_estimate$' "$I/R0.txt" && grep -qx 'LIMIT_GB=23' "$I/R0.txt" || { echo "⛔ 010_0.25_r1 R0.txt 에 NGPU=3 16.94 GB (parent_estimate) · LIMIT_GB=23 줄이 없다"; false; }; } \
 && ( cd "$I" && printf '%s\n' "$EXP_PP  PSEUDO_SHA256" | sha256sum -c --quiet - ) \
 && ( cd "$P" && sha256sum -c --quiet "$I/PSEUDO_SHA256" ) \
 && ( cd "$W" && printf '%s\n' "a2c302fdae8c3c436003d6e0a587763b05f3c9c079e309bc1f8814563b9fd0f3  tools/wad/run_gb_relax_ibb.sbatch" | sha256sum -c --quiet - ) && echo "  ✓ 봉인 · 단계 하나 · R0 (16.94 ≤ 23 GB · 부모 어림) · 정본 PP · pseudo · 실행기" \
 && echo "== ④ 제출 — gbrlx010r1 · 3 장 · CPU 12 · -t 7-00:00:00 · 잡 전용 새 폴더 ~/work/ibb_jobs/gbrlx010r1_<JOBID> (이어 돌리기 없음)" \
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 --export=NGPU=3,SRC="$I",REPO="$W",EXPECTED_SUMS_SHA256="$EXP_SUMS",EXPECTED_PP_SUMS_SHA256="$EXP_PP" "$W/tools/wad/run_gb_relax_ibb.sbatch") \
 && J=${J_RAW%%;*} && { JRE='^[0-9]+(;[A-Za-z0-9_.-]+)?$'; [[ "$J_RAW" =~ $JRE ]] || { echo "⛔ sbatch 응답 비정상 ($J_RAW) — 접수 여부 미확인, squeue 로 실제 접수 여부 확인 뒤 재제출"; exit 11; }; } && echo "  JOBID gbrlx010r1 $J" \
 && echo "✅ 냈다 (gbrlx010r1 $J) — 감시: watch -n 30 'KIND=\"입계 이완 R1\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh $J'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (접수 여부 미확인, 큐 확인 후 재제출)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)"; fi; false; }
```
