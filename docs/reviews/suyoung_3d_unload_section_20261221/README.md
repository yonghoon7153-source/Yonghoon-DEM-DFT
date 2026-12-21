# Suyoung 3D 가압 → 탈압 단면 계산 — GPU 한 장 블록 (2026-12-21)

**개발 자료 · 격자 미수렴 · 물리 판정 아님.**  이 폴더는 GPU 런 하나를 내는 블록만 담는다 (제출 = 1저자).

## 목적

12-15 비준 항목 Q1 (나) — *"가압 → 탈압 단면 그림 쪽 계산을 '개발 자료 · 격자 미수렴' 표지로 먼저"* (진행 기록 `docs/session_20260923_progress.md` 12-15 16:30 KST 줄).  여기서는 그 계산의 GPU 몫 (가압 → 탈압 끝 상태 하나) 만 만든다.  단면 그림 (CPU 후처리) 은 따로 한다.

## 결정 (1저자 12-21 *"둘 다 권고대로"* = 계획 Q1–Q5 권고대로)

| Q | 정한 것 |
|---|---|
| Q1 시작 상태 | A = 새 런 · 잠근 생산자 `scripts/suyoung_3d_am_benchmark.py` (고치지 않음 · sha256 = 러너 핀 표) · 8 셀 · seed 101 · Wave 1F 팔 ① `w1f_m3_mu25_v0025_8c_s101` 과 같은 공통 인자 · 바뀌는 것 넷 = 팔 이름 `ulsec_m3_mu25_v0025_8c_s101` · 표지 (`DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014`) · `--out` · `--save-state` (둘 다 실행 폴더 기준 상대 경로) |
| Q2 격자 | 8 셀 (격자 미수렴 표지) |
| Q3 응력 지도 | 만들지 않음 |
| Q4 리뷰 | 개발 자료 — 바깥 반박 리뷰 없음 |
| Q5 자원 | RTX 3090 한 장 · 약 3 h 예상 · 이번 주 · 다른 사용자와 카드 나누기 = 1저자 판단 |

Slurm 자원 = GPU 1 · 잡 1 · `--time=12:00:00` · `--mem=16G` · `--cpus-per-task=20` (노드 1/4 몫 = Wave 1G 레인당 20 과 같음) · `--no-requeue`.

## 런이 내는 것 (서버 실행 폴더 ulsec_run_20261221 의 out_ulsec 밑)

| 파일 | 무엇 |
|---|---|
| `ulsec_m3_mu25_v0025_8c_s101.json` | 생산자 영수증 — 탈압 쪽 값 (`detached` · `detach_stabilization_complete` · `recontact_after_detach` · `springback_pct` …) |
| `ulsec_m3_mu25_v0025_8c_s101_state.npz` | 가압 → 탈압 끝 상태 = 단면 후처리의 입력 · **서버에 남김** (회수 묶음에는 sha256 만) |
| `end_check.json` | 끝 판정 (아래 표) |
| `env_ulsec.json` · `ulsec_job.log` · `u10_cuda.json` | 환경 기록 · 단계 로그 · cuda 단위 시험 |

## 끝 판정 기준 (런 전에 적음 · 러너 endcheck 가 강제 · status · collect 도 같은 함수)

| 기준 | 어기면 |
|---|---|
| 생산자 rc 0 | 기술 오류 `TECH_ERROR` (재접촉만 어긋난 rc 1 은 아래 '탈압 재접촉') |
| `status` = `AM_3WAY_PASS` | 〃 (재접촉만 어긋난 `AM_3WAY_INCOMPLETE` 도 같음) |
| `reached_target` = true | 〃 |
| `detached` = true | 〃 |
| `detach_stabilization_complete` = true | 〃 |
| `recontact_after_detach` = false | true 면 결과를 지우지 않고 **'탈압 재접촉'** 표지 `UNLOAD_RECONTACT_HOLD` (Wave 1F 규칙 (나) · 재접촉만 어긋난 꼴일 때만) |
| state npz sha256 = 영수증 `state_npz_sha256` | 기술 오류 |
| 12 h 안 | **'시간 제한 끊김'** `TIME_LIMIT_CUT` · 다시 내지 않음 |
| 어떤 결과에도 자동 재제출 · 재실행 없음 | — |

