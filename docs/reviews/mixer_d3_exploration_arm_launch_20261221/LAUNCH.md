# 믹서 D3 탐색 팔 R1_B3 짝 — ibb CPU 발사 묶음 (안내)

> **지위** — 보정 전 탐색 — 미보정 · 개발 자료 · 판정 아님 (`precal-map-1104`) · 결과 0 건 · 실제 제출 · 서버 접속 0 (가짜 Slurm 시험만).
> **실행 = 1저자 승인 뒤만** (등록판 v3 `docs/reviews/mixer_d3_exploration_arm_prereg_draft_v3_20261221.md` L245 §8-2).
> **이 판 = 등록 핀 찍음 (세션 반입 12-21)** — 등록 핀 커밋 = `96e5584c618ffaec41f99d6104be07af40273276` (v3 §8-1 Q8 · 첫 제출 전 그 시점 커밋 · 등록판 v3 sha256 `741c8537…6eb6e` 그대로) · 표지 *"개발 자료 · 결과 전 등록"* · 다시 만든 지문 = 짐 sha256 `63f87bcb2207e92c47422418d8555c0d1550e37425fe9f549796b356fa6e8495` (399,360 B) · 블록 md5 `5a951b19930e612ea4fc11eaf5c7cb9a` · 실행기 md5 `cf1ddfb284e463d9fddd78f798b4ead4` (`launch_manifest.json` 이 정본 · 핀 빈칸 판 = 짐 `5cdaa072…a064` · 블록 `e6d8f659…` 은 폐기).
> 만든 날 2026-12-21 · 기준 커밋 `d25228086` · 작업 트리 조수 → 세션 반입 (cherry-pick `31ab2606d` · `dd480b732` · `c19c41740` · 본 트리 시험 31/31 · 핀 찍은 뒤 다시 31/31 · `--check --out` = CHECK OK).

## 0. 무엇 · 지문 (이 판 = 등록 핀 찍음)

| 것 | 자리 | 지문 |
|---|---|---|
| 생성기 · 시험 | `scripts/make_mixer_d3_r1b3_launch.py` · `scripts/test_mixer_d3_r1b3_launch.py` | 시험 31/31 (`checks/test_output.txt`) · `--check` = CHECK OK (`checks/check_output.txt`) |
| 실행기 원본 (틀) | `scripts/mixer_d3_r1b3_executor.py` | 핀 (`PINS`) 은 생성기가 채운다 |
| 실행기 (핀 채운 판) | `d3_r1b3.py` (이 폴더) | `launch_manifest.json` `executor_sha256` · `block_md5_body` |
| 붙여넣기 블록 | `d3_r1b3_block.txt` (이 폴더 · 첫 줄 `set +H`) | `launch_manifest.json` `block.md5` |
| 배포 짐 | **리포 밖** — `d3_r1b3_pack.tar` (압축 없는 결정적 tar · 같은 커밋 · 같은 `--reg-commit` 이면 같은 바이트 · Python 3.11 · 3.12 · 3.13 에서 같음) | `launch_manifest.json` `pack.sha256` (이 판 `63f87bcb…8495` · 399,360 B) |

짐 안 (16 파일): 팔마다 `in.mixer` · `deck_meta.json` (11-09 후보 = G3 27/27 핀 · `docs/reviews/mixer_d3_exploration_arm_g3_20261221/check_g3_output.txt` L8–L9) · `Drum.stl` · `Front.stl` · `Back.stl` (11-06 `planned_assets/SHA256SUMS` L23–25 · L28–30 과 같은 바이트) · `run.sbatch` · 빈 `logs/` + 등록판 v3 사본 (sha256 `741c8537…6eb6e`) + 런타임 기준 (`docs/reviews/mixer_e0_pilot_launch_20261116/runtime_reference.json`) + `PACK.json` · `SHA256SUMS`.

## 1. 발사 길 조사 — 선례 (B1 · B2) 를 R1_B3 에 그대로 쓸 수 있나

결론: **선례 도구 그대로는 못 쓴다 — 막힌 칸 3 (아래 ② ③ ④) · [미확인] 3 (① ⑦ ⑧)**.  막힌 칸은 선례의 같은 요소 (sbatch 줄 · mpirun 줄 · 제출 전 조회 · 잡 시작 · 끝 기록 · DEM1 꼴 md5 블록) 를 실행기 하나에 옮겨 피했다 — 새 분할 · 배열 잡 · 의존 잡 · 재개 길은 만들지 않았다.

