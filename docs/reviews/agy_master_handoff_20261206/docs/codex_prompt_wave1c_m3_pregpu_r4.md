# [CODEX 투입 전 재심 요청 · R4] Suyoung 3D Wave 1C — `Model 3 (full_mpm)` 9-Arm Qualification Pack

## 1. 목적 및 직전 R3 판정 맥락
- 직전 R3 판정: `PRE_GPU_HOLD` (`8ad596c4b`, P0 **0건**, R2 원 반례 5종 전원 차단, 잔여 차단 P1 **2건** **`R3-01`·`R3-02`**, 비차단 P2 **1건** **`R3-03`**; 판정문 `<Windows 사용자 폴더>\Documents\Codex\audit_pregpu_wave1c_m3_r3_1204\delivery\REVIEW.md`).
- 본 R4 재심 목표: R3 잔여 차단 P1 **2건(`R3-01`, `R3-02`)** + 비차단 P2 **1건(`R3-03`)** 전원 해소 여부와 기존 종결 항목(공식 CPU 회귀 **40/40**, 모의 런처 **10/10**, 실측 NPZ `[64,4,64]→145`·순열 불변성·`127.5296 / 321.0938`, 27조건 시계 `0.0625%`, `contact_area_role="diagnostic_only"`, `DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY`) 유지를 독립 재현으로 판정하고, `kgy` RTX 3090 9팔 투입 가능 여부(**`PRE_GPU_GO` / `PRE_GPU_HOLD`**)를 결정해 주세요.

---

## 2. 고정 심사 입력 (Pin)

| 항목 | 값 |
|---|---|
| 저장소 | `<Windows 사용자 폴더>\agy\dem-agy` (읽기 전용 참조; 원 저장소 수정·`git push` 금지) |
| 브랜치 | `agy/suyoung-1130` |
| **Wave 1C R4 심사 대상 커밋** | `4fb83ba6f73ad4c4fda8975309c74ba92c70aa93` |
| 직전 R3 커밋 (직접 부모) | `8ad596c4b93bc0753117e0cb101b4b5bf284564b` (개변·rebase 없음) |
| 수정된 3파일 (`8ad596c4b..4fb83ba6f`) | `docs/reviews/suyoung_3d_wave1c_m3_qual_20261204/preregistration.md`, `scripts/suyoung_3d_am_benchmark.py`, `scripts/test_suyoung_3d_am_benchmark.py` (`mpm3d_compaction.py`, 2D 바이트 고정 파일, `claude/*`, Rint ② 변경 **0건**) |
| **Wave 1C R4 배포 번들** | `<Windows 사용자 폴더>\agy\suyoung_3d_wave1c_kgy_1204\wave1c_4fb83ba6f_bundle.tar.gz` |
| 번들 크기 / SHA-256 | `131,861 B` / `5216e3de693311d877615ba6b9d894fdca11166a0f73c1a97bbeeb37f092f8ea` |
| 번들 내부 스크립트 SHA-256 | `run_wave1c_kgy.sh` = `4ef3d7ce819b05e487a86fe8a1e7eb30b74ff87526f071384f8eea2115cc2078` · `kgy_preflight_wave1c.sh` = `7ba124aa0841f233763a12a6c1231d3673360eaa6efe612b6527ed26be96d569` · `manifest_4fb83ba6f.sha256` = `73658ffcdee0506345fe4aeb9f6a734274f01f65b71fd4657eae568620ee2b11` |
| Wave 1B 실측 검증 NPZ (선택 참조) | `<Windows 사용자 폴더>\agy\wave1b_f832b80c3_results\extracted\out_wave1b_f832b80c3\w1b_m3_full_mu25_v010.npz` |

---

## 3. R3 지적 3건(`R3-01`~`R3-03`) 해소 요약 및 회귀 매핑

