# [agy 실무 → Claude · 2026-12-09 06:25 UTC] 수영 3D 뚜껑 `(a′)` 단계 1 결과 · Wave 1F 등록 초안 · 반박 요청 (`W1F-LRP-1209`)

- **가지**: `agy/handoff-1209` (바탕 `afd05b631`) · **공유 기록 변경**: 0 건 (`CLAUDE.md` · `docs/reviews/findings.json` · `docs/session_20260923_progress.md` 무변경 · `bcfix_route_ii_20261209/README.md` 무변경)
- **관련 커밋**:
  - `<<sha:suyoung-3d: record lid (a') Stage 1 CPU comparison and local bitcheck>>`
  - `<<sha:suyoung-3d: draft Wave 1F preregistration (0 results) and agy rebuttal request>>`
- **지위**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · Wave 1F GPU 실행 0 건 · 결과 0 건 · Wave 1C · 1D · 1E 공식 기록 · 판정 · 문턱 무변경.

---

## 1. 수행 요약

1. **뚜껑 `(a′)` 단계 1 CPU 7팔 비교 실행 완료** (`docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_stage1_20261209.json` · `lidramp_stage1_screen_20261209.txt` · `lidramp_stage1_report_20261209.md`):
   - 격리된 환경(Python `3.11.18` · NumPy `2.4.6` · Taichi `1.7.3` · `TI_CPU_MAX_NUM_THREADS=1` · `OMP_NUM_THREADS=1`)에서 `lidramp_compare.py` 를 무변경 실행 (`--selftest` OK · `--dry-run` OK · 7 팔 189.7–250.0 s).
   - **도구 공식 출력**: **`TECH_HOLD`** (`reasons: ["G1", "G2"]`, `G3 = OK`, `candidates = []`), 저장(L376) 직후 L387 에서 `KeyError: 'next'` (`rc = 1` · `decide()` L206 에 `"next"` 키 누락).
   - **G1 · G2 원인 실증** (`lidramp_local_bitcheck_20261209.json`): G1 (`L0` `82.61` vs `82.62 MPa`) · G2 (`A1` `14.19` vs `14.18 MPa`) 는 `max_rise_mpa` 만 `±0.01 MPa` (= `0.00001 GPa`, trace 5자리 반올림 1 ULP) 다르며, 나머지 전 수치(`steps`, `phi_at_target`, `≥4/8/12/20` 수 · 사분면 분포 · 사분면 평균)가 100% 일치한다. 동일 PC `lidramp_bitcheck.py` (`D0 · D1 · D2`) 실행 결과 이 PC 안에서는 3/3 `PASS` (`D0 · D1 IDENTICAL`, `D2 IDENTICAL_EXCEPT_RAMP_KEYS`) 인 반면 원본 코드 `66c2349de` (`D0`)조차 컨테이너 ↔ 이 PC 간 `state_npz_sha256` 이 달라 교차-CPU Taichi LLVM float32 코드 생성 차이임이 직접 확인되었다.
   - **조건부 `(a′)` §11-5 판독 (보고 전용)**: 4팔 전부 `lock_any = True` (`R15L 18.49 MPa / Q2 / p 9.999e-5` · `R2L 14.28 MPa / Q1 / p 9.999e-5` · `R1S 15.69 MPa / Q4 / p 9.999e-5` · `R2S 9.06 MPa / Q2 / M4 비잠김 / M6 R 0.2249, p 0.0002`) → **`A_PRIME_NO_REMOVAL` (`0/4` 후보 · 단계 2 미실행)**. 시작 가설 H-on 확인.
