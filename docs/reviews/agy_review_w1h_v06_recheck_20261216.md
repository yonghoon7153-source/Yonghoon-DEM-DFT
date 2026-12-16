[AGY 독립 리뷰] W1H-V06-RECHECK-1216 — GO (도구 v0.6 · 등록 §8-A A-9 14c 본 평가 진입 가능 · 새 P1 0건 · 지난 회차 agy 지적 2/2 및 전 회차 부분 잔여 1/1 모두 닫힘 · 새 P2 2건 [비차단] · 새 P3 1건 [비차단])
요청: docs/reviews/rebuttal_w1h_v06_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ 3dcd5d45f96daae8e69b712a0c807bc61938fed9)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).
> **작업 경계**: 새 GPU/MPM 런 0건 · 계산 서버 접속/잡 발사/취소 0건 · 잠긴 생산자 3 · 동결 Wave 1G · 봉인 자료 (`docs/data/`) 0바이트 무변경 · 문턱/`τ²_geom16` 정의/판정표/우선순위 무변경 · 이번 회차 Codex 판정문 및 요청서 §6 제한 자료 미열람 · 로컬 가지 `agy/review-w1h-v06-recheck-1216` 전용 (GitHub push 없음).
> **증거 스크립트 및 출력**: `docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck.py` · `docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck_output.txt` (실제 Python 3.14.10 · NumPy 2.5.4 · `python3 -I` 2회 연속 실행 `RUN1 == RUN2` 바이트 일치 · `rc = 0` · `stderr = 0 B`).

---

## 0. 결론과 범위

| 대상 | 판정 | 근거 요약 |
|---|---|---|
| **수영 3D Wave 1H 도구 v0.6 (`scripts/suyoung_3d_wave1h.py`, sha256 `074ed2ce089f…`, `plan_sha256` `77b8bf06b609…`) + 등록 §8-A A-9 (`docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`, `+2/-0` 줄)** | **GO** | **새 P1 = 0건 · 새 P2 = 2건 (비차단) · 새 P3 = 1건 (비차단)**. 지난 회차 agy 지적 **2건 (`W1HV05-P2-01` · `W1HV05-P3-01`)** 과 전 회차 부분 항목 잔여 **1건 (`W1HV04-P2-03`)** 이 **모두 닫혔다 (3/3 닫힘)** `[직접 재현]`. **실제 Python 3.14.10 · NumPy 2.5.4** 공식 시험에서 빠른 시험 `Ran 70 · OK (skipped=2)` (40.3 s) 및 무거운 시험 **`W1H_HEAVY=1` `Ran 70 · OK` (181.3 s · 경고 0)** 로 **`test_52` · `test_58` · `test_65` 를 포함한 전 항목이 통과**했다 `[직접 재현]`. FIX-1 (정수·소수·지수 단일 최단 float64 규칙), FIX-2 (API 명시 값 형 + `np.float64` 글=값 검증), FIX-3 (`--out` 원문 문자열 이름 검사) 모두 반례·봉인/생산자 JSON 133/133 무거부·저장 기준본 대조를 통과했다 `[직접 재현 · 원자료 대조]`. 새로 발견한 P2 2건 (`W1HV06-P2-01` 깨진 `stderr` 파이프 사용법 오류 `rc=120`, `W1HV06-P2-02` POSIX `1>&-`/`2>&-` 스트림 전환) 과 P3 1건 (`W1HV06-P3-01` 직접 API `status=ndarray` 예외) 은 보고 숫자나 과학 판정을 바꾸지 않는 비차단 알려진 한계다. 1저자 GO 뒤 A-9 절차(단일 v0.6 7줄 manifest · 단일 `--run-id` · 새 폴더 post_v06/ · `afterok`) 로 CPU 단계 넷 + 14c 본 평가 진입 가능 (최종 GO 는 1저자 몫). |
| **범위 밖 · `[미확인]`** | **이번 판정으로 닫지 않음** | 이번 회차 Codex 판정문(미열람), 다른 창 지적의 원장 처분·대조, 서버 블록 v0.6(리포 밖 · GO 뒤), 실제 GPU 2팔(`H1` · `H2`) CUDA 커널 및 실제 14c `.npz` 상태 파일, 계산 서버 Python 3.10.20 실행(요청자 보고만), VRAM 사전 점검(`W1HPA-P201`), Windows 이식(`W1HPC-P203`). |

