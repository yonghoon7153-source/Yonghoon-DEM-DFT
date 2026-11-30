# [AGY 독립 리뷰] RINT2-PV3R-1130 — GO

- **판정**: **`GO`** (좁은 재확인 범위 한정: 설계 셋 개정 1 [`10a7498da`, `1c6a9eabd`, `f508e3a88` 에서 3문서 바이트 동일] 의 Q1–Q5 처분 및 `5905135f9` `SELF-206` 웹앱 색 분모 수정 — **새 P1 0건**, P2 3건 · P3 1건은 알려진 한계/구현 시 주의사항으로 기록; 구현·실행·봉인·원고 숫자 확정 승인 아님)
- **요청**: `docs/reviews/agy_rint2_pv3_fix_recheck_request_20261130.md`
- **리뷰 핀**: `f508e3a88` (`claude/sdcp-dem-manuscript-si-pqwtv8` · 동결 가지 `claude/stoic-knuth-NObVQ = 49f60159a` · 봉인 가지 `claude/rint2-seal-20261118` 무변경)
- **앞 회차**: `RINT2-PV3-1129` (`HOLD`, `docs/reviews/agy_review_rint2_post_verdict_design_20261130.md`)
- **강도**: 표준 반박 재확인 (요청서 Q1–Q5 및 `5905135f9` 범위 한정 · diff · 시험 출력 · 직접 구축 반례)
- **봉인·위생 준수**: 봉인 `Rint σ` · `R_j` · `verdict_results.json` · 부록 칸 기록 · `check-mono --record` 미열람 · 타 리뷰어 판정문 미열람 · 서버 미접속 · 잡 미발사 · 로컬 가지 `agy/review-rint2-pv3r-1130` 에만 커밋 (GitHub 미푸시)
- **증거 폴더**: `docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/` (`verify_rint2_pv3r_1130.py` · `verification_stdout.txt` · `verification_summary.json` · `test_field_color_denominator_stdout.txt`)

> 증거 표지: `[직접 재현]` · `[원자료 대조]` · `[요청자 보고]` · `[추론]` · `[미확인]`

---

## 1. 핵심 결론 및 범위

1. **설계 셋 바이트 동일 확인** `[원자료 대조]`: `git diff 1c6a9eabd..f508e3a88` 에서 대상 설계 문서 3종(`rint2_appendix_arms_manuscript_design_20261129.md`, `rint2_three_bed_ion_registration_20261129.md`, `rint2_current_density_figure_design_20261129.md`) 의 차이는 0바이트입니다.
2. **앞 회차 P1 3건 전부 닫힘** `[원자료 대조]` `[직접 재현]`:
   - `PV3-P101` (문서 3 §2-1·§2-2·§3(e)–(f)): 전자 그림 런을 `return_field=False` 로 유지하고 `out['_cjunc']` + `CjuncAssembler.build` 래퍼 대응으로 전환, `R_j = 0` 축약 시 거부, 교차+부유 사례 1·2 를 §3(e) 에 반영.
   - `PV3-P102` (문서 3 §2-3 검사 2 · §3(g)): 일반화 키르히호프 식의 위 판 항 부호 **`+`** (`I_plane(k+1/2) + Σ_{bot: k_e>k} I_bot,e + Σ_{top: k_e<=k} I_top,e = I_bot`) 와 반공간 잔차 항등식 `(좌변 − I_bot) = −Σ_{z_i <= k} r_i` 를 정확 유리수 계산(2층 점프 간선 + 임의 비수렴 `φ` 포함)으로 검증 완료. *(참고: 앞 회차 판정문 `RINT2-PV3-1129` 에서 위 판 항을 `−` 로 적었던 것은 Part A·B 의 위 판 결합이 모두 최상층 `k_top = 3` 이라 항이 0이 되어 가려졌던 오기였으며, 개정 1 의 `+` 가 수학적으로 정확함을 확인함.)*
   - `PV3-P103` (문서 1 §3-3 · 문서 2 §2): 침대 부피 분모 `50.0² × 72.534 = 181,335.0 µm³` 및 4개 백분율(`1.204 %`, `0.025 %`, `1.229 %p`, `+0.493 %p`) 과 잔차(`+0.002 / −0.0006 %p`) 모두 코드(`mpm3d_compaction.py`)·S0 원자료와 일치.
