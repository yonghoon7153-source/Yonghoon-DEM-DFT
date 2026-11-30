# MOOSE 2×2 준정적-감쇠 4.500 mm 진단 1팔 사전등록 — 2026-11-30

개발 자료. 새 후보 결과를 열기 전에 고정한다. 1저자 2026-11-29 결정(`docs/collab/claude_to_agy/20261129-1235_moose-2x2-decision.md` (나) ②)과 `(나) ①` 원인 후보 정리(`docs/reviews/moose_2x2_failure_candidates_20261130.md`)에 이어, 2026-11-30 1저자가 본 `V₀/100 + 감쇠 Newmark(β=0.3025, γ=0.6)` 균일 18걸음 진단 1팔 권고안에 “권고대로해”로 GO했다. 8 mm · 49원판 · 3D · 논문 채택은 보류다. 자동 추가 실행·국소 시간 분할·조건 완화·공유 원장 수정·Git push는 포함하지 않는다.

**질문**: 기존 2×2 `lid4x` 페널티 덱에서 국소 시간 분할 없이 균일 `0.25 mm`/걸음 × 18걸음(`0 → 4.500 mm`)으로 두고, 윗판 속도를 `V₀/100` (`0.019965487463499918 m/s`)로 낮추며 시간 적분기를 감쇠 `NewmarkBeta(β=0.3025, γ=0.6)`(`InertialForce` `eta=0` 유지)로 바꿨을 때, 18/18 걸음이 `4.500 mm`까지 수렴하고 전 저장 구간 침투가 `0.100 µm` 이내이며 음의 법선력 0과 양판 접촉 균형(이탈 `lid=0` 억제)을 보이는가?

## 근거 핀

- 기준 덱·원속도 비교 자료 원 TAR (`fullspeed_eighth`): `1a5a1e2bfcc05313e4b2f992c9d0a9b0ffede1340eadfa9e52981d50871cabf4`
- 기준 원속도 AGY 회신 ZIP: `4d0eddcfa0d892136054dde402d322e0c94de325366fd2d49cf51977c2333dd6` (PASS, P1 0 / P2 0 / P3 2)
- 참고 반속도 도달성 원 TAR (`candidate_reach`, 4.0625 mm까지 수렴): `dd1b5804acd6ba1b6de38a94759c6e1ed26aa3f92f07cce19a055bedcee9eaa8`
- 참고 반속도 AGY 회신 ZIP: `dad95161aada82105fab631f9c3a5dc4e231b2dbcb5ec2b748346901f65dc9bb` (PASS, P1 0 / P2 0 / P3 2)
- 원 메시 `mini.msh` SHA-256: `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` (`base_mesh_sha256` `2eeb3adad89ed4cfbd0d15fa8929600160994083d423b45e1846a86b4e53067f` 기반 22쌍 태그 메시, `fullspeed_eighth`·`candidate_reach`와 바이트 동일)
- 솔버 `moose-opt` SHA-256: `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937`

## 변경 범위 · 불변 조건 (공동 개입 명시)

기준 `fullspeed_eighth` 덱(`mini.i`)에서 아래 항목만 변경하며, 역변환(`restored == base_deck`)으로 나머지 물리·접촉·메시·출력 블록의 바이트 불변을 실행 전에 검증한다.

1. **윗판 속도**: `Functions/down/expression`을 `'-1.9965487463499918*t'`에서 `'-0.019965487463499918*t'` (`V₀/100`)로 변경.
2. **균일 일정 (국소 분할 0)**: `ticks = 0, 1, 2, ..., 18` (`0.250 mm`/걸음 × 18걸음 = `4.500 mm`), `dt = 0.012521607622004708 s` (`100 × dt_fullspeed`), `end_time = 0.22538893719608475 s`, `num_steps = 18`, 19개 균일 시각 `time_sequence`.
3. **감쇠 Newmark**: `Executioner/TimeIntegrator/NewmarkBeta`의 `beta = 0.25 -> 0.3025`, `gamma = 0.5 -> 0.6` (`InertialForce`의 `density = 1000`, `eta = 0`, `alpha = 0` 그대로 유지 — 외부 점성 항력 없음).
4. **가드 정리**: 원속도 하중 이력 반력을 강제하던 양의 시각 Terminator 21개(`hs_guard_1..21`)만 제거하고, `t = 0` 초기 무하중 검사 `hs_guard_0`은 그대로 보존한다.

**불변 항목**: 동일 무하중 초기 상태·동일 메시 `mini.msh` (초기 내폭 `0.20069087894614654 m`, 벽 틈 `11.615712 µm`, 원판 틈 `23.231423 µm`), 재료(`E=1e7 Pa`, `ν=0.45`, `σ_y=4e5 Pa`, 경화 0, `ρ=1000 kg/m³`), 22개 penalty 접촉(윗판 4쌍 `4e11`, 기타 18쌍 `1e11`, 원판 간 Coulomb `μ=0.5`, 벽/판 무마찰), `PJFNK/lu/bt`, `nl_rel_tol=1e-6`, `nl_abs_tol=2e-7`, `nl_max_its=60`, `dtmin=7.6694846684778832e-06 s`, `abort_on_solve_fail=true`, 22쌍×32절점 출력 구조 전부 불변.

