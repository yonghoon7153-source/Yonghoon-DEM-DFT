# 믹서 B2 시간초과 세 팔 — 체크포인트 재개 블록 (12-08 · ibb · qos cpu-60 · 개발 자료)

> **무엇** — B2 다중 시드 확인 연구의 세 팔 (B2S3U · B2S4U · B2S4C) 이 Slurm 48 h 한도에 걸려 끝 프레임 전에 끊겼다.  1저자 12-08 결정 = 처음부터 다시 돌리지 않고 **각 팔의 체크포인트에서 이어** 끝낸다 (층상 캠페인 L 런 09-26 선례 · `scripts/make_mixer_resume.py` · `docs/reviews/mixer_layered_prereg_20260921.md` §3 2b · `dem_scripts/mixer_20260921/resume_all.sh`).
> **지킨 것** — 혼합도 수치 열람 0 · `b2_report.tar.gz` 를 열지 않음 · 이 도구도 열지 않고 혼합도를 계산하지 않는다 · 잡을 취소하지 않는다 · 리포에 ibb 주소 · 포트 · 계정 · 홈 경로 없음.
> **12-08 고침 (판 2)** — 첫 블록 (판 1) 의 실제 ibb `find` 가 B2S3U 에서 `STOP codes=parity` 로 멈췄다.  원인 = 체크포인트를 고르는 진행 step 을 **로그에서만** 읽은 결함: Slurm TIMEOUT 으로 죽으면서 `log.liggghts` 의 버퍼에 남은 thermo 줄이 날아가 세 로그가 모두 **6,830,000** 에서 끝났는데 덤프는 그 뒤로 더 있었다 (CLAUDE.md 재개 체크리스트 ① 이 이미 경고한 것 — 진행은 restart · 덤프로 본다).  판 1 은 세 팔 모두 6,800,000 을 골랐다 (B2S4U 는 짝수/홀수 검사를 우연히 통과했고 시험이 7,200,000 을 읽었을 것).  판 2 = 진행 L = max(로그 마지막 thermo, 끝까지 쓰인 마지막 덤프) · 두 출처와 쓴 쪽을 찍는다 · 짝수/홀수 · restart 머리 · 덤프 시각 대조가 하나라도 어긋나면 멈춘다 · 같은 규칙을 `scripts/make_mixer_resume.py` 에도 (로그가 끝까지 있으면 옛 결과 그대로).
> **이 폴더** — `mixer_b2_resume.py` (도구) · `mb2r.sh` (감싸개 · 원 B2 러너와 같은 conda 환경) · `make_block.py` (블록 생성기) · `block.txt` (md5 게이트 붙여넣기 블록) · `dryrun_20261208.txt` (가짜 Slurm · 가짜 LIGGGHTS 시험 운전 기록).  시험 = `scripts/test_mixer_b2_resume.py`.  연구 개정 초안 = `docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md`.

## 1. 잇는 팔 (12-08 ibb `find` 판 1 이 찍은 값 · 판 2 규칙으로 다시 계산)

| 팔 | 원 잡 | 프레임 | restart (크기 · 시각 KST) | 로그 끝 · 마지막 덤프 → 진행 L | 체크포인트 | 보존할 뒤 덤프 | 다시 쓸 장 | 분/장 | `--time` |
|---|---|---:|---|---|---|---|---|---:|---|
| B2S3U (ratio 0.1 · seed 86028121) | 384761 TIMEOUT | 214 / 234 | a 31,442,225 B · 12-05 19:21:51 / b 30,333,521 B · 12-05 16:53:30 | 6,830,000 · 7,056,864 → 7,056,864 (덤프) | 7,000,000 ← `restart/a.bin` | 213–214 (2 장) | 22 장 (213–234) | 24.79 | `0-20:00:00` |
| B2S4U (ratio 0.1 · seed 104395301) | 393709 TIMEOUT | 222 / 234 | a 31,088,785 B · 12-08 09:47:59 / b 31,263,121 B · 12-08 11:09:52 | 6,830,000 · 7,320,672 → 7,320,672 (덤프) | 7,200,000 ← `restart/b.bin` | 219–222 (4 장) | 16 장 (219–234) | 12.86 | `0-08:00:00` |
| B2S4C (ratio 1.0 · seed 104395301) | 393710 TIMEOUT | 210 / 234 | a 30,825,041 B · 12-08 10:41:55 / b 30,816,977 B · 12-08 11:25:56 | 6,830,000 · 6,924,960 → 6,924,960 (덤프) | 6,800,000 ← `restart/b.bin` | 207–210 (4 장) | 28 장 (207–234) | 8.69 | `0-10:00:00` |

