[AGY 독립 리뷰] W1H-V04-RECHECK-1216 — 조건부 GO (잠긴 생산자·동결 1G 출력 대상 도구 v0.4 14c 본 평가 및 G1 행 규칙·G3·G4 종결 = GO · 새 P1 = 0건; 증거 README §5·Q2 '비행 칸 뒤집힘 0' 주장 정정 또는 비-행 포괄경계 가드 선택 조건 · 새 P2 = 3건 · 새 P3 = 2건)
요청: docs/reviews/rebuttal_w1h_v04_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ e61f54f08163829ade7f54cc5fb549c69eee6746)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).

---

## 0. 결론 및 적용 범위

- **결론**: **`조건부 GO`** (새 P1 = **0건** [실제 잠긴 생산자·동결 1G `float64` 출력 기준 본 평가 범위], 새 P2 = **3건**, 새 P3 = **2건**).
- **승인 범위 (`GO` — 본 실행 차단 사유 없음)**:
  - 도구 v0.4 (`scripts/suyoung_3d_wave1h.py` sha256 7979f812668d… · `plan_sha256` 1e015cefaa08…) 와 등록 §8-A `A-7` (`preregistration_draft.md` +2줄/-0줄) 은 직전 회차(`W1H-FIX2-RECHECK-1216`)의 4개 고침 항목 **G1(침투·수렴 행 원문 십진 자릿수 및 API `Decimal`/`str`/`Fraction` + `rows_pass` 차단) · G3(API 채택 도구 = 실행 중 도구) · G4(14c `w1h_window.rule`)** 를 완전히 닫았고, **G2(출력 쓰기 실패 고정 코드)** 도 정상 운영 실패 경로(상위 경로가 일반 파일 · 상세 경로가 디렉터리 · POSIX 닫힌 `stdout` `1>&-`)에서 모두 닫았다 `[직접 재현]`.
  - 잠긴 생산자 3파일 · 동결 Wave 1G 도구 · Wave 1F/1G 봉인 자료 0바이트 무변경, 문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위(`TECH_ERROR > SCIENTIFIC_HOLD > GO`) 무변경, 동결 1G 시험 `20/20` 및 지난 회차 Codex `verify.py` `27/27` 바이트 일치를 직접 확인했다 `[직접 재현 · 원자료 대조]`.
  - 잠긴 생산자와 동결 Wave 1G 도구가 `json.dump` 로 직렬화하는 정상 Python `float64` JSON 입력에서는 아래 P2 반례가 생성되지 않으므로, 1저자 GO 뒤 `A-7` 절차(단일 7줄 v0.4 manifest · 단일 `--run-id` · 새 폴더 `post_v04/` · `afterok`)대로 14c 본 평가를 진행해도 보고 숫자나 판정이 틀어지지 않는다 `[직접 재현 · 추론]`.
- **조건 (1저자 확인·선택 사항 — 본 평가 전 기록 정정 또는 선택적 보강)**:
  - 증거 README §5 (`v04_fix_evidence_20261216/README.md` L96) 및 요청서 §3·§5 Q2 의 *"기계 관문 경계 44 곳 주변 원문 토큰 179,916 개 — float `GO` · 원문 `HOLD` 0 · 행에만 거는 것으로 이 부류가 닫힘"* 주장은 **반례에 의해 반증**된다 (`W1HV04-P2-01`: 44곳은 `0 <= KE` 하한 4곳을 누락했으며, `ke_am/se_over_wext_target = -1e-400` 이 원문 `SCIENTIFIC_HOLD` → CLI·API **`GO / GO`** 로, `r_gb = 1e-400` · `c1r_roll` `EXACT` `1e-400` · `WITHIN_TOL` `0.00000100000000000000005` 가 원문 `TECH_ERROR` → **`GO / GO`** 로 뒤집힘) `[직접 재현]`.
  - **조건 이행 선택지 (둘 중 하나)**: (가) 증거 README §5 및 Q2 기록을 *"44개 엄격 `<` 기계 경계에 한해 `HOLD→GO` 0건이며, 포괄경계(`0 <= KE`, `r_gb == 0`, `C1R <= 1e-6`)는 생산자 `float64` 직렬화 전제에 의존"* 으로 정정하고 v0.4 그대로 진행, 또는 (나) 요청서 Q2 문구(*"다른 칸에서 뒤집힘을 찾으면 그 칸도 같은 규칙에 넣는다"*)대로 비-행 sub-float64 언더플로(`Decimal != 0 and float == 0.0`)·포괄경계 원문 가드 및 `W1HV04-P2-02`/`P2-03` 를 함께 닫은 뒤 진행.