| 칸 | 선례 (파일 · 줄) | R1_B3 에 그대로? | 이 묶음 |
|---|---|---|---|
| ① 배포 짐 | 승인된 'A/B V2 B' 배포 · `B_MANIFEST = 088460cc…` (`scripts/mixer_b1_pair_ibb.py` L24 · L98) — 배포 자체는 리포에 없음 | **[미확인]** — 그 배포에 R1_B3 후보 줄이 있는지 (생성기 코드엔 있음: `scripts/mixer_e0_reseal_bundle.py` L26 CASES · L106 `stage_b` = 코드 관찰) | 배포를 안 쓴다 — 후보 덱 · 메타 · STL 바이트를 짐에 직접 핀 |
| ② 팔 제어기 | 팔마다 파이썬 제어기 (`scripts/mixer_b1_pair_ibb.py` · `scripts/mixer_b2_u_ibb.py` · `scripts/mixer_b2_c_ibb.py`) | **막힘** — R1_B3 제어기 없음 · 한도 48 h 고정 (`scripts/mixer_rotation_n0_ibb.py` L18 `WALL = '2-00:00:00'` · `docs/reviews/mixer_b1_pair_20261120/check_deployment.py` L52 단언) ↔ v3 L171 *"Q3 = 처음부터 72 h · 재개 없음"* | 실행기 `d3_r1b3.py` 하나가 관문 · 제출 · 끝 판정 · 회수를 72 h 로 |
| ③ 제출기 | 동결 `docs/reviews/mixer_first8_launch_preparation_20261106/submit_one.py.txt` — L22 walltime `D-HH:MM:SS` 만 · L39 제한 환경 · L89–90 sbatch 줄 · L147 · L151 11-06 정적 목록 · 봉인을 읽음 | **막힘** — 11-06 메타로 후보 메타를 거부 (`docs/reviews/mixer_e0_pilot_registration_20261113/registration_candidate.md` §7-5 L350–354) | 같은 sbatch 줄 · 같은 제한 환경 (PATH · HOME · USER · LOGNAME · LANG · LC_ALL · TMPDIR) 을 옮김 · 다른 점 둘: `--time=72:00:00` (지시서 값 · 동결 정규식 꼴이면 `3-00:00:00` · 둘 다 259,200 s · 관문은 둘 다 받음) · `--job-name=<팔>` 더함 (같은 이름 잡 관문에 필요) |
| ④ 잡 시작 | `docs/reviews/mixer_first8_launch_preparation_20261106/job_start.py.txt` — L20 승인 사슬 (`QUALIFICATION_PILOT_GO` · `MAP_CASE_GO`) · L29 · L44 mpirun 줄 · L47 스레드 1 | **막힘** — R1_B3 에 그 승인 사슬이 없다 | 러너가 같은 mpirun 줄 (`--oversubscribe --bind-to none -np 20 <lmp> -in in.mixer` · 스레드 1) + `job_start.json` · `job_end.json` 만 재현 · 승인 = v3 관문 + 1저자 `start` 한 줄 |
| ⑤ 런타임 신원 | E0 W9 = `runtime_reference.json` (binary · mpi sha256 · 라이브러리 30 · conda 패키지 7) | 일부 | binary · mpirun sha256 두 개 대조 + `ldd` (잡과 같은 제한 환경) 에 'not found' 없음 · 라이브러리 · conda 패키지 sha256 대조는 안 함 (한정) |
| ⑥ 제출 전 조회 | `scripts/mixer_e0_pilot_ibb.py` L215–220 (sacctmgr qos · assoc · scontrol partition · squeue · df -PB1 · df -Pi · lfs df · lfs quota) | 거의 그대로 | 관문 = sacctmgr qos · assoc · squeue · df -PB1 + `sinfo -p cpu` (scontrol 대신 · 지시서 값) · 정보 줄 = df -Pi · lfs quota · `lfs df` 는 안 부름 |
| ⑦ 서버 운반 | WSL PASTE (ssh · scp + GO 낱말) — 리포에 없음 | **[미확인]** (원문 없음) | DEM1 꼴 붙여넣기 블록 (md5 관문 · `docs/dem1/dem1_kit/tool/make_block.sh` 규칙: `!` · 탭 · CR 없음 · 끝말 한 번) + 짐 scp 하나 |
| ⑧ 잡 환경 값 | B1 PASTE 의 `--binary` · `--mpi` 값 (리포에 없음) · B2 seed pairs worker 는 잡 안에서 `conda activate myenv` (`docs/reviews/mixer_b2_seed_pairs_20261124/worker.sh` L4–5) | **[미확인]** | 1저자가 B1 · B2 를 낸 때와 같은 셸에서 `D3_LMP` · `D3_MPIRUN` 을 준다 · sha256 이 기준과 다르거나 `ldd` 에 'not found' 가 있으면 `check` 가 멈춘다 |

