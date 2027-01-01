---
title: "논문 2 의 금속 자리 계산 — gabia 에서 UMA 와 DFT 를 차례로 도는 줄"
date: 2026-12-29
updated: 2027-01-01
tags: [cascade, paper2, metal-site, uma, qe, gabia, runbook]
status: 눈금과 대조 둘 (Zn · Ge) 까지 읽었다 (01-01) · 이제 S 와 Cl 을 섞은 셀 여덟의 DFT 를 도는 줄이다 (개정 4 · 어림 한 시간 반 · 상한 6 시간)
kind: runbook
system: Li6PS5Cl 에 금속 하나 (P 자리 ↔ Li 자리)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# 논문 2 의 금속 자리 계산을 gabia 에서 도는 줄

Li₆PS₅Cl 에 넣은 금속이 P 자리에 앉는 쪽과 Li 자리에 앉는 쪽 가운데 어느 쪽이 낮은지를 봐요. UMA 로 Li 배치를 찾고 진동을 낸 뒤, 낮은 구조를 DFT 로 이완해 에너지를 내요.
카드 `db/properties/cascade_metal_site_dft_estimand_2026_12_29.json` · 결과 전에 정한 읽는 법과 개정 1 – 4 `db/properties/cascade_metal_site_dft_prereg_2026_12_29.json` · 구동기 `tools/doping/metal_site.py`.

| 차례 | 하는 일 | GPU 시간 |
|---|---|---|
| 눈금 · 대조 (끝났다) | 금속을 넣지 않은 셀 다섯, 그리고 Zn 과 Ge 를 넣은 셀 넷. 결과는 `db/properties/cascade_metal_site_dft_reading_2027_01_01.json` | 잰 것 20.4 |
| **섞은 셀 (이번에 도는 것)** | S 와 Cl 을 두 쌍 맞바꾼 셀 여덟 (Ge · Zn × P 자리 · Li 자리 × 무늬 둘) 을 DFT 로 이완해요 | 1.5 쯤 (어림) |
| 3가 금속 (Al · La · Ga · In · Y) | 안 해요 | — |

- **왜 도나**: Ge 는 S 와 Cl 이 어떻게 섞였느냐에 따라 두 자리의 차가 1.1 – 1.2 eV 바뀌어서 판정이 막혔어요. 그 값은 아직 UMA 로만 센 것이라 DFT 로 다시 재요.
- **읽는 법은 결과 전에 정했어요** (개정 4): DFT 에서도 0.5 eV 넘게 바뀌면 '정돈된 셀 하나로는 자리를 정하지 못한다' 로 닫아요. 0.1 eV 보다 작으면 다시 판정하고, 그 사이면 값만 적고 닫아요.
- GPU 만 써요 (코어 서넛). gabia 의 CPU 에서 도는 Zn 계산 (`zn3b`) 과 같이 돌아도 돼요.
- 섞은 셀에 쓴 시간이 6 시간에 닿기 전에 멈추고 여쭤요. 앞에서 쓴 20.4 시간과 따로 세요.
- 끊겨도 돼요. 같은 시작 줄을 다시 붙이면 끝난 것은 두고 이어서 돌아요.

## 시작 — 이어 돌릴 때도 같은 줄

```bash
set +H; M=/data/work/repo; F=/data/work/metal_site_gabia.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/metal_site_gabia.sh > $F && echo "1e93764e87c663b649badb91acd3710322c1b0e523d5145018dc494c7445af3c  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 계산은 그대로 있다)"
```

1 – 3 분 기다리면 `✅ 시작했다` 가 나와요. 그 사이에 지문 · 승인 · 유사퍼텐셜을 보고, UMA 와 pw.x 를 한 번씩 돌려 봐요 (검사용 · 결과로 안 써요).

**12-29 밤에 줄이 한 번 바뀌었어요.** 20 시 39 분의 첫 시작은 첫 계산 (`LiCl/p0`) 에서 바로 멈췄어요. 입력에 적은 원소 파일의 길이 한 단 짧아서 pw.x 가 파일을 못 찾았어요 (우리 도구의 잘못 · 쓴 GPU 시간 0). 시작 전 확인은 그 폴더보다 한 단 위에서 돌아서 이걸 못 봤어요. 이제 시작 전 확인도 본 계산과 같은 자리에서 돌아요. 계산의 규칙과 수는 그대로예요. 위의 줄을 붙이면 멈춘 계산만 처음부터 다시 하고 이어서 돌아요.

**12-31 저녁에 줄이 또 바뀌었어요 (개정 2).** 눈금 가운데 Li₇PS₆ 의 진동을 3.5 % 늘어난 셀에서 냈던 것을 두 리뷰어가 짚었어요 (우리 잘못이에요). 이제 진동은 셀마다 압력이 없는 부피에서 내요. 못 쓰는 기록이 하나라도 있으면 실행도 멈추고 판독도 말하지 않아요.

**01-01 저녁에 섞은 셀을 도는 줄로 바뀌었어요 (개정 4).** 그날 12 시에 화면에 남은 `[멈춤] Ge_P/z0: 3 번 밀어도 …` 는 틀린 글이었어요 (한 번도 밀지 않았어요 · 개정 3). 위의 줄을 붙이면 그 글이 사라지고, 끝난 계산은 그대로 둔 채 섞은 셀 여덟만 더 돌아요.

## watch

```bash
watch -n 30 'bash /data/work/metal_site_gabia.sh watch'
```

