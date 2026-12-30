---
title: "Zn 배터리 3 단계 나머지 — 물 하나를 PVDF · PAA 로 바꾸기 (hit2 · gabia)"
date: 2026-12-30
updated: 2026-12-30
tags: [zn-battery, Zn 배터리, orca, hit2, gabia, cpu, exchange, binder, runbook]
status: 줄 나감 · 결과 0 건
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

# 3 단계 나머지 — PVDF 와 PAA 가운데 어느 쪽이 물을 더 쉽게 밀어내나

채정이 부탁한 네 가지 가운데 첫째 (교환 에너지) 의 본 비교예요. 분리막의 코팅 바인더를 PVDF 에서 PAA 로 바꿨을 때, Zn²⁺ 를 둘러싼 물 하나를 바인더로 바꾸는 것이 얼마나 유리해지는지를 재요.
PAA 의 사슬 길이는 아직 판정 전이에요. 넷을 더 계산하게 되더라도, 셋에서 넷으로 늘릴 때의 변화가 문턱 안이면 답은 셋이에요. 그래서 셋의 종을 먼저 돌려요 (`db/governance/decisions.json` 의 `D-2026-12-30-zn-binder-cluster-amend8`). 값은 길이의 판정이 난 뒤에 읽어요. 정의와 순서를 말하는 여섯 조건은 결과가 하나도 없을 때 적어 뒀어요 (`db/properties/zn_step3b_binder_order_prereg_2026_12_28.json` · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` 2 절 ①). 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md`.

- 두 기계에 나눠 걸어요. **hit2 는 본 비교 (PVDF · PAA)**, **gabia 는 곁줄 (이웃한 –COO⁻ 둘)** 이에요. 기계마다 줄이 달라요.
- 앞에 걸어 둔 계산이 아직 돌고 있으면 기다렸다가 저절로 시작해요. 도는 것은 건드리지 않아요.
- GPU 는 안 써요. 어림은 hit2 65 시간 · gabia 58 시간이에요. 전에 잰 시간을 구조 크기로 늘려 잡은 것이라 반이거나 두 배일 수 있어요.

## 1. 무엇을 재나

| 무엇 | 식 | 왜 |
|---|---|---|
| 바인더 하나 | [Zn(H₂O)₆]²⁺ + 토막 → [Zn(H₂O)₅(토막)] + H₂O | 카드의 주 숫자예요. PVDF 와 PAA (산 꼴 · –COO⁻ 꼴) 를 같은 식으로 견줘요 |
| 이웃한 –COO⁻ 둘 | [Zn(H₂O)₆]²⁺ + 토막 → [Zn(H₂O)₄(토막)] + 2 H₂O | PAA 는 한 사슬의 두 자리가 Zn 하나를 같이 잡을 수 있어요. 물이 둘 나오는 식이라 표에 따로 실어요 |

이 에너지는 앞 상태와 뒤 상태의 차예요. 장벽도, 붙는 힘도 아니에요.

## 2. 돌리는 종 — 열넷

| 이름 | 무엇 | 기계 |
|---|---|---|
| `paa3rr_m` · `zn_paa3rr_m` · `paa3rr_h` · `zn_paa3rr_h` | 2 단계에서 이미 구한 PAA 사슬 3 — 확인 단일점만 붙여요 | hit2 |
| `pvdf_w5` · `pvdf` | PVDF 토막이 F 하나로 붙은 [Zn(H₂O)₅(토막)]²⁺ · 맨 토막 | hit2 |
| `zn_paa3mm_m` · `paa3mm_m` · `zn_paa3mm_h` · `paa3mm_h` | PAA 사슬 3 의 다른 배열 (–COO⁻ 꼴 · 산 꼴) | hit2 |
| `paa3rr_d_w4` · `paa3rr_d` · `paa3mm_d_w4` · `paa3mm_d` | 이웃한 –COO⁻ 둘이 같이 잡은 것 · 맨 토막 | gabia |

PVDF 토막은 PAA 사슬 3 과 등뼈 탄소 수가 같은 C₇H₁₀F₆ 이에요.
시작은 묶음 둘에서 Zn 이 있는 종은 480 개씩, 없는 종은 120 개씩 놓고 xTB 로 줄 세워 묶음마다 24 개까지 넘겼어요 (기록 `db/raw/zn_step3b_starts_2026_12_29`). ORCA 는 두 고르기를 다 돌려요. 고른 구조 하나에는 Zn 반지름을 1.39 Å 로 바꾼 단일점과 ωB97X-D4 단일점을 붙여요.

## 3. 말하는 규칙 — 결과 전에 정했다

두 바인더의 순서는 아래 여섯이 다 맞을 때만 말해요. 하나라도 어긋나면 '갈리지 않는다' 로 적고 까닭을 붙여요.

1. ΔG 의 차가 0.05 eV 를 넘는다 (–COO⁻ 가 낀 짝은 0.10 eV · 훑기 폭이 더 넓으면 그 폭).
2. ΔE 로 봐도 같은 쪽이다.
3. 다른 범함수 (ωB97X-D4) 로 봐도 같은 쪽이다.
4. Zn 의 반지름을 1.39 Å 로 바꿔도 같은 쪽이고 문턱을 넘는다.
5. –COO⁻ 가 낀 짝은 그 값을 0.38 eV (실험과 어긋난 만큼) 옮겨도, 황산 이온에서 잰 치우침만큼 옮겨도 그대로다.
6. 물 하나를 둘째 껍질로 뺀 셈에서도 같은 쪽이다 — 앞의 다섯을 넘은 짝에만 뒤에 계산한다.

PVDF 의 F 나 PAA 의 C=O 가 이완하는 동안 Zn 에서 떨어져 나가면 에너지를 적지 않고 '첫 껍질에서 떨어진다' 고 적어요.

## 4. 붙이는 줄 — hit2

시작하는 줄이에요. 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이에요. 끝난 잡은 다시 안 돌아요.

```bash
set +H; M=$HOME/work/zn_day1_repo; F=$HOME/work/zn3b_start.sh; git -C $M fetch -q --depth 1 origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn3b_start.sh > $F && echo "76caf13af98da95893403356f32af751b074ae2505f23f8806c6c7513497ce34  $F" | sha256sum -c --quiet - && bash $F hit2 || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash $HOME/work/zn3b_start.sh hit2 watch'
```

올리는 줄이에요. 러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash $HOME/work/zn3b_start.sh hit2 upload
```

세우는 줄이에요.

```bash
bash $HOME/work/zn3b_start.sh hit2 stop
```

## 5. 붙이는 줄 — gabia

시작하는 줄이에요.

```bash
set +H; M=/data/work/repo; F=/data/work/zn3b_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn3b_start.sh > $F && echo "76caf13af98da95893403356f32af751b074ae2505f23f8806c6c7513497ce34  $F" | sha256sum -c --quiet - && bash $F gabia || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash /data/work/zn3b_start.sh gabia watch'
```

올리는 줄이에요.

```bash
bash /data/work/zn3b_start.sh gabia upload
```

세우는 줄이에요.

```bash
bash /data/work/zn3b_start.sh gabia stop
```

## 6. 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step3b_2026_12_30/<런> --to <새 폴더>            (기계마다)
python3 tools/zn/zn_rank.py read db/inputs/zn_step3b_2026_12_30 --work <푼 폴더 둘> --step3a <3 단계 앞부분의 판독 JSON> --step4 <4 단계의 판독 JSON> --chain <사슬 길이의 판독 JSON> --json <파일>
```

판독기가 바인더마다의 값과 짝마다의 말을 찍어요. 앞부분 (황산 이온 · 셀룰로스) 과 4 단계의 판독이 있어야 말이 나와요.

## 7. 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `이 아직 돈다` | 앞에 걸어 둔 계산을 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 앞 계산이 멈췄어요. 그 계산의 보는 줄 화면을 보내 주세요. 그것이 이어져 끝나면 이것도 저절로 시작해요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `못 냄` | 확인 잡의 낱말을 ORCA 가 안 받았어요. 그 칸만 비우고 나머지는 이어 돌아요. 할 일이 없어요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |
| `기계 이름이 없다` | `bash $F` 뒤의 `hit2` 나 `gabia` 가 빠졌어요. 이 문서의 줄을 그대로 다시 붙여요 |

## 8. 못 하는 것

- 토막 하나의 값이에요. 막 전체의 값이나 바인더의 양은 말하지 못해요.
- PAA 에서 –COO⁻ 로 바뀐 몫 (pH) 을 몰라요. 산 꼴과 –COO⁻ 꼴을 따로 적어요.
- 시험은 가짜 기계 (진짜 tmux · 옛 git 2.25.1 · 파이썬 3.8 · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn4_start.py --line=3b-hit2` · `--line=3b-gabia`).