---

## 1. 지난 회차 agy 지적 2건 및 전 회차 부분 항목 잔여 1건 처분 (`닫힘 · 부분 · 열림`)

| 지적 ID (원장 제안 ID) | 등급 | 판정 | v0.6 자리 및 실제 Python 3.14.10 독립 재현 근거 |
|---|---|---|---|
| `W1HV05-P2-01` (`W1HIA-P201`) | P2 | **닫힘** | `_HelpFormatterW1H` (`scripts/suyoung_3d_wave1h.py` L2977–2987) 가 실행 중 `argparse.HelpFormatter.__init__` 에 `color` 인자가 있으면 `kw["color"] = False` 를 고정하고, `_argparse_kw_w1h()` (L3016–3019) 가 주·하위 해석기 모두에 `formatter_class=_HelpFormatterW1H` + `color=False` 를 전달한다. **실제 Python 3.14.10 · NumPy 2.5.4** 에서 빠른 공식 시험 `Ran 70 · OK (skipped=2)` (40.346 s) · 무거운 공식 시험 `W1H_HEAVY=1` `Ran 70 · OK` (181.328 s · 경고 0) 로 **`test_52` · `test_58` · `test_65` 가 모두 통과**했다. 또한 모의 없는 실제 Python 3.14.10 닫힌 `io.StringIO` 환경에서 `FORCE_COLOR=1` · `PYTHON_COLORS=1` 을 켠 채로도 `main(["--check-w1h"])` 가 해석기 단계를 통과해 `step="CHECK_W1H"` · `rc=2` · `output_write_failed:ValueError` 를 반환하며, `--help` 출력에 ANSI 색 제어문자가 0개임을 확인했다 `[직접 재현]`. |
| `W1HV04-P2-03` (`W1HHA-P203` · 전 회차 부분 잔여) | P2 | **닫힘** | v0.5 에서 남았던 실제 Python 3.14.10 `HelpFormatter` 색 감지 잔여(`W1HV05-P2-01`)가 `_HelpFormatterW1H` 로 해소되어, 닫힌 `io.StringIO` 위에서 해석기 생성·인자 파싱이 실패 없이 통과하고 본 명령 출력 단계에서 `step="EVAL_W1H"` / `"CHECK_W1H"` · `rc=2` · `OUTPUT_WRITE_FAILED` 로 귀결된다 (`test_52` · `test_58` · `test_65` 전부 통과) `[직접 재현]`. |
| `W1HV05-P3-01` (`W1HIA-P301`) | P3 | **닫힘** | `_ArgumentParserW1H._print_message` (`scripts/suyoung_3d_wave1h.py` L2990–3006) 가 도움말·사용법·오류 글을 쓰고 즉시 `flush()` 하며 실패 시 `_OutputWriteFailed` 로 올려 `main()` 이 고정 코드 JSON (`step="CLI"`, `rc=2`, `output_write_failed:BrokenPipeError`) 을 출력한다. 버퍼 · 비버퍼(`PYTHONUNBUFFERED=1`) · `2>&1` 모두에서 `--help`, `-h`, `EVAL_W1H -h`, `RUN_TAU2_16 --help`, `PRINT_ARM_ARGS`/`PREFLIGHT_RAM`/`PREFLIGHT_VRAM`/`VERIFY_REUSE`/`HYGIENE_CHECK` `-h`, 무인자 `[]` 의 깨진 `stdout` 파이프가 **`rc=2` · `Exception ignored` 0** 으로 마감됨을 확인했다 (`test_64` 통과 · Codex `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/streams.py` 5줄 기대 변경 + 독립 재현) `[직접 재현]`. (단 `_ArgumentParserW1H` 도입과 맞물린 깨진 `stderr` 파이프 및 POSIX `1>&-`/`2>&-` 스트림 경계는 아래 새 비차단 P2 2건으로 분리 기록.) |

---

## 2. 새 P1 · P2 · P3

- **새 P1 (차단 · `HOLD` 사유)**: **없음 (0건)**.

