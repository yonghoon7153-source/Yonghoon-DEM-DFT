---
title: "Zn 배터리 — 셀룰로스 두 종과 I₃⁻ 가 붙은 네 종을 ibb 의 CPU 에서"
date: 2026-12-29
updated: 2026-12-31
tags: [zn-battery, Zn 배터리, orca, ibb, slurm, cpu, exchange, runbook]
status: ✅ 끝 — 셀룰로스 두 종 (12-30 09:07) 과 I₃⁻ 네 종 (12-31 16:03 – 16:10 · cc1075020 · e60942d46 · 3a749615d · 05f84bacc) 이 다 올라왔다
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

# 셀룰로스 두 종과 I₃⁻ 가 붙은 네 종을 ibb CPU 에서

사용자 12-29 *'ibb cpu도 사용가능한거니까 Zn 시뮬 관련해서 참고해용'*. 3 단계 앞부분의 아홉 종은 kgy 에 걸려 있는데, 그 시간의 3 분의 2 가 셀룰로스 두 종이에요. 그 둘만 ibb 로 가져와서 같이 돌려요.
바뀌는 것은 도는 곳뿐이에요 (`D-2026-12-29-zn-binder-cluster-amend6`). 시작 구조 · 방법 · 읽는 규칙은 그대로예요 (`db/properties/zn_step3a_exchange_prereg_2026_12_28.json` · 세트 `db/inputs/zn_step3a_2026_12_28`).

**더한 네 종 (개정 7 · `D-2026-12-29-zn-binder-cluster-amend7`)**: 2 단계에서 I₃⁻ 가 붙은 네 종의 시작 구조를 잘못 추린 것을 찾아, 새로 찾은 구조로 한 번 더 돌려요. 까닭과 규칙은 `kb/projects/zn_step2f_iodide_starts_2026_12_29.md`, 세트는 `db/inputs/zn_step2f_2026_12_29`, 도구는 `tools/zn/zn_again.py` 예요. 셀룰로스 잡과 같은 스크립트에 줄만 넷 더했어요. 두 줄로 돌아요: `cell` 이 끝난 줄에서 c 다음 e, `cell_w5` 가 끝난 줄에서 d 다음 f.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · kgy 의 줄 `kb/projects/zn_step3a_exchange_2026_12_28.md` · ibb 점검 `kb/projects/zn_step2_ibb_check_2026_12_24.md`.

| 잡 | 종 | 어림 (시간) |
|---|---|---|
| zn3_a | cell_w5 — 셀룰로스 토막이 아연에 붙은 것 (원자 67 개) | 28 – 65 |
| zn3_b | cell — 맨 셀룰로스 토막 (원자 51 개) | 10 – 20 (잰 것 6.0) |
| zn3_c | i3_paa3rr_m — I₃⁻ 가 붙은 PAA 토막 (단위 셋 · 가운데 –COO⁻) | 13 – 22 |
| zn3_d | i3_paa3rr_h — 위와 같고 셋 다 –COOH | 9 – 15 |
| zn3_e | i3_paa2r_m — 단위 둘 · 하나가 –COO⁻ | 6 – 11 |
| zn3_f | i3_paa2r_h — 단위 둘 · 둘 다 –COOH | 6 – 11 |

- 잡마다 작업 열 (Slurm 칸 스물) · 메모리 64 GB 예요. 둘이 같이 돌아 칸 마흔이고 DEM 몫 스물이 남아요. GPU 는 안 써요.
- 셀룰로스의 어림: 아래쪽은 kgy 의 어림 (아홉 종 75 시간) 을 구조 크기로 나눈 것이고, 위쪽은 gabia 에서 끝난 종 (원자 38 개까지) 의 이완 한 바퀴 시간을 원자 67 개로 늘린 거예요.
- I₃⁻ 네 종의 어림은 같은 종이 hit2 와 kgy 에서 걸린 시간 (10.5 – 21.3) 에서 나왔어요. 넷이 다 끝나는 때는 12-31 낮쯤이에요.
- **kgy 는 나머지 일곱 종 (황산 이온 · –COO⁻) 만 맡아요.** 거기 걸린 줄은 아홉 종을 차례로 돌고 셀룰로스가 맨 뒤예요. 일곱이 끝나면 kgy 에서 세우는 줄과 올리는 줄을 붙여요. 늦게 세워도 잘못되는 것은 없어요 — kgy 가 셀룰로스를 겹쳐 돌 뿐이고, 읽을 때 셀룰로스는 ibb 것만 써요.

## 제출하는 줄 — ibb 로그인 노드

