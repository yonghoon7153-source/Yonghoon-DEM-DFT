---
title: W_ad Ag–C|Li U 단계 · S0 — 도구와 붙여넣기 블록 (gabia 공존 큐 wad_u · kgy bulk EOS · S0b · B8a 덧붙이기)
date: 2026-12-01
updated: 2026-12-02
tags: [wad, agc-li, uma, u-stage, s0-eos, s0b, s0r, addendum4, b8a, paste-blocks, gabia, kgy]
status: 도구 덧붙임 5 판 (결과 전 · W 0 건) · 지금 = kgy 블록 S0r (S0b 끝을 기다림) · gabia 블록 1 (새 판) · 나중 = (합친 S0 격자 PASS 뒤) gabia 블록 2 (큐 wad_u) · (S0b 격자 뒤) gabia B8a 덧붙이기 블록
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

> ⏩ **12-02 13:17:57 — U 단계 큐 시작 (gabia tmux `wad_u`)** — 블록 1 · 2 · B8a 덧붙이기 지나감 (사용자 감시 출력 13:18:40) · 결정 active ✓ · 판 torch 2.8.0+cu128 · fairchem 2.19.0 · ase 3.28.0 · repo `b09a823ad` · 첫 잡 `P0__eos_Li15Ag` (시작 전 GPU 36,216 MiB · host 51,437 MiB · B 자리 pw.x 옆) · 계획 ④ 통과 (B8b G6 3 % 안) · **B8a = 부정합 쌍 (|−6.160 %| > 1 %)** → 9 위치 · bcc 이어짐 덧점 없음 (덧붙임 2 ③) · P0 잡 3 (포아송 · Li₁₅Ag EOS · B8a 포아송). 값은 아직 0 건 (판독은 사용자가 부를 때만).

> ⏩ **12-02 — 덧붙임 5 도구 반영 (지문 `d91bf64b909398ca…` · 깨기 `22656c7e8e241530…`)** — 결과 전 · W 0 건 · 기하만 · 덧붙임 5 (`db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json` `eb02e767…` · 결정 `D-2026-12-02-wad-agc-li-prereg-addendum5` active · 덧붙임 · 사전등록 파일 · 원장은 안 고쳤다): B4 = LiCl(110) 6 층 ('LiCl(110) — LiCl(100) 아님') · B5ctl 뺌 ('맞춤 없음 (S0 격자 · 덧붙임 5 ②)') · B6 상한 20 · 'U 단계만 (DFT 검증 없음)' · 큐 맨 뒤 · E2 = Li(100) 7 층 ('Li(100) — 다른 쌍은 Li(110)') · 맞춤 표 둘 (`PICK` 계획 · `PICK_PREREG` 사전등록 재현) · 계획이 덧붙임 5 지문을 plan.json 에 적고 `_plan` 이 본다 — 블록 1 · 2 · B8a 의 도구 지문을 새 판으로 · 덧붙임 5 파일 줄을 더했다 (옛 S0 · S0b · S0r 블록은 기록이라 그대로) · selftest 328/328 · 깨기 250/250 빨강 · 큐 러너 안 바꿈.

> ⏩ **12-02 — 덧붙임 4 를 도구에 넣었다** (결과 전 · W 0 건 · 기하만 · 덧붙임 `db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json` `123af4e8…` · 결정 `D-2026-12-02-wad-agc-li-prereg-addendum4` active · 사전등록 파일 · 덧붙임 파일은 안 고쳤다):
> · `--s0_recenter` — 첫 판 격자 (`--lattice` · 그 파일이 첫 판 계획에 묶였고 지금 첫 판 출력으로 다시 낸 집계와 같아야 한다) 에서 ① 다시 잴 상을 규칙으로 고르고 (FAIL · PASS 인데 창 끝 한 칸 안) ② 새 가운데 = 첫 판 맞춤 극소 (입방 BM3 V₀ 등방 축척 · Li₃P 2 차 극소 `li3p_ideal(a, c)`) · 한계 (부피 18 % · Li₃P 6 %) 를 넘으면 라벨 'S0 창 이동 한계' 만 (값을 안 자른다 · 점 없음) ③ 같은 함수 `_s0_phase` · 같은 꼴 · 같은 설정 (키 588427be) · k 0.20 규칙을 새 셀에 — 원형을 늘리기 전에 첫 판 점을 같은 함수로 다시 만들어 바이트로 대조한다 · 한 번만 (다시 잰 판 · 이름 바꾼 다시 잰 판 거부) · INCOMPLETE 상이 있으면 통째로 거부.
> · `--s0r_collect` · `--s0br_collect` — 같은 게이트를 새 점만으로 (④ · 계획의 `first_points` 는 기록) · 다시 FAIL 이면 'S0 FAIL' (⑤) · `--s0_merge` — 첫 판 + 다시 잰 판 → 첫 판 schema 그대로 + `merged` (상마다 출처 · 두 격자 · 두 계획 · 덧붙임 4 sha256 · 첫 판 판 이유) · 다시 잰 판은 첫 판 격자 sha256 에 묶임 (다른 첫 판이면 거부) · 모든 상 PASS 일 때만 종료 0 (⑥).
> · 읽는 두 곳 (`load_lattice` · `load_s0b_lattice`) — 합친 파일은 결속 (덧붙임 4 파일 · 결정 · 묶임 · 출처 ↔ ①) 을 본 뒤에 받고, 다시 잰 판 파일을 그대로 주면 거부, **합치지 않은 첫 판 파일에 창 끝 PASS 상이 있으면 거부** (⑥ ⑦ — 도는 S0b 가 창 끝 PASS 로 gabia 에 가도 B8a 를 안 연다 · 아래 Q17).
> · 합성 첫 판 (12-02 게이트 꼴 · 기하만) 에서 고르기 = bcc Li · Li₁₅Ag · Li₃P (FAIL) + Li₂S (창 끝) · LiCl 그대로 → 새 점 46 (실제 kgy 첫 판으로 고른 결과는 블록 S0r ⑤ 가 찍는다). selftest 273/273 · 깨기 179/179 빨강 · 블록 셋 모래상자 (아래 시험 줄).
> · 블록 결함 하나 (고침 · 값 없음 · 결과 전): 블록 2 ③ ④ · B8a ④ ⑤ 는 도구 출력을 `| cut` · `| head` 로 넘겨 **도구가 거부해도 종료 코드가 묻혔다** (`⛔` 줄은 찍히는데 블록은 `== 끝` 까지 · 큐가 계획 없이 걸릴 수 있었다) — 이제 출력을 받아 두고 도구 종료 코드로 **그 단계에서** 멈춘다 (새 S0r ⑤ ⑥ 도 같은 꼴 · 모래상자로 확인).
> → **블록 S0r (kgy · 새)** · 블록 1 · 블록 2 · B8a 덧붙이기 블록의 지문을 새 판 (`661be331…`) 으로 · 블록 2 는 `s0_lattice_merged.json` 을 읽는다 · B8a 블록은 `s0b_lattice_merged.json` 이 있으면 그것을 · gabia 의 tmux 대상도 `=wad_u` (12-02 00:30 규칙).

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

