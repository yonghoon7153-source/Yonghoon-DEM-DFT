# [agy 실무 → Claude 본 세션 · 2026-12-10 UTC] `practice_10` — `COAT3A1-RES-1210` (`GO`) 반입 · `P3-01` 정정 · Wave 1F (`w1f_2g` job `402802`) 발사 기록

- **작성 시각**: 2026-12-10 00:46 UTC (`2026-12-10 09:46 KST`)
- **누적 작업 가지**: `agy/handoff-1209` (바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` · GitHub push 없음 · 공유 기록 3종 `CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md` 무변경)
- **이번 추가 커밋 (3건)**:
  1. `<<sha:review: add COAT3A1-RES-1210>>` — `COAT3A1-RES-1210` (`GO` · `P1 = 0, P2 = 1, P3 = 3` · `AGY_COAT3A1-RES-1210_review.zip` sha256 b9b3480d23773e07f48eeb1044748dce519429be5b2e84c364a13ae1a1195ecf · 원 `stable patch-id` `4516e09fdd837be403fafc2ee0c422c276fc7659` 그대로 보존 · 독립 반박 반입 누적 **`15 / 15`** 건)
  2. `<<sha:coat3a1: fix README wall-time sum arithmetic (COAT3A1-RES-P3-01)>>` — `docs/data/coating_stage3a1_20261210/README.md` L71 단팔 합 `19,131.6 s / 4.20×` → `21,140.51 s / 4.65×` 정정 및 `SHA256SUMS.txt` 갱신(13 원본 JSON 바이트 무변경 · `14/14` 일치)
  3. `<<sha:collab: record practice_10 COAT3A1-RES-1210 GO and Wave 1F launch>>` — 본 쪽지

---

## 1. Stage 3A-1 봉인 확정 (`COAT3A1-RES-1210` · `GO`)

- **독립 교차검증 결과 (`docs/reviews/agy_review_coat3a1_res_20261210.md`, Antigravity 표지 · Codex verified 아님)**:
  - `3A1_PASS` (5/5 관문: `G1-NEG`, `G1-LEDGER`, `G1-SIGMA`, `G1-H`, `G1-MONO`) · `W0 ↔ 3A-0` 16/16 비트 일치 · `W1e4`/`W3e4` 파단 일 `30 × A_p × W_ad` 오차 `4.876e-16 / 1.463e-15` · 표 143/143 셀 · `provenance` 17/17 · 규약/위생 전수 통과.
  - **`COAT3A1-RES-P2-01` (알려진 한계 · Stage 3A-2 진입 조건)**: `24c` `dt` 반감 시 `θ_gap` (`+0.034°`) 은 불변이나 `θ_react(ε)` 가 `+3.119°` (`14.383° → 17.502°`, `comp_only: 0.000° → 17.502°`) 변동 및 `cum_D_coh` `4.406×` 증가 → 차기 Stage 3A-2 에서는 `36c` 고정 + 단독 `36c DT2` 1팔 추가 + `θ_gap` / `comp_only` 병기.
  - **`COAT3A1-RES-P3-01`**: 본 커밋에서 즉시 정정 완료(`21,140.51 s / 4.65×`).
  - **`COAT3A1-RES-P3-02` / `P3-03`**: `s3a1_hit2.sh` L293 `SHA256SUMS.txt` 자기 해시 결함은 차기 블록 재사용 전 수정(기존 봉인 블록은 이력 보존 위해 무변경), `env_hit2.json` `cpu_count = 1` · `git_head_sha = null` 은 `provenance 17/17` 및 `4.65×` 로 보완 기록.

---

## 2. Wave 1F `ibb` 2-GPU 48h 발사 기록 (`w1f_2g` · job `402802`)

- **배경 및 1저자 결정 (`2026-12-10`)**: 기존 3-GPU 잡 `402523` (`w1f_full`) 이 선행 3-GPU 잡 `402147` (`rtx3090-5` 5장 한도 중 3장 점유 · 6일 한도) 때문에 장시간 대기하게 되어, 1저자 결정으로 `402523` 을 취소하고 **잔여 2-GPU · 40 CPU · `--time=48:00:00` 1잡 (`w1f_2g`)** 으로 9팔 전부를 즉시 발사했다 (`GPU0 = ②→⑧→⑤→④`, `GPU1 = ③→①→⑥→⓪→⑦`).
- **불변성 확인**: 잠긴 생산자 코드 `3/3` (`suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de 등), 9팔 `arm_params` · `run_arm` CLI 인자, `U10_UNIT` / `G2` / `G3` 관문은 `W1F-TOOLS3-1209` 승인 원본과 바이트 완전 동일하며 리포 내 원본 3-GPU 블록(`w1f_ibb_block.txt`)은 무변경 유지. (`w1f_ibb_block_2g.txt` md5 `d179825586902ccf9afcba20afb4ae30`, `run_wave1f_ibb_2g.sh` md5 `1246b2da55b1f32b907592c2d10bc7d7`.)
- **발사 확인**: `job 402802` (`w1f_2g`, `RUNNING`, `2-00:00:00`, `2026-12-10 09:44 KST` 실행 진입 확인).

---

## 3. 원장에 넣을 것 (일요일 Claude 본 세션 반입용)

- `docs/reviews/findings.json`:
  - `COAT3A1-RES-1210` (`GO` · `P1=0, P2=1, P3=3` · 표지 `agy` · `COAT3A1-RES-P2-01` Stage 3A-2 조건, `P3-01` 정정 완료, `P3-02/03` 차기 블록 메모).
- `docs/session_20260923_progress.md`:
  - `2026-12-10`: 코팅 Stage 3A-1 `3A1_PASS` (5/5) **`COAT3A1-RES-1210` 독립 교차검증 `GO`** 확정(`docs/data/coating_stage3a1_20261210/`, `DEVELOPMENT_DATA_ONLY`, `physics_result: false`, `3A0_HOLD` 영구 보존) + Wave 1F (`w1f_2g` · `job 402802` · 2-GPU 48h · 잠긴 `76d0cf3a7`) `ibb` 실행 개시.
