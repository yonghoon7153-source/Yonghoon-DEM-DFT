# Codex 독립 초소형 최종 종결 재확인 요청서 — `W1G-TOOLS3-1213` (직전 `W1G-TOOLS2-1213` 잔여 P1 4건 `01/03/07/08` + 비차단 P2 `T2-N01` 전수 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_W1G-TOOLS2-1213` (`HOLD`, `4/8 CLOSED (02/04/05/06)` · 잔여 `P1=4 (01/03/07/08)` · 별도 `P2=1 (T2-N01)`, 커밋 `#129` 58cf521292160789ec09245688135b7bdb1e3252, stable patch-id bf0e12bb1de660a6d1b2e6a56e6ab834517e6676 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`)
- **심사 범위 (분리 판정)**:
  - **판정 대상**: `scripts/suyoung_3d_wave1g.py` (평가기·사전검사·CPU 분해) 및 `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` · `w1g_block.txt` (비식별 실행 블록) 의 **최종 동결 적합성 (`GO` / `HOLD`)**.
  - **참고**: 본 인계본(`practice_26`)에는 코팅 Stage 3B-0 7팔 회수 결과 봉인 커밋 `#128` (56abb73733c1ac5f16baaca2e265572616239fee, `docs/data/coating_stage3b0_20261213/`, 공식 판정 `3B0_HOLD`)이 함께 적층되어 있으나, **`W1G-TOOLS3-1213` 의 심사 범위는 Wave 1G 평가기 및 비식별 실행 블록 동결에 한정**한다(기존 Wave 1G 잠금 자산 및 코팅 Stage 3A/3B 코드 0줄 무변경).
  - **비대상**: 실제 Stage 1/2 GPU 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 생산 GPU 실행 0건 · 원격 접속 0건).

---

## 1. 시험 우선(Tests-First) 커밋 이력 및 대상 파일 SHA-256

1. **직전 Codex 리뷰 반입 (`#129`)**: 58cf521292160789ec09245688135b7bdb1e3252 (`stable patch-id` bf0e12bb1de660a6d1b2e6a56e6ab834517e6676)
2. **시험 우선 적색 상태 커밋 (`#130`)**: e0f787f278a6ad3d0c20117d24ba15fbc885f760
   - `scripts/test_suyoung_3d_wave1g.py` (`test_20`) + `scripts/test_suyoung_3d_wave1g_block.py` (`test_04`) 실행 시 `Ran 24 tests — FAILED (failures=2)` 실측(비균일 16행 10% 동률 `0.09999999999999996 → GO` 및 완료 후 1비트 변조 NPZ `BUNDLED_OK` 적색 재현).
3. **최종 종결 구현 커밋 (`#131`)**: 50296f76ea5bab1c2d5b9ec19d7d9cb7fba0bef4
   - `python -W default -m unittest scripts.test_suyoung_3d_wave1g scripts.test_suyoung_3d_wave1g_block scripts.test_suyoung_3d_wave1f` → **37/37 OK** (`20 + 4 + 13`, 경고 0건).
   - 직전 Codex 독립 재현 스크립트 5종(`eval_replay.py`, `projection_replay.py`, `resource_replay.py`, `runner_replay.py`, `resource_runner.py`) 전수 재실행 → 잔여 P1 4건 + P2 `T2-N01` **100% 폐쇄** 확인.

| 파일 경로 | 크기 (B) | SHA-256 |
|---|---:|---|
| `scripts/suyoung_3d_wave1g.py` | 172,201 | 2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a |
| `scripts/make_suyoung_3d_wave1g_block.py` | 5,942 | 76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c |
| `scripts/test_suyoung_3d_wave1g.py` | 68,583 | 80fb5332782732d15c2f37c5b01e7b9267b360453ec11649d575928368b50468 |
| `scripts/test_suyoung_3d_wave1g_block.py` | 28,324 | f96bb47cda3376b8435fbd4f58a22b8f38515e82fc9fcd4970781e85d187a63c |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` | 32,000 | 2c670150b694ea4126b2cf162d18affa3180ceecb62fe499a30a67f2d074e686 |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_block.txt` | 32,528 | d90861ef1be59d2349b539de667d20fbc61f9fce6cb9de894f008199680c2779 |

- **불변 잠금 자산 (0줄 무변경 확인 대상)**:
  - 잠긴 생산자 3파일: `scripts/suyoung_3d_am_benchmark.py` (76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de), `scripts/suyoung_3d_stage4_dev.py` (3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22), `scripts/additives.py` (e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a)
  - 동결 Wave 1F 도구: `scripts/suyoung_3d_wave1f.py` (5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82)
  - 사전등록 v2.2 (`docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md`), Wave 1F 봉인 자료(`docs/data/suyoung_3d_wave1f_20261211/`), 코팅 Stage 3A/3B 코드 및 선행 봉인 자료, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 잔여 4 P1 + 1 P2 종결 매트릭스 (`D1`–`D6`)

