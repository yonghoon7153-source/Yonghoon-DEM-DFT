---
title: "Zn 배터리 2 단계 첫 묶음 — 기계마다의 시작 줄 · watch · 세우는 줄"
date: 2026-12-24
updated: 2026-12-28
tags: [zn-battery, Zn 배터리, orca, hit2, gabia, kgy, cpu, runbook]
status: ✅ 끝 (12-28) — 세 기계 다 올라왔고 읽었다 = '줄이지 않는다' (`db/properties/zn_step2_first_set_reading_2026_12_28.json`) · 이 문서의 줄은 이제 붙이지 않는다 · 다음 줄 = `kb/projects/zn_step2d_both_selections_2026_12_28.md`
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

# Zn 배터리 2 단계 첫 묶음 — 기계마다의 시작 줄

사용자 12-24 *'위 셋 + ibb CPU 40칸 … 이걸로하자'*. 첫 묶음은 **줄여도 되는지 확인하는 여덟 종** (카드 개정 1 의 ②) 이에요. 이 여덟을 읽어야 나머지의 값을 봐요. 둘째 묶음 열 종은 이 답을 기다리지 않고 시작해요 (사용자 12-24 *'ibb 먼저 시작'* · 개정 2). 12-27 에 도는 곳을 ibb 에서 gabia · kgy 로 옮겼어요 (`kb/projects/zn_step2b_own_machines_2026_12_27.md`).
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 계획 `kb/projects/zn_step2_plan_and_cost_2026_12_24.md` · 결정 `D-2026-12-24-zn-binder-cluster-amend1`.

| 기계 | 종 | 어림 (시간) |
|---|---|---|
| hit2 | zn_paa3rr_m — 주 숫자의 종 [Zn(H₂O)₅ · 가운데 –COO⁻ 토막 (n 3)]⁺ | 39 (23 – 73) |
| gabia | i3 (기준 I₃⁻) · paa1_h · i3_paa1_h · zn_paa1_m · zn_paa1_h | 38 (23 – 61) |
| kgy | paa1_m · i3_paa1_m · paa3rr_m | 33 (23 – 54) |

- 종 하나는 한 기계에서 끝까지 돌아요 (개정 1). 가장 긴 종 하나가 hit2 에서 39 시간쯤이라 셋이면 충분해요. ibb 는 다음 묶음부터 써요 — 이 묶음에서는 하루 반이 하루 조금 넘게로 줄 뿐이에요.
- 어림은 `tools/zn/zn_cost.py` 의 것이고 세 배쯤 틀릴 수 있어요. **잰 값 (12-25)**: hit2 17.1 시간 (어림의 0.44 배) · gabia 17.1 시간 (0.45 배).

## 시작하는 줄 — 기계마다 하나

세웠거나 꺼진 뒤 이어 돌릴 때도 **같은 줄**이에요. 끝난 잡은 다시 안 돌아요.

**hit2**

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn2_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2_start.sh > $F && echo "2f1e66011afa1b65d68137eb5a7b4582d33dd5291c1e1fd243e3c9a509d0e645  $F" | sha256sum -c --quiet - && bash $F hit2 || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

**gabia** — 처음 한 번은 물 넷과 I₂ 를 돌려 hit2 의 에너지와 맞댄 뒤에 시작해요 (2 분쯤).

```bash
set +H; M=/data/work/repo; F=/data/work/zn2_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2_start.sh > $F && echo "2f1e66011afa1b65d68137eb5a7b4582d33dd5291c1e1fd243e3c9a509d0e645  $F" | sha256sum -c --quiet - && bash $F gabia || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

**kgy**

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn2_start.sh; mkdir -p $HOME/work && git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2_start.sh > $F && echo "2f1e66011afa1b65d68137eb5a7b4582d33dd5291c1e1fd243e3c9a509d0e645  $F" | sha256sum -c --quiet - && bash $F kgy || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

## 보는 줄

hit2 · kgy:

```bash
watch -n 30 'bash $HOME/work/runs/zn2a_2026_12_24/watch.sh'
```

gabia:

```bash
watch -n 30 'bash /data/work/runs/zn2a_2026_12_24/watch.sh'
```

## 바쁜 기계 — 걸어 두기 · 랭크 다시 잡기

랭크 수는 시작할 때 한 번 정해지고 끝까지 안 바뀌어요. 바쁠 때 시작하면 적은 랭크로 하루 반을 돌아요.

**kgy — 걸어 두기.** 12-24 20:31 에 시작 줄이 `기계가 바쁘다` 로 멈췄어요 (물리 코어 8 · 부하 4.2 → 남는 코어 2 · 최소 3). 이 줄은 Li₂S 띠틈 잡 (tmux `li2s_s08`) 이 끝나고 5 분 뒤에 저절로 시작해요. 그때도 바쁘면 10 분마다 다시 봐요 (이틀까지).

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn2_start.sh; W=$HOME/work/zn2_wait.sh; mkdir -p $HOME/work && git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn2_start.sh > $F && git -C $M show FETCH_HEAD:tools/zn/zn2_wait.sh > $W && echo "dcf869df1f043f9a58f210af58c0bd7a771e6a1710b43a50c249d88f80b44cd6  $W" | sha256sum -c --quiet - && bash $W kgy || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 프로그램은 건드리지 않았다)"
```

