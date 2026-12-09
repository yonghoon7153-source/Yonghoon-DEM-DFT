# 믹서 B2 다중 시드 n = 3 판독 블록 (12-08 · ibb · partition cpu · qos cpu-60 · 개발 자료)

> **무엇** — B2 다중 시드 확인 연구 (시드 15485863 · 86028121 · 104395301 · 시드마다 U = AM 입력 점착비 0.1 · C = 1.0) 의 등록된 n = 3 판독을 ibb 에서 Slurm 잡 하나로 돌리는 블록이다.  1저자 12-08 결정 = 먼저 등록 관측기 확인 → 판독 블록 (시험 먼저) → agy 짧은 반박 → 1저자 실행 (진행 기록 12-08 *[믹서 B2 · 결정]* 줄).
> **지킨 것** — 이 블록을 만드는 동안 실제 자료의 혼합도 · 군집 · 접촉 값을 계산 · 출력 · 열람하지 않았다 (시험은 SYNTHETIC 12 원자 프레임만).  잡을 내는 명령은 `start` 하나 · 잡을 취소하지 않는다 · 자동 재시도 없음 · `b2_report.tar.gz` 는 해시만 보고 열지 않는다 · 화면에는 완료 줄 · 상태 코드 · sha256 만 나온다 (값은 출력 파일에만) · 출력에 서버 경로 · 계정이 들어가지 않는다.
> **이 폴더** — `mixer_b2_readout.py` (도구) · `mb2read.sh` (감싸개 · conda `myenv` 또는 `MB2READ_PY`) · `make_block.py` (블록 생성기) · `block.txt` (md5 게이트 블록) · 시험 = `scripts/test_mixer_b2_readout.py`.

## 1. 등록 관측기 — 확인 결과

| 확인 | 결과 | 근거 |
|---|---|---|
| 등록이 이름한 관측기 | `scripts/mixer_precal_observe.py` · sha256 bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710 | 사전등록 7 번 줄 (`docs/reviews/mixer_b2_multiseed_20261202/preregistration.md` · 이 줄의 경로 · sha 는 ASCII 라 안 깨졌다) |
| 리포의 그 파일 | 같은 sha256 | 지금 `scripts/` |
| 11-24 단일 시드 짝 판독과 같은가 | 같다 — 11-24 판독도 이 관측기 + 의존 8 개 = "9 파일 관측기" 로 돌았다 (FR13 · FR30 · L020 판독도 같은 관측기 sha) | `docs/reviews/mixer_b2_pair_return_20261124/README.md` · `docs/reviews/mixer_b2_prereg_20261124/pair_readback.md` |
| 의존 8 개 (관측기가 같은 폴더에서 묶어 읽는다) | 승인 B 묶음 값 = `docs/data/mixer_e0_pilot_20261116_return/receipt.json` 의 `observer_modules_sha256`.  지금 `scripts/` 의 7 개는 같고 **`make_mixer_resume.py` 만 다르다** (12-08 재개 도구 판 2 로 고쳐짐 · 승인 값 b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e) | 이 블록은 9 파일을 묶어 보낸다 — 8 개는 `scripts/` · `make_mixer_resume.py` 는 커밋 `974181de3` 의 바이트 (승인 값과 같음) |
| 관측기가 MIXER_B2_* 이름을 아는가 | **모른다** — `validate_case` 는 첫 8 PRECAL 케이스만 받는다 (`scripts/mixer_precal_prepare.py`) | 이 블록은 11-24 시드 짝 · 사다리 설계와 같은 꼴로 **케이스 결속만** 바꾼다: PRECAL_R1_B2_<U·C> 기준 기하 + 팔 시드 · 팔 덱 / 메타 = 커밋된 release.json 의 자산 sha256 · 메타 seed = 팔 시드 (`docs/reviews/mixer_b2_seed_pairs_20261124/readback.py` · `docs/reviews/mixer_ladder_pair_20261124/observer_binding.py`).  등록 문서는 이 결속을 이름하지 않는다 → agy Q1 |
| 관측기가 재개한 팔을 받는가 | **받지 않는다** — `_log_contract` 가 `read_restart` · `RESUME_STEP` 이 있는 로그를 거부하고 네 run 의 Loop 줄을 다 요구한다 · 관측기 자신의 한정어도 *"fresh-run first-eight observation only; no resume"* | 재개한 세 팔의 원 `log.liggghts` 는 TIMEOUT 으로 넷째 run 이 끊겼고 재개 로그는 `read_restart` 로 시작한다 → 덧붙임 §5 는 이 로그 계약을 다루지 않는다 → **RLC-1 (§4) = 1저자가 정할 규칙** (`--resumed-log`) |
| 혼합지수 M | 이 판독의 등록 지표가 아니라 계산하지 않는다 (E0 기준 폴더 불필요) | 사전등록 §3 · `ladder.md` §3 의 주지표 = 두 접촉 분율 |

