[AGY 독립 리뷰] W1F-V2-1209 — 조건부 GO
요청: docs/reviews/agy_w1f_v2_request_20261209.md
독립성 한정: 본 검토 대상(수영 3D Wave 1F 생산자 `w1f_route_ii_bc_v2` 구현·시험·CPU 검증)은 agy 실무 창(`agy/handoff-1209`)이 작성했고, 본 반박 리뷰는 같은 앱의 다른 창(agy 반박 창 · `Antigravity` 표지 · `Codex verified` 아님 · 원장 표지 `agy`)에서 수행했다.

---

## 0. 결론 및 범위

- **최종 판정**: **조건부 GO** (`새 P1 = 0`, `새 P2 = 4`, `새 P3 = 3`) — `[직접 재현 · 원자료 대조]`
- **승인 범위**:
  1. **생산자 고정 (`GO`)**: `scripts/suyoung_3d_am_benchmark.py` (sha256 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de) 를 Wave 1F 세대 `w1f_route_ii_bc_v2` 생산자 핀으로 잠그고, 다음 구현 단계(`scripts/suyoung_3d_wave1f.py` + 16오프셋 `τ²` 후처리기 + 계층 2 피복·계면 사후 모듈 + ibb 블록 생성기)로 진입하는 것을 **조건부 승인**한다.
  2. **미승인 범위**: GPU 생산 발사(`ibb` RTX 3090 제출)는 본 판정으로 승인되지 않으며, 아래 4개 조건(`W1FV2-P2-01`–`P2-04`)을 `suyoung_3d_wave1f.py` 와 `preregistration.md` v2 에 반영·검증한 뒤 별도 1저자 발사 GO 를 받아야 한다.
- **판정 근거 요약**:
  - `legacy` (vs `66c2349de`) 및 `v1` (vs `afd05b631`) 600걸음 1 스레드 Taichi CPU 비회귀가 영수증 0 차이·`.npz` 바이트 완전 일치로 직접 재현되었고 `[직접 재현]`, `A1_v1` · `B1_v2` · `B2_v2` 소형 침대 27개 핵심 열과 `lid_spikes` 가 오차 0 으로 완전 재현되었다 `[직접 재현]`.
  - 추가 독립 실행한 생산 속도 소형 침대 프로브(`B3_m0025`, `Mach 0.0025`)에서 목표 힘 균형 `0.00%` (`0.30046` vs `0.30047 GPa`), 유지 끝 25% 압력 오차 `7.68% < 15%` (`0.27697` / `0.27682 GPa`), `KE_AM/W_ext = 3.8e-5 << 0.01`, `lid_spikes >= 8 MPa = 0` 을 직접 확인해 생산 속도에서의 물리·수치 건전성을 뒷받침했다 `[직접 재현]`.
  - 보고 숫자나 주장을 뒤집는 `P1` 결함은 없다. 다만 다음 단계 평가기 `suyoung_3d_wave1f.py` 와 `preregistration.md` v2 에서 반드시 닫아야 하는 계약·구현 조건 4건(`W1FV2-P2-01`–`P2-04`)이 직접 재현되었다.
- **4대 조건 (Wave 1F GPU 발사 GO 전 필수)**:
  1. **`W1FV2-P2-01`**: `suyoung_3d_wave1f.py` 는 `suyoung_3d_am_benchmark.py` 의 레거시 `_extract_load_target_height_interval_um` / `_check_arm_grid_internal_consistency` 를 `two_stage_servo` 영수증에 그대로 호출하지 말고(100% 거짓 `load_target_height_conflict`), 목표 도달 높이와 유지 끝 높이를 분리 검증한다.
  2. **`W1FV2-P2-02`**: GPU 발사 전 `preregistration.md` v2 및 `suyoung_3d_wave1f.py` 에 (a) 관문 `|ΔΦ|` 대상 열(`phi_deformed_j_load` vs `phi_at_target`, 보조 열 병기), (b) 관문 `|Δf_AM|` 대상 열(`f_am_top_at_target` vs `f_am_top_hold_end`), (c) `< 15%` 목표 압력 대역(`at_target` 및 `hold_last25` 상·하판)과 `< 10%` 짝 압력 동등성 분모(`target_gpa` 고정)를 1:1 잠근다.
  3. **`W1FV2-P2-03`**: `suyoung_3d_wave1f.py` 에서 `lid_servo_kp == 0.5` · `lid_slow_trigger_frac == 0.75` · `lid_slow_factor == 0.25` · `floor_bc == "k_floor"` · `lid_bc == "linear"` · `lid_ramp_cells is None` 을 엄격 핀하고, `w_ext_load > 0` 및 `W_ext(hold_servo) / W_ext(load)` · `hold_servo_max_abs_v_over_vslow` 를 진단 QC 로 기록한다.
  4. **`W1FV2-P2-04`**: `suyoung_3d_wave1f.py` 의 Q2 사후 `lid_spikes` 진단에서 `Stage 1` · `Stage 2 (래치 과도 구간)` · `Stage 2 (정상 구간)` 을 분리 보고하고, `preregistration.md` v2 L72/L232(`Mach 0.0075` 실무 검증 + `Mach 0.0025` 반박 보강 · `M6` 사후 진단 위치)를 정합화한다.

---

## 1. 리뷰 핀 및 대상 파일 검증

