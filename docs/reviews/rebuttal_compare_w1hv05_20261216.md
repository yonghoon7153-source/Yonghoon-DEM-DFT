# W1H-V05-RECHECK-1216 두 창 대조표 — Codex HOLD (P1 2) · agy GO (P1 0) (2026-12-16)

- 요청서 = `docs/reviews/rebuttal_w1h_v05_recheck_request_20261216.md` · 리뷰 핀 = `c969bc0b7` (가지 `claude/stoic-knuth-NObVQ-backup`) · 대상 = 수영 3D Wave 1H 도구 v0.5 (`591295b48` · 시험 먼저 `504dbf178`) · 등록 §8-A A-8 (`ffa5f713c`) · 증거 README `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/README.md`.
- 판정문: Codex `docs/reviews/codex_review_w1h_v05_recheck_20261216.md` (증거 `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/`) · agy `docs/reviews/agy_review_w1h_v05_recheck_20261216.md` (증거 `docs/reviews/agy_w1h_v05_recheck_evidence_20261216/` · Antigravity 표지 · Codex verified 아님).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · 14c 결과 = 열지 않음 (§8-A).
- 쓴 사람 = 조수 (1저자 12-16 *"ㄱㄱ"* = v0.6 (시험 먼저) → 두 창 좁은 재확인 → CPU 재실행).  원장 · 진행 기록 · CLAUDE.md 는 고치지 않았다 (본 세션 몫) — 원장 ID 는 §5 제안뿐.

## 0. 반입 (조수 · 우리 확인)

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | HOLD (P1 2 · P2 2 · P3 1) | `ae1ea1e2…` (34 멤버) | 33/33 | `5717959cd07b…` = 쪽지 | `aa519a15f` | 29/29 같음 |
| agy | GO (P1 0 · P2 1 · P3 1) | `a6439698…` (8 멤버) | 7/7 | `4cf6533837e8…` = 쪽지 | `99ff9fe79` | 3/3 같음 |

- 바탕 = `4cf7e7d66` (리뷰 핀 `c969bc0b7` 의 자손 · 그 사이 10 커밋 = 코팅 r3 · 영상 ep04 기록 · 원장 · 진행 기록 · `scripts/` · `docs/data/` · Wave 1H 등록 무변경) · `git am --3way` 두 번 모두 충돌 없음 · 반입 커밋의 stable patch-id = 두 쪽지와 같음.

우리 트리 재현 (이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · `python3 -I` · 리포 루트 · Codex 명령록의 환경 변수 그대로 · `PYTHONUNBUFFERED` 뺌):
- Codex: `numeric_cases.py` (42 줄) · `compare.py` (13) · `streams.py` (24) · `prior.py probe` (113) · `prior.py boundary` (51) · 빠른 시험 · `W1H_HEAVY=1` 시험 · 동결 1G 시험 (stdout) · `--check-w1h` (25) · `count_boundaries.py` (15) · `trace_gate_reads.py` (231) · 지난지난 회차 `verify.py` (27) · `audit.py` (41) · 지문 6 = 저장 출력과 **바이트 같음**.  다른 것 = `binding.py` 28 줄 가운데 끝 1 줄 (판 줄: Codex `numpy 2.5.5 python 3.12.3` ↔ 여기 `numpy 2.4.6 python 3.11.18`) · 시험 stderr 의 `Ran … in <초>` 1 줄 (시간).  시험 결과 = 빠른 64 (건너뜀 2) · 무거운 64/64 · 1G 20/20 · 경고 0.  `longdouble` 가수 63 비트 (Codex 와 같은 x86-64).
- agy: `verify_w1h_v05_recheck.py` = rc 0 · 30 줄 가운데 29 줄 같음 · 다른 1 줄 (27 행) = Python 3.14 전용 가지 — agy `W1HV05_P2_01_PY314_HELPFORMATTER rc=2 step=CLI …` ↔ 여기 `W1HV05_P2_01_NON314 rc=2 step=CHECK_W1H` (기대대로) · `PYTHONUNBUFFERED` 켬 · 끔 출력 같음 (스크립트가 자식 프로세스에서 그 변수를 뺀다).
- W1HV05-P2-01 실제 3.14 재현 (이 컨테이너의 Python 3.14.5 · NumPy 없음 → NumPy 대역 (`mock`) 으로 도구 모듈만 읽는 리포 밖 하네스 · 수치 계산 0): v0.5 해석기를 닫힌 콘솔에서 만들면 `ValueError` · `main()` 고정 기록 step = `CLI` (agy 3.14.10 과 같음) · 같은 하네스를 3.11.18 로 = 해석기 정상 · step `EVAL_W1H` [직접 재현].

