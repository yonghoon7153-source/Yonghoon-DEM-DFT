---
title: "Zn 배터리 2 단계 둘째 묶음 — 두 고르기로 잇는 줄 (gabia · hit2 · kgy)"
date: 2026-12-28
updated: 2026-12-28
tags: [zn-battery, Zn 배터리, orca, gabia, kgy, hit2, cpu, runbook]
status: ▶ 세 기계에 붙였다 (12-28 02:34 – 02:35 · kgy 는 02:34:58 시작 · gabia · hit2 는 5 분 뒤 저절로) · 옛 줄 (zn2b_start.sh) 은 이제 붙이지 않는다 · 원장 개정 4 active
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

# Zn 배터리 2 단계 둘째 묶음 — 두 고르기로

첫 묶음의 확인 여덟 종을 읽었더니 (`db/properties/zn_step2_first_set_reading_2026_12_28.json`) 한 종 (`i3_paa1_m`) 에서 줄인 고르기가 더 낮은 구조를 놓쳤어요 (0.029 eV · 기준 0.02). 계산 전에 정한 규칙대로 (`D-2026-12-24-zn-binder-cluster-amend1` ② · amend2 ③) 나머지 열 종에 카드의 고르기로 빠진 이완 · 진동을 더해요. **돌린 것은 버리지 않아요** — 끝난 잡은 새 폴더로 이어 써요. 아직 시작하지 않은 세 종은 비어 있는 kgy 로 옮겨요 (사용자 12-28 *'kgy로 하자'* · `D-2026-12-28-zn-binder-cluster-amend4`).
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 옛 줄의 문서 `kb/projects/zn_step2b_own_machines_2026_12_27.md`.

| 기계 | 종 (도는 차례) | 이 줄이 하는 일 | 어림 (시간) |
|---|---|---|---|
| gabia | paa2r_m · paa2r_h · paa3rr_h · zn_paa2r_m | 도는 것을 세우고 → 끝난 잡을 옮겨 담고 → 5 분 뒤 저절로 이어 돈다 | 21 – 24 |
| hit2 | i3_paa2r_m · i3_paa2r_h · i3_paa3rr_m | gabia 와 같다 | 26 쯤 |
| kgy | i3_paa3rr_h · zn_paa2r_h · zn_paa3rr_h | 세울 것이 없어서 바로 시작한다 (CPU 만) | 26 쯤 |

- **gabia 와 hit2 줄은 옮긴 종이 거기서 시작되기 전에** 붙여요 — 어림으로 gabia 는 12-28 15:30 쯤, hit2 는 19:00 쯤이에요. 늦었으면 줄이 스스로 알아보고, 아무것도 세우지 않은 채 멈춰요.
- 왜 세우나: 도는 러너는 시작할 때 받은 목록대로만 돌아요. 두면 옮긴 종을 여기서도 돌고, 더할 이완은 안 돌아요. 버려지는 것은 세우는 순간에 돌던 잡 하나예요.
- 세 줄의 차례는 상관없어요. kgy 줄은 지금 붙여도 돼요.
- 어림 = 첫 묶음의 잡마다의 잰 시간 (기계마다 평균) 을 함수 수의 거듭제곱 (이완 2.2 · 진동 2.6) 으로 옮긴 것이에요. kgy 로 옮긴 Zn 종의 속도는 요오드 종에서 잰 기계 비 (gabia 의 두 배쯤) 를 썼어요. 두 배쯤 틀릴 수 있어요.

## 시작하는 줄 — 기계마다 하나

세웠거나 꺼진 뒤 이어 돌릴 때도 **같은 줄**이에요. 끝난 잡은 다시 안 돌아요.

**gabia**

```bash
set +H; M=/data/work/repo; F=/data/work/zn2d_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2d_start.sh > $F && echo "6714357580578e0f68c70bda34807d6286148f5b559c019496ef62a1e825a514  $F" | sha256sum -c --quiet - && bash $F gabia || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (끝난 계산은 그대로 있다)"
```

**hit2**

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn2d_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2d_start.sh > $F && echo "6714357580578e0f68c70bda34807d6286148f5b559c019496ef62a1e825a514  $F" | sha256sum -c --quiet - && bash $F hit2 || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (끝난 계산은 그대로 있다)"
```

**kgy**

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn2d_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2d_start.sh > $F && echo "6714357580578e0f68c70bda34807d6286148f5b559c019496ef62a1e825a514  $F" | sha256sum -c --quiet - && bash $F kgy || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (끝난 계산은 그대로 있다)"
```

