# ibb GPU (RTX 3090 × 3 · 2026-12-03 ~ 2027-01-02) — 설정 기록 · 그 뒤 확인 · 열린 결정

> **출처** — 1저자 12-02 덧붙임 인계 (서브 세션) · 받은 ZIP `raw/ibb_gpu_20261202.zip` (바이트 그대로 · 10,697 B · sha256 `ace41c041b79834aaaa66ca6d8f5f3ac4f8ff6be967af0969486520a813aeb63` · 안의 `SHA256SUMS.txt` 일곱 줄 일치).
> 아래 §1–§7 = ZIP 의 `ibb_gpu_setup_record.md` (sha256 `9f448d0a…` · 1저자 실행 · 본 세션 안내) **본문 그대로** (12-02 관리자 답으로 바뀐 곳만 ⚠ 표시로 고침 · §10) · §8 = 그 뒤 1저자가 채팅으로 준 확인값 · §9 = 덧붙인 열린 결정 · 조건부 절차 · §10 = 관리자 답 (12-02).
> 같은 폴더: `gpu_test_1203.py` (시험 · ZIP 과 같은 바이트 `6fe86d79…`) · `install_block_20261202.txt` (GPU 노드 안 설치 블록 · `66e96be1…`).  ZIP 의 `prompt_*.md` 셋 (서브 세션 · DFT 쪽 · agy/Codex 실무에 붙인 글) 은 `raw/` ZIP 안에만 있다.
> 리포 공개 규칙: 서버 주소 · 포트 · 계정 · 노드 이름 · 홈 절대 경로 = 넣지 않는다 (로그인 = 1저자만).

---

## 원 기록 — `ibb_gpu_setup_record.md` (12-02)


> 서버 주소 · 포트 · 계정 · 노드 이름 · 홈 절대 경로는 넣지 않았다 (리포 공개 규칙). 로그인 = CPU 60 과 같은 서버 (1저자만 안다).

## 1. 배정 (기관 안내 · 12-02 받음)
- RTX 3090 GPU 3 장 · 기간 2026-12-03 ~ 2027-01-02 (한 달).
- qos `rtx3090-3` · partition `rtx3090` · 안내 예시 = 잡 하나에 `--gres=gpu:rtx3090:1 --cpus-per-task=20`.

## 2. 실측 (12-02 · sinfo · sacctmgr · GPU 노드 안)

| 항목 | 값 |
|---|---|
| partition rtx3090 | 노드 2 · 노드마다 RTX 3090 4 장 · 80 코어 · 메모리 515,000 MB · 시간 한도 14-00:00:00 (sinfo 값 · ⚠ 12-02 관리자 답 = 연속 최대 7 일 · §10) |
| qos rtx3090-3 한도 (한 사람) | CPU 60 · GPU rtx3090 3 · a100 0 · MaxWall 비어 있음 (partition 14 일 · ⚠ 운영 = 연속 최대 7 일 · §10) |
| qos cpu-60 한도 | CPU 60 · GPU 0 · MaxWall 비어 있음 |
| 계정 (assoc) 한도 | GrpTRES · MaxTRES · GrpJobs · MaxJobs 비어 있음 → 두 qos 를 따로 센다 (CPU 노드 CPU 60 과 GPU 노드 CPU 60 + GPU 3 을 동시에) |
| GPU | NVIDIA GeForce RTX 3090 · 24,576 MiB (cupy 가 본 전체 23.6 GiB) · 드라이버 570.124.06 · CUDA 12.8 |
| GPU 잡 하나 안 | nproc 20 · 노드 메모리 503 GB |
| 파이썬 | conda base 3.10.20 (로그인 · GPU 노드 같음) |
| 모듈 (앞 15 줄만 봄) | cuda 10.1 · 11.8 (기본) · 12.0 · 12.1 · singularity 3.7.1 · charliecloud 0.15 · conda-py39 · cmake 3.24.2 · EasyBuild 4.6.2 등 |
| GPU 노드 인터넷 | pypi.org 응답 200 |

- 안 본 것: 노드 사이 연결 속도 · CPU 모델 (lscpu) · 모듈 목록 15 줄 뒤.  (⚠ 12-02 — CPU 모델 = §8 · 노드 사이 = 고속망 (관리자 · 속도 값 미확인) = §10)

