---
title: "Zn 배터리 2 단계 둘째 묶음 — ibb 제출 줄 · watch · 올리는 줄"
date: 2026-12-24
updated: 2026-12-27
tags: [zn-battery, Zn 배터리, orca, ibb, slurm, cpu, runbook]
status: ⏸ 쓰지 않는다 — 12-27 에 gabia · kgy 로 옮겼다 (사용자 자리에서 ibb 에 들어갈 수 없다) · 한 번도 내지 않았다 (12-27 11:03 큐 화면)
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

# Zn 배터리 2 단계 둘째 묶음 — ibb 제출 줄

> ⏸ **이 문서의 제출 줄은 붙이지 않아요.** 사용자 12-27 *'ibb는 지금 내 자리 ip가 바뀌어서 접속이 안돼 … 우선 kgy gabia에서 진행하자'*. 열 종은 `kb/projects/zn_step2b_own_machines_2026_12_27.md` 의 줄로 우리 기계에서 돌아요. 여기 줄을 붙이면 같은 계산이 두 번 돌아요 — 스크립트는 이것을 못 막아요 (비준된 개정 2 가 아직 살아 있어요).

사용자 12-24 *'ibb 먼저 시작'* (카드 개정 2 · `D-2026-12-24-zn-binder-cluster-amend2`). 첫 묶음 (줄여도 되는지 확인하는 여덟 종) 의 답을 기다리지 않고 남은 열 종을 ibb CPU 에서 먼저 돌려요. **값은 첫 묶음을 읽은 뒤에만 읽어요.** 확인에 걸리면 카드가 정한 계산을 더 얹어요 — 돌린 것을 버리지 않아요.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 계획 `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` · 첫 묶음 `kb/projects/zn_step2_start_lines_2026_12_24.md` · ibb 점검 `kb/projects/zn_step2_ibb_check_2026_12_24.md`.

| 잡 | 종 | 어림 (시간) |
|---|---|---|
| zn2b_a | zn_paa2r_m · zn_paa3rr_h — 아연에 붙은 토막 둘 | 22 – 40 (넓게는 13 – 75) |
| zn2b_b | paa2r_h · paa2r_m · paa3rr_h · zn_paa2r_h — 바인더 토막 셋과 아연에 붙은 토막 하나 | 20 – 37 (넓게는 14 – 64) |
| zn2b_c | i3_paa2r_m · i3_paa3rr_h — 요오드 (I₃⁻) 가 붙은 토막 둘 · a 가 끝난 뒤 | 15 – 28 (넓게는 10 – 50) |
| zn2b_d | i3_paa2r_h · i3_paa3rr_m — 요오드 (I₃⁻) 가 붙은 토막 둘 · b 가 끝난 뒤 | 15 – 27 (넓게는 10 – 49) |

- 잡마다 작업 열 (Slurm 칸 스물) · 메모리 40 GB 예요. 둘이 같이 돌면 칸 마흔이고 DEM 몫 스물이 남아요. 한 번에 도는 잡은 둘을 넘지 않아요. 넷을 다 돌리는 데는 37 – 68 시간 (넓게는 24 – 125) 으로 어림해요.
- 어림은 `tools/zn/zn_cost.py` 의 것이고 세 배쯤 틀릴 수 있어요. 12-24 점검에서 잡 하나의 속도가 hit2 한 대와 비슷했어요.
- 요오드가 붙은 두 잡 (c · d) 은 12-25 에 더했어요. 12-24 밤에 드린 줄로 a · b 를 이미 냈으면 새 줄은 그 둘을 건드리지 않고 c · d 만 내요. 아직 안 냈으면 새 줄 하나로 넷을 다 내요. c · d 는 앞 잡이 끝난 뒤에 저절로 시작해요.

## 제출하는 줄

7 일 한도에 걸렸거나 꺼진 뒤 이어 돌릴 때도 **같은 줄**이에요. 큐에 있는 잡은 또 내지 않고, 끝난 계산은 다시 안 돌아요.

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/zn2_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2_ibb.sh > $F && echo "1e1c6cfceea855ac66b6c48c14ff38bb483a99de6bd60605cedb6e1025d60cc6  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 잡은 건드리지 않았다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/runs/zn2b_2026_12_24/watch.sh'
```

## 올리는 줄

잡 하나가 끝날 때마다 붙여도 되고 다 끝난 뒤 한 번에 붙여도 돼요. 큐에 있는 잡은 건너뛰어요. 잡마다 GitHub 아이디와 토큰을 물어요.

```bash
bash $HOME/work/zn2_ibb.sh upload
```

- 출력 · 구조 · 영수증만 골라 이름과 폴더를 가린 뒤 `db/raw/<세트>/ibb<잡>_<시각>` 에 올려요 (a · b = `zn_step2b_2026_12_24` · c · d = `zn_step2c_2026_12_25`). 계산 노드의 이름도 가려요. 결과 글은 화면에 안 찍어요.
- 다시 붙여도 안전해요 — 같은 내용이 이미 있으면 올리지 않아요.

## 거두는 줄

자리를 비워야 할 때만 써요. 돌던 계산 하나씩은 버려지고 끝난 계산은 남아요.

```bash
bash $HOME/work/zn2_ibb.sh stop
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `이미 큐에 있다` | 벌써 냈어요. 보는 줄을 붙여요 |
| `시간 한도에 걸려 시작하지 않는다` | 7 일을 안 받는 거예요. 화면을 보내 주세요 — 한도를 줄인 줄을 드려요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `다시 붙이지 말고` | 잡이 들어갔는지 모르는 상태예요. 화면을 보내 주세요 |
| `큐에 없다 (끝났거나 꺼졌다)` | 러너 줄이 `끝` 이면 올리는 줄을, `멈춤` 이나 `사라짐` 이면 제출하는 줄을 다시 붙여요 |

러너 줄이 `멈춤` 이고 까닭이 메모리 · 통신처럼 기계 탓이면 제출하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요.

## 올린 뒤 읽기 (이 저장소에서 · 첫 묶음의 판독을 커밋한 뒤에만)

```
python3 tools/zn/zn_collect.py --unpack db/raw/<세트>/<런> --to <새 폴더>          (잡마다)
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2b_2026_12_24 --work <푼 a> <푼 b> [--json <파일>]
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2c_2026_12_25 --work <푼 c> <푼 d> [--json <파일>]
```

## 못 하는 것

- 잡이 언제 시작하는지는 Slurm 이 정해요. 7 일은 계정 한도에 맞췄어요 (파티션 한도는 14 일 · 12-15 화면). CPU 파티션에 7 일짜리를 내는 것은 처음이라, 걸리면 제출 화면이 ⚠ 로 알려요.
- 꺼진 계산을 중간에서 잇지 않아요. 그 하나 (길면 두세 시간) 만 처음부터 다시 돌아요.
- 마흔 원자 남짓한 분자의 속도는 이 잡이 처음 재요. 12-24 점검은 열아홉 원자까지였어요.
- 시험은 가짜 클러스터 (진짜 git · 가짜 Slurm · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2_ibb.py`).