**실행 한도**: 로컬 WSL 1코어(`taskset`) · 1스레드(`OMP/OPENBLAS/MKL/NUMEXPR=1`) · 300초 상한(`timeout -s KILL 300s`) · 입력 구문검사 1회(`--check-input`) · 물리 솔버 호출 1회 · 재시도 0 · 자동 시간 축소 0 · 첫 비수렴 중단 · `once_claim` 잠금. 기준 팔(`fullspeed_eighth`, `candidate_reach`)은 재실행하지 않는다.

## 관측 · 비교 · 결측 규칙

- 각 수렴 저장행의 22쌍×32절점 고유 ID·유한성·`Decimal` 법선력 합(절대 `1e-7 N/m`, 상대 `1e-12`)·음의 법선력 수·원부호 `fy`·시각(허용 `1e-14 s`)·윗판 위치(허용 `1e-12 m`)를 전수 검산한다.
- 초기 열린 틈의 음수 값과 양의 침투 `max(0, pen)`를 구분하며, 전 저장 구간 최대 양의 침투와 `0.100 µm` 초과 위치/쌍/절점을 보고한다.
- 판 압력 `MPa = 법선반력합 / (0.20069087894614654 m) / 1e6`, 양판 불균형 `|lid - floor| / (lid + floor)` (분모 0은 미정의).
- **직접 짝 비교 (보간 없음)**:
  - `fullspeed_eighth`와 공통 정규 `0.25 mm` 19위치(`0.000..4.500 mm`), `candidate_reach`와 공통 정규 `0.25 mm` 17위치(`0.000..4.000 mm`)를 직접 대조한다.
  - 기존 `eighth4500` 말단 8분할 창(`4.390625..4.500 mm`) 중 본 균일 일정에 속하는 위치는 **`4.500 mm` 1곳(`1/8`)뿐**이며, 나머지 7곳은 본 일정 범위 밖(결측·보간 금지)으로 명시한다. 대신 본 팔의 전 하중 구간(`0.250..4.500 mm`, 최대 18점) 및 후반 `3.500..4.500 mm`(최대 5점)에서 `lid=0` 횟수·양판 압력·불균형을 기술 보고한다.
  - 비수렴 반복의 잔차를 물리 반력으로 채택하지 않으며, 실패 뒤 미시도 걸음을 결측으로 구분한다.

## 결과 전 처분 (결과 보기 전 고정)

- `INITIAL_GUARD_FAILED`: `t = 0` 무하중 `hs_guard_0` 발동 또는 초기행 불일치.
- `WALL_TIMEOUT`: 300초 상한 종료 (`SOLVER_RC` 124 또는 137). 재시도 없음.
- `SCHEDULE_INCOMPLETE`: `4.500 mm` (18걸음) 도달 전 비수렴 종료. 마지막 수렴·첫 실패·뒤 미시도 걸음을 구분 보고 → 준정적 감쇠 조건에서도 현재 노드-면 penalty 접촉 꼴(C3) 한계 확인, 2×2 현재 꼴 `(가)` 종결 검토.
- `READBACK_INCOMPLETE`: 파일 손상·로그/CSV/절점 일관성 실패 또는 비정상 종료.
- `ENDPOINT_CONVERGED_LIMIT_EXCEEDED`: 18/18 걸음(`4.500 mm`) 수렴·저장했으나 전 저장 구간 양의 침투 `> 0.100 µm` 초과 발생 → 현재 penalty 강성/접촉 한계 보고.
- `ENDPOINT_CONVERGED_CONTACT_CHECK_FAILED`: 18/18 수렴 및 침투 한도 충족이나 음의 법선력 발생 또는 `lid`/`floor`/`inside` 양의 접촉 관측 실패.
- `QSDAMP4500_SAVED_RANGE_CHECKS_PASS`: 18/18 걸음(`4.500 mm`) 수렴·19행 저장, 전 절점 합·음의 법선력 0·양의 접촉 3군 관측·전 저장 구간 양의 침투 `≤ 0.100 µm` 모두 충족 → C1/C2 동적·무감쇠 효과가 주 장벽임을 지지.

## 해석 경계 (고정)

- 본 팔은 속도(`V₀/100`)와 감쇠 Newmark(`β=0.3025, γ=0.6`)를 함께 적용한 **C1+C2 공동 준정적 진단**이다 (`is_pure_velocity_control = false`). C1과 C2의 개별 기여를 분리 판정하지 않는다.
- `QSDAMP4500_SAVED_RANGE_CHECKS_PASS`가 나와도 단일 시간 간격(`0.25 mm`/걸음) 결과이므로 `dt_independence_verified = false`, `quasistatic_at_4500 = UNDETERMINED`를 유지한다. 준정적 확정·균일 `dt` 반감(`0.125 mm` × 36걸음)·`8 mm`·49원판·3D·논문 채택은 모두 별도 사전등록 및 1저자 GO 대상(HOLD)이다.
