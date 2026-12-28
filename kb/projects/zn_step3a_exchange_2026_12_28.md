---
title: "Zn 배터리 3 단계 앞부분 — 물 하나를 황산 이온 · –COO⁻ · 셀룰로스로 바꾸기 (kgy)"
date: 2026-12-28
updated: 2026-12-28
tags: [zn-battery, Zn 배터리, orca, kgy, cpu, exchange, runbook]
status: kgy 에 걸었다 (12-28 14:35) · 결과 0 건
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

# 3 단계 앞부분 — 사슬 길이와 상관없는 종 아홉

채정이 부탁한 네 가지 가운데 첫째 (교환 에너지) 의 앞부분이에요. Zn²⁺ 를 둘러싼 물 하나가 바인더로 바뀔 때 에너지가 얼마나 오르내리는지를 재요.
본 비교 (PAA 와 PVDF) 는 PAA 사슬 길이가 정해져야 할 수 있어요. 여기 있는 아홉은 사슬 길이가 어떻게 정해지든 그대로 쓰는 것들이라 먼저 돌려요.
정의와 읽는 규칙은 결과가 하나도 없을 때 적어 뒀어요 (`db/properties/zn_step3a_exchange_prereg_2026_12_28.json` · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` 2 절 ①). 허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md`.

- **kgy 에 걸려 있어요** (12-28 14:35). CPU 에서 도는 둘째 묶음이 끝나기를 기다렸다가 5 분 뒤에 저절로 시작해요. 도는 것은 건드리지 않아요.
- 원래 계획은 사슬 길이를 정한 뒤였는데, 이 아홉만 먼저 돌리기로 했어요 (사용자 12-28 · `D-2026-12-28-zn-binder-cluster-amend5`).
- GPU 는 안 써요. 어림 사흘 (75 시간) 쯤 걸려요. 지금 kgy 에서 도는 종에서 잰 시간을 구조 크기로 늘려 잡은 것이라 반이거나 두 배일 수 있어요. 그 시간의 3 분의 2 가 셀룰로스예요. 황산 이온이 먼저 돌아요 (열 시간쯤).

## 1. 무엇을 재나

| 무엇 | 식 | 왜 |
|---|---|---|
| 황산 이온의 짝 | [Zn(H₂O)₆]·SO₄ → [Zn(H₂O)₅(SO₄)]·H₂O | 실험이 있다. 포화 ZnSO₄ 용액에서 황산 이온이 Zn 에 바로 붙은 쌍과 물을 사이에 둔 쌍이 44 대 56 이라 (Raman), 이 차는 0 근처여야 한다. 우리 방법이 음이온의 산소를 물보다 얼마나 더 좋아하는지를 여기서 본다 |
| –COO⁻ 의 짝 | [Zn(H₂O)₆]·RCOO → [Zn(H₂O)₅(RCOO)]·H₂O | 같은 식이라 황산 이온과 나란히 놓을 수 있다 |
| 셀룰로스 | [Zn(H₂O)₆]²⁺ + 셀룰로스 토막 → [Zn(H₂O)₅(토막)]²⁺ + H₂O | 두 분리막에 똑같이 있는 바탕이다. 표의 기준 한 줄이 된다 |
| 물 둘을 단 –COO⁻ | [Zn(H₂O)₆]²⁺ + RCOO⁻·2H₂O → [Zn(H₂O)₅(RCOO)]⁺ + 3 H₂O | 맨 음이온을 연속 용매가 덜 안정하게 보는 몫을 가늠한다 (카드 4b 의 곁 계산 1) |

RCOO⁻ = 아이소부티르산 이온 (PAA 사슬 1). 이 에너지는 앞 상태와 뒤 상태의 차예요. 장벽이 아니에요.

## 2. 돌리는 종 — 아홉

| 이름 | 무엇 |
|---|---|
| `so4_w5` · `so4` | 황산 이온이 바로 붙은 [Zn(H₂O)₅(SO₄)] · 맨 황산 이온 |
| `so4_w6x` · `so4_w5_out1` | 물을 사이에 둔 쌍 · 바로 붙고 밀려난 물이 둘째 껍질에 남은 것 |
| `coo_w6x` · `coo_w5_out1` | –COO⁻ 로 같은 짝 |
| `coo_aq2` | 물 둘을 단 –COO⁻ |
| `cell_w5` · `cell` | 셀룰로스 토막이 산소 하나로 붙은 [Zn(H₂O)₅(토막)]²⁺ · 맨 토막 |

셀룰로스 토막은 고리 둘짜리 (메틸 4-O-메틸-β-셀로비오사이드) 예요. 두 고리가 결정 셀룰로스처럼 의자 꼴인 것만 시작으로 썼어요.
시작은 묶음 둘에서 Zn 이 있는 종은 480 개씩, 없는 종은 120 개씩 놓고 xTB 로 줄 세워 묶음마다 24 개까지 넘겼어요 (기록 `db/raw/zn_step3a_starts_2026_12_28`). ORCA 는 두 고르기를 다 돌려요. 고른 구조 하나에는 Zn 반지름을 1.39 Å 로 바꾼 단일점과 ωB97X-D4 단일점을 붙여요.

## 3. 말하는 규칙 — 결과 전에 정했다

- **황산 이온**: 조성이 같은 식의 ΔG 가 0 근처 (0.10 eV 안 · 훑기 폭이 더 넓으면 그 폭 안) 면 '잰 비와 어긋나지 않는다' 예요. 밖이면 우리 방법이 음이온의 산소를 그만큼 더 (덜) 좋아하는 거예요. 값을 옮겨 맞추지는 않아요. –COO⁻ 가 낀 문장은 그만큼 옮겨도 그대로일 때만 써요.
- **–COO⁻ 와 황산 이온의 순서**는 차가 문턱보다 크고, ΔE 와 ΔG · Zn 반지름 둘 · 범함수 둘에서 부호가 다 같을 때만 말해요.
- **셀룰로스**는 표의 한 줄이에요. PAA · PVDF 와 견주는 말은 3 단계의 나머지가 모인 뒤에 해요.

## 4. 붙이는 줄 — kgy

시작하는 줄이에요. 세웠거나 꺼진 뒤 이어 돌릴 때도 같은 줄이에요. 끝난 잡은 다시 안 돌아요. 이 기계에서 도는 둘째 묶음 (`zn2d`) 이 아직이면 걸어 두고, 끝나면 저절로 시작해요. GPU 에서 도는 Li₂S 는 건드리지 않아요.

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/zn3a_start.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/zn/zn3a_start.sh > $F && echo "90804d8065ff266d5c09e07b51e5ec0ddc06ec84f060886d8c02e407353827ed  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

보는 줄이에요.

```bash
watch -n 30 'bash $HOME/work/zn3a_start.sh watch'
```

올리는 줄이에요. 러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
bash $HOME/work/zn3a_start.sh upload
```

세우는 줄이에요.

```bash
bash $HOME/work/zn3a_start.sh stop
```

## 5. 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/zn/zn_collect.py --unpack db/raw/zn_step3a_2026_12_28/<런> --to <새 폴더>
python3 tools/zn/zn_bind.py read db/inputs/zn_step3a_2026_12_28 --work <푼 폴더> [--step4 <4 단계의 판독 JSON>] --json <파일>
```

판독기가 교환의 표와 황산 이온 · –COO⁻ 의 말을 찍어요. 물 여섯 · 물 하나 · –COO⁻ 착물의 확인 값 (Zn 반지름 · 혼성) 은 4 단계에서 내니까 그 판독 JSON 을 같이 줘요.

## 6. 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `둘째 묶음 (tmux zn2d) 이 아직 돈다` | 기다리는 중이에요. 할 일이 없어요 |
| `끝나지 않은 채 꺼져 있다` | 둘째 묶음이 멈췄어요. `zn2d` 의 보는 줄 화면을 보내 주세요. 그 묶음이 이어져 끝나면 이것도 저절로 시작해요 |
| `이미 걸려 있다` | 벌써 붙인 줄이에요. 보는 줄을 붙여요 |
| `지문이나 비준이 안 맞는다` | 저장소의 도구가 이 줄과 달라졌어요. 새 줄을 드릴게요 |
| `못 냄` | 확인 잡의 낱말을 ORCA 가 안 받았어요. 그 칸만 비우고 나머지는 이어 돌아요. 할 일이 없어요 |
| `러너가 멈췄다` | 바로 위의 ⛔ 줄이 까닭이에요. 메모리 · 통신처럼 기계 탓이면 시작하는 줄의 `bash $F` 를 `RETRY=1 bash $F` 로 바꿔 붙여요 |

## 7. 못 하는 것

- PAA 와 PVDF 의 비교는 여기 없어요. 사슬 길이를 읽은 뒤 따로 만들어요.
- 셀룰로스의 결정 표면이나 산화된 셀룰로스는 보지 않아요.
- 시험은 가짜 기계 (진짜 tmux · 옛 git 2.25.1 · 파이썬 3.8 · 가짜 ORCA) 에서만 했어요 (`tools/zn/test_zn4_start.py --line=3a`).