- 위 숫자는 판 1 `find` 출력 (코디네이터가 경로 없이 전함) 그대로이고, 체크포인트 · 다시 쓸 장 · `--time` 은 그 숫자로 판 2 규칙을 돌린 시험 운전 결과다 (`scripts/test_mixer_b2_resume.py` 의 R 무리 = 같은 크기 · 시각 · 로그 끝 · 장 수 · 분/장).  ⬜ ibb 에서 판 2 블록의 `find` 가 같은 값을 내는지는 아직 안 봤다.
- 규칙 (make_mixer_resume.py ①): 진행 L = max(로그 마지막 thermo, 끝까지 쓰인 마지막 덤프) · ckpt = ⌊L/200,000⌋·200,000 · L 이 ckpt 뒤 5,000 step (thermo 간격) 안이면 하나 앞.  파일 = 시각이 최신인 쪽 — 덱 규칙 (`restart 200000 restart/a.bin restart/b.bin` 이 첫 run 앞 · 첫 쓰기 = a → a = 홀수 배 · b = 짝수 배) 과 restart 머리 step · 덤프 시각 사이가 모두 맞아야 한다.  세 팔 모두 짝수/홀수 규칙과 최신 시각이 판 2 규칙에서 맞는다.
- 덤프 간격 32,976 step · 234 장 · run 합 7,716,595 step (첫 8 B2 덱과 같은 꼴 · 실제 덱은 리포에 sha256 만 있다).  시간 = 남은 장 × 관측 분/장 (원 덤프 시각의 마지막 20 간격 중앙값) × 2 + 60 분, 시 단위로 올림, 상한 2 일.  B2S3U 는 다른 둘보다 장당 2–3 배 느렸다 (12-05 런 · restart 두 시각 사이도 같은 빠르기 = 200,000 step 에 148 분).
- B2S3C (384762) 는 234 장 완주 — 이 도구는 건드리지 않는다 (W9 = RECOVERY_ONLY 문제는 개정 초안 §5).

## 2. 순서 — 블록 하나 + 한 줄 명령

0. **블록** `block.txt` (2,392 줄 · 약 149 KB) 를 ibb 로그인 셸에 붙여넣는다.  붙여넣기가 불안하면 파일로 옮겨 `bash ~/block.txt` (DEM1 인계 §2 의 파일 전달 꼴).  블록 = `set +H` → `~/mixer_b2_resume_20261208/` 에 세 파일 (도구 · 감싸개 · `make_mixer_resume.py` = base64) → md5 셋이 모두 맞을 때만 `find` (읽기만) · 아니면 아무것도 안 한다.
1. `find` — 블록이 이미 부른다.  팔마다 표 + 끝에 `FIND_OK …` 셋과 `FIND_DONE ok=3`.  ⛔ 가 하나라도 있으면 `STOP codes=…` 로 멈추고 아무것도 바꾸지 않는다.
2. `bash ~/mixer_b2_resume_20261208/mb2r.sh prepare` — 잡을 내지 않는다.
3. `bash ~/mixer_b2_resume_20261208/mb2r.sh smoke` — 시험 잡 셋 제출 (각 20 코어 · 30 분 한도).  몇 분 뒤 **같은 명령**으로 판정 → `SMOKE_ALL_PASS` 일 때만 다음.  실패한 팔만 `smoke --retry <팔>` (자동 재시도 없음).
4. `bash ~/mixer_b2_resume_20261208/mb2r.sh start` — 재개 잡 셋 (20 코어씩 = 60) + 팔마다 감시자 (끝나면 바로 회수).
5. `watch -n 30 bash ~/mixer_b2_resume_20261208/mb2r.sh watch` — 이 잡 셋만.  `status` = 각 팔의 기록 요약.
6. `bash ~/mixer_b2_resume_20261208/mb2r.sh collect` — 감시자가 회수했으면 요약만 · 감시자가 없었으면 지금 회수 (W9 = RECOVERY_ONLY).
7. 돌려받기 = 팔마다 `collect` 가 찍는 회수 폴더의 `SHA256SUMS` · 두 묶음 + 팔 폴더의 `resume_20261208` 안 `return.json` (재개 회수 포인터).  `b2_report.tar.gz` 에는 서버 경로가 들어 있으므로 B2S3 · B2S4 때처럼 리포에는 위생 정제한 영수증만 넣는다.