## 1. 지난 회차 항목 (v0.5 가 닫았다고 적은 9)

| 원장 | 지적 (창 · 등급) | Codex | agy | 처분 (제안) |
|---|---|---|---|---|
| `W1HHC-P101` · `W1HHA-P201` | H4-P101 (Codex · P1) · W1HV04-P2-01 (agy · P2) — 수송 행 밖의 판정 입력 수가 float 로 먼저 바뀜 | **부분** — JSON `-1e-324` · `-1e-400` · API `Decimal('-1e-400')` = TECH · 이전 기계 입력 70 중 뒤집힘 20 모두 거부 · 잔여 = 새 H5-P101 (정수 표기) · H5-P102 (API 확장형) | 닫힘 (반례 전부 TECH · 경계 225,016 토큰 · 봉인 · 생산자 JSON 133 거부 0) | claimed_fixed 유지 (잔여 = 같은 부류 · 같은 입구 → v0.6 FIX-1 · FIX-2 로 함께 닫고 v0.6 재확인에서 판정) |
| `W1HHC-P201` · `W1HHA-P202` | H4-P201 (Codex · P2) · W1HV04-P2-02 (agy · P2) — 이름 없는 `--out` · 파이프 rc 120 | **부분** — 맨 경로 `.` · `/` · `''` · `..` = rc 2 고정 코드 · `--check-w1h` 깨진 stdout = 버퍼 유무 무관 rc 2 · 잔여 = 새 H5-P201 (`marker/.` · `marker/`) · H5-P202 (도움말) | 닫힘 (6 꼴 · `1>&-` · `2>&1`) | claimed_fixed 유지 (잔여 → v0.6 FIX-3 · FIX-4) |
| `W1HHC-P301` | H4-P301 (Codex · P3) — `PARTIAL_NPZ_NOT_CHECKED` 설명 | **닫힘** (A-8 344 행 · 요청서 §2 · 수송 행 변조 30 건 rc 2 · 원본 거부 24 = 상태 신원 검사 2 회 · `PARTIAL` · 재계산본만 거부 6 = 검사 4 회 · `FULL` · 결속 TECH) | (판정 밖) | **verified** 후보 (Codex) |
| `W1HHA-P203` | W1HV04-P2-03 (agy · P2) — Python 3.14 test_52 | (판정 밖 · test_58 흉내 시험 통과 · 3.14 실기 [미확인]) | **부분** — `main()` 보호로 traceback 은 막음 · 잔여 = 새 W1HV05-P2-01 (형식기 색) | claimed_fixed 유지 (잔여 → v0.6 FIX-5) |
| `W1HHA-P301` | W1HV04-P3-01 (agy · P3) — `_json_safe(Decimal)` | (판정 밖) | 닫힘 (`'4.5900'` · `'sNaN'` · test_59) | claimed_fixed 유지 (agy 판정 · Codex verified 아님) |
| `W1HHA-P302` | W1HV04-P3-02 (agy · P3) — 12c 재계산 창 규칙 | 수용 (Q3 · `intersect` · 규칙 null 거부 · 124 항목 비교) | 닫힘 (test_59 · 독립 재현) | claimed_fixed 유지 (agy 판정 · Codex 는 Q3 처리 수용으로만 봄) |
| `SELF-244` | 우리 기록 — 경계 셈 (엄격 44 만) | 집계 정정 확인 (Q2 · 225,016 · 받아들인 뒤집힘 0 · 생산자 꼴 1,008 통과 · `count.stdout` = 핀 출력과 바이트 같음) | 닫힘 (48 + 7 · 바이트 같음) | **verified** 후보 (Codex Q2 확인) |

## 2. 새 지적 — 합집합