## 2. 순서 — 블록 하나 + 한 줄 명령

0. **블록 옮기기** — `block.txt` 는 약 413 KB (관측기 9 파일이 base64 로 들어 있다) 라 붙여넣기 대신 파일로 옮긴다 (DEM1 인계 §2 의 파일 전달 꼴): WSL 에서 `scp -P <포트> docs/reviews/mixer_b2_multiseed_20261202/readout_block/block.txt <사용자>@<주소>:~/block_mb2read.txt` (주소 · 포트 · 사용자는 리포에 적지 않는다).  ibb 에서 `md5sum ~/block_mb2read.txt` = d144084150882a598088c1cce9048e97 (이 커밋의 block.txt) 인지 본 뒤 `bash ~/block_mb2read.txt`.
1. 블록 = 첫 줄 `set +H` → `~/mixer_b2_readout_20261208/` 에 도구 · 감싸개 (글) · `observer.tgz` (base64) → 세 파일 md5 → `observer/` 에 풀기 → 아홉 모듈 md5 → **모두 맞을 때만** `bash ~/mixer_b2_readout_20261208/mb2read.sh check` (읽기만).  하나라도 다르면 `⛔ 붙여넣기가 깨짐 (md5 다름)` 만 찍고 아무것도 돌리지 않는다.
2. `check` 화면 (값 없음): `CHECK_ARM` 여섯 줄 (역할 · 시드 · fresh/resumed · 잡 · W9 · 분류 · 묶음 MB) · `CHECK_SOURCE` (파도마다 `source.tar.gz` · 보고만) · `CHECK_ENV` (python · numpy · scipy · 관측기 9) · `CHECK_QUEUE` (같은 이름 잡 · cpu-60 사용 코어) · `CHECK_DISK` · `CHECK_RULES` · 끝 줄 `CHECK_OK arms=6` 또는 `STOP codes=…`.
3. **1저자가 규칙 셋을 정한 뒤** (§5) 한 줄:
   `bash ~/mixer_b2_readout_20261208/mb2read.sh start --b2s3c <ga|na> --resumed-log <none|rlc1> --count-rule <observer|registered3>`
   → check 를 다시 하고 · 같은 이름 잡 (`mxb2read`) 이 없고 · cpu-60 사용 + 6 ≤ 60 일 때만 잡 하나: `sbatch --parsable --no-requeue --partition=cpu --qos=cpu-60 --nodes=1 --ntasks=1 --cpus-per-task=6 --time=0-06:00:00 --job-name=mxb2read`.  화면 `START_OK job=<번호> run=~/mixer_b2_readout_20261208/runs/<시각>_1 rules=…`.  두 번째 `start` 는 거부 (`previous_run`) — 다시 하려면 `--again` (새 시도 폴더 · 앞 시도를 적는다).
4. `bash ~/mixer_b2_readout_20261208/mb2read.sh status` → `STATUS job=… state=… arms_done=k/6`.  끝나면 `show` → `READOUT_ARM` 여섯 줄 (상태 · 코드 · 자격) · `READOUT_PAIRS valid=k of=3 aggregate=THREE_SEED_PAIRS|NEED_THREE_VALID_SEEDS` · 출력 파일 sha256 · `OUT_TGZ <sha256> ~/…/out.tgz`.
5. **돌려받기** = `out.tgz` 파일 하나 (수십 KB) 를 WSL 로 옮겨 Claude 세션에 올린다.  값은 그때 처음 연다.

- 잡 안: 여섯 팔을 6 프로세스로 나란히 (팔마다 1 코어 · `OMP_NUM_THREADS=1`).  팔마다 실행 시간 한도 5 시간 15 분 (넘으면 그 팔만 `TECH process` 로 적고 집계는 한다).  준비 공간 = 팔마다 101 프레임 사본 (약 3 GB [추정]) · 팔이 끝나면 지운다.