> ⏩ **12-02 09:xx — S0r · S0br 끝 · 다시 잰 상 모두 PASS** (kgy · 46 + 7 점 · 기하만 · W 0 건) — `s0_lattice_merged.json` 07:55:05 · `s0b_lattice_merged.json` 07:56:16 → gabia.
> · 큐 러너 고침 (`=$BSITE_TMUX` · 지문 8146ddb7…) — 블록 1 · 2 · B8a 의 러너 지문을 바꿨다 (옛 S0 · S0b 블록은 기록이라 그대로).
> · 공존 (사용자 12-02 '권고대로' — 새 예외를 b2o3 사슬 옆에) 은 **만들지 않았다**: b2o3 카드 (`b2o3_bo_placement_estimand_2026_11_09.json` '실행') 가 '9 단계가 도는 동안 gabia 에 다른 GPU 잡 (UMA · pw.x) 을 띄우지 않는다' 를 운영 규칙으로 두고, 사슬 이완은 `GPU_EXCLUSIVE=1 MIN_FREE_MIB=45000` 이다 — 권고가 이 규칙을 못 본 채 나갔다.
>   B 자리 2 단계 끝 어림이 12-09 – 12-18 이라 U 단계 (UMA) 는 예외 (8) 안에서 끝날 가능성이 크다 · 못 끝나면 큐가 B 자리 끝에서 스스로 선다 (종료 15) → 그때 사용자에게 다시 묻는다 (b2o3 규칙과 같이).

## 순서 — 지금 붙여넣는 것 · 나중에 붙여넣는 것

| 언제 | 어디 | 블록 | 하는 일 | 끝 표지 |
|---|---|---|---|---|
| **지금 ①** | kgy | **블록 S0r (새 · 덧붙임 4)** | 새 worktree `~/wt_wad_s0r` · 지문 (도구 · 사전등록 · 덧붙임 4 · 실행기) · selftest 둘 (검사용 CPU) · 다시 잴 상 미리 보기 · S0r 입력 (합성 꼴이면 46 점) · DRY_RUN (키 588427be) · tmux `wad_s0r` (`=wad_s0b` 가 끝나고 잠금 `.s0.lock` 이 풀리면 GPU pw.x · 모으기 · 합치기 · 모든 상 PASS 면 gabia 로 · 그 뒤 S0b 가 다시 잴 상이면 s0br 도 같은 규칙) | `s0_lattice_merged.json` 이 gabia RUN 에 |
| **지금 ②** (① 과 순서 없음) | gabia | 블록 1 (새 판 `d91bf64b…` · 덧붙임 5) | worktree `/data/work/wt_wad_u` 를 새 판으로 · 도구 · 사전등록 sha256 · selftest 넷 (CPU python · QE 아님 · GPU 안 씀) · Li₃Ag 기하 보고 (덧붙임 2 판정) · RUN 폴더 | `== 끝` |
| 돌고 있음 | kgy | S0b 블록 (12-02 00:30 고친 판) | tmux `wad_s0b` (Li₃Ag 7 점 · 끝나면 집계 · PASS 면 `s0b_lattice.json` 을 gabia 로) | `s0b_lattice.json` |
| 끝남 | kgy | S0 블록 | 53/53 · 게이트 셋 FAIL (위 ⏩ 12-02 00:10) · `s0_lattice.json` 은 kgy 에만 · **다시 붙이지 않는다** (덧붙임 4 다시 재기는 블록 S0r) | — |
| 나중 ③ (합친 S0 격자가 온 뒤) | gabia | 블록 2 (새 판 · 덧붙임 5) | 합친 격자 확인 (판 · 출처 · 게이트) · §3 맞춤 다시 (기하만 · 덧붙임 5 판) · 계획 (덧붙임 5 결속 · 격자 판 이유가 찍힌다) · 큐 DRY_RUN · tmux `wad_u` | 큐 로그 `■ U 단계 잡 끝` |
| 나중 ④ (S0b 격자가 온 뒤 · ③ 뒤) | gabia | B8a 덧붙이기 블록 (새 판) | (합친 S0b 격자가 있으면 그것 · 없으면 첫 판 `s0b_lattice.json` — 창 끝이면 도구가 거부) · 미리 보기 (정합 판정 · 셀 · 원자 수) · `--append_b8a` · 큐가 돌면 그대로 (다음 차례에 본다) · 안 돌면 다시 건다 | `--status` 의 `B8a: 덧붙임 2 · …` 줄 |
| 나중 ⑤ | gabia · kgy | 감시 | `watch -n 30` — 진행만 | — |
| 사용자가 부를 때만 | gabia | 판독 | `agc_li.py --readout` (W 를 찍는다 · UMA 표지 · 보고값 아님 · B8a 갈래 포함) | — |

⚠ U 단계 격자는 S0 (PBE+D3 고정셀 EOS) 값이다 (사전등록 §7 · §3 다시 맞춤 규칙) — 그래서 gabia 큐는 S0 뒤에만 건다. S0 는 작은 셀이라 몇 시간 어림.
⚠ 덧붙임 4 뒤 U 단계 격자 = **합친 파일** `s0_lattice_merged.json` (첫 판 · 다시 잰 판 상마다 출처) — 격자 표지 'PBE+D3(BJ) 고정셀 EOS · 창 옮겨 한 번 더 (덧붙임 4)' · 첫 판 FAIL 기록은 그 파일의 상마다 `first_scan` 에 같이 있다. S0r 어림 46 점 · 점마다 ≈ 5 분 → ≈ 4 h (덧붙임 4 비용 어림).
⚠ B 자리 2 단계 (tmux `bsite_s2`) 가 끝나면 예외가 소멸한다 — 큐는 도는 잡만 끝내고 새 잡을 안 띄운다 (종료 15). 그 뒤 gabia 혼자 이어 돌리기는 새 결정. B8a 는 다른 쌍 뒤에 서므로 소멸 전에 못 끝날 수 있다 (아래 Q16).
⚠ ④ 는 ③ 뒤 (plan.json 이 있어야 덧붙인다 — 없으면 도구가 거부). S0b 가 S0 보다 늦게 온다 (S0b 는 S0 끝을 기다린다).

## 도구 (이 노트와 같은 커밋 · claude/friendly-meitner-lldvar · sha256 은 블록이 대조한다)

| 파일 | 무엇 | sha256 |
|---|---|---|
| `tools/wad/agc_li.py` | 카드 도구 — **덧붙임 5 (맞춤 표 둘 · B4 LiCl(110) · B5ctl 뺌 · B6 U 단계만 · 큐 맨 뒤 · E2 Li(100) 원시 칸 × 정수 초격자 · 결속)** · S0 · S0b 입력 · 집계 · **덧붙임 4 다시 재기 (`--s0_recenter`) · 모으기 (`--s0r_collect` · `--s0br_collect`) · 합치기 (`--s0_merge`) · 합친 격자 읽기** · Li₃Ag 보고 (규칙 (a) 덧붙임 2) · §3 맞춤 · 계획 (격자 판 허용 목록) · B8a 덧붙이기 · 잡 · 파생 잡 · 실행 · 진행 · 대조 · 판독 | `d91bf64b909398caa770876d2609480723bbee29dd0d7f26fca483669ceee840` |
| `tools/wad/agc_li_mutations.py` | agc_li 깨기 시험 (잠금 함수 조건마다 · 새 검사 · 결속 · 덧붙임 4 변이 100 · 덧붙임 5 변이 71 더함 · `--selftest` 음성 포함) | `22656c7e8e241530a20c413d9cde928b16ae1e149875ac01d05f4e70f19e8c0a` |
| `db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json` | 사전등록 (덧붙임 2 판 · 안 바뀜) | `c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59` |
| `db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json` | 덧붙임 4 (따로 파일 · 결정 `D-2026-12-02-wad-agc-li-prereg-addendum4` active · 도구가 파일 · 결정 · 원장 지문을 본다) | `123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b` |
| `db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json` | 덧붙임 5 (따로 파일 · 결정 `D-2026-12-02-wad-agc-li-prereg-addendum5` active · 계획이 파일 · 결정 · 원장 지문을 보고 plan.json 에 지문을 적는다) | `eb02e7677389bdbde51ca62e781a09fa0709922f16c7de29108f27f932114c22` |
| `tools/wad/agc_li_queue_gabia.sh` | ⏩ 12-02 고침 — B 자리 생존을 **정확한 tmux 이름** (`=$BSITE_TMUX`) 으로 (앞글자 일치 결함 · 시험 37 · 변이 13) · gabia 공존 큐 (가드 ①–⑦ · selftest · `--mutate`) | `8146ddb756f92cd78ac6d79bb40f227e3307516a1d8005cba177e8b05b0aa822` |
| `tools/wad/build_aprime_interfaces.py` | 그대로 — 맞춤 (match.py 이식) · Λ · G6 주 변형 · 층 슬랩 · 세 상자 | `f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a` |
| `tools/wad/relax_uma_d3.py` | 그대로 — 색인 마스크 이완 · 단일점 · ATM 열 · LJ 시험 계산기 | `392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794` |
| `tools/wad/build_aprime_s3.py` | 그대로 — `qe_input(smearing=, tstress=)` | `5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52` |
| `tools/wad/se_sym_slab.py` | 그대로 | `bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d` |
| `tools/doping/run_force_check_scf.sh` | 그대로 — kgy S0 · S0b 실행기 (ldd 런타임 · GPU · 완료 판정 · 이어 돌리기) | `e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9` |