### [P2 · 비차단 · FIX-4 새 경계 결함] `W1HV06-P2-01`: `stderr` 가 깨진 파이프이고 `stdout` 이 열려 있을 때 사용법 오류가 고정 코드 JSON (`"rc": 2`) 을 `stdout` 에 쓰고도 종료 상태 `rc = 120` 으로 끝남 `[직접 재현]`
- **자리**: `scripts/suyoung_3d_wave1h.py` L2998–3006 (`_ArgumentParserW1H._print_message`), L2833–2848 (`_report_output_write_failure_w1h`).
- **원인**: 사용법 오류(`EVAL_W1H --no-such-option`, `--no-such-option`, `RUN_TAU2_16` 필수 인자 누락) 에서 `_ArgumentParserW1H._print_message` 가 `sys.stderr.write(msg); sys.stderr.flush()` 를 실행하다 `BrokenPipeError` 를 만나면 버퍼된 `usage:` 글이 `sys.stderr` 안에 남은 채 `_OutputWriteFailed("BrokenPipeError")` 를 던진다. 이어 `main()` 이 부른 `_report_output_write_failure_w1h` (L2838–2847) 는 `sys.stdout` 을 먼저 시도해 고정 코드 JSON (`"rc": 2`) 을 쓰고 즉시 `break` 하므로 `failed == []` 가 되어 `_silence_stream_w1h(sys.stderr)` 를 한 번도 부르지 않는다. 프로세스 종료 때 인터프리터가 깨진 `sys.stderr` 를 다시 flush 하면서 종료 상태 `2` 가 **`120`** 으로 덮어쓰인다.
- **재현 명령**:
  ```bash
  python3 -I docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck.py   # [S3] W1HV06-P2-01
  ```
- **기대값과 실제값**:
  - **기대 (요청서 §1-1 FIX-4 · §2)**: `stdout` 에 고정 코드 JSON (`step="CLI"`, `"rc": 2`, `output_write_failed:BrokenPipeError`) 출력 및 프로세스 종료 상태 **`rc = 2`**.
  - **실제 (버퍼 · `PYTHONUNBUFFERED=1` 모두, 6/6 사례)**: `stdout` 에는 `"rc": 2` 고정 코드 JSON 이 출력되나 프로세스 종료 상태는 **`rc = 120`** (`EVAL_W1H --no-such-option`, `--no-such-option`, `RUN_TAU2_16` × 버퍼/비버퍼 전부 `rc = 120`).
- **비차단 사유 · 권고**: 보고 숫자나 과학 판정(`GO`/`SCIENTIFIC_HOLD`/`TECH_ERROR`)에 영향이 없는 CLI 사용법 오류 + 깨진 `stderr` 파이프 경계다. 차기 정리 시 `_ArgumentParserW1H._print_message` 의 `except` 에서 `_silence_stream_w1h(stream)` 을 즉시 호출하거나 `_OutputWriteFailed` 에 실패 스트림을 실어 `_report_output_write_failure_w1h` 에서 침묵 처리하면 닫힌다.

### [P2 · 비차단 · FIX-4 잔여] `W1HV06-P2-02`: POSIX `1>&-` (`sys.stdout is None`) 도움말이 `stderr` 로 우회되어 `rc = 0`/`1` 로 끝나고, `2>&-` (`sys.stderr is None`) 사용법 오류가 `stdout` 에 `usage:` 와 JSON 을 혼합 출력함 `[직접 재현]`
- **자리**: `scripts/suyoung_3d_wave1h.py` L2998–3006 (`_ArgumentParserW1H._print_message` L3001 `stream = file or sys.stderr`), stdlib `argparse.ArgumentParser.print_help` / `print_usage` / `error`.
- **원인**:
  1. `1>&-` (`sys.stdout is None`) 에서 `argparse.print_help()` 는 `file = sys.stdout` (`None`) 을 `_print_message(msg, None)` 에 넘기고, L3001 `stream = file or sys.stderr` 가 `None` 을 `sys.stderr` 로 우회시킨다. 그 결과 `--check-w1h 1>&-` 는 `rc = 2` 고정 코드 JSON (`output_write_failed:AttributeError`) 을 내는 반면, `--help` · `-h` · `EVAL_W1H -h` · 무인자 `[]` 는 `stderr` 에 도움말 원문(`usage: ...`)을 찍고 `rc = 0` (`[]` 는 `rc = 1`) 으로 종료한다.
  2. `2>&-` (`sys.stderr is None`) 에서 `EVAL_W1H --no-such-option` 은 `argparse.error()` 의 `print_usage(sys.stderr)` 가 `file=None → sys.stdout` 으로 `usage: ...` 를 먼저 출력한 뒤, `exit(2, ...)` 의 `_print_message(msg, None)` 이 `AttributeError` 를 일으켜 같은 `stdout` 뒤에 고정 코드 JSON (`{"step": "CLI", ...}`) 을 이어 붙이므로 `stdout` 이 유효한 JSON 이 아닌 혼합 출력(`1,210 B`)이 된다.
