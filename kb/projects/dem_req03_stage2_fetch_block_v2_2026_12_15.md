---
title: "DEM 03 2 단계 회수 블록 v2 — 현행 실행기 잡 (gbrlx111 · gbrlx110 · gbrlx010r1) · 가리기 전 결속 확인 + 가린 회수 증명 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-18
tags: [dem, w_ad, grain-boundary, ibb, block, fetch]
status: 블록 · 가짜 HOME 시험 준비 끝 · 리뷰 GL (Codex · agy) 반영 판 (12-16 · 스냅숏 한 번 · 별칭 가림 · 누출 검사 · worktree 있으면 멈춤) · 리뷰 GM (Codex) 반영 판 (12-17 · 주소 · 대소문자 누출 · 가리기 전 PP 신원 · 보낼 커밋 대조 · 세션 전용 ref · 010r1 봉인 채움) · 리뷰 GN (Codex) 반영 판 (12-17 · 주소 — 라벨 · 확장자 · 서식 · 머리 줄 칸 · 밑줄 · 태그 안 보냄 · 이 세션 ref 끝 정리) · 리뷰 GP (Codex) 반영 판 (12-17 · 서식 겹침 — 검사본 여럿 · 못 읽은 서식이면 멈춤 · QE 판 예외 = 이 잡 단계 출력 + 확인한 빌드 판 · 이 세션 ref 를 원격 가지와 대조) · 리뷰 GQ (Codex) 반영 판 (12-18 · 숫자 라벨 + 강조 — 강조 갈래마다 그대로 · 다 지움 · 낱말 밖만 지움 검사본 일곱 꼴 + 강조 먼저 벗긴 태그 · 낱말 밖 태그 · 안 보이는 글자 (Default_Ignorable 다) · 못 푼 바이트 · ls-remote 끝 코드 0 + 줄 꼴 하나 · 블록 지문 `a93de97bf362ce7f` (전 `8bc2dbb6ca3879dc`)) · 아직 안 냄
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
  · `gbrlx010r1` → 입력 `db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1` · 봉인 `035ad112…` (12-17 리뷰 GM P3 — 발급한 그 폴더 `SHA256SUMS` 의 sha256 · r1 제출 블록과 같은 값 · 전 판은 자리표시라 ① 에서 멈췄다)
  · 그 밖의 이름은 ① 에서 멈춰요.
- **어디로:** `db/raw/dem_req03_gb_relax_stage2_2026_12_15/<이름>_<잡 번호>/` · 브랜치 `claude/evac-2026-12-16` (대피 12-16 동안 · 복귀 뒤 friendly 로 되돌려요).
- **읽기만:** 잡 폴더 `~/work/ibb_jobs/<이름>_<잡 번호>` · `~/work/wt_gbsep` (실행기 worktree) · 메인 저장소의 작업 폴더.
- **새 worktree 는 파일을 안 풀어요:** `~/work/wt_fetch<잡 번호>` 를 `--no-checkout` 으로 만들고 색인만 읽은 뒤 회수 폴더 하나만 더해 커밋해요 (402147 블록과 같은 꼴).
  push 가 되면 그 worktree 를 지워요. 그 자리에 이미 무엇이 있으면 (앞 회 push 실패로 남은 worktree 포함) 지우지 않고 ④ 에서 멈춰요.

## 블록이 하는 일

1. **① 끝남 · 이름 · 스냅숏 · 가림 · 봉인** — 이름이 셋 중 하나 · 잡 번호가 숫자 · 봉인 sha256 이 64 자 (자리표시면 멈춤) · 계정 · 호스트 이름 · `python3` 있음 · `squeue` 에 그 잡 없음 (조회 실패도 멈춤) ·
   **잡 폴더 맨 위의 보통 파일을 한 번만 임시 폴더 (`mktemp -d` · 나만 읽음) 로 복사한다 (스냅숏)** — `pseudo_local` · `tmp_*` · `exit_stop.lock` 같은 폴더 · 링크 · `*.EXIT` 는 안 가져가고 이름만 기록에 적는다.
   **아래의 봉인 · 영수증 결속 · PP · 가림 · 증명 · `RAW_SHA256SUMS` 는 다 이 사본에서 한다** (12-16 리뷰 GL P0 — 전 판은 ③ 과 ⑤ 에서 잡 폴더를 두 번 열어서, 그 사이 `.out` 이 바뀌면 옛 raw 와 새 red 를 한 줄로 묶었다).
   한 파일 50 MiB 넘으면 멈춤 · 회수가 쓰는 이름 (`redaction_proof.txt` · `RAW_SHA256SUMS` · `collect_*.txt` · `sacct_*.txt` · 부모 증명 · 장부) 이 잡 폴더에 있으면 멈춤 ·
   **가림 = 홈 경로 별칭을 긴 것부터 글자 그대로 (`python3 -I` · 정규식 특수 문자 걱정 없음) · 경로 경계에서만** 바꾼다 —
   별칭 = `$HOME` (끝 `/` 뺌) · `getent passwd` 의 홈 · 그 둘의 실제 경로 · **링크를 앞에서부터 한 단씩 푼 중간 경로 전부** → `~` —
   **단 그 경로가 같은 실제 폴더로 풀릴 때만** (12-17 리뷰 GM P1-2 — 링크 대상의 `..` 을 글자로 줄인 경로 (`base/b/c/../home` → `base/b/home`) 는 다른 폴더일 수 있어 별칭에서 뺀다 · 전 판은 그 다른 폴더의 PP 줄까지 `~` 로 바꿔 '이 잡' 처럼 보이게 했다) · 별칭은 가림에만 쓰고 신원 대조 (②) 에는 안 쓴다 ·
   같은 꼴로 `~/work` (`$HOME/work` 가 링크여도) · 잡 폴더 (`~/work/ibb_jobs/<이름>_<번호>` · 실행기 PP 줄은 잡 폴더 실제 경로) 를 따로 둔다 ·
   경로 경계 = 앞뒤가 `[A-Za-z0-9._-]` 가 아님 (`/tmp/u` 는 `/tmp/u_other` 를 안 건드린다 — 그런 글이 남으면 ⑤ 누출 검사가 멈춘다) ·
   **가림이 `.in` · 영수증 · 사후 검사 · `SHA256SUMS` · `PSEUDO_SHA256` · `manifest.json` · `R0.txt` 를 바꿨으면 멈춤** ·
   `done.txt` = `RC=N WALL_S=S` 한 줄 · N = 0 이면 `STOPPED.txt` 가 없어야 하고, N > 0 이면 `STOP …` 한 줄 (현행 실행기의 STOP 줄은 꼴이 여럿이라 머리만 본다) ·
   스냅숏 `SHA256SUMS` 가 `sha256sum -c` 통과 · 그 파일의 sha256 = 이름의 봉인 · `PSEUDO_SHA256` 있음. 화면에 찍는 잡 폴더 글 (STOPPED · 재개 거부 끝 줄) 은 가린 사본에서 읽는다.
2. **② 요약 (멈추는 것은 하나)** — 영수증 · 사후 검사 수 · 오염 표지 (`*.tainted`) · 남은 `*.EXIT` · `resume_refused.log` 끝 줄을 찍는다 (경고만 · 그래도 회수).
   **가린 `.out` 의 PP 줄이 하나라도 `~/work/ibb_jobs/<이름>_<번호>/pseudo_local/<파일>` 이 아니면 멈춘다** (다른 잡의 `pseudo_local` · `~/work/pseudo` · `..` · 빈칸이 더 든 `PseudoPot.  #` · PP 줄 수와 읽은 PP 수가 다름 다 멈춤) — 현행 실행기 잡이 아니다 (옛 실행기 폴더에 이 판을 쓰면 여기서 선다).
   **가리기 전 PP 신원 (12-17 리뷰 GM P1-2)** — 스냅숏 (가리기 전) `.out` 의 PP 블록마다 QE 가 적은 원래 경로를 글자 그대로 본다: 폴더 = **이 잡 폴더 실제 경로 + `/pseudo_local`** (그 자리가 지금 있는 보통 폴더 · 링크 아님) ·
   파일 이름 = 그 단계 `.in` 의 `ATOMIC_SPECIES` 에서 그 원소의 UPF (카드가 하나 · 원소가 안 겹침) · 같은 원소 블록 둘 없음 · 스냅숏 `PSEUDO_SHA256` 목록 안. 하나라도 아니면 멈춘다 (`<출력>(<원소> 폴더)` · `(<원소> 파일)` · `(입력 ATOMIC_SPECIES)` 를 찍는다 ·
   잡 폴더에 `pseudo_local` 이 없거나 링크면 '가리기 전 PP 신원을 못 정한다' — 원본은 잡 폴더에 그대로 두고 회수 · 자동 인계를 안 한다). 전 판은 가린 뒤 글자만 봐서, passwd 홈이 실제 홈과 다른 기계에서 그 홈의 같은 이름 잡 `pseudo_local` 을 읽은 출력도 가리면 같은 글이 되어 받았다 (Codex 반례).
3. **③ 가리기 전 결속** — 영수증 · 사후 검사마다 실행기와 같은 꼴의 바이트를 스냅숏 파일로 다시 만들어 (`STEP` · `RC` (영수증 0 · 사후 검사 = done RC) · `IN_SHA256` = `<단계>.in` ·
   `PP_SHA256` = `PSEUDO_SHA256` · `OUT_SHA256` = `<단계>.out` · `RUNTIME_SHA256` = 런타임 정본 `de3a046e…`) `cmp` 로 대조한다. 하나라도 다르면 **회수 안 하고 멈춘다** (다른 줄 이름만 찍는다).
   같으면 `(영수증, 출력, 가리기 전 sha256)` 을 적어 둔다.
4. **④ 새 worktree** — **`~/work/wt_fetch<잡 번호>` 가 이미 있으면 (폴더 · 링크 · 이 저장소 worktree 다) 지우지 않고 멈춘다** (12-16 리뷰 GL — 전 판은 이 저장소 worktree 면 `--force` 로 지웠다 ·
   앞 회 push 가 실패해 남은 worktree 에는 커밋이 있다 · 이 세션에 붙이면 같이 본다) · 메인 저장소에서 **이 세션 전용 ref (`refs/gbfetch/w<잡 번호>-<임시 폴더 이름>`) 로 받아 그 SHA (`BASE`) 를 고정하고 ref 는 받은 SHA 그대로일 때만 바로 지운다** (12-17 리뷰 GM P2-b — 전 판은 저장소 공용 `FETCH_HEAD` 를 읽어, 같은 저장소에서 다른 세션이 fetch 하면 남의 커밋 위에 쌓을 수 있었다) →
   새 worktree = `BASE` · origin 의 입력 폴더 `SHA256SUMS` = 스냅숏 것 (`cmp` · `BASE` 에서) · 목적 폴더가 `BASE` 에 이미 있으면 멈춤.
   **이 세션 ref (12-17 리뷰 GN P2-2)** — 이름의 끝은 블록의 `mktemp -d` 폴더 이름이다 (전 판의 셸 번호 + 난수는 같은 셸의 동시 서브셸이 같을 수 있었다) · fetch 끝 코드가 0 이 아니면 멈춘다 ·
   **블록이 어디서 끝나든 (EXIT) 그 ref 가 남아 있으면 받은 SHA 와 같을 때만 지우고 (`git update-ref -d <ref> <받은 SHA>`), 못 지우거나 그사이 다른 것이 옮겼으면 '⛔ 이 세션 ref 정리 실패 — <이름> 가 남았다 (받은 … · 지금 …)' 를 찍는다**
   (전 판은 지우기 실패 뒤 ref 가 말없이 남았다) · 블록 처음에 `FR` · `FS` · `FOK` 를 비운다 (붙여 넣는 셸에 앞 블록의 값이 남아 있어도 그 ref 를 안 건드린다).
   **받은 SHA 를 원격 가지와 따로 대조해요 (12-17 리뷰 GP P2-2)** — fetch 뒤 그 ref 의 커밋 SHA 와 `git ls-remote origin refs/heads/<가지>` (인증을 묻지 않음 · 이름이 정확히 같은 줄 하나) 가 같을 때만 (`FOK`)
   그 SHA 를 `BASE` 로 쓰고 ref 를 지워요 · 다르거나 원격 가지를 못 읽으면 ④ 에서 멈추고 그 ref 는 안 지워요 (끝 정리가 '⛔ 이 세션 ref 정리 실패 — <이름> 가 남았다 (받은 … · 원격 가지 … · 지금 …)' 로 알려요) ·
   fetch 가 실패해도 그 ref 가 원격 가지와 같으면 (우리 것) 끝 정리가 지워요 (전 판은 첫 SHA 를 읽기 전 다른 것이 그 ref 를 이 저장소의 다른 커밋으로 옮기면 그 커밋을 받은 판으로 알고 ref 를 지운 뒤 회수 커밋의 부모로 같이 보냈고 · fetch 가 실패해도 옮겨진 ref 를 지웠다).
   **ls-remote 는 끝 코드와 줄 꼴까지 봐요 (12-18 리뷰 GQ P2)** — git 끝 코드를 파이프 밖에서 따로 받아 0 일 때만 읽고, 둘째 칸이 그 가지인 줄이 정확히 하나이며 그 줄이 `<40 자 16 진><탭>refs/heads/<가지>` 그대로일 때만 원격 가지 SHA 로 봐요 ·
   아니면 '원격 가지를 못 읽음' 으로 ④ 에서 멈추고 그 ref 는 남겨요 (멈춤 줄에 `ls-remote 끝 코드 N` 을 같이 찍어요 · 전 판은 파이프 끝 `awk` 의 종료만 봐서, git 이 맞는 줄 하나를 찍고 끝 코드 128 로 끝나도 · 줄 끝에 여분 칸이 붙어도 FOK 가 섰다).