- **범위 밖 · 미확인 (이번 판정으로 닫지 않음)**:
  - 이번 회차 타 창(Codex) 판정문·증거(미열람), 리포 밖 서버 블록 v0.4 작성·실행, 실제 GPU 2팔(`H1`, `H2`) CUDA 커널 실행 및 실제 `14c` `.npz` 상태 파일, 서버 환경(Python 3.10.20 · NumPy 1.26.4)에서의 실행은 **`[범위 밖 · 미확인]`** 으로 유지한다.
  - 본 독립 재현 환경: Python 3.14.10 · NumPy 2.5.4 (Linux/POSIX).

---

## 1. 직전 회차(`W1H-FIX2-RECHECK-1216`) 지적 G1–G4 닫힘 판정표

> 결정적 검증·반례 재현 스크립트: `docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck.py`
> 2회 연속 실행 바이트 동일 출력(`RUN1 == RUN2`, `3,682 B`, sha256 0635dfa3d8bcd679228793eb4a18289c42f7da5de5bd3c6898a6e78d0ade1dcf · `VERIFY_W1H_V04_RECHECK_ALL_OK`): `docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck_output.txt`.

| 고침 (원장 ID · 출처) | 요약 | 판정 | v0.4 / A-7 독립 재현 결과 | 근거 |
|---|---|---|---|---|
| **G1** (`W1HGC-P101` · Codex `H2F-P101`, P1) | JSON 원문 자릿수(`4/5/6`)를 `float()` 전 원문 `Decimal` 쌍둥이로 검사 + API `Decimal`/`str`/`Fraction` + `rows_pass` 게이팅 | **지정 행 범위 닫힘** *(비-행 포괄경계 잔여는 `W1HV04-P2-01` 로 분리)* | CLI: `4.5899999999999998` · `4.5899999999999990` · 33자리 `4.58999…998` · `voxel_load` `4.5900000000000001` · 12c 재계산 장자릿수 · 범위 밖 지수 `0e-99999999999999999999` 전원 `TECH_ERROR / TECH_ERROR` (`rc=2`, `eval.detail.json` 내 `rel_tau2_geom16=None`, 재계산은 `reuse_binding_not_ok` 동반). 유효 표기(`4.59`/`4.5900`/`459e-2`/`4.59000000`/말단 0 5,000개) `GO/GO`, `4.5899` `GO/SCIENTIFIC_HOLD`, 큰 4자리 `123456789012345678.1234` `TECH_ERROR`(구간 규칙). `_decimal_places_w1h` 는 `as_tuple()` 직접 판독으로 28자리 문맥 반올림·`1E-999999999999999999` DoS 없음. API: `Decimal("4.59")` (`offsets[0]`/`offsets[1]`/`voxel_load`) 정상 통과, 부적합 7종(`Decimal("4.5900000000000001")`, `NaN`, `sNaN`, `Infinity`, `Fraction`, `str`, `bool`) 전원 `TECH_ERROR` (`rel_tau2_geom16=None`). 봉인 1F 128행 · 1G 54행 원문 쌍둥이 오류 0건 | `[직접 재현 · 원자료 대조]` |
| **G2** (`W1HGC-P201` · Codex `H2F-P201`, P2) | 출력 쓰기 실패 시 최외곽 `main()` 에서 고정 코드 `OUTPUT_WRITE_FAILED` · `rc=2` · 빈 `stderr` · 상세 먼저(`EVAL`)/거부 표지 먼저(`RUN_TAU2_16`) | **핵심 경로 닫힘 · 잔여 2건 (`W1HV04-P2-02`, `W1HV04-P2-03`)** | 상위 경로=일반 파일(`RUN_TAU2_16`·`EVAL_W1H`·`VERIFY_REUSE`), 상세 경로=디렉터리(`EVAL_W1H` 공개 판정 미생성 · `RUN_TAU2_16` `.refused.json` 보존), `RUN_TAU2_16` 성공 경로 쓰기 실패, POSIX 닫힌 `stdout`(`1>&-`) 모두 `rc=2` · `OUTPUT_WRITE_FAILED` · traceback/경로 유출 0 확인. 단, `--out .`/`--out /` 빈 이름 `ValueError` 이탈(`P2-02`) 및 Python 3.14 닫힌 `StringIO` `argparse` 충돌(`P2-03`) 잔존 | `[직접 재현]` |
| **G3** (`W1HGA-P201` · agy `W1HFX2-P2-01`, P2) | 파이썬 API `adopted_tools["wave1h_tool_sha256"]` 를 실행 중 도구 파일의 실제 sha256 과 대조 | **닫힘** | `adopted_tools_errors_w1h` 가 `live_tool_fingerprints_w1h()["wave1h_tool_sha256"]` 와 대조. `'0'*64` · 회전 hex64 · 구판 v0.3 sha → `adopted_tools_not_running_tool:wave1h_tool_sha256`, 대문자 hex → `adopted_tools_not_hex:wave1h_tool_sha256`, 누락·여분 키 차단; 실행 중 도구 sha 만 `EVAL` · `check_reuse_binding_w1h` 모두 통과 | `[직접 재현]` |
| **G4** (`W1HGA-P301` · agy `W1HFX2-P3-01`, P3) | 14c `t16` 의 `w1h_window["rule"] == "own_window_each_arm"` 정확 일치 강제 | **닫힘** *(12c 재계산 대칭성은 `W1HV04-P3-02`)* | `"intersect"` · `""` · `None` · 뒤 공백 · 대문자 · 키 누락 모두 `s101_14c/s202_14c:window_chain:w1h_window_rule_not_own` (`TECH_ERROR`) 로 차단 | `[직접 재현]` |