## 3. 팔마다 판독 자격 (잡 안 · 하나라도 어긋나면 그 팔 = TECH · 값 없음)

| 단계 | 보는 것 | 코드 |
|---|---|---|
| 찾기 | `$HOME` 아래 깊이 6 · `arms/<팔>/MIXER_B2_<팔>` + 같은 뿌리의 `release.json` (pin 489e0f0e62c3b70df66b335038cb26726f3a2e24 · 팔 비 · 원 잡 번호 = `submission.json`) 이 정확히 하나 | `missing` · `ambiguous` |
| 출시 | release.json 의 pin · arms · seed · wave · fr · NP · dump_every · 234 · 평가 창 · t0 · prereg · files = 커밋된 파도 release (`docs/reviews/agy_supp_20261206/04_mixer_b2/` · B2S4 묶음 release) | `release` |
| 회수 기록 | fresh 팔 = `arms/<팔>/return.json` · 재개 팔 = `arms/<팔>/resume_20261208/return.json` — directory · archive_hashes 를 뺀 기록 = 커밋된 영수증 (fresh = 위생 정제 collection json · 재개 = `docs/data/mixer_b2_resume_return_20261208/<팔>/return.json`) · directory · archive_hashes = 영수증 | `record` · `pointer` |
| 묶음 | 회수 폴더 `SHA256SUMS` 두 줄 = 영수증 · `b2_report.tar.gz` sha256 = 영수증 (열지 않음) · `b2_full_result.tar.gz` 를 **한 번 읽으며** sha256 = 영수증 (풀어 쓴 바이트 = 해시한 바이트) | `sums` · `collection` · `archive_hash` |
| 프레임 | `post/` = 정확히 `mix_<k·32976>.liggghts` (k = 1–234) — 빠짐 · 남는 것 · 다른 표기 (앞 0) · 같은 step 둘 · post 밑 다른 파일 = 거부 · 234 장 모두 sha256 (목록 해시) · 34 번 + 134–233 번 101 장만 꺼낸다 · 관측기가 읽은 101 장 sha256 = 묶음 목록 | `frame_set` · `archive_member` |
| 입력 | in.mixer · deck_meta.json · Drum/Front/Back.stl = release 자산 · job_start.json (원 잡 · 케이스) · fresh: job_end.json (잡 · rc 0 · end_unix = 기록) · 재개: job_start/end.resume.json (재개 잡 · rc 0 · end_unix = 기록) · in.resume · resume_receipt.json sha256 = 재개 기록 · 체크포인트 · 목표 step · 원 잡 장 수 = ⌊체크포인트 / 32976⌋ · 원 잡 job_end.json 이 있으면 원 잡 번호만 대조 (보고) | `deck` · `meta` · `stl` · `job_record` · `resume_record` · `control_file` |
| 관측기 | 등록 관측기 9 파일 sha256 = 승인 값 · 부트 · 묶은 다이제스트 = 승인 값 → 관측기 `_load` 그대로 (덱 계획 · t0 34 · 창 134–233 · 로그 계약 · 덤프 · D13 ID/type/반경 · 101 장 불변) — 케이스 결속만 바꿈 (§1) · 로그: fresh = 등록 계약 · 재개 = `--resumed-log rlc1` 일 때만 RLC-1 (§4) | `observer` · `log_contract` · `rlc1_log` |
| 산술 | 100 장 각각 관측기 `frame_quantities` → 두 분율의 정수 분자 (분모 = 관측 SE 수 · 모든 장 같아야 함 · 군집 분자 = SE − 외톨이 수) · 좌표 정밀도 lo/hi 분자 · 관측기 `bin_summary` 평균 = 정수 재계산 (상대 1e-14) | `arithmetic` |
| 자격 (집계) | 등록 §2 + 덧붙임 §5: 스케줄러 COMPLETED 0:0 · runner_rc 0 · 234 · 정확한 이름 · 오류 없음 · 잡 번호 일치 · W9 LIVE_TERMINAL_MATCH + COMPLETE (재개 팔 = 재개 잡 회수의 값) · B2S3C 의 RECOVERY_ONLY = `--b2s3c` 대로 · 재개 표지 · 시험 PASS · 원 묶음 = TECH_MISSING_TIMEOUT · `--count-rule registered3` 이면 관측 수 = (99,158 · 134 · 708) | `eligibility_code` |

