---
title: "Li₂S 양극 도핑 1 단계 — kgy 에서 UMA 로 후보 44 묶음을 거르는 줄"
date: 2026-12-28
updated: 2026-12-30
tags: [li2s-cathode, Li₂S 양극 도핑, uma, kgy, runbook]
status: 끝 · 올라옴 (12-30 · acb3504e9) · 순위 읽음 — 이 줄은 다시 붙이지 않는다
kind: runbook
system: Li₂S 양극 도핑
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 1 단계를 kgy 에서 도는 줄

실험 쪽 도핑 표의 원소들을 Li₂S 의 자리마다 넣어 보고, 어느 것이 들어가기 쉽고 (E1) Li 빈자리를 쥐는지 놓는지 (E2) 이동 문턱이 어떻게 바뀌는지 (E3) 를 UMA 로 걸러요. 답은 **순위와 등급**이에요. 절대 장벽 · 전도도는 내지 않아요.
허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 등록 카드 `db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json` · 구동기 `tools/doping/li2s_stage1.py`.

| 단계 | 하는 일 | 과제 | 어림 (시간) |
|---|---|---|---|
| U | 대조 5 · 기준상 930 · 도펀트 배치 | 33,224 + 936 | 32 |
| R | 빈자리를 도펀트에서 멀리 옮긴 상태 | 백 남짓 | 1 아래 |
| N | 이동 경로 | 묶음마다 셋까지 | 3 – 7 |
| B | 큰 셀 (4×4×4) 로 확인 | 몇 개 | 1 – 12 |

- kgy 의 GPU 를 씁니다. 지금 도는 Zn 계산은 CPU 라서 같이 돌아도 돼요.
- 어림 35 – 50 시간이에요 (0 단계에서 잰 배치 하나의 시간 × 수 · 조각 둘). 어림이 두 배까지 틀릴 수 있어서, **실제로 쓴 시간을 재다가 72 시간에 닿으면 멈춰요** (`D-2026-12-28-li2s-stage1-uma-cap`). 그때는 다시 여쭤요. 목록 · 문턱을 줄여 맞추지 않아요.
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 하던 과제부터 이어요.
- 결과를 읽기 전에 Matsuda 2024 · Landgraf 2025 를 먼저 읽어요 (등록 카드의 약속).

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_stage1_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_stage1_kgy.sh > $F && echo "b8561792435a0ccf248da08a4ae460421102538d018f55d5845e10dcc087bd3e  $F" | sha256sum -c --quiet - && bash $F start || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

1 – 2 분 기다리면 `✅ 걸어 뒀다` 가 나와요. 그 사이에 UMA 가 0 단계와 같은 에너지를 내는지 먼저 봐요.

## watch

```bash
watch -n 30 'bash $HOME/work/li2s_stage1_kgy.sh watch'
```

## 올리기

러너 줄이 `끝` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요. 먼저 보고 싶으면 멈춘 뒤에 올려도 돼요 — 그때까지의 것만 올라가고, 나중에 다시 올리면 다른 폴더로 가요.

```bash
set +H; F=$HOME/work/li2s_stage1_kgy.sh; echo "b8561792435a0ccf248da08a4ae460421102538d018f55d5845e10dcc087bd3e  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash $HOME/work/li2s_stage1_kgy.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux li2s_s1 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `GPU 가 비기를 기다린다` | 다른 사람이 GPU 를 쓰고 있어요. 비면 저절로 시작해요 (6 시간 안) |
| `잠깐 멈춤` | 멈춤 줄로 세운 것이에요. 시작 줄로 이어 돌려요 |
| `상한 72 시간에 닿았다` | 약속한 시간을 다 썼어요. 화면을 보내 주세요 — 더 돌릴지 여쭤요 |
| `문 앞 확인` | UMA 가 0 단계와 다른 에너지를 냈어요. 화면을 보내 주세요 |
| `한 조각으로도 나아가지 않는다` | 메모리가 모자라거나 같은 자리에서 계속 죽어요. 화면을 보내 주세요 |

## 못 하는 것

- 순위의 값을 여기서 판정하지 않아요. 올라온 뒤 저장소에서 `li2s_stage1.py read` 로 읽어요.
- UMA 는 실험이 아니에요. 0 단계에서 DFT 와 견준 것은 네 묶음이고, 나머지 원소에서 얼마나 틀리는지는 몰라요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 장난감 계산기) 에서만 했어요 (`tools/doping/test_li2s_stage1_kgy.py`).
