---
title: "DEM 03 2 단계 gbrlx010r1 제출 블록 — 010 카드 R1 다시 돌리기 (3 장 · 7 일) · 2026-12-15"
date: 2026-12-15
updated: 2026-12-17
tags: [dem, w_ad, grain-boundary, ibb, block, rerun]
status: ⛔ 아직 못 씀 — 옛 실행기 부모 분기 (허브 §21 ①) · EXP_SUMS 자리표시 둘이 먼저 · 잡 환경 셋 (HOME · PATH · LD_LIBRARY_PATH) 은 12-15 고침 · libcuda.so.1 예외 (111 · 110 블록 v2 와 같게) 12-15 고침 · ① ✓ 줄 libmpi 는 파일 이름만 (리뷰 GL R15 · 12-16) · 큐 = bash 무늬 · 판 받기 = 이 세션 전용 ref (리뷰 GM P2-f · P2-b · 12-17) · 가짜 HOME 시험 95/95 · 변이 65/65 (지금 판)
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
   (12-15 고침 후보 = 옛 실행기 부모 증명 `legacy_parent_proof.json` · `kb/projects/dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md` — 메인 세션 검토 · 반박 전 · 결과 전 개정 자리는 그 문서 §9.)
2. **`EXP_SUMS` 가 자리표시 (`FILL_AFTER_PREPARE_RERUN`) 였어요** — ⏩ 12-17 서브: 실제 발급한 `010_0.25_r1/SHA256SUMS` 의 sha256 `035ad11242b22c89…` 로 채움 (임시 사본 · 12-15 미리 낸 값 · Codex GL 재현값과 바이트 같음). 그대로 붙이면 블록이 ① 에서 멈추고 아무것도 안 바꿔요.
3. **(고침 12-15) 이제 `--export` 목록에 `HOME` · `PATH` · `LD_LIBRARY_PATH` 를 넘겨요** (`ALL` 은 여전히 안 써요). 전 판은 HOME 이 없어서, ALL 없이 내면 잡에 HOME 이 안 넘어와 실행기 48 줄 (`PW=${PW:-$HOME/…}` · `set -u`) 에서 바로 멈췄어요 (메인 세션 12-15 확인).
   내기 전에 ① 에서 셋에 쉼표가 없는지, 잡이 받을 셋만으로 (`env -i HOME PATH LD_LIBRARY_PATH ldd ~/apps/qe-7.4.1-gpu/bin/pw.x`) 라이브러리가 다 풀리고 libmpi 가 절대 경로로 나오는지 봐요 — 아니면 그 이름을 찍고 멈춰요 (`libcuda.so.1` 하나는 빼고 봐요 · 아래 '사용자가 보는 것').
   111 · 110 블록 v2 (`kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md`) 와 같은 줄이에요. 402147 · R0 탐침은 `ALL` 로 내서 이 목록 꼴은 ibb 에서 아직 돈 적이 없어요 (그 절의 '못 본 것').

내고 난 뒤의 걸림 하나 (이 블록 밖): 010r1 은 지금 실행기로 돌아서 영수증이 가리기 전 `.out` 의 sha256 을 적어요.
회수 때 홈 경로를 가리면 그 값이 어긋나 판독이 거부해요 (허브 §21 발견 ② · 111 · 110 도 같아요) — 010r1 판독 전에 그 고침이 먼저예요.

## 메인 세션이 채울 것 (prepare --rerun 뒤 · 한 줄)

- 저장소 뿌리에서 `sha256sum db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1/SHA256SUMS | cut -c1-64` 를 내고,
  블록 넷째 줄 `EXP_SUMS=FILL_AFTER_PREPARE_RERUN;` 의 자리표시를 그 64 자로 바꿔요. 다른 줄은 안 바꿔요.