## 3. 일반 GPU 환경 `~/gpu-venv` (12-02 · GPU 노드 안에서 설치)
- 바탕 = conda base python 3.10.20 (`python3 -m venv`). base 의 python 을 업데이트하지 않는다 (venv 가 깨진다).
- 설치: `numpy<2` · scipy · pandas · matplotlib · `taichi==1.7.3` · cupy-cuda12x → numpy 1.26.4 · scipy 1.15.3 · cupy 13.6.0 · taichi 1.7.3.  pip freeze = ibb 의 `~/gpu-venv-freeze.txt` (리포에 없음).
- 쓰기 전: `module load cuda/12.1` → `source ~/gpu-venv/bin/activate`.
- ⚠ 이 판은 Rint ② R 사슬 판 (kgy: python 3.8.10 · numpy 1.24.4 · scipy 1.10.1) 과 다르다 → 봉인 · 등록 런에는 쓰지 않는다.  그런 런을 ibb 로 옮기기로 하면 그 판을 맞춘 venv 를 따로 만든다.

## 4. 시험 (`gpu_test_1203.py` · 이 묶음에 있음)

| 시험 | 결과 |
|---|---|
| cupy FP64 행렬곱 4096 × 4096 | 0.25 초 → 약 0.55 TFLOPS (2·4096³ ÷ 0.25 · FP32 의 1/64 급) |
| cupyx 희소 CG (n 200,000 삼중대각) | info 0 · 상대 잔차 7.6e-6 (기본 허용 1e-5) |
| Taichi | 1.7.3 · llvm 15.0.4 · arch=cuda · 작은 커널 값 맞음 (f999 = 1998) |

