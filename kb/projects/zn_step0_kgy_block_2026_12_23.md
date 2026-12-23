---
title: "Zn 배터리 ORCA 를 kgy 의 CPU 에서 — 점검 한 줄 · 이어 돌리는 한 줄"
date: 2026-12-23
updated: 2026-12-23
tags: [zn, orca, kgy, runbook]
status: 점검 줄은 언제든 붙여도 된다 (검사용 · ≈ 2 분) · 이어 돌리는 줄은 예비 (hit2 가 도는 동안 안 붙인다)
kind: runbook
system: Zn 배터리 (MOF-808 · PAA 바인더)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# Zn 배터리 ORCA 를 kgy 의 CPU 에서

> **지금 계산은 hit2 에서 돌아요** (12-23 19:41 부터 · `kb/projects/zn_step0_hit2_block_2026_12_23.md`). 이 문서는 kgy 를 쓸 수 있게 고쳐 둔 거예요 (사용자 12-23 *'kgy 지금 비워있으니까 뭐 옮기거나 하는건 아니더라도 문제해결해놓자'*). 계산을 옮기지 않아요.

## 무엇이 문제였고 어떻게 고쳤나

- 12-23 저녁에 붙인 첫 줄은 파일을 하나씩 받다가 `Too many open files` 로 멈췄어요. 계산은 시작하지 않았어요.
- 까닭은 kgy 의 옛 git 이에요. 그 줄은 저장소를 '파일 내용을 빼고' 받았는데, 옛 git (2.25.1 로 여기서 재현) 은 그런 사본에서 `read-tree` 를 하면 저장소의 파일을 전부 하나씩 받아요. 새 git 은 안 그래요. 가짜 환경 시험이 새 git 으로 돌아서 못 잡았어요.
- 이제 kgy 에 이미 있는 온전한 사본 (`~/lldvar`) 에서 계산용 사본을 만들어요. 큰 파일을 다시 받지 않고, 만들다 만 옛 사본은 옆으로 옮겨 둬요 (지워도 돼요).
- `~/lldvar` 에서는 새 판을 받아 오기만 해요. 작업 폴더의 파일은 안 바꿔요.
- 12-23 20:38 에 진짜 kgy 에서 처음 붙였어요. git 은 2.25.1 이 맞았고, 사본 만들기 · 지문 · 비준 확인까지 다 됐어요. 그때 다른 CPU 일이 돌고 있어서 (부하 3.4) 남는 코어가 셋뿐이라 점검 계산은 시작하지 않았어요. 점검은 코어 둘이면 되도록 고쳤어요.

## 점검 결과 — ✅ 통과 (12-23 20:49 – 20:50 · 진짜 kgy)

| 잡 | hit2 와의 에너지 차이 (Eh) | kgy (4 랭크) | hit2 (4 랭크) |
|---|---|---|---|
| `h2o_r2_gas` | 0 | 8 초 | 12 초 |
| `h2o_r2_smd` | 0 | 8 초 | 11 초 |
| `h2o_b3g_smd` | −1.4 × 10⁻⁹ | 8 초 | 13 초 |
| `h2o_r2_cpcm` | 0 | 8 초 | 12 초 |
| `i2_r2_smd18` | +1.0 × 10⁻¹² | 17 초 | 31 초 |

- 기준은 1 × 10⁻⁶ Eh 였고 가장 큰 차이가 1.4 × 10⁻⁹ Eh 예요. ORCA 6.1.1 과 OpenMPI 4.1.6 이 hit2 와 같은 값을 내요. **kgy 의 CPU 도 Zn 계산에 쓸 수 있어요.**
- 같은 랭크에서 kgy 가 1.4 – 1.8 배 빨라요. 남은 메모리는 49.7 GB 였어요.
- `i2_r2_smd18` 은 hit2 에서처럼 계산은 끝났고 우리 읽기 도구만 멈췄어요 (예상대로).
- 이 기계는 다른 계정도 같이 써요. 그때그때 부하가 달라서 (20:38 에 3.4 · 20:49 에 1.6) 쓸 수 있는 코어가 셋에서 다섯까지 바뀌었어요. 러너가 시작할 때 보고 정해요.
- 계산은 옮기지 않았어요. 지금 도는 것은 hit2 의 것 하나예요.