- 시드 짝 = 같은 시드 U · C 둘 다 자격 · 시드 · 비 · 역할 일치 · 같은 100 step · 같은 관측기 다이제스트.  하나라도 빠지면 그 시드 = `MISSING` (표에 남긴다 · 다른 시드로 바꾸지 않는다).
- 세 시드가 다 있을 때만 n = 3: 시드별 C−U (정확한 분수 · %p) · 산술평균 · 표준편차 (분모 2) · 95 % 대응 t 구간 (t 4.30265 · 등록 §3 숫자 · 정확한 분위수 4.302652729696142 구간도 함께) · 두 방향 규칙 (군집 상단 ≤ −2.0 %p · AM 접촉 하단 ≥ +2.0 %p 동시 · `ladder.md` §3) · 지표마다 범주 (practical · direction_only · includes_zero · opposite) · 경계 1e-9 안이면 표지.  셋이 안 되면 `NEED_THREE_VALID_SEEDS` (구간 없음 · 시드별 값과 결측은 남김).

## 4. RLC-1 — 재개한 팔의 로그 규칙 (`--resumed-log rlc1` 일 때만 · 1저자가 정할 규칙)

등록 §2 의 `log.liggghts` 계약 (`run 1 / 560606 / 560606 / 6595382` 완결) 을 재개한 팔의 두 로그에 나눠 적용한다.  관측기의 줄 꼴 (thermo 머리 · 다섯 칸 행 · Loop 줄 · ERROR 낱말 규칙) 을 그대로 쓴다.

1. **원 `log.liggghts`** — 넷째 thermo 표 앞까지의 글에 **관측기의 등록 계약 그대로** (run 셋 1 · 560606 · 560606 · 삽입 보고 · ERROR 는 덱 주석 메아리만 · `read_restart` / `RESUME_STEP` 없음) → 넷째 표는 행만 (다섯 칸 · 유한) · 첫 행 = 회전 시작 step 1,121,213 · step 증가 · run 합 7,716,595 미만 · 원자 수 = 셋째 run 끝 · Loop 줄 없음 (잘린 run).  개행 없이 끝난 마지막 조각 줄은 버리고 그 길이를 적는다 (TIMEOUT 때 버퍼가 날아감 · 12-08 세 로그 모두 6,830,000 에서 끝남).
2. **`log.resume.liggghts`** — `RESUME_STEP <n>` 줄 하나 · n = 체크포인트 · `read_restart <파일>` 명령 메아리 하나 · 파일 = 체크포인트 파일 (`  read_restart CPU = …` 같은 안내 줄은 메아리로 세지 않는다) · thermo 표 하나 (RESUME_STEP 뒤) · 행 = 체크포인트 → 7,716,595 · 원자 수 = 원 로그의 값 · Loop 줄 하나 = (7,716,595 − 체크포인트) step · 같은 원자 수 · ERROR 낱말은 in.resume 주석 메아리만 · 삽입 fix 없음.
3. **`in.resume`** — `read_restart <체크포인트 파일>` 하나 · `run 7716595 upto` 하나 · `create_box` 없음 (sha256 = 재개 기록).
- 원 로그는 체크포인트 앞에서 끝날 수 있다 (B2S3U · B2S4U = 6,830,000 < 7,000,000 · 7,200,000) — 그 사이는 덤프 · restart 머리 · 시험 잡 G1–G3 (재개 기록) 이 맡았고 RLC-1 은 그 구간을 로그로 다시 보지 않는다 (한정).
- RLC-1 은 등록된 fresh-run 계약이 아니다 — receipt 의 `log_rule` 에 `RLC-1` 로 적힌다.

## 5. 1저자가 정할 것 — 결과를 열기 전 (세 깃발 · 기본값 없음 · 빠지면 `start` 가 `rules_missing` 으로 멈춘다)

