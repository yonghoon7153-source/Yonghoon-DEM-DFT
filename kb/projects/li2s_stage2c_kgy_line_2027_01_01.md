---
title: "Li₂S 양극 도핑 2 단계 — kgy 에서 장벽을 DFT 로 한 번씩 세는 줄"
date: 2027-01-01
updated: 2027-01-01
tags: [li2s-cathode, Li₂S 양극 도핑, dft, kgy, runbook, migration-barrier]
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

# Li₂S 양극 도핑 2 단계 — kgy 에서 장벽을 DFT 로 한 번씩 세는 줄

앞의 두 줄 (빈자리를 떼어 내는 비용 · 녹이는 에너지) 을 읽은 뒤의 마지막 묶음이에요. 보류되지 않은 도펀트에서, UMA 가 찾은 안장점을 DFT 로 한 번씩 세요. 승인 = 사용자 2026-12-30 12:04 (`D-2026-12-28-li2s-stage2-dft-check` · 규칙은 그 결정의 글).
대상 `db/properties/li2s_cathode_doping_stage2_barriers_2027_01_01.json` · 구동기 `tools/doping/li2s_stage2.py` · 스크립트 `tools/doping/li2s_stage2c_kgy.sh`.

- **차례**: 견줌 둘 (Zr · Cu/I) 이 맨 먼저예요. 0 단계에서 DFT 로 끝까지 푼 두 홉이라 답을 알고 있어요. UMA 의 안장점에서 한 번 센 값이 그 답과 0.05 eV 안이어야 나머지를 돌아요. 하나라도 아니면 거기서 멈추고 여쭤요.
- **도펀트마다 셋이나 넷**: 도펀트에서 먼 홉의 끝점 이온 이완 하나 · 먼 홉의 안장점 단일점 하나 · 도펀트 곁을 떠나는 홉의 안장점 단일점 하나나 둘.
- **시간**: 어림 4 – 12 시간. 이 줄에서 쓴 GPU 가 14 시간에 닿으면 멈추고 여쭤요 (2 단계 전체는 60 시간).
- kgy 의 GPU 를 써요. CPU 에서 도는 계산과는 같이 돌아도 돼요 (코어 하나만 써요).
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 하던 계산부터 이어요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_stage2c_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_stage2c_kgy.sh > $F && echo "609e49b36c0cea30b93c5f89eef3f3ca92b656e5459437c60e60fcda667a853c  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

1 – 3 분 기다리면 `✅ 시작했다` 가 나와요.

## watch

```bash
watch -n 30 'bash $HOME/work/li2s_stage2c_kgy.sh watch'
```

## 올리기

화면의 `끝` 줄에 `올리기 줄을 붙인다` 가 나오거나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=$HOME/work/li2s_stage2c_kgy.sh; echo "609e49b36c0cea30b93c5f89eef3f3ca92b656e5459437c60e60fcda667a853c  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash $HOME/work/li2s_stage2c_kgy.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux li2s_s2c 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `GPU 대기` | 다른 사람이 GPU 를 쓰고 있어요. 비면 저절로 시작해요 (6 시간 안) |
| `규칙 R1 — 견줌 …` | 답을 아는 두 홉에서 이 방법이 안 맞았어요. 나머지는 돌지 않아요. 올리고 화면을 보내 주세요 |
| `비용 상한` | 이 줄의 14 시간을 다 썼어요. 화면을 보내 주세요 |
| `같은 오류를 되풀이하지 않는다` | QE 오류나 메모리로 선 계산이에요. 화면을 보내 주세요 |
| `실패` 가 1 이상 | 그 잡은 적고 넘어가요. 끝까지 두셔도 돼요 |

## 못 하는 것

- 판정은 여기서 안 해요. 올라온 뒤 저장소에서 `li2s_stage2_read.py` 로 읽어요.
- DFT 로 경로를 다시 찾지 않아요. DFT 에 더 낮은 길이 따로 있으면 모릅니다. 안장점에 남은 힘이 크면 그 장벽은 '확인 못 함' 으로 적어요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 QE) 에서만 했어요 (`tools/doping/test_li2s_stage2_kgy.py`).