## 2. 1저자 명령 (차례 · `<주소>` `<포트>` `<계정>` `<커밋>` 은 채워서)

**전제** — 세션이 이 묶음을 반입하고 등록 커밋 핀을 채운 커밋을 알려 준 뒤 · 1저자 승인 뒤.  (가) 대신 세션이 건넨 짐 (`d3_r1b3_pack.tar`) 을 받아 `sha256sum` 이 `launch_manifest.json` `pack.sha256` 과 같을 때 그대로 보내도 된다 (같은 바이트).

**(가) PC (WSL) — 짐 만들기 · 보내기**

```bash
cd <리포 폴더> && git fetch origin && git checkout <커밋>
python3 -B scripts/make_mixer_d3_r1b3_launch.py --check
python3 -B scripts/make_mixer_d3_r1b3_launch.py --out ~/d3_launch_out --outputs /tmp/d3_outputs_unused --reg-commit <launch_manifest.json 의 registration.commit>
python3 -B scripts/make_mixer_d3_r1b3_launch.py --check --out ~/d3_launch_out
sha256sum ~/d3_launch_out/d3_r1b3_pack.tar
scp -P <포트> ~/d3_launch_out/d3_r1b3_pack.tar <계정>@<주소>:~/
```

두 `--check` 가 `CHECK OK` 이고 sha256 이 `launch_manifest.json` `pack.sha256` 과 같을 때만 보낸다.

**(나) 서버 — 블록 붙여넣기 (풀기 + 관문 · 제출 없음)**

1. B1 · B2 를 낸 때와 같은 셸 환경을 켠다 ([미확인] ⑧).
2. `export D3_LMP=<LIGGGHTS 바이너리 절대 경로> D3_MPIRUN=<mpirun 절대 경로>` (B1 · B2 때 값 · [미확인] ⑧)
3. `d3_r1b3_block.txt` 전체를 붙여 넣는다 → `UNPACK OK …` 뒤 관문 줄 (✅ 열다섯) 과 `CHECK PASS`.
   - `⛔ 붙여넣기가 깨짐` → 다시 붙여 넣는다 · `CHECK HOLD n: …` → **멈추고** 출력 전체를 세션에 준다 (손으로 고치지 않는다).

**(다) 서버 — 제출 (한 줄 · 한 번만)**

```bash
python3 -I -B ~/d3_r1b3.py start
```

`SUBMITTED PRECAL_R1_B3_U job …` · `SUBMITTED PRECAL_R1_B3_C job …` · `START DONE`.  두 번째 `start` 는 거부된다 (재제출 없음).  `START HOLD` 면 다시 내지 말고 `squeue -u $USER` 출력과 함께 세션에 준다 (U 가 나가고 C 가 실패했으면 U 는 혼자 돈다).

**(라) 서버 — 지켜보기 (읽기 전용 · Ctrl-C 로 나가도 잡은 그대로)**

```bash
watch -n 30 python3 -I -B ~/d3_r1b3.py status
```

또는 도구 없이: `watch -n 30 'squeue -u $USER -o "%.10i %.16j %.9T %.12M %.12l %.4C"; for c in U C; do d=$HOME/mixer_d3_r1b3/cases/PRECAL_R1_B3_$c; echo "== $c"; tail -n 1 $d/log.liggghts 2>/dev/null; ls -lt $d/restart 2>/dev/null | sed -n 2p; done'`

