# [AGY 독립 반박 요청서] COAT3A1-SUPP-3B-1210 — Stage 3A-1 `36c` 보강 3팔 도구/블록 + Stage 3B / 3A-2 사전등록 초안

- **요청 ID**: `COAT3A1-SUPP-3B-1210`
- **작성일**: 2026-12-10 · **작성**: agy 실무 창 (`agy/handoff-1209`, 바탕 `afd05b631`)
- **대상**: agy 독립 반박 창 (새 창 · `xhigh` · 읽기+검증 전용 · **신규 본 생산 런 0 건 · `hit2` / `ibb` 접속 0 건**)
- **독립성 표지**: 실무(`AGY_HANDOFF-1209_practice_11.zip`) = agy 실무 창 · 반박 = agy 다른 창 (`Antigravity` 표지 · `Codex verified` 아님 · 원장 표지 `agy`)
- **선행 판정**: `COAT3A1-RES-1210` (`GO` · `P1 = 0, P2 = 1, P3 = 3` · `docs/reviews/agy_review_coat3a1_res_20261210.md`)

---

## 1. 검증 대상 (2부 분리 판정 요청)

### 부분 A — Stage 3A-1 `36c` 보강 3팔 러너 · 시험 · `hit2` 실행 블록 (발사 준비 검증)
- `scripts/test_coating_stage3a1_supp.py` (시험 먼저 커밋 `<<sha:coat3a1-supp: add tests-first>>` → 구현 커밋 `<<sha:coat3a1-supp: implement 3-arm>>`)
- `scripts/coating_stage3a1_supp_runner.py` (잠긴 `scripts/coating_mpm_stage3a.py` sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2 무변경 임포트)
- `scripts/make_coating_stage3a1_supp_hit2_block.py`
- `docs/reviews/coating_stage3a1_supp_hit2_20261210/{s3a1_supp_hit2.sh, hit2_supp_block.txt, README.md}`

### 부분 B — Stage 3B / 3A-2 사전등록 초안 (결과 0 건 · 설계 검증)
- `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md`

### 열지 않을 것 · 무변경 확인 대상
- 열지 않을 것: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 타 리뷰어 판정문.
- 무변경 확인 대상: `scripts/coating_mpm_stage3a.py` (`4a06dcd7...`), `docs/reviews/coating_stage3a1_hit2_20261209/`, `docs/data/coating_stage3a0_20261207/`, `docs/data/coating_stage3a1_20261210/`, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 필수 반박 질문 (`Q1–Q6`)

1. **`Q1` (부분 A — 잠긴 솔버 격리 · 시험 먼저 · 3팔 스펙)**:
   - `scripts/coating_mpm_stage3a.py` 가 1바이트도 바뀌지 않았는지(`4a06dcd7...`), 시험 먼저 커밋이 구현 전 실패했는지, 구현 후 코팅 5개 테스트 스위트 전원 PASS (`-W default` 경고 0) 인지 직접 재현하라.
   - 3팔 스펙(`S3A1_C36_MU50_W5e4_SC05`, `W7e4`, `W3e3_SC05_DT2`) 의 `dt_eff`, `n_sub` (`2, 1, 1`), `T_coh/dt_eff` (`39.51, 23.37, 96.77 ≥ 20.0`) 를 독립 산술로 검산하라.
2. **`Q2` (부분 A — `evaluate_stage3a1_supp` fail-closed 및 `COAT3A1-RES-P2-01` 판정력)**:
   - `evaluate_stage3a1_supp` 가 `G1-SUPP-LEDGER`, `G1-DT36` (`|Δθ_react(ε)| ≤ 3.0°` + `θ_gap` · `comp_only` · `cum_D_coh` 병기), `G1-BRACKET` (8점 단조 + 임계 구간 산출) 에서 결함 입력(스펙 불일치, `DT2` 이탈, 비단조 역전, `None`/비유한값)을 빠짐없이 차단하는지 반례로 검증하라.
   - `hit2` 단독 실행(`base_dir` 미동봉 → `PENDING_BASE_EVAL`) 후 로컬 봉인 `docs/data/coating_stage3a1_20261210/` 대비 `--evaluate-only` 경로에 결함이 없는지 직접 시험하라.
