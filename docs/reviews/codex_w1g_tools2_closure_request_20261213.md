# Codex 독립 구현 종결 재확인 요청서 — `W1G-TOOLS2-1213` (직전 `W1G-TOOLS-1211` 차단 P1 8건 `W1GT-01..08` 전수 폐쇄 검증)

- **요청일**: 2026-12-13 · **요청 대상**: Codex 독립 반박 창 (로컬 클린 클론 반입 검증)
- **선행 독립 리뷰 반입**: `CODEX_W1G-TOOLS-1211` (`HOLD`, `P0=0 · P1=8 (W1GT-01..08) · P2/P3=0`, 커밋 `#124` 95f6bb10cf0b121fff2296dfa13b0a493014dfc9, stable patch-id 3ab46d033ef827f32b2d513ac1e1af033bc7d4b4 보존)
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`)
- **심사 범위 (분리 판정)**:
  - **판정 대상**: `scripts/suyoung_3d_wave1g.py` (평가기·사전검사·CPU 분해) 및 `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` · `w1g_block.txt` (비식별 실행 블록) 의 **동결 적합성 (`GO` / `HOLD`)**.
  - **비대상**: 실제 Stage 1/2 GPU 본 실행 발사 및 원격 접속 (별도 1저자 승인 대상 · 현재 생산 GPU 실행 0건 · 원격 접속 0건).

---

## 1. 시험 우선(Tests-First) 커밋 이력 및 대상 파일 SHA-256

1. **직전 Codex 리뷰 반입 (`#124`)**: 95f6bb10cf0b121fff2296dfa13b0a493014dfc9 (`stable patch-id` 3ab46d033ef827f32b2d513ac1e1af033bc7d4b4)
2. **시험 우선 적색 상태 커밋 (`#125`)**: 466497b65213fc6d0c146f8e8d68b4aeeffb1be6
   - 수정 전 `scripts/test_suyoung_3d_wave1g.py` (`test_16..test_19`) + `scripts/test_suyoung_3d_wave1g_block.py` (`test_02` W1GT-08 + `test_03` W1GT-05/07) 실행 시 `Ran 22 tests — FAILED (failures=6)` 실측 (`W1GT-01..08` 전수 적색 재현).
   - 아울러 Python 3.12+ `tarfile.extractall(..., filter="data")` 반영(직전 Python 3.12.3 `DeprecationWarning` 1건 해소).
3. **종결 구현 커밋 (`#126`)**: bfee7c44e4cfe27846d156874ac3737ddeccb2ff
   - `python -W default -m unittest scripts.test_suyoung_3d_wave1g scripts.test_suyoung_3d_wave1g_block scripts.test_suyoung_3d_wave1f` → **35/35 OK** (`19 + 3 + 13`, 경고 0건).
   - Codex 직전 반례 8건(`eval_probe.py`, `ram_vram.py`, `projection.py`, `runner_probe.py` 시나리오) 전부 독립 대조 폐쇄 확인.