- **재현 명령**: `python3 -I docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck.py` (`[S3]` `W1HV06-P2-02`).
- **기대값과 실제값**:
  - **기대**: `1>&-` 도움말/무인자 = `rc = 2` 고정 코드 JSON (`stderr`), `2>&-` 사용법 오류 = `rc = 2` 단독 고정 코드 JSON (`stdout`).
  - **실제**: `1>&-` `--help`/`-h`/`EVAL_W1H -h`/`[]` = **`rc = [0, 0, 0, 1]` + `stderr` 에 도움말 원문** · `2>&-` `EVAL_W1H --no-such-option` = `rc = 2` + `stdout` 에 `usage: ...` 와 JSON 혼합 (`json.loads` 실패).
- **비차단 사유 · 권고**: 보고 숫자나 과학 판정에 영향이 없는 POSIX 닫힌 fd 경계다. 차기 정리 시 `_ArgumentParserW1H` 에서 `print_help` / `print_usage` / `error` 가 대상 스트림 `None` 을 우회하지 않고 즉시 `_OutputWriteFailed("AttributeError")` 를 올리도록 오버라이드하면 닫힌다.

### [P3 · 비차단 · API 극단 입력 및 FIX-6 서술 부연] `W1HV06-P3-01`: 직접 API 의 `h1["status"] = np.array([1, 2])` 시 L2774 미포착 `ValueError` 예외 및 L2773 `classify_unload_fv_status` 호출 `[직접 재현 · 원자료 대조]`
- **자리**: `scripts/suyoung_3d_wave1h.py` L2773–2774 (`evaluate_w1h_refine_12c_14c`).
- **반례 · 기대값 vs 실제값**: 직접 Python API 로 `h1["status"] = np.array([1, 2])` 를 넘기면 `_eval_pair_w1h` 는 `s101_14c:raw_number_type` 으로 정상 거부하지만, 직후 L2774 `w1g.classify_w1g_arm_completion("h1", h1)` 이 다원소 `ndarray` 의 진리값 평가에서 미포착 **`ValueError`** 를 던진다 (기대: `TECH_ERROR` 사전 반환). 또한 L2773 은 거부된 짝에도 `w1g.classify_unload_fv_status` 를 함께 호출한다 (공개 레코드에서는 `TECH_ERROR` 시 비노출, `detail_sink` 전용 — FIX-6 문안에 부연하면 더 정확).
- **재현 명령**: `python3 -I docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck.py` (`[S3]` `W1HV06-P3-01`).
- **비차단 사유**: CLI (JSON) 는 `np.ndarray` 를 생성할 수 없으며, 직접 API 에서도 거짓 GO/HOLD 대신 예외로 즉시 실패한다.

---

## 3. 지문 · 변경 범위 · 실제 Python 3.14.10 공식 시험 · 기존 증거 대조