⚠ 잡을 내는 명령 = `smoke` · `start` 둘뿐.  ⚠ 쓰는 곳 = 각 팔의 `arms/<팔>/` 아래 (`resume_20261208/` · `collection_resume_*/` · `evidence/` 새 파일) 와 런 폴더 (`log.lmp` 사본 · `in.resume` · `resume_receipt.json` · `restart/resume_from_<ckpt>.bin` · `post_pre_resume_<ckpt>/` · 재개 로그 · 새 덤프).  원 파일 (`log.liggghts` · `slurm.stdout` · `simulator.stdout` · `job_start.json` · 원 회수 폴더 · `return.json`) 은 바꾸지 않는다.

## 3. `find` 가 대조하는 것 (하나라도 어긋나면 멈춤 · 코드)

| 대조 | 코드 |
|---|---|
| `$HOME` 아래 깊이 6 에서 `arms/<팔>/MIXER_B2_<팔>` + 같은 폴더의 `release.json` — pin `489e0f0e…` · 원 잡 번호가 맞는 설치가 **정확히 하나** (다른 사본은 `무시` 로 알림) | `missing` · `ambiguous` |
| release 값 (pin · ratio · seed · wave · fr · NP 20 · 덤프 간격 · 234 장) · release 의 모든 파일 sha256 (덱 · STL · `fr_pair.py` · lib · `job_start.py.txt`) · 런 폴더 덱 · deck_meta · STL | `release_*` · `deck_sha` · `meta_sha` · `stl_sha` · `fr_pair_sha` · `lib_sha` |
| `submission.json` (원 잡) · `return.json` (TIMEOUT · `TECH_MISSING_TIMEOUT` · 214/222/210 장 · 회수 폴더 이름) · 묶음 해시 = 커밋된 영수증 · `SHA256SUMS` · `evidence/<회수>.json` = `return.json` | `sub_mismatch` · `return_mismatch` · `return_hash` · `sums_mismatch` · `template_mismatch` |
| `job_start.json` 명령 꼴 (`mpirun --oversubscribe --bind-to none -np 20 lmp_mpi -in in.mixer`) · 승인 기록의 lmp_mpi · mpirun sha256 = 지금 파일 | `job_start` · `approval` · `binary_sha` · `mpi_sha` |
| sacct 원 잡 = TIMEOUT · squeue 에 없음 (squeue 가 실패하면 **비었다고 보지 않고** 멈춤) | `orig_state` · `orig_active` · `squeue` · `sacct` |
| 진행 L = max(로그 `log.liggghts` 의 마지막 thermo step, 원 런의 끝까지 쓰인 마지막 덤프 — 머리 9 줄 + 원자 줄 정확히 N 개 + 마지막 개행 + 파일 안 step = 이름) · 둘 다 없으면 멈춤 · 덜 쓰인 늦은 덤프는 건너뛰고 찍는다 (두 장 넘으면 멈춤) | `progress` · `dump_incomplete` |
| L → 체크포인트 (회전 시작 전이면 거부) · a/b 시각으로 고른 파일 = 짝수/홀수 규칙의 파일 (최신 파일이 마지막 덤프보다 늦게 쓰였으면 그 사실을 문구에 적는다 — 자동으로 하나 앞을 고르지 않는다) · restart 머리 (LIGGGHTS 3.x · 읽을 수 있을 때) 의 step = 고른 ckpt · 다른 파일 = ckpt ∓ 200,000 · 각 파일 시각이 그 step 앞뒤 덤프 시각 사이 · a/b 크기 차 ≤ 20 % · 재개 덱 변환 | `ckpt_rule` · `parity` · `restart_header` · `restart_mtime` · `restart_size` · `restart_missing` · `transform` |
| 체크포인트 step 의 원자 수 = 출처 (원 로그의 그 step 줄 · 앞뒤 덤프가 같으면 그 수 · restart 머리의 NATOMS) 가 하나로 모임 (덱이 `thermo_modify lost ignore` 라 원자가 빠질 수 있다) | `atoms` |
| `post/` 덤프 이름 = 영수증 장 수 그대로 (prepare 뒤 = 체크포인트까지 + 보존 폴더 = 뒤 장) · 장당 시간 5–60 분 | `frames` · `moved` · `receipt` · `mpf` |
| (smoke · start) conda 환경 · `which mpirun` = 원 잡의 mpirun · 런타임 대조 (원 `runtime_reference.json`) · cpu-60 코어 (이 계정 cpu-60 잡 + 새 잡 ≤ 60 · GPU qos 잡은 안 셈) · 같은 이름 잡 없음 · 빈 공간 ≥ 1.2 × 런 폴더 + 2 GB | `env` · `runtime` · `capacity` · `same_name` · `disk` |