3. **문서 2 P2 3건 닫힘 (`PV3-P201` · `PV3-P202` · `PV3-P206`)** `[원자료 대조]` `[직접 재현]`: `CONV_CERT` + `arm_band`/`target_bracket` 통일, `face_alpha` 이온 누락 몫 3종 및 S0 숫자(`155,779 = 0.72%`, `75,527 = 0.35%`, `1,441 = 0.37%`, `0.643/0.633`), 3-origin `--step3-origin-shift` 포착 대조, 주 출력 무차원·절대 `σ_ion` 보조 환산 명시 모두 코드·원자료와 일치.
4. **`Q5` (`PV3-P203` · `SELF-206` · 커밋 `5905135f9`) 닫힘** `[원자료 대조]` `[직접 재현]`: 문서 3 §4 의 예전 원고 컬러바 규약 판독과 `SELF-206` 원인 판독이 코드(`mpm_webapp_payload.py`, `viewer3d.js`)와 일치하며, `5905135f9` 는 `applyViewMode` (`L3425–3429`) 와 `buildField` (`L10022–10026`) 의 점군 `p99.8` 재나눗셈 고리를 닫음(`webapp/test_field_color_denominator.py` 직접 실행 `9 PASS · 0 FAIL`). 다만 `viewer3d.js:10358–10359` 의 `p998` 모드 눈금 표지 선택(`σ_eff` 최대 vs `j_top` 최대 불일치) 은 `5905135f9` 범위 밖으로 남아 있어 알려진 한계(`PV3R-P2-03`) 로 기록함.

---

## 2. 새 P1 · P2 · P3 목록

### 새 P1 (HOLD 유발)
- **없음 (`0`건)**

### 새 P2 (알려진 한계 / 구현 시 보강 사항 — HOLD 사유 아님)

#### `PV3R-P2-01` (Q1 ② · 문서 3 §2-1 `(ㄱ)` `sys.setprofile` 프레임 가드 구체화) `[직접 재현]` `[원자료 대조]`
- **관찰**: 문서 3 §2-1 L32 의 `(ㄱ)` 은 `CjuncAssembler.build` 호출 동안 `sys.setprofile` 로 `_assemble` 의 `return` 사건에서 `rep · kept · new · Ab2 · At2` 를 복사하고 `sys` 의 `Ab · At · n` 비트 일치를 검증한다. 이 자체에는 조용히 틀린 대응을 받아들이는 경로가 없으나, CPython `sys.setprofile` 은 **예외 언와인드 시에도 `event == 'return'` (`arg = None`) 을 발화**하며, `_assemble` 의 조기 사유 반환(`carbon_junction.py:2790–2795`) 에서는 `new` 가 아직 바인딩되지 않는다.
- **반례 (`verify_rint2_pv3r_1130.py` `test_q1_setprofile_edge_cases`)**:
  - `early_reason` 반환 시 `has_new = False`, `is_reason_ret = True`.
  - `exception_unwind` 시 `event == 'return'` 이 발화하며 `arg_is_none = True`, `has_new = False`.
  - `nested_counterfactual` (`counterfactual=True`) 호출 시 `return` 사건이 2회 발화.
- **재현 명령**: `python docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/verify_rint2_pv3r_1130.py`
- **기대 vs 실제**: 단순 `co_name == '_assemble'` 및 무조건 `f_locals['new']` 접근은 예외/조기반환/중첩 호출에서 `KeyError` 또는 잘못된 프레임 포착 위험이 있음 → 구현 시 4중 가드(`frame.f_code is CjuncAssembler._assemble.__code__`, `f_locals.get('self') is asm`, `not f_locals.get('counterfactual', False)`, `isinstance(arg, tuple) and len(arg) == 2 and 'reason' not in arg[0]`) + `try/finally` 의 기존 프로파일러 복원(`sys.getprofile()`) + `Ab/At/n` 비트 일치 검사를 함께 두면 fail-closed 가 보장됨.

#### `PV3R-P2-02` (Q1 ③ · 문서 3 §2-2 비면 접합 간선의 부호 상쇄 주의) `[직접 재현]` `[원자료 대조]`
- **관찰**: DBE S0 `port_relation` 에서 비면 접합(`edge + corner + apart = 41,120 / 115,438 = 35.6%`) 이 작지 않다. 문서 3 §2-2 L46 이 단면별 `'접합 간선 몫'` 을 **부호 전류 합 `Σ I_nonface / I_bot`** 으로만 보고하면, 위·아래 반대 방향 비면 접합 전류가 클 때 부호가 상쇄되어 몫이 0에 가깝게 보일 수 있다.
- **반례 (`verify_rint2_pv3r_1130.py` `nonface_cancellation_example`)**: 한 단면을 건너는 비면 접합 두 간선이 `+0.4 I_bot` (상향) 과 `−0.4 I_bot` (하향) 을 나를 때, 부호 합 몫 = `0.0` 이지만 절대값 합 몫 `Σ |I_nonface| / I_bot = 0.8` (80%).
- **재현 명령**: `python docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/verify_rint2_pv3r_1130.py`
- **기대 vs 실제**: 그림 본문·캡션에 *"셀 `|J|` 는 복셀 면 및 면-인접 접합만 포함"* 을 명시하고, 옆 표의 단면별 비면 접합 간선 몫에 **순 부호 몫(`Σ I / I_bot`) 과 절대 크기 몫(`Σ |I| / I_bot`) 을 병기**하면 오독을 막을 수 있음.

