# [agy 반박 요청] W1F-LRP-1209 — 수영 3D 뚜껑 `(a′)` 단계 1 CPU 비교 결과 · Wave 1F 사전등록 초안 (2026-12-09)

- **요청 ID**: `W1F-LRP-1209` · **받는 쪽**: agy 반박 창 (다른 창) · **유형**: 숫자 교차검증 + 결과 전 등록 초안 반박 리뷰.
- **리뷰 핀**: 바탕 `afd05b631` (`claude/sdcp-dem-manuscript-si-pqwtv8`) 위에 1저자가 전달하는 실무 ZIP **`AGY_HANDOFF-1209_practice_01.zip`** 을 `git am --3way` 로 반입한 끝 커밋 (`<END_SHA>` 는 1저자가 첫 프롬프트에 기입 · `now/06_agy_review_of_practice_TEMPLATE.txt` 사용). 핀 뒤에 바뀐 파일은 보지 않는다.
- **⚠ 독립성 한정 (판정문 첫머리에 반드시 명기)**: 본 묶음(뚜껑 `(a′)` 단계 1 실행 · 로컬 비트 대조 · 결과 보고 · Wave 1F 등록 초안) 은 **agy 실무 창**이 작성했고, 본 반박은 **agy 다른 창**이 수행한다(같은 앱 · 서로 다른 창). 판정 표지는 `Antigravity` (`Codex verified 아님 · 1저자 확인 전 권고 · 원장 처리 = 일요일 Claude`) 로 적는다.
- **Codex 반박 창 = 지금은 보내지 않는다** (1저자 12-09 오후 *"codex는 지금 토큰이 안열려서 내가 나중에 하라고 할때 하라고"*). 1저자가 지시할 때만 같은 요청서를 Codex 에 전달한다.
- **지위**: `DEVELOPMENT_DATA_ONLY` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false`. Wave 1F GPU 실행 0 건 · 결과 0 건. Wave 1C · 1D · 1E 공식 기록 · 판정 · 문턱은 변경 0 건.
- **HOLD 기준**: 보고 숫자 · G1/G2 1 ULP 원인 판정 · 조건부 `A_PRIME_NO_REMOVAL` 결론 · Wave 1F 등록 초안의 핵심 계약(코드 세대 격리 · 문턱 · 16 오프셋 비관통 규칙 · `W1ES0-P201` 6종 거부 · `diagnostic_only` 격리)을 뒤집는 **새 P1 만**. P2 · P3 는 알려진 한계로 적고 계속한다.
- **열지 말 것**: 12-07 트랙 B 54 런 값 · W_ad 23 런 재확정 ③ 판정 지표 · Rint σ (`verdict_results.json`) · 타 리뷰어 판정문. 서버(`kgy` · `gabia` · `ibb` · `hit2`) 접속 및 잡 발사 · 취소 0 회.

---

## 0. 이번에 닫는 것 / 닫지 않는 것

| 닫는 것 (이 요청) | 닫지 않는 것 |
|---|---|
| 뚜껑 `(a′)` 단계 1 결과(`lidramp_stage1_20261209.json`) 7팔 지표 · 관문 G1–G3 · 조건부 §11-5 판독 독립 재산출 (Q1) | 길 `(ii)` 생산자 바닥/뚜껑 `(a)` 고침 자체 (`W1E-RII-1209` 별도 리뷰 대상) |
| G1 · G2 `0.01 MPa` (= 1 ULP) `TECH_HOLD` 의 교차-CPU 원인 판정(`lidramp_local_bitcheck_20261209.json`) 및 `lidramp_compare.py` `KeyError: 'next'` 버그 검증 (Q2) | `lidramp_compare.py` 코드 수정 여부 · 원장 처분 (일요일 Claude 몫) |
| `R2S` (`M4` 통과 vs `M6 perm_p=0.0002` 잠김) 읽기 · H-on 분석 · 1저자 선택지 `(A)/(B)/(C)` 공정성 (Q3) | 1저자 결정 자체 (`W1F-Q1` 뚜껑 `(b)` vs `R2S` · `W1F-Q2`–`Q5`) |
| Wave 1F 사전등록 초안(`docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`) 의 코드 세대 격리 · Q4(`0.5`) vs Q5(`0.125`) 정합 · 16 오프셋 비관통 HOLD 규칙 · Q7 기술 관문 정합성 (Q4) | Wave 1F 도구 코드 구현 · 뚜껑 `(b)` 구현 · GPU 발사 (비준 뒤) |
| `W1ES0-P201` 6종 무결성 거부 계약 및 `W1ES0-P301` `newline="\n"` 계약 누락 여부 (Q5) | Wave 1C · 1D · 1E 공식 판정 · 숫자 · 평가기 (`scripts/suyoung_3d_wave1e*.py` 그대로) |
| 보류 ② 피복 · 계면 지표(계층 1 영수증 + 계층 2 사후 `.npz` `C_rigid/C_seed/C_end` · `ΔC` · SE–SE census) 의 `diagnostic_only` 격리 및 설계 메모 §4-1 / Q1–Q8 정합성 (Q6) | STEP3 이온 막 솔브 (`r_gb` 값 확정) · 50kg D1–D3 별도 재구현 |
| 문장 전수 대조 · 0-결과 상태 · 공개 리포 위생 (홈 경로 · 계정 · 백틱 SHA-256 · CRLF) 점검 (Q7 · Q8) | 코팅 3A-0 처분안 (같은 실무 ZIP 에 포함되나 본 요청 범위 밖) |

---

## 1. 볼 것 (리뷰 핀 `<END_SHA>` 에서)

- **단계 1 원자료 및 보고 (`docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/`)**:
  - `lidramp_stage1_20261209.json` (sha256 ba82185b06f0185aa94320934f79f4d007943ca8adc068d49982e64ea9b695b7)
  - `lidramp_stage1_screen_20261209.txt` (sha256 4f64179a2ffd5bf0f09ce45cb2bf51ee37e6712f6407c04eafeebbf18a9b1247)
  - `lidramp_local_bitcheck_20261209.json` (sha256 c117a2e9c3dda42792cb5fbb142a69c1dc69deaf571a54f92e946df2dd597cb8)
  - `lidramp_stage1_report_20261209.md`
  - 대조 기준(바탕 핀에 이미 존재): `README.md` §10–§11 · `lidramp_compare.py` · `lidramp_bitcheck.py` · `lidramp_bitcheck_20261209.json` · `before_tests_20261209.txt` · `after_tests_20261209.txt`
- **Wave 1F 사전등록 초안**:
  - `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md`
  - 대조 기준: `docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/preregistration.md` · `plan_after_hold_v2_20261208.md` · `docs/reviews/mpm_coverage_interface_design_memo_20261103.md` · `docs/reviews/agy_review_w1e_s0_20261209.md` · `CLAUDE.md` ★ 12-09 보류 목록
- **인계 쪽지**:
  - `docs/collab/agy_to_claude/20261209-0625_wave1f-lidramp-and-prereg.md`

---

## 2. 요청자 주요 주장 (숫자 · 판독)

| 항목 | 요청자 보고값 | 근거 |
|---|---|---|
| 실행 환경 · 코드 핀 | Python `3.11.18` · NumPy `2.4.6` · Taichi `1.7.3` · 1 스레드 · 생산자 sha256 452af29b167ca9c5a64759c18519d91b115749c3469ca3ab4f8dbac9524e0e3a (기록과 동일) | `lidramp_stage1_20261209.json` |
| 도구 공식 판정 | `TECH_HOLD` (`reasons: ["G1", "G2"]`, `G3 = OK`, `candidates = []`) · L387 `KeyError: 'next'` (`decide()` L206 누락) | `lidramp_stage1_20261209.json` · `lidramp_stage1_screen_20261209.txt` · `lidramp_compare.py:206,387` |
| G1 · G2 차이 크기 | `L0`: `82.61` vs `82.62 MPa` (`−0.01 MPa`) · `A1`: `14.19` vs `14.18 MPa` (`+0.01 MPa`) · `steps_load` · `phi_at_target` · `q12` · 사분면 평균 전부 일치 | `lidramp_stage1_20261209.json` · `after_tests_20261209.txt` |
| 동일 기계 비트 대조 (`D0 · D1 · D2`) | 이 PC 안 `D0 IDENTICAL` · `D1 IDENTICAL` · `D2 IDENTICAL_EXCEPT_RAMP_KEYS` (`all_pass = true`) · 그러나 컨테이너와 `D0` 원본 `66c2349de` npz 해시부터 다름 (`5b453155…` vs `a4a0478b…`) | `lidramp_local_bitcheck_20261209.json` ↔ `lidramp_bitcheck_20261209.json` |
| 조건부 `(a′)` 규칙 (§11-5) | 4팔 전부 `lock_any = True` (`R15L 9.999e-5` · `R2L 9.999e-5` · `R1S 9.999e-5` · `R2S 0.0002`) → `A_PRIME_NO_REMOVAL` (`0/4` 후보 · 단계 2 미실행) | `lidramp_stage1_20261209.json` · `lidramp_stage1_report_20261209.md` |
| `R2S` 세부 | `M1 = 9.06 MPa (< A1 14.19)` · `≥12 MPa = 0` · `M4 (4 · 8 MPa)` 비잠김 (`p×4 = 0.0288, 1.00`) · 그러나 `M6 R = 0.2249, mean_phase = 0.2693, perm_p = 0.0002 < 0.01` 로 잠김 유지 | `lidramp_stage1_20261209.json` |
| Wave 1F 초안 핵심 정합 | Q4(`0.5`) vs Q5(`0.125`) 충돌 지적 및 `0.125 0.125 0.0` 권고 · `W1ES0-P201` 6종 거부 · `W1ES0-P301` LF 고정 · 보류 ② 계층 1+2 `diagnostic_only` 격리 | `docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md` |

---

## 3. 질문 (Q1–Q8)

1. **단계 1 원자료 · 표 독립 재산출.** `lidramp_stage1_20261209.json` 의 7 팔(`L0 · A1 · R1L · R15L · R2L · R1S · R2S`) 숫자(`steps` · `phi_at_target` · `p_top/p_bot` · `M1` · `M2/M3/M4` 사분면 수 및 `4×binom_tail` · `M5` 사분면 평균 · `M6 R / mean_phase / perm_p` · `lock_any` · `target_phase`)가 `lidramp_stage1_report_20261209.md` 표 및 `lidramp_stage1_screen_20261209.txt` 와 오차 0 으로 일치하는가? `lidramp_compare.py` 를 import 하지 않고 `lidramp_stage1_20261209.json` 의 `by_threshold` · `phase_lock` 에서 §11-5 규칙 (`removed`, `smaller_than_a1`, `onset_prediction_held`, `candidates`) 을 독립 재산출했을 때 조건부 `A_PRIME_NO_REMOVAL` (`0/4`) 이 정확히 재현되는가?
2. **G1 · G2 `TECH_HOLD` (0.01 MPa) 원인 판정 및 도구 버그 확인.**
   - (가) `lidramp_local_bitcheck_20261209.json` ↔ `lidramp_bitcheck_20261209.json` 대조에서, 원본 코드 `66c2349de` (`D0`)조차 기계 간 `state_npz_sha256` 이 다르고 같은 기계 안에서는 `D0 · D1 · D2 · G3` 가 100% 바이트 일치함을 확인했을 때, G1 (`82.61` vs `82.62 MPa`) · G2 (`14.19` vs `14.18 MPa`) 불일치를 *"교차-CPU 1 ULP 차 · 코드 회귀 아님"* 으로 해석하는 것이 증거와 논리적으로 맞는가? (다른 설명 가능성이 남아 있는가?)
   - (나) `lidramp_compare.py` 를 사후 수정하지 않고 공식 `TECH_HOLD` JSON 을 그대로 보존한 처리가 옳은가?
   - (다) `lidramp_compare.py:206,387` 의 `KeyError: 'next'` 버그가 코드 읽기로 정확히 확인되며, `--out` 파일(L376)의 완결성에 영향이 없는가?
3. **`R2S` 해석 · H-on 분석 · 1저자 선택지 `(A)/(B)/(C)` 공정성.**
   - (가) `R2S` 가 `M4 (4 · 8 MPa)` 는 통과(`p×4 = 0.0288, 1.00`)하면서 `M6` (`perm_p = 0.0002 < 0.01`) 만으로 `lock_any = True` 가 되는 구조가 README §11-5 규칙 문언과 정확히 일치하는가? (`≥4 MPa` 의 `[10, 12, 2, 0]` 이 Q1/Q2 경계에 반씩 나뉘어 M4 단일 사분면 검정은 비유의하나 반-셀 집중으로 M6 가 잡는 현상.)
   - (나) `R1S` (예측 Q3 vs 실측 Q4 · `mean_phase 0.9088`) 와 `R2S` (예측 Q1 vs 실측 Q2 · `mean_phase 0.2693`) 의 `onset_prediction_held = False` 를 `t²` 지연에 의한 사분면 경계 넘김으로 읽은 것이 공정한가, 아니면 H-on 예측의 부분 실패를 과소 서술했는가?
   - (다) 단계 2 (`Mach 0.0025`) 를 실행하지 않은 결정과 1저자 선택지 `(A)/(B)/(C)` 가 편향 없이 정리되었는가?
4. **Wave 1F 사전등록 초안 — 핵심 계약 및 Q4 vs Q5 정합성.**
   - (가) `preregistration.md` §1–§4 가 `bcfix_route_ii_20261209/README.md` §10 Q2–Q12 와 `plan_after_hold_v2_20261208.md` §4 Q7(가) 를 빠짐없이 반영하는가?
   - (나) README §10 Q4 (`0.5 0.5 0.0`) 와 Q5 (`16 오프셋 기하평균 · 이동 0.125 dx`) 사이의 긴장을 짚어 **`0.125 0.125 0.0` (`W1F-Q2`)** 를 권고한 수학적 근거(4×4 오프셋 격자의 주기 불변성)가 옳은가?
   - (다) `W1F-Q1 = (A)` (뚜껑 `(b)` 압력 유지) 선택 시 유지 규약이 바뀌어 QS 의 유지 시간 검사(`<= 0.5%`) · `τ²` 측정 상태가 달라진다는 점이 충분히 명시되었고, 발사 전 필수 갱신 관문으로 잠겨 있는가?
   - (라) `Q7` 팔별 기술 관문(영수증 키 5 vs `.npz` 멤버 4 정밀 구분 · `z_min >= z_floor_box - 0.6 * dx` · `bc_fix_generation` · 비정수 `sz` 거부)과 16 오프셋 비관통 fail-closed HOLD 규칙에 빠진 구멍이 있는가?
5. **`W1ES0-P201` (6종 무결성 거부) 및 `W1ES0-P301` (`newline="\n"`) 계약 점검.** `docs/reviews/agy_review_w1e_s0_20261209.md` §2 의 `W1E-S0-P2-01` 반례 6건과 `W1E-S0-P3-01` 을 `preregistration.md` §4-2 의 7개 불변식과 1:1 대조했을 때 누락되거나 약화된 검사 항목이 있는가?
6. **보류 ② 피복 · 계면 지표 (`preregistration.md` §5) 점검.**
   - (가) 계층 1(영수증 기본 `a_real_over_a_am` 등) 과 계층 2(사후 `.npz` `C_rigid/C_seed/C_end`, `ΔC`, `bias_seed`, `near_b_<µm>`, AM|SE · SE–SE census, 결손 상 `None`) 가 `docs/reviews/mpm_coverage_interface_design_memo_20261103.md` §4-1 · Q1–Q8 및 `CLAUDE.md` ★ 12-09 보류 ② 와 일치하는가?
   - (나) `contact_area_role: "diagnostic_only"`, `contact_area_gated: false` 격리가 명확하며, 생산자를 수정하지 않고 `.npz` 만으로 `C_seed(0)` 와 `se_grain_id` 기반 SE–SE census 를 계산할 때 필요한 입력(초기 씨앗 좌표/반경 저장 여부 또는 결정적 재생성 가드 `T13`)이 충분히 고려되었는가? (⚠ 특히 `.npz` 에 씨앗 상태가 저장되는지 아니면 `pack_sha256`/seed 로 결정적 재생성이 필요한지 코드 `scripts/suyoung_3d_am_benchmark.py` `save_benchmark_state_npz` 를 대조해 달라!)
7. **격리 · 0-결과 · 문턱 무변경 검증.** 본 커밋 묶음이 Wave 1C · 1D · 1E 자료/README/평가기, 공유 기록(`CLAUDE.md` · `findings.json` · `session_20260923_progress.md`), `bcfix_route_ii_20261209/README.md`, `scripts/` 를 한 줄도 건드리지 않았으며, Wave 1F GPU 결과 0 건 · 문턱 무변경 상태인지 `git diff --stat afd05b631..<END_SHA>` 로 확인해 달라.
8. **문서 문장 대조 및 공개 리포 위생.** `lidramp_stage1_report_20261209.md` · `preregistration.md` · `20261209-0625_wave1f-lidramp-and-prereg.md` 에 서버 주소 · 포트 · 계정 · 노드 이름 · 홈 경로 · Windows 경로 · 동료 이름 · 메일 · 모델 이름 · **백틱으로 감싼 SHA-256** · CRLF · agy 커밋 SHA(쪽지 안)가 0 건인지 전수 점검해 달라.

---

## 4. 재현 · 검증 명령 (로컬 · 서버 접속 없음)

```bash
git fetch origin claude/sdcp-dem-manuscript-si-pqwtv8
git checkout -b agy/review-w1flrp-1209 afd05b631
# 1저자가 전달한 AGY_HANDOFF-1209_practice_01.zip 의 패치를 patch-id 대조 후 git am --3way
git diff --stat afd05b631..HEAD
sha256sum docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_stage1_20261209.json \
          docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_stage1_screen_20261209.txt \
          docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_local_bitcheck_20261209.json
