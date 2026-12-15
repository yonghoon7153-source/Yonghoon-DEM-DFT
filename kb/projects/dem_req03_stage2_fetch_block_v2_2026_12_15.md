---
title: "DEM 03 2 단계 회수 블록 v2 — 현행 실행기 잡 (gbrlx111 · gbrlx110 · gbrlx010r1) · 가리기 전 결속 확인 + 가린 회수 증명 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-15
tags: [dem, w_ad, grain-boundary, ibb, block, fetch]
status: 블록 · 가짜 HOME 시험 준비 끝 · 리뷰 전 (판독 쪽 고침 = gb_relax_parent_proofs.py 와 같은 묶음 · 반박 두 곳 요청 대상) · 아직 안 냄
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 회수 블록 v2 (현행 실행기 잡)

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §21 **발견 ②** 를 막는 회수 쪽 절반이에요.
판독 쪽 절반 (가린 회수 증명을 받는 길) 과 왜 이렇게 좁게 했는지는 `kb/projects/dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md` 에 있어요.

## 왜 새 판이 필요한가

- 현행 실행기 (`tools/wad/run_gb_relax_ibb.sbatch` · sha256 `a2c302fd…`) 는 PP 를 `<잡 폴더>/pseudo_local` (홈 아래 절대 경로) 에서 읽어서 `.out` 마다 홈 경로가 찍혀요.
- 그 실행기가 남기는 `<단계>.receipt` · `<단계>.postcheck` 의 `OUT_SHA256` 은 **가리기 전** `.out` 의 sha256 이에요. 402147 블록처럼 홈 경로를 `~` 로 가리면 저장소의 `.out` 과 어긋나서
  `read --relax` · `prepare --rerun` 이 `OUT_SHA256 불일치` 로 거부해요 (끝-끝 시험 `tools/wad/test_gbrlx010_rerun_e2e.sh` 가 재현).
- 이 판은 가리기 **전에** ibb 에서 영수증 · 사후 검사가 지금 잡 폴더 파일과 묶이는지 바이트로 확인하고, `.out` 마다 '가리기 전 sha256 · 가린 뒤 sha256' 짝을
  `redaction_proof.txt` 로 남겨요. 판독은 `OUT_SHA256` 이 어긋날 때만 이 짝을 보고, 짝이 없거나 틀리면 오늘처럼 거부해요.
- 402147 (옛 실행기 · 영수증 없음) 은 이 블록의 대상이 아니에요 — 옛 블록 `kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md` 를 그대로 써요 (②가 그런 폴더를 멈춰요).

## 언제 · 무엇을

- **언제:** 잡이 `squeue` 에서 빠진 뒤 (끝났든 멈췄든). 큐에 남아 있으면 ① 에서 멈추고 아무것도 안 바꿔요.
- **잡마다 두 값을 채운 판을 따로 내요:** 셋째 줄 `N=FILL_JOB_NAME; J=FILL_JOBID` → 예 `N=gbrlx111; J=<잡 번호>`. 자리표시 그대로면 ① 에서 멈춰요.
  · `gbrlx111` → 입력 `db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45` · 봉인 `42f4aa1e…`
  · `gbrlx110` → 입력 `db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47` · 봉인 `8a90c717…`
  · `gbrlx010r1` → 입력 `db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1` · 봉인 = **자리표시** (`FILL_AFTER_PREPARE_RERUN` · prepare --rerun 뒤 커밋된 그 폴더의 `SHA256SUMS` sha256 으로 채운 판을 낸다 — r1 제출 블록과 같은 값)
  · 그 밖의 이름은 ① 에서 멈춰요.
- **어디로:** `db/raw/dem_req03_gb_relax_stage2_2026_12_15/<이름>_<잡 번호>/` · 브랜치 `claude/friendly-meitner-lldvar`.
- **읽기만:** 잡 폴더 `~/work/ibb_jobs/<이름>_<잡 번호>` · `~/work/wt_gbsep` (실행기 worktree) · 메인 저장소의 작업 폴더.
- **새 worktree 는 파일을 안 풀어요:** `~/work/wt_fetch<잡 번호>` 를 `--no-checkout` 으로 만들고 색인만 읽은 뒤 회수 폴더 하나만 더해 커밋해요 (402147 블록과 같은 꼴).
  push 가 되면 그 worktree 를 지워요.

