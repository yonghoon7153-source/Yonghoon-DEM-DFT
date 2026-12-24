---
title: Li₂S 양극 도핑 0 단계 — kgy S0-6 · S0-7 (UMA 역방향 힘 · E1 기준상 이완 → 이긴 상만 DFT vc-relax · 시작 · watch · 올리기)
date: 2026-12-23
updated: 2026-12-24
tags: [li2s-cathode, li2s-doping, stage0, s0-6, s0-7, paste-blocks, kgy, uma, qe, gpu, vc-relax, e1, g0]
status: ⏸ S0-6 (UMA) 끝 · 고르기에서 멈춤 (12-24 09:06 · 이긴 상에 전자 홀수인 구리 금속 · DFT 0 시간) · 봉인 0ddb3b2d… · 계획 e41be446… · 상한 = 카드의 vc-relax ≤ 6 잡 안에서 vc-relax 10 GPU-h · UMA 6 시간 · ⏭ 사용자가 올리기 줄을 붙인다 → 이긴 상 목록을 보고 결정
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# Li₂S 양극 도핑 0 단계 — kgy S0-6 · S0-7

트랙 Li₂S 양극 도핑 (1저자 = 재민 · 계산 쪽 결정 = 사용자) · 카드 `db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json` §2 E1 · §4 G0 ③–⑤ · G3 · 비용_상한 (안 고쳤어요) ·
허브 `kb/projects/li2s_cathode_doping_track_2026_12_08.md` · 앞 블록 `kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md` (S0-4 · S0-5 — 둘 다 회수 끝).
도구 — 구동기 `tools/doping/li2s_stage0_refs.py` (새 파일 · S0-1–S0-5 구동기 `li2s_stage0_run.py` 는 그대로) · 러너 `tools/doping/run_li2s_stage0_kgy.sh` (`MODE=S06`) · 감시 `tools/doping/watch_li2s_stage0.sh` · 붙이는 줄이 부르는 스크립트 `tools/doping/li2s_refs_kgy.sh`.
사용자 12-23 *"kgy 끝나서 kgy에서 해도 될듯 이어서"* — 새 카드가 아니라 비준된 0 단계 카드의 남은 두 조각이에요.
**결과 전** — 이 노트에는 에너지 · 힘 값이 없어요. 아래 기준은 값을 보기 전에 정했고, 구동기 머리와 계획 해시에 같은 수가 들어 있어요.

## 무엇을 하나

0 단계는 'UMA 를 DFT 대신 써도 되나' 를 재는 대조예요. 지금까지 앞방향 (UMA 구조 → DFT) 과 DFT 이완 · NEB 가 끝났고, 두 가지가 남았어요.

| 조각 | 계산 | 왜 |
|---|---|---|
| S0-6 가 | DFT 가 이완한 구조 6 개 (역할 8 개) 에서 UMA 단일점 | 역방향 힘 대조 — UMA 구조에서만 힘을 견주면 UMA 가 좋아 보일 수 있어요 |
| S0-6 나 | 분해 생성물 후보 (봉인한 MP 껍질 셋 · 148 상 · 3,310 원자) 를 UMA 로 셀까지 이완 + Li₂S 단일점 → 껍질 LP | 도핑된 Li₂S 가 어떤 상들로 갈라지는 게 가장 낮은지 (이긴 분해) 를 UMA 로 정해요 |
| S0-7 | 이긴 분해에 든 상만 DFT vc-relax (많아야 6 잡 · Li₂S 는 10-09 것을 써요) | 같은 분해 반응의 에너지를 DFT 로도 내서 견줘요 (E1 대조) |

끝나면 0 단계 판정 (G0 여섯 항목) 에 필요한 재료가 다 모여요. 판정은 kgy 가 아니라 저장소에서 `li2s_stage0_refs.py g0` 로 내고, 문턱은 카드 §4 그대로예요 (⑤ E1 차이 ≤ 0.15 eV/도펀트 묶음 + 네 셀의 순서 같음 · ⑥ 장벽 차이 ≤ 0.10 eV …).
⚠ 카드 문구 정리 (12-11): E1 합격은 *'고정한 분해 반응 (UMA 가 고른 상) 에 대한 방법 간 일치'* 까지만 말해요 — DFT 로 껍질 전체를 다시 찾은 것이 아니에요.

