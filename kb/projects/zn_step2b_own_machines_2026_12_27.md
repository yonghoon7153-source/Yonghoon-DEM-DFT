---
title: "Zn 배터리 2 단계 둘째 묶음 — gabia · kgy 에서 돌리는 줄 (ibb 대신)"
date: 2026-12-27
updated: 2026-12-28
tags: [zn-battery, Zn 배터리, orca, gabia, kgy, hit2, cpu, runbook]
status: ⏹ 이 문서의 줄은 이제 붙이지 않는다 (12-28) — gabia 여섯 종 · hit2 요오드 네 종이 이 줄로 돌던 것을 새 줄이 세우고 끝난 잡부터 잇는다 → `kb/projects/zn_step2d_both_selections_2026_12_28.md`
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

# Zn 배터리 2 단계 둘째 묶음 — 우리 기계에서

사용자 12-27 *'ibb는 지금 내 자리 ip가 바뀌어서 접속이 안돼 … 우선 kgy gabia에서 진행하자'* 남은 열 종을 ibb 대신 우리 기계의 CPU 에서 돌려요. 첫 묶음의 답을 기다리지 않고 시작하는 것은 이미 비준된 개정 2 그대로이고 (`D-2026-12-24-zn-binder-cluster-amend2`), 개정 2 에 ibb 로 적힌 '도는 곳' 을 바꾸는 개정 3 도 비준됐어요 (`D-2026-12-27-zn-binder-cluster-amend3` · 사용자 12-28 *'네 가지 권고대로'*). **값은 첫 묶음을 읽은 뒤에만 읽어요.** 확인에 걸리면 카드가 정한 계산을 더 얹어요 — 돌린 것을 버리지 않아요.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 첫 묶음 `kb/projects/zn_step2_start_lines_2026_12_24.md` · 쓰지 않는 ibb 줄 `kb/projects/zn_step2b_ibb_lines_2026_12_24.md`.

⏩ **12-28 01:21**: 요오드 네 종은 **hit2** 에서 시작했어요 (사용자 화면 01:24:32 · 단일점 5 / 48). 그래서 아래 표의 kgy 줄은 쓰지 않아요.

| 기계 | 종 | 언제 | 어림 (시간) |
|---|---|---|---|
| gabia | paa2r_m · paa2r_h · paa3rr_h · zn_paa2r_m · zn_paa2r_h · zn_paa3rr_h | 지금 (첫 묶음이 12-25 에 끝났다) | 21 – 38 |
| kgy | i3_paa2r_m · i3_paa2r_h · i3_paa3rr_m · i3_paa3rr_h | 첫 묶음 세 종이 끝난 뒤 저절로 | 17 – 31 (첫 묶음은 15 쯤) |
| hit2 (kgy 대신 고를 때) | kgy 와 같은 요오드 네 종 | 지금 (첫 묶음이 12-25 에 끝났다) | 13 – 24 |

- **요오드 네 종은 kgy 와 hit2 가운데 한 곳에서만** 돌려요. 두 줄을 다 붙이면 같은 계산이 두 번 돌아요 (스크립트가 못 막아요).
- 어림 = `tools/zn/zn_cost.py` 의 가운데 값 × 0.45. 첫 묶음이 실제로 걸린 시간이 어림의 0.44 배 (hit2 한 종 39 → 17.1) · 0.45 배 (gabia 다섯 종 38 → 17.1) 였어요. kgy 의 속도는 아직 못 쟀어요. 두 배쯤 틀릴 수 있어요.
- GPU 는 안 써요. gabia 의 B₂O₃ 판독이나 GPU 계산과 같이 돌아도 돼요.

## 시작하는 줄 — 기계마다 하나

세웠거나 꺼진 뒤 이어 돌릴 때도 **같은 줄**이에요. 끝난 잡은 다시 안 돌아요. 첫 묶음이 아직 돌거나 기계가 바쁘면 스스로 걸어 두고, 비면 저절로 시작해요.

