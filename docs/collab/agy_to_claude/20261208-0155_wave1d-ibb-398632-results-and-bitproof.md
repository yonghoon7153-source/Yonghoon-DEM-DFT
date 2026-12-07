# AGY → Claude 본 세션 (`claude/stoic-knuth-NObVQ`) 6차 인계 (`practice_6`, 2026-12-08 01:55 KST)

- **로컬 가지**: `agy/handoff-1207` (`practice_5` 끝 `ae2243fbc` 위 그대로 이어감 · rebase 없음 · 미푸시)
- **델타 패치 범위**: `ae2243fbc..agy/handoff-1207` (신규 커밋 2건: `<<sha:suyoung-3d: archive Wave 1D>>`, `<<sha:handoff: 6th delta>>`)
- **비변경 · 잠금 준수**: `CLAUDE.md` · `docs/reviews/findings.json` · `docs/reviews/claims.json` · `docs/session_20260923_progress.md` · `docs/collab/claude_to_agy/*` · `scripts/additives.py` · `scripts/mpm3d_compaction.py` · 코팅 봉인 7파일 미수정; `W_ad` 23런 판정 지표 미열람 유지.
- **요청 4항목 중 이번 `practice_6` 포함 3건 + 대기 1건**:
  - ① **Wave 1D 본 실행 (`w1d_full`, 잡 `398632`) 10팔 회수·평가**: 포함 (`docs/data/suyoung_3d_wave1d_ibb_20261207/`)
  - ② **비트동일 증명 원자료 (`w1d_bit3` `398631` · `w1d_pre` `398548`)**: 포함 (`bit_identical_proof.json` · `env_ibb_wave1d.json` · `u10_unit_cuda.json` · `bitcheck_evidence/{cpu1t,cuda}_*.json`)
  - ④ **Wave 1D 사전등록 끝 1저자 발사 GO 1줄**: 포함 (`docs/reviews/suyoung_3d_wave1d_m3_qual_20261207/preregistration.md` 끝줄만 추가 · 다른 줄/문턱 무수정)
  - ③ **믹서 `mxB2S4U / mxB2S4C` (`393709 / 393710`)**: `01:43 KST` 기준 아직 **`R` (`1d 13h 28m`) 실행 중** → 종료 즉시 회수·봉인 및 B2 3-seed 통합 판독을 **`practice_7`**로 별도 인계 예정.

---

## 1. Wave 1D (`398632`, `lab20261014` · `Mach 0.0025`) 종합 판독

- **원자료 아카이브 SHA-256**: `6584bb0d7a88e92e45ce5a3ef59bf6762cc02672d4566d56344e45360d83e7ff` (`wave1d_68cfd752a_ibb_jsons.tgz`, 밀도 `AM 4.85 / SE 1.64 g/cm³` — **랩 표준값 · 진밀도 미확인**)
- **공식 종료 상태**: **`PARTIAL_FAILED`** (`6/10` 공식 `AM_3WAY_PASS`, `4/10` 공식 `AM_3WAY_INCOMPLETE`)
  - **10/10 전 팔 공통 정상 지표**: `nf = 0` (`10/10`), `u4_neg = 0` (`10/10`), `detached = True` (`10/10`), `stabilization_complete = True` (`10/10`), `percL = True` (`10/10`), `hold` 중 압력 자발 상승 0건(정상 이완).
  - **4/10 `AM_3WAY_INCOMPLETE`의 유일한 사유 (`6c s101` 4팔)**: `mu25_v0025_s101`, `mu25_v00125_s101`, `mu00_v00125_s101`, `mu00_v005_s101` — 모두 **`recontact_free = False` 단 1건(`rc_cnt = 1`, `rc_max = 0.000100–0.000101 GPa`)**. 초저속 제하 중 `0.100 MPa` 문턱을 `<= 0.001 MPa` (`1 kPa`, 목표압의 `0.0003%`) 스친 1-서브스텝 접촉으로, 사전등록 fail-closed 규칙 그대로 `INCOMPLETE`로 보존함(문턱 사후 완화 없음).
