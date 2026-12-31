---
title: "SIB — 카보네이트와 염이 깨지는 차례: 1 단계 (작은 분자 덩어리) 를 kgy 에서 도는 줄"
date: 2026-12-30
updated: 2027-01-01
tags: [sib, sodium-ion, orca, kgy, cpu, reduction, runbook]
status: 12-31 16:17 KST 시작 (kgy) · 01-01 03:21 에 멈췄다가 (진동의 식이 안 풀린 시작 하나) 07:26 에 다시 돈다 (그 시작은 수치 진동으로) · 07:40 에 여섯 종 가운데 넷 끝 · 연 결과 0 건
kind: runbook
system: SIB (소듐 이온전지 음극의 SEI)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# SIB 환원 차례의 1 단계를 kgy 에서 돌리기

음극 전위를 내릴 때 어느 분자의 결합이 먼저 끊기는지를 분자 덩어리로 견줘요. 규칙은 결과 전에 카드에 적었어요: `db/properties/sib_reduction_order_estimand_2026_12_30.json`. 허브 `kb/projects/sib_dft_mlip_track_2026_12_30.md` · 반박 글 `kb/reviews/codex_HF_prompt_sib_reduction_order_card_2026_12_30.md`.

- 도는 것: 카보네이트 여섯과 PF₆⁻ 를 저마다 Na⁺ 에 붙인 덩어리 (리튬은 EC · FEC 만). 시작 구조 171 개는 `db/inputs/sib_reduction_2026_12_30` 에 봉인했어요.
- 이 줄은 그 가운데 kgy 의 몫 여섯 종만 돌아요: 맨 분자 넷 (방법을 확인하는 것) · EC · EMC. 나머지 열넷은 ibb 의 줄 (`kb/projects/sib_reduction_ibb_line_2026_12_31.md`) 이 돌아요. ibb 를 안 쓰면 줄의 `bash $F` 를 `ALL=1 bash $F` 로 바꿔 여기서 다 돌아요.
- kgy 의 **CPU 만** 써요. GPU 의 Li₂S 계산과 같이 돌아도 돼요. 둘로 나누면 어림 1 – 2 일이고 (여기서 다 돌면 3 – 5 일), 8 일 (192 시간) 에 닿으면 스스로 멈춰요.
- Zn 3 단계 앞부분 (tmux `zn3a`) 이 도는 동안 붙여도 돼요. 그것이 내려가면 저절로 시작해요.
- 맨 처음에 작은 분자 하나로 잡 열둘을 돌려 봐요 (10 – 20 분). ORCA 가 우리 입력을 하나라도 못 받거나, 유전율이 안 먹거나, 스핀을 못 읽으면 거기서 멈추고 까닭을 남겨요.

## 시작하는 줄

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/sib_red_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/sib/red_start.sh > $F && echo "a11d95d1576baeaf8f3a6a91b8b4d292d8ea399a9ab0878f45d0dc0292ee6347  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/sib_red_start.sh watch'
```

## 올리는 줄

러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash $HOME/work/sib_red_start.sh upload
```

## 세우는 줄

돌던 잡 하나만 버려요. 이어 돌릴 때는 시작하는 줄을 다시 붙여요.

```bash
bash $HOME/work/sib_red_start.sh stop
```

## 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/sib/red_ibb.py merge <새 폴더> db/raw/sib_reduction_2026_12_30/<kgy 의 런> db/raw/sib_reduction_2026_12_30/<ibb 의 런>
# ⛔ 판정에 red_orca.py read 를 쓰지 않는다 (개정 1). 보충 세트까지 다 올라온 뒤에 새 판독으로 읽는다
python3 tools/sib/red_read.py need db/inputs/sib_reduction_2026_12_30=<새 폴더> db/inputs/sib_reduction_more_2026_12_31=<보충 세트를 모은 폴더> --build <새 목록 폴더>
# 그 목록까지 돌고 올라온 뒤에 (화면에는 말만 · 숫자는 JSON 에만)
python3 tools/sib/red_read.py read <위와 같은 두 짝> --extra <목록 폴더>=<그 결과 폴더> --json <쓸 곳>
```

화면에는 말만 나오고 숫자는 JSON 에만 적혀요. 1 단계에서 나온 차례는 후보예요. 문장은 2 단계 (첫 껍질을 채운 덩어리) 까지 부호가 같을 때만 써요.

## 진동이 안 풀리는 구조 (12-31 저녁에 고친 것)

12-31 17:23 과 17:45 에 ibb 의 잡 둘 (sib_b · sib_c) 이 계산 하나씩에서 멈췄어요. 이완은 되는데, 진동을 한 번에 구하는 식 (CP-SCF) 이 그 두 구조에서만 안 풀려 ORCA 가 스스로 꺼진 거예요. 메모리나 기계 탓이 아니에요 (메모리는 40 GB 가운데 8 GB 를 썼어요).

- 그런 구조는 **같은 범함수 · 기저 · 용매 · 시작 구조로, 진동만 수치로** 다시 내요 (원자를 조금씩 옮겨 힘이 바뀌는 만큼을 재요). 잡의 이름 끝이 `.gn` · `.tn` · `.zn` 이에요. 카드의 보고량과 규칙은 그대로예요.
- ORCA 가 다른 데서 스스로 꺼지면 그 계산만 '못 냄' 으로 적고 나머지를 끝까지 돌아요. 다 끝난 뒤 화면에 '멈춤' 과 못 낸 것의 이름이 나와요. 새로 잇달아 둘이 꺼지면 기계 탓일 수 있으니 거기서 멈춰요.
- 벌써 도는 잡은 앞의 도구로 그대로 돌아요. 같은 까닭으로 멈추면 시작하는 줄을 다시 붙이면 돼요. 끝난 계산은 다시 안 돌아요.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `Zn 3 단계 앞부분 (tmux zn3a) 이 아직 돈다` | 기다리는 중이에요. 할 일이 없어요 |
| `카드가 아직 승인되지 않았다` | 승인 기록이 저장소에 올라간 뒤에 같은 줄을 다시 붙여요 |
| `이미 걸려 있다` · `이미 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `비켜서 쓸 코어가 … 개뿐이다` | 기계가 바빠요. 10 분마다 다시 보고 비면 저절로 시작해요 |
| `프로브 …` | ORCA 가 입력을 안 받았거나 출력의 꼴이 달라요. 화면을 보내 주세요 |
| `MPI (병렬 통신) 오류` | 기계 탓이에요. 화면을 보내 주시면 이어 돌리는 줄 (`RETRY=1`) 을 드려요 |
| `시간 상한 … 에 닿았다` | 카드의 상한이에요. 올리고 나서 더 돌릴지 여쭤요 |

## 시험

- 실행 도구의 자체 시험 `python3 tools/sib/red_orca.py --selftest` · 가짜 kgy 에서 줄 네 개를 돌리는 시험 `python3 tools/sib/test_red_start.py` (옛 git 2.25.1 · 파이썬 3.8 로도).
- ⛔ 여기서 확인하지 못한 것: 진짜 ORCA 6.1.1 이 우리 낱말을 다 받는지, 진짜 속도와 메모리. 줄의 첫 단계 (프로브) 와 첫날의 EC 에서 드러나요.