보는 줄 (기다리는 동안은 까닭을, 시작한 뒤에는 계산 화면을 보여 줘요 · 푸는 줄은 끝의 `watch` 를 `off` 로 바꾼 `bash $HOME/work/zn2_wait.sh kgy off`):

```bash
watch -n 30 'bash $HOME/work/zn2_wait.sh kgy watch'
```

**gabia — 랭크 다시 잡기.** 처음 시작할 때 도는 점검 (물 넷 · I₂) 이 부하를 올려 놓은 순간에 랭크 수가 정해져서 다섯으로 시작했어요 (12-24 20:33 화면). 비켜서 쓸 코어는 일곱쯤이에요. 이 줄은 세우고 3 분 기다렸다가 다시 시작해요. 점검은 되풀이하지 않고, 끝난 잡은 남고, 돌던 잡 하나만 처음부터 돌아요.

```bash
bash /data/work/zn2_start.sh gabia stop && sleep 180 && bash /data/work/zn2_start.sh gabia
```

## 올리기 · 세우기

러너 줄이 `끝` 이나 `멈춤` 이 되면 올려요. 세우기는 기계를 꺼야 할 때만 써요 — 돌던 잡 하나는 버려지고 (그 잡만 다음에 처음부터) 끝난 잡은 남아요.

| 기계 | 올리기 (GitHub 아이디 · 토큰을 물어요) | 세우기 |
|---|---|---|
| hit2 | `bash $HOME/work/zn2_start.sh hit2 upload` | `bash $HOME/work/zn2_start.sh hit2 stop` |
| gabia | `bash /data/work/zn2_start.sh gabia upload` | `bash /data/work/zn2_start.sh gabia stop` |
| kgy | `bash $HOME/work/zn2_start.sh kgy upload` | `bash $HOME/work/zn2_start.sh kgy stop` |

- 올리기는 출력 · 구조 · 영수증만 골라 이름과 폴더를 가린 뒤 `db/raw/zn_step2a_2026_12_24/<기계>_<시각>` 에 올려요. 출력은 눌러서 올려요 (실측 1/14). 파동함수 같은 큰 파일은 그 기계에 둬요.
- 다시 붙여도 안전해요 — 같은 내용이 이미 있으면 올리지 않아요. `저장소가 앞으로 갔다` · `아이디나 토큰이 안 맞는다` 가 나오면 같은 줄을 한 번 더 붙여요.

## 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step2a_2026_12_24/<런> --to <새 폴더>          (기계마다)
python3 tools/zn/zn_funnel.py read db/inputs/zn_step2a_2026_12_24 --work <푼 폴더> <푼 폴더> … [--json <파일>]
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `tmux zn2 가 이미 있다` | 벌써 돌고 있어요. 보는 줄을 붙여요 |
| `기계가 바쁘다` | 다른 계산이 코어를 쓰고 있어요. 위의 걸어 두기 줄을 붙이거나, 그것이 끝난 뒤 같은 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `hit2 와 다르다` | gabia 의 ORCA 가 다른 값을 내요. 화면을 보내 주세요 — 그 종은 다른 기계로 옮겨요 |
| `아직 돌고 있다` | 올리는 줄을 일찍 붙였어요. 끝난 뒤 다시 붙여요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 앞에 `RETRY=1` 을 넣어 다시 붙여요 |

## 못 하는 것

- 시작 줄이 `✅ 돌고 있다` 라고 해도 드물게 (러너가 `기계가 바쁘다` 를 남기고 꺼지는 0.1 초 사이에 보면) 틀릴 수 있어요. 보는 줄에서 `러너     도는 중` 인지 한 번 확인해요. 걸어 두기는 5 초 뒤에 다시 확인하고 시작으로 적어요. 시작 스크립트는 지금 지문이 걸려 있어 첫 묶음이 끝난 뒤에 고쳐요.
- 화면의 `CPU … 합계` 가 잠깐 음수로 나올 수 있어요. 잡이 바뀌는 순간에 재서 그래요. 계산과는 상관없어요.
- 진짜 ORCA 6.1.1 의 단일점만 · 진동만 한 출력은 이 줄로 처음 봐요. 글자 꼴이 도구가 아는 것과 다르면 첫 잡에서 멈추고 까닭을 말해요.
- 두 기계에 같은 종을 돌리는 것은 못 막아요. 위 표대로 기계 이름만 맞춰 붙이면 겹치지 않아요.
- 꺼진 잡을 중간에서 잇지 않아요. 그 잡 하나 (길면 두세 시간) 만 처음부터 다시 돌아요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn2_start.py`).
