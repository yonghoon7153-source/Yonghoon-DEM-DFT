---
title: "SIB — 카보네이트와 염이 깨지는 차례: 1 단계의 나머지 종을 ibb 의 CPU 에서 나눠 도는 줄"
date: 2026-12-31
updated: 2026-12-31
tags: [sib, sodium-ion, orca, ibb, slurm, cpu, reduction, runbook]
status: 도는 중 (ibb · 잡 451293 – 451296 · 12-31 16:18 KST 시작) · 결과 0 건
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
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/sib_red_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/sib/red_ibb.sh > $F && echo "aa4247cb25bad798ccaa8e301b371322b42cb663b5e76357a67e9c8bac11b410  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 잡은 그대로 있다)"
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
python3 tools/sib/red_orca.py read db/inputs/sib_reduction_2026_12_30 --work <새 폴더> --json <파일>
```

기계가 달라도 ORCA 의 판과 입력이 같아서 한 표에 놓아요. 12-24 의 점검에서 같은 여섯 계산의 에너지가 hit2 와 1.3 × 10⁻⁷ Eh 안에서 같았어요 (`kb/projects/zn_step2_ibb_check_2026_12_24.md`). 어느 쪽이 돌았는지는 표의 몫 나누기에 있어요.

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `기다리는 중 (Dependency)` | Zn 잡이 끝나기를 기다려요. 할 일이 없어요 |
| `카드가 아직 승인되지 않았다` | 승인 기록이 저장소에 올라간 뒤에 같은 줄을 다시 붙여요 |
| `또 내지 않는다` | 벌써 낸 잡이에요. 보는 줄을 붙여요 |
| `다 끝난 뒤에 한 번에 올린다` | 아직 도는 잡이 있어요. 끝난 것만 먼저 올리려면 `PART=1` 을 붙여요 |
| `MPI (병렬 통신) 오류` | 기계 탓이에요. 화면을 보내 주시면 이어 돌리는 줄 (`RETRY=1`) 을 드려요 |
| `시간 한도에 걸려 시작하지 않는다` | 화면을 보내 주세요. 한도를 줄여 다시 내요 |

## 시험

- 가짜 클러스터에서 줄 네 개를 돌리는 시험 `python3 tools/sib/test_red_ibb.py`.
- ⛔ 여기서 확인하지 못한 것: 진짜 ORCA 6.1.1 이 우리 낱말을 다 받는지, ibb 에서의 속도와 메모리. 잡마다 첫 단계 (프로브) 에서 드러나요.
