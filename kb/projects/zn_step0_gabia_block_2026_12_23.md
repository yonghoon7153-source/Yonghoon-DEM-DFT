---
title: Zn 배터리 첫 점검 — gabia CPU ORCA 블록 (0 · 1 단계 · watch · 멈췄을 때)
date: 2026-12-23
updated: 2026-12-23
tags: [zn-battery, Zn 배터리, orca, cpu, gabia, paste-blocks, step0, step1]
status: ⏸ 예비 — 12-23 에 hit2 로 옮겼다 (kb/projects/zn_step0_hit2_block_2026_12_23.md) · 이 블록은 돌리지 않는다 (두 벌이 된다) · 기준 표는 두 기계 공통 · 블록 지문 6eb368eb3e278f3c
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: medium
claimType: prescriptive
evidenceScope: single-source
---

# Zn 배터리 첫 점검 — gabia CPU ORCA 블록 (0 · 1 단계)

트랙 Zn 배터리 (1저자 = 채정 · 계산 쪽 결정 = 사용자) · 카드 `db/properties/zn_binder_cluster_estimand_2026_12_23.json` (**사용자 비준 12-23** · 블록이 결정 원장에서 비준과 카드 해시를 읽어 확인하고, 아니면 시작하지 않아요) ·
허브 `kb/projects/zn_battery_mof808_paa_track_2026_12_21.md` · 입력 `db/inputs/zn_binder_cluster_2026_12_23/` (봉인 `8fd411c239ec31b7…` · 잡 22 개).
**결과 전** — 이 노트에는 우리 에너지 · 구조 값이 없어요. 아래 기준은 값을 보기 전에 카드에 적은 것이에요.

## 한눈에

| 차례 | 붙이는 것 | 하는 일 | 끝나는 꼴 |
|---|---|---|---|
| 1 | **블록** | 판 받기 → 지문 → 비준 확인 → tmux `zn_day1` 에서 프로브 → 0 단계 → (통과할 때만) 1 단계 | `== 끝 — 돌고 있다` |
| 2 | **watch 한 줄** | 30 초마다 단계 표 · 지금 잡 · CPU · 경고 · 판정 | `끝` 또는 `멈춤` 줄 |
| 3 | 화면을 붙여 주기 | 판정 읽기 → 카드 · 일지에 적기 → 결과를 저장소로 가져오는 블록 | — |

- **CPU 만 써요.** ORCA 는 CPU 프로그램이라 도는 GPU 체인 (pw.x) 과 같이 돌아요. 러너가 랭크에게 GPU 를 가리고, 물리 코어 − 2 를 안 넘기고, 남이 쓰는 몫을 비켜 가고, 순위를 낮춰 (nice 5) 돌려요.
- **한 번에 잡 하나.** 걸리는 시간은 어림하지 않아요 — 이 기계에서 이 수준을 재 본 적이 없어요. 0 단계의 벽시계가 다음 단계 견적이 돼요.
- 다시 붙여도 안전해요 — 끝난 잡은 다시 안 돌고, 꺼진 잡만 처음부터 다시 돌아요.

## 무엇을 재고 무엇이 나오면 넘어가나 (카드 §4 · 값을 보기 전에 정함)

| 단계 | 잡 | 넘어야 할 것 | 벗어나면 |
|---|---|---|---|
| 프로브 | 물 넷 (기체 · SMD · CPCM · B3LYP/G) · I₂ 하나 (SMD18) | 문법 · 판 6.1.1 · 이완 · 진동수 · 용매 절이 읽힌다 | 기체 · SMD 가 안 되면 멈춤 · B3LYP/G 가 안 되면 1 단계만 못 엶 · CPCM · SMD18 은 적고 넘어감 |
| 0 단계 | [Zn(H₂O)₆]²⁺ · [Zn(H₂O)₅]²⁺ · 5+1 (기체 · SMD · CPCM) | 배위수 6 · Zn–O 기체 2.11 ± 0.05 · 물속 2.05–2.15 Å · 첫 물 떼기 (기체) +1.14 ± 0.15 eV | 멈춤 — 설정을 고쳐 맞추지 않아요 |
| 1 단계 | 프로판산 음이온 (B3LYP/G · 문헌 수준) · 아세트산 음이온 넷 (r2SCAN-3c) | 문헌의 교환 에너지 −0.44 ± 0.10 eV 를 되살린다 | 멈춤 — 까닭을 찾고 사용자 결정 |

기준값은 모두 문헌 값이에요 (출처는 카드 §11). 아세트산 줄은 실험 (−0.055 eV) 과의 차이를 적기만 하고 멈추게 하지 않아요.

## 블록 — gabia · 지문 `6eb368eb3e278f3c`

