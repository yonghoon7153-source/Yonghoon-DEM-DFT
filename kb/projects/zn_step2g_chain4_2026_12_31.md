---
title: "Zn 배터리 2 단계 — 반복 단위 넷짜리 PAA (사슬 4) 를 세 기계에 나눠 도는 줄"
date: 2026-12-31
updated: 2026-12-31
tags: [zn-battery, Zn 배터리, orca, hit2, gabia, kgy, cpu, chain-length, runbook]
status: 세트를 지었다 (12-31) — 줄을 드린다 · 결과 0 건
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

# 반복 단위 넷짜리 PAA

반복 단위를 셋에서 멈춰도 되는지 보려는 계산이에요. 12-31 에 1 · 2 · 3 을 읽었더니 2 → 3 의 변화 다섯 가운데 둘이 0.05 eV 를 넘었어요 (`db/properties/zn_step2_chain_reading_2026_12_31.json`). 그래서 계산 전에 정한 규칙대로 (개정 1 ③) 넷을 더해요. 날짜 때문에 따로 여쭙지 않기로 한 것도 정해져 있어요 (`D-2026-12-30-zn-binder-cluster-amend9`).

| 기계 | 도는 종 | 앞에 끝나야 하는 것 | 어림 |
|---|---|---|---|
| gabia | `paa4rrr_m` · `paa4rrr_h` — Zn 이 없는 토막 (–COO⁻ 꼴 · 산 꼴) | `zn3b` | 9 시간 |
| hit2 | `zn_paa4rrr_m` — Zn 이 –COO⁻ 에 붙은 것 | `zn3b` | 27 시간 |
| kgy | `zn_paa4rrr_h` — Zn 이 –COOH 에 붙은 것 | 소듐 1 단계 (`sibred`) | 24 시간 |

- **지금 붙여도 돼요.** 기계마다 앞 계산이 끝나기를 기다렸다가 저절로 시작해요. 도는 것은 건드리지 않아요.
- CPU 만 써요. gabia 의 금속 자리 계산 (GPU) 이나 kgy 의 Li₂S 계산 (GPU) 과 같이 돌아도 돼요.
- 어림은 셋짜리에서 잰 시간을 구조 크기로 늘려 잡은 것이라 반이거나 두 배일 수 있어요.
- I₃⁻ 가 붙은 두 종 (`i3_paa4rrr_m` · `i3_paa4rrr_h`) 은 여기 없어요. 시작 구조의 절반을 DFT 로 이완한 맨 토막에서 뽑기로 했기 때문이에요 (개정 7). gabia 의 몫이 올라오면 세트 (`zn_step2h_<날짜>`) 를 지어서 ibb 의 CPU 에 낼 줄을 드려요 (칸 스물씩 둘 · 어림 하루). 난수로 놓은 절반은 다 골라 뒀고, 짓기 · 줄 · 판독 · 페이지의 도구도 지어낸 값으로 끝까지 돌려 봤어요 (12-31 밤).

## 1. 시작 구조

셋짜리와 같은 법이에요. 맨 토막은 묶음마다 120 개, Zn 이 붙은 종은 480 개를 놓고 (묶음 둘), xTB 로 줄 세워 묶음마다 24 개까지 넘겨요. 기록 `db/raw/zn_step2g_starts_2026_12_31` · 봉인한 세트 `db/inputs/zn_step2g_2026_12_31`. ORCA 는 두 고르기 (줄인 것 · 카드의 것) 를 다 돌려요.

## 2. 읽는 법 — 결과 전에 정했다

1. 규칙은 개정 1 ③ 과 개정 10 그대로예요 (`D-2026-12-31-zn-binder-cluster-amend10`). 3 → 4 의 변화 다섯을 2 → 3 과 같은 식 · 같은 문턱 (0.05 eV) 으로 봐요.
2. 여섯 종이 다 올라오기 전에는 판정하지 않아요. 먼저 올라온 넷으로 사슬 길이를 말하지 않아요.
3. 다섯이 다 문턱 안이면 'n 3 → 4 의 변화가 문턱 안이다' 로 적고 셋의 값을 써요.
4. 하나라도 넘으면 사슬 5 를 저절로 돌리지 않고 여쭤요.

## 3. 붙이는 줄 — gabia

시작하는 줄이에요. 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이에요. 끝난 잡은 다시 안 돌아요.

```bash
set +H; M=/data/work/repo; F=/data/work/zn2g_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2g_start.sh > $F && echo "d6d39a4cd68a855d95524b7695b5dd65f429d8af60e4e4fe89eecb18f72973fc  $F" | sha256sum -c --quiet - && bash $F gabia || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash /data/work/zn2g_start.sh gabia watch'
```

올리는 줄이에요. 러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash /data/work/zn2g_start.sh gabia upload
```

세우는 줄이에요.

```bash
bash /data/work/zn2g_start.sh gabia stop
```

## 4. 붙이는 줄 — hit2

시작하는 줄이에요.

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn2g_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2g_start.sh > $F && echo "d6d39a4cd68a855d95524b7695b5dd65f429d8af60e4e4fe89eecb18f72973fc  $F" | sha256sum -c --quiet - && bash $F hit2 || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash $HOME/work/zn2g_start.sh hit2 watch'
```

올리는 줄이에요.

```bash
bash $HOME/work/zn2g_start.sh hit2 upload
```

세우는 줄이에요.

```bash
bash $HOME/work/zn2g_start.sh hit2 stop
```

## 5. 붙이는 줄 — kgy

시작하는 줄이에요.

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn2g_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2g_start.sh > $F && echo "d6d39a4cd68a855d95524b7695b5dd65f429d8af60e4e4fe89eecb18f72973fc  $F" | sha256sum -c --quiet - && bash $F kgy || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash $HOME/work/zn2g_start.sh kgy watch'
```

올리는 줄이에요.

```bash
bash $HOME/work/zn2g_start.sh kgy upload
```

세우는 줄이에요.

```bash
bash $HOME/work/zn2g_start.sh kgy stop
```

## 6. 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `이 아직 돈다` | 앞에 걸어 둔 계산을 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 앞 계산이 멈췄어요. 그 계산의 보는 줄 화면을 보내 주세요. 그것이 이어져 끝나면 이것도 저절로 시작해요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |
| `기계 이름이 없다` | `bash $F` 뒤의 `gabia` · `hit2` · `kgy` 가 빠졌어요. 이 문서의 줄을 그대로 다시 붙여요 |

## 7. 못 하는 것

- 사슬 4 의 값이 진짜 고분자의 값이라는 뜻은 아니에요. 길이를 하나 늘려도 안 변하는지만 봐요.
- 배열은 라세모 하나 (`rrr`) 예요. 메소 배열은 3 단계에서 셋짜리로 봐요.
- 시험은 가짜 기계 (진짜 tmux · 옛 git 2.25.1 · 파이썬 3.8 · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2e_start.py --line=2g-gabia` · `2g-hit2` · `2g-kgy`).
