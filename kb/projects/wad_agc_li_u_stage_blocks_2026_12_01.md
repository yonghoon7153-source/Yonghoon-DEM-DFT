---
title: W_ad Ag–C|Li U 단계 · S0 — 도구와 붙여넣기 블록 (gabia 공존 큐 wad_u · kgy bulk EOS)
date: 2026-12-01
updated: 2026-12-01
tags: [wad, agc-li, uma, u-stage, s0-eos, paste-blocks, gabia, kgy]
status: 도구 커밋 (결과 전 · 계산 0 건) · 지금 = gabia 블록 1 → kgy S0 블록 · 나중 = (S0 PASS 뒤) gabia 블록 2 (큐 wad_u)
confidence: medium
verificationStatus: unverified
explored: false
authoredBy: agent
effort: high
claimType: prescriptive
evidenceScope: single-source
---

# W_ad Ag–C|Li U 단계 · S0 — 도구와 붙여넣기 블록

트랙 W_ad (1저자 = 사용자). 카드 `db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json` (개정 1–3) · 세부 사전등록
`db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` · 결정 `D-2026-12-01-wad-agc-li-interfaces-prereg` · `-amend3` ·
공존 예외 `D-2026-12-01-gabia-uma-coexist-bsite-wad-u` (셋 다 active — 러너가 원장에서 다시 본다).
**결과 전** — 이 노트 · 블록 · 감시 화면 · 큐 로그에는 W · 에너지 · γLi 가 없다. 값은 잡 원자료 (`jobs/*/raw_result.json`) 에만 있고 판독은 사용자가 부를 때 (`--readout`).

> ⏩ **12-01 저녁 — 블록 1 · S0 가 ③ 에서 멈췄다 (둘 다 아무것도 안 띄움)**: `agc_li.py` 가 사전등록 지문을 덧붙임 1 **전** 판 (70bc4909) 으로 들고 있었다 — 덧붙임 1 을 사전등록에 적고 (2bbf48e9) 도구 결속을 안 고친 내 실수 · 도구는 설계대로 멈췄다. 고침: 결속 = 덧붙임 1 판 (14bd1d4e) · 결정 셋에 덧붙임 1 더함 · 덧붙임 값 문구 대조 둘 (d₀ 2.6 / 2.3 Å · B1 46 원자) · selftest 89/89 · 깨 보기 넷 다 빨강 → 도구 지문 `608506267219225b…` 로 아래 블록을 고쳤다 (같은 블록을 다시 붙인다).

> ⏩ **12-01 저녁 — 블록 1 끝 (gabia)**: selftest 넷 통과 · Li₃Ag = **mp-865875** (옛 숫자 id · Fm-3m 225 · 원시 4 원자 · 입방 · MP DB 2026.09.28 · hull 같은 것 하나) · 기하 보고: 규칙 (a) 단순 격자 참 (최대 편차 0.0 Å) · 가장 가까운 꼴 **bcc a 3.2019 Å · 늘림 0.0 %** (fcc 4.0342 Å · 58.74 %) → bcc 초격자 (D0₃ 꼴) · 규칙 (b) d_hkl 후보는 출력이 45 줄에서 잘려 다 못 봤다 → 파일 셋을 git 에 올린 뒤 여기서 보고를 다시 낸다 → **덧붙임 2 (B8a) 제안** (사용자 비준 · 결과 전). kgy S0: ①–⑥ 통과 (입력 53 · DRY_RUN) · ⑦ 참고 줄 (`--query-compute-apps`) 실패로 ⑧ 전에 멈춤 — 참고 줄을 멈춤 조건으로 둔 블록 결함 · ⑦ 을 멈추지 않게 바꾼 ⑦'⑧ 블록을 드렸다. → **S0 시작 12-01 19:37:44** (tmux wad_s0 · 53 점 설정 균일성 ✓ key 588427be · 첫 점 도는 중). Li₃Ag 세 파일은 gabia 푸시 (8f0ae26cb) 로 저장소에 들어왔다.

## 순서 — 지금 붙여넣는 것 · 나중에 붙여넣는 것