```bash
set +H; echo "CPU ORCA (분자 계산 · GPU 를 안 쓴다) — 도는 GPU 체인 (pw.x) 옆에서 돈다 · 다른 잡은 건드리지 않는다"
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_zn_day1; R=/data/work/runs/zn_binder_cluster_2026_12_23; S=zn_day1
ORCA=/data/apps/orca-6.1.1/orca; NUMHESS=none; RETRY=0; SET=db/inputs/zn_binder_cluster_2026_12_23; CARD=db/properties/zn_binder_cluster_estimand_2026_12_23.json
( export GIT_TERMINAL_PROMPT=0; echo "== ① 이미 도나 — tmux $S" \
 && { ! tmux has-session -t "=$S" 2>/dev/null || { echo "⛔ tmux $S 가 이미 있다 — 새로 시작하지 않는다 (watch 줄로 본다)"; false; }; } \
 && echo "== ② 판 받기 — worktree $W (필요한 폴더만 푼다)" \
 && if [ -e $W/.git ]; then git -C $W fetch -q origin $B && git -C $W update-ref --no-deref HEAD FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --no-checkout --detach $W FETCH_HEAD; fi \
 && git -C $W read-tree HEAD && git -C $W checkout -q HEAD -- tools/zn tools/sdcp/orca_mpi_env.sh $SET $CARD db/governance/decisions.json \
 && git -C $W log --oneline -1 | cut -c1-90 \
 && echo "== ③ 지문 · 비준 — 도구 넷 · 봉인 목록 · 입력 22 개 · 결정 원장" \
 && ( cd $W && printf '%s\n' \
   "faf1a3cc4abce81c70e8bb8d20b3a01b156a513bc7fa3bfd6fac7af0f4bd1ea5  tools/zn/zn_orca.py" \
   "7092669d51dfb40e9ed2dea5827db31566a58139766fe5a42bcfcddfce8ddbfe  tools/zn/zn_starts.py" \
   "22018e7aff79fc3d1ab01a4e5cc151053bfbbc528e7dc8ac2815303c514434ca  tools/zn/watch_zn_gabia.sh" \
   "cdcb4b76ac862e294d7c05ff17d042caa2f1a35c88c8ee7f78a37467363c99b1  tools/sdcp/orca_mpi_env.sh" \
   "8fd411c239ec31b794e410e7b3dcb403cf3f526602f1fad00601791ffeb18248  $SET/SHA256SUMS" \
   | sha256sum -c --quiet - && PYTHONUTF8=1 python3 tools/zn/zn_orca.py check --approved ) \
 && echo "== ④ 시작 — tmux $S · 프로브 (물 · I2) → 0 단계 → 통과할 때만 1 단계 (로그 $R/runner.log)" \
 && mkdir -p $R && touch $R/runner.log && N=$(wc -l < $R/runner.log) && PY=$(command -v python3) \
 && tmux new-session -d -s $S "cd $W && PYTHONUTF8=1 exec $PY tools/zn/zn_orca.py run --work $R --orca $ORCA --numhess $NUMHESS $([ $RETRY = 1 ] && echo --retry) >> $R/runner.log 2>&1" \
 && echo "   프로브가 끝나는지 3 분까지 지켜본다 (안 끝나도 계산은 이어진다)" \
 && { for i in $(seq 36); do sleep 5; tail -n +$((N+1)) $R/runner.log | grep -qE '══ 0 단계|══ 끝|⛔' && break; tmux has-session -t "=$S" 2>/dev/null || break; done; tail -n +$((N+1)) $R/runner.log | tail -n 40; } \
 && if tmux has-session -t "=$S" 2>/dev/null; then echo "== 끝 — 돌고 있다. watch 줄로 본다"; elif tail -n +$((N+1)) $R/runner.log | grep -q '══ 끝 ══'; then echo "== 끝 — 0 · 1 단계가 다 끝나 있다"; else echo "⛔ 러너가 멈췄다 — 바로 위의 ⛔ 줄이나 '판정: 멈춤' 줄이 까닭이다"; false; fi \
) || echo "⛔ 여기까지 화면을 그대로 붙여 주세요 (다른 잡은 건드리지 않았다)"
```

## watch — 한 줄

```bash
watch -n 30 'bash /data/work/wt_zn_day1/tools/zn/watch_zn_gabia.sh /data/work/runs/zn_binder_cluster_2026_12_23'
```

화면은 위에서부터 러너 · tmux · 폴더 · 단계 표 `[대기|진행|끝|멈춤]` · 지금 잡 (이완 바퀴 · SCF · 에너지 · 최대 기울기 또는 진동수) · CPU · 메모리 · 옆 잡 (GPU pw.x 수) · ⚠ 경고 · 끝/멈춤 까닭 · 판정 · 끝난 잡 순서예요.
화면의 에너지 (Eh) 는 진행을 보는 숫자예요 — 판정은 '판정' 줄만 봐요.

