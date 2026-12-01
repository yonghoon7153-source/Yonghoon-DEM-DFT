---
title: W_ad Ag–C|Li U 단계 · S0 — 도구와 붙여넣기 블록 (gabia 공존 큐 wad_u · kgy bulk EOS · S0b · B8a 덧붙이기)
date: 2026-12-01
updated: 2026-12-02
tags: [wad, agc-li, uma, u-stage, s0-eos, s0b, b8a, paste-blocks, gabia, kgy]
status: 도구 덧붙임 2 판 (결과 전 · 계산 0 건) · 지금 = gabia 블록 1 (새 판) → kgy S0b 블록 (S0 끝을 기다림) · 나중 = (S0 PASS 뒤) gabia 블록 2 (큐 wad_u) · (S0b PASS 뒤) gabia B8a 덧붙이기 블록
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
`db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` (덧붙임 1 · 2) · 결정 `D-2026-12-01-wad-agc-li-interfaces-prereg` · `-amend3` ·
`D-2026-12-01-wad-agc-li-prereg-addendum1` · `-addendum2` · 공존 예외 `D-2026-12-01-gabia-uma-coexist-bsite-wad-u` (전부 active — 러너 · 도구가 원장에서 다시 본다).
**결과 전** — 이 노트 · 블록 · 감시 화면 · 큐 로그에는 W · 에너지 · γLi 가 없다. 값은 잡 원자료 (`jobs/*/raw_result.json`) 에만 있고 판독은 사용자가 부를 때 (`--readout`).

> ⏩ **12-01 밤 — 덧붙임 2 (B8a Li₃Ag) 를 사전등록과 도구에 같은 커밋으로 적었다** (결과 전 · 계산 0 건): 사전등록 지문 `14bd1d4e…` → `c3a62f08…` (키 하나만 더함 — 빼면 옛 판 바이트가 그대로 나온다) · 도구 결속 · 결정 다섯 · 문구 대조 10 줄을 같이 고쳤다 (덧붙임 1 때 멈춘 자리).
> · **도는 kgy S0 (53 점 · ~/wt_wad_s0 · 6e6917012) 는 그대로 쓴다** — 그 격자 파일은 `prereg_sha256 = 14bd1d4e` 를 들고 오는데, 새 도구는 **허용 목록** (`PREREG_COMPAT`) 에 있는 판만 받는다: 항목마다 '지금 판 − 덧붙임 2 키 = 그 판' 을 바이트로 다시 만들어 보고 (이유를 기계가 확인), 이유를 계획에 적는다 (`lattice.prereg_accept`). 목록 밖 판 · 지문 없는 파일 · S0b 기록에 옛 판은 거부.
> · **B8a 는 다른 쌍을 안 막는다** — 계획 · 큐는 다섯 상 격자로 먼저 돈다. S0b (Li₃Ag 7 점 · kgy · 따로 `s0b`) 가 오면 `--append_b8a` 가 `plan_b8a.json` + 잡 `P0__poisson_B8a` 하나를 더한다 (plan.json · 다른 잡 · 러너 안 바뀜) → 도는 큐가 다음 잡 차례에 그것을 보고, B8a 잡은 **다른 쌍의 준비된 잡 뒤** 에 선다 · B8a 가 규칙에서 막히면 `b8a_blocked.json` 에 적고 B8a 만 멈춘다. **큐 러너는 안 고쳤다** (sha 그대로).
> · 정합 판정 = S0 a(bcc Li) 대 S0b a(Li₃Ag 바탕 bcc) |차| ≤ 1 % — 갈래 · 차 · 이유가 `plan_b8a.json` `coherence` 에 · MP 어림 (−6.6 %) 이면 부정합: §3 맞춤 셀이 **상대 지수 8 · ≈ 232 Å² · Li 층당 27** (지수 ≤ 7 에는 3 % 맞춤이 없다) → 붙음 263 원자 · 두께 대조 435 원자 (다른 쌍보다 크다 · UMA 는 감당 · D 는 ⑥ 으로 보류).
> · 고치다 찾은 결함 둘 (둘 다 값 없음 · 결과 전): ① **P0 포아송 잡이 종류 'sp' 로 적혀** run_job 이 포아송 표 대신 자리 표시 구조 단일점 하나를 돌렸을 것 → build_base 가 KeyError 로 멈춰 큐가 첫 잡 뒤에 섰을 것 (옛 selftest 는 원자료를 합성해 못 봤다 · 이제 LJ 로 실제로 돌려 본다) · ② 규칙 (a) 늘림이 대칭 아닌 Gi⁻¹G 에 `eigvalsh` 를 써서 **늘어난 격자에서 틀렸다** (z 2 % D0₃ → 2.05 % · 맞는 값 1.33 %) — 이상 격자는 같은 값이라 블록 1 보고 (Li₃Ag bcc 0.0 % · fcc 58.74 %) 와 덧붙임 2 문구는 그대로다.

> ⏩ **12-01 저녁 — 블록 1 · S0 가 ③ 에서 멈췄다 (둘 다 아무것도 안 띄움)**: `agc_li.py` 가 사전등록 지문을 덧붙임 1 **전** 판 (70bc4909) 으로 들고 있었다 — 덧붙임 1 을 사전등록에 적고 (2bbf48e9) 도구 결속을 안 고친 내 실수 · 도구는 설계대로 멈췄다. 고침: 결속 = 덧붙임 1 판 (14bd1d4e) · 결정 셋에 덧붙임 1 더함 · 덧붙임 값 문구 대조 둘 (d₀ 2.6 / 2.3 Å · B1 46 원자) · selftest 89/89 · 깨 보기 넷 다 빨강 → 도구 지문 `608506267219225b…` 로 아래 블록을 고쳤다 (같은 블록을 다시 붙인다).

