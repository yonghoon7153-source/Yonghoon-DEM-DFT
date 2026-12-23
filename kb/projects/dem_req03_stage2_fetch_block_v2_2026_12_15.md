---
title: "DEM 03 2 단계 회수 블록 v2 — 현행 실행기 잡 (gbrlx111 · gbrlx110 · gbrlx010r1 · gbrlx010r2) · 가리기 전 결속 확인 + 가린 회수 증명 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-23
tags: [dem, w_ad, grain-boundary, ibb, block, fetch]
status: 붙일 수 있는 판 (12-23 저녁 · gbrlx010r2 를 더함 · 가짜 HOME 시험 560/560) · 앞 판은 12-23 에 ibb 에서 진짜로 돌았다 (111 push · 010r1 회수와 push) · 010r2 갈래는 아직 진짜 기계에서 안 돌았음 · 붙일 줄은 본 세션이 낸다 · 옛 판 리뷰 이력 (GL–GV) 은 git 이력 (커밋 39c993af3)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 회수 블록 v2 (현행 실행기 잡)

✅ **12-23 저녁 판** — 아래 'GV 회신 고침 판' 에 `gbrlx010r2` (010 두 번째 잇기 · 잡 436627) 하나만 더했어요. 앞 판은 12-23 에 ibb 에서 진짜로 돌았어요 (111 push `a107fb470` · 010r1 회수와 push `f1ceedc5d`). 더한 갈래는 가짜 홈 시험만 했어요.

**GV 회신 고침 판 (12-23)** — 그 앞 판을 두 곳이 돌려보냈어요.
   - Codex: 보내는 곳을 안 봤고 (P0-1), 화면에 안 보여 주는 파일의 글자 그대로 검사가 push 직전에 없었고 (P1-1), 로그를 끝까지 못 찍어도 확인 글자를 냈어요 (P1-2).
   - agy (⚑보조): 앞뒤에 글자가 바로 붙은 IPv6 를 못 봤고 (P1-1), 부른 셸이 물려준 git 설정 파일을 그대로 따랐고 (P2-1), 같은 키가 두 번인 JSON 과 쓰지 않는 파일 이름을 받았고 (P2-3), 셸의 옛 `USER` 를 진짜 계정보다 먼저 믿었고 (P2-4), 기계에 서명 설정이 켜져 있으면 커밋에서 막혔어요 (P2-6).

   이 판이 그것들과 나머지 (목록 실패 · 정리 실패 · JSON 상수 · 여러 줄 값) 를 고쳤어요 (가짜 홈 시험 끝). 이름 · 번호 · 내용 지문을 채운 붙일 줄은 이 세션이 드려요.
   앞 판 push 블록은 12-22 에 ibb 에서 진짜 111 로컬 커밋으로 '보기' 까지만 돌려 봤어요 (입력 없이 — 마지막 문 통과 · 로그 95 줄 · 파일 12 개 · push 0 번). 고친 판은 같은 날 111 과 010r1 에 끝까지 돌았어요 (위).
111 · θ V1 의 기계 안 회수는 12-22 에 옛 블록 (커밋 39c993af3) 으로 끝났어요. 111 의 로컬 커밋 (부모 `220390aeb` · 파일 29 개 · 영수증 4 · 사후 검사 0 · 증명 4 줄) 은 재확인 뒤 이 문서의 새 push 블록이 그대로 보내요 (시험 `gv12` · `pc02` 가 그 꼴).

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §21 **발견 ②** 를 막는 회수 쪽 절반이에요.
판독 쪽 절반 (가린 회수 증명을 받는 길) 과 왜 이렇게 좁게 했는지는 `kb/projects/dem_req03_gb_relax_legacy_redaction_fix_2026_12_15.md` 에 있어요.
옛 판 (12-15 첫 판 – 12-21 GU 판) 의 리뷰 이력 · 서식 풀이 검사 · 실물 재기는 git 이력에만 있어요 (커밋 39c993af3 의 이 파일).

## 왜 새 판이 필요한가

- 현행 실행기 (`tools/wad/run_gb_relax_ibb.sbatch` · sha256 `a2c302fd…`) 는 PP 를 `<잡 폴더>/pseudo_local` (홈 아래 절대 경로) 에서 읽어서 `.out` 마다 홈 경로가 찍혀요.
- 그 실행기가 남기는 `<단계>.receipt` · `<단계>.postcheck` 의 `OUT_SHA256` 은 **가리기 전** `.out` 의 sha256 이에요. 402147 블록처럼 홈 경로를 `~` 로 가리면 저장소의 `.out` 과 어긋나서
  `read --relax` · `prepare --rerun` 이 `OUT_SHA256 불일치` 로 거부해요 (끝-끝 시험 `tools/wad/test_gbrlx010_rerun_e2e.sh` 가 재현).
- 이 판은 가리기 **전에** ibb 에서 영수증 · 사후 검사가 지금 잡 폴더 파일과 묶이는지 바이트로 확인하고, `.out` 마다 '가리기 전 sha256 · 가린 뒤 sha256' 짝을
  `redaction_proof.txt` 로 남겨요. 판독은 `OUT_SHA256` 이 어긋날 때만 이 짝을 보고, 짝이 없거나 틀리면 오늘처럼 거부해요.
- 402147 (옛 실행기 · 영수증 없음) 은 이 블록의 대상이 아니에요 — 옛 블록 `kb/projects/dem_req03_gbrlx010_fetch_block_2026_12_15.md` 를 그대로 써요 (② 가 그런 폴더를 멈춰요).
- **블록이 둘인 까닭** — 로그에 공개하면 안 되는 글이 있는지는 도구가 다 못 가려요 (서식을 풀어 판단하는 길은 여러 차례 고쳐도 새 우회가 나왔어요). 그래서 회수 블록은 가림 · 검사 · 로컬 커밋까지만 하고,
  사람이 로그를 다 본 뒤에 push 블록이 그 내용만 보내요. 무엇을 도구가 막고 무엇을 사람이 보는지는 아래 '회수 검사 계약' 이에요.

## 언제 · 무엇을

- **언제:** 잡이 `squeue` 에서 빠진 뒤 (끝났든 멈췄든). 큐에 남아 있으면 ① 에서 멈추고 아무것도 안 바꿔요.
- **잡마다 두 값을 채운 판을 따로 내요:** 셋째 줄 `N=FILL_JOB_NAME; J=FILL_JOBID` → 예 `N=gbrlx111; J=<잡 번호>`. 자리표시 그대로면 ① 에서 멈춰요.
  · `gbrlx111` → 입력 `db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45` · 봉인 `42f4aa1e…`
  · `gbrlx110` → 입력 `db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47` · 봉인 `8a90c717…`
  · `gbrlx010r1` → 입력 `db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1` · 봉인 `035ad112…` (발급한 그 폴더 `SHA256SUMS` 의 sha256 · r1 제출 블록과 같은 값)
  · `gbrlx010r2` (12-23 더함 — 010 을 멈춘 자리에서 한 번 더 이어 돌린 잡 · 436627) → 입력은 저장소에 없어요. ibb 의 `~/work/ibb_jobs/input_gbrlx010r2` 에만 있어요 (이어받은 파일 셋의 지문이 그 기계에서 정해져서요).
    그래서 봉인은 그 폴더의 `SHA256SUMS` 와 맞추고, 그 안의 입력 파일 (`02_open_relax_r2.in`) 은 저장소의 r1 회수본에서 다시 만든 지문 `3640e3a6…` 으로 고정했어요. 이어받기 기록 `~/work/ibb_jobs/state_gbrlx010r2/STATE.txt` 도 같이 담아요 — 판독기가 이 둘로 r1 에서 이어 돌았는지 봐요.
    잡이 끝나도 회수 전에는 두 폴더 (`input_gbrlx010r2` · `state_gbrlx010r2`) 를 지우지 않아요.
  · 그 밖의 이름은 ① 에서 멈춰요.
- **어디로:** `db/raw/dem_req03_gb_relax_stage2_2026_12_15/<이름>_<잡 번호>/` · 브랜치 `claude/friendly-meitner-lldvar`.
- **읽기만:** 잡 폴더 `~/work/ibb_jobs/<이름>_<잡 번호>` · `~/work/wt_gbsep` (실행기 worktree) · 메인 저장소의 작업 폴더.
- **새 worktree 는 파일을 안 풀어요:** `~/work/wt_fetch<잡 번호>` 를 `--no-checkout` 으로 만들고 색인만 읽은 뒤 회수 폴더 하나만 더해 커밋해요.
  그 커밋을 메인 저장소의 **로컬 회수 ref** `refs/gbrlx/collect/<이름>_<번호>` 에 두고 worktree 를 지워요 (push 안 함). worktree 자리나 그 ref 가 이미 있으면 지우지 않고 ④ 에서 멈춰요.
- **push 는 따로:** push 블록 (아래 '## push 블록') 이 로컬 회수 ref 의 커밋을 다시 대조하고, 로그를 다 보여 준 뒤, 여덟 글자를 받아야 보내요. 보내는 곳이 우리 GitHub 저장소 하나일 때만 보내고, 보낸 뒤 원격 끝이 보낸 SHA 와 같을 때만 그 로컬 ref 를 지워요.
  회수를 버리려면 (로그에서 이상한 줄을 봤을 때 등) `git -C ~/work/Yonghoon-DEM-DFT update-ref -d refs/gbrlx/collect/<이름>_<번호>` — 원격 · 잡 폴더는 그대로예요 (그다음 어떻게 할지는 이 세션에서 정해요).

## 붙이는 법 (두 블록)

1. **회수 블록** (아래 '## 블록' · 셋째 줄 `N=…; J=…`) → `✅ 회수 커밋 끝 … '회수 커밋 끝 <이름> <번호> D=<64 자>' …` 가 나와요. 그 따옴표 안을 이 세션에 알려요. 여기까지는 원격에 아무것도 안 가요.
2. **push 블록** (아래 '## push 블록') — 셋째 줄을 ⑦ 의 `push 블록 셋째 줄: N=…; J=…; D=…` 로 바꿔 붙여요. 자유 형식 로그가 `파일:줄` 을 달고 다 나와요.
3. **로그를 읽어요.** 공개 저장소에 두면 안 되는 것 (비밀번호 · 다른 사람 이름 · 모르는 주소) 이 없으면 화면 끝의 여덟 글자를 치고 Enter. 빈 Enter 는 넘겨요.
   이상한 줄이 있으면 다른 글자를 쳐서 멈추고, 이 세션에는 '로그 이상 <파일:줄>' 만 알려요 (그 줄의 내용은 붙이지 않아요). 멈춰도 로컬 회수 커밋은 그대로라 다시 붙일 수 있어요.
4. 그다음 origin 을 확인하고 push 해요. 인증을 물으면 입력해요 → `✅ 회수 push 끝 …` → 이 세션에 '회수 끝 <이름> <번호>'.
   `✅` 대신 `⚠ push 는 받아들여졌다 …` 가 나오면 보내졌는데 원격 끝을 다시 읽어 확인하지 못한 거예요. 다시 붙이지 말고 화면을 이 세션에 붙여 주세요 (로컬 회수 커밋은 남아 있어요).

⚠ push 블록 뒤에 다른 줄을 같이 붙이지 않아요 — 여덟 글자를 묻는 자리에 그 줄이 들어가요 (그러면 push 하지 않고 멈춰요).

## 회수 검사 계약 (12-22 · 사용자 *'모두 권고대로 진행'* · 두 회수 블록과 두 push 블록이 같이 따라요)

무엇을 지키나: 공개 저장소에 두면 안 되는 것 — 홈 경로 · 계정 · 호스트 이름 · 주소 (θ 는 판정 전의 값도). 근거와 바꾼 까닭은 처분표 `kb/reviews/claude_GU_reconcile_dem03_gt_fix_bundle_2026_12_22.md` 4 · 7 절이에요. 12-21 의 '서식 목록' 을 이 계약이 대신해요.

**1. 도구가 막는 것 — 회수 블록 (로컬 회수 ref 를 만들기 전에 멈춤)**
- 글자 그대로 검사 — 파일 내용과 파일 이름에 홈 경로 별칭 · 계정 · 호스트 이름 · IPv4 · IPv6 꼴이 있으면 멈춰요. 서식은 풀지 않아요. θ 의 JSON 은 푼 문자열도 봐요.
  계정은 `id -un` 이 말하는 이름이고, 부른 셸의 `USER` 가 그것과 다르면 둘 다 찾아요. IPv6 는 앞뒤에 글자가 바로 붙은 것도 찾아요 (찾는 글 하나를 두 회수 블록 · 두 push 블록이 바이트까지 같이 써요).
- 정한 글자 — UTF-8 이고, ASCII 0x20–0x7E · 탭 · 줄바꿈 · CR · 한글 음절 · 우리 프로그램의 글에 나오는 기호 75 개 (`SYM` — 두 실행기 · θ 드라이버와 그것이 부르는 모듈의 글자 + 진행 막대) 밖이면 멈춰요. 제어 글자 · 안 보이는 글자 · 전각 글자가 여기서 걸려요.
- 정한 파일 이름 — 실행기와 회수 블록이 쓰는 이름 꼴 (`NMR`) 밖이면 멈춰요. 2 단계에서 `.json` 은 `manifest.json` · `.csv` 는 `gpumem.csv` 만 받아요 (실제로 쓰는 것이 그 둘이라서요).
- `.json` 은 객체나 목록으로 읽혀야 해요. 한 객체에 같은 키가 두 번이거나, `NaN` · `Infinity` 같은 비유한 상수가 있거나, 글 · 수 하나뿐이면 안 받아요 (읽는 쪽마다 값이 갈리거나 아무 글이나 담을 수 있어서요).
- `RAW_SHA256SUMS` 는 회수 폴더의 다른 파일 다와 하나씩 맞아야 해요.
- 목록은 그 명령이 끝까지 성공했을 때만 써요 (뺀 것 · 보통 파일 · 큰 파일 · 색인 — 못 읽은 것을 '없음' 으로 읽지 않아요).

**2. 사람이 보는 것 — push 블록**
- 자유 형식 로그 (2 단계 `.log` · `.txt` · `.err` · `.tainted` · θ `.log` · `.txt`) 를 **그 회수 커밋에서 바로** · 자르지 않고 · `파일:줄` 을 붙여 다 보여 줘요. CR · 탭은 `\r` · `\t` 로 찍어요.
- 나머지 (`.out` · `.in` · 영수증 · 표 · JSON) 는 이름만 찍어요 — 기계가 쓴 정한 꼴이고, `.out` 은 한 폴더에 많게는 31 만 줄이라 다 못 읽어요.
- 화면 끝의 여덟 글자를 쳐야 push 로 넘어가요. 그 글자는 보여 준 글의 sha256 앞 여덟 자라, 보지 않고는 칠 수 없어요. 다 찍는 데 실패하면 글자를 내지 않고 멈춰요.

**3. push 직전에 다시 보는 것 — push 블록**
- 정한 이름 · 글자 · JSON · `RAW_SHA256SUMS` (위 1 과 같은 문 — 옛 회수 블록으로 만든 로컬 커밋에는 이 검사가 없었어요).
- 글자 그대로 검사 — 보낼 커밋의 파일 이름과 내용 전부를 봐요 (화면에 안 보여 주는 `.out` · `.in` · JSON 도). 회수 블록과 같은 글이라 회수 때 통과한 것이 여기서 걸리지 않아요. 홈 · 계정 · 호스트를 못 읽으면 멈춰요.
- origin 끝이 회수 커밋의 부모를 품는지 · 그 끝의 입력 봉인 (2 단계) · 카드 `V1_기록_봉인` (θ) 이 회수본과 같은지 · 회수 폴더가 아직 없는지.
- 보내는 곳 — `origin` 의 받는 주소 · 보내는 주소를 git 이 실제로 쓸 모양으로 풀어서, 저마다 한 줄이고 우리 GitHub 저장소일 때만 보내요 (아니면 주소를 찍지 않고 멈춰요).
- 보낼 때 원격 가지가 방금 본 그 끝일 때만 받아들이게 해요 (`--force-with-lease=<가지>:<본 끝>` · 보내는 커밋은 늘 그 끝의 바로 위라 덮어쓰기가 아니에요).
- 보낸 뒤 원격 끝을 다시 읽어요. 보낸 SHA 와 같을 때만 로컬 회수 ref 를 지우고, 확인을 못 하면 남겨 두고 그렇게 알려요. ref 를 못 지운 것은 push 실패로 치지 않고 따로 알려요.

**4. 일부러 안 잡는 것**
- HTML · 마크다운 · 문자 참조로 쪼갠 주소 — 그려야만 이어지는데, 회수 파일을 서식으로 그리는 곳이 없어요 (GitHub · 웹앱 다 원문 그대로). 회수 파일의 줄을 마크다운 문서에 옮겨 붙일 때는 붙이는 쪽이 봐요.
- 명단에 없는 이름과 호스트 · `.out` 안의 그런 이름.