---

## 2. 회귀 점검 · 변경 범위 · 요청서 §4 명령 실행 결과

| 점검 항목 | 독립 재현 결과 | 판정 | 근거 |
|---|---|---|---|
| 지문 6종 (`sha256`) | `suyoung_3d_wave1h.py` 7979f812668d… (`149,890 B`), `test_suyoung_3d_wave1h.py` 2916b45752b3… (`157,603 B`), 동결 `suyoung_3d_wave1g.py` 2ed364ecbaee… (`172,201 B`), 잠긴 생산자 3파일 76d0cf3a7947… / 3556aa8f3ecc… / e22782501ddb… 전원 일치 | 일치 | `[직접 재현]` |
| 변경 범위 (`5c14c273d..e61f54f08`) | `scripts/` 변경 = `suyoung_3d_wave1h.py` (+271/-40) · `test_suyoung_3d_wave1h.py` (+324/-0) 뿐; `docs/data/` 변경 0 (`ab735a239..e61f54f08` 의 `docs/data/` 13파일은 무관한 코팅 C-0 회수); `preregistration_draft.md` +2줄/-0줄(`A-7` 추가만); 커밋 순서 `0013569cb`(시험 먼저 +285) → `4511291f2`(도구 구현 + 변이 보강) 확인 | 일치 | `[직접 재현 · 원자료 대조]` |
| `--check-w1h` · 허용 목록 | `CHECK_W1H_OK` · `tool_version: "v0.4"` · `producer_pins_ok: true` · `plan_sha256` 1e015cefaa08…; 허용 범위 `17` · 코드 `702` (`recomputed_t16` 포함, v0.4 신규 사유 11종 전부 `unlisted_reason` 미낙하 확인) | 일치 | `[직접 재현]` |
| 동결 1G 시험 · 지난 Codex `verify.py` | `test_suyoung_3d_wave1g.py` **20/20 OK** (`2.673 s`); `codex_w1h_fix_recheck_evidence_20261215/verify.py` `rc=0`, **27/27 행** `codex_w1h_fix2_recheck_evidence_20261216/posix/legacy.stdout` 와 바이트 일치 | 일치 | `[직접 재현]` |
| `test_suyoung_3d_wave1h.py` (Python 3.14.10) | 빠른 시험 `56/57 OK` + `2 skipped` + **`1 FAIL (test_52 L2561, rc=1)`**; `W1H_HEAVY=1` **`58/59 OK` (무거운 `test_16`·`test_16b` 모두 통과)** + **`1 FAIL (test_52 L2561, rc=1, 115.7 s)`** — 원인 = Python 3.14 `argparse` 색상 점검이 닫힌 `StringIO` 에서 `ValueError` 유발 (`W1HV04-P2-03` 상세) | **환경 특이 실패 1건 (`P2-03`)** | `[직접 재현]` |
| 대상 4파일 위생 | `suyoung_3d_wave1h.py` · `test_suyoung_3d_wave1h.py` · `preregistration_draft.md` · `v04_fix_evidence_20261216/README.md` 모두 `CR=0`, `BOM=0` | 일치 | `[직접 재현]` |