꺼졌거나 시간 한도에 걸린 뒤 이어 돌릴 때도 **같은 줄**이에요. 큐에 있는 잡은 또 내지 않고, 끝난 계산은 다시 안 돌아요.

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/zn3_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn3_ibb.sh > $F && echo "44c925fb0166420fe6863ec26ab345b85065881be561fe71e1f1cf52afd2dfe9  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (다른 잡은 건드리지 않았다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/runs/zn3_ibb_2026_12_29/watch.sh'
```

## 올리는 줄

잡 하나가 끝날 때마다 붙여도 되고 다 끝난 뒤 한 번에 붙여도 돼요. 큐에 있는 잡은 건너뛰어요. 잡마다 GitHub 아이디와 토큰을 물어요. 끝나는 대로 붙여요.

```bash
bash $HOME/work/zn3_ibb.sh upload
```

- 출력 · 구조 · 영수증만 골라 이름과 폴더를 가린 뒤 세트마다의 폴더에 올려요: 셀룰로스는 `db/raw/zn_step3a_2026_12_28/ibb<잡>_<시각>`, I₃⁻ 네 종은 `db/raw/zn_step2f_2026_12_29/ibb<잡>_<시각>`. 계산 노드의 이름도 가려요.

## 거두는 줄

자리를 비워야 할 때만 써요. 돌던 계산 하나씩은 버려지고 끝난 계산은 남아요.

```bash
bash $HOME/work/zn3_ibb.sh stop
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `이미 큐에 있다` | 벌써 냈어요. 보는 줄을 붙여요 |
| `기다리는 중 (Priority)` · `(Resources)` | 자리가 나면 저절로 시작해요. 할 일이 없어요 |
| `시간 한도에 걸려 시작하지 않는다` | 화면을 보내 주세요 — 한도를 줄인 줄을 드려요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `다시 붙이지 말고` | 잡이 들어갔는지 모르는 상태예요. 화면을 보내 주세요 |
| `큐에 없다 (끝났거나 꺼졌다)` | 러너 줄이 `끝` 이면 올리는 줄을, `멈춤` 이나 `사라짐` 이면 제출하는 줄을 다시 붙여요 |

러너 줄이 `멈춤` 이고 까닭이 메모리 · 통신처럼 기계 탓이면 제출하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요.

## 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step3a_2026_12_28/<런> --to <새 폴더>          (ibb 의 잡 둘 · kgy — kgy 에서 푼 폴더에서는 cell_w5 와 cell 을 뺀다)
python3 tools/zn/zn_bind.py read db/inputs/zn_step3a_2026_12_28 --work <푼 kgy> <푼 ibb a> <푼 ibb b> [--step4 <4 단계의 판독 JSON>] --json <파일>
```

I₃⁻ 네 종은 잡 넷을 다 푼 뒤 한 번에 읽어요. 그 JSON 을 2 단계의 다른 세트 셋과 함께 `zn_chain.py read` 에 넣으면 종마다 가장 낮은 G 를 골라 줘요.

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step2f_2026_12_29/<런> --to <새 폴더>          (잡마다)
python3 tools/zn/zn_again.py read db/inputs/zn_step2f_2026_12_29 --work <푼 넷> --json <파일>
```

## 못 하는 것

- 셀룰로스 착물 (원자 67 개) 의 진짜 시간과 메모리는 첫 화면에서 봐요. ibb 에서는 원자 19 개까지만 재 봤어요.
- 자리가 언제 나는지는 Slurm 이 정해요.
- 시험은 가짜 ibb (가짜 Slurm · ORCA) 에서만 했어요 (`tools/zn/test_zn3_ibb.py`).

## 돌린 기록

- 2026-12-29 14:51:59 — 사용자가 시작 줄을 붙였다 (개정 6 active). 잡 445343 `zn3_a` = `cell_w5` · 445344 `zn3_b` = `cell` · 칸 20 씩 · 한도 7 일. 14:52:05 화면: 둘 다 돈다.
- 2026-12-30 09:24 — 사용자가 I₃⁻ 네 종의 시작 줄을 붙였다 (개정 7 active). 잡 447682 `zn3_c` = `i3_paa3rr_m` → 447684 `zn3_e` = `i3_paa2r_m` · 447683 `zn3_d` = `i3_paa3rr_h` → 447685 `zn3_f` = `i3_paa2r_h` (뒤의 것은 앞이 끝나면 저절로 시작). 09:59 화면: 앞의 둘이 돈다.
- ibb 의 기간은 기본으로 이어진다 (사용자 12-29 *'이거는 기본 시간 연장이라서 걱정 안해도돼'*).