| 항목 | 요청서 §3 보고 | agy 독립 재현 (실제 Python 3.14.10 · NumPy 2.5.4) | 일치 |
|---|---|---|---|
| 지문 6종 (도구 · 시험 · 동결 `1g` · 잠긴 생산자 3) | 도구 `074ed2ce…` · 시험 `bcb44639…` · 잠긴 4종 무변경 | **6/6 SHA-256 완전 일치** `[직접 재현]` | 일치 |
| 변경 범위 (`c969bc0b7..3dcd5d45f` `scripts` · `docs/data` · 등록) | `scripts/` 도구·시험뿐 · `docs/data` 0 · 등록 A-9 `+2/-0` | `docs/data` **0바이트** · 등록 A-9 **`+2/-0`** · Wave 1H 관련 `scripts/` 는 `scripts/suyoung_3d_wave1h.py` (+164/-50) · `scripts/test_suyoung_3d_wave1h.py` (+469/-0) 뿐 (주: 같은 백업 가지 `c969bc0b7..3dcd5d45f` 사이에 무관한 코팅 Stage 3B-0 r3 파일 3개가 함께 추가되어 전체 `scripts/` diff 는 5파일로 잡힘) `[원자료 대조]` | Wave 1H 일치 (가지 이력 주석) |
| `--check-w1h` · 사유 허용 목록 | `CHECK_W1H_OK` · `v0.6` · `plan 77b8bf06…` · 17 / 723 | **완전 일치** (`CHECK_W1H_OK`, `v0.6`, `77b8bf06b609ae90…`, 17 / 723) `[직접 재현]` | 일치 |
| 공식 `scripts/test_suyoung_3d_wave1h.py` (빠른) | 3.10/3.11/3.13 `Ran 70 · OK (skipped=2)` (`3.14 미확인`) | **실제 Python 3.14.10 · NumPy 2.5.4: `Ran 70 in 40.346s · OK (skipped=2)` — `test_52` · `test_58` · `test_60`–`test_65` 전부 OK** `[직접 재현]` | **3.14 실기 확인 · 통과** |
| 공식 `W1H_HEAVY=1` (`-W default`) | 3.11.18 `Ran 70 · OK` (`3.14 미확인`) | **실제 Python 3.14.10 · NumPy 2.5.4: `Ran 70 in 181.328s · OK` (경고 0 · `test_16` · `test_16b` · `test_52` · `test_58` · `test_65` 전부 OK)** `[직접 재현]` | **3.14 실기 확인 · 통과** |
| 동결 Wave 1G 시험 (`scripts/test_suyoung_3d_wave1g.py`) | `20/20` | **`20/20 OK`** (2.435 s) `[직접 재현]` | 일치 |
| 실제 봉인·생산자 JSON 전수 (`docs/data/suyoung_3d_wave1*/**/*.json`) | 133 거부 0 | **`scanned=133, refused=0`** `[직접 재현]` | 일치 |
| `count_boundaries` · `trace_gate_reads` (`docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/`) | 첫 줄(판) 만 다름 | 각각 15줄 / 231줄 중 **L1 (`v0.5 → v0.6`) 만 다름**, stderr 0 B `[직접 재현]` | 일치 |
| 지난지난 회차 Codex `docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` · 지난 회차 `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/numeric_cases.py` · `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/streams.py` · `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/binding.py` | 0 / 12 / 9 / 2줄 다름 | verify 27줄 **0줄 다름** · numeric_cases 42줄 중 **12줄 다름**(반례 줄 전부) · streams 24줄 중 **9줄 다름**(FIX-3 4줄 + FIX-4 5줄) · binding 28줄 중 **2줄 다름**(판·인터프리터) `[직접 재현]` | 일치 |

---

## 4. 요청서 Q1–Q4 답

- **`Q1` (FIX-1 — JSON 정수 · API `int` 를 소수·지수 표기와 같은 최단 float64 규칙으로 통일하는 것이 `H5-P101` 을 닫는가)** `[직접 재현 · 원자료 대조]`: **닫힘**.
  - `_shortest_float64_code_w1h` 하나를 `Decimal` 과 `int` 가 공용으로 사용하여 `1000000000000000100` (GO) / `1000000000000000128` (TECH), `10^23` ↔ `1e23` (GO), `2^53` / `2^53+2` / `1` / `0` / `-0` (GO), `2^53+1` (TECH), `10^5000` (`raw_number_out_of_range`) 이 CLI · API · 12c 결속에서 표기(정수·소수·지수)에 무관하게 같은 결론을 낸다. `2^53` 아래 정수는 변화 없고 실제 봉인·생산자 JSON **133/133 거부 0**, `grid` / `input_npz.bytes` 의 정수 형 검사도 보존된다 (`test_60` · `test_61` · Codex numeric_cases · 독립 검증). 반례 없음.
