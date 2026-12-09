# W1F-V2-1209 조건부 GO 반입 및 Wave 1F 도구 구현 진입 기록 (2026-12-09 UTC)

- **작성 시각 (UTC)**: `2026-12-09 11:20 UTC`
- **가지**: `agy/handoff-1209` (바탕 핀 `afd05b631` · 로컬 전용 · push 없음 · 공유 기록 3종 무변경)
- **반입한 독립 반박 ZIP**: `AGY_W1F-V2-1209_review.zip` (`61,145 B`, sha256 b1c666c9c4c096d06b153ea80515e04d0ccbf640e1d9f01e933edaac14f8fce9, `SHA256SUMS.txt` 8/8 OK)
- **반입 커밋**: `<<sha:review(w1f_v2): independent rebuttal W1F-V2-1209>>` (`stable patch-id` `67e2dca9d75323fafaa8a3dfc21c408cc5acc3f8` 원 패치 100% 일치 · `files/` 4/4 바이트 일치)
- **독립 재현 확인**: `verify_w1f_v2.py` 실행 `rc = 0`, `verify_w1f_v2_output.txt` (`6,524 B`) 바이트 완전 일치.

## 1. 판정 요약 (Antigravity 표지 · Codex verified 아님 · 원장 표지 `agy`)
- **결론**: **조건부 GO** — `scripts/suyoung_3d_am_benchmark.py` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) 를 Wave 1F 세대 `w1f_route_ii_bc_v2` 생산자 핀으로 잠그고 다음 단계(`scripts/suyoung_3d_wave1f.py` + 16오프셋 + 계층 2 피복·계면 + `ibb` 블록 생성기 구현) 진입 승인 (새 P1 = 0, 새 P2 = 4, 새 P3 = 3; GPU 발사는 4대 조건 해소·검증 및 1저자 GO 뒤).
- **앞 회차 닫힘**: `W1E-RII-P2-01`, `W1E-RII-P2-02`, `W1F-LRP-P2-02` 전부 닫힘 (`B3_m0025` 생산 속도 프로브 `FB=0.00%`, `hold_err=7.68% < 15%`, `KE_AM/W_ext=3.8e-5`, `lid_spikes >= 8 MPa = 0` 추가 검증).

## 2. 다음 Wave 1F 도구 구현에서 해소할 4대 조건 (`W1FV2-P2-01..04`)
1. `W1FV2-P2-01`: `suyoung_3d_wave1f.py` 에서 레거시 `_extract_load_target_height_interval_um` 호출 금지 — 목표 도달(`[trace[load_target], z_at_target_box]`)과 유지 끝(`[trace[hold_servo][-1], z_after_load_box, z_lid_load_target_um, npz.z_after_load, vox_grid[2]]`) 높이 구간 분리 검증.
2. `W1FV2-P2-02`: `preregistration.md` v2 §3-1 및 `suyoung_3d_wave1f.py` 에 주 관문 `Φ` (`phi_deformed_j_load` · 보조 `phi_at_target`), 주 관문 `f_AM` (`f_am_top_hold_end` · 보조 `f_am_top_at_target`), `< 15%` 대상(`at_target` + `hold_last25` 상·하판), `< 10%` 짝 압력 동등성 분모(`target_gpa`) 1:1 잠금.
3. `W1FV2-P2-03`: `suyoung_3d_wave1f.py` 에 `lid_control == "two_stage_servo"` · `kp == 0.5` · `trigger == 0.75` · `factor == 0.25` · `floor_bc == "k_floor"` · `lid_bc == "linear"` · `lid_ramp_cells is None` 엄격 핀 + `w_ext_load > 0` 및 `W_ext(hold_servo)/W_ext(load)` · `hold_servo_max_abs_v_over_vslow` 진단 QC 추가.
4. `W1FV2-P2-04`: Q2 사후 `lid_spikes` 진단에서 `Stage 1` · `Stage 2 (래치 과도)` · `Stage 2 (정상)` 분리 집계 + `M6` (`R`, 순열 `p`) 추가, `preregistration.md` v2 L72/L232 정합화.

## 3. 원장에 넣을 것 (일요일 12-13 Claude 본 반입 몫)
- `W1F-V2-1209` (표지 `agy`, 조건부 GO, 새 P1=0 · P2=4 · P3=3) 기록.
- `W1E-RII-P2-01/02`, `W1F-LRP-P2-02` → `verified` (표지 `agy`).
- `W1FV2-P2-01..04`, `W1FV2-P3-01..03` 등록 (`P2-01..04` 는 Wave 1F 도구 구현 커밋에서 닫기 대상).