| ID | R3 지적 요약 | R4 구현 수정 (`scripts/suyoung_3d_am_benchmark.py` · `preregistration.md`) | 공식 회귀 및 격리 검증 |
|---|---|---|---|
| **R3-01** (P1) | 관통 팔에 `τ²=-1`을 넣어도 런처가 `COMPLETE 9/9` 반환; 반대로 CPU 정상 수렴 비관통 상태 `τ²=null`은 `TECH_ERROR`로 오분류 | ① `_extract_tau2_for_percolation(vl, tag, reasons)` 신설 후 `VERIFY_WAVE1C_ARM`, `EVAL_GRID_SHIFT`, `EVAL_M3_QS`, `EVAL_M3_SEEDS` 4곳 공통 적용: `se_percolating is True`이면 **유한 양수(`> 0`) `tau2_bulk_fv`** 필수(`<= 0`/`None`/비수치는 `TECH_ERROR`); `se_percolating is False`이면 `tau2_bulk_fv is None` 필수(수렴 비관통은 `SCIENTIFIC_HOLD`, 비-`None` 값은 `TECH_ERROR`). ② `_is_scientific_hold_reason()`에서 `tau2_nonpositive_or_nonpercolating` / `_tau2_nonpositive(_HOLD)?$` 삭제 → 음수·영 `τ²`는 절대 `SCIENTIFIC_HOLD`가 될 수 없음. ③ `_check_arm_common_qc()`에서 `recontact_after_detach`/`fv_converged`/`se_percolating` 비-`bool`은 `TECH_ERROR`, 정상 `bool` 위반만 `SCIENTIFIC_HOLD`로 엄격 분리. | `test_w1c_r3_01_02_03_closures_tau2_percolation_springback_label` (`tau2=-1/0/None` 관통 팔 전원 `TECH_ERROR`, 실측 CPU `_solve_tau2_fv_numpy` 분리 슬랩 `se_percolating=False, fv_converged=True, tau2=None` 전원 `SCIENTIFIC_HOLD` + `VERIFY_WAVE1C_EVAL rc=0`) + 배포 번들 모의 런처 **Case 8 (`tau2_neg1` -> 1팔 퇴역·재실행 `rc=1`)** & **Case 9 (`nonperc_null` -> `COMPLETE 9/9 SCIENTIFIC_HOLD rc=0` + 재개 9/9 스킵)** |
| **R3-02** (P1) | 저장 높이와 NPZ를 두고 한 팔 영수증만 `springback_pct` `11% → 21%`로 바꿔도 9팔 재사용 후 3시드 평균 `14.3333%` 게시 | ① `_check_springback_consistency(tag, arm, reasons)` 신설: 저장된 `z_bed_load_um`/`z_bed_unload_um`(4자리 반올림 `±5e-5 µm`)의 4개 모서리 구간에서 정확 십진(`Decimal`)으로 스프링백 범위를 재산출하고 기록 정밀도(`±5.1e-4 %`) 밖이면 `TECH_ERROR` 거부(`VERIFY_WAVE1C_ARM`, `EVAL_M3_SEEDS`, `EVAL_M3_QS`, `EVAL_GRID_SHIFT` 전원 적용). ② `save_benchmark_state_npz()` 및 `RUN_3WAY`에 비반올림 `z_bed_load_um` 저장 추가(기존 `z_bed_ul_um`와 함께 NPZ 필수 키 봉인) + `VERIFY_WAVE1C_ARM`에서 NPZ `z_bed_load_um`/`z_bed_ul_um` ↔ JSON `z_bed_load_um`/`z_bed_unload_um`(`<=5.1e-5`) 및 NPZ 직접 재산출 스프링백 ↔ JSON `springback_pct`(`<=5.1e-4`) 교차 검증 → JSON에서 높이와 스프링백을 **동시 변조**해도 차단. | `test_w1c_r3_01_02_03_...` (`11%→21%` 단독 변조, `z_bed_load_um`+`springback_pct` 동시 변조, 실제 4dp/3dp 반올림 경계 통과 vs `+0.01%` 실패) + 배포 번들 모의 런처 **Case 10 (`tamper_sb` -> `s303` 1팔 퇴역·재실행 `rc=1`)** |
| **R3-03** (P2) | 사전등록서에 적힌 `DEVELOPMENT_DATA_ONLY`를 넣으면 검증 실패(생산자는 `DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY` 기록) | `preregistration.md` §4.0 정식 범위 라벨을 생산자·검증기 정준 상수 `LABEL_DEFAULT = "DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"`와 정확 일치시키고 단위 테스트로 문구 일치 고정. | `test_w1c_r3_01_02_03_...` (`LABEL_DEFAULT`와 `preregistration.md` 원문 일치 검증) |