> ⏩ **12-01 저녁 — 블록 1 끝 (gabia)**: selftest 넷 통과 · Li₃Ag = **mp-865875** (옛 숫자 id · Fm-3m 225 · 원시 4 원자 · 입방 · MP DB 2026.09.28 · hull 같은 것 하나) · 기하 보고: 규칙 (a) 단순 격자 참 (최대 편차 0.0 Å) · 가장 가까운 꼴 **bcc a 3.2019 Å · 늘림 0.0 %** (fcc 4.0342 Å · 58.74 %) → bcc 초격자 (D0₃ 꼴) · 규칙 (b) d_hkl 후보는 출력이 45 줄에서 잘려 다 못 봤다 → 파일 셋을 git 에 올린 뒤 여기서 보고를 다시 낸다 → **덧붙임 2 (B8a) 제안** (사용자 비준 · 결과 전). kgy S0: ①–⑥ 통과 (입력 53 · DRY_RUN) · ⑦ 참고 줄 (`--query-compute-apps`) 실패로 ⑧ 전에 멈춤 — 참고 줄을 멈춤 조건으로 둔 블록 결함 · ⑦ 을 멈추지 않게 바꾼 ⑦'⑧ 블록을 드렸다. → **S0 시작 12-01 19:37:44** (tmux wad_s0 · 53 점 설정 균일성 ✓ key 588427be · 첫 점 도는 중). Li₃Ag 세 파일은 gabia 푸시 (8f0ae26cb) 로 저장소에 들어왔다.

> ⏩ **12-02 00:10 — S0 끝 (53/53) · 게이트 셋 FAIL** (기하만 · W 0 건 · kgy 검사 블록 = 파일 읽기만):
> bcc Li **FAIL** (가장 낮은 점 = 창 아래 끝 0.94 · BM3 V₀/V_ref ≈ 0.91 · 창 밖 외삽) · Li₁₅Ag **FAIL** (끝 0.94 · 외삽 ≈ 0.84) · Li₃P **FAIL** (헤시안 양정치 · 극소 a −2.6 % · c −3.1 % · 격자 ±2 % 밖) ·
> Li₂S PASS (V₀ 0.947 · 창 끝에서 한 칸 안) · LiCl PASS (0.972). 다섯 상 모두 **PBE+D3 최저점이 잠정 격자보다 작은 쪽** — agy EU 가 짚은 'PBE+D3 의 금속 Li 과결합' 과 같은 쪽이다.
> 도구가 다섯 상 PASS 를 요구해서 (`load_lattice`) 격자 파일은 gabia 로 **안 갔다** (설계대로) · 블록 2 못 건다. 사전등록 '어느 게이트든 FAIL 이면 라벨 · 새 계산은 사용자 결정 없이는 없다' → 사용자에게 물음.
> Li₁₅Ag 는 같은 2 % 칸마다 bcc Li × 16 보다 ≈ 31 meV 더 오른다 (거의 일정 · 0.8 GPa 꼴의 덧힘) — Ag 6 % 로는 큰 차라 다시 잴 때 Ag 쪽 설정 (컷오프 · D3 Ag) 을 같이 본다 (해석 아님 · 표지).
>
> ⏩ **12-02 00:30 — S0b 가 시작을 안 했다 (내 블록 결함)**: ⑧ 의 `while tmux has-session -t wad_s0` 는 tmux 가 **이름 앞글자로도** 찾아서, S0 가 끝난 뒤 **자기 세션 `wad_s0b`** 를 `wad_s0` 로 잡고 영원히 기다렸다 (계산 0 · 60 초마다 자기 확인).
> 고친 블록 = 기다림 루프만 닫고 같은 실행기 · 잠금 · 집계로 다시 (기다리기는 **정확한 이름 `=wad_s0`**) · **앞으로 tmux 대상은 전부 `=이름`** (`has-session` · `kill-session` · 감시 줄).

## 순서 — 지금 붙여넣는 것 · 나중에 붙여넣는 것

| 언제 | 어디 | 블록 | 하는 일 | 끝 표지 |
|---|---|---|---|---|
| **지금 ①** | gabia | 블록 1 (새 판) | worktree `/data/work/wt_wad_u` 를 새 판으로 · 도구 · 사전등록 sha256 · selftest 넷 (CPU python · QE 아님 · GPU 안 씀) · Li₃Ag 기하 보고 (덧붙임 2 판정) · RUN 폴더 | `== 끝` |
| **지금 ②** (① 과 순서 없음) | kgy | **S0b 블록 (새)** | 새 worktree `~/wt_wad_s0b` (도는 `~/wt_wad_s0` 는 안 건드린다) · PP 둘 sha256 · S0b 입력 (Li₃Ag 7 점 · 설정 키 588427be = S0 와 같음) · DRY_RUN · tmux `wad_s0b` (tmux `wad_s0` 가 끝나고 잠금 `.s0.lock` 이 풀리면 GPU pw.x · 집계 · PASS 면 gabia 로) | tmux 끝 · `s0b_lattice.json` 이 gabia RUN 에 |
| 돌고 있음 | kgy | S0 블록 | tmux `wad_s0` (12-01 19:37 시작 · 옛 도구 그대로 · **다시 붙이지 않는다**) | `s0_lattice.json` 이 gabia RUN 에 |
| 나중 ③ (S0 격자가 온 뒤) | gabia | 블록 2 (새 판) | 격자 확인 (판 · 게이트) · §3 맞춤 다시 (기하만) · 계획 (격자 판 이유가 찍힌다) · 큐 DRY_RUN · tmux `wad_u` | 큐 로그 `■ U 단계 잡 끝` |
| 나중 ④ (S0b 격자가 온 뒤 · ③ 뒤) | gabia | **B8a 덧붙이기 블록 (새)** | 미리 보기 (정합 판정 · 셀 · 원자 수) · `--append_b8a` · 큐가 돌면 그대로 (다음 차례에 본다) · 안 돌면 다시 건다 | `--status` 의 `B8a: 덧붙임 2 · …` 줄 |
| 나중 ⑤ | gabia · kgy | 감시 | `watch -n 30` — 진행만 | — |
| 사용자가 부를 때만 | gabia | 판독 | `agc_li.py --readout` (W 를 찍는다 · UMA 표지 · 보고값 아님 · B8a 갈래 포함) | — |

