# COAT3A1-1209 반박 HOLD 반입 및 1저자 처분 결정 대기 기록 (2026-12-09 UTC)

- **작성 시각 (UTC)**: `2026-12-09 08:50 UTC`
- **가지**: `agy/handoff-1209` (바탕 핀 `afd05b631` · 로컬 전용 · push 없음 · 공유 기록 무변경)
- **반입한 반박 묶음**: `AGY_COAT3A1-1209_review.zip` (`70,468 B` · sha256 `da8849ae60dd9147a6bf3d82bb98e76ce8d07ea6860b080765d1fda63504ac87`)
- **반입 커밋**: `<<sha:review(coat3a1): independent rebuttal COAT3A1-1209>>` (`stable patch-id`: `89d7cdf09bd1217c1dfc0fa3cc0665d970387205` · `PATCH_IDS.txt` 일치 · `files/` 3/3 바이트 일치)
- **독립 재현 확인**: `verify_coat3a1.py` 실행 결과 `RC = 0`, `verify_coat3a1_output.txt` (`12,839 B`) 와 **바이트 완전 일치**.

## 1. 판정 요약 (HOLD · P1=2, P2=4, P3=3 · Antigravity 표지 · Codex verified 아님)
- **Part 1 (`GS-1(1a)` `particle_am` 6팔 확인 런 발사) — HOLD (`COAT3A1-P1-01`)**:
  - `particle_am` 이 격자 AM 투영(`st1`/`st2`)을 생략하고 미투영 `gv` 로 만든 `affine` (`C_p`) 을 `f_trial = (I + dt·C_p)@F` 에 그대로 넘겨 `12c PINCH+DWELL` (2,724 걸음) 에서 `P_dwell` −77.84%~−82.46%, `U_el_rel` −61.0%~−71.3%, `D_pl/W_b` −44.5%~−46.3% 붕괴 확인 (`dt/h²` 격자 정련 시 악화 · 6팔 확인 런 발사 즉시 보류).
- **Part 2 (Stage 3A-1 사전등록 초안 `C3-07`) — HOLD (`COAT3A1-P1-02`)**:
  - 초안 L91 의 `dt ≤ T_coh / 20` 요구와 `dt_CFL(36c)` × `W* ∈ [1e-4, 1e-2]` × `σ_c/σ_y ∈ {0.5, 1.0}` 조합이 모순(`T_coh/dt = 4.42–15.30`, 1-DOF 풀오프 일 오차 `+10.2%..+41.7%`, `18c` `(1e-4, 1.0)` 은 `ω·dt = 2.017 > 2.0` 명시적 발산) + L84 의 `s_p = V_p/(0.5h)` vs `A_p = 2π R_SE / N_∂Ω0` (미정의 `∂Ω_0`) 최대 30% 충돌.
- **Part 0 (Stage 3A-0 사후 개정 판정기 + `legacy_node` 비회귀) — P1 = 0**:
  - 원 r3 `3A0_HOLD` 영구 보존, 40팔 독립 재계산 차 `0`, `C3-13` 반례 2종 `FAIL` 유지, `legacy_node` 18/18 OK 및 활성 접촉 600걸음 비트 일치 (`P2-01` · `P2-02` · `P2-04` 보강 권고).
  - 폴백 `GS-1(1b)` (`legacy_node` · `MU50` 36c 한정) 은 `P1-01` 무영향 확인.

## 2. 1저자 결정 대기 (권고안 제시)
- **경로 (A) [권고 · 빠른 3A-1 진입]**: `GS-1(1b)` 폴백 (`legacy_node` · `MU50` 36c 한정) 확정 + `particle_am` 격리(6팔 확인 런 보류) + Part 0 `P2-01/P2-02/P2-04` 보강 + Stage 3A-1 초안 v2 개정(`COAT3A1-P1-02` · `P2-03` 해소: `dt = min(dt_CFL, T_coh / 20)` 고정, `s_p` 삭제 및 정수 4-이웃 `∂Ω_0` 단일 `A_p` 고정, `T_AD2/T_AD4/T_AD7` 및 `A_p` 신장 한계 명시) → 좁은 재확인 뒤 Stage 3A-1 구현 진입.
- **경로 (B) [`particle_am` 2차 개정]**: `COAT3A1-P1-01` 해소(격자 정합 AM 투영 또는 `affine` 재투영 설계 + `12c PINCH+DWELL` 평형 회귀 시험 + `G-L`/`G-B` 재검증) + 위 3A-1 초안 v2 개정 → 좁은 재확인 뒤 6팔 `hit2` 실행.

## 3. 원장에 넣을 것 (일요일 Claude 반입 몫)
- `docs/reviews/findings.json`: `COAT3A1-1209` (표지 `agy`, HOLD, P1=2: `COAT3A1-P1-01..02`, P2=4: `COAT3A1-P2-01..04`, P3=3: `COAT3A1-P3-01..03`) 등록.
- `docs/session_20260923_progress.md` / `CLAUDE.md`: Part 1 6팔 확인 런 보류 · 1저자 경로 (A) vs (B) 결정 대기 기록.
