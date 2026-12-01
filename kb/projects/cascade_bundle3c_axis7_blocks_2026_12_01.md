---
title: cascade 묶음 3C 축 ⑦ — 결과 전 도구 · 봉인 1 단계 · 붙여넣기 블록 (gabia 구조 받기 → bvlain CPU)
date: 2026-12-01
updated: 2026-12-01
tags: [cascade, space-battery, bundle3c, bvlain, bvse, prereg, paste-blocks, gabia]
status: 도구 · 봉인 1 단계 커밋 (결과 전 · ⑦ 계산 0 건 · 기준 물질 · 산물 bvlain 0 건) · 지금 = gabia 블록 1 (구조 받기) · 블록 1b (lock venv) · 나중 = 봉인 최종 → 원장 → 블록 2 · 3
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# cascade 묶음 3C 축 ⑦ — 결과 전 도구 · 봉인 · 붙여넣기 블록

트랙 우주배터리 · cascade (1저자 = 사용자). 카드 `db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json` (⏩ 개정 1 = EZ 반영) ·
결정 `D-2026-12-01-cascade-bundle3c-space` (active). 처분표 `kb/reviews/claude_EZ_reconcile_cascade_bundle3c_space_card_2026_12_01.md`.
**결과 전** — 이 노트 · 봉인 · 블록 어디에도 ⑦ · τ · E_xD 값이 없다. 기준 물질 · 산물은 아직 bvlain 에 들어가지 않았다 (selftest 는 가짜 토이 KLiTe · K2LiP 만).

## 순서 (카드 §3b 순서_봉인) — 지금 붙여넣는 것 · 나중

| 언제 | 어디 | 블록 | 하는 일 | 끝 표지 |
|---|---|---|---|---|
| **지금 ①** | gabia (uma env · CPU · MP) | 블록 1 | worktree · 지문 · selftest 셋 · 구조 받기 한 실행 → `db/raw/cascade_axes_bundle3c_<받은 날>/` (fetch_log.json · structures) | `== 끝` + fetch_log sha256 |
| 지금 ① 뒤 | gabia | 푸시 줄 | 받은 폴더 커밋 · 푸시 (인증을 묻는 줄 — 뒤에 아무것도 안 둔다) | — |
| 지금 (① 과 순서 없음) | gabia | 블록 1b | Python 3.13 · lock venv (lock 그대로) · wheel 지문 · 러너 selftest (토이만) | `== 끝` |
| 다음 세션 | 여기 (Claude) | — | `--bundle3c_seal_finalize` (할라이드 암염 판 mp-id 칸 · fetch_log 해시) → 최종 봉인 sha256 → **사용자 비준 (원장 비준 칸)** | 원장 |
| 나중 ② | gabia (lock venv · CPU) | 블록 2 | tmux `b3c_refs`: `--classify` (류 · 지도 전 해시) → `--refs` (기준 물질 다섯 × 두 셀 + 결정론 · G6 · G3 · τ) | τ 기록 sha256 |
| 나중 ② 뒤 | gabia | 푸시 줄 | τ 기록 · refs 커밋 · 푸시 (산물 전에 τ 가 git 에 봉인) | — |
| 나중 ③ | gabia (lock venv · CPU) | 블록 3 | tmux `b3c_products`: `--products --tau_sha256` (Claude 가 τ 해시를 넣어 준다) | 산물 행 수 |
| 나중 ④ | 여기 또는 gabia uma | 판독 | `analyze_cathode_reactivity.py --bundle3c` (G0–G7 · 네 판 · 1등 · 근접 탈락표 · 묶음 2 나란히) → 마감 | 결론 |

## bvlain 은 어디서 — gabia host CPU (이 클라우드 컨테이너가 아니다)

- 이 컨테이너는 메모리 15 GB (남은 것 ≈ 14 GB) · 4 코어다. 카드 §3b 실행_기계는 'gabia host 또는 ≥ 16 GB 기계' 다.
- 가장 큰 지도 어림 (r 0.09 Å · k 100 · 격자점 × k × 100 B · 결과 아님 — 묶음 2 기록의 셀 부피에서): 관용 셀 Li6PS5Cl (G6 두 셀 대조 · a ≈ 9.9 Å · 110³ 점) ≈ 12 GiB ·
  Li7PN4 (a ≈ 9.4 Å) ≈ 10 GiB · k = 200 대체가 걸리면 그 두 배. 여기서는 OOM 이 날 수 있고 카드 조건도 못 채운다.
