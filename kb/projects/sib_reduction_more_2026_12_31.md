---
title: "SIB — 카보네이트와 염이 깨지는 차례: 1 단계의 보충 세트 (개정 1) 를 ibb 의 CPU 에서 도는 줄"
date: 2026-12-31
updated: 2026-12-31
tags: [sib, SIB, sodium-ion, orca, ibb, slurm, cpu, reduction, runbook]
status: 줄을 냈다 (2026-12-31 밤) · 1 단계의 ibb 잡 넷 뒤에 걸린다 · 결과 0 건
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

# SIB 환원 차례 1 단계의 보충 세트

두 리뷰 (HF) 가 짚은 빈 곳을 채우는 작은 계산이에요. 개정 1 (`D-2026-12-30-sib-reduction-order-amend1` · 사용자 2026-12-31 19:56 승인) 의 ㄹ 칸이고, 1 단계의 결과를 하나도 열지 않은 채 지어 봉인했어요. 규칙은 카드 `db/properties/sib_reduction_order_estimand_2026_12_30.json` 과 `kb/reviews/claude_HF_reconcile_sib_reduction_order_card_2026_12_31.md` 4 절이에요.

## 크기

- 세트 `db/inputs/sib_reduction_more_2026_12_31`: 종 열 · 시작 구조 서른셋 (1 단계는 스물에 171).
- ibb 의 CPU 에서 잡 넷 (칸 열씩 · 다 해서 40 · GPU 안 씀). **잡마다 6 – 13 시간쯤** 이에요. 12-31 의 1 단계가 ibb 에서 구조 하나에 0.4 – 0.6 시간 걸린 것에서 어림했어요. 상한은 잡마다 120 시간이에요.
- 도는 중인 1 단계의 잡 넷 (sib_a – sib_d) 이 하나씩 끝날 때마다 짝이 되는 잡이 저절로 시작해요. 그래서 지금 붙여 둬도 칸을 더 쓰지 않아요.

| 어디 | 맡은 종 | 무엇을 채우나 |
|---|---|---|
| ibb sib_e | na_emc | 사슬 (EMC) 의 다른 꼴 셋과 닫힌 꼴 하나 · 결합마다 고비 둘 |
| ibb sib_f | na3_pf6_2 · na_vc | 짝을 이룬 염의 둘째 P 에서 P–F 가 끊기는 고비 넷 · VC 에서 이온이 끊기는 산소 곁에 있는 고비 |
| ibb sib_g | g0r_dfdmc · g0r_tfdmc · na_ec_a · na_fec_a | 논문의 구조로 다시 만든 기준 분자 둘 · 전자가 Na 에 앉은 꼴 (EC · FEC) |
| ibb sib_h | na_fec · li_fec · li_ec | 고리가 닫힌 채 C–F 만 끊기는 고비 · Li⁺ 가 곁에 있는 EC 의 고비 |

- DMC 는 두 알킬의 방향과 이온의 자리를 다 훑어도 1 단계에 없는 꼴이 안 나와서 뺐어요. EC 의 '반대쪽 결합' 도 네 조합을 훑어 보니 1 단계의 고비와 같은 자리로 모였어요.
- 1 단계의 기준 분자 둘 (g0_dfdmc · g0_tfdmc) 은 논문과 다른 이성질체라 판독에서 뺀답니다. 여기의 g0r_ 로 바꿔 읽어요.
- 이 세트가 끝나면 두 번째 묶음이 하나 더 있어요. 1 단계와 이 세트에서 가장 낮은 구조가 정해져야 하는 한 점들 (유전율 10 · 65 의 M06-2X, (T1), 고비를 양쪽으로 밀어 보기) 이에요. `tools/sib/red_read.py need` 가 규칙대로 목록을 짓고, 그때 줄 하나를 더 드려요 (줄을 만드는 도구 `tools/sib/list_line.py` 는 준비됐어요 · 12-31 밤).

## 시작하는 줄 (ibb 로그인 노드)

```bash
set +H; M=$HOME/work/Yonghoon-DEM-DFT; F=$HOME/work/sib_red_more_ibb.sh; git -C $M fetch -q origin claude/friendly-meitner-lldvar && git -C $M show FETCH_HEAD:tools/sib/red_more_ibb.sh > $F && echo "750ad2bb7c1301db9f24f614ae26aa2b689ba542a712f4a71a78f7f6f00bfb9d  $F" | sha256sum -c --quiet - && bash $F || echo "⛔ 여기까지 화면을 그대로 보내 주세요 (도는 잡은 그대로 있다)"
```

## 보는 줄

```bash
watch -n 30 'bash $HOME/work/runs/sib_more_2026_12_31/watch.sh'
```

## 올리는 줄

잡 넷이 다 끝난 뒤에 한 번만 붙여요. GitHub 아이디와 토큰을 한 번 물어요. 끝난 것만 먼저 올리려면 줄 앞에 `PART=1 ` 을 붙여요. 1 단계의 올리는 줄과는 따로예요.

```bash
bash $HOME/work/sib_red_more_ibb.sh upload
```

## 거두는 줄

보충 세트의 잡 넷만 거둬요. 돌던 계산 하나씩만 버려요. 이어 돌릴 때는 시작하는 줄을 다시 붙여요.

```bash
bash $HOME/work/sib_red_more_ibb.sh stop
```

## 멈췄을 때

| 화면에 나오는 글 | 뜻과 할 일 |
|---|---|
| `기다리는 중 (Dependency)` | 짝이 되는 1 단계의 잡이 끝나기를 기다려요. 할 일이 없어요 |
| `개정 1 이 승인되지 않았다` | 저장소의 승인 기록이 바뀐 거예요. 화면을 보내 주세요 |
| `또 내지 않는다` | 벌써 낸 잡이에요. 보는 줄을 붙여요 |
| `다 끝난 뒤에 한 번에 올린다` | 아직 도는 잡이 있어요. 끝난 것만 먼저 올리려면 `PART=1` 을 붙여요 |
| `ORCA 가 스스로 꺼져 못 낸 계산` | 나머지는 다 끝났어요. 화면을 보내 주시면 까닭을 보고 그것만 다시 도는 줄을 드려요 |
| `잇달아 둘에서 스스로 꺼졌다` | 기계 탓일 수 있어요. 화면을 보내 주세요 |
| `MPI (병렬 통신) 오류` | 기계 탓이에요. 화면을 보내 주시면 이어 돌리는 줄 (`RETRY=1`) 을 드려요 |
| `시간 한도에 걸려 시작하지 않는다` | 화면을 보내 주세요. 한도를 줄여 다시 내요 |

## 만든 법과 시험

- 시작 구조: `tools/sib/red_starts_more.py` (1 단계의 `tools/sib/red_starts.py` 의 함수를 그대로 쓰고, 1 단계에 이미 있는 꼴은 뺀다). 모양만 싼 방법 (g-xTB) 에서 왔고, 값과 상태는 본 계산이 정해요.
- 도구와 잡 파일은 1 단계의 것 그대로예요 (`tools/sib/red_orca.py` · `tools/sib/red_ibb.py` · `tools/sib/red_ibb.sbatch`). 줄의 시험은 `python3 tools/sib/test_red_ibb.py --line=more` 예요.
- ⛔ 여기서 확인하지 못한 것: 진짜 ORCA 가 이 시작들에서 고비를 찾아내는지. 못 찾으면 '못 찾음' 으로 적고, 그 결합의 길이 없다는 뜻으로 쓰지 않아요.