- `010_0.25_r1` (입력 · manifest · R0.txt · PSEUDO_SHA256 · SHA256SUMS) 과 회수 폴더가 `claude/evac-2026-12-16` 에 push 된 뒤에 사용자에게 줘요 (블록이 그 브랜치 끝을 받아요 · 대피 12-16 동안의 가지 — 복귀 뒤에는 friendly 로 되돌려요).
- 채운 뒤 시험을 다시 돌려요 — 구조 검사가 '채운 값 = 저장소 `010_0.25_r1` SHA256SUMS 의 sha256' 인지, 그 폴더의 PSEUDO_SHA256 이 `EXP_PP` 인지 봐요.
- (12-16 · 리뷰 GL R9) 다시 돌리기 발급 한도는 장부 둘이 지켜요 — 부모 폴더의 `rerun_ledger.json` (발급할 때 새로 만들어요 · 이미 있으면 거부) 과 저장소 뿌리의 공용 장부 `.gb_relax_ledger.json` (같은 부모 지문이면 거부).
  둘 다 지워지면 도구로는 두 번째 발급을 못 막아요. 그래서 `prepare --rerun` 은 **한 세션 (메인 세션) 만** 내고, `GB_RELAX_LEDGER` 를 주지 않아 공용 장부 하나만 쓰고,
  새 `010_0.25_r1` 과 부모 폴더 (`gbrlx010_402147`) 의 `rerun_ledger.json` · 공용 장부를 **같은 커밋**에 넣어요.
  (12-16 다시 낸 값 — 고친 도구로 0be078d00 의 402147 실물에서: 부모 증명 `1b51c8cd…` · `010_0.25_r1/SHA256SUMS` `035ad112…` · `02_open_relax_r1.in` `0c00d163…` · 12-15 값과 바이트 같아요.)
- (12-17 서브) 결과 전 개정 ① 의 결정 ID `D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent` (원장 active · 사용자 12-16 '권고대로') 를 블록 둘째 줄 주석에 더했어요 — 블록의 검사 · 제출 줄은 그대로예요.

## 블록이 하는 일

- **① 손대기 전 확인 (worktree 는 아직 안 건드림)** — `EXP_SUMS` 가 64 자 sha256 인지 · 큐에 이름이 `gbrlx` 나 `r0p` 로 시작하는 잡이 없는지 (12-17 리뷰 GM P2-f — 조회에 성공한 목록을 bash 무늬로 봐요 · 전 판은 grep 이 깨지면 '없음' 으로 읽었어요) (402147 `gbrlx010` 이 아직 남아 있어도 · R0 탐침 `r0p*` 가 있어도 멈춰요 · θ V1 `gbthv1` 은 다른 worktree 라 상관없어요) ·
  `sinfo -h -p rtx3090 -o %l` 이 7-00:00:00 이상인지 (`infinite` 통과 · 못 읽거나 짧으면 멈춤) · 잡에 넘길 `HOME` · `PATH` · `LD_LIBRARY_PATH` 에 쉼표가 없는지 ·
  그 셋만으로 `ldd ~/apps/qe-7.4.1-gpu/bin/pw.x` (실행기 기본 PW · 블록은 `PW` 를 안 넘겨요) 에 `not found` 가 없고 (`libcuda.so.1` 하나는 예외 — GPU 드라이버라 로그인 노드엔 없을 수 있어요) libmpi 가 절대 경로로 풀리는지.
- **② 판 받기** — `~/work/wt_gbsep` 이 깨끗한지 보고 `claude/evac-2026-12-16` 끝으로 — **이 세션 전용 ref (`refs/gbfetch/s<셸 번호>-<난수>`) 로 받아 그 SHA (`REV`) 를 잡고 ref 는 바로 지운 뒤 `REV` 로 옮겨요** (12-17 리뷰 GM P2-b · 전 판은 공용 `FETCH_HEAD` 를 읽어 그사이 다른 세션의 fetch 가 끼어들 수 있었어요).
  없으면 새로 만들어요 — 저장소 전체를 풀어서 크지만, 402147 을 낸 worktree 라 보통은 있어요.