---

## 3. 요청서 §5 질문 `Q1–Q4` 답변

- **`Q1` (원문 자릿수 어긋난 파일 미수용으로 해당 시드가 `PARTIAL_NPZ_NOT_CHECKED` 로 기록되는 꼴)** `[직접 재현 · 추론]`: **수용**. JSON 구문 오류·중복 키 등 기존 입구 오류와 동일하게, 거부된 파일에서 숫자를 만들지 않고(`detail.seeds.s101.rel_tau2_geom16 = None`) 양쪽 판정을 `TECH_ERROR` (`rc=2`, `numbers_withheld=True`) 및 고정 코드(`s101_14c:t16:row_storage_raw_off_precision:t16_offset` + `s101:invalid_receipt_type`)로 마감하므로 G1 요구("통과한 값만 기존 계산 경로로")에 부합한다.
- **`Q2` (원문 자릿수 규칙을 행 `τ²` · `φ` · `σ` 에만 거는 것으로 이 부류가 닫히는가)** `[직접 재현 · 원자료 대조 · 추론]`: **행 범위 및 44개 엄격 `<` 기계 경계의 `HOLD→GO` 는 닫히나, "비-행 칸 전체에서 뒤집힘 0건" 주장은 미충족 (`W1HV04-P2-01`)**.
  1. 실제 봉인 12c 두 시드(`s101`, `s202`)의 엄격 `<` 기계 경계 **44곳**(`Φ` ±2, `f_AM` ±2, 짝 압력 4×±2, 목표 압력 4×±2, `KE` 상한 `< 0.01` ×2; 시드당 22곳 × 2)과 `p_mean`(삼각부등식)에 대해 전수 수학 점검 결과, **`HOLD → GO` 뒤집힘은 0건**임을 독립 검증했다 `[직접 재현]`.
  2. 그러나 `KE` 관문(`w1g._check_arm_mechanical` L1793: `Decimal("0") <= _dec(kv) < Decimal("0.01")`)에는 **4개의 포괄 하한(`0 <= KE`, 시드당 2곳)** 이 더 있어 전체 기계 경계는 44곳이 아니라 **48곳**이며, 이 하한에서 원문 JSON `-1e-400` (`Decimal < 0` → 원문 **`SCIENTIFIC_HOLD`**; 대조 `-1e-300` = `SCIENTIFIC_HOLD`) 은 `float()` 에서 `-0.0` 으로 언더플로되어 **CLI `EVAL_W1H` 와 Python API(`Decimal("-1e-400")`) 양쪽 모두 `GO / GO` (`both_go=True`, `rc=0`)** 로 뒤집힌다 `[직접 재현]`.
  3. 포괄 기술 관문에서도 `r_gb = 1e-400` (`!= 0`), `c1r_roll` `EXACT_FULL_F64` `rel_tau2_raw = 1e-400` (`!= 0`), `WITHIN_TOL_FULL_F64` `rel_tau2_raw = 0.00000100000000000000005` (`> 1e-6`, sub-float64 가 아닌 일반 23자리 양수!) 이 모두 원문 **`TECH_ERROR` → CLI `GO / GO`** 로 뒤집히며, 44개 엄격 `<` 기계 경계 모두에서는 반대 방향 **`GO → SCIENTIFIC_HOLD`** (예: `phi_deformed_j_load = 0.75860999999999999`) 가 발생한다 `[직접 재현]`.
  4. **권고**: 잠긴 생산자·동결 1G 의 정상 `float64` JSON 직렬화는 이러한 토큰을 생성하지 않으므로 14c 본 평가를 막을 필요는 없으나, ① 증거 README §5·Q2 문구를 정확히 정정(44개 엄격 `<` 경계 `HOLD→GO` 0건 한정 + 생산자 `float64` 전제 명시)하거나 ② 요청서 Q2 방침대로 `load_json_strict_twin_w1h` 에서 sub-float64 언더플로(`Decimal(tok) != 0 and float(tok) == 0.0`) 거부 및 `r_gb`·`c1r_roll`·`ke_*` 원문 `Decimal` 대조를 추가하는 것을 권고한다.