`status` 한 줄 = 팔 · job · 큐 상태 · step n/7,716,595 · `Loop time` n/4 · post n/234 · 최신 restart 이름 · 바이트 · 시각.

**(마) 서버 — 두 잡이 큐에서 빠진 뒤: 끝 판정 → 회수**

```bash
python3 -I -B ~/d3_r1b3.py endcheck
python3 -I -B ~/d3_r1b3.py collect
```

`endcheck` 가 `PAIR NOT_TERMINAL` 이면 기다린다 (`collect` 도 거부).  `collect` → `RETURN …/returns/d3_r1b3_return.tar.gz sha256 …` (한 번만 · 덮어쓰지 않음).

**(바) PC — 가져오기**

```bash
scp -P <포트> '<계정>@<주소>:~/mixer_d3_r1b3/returns/d3_r1b3_return.tar.gz*' ~/
cd ~ && sha256sum -c d3_r1b3_return.tar.gz.sha256
```

`OK` 면 `d3_r1b3_return.tar.gz` 를 세션에 올린다.  덤프 (`post/`) · restart 는 서버에 남는다 (회수 묶음엔 이름 · 바이트 · sha256 목록만).

**하지 않는 것** — 재개 (`read_restart`) · 자동 재제출 · 배열 · 의존 잡 · 이 묶음이 `scancel` 을 부르는 일 (취소 = 1저자 결정만) · 서버에서 파일 손으로 고치기.

## 3. 제출 전 관문 (`check` · `start` 가 매번 다시 돈다 · 하나라도 ⛔ 면 제출 없음)

| 관문 | 내용 |
|---|---|
| `scheduler_env` | `SBATCH_` · `SLURM_` · `SALLOC_` · `SRUN_` 변수 없음 (잡 안에서 돌리지 않기) |
| `pack` | 짐 sha256 = 핀 (짐이 없으면 풀린 파일로만 본다) |
| `files` | 풀린 16 파일 sha256 = 핀 (덱 · 메타 = G3 · STL = 11-06 · 러너 · 등록판 · 런타임 기준) |
| `registration` | 짐 안 등록판 v3 sha256 = `741c8537…6eb6e` · 표지 *"개발 자료 · 결과 전 등록"* |
| `reg_commit` | 등록 핀 커밋이 채워졌나 (이 판 = `96e5584c6…` 채움 · 빈칸이면 HOLD · v3 §8-1 Q8) |
| `runner` | 지시문 = `--partition=cpu` · `--qos=cpu-60` · `--nodes=1` · `--ntasks=20` · `--cpus-per-task=1` · `--no-requeue` · `--time` = 259,200 s (72 h) 정확히 · `--output` · `--error` = `logs/` · 다른 지시문 없음 · `-n 20` ↔ `-np 20` 짝 · 재개 낱말 없음 |
| `deck` | `read_restart` 없음 · `run` 넷 합 = 7,716,595 · dump 간격 32,976 |
| `fresh` | 두 팔에 `post` · `restart` · `log.liggghts` · 잡 · 제출 기록 없음 · `logs/` 빈 폴더 |
| `runtime` | `D3_LMP` · `D3_MPIRUN` sha256 = 런타임 기준 (`ee2d7726…0a3f` · `407990f9…ee72d`) |
| `libs` | 잡과 같은 제한 환경에서 `ldd` 에 'not found' 없음 |
| `scheduler` | `sinfo -p cpu` = up · 파티션 · QoS MaxWall · association MaxWall ≥ 72 h (또는 빈 칸) · QoS 칸 `cpu=60` |
| `queue` | `squeue -u` 줄을 다 읽음 (모르는 상태면 멈춤) |
| `same_name` | `PRECAL_R1_B3_U` · `_C` 이름 (또는 같은 폴더) 잡 없음 |
| `cpu_sum` | 사용자 CPU 합 + 40 ≤ 60 |
| `disk` | 남은 바이트 ≥ 32,193,231,348 × 2 = 64,386,462,696 B (v3 L172) |