- **③ 봉인** — `010_0.25_r1/SHA256SUMS` 의 sha256 = `EXP_SUMS` · 거기 적힌 파일 일치 · 봉인 단계가 `02_open_relax_r1.in` 하나 (01 은 manifest 에서 옮겨 온 상태라 이 잡에서 안 돌아요) ·
  `R0.txt` 의 `NGPU=3 PER_CARD_GB=16.94 … R0_SOURCE=parent_estimate` 와 `LIMIT_GB=23` (부모 어림 · 실행기 R0 게이트가 16.94 ≤ 23 으로 통과시켜요) · 정본 PP 목록 · `~/work/pseudo` · 실행기 sha256 `a2c302fd…`.
- **④ 제출** — `-J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00` (실행기 머리 6 일을 제출 줄로 덮어요 · 코드는 그대로) · `--export` 는 장 수 · 입력 · worktree · 두 핀 + `HOME` · `PATH` · `LD_LIBRARY_PATH` (`ALL` 안 씀 · `RUN_DIR` 없음).

Codex GI (b) · FU P1-4 운영 조건이 걸리는 곳: 잡 전용 폴더 = 실행기가 `~/work/ibb_jobs/gbrlx010r1_<JOBID>` 를 새로 만들어요 (이어 돌리기 없음) ·
읽기 전용 `pseudo_local` (폴더 0500 · 파일 0444) 도 실행기가 만들어요 · 동시 동기화 · 복원 · 재개 금지 = 큐 검사를 worktree 손대기 전에 하고, 대기 중에 입력 · PP 목록이 바뀌면 실행기가 두 핀으로 rc 3 으로 멈춰요.

## 사용자가 보는 것

- 붙이면 `== ①` … `== ④` 네 줄 머리와 `✓` 줄, 끝에 `✅ 냈다 (gbrlx010r1 <JOBID>) — 감시: watch -n 30 '…'` 가 나와요. 그 감시 줄을 그대로 복사해 붙이면 돼요.
- ① 이 통과하면 `  ✓ 핀 채움 · 큐에 2단계 잡 없음 · 파티션 한도 … · 잡 환경 쉼표 없음 · ldd not found 0 · libmpi libmpi.so.40` 꼴 한 줄이 나와요 (libmpi 는 pw.x 가 링크된 것의 파일 이름만 찍어요 — 경로 · 별칭은 안 찍어요.
  12-15 111 블록 (v2 · `$HOME` 만 줄이던 판) 은 계정 이름이 든 실제 경로를 찍었고, 12-15 밤 판 (`$HOME` · `cd ~ && pwd -P` 를 `~` 로) 도 HOME 끝 `/` · 중간 폴더 링크에서는 그대로 찍었어요 (12-16 리뷰 GL R15) · 시험 c27 – c27e).
  `libcuda.so.1` (GPU 드라이버) 하나만 `not found` 면 넘어가고 ✓ 줄 끝에 `(libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다 · …)` 가 붙어요 (111 · 110 블록 v2 와 같은 줄 · 시험 c26g–i).
- 멈추면 `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)` 가 나와요. sbatch 응답이 이상하면 '접수 여부 미확인' 으로 따로 말해요 (그때는 `squeue` 로 먼저 봐요).
  ① 의 멈춤 (worktree 는 그대로): 자리표시 · `⛔ 2단계 잡이 큐에 있다 (… )` · 파티션 한도 · `⛔ 잡에 넘길 변수에 쉼표가 있다 ( PATH )` (이름만 찍어요) ·
  `⛔ 잡에 넘길 환경 (HOME · PATH · LD_LIBRARY_PATH) 으로는 pw.x 라이브러리를 못 찾는다: <라이브러리 이름> — …` · libmpi 가 안 풀림 · pw.x 를 못 읽음.
  라이브러리 줄에서 멈추면 우회하지 말고 그 줄을 가져와요 (`libcuda.so.1` 은 멈춤 줄에 안 나와요 — ✓ 줄에 '빼고' 로만 적혀요).