## 결과 전 기준

**S0-6 (UMA)**
- 상 이완: 셀 · 이온 같이 (형상 자유 셀 필터) · 최대 힘 · 걸음 상한은 봉인 매니페스트의 값 · 초기 구조는 봉인한 MP 껍질 파일. 미수렴이면 '미수렴' 으로 적고 넘어가요.
- 미수렴 상: 본 값 중 낮은 것보다 20 meV/원자 더 낮다고 쳐서 다시 풀어도 이긴 분해가 그대로면 계속, 바뀌면 멈춤.
- Li₂S: 프리미티브 단일점 = S0-1 무도핑 81 원자 셀 (화학식당 1 meV 안) · MP 에서 시작한 반형석이 1 meV 넘게 더 낮아지거나 다른 Li₂S 상이 더 낮으면 멈춤.
- 이긴 분해는 꼭짓점 전수와 선형계획 두 풀이가 같아야 해요. 20 meV 안의 다른 분해는 기록만 해요.
- 이긴 상이 6 개를 넘거나, 81 원자 · 400 전자를 넘거나, 전자 수가 홀수면 멈춤 (DFT 입력을 안 만들어요 — 사용자 결정). ⚠ 예: Cu₂S 의 한 상은 144 원자라 이것이 이기면 여기서 멈춰요.
- GPU 메모리가 모자란 과제는 두 조각이 끝난 뒤 한 조각으로 한 번만 다시 해요. 그래도 모자라면 멈춤.

**S0-7 (DFT vc-relax)** — 봉인된 QE 설정 (60/480 Ry · 번짐 0.005 Ry · k 간격 규약) 그대로 셀만 풀어요. 비-argyrodite 기준 결정이라 vc-relax 예외에 들어요 (`D-2026-12-08-li2s-cathode-doping-screen` · ≤ 6 잡).
- ok = 이완 수렴 + 이완한 셀에서 다시 잰 끝 SCF 수렴 + 그 압력 5 kbar 이하 + 시작 좌표 · 셀 · 판이 입력과 같음 + 모든 조각이 GPU 로 돎. 값은 끝 SCF 의 에너지예요.
- 번짐 항이 묶음당 10 meV 를 넘으면 표지만 달아요.
- failed 는 적고 다음 잡으로 가고, 하나라도 ok 가 아니면 회수 묶음을 쓴 뒤 멈춤 (사용자 결정).

**DFT Li₂S** = 10-09 프리미티브 vc-relax. S0-2 의 무도핑 81 원자 셀과 화학식당 1 meV 안에서 맞아서 (시작 전에 확인 · 다르면 계획이 안 서요) 대조 잡을 따로 안 돌려요.

**비용** — vc-relax 는 카드 상한이 '6 잡' 이고, 여기서는 **10 GPU-h** 로 더 조였어요 (넘으면 깨끗이 멈춤). UMA 는 **6 시간**. 둘 다 늘리려면 사용자 결정이에요.
어림 (실측 아님): UMA 조각 둘로 1–2 시간 + vc-relax 1–2 시간 ≈ 하루 저녁. GPU 는 카드 합계 8,000 MiB 이하 (다른 잡이 없을 때) 일 때만 시작하고, 바쁘면 6 시간까지 기다려요.

## 시작 — kgy 에 한 번

