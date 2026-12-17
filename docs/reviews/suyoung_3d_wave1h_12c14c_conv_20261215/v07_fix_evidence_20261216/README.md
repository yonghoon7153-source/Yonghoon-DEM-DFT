# 수영 3D Wave 1H 도구 v0.7 고침 증거 (12-16 · W1H-V06-RECHECK-1216 → v0.7)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0 · 네트워크 0.
- **근거**: 두 창 판정 (Codex `docs/reviews/codex_review_w1h_v06_recheck_20261216.md` HOLD · agy `docs/reviews/agy_review_w1h_v06_recheck_20261216.md` GO · Antigravity 표지) · 처분표 `docs/reviews/rebuttal_w1h_v06_disposition_20261216.md` §3 FIX-1–5 (1저자 12-16 *"권고대로해"* = §4 Q1 FIX-1–5 모두 · Q2 (가)).
- **바탕** = `4934665d8` (본 가지).  커밋 (제목 앞 낱말): 'Tests first: Wave 1H tool v0.7 …' → 'Wave 1H tool v0.7: …' → 'Registration 8-A A-10: …' → 이 문서 · 요청서.  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.6 `074ed2ce089fac8edff76bf43c99e48846cba60e9a6ea2de4b08abec3030066b` → **v0.7 `fcfa559fead96bd88b6beea67652a695c54a4f2063683b0c546976b6dbe99654`** (322 줄 더함 · 83 줄 지움) · 시험 `scripts/test_suyoung_3d_wave1h.py` v0.6 `bcb44639…` → 시험 먼저 커밋 `fbb8a97ce25bae08a73ed493fc53aca0a0c6cb6eeb40c7eb5b58b0ab2570dcb5` (445 줄 더함 · 0 줄 지움) → 고침 커밋 **`9506ab057ea9c6d8104a5367687627c5a862f0f68ff993e4fc855aee53ccdbf6`** (v0.6 시험 파일 기준 540 줄 더함 · 0 줄 지움 · 고침 커밋 안 = 100 줄 더함 · 5 줄 지움, 지운 5 줄 = 새 test_67 안 `ev` 의 네 줄 · 설명 한 줄) · 계획 sha256 (`--check-w1h`) v0.6 `77b8bf06…` → **v0.7 `9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56`** (Python 3.10.20 · 3.11.18 · 3.13.18 에서 같음) · 사유 허용 목록 범위 17 · 코드 723 그대로 (새 코드 없음 · `raw_number_type` · `unhandled_eval_exception:<형>` · `output_write_failed:AttributeError` · `output_write_failed:BlockingIOError` 는 v0.6 에 있음).

## 1. 시험 수