- 같은 qos (5 장) 를 θ V1 (1 장) 이나 DEM 잡이 쓰고 있으면 Slurm 줄이 한동안 PENDING 일 수 있어요 — 실패가 아니에요.
- `--export` 는 111 · 110 블록 v2 와 같은 꼴 (변수 목록 + `HOME` · `PATH` · `LD_LIBRARY_PATH` · `ALL` 없음) 이에요. ibb 에서 이 꼴로 돈 잡은 아직 없어요 (12-09 의 R0 탐침 넷 · 402147 은 그때 블록대로 `ALL,…` 로 냈어요).
  그래도 잡 안에 셋 중 하나가 안 넘어오면 실행기가 pw.x 를 돌리기 전에 멈추고 낸 폴더 (블록을 붙인 셸의 현재 폴더) 의 `gbrlx010r1_<JOBID>.log` 에 까닭이 찍혀요 — 그때는 다시 내지 말고 그 줄을 가져와요.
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

`bash tools/wad/test_stage2_gbrlx010r1_block.sh` → **95/95** (시험 폴더 확인 4 · 구조 19 · 56 경우 점검 72 — 양성 15 경우 + 실제 실행기 종단 · 감시 화면 · 음성 40 경우 ·
12-17 리뷰 GM 경우 셋 c08h (큐에 gbrlx111 · 큐 이름 grep 이 깨짐 → 멈춤) · c01f · c02f (fetch 직후 다른 세션이 `FETCH_HEAD` 를 옛 판으로 덮음 → 끝 판으로 냄) 와 구조 '공용 FETCH_HEAD 안 씀 · 이 세션 전용 ref' 더함 — 12-16 판 블록 (`R1_DOC=`) 으로 돌리면 95 중 5 가 빨개요) ·
`--mutate` → **변이 65/65 빨강** (12-17: 큐 무늬 · 판 받기 변이로 바꿈 · 전 판 grep 줄 · 전 판 `FETCH_HEAD` 줄로 되돌리기 포함) (블록 검사를 하나씩 끄거나 바꾸면 그 검사를 겨눈 경우가 다 빨개져요 — libcuda.so.1 예외 4 · 리뷰 GL R15 8 (파일 이름만 찍기 빼기 ×5 · `${LM#*/}` · 12-15 밤 판 가림으로 되돌리기 ×2) 포함 · 큐 정규식을 §19 꼴이나 이 블록의 옛 꼴 `gbrlx(010|010r1|111|110)` 로 되돌리면 `gbrlx010r1` · `gbrlx111r1` 이 있어도 냈다로 바뀌는 것 포함) ·
공용 부품 `bash tools/wad/stage2_submit_testkit.sh --selftest` → **20/20** (111 · 110 블록 v2 시험과 같은 부품).
시험 폴더는 임시 저장소 사본에서 실제 실행기 (가짜 pw.x · 01 수렴 · 02 EXIT 정지 꼴) → 회수 꼴 복사 → 실제 `prepare --rerun` 으로 만들어요 (실제 `db/inputs` 에는 안 써요).
`EXP_SUMS` 는 시험 안에서만 시험 폴더 값으로 바꿔 끼워요. root 로 돌리면 실행기는 setpriv 로 DAC 우회 권한을 뺀 채 돌아요 (그래야 읽기 전용 `pseudo_local` 검사가 root 에게도 걸려요).
블록 경우의 pw.x 는 진짜 ELF (가짜 `libmpi.so.9999` · `libcudart.so.9999` 에 링크 · RPATH 없음 — 호스트에 없을 이름 · 리뷰 GL R20) 라서 블록의 `ldd` 검사를 진짜 동적 링커가 답해요 (시험 ldd 는 호스트 캐시만 꺼요).
링크 홈 경우 (c27 – c27e) 는 HOME 을 실제 폴더 (`data/zz_acct_…`) 를 가리키는 링크로 두거나 (c27 = 시험 ldd 출력을 바꾸는 가짜 ldd · c27b = LD 가 실제 경로 · c27c = LD 가 논리 경로 · c27d = HOME 끝에 `/`) ·
`~/apps` 를 다른 곳 (`data/zz_acct_…`) 을 가리키는 중간 링크로 두고 (c27e), ✓ 줄이 `libmpi libmpi.so.9999` 이고 블록 출력 어디에도 실제 경로 · 그 폴더 이름 · 논리 HOME · 시험 임시 폴더 경로가 없는지 봐요.
12-15 밤 판 블록으로 돌리면 c27d · c27e 가 계정 폴더가 든 경로를 찍어 빨개요 (12-16 확인). 호스트 캐시에 `libmpi.so.40` · `libcudart.so.12` · `libcuda.so.1` 이 있는 기계를 흉내 내면 12-15 판 시험은 88 중 83 (c26 · c26b · c26f · c26g · c26h 거짓 빨강) · 지금 판은 91/91 이에요.