| 언제 | 어디 | 블록 | 하는 일 | 끝 표지 |
|---|---|---|---|---|
| **지금 ①** | gabia | 블록 1 | worktree `/data/work/wt_wad_u` · 도구 sha256 · selftest 넷 (CPU python · QE 아님 · GPU 안 씀) · Li₃Ag 받기 (MP) · 기하 보고 · RUN 폴더 | `== 끝` + Li₃Ag 줄 |
| **지금 ②** (① 과 같이 · 순서 없음) | kgy | S0 블록 | worktree `~/wt_wad_s0` · PP 다섯 (gabia 에서 · sha256) · S0 입력 (5 상 · 53 점) · DRY_RUN · tmux `wad_s0` (GPU pw.x · 끝나면 집계 · PASS 면 격자 파일을 gabia 로) | tmux 끝 · `s0_lattice.json` 이 gabia RUN 에 |
| 나중 ③ (② PASS 뒤) | gabia | 블록 2 | 격자 확인 · §3 맞춤 다시 (기하만) · 계획 · 큐 DRY_RUN · tmux `wad_u` (B 자리 옆 · 한 번에 하나) | 큐 로그 `■ U 단계 잡 끝` |
| 나중 ④ | gabia · kgy | 감시 | `watch -n 30` — 진행만 | — |
| 사용자가 부를 때만 | gabia | 판독 | `agc_li.py --readout` (W 를 찍는다 · UMA 표지 · 보고값 아님) | — |

⚠ U 단계 격자는 S0 (PBE+D3 고정셀 EOS) 값이다 (사전등록 §7 · §3 다시 맞춤 규칙) — 그래서 gabia 큐는 S0 뒤에만 건다. S0 는 작은 셀이라 몇 시간 어림.
⚠ B 자리 2 단계 (tmux `bsite_s2`) 가 끝나면 예외가 소멸한다 — 큐는 도는 잡만 끝내고 새 잡을 안 띄운다 (종료 15). 그 뒤 gabia 혼자 이어 돌리기는 새 결정.

## 도구 (이 노트와 같은 커밋 · 브랜치 wt-wad-u → 푸시 뒤 claude/friendly-meitner-lldvar · sha256 은 블록이 대조한다)

| 파일 | 무엇 | sha256 |
|---|---|---|
| `tools/wad/agc_li.py` | 카드 도구 — S0 입력 · 집계 · Li₃Ag 받기 · 보고 · §3 맞춤 · 계획 · 잡 · 파생 잡 · 실행 · 진행 · 대조 · 판독 | `608506267219225bb03bd53e0a6257312c0ba032348b3b248886b46c434c1da7` |
| `tools/wad/agc_li_queue_gabia.sh` | gabia 공존 큐 (가드 ①–⑦ · selftest · `--mutate`) | `567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0` |
| `tools/wad/build_aprime_interfaces.py` | 넓힘 — 맞춤 (match.py 이식) · Λ · G6 주 변형 · 층 슬랩 · 세 상자 | `f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a` |
| `tools/wad/relax_uma_d3.py` | 넓힘 — 색인 마스크 이완 · 단일점 · ATM 열 · LJ 시험 계산기 | `392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794` |
| `tools/wad/build_aprime_s3.py` | 넓힘 — `qe_input(smearing=, tstress=)` (기본 출력 바이트 그대로) | `5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52` |
| `tools/doping/run_force_check_scf.sh` | 그대로 — kgy S0 실행기 (ldd 런타임 · GPU · 완료 판정 · 이어 돌리기) | `e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9` |

시험 (이 세션 · CPU · 모의 계산기): agc_li selftest 87/87 · 큐 selftest 35/35 검사 · 큐 변이 12/12 빨강 (가드마다 끄면 그 시험이 빨개짐) ·
agc_li 판정 변이 12/12 빨강 · build_aprime_interfaces 97/97 · relax_uma_d3 51/51 · 사전등록 §3 표 9 쌍 재현 (셀 · HNF · 주 변형 · Λ).
UMA (fairchem) 는 이 세션에 없다 — 계산기는 시험용 LJ 로 대신했다 (흐름 · 제약 · 기록만 · 물리 아님).

