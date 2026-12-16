# 수영 3D Wave 1H 도구 v0.6 고침 증거 (12-16 · W1H-V05-RECHECK-1216 → v0.6)

- **지위**: 조수 작성 · 시험 먼저 · 표지 그대로 (`DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result false` · `stage3_go false` · `three_dimensional_go false`).  14c 결과 열람 0 건 · 서버 접속 0 · 잡 제출 · 취소 0 · 새 시뮬레이션 런 0 · 네트워크 0.
- **근거**: 두 창 판정 (Codex `docs/reviews/codex_review_w1h_v05_recheck_20261216.md` HOLD · agy `docs/reviews/agy_review_w1h_v05_recheck_20261216.md` GO · Antigravity 표지) · 대조 · 고침 계획 `docs/reviews/rebuttal_compare_w1hv05_20261216.md` §4 FIX-1–6 (1저자 12-16 *"ㄱㄱ"* = v0.6 (시험 먼저) → 두 창 좁은 재확인 → CPU 재실행).
- **바탕** = `4cf7e7d66` (리뷰 핀 `c969bc0b7` 의 자손 · 그 사이 `scripts/` · `docs/data/` · 등록 무변경).  커밋 (제목 앞 낱말): 두 판정 반입 (`git am` 둘) → 'Records: W1H-V05-RECHECK-1216 two-window comparison …' → 'Tests first: Wave 1H tool v0.6 …' → 'Wave 1H tool v0.6: …' → 'Registration 8-A A-9: …' → 이 문서 · 요청서.  반입하면 커밋 번호가 바뀌므로 아래 sha256 으로 확인한다.
- **도구** `scripts/suyoung_3d_wave1h.py` v0.5 `d073bc51acdb5b17e464c8174a4211434d8b2f3a858af58fe60caa8533dc3af5` → **v0.6 `074ed2ce089fac8edff76bf43c99e48846cba60e9a6ea2de4b08abec3030066b`** (164 줄 더함 · 50 줄 지움) · 시험 `scripts/test_suyoung_3d_wave1h.py` v0.5 `05d34179…` → 시험 먼저 커밋 `2735517488b4f75dec2002d15d590247d84713aa7329c9e44e2d8fa3ef7817c5` (435 줄 더함 · 0 줄 지움) → 고침 커밋 **`bcb4463946058dd644924a8f38c249e53703df9acce42085b368fb57cd6a3afa`** (v0.5 시험 파일 기준 469 줄 더함 · 0 줄 지움) · 계획 sha256 (`--check-w1h`) v0.5 `54b21c27…` → **v0.6 `77b8bf06b609ae9008cd111ed5df73100d71420e4a0bc8805e0d4c25ee6f0bb7`** (Python 3.10.20 · 3.11.18 · 3.13.18 에서 같음) · 사유 허용 목록 범위 17 · 코드 723 그대로 (새 코드 없음).

## 1. 시험 수