종단에서 확인한 것: 블록이 낸 sbatch 인자를 그대로 받아 Slurm 처럼 `--export` 를 쉼표로 잘라 그 변수 + `SLURM_*` 만 넘겨 실제 실행기를 돌려요 (하네스의 다른 변수는 안 새요 · `PW` 도 안 넘겨서 실행기 기본 길의 ELF 가 돌아요) ·
실행기는 `010_0.25_r1` 봉인에서 단계 `02_open_relax_r1` 하나만 잡 폴더로 옮기고 그것만 돌려요 (01 입력 · 출력은 잡 폴더에 안 들어와요) ·
R0 게이트는 `NGPU=3 PER_CARD_GB=16.94 LIMIT_GB=23 RESULT=통과 BASIS=… · R0_SOURCE=parent_estimate` 로 통과해요 · 실행기 런타임이 잡이 받은 `LD_LIBRARY_PATH` 로 libmpi 를 풀어요 ·
`HOME` · `PATH` · `LD_LIBRARY_PATH` 중 하나가 빠진 꼴은 pw.x 0 회로 멈추고 (HOME → 48 줄 unbound · PATH → 이 하네스에서는 GPU 0 장 · LD → 런타임 ldd 실패) ·
`--export` 핀 하나가 빠지거나 대기 중에 입력 + 합계표 · PP + PP 목록이 같이 바뀌면 rc 3 · pw.x 0 회예요.
구조 검사는 큐 줄과 잡 환경 검사 넷 (쉼표 · ldd · not found · libmpi) 이 111 · 110 블록 v2 와 글자 그대로인지도 봐요.

## 따로 고칠 곳 (메인 세션 몫 · 이 문서는 안 고침)

- 허브 §19 의 111 · 110 제출 블록은 큐 검사가 `grep -qxE 'gbrlx(010|111|110)'` 라 `gbrlx010r1` 을 못 잡고 (줄 전체 일치), 판 받기가 큐 검사보다 먼저예요.
  010r1 이 도는 중에 붙이면 `wt_gbsep` 을 옮기고 111 을 내요 (5 장 한도라 대기에 걸리고, 바뀐 입력은 실행기 핀이 막지만 '한 번에 하나' 가 깨져요).
  → 고친 판 (큐 먼저 · 앞머리 `gbrlx` · `r0p` · `-t 7-00:00:00` · 파티션 한도 · 잡 환경 셋 · 110 은 `OK110=1`) 이 `kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md` 에 있어요.
  허브 §19 의 옛 블록을 그 판으로 바꿔 적는 건 메인 세션 몫이에요.