⚠ U 단계 격자는 S0 (PBE+D3 고정셀 EOS) 값이다 (사전등록 §7 · §3 다시 맞춤 규칙) — 그래서 gabia 큐는 S0 뒤에만 건다. S0 는 작은 셀이라 몇 시간 어림.
⚠ B 자리 2 단계 (tmux `bsite_s2`) 가 끝나면 예외가 소멸한다 — 큐는 도는 잡만 끝내고 새 잡을 안 띄운다 (종료 15). 그 뒤 gabia 혼자 이어 돌리기는 새 결정. B8a 는 다른 쌍 뒤에 서므로 소멸 전에 못 끝날 수 있다 (아래 Q16).
⚠ ④ 는 ③ 뒤 (plan.json 이 있어야 덧붙인다 — 없으면 도구가 거부). S0b 가 S0 보다 늦게 온다 (S0b 는 S0 끝을 기다린다).

## 도구 (이 노트와 같은 커밋 · 브랜치 wad-b8a-addendum2 → 푸시 뒤 claude/friendly-meitner-lldvar · sha256 은 블록이 대조한다)

| 파일 | 무엇 | sha256 |
|---|---|---|
| `tools/wad/agc_li.py` | 카드 도구 — S0 · **S0b** 입력 · 집계 · Li₃Ag 보고 (규칙 (a) 덧붙임 2) · §3 맞춤 · 계획 (격자 판 허용 목록) · **B8a 덧붙이기** · 잡 · 파생 잡 · 실행 · 진행 · 대조 · 판독 | `f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300` |
| `tools/wad/agc_li_mutations.py` | **새** — agc_li 깨기 시험 (잠금 함수 조건마다 · 새 검사 · 결속 · `--selftest` 음성 포함) | `9c27d207d8c7386fd9da8b47fccf3cfd9aa3e0a9a7ecf2b16fd0c8754b114fdb` |
| `db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` | 사전등록 (덧붙임 2 판) | `c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59` |
| `tools/wad/agc_li_queue_gabia.sh` | 그대로 — gabia 공존 큐 (가드 ①–⑦ · selftest · `--mutate`) | `567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0` |
| `tools/wad/build_aprime_interfaces.py` | 그대로 — 맞춤 (match.py 이식) · Λ · G6 주 변형 · 층 슬랩 · 세 상자 | `f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a` |
| `tools/wad/relax_uma_d3.py` | 그대로 — 색인 마스크 이완 · 단일점 · ATM 열 · LJ 시험 계산기 | `392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794` |
| `tools/wad/build_aprime_s3.py` | 그대로 — `qe_input(smearing=, tstress=)` | `5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52` |
| `tools/wad/se_sym_slab.py` | 그대로 | `bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d` |
| `tools/doping/run_force_check_scf.sh` | 그대로 — kgy S0 · S0b 실행기 (ldd 런타임 · GPU · 완료 판정 · 이어 돌리기) | `e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9` |

시험 (이 세션 · CPU · 모의 계산기): agc_li selftest 175/175 (옛 89 그대로 통과 · 옛 'Li₃Ag 7 점' 하나는 S0b 로 옮김 · 새 86) · 깨기 79/79 빨강 (전수 78/79 → 남은 하나 '조성 비' 는 시험 (같은 원소 · 틀린 비) 을 더해 빨강 · 면 조성 묶음 넷 다시 4/4 — 시험을 더하기만 해 나머지 78 은 그대로 빨강이라 전수를 다시 돌리지 않았다) (agc_li_mutations · 잠금 함수 조건마다 · 새 검사 · 결속 — CLAUDE.md '잠금 경로는 전수') ·
옛 도구와 바이트 대조 — S0 입력 53 개 · 다섯 상 기본 모형 145 잡 (파일 · meta) · s0_plan.json (사전등록 지문 칸만 다름) 같음 · build_aprime_interfaces 97/97 · relax_uma_d3 51/51 · 큐 selftest 35/35.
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
| **합 (계획)** | **240 잡** | 이완 ≈ 223 · 단일점 ≈ 350 |
| **B8a (덧붙이기 뒤)** | 16 (부정합) · 17 (정합) | B8a 포아송 1 (Li(110) · B8a 의 F · 7 점) · 고립 2 · 붙음 9 (+ 정합이면 bcc 이어짐 1) · 두께 대조 3 (Li₃Ag 6 면 + Li 9 층) · γLi 변형본 1 |

자원 (어림 · 결과 전): 사전등록 §7 — 이완 하나 1–10 분 (SE 쌍 UMA 실측 42–485 s @ 308–666 원자) ⇒ U 단계 ≈ 10–20 GPU-h (이 큐는 35–435 원자 · 단일점은 초 단위).
메모리 — §16 어림: 잡 하나 최대 예약 ≈ 1.5–3.5 GB (SE 쌍 실측 308–332 원자 2.4–2.7 GB) + CUDA 컨텍스트 ≈ 0.5 GB · 상한 6,000 MiB (가드 ③ · torch 상한) · B8a 두께 대조 435 원자도 이 안 어림 (666 원자 실측 범위 안).
B 자리 pw.x 36.2 GB (12-01 07:40 실측) + 우리 ≤ 4 GB ≈ 40 / 48 GB — 시작 문턱 38,000 · 합계 감시 45,500.
S0 (kgy): 53 점 (bcc Li 1 원자 7 · Li₂S 3 원자 7 · LiCl 2 원자 7 · Li₁₅Ag 16 원자 7 · Li₃P 8 원자 25) · 점마다 GPU 수 분 어림 · 메모리 ≤ 2 GB 어림.
S0b (kgy): Li₃Ag 원시 4 원자 · 7 점 · k 9 9 9 (0.20 규칙) · 같은 설정 (실행기 키 588427be) · 점마다 GPU 수 분 어림 — S0 가 끝난 뒤 같은 잠금으로 (두 pw.x 를 겹치지 않는다).

## 블록 1 — gabia (지금 · 검사용 CPU python · GPU 안 씀 · 새 판으로 올림)