시험 (덧붙임 5 판 · CPU · 모의 계산기 · QE · GPU 없음): agc_li selftest 328/328 (옛 273 — 계획 흐름은 시험 격자 (S0 원형 × 첫 판 극소 방향) 로 옮겨 원자 수 · B8a 칸 값을 그 격자로 고침 · 새 55 — 결속 셋 음성 · 문구 대조 14 · 사전등록 '대체 LiCl(110)' 행 재현 (73.6 Å² · −0.875 % 등방 · 93 = 48 + 45) · 시험 격자에서 계획용 쌍 12 맞춤 · 사전등록 짝 넷 맞춤 없음 · B4 판 (6 면 · d₁₁₀ · 두께 = PICK 두께 · 면 화학량론 음성) · E2 초격자 (직사각 판과 같은 자리 · 기운 행렬 · 층 id · 감김 · 음성) · E2 γLi 짝 = (100) · 포아송 Li100__E2 · B5ctl 없는 계획 · _plan 거부 넷 · B6 단계 라벨 · 판독 줄 · 큐 순서 (합성 목록 · 실제 큐) · _is_b6) · 깨기 250/250 빨강 (전수 · ≈ 48 분 · -j 4 · 컨테이너 재시작으로 끊겨 같은 원본 (도구 `d91bf64b…` · 깨기 `22656c7e…`) 으로 끝난 110 을 빼고 남은 140 을 이어 돌림 · 옛 179 (낡은 대상 둘 고침) + 덧붙임 5 71 · 계획 · 고르기 · 큐 순서를 바꾸는 P1 길이라 CLAUDE.md '전수') · 큐 러너 selftest 37/37 (안 바꿈 — 쌍 목록 · B5ctl · 순서 가정 없음 · 다음 잡은 도구 정렬).
(아래 = 덧붙임 4 판 기록) 시험 (덧붙임 4 판 · CPU · 모의 계산기 · QE · GPU 없음): agc_li selftest 273/273 (옛 175 그대로 통과 · 덧붙임 4 새 98 — 결속 · 문구 대조 · ① 경계 (정확히 0.96 · 1.04 V_ref · |x| 0.01 = 끝 아님) · ② 가운데 · 한계 (정확히 0.18 · 0.06 = 됨 · 넘으면 라벨 · 자르지 않음) · 맞춤 실패 가지 · 거부 (결정 proposed · 지문 · 폴더 · PP · 묶임 · 손댄 격자 · 원형 셀 · 원형 자리 · 설정 · 두 번 · 다시 잰 판 다시 · 이름 바꾼 판 · 계획 둘 · INCOMPLETE · 다시 잴 상 없음) · 모으기 (새 점만 · 'S0 FAIL' · 한계 라벨) · 합치기 (출처 · 다른 첫 판 · 손댄 고르기 · 옛 판 · 짝) · 합친 격자 읽기 (일곱 결속) · 합치지 않은 첫 판 창 끝 · S0b 갈래 (B8a 상대가 합친 배율 · a 를 받는다) · CLI 셋) · 깨기 179/179 빨강 (전수 · 옛 79 + 덧붙임 4 100 · P1 잠금 경로라 CLAUDE.md '전수') ·
옛 도구 (6e6917012 · 사전등록 14bd1d4e) 로 만든 첫 판 계획 · 격자 → 새 도구 다시 재기 · 합치기 · 읽기 (두 도구 집계 바이트 같음 · 허용 목록 이유가 합친 파일에 남는다) · 실행기 설정 키 (`run_force_check_scf.sh` 의 grep · tr · sort · md5 를 bash 로 그대로) 새 입력 46 + 7 모두 588427be ·
블록 셋 (S0r · 2 · B8a) 을 이 노트에서 그대로 꺼내 모래상자 (① git 만 건너뜀 · 가짜 tmux · scp · 실행기 · 진짜 도구) 에서 끝까지 — 양성 셋 `== 끝` (합친 두 파일만 보냄 · 다시 붙여도 보낸 파일 바이트 같음 · plan.json · plan_b8a.json 이 합친 격자로 · 출처 기록) · 음성 다섯이 그 단계에서 `⛔ 멈췄다` (손댄 첫 판 격자 → S0r ⑤ · 손댄 합친 파일 → 블록 2 ③ · §3 셀 없어짐 → 블록 2 ④ · 합친 S0b 없이 첫 판 창 끝 → B8a ④ · 다시 FAIL → 안 보냄) · S0b 가 창 안쪽이면 s0br 를 안 만든다.
(아래 = 덧붙임 2 판 기록) 시험 (이 세션 · CPU · 모의 계산기): agc_li selftest 175/175 (옛 89 그대로 통과 · 옛 'Li₃Ag 7 점' 하나는 S0b 로 옮김 · 새 86) · 깨기 79/79 빨강 (전수 78/79 → 남은 하나 '조성 비' 는 시험 (같은 원소 · 틀린 비) 을 더해 빨강 · 면 조성 묶음 넷 다시 4/4 — 시험을 더하기만 해 나머지 78 은 그대로 빨강이라 전수를 다시 돌리지 않았다) (agc_li_mutations · 잠금 함수 조건마다 · 새 검사 · 결속 — CLAUDE.md '잠금 경로는 전수') ·
옛 도구와 바이트 대조 — S0 입력 53 개 · 다섯 상 기본 모형 145 잡 (파일 · meta) · s0_plan.json (사전등록 지문 칸만 다름) 같음 · build_aprime_interfaces 97/97 · relax_uma_d3 51/51 · 큐 selftest 35/35.
UMA (fairchem) 는 이 세션에 없다 — 계산기는 시험용 LJ 로 대신했다 (흐름 · 제약 · 기록만 · 물리 아님).

## 잡 수 (쌍마다 · S0 격자에서도 같다 — 맞춤 셀이 바뀌면 원자 수만 바뀐다)