## 잡 수 (쌍마다 · S0 격자에서도 같다 — 맞춤 셀이 바뀌면 원자 수만 바뀐다)

| 쌍 | 잡 | 내용 |
|---|---|---|
| B1s · B1l (LPSCl\|Li(100) 두 종단) | 각 26 | 고립 SE · Li 2 · 강체 d 훑기 9 위치 × 12 점 (단일점 108) · Li 이완판 9 · 평균형 대조 6 (SE 4 층 + Li 11 층 · SE 4 층만 — 고립 2 + 강체 12 점씩) |
| B2 · B3 · B4 · B5 · B5ctl · B7 · E2 | 각 15 | 고립 2 · 붙음 9 · 두께 대조 3 · γLi 변형본 1 |
| B6 | 17 | 위 15 + G12 면 (ii) 고립 2 |
| B8b | 16 | 고립 2 · 붙음 9 + bcc 이어짐 1 · 두께 대조 3 · γLi 변형본 1 |
| B7rev (역하중) | 11 | 고립 2 · 붙음 9 |
| E1 | 17 | 고립 2 · 붙음 9 · 두께 대조 3 · G11 (SE 4 층) 3 |
| γLi 사다리 | 19 | (110) 5–13 · (100) 7–17 · (111) 11–25 (홀수) |
| P0 | 2 | 포아송 층간 (12 변형 × 7 점) · Li₁₅Ag UMA EOS (7 점 · 정보) |
| **합** | **240 잡** | 이완 ≈ 223 · 단일점 ≈ 350 — B8a 는 받은 뒤 덧붙임 다음 (아래 Q8) |

자원 (어림 · 결과 전): 사전등록 §7 — 이완 하나 1–10 분 (SE 쌍 UMA 실측 42–485 s @ 308–666 원자) ⇒ U 단계 ≈ 10–20 GPU-h (이 큐는 35–380 원자 · 단일점은 초 단위).
메모리 — §16 어림: 잡 하나 최대 예약 ≈ 1.5–3.5 GB (SE 쌍 실측 308–332 원자 2.4–2.7 GB) + CUDA 컨텍스트 ≈ 0.5 GB · 상한 6,000 MiB (가드 ③ · torch 상한).
B 자리 pw.x 36.2 GB (12-01 07:40 실측) + 우리 ≤ 4 GB ≈ 40 / 48 GB — 시작 문턱 38,000 · 합계 감시 45,500.
S0 (kgy): 53 점 (bcc Li 1 원자 7 · Li₂S 3 원자 7 · LiCl 2 원자 7 · Li₁₅Ag 16 원자 7 · Li₃P 8 원자 25) · 점마다 GPU 수 분 어림 · 메모리 ≤ 2 GB 어림 · Li₃Ag (입방이면 7 점) 는 B8a 덧붙임과 같이 나중 (U 큐에 B8a 가 없어서 지금 필요 없다).

## 블록 1 — gabia (지금 · 검사용 CPU python + MP 받기 · GPU 안 씀)