- **`Q3` (쓰기 실패 `rc=2` · `EVAL` 상세 먼저 · `RUN_TAU2_16` 거부 표지 먼저 · 옛 파일 미삭제)** `[직접 재현 · 추론]`: **설계 원칙 수용, 단 빈 이름 경로 잔여(`W1HV04-P2-02`) 및 Python 3.14 시험 실패(`W1HV04-P2-03`)는 알려진 한계 기록 또는 차기 수정 필요**. `EVAL_W1H` 에서 상세 기록을 먼저 써 공개 판정 단독 잔류를 막고, `RUN_TAU2_16` 에서 `.refused.json` 을 먼저 써 재시도 실패 표지를 유지하며, `A-7` 의 새 폴더(`post_v04/`) 규칙과 결합한 구조는 타당하다.
- **`Q4` (API `str`/`Fraction` 거부 및 실패 행 짝의 수송 계산 차단)** `[직접 재현]`: **수용**. JSON 표준 디코더가 생성하지 않는 `str`·`Fraction` 을 저장 수로 거부하고, `rows_pass` 로 실패 행이 동결 수송 산술(`w1g._tau2_pair_rel_w1g`)에 진입하지 못하도록 막아 `detail_sink["seeds"][...]["rel_tau2_geom16"] = None` 까지 일관되게 보장함을 확인했다. (세부 보강: `_json_safe` 의 `Decimal` 분기는 `W1HV04-P3-01`.)

---

## 4. 새 지적 목록 (새 P1 = 0건 · 새 P2 = 3건 · 새 P3 = 2건)

### 4-1. 새 P1: **0건** (잠긴 생산자 · 동결 1G `float64` 출력 기준 14c 본 평가 범위)

### 4-2. 새 P2 (알려진 한계 · 비차단 / 조건부 기록 정정 대상 — 3건)

#### `W1HV04-P2-01` — 비-행 포괄 경계(`0 <= KE`, `r_gb == 0`, `C1R <= 1e-6`)에서 JSON 원문 → `float()` 변환으로 `SCIENTIFIC_HOLD` / `TECH_ERROR` → `GO / GO` 뒤집힘 및 증거 README §5 "44곳 · 0건" 주장 반증
- **위치**: `scripts/suyoung_3d_wave1h.py` L367–376(`_json_decimal_token`), L421–435(`load_json_strict_twin_w1h`), L1512–1514(`check_own_window_w1h`), L2619–2628(`_cli_eval._load`); 동결 `scripts/suyoung_3d_wave1g.py` L1238–1247(`_validate_c1r_roll_record`), L1791–1794(`_check_arm_mechanical`, `_dec(v) = Decimal(str(float(v)))`); `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v04_fix_evidence_20261216/README.md` L96.
- **근거**: `[직접 재현]` (`verify_w1h_v04_recheck.py` `S2` `W1HV04_P2_01_*`).
- **반례 · 기대값 vs 실제값**:
  1. 14c 영수증 JSON 에 `ke_am_over_wext_target: -1e-400` (또는 `ke_se_over_wext_target: -1e-400`) 투입 (대조 `-1e-300` 은 `SCIENTIFIC_HOLD`).
     - **기대값 (원문 십진)**: $-10^{-400} < 0$ 이므로 기계 관문 $0 \le \mathrm{KE}/W_{\mathrm{ext}} < 0.01$ 위반 → `SCIENTIFIC_HOLD` (또는 `TECH_ERROR`).
     - **실제값**: `load_json_strict_twin_w1h` 가 `float("-1e-400") == -0.0` 과 `Decimal("-1e-400")` 모두 무오류 통과, `raw_rows_off_precision_w1h` 미검사 → CLI `EVAL_W1H` **`GO / GO`, `both_go = True`, `rc = 0`** (Python API `Decimal("-1e-400")` 도 `w1g._dec` 의 `float()` 변환으로 동일하게 **`GO / GO`**).
  2. 14c `t16` JSON 에 `r_gb: 1e-400`, 또는 `c1r_roll` `EXACT_FULL_F64` + `rel_tau2_raw: 1e-400`, 또는 `c1r_roll` `WITHIN_TOL_FULL_F64` + `rel_tau2_raw: 0.00000100000000000000005` (`> 1e-6`) 투입.
     - **기대값 (원문 십진)**: 등록 기술 관문 위반 → `TECH_ERROR` (`rc = 2`).
     - **실제값**: `float()` 가 `0.0` / `1e-6` 으로 반올림·언더플로되어 셋 모두 CLI `EVAL_W1H` **`GO / GO`, `both_go = True`, `rc = 0`**.
  3. (참고 · 반대 방향) 14c 영수증 JSON 에 `phi_deformed_j_load: 0.75860999999999999` (실제 `s101` `phi_12c = 0.74861` 과의 차 `0.00999999999999999 < 0.01` → 원문 `GO`) 투입 시 `float == 0.75861` 로 올림되어 **`SCIENTIFIC_HOLD`** (`s101:d_phi`).