- **바탕 핀**: `claude/sdcp-dem-manuscript-si-pqwtv8` 의 `afd05b6315a028ad68cbb7a9ecd34b26ff18227c` + `AGY_HANDOFF-1209_practice_03.zip` 26 패치(크기 `923,099 B`, sha256 062f0b51d08545323397408cc0922e3c30895194de31f6aa3aa93c5615380873, `SHA256SUMS.txt` 77/77 일치, `PATCH_IDS.txt` 전·후 stable patch-id 26/26 일치, 파일 사본 49/49 바이트 일치) `[직접 재현 · 원자료 대조]`.
- **리뷰 가지 · 끝 커밋**: `agy/review-w1f_v2-1209` (리뷰 핀 = 26 패치 적용 끝, `W1F-V2-1209` 구현 3커밋 포함).
- **대상 파일 해시 · 위생 대조** (`verify_w1f_v2.py` §1 `[직접 재현 · 원자료 대조]`):

| 파일 | 크기 (B) | SHA-256 | CR | 백틱 64-hex | 무변경/정합 |
|---|---:|---|---:|---:|---|
| `scripts/suyoung_3d_am_benchmark.py` | 275,790 | 76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de | 0 | 0 | 요청서·prereg v2 §1-3 일치 |
| `scripts/suyoung_3d_stage4_dev.py` | 90,037 | 3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22 | 0 | 0 | `afd05b631` 대비 무변경 |
| `scripts/additives.py` | 104,659 | e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a | 0 | 0 | `afd05b631` 대비 무변경 |
| `scripts/test_suyoung_3d_lid_servo_v2.py` | 10,918 | 43a498271a9bf0f5e70e80de198a69c63a3aba61d3ff9234fb666a372b2cf6e9 | 0 | 0 | 시험 먼저(구현 전 5/6 오류 → 6/6 OK) |
| `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_v2_lid_servo_cpu_check_20261209.json` | 6,901 | c8d107b0d434eda3b67deba248909d732eff7fda18c37ee1ca09ebd99200e09f | 0 | 0 | 전 항목 재현 일치 |
| `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` | 36,183 | e56dd6d735efeac3da6b6c23cc61e17b89595672ca70d6f531483884f98698b8 | 0 | 0 | §1-3 해시 일치 (`P2-02/04` 보강 필요) |

- 추가 무변경 확인 (`git diff afd05b631..HEAD`): `scripts/mpm3d_compaction.py`, `scripts/suyoung_3d_wave1e.py` 변경 0줄 `[직접 재현]`.
- 시험 먼저 이력 검증: 구현 직전 커밋에서 `test_suyoung_3d_lid_servo_v2.py` 실행 시 `FAILED (errors=5)` (6건 중 `test_v2_06` 1건만 통과, 나머지 5건 오류), 구현 뒤 `6/6 OK` + `test_suyoung_3d_lid_ramp.py` `9/9 OK` + `test_suyoung_3d_bc_fix.py` `6/6 OK` (`4 skipped`, 경고 0) 직접 확인 `[직접 재현]`.

---

## 2. 독립 숫자 교차검증 표

`TI_CPU_MAX_NUM_THREADS=1` (Taichi 1.7.3 CPU) 및 순수-NumPy 독립 재계산 결과와 `w1f_v2_lid_servo_cpu_check_20261209.json` 의 비교 (`taichi_cpu_repro_summary.txt` · `verify_w1f_v2_output.txt` `[직접 재현 · 원자료 대조]`):

