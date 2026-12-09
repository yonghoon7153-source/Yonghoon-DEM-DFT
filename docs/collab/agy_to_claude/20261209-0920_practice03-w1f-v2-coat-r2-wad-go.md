# practice_03 누적 정리 — 트랙 B 발사 GO 봉인 · 코팅 경로 (A) v2 · 수영 3D `w1f_route_ii_bc_v2` 구현 (2026-12-09 UTC)

- **작성 시각 (UTC)**: `2026-12-09 09:20 UTC`
- **가지**: `agy/handoff-1209` (바탕 핀 `afd05b631` · 로컬 전용 · push 없음 · 공유 기록 3종 무변경)
- **이번 누적 ZIP**: `AGY_HANDOFF-1209_practice_03.zip`

## 1. 트랙별 완료 현황 (1저자 2026-12-09 *"권고대로"* 일괄 반영)
1. **W_ad 트랙 B (`wad-b:`) — 반박 GO 반입 + 1저자 발사 GO 봉인 완료**:
   - `REQ03B-RR2-1209` (GO · P1=0 · P2=0 · P3=3) 반입 (`<<sha:review: add AGY independent narrow recheck REQ03B-RR2-1209>>`, `stable patch-id` `07ed7562a6221444df4ce7408dcdacdc32c64ef7`, `verify_req03b_rr2.py` 4,071 B 바이트 완전 일치).
   - `docs/reviews/req03b_rerun_registration_20261209.md` §15 에 1저자 발사 GO 한 줄(`2026-12-09 · "권고대로"`) 봉인 (`<<sha:wad-b: seal 1st-author launch GO line>>`). 러너(sha256 e28abed0f3db94354dd0bd57ee64b8032a8c6a43c3ca2f3ea3bad3e0f5c7a2f4) 및 `ibb_block.txt` (md5 `f58564667b79148cee689900247f5b54`) 무변경 유지.
2. **코팅 3A-0 → 3A-1 (`coating:`) — `COAT3A1-1209` HOLD 반입 + 경로 (A) v2 완료**:
   - `COAT3A1-1209` (HOLD · P1=2 · P2=4 · P3=3) 반입 (`<<sha:review(coat3a1): independent rebuttal COAT3A1-1209>>`, `stable patch-id` `89d7cdf09bd1217c1dfc0fa3cc0665d970387205`, `verify_coat3a1.py` 12,839 B 바이트 완전 일치).
   - 1저자 *"권고대로"* 경로 (A): 시험 먼저 (`<<sha:coating: add tests-first for COAT3A1-P2>>`, 사전 4건 실패/오류) → `COAT3A1-P2-01/02/04` 보강 · `particle_am` 격리(`--run-contact-cal` 기본 `rc=2` 거부) · `GS-1(1b)` 폴백(`--adopt-gs1-1b-fallback` → `READY_STAGE3A1_MU50_36C_GS1_1B`, 원 r3 `3A0_HOLD` 영구 보존, `11/11 + 18/18 OK`, 경고 0 · `<<sha:coating: close COAT3A1-P2-01/02/04>>`).
   - `docs/reviews/coating_stage3a1_prereg_draft_20261209.md` v2 (`COAT3A1-P1-02` 단일 `∂Ω_0` 4-이웃 `A_p` 및 `dt_eff = dt_CFL / n_sub <= T_coh / 20`, `P2-03` `A_p` 신장 한계 및 `T_AD1..T_AD7`) + 좁은 재확인 요청서 `docs/reviews/agy_coat3a1_r2_request_20261209.md` (`COAT3A1-R2-1209`) 작성 (`<<sha:coating: ratify Stage 3A-1 prereg v2>>`).
3. **수영 3D Wave 1F (`suyoung-3d:`) — `w1f_route_ii_bc_v2` 뚜껑 `(b)` 구현 및 CPU 1 스레드 검증 완료**:
   - 시험 먼저 (`<<sha:suyoung-3d: add tests-first for w1f_route_ii_bc_v2>>`, 사전 5/6 오류) → 구현 (`<<sha:suyoung-3d: implement w1f_route_ii_bc_v2>>`, `scripts/suyoung_3d_am_benchmark.py` sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de):
     - `W1E-RII-P2-01` / `W1F-LRP-P2-02` 해소: `validate_bc_modes` 와 CLI `RUN_3WAY` 가 `4c · sz = -1` (`k_floor = 1 < 2`) 및 비정상 `--lid-control` 을 `import taichi` · 패킹 전 `rc = 2` 로 차단.
     - `W1E-RII-P2-02` / `W1F-LRP-P2-02` 해소: `w1f_route_ii_bc_v2` 에서 영수증과 `.npz` 가 `floor_plane_box` · `lid_control` · `lid_slow_trigger_frac` · `lid_slow_factor` · `lid_servo_kp` 를 1:1 일치시킴(`legacy` · `v1` 은 무변경).
     - 뚜껑 `(b)` (`--lid-control two_stage_servo`): Stage 1→2 단방향 래치(`0.75 * target_gpa` → `0.25 * v_wall`) + Stage 3 호스트 비례 서보 유지 + `w_ext_load` 부호 있는 일 합산 + 유지 끝 `z_after_load = z_lid` 기준 산출.
   - 검증: 단위 시험 `6/6` + `9/9` + `6/6` OK (경고 0); 600걸음 1 스레드 Taichi CPU 비트 증명 **`legacy == 66c2349de` (diffs 0, npz 바이트 일치)** 및 **`v1 == afd05b631` (diffs 0, npz 바이트 일치)**; 소형 침대 CPU (`w1f_v2_lid_servo_cpu_check_20261209.json`): `A1_v1` 대비 `B1_v2`/`B2_v2` 에서 목표 힘 균형 오차 `4.80% → 0.37% / 0.12%`, `KE_AM/W_ext` `0.0260 → 0.0014 / 0.0004` (19배 감소), 유지 끝 25% `p_top/p_bot` `0.2607/0.2634` (`13.1%`) · `0.2688/0.2688` (`10.4%`), QS 짝 `t_hold_phys` 차 `0.0%`, `|ΔΦ_def_load| = 0.00519 < 0.01`. (단, 가압 중 `lid_spikes` `>= 12 MPa` 는 `B1_v2` `[0,0,9,1]` · `B2_v2` `[0,7,0,0]` 로 위상 집중이 남아 있음도 투명 기록.)
   - 반박 요청서 `docs/reviews/agy_w1f_v2_request_20261209.md` (`W1F-V2-1209`) 작성.

## 2. 원장에 넣을 것 (일요일 Claude 본 반입 몫)
- `REQ03B-RR2-1209` (표지 `agy`, GO, P3=3) · 1저자 발사 GO 봉인일 `2026-12-09` (발사 뒤 잡 번호 추가).
- `COAT3A1-1209` (표지 `agy`, HOLD, P1=2 · P2=4 · P3=3) → 경로 (A) `GS-1(1b)` 확정 · `particle_am` 격리 · `COAT3A1-R2-1209` 반박 대기.
- 수영 3D `w1f_route_ii_bc_v2` 구현 완료 (`W1E-RII-P2-01/02` · `W1F-LRP-P2-02` 코드 해소) · `W1F-V2-1209` 반박 대기.
- 요청문 04 회신 발송일 = `2026-12-09` (요청 3·4 그림 묶음 별도 전달).
