[AGY 독립 리뷰] W1F-TOOLS3-1209 — GO
요청: docs/reviews/agy_w1f_tools3_request_20261209.md
독립성 한정: 실무 = agy 실무 창 · 반박 = agy 반박 창 (같은 앱 · 다른 창)

---

## 0. 결론 · 범위

- **판정**: **GO** (`P1 = 0, P2 = 0, P3 = 2` · 좁은 재확인 `R1–R5` 전부 통과)
- **판정 범위**:
  - **Wave 1F 사후 평가 도구 (`scripts/suyoung_3d_wave1f.py` · `scripts/test_suyoung_3d_wave1f.py`)**: 앞 회차(`W1F-TOOLS2-1209`)의 `P1` 2건(`W1F-TOOLS2-P1-01a`, `P1-01b`, `P1-02`), `P2-01`, `P3-01`이 모두 닫힘 (`[직접 재현]`). `W1F-TOOLS2-P2-02`(`T2` 구형 복셀화 ~5–6% 진단 전용 한계)는 기존대로 알려진 한계 유지.
  - **Part A `ibb` 3-GPU LPT 실행 블록 (`w1f_ibb_block.txt` md5 `d5dd44b755354b139f69eb3742d51d6e`, `w1f_ibb.sh`, `run_wave1f_ibb.sh`, `preregistration.md`, `make_suyoung_3d_wave1f_ibb_block.py`)**: `59512c2cf..ede572174` 0줄 무변경 확인 — 도구 + 실행 블록 전체 **동결 적합 (`GO`)**.
  - **최종 GPU 발사 승인**: 1저자 결정 몫(본 리뷰는 서버 미접속·잡 미발사).