3. **`Q3` (부분 A — `COAT3A1-RES-P3-02` / `P3-03` 폐쇄 및 `hit2` 블록 안전성)**:
   - `make_coating_stage3a1_supp_hit2_block.py --check`, `bash -n`, 20파일 sha256 핀, 0 `!` / 0 CR / 0 TAB / 위생 0 을 확인하라.
   - 가짜 실행으로 `s3a1_supp_hit2.sh` 의 `check` / `start` (플래그 누락 거부) / `status` / `bundle` 을 실행해, 추출된 `stage3a1_supp_receipt.tgz` 에서 `SHA256SUMS.txt` 자기 해시가 제외되고 **`sha256sum -c SHA256SUMS.txt` 가 100% 통과(`P3-02` 폐쇄)** 하는지, `env_hit2.json` 에 `nproc_count` 와 `os_cpu_count` 가 함께 기록되는지(`P3-03`) 확인하라.
4. **`Q4` (부분 B — Stage 3B / 3A-2 로드맵 · 물리 · 수학 결함 점검)**:
   - `coating_stage3b_and_3a2_prereg_draft_20261210.md` 가 공식 로드맵(`coating_stage3_REVIEW.md` §4 `C3-01..C3-19`), `COAT3A1-RES-P2-01` (`36c` 고정 · `36c DT2` 포함 · `θ_gap/comp_only` 병기), Stage 3A-0 r3 `3A0_HOLD` 영구 보존, `C3-11` 금지 표현 미사용을 정확히 준수하는지 점검하라.
   - 7원판 `s202` 기하(`B-01`) + `3A-0` 원판 중심 정수 시딩 + `φ_b = 0` 날 DWELL 면 + 순수 수직 경로(`3B-Q3`) 조합에 **숨은 기하/수치 결함(예: 7원판 초기 겹침, 원판-AM 초기 간극, `x_shift_phys` 와 `100 | grid` 정렬 충돌, `y_b,end` 미정의, `3B-0` `G3B0-C` 7원판 `F` 수렴 문턱, `3B-1` `G3B1-SIGMA`/`G3B1-DT36` `θ_react_total` 정의 모호성 등)** 이 없는지 날카롭게 반박하라.
5. **`Q5` (부분 B — 비용·자원 어림 검증)**:
   - `hit2` (~55 min) 및 `ibb cpu-60` (7원판 36c ≈ 3.5–4.5 h/팔, 3B-0 ≈ 7–9 h, 3B-1 ≈ 10–13 h) 어림이 봉인된 Stage 3A-1 `hit2` 실측 및 Stage 2C `F` 다중장 비용과 정합하는지(또는 과소추정 위험이 있는지) 검토하라.
6. **`Q6` (분리 종합 판정)**:
   - **부분 A (Stage 3A-1 36c 보강 3팔 `hit2` 발사 준비)** 와 **부분 B (Stage 3B / 3A-2 사전등록 초안)** 에 대해 각각 **GO / 조건부 GO / HOLD** 를 분리 판정하라.

---

## 3. 산출물 형식 (반박 창 규약)

- 판정문: `docs/reviews/agy_review_coat3a1_supp_3b_20261210.md`
- 결정론적 증거 스크립트 + 원 출력: `docs/reviews/agy_coat3a1_supp_3b_evidence_20261210/{verify_coat3a1_supp_3b.py, verify_coat3a1_supp_3b_output.txt}` (2회 연속 실행 바이트 동일 확인)
- 인계 ZIP: `AGY_COAT3A1-SUPP-3B-1210_review.zip` (패치 + `stable patch-id` + `files/` + `SHA256SUMS.txt` · 클린 Linux `/tmp` E2E · GitHub push 없음).