| 칸 | 실무 값 | 네 값 (독립 재현) | 차이 | 허용폭 | 판정 | 근거 표지 |
|---|---|---|---:|---:|---|---|
| 600걸음 `legacy` vs `66c2349de` | `diffs=[]`, `npz_same=True` | `diffs=[]`, `npz_same=True` (sha256 f11accbf...) | 0 B | 0 B | 일치 | 직접 재현 |
| 600걸음 `v1` vs `afd05b631` | `diffs=[]`, `npz_same=True` | `diffs=[]`, `npz_same=True` (sha256 6b32dc91...) | 0 B | 0 B | 일치 | 직접 재현 |
| `A1_v1_m015` 27개 핵심 열 | `steps=4400/660`, `FB=0.048`, `ke_am/w=0.026032` | 27/27 열 완전 일치 (`mismatches=0`) | 0 | 0 | 일치 | 직접 재현 |
| `A1_v1_m015` `lid_spikes` (`>=12 MPa`) | `max=14.19`, `n=4 [0,0,4,0]`, `any_b=0.015625` | `max=14.19`, `n=4 [0,0,4,0]`, `any_b=0.015625` | 0 | `1e-6` | 일치 | 직접 재현 |
| `B1_v2_m015` 27개 핵심 열 | `steps=5940(4080+1860)/660`, `FB=0.0037`, `hold_err=0.13095`, `ke_am/w=0.001376` | 27/27 열 완전 일치 (`mismatches=0`) | 0 | 0 | 일치 | 직접 재현 |
| `B1_v2_m015` `.npz` 9키 & 바닥 여유 | 9/9 일치, `min_z_rel_floor_dx=0.1915` | 9/9 일치, `min_z_rel_floor_dx=0.19150`, `analyze_saved_state_npz` `eps=0.42154` 일치 | 0 | `1e-6` | 일치 | 직접 재현 |
| `B1_v2_m015` `lid_spikes` (`>=12 MPa`) | `max=20.51`, `n=10 [0,0,9,1]`, `any_b=0.000118` | `max=20.51`, `n=10 [0,0,9,1]` (`S1=4, S2=6`), `any_b=0.000118` | 0 | `1e-6` | 수치 일치 (해석 보정 `P2-04`) | 직접 재현 |
| `B2_v2_m0075` 27개 핵심 열 | `steps=12920(7960+4960)/660`, `FB=0.0012`, `hold_err=0.10406`, `ke_am/w=0.000401` | 27/27 열 완전 일치 (`mismatches=0`) | 0 | 0 | 일치 | 직접 재현 |
| `B2_v2_m0075` `.npz` 9키 & 바닥 여유 | 9/9 일치, `min_z_rel_floor_dx=0.20175` | 9/9 일치, `min_z_rel_floor_dx=0.20175`, `analyze_saved_state_npz` `eps=0.42077` 일치 | 0 | `1e-6` | 일치 | 직접 재현 |
| `B2_v2_m0075` `lid_spikes` (`>=12 MPa`) | `max=21.39`, `n=7 [0,7,0,0]`, `any_b=0.000244` | `max=21.39`, `n=7 [0,7,0,0]` (`S1=0, S2=7`), `any_b=0.000244` | 0 | `1e-6` | 수치 일치 (해석 보정 `P2-04`) | 직접 재현 |
| QS 짝 `B1/B2` `v_wall` · `v_slow` 비 | `0.5` / `0.5` | `0.5000000000` / `0.5000000000` | `0` | `[0.49, 0.51]` | 일치 | 직접 재현 |
| QS 짝 `B1/B2` `t_hold_phys` 상대차 | `0.0` | `0.0000000000` (`0.875666` vs `0.875666`) | `0` | `<= 0.005` | 일치 | 직접 재현 |
| QS 짝 `B1/B2` `|ΔΦ_def_load|` | `0.00519` | `0.00519` (참고 `|Δphi_at_target| = 0.00606`, 격차 `0.00087`) | `0` | `< 0.01` | 수치 일치 (`P2-02` 열 잠금 필요) | 직접 재현 |
| QS 짝 `B1/B2` `rel_p_top_hold_last25` | `0.03091` (`/B1` 기준) | `/B1 = 0.030914`, `/target_0.30 = 0.026867` | `0` (`/B1`) / `0.00405` (`/target`) | `< 0.10` | 분모 기준 차이 (`P2-02`) | 직접 재현 |
| 독립 추가 프로브 `B3_m0025` (`Mach 0.0025`) | 미실행 (등록 L72/L232 기재) | `FB=0.0000`, `hold_err=0.07675`, `ke_am/w=3.8e-5`, `max_dpt=7.43 MPa`, `ge8=ge12=0` | — | `< 0.15`, `< 0.01` | 통과 (`P2-04` 문서 정합) | 직접 재현 |
| Wave 1E 본 런 8팔 `0.225 GPa` 통과 기준 2단 걸음 추정 | 미기재 | 8팔 전체 `1.071×–1.257×`, 팔 ② 추정 `317,620 <= 480,000` | — | `<= 480,000` | 여유 있음 (34% 여유) | 원자료 대조 |

---

## 3. 새 P1 · P2 · P3

### 새 P1 (0건)
- 없음. 보고 숫자·결론·생산자 `76d0cf3a...` 물리 타당성을 뒤집는 결함은 발견되지 않았다.

### 새 P2 (4건 — Wave 1F GPU 발사 GO 전 `suyoung_3d_wave1f.py` 및 `preregistration.md` v2 에서 해소 필수)

#### `W1FV2-P2-01` — 내장 `_extract_load_target_height_interval_um` / `_check_arm_grid_internal_consistency` 가 모든 `two_stage_servo` 영수증에서 `load_target_height_conflict` 로 100% 실패 (`z_lid_load_target_um` 명칭 함정)
- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**: `scripts/suyoung_3d_am_benchmark.py` L4921 은 `trace[phase=="load_target"].z_lid_um` 에 **목표 도달 시점**(`z_at_target`) 높이를 기록하는 반면, L4985 에서 `z_after_load = z_lid` 로 갱신한 뒤 L5220–5221 에서 `z_after_load_box` 와 `z_lid_load_target_um` 을 **유지 끝**(`z_after_load`) 높이로 기록한다. 반면 L1566–1670 `_extract_load_target_height_interval_um` 은 이 셋이 반올림 오차(`±5e-5 µm`) 안에서 교집합을 갖는다고 가정한다.
- **반례**: 실제 재현된 `B1_v2` · `B2_v2` · `B3_m0025` · `B_negwork` 4건 전부에서 `|z_lid_load_target_um - trace[load_target].z_lid_um|` 이 `0.000262–0.014483 µm` (`5×–290×` 반올림 허용폭 초과) 로 벌어져 4/4 모두 `TECH_ERROR` 성격의 `load_target_height_conflict` 를 낸다.
- **재현 명령**: `python3 docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2.py` (출력 §6 `P2_01_HEIGHT_CONFLICT`) 및 `taichi_cpu_repro_summary.txt` §4.
- **기대값 vs 실제값**:
  - 기대값: 유효한 `two_stage_servo` 영수증의 높이 교차검증 통과 (`reasons = []`).
  - 실제값: `B1_v2` `trace=[1.664950,1.665050]` vs `top=[1.661698,1.661698]` → `h=(None, None)`, `load_target_height_conflict` (`B2_v2`, `B3_m0025` 동일).