- **비차단 사유 (본 14c 평가 기준)**: 잠긴 생산자·동결 1G 는 Python `float64` 를 `round(..., 4/5/6)` 또는 `json.dump` 로 직렬화하므로 `-1e-400`, `1e-400`, 23자리 `0.00000100000000000000005` 를 출력할 수 없으며, 44개 엄격 `<` 기계 경계에서는 임의 십진 토큰으로도 `HOLD → GO` 가 불가능하다. 단, README §5 L96 의 "44곳 · 0건" 주장은 사실과 어긋나므로 조건부 정정 또는 원문 가드 추가가 필요하다.
- **재현 명령**: `python3 -I docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck.py` (`S2_NEW_FINDINGS_COUNTEREXAMPLES` `W1HV04_P2_01_*`).
- **권고**: (가) README §5·Q2 문구를 정확히 정정하거나, (나) `load_json_strict_twin_w1h` 에서 비영 십진 토큰이 `float()` 로 `0.0` 언더플로되는 경우를 거부하고 `r_gb` · `c1r_roll` · `ke_*` 를 이미 메모리에 파싱된 `twin` 으로 검증.

#### `W1HV04-P2-02` — G2 잔여: 빈 이름 출력 경로(`--out .` · `--out /`)에서 `EVAL_W1H` 및 `RUN_TAU2_16` 거부 경로가 `_OutputWriteFailed` 를 우회해 `ValueError` traceback(`rc=1`)으로 비정상 종료
- **위치**: `scripts/suyoung_3d_wave1h.py` L2012–2016(`_detail_path`), L2663 & L2676(`_cli_eval`), L2787(`_run_command_w1h` `RUN_TAU2_16` 거부 경로).
- **근거**: `[직접 재현]` (`verify_w1h_v04_recheck.py` `S2` `W1HV04_P2_02_*`).
- **반례 · 기대값 vs 실제값**:
  - `EVAL_W1H ... --run-id r1 --out .` (또는 `--out /`) 및 `RUN_TAU2_16 --arm w1h_m3_mu25_v0025_14c_s101 --npz absent.npz --out .` (또는 `--out /`) 실행. (대조: `VERIFY_REUSE ... --out .` 는 `rc=2`, `OUTPUT_WRITE_FAILED`, 빈 `stderr` 로 정상 처리.)
  - **기대값 (G2 규격)**: `rc = 2`, `stdout = OUTPUT_WRITE_FAILED` 고정 코드 JSON, `stderr = ""` (traceback·경로 없음).
  - **실제값**: `Path(".").with_name(...)` 가 `_write_json_out_w1h` 밖에서 호출(`_cli_eval` 은 L2663 실패를 L2670 이 잡은 뒤 L2676 에서 `_detail_path(out)` 을 다시 호출)되어 **`rc = 1`, `stdout = ""` (0 B), `stderr` 에 스크립트 절대경로가 포함된 `Traceback` 과 `ValueError: PosixPath('.') has an empty name`** 출력.
- **비차단 사유**: `A-7` 운영 절차의 출력 경로는 `post_v04/eval_w1h.json` · `post_v04/t16_*.json` 등 파일 이름이 있는 경로이며, 판정·보고 숫자에 영향이 없다.
- **재현 명령**: `python3 -I docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck.py` (`W1HV04_P2_02_*`).
- **권고**: `_detail_path` 및 `a.out.with_name(...)` 호출에서 `ValueError` 를 잡아 `_OutputWriteFailed("ValueError")` 로 변환.