| 깃발 | 뜻 | 기록 상태 | 권고 |
|---|---|---|---|
| `--b2s3c ga \| na` | 덧붙임 §5 의 (가) 원 규칙대로 결측 (B2S3 쌍 없음 → n = 3 불가) · (나) RECOVERY_ONLY 를 `post_runtime_matches = true` 조건으로 받음 (B2S3C 기록 = true · 이 규칙은 B2S3C 에만) | 진행 기록 12-08 = *"Q5 B2S3C = 덧붙임으로 받음 (234 장 · RECOVERY_ONLY)"* · *"덧붙임 = 1저자 비준 (… start 전)"* — 그러나 덧붙임 파일은 머리 "1저자 비준 전" · §8 비준 칸 빈칸 · (가)/(나) 글자는 어디에도 없다 | (나) 를 한 줄로 확인받고 `na` — 진행 기록의 "받음" 이 (나) 로 읽힌다 |
| `--resumed-log none \| rlc1` | 재개한 세 팔의 로그 계약 — `none` = 등록 관측기 그대로 (세 팔 TECH → n = 3 불가) · `rlc1` = §4 | 덧붙임 §5 가 다루지 않은 빈칸 (새 규칙) | `rlc1` — agy 반박 뒤 1저자 비준 한 줄 |
| `--count-rule observer \| registered3` | 상별 관측 입자 수 — `observer` = 관측기 D13 (처음 결손 0–10 · ID 1..N · 101 장 불변) + 모든 장 SE 수 같음 · `registered3` = 더해서 관측 수 = 사전등록의 (SE 99,158 · AM_P 134 · AM_S 708) | 사전등록 14 · 27 번 줄의 세 수는 개발 시드 32452843 의 **관측** 값이다 (`docs/reviews/mixer_b1_pair_return_20261122/README.md` 12 번 줄 · 계획 값은 AM_P 143 · AM_S 699 · SE 99,158 = 이 블록 `selfcheck`) — NP 20 삽입의 상별 분배는 시드마다 다를 수 있다 [추정] | `observer` (세 수는 팔마다 보고 · `counts.equal_registered`) |

## 6. 출력 (`runs/<시각>_<시도>/out/` · `out.tgz`)

| 파일 | 안 |
|---|---|
| `arms/<팔>.json` | 상태 · 코드 · 이유 · 묶음 sha256 · 234 프레임 목록 해시 · 쓴 101 장 sha256 · 입력 파일 sha256 · 재개 정보 · 로그 계약 결과 (native · RLC-1) · 관측 / 계획 / 등록 입자 수 · (id, type, radius) 정준 해시 · 100 장 정수 분자 표 (step · 군집 · 접촉 · lo/hi) · 관측기 다이제스트 |
| `readout.json` | 규칙 · 팔마다 자격 · 시드 짝 (U % · C % · C−U %p · 정확 분수 · 부호 · 등록 방향 · 프레임 차 SD · 정밀도 범위 · 같은 id/type/radius 여부) · n = 3 집계 · 이 판독에 없는 것 · 한정어 |
| `receipt.json` | 도구 sha256 · 규칙 · 시도 · Slurm 잡 · 코어 · 시각 · python / numpy / scipy 판 · 관측기 다이제스트 · 등록 관측기 이름 · sha · 팔마다 상태 · 묶음 · 목록 해시 · 회수 기록 sha · 파도 `source.tar.gz` 보고 · 원 TIMEOUT 묶음 보고 |
| `SHA256SUMS` | out/ 파일 전부 |

- 값이 있는 곳은 `readout.json` 과 `arms/*.json` 뿐이다.  화면 (`check` · `start` · 잡 `slurm.out` · `status` · `show`) 에는 소수점 숫자가 없다 (시험 G7 · G8).
- 출력에 `$HOME` 경로 · 사용자 이름 · `resume_receipt.json` 의 `run_dir` 가 들어가지 않는다 (쓰기 전 검사 · 시험 G9).  `plan.json` (잡이 읽는 절대 경로) 은 `out/` 밖이라 돌려받지 않는다.

## 7. 시험 (`python3 scripts/test_mixer_b2_readout.py [--python <3.8>]`)