`start` 는 관문 통과 뒤 서버 `~/mixer_d3_r1b3/receipts/start.json` → 팔마다 `submission.claim.json` → `sbatch` (재시도 없음) → `submission.receipt.json` 차례로 쓴다.  잡 안 `_jobstart` 는 할당 (`SLURM_NTASKS=20` · 파티션 · QoS · 노드 1) · 작업 폴더 · 실행기 sha256 (= claim) · 팔 파일 핀 · 새 폴더 · 바이너리 · mpirun sha256 을 다시 보고 어긋나면 LIGGGHTS 를 띄우지 않는다.

## 4. 끝 판정 (먼저 적고 그대로 구현 · `endcheck`)

v3 원문: L171 *"한도 (v3) — Q3 = 처음부터 72 h · 재개 없음 (§8-1)"* · L185 판정 규칙 *"없음"* (n = 1 · 판정 아님).

| 판정 | 조건 (팔마다) |
|---|---|
| **기술 완주** `TECH_COMPLETE` | 모두: sacct 주 잡 줄 `State = COMPLETED` · `ExitCode = 0:0` · `Elapsed ≤ 72:00:00` · `job_end.json` (같은 job id · returncode 0) · `log.liggghts` 마지막 thermo step = 7,716,595 · `Loop time` 줄 = 4 · `post/` 이름 = `mix_<32976·i>.liggghts` (i = 1 … 234) 정확히 |
| **기술 결측** `TECH_MISSING` | 위 하나라도 어긋남 · `TIMEOUT` = *"72 h 넘김 = 기술 결측"* · 재개 없음 · 자동 재제출 없음 · 다음 = 1저자 · 세션 결정 |
| **아직** `NOT_TERMINAL` | sacct 상태가 살아 있음 · 모름 · 제출 안 됨 → 기다린다 (취소 · 재제출 안 함 · `collect` 거부) |
| 짝 | 둘 다 완주 = `TECH_COMPLETE` · 하나라도 아직 = `NOT_TERMINAL` · 그 밖 = `TECH_MISSING` |

판정에 안 쓰는 정보 = ERROR 줄 수 · 첫 · 끝 원자 수 · 최신 restart.  **이 묶음은 판독 · 지도 값 · 겹침 계약을 계산하지 않는다** (G4 관측기 · 런 뒤 · 따로).

회수 묶음 (`collect`): 팔마다 `log.liggghts` · `job_start.json` · `job_end.json` · 제출 claim · receipt · `simulator.stdout` · `simulator.stderr` · Slurm 로그 (파일당 끝 20 MB) · `sacct.txt` · `post_manifest.tsv` · `restart_manifest.tsv` + `endcheck.json` · `hygiene.json` (파일마다 홈 경로 · 사용자 이름 · 기계 이름 개수 — 리포 반입 전 가림) · `return.json` (표지 · 핀 · 판정) · `SHA256SUMS` → `d3_r1b3_return.tar.gz` + `.sha256`.

## 5. 확인한 것 · 못 한 것

- 시험 (가짜 sbatch · squeue · sacct · sinfo · sacctmgr · scancel · df · ldd · mpirun · lmp): 풀기 → 관문 → 제출 → 상태 → 끝 판정 → 회수 끝-끝 · 관문마다 실패 (블록 md5 · 짐 sha · 덱 1 바이트 · 등록판 sha · 등록 커밋 빈칸 · 같은 이름 잡 · CPU 합 (60 경계 · 모르는 상태) · 디스크 바닥 경계 · 출력 폴더 있음 · `-n` ↔ `-np` · 72 h 아닌 한도 · 런타임 신원 · 라이브러리 · 스케줄러 변수 · 낯선 폴더 · 자리 바꾸기) · TIMEOUT · 짧은 로그 · 충돌 · 아직 · sbatch 실패 (재시도 0) = 31/31 (`checks/test_output.txt`) · 시험 먼저 빨간 기록 `checks/red_record.txt` (0/29 → 시험 둘 더 · 각각 빨강 → 초록).
- `check_g3.py` 다시 = 27/27 · 커밋된 출력과 바이트 같음 (`checks/check_g3_rerun.txt`).
- Q11 (가) `scripts/check_contact_validity.py` 정적 덱 + 메타 읽기 = **도구 없음** (`checks/q11_contact_validity.txt`).
- **한정** — 라이브러리 30 · conda 패키지 7 sha256 대조 없음 (⑤) · 잡 안 conda 활성화 없음 (B1 제출기와 같은 제한 환경 · ⑧) · inode · OST · quota 바닥 = 정보 줄만 · 실제 Slurm · LIGGGHTS 로그 꼴은 가짜로만 시험 (`Step Atoms …` 머리 · `Loop time` 줄 · sacct 주 잡 줄) · `start` 가 첫 팔 제출 뒤 둘째 팔에서 실패하면 첫 팔은 혼자 돈다 (HOLD 표지 · 1저자 결정).
- **[미확인]** — ① B 배포에 R1_B3 후보 줄 · ⑦ WSL PASTE 원문 · ⑧ B1 · B2 의 바이너리 · mpirun 경로와 셸 환경 · ibb 로그인 노드 python 판 (실행기는 3.6 문법 · 표준 라이브러리만 · 선례 제출기가 `capture_output` 을 써서 3.7 이상으로 보인다 = 추정).

