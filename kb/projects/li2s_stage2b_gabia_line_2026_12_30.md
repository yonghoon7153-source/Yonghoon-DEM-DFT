---
title: "Li₂S 양극 도핑 2 단계 — gabia 에서 큰 셀의 DFT 를 도는 줄 (빈자리를 떼어 내는 비용이 셀 크기에 얼마나 흔들리나)"
date: 2026-12-30
updated: 2026-12-31
tags: [li2s-cathode, Li₂S 양극 도핑, dft, gabia, runbook]
status: 도는 중 (gabia · 12-31 16:19 KST 시작) · 결과 0 건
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

# Li₂S 양극 도핑 2 단계 — gabia 에서 큰 셀의 DFT 를 도는 줄

순위는 큰 셀 (190 원자 안팎) 의 UMA 값으로 정해졌어요. 그 셀에서 빈자리를 떼어 내는 비용을 DFT 로도 세요. 승인 = 사용자 2026-12-30 12:04 (`D-2026-12-28-li2s-stage2-dft-check` · 규칙은 그 결정의 글).
대상 `db/properties/li2s_cathode_doping_stage2_targets_2026_12_30.json` · 구동기 `tools/doping/li2s_stage2.py` · 스크립트 `tools/doping/li2s_stage2b_gabia.sh`.

- **무엇을 도나 (단일점 25)**: 큰 셀에서 도펀트마다 둘 (가장 낮은 배치 · 빈자리를 멀리 떼어 낸 상태) 과 무도핑 하나, 작은 셀의 같은 두 상태를 같은 k 점 (Γ 한 점) 으로 열둘. 구조는 UMA 가 이완한 그대로예요.
- **B₂O₃ 산소 자리 계산이 끝날 때까지 저절로 기다려요.** 지금 붙여 두셔도 돼요. GPU 가 48 GB 인 gabia 에서만 돌 수 있어요 (이 셀은 31 GB 쯤 써요).
- **시간**: 어림 3 – 9 시간. 이 줄에서 쓴 GPU 가 12 시간에 닿으면 멈추고 여쭤요 (2 단계 전체는 60 시간).
- CPU 에서 도는 Zn 계산과는 같이 돌아도 돼요 (코어 하나만 써요).

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=/data/work/repo; F=/data/work/li2s_stage2b_gabia.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_stage2b_gabia.sh > $F && echo "dc7d98e31ced5afc99b44aa840bdcef3c61186382622427f686cfff177d4c200  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

앞 계산이 돌고 있으면 `✅ 걸어 뒀다`, 비어 있으면 1 – 3 분 뒤 `✅ 시작했다` 가 나와요.

## watch

```bash
watch -n 30 'bash /data/work/li2s_stage2b_gabia.sh watch'
```

## 올리기

화면의 `끝` 줄에 `올리기 줄을 붙인다` 가 나오거나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=/data/work/li2s_stage2b_gabia.sh; echo "dc7d98e31ced5afc99b44aa840bdcef3c61186382622427f686cfff177d4c200  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash /data/work/li2s_stage2b_gabia.sh stop
```

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `기다림  먼저 도는 계산 (tmux ocheck) 이 끝나면` | B₂O₃ 계산을 기다리고 있어요. 그대로 두면 돼요 |
| `tmux li2s_s2b 가 이미 있다` | 벌써 걸려 있어요. watch 줄을 붙여요 |
| `비용 상한` | 이 줄의 12 시간을 다 썼어요. 화면을 보내 주세요 |
| `같은 오류를 되풀이하지 않는다` | QE 오류나 메모리로 선 계산이에요. 화면을 보내 주세요 |

## 못 하는 것

- 판정은 여기서 안 해요. 올라온 뒤 저장소에서 `li2s_stage2_read.py` 로 읽어요. 작은 셀의 값 (kgy) 까지 있어야 해요.
- 큰 셀에서는 이완하지 않아요. 이완의 몫은 작은 셀에서 잰 것을 옮겨 써요.
- 줄은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 QE) 에서 시험했고 (`tools/doping/test_li2s_stage2_kgy.py`), 큰 셀 입력은 진짜 pw.x 7.4 (CPU · 검사용) 로 열어 봤어요. 메모리 어림이 19.8 GB 이고, 실제로는 1.6 배쯤 써요. 진짜 GPU 에서 드는 시간은 처음 재는 거예요.