- **조치 조건 (생산자 무변경 해소 가능)**: 생산자 `76d0cf3a...` 는 목표 도달 증인(`[trace[load_target], z_at_target_box]`, 오차 `<= 2.8e-5 µm`)과 유지 끝 증인(`[trace[hold_servo][-1], z_after_load_box, z_lid_load_target_um, npz.z_after_load, vox_grid[2]]`, 오차 `<= 3.8e-5 µm`)을 모두 빠짐없이 출력하므로 생산자를 다시 고칠 필요는 없다. 대신 새 평가기 `scripts/suyoung_3d_wave1f.py` 는 `bm._extract_load_target_height_interval_um` / `bm._check_arm_grid_internal_consistency` 를 직접 호출하지 말고 **두 시점의 높이 구간을 분리 검증**하며, `z_lid_load_target_um` 이 유지 끝 높이임을 코드·문서에 명시하고 회귀 시험을 둔다.

#### `W1FV2-P2-02` — `preregistration.md` v2 에 `two_stage_servo` 관문 관측량 시점(`Φ` · `f_AM`) 및 짝 압력 동등성 분모 미잠금
- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**: 고정 높이(`constant_v_fixed_hold`)에서는 목표 도달과 유지 끝의 뚜껑 높이가 같아 `phi_at_target` 이 유일한 기하 고체분율이었으나, `two_stage_servo` 에서는 유지 중 뚜껑이 이동해 `phi_at_target` (목표 도달 기하), `phi_deformed_j_load` (유지 끝 변형), `phi_geom_hold_end` (미기록) 가 달라진다. `w1f_v2_lid_servo_cpu_check_20261209.json` 은 `d_phi_def_load = 0.00519` 를 보고했으나, 옛 Wave 1C/1D/1E 평가기는 모두 `phi_at_target` 을 썼고 `preregistration.md` v2 §3-1 은 둘 중 어느 열을 잠그는지 적지 않았다. 또한 실무 JSON `rel_p_top_hold_last25 = 0.03091` 은 `B1` 압력으로 나눈 값(`|0.26878 - 0.26072| / 0.26072`)인 반면 Wave 1E `_check_pair_achieved_pressure_parity` 는 `target_gpa` 로 나눈 값(`0.02687`)을 사용한다.
- **반례**: `B1_v2` vs `B2_v2` 에서 `|Δphi_at_target| = 0.00606` vs `|Δphi_deformed_j_load| = 0.00519` — 두 정의의 격차 `0.00087` 은 이동 관문 문턱(`|ΔΦ| < 0.005`)의 **`17.4%`** 에 해당해 결과 뒤 열 선택 여지를 남긴다. `f_am_top` 도 `B2_v2` 에서 목표 도달 `0.3733` vs 유지 끝 `0.3798` (`0.0065` 차) 로 갈린다.
- **재현 명령**: `python3 docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2.py` (§5 `QS_PAIR d_phi_def_load`, `rel_p_hold_last25`).
- **기대값 vs 실제값**:
  - 기대값: 결과 전 등록 §3-1 에 정확한 영수증 키명과 분모 식이 1:1 고정.
  - 실제값: `Φ` · `f_AM` 키명 미지정, 짝 압력 동등성 분모(`/B1 = 0.03091` vs `/target_gpa = 0.02687`) 및 `< 15%` 대상(`at_target` vs `hold_last25` 상·하판) 미명시.
- **조치 조건**: GPU 발사 전 `preregistration.md` v2 §3-1 및 `suyoung_3d_wave1f.py` 에 (1) 주 관문 `Φ` 열(`phi_deformed_j_load` 권장 — `voxel_load`/`τ²_geom16` 과 유지 끝 시점 일치; `phi_at_target` 보조 병기), (2) 주 관문 `f_AM` 열(`f_am_top_at_target` vs `f_am_top_hold_end`), (3) 목표 압력 `< 15%` 를 `at_target` 및 `hold_last25` (`p_top` · `p_bot`) 양쪽에 적용하고 짝 동등성 `< 10%` 분모를 `target_gpa` 로 고정한다.

#### `W1FV2-P2-03` — `ke_am_over_wext_target` 의 시점 혼재(`ke_target / (W_load + W_hold)`) 및 고이득 `kp <= 5.0` 허용 범위의 나이퀴스트 한계진동
- **근거**: `[직접 재현]`
- **원인**: L4918–4919 에서 `ke_am_target` · `ke_se_target` 는 **목표 도달 시점**에 포착되지만, L4971 에서 `w_ext_load += p_top_hold * box_area * (z_before_h - z_lid)` 로 **유지 구간의 부호 있는 일**이 합산된 뒤 L5295–5296 에서 `ke_am_target / max(w_ext_load, 1e-12)` 를 계산한다. 정격 `kp = 0.5` (`B1_v2` / `B2_v2` / `B3_m0025`) 에서는 유지 일 몫이 `+0.62% / +0.25% / +0.06%` 로 미미하고 상승 복원 프레임은 첫 1프레임뿐이며(`v_servo/vs = +0.0038 / +0.0025 / +0.0008`), 이산 루프 이득 `G_prod ≈ 0.00105 << 2` 로 깊게 안정하다. 그러나 경계 조건에서는 두 가지 왜곡이 발생한다:
  1. **음의 유지 일 반례 (해석)**: `target_gpa = 0.30` 에 20% 초과압(`0.36 GPa`)이 걸리면 `v_servo = +0.002283 > 0` (위로 복원), `ΔW_hold = -0.000660 < 0` 이 되어 `w_load = 0.0060`, `ke = 5.8e-5` 일 때 `ke / w_load = 0.009667 (< 0.01)` 인 정상 상태가 `ke / (w_load + ΔW_hold) = 0.010861 (>= 0.01)` 로 관문 판정이 뒤집히며, `w_load + ΔW_hold <= 0` 극단에서는 `max(..., 1e-12)` 로 `5.8e7` 폭주한다.
  2. **고이득 `kp` 한계진동 반례 (Taichi CPU 직접 재현)**: `validate_lid_control` 이 허용하는 `kp = 2.0` (`<= 5.0`) 로 `Mach = 0.04`, `target_gpa = 0.05` (`B_negwork`, `G ≈ 3.23 > 2`) 를 돌리면 1프레임 지연 P-제어가 2프레임 주기 나이퀴스트 한계진동(`v_servo/vs = -1.000 ↔ +0.766`, `p_top = 0.069 ↔ 0.021 GPa`, 상승 프레임 `15/33`)에 빠지며, 가압-복원 이력 루프가 `+9.53%` 의 허위 유지 일을 `w_ext_load` 에 주입해 `ke_am_over_wext_target` 를 실제 `0.00872` 에서 `0.00796` 으로 인위적으로 낮춘다.