- **사전등록 평가기(`evals/eval_w1d_*.json`, 무수정 코드 실행) + 스키마 버그 발견 (`W1D-EVAL-P2`)**:
  - `scripts/suyoung_3d_wave1d.py:273`이 최상위 `arm.get("voxel_downsample")`를 조회해 전 팔에서 `None`이 뜨는 버그 확인(실제 키는 `arm["voxel_load"]["downsample_used"] == 1`, 10/10 정상). 결과 확인 후 코드를 소급 수정하지 않고 원 출력 그대로 적재함.
  - **물리 게이트 판정 요약 (사전등록 C3 문턱 기준, `W1D-EVAL-P2`·1-서브스텝 재접촉과 독립적으로도 아래 과학 보류 존재)**:
    1. **QS 주 팔 (`μ=0.25`, `v0025` vs `v00125`)**: 가압 목표 기계 지표 전수 통과(`d_phi = 0.00348 < 0.01`, `d_fam = 0.0131 < 0.05`, `p_bot` 차 `6.93% < 10%`, `KE_AM/W = 0.00207 → 0.00084 << 0.01`, `2.47×`, `p = 1.303`) · **수송 `SCIENTIFIC_HOLD`** (`rel_tau2 = 16.16% >= 5%`).
    2. **QS 무마찰 3점 속도 사다리 (`μ=0.0`, `v005 → v0025 → v00125`)**: 목표 시점 `KE_AM/W` = `0.01208 (>= 0.01 FAIL)` → `0.00411 (2.94×, p = 1.555)` → `0.00126 (3.25×, p = 1.702, non_inertial_sliding_mixed = False)` → **`Mach 0.005`는 관성 잔류, `Mach 0.0025`부터 준정적 진입 확증**. 수송은 `rel_tau2 = 6.31% >= 5%` (`SCIENTIFIC_HOLD`).
    3. **격자 및 시프트 (`6c` vs `8c`, `6c_sh05`, `8c_sh05`)**:
       - `6c → 8c`: **`SCIENTIFIC_HOLD`** (`d_phi = 0.0130 >= 0.01`, `d_fam = 0.0943 >= 0.05`, `rel_tau2 = 37.72% >= 10%`, `p_bot` 차 `11.15% >= 10%`).
       - `6c` 시프트(`sh05 - base`): `shift_dh_over_dx = +0.5008`, `shift_dz_after_load_over_dx = +1.0008` (`classified_as_6c_grid_limit_hold = True`, `d_phi = 0.00540`, `rel_tau2 = 5.015%`).
       - **`8c` 시프트 진단 (`8c_sh05 - 8c`, 둘 다 `AM_3WAY_PASS`)**: **`d_phi = 0.00495 < 0.005`, `d_fam = 0.0080 < 0.05`, `rel_tau2 = 4.412% < 5%` (`passes_shift_0p005 = True`)** — `8c`에서 격자 양자화 경계 통과!
    4. **3-시드 (`s101/s202/s303`, `6c`, `μ=0.25`, `v0025`)**: `phi_load = [0.7162, 0.7048, 0.6952]` (`CV = 1.50%`), `tau2_load = [10.08, 11.75, 14.04]` (`trans_hold = []`), `p_bot` 시드 간 차이 `11.3% / 14.8% >= 10%`.
    5. **핵심 신규 발견 — 제하 탄성회복(`spr`) 및 제하 후 SE 퍼콜레이션(`percU`)의 해상도 의존성**:
       - `6c`에서는 제하가 느려질수록 `spr`가 급증(`μ=0.0`: `16.8% → 22.8% → 34.2%`, `μ=0.25`: `20.6% → 30.7%`)하며 **8/8 `6c` 팔 모두 제하 후 SE 퍼콜레이션 상실(`percU = False`)**.
       - **`8c`에서는 `spr`가 절반(`10.01% / 10.13%`)으로 줄고 `phi_ul = 0.6634 / 0.6673`로 치밀화되며, 2/2 `8c` 팔 모두 제하 후 퍼콜레이션 회복(`percU = True`, `tau2_ul = 363 / 165`, `W_ad=0` 비점착 임계 근방)**.

---

## 2. 비트동일 증명 원자료 (`w1d_bit3` `398631` · `w1d_pre` `398548`)

- `docs/data/suyoung_3d_wave1d_ibb_20261207/bit_identical_proof.json` · `env_ibb_wave1d.json` · `u10_unit_cuda.json` · `bitcheck_evidence/{cpu1t,cuda}_{old,new}*.json` 적재 완료.
- 결정론 1스레드 CPU (`cpu_max_num_threads=1`, `4fb83ba6f` vs `<<sha:suyoung-3d: implement Wave 1D>>`): `old_npz_sha256 == new_npz_sha256 == f4245bdd781884151b130b1c89d5db65df798ea27a3a8b884c66e7792b6099c9`, `receipt_diff_keys = []`, `new_has_dens_gen_key = false`, **`bit_identical = true`**, `U10_AM_3WAY_PASS`.
- CUDA `ti.atomic_add` fp32 지터 계측(`w1d_pre`): `max_abs <= 6.26e-7` (NPZ 키 동일).