- 끝 rc: PASS 0 · TECH_ERROR 1 · UNLOAD_RECONTACT_HOLD 10 · TIME_LIMIT_CUT 11 · NOT_FINISHED (아직 큐) 12.
- 영수증 묶음 (8 셀 · seed 101 · 팩 sha · BC 세대 · 마하 · 마찰 · 목표압 · 이름 · 표지 · 저장 경로 · `physics_result` false) 이 하나라도 다르거나, 판정 칸끼리 서로 어긋나면 기술 오류.  생산자의 Wave 1C 묶음 검사기는 Wave 1C 역할 · 기본 표지만 받으므로 영수증 키를 직접 본다.

## 붙여 넣는 법 (서버 홈에서)

1. 서버 홈에 코드 묶음이 없으면 먼저 올린다: `scp -P <포트> ulsec_code.tgz <계정>@<주소>:~/`
2. `ulsec_block.txt` 전체를 붙여 넣는다 → `UNPACK_OK` 와 `CHECK_OK` 가 나오면 끝 (제출하지 않는다 · 붙여 넣기가 깨지면 `PASTE_CORRUPTED` 로 아무것도 안 함).

1저자 GO 뒤 (명령 한 줄씩):

```
bash ulsec_run_20261221/ulsec_run.sh start --confirm-first-author-go
bash ulsec_run_20261221/ulsec_run.sh watch
bash ulsec_run_20261221/ulsec_run.sh collect
bash ulsec_run_20261221/ulsec_run.sh stop --confirm-first-author-stop
```

watch = 30 초마다 status (큐 · sacct · 단계 · 끝 판정) · collect = 잡이 큐에서 빠진 뒤 회수 묶음 `ulsec_return_<JOBID>.tgz` · stop = 기록한 우리 잡 번호만 취소.  가져오기: `scp -P <포트> <계정>@<주소>:~/ulsec_run_20261221/ulsec_return_<JOBID>.tgz .`

## 지킨 것

- 실행 폴더 = 러너 자신의 폴더 · 블록의 폴더 변수 이름 = `ULSEC_RUN_DIR` — 다른 블록이 셸에 남긴 RUN_DIR 를 읽지 않으므로 Wave 1G · 1H 폴더에 쓰지 않는다.
- 고정 인터프리터 `$HOME/gpu-venv/bin/python` (셸의 PY · PY_VENV 를 읽지 않음 · SELF-237) · python 3.10.x · numpy 1.26.4 · taichi 1.7.3 관문 = check · GPU 잡 · endcheck · collect.
- 시간 확인 = `sacct -j <잡 번호>` 만 (SELF-247).
- 제출 전 관문: 블록 md5 · 코드 4 파일 sha256 (생산자 3 = Wave 1G 핀 표 + 회수 위생 도구 `scripts/suyoung_3d_wave1g.py`) · 파티션 up · 빈 카드 ≥ 1 과 CPU 20 이 남은 노드 · 같은 이름 잡 없음 · 계정 GPU + 1 ≤ 5 · CPU 몫 · 지금 + 12 h ≤ GPU 배정 끝 (2027-01-02 00:00 KST).
- 잡 안 관문: GPU 정확히 한 장 · 코드 핀 · 버전 · U10 cuda 단위 시험 — 하나라도 실패하면 생산자를 돌리지 않는다.
- 회수: 버전 · 코드 핀을 다시 본 뒤 고정 위생 도구 (금지 문자열 · CR · BOM) → 실행 계정 · 호스트 이름 · 홈 · 실행 폴더 경로 검사를 통과해야만 묶는다 · 걸리면 묶지 않고 파일 이름만 보인다 (맞은 글자는 안 보임) · tar `--owner=0 --group=0 --numeric-owner` · `SHA256SUMS` · state npz 와 Slurm stdout 은 서버에 남기고 크기 · sha256 만 기록.

## 알려진 한계 · 미확인