에너지는 화면에 안 나와요. 셀마다 몇 개가 끝났는지, 지금 무엇이 도는지, 쓴 시간이 나와요. 맨 오른쪽 `섞은 셀` 칸이 이번 것이고, 금속 셀마다 2 가 되면 다 된 거예요. 그때 상태가 `[끝] S 와 Cl 을 섞은 셀 여덟이 다 끝났다` 로 바뀌어요.

## 올리기

상태가 `[끝]` 이나 `[멈춤]` 이 되면 붙여요. GitHub 아이디와 토큰을 물어요. 도중에 먼저 보고 싶으면 멈춘 뒤에 올려도 돼요. 나중에 다시 올리면 다른 폴더로 가요.

```bash
set +H; F=/data/work/metal_site_gabia.sh; echo "1e93764e87c663b649badb91acd3710322c1b0e523d5145018dc494c7445af3c  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (올리지 않았다)"
```

## 멈춤

```bash
bash /data/work/metal_site_gabia.sh stop
```

돌던 UMA 과제 셋은 다음에 처음부터 다시 하고, 돌던 DFT 이완은 마지막 구조에서 이어져요.

## 화면에 이런 글이 나오면

| 글 | 뜻과 할 일 |
|---|---|
| `tmux metal 가 이미 있다` | 벌써 돌고 있어요. watch 줄을 붙여요 |
| `남은 메모리가 모자란다` | CPU 에서 도는 계산이 메모리를 많이 쓰고 있어요. 화면을 보내 주세요 |
| `GPU 가 비기를 기다린다` | 다른 계산이 GPU 를 쓰고 있어요. 비면 저절로 이어져요 (6 시간 안) |
| `[끝] S 와 Cl 을 섞은 셀 여덟이 다 끝났다` | 이번에 할 일이 다 끝났어요. 올리는 줄을 붙이고 알려 주세요 |
| `[멈춤]` 과 상한 | 미리 정한 6 시간에 닿았어요. 고장이 아니에요. 올리는 줄을 붙이고 알려 주세요 |
| `[멈춤]` 과 `SCF` · `이완` · `끊겼다` | 계산 하나가 정해 둔 횟수 안에 안 끝났어요. 화면을 보내 주세요 |
| `문 앞 확인` | UMA 가 11 월과 다른 에너지를 냈어요. 화면을 보내 주세요 |
| `비준이나 입력이 안 맞는다` | 승인이 안 올라왔거나 파일이 달라요. 시작하지 않았어요. 화면을 보내 주세요 |

## 올라온 뒤 저장소에서

```
python3 tools/doping/metal_site.py read --inp db/inputs/cascade_metal_site_2026_12_29 --raw db/raw/cascade_metal_site_2026_12_29/gabia_<날짜> --json <쓸 곳>
```

pw.x 출력에서 값을 다시 읽어 기록과 견주고, 규칙을 처음부터 다시 밟아 규칙이 부르지 않은 기록이 있으면 받지 않아요.

## 못 하는 것

- 화면이나 러너가 판정하지 않아요. 판정은 올라온 뒤 저장소에서 읽어요.
- 찾은 배치가 진짜 가장 낮은 것인지는 몰라요. 따로 찾은 두 묶음이 같은 값에 닿았는지까지 봐요.
- 섞은 셀은 무늬 둘만, 무늬마다 UMA 로 가장 낮은 배치 하나만 DFT 로 봐요. 실제 시료에 있는 무늬를 다 대신하지 못해요.
- Li 이 여러 자리에 흩어져 앉는 몫은 재지 않아요. 두 자리를 같은 잣대로 센 값의 양 끝에서 모두 성립하는 말만 해요.
- 시험은 가짜 기계 (진짜 tmux · 진짜 git · 장난감 계산기) 에서 했어요 (`tools/doping/test_metal_site_gabia.py`). 거기에 진짜 pw.x (7.4 · CPU · 검사용) 를 물려 시작 전 확인과 눈금의 첫 여덟 계산이 끝까지 가는 것을 봤어요. 진짜 GPU 에서의 시간 · 메모리 · 수렴과 UMA 는 gabia 에서 처음 봐요.

## 돌린 기록

- 2026-12-29 20:39 — 첫 시작이 첫 계산에서 멈췄다 (유사퍼텐셜의 길이 한 칸 짧았다 · GPU 시간 0). 고친 줄로 21:33 에 다시 시작했다.
- 2026-12-30 08:59 — 끝난 것을 올렸다 (`d704a40fd` · `db/raw/cascade_metal_site_2026_12_29/gabia_1230_085901`). UMA 249 · DFT 22 · GPU 3.9 시간. 멈출 사유 없이 눈금 단계의 끝에서 멈췄다.
- 2026-12-31 18:30 — 사용자가 개정 2 를 승인했다 (*'둘 다 권고대로'* · `D-2026-12-29-cascade-metal-site-dft-amend2`). 눈금의 진동을 다시 내고 Zn · Ge 까지만 한다.
- 2027-01-01 12:00 — Zn 과 Ge 까지 돌고 멈췄다 (GPU 20.4 시간). 13:24 에 올렸다 (`6482f34e6` · `db/raw/cascade_metal_site_2026_12_29/gabia_0101_132448`). 15:34 에 개정 3 을 정하고 읽었다: 두 금속 다 판정이 서지 않는다.
- 2027-01-01 16:26 — 사용자가 섞은 셀 여덟의 DFT 를 승인했다 (*'DFT로 확인'* · `D-2026-12-29-cascade-metal-site-dft-amend4`). 16:58 에 시작했다.
- 판독 `db/properties/cascade_metal_site_gauge_reading_2026_12_30.json` · 따로 짠 판독기로 다시 셈한 것 `kb/reviews/claude_HB_repro_2026_12_30/`.