| 파일 경로 | 크기 (B) | SHA-256 |
|---|---:|---|
| `scripts/suyoung_3d_wave1g.py` | 167,178 | c4c45b5a4b9d13846f1aa43b3b6efea435230ee0e7d86d78a6e1c939b824e015 |
| `scripts/make_suyoung_3d_wave1g_block.py` | 5,942 | 76485cbf2f5800d89fcb749f0008e00686730d2c050ea741c32d84a3435de37c |
| `scripts/test_suyoung_3d_wave1g.py` | 61,570 | 4156d986876135b2448d651cc5ec6e37fb19eaf3455e3bbcf4a79883ae9778e0 |
| `scripts/test_suyoung_3d_wave1g_block.py` | 19,666 | a1c7123f94d37b371eb373c7e1889571cc9dec26cfaa18b816a00e85fc09cf09 |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_run.sh` | 29,180 | 4431fb5320db9acdc0f84fb10eade109619e6a0b8c95ffee762a18910ff920cf |
| `docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/w1g_block.txt` | 29,708 | 1df0222b543ac1bcb744b9aad0639bb09560e5925db6236fb2bbd67a9bb46ab8 |

- **불변 잠금 자산 (0줄 무변경 확인 대상)**:
  - 잠긴 생산자 3파일: `scripts/suyoung_3d_am_benchmark.py` (76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de), `scripts/suyoung_3d_stage4_dev.py` (3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22), `scripts/additives.py` (e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a)
  - 동결 Wave 1F 도구: `scripts/suyoung_3d_wave1f.py` (5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82)
  - 사전등록 v2.2 (`docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md`), Wave 1F 봉인 자료(`docs/data/suyoung_3d_wave1f_20261211/`), 코팅 Stage 3A/3B 자산, 공유 기록 3종(`CLAUDE.md`, `docs/reviews/findings.json`, `docs/session_20260923_progress.md`).

---

## 2. 차단 지적 8건 종결 매트릭스 (`C1`–`C8`) 및 비회귀 (`C9`)

1. **`C1` (`W1GT-01` · 원시 16행 채점 · 16위상 좌표 일대일 · C1R 잔차/상태 일치)**:
   - `aggregate_tau2_geom16_w1g`: 등록된 16개 위상 좌표 `TAU2_16_OFFSETS` 일대일 검증(16개 동일 원점 복제 거부) 및 50자리 `Decimal` 4중 `sqrt()` 기반 16제곱근 기하평균 도입(`exp(log)` 1-ULP 오차 제거 → 5.0 vs 4.5 정확 10% 및 5.0 vs 4.75 정확 5% 동률 엄격 유지).
   - `_check_arm_tau2_w1g`: 요약값 허용오차 `1e-9` 강화 + 관문 채점은 원행 재계산값 `recomp_tau2_g16` 직접 사용(`4.50004` 요약 변조 → `TECH_ERROR` · `rc=2`).
   - `_validate_c1r_roll_record`: `EXACT_FULL_F64` 시 `rel_tau2_raw == 0.0` 및 `abs_phi_raw == 0.0`, `WITHIN_TOL_FULL_F64` 시 `0 <= both <= tol (<= 1e-6)`, `SCIENTIFIC_HOLD_NON_PERCOLATING` 시 `rel_tau2_raw is None` 및 `abs_phi_raw <= tol` 강제(신규 팔 및 `g0_evidence` 양쪽 적용 → `rel_tau2_raw = 0.125` 거부).
2. **`C2` (`W1GT-02` · 공개 CLI 봉인 `G0` 원본 무결성 강제)**:
   - `WAVE1G_G0_PIN` 에 봉인 Wave 1F `G0` 영수증 정규 JSON 해시(952350663f69516f4996eddde293b8ae1b2cdb3ea8164ce8c38b6108e6a0ca3b) 및 16-오프셋 정규 JSON 해시(0af4ebc6559f003106211bfe561c613761bd9335fe2da5fd49c3cd03b3654964) 추가.
   - `_load_and_verify_sealed_g0_for_cli`: CLI 4개 평가 명령(`EVAL_STAGE1`, `EVAL_QS_10C`, `EVAL_SHIFT_10C`, `EVAL_SEEDS_10C`)에서 (i) 원시 봉인 파일(`--g0` + `--g0-agg`/리포 봉인 집계) 또는 (ii) 사전 부착 JSON 의 양 정규 해시를 검증하고, 검증 통과 시 리포 봉인 원본에서 직접 `G0` 필드를 공급. 단일 필드 변조(`phi_deformed_j_load`: 0.7408 → 0.7608)는 즉시 `TECH_ERROR` (`rc=2`) 거부.
3. **`C3` (`W1GT-03` · 중첩 필드·손상 NPZ·예외 전 경로 원자적 `TECH_ERROR` 덮어쓰기)**:
   - `aggregate_tau2_geom16_w1g` 전 중첩 키(`phi_se_voxel`, `sigma_se_rel_fv`, `se_percolating`, `tau2_bulk_fv`) 안전 검증.
   - `_npz_floor_check_kwargs_w1g` 모든 `np.load`/인덱싱 예외 포착(`npz_load_error`), CLI 평가 4종 전수 `_publish_cli_eval_result` 원자 게시 경유(`Traceback` 0건, 기존 `GO` 파일 `TECH_ERROR` · `stage2_eligible=false` 원자 덮어쓰기, `rc=2`).
4. **`C4` (`W1GT-04` · Stage 1 NPZ 입자 읽기 전 RAM 사전검사 + 유한 cgroup 사용량 누락/비정수 fail-closed)**:
   - `_read_cgroup_avail_bytes`: cgroup v2 (`memory.max` 유한 또는 비정수) 및 v1 (`memory.limit_in_bytes < 2^60`) 에서 사용량 파일 누락·읽기 실패·비정수 시 `-1` 반환 → `evaluate_cpu_ram_preflight` 가 `rc=2` (`REFUSED_INSUFFICIENT_RAM`, `cgroup_avail_invalid`) 로 거부.
   - `_npz_floor_check_kwargs_w1g`: `se_pts_load`/`am_pts_load` 읽기 **전** 작업 부하(`10c_compacted`/`12c_compacted`)에 맞는 `evaluate_cpu_ram_preflight` 실행(14 GiB 조건에서 입자 배열 구체화 0회, `rc=2` 거부), 통과 시에도 각 입자 배열 최대 1회 읽기.
5. **`C5` (`W1GT-05` · 배정 장치 + 동결 생산자 row-0 `ti.init` 할당 한도 이중 검증)**:
   - `evaluate_assigned_gpu_vram_preflight` 에 동결 생산자 `s3d.query_gpu_mem_mb()`(항상 `nvidia-smi` 0번 행 기준 `max(2.0, min(gpu_mem_gb, round(min(tot*0.85, free*0.90)/1024, 1)))`) 산출 `producer_init_cap_gb` 를 추가하고 `WAVE1G_VRAM_FIELD_FLOOR_GIB` (`10c: 4.875`, `12c: 8.373`) 미달 시 초기화 전 `rc=2` (`REFUSED_INSUFFICIENT_VRAM`) 거부(GPU 0 `1,024 MiB` + 배정 GPU 1 `22,528 MiB` 역방향 조합에서 `producer_init_cap_gb = 2.0 < 8.373` 거부).
   - `w1g_run.sh` 사전 점검 및 생성 `.sbatch` 레인/팔 직전 런타임 `PREFLIGHT_VRAM` 이중 방어(동결 생산자 0줄 무변경).
6. **`C6` (`W1GT-06` · CPU 분해 공통 물리 창 강제)**:
   - `run_cpu_decomposition_from_npzs` 에 `common_window_mode` (`"require_match"` 기본 / `"intersect"`) 및 `run_tau2_geom16_from_npz_w1g` 에 `override_z_floor_box`/`override_z_top_box` 추가.
   - 기본 `"require_match"` 에서 상판 불일치(`[0.05, 0.55]` vs `[0.05, 0.85]`) 시 `rc=2` (`REFUSED_WINDOW_MISMATCH`) 거부; `"intersect"` 지정 시 공통 교집합 창 `[0.05, 0.55]` 로 4개 투영점 모두 동일 창 적용(정상 비관통 시 `null` 규약 유지).
7. **`C7` (`W1GT-07` · 배치 자식 실패 전파 · 산출물 검증 완료표지 · 엄격 `bundle` / `bundle-partial` 분리)**:
   - `w1g_run.sh` 생성 `.sbatch`: `verify_arm_outputs` 통과(`rc in {0, 1}` + 유효 JSON + 비어있지 않은 NPZ) 시에만 `done/<arm>.done` 기록, 실패 시 `failed/<arm>.failed` 기록 및 `lanes/lane<k>.rc` 비영 전파 → 배치 종료 시 1건이라도 실패/미검증이면 `WAVE1G_STAGE_FAILED` 출력 및 `exit 1`(재개 시 실패 팔 전원 재실행).
   - `bundle`: Stage 1(3팔) 또는 Stage 2(3팔) 또는 전체(6팔) 완전 검증 집합 + `failed=0` + `notrun=0` 일 때만 `"bundle_class": "verified_complete"` 로 `w1g_return_bundle.tgz` 생성 및 `BUNDLED_OK`; 미완료/실패 디렉터리는 `rc=2` (`BUNDLE_REFUSED_INCOMPLETE`) 거부. 별도 `bundle-partial` 로 `"bundle_class": "partial_incomplete"` (`w1g_partial_bundle.tgz`, `BUNDLED_PARTIAL`) 분리.
8. **`C8` (`W1GT-08` · `start-stage2` 검증된 `--stage1-verdict` 필수화)**:
   - `do_start_stage2` 에서 `--stage1-verdict <path>` 생략·파일 누락·`HOLD`/`TECH_ERROR`/`physics_result!=false`/사유 비어있지 않음 전부 `rc=2` 거부(모의 제출 0회), 유효한 `GO`/`GO`/`stage2_eligible=true` 판정문 지정 시에만 제출 허용.
9. **`C9` (비회귀 · 잠금 보존 · 위생 · 격리)**:
   - `#125` 적색 6건 → `#126` 공식 35/35 OK(`-W default` 경고 0건, Python 3.12+ `tarfile.extractall` `filter="data"` 적용), `make_suyoung_3d_wave1g_block.py --check` (`SYNC_OK`), 본문 `!`/TAB/CR/BOM/별칭 0건, 잠긴 자산·공유 기록 3종 0줄 무변경 확인.
   - 절대 금지: 실무 원본 리포 직접 수정 금지, 원격 접속 금지, 신규 GPU/CPU 생산 본 런 금지, `git push` 금지, `Rint σ` / `W_ad` 23런 ③ 판정 / 트랙 B 12-07 54런 결과 미열람.
   - 산출물: `CODEX_W1G-TOOLS2-1213_review.zip` (`REVIEW.md`, `VERDICT.json`, `patches/0001-*.patch`, `PATCH_IDS.txt`, `files/`, `SHA256SUMS.txt`) 을 저장소 밖 폴더에 저장하고 전체 절대 경로 · 크기 · SHA-256 · stable patch-id · 분리 판정 한 줄을 회신할 것.