## 블록이 하는 일

1. **① 끝남 · 이름 · 봉인** — 이름이 셋 중 하나 · 잡 번호가 숫자 · 봉인 sha256 이 64 자 (자리표시면 멈춤) · `squeue` 에 그 잡 없음 (조회 실패도 멈춤) ·
   `done.txt` = `RC=N WALL_S=S` 한 줄 · N = 0 이면 `STOPPED.txt` 가 없어야 하고, N > 0 이면 `STOP …` 한 줄 (현행 실행기의 STOP 줄은 꼴이 여럿이라 머리만 본다) ·
   잡 폴더 `SHA256SUMS` 가 `sha256sum -c` 통과 · 그 파일의 sha256 = 이름의 봉인 · `PSEUDO_SHA256` 있음.
2. **② 요약 (멈추는 것은 하나)** — 영수증 · 사후 검사 수 · 오염 표지 (`*.tainted`) · 남은 `*.EXIT` · `resume_refused.log` 끝 줄을 찍는다 (경고만 · 그래도 회수).
   **`.out` 의 PP 줄이 하나라도 `…/pseudo_local/<파일>` 이 아니면 멈춘다** — 현행 실행기 잡이 아니다 (옛 실행기 폴더에 이 판을 쓰면 여기서 선다).
3. **③ 가리기 전 결속** — 영수증 · 사후 검사마다 실행기와 같은 꼴의 바이트를 지금 파일로 다시 만들어 (`STEP` · `RC` (영수증 0 · 사후 검사 = done RC) · `IN_SHA256` = `<단계>.in` ·
   `PP_SHA256` = `PSEUDO_SHA256` · `OUT_SHA256` = `<단계>.out` · `RUNTIME_SHA256` = 런타임 정본 `de3a046e…`) `cmp` 로 대조한다. 하나라도 다르면 **회수 안 하고 멈춘다** (다른 줄 이름만 찍는다).
   같으면 `(영수증, 출력, 가리기 전 sha256)` 을 적어 둔다.
4. **④ 새 worktree** — 메인 저장소에서 `fetch` → `~/work/wt_fetch<잡 번호>` (전 회 실패로 남은 것은 지우고 새로 · 이 저장소 worktree 가 아닌 폴더면 멈춤) ·
   origin 의 입력 폴더 `SHA256SUMS` = 잡 폴더 것 (`cmp`) · 목적 폴더가 origin 에 이미 있으면 멈춤.
5. **⑤ 복사 · 가림 · 증명 · 검사** — 잡 폴더 맨 위의 보통 파일만 (`pseudo_local` · `tmp_*` · `exit_stop.lock` 같은 폴더는 안 가져가고 `*.EXIT` 는 뺀다 · 뺀 것은 이름을 찍고 기록에 적는다) ·
   한 파일 50 MiB 넘으면 멈춤 · `$HOME` 과 실제 경로 (`cd ~ && pwd -P` — ibb 의 HOME 은 링크라 실행기 PP 줄엔 실제 경로 · 잡 폴더 · EXIT 도우미 기록엔 논리 경로가 남는다 · 12-15 확인 · 시험 c04 · c06) 를 긴 것부터 → `~` · **가림이 `.in` · 영수증 · 사후 검사 · `SHA256SUMS` · `PSEUDO_SHA256` · `manifest.json` · `R0.txt` 를 바꿨으면 멈춤** ·
   덧붙임 셋: `redaction_proof.txt` (③ 에서 묶인 것이 하나라도 있을 때 · 아래 꼴) · `sacct_<잡 번호>.txt` (못 읽으면 빼고 계속) · `collect_<잡 번호>.txt` (기록) ·
   홈 경로 · 계정 이름 (`$USER` 낱말) · IPv4 꼴이 남으면 멈춤 · `RAW_SHA256SUMS` 만들고 `sha256sum -c`.
6. **⑥ 커밋 → push (마지막 줄)** — 색인이 회수 폴더 밖을 건드리지 않는지 · 더한 파일 수 = 회수 파일 수 확인 뒤 커밋 · push 가 되면 같은 줄에서 임시 worktree 를 지우고 `✅ 회수 push 끝` 을 찍는다.
   인증을 물으면 입력 (그 줄 뒤에 다른 줄 없음).