#### `W1HV04-P2-03` — Python 3.14 호환성: `argparse.ArgumentParser()` 의 색상 감지(`sys.stdout.isatty()`)가 닫힌 `io.StringIO` 에서 `ValueError` 를 발생시켜 공식 회귀 시험 `test_52` 가 Python 3.14 에서 실패(`rc=1`)
- **위치**: `scripts/suyoung_3d_wave1h.py` L2683(`_build_parser_w1h`), L2814–2819(`main`); `scripts/test_suyoung_3d_wave1h.py` L2551–2561(`test_52`).
- **근거**: `[직접 재현]` (`test_suyoung_3d_wave1h.py` fast & `W1H_HEAVY=1`, `verify_w1h_v04_recheck.py` `W1HV04_P2_03_CLOSED_STRINGIO`).
- **반례 · 기대값 vs 실제값**:
  - Python 3.14.10 환경에서 요청서 §4 공식 시험 명령 `python3 -I scripts/test_suyoung_3d_wave1h.py` 및 `W1H_HEAVY=1 python3 -I scripts/test_suyoung_3d_wave1h.py` 실행.
  - **기대값**: 빠른 시험 `57 OK + 2 skipped (rc=0)`, 무거운 시험 `59/59 OK (rc=0)`.
  - **실제값**: `test_52_output_write_failure_is_a_fixed_code` L2561 **`AssertionError: 'ValueError' is not None` (`rc = 1`)** — Python 3.14 `argparse.ArgumentParser.__init__` 이 `main()` 의 `try:` 진입 전에 `_colorize.can_colorize()` → `file.fileno()` (`UnsupportedOperation`) → `file.isatty()` 를 호출해 닫힌 `io.StringIO` 에서 `ValueError: I/O operation on closed file.` 가 탈출함 (반면 실제 POSIX 서브프로세스 `1>&-` 에서는 `os.isatty(1)` 이 `False` 를 반환해 `rc=2`, `OUTPUT_WRITE_FAILED` 정상 통과).
- **비차단 사유**: 계산 서버 환경은 Python 3.10.20(`argparse` 색상 미도입)이며 실제 POSIX `1>&-` CLI 에서도 Python 3.14 까지 정상(`rc=2`) 동작한다. 다만 Python 3.14 환경에서 공식 시험 스위트가 실패하므로 차기 수정이 바람직하다.
- **재현 명령**: Python 3.14 에서 `python3 -I scripts/test_suyoung_3d_wave1h.py` 또는 `python3 -I docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck.py` (`W1HV04_P2_03_CLOSED_STRINGIO`).
- **권고**: `_build_parser_w1h` 에서 Python 3.14+ 인 경우 `color=False` 를 전달하거나, `main()` 에서 `_build_parser_w1h()` 까지 `try` 로 감싸고 `test_52` 를 프로세스 내 `sys.stdout` 쓰기 실패 모의와 병행.

### 4-3. 새 P3 (세부 보강 · 비차단 — 2건)

- **`W1HV04-P3-01`** (`scripts/suyoung_3d_wave1h.py` L2019–2035 `_json_safe`): G1 에서 파이썬 API 가 유효 `Decimal` 행 값(`Decimal("4.59")`)을 허용하도록 열었지만, `_json_safe` 에 `Decimal` 분기가 없어 `detail_sink` 를 `_write_detail_json` 으로 직렬화할 때 `Decimal` 값이 문자열 `"Decimal"` 로 치환된다 `[직접 재현]` (`W1HV04_P3_01_JSON_SAFE_DECIMAL`). CLI 경로는 통과 후 `float` 객체를 넘기므로 CLI 에는 무영향.
- **`W1HV04-P3-02`** (`scripts/suyoung_3d_wave1h.py` L1399–1474 `check_reuse_binding_w1h`): G4 는 14c `t16` 의 `w1h_window["rule"] == "own_window_each_arm"` 을 강제하지만, `RUN_TAU2_16` 이 12c `recomputed_t16` 에도 기록하는 `w1h_window["rule"]` 은 `check_reuse_binding_w1h` 에서 검사하지 않아 `"intersect"` 가 `status = "OK"` 로 통과한다 `[직접 재현]` (`W1HV04_P3_02_RECOMP_WINDOW_RULE`). 12c `window_box` 와 16개 오프셋이 봉인 Stage 1 `t16` 과 1:1 대조되므로 수치·판정 영향 없음.

---

## 5. 닫힌 항목 · 닫지 않은 항목 · 열지 않은 자료 · 실행한 명령

