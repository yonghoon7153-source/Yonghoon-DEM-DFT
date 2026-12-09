# agy 반박 요청서 — W1F-TOOLS-1209 (수영 3D Wave 1F 도구 · 16오프셋 · 계층 2 · `ibb` 블록 검증)

- **요청 ID**: `W1F-TOOLS-1209`
- **선행 근거**: `W1F-V2-1209` (`docs/reviews/agy_review_w1f_v2_20261209.md`, 조건부 GO · P1=0, P2=4, P3=3), `W1E-S0-1209` (`W1ES0-P201` · `W1ES0-P301`), `W1F-LRP-1209` (`W1F-LRP-P2-01`), Wave 1F 사전등록 v2 (`docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`).
- **결과 0 건 · GPU 0 건**: 본 요청은 Wave 1F 도구·평가기·16오프셋·계층 2 피복/계면 모듈·`ibb` RTX 3090 블록 및 `W1FV2-P2-01..04` 해소에 대한 독립 반박 리뷰이며, GPU 생산 런 **0 건** · 원격 접속 **0 건** · 생산자 `scripts/suyoung_3d_am_benchmark.py` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) 및 Wave 1E 도구 무변경.

## 대상 파일 및 고정 해시
- `scripts/suyoung_3d_wave1f.py`: sha256 b5392fdf25817546c86b33ee4aa4690841bed442962191d4022d7f1b8aa63970
- `scripts/make_suyoung_3d_wave1f_ibb_block.py`: sha256 79d549f8df6a8c729ec447e8c752e7720c061dd37b117a28df7ba5b1ad26d02d
- `scripts/test_suyoung_3d_wave1f.py`: sha256 2aae1e7d900d73c70260cd3d3c01b4cdd09d0811a5bb93858a95b3354471ca07 (시험 먼저: 구현 전 7/7 오류 → 구현 후 `7/7 OK` · 생산자 시험 `6/6 + 9/9 + 6/6 OK`, `-W default` 경고 0)
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt`: `70,071 B`, md5 23823ed861d0e2f221dc94bc356de303, sha256 e33d1e40af977f3f6e4a39e543618d57247bde06a53dcb86d257067498a342c8 (`--check` OK)
- `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`: sha256 b4216342294c1607b73fb4f26a9b64c9a370e664be1861627069f446c9ff6e4d

## 검증 질문 (Q1–Q7)
1. **Q1 (`W1ES0-P201` 6종 거부 · `W1ES0-P301` LF)**: `verify_w1f_receipt_integrity` 가 #1(`TEST_ONLY*` / `registry_overridden`), #2(실행 `__file__` 직접 sha256), #3(`case_plan_sha256`), #4(3파일 `producer_sha256`), #5(비공집합 `inputs[]` + 전후 sha256 + `registry_sha256`), #6(`derived` 재계산 대조) 변조 반례 6/6 전부 `rc = 2, REFUSED` 를 내는지, 원자적 쓰기가 CRLF 0 줄인지 확인.
2. **Q2 (`W1FV2-P2-01` 높이 분리 검증)**: `check_two_stage_servo_heights` 가 레거시 `_extract_load_target_height_interval_um` 을 호출하지 않고 목표 도달(`load_target` ↔ `z_at_target_box`)과 유지 끝(`hold_servo[-1]` ↔ `z_after_load_box` ↔ `z_lid_load_target_um` ↔ `voxel_load.z_bed_um` ↔ `npz.z_after_load`)을 분리 검증하는지 확인.
3. **Q3 (`W1FV2-P2-02` · `P2-03` 관문 열/분모 잠금 및 엄격 핀)**: 주 관문 `Φ` = `phi_deformed_j_load` (보조 `phi_at_target`), 주 `f_AM` = `f_am_top_hold_end` (보조 `f_am_top_at_target`), `< 15%` (`at_target` + `hold_last25` 상·하판), `< 10%` 짝 동등성 분모 `target_gpa`, `kp = 0.5 / trigger = 0.75 / factor = 0.25 / k_floor / linear / no-ramp` 엄격 핀, `w_ext_load > 0` 및 `W_ext(hold)/W_ext(load)` QC 확인.
4. **Q4 (`W1FV2-P2-04` Q2 분리 진단 및 등록 정합)**: `analyze_lid_spikes_split` 의 `Stage 1` · `Stage 2 (래치 과도)` · `Stage 2 (정상)` 분리 집계 + `M6` (`R`, 순열 `p`) 및 `preregistration.md` v2 L72/L122/L157/L232 정합 확인.
5. **Q5 (16오프셋 `τ²_geom16` · `C1R` · 계층 2 피복/계면)**: 16오프셋 중 1건이라도 비관통 시 `SCIENTIFIC_HOLD` (`None`), 미수렴 시 `TECH_ERROR` (`None`), `C1R` 허용폭 `1e-6`, 계층 2 (`contact_area_role = diagnostic_only`, `contact_area_gated = False`, `T1/T4/T5/T7/T8/T12/T13/T14` 및 변이 시험) 확인.
6. **Q6 (`w1f_ibb_block.txt` 및 격리)**: `--check` 일치, `bash -n` 통과, `!`/TAB/CR 0건, 생산자 3파일 + 도구 sha256 핀, `sinfo`/`squeue`/`watch -n 30` (따옴표 보존), `two_stage_servo` 및 ④ `0.125 0.125 0.0` 인자 일치, 생산자 및 Wave 1E 파일 변경 0건 확인.
7. **Q7 (판정)**: Wave 1F 도구 고정 및 1저자 GPU 발사 GO 진입 **GO / 조건부 GO / HOLD** 판정 (숨은 결함 포함).