## 4. 시험 잡 (`smoke`) — 판정

복사본 `arms/<팔>/resume_20261208/smoke_<n>/` (덱 · 로그 사본 · STL · a/b 사본 · 빈 `post/`) 에서 `make_mixer_resume.py --smoke-steps 5000` → `in.smoke` (`run <ckpt+5000> upto`) 를 원 잡과 같은 lmp_mpi · mpirun · NP 20 으로.  원 런 폴더는 건드리지 않는다.  진행 L 이 덤프에서 왔으면 (세 팔 모두) 복사본의 로그는 6,830,000 에서 끝난 그대로이므로 `--progress-dump <런 폴더>/post_pre_resume_<ckpt>/<그 덤프>` 로 같은 증거를 준다 (덤프를 복사하지 않는다) — 시험 영수증의 체크포인트 · 진행 L 이 prepare 와 다르면 시험을 내지 않는다.

| 관문 | 뜻 |
|---|---|
| G1 | `RESUME_STEP` 줄 하나 · 값 = prepare 의 체크포인트 |
| G2 | 재개 뒤 첫 thermo 줄의 step = 체크포인트 · 원자 수 = prepare 가 정한 원 원자 수 (로그 줄 · 앞뒤 덤프 · 머리) |
| G3 | 첫 thermo 줄의 KE · 회전 KE · 부피가 유한 |
| JOB · TARGET · ERROR | Slurm COMPLETED 0:0 · 러너 rc 0 · step ckpt+5000 줄 있음 · `ERROR` 줄 없음 |
| (보고만) | 첫 줄이 원 로그 같은 step 줄과 글자까지 같은가 · KE 상대 차 (층상 09-26 = 같았다 · MPI 합산 순서로 끝자리가 다를 수 있어 판정에 넣지 않았다 — Q2).  원 로그가 체크포인트 앞에서 끝났으면 (B2S3U · B2S4U) 그 줄이 없다고 적는다 |

## 5. 재개 잡 (`start`)

- 세 팔의 **마지막 시험이 모두 PASS** 이고 그 시험이 지금 prepare 영수증과 묶여 있을 때만.  이미 낸 팔은 다시 내지 않는다 (`START_SKIP`).
- `sbatch --parsable --no-requeue --partition=cpu --qos=cpu-60 --nodes=1 --ntasks=20 --cpus-per-task=1 --time=<규칙> --job-name=mxr<팔>` (시험 = `mxs<팔>` · 원 = `mx<팔>`).  출력 = 새 이름 (`slurm.resume.*` · `simulator.resume.*` · `log.resume.liggghts` · `job_start.resume.json` · `job_end.resume.json`) — 원 로그를 덮지 않는다.
- 잡 스크립트가 시작 전에 lmp_mpi · mpirun · `in.resume` sha256, `SLURM_NTASKS=20`, 새 파일 이름이 비어 있는지 확인 → 아니면 `HOLD` 로 끝 (rc 2).
- 감시자 = 원 컨트롤러처럼 로그인 노드에 분리된 프로세스 하나씩.  잡이 끝나면 곧바로 회수 → W9 = `LIVE_TERMINAL_MATCH` 가능.  감시자가 죽거나 `--no-monitor` 면 `collect` 가 회수하고 W9 = `RECOVERY_ONLY` → 원 규칙으로 `TECH_MISSING` (B2S3 와 같다).

## 6. 회수 (`collect`) — 원 묶음 꼴 + `resume` 표지 + 겹침 대조