**5. 안 바뀐 것** — 스냅숏 · 홈 경로 가림 · 영수증 결속 · 가린 회수 증명 · 봉인 · 커밋 꼴 (이름 · 메시지 · 부모 하나) · 로컬 ref 이름 · 내용 지문 (`D` · `DG`) 셈법. 그래서 옛 블록으로 만든 로컬 회수 커밋을 새 push 블록이 그대로 보낼 수 있어요.

## 블록이 하는 일

두 블록 다 서브셸에서 돌아요. 머리에서 부른 셸의 옵션 (`set +f +C` · `IFS` · `nocasematch` 등 `shopt` · `GLOBIGNORE` · `GIT_*` 환경) 을 되돌리고, 하나라도 어긋나면 그 단계에서 멈춰요 (`⛔` 까닭 한 줄).
`GIT_*` 는 두 걸음으로 풀어요. 먼저 다른 설정 파일을 가리키는 셋 (`GIT_CONFIG_GLOBAL` · `GIT_CONFIG_SYSTEM` · `GIT_CONFIG_NOSYSTEM`) 을 풀고, 그다음 git 이 알려 주는 이름 목록으로 나머지를 풀어요.
한 번에 풀면, 물려받은 설정 파일이 깨졌을 때 이름 목록은 비는데 그 설정만 풀려서 git 은 돌고 `GIT_DIR` 는 남아요 — 그래서 두 걸음이에요. 목록이 끝내 비면 (기계의 git 설정 파일이 깨져 git 이 안 도는 꼴) 첫머리에서 멈춰요.
기계 자체의 `~/.gitconfig` 는 그대로 따라요 (보내는 주소를 바꾸는 설정이 거기 있으면 ④ 의 보내는 곳 확인이 멈춰요).

**회수 블록**

1. **① 끝남 · 스냅숏 · 가림 · 봉인** — 이름이 셋 중 하나 · 번호가 숫자 · 계정 · 호스트 이름 · `python3` 있음 · `squeue` 에 그 잡 없음 (조회 실패도 멈춤).
   - 잡 폴더 맨 위의 이름 전부와 한 단 아래 `*.EXIT` 이름에 줄바꿈 · 제어 글자가 있으면 멈춰요.
   - 맨 위의 보통 파일을 **한 번만** 임시 폴더로 복사해요 (스냅숏). 아래 단계는 다 이 사본에서 해요. 폴더 · 링크 · `*.EXIT` 는 안 가져가고 이름만 기록에 적어요 (그 목록을 못 읽으면 멈춰요). 한 파일 50 MiB 를 넘거나 회수가 쓰는 이름이 이미 있으면 멈춰요.
   - 가림 = 홈 경로 별칭 (`$HOME` · passwd 의 홈 · `~/work` · 잡 폴더와 그 링크를 한 단씩 푼 경로 — 같은 실제 폴더로 풀리는 것만) 을 긴 것부터, 경로 경계 (앞뒤가 `[A-Za-z0-9._-]` 아님) 에서만 `~…` 로 바꿔요. `.in` · 영수증 · 봉인 파일이 바뀌면 멈춰요.
   - `done.txt` 한 줄 · RC 0 이면 `STOPPED.txt` 없음 · RC > 0 이면 `STOP …` 한 줄 · `sha256sum -c` 통과 · `SHA256SUMS` 의 sha256 = 그 이름의 봉인 · `PSEUDO_SHA256` 있음.
2. **② PP 신원** — 가린 `.out` 의 PP 줄이 다 이 잡의 `pseudo_local` 꼴이고, 가리기 전 원래 경로의 폴더 = 잡 폴더 실제 경로 + `/pseudo_local` · 파일 = 그 단계 `.in` 의 원소별 UPF 이자 `PSEUDO_SHA256` 목록에 있는 것이어야 해요.
   오염 표지 (`*.tainted`) · 남은 `*.EXIT` · 재개 거부는 `⚠` 로 알리기만 해요.
3. **③ 가리기 전 결속** — 영수증 · 사후 검사마다 실행기와 같은 꼴의 글을 스냅숏 파일로 다시 만들어 바이트로 대조해요. 결속 목록은 스냅숏 · 가린 사본을 따로 연 목록과 하나씩 맞아야 해요.
4. **④ 새 worktree** — origin 가지 끝을 이 세션 전용 ref 로 받아, 그 SHA 가 `ls-remote` 가 알려 준 원격 가지와 같을 때만 써요 (공용 `FETCH_HEAD` 는 안 써요 · ref 는 받은 그대로일 때만 지워요).
   origin 의 입력 봉인 = 스냅숏 것 · 회수 폴더가 아직 없음 · `~/work/wt_fetch<번호>` 와 로컬 회수 ref 가 아직 없음 (있으면 지우지 않고 멈춤).
   색인에는 '작업 폴더에 없음' 표시 (`--skip-worktree`) 를 달아요 (색인 목록을 임시 파일로 다 받은 뒤에). ibb 저장소는 파일 내용을 다 갖고 있지 않은 부분 사본 (`--filter=blob:none`) 이라, 표시가 없으면 ⑥ 의 커밋이 다른 세션 파일의 내용까지 내려받아요 (12-22 옛 블록 첫 회수에서 816 MB). 커밋 내용은 같아요.
5. **⑤ 증명 · 기록 · 글자 그대로 검사**
   - 덧붙이는 파일: `redaction_proof.txt` (가림이 바꾼 출력의 결속만 · 아래 꼴) · `sacct_<번호>.txt` (못 읽으면 빼고 계속) · `collect_<번호>.txt` (기록) · `RAW_SHA256SUMS` (줄 수 = 파일 수).
   - 글자 그대로 검사 (계약 1) — 내용과 파일 이름에서 홈 경로 별칭 (어디든) · 계정 · 호스트 이름 (긴 이름과 첫 마디 · 대소문자 무시 · 앞뒤가 영문자 · 숫자가 아니면 — `_` 도 경계) · IPv4 (0–255 네 토막) · IPv6 꼴이 있으면 멈춰요. 서식은 안 풀고 주소를 조회하지도 않아요.
     예외는 하나예요: 봉인된 단계의 `.out` 맨 앞 `Program PWSCF v.<판>` 이 확인한 빌드 판 (`7.4.1`) 과 똑같을 때.
   - 마지막에 잡 폴더가 스냅숏과 이름 · 바이트까지 같은지 다시 봐요 (회수 중에 바뀌었으면 멈춤).
6. **⑥ 커밋 → 마지막 문 → 로컬 회수 ref** — 커밋을 만들고 (작성자 `ibb <ibb@localhost>` · 서명 없이 — 기계에 서명 설정이 켜져 있어도 안 막혀요) 부모 하나 · 메시지 · 파일 집합 · blob = 가린 사본 바이트를 다시 대조해요.
   이어서 **마지막 문** (`GV` — push 블록과 바이트까지 같은 글) 이 그 커밋을 읽어 정한 파일 이름 · 정한 글자 · JSON 꼴 · `RAW_SHA256SUMS` = 파일 다 를 봐요. 걸리면 그 화면을 찍고 멈춰요 — 로컬 ref 를 안 만들고 임시 worktree 도 지워서, 고친 뒤 다시 회수할 수 있어요.
   통과하면 `refs/gbrlx/collect/<이름>_<번호>` 를 없을 때만 만들어요.
7. **⑦ 요약** — 커밋 · 파일 수 · **내용 지문** (`git ls-tree -r --full-tree <커밋> -- <회수 폴더> | sha256sum` 의 64 자) · `push 블록 셋째 줄` 을 찍고 임시 worktree 를 지워요. push 는 안 해요.

**push 블록**

1. **① 로컬 커밋 대조** — 내용 지문 = D · 보통 파일만 · 부모 하나 · 회수 폴더만 더함 · 메시지 · 작성자.
2. **② 마지막 문 · 글자 그대로 검사 · 로그 다 보기** — 같은 마지막 문을 다시 보고 (옛 회수 블록이 만든 커밋에는 없던 검사예요), 그 커밋의 파일을 임시 폴더로 하나씩 꺼내 회수 ⑤ 와 바이트까지 같은 글자 그대로 검사를 이름과 내용에 돌려요.
   걸리면 로그를 보여 주지 않고 `파일:줄` 만 찍고 멈춰요 (이름에 걸리면 `(파일 이름)`). 통과하면 자유 형식 로그를 그 커밋에서 바로 · 자르지 않고 · `파일:줄` 을 달아 다 찍어요.
   다 찍혔을 때만 여덟 글자 (보여 준 글의 sha256 앞 여덟 자) 를 물어요. 빈 줄은 넘기고, 다른 글자 · 입력 끝이면 멈춰요.
3. **③ origin 끝** — 회수 ④ 와 같은 방법으로 받아요. 그 끝이 회수 커밋의 부모를 품고 · 입력 봉인이 회수본과 같고 · 회수 폴더가 아직 없어야 해요. 끝이 부모 그대로면 그 커밋을, 움직였으면 새 끝 위에 같은 회수 폴더로 커밋 하나를 다시 만들어 (D 와 대조한 파일 목록을 색인에 그대로 넣어요 — 다른 세션 파일의 내용은 안 받아요) 같은 대조를 거쳐 보내요.
4. **④ 보내는 곳 → push → 다시 읽기** — `git remote get-url --all origin` 과 `--push --all` 이 저마다 성공하고 한 줄이고 우리 GitHub 저장소여야 해요 (`https://` · `ssh://` · `git@` 꼴 · 끝의 `.git` 은 있어도 없어도).
   그다음 그 SHA 하나만 · 원격 가지가 방금 본 그 끝일 때만 (`--force-with-lease=<가지>:<본 끝>`) · 태그 없이 보내요. 보낸 뒤 `ls-remote` 로 원격 끝을 다시 읽어 보낸 SHA 와 같을 때만 로컬 회수 ref 를 지워요.
   인증을 물을 수 있어서 push 와 그 뒤 확인이 블록의 마지막 줄 하나에 이어져 있어요.

`GV` 글은 임시 파일로 옮겨 `python3 -I` 로 불러요 (`gv()` — 두 블록 같은 줄). `python3 -c "$GV"` 로 바로 부르면 python 3.6 이 `LC_ALL=C` 에서 한글을 못 읽어 멈추기 때문이에요.
글자 그대로 검사 글은 회수 블록의 `rd.py` 와 push 블록의 `lc.py` 가 앞부분 (`# ── 공통 끝` 줄까지) 을 바이트까지 같이 써요 — 한쪽만 고치면 시험이 빨개져요.
그 안의 IPv6 찾기 글 (`v6` 부터 `v6_at` 까지) 은 θ 문서의 두 블록까지 네 곳이 같은 글이에요.

`redaction_proof.txt` 꼴 (판독이 읽는 꼴 · `tools/wad/gb_relax_parent_proofs.py` 의 `read_redaction`):

```text
SCHEMA=gb_relax redaction-proof v1
JOB=<잡 번호> <이름>
BOUND <단계>.receipt OUT_SHA256 <단계>.out raw=<가리기 전 sha256> red=<가린 뒤 sha256>
BOUND <단계>.postcheck OUT_SHA256 <단계>.out raw=<…> red=<…>
```

- `raw` 는 그 영수증 · 사후 검사에 이미 적힌 `OUT_SHA256` 과 같은 값이에요 (새로 드러나는 값이 아니에요). `red` 는 회수 폴더 `.out` 의 sha256 이에요.
- 판독은 `raw = 영수증 값` · `red = 저장소 파일` · `RAW_SHA256SUMS` 전수 통과 (증명도 그 목록 안) 일 때만 받아요.
- 가림이 바꾼 출력만 줄이 있어요. 홈 경로를 찍기 전에 죽은 단계처럼 안 바뀐 출력은 판독이 `OUT_SHA256` 직접 일치로 받아요 (바뀐 출력이 없으면 증명 파일도 없어요).

## 성공하면 화면

시험 잡 (가짜 홈) 화면이에요. 긴 `==` 머리 줄은 줄였어요.

회수 블록:

```text
== ① 잡 gbrlx111 <번호> 끝남 · …
  ✓ 큐에 없음 · 스냅숏 파일 25 개 (홈 경로 가린 파일 4 개) · done RC=0 · STOPPED 없음 · 봉인 42f4aa1e… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음
== ② 요약 — …
  오염 표지 없음
  ✓ 출력 PP 줄 16 개 다 이 잡의 pseudo_local (…)
== ③ 가리기 전 결속 — …
  ✓ 결속 4 개 (영수증 4 · 사후 검사 0) — 다 스냅숏 파일과 같다 · 결속 목록 = 스냅숏 · 가린 사본 목록 (일대일)
== ④ 새 worktree ~/work/wt_fetch<번호> · …
  판 <짧은 SHA> <origin 끝 커밋 제목>
== ⑤ 가린 회수 증명 … 글자 그대로 검사 …
  뺀 것 (d = 폴더): pseudo_local(d)
  ✓ 파일 25 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · … · 글자 그대로 검사 0 곳 · RAW_SHA256SUMS 통과 · 잡 폴더 = 스냅숏 · pseudo_local ok
== ⑥ 커밋 … → 마지막 문 … → 이 저장소 로컬 ref … 에 둠 — push 안 함
  커밋 <짧은 SHA> DEM 03 stage 2: <번호> gbrlx111 job folder raw (RC=0, home path redacted, redaction proof 4)
  ✓ 보낼 커밋 = 대조한 커밋 (받은 판 <12 자> + 커밋 하나 · 메시지 · 작성자 · 파일 29 개 · blob = 가린 사본)
  ✓ 마지막 문 통과 (정한 파일 이름 · 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다)
== ⑦ 회수 요약 — push 안 함 · 다음은 push 블록 …
  커밋 <40 자> · 로컬 ref refs/gbrlx/collect/gbrlx111_<번호>
  회수 폴더 db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx111_<번호> · 파일 29 개 · 합 <바이트> B
  내용 지문 (git ls-tree -r --full-tree <커밋> -- <회수 폴더> | sha256sum) <64 자>
  push 블록 셋째 줄: N=gbrlx111; J=<번호>; D=<64 자>
✅ 회수 커밋 끝 (push 안 함 · 임시 worktree 지움) — 이 세션에 '회수 커밋 끝 gbrlx111 <번호> D=<64 자>' 라고 알려 주세요
```

push 블록:

```text
== ① 이름 · 번호 · 내용 지문 꼴 → 로컬 회수 커밋 …
  ✓ 로컬 회수 커밋 <12 자> (부모 <12 자>) · 내용 지문 = D · 파일 29 개 · 메시지 · 작성자 = ibb
== ② 정한 파일 이름 · 정한 글자 · … → 글자 그대로 검사 (…) → 자유 형식 로그 (.log · .txt · .err) 를 다 보여 줌 — …
== 01_rigid_d08p00.err (0 줄)
…
== chain.log (8 줄)
chain.log:1  [<시각>] 시작 01_rigid_d08p00 (gpumem 줄 0)
…
== 안 보인 파일 17 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): 01_rigid_d08p00.in 01_rigid_d08p00.out …
── 위 로그를 읽어 주세요. … 없으면 여덟 글자 <여덟 자> 를 치고 Enter, 있으면 그냥 다른 글자를 치고 이 세션에 '로그 이상 <파일:줄>' 만 알려 주세요
== ③ origin claude/friendly-meitner-lldvar 끝 …
  origin 끝 = 회수 커밋의 부모 (<12 자>) — 그 커밋 그대로          ← 또는 'origin 이 움직였다 (<옛> → <새>) — 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 (<12 자>)'
  ✓ 보낼 커밋 <12 자> = origin 끝 <12 자> + 회수 폴더 (내용 지문 D · 파일 29 개) · 메시지 · 작성자 = ibb
== ④ 보내는 곳 = 우리 GitHub 저장소 하나 (…) → push — 그 SHA 만 (…) → 원격 끝을 다시 읽어 …
✅ 회수 push 끝 (<40 자> · 원격 끝 = 보낸 SHA · 로컬 회수 ref 지움) — 이 세션에 '회수 끝 gbrlx111 <번호>' 라고 알려 주세요
```

**멈추면** `⛔ …` 한 줄 (까닭) 과 `⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 …` 가 나와요. 그 두 줄을 이 세션에 붙여 주세요. push 까지 간 뒤의 `⚠` 줄은 멈춘 것이 아니에요 (아래 표 끝의 둘). 자주 볼 만한 것만 적으면:

| 찍히는 줄 | 뜻 · 할 일 |
|---|---|
| `⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 …` (두 블록 · `==` 줄보다 먼저) | 읽기 전용으로 묶인 변수가 있거나 git 이 안 돌아요 (기계의 git 설정 파일이 깨진 꼴). 아무것도 안 했어요. 새 셸에서 다시 붙이고, 또 나오면 화면을 붙여 주세요. |
| `⛔ 홈 경로가 남았다` · `계정 이름이 남았다` · `호스트 이름이 남았다` · `IP 주소 꼴이 있다` ` (파일:줄 …)` (회수 ⑤) | 글자 그대로 검사에 걸림. 커밋 전이라 원격 · 로컬 ref 는 그대로예요. 자리만 찍고 내용은 안 찍으니 그 줄째 붙여 주세요. |
| `⛔ 회수 폴더가 정한 꼴 밖이다 (N 곳) …` (회수 ⑥ · push ②) | 정한 이름 · 글자 · JSON · 목록 밖. `파일:줄 — 정한 글자 밖 U+…` 꼴로 자리만 찍어요. 화면째 붙여 주세요. |
| `⛔ 뺀 것 … 목록을 못 읽었다` · `큰 파일 목록을 못 읽었다` (회수 ①) · `새 worktree 의 색인 목록을 못 읽었다` (회수 ④) | 목록을 내는 명령이 실패함. 아무것도 안 만들었거나 임시 worktree 만 남아요. 화면째 붙여 주세요. |
| `⛔ 글자 그대로 검사를 통과 못 했다 …` (push ② · 바로 위에 `파일:줄`) | 보낼 파일의 이름이나 내용에 홈 경로 · 계정 · 호스트 · 주소가 있음. 로그도 안 보여 줬고 아무것도 안 보냈어요. `파일:줄` 만 알려 주세요. |
| `⛔ 글자 그대로 검사에 쓸 것을 못 읽었다: 계정 · 호스트 · passwd · HOME` (push ②) | 무엇을 찾을지 몰라서 멈춤. 화면째 붙여 주세요. |
| `⛔ 로그를 끝까지 못 보여 줬다 …` (push ②) | 화면 출력이 끊김. 여덟 글자를 안 냈어요. 다시 붙이면 처음부터 보여 줘요. |
| `⛔ 확인 글자가 아니다 — push 안 함` (push ②) | 다른 글자를 쳤거나 입력이 끝남. 로컬 회수 커밋은 그대로라 다시 붙이면 돼요. |
| `… 를 품지 않는다` · `… 입력 봉인 … 이 회수본과 다르다` · `… 가 origin 에 이미 있다` (push ③) | origin 쪽이 회수 때와 달라짐. 보내지 않아요. 이 세션에 붙여 주세요. |
| `⛔ 보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다 …` (push ④) | `origin` 의 받는 주소나 보내는 주소가 우리 저장소가 아니거나 여럿임 (SSH 설정의 별칭으로 적은 주소도 여기서 멈춰요). 주소는 안 찍어요. 화면째 붙여 주세요. |
| `stale info` 로 거절된 push (push ④) | 그새 원격이 움직임. 같은 블록을 다시 붙이면 새 끝 위에 다시 만들어요 (여덟 글자도 다시 물어요). |
| `⛔ 이 세션 ref 정리 실패 — <이름> 가 남았다 …` | 받은 SHA 가 원격과 다르거나 그사이 옮겨진 ref 라 일부러 안 지웠어요. 그 줄도 붙여 주세요. |
| `⚠ push 는 받아들여졌다 … 원격 끝을 다시 읽어 확인하지는 못했다` (push ④) | 보냈는데 원격 끝이 안 읽히거나 보낸 SHA 와 다름 (그새 다른 커밋이 얹혀도 이래요). 로컬 회수 ref 는 남겨 뒀어요. 다시 붙이지 말고 화면을 붙여 주세요. |
| `⚠ 로컬 회수 ref … 만 못 지웠다` (push ④ · `✅` 다음 줄) | push 는 확인까지 끝났고 정리만 남음. 다시 붙이지 않아요. 남은 ref 는 이 세션에서 처리해요. |

회수 블록이 ④ 뒤에 멈추면 `~/work/wt_fetch<번호>` 가 남을 수 있어요 (마지막 문에서 멈춘 때만 스스로 지워요). 다음 회수는 그 자리를 보고 멈추니, 지우는 줄은 이 세션에서 받아요.

## 회수 뒤 (클라우드)

- `python3 tools/wad/gb_relax_parent_proofs.py redaction --dir <회수 폴더>` — 영수증 · 사후 검사마다 '직접 일치 · 가림 증명 · 거부' 를 찍어요 (끝 코드 0 = 다 받음 · 2 = 거부가 있음 · 3 = 볼 것이 0 개라 판정이 아님).
- 그다음 판독 (`read --relax` · 필요하면 `prepare --rerun`) 은 평소대로예요. 증명 파일이 없거나 틀리면 오늘과 같은 `OUT_SHA256 불일치` 로 거부해요.

## 못 하는 것

**글 검사 쪽** (계약 4 와 같이 봐요)
- 서식으로 쪼갠 주소 · 이름 (HTML 태그 · 마크다운 강조 · 링크 · 문자 참조) 은 안 잡아요. 회수 파일을 서식으로 그리는 곳이 없어서예요. 회수 파일의 줄을 마크다운 문서에 옮길 때는 옮기는 쪽이 봐요.
- 정한 글자 안에 위첨자 · 아래첨자 · 동그라미 숫자가 있어요 (우리 프로그램이 써요). 그 글자로 쓴 주소 (`192.0.2.①` 꼴) 는 도구가 못 잡아요 — 로그에 있으면 사람 눈에는 보여요.
- 도구가 아는 이름은 블록을 돌린 기계의 홈 경로 · 계정 · 호스트 이름뿐이에요. 다른 사람 · 다른 기계 이름은 사람이 로그를 읽을 때만 걸리고, 이름만 찍는 파일 (`.out` · `.in` · 영수증 · 표 · JSON) 안의 그런 이름은 아무도 안 봐요.
- 계산 노드 이름 (`node.txt` 첫 줄) 은 로그인 노드의 호스트 이름과 달라서 그대로 올라가요 (공개 예외 · 사용자 12-17 ③). push 전 화면에는 보여요.
- 주소는 꼴만 봐요 — 주소처럼 생긴 네 토막 판 번호도 멈춰요. `-` · `_` 로 이은 네 토막 호스트 이름은 주소로 안 봐요.
- IPv6 에서 못 보는 꼴이 둘 있어요. ① 콜론 둘 양쪽 낱말이 다 숫자로 시작하지 않고 왼쪽 낱말의 중간부터 주소인 것 (`xfe80::abcd`) — C++ 이름 (`std::add`) 과 글자로는 안 갈려요. 어느 한쪽 낱말이 숫자로 시작하면 멈춰요 (`addrfe80::7` · `node1.2001::7`).
  ② 끝 넷째 마디까지 다 적은 IPv4 를 품은 IPv6 (줄이지 않은 꼴) 뒤에 숫자가 더 붙은 것.
  반대로 C++ 이름이라도 콜론 양쪽이 16 진 글자로만 이어지면 (`mod_a::face` · `dead::beef` · `a::b::`) 멈춰요 — 안전 쪽 오탐이에요 (ibb 실물 `.out` · `.err` 와 저장소의 옛 로그에는 그런 줄이 없었어요).
- 여덟 글자는 '다 찍었다' 는 표시예요. 정말 읽었는지는 도구가 몰라요. 로그가 터미널이 되감을 수 있는 줄 수보다 길면 앞줄이 화면에서 사라지니, 그때는 치지 말고 이 세션에 알려 주세요 (파일별로 나눠 보는 줄을 드려요).

**파일 이름 · 자리**
- 이름 규칙 (`NMR`) 은 현행 실행기 · EXIT 도우미 · 회수 블록이 쓰는 이름만 받아요. 손으로 둔 파일 (`notes(1).log` · 점이 둘인 `a.b.txt`) 이나 실행기가 쓰다 만 임시 영수증 (`<단계>.receipt.tmp.<번호>`) 이 잡 폴더에 있으면 ⑥ 에서 멈춰요 — 지우지 말고 이 세션에 붙여 주세요.
- 가림 별칭은 같은 실제 폴더로 풀리는 것만이에요. 같은 폴더의 다른 마운트 이름으로 찍힌 경로는 안 가려지고, 계정 이름이 들어 있으면 ⑤ 에서, PP 줄이면 ② 에서 멈춰요.

**증거의 세기**
- ③ 은 '영수증 = 지금 파일' 만 봐요. 영수증을 정말 실행기가 썼는지, 실행 중에 `pseudo_local` 이 바뀌었다 돌아왔는지는 못 가려요 (실행기 사후 검사 몫). `PP_LOCAL=` 은 회수 시각의 참고 기록이에요.
- PP 신원은 경로 · 파일 이름 · 목록만 봐요. UPF 내용은 영수증 `PP_SHA256` 몫이에요.
- 가림이 홈 경로 바꾸기뿐이었는지는 회수 폴더에서 다시 못 봐요 (원본은 ibb 에만 있어요). 증명은 서명이 아니라서, 저장소에서 회수 폴더와 `RAW_SHA256SUMS` 를 같이 고치면 못 막아요 (커밋 이력 검토 몫).
- 내용 지문은 회수 폴더의 이름 · 꼴 · blob 만 묶어요. 메시지 · 작성자 · 폴더 밖 변경은 push 블록 ① 이 따로 봐요.

**환경**
- 확인한 QE 판 (`7.4.1`) 은 블록에 박은 값이에요. 세 토막이라 지금은 그 예외가 실제로 빼는 것이 없어요. 판이 바뀌면 블록을 새로 내요.
- 셸을 강제로 끊으면 `refs/gbfetch/…` 가 남을 수 있어요 (`git -C ~/work/Yonghoon-DEM-DFT for-each-ref refs/gbfetch/` 로 본 뒤 지워요).
- 주소를 바꾸는 git 설정 (`pushurl` · `insteadOf` · `pushInsteadOf`) 은 git 이 실제로 쓸 주소로 풀어서 봐요. 그 아래는 못 봐요 — SSH 설정의 `HostName`, 전송 방법을 바꾸는 git 설정 (`core.sshCommand` · `remote.origin.vcs`), `/etc/hosts`, 프록시, git 훅, 서버가 받은 뒤의 일.
- 보내는 주소의 꼴은 좁게 받아요. 우리 저장소라도 SSH 설정의 별칭, 포트를 적은 `https://` 주소, `http://` 는 멈춰요 (안전 쪽 오탐).
- 다시 읽기는 push 바로 뒤의 한 번이에요. 그 뒤에 원격 가지가 다시 쓰이는 것은 못 봐요.
- 진짜 ibb 의 Slurm 출력 꼴 · 인증 · git · `python3` 판은 가짜 홈 시험이 못 봐요. 12-22 에 옛 회수 블록은 ibb 에서 끝까지 돌았고 GV 회신 고침 판은 12-23 에 111 (push) 과 010r1 (회수 · push) 에 끝까지 돌았어요. 12-23 저녁에 더한 010r2 갈래만 아직이에요 (여기서 본 `python3` 판은 아래 '시험' · git 은 2.43 만).

## 시험

- **`tools/wad/test_stage2_fetch_block_v2.sh`** — 두 블록을 이 문서의 울타리에서 그대로 읽어 가짜 홈에서 돌려요. 잡 폴더는 **실제 현행 실행기** (가짜 pw.x · 가짜 UPF) 로 만들어서, 실행기의 영수증 꼴이 바뀌면 시험이 빨개져요.
  진짜 계정 · 호스트 · passwd 는 가짜 명령으로 바꿔 둬요 (시험을 돌리는 기계 이름과 안 섞이게).
  양성 칸은 회수 (push 0 번) → push 블록에 입력 없음 (push 0 번) → 여덟 글자 (push 1 번 · origin 의 회수 폴더 내용 지문 = D) 까지 봐요. 음성 칸은 멈춘 자리 · push 0 번 · 로컬 ref · 원격 바이트가 그대로인지까지 봐요.
  - 보는 것: 글자 그대로 검사 · PP 신원 · 결속 · 스냅숏 바꿔치기 · 부른 셸 옵션과 `GIT_*` · 커밋 훅 · 세션 ref 가로채기 · 마지막 문 (두 블록) · 여덟 글자 (틀림 · 빈 줄 · 입력 끝) · 부모를 안 품는 끝 · 봉인 다름 · push 직전 움직인 원격 · 옛 블록 커밋.
  - GV 회신 칸 (`gv20` 부터 · `gvurl`): 보내는 곳 (보내는 주소만 다름 · 둘 · 받는 주소 두 줄 · 조회 실패 · `insteadOf` · `pushInsteadOf` · 우리 것처럼 보이는 주소) · 보낸 뒤 원격이 움직임 · 안 읽힘 · ref 정리 실패 ·
    화면에 안 보이는 파일과 파일 이름에 든 가짜 주소 · 홈 경로 · 계정 · 호스트 · 이름을 못 읽음 · 로그가 0 줄 · 1 줄 뒤 끊김 · 목록 실패 다섯. 앞 판 블록에 돌리면 새 음성 칸이 다 빨개요 (`S2_FETCH_DOC=<앞 판 문서>`).
    가짜 git 은 `remote get-url` 이 찍는 시험용 원격 경로만 우리 GitHub 주소로 바꿔 줘요 — 블록 글은 그대로예요.
  - agy (⚑보조) 회신 칸 (`gv30` 부터): 앞뒤에 글자가 붙은 IPv6 (회수의 `.err` · push 의 안 보이는 `.out` · `.json` · C++ 이름은 지나감) · 물려받은 git 설정 셋 · 깨진 설정 파일 · 같은 키 두 번 · 글 하나뿐인 JSON · 쓰지 않는 이름 ·
    셸의 `USER` 가 진짜 계정과 다름 · 서명 설정이 켜진 기계 · 여러 줄 `J` · `EXP` · `D`. `gv30` · `gv30b` 는 두 블록의 주소 찾기 글만 꺼내 목록 (걸릴 것 · 지나갈 것) 을 한 번에 봐요.
    Codex 고침까지만 든 판 (회수 `eec89d835199ad2a` · push `c19a17a5a0f83ffd`) 에 돌리면 새 음성 칸은 `gv32d` (보내는 곳 확인) · `gv34b` (`USER` 이름도 찾기) 둘만 초록이고 — 그 판에도 있던 검사예요 — 나머지는 다 빨개요.
  - 지금 수: 구조 검사 27 + 칸 302 개의 검사 533 = **시험 560** (3.13 에서 560/560 · 블록 안 `python3` 를 진짜 3.6.15 · `LC_ALL=C` 로 바꿔도 560/560 · 12-23 저녁).
    변이는 388 (회수 블록 284 · push 블록 104). 376 은 앞 판에서 전수로 돌려 다 빨강이었고, 12-23 저녁에는 새로 쓴 12 와 글이 바뀐 옛 1 만 다시 돌려 13/13 빨강이에요.
    전수로 안 간 까닭: 바꾼 것은 `gbrlx010r2` 일 때만 타는 갈래라 다른 잡 이름의 길은 글이 그대로예요 (다른 변이 375 의 글이 새 판에 다 그대로 있는 것도 봤어요). 앞 판은 3.11 · 3.12 로도 548/548 이었어요 — 새 판은 그 둘로는 안 돌렸어요 (`S2_PY` · `S2_LC`).
  - 010r2 칸 (`r200`–`r208`): 새 입력은 ibb 에서 쓴 그 함수 (`gb_relax_rerun2.prepare`) 로 만들고 실제 실행기로 돌린 잡을 회수 → push 까지 봐요. 회수한 폴더를 판독기가 받는지도 봐요.
    음성: 새 입력 폴더 없음 · 봉인 다름 · 입력 파일이 저장소의 r1 회수본에서 다시 만든 것과 다름 (봉인 · 영수증까지 다시 맞춘 꼴) · 이어받기 기록 (`STATE.txt`) 없음 · 다른 입력의 것 · 링크 · 잡 폴더에 이미 있음 · push 쪽 입력 줄 다름.
  - `--mutate` = 블록의 검사를 한 줄씩 끄고 빨개지는지. `ONLY="c01 gv05"` · `VERBOSE=1` · `KEEP=1` 로 나눠 돌려요.
  - 구조 시험이 두 블록의 `GV` · `NMR`/`VWR` · `gv()` 가 바이트까지 같은지, 실행기 · 런타임 lib 가 찍는 글자가 다 `SYM` 안인지도 봐요 — 실행기에 새 기호를 쓰면 여기서 빨개져요.
  - 옛 블록으로 만든 로컬 커밋을 새 push 블록에 넣는 칸 (`gv04` · `gv12` · `pc02`) 은 커밋 39c993af3 이 있는 저장소에서만 돌아요 (얕은 clone 에서는 안 돼요). `gv25` 는 회수 때 통과한 실물 402147 의 진짜 QE 머리 줄이 push 쪽 검사도 통과하는지 봐요.
  - 부분 사본 저장소 칸 둘 (`pc01` 새 회수 → 움직인 origin · `pc02` 옛 회수 커밋 → 앞선 friendly) 은 두 블록이 다른 세션 파일의 내용을 안 받아 오는지도 봐요 (로컬에 없는 파일 내용 수가 그대로).
  - 시험 밖에서 본 것: 마지막 문을 ibb 에서 온 실물 회수본 (402147 · 회수 커밋 `0be078d00` 의 파일 20 개 · 진짜 QE 출력과 노드 기록) 에 돌려도 통과해요. 두 블록을 대화형 셸에 붙여 본 것 (줄마다 · 괄호 붙여넣기 · 여덟 글자 맞음 · 틀림) 도 설명대로 돌았어요.
  - '계약: 안 잡음' 칸이 둘 있어요 (`n77` 태그로 쪼갠 IPv4 · `n83e` 강조로 쪼갠 IPv4) — 계약 4 가 바뀌면 이 칸부터 고쳐요.
