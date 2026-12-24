---
title: Zn 배터리 첫 점검 — hit2 CPU ORCA 한 줄 (ORCA 옮기기 · 0 · 1 단계 · watch · 멈췄을 때)
date: 2026-12-23
updated: 2026-12-23
tags: [zn-battery, Zn 배터리, orca, cpu, hit2, paste-blocks, step0, step1]
status: ⏩ 12-23 19:08 에 세우고 결과를 올림 (9a52db1e0) → hit2 가 돌아와 여기서 다시 잇는다 (줄 = 세운 뒤 이어 돌리기) · kgy 줄은 예비 (둘 다 돌리지 않는다)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# Zn 배터리 첫 점검 — hit2 CPU ORCA 한 줄 (0 · 1 단계)

사용자 12-23 *'cpu 관련해서는 hit2가 비니까 거기서 진행하면 좋을거 같은데 ram사양도 좋고'* → gabia 대신 **hit2** 에서 돌려요. 카드 · 입력 · 도구 · 기준은 그대로고 기계만 바뀌어요 (카드에는 기계가 적혀 있지 않아요).
기준과 멈춤 규칙은 `kb/projects/zn_step0_gabia_block_2026_12_23.md` 의 표와 같아요 (여기서 되풀이하지 않아요). gabia 블록은 돌리지 않아요 — 두 기계에서 같이 돌리면 같은 잡이 두 벌이 돼요.
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` · 입력 봉인 `8fd411c239ec31b7…`. **결과 전** — 우리 에너지 · 구조 값이 없어요.

## 기계 (12-23 사용자 확인 화면)

| | hit2 | gabia |
|---|---|---|
| CPU | Xeon Silver 4210R · 물리 코어 10 | 같은 모델 · 물리 코어 10 |
| 다른 일 | 없음 (비어 있음) | GPU 체인 (pw.x) 이 코어를 나눠 씀 |
| 메모리 | WSL 86 GB (쓸 수 있는 85) | 64 GB |
| ORCA | 없음 → 아래 줄이 옮겨요 | 있음 |

- 러너는 물리 코어 − 2 = 랭크 여덟까지 쓰고, 메모리는 많아야 ≈ 20 GB 예요 (hit2 규칙: 한 번에 80 GB 안).
- ORCA 는 kgy 의 `~/apps/orca-6.1.1` 을 그대로 옮겨요 (같은 판 · 다시 받지 않음). MPI 는 kgy 의 OpenMPI 4.1.6 을 같이 옮겨 시험하고, 이 기계에서 안 맞으면 conda-forge 의 같은 판을 홈 안에 받아요 (sudo 없음). hit2 에 이미 있는 mpirun 은 쓰지도 바꾸지도 않아요.

## 붙이는 한 줄 — hit2 WSL

`<kgy 주소>` 자리에 `계정@주소` 를 넣어요 (저장소에는 적지 않아요). 처음 한 번만 kgy 비밀번호를 물어요 — ORCA 를 옮긴 뒤 바로 시작해요. 옮기는 동안 점이 찍혀요 (하나 = 100 MB).

```bash
set +H; A=$HOME/apps; W=$HOME/work/zn_day1_repo; B=claude/friendly-meitner-lldvar; mkdir -p $A $HOME/work; { [ -x $A/orca-6.1.1/orca ] || ( set -o pipefail; T=$A/.zn_copy; rm -rf $T; mkdir $T && ssh <kgy 주소> 'cd ~/apps && tar -cf - orca-6.1.1 openmpi-4.1.6' | tar -C $T --checkpoint=10000 --checkpoint-action=dot -xf - && mv $T/* $A/ && rmdir $T && echo && echo "✅ ORCA 옮김" ); } && { [ -d $W/.git ] || git clone -q --depth 1 --filter=blob:none --no-checkout --single-branch -b $B https://github.com/yonghoon7153-source/Yonghoon-DEM-DFT $W; } && git -C $W fetch -q --depth 1 origin $B && git -C $W show FETCH_HEAD:tools/zn/start_zn_hit2.sh > $W/.git/start_zn_hit2.sh && echo "d926ba0a04b50beb4a6c6d418e03abb5915b54ea2e4bdac25b5ba35226e6cacc  $W/.git/start_zn_hit2.sh" | sha256sum -c --quiet - && bash $W/.git/start_zn_hit2.sh || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (다른 프로그램은 건드리지 않았다)"
```

다시 붙여도 안전해요 — ORCA 는 또 옮기지 않고, 끝난 잡은 다시 안 돌고, 꺼진 잡만 처음부터 다시 돌아요.

## 세운 뒤 이어 돌리기 — 한 줄 (12-23 저녁)

세웠다가 다시 켠 hit2 에서 이 줄만 붙이면 돼요. 계산 폴더와 ORCA 가 그대로 있어서 옮길 것도, 비밀번호를 물을 것도 없어요. 끝난 잡은 건너뛰고 꺼진 잡부터 돌아요.
가짜 집에서 세우기 → tmux 서버 닫기 (재부팅 흉내) → 이 줄 → 끝까지 돌려 봤어요 (끝나 있던 14 잡은 다시 안 돌고 22 잡이 다 끝남).

```sh
set +H; W=$HOME/work/zn_day1_repo; B=claude/friendly-meitner-lldvar; git -C $W fetch -q --depth 1 origin $B && git -C $W show FETCH_HEAD:tools/zn/start_zn_hit2.sh > $W/.git/start_zn_hit2.sh && echo "d926ba0a04b50beb4a6c6d418e03abb5915b54ea2e4bdac25b5ba35226e6cacc  $W/.git/start_zn_hit2.sh" | sha256sum -c --quiet - && bash $W/.git/start_zn_hit2.sh || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (계산 결과는 그대로 있다)"
```

## watch — 한 줄

```bash
watch -n 30 'bash $HOME/work/zn_day1_repo/tools/zn/watch_zn_gabia.sh $HOME/work/runs/zn_binder_cluster_2026_12_23'
```

감시 스크립트 이름은 gabia 지만 같은 파일이에요 (두 기계가 같은 지문을 써요).

## 끝난 뒤 — 결과 올리기 한 줄

watch 의 러너 줄이 `끝` 이나 `멈춤` 이 되면 붙여요. 출력 · 구조 · 영수증만 골라 이름과 폴더를 가린 뒤 저장소에 새 폴더 하나로 올려요. 끝에서 GitHub 아이디와 토큰을 물어요 (토큰은 화면에 안 보여요).

```bash
set +H; W=$HOME/work/zn_day1_repo; B=claude/friendly-meitner-lldvar; git -C $W fetch -q --depth 1 origin $B && git -C $W show FETCH_HEAD:tools/zn/zn_collect.py > $W/.git/zn_collect.py && echo "ea8b39c66e3f0baffaa49e6d59d79fdad92f4d4daab5cd2c832854896e6a17df  $W/.git/zn_collect.py" | sha256sum -c --quiet - && python3 -I -X utf8 $W/.git/zn_collect.py --work $HOME/work/runs/zn_binder_cluster_2026_12_23 --repo $W || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (계산 결과는 그대로 있다)"
```

- 파동함수 같은 큰 파일은 hit2 에 두고 개수만 적어요. 원본의 지문은 같이 올려요.
- 다시 붙여도 안전해요 — 같은 내용이 이미 있으면 올리지 않고, 결과가 늘었으면 새 폴더로 올려요.
- `저장소가 앞으로 갔다` · `아이디나 토큰이 안 맞는다` 가 나오면 같은 줄을 한 번 더 붙여요.

## 멈췄을 때 — 화면 글 → 할 일

| 화면 글 | 뜻 | 할 일 |
|---|---|---|
| `tmux zn_day1 가 이미 있다` | 이미 돌고 있어요 | 그대로 두고 watch |
| `안 쓴다: ~/apps/openmpi-4.1.6 — 빠진 라이브러리` | 옮겨 온 MPI 가 이 우분투와 안 맞아요 | 할 일 없음 — 새로 받아서 이어 가요 |
| `MPI 를 못 받았다` | 인터넷에서 못 받았어요 | 화면을 붙여 주세요 |
| `카드가 아직 비준되지 않았다` | 결정 원장이 바뀌었어요 | 화면을 붙여 주세요 |
| `기계가 바쁘다` | 다른 CPU 잡이 돌고 있어요 · 아무것도 시작 안 했어요 | 한가할 때 다시 붙여요 |
| `프로브가 멈췄다 — … 입력 문법` | ORCA 가 낱말을 모른대요 | 화면을 붙여 주세요 |
| `… 해석 헤시안 … NUMHESS 를 smd 로` | SMD 에서 해석 헤시안이 안 돼요 | 줄 맨 앞에 `export NUMHESS=smd; ` 를 붙여 다시 붙여요 |
| `중간에 꺼졌다` · `MPI (병렬 통신) 오류` | 화학이 아니라 기계 쪽 까닭 | 화면을 붙여 주고, 그대로 다시 할 때는 줄 맨 앞에 `export RETRY=1; ` |
| `0 단계 판정: 멈춤` · `1 단계 판정: 멈춤` | 기준을 벗어났어요 | 다시 돌리지 않아요 — 까닭을 찾고 사용자 결정 |
| `아직 돌고 있다 — 끝난 뒤에 붙인다` | 결과 올리기 줄을 일찍 붙였어요 | 할 일 없음 — 끝난 뒤 다시 붙여요 |
| `사라짐 — 끝 표시 없이 꺼졌다` | 재부팅이나 WSL 종료로 러너가 없어졌어요 | 한 줄을 다시 붙이면 이어 돌아요 |

일부러 세울 때는 `tmux kill-session -t =zn_day1` 한 줄이에요.

## 시험 기록

`python3 tools/zn/test_zn_day1_block.py --hit2` — 이 문서의 줄을 그대로 뽑아 가짜 집 (가짜 ssh · 가짜 ORCA · 진짜 tmux · 진짜 git) 에서 62/62 (올리기 줄까지) · 계산 도구는 파이썬 3.14 에서도 자체 시험을 통과했어요 (hit2 의 python3 = 3.14.4) · 올리기 도구 `tools/zn/zn_collect.py` 는 3.13 에서만 봤어요 (자체 시험 30/30).
conda-forge OpenMPI 4.1.6 은 이 세션 컨테이너에서 진짜로 받아 랭크 둘을 띄워 봤어요. 진짜 ORCA · 진짜 hit2 는 12-23 15:17 에 사용자가 붙인 런이 처음이에요 — 시작 · 프로브 · 감시 화면까지 그대로 됐어요. 올리기 줄은 진짜 GitHub 로 아직 안 해 봤어요 (가짜 원격 + 아이디 · 토큰을 묻는 화면만 확인).
