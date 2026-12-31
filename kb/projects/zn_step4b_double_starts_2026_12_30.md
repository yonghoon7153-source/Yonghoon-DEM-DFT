---
title: "Zn 배터리 4 단계 — 한 종 (coo_w4_out1) 을 시작 수 두 배로 한 번 더 도는 줄 (gabia)"
date: 2026-12-30
updated: 2026-12-31
tags: [zn-battery, Zn 배터리, orca, gabia, cpu, desolvation, runbook]
status: ✅ 끝 (12-30 21:08 · 10.3 시간 · 올라옴 1e23d70d1) · 판독 db/properties/zn_step4_reading_2026_12_31.json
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

# 4 단계의 한 종을 시작 수 두 배로

> ✅ **12-31 읽었어요.** 새 세트의 최저가 앞 세트보다 0.012 eV 낮아서 그 구조로 바꿨어요. 두 묶음의 최저 차는 0.052 eV 로 그대로라, 규칙대로 더 늘리지 않고 그 폭을 값 옆에 적어요. 결론 (가르지 못한다) 은 그대로고, 4일차 페이지는 마지막 줄 숫자 하나 (−0.15 → −0.17 eV) 와 글 두 곳만 바뀌었어요. 앞 세트와 같은 시작 23 개는 에너지가 똑같았어요.

4 단계를 읽었더니 (`db/properties/zn_step4_reading_2026_12_30.json`) `coo_w4_out1` 에서 따로 찾은 두 묶음의 최저가 0.054 eV 벌어졌어요. –COO⁻ 토막 하나와 물 넷이 Zn 에 붙고, 물 하나가 둘째 껍질에 있는 종이에요. 계산 전에 정한 카드 3 절은 0.05 eV 를 넘으면 시작 수를 **한 번** 두 배로 늘리라고 해요. 그래서 묶음마다 480 → 960 으로 늘려 다시 골랐고 (`db/raw/zn_step4b_starts_2026_12_30`), 고른 44 구조를 같은 차례로 다시 돌려요.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 앞 줄 `kb/projects/zn_step4_desolvation_2026_12_28.md`.

- **결론은 안 바뀌어요.** 첫 단계의 말 (가르지 못한다) 은 Zn 반지름을 바꾼 확인에서 갈렸고, 거기에는 이 종이 안 들어가요. 바뀔 수 있는 것은 '뗀 물이 둘째 껍질에 남는' 줄의 숫자예요.
- 어림 8 – 9 시간이에요 (앞에서 이 종이 8.4 시간 걸렸어요). GPU 는 안 써요.
- 3 단계 나머지의 gabia 줄보다 먼저 붙여요. 이것이 도는 동안 그 줄을 붙여도 돼요. 기계가 비면 저절로 시작해요.

## 읽는 법 — 계산 전에 정했다

2 단계의 `zn_paa3rr_m` 과 같아요.

1. **훑기 폭** = 이 세트 안에서 두 묶음 (A · B) 의 최저 G 차.
2. **값** = 앞 세트와 이 세트에서 끝까지 간 구조를 다 합쳐 가장 낮은 G. 그 구조의 덧잡 (기체 · Zn 반지름 · ωB97X-D4) 까지 같이 써요.
3. 폭이 그래도 0.05 eV 를 넘으면 더 늘리지 않고 그 폭을 값 옆에 적어요.
4. 앞 세트와 좌표가 같은 시작은 에너지도 같아야 해요. 0.001 eV 넘게 다르면 값을 내기 전에 까닭부터 찾아요.

## 시작하는 줄

```bash
set +H; M=/data/work/repo; F=/data/work/zn4b_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn4b_start.sh > $F && echo "8321044ccc4b6995efcd5e1a96cb3d29926e9da24d1d20aa8ff7371d05921304  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash /data/work/zn4b_start.sh watch'
```

## 올리는 줄

러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash /data/work/zn4b_start.sh upload
```

## 세우는 줄

```bash
bash /data/work/zn4b_start.sh stop
```

## 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step4b_2026_12_30/<런> --to <새 폴더>
python3 tools/zn/zn_strip2x.py read db/inputs/zn_step4b_2026_12_30 --work <새 폴더> --first db/properties/zn_step4_reading_2026_12_30.json --again <4 단계의 푼 폴더> --json <파일>
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `앞 계산 (tmux zn4) 이 아직 돈다` | 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 4 단계가 멈춰 있어요. `zn4` 의 보는 줄 화면을 보내 주세요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `못 냄` | 확인 잡의 낱말을 ORCA 가 안 받았어요. 그 칸만 비우고 나머지는 이어 돌아요. 할 일이 없어요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |

## 못 하는 것

- 꺼진 잡을 중간에서 잇지 않아요. 그 잡 하나만 처음부터 다시 돌아요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn4_start.py --line=4b`).