## 점검 — 한 줄 (검사용 · CPU · ≈ 2 분)

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/start_zn_kgy.sh; mkdir -p $HOME/work && git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/start_zn_kgy.sh > $F && echo "7496f4e6dac9ceebacbe82aac1afb91835a939ab67840a73ed98e505dd150353  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (다른 프로그램은 건드리지 않았다)"
```

- 저장소 사본을 만들고, 물 넷과 I₂ 를 kgy 에서 실제로 돌려서 hit2 의 에너지와 맞대요. 기준은 잡마다 1e-6 Eh (0.00003 eV) 안이에요 (돌리기 전에 정했어요).
- 끝에 `✅ kgy 점검 통과` 가 나오면 이 기계의 ORCA · MPI · 저장소 사본을 그대로 쓸 수 있어요.
- `i2_r2_smd18` 은 화면에 ⛔ 로 나와도 괜찮아요. hit2 에서도 그랬어요: 계산은 끝났고 우리 읽기 도구가 열화학 절을 못 읽는 거예요. 맞대기에서 `같다` 로 나오면 돼요.
- 다른 프로그램이 CPU 를 쓰고 있어도 남는 코어가 둘이면 돌아요 (작은 분자라 많아야 넷을 써요). 무엇이 CPU 를 쓰는지도 화면에 나와요.
- 다시 붙여도 안전해요. 점검 폴더는 붙일 때마다 새로 만들어요.

## 이어 돌리기 — 한 줄 (예비)

⛔ **hit2 가 돌고 있으면 붙이지 않아요.** 두 기계가 같은 잡을 돌아요 (스크립트는 hit2 를 못 봐요). hit2 를 세웠고 남은 잡이 있을 때만 써요.

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/start_zn_kgy.sh; mkdir -p $HOME/work && git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/start_zn_kgy.sh > $F && echo "7496f4e6dac9ceebacbe82aac1afb91835a939ab67840a73ed98e505dd150353  $F" | sha256sum -c --quiet - && RUN=1 bash $F || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (다른 프로그램은 건드리지 않았다)"
```

- 저장소에 올린 hit2 결과 (`db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905`) 로 계산 폴더를 만들고, 남은 여섯 잡을 돌려요. 끝난 잡은 다시 안 돌아요.
- 물리 코어 여덟 중 많아야 여섯을 써요. ORCA 6.1.1 과 OpenMPI 4.1.6 은 kgy 의 것이 원본이라 옮길 것이 없어요.
- 규칙 · 기준 · 입력은 그대로예요 (카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` · 결정 `D-2026-12-23-zn-binder-cluster`).
- 결과를 올리는 줄은 아직 없어요. 올리기 도구 (`tools/zn/zn_collect.py`) 가 폴더 이름을 hit2 로 적어서, 여기서 돌리게 되면 그때 고쳐요.

### watch — 한 줄

```bash
watch -n 30 'bash $HOME/work/zn_day1_repo/tools/zn/watch_zn_gabia.sh $HOME/work/runs/zn_binder_cluster_2026_12_23'
```

### 일부러 세울 때 — 한 줄

```bash
set +H; R=$HOME/work/runs/zn_binder_cluster_2026_12_23; tmux kill-session -t =zn_day1; for i in $(seq 40); do [ -e $R/.lock ] || break; sleep 1; done; tail -n 2 $R/runner.log; [ ! -e $R/.lock ] && [ -e $R/STOPPED.txt ] && echo "✅ 멈췄다 — 끝난 잡은 그대로 있다" || echo "⛔ 아직 남은 것이 있다 — 화면을 붙여 주세요"
```

## 멈췄을 때 — 화면 글 → 할 일

| 화면 글 | 뜻 | 할 일 |
|---|---|---|
| `tmux zn_day1 가 이미 있다` | 이미 돌고 있어요 | 그대로 두고 watch |
| `ORCA 가 없다` | kgy 의 ORCA 자리가 달라졌어요 | 화면을 붙여 주세요 |
| `ORCA 점검이 멈췄다` | 물 계산이 안 됐어요 | 화면을 붙여 주세요 · kgy 에서 Zn 계산을 시작하지 않아요 |
| `hit2 와 다르다` | 같은 입력인데 에너지가 달라요 | 화면을 붙여 주세요 · kgy 에서 Zn 계산을 시작하지 않아요 |
| `hit2 결과를 못 가져왔다` | 저장소의 결과가 지문과 달라요 | 화면을 붙여 주세요 · 아무것도 시작 안 했어요 |
| `기계가 바쁘다` | 다른 CPU 잡이 돌고 있어요 · 아무것도 시작 안 했어요 | 한가할 때 다시 붙여요 |

나머지 화면 글은 hit2 문서와 같아요 (`kb/projects/zn_step0_hit2_block_2026_12_23.md`).

## 시험 기록

- `python3 tools/zn/test_start_zn_kgy.py` — 49/49 (진짜 hit2 결과 · 가짜 ORCA · 가짜 집 · 진짜 tmux). 새 git (2.43) 과 옛 git (2.25.1 · 파일 열기 한도 256) 으로 따로 다 돌렸어요.
- 같은 가짜 집에서 12-23 의 첫 줄을 옛 git 으로 돌리면 kgy 에서 본 것과 같은 말 (`cannot create standard output pipe for index-pack: Too many open files`) 로 멈춰요. 시험이 그때의 실패를 되살려요.
- 시작 스크립트의 검사 스물둘을 하나씩 꺼 보면 시험이 다 빨강이 돼요 (`--mutate`).
- `python3 tools/zn/zn_seed.py --selftest` — 26/26 (파이썬 3.10 · 3.13 · 3.14). 맞대기 (`--same`) 가 에너지 · 끝난 꼴 · 없는 잡 · 못 읽은 잡을 가르는지까지 봤어요.
- 못 본 것: 진짜 kgy 의 셸 · MPI · 속도. 여기서는 접속하지 않아요 — 그래서 점검 줄이 있어요.