- **`tools/wad/test_gbrlx010_rerun_e2e.sh`** — 이 블록으로 회수한 폴더를 판독 (`read --relax`) · 다시 돌리기 (`prepare --rerun`) 까지 이어 봐요. 79/79.
- 보존 블록 시험 `tools/wad/test_gbrlx111_preserve_block.sh` 는 다른 문서 (잡 폴더를 ibb 안에 묶어 두는 블록) 를 봐요. push 가 없어서 이번에 안 바뀌었어요. 16/16.
- 블록 지문 (`bash` 울타리 글의 sha256 앞 16): 회수 `1d7ce73a0473f8a7` · push `b6c62e7e399c46e0` (12-23 저녁 · 010r2 더함). 12-23 에 111 과 010r1 에 쓴 앞 판은 회수 `9d7cc7e9c4df30de` · push `78c4a5c14fc4cda2`, 리뷰 GV 가 본 판은 회수 `31e07e2d44790a0e` · push `f8f44d03466603b7` 이에요 (새로 붙이지 않아요).

## 블록

```bash
set +H
# 검사용 · run 아님 — 현행 실행기 2 단계 잡 (gbrlx111 · gbrlx110 · gbrlx010r1 · gbrlx010r2) 이 끝난 뒤 잡 폴더를 한 번만 복사 (임시 스냅숏) → 그 사본으로 봉인 · 영수증 결속 · PP · 홈 경로 가림 + 가린 회수 증명 · 글자 그대로 검사 → 새 worktree (파일은 안 풂) 에서 claude/friendly-meitner-lldvar 위 커밋 → 마지막 문 (push 블록과 같은 글 — 정한 파일 이름 · 글자) → 이 저장소 로컬 ref 에 둠 — push 안 함 (로그 보기 · 확인 · push 는 push 블록) · 잡 폴더 · ~/work/wt_gbsep 는 읽기만
N=FILL_JOB_NAME; J=FILL_JOBID
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; JD=$HOME/work/ibb_jobs/${N}_$J; W=$HOME/work/wt_fetch$J; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; RT=de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53; CAP=52428800; CR=refs/gbrlx/collect/${N}_$J
R2I='3640e3a6ac9bc9675889a1611fbedd5194b136da1eff2153374636a3eeb17ad1  02_open_relax_r2.in'; R2D=$HOME/work/ibb_jobs/input_gbrlx010r2; R2S=$HOME/work/ibb_jobs/state_gbrlx010r2/STATE.txt   # 010r2 만 — 입력 줄 (저장소의 r1 회수본에서 다시 만든 지문) · 새 입력 폴더 · 이어받기 기록
NMR='(?:[0-9]{2}_[A-Za-z0-9_.-]+\.(?:in|tainted|(?:out|err|receipt|postcheck)(?:\.incomplete_[0-9]{8}_[0-9]{6})?)|[A-Za-z0-9_][A-Za-z0-9_-]*\.(?:txt|log|tainted)|manifest\.json|gpumem\.csv|SHA256SUMS|PSEUDO_SHA256|RAW_SHA256SUMS)'; VWR='[^/]*\.(?:txt|log|err|tainted)(?:\.incomplete_[0-9]{8}_[0-9]{6})?'
GV='# 회수 폴더 마지막 문 · 보기 (GV · 두 push 블록 같은 글 · 사용자 12-22) — <저장소> <커밋> <회수 폴더> <파일 이름 규칙> <보일 이름 규칙> : 그 커밋의 파일을 읽어 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 를 보고, 자유 형식 로그를 통째로 찍는다 (0 다 찍음 · 1 멈춤 · 2 오류)
import hashlib, json, re, subprocess, sys
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return ["U+%04X" % ord(c) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]
def nan(x):
    raise ValueError(x)
def one(kv):
    d = dict(kv)
    if len(d) != len(kv):
        raise ValueError(kv)
    return d
def main(repo, com, d, nm, vw):
    def git(*a):
        return subprocess.run(("git", "-C", repo) + a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    bad, out, hid, has, raw = [], [], [], {}, None
    for e in git("ls-tree", "-r", "-z", "--full-tree", com, "--", d).split(b"\0"):
        if not e:
            continue
        m, _, p = e.partition(b"\t")
        m, n = m.split(b" "), p.decode("utf-8", "backslashreplace")[len(d) + 1:]
        if m[:2] != [b"100644", b"blob"] or not re.fullmatch(nm, n):
            bad.append("%s — 정한 파일 이름 · 꼴이 아니다" % ascii(n)); continue
        b = git("cat-file", "blob", m[2].decode())
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError as x:
            bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue
        ls = t.split("\n")
        if ls[-1] == "":
            ls.pop()
        if n == "RAW_SHA256SUMS":
            raw = ls
        else:
            has[n] = hashlib.sha256(b).hexdigest()
        bad += ["%s:%d — 정한 글자 밖 %s" % (n, k, " ".join(odd(l))) for k, l in enumerate(ls, 1) if odd(l)]
        if n.endswith(".json"):
            try:
                if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):
                    raise ValueError(n)
            except ValueError:
                bad.append("%s — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" % n)
        if re.fullmatch(vw, n):
            out.append("== %s (%d 줄)" % (n, len(ls)))
            out += ["%s:%d  %s" % (n, k, l.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, l in enumerate(ls, 1)]
        else:
            hid.append(n)
    if raw is None or sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items()):
        bad.append("RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)")
    if not out:
        bad.append("보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다")
    if bad:
        print("⛔ 회수 폴더가 정한 꼴 밖이다 (%d 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" % len(bad))
        print("\n".join("  " + x for x in bad[:40]) + ("\n  … +%d" % (len(bad) - 40) if len(bad) > 40 else ""))
        return 1
    print("\n".join(out))
    print("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
    return 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 마지막 문 오류 (%s) — push 안 함" % type(e).__name__); sys.exit(2)'
{ ( set +f +C && IFS=$' \t\n' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } \
 && case $N in gbrlx111) I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45; EXP=42f4aa1e56ef222b345bfd722c134055554ad23b773718bbd98621d7d7f1f4c2;; gbrlx110) I=db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47; EXP=8a90c7170420e9c811849c350144acf2e34e7b9fbc27b61069a05cb27f867ac5;; gbrlx010r1) I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1; EXP=035ad11242b22c899ec6e319ca334e3b6ede6a2359d1aa3ff492663605aa0835;; gbrlx010r2) I=ibb; EXP=$(sha256sum 2>/dev/null < "$R2D/SHA256SUMS") && EXP=${EXP%% *} || EXP=;; *) I=; EXP=;; esac \
 && FR= && FS= && FOK= && TMP=$(mktemp -d) && trap 'rm -rf "$TMP"; [ -n "$FR" ] && Y=$(git -C "$MAIN" rev-parse --verify -q "$FR" 2>/dev/null) && if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then echo "  ✓ 이 세션 ref 지움 ($FR · 받은 ${FS:0:12} = 원격 가지 · 그대로였다)"; else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다 (받은 ${FS:-?} · 원격 가지 ${RS:-못 읽음} · 지금 $Y · 받은 SHA 가 원격 가지 (ls-remote) 와 같고 ref 가 그대로일 때만 지운다 · 이 세션에 붙여 주세요)"; fi' EXIT && h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '%s' "$x"; } \
 && gv() { printf '%s\n' "$GV" > "$TMP/gv.py" && python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))' "$TMP/gv.py" "$MAIN" "$1" "$DST" "$NMR" "$VWR" > "$TMP/view"; } \
 && S=$TMP/s && G=$TMP/g && mkdir "$S" "$G" && { U=$(id -un 2>/dev/null) || U=${USER:-}; UN=$U; [ "${USER:-$U}" = "$U" ] || UN="$U $USER"; } && HN=$(hostname 2>/dev/null || uname -n 2>/dev/null || true) && PH=$(getent passwd "$U" 2>/dev/null | cut -d: -f6) \
 && cat > "$TMP/rd.py" <<'PY' &&
import bisect, hashlib, ipaddress, os, re, subprocess, sys
QE_V = b"7.4.1"   # 확인한 QE 빌드 판 (실행기 기본 PW = ~/apps/qe-7.4.1-gpu · 402147 실물 머리 줄 'v.7.4.1') — 판이 바뀌면 블록을 새로 낸다
HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ")   # QE 머리 줄 — 파일 맨 앞 (빈 줄만 앞에) 하나
def steps(g):  # 이 잡의 단계 출력 이름 — 봉인한 SHA256SUMS (① 이 sha256sum -c · 봉인 sha256 으로 확인 · 가림이 못 바꾼다) 의 'NN_<이름>.in' 줄 → 'NN_<이름>.out' (잡 폴더 파일 목록이 아니다)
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
def ver_spans(n, b, st):  # 주소 검사에서 뺄 단 하나의 자리 — 이 잡 단계 출력 (st) 맨 앞 머리 줄의 판 = 확인한 빌드 판 (QE_V) 과 글자까지 같을 때만
    m = HEAD.match(b) if n in st else None
    return [m.span("v")] if m and m.group("v") == QE_V else []
def shown(n):  # 화면에 찍는 파일 이름 — ASCII · 한글 음절 밖 글자 (제어 글자 · 못 푼 바이트 …) 는 '?'
    return re.sub("[^ -~\uac00-\ud7a3]", "?", n)
# ── IPv6 꼴 찾기 — 두 회수 블록 · 두 push 블록이 바이트까지 같은 글 (agy GV P1-1 · P2-2) · 바이트를 받아 토막마다 처음 걸린 자리를 준다
# 16 진 · 콜론 · 점 토막을 콜론 · 점에서 다 자르고, 넷보다 긴 16 진 마디는 앞 넷 · 뒤 넷에서도 잘라 (글이 바로 붙은 주소) 그 조각을 ipaddress 로 본다 (조각은 45 자 안 — IPv6 글의 최대).
# 빼는 것 둘 — `::` 하나뿐인 것 · 콜론이 꼭 둘인 C++ · Fortran 이름 토막 (cpp)
HX, G5, AN, AW, N0 = (re.compile(x) for x in (rb"[0-9A-Fa-f:.]+", rb"[0-9A-Fa-f]{5,}", rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"))
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def cpp(b, i, j, k):  # 콜론이 꼭 둘인 조각 [i, j) 이 이름 `a::b` 의 토막인가 (k = `::` 자리) — 양쪽 낱말이 숫자로 시작하지 않고 (이름은 숫자로 시작하지 못한다), 왼쪽이 영문자나 숫자에 바로 붙었거나 16 진 글자뿐인 PyTorch 이름 (c10 · c10d) 의 오른쪽이 붙은 것
    a = k
    while a and AW.match(b, a - 1):
        a -= 1
    if N0.match(b, a, k) or N0.match(b, k + 2):
        return False
    return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))
def v6_run(b, s, e):  # 토막 [s, e) 안에서 처음 걸린 조각의 자리 (없으면 -1) — 넷보다 긴 마디를 넘어가는 조각은 IPv6 일 수 없어 거기서 그친다
    cut = [k for k in range(s, e) if b[k] in b":."]
    g5 = [m.span() for m in G5.finditer(b, s, e)]
    gx = [x for x, _ in g5]
    en = sorted(set(cut + [e] + [x + 4 for x in gx]))
    for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):
        r = bisect.bisect_left(gx, i)
        lim = min([i + 45] + [x + 4 for x in gx[r:r + 1]])
        for q in range(bisect.bisect_right(en, i), len(en)):
            j = en[q]
            c = b[i:j]
            if j > lim or b":::" in c:
                break
            n, z = c.count(b":"), c.find(b"::")
            if n < 2 or (z < 0 and n < 6) or c == b"::" or not v6(c):
                continue
            if n > 2 or not cpp(b, i, j, i + z):
                return i
    return -1
def v6_at(b):
    out = []
    for m in HX.finditer(b):
        s, e = m.span()
        n = b.count(b":", s, e)
        if n > 5 or (n > 1 and b.find(b"::", s, e) >= 0):   # 아니면 (시각 · MAC …) IPv6 일 수 없다
            k = v6_run(b, s, e)
            if k >= 0:
                out.append(k)
    return out
# ── IPv6 끝
def ip_hits(b, spans):  # 주소 꼴 자리 — IPv4 = 점 네 토막 (앞뒤 점 = 문장 부호 · 토막 0–255 · spans 자리는 뺌) · IPv6 = v6_at
    out = []
    for m in re.finditer(rb"[0-9.]+", b):
        ps = m.group(0).split(b".")   # 앞뒤 점 (문장 끝) 은 빈 토막이 되어 창에 안 든다
        for j in range(len(ps) - 3):
            q = ps[j:j + 4]
            if all(re.match(rb"[0-9]{1,3}\Z", x) and int(x) <= 255 for x in q):
                at = m.start() + sum(len(x) + 1 for x in ps[:j])
                if not any(a <= at and at + len(b".".join(q)) <= z for a, z in spans):
                    out.append(at)
                    break
    return out + v6_at(b)
def say(m):  # 화면 줄은 UTF-8 바이트로 (C 로캘의 옛 python 에서도 안 깨짐)
    sys.stdout.flush()
    sys.stdout.buffer.write((m + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()
def die(m):
    say("⛔ " + m)
    sys.exit(3)
def variants(p):  # 경로 하나의 별칭: 그대로 · 링크를 앞에서부터 한 단씩 푼 중간 경로 · 실제 경로 (realpath) — 다 그 실제 폴더로 풀리는 것만 (링크 대상의 '..' 을 글자로 줄인
    rp = os.path.realpath(p)  # 경로 base/b/c/../home → base/b/home 는 다른 폴더라 뺀다 · 별칭은 가림에만 쓴다 · 신원 대조는 ppid)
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
        die("HOME 이 절대 경로가 아니다 — 홈 경로 별칭을 못 정한다")
    t = {}
    for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):
        for sub, rep in (("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj)):
            for x in variants(home + sub):
                if t.setdefault(x, rep) != rep:
                    die("홈 경로 별칭 하나가 두 자리로 풀린다 — 홈 경로 별칭을 못 정한다")
    return t
def keys(t):
    return sorted(t, key=lambda k: (-len(k), k))
def check(nj, g, u, ph, hn):  # 글자 그대로 검사 (회수 검사 계약 1) — 내용과 파일 이름: 홈 경로 별칭 (어디든) · 계정 · 호스트 이름 (긴 이름 · 첫 마디 · 대소문자 무시 · 앞뒤가 영문자 · 숫자가 아님 — '_' 도 경계) ·
    # 주소 꼴 (ip_hits · 검증한 판 자리 하나만 뺌) · 서식은 안 푼다 · 주소는 조회하지 않는다 (꼴이면 무엇이든 멈춘다)
    t, st = table(nj, ph), steps(g)
    def wd(x):
        return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])", re.I)
    pats = [("홈 경로가 남았다", re.compile(b"|".join(re.escape(os.fsencode(k)) for k in keys(t))))] + [("계정 이름이 남았다", wd(x)) for x in u.split()]   # u = 계정 (id -un) · 셸의 USER 가 다르면 그것도 (agy GV P2-4)
    pats += [("호스트 이름이 남았다", wd(h)) for h in sorted(set([hn, hn.split(".")[0]])) if h.lower() not in ("", "localhost", "localhost.localdomain")]
    hit = {}
    def add(lab, w):   # 같은 자리는 한 번만
        if w not in hit.setdefault(lab, []):
            hit[lab].append(w)
    for n in sorted(os.listdir(g)):
        b, nb, sn = open(os.path.join(g, n), "rb").read(), os.fsencode(n), shown(n)
        for lab, x in pats:
            if x.search(nb):
                add(lab, sn + "(파일 이름)")
            for k, m in enumerate(x.finditer(b)):
                if k == 3:
                    break
                add(lab, "%s:%d" % (sn, b.count(b"\n", 0, m.start()) + 1))
        if ip_hits(nb, []):
            add("IP 주소 꼴이 있다", sn + "(파일 이름)")
        for at in ip_hits(b, ver_spans(n, b, st))[:3]:
            add("IP 주소 꼴이 있다", "%s:%d" % (sn, b.count(b"\n", 0, at) + 1))
    for lab in sorted(hit, key=([l for l, _ in pats] + ["IP 주소 꼴이 있다"]).index):
        say("⛔ %s (파일:줄 %s)" % (lab, " ".join(hit[lab][:5])))
    sys.exit(1 if hit else 0)
# ── 공통 끝 — 처음부터 여기까지 두 블록 (회수 rd.py · push lc.py) 이 바이트까지 같은 글 (Codex GV P1-1 — 회수 때 본 검사를 push 직전에 그대로 한 번 더)
NC = rb"A-Za-z0-9._-"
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
md, a = sys.argv[1], sys.argv[2:]
if md == "names":  # 잡 폴더 이름 목록 (NUL 끝 · 맨 위 다 + 한 단 아래 .EXIT) — 줄바꿈 · 제어 글자 · 못 푼 바이트가 든 이름이면 멈춘다 (이름이 collect_<번호>.txt · RAW_SHA256SUMS 에 한 줄로 들어간다)
    bad = [n for n in open(a[0], "rb").read().decode("utf-8", "surrogateescape").split("\0") if re.search("[\x01-\x1f\x7f-\x9f\udc80-\udcff]", n)]
    if bad:
        die("잡 폴더 이름에 줄바꿈 · 제어 글자가 있다: %s — 회수 안 함 (원본은 잡 폴더에 그대로 · 이 세션에 붙여 주세요)" % " ".join(shown(n) for n in bad[:5]))
elif md == "same":  # 잡 폴더 (맨 위 보통 파일 · *.EXIT 빼고) = 스냅숏 (이름 · 바이트)
    jd, s = a
    x = sorted(e.name for e in os.scandir(jd) if e.is_file(follow_symlinks=False) and not e.name.endswith(".EXIT"))
    y = sorted(os.listdir(s))
    d = sorted(set(x) ^ set(y)) + [n for n in x if n in y and open(os.path.join(jd, n), "rb").read() != open(os.path.join(s, n), "rb").read()]
    if d:
        say("⛔ 잡 폴더가 회수 중에 바뀌었다 (스냅숏과 다름: %s) — 회수 안 함 · 잡 폴더에 쓰는 것이 없는지 본 뒤 다시" % " ".join(shown(n) for n in d[:8]))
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
elif md == "ppid":  # 가리기 전 PP 신원 — 스냅숏 .out 의 PP 줄 (QE 가 적은 원래 경로) 폴더 = 이 잡 폴더 실제 경로/pseudo_local (글자 그대로 · 별칭 안 씀) ·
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
elif md == "check":
    check(*a)
elif md == "one":  # 영수증 · 사후 검사 일대일 — 목록 find 가 한 줄만 내고 실패해도 그 목록으로 증명을 만들어 보내지 않게
    s, g, rl, bf = a   #   ③ 결속 목록 (차례 그대로 · 같은 이름 둘 없음) = 스냅숏 find 목록 (NUL 끝 · 끝 코드는 셸이 봄) = 스냅숏 · 가린 사본을 따로 연 목록 (보통 파일 · 이름)
    def own(d):
        return sorted(n for n in os.listdir(d) if re.search("\\.(receipt|postcheck)\\Z", n) and os.path.isfile(os.path.join(d, n)) and not os.path.islink(os.path.join(d, n)))
    rb = open(rl, "rb").read()
    fl = [os.fsdecode(x) for x in rb.split(b"\0")[:-1]] if rb.endswith(b"\0") or not rb else None
    bl = [x.split(" ")[0] for x in open(bf, "rb").read().decode("utf-8", "surrogateescape").split("\n") if x]
    if fl is None or bl != fl or len(set(fl)) != len(fl) or set(fl) != set(own(s)) or own(s) != own(g):
        die("영수증 · 사후 검사가 결속 목록 · 스냅숏 · 가린 사본에서 일대일이 아니다 (결속 %d · 목록 %s · 스냅숏 %d · 가린 사본 %d) — 회수 안 함 (목록을 못 읽었거나 빠지거나 겹침 · 이 세션에 붙여 주세요)" % (len(bl), "깨짐" if fl is None else len(fl), len(own(s)), len(own(g))))
elif md == "proof":  # 쓴 가린 회수 증명 다시 보기 — 결속 목록 · 가린 사본에서 바이트를 다시 만들어 같을 때만 ·
    g, bf, jb, nm = a   #   머리 두 줄 · BOUND 줄 = 가림이 바꾼 출력만 (red ≠ raw · 결속 차례 그대로 — 안 바뀐 출력은 판독이 OUT_SHA256 직접 일치로 받는다) ·
    #   증명 줄이 없으면 증명 파일도 없음 · 결속 이름 앞 글자 [A-Za-z0-9_] · 영수증 줄기 = 출력 줄기 · 같은 영수증 둘 없음 (판독이 거부하는 꼴)
    pf = os.path.join(g, "redaction_proof.txt")
    rows = [x.split(" ") for x in open(bf, "rb").read().decode("utf-8", "replace").split("\n") if x]
    want, seen = ["SCHEMA=gb_relax redaction-proof v1", "JOB=%s %s" % (jb, nm)], set()
    for w in rows:
        if len(w) != 3 or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.(receipt|postcheck)", w[0]) or not re.fullmatch("[A-Za-z0-9_][A-Za-z0-9_.-]*\\.out", w[1]) or not re.fullmatch("[0-9a-f]{64}", w[2]):
            die("결속 목록 줄 꼴이 틀렸다 — 회수 안 함 (가린 회수 증명을 못 세운다)")
        if w[0].rsplit(".", 1)[0] != w[1][:-4] or w[0] in seen:
            die("결속 목록에 같은 영수증이 둘이거나 영수증 · 사후 검사 줄기 ≠ 출력 줄기 (%s) — 회수 안 함" % w[0])
        seen.add(w[0])
        rd = hashlib.sha256(open(os.path.join(g, w[1]), "rb").read()).hexdigest()
        if rd != w[2]:
            want.append("BOUND %s OUT_SHA256 %s raw=%s red=%s" % (w[0], w[1], w[2], rd))
    if len(want) == 2:
        if os.path.lexists(pf):
            die("가림이 바꾼 출력이 없는데 가린 회수 증명이 있다 — 회수 안 함")
        sys.exit(0)
    if os.path.islink(pf) or not os.path.isfile(pf) or open(pf, "rb").read() != ("\n".join(want) + "\n").encode("utf-8"):
        die("가린 회수 증명 (redaction_proof.txt) 이 결속 목록 · 가린 사본과 다르다 — 줄 꼴 · 값이 깨졌다 (회수 안 함 · 이 세션에 붙여 주세요)")
elif md == "final":  # 보낼 커밋 다시 대조 — 부모 = 받은 판 (BASE) 하나 · 메시지 · 작성자 · 커미터 · 바뀐 것 = 회수 폴더에 더한 파일 (가린 사본 이름 그대로) ·
    w, base, nc, dst, g, msg = a  # blob = 가린 사본 바이트 (git hash-object --no-filters — core.autocrlf · .gitattributes 가 바꾼 blob 을 잡는다) · 맞을 때만 그 SHA 를 로컬 회수 ref 에 둔다 (push 는 push 블록이 다시 대조한 뒤)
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
 && { [ -n "$I" ] || { echo "⛔ 잡 이름 '$N' 은 이 블록 대상이 아니다 (gbrlx111 · gbrlx110 · gbrlx010r1 · gbrlx010r2 만 · 402147 은 옛 블록)"; false; }; } \
 && { [ "$N" != gbrlx010r2 ] || [ -n "$EXP" ] || { echo "⛔ 010r2 의 새 입력 봉인 (~/work/ibb_jobs/input_gbrlx010r2/SHA256SUMS) 을 못 읽는다 — 무엇으로 돌았는지 못 맞춘다 (회수 안 함 · 이 세션에 붙여 주세요)"; false; }; } \
 && { [[ $J =~ ^[0-9]+$ ]] || { echo "⛔ 잡 번호 '$J' 가 숫자가 아니다 (셋째 줄 J= 를 채운다)"; false; }; } \
 && { [[ $EXP =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ $N 의 봉인 sha256 이 아직 자리표시다 ($EXP) — 채운 판으로 다시"; false; }; } \
 && { [ -n "$U" ] && [ -n "$HN" ] && command -v python3 >/dev/null || { echo "⛔ 계정 이름 · 호스트 이름 · python3 중 없는 것이 있다 (가림 · 누출 검사에 쓴다)"; false; }; } \
 && { SQ=$(squeue -u "$U" -h -o "%i") || { echo "⛔ squeue 조회 실패 — 잡이 끝났는지 모른다 (잠시 뒤 다시)"; false; }; } \
 && { case $'\n'"$SQ"$'\n' in *$'\n'"$J"$'\n'*) echo "⛔ 잡 $J 이 아직 큐에 있다 — 큐에서 빠진 뒤 다시"; false;; esac; } \
 && { [ -d "$JD" ] || { echo "⛔ 잡 폴더 없음: ~/work/ibb_jobs/${N}_$J"; false; }; } \
 && { ( cd "$JD" && find . -mindepth 1 -maxdepth 2 \( ! -path './*/*' -o -name '*.EXIT' \) -printf '%P\0' ) > "$TMP/nm" || { echo "⛔ 잡 폴더 이름 목록을 못 읽었다 (find 끝 코드) — 회수 안 함"; false; }; } && python3 -I "$TMP/rd.py" names "$TMP/nm" \
 && { X=$(cd "$JD" && find . -maxdepth 2 -name '*.EXIT' -printf '%P ') && ( cd "$JD" && find . -mindepth 1 -maxdepth 1 \( ! -type f -o -name '*.EXIT' \) -printf '%f(%y)\n' ) > "$TMP/sk0" && LC_ALL=C sort "$TMP/sk0" > "$TMP/sk" && SK=$(tr '\n' ' ' < "$TMP/sk") || { echo "⛔ 뺀 것 (폴더 · EXIT) 목록을 못 읽었다 (find · sort 끝 코드) — 회수 안 함"; false; }; } \
 && { ( cd "$JD" && find . -maxdepth 1 -type f ! -name '*.EXIT' -exec cp -P -t "$S" -- {} + ) && NF0=$(find "$S" -mindepth 1 ! -type f) && [ -z "$NF0" ] || { echo "⛔ 잡 폴더를 스냅숏으로 복사하지 못했다 (회수 안 함)"; false; }; } \
 && { BIG=$(cd "$S" && find . -maxdepth 1 -type f -size +"$CAP"c -printf '%f(%s B) ') || { echo "⛔ 큰 파일 목록을 못 읽었다 (find 끝 코드) — 회수 안 함"; false; }; } && { [ -z "$BIG" ] || { echo "⛔ $CAP B 를 넘는 파일 — 저장소에 안 올린다: $BIG"; false; }; } \
 && python3 -I "$TMP/rd.py" redact "${N}_$J" "$S" "$G" "$PH" && IFS=' ' read -r NF K < "$TMP/nk" \
 && { [ -s "$S/done.txt" ] || { echo "⛔ done.txt 없음 — 실행기가 끝을 안 적었다"; false; }; } \
 && { DRC=$(sed -nE 's/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p' "$S/done.txt") || true; } \
 && { [ "$(grep -c . "$S/done.txt")" = 1 ] && [ -n "$DRC" ] || { echo "⛔ done.txt 가 'RC=N WALL_S=S' 한 줄이 아니다: $(head -c 80 "$G/done.txt")"; false; }; } \
 && { STL=$(head -1 "$G/STOPPED.txt" 2>/dev/null) || true; } \
 && if [ "$DRC" = 0 ]; then { [ ! -e "$S/STOPPED.txt" ] || { echo "⛔ done RC=0 인데 STOPPED.txt 가 있다 ($STL)"; false; }; }; else { [ "$(grep -c . "$S/STOPPED.txt" 2>/dev/null)" = 1 ] && grep -q '^STOP' "$S/STOPPED.txt" || { echo "⛔ done RC=$DRC 인데 STOPPED.txt 가 'STOP …' 한 줄이 아니다 (${STL:-없음})"; false; }; }; fi \
 && { ( cd "$S" && sha256sum -c --quiet SHA256SUMS ) || { echo "⛔ 잡 폴더 입력이 봉인 (SHA256SUMS) 과 다르다"; false; }; } \
 && { [ "$(h64 "$S/SHA256SUMS")" = "$EXP" ] || { echo "⛔ 잡 폴더 SHA256SUMS ≠ $N 봉인 ${EXP:0:8}…"; false; }; } \
 && if [ "$N" = gbrlx010r2 ]; then { grep -qxF "$R2I" "$S/SHA256SUMS" || { echo "⛔ 010r2 의 입력 파일이 저장소의 r1 회수본에서 다시 만든 것과 다르다 — 회수 안 함 (이 세션에 붙여 주세요)"; false; }; } && { [ -f "$R2S" ] && [ ! -L "$R2S" ] && grep -qxF "INPUT_SUMS_SHA256=$EXP" "$R2S" && [ ! -e "$G/STATE.txt" ] && cat "$R2S" > "$G/STATE.txt" || { echo "⛔ 이어받기 기록 (~/work/ibb_jobs/state_gbrlx010r2/STATE.txt) 이 없거나 이 입력의 것이 아니다 — 회수 안 함 (이 세션에 붙여 주세요)"; false; }; }; fi \
 && { [ -s "$S/PSEUDO_SHA256" ] || { echo "⛔ PSEUDO_SHA256 없음 — 현행 실행기는 단계 전에 옮긴다 (잡 폴더 꼴이 아니다)"; false; }; } \
 && echo "  ✓ 큐에 없음 · 스냅숏 파일 $NF 개 (홈 경로 가린 파일 $K 개) · done RC=$DRC · STOPPED ${STL:-없음} · 봉인 ${EXP:0:8}… 일치 (sha256sum -c 통과) · PSEUDO_SHA256 있음$([ "$N" != gbrlx010r2 ] || echo " · 입력 파일 = r1 회수본에서 다시 만든 것 · 이어받기 기록 (STATE.txt) 담음")" \
 && echo "== ② 요약 — 오염 표지 · 남은 EXIT · 재개 거부 · 출력의 PP 를 이 잡의 pseudo_local 에서 읽었나 (가리기 전 원래 경로 · 원소별 파일 · 가린 뒤 꼴 — 아니면 멈춤)" \
 && TN=$(cd "$S" && find . -maxdepth 1 -name '*.tainted' -printf '%f ') \
 && echo "  오염 표지 ${TN:-없음}" \
 && { [ -z "$TN" ] || echo "  ⚠ 오염 표지 — 실행기 사후 대조가 어긋난 단계다 (판독이 거부한다 · 그래도 회수)"; } \
 && { [ -z "$X" ] || echo "  ⚠ 남은 EXIT 파일: $X(QE 가 안 먹었다 · 회수에서 빼고 지우지 않는다)"; } \
 && { [ ! -s "$G/resume_refused.log" ] || echo "  ⚠ 재개 거부 기록 (resume_refused.log) — 끝 줄: $(tail -1 "$G/resume_refused.log")"; } \
 && python3 -I "$TMP/rd.py" pp "${N}_$J" "$G" && read -r NPP < "$TMP/npp" \
 && python3 -I "$TMP/rd.py" ppid "$JD" "$S" && read -r NPI < "$TMP/nppid" \
 && echo "  ✓ 출력 PP 줄 $NPP 개 다 이 잡의 pseudo_local (가린 뒤 현행 실행기 꼴 · 가리기 전 원래 경로 = 잡 폴더 실제 경로 · 원소별 파일 = 입력 · PP 목록)" \
 && echo "== ③ 가리기 전 결속 — 영수증 · 사후 검사마다 STEP · RC · 입력 · PP 목록 · 출력 · 런타임 sha256 이 스냅숏 파일과 같은가 · 목록 (끝 코드) = 스냅숏 · 가린 사본 (일대일) (아니면 멈춤 · 회수 안 함)" \
 && { HPP=$(h64 "$S/PSEUDO_SHA256") || { echo "⛔ PSEUDO_SHA256 의 sha256 을 못 셌다 (보통 파일 · 64 자 16 진이 아님) — 회수 안 함"; false; }; } && : > "$TMP/bound" \
 && { ( cd "$S" && find . -maxdepth 1 -type f \( -name '*.receipt' -o -name '*.postcheck' \) -printf '%f\0' ) > "$TMP/rl0" && LC_ALL=C sort -z "$TMP/rl0" > "$TMP/rl" || { echo "⛔ 영수증 · 사후 검사 목록을 못 읽었다 (find · sort 끝 코드) — 회수 안 함"; false; }; } \
 && while IFS= read -r -d '' r; do
      n=${r%.*}; [ -f "$S/$n.in" ] && [ -f "$S/$n.out" ] || { echo "⛔ $r — $n.in 또는 $n.out 이 없다 (결속을 못 세운다 · 회수 안 함)"; exit 1; }
      HI=$(h64 "$S/$n.in") && HO=$(h64 "$S/$n.out") || { echo "⛔ $n.in · $n.out 의 sha256 을 못 셌다 (보통 파일 · 64 자 16 진이 아님) — 회수 안 함"; exit 1; }
      if [ "${r##*.}" = receipt ]; then printf 'STEP=%s\nRC=0\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$HI" "$HPP" "$HO" "$RT"
      else printf 'STEP=%s\nRC=%s\nPOSTCHECK=ok\nIN_SHA256=%s\nPP_SHA256=%s\nOUT_SHA256=%s\nRUNTIME_SHA256=%s\n' "$n" "$DRC" "$HI" "$HPP" "$HO" "$RT"; fi > "$TMP/want"
      cmp -s "$TMP/want" "$S/$r" || { echo "⛔ $r 가 가리기 전 잡 폴더 파일과 안 묶인다 (다른 줄: $(diff "$TMP/want" "$S/$r" | sed -nE 's/^> ([A-Z_0-9]+)=.*/\1/p' | tr '\n' ' ')) — 회수 안 함 · 이 세션에 붙여 주세요"; exit 1; }
      printf '%s %s %s\n' "$r" "$n.out" "$HO" >> "$TMP/bound"
    done < "$TMP/rl" \
 && python3 -I "$TMP/rd.py" one "$S" "$G" "$TMP/rl" "$TMP/bound" \
 && NB=$(( $(wc -l < "$TMP/bound") )) && NR=$(awk '$1 ~ /\.receipt$/ { n++ } END { print n + 0 }' "$TMP/bound") && NPC=$((NB - NR)) && echo "  ✓ 결속 $NB 개 (영수증 $NR · 사후 검사 $NPC) — 다 스냅숏 파일과 같다 · 결속 목록 = 스냅숏 · 가린 사본 목록 (일대일)" \
 && echo "== ④ 새 worktree ~/work/wt_fetch$J · 로컬 회수 ref (있으면 멈춤 · 파일은 안 풂 · 색인만) ← $B 끝 (이 세션 전용 ref (임시 폴더 이름) 로 받아 SHA 고정 · 받은 SHA = 원격 가지 (ls-remote) 일 때만 쓰고 지움 · FETCH_HEAD 안 씀) · origin 봉인 대조 · 목적 폴더 없음" \
 && { [ ! -e "$W" ] && [ ! -L "$W" ] || { echo "⛔ ~/work/wt_fetch$J 가 이미 있다 — 지우지 않는다 (앞 회가 로컬 ref 전에 멈춰 남은 worktree 면 그 안에 커밋이 있을 수 있다 · 이 세션에 붙여 주세요)"; false; }; } \
 && { ! git -C "$MAIN" rev-parse --verify -q "$CR" >/dev/null || { echo "⛔ 로컬 회수 ref $CR 가 이미 있다 — 지우지 않는다 (앞 회 회수 커밋 · push 블록으로 보내거나 이 세션에 붙여 주세요)"; false; }; } \
 && FR=refs/gbfetch/w$J-$(printf '%s' "${TMP##*/}" | tr -c 'A-Za-z0-9' '-') && { git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null); RS=; LR=$(GIT_TERMINAL_PROMPT=0 git -C "$MAIN" ls-remote origin "refs/heads/$B" 2>/dev/null); LRC=$?; [ "$LRC" = 0 ] && RS=$(printf '%s\n' "$LR" | awk -v r="refs/heads/$B" '$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'); [ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1; { [ "$FRC" = 0 ] && [ -n "$FS" ] || { echo "⛔ origin $B 를 이 세션 ref 로 못 받았다 (fetch 끝 코드 $FRC) — 회수 안 함"; false; }; } && { [ -n "$FOK" ] || { echo "⛔ 이 세션 ref 의 SHA (${FS:0:12}) 가 원격 가지 (ls-remote ${RS:-못 읽음}) 와 다르다 — 받은 뒤 다른 것이 그 ref 를 옮겼거나 원격이 움직였다 · 회수 안 함 (그 ref 는 안 지운다 · ls-remote 끝 코드 $LRC — 0 이고 '<SHA><탭>refs/heads/$B' 꼴 줄이 하나일 때만 읽은 것으로 본다)"; false; }; }; } \
 && BASE=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" || { echo "⛔ 이 세션 ref 를 받은 SHA 로 못 지웠다 (그사이 다른 것이 옮겼거나 지우기 실패) — 회수 안 함"; false; }; } \
 && git -C "$MAIN" worktree prune && git -C "$MAIN" worktree add -q --no-checkout --detach "$W" "$BASE" && git -C "$W" read-tree "$BASE" \
 && { git -C "$W" ls-files -z > "$TMP/ix" && [ -s "$TMP/ix" ] && git -C "$W" update-index -z --skip-worktree --stdin < "$TMP/ix" || { echo "⛔ 새 worktree 의 색인 목록을 못 읽었다 (git 끝 코드) — 회수 안 함 (~/work/wt_fetch$J 는 남는다)"; false; }; } \
 && git --no-pager -C "$W" log -1 --format='  판 %h %s' "$BASE" | cut -c1-90 \
 && { [ "$N" = gbrlx010r2 ] || git -C "$W" show "$BASE:$I/SHA256SUMS" | cmp -s - "$S/SHA256SUMS" || { echo "⛔ origin 의 $I/SHA256SUMS 가 잡 폴더 것과 다르다"; false; }; } \
 && { ! git -C "$W" cat-file -e "$BASE:$DST" 2>/dev/null || { echo "⛔ $DST 가 origin 에 이미 있다 — 덮지 않는다"; false; }; } \
 && echo "== ⑤ 가린 회수 증명 (가림이 바꾼 출력만 · 다시 대조) · sacct · 기록 · 글자 그대로 검사 (내용 · 파일 이름 — 홈 경로 별칭 · 계정 · 호스트 이름 (대소문자 무시) · IPv4 · IPv6 꼴) · RAW_SHA256SUMS (줄 수 = 파일 수) · 잡 폴더 = 스냅숏 (회수 중에 안 바뀜)" \
 && echo "  뺀 것 (d = 폴더): ${SK:-없음}" \
 && : > "$TMP/rows" && while IFS=' ' read -r r o h; do RH=$(h64 "$G/$o") || { echo "⛔ 가린 사본 $o 의 sha256 을 못 셌다 — 회수 안 함"; exit 1; }; [ "$RH" = "$h" ] || printf 'BOUND %s OUT_SHA256 %s raw=%s red=%s\n' "$r" "$o" "$h" "$RH" >> "$TMP/rows"; done < "$TMP/bound" \
 && NP=$(( $(wc -l < "$TMP/rows") )) && if [ "$NP" -gt 0 ]; then { printf 'SCHEMA=gb_relax redaction-proof v1\nJOB=%s %s\n' "$J" "$N"; cat "$TMP/rows"; } > "$G/redaction_proof.txt"; fi \
 && python3 -I "$TMP/rd.py" proof "$G" "$TMP/bound" "$J" "$N" \
 && { sacct -j "$J" -P -o JobID,JobName,State,ExitCode,Elapsed,Start,End > "$G/sacct_$J.txt" 2>/dev/null && [ -s "$G/sacct_$J.txt" ] || { rm -f "$G/sacct_$J.txt"; echo "  ⚠ sacct 못 읽음 — 빼고 회수"; }; } \
 && { if [ -d "$JD/pseudo_local" ] && ( cd "$JD/pseudo_local" && sha256sum -c --quiet "$S/PSEUDO_SHA256" ) >/dev/null 2>&1; then PPL=ok; elif [ -d "$JD/pseudo_local" ]; then PPL=bad; else PPL=없음; fi; } \
 && printf '%s\n' "JOB=$J $N · 회수 $(date -u +%FT%TZ)" "RUNNER=현행 실행기 꼴 (receipt · postcheck · pseudo_local) — 실행기 sha256 은 회수에서 못 잰다 (제출 블록 기록)" "DONE=$(head -1 "$S/done.txt")" "STOPPED=${STL:-없음}" "SEAL=SHA256SUMS sha256 $EXP · sha256sum -c 통과" "PP_LOCAL=$PPL (회수 시각의 참고 기록 — 실행 당시 증거 아님 · 잡 폴더 pseudo_local · PSEUDO_SHA256)" "PP_SOURCE=가리기 전 확인 · PP 줄 $NPI 개 = 잡 폴더 실제 경로/pseudo_local · 원소별 파일 = 입력 ATOMIC_SPECIES · PSEUDO_SHA256 목록" "BOUND=$NB (영수증 $NR · 사후 검사 $NPC · 가리기 전 결속 확인 · redaction_proof.txt $NP 줄 = 가림이 바꾼 출력 · 안 바뀐 출력은 OUT_SHA256 직접 일치)" "TAINTED=${TN:-없음}" "EXIT_LEFT=${X:-없음}" "SKIPPED=${SK:-없음}" > "$G/collect_$J.txt" \
 && python3 -I "$TMP/rd.py" check "${N}_$J" "$G" "$UN" "$PH" "$HN" \
 && { ( cd "$G" && find . -maxdepth 1 -type f -printf '%f\0' > "$TMP/fl0" && LC_ALL=C sort -z "$TMP/fl0" > "$TMP/fl" && xargs -0 sha256sum -- < "$TMP/fl" > "$TMP/RAW" && [ "$(wc -l < "$TMP/RAW")" = "$(command ls -A | wc -l)" ] && mv "$TMP/RAW" RAW_SHA256SUMS && sha256sum -c --quiet RAW_SHA256SUMS ) || { echo "⛔ RAW_SHA256SUMS 를 못 만들었다 (find · sha256sum 끝 코드 · 줄 수 ≠ 파일 수) — 회수 안 함"; false; }; } \
 && python3 -I "$TMP/rd.py" same "$JD" "$S" \
 && echo "  ✓ 파일 $NF 개 (+ 증명 · sacct · collect · RAW_SHA256SUMS) · 합 $(du -sk "$G" | awk '{printf "%.1f", $1/1024}') MB · 홈 경로 가린 파일 $K 개 · 가린 회수 증명 $NP 줄 (결속 $NB · 안 바뀐 출력은 직접 일치 · 다시 대조) · 글자 그대로 검사 0 곳 · RAW_SHA256SUMS 통과 · 잡 폴더 = 스냅숏 · pseudo_local $PPL" \
 && echo "== ⑥ 커밋 ($B 위 · 회수 폴더 하나만 더함 · 작성자 = ibb) → 보낼 커밋 다시 대조 (받은 판 + 커밋 하나 · 메시지 · 작성자 · 파일 집합 · blob = 가린 사본) → 마지막 문 (정한 파일 이름 · 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 — push 블록과 같은 글) → 이 저장소 로컬 ref ($CR) 에 둠 — push 안 함" \
 && mkdir -p "$W/$DST" && cp -r "$G/." "$W/$DST/" && git -C "$W" add -f -- "$DST" \
 && { [ -z "$(git -C "$W" diff --cached --name-status HEAD | awk -v d="$DST/" '!($1 == "A" && index($2, d) == 1)')" ] && [ "$(git -C "$W" diff --cached --name-only HEAD | wc -l)" = "$(find "$G" -type f | wc -l)" ] || { echo "⛔ 커밋이 회수 폴더 밖을 건드리거나 파일 수가 다르다 (색인 이상) — 멈춘다"; false; }; } \
 && MSG="DEM 03 stage 2: $J $N job folder raw (RC=$DRC, home path redacted, redaction proof $NP)" \
 && env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL git -C "$W" -c user.name=ibb -c user.email=ibb@localhost -c author.name=ibb -c author.email=ibb@localhost -c committer.name=ibb -c committer.email=ibb@localhost -c commit.gpgsign=false commit -q -m "$MSG" \
 && NC=$(git -C "$W" rev-parse --verify -q "HEAD^{commit}") \
 && { [ "$(git -C "$W" log -1 --format='%an <%ae> %cn <%ce>' "$NC")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] || { echo "⛔ 커밋 작성자 · 커미터가 ibb 가 아니다 (git 설정 · 환경이 이겼다) — push 안 함"; false; }; } \
 && python3 -I "$TMP/rd.py" final "$W" "$BASE" "$NC" "$DST" "$G" "$MSG" \
 && git --no-pager -C "$W" log -1 --format='  커밋 %h %s' "$NC" | cut -c1-110 \
 && echo "  ✓ 보낼 커밋 = 대조한 커밋 (받은 판 ${BASE:0:12} + 커밋 하나 · 메시지 · 작성자 · 파일 $(find "$G" -type f | wc -l) 개 · blob = 가린 사본)" \
 && { gv "$NC" || { cat "$TMP/view"; git -C "$MAIN" worktree remove --force "$W" && echo "  로컬 회수 ref 안 만듦 · 임시 worktree 지움 (잡 폴더는 그대로 · 블록을 고치면 다시 회수할 수 있다)"; false; }; } \
 && echo "  ✓ 마지막 문 통과 (정한 파일 이름 · 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다)" \
 && { git -C "$MAIN" update-ref "$CR" "$NC" "" && [ "$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}")" = "$NC" ] || { echo "⛔ 로컬 회수 ref $CR 를 못 만들었다 (그사이 생겼거나 실패) — 커밋은 ~/work/wt_fetch$J 에 남는다 · 이 세션에 붙여 주세요"; false; }; } \
 && { git -C "$MAIN" ls-tree -r --full-tree "$NC" -- "$DST" > "$TMP/lt" && [ -s "$TMP/lt" ] && DG=$(h64 "$TMP/lt") || { echo "⛔ 내용 지문 (ls-tree 의 sha256) 을 못 셌다 — 로컬 ref $CR 는 남는다 · 이 세션에 붙여 주세요"; false; }; } \
 && echo "== ⑦ 회수 요약 — push 안 함 · 다음은 push 블록 (문서 '## push 블록' · 아래 줄을 셋째 줄에 넣어 붙인다 — 그 블록이 이 커밋의 로그를 다 보여 주고 여덟 글자를 물은 뒤에만 push)" \
 && echo "  커밋 $NC · 로컬 ref $CR" && echo "  회수 폴더 $DST · 파일 $(find "$G" -type f | wc -l) 개 · 합 $(find "$G" -type f -printf '%s\n' | awk '{s += $1} END {print s + 0}') B" \
 && echo "  내용 지문 (git ls-tree -r --full-tree <커밋> -- <회수 폴더> | sha256sum) $DG" && echo "  push 블록 셋째 줄: N=$N; J=$J; D=$DG" \
 && git -C "$MAIN" worktree remove --force "$W" && echo "✅ 회수 커밋 끝 (push 안 함 · 임시 worktree 지움) — 이 세션에 '회수 커밋 끝 $N $J D=$DG' 라고 알려 주세요" ) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (push 안 함 · ~/work/wt_fetch$J 가 남아 있으면 만든 커밋이 그 안에 있을 수 있다 · 잡 폴더 · ~/work/wt_gbsep 는 그대로)"; false; }; }
```

