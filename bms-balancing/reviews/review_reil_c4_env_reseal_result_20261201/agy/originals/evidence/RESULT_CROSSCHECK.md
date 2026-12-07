# REIL-C4ENV-RESEAL-RESULT 독립 원자료 대조 요약 (`c3275278d704a6f36ca68af739dc5cdd0d5eec14`)

> 모든 대조는 제공 프로그램의 실행·import 없이 stdlib 전용 읽기 스크립트와 읽기 전용 `git` 명령만으로 수행했다.

## 1. 옛 봉인(`20261013`) vs 새 봉인(`20261124`) 11파일 독립 대조

- **바이트 완전 동일 (8파일):** `COBYQA_OPTIONS.json` (`2,823 B`, `0317d11b…`), `SOBOL_PHASE_A.json` (`2,641 B`, `88765472…`), `sobol_*.npy` 6파일(각 `2,176 B`).
  - `.npy` 6파일 모두 stdlib로 헤더(`<f8`, C-order, `(64, 4)`) 파싱 후 2,048 B raw payload SHA-256 독립 재계산 → `SOBOL_PHASE_A.json` `raw_float64_le_sha256` 및 보고서 §3과 100% 일치.
- **`PROFILE.json` (`2,728 B`, `4fd9d29e…`):** 재귀 키 diff 결과 정확히 2키만 변경 — `python.version` (`3.11.17`→`3.11.18`), `python.build` (`["main", "Oct  1 2026 15:41:07"]`→`["main", "Oct 26 2026 15:28:55"]`). 옛 JSON에 두 값만 치환해 `json.dumps(sort_keys=True, indent=1) + "\n"` 재직렬화 결과 새 파일과 바이트 일치. BLAS/LAPACK (`numpy` scipy-openblas `0.3.31.188.0`, `scipy` scipy-openblas `0.3.30`) 완전 동일. `platform`은 `Linux`/`x86_64`/`glibc 2.39`(커널 세부 빌드 문자열 미고정).
- **`REIL_C6.lock.txt` (`4,117 B`, `d550457a…`):** 42행 중 5행만 변경 — L4 `#@ python "3.11.17"`→`"3.11.18"`, L16 `cffi==2.1.1`, L22 `fonttools==4.66.1`, L27 `numpy==2.4.6`, L32 `pip==24.0`의 `record-sha256`. 나머지 `#@` 헤더 8줄 및 26개 배포판 줄 바이트 동일. 30개 배포판 전부 `evidence/reil_c4_env_20261124/09_records/*.RECORD`의 universal-newline UTF-8 SHA-256 재계산 값과 일치.
- **`MANIFEST.json` (`954 B`, `44e7900e…`):** `PROFILE.json`·`REIL_C6.lock.txt` 2항목만 변경, 10항목 모두 새 봉인 파일 실제 SHA-256과 일치.

## 2. 10월 vs 이번 RECORD 34파일 독립 행 단위 대조

- **과학 30 (`09_records/`):** 30파일, 26파일 바이트 동일, 4파일 변경(`cffi-2.1.1`, `fonttools-4.66.1`, `numpy-2.4.6`, `pip-24.0`), `12,489`행(`7,188` 해시·`5,301` 비해시), 변경 11행 = wrapper 10행(cffi 1·fonttools 4·numpy 2·pip 3, 길이 불변) + 선언 1행(`pip/_vendor/certifi/cacert.pem` `eU0Dn_3y…` `281617`→`EtCzPV1H…` `273525`).
- **시험 도구 4 (`09_test_tool_records/` vs 10월 `10_test_tool_records/`):** 4파일, 2파일 바이트 동일, 2파일 변경(`pygments-2.21.0`, `pytest-9.1.1`), `909`행(`469` 해시·`440` 비해시), 변경 3행 = wrapper 3행(pygments 1·pytest 2, 길이 불변).
- **합계:** 34파일, 28파일 바이트 동일, `13,398`행(`7,657` 해시·`5,741` 비해시), 줄 수 및 CRLF/LF 줄끝 100% 보존, 변경 14행 전부 허용 집합 안.
- **`09a_records.json` / `09b_seal.json` 결속:** 34개 `new_raw_sha256` 전부 보존 원문 일치, `hashed_rows_checked` 합 `7,657`, `wrapper_rows_changed = 13`, 설명된 충돌 1건(`science/about-time-4.2.1.RECORD` `../../../LICENSE`, 디스크=`alive-progress` `1,084 B`), `files_not_in_any_record = 0 / 0`, `adoption_hold = false`, `09b_seal.json` `records_report_sha256` = `sha256(09a_records.json)` (`73fad19d…`).

## 3. 실행 기록 86 + 커밋 뒤 관측 9 + C4-A v4 전수 대조

- **커밋 결속:** 승인 블록 도입 커밋 유일(`0e0e9145…`), 실행기 커밋 `1b0ce104…`(부모=`0e0e9145…`, 97파일 = 새 봉인 11 + 기록 86, 전부 `A`), 커밋 뒤 관측 `1b5865d6…`(9파일).
- **사본·precheck 일치:** `00_runner.py`·`00_harness.py`·`00_runner_vs_oct.diff`(`c382ee7a…`)·`00_precheck_before_t0/*`=`harness_precheck/*` 모두 바이트 일치. `precheck` 문제 0·`1.628 s`·`stderr 0 B`.
- **12개 자식 단계 `*.meta.json`:** 모든 `argv`/`cwd`가 요청서 v3 §2-2와 일치, `rc = 0`, `timed_out = False`, `group_survivors_killed = False`, `kill_unconfirmed = False`, `stderr.log` 전부 `0 B`, `CA 3`·`PIP_CONFIG_FILE`·`비밀 15` 제거(`PY_NAMES` 0), `08_check.stdout.log = 'check OK'`, `Downloading` S2 56(메타 28+whl 28)·S3 8(4+4)·URL 0.
- **경계 기록:** `00_porcelain_start.txt` 0줄, `10_porcelain_end.txt` 69줄(`97 - 26 *.log - 2` 정확 일치), `10_end.json`(`PRE_COMMIT`, `PENDING`, `+38.475 s`, `stopped=None`, `protected_changed=[]`) ↔ `11_after_commit.json`(`10_end_json_sha256` 일치, `ok=True`, `changed_files_match=True`, S10 `0.309 s`, 전체 `38.668 s`, 디스크 `556,220,297 B`, `protected_changed=[]`) ↔ `harness_run/outer_return.json`(`rc=0`, `38.776 s`, `sweep.found=[]`, `stderr 0 B`) ↔ `after/README.txt` 8개 해시 전부 일치.
- **비밀값 패턴 스캔:** 봉인 11 + 기록 86 + 커밋 뒤 9 합계 106파일 전수 스캔 적발 **0건**.
- **C4-A v4 (`85e148b4…`, 563행) 전수 스캔:** 옛 봉인/환경 특정 식별은 L318(`4f120948…`)·L458(`봉인된 venv (C4-ENV identity)`) 두 곳뿐이며 `REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` 인용과 문자 단위 일치.
