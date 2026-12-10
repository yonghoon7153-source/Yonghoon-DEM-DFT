# 반박 요청서 `COAT3A1-SUPP-RES-3BV2-1210` — Stage 3A-1 `36c` 보강 3팔 결과 봉인 + 평가기 하드닝(부분 A) & Stage 3B 사전등록 초안 v2 좁은 재확인(부분 B)

- **요청 ID**: `COAT3A1-SUPP-RES-3BV2-1210`
- **작성일**: 2026-12-10
- **작성자 / 반박자 독립성 한정**: 본 묶음(`AGY_HANDOFF-1209_practice_12.zip`)은 agy 실무 창이 작성했고, 본 반박은 같은 앱의 agy 다른 창(반박 창)이 수행한다(Antigravity 표지 · Codex verified 아님 · 원장 표지 `agy`).
- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위에 `AGY_HANDOFF-1209_practice_12.zip` 전 패치를 적층한 끝 커밋.
- **앞 회차 연계**: `COAT3A1-SUPP-3B-1210` (`docs/reviews/agy_review_coat3a1_supp_3b_20261210.md` — 부분 A `GO`, 부분 B `HOLD`: `A-P2-01..02`, `A-P3-01`, `B-P1-01..04`, `B-P2-01..02`, `B-P3-01`).
- **불변 표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 r3 `3A0_HOLD (NOT_MET)` 영구 보존 · Stage 3A-1 11팔 `3A1_PASS` 무변경 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]` (실물 연결·고정 표현 금지) · 신규 7원판 생산 실행 0 건 · 서버 접속 0 건 · GitHub push 금지.

---

## 0. 이번 묶음의 변경 대상

### 부분 A — 평가기 하드닝 + `hit2` 3팔 보강 결과 봉인
1. **시험 먼저 커밋 (`16b360561`)**: `scripts/test_coating_stage3a1_supp.py` `test_06_eval_supp_hardening_nan_none_invalid_cat_and_standalone_ledger` 추가(구현 전 `NaN dt_eff` 에서 `FAIL` 확인).
2. **구현 · 핀 동기화 커밋 (`efe92821a`)**:
   - `scripts/coating_stage3a1_supp_runner.py` (sha256 c8ef673aeea6822fac4447863dde68993a4e631bfced8d92bd1ff8dd7944ac97): `SUPP3B-A-P2-01` (`NaN`/`None` fail-closed + `_lambda_entry` JSON-safe), `SUPP3B-A-P2-02` (`VALID_OUTCOME_CATEGORIES` 강제), `SUPP3B-A-P3-01` (`PENDING_BASE_EVAL` 독립 `standalone_g1_supp_ledger` 기록), 및 `G1-BRACKET` 진단 `tail_median` 병기(관문 통과 조건 무변경).
   - `scripts/coating_mpm_stage3a.py` (sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2): **0 바이트 무변경**.
   - `docs/reviews/coating_stage3a1_supp_hit2_20261210/{s3a1_supp_hit2.sh, hit2_supp_block.txt}` 및 `scripts/make_coating_stage3a1_supp_hit2_block.py`: 핀 2종 동기화 + `nproc --all` 보강(5개 코팅 테스트 스위트 **51 / 51 OK**, `-W default` 경고 0).
3. **3팔 실측 결과 봉인 커밋 (`c2c24c2ec`)**: `docs/data/coating_stage3a1_supp_20261210/` (원본 회수 아카이브 `stage3a1_supp_receipt.tgz` `6,600 B`, sha256 4ffc174074d130e9d9d1dfe80efd05a9915626ae911679c29fe82aa754e81da1, `SHA256SUMS_hit2_raw.txt` 5/5 OK · `SHA256SUMS.txt` 8/8 OK).
   - 공식 판정(문턱 무변경): **`3A1_SUPP_HOLD`** — `G1-SUPP-LEDGER = PASS` (3/3), `G1-DT36 = PASS` (`|Δθ_react(ε)| = 0.0365°`, `COAT3A1-RES-P2-01` 실측 폐쇄), `G1-BRACKET = FAIL` (`W7e4 14.905° → W1e3 13.844°` 단일 끝 프레임 `−1.0608°`; 범주 단조성 `True`, 임계 구간 `W* ∈ (3e-4, 5e-4]`, 진단 `tail_median` 3폭 전부 `True` · 최대 하락 `−0.0104°`).

### 부분 B — Stage 3B / 3A-2 사전등록 초안 v2
4. `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` (v2 · 결과 0 건): `SUPP3B-B-P1-01..04`, `B-P2-01..02`, `B-P3-01` 7건 전원 해소 및 보강 3팔 실측 피드백(`tail_median` 주 관문, `W* ∈ {3e-4..3e-2}` `max n_sub = 2`) 반영.

---

## 1. 좁은 재확인 질문 (`R1–R6`)

- **`R1` (부분 A — 평가기 하드닝 & 시험 먼저)**: `16b360561` 시험 먼저 확인, 잠긴 `coating_mpm_stage3a.py` (`4a06dcd7...`) 0 바이트 무변경, 5개 코팅 스위트 51/51 OK(`-W default` 경고 0), 앞 회차 `SUPP3B-A-P2-01` (`NaN` 4필드 + `min_j_bn=None` + `separation=None`), `A-P2-02` (`outcome_category=None/오타`), `A-P3-01` (`standalone_g1_supp_ledger`) 반례가 전원 fail-closed 로 닫혔는지 검증하라.
- **`R2` (부분 A — 3팔 봉인 무결성 · 독립 숫자 교차검증)**: `docs/data/coating_stage3a1_supp_20261210/` 의 `SHA256SUMS.txt` (8/8) · `SHA256SUMS_hit2_raw.txt` (5/5) · provenance 17/17 + `supp_runner_sha256` 일치, 위생/CR/BOM 0 을 확인하고, `coating_stage3a1_supp_runner.py` 를 import 하지 않은 **순수 산술**로 `G1-SUPP-LEDGER`, `G1-DT36` (`0.0365°`), `G1-BRACKET` (`−1.0608°` end vs `−0.0104°` tail median, `W* ∈ (3e-4, 5e-4]`), `Λ_jn / Λ_θ`, 및 `README.md` 전 표 셀(단팔 합 `6,948.29 s / 2.51×` 포함)을 교차검증하라.
- **`R3` (부분 A — 정직 `3A1_SUPP_HOLD` 판독 및 규약 준수)**: 사전등록 문턱 사후 변경 0건(`3A1_SUPP_HOLD` 보존), 원 `3A0_HOLD` · `3A1_PASS` 무변경, `env_hit2.json` 투명 고지, `C3-11` 실물 연결 금지 준수를 확인하라.
- **`R4` (부분 B — Stage 3B v2 의 `B-P1-01..04` · `B-P2-02` · `B-P3-01` 독립 검증)**: `coating_mpm_cluster_stage2b.py` 를 직접 호출해 `am_center = (0.50, 0.220)`, `x_shift_phys = 0.0`, `Δy_lift = +0.0030` 에서 ① `s202/s101` `x_span` · `min_am_gap` · `y_top0` · `h_clust0`, ② `18/24/36c` `t = 0` AM/날 `1.5h` 헤일로 입자 `0` 개, ③ `y_b,end = 0.5300` 의 `300/400/600` 격자 위상 `φ_b == 0.0`, ④ `θ_react_total(t, ε)` · `bar_θ_react_total(ε)` · `G3B1-MONO 1.0°` · 7원판 `Λ` 수식 완결성, ⑤ 부분 `DOMAIN_EXIT` 개별 격리 + `cum_E_exit` 장부식 및 `T_3B7`, ⑥ `3B-0` `s101` 7번째 팔 + `C3-09` `W/2, 2W` + `T_3B1` / `C3-07 3-5/3-6` 명시를 검증하라.
- **`R5` (부분 B — `B-P2-01` 걸음 수 · `n_sub` · 비용 독립 재산출)**: `y_blade0 = 0.5850`, `y_b,end = 0.5300`, `y_rel_end = 0.6050`, `T_dwell = 1.0`, `T_hold_free = 2.0` 의 총 걸음 수(`34,654` / `69,308` / `23,103` / `46,205`), `3B-1` 전 9팔 `n_sub` (`max = 2`) 및 `T_coh/dt_eff ≥ 24.19`, `36h` 벽시간 예산과 30걸음 건식 실측 요건의 정합성을 검증하라.
- **`R6` (분리 판정)**: 부분 A (보강 3팔 결과 봉인 확정 + 평가기 하드닝) 및 부분 B (Stage 3B v2 초안의 1저자 `3B-Q1..Q5` 비준 및 `T_3B1..T_3B7` 시험 먼저 구현 착수 적합 여부) 를 분리해 `GO / 조건부 GO / HOLD` 로 판정하라.

---

## 2. 금지 및 범위 규칙

- **절대 미열람**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 결과.
- **무변경 대상**: `CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`, `docs/data/coating_stage3a0_20261207/`, `docs/data/coating_stage3a1_20261210/`, `scripts/coating_mpm_stage3a.py`.
- **인계 산출물**: 판정문 + 결정론적 검증 스크립트/원 출력 + `AGY_COAT3A1-SUPP-RES-3BV2-1210_review.zip` (클린 Linux E2E 검증 완료 · ZIP 저장 폴더 및 전체 주소 함께 보고 · GitHub push 금지).