- **`Q2` (FIX-2 — API 기록의 값 형 명시 + `np.float64` 글=값 검증이 `H5-P102` 부류를 닫고 받아들일 만한가)** `[직접 재현 · 원자료 대조]`: **닫힘 · 받아들임**.
  - `raw_number_code_w1h` 가 컨테이너(`dict`/`list`/`tuple`), `None`/`bool`/`str`, 정확한 `Decimal`·`int`·`float`, 그리고 `Decimal(str(val)) == Decimal(repr(float(val)))` 인 `np.float64` (비유한 `np.float64` 는 기존 필수 칸 검사 몫) 만 허용하고 그 밖(`np.longdouble`, `np.float32`, `np.int64`, `np.bool_`, 0-d/n-d `ndarray`, `Fraction`, `complex`, `bytearray`, `memoryview`, `frozenset`, `Decimal`/`int`/`float`/`np.float64` 하위 형, `legacy='1.13'` 인쇄 `np.float64`) 을 `float()` 전 `raw_number_type` 으로 차단한다 (`test_62` · Codex numeric_cases · 독립 반례). `np.float64` 통과 시 `w1g._dec(val) == Decimal(str(val)) == Decimal(repr(float(val)))` 이므로 행 검증과 동결 정확 곱이 항상 같은 수를 읽는다. v0.5 README §9 의 `float32` 문장 철회도 타당하다 (직접 API `h1["status"] = np.array([1, 2])` 시 L2774 예외는 비차단 `W1HV06-P3-01`).
- **`Q3` (FIX-3 · FIX-4 · FIX-5 및 실제 Python 3.14 공식 시험)** `[직접 재현]`: **FIX-3 · FIX-5 닫힘, FIX-4 주 범위 닫힘 (비차단 스트림 경계 2건 남음)**.
  - **FIX-3**: 3명령 (`RUN_TAU2_16` · `VERIFY_REUSE` · `EVAL_W1H`) 의 `--out` 원문 검사로 `marker/.` · `marker/` 등 10꼴 모두 `rc=2` · `output_path_without_name` · 파일 무변경 (`test_63` · Codex streams · 독립 재현).
  - **FIX-5**: **실제 Python 3.14.10 · NumPy 2.5.4** 에서 빠른 시험 (`Ran 70 · OK (skipped=2)`) 및 **`W1H_HEAVY=1` (`Ran 70 · OK`, 181.3 s, 경고 0)** 모두 **`test_52` · `test_58` · `test_65` 통과** 및 `FORCE_COLOR=1` 무색·닫힌 `StringIO` 통과를 직접 확인해 `W1HV05-P2-01` 및 `W1HV04-P2-03` 잔여가 완전히 닫혔다.
  - **FIX-4**: 깨진 `stdout` 파이프(`--help`, `-h`, 하위 명령 `-h`, `[]` × 버퍼/비버퍼/`2>&1`) 는 모두 `rc=2` 고정 코드로 닫혔으나 (`W1HV05-P3-01` 닫힘 · `test_64` · Codex streams), 깨진 `stderr` 파이프 사용법 오류의 `rc=120` (`W1HV06-P2-01`) 과 POSIX `1>&-`/`2>&-` 스트림 전환 (`W1HV06-P2-02`) 이 비차단 P2 로 남았다.
- **`Q4` (FIX-6 문장과 §2 처분이 받아들일 만한가)** `[원자료 대조 · 추론]`: **받아들임**.
  - 입력 경로 `type=Path` 유지, 사용법 오류 argparse 기본 (`rc=2` + `stderr`), API 형 좁힘, 저장 자릿수 범위 등 §2 처분은 타당하다. FIX-6 문안도 `test_62` 와 일치하며, L2773 `classify_unload_fv_status` 호출(상세 기록용)과 `status=ndarray` 예외는 경미한 `W1HV06-P3-01` 로 기록한다.

---

## 5. 닫힌 항목 · 닫지 않은 것 · 제한 자료 미열람 · 돌린 명령

