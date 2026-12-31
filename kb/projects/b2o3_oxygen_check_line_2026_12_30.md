---
title: "B2O3 산소 자리의 확인 계산 — gabia 에서 UMA 와 DFT 를 차례로 도는 줄"
date: 2026-12-30
updated: 2026-12-31
tags: [b2o3, oxygen-position, uma, qe, gabia, runbook]
status: ✅ 끝 (12-31 11:13 · GPU 18.8 시간 · 올라옴 294cae1c3) · 판독 db/properties/b2o3_oxygen_check_reading_2026_12_31.json
kind: runbook
system: B2O3 를 넣은 LPSCl1.6 (Li58P8B2S41O3Cl16 · 128 원자)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# B₂O₃ 산소 자리의 확인 계산을 gabia 에서 도는 줄

> ✅ **12-31 끝났고 읽었어요.** 6월 구조의 셀에서 같은 과정을 거치게 했을 때, 산소 셋이 B 옆인 구조가 B₂O₃ 하나당 **0.60 eV 낮아요** (산소 하나당 0.20 eV · 합성 온도의 열에너지 0.07 eV). 판독 `db/properties/b2o3_oxygen_check_reading_2026_12_31.json` · 구조 `db/structures/b2o3_oxygen_check_2026_12_31`.
> 원고의 "산소 자리를 DFT 로 확인했다" 는 문장은 쓸 수 없어요. 12-30 에 적어 둔 두 문장으로 바꿔요 (`kb/papers/b2o3_bo_lpsc16_methods_2026_10_20.md`). 6월 구조의 값은 "산소가 P 에 붙은 모델에서 계산했다" 고 적어요. B 자리의 결론은 그대로예요. 이 줄은 이제 붙이지 않아요.

원고의 모델 (6월 구조) 은 산소 셋이 P 에 붙어 있어요. 산소가 B 에 붙은 구조를 **6월 구조와 같은 과정** 으로 만들어서, 어느 쪽이 얼마나 낮은지 DFT 로 견줘요. 산소만 옮긴 구조는 거친 과정이 달라서 그대로는 견줄 수 없어요 (사용자 12-30).
카드 (결과 전에 정한 규칙) `db/properties/b2o3_oxygen_check_estimand_2026_12_30.json` · 구동기 `tools/doping/b2o3_o_check.py` · 왜 하나 `db/properties/b2o3_oxygen_position_audit_2026_12_30.json`.

| 차례 | 하는 일 | 어림 (GPU 시간) |
|---|---|---|
| ① 훑기 | 산소 셋을 놓는 8,400 가지쯤을 UMA 로 줄 세우고 낮은 90 개를 이완해요 | 1 |
| ② 어닐 | 낮은 것 열둘을 6월과 같은 어닐 (500 K · 65 ps) 로 풀어 줘요 | 4 – 7 |
| ③ 되돌림 | 두 꼴을 서로의 Li 배치에서 한 번 더 찾아요 (이완 50 · 어닐 4) | 2 – 3 |
| ④ DFT | 6월 구조와 가장 낮은 구조 하나에서 넷을 이완해요 | 2 – 14 |

- 모두 9 – 25 시간쯤으로 봐요. **48 시간에 닿으면 멈추고 여쭤요.**
- GPU 를 써요. CPU 에서 도는 Zn 계산과는 같이 돌아도 돼요 (이쪽은 코어 서넛을 써요).
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 끝난 것은 두고 이어서 돌아요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=/data/work/repo; F=/data/work/b2o3_o_check_gabia.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/b2o3_o_check_gabia.sh > $F && echo "e2cac6caf2824886ac225110a356c6c6245e4e920cb50706a2a83553172ea0d5  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

1 – 3 분 기다리면 `✅ 시작했다` 가 나와요. 그 사이에 지문 · 승인 · 유사퍼텐셜을 보고, UMA 를 한 번 · pw.x 를 두 번 돌려 봐요 (검사용 · 결과로 안 써요).
`전하 옮기기는 쓰지 않는다` 가 나와도 그대로 두면 돼요. 조금 느릴 뿐 답은 같아요.

## watch

```bash
watch -n 30 'bash /data/work/b2o3_o_check_gabia.sh watch'
```

에너지는 화면에 안 나와요. 지금 단계와 남은 과제 수, 구조마다 단일점을 몇 번 했는지, 쓴 시간이 나와요.

## 올리기

상태가 `[끝]` 이나 `[멈춤]` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요.

