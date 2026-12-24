---
title: "Zn 배터리 ORCA 를 ibb 의 CPU 노드에서 — ORCA 옮기기와 점검 잡 한 줄"
date: 2026-12-24
updated: 2026-12-24
tags: [zn-battery, Zn 배터리, orca, ibb, slurm, cpu, runbook]
status: ✅ 통과 (12-24 · 잡 437342) — ibb 의 CPU 를 2 단계에 쓴다 · 본 계산의 제출 줄은 따로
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

# Zn 배터리 ORCA 를 ibb 의 CPU 노드에서

사용자 12-24 *'위 셋 + ibb CPU 40칸 … 이걸로하자'* → Zn 2 단계는 hit2 · gabia · kgy 와 ibb CPU 노드에서 나눠 돌려요. ibb 에는 ORCA 와 OpenMPI 가 없어서, 옮기는 것부터 짧은 점검까지 한 줄로 만들었어요.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 계획 `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` · 결정 `D-2026-12-24-zn-binder-cluster-amend1`.

## 결과 — 통과 (12-24 · 잡 437342)

사용자가 붙인 화면에서 옮겼어요. 결과 폴더는 ibb 의 `~/work/runs/zn_ibb_check_1224_175800` 에 있어요. <!-- lint-skip-path -->

| 본 것 | 나온 값 | 기준 (돌리기 전) |
|---|---|---|
| hit2 와의 에너지 차 (여섯 잡 가운데 가장 큰 것) | 1.3 × 10⁻⁷ Eh | 물 · I₂ 1 × 10⁻⁶ · Zn(H₂O)₆ 1 × 10⁻⁵ Eh |
| Zn(H₂O)₆ 이완 바퀴 | 45 (hit2 42) | — |
| Zn(H₂O)₆ 시간 | 10 랭크로 10.0 분 (hit2 7 랭크 11.0 분) | — |

- **칸 스물 (10 랭크) 짜리 잡 하나가 hit2 한 대와 비슷해요.** 미리 놓은 어림보다 느려요 — 40 칸을 hit2 두 대 반으로 봤는데 두 대예요. 그래서 2 단계 전체의 어림도 5–8 일에서 5–9 일로 고쳤어요 (계획 문서 §1).
- 옮긴 OpenMPI 는 ibb 에 없는 라이브러리 셋을 찾아서 못 썼고, conda-forge 의 같은 판 (4.1.6) 을 홈 안에 받아 썼어요. 본 계산도 이것을 써요.
- 작은 분자로 잰 빠르기예요. 큰 종의 시간은 본 계산의 첫 잡에서 다시 봐요.

## 점검이 하는 일

- **ORCA 6.1.1 과 OpenMPI 4.1.6 을 kgy 에서 옮겨요.** hit2 때와 같은 방법이에요. 옮긴 MPI 가 ibb 에서 안 맞으면 conda-forge 의 같은 판을 홈 안에 받아요 (sudo 없음).
- **CPU 노드에 잡 하나를 내요.** 작업 열 (칸 스물) · 메모리 40 GB · 한도 두 시간. GPU 와 다른 잡은 안 건드려요.
- **hit2 가 이미 푼 여섯 잡을 다시 풀어 맞대요.** 물 넷 · I₂ · Zn(H₂O)₆ 이에요. 기준은 돌리기 전에 정했어요: 물과 I₂ 는 1e-6 Eh, Zn(H₂O)₆ 은 1e-5 Eh (0.0003 eV) 안. 뒤의 것은 hit2 에서 마흔두 바퀴 이완한 무른 분자라 느슨하게 뒀어요.
- **속도를 재요.** Zn(H₂O)₆ 은 hit2 에서 7 랭크로 11.0 분이었어요. 이 비로 2 단계의 나누기를 정해요.
- 러너는 원래 기계 전체의 부하를 보고 남의 몫을 비켜 가요. ibb 노드에는 남의 잡이 늘 있어서 그대로는 시작하지 않아요. 그래서 Slurm 이 준 몫만 보게 하는 `tools/zn/zn_slurm.py` 를 거쳐 불러요 (러너 파일은 안 고쳤어요).

## 붙이는 한 줄 — ibb 로그인 노드

`<kgy 주소>` 자리에 `계정@주소` 를 넣어요 (저장소에는 적지 않아요). kgy 비밀번호를 한 번 물어요. 처음 붙는 곳이라 `yes` 를 치라고 할 수도 있어요. 옮기는 동안 점이 찍혀요 (하나 = 100 MB).

```bash
set +H; A=$HOME/apps; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/zn_ibb_check.sh; mkdir -p $A; { [ -x $A/orca-6.1.1/orca ] || ( set -o pipefail; T=$A/.zn_copy; rm -rf $T; mkdir $T && ssh <kgy 주소> 'cd ~/apps && tar -cf - orca-6.1.1 openmpi-4.1.6' | tar -C $T --checkpoint=10000 --checkpoint-action=dot -xf - && mv $T/* $A/ && rmdir $T && echo && echo "✅ ORCA 옮김" ); } && git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn_ibb_check.sh > $F && echo "c984d374ccc824b89faa02b67f6f2a8641bc87a0ee1b7dd4d2942c91dcd44f52  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 잡은 건드리지 않았다)"
```

- 끝에 `✅ 냈다 — 점검 잡 …` 과 watch 줄이 나와요. 그 watch 줄을 붙이면 단계 표 · 지금 계산 · 판정이 한 화면에 보여요 (`tools/zn/watch_zn_ibb_check.sh`).
- 다시 붙여도 안전해요. ORCA 는 또 옮기지 않고, 점검 잡이 큐에 있으면 내지 않아요.
- 잡이 끝나면 `✅ 점검 통과` 와 속도 줄이 나와요. 그 화면을 보내 주시면 본 계산의 나누기를 정할게요.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `Permission denied` · `Connection timed out` 뒤에 `⛔ 여기까지` | kgy 에 못 붙었어요. 주소 · 비밀번호를 보고 다시 붙여요. ibb 에서 kgy 로 나가는 길이 막혀 있으면 lab 을 거쳐 옮기는 줄을 따로 드릴게요 |
| `점검 잡 (zncheck) 이 이미 큐에 있다` | 벌써 냈어요. watch 줄로 봐요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `ORCA 와 맞는 MPI 를 못 찾았다` | 두 MPI 가 다 안 맞아요. 바로 위의 '안 쓴다' 줄이 까닭이에요 |
| `sbatch 가 거절했다` | 바로 위 줄이 Slurm 의 까닭이에요 |

## 못 하는 것

- 큰 분자 (원자 45 개 안팎) 의 속도와 메모리는 이 점검으로 몰라요. 본 계산의 첫 잡에서 재요.
- 자리가 언제 나는지는 Slurm 이 정해요. 12-24 낮에는 CPU 노드 넷에 빈 칸이 84 · 118 · 4 · 15 개였어요.
- 시험은 가짜 ibb (가짜 Slurm · ORCA · ssh) 에서만 했어요 (`tools/zn/test_zn_ibb_check.py`).