5. **⑤ 증명 · 기록 · 누출 검사 · 대조** — 덧붙임 셋: `redaction_proof.txt` (③ 에서 묶인 것이 하나라도 있을 때 · 아래 꼴 · red = 가린 사본) · `sacct_<잡 번호>.txt` (못 읽으면 빼고 계속) · `collect_<잡 번호>.txt` (기록) ·
   **누출 검사 (`python3 -I` · 끝 코드 0 만 '없음' — 검사가 깨지면 멈춤)**: 내용과 파일 이름에서 홈 경로 별칭 (글자 그대로 · 어디든) · 계정 이름 · 호스트 이름 (`hostname` 과 첫 마디 · **대소문자 무시** · 앞뒤가 영문자 · 숫자가 아니면 — `_` 도 경계라 `<계정>_work` 도 잡는다) ·
   **주소 꼴 (12-17 리뷰 GM P1-1 · GN P1-1)** — 숫자 · 점 토막과 16 진 · 콜론 · 점 토막을 구두점 · 대괄호 · `%` 영역 이름 · 라벨 구분자 (`=` `_` `-` `/` 공백 …) 에서 떼어 본다: IPv4 = 점 네 토막 (각 0–255 · 문장 끝 점이 붙어도) ·
   IPv6 = 토막을 `:` · `.` 경계로 다 잘라 (라벨 뒤 · 파일 확장자 · 포트 앞 — `peer=<주소>.conf` · `<주소>.csv` · `<주소>.22` · 조각은 45 자 안) python `ipaddress` 로 (축약 · 확장 · 대문자 · 대괄호 · 앞뒤에 홑 콜론이 붙은 꼴) ·
   **글자 그대로와 서식 벗긴 검사본 여럿 (12-17 리뷰 GP P1-1)** — 바이트를 UTF-8 로 풀어서 (못 푼 바이트는 그대로 · 한글 이음 바이트를 8 비트 제어로 안 봐요) 차례로 벗겨요:
   ① ANSI · 제어 · 안 보이는 글자만 (CSI 색 — `ESC [` · 8 비트 `0x9B` · `U+009B` / OSC · DCS · SOS · PM · APC 끈 — 끝 = BEL · ST / `ESC ( B` 같은 두세 글자 / 제어 글자 (탭 · 줄바꿈 · CR 빼고) · 8 비트 제어 · 못 푼 바이트 ·
   화면에 안 보이는 글자 = Unicode Default_Ignorable 다 — 폭 없는 공백 `U+200B` · 결합 글자 이음 `U+034F` · 변이 선택자 `U+FE00–FE0F` · `U+E0100–E01EF` · 몽골 변이 선택자 · 채움 글자 …) ·
   ② ① 에서 꺾쇠 태그를 벗기고 HTML 주석은 표지만 지워 본문을 남긴 글 · ③ ① 에서 주석을 통째로 · 태그를 벗긴 글 · ④ ① 에서 낱말 밖 태그 · 주석만 벗긴 글 (앞뒤가 다 영문자 · 숫자 · 한글인 자리의 태그는 경계로 남김 — `111<br>192…`) ·
   그리고 ①–④ 마다 **강조 벗김 꼴 일곱 (12-18 리뷰 GQ P1-2)** — 갈래 (`*` · `_` · `~` (`~~` · GFM 의 `~` 하나) · `` ` ``) 마다 그대로 · 다 지움 · 낱말 밖만 지움 (앞뒤가 다 낱말 글자인 자리는 라벨 경계로 남김 — `job_111_` ·
   CommonMark 도 낱말 안 `_` 를 강조로 안 읽어요) 을 정해: 그대로 · 다 지움 · 다 낱말 밖만 · 한 갈래만 그대로 두고 나머지 다 지움 (넷) + 강조를 먼저 벗긴 ① 에서 ②–④ (강조로 만든 태그 `<**b**>` · `<_b_>`) —
   원문 · 앞에 본 것과 바이트가 같은 검사본은 빼고 (sha256 · 같은 사본은 하나) 한 벌씩 만들어 봐요 (큰 파일도 한 벌씩만 메모리에) ·
   원문과 다른 것은 다 봐요 (줄 번호는 같아요 · 태그는 따옴표 안 `>` 까지 읽어요) · 내용과 파일 이름 모두 · 홈 경로 · 계정 · 호스트 이름도 다 봐요 (서식 벗긴 글에서만 나온 자리는 `(서식 벗김)` 을 붙여 찍어요 ·
   12-18 리뷰 GQ P1-2 — 전 판은 강조를 한 꼴 (다 지움) 로만 벗겨 `job_111_` 같은 숫자 라벨이 주소 첫 토막에 붙어 (첫 토막 여섯 자리) 주소 꼴이 아니게 됐고 다른 검사본엔 `**` 가 남아 갈린 주소가 원격까지 갔다 —
   파일 이름 · 시험 계정 · 시험 호스트 이름도 같은 조합으로 새었고 · `U+034F` · `U+FE0F` 를 끼운 주소도 갔다 ·
   전 판은 한 번에 다 지운 검사본 하나라 주석 안에서 `<b>` · 색으로 갈린 주소 (주석째 지워 사라짐) · 태그 이름 안의 색 · 따옴표 안 `>` · `**` 강조 · 8 비트 CSI 로 갈린 주소를 원격까지 보냈다 ·
   12-17 리뷰 GN P1-1 — 그 전 판은 `peer=<주소>.conf` · `<주소>.csv` 파일 이름 · ANSI 색 · `<b>` 로 갈린 IPv4 · 밑줄 라벨 `peer_fe80::…` 를 못 봤다) ·
   **못 읽은 서식이면 멈춰요 (12-17 리뷰 GP P1-1)** — 벗긴 뒤에도 이스케이프 머리가 남음 (안 닫힌 CSI · OSC …) · 한 줄 안에서 안 닫힌 (여러 줄) HTML 주석 · 겹쳐 쓰기 (백스페이스 · 줄 가운데 CR — 줄 끝 CRLF 는 괜찮아요) — 내용 · 파일 이름 모두 →
   하나라도 있으면 멈춤 (파일:줄 찍음 · ⑥ push 전이라 원격은 그대로 · 원본은 잡 폴더에 그대로). 주소를 조회하지는 않는다 — 꼴이면 무엇이든 멈춘다. 예외는 **검증한 버전 칸 하나 (12-17 리뷰 GP P1-1 로 좁힘)**:
   **이 잡의 단계 출력** (봉인한 `SHA256SUMS` 의 `NN_<이름>.in` → `NN_<이름>.out` — 잡 폴더 파일 목록이 아니에요) 의 **맨 앞 (빈 줄만 앞에 둔) 머리 줄** `Program PWSCF v.<판> starts on` 의 판이
   **확인한 빌드 판 `QE_V` (`7.4.1` — ibb QE 7.4.1 GPU · 실행기 기본 `PW` 경로 · 402147 실물 머리 줄) 과 글자까지 같을 때만** 그 칸을 IPv4 로 안 봐요 · 그 밖의 네 토막 판 번호 · 다른 파일 · 다른 판은 다 멈춰요
   (확인한 판이 세 토막이라 지금은 이 예외가 실제로 빼는 것이 없어요 — 판이 바뀌면 블록을 새로 내요 · 전 판은 아무 `NN_….out` (`99_sample.out` 도) 맨 앞 머리 줄의 아무 판 수 (네 · 다섯 토막 · 태그 든 판) 를 믿어 `v.<주소>` 가 통과했다 ·
   12-17 리뷰 GN P1-1 — 그 전 판은 그 꼴이면 파일 어디의 줄이든 뺐다 · 전전 판은 대문자 호스트 이름 · IPv6 · 문장 끝 점 IPv4 · 파일 이름의 주소를 못 봤다) ·
   `a::b` 꼴 (콜론 둘) 은 영문자 · 숫자에 바로 붙으면 C++ · Fortran 이름 (`std::bad_alloc`) 으로 보고 빼고 · 밑줄 (`_`) · 점 · `=` 뒤면 주소로 본다 ·
   collect 의 `PP_LOCAL=` 줄은 **회수 시각의 참고 기록**이다 (잡 폴더 `pseudo_local` 을 그때 `PSEUDO_SHA256` 으로 본 값 — 실행 당시 무엇을 읽었는지의 증거가 아니다 · 12-17 리뷰 GM M2) · 실행 당시 쪽 증거는 영수증 `PP_SHA256` 과 ② 의 가리기 전 PP 신원이다 ·
   `RAW_SHA256SUMS` 만들고 `sha256sum -c` · **마지막에 잡 폴더 (맨 위 보통 파일 · `*.EXIT` 빼고) 가 스냅숏과 이름 · 바이트까지 같은지 다시 본다** (회수 중에 바뀌었으면 멈춤 — 회수본은 스냅숏이라 섞이지는 않지만, 아직 쓰는 것이 있다는 뜻이다).
6. **⑥ 커밋 → push (마지막 줄)** — 색인이 회수 폴더 밖을 건드리지 않는지 · 더한 파일 수 = 회수 파일 수 확인 뒤 커밋 ·
   커밋은 `env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL` + `-c user.* / author.* / committer.*` = `ibb <ibb@localhost>` 로 하고, 커밋의 작성자 · 커미터가 그 값인지 다시 본다 (셸 환경 · git 설정의 이름이 이기면 멈춤) ·
   **보낼 커밋 다시 대조 (12-17 리뷰 GM P2-a · `python3 -I` `final`)** — 커밋 SHA (`NC`) 를 잡고: 부모 = `BASE` 하나 (커밋 하나만 더함) · 메시지 = 블록이 준 글 그대로 · 바뀐 경로 = 회수 폴더 아래 파일만 · 그 이름 = 가린 사본 이름 그대로 ·
   blob = 가린 사본 바이트 (`git hash-object --no-filters` — `core.autocrlf` · `.gitattributes` 가 바꾼 blob 을 잡는다) · 파일 꼴 = 보통 파일 (100644). 하나라도 다르면 push 안 하고 멈춘다 (커밋 훅이 색인 · 메시지를 바꾸거나 커밋을 더 붙인 꼴 포함) ·
   push 는 **그 SHA 만** 보낸다 (`git push --no-follow-tags origin "$NC:refs/heads/<가지>"` — 전 판은 `HEAD` 를 보내 대조 뒤 움직인 HEAD 가 갈 수 있었다 ·
   12-17 리뷰 GN P2-1: `push.followTags=true` 인 저장소면 받은 판에 붙은 주석 태그까지 갔다 → 태그는 안 보낸다 · 원격에서 바뀌는 ref 는 대상 가지 하나) ·
   push 가 되면 같은 줄에서 이 블록이 만든 임시 worktree 를 지우고 `✅ 회수 push 끝` 을 찍는다. 인증을 물으면 입력 (그 줄 뒤에 다른 줄 없음).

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
== ① 잡 gbrlx111 <번호> 끝남 · … → 잡 폴더를 한 번만 복사 (스냅숏 · 아래는 다 이 사본) · …
  ✓ 큐에 없음 · 스냅숏 파일 N 개 (홈 경로 가린 파일 K 개) · done RC=0 · STOPPED 없음 · 봉인 42f4aa1e… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음
== ② 요약 — …
  영수증 4 · 사후 검사 0 · 오염 표지 없음
  ✓ 출력 PP 줄 16 개 다 이 잡의 pseudo_local (가린 뒤 현행 실행기 꼴 · 가리기 전 원래 경로 = 잡 폴더 실제 경로 · 원소별 파일 = 입력 · PP 목록)
== ③ 가리기 전 결속 — …
  ✓ 결속 4 개 (영수증 4 · 사후 검사 0) — 다 스냅숏 파일과 같다
== ④ 새 worktree ~/work/wt_fetch<번호> (있으면 멈춤 · …) ← … (이 세션 전용 ref 로 받아 SHA 고정 · 받은 SHA = 원격 가지 (ls-remote) 일 때만 쓰고 지움 · …)
  판 <hash> <메시지>
== ⑤ 가린 회수 증명 · …
  뺀 것 (d = 폴더): pseudo_local(d)
  ✓ 파일 N 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · 합 X MB · 홈 경로 가린 파일 K 개 · 가린 회수 증명 4 줄 · 누출 0 · RAW_SHA256SUMS 통과 · 잡 폴더 = 스냅숏 · pseudo_local ok
== ⑥ 커밋 (… · 작성자 = ibb) → 보낼 커밋 다시 대조 (…) → 그 SHA 만 git push (태그 안 보냄 · 인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)
  커밋 <hash> DEM 03 stage 2: <번호> gbrlx111 job folder raw (RC=0, home path redacted, redaction proof 4)
  ✓ 보낼 커밋 = 대조한 커밋 (받은 판 <hash> + 커밋 하나 · 메시지 · 작성자 · 파일 N 개 · blob = 가린 사본) — 그 SHA 를 push
✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝 gbrlx111 <번호>' 라고 알려 주세요
```

멈추면 `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 …` 가 나와요. 그 두 줄을 이 세션에 붙여 주세요.
④ 에서 이 세션 ref 를 받은 뒤 멈추면 그 사이에 끝 정리 줄이 하나 더 나와요 — `✓ 이 세션 ref 지움 (…)` 이면 남은 것 없음, `⛔ 이 세션 ref 정리 실패 — <이름> 가 남았다 (…)` 면 그 줄도 같이 붙여 주세요.
받은 SHA 가 원격 가지와 다르거나 원격 가지를 못 읽어 ④ 에서 멈추면 그 ref 는 일부러 남겨요 (같은 '정리 실패 — 남았다' 줄로 알려요 · 그 줄을 붙여 주세요).
주소 · 이름이 서식 (ANSI 색 · 태그 · 주석 · 강조 · 안 보이는 글자) 으로 갈려 있던 자리는 `파일:줄(서식 벗김)` 으로 찍혀요. 못 읽은 서식은 `⛔ 못 읽은 서식이 있다 — … (파일:줄 …)` 로 찍혀요 (파일 이름의 제어 글자 · 못 푼 바이트 · 안 보이는 글자는 `?` 로 바꿔 찍어요).
원격 가지를 못 읽어 ④ 에서 멈춘 줄에는 `ls-remote 끝 코드 N` 이 같이 나와요 (0 인데 멈췄으면 줄 꼴이 `<SHA><탭>refs/heads/<가지>` 하나가 아니었다는 뜻이에요).

## 회수 뒤 (클라우드)

- `python3 tools/wad/gb_relax_parent_proofs.py redaction --dir <회수 폴더>` — 영수증 · 사후 검사마다 '직접 일치 · 가림 증명 · 거부' 를 찍어요 (끝 코드 0 = 다 받음 · 2 = 거부가 있음 · 3 = 볼 영수증 · 사후 검사가 0 개 — 판정이 아니에요 · 2026-12-16 리뷰 GL R10). 증명의 `JOB=` 줄이 폴더 이름 (`<이름>_<번호>`) 과 다르거나 · `raw = red` 인 결속 줄 · 영수증 `STEP` 이 파일 이름과 다르거나 · `.out` 이 폴더 밖을 가리키는 링크면 거부해요.
- 그다음 판독 (`read --relax` · 필요하면 `prepare --rerun`) 은 평소대로예요. 증명 파일이 없거나 틀리면 오늘과 같은 `OUT_SHA256 불일치` 로 거부해요.

## 못 하는 것

- 실행기가 정말 영수증을 썼는지 (사람이 ibb 에서 영수증을 다시 만든 경우) 는 못 가려요 — ③ 은 '영수증 = 지금 파일' 만 봐요. 실행 중 무결성은 실행기 몫이에요.
- 가림이 홈 경로 바꾸기뿐이었는지는 회수 폴더에서 다시 못 봐요 (원본은 ibb 에만 있어요). 블록은 가림 전후로 `.in` · 영수증 · 봉인 파일이 안 바뀐 것만 확인해요.
- 별칭은 `$HOME` · passwd 의 홈 · `~/work` · 잡 폴더 경로에서 나온 것 (그대로 · 링크를 한 단씩 푼 중간 경로 · 실제 경로) 뿐이에요. 다른 마운트 이름 (같은 폴더를 가리키는 별도 경로) 은 몰라요 —
  그런 경로에 계정 이름이 들어 있으면 누출 검사가 멈추고, 계정 이름도 홈 경로 글자도 없는 경로는 그대로 올라가요.
- 별칭은 같은 실제 폴더로 풀리는 것만이라, 홈 경로를 다른 글자 (같은 폴더의 다른 마운트) 로 찍은 출력은 가려지지 않고 ⑤ 누출 검사나 ② PP 신원에서 멈춰요 (그때는 이 세션에 붙여 주세요).
- 가리기 전 PP 신원은 경로 · 파일 이름 · 목록만 봐요 — UPF 내용 (MD5 줄) 은 안 봐요 (내용은 영수증 `PP_SHA256` · `PSEUDO_SHA256` 몫). 실행기가 PP 줄을 잡 폴더 **실제 경로**로 찍는다는 전제예요 (논리 경로로 찍힌 출력은 멈춰요 — 시험 n67).
- 주소 꼴은 꼴만 봐요 (조회하지 않아요) — 주소처럼 생긴 다른 글 (검증한 QE 머리 줄 밖의 네 토막 판 번호 · 밑줄 뒤 `ab::cd` 같은 이름 등) 도 멈춰요. 그때는 그 줄을 이 세션에 붙이면 버전 칸을 더할지 같이 봐요.
- 확인한 빌드 판 (`QE_V` = `7.4.1`) 은 블록에 박은 값이에요 — 실행기가 QE 판을 따로 적지 않아서 잡 기록에서 읽지 못해요 (실행기 기본 `PW` 경로 `qe-7.4.1-gpu` · 402147 실물 머리 줄과 같은지는 구조 시험이 봐요 · 판이 바뀌면 블록을 새로 내요).
  세 토막이라 지금은 이 예외가 실제로 빼는 것이 없어요 (세 토막 수는 IPv4 꼴이 아니에요) — 남겨 둔 것은 길 자체이고, 네 토막 판으로 바꿔 끼운 블록으로만 시험해요 (c17).
- 서식 벗김은 ANSI 이스케이프 (7 · 8 비트) · 제어 · 8 비트 제어 · 못 푼 바이트 · 안 보이는 글자 (Default_Ignorable) · 한 줄 안의 꺾쇠 태그 · HTML 주석 · 강조 (`*` · `_` · `~` · `` ` ``) 뿐이에요 — HTML 엔티티 (`&#46;`) · 퍼센트 인코딩 · 전각 숫자 · 마크다운 역슬래시 (`\.`) · JSON 이스케이프 (`\u002e`) 같은 다른 꼴로 갈린 주소 · 이름은 못 봐요.
  줄을 넘는 꺾쇠 태그 (`<span` 다음 줄 `…>`) 는 안 벗겨서 그런 태그가 가른 주소는 못 봐요 (여러 줄 주석 · 겹쳐 쓰기 · 안 닫힌 이스케이프는 못 읽은 서식으로 멈춰요).
  못 읽은 서식으로 멈추는 것도 꼴만 봐요 — 진행 막대를 CR 로 그리는 로그가 잡 폴더 맨 위에 있으면 그 때문에 멈춰요 (저장소 실물 7,602 파일을 새 검사로 돌려 보니 새로 나온 주소 꼴은 0 개 · 못 읽은 서식은 다른 도구의 진행 막대 로그 50 개와 여러 줄 주석이 든 UPF 4 개뿐이었어요 —
  QE · 실행기 출력은 하나도 안 걸렸고 · UPF 는 `pseudo_local` 폴더라 회수가 안 봐요).
  영문자 · 숫자에 바로 붙은 콜론 둘 IPv6 (`addrfe80::7` 꼴 · 구분자 없음) 는 C++ 이름 (`std::bad_alloc`) 과 못 갈라서 안 멈춰요 (밑줄 · 점 · `=` · 공백 같은 구분자가 있으면 멈춰요) · `-` · `_` 로 이은 네 토막 (`ip-…` 꼴 호스트 이름) 은 주소 꼴로 안 봐요.
- 강조 벗김 꼴은 갈래마다 같은 처리 (그대로 · 다 지움 · 낱말 밖만 지움) 를 고른 일곱 꼴뿐이에요 (12-18 리뷰 GQ P1-2) — **같은 갈래 글자가 낱말 안에서 숫자 라벨 경계와 주소 토막 안을 함께 가르는 꼴**
  (`*` 로 감싼 숫자 라벨 바로 뒤에 토막 안을 `**` 로 가른 주소) 은 못 봐요 (CommonMark 화면에서도 라벨과 주소 사이에 경계 글자가 안 남아요). 꺾쇠 태그도 '다 지움 · 낱말 밖만 지움' 둘이라, 낱말 사이 태그가 라벨을 가르고 같은 줄의 낱말 사이 태그가 토막 안을 가르는 꼴도 못 봐요.
  태그 속성값 안의 태그 (`title="… <b> …"`) 는 속성째 지워서 안 봐요 (브라우저 화면에서도 글자 그대로라 주소로 안 보여요).
- 검사본이 늘어 (파일마다 든 강조 갈래 · 태그만큼 — 실물 402147 `.out` 8.8 MB 는 원문 + 다섯 벌) 누출 검사가 전 판보다 느려요 (저장소 실물 7,643 파일 CPU 172 s → 333 s · 한 파일 최대 70 s — 33 MB 압축 파일). 50 MiB 한도 안 파일은 그래도 끝나요.
- 호스트 이름은 블록을 돌린 기계 (로그인 노드) 의 이름만 봐요. 계산 노드 이름 (`node.txt` 의 첫 줄) 은 그대로 올라가요 (옛 회수와 같아요) — **공개 예외**라 이 회수는 '완전 익명' 이 아니에요 (12-17 리뷰 GN N2 · 사용자 12-17 ③ — 가릴지는 다음 회수 묶음에서 정해요).
- 이 세션 ref 끝 정리는 블록이 연 셸 안에서만 돌아요 — 셸을 강제로 끊으면 (창 닫기 · `kill -9`) `refs/gbfetch/w<잡 번호>-…` 가 남을 수 있어요 (`git -C ~/work/Yonghoon-DEM-DFT for-each-ref refs/gbfetch/` 로 이름 · SHA 를 본 뒤 지워요).
- push 는 대상 가지 하나만 보내요 (`--no-follow-tags` · SHA 하나) — 보낼 곳을 바꾸는 git 설정 (`url.<…>.pushInsteadOf`) · 서버 훅 · 서버가 받은 뒤의 일은 못 봐요.
- 회수 중에 잡 폴더가 바뀌면 멈추지만, 마지막 대조 (⑤) 와 push 사이의 변화는 못 봐요 — 회수본은 그래도 스냅숏 한 벌이라 영수증 · 증명 짝은 맞아요.
- ⑥ 은 보낼 커밋 (그 SHA 의 내용) 을 대조해요. 서버 쪽 가지 끝이 그사이 `BASE` 에서 움직였으면 push 는 fast-forward 가 아니라 거절되고 (커밋은 `~/work/wt_fetch<번호>` 에 남아요), 서버 훅 · 서버가 받은 뒤의 일은 못 봐요.
- collect `PP_LOCAL=` 은 회수 시각의 참고 기록일 뿐이에요 — 실행 중에 `pseudo_local` 이 바뀌었다가 돌아온 것은 못 가려요 (그건 실행기 사후 검사 몫).
- 증명은 서명이 아니에요 — 회수 폴더를 저장소에서 고치고 `RAW_SHA256SUMS` 까지 다시 만들면 못 막아요 (커밋 이력 검토 몫).
- 진짜 ibb 의 Slurm (`squeue` · `sacct` 출력 꼴) · 인증 · git 판 차이는 가짜 HOME 시험이 못 봐요.
- 내장 python (`rd.py`) 은 python 3.6 문법으로 읽히는지만 시험해요 — ibb 의 `python3` (7 월 conda) 판에서 돌려 보지는 못 했어요. 화면 줄은 UTF-8 바이트로 써서 C 로캘이어도 안 깨져요.

## 시험

- 가짜 HOME 시험 `tools/wad/test_stage2_fetch_block_v2.sh` — 블록은 이 문서의 첫 `bash` 울타리에서 그대로 읽어요. 잡 폴더는 **실제 현행 실행기** (가짜 pw.x · 가짜 UPF ·
  PP 줄을 `$ESPRESSO_PSEUDO` 로 찍는다) 로 만들어요 (실행기의 영수증 꼴이 바뀌면 시험이 빨개져요). `--mutate` = 검사를 하나씩 끄면 빨개지는지.
  12-16 (리뷰 GL) 에 더한 칸: 회수 도중 바꿔치기 (fetch 때 `.out` 을 바꾸고 그대로 → 멈춤 · 바꿨다 되돌림 → 스냅숏대로 회수 · 가림 직후 `.in` · `.out` · `done.txt` 를 바꿨다 되돌림 → 스냅숏대로 회수) ·
  `#` 든 HOME · 끝 `/` HOME · 링크 세 단 HOME (중간 경로가 기록에 있음) · `$HOME/work` 가 `<계정>_work` 로 가는 링크 · passwd 홈이 다른 경우 · 상속된 `GIT_AUTHOR_*` · git 설정 `author.name` ·
  남은 `wt_fetch` worktree (멈춤 · 안 지움) · 홈 경로로 시작하는 다른 경로 · `<계정>_…` 경로 · 파일 이름의 계정 · 호스트 이름 · 누출 검사 깨짐 · 회수 이름이 잡 폴더에 있음 · 다른 잡의 `pseudo_local` · 빈칸 더 든 `PseudoPot.  #` ·
  링크 대상에 `..` 가 든 HOME (realpath 만 맞음) · 잡 폴더가 링크 (실행기 `RUN_DIR` 꼴) · 끝 `/` HOME 은 링크 집 + passwd 홈 모름 + `~/work` 밖 경로로 · 호스트 이름을 못 얻음 (멈춤) ·
  FQDN 호스트에 짧은 이름 누출 · 한 별칭이 두 자리로 풀림 (멈춤). 구조 시험: 내장 python 이 3.6 문법 · `python3 -I` 로만 부름 · 잡 폴더를 읽는 곳 목록 · 커밋 신원 · push 전에 안 지움.
  12-17 (리뷰 GM · Codex) 에 더한 칸: 주소 꼴 — IPv6 축약 · 대괄호 + 포트 · 확장형 대문자 · 앞 · 뒤 홑 콜론 · 영문자 뒤 콜론 (`addr:` 꼴) · 문장 끝 점 IPv4 · 파일 이름의 IPv6 · 110 · 010r1 잡에도 (IPv6 · IPv4 둘 다) · 대문자 호스트 이름 · FQDN + 대소문자 섞인 짧은 이름 · 대문자 계정 ·
  버전 칸 (QE 머리 줄의 네 토막 판은 통과 · 같은 꼴이 `.err` 나 머리 줄 밖이면 멈춤 · 일반 네 토막 판 번호는 멈춤) · 오탐 막기 (C++ `::` · Fortran `::` · 시각 · MAC · 세 토막 판 · 날짜 판 · 255 넘는 토막) ·
  가리기 전 PP 신원 — Codex alias 집 (`..` 을 글자로 줄인 다른 폴더) · passwd 홈 ≠ 실제 홈 (그 홈의 같은 이름 잡) · 그 꼴을 빈칸 둘 머리 블록 하나로 · S 블록이 Cl 파일 · 같은 원소 블록 둘 · PP 목록에서 빠진 파일 · `pseudo_local` 없음 · 링크 ·
  링크 집에서 논리 경로로 찍힌 PP 줄 · 입력 없는 출력 · 입력 카드 둘 · 원소 겹침 /
  보낼 커밋 — `core.autocrlf=input` + CRLF (멈춤) · 같은 설정에 CRLF 없음 (통과) · commit 훅이 blob 을 바꿈 · 회수 폴더 밖 · 안에 파일을 더함 · 같은 길이 옆 폴더로 옮김 · 링크 꼴로 바꿈 · 메시지를 바꿈 · 같은 메시지의 커밋을 더 붙임 ·
  push 직전 HEAD 가 움직임 (대조한 SHA 만 감) / 다른 세션이 같은 저장소 `FETCH_HEAD` 를 남의 커밋으로 덮음 (받은 판 위에만 쌓임) / 010r1 회수 양성 (발급한 `010_0.25_r1` · 봉인 `035ad112…`).
  (GM 판 수: 구조 18 + 양성 23 + 음성 87 (시험 145) · 변이 122 · 12-16 판 블록에 돌리면 47 빨강 — GM 새 칸 다 · 구조 다섯 · 옛 판에서도 초록인 GM 칸은 QE 머리 줄 버전 양성 · 오탐 막기 양성 ·
  autocrlf 양성 · 일반 네 토막 판 번호 · 머리 줄 밖 네 토막.)
  12-17 (리뷰 GN · Codex) 에 더한 칸: 주소 — 라벨 + 확장자 `peer=<IPv6>.conf` (111 · 110 · 010r1 · Codex ip6prefix*) · `see <IPv6>.conf` (ipv6suffix) · 파일 이름 `<IPv6>.csv` (ipv6file) ·
  ANSI 색 (ipv4ansi) · OSC 제목 줄 + `ESC ( B` · `<b>` 태그 (ipv4html) · HTML 주석 · NUL 로 갈린 IPv4 · 파일 이름의 태그 · ANSI 로 갈린 호스트 이름 · 태그로 갈린 홈 경로 ·
  `.out` 끝에 덧붙인 머리 줄 꼴 `v.<IPv4>` (version_qe) · 맨 앞 머리 줄이 없고 가운데에 그 꼴 · 밑줄 라벨 `peer_fe80::7` (+ `%eth0`) · `<IPv6>.<포트>` · `peer.fe80::7` —
  음성은 다 원격 (가짜 origin) 바이트 그대로 · 이 세션 ref 0 개까지 본다 / 태그 — `push.followTags=true` + 받은 판의 주석 · 가벼운 태그 (c24 · 양성마다 원격 ref 변화 = 대상 가지 하나) /
  이 세션 ref — 지우기가 한 번 실패 (끝 정리가 지움) · 늘 실패 (정리 실패 알림 · Codex orphan) · 받은 SHA 를 읽은 바로 뒤 다른 프로세스가 옮김 (안 지움 · 알림) · fetch 가 ref 를 쓴 뒤 실패 (끝 정리가 지움) ·
  붙여 넣는 셸에 앞 블록의 `FR` · `FS` (메인 가지를 안 건드림) · 구조 s01 (이름 = 임시 폴더 · 끝 정리 꼴).
  (GN 판 수: 구조 19 + 양성 24 칸 + 음성 111 칸 (시험 175) · 변이 154 · 12-17 GM 판 블록 (`95a8042ff`) 에 돌리면 30 빨강.)
  12-17 (리뷰 GP · Codex) 에 더한 칸 (Codex 반례 입력 그대로 + 같은 갈래): 서식 겹침 — 주석 안 태그 (nested_comment) · 주석 안 색 (nested_colour) · 태그 이름 안 색 (ansi_combo) · 따옴표 안 `>` (quoted_tag) ·
  강조 `**` (md_style) · `_` · `~~` · `` ` `` · 8 비트 CSI 바이트 (ansi8) · `U+009B` · DCS 끈 · 폭 없는 공백 / 못 읽은 서식 — 백스페이스 · 줄 가운데 CR 겹쳐 쓰기 · 안 닫힌 OSC · 줄 끝 `ESC [` · 여러 줄 주석 /
  파일 이름 — 강조 · 주석 안 태그 · 안 닫힌 OSC (화면엔 `?`) · 8 비트 CSI / QE 판 예외 — `99_sample.out` 맨 앞 `v.<IPv4>` (qe_madeup · first_stamp) · 단계 출력 맨 앞 판 = 주소 (qe_first · 111 · 110 · 010r1) ·
  다섯 토막 (qe5) · 태그 든 판 (qe_mixedcase) · 확인한 판이 아닌 네 토막 (전 판 c17 양성이 음성으로) · 판을 네 토막으로 바꿔 끼운 블록에서 단계 밖 `99_sample.out` · 봉인에 없는 `05_open_relax.out` ·
  양성 c17 은 그 바꿔 끼운 블록의 단계 출력 맨 앞 머리 줄 / 이 세션 ref — fetch 뒤 첫 읽기 전에 다른 로컬 커밋으로 옮김 (ref_before_read · 셸에 앞 블록 `FOK=1`) · 같은 옮김 + fetch 끝 코드 1 (ref_before_err) ·
  ls-remote 실패 (셋 다 ④ 에서 멈춤 · 그 ref 는 안 지우고 알림 · 옮긴 커밋은 원격에 없음) · 양성 c25 (ls-remote 가 꼬리가 같은 다른 ref 줄을 더 줘도 정확한 이름만) · n82 에 앞 블록 `FOK=1` · 끝 정리 줄 없음 ·
  구조 — 확인한 빌드 판 = 실행기 기본 `PW` 경로 판 = 402147 실물 머리 줄 판 · s01 · 받은 SHA 고정 꼴 (원격 가지 대조 · `BASE` = 대조한 SHA).
  (GP 판 수: 구조 20 + 양성 25 칸 + 음성 144 칸 (시험 215) · 변이 192 · 12-17 GN 판 블록 (`5c183ed80`) 에 돌리면 38 빨강 — GP 새 음성 33 칸 다 · 구조 셋 · 옛 판에서도 초록인 GP 칸: 양성 c17 · c25 · n82 의 둘째 칸 ·
  n86b 의 멈춤 칸.)
  12-18 (리뷰 GQ · Codex) 에 더한 칸 (Codex `A/focus.json` · `J/forms.json` 입력 그대로 + 같은 갈래): 숫자 라벨 + 강조 — markdown_prefix (n87) · markdown_suffix · 파일 이름 (namesplit) ·
  계정 · 호스트 이름 (named_account · named_host) · J/forms md_num (010r1 단계 출력 끝 · 영수증 맞춤) · 주석 안 (commented_prefix) · `~~` (code_prefix) · 강조로 만든 태그 `<**b**>` · `<_b_>` (bold_in_tag · md_tag) /
  같은 갈래 — 밑줄 라벨 + 단일 밑줄 강조 · `*` 라벨 + `**` · 밑줄 라벨 + 토막 안 `**` · IPv6 + 숫자 라벨 · GFM `~` 하나 · 낱말 사이 `<br>` + 토막 안 `<b>` /
  안 보이는 글자 — `U+034F` · `U+FE0F` (hidden_char · hidden_selector) · `U+E0100` · `U+180B` · 못 푼 바이트 `0xFF` (wrong_utf8) · 파일 이름의 `U+034F` (화면엔 `?`) · 파일 이름의 계정 ·
  홈 경로 (`U+034F` · `_` 든 집 `ho_me` 을 `ho_**me**` 로 가름) / 양성 — `_` · 강조 · 태그 · C++ 이름 (`std::bad_alloc` · `std::__cxx11::…<char>`) · 한글이 든 보통 글 (c26) · `_` 든 집 (c28) /
  ls-remote — 맞는 줄 + 끝 코드 128 (lsr_late_err) · 줄 끝 여분 칸 (lsr_broken_line) · 같은 줄 둘 (lsr_twin) · 탭 대신 빈칸 · 묻지 않음 양성 (c27 · Codex lsr_ok — 가짜 git 이 `GIT_TERMINAL_PROMPT=0` 없으면 끝 코드 47) —
  음성은 다 ⑤ (ls-remote 는 ④) 에서 멈춤 · 원격 바이트 그대로 · 이 세션 ref 0 (ls-remote 는 받은 SHA 그대로 남기고 알림 · `ls-remote 끝 코드 N` 을 찍음).
  지금 수: 구조 20 + 양성 28 칸 + 음성 173 칸 (시험 251) · 변이 225 (다 빨강 · 새 33 — 강조 꼴 (전 판 꼴만 · 한 갈래만 남김 뺌 · 낱말 밖만 뺌) · 낱말 사이 경계 끔 · 낱말 밖 태그 뺌 · 강조 먼저 태그 끔 · `~` 하나 ·
  안 보이는 글자 넷 · 못 푼 바이트 · 화면 `?` · ls-remote 끝 코드 · 줄 꼴 · 같은 줄 둘 · 묻지 않음). `S2_FETCH_DOC=<옛 판 문서>` 로 12-17 GP 판 블록 (리뷰 GQ 전 · `bcee47f85` · 지문 `8bc2dbb6ca3879dc`) 에
  새 칸을 돌리면 새 시험 36 개 중 32 개가 빨개요 (음성 29 칸 다 — n88c 는 멈춤 칸이 옛 판에서도 초록이고 '끝 코드' 칸이 빨강 · 양성 c26 · c27 · c28 은 옛 판에서도 초록 · 구조 s01 도 빨강 (ls-remote 줄 꼴)).
  오탐 확인 — 저장소 실물 7,643 파일 (`db/raw` · `db/inputs` · 50 MiB 안) 을 새 검사로 돌려 새로 걸린 파일 0 개 (바뀐 하나는 전 판에서도 '못 읽은 서식' 으로 멈추던 압축 파일) ·
  실물 402147 폴더 누출 검사 끝 코드 0 (python 3.11 · 3.12). Codex `A/gq_focus.py` · `gq_collection.py` · `gq_concurrency.py` (옛 핀 단언 둘만 뺌) — 새 판에서 focus 35 칸 중 회수는 normal · lsr_ok ·
  html_title (속성값 안 태그 — '못 하는 것') · cmt_bad (주소 없음) 넷 · 나머지 31 은 ⑤ (ls-remote 는 ④) 에서 멈춤 · 원격 그대로 · collection 61 · concurrency 9 는 GQ 결과와 같음.
- 끝-끝: `tools/wad/test_gbrlx010_rerun_e2e.sh` — 402147 꼴 부모 → 구 러너 부모 증명 → `prepare --rerun` → 현행 실행기 r1 잡 → **이 블록** → `read --relax` 가 받는지,
  현행 실행기 부모 (실패) → 이 블록 → `prepare --rerun` 이 받는지 · 증명을 빼거나 틀리면 거부하는지. 이 블록은 로그인 노드 꼴 호스트 이름으로 돌려요 (계산 노드 `gpu03` 와 다르게 — ibb 와 같은 꼴).

## 블록

```bash
set +H
# 검사용 · run 아님 — 현행 실행기 2 단계 잡 (gbrlx111 · gbrlx110 · gbrlx010r1) 이 끝난 뒤 잡 폴더를 한 번만 복사 (임시 스냅숏) → 그 사본으로 봉인 · 영수증 결속 · PP · 홈 경로 가림 + 가린 회수 증명 → 새 worktree (파일은 안 풂) 에서 claude/evac-2026-12-16 커밋 · push · 잡 폴더 · ~/work/wt_gbsep 는 읽기만
N=FILL_JOB_NAME; J=FILL_JOBID
B=claude/evac-2026-12-16; MAIN=$HOME/work/Yonghoon-DEM-DFT; JD=$HOME/work/ibb_jobs/${N}_$J; W=$HOME/work/wt_fetch$J; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53; CAP=52428800
case $N in gbrlx111) I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; EXP=42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2;; gbrlx110) I=db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47; EXP=8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5;; gbrlx010r1) I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;; *) I=; EXP=;; esac
{ ( FR= && FS= && FOK= && TMP=$(mktemp -d) && trap 'rm -rf "$TMP"; [ -n "$FR" ] && Y=$(git -C "$MAIN" rev-parse --verify -q "$FR" 2>/dev/null) && if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then echo "  ✓ 이 세션 ref 지움 ($FR · 받은 ${FS:0:12} = 원격 가지 · 그대로였다)"; else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다 (받은 ${FS:-?} · 원격 가지 ${RS:-못 읽음} · 지금 $Y · 받은 SHA 가 원격 가지 (ls-remote) 와 같고 ref 가 그대로일 때만 지운다 · 이 세션에 붙여 주세요)"; fi' EXIT && S=$TMP/s && G=$TMP/g && mkdir "$S" "$G" && U=${USER:-$(id -un)} && HN=$(hostname 2>/dev/null || uname -n 2>/dev/null || true) && PH=$(getent passwd "$U" 2>/dev/null | cut -d: -f6) \
 && cat > "$TMP/rd.py" <<'PY' &&
import bisect, hashlib, ipaddress, os, re, subprocess, sys
NC = rb"A-Za-z0-9._-"
WCH = re.compile(rb"[A-Za-z0-9]")   # 'a::b' 를 C++ · Fortran 이름으로 볼 앞 글자 — '_' 는 라벨 구분자라 안 든다 (12-17 리뷰 GN P1-1 · 'peer_fe80::7' · 전 판은 '_' 도 넣어 놓쳤다)
QE_V = b"7.4.1"   # 확인한 QE 빌드 판 (12-17 리뷰 GP P1-1) — ibb 의 QE 7.4.1 GPU (실행기 기본 PW = ~/apps/qe-7.4.1-gpu · 402147 실물 머리 줄 'v.7.4.1') · 판이 바뀌면 블록을 새로 낸다
HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ")   # QE 머리 줄 — 파일 맨 앞 (빈 줄만 앞에) 하나 (402147 실물 .out 꼴)
def steps(g):  # 이 잡의 단계 출력 이름 (12-17 리뷰 GP P1-1) — 봉인한 SHA256SUMS (① 이 sha256sum -c · 봉인 sha256 으로 확인 · 가림이 못 바꾼다) 의 'NN_<이름>.in' 줄 → 'NN_<이름>.out' (잡 폴더 파일 목록이 아니다)
    st = set()
    try:
        ls = open(os.path.join(g, "SHA256SUMS"), "rb").read().decode("utf-8", "replace").splitlines()
    except OSError:
        return st
    for x in ls:
        m = re.fullmatch(r"[0-9a-f]{64}  ([0-9][0-9]_[A-Za-z0-9_.-]+)\.in", x)
        if m:
            st.add(m.group(1) + ".out")
    return st
def ver_spans(n, b, st):  # 검증한 버전 칸 자리 — 이 잡 단계 출력 (st) 맨 앞 머리 줄 하나 · 판 = 확인한 빌드 판 (QE_V) 과 글자까지 같을 때만 (12-17 리뷰 GP P1-1 — 전 판은 아무 'NN_….out' 의 아무 판 수를 믿어 'v.<주소>' 가 통과)
    m = HEAD.match(b) if n in st else None
    return [m.span("v")] if m and m.group("v") == QE_V else []
# 서식 벗김 (12-17 리뷰 GN P1-1 · GP P1-1 · 12-18 GQ P1-2) — 바이트를 UTF-8 로 풀어 본다 (못 푼 바이트는 \udc80–\udcff 로 남는다 · 한글 이음 바이트 0x80–0x9F 를 8 비트 제어로 잘못 안 본다) · 어느 단계도 줄바꿈을 안 지워 줄 번호가 같다
ESC = re.compile("(?:\x1b\\[|[\x9b\udc9b])[0-?]*[ -/]*[@-~]"   # CSI (ESC [ · 8 비트 0x9B · U+009B) — 색 · 커서
                 "|(?:\x1b[\\]PX^_]|[\x9d\udc9d\x90\udc90\x98\udc98\x9e\udc9e\x9f\udc9f])[^\x1b\x07\x9c\udc9c\n]*(?:\x07|\x1b\\\\|[\x9c\udc9c])"   # OSC · DCS · SOS · PM · APC (끝 = BEL · ST)
                 "|\x1b(?:[ -/]+[0-~]|[0-OQ-WYZ\\\\`-~])")   # 그 밖 ESC (ESC ( B · ESC 7 …)
ESC_LEFT = re.compile("[\x1b\x9b\x9d\x90\x98\x9e\x9f\udc9b\udc9d\udc90\udc98\udc9e\udc9f]")   # 위를 지운 뒤 남은 이스케이프 머리 = 못 읽은 서식 (안 닫힌 CSI · OSC …)
OVER = re.compile("\x08|\r(?!\n|\\Z)")   # 겹쳐 쓰기 (백스페이스 · 줄 가운데 CR) = 못 읽은 서식
CTL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\udc80-\udcff\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\ufff0-\ufff8\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff]")   # 제어 글자 (탭 · 줄바꿈 · CR 빼고) · 8 비트 제어 · 못 푼 바이트 (그 바이트를 버리는 화면 · 12-18 리뷰 GQ) ·
#   화면에 안 보이는 글자 = Default_Ignorable_Code_Point 다 (폭 없는 공백 · 결합 글자 이음 U+034F · 변이 선택자 U+FE00–FE0F · U+E0100–E01EF · 몽골 변이 선택자 U+180B–180F · 채움 글자 … — 12-18 리뷰 GQ P1-2 · 전 판은 U+034F · U+FE0F 로 갈린 주소를 못 봤다)
CMT = re.compile("<!--(.*?)-->")   # HTML 주석 (한 줄 안)
CMT_OPEN = re.compile("<!--")   # 주석을 지운 뒤 남은 여는 표지 (안 닫힘 · 여러 줄) = 못 읽은 서식
TAG = re.compile("</?[A-Za-z][A-Za-z0-9:._-]*(?:[ \t]+[^ \t\"'<>/=\n]+(?:[ \t]*=[ \t]*(?:\"[^\"\n]*\"|'[^'\n]*'|[^ \t\"'=<>`\n]+))?)*[ \t]*/?>")   # 꺾쇠 태그 (따옴표 안 '>' 까지 · 한 줄 안)
EMK = "*_~`"   # 강조 갈래 (12-18 리뷰 GQ P1-2) — '*' · '_' · '~' (지움줄 — '~~' · GFM 의 '~' 하나도) · '`'
EMR = {"*": re.compile("\\*+"), "_": re.compile("_+"), "~": re.compile("~+"), "`": re.compile("`+")}   # 갈래마다 이어 쓴 묶음 하나 ('**' · '__' · '~~')
EMS = [(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)] + [tuple(0 if i == j else 1 for i in range(4)) for j in range(4)]   # 강조 벗김 꼴 — 갈래 (EMK 차례) 마다 0 그대로 · 1 다 지움 · 2 낱말 밖만 지움:
#   그대로 · 다 지움 (전 판) · 다 낱말 밖만 (라벨 경계 'job_111_' 는 두고 점 · 빈칸 · 줄 끝에 붙은 '_2.8_' 강조는 지움 — CommonMark 는 낱말 안 '_' 를 강조로 안 읽는다) ·
#   한 갈래만 그대로 두고 나머지는 다 지움 ('_' 라벨 + '**' 강조 · '_' 라벨 + 토막 안 '**') (12-18 리뷰 GQ P1-2 — 전 판은 '_' 와 '*' 를 한 번에 지워 숫자 라벨이 주소 첫 토막에 붙었다)
def inner(x, m):  # m 자리 바로 앞뒤가 다 낱말 글자 (영문자 · 숫자 · 한글 … — '_' · 점 · 빈칸 · 줄 끝 아님) 인가 — 그러면 그 자리는 경계 (라벨 'job_111_' · 낱말 사이 태그)
    return 0 < m.start() and m.end() < len(x) and x[m.start() - 1].isalnum() and x[m.end()].isalnum()
def outer(rx, x):  # rx 자리를 낱말 밖일 때만 지운다 (낱말 사이 자리는 경계로 그대로 둔다)
    return rx.sub(lambda m: m.group(0) if inner(m.string, m) else "", x)
def em(x, sp):  # 강조 벗김 — sp = 갈래마다 0 그대로 · 1 다 지움 · 2 낱말 밖만 지움 (EMS)
    for k, h in zip(EMK, sp):
        if h and k in x:
            x = EMR[k].sub("", x) if h == 1 else outer(EMR[k], x)
    return x
def strips(x):  # 꺾쇠 태그 · HTML 주석 벗긴 셋 — 태그 + 주석 표지만 (본문 남김) · 태그 + 주석째 · 낱말 밖 태그 · 주석만 (낱말 사이 '111<br>192' 는 경계로 남김 · 12-18 리뷰 GQ)
    return [TAG.sub("", CMT.sub(lambda m: m.group(1), x)), TAG.sub("", CMT.sub("", x)), outer(TAG, outer(CMT, x))]
def lines3(x, rx):  # rx 가 처음 맞는 셋의 줄 번호
    r = []
    for m in rx.finditer(x):
        r.append(x.count("\n", 0, m.start()) + 1)
        if len(r) == 3:
            break
    return r
def views(b, bs):  # 서식 벗긴 검사본을 한 벌씩 낸다 (생성기 — 한 번만 돈다 · 큰 파일도 한 벌씩만 메모리에) — 강조 벗김 꼴 (EMS) × 바탕 (bs) · 강조를 먼저 벗긴 ① 에서 태그 · 주석 (강조가 만든 태그 '<**b**>') ·
    seen = set([hashlib.sha256(b).digest()])   #   원문 · 앞에 낸 것과 바이트가 같으면 뺀다 (sha256 — 같은 사본은 하나)
    for sp in EMS:
        x = em(bs[0], sp)
        for u in [x] + [em(z, sp) for z in bs[1:]] + (strips(x) if any(sp) and "<" in x else []):
            y = u.encode("utf-8", "surrogateescape")
            d = hashlib.sha256(y).digest()
            if d not in seen:
                seen.add(d)
                yield y
def forms(b):  # 바이트 → (서식 벗긴 검사본 — 원문과 다른 것만 · 같은 것은 하나 · 생성기, 못 읽은 서식의 줄 번호) (12-17 리뷰 GP P1-1 — 전 판은 한 번에 다 지운 검사본 하나라 주석이 품은 주소 · 태그 이름 안의 색 · 따옴표 안 '>' · 강조 · 8 비트 CSI 를 놓쳤다 ·
    s = b.decode("utf-8", "surrogateescape")   #   12-18 리뷰 GQ P1-2 — 그 전 판은 강조를 한 꼴 (다 지움) 로만 벗겨 'job_111_' 같은 숫자 라벨이 주소 첫 토막에 붙었다 · 안 보이는 글자 U+034F · U+FE0F 도 못 봤다)
    e = ESC.sub("", s)
    a = CTL.sub("", e)   # ① ANSI · 제어 · 안 보이는 글자만 벗김
    t, c, o = strips(a)   # ② 태그 벗김 · 주석은 표지만 지우고 본문 남김 ③ 주석 통째로 · 태그 벗김 ④ 낱말 밖 태그 · 주석만 벗김
    bad = sorted(set(lines3(s, OVER) + lines3(e, ESC_LEFT) + lines3(c, CMT_OPEN)))
    bs = [a]
    for z in (t, c, o):
        if z not in bs:
            bs.append(z)
    return views(b, bs), bad
def vw(b0, fb):  # (붙일 말, 검사본) — 글자 그대로 먼저 · 그다음 서식 벗긴 검사본을 한 벌씩 (목록으로 안 모은다)
    yield "", b0
    for x in fb:
        yield "(서식 벗김)", x
def shown(n):  # 화면에 찍는 파일 이름 — 제어 글자 · 못 푼 바이트 · 안 보이는 글자 (CTL) 는 '?' (터미널을 안 건드린다 · 숨은 자리가 보인다 — 12-18 리뷰 GQ)
    return CTL.sub("?", re.sub("[\t\n\r]", "?", n))
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def v6_in(t):  # t 를 ':' · '.' 경계 (처음 · 그 뒤 / 그 앞 · 끝) 로 자른 조각 가운데 IPv6 가 있나 — 조각은 45 자 안 (IPv6 글의 최대) ·
    cut = [k for k in range(len(t)) if t[k:k + 1] in (b":", b".")]   # 45 자 안에 콜론 둘이 없는 자리와 ':::' 가 든 조각은 건너뛴다 (IPv6 일 수 없다 · 긴 토막도 금방 끝난다)
    col = [k for k in cut if t[k:k + 1] == b":"]
    en = cut + [len(t)]
    e0 = 0
    for i in [0] + [k + 1 for k in cut]:
        while e0 < len(en) and en[e0] <= i:
            e0 += 1
        c2 = bisect.bisect_left(col, i) + 1
        if c2 >= len(col) or col[c2] - i > 44:
            continue
        for q in range(e0, len(en)):
            j = en[q]
            c = t[i:j]
            if j - i > 45 or b":::" in c:
                break
            if c.count(b":") >= 2 and c != b"::" and v6(c):
                return True
    return False
def ip_hits(b, spans):  # 주소 꼴 자리 (12-17 리뷰 GM P1-1 · GN P1-1) — 구두점 · 대괄호 · % 영역 이름 · 라벨 구분자 (= _ - / 공백 …) 에서 떼어 판정: IPv4 = 점 네 토막 (앞뒤 점 = 문장 부호 · 토막 0–255) ·
    out = []           #   IPv6 = 16 진 · 콜론 · 점 토막을 ':' · '.' 경계로 다 잘라 (라벨 뒤 · 파일 확장자 · 포트 앞 — 'peer=2001:db8::7.conf' · '<주소>.csv' · '<주소>.22' · 45 자 안) ipaddress 로 (축약 · 확장 · 대문자 · IPv4 꼬리) ·
    for m in re.finditer(rb"[0-9.]+", b):   #   '::' 하나와 영문자 · 숫자에 바로 붙은 콜론 둘 토막 'a::b' (C++ · Fortran 이름 · 앞에 점이 오면 안 붙은 것) 는 뺀다
        ps = m.group(0).split(b".")   # 앞뒤 점 (문장 끝) 은 빈 토막이 되어 창에 안 든다
        for j in range(len(ps) - 3):
            q = ps[j:j + 4]
            if all(re.match(rb"[0-9]{1,3}\Z", x) and int(x) <= 255 for x in q):
                at = m.start() + sum(len(x) + 1 for x in ps[:j])
                if not any(a <= at and at + len(b".".join(q)) <= z for a, z in spans):
                    out.append(at)
                    break
    for m in re.finditer(rb"[0-9A-Fa-f:.]+", b):
        t = m.group(0).strip(b".")
        s = m.start() + len(m.group(0)) - len(m.group(0).lstrip(b"."))   # 앞 점 (라벨 뒤 점 · 문장) 을 뗀 자리 — 그 앞 글자 (점) 는 영문자가 아니라 안 붙은 것
        if t.count(b":") < 2 or (t.count(b":") == 2 and WCH.match(b[s - 1:s])):   # 맨 앞이면 b[-1:0] = 빈 조각 (안 걸림)
            continue
        if v6_in(t):
            out.append(m.start())
    return out
def species(p):  # 입력 ATOMIC_SPECIES → {원소: UPF} · 카드가 하나가 아니거나 줄이 없거나 원소가 겹치면 None (gb_rigid_separation._input_species 와 같은 꼴)
    try:
        ls = open(p, "rb").read().decode("utf-8", "replace").split("\n")
    except OSError:
        return None
    ix = [i for i, x in enumerate(ls) if x.strip().upper() == "ATOMIC_SPECIES"]
    if len(ix) != 1:
        return None
    sp = {}
    for x in ls[ix[0] + 1:]:
        m = re.fullmatch(r"[ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]+[0-9.eEdD+-]+[ \t]+(\S+)[ \t]*(?:!.*)?\r?", x)
        if not m:
            break
        if m.group(1) in sp:
            return None
        sp[m.group(1)] = m.group(2)
    return sp or None
def say(m):  # 화면 줄은 UTF-8 바이트로 (C 로캘의 옛 python 에서도 안 깨짐)
    sys.stdout.flush()
    sys.stdout.buffer.write((m + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()
def die(m):
    say("⛔ " + m)
    sys.exit(3)
def variants(p):  # 경로 하나의 별칭: 그대로 · 링크를 앞에서부터 한 단씩 푼 중간 경로 · 실제 경로 (realpath) — 다 그 실제 폴더로 풀리는 것만 (12-17 리뷰 GM P1-2:
    rp = os.path.realpath(p)  # 링크 대상의 '..' 을 글자로 줄인 경로 (base/b/c/../home → base/b/home) 는 다른 폴더라 뺀다 · 별칭은 가림에만 쓴다 · 신원 대조는 ppid)
    v = {p, rp}
    q = p
    for _ in range(40):
        a = q.split("/")
        for i in range(2, len(a) + 1):
            pre = "/".join(a[:i])
            if os.path.islink(pre):
                q = os.path.normpath(os.path.join(os.path.dirname(pre), os.readlink(pre))) + "".join("/" + x for x in a[i:])
                v.add(q)
                break
        else:
            break
    return [x for x in v if x.startswith("/") and x.strip("/") and os.path.realpath(x) == rp]
def table(nj, ph):  # 별칭 → 바꿀 글 (홈 → ~ · 홈/work → ~/work · 잡 폴더 → ~/work/ibb_jobs/<이름>_<번호>) · 홈 = $HOME (끝 / 뺌) 과 passwd 의 홈
    h = os.environ.get("HOME", "").rstrip("/")
    if not h.startswith("/"):
        die("HOME 이 절대 경로가 아니다 — 가림을 못 정한다 (회수 안 함)")
    t = {}
    for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):
        for sub, rep in (("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj)):
            for x in variants(home + sub):
                if t.setdefault(x, rep) != rep:
                    die("홈 경로 별칭 하나가 두 자리로 풀린다 — 가림을 못 정한다 (회수 안 함)")
    return t
def keys(t):
    return sorted(t, key=lambda k: (-len(k), k))
md, a = sys.argv[1], sys.argv[2:]
if md == "same":  # 잡 폴더 (맨 위 보통 파일 · *.EXIT 빼고) = 스냅숏 (이름 · 바이트)
    jd, s = a
    x = sorted(e.name for e in os.scandir(jd) if e.is_file(follow_symlinks=False) and not e.name.endswith(".EXIT"))
    y = sorted(os.listdir(s))
    d = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]
    if d:
        say("⛔ 잡 폴더가 회수 중에 바뀌었다 (스냅숏과 다름: %s) — 회수 안 함 · 잡 폴더에 쓰는 것이 없는지 본 뒤 다시" % " ".join(d[:8]))
        sys.exit(1)
elif md == "redact":  # 스냅숏 → 가린 사본 (별칭을 긴 것부터 · 글자 그대로 · 경로 경계에서만)
    nj, s, g, ph = a
    t = table(nj, ph)
    rx = re.compile(rb"(?<![" + NC + rb"])(" + b"|".join(re.escape(os.fsencode(k)) for k in keys(t)) + rb")(?![" + NC + rb"])")
    tb = dict((os.fsencode(k), os.fsencode(v)) for k, v in t.items())
    names = sorted(os.listdir(s))
    r = [n for n in names if re.fullmatch(r"redaction_proof\.txt|RAW_SHA256SUMS|(collect|sacct)_[0-9]+\.txt|legacy_parent_proof\.json|(rerun|stress)_ledger\.json", n)]
    if r:
        die("잡 폴더에 회수가 쓰는 이름이 이미 있다: %s — 덮지 않는다 (회수 안 함)" % " ".join(r))
    ch = []
    for n in names:
        b = open(os.path.join(s, n), "rb").read()
        o = rx.sub(lambda m: tb[m.group(1)], b)
        with open(os.path.join(g, n), "xb") as f:
            f.write(o)
        if o != b:
            ch.append(n)
    bad = [n for n in ch if re.search(r"\.(in|receipt|postcheck)$|^(SHA256SUMS|PSEUDO_SHA256|manifest\.json|R0\.txt)$", n)]
    if bad:
        die("가림이 봉인 · 영수증 파일을 바꿨다: %s — 그 파일은 그대로여야 한다 (회수 안 함)" % " ".join(bad))
    open(os.path.join(os.path.dirname(g), "nk"), "w").write("%d %d\n" % (len(names), len(ch)))
elif md == "ppid":  # 가리기 전 PP 신원 (12-17 리뷰 GM P1-2) — 스냅숏 .out 의 PP 줄 (QE 가 적은 원래 경로) 폴더 = 이 잡 폴더 실제 경로/pseudo_local (글자 그대로 · 별칭 안 씀) ·
    jd, s = a                                     #   그 폴더 = 지금 있는 보통 폴더 · 파일 이름 = 그 단계 .in 의 원소별 UPF (ATOMIC_SPECIES) · 스냅숏 PSEUDO_SHA256 목록 안
    pl = os.path.join(os.path.realpath(jd), "pseudo_local")
    if not os.path.isdir(pl) or os.path.realpath(pl) != pl:   # 부모는 이미 실제 경로라 링크면 realpath 가 달라진다
        die("가리기 전 PP 신원을 못 정한다 — 잡 폴더에 pseudo_local (보통 폴더) 이 없다 (회수 안 함 · 원본은 잡 폴더에 그대로 · 먼저 보존 블록으로 보존 · 이 세션에 붙여 주세요)")
    lst = set()
    for x in open(os.path.join(s, "PSEUDO_SHA256"), "rb").read().decode("utf-8", "replace").splitlines():
        m = re.fullmatch(r"[0-9a-f]{64}  (\S+)", x.strip())
        if m:
            lst.add(m.group(1))
    bad, npp = [], 0
    for n in sorted(os.listdir(s)):
        if not n.endswith(".out"):
            continue
        b = open(os.path.join(s, n), "rb").read()
        bl = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+[ \t]+for[ \t]+(\S+)[ \t]+read from file:[ \t]*\r?\n[ \t]*(\S+)[ \t]*\r?\n", b)   # 머리 수 = 읽은 수 는 pp 가 먼저 본다
        if not bl:
            continue
        sp = species(os.path.join(s, n[:-4] + ".in"))
        if sp is None:
            bad.append(n + "(입력 ATOMIC_SPECIES)")
            continue
        seen = set()
        for el, q in bl:
            el, q = el.decode("utf-8", "replace"), os.fsdecode(q)
            if os.path.dirname(q) != pl:
                bad.append("%s(%s 폴더)" % (n, el))
            elif el in seen or sp.get(el) != os.path.basename(q) or os.path.basename(q) not in lst:
                bad.append("%s(%s 파일)" % (n, el))
            seen.add(el)
        npp += len(bl)
    if bad:
        die("가리기 전 PP 신원이 이 잡의 pseudo_local · 입력 원소 · PP 목록과 안 맞는 출력: %s — 회수 안 함 (원본은 잡 폴더에 그대로 · 이 세션에 붙여 주세요)" % " ".join(bad[:8]))
    open(os.path.join(os.path.dirname(s), "nppid"), "w").write("%d\n" % npp)
elif md == "pp":  # 가린 .out 의 PP 줄 = 이 잡의 pseudo_local (~/work/ibb_jobs/<이름>_<번호>/pseudo_local/<파일>) · 'PseudoPot. #' 수 = 읽은 PP 수
    nj, g = a
    w = "~/work/ibb_jobs/%s/pseudo_local/" % nj
    bad, npp = [], 0
    for n in sorted(os.listdir(g)):
        if not n.endswith(".out"):
            continue
        b = open(os.path.join(g, n), "rb").read()
        ps = re.findall(rb"PseudoPot\.[ \t]*#[ \t]*[0-9]+[ \t]+for[ \t]+\S+[ \t]+read from file:[ \t]*\r?\n[ \t]*(\S+)[ \t]*\r?\n", b)
        ok = len(re.findall(rb"PseudoPot\.\s*#", b)) == len(ps)
        for p in ps:
            p = p.decode("utf-8", "replace")
            ok = ok and p.startswith(w) and "/" not in p[len(w):] and p[len(w):] not in ("", ".", "..")
        npp += len(ps)
        if not ok:
            bad.append(n)
    if bad:
        die("PP 를 이 잡의 pseudo_local 밖에서 읽은 출력: %s — 현행 실행기 잡이 아니거나 PP 줄이 깨졌다 (회수 안 함 · 이 세션에 붙여 주세요)" % " ".join(bad))
    open(os.path.join(os.path.dirname(g), "npp"), "w").write("%d\n" % npp)
elif md == "check":  # 누출: 홈 경로 별칭 (글자 그대로 · 어디든) · 계정 · 호스트 이름 (긴 이름 · 첫 마디 · 대소문자 무시 · 앞뒤가 영문자 · 숫자가 아님 — _ 도 경계) ·
    nj, g, u, ph, hn = a  # 주소 (ip_hits — IPv4 · IPv6 · 검증한 버전 칸만 뺌) · 내용과 파일 이름 (12-17 리뷰 GM P1-1) · 글자 그대로와 서식 벗긴 검사본 다 (GN · GP P1-1) · 못 읽은 서식이면 멈춘다 (GP P1-1) · 주소는 조회하지 않는다 (꼴이면 무엇이든 멈춘다)
    t = table(nj, ph)
    st = steps(g)
    def wd(x):
        return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])", re.I)
    pats = [("홈 경로가 남았다", re.compile(b"|".join(re.escape(os.fsencode(k)) for k in keys(t)))), ("계정 이름이 남았다", wd(u))]
    pats += [("호스트 이름이 남았다", wd(h)) for h in sorted(set([hn, hn.split(".")[0]])) if h.lower() not in ("", "localhost", "localhost.localdomain")]
    hit, seen = [], set()
    def add(lab, w, sfx):  # 같은 자리는 한 번만 — 서식 벗긴 검사본에서만 나온 자리는 '(서식 벗김)' 을 붙인다
        if (lab, w) not in seen:
            seen.add((lab, w))
            hit.append((lab, w + sfx))
    unp = "못 읽은 서식이 있다 — 안 닫힌 이스케이프 · 여러 줄 주석 · 겹쳐 쓰기 (자동 회수 안 함 · 원본은 잡 폴더에 그대로)"
    for n in sorted(os.listdir(g)):
        b0, n0, sn = open(os.path.join(g, n), "rb").read(), os.fsencode(n), shown(n)
        fb, fbad = forms(b0)
        nf, nbad = forms(n0)
        for sfx, nb in vw(n0, nf):   # 파일 이름 — 글자 그대로 + 서식 벗긴 검사본 다 (12-17 리뷰 GN · GP P1-1 · 12-18 GQ P1-2)
            for lab, x in pats:
                if x.search(nb):
                    add(lab, sn + "(파일 이름)", sfx)
            if ip_hits(nb, []):
                add("IP 주소 꼴이 있다", sn + "(파일 이름)", sfx)
        for sfx, b in vw(b0, fb):   # 내용 — 글자 그대로 + ANSI · 제어 · 안 보이는 글자만 벗김 · 태그 (주석 본문 남김) · 주석 지움 · 낱말 밖 태그 · 주석 × 강조 꼴 (12-17 리뷰 GP P1-1 · 12-18 GQ P1-2 — 한 벌씩)
            for lab, x in pats:
                for k, m in enumerate(x.finditer(b)):
                    if k == 3:
                        break
                    add(lab, "%s:%d" % (sn, b.count(b"\n", 0, m.start()) + 1), sfx)
            for at in ip_hits(b, ver_spans(n, b, st))[:3]:
                add("IP 주소 꼴이 있다", "%s:%d" % (sn, b.count(b"\n", 0, at) + 1), sfx)
        if nbad:
            add(unp, sn + "(파일 이름)", "")
        for k in fbad:
            add(unp, "%s:%d" % (sn, k), "")
    for lab in sorted(set(l for l, _ in hit), key=([l for l, _ in pats] + ["IP 주소 꼴이 있다", unp]).index):
        say("⛔ %s (파일:줄 %s)" % (lab, " ".join([w for l, w in hit if l == lab][:5])))
    sys.exit(1 if hit else 0)
elif md == "final":  # 보낼 커밋 다시 대조 (12-17 리뷰 GM P2-a) — 부모 = 받은 판 (BASE) 하나 · 메시지 · 작성자 · 커미터 · 바뀐 것 = 회수 폴더에 더한 파일 (가린 사본 이름 그대로) ·
    w, base, nc, dst, g, msg = a  # blob = 가린 사본 바이트 (git hash-object --no-filters — core.autocrlf · .gitattributes 가 바꾼 blob 을 잡는다) · 맞을 때만 그 SHA 를 push 한다
    def git(*x, **k):
        return subprocess.check_output(("git", "-C", w) + x, **k)
    bad = []   # 작성자 · 커미터 (= ibb) 는 이 바로 앞 셸 줄이 같은 커밋 (NC) 으로 본다
    if git("rev-list", "--parents", "-n", "1", nc).split() != [nc.encode(), base.encode()]:
        bad.append("부모 (받은 판 + 커밋 하나)")
    if git("cat-file", "commit", nc).partition(b"\n\n")[2] != msg.encode("utf-8") + b"\n":
        bad.append("메시지")
    pre = os.fsencode(dst) + b"/"
    want = sorted(os.fsencode(n) for n in os.listdir(g))
    d = git("diff-tree", "-r", "-z", "--no-renames", "--name-status", base, nc).split(b"\0")[1:-1:2]   # 바뀐 경로만 (회수 폴더는 받은 판에 없다 — ④ · 그 아래는 다 더한 것)
    if any(not x.startswith(pre) for x in d) or sorted(x[len(pre):] for x in d) != want:
        bad.append("파일 집합 (회수 폴더에 더한 것 = 가린 사본)")
    tr = {}
    for e in git("ls-tree", "-r", "-z", "--full-tree", nc, "--", dst).split(b"\0"):
        if e:
            m, _, q = e.partition(b"\t")
            tr[q[len(pre):]] = tuple(m.split(b" "))
    hs = git("hash-object", "--no-filters", "--stdin-paths", input=b"".join(os.path.join(os.fsencode(g), n) + b"\n" for n in want)).split()
    ob = [n.decode("utf-8", "replace") for n, h in zip(want, hs) if tr.get(n) != (b"100644", b"blob", h)]   # 가린 사본은 다 보통 파일 (0644)
    if ob:
        bad.append("blob ≠ 가린 사본 (%s)" % " ".join(ob[:5]))
    if bad:
        die("보낼 커밋이 대조한 것과 다르다: %s — push 안 함 (커밋은 ~/work/wt_fetch 에 남는다 · 이 세션에 붙여 주세요)" % " · ".join(bad))
else:
    die("rd.py 모드 '%s' 를 모른다" % md)
PY
 echo "== ① 잡 $N $J 끝남 · 이름 · 번호 · 봉인 자리 · 큐 → 잡 폴더를 한 번만 복사 (스냅숏 · 아래는 다 이 사본) · 한 파일 ≤ 50 MiB · 홈 경로 가림 · done.txt · STOPPED.txt · 봉인 · PSEUDO_SHA256" \
 && { [ -n "$I" ] || { echo "⛔ 잡 이름 '$N' 은 이 블록 대상이 아니다 (gbrlx111 · gbrlx110 · gbrlx010r1 만 · 402147 은 옛 블록)"; false; }; } \
 && { printf '%s\n' "$J" | grep -qxE '[0-9]+' || { echo "⛔ 잡 번호 '$J' 가 숫자가 아니다 (셋째 줄 J= 를 채운다)"; false; }; } \
 && { printf '%s\n' "$EXP" | grep -qxE '[0-9a-f]{64}' || { echo "⛔ $N 의 봉인 sha256 이 아직 자리표시다 ($EXP) — 채운 판으로 다시"; false; }; } \
 && { [ -n "$U" ] && [ -n "$HN" ] && command -v python3 >/dev/null || { echo "⛔ 계정 이름 · 호스트 이름 · python3 중 없는 것이 있다 (가림 · 누출 검사에 쓴다)"; false; }; } \
 && { SQ=$(squeue -u "$U" -h -o "%i") || { echo "⛔ squeue 조회 실패 — 잡이 끝났는지 모른다 (잠시 뒤 다시)"; false; }; } \
 && { case $'\n'"$SQ"$'\n' in *$'\n'"$J"$'\n'*) echo "⛔ 잡 $J 이 아직 큐에 있다 — 큐에서 빠진 뒤 다시"; false;; esac; } \
 && { [ -d "$JD" ] || { echo "⛔ 잡 폴더 없음: ~/work/ibb_jobs/${N}_$J"; false; }; } \
 && X=$(cd "$JD" && find . -maxdepth 2 -name '*.EXIT' -printf '%P ') && SK=$(cd "$JD" && find . -mindepth 1 -maxdepth 1 \( ! -type f -o -name '*.EXIT' \) -printf '%f(%y)\n' | LC_ALL=C sort | tr '\n' ' ') \
 && { ( cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -exec cp -P -t "$S" -- {} + ) && [ -z "$(find "$S" -mindepth 1 ! -type f)" ] || { echo "⛔ 잡 폴더를 스냅숏으로 복사하지 못했다 (회수 안 함)"; false; }; } \
 && { BIG=$(cd "$S" && find . -maxdepth 1 -type f -size +"$CAP"c -printf '%f(%s B) '); [ -z "$BIG" ] || { echo "⛔ $CAP B 를 넘는 파일 — 저장소에 안 올린다: $BIG"; false; }; } \
 && python3 -I "$TMP/rd.py" redact "${N}_$J" "$S" "$G" "$PH" && read -r NF K < "$TMP/nk" \
 && { [ -s "$S/done.txt" ] || { echo "⛔ done.txt 없음 — 실행기가 끝을 안 적었다"; false; }; } \
 && { DRC=$(sed -nE 's/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p' "$S/done.txt") || true; } \
 && { [ "$(grep -c . "$S/done.txt")" = 1 ] && [ -n "$DRC" ] || { echo "⛔ done.txt 가 'RC=N WALL_S=S' 한 줄이 아니다: $(head -c 80 "$G/done.txt")"; false; }; } \
 && { STL=$(head -1 "$G/STOPPED.txt" 2>/dev/null) || true; } \
 && if [ "$DRC" = 0 ]; then { [ ! -e "$S/STOPPED.txt" ] || { echo "⛔ done RC=0 인데 STOPPED.txt 가 있다 ($STL)"; false; }; }; else { [ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep -q '^STOP' "$S/STOPPED.txt" || { echo "⛔ done RC=$DRC 인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다 (${STL:-없음})"; false; }; }; fi \
 && { ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 잡 폴더 입력이 봉인 (SHA256SUMS) 과 다르다"; false; }; } \
 && { [ "$(sha256sum < "$S/SHA256SUMS" | cut -c1-64)" = "$EXP" ] || { echo "⛔ 잡 폴더 SHA256SUMS ≠ $N 봉인 ${EXP:0:8}…"; false; }; } \
 && { [ -s "$S/PSEUDO_SHA256" ] || { echo "⛔ PSEUDO_SHA256 없음 — 현행 실행기는 단계 전에 옮긴다 (잡 폴더 꼴이 아니다)"; false; }; } \
 && echo "  ✓ 큐에 없음 · 스냅숏 파일 $NF 개 (홈 경로 가린 파일 $K 개) · done RC=$DRC · STOPPED ${STL:-없음} · 봉인 ${EXP:0:8}… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음" \
 && echo "== ② 요약 — 영수증 · 사후 검사 · 오염 표지 · 남은 EXIT · 재개 거부 · 출력의 PP 를 이 잡의 pseudo_local 에서 읽었나 (가리기 전 원래 경로 · 원소별 파일 · 가린 뒤 꼴 — 아니면 멈춤)" \
 && NR=$(find "$S/" -maxdepth 1 -type f -name '*.receipt' | wc -l) && NPC=$(find "$S/" -maxdepth 1 -type f -name '*.postcheck' | wc -l) \
 && TN=$(cd "$S" && find . -maxdepth 1 -name '*.tainted' -printf '%f ') \
 && echo "  영수증 $NR · 사후 검사 $NPC · 오염 표지 ${TN:-없음}" \
 && { [ -z "$TN" ] || echo "  ⚠ 오염 표지 — 실행기 사후 대조가 어긋난 단계다 (판독이 거부한다 · 그래도 회수)"; } \
 && { [ -z "$X" ] || echo "  ⚠ 남은 EXIT 파일: $X(QE 가 안 먹었다 · 회수에서 빼고 지우지 않는다)"; } \
 && { [ ! -s "$G/resume_refused.log" ] || echo "  ⚠ 재개 거부 기록 (resume_refused.log) — 끝 줄: $(tail -1 "$G/resume_refused.log")"; } \
 && python3 -I "$TMP/rd.py" pp "${N}_$J" "$G" && read -r NPP < "$TMP/npp" \
 && python3 -I "$TMP/rd.py" ppid "$JD" "$S" && read -r NPI < "$TMP/nppid" \
 && echo "  ✓ 출력 PP 줄 $NPP 개 다 이 잡의 pseudo_local (가린 뒤 현행 실행기 꼴 · 가리기 전 원래 경로 = 잡 폴더 실제 경로 · 원소별 파일 = 입력 · PP 목록)" \
 && echo "== ③ 가리기 전 결속 — 영수증 · 사후 검사마다 STEP · RC · 입력 · PP 목록 · 출력 · 런타임 sha256 이 스냅숏 파일과 같은가 (아니면 멈춤 · 회수 안 함)" \
 && HPP=$(sha256sum < "$S/PSEUDO_SHA256" | cut -c1-64) && : > "$TMP/bound" \
 && for r in $(cd "$S" && find . -maxdepth 1 -type f \( -name '*.receipt' -o -name '*.postcheck' \) -printf '%f\n' | LC_ALL=C sort); do
      n=${r%.*}; [ -f "$S/$n.in" ] && [ -f "$S/$n.out" ] || { echo "⛔ $r — $n.in 또는 $n.out 이 없다 (결속을 못 세운다 · 회수 안 함)"; exit 1; }
      HI=$(sha256sum < "$S/$n.in" | cut -c1-64); HO=$(sha256sum < "$S/$n.out" | cut -c1-64)
      if [ "${r##*.}" = receipt ]; then printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$HI" "$HPP" "$HO" "$RT"
      else printf 'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"; fi > "$TMP/want"
      cmp -s "$TMP/want" "$S/$r" || { echo "⛔ $r 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: $(diff "$TMP/want" "$S/$r" | sed -nE 's/^> ([A-Z_0-9]+)=.*/\1/p' | tr '\n' ' ')) — 회수 안 함 · 이 세션에 붙여 주세요"; exit 1; }
      printf '%s %s %s\n' "$r" "$n.out" "$HO" >> "$TMP/bound"
    done \
 && NB=$(wc -l < "$TMP/bound") && echo "  ✓ 결속 $NB 개 (영수증 $NR · 사후 검사 $NPC) — 다 스냅숏 파일과 같다" \
 && echo "== ④ 새 worktree ~/work/wt_fetch$J (있으면 멈춤 · 파일은 안 풂 · 색인만) ← $B 끝 (이 세션 전용 ref (임시 폴더 이름) 로 받아 SHA 고정 · 받은 SHA = 원격 가지 (ls-remote) 일 때만 쓰고 지움 · FETCH_HEAD 안 씀) · origin 봉인 대조 · 목적 폴더 없음" \
 && { [ ! -e "$W" ] && [ ! -L "$W" ] || { echo "⛔ ~/work/wt_fetch$J 가 이미 있다 — 지우지 않는다 (앞 회 push 가 실패해 남은 worktree 면 그 안에 커밋이 있다 · 이 세션에 붙여 주세요)"; false; }; } \
 && FR=refs/gbfetch/w$J-$(printf '%s' "${TMP##*/}" | tr -c 'A-Za-z0-9' '-') && { git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null); RS=; LR=$(GIT_TERMINAL_PROMPT=0 git -C "$MAIN" ls-remote origin "refs/heads/$B" 2>/dev/null); LRC=$?; [ "$LRC" = 0 ] && RS=$(printf '%s\n' "$LR" | awk -v r="refs/heads/$B" '$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'); [ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1; { [ "$FRC" = 0 ] && [ -n "$FS" ] || { echo "⛔ origin $B 를 이 세션 ref 로 못 받았다 (fetch 끝 코드 $FRC) — 회수 안 함"; false; }; } && { [ -n "$FOK" ] || { echo "⛔ 이 세션 ref 의 SHA (${FS:0:12}) 가 원격 가지 (ls-remote ${RS:-못 읽음}) 와 다르다 — 받은 뒤 다른 것이 그 ref 를 옮겼거나 원격이 움직였다 · 회수 안 함 (그 ref 는 안 지운다 · ls-remote 끝 코드 $LRC — 0 이고 '<SHA><탭>refs/heads/$B' 꼴 줄이 하나일 때만 읽은 것으로 본다)"; false; }; }; } \
 && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" || { echo "⛔ 이 세션 ref 를 받은 SHA 로 못 지웠다 (그사이 다른 것이 옮겼거나 지우기 실패) — 회수 안 함"; false; }; } \
 && git -C "$MAIN" worktree prune && git -C "$MAIN" worktree add -q --no-checkout --detach "$W" "$BASE" && git -C "$W" read-tree "$BASE" \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' "$BASE" | cut -c1-90 \
 && { git -C "$W" show "$BASE:$I/SHA256SUMS" | cmp -s - "$S/SHA256SUMS" || { echo "⛔ origin 의 $I/SHA256SUMS 가 잡 폴더 것과 다르다"; false; }; } \
 && { ! git -C "$W" cat-file -e "$BASE:$DST" 2>/dev/null || { echo "⛔ $DST 가 origin 에 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ⑤ 가린 회수 증명 · sacct · 기록 · 누출 검사 (내용 · 파일 이름 — 홈 경로 별칭 · 계정 · 호스트 이름 (대소문자 무시) · IPv4 · IPv6) · RAW_SHA256SUMS · 잡 폴더 = 스냅숏 (회수 중에 안 바뀜)" \
 && echo "  뺀 것 (d = 폴더): ${SK:-없음}" \
 && if [ "$NB" -gt 0 ]; then { printf 'SCHEMA=gb_relax redaction-proof v1\nJOB=%s %s\n' "$J" "$N"; while read -r r o h; do printf 'BOUND %s OUT_SHA256 %s raw=%s red=%s\n' "$r" "$o" "$h" "$(sha256sum < "$G/$o" | cut -c1-64)"; done < "$TMP/bound"; } > "$G/redaction_proof.txt"; fi \
 && { sacct -j "$J" -P -o JobID,JobName,State,ExitCode,Elapsed,Start,End > "$G/sacct_$J.txt" 2>/dev/null && [ -s "$G/sacct_$J.txt" ] || { rm -f "$G/sacct_$J.txt"; echo "  ⚠ sacct 못 읽음 — 빼고 회수"; }; } \
 && { if [ -d "$JD/pseudo_local" ] && ( cd "$JD/pseudo_local" && sha256sum -c --quiet "$S/PSEUDO_SHA256" ) >/dev/null 2>&1; then PPL=ok; elif [ -d "$JD/pseudo_local" ]; then PPL=bad; else PPL=없음; fi; } \
 && printf '%s\n' "JOB=$J $N · 회수 $(date -u +%FT%TZ)" "RUNNER=현행 실행기 꼴 (receipt · postcheck · pseudo_local) — 실행기 sha256 은 회수에서 못 잰다 (제출 블록 기록)" "DONE=$(head -1 "$S/done.txt")" "STOPPED=${STL:-없음}" "SEAL=SHA256SUMS sha256 $EXP · sha256sum -c 통과" "PP_LOCAL=$PPL (회수 시각의 참고 기록 — 실행 당시 증거 아님 · 잡 폴더 pseudo_local · PSEUDO_SHA256)" "PP_SOURCE=가리기 전 확인 · PP 줄 $NPI 개 = 잡 폴더 실제 경로/pseudo_local · 원소별 파일 = 입력 ATOMIC_SPECIES · PSEUDO_SHA256 목록" "BOUND=$NB (영수증 $NR · 사후 검사 $NPC · 가리기 전 결속 확인 · redaction_proof.txt)" "TAINTED=${TN:-없음}" "EXIT_LEFT=${X:-없음}" "SKIPPED=${SK:-없음}" > "$G/collect_$J.txt" \
 && python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$U" "$PH" "$HN" \
 && ( cd "$G" && find . -maxdepth 1 -type f -printf '%f\n' | LC_ALL=C sort | xargs -d '\n' sha256sum > "$TMP/RAW" && mv "$TMP/RAW" RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) \
 && python3 -I "$TMP/rd.py" same "$JD" "$S" \
 && echo "  ✓ 파일 $NF 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · 합 $(du -sk "$G" | awk '{printf "%.1f", $1/1024}') MB · 홈 경로 가린 파일 $K 개 · 가린 회수 증명 $NB 줄 · 누출 0 · RAW_SHA256SUMS 통과 · 잡 폴더 = 스냅숏 · pseudo_local $PPL" \
 && echo "== ⑥ 커밋 ($B · 회수 폴더 하나만 더함 · 작성자 = ibb) → 보낼 커밋 다시 대조 (받은 판 + 커밋 하나 · 메시지 · 작성자 · 파일 집합 · blob = 가린 사본) → 그 SHA 만 git push (태그 안 보냄 · 인증을 물으면 입력 · 이 줄 뒤엔 아무 줄도 없음)" \
 && mkdir -p "$W/$DST" && cp -r "$G/." "$W/$DST/" && git -C "$W" add -f -- "$DST" \
 && { [ -z "$(git -C "$W" diff --cached --name-status HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$W" diff --cached --name-only HEAD | wc -l)" = "$(find "$G" -type f | wc -l)" ] || { echo "⛔ 커밋이 회수 폴더 밖을 건드리거나 파일 수가 다르다 (색인 이상) — 멈춘다"; false; }; } \
 && MSG="DEM 03 stage 2: $J $N job folder raw (RC=$DRC, home path redacted, redaction proof $NB)" \
 && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=ibb -c user.email=ibb@localhost -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost commit -q -m "$MSG" \
 && NC=$(git -C "$W" rev-parse --verify -q "HEAD^{commit}") \
 && { [ "$(git -C "$W" log -1 --format='%an <%ae> %cn <%ce>' "$NC")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] || { echo "⛔ 커밋 작성자 · 커미터가 ibb 가 아니다 (git 설정 · 환경이 이겼다) — push 안 함"; false; }; } \
 && python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG" \
 && git --no-pager -C "$W" log -1 --format='  커밋 %h %s' "$NC" | cut -c1-110 \
 && echo "  ✓ 보낼 커밋 = 대조한 커밋 (받은 판 ${BASE:0:12} + 커밋 하나 · 메시지 · 작성자 · 파일 $(find "$G" -type f | wc -l) 개 · blob = 가린 사본) — 그 SHA 를 push" \
 && git -C "$W" push --no-follow-tags origin "$NC:refs/heads/$B" && git -C "$MAIN" worktree remove --force "$W" && echo "✅ 회수 push 끝 · 임시 worktree 지움 — 이 세션에 '회수 끝 $N $J' 라고 알려 주세요" ) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 — ⑥ 의 push 가 안 됐으면 대조한 커밋은 ~/work/wt_fetch$J 에 남는다 · 잡 폴더 · ~/work/wt_gbsep 는 그대로)"; false; }; }
```
