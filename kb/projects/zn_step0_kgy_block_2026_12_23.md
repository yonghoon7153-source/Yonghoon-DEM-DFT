---
title: "Zn 배터리 1일차 이어서 — hit2 에서 세운 ORCA 점검을 kgy 의 CPU 에서 이어 돌리기"
date: 2026-12-23
updated: 2026-12-23
tags: [zn, orca, kgy, runbook]
status: ⛔ 쓰지 않는다 — kgy 의 옛 git 으로는 파일을 못 받는다 (12-23 실제로 붙여 봄 · 계산은 시작 안 함) · hit2 에서 잇는다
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

# Zn 배터리 1일차 이어서 — kgy 의 CPU 에서

> ⏸ **지금은 붙이지 않아요.** 이 줄을 만든 직후 hit2 가 돌아와서 (사용자 12-23 *'hit2 복귀됐는데 그냥 hit2에서 진행할까?'*) hit2 에서 이어 돌려요 (`kb/projects/zn_step0_hit2_block_2026_12_23.md` '세운 뒤 이어 돌리기'). 두 기계에서 같이 돌리지 않아요.
>
> ⛔ **예비로도 쓸 수 없어요 (12-23 저녁 확인).** 실제로 kgy 에 붙이니 파일을 하나씩 받다가 `Too many open files` 로 멈췄어요. 계산 폴더를 만들기 전이라 계산은 시작하지 않았어요. 까닭은 kgy 의 옛 git 이에요: 파일 내용을 빼고 받은 사본에서 `read-tree` 를 하면 옛 git 은 저장소의 파일을 전부 하나씩 받아요 (git 2.25.1 로 여기서 재현 · 새 git 은 안 그래요). `git archive` 도 같아요. 가짜 환경 시험은 새 git 으로 돌아서 못 잡았어요. kgy 에서 꼭 돌려야 하면 이미 있는 온전한 사본 (`~/lldvar`) 을 쓰는 줄로 새로 만들어요.

hit2 를 잠시 꺼야 해서 (사용자 12-23 19:04) 거기서 돌던 첫 점검을 세우고 결과를 올렸어요. 남은 잡은 kgy 에서 이어 돌려요 (사용자 *'kgy 끝나서 kgy에서 해도 될듯 이어서'*).

- **CPU 만 써요.** ORCA 는 CPU 프로그램이에요. 러너가 GPU 를 가리고, 물리 코어 둘과 남이 쓰는 몫을 비켜 둬요. kgy 는 물리 코어가 여덟이라 많아야 여섯을 써요.
- **같은 ORCA 예요.** hit2 의 ORCA 6.1.1 과 OpenMPI 4.1.6 은 kgy 의 것을 옮긴 거라 옮길 것이 없어요.
- **끝난 잡은 다시 안 돌아요.** 저장소에 올린 hit2 결과 (`db/raw/zn_binder_cluster_2026_12_23/hit2_1223_190905`) 로 계산 폴더를 만들고, 꺼진 잡 하나 (`zn_w5_pr_mono2_b3g_smd`) 부터 여섯 개를 돌려요.
- 규칙 · 기준 · 입력은 그대로예요 (카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` · 결정 `D-2026-12-23-zn-binder-cluster`).

## 붙이는 한 줄 — kgy

```bash
set +H; W=$HOME/work/zn_day1_repo; B=claude/friendly-meitner-lldvar; mkdir -p $HOME/work && { [ -d $W/.git ] || git clone -q --depth 1 --filter=blob:none --no-checkout --single-branch -b $B https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT $W; } && git -C $W fetch -q --depth 1 origin $B && git -C $W show FETCH_HEAD:tools/zn/start_zn_kgy.sh > $W/.git/start_zn_kgy.sh && echo "8b48716e31cfd1469b87e1fc69ceb5bb70c96c8b297408c6778c6d0495cea094  $W/.git/start_zn_kgy.sh" | sha256sum -c --quiet - && bash $W/.git/start_zn_kgy.sh || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (다른 프로그램은 건드리지 않았다)"
```

다시 붙여도 안전해요. 계산 폴더가 이미 있으면 그대로 이어 가고, 끝난 잡은 다시 안 돌아요.

## watch — 한 줄

```bash
watch -n 30 'bash $HOME/work/zn_day1_repo/tools/zn/watch_zn_gabia.sh $HOME/work/runs/zn_binder_cluster_2026_12_23'
```

## 일부러 세울 때 — 한 줄

```bash
set +H; R=$HOME/work/runs/zn_binder_cluster_2026_12_23; tmux kill-session -t =zn_day1; for i in $(seq 40); do [ -e $R/.lock ] || break; sleep 1; done; tail -n 2 $R/runner.log; [ ! -e $R/.lock ] && [ -e $R/STOPPED.txt ] && echo "✅ 멈췄다 — 끝난 잡은 그대로 있다" || echo "⛔ 아직 남은 것이 있다 — 화면을 붙여 주세요"
```

## 멈췄을 때 — 화면 글 → 할 일

| 화면 글 | 뜻 | 할 일 |
|---|---|---|
| `tmux zn_day1 가 이미 있다` | 이미 돌고 있어요 | 그대로 두고 watch |
| `ORCA 가 없다` | kgy 의 ORCA 자리가 달라졌어요 | 화면을 붙여 주세요 |
| `hit2 결과를 못 가져왔다` | 저장소의 결과가 지문과 달라요 | 화면을 붙여 주세요 · 아무것도 시작 안 했어요 |
| `기계가 바쁘다` | 다른 CPU 잡이 돌고 있어요 · 아무것도 시작 안 했어요 | 한가할 때 다시 붙여요 |
| `멈춘 잡    i2_r2_smd18` | hit2 에서도 그랬던 I₂ 점검이에요 · 뒤 단계를 안 막아요 | 할 일 없음 |

나머지 화면 글은 hit2 문서와 같아요 (`kb/projects/zn_step0_hit2_block_2026_12_23.md`).

## 시험 기록

- `python3 tools/zn/test_start_zn_kgy.py` — 27/27 (진짜 hit2 결과 · 가짜 ORCA · 가짜 집 · 진짜 tmux). 끝난 열다섯을 다시 안 돌리고 남은 여섯만 차례대로 도는지, 저장소 결과나 도구가 바뀌면 시작하지 않는지, 도는 중에 또 붙이면 도구도 안 건드리고 물러나는지, 세우고 다시 붙이면 이어 도는지 봤어요.
- 시작 스크립트의 검사 여덟을 하나씩 꺼 보면 시험이 다 빨강이 돼요 (`--mutate`).
- `python3 tools/zn/zn_seed.py --selftest` — 14/14 (파이썬 3.10 – 3.14).
- 못 본 것: 진짜 kgy 의 셸 · MPI · 속도. 여기서는 접속하지 않아요.
