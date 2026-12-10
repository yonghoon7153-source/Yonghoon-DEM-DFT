# [AGY 독립 반박 요청서] COAT3A1-RES-1210 — 코팅 2D MPM Stage 3A-1 11팔 본 실행 결과 봉인 · 5관문 숫자 교차검증

- **요청 ID**: `COAT3A1-RES-1210`
- **작성일**: 2026-12-10 · **작성**: agy 실무 창 (`agy/handoff-1209`, 바탕 `afd05b631`)
- **대상**: agy 독립 반박 창 (새 창 · `xhigh` · 읽기+검증 전용 · 리포 밖/작업 가지 독립 판정 · **새 본 시뮬레이션 0 건 · `hit2` 접속 0 건**)
- **독립성 표지**: 실무(`AGY_HANDOFF-1209_practice_09.zip`) = agy 실무 창 · 반박 = agy 다른 창 (`Antigravity` 표지 · `Codex verified` 아님 · 원장 표지 `agy`)
- **선행 판정**: `COAT3A1-IMPL2-1209` (`GO` · `P1 = 0` · `docs/reviews/agy_review_coat3a1_impl2_20261209.md`)

---

## 1. 검증 대상 및 범위

- **봉인 폴더**: `docs/data/coating_stage3a1_20261210/` (`11` 팔 `S3A1_*/arm_receipt.json` + `stage3a1_summary.json` + `env_hit2.json` + `README.md` + `SHA256SUMS.txt` · 원본 `stage3a1_receipt.tgz` `15,529 B`, sha256 5fd7b562eb46f5a450eeffbd0e3aa6d32831ef4f38879fc3b70dce8e4389d7f8)
- **고정 기준 문서·코드 (무변경 확인 대상)**:
  - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` (sha256 30aa060d9703ba19634f8b19e0024d7aa56d27c594c469bf03f9e72c72f56968)
  - `scripts/coating_mpm_stage3a.py` (sha256 4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2)
  - `docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json` (`W* = 0` 대조 기준)
- **열지 않을 것**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 타 리뷰어 판정문.

---

## 2. 필수 반박 질문 (`R1–R6`)

1. **`R1` (무결성 · 위생 · 핀 결속)**:
   - `docs/data/coating_stage3a1_20261210/SHA256SUMS.txt` 전 파일(`14/14`) 일치, 미수록 파일 `0`, `CR/BOM = 0`, 개인/경로/호스트/계정/이메일 위생 위반 `0` 을 검증하라.
   - `stage3a1_summary.json` 의 `provenance` (`pinned_7_sources` 7종 + `code_hashes` 10종 = 17종) 가 리포 `HEAD` 와 17/17 바이트 일치하는지 검증하라.
   - `docs/data/coating_stage3a0_20261207/`, `docs/reviews/coating_stage3a1_prereg_draft_20261209.md`, `scripts/coating_mpm_stage3a.py`, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) 이 무변경인지 확인하라.
   - `README.md` 에 고지된 원본 번들 `SHA256SUMS.txt` L293 자기 해시 1줄 불일치 설명과 `env_hit2.json` `cpu_count = 1` 고지가 정직·타당한지 검토하라.
2. **`R2` (독립 5관문 재산출 — `coating_mpm_stage3a.py` 를 import 하지 않은 순수 산술)**:
   - 11팔 `arm_receipt.json` 원 JSON 에서 직접 `G1-NEG`, `G1-LEDGER` (`id_res ≤ 1e-12`, `D_coh ≥ 0`, `Π ≤ 0.01 max W_b`, `sum_pos_subproj == 0`, `min_j_bn ≥ 0`, 11팔 스펙 `cells/mu/w_star/sigma_c/n_sub/T_coh_over_dt_eff ≥ 20`), `G1-SIGMA` (`W1e3`, `W3e3`), `G1-H` (`24c ↔ 36c`), `G1-MONO` (3폭 `eps_half/eps/eps_double`, 범주 단조, 전이 관측) 를 독립 재산출해 `stage3a1_summary.json` 및 `README.md` 와 오차 `0` 인지 확인하라.
   - 별도로 `evaluate_stage3a1_suite(receipts)` 호출 결과도 일치하는지 교차 대조하라.
3. **`R3` (물리·수치 정합성 & `W0 ↔ 3A-0` 비트 일치)**:
   - `S3A1_C36_MU50_W0_SC05` vs `docs/data/coating_stage3a0_20261207/A_C36_MU50_DT36/arm_receipt.json` 의 `final_state_sha256` 및 핵심 물리량(`I_pinch`, `P_dwell`, `L_c_jn`) 완전 일치를 확인하라.
   - 완전 파단 2팔(`W1e4`, `W3e4`) 에서 `cum_D_coh` vs `ruptured_particles_end × A_p × W_ad` 이론 파단 일의 상대 오차를 직접 검산하라.
   - 11팔 전부에서 `Λ_jn = W_ad · L_c_jn / e_tot_release_start`, `Λ_θ = W_ad · L_c_theta / e_tot_release_start`, `L_c^θ / L_c^jn`, `ke_release_start / e_tot_release_start` (`COAT3A1-IMPL2-P3-03`) 를 독립 재산출해 `README.md` 표 숫자와 전수 대조하라.
4. **`R4` (`COAT3A1-IMPL2-P2-03` 및 `24c` vs `24c DT2` 정직성 · 과장 여부 점검)**:
   - `W* = 1e-2` vs `3e-3` (`comp_only`, `theta_gap`, `cum_D_coh`, `−0.010°`) 판독이 원 영수증과 일치하는지 확인하라.
   - `S3A1_C24_MU50_W3e3_SC05` (`comp_only = 0.00°`, `θ_react = 14.38°`) vs `S3A1_C24_MU50_W3e3_SC05_DT2` (`comp_only = 17.50°`, `θ_react = 17.50°`, `|Δθ| = 3.12°`, `θ_gap = 18.82° vs 18.85°`) 에 대해 **`24c` `dt` 반감 변화(`+3.12°`)가 `G1-H` 합격(`2.738° ≤ 3.0°`)이나 후속 3A-2 진입에 P1/P2 차단 사유가 되는지, 아니면 `36c` 고정 조건의 알려진 한계로 타당한지** 독립적으로 반박·판정하라.
5. **`R5` (규약·금지 문구 준수)**:
   - `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Stage 3A-0 r3 `3A0_HOLD (NOT_MET)` 영구 보존 · `C3-11` 금지 표현 미사용 및 실물 `W_ad` 환산 `[미확인]` · `C3-14` 3범주 집계 · `C3R1-P302` `Λ_jn / Λ_θ` 병기가 `README.md` 에 모두 지켜졌는지 점검하라.
6. **`R6` (종합 판정)**:
   - `3A1_PASS` 봉인 확정 및 다음 단계(1저자 선택: 브래킷 보강 또는 Stage 3A-2 사전등록 초안 진입) 가능 여부에 대해 **GO / 조건부 GO / HOLD** 를 판정하라.

---

## 3. 산출물 형식 (반박 창 규약)

- 판정문: `docs/reviews/agy_review_coat3a1_res_20261210.md`
- 결정론적 증거 스크립트 + 원 출력: `docs/reviews/agy_coat3a1_res_evidence_20261210/{verify_coat3a1_res.py, verify_coat3a1_res_output.txt}` (2회 연속 실행 바이트 동일 확인)
- 인계 ZIP: `AGY_COAT3A1-RES-1210_review.zip` (패치 + `stable patch-id` + `files/` + `SHA256SUMS.txt` · 클린 Linux `/tmp` E2E 검증 · GitHub push 없음).
