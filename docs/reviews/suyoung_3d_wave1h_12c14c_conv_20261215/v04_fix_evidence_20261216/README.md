# 수영 3D Wave 1H 도구 v0.4 고침 증거 (12-16 · W1H-FIX2-RECHECK-1216 → v0.4)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0.
- **근거**: 두 창 판정 (Codex `docs/reviews/codex_review_w1h_fix2_recheck_20261216.md` HOLD · agy `docs/reviews/agy_review_w1h_fix2_recheck_20261216.md` GO · Antigravity 표지) · 대조 · 고침 계획 `docs/reviews/rebuttal_compare_w1hfix2_20261216.md` §4 G1–G4 (1저자 12-16 *"권고대로해"*).
- **바탕** = `e9ec5c459`.  커밋 넷 (제목 앞 낱말): 'Tests first: Wave 1H tool v0.4 …' → 'Wave 1H tool v0.4: …' → 'Registration 8-A A-7: …' → 이 문서와 요청서.  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.3 `800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352` → **v0.4 `7979f812668d450f91f5f2a7f501f5d9f11db04851f6d65adda868bf40fdd474`** · 시험 `scripts/test_suyoung_3d_wave1h.py` v0.3 `14aed867…` → 시험 먼저 커밋 `5cb6094af658136fa1c41039df85bfd9cfde3467a5275fea0ab718820b83df51` → 고침 커밋 `2916b45752b3dc9f3db89ee916a6c7921d249b5aa3aee64ce666e1dfdf209e5f` · 계획 sha256 (`--check-w1h`) v0.3 `d1e5f40b…` → **v0.4 `1e015cefaa0867b24faaff6dc261e0d680275d5e6ffeb4e7c9940b50da3e7142`** (Python 3.11.18 과 3.13.18 에서 같음) · 사유 허용 목록 범위 17 · 코드 654 → 702.

## 1. 시험 수