## 실행 기록 (세션 · 1저자 화면에서 옮김)

- ✅ **12-21 10:13 UTC (19:13 KST) 제출** — 1저자가 ibb 에서 실행 (짐 풀기 · 관문 = 영수증 폴더 `check_20261221T100443Z_*` · `check_20261221T100444Z_*` 두 개 · `start.json` 없음을 확인한 뒤 → 실행 파일 두 개를 sha 앞 16 글자로 찾아 export → `check` → `start` 한 번).  `status` 첫 화면 = `PRECAL_R1_B3_U` job **435177** · `PRECAL_R1_B3_C` job **435178** · 둘 다 RUNNING 0:08 · 한도 `3-00:00:00` · step 아직 없음 (로그 전).  `START DONE` 줄 원문은 받지 못함 [미확인] — 두 job 번호 · RUNNING 은 `status` 화면으로 확인.  같은 때 1저자 계정의 다른 GPU 파티션 잡 하나 (D3 와 무관 · 이름 겹침 없음).
- 다음 = 두 잡이 큐에서 빠진 뒤 §2 (마) `endcheck` → `collect` → (바) 가져오기 → 세션 반입 · 그 뒤 실험 승인 요청 붙일 글 (세션 몫 · `SELF-254`).  개발 자료 · 판정 아님 · 보정 전 탐색 (미보정) 그대로.
- 12-21 15:17–15:18 UTC (12-22 00:17–00:18 KST) 중간 화면 (1저자 · `status` · 이른 `endcheck` · `collect`) — `PRECAL_R1_B3_U` 435177 RUNNING 5:03:18 / 한도 3-00:00:00 · step 1,121,213 / 7,716,595 · `Loop time` 3/4 · post 41/234 · 최신 restart 35,193,457 B (서버 시각 14:15) · `PRECAL_R1_B3_C` 435178 RUNNING · step 1,705,000 / 7,716,595 · 3/4 · post 61/234 · restart 34,163,889 B (서버 시각 15:12) · `endcheck` = 두 팔 NOT_TERMINAL · `PAIR NOT_TERMINAL` (기다린다 · 취소 · 재제출 안 함) · `collect` = `COLLECT REFUSED: not terminal yet` (설계대로 · 묶음 없음).  끝 [추정 · 선형 외삽 · 걸음 셈과 post 셈 두 값] = C ≈ 12-22 14–18 시 KST · U ≈ 12-23 0–6 시 KST · 한도 끝 = 12-24 19:13 KST.  그 뒤 = 위 '다음' 줄 그대로 · 본 세션 몫 (복귀 인계 `docs/handoff_return_to_stoic_knuth_20261222.md` §3 · §6).
- 12-21 19:10 UTC (12-22 04:10 KST) 중간 화면 (1저자 · `status`) — `PRECAL_R1_B3_U` 435177 RUNNING 8:56:57 / 한도 3-00:00:00 · step 1,705,000 / 7,716,595 · `Loop time` 3/4 · post 63/234 · 최신 restart 34,190,897 B · `PRECAL_R1_B3_C` 435178 RUNNING 8:56:57 · step 2,345,000 · `Loop time` 3/4 · post 89/234 · 최신 restart 35,160,017 B · 끝 [추정 · 두 화면 사이 속도 선형] C ≈ 12-23 13 시 · U ≈ 12-23 20 시 KST (한도 12-24 19:13 KST).