```bash
set +H
# DEM 03 2단계 — 010 카드 R1 다시 돌리기 gbrlx010r1 (3 장 · -t 7-00:00:00 · 사슬당 한 번) 제출 · 결정 D-2026-12-15-dem-req03-gbrlx010-rerun-r1 (1저자 = 사용자 · 12-15 비준) · 결과 전 개정 D-2026-12-16-dem-req03-gbrlx010-rerun-r1-amend2-legacy-parent (예외 = 402147 02 좌표만 · 01 = 기존 증거 수준)
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; W=$HOME/work/wt_gbsep; I=$W/db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; P=$HOME/work/pseudo; PWX=$HOME/apps/qe-7.4.1-gpu/bin/pw.x
EXP_SUMS=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835; EXP_PP=c307ced30291011baded7efc01075c71e22826de53a006162d604a8d31812f5d
( echo "== ① 손대기 전 확인 (worktree 는 아직 안 건드림) — 봉인 핀 채움 · 큐에 2단계 잡 없음 (gbrlx* · r0p*) · 파티션 rtx3090 한도 ≥ 7 일 · 잡에 넘길 HOME · PATH · LD_LIBRARY_PATH (쉼표 · ldd)" \
 && { printf '%s\n' "$EXP_SUMS" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ EXP_SUMS 가 아직 자리표시다 — prepare --rerun 뒤 010_0.25_r1/SHA256SUMS 의 sha256 을 채운 판을 받아 붙인다"; false; }; } \
 && { SQ=$(squeue -u "$USER" -h -o "%j") || { echo "⛔ squeue 조회 실패 — 큐 확인 불가"; false; }; } \
 && { case $'\n'"$SQ" in *$'\n'gbrlx*|*$'\n'r0p*) echo "⛔ 2단계 잡이 큐에 있다 ($(printf '%s\n' "$SQ" | grep -E '^(gbrlx|r0p)' | tr '\n' ' ')) — 한 번에 하나 · 그 잡이 빠진 뒤 다시 붙인다"; false;; esac; } \
 && { TL=$(sinfo -h -p rtx3090 -o %l) || { echo "⛔ sinfo 조회 실패 — 파티션 시간 한도 확인 불가"; false; }; } \
 && { printf '%s\n' "$TL" | awk 'NF { n++; s = $1; if (s == "infinite" || s == "UNLIMITED") next; d = 0; if (s ~ /^[0-9]+-[0-9]+:[0-9]+:[0-9]+$/) { d = substr(s, 1, index(s, "-") - 1); s = substr(s, index(s, "-") + 1) } else if (s !~ /^[0-9]+:[0-9]+:[0-9]+$/) { bad = 1; next }; split(s, t, ":"); if (d * 86400 + t[1] * 3600 + t[2] * 60 + t[3] < 604800) bad = 1 } END { exit !(n > 0 && !bad) }' || { echo "⛔ 파티션 rtx3090 시간 한도 '$(printf '%s' "$TL" | tr '\n' ' ')' 가 7-00:00:00 보다 짧거나 못 읽는다 — -t 7-00:00:00 제출 불가"; false; }; } \
 && { C=""; case "$HOME" in *,*) C="$C HOME";; esac; case "$PATH" in *,*) C="$C PATH";; esac; case "${LD_LIBRARY_PATH:-}" in *,*) C="$C LD_LIBRARY_PATH";; esac; [ -z "$C" ] || { echo "⛔ 잡에 넘길 변수에 쉼표가 있다 ($C ) — Slurm 은 --export 를 쉼표로 자른다 · 그 경로를 빼거나 쉼표 없는 경로로 옮긴 셸에서 다시 붙인다"; false; }; } \
 && { LDO=$(env -i HOME="$HOME" PATH="$PATH" LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" ldd "$PWX" 2>&1) || { echo "⛔ ldd 가 pw.x 를 못 읽는다 (없거나 동적 링크 실행 파일이 아니다 · 실행기 기본 PW = ~/apps/qe-7.4.1-gpu/bin/pw.x)"; false; }; } \
 && { NF=$(printf '%s\n' "$LDO" | awk '/not found/ { sub(/^[ \t]+/, ""); n = ($2 == "=>" ? $1 : $0); if (n != "libcuda.so.1") print n }' | tr '\n' ' '); [ -z "$NF" ] || { echo "⛔ 잡에 넘길 환경 (HOME · PATH · LD_LIBRARY_PATH) 으로는 pw.x 라이브러리를 못 찾는다: $NF— 그 라이브러리 폴더를 LD_LIBRARY_PATH 에 넣은 셸에서 다시 붙인다"; false; }; } \
 && { CU=""; ! printf '%s\n' "$LDO" | grep -qE '^[[:space:]]*libcuda\.so\.1 => not found' || CU=" (libcuda.so.1 빼고 — 로그인 노드에 GPU 드라이버가 없다 · 잡은 GPU 노드의 드라이버를 쓴다)"; } \
 && { LM=$(printf '%s\n' "$LDO" | awk '$1 ~ /^libmpi\.so/ && $2 == "=>" && $3 ~ /^\// { print $3; exit }'); [ -n "$LM" ] || { echo "⛔ 잡에 넘길 환경으로는 ldd 에 libmpi 가 안 풀린다 — 실행기 런타임 (qe_gpu_setup) 이 MPI 를 못 정해 시작하지 않는다"; false; }; } \
 && { LM=${LM##*/}; echo "  ✓ 핀 채움 · 큐에 2단계 잡 없음 · 파티션 한도 $(printf '%s\n' "$TL" | sort -u | tr '\n' ' ')· 잡 환경 쉼표 없음 · ldd not found 0$CU · libmpi $LM"; } \
 && echo "== ② 판 받기 — worktree ~/work/wt_gbsep 깨끗함 확인 · $B 끝으로 (이 세션 전용 ref 로 받아 SHA 고정 · 메인 저장소 체크아웃은 안 바꾼다)" \
 && { ! git -C "$W" rev-parse --git-dir >/dev/null 2>&1 || [ -z "$(git -C "$W" status --porcelain)" ] || { echo "⛔ ~/work/wt_gbsep 에 커밋 안 된 변경이 있다"; false; }; } \
 && FR=refs/gbfetch/s$$-$RANDOM && { if git -C "$W" rev-parse --git-dir >/dev/null 2>&1; then GR=$W; else GR=$MAIN; fi; } && git -C "$GR" fetch -q origin "+refs/heads/$B:$FR" && REV=$(git -C "$GR" rev-parse --verify -q "$FR^{commit}") && git -C "$GR" update-ref -d "$FR" \
 && { if [ "$GR" = "$W" ]; then git -C "$W" checkout -q --detach "$REV"; else git -C "$MAIN" worktree add -q --detach "$W" "$REV"; fi; } \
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
 && J_RAW=$(sbatch --parsable ${ACCT:+-A $ACCT} -J gbrlx010r1 --gres=gpu:rtx3090:3 -c 12 -t 7-00:00:00 --export=NGPU=3,SRC="$I",REPO="$W",EXPECTED_SUMS_SHA256="$EXP_SUMS",EXPECTED_PP_SUMS_SHA256="$EXP_PP",HOME="$HOME",PATH="$PATH",LD_LIBRARY_PATH="${LD_LIBRARY_PATH:-}" "$W/tools/wad/run_gb_relax_ibb.sbatch") \
 && J=${J_RAW%%;*} && { JRE='^[0-9]+(;[A-Za-z0-9_.-]+)?$'; [[ "$J_RAW" =~ $JRE ]] || { echo "⛔ sbatch 응답 비정상 ($J_RAW) — 접수 여부 미확인, squeue 로 실제 접수 여부 확인 뒤 재제출"; exit 11; }; } && echo "  JOBID gbrlx010r1 $J" \
 && echo "✅ 냈다 (gbrlx010r1 $J) — 감시: watch -n 30 'KIND=\"입계 이완 R1\" VERDICT=gates bash \$HOME/work/wt_gbsep/tools/electronic/watch_qe_chain_ibb.sh $J'" \
) || { RC=$?; if [ "$RC" = 11 ]; then echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (접수 여부 미확인, 큐 확인 후 재제출)"; else echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (제출 안 함)"; fi; false; }
```