| 도구 판 · 시험 판 | 환경 | 결과 |
|---|---|---|
| v0.3 + 새 시험 (시험 먼저 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 59 · 실패 5 (test_50–54) · 오류 0 · 건너뜀 2 (무거운 둘) |
| v0.4 + 시험 (고침 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 59 · OK · 건너뜀 2 |
| v0.4 + 시험 (고침 커밋) | Python 3.13.18 · NumPy 2.5.3 | Ran 59 · OK · 건너뜀 2 |
| v0.4 `W1H_HEAVY=1` (한 번) | Python 3.11.18 · NumPy 2.4.6 | Ran 59 · OK (97.652 s) |
| 동결 Wave 1G 시험 | 두 환경 | 20/20 |
| `--check-w1h` | 두 환경 | `CHECK_W1H_OK` · `v0.4` · 생산자 핀 참 · 계획 sha256 같음 |
| pyflakes (도구 · 시험) | Python 3.11.18 | 경고 0 |

- v0.3 에서 새 시험이 실패한 이유 (옳은 이유인지 본 것): test_50 = 원문 `4.5899999999999998` 이 `GO` (기대 `TECH_ERROR`) · test_51 = API `Decimal('4.5900000000000001')` 이 `GO` · test_52 = 출력 상위 경로가 일반 파일일 때 `RUN_TAU2_16` rc 1 (기대 2) · test_53 = API 채택 도구 sha `'0' * 64` 가 `GO` · test_54 = 창 기록 규칙 `intersect` 가 `GO`.  다섯 모두 첫 반례에서 멈췄다.
- 서버 판 (Python 3.10.20 · NumPy 1.26.4) 은 이 컨테이너에 없다 — 두 번째 환경은 3.13.18 · 2.5.3 으로 돌렸다 (설치 없음).  ⛔ 정정 12-16 (v0.5 조수) — 이 컨테이너의 오프라인 uv 캐시에 서버 판이 있었다 · v0.5 는 그 판으로도 시험함 (`docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/README.md`).
- 시험 먼저 커밋은 시험 파일에 285 줄 더함 · 0 줄 지움 (기존 시험 · 고정물 무변경).  고침 커밋의 시험 변경 (46 줄 더함 · 7 줄 지움) 은 모듈 설명 3 줄과 새 test_50–52 안뿐 (§3 의 변이 시험 보탬) — v0.3 시험 파일 기준으로 지운 줄 0.

## 2. 고침 ↔ 시험 ↔ 원장

| # | 원장 (바깥 ID) | v0.4 | 시험 |
|---|---|---|---|
| G1 | W1HGC-P101 (Codex H2F-P101 · P1) · W1HFC-P101 · W1HPC-P101 잔여 | `EVAL_W1H` 가 JSON 입력마다 바이트를 한 번 읽어 같은 글을 두 번 푼다 (`load_json_strict_twin_w1h`: float 객체 + 십진 쌍둥이 `parse_float=Decimal`) · 쌍둥이의 관통 · 수렴 행 (`t16` offsets · 수신 `voxel_load`) 에서 `τ²` · `φ` · `σ` 의 소수 자릿수 (말단 0 제외 · 지수 표기 허용 · 계수 튜플로 셈 = 큰 지수도 계산 없음) 가 4 · 5 · 6 을 넘으면 그 역할의 입력 오류 `row_storage_raw_off_precision` (양 관문 `TECH_ERROR`) · 그 파일은 더 가지 않는다 (해석 실패 파일과 같게 · 그 파일에서 숫자를 만들지 않음) · 십진으로 담을 수 없는 토큰 (float 가 0.0 으로 읽은 것) = `json_decimal_out_of_range` · API: `Decimal` 값은 제 자릿수로 (float 변환 전) · `str` · `Fraction` 은 저장 수가 아님 · 저장 규칙을 통과한 행만 동결 수송 계산으로 (통과 못 하면 그 짝의 `rel` 계산 안 함) | test_50 (Codex 처방: H1 offsets 45900 ± · 봉인 G1 · 토큰 `4.5899999999999998` · `4.5899999999999990` 거부 · `4.59` · `4.5900` · `459e-2` · `4.59000000` = `GO/GO` · `4.5899` = 수송 `SCIENTIFIC_HOLD` · 14c 수신 `voxel_load` · 12c 재계산 · 범위 밖 토큰) · test_51 (API: Decimal · Fraction · str · 직접 함수 · `1E-999999999999999999`) |
| G2 | W1HGC-P201 (Codex H2F-P201 · P2) · W1HPC-P203 잔여 (stderr) | 출력 (기록 파일 · 상세 기록 · 콘솔) 쓰기 실패 = `main()` 최외곽에서 고정 코드 기록 하나 (`status OUTPUT_WRITE_FAILED` · `output_write_failed[:<형>]` · rc 2) · stderr 비어 있음 · 경로 · traceback 없음 (콘솔 자체가 실패하면 그 기록만 stderr 로) · `EVAL_W1H` 는 상세 기록을 먼저 쓴다 (상세 없이 공개 판정이 남지 않음) · `RUN_TAU2_16` 거부는 거부 표지를 먼저 (실패한 재시도가 입력 옆에 남음) · 예외 이름 목록에 `FileExistsError` 더함 | test_52 (상위 경로 = 일반 파일: `RUN_TAU2_16` · `EVAL_W1H` · `VERIFY_REUSE` · 보통 경로 대조 · `EVAL` 상세 경로가 디렉터리 → 공개 기록 없음 · `RUN_TAU2_16` 거부 상세가 디렉터리 → 거부 표지는 남음 · 성공 경로 쓰기 실패 · 닫힌 콘솔 → stderr 기록 · 기록은 계산된 그대로) |
| G3 | W1HGA-P201 (agy W1HFX2-P2-01 · P2) | API 에 준 채택 도구 묶음의 Wave 1H 도구 sha = 실행 중인 도구 파일 sha256 (CLI `verify_manifest_w1h` 와 같은 대조) · 아니면 `adopted_tools_not_running_tool:wave1h_tool_sha256` | test_53 (`'0' * 64` · 한 글자 돌린 64-hex · 결속도 · 실행 중 도구 대조 = `GO/GO`) |
| G4 | W1HGA-P301 (agy W1HFX2-P3-01 · P3) | 14c `t16` 의 `w1h_window["rule"]` = `own_window_each_arm` 정확히 · 아니면 `window_chain:w1h_window_rule_not_own` | test_54 (`intersect` · 빈 글 · `None` · 뒤 공백 · 대문자 · 키 없음 · 두 시드) |

## 3. 변이 시험 (새 관문 하나씩 끄기 · 리포 밖 사본 · 도구 파일은 매번 원바이트로 되돌림)

- 1 회: 17 개 중 13 개 잡힘.  못 잡은 넷 = M06 거부된 파일이 계속 감 · M09 말단 0 을 자릿수로 셈 · M12 콘솔 쓰기 실패를 고정 코드로 바꾸지 않음 · M14 `EVAL` 의 쓰기 실패를 일반 예외로 잡음.
- 그래서 고침 커밋에 그 넷을 잡는 보탬 (표지 'mutation-test addition'): test_50 (M06: 거부된 파일에서 수송 숫자 없음 = 상세 기록 `rel_tau2_geom16` `None` · 12c 재계산 거부면 결속 `reuse_binding_not_ok` / M09: 대조 토큰 `4.59000000`) · test_51 (M09: `Decimal("4.59000000")` · 말단 0 이 긴 `φ` · `σ`) · test_52 (M12 · M14: 닫힌 콘솔 → rc 2 · stderr 기록 · `eval.json` = 계산된 `GO/GO` 그대로 · 상세 있음).
- 2 회: 17 개 중 17 개 잡힘 (16 = 실패 · M03 `Fraction` 받음 = 오류).

| 변이 | 잡은 시험 (2 회) |
|---|---|
| M01 CLI 쌍둥이 자릿수 검사 끔 · M05 범위 밖 토큰 못 잡음 · M06 거부 파일 계속 감 · M07 수신 행 안 읽음 · M08 재계산 행 안 읽음 | test_50 |
| M02 Decimal 을 float 로 읽음 · M09 말단 0 셈 | test_50 · test_51 |
| M03 Fraction 받음 · M04 통과 못 한 행도 수송 계산 | test_51 |
| M10 최외곽 처리 끔 · M11 쓰기 실패 그대로 · M12 콘솔 실패 그대로 · M13 EVAL 공개 기록 먼저 · M14 EVAL 이 쓰기 실패를 일반 예외로 · M15 거부 상세 먼저 | test_52 |
| M16 실행 중 도구 대조 끔 | test_53 |
| M17 창 규칙 이름 검사 끔 | test_54 |

## 4. 두 창 증거 스크립트를 v0.4 에 다시 돌림 (리포 밖 사본 · 원 출력은 커밋하지 않음)

먼저 Codex `boundary.py` 를 고치지 않고 v0.3 사본 (`e9ec5c459` 의 `scripts/` + 리포 `docs`) 에서 돌려 판정 증거 `posix/boundary.stdout` 와 바이트 같음을 확인했다 (51 행 · sha256 `6ba336b2…` · stderr 0 B).  agy 원 출력 (2,329 B) 의 이 컨테이너 재현은 대조 문서 (`e9ec5c459`) 의 기록이다 — 이번에 v0.3 으로 다시 돌리지는 않았다.

사본에서 고친 곳 (v0.4 에서 돌리려고 · 판 낱말 · 지문 · 개수 고정값과 v0.3 결함을 단언하던 줄만):

- Codex `boundary.py`: ① `public_ok` 고정 낱말 `"v0.3"` → `"v0.4"` ② 같은 목록에 도구의 고정 낱말 `"PARTIAL_NPZ_NOT_CHECKED"` 더함 — v0.4 는 원문 자릿수가 어긋난 파일을 받지 않으므로 그 시드의 상태 파일을 읽지 않고 그 표지를 낸다 (v0.3 에서도 다른 입구 오류 때 나던 낱말).
- Codex `integer_check.py`: ① 읽을 `boundary.stdout` 경로를 환경 변수로 ② 끝 단언 `raw < 0 < parsed and rec["combined"]` (v0.3 결함을 단언) → `raw < 0 < parsed and not rec["combined"] and rec["result"] == ["TECH_ERROR", "TECH_ERROR"]`.
- agy `verify_w1h_fix2_recheck.py`: ① `REPO` 를 환경 변수로 ② 지문 두 줄 (도구 · 시험) 을 v0.4 값으로 ③ `tool_version == "v0.3"` → `"v0.4"` ④ 계획 sha256 을 v0.4 값으로 ⑤ 허용 목록 크기 `654` → `702` ⑥ S3 두 단언 (`both_go is True` = v0.3 결함 재현) → 판정 · 사유 출력.

### 4-1. Codex `docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/boundary.py` (사본 · v0.4 · rc 0 · 51 행 · stderr 0 B · 두 번 돌려 바이트 같음 · sha256 `0fcab652…`)

51 행 중 45 행은 v0.3 출력과 같다.  다른 6 행:

| 행 | 경우 | v0.3 | v0.4 |
|---|---|---|---|
| 2 | API `Decimal('4.5900000000000001')` | off `[]` · `GO/GO` | off `["tau2_bulk_fv"]` · `TECH/TECH` |
| 13 | 허용 목록 | 범위 17 · 코드 654 | 범위 17 · 코드 702 |
| 45 | 원문 `4.5899999999999990` | `TECH/TECH` · `s101_14c:row_storage_off_precision:t16_offset` · 범위 `FULL` | `TECH/TECH` · `s101_14c:t16:row_storage_raw_off_precision:t16_offset` · `s101:invalid_receipt_type` · 범위 `PARTIAL_NPZ_NOT_CHECKED` (파일을 받지 않음) |
| **46** | 원문 `4.5899999999999998` | **`GO/GO`** · rc 0 · 콘솔이 GO 와 같음 | **`TECH/TECH`** · rc 2 · `s101_14c:t16:row_storage_raw_off_precision:t16_offset` · `s101:invalid_receipt_type` |
| **49** | 쓰기 실패 `RUN_TAU2_16` (상위 = 일반 파일) | rc 1 · stdout 빔 · traceback · 표식 stderr | rc 2 · stdout = 고정 코드 기록 · traceback 없음 · 표식 없음 |
| **51** | 쓰기 실패 `EVAL_W1H` | rc 1 · stdout 빔 · traceback · 표식 stderr | rc 2 · stdout = 고정 코드 기록 · traceback 없음 · 표식 없음 |

같은 행 (45): API `4.59` (`GO / SCIENTIFIC_HOLD`) · `4.59000001` (`TECH/TECH`) · API 옛 run id 둘 (지정 `TECH` · 생략 `NOT_CHECKED`) · 등록 높이 넷 · 반층 셋 · CLI 정상 대조 (`FULL` · `GO/GO`) · 오래된 입력 16 · CLI run id 둘 · 실패 재시도 · 창 ULP 6 · TECH 공개 기록 · 처방 · `4.5899` (`GO / SCIENTIFIC_HOLD`) · `4.5900` · `459e-2` · `4.59` (`GO/GO`) · 보통 경로 쓰기 둘 (rc 2).

### 4-2. Codex `integer_check.py` (사본 · v0.4 의 `boundary.stdout` 를 읽음 · rc 0 · stderr 0 B)

세 줄의 정수 (4 자리 나머지 · 원문 차이 · 로더 뒤 차이) 는 판정 증거 `integer_check.stdout` 와 같다.  다른 것은 `4.5899999999999998` 줄의 보고 판정 하나: `GO` → `TECH_ERROR` (원문 차이 음수 = 문턱 미달 · 로더 뒤 차이 양수 · 이제 그 파일을 받지 않음).

### 4-3. agy `docs/reviews/agy_w1h_fix2_recheck_evidence_20261216/verify_w1h_fix2_recheck.py` (사본 · v0.4 · rc 0 · `VERIFY_W1H_FIX2_RECHECK_ALL_OK` · 두 번 돌려 바이트 같음 · 2,505 B · sha256 `8b43b719…`)

| 절 | v0.3 (원 출력 2,329 B) | v0.4 (고친 사본) |
|---|---|---|
| S0 | 지문 6 (v0.3) · `CHECK_W1H_OK v0.3` · 계획 `d1e5f40b…` · 빠른 시험 54 (건너뜀 2) · 1G 20 | 지문 6 (v0.4 값) · `CHECK_W1H_OK v0.4` · 계획 `1e015cef…` · 빠른 시험 59 (건너뜀 2) · 1G 20 |
| S1 | 무작위 25,000 오거부 0 · 1 ULP 차단 · 범위 17 · 코드 654 · 실제 1G 사유 13 목록 밖 0 · 높이 여유 넷 | 같음 (코드 702) |
| S2 | 정상 `GO/GO` · 지난 지적 5 + SELF-240 닫힘 | 같음 |
| **S3 W1HFX2-P2-01** | API 채택 `'0' * 64` → `GO/GO` | **`TECH/TECH`** · 결속 둘 `TECH_ERROR` · `adopted_tools_not_running_tool:wave1h_tool_sha256` |
| **S3 W1HFX2-P3-01** | `rule = 'intersect'` → `GO/GO` | **`TECH/TECH`** · `s101_14c:window_chain:w1h_window_rule_not_own` |
| S4 | CLI `FULL GO` rc 0 · HOLD 콘솔 = GO 콘솔 · run id 없음 · 옆 거부 기록 · 등록 차이 (`ab735a239..5c14c273d`) 삭제 0 · 대상 4 파일 위생 0 | 같음 |

### 4-4. 지난 회차 Codex `docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (고치지 않고 그대로 · v0.4 · rc 0 · 27 행 · stderr 0 B)

27 행 모두 Codex 가 v0.3 에서 낸 `docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/posix/legacy.stdout` 과 같다 (정수 구간 10,240 불일치 0 · 봉인 1F 128 · 1G 54 · 결속 124 칸 둘 · 필수 칸 320 · 정밀도 · 바닥 행 포함).

## 5. 요청 밖 확인 (리포 밖 · 커밋하지 않은 스크립트)

- 봉인 자료를 원문 십진으로: Wave 1G Stage 1 수신 셋 · `t16` 셋 (10c 하나 · 12c 둘씩) 과 Wave 1F `tau2_geom16_all8.json` 을 `load_json_strict_twin_w1h` 로 읽어 관통 · 수렴 행 전부 (1F 128 · 1G 54) 에 v0.4 자릿수 규칙 = 어긋남 0 · `raw_rows_off_precision_w1h` 가 읽는 행 (수신 `voxel_load` 3 + `t16` offsets 48 = 51) = 원문 검사 오류 0.
- 큰 값: 원문 `123456789012345678.1234` (4 자리 · float 가 자릿수를 잃음) → `TECH/TECH` (`row_storage_inconsistent:t16_offset` — 구간 규칙이 `φ ≤ 1` · `σ` 저장 자릿수로 `τ²` 크기를 묶는다) · `4.59E+0` · `0.000459E4` · `45900e-4` · 말단 0 5,000 개 = `GO/GO` · 그 뒤 1 = `TECH/TECH`.
- 기계 관문 (Q2 근거): 봉인 12c 두 시드의 `Φ` · `f_AM` · 압력 짝 넷 · 목표 압력 넷 · `KE` 경계 44 곳 주변 원문 토큰 179,916 개 — float 로 읽어 `GO` 인데 원문 십진값으로는 `HOLD` 인 경우 0.
  - ⛔ 정정 12-16 (두 창 반박 W1H-V04-RECHECK-1216 · `SELF-244`) — 위 44 곳은 엄격 `<` 경계뿐이다.  포괄 하한 `0 ≤ KE/W_ext` 를 빠뜨렸고, 원문 `-1e-324` (Codex) · `-1e-400` (agy) 이 float 로 `-0.0` 이 되어 `GO/GO` 가 난다 → 기계 칸도 원문 검사가 필요하다 (원장 `W1HHC-P101` · `W1HHA-P201` · 대조표 `docs/reviews/rebuttal_compare_w1hv04_20261216.md`).  이 줄의 0 은 Q2 근거로 쓰지 않는다.
- 닫힌 콘솔 (`>&-`): rc 2 · 고정 코드 기록이 stderr 로 · traceback 없음.

## 6. 잠긴 파일 · 바뀐 파일

- 잠긴 생산자 3 · 동결 1G = 바탕과 sha256 같음: `suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…` · `suyoung_3d_wave1g.py` `2ed364ec…`.
- 바뀐 파일 (바탕 `e9ec5c459` 부터) = 도구 (271 줄 더함 · 40 줄 지움) · 시험 (324 줄 더함 · 0 줄 지움) · 등록 (2 줄 더함 · 0 줄 지움 · A-7) · 이 문서 · 요청서뿐.  `docs/data/` 변경 0.
- 지난 리뷰 핀 `5c14c273d` 부터: `scripts/` 변경 = 도구 · 시험뿐 · `docs/data/` 변경 0.  그 앞 핀 `ab735a239` 부터 `docs/data/` 변경 = 코팅 C-0 회수 `docs/data/coating_stage3b0_c0_diag_20261215/` 13 파일 (모두 더함) 뿐 — 이 요청 밖.
- v0.4 7 줄 manifest (블록이 만들 것): 생산자 3 · 1G 도구 = 위 값 · 도구 `7979f812…` · 봉인 t16 `bf77851d…` (s101) · `5b82d2e6…` (s202) — v0.3 manifest 와 도구 한 줄만 다르다.

## 7. 남긴 것 · 한계

- CLI 에서 원문 자릿수가 어긋난 파일은 받지 않으므로 그 시드는 상태 파일을 읽지 않고 `check_scope = PARTIAL_NPZ_NOT_CHECKED` 로 적힌다 (판정은 `TECH_ERROR` · 다른 입구 오류와 같은 꼴).
- 원문 자릿수 규칙은 행 (`τ²` · `φ` · `σ`) 에만 건다.  다른 전정밀도 칸 (압력 · `Φ` · `f_AM` · `KE` · 집계) 의 원문은 보지 않는다 — §5 의 확인은 한 칸 관문의 경계가 등록 상수와 5 자리 봉인 12c 값이라는 데 기댄다 [추론 + 위 점검] (짝 평균 압력 관문은 한 칸 관문들이 통과하면 삼각 부등식으로 따라 통과한다 [추론]).
- 출력 쓰기가 실패해도 같은 경로에 이미 있던 옛 파일은 지우지 않는다 — A-6 · A-7 이 실행마다 새 폴더 (`post_v04/`) 를 쓰게 한다.  stdout 이 쓰는 도중 끊기는 경우 (파이프) 는 시험하지 않았다 [미시험 · 닫힌 stdout 은 위 §5].
- 무거운 시험은 Python 3.11.18 / NumPy 2.4.6 에서 한 번만 돌렸다.  서버 판 (Python 3.10.20 · NumPy 1.26.4) 은 이 컨테이너에 없다.
- 실제 14c 상태 파일 · GPU / CUDA 실행 · 서버 블록 = [미확인] (이 고침의 범위 밖) · VRAM 문구 (W1HPA-P201) · Windows 이식 (W1HPC-P203) = 지난 처분 그대로.