## 보는 줄

전에 띄워 둔 `zn2b` 보는 줄은 닫아도 돼요 (그 화면에는 '멈춤' 으로 나와요).

```bash
watch -n 30 'bash /data/work/zn2d_start.sh gabia watch'
```

```bash
watch -n 30 'bash $HOME/work/zn2d_start.sh hit2 watch'
```

```bash
watch -n 30 'bash $HOME/work/zn2d_start.sh kgy watch'
```

종 줄에 *'② ⛔ 줄이지 않는다'* 가 떠도 괜찮아요. 줄인 고르기가 그 종에서 더 낮은 구조를 놓쳤다는 뜻인데, 두 고르기를 다 돌고 있어서 결과는 그대로 써요.

## 올리기 · 세우기

러너 줄이 `끝` 이나 `멈춤` 이 되면 올려요. 앞의 두 묶음과는 다른 줄이에요 (`zn2d`).

| 기계 | 올리기 (GitHub 아이디 · 토큰을 물어요) | 세우기 |
|---|---|---|
| gabia | `bash /data/work/zn2d_start.sh gabia upload` | `bash /data/work/zn2d_start.sh gabia stop` |
| hit2 | `bash $HOME/work/zn2d_start.sh hit2 upload` | `bash $HOME/work/zn2d_start.sh hit2 stop` |
| kgy | `bash $HOME/work/zn2d_start.sh kgy upload` | `bash $HOME/work/zn2d_start.sh kgy stop` |

- 이어 쓴 잡까지 한 폴더에 다 올라가요 (`db/raw/zn_step2d_2026_12_28/<기계>_<시각>`). 그래서 옛 둘째 묶음 (`zn2b` · `zn2c` 폴더) 은 따로 올리지 않아요. 기계의 옛 폴더는 다 읽을 때까지 지우지 않아요.
- 다시 붙여도 안전해요 — 같은 내용이 이미 있으면 올리지 않아요.

## 올린 뒤 읽기 (이 저장소에서)

첫 묶음의 판독을 먼저 커밋했어요 (12-28). 세 기계의 것이 다 올라오면 함께 읽어요.

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step2d_2026_12_28/<런> --to <새 폴더>          (기계마다)
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2d_2026_12_28 --work <푼 폴더 셋> --json <파일>
python3 tools/zn/zn_chain.py read <첫 묶음 · 둘째 묶음 · 두 배 세트의 JSON>          (사슬 길이의 판정)
```

카드의 고르기로 잰 훑기 폭 (두 묶음의 최저 차) 이 0.05 eV 를 넘는 종은 카드 3 절대로 시작 수를 한 번 두 배로 늘려요. 첫 묶음에서는 `zn_paa3rr_m` (주 숫자의 종) 이 0.068 eV 로 걸렸어요 — 늘린 시작 구조로 도는 줄은 hit2 용으로 따로 드려요.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `tmux zn2d 가 이미 있다` | 벌써 돌고 있어요. 보는 줄을 붙여요 |
| `이미 걸려 있다` | 5 분을 기다리거나 다른 프로그램이 끝나기를 기다리는 중이에요. 보는 줄을 붙여요 |
| `걸어 뒀다` | 저절로 시작해요. 할 일이 없어요 |
| `여기서 이미 시작됐다` | 옮길 종이 벌써 돌고 있어요. 아무것도 세우지 않았어요 — 화면을 보내 주시고 kgy 줄은 붙이지 마세요 |
| `옛 러너가 아직 남아 있다` | 세운 러너가 덜 꺼졌어요. 1 분 뒤에 같은 줄을 다시 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 도는 것은 그대로예요 — 새 줄을 드릴게요 |
| `옛 줄 (zn2b) 이 같이 떠 있다` | 옛 줄이 다시 붙은 것이에요. 화면을 보내 주세요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |

## 못 하는 것

- 옛 줄 (`zn2b_start.sh`) 을 다시 붙이는 것은 못 막아요. 붙이면 같은 계산이 두 번 돌아요.
- 다른 기계가 같은 종을 도는지는 몰라요. 표가 나눠 둘 뿐이에요.
- 꺼진 잡을 중간에서 잇지 않아요. 그 잡 하나 (길면 한 시간 남짓) 만 처음부터 다시 돌아요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2d_start.py`).