```bash
set +H; F=/data/work/b2o3_o_check_gabia.sh; echo "e2cac6caf2824886ac225110a356c6c6245e4e920cb50706a2a83553172ea0d5  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash /data/work/b2o3_o_check_gabia.sh stop
```

돌던 UMA 과제 셋이나 단일점 하나는 다음에 처음부터 다시 해요. 어닐 하나가 한두 시간이라, 급하지 않으면 끝날 때까지 두는 편이 나아요.

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux ocheck 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `남은 메모리가 모자란다` | CPU 에서 도는 계산이 메모리를 많이 쓰고 있어요. 화면을 보내 주세요 |
| `GPU 가 비기를 기다린다` | 다른 계산이 GPU 를 쓰고 있어요. 비면 저절로 이어져요 (6 시간 안) |
| `문 앞 확인` | UMA 가 11월과 다른 에너지를 냈어요. 화면을 보내 주세요 |
| `앞데우기 끝` | 첫 계산의 앞부분이 끝났다는 말이에요. 저절로 이어져요 |
| `SCF 가 수렴하지 않았다 — 다시 한다` | 섞는 법을 바꿔 저절로 다시 해요. 할 일이 없어요 |
| `[멈춤] GPU 시간이 상한` | 48 시간에 닿았어요. 올리는 줄을 붙이고 알려 주세요 |
| `비준이나 입력이 안 맞는다` | 파일이 달라요. 시작하지 않았어요. 화면을 보내 주세요 |

## 올라온 뒤 저장소에서

```
python3 tools/doping/b2o3_o_check.py read --inp db/inputs/b2o3_o_check_2026_12_30 --raw db/raw/b2o3_o_check_2026_12_30/gabia_<날짜> --json <쓸 곳>
```

pw.x 출력에서 값을 다시 읽어 기록과 견주고, 카드에 미리 적은 문장 가운데 하나를 골라요.

## DFT 이완을 짧게 하는 법

지난 DFT 이완은 구조 하나에 15 시간에서 열흘이 걸렸어요. 여기서는 DFT 를 한 번 푼 다음, 그 자리의 힘이 DFT 와 같아지도록 UMA 를 기울여서 다음 자리를 찾아요. 그 자리에서 DFT 를 다시 풀고, 더 내려갈 양이 0.015 eV 아래로 어림될 때까지 되풀이해요. 적는 에너지는 늘 DFT 의 것이에요. 이 길이 맞는지는 지난 이완 아홉으로 함께 재요. 공개된 작은 퍼텐셜 (MACE-OMAT) 로 미리 재 보니, 첫 단일점 하나만으로도 내려갈 양을 여섯은 0.05 eV 안쪽으로, 셋은 0.08 – 0.20 eV 안으로 맞혔어요 (진짜 0.09 – 0.71 eV). 둘째 단일점부터는 그 차이를 배워서 고쳐요.

DFT 한 번도 짧아졌어요. 이 셀은 한쪽으로 70 Å 이라 12월의 방법으로는 첫 계산이 백 번 넘게, 이완 걸음마다 쉰 번 안팎을 되풀이했어요. 그 대부분이 느린 꼬리였어요. 이제는 처음 열다섯 번만 12월의 섞기로 풀고 나머지는 다른 섞기로 풀어요. 구조가 바뀔 때는 앞의 전하를 원자를 따라 옮겨서 시작해요 (pw.x 가 이완할 때 스스로 하는 셈과 같아요).

| 한쪽이 70 Å 인 시험 셀 (진짜 pw.x 7.4 · CPU · 검사용) | SCF 반복 | 에너지 (Ry) |
|---|---|---|
| 원자 전하에서 · local-TF 0.2 (12월의 방법) | 130 번에도 안 끝남 | — |
| 원자 전하에서 · 처음 36 번만 local-TF, 그다음 plain 0.3 | 36 + 11 | (다른 좌표) |
| 앞의 전하를 그대로 · plain 0.3 | 29 | −3675.53807266 |
| 앞의 전하를 옮겨서 · plain 0.3 | 12 | −3675.53807266 |

## 못 하는 것

- 산소가 B 에 붙는지 P 에 붙는지를 일반으로 말하지 못해요. 6월 구조의 바탕 하나 위에서만 견줘요.
- 찾은 배치가 진짜 가장 낮은 것인지는 몰라요. 되돌림에서 더 내려간 양을 옆에 적어요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 장난감 퍼텐셜) 에서 했어요 (`tools/doping/test_b2o3_o_check_gabia.py`). 진짜 GPU 에서의 시간과 메모리는 gabia 에서 처음 봐요.