- **닫힌 항목**:
  - `W1HGC-P101` (G1, 지정 행 범위: 14c `t16` 오프셋 · 14c 영수증 `voxel_load` · 12c 재계산 오프셋 원문 십진 검사, 범위 밖 지수 거부, API `Decimal` 자체 자릿수 & `str`/`Fraction` 거부 & `rows_pass` 게이팅, 봉인 1F 128 + 1G 54 행 0오류), `W1HGA-P201` (G3, API 채택 도구 = 실행 중 도구), `W1HGA-P301` (G4, 14c `w1h_window.rule`);
  - `W1HGC-P201` (G2, 핵심 실패 경로 — 상위 일반 파일 · 상세 디렉터리 · POSIX `1>&-`);
  - 잠긴 생산자 3 · 동결 1G 도구 · 봉인 1F/1G 자료 0바이트 무변경, `preregistration_draft.md` `A-7` 무삭제(+2/-0), 동결 1G 시험 `20/20`, 지난 회차 Codex `verify.py` `27/27` 일치, `W1H_HEAVY=1` 의 무거운 시험 `test_16`/`test_16b` 통과, `Q1`/`Q3`(원칙)/`Q4` 수용.
- **닫지 않은 항목 (범위 밖 · 조건 · 알려진 한계)**:
  - 조건부 정정/선택 대상: `W1HV04-P2-01` (Q2 비-행 포괄경계 뒤집힘 및 증거 README §5 "44곳 · 0건" 주장 정정 또는 가드 추가);
  - 비차단 알려진 한계: `W1HV04-P2-02` (`--out .`/`/` 빈 이름 `ValueError`), `W1HV04-P2-03` (Python 3.14 `test_52` 실패), `W1HV04-P3-01`, `W1HV04-P3-02`;
  - 범위 밖 `[미확인]`: 이번 회차 타 창(Codex) 판정, 리포 밖 서버 블록 v0.4, 실제 GPU `14c` 실행 및 `.npz` 상태 파일, 서버 Python 3.10.20 환경 재현.
- **열지 않은 자료 (엄수)**: 이번 회차 타 창(Codex) 판정문·증거, `Rint σ` (`verdict_results.json`), `W_ad` 23런 ③ 판정, 트랙 B 12-07 54런 결과, Stage 2B 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`, Wave 1H 14c 결과(리포에 없음). 계산 서버 접속 0건 · 잡 발사/취소 0건 · 잠긴 파일 변경 0건 · GitHub push 0건.
- **실행한 명령**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` 및 `git checkout -b agy/review-w1h-v04-recheck-1216 e61f54f08163829ade7f54cc5fb549c69eee6746`
  2. `git diff --stat 5c14c273d HEAD -- scripts docs/data`, `git diff --name-status ab735a239 HEAD -- docs/data`, `git diff 5c14c273d HEAD -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`, `git show --stat 0013569cb`, `git show --stat 4511291f2`
  3. `sha256sum` 6종 (`suyoung_3d_wave1h.py`, `test_suyoung_3d_wave1h.py`, `suyoung_3d_wave1g.py`, `suyoung_3d_am_benchmark.py`, `suyoung_3d_stage4_dev.py`, `additives.py`)
  4. `python3 -I scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `v0.4`, `plan_sha256` 1e015cefaa08…)
  5. `python3 -I scripts/test_suyoung_3d_wave1h.py` (Python 3.14.10: `56/57 OK`, `2 skipped`, `1 FAIL: test_52 L2561`, `rc=1`)
  6. `W1H_HEAVY=1 python3 -I scripts/test_suyoung_3d_wave1h.py` (Python 3.14.10: `58/59 OK`, `test_16`/`test_16b` 통과, `1 FAIL: test_52 L2561`, `rc=1`, `115.7 s`)
  7. `python3 -I scripts/test_suyoung_3d_wave1g.py` (`20/20 OK`, `2.673 s`)
  8. `python3 -I docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (`rc=0`, 27/27 행 `posix/legacy.stdout` 일치)
  9. `python3 -I docs/reviews/agy_w1h_v04_recheck_evidence_20261216/verify_w1h_v04_recheck.py` (2회 연속 실행 `RUN1 == RUN2`, `3,682 B`, sha256 0635dfa3d8bcd679228793eb4a18289c42f7da5de5bd3c6898a6e78d0ade1dcf · `VERIFY_W1H_V04_RECHECK_ALL_OK`)