| 쌍 | 잡 | 내용 |
|---|---|---|
| B1s · B1l (LPSCl\|Li(100) 두 종단) | 각 26 | 고립 SE · Li 2 · 강체 d 훑기 9 위치 × 12 점 (단일점 108) · Li 이완판 9 · 평균형 대조 6 (SE 4 층 + Li 11 층 · SE 4 층만 — 고립 2 + 강체 12 점씩) |
| B2 · B3 · B4 (LiCl(110) · 덧붙임 5 ①) · B5 · B7 · E2 (Li(100) · 덧붙임 5 ④) | 각 15 | 고립 2 · 붙음 9 · 두께 대조 3 · γLi 변형본 1 (E2 = (100) 사다리) |
| B6 (U 단계만 · 큐 맨 뒤 · 덧붙임 5 ③) | 17 | 위 15 + G12 면 (ii) 고립 2 |
| B5ctl | 0 | 맞춤 없음 (S0 격자 · 덧붙임 5 ②) — 계산하지 않는다 |
| B8b | 16 | 고립 2 · 붙음 9 + bcc 이어짐 1 · 두께 대조 3 · γLi 변형본 1 |
| B7rev (역하중) | 11 | 고립 2 · 붙음 9 |
| E1 | 17 | 고립 2 · 붙음 9 · 두께 대조 3 · G11 (SE 4 층) 3 |
| γLi 사다리 | 19 | (110) 5–13 · (100) 7–17 · (111) 11–25 (홀수) |
| P0 | 2 | 포아송 층간 (11 변형 × 7 점) · Li₁₅Ag UMA EOS (7 점 · 정보) |
| **합 (계획 · 덧붙임 5)** | **225 잡** (B5ctl 15 뺌) | 이완 ≈ 208 · 단일점 ≈ 341 |
| **B8a (덧붙이기 뒤)** | 16 (부정합) · 17 (정합) | B8a 포아송 1 (Li(110) · B8a 의 F · 7 점) · 고립 2 · 붙음 9 (+ 정합이면 bcc 이어짐 1) · 두께 대조 3 (Li₃Ag 6 면 + Li 9 층) · γLi 변형본 1 |

자원 (어림 · 결과 전): 사전등록 §7 — 이완 하나 1–10 분 (SE 쌍 UMA 실측 42–485 s @ 308–666 원자) ⇒ U 단계 ≈ 10–20 GPU-h (쌍 잡 ≈ 88–793 원자 — 시험 격자 어림 · 단일점은 초 단위).
메모리 — §16 어림: 잡 하나 최대 예약 ≈ 1.5–3.5 GB (SE 쌍 실측 308–332 원자 2.4–2.7 GB) + CUDA 컨텍스트 ≈ 0.5 GB · 상한 6,000 MiB (가드 ③ · torch 상한) · B8a 두께 대조 ≈ 460 원자는 실측 범위 (≤ 666) 안 · **B6 (덧붙임 5 ③ · 시험 격자 어림) 잡별 원자: 고립 A 304 · B 165 · 붙음 469 (× 9) · 두께 대조 A 496 · B 297 · 붙음 793 · G12 A2 288 · B2 181 · γLi 변형본 5–13** — 두께 대조 붙음 793 은 실측 범위 밖이라 가드 ③ (6,000 MiB) 에 걸릴 수 있다 (걸리면 큐가 선다 · 종료 2 · B6 은 맨 뒤라 그때 다른 쌍은 끝나 있다).
B 자리 pw.x 36.2 GB (12-01 07:40 실측) + 우리 ≤ 4 GB ≈ 40 / 48 GB — 시작 문턱 38,000 · 합계 감시 45,500.
S0 (kgy): 53 점 (bcc Li 1 원자 7 · Li₂S 3 원자 7 · LiCl 2 원자 7 · Li₁₅Ag 16 원자 7 · Li₃P 8 원자 25) · 점마다 GPU 수 분 어림 · 메모리 ≤ 2 GB 어림.
S0b (kgy): Li₃Ag 원시 4 원자 · 7 점 · k 9 9 9 (0.20 규칙) · 같은 설정 (실행기 키 588427be) · 점마다 GPU 수 분 어림 — S0 가 끝난 뒤 같은 잠금으로 (두 pw.x 를 겹치지 않는다).
S0r (kgy · 덧붙임 4): 고른 상만 — 12-02 게이트 꼴이면 46 점 (bcc Li 7 · Li₁₅Ag 7 · Li₂S 7 · Li₃P 25) · 점마다 ≈ 5 분 (S0 실측) → ≈ 4 h · k 는 새 가운데 셀에서 0.20 규칙 (셀이 작아지면 k 가 늘 수 있다 — 합성 꼴 bcc Li 13 → 14) · S0br (Li₃Ag 7 점) 은 S0b 가 FAIL · 창 끝일 때만 · 같은 잠금.

## 블록 1 — gabia (지금 · 검사용 CPU python · GPU 안 씀 · 새 판으로 올림)