#### `PV3R-P2-03` (Q5 · `webapp/static/js/viewer3d.js:10358–10359` `p998` 모드 눈금 표지 침대 불일치 잔존) `[원자료 대조]` `[직접 재현]`
- **관찰**: `5905135f9` 는 `SELF-206` 의 핵심인 점군 `p99.8` 재나눗셈(`hi`/`hi2`) 을 정확히 닫았다. 다만 `viewer3d.js:10358–10359` 의 `fscT` 선택식은 `is1C ? (mB2 >= mA2) : ((sgB || 0) >= (sgA || 0))` 로 `isP` (`refSel === 'p998'`) 분기가 빠져 있어, `σ_eff` 순서와 `j_top_A_cm2_per_V` 순서가 반대인 경우(같은 파일 `L10327–10329` 이온 채널 실측 사례) 색 천장은 A 침대(`0.886 A/cm²`) 로 칠하면서 눈금 표지 `fscT` 는 B 침대(`0.873 A/cm²`) 를 고른다(또한 `L10366` 부제가 `'case p998 (반대쪽 상단 클립 가능)'` 으로 출력됨). 문서 3 §4 L91 도 이 관찰을 이미 인지하고 새 그림 스크립트에서는 천장 침대로 표지하도록 고정했다.
- **반례 (`verify_rint2_pv3r_1130.py` `test_q5_viewer_fscT_mismatch_example`)**: Case A `(σ_ion = 5.534e-4, j_top = 0.886)` vs Case B `(σ_ion = 5.580e-4, j_top = 0.873)` → 색 천장 = `A`, `L10359` 표지 = `B` (`mismatch = True`).
- **재현 명령**: `python docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/verify_rint2_pv3r_1130.py`
- **기대 vs 실제**: 새 그림 스크립트 설계에는 영향 없음(문서 3 §4 L91 이 이미 회피); 추후 웹앱으로 원고 이온 그림을 다시 렌더할 때 `L10359` 를 `(is1C || isP) ? (mB2 >= mA2) : ...` 로 고치면 완전해짐.

### 새 P3 (경미한 경계 메모)

#### `PV3R-P3-01` (Q5 · `viewer3d.js:3428` 단일 화면 열류·Joule 의 `_genv` 세대 추론 경계) `[원자료 대조]`
- `5905135f9` 의 단일 화면 `thermal`/`joule` 모드(`viewer3d.js:3428–3429`) 는 `_genv = field_scale_e.percentile_basis || field_scale_ion.percentile_basis` 로 세대를 판별한다. 정상 LEAN 4 payload 에서는 `field_scale_e` 가 항상 존재하므로 문제가 없으나, `--no-field` 상태에서 열류/Joule 만 별도 생성하는 비표준 payload 가 생기면 `_genv = null` 로 옛 점군 `p99.8` 분기로 떨어질 수 있다. (현행 `mpm_webapp_payload.py` 경로에서는 발생하지 않는 경계 메모.)

---

## 3. 요청 질문 Q1–Q5 항목별 대조 요약