---

## 4. R4 독립 검증 체크리스트 (요청 범위)
1. **Git / 번들 정합성**: `4fb83ba6f`가 `8ad596c4b`의 직접 자식인지, 3파일 외 변경 `0`건, 번들 SHA-256(`5216e3de...`), `manifest_4fb83ba6f.sha256` 7/7 Git 바이트 일치, `CRLF=0`, 개인정보 노출 `0`건, `bash -n` 및 무인자 가드 `rc=2` 확인.
2. **공식 회귀**: 고정 Git 사본 및 배포 번들 사본에서 `unittest` **40/40 PASS** + 8개 CLI `--help` 확인 (기존 실측 NPZ `[64,4,64]→145`, 순열 불변성, `127.5296 / 321.0938`, 27조건 시계 `0.0625%`, R1·R2 봉합 무퇴행 포함).
3. **R3 지적 3건(`R3-01`~`R3-03`) 반례 독립 재현 및 정상 대조 유지**:
   - `R3-01a`: 관통 팔에 `tau2_bulk_fv = -1` (또는 `0` / `null`) 주입 → `VERIFY_WAVE1C_ARM` 거부, 런처 1팔 퇴역·재실행(`rc=1`), 3종 평가기 전원 `TECH_ERROR` (`VERIFY_WAVE1C_EVAL rc=1`).
   - `R3-01b`: CPU 정상 수렴 비관통 상태(`se_percolating=False, fv_converged=True, tau2_bulk_fv=None`) → `VERIFY_WAVE1C_ARM` 통과, 3종 평가기 전원 `SCIENTIFIC_HOLD` (`technical_error_reasons=[]`, `VERIFY_WAVE1C_EVAL rc=0`), 런처 `COMPLETE 9/9` (`rc=0`) + 재개 시 9팔 스킵.
   - `R3-02`: (a) 저장 높이와 NPZ를 유지한 채 한 팔 `springback_pct`만 `11% → 21%` 변조 시 재개 차단(`s303` 1팔 재실행) 및 `EVAL_M3_SEEDS` `TECH_ERROR` (`summary=None`); (b) JSON에서 `z_bed_load_um`와 `springback_pct`를 동시 변조해도 NPZ 높이 대조로 차단; (c) 실제 4dp/3dp 반올림 영수증 양성 대조 통과.
   - `R3-03`: `preregistration.md` 정식 라벨 `"DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"` 그대로 입력 시 팔 검증기·평가기 전원 통과 확인.

## 5. 절대 금지 및 산출물 형식
- **금지**: 원 저장소 수정·커밋·`git push`, 원격 SSH/SCP, GPU 본 실행(0건).
- **고정 라벨 유지**: `DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY`, `physics_result=false`, `stage3_go=false`, `three_dimensional_go=false`, `contact_area_role="diagnostic_only"`.
- **산출물**: `PRE_GPU_GO` 또는 `PRE_GPU_HOLD` 판정문(`REVIEW.md`) + 독립 재현 증거·인계 ZIP을 `<Windows 사용자 폴더>\Documents\Codex\audit_pregpu_wave1c_m3_r4_1204\delivery\` 아래로 정리해 주세요.