- 최대 하중 걸음 480,000 = Wave 1F 빌더 값 (Wave 1G 공통 명세는 600,000 에 `--gpu-mem 18.0` 명시) — Q1 대로 Wave 1F ① 을 그대로 따랐다 · Wave 1F ① 은 162,280 걸음에서 목표에 닿았다 (한도에 걸리지 않음).  `--gpu-mem` 은 넘기지 않는다 = 생산자 기본 18.0.
- 생산자 GPU 한도는 nvidia-smi 첫 줄을 읽는다 (W1GT-05 부류) — Slurm 이 준 카드가 그 첫 줄인지 [미확인] · 줄 수는 환경 기록에 남긴다 · VRAM 관문은 없다.
- 메모리 16G: 8 셀 최대 RSS ≈ 5,000,000 kB (≈ 5 GB) [추정 — Wave 1G 완료 표지의 ru_maxrss 10 셀 9,909,540 kB · 12 셀 16,876,624 kB 를 셀³ 로 줄임] · 시간 ≈ 3 h [추정 — Wave 1F ① 완료 표지 wall_s 9,597].
- 빈 카드 질의 꼴 = Wave 1F 블록 것 · 계정 GPU 수 = squeue `%b` × 노드 수 (같은 블록 꼴) — `--gpus` 로 낸 잡은 못 셀 수 있다 [미확인].
- 탈압 재접촉이면 잡 끝 rc 10 → Slurm 에는 FAILED 로 보이지만 결과는 보존된다.
- Wave 1F ① 과 비트까지 같기를 기대하지 않는다 (이름 · 표지 · 경로가 다르고 GPU 계산은 비결정적일 수 있다).

## 하지 않은 것

- 단면 CPU 후처리 — 단면 도구를 만들고 시험한 뒤 따로 블록으로.
- 응력 지도 (Q3).
- Wave 1H 는 건드리지 않는다.
- 자동 재제출 · 재실행.

## 파일

| 파일 | 무엇 |
|---|---|
| `ulsec_run.sh` | 러너 (unpack · check · start · status · watch · endcheck · collect · stop) |
| `ulsec_block.txt` | 붙여 넣기 블록 — `scripts/make_suyoung_3d_ulsec_block.py` 가 만든다 (`--check` = 동기 검사 · `--make-code-tgz <경로>` = 코드 묶음 · uid/gid 0:0 · 같은 입력이면 같은 바이트) |
| `scripts/test_suyoung_3d_ulsec_block.py` | 시험 (가짜 Slurm · 가짜 생산자) |

공통 인자의 근거 = `scripts/suyoung_3d_wave1f.py` 의 팔 인자 빌더 · Wave 1F ① 영수증 `docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_8c_s101.json` · 러너 꼴 = `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` 를 GPU 팔 하나로 줄인 것.

## 단면 CPU 블록 (12-21 · 반입 `f6c141f5a` · `96e5584c6`)

> ✅ 12-21 18:4x — 실행 · 회수 · 반입: 잡 435128 COMPLETED (01:33 · 종료 0:0) · 끝 판정 **PASS** (end_rc 0) · 결과 넷 · 그림 초안 (이 컨테이너 · 랩 글꼴 없음 = '초안' 칩) = `docs/data/suyoung_3d_unload_section_20261221/README.md` §5.
> ✅ 12-21 19:2x — 마지막 그림 (1저자 PC · 랩 글꼴 · '초안' 칩 빠짐) = `docs/data/suyoung_3d_unload_section_20261221/section_render_final_20261221/` · 받은 묶음 sha256 `23956abd…54da` · 기록 = 그 데이터 README §5 의 '마지막 그림' 줄.

| 파일 | 무엇 |
|---|---|
| `section_run.sh` | 실행기 (unpack · check · start · status · watch · endcheck · collect · stop) · md5 `240099d227810314d5456e22e518955e` |
| `section_block.txt` | 붙여 넣기 블록 (첫 줄 `set +H`) · md5 `741c5596a172381b6ea6676727bbf0bb` — `scripts/make_suyoung_3d_ulsec_section_block.py` 가 만든다 (`--check` · `--make-code-tgz <경로>` = 단면 도구 하나 · sha256 `6ee39696…34ee`) |
| `SECTION_RUN.md` | 실행 안내 · 끝 판정 기준 (런 전에 적음) · [미확인] · [추정] |
| `scripts/test_suyoung_3d_ulsec_section_block.py` | 시험 10 (가짜 Slurm) · 빨간 기록 = `section_red_record.txt` (조수 스크래치 사본 · 경로 가림 · 10/10 실패 → 구현 뒤 10/10 · 빨간 기록 뒤 시험 하나 더 = 도구가 신호로 죽으면 TECH_ERROR) |
