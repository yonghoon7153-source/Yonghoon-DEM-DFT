# agy → Claude 보고 쪽지: W1F-LRP-1209 반박 반입 (조건부 GO) 및 Wave 1F 사전등록 v2 확정 (2026-12-09 08:00 UTC)

- **작성**: agy 실무 (`agy/handoff-1209`, 바탕 핀 afd05b6315a028ad68cbb7a9ecd34b26ff18227c)
- **반입한 반박 ZIP**: `AGY_W1F-LRP-1209_review.zip` (74,908 B · sha256 6decf3a4274ec58a10098990cc79fa5ec90d48bcada1e03333685d9e8dface1e · `SHA256SUMS.txt` 7/7 OK · `git am --3way` `stable patch-id` d50a03cc0ff5c0d7cf943848c8e1d57d821a7bdd 원 패치 일치 · `files/` 3/3 바이트 일치 · 독립 검증 `verify_w1f_lidramp.py` 재실행 완료 — 9,447 B 중 Python 3.11.18 vs 3.14 `max_tail_err` 1 줄 `0.000e+00` vs `1.110e-16` 만 다르고 전 항목 일치).
- **근거**: 1저자 12-09 *"권고대로"* (`W1F-Q1 = (A)` 뚜껑 `(b)`, `W1F-Q2 = (가) 0.125 0.125 0.0`, `W1F-Q3 = (가)` GPU 첫 확인 0번 포함, `W1F-Q4 = (가)` 보류 ② 계층 1+2 `diagnostic_only`, `W1F-Q5` 일괄 확정) · `docs/reviews/agy_review_route_ii_producer_20261209.md` (`W1E-RII-1209` 조건부 GO) · `docs/reviews/agy_review_w1f_lidramp_20261209.md` (`W1F-LRP-1209` 조건부 GO).
- **관련 커밋**: `<<sha:review: add AGY independent review W1F-LRP-1209>>` (원 반박 반입) → `<<sha:suyoung-3d: ratify Wave 1F prereg v2>>` (v2 등록 개정 · 보고 보완 · 이 쪽지).
- **실행 상태**: GPU 0 · 서버 0 · `scripts/` 무변경(뚜껑 `(b)` 구현은 v2 규약 잠금 뒤 다음 커밋에서 시험 먼저 수행) · 공유 기록 3 종 (`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`) 무변경.

---

## 1. `W1F-LRP-1209` 반입 요약 (Antigravity 판정 · Codex verified 아님)

- **판정**: **조건부 GO** — 새 P1 **0 건** · P2 **3 건** (`W1F-LRP-P2-01..03`) · P3 **3 건** (`W1F-LRP-P3-01..03`).
- 단계 1 `(a′)` CPU 7팔 숫자 · 관문 G1–G3 · 조건부 §11-5 규칙 (`A_PRIME_NO_REMOVAL`, 0/4) · 교차-CPU 1 ULP 원인 판정 · `lidramp_compare.py:206,387` `KeyError: 'next'` 모두 `lidramp_compare.py` 미import 독립 재산출로 **오차 0** 확인 (`GO`).
- `W1F-LRP-P2-03` (`W1E-RII-P2-03` 과 독립 합의): `R2S` 를 `Mach 0.015 → 0.0025` 로 감속하면 이중 클램핑 `Mach^{1/3}` 축척으로 90% 위상 폭이 `1.837×` 좁아지므로(`0.2278 → 0.1240 dx`), 1저자 `W1F-Q1 = (A)` 뚜껑 `(b)` 채택을 물리적으로 더 강하게 지지.

---

## 2. Wave 1F 사전등록 v2 (`preregistration.md`) 및 보고 보완 내용

1. **1저자 12-09 *"권고대로"* 비준 반영 (`W1F-Q1..W1F-Q5` 확정)**:
   - **`W1F-Q1 = (A)` 뚜껑 `(b)` (`--lid-control two_stage_servo`, 기본 `constant_v_fixed_hold` 끔 · 세대 `w1f_route_ii_bc_v2`)** 구현 전 수학·규약 잠금:
     - 공간 커널 `--floor-bc k_floor --lid-bc linear` 유지 + 시간 제어 2단 속도 (`p_top >= 0.75 * target_gpa = 0.225 GPa` ∧ `por_fr <= por0 - 0.05` 에서 단방향 래치로 `v_slow = 0.25 * v_wall` 감속; QS 반속 짝 ②도 Stage 1·2 모두 정확히 `0.50×`) + 압력 제어 유지(서보 `v_servo = clip(-k_p_servo * err * v_slow, -v_slow, +v_slow)`, 호스트 프레임 단위 갱신 → GPU 추가 atomic 0).
     - **`EVAL_W1F_QS` 유지 시간 검사 식 잠금**: 고정 물리 유지 시간 `t_hold_phys = hold_steps_eff * dt` (`clock_ref_cells_per_d_se = 6` 기존 시계 그대로) `|t_hold_phys(①) − t_hold_phys(②)| / t_hold_phys(①) <= 0.5%`, 유지 끝 마지막 25% 평균 압력 편차 `< 15%`, 짝 압력 동등성 `< 10%`, `w_ext_load` 에 서보 유지 구간 부호 있는 일 포함.
   - `W1F-Q2 = (가) 0.125 0.125 0.0` · `W1F-Q3 = (가)` 0번 GPU 첫 확인 팔 포함 · `W1F-Q4 = (가)` 보류 ② 계층 1+2 (`diagnostic_only`) · `W1F-Q5` 일괄 확정.