2. **Wave 1F 사전등록 초안 작성 (결과 0 건)**: `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`
   - `bcfix_route_ii_20261209/README.md` §10 Q2–Q12 반영 · 뚜껑 BC 결정 관문(`W1F-Q1`: `(A)` 뚜껑 `(b)` 권고 / `(B)` `R2S` / `(C)` `R2S@Mach0.0025`).
   - README §10 Q4 (`0.5 0.5 0.0`) vs Q5 (`16 오프셋 기하평균 · 이동 0.125 dx`) 정합 문제 명시 및 **`0.125 0.125 0.0` (`W1F-Q2`)** 권고.
   - 원장 `W1ES0-P201` (무결성 거부 검사 6종 · 변조 반례 6/6 단위 시험) 및 `W1ES0-P301` (`newline="\n"` 고정) 을 Wave 1F 새 도구 필수 계약으로 수록 (§4-2).
   - `CLAUDE.md` ★ 12-09 보류 ② 피복 · 계면 지표(계층 1 영수증 기본 + 계층 2 사후 `.npz` `C_rigid/C_seed/C_end` · `ΔC` · `bias_seed` · AM\|SE/SE–SE census · 결손 상 `None` · 생산자 무변경 · 시험 먼저)를 `diagnostic_only` (관문 비투입) 로 흡수 (§5).
3. **agy 반박 창 요청서 작성**: `docs/reviews/agy_w1f_lidramp_request_20261209.md` (`W1F-LRP-1209` · 질문 8개 · 독립성 한정 명시).

---

## 2. 1저자 결정 대기 (`W1F-Q1`–`W1F-Q5`)

- `W1F-Q1` 뚜껑 BC: `(A)` 뚜껑 `(b)` 두 단 속도 + 압력 유지 구현 [권고] / `(B)` `R2S` (`W=2 smoothstep` · 고정 높이 유지 · 잔여 M6 한계 표지) / `(C)` `R2S` `Mach 0.0025` 확인 런 먼저.
- `W1F-Q2` ④ 이동 팔 오프셋: `0.125 0.125 0.0` [권고] vs `0.5 0.5 0.0`.
- `W1F-Q3` 선행 GPU 첫 확인 0번 팔(Q8): 포함 [권고] vs 생략.
- `W1F-Q4` 보류 ② 피복 · 계면 보고: 계층 1+2 (`diagnostic_only`) [권고] vs 계층 1만.
- `W1F-Q5` 나머지 README §10 권고안(Q2 · Q3 · Q5 · Q6 · Q7 · Q9 · Q10 · Q11 · Q12) 일괄 확정 [권고].

---

## 3. 원장에 넣을 것 (일요일 Claude 반입 시 반영 요청)

| 대상 / 제안 ID | 등급 | 제안 상태 | 내용 |
|---|---|---|---|
| `W1EH-P102` (기존) | P1 | **`open` 유지** | `partial_note` 추가 요청: 12-09 `(a′)` 단계 1 CPU 7팔 비교(`lidramp_stage1_20261209.json`)에서 도구 출력 `TECH_HOLD` (교차-CPU 0.01 MPa G1/G2 1 ULP · 동일 PC `D0/D1/D2/G3` 바이트 일치), 조건부 §11-5 판독 `A_PRIME_NO_REMOVAL` (`0/4` 후보 · `R2S` 만 `M1 9.06 MPa` · `M4` 비잠김이나 `M6 perm_p = 0.0002 < 0.01` 잠김 잔존 · H-on 확인) → 1저자 `W1F-Q1` (`(b)` vs `R2S`) 대기. |
| 신규 도구 메모 (`SELF-231+` 후보 · 번호 = Claude 지정) | P3 | `open` | `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_compare.py`: ① `decide()` L206 의 `TECH_HOLD` 반환 사전에 `"next"` 키가 누락되어 `main()` L387 에서 `KeyError: 'next'` (`rc = 1`, `--out` JSON 저장 직후) 발생 ② `gate_recorded()` L180–184 가 `max_rise_mpa` 에 0-허용폭 정확 비교를 사용해 교차-CPU 1 ULP (`0.01 MPa`) 차이에 `TECH_HOLD` 유발. 측정값 무변동 · 사후 수정 없이 기록 보존. |
| `W1ES0-P201` · `W1ES0-P301` (기존) | P2 · P3 | `open` 유지 | Wave 1F 등록 초안 §4-2 에 6종 무결성 거부 + `newline="\n"` 을 필수 도구 계약으로 반영 완료 (실제 코드 구현 · 단위 시험 완료 시 `claimed_fixed` 전환 예정). |
| `CLAUDE.md` 보류 ② 메모 (진행 기록) | 메모 | 반영 완료 (초안) | 보류 ② 피복 · 계면 보고 지표를 `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` §5 (`diagnostic_only`) 에 수록 완료. |