- **재현 명령**: `python3 docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2.py` (§6 `P2_03_*`) 및 `taichi_cpu_repro_summary.txt` §4–§5.
- **기대값 vs 실제값**:
  - 기대값: `KE/W_ext` 는 동일 시점 에너지를 쓰며, 허용된 `kp` 대역은 진동하지 않음.
  - 실제값: 목표 도달 `KE` 를 유지 끝 `w_ext_load` 로 나누며 `kp = 2.0` 에서 `+9.53%` 이력 일 주입 및 `0.069 ↔ 0.021 GPa` 한계진동 발생.
- **조치 조건**: 생산자 `76d0cf3a...` 를 정격 `kp = 0.5`, `Mach 0.0025 / 0.00125`, `target_gpa = 0.30` 으로 고정하면 유지 일 몫 `<= 0.06%`, `G ≈ 0.001 << 2` 로 실질 영향이 `0` 이다. 따라서 `suyoung_3d_wave1f.py` 에서 `lid_servo_kp == 0.5`, `lid_slow_trigger_frac == 0.75`, `lid_slow_factor == 0.25` 를 엄격 핀하고, `w_ext_load > 0` 검증과 함께 `hold_servo` 구간 일 추정 비율 및 `hold_servo_max_abs_v_over_vslow` 를 진단 QC 로 보고한다.

#### `W1FV2-P2-04` — `lid_spikes` 원인 오인(격자면 통과 vs Stage 1→2 래치 4× 급감속 반동) 및 `preregistration.md` v2 L72/L232 미정합
- **근거**: `[직접 재현 · 원자료 대조]`
- **원인**: 요청서 Q3 및 `practice_03` 쪽지는 `B1_v2` (`ge_12mpa n=10 [0,0,9,1]`, `max 20.51 MPa`) · `B2_v2` (`ge_12mpa n=7 [0,7,0,0]`, `max 21.39 MPa`) 를 *"가압 중 격자면 통과 스파이크가 남아 있음"* 으로 기술했다. 그러나 직접 재현한 전체 가압 trace 를 단계별로 해부한 결과:
  - `B2_v2` (`Mach 0.0075`): **Stage 1 (`step <= 7960`) 의 `>= 12 MPa` 스파이크는 `0` 건**이며, `7/7` 전부가 래치(`step 7960`, `p_top = 0.22549 GPa`) 1프레임 뒤 발생한 **즉각 4× 감속 제하 충격(`step 7980`: `-85.00 MPa` 급락 → `0.11404 GPa`)** 직후 7연속 반동 프레임(`step 8100–8220`, `+14.50..+21.39 MPa`)에서 발생했다. 이 7프레임 동안 `v_slow` 이동량이 `0.036 dx` 에 불과해 7건 전부가 우연히 같은 ¼ 칸(`0.354–0.390 dx`, `[0,7,0,0]`)에 몰려 거짓 `any_q_bonf = 0.000244 < 0.01` 을 유발했다.
  - `B1_v2` (`Mach 0.015`): `10` 건 중 `4` 건은 Stage 1 (`A1_v1` 과 비트 동일 `step 2860–2920`), 나머지 `6` 건(`max 20.51 MPa`)은 래치(`step 4080`) 직후 **`-123.14 MPa` 급락**에 이은 반동 버스트(`step 4140–4420`)다.
  - `B3_m0025` (`Mach 0.0025`, 본 리뷰 추가 직접 재현): Stage 1 `>= 4 MPa` 스파이크 `0` 건, 래치(`step 25040`) 직후 급락 `-35.00 MPa`, 최대 반동 `+7.43 MPa` (`ge_8mpa = 0`, `ge_12mpa = 0`, `ge_4mpa = 6 [0,0,0,6]` 전부 래치 반동 6연속 프레임).
  - 추가로 `preregistration.md` v2 L72 및 L232 는 소형 침대 검증 조건을 `Mach 0.015 및 Mach 0.0025` 와 `M1/M4/M6` 으로 적었으나 실무 JSON 은 `Mach 0.015 / 0.0075` 만 실행하고 `M6` (위상 벡터 `R` · 순열 `p`) 는 생략했다.
