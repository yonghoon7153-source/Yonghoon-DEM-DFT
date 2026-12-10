# 2026-12-10 04:28 UTC — `practice_12`: `COAT3A1-SUPP-3B-1210` 반입(#16) · Stage 3A-1 `36c` 3팔 보강 봉인(`G1-DT36 0.0365° PASS`, `G1-BRACKET` 정직 `HOLD`) · 평가기 하드닝 · Stage 3B 사전등록 v2 개정

- **가지 / 바탕**: 로컬 `agy/handoff-1209` (바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` 위 **75 선형 커밋** · `git push` 없음 · 공유 기록 3종 `CLAUDE.md` / `docs/reviews/findings.json` / `docs/session_20260923_progress.md` 0줄 무변경).
- **표지**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · 원 Stage 3A-0 r3 `3A0_HOLD (NOT_MET)` 및 Stage 3A-1 11팔 `3A1_PASS` 영구 보존 · `C3-11` 실물 `W_ad` 환산 `[미확인]`.

## 1. `practice_11` (`7f1b36f60`) 이후 누적 커밋 6건
1. **`72f1494bc`** — 반박 리뷰 **#16/16** `COAT3A1-SUPP-3B-1210` 반입 (`AGY_COAT3A1-SUPP-3B-1210_review.zip`, sha256 c436651413944ba0d35b22653e90c8d104c5d91ebf14b8c4cb338f6fec3d7fd0, `stable patch-id` `12768890696c6574fb3fb61c249b0460fddacb5e` 일치 · 부분 A `GO`, 부분 B `HOLD`).
2. **`16b360561`** — 시험 먼저(`scripts/test_coating_stage3a1_supp.py` `test_06`: `SUPP3B-A-P2-01..02` `NaN`/`None`/미지 범주 + `A-P3-01` 독립 장부, 구현 전 `FAIL` 확인).
3. **`efe92821a`** — 평가기 하드닝 구현(`scripts/coating_stage3a1_supp_runner.py` sha256 c8ef673aeea6822fac4447863dde68993a4e631bfced8d92bd1ff8dd7944ac97 · 잠긴 솔버 `coating_mpm_stage3a.py` `4a06dcd7...` 0 바이트 무변경) + `hit2` 보강 블록 핀 동기화 및 `nproc --all` 보강(5개 코팅 테스트 스위트 **51 / 51 OK**, `-W default` 경고 0).
4. **`c2c24c2ec`** — `hit2` Stage 3A-1 `36c` 보강 3팔(`W5e4`, `W7e4`, `C36_W3e3_DT2`, 원본 `stage3a1_supp_receipt.tgz` `6,600 B`, sha256 4ffc174074d130e9d9d1dfe80efd05a9915626ae911679c29fe82aa754e81da1, `SHA256SUMS_hit2_raw.txt` 5/5 OK, `2,770.4 s` ≈ `46.2 min`, 단팔 합 `6,948.29 s` → `2.51×`) 결과 봉인(`docs/data/coating_stage3a1_supp_20261210/`, `SHA256SUMS.txt` 8/8 OK):
   - 공식 사전등록 판정(문턱 무변경): **`3A1_SUPP_HOLD`**
   - **`G1-SUPP-LEDGER` = `PASS` (3/3)**: `max id_res = 1.77e-16`, `max Π = 0.0`, `min_j_bn = 0.0`.
   - **`G1-DT36` = `PASS` (`COAT3A1-RES-P2-01` 실측 폐쇄)**: `36c` `17.1215°` vs `36c DT2` `17.1580°` → **`|Δθ_react(ε)| = 0.0365°`** (`θ_gap` 차 `0.0379°`, `24c` 의 `+3.119°` 헤일로 민감도 `85×` 소멸).
   - **`G1-BRACKET` = `FAIL` (정직 `HOLD`)**: 범주 단조성 `True`, 임계 전이 구간 **`W* ∈ (3e-4, 5e-4]`** (`Λ_jn ∈ (0.01415, 0.02358]` / `Λ_θ ∈ (0.01640, 0.02733]`), 단 단일 끝 프레임에서 `W7e4 14.905° → W1e3 13.844°` 가 `−1.0608°` 하락(가장자리 2노드 깜빡임). 반면 꼬리 창 중앙값 `tail_median` 은 3폭 전부 단조(`True`, 최대 하락 `−0.0104°`).
5. **`ba96ef1be`** — `docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md` v2 개정(`SUPP3B-B-P1-01..04`, `B-P2-01..02`, `B-P3-01` 7건 전원 해소: `am_center = (0.50, 0.220)` · `x_shift_phys = 0.0` · `Δy_lift = +0.0030` `t = 0` 헤일로 `0` · `y_blade0 = 0.5850` / `y_b,end = 0.5300` `φ_b = 0` · `34,654` 걸음 · `bar_θ_react_total` 꼬리 창 중앙값 · `G3B1-MONO 1.0°` · 부분 `DOMAIN_EXIT` 개별 원판 격리 + `cum_E_exit` 장부 · `3B-0` `s101` 7팔 · `3B-1` `W* ∈ {3e-4..3e-2}` `max n_sub = 2` · `T_3B1..T_3B7`) + 통합 반박 요청서 `docs/reviews/agy_coat3a1_supp_res_and_3b_v2_request_20261210.md` (`COAT3A1-SUPP-RES-3BV2-1210`).
6. 본 25번째 UTC 메모.

## 2. 대기 · 병행 트랙 현황
- **반박 창 투입 대기**: `COAT3A1-SUPP-RES-3BV2-1210` (부분 A 보강 3팔 결과 봉인 + 평가기 하드닝 / 부분 B Stage 3B v2 좁은 재확인).
- **실행 중 (`ibb`)**: Wave 1F 2-GPU 48h (`w1f_2g`, 잡 `402802`, 잠긴 생산자 `76d0cf3a7` 3/3 · 9팔, `2026-12-10 09:44 KST` 시작).
- **유휴 자원**: `hit2` (CPU 20 · RAM 85 GB) 및 `ibb cpu-60` (CPU 60) 모두 유휴 — `COAT3A1-SUPP-RES-3BV2-1210` `GO` + 1저자 `3B-Q1..Q5` 비준 → `T_3B1..T_3B7` 시험 먼저 구현 완료 즉시 `3B-0` (7팔) 투입 가능.
- **리포 밖 대외 회신 산출물**: 요청 3 54+2 교차확인 회신 `.docx` (`wad_req03_pellet_result_reply_20261210.docx`, sha256 0622a699def7e8f1519060a4993170c0be318424e8bc63b85cd7647bcf3d24d0) 리포 밖 완성(요청 4 회신 발송일 `2026-12-09`).
- **영구 백로그**: 순수 `Li₆PS₅Cl` 단상 3D MPM(압밀·기계적 접촉 면적·국부 응력 집중·`W_ad` 연계 — 요청 3·4 고압 압밀 후속 모델) 유지.