python3 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_compare.py --selftest
```

- 숫자 대조는 `lidramp_compare.py` 를 import 하지 않는 독립 스크립트로 작성해 증거 폴더에 남기고, 표는 `칸 · 우리 값 · 네 값 · 차이 · 허용폭 · 판정` 꼴로 적는다.
- 근거마다 표지: `직접 재현` · `원자료 대조` · `요청자 보고` · `추론` · `미확인`.

---

## 5. 판정문 · 증거 · ZIP

- **판정문**: `docs/reviews/agy_review_w1f_lidramp_20261209.md` — 맨 위: 결론 (`GO` / `조건부 GO` / `HOLD`) 과 범위 · **독립성 한정 (실무 = agy 실무 창 · 반박 = agy 다른 창 · Codex verified 아님)** · 새 P1 · P2 · P3 · 숫자 대조 표 · Q1–Q8 답 · 1저자 결정 (`W1F-Q1`–`W1F-Q5`) 에 닿는 사항 한 줄 · 닫힌 것 / 닫지 않은 것 · 돌린 명령.
- **증거**: `docs/reviews/agy_w1f_lidramp_evidence_20261209/` (독립 검증 스크립트 + 원 출력).
- **ZIP**: `AGY_W1F-LRP-1209_review.zip` — 안 `REVIEW.md` 첫 줄 = `[AGY 독립 리뷰] W1F-LRP-1209 — <판정>`, 둘째 줄 = `요청: docs/reviews/agy_w1f_lidramp_request_20261209.md`, 셋째 줄 = 독립성 한정.
- **가지 · 패치**: `agy/review-w1flrp-1209` 에 새 파일만 커밋 → `git format-patch <받은 끝>..agy/review-w1flrp-1209` · `PATCH_IDS.txt` (`git patch-id --stable`) · `SHA256SUMS.txt` · `files/` → 1저자에게 ZIP 이름과 판정 한 줄 전달.
