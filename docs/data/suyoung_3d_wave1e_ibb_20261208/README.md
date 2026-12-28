# 수영 3D Wave 1E — ibb 제출 블록 (개발 자료 · Model 3 full_mpm · 8c 기준 · lab20261014)

> ⚠ **옛 접촉 규칙의 숫자 (표지 2026-12-28)** — 이 폴더의 숫자는 알갱이 사이의 틈을 재지 않는 옛 접촉 규칙으로 누른 침대에서 나왔다.  그 규칙에서는 알갱이가 이웃에 닿기 전에 멈춰 가짜 틈이 남고, 답이 격자를 따라 움직인다 (작은 침대에서 확인 · `docs/data/suyoung_3d_gap_only_20261228/README.md` · 원장 `SELF-262` · `SELF-263`).  판정과 숫자는 그대로 두되 전극의 값으로 쓰지 않는다.  새 규칙의 값은 `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 의 계산에서 낸다.

- **지위**: 블록 초안 · 결과 0 건 · 실행 0 · 제출은 1저자 발사 GO 뒤 (등록 §7-4 — 등록 끝에 날짜 · 말 한 줄).  라벨 `DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014` (등록 머리의 제안 그대로) · 숫자 표지 = **개발 자료 · GPU 첫 실행** · `physics_result` · `stage3_go` · `three_dimensional_go` 모두 false.
- **계약**: `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md` §2 · §3 · §4 · §7 + 1저자 12-08 결정 (팔 ①–⑧ · 장 배치 · `--time=19:00:00` · 2027-01-02 전 · 본 세션이 등록 §10 으로 커밋).  재접촉 규칙 Q1 (나) = 평가기 쪽 (따로) · 이 블록 밖.
- **생산자**: `scripts/suyoung_3d_am_benchmark.py` RUN_3WAY · `scripts/suyoung_3d_stage4_dev.py` · `scripts/additives.py` = Wave 1D 생산자 커밋 d84db0237 과 바이트 같음 (3 파일 · 잡과 점검이 sha256 으로 확인) · 바꾸지 않음 (Q4).
- **ibb 규칙**: `docs/ibb_gpu_20261203/README.md` §5 · §12 · §13 (rtx3090 · qos rtx3090-5 · 한 잡 = 한 노드 `-N 1` · `--time` ≤ 7 일 · `set +H` · 제출 전 `sinfo` · `squeue` · `watch -n 30`).  주소 · 포트 · 계정 · 노드 이름 · 홈 절대 경로는 이 폴더 어디에도 없다 (자리표시 `<PORT>` · `<USER>` · `<IBB_HOST>` · `<DL>` · `<리포>` 는 1저자가 채운다).

## 1. 파일

| 파일 | 무엇 |
|---|---|
| `plan.json` | 기계가 읽는 계획 — 팔 8 (μ · Mach · cells · shift · seed · 역할 · 출력 이름 · 생산자 시계 일정) · 장 셋 · Slurm · 사전 점검 · 끝 판정 기준 · 회수 목록 · 어림 |
| `run_wave1e_ibb.sh` | Slurm 잡 (sbatch 대상) — 관문 → 장마다 U10 → 팔 차례로 → 상태 JSON · SHA256SUMS |
| `w1e_ibb.sh` | ibb 로그인 쪽 도구 — check · start · resume · watch · status · collect |
| `w1e_ibb_block.txt` | 붙여넣기 블록 (DEM1 꼴 md5 게이트 · `docs/dem1/dem1_kit/tool/make_block.sh` 와 같은 생각) — 위 두 파일을 쓰고 md5 가 맞을 때만 `check` (제출 안 함) |
| `scripts/make_suyoung_3d_wave1e_ibb_block.py` | 블록 생성기 (`--check` = 블록이 두 파일과 맞는지) |
| `scripts/test_suyoung_3d_wave1e_ibb_block.py` | 시험 (가짜 Slurm 건식 실행 포함) |

## 2. 팔 · 장 배치 (1저자 12-08 · 어림 = 등록 §3 · 추정)

| 장 | 차례 | 팔 | μ_AM_SE | Mach | cells | shift | seed | 역할 | 어림 |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| GPU0 | 1 | ② w1e_m3_mu25_v00125_8c_s101 | 0.25 | 0.00125 | 8 | 0 | 101 | QS 반속 짝 | 5.38 h (나쁜 경우 6.98 h) |
| GPU0 | 2 | ⑥ w1e_m3_mu25_v0025_8c_s303 | 0.25 | 0.0025 | 8 | 0 | 303 | 3 시드 | 2.32 h |
| GPU1 | 1 | ③ w1e_m3_mu25_v0025_10c_s101 | 0.25 | 0.0025 | 10 | 0 | 101 | 8c → 10c 정련 | 5.3–5.9 h |
| GPU1 | 2 | ① w1e_m3_mu25_v0025_8c_s101 | 0.25 | 0.0025 | 8 | 0 | 101 | 주 기준팔 | 2.35 h |
| GPU2 | 1 | ⑧ w1e_m3_mu00_v0025_8c_s101 | 0 | 0.0025 | 8 | 0 | 101 | 보고 전용 (μ 0 대조) | 2.53 h |
| GPU2 | 2 | ⑤ w1e_m3_mu25_v0025_8c_s202 | 0.25 | 0.0025 | 8 | 0 | 202 | 3 시드 | 2.46 h |
| GPU2 | 3 | ④ w1e_m3_mu25_v0025_8c_sh05 | 0.25 | 0.0025 | 8 | 0.5 dx | 101 | 8c 0.5 dx 이동 | 2.45 h |
| GPU2 | 4 | ⑦ w1e_m3_mu25_v0025_6c_s101 | 0.25 | 0.0025 | 6 | 0 | 101 | 보고 전용 (세 수준 증분비) | 0.81 h |

- 장 합: GPU0 7.70 h (나쁜 경우 9.30 h) · GPU1 7.65–8.27 h · GPU2 8.25 h → **잡 ≈ 8.25–9.29 h (추정 · 1저자 표기 8.3–9.3 h)** · `--time=19:00:00` = 나쁜 경우의 2.04 배.
- 공통 인자 = Wave 1D 등록 §4 공통 고정 규격과 같은 꼴 (`--am-model full_mpm` · `--dens-gen lab20261014` · `--damp-load-dev 0.0` · `--damp-unload 0.05` · `--voxel-downsample 1` · `--max-load-steps 480000` · `--save-state` · `--label` · `--arch cuda`) — 나머지 (상자 20×20×18 · AM 16 · 0.30 GPa · μ_SE_SE 0 · μ_AM_AM 0.25 · hold 400 · 탈압 상한 16000) 는 생산자 기본값 (Wave 1D 와 같음 · 시험이 생산자 파서로 대조).
- 생산자 시계 일정 (plan.json 의 팔마다 · 생산자 함수로 계산 · 등록 §3 값과 같음): 8c dt 1.658457e-4 · hold 660 · 탈압 상한 105,628 (② 211,257) · 10c dt 1.326766e-4 · 825 · 132,035 · 6c dt 2.211277e-4 · 495 · 79,221.

## 3. 순서 (1저자)

1. **연구실 PC (WSL)** — 코드 묶음을 만들어 ibb 실행 폴더로 보낸다 (Wave 1C 의 입력 묶음과 같은 길 · 서버 사이 파일은 연구실 PC 를 거친다):

   ```bash
   cd <리포> && git fetch origin claude/stoic-knuth-NObVQ
   git archive --prefix=code/ d84db02379e57733463318faac46684460e83693 scripts/suyoung_3d_am_benchmark.py scripts/suyoung_3d_stage4_dev.py scripts/additives.py | gzip -n > <DL>/w1e_code_d84db0237.tgz
   ssh -p <PORT> <USER>@<IBB_HOST> 'mkdir -p suyoung3d_w1e_20261208'
   scp -P <PORT> <DL>/w1e_code_d84db0237.tgz <USER>@<IBB_HOST>:suyoung3d_w1e_20261208/
   ```

2. **ibb 로그인 셸** — `w1e_ibb_block.txt` 를 통째로 붙여넣는다.  `set +H` → 파일 둘 (잡 · 도구) → md5 가 맞으면 사전 점검만 (제출 안 함 · 코드 묶음은 이때 풀고 sha256 확인).  md5 가 다르면 *"붙여넣기가 깨짐"* 만 찍고 아무것도 안 한다.
3. **1저자 발사 GO 뒤** — `bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh start` (점검을 다시 하고 다 통과할 때만 sbatch · 잡 번호 = 실행 폴더의 w1e_jobid.txt).
4. **감시 (이 잡만)** — `watch -n 30 bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh watch` (장마다 지금 팔 · 몇 분째 · 어림 · done 표지 n/8).  한 번 보기 + sacct = `status`.
5. **끝난 뒤** — `bash ~/suyoung3d_w1e_20261208/w1e_ibb.sh collect` → 작은 묶음 w1e_ibb_jsons_(잡 번호).tgz (영수증 · 상태 · env · U10 · 표지 · 장 · 팔 로그 · SHA256SUMS · Slurm 출력 · sacct · 가져올 목록 · npz 없음 · 로그의 홈 경로 → `~` · 계정 → USER) + npz ① ② ③ ④ (등록 §3 — 사후 ANALYZE_STATE) 를 가져올 scp 줄을 찍는다 (자리표시).  ⑤ ⑥ ⑦ ⑧ npz 는 ibb 에 둔다.  시간 제한 등으로 끝 표지가 없으면 `collect partial`.
6. **이 블록 밖 (다음)** — 본 세션 반입 → Wave 1E 평가기 (Q1 (나) · 따로 · 결과 전에 · 시험 먼저) → VERIFY · EVAL 셋 → ANALYZE_STATE 12 건.

- 같은 폴더에서 다시 제출 = `resume` (done 표지 팔은 잡이 건너뜀 · 표지 없이 남은 반쪽 출력은 partial 폴더로 옮긴 뒤 다시 돈다 · rc 와 상관없이 표지가 있는 팔은 자동으로 다시 돌리지 않는다 — 다시 돌릴 팔은 1저자가 표지를 치운다).

## 4. 사전 점검 (`check` · `start` · `resume` — 하나라도 못 지나면 *"제출 안 함"*)

1. 잡 파일 있음 · `bash -n` 통과.
2. 생산자 코드 sha256 3/3 (실행 폴더의 code/scripts · 없으면 코드 묶음을 풂 · 다르면 멈춤).
3. ~/gpu-venv 판 = python 3.10.x · numpy 1.26.4 · taichi 1.7.3 (Wave 1D env 영수증 판).
4. 지금 + 19 h ≤ 2027-01-02 00:00 KST (잡에도 `--deadline=2027-01-02T00:00:00`).
5. `squeue` 성공 (실패를 빈 큐로 읽지 않음) · 같은 이름 잡 (w1e_full) 없음.
6. 계정 GPU (`%b` 의 gpu 수 합) + 3 ≤ 5 · qos rtx3090-5 의 CPU (`%C` 합) + 60 ≤ 100.
7. `sinfo` 성공 · 한 노드에 빈 RTX 3090 ≥ 3 장 + 빈 CPU ≥ 60 · 노드 상태 idle 또는 mix (노드 이름은 찍지 않고 '노드 1 · 2' 로).
8. `start` 는 출력 폴더가 비어 있을 때만 (있으면 `resume`).

## 5. 잡 안에서 (`run_wave1e_ibb.sh`)

- 팔 전 관문 (하나라도 실패 = 팔 0 · GATE_FAIL · RC 3): `--confirm-first-author-go` · 배정 GPU 정확히 3 장 (겹침 · 빈 번호 거부) · 노드 1 · 생산자 sha256 3/3 · venv 판.  `module load cuda/12.1` 실패는 경고만 (U10 이 GPU 를 본다).  잡은 `set -u` 로 돌지만 `module` (셸 함수) 과 venv `activate` 는 `set +u` 안에서 부른다 — 그 안의 안 묶인 변수 하나가 배치 셸 전체를 끝내지 않게 (건식 시험이 찾은 결함 · 아래 §7).
- 장마다 자기 GPU 로 U10_UNIT → 실패하면 그 장의 팔은 돌리지 않고 notrun 표지 · 다른 장은 그대로.
- 팔마다 자기 로그 · 영수증 JSON · npz · done 표지 (rc · 영수증 · npz 유무 · sha256 · 시작 · 끝 · 걸린 초).  팔이 실패해도 그 장의 다음 팔은 돈다.
- 세 장 끝 → wave1e_run_status.json (팔마다 rc · 영수증 status · 재접촉 칸 · npz sha256 = 영수증 값인지 · 이름 대조) · SHA256SUMS · JOB_FINISHED · 끝 줄 `=== WAVE1E_RUNNER_RC=n ===`.  **판정은 하지 않는다** (Wave 1E 평가기 몫).

## 6. 끝 판정 기준 (제출 전에 정함 · ibb §13-5)

- 잡 끝 (큐에 없음) + JOB_FINISHED 에 그 잡 번호 + 로그 끝 줄 `WAVE1E_RUNNER_RC`.
- RC 0 = 8 팔 모두 영수증 + npz sha256 = 영수증 값 + 이름 대조 통과 · RC 1 = 빠지거나 어긋난 영수증 (상태 JSON 의 목록) · RC 3 = 팔 전 관문 실패.
- rc 1 + 영수증 (예: 재접촉 `AM_3WAY_INCOMPLETE`) = 기록된 결과 — 자동 재실행 없음 · 판정 = Wave 1E 평가기.

## 7. 시험 · 건식 실행 (이 컨테이너 · 2026-12-08)

- `scripts/test_suyoung_3d_wave1e_ibb_block.py` — 시험 먼저 커밋 (이 폴더 없음): 시험 함수 49 · 보고 46 (클래스 준비 오류 1 이 함수 3 을 묶음) · 통과 0 (실패 2 · 오류 44 · 건너뜀 1) → 구현 뒤: 51 (구현 뒤 2 개 더함 — watch 의 '돌고 있는 팔' · `set -u` 아래 module 함수 · activate) · 통과 50 · 건너뜀 1 (CPU 연기 시험 = taichi 있을 때만 · `W1E_SMOKE_PY` 를 주면 통과).
- 건식 시험이 찾은 결함 1 (고침): 잡의 `set -u` 아래에서 `module` 셸 함수가 안 묶인 변수를 읽으면 배치 셸이 'SHA 3/3 OK' 바로 뒤에 끝났다 (팔 0 · RC 줄 없음) → `module` · `activate` 를 `set +u` 안에서 부름 (시험 = 고치기 전 실패 → 뒤 통과).
- 시험이 옳은 이유로 실패하는지 (변이 11 · 스크래치 · 리포에 넣지 않음): 장 순서 바꿈 · 실패 뒤 장 멈춤 · 장 ↔ GPU 번호 · 빈 CPU 무시 · gres 표기 하나만 읽기 · squeue 실패를 빈 큐로 · `--time` 9 h · `--grid-origin-shift` 빠짐 · collect 가 npz 전부 · 같은 이름 잡 검사 꺼짐 · venv 판 관문 꺼짐 → 11/11 잡힘 (처음엔 2 개 놓침 — 같은 이름 잡 시험이 다른 점검 때문에 통과하던 것 · 끝-끝 시험이 블록을 다시 만들지 않던 것 → 멈춤 시험마다 '⛔ 점검 줄 정확히 1 개 + 그 문구' 로 고침).
- 건식 실행 = 가짜 Slurm (sinfo · squeue · sbatch · scontrol · sacct · nvidia-smi · date) + 가짜 생산자 python (RUN_3WAY 의 인자 · CUDA_VISIBLE_DEVICES 기록) 로 진짜 잡 · 도구를 그대로 돌림: GPU 1,2,3 배정 → 장 0 · 1 · 2 = 장치 1 · 2 · 3 · 차례 그대로 · 장 안에서 앞 팔이 끝난 뒤 다음 팔 시작 · ② (장 0 첫 팔) 를 일부러 실패 → done 표지 rc 2 · 영수증 없음 · ⑥ 그대로 돎 · ⑧ rc 1 + 영수증 → ⑤ ④ ⑦ 그대로 · RC 1 · 상태 JSON 에 빠진 팔 ② · 사전 점검이 GPU 모자람 (노드마다 2 · 1 장 · drain 노드 · 빈 CPU 40) · 같은 이름 잡 · 계정 GPU 3 장 쓰는 중 (gres 표기 넷) · 계정 CPU · squeue · sinfo 실패 · 코드 sha256 · venv 판 · 마감 · 출력 있음 에서 sbatch 를 부르지 않음 · 블록 붙여넣기 = 파일 둘 바이트 같음 + 점검 · 깨진 블록 = 아무것도 안 함.
- 생산자 파서 대조: 건식 실행이 기록한 8 팔 인자를 진짜 `main()` 에 넣고 (실행 함수만 기록기로 바꿈) 받은 값 = 등록 값 (μ · Mach · cells · shift (0.5 → 0.5 · 0.5 · 0.5) · seed · 공통 기본값 · 라벨 · 출력 경로).
- CPU 연기 (진짜 생산자 · ① 의 인자 그대로 + `--arch cpu --cells 2 --max-load-steps 200 --hold-steps 20 --max-unload-steps 100` · python 3.11 + numpy 1.26.4 + taichi 1.7.3 · ibb 는 python 3.10.20): 66 s (첫 실행 124 s · 커널 컴파일 포함) · rc 1 = `AM_3WAY_INCOMPLETE` (200 걸음으로 0.30 GPa 에 못 닿는 것이 예상대로) · 영수증 · npz 생김 · npz sha256 = 영수증 값 · 라벨 · dens_gen · n_se 2555 · 충전 해시 = Wave 1D 시드 101 과 같음 (60db4631…).  물리 숫자 아님 (격자 2c · 걸음 몇 백).
- 충전 사전 점검 (등록 §7-3 · 기존 CPU 명령 `scripts/suyoung_3d_wave1d.py` PACKING_PRECHECK · numpy 1.26.4): 시드 101 · 202 · 303 = n_se 2555 · 충전 해시 셋 모두 Wave 1D 영수증과 같음 (60db4631… · 99f8d360… · 55ca3347…) — 충전은 cells · shift 와 무관 (Wave 1D 10 팔 확인).
- 철회값 스윕 (`scripts/check_review_findings.py` 의 ban_sweep 을 새 파일 7 개에만): 등록부 42 · 문제 0.  (리포 전체 `--ban-sweep` 은 15 분 안에 끝나지 않아 잘렸다 — 새 파일만 돌림.)

## 8. Wave 1D 와 같은 것 · 다른 것

- Wave 1D 발사 파일 (run_wave1d_ibb.sh) 은 리포에 없다 (agy 로컬).  구조는 Wave 1C 잡 출력 (`docs/data/suyoung_3d_wave1c_ibb_20261207/README.md` 의 잡 로그 사본) · Wave 1D 등록 · 회수 기록 (`docs/data/suyoung_3d_wave1d_ibb_20261207/README.md`) · 12-07 ibb GPU 잡 꼴 (`docs/handoff_subsession_to_agy_20261207.md` §3-3) 에서 다시 짰다 — 붙여넣기 = 랩 DEM1 md5 블록 꼴.
- 같음: 생산자 바이트 · 인자 꼴 · venv 판 · `--confirm-first-author-go` · 코드 sha256 관문 · U10 · 장마다 START / DONE 줄 · 상태 JSON · 출력 폴더 이름 꼴 (out_wave1d_… → out_wave1e_d84db0237_ibb) · 로그 가림.
- 다름: 팔 목록 · 격자 (8c 기준 · 10c · 6c) · 장 배치 (3 장) · 시간 (19 h) · 라벨 (WAVE1E) · U10 을 장마다 (Wave 1C 는 GPU 0 한 번) · 잡 안 VERIFY · EVAL 없음 (Wave 1E 평가기는 따로) · 마감 관문 · resume.

## 9. 확인 못 한 것

- ibb 의 실제 `sinfo -O … GresUsed` · `squeue %b` 출력 꼴 (리포 기록 = Slurm 22.05.2 · gres `gpu:rtx3090:4` 까지만 · GresUsed 꼴은 기록 없음) — 읽지 못하면 점검이 멈춘다 (fail-closed) · 그때 화면을 그대로 주면 고친다.
- `#SBATCH --deadline` 이 ibb 에서 받아지는지 (Slurm 22.05 에 있는 옵션 · 써 보지는 않음).
- 배치 셸의 `module` (없어도 경고만).
- 생산자의 GPU 메모리 읽기 (`query_gpu_mem_mb`) = 노드에서 처음 보이는 GPU (Wave 1D 영수증: 6c 팔도 8c 팔의 2,952 MB 를 기록) — 장치가 cgroup 으로 갈리지 않고 다른 사람 잡이 그 GPU 에 있으면 `device_memory_GB` 상한이 작게 잡힐 수 있다.  Taichi 1.7.3 은 메모리 풀을 늘려 가는 꼴이고 Wave 1D 8c 는 상한 18 GB 아래 2.9 GB 만 썼다 → 실패는 예상하지 않음 (공유 노드에서는 미확인 · 생산자는 바꾸지 않음).
- CPU 스레드 · 메모리: 60 CPU 한 배정 안에서 세 팔 · 스레드 환경 변수 안 줌 · `--mem` 안 줌 (Wave 1C · 1D 도 기본) — 실제 RSS 는 collect 의 sacct MaxRSS 로 본다.
- 실제 GPU 시간 (어림뿐) · 10c 팔 메모리 (등록 어림 ≈ 5.3 GB · 24 GB 안).