| # | Codex | agy | 요지 | 우리 등급 · 원장 (제안) |
|---|---|---|---|---|
| A | H5-P101 (P1) | — | **JSON 정수와 소수 · 지수 표기의 검사 기준이 다르다** — 정수 = float 의 정확한 이진값 (`f == i` · H:771–777) · 소수 = 최단 표기 값 (`Decimal(repr(f)) == val` · H:760–770).  `w_ext_load` 한 토큰: `1000000000000000100` = 정수 TECH · `.0` · `10000000000000001e2` GO / `1000000000000000128` = 정수 GO · `.0` · `…128e0` TECH (A-8 기대 = 앞 셋 GO · 뒤 셋 TECH) · `10^23` 정수 ↔ `1e23` 도 갈림 · v0.4 = 넷 모두 GO · 대조 `1` · `1.00` · `1e0` 통과 · `2^53+1` 정수 · 소수 모두 거부 · 큰 값은 자료형 검사용 (실측 외부 일 크기 주장 아님) | **P1** (합성 입력에서 판정 · 다음 단계 지시가 바뀜) · `W1HIC-P101` |
| B | H5-P102 (P1) | — | **API 가 받는 자료형이 열려 있다** — `np.longdouble('-1e-400')` · `np.array(Decimal('-1e-400'))` (0 차원) 이 원문 검사를 그냥 지나 (H:778–795 · 0 차원 배열은 수 분기 밖) 동결 함수에서 `-0.0` → KE 포괄 하한 통과 → `FULL` · GO/GO · 다음 단계 지시 (확장 정밀도 `-1e-6` = 기계 HOLD) / 수송 동률 (5.10 : 4.59 = 정확히 10 % = HOLD) 에서 14c 한 행을 `4.5900000000000001` (longdouble · 0 차원 배열) 로 → 자릿수 검사는 float (4.59) 로, 동결 정확 곱 (G:1963–1973) 은 `str` (…0001) 로 읽어 수송 GO (`Decimal` = TECH) | **P1** · `W1HIC-P102` |
| C | H5-P201 (P2) | — | `--out marker/.` · `--out marker/` — 인자 해석기의 `type=Path` 가 마지막 성분을 지워 (`marker`) 이름 검사를 통과 · `VERIFY_REUSE` = rc 2 이나 그 파일을 TECH 기록으로 덮음 · `RUN_TAU2_16` = 입력 거부하며 이웃 두 파일 (`marker.refused.json` · `.refused.detail.json`) · 평가 숫자 무관 | P2 · `W1HIC-P201` |
| D | H5-P202 (P2) | W1HV05-P3-01 (P3) | **같은 뿌리** — 도움말 출력 실패: 읽는 쪽이 닫힌 파이프에서 `--help` · `EVAL_W1H -h` = 버퍼 rc 120 + 종료 예외 (`SystemExit` 이 `main()` 의 마지막 flush 를 건너뜀) · 비버퍼 rc 0 · 무인자 비버퍼 rc 1 (argparse 가 쓰기 오류를 삼킴) · 고정 기록 · 경로 노출 없음 | P2 · `W1HIC-P202` · `W1HIA-P301` (같은 고침) |
| E | — | W1HV05-P2-01 (P2) | **실제 Python 3.14**: `ArgumentParser(color=False)` 여도 `_get_formatter()` 가 `formatter_class(prog=…)` 를 형식기 기본 `color=True` 로 만들어 (3.14.5 argparse 2729–2730 행 · 3.14.10 = agy 2732 행) 닫힌 `StringIO` 에 `isatty` → `ValueError` → step `CLI` · test_52 · test_58 실패 (`W1H_HEAVY=1` 62/64) · test_58 의 흉내 `init_314` 도 실제 3.14 에서는 `color` 를 삼켜 같은 길로 실패 · POSIX `1>&-` · test_57 = rc 2 정상 · 서버 3.10 무영향 · agy 확인 = 형식기 하위 클래스 (`color=False` 고정) 로 통과 | P2 · `W1HIA-P201` |
| F | H5-P301 (P3) | — | 요청서 §2 · A-8 의 "동결 함수 호출 없음" 이 실제와 다름 — 원문 오류 짝도 반환용 완료 분류 (`classify_w1g_arm_completion` · H:2704–2705) 는 읽음 (`completion_read=true` · 기계 비교 · 그 짝 수송 비교 · 상세 상대차 = 없음) · 처리는 수용 · 문장만 | P3 · `W1HIC-P301` |