## 5. GPU 제출 블록 꼴
- 붙여넣는 블록이면 맨 앞에 `set +H` (#! 줄의 ! 가 막히지 않게).  출력 폴더 `logs/` 는 미리 만든다 (Slurm 이 만들지 않는다).

```
#!/bin/bash
#SBATCH --job-name=<이름>
#SBATCH --qos=rtx3090-3
#SBATCH --partition=rtx3090
#SBATCH --gres=gpu:rtx3090:1
#SBATCH --cpus-per-task=20
#SBATCH --time=<최대 7-00:00:00>
#SBATCH --output=logs/%x_%j.out
module load cuda/12.1
source ~/gpu-venv/bin/activate
python <스크립트> <인자>
```
- ⚠ 12-02 관리자 답: 잡은 연속 최대 7 일 (sinfo 의 14 일 아님) → `--time` 최대 `7-00:00:00` (위 블록 고침 · §10).
- 메모리가 큰 일은 `#SBATCH --mem=<크기>` 를 더한다 (기본값 [미확인]).
- 한 계산을 세 장에 나누는 것은 우리 코드 (STEP3 cupy 풀이 · Taichi MPM) 로는 안 된다 (한 장용).  세 장 = 서로 다른 계산 셋을 동시에.

## 6. 지킬 것
- 서버 접속 · 제출 · 회수 = 1저자.  Codex · agy 는 제출 블록만 준다.
- 봉인된 Rint ② R = kgy 만 (봉인 허용 기계에 ibb 없음).  Rint σ · R_j 값은 ibb 에서도 열지 않는다.
- ibb 에서 처음 낸 숫자 = '개발 자료 · ibb 첫 실행' 표지 → 원래 기계와 같은 입력으로 한 번 대조한 뒤에만 이전 결과와 나란히 둔다.
- 24 GB 를 넘는 일 (corner · 384 격자 MPM) 은 여기서도 안 된다.  LIGGGHTS 는 CPU 일 (cpu-60).

## 7. 열린 것 (1저자)
- Q1 쓰임새 — 권고: ① Rint ② 판정 밖 런 (부록 팔 등 · 등록에 ibb 를 넣는 개정 + kgy↔ibb 같은 결과 대조 한 번 먼저) ② 수영 3D MPM · R 남은 점은 kgy 그대로.
- Q2 맡을 곳 — 권고: 등록 개정 · 기록 = Claude 세션 · 제출 블록 = Rint 는 Codex 실무 · 수영은 agy 실무 · 제출 · 회수 = 1저자.
- Q3 수영 3D 를 R 끝나기 전에 ibb 에서 시작할지 (1저자 11-10 = 3D 는 R 뒤) — 권고: 예 (GPU 가 겹치지 않음 · 개발 자료 표지).
- DFT 쪽 답 대기: GPU 판 · 세 장 묶기 · CPU 60 대비 속도 (`prompt_dft.md`).

---

## 8. 그 뒤 확인 (1저자 12-02 · 덧붙임 인계 채팅 · 서브 세션이 적음)

| 항목 | 값 · 지위 |
|---|---|
| GPU 없이 낸 잡 | GPU 노드에서도 돈다 (기술적으로 됨) — ~~관리자 허락 전에는 쓰지 않는다~~ → ✅ 12-02 관리자 답 = 됨 (§10 ①) · 쓰기 = CPU 일은 cpu-60 먼저 · 1저자 승인 뒤 (§9 Q4) |
| GPU 노드의 LIGGGHTS | GPU 노드에도 `lmp_mpi` · `mpirun` 이 보인다 (홈 공유) |
| CPU 모델 | Xeon Gold 5218R · 2 소켓 (§2 '안 본 것' 의 CPU 모델 = 이것으로 닫힘) |
| 'CPU 80' (노드) | 하이퍼스레드 수 · 물리 코어 40 |
| 한도 CPU 60 | 물리 코어 30 쯤 [추정] |
| FP64 어림 | CPU 60 ≈ 0.6–1.2 TFLOPS [추정] ≈ RTX 3090 1–2 장 (한 장 실측 0.55 TFLOPS · §4) |

- §2 의 '안 본 것' 가운데 노드 사이 연결 속도 · 모듈 목록 15 줄 뒤 = 그대로 미확인.

## 9. 열린 결정 · 조건부 절차 (1저자 12-02 · §7 에 덧붙임)

| Q | 무엇 | 권고 (1저자 12-02 인계 그대로) |
|---|---|---|
| Q1 | 쓰임새 | ① Rint ② 판정 밖 런 (부록 팔 등) ② 수영 3D MPM · R 남은 점은 kgy 그대로 |
| Q2 | 맡을 곳 | 등록 개정 · 기록 = Claude 세션 (지금 서브 세션) · 제출 블록 = Rint 는 Codex 실무 · 수영은 agy 실무 · 제출 · 회수 = 1저자 |
| Q3 | 수영 3D 를 R 끝나기 전에 ibb 에서 시작할지 (1저자 11-10 = 3D 는 R 뒤) | 예 (GPU 가 겹치지 않음 · 개발 자료 표지) |
| Q4 | GPU 노드에서 CPU 만 쓰는 잡 | ✅ **닫힘 (12-02 관리자 답 = 됨 · §10 ①)** — 카드 한 장 몫 20 스레드 (최대 60) · 그동안 다른 사람 GPU 잡이 기다릴 수 있다 → CPU 일은 cpu-60 먼저 · GPU 노드 CPU 전용 잡 = 1저자 승인 뒤 |

- **부록 팔을 ibb 에서 하기로 하면** (Q1 ① 의 조건부 순서): 등록 개정 (기계 목록에 ibb · 결과 0 건) → kgy 판 (python 3.8.10 · numpy 1.24.4 · scipy 1.10.1 · cupy = kgy 기록 판) 을 맞춘 venv 를 ibb 에 **따로** → kgy↔ibb 같은 결과 대조 1 단위 → 1저자 GO.  일반 `~/gpu-venv` (Python 3.10 · numpy 1.26.4) 는 판이 달라 쓰지 않는다.
- **DFT 쪽 답** (→ ✅ 12-02 공유 = §11 · 3 장 · CPU 60 비교 = DFT 쪽 시험 예정) — 1저자가 DFT 쪽에 보낸 질문 다섯 (ZIP `prompt_dft.md`): ① DFT 코드 GPU 판 (직접 빌드 · singularity) ② 한 계산에 세 장 묶기 (한 노드 · 두 노드) ③ 3090 한 장 · 세 장 · CPU 60 비교 블록 ④ 묶기 대신 다른 계산 셋 동시 ⑤ 01-02 안 DFT 일 목록 · GPU 시간 어림 → 답이 오면 반입 · 이 문서에 기록.
- agy 실무 · Codex DEM 실무 = 같은 자원 알림을 받았다 (1저자 12-02 · ZIP `prompt_agy_codex.md` · 제안만 · 제출 = 1저자).
- 지킬 것 = §6 그대로 · 봉인 Rint ② R = kgy 만 · Rint σ · R_j 는 ibb 에서도 열지 않는다.

## 10. 관리자 답 (12-02 · 1저자 전달 · 요지만 · 기관 · 담당자 이름은 적지 않는다)

| # | 물음 | 답 | 우리 규칙 |
|---|---|---|---|
| ① | GPU 노드에서 CPU 만 쓰는 잡 | 됨 · 카드 한 장 몫 20 스레드 (최대 60) · 그동안 다른 사람 GPU 잡이 기다릴 수 있음 | CPU 일은 cpu-60 먼저 · GPU 노드 CPU 전용 = 1저자 승인 뒤 (§9 Q4 닫힘) |
| ② | GPU 노드 CPU 60 + cpu-60 노드 잡을 따로 동시에 | 문제없음 | §2 의 '두 qos 를 따로 센다' 와 같음 |
| ③ | 잡 시간 | 연속 최대 7 일 (sinfo 의 14 일 아님) · 붐비면 사용자끼리 일정 조정 · 지금 3090 이용률 낮음 | `--time` 최대 `7-00:00:00` (§5) |
| ④ | 노드 사이 연결 · 여러 장 묶기 | 고속망 연결 · RTX 3090 최대 4 장을 묶어 한 계산 가능 (우리 한도 3) | §5 (우리 코드 = 한 장용) 그대로 · DFT 쪽 답 대기 (§9) |

## 11. DFT 쪽 공유 (12-02 · ibb 실측 · 1저자 전달 · 요지 · 주소 · 포트 · 계정 · 노드 이름은 적지 않는다)

**클러스터 구성 (DFT 쪽 Phase 0 실측)**
- rtx3090 파티션: 노드 2 · 노드마다 RTX 3090 24 GB × 4 · CPU 80 스레드 · 메모리 515 GB (§2 와 같음).
- cpu 파티션: 노드 4 · 노드마다 CPU 152 · 500 GB — GPU 노드와 다른 기계.
- a100 (1 노드 · A100 × 8) · h100 (1 노드 · H100 × 1) 파티션도 있음 — 우리 qos 밖.
- qos: rtx3090-3 (GPU 3 · CPU 60) + cpu-60 (CPU 60) · 두 한도를 따로 센다 · qos 표에 rtx3090-1 … -8 이 있음 (관리자: 한 계산에 3090 최대 4 장 묶기 · 우리 한도 동시 3 장 · §10 ④).
- 파티션 시간 상한은 14 일로 보이나 관리자 방침 = 연속 최대 7 일 → `--time` 7 일 이하 (§10 ③).
- 홈 = Lustre (o2ib = InfiniBand) → GPU 노드 사이 고속망도 InfiniBand 일 가능성이 큼 [추정 · 잡 안에서 `/sys/class/infiniband` 로 확인].
- 인터넷 (로그인 노드): NVIDIA HPC SDK · PyTorch cu128 색인 · GitHub · PyPI 열림 (GitLab = 301 넘김).
- 드라이버 570 (CUDA 12.8) · 모듈 cuda 11.8 / 12.0 / 12.1 · singularity 3.7.1 (§2 와 같음).

**로그인 셸 환경 주의**
- gcc 11.2 · make · python3 · git 은 7 월 conda env (`~/.conda/envs/myenv`) 것이 PATH 앞에 잡힌다 · curl · wget = anaconda3 경로 · gfortran 만 `/usr/bin`.
- 빌드 잡은 conda 경로를 빼고 시스템 gcc 를 쓴다 · myenv 는 건드리지 않는다 · 새 conda 는 `~/apps/miniforge3` 에 따로 두고 절대경로로만 쓴다.
- [미확인] §3 의 `~/gpu-venv` 바탕 python (기록 = conda base 3.10.20) 이 이 PATH 의 어느 python 인지 — venv 의 `pyvenv.cfg` `home` 줄로 확인.

**옮기기 길 (실측)**
- ibb → gabia · kgy: 망은 닿음 · 키 없음 (Permission denied).
- gabia · kgy → ibb: banner 교환 시간초과 (학교 쪽이 바깥에서 들어오는 ssh 를 막는 것으로 보임 [추정]).
- 연구실 PC (WSL) ↔ ibb = 됨 → 서버 사이 파일은 연구실 PC 를 거친다 (서버 접근 설정은 바꾸지 않는다).

**DFT 쪽 진행 (DFT 쪽 대피 가지 `claude/evac-2026-12-02` 의 ibb 설정 스크립트 · 이 가지에는 없음)**
- 끝: pseudo (109 파일 · 체크섬 일치) · UMA 체크포인트 1.1 GB · kgy pip 목록 → ibb 로 옮김 (kgy 판 = python 3.11.15 · torch 2.8.0+cu128 · fairchem 2.21.0 · ASE 3.29.0).
- 다음: 저장소 → QE 7.4.1 GPU 빌드 잡 (NVHPC 24.11 · GPU 1 장 · 3 h 이하) → uma env (kgy 판 그대로) → 보정 잡 (GPU 1 장) → 3 장 시험 (한 노드 · 두 노드) + CPU 60 시험 (GPU 노드 · cpu 노드 · 각 1.5 h 이하).
- 그 뒤: K1 열팽창 (UMA · GPU 1 장 직렬 · 몇 주) + ③ 사면체 자리 MD (GPU 1 장 · 며칠) → DFT 쪽은 평소 2 장 · 시험 때 잠깐 3 장.

**나눠 정할 것 (1저자)**
- DEM · DFT 가 같은 계정 qos (동시 3 장) 를 나눠 쓴다 · DEM 쪽이 쓰려는 장 수 · 기간을 알려 주면 DFT 쪽이 겹치지 않게 순서를 맞춘다 → §9 Q1 (쓰임새) 과 함께 정한다.

**지킬 것 (DFT 쪽과 같음)** — 서버에 직접 접속하지 않는다 (블록만 · 제출 · 회수 = 1저자) · 주소 · 포트 · 계정은 리포 · 쪽지에 쓰지 않는다 · 붙여넣는 블록 맨 앞에 `set +H` · `--time` 7 일 이하.