- **리뷰 핀**: 바탕 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` (`claude/sdcp-dem-manuscript-si-pqwtv8`) + `AGY_HANDOFF-1209_practice_07.zip` (sha256 d57e6c717a3cc915530a23f9db8874eb78d7843f4000af8a3291ff9f0c39ce9a, 56패치 `SHA256SUMS` 443/443 · `PATCH_IDS` 56/56 · 파일 386/386 바이트 일치) 적용 끝 커밋 `ede572174f2a0cd80604b6babdb61f537a20840b` (`[직접 재현]`).

---

## 1. 독립 수치·동작 교차검증 표 (`R1–R5`)

| 항목 / 칸 | 실무 보고 값 | 반박 독립 재현 값 | 차이 | 허용폭 | 판정 |
|---|---|---|---|---|---|
| `tests-first` (`d920bdea1`) | `Ran 13 tests -> FAILED (failures=4, errors=1)` (`test_12` `KeyError: 'se_gids'`) | `Ran 13 tests -> FAILED (failures=4, errors=1)` (`test_09/10/11/13` FAIL + `test_12` `KeyError: 'se_gids'`) | `0` | 완전 일치 | 일치 (`[직접 재현]`) |
| `HEAD` 단위 시험 4 스위트 (`-W default`, 스레드=1) | `13 OK`, `6 OK`, `9 OK`, `10 OK (4 skip)`, 경고 0 | `13 OK`, `6 OK`, `9 OK`, `10 OK (skipped=4)`, 경고 `0` | `0` | 완전 일치 | 일치 (`[직접 재현]`) |
| `R1` `compute_layer2_from_npz` (`[0,0,0]` · `[0.125,0.125,0]`) | `rc=0, status="OK"`, `C_end_0 == C_seed_0` | unshifted & `shxy`: `rc=0, OK, |C_end_0 - C_seed_0| = 0.00e+00`, CLI `rc=0`, 변조 시 `rc=2 REFUSED` | `0` | `1e-6` | 일치 (`[직접 재현]`) |
| `R2` `_rasterize_am_gids_to_vox` 주기 래핑 | `(19,10,5) -> gid=0` | 1D x-래핑 `(19,10,5)`: `periodic=True -> 0` vs `False -> 1`; 2D 코너 `(19,0,5)`: `True -> 0` vs `False -> 1` | `0` | 정확 정수 | 일치 (`[직접 재현]`) |
| `R3` `evaluate_w1f_qs` `ke_sliding_mixed_flag` | `ratio=4.0 -> False`, `ratio=2.5 -> True` | `4.0 -> False`, `3.0 -> False`, `ke_am=2.999 -> True`, `ke_se=2.999 -> True`, `2.5 -> True` | `0` | 정확 논리값 | 일치 (`[직접 재현]`) |
| `R4` 역할명·`arm7_6c`·`C1R`·CLI `--*-npz` | `TECH_ERROR` / `SCIENTIFIC_HOLD_NON_PERCOLATING` / `rc=2` | 역할 불일치·`arm7` 변조·누락 `.npz`·SE 바닥 관통(해시 일치 상태 포함) 전부 `TECH_ERROR`; C1R 비투과=`SCIENTIFIC_HOLD_NON_PERCOLATING`, 미수렴=`TECH_ERROR` | `0` | 완전 일치 | 일치 (`[직접 재현]`) |
| `R5` 격리 (`59512c2cf..ede572174`) | Part A 5종 · 생산기 3종 · Wave 1E · 공용 3종 0줄 | `PartA_ibb_5`, `Locked_Producer_3`, `Shared_Docs_3`, `Wave1E_all(107)` 전부 `diff_empty=True`; `w1f_ibb_block.txt` md5 `d5dd44b755354b139f69eb3742d51d6e`; `suyoung_3d_am_benchmark.py` sha256 `76d0cf3a794732de...` | `0`줄 | `0`줄 | 일치 (`[직접 재현]`) |

---

## 2. 새 P1 · P2 · P3

- **새 P1**: 없음 (`0`건).
- **새 P2**: 없음 (`0`건).
- **새 P3 (2건 — 알려진 한계 · 문서 위생, 비차단)**:
  1. **`W1F-TOOLS3-P3-01` (`_npz_floor_check_kwargs`의 `am_pts_load` 미검사)**:
     - 반례: `se_pts_load`는 바닥 위(`z_floor + 0.005`)이고 `am_pts_load`만 바닥 아래(`z_floor - 0.05`)인 `.npz`(해시 일치)를 `EVAL_W1F_QS --arm1-npz`에 넘기면 `min(se_pts_load[:, 2])`만 읽으므로 `GO`를 반환함 (`[직접 재현]`).
     - 기대/실제: 기대=`min(se_z, am_z)` 검사 시 `TECH_ERROR`, 실제=`GO` (`verify_w1f_tools3.py` `R4_am_only_pen_P3`).
     - 비차단 근거: 실제 `full_mpm` 계산에서 바닥 경계조건은 모든 MPM 입자에 동일 적용되고 SE가 바닥에 분포하므로 단독 AM 관통 가능성은 극히 낮음. 향후 보강 시 `am_pts_load[:, 2]` 최솟값 병합 권고.
  2. **`W1F-TOOLS3-P3-02` (요청서 커밋 SHA 자리표시자 잔존)**:
     - 반례: `docs/reviews/agy_w1f_tools3_request_20261209.md` L11–12에 실제 SHA(`d920bdea1`, `90b96315c`) 대신 `<<sha:test(wave1f): add tests-first for W1F-TOOLS2>>`, `<<sha:fix(wave1f): close W1F-TOOLS2-P1-01/02>>` 문자열이 그대로 남아 있음 (`[원자료 대조]`).
     - 재현: `verify_w1f_tools3.py` §7 `request_placeholders`. 문서 기록 위생 사항이며 코드·수치 영향 0.

---

## 3. 질문 `R1–R5` 답 · 앞 회차 닫힘 판정

| 질문 / 앞 회차 ID | 판정 | 근거 |
|---|---|---|
| **`R1` (`W1F-TOOLS2-P1-01a`)** | **닫힘** | `compute_layer2_from_npz()`가 실제 생산기 `bm.prepare_shifted_3way_initial_state()`의 정본 6키(`se_gid_pts`, `am_gid_pts`, `pack["am_centers_um"]`, `am_c_box_init`, `am_r_box`, `pts_all[:n_pts_am]`, `z_lid_init`)를 사용. unshifted 및 `shxy=[0.125,0.125,0]` 실 생산기 `.npz` 모두 `rc=0, OK, C_end_0 == C_seed_0`, 변조 시 `rc=2 REFUSED`. 또한 `suyoung_3d_am_benchmark.py` L4779–4780에서 `am_centers_load_box`가 주기 원형 COM(`decompose_periodic_rigid_ke_numpy`)으로 갱신됨을 직접 확인 (`[직접 재현]` · `[원자료 대조]`). |
| **`R2` (`W1F-TOOLS2-P1-01b`)** | **닫힘** | `_rasterize_am_gids_to_vox()`가 기본 `periodic_xy=True`에서 원형 평균(`atan2`) 및 주기 최소이미지 xy 거리를 사용(또한 `am_centers_box` 지원). 1D x-래핑 `(19,10,5)` 및 2D 코너 래핑 `(19,0,5)` 모두 `periodic_xy=True -> gid=0` (`False -> 1`) 확인 (`[직접 재현]`). |
| **`R3` (`W1F-TOOLS2-P1-02`)** | **닫힘** | `evaluate_w1f_qs()` L920이 Wave 1E 원 규칙대로 `ke_am_ratio < 3.0` / `ke_se_ratio < 3.0`을 비교. 경계 스윕 `4.0 -> False`, `3.0 -> False`, `2.999 -> True` (`am`/`se` 각각), `2.5 -> True` 확인 (`[직접 재현]`). |
| **`R4` (`W1F-TOOLS2-P2-01`)** | **닫힘** | `EVAL_W1F_QS`, `EVAL_W1F_GRID_SHIFT`(포함 `arm7_6c`), `EVAL_W1F_SEEDS` 모두 역할별 정확한 arm 이름 바인딩과 `arm7_6c`의 `validate_w1f_arm_receipt()` 호출 강제 (`[직접 재현]`). |
| **`R4` (`W1F-TOOLS2-P3-01`)** | **닫힘** | `run_tau2_geom16_from_npz()`가 비투과(`SCIENTIFIC_HOLD_NON_PERCOLATING`, `c1r_non_percolating`)와 FV 미수렴(`TECH_ERROR`, `c1r_fv_unconverged`)을 분리. CLI `--arm1-npz`/`--arm2-npz`/`--base-npz`/`--refined-npz`/`--shifted-npz`/`--arm6c-npz`/`--arm-npzs`가 누락 파일·해시 불일치·SE 바닥 관통(`z_min < z_floor - 0.6dx`)을 모두 `TECH_ERROR` (`rc=2`)로 거부 (`[직접 재현]`). 단 `am_pts_load` 단독 관통 미검사는 `W1F-TOOLS3-P3-01`로 기록. |
| **`R4` (`W1F-TOOLS2-P2-02`)** | **열림 (알려진 한계 유지)** | `T2` 해석 구형 대조 ~5–6% 복셀화 차이는 진단 전용(`contact_area_gated = False`) 알려진 한계로 유지 (`[원자료 대조]`). |
| **`R5` (격리 · 종합 판정)** | **통과 (`GO`)** | Part A `ibb` 블록 5종 · 생산기 3종 · Wave 1E 107종 · 공용 문서 3종 전부 `0`줄 변경. Wave 1F 사후 평가 도구 + `ibb` 3-GPU LPT 블록 동결 **`GO`** (`[직접 재현]`). |

---

## 4. 값 열람 범위 · 실행 명령 기록

- **열람한 자료**: `docs/reviews/agy_w1f_tools3_request_20261209.md`, `git diff 59512c2cf..b9d08a574` (`scripts/suyoung_3d_wave1f.py`, `scripts/test_suyoung_3d_wave1f.py`), `scripts/suyoung_3d_am_benchmark.py` (`extract_am_kinematics`·`compute_voxel_metrics_and_tau2` 읽기 전용 대조).
- **열지 않은 자료**: `Rint σ` (`verdict_results.json`), `W_ad` 23런 재확정 ③ 판정 지표, 트랙 B 12-07 54런 값, 다른 리뷰어 판정문.
- **실행 명령**:
  1. `AGY_HANDOFF-1209_practice_07.zip` sha256 · `SHA256SUMS` 443/443 · `PATCH_IDS` 56/56 · `git am --3way` · 파일 386/386 바이트 대조 (`REVIEW_PIN = ede572174f2a0cd80604b6babdb61f537a20840b`)
  2. `python docs/reviews/agy_w1f_tools3_evidence_20261209/verify_w1f_tools3.py` (2회 연속 실행, `RUN1 == RUN2` 바이트 동일, sha256 a7bb6affe1f408569dec07fbebcf28c8922cc89728df9fbb46064f5e7cb6514a)
  3. `git diff --stat 59512c2cf..ede572174` 격리 대조 및 `git archive d920bdea1` `tests-first` 재현 (`docs/reviews/agy_w1f_tools3_evidence_20261209/git_isolation_and_tests_first.txt`)