- agy 판정문에는 A · B 의 반례 (정수 ↔ 소수 표기 비대칭 · API 확장형 · 0 차원 배열) 가 없다 — agy 의 정수 반례는 `2**53+1` 꼴 (두 기준 모두 거부) 이고, NumPy 형은 `np.int64(2**53+1)` · `np.float32` (관문 자릿수) 만 봤다.  두 창의 결론이 갈린 까닭은 반례의 유무다 (agy 가 A · B 를 반박한 것이 아님).

## 3. 판정

- 두 창 결론이 갈렸다: Codex = HOLD (A · B = P1) · agy = GO (새 P1 0 · E · D 는 비차단).
- 우리 처분 (권고): **HOLD 유지 — CPU 재실행 전에 v0.6**.  HOLD 규칙 (P1 = 판정 · 다음 단계가 바뀌는 지적) 에 A · B 가 들어맞는다 (합성 입력 · 정상 생산자 출력 = 정수 < 2^53 · JSON float 에서는 갈리지 않는다는 것은 두 창의 추론 [추론]).  고침은 입구 검사 · 출력 꼴뿐이다 (문턱 · 정의 · 판정표 · 우선순위 · 동결 함수 · 잠긴 생산자 무변경).
- v0.3 · v0.4 · v0.5 로 낸 CPU 단계 산출은 채택하지 않는다 (A-7 · A-8 · 새 A-9).

## 4. v0.6 고침 계획 (시험 먼저 · 문턱 · 정의 · 판정표 · 동결 1G · 잠긴 생산자 · `docs/data` 0 바이트)

| FIX | 닫는 것 | 내용 |
|---|---|---|
| FIX-1 | A (`W1HIC-P101`) | 정수도 소수 · 지수 표기와 **같은 한 기준**: 원문 값 = 그것이 되는 float64 의 최단 표기 값 (A-8 그대로 · 정수 `i` = `Decimal(repr(float(i))) == i`) — 2^53 아래 정수는 변화 없음 (그 정수의 최단 표기 = 자기 자신) · 정수 전용 칸 (신원 · 개수 · 격자 · 바이트 수) 의 정수 형 검사 (`_is_int_value` · 동결 `_is_nonneg_int` …) 는 따로 그대로 · 시험 = Codex 두 세쌍 · `10^23` ↔ `1e23` · `2^53+1` (정수 · 소수) · 대조 `1` · `1.00` · `1e0` — CLI · API 같은 결론 |
| FIX-2 | B (`W1HIC-P102`) | API 기록이 받는 값의 형을 명시: dict · list · tuple · str · bool · None + 수 = `Decimal` · `int` · `float` (NumPy float64 = float 의 하위 형 · 같은 값 · 같은 글) · 그 밖의 값 (`np.longdouble` · `np.float32` · NumPy 정수 · `np.bool_` · 0 차원 · n 차원 배열 · `Fraction` · `complex` · bytes · 다른 묶음 …) = `raw_number_type` (TECH · 그 짝은 더 가지 않음 · float 로 좁히기 전) · 받는 형의 하위 형은 그 글 (`str`) 이 같은 수일 때만 → 행 검증과 동결 정확 곱이 같은 수를 읽는다 · 시험 = Codex API 두 반례 (KE · 수송 동률) + 같은 부류 · ⚠ 구현에서 좁힘 (증거 README `v06_fix_evidence_20261216` §4): 하위 형 = 모두 거부 (`float()` 도 바뀔 수 있음) · NumPy float64 만 그 글이 그 값일 때 |
| FIX-3 | C (`W1HIC-P201`) | `--out` 을 글자 그대로 받아 경로로 바꾸기 **전에** 파일 이름 검사 (끝이 경로 구분자 · 마지막 성분 `''` · `.` · `..` → `output_write_failed:output_path_without_name` · rc 2 · 아무것도 쓰지 않음) · 세 명령 (`RUN_TAU2_16` · `VERIFY_REUSE` · `EVAL_W1H`) |
| FIX-4 | D (`W1HIC-P202` · `W1HIA-P301`) | 인자 해석기의 출력 (도움말 · 사용법 · 오류 글) 쓰기 실패를 삼키지 않음 — 쓰고 바로 flush · 실패 = 같은 고정 코드 기록 (step `CLI` · rc 2) · 버퍼 · 비버퍼 · 무인자 · 하위 명령 도움말 모두 · 정상 도움말 = rc 0 · 사용법 오류 = argparse 그대로 rc 2 |
| FIX-5 | E (`W1HIA-P201`) | 도움말 형식기 하위 클래스 (agy 확인 방법: 형식기 `__init__` 에 `color` 가 있으면 `False` 로 고정 · 실행 중 argparse 에서 읽음 · 판 검사 없음) 를 모든 해석기에 · test_58 의 흉내 `init_314` 가 실제 argparse 가 받으면 `color` 를 넘기게 (기존 시험 한 곳 · 판 무관) · 새 시험 = 3.14 형식기 동작 흉내 (형식기 `color` 기본 켬 · `_get_formatter` 가 color 없이 만듦) |
| FIX-6 | F (`W1HIC-P301`) | 요청서 · 등록 A-9 · 도구 설명 = Codex 문안 그대로: "해당 짝의 과학 비교와 상태 파일 검사를 생략한다. 반환용 완료 분류는 수행한다." |

