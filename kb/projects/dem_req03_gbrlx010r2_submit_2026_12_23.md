---
title: "DEM 03 2 단계 gbrlx010r2 — 010 을 멈춘 구조에서 한 번 더 잇는 잡 · 110 뒤에 걸기 · 2026-12-23"
date: 2026-12-23
updated: 2026-12-23
tags: [dem, w_ad, grain-boundary, ibb, block]
status: 붙일 수 있는 판 — 가짜 HOME 시험 70/70 · 변이 49/49 · 이어받기는 진짜 QE 7.4 작은 모형으로 확인 · ✅ 제출됨 = 잡 436627 (110 뒤 대기 · 12-23) · 설정 비준됨 (사용자 12-23 '권고대로')
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: multi-source-primary
---

# DEM 03 2 단계 gbrlx010r2 — 010 을 멈춘 구조에서 한 번 더 잇기

허브 `kb/projects/dem_request03_lpscl_gb_2026_12_07.md` · 결정 `D-2026-12-23-dem-req03-gbrlx010-rerun-r1-amend3-second-continuation` (**active** — 사용자 12-23 *'권고대로'*).
사용자 12-23: *'110 기존꺼 이어서 할 수 있게 처리해놔'* · *'010은 그럼 dependency로 걸어놔줘'* · *'그리고 time limit 걸지마 우리 잘 모르니까 ㅇㅇ'*.

✅ **제출됨 (12-23 · 사용자 화면 14:08:39)** — 잡 **436627** · `PD (Dependency)` · 앞 잡 436457 (110). 다시 붙이지 않는다. `squeue` 의 NODES 2 는 기다리는 잡에 Slurm 이 적는 어림이다 (`scontrol show job 436627 | grep -o 'NumNodes=[^ ]*'` 이 `1-1` 이나 `1` 이면 한 노드).