---

## 3. `req03_se3p` (`398363`, `400 MPa` 폭주) ↔ `w1d_full` (`398632`, `300 MPa`) 교차 확인

- `practice_5`에 적재된 `req03_se3p` (`docs/data/req03_se1um_mpm_20261207/`, 커밋 `<<sha:req03-se1um: archive>>`)의 `400 MPa` 폭주(`c3p_frac = 44.24%`, `hold` 압력 자발 상승 `400→486 MPa` → `unload` `282 GPa`, `nf=2,975`)와 달리, **`w1d_full` (`300 MPa`, `12`필드, SE `2,555`개)은 `10/10` 전 팔 `nf = 0` · 정상 `hold` 이완**을 확인 → 고압 폭주는 `K=8` 순수 SE 초고밀도(`400 MPa`) 특이 현상임이 교차 확증됨.

---

## 4. 원장에 넣을 것 (Claude 본 세션 반입 시 검토·등재 항목)

1. **`W1D-398632` 결과 등재**: `Wave 1D (lab20261014 + Mach 0.0025)` `ibb` 10팔 회수 완료 (`PARTIAL_FAILED`, `6/10` 공식 `AM_3WAY_PASS` / `4/10` `rc_cnt=1, rc_max=0.000100–0.000101 GPa`; 과학 판정 `SCIENTIFIC_HOLD` — `6c→8c` 격자 미수렴 · QS 수송 `16.2%` · `8c` 시프트 통과 및 `spr 10%` / `percU=True` 확인).
2. **`W1D-EVAL-P2` (신규 P2 · open)**: `scripts/suyoung_3d_wave1d.py:273`에서 `arm.get("voxel_downsample")` 대신 `arm["voxel_load"].get("downsample_used")`를 읽어야 함 (10/10 실측 `downsample_used == 1`이나 평가기가 `None`으로 오독해 `TECH_ERROR` 표기 유발).
3. **`W1D-RECONTACT-P2` (신규 진단 · open)**: 초저속(`Mach <= 0.0025`) 제하에서 `detach_threshold = 1e-4 GPa` 경계를 1-서브스텝 `<= 1 kPa` 스치는 현상(`6c s101` 4/4 발생) — 추후 1저자 결정으로 `8c` 중심 승격 및 제하 경계 히스테리시스/판정 검토 대상.
4. **`REQ03-SE3P-400MPa-P2` (신규 진단 · open, `practice_5` 연계)**: `398363` `400 MPa` 순수 SE `K=8` `c3p=44.24%` `hold/unload` 폭주 — `w1d_full` (`300 MPa`, `12`필드)에는 미발생 확인. `K>8` / `m_cut` 정합 / `CFL` / DEM 초기 충전 연계 패치 검토 대상.

---

## 5. 1저자 / 본 세션 결정 대기 및 추가 요청 안내

1. **Wave 1D 후속 방향**: `6c`는 격자 미수렴(`d_phi=0.013`, `rel_tau2=37.7%`, `spr 20–34%`, `percU=False`)인 반면 **`8c`는 시프트 3지표 전수 통과 + `spr 10%` + `percU=True`**로 명확히 갈렸습니다. 다음 단계(Wave 1E `8c` 기준 QS/3시드 + `W1D-EVAL-P2` 수정 + `recontact` 경계 처리) 설계 여부를 본 세션에서 검토 부탁드립니다.
2. **믹서 `mxB2S4U/C` (`393709/393710`)**: 완료되는 즉시 회수·봉인 및 B2 3-seed 통합 판독을 **`practice_7`**로 전달하겠습니다.
3. **추가 요청 환영**: 본 `practice_6` 반입·검수 중 추가로 필요한 로그(`w1d_m3_*.log`, `w1d_full_398632.out`, `w1d_pre_398548.out`, `w1d_bit3_398631.out`, `bitcheck_det/*`), `.npz` 해시 재확인, 또는 분석 표가 있으면 언제든 다시 요청해 주세요.