`redaction_proof.txt` 꼴 (판독이 읽는 꼴 · `tools/wad/gb_relax_parent_proofs.py` 의 `read_redaction`):

```text
SCHEMA=gb_relax redaction-proof v1
JOB=<잡 번호> <이름>
BOUND <단계>.receipt OUT_SHA256 <단계>.out raw=<가리기 전 sha256> red=<가린 뒤 sha256>
BOUND <단계>.postcheck OUT_SHA256 <단계>.out raw=<…> red=<…>
```

- `raw` 는 그 영수증 · 사후 검사에 이미 적힌 `OUT_SHA256` 과 같은 값이에요 (새로 드러나는 값이 아니에요). 가린 파일의 원본 해시는 계정 이름을 맞혀 보는 데 쓸 수 있는데,
  현행 실행기 영수증이 이미 그 값을 담고 있어서 이 증명이 노출을 늘리지는 않아요 (리뷰 질문으로 남겨요).
- `red` 는 회수 폴더 `.out` 의 sha256 이에요. 판독은 `raw = 영수증 값` · `red = 저장소 파일` · `RAW_SHA256SUMS` 전수 통과 (증명도 그 목록 안) 일 때만 받아요.

## 성공하면 화면

```text
== ① 잡 gbrlx111 <번호> 끝남 · …
  ✓ 큐에 없음 · done RC=0 · STOPPED 없음 · 봉인 42f4aa1e… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음
== ② 요약 — …
  영수증 4 · 사후 검사 0 · 오염 표지 없음
  ✓ 출력 PP 줄 16 개 다 pseudo_local (현행 실행기 꼴)
== ③ 가리기 전 결속 — …
  ✓ 결속 4 개 (영수증 4 · 사후 검사 0) — 다 지금 파일과 같다
== ④ 새 worktree …
  판 <hash> <메시지>
== ⑤ 복사 …
  뺀 것 (d = 폴더): pseudo_local(d)
  ✓ 파일 N 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · 합 X MB · 홈 경로 가린 파일 K 개 · 가린 회수 증명 4 줄 · 누출 0 · RAW_SHA256SUMS 통과 · pseudo_local ok
== ⑥ 커밋 … — 아래 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)
  커밋 <hash> DEM 03 stage 2: <번호> gbrlx111 job folder raw (RC=0, home path redacted, redaction proof 4)
✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝 gbrlx111 <번호>' 라고 알려 주세요
```

멈추면 `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 …` 가 나와요. 그 두 줄을 이 세션에 붙여 주세요.

## 회수 뒤 (클라우드)

- `python3 tools/wad/gb_relax_parent_proofs.py redaction --dir <회수 폴더>` — 영수증 · 사후 검사마다 '직접 일치 · 가림 증명 · 거부' 를 찍어요 (끝 코드 0 = 다 받음).
- 그다음 판독 (`read --relax` · 필요하면 `prepare --rerun`) 은 평소대로예요. 증명 파일이 없거나 틀리면 오늘과 같은 `OUT_SHA256 불일치` 로 거부해요.

## 못 하는 것

- 실행기가 정말 영수증을 썼는지 (사람이 ibb 에서 영수증을 다시 만든 경우) 는 못 가려요 — ③ 은 '영수증 = 지금 파일' 만 봐요. 실행 중 무결성은 실행기 몫이에요.
- 가림이 홈 경로 바꾸기뿐이었는지는 회수 폴더에서 다시 못 봐요 (원본은 ibb 에만 있어요). 블록은 가림 전후로 `.in` · 영수증 · 봉인 파일이 안 바뀐 것만 확인해요.
- 증명은 서명이 아니에요 — 회수 폴더를 저장소에서 고치고 `RAW_SHA256SUMS` 까지 다시 만들면 못 막아요 (커밋 이력 검토 몫).
- 진짜 ibb 의 Slurm (`squeue` · `sacct` 출력 꼴) · 인증 · git 판 차이는 가짜 HOME 시험이 못 봐요.

## 시험

- 가짜 HOME 시험 `tools/wad/test_stage2_fetch_block_v2.sh` — 블록은 이 문서의 첫 `bash` 울타리에서 그대로 읽어요. 잡 폴더는 **실제 현행 실행기** (가짜 pw.x · 가짜 UPF ·
  PP 줄을 `$ESPRESSO_PSEUDO` 로 찍는다) 로 만들어요 (실행기의 영수증 꼴이 바뀌면 시험이 빨개져요). `--mutate` = 검사를 하나씩 끄면 빨개지는지.