```bash
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① 판 받기 (새 worktree $W · B 자리가 쓰는 /data/work/wt_bsite 는 안 건드린다)" && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 지문 (sha256)" && ( cd $W && printf '%s\n' "608506267219225bb03bd53e0a6257312c0ba032348b3b248886b46c434c1da7  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" | sha256sum -c - ) \
 && echo "== ③ selftest 넷 — 검사용 (CPU python · LJ/EMT 모의 계산기 · QE 아님 · GPU 안 씀 · 합 ≈ 3 분)" \
 && $PY $W/tools/wad/build_aprime_interfaces.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && $PY $W/tools/wad/relax_uma_d3.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && $PY $W/tools/wad/agc_li.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && bash $W/tools/wad/agc_li_queue_gabia.sh --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && echo "== ④ Li₃Ag 받기 (MP · 키 = 환경변수 MP_API_KEY · 안 찍는다 · 받았으면 건너뜀)" && { { ls $W/db/structures/li3ag_*_provenance.json >/dev/null 2>&1 && echo "  이미 받음 — 건너뜀"; } || { [ -n "$MP_API_KEY" ] && $PY $W/tools/wad/agc_li.py --fetch_li3ag --out_dir $W/db/structures; } || { echo "  ⛔ 받기 못 함 — 키가 없으면 키 줄 하나만 따로 치고 이 블록을 다시"; false; }; } \
 && echo "== ⑤ Li₃Ag 기하 보고 (규칙 (a) bcc 초격자 · (b) d_hkl 후보 — 에너지 없음)" && $PY $W/tools/wad/agc_li.py --li3ag_report --li3ag_dir $W/db/structures | head -45 && sha256sum $W/db/structures/li3ag_* | cut -c1-16,65- \
 && echo "== ⑥ RUN 폴더 (kgy 가 S0 격자를 여기로 보낸다)" && mkdir -p $R && ls -ld $R \
 && echo "== ⑦ 지금 GPU · tmux (참고 · B 자리 pw.x)" && nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader && tmux ls 2>/dev/null | grep -E "bsite_s2|wad_u" \
 && echo "== 끝" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 키가 없다고 멈추면 키 줄 하나만 따로 친다 (`export MP_API_KEY=…` — 채팅에 붙이지 않는다) → 블록 1 을 다시 (끝난 단계는 건너뛴다).
- Li₃Ag 줄: id (새 · 옛 체계 표시) · 공간군 MP 값과 우리 검사 (pymatgen/spglib) 둘 · 일치 · 원자 수 · 입방 여부 · DB 판 · 같은 hull 후보. 공간군이 둘이 다르면 종료 2 (쓰지 않는다).
- 받은 파일 셋은 `/data/work/wt_wad_u/db/structures/li3ag_*` — 저장소에는 아직 없다 (다음 세션이 회수 · 커밋).

## 블록 S0 — kgy (지금 · 블록 1 과 순서 없음 · GPU pw.x run)

```bash
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/wt_wad_s0; R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; P=$HOME/work/pseudo_wadu; G=root@121.78.116.27; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python
( echo "== ① 판 받기 (새 worktree $W · ~/lldvar 는 linked worktree — git-dir 로 묻는다)" && git -C $MAIN rev-parse --git-dir >/dev/null && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 지문 (sha256)" && ( cd $W && printf '%s\n' "608506267219225bb03bd53e0a6257312c0ba032348b3b248886b46c434c1da7  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" | sha256sum -c - ) \
 && echo "== ③ selftest 둘 — 검사용 (CPU python · 모의 계산기 · QE 아님 · ≈ 1 분)" && $PY $W/tools/wad/agc_li.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" && bash $W/tools/doping/run_force_check_scf.sh --selftest | tail -1 \
 && echo "== ④ PP 다섯 (gabia /data/work/pseudo · 비밀번호 없이 · sha256 = 사전등록 §8)" && mkdir -p $P && for f in li_pbe_v1.4.uspp.F.UPF P.pbe-n-rrkjus_psl.1.0.0.UPF s_pbe_v1.4.uspp.F.UPF cl_pbe_v1.4.uspp.F.UPF Ag_ONCV_PBE-1.0.oncvpsp.upf; do [ -s $P/$f ] || scp -q -o BatchMode=yes $G:/data/work/pseudo/$f $P/ || exit 1; done \
 && ( cd $P && printf '%s\n' "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1.4.uspp.F.UPF" "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c  P.pbe-n-rrkjus_psl.1.0.0.UPF" "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df  s_pbe_v1.4.uspp.F.UPF" "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655  cl_pbe_v1.4.uspp.F.UPF" "0494aa5927b754b42d3e72535636f215b4658e9b437e639dbc09674c36c8059a  Ag_ONCV_PBE-1.0.oncvpsp.upf" | sha256sum -c - ) \
 && echo "== ⑤ S0 입력 (bcc Li · Li₂S · LiCl · Li₃P · Li₁₅Ag — 고정셀 · relax 이온만 · mv 0.01 · 52/520 · D3 2체 · Li₃Ag 는 B8a 덧붙임과 같이 나중)" && { { [ -e $R/s0/s0_plan.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --s0_inputs --out $R/s0 --pseudo_dir $P; } \
 && echo "== ⑥ 실행기 점검 (DRY_RUN · 계산 안 함)" && { DO=$(DRY_RUN=1 LOCK=$R/.s0.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0 2>&1); printf '%s\n' "$DO" | tail -4 | cut -c1-140; printf '%s' "$DO" | grep -q "DRY_RUN — 계산은 하지 않았다"; } \
 && echo "== ⑦ GPU 지금 (남의 잡 · 참고 — 점마다 실행기가 여유 6,000 MiB 를 다시 본다)" && nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu --format=csv,noheader && A=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader) && echo "  compute: ${A:-없음}" \
 && echo "== ⑧ tmux wad_s0 (GPU pw.x run · 끝나면 집계 — 게이트만 찍음 · 전부 PASS 면 격자 파일을 gabia RUN 으로)" && { { tmux has-session -t wad_s0 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_s0 "MIN_FREE_MIB=6000 LOCK=$R/.s0.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0 >> $R/s0_run.log 2>&1; $PY $W/tools/wad/agc_li.py --s0_collect $R/s0 --out $R/s0_lattice.json >> $R/s0_run.log 2>&1 && scp -q -o BatchMode=yes $R/s0_lattice.json $G:/data/work/runs/wad_agc_li_u_2026_12_01/ 2> $R/s0_send.err && echo \"[\$(date '+%m-%d %H:%M:%S')] s0_lattice.json → gabia\" >> $R/s0_run.log; sleep 5"; } && sleep 3 && tmux ls | grep wad_s0 \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 남의 GPU 잡이 있으면 화면에 먼저 찍는다 · 여유 VRAM 6,000 MiB 아래면 실행기가 물러난다 (`MIN_FREE_MIB` · 작은 셀이라 독점은 안 건다).
- 잠금은 이 폴더 전용 (`LOCK=$R/.s0.lock`) — 다른 `run_force_check_scf.sh` 런이 있어도 막히지 않는다 (그 런의 기본 잠금 `/tmp/force_check_scf.lock` 과 다르다).
- 끝나면 tmux 안에서 집계 (`--s0_collect` · 게이트만 찍는다 — 격자 · 에너지 값은 파일에만) → 상 전부 PASS 일 때만 gabia `/data/work/runs/wad_agc_li_u_2026_12_01/s0_lattice.json` 으로 보낸다 (kgy → gabia scp · 비밀번호 없이 · 안 되면 `s0_send.err`).

## 블록 2 — gabia (나중 · S0 격자가 gabia 에 온 뒤)

```bash
W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① S0 격자 파일 (kgy 가 보낸 것)" && ls -l $R/s0_lattice.json && sha256sum $R/s0_lattice.json | cut -c1-16 \
 && echo "== ② 도구 지문 다시 (블록 1 과 같은 판)" && ( cd $W && printf '%s\n' "608506267219225bb03bd53e0a6257312c0ba032348b3b248886b46c434c1da7  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" | sha256sum -c --quiet - ) && echo "  같음" \
 && echo "== ③ §3 맞춤 다시 (S0 격자 · 기하만 — 사전등록 표와 다른 칸은 둘 다 적힌다)" && $PY $W/tools/wad/agc_li.py --match --lattice $R/s0_lattice.json | tee $R/match_s0.txt | tail -12 | cut -c1-170 \
 && echo "== ④ 계획 (P0 잡 둘 · 있으면 건너뜀)" && { { [ -e $R/plan.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --plan $R --lattice $R/s0_lattice.json; } \
 && echo "== ⑤ 큐 점검 (DRY_RUN · 결정 셋 · B 자리 생존 · 감시 파일 · 다음 잡 · 안 띄움)" && DRY_RUN=1 TOOL_SHA16=608506267219225b bash $W/tools/wad/agc_li_queue_gabia.sh | tail -4 | tee /dev/stderr | grep -q "DRY_RUN — 띄우지 않았다" \
 && echo "== ⑥ tmux wad_u (B 자리 옆 · 한 번에 하나 · 가드 ①–⑦)" && { { tmux has-session -t wad_u 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_u "TOOL_SHA16=608506267219225b bash $W/tools/wad/agc_li_queue_gabia.sh >> $R/queue.log 2>&1; sleep 5"; } && sleep 20 && tail -n 4 $R/queue.log | cut -c1-150 \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- `--match` 표는 기하 (셀 · 변형 · Λ) 만 — 사전등록 §3 표와 다른 칸이 있으면 둘 다 적힌다 (§3 '둘 다 적고 새 셀을 쓴다' · 결과를 본 선택 아님).
  셀이 없어지는 쌍이 있으면 계획이 멈춘다 (§17 U1 · U3 · U4 갈래 — 사용자).
- 큐는 tmux `wad_u` — 멈추면 이유가 `$R/queue_STOPPED.txt` 에 남는다 (종료 코드는 큐 머리글).

## 감시 (진행만 · 값 없음)

```bash
watch -n 30 'R=/data/work/runs/wad_agc_li_u_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_u|bsite_s2"; tail -n 3 $R/queue.log 2>/dev/null | cut -c1-140; /data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --status $R 2>/dev/null | cut -c1-140; tail -n 1 $R/queue_STOPPED.txt 2>/dev/null | cut -c1-140; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

```bash
watch -n 30 'R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; tmux ls 2>/dev/null | grep wad_s0; grep -aE "✓|⛔|끝|skip|게이트|gabia" $R/s0_run.log 2>/dev/null | tail -n 4 | cut -c1-120; echo "출력 $(ls $R/s0/*/scf.out 2>/dev/null | wc -l) / 입력 $(ls $R/s0/*/scf.in 2>/dev/null | wc -l)"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

## 판독 (사용자가 부를 때만)

`/data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --readout /data/work/runs/wad_agc_li_u_2026_12_01 --out /data/work/runs/wad_agc_li_u_2026_12_01/u_readout.json`
— 쌍마다 W_U (9 위치 · 평균 · [min, max] · 최대 · 평균형 · G5) · G0 · 미끄러짐 · 두께 · G10 · G11 · G12 · B1 강체 · Li 이완판 (G7) · γLi 사다리 (G9 ①) · 판정 둘.
⛔ UMA 값 — 훑기 · 위치 고르기 전용 (개정 1 · 3) · 보고값 아님 · DEM 넘김 금지 · 다음은 V 확인 (B7 DFT 단일점 · gabia B 자리 뒤).

## 결과 전 규칙이 어디서 걸리나

- `agc_li.py --run_job` · `relax_masked` 화면: 잡 id · 스텝 · 벽시계 · 수렴 예/아니오 · `progress.json` 도 같다 (selftest 가 화면에 'eV' · 에너지 문자열이 없음을 본다).
- `--s0_collect` 화면: 상마다 점 수 · 게이트 · 문제 수만 · `--status`: 상마다 끝/전체 · 지금 잡 · 스텝 · 벽시계.
- 큐 로그 · 장부 (`queue_coexist.tsv`): 잡 · 종료 코드 · 벽시계 · GPU/host MiB · 가드 · 시각.
- 파생 잡 (B1 강체 극소 d* · 평균형 위치 · γ 수렴 N) 은 도구가 규칙대로 원자료에서 고른다 — 화면에는 새 잡 id 만 나온다.

## 열린 질문 (사용자 · 권고)

- **Q1 B1 Li 바깥 SE 2 층 원자 수** — 사전등록 §1 은 'Li₂₂P₄S₁₈Cl₄ 48' 이라 적었는데 그 정의 (`se_sym_slab.build_slab(n_layers=2)` · V5 · P2′ 절단) 는 **Li₂₀P₄S₁₈Cl₄ 46** 을 낸다 (전하 0 · 48 은 전하 +2 — 셈 오류로 보인다). 권고: 정의 (46) 그대로 · 사전등록 덧붙임 한 줄.
- **Q2 U 단계 두께** — 표준 (D 모형 '표준') 으로 만든다. 얇은 판 (B2–B6) 은 D 단계를 다시 열 때 그 쌍만 다시 (개정 3 으로 D 보류 · 프로브 안 함). 권고: 그대로.
- **Q3 가장자리 d₀** — 사전등록 표에 H 접촉 값이 없다: E1 (H | SE) 2.6 Å (LPSCl 접촉과 같은 값) · E2 (H | Li) 2.3 Å (scan_record 값). 시작값 · 이완이 정한다. 권고: 그대로.
- **Q4 가장자리 판 '뒷면 2 층'** — 시트마다 가장 바깥 zigzag 사슬 둘 (+ 붙은 H) 을 면내 고정 (시트가 0.71 Å 씩 엇갈려 z 면이 없다). 권고: 그대로.
- **Q5 B7 역하중 Ag 층간** — 변형된 Ag 에도 같은 포아송 규칙 (UMA 7 점) 을 건다 (사전등록은 Li 만 적음 · 고정 절반이 그 간격에 묶인다). 권고: 그대로.
- **Q6 γLi 변형본 E_bulk** — N 하나라 직선 맞춤이 안 된다 → 같은 F 의 포아송 훑기 극소 (원자당) 를 쓴다 · N = 그 면 사다리의 수렴 N (없으면 가장 큰 N + 라벨). 권고: 그대로.
- **Q7 두께 대조 해석** — §4 '두꺼운 판' = Li +4 층 + 상대 +2 단위를 한 번에 (B1 = SE 4 층 + Li 11 층 · E1 = SE 4 층 + 가장자리 깊이 4) · G11 = SE 4 층만 (B1 · E1) — 따로 돈다 · B5ctl 은 넣고 B7rev (B7 의 민감도) 는 뺐다. 권고: 그대로.
- **Q8 B8a Li₃Ag** — 받은 뒤 사전등록 덧붙임 (면 · 셀 · 두께 · d₀ — 결과 전 · 기하만) 이 먼저라 이 큐에 없다. 규칙 (a) '아핀 사상 뒤 bcc 자리 0.3 Å' 는 아핀을 다 허용하면 fcc 질서도 통과한다 → 보고가 bcc · fcc 계량 늘임을 같이 낸다. 입방이 아니면 S0 정의가 없다 (§8 '입방이면'). 권고: 블록 1 보고를 보고 다음 세션이 덧붙임 초안 → 사용자 비준.
- **Q9 Li₃Ag 옛 id** — MP 검색 결과에는 id 가 하나뿐이다 → '옛 id: 문서에 따로 없음' 으로 적고 id 체계 (새 · 옛) 만 표시. 권고: 그대로.
- **Q10 B8b 계면층 Ag 자리** — '위 층 Ag' 가 없는 계면층은 자리 번호 최소 · 두께 대조 8 층은 홀수 층 규칙으로 Ag 4 (6.25 % 유지). 권고: 그대로.
- **Q11 S0 이온** — 고정셀 점마다 이온 이완 ('relax' · b2o3 DFT EOS 와 같은 방식 · 대칭 자리만 있는 상은 0 걸음) · Li₃P 내부 z 는 MP 분수좌표를 S0 a · c 로 늘여 쓴다. 권고: 그대로.

## 이 노트 · 도구가 못 하는 것

- V 확인 (B7 DFT 단일점 · 개정 3 ②) 입력을 만들지 않는다 — U 단계 끝 + B 자리 뒤 (gabia) 다음 일.
- B2 · B4 DFT 프로브 · 외주 · LiCl(110) 대체 (U3 · U4) 는 D 단계를 다시 열 때만 (개정 3).
- UMA 값을 DEM 에 넘기지 않는다 · 표면 에너지로 면 · 종단을 고르지 않는다 · 대칭 등가 위치를 줄이지 않는다.
- 표본 간격 (2 s) 보다 빠른 VRAM 급등은 못 막는다 (그때 가드 ⑤ 가 예외를 닫는다).
