---
title: "SIB — 카보네이트와 염이 깨지는 차례: 1 단계의 나머지 종을 ibb 의 CPU 에서 나눠 도는 줄"
date: 2026-12-31
updated: 2026-12-31
tags: [sib, sodium-ion, orca, ibb, slurm, cpu, reduction, runbook]
status: 도는 중 (ibb · 잡 451293 – 451296 · 12-31 16:18 KST 시작 · sib_b 와 sib_c 는 18:58 에 고친 도구로 다시 냈다 · sib_a 와 sib_d 는 21:35 에 큐에 없어서 같은 줄로 이어 낸다 — 보충 세트의 짝 e · h 가 끝난 뒤에 시작한다) · 결과 0 건
kind: runbook
system: SIB (소듐 이온전지 음극의 SEI)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# SIB 환원 차례의 1 단계를 ibb 에서 나눠 돌리기

kgy 한 대로 어림 3 – 5 일인 1 단계를 ibb 의 CPU 와 나눠서 1 – 2 일로 줄여요 (코어 하나의 빠르기를 kgy 의 절반으로 보고 셈한 어림이에요). 규칙은 그대로예요: 카드 `db/properties/sib_reduction_order_estimand_2026_12_30.json`. kgy 의 줄은 `kb/projects/sib_reduction_line_2026_12_30.md` 에 있어요.

| 어디 | 맡은 종 |
|---|---|
| kgy | g0_fec · g0_mfdmc · g0_dfdmc · g0_tfdmc · na_ec · na_emc |
| ibb sib_a | na_fec · na_vc · bare_fec · bare_vc |
| ibb sib_b | na_pc · bare_dmc |
| ibb sib_c | na2_pf6 · na3_pf6_2 · li_ec · bare_emc |
| ibb sib_d | na_dmc · li_fec · bare_ec · bare_pc |

- ibb 의 잡 넷은 칸을 열씩 써요 (다 해서 40). DEM 몫 20 칸은 남겨요. GPU 는 안 써요.
- Zn 의 잡 (I₃⁻ 넷) 이 도는 동안 붙여도 돼요. 그 줄이 끝나면 저절로 시작해요.
- 잡마다 처음에 작은 분자 하나로 입력을 시험해요. 안 맞으면 거기서 멈추고 까닭을 남겨요. 잡 하나는 120 시간에 스스로 멈춰요.

## 시작하는 줄 (ibb 로그인 노드)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/sib_red_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/sib/red_ibb.sh > $F && echo "2142b52b01cb3b197d16b1c4269e8ef62075a7f28f9cdc70e722c3ee738a6159  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 잡은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/runs/sib_ibb_2026_12_31/watch.sh'
```

## 올리는 줄

잡 넷이 다 끝난 뒤에 한 번만 붙여요. GitHub 아이디와 토큰을 한 번 물어요. 끝난 것만 먼저 올리려면 줄 앞에 `PART=1 ` 을 붙여요.

```bash
bash $HOME/work/sib_red_ibb.sh upload
```

## 거두는 줄

우리 잡 넷만 거둬요. 돌던 계산 하나씩만 버려요. 이어 돌릴 때는 시작하는 줄을 다시 붙여요.

```bash
bash $HOME/work/sib_red_ibb.sh stop
```

## 올린 뒤 읽기 (이 저장소에서)

```
python3 tools/sib/red_ibb.py merge <새 폴더> db/raw/sib_reduction_2026_12_30/<kgy 의 런> db/raw/sib_reduction_2026_12_30/<ibb 의 런>
# ⛔ 판정에 red_orca.py read 를 쓰지 않는다 (개정 1). 보충 세트까지 다 올라온 뒤에 새 판독으로 읽는다
python3 tools/sib/red_read.py need db/inputs/sib_reduction_2026_12_30=<새 폴더> db/inputs/sib_reduction_more_2026_12_31=<보충 세트를 모은 폴더> --build <새 목록 폴더>
# 그 목록까지 돌고 올라온 뒤에 (화면에는 말만 · 숫자는 JSON 에만)
python3 tools/sib/red_read.py read <위와 같은 두 짝> --extra <목록 폴더>=<그 결과 폴더> --json <쓸 곳>
```

기계가 달라도 ORCA 의 판과 입력이 같아서 한 표에 놓아요. 12-24 의 점검에서 같은 여섯 계산의 에너지가 hit2 와 1.3 × 10⁻⁷ Eh 안에서 같았어요 (`kb/projects/zn_step2_ibb_check_2026_12_24.md`). 어느 쪽이 돌았는지는 표의 몫 나누기에 있어요.

## 진동이 안 풀리는 구조 (12-31 저녁에 고친 것)

12-31 17:23 과 17:45 에 ibb 의 잡 둘 (sib_b · sib_c) 이 계산 하나씩에서 멈췄어요. 이완은 되는데, 진동을 한 번에 구하는 식 (CP-SCF) 이 그 두 구조에서만 안 풀려 ORCA 가 스스로 꺼진 거예요. 메모리나 기계 탓이 아니에요 (메모리는 40 GB 가운데 8 GB 를 썼어요).

- 그런 구조는 **같은 범함수 · 기저 · 용매 · 시작 구조로, 진동만 수치로** 다시 내요 (원자를 조금씩 옮겨 힘이 바뀌는 만큼을 재요). 잡의 이름 끝이 `.gn` · `.tn` · `.zn` 이에요. 카드의 보고량과 규칙은 그대로예요.
- ORCA 가 다른 데서 스스로 꺼지면 그 계산만 '못 냄' 으로 적고 나머지를 끝까지 돌아요. 다 끝난 뒤 화면에 '멈춤' 과 못 낸 것의 이름이 나와요. 새로 잇달아 둘이 꺼지면 기계 탓일 수 있으니 거기서 멈춰요.
- 벌써 도는 잡은 앞의 도구로 그대로 돌아요. 같은 까닭으로 멈추면 시작하는 줄을 다시 붙이면 돼요. 끝난 계산은 다시 안 돌아요.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `기다리는 중 (Dependency)` | 앞 잡 (Zn 이나 보충 세트의 짝) 이 끝나기를 기다려요. 할 일이 없어요 |
| `카드가 아직 승인되지 않았다` | 승인 기록이 저장소에 올라간 뒤에 같은 줄을 다시 붙여요 |
| `또 내지 않는다` | 벌써 낸 잡이에요. 보는 줄을 붙여요 |
| `다 끝난 뒤에 한 번에 올린다` | 아직 도는 잡이 있어요. 끝난 것만 먼저 올리려면 `PART=1` 을 붙여요 |
| `ORCA 가 스스로 꺼져 못 낸 계산` | 나머지는 다 끝났어요. 화면을 보내 주시면 까닭을 보고 그것만 다시 도는 줄을 드려요 |
| `잇달아 둘에서 스스로 꺼졌다` | 기계 탓일 수 있어요. 화면을 보내 주세요 |
| `MPI (병렬 통신) 오류` | 기계 탓이에요. 화면을 보내 주시면 이어 돌리는 줄 (`RETRY=1`) 을 드려요 |
| `시간 한도에 걸려 시작하지 않는다` | 화면을 보내 주세요. 한도를 줄여 다시 내요 |

## 시험

- 가짜 클러스터에서 줄 네 개를 돌리는 시험 `python3 tools/sib/test_red_ibb.py`.
- ⛔ 여기서 확인하지 못한 것: 진짜 ORCA 6.1.1 이 우리 낱말을 다 받는지, ibb 에서의 속도와 메모리. 잡마다 첫 단계 (프로브) 에서 드러나요.