- 끝-끝: `tools/wad/test_gbrlx010_rerun_e2e.sh` — 402147 꼴 부모 → 구 러너 부모 증명 → `prepare --rerun` → 현행 실행기 r1 잡 → **이 블록** → `read --relax` 가 받는지,
  현행 실행기 부모 (실패) → 이 블록 → `prepare --rerun` 이 받는지 · 증명을 빼거나 틀리면 거부하는지.

## 블록

```bash
set +H
# 검사용 · run 아님 — 현행 실행기 2 단계 잡 (gbrlx111 · gbrlx110 · gbrlx010r1) 이 끝난 뒤 잡 폴더 회수 → 가리기 전 영수증 결속 확인 → 홈 경로 가림 + 가린 회수 증명 → 새 worktree (파일은 안 풂) 에서 claude/friendly-meitner-lldvar 커밋 · push · 잡 폴더 · ~/work/wt_gbsep 는 읽기만
N=FILL_JOB_NAME; J=FILL_JOBID
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; JD=$HOME/work/ibb_jobs/${N}_$J; W=$HOME/work/wt_fetch$J; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53; CAP=52428800
case $N in gbrlx111) I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; EXP=42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2;; gbrlx110) I=db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47; EXP=8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5;; gbrlx010r1) I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; EXP=FILL_AFTER_PREPARE_RERUN;; *) I=; EXP=;; esac
{ ( TMP=$(mktemp -d) && trap 'rm -rf "$TMP"' EXIT && G=$TMP/g && mkdir "$G" && HP=$(cd "$HOME" && pwd -P) && U=${USER:-$(id -un)} \
 && if [ ${#HP} -gt ${#HOME} ]; then A1=$HP; A2=$HOME; else A1=$HOME; A2=$HP; fi \
 && E1=$(printf '%s\n' "$A1" | sed -e 's/[]\/$*.^[]/\\&/g') && E2=$(printf '%s\n' "$A2" | sed -e 's/[]\/$*.^[]/\\&/g') \
 && echo "== ① 잡 $N $J 끝남 · 이름 · 번호 · 봉인 자리 · done.txt 한 줄 · STOPPED.txt (RC>0 이면 STOP 한 줄 · RC=0 이면 없음) · 잡 폴더 봉인 · PSEUDO_SHA256" \
 && { [ -n "$I" ] || { echo "⛔ 잡 이름 '$N' 은 이 블록 대상이 아니다 (gbrlx111 · gbrlx110 · gbrlx010r1 만 · 402147 은 옛 블록)"; false; }; } \
 && { printf '%s\n' "$J" | grep -qxE '[0-9]+' || { echo "⛔ 잡 번호 '$J' 가 숫자가 아니다 (셋째 줄 J= 를 채운다)"; false; }; } \
 && { printf '%s\n' "$EXP" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ $N 의 봉인 sha256 이 아직 자리표시다 ($EXP) — 채운 판으로 다시"; false; }; } \
 && { SQ=$(squeue -u "$U" -h -o "%i") || { echo "⛔ squeue 조회 실패 — 잡이 끝났는지 모른다 (잠시 뒤 다시)"; false; }; } \
 && { ! printf '%s\n' "$SQ" | grep -qx "$J" || { echo "⛔ 잡 $J 이 아직 큐에 있다 — 큐에서 빠진 뒤 다시"; false; }; } \
 && { [ -d "$JD" ] || { echo "⛔ 잡 폴더 없음: ~/work/ibb_jobs/${N}_$J"; false; }; } \
 && { [ -s "$JD/done.txt" ] || { echo "⛔ done.txt 없음 — 실행기가 끝을 안 적었다"; false; }; } \
 && { DRC=$(sed -nE 's/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p' "$JD/done.txt") || true; } \
 && { [ "$(grep -c . "$JD/done.txt")" = 1 ] && [ -n "$DRC" ] || { echo "⛔ done.txt 가 'RC=N WALL_S=S' 한 줄이 아니다: $(head -c 80 "$JD/done.txt")"; false; }; } \
 && { STL=$(head -1 "$JD/STOPPED.txt" 2>/dev/null | sed -e "s#$E1#~#g" -e "s#$E2#~#g") || true; } \
 && if [ "$DRC" = 0 ]; then { [ ! -e "$JD/STOPPED.txt" ] || { echo "⛔ done RC=0 인데 STOPPED.txt 가 있다 ($STL)"; false; }; }; else { [ "$(grep -c . "$JD/STOPPED.txt" 2>/dev/null)" = 1 ] && grep -q '^STOP' "$JD/STOPPED.txt" || { echo "⛔ done RC=$DRC 인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다 (${STL:-없음})"; false; }; }; fi \
 && { ( cd "$JD" && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 잡 폴더 입력이 봉인 (SHA256SUMS) 과 다르다"; false; }; } \
 && { [ "$(sha256sum < "$JD/SHA256SUMS" | cut -c1-64)" = "$EXP" ] || { echo "⛔ 잡 폴더 SHA256SUMS ≠ $N 봉인 ${EXP:0:8}…"; false; }; } \
 && { [ -s "$JD/PSEUDO_SHA256" ] || { echo "⛔ PSEUDO_SHA256 없음 — 현행 실행기는 단계 전에 옮긴다 (잡 폴더 꼴이 아니다)"; false; }; } \
 && echo "  ✓ 큐에 없음 · done RC=$DRC · STOPPED ${STL:-없음} · 봉인 ${EXP:0:8}… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음" \
 && echo "== ② 요약 — 영수증 · 사후 검사 · 오염 표지 · 남은 EXIT · 재개 거부 · 출력의 PP 가 pseudo_local 에서 읽혔나 (아니면 멈춤)" \
 && NR=$(find "$JD/" -maxdepth 1 -type f -name '*.receipt' | wc -l) && NPC=$(find "$JD/" -maxdepth 1 -type f -name '*.postcheck' | wc -l) \
 && TN=$(cd "$JD" && find . -maxdepth 1 -name '*.tainted' -printf '%f ') && X=$(cd "$JD" && find . -maxdepth 2 -name '*.EXIT' -printf '%P ') \
 && echo "  영수증 $NR · 사후 검사 $NPC · 오염 표지 ${TN:-없음}" \
 && { [ -z "$TN" ] || echo "  ⚠ 오염 표지 — 실행기 사후 대조가 어긋난 단계다 (판독이 거부한다 · 그래도 회수)"; } \
 && { [ -z "$X" ] || echo "  ⚠ 남은 EXIT 파일: $X(QE 가 안 먹었다 · 회수에서 빼고 지우지 않는다)"; } \
 && { [ ! -s "$JD/resume_refused.log" ] || echo "  ⚠ 재개 거부 기록 (resume_refused.log) — 끝 줄: $(tail -1 "$JD/resume_refused.log" | sed -e "s#$E1#~#g" -e "s#$E2#~#g")"; } \
 && { PB=$(cd "$JD" && awk 'p { if ($1 !~ /\/pseudo_local\/[^\/]+$/) print FILENAME; p = 0 } /PseudoPot\. #.*read from file:/ { p = 1 }' *.out 2>/dev/null | LC_ALL=C sort -u | tr '\n' ' ') || true; } \
 && { [ -z "$PB" ] || { echo "⛔ PP 를 pseudo_local 밖에서 읽은 출력: $PB— 현행 실행기 잡이 아니다 (회수 안 함 · 이 세션에 붙여 주세요)"; false; }; } \
 && { NPP=$(cd "$JD" && cat ./*.out 2>/dev/null | grep -ac 'PseudoPot\. #') || true; } \
 && echo "  ✓ 출력 PP 줄 ${NPP:-0} 개 다 pseudo_local (현행 실행기 꼴)" \
 && echo "== ③ 가리기 전 결속 — 영수증 · 사후 검사마다 STEP · RC · 입력 · PP 목록 · 출력 · 런타임 sha256 이 지금 잡 폴더 파일과 같은가 (아니면 멈춤 · 회수 안 함)" \
 && HPP=$(sha256sum < "$JD/PSEUDO_SHA256" | cut -c1-64) && : > "$TMP/bound" \
 && for r in $(cd "$JD" && find . -maxdepth 1 -type f \( -name '*.receipt' -o -name '*.postcheck' \) -printf '%f\n' | LC_ALL=C sort); do
      n=${r%.*}; [ -f "$JD/$n.in" ] && [ -f "$JD/$n.out" ] || { echo "⛔ $r — $n.in 또는 $n.out 이 없다 (결속을 못 세운다 · 회수 안 함)"; exit 1; }
      HI=$(sha256sum < "$JD/$n.in" | cut -c1-64); HO=$(sha256sum < "$JD/$n.out" | cut -c1-64)
      if [ "${r##*.}" = receipt ]; then printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$HI" "$HPP" "$HO" "$RT"
      else printf 'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"; fi > "$TMP/want"
      cmp -s "$TMP/want" "$JD/$r" || { echo "⛔ $r 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: $(diff "$TMP/want" "$JD/$r" | sed -nE 's/^> ([A-Z_0-9]+)=.*/\1/p' | tr '\n' ' ')) — 회수 안 함 · 이 세션에 붙여 주세요"; exit 1; }
      printf '%s %s %s\n' "$r" "$n.out" "$HO" >> "$TMP/bound"
    done \
 && NB=$(wc -l < "$TMP/bound") && echo "  ✓ 결속 $NB 개 (영수증 $NR · 사후 검사 $NPC) — 다 지금 파일과 같다" \
 && echo "== ④ 새 worktree ~/work/wt_fetch$J (파일은 안 풂 · 색인만) ← $B 끝 · origin 봉인 대조 · 목적 폴더 없음" \
 && git -C "$MAIN" fetch -q origin "$B" \
 && { [ ! -e "$W" ] || git -C "$MAIN" worktree remove --force "$W" || { echo "⛔ ~/work/wt_fetch$J 가 있는데 이 저장소의 worktree 가 아니다 — 안 건드린다"; false; }; } \
 && git -C "$MAIN" worktree prune && git -C "$MAIN" worktree add -q --no-checkout --detach "$W" FETCH_HEAD && git -C "$W" read-tree HEAD \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' | cut -c1-90 \
 && { git -C "$W" show "HEAD:$I/SHA256SUMS" | cmp -s - "$JD/SHA256SUMS" || { echo "⛔ origin 의 $I/SHA256SUMS 가 잡 폴더 것과 다르다"; false; }; } \
 && { ! git -C "$W" cat-file -e "HEAD:$DST" 2>/dev/null || { echo "⛔ $DST 가 origin 에 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ⑤ 복사 (맨 위 보통 파일만 · *.EXIT 는 뺌) · 한 파일 ≤ 50 MiB · 홈 경로 가림 (봉인 · 영수증 파일은 안 바뀌어야) · 가린 회수 증명 · 누출 검사 · RAW_SHA256SUMS" \
 && { BIG=$(cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -size +"$CAP"c -printf '%f(%s B) '); [ -z "$BIG" ] || { echo "⛔ $CAP B 를 넘는 파일 — 저장소에 안 올린다: $BIG"; false; }; } \
 && SK=$(cd "$JD" && find . -mindepth 1 -maxdepth 1 \( ! -type f -o -name '*.EXIT' \) -printf '%f(%y)\n' | LC_ALL=C sort | tr '\n' ' ') && echo "  뺀 것 (d = 폴더): ${SK:-없음}" \
 && NF=0 && K=0 && : > "$TMP/changed" && for f in $(cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -printf '%f\n' | LC_ALL=C sort); do
      sed -e "s#$E1#~#g" -e "s#$E2#~#g" "$JD/$f" > "$G/$f" || exit 1; NF=$((NF+1)); cmp -s "$JD/$f" "$G/$f" || { K=$((K+1)); echo "$f" >> "$TMP/changed"; }
    done \
 && { BADCH=$(grep -E '\.(in|receipt|postcheck)$|^(SHA256SUMS|PSEUDO_SHA256|manifest\.json|R0\.txt)$' "$TMP/changed" | tr '\n' ' '); [ -z "$BADCH" ] || { echo "⛔ 가림이 봉인 · 영수증 파일을 바꿨다: $BADCH— 그 파일은 그대로여야 한다 (회수 안 함)"; false; }; } \
 && if [ "$NB" -gt 0 ]; then { printf 'SCHEMA=gb_relax redaction-proof v1\nJOB=%s %s\n' "$J" "$N"; while read -r r o h; do printf 'BOUND %s OUT_SHA256 %s raw=%s red=%s\n' "$r" "$o" "$h" "$(sha256sum < "$G/$o" | cut -c1-64)"; done < "$TMP/bound"; } > "$G/redaction_proof.txt"; fi \
 && { sacct -j "$J" -P -o JobID,JobName,State,ExitCode,Elapsed,Start,End > "$G/sacct_$J.txt" 2>/dev/null && [ -s "$G/sacct_$J.txt" ] || { rm -f "$G/sacct_$J.txt"; echo "  ⚠ sacct 못 읽음 — 빼고 회수"; }; } \
 && { if [ -d "$JD/pseudo_local" ] && ( cd "$JD/pseudo_local" && sha256sum -c --quiet "$JD/PSEUDO_SHA256" ) >/dev/null 2>&1; then PPL=ok; elif [ -d "$JD/pseudo_local" ]; then PPL=bad; else PPL=없음; fi; } \
 && printf '%s\n' "JOB=$J $N · 회수 $(date -u +%FT%TZ)" "RUNNER=현행 실행기 꼴 (receipt · postcheck · pseudo_local) — 실행기 sha256 은 회수에서 못 잰다 (제출 블록 기록)" "DONE=$(head -1 "$JD/done.txt")" "STOPPED=${STL:-없음}" "SEAL=SHA256SUMS sha256 $EXP · sha256sum -c 통과" "PP_LOCAL=$PPL (잡 폴더 pseudo_local · PSEUDO_SHA256 · 회수 시각)" "BOUND=$NB (영수증 $NR · 사후 검사 $NPC · 가리기 전 결속 확인 · redaction_proof.txt)" "TAINTED=${TN:-없음}" "EXIT_LEFT=${X:-없음}" "SKIPPED=${SK:-없음}" > "$G/collect_$J.txt" \
 && IPRE='(^|[^0-9.])((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])($|[^0-9.])' \
 && { ! grep -rlF -e "$HOME" -e "$HP" "$G" >/dev/null || { echo "⛔ 홈 경로가 남았다: $(cd "$G" && grep -rlF -e "$HOME" -e "$HP" . | tr '\n' ' ')"; false; }; } \
 && { ! grep -rlwF -- "$U" "$G" >/dev/null || { echo "⛔ 계정 이름 (낱말) 이 남았다 (파일:줄 $(cd "$G" && grep -rnwF -- "$U" . | cut -d: -f1,2 | head -5 | tr '\n' ' '))"; false; }; } \
 && { ! grep -rlE "$IPRE" "$G" >/dev/null || { echo "⛔ IP 주소 꼴이 있다 (파일:줄 $(cd "$G" && grep -rnE "$IPRE" . | cut -d: -f1,2 | head -5 | tr '\n' ' '))"; false; }; } \
 && ( cd "$G" && find . -maxdepth 1 -type f -printf '%f\n' | LC_ALL=C sort | xargs -d '\n' sha256sum > "$TMP/RAW" && mv "$TMP/RAW" RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && echo "  ✓ 파일 $NF 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · 합 $(du -sk "$G" | awk '{printf "%.1f", $1/1024}') MB · 홈 경로 가린 파일 $K 개 · 가린 회수 증명 $NB 줄 · 누출 0 · RAW_SHA256SUMS 통과 · pseudo_local $PPL" \
 && echo "== ⑥ 커밋 ($B · 회수 폴더 하나만 더함) — 아래 git push (인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)" \
 && mkdir -p "$W/$DST" && cp -r "$G/." "$W/$DST/" && git -C "$W" add -f -- "$DST" \
 && { [ -z "$(git -C "$W" diff --cached --name-status HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$W" diff --cached --name-only HEAD | grep -c .)" = "$(find "$G" -type f | grep -c .)" ] || { echo "⛔ 커밋이 회수 폴더 밖을 건드리거나 파일 수가 다르다 (색인 이상) — 멈춘다"; false; }; } \
 && git -C "$W" -c user.name=ibb -c user.email=ibb@localhost commit -q -m "DEM 03 stage 2: $J $N job folder raw (RC=$DRC, home path redacted, redaction proof $NB)" \
 && git --no-pager -C "$W" log -1 --format='  커밋 %h %s' | cut -c1-110
) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 · 잡 폴더 · ~/work/wt_gbsep 는 그대로)"; false; }; } && git -C "$W" push origin HEAD:refs/heads/$B && git -C "$MAIN" worktree remove --force "$W" && echo "✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝 $N $J' 라고 알려 주세요"
```
