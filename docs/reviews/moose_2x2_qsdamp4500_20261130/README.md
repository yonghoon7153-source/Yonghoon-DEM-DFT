# MOOSE 2×2 `(나) ②` 준정적-감쇠 진단 1팔 결과 및 AGY 독립 검산 PASS 수령 (2026-11-30)

- **트랙 / 지위**: `[DEM 우선 (수영)]` · **개발 자료 · 검산 판정 `PASS` (`P1 0 / P2 0 / P3 2`) · 연구 판정 `SCHEDULE_INCOMPLETE`**
- **근거 결정**: 1저자 `2026-11-29` 결정(`docs/collab/claude_to_agy/20261129-1235_moose-2x2-decision.md` `(나) ②`), `(나) ①` 원인 후보 정리(`docs/reviews/moose_2x2_failure_candidates_20261130.md`), 1저자 `2026-11-30` GO (“권고대로해”).
- **경계**: 검산 `PASS`는 저장 원자료·판독·처분·위생의 독립 검증 완료를 뜻하며 **새 계산 승인이나 준정적 합격이 아니다.** `is_pure_velocity_control = false`, `dt_independence_verified = false`, `quasistatic_at_4500 = UNDETERMINED`, `8 mm / 49원판 / 3D / 논문 채택 HOLD`가 유지되며 `docs/weekly_report/draft_lines_20261130.md`는 변경하지 않았다.

## 1. 검증된 파일 핀 (로컬 원자료·요청·회신 ZIP SHA-256 · 원 TAR 미포함)

| 항목 | 크기 (B) | SHA-256 | 비고 |
|---|---:|---|---|
| 사전등록 문서 (`docs/reviews/moose_2x2_qsdamp4500_20261130/registration.md`) | — | `afaac03053d337e93c45d9f9a52c03549e2622539d84020bf7e301926ff3e866` | 실행 전 동결 |
| 실행 전 등록 명부 (`preregistration.sha256`, 6파일) | — | `219844572a7e14e65970fd0592c1ae8fb8ccf3d3d33bd198dc2f0a58173ca0e6` | 6/6 OK |
| 기준 원속도 TAR (`fullspeed_eighth`) | 285,149 | `1a5a1e2bfcc05313e4b2f992c9d0a9b0ffede1340eadfa9e52981d50871cabf4` | 재실행 0 · AGY PASS `4d0eddcfa0d892136054dde402d322e0c94de325366fd2d49cf51977c2333dd6` |
| 참고 반속도 TAR (`candidate_reach`) | 393,104 | `dd1b5804acd6ba1b6de38a94759c6e1ed26aa3f92f07cce19a055bedcee9eaa8` | 재실행 0 · AGY PASS `dad95161aada82105fab631f9c3a5dc4e231b2dbcb5ec2b748346901f65dc9bb` |
| 신규 후보 원 TAR (`moose_lid4x_qsdamp4500_result.tar.gz`) | 45,531 | `69abc787ed0acca9a6d0fdebd4159bb0163938557aa7354269a7ce6d6d130fd8` | 34/34 바이트 동일 · 개인경로 0 |
| 블라인드 요청 ZIP (`AGY_MOOSE_LID4X_QSDAMP4500_20261130.zip`) | 2,221,706 | `50dbaa6d3ef6ea2a5ec5cc571d0fcca4f454bf05376c745f1db9e567226337dc` | OUTER 30/30 · BLIND 1,564/1,564 |
| 독립 검산 회신 ZIP (`AGY_REVIEW_MOOSE_LID4X_QSDAMP4500_20261130.zip`) | 32,534 | `563d86b558fbfe342a76f639284da66b48dea7a0a5c21b416252de3837b18ecd` | **PASS** · SHA256SUMS 11/11 · PRESEAL 6/6 · HYGIENE 0 |
| 솔버 (`moose-opt`) / 메시 (`mini.msh`) | — / 68,961 | `6f52be1d094bfb90e76100a1c82346afd9a823e5bf1b04d010c917fc13956937` / `dc1f15855d124c343922dbbac04e8a3762473a8d7a7df82a3662df0b2f42a37b` | 3팔 바이트 동일 |

## 2. 실행·판독·독립 검산 대조 요약