순서 = 시험 먼저 (v0.5 에서 옳은 이유로 실패) → 도구 v0.6 → 등록 §8-A A-9 (+2/−0 · 원문 줄 무변경) → 증거 README · 요청서 W1H-V06-RECHECK-1216 → 두 창 좁은 재확인 → 두 창 새 P1 0 → 1저자 GO → CPU 재실행 (새 폴더 `post_v06/` · 7 줄 manifest 는 도구 한 줄만 바뀜 · run id 하나 · `afterok`).

조수 판단 (1저자 *"ㄱㄱ"* 범위 안 · 요청서에도 적음):
- FIX-2 는 Codex 최소안 (longdouble · 배열) 보다 넓게 간다 — NumPy float32 · 정수 · bool 도 거부.  v0.5 증거 README §9 의 *"`float32` 같은 NumPy 실수는 그 float64 값으로 읽는다"* 는 이로써 철회된다 (float32 의 `str` 은 float32 최단 글이라 동결 정확 곱과 float 검사가 다른 수를 읽는다 = B 와 같은 부류).
- FIX-4 의 사용법 오류 (잘못된 인자) 는 argparse 그대로 rc 2 + stderr 글이다 (고정 기록으로 바꾸는 것은 출력 쓰기 실패일 때만).

## 5. 원장 ID 제안 (본 세션이 원장에 넣음)

| 제안 ID | 바깥 ID | 등급 | 이 대조표 시점 | v0.6 뒤 |
|---|---|---|---|---|
| `W1HIC-P101` | H5-P101 (Codex) | P1 | open | claimed_fixed (v0.6 FIX-1) |
| `W1HIC-P102` | H5-P102 (Codex) | P1 | open | claimed_fixed (FIX-2) |
| `W1HIC-P201` | H5-P201 (Codex) | P2 | open | claimed_fixed (FIX-3) |
| `W1HIC-P202` | H5-P202 (Codex) | P2 | open | claimed_fixed (FIX-4) |
| `W1HIC-P301` | H5-P301 (Codex) | P3 | open | claimed_fixed (FIX-6 · 문장) |
| `W1HIA-P201` | W1HV05-P2-01 (agy) | P2 | open | claimed_fixed (FIX-5) |
| `W1HIA-P301` | W1HV05-P3-01 (agy) | P3 | open (= `W1HIC-P202` 같은 뿌리) | claimed_fixed (FIX-4) |

지난 항목: `W1HHC-P301` · `SELF-244` = verified 후보 (Codex) · `W1HHC-P101` · `W1HHC-P201` · `W1HHA-P201` · `P202` · `P203` · `P301` · `P302` = claimed_fixed 유지 (부분 · 잔여 = 위 새 항목 / agy 닫힘 = Codex verified 아님).