- 그래서 **기준 물질 · 산물 bvlain 은 전부 gabia host CPU 에서 한 기계로** 돈다 (결정론 · 같은 lock venv). GPU 0 · QE 아님 · 공유 GPU 잡과 안 겹친다.
  러너는 실행마다 메모리를 다시 본다 — 어림 > 남은 것 이면 기록 없이 멈추고 (다시 돌리면 이어 간다), 어림 > 총량 90 % 면 U-run (메모리 한계).
- 구조는 커밋되므로 (structures/*.json) ≥ 16 GB 기계와 같은 lock venv 가 있으면 어디서든 돌 수 있다 — 다만 카드는 한 기계를 쓰고 그 기계를 manifest 에 적는다.
- 판독 (`--bundle3c` · bvlain 없음) 은 여기서도 된다 (pymatgen 2026.3.23 venv = gabia uma env 와 같은 판).

## 도구 (이 노트와 같은 커밋 · 블록이 sha256 을 대조한다)

| 파일 | 무엇 | sha256 |
|---|---|---|
| `tools/cascade/product_bvse_bvlain.py` | 새 러너 (카드 도구 사다리 ④) — `--classify` · `--refs` · `--products` · `--status` · `--selftest` (lock venv) · `--selftest_pure` | `a9cd0600cac3c30533ab213649e903d0c923060e0ba5a2e449b112529d777a68` |
| `tools/cascade/analyze_cathode_reactivity.py` | 넓힘 — `--bundle3c_seal` · `--bundle3c_seal_finalize` · `--bundle3c` · `--selftest_bundle3c` (B3C 구역 sha256 을 봉인이 묶는다 · 다른 구역은 G1 재현이 본다) | `32884173657acd4e562d3e8c864abc1c78cfa54c3300fa9a0c025d89c1662628` |
| `tools/oxidation/interface_reactivity_v2.py` | 넓힘 — `--fetch_structures` · `--selftest_fetch3c` (묶음 2 와 같은 호출 · `entry_volume_record` 로 대조) | `36b8091b3a9adc09c867a4b527594b5d693bb2e1332d904d6bc758d4d15e0625` |
| `tools/cascade/bundle3c_axis7_mutations.py` | 깨기 (변이) 시험 85 개 | `1d3996f16bdafb79125153eed88d25477b86d1ccc29b7fef583b308cbf31db44` |
| `db/inputs/cascade_bundle3c_space_2026_12_01/prereg_seal_stage1_2026_12_01.json` | 봉인 1 단계 | `72bd5827c025d1e6502dae3669c45684e1393a1e2bf927abc67fabab3669bce3` |
| `db/inputs/cascade_bundle3c_space_2026_12_01/bvse_venv_freeze_2026_12_01.txt` | lock (그대로) | `e3c259bd641ac26c14afccf9aa1916238bd34b7db10748086534d7eb1454b84e` |

봉인에 묶인 도구 해시: 러너 파일 전체 `a9cd0600…` · 판독기 B3C 구역 `f220c90d…` · 구조 받기 파일 `36b8091b…` — 러너는 자기 해시가 봉인과 다르면 시작하지 않고,
판독기는 B3C 구역 해시가 다르면 판독하지 않는다 (판정 규칙이 봉인 뒤 바뀌면 멈춘다).

## 시험 (이 세션 · CPU · 토이 · 가상 원자료)

- 러너 selftest **61/61** (lock venv · bvlain 토이 실행 네 번 · 가짜 실행 함수로 classify → refs → τ → products 흐름 · 순서 · 해시 · 행 버리기) · 순수만 27/27 (bvlain 없이).
- 구조 받기 selftest **17/17** (가짜 MP 대리 · id 이동 · 암염 판 최저 에너지 · 기준 물질 불일치 거부 · MP 판 바뀜 거부 · 한 실행) · 도구 전체 selftest PASS (✓ 195).
- 판독기 묶음 3C selftest **30/30** (가상 묶음 2 · 호스트 f 손 계산 lo·hull 0 · hi·hull 60/331 · lo·rs 34/331 · hi·rs 94/331 · 막는 게이트마다 음성 · G3 닫힘) ·
  판독기 전체 selftest 통과 (축 ① 15 · ② 11 · ③ 16 · +U 10 · 묶음 2 31 · 3C 30).
- **깨기 85/85 빨강** (러너 39 · 판독기 32 · 구조 받기 14) — 첫 판 79/85 에서 러너 여섯이 초록 (덮음 거부 · 초셀 배수 대조 · 원소당 원자가 · inf 가 P 쪽 · 반값 반올림 · 결정론) →
  시험을 더하고 러너 39 개를 다시 돌렸다. P0 · P1 (게이트 · 잠금 · 순서 · 채택) 길이라 전수로 돌렸다 (CLAUDE.md 변이 규칙).
- 과거 마감 재현 (판독기를 고쳐서 · 상시 절차): `--bundle1_repro` 다른 곳 0 (V2O5 · Sb2O5 · SiO2) · `--bundle2` 판독 다른 곳 0 · CSV 같음.

## 봉인 1 단계에 든 것 · 빈 칸

든 것 (카드 §3b 봉인_기록 + 개정 1): 카드 sha256 · bvlain 0.25.1 wheel · data 여섯 + core.py · potentials.py 해시 · lock 해시 (Python 3.13.18) · 설정 · Li 빼기 ·
산화수 규칙 · 셀 규칙 · 류 규칙 (카드 원문 · Li⁺ 음이온 표 · φ_U 0.01 · 장부 1e-9 · 휘발 목록) · τ 규칙 (τ-R · G3 0.10 eV · 반올림 · s = ¼ 간격 · τ± 표지) · w 0.01 ·
기준 물질 다섯 (mp-id · 묶음 2 기록과 대조) · 문 다섯 · 폭 · ④ 호스트 = 1 · 묶음 2 Pareto 층 1 · leximin 상위 10 (마감 그대로) ·
**문 통과 목록 (개정 1 의 6 · 닫힌 묶음 2 판독에서 기계적으로 · 줄 A 5 / 17 · 91 5 / 91 · 해시는 τ 기록이 같이 묶는다)** ·
산물 64 종의 류 ①–④ (M 19 · U-gap 11 · B0 13 · 구조가 필요한 것 21) · 받기 계획 27 (산물 21 · 산물 아닌 기준 물질 3 · 암염 판 3) · 도구 해시.

빈 칸 (왜): **할라이드 암염 판 mp-id 셋 (LiCl · LiBr · LiI)** — 구조 받기 단계에서 정한다 (개정 1 의 3) · **fetch_log 해시** — 받은 뒤에만 있다.
둘 다 `--bundle3c_seal_finalize` 가 채워 최종 봉인을 만든다. **원장 비준 칸의 최종 봉인 sha256** — 사용자 (러너는 그 해시가 결정의 `ratification` 안에 있어야 시작한다).

⚠ 카드 §8 미리 세기와 한 종이 다르다 (카드 M 20 · B0 12 → 도구 M 19 · B0 13). 규칙상 Si (묶음 2 등급 narrow · MP 갭 0.61 eV) 가 비금속 · Li 없음 → B0 로 간 것으로 보인다 —
카드가 'G2 에서 도구가 다시 센다' 고 적은 그 자리다 (판정을 바꾸는 손잡이가 아니다).

## 블록 1 — gabia (지금 · uma env CPU python + MP 받기 · GPU 안 씀 · bvlain 안 돈다)

```bash
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_3c_axis7; PY=/data/apps/miniforge3/envs/uma/bin/python; RUN=db/raw/cascade_axes_bundle3c_$(date +%Y_%m_%d); SEAL1=db/inputs/cascade_bundle3c_space_2026_12_01/prereg_seal_stage1_2026_12_01.json
( echo "== ① 판 받기 (worktree $W · 있으면 그 worktree 에서 받고 바꾼다)" && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 봉인 · lock · 카드 지문 (sha256)" && ( cd $W && printf '%s\n' "a9cd0600cac3c30533ab213649e903d0c923060e0ba5a2e449b112529d777a68  tools/cascade/product_bvse_bvlain.py" "32884173657acd4e562d3e8c864abc1c78cfa54c3300fa9a0c025d89c1662628  tools/cascade/analyze_cathode_reactivity.py" "36b8091b3a9adc09c867a4b527594b5d693bb2e1332d904d6bc758d4d15e0625  tools/oxidation/interface_reactivity_v2.py" "72bd5827c025d1e6502dae3669c45684e1393a1e2bf927abc67fabab3669bce3  $SEAL1" "e3c259bd641ac26c14afccf9aa1916238bd34b7db10748086534d7eb1454b84e  db/inputs/cascade_bundle3c_space_2026_12_01/bvse_venv_freeze_2026_12_01.txt" "244687462671813352e8e1a1931f0212d0e76e83194ce8de8305947ca523d4d7  db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json" | sha256sum -c - ) \
 && echo "== ③ selftest 셋 — 검사용 (CPU python · 가짜 MP 대리 · 가상 원자료 · bvlain 없음 · ≈ 1 분)" \
 && $PY $W/tools/oxidation/interface_reactivity_v2.py --selftest_fetch3c 2>/dev/null | tail -1 | tee /dev/stderr | grep -q "PASS" \
 && $PY $W/tools/cascade/analyze_cathode_reactivity.py --selftest_bundle3c | tail -1 | tee /dev/stderr | grep -q "⛔ 0" \
 && $PY $W/tools/cascade/product_bvse_bvlain.py --selftest_pure | tail -1 | tee /dev/stderr | grep -q "✅" \
 && echo "== ④ 구조 받기 — MP 한 실행 (키 = 환경변수 MP_API_KEY · 안 찍는다 · 폴더에 fetch_log.json 이 있으면 거부)" && [ -n "$MP_API_KEY" ] \
 && ( cd $W && $PY tools/oxidation/interface_reactivity_v2.py --fetch_structures --seal $SEAL1 --seal_sha256 72bd5827c025d1e6502dae3669c45684e1393a1e2bf927abc67fabab3669bce3 --out_dir $RUN ) \
 && echo "== ⑤ 받은 것 (판정 수 · 해시만 — 값 아님)" && ( cd $W && ls $RUN/structures | wc -l && sha256sum $RUN/fetch_log.json | cut -c1-64 ) \
 && echo "== 끝 — 위 출력 전체를 돌려준다 · 다음 = 푸시 줄" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 키가 없다고 멈추면 키 줄 하나만 따로 친다 (`export MP_API_KEY=…` — 채팅에 붙이지 않는다) → 블록 1 을 다시. ④ 가 거부하면 사유 줄이 찍힌다 (403 이면 키가 아니라 UA · Cloudflare 를 먼저 의심 — CLAUDE.md · 이 도구는 mp_api 만 쓴다).
- ④ 출력 한 줄: 항목 27 · 판정 수 (`ok` · `U-struct`) · MP 판 앞 → 뒤. 기준 물질 · 암염 판이 기록 · 카드와 다르면 거부 (rc 2) · 산물이 다르면 U-struct 로 적기만 한다.

## 푸시 줄 — gabia (블록 1 이 `== 끝` 일 때만 · 인증을 묻는다 · 뒤에 아무것도 두지 않는다)

> ⏩ **12-01 저녁 실제로 드린 줄** — 블록 1 은 끝 (27 항목 ok · 구조 54 · fetch_log 5b393eae…). W_ad Li₃Ag 세 파일 (gabia `wt_wad_u` 에서 받은 것) 을 이 worktree 로 옮겨 같이 커밋하고, `git fetch origin <branch> && git rebase FETCH_HEAD` 로 그사이 올라간 판 위에 얹은 뒤 push 하는 한 줄로 바꿨다 (push 가 맨 끝). 아래 원래 줄은 기록으로 둔다.


```bash
cd /data/work/wt_3c_axis7 && git add db/raw/cascade_axes_bundle3c_* && git commit -q -m "cascade bundle 3C: structures fetched in one run (fetch_log + structures, no bvlain, card 3b step 1)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01QtbBQvJTvwH5CtkzA6CTzs" && git push origin HEAD:claude/friendly-meitner-lldvar
```

## 블록 1b — gabia (지금 해도 된다 · 블록 1 과 순서 없음 · lock venv 만들기 + 러너 selftest — 검사용 · 토이만 · run 아님)

```bash
W=/data/work/wt_3c_axis7; P313=/data/apps/py313; V=/data/work/bvse_venv_3c; LOCK=$W/db/inputs/cascade_bundle3c_space_2026_12_01/bvse_venv_freeze_2026_12_01.txt
( echo "== ① Python 3.13 (conda · 처음 한 번 · 있으면 건너뜀)" && { [ -x $P313/bin/python ] || /data/apps/miniforge3/bin/conda create -y -q -p $P313 python=3.13; } && $P313/bin/python --version \
 && echo "== ② lock venv (새 venv · lock 그대로 · --no-deps · 있으면 건너뜀)" && { [ -x $V/bin/python ] || { $P313/bin/python -m venv $V && $V/bin/python -m pip install -q --no-deps -r $LOCK; }; } \
 && echo "== ③ lock 대조 (pip freeze sha256 = lock)" && $V/bin/python -m pip freeze | sha256sum | grep -q "^e3c259bd641ac26c14afccf9aa1916238bd34b7db10748086534d7eb1454b84e" && echo "  같음" \
 && echo "== ④ bvlain wheel 지문 (PyPI 0.25.1)" && rm -rf /tmp/bvw_3c && $V/bin/python -m pip download -q --no-deps bvlain==0.25.1 -d /tmp/bvw_3c && sha256sum /tmp/bvw_3c/bvlain-0.25.1-py3-none-any.whl | grep -q "^8c785978dc69c0dab1939ec3b5e1832518ccd3237eea2c572ba65b0a5ae78701" && echo "  같음" && rm -rf /tmp/bvw_3c \
 && echo "== ⑤ 러너 selftest — 검사용 (가짜 토이 KLiTe · K2LiP · bvlain 작은 실행 네 번 · ≈ 30 초 · 실제 물질 아님)" && $V/bin/python -I $W/tools/cascade/product_bvse_bvlain.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && echo "== 끝" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ③ 이 안 맞으면 (패키지 하나라도 다르면) 러너가 모든 단계에서 거부한다 — 그 venv 를 지우고 ② 를 다시 (`--no-deps` · lock 밖 패키지를 깔지 않는다).
- conda 의 Python 3.13 은 패치 판이 lock 기록 (3.13.18) 과 다를 수 있다 — 러너는 3.13 을 요구하고 전체 판을 manifest 에 적는다 (아래 질문 1).

> ⏩ **12-01 저녁** — 최종 봉인 `db/inputs/cascade_bundle3c_space_2026_12_01/prereg_seal_final_2026_12_01.json` (sha256 3eb09d08… · 같은 입력 두 번 같은 바이트 · 할라이드 암염 LiCl mp-aaaabhwz · LiBr mp-aaaabikp · LiI mp-aaaabhwt) → 사용자 *'권고대로 해줘'* → 원장 `ratification.prereg_seal_final_sha256` (f19ce7b27 · 결정 본문 지문 그대로 · 덧붙임 1 sha256 을 옆에) · 블록 2 는 채팅으로 냈다 (1b 통과 뒤).

## 블록 2 · 3 — 꼴만 (다음 세션이 값을 채워 낸다 · 지금 붙여넣지 않는다)

```text
블록 2 (최종 봉인이 원장에 비준된 뒤):
  tmux b3c_refs: <lock venv>/bin/python -I tools/cascade/product_bvse_bvlain.py --classify <RUN> --seal <최종 봉인> --seal_sha256 <최종 봉인 sha256>
                 && … --refs <RUN> --seal <최종 봉인> --seal_sha256 <최종 봉인 sha256>      (로그는 RUN 밖 /data/work/runs/b3c_refs.log)
  끝나면 'τ 기록 sha256 …' 한 줄 (τ 값은 화면에 안 낸다) → τ 기록 · refs 커밋 · 푸시 (산물 전에 git 에 봉인)
블록 3 (τ 기록이 푸시된 뒤):
  tmux b3c_products: … --products <RUN> --seal <최종 봉인> --seal_sha256 <…> --tau_sha256 <τ 기록 sha256>  → 커밋 · 푸시 → 판독 (여기)
```

## 감시 (진행만 · 값 없음 · 블록 2 · 3 동안)

```bash
watch -n 30 'cd /data/work/wt_3c_axis7 && tmux ls 2>/dev/null | grep b3c; /data/work/bvse_venv_3c/bin/python -I tools/cascade/product_bvse_bvlain.py --status db/raw/cascade_axes_bundle3c_* | cut -c1-140; tail -n 2 /data/work/runs/b3c_*.log 2>/dev/null | cut -c1-140; free -g | sed -n 2p'
```

## 카드가 정하지 않아 코드가 정한 것 — 질문 (권고)

> ⏩ **12-01 저녁 — 사용자 '위에거 다 권고대로 해줘'** → 1–7 비준 = 덧붙임 파일 `db/properties/cascade_axes_bundle3c_space_addendum1_2026_12_01.json` · 결정 `D-2026-12-01-cascade-bundle3c-space-addendum1` (active · 카드 파일은 안 고친다 — 봉인 · 블록이 sha256 으로 묶는다) · 8–9 는 도구 기본으로 기록만 · 최종 봉인 때 덧붙임 sha256 을 같이 적는다.


1. **Python 패치 판** — lock 기록은 3.13.18 · gabia conda 는 3.13.x 일 것. 러너는 3.13 을 요구 (G0 의 거부 조건은 카드대로 pip freeze · data 해시) 하고 판을 적는다. 권고: 3.13.x 허용.
2. **τ 반올림의 반값** — '0.01 eV 로 반올림' 만 있다 → 정확한 Decimal 중간점에 ROUND_HALF_UP. 권고: 그대로.
3. **G4 · G7 을 네 판 모두에** (개정 1 의 3 '그대로') — 원문은 lo · hi 두 판. 권고: 네 판 (1등이 네 판 모두에서 이겨야 하니 판마다 갈려야 한다).
4. **+w 는 1등 (공동) 하나하나에 · '≥ +w'** (식) — 본문 '넘게' 와 식 '≥' 가 다르다. 권고: 식대로 ≥ · 공동 1등마다.
5. **기준 물질 실행 실패 (k = 200 뒤 이웃 부족 · 오류)** → G6 두 셀 대조를 못 하므로 멈춤 (닫힘 아님). 권고: 멈춤.
6. **과산화 O⁻** — ⑧ 은 X 예로 들지만 §3b 는 BVAnalyzer 에서 O- 를 금지 → 산화수 실패 (U-oxi · ⑦ 이 ⑧ 보다 앞). Li 금속 쪽 산물에는 없을 것. 권고: §3b 그대로.
7. **원장의 봉인 해시 자리** — 러너는 최종 봉인 sha256 이 결정 `ratification` 안 어딘가에 있으면 통과. 권고: `ratification.prereg_seal_final_sha256` (다음 세션 · 사용자 확인 뒤).
8. **메모리 가드 (운영 · 물리 설정 아님)** — 어림 = 격자점 × k × 100 B · 총량 90 % 초과 → U-run '메모리 한계' · 남은 것 부족 · 자식 신호 → 기록 없이 멈춤. 권고: 그대로.
9. **판마다 모름** — 거의 겹치는 kink · φ_U 는 판마다 본다 · ρ 를 못 내면 '독립 승자 없음' 쪽 · τ± 1등에는 G4 · G7 을 다시 걸지 않는다 (표지). 권고: 그대로.

## 이 노트 · 도구가 못 하는 것

- ⑦ · τ 값을 아직 모른다 — 기준 물질도 산물도 bvlain 에 들어가지 않았다. 토이 selftest 의 장벽은 물질 값이 아니다.
- 구조 받기가 실제 MP 에서 도는지는 gabia 에서만 안다 (여기는 MP 에 닿지 않는다) — 가짜 MP 대리로 길만 시험했다.
- bvlain 의 eV 가 softBV 프로그램 척도와 같은지 · τ 를 장벽으로 읽는 법은 없다 (카드 개정 1 의 1 — 홉 수 줄 없음).
- 원장 (`db/governance/decisions.json`) · `kb/open_items.md` 는 이 작업에서 고치지 않았다 — 최종 봉인 해시 · 진행 표시는 다음 세션.