- **변경 범위 (공동 개입 · 역변환 바이트 불변 `True`)**: 기준 `fullspeed_eighth` 덱에서 (a) 윗판 속도 `V₀/100`, (b) 균일 `0.250 mm`/걸음 × 18걸음 (`0..4.500 mm`, 국소 분할 0), (c) 감쇠 `NewmarkBeta(β=0.3025, γ=0.6)` (`InertialForce` `eta=0`, `alpha=0` 유지), (d) 양의 시각 fullspeed 가드 `hs_guard_1..21` 제거 및 초기 무하중 가드 `hs_guard_0` 보존만 변경. 나머지 물리·재료·22접촉(`lid 4e11`/기타 `1e11`, 원판 간 `μ=0.5`, 벽 무마찰)·메시·`PJFNK/lu/bt`·허용차·출력 블록 바이트 동일.
- **실행 규율**: 로컬 WSL `CPU=0` · 1스레드 · 300초 상한 · `INPUT_CHECK_INVOCATIONS=1` (`Syntax OK`, `gamma > 0.5` 1차 정확도 경고 2줄) · `SOLVER_INVOCATIONS=1` · `RETRIES=0` · 자동 `dt` 축소 0 · 중복 시각 0 · 벽시계 `31.0 s` (`2026-11-30T00:35:57Z` → `00:36:28Z`) · `SOLVER_RC=1`.
- **도달 및 실패 경계**:
  - `step 0` (`0.000 mm`): `CONVERGED_SAVED` (`hs_guard_0` 미발동, 22쌍 × 32고유절점 = 704표본 전원 유한, `Decimal` 합 오차 `0.0 N/m`, 음의 법선력 0, 원 음수 틈 `[-200679.263235, -11.615712] µm`와 양의 침투 `max(0, pen) = 0.000000 µm` 구분, `lid=floor=0.0 MPa`, 불균형 미정의).
  - `step 1` (`0.250 mm`): `ATTEMPTED_FAILED` — `DIVERGED_MAX_IT 60` (`0 Nonlinear |R| = 1.348505e+08` → `60 Nonlinear |R| = 1.392930e+04`, 비수렴 진단값 · 물리 반력 아님), `abort_on_solve_fail = true`로 즉시 중단.
  - `steps 2..18` (`0.500..4.500 mm`): 17하중걸음 `UNATTEMPTED` 결측 (`0/18` 수렴, 기준 팔 대비 양의 하중 공통 유효 `0/18`, 후반 5점 `0/5`, 옛 `eighth4500` 말단 8창 `0/8` — 보간 없음).
- **선봉인 대조 (`PRESEAL_UTC = 2026-11-30T00:45:41Z`)**: `docs/reviews/moose_2x2_qsdamp4500_20261130/PRESEAL_SHA256.txt` 6/6 일치, 실무 판독 대비 `field_diffs = 0`, `docs/reviews/moose_2x2_qsdamp4500_20261130/paired_plates.csv` 19행 결측 불일치 0건(최대 압력 차 `2.776e-17 MPa`).
- **P3 메모 2건 (수치·처분 영향 없음 · 그대로 보존)**:
  - `P3-01`: 설명 문구 18자리 십진 표기(`-0.019965487463499918*t`, `0.22538893719608475`) vs `mini.i` IEEE-754 float64 1-ULP 표기(`-0.01996548746349992*t`, `0.22538893719608477`).
  - `P3-02`: 양의 침투 0-동점인 Step 0에서 `peak_positive_penetration`에 첫 순회 절점(`inside_0_1:83, 0.0 µm`)이 기재됨(향후 0-동점은 `pair/node=null` 권장).

## 3. 진단 관찰 및 `(나) ①`과의 연결

- `solver.log` 진단 관찰(인과 단정 아님): `V₀/100`으로 관성항이 약 `10⁴`배 감소함에 따라 초기 전체 수직 틈 합(`46.46 µm`)의 5.4배인 `0.250 mm` 첫 걸음 안에서 윗판(`541, 251`)→상하 원판(`573, 106, 283, 396`)→좌우 원판(`557, 235, 90, 412`)→벽·바닥(`267, 380, 428`) 전 접촉이 단일 뉴턴 풀이에 동시 활성화되었고, 반복 19–60에서 우측벽(`380, 525`)·바닥(`428`)·원판 간(`412, 90, 396, 285`) 잔차가 `1.706e4 → 1.393e4`로 정체했다.
- 결과 종합: `2×2` 현재 노드-면 페널티 덱(`lid4x`, `0.250 mm`/걸음)은 고속/반속도(`#25–#37`)에서는 C1+C2 동적 관성·무감쇠 되튐에, 준정적-감쇠(`#38`, 본 진단)에서는 Step 1 다중 틈 동시 폐쇄 + 페널티 접촉 비평활성(C3)에 가로막혔다.
- 다음 방향(`(가)` 범위로 현재 2×2 노드-면 페널티 종결 vs 별도 초기 틈 점진 폐쇄/접촉 정식화 전환)은 1저자 별도 결정 대상이다.