이 줄은 GPU run 을 시작해요 (CPU 는 지문 · 계획 검사만). 끊긴 런이나 잠깐 멈춘 런이면 같은 줄로 이어 돌아요.

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_refs_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_refs_kgy.sh > $F && echo "aa45d9ec8222c669cb29f156d639e0f5ce93ff46abc51e7b776b04a2d4eba14c  $F" | sha256sum -c --quiet - && bash $F start || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (시작하지 않았거나 멈췄다)"
```

## watch 한 줄

```bash
watch -n 30 'bash $HOME/work/wt_li2s_s0/tools/doping/watch_li2s_stage0.sh $HOME/work/runs/li2s_s06_kgy_run1'
```

단계표 `CHECK · UMA · 고르기 · 잡 · 회수` 가 `[대기|진행|끝|멈춤]` 으로 나오고, UMA 는 과제 수 (155) 와 조각마다 지금 과제, 고르기 뒤에는 이긴 분해의 이름, DFT 는 지금 잡의 이완 걸음 · 압력 · 비용이 나와요.
끝나면 `판정    S0-6 · S0-7 기준 채움` 이 나오는데, 이건 계산이 다 됐다는 뜻이고 G0 판정이 아니에요.

## 올리기 — 끝나거나 멈춘 뒤 kgy 에 한 번

GitHub 아이디와 토큰을 물어요. 푸시만 실패했으면 같은 줄을 다시 붙이면 돼요 (푸시만 다시 해요).

```bash
set +H; M=$HOME/lldvar; F=$HOME/work/li2s_refs_kgy.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/doping/li2s_refs_kgy.sh > $F && echo "aa45d9ec8222c669cb29f156d639e0f5ce93ff46abc51e7b776b04a2d4eba14c  $F" | sha256sum -c --quiet - && bash $F upload || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (계산 결과는 그대로 있다)"
```

올라가는 곳은 `db/raw/li2s_cathode_doping_stage0_2026_12_23/kgy_s067` 예요. <!-- lint-skip-path -->

## 잠깐 멈춤 — 다른 짧은 잡에 kgy 를 내줄 때

```bash
touch $HOME/work/runs/li2s_s06_kgy_run1/PAUSE_NOW && echo "멈춤을 부탁했다 — watch 에 '잠깐 멈춤' 이 뜨면 GPU 가 빈다"
```

UMA 도는 중이면 끝난 과제는 남고 돌던 것만 다시 해요. vc-relax 도는 중이면 그 잡만 처음부터 다시 돌아요 (작은 셀이라 짧아요). 다시 시작은 위 시작 줄이에요.

## 다시 붙는 법

- **끊김 · 재부팅** (watch 에 `러너가 끝 · 멈춤 표시 없이 사라졌다`) → 시작 줄을 그대로 다시. 기록된 과제 · 잡은 건너뛰고, 잘린 마지막 줄은 구동기가 옆으로 옮겨요.
- **멈춤 CHECK** (GPU 6 시간 안 빔 · pw.x · 봉인 · UMA 가중치 · 계획) → 화면을 보내 주세요. GPU 만 문제였으면 시작 줄을 다시.
- **멈춤 V · P** (메모리 · 시간 상한 · 위 기준) → 올리기 줄로 올린 뒤 여기서 같이 봐요. 다시 붙여도 같은 자리에서 멈춰요.
- **멈춤 J** (QE 오류 · GPU 메모리 · 비용 상한) · **멈춤 C** (ok 아닌 잡) → 올리기 줄. 이어 돌릴지는 사용자 결정이에요.
- **올리기가 누출 검사에서 멈춤** → 올리지 않은 채로 화면만 보내 주세요. 같은 줄을 다시 붙이면 만들다 만 묶음은 옆으로 옮기고 새로 묶어요.

## 시험

`tools/doping/test_stage0_s067_kgy_blocks.sh` 가 이 노트에서 네 줄을 그대로 꺼내 가짜 kgy (가짜 홈 · tmux · 가짜 원격 · 실제 푸시) 에서 돌려요. 진짜는 구동기 · 러너 · 감시 · git 이고, 가짜는 UMA (장난감 계산기) · `pw.x` · `nvidia-smi` 예요. 옛 git (2.25.1) 과 kgy 와 같은 파이썬 판으로 47 가지가 통과했어요 (12-24).
구동기 · 러너 · 감시는 `--selftest` 가 따로 있어요. 원자료로 G0 여섯 항목의 구조 검사 (값은 안 봐요) 는 `li2s_stage0_refs.py g0 --structure` 로 여기서 통과했어요.

## 못 본 것

- 진짜 UMA 의 시간 · GPU 메모리 · 수렴 (148 상 가운데 몇이 미수렴인지) · 진짜 QE vc-relax 의 걸음 수 · 시간은 kgy 에서 처음 봐요.
- 껍질은 0.10 eV/원자 창 안의 MP 상이라, 창 밖의 상이 UMA 에서 이길 가능성은 안 봐요 (카드에 정한 범위예요).
- MP 구조에서 시작한 이완이라 상전이 · 다른 배치는 안 찾아요.