## 멈췄을 때 — 화면 글 → 할 일

| 화면 글 | 뜻 | 할 일 |
|---|---|---|
| `tmux zn_day1 가 이미 있다` | 이미 돌고 있어요 | 그대로 두고 watch |
| `카드가 아직 비준되지 않았다` | 결정 원장에 이 카드가 아직 proposed 예요 | 비준이 원장에 적혀 올라간 뒤 다시 붙여요 |
| `기계가 바쁘다 — 비켜서 쓸 코어가 …` | 다른 CPU 잡이 코어를 쓰고 있어요 · 아무것도 시작 안 했어요 | 한가할 때 다시 붙여요 |
| `프로브가 멈췄다 — … 입력 문법` | 이 판의 ORCA 가 낱말을 모른대요 | 화면을 붙여 주세요 (입력을 고쳐 다시 봉인해야 해요) |
| `… 해석 헤시안 … NUMHESS 를 smd 로` | SMD 에서 해석 헤시안이 안 돼요 | 블록의 `NUMHESS=none` → `smd` 로 바꿔 다시 붙여요 (수치 헤시안 — 더 오래 걸려요) |
| `중간에 꺼졌다` · `MPI (병렬 통신) 오류` | 화학이 아니라 기계 쪽 까닭 | 화면을 붙여 주고, 그대로 다시 할 때는 `RETRY=0` → `1` (앞 폴더는 옆에 남아요) |
| `0 단계 판정: 멈춤` · `1 단계 판정: 멈춤` | 기준을 벗어났어요 | 다시 돌리지 않아요 — 까닭을 찾고 사용자 결정 |
| `앞 러너는 죽었는데 그 ORCA … 가 아직 돈다` | 러너만 꺼졌어요 | 기다리거나, 화면이 알려 주는 `kill` 줄로 그 ORCA 만 꺼요 |
| `사라짐 — 끝 표시 없이 꺼졌다` | 재부팅 등으로 러너가 없어졌어요 | 블록을 다시 붙이면 이어 돌아요 |

일부러 세울 때는 `tmux kill-session -t =zn_day1` 한 줄이에요 — 우리 세션만 닫히고, 러너가 돌던 ORCA 를 끄고 '멈춤' 을 적어요.

## 진짜 ORCA 만 확인해 줄 수 있는 것

블록은 가짜 ORCA 로 시험했어요 (아래). 아래 다섯은 이 저장소에 ORCA 6.1.1 의 그 출력이 없어서 프로브가 처음 확인해요 — 다르면 조용히 넘어가지 않고 멈춰요.

1. `SMD(WATER)` 와 `SMD18` 을 같이 쓰는 문법 · 2. `B3LYP/G` (choi2026 의 NWChem b3lyp = VWN_1_RPA 와 같은 것) · 3. r2SCAN-3c 의 해석 헤시안이 기체 · CPCM · SMD 에서 되는지 ·
4. 진동수 · 열화학 · 용매 절의 글자 꼴 · 5. 코어에 안 묶는 설정이 ORCA 가 부르는 mpirun 에 전해지는지 (안 되면 느려질 뿐 값은 같아요).

## 결과를 가져올 때 (다음 블록에서)

ORCA 출력 머리에는 기계 이름 · 작업 폴더 줄이 있어요. 가져오는 블록이 그 줄을 지운 뒤 담아요 — 그 전에는 `.out` 을 그대로 올리지 않아요.

## 시험 기록

`python3 tools/zn/test_zn_day1_block.py` — 이 문서에서 블록을 뽑아 가짜 집 (작은 git 저장소 · 진짜 tmux · 가짜 ORCA) 에서 돌려요: 46 통과 · 0 실패 (열여섯 경우 — 보통 · 두 번 붙이기 · 문법 오류 · 헤시안 안 됨 · 계산이 꺼짐 · 기계가 바쁨 · 다른 판 · 두 판정 · 전송 오류 · 비준 전 · 바뀐 입력 · 바뀐 도구 · 러너만 사라짐 · 받기 실패 · 사람처럼 붙이기 · 여기에 도구 넷의 자체 시험을 더해요). 블록을 일부러 깬 열둘 가운데 열하나가 빨갛게 떴고, 나머지 하나 (받기 실패를 무시) 는 뒤 단계가 어차피 멈춰 같은 결과예요.
도구 시험: `zn_orca.py --selftest` · `watch_zn_gabia.sh --selftest` · `zn_starts.py --selftest`. 블록은 그 기계의 `python3` 로 돌아서, `zn_orca.py` 와 `zn_starts.py` 는 파이썬 3.9 · 3.10 · 3.11 · 3.12 · 3.13 에서 다 돌려 봤어요 (표준 라이브러리만 써요).