```bash
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① 판 받기 ($W · 받은 Li₃Ag 셋이 untracked 로 남아 있으면 저장소 판과 sha256 가 같을 때만 지우고 checkout 이 되살린다 · /data/work/wt_bsite 는 안 건드린다)" && if [ -e $W ]; then git -C $W fetch -q origin $B && ( cd $W && for f in $(git ls-files --others --exclude-standard db/structures | grep 'li3ag_'); do [ "$(git show FETCH_HEAD:$f 2>/dev/null | sha256sum)" = "$(sha256sum < $f)" ] && rm -f $f && echo "  untracked $f = 저장소 판 → 지움"; done; true ) && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 사전등록 지문 (sha256)" && ( cd $W && printf '%s\n' "f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" | sha256sum -c - ) \
 && echo "== ③ selftest 넷 — 검사용 (CPU python · LJ/EMT 모의 계산기 · QE 아님 · GPU 안 씀 · 합 ≈ 4 분)" \
 && $PY $W/tools/wad/build_aprime_interfaces.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && $PY $W/tools/wad/relax_uma_d3.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && $PY $W/tools/wad/agc_li.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && bash $W/tools/wad/agc_li_queue_gabia.sh --selftest | tail -1 | tee /dev/stderr | grep -q "✅" \
 && echo "== ④ Li₃Ag (저장소 판 · 받기 없음)" && ls $W/db/structures/li3ag_mp-865875* \
 && echo "== ⑤ Li₃Ag 기하 보고 — 덧붙임 2 판정 (규칙 (a) 늘림 ≤ 1 % · 0.3 Å · 바탕 (110) 면 · 에너지 없음)" && $PY $W/tools/wad/agc_li.py --li3ag_report --li3ag_dir $W/db/structures | $PY -c "import json,sys; [print(' ', k, json.dumps(v, ensure_ascii=False)[:190]) for k, v in json.load(sys.stdin).items()]" \
 && echo "== ⑥ RUN 폴더 (kgy 가 S0 · S0b 격자를 여기로 보낸다)" && mkdir -p $R && ls -ld $R \
 && echo "== ⑦ 지금 GPU · tmux (참고 · 멈추지 않는다 · B 자리 pw.x)" && { nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; tmux ls 2>/dev/null | grep -E "bsite_s2|wad_u"; true; } \
 && echo "== 끝" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ① 에서 멈추면 (`untracked … would be overwritten`) 그 파일이 저장소 판과 다른 것이다 — 지우지 않고 멈춘 것이니 파일 이름을 알려 주면 다음 세션이 본다.
- ⑤ 보고: `rule_a_addendum2` (통과 · 늘림 · 편차 · 자리 하나 원자 하나) · `parent_bcc110` (면 지수 4 · 주기 면 1 · 면 조성 Li₃Ag · d₁₁₀) · 옛 칸 (`nearest_metric` — fcc 칸은 위 어림 · 판정에 안 씀) · 규칙 (b) 후보 8.

## 블록 S0 — kgy (돌고 있음 · 12-01 19:37 시작 · **다시 붙이지 않는다** — 기록용 · S0 를 처음부터 다시 할 때만)

```bash
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/wt_wad_s0; R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; P=$HOME/work/pseudo_wadu; G=root@121.78.116.27; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python
( echo "== ⓪ tmux wad_s0 가 돌면 멈춘다 (~/wt_wad_s0 · 도는 S0 를 안 건드린다 — S0b 는 아래 'S0b 블록')" && if tmux has-session -t wad_s0 2>/dev/null; then echo "  ⛔ wad_s0 가 돈다 — 이 블록은 붙이지 않는다"; false; fi \
 && echo "== ① 판 받기 (worktree $W · ~/lldvar 는 linked worktree — git-dir 로 묻는다)" && git -C $MAIN rev-parse --git-dir >/dev/null && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 사전등록 지문 (sha256)" && ( cd $W && printf '%s\n' "f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" | sha256sum -c - ) \
 && echo "== ③ selftest 둘 — 검사용 (CPU python · 모의 계산기 · QE 아님 · ≈ 1 분)" && $PY $W/tools/wad/agc_li.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" && bash $W/tools/doping/run_force_check_scf.sh --selftest | tail -1 \
 && echo "== ④ PP 다섯 (gabia /data/work/pseudo · 비밀번호 없이 · sha256 = 사전등록 §8)" && mkdir -p $P && for f in li_pbe_v1.4.uspp.F.UPF P.pbe-n-rrkjus_psl.1.0.0.UPF s_pbe_v1.4.uspp.F.UPF cl_pbe_v1.4.uspp.F.UPF Ag_ONCV_PBE-1.0.oncvpsp.upf; do [ -s $P/$f ] || scp -q -o BatchMode=yes $G:/data/work/pseudo/$f $P/ || exit 1; done \
 && ( cd $P && printf '%s\n' "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1.4.uspp.F.UPF" "2d112dfec2e2d9b75a971574d9116aa92249988177791659bbcd2ba15f23c20c  P.pbe-n-rrkjus_psl.1.0.0.UPF" "84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df  s_pbe_v1.4.uspp.F.UPF" "5b1ebdea1e5ba743fba0100806206287e1f7f00460c7e6f19791446beaee0655  cl_pbe_v1.4.uspp.F.UPF" "0494aa5927b754b42d3e72535636f215b4658e9b437e639dbc09674c36c8059a  Ag_ONCV_PBE-1.0.oncvpsp.upf" | sha256sum -c - ) \
 && echo "== ⑤ S0 입력 (bcc Li · Li₂S · LiCl · Li₃P · Li₁₅Ag — 고정셀 · relax 이온만 · mv 0.01 · 52/520 · D3 2체 · Li₃Ag 는 S0b 로 따로)" && { { [ -e $R/s0/s0_plan.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --s0_inputs --out $R/s0 --pseudo_dir $P; } \
 && echo "== ⑥ 실행기 점검 (DRY_RUN · 계산 안 함)" && { DO=$(DRY_RUN=1 LOCK=$R/.s0.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0 2>&1); printf '%s\n' "$DO" | tail -4 | cut -c1-140; printf '%s' "$DO" | grep -q "DRY_RUN — 계산은 하지 않았다"; } \
 && echo "== ⑦ GPU 지금 (참고 · 멈추지 않는다 — 점마다 실행기가 여유 6,000 MiB 를 다시 본다)" && { nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu --format=csv,noheader; A=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader 2>/dev/null); echo "  compute: ${A:-없음 (조회 실패 포함)}"; true; } \
 && echo "== ⑧ tmux wad_s0 (GPU pw.x run · 끝나면 집계 — 게이트만 찍음 · 전부 PASS 면 격자 파일을 gabia RUN 으로)" && { { tmux has-session -t wad_s0 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_s0 "MIN_FREE_MIB=6000 LOCK=$R/.s0.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0 >> $R/s0_run.log 2>&1; $PY $W/tools/wad/agc_li.py --s0_collect $R/s0 --out $R/s0_lattice.json >> $R/s0_run.log 2>&1 && scp -q -o BatchMode=yes $R/s0_lattice.json $G:/data/work/runs/wad_agc_li_u_2026_12_01/ 2> $R/s0_send.err && echo \"[\$(date '+%m-%d %H:%M:%S')] s0_lattice.json → gabia\" >> $R/s0_run.log; sleep 5"; } && sleep 3 && tmux ls | grep wad_s0 \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 도는 S0 의 집계 (tmux 안 `--s0_collect`) 는 **옛 도구** (`~/wt_wad_s0` · 608506…) 로 돈다 — 그 격자 파일의 `prereg_sha256 = 14bd1d4e` 를 새 도구가 허용 목록으로 받는다 (블록 2 ① 이 판을 찍는다).

## 블록 S0b — kgy (지금 · 블록 1 과 순서 없음 · 검사용 CPU selftest + GPU pw.x run 은 tmux 안에서 S0 가 끝난 뒤)

```bash
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/wt_wad_s0b; R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; P=$HOME/work/pseudo_wadu; G=root@121.78.116.27; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python
( echo "== ① 판 받기 (새 worktree $W · 도는 S0 의 ~/wt_wad_s0 는 안 건드린다 · ~/lldvar 는 linked worktree — git-dir 로 묻는다)" && git -C $MAIN rev-parse --git-dir >/dev/null && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 사전등록 지문 (sha256)" && ( cd $W && printf '%s\n' "f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" | sha256sum -c - ) \
 && echo "== ③ selftest 둘 — 검사용 (CPU python · 모의 계산기 · QE 아님 · GPU 안 씀 · ≈ 1 분)" && $PY $W/tools/wad/agc_li.py --selftest | tail -1 | tee /dev/stderr | grep -q "✅" && bash $W/tools/doping/run_force_check_scf.sh --selftest | tail -1 \
 && echo "== ④ PP 둘 (Li · Ag — S0 블록이 받은 것 · sha256 = 사전등록 §8)" && ( cd $P && printf '%s\n' "02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5  li_pbe_v1.4.uspp.F.UPF" "0494aa5927b754b42d3e72535636f215b4658e9b437e639dbc09674c36c8059a  Ag_ONCV_PBE-1.0.oncvpsp.upf" | sha256sum -c - ) \
 && echo "== ⑤ S0b 입력 (Li₃Ag mp-865875 원시 4 원자 · 부피 ±6 % 7 점 · S0 와 같은 함수 · 따로 $R/s0b)" && { { [ -e $R/s0b/s0b_plan.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --s0b_inputs --out $R/s0b --pseudo_dir $P --li3ag_dir $W/db/structures; } \
 && echo "== ⑥ 실행기 점검 (DRY_RUN · 계산 안 함 · 점검 잠금은 따로 — 도는 S0 잠금을 안 잡는다 · 설정 키 = S0 의 588427be)" && { DO=$(DRY_RUN=1 LOCK=$R/.s0b_dry.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0b 2>&1); printf '%s\n' "$DO" | tail -4 | cut -c1-140; printf '%s' "$DO" | grep -q "key 588427be" && printf '%s' "$DO" | grep -q "DRY_RUN — 계산은 하지 않았다"; } \
 && echo "== ⑦ S0 지금 (참고 · 멈추지 않는다)" && { tmux ls 2>/dev/null | grep -E "wad_s0"; echo "  S0 출력 $(ls $R/s0/*/scf.out 2>/dev/null | wc -l) / 53"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; true; } \
 && echo "== ⑧ tmux wad_s0b (tmux wad_s0 가 없어지고 잠금 .s0.lock 이 풀리면 GPU pw.x run · 같은 잠금 · 끝나면 집계 — 게이트만 · PASS 면 gabia RUN 으로)" && { { tmux has-session -t wad_s0b 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_s0b "while tmux has-session -t wad_s0 2>/dev/null; do sleep 60; done; flock $R/.s0.lock true; echo \"[\$(date '+%m-%d %H:%M:%S')] S0 끝 확인 — S0b 시작\" >> $R/s0b_run.log; MIN_FREE_MIB=6000 LOCK=$R/.s0.lock bash $W/tools/doping/run_force_check_scf.sh $R/s0b >> $R/s0b_run.log 2>&1; $PY $W/tools/wad/agc_li.py --s0b_collect $R/s0b --out $R/s0b_lattice.json >> $R/s0b_run.log 2>&1 && scp -q -o BatchMode=yes $R/s0b_lattice.json $G:/data/work/runs/wad_agc_li_u_2026_12_01/ 2> $R/s0b_send.err && echo \"[\$(date '+%m-%d %H:%M:%S')] s0b_lattice.json → gabia\" >> $R/s0b_run.log; sleep 5"; } && sleep 3 && tmux ls | grep wad_s0b \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- S0b 는 S0 와 **같은 잠금** (`$R/.s0.lock`) 으로 돈다 — wad_s0 tmux 가 끝나고 (집계 · gabia 보내기 포함) 잠금이 풀린 뒤에만 시작한다 (두 pw.x 를 겹치지 않는다). 기다리는 동안 GPU 를 안 쓴다.
- 여유 VRAM 6,000 MiB 아래면 실행기가 물러난다 (남은 점은 안 던짐 · 집계가 INCOMPLETE 라 안 보낸다) — 같은 tmux 명령을 다시 걸면 끝난 점은 건너뛴다.
- 끝나면 `--s0b_collect` (게이트만 화면) → PASS 면 gabia `/data/work/runs/wad_agc_li_u_2026_12_01/s0b_lattice.json` (kgy → gabia scp · 비밀번호 없이 · 안 되면 `s0b_send.err`).

## 블록 2 — gabia (나중 · S0 격자가 gabia 에 온 뒤 · 블록 1 새 판 뒤)

```bash
W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① S0 격자 파일 (kgy 가 보낸 것) · 사전등록 판 · 게이트 (값은 안 찍는다)" && ls -l $R/s0_lattice.json && sha256sum $R/s0_lattice.json | cut -c1-16 && $PY -c "import json,sys; d=json.load(open(sys.argv[1])); print('  prereg', d.get('prereg_sha256', '없음')[:16], '· 게이트', {k: v.get('gate') for k, v in d['phases'].items()})" $R/s0_lattice.json \
 && echo "== ② 도구 · 사전등록 지문 다시 (블록 1 과 같은 판)" && ( cd $W && printf '%s\n' "f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" | sha256sum -c --quiet - ) && echo "  같음" \
 && echo "== ③ §3 맞춤 다시 (S0 격자 · 기하만 — 사전등록 표와 다른 칸은 둘 다 적힌다 · 격자 판이 허용 목록 밖이면 여기서 멈춘다)" && $PY $W/tools/wad/agc_li.py --match --lattice $R/s0_lattice.json | tee $R/match_s0.txt | tail -12 | cut -c1-170 \
 && echo "== ④ 계획 (P0 잡 둘 · 격자 판 이유가 찍힌다 · 있으면 건너뜀 · B8a 는 S0b 뒤 따로)" && { { [ -e $R/plan.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --plan $R --lattice $R/s0_lattice.json | cut -c1-200; } \
 && echo "== ⑤ 큐 점검 (DRY_RUN · 결정 셋 · B 자리 생존 · 감시 파일 · 다음 잡 · 안 띄움)" && DRY_RUN=1 TOOL_SHA16=f7d98abd46ea2166 bash $W/tools/wad/agc_li_queue_gabia.sh | tail -4 | tee /dev/stderr | grep -q "DRY_RUN — 띄우지 않았다" \
 && echo "== ⑥ tmux wad_u (B 자리 옆 · 한 번에 하나 · 가드 ①–⑦)" && { { tmux has-session -t wad_u 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_u "TOOL_SHA16=f7d98abd46ea2166 bash $W/tools/wad/agc_li_queue_gabia.sh >> $R/queue.log 2>&1; sleep 5"; } && sleep 20 && tail -n 4 $R/queue.log | cut -c1-150 \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ④ 의 줄 `격자 판 덧붙임 1 판 — kgy S0 …` = 허용 목록으로 받았다는 뜻 (지금 판이면 `지금 판`). 목록 밖이면 ③ 에서 `⛔ … 허용 목록도 아니다` 로 멈춘다.
- `--match` 표는 기하 (셀 · 변형 · Λ) 만 — 사전등록 §3 표와 다른 칸이 있으면 둘 다 적힌다 (§3 '둘 다 적고 새 셀을 쓴다' · 결과를 본 선택 아님).
  셀이 없어지는 쌍이 있으면 계획이 멈춘다 (§17 U1 · U3 · U4 갈래 — 사용자).
- 큐는 tmux `wad_u` — 멈추면 이유가 `$R/queue_STOPPED.txt` 에 남는다 (종료 코드는 큐 머리글).

## 블록 B8a 덧붙이기 — gabia (나중 · S0b 격자가 gabia 에 온 뒤 · 블록 2 뒤 · 큐가 돌고 있어도 된다)

```bash
W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① S0b 격자 파일 (kgy 가 보낸 것) · 판 · 게이트 · 구조 (값은 안 찍는다)" && ls -l $R/s0b_lattice.json && $PY -c "import json,sys; d=json.load(open(sys.argv[1])); print('  prereg', d.get('prereg_sha256', '없음')[:16], '· 게이트', d['phases']['Li3Ag'].get('gate'), '·', d['li3ag']['material_id'])" $R/s0b_lattice.json \
 && echo "== ② 도구 지문 (도는 큐와 같은 판 — 이 블록은 worktree 를 안 바꾼다)" && ( cd $W && printf '%s\n' "f7d98abd46ea2166eb155d84331fdd685d8d8513286e0e81c547d1d7a9bb0300  tools/wad/agc_li.py" "567b2e32851e109a2ff37b22154898373c26f5736d4a576ce93d85523122acb0  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" | sha256sum -c --quiet - ) && echo "  같음" \
 && echo "== ③ 계획 · 큐 (plan.json 이 먼저 · 큐 wad_u 는 그대로 둔다)" && ls -l $R/plan.json && { tmux has-session -t wad_u 2>/dev/null && echo "  큐 wad_u 도는 중 — 건드리지 않는다 (다음 잡 차례에 B8a 를 본다)" || echo "  큐 wad_u 없음 — ⑥ 에서 다시 건다"; true; } \
 && echo "== ④ 미리 보기 (아무것도 안 쓴다 · 정합 판정 · §3 셀 · 판 · 원자 수 — 기하만)" && $PY $W/tools/wad/agc_li.py --append_b8a $R --s0b_lattice $R/s0b_lattice.json --li3ag_dir $W/db/structures --dry_run | cut -c1-210 \
 && echo "== ⑤ 덧붙이기 (plan_b8a.json + 잡 P0__poisson_B8a · plan.json · 다른 잡 · 러너는 안 바뀐다 · 있으면 건너뜀)" && { { [ -e $R/plan_b8a.json ] && echo "  이미 있음 — 건너뜀"; } || $PY $W/tools/wad/agc_li.py --append_b8a $R --s0b_lattice $R/s0b_lattice.json --li3ag_dir $W/db/structures | head -1 | cut -c1-210; } \
 && echo "== ⑥ 큐 (돌면 그대로 · 없으면 점검 뒤 다시 건다 — 끝난 잡은 건너뛴다 · B 자리가 끝났으면 종료 15 로 안 건다)" && { if tmux has-session -t wad_u 2>/dev/null; then echo "  도는 중 — 그대로"; else DRY_RUN=1 TOOL_SHA16=f7d98abd46ea2166 bash $W/tools/wad/agc_li_queue_gabia.sh | tail -3 | tee /dev/stderr | grep -q "DRY_RUN — 띄우지 않았다" && tmux new -d -s wad_u "TOOL_SHA16=f7d98abd46ea2166 bash $W/tools/wad/agc_li_queue_gabia.sh >> $R/queue.log 2>&1; sleep 5" && sleep 20 && tail -n 3 $R/queue.log | cut -c1-150; fi; } \
 && echo "== ⑦ 진행 (값 없음 · B8a 줄)" && $PY $W/tools/wad/agc_li.py --status $R | grep -E "^P0|B8a" | cut -c1-170 \
 && echo "== 끝" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 도는 큐는 멈추지 않는다 — 큐는 잡이 끝날 때마다 `--next_jobs` 를 새로 부르고, 덧붙이기는 `plan_b8a.json` 을 먼저 (원자적) · 잡 폴더의 `job.json` 을 마지막에 쓴다 (`job.json` 이 없는 폴더는 잡 목록에 안 보인다). B8a 잡은 다른 쌍의 준비된 잡 **뒤** 에 선다.
- B8a 포아송 (`P0__poisson_B8a`) 이 끝나면 큐 안의 `--next_jobs` 가 B8a 기본 모형 (고립 2 · 위치 9 · 정합이면 +1) 을 만든다 · 9 점 뒤 두께 대조 3 · (110) γ 사다리 뒤 변형본 1.
- B8a 규칙에서 막히면 (예: 포아송 곡률 ≤ 0) `$R/b8a_blocked.json` 에 이유 · **B8a 만** 멈춘다 (다른 쌍은 그대로 · 큐도 안 선다) · `--status` 에 `⚠ B8a 막힘` 줄. 사용자 결정 뒤 그 파일을 지우면 다음 차례에 다시 본다.
- 정합 판정 줄 (④): `부정합 쌍 (|−6.6 %| > 1 %)` 꼴 — 차 · 갈래 · 그 갈래의 규칙 (덧점 · W_D) 은 `plan_b8a.json` `coherence` 에 그대로 남는다.

## 감시 (진행만 · 값 없음)

```bash
watch -n 30 'R=/data/work/runs/wad_agc_li_u_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_u|bsite_s2"; tail -n 3 $R/queue.log 2>/dev/null | cut -c1-140; /data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --status $R 2>/dev/null | cut -c1-140; tail -n 1 $R/queue_STOPPED.txt 2>/dev/null | cut -c1-140; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

```bash
watch -n 30 'R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_s0"; grep -aE "✓|⛔|끝|skip|게이트|gabia|S0b 시작" $R/s0_run.log $R/s0b_run.log 2>/dev/null | tail -n 5 | cut -c1-130; echo "S0 출력 $(ls $R/s0/*/scf.out 2>/dev/null | wc -l) / 입력 $(ls $R/s0/*/scf.in 2>/dev/null | wc -l) · S0b 출력 $(ls $R/s0b/*/scf.out 2>/dev/null | wc -l) / 입력 $(ls $R/s0b/*/scf.in 2>/dev/null | wc -l)"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

## 판독 (사용자가 부를 때만)

`/data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --readout /data/work/runs/wad_agc_li_u_2026_12_01 --out /data/work/runs/wad_agc_li_u_2026_12_01/u_readout.json`
— 쌍마다 W_U (9 위치 · 평균 · [min, max] · 최대 · 평균형 · G5) · G0 · 미끄러짐 · 두께 · G10 · G11 · G12 · B1 강체 · Li 이완판 (G7) · γLi 사다리 (G9 ①) · 판정 둘 ·
B8a (덧붙였으면) = 갈래 기록 + 정합이면 최대 W (덧점 포함) · 부정합이면 9 점 평균 (덧붙임 2 ③).
⛔ UMA 값 — 훑기 · 위치 고르기 전용 (개정 1 · 3) · 보고값 아님 · DEM 넘김 금지 · 다음은 V 확인 (B7 DFT 단일점 · gabia B 자리 뒤) · B8a 는 U 단계만 (덧붙임 2 ⑥).

## 덧붙임 3 (보고 · 마감 규칙 · 따로 파일 · 2026-12-01 비준)

- `db/properties/wad_agc_li_interfaces_prereg_addendum3_2026_12_01.json` · 결정 `D-2026-12-01-wad-agc-li-prereg-addendum3` (agy FC 처분 · 사용자 'ㅇㅇ 권고대로 해').
  - ① 요약표에 계면 방식 열 (정합 / 부정합) 과 모든 쌍의 평균형 W 를 같이 둔다 · 방식이 다른 쌍끼리는 평균형 열로만 견준다.
  - ② B8a 는 'U 단계만 (DFT 검증 없음)'.
  - ③ 큐 창 미완주면 pending.
  - ④ 두께 대조는 §4 그대로 (0.02 · 라벨만).
  - ⑤ 셀 맞춤 동률은 도구 그대로.
- 사전등록 파일 · 도구 · 블록은 안 바뀐다 (옛 S0 허용 목록 검사를 깨지 않으려고 따로 파일).

## 결과 전 규칙이 어디서 걸리나

- `agc_li.py --run_job` · `relax_masked` 화면: 잡 id · 스텝 · 벽시계 · 수렴 예/아니오 · `progress.json` 도 같다 (selftest 가 화면에 'eV' · 에너지 문자열이 없음을 본다).
- `--s0_collect` · `--s0b_collect` 화면: 상마다 점 수 · 게이트 · 문제 수만 · `--status`: 상마다 끝/전체 · 지금 잡 · 스텝 · 벽시계 · B8a 줄 (갈래 · 잡 끝/전체 · 막힘).
- `--append_b8a` 화면: 정합 갈래 · 차 (격자 기하) · §3 셀 · 변형 · Λ · 판 · 원자 수 — 에너지 없음.
- 큐 로그 · 장부 (`queue_coexist.tsv`): 잡 · 종료 코드 · 벽시계 · GPU/host MiB · 가드 · 시각.
- 파생 잡 (B1 강체 극소 d* · 평균형 위치 · γ 수렴 N) 은 도구가 규칙대로 원자료에서 고른다 — 화면에는 새 잡 id 만 나온다.

## 열린 질문 (사용자 · 권고)

- **Q1 B1 Li 바깥 SE 2 층 원자 수** — ✅ 덧붙임 1 ① (46 원자 · 중성).
- **Q2 U 단계 두께** · **Q3 가장자리 d₀** · **Q4 가장자리 판 '뒷면 2 층'** · **Q5 B7 역하중 Ag 층간** · **Q6 γLi 변형본 E_bulk** — ✅ 덧붙임 1 ②–④ (권고대로).
- **Q7 두께 대조 해석** — §4 '두꺼운 판' = Li +4 층 + 상대 +2 단위를 한 번에 (B1 = SE 4 층 + Li 11 층 · E1 = SE 4 층 + 가장자리 깊이 4) · G11 = SE 4 층만 (B1 · E1) — 따로 돈다 · B5ctl 은 넣고 B7rev (B7 의 민감도) 는 뺐다 · B8a 는 Li₃Ag 6 면 + Li 9 층. 권고: 그대로.
- **Q8 B8a Li₃Ag** — ✅ 덧붙임 2 (규칙 (a) 늘림 ≤ 1 % · 0.3 Å · 바탕 (110) · S0 · S0b 격자로 정합 판정 · S0b 따로 · 4 면 · Li 5 층 · d₀ 2.43 · U 단계만).
- **Q9 Li₃Ag 옛 id** — MP 검색 결과에는 id 가 하나뿐이다 → '옛 id: 문서에 따로 없음' 으로 적고 id 체계 (새 · 옛) 만 표시. 권고: 그대로.
- **Q10 B8b 계면층 Ag 자리** — '위 층 Ag' 가 없는 계면층은 자리 번호 최소 · 두께 대조 8 층은 홀수 층 규칙으로 Ag 4 (6.25 % 유지). 권고: 그대로.
- **Q11 S0 이온** — 고정셀 점마다 이온 이완 ('relax' · b2o3 DFT EOS 와 같은 방식 · 대칭 자리만 있는 상은 0 걸음 · Li₃Ag 도 자유 좌표 없음) · Li₃P 내부 z 는 MP 분수좌표를 S0 a · c 로 늘여 쓴다. 권고: 그대로.
- **Q12 B8a §3 맞춤의 상대 지수 상한 (덧붙임에 없는 도구 칸)** — 다른 쌍은 사전등록 §3 표의 NP 를 쓰는데 B8a 는 칸이 없다. 기하 훑기 (a_Li 3.42–3.45 · a₃ ±1 % · 결과 전): 가장 작은 3 % 맞춤이 늘 **지수 8 (≈ 232 Å²)** · 다음 9 · 지수 ≤ 7 에는 없다 → NP 8 은 경계라 **12** 로 뒀다 (고르는 셀 = 넓이 순 상위 10 개 중 메모리 최소라 NP 9 · 12 · 16 에서 같은 셀 · selftest). 권고: 12 그대로 (짧은 덧붙임 한 줄이면 충분).
- **Q13 B8a 는 큰 셀** — 부정합 갈래 셀 ≈ 232 Å² (25.6 × 9.1 Å · Li 층당 27 · 주 변형 ≈ 1.6 % 등방에 가까움) → 붙음 263 원자 · 두께 대조 435 원자 (다른 쌍 35–380). UMA 는 감당 (상한 6,000 MiB 안 어림) · D 는 덧붙임 2 ⑥ 로 보류. 권고: 그대로 (D 를 다시 열 때 이 크기를 같이 본다).
- **Q14 P0 포아송 잡 종류 버그 (고침 · 알림)** — 옛 도구는 `P0__poisson` 을 'sp' 로 적어 큐가 첫 잡 뒤 KeyError 로 섰을 것 (값 없음 · 블록 2 는 아직 안 돌았다). 고친 판만 쓴다 — 블록 2 가 새 판 지문을 본다.
- **Q15 규칙 (a) 늘림 계산 버그 (고침 · 알림)** — 대칭 아닌 행렬에 eigvalsh. 이상 격자에서는 같은 값이라 Li₃Ag 보고 (0.0 % · fcc 58.74 %) 와 덧붙임 2 문구는 그대로 · 늘어난 격자 판정만 바뀐다 (z 2 % → 1.33 %). 결정 문구를 고칠 필요는 없다.
- **Q16 B8a 순서 — 다른 쌍 뒤** (✅ 덧붙임 3 ③ 로 닫음 — 큐 창 안에 못 끝나면 U 표를 끝난 쌍으로 닫고 B8a 'pending' · 같은 계획으로만 채우거나 사용자 결정 'not run') — 'B8a 가 다른 쌍을 막지 않는다' 를 큐 순서까지 적용했다 → B 자리 2 단계가 먼저 끝나면 (예외 소멸 · 종료 15) B8a U 잡이 못 돌 수 있다. 권고: 그대로 (그때 gabia 혼자 B8a 만 이어 돌리기는 새 공존 · 단독 결정).

## 이 노트 · 도구가 못 하는 것

- V 확인 (B7 DFT 단일점 · 개정 3 ②) 입력을 만들지 않는다 — U 단계 끝 + B 자리 뒤 (gabia) 다음 일. B8a 의 D 단계 입력도 만들지 않는다 (덧붙임 2 ⑥).
- B2 · B4 DFT 프로브 · 외주 · LiCl(110) 대체 (U3 · U4) 는 D 단계를 다시 열 때만 (개정 3).
- UMA 값을 DEM 에 넘기지 않는다 · 표면 에너지로 면 · 종단을 고르지 않는다 · 대칭 등가 위치를 줄이지 않는다.
- 표본 간격 (2 s) 보다 빠른 VRAM 급등은 못 막는다 (그때 가드 ⑤ 가 예외를 닫는다).
- 허용 목록은 '지금 판 − 더한 키 = 옛 판' 만 증명한다 — 그 키 (덧붙임 2) 가 S0 설정을 안 바꿨다는 것은 덧붙임 문구 (④) 와 S0 입력 바이트 대조 (옛 도구 = 새 도구 · 53 개) 로 본 것이다.
- 덧붙임 2 는 mp-865875 에만 정했다 — 다른 Li₃Ag 구조 · 다른 {110} 변형 (점군이 낮은 질서) 은 도구가 거부하거나 결정적으로 하나만 고른다 (사용자 결정).
- S0b 를 기다리는 tmux 는 tmux 이름 (`wad_s0`) 과 잠금 (`.s0.lock`) 으로 S0 끝을 본다 — 다른 이름으로 S0 를 다시 걸면 못 본다 (잠금은 본다).