- **닫힌 항목**: 지난 회차 agy 지적 2건(`W1HV05-P2-01` · `W1HV05-P3-01`), 전 회차 부분 항목 잔여 1건(`W1HV04-P2-03`), **실제 Python 3.14.10 · NumPy 2.5.4 공식 시험 (빠른 68+2건너뜀 · `W1H_HEAVY=1` 70/70 경고 0 · `test_52`/`test_58`/`test_65` 전부 OK)**, 잠긴 생산자 3 · 동결 1G · `docs/data/` 0바이트 무변경, 봉인·생산자 JSON 133/133 거부 0, 동결 1G `20/20`, 등록 §8-A A-9 (`+2/-0`), Q1–Q4, 도구 v0.6 14c 본 평가 진입(`GO`).
- **닫지 않은 것 (알려진 한계 · 범위 밖)**:
  - 비차단 알려진 한계: `W1HV06-P2-01` (깨진 `stderr` 파이프 사용법 오류 `rc=120`), `W1HV06-P2-02` (POSIX `1>&-` 도움말 `stderr` 우회 `rc=0/1` · `2>&-` `stdout` `usage:`+JSON 혼합 출력), `W1HV06-P3-01` (직접 API `h1["status"] = np.array([1, 2])` 시 L2774 `ValueError` + L2773 부연).
  - 범위 밖 `[미확인]`: 이번 회차 Codex 판정문, 서버 블록 v0.6(리포 밖), 실제 GPU 2팔(`H1` · `H2`) CUDA 커널 및 실제 14c `.npz` 상태 파일, 계산 서버 Python 3.10.20 실행(요청자 보고만), VRAM 사전 점검(`W1HPA-P201`), Windows 이식(`W1HPC-P203`).
- **제한 자료 미열람 확인**: Rint ② σ verdict_results.json, W_ad 23런 ③ 판정, `docs/data/req03_trackb_pellet_20261207/`, Stage 2B 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`, Wave 1H 14c 결과(리포에 없음), 이번 회차 Codex 판정문 — 모두 0회 열람.
- **돌린 명령 (CPU 읽기·시험·합성 반례만 · 실제 Python 3.14.10 · NumPy 2.5.4 · 서버 접속/잡/GPU 런 0)**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` · `git checkout -b agy/review-w1h-v06-recheck-1216 3dcd5d45f`
  2. `git diff --stat c969bc0b7 3dcd5d45f -- scripts docs/data` · `git diff c969bc0b7 3dcd5d45f -- scripts/suyoung_3d_wave1h.py scripts/test_suyoung_3d_wave1h.py docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`
  3. `python3 -I scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `v0.6`, `plan_sha256` `77b8bf06…`)
  4. `python3 -I -W default scripts/test_suyoung_3d_wave1h.py -v` (실제 Python 3.14.10: `Ran 70 in 40.346s · OK (skipped=2)` · `test_52` · `test_58` · `test_60`–`test_65` 전부 OK)
  5. `W1H_HEAVY=1 python3 -I -W default scripts/test_suyoung_3d_wave1h.py -v` (실제 Python 3.14.10: **`Ran 70 in 181.328s · OK` · 경고 0 · `test_16` · `test_16b` · `test_52` · `test_58` · `test_65` 전부 OK**)
  6. `python3 -I scripts/test_suyoung_3d_wave1g.py` (`20/20 OK`, 2.435 s)
  7. `python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries.py` · `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/trace_gate_reads.py` (각각 L1 판 줄만 다름 · stderr 0 B)
  8. `python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (27/27 일치) · `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/numeric_cases.py` (12줄 기대 변경) · `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/streams.py` (9줄 기대 변경) · `docs/reviews/codex_w1h_v05_recheck_evidence_20261216/binding.py` (2줄 판/인터프리터)
  9. `python3 -I docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck.py` 2회 실행 (`RUN1 == RUN2`, `rc = 0`, `stderr = 0 B`, 출력 저장 `docs/reviews/agy_w1h_v06_recheck_evidence_20261216/verify_w1h_v06_recheck_output.txt`)
  10. `python3 -I scripts/check_doc_refs.py --quiet` (`rc = 0`, 깨진 참조 없음)