| 도구 판 · 시험 판 | 환경 | 결과 |
|---|---|---|
| v0.6 + 새 시험 (시험 먼저 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 74 · 실패 4 · 건너뜀 2 (test_66–69 · 각자 첫 반례에서 · 앞 시험 70 은 그대로 통과) |
| v0.7 + 시험 (고침 커밋) | Python 3.10.20 · NumPy 1.26.4 (서버 판 · 리포 밖 가상 환경) | Ran 74 · OK · 건너뜀 2 |
| v0.7 + 시험 (고침 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 74 · OK · 건너뜀 2 |
| v0.7 + 시험 (고침 커밋) | Python 3.13.18 · NumPy 2.5.3 | Ran 74 · OK · 건너뜀 2 |
| v0.7 `W1H_HEAVY=1` (최종 도구 · 시험 · `-W default`) | Python 3.11.18 · NumPy 2.4.6 | Ran 74 · OK (229.2 s) · 경고 0 |
| 동결 Wave 1G 시험 | 세 환경 | 20/20 |
| `--check-w1h` | 세 환경 | `CHECK_W1H_OK` · `v0.7` · 생산자 핀 참 · 계획 sha256 같음 |
| pyflakes (도구 · 시험) | Python 3.11.18 | 경고 0 |

- v0.6 에서 새 시험이 실패한 이유 (각자 첫 반례 · 옳은 이유): test_66 = 공식 CLI 입력 넷 (상태 파일 넷 · run id · manifest) 의 평가기 인자를 그대로 두고 H1 KE 만 Codex 의 `Reading('-1e-400')` (`__float__` 가 있는 NamedTuple) 으로 바꾼 API 호출이 GO/GO (기대 TECH) · test_67 = KE 의 float 하위 형 (특수 메서드 호출을 셈) 에 `__float__` 3 번 (기대 0) · test_68 = 읽는 쪽이 닫힌 stderr 파이프에서 `--bad` (버퍼) 종료 상태 120 (기대 2) · test_69 = `1>&-` 에서 `--help` 가 도움말을 stderr 에 쓰고 종료 상태 0 (기대 2 · 고정 기록만).  모든 하위 사례를 v0.6 과 v0.7 에서 하나씩 돌린 표 = §3.
- 고침 커밋의 시험 변경 = 새 시험 안뿐 (기존 시험 · 고정물 무변경): 같은 부류 하위 사례 하나 (고침과 함께 · test_67: 글 하위 형 = A-9 의 글 · 그 형 자신의 비교가 동결 검사 안에서 예외 → 그 짝 TECH · 기록은 돌아옴) · 변이 시험 보탬 (§4) · 모듈 설명.

## 2. 고침 ↔ 시험 ↔ 원장 (처분표 §2 · §1)

| # | 원장 (바깥 ID) | v0.7 | 시험 |
|---|---|---|---|
| FIX-1 | W1HJC-P101 (Codex H6-P101 · P1) · 재개방 W1HIC-P102 · W1HHC-P101 | API 기록의 값을 컨테이너를 들여다보기 **전에** `type()` 으로 읽는다 (`_value_kind_w1h`: `isinstance()` 는 객체 제 `__class__` 를 묻는다) — dict · list · tuple 은 **정확히 그 형**만 들여다봄 (`raw_number_errors_w1h`) · 글 = None · bool · str (str 하위 형 포함) · 수 = 정확히 `Decimal` · `int` · `float` · NumPy float64 (그 글이 그 값일 때 · v0.6 그대로) · 그 밖 = `raw_number_type` (float 전) → 그 짝은 더 가지 않음 (A-9: 과학 비교 · 상태 파일 검사 생략).  잡히는 것: tuple · list · dict 의 하위 형 (`__float__` 가 있는 NamedTuple = Codex `Reading` · `Printed`) · 제 `__class__` 로 tuple · str 을 흉내 내는 객체 · 정확히 str 이 아닌 dict 열쇠 · 제 안에 든 컨테이너.  보통 tuple · list 는 그대로 들여다보고 필수 칸 · 저장 자릿수 코드를 그대로 받는다 | test_66 (상태 파일 넷 · run id 를 갖춘 공식 입력의 KE 여섯 꼴 · 정확한 수송 동률 5.10 : 4.59 의 여섯 꼴 · 지난 회차 반례 회귀 · 12c 결속 셋 · 대조 `0` · `Decimal('-1e-400')` · 보통 tuple · 4.59 · NumPy float64 · `Decimal('4.5900')`) |
| FIX-2 | W1HJC-P201 (Codex H6-P201 · P2) · W1HJA-P301 (agy W1HV06-P3-01 · P3) | 형이 거부된 값은 더 읽지 않는다 — float · 글 · 비교 · 해시 없음 (`_stored_digits_ok_w1h` · `_gate_digits_ok_w1h` 가 종류를 먼저 봄: 관문 칸 = 형 코드만 · 수송 행 = '저장 값 아님' 으로만 적힘 = v0.4 이래 `Fraction` 과 같은 꼴 (test_51 그대로)) · 거부된 기록은 정확한 dict · list 로만 들여다봄 (`check_rows_storage_w1h(interval=False)`) · 반환용 완료 분류 = 분류기가 읽는 칸 (`status` · `verdict` · `reached_target` · `recontact_after_detach` · `detached` · `detach_stabilization_complete` · `recontact_event_count` · `nonfinite_count`) 이 이름 붙은 형일 때만 분류기를 부름 · 아니면 `TECH_ERROR` · 분류기가 예외여도 `TECH_ERROR` (`_completion_class_w1h`) · 보고 전용 탈압 상태 · 시드 교차 검사 (꾸림 해시 · 상태 지문) 는 이름 붙은 형의 값만 (`_unload_fv_status_w1h` · `_seed_cross_checks_w1h`) · 동결 검사 안에서 기록 값의 제 메서드가 예외면 그 짝 = `TECH_ERROR` (`unhandled_eval_exception:<형>` · CLI 와 같은 코드) · 기록 들여다보기 = 기록 크기에 선형 (경로 글을 실패한 값에만 만듦) ⛔ 12-17 정정 (DOC-1 · Codex H7-P302 · 등록 A-11): 고유 객체 수에 선형이 아니다 — 공유를 펼친 입력 크기와 만든 오류 경로 글 총길이에 비례 (`docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/README.md` §6) | test_67 (특수 메서드 호출 0 · object 배열 `10**400` · 상태 글 배열 · agy 의 `np.array([1, 2])` · str 을 흉내 내는 객체 · 꾸림 해시 · 상태 지문 배열 · 완료 분류가 여전히 읽히는 대조 둘 · 조회가 실패하는 dict 하위 형 넷 자리 · 글 아닌 열쇠 둘 · 제 안에 든 기록 · 글 하위 형 넷) |
| FIX-3 | W1HJC-P202 (Codex H6-P202 · P2) · W1HJA-P201 (agy W1HV06-P2-01 · P2) · 재개방 W1HIC-P202 · W1HHC-P201 | 처음 실패한 표준 스트림을 실패와 함께 넘김 (`_OutputWriteFailed.stream`) — 고정 기록은 그 스트림에 다시 쓰지 않고 다른 스트림에 · 실패한 스트림은 모두 조용히 함 (`_report_output_write_failure_w1h`) → 사용법 오류 + 깨진 stderr 파이프 = 종료 상태 2 (버퍼 · 비버퍼) | test_68 (주 해석기 · 하위 명령 해석기의 사용법 오류 여섯 × 버퍼 · 비버퍼 · 두 스트림 따로 깨짐 · 한 번 실패하는 콘솔 둘 · 대조) |
| FIX-4 | W1HJC-P301 (Codex H6-P301 · P3) | 문장만: "Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다" (이 문서 §9 · 요청서 §3) | — |
| FIX-5 | W1HJA-P202 (agy W1HV06-P2-02 · P2) | 시작 전에 닫힌 표준 스트림 (`sys.stdout` · `sys.stderr` = None) 은 글을 받지 않는다 — 해석기의 도움말 · 사용법 · 오류 글은 제 스트림으로만 (`_ArgumentParserW1H._print_message` 의 다른 스트림 대체 없앰 · `error()` 가 stderr 이 없으면 argparse 의 stdout 대체 전에 멈춤) · 제 스트림이 닫혔으면 고정 기록 (step `CLI` · rc 2 · `output_write_failed:AttributeError`) 만 다른 스트림에 · 둘 다 닫히면 rc 2 | test_69 (`1>&-`: `--help` · `-h` · `EVAL_W1H -h` · `RUN_TAU2_16 --help` · 무인자 / `2>&-`: 사용법 오류 넷 / 둘 다: 넷 / 대조 셋) |

## 3. 하위 사례 — v0.6 ↔ v0.7 (리포 밖 스크립트 · 같은 시험 고정물 · Python 3.11.18 · NumPy 2.4.6)

| 사례 | v0.6 | v0.7 |
|---|---|---|
| 공식 입력 넷 (상태 파일 넷 · run id · manifest) 의 평가기 인자 그대로 · H1 KE 만: `Reading('-1e-400')` · `Reading('0.0000001')` · `Printed('-1e-400')` · `__class__` 로 tuple 을 흉내 내는 객체 · `__float__` 가 있는 list · dict 하위 형 (6) | GO/GO · `FULL` · 상태 파일 4 번 읽음 | TECH · `raw_number_type` · `PARTIAL_NPZ_NOT_CHECKED` · 상태 파일 2 번 (s202 만) · H1 기계 검사 호출 없음 |
| 같은 자리 대조: `0` / `Decimal('-1e-400')` / 보통 tuple `('-1e-400',)` | GO/GO / TECH `raw_number_underflow` / TECH `required_field` (`FULL`) | 같음 |
| 수송 동률 (s101 5.10 : 4.59 = 10 %) 14c 한 행: `4.59` · `np.float64(4.59)` · `Decimal('4.5900')` (대조) | GO/SCIENTIFIC_HOLD | 같음 |
| 같은 행 `Printed('4.5900000000000001')` / `Printed('4.59')` | GO/GO / GO/SCIENTIFIC_HOLD | TECH · `raw_number_type` (+ `row_storage_off_precision`) |
| 같은 행 `Reading('4.5900000000000001')` | `ValueError` (평가기 예외) | TECH · `raw_number_type` |
| 같은 행 흉내 객체 · list · dict 하위 형 | TECH `row_storage_inconsistent` (−0.0 으로 읽음) | TECH · `raw_number_type` |
| 12c 결속 재계산의 C1R `rel_tau2_raw` = `Reading('1E-400')` · 흉내 객체 · list 하위 형 / `Decimal('0')` (대조) | **OK (결속됨)** / OK | TECH `recomputed:raw_number_type` / OK |
| 특수 메서드를 세는 float 하위 형: KE / 수송 행 | TECH · `__float__` 3 번 / 2 번 | TECH · 호출 0 |
| 수송 행 `np.array(10**400, dtype=object)` | `OverflowError` | TECH · `raw_number_type` |
| H1 `status` = `np.array(['PASS', 'PASS'])` · `np.array([1, 2])` (agy) · str 을 흉내 내는 객체 | `ValueError` · `ValueError` · `RuntimeError` | TECH · 완료 분류 h1 = `TECH_ERROR` (분류기 호출 없음) |
| r101 · r202 `pack_sha256` = 글 배열 | `ValueError` | TECH (그 12c 팔 `raw_number_type` · 시드 교차 비교 없음) |
| KE = 0 차원 배열 · `Decimal('-1e-400')` (완료 분류가 읽는 칸이 아님) | TECH · 완료 분류 h1 = PASS (읽음) | 같음 |
| H1 `tau2_geom16` · 한 행 · 탈압 기록 · 기록 전체 = 조회가 실패하는 dict 하위 형 / 여분 칸의 글 아닌 열쇠 · 최상위의 글 아닌 열쇠 | `RuntimeError` (평가기 예외) | TECH · `raw_number_type` · 기록 돌아옴 |
| 제 안에 든 기록 (`loop = []; loop.append(loop)`) | 끝나지 않음 (10 초에서 멈춤) | TECH · `raw_number_type` (즉시) |
| 글 하위 형 · 그 형 자신의 `__eq__` 가 예외: H1 `status` / r202 `pack_sha256` | `RuntimeError` (평가기 예외) | 그 짝 TECH · `unhandled_eval_exception:RuntimeError` |
| 글 하위 형 · 제 해시가 예외 (H2 상태 지문 / r202 상태 지문 = H1 의 것) | `RuntimeError` (평가기 예외) | 같은 값의 보통 글과 같은 판정 (GO/GO · 해시를 부르지 않음) / TECH `state_npz_sha256_not_distinct` |
| 사용법 오류 여섯 (`--bad` · `--no-such-option` · `EVAL_W1H --bad` · `EVAL_W1H --no-such-option` · `VERIFY_REUSE` · `RUN_TAU2_16`) · 깨진 stderr 파이프 · stdout 수집 | 버퍼 rc **120** · 비버퍼 rc 2 (stdout = 고정 기록) | 버퍼 · 비버퍼 rc 2 (stdout = 고정 기록) |
| `1>&-`: `--help` · `-h` · `EVAL_W1H -h` · `RUN_TAU2_16 --help` / 무인자 | rc 0 (도움말을 stderr 에) / rc 1 | rc 2 · stderr = 고정 기록만 (`output_write_failed:AttributeError`) |
| `2>&-`: `--bad` · `EVAL_W1H --no-such-option` · `VERIFY_REUSE` · `RUN_TAU2_16` | rc 2 · stdout = 사용법 줄 + 고정 기록 (JSON 아님) | rc 2 · stdout = 고정 기록만 (JSON) |
| 대조: `2>&-` `--help` / `1>&-` `--bad` / `1>&-` `--check-w1h` / 둘 다 닫힘 넷 | rc 0 / rc 2 (사용법은 stderr) / rc 2 (stderr = 고정 기록) / rc 2 | 같음 |

## 4. 변이 시험 (새 검사 하나씩 끄기 · 리포 밖 거울 사본 · 매번 새 사본 · 빠른 시험 전체)

- 1 회 (고침 첫 판 · 변이 28): 20 잡힘.  못 잡은 8 = 보고 전용 탈압 상태 (v0.6 꼴로 되돌림) · 시드 교차 비교의 형 확인 · 상태 지문을 정확한 str 로 복사 · 거부된 기록의 행 · 관문 칸을 보통 dict 로만 들여다보기 (둘) · 실패한 콘솔 스트림을 실패와 함께 넘기기 (둘) · 닫힌 스트림 건너뛰기.  → 'mutation-test addition' (test_67: 조회가 실패하는 dict 하위 형을 탈압 기록 · 한 행 · 기록 전체로 · 거부된 꾸림 해시 = 교차 비교 없음 · 해시가 실패하는 글 하위 형 상태 지문 / test_68: 쓰기 · 마지막 flush 가 한 번 실패하는 콘솔).
- 같은 때 도구 한 곳 고침: 통과한 기록의 행 검사는 v0.6 그대로 읽고 (`isinstance`), 거부된 기록만 보통 dict 로만 들여다본다 — 첫 판은 둘 다 보통 dict 로만 들여다봐서 v0.5 증거 `trace_gate_reads.py` (기록을 기록용 dict 하위 형으로 싸고 형 걸음을 건너뛰는 하네스) 에서 행 검사의 읽기 6 줄이 빠졌다 (판정 줄은 같음 · §6).
- 2 회 (최종 도구 · 시험 · 변이 28): 27 잡힘.  남은 하나 (M25 · 실패 기록에서 닫힌 스트림을 건너뛰지 않고 시도) = 그 시도가 같은 방식으로 실패하고 같은 결과 (기록은 다음 열린 스트림 · rc 2) — 동등 변이.

| 변이 (2 회) | 잡은 시험 |
|---|---|
| M01 컨테이너를 `isinstance` 로 걸음 · M02 종류의 컨테이너 판정을 `isinstance` 로 | test_66 · test_67 |
| M03 글 판정을 `isinstance` 로 · M04 열쇠 형 확인 끔 · M05 제 안에 든 컨테이너 확인 끔 · M08 완료 분류의 칸 형 확인 끔 · M09 완료 분류 예외 그물 끔 · M10 완료 분류의 보통 dict 확인 끔 · M11 탈압 상태 v0.6 꼴 · M12 교차 비교 형 확인 끔 · M13 교차 비교 예외 그물 끔 · M14 상태 지문 정확한 str 복사 끔 · M15 보통 dict 의 열쇠 확인 끔 · M16 짝 예외 그물 끔 · M17 · M18 · M19 거부된 기록을 `isinstance` 로 들여다봄 · M28 글 = 정확히 str 만 | test_67 |
| M06 저장 자릿수 검사가 거부된 값을 읽음 | test_51 · test_67 |
| M07 관문 자릿수 검사가 거부된 값을 읽음 | test_62 · test_67 |
| M20 처음 실패한 스트림 무시 · M23 해석기 실패에 스트림 안 넘김 · M24 콘솔 실패에 스트림 안 넘김 · M26 마지막 flush 실패에 스트림 안 넘김 · M27 해석 단계 실패에 스트림 안 넘김 | test_68 |
| M21 닫힌 스트림의 글을 stderr 로 · M22 `error()` 의 닫힌 stderr 확인 끔 | test_69 |
| M25 닫힌 스트림을 건너뛰지 않음 | (동등 · 남음) |

## 5. 두 창 증거 스크립트를 v0.7 에 다시 돌림 (이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · Codex 명령록 환경 변수 · `PYTHONUNBUFFERED` · `W1H_HEAVY` 뺌 · 원 출력은 커밋하지 않음)

| 스크립트 | 그대로 / 사본 | v0.7 결과 (v0.6 저장 출력 `codex_w1h_v06_recheck_evidence_20261216/posix/` · agy 출력 대비) |
|---|---|---|
| Codex `api.py` | 그대로 · rc 0 · stderr 0 · 두 번 돌려 바이트 같음 | 23 줄 가운데 12 줄 다름: 1 행 (판 · Python · NumPy) · `named-neg` · `named-neg-off-grid` · `named-round` (GO/GO · HOLD/GO · GO/GO → TECH `raw_number_type` · `PARTIAL` · 상태 2 번 · H1 기계 검사 없음 · 완료 분류 읽음) · `counted` (`float` 호출 3 → 0) · `status-array` · `pack-array` (`ValueError` → TECH 기록 · 상태 배열이면 H1 완료 분류 호출 없음) · `printed-4.59` (GO/HOLD → TECH) · `printed-4.5900000000000001` (GO/GO → TECH) · `array-overflow` (`OverflowError` → TECH) · `counted-row` (호출 2 → 0) · `extended-array` (행 코드 `row_storage_off_precision` 더함).  나머지 11 줄 (0 · 음수 · 정확한 음수 · 보통 tuple · 0 차원 배열 · `np.str_` 여분 칸 GO/GO · 정확 곱 둘 · `Decimal` 둘 · `np64`) 같음 |
| Codex `cli.py` | 그대로 · rc 0 · stderr 0 | 28 줄 가운데 3 줄 다름 = 깨진 stderr 버퍼 셋 (rc 120 → 2) · 나머지 25 줄 (최단 표기 대조 · JSON 토큰 11 · 입력 `/.` · 이름 없는 출력 24 · 비버퍼 셋) 같음 |
| Codex `audit.py` | 그대로 · rc 1 (기대대로) | 리뷰 핀 `3dcd5d45f` 의 지문 = 현재 파일 단언에서 멈춤 (도구 · 시험이 바뀜 · v0.6 감사 전용) · 앞 17 줄 (이력 단계) 같음 |
| agy `verify_w1h_v06_recheck.py` | 사본 (리포 밖 · 13 곳: 리포 경로 · 지문 둘 · 판 낱말 · 계획 sha · S3 의 v0.6 결함 단언 셋 (rc 120 · 도움말 rc [0,0,0,1] · `ValueError`) 과 그 출력 줄을 결과 기록으로 = 7 곳 · 끝 줄 낱말) · rc 0 | 30 줄 가운데 5 줄 다름 = 지문 · 판 · 계획 줄 · P2-01 (`process_rc=[2]`) · P2-02 (`1>&-` 도움말 rc [2, 2, 2, 2] · stderr = JSON · `2>&-` stdout 섞임 없음) · P3-01 (예외 없음 · TECH · 완료 분류 h1 `TECH_ERROR`) · 끝 줄.  나머지 25 줄 (지문 6/6 · 범위 · 3.14 색 · 깨진 stdout 12/12 · 수 규칙 15/15 · 봉인 · 생산자 JSON 133 거부 0 · 형 12/12 · 이름 10/10 · 기준 증거 셋 (`count_boundaries` · `trace_gate_reads` = 판 줄만 · 지난지난 회차 `verify.py` 같음) · 동결 1G 20/20) 같음 |

## 6. 지난 회차 증거 그대로 (같은 환경 · v0.6 저장 출력 대비)

| 스크립트 | v0.7 결과 |
|---|---|
| Codex v0.5 증거 `numeric_cases.py` | rc 0 · 42 줄 가운데 3 줄 다름: 29 행 (API KE `Fraction` · 관문 칸 자릿수 코드가 빠짐 = 형 코드만) · 41 · 42 행 (API 수송 행 `longdouble` · 0 차원 배열 `…0001` · 행 코드 `row_storage_off_precision` 이 더해짐 = '저장 값 아님') — 판정 (TECH/TECH) 같음 · 나머지 39 줄 같음 |
| `streams.py` · `prior.py probe` · `prior.py boundary` (사본: 판 낱말 `"v0.7"`) · 지난지난 회차 `verify.py` | 24 · 113 · 51 · 27 줄 모두 같음 |
| `binding.py` · `compare.py` | 판 줄 (+ 인터프리터 줄) 만 다름 |
| v0.5 증거 `count_boundaries.py` · `trace_gate_reads.py` | 첫 줄 (판) 만 다름 — 경계 토큰 225,016 (196,324 + 28,692) · 받아들인 뒤집힘 0 · 생산자 꼴 1,008 통과 · 판정 함수가 읽는 수 경로 · 읽는 함수 그대로 (§4 의 도구 한 곳 고침 뒤) |

## 7. 고친 함수의 HOLD 부류 직접 대조 (리포 밖 스크립트 · 입구 함수 · 평가기 전체)

- NaN · inf: `float('nan')` · `np.float64('nan')` = 수 (필수 칸 검사 몫) · `Decimal('NaN')` · `sNaN` · `-Infinity` = `raw_number_nonfinite` · 관문 자릿수 = 건너뜀 · 상태 지문 · 꾸림 해시의 `sNaN` 비교 예외 → 교차 검사 '같음' (닫힌 쪽).
- 넘침: `10**400` · `Decimal('1e400')` = `raw_number_out_of_range` · `Decimal('-1e-400')` = `raw_number_underflow` · object 배열 `10**400` = 읽지 않고 `raw_number_type` · 개수 칸 `10**400` = 완료 분류 `TECH_ERROR` (분류기 몫).
- 빈 것: `''` · `[]` · `()` · `{}` · 빈 열쇠 `''` = 그대로 (형 통과 · 다른 검사 몫).
- 중복 · 같은 내용: 공유된 하위 객체 (DAG) 는 거부하지 않음 · 제 안에 든 것만 거부 · 같은 꾸림 해시 (str · `np.str_`) · 같은 상태 지문 (str · `np.str_` · 해시 실패 글 하위 형) = 교차 검사가 잡음.
- 검사 전 정규화 · 유니코드 숫자 · 공백: `Decimal('٤.٥٩')` · `Decimal(' 4.59 ')` = 그 값 4.59 (`Decimal` 이 정규화 · 정확한 형) · 같은 글 `'٤.٥٩'` · `' 4.59 '` (str) = 글 (수 칸이면 필수 칸 · 저장 자릿수 거부).
- 하위 형: float · int · Decimal · list · tuple · dict · NumPy float64 하위 형 = `raw_number_type` · 특수 메서드 호출 0 (그 형에 있는 것 가운데 최대 15 가지를 셈 · test_67 의 float 하위 형은 22 가지) · str 하위 형 = 글 (호출 0) · `__class__` 흉내 (float · dict · int) = `raw_number_type`.
- 다른 판본: NumPy `float16` · `float32` · `longdouble` · 정수 · `bool_` · `bytes_` = `raw_number_type` · `np.str_` = 글 · Python 3.10.20 · 3.13.18 시험 · 실제 3.14.5 하네스 (§8).
- 크기: 20 만 겹 중첩 · 백만 원소 목록 = 0.5 · 0.6 초 (v0.7 첫 판의 경로 글 보관이 20 만 겹에서 메모리를 다 썼다 → 경로를 실패한 값에만 만들게 고침 · v0.6 꼴 경로 글과 같은지 = 길이 0–5 의 열쇠 3,906 꼴 · 무작위 기록 20,000 개에서 오류 목록 · 순서까지 같음).

## 8. 실제 Python 3.14.5 (리포 밖 하네스 · NumPy 없음 → 대역 (`unittest.mock`) 으로 도구 모듈만 읽음 · 수치 계산 0)

| 확인 | v0.6 | v0.7 |
|---|---|---|
| 사용법 오류 넷 × 깨진 stderr 파이프 (버퍼 / 비버퍼) | rc 120 / 2 | rc 2 / 2 (stdout = 고정 기록) |
| `1>&-` 도움말 셋 · 무인자 | rc 0 · 0 · 0 · 1 (도움말을 stderr 에) | rc 2 (stderr = 고정 기록만) |
| `2>&-` 사용법 오류 셋 | rc 2 · stdout = 사용법 + 기록 | rc 2 · stdout = 기록만 (JSON) |
| 대조 (`1>&-` `--bad` · `2>&-` `--help` · 둘 다 닫힘 셋) | rc 2 · 0 · 2 | 같음 |

- agy 가 3.14.10 에서 본 '비버퍼도 rc 120' 은 이 3.14.5 에서 재현되지 않았다 (v0.6 비버퍼 rc 2) — 환경 차 [추정] · v0.7 은 두 꼴 모두 rc 2.  3.14 + NumPy 의 공식 시험 전체 = [미확인].

## 9. 잠긴 파일 · 바뀐 파일

- **Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다** (FIX-4 · Codex H6-P301 문안): `suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…` · `suyoung_3d_wave1g.py` `2ed364ec…` = 바탕과 sha256 같음.
- 바뀐 파일 (바탕 `4934665d8` 부터) = 도구 (322 줄 더함 · 83 줄 지움) · 시험 (540 줄 더함 · 0 줄 지움) · 등록 (2 줄 더함 · 0 줄 지움 · A-10) · 이 문서 · 요청서뿐.  `docs/data/` 변경 0.
- v0.7 7 줄 manifest (서버 블록 · 리포 밖): 생산자 3 · 1G 도구 = 위 값 · 도구 `fcfa559f…` · 봉인 t16 `bf77851d…` (s101) · `5b82d2e6…` (s202) — sha256 값은 v0.6 manifest 와 도구 한 줄만 다르다 (경로 머리는 판마다).
- 서버 블록 v0.7 (리포 밖 · 가짜 Slurm 건식 시험만): 서버의 Wave 1H 잡 일곱 (1저자 12-16 sacct · 상태만) = v0.1 발사 블록의 잡 (412123 `w1h_h1` COMPLETED 0:0 · 412124 `w1h_h2` RUNNING · 412125 `w1h_r101` · 412126 `w1h_r202` COMPLETED 0:0 · 412127 `w1h_t16_h1` · 412128 `w1h_t16_h2` · 412129 `w1h_eval` PENDING JobHeldUser) — v0.3–v0.6 블록은 만든 적이 없고 v0.2 블록은 돌린 적이 없다.  블록은 맨 앞에서 이 일곱을 sacct (이름) · squeue (보류 사유) 로 다시 읽어 다르면 멈추고 (허용 = 412124 가 COMPLETED 0:0 로 끝남 · 보류 잡이 이미 취소됨), 보류 셋만 번호 · 이름 · 상태 · 사유 · 파티션을 다시 읽은 뒤 취소하며 (412124 와 다른 잡은 건드리지 않음), CPU 단계 넷을 새 폴더에 v0.7 로 다시 낸다 (r101 · r202 · t16 h1 = 의존 없음 · t16 h2 = 그 GPU 잡이 큐에 있을 때만 afterok:412124 · 끝난 잡에는 afterok 를 걸지 않음 · 옛 v0.1 r101 · r202 산출은 채택하지 않고 지우지도 않음 · A-7).  평가 = Codex GO 와 1저자 GO 뒤 따로 한 줄 (A-10).

## 10. 남긴 것 · 한계

- **글 칸의 str 하위 형** (`np.str_` 등) 은 A-9 · A-10 그대로 글로 받는다 — 그 형이 고친 비교 · 해시 · 글 메서드는 그 형의 것이다.  ⛔ 12-17 (v0.8 · 등록 A-11): 두 API 입구 (`evaluate_w1h_refine_12c_14c` · `check_reuse_binding_w1h`) 에서는 값으로 든 str 하위 형을 먼저 보통 글 사본으로 바꿔 읽는다 (열쇠는 v0.7 그대로 거부) — 그 형의 메서드를 부르지 않고 같은 글의 보통 기록과 같은 판정 (`docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v08_fix_evidence_20261217/README.md` §3 · §8) · 이 항은 그 밖 (안쪽 도우미를 직접 부를 때) 에만 남는다.  동결 검사가 그 비교를 부르다 예외면 그 짝 = `TECH_ERROR` (`unhandled_eval_exception`) · 예외 없이 다른 답을 주면 그 답대로 (신원 · 상태 글 칸) [추론: 숫자 칸에는 들어가지 못한다 — 필수 칸 검사 (`_is_finite_num` 이 글 거부) · 저장 자릿수 (글 = 저장 값 아님)].
- **API 호출자 문맥 인자** (`reuse_binding` · `reuse_inputs` · `input_errors` · `adopted_tools` · 경로 · RAM 덮어쓰기 · `detail_sink`) 는 기록이 아니라 호출자가 만든 값 (CLI 는 스스로 만든다) — 형 규칙 밖 · 잘못된 형이면 예외일 수 있다 (짝 안에서 읽는 것은 짝 그물이 `TECH_ERROR` 로 받음).
- 수송 행의 형 거부 칸 = 행 코드 `row_storage_off_precision` 이 함께 적힌다 (처분표 FIX-2 의 '건너뛴다' 는 '읽지 않는다' 로 구현 · 이유 = test_51 이 v0.4 이래 `Fraction` 행에 그 코드를 단언) · 관문 칸 = 형 코드만.
- 형이 거부된 팔의 보고 전용 탈압 상태 = `UNLOAD_FV_UNKNOWN_REPORT_ONLY` (기록이 dict 가 아니면 v0.6 처럼 `MISSING`) — TECH 이면 공개 기록에 실리지 않는다 (세부 기록만).
- 저장 자릿수 규칙의 범위 · 범위 밖 지수로 쓴 0 · `PARTIAL_NPZ_NOT_CHECKED` 설명 · 12c 재계산의 `w1h_window` 가 없을 때 · 출력 쓰기 실패 (rc 2 · 옛 파일 안 지움) · 입력 경로 정규화 · 사용법 오류 = argparse 그대로 (쓸 수 있으면) = v0.6 처분 그대로.
- Python 3.14: 실제 3.14.5 하네스 (§8) 와 흉내 시험 (test_58 · test_65) 만 · 3.14 + NumPy 공식 시험 = [미확인].  무거운 시험은 Python 3.11.18 에서 한 번.
- 서버 블록 v0.7 (리포 밖) = 이 컨테이너의 가짜 Slurm 건식 시험만 · 실제 서버 · GPU · 실제 14c 상태 파일 = [미확인] · VRAM 문구 (W1HPA-P201) · Windows 이식 (W1HPC-P203) = 지난 처분 그대로.