**gabia**

```bash
set +H; M=/data/work/repo; F=/data/work/zn2b_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2b_start.sh > $F && echo "9042abdc5d9e0181d381eeceb50d68ad475d28889c1735453cd43c53cc181688  $F" | sha256sum -c --quiet - && bash $F gabia || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

**kgy**

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn2b_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2b_start.sh > $F && echo "9042abdc5d9e0181d381eeceb50d68ad475d28889c1735453cd43c53cc181688  $F" | sha256sum -c --quiet - && bash $F kgy || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

**hit2** — kgy 줄 대신 고를 때만.

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn2b_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2b_start.sh > $F && echo "9042abdc5d9e0181d381eeceb50d68ad475d28889c1735453cd43c53cc181688  $F" | sha256sum -c --quiet - && bash $F hit2 || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

## 보는 줄

기다리는 동안은 까닭과 첫 묶음의 화면을, 시작한 뒤에는 이 묶음의 계산 화면을 보여 줘요.

```bash
watch -n 30 'bash /data/work/zn2b_start.sh gabia watch'
```

```bash
watch -n 30 'bash $HOME/work/zn2b_start.sh kgy watch'
```

```bash
watch -n 30 'bash $HOME/work/zn2b_start.sh hit2 watch'
```

## 올리기 · 세우기

러너 줄이 `끝` 이나 `멈춤` 이 되면 올려요. 첫 묶음의 올리는 줄 (`zn2_start.sh … upload`) 과는 다른 줄이에요.

| 기계 | 올리기 (GitHub 아이디 · 토큰을 물어요) | 세우기 |
|---|---|---|
| gabia | `bash /data/work/zn2b_start.sh gabia upload` | `bash /data/work/zn2b_start.sh gabia stop` |
| kgy | `bash $HOME/work/zn2b_start.sh kgy upload` | `bash $HOME/work/zn2b_start.sh kgy stop` |
| hit2 | `bash $HOME/work/zn2b_start.sh hit2 upload` | `bash $HOME/work/zn2b_start.sh hit2 stop` |

- 출력 · 구조 · 영수증만 골라 이름과 폴더를 가린 뒤 `db/raw/zn_step2b_2026_12_24/gabia_<시각>` · `db/raw/zn_step2c_2026_12_25/<기계>_<시각>` 에 올려요.
- 다시 붙여도 안전해요 — 같은 내용이 이미 있으면 올리지 않아요.

## 올린 뒤 읽기 (이 저장소에서 · 첫 묶음의 판독을 커밋한 뒤에만)

```
python3 tools/zn/zn_collect.py --unpack db/raw/<세트>/<런> --to <새 폴더>          (기계마다)
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2b_2026_12_24 --work <푼 gabia> [--json <파일>]
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2c_2026_12_25 --work <푼 kgy 또는 hit2> [--json <파일>]
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `tmux zn2b 가 이미 있다` | 벌써 돌고 있어요. 보는 줄을 붙여요 |
| `이미 걸려 있다` | 기다리는 중이에요. 보는 줄을 붙여요 |
| `걸어 뒀다` | 첫 묶음이나 다른 프로그램이 끝나기를 기다려요. 할 일이 없어요 |
| `첫 묶음이 이 기계에서 끝나지 않았다` | 첫 묶음이 멈춰 있어요. 화면을 보내 주세요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |

## 못 하는 것

- 두 기계에 같은 종을 돌리는 것은 못 막아요. 요오드 네 종은 한 곳에만 붙여 주세요.
- 꺼진 잡을 중간에서 잇지 않아요. 그 잡 하나 (길면 두세 시간) 만 처음부터 다시 돌아요.
- 기계가 꺼지면 걸어 둔 것도 사라져요. 같은 줄을 다시 붙이면 돼요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2b_start.py`).