## push 블록

회수 블록 ⑦ 의 `push 블록 셋째 줄` (`N=…; J=…; D=<내용 지문>`) 로 셋째 줄을 바꿔 붙여요. 로그를 다 보여 준 뒤 여덟 글자를 물어요 (위 '붙이는 법' 2–4).

```bash
set +H
# 검사용 · run 아님 — 2 단계 회수 블록이 이 저장소 로컬 ref (refs/gbrlx/collect/<이름>_<번호>) 에 둔 회수 커밋을 다시 대조하고 (내용 지문 D) · 정한 파일 이름 · 정한 글자 밖이거나 홈 경로 · 계정 · 호스트 이름 · 주소 꼴이 있으면 멈추고 · 자유 형식 로그를 다 보여 준 뒤 (확인 여덟 글자를 쳐야 이어감) 그 내용만 우리 GitHub 저장소의 claude/friendly-meitner-lldvar 에 push · 원격 끝이 보낸 SHA 일 때만 로컬 ref 를 지움 · origin 이 움직였으면 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 · 잡 폴더 · ~/work/wt_gbsep 는 안 건드림
N=FILL_JOB_NAME; J=FILL_JOBID; D=FILL_DIGEST
B=claude/friendly-meitner-lldvar; MAIN=$HOME/work/Yonghoon-DEM-DFT; DST=db/raw/dem_req03_gb_relax_stage2_2026_12_15/${N}_$J; CR=refs/gbrlx/collect/${N}_$J
R2I='3640e3a6ac9bc9675889a1611fbedd5194b136da1eff2153374636a3eeb17ad1  02_open_relax_r2.in'   # 010r2 만 — 입력 줄 (저장소의 r1 회수본에서 다시 만든 지문)
NMR='(?:[0-9]{2}_[A-Za-z0-9_.-]+\.(?:in|tainted|(?:out|err|receipt|postcheck)(?:\.incomplete_[0-9]{8}_[0-9]{6})?)|[A-Za-z0-9_][A-Za-z0-9_-]*\.(?:txt|log|tainted)|manifest\.json|gpumem\.csv|SHA256SUMS|PSEUDO_SHA256|RAW_SHA256SUMS)'; VWR='[^/]*\.(?:txt|log|err|tainted)(?:\.incomplete_[0-9]{8}_[0-9]{6})?'
GV='# 회수 폴더 마지막 문 · 보기 (GV · 두 push 블록 같은 글 · 사용자 12-22) — <저장소> <커밋> <회수 폴더> <파일 이름 규칙> <보일 이름 규칙> : 그 커밋의 파일을 읽어 정한 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 를 보고, 자유 형식 로그를 통째로 찍는다 (0 다 찍음 · 1 멈춤 · 2 오류)
import hashlib, json, re, subprocess, sys
SYM = "§°±²³¹½·Å×÷ΔΣαβδεθστ–—…′⁻₀₁₂₄₅₆ℹ→↔∈−∓√∥≈≠≡≤≥⏩①②③④⑤⑥⑦⑧⑨⑩⑫⑬ⓐ─▏▎▍▌▋▊▉█⚠⛔✅✓✗⟂⟨⟩"
def odd(t):
    return ["U+%04X" % ord(c) for c in sorted(set(t)) if not (" " <= c <= "~" or c in "\t\r\n" or "\uac00" <= c <= "\ud7a3" or c in SYM)]
def nan(x):
    raise ValueError(x)
def one(kv):
    d = dict(kv)
    if len(d) != len(kv):
        raise ValueError(kv)
    return d
def main(repo, com, d, nm, vw):
    def git(*a):
        return subprocess.run(("git", "-C", repo) + a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, check=True).stdout
    bad, out, hid, has, raw = [], [], [], {}, None
    for e in git("ls-tree", "-r", "-z", "--full-tree", com, "--", d).split(b"\0"):
        if not e:
            continue
        m, _, p = e.partition(b"\t")
        m, n = m.split(b" "), p.decode("utf-8", "backslashreplace")[len(d) + 1:]
        if m[:2] != [b"100644", b"blob"] or not re.fullmatch(nm, n):
            bad.append("%s — 정한 파일 이름 · 꼴이 아니다" % ascii(n)); continue
        b = git("cat-file", "blob", m[2].decode())
        try:
            t = b.decode("utf-8")
        except UnicodeDecodeError as x:
            bad.append("%s:%d — UTF-8 글이 아니다" % (n, b.count(b"\n", 0, x.start) + 1)); continue
        ls = t.split("\n")
        if ls[-1] == "":
            ls.pop()
        if n == "RAW_SHA256SUMS":
            raw = ls
        else:
            has[n] = hashlib.sha256(b).hexdigest()
        bad += ["%s:%d — 정한 글자 밖 %s" % (n, k, " ".join(odd(l))) for k, l in enumerate(ls, 1) if odd(l)]
        if n.endswith(".json"):
            try:
                if not isinstance(json.loads(t, parse_constant=nan, object_pairs_hook=one), (dict, list)):
                    raise ValueError(n)
            except ValueError:
                bad.append("%s — JSON 으로 안 읽힌다 (같은 키 두 번 · 묶음이 아닌 글도)" % n)
        if re.fullmatch(vw, n):
            out.append("== %s (%d 줄)" % (n, len(ls)))
            out += ["%s:%d  %s" % (n, k, l.replace("\\", "\\\\").replace("\r", "\\r").replace("\t", "\\t")) for k, l in enumerate(ls, 1)]
        else:
            hid.append(n)
    if raw is None or sorted(raw) != sorted("%s  %s" % (h, n) for n, h in has.items()):
        bad.append("RAW_SHA256SUMS — 회수 폴더의 다른 파일 다와 하나씩 맞지 않는다 (이름 · sha256 · 줄 수)")
    if not out:
        bad.append("보일 로그가 하나도 없다 — 회수 폴더 꼴이 아니다")
    if bad:
        print("⛔ 회수 폴더가 정한 꼴 밖이다 (%d 곳) — push 안 함 (이 화면을 이 세션에 붙여 주세요)" % len(bad))
        print("\n".join("  " + x for x in bad[:40]) + ("\n  … +%d" % (len(bad) - 40) if len(bad) > 40 else ""))
        return 1
    print("\n".join(out))
    print("== 안 보인 파일 %d 개 (기계가 쓴 정한 꼴 — 글자 그대로 검사만 했다): %s" % (len(hid), " ".join(hid)))
    return 0
try:
    sys.exit(main(*sys.argv[1:]))
except Exception as e:
    print("⛔ 마지막 문 오류 (%s) — push 안 함" % type(e).__name__); sys.exit(2)'
{ ( set +f +C && IFS=$' \t\n' && shopt -u nocasematch nullglob failglob nocaseglob && { unset -v GLOBIGNORE GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM GIT_CONFIG_NOSYSTEM 2>/dev/null && LEV=$(git rev-parse --local-env-vars 2>/dev/null) && [ -n "$LEV" ] && unset -v $LEV 2>/dev/null || { echo "⛔ 부른 셸의 GLOBIGNORE · GIT_* 를 못 풀었다 (읽기 전용 · git 이 안 돎) — 새 셸에서 다시"; false; }; } && FR= && FS= && FOK= && TMP=$(mktemp -d) && trap 'rm -rf "$TMP"; [ -n "$FR" ] && Y=$(git -C "$MAIN" rev-parse --verify -q "$FR" 2>/dev/null) && if [ -n "$FOK" ] && git -C "$MAIN" update-ref -d "$FR" "$FS" 2>/dev/null; then echo "  ✓ 이 세션 ref 지움 ($FR · 받은 ${FS:0:12} = 원격 가지 · 그대로였다)"; else echo "⛔ 이 세션 ref 정리 실패 — $FR 가 남았다 (받은 ${FS:-?} · 원격 가지 ${RS:-못 읽음} · 지금 $Y · 받은 SHA 가 원격 가지 (ls-remote) 와 같고 ref 가 그대로일 때만 지운다 · 이 세션에 붙여 주세요)"; fi' EXIT && h64() { local x; [ -f "$1" ] && [ ! -L "$1" ] && x=$(sha256sum < "$1") && x=${x%% *} && [ ${#x} = 64 ] && case $x in *[!0-9a-f]*) false;; esac && printf '%s' "$x"; } \
 && gv() { printf '%s\n' "$GV" > "$TMP/gv.py" && python3 -I -c 'import io, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "utf-8"); del sys.argv[0]; exec(compile(open(sys.argv[0], encoding="utf-8").read(), "gv", "exec"))' "$TMP/gv.py" "$MAIN" "$1" "$DST" "$NMR" "$VWR" > "$TMP/view"; } \
 && ck() { [ "$(git -C "$MAIN" rev-list --parents -n 1 "$1")" = "$1 $2" ] && git -C "$MAIN" cat-file commit "$1" | sed '1,/^$/d' | cmp -s - <(printf '%s\n' "$MSG") && [ "$(git -C "$MAIN" log -1 --format='%an <%ae> %cn <%ce>' "$1")" = "ibb <ibb@localhost> ibb <ibb@localhost>" ] && ! git -C "$MAIN" cat-file -e "$2:$DST" 2>/dev/null && git -C "$MAIN" ls-tree -r --full-tree "$1" -- "$DST" | cmp -s - "$TMP/lt" && git -C "$MAIN" diff-tree -r --no-renames --name-status "$2" "$1" > "$TMP/dt" && [ -z "$(awk -F'\t' -v d="$DST/" '!($1 == "A" && index($2, d) == 1)' "$TMP/dt")" ] && [ "$(wc -l < "$TMP/dt")" = "$(wc -l < "$TMP/lt")" ] || { echo "⛔ 커밋 ${1:0:12} 이 회수 꼴이 아니다 (부모 ${2:0:12} 하나 · 메시지 · 작성자 · 커미터 = ibb · 부모에 회수 폴더 없음 · 바뀐 것 = 회수 폴더에 더한 파일만 · 회수 폴더 = 내용 지문 D 의 목록) — push 안 함"; false; }; } \
 && ours() { local o; o=$(git -C "$1" remote get-url ${2:-} --all origin 2>/dev/null) && [ "$(printf '%s\n' "$o" | wc -l)" = 1 ] && printf '%s\n' "$o" | LC_ALL=C grep -qiE '^(https://([A-Za-z0-9._%:+=~-]+@)?github\.com/|ssh://([A-Za-z0-9._%:+=~-]+@)?github\.com(:[0-9]+)?/|([A-Za-z0-9._~-]+@)?github\.com:)yonghoon7153-source/yonghoon-dem-dft(\.git)?/?$'; } \
 && rb() { local o; o=$(GIT_TERMINAL_PROMPT=0 git -C "$1" ls-remote origin "refs/heads/$B" 2>/dev/null) && printf '%s\n' "$o" | awk -v r="refs/heads/$B" '$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'; } \
 && cat > "$TMP/lc.py" <<'PY' &&
import bisect, hashlib, ipaddress, os, re, subprocess, sys
QE_V = b"7.4.1"   # 확인한 QE 빌드 판 (실행기 기본 PW = ~/apps/qe-7.4.1-gpu · 402147 실물 머리 줄 'v.7.4.1') — 판이 바뀌면 블록을 새로 낸다
HEAD = re.compile(rb"(?:[ \t]*\r?\n)*[ \t]*Program PWSCF v\.(?P<v>[0-9]+(?:\.[0-9]+){1,4}) starts on ")   # QE 머리 줄 — 파일 맨 앞 (빈 줄만 앞에) 하나
def steps(g):  # 이 잡의 단계 출력 이름 — 봉인한 SHA256SUMS (① 이 sha256sum -c · 봉인 sha256 으로 확인 · 가림이 못 바꾼다) 의 'NN_<이름>.in' 줄 → 'NN_<이름>.out' (잡 폴더 파일 목록이 아니다)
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
def ver_spans(n, b, st):  # 주소 검사에서 뺄 단 하나의 자리 — 이 잡 단계 출력 (st) 맨 앞 머리 줄의 판 = 확인한 빌드 판 (QE_V) 과 글자까지 같을 때만
    m = HEAD.match(b) if n in st else None
    return [m.span("v")] if m and m.group("v") == QE_V else []
def shown(n):  # 화면에 찍는 파일 이름 — ASCII · 한글 음절 밖 글자 (제어 글자 · 못 푼 바이트 …) 는 '?'
    return re.sub("[^ -~\uac00-\ud7a3]", "?", n)
# ── IPv6 꼴 찾기 — 두 회수 블록 · 두 push 블록이 바이트까지 같은 글 (agy GV P1-1 · P2-2) · 바이트를 받아 토막마다 처음 걸린 자리를 준다
# 16 진 · 콜론 · 점 토막을 콜론 · 점에서 다 자르고, 넷보다 긴 16 진 마디는 앞 넷 · 뒤 넷에서도 잘라 (글이 바로 붙은 주소) 그 조각을 ipaddress 로 본다 (조각은 45 자 안 — IPv6 글의 최대).
# 빼는 것 둘 — `::` 하나뿐인 것 · 콜론이 꼭 둘인 C++ · Fortran 이름 토막 (cpp)
HX, G5, AN, AW, N0 = (re.compile(x) for x in (rb"[0-9A-Fa-f:.]+", rb"[0-9A-Fa-f]{5,}", rb"[A-Za-z0-9]", rb"[A-Za-z0-9_]", rb"[0-9]"))
def v6(c):
    try:
        ipaddress.IPv6Address(c.decode("ascii"))
    except ValueError:
        return False
    return True
def cpp(b, i, j, k):  # 콜론이 꼭 둘인 조각 [i, j) 이 이름 `a::b` 의 토막인가 (k = `::` 자리) — 양쪽 낱말이 숫자로 시작하지 않고 (이름은 숫자로 시작하지 못한다), 왼쪽이 영문자나 숫자에 바로 붙었거나 16 진 글자뿐인 PyTorch 이름 (c10 · c10d) 의 오른쪽이 붙은 것
    a = k
    while a and AW.match(b, a - 1):
        a -= 1
    if N0.match(b, a, k) or N0.match(b, k + 2):
        return False
    return bool(i and AN.match(b, i - 1)) or (b[a:k] in (b"c10", b"c10d") and bool(AN.match(b, j)))
def v6_run(b, s, e):  # 토막 [s, e) 안에서 처음 걸린 조각의 자리 (없으면 -1) — 넷보다 긴 마디를 넘어가는 조각은 IPv6 일 수 없어 거기서 그친다
    cut = [k for k in range(s, e) if b[k] in b":."]
    g5 = [m.span() for m in G5.finditer(b, s, e)]
    gx = [x for x, _ in g5]
    en = sorted(set(cut + [e] + [x + 4 for x in gx]))
    for i in sorted(set([s] + [k + 1 for k in cut] + [y - 4 for _, y in g5])):
        r = bisect.bisect_left(gx, i)
        lim = min([i + 45] + [x + 4 for x in gx[r:r + 1]])
        for q in range(bisect.bisect_right(en, i), len(en)):
            j = en[q]
            c = b[i:j]
            if j > lim or b":::" in c:
                break
            n, z = c.count(b":"), c.find(b"::")
            if n < 2 or (z < 0 and n < 6) or c == b"::" or not v6(c):
                continue
            if n > 2 or not cpp(b, i, j, i + z):
                return i
    return -1
def v6_at(b):
    out = []
    for m in HX.finditer(b):
        s, e = m.span()
        n = b.count(b":", s, e)
        if n > 5 or (n > 1 and b.find(b"::", s, e) >= 0):   # 아니면 (시각 · MAC …) IPv6 일 수 없다
            k = v6_run(b, s, e)
            if k >= 0:
                out.append(k)
    return out
# ── IPv6 끝
def ip_hits(b, spans):  # 주소 꼴 자리 — IPv4 = 점 네 토막 (앞뒤 점 = 문장 부호 · 토막 0–255 · spans 자리는 뺌) · IPv6 = v6_at
    out = []
    for m in re.finditer(rb"[0-9.]+", b):
        ps = m.group(0).split(b".")   # 앞뒤 점 (문장 끝) 은 빈 토막이 되어 창에 안 든다
        for j in range(len(ps) - 3):
            q = ps[j:j + 4]
            if all(re.match(rb"[0-9]{1,3}\Z", x) and int(x) <= 255 for x in q):
                at = m.start() + sum(len(x) + 1 for x in ps[:j])
                if not any(a <= at and at + len(b".".join(q)) <= z for a, z in spans):
                    out.append(at)
                    break
    return out + v6_at(b)
def say(m):  # 화면 줄은 UTF-8 바이트로 (C 로캘의 옛 python 에서도 안 깨짐)
    sys.stdout.flush()
    sys.stdout.buffer.write((m + "\n").encode("utf-8", "replace"))
    sys.stdout.buffer.flush()
def die(m):
    say("⛔ " + m)
    sys.exit(3)
def variants(p):  # 경로 하나의 별칭: 그대로 · 링크를 앞에서부터 한 단씩 푼 중간 경로 · 실제 경로 (realpath) — 다 그 실제 폴더로 풀리는 것만 (링크 대상의 '..' 을 글자로 줄인
    rp = os.path.realpath(p)  # 경로 base/b/c/../home → base/b/home 는 다른 폴더라 뺀다 · 별칭은 가림에만 쓴다 · 신원 대조는 ppid)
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
        die("HOME 이 절대 경로가 아니다 — 홈 경로 별칭을 못 정한다")
    t = {}
    for home in [h] + ([ph.rstrip("/")] if ph.rstrip("/").startswith("/") else []):
        for sub, rep in (("", "~"), ("/work", "~/work"), ("/work/ibb_jobs/" + nj, "~/work/ibb_jobs/" + nj)):
            for x in variants(home + sub):
                if t.setdefault(x, rep) != rep:
                    die("홈 경로 별칭 하나가 두 자리로 풀린다 — 홈 경로 별칭을 못 정한다")
    return t
def keys(t):
    return sorted(t, key=lambda k: (-len(k), k))
def check(nj, g, u, ph, hn):  # 글자 그대로 검사 (회수 검사 계약 1) — 내용과 파일 이름: 홈 경로 별칭 (어디든) · 계정 · 호스트 이름 (긴 이름 · 첫 마디 · 대소문자 무시 · 앞뒤가 영문자 · 숫자가 아님 — '_' 도 경계) ·
    # 주소 꼴 (ip_hits · 검증한 판 자리 하나만 뺌) · 서식은 안 푼다 · 주소는 조회하지 않는다 (꼴이면 무엇이든 멈춘다)
    t, st = table(nj, ph), steps(g)
    def wd(x):
        return re.compile(rb"(?<![A-Za-z0-9])" + re.escape(os.fsencode(x)) + rb"(?![A-Za-z0-9])", re.I)
    pats = [("홈 경로가 남았다", re.compile(b"|".join(re.escape(os.fsencode(k)) for k in keys(t))))] + [("계정 이름이 남았다", wd(x)) for x in u.split()]   # u = 계정 (id -un) · 셸의 USER 가 다르면 그것도 (agy GV P2-4)
    pats += [("호스트 이름이 남았다", wd(h)) for h in sorted(set([hn, hn.split(".")[0]])) if h.lower() not in ("", "localhost", "localhost.localdomain")]
    hit = {}
    def add(lab, w):   # 같은 자리는 한 번만
        if w not in hit.setdefault(lab, []):
            hit[lab].append(w)
    for n in sorted(os.listdir(g)):
        b, nb, sn = open(os.path.join(g, n), "rb").read(), os.fsencode(n), shown(n)
        for lab, x in pats:
            if x.search(nb):
                add(lab, sn + "(파일 이름)")
            for k, m in enumerate(x.finditer(b)):
                if k == 3:
                    break
                add(lab, "%s:%d" % (sn, b.count(b"\n", 0, m.start()) + 1))
        if ip_hits(nb, []):
            add("IP 주소 꼴이 있다", sn + "(파일 이름)")
        for at in ip_hits(b, ver_spans(n, b, st))[:3]:
            add("IP 주소 꼴이 있다", "%s:%d" % (sn, b.count(b"\n", 0, at) + 1))
    for lab in sorted(hit, key=([l for l, _ in pats] + ["IP 주소 꼴이 있다"]).index):
        say("⛔ %s (파일:줄 %s)" % (lab, " ".join(hit[lab][:5])))
    sys.exit(1 if hit else 0)
# ── 공통 끝 — 처음부터 여기까지 두 블록 (회수 rd.py · push lc.py) 이 바이트까지 같은 글 (Codex GV P1-1 — 회수 때 본 검사를 push 직전에 그대로 한 번 더)
w, lt, dst, a = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]   # 저장소 · 그 커밋의 파일 목록 (내용 지문 D 로 확인한 ls-tree) · 회수 폴더 · check 에 줄 다섯 (a[1] = 꺼낼 빈 폴더)
ls = [x for x in open(lt, "rb").read().decode("utf-8", "surrogateescape").split("\n") if x]
try:   # 움직이는 ref 를 다시 안 읽는다 — 목록에 적힌 blob 만 꺼낸다
    for x in ls:
        m = re.fullmatch("100644 blob ([0-9a-f]{40})\t" + re.escape(dst) + "/([^/]+)", x)
        with open(os.path.join(a[1], m.group(2)), "xb") as f:
            f.write(subprocess.check_output(("git", "-C", w, "cat-file", "blob", m.group(1)), stdin=subprocess.DEVNULL))
    ok = len(ls) > 0 and len(os.listdir(a[1])) == len(ls)
except Exception:
    ok = False
if not ok:
    die("커밋에서 파일을 못 꺼냈다 — 글자 그대로 검사를 못 했다")
check(*a)
PY
 echo "== ① 이름 · 번호 · 내용 지문 꼴 → 로컬 회수 커밋 ($CR) · 내용 지문 = D · 커밋 꼴 (부모 하나 · 회수 폴더만 더함 · 메시지 · 작성자 = ibb · 보통 파일)" \
 && { case $N in gbrlx111) I=db/inputs/dem_req03_gb_relax_2026_12_08/111_0.45;; gbrlx110) I=db/inputs/dem_req03_gb_relax_2026_12_08/110_0.47;; gbrlx010r1) I=db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1;; gbrlx010r2) I=;; *) echo "⛔ 잡 이름 '$N' 은 이 블록 대상이 아니다 (gbrlx111 · gbrlx110 · gbrlx010r1 · gbrlx010r2 만)"; false;; esac; } \
 && { [[ $J =~ ^[0-9]+$ ]] || { echo "⛔ 잡 번호 '$J' 가 숫자가 아니다 (셋째 줄 J= 를 채운다)"; false; }; } \
 && { [[ $D =~ ^[0-9a-f]{64}$ ]] || { echo "⛔ 내용 지문 D 가 64 자 16 진이 아니다 — 회수 블록 ⑦ 의 'push 블록 셋째 줄' 을 그대로 넣는다"; false; }; } \
 && { C=$(git -C "$MAIN" rev-parse --verify -q "$CR^{commit}") || { echo "⛔ 로컬 회수 커밋이 없다 ($CR) — 회수 블록을 먼저 (이미 push 했으면 ref 를 지웠다)"; false; }; } \
 && { git -C "$MAIN" ls-tree -r --full-tree "$C" -- "$DST" > "$TMP/lt" && [ -s "$TMP/lt" ] && [ "$(h64 "$TMP/lt")" = "$D" ] || { echo "⛔ 로컬 회수 커밋의 내용 지문이 D 와 다르다 (회수 뒤 ref 가 옮겨졌거나 D 를 잘못 옮김) — push 안 함"; false; }; } \
 && { [ -z "$(awk -F'\t' '{ split($1, m, " "); if (m[1] != "100644" || m[2] != "blob") print }' "$TMP/lt")" ] || { echo "⛔ 회수 폴더에 보통 파일 (100644 blob) 이 아닌 것이 있다 — push 안 함"; false; }; } \
 && { P=$(git -C "$MAIN" rev-parse --verify -q "$C^1^{commit}") || { echo "⛔ 로컬 회수 커밋에 부모가 없다 — push 안 함"; false; }; } \
 && { DRC=$(git -C "$MAIN" show "$C:$DST/done.txt" | sed -nE 's/^RC=([0-9]+) WALL_S=[0-9]+$/\1/p') && [ -n "$DRC" ] || { echo "⛔ 회수 폴더 done.txt 가 'RC=N WALL_S=S' 꼴이 아니다 — push 안 함"; false; }; } \
 && if git -C "$MAIN" cat-file -e "$C:$DST/redaction_proof.txt" 2>/dev/null; then NP=$(git -C "$MAIN" show "$C:$DST/redaction_proof.txt" | grep -c '^BOUND '); else NP=0; fi \
 && MSG="DEM 03 stage 2: $J $N job folder raw (RC=$DRC, home path redacted, redaction proof $NP)" && ck "$C" "$P" \
 && echo "  ✓ 로컬 회수 커밋 ${C:0:12} (부모 ${P:0:12}) · 내용 지문 = D · 파일 $(wc -l < "$TMP/lt") 개 · 메시지 · 작성자 = ibb" \
 && echo "== ② 정한 파일 이름 · 정한 글자 · JSON 꼴 · RAW_SHA256SUMS = 파일 다 → 글자 그대로 검사 (파일마다 내용 · 이름 — 홈 경로 별칭 · 계정 · 호스트 이름 · IPv4 · IPv6 꼴 · 회수 때와 같은 글) (아니면 멈춤) → 자유 형식 로그 (.log · .txt · .err) 를 다 보여 줌 — 커밋 ${C:0:12} 에서 바로 · 자르지 않음 · CR · 탭은 \\r · \\t 로" \
 && { gv "$C" || { cat "$TMP/view"; false; }; } \
 && { U=$(id -un 2>/dev/null) || U=${USER:-}; UN=$U; [ "${USER:-$U}" = "$U" ] || UN="$U $USER"; HN=$(hostname 2>/dev/null || uname -n 2>/dev/null); PW=$(getent passwd "$U" 2>/dev/null); MS=; [ -n "$U" ] || MS="$MS 계정"; [ -n "$HN" ] || MS="$MS 호스트"; [ -n "$PW" ] || MS="$MS passwd"; [[ $HOME = /* ]] || MS="$MS HOME"; [ -z "$MS" ] || { echo "⛔ 글자 그대로 검사에 쓸 것을 못 읽었다:$MS — push 안 함 (로컬 회수 커밋은 그대로 · 이 화면을 이 세션에 붙여 주세요)"; false; }; } \
 && PH=$(printf '%s\n' "$PW" | cut -d: -f6) && mkdir "$TMP/c" \
 && { python3 -I "$TMP/lc.py" "$MAIN" "$TMP/lt" "$DST" "${N}_$J" "$TMP/c" "$UN" "$PH" "$HN" || { echo "⛔ 글자 그대로 검사를 통과 못 했다 — 로그를 안 보여 주고 push 안 함 (로컬 회수 커밋은 그대로 · 이 세션에는 위 '파일:줄' 만 알려 주세요)"; false; }; } \
 && { cat "$TMP/view" || { echo "⛔ 로그를 끝까지 못 보여 줬다 — 확인 글자를 안 낸다 · push 안 함 (로컬 회수 커밋은 그대로 · 다시 붙이면 처음부터)"; false; }; } \
 && VH=$(h64 "$TMP/view") && VH=${VH:0:8} \
 && { echo "── 위 로그를 읽어 주세요. 공개 저장소에 두면 안 되는 것 (비밀번호 · 다른 사람 이름 · 모르는 주소) 이 없으면 여덟 글자 $VH 를 치고 Enter, 있으면 그냥 다른 글자를 치고 이 세션에 '로그 이상 <파일:줄>' 만 알려 주세요"; A=; while [ -z "$A" ]; do IFS= read -r A || break; A=${A//[[:space:]]/}; done; [ "$A" = "$VH" ] || { echo "⛔ 확인 글자가 아니다 — push 안 함 (로컬 회수 커밋은 그대로 · 다시 붙이면 처음부터)"; false; }; } \
 && echo "== ③ origin $B 끝 (이 세션 전용 ref 로 받아 SHA 고정 · 받은 SHA = 원격 가지 (ls-remote) 일 때만 쓰고 지움 · FETCH_HEAD 안 씀) → 회수 커밋의 부모를 품음 · 입력 봉인 (SHA256SUMS) 이 회수본과 같음 · 회수 폴더 없음 → 끝 = 부모면 그 커밋 · 움직였으면 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 (꼴 · 지문 다시 대조)" \
 && FR=refs/gbfetch/p$J-$(printf '%s' "${TMP##*/}" | tr -c 'A-Za-z0-9' '-') && { git -C "$MAIN" fetch -q origin "+refs/heads/$B:$FR"; FRC=$?; FS=$(git -C "$MAIN" rev-parse --verify -q "$FR^{commit}" 2>/dev/null); RS=; LR=$(GIT_TERMINAL_PROMPT=0 git -C "$MAIN" ls-remote origin "refs/heads/$B" 2>/dev/null); LRC=$?; [ "$LRC" = 0 ] && RS=$(printf '%s\n' "$LR" | awk -v r="refs/heads/$B" '$2 == r { n++; s = $1; if ($0 != s "\t" r || length(s) != 40 || s ~ /[^0-9a-f]/) bad = 1 } END { if (n == 1 && !bad) print s }'); [ -n "$FS" ] && [ "$FS" = "$RS" ] && FOK=1; { [ "$FRC" = 0 ] && [ -n "$FS" ] || { echo "⛔ origin $B 를 이 세션 ref 로 못 받았다 (fetch 끝 코드 $FRC) — push 안 함"; false; }; } && { [ -n "$FOK" ] || { echo "⛔ 이 세션 ref 의 SHA (${FS:0:12}) 가 원격 가지 (ls-remote ${RS:-못 읽음}) 와 다르다 — push 안 함 (그 ref 는 안 지운다 · ls-remote 끝 코드 $LRC — 0 이고 '<SHA><탭>refs/heads/$B' 꼴 줄이 하나일 때만 읽은 것으로 본다)"; false; }; }; } \
 && T=$FS && { git -C "$MAIN" update-ref -d "$FR" "$FS" || { echo "⛔ 이 세션 ref 를 받은 SHA 로 못 지웠다 (그사이 다른 것이 옮겼거나 지우기 실패) — push 안 함"; false; }; } \
 && { git -C "$MAIN" merge-base --is-ancestor "$P" "$T" || { echo "⛔ origin $B 끝 (${T:0:12}) 이 회수 커밋의 부모 (${P:0:12}) 를 품지 않는다 — 가지가 다시 쓰였거나 다른 가지다 · push 안 함"; false; }; } \
 && if [ "$N" = gbrlx010r2 ]; then git -C "$MAIN" cat-file blob "$C:$DST/SHA256SUMS" | grep -qxF "$R2I" || { echo "⛔ 회수본의 010r2 입력이 저장소의 r1 회수본에서 다시 만든 것과 다르다 — push 안 함"; false; }; else { git -C "$MAIN" cat-file blob "$T:$I/SHA256SUMS" > "$TMP/seal" 2>/dev/null && git -C "$MAIN" cat-file blob "$C:$DST/SHA256SUMS" | cmp -s - "$TMP/seal" || { echo "⛔ origin $B 끝의 입력 봉인 ($I/SHA256SUMS) 이 회수본과 다르다 — push 안 함"; false; }; }; fi \
 && { ! git -C "$MAIN" cat-file -e "$T:$DST" 2>/dev/null || { echo "⛔ $DST 가 origin 에 이미 있다 — 덮지 않는다 (push 안 함 · 로컬 회수 ref 는 남는다)"; false; }; } \
 && if [ "$T" = "$P" ]; then PS=$C && echo "  origin 끝 = 회수 커밋의 부모 (${P:0:12}) — 그 커밋 그대로"; else GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" read-tree "$T" && GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" update-index --index-info < "$TMP/lt" && TR=$(GIT_INDEX_FILE=$TMP/idx git -C "$MAIN" write-tree --missing-ok) && PS=$(printf '%s\n' "$MSG" | env GIT_AUTHOR_NAME=ibb GIT_AUTHOR_EMAIL=ibb@localhost GIT_COMMITTER_NAME=ibb GIT_COMMITTER_EMAIL=ibb@localhost git -C "$MAIN" commit-tree "$TR" -p "$T") && echo "  origin 이 움직였다 (${P:0:12} → ${T:0:12}) — 새 끝 위에 같은 회수 폴더로 커밋 하나 다시 (${PS:0:12})"; fi \
 && ck "$PS" "$T" && echo "  ✓ 보낼 커밋 ${PS:0:12} = origin 끝 ${T:0:12} + 회수 폴더 (내용 지문 D · 파일 $(wc -l < "$TMP/lt") 개) · 메시지 · 작성자 = ibb" \
 && echo "== ④ 보내는 곳 = 우리 GitHub 저장소 하나 (origin 의 받는 주소 · 보내는 주소) → push — 그 SHA 만 ($B 가 아직 ${T:0:12} 일 때만 받아들임 (lease) · 태그 안 보냄 · 인증을 물으면 입력 · push 줄 뒤엔 아무 줄도 없음) → 원격 끝을 다시 읽어 보낸 SHA 와 같을 때만 로컬 회수 ref 를 지움" \
 && { ours "$MAIN" && ours "$MAIN" --push || { echo "⛔ 보낼 곳이 우리 GitHub 저장소 하나로 안 읽힌다 (origin 의 받는 주소 · 보내는 주소가 저마다 한 줄이고 우리 저장소여야 한다 · 주소는 안 찍는다) — push 안 함 (로컬 회수 ref 는 그대로 · 이 화면을 이 세션에 붙여 주세요)"; false; }; } \
 && git -C "$MAIN" push --no-follow-tags --force-with-lease="refs/heads/$B:$T" origin "$PS:refs/heads/$B" && { RB=$(rb "$MAIN"); if [ "$RB" != "$PS" ]; then echo "⚠ push 는 받아들여졌다 ($PS) — 원격 끝을 다시 읽어 확인하지는 못했다 (지금 ${RB:-못 읽음}) · 로컬 회수 ref ($CR) 를 남겼다 · 다시 붙이지 말고 이 화면을 이 세션에 붙여 주세요"; elif git -C "$MAIN" update-ref -d "$CR" "$C" 2>/dev/null; then echo "✅ 회수 push 끝 ($PS · 원격 끝 = 보낸 SHA · 로컬 회수 ref 지움) — 이 세션에 '회수 끝 $N $J' 라고 알려 주세요"; else echo "✅ 회수 push 끝 ($PS · 원격 끝 = 보낸 SHA) — 이 세션에 '회수 끝 $N $J' 라고 알려 주세요"; echo "⚠ 로컬 회수 ref ($CR) 만 못 지웠다 — push 는 끝났다 · 다시 붙이지 않는다 (남은 ref 는 이 세션에서 처리한다)"; fi; } ) || { echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계 (④ 의 push 가 안 됐으면 origin 은 그대로 · 로컬 회수 ref ($CR) 는 남는다 · 그새 원격이 움직인 것 (stale info) 이면 같은 블록을 다시 붙이면 된다 · 아니면 이 세션에 붙여 주세요)"; false; }; }
```