| 도구 판 · 시험 판 | 환경 | 결과 |
|---|---|---|
| v0.5 + 새 시험 (시험 먼저 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 70 · 실패 5 · 오류 1 · 건너뜀 2 (test_60–65 · 각자 첫 반례에서) |
| v0.6 + 시험 (고침 커밋) | Python 3.10.20 · NumPy 1.26.4 (서버 판 · 이 컨테이너의 오프라인 uv 캐시로 만든 리포 밖 가상 환경) | Ran 70 · OK · 건너뜀 2 |
| v0.6 + 시험 (고침 커밋) | Python 3.11.18 · NumPy 2.4.6 | Ran 70 · OK · 건너뜀 2 |
| v0.6 + 시험 (고침 커밋) | Python 3.13.18 · NumPy 2.5.3 | Ran 70 · OK · 건너뜀 2 |
| v0.6 `W1H_HEAVY=1` (최종 도구 · 시험 · `-W default`) | Python 3.11.18 · NumPy 2.4.6 | Ran 70 · OK (150.7 s) · 경고 0 |
| 동결 Wave 1G 시험 | 세 환경 | 20/20 |
| `--check-w1h` | 세 환경 | `CHECK_W1H_OK` · `v0.6` · 생산자 핀 참 · 계획 sha256 같음 |
| pyflakes (도구 · 시험) | Python 3.11.18 | 경고 0 |

- v0.5 에서 새 시험이 실패한 이유 (각자 첫 반례): test_60 = 14c 수신 `w_ext_load` 정수 `1000000000000000100` 이 TECH (기대 GO) · test_61 = API 정수 같은 값 TECH · test_62 = API KE `np.array(Decimal('-1e-400'))` (0 차원) 가 GO/GO · test_63 = `RUN_TAU2_16 --out marker/.` 의 기록이 `REFUSED_INPUT_IDENTITY` (기대 `output_path_without_name` · 쓴 것 없음 · Codex `streams.py` 의 v0.5 출력 = 이웃 기록 둘) · test_64 = `--help` 버퍼 · 깨진 파이프 rc 120 · test_65 = 3.14 형식기 흉내에서 해석기 만들기가 `ValueError` (오류).  test_60 · 61 · 62 의 하위 사례를 v0.5 와 v0.6 에서 하나씩 돌린 표 = §3.
- 기존 시험 한 곳 고침 (시험 먼저 커밋): test_58 의 3.14 `ArgumentParser` 흉내 (`init_314`) 가 실제 argparse 가 `color` 를 받으면 넘긴다 — 실제 3.14 에서는 삼켜서 흉내가 제 탓으로 실패했다 (agy W1HV05-P2-01).  기대값 무변경 · 줄 더함만 (지운 줄 0).
- 고침 커밋의 시험 변경 = test_62 안 · 그 시험의 도움 클래스 둘 (`_TextInt` · `_PlainFloat`) · 모듈 설명뿐 (지운 4 줄 = test_62 설명 문장 · §4 의 좁힘).

## 2. 고침 ↔ 시험 ↔ 원장 (제안 ID · 대조표 §5)

| # | 원장 (바깥 ID) | v0.6 | 시험 |
|---|---|---|---|
| FIX-1 | W1HIC-P101 (Codex H5-P101 · P1) | JSON 정수도 소수 · 지수 표기와 같은 한 기준 (등록 A-8: 원문 값 = 그것이 되는 float64 의 최단 표기 값 · `_shortest_float64_code_w1h`) — v0.5 는 정수만 float 의 정확한 이진값과 비교했다 (`f == i`).  2^53 아래 정수 = 그 정수의 최단 표기가 자기 자신이라 변화 없음 · 신원 · 개수 칸의 정수 형 검사 (`grid` · 상태 파일 바이트 수 …) 는 따로 그대로 | test_60 (CLI · Codex 두 세쌍 · `10^23` ↔ `1e23` · `2^53+1` · 대조 `1` · `1.00` · `1e0` · 다른 칸 · 정수 형 검사 보존) · test_61 (API · 같은 값표 · 12c 결속) |
| FIX-2 | W1HIC-P102 (Codex H5-P102 · P1) | API 기록이 받는 값의 형을 명시: dict · list · tuple · str · bool · None 과 수 `Decimal` · `int` · `float` (정확히 그 형) · NumPy float64 (float 의 하위 형 · 같은 64 비트 값 · 그 글 (`str`) 이 그 값일 때) · 그 밖의 값 = `raw_number_type` (float 로 바꾸기 전 · 그 짝은 더 가지 않음): `np.longdouble` · `np.float32` · NumPy 정수 · `np.bool_` · 0 차원 · n 차원 배열 · `Fraction` · `complex` · bytes · 집합 · Decimal / int / float 의 하위 형 (그 `str()` · `float()` 이 다른 수일 수 있다).  → 행 검증 (자릿수 · 구간) 과 동결 정확 곱 (`str` 로 읽음) 이 같은 수를 읽는다 | test_62 (KE · 수송 동률 · 12c 결속 · NumPy 인쇄 옛 방식 · 대조) |
| FIX-3 | W1HIC-P201 (Codex H5-P201 · P2) | `--out` 을 글자 그대로 받아 (인자 해석기 `type=str`) 경로로 바꾸기 전에 마지막 경로 구분자 뒤 부분을 본다 — `''` · `.` · `..` (구분자로 끝나는 글 = `''`) = `output_write_failed:output_path_without_name` · rc 2 · 아무것도 쓰지 않음 · 세 명령 (`RUN_TAU2_16` · `VERIFY_REUSE` · `EVAL_W1H`) | test_63 (6 꼴 × 3 명령 · 파일 바이트 · 대조) |
| FIX-4 | W1HIC-P202 (Codex H5-P202 · P2) · W1HIA-P301 (agy W1HV05-P3-01 · P3) | 인자 해석기 (`_ArgumentParserW1H` · 하위 명령 해석기도 같은 형) 가 도움말 · 사용법 · 오류 글을 쓰고 바로 flush · 실패 = `_OutputWriteFailed` → `main()` 의 고정 코드 기록 (step `CLI` · rc 2) — v0.5 = argparse 가 쓰기 오류를 삼킴 (rc 0 · 1) · 버퍼에 남은 도움말이 argparse 의 `SystemExit` 뒤 인터프리터 종료 때 실패 (rc 120) · 쓸 수 있는 도움말 = rc 0 · 사용법 오류 = argparse 그대로 rc 2 | test_64 (`--help` · `-h` · `EVAL_W1H -h` · `RUN_TAU2_16 --help` · 무인자 × 버퍼 · 비버퍼 · 두 흐름 한 파이프 · 대조) |
| FIX-5 | W1HIA-P201 (agy W1HV05-P2-01 · P2) | 도움말 형식기 하위 클래스 (`_HelpFormatterW1H`: 실행 중 `HelpFormatter.__init__` 에 `color` 가 있으면 `False`) 를 모든 해석기에 (`formatter_class`) — 3.14 는 형식기를 `formatter_class(prog=…)` 로 해석기의 색 스위치 없이 만들고 형식기 자기 기본값 (켬) 이 `__init__` 에서 콘솔에 묻는다 | test_65 (3.14 형식기 흉내 · 어느 판에서나) · test_52 · test_58 (실제 3.14 에서 통과해야 할 것 = §6) |
| FIX-6 | W1HIC-P301 (Codex H5-P301 · P3) | 문장만: 원문 · 형 검사를 못 넘은 API 짝 = "해당 짝의 과학 비교와 상태 파일 검사를 생략한다. 반환용 완료 분류는 수행한다." (등록 A-9 · 요청서 · `_eval_pair_w1h` 주석) | test_62 끝 (그 짝의 기계 검사 호출 없음 · 완료 분류는 읽음 · `PARTIAL_NPZ_NOT_CHECKED`) |

## 3. 하위 사례 — v0.5 ↔ v0.6 (리포 밖 스크립트 · 같은 시험 고정물 · v0.5 = `591295b48` 의 도구를 리포 밖 거울 사본에)

| 사례 (14c H1 한 값) | v0.5 | v0.6 |
|---|---|---|
| API KE (`ke_am_over_wext_target`) = `np.array(Decimal('-1e-400'))` · `np.array(-0.0)` · `np.float32(0.0)` · `np.int64(0)` · `np.bool_(False)` · `bytearray(b'-1e-400')` · `np.longdouble('-1e-400')` · 글이 다른 float / int 하위 형 · 글이 같은 float 하위 형 (10) | GO/GO | TECH · `raw_number_type` |
| API KE = `np.longdouble('0.0099999999999999999')` | SCIENTIFIC_HOLD/GO | TECH · `raw_number_type` |
| API KE = `np.array([0.000249])` · `{1, 2}` | TECH (`required_field`) | TECH (`raw_number_type`) |
| API KE = `complex(0, 0)` · `Fraction(1, 4000)` | TECH (`raw_number_type`) | 같음 |
| API KE = `np.float64('nan')` (대조) | TECH (`required_field`) | 같음 |
| 수송 동률 (s101 5.10 : 4.59 = 10 %) 14c 한 행 = `4.59` · `np.float64(4.59)` · `Decimal('4.5900')` (대조) | GO/SCIENTIFIC_HOLD | 같음 |
| 같은 행 = `np.array(Decimal('4.5900000000000001'))` · 글이 `…0001` 인 float / Decimal 하위 형 · `np.longdouble('4.5900000000000001')` | GO/GO | TECH · `raw_number_type` |
| `window_box[1]` = `np.float64(그 값)` (대조) / NumPy 인쇄 옛 방식 (`legacy='1.13'` · 12 자리 글) 아래 | GO/GO / GO/GO | GO/GO / TECH · `raw_number_type` |
| API `w_ext_load` = `1000000000000000100` (int) · `10^23` (int) | TECH (`raw_number_not_float64`) | GO/GO |
| API `w_ext_load` = `1000000000000000128` (int) | GO/GO | TECH (`raw_number_not_float64`) |
| API `w_ext_load` = `Decimal('1000000000000000100.0')` · `Decimal('10000000000000001e2')` · `Decimal('1e23')` / `Decimal('…128.0')` · `Decimal('…128e0')` · `2^53+1` (int · Decimal) | GO / TECH | 같음 |

- CLI 쪽 같은 값표 = §5 Codex `numeric_cases.py` (정수 표기 셋이 갈리던 것 = 이제 소수 · 지수 표기와 같은 결론).

## 4. 변이 시험 (새 검사 하나씩 끄기 · 리포 밖 거울 사본 · 매번 새 사본 · 빠른 시험 전체)

- 1 회 (첫 v0.6 · 변이 18): 17 잡힘.  못 잡은 하나 = int 하위 형의 글 검사 → 'mutation-test addition' 둘 (test_62: 글이 다른 int 하위 형 · NumPy float64 NaN 은 형 규칙이 아니라 필수 칸 검사).  2 회 (그 변이 + 새 변이 하나): 2 잡힘.
- 그 뒤 형 규칙을 좁힘: "글이 같은 하위 형은 받음" → "정확히 그 형 (Decimal · int · float) + NumPy float64 (글 = 값)" (하위 형은 `float()` 도 바꿀 수 있다 — 글 검사로는 못 막음) · test_62 에 둘 보탬 (글이 같은 float 하위 형 · NumPy 인쇄 옛 방식의 float64).
- 3 회 (최종 도구 · 변이 21): 21 잡힘.

| 변이 | 잡은 시험 (3 회) |
|---|---|
| M01 정수를 float 의 이진값으로 (v0.5 규칙) | test_60 · test_61 |
| M02 Decimal 하위 형 받음 · M03 int 하위 형 받음 · M04 float 하위 형 받음 · M05 NumPy 실수 받음 · M06 NumPy 정수 받음 · M07 배열 받음 · M08 `np.bool_` = 수 아님 · M19 float64 글 검사 끔 · M20 float64 NaN 도 글 검사 · M21 float64 거부 | test_62 |
| M09 그 밖의 값 통과 | test_56 · test_62 |
| M10 출력 이름을 경로의 이름으로 (v0.5) · M11 · M17 · M18 `--out` 을 다시 `type=Path` (`RUN_TAU2_16` · `EVAL_W1H` · `VERIFY_REUSE`) | test_63 |
| M12 해석기 쓰기 오류 삼킴 (argparse 그대로) · M13 flush 없음 · M16 보통 `ArgumentParser` | test_64 |
| M14 형식기 색 그대로 · M15 형식기 클래스 안 넘김 | test_65 |

## 5. 두 창 증거 스크립트를 v0.6 에 다시 돌림 (이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · `python3 -I` · Codex 명령록 환경 변수 · `PYTHONUNBUFFERED` 뺌 · 원 출력은 커밋하지 않음)

| 스크립트 | 그대로 / 사본 | v0.6 결과 (v0.5 저장 출력 `posix/` 대비) |
|---|---|---|
| Codex `numeric_cases.py` | 그대로 · rc 0 | 42 줄 가운데 12 줄 다름 = 반례 줄 모두: CLI 정수 `1000000000000000100` · `10^23` · 다른 칸 정수 → GO · 정수 `…128` → TECH (소수 · 지수 표기와 같은 결론) · API KE 다섯 (0 차원 배열 · `longdouble` `-1e-400` = GO 였던 둘 · `longdouble` `-1e-6` · `0.0099…` · `0.01` = HOLD 였던 셋) → TECH `raw_number_type` · API 정수 `…100` → GO · 수송 행 `longdouble` · 배열 → TECH.  나머지 30 줄 (대조 `1` · `1.00` · `1e0` · `.0` · 지수 표기 · `2^53+1` · KE 글 · API `Decimal` · `Fraction` · `target_gpa` · float 행 HOLD · `Decimal` 행 TECH) 같음 |
| Codex `binding.py` | 그대로 · rc 0 | 28 줄 가운데 2 줄 다름 = 판 줄 (`v0.6`) · 인터프리터 줄 · 결속 결과 같음 |
| Codex `compare.py` | 그대로 · rc 0 | 13 줄 가운데 3 줄 다름 = 판 줄 · 정수 `…100` → GO · 정수 `…128` → TECH · 높이 대조 여덟 줄 같음 |
| Codex `streams.py` | 그대로 · rc 0 | 24 줄 가운데 9 줄 다름 = `marker/.` · `marker/` (두 명령) → rc 2 고정 코드 · 파일 그대로 · 이웃 파일 0 / `--help` · `EVAL_W1H -h` (버퍼 · 비버퍼) · 무인자 (비버퍼) → rc 2 고정 기록 · 종료 예외 없음.  나머지 15 줄 같음 |
| Codex `prior.py probe` (v0.4 대조) | 그대로 · rc 0 | 113 줄 모두 같음 |
| Codex `prior.py boundary` (v0.4 정상 경계 대조) | 사본 (판 낱말 `"v0.5"` → `"v0.6"` 한 곳) · rc 0 | 51 줄 모두 같음 |
| Codex `audit.py` | 그대로 · rc 1 (기대대로) | 리뷰 핀 `c969bc0b7` 의 지문 = 현재 파일 단언에서 멈춤 (도구 · 시험이 바뀜 · v0.5 감사 전용) |
| agy `verify_w1h_v05_recheck.py` | 사본 (리포 밖 · 9 곳: 리포 경로 · 지문 둘 · 판 낱말 · 계획 sha · v0.5 증거 출력 둘 = 첫 줄 (판 줄) 을 빼고 비교 · `np.int64(2**53+1)` 기대 코드 `raw_number_not_float64` → `raw_number_type` · W1HV05-P3-01 단언 rc 120 → rc 2 고정 기록 (출력 낱말 하나 포함)) · rc 0 | 30 줄 가운데 5 줄 다름 = 지문 둘 · 판 · 계획 줄 · 3.14 전용 줄 (`W1HV05_P2_01_NON314 rc=2 step=CHECK_W1H` · v0.5 도 이 컨테이너에서 같은 줄) · P3-01 줄 (`rc=2 fixed_code=True`).  봉인 · 생산자 JSON 133 거부 0 · 동결 1G 20/20 · 지난지난 회차 Codex `verify.py` 27 행 같음 · P2-01 특수 형 15 · 카나리 · CLI 범위 표지 · 이름 없는 `--out` 6 꼴 · `1>&-` · P3 둘 그대로.  ⚠ 사본의 'byte_exact=True' 낱말은 원 스크립트 글 그대로이고 실제 비교는 첫 줄을 뺀 것 |

## 6. 실제 Python 3.14.5 (리포 밖 하네스 · NumPy 없음 → 대역 (`unittest.mock`) 으로 도구 모듈만 읽음 · 수치 계산 0)

| 확인 | v0.5 | v0.6 |
|---|---|---|
| 닫힌 콘솔에서 해석기 만들기 · `EVAL_W1H` 인자 읽기 | `ValueError` | 통과 |
| 같은 자리에서 `main()` (명령 자체는 콘솔 한 줄로 바꿈) 의 고정 기록 step | `CLI` | `EVAL_W1H` · `--check-w1h` 면 `CHECK_W1H` |
| test_58 흉내 (고친 `init_314`) · 실제 3.14 위 | `CLI` | `CHECK_W1H` (3.11 과 같음) |
| test_65 흉내 · 실제 3.14 위 | `CLI` | `CHECK_W1H` |
| `--help` · `EVAL_W1H -h` 를 읽는 쪽이 닫힌 파이프로 (버퍼 / 비버퍼 / 두 흐름 한 파이프) | rc 120 · 0 · 120 | rc 2 고정 기록 (step `CLI`) · 2 · 2 (기록 없음) |
| 무인자 (같은 셋) | rc 2 · 1 · 2 | rc 2 · 2 · 2 |

- 해석기 하네스 (위 넷째 줄까지) 를 3.11.18 에서 = v0.5 해석기 정상 · test_65 흉내만 `CLI` / v0.6 = 3.14 와 같은 표 (test_58 의 'always' 흉내 = 어느 판 · 어느 도구나 `CLI` · 기대대로).  agy 의 3.14.10 실기 (test_52 · test_58 실패) 는 이 표의 v0.5 열과 같은 꼴이다 — v0.6 의 실제 3.14 + NumPy 시험 전체는 이 컨테이너에서 [미확인] (3.14 용 NumPy 없음).

## 7. 요청 밖 확인

- v0.5 증거 `count_boundaries.py` · `trace_gate_reads.py` 를 v0.6 으로 = 저장 출력과 첫 줄 (판 줄) 만 다름 — 경계 48 + 포괄 기술 7 · 토큰 225,016 · 받아들인 뒤집힘 0 · 생산자 꼴 1,008 통과 · 판정 함수가 읽는 수 경로 수 그대로.
- 작은 반례 (입구 함수에 직접): 받아들임 = 정수 `0` · `1` · `2^53` · `1000000000000000100` · `10^23` · `Decimal('0e-400')` · `np.float64(0.1)` / 수가 아님 (다른 검사 몫) = `True` · `'1.5'` · `np.str_('1.5')` · `None` · `np.float64('nan')` / 거부 = `2^53+1` · `1000000000000000128` (`raw_number_not_float64`) · `10^400` · `Decimal('1E+400')` (`raw_number_out_of_range`) · `Decimal('-1e-400')` (`raw_number_underflow`) · bytes · `np.float16` · `np.uint8` · `np.complex128` (`raw_number_type`).  출력 이름: 거부 = `marker/.` · `marker/` · `marker//` · `sub/marker/.` · `marker/x/..` · `.` · `''` · `/` · `..` / 이름 = `marker` · `./marker` · `sub/marker`.

## 8. 잠긴 파일 · 바뀐 파일

- 잠긴 생산자 3 · 동결 1G = 바탕과 sha256 같음: `suyoung_3d_am_benchmark.py` `76d0cf3a…` · `suyoung_3d_stage4_dev.py` `3556aa8f…` · `additives.py` `e2278250…` · `suyoung_3d_wave1g.py` `2ed364ec…`.
- 바뀐 파일 (바탕 `4cf7e7d66` 부터 · 반입 둘 제외) = 대조표 · 도구 (164 줄 더함 · 50 줄 지움) · 시험 (469 줄 더함 · 0 줄 지움) · 등록 (2 줄 더함 · 0 줄 지움 · A-9) · 이 문서 · 요청서뿐.  `docs/data/` 변경 0.  리뷰 핀 `c969bc0b7` 부터 `scripts/` · `docs/data/` 변경 = 도구 · 시험뿐.
- v0.6 7 줄 manifest (블록이 만들 것): 생산자 3 · 1G 도구 = 위 값 · 도구 `074ed2ce…` · 봉인 t16 `bf77851d…` (s101) · `5b82d2e6…` (s202) — v0.5 manifest 와 도구 한 줄만 다르다.

## 9. 남긴 것 · 한계

- 저장 자릿수 규칙의 범위 (관문 칸 아홉 + 관통 · 수렴 행) · 범위 밖 지수로 쓴 0 (`0e-99999999999999999999` = 로더 거부) · `PARTIAL_NPZ_NOT_CHECKED` 설명 · 12c 재계산의 `w1h_window` 가 없을 때 · 출력 쓰기 실패 (rc 2 · 옛 파일 안 지움) = v0.5 처분 그대로.
- API 형 규칙은 v0.5 보다 좁다: v0.5 증거 README §9 의 *"`float32` 같은 NumPy 실수는 그 float64 값으로 읽는다"* 는 철회 (이제 `raw_number_type`) · NumPy 정수 · `np.bool_` · 하위 형도 거부.  CLI (JSON) 는 이런 값을 만들지 못하므로 CLI 판정은 정수 표기 (FIX-1) 밖에서 v0.5 와 같다 [추론 · 근거 = JSON 로더가 만드는 형 + §5 · §7 대조].
- 입력 경로 (`--npz` · `--receipt` · `--t16` …) 는 `type=Path` 그대로 — `x/.` 는 pathlib 가 `x` 로 읽는다 (같은 파일을 읽음 · 판정 무영향 · 이름 없는 입력 = 없는 입력은 v0.5 그대로).
- 사용법 오류 (모르는 인자 · 빠진 인자) = argparse 그대로 rc 2 + stderr 글 (고정 기록 아님) · 그 글을 쓸 수 없을 때만 고정 기록.
- Python 3.14: 실제 3.14.5 하네스 (§6) 와 흉내 시험 (test_58 · test_65) 만 — 3.14 + NumPy 의 공식 시험 전체 (test_52 · test_58 · test_65 포함) = [미확인] (agy 창이 돌릴 수 있다).
- 무거운 시험은 Python 3.11.18 에서 한 번.  실제 14c 상태 파일 · GPU / CUDA · 서버 블록 v0.6 (리포 밖) = [미확인] · VRAM 문구 (W1HPA-P201) · Windows 이식 (W1HPC-P203) = 지난 처분 그대로.