- **재현 명령**: `taichi_cpu_repro_summary.txt` §2–§3 (`B1_v2`, `B2_v2`, `B3_m0025` 단계별 분할 및 래치 급락 기록).
- **기대값 vs 실제값**:
  - 기대값: `any_q_bonf` 진단이 격자면 위상 잠금(`W1EH-P102`)만 포착하고, 등록 문서의 검증 속도·지표 기록이 실제 증거와 일치.
  - 실제값: 전체 `load` trace 에 그대로 `any_q_bonf` 를 적용하면 Stage 1→2 래치 반동 버스트가 거짓 격자면 위상 잠금으로 잡히며(`B3_m0025` 에서도 `ge_4mpa` `any_q_bonf = 0.000977`), 등록 L72/L232 와 실무 JSON 속도가 어긋남.
- **조치 조건**: `suyoung_3d_wave1f.py` 의 Q2 사후 진단은 `Stage 1` · `Stage 2 (래치 뒤 과도 창)` · `Stage 2 (정상)` 을 분리 집계하고 `M6` (`R`, 순열 `p`) 를 함께 출력하며, `preregistration.md` v2 L72/L232 에 `Mach 0.015 / 0.0075` (실무) + `Mach 0.0025` (본 리뷰 보강) 실측 사실을 정합 기재한다.

### 새 P3 (3건 — 알려진 한계, 생산자 재수정 불필요)

- **`W1FV2-P3-01` (CLI `parse_grid_origin_shift_dx` `try` 블록 바깥 위치 및 `validate_bc_modes` 격자 미전달 하위호환)** `[직접 재현]`: `scripts/suyoung_3d_am_benchmark.py` L5476 `parse_grid_origin_shift_dx` 가 L5477 `try ... except ValueError` 바깥에 있어 `--grid-origin-shift 0 0 -2` 입력 시 `rc = 2` 가 아닌 미포착 traceback `rc = 1` 로 종료한다(`verify_w1f_v2_output.txt` §3 `P3_01_sz_m2_outside_try`). 또한 `validate_bc_modes("k_floor", "linear", (0,0,-1))` 를 `cells_per_d_se`/`lx_um`/`z_floor_base_cells` 없이 직접 호출하면 하위호환으로 통과한다(단 CLI `RUN_3WAY` 와 `run_am_3way_benchmark` 는 모두 인자를 전달해 차단함).
- **`W1FV2-P3-02` (`legacy + two_stage_servo` 및 `lid_ramp_cells + two_stage_servo` 혼합 조합 미차단)** `[직접 재현]`: `validate_lid_control` 이 `floor_bc="legacy"` 또는 `lid_ramp_cells is not None` 과의 혼합을 막지 않아 `legacy + two_stage_servo` 에서 `.npz` 에 `floor_plane_k=-1`, `floor_plane_box=NaN` 이 기록되고 `R2S + two_stage_servo` 에서 11개 BC 키가 생성된다(`verify_w1f_v2_output.txt` §4 `P3_02_*`). `suyoung_3d_wave1f.py` 가 정확한 `k_floor + linear + lid_ramp_cells=None + two_stage_servo` 조합만 허용하도록 핀하면 안전하다.
- **`W1FV2-P3-03` (가압 루프 바닥 클램프 시 `w_ext_load` 명목 변위 사용 & 소형 침대 비관통으로 `τ²` 미검증)** `[원자료 대조 · 직접 재현]`: 가압 루프 L4871 `w_ext_load += pt_fr * box_area * (v_cur * dt * sub_n)` 은 유지 루프 L4971(`z_before_h - z_lid`)과 달리 바닥 클램프(`z_floor_box + 3*dx`) 포화 시 실제 변위 대신 명목 변위를 더한다(정상 가압에서는 도달하지 않음). 또한 소형 4-AM 침대(`A1_v1`/`B1_v2`/`B2_v2`/`B3_m0025`)는 전부 `se_percolating = False` (`tau2_bulk_fv = null`) 이므로, `two_stage_servo` 뒤 16오프셋 `τ²` 수송 거동은 생산 크기(`20×20×18 µm`)에서 `[미확인]` 으로 남긴다.

---

## 4. 요청서 질문 Q1–Q6 개별 답변

1. **Q1 (`W1E-RII-P2-01` · `W1F-LRP-P2-02` 사전 거부)** — **통과 (소폭 한계 `P3-01`)** `[직접 재현]`:
   - `compute_z_floor_base_cells` 는 `prepare_shifted_3way_initial_state` (L3424–3450) 와 정확히 일치하며 `4c/6c/8c/10c/12c` (`20 µm` · `2.5 µm`) 모두 `(2, 3, 4, 5, 6)` 을 반환한다.
   - `validate_bc_modes("k_floor", "linear", (0,0,-1), cells_per_d_se=4, lx_um=20.0)` 와 `run_am_3way_benchmark` (독성 mock `taichi` 주입 확인) 모두 `import taichi` · 패킹 진입 전 `ValueError("k_floor=1 < 2 ...")` 를 내며, CLI `RUN_3WAY` 도 `4c · sz=-1`, 잘못된 `--lid-control`, `constant_v_fixed_hold` 의 비기본 서보 인자, 범위 밖 `kp/trig/fac` 전부 `rc = 2` 로 차단한다(`verify_w1f_v2_output.txt` §3). 범위 밖 `sz = -2` 만 `P3-01` (`rc = 1`).