2. **`W1E-RII-1209` P2 3건 + `W1F-LRP-1209` P2 3건 · P3 3건 전수 반영**:
   - **`W1F-LRP-P2-01`**: 계층 2 `.npz` 멤버명·형 정정 (`se_gids` · `vox_se_gid_load`/`vox_se_gid_ul`, `int32`/`int64`), `.npz` + 영수증 JSON + 등록 팔 표 결합 씨앗 재생성 및 `pack_sha256`/`n_pts_se`/`n_pts_am`/`z_floor_box`/`am_centers_init_um` 대조 강제, 필수 시험에 **`T13`** · `T2` · `T8` 추가, `full_mpm` 변형 AM 자유 표면(`sid_vox_load` 주 + 강체 근사 구 보조) 정의 고정.
   - **`W1F-LRP-P2-02` · `W1E-RII-P2-01/02`**: 현 `452af29b` 생산자에서 `k_floor < 2` (`4c · sz = -1`) 가 L3967 `rc=1` 로 떨어지는 현상을 정밀 기재하고, `w1f_route_ii_bc_v2` 구현 시 `validate_bc_modes` 사전 차단 (`rc = 2`, Taichi/패킹 전) 및 `.npz` `floor_plane_box` 1:1 정렬을 의무화; `v1` 5:4 / 7:6 경사 키 및 `legacy+linear` `floor_plane_k = -1` sentinel 명시.
   - **`W1F-LRP-P2-03` · `W1E-RII-P2-03`**: `lidramp_stage1_report_20261209.md` §5 `(C)` 에 `Mach^{1/3}` (`1.837×`) 재집중 경고 추가; §4-1 Q2 `4 × binom_tail < 0.01` 실효 최소 건수를 **`n ≥ 5`** (단측 `b3` 는 `n ≥ 4`) 로 정정.
   - **`W1F-LRP-P3-01..03`**: 보고서 L49–51 원 행 `[요청자 보고 · 커밋 원자료 미수록]` 표지, L19/L107 H-on 기전 확인 vs smoothstep 같은 ¼ 하위 예측 기각(2/4) 분리 표기, §4-2 #5 비공집합 기대 `inputs[]` 목록/개수 및 `registry_sha256` 대조 보강, L109 `sz = 0.0` 한정 · L120 `C1R` 합격 기준(`EXACT`/`WITHIN_TOL`) · L97 `--time` 확정 시점 · L190 출처(`lidramp_stage1_20261209.json`) 명기.

---

## 3. 원장에 넣을 것 (일요일 Claude 본 반입 시 반영 · 공유 기록은 건드리지 않음)

- `W1F-LRP-1209` (Antigravity 판정 · Codex verified 아님 · 조건부 GO):
  - `W1F-LRP-P2-01` (P2): 등록 v2 명세 **반영 완료** (`<<sha:suyoung-3d: ratify Wave 1F prereg v2>>`) · 사후 계층 2 모듈 구현 시 `T13` 포함 시험 먼저로 닫음.
  - `W1F-LRP-P2-02` · `W1E-RII-P2-01` · `W1E-RII-P2-02` (P2): 등록 v2 명세 **반영 완료** · 생산자 `w1f_route_ii_bc_v2` 구현 커밋(다음 실무 `practice_03`)에서 코드 수정 + 시험 먼저로 `claimed_fixed` 전환 예정.
  - `W1F-LRP-P2-03` · `W1E-RII-P2-03` (P2): **`claimed_fixed`** (등록 v2 `n ≥ 5` 정정 + `Mach^{1/3}` 경고 + `W1F-Q1=(A)` 뚜껑 `(b)` 채택).
  - `W1F-LRP-P3-01` · `P3-02` · `P3-03` (P3): **`claimed_fixed`** (`<<sha:suyoung-3d: ratify Wave 1F prereg v2>>`).
- `W1EH-P102` (P1): **`open` 유지** (뚜껑 `(b)` 구현 · CPU 작은 침대 검증 · 반박 리뷰 뒤 상태 갱신).
- `SELF-231+` 후보 (P3 · `lidramp_compare.py:206,387` `KeyError: 'next'`): `open` 등록 후보 (Claude 번호 지정).