1. **`D1` (`W1GT-01` · 비균일 16행 정확 유리수 곱 비교)**:
   - `_tau2_pair_rel_w1g`: 양쪽 원시 16행의 정확한 유리수(`fractions.Fraction(str(tau2_bulk_fv))`) 곱 `P, Q` 를 계산해 `min(P, Q) * d^16 > max(P, Q) * n^16` (`n/d = 1 - tol`: 10% 는 `9/10`, 5% 는 `19/20`) 으로 엄격 `<` 를 판정하고, 표시값 `rel_tau2_geom16` 은 50자리 `Decimal` 4중 `sqrt()` 로 분리 산출(임의 오차 여유 0).
   - 재현 확인: `eval_replay.py` 의 `nonuniform_tie` (15×5.0 + 1×5.001 vs 15×4.5 + 1×4.5009) 및 5% 비균일 동률 모두 `SCIENTIFIC_HOLD` · `stage2_eligible = false`.
2. **`D2` (`W1GT-03` · 직렬화 예외 포함 원자 교체 + 선언 NPZ 필수 배열/높이 검증)**:
   - `_safe_load_json`: `parse_float` 유한성 검사(`1e400` 거부) + `parse_constant` 비유한 상수(`NaN`/`Infinity`) 거부 + `RecursionError`/`ValueError` 포착.
   - `validate_w1g_arm_receipt` / `_check_arm_mechanical`: `hold_servo_max_abs_v_over_vslow` 비유한 값(`NaN`/`Inf`) 거부.
   - `_publish_cli_eval_result`: `write_json_atomic(out_path, res)` 및 `json.dumps(..., allow_nan=False)` 를 `try:` 내부로 이동해 직렬화 실패 시에도 항상 `TECH_ERROR` · `stage2_eligible = false` 로 `--out` 을 원자 덮어쓰기(`rc=2`, `Traceback` 0건).
   - `_npz_floor_check_kwargs_w1g`: RAM 통과 후 선언된 NPZ 에서 ① 유한 `z_after_load`, ② 비어있지 않은 유한 `(N, 3)` `se_pts_load`, ③ 비어있지 않은 유한 `(M, 3)` `am_pts_load` 3종을 모두 필수 검증(`eval_replay.py` + `resource_replay.py` 9/9 결측·빈배열·침범 전원 `rc=2`, `TECH_ERROR`).
3. **`D3` (`W1GT-07` · 완료·재개·엄격 번들 공용 산출물 재검증)**:
   - `w1g_run.sh`: `verify_arm_outputs` 에서 `json_sha256`, `npz_bytes`, 스트리밍 `npz_sha256` 및 영수증 `state_npz_sha256` 일치를 검증해 `done/<arm>.done` 에 기록.
   - `verify_done_arm` (재개) 및 `do_bundle_impl` `_is_verified_arm` (엄격 `bundle`) 양쪽에서 원 저장 위치의 `.json` / `.npz` 존재·크기·SHA-256·`state_npz_sha256` 를 재대조(대용량 `.npz` 는 반환 tar 미포함 유지).
   - 재현 확인: `runner_replay.py` `c7_revalidation` (`intact` 0회 / `npz_byte_flip` 1회 / `npz_one_byte` 1회 / `json_changed` 1회 / `npz_absent` `bundle rc=2`).
4. **`D4` (`W1GT-08` · `start-stage2` 2시드 하위 판정 및 구조 정합성 검증)**:
   - `w1g_run.sh` `do_start_stage2`: `gate == "EVAL_W1G_REFINE_10C_12C"`, `stage == 1`, `label`, `physics_result/stage3_go/three_dimensional_go == false`, 최상위 `GO/GO/stage2_eligible == true`, `g0_evidence_errors == []`, `tech/mech/transport_reasons == []` 및 `seeds.s101` · `seeds.s202` 양쪽의 `mechanical_verdict == "GO"`, `transport_verdict == "GO"`, 사유 목록 3종 모두 `[]` 를 강제.
   - 재현 확인: `runner_replay.py` `c8_verdict_check` 음성 10/10 전부 `rc=2` · 모의 제출 0회, 정상 `go` 만 `rc=0` · 모의 제출 1회.
5. **`D5` (`T2-N01` [P2] · CPU 분해 비유한 창 거부 및 CLI 오류 게시)**:
   - `run_cpu_decomposition_from_npzs`: 두 NPZ 창의 유한성 및 `z_top > z_floor` · `lx, ly > 0` 를 `max/min` 전에 검사하고 비유한 값을 `None` 으로 안전 직렬화(`rc=2`, 투영 0회). CLI `RUN_CPU_DECOMP` 도 거부 시 `--out` 에 오류 JSON 을 원자 덮어쓰기(`projection_replay.py` `nan_lid_10`, `nan_lid_12`, `cli_nan_lid_12`, `cli_mismatch` 전원 `rc=2`, 이전 파일 미보존).
6. **`D6` (기 종결 4건 비회귀 · 시험 37/37 · 잠금 보존 · 금지 사항)**:
   - 이미 종결된 `W1GT-02`, `W1GT-04`, `W1GT-05`, `W1GT-06` 비회귀 + `#130` 적색 2/24 → `#131` 공식 37/37 OK (`-W default` 경고 0건) + `SYNC_OK` + 위생 0건 + 잠긴 자산·공유 기록 3종 무변경.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 실제 GPU/CPU 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_W1G-TOOLS3-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