2. **Q2 (`W1E-RII-P2-02` · `W1F-LRP-P2-02` `.npz` 1:1 정합 & 비회귀)** — **통과** `[직접 재현]`:
   - `TI_CPU_MAX_NUM_THREADS=1` 600걸음 Taichi CPU 재현에서 `legacy` vs `66c2349de` (`receipt_diffs=[]`, `.npz` sha256 f11accbf... 바이트 완전 일치) 및 `v1` vs `afd05b631` (`receipt_diffs=[]`, `.npz` sha256 6b32dc91... 바이트 완전 일치) 가 100% 확인되었다(`taichi_cpu_repro_summary.txt` §1).
   - `w1f_route_ii_bc_v2` (`B1_v2`, `B2_v2`, `B3_m0025` 및 순수-NumPy 라운드트립) 에서 영수증과 `.npz` 가 9개 BC 키(`bc_fix_generation`, `floor_bc`, `lid_bc`, `floor_plane_k`, `floor_plane_box`, `lid_control`, `lid_slow_trigger_frac`, `lid_slow_factor`, `lid_servo_kp`) 및 `z_after_load` 를 1:1 일치시키며, `legacy` (0키) · `v1 (a)` (4키) · `v1 (a')` (6키) 는 무변경 유지된다. `analyze_saved_state_npz(..., state="load")` 역시 `voxel_load` 와 정확히 일치한다.
3. **Q3 (뚜껑 `(b)` 물리/수치 건전성 & `lid_spikes` 해석)** — **물리/수치 통과, `lid_spikes` 해석 보정 필요 (`P2-04`)** `[직접 재현 · 원자료 대조]`:
   - Stage 1→2 단방향 래치(`por_fr <= por0 - 0.05` ∧ `pt_fr >= 0.75 * target_gpa` → `v_slow = 0.25 * v_wall`), Stage 3 비례 서보(`v_servo = clip(-kp * err * v_slow, -v_slow, +v_slow)`, `z_lid ∈ [z_floor_box + 3 dx, z_lid_init]`), 유지 끝 `z_after_load = z_lid` 기준 `phi_deformed_j_load` · `vox_load` · `.npz` 산출이 등록 v2 §1-2 와 정확히 일치한다.
   - `A1_v1 → B1_v2 → B2_v2 → B3_m0025` (`Mach 0.015 → 0.0075 → 0.0025`) 로 갈수록 목표 힘 균형(`4.80% → 0.37% → 0.12% → 0.00%`), `KE_AM/W_ext` (`0.0260 → 0.00138 → 0.00040 → 0.000038`), 유지 끝 25% 압력 오차(`13.10% → 10.41% → 7.68% < 15%`), 상·하판 유지 압력 일치(`0.2607/0.2634 → 0.2688/0.2688 → 0.2770/0.2768 GPa`)가 단조롭게 개선된다.
   - 단, `B1_v2 [0,0,9,1]` · `B2_v2 [0,7,0,0]` 의 `lid_spikes` 는 격자면 통과 스파이크가 아니라 **Stage 1→2 즉각 4× 감속 래치의 탄성 제하 충격(`-123 / -85 MPa`) 뒤 음향 반동 버스트**임이 직접 확인되었고, 생산 속도 `Mach 0.0025` (`B3_m0025`) 에서는 `max_dpt = 7.43 MPa` (`ge_8mpa = ge_12mpa = 0`) 로 감쇠한다(`W1FV2-P2-04`).
   - Wave 1E 본 런 8팔의 실제 `0.225 GPa` 통과 시점 기준 2단 속도 가압 걸음 배수는 `1.071×–1.257×` 이며, 가장 긴 팔 ② (`Mach 0.00125`) 추정치 `317,620` 걸음은 등록 `--max-load-steps 480000` 안쪽(약 34% 여유)이다 `[원자료 대조]`.
4. **Q4 (`EVAL_W1F_QS` 시계/속도비 보존)** — **통과 (`P2-02` 열 잠금 조건)** `[직접 재현]`:
   - `B1_v2` vs `B2_v2` 에서 `v_wall` 비 `0.500000`, `v_slow` 비 `0.500000`, `t_hold_phys` 상대차 `0.000000 (<= 0.5%)`, `|ΔΦ_def_load| = 0.00519 < 0.01`, `|Δphi_at_target| = 0.00606 < 0.01` 이 모두 독립 재현되었다. 생산 8c (`20 µm`, `Mach 0.0025` vs `0.00125`) 에서도 `t_hold_phys = 0.109458` (`hold_steps_eff = 660`) 이 동일하고 `v_wall` · `v_slow` 비가 정확히 `0.500000` 이다.
5. **Q5 (잠재 결함 탐색 — `z_after_load` 갱신 혼동 & `w_ext_load` 음의 일)** — **실제 결함 3건 포착 (`P2-01` · `P2-02` · `P2-03`)** `[직접 재현]`:
   - (a) `z_after_load` 갱신은 실제로 `suyoung_3d_am_benchmark.py` 내장 `_extract_load_target_height_interval_um` 을 100% `load_target_height_conflict` 로 깨뜨리며(`P2-01`), `phi_at_target` vs `phi_deformed_j_load` 사이 `0.00087` 격차를 만든다(`P2-02`).
   - (b) `w_ext_load` 부호 있는 유지 일 합산은 정격 `kp = 0.5` 에서 `+0.06%–+0.62%` 로 무해하나, 초과압 복원(음의 일) 해석 반례에서 `ke/w` 판정을 뒤집거나 `1e-12` 클램프 폭주를 일으키고, 허용 대역 안의 `kp = 2.0` 실실행 반례(`B_negwork`)에서 2프레임 주기 한계진동과 `+9.53%` 허위 이력 일을 유발한다(`P2-03`).