| 질문 | 대상 | 판정 | 핵심 근거 및 표지 |
|---|---|---|---|
| **Q1** | `PV3-P101` · 문서 3 §2-1·§2-2·§3(e)(f) | **닫힘** (P2 2건) | `return_field=False` + `out['_cjunc']` + 래퍼 대응으로 사례 1·2 닫음 `[원자료 대조]`; `(ㄱ)` `sys.setprofile` 은 4중 프레임 가드 + `try/finally` 복원 + `Ab/At/n` 비트 검증 시 조용한 오수용 경로 없음 `[직접 재현]` (`PV3R-P2-01`); 비면 접합 몫은 부호·절대값 병기 권장 `[직접 재현]` (`PV3R-P2-02`). |
| **Q2** | `PV3-P102` · 문서 3 §2-3 검사 2 · §3(g) | **닫힘** | `I_top,e = g_t,e φ_e` (`carbon_junction.py:2859`, `step3_conv_cert.py:116`) 기준 위 판 항 부호 **`+`** 및 잔차 항등식 `(좌변 − I_bot) = −Σ_{z_i<=k} r_i` 가 정확 해·2층 점프 간선·임의 비수렴 `φ` 모두에서 오차 `0` 으로 성립 `[직접 재현]` `[원자료 대조]`. §3(g) 가 `+`/`−` 부호를 명확히 가름. |
| **Q3** | `PV3-P103` · 문서 1 §3-3 · 문서 2 §2 | **닫힘** | `mpm3d_compaction.py` 기공률 분모 `50.0² × 72.534 = 181,335.0 µm³` 대조 및 4개 값(`1.204%`, `0.025%`, `1.229%p`, `+0.493%p`)·잔차(`+0.002 / -0.0006 %p`) 재계산 일치 `[원자료 대조]` `[직접 재현]`. |
| **Q4** | 문서 2 `PV3-P201`·`P202`·`P206` | **닫힘** | `CONV_CERT` + `arm_band`/`target_bracket`, `face_alpha` 이온 누락 몫 3종 + S0 숫자(`155,779 = 0.72%`, `75,527 = 0.35%`, `1,441 = 0.37%`, `0.643/0.633`), 3-origin `--step3-origin-shift` 포착 대조, 주 출력 무차원·절대 `σ_ion` 보조 환산 모두 코드·S0 원자료와 일치 `[원자료 대조]` `[직접 재현]`. |
| **Q5** | `PV3-P203` · 문서 3 §4 · `SELF-206` · `5905135f9` | **닫힘** (P2 1건, P3 1건) | 예전 원고 컬러바 규약·`sel_sids`·`SELF-206` 원인 판독 모두 코드와 일치 `[원자료 대조]`; `5905135f9` 가 `applyViewMode` 와 `buildField` 의 점군 `p99.8` 재나눗셈 고리를 닫음(`test_field_color_denominator.py` `9 PASS · 0 FAIL`) `[직접 재현]`; `viewer3d.js:10358–10359` `p998` 표지 선택 잔존은 알려진 한계(`PV3R-P2-03`). |

---

## 4. 닫힌 항목 / 닫지 않은 것 / 돌린 명령

### 닫힌 항목
- 앞 회차 P1 3건 전부: `PV3-P101`, `PV3-P102` (위 판 항 `+` 부호 및 잔차 회계 포함), `PV3-P103` (`[원자료 대조]` `[직접 재현]`).
- 문서 2 P2 3건 전부: `PV3-P201`, `PV3-P202`, `PV3-P206` (`[원자료 대조]` `[직접 재현]`).
- 범위 내 부수 확인: 문서 1 `PV3-P204`, `PV3-P205`, `PV3-P301`, `PV3-P302` 및 문서 3 `PV3-P303` 개정 문구 코드 일치 확인 (`[원자료 대조]`).
- `5905135f9` (`SELF-206`) 웹앱 색 분모 수정 및 단위 시험 `9 PASS · 0 FAIL` 직접 재현 (`[직접 재현]`).

### 닫지 않은 것 (요청서 범위 밖)
- `[미확인]` 이온 전용 도구 및 전류밀도 그림 스크립트의 실제 구현·실행·합성 시험 (아직 미구현 · 12-05 주 판정 뒤 1저자 GO 대상).
- `[미확인]` `viewer3d.js:10358–10359` `p998` 모드 표지 침대 불일치(`PV3R-P2-03`) 수정 여부 및 웹앱 다른 모드(본 재확인 범위 밖).
- `[미확인]` 봉인 `Rint σ` · `R_j` · `verdict_results.json` · 부록 칸 기록 · `check-mono --record` 값 (봉인 준수로 의도적 미열람).

### 돌린 명령 (재현 기록)
1. `git fetch origin && git checkout -b agy/review-rint2-pv3r-1130 f508e3a88`
2. `git diff 1c6a9eabd..f508e3a88 -- docs/reviews/rint2_appendix_arms_manuscript_design_20261129.md docs/reviews/rint2_three_bed_ion_registration_20261129.md docs/reviews/rint2_current_density_figure_design_20261129.md` (0바이트 차이 확인)
3. `git diff 5666c096b..f508e3a88 -- CLAUDE.md docs/reviews/rint2_*` 및 `git show 5905135f9 -- webapp/static/js/viewer3d.js`
4. `python docs/reviews/agy_rint2_pv3_fix_recheck_evidence_20261130/verify_rint2_pv3r_1130.py` → `verification_stdout.txt`, `verification_summary.json`
5. `python3 webapp/test_field_color_denominator.py` (WSL `/usr/bin/node` 사용) → `test_field_color_denominator_stdout.txt` (`9 PASS · 0 FAIL`)
6. 공개 리포 위생 정규식 전수 검사 (`HYGIENE_HITS=0`)