## 1. 붙일 줄 (ibb 로그인 노드 · 한 번)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; S=$HOME/work/submit_gbrlx010r2.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/wad/submit_gbrlx010r2_ibb.sh > $S && echo "406573c5ac3e7663ee3cb83e8e7f5c8dfba1bc3d2fbf0d88cd36a159560a277c  $S" | sha256sum -c --quiet - || { echo "⛔ 제출 스크립트를 못 받았거나 지문이 다르다 — 내지 않았다"; false; } && ACCT="${ACCT:-}" bash $S
```

- 하는 일: 큐 · 한도 확인 → 필요한 파일 다섯만 받기 (`~/work/gbrlx010r2_tools`) → 지문 → gbrlx010r1 폴더에서 새 입력 (`~/work/ibb_jobs/input_gbrlx010r2`) 과 이어받기 자리 (`~/work/ibb_jobs/state_gbrlx010r2`) 만들기 → `sbatch`.
- 앞 잡: 큐에 있는 `gbrlx110*` 이 끝나면 (성공이든 실패든) 시작한다 (`--dependency=afterany`). 110 이 큐에 없으면 기다리지 않고 낸다.
- 시간 한도 · 메모리: 처음에는 파티션 최대 (14 일) 로 냈다. 그런데 우리 계정은 잡 하나가 7 일까지라 그대로면 시작하지 않는다 (DEM 세션 12-23 · 1저자 확인). 그래서 사용자가 12-23 저녁에 **7 일 · 64 GB** 로 바꿨다 (`TimeLimit=7-00:00:00` · `MinMemoryNode=64G` · `Dependency=afterany:436457` 확인). 이 잡은 하루 안팎이라 7 일이면 넉넉하고, 같은 크기의 지난 잡이 실제로 쓴 메모리는 10.8 GB 였다.
- 3 장 · CPU 12 · 실행기는 r1 과 같은 판 (`a2c302fdae8c3c43…`). r1 폴더와 110 이 쓰는 `~/work/wt_gbsep` 는 건드리지 않는다.
- 다시 붙여도 된다: 이미 큐에 있거나 돈 폴더가 있으면 내지 않고, 만들어 둔 입력 · 자리는 다시 확인만 한다. 다만 'sbatch 응답이 이상하다' 가 나오면 다시 붙이지 않고 화면을 보낸다.

끝나면 `✅ 걸어 뒀다 (gbrlx010r2 = 잡 …)` 와 감시 줄이 나온다:

```bash
watch -n 30 'squeue -u "$USER"; KIND="입계 이완" VERDICT=gates bash $HOME/work/gbrlx010r2_tools/tools/electronic/watch_qe_chain_ibb.sh <JOBID>'
```

## 2. r1 과 다른 것 (입력 여섯 줄 + 좌표)

| 줄 | r1 | r2 | 까닭 |
|---|---|---|---|
| `upscale` | (기본 100) | 1.0d0 | QE 가 걸음마다 SCF 기준을 스스로 조인다 (바닥 1e-10 Ry). r1 의 49 번째 SCF 는 카드 기준 1e-8 을 ≈ 100–130 반복에 지났지만 조여진 기준에 300 반복 안에 못 닿았다 → 기준을 카드 값에 묶는다 |
| `mixing_beta` | 0.1 | 0.2 | 카드 원래 값. 0.2 로 돈 402147 은 SCF 79 개가 다 풀렸다 (0.1 이 더 느렸다) |
| `electron_maxstep` | 300 | 500 | 여유 |
| `restart_mode` | (없음) | 'restart' | r1 이 남긴 BFGS 이력 · 전하밀도를 읽는다 |
| `prefix` · `outdir` | r1 이름 | r2 이름 · `../state_gbrlx010r2` | 자리 분리 |
| 좌표 | r1 시작 | r1 의 마지막 ATOMIC_POSITIONS (멈춘 49 번째 구조) | verified-carry |

셀 · 원자 · k · 컷오프 · `conv_thr` 1e-8 · 힘 · 에너지 문턱 · dipfield · smearing · PP 는 그대로다. 이어받는 파일은 셋 (구조 XML · 전하밀도 · `.bfgs`) 이고, `.bfgs` 는 세는 수 두 줄만 바꾼다 (SCF 48 → 0 · 스텝 48 → 1 · 마지막 스텝이 물린 꼴이면 47 → 1). 파동함수 · 섞기 이력은 안 옮긴다.

## 3. 확인한 것 (12-23 · 클라우드 · 검사용)

1. **진짜 QE 7.4 로 작은 모형** (Li₄S₂ 6 원자 · 같은 종류의 입력 줄 — dipfield · USPP · local-TF · `disk_io low`): SCF 상한을 21 로 낮춰 r1 과 같은 꼴로 멈추게 한 뒤 (SCF 4 개 수렴 · 5 번째 미수렴) 우리 도구로 이어받기 자리를 만들고 다시 돌렸다.
   - 멈췄던 SCF 가 2 반복에 풀렸다. 같은 구조를 처음부터 1e-11 로 푼 값과 총에너지 1e-8 Ry · 힘 6e-6 Ry/Bohr 안에서 같다.
   - 힘 오차가 이어지는 모양 (3.6 → 5.4 → 7.7 → 9.6 → 9.9 → 6.8 → 4.0 → 2.4 ×1e-2) 이 끊지 않고 돈 대조 계산의 5–12 번째와 같다 → BFGS 이력이 실제로 이어진다.
   - 스텝마다 `new conv_thr = 1e-8` (대조 계산은 1.6e-9 까지 조여졌다).
   - 출력 번호가 1 부터 하나씩 오르고, 실행기의 완료 검사 (`ok_out`) · 판독기의 `r1_check` · 감시 화면이 이 출력을 받아들인다. 번호를 일부러 어긋나게 하면 둘 다 거부한다.
   - ⚠ QE 는 7.4 (CPU · gfortran) 이고 ibb 는 7.4.1 (GPU · nvfortran) 이다. 두 판의 관련 원본 (재시작 · 밀도 읽기 · BFGS) 은 대조했고, `.bfgs` 줄바꿈 차이는 도구 시험에 넣었다.
2. **도구** `tools/wad/gb_relax_rerun2.py --selftest` — 69 개 (Python 3.6 · 지금 판).
3. **제출 스크립트** `tools/wad/test_submit_gbrlx010r2.sh` — 가짜 HOME (진짜 r1 봉인 입력 · 156 원자 · 48 스텝 꼴의 가짜 출력) 에서 70/70: 양성 · 음성 · 이 문서의 붙일 줄 그대로 · 실제 실행기 종단. `--mutate` 로 검사를 하나씩 끄면 49/49 빨강. 시험틀을 같이 쓰는 r1 · v2 블록 시험도 다시 돌려 95/95 · 168/168.

## 4. 못 하는 것 · 남은 일

- 이어 돌려도 끝까지 풀린다는 보장은 없다. 또 막히면 010 은 '값 없음' 으로 닫는다 (결정 ①).
- 110 이 메모리로 멈추면 010r2 가 바로 시작한다. 110 을 다시 돌리는 길 (S 종을 둘로 나누기) 은 따로 정한다.
- ✅ **판독기 (`gb_rigid_separation.py`) 가 이 폴더를 읽는다 (12-23)** — 저장소의 r1 회수본에서 입력 · manifest · R0 · 봉인 · PP 목록 · `STATE.txt` 를 다시 만들어 글자까지 같을 때만 받고, 출력이 r1 의 구조 · 전하밀도 · BFGS 이력에서 이어진 꼴인지도 본다. 회수할 때 `~/work/ibb_jobs/state_gbrlx010r2/STATE.txt` 를 회수 폴더에 같이 담아야 한다 (없으면 거부).
- ⏭ 회수 블록에 `gbrlx010r2` 를 더하는 일이 남았다 (위 `STATE.txt` 담기 · 봉인 입력 대조).
- 010r1 회수본 (`f1ceedc5d`) 에서 `gb_relax_rerun2.py input` 으로 다시 만든 입력의 sha256 = `3640e3a6ac9bc967…` — 010r2 를 회수하면 ibb 의 봉인 입력과 글자까지 같은지 이 지문으로 본다.
- 대기하는 동안 이어받기 자리를 지우거나 바꾸면 안 된다 (`~/work/ibb_jobs/state_gbrlx010r2` · `~/work/ibb_jobs/gbrlx010r1_433743`).