6. **Q6 (최종 판정)** — **조건부 GO** `[직접 재현 · 원자료 대조]`:
   - 생산자 `w1f_route_ii_bc_v2` (`76d0cf3a...`) 잠금 및 다음 단계(`suyoung_3d_wave1f.py` + 16오프셋 + 계층 2 피복·계면 + ibb 블록 구현) 진입 승인. GPU 발사 GO 전 4개 조건(`W1FV2-P2-01`–`P2-04`) 해소 및 `suyoung_3d_wave1f.py` 독립 반박 리뷰 필수.

---

## 5. 앞 회차 닫힌 항목 · 닫지 않은 것

| 항목 ID | 앞 회차 출처 | 이번 판정 | 근거 |
|---|---|---|---|
| `W1E-RII-P2-01` | `W1E-RII-1209` | **닫힘** | `4c · sz=-1` (`k_floor=1 < 2`) `import taichi` 전 `ValueError` / CLI `rc = 2` 차단 `[직접 재현]` |
| `W1E-RII-P2-02` | `W1E-RII-1209` | **닫힘** | `w1f_route_ii_bc_v2` 영수증↔`.npz` 9개 BC 키(`floor_plane_box` 포함) 1:1 정합, `legacy`/`v1` 바이트 무변경 `[직접 재현]` |
| `W1F-LRP-P2-02` | `W1F-LRP-1209` | **닫힘** | `W1E-RII-P2-01/02` 코드 구현 및 시험 먼저(5/6 오류 → 6/6 OK) 완료 `[직접 재현]` |
| `W1E-RII-P2-03` · `W1F-LRP-P2-03` | `W1E-RII-1209` · `W1F-LRP-1209` | **비준 흡수(부분)** | 1저자 `W1F-Q1=(A)` 뚜껑 `(b)` 채택 완료; `M6` 및 Stage 1/2 분리 사후 진단은 `suyoung_3d_wave1f.py` 몫(`W1FV2-P2-04`) |
| `W1EH-P102` | `W1E-HOLD-1208` | **열림 (보고 전용)** | 등록 v2 §4-1 그대로 사후 진단 표지 유지; 생산 속도 `Mach 0.0025` 소형 침대에서는 `ge_8mpa = 0` 확인 `[직접 재현]` |
| `W1ES0-P201` · `W1ES0-P301` · `W1F-LRP-P2-01` | `W1E-S0-1209` · `W1F-LRP-1209` | **열림 (다음 단계)** | 새 Wave 1F 평가기(`scripts/suyoung_3d_wave1f.py`) 및 계층 2 사후 모듈 구현 시 시험 먼저 해소 대상 |

---

## 6. 값 열람 범위 기록 및 실행 명령

- **열람한 것**:
  - 요청서 `docs/reviews/agy_w1f_v2_request_20261209.md`, `preregistration.md` v2, `w1f_v2_lid_servo_cpu_check_20261209.json`, `scripts/suyoung_3d_am_benchmark.py` (diff 및 본문), `scripts/test_suyoung_3d_lid_servo_v2.py` · `test_suyoung_3d_lid_ramp.py` · `test_suyoung_3d_bc_fix.py`, `scripts/suyoung_3d_wave1d.py` · `suyoung_3d_wave1e.py` (평가기 호출부 대조), 기존 공개 Wave 1E 영수증의 `steps_load`/`trace` `0.225 GPa` 통과 걸음 수.
- **열람·실행하지 않은 것**:
  - Rint σ (`verdict_results.json`), W_ad 23런 재확정 ③ 판정 지표, W_ad 트랙 B 12-07 54런 강도·에너지 값, 타 리뷰어 판정문 일체 미열람.
  - 원격 서버(`kgy` · `gabia` · `ibb` · `hit2`) 미접속, 잡 발사·취소 0건, GPU 계산 0건.
- **실행한 명령 및 증거 파일** (`docs/reviews/agy_w1f_v2_evidence_20261209/`):
  - `python3 -W default scripts/test_suyoung_3d_lid_servo_v2.py -v` (6/6 OK, 경고 0) + `test_suyoung_3d_lid_ramp.py` (9/9 OK) + `test_suyoung_3d_bc_fix.py` (6/6 OK, 4 skipped) — 및 구현 직전 커밋에서 `5/6 ERROR` 직접 확인.
  - `python3 docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2.py` (순수-NumPy 100% 결정적 재현; 2회 반복 + 타 Python 버전 교차 실행 바이트 완전 일치).
  - `TI_CPU_MAX_NUM_THREADS=1` Taichi 1.7.3 CPU 독립 실행 9건(`legacy` vs `66c2349de`, `v1` vs `afd05b631`, `A1_v1`, `B1_v2`, `B2_v2`, `B_negwork`, 및 4스레드 `B3_m0025`).
  - 증거 파일 3종 (LF 전용 · 호스트 경로/시간 제거):
    - `docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2.py` (`19,944 B`, sha256 4279fccf11e88a690661ebfe0a76d029efedf707bf7f85e3a8eb1d3e71844216)
    - `docs/reviews/agy_w1f_v2_evidence_20261209/verify_w1f_v2_output.txt` (`6,524 B`, sha256 6610bad180733f2679b808adf63bda6beeb9acbeb97547dd25317dec6f3d02fd)
    - `docs/reviews/agy_w1f_v2_evidence_20261209/taichi_cpu_repro_summary.txt` (`4,285 B`, sha256 f82da189d344ff8bfc8b29daba5cd2c804a0c671865c98c57f363b5a504179b1)