- 시험 먼저 커밋 — 도구 · 생성기 없을 때 **0/34** (충돌한 묶음은 하나씩 실패로 셈).
- 도구 뒤 **76/76** (도구 = Python 3.11.18 · numpy 2.4.6 · scipy 1.17.1) · **76/76** (도구 = Python 3.8.20 · numpy 1.24.4 · scipy 1.10.1).  전부 SYNTHETIC (가짜 `$HOME` · 12 원자 덤프 · 가짜 sbatch / squeue / sacct).
- 묶음: B 블록 (`set +H` · 느낌표 없음 · md5 게이트 · 붙여넣기 손상 거부 · 9 모듈 설치) · G 정상 (여섯 팔 · 세 짝 · 시험 안 **독립 재계산** = 정확 분수 · t 구간 · 두 방향 규칙 · 화면에 값 없음 · 출력에 집 경로 없음 · out.tgz 결정적) · R 규칙 (빠진 깃발 · 모르는 값 · `ga` · `na` + post_runtime_matches false · 다른 팔의 RECOVERY_ONLY · `none` · `registered3`) · F 프레임 (233 · 235 · 바뀐 바이트 · TIMESTEP 머리 · 앞 0 표기 둘 · 이름만 바꿈 · 원 잡 job_end.json) · O 관측기 (모듈 하나 바뀜 · 등록 sha) · M 팔 없음 · 회수 폴더 없음 · S U/C 바꿔 놓기 · 한 칸만 다른 기록 · U 덱을 실은 C 묶음 · L RLC-1 (정상 · RESUME_STEP · Loop 없음 · run 둘 · 원자 수 · 끝까지 돈 원 로그 · 목표 step · 안내 줄 · 둘째 메아리) · Q 큐 (같은 이름 · 용량 · squeue 실패 · sbatch 인자 · GPU qos 안 셈 · 두 번째 start · `--again`) · E 내장 상수 = 커밋된 영수증 · X 데이터 없는 selfcheck (PRECAL_R1_B2 기준 · t0 34 · 창 134–233 · 계획 / 등록 수).
- 변이 시험 8 개 (정준 이름 · `ga` 규칙 · 묶음 해시 · 회수 기록 · 화면 값 · 다른 팔 RECOVERY_ONLY · t 값 · 덱 자산 두 곳) = 8/8 잡힘.

## 8. 확인 못 한 것 · 막을 수 있는 것

1. ibb `myenv` 에 numpy · scipy 가 있는지 [미확인] — 없으면 `check` 가 `env` 로 멈춘다 → `MB2READ_ENV=<이름>` 또는 `MB2READ_PY=<python>`.
2. 실제 묶음 안 파일 꼴 (원 로그 · 재개 로그 · job_start.json · in.resume 의 실제 줄) 은 이 컨테이너에서 못 봤다 — 합성 로그는 관측기 시험과 재개 도구의 같은 빌드 줄 꼴을 따랐다.  재개 로그에 이 규칙이 모르는 줄이 표 안에 있으면 그 팔은 `rlc1_log` 로 멈춘다 (값 없음 · 다시 정함).
3. 다중 시드 덱의 생성 규칙 (`fr_pair.py`) 은 리포에 없다 — 덱 / 메타는 release 자산 sha256 으로만 묶는다 (덱을 다시 만들어 대조하지 못함).  관측기가 덱 계획 (run 넷 · dt · 주기 · 덤프 간격 · t0) 을 PRECAL_R1_B2 기준과 대조한다.
4. 프레임별 sha256 목록은 커밋된 영수증에 없다 — 묶음 sha256 으로 묶고 234 장 목록을 새로 적는다.
5. `source.tar.gz` (사전등록 §2 이름) 는 커밋된 sha 가 없어 보고만 한다 (있으면 sha256 · 그 안 release.json = 설치된 release.json 인가).
6. 시간 · 메모리 · 공간 [추정] — 팔마다 약 6 GB 를 풀며 읽고 101 장을 해석 · 팔마다 1–2 GB 메모리 · 준비 공간 팔마다 약 3 GB.  한도 6 시간.
7. 사전등록 복원판 (`preregistration_redecoded_20261208.md`) 에서 아직 못 읽는 곳 — 34 번 줄 차의 기호 (Δ · −) · 35 번 줄 (100 장을 표본 수에 넣지 않는다는 문장의 낱자) · 38 번 줄 평균 · 표준편차 · √n 기호 · **40 번 줄 군집 문턱의 부호 · 앞자리 (`▯.0%p`)** · 41 번 줄 부등호 · 42 번 줄 판정 범주 낱말 · 27 번 줄 끝 문장 · 46 번 줄 (비행 상태) 대부분.  문턱 · 판정은 `ladder.md` §3 원문 (읽힘) 을 따랐다.

## 9. 이 판독에 없는 것 (따로)

- 보조 n = 4 (개발 시드 32452843 + 세 시드 · df 3 · t 3.18245 · 사전등록 §3-3) — 11-24 값으로 따로 계산.
- 비행 상태 분류 (`fr.md` §1 · 사전등록 §3-4) — 다른 판독기.
- 혼합지수 M (세 격자) — 12-09 따로 블록 `docs/reviews/mixer_b2_multiseed_20261202/mixing_block/README.md` (이 판독 도구를 그대로 다시 쓴다 · 실행 = 1저자 GO 뒤).