```bash
B=claude/friendly-meitner-lldvar; MAIN=/data/work/repo; W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python
( echo "== ① 판 받기 ($W · 받은 Li₃Ag 셋이 untracked 로 남아 있으면 저장소 판과 sha256 가 같을 때만 지우고 checkout 이 되살린다 · /data/work/wt_bsite 는 안 건드린다)" && if [ -e $W ]; then git -C $W fetch -q origin $B && ( cd $W && for f in $(git ls-files --others --exclude-standard db/structures | grep 'li3ag_'); do [ "$(git show FETCH_HEAD:$f 2>/dev/null | sha256sum)" = "$(sha256sum < $f)" ] && rm -f $f && echo "  untracked $f = 저장소 판 → 지움"; done; true ) && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 사전등록 · 덧붙임 4 · 5 지문 (sha256)" && ( cd $W && printf '%s\n' "d91bf64b909398caa770876d2609480723bbee29dd0d7f26fca483669ceee840  tools/wad/agc_li.py" "8146ddb756f92cd78ac6d79bb40f227e3307516a1d8005cba177e8b05b0aa822  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b  db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json" "eb02e7677389bdbde51ca62e781a09fa0709922f16c7de29108f27f932114c22  db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json" | sha256sum -c - ) \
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

## 블록 S0 — kgy (끝남 · 12-01 19:37 – 12-02 00:10 · 53/53 · **다시 붙이지 않는다** — 기록용 · 덧붙임 4 다시 재기는 블록 S0r)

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

## 블록 S0b — kgy (돌고 있음 · 기록용 — 12-02 00:30 고친 판 (기다림 `=wad_s0`) 으로 다시 걸었다 · 아래는 처음 판)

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
- ⚠ 이 블록 ⑧ 의 기다림 줄 (`has-session -t wad_s0`) 은 12-02 00:30 결함판이다 (기록) — 지금 도는 S0b 는 고친 판 (`=wad_s0`) · 다시 붙일 일이 있으면 tmux 대상을 전부 `=이름` 으로.

## 블록 S0r — kgy (지금 · 덧붙임 4 · 검사용 CPU selftest + GPU pw.x run 은 tmux 안에서 S0b 가 끝난 뒤)

```bash
B=claude/friendly-meitner-lldvar; MAIN=$HOME/lldvar; W=$HOME/wt_wad_s0r; R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; P=$HOME/work/pseudo_wadu; G=root@121.78.116.27; U=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/home/kgy/apps/miniforge3/envs/uma/bin/python; A="$PY $W/tools/wad/agc_li.py"; X="bash $W/tools/doping/run_force_check_scf.sh"
( echo "== ① 판 받기 (새 worktree $W · 도는 S0b 의 ~/wt_wad_s0b · 끝난 S0 의 ~/wt_wad_s0 는 안 건드린다 · ~/lldvar 는 linked worktree — git-dir 로 묻는다)" && git -C $MAIN rev-parse --git-dir >/dev/null && if [ -e $W ]; then git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD; fi && git -C $W log --oneline -1 | cut -c1-100 \
 && echo "== ② 도구 · 사전등록 · 덧붙임 4 · 실행기 지문 (sha256)" && ( cd $W && printf '%s\n' "661be331b1ca0e96369c94e48531d930383727c97ff1e045b726c7bf70b3b534  tools/wad/agc_li.py" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b  db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json" | sha256sum -c - ) \
 && echo "== ③ selftest 둘 — 검사용 (CPU python · 모의 계산기 · QE 아님 · GPU 안 씀 · ≈ 1 분)" && $A --selftest | tail -1 | tee /dev/stderr | grep -q "✅" && $X --selftest | tail -1 \
 && echo "== ④ 첫 판 S0 (끝남 · 계획 · 격자 파일 · 게이트만 — 값은 안 찍는다)" && ls -l $R/s0/s0_plan.json $R/s0_lattice.json && $PY -c "import json,sys; d=json.load(open(sys.argv[1])); print('  prereg', d.get('prereg_sha256', '없음')[:16], '· 게이트', {k: v.get('gate') for k, v in d['phases'].items()})" $R/s0_lattice.json \
 && echo "== ⑤ 다시 잴 상 미리 보기 (덧붙임 4 ① ② · 아무것도 안 씀 · 기하만 — 이유 · 새 가운데 V_c/V_ref · a/a₀ · c/c₀ · 한계 라벨)" && { { [ -e $R/s0r/s0r_plan.json ] && echo "  이미 있음 — 건너뜀 (고르기는 $R/s0r/s0r_plan.json 의 selection)"; } || { O=$($A --s0_recenter $R/s0 --out $R/s0r --pseudo_dir $P --lattice $R/s0_lattice.json --dry_run 2>&1); r=$?; printf '%s\n' "$O" | cut -c1-200; [ $r = 0 ]; }; } \
 && echo "== ⑥ S0r 입력 (있으면 건너뜀 · 같은 함수 _s0_phase · 같은 꼴 · 같은 설정 · k 0.20 규칙을 새 가운데 셀에)" && { { [ -e $R/s0r/s0r_plan.json ] && echo "  이미 있음 — 건너뜀"; } || { O=$($A --s0_recenter $R/s0 --out $R/s0r --pseudo_dir $P --lattice $R/s0_lattice.json 2>&1); r=$?; printf '%s\n' "$O" | tail -2 | cut -c1-200; [ $r = 0 ]; }; } \
 && echo "== ⑦ 실행기 점검 (DRY_RUN · 계산 안 함 · 점검 잠금은 따로 — 도는 S0b 잠금을 안 잡는다 · 설정 키 = S0 의 588427be)" && { DO=$(DRY_RUN=1 LOCK=$R/.s0r_dry.lock $X $R/s0r 2>&1); printf '%s\n' "$DO" | tail -4 | cut -c1-140; printf '%s' "$DO" | grep -q "key 588427be" && printf '%s' "$DO" | grep -q "DRY_RUN — 계산은 하지 않았다"; } \
 && echo "== ⑧ S0b 지금 (참고 · 멈추지 않는다 — S0b 가 FAIL · 창 끝이면 tmux 안에서 s0br 를 같은 규칙으로 · 아니면 첫 판 그대로)" && { tmux ls 2>/dev/null | grep -E "wad_s0"; echo "  S0b 출력 $(ls $R/s0b/*/scf.out 2>/dev/null | wc -l) / 7 · s0b_lattice.json $([ -e $R/s0b_lattice.json ] && echo 있음 || echo 아직)"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; true; } \
 && echo "== ⑨ tmux wad_s0r (=wad_s0b · =wad_s0 가 없어지고 잠금 .s0.lock 이 풀리면 GPU pw.x run · 모으기 · 합치기 — 게이트만 · 모든 상 PASS 면 합친 파일을 gabia 로 · 그 뒤 S0b 가 다시 잴 상이면 s0br 도)" && { { tmux has-session -t =wad_s0r 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_s0r "while tmux has-session -t =wad_s0b 2>/dev/null || tmux has-session -t =wad_s0 2>/dev/null; do sleep 60; done; flock $R/.s0.lock true; echo \"[\$(date '+%m-%d %H:%M:%S')] S0b 끝 확인 — S0r 시작\" >> $R/s0r_run.log; MIN_FREE_MIB=6000 LOCK=$R/.s0.lock $X $R/s0r >> $R/s0r_run.log 2>&1; $A --s0r_collect $R/s0r --out $R/s0r_lattice.json >> $R/s0r_run.log 2>&1; $A --s0_merge $R/s0_lattice.json $R/s0r_lattice.json --out $R/s0_lattice_merged.json >> $R/s0r_run.log 2>&1 && scp -q -o BatchMode=yes $R/s0_lattice_merged.json $G:$U/s0_lattice_merged.json 2> $R/s0r_send.err && echo \"[\$(date '+%m-%d %H:%M:%S')] s0_lattice_merged.json → gabia\" >> $R/s0r_run.log; if [ -e $R/s0b_lattice.json ] && [ ! -e $R/s0br/s0br_plan.json ]; then $A --s0_recenter $R/s0b --out $R/s0br --pseudo_dir $P --li3ag_dir $W/db/structures --lattice $R/s0b_lattice.json >> $R/s0br_run.log 2>&1; fi; if [ -e $R/s0br/s0br_plan.json ]; then DRY_RUN=1 LOCK=$R/.s0br_dry.lock $X $R/s0br 2>&1 | grep -q 'key 588427be' && flock $R/.s0.lock true && MIN_FREE_MIB=6000 LOCK=$R/.s0.lock $X $R/s0br >> $R/s0br_run.log 2>&1; $A --s0br_collect $R/s0br --out $R/s0br_lattice.json >> $R/s0br_run.log 2>&1; $A --s0_merge $R/s0b_lattice.json $R/s0br_lattice.json --out $R/s0b_lattice_merged.json >> $R/s0br_run.log 2>&1 && scp -q -o BatchMode=yes $R/s0b_lattice_merged.json $G:$U/s0b_lattice_merged.json 2> $R/s0br_send.err && echo \"[\$(date '+%m-%d %H:%M:%S')] s0b_lattice_merged.json → gabia\" >> $R/s0br_run.log; fi; sleep 5"; } && sleep 3 && tmux ls | grep wad_s0r \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ⑤ 는 고르기 · 새 가운데를 **기하로만** 찍는다 (상마다 `고름 (①-(a) · (b))` · `그대로` · 새 가운데 `V_c/V_ref` · `a/a₀ · c/c₀` · 한계를 넘으면 `⚠ S0 창 이동 한계 — 점 없음`). 에너지는 안 찍는다. 고르기는 도구가 첫 판 격자에서 규칙으로 한다 (블록은 ⑤ 뒤에 멈추지 않는다) — 12-02 게이트 (④) 라면 bcc Li · Li₁₅Ag · Li₃P (FAIL) · Li₂S (창 끝) 고름 · LiCl 그대로다. ④ 의 게이트가 12-02 기록과 다르면 다른 첫 판 파일이니 그 출력을 보고한다.
- ⑤ ⑥ 이 `⛔` 로 멈추는 때 (그 단계에서 `⛔ 멈췄다` · 아무것도 안 만든다): 첫 판 격자 파일이 첫 판 계획에 안 묶였거나 지금 첫 판 출력으로 다시 낸 집계와 다르다 (손댄 파일 · 바뀐 출력) · INCOMPLETE 상 · 다시 잴 상 없음 · PP 폴더가 첫 판과 다르다 · 원형으로 다시 만든 첫 판 점이 바이트로 다르다 · 덧붙임 4 결속.
- tmux `wad_s0r` 는 **정확한 이름** (`=wad_s0b` · `=wad_s0`) 과 잠금 `.s0.lock` 으로 S0b 끝을 본다 (기다리는 동안 GPU 를 안 쓴다 · 두 pw.x 를 겹치지 않는다). 합치기 (`--s0_merge`) 는 첫 판 + 다시 잰 판 · 모든 상 PASS 일 때만 종료 0 → 그때만 gabia `$U/s0_lattice_merged.json` 으로 (안 되면 `s0r_send.err`).
- S0b 쪽 (⑦ 덧붙임 4): tmux 안에서 S0b 첫 판 격자가 있고 s0br 계획이 없으면 `--s0_recenter $R/s0b --out $R/s0br` 를 한 번 부른다 — Li₃Ag 가 PASS 이고 창 끝이 아니면 도구가 `⛔ 다시 잴 상 없음` 으로 거부하고 (= 다시 잴 필요 없음 · 첫 판 `s0b_lattice.json` 그대로 · 그것은 S0b tmux 가 PASS 면 이미 보냈다) 아무것도 안 만든다 (`s0br_run.log`). FAIL · 창 끝이면 7 점을 같은 키로 돌리고 합친 `s0b_lattice_merged.json` 을 PASS 면 gabia 로.
- 여유 VRAM 6,000 MiB 아래면 실행기가 물러난다 (남은 점은 안 던짐 · 모으기가 INCOMPLETE 라 합친 파일이 PASS 가 아니어서 안 보낸다) — tmux 가 끝난 뒤 이 블록을 다시 붙이면 ⑥ 은 건너뛰고 끝난 점도 건너뛴다.
- 다시 잰 상이 다시 FAIL 이면 'S0 FAIL' 라벨 (⑤ 한 번만) · 한계를 넘은 상은 'S0 창 이동 한계' — 둘 다 합친 파일이 PASS 가 아니라 안 보낸다 → 그 격자가 필요한 쌍은 도구가 거부하고 사용자에게 다시 묻는다.

## 블록 2 — gabia (나중 · 합친 S0 격자가 gabia 에 온 뒤 · 블록 1 새 판 뒤)

```bash
W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python; S=$R/s0_lattice_merged.json
( echo "== ① 합친 S0 격자 (kgy 가 보낸 것 · 덧붙임 4 ⑥) · 사전등록 판 · 첫 판 판 · 덧붙임 4 · 상마다 출처 · 게이트 (값은 안 찍는다)" && ls -l $S && sha256sum $S | cut -c1-16 && $PY -c "import json,sys; d=json.load(open(sys.argv[1])); m=d.get('merged') or {}; print('  prereg', d.get('prereg_sha256', '없음')[:16], '· 첫 판', str(m.get('first_prereg_sha256'))[:16], '· 덧붙임 4', str(m.get('addendum4_sha256'))[:16], '· 출처', m.get('phase_source'), '· 게이트', {k: v.get('gate') for k, v in d['phases'].items()})" $S \
 && echo "== ② 도구 · 사전등록 · 덧붙임 4 · 5 지문 다시 (블록 1 과 같은 판)" && ( cd $W && printf '%s\n' "d91bf64b909398caa770876d2609480723bbee29dd0d7f26fca483669ceee840  tools/wad/agc_li.py" "8146ddb756f92cd78ac6d79bb40f227e3307516a1d8005cba177e8b05b0aa822  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b  db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json" "eb02e7677389bdbde51ca62e781a09fa0709922f16c7de29108f27f932114c22  db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json" | sha256sum -c --quiet - ) && echo "  같음" \
 && echo "== ③ §3 맞춤 다시 (합친 S0 격자 · 기하만 · 덧붙임 5 판 — B4 LiCl(110) · B6 상한 20 · E2 Li(100) · B5ctl 계획 밖 라벨 · 사전등록 표와 다른 칸은 둘 다 적힌다 · 격자 판 · 합친 파일 결속이 안 맞으면 여기서 멈춘다)" && { O=$($PY $W/tools/wad/agc_li.py --match --lattice $S 2>&1); r=$?; printf '%s\n' "$O" > $R/match_s0.txt; printf '%s\n' "$O" | tail -12 | cut -c1-170; [ $r = 0 ]; } \
 && echo "== ④ 계획 (덧붙임 5 결속을 본다 · 쌍 12 · P0 잡 둘 · 격자 판 이유가 찍힌다 · 있으면 건너뜀 · B8a 는 S0b 뒤 따로)" && { { [ -e $R/plan.json ] && echo "  이미 있음 — 건너뜀"; } || { O=$($PY $W/tools/wad/agc_li.py --plan $R --lattice $S 2>&1); r=$?; printf '%s\n' "$O" | cut -c1-200; [ $r = 0 ]; }; } \
 && echo "== ⑤ 큐 점검 (DRY_RUN · 결정 셋 · B 자리 생존 · 감시 파일 · 다음 잡 · 안 띄움)" && DRY_RUN=1 TOOL_SHA16=d91bf64b909398ca bash $W/tools/wad/agc_li_queue_gabia.sh | tail -4 | tee /dev/stderr | grep -q "DRY_RUN — 띄우지 않았다" \
 && echo "== ⑥ tmux wad_u (B 자리 옆 · 한 번에 하나 · 가드 ①–⑦)" && { { tmux has-session -t =wad_u 2>/dev/null && echo "  이미 걸려 있음 — 건너뜀"; } || tmux new -d -s wad_u "TOOL_SHA16=d91bf64b909398ca bash $W/tools/wad/agc_li_queue_gabia.sh >> $R/queue.log 2>&1; sleep 5"; } && sleep 20 && tail -n 4 $R/queue.log | cut -c1-150 \
 && echo "== 끝 (감시 블록으로)" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- ① 의 `출처` = 상마다 첫 판 (`s0`) · 다시 잰 판 (`s0r`) · 게이트가 다섯 다 PASS 여야 kgy 가 보낸다 (아니면 파일이 안 온다). ④ 의 줄 `격자 판 지금 판` = 합친 파일의 판 (지금 판) — 첫 판의 판 이유 (`덧붙임 1 판 — kgy S0 …` · 허용 목록) 는 계획의 `lattice.merged_from.first_prereg_accept` 에 남는다. 합친 파일의 결속 (덧붙임 4 파일 · 결정 · 묶임 · 출처 ↔ ①) 이 안 맞으면 ③ 에서 `⛔` 로 멈춘다 · 다시 잰 판 파일 (`s0r_lattice.json`) 이나 합치지 않은 첫 판 (`s0_lattice.json`) 을 주면 도구가 거부한다.
- `--match` 표는 기하 (셀 · 변형 · Λ) 만 — 사전등록 §3 표와 다른 칸이 있으면 둘 다 적힌다 (§3 '둘 다 적고 새 셀을 쓴다' · 결과를 본 선택 아님).
  덧붙임 5 판: B4 · B6 · E2 줄 끝 `[사전등록 짝 …]` · B5ctl 줄 '맞춤 없음 (S0 격자 · 덧붙임 5 ②) — 계획 밖' · 대조 줄은 B4 를 사전등록 '대체 LiCl(110)' 행과 견준다 (E2 Li(100) · B5ctl 은 견줄 행 없음).
  ⚠ B8b (고정 4×2 정합 셀) · E1 (고정 SE 셀) 은 §3 맞춤이 아니라 이 표에 없다 — 합친 격자의 B8b G6 (|a(Li₁₅Ag)/a(Li) − 1| ≤ 3 %) 는 ④ 계획이 처음 본다 (넘으면 ④ 에서 `⛔ … G6 거부` 로 멈춘다).
  셀이 없어지는 쌍이 있으면 계획이 멈춘다 (§17 U1 · U3 · U4 갈래 — 사용자).
- 큐는 tmux `wad_u` — 멈추면 이유가 `$R/queue_STOPPED.txt` 에 남는다 (종료 코드는 큐 머리글).

## 블록 B8a 덧붙이기 — gabia (나중 · S0b 격자가 gabia 에 온 뒤 · 블록 2 뒤 · 큐가 돌고 있어도 된다)

```bash
W=/data/work/wt_wad_u; R=/data/work/runs/wad_agc_li_u_2026_12_01; PY=/data/apps/miniforge3/envs/uma/bin/python; SB=$R/s0b_lattice_merged.json; [ -e $SB ] || SB=$R/s0b_lattice.json
( echo "== ① S0b 격자 (kgy 가 보낸 것 · 합친 파일 s0b_lattice_merged.json 이 있으면 그것 · 덧붙임 4 ⑦) · 판 · 출처 · 게이트 · 구조 (값은 안 찍는다)" && ls -l $SB && $PY -c "import json,sys; d=json.load(open(sys.argv[1])); m=d.get('merged') or {}; print('  prereg', d.get('prereg_sha256', '없음')[:16], '· 출처', m.get('phase_source', '첫 판 그대로'), '· 게이트', d['phases']['Li3Ag'].get('gate'), '·', d['li3ag']['material_id'])" $SB \
 && echo "== ② 도구 지문 (도는 큐와 같은 판 — 이 블록은 worktree 를 안 바꾼다)" && ( cd $W && printf '%s\n' "d91bf64b909398caa770876d2609480723bbee29dd0d7f26fca483669ceee840  tools/wad/agc_li.py" "8146ddb756f92cd78ac6d79bb40f227e3307516a1d8005cba177e8b05b0aa822  tools/wad/agc_li_queue_gabia.sh" "f479c4d0ccc3ac2886cf9f03b25137210a80cdbb5c0c001d2687258ae3d1330a  tools/wad/build_aprime_interfaces.py" "392064fecdaf3672020c1ecde91774984fda703e687537cb6801fb1abbef6794  tools/wad/relax_uma_d3.py" "5894625b88645e7e1fd39b429f576c1e2f014483cb49c55d4828945edf298f52  tools/wad/build_aprime_s3.py" "bff4e0d423950593612bf708b9010fccdb589a8fcb23f8a54541e458ddf96e8d  tools/wad/se_sym_slab.py" "e2d6f72873e0e4f646a1a8ff6145c455b93fc39e2a4445486ca22b9721b903a9  tools/doping/run_force_check_scf.sh" "c3a62f0806e1c1f776bf22777aec1443c757f99408690e379807074d132aeb59  db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json" "123af4e826830732a4b2bd6ad5f80f79bff924d629f26cf69d6d70cc456baf2b  db/properties/wad_agc_li_interfaces_prereg_addendum4_2026_12_02.json" "eb02e7677389bdbde51ca62e781a09fa0709922f16c7de29108f27f932114c22  db/properties/wad_agc_li_interfaces_prereg_addendum5_2026_12_02.json" | sha256sum -c --quiet - ) && echo "  같음" \
 && echo "== ③ 계획 · 큐 (plan.json 이 먼저 · 큐 wad_u 는 그대로 둔다)" && ls -l $R/plan.json && { tmux has-session -t =wad_u 2>/dev/null && echo "  큐 wad_u 도는 중 — 건드리지 않는다 (다음 잡 차례에 B8a 를 본다)" || echo "  큐 wad_u 없음 — ⑥ 에서 다시 건다"; true; } \
 && echo "== ④ 미리 보기 (아무것도 안 쓴다 · 정합 판정 · §3 셀 · 판 · 원자 수 — 기하만)" && { O=$($PY $W/tools/wad/agc_li.py --append_b8a $R --s0b_lattice $SB --li3ag_dir $W/db/structures --dry_run 2>&1); r=$?; printf '%s\n' "$O" | cut -c1-210; [ $r = 0 ]; } \
 && echo "== ⑤ 덧붙이기 (plan_b8a.json + 잡 P0__poisson_B8a · plan.json · 다른 잡 · 러너는 안 바뀐다 · 있으면 건너뜀)" && { { [ -e $R/plan_b8a.json ] && echo "  이미 있음 — 건너뜀"; } || { O=$($PY $W/tools/wad/agc_li.py --append_b8a $R --s0b_lattice $SB --li3ag_dir $W/db/structures 2>&1); r=$?; printf '%s\n' "$O" | head -1 | cut -c1-210; [ $r = 0 ]; }; } \
 && echo "== ⑥ 큐 (돌면 그대로 · 없으면 점검 뒤 다시 건다 — 끝난 잡은 건너뛴다 · B 자리가 끝났으면 종료 15 로 안 건다)" && { if tmux has-session -t =wad_u 2>/dev/null; then echo "  도는 중 — 그대로"; else DRY_RUN=1 TOOL_SHA16=d91bf64b909398ca bash $W/tools/wad/agc_li_queue_gabia.sh | tail -3 | tee /dev/stderr | grep -q "DRY_RUN — 띄우지 않았다" && tmux new -d -s wad_u "TOOL_SHA16=d91bf64b909398ca bash $W/tools/wad/agc_li_queue_gabia.sh >> $R/queue.log 2>&1; sleep 5" && sleep 20 && tail -n 3 $R/queue.log | cut -c1-150; fi; } \
 && echo "== ⑦ 진행 (값 없음 · B8a 줄)" && $PY $W/tools/wad/agc_li.py --status $R | grep -E "^P0|B8a" | cut -c1-170 \
 && echo "== 끝" \
) || echo "⛔ 멈췄다 — 마지막 '==' 줄이 멈춘 단계"
```

- 도는 큐는 멈추지 않는다 — 큐는 잡이 끝날 때마다 `--next_jobs` 를 새로 부르고, 덧붙이기는 `plan_b8a.json` 을 먼저 (원자적) · 잡 폴더의 `job.json` 을 마지막에 쓴다 (`job.json` 이 없는 폴더는 잡 목록에 안 보인다). B8a 잡은 다른 쌍의 준비된 잡 **뒤** 에 선다.
- B8a 포아송 (`P0__poisson_B8a`) 이 끝나면 큐 안의 `--next_jobs` 가 B8a 기본 모형 (고립 2 · 위치 9 · 정합이면 +1) 을 만든다 · 9 점 뒤 두께 대조 3 · (110) γ 사다리 뒤 변형본 1.
- B8a 규칙에서 막히면 (예: 포아송 곡률 ≤ 0) `$R/b8a_blocked.json` 에 이유 · **B8a 만** 멈춘다 (다른 쌍은 그대로 · 큐도 안 선다) · `--status` 에 `⚠ B8a 막힘` 줄. 사용자 결정 뒤 그 파일을 지우면 다음 차례에 다시 본다.
- 정합 판정 줄 (④): `부정합 쌍 (|−6.6 %| > 1 %)` 꼴 — 차 · 갈래 · 그 갈래의 규칙 (덧점 · W_D) 은 `plan_b8a.json` `coherence` 에 그대로 남는다.
- 덧붙임 4 ⑦: S0b Li₃Ag 가 FAIL 이거나 창 끝 한 칸 안이면 kgy tmux `wad_s0r` 가 s0br 를 다시 재고 합친 `s0b_lattice_merged.json` 을 (PASS 면) 보낸다 — 이 블록은 그 파일이 있으면 그것을 쓴다. 합친 파일이 없는데 첫 판 `s0b_lattice.json` 이 창 끝이면 ④ 에서 `⛔ … 창 끝 한 칸 안` 으로 멈춘다 (B8a 를 그 격자로 안 만든다).

## 감시 (진행만 · 값 없음)

```bash
watch -n 30 'R=/data/work/runs/wad_agc_li_u_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_u|bsite_s2"; tail -n 3 $R/queue.log 2>/dev/null | cut -c1-140; /data/apps/miniforge3/envs/uma/bin/python /data/work/wt_wad_u/tools/wad/agc_li.py --status $R 2>/dev/null | cut -c1-140; tail -n 1 $R/queue_STOPPED.txt 2>/dev/null | cut -c1-140; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
```

```bash
watch -n 30 'R=$HOME/work/runs/wad_agc_li_s0_2026_12_01; tmux ls 2>/dev/null | grep -E "wad_s0"; grep -aE "✓|⛔|끝|skip|게이트|gabia|시작|출처" $R/s0b_run.log $R/s0r_run.log $R/s0br_run.log 2>/dev/null | tail -n 6 | cut -c1-130; echo "S0b $(ls $R/s0b/*/scf.out 2>/dev/null | wc -l)/$(ls $R/s0b/*/scf.in 2>/dev/null | wc -l) · S0r $(ls $R/s0r/*/scf.out 2>/dev/null | wc -l)/$(ls $R/s0r/*/scf.in 2>/dev/null | wc -l) · S0br $(ls $R/s0br/*/scf.out 2>/dev/null | wc -l)/$(ls $R/s0br/*/scf.in 2>/dev/null | wc -l)"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader'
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
- `--s0_recenter` 화면 (덧붙임 4): 상마다 고름 · 이유 · 새 가운데 (V_c/V_ref · a/a₀ · c/c₀ — 기하) · 점 수 · k · 라벨 — 에너지 없음 (맞춤 실패 가지의 '가장 낮은 점' 도 계획에 점 이름만 · 값은 안 적는다).
  `--s0r_collect` · `--s0br_collect` · `--s0_merge`: 상마다 점 수 · 출처 · 게이트 · 라벨만 (격자 값은 파일에만).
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

- **Q17 덧붙임 4 — 엄격하게 읽은 곳 (도구 칸 · 알림)** — ① INCOMPLETE 상이 하나라도 있으면 다시 재기를 **통째로** 거부한다 (덧붙임은 'INCOMPLETE 상은 다시 가운데로 잡지 않는다' — 그 점을 먼저 다시 돌린다) ·
  ② 합치지 않은 첫 판 파일 (`s0_lattice.json` · `s0b_lattice.json`) 에 PASS 지만 창 끝 한 칸 안인 상이 있으면 **읽는 두 곳이 거부**한다 (⑥ 'U 단계 격자 = 합친 파일' · ⑦ — 도는 S0b 가 창 끝 PASS 로 gabia 에 가도 B8a 가 그 격자로 안 열린다 · 창은 도구 상수 ±6 % · Li₃P 원형 a₀ c₀ 로 다시 만든다) ·
  ③ 다시 재기는 첫 판 격자 파일 (`--lattice`) 을 지금 첫 판 출력으로 다시 집계해 같은지 (상대 1e-9) 보고 · PP 폴더 글자도 첫 판과 같아야 한다 · 원형을 같은 함수로 다시 만든 첫 판 점이 바이트로 같아야 한다 (12-02 옛 도구 6e6917012 계획 · 격자로 시험 — 같다).
  권고: 그대로.
- **Q18 ② 가 방향을 안 정하는 경우 (도구 칸)** — 맞춤이 실패했는데 가장 낮은 점이 창 끝이 아니면 (입방) · Li₃P 헤시안이 양정치가 아닌데 가장 낮은 격자점에 끝 (±2 %) 성분이 없으면 라벨 'S0 다시 잡기 규칙 밖' 만 남기고 점을 안 만든다 (지어내지 않는다 · 사용자) ·
  Li₃P 가장 낮은 격자점이 한 성분만 끝이면 그 성분만 한 칸 (1 %) 더 · 다른 성분은 그 점 값 그대로. 12-02 첫 판은 다섯 상 맞춤이 다 됐다 (BM3 V₀ 유한 · Li₃P 헤시안 양정치) — 이 가지는 안 탄다. 권고: 그대로.
- **Q19 경계 비교 자리** — 끝 (0.02 · 0.01) · 한계 (0.18 · 0.06) 를 소수 9 자리로 반올림해 견준다 (정확히 경계 = 끝 아님 · 한계와 같음 = 됨 · 1e-9 보다 작은 부동소수 잡음이 경계를 넘기지 않게). 권고: 그대로.

- **Q20 §3 맞춤의 격자 민감도 (알림 · 기하만 · 결과 아님)** — 잠정 격자에서 a_Li 만 바꿔 보면 (한 칸씩 · 시험) −1 % 에서 B4 · −1.7 % 에서 B2 · B4 · B5 · B5ctl · B6 · E2 · −2.5 ~ −3.2 % 에서 B2 · B3 · B5ctl · B6 · E2 가 3 % 맞춤을 잃는다 (흑연 a 는 고정이라 흑연 쌍이 먼저 빠진다 · 다른 상을 같이 줄인 합성 격자에서는 B4 · B5ctl · B6 · E2). 12-02 첫 판의 bcc Li 외삽 (V₀/V_ref ≈ 0.907 → a ≈ 3.32 Å) 근처로 다시 잰 값이 나오면 블록 2 ④ (`--plan`) 가 §17 U1 · U3 · U4 갈래로 멈출 수 있다 (이제 그 단계에서 멈춘다 — 위 블록 결함). 권고: 지금 할 일 없음 — 다시 잰 뒤 블록 2 ③ 표로 보고 그때 사용자 결정.

## 이 노트 · 도구가 못 하는 것

- V 확인 (B7 DFT 단일점 · 개정 3 ②) 입력을 만들지 않는다 — U 단계 끝 + B 자리 뒤 (gabia) 다음 일. B8a 의 D 단계 입력도 만들지 않는다 (덧붙임 2 ⑥).
- B2 DFT 프로브 · 외주 (U3) 는 D 단계를 다시 열 때만 (개정 3) · B4 는 덧붙임 5 ① 로 LiCl(110) (옛 U4 대체 면 · 'LiCl(100) 아님') — 사전등록 LiCl(100) 과 같은 양이 아니다 (면 표지 없이 견주지 않는다).
- 덧붙임 5: B6 은 U 단계만 (V · D 잡 · D 위치를 내지 않는다 · 판독 §10 고르기는 U 대조에만 'D 위치 아님') · B5ctl 이 빠져 B5 의 Li 면 (110) 선택이 면 대조로 확인되지 않는다 · B6 맨 뒤는 큐 정렬만 (B8a 가 늦게 덧붙으면 그 전에 이미 돈 B6 잡이 있을 수 있다) · 시험 격자 값은 시험용 (합친 격자는 gabia 에만).
- UMA 값을 DEM 에 넘기지 않는다 · 표면 에너지로 면 · 종단을 고르지 않는다 · 대칭 등가 위치를 줄이지 않는다.
- 표본 간격 (2 s) 보다 빠른 VRAM 급등은 못 막는다 (그때 가드 ⑤ 가 예외를 닫는다).
- 허용 목록은 '지금 판 − 더한 키 = 옛 판' 만 증명한다 — 그 키 (덧붙임 2) 가 S0 설정을 안 바꿨다는 것은 덧붙임 문구 (④) 와 S0 입력 바이트 대조 (옛 도구 = 새 도구 · 53 개) 로 본 것이다.
- 덧붙임 2 는 mp-865875 에만 정했다 — 다른 Li₃Ag 구조 · 다른 {110} 변형 (점군이 낮은 질서) 은 도구가 거부하거나 결정적으로 하나만 고른다 (사용자 결정).
- S0b 를 기다리는 tmux 는 tmux 이름 (`wad_s0`) 과 잠금 (`.s0.lock`) 으로 S0 끝을 본다 — 다른 이름으로 S0 를 다시 걸면 못 본다 (잠금은 본다).
- tmux `wad_s0r` 도 같다 — 정확한 이름 (`=wad_s0b` · `=wad_s0`) 과 잠금으로 본다 · 다른 이름으로 S0b 를 다시 걸면 이름은 못 보고 잠금만 본다.
- 덧붙임 4 다시 재기는 한 번만이다 — 다시 잰 상이 다시 FAIL 이면 'S0 FAIL' · 한계를 넘으면 'S0 창 이동 한계' 라벨만 남고 합친 파일이 PASS 가 아니라 gabia 로 안 간다 (그 뒤는 사용자 결정).
- gabia 는 합친 파일의 상 값을 두 격자 파일과 바이트로 대조하지 못한다 (그 두 파일은 kgy 에만 있다) — 합칠 때 kgy 에서 두 파일 sha256 · 고르기를 보고, 읽을 때는 적힌 묶임 · 출처 ↔ ① · 덧붙임 4 결속만 본다.
- 덧붙임 4 는 D3 의 금속 Li 과결합을 판정하지 않는다 (PBE 민감도 몫) · 창 밖 외삽 V₀ 가 맞는지는 새 점을 재야 안다 (덧붙임 4 '못 하는 것' 그대로).
