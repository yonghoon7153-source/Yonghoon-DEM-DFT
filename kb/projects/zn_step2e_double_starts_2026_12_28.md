---
title: "Zn 배터리 2 단계 — 주 숫자의 종 (zn_paa3rr_m) 을 시작 수 두 배로 한 번 더 도는 줄 (hit2)"
date: 2026-12-28
updated: 2026-12-30
tags: [zn-battery, Zn 배터리, orca, hit2, cpu, runbook]
status: 걸었다 (사용자 12-28 08:58) — hit2 의 둘째 묶음이 끝나면 저절로 시작한다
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

# 주 숫자의 종을 시작 수 두 배로

첫 묶음을 읽었더니 (`db/properties/zn_step2_first_set_reading_2026_12_28.json`) `zn_paa3rr_m` 에서 따로 찾은 두 묶음의 최저가 0.068 eV 벌어졌어요. 계산 전에 정한 카드 3 절은 0.05 eV 를 넘으면 시작 수를 **한 번** 두 배로 늘리라고 해요. 그래서 묶음마다 480 → 960 으로 늘려 다시 골랐고 (`db/raw/zn_step2e_starts_2026_12_28`), 고른 45 구조를 같은 차례로 계산해요 (`db/inputs/zn_step2e_2026_12_28`).
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 지금 도는 둘째 묶음 `kb/projects/zn_step2d_both_selections_2026_12_28.md`.

- **지금 붙여도 돼요.** 둘째 묶음이 끝나기를 기다렸다가 5 분 뒤에 저절로 시작해요. 도는 것은 건드리지 않아요.
- 어림 10 – 18 시간이에요 (첫 묶음에서 이 종의 이완 하나가 53 분 · 진동 하나가 38 분이었어요). 둘째 묶음이 29 일 새벽에 끝나면 29 일 저녁쯤 끝나요.
- 기다리는 동안 저장소가 바뀌어도 붙일 때 푼 파일로 돌아요.
- hit2 를 껐다 켰으면 둘째 묶음의 줄을 먼저, 이 줄을 다음에 다시 붙여요. 끝난 잡은 다시 안 돌아요.

## 읽는 법 — 계산 전에 정했다

1. **훑기 폭** = 이 세트 안에서 두 묶음 (A · B) 의 최저 G 차. 고르는 법은 첫 묶음과 같은 카드의 고르기예요 (xTB 순위로 묶음마다 넷).
2. **값** = 첫 묶음과 이 세트에서 끝까지 간 구조를 다 합쳐 가장 낮은 G.
3. 폭이 그래도 0.05 eV 를 넘으면 더 늘리지 않고 그 폭을 값 옆에 적어요.
4. 첫 묶음과 구조가 같은 19 개는 에너지도 같아야 해요. 0.001 eV 넘게 다르면 값을 내기 전에 까닭부터 찾아요.

## 시작하는 줄

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn2e_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2e_start.sh > $F && echo "bac9e6bd74dec1098542f480175a45b43578c11945a505f5bfe88968deb0f017  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/zn2e_start.sh watch'
```

## 올리는 줄

러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요. 둘째 묶음의 올리는 줄 (`zn2d_start.sh hit2 upload`) 과는 따로예요.

```bash
bash $HOME/work/zn2e_start.sh upload
```

## 세우는 줄

```bash
bash $HOME/work/zn2e_start.sh stop
```

> ⏩ **12-30 14:20 올라왔다** (`a9b0b5676` · `db/raw/zn_step2e_2026_12_28/hit2_1230_142031` · 지문 302 다 맞음). 첫 묶음과 구조가 같은 19 개의 에너지는 모두 같다 (규칙 4). 두 묶음의 최저 차는 이번에도 0.068 eV 다 (고르는 법 둘 다) → 규칙 3 대로 더 늘리지 않고 이 폭을 값 옆에 적는다. 가장 낮은 답은 첫 묶음의 것과 같다 (차 0.0001 eV 아래) — 새로 찾은 960 개에서도 더 낮은 것은 안 나왔다.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `둘째 묶음 (tmux zn2d) 이 아직 돈다` | 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 둘째 묶음이 멈췄어요. `zn2d` 의 보는 줄 화면을 보내 주세요. 그 묶음이 이어져 끝나면 이것도 저절로 시작해요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |

## 못 하는 것

- 둘째 묶음이 멈춰 있으면 대신 고치지 않아요. 그 묶음이 끝나야 시작해요.
- 꺼진 잡을 중간에서 잇지 않아요. 그 잡 하나 (길면 한 시간 남짓) 만 처음부터 다시 돌아요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2e_start.py`).
