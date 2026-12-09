# agy 반박 요청서 — W1F-V2-1209 (수영 3D Wave 1F 생산자 `w1f_route_ii_bc_v2` 뚜껑 `(b)` 검증)

- **요청 ID**: `W1F-V2-1209`
- **선행 근거**: `W1E-RII-1209` (`docs/reviews/agy_review_route_ii_producer_20261209.md`), `W1F-LRP-1209` (`docs/reviews/agy_review_w1f_lidramp_20261209.md`), Wave 1F 사전등록 v2 (`docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` · 1저자 12-09 *"권고대로"* `W1F-Q1 = (A)` 뚜껑 `(b)` 확정).
- **결과 0 건 · GPU 0 건**: 본 요청은 생산자 `w1f_route_ii_bc_v2` 코드 구현 및 소형 침대 CPU 검증에 대한 독립 반박 리뷰이며, GPU 생산 런 0 건 · 원격 서버 접속 0 건.

## 대상 파일 및 고정 해시
- `scripts/suyoung_3d_am_benchmark.py`: sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de
- `scripts/test_suyoung_3d_lid_servo_v2.py` (시험 먼저: 구현 전 5/6 오류 → 구현 후 6/6 OK · 기존 `test_suyoung_3d_lid_ramp.py` 9/9 + `test_suyoung_3d_bc_fix.py` 6/6 OK, 경고 0)
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_v2_lid_servo_cpu_check_20261209.json`
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` (v2, §1-3 생산자 해시 갱신)

## 검증 질문 (Q1–Q6)
1. **Q1 (`W1E-RII-P2-01` · `W1F-LRP-P2-02` 사전 거부)**: `validate_bc_modes` 와 CLI `RUN_3WAY` 가 `4c · sz = -1` (`k_floor = 1 < 2`) 및 비정상 `--lid-control` 인자를 `import taichi` · 패킹 진입 전 `ValueError` / `rc = 2` 로 차단하는지 확인.
2. **Q2 (`W1E-RII-P2-02` · `W1F-LRP-P2-02` `.npz` 1:1 정합 & 비회귀)**: `lid_control == "constant_v_fixed_hold"` 에서 `legacy` (vs `66c2349de`) 및 `v1` (vs `afd05b631`) 이 600걸음 1 스레드 Taichi CPU 에서 영수증·`.npz` 바이트 완전 일치하는지, 그리고 `lid_control == "two_stage_servo"` (`w1f_route_ii_bc_v2`) 에서 영수증과 `.npz` 가 `floor_plane_box` · `lid_control` · `lid_slow_trigger_frac` · `lid_slow_factor` · `lid_servo_kp` · `z_after_load` 를 1:1 일치시키는지 확인.
3. **Q3 (뚜껑 `(b)` 2단 속도 + 서보 유지 물리/수치 건전성)**:
   - Stage 1→2 단방향 래치(`por_fr <= por0 - 0.05` ∧ `p_top >= 0.75 * target_gpa` → `v_slow = 0.25 * v_wall`), Stage 3 비례 서보(`v_servo = clip(-kp * err * v_slow, -v_slow, +v_slow)`), `w_ext_load` 부호 있는 유지 일 합산, 유지 끝 `z_after_load = z_lid` 기준 `phi_deformed_j_load` · `vox_load` · `.npz` 산출이 등록 v2 §1-2 와 정확히 일치하는지 확인.
   - 소형 침대 CPU 결과(`A1_v1` vs `B1_v2` vs `B2_v2`): `force_balance_rel_at_target` (`4.80% → 0.37% / 0.12%`), `KE_AM/W_ext` (`0.0260 → 0.0014 / 0.0004`), `p_top/p_bot` 유지 끝 25% 수렴 (`0.2607/0.2634`, `0.2688/0.2688`, `hold_pressure_rel_err_end = 13.1% / 10.4% < 15%`), `z_after_load` vs `z_at_target` 의 일관성, 그리고 `lid_spikes` (`ge_12mpa` `B1_v2` `[0,0,9,1]`, `B2_v2` `[0,7,0,0]` — 가압 중 격자면 통과 스파이크가 남아 있으나 유지 끝 거시 상태가 안정화됨) 의 해석 타당성 검토.
4. **Q4 (`EVAL_W1F_QS` 시계/속도비 보존)**: `B1_v2` (`Mach 0.015`) vs `B2_v2` (`Mach 0.0075`) 에서 `v_wall` 비 `0.500000`, `v_slow` 비 `0.500000`, `t_hold_phys` 상대 차 `0.000000 (<= 0.5%)`, `|ΔΦ_def_load| = 0.00519 < 0.01` 이 재현되는지 확인.
5. **Q5 (잠재 결함 탐색)**: `two_stage_servo` 유지 단계에서 `z_after_load` 갱신이 `porosity_at_target` / `phi_at_target` (목표 도달 시점) vs `phi_deformed_j_load` / `voxel_load` (유지 끝 시점) 사이에 평가기 혼동을 일으킬 소지, 또는 `w_ext_load` 가 유지 중 음(-)의 일(위로 복원)로 `KE/W_ext` 분모를 왜곡할 경계 사례가 있는지 검토.
6. **Q6 (판정)**: `w1f_route_ii_bc_v2` 생산자 고정 및 다음 단계(Wave 1F 도구 `suyoung_3d_wave1f.py` + 16오프셋 + 계층 2 피복/계면 + ibb 블록 구현) 진입 **GO / 조건부 GO / HOLD** 판정.
