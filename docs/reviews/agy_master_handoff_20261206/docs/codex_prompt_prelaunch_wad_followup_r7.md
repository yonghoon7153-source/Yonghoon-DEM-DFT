# Codex Pre-Launch Audit Prompt — W_ad 23-Run Follow-Up Pack R7 (`279d6a3eb`)

당신은 독립 사전투입 감사관(Codex)입니다.
이전 R6 판정(`DESIGN_REVISE`, `b01914551`, `P0=0`, `R4-01 CLOSED`, `R4-02 CLOSED`, `P2=0`, 잔여 차단 `P1=1`: `R6-01` 동일 `s101` CNF 116원자·결합 복사본에서 `bot_grip_ids` 1개만 `36 → 24` 교체 시 3경로 모두 `23/23`·합성 3시드 구간 `25–30 MPa` 게시)을 닫은 R7 고정 핀에 대해 **`ibb` 20 CPU 투입 전 `DESIGN_GO` / `DESIGN_REVISE`** 를 판정해 주세요.

## 1. 고정 심사 대상 (직접 부모 `b01914551` 대비 3파일만 수정)
- **Git 저장소**: `<Windows 사용자 폴더>\agy\dem-agy`
- **브랜치**: `agy/carbon-peel-1130`
- **직접 부모 핀**: `b01914551eb88724de5e367edbd8ea5cb52a0fc4` (R6)
- **심사 고정 핀**: `279d6a3eb32b191956a70bc79c1799752c616f6e` (`wad_followup_23run_v7`)
- **수정 3경로**:
  1. `scripts/carbon_peel_followup_23run_pack.py`
  2. `scripts/test_wad_followup_23run_pack.py`
  3. `docs/reviews/dft_carbon_peel_stage7c_6c_8b1ext_20261204/preregistration.md`
- **배포 번들 (격리 `/tmp` 검증 완료)**:
  - 경로: `<Windows 사용자 폴더>\agy\wad_followup_23run_ibb_1204\wad_followup_23run_20cpu_bundle.tar.gz` (`219,965 B`)
  - SHA-256: `5682737ff3445f24826c8d277147133be4d8f175c2e149c324771ab52e7e5fc1`
  - `.sha256` 파일: `<Windows 사용자 폴더>\agy\wad_followup_23run_ibb_1204\wad_followup_23run_20cpu_bundle.sha256`
  - 런처 `run_wad_followup_23run_20cpu_ibb.sh` SHA-256: `fb5b01fb4b3c86db8fe7fd6cf5c832d991bc84b82d1c357e3fd661b107cf9481`
- **고정 범위 라벨**: `DEVELOPMENT_DATA_ONLY` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · `TRACK_8B1_EXT`: `EXPLORATORY_POST_STRUCTURAL_HOLD` / `prereg_b1_disposition=STRUCTURAL_HOLD_FINAL`.

## 2. R6 잔여 1건(`R6-01`) 수정 요약 및 직접 검증 항목
1. **`compute_canonical_bot_grip_ids(atoms)` 재산출 대조 (규약 강제)**:
   - 생산기(`settle_nonwoven_cnf_with_deadline`)와 동일한 결정론적 규약(`sorted(atoms, key=lambda a: (float(a[4]), int(a[0])))[:24]` → 오름차순 `atom_id` 정렬, `int` 전용·`bool` 차단)으로 저장 좌표에서 최하단 24개 원자를 직접 재산출.
   - `_load_and_validate_nw_json()`에서 `bot_grip_ids != expected_bg`이면 즉시 거부(`bot_grip_ids_not_lowest_24_z`).
2. **`max_periodic_rel_coord_diff_um(nw_a, nw_b)` 좌표 전용 연속 중복 검사 (심층 방어)**:
   - 연속 최소상 주기 거리 검사에서 `bot_grip_ids` 및 `bonds` 선행 일치 조건을 제거하고 순수 116원자 3D 상대좌표만으로 직접 비교.
   - 따라서 `bot_grip_ids` 변조뿐 아니라 `bonds`(교차 결합) 1건 삭제·변조로 Layer 1 기하 해시를 우회하려는 동일 좌표 복제본도 정확히 `0.0 µm < 1.0e-4 µm`로 즉시 차단.
3. **직접 재현 요청**:
   - **(a) R6-01 원 반례**: `s101` CNF 116원자·결합을 그대로 복사한 `s202`에서 `bot_grip_ids` 1개만 `36 → 24`로 교체 → 신규(`run-all`), 재개(`run-all`), 오프라인(`analyze`) 3경로 모두 `s202` 제외 및 3시드 구간 `null` (`23/23` 및 `25–30 MPa` 게시 차단) 확인.
   - **(b) 심층 방어 반례 1 (교차 결합 변조)**: `s101` 동일 116원자 좌표 + 정상 최하단 24개 `bot_grip_ids` 유지 + 교차 결합 1개 삭제한 `s202` → 3경로 모두 연속 좌표 거리 `0.0 µm`로 차단 확인.
   - **(c) 심층 방어 반례 2 (정상 `s202` 좌표에서 그립 변조)**: 서로 다른 정상 `s202` 좌표에서 최하단 24개 중 1개만 상위 원자로 교체 → `bot_grip_ids_not_lowest_24_z`로 차단 확인.
   - **(d) 양성 대조 및 이전 R4/R5/R6 봉합 회귀**: 정상 3개 독립 시드의 신규 `23/23`·재개 호출 `0`회·오프라인 `23/23` 통과, `R4-01`/`R4-02` 무퇴행 확인.

## 3. 공식 회귀 및 무결성 확인 명령 (모의 엔진·로컬 읽기 전용)
- Git 사본 및 격리 `/tmp` 번들 사본 각각에서:
  - `python3 -m unittest scripts/test_wad_followup_23run_pack.py scripts/test_stage7b_multiseed.py scripts/test_stage8_known_answers.py` → **`42/42 PASS`** (`test_30` 포함; Stage 8 기준답 `10/10` 포함)
  - `python3 scripts/carbon_peel_followup_23run_pack.py --mode check-only` → **`23/23 PASS`, `production_steps_run=0`**
  - `bash -n run_wad_followup_23run_20cpu_ibb.sh` (`rc=0`), 무인자 가드 (`rc=1`), `CRLF=0`, 개인정보/호스트 경로 누출 `0`건.

## 4. 절대 금지 및 산출물 전달 형식
- 현장 제출·실제 LAMMPS 실행·원격 접속·원 저장소 수정·`git push` 금지.
- 최종 산출물을 `<Windows 사용자 폴더>\Documents\Codex\audit_prelaunch_wad_followup_r7_1204\delivery\` 아래 `REVIEW.md`, `EVIDENCE.zip`, `CODEX_WAD_FOLLOWUP_R7_PRELAUNCH_review.zip`으로 정리하고, 첫 줄에 **`DESIGN_GO`** 또는 **`DESIGN_REVISE`** 를 명시해 주세요.
