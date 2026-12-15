---
title: "DEM 03 2 단계 이완 판독 고침 — 구 러너 부모 (402147) 증명 · 가린 회수 증명 · PP 출처 검사 · 2026-12-15"
date: 2026-12-15
updated: 2026-12-15
tags: [dem, w_ad, grain-boundary, ibb, tooling, review]
status: 고침 · 시험 끝 · 커밋 전 (메인 세션 검토) · 반박 두 곳 요청서 바탕 · 카드 · 결정 원장 안 건드림
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 이완 판독 고침 (구 러너 부모 · 가린 회수)

트랙 = W_ad (DEM-DFT) · DEM 요청 03 · 1저자 = 사용자. 허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` §21 의 발견 ① ② 를 막는 **판독 쪽** 고침이에요.
회수 쪽 절반 (가리기 전 결속 확인 + 가린 회수 증명을 만드는 블록) 은 `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` 에 있어요.
이 문서는 Codex · agy 반박 요청서 하나의 바탕이에요 (§8). 커밋 · 카드 · 결정 원장 · 실행기 (`run_gb_relax_ibb.sbatch`) · 봉인 폴더는 이 작업에서 안 건드렸어요.

## 1. 막힌 곳 두 개

| | 무엇 | 오늘 판독 |
|---|---|---|
| 발견 ① | 잡 402147 (gbrlx010 · 010_0.25) 은 옛 실행기 (74c1bb9c2 판 · sha256 `f39bac4b…`) 로 돌아 영수증 · 사후 검사 · pseudo_local 이 없어요. 02_open_relax 는 12-15 19:15 KST 에 EXIT 로 섰어요 (rc 4). | `prepare --rerun` 이 *"멈춤 — 02_open_relax: 실패 단계 사후 입력/PP 무결성 검증 미확보 (실패 단계 사후 입력/PP 검증 증명(02_open_relax.postcheck) 없음) — 실패 단계 좌표/첫 SCF 승계 보류 (파일 안 씀)"* 로 거부해요. 결정 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` 의 r1 입력이 여기서 막혀요. |
| 발견 ② | 현행 실행기 (`a2c302fd…`) 의 `<단계>.receipt` · `<단계>.postcheck` 에 적힌 `OUT_SHA256` 은 가리기 전 `.out` 의 값이에요. 회수 블록이 홈 경로를 `~` 로 가리면 저장소 `.out` 과 어긋나요. | `read --relax` · `prepare --rerun` 이 `OUT_SHA256 불일치` 로 거부해요 — gbrlx111 · gbrlx110 · gbrlx010r1 셋 다 해당돼요. |

## 2. 고친 꼴

### 2-1. 구 러너 부모 증명 — `legacy_parent_proof.json`

