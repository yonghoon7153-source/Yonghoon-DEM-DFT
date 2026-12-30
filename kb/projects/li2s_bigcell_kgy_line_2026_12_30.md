---
title: "Li₂S 양극 도핑 2 단계의 첫 줄 — kgy 에서 큰 셀의 가장 낮은 배치를 UMA 로 다시 찾기"
date: 2026-12-30
updated: 2026-12-30
tags: [li2s-cathode, Li₂S 양극 도핑, uma, kgy, runbook]
status: 끝났다 (12-30 오후 · GPU 1.154 시간 · e625843aa) · 읽었다 → db/properties/li2s_cathode_doping_bigcell_reading_2026_12_30.json
kind: runbook
system: Li₂S 양극 도핑
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# 큰 셀에서 가장 낮은 배치를 다시 찾는 줄

1 단계는 도펀트 옆의 Li 빈자리를 어디에 두면 가장 낮은지를 작은 셀에서만 찾고, 그 배치를 큰 셀로 옮겼어요. 두 리뷰어가 큰 셀에서 다시 찾으라고 했고 (반박 HC), 12-30 에 승인받은 2 단계의 첫 일이에요 (`D-2026-12-28-li2s-stage2-dft-check` 의 ㄴ).
허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 규칙 전문 `kb/reviews/claude_HC_reconcile_li2s_cathode_doping_stage2_2026_12_30.md` 4 절 · 구동기 `tools/doping/li2s_bigcell.py`.

| 단계 | 하는 일 | 과제 |
|---|---|---|
| C | 여섯 도펀트의 배치를 큰 셀에서 하나도 빼지 않고 이완 (Zn · Mg 18, Al · Ga 491, Cl · Br 8) | 1,034 |
| S | 가장 낮은 배치가 바뀐 도펀트만: 같은 꼴을 작은 셀에서 다시 이완 | 많아야 6 |
| R | 바뀐 도펀트만: 빈자리를 멀리 옮긴 상태 (두 셀) | 많아야 16 |
| N | 바뀐 도펀트만: 이동 경로 (두 셀) | 많아야 30 안팎 |

- kgy 의 GPU 를 써요. 지금 도는 Zn 계산은 CPU 라서 같이 돌아도 돼요.
- 어림 1 – 2 시간이에요 (1 단계에서 같은 크기의 셀 하나가 5 – 6 초, 경로 하나가 80 – 300 초였다). 4 시간에 닿으면 멈추고 여쭤요. 이 시간은 2 단계 전체의 상한 60 시간에 들어가요.
- 맨 먼저 1 단계가 이미 이완한 여섯 배치를 다시 이완해서 같은 에너지가 나오는지 봐요. 다르면 멈춰요.
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 하던 과제부터 이어요.
- 대상 여섯은 이 결과로 바뀌지 않아요. 바뀐 배치가 있으면 다음 줄 (DFT) 이 두 배치를 다 봐요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_bigcell_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_bigcell_kgy.sh > $F && echo "04cbdcf197839231b299c005b6577a64c113be6e86fbab5696626805b27a0678  $F" | sha256sum -c --quiet - && bash $F start || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

2 – 3 분 기다리면 `✅ 걸어 뒀다` 가 나와요.

## watch

```bash
watch -n 30 'bash $HOME/work/li2s_bigcell_kgy.sh watch'
```

## 올리기

러너 줄이 `끝` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=$HOME/work/li2s_bigcell_kgy.sh; echo "04cbdcf197839231b299c005b6577a64c113be6e86fbab5696626805b27a0678  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash $HOME/work/li2s_bigcell_kgy.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux li2s_big 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `GPU 가 비기를 기다린다` | 다른 사람이 GPU 를 쓰고 있어요. 비면 저절로 시작해요 (6 시간 안) |
| `잠깐 멈춤` | 멈춤 줄로 세운 것이에요. 시작 줄로 이어 돌려요 |
| `상한 4 시간에 닿았다` | 이 줄에 쓰기로 한 시간을 다 썼어요. 화면을 보내 주세요 |
| `문 앞 확인` · `같은 계산기가 아니라` | UMA 가 앞 단계와 다른 에너지를 냈어요. 화면을 보내 주세요 |
| `한 조각으로도 나아가지 않는다` | 메모리가 모자라거나 같은 자리에서 계속 죽어요. 화면을 보내 주세요 |

## 읽는 법

올라오면 저장소에서 읽어요. 화면에는 바뀐 배치의 이름과 차례만 나오고, 에너지는 파일에만 들어가요.

```text
python3 tools/doping/li2s_bigcell.py read --expect-seal <봉인> --raw db/raw/li2s_cathode_doping_bigcell_2026_12_30/kgy_END_0 --out <파일>
```

미리 적어 둔 답 (결정의 ㅈ): Zn 의 가장 낮은 배치가 셋째 껍질에서 첫 껍질로 바뀔 것 같고, Al · Ga 는 비길 것 같다. 다르게 나오면 배치의 목록과 이완부터 본다.

## 못 하는 것

- 이상 자리에서 이완해 닿는 가장 가까운 골만 봐요. 더 큰 셀에서 또 바뀌는지는 몰라요.
- 이완이 수렴 못 한 배치가 하나라도 있는 도펀트는 가장 낮은 배치를 정하지 않고 보류해요.
- UMA 가 맞는지는 다음 줄 (DFT) 이 봐요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 장난감 계산기) 에서만 했어요 (`tools/doping/test_li2s_bigcell_kgy.py`).
