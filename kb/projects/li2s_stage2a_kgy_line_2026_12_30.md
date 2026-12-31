---
title: "Li₂S 양극 도핑 2 단계 — kgy 에서 작은 셀의 DFT 를 도는 줄 (빈자리를 떼어 내는 비용 · 녹이는 에너지)"
date: 2026-12-30
updated: 2026-12-31
tags: [li2s-cathode, Li₂S 양극 도핑, dft, kgy, runbook]
status: 도는 중 (kgy · 12-31 16:19 KST 시작) · 결과 0 건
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

# Li₂S 양극 도핑 2 단계 — kgy 에서 작은 셀의 DFT 를 도는 줄

UMA 가 고른 여섯 (Zn · Al · Ga · Mg · Cl · Br) 에서, 도펀트 곁의 빈자리를 떼어 내는 비용과 도펀트를 녹이는 에너지를 DFT 로 다시 세요. 승인 = 사용자 2026-12-30 12:04 (`D-2026-12-28-li2s-stage2-dft-check` · 규칙은 그 결정의 글).
대상 `db/properties/li2s_cathode_doping_stage2_targets_2026_12_30.json` · 구동기 `tools/doping/li2s_stage2.py` · 스크립트 `tools/doping/li2s_stage2a_kgy.sh`.

- **무엇을 도나 (42 잡)**: 도펀트마다 가장 낮은 배치의 이온 이완 9 (큰 셀에서 배치가 바뀐 Zn · Al · Ga 는 앞의 것과 새것을 둘 다) · 빈자리를 멀리 떼어 낸 상태의 이온 이완 8 · 가까운 다른 배치의 단일점 9 · 부피 보정의 B 일곱 점 · 기준 결정의 셀 이완 (vc-relax) 9. 다른 배치의 단일점이 0.05 eV 넘게 낮을 때만 그 배치도 이완해요 (많아야 9).
- **시간**: 어림 6 – 24 시간. 이 줄에서 쓴 GPU 가 30 시간에 닿으면 멈추고 여쭤요 (2 단계 전체는 60 시간).
- kgy 의 GPU 를 써요. CPU 에서 도는 Zn 계산과는 같이 돌아도 돼요 (코어 하나만 써요).
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 하던 계산부터 이어요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_stage2a_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_stage2a_kgy.sh > $F && echo "2f07ea2ecdd9729067c5bbda73a5254b7ca25e2da13ba961ce5522197c2bc46c  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

1 – 3 분 기다리면 `✅ 시작했다` 가 나와요. 처음 붙일 때 새 원소의 원자 파일 묶음 (GBRV) 을 한 번 받아요.

## watch

```bash
watch -n 30 'bash $HOME/work/li2s_stage2a_kgy.sh watch'
```

## 올리기

화면의 `끝` 줄에 `올리기 줄을 붙인다` 가 나오거나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=$HOME/work/li2s_stage2a_kgy.sh; echo "2f07ea2ecdd9729067c5bbda73a5254b7ca25e2da13ba961ce5522197c2bc46c  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash $HOME/work/li2s_stage2a_kgy.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux li2s_s2a 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `GPU 대기` | 다른 사람이 GPU 를 쓰고 있어요. 비면 저절로 시작해요 (6 시간 안) |
| `비용 상한` | 이 줄의 30 시간을 다 썼어요. 화면을 보내 주세요 |
| `같은 오류를 되풀이하지 않는다` | QE 오류나 메모리로 선 계산이에요. 화면을 보내 주세요 |
| `실패` 가 1 이상 | 그 잡은 적고 넘어가요. 끝까지 두셔도 돼요 |

## 승인 글과 다른 것 하나 (계산 전에 고쳤어요)

승인 글은 기준 결정을 여덟이라고 했어요. 같은 화학식의 다른 꼴을 셀 때 화학식마다 둘째로 낮은 것만 본 제 실수예요. 같은 눈금 (UMA 로 0.05 eV 안) 으로 다시 세면 MgS 에 하나가 더 있어서 (mp-13032 · 원자 둘) 아홉으로 돌려요. 승인받은 상한 (열) 안이에요. ZnS 는 층이 쌓인 차례만 다른 꼴이 100 가지인데, 하나만 빼고 UMA 로 0.005 eV 안에서 같아서 이긴 꼴만 돌려요.

## 못 하는 것

- 판정은 여기서 안 해요. 올라온 뒤 저장소에서 `li2s_stage2_read.py` 로 읽어요. 큰 셀의 값 (gabia) 까지 있어야 순서를 말할 수 있어요.
- 장벽은 이 줄에 없어요. 두 줄을 읽고, 보류되지 않은 도펀트만 따로 돌려요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 QE) 에서만 했어요 (`tools/doping/test_li2s_stage2_kgy.py`).