- 새 모듈 `tools/wad/gb_relax_parent_proofs.py` 의 `legacy --dir <회수 폴더>` 가 허용 목록 (§3) 을 다 확인한 뒤에만 증명을 써요. 이미 있는 증명과 다르면 덮지 않아요.
- `gb_rigid_separation.py` 는 폴더에 그 파일이 있을 때만 모듈을 불러요. 받을 때마다 폴더에서 다시 내서 파일과 **바이트로 같아야** 받아요 (손으로 고친 증명 · 회수 뒤 바뀐 폴더는 거부).
- 받는 자리는 둘이에요. `prepare --rerun` 에서 실패 단계 (02) 의 사후 검사 대신 · `read --relax` 에서 다시 돌리기 폴더가 옮겨 온 01 의 영수증 대신 (`first_scf_from` 의 02 도 같은 길).
- 증명 파일이 없으면 오늘과 같은 거부 원문이 나와요 (끝-끝 시험 ③' 가 원문 그대로 확인해요).
- 구 러너 회수 폴더 (`collect_402147.txt` 나 증명 파일이 있는 폴더) 에 `.postcheck` · `.receipt` 가 있으면 손으로 만든 것으로 보고 거부해요. 옛 실행기는 둘 다 안 써요.

### 2-2. 가린 회수 증명 — `redaction_proof.txt`

- 회수 블록 v2 가 ibb 에서 가리기 **전에** 영수증 · 사후 검사의 STEP · RC · IN · PP · OUT · RUNTIME 이 잡 폴더 파일과 같은지 확인하고 (다르면 회수하지 않아요), OUT 결속마다
  `BOUND <영수증> OUT_SHA256 <단계>.out raw=<가리기 전 sha256> red=<가린 뒤 sha256>` 한 줄을 적어요.
- 판독은 `OUT_SHA256` 이 저장소 `.out` 과 **다를 때만** 그 줄을 봐요. 받는 조건은 넷이에요: raw = 영수증 값 · red = 저장소 파일 sha256 ·
  `RAW_SHA256SUMS` 전수 통과 (증명 파일도 목록 안) · `.out` 의 실제 경로가 그 폴더 안 (심볼릭 링크로 밖을 가리키면 거부).
- 받는 키는 `OUT_SHA256` 하나예요. IN · PP · RUNTIME 은 가림이 안 바꾸니까 오늘처럼 그대로 비교해요.
- 같은 고리가 세 자리에 걸려요: 실패 단계 사후 검사 (`_verify_step_postcheck`) · 그 폴더의 영수증 · 옮겨 온 상태의 부모 영수증 (둘 다 `_check_runner_status`).
- ibb 의 `$HOME` 은 심볼릭 링크예요 (`cd ~ && pwd -P` ≠ `$HOME` · 12-15 확인). 현행 실행기는 `readlink -f` 로 PP 를 읽어서 `.out` PP 줄엔 **실제 경로**가,
  잡 폴더 이름 · EXIT 도우미 `exit_stop.log` 엔 **논리 경로**가 남아요. 그래서 v2 블록은 둘 다 `~` 로 가려요 — 402147 블록의 A1/A2 처럼 **긴 것부터**
  (실제 경로가 논리 경로 글자를 품으면 짧은 것을 먼저 바꿀 때 `…data~` 같은 조각이 남아요).
  시험: v2 c04 (링크 집 · 111 · 영수증 4) · c06 (실제 경로 = `$T/data$T/symhome` 이 논리 경로를 품는 링크 집 · 110 실패 · 영수증 3 + 사후 검사 1 ·
  `exit_stop.log` 논리 경로 두 줄 · PP 줄 실제 경로 · 둘 다 `~` · `data~` 조각 없음 · 사후 검사 결속 줄) · 변이 '실제 경로 안 구함' · '긴 것부터 순서 뺌' (c04 · c06 셋 다 빨강).

### 2-3. PP 출처 검사 (새로 생긴 거부)

- 영수증 · 사후 검사가 덮는 `.out` 의 PP 줄이 `pseudo_local` 밖에서 읽었으면 거부해요 (`PP출처≠pseudo_local(…)`). 현행 실행기는 늘 `<잡 폴더>/pseudo_local` 로 돌아서 (ESPRESSO_PSEUDO) 진짜 영수증은 안 걸려요.
- 막는 길은 이거예요: 옛 실행기 출력 (`~/work/pseudo`) 에 값이 다 맞는 손 영수증 · 손 사후 검사를 붙이고, `collect_402147.txt` 를 빼서 현행 실행기 폴더인 척하는 길 (끝-끝 ④ d2b · ⑥ a7 · a8).
- PP 줄이 없는 출력 (가짜 · 잘린 출력) 은 안 봐요. 그런 출력은 R1 · 첫 SCF 검사가 따로 걸러요.
- ⚠ 이건 **행동 변화**예요 — 지금까지 받던 영수증 가운데 PP 를 pseudo_local 밖에서 읽은 것이 있으면 이제 거부돼요. 12-15 기준 저장소 `db/` 안의 영수증 · 사후 검사는 0 개라 (find) 지금 걸리는 기록은 없어요.

### 2-4. 왜 이만큼만 고쳤나

- 판단은 새 모듈 하나에 모으고 `gb_rigid_separation.py` 에는 고리만 걸었어요 (+90 −5 줄 · 새 상수 셋 · 작은 함수 여섯 · 기존 함수 두 곳). 봉인 · 카드 값 · 기존 게이트와 그 문구는 그대로예요.
- 증명 파일이 없으면 모듈을 부르지도 않아서 오늘 길과 같아요 (기존 selftest 52/52 · 261/261 · 255/255 · 실행기 시험 312/312 그대로).
- 손 증명 길 (`--legacy_proof` · FO P0-2) 은 그대로 뒀어요. 구 러너 회수 폴더 꼴이 아니면 그 길로 가요.
- 받는 옛 실행기 잡은 402147 하나뿐이에요 (잡 번호 · 봉인 · 상태를 박았어요). 일반적인 '옛 실행기 받기' 길은 만들지 않았어요.

## 3. 허용 목록

구 러너 부모 증명 (하나라도 어기면 증명을 안 내요 · 번호는 모듈 안 `# LG-NN` 표지):

| 번호 | 확인 | 막는 것 |
|---|---|---|
| LG-01–03 | 저장소 안 · 맨 위 보통 파일만 · 필수 15 · 있어도 되는 6 (`.err` 둘 · gpumem.csv · node.txt · exit_stop.log · running.txt) · 회수 뒤 도구가 쓰는 3 (증명 · rerun_ledger.json · stress_ledger.json) | 영수증 · 사후 검사 · 오염 표지 · 탐침 · EXIT · pseudo_local 이 있는 폴더 · sacct 없는 폴더 |
| LG-04 (RS-01–06) | `RAW_SHA256SUMS` = 회수 블록 꼴 (C 순서 · 중복 없음) · 도구가 나중에 쓰는 3 을 뺀 파일 전부 · 전부 지금 바이트와 같음 | 회수 뒤 더하거나 바꾼 파일 |
| LG-06–07 | `SHA256SUMS` sha256 = `efee2118…` (승인 검수본) · 입력 · manifest · R0.txt 가 그 봉인과 같음 | 다른 봉인 · 고친 02 입력 |
| LG-08 | `PSEUDO_SHA256` = 정본 바이트 (`c307ced3…`) | 다른 PP 목록 |
| LG-09–11 | done `RC=N` (N > 0) · STOPPED `STOP 02_open_relax rc=N (…)` · 같은 N · 기존 `_verify_parent_stopped` | 끝까지 간 잡 · 다른 단계에서 선 잡 |
| LG-12–18 | `collect_402147.txt` 8 줄: 잡 줄 · `VERDICT=EXIT_STOP` · DONE · STOPPED · SEAL · `PSEUDO_NOW=ok` · EXIT_LEFT · SKIPPED (pseudo_local 없음) | 다른 잡 · EXIT 가 아닌 실패 · 회수 때 PP 가 달랐던 경우 |
| LG-19–22 | `sacct_402147.txt` 필수 (잡 폴더 밖의 유일한 증인): `402147\|gbrlx010\|FAILED\|N:0` · `.batch FAILED N:0` · 나머지 하위 단계는 `COMPLETED 0:0` · 다른 잡 번호 없음 | Slurm 기록과 안 맞는 done |
| LG-23–24 | chain.log 네 줄 (시작 01 → 끝 01 relax → 시작 02 → 멈춤 02 rc=N) · 시각 순 | 이어 돌리기 · 탐침 · 건너뜀 |
| LG-25 | 02 `.out` 에 `Program stopped by user request` + `JOB DONE` | EXIT 가 아닌 정지 |
| LG-26–27 | 두 `.out` 의 PP 줄 넷 · 이름 = PSEUDO_SHA256 · 폴더 `~/work/pseudo` · MD5 = 정본 MD5 표 | 실행 때 다른 PP · 옛 실행기 꼴이 아님 |
| LG-28 | R0 게이트 (기존 `_r0_state`) | |
| LG-29–30 | 증명 파일 = 지금 다시 낸 증명 (바이트) | 손으로 쓴 증명 · 낡은 증명 |
| LG-31–34 | 실패 단계 자리: 단계 = 02 · 입출력 = 그 폴더의 그 단계 파일 · done RC · PSEUDO_SHA256 | 다른 단계 · 다른 파일 |
| LG-35–39 | 옮겨 온 자리: 단계 = 01 · 입출력 · 자식 PSEUDO_SHA256 · 자식 manifest `rerun.of` (dir · manifest_sha256) · 이름 · 부모 STOP 대조 | 다른 부모를 가리키는 자식 |

가린 회수 증명 (`# RD-NN`): RD-01–04 파일 · 머리 · 줄 꼴 · 중복 · `RAW_SHA256SUMS` 전수 · RD-06 `OUT_SHA256` 만 · RD-07 결속 줄이 있음 · RD-08 raw = 영수증 값 · RD-09 red = 저장소 파일 ·
(`gb_rigid_separation.py` 쪽) `.out` 실제 경로가 증명 폴더 안. RD-05 는 뺐어요 — 앞 검사가 먼저 잡아서 닿을 수 없는 가드였어요 (변이로 확인).

## 4. 이 고침이 못 하는 것

1. 어느 실행기가 돌았는지 폴더에서 확인하지 못해요. 제출 블록이 고정한 `f39bac4b…` 는 기록일 뿐이고, PP 경로 `~/work/pseudo` 와 영수증 없음이 옛 실행기 꼴과 맞을 뿐이에요.
2. 실행 중 PP 가 그대로였다는 사후 검사가 없어요. 실행 때 QE 가 찍은 MD5 (두 `.out`) · 회수 시각의 `PSEUDO_NOW=ok` · 제출 블록의 사전 sha256 대조, 이 셋으로 둘레만 쳐요.
   MD5 는 sha256 보다 약해요 (같은 MD5 의 다른 파일을 일부러 만든 경우는 못 가려요). `PSEUDO_NOW` 는 회수 시각 한 점이에요.
3. 정본 MD5 표의 출처가 고르지 않아요. Li · S 는 저장소 UPF (`db/inputs/li2s_neb_cellconv_2026_10_09/pseudo`) 로 md5 · sha256 를 둘 다 다시 재요 (selftest).
   Cl · P 는 저장소에 UPF 가 없어서 `db/raw/b2o3_bo_stage9_dft_2026_11_20/dft_plan.json` 의 sha256 ↔ md5 짝 기록까지만이에요.
4. 실행 중 `.in` 이 그대로였는지는 '지금 `.in` = 봉인' 까지만 봐요. 런타임 라이브러리 sha256 은 옛 실행기가 안 적어서 몰라요.
5. 가림 전 원본 sha256 이 없어요 (402147 회수 블록이 안 남겼어요) — 회수 블록이 홈 경로만 가렸다고 믿어요.
6. 회수 폴더가 ibb 에서 push 된 그 커밋인지는 git 검토 몫이에요. 폴더를 `RAW_SHA256SUMS` 까지 다시 만들어 넣는 위조는 못 막아요.
7. 가린 회수 증명은 회수 블록 v2 가 그 자리에서 대조했다는 기록을 믿어요 (원본은 ibb 에만 있어요). 가림이 홈 경로 바꾸기뿐이었는지 다시 보지 못해요.
8. 영수증 · 사후 검사가 실행기가 쓴 것인지는 서명으로 보지 않아요. ibb 에서 누가 영수증을 다시 만들어 넣으면 v2 블록의 결속 확인도 통과해요 — PP 출처 검사 · 구 러너 폴더 거부는 그 둘레까지만이에요.
9. EXIT_LEFT 줄은 꼴만 보고, 남은 EXIT 파일이 있다고 거부하지 않아요 (실물은 '없음').
10. 끝-끝 시험 ⑤ 의 구 러너 양성은 흉내예요. 시험 속 가짜 홈의 `~/work/pseudo` 는 가짜 UPF 라서 회수 블록이 `PSEUDO_NOW=bad` 를 적고, 시험은 그 한 줄만 ok 로 바꾼 사본에서 양성을 봐요.
    진짜 양성은 ⑧ 이 저장소의 실물 회수 폴더 (0be078d00) 로 봐요 (§5) — 다만 실물은 그 한 폴더뿐이라, 그 폴더에 없는 QE 줄 꼴 (다른 잡 · 다른 QE 판) 은 몰라요.

## 5. 실물 회수본으로 확인 (커밋 0be078d00)

- 12-15 커밋 `0be078d00` 의 실물 회수 폴더 `db/raw/dem_req03_gb_relax_stage2_2026_12_15/gbrlx010_402147` (파일 20 개) 에 `legacy --dir … --check` 를 돌렸어요.
  허용 목록이 전부 통과했어요: sacct `402147|gbrlx010|FAILED|4:0` · `.batch FAILED 4:0` · 회수 2026-12-15T10:49:33Z · `PSEUDO_NOW ok` · PP `~/work/pseudo` · MD5 = 정본 표 (두 `.out`) · 봉인 `efee2118…` · RAW 전수 통과.
  남은 것은 '증명 파일 없음 (`--check` 는 쓰지 않는다)' 하나예요. 저장소에 쓴 것은 없어요.
- 임시 사본 (도구 · 봉인 입력 · manifest 가 가리키는 1 단계 자료 · 그 회수 폴더) 에서 `legacy --dir` → `prepare --rerun --from <회수 폴더> --tag 02_open_relax --out db/inputs/dem_req03_gb_relax_rerun_2026_12_15/010_0.25_r1` 를 돌렸어요.
  rc 0 · *"넘긴 좌표 마지막 다 쓰인 ATOMIC_POSITIONS (블록 79 · 뒤에 안 쓴 블록 0) · 다시 돌리기 1/1"* 이 나왔고, 사본 셋에서 바이트가 같았어요 (끝-끝 ⑧ 도 같은 값).
- 미리 본 값 (실제 저장소에서 낸 뒤 대조할 값): 증명 `legacy_parent_proof.json` sha256 `1b51c8cd…` · r1 폴더 `SHA256SUMS` sha256 `035ad112…`
  (`02_open_relax_r1.in` `0c00d163…` · `manifest.json` `fa1ce5d2…` · `R0.txt` `eefd53e5…`). r1 제출 블록의 `FILL_AFTER_PREPARE_RERUN` 자리는 채우지 않았어요 — 실제로 낸 폴더의 값으로 채워요.
- R0 는 부모 탐침값을 옮겨요 (`R0_SOURCE=parent_estimate` · NGPU=3 · 장마다 16.94 GB · 탐침 잡 401922) — 기존 길 그대로예요.
- `read --relax` (증명 전) 는 고치기 전 도구 (`8d571669c` 판 `d9fd4699…`) 와 지금 도구가 **JSON · 화면 · 오류 줄 바이트까지 같아요** (rc 0 · 01 R1 · R2 · E 줄 · 기하 통과 ·
  02 R1 못 넘음 — bfgs converged 없음 · 마지막 SCF 미수렴 · W_sep_relax 없음 · 실행기 상태 stopped · 대조 잡 · G2 · R0 통과 · DEM 입력 안 됨). 메인 세션이 고정 판으로 본 값과 같아요.
- 이 넷 (증명 없음 거부 · 손 사후 검사 거부 · read 바이트 동일 · 증명 → `prepare --rerun` → 새 입력) 을 끝-끝 시험 ⑧ 로 넣었어요. 실물 폴더를 증명 · 장부를 뺀 스냅숏
  (`RAW_SHA256SUMS` 로 확인) 으로 떠서, 실제 자리 (`db/raw/…/gbrlx010_402147` · 작은 나무) 에서 돌리고 두 sha256 (`1b51c8cd…` · `035ad112…`) 을 회귀 고정으로 대조해요.
  저장소에 증명 · 새 입력이 들어오면 그것과도 바이트로 대조해요. 새 입력 좌표는 시험이 실물 `02_open_relax.out` 에서 **따로** 읽은 마지막 다 쓰인 블록 (79/79 · 156 원자 · 원소 순서) 과
  1e-9 Å 안으로 같아야 해요 — 블록 78 과는 최대 0.0139 Å 차이라 이 검사가 블록을 가려요.

## 6. 시험 · 변이 (2026-12-15 · 클라우드 · root 계정)

| 시험 | 결과 | 비고 |
|---|---|---|
| `gb_relax_parent_proofs.py --selftest` | 112/112 | 양성 + 허용 목록 하나씩 어기기 (음성) |
| `gb_rigid_separation.py --selftest` | 52/52 · relax 261/261 · relax5 255/255 | 그대로 |
| 끝-끝 `test_gbrlx010_rerun_e2e.sh` | 60/60 (≈ 40 s) | ① 옛 실행기 → ② 402147 회수 블록 → ③ 오늘 거부 → ④ 구 러너 폴더 손 증명 거부 → ⑤ 구 러너 부모 증명 → ⑥ 현행 실행기 자식 + v2 → ⑦ 현행 실행기 부모 (가린 회수 증명) → ⑦' 영수증 기존 가드 음성 5 (§6-1) → ⑧ 실물 부모 7 (§5) |
| 끝-끝 `--mutate` M1 | 52/52 빨강 | 증명 모듈 가드 (`# LG · RD · RS-NN`) 를 하나씩 끄고 모듈 selftest |
| 끝-끝 `--mutate` M2 | 24/24 빨강 | 판독 도구 고리 24 곳을 하나씩 끄고 끝-끝 검사 전부 (③'–⑧) |
| `test_stage2_fetch_block_v2.sh` | 52/52 · `--mutate` 45/45 빨강 | v2 블록 · 링크 집 c04 · c06 (§2-2) · 변이 셋 더함 ('실제 경로 안 구함' c06 · '긴 것부터 순서 뺌' c04 · c06) |
| `test_run_gb_relax_ibb.sh` | root 107/312 · setpriv 312/312 | root 실패는 HEAD 판에서도 같아요 (root 가 pseudo_local 읽기 전용을 무시) |
| `test_stage2_gbrlx010_block.sh` | root 31/33 · setpriv 33/33 | 같은 까닭 |
| `test_stage2_gbrlx111_110_block.sh` | root 42/50 · setpriv 50/50 | 같은 까닭 |
| `test_gbrlx010_fetch_block.sh` | 37/37 | |
| `test_stage2_submit_blocks_v2.sh` | 146/146 | |
| `test_stage2_gbrlx010r1_block.sh` | 88/88 (≈ 11 s) · `--mutate` 57/57 빨강 | §11 — 고치기 전 80/81 (실패 1 = 구조 대조: r1 블록 not found 줄에 v2 의 `libcuda.so.1` 예외가 없었어요 · HEAD 도구로도 같은 1 개) |
| `test_theta_v1_block.sh` | 지금 문서로는 빨강 (✗ 24 · 중간에 멈춤) | θ V1 블록이 `gb_rigid_separation.py` sha256 `d9fd4699…` 를 박았어요 (커밋 e04a1ce08 판 문서 · 시험 92 칸). 블록 핀만 새 값으로 바꾼 사본 문서로 92/92 (12-15 앞 판에서도 HEAD 도구 83/83 · 핀 바꾼 사본 83/83) |
| 하네스 `gb_relax_mutations.py --target py` (setpriv) | 좁힌 변이 287/318 빨강 · 표본 42/55 | §6-1 — 변이 없는 기준 = 초록 (79 s) |

### 6-1. 하네스 변이 (전수 대신 좁혔어요)

- 전수 (py 2169 개 · 손 218 + 자동 1951) 는 안 돌렸어요. 줄인 까닭 (코드 규율 '범위를 줄였으면 한 줄'):
  ① 하네스 자동 변이는 NEW_FUNCS 안 함수에만 걸려요. 새 고리 함수 여섯 (`_parent_proof_call` · `_legacy_mode` · `_redaction_ok` · `_out_reasons` · `_pp_source_reasons` · `_legacy_parent_carried`) 과
  `_verify_step_postcheck` 는 그 밖이라 전수로 돌려도 안 걸려요 — 새 고리는 끝-끝 M2 (24) 가, 증명 모듈 가드는 M1 (52) 이 덮어요.
  ② 하네스가 걸 수 있는 함수 가운데 이번에 바뀐 것은 `_check_runner_status` 하나예요. ③ 전수 한 번이 이 기계에서 ≈ 5 h 예요 (변이 하나 ≈ 28 s · -j 3).
- 돌린 것 (지금 판 · setpriv · -j 3):
  - 표본 55 개 (번호 0 부터 40 칸마다): **42/55 빨강** (정상 실패 18 · 예외 크래시 24). 초록 13 개는 **전부 HEAD 판 (고치기 전 도구 · 같은 이름 변이) 에서도 초록**이에요 —
    손대지 않은 함수들이에요 (`_ps_bond_graph` · `_has_later_ionic_trace` · `prepare_cscan` · `r0_fill` 2 · `parse_relax_out` 2 · `_verify_legacy_proof` · `_check_runner_status` 의 `--legacy_proof` 길 · `_read_stress` · `_read_cscan` · `read_relax` 2).
  - 좁힌 변이 318 개 (`_check_runner_status` 자동 100 전부 + 손 218 전부): **287/318 빨강** (정상 실패 226 · 예외 크래시 61). 초록 31 개도 **전부 HEAD 판에서 초록** (기존) 이에요.
    바뀐 줄에 걸린 자동 변이 (#1337 `if lg is not None` 뒤집기) 는 빨강이에요.
  - 초록 31 의 갈래: `--legacy_proof` 손 증명 길 (FO P0-2) 12 · 옮겨 온 부모 manifest `rerun.of` 대조 8 · 영수증 IN · OUT · PP · 오염 표지 6 · 실행기 상태 mode · note 2 · 손 변이 FF P0-2 · P0-3 · P0-4 셋
    (힘 원자 번호 연속 · c-scan 출력 셀 신원 · 부모 R0 `parent_estimate` 표지).
- 끝-끝 시험으로 다시 본 것 (거울 나무 — 저장소는 안 건드리고 그 변이를 끼워 끝-끝 시험 전부): 영수증 · 상태 8 개 가운데 처음엔 2 개 (#1368 옮겨 온 OUT 조건 · #1354 mode) 만 빨강 →
  ⑦' 음성 5 칸 (자식 영수증 IN · 부모 영수증 IN · PP · 부모 PP 목록 ≠ 자식 · 부모 오염 표지) 을 더해 **7/8 빨강**. 남은 #1322 는 note 글만 바꿔요 (pass · mode 는 그대로).
  옮겨 온 부모 manifest `rerun.of` 대조 8 개 (#1380 · 1397 · 1403 · 1404 · 1406 · 1410 · 1411 · 1413) 는 끝-끝에서도 **8/8 초록** (60/60) 이에요 — 끝-끝 고리에 옮겨 온 부모의 manifest 를 바꾸는 경우가 없어요.
  HEAD 에서도 초록 (기존 틈) 이라 이 고침의 회귀는 아니에요 — 메울 경우 (자식 manifest `rerun.of.dir` · `manifest_sha256` 을 바꾼 음성) 는 따로 넘겨요.
- 안 메운 것 (기존 · 이 고침과 무관 · 같은 판독 길이라 따로 메울 일): `--legacy_proof` 길 12 (끝-끝도 그 길을 안 타요) · 손 FF 셋 — 하네스 배터리 (selftest · 봉인 재현 · 실행기 시험) 에 그 음성 칸이 없어요.
  12-09 전수 (778/795) 뒤로 NEW_FUNCS 가 늘며 쌓인 것으로 보여요.

## 7. 바뀐 파일 · sha256

| 파일 | 전 (HEAD) | 뒤 |
|---|---|---|
| `tools/wad/gb_rigid_separation.py` | `d9fd4699…` | `472621e6…` |
| `tools/wad/test_gbrlx010_rerun_e2e.sh` | `1a3cdb0d…` | `511306ba…` |
| `tools/wad/gb_relax_parent_proofs.py` | (새 파일) | `f792222a…` |
| `tools/wad/test_stage2_fetch_block_v2.sh` | (새 파일) | `282fd264…` |
| `kb/projects/dem_req03_stage2_fetch_block_v2_2026_12_15.md` | (새 파일) | `f58b848c…` |
| `kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md` (§11) | `deef125a…` (HEAD · 작업 트리엔 그 전에 다른 작업의 v2 꼴 고침이 있었어요) | `f2b33e2a…` |
| `tools/wad/test_stage2_gbrlx010r1_block.sh` (§11) | `186f1d4d…` (HEAD · 같음) | `8cab9357…` |
| 이 문서 | (새 파일) | — |

## 8. 리뷰에 물을 것 (반박 두 곳 — Codex · agy 에 같은 요청서)

1. 구 러너 길은 사후 검사보다 약해요 (sha256 대신 MD5 · 런타임 sha256 없음 · 실행 뒤 입력 · PP 대조 없음). Codex GI (c) 의 '실패 부모 승계 GO' 는 사후 검사 길을 전제했어요. 이 증거 수준으로 402147 의 02 좌표 승계를 받아도 되나요?
2. sacct 가 없으면 거부 (닫힌 쪽) 하고, 하위 단계는 `COMPLETED 0:0` 만 받아요. 실물엔 `.batch` 한 줄뿐이었어요. 너무 좁거나 너무 넓은 곳이 있나요?
3. 정본 MD5 표에서 Cl · P 는 저장소 UPF 없이 b2o3 `dft_plan.json` 의 짝 기록에 기대요. 충분한가요?
4. EXIT_LEFT 를 꼴만 보고 값으로 거부하지 않아요. 남은 EXIT 파일이 있으면 거부해야 하나요?
5. PP 출처 검사 (§2-3) 는 행동 변화예요. 빈틈 (PP 줄 없는 출력은 안 봄) 이나 과잉 거부가 있나요?
6. 구 러너 폴더 판별을 'collect_402147.txt 나 증명 파일이 있다' 로 했어요. 둘 다 빼고 현행 실행기 폴더인 척하는 길은 PP 출처 검사가 막아요 (끝-끝 ④ d2b · ⑥ a7). 다른 우회가 있나요?
7. 가린 회수 증명은 v2 블록의 기록을 믿어요. 받는 키를 `OUT_SHA256` 하나로 둔 것 · RAW 전수 · 출력 실제 경로 검사로 충분한가요?
8. 증명은 받을 때마다 다시 내서 바이트로 대조해요. 그래서 도구 판이 바뀌면 (머리말 · `rule` · `cannot_prove` 글) 증명을 다시 내야 해요. 이 민감도가 맞나요?
9. 회수 뒤 도구가 쓰는 3 파일 (증명 · `rerun_ledger.json` · `stress_ledger.json`) 은 RAW 목록 밖이에요. 이 셋을 지우거나 바꾸면 판독 (특히 다시 돌리기 한도) 에 빈틈이 생기나요?
10. 영수증을 ibb 에서 다시 만들어 넣는 것은 못 막아요 (서명 없음). 이 위협 모델로 받아도 되나요?
11. v2 블록은 논리 홈 (`$HOME`) 과 실제 경로 (`pwd -P`) 둘만 긴 것부터 가려요. 링크가 여러 겹이거나, 실행기 · 도우미가 그 둘 말고 다른 꼴 (중간 링크 경로) 을 찍는 길이 있나요?
    남으면 누출 검사 (홈 경로 둘 · 계정 낱말 · IPv4) 가 회수를 멈춰요 — 계정 이름이 든 다른 경로도 계정 낱말 검사에 걸려요. 계정 이름이 없는 중간 경로는 못 잡아요.

## 9. 결과 전 개정 자리 (만들지 않았어요)

- 결정 `D-2026-12-15-dem-req03-gbrlx010-rerun-r1` (active) 의 근거는 *"카드에 이미 있는 길 (개정 6 ② · Codex GI (c) '실패 부모 승계 GO') 이라 새 코드 · 새 반박 없이 바로 잇는다"* 예요.
  이 고침으로 그 전제가 깨졌어요 — 새 모듈 · 새 판독 길이 생겼고, 실패 부모를 사후 검사보다 약한 증거로 받아요.
- 그래서 r1 입력을 내기 전 (결과 전) 에 사용자가 정할 자리가 있어요.
  ① 이 고침을 반박 두 곳에 보내고, 회신을 본 뒤 결정에 개정을 달고 잇는다.
  ② 구 러너 부모를 받지 않고 010 을 현행 실행기로 처음부터 다시 돌린다 (402147 벽시계 516010 s ≈ 6.0 일 · 카드의 R1 다시 돌리기 길과 다른 길이라 그것도 개정이 필요해요).
  ③ 그 밖.
  권고: ① — 01 은 실물에서 R1 을 넘었고 허용 목록이 실물에서 다 통과했어요. 다만 받을지는 §8 의 1 번 회신에 달렸어요.
- 개정 항목 · 결정 원장 · 허브 §21 은 내가 안 썼어요.

## 10. 메인 세션에 넘길 것

- θ V1 블록 (`kb/projects/dem_req03_theta_v1_ibb_blocks_2026_12_15.md` 79 · 102 줄 · e04a1ce08 판) 이 옛 sha256 `d9fd4699…` 를 박고 있어요. 이 고침을 커밋하면 θ 블록이 ibb 에서 핀 대조로 멈춰요 —
  θ V1 을 다시 낼 때 (412113 거부 뒤) 핀을 새 값 `472621e6…` 으로 바꿀지, 이 고침의 `gb_rigid_separation.py` 커밋을 θ V1 뒤로 미룰지 정해요 (블록 문서와 GK 증거 핀은 안 건드렸어요).
- 하네스 `gb_relax_mutations.py` 의 COPY 목록에 증명 모듈이 없고 새 고리 함수는 NEW_FUNCS 밖이에요 — 하네스로는 새 고리에 자동 변이가 안 걸려요 (끝-끝 M2 · M1 이 덮어요).
  하네스 초록 가운데 기존 것 (§6-1 '안 메운 것') 은 따로 메울 일로 넘겨요.
- 메인 세션 판독 기록 (`db/raw/…/gbrlx010_402147_read_2026_12_15/read_relax.json` · d9fd 판) 과 지금 도구의 `read --relax` 가 바이트로 같아요 (JSON · 화면) — 끝-끝 ⑧ 이 그 기록이 있으면 대조해요.
- 하네스 · 실행기 시험을 root 로 돌리면 가짜 빨강이 나와요 (pseudo_local 읽기 전용) — `setpriv --bounding-set -dac_override,-dac_read_search,-fowner` 로 돌려요.
- 실제 증명 · r1 입력 내기는 메인 세션 몫이에요 (§5 의 미리 본 값과 대조).

## 11. r1 제출 블록 ① 표시 가림 (12-15 메인 세션 추가 요청)

- 까닭: 12-15 ibb 에서 111 블록 (v2) ① 의 ✓ 줄이 libmpi 를 계정 이름이 든 실제 경로로 찍었어요 — HOME 이 링크라 ldd 가 실제 경로를 주는데, 가림이 `case "$LM" in "$HOME"/*)` (논리 경로) 하나였어요.
  010r1 블록 (`kb/projects/dem_req03_gbrlx010r1_submit_block_2026_12_15.md`) 에 같은 줄이 있었어요.
- 고친 꼴 (✓ 줄 하나): `HP=$(cd "$HOME" 2>/dev/null && pwd -P) || HP=$HOME; case "$LM" in "$HOME"/*) LM="~/${LM#"$HOME"/}";; "$HP"/*) LM="~/${LM#"$HP"/}";; esac`.
  논리 경로를 먼저 봐요 — 둘이 다르면 실제 경로는 논리 경로 아래에 올 수 없어서 (그러면 링크를 지나야 해서 '실제' 가 아니에요) 이 순서가 '긴 것부터' 와 같아요. `cd` 가 실패하면 HP = HOME (빈 HP 가 모든 절대 경로를 `~/` 로 바꾸는 길을 막아요 · root 시험으로는 그 길을 못 타요).
- 같은 김에 not found 줄을 111 · 110 블록 v2 와 글자 그대로 맞췄어요 (`libcuda.so.1` 예외 + ✓ 줄의 `$CU` 꼬리 · v2 의 두 줄을 그대로 옮김). r1 시험의 구조 검사 '잡 환경 검사 넷 = v2 글자 그대로' 가 이것 때문에 빨강이었어요 —
  r1 문서는 09:57 에 v2 꼴로 고쳐졌고, v2 의 libcuda 예외는 그 뒤 (10:12) 에 들어갔어요. 요청 밖이라 따로 적어요 (되돌리려면 그 두 줄과 c26g–i · 변이 넷만 빼면 돼요).
- 시험 (`tools/wad/test_stage2_gbrlx010r1_block.sh`): 81 → **88/88** — 경우 여섯 더함: c26g · c26h · c26i (v2 시험과 같은 libcuda 경우) ·
  c27 (링크 HOME · 진짜 ldd 출력의 논리 HOME 을 실제 경로로 바꾸는 가짜 ldd · 그 가짜가 정말 실제 경로를 주는지 먼저 확인) · c27b (LD 가 실제 경로 · 진짜 ldd) · c27c (LD 가 논리 경로 · 진짜 ldd).
  링크 경우는 ✓ 줄 전체가 `… ldd not found 0 · libmpi ~/apps/fakempi/lib/libmpi.so.40` 이고 블록 출력 어디에도 실제 경로 · 그 폴더 이름 (`zz_acct_…`) · 논리 HOME 이 없는지 봐요.
- 변이 49 → **57/57 빨강** — 더한 여덟: libcuda 넷 (v2 시험과 같은 꼴) · 실제 경로 가림 빼기 (c27 · c27b — 빼면 ✓ 줄에 실제 경로가 그대로 나와요, ibb 에서 본 꼴) · `$HOME` 가림 빼기 (c27c) · `pwd -P` → `pwd` (c27b).
- 블록 핀은 시험에 없어요 (sha 고정 없음). 블록 본문 sha256 (울타리 안) = `d1b4c6d3…`.
- 메인 세션 몫: 111 · 110 블록 v2 (`kb/projects/dem_req03_stage2_submit_blocks_v2_2026_12_15.md` 75 · 118 줄) 은 안 고쳤어요 — 위 꼴을 `{ case "$LM" in "$HOME"/*) LM="~/${LM#"$HOME"/}";; esac; echo` 자리에 그대로 넣으면 돼요.
  v2 시험에 c27 · c27b · c27c 와 변이 넷을 옮기면 같은 그물이에요. 못 하는 것: 링크 한 단만 · 중간 폴더 링크 · HOME 밖 계정 이름 경로 (예: 스크래치) 의 libmpi 는 그대로 찍혀요 (화면에만 · 저장소엔 안 남아요).
