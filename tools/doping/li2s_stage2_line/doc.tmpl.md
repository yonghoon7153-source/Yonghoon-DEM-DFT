---
title: "Li₂S 양극 도핑 2 단계 — kgy 에서 UMA 순위의 위 다섯을 DFT 로 확인하는 줄"
date: @DATE@
updated: @DATE@
tags: [li2s-cathode, Li₂S 양극 도핑, dft, kgy, runbook]
status: 준비 끝 — 사용자가 시작 줄을 붙이기를 기다린다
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

# Li₂S 양극 도핑 2 단계를 kgy 에서 도는 줄

1 단계에서 UMA 가 고른 위 다섯을 DFT 로 다시 세어, 순위가 그대로 서는지 봐요. 규칙은 순위를 보기 전에 적어 뒀고, 결과를 본 뒤에 바꾸지 않아요.
등록 `db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json` · 계획 `kb/projects/li2s_stage2_plan_2026_12_28.md` · 대상 `@TARGETS@` · 구동기 `tools/doping/li2s_stage2.py`.

- kgy 의 GPU 를 써요 (QE). 지금 도는 Zn 계산은 CPU 라서 같이 돌아도 돼요.
- 어림 13 – 46 시간이에요. **쓴 GPU 시간이 60 시간에 닿으면 멈추고 다시 여쭤요** (`D-2026-12-28-li2s-stage2-dft-check`).
- 처음 두 계산은 견줌이에요. 0 단계에서 DFT 로 끝까지 푼 두 길을 이번 방법으로 다시 세어, 0.05 eV 안에서 안 맞으면 거기서 멈춰요.
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 하던 계산부터 이어요.
- 처음 붙일 때 새 원소의 원자 파일 묶음 (GBRV) 을 한 번 받아요. 받은 것의 지문이 다르면 시작하지 않아요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_stage2_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_stage2_kgy.sh > $F && echo "@SHA@  $F" | sha256sum -c --quiet - && bash $F start || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

1 – 3 분 기다리면 `✅ 시작했다` 가 나와요.

## watch

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s2_kgy_run1'
```

## 올리기

`판정` 줄이 `계산 끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=$HOME/work/li2s_stage2_kgy.sh; echo "@SHA@  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash $HOME/work/li2s_stage2_kgy.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux li2s_s2 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `GPU 가 비기를` | 다른 사람이 GPU 를 쓰고 있어요. 비면 저절로 시작해요 (6 시간 안) |
| `규칙 R1 에 걸려` · `규칙 R2 에 걸려` | 미리 정한 규칙이 걸렸어요. 이어 돌리지 않아요. 올리는 줄을 붙이고 화면을 보내 주세요 |
| `비용 상한` | 약속한 60 시간을 다 썼어요. 화면을 보내 주세요 |
| `같은 오류를 되풀이하지 않는다` | QE 오류로 선 계산이에요. 화면을 보내 주세요 |

## 못 하는 것

- 값을 여기서 판정하지 않아요. 올라온 뒤 저장소에서 `li2s_stage2.py read` 로 읽어요.
- DFT 로 길을 다시 찾지 않아요. 장벽은 UMA 가 찾은 꼭대기에서 한 번 센 값이라, DFT 에 더 낮은 다른 길이 있어도 몰라요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 QE) 에서만 했어요 (`tools/doping/test_li2s_stage2_kgy.py`).