- 묶음 = 원 컨트롤러와 같은 이름 · 같은 꼴: `collection_resume_<무작위>/` 에 `b2_full_result.tar.gz` (런 폴더 전부 · `MIXER_B2_<팔>/…`) · `b2_report.tar.gz` (원 증거 목록 + 재개 기록 `resume_20261208/…` · `resume_receipt.json` · `in.resume` · `job_*.resume.json`) · `SHA256SUMS` · 기록 `evidence/<폴더>.json` · 포인터 = `resume_20261208` 폴더 안의 새 `return.json` (원 `return.json` 은 그대로 둔다).
- **원 코드로** 만든다: 묶음의 lib (`mixer_b1_pair_ibb.py` 등 · 해시 대조) 의 `runtime` · `frames_ok` · `completed` · `w9_status` · `collection_lease` · `publish_return` 와 `fr_pair.py` 의 `archive` · `classify`.  `fr_pair.py` 는 리포에 없어서, 원 묶음 구성 줄 (11-24 `docs/reviews/mixer_ladder_pair_20261124/ladder.py` collect 의 증거 목록 · 두 묶음 이름 · 해시 줄) 이 그대로 있는지 먼저 본다 — 없거나 함수가 없으면 **새 꼴을 만들지 않고 멈춘다** (`fr_pair_format` · `fr_pair_api` · `fr_pair_sha` · 없는 줄을 그대로 찍는다).
- 기록 열쇠 = 원 TIMEOUT 기록의 열쇠 그대로 (같은 순서) + `resume` 하나: `RESUMED_FROM_CHECKPOINT` · 원 잡 · 원 회수 폴더와 묶음 해시 · 체크포인트 step · 파일 · sha256 · 진행 L 의 두 출처와 쓴 쪽 (`progress`) · 원 잡 장 수 + 재개 잡 장 수 · 시험 · 감시 여부 · 겹침 대조.
- **겹침 대조 (판정 아님)** — 보존한 재개 전 덤프 (`post_pre_resume_<ckpt>/`) 와 재개 잡이 같은 step 에 다시 쓴 덤프를 `cmp` → `identical` / `differs` (첫 다른 바이트 · 줄) + 수치: 위치 · 속도 · 힘 (덤프의 `fx fy fz` = 전체 힘) 의 최대 |차| · 다른 원자 수 · id · type · radius 대조.  접선력 · 토크는 이 원자 덤프에 없다 → `not in dump`.  달라도 실패가 아니다 — LIGGGHTS 주기 restart 는 접촉 이력을 한 step 전 값으로 담는다 (`write_restart` 명령은 동기 · `docs/reviews/p1_g2c_source_check_20261104.md` §2 ④ · ⑤ · §7) · 최신 LAMMPS 에도 restart 가 입자 접촉 이력을 잃거나 잘못 잇는다는 논의가 있다 (이슈 #5324 · 12-07 · 코디네이터가 전함 · 이 세션에서 확인 안 함).  그래서 재개 구간의 궤적은 끊기지 않은 런과 다를 수 있다.

## 7. 시험 (먼저 쓰고 · 고치기 전 실패 확인)

- 판 1: 고치기 전 `1/5` (도구 · 블록이 없어 S · U · D · E 실패 · M = 기존 selftest 만 통과) → 뒤 **130/130** (Python 3.11 · 3.8.20).
- 판 2 (로그 꼬리 결함): 시험 먼저 커밋 — 고치기 전 **132/165** (실패 33 = 새 시험 전부: U2 진행 규칙 · 덤프 온전성 · restart 머리 읽기 = `scripts/mixer_exact_frames.py` 와 같은 값 · R 무리 = 12-08 ibb 숫자 그대로의 find · make_mixer_resume.py 단독 · prepare · 시험 · start · 회수 · 멈춤 넷) → 뒤 **190/190** (도구 = Python 3.11) · **190/190** (도구 = Python 3.8.20) — `python3 scripts/test_mixer_b2_resume.py [--python <3.8>]`.  `make_mixer_resume.py --selftest` 통과 (Python 3.11 · 3.8.20 · 새 항목 = 진행 규칙 · 로그가 끝까지 있으면 옛 규칙과 같음 (B2 간격 · 끊긴 step 6,314 곳) · 버퍼째 날아간 로그 · 반쯤 쓰인 덤프 · `--progress-dump` · 머리 대조 멈춤 · 머리 못 읽으면 옛 동작).  make_mixer_resume.py 를 부르는 도구의 시험도 그대로 통과: `test_mixer_precal_observe.py` 43 · `mixer_deck_diff` 55/55 · `check_contact_validity` 89/89 · `mixer_restart_phase_test` 35/35 · `mixer_exact_frames` 31/31.
- 시험 운전 R (12-08 ibb 숫자 · 가짜 LIGGGHTS 의 restart 에 LIGGGHTS 3.x 머리): find = 7,000,000 a (newest · 다시 쓸 22 · 보존 2 · `0-20:00:00`) · 7,200,000 b (16 · 4 · `0-08:00:00`) · 6,800,000 b (28 · 4 · `0-10:00:00`) · 두 출처 (로그 6,830,000 · 덤프) 와 쓴 쪽 · restart 크기 · 시각 · 머리 step 을 찍음 · 원자 수 = 덤프 앞뒤 + 머리 (원 로그에 그 step 줄이 없어도) · make_mixer_resume.py 만 돌려도 같은 값 · prepare → 시험 (복사 폴더 = 늦게 끝난 로그 + `--progress-dump` · 덤프는 복사 안 함) 셋 PASS → start `--time` 20 · 8 · 10 h → 감시자 회수 COMPLETE · 겹침 identical · 회수 기록 `resume.progress`.  멈춤: 체크포인트 7,200,000 이 마지막 덤프 (218) 뒤에 쓰인 경우 [`parity` + `restart_header` + `restart_mtime`] · a.bin 머리 step 위조 [`restart_header`] · b.bin 시각이 앞 덤프보다 이름 [`restart_mtime`] · 마지막 덤프가 반쯤 쓰임 → 그 앞 장으로 L (체크포인트 그대로 · 덜 쓰인 장을 적음).
- 시험 운전 (가짜 sbatch · squeue · sacct · ldd · mpirun · lmp_mpi · conda · 50 원자 덱 = 첫 8 B2 덱의 입자 수만 줄인 것): 블록 붙여넣기 → md5 → find 가 체크포인트 7,000,000 a · 7,200,000 b · 6,800,000 b (newest) 를 고름 · 하나 앞 경우 (끊긴 step = 체크포인트) 6,600,000 a (older) · find 멈춤 11 가지 (덱 · 영수증 해시 · 원 잡 RUNNING · squeue 실패 · 덤프 빠짐 · b.bin 잘림 · a/b 시각 뒤바뀜 · 같은 설치 둘 · 바이너리 바뀜 · HOME 아래 없음 · 회전 전 로그) 모두 아무것도 안 씀 · sbatch 0 · prepare 전 smoke/start 거부 · 시험 전 start 거부 · cpu-60 초과 · 같은 이름이면 시험도 안 냄 · 시험 하나 실패 (첫 줄 nan = G3) 면 start 거부 · 실패 팔만 --retry · 셋 다 PASS 뒤에만 재개 잡 셋 (sbatch 감사 = 시험 4 → 재개 3 · 그 밖 0) · 감시자가 끝에 바로 회수 → COMPLETED 0:0 · runner rc 0 · 234 장 · W9 LIVE · COMPLETE · 운영자 LOCAL 검사 (SHA256SUMS · 묶음 안 기록 = return.json) 통과 · 겹침 대조 = 같은 런 둘은 identical · 일부러 갈라 놓은 팔은 differs + 최대 차 (실패 아님) · collect 멈춤 셋 (fr_pair sha · classify 없음 · 증거 목록 줄 없음) · 감시자 없이 수동 회수 = RECOVERY_ONLY → TECH_MISSING.  기록 = `dryrun_20261208.txt`.

## 8. 확인 못 한 것 · 재개를 막을 수 있는 것

1. **`fr_pair.py` 원본이 리포에 없다** (release 에 sha256 만).  collect 는 그 파일 안에 11-24 ladder 의 묶음 구성 줄이 그대로 있다는 전제로 원 함수를 쓴다 — 다르면 멈춘다 (그때 = 원본을 보고 정할 일 · 블록을 고쳐야 한다).
2. 실제 덱 · 로그 · restart · 덤프 내용을 이 컨테이너에서 못 봤다 (sha256 · 장 수 · 영수증 · 판 1 find 출력만).  로그 이름 = `log.liggghts` · thermo 줄 꼴 = LAMMPS 기본 (step 앞 공백) · 덤프 = `ITEM:` 머리 9 줄 + 원자 줄 (첫 8 B2 덱의 `dump … custom` 꼴) 이라는 가정.  `find` 가 실제 값으로 다시 본다.
2b. restart 머리 읽기는 공개 소스 (LIGGGHTS-PUBLIC 3.x write_restart.cpp · 리포의 Codex 증거 사본) 판독 + 합성 머리로만 시험했다 — ibb 의 실제 파일 꼴이 다르면 대조를 건너뛰고 (`머리 step 못 읽음 (대조 안 함)`) 짝수/홀수 · 덤프 시각 · 시험 RESUME_STEP 이 대신 본다.  머리의 원자 수 (NATOMS) 는 atom style 설정이 그 앞에 끼면 못 읽는다 (그때 = 로그 줄 · 앞뒤 덤프).
2c. 남은 멈춤 하나 (판 2 에서도 자동으로 안 고침): 체크포인트를 쓴 직후 · 다음 덤프 전에 죽었고 로그도 늦게 끝났으면 최신 restart 가 마지막 덤프보다 늦다 → 진행 L 로 고른 체크포인트는 다른 파일에 있다 → `parity` · `restart_header` · `restart_mtime` 로 멈추고 문구가 그 사실을 적는다.  하나 앞을 쓸지는 손으로 정한다 (이 세 팔은 해당 없음 — 세 팔 모두 최신 restart 뒤에 덤프가 2–4 장 있다).
3. 회전 메시 위상: 재개 뒤 `fix move/mesh` 위상이 이어지는 것은 ibb 바이너리 · NP 1 에서만 실측했다 (`docs/data/mixer_phase_receipt_20260928/README.md` — *"-np 20 런의 메시 운동이 같다는 증명이 아니다"*).  이 시험 잡은 메시 위상을 보지 않는다.
4. 비트 단위 같음은 기대하지 않는다 (§6) — 겹침 대조가 그 크기를 보고만 한다.
5. conda 환경 이름 `myenv` = 11-24 B2 묶음 `worker.sh` 의 값 (다중 시드 묶음의 `worker.sh` 는 리포에 없다) — 다르면 `MB2R_ENV=<이름>`.  `find` 가 `which mpirun` = 원 잡 mpirun 인지 본다.
6. 감시자: 로그아웃 때 로그인 노드가 사용자 프로세스를 끄면 감시자도 죽는다 → 수동 collect = RECOVERY_ONLY.  계산 노드와 로그인 노드 시계가 어긋나면 W9 = UNKNOWN_TIME (원 컨트롤러와 같은 약점).
7. 재개 잡이 또 시간 한도에 걸리면 이 도구는 다시 내지 않는다 (새 결정 · 새 체크포인트).
8. 실제 ibb 의 cpu-60 사용량 · 빈 공간 · squeue -j 동작 · 파이썬 판은 실행 때 처음 본다.
9. B2S4 회수 영수증 (12-08) 은 이 백업 가지에 아직 없다 — 내장 상수는 본 가지의 그 기록 커밋과 손으로 대조했다 (9 항목 × 2 팔 일치) · 시험 S5f 는 그 폴더가 있는 가지에서 자동으로 돈다.

## 9. 1저자가 정할 것

- **[믹서 B2] Q1** 실행 GO (판 2 블록 → find 표 확인 → prepare → smoke → start) — 권고: find 의 체크포인트 · 보존할 덤프 · `--time` 이 §1 표 (7,000,000 a · 7,200,000 b · 6,800,000 b · 20 · 8 · 10 h) 와 맞으면 진행.  판 1 블록으로 이미 설치한 `~/mixer_b2_resume_20261208/` 는 판 2 블록이 덮어쓴다 (판 1 은 find 만 돌았고 아무것도 쓰지 않았다 — 경로 캐시 `located.json` 만).
- **[믹서 B2] Q2** 시험의 "첫 thermo 줄 = 원 로그 같은 줄" 을 판정에 넣을지 — 권고: 보고만 (MPI 합산 순서로 끝자리가 다를 수 있다).
- **[믹서 B2] Q3** 감시자 (분리 프로세스) 를 쓸지 — 권고: 씀 (W9 LIVE 에 필요 · 원 컨트롤러와 같은 방식).
- **[믹서 B2] Q4** 개정 초안 (`docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md`) 비준 — 권고: 재개 전에 비준 (결과 0 건 상태에서).
- **[믹서 B2] Q5** B2S3C (234 장 완주 · W9 RECOVERY_ONLY → 원 규칙상 TECH_MISSING) 를 주 분석에 넣을지 — 권고: 개정 초안 §5 대로 따로 정한다 (이 블록은 바꾸지 않는다).
