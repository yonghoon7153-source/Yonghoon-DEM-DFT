[AGY 독립 리뷰] W1H-V05-RECHECK-1216 — GO (도구 v0.5 · 등록 §8-A A-8 14c 본 평가 진입 가능 · 새 P1 0건 · 지난 회차 agy 지적 4/5 닫힘 · 1/5 부분 · 새 P2 1건 [실제 Python 3.14 HelpFormatter 잔여 · 비차단] · 새 P3 1건 [비차단])
요청: docs/reviews/rebuttal_w1h_v05_recheck_request_20261216.md
표지: Antigravity 독립 반박 (Codex verified 아님 · 리뷰 핀 claude/stoic-knuth-NObVQ-backup @ c969bc0b7a827cd9e7a1365291a8457fb2020ead)

> **필수 범위 표지 (원문 유지)**: `DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014` · `physics_result: false` · `stage3_go: false` · `three_dimensional_go: false` · `z_alignment_tested: false` · `contact_area_role: "diagnostic_only"` (`contact_area_gated: false`).
> **작업 경계**: 새 GPU/MPM 런 0건 · 서버 접속/잡 발사/취소 0건 · 잠긴 생산자 3 · 동결 Wave 1G · 봉인 자료 0바이트 무변경 · 문턱/`τ²_geom16` 정의/판정표/우선순위 무변경 · 이번 회차 Codex 판정문 및 요청서 §6 제한 자료 미열람 · 로컬 가지 `agy/review-w1h-v05-recheck-1216` 전용 (push 없음).
> **증거 스크립트 및 출력**: `docs/reviews/agy_w1h_v05_recheck_evidence_20261216/verify_w1h_v05_recheck.py` · `verify_w1h_v05_recheck_output.txt` (실제 Python 3.14.10 · NumPy 2.5.4 · 2회 연속 실행 `RUN1 == RUN2` 바이트 일치 · `1,458 B` · stderr `0 B`).

---

## 0. 결론과 범위

| 대상 | 판정 | 근거 요약 |
|---|---|---|
| **수영 3D Wave 1H 도구 v0.5 (`scripts/suyoung_3d_wave1h.py`, sha256 `d073bc51acdb…`, `plan_sha256` `54b21c27bc3f…`) + 등록 §8-A A-8 (`preregistration_draft.md`, `+2/-0` 줄)** | **GO** | **새 P1 = 0건 · 새 P2 = 1건 (비차단) · 새 P3 = 1건 (비차단)**. 지난 회차 agy 지적 **5건 중 4건(`W1HV04-P2-01` · `P2-02` · `P3-01` · `P3-02`) 완전 닫힘**, 1건(`W1HV04-P2-03`) **부분 닫힘**(`main()` 탈출 크래시는 닫았으나 실제 Python 3.14.10 의 `HelpFormatter` 색 감지가 남아 `test_52` · `test_58` 이 `'CLI' != 'EVAL_W1H'` 로 실패 → 비차단 `W1HV05-P2-01`) `[직접 재현]`. FIX-1 은 잠긴 생산자 9개 관문 칸 반올림 자릿수(9/9 코드 대조 일치), 실제 봉인·생산자 JSON 133건 무거부, 특수 숫자 15종·카나리 콜론 키 무유출, 48+7 경계 셈(`count_boundaries.py`) 및 `trace_gate_reads.py` 바이트 일치를 모두 통과했다 `[직접 재현 · 원자료 대조]`. 1저자 GO 뒤 A-8 절차(단일 v0.5 7줄 manifest · 단일 `--run-id` · 새 폴더 `post_v05/` · `afterok`) 로 CPU 단계 넷 + 14c 본 평가 진입 가능 (최종 GO 는 1저자 몫). |
| **범위 밖 · `[미확인]`** | **이번 판정으로 닫지 않음** | 이번 회차 Codex 판정문(미열람), 서버 블록 v0.5(리포 밖), 실제 GPU 2팔(`H1` · `H2`) CUDA 커널 및 실제 14c `.npz` 상태 파일, 계산 서버 Python 3.10.20 실행(요청자 보고만), VRAM 사전 점검(`W1HPA-P201`), Windows 이식(`W1HPC-P203`). |

---

## 1. 지난 회차 agy 지적 5건 닫힘 판정 (`W1H-V04-RECHECK-1216` → v0.5)

| 지난 회차 ID (원장 ID) | 등급 | 판정 | v0.5 자리 및 독립 재현 근거 |
|---|---|---|---|
| `W1HV04-P2-01` (`W1HHA-P201`) | P2 | **닫힘** | `raw_number_code_w1h` · `raw_number_errors_w1h` · `WAVE1H_GATE_STORAGE_DIGITS` (잠긴 생산자 `scripts/suyoung_3d_am_benchmark.py` L5266–5268 · L5274 · L5294–5296 · L5349–5350 과 9/9 정확 일치) 로 CLI(`_cli_eval._load`) · API(`_eval_pair_w1h` 첫머리) · 12c 결속(`check_reuse_binding_w1h`) 전 경로가 `float()` 변환 전 원문 십진값과 관문 자릿수를 강제한다. 반례 전부(`-1e-324`, `-1e-400`, `1e-400`, `0.00000100000000000000005`, `0.7586099999999999999`, `0.0099999999999999999`, `sNaN`, `complex`, `Fraction`, `2**53+1`, `np.int64(2**53+1)`, `1e±999999999999999999`, 카나리 콜론 키) `TECH_ERROR` (`rc=2`, 비교 수치 `None`, 키 무유출) 차단, 정확한 `0` / `-0.0` / 봉인·생산자 JSON 133건 무거부, 경계 48+7 셈(`SELF-244`, `count_boundaries.py` 225,016 토큰 받아들인 뒤집힘 0 · 생산자 꼴 1,008 통과) 일치 확인 `[직접 재현 · 원자료 대조]`. |
| `W1HV04-P2-02` (`W1HHA-P202`) | P2 | **닫힘** | `_require_output_name_w1h` 가 `--out .` / `..` / `""` / `/` / `foo/..` / `///` 6종 모두 경로 연산 전 `rc=2` · `stderr=""` · `output_write_failed:output_path_without_name` · 파일 생성 0 으로 차단. `_silence_stream_w1h` 와 `main()` 종료 직전 `sys.stdout.flush()` 로 `PYTHONUNBUFFERED` 없는 닫힌 파이프(`--check-w1h`, `EVAL_W1H`, 명령 없음 `[]`, `stdout`/`stderr` 동일 파이프 `2>&1`) 및 POSIX `1>&-` 모두 `rc=2` · `Exception ignored` 0 확인(`test_57` 통과 + 독립 재현) `[직접 재현]`. |
| `W1HV04-P2-03` (`W1HHA-P203`) | P2 | **부분** | `main()` 이 `_build_parser_w1h()` 와 `ap.parse_args()` 를 `try` 로 감싸 실제 Python 3.14.10 에서 닫힌 `io.StringIO` 의 `ValueError` 탈출(traceback) 은 막고 `rc=2` 고정 코드(`OUTPUT_WRITE_FAILED`) 를 낸다. 그러나 `_argparse_kw_w1h()` 의 `color=False` 는 CPython 3.14.10 `HelpFormatter` 의 색 감지를 끄지 못해 `_build_parser_w1h()` 가 `step='CLI'` 에서 조기 종료되며, 실제 Python 3.14.10 공식 시험 스위트에서 `test_52` 와 새 `test_58` 이 실패한다 → **`W1HV05-P2-01`** (비차단) `[직접 재현]`. |
| `W1HV04-P3-01` (`W1HHA-P301`) | P3 | **닫힘** | `_json_safe` 에 `Decimal` 분기(`return str(x)`) 추가 확인: `Decimal("4.5900") → "4.5900"`, `Decimal("sNaN") → "sNaN"`, `test_59` 통과 `[직접 재현]`. |
| `W1HV04-P3-02` (`W1HHA-P302`) | P3 | **닫힘** | `check_reuse_binding_w1h` 가 12c 재계산에 `w1h_window` 가 있으면 `rule == "own_window_each_arm"` 정확 일치를 강제(`recomputed_w1h_window_rule_not_own`), `w1h_window` 가 없는 봉인 Stage 1 `t16` 은 정상 통과(`test_59` 통과 + 독립 재현) `[직접 재현]`. |

---

## 2. 새 P1 · P2 · P3

- **새 P1 (차단)**: **없음 (0건)**.

### [P2 · 비차단 · `W1HV04-P2-03` 잔여] `W1HV05-P2-01`: 실제 Python 3.14.10 에서 `ArgumentParser(color=False)` 가 `HelpFormatter` 색 감지를 끄지 못해 공식 시험 `test_52` · `test_58` 실패 `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1h.py` L2900–2970 (`_argparse_kw_w1h`, `_build_parser_w1h`); `scripts/test_suyoung_3d_wave1h.py` L2578 (`test_52`), L2965–3005 (`test_58`).
- **원인 (실제 CPython 3.14.10 `argparse.py` 추적)**: CPython 3.14.10 의 `ArgumentParser.__init__(..., color=False)` 은 내부에서 `add_argument('-h', '--help', ...)` → `_get_validation_formatter()` → `_get_formatter()` (L2732 `self.formatter_class(prog=self.prog)`) 를 부를 때 `color=self.color` 를 전달하지 않는다. 따라서 기본 `HelpFormatter.__init__(self, prog, ..., color=True)` (L182) 가 여전히 `self._set_color(True)` → `_colorize.can_colorize()` → 닫힌 `io.StringIO.isatty()` 를 호출해 `ValueError: I/O operation on closed file.` 를 던진다. `test_58` 의 흉내 함수 `init_314` 도 `color` 를 삼킨 채 `orig_init(self, *args, **kw)` 를 호출해 실제 3.14 에서는 같은 경로로 실패한다.
- **재현 명령**:
  ```bash
  python3 -I scripts/test_suyoung_3d_wave1h.py            # Python 3.14.10 에서 test_52 · test_58 실패
  python3 -u docs/reviews/agy_w1h_v05_recheck_evidence_20261216/verify_w1h_v05_recheck.py
  ```
- **기대값과 실제값**:
  - **기대**: 닫힌 `StringIO` 위에서 `_build_parser_w1h()` 가 통과하고 `EVAL_W1H`/`CHECK_W1H` 실행 뒤 콘솔 출력에서 `step='EVAL_W1H'` (또는 `'CHECK_W1H'`) · `rc=2` · `OUTPUT_WRITE_FAILED` 반환 (`test_52` · `test_58` 통과, `64/64 OK`).
  - **실제 (실제 Python 3.14.10)**: `main()` 보호로 traceback 탈출은 막아 `rc=2` · `OUTPUT_WRITE_FAILED` 는 반환되지만 `_build_parser_w1h()` 에서 실패해 `step='CLI'` 로 조기 종료 → `test_52` L2578 (`'CLI' != 'EVAL_W1H'`) · `test_58` L3000 (`'CLI' != 'EVAL_W1H'`) 실패 (`W1H_HEAVY=1` 전체 `62/64 OK · 2 FAIL`; `W1HV05_P2_01_PY314_HELPFORMATTER rc=2 step=CLI expected_if_fixed=CHECK_W1H`).
- **비차단 사유**: 계산 서버 환경은 Python 3.10.20 (요청자 보고 3.10/3.11/3.13 모두 `64/64 OK`) 이며, 실제 Python 3.14.10 에서도 POSIX CLI (`1>&-`, 깨진 파이프 `test_57`) 는 `rc=2` 로 정상 동작한다. 보고 숫자나 판정을 바꾸지 않는다.
- **권고 (차기 정리 시)**: `_argparse_kw_w1h()` 에서 `HelpFormatter` 의 `color` 인자를 확인해 `color=False` 를 고정하는 3줄 `HelpFormatter` 하위 클래스를 `formatter_class` 로 함께 넘기면 실제 Python 3.14.10 에서도 닫힌 `StringIO` 가 완전히 통과함을 직접 확인했다(`fix_verified=True`).

### [P3 · 비차단 · 알려진 한계] `W1HV05-P3-01`: `--help` 를 버퍼된 닫힌 stdout 파이프로 실행 시 `SystemExit(0)` 이 `main()` 의 `sys.stdout.flush()` 를 우회해 `rc=120` `[직접 재현]`
- **위치**: `scripts/suyoung_3d_wave1h.py` L3059–3076 (`main()`).
- **반례 · 기대값 vs 실제값**: `PYTHONUNBUFFERED` 없이 `suyoung_3d_wave1h.py --help` 의 `stdout` 을 닫힌 파이프에 연결하면 `ap.parse_args()` 가 도움말을 버퍼에 쓴 뒤 `SystemExit(0)` (`BaseException`) 을 던져 `main()` L3071 `sys.stdout.flush()` 를 건너뛴다 → 인터프리터 종료 시 `rc=120`, `stderr = 'Exception ignored while flushing sys.stdout: BrokenPipeError'` (`W1HV05_P3_01_HELP_BROKEN_PIPE`).
- **비차단 사유**: `main()` docstring 이 *"argparse's own usage exit stays as it is"* 로 명시한 범위이며, 실제 운영 명령(`--check-w1h`, `RUN_TAU2_16`, `EVAL_W1H`, `VERIFY_REUSE`, 명령 없음 `[]`) 은 모두 `rc=2` 로 닫혀 있다.

---

## 3. 요청서 §4 범위 · 지문 · 잠긴 생산자 자릿수 · 회귀 독립 교차검증

| 항목 | 요청자 보고 (요청서 §3) | agy 독립 재현 (실제 Python 3.14.10 · NumPy 2.5.4) | 일치 |
|---|---|---|---|
| 지문 6종 (`suyoung_3d_wave1h.py`, `test_suyoung_3d_wave1h.py`, 동결 `1g`, 잠긴 생산자 3) | 도구 `d073bc51…` · 시험 `05d34179…` · 잠긴 4종 무변경 | 6/6 SHA-256 완전 일치 `[직접 재현]` | 일치 |
| 변경 범위 (`516f5b264..c969bc0b7` `scripts`/`docs/data`, `e61f54f08..c969bc0b7` 등록) | `scripts/` 2파일 · `docs/data` 0 · 등록 A-8 `+2/-0` | `scripts/` 2파일(`suyoung_3d_wave1h.py` +279/-25, `test_suyoung_3d_wave1h.py` +420/-0) · `docs/data` 0 · 등록 A-8 `+2/-0` `[직접 재현]` | 일치 |
| `--check-w1h` · 사유 허용 목록 · 위생 · `check_doc_refs.py` | `CHECK_W1H_OK` · `v0.5` · `plan 54b21c27…` · 17/723 · rc 0 | 완전 일치 (`CR=0` · `BOM=0` · `check_doc_refs rc=0`) `[직접 재현]` | 일치 |
| 잠긴 생산자 관문 반올림 자릿수 (`WAVE1H_GATE_STORAGE_DIGITS` 9칸) | 생산자 L5266–5274 · L5294–5296 · L5349–5350 | `scripts/suyoung_3d_am_benchmark.py` 해당 9줄과 **9/9 정확 일치** `[직접 재현]` | 일치 |
| 실제 봉인·생산자 JSON 전수 (`docs/data/suyoung_3d_wave1*/**/*.json`) | 133개 거부 0 | `scanned=133, refused=0` `[직접 재현]` | 일치 |
| `count_boundaries.py` · `trace_gate_reads.py` 재실행 | 저장 출력과 같음 | `1,179 B` · `20,796 B` 둘 다 저장본과 **100% 바이트 일치**, stderr `0 B` `[직접 재현]` | 일치 |
| 동결 1G 시험 · 지난지난 회차 Codex `verify.py` | `20/20` · `27/27` | `20/20 OK` · `27/27` `posix/legacy.stdout` 와 바이트 일치 `[직접 재현]` | 일치 |
| 공식 `test_suyoung_3d_wave1h.py` (빠른 / `W1H_HEAVY=1`) | 3.10/3.11/3.13 `64/64 OK` (`3.14 미확인`) | 실제 Python 3.14.10: 빠른 `60 OK + 2 skipped + 2 FAIL`, `W1H_HEAVY=1` **`62/64 OK` (`test_16`·`test_16b` 통과, `test_52`·`test_58` 실패 = `W1HV05-P2-01`)** `[직접 재현]` | 3.14 잔여 확인(P2) |

---

## 4. 요청서 Q1–Q4 답

- **`Q1` (FIX-1 일반 규칙 + 관문 9칸 저장 자릿수 + 행 v0.4 규칙이 `H4-P101` · `W1HV04-P2-01` 부류를 닫는가)** `[직접 재현 · 원자료 대조]`: **닫힘**.
  - 모든 JSON 입력·API 기록의 수에 대해 `Decimal(repr(float(val))) == val` (일반 규칙) + 잠긴 생산자 원 코드와 9/9 일치하는 관문 9칸 저장 자릿수 + 행 규칙을 `float()` 전에 적용하므로, 통과한 토큰의 원문 십진값과 동결 함수가 `_dec` (`Decimal(str(float(v)))`) 로 읽는 값이 구성상 일치한다.
  - 경계 48+7 주변 225,016 토큰 뒤집힘 0, 생산자 꼴 1,008 및 실제 봉인·생산자 JSON 133건 거부 0, 특수 숫자 15종(`sNaN`·`complex`·`Fraction`·`2**53+1`·`1e±999999999999999999` 포함) 및 카나리 콜론 키 무유출 모두 독립 재현했다. 반례 없음.
- **`Q2` (저장 자릿수 규칙을 관문 9칸 + 행에만 걸고 생산자 위치·높이 칸에는 일반 규칙만 거는 처분)** `[직접 재현 · 추론]`: **받아들임**. 일반 규칙 위에서 원문 값 = `float64` 최단 표기 값이므로 위치·높이 칸에서 원문 ↔ `float` 판정 차이가 발생하지 않으며, 시험 고정물과도 충돌하지 않는다.
- **`Q3` (API 실패 짝 조기 종료 · `PARTIAL_NPZ_NOT_CHECKED` · 12c 결속 `w1h_window` 선택적 검사)** `[직접 재현 · 원자료 대조]`: **받아들임**.
  - API 에서 원문 검사를 통과하지 못한 짝이 동결 함수를 부르지 않고 비교 수치 없이(`None`) `TECH_ERROR` 로 마감되는 구조는 CLI 의 거부 파일 처리와 대칭이며, `PARTIAL_NPZ_NOT_CHECKED` (14c 원본 거부) ↔ `FULL` (12c 재계산만 거부 + 결속 실패 `TECH_ERROR`) 구분도 CLI 독립 재현에서 정확히 일치했다.
  - 12c 재계산에 `w1h_window` 가 있으면 `own_window_each_arm` 을 강제하고, 해당 키가 없는 봉인 Stage 1 `t16` 을 그대로 수용하는 처분도 타당하다.
- **`Q4` (FIX-2 · FIX-3 이 '고정 코드 · 비영 종료 · traceback 없음' 요구를 채우는가)** `[직접 재현]`: **운영 요구(고정 코드 · `rc=2` · traceback 없음)는 충족, 단 Python 3.14.10 인프로세스 닫힌 `StringIO` 에서 `step='CLI'` 조기 종료 잔여(`W1HV05-P2-01`)**.
  - FIX-2(이름 없는 출력 경로 6종 `rc=2` 고정 코드, `PYTHONUNBUFFERED` 없는 깨진 파이프 및 `2>&1` 및 POSIX `1>&-` 모두 `rc=2` · `Exception ignored` 0) 는 완전히 채웠다(유일 예외 `--help` 깨진 파이프 `SystemExit` 는 비차단 `W1HV05-P3-01`).
  - FIX-3 은 `main()` 보호로 실제 Python 3.14.10 에서도 traceback 탈출 없이 `rc=2` · 고정 코드를 내므로 운영 요구 자체는 충족하지만, `ArgumentParser(color=False)` 가 CPython 3.14 `HelpFormatter` 색 감지를 막지 못해 공식 시험 `test_52` · `test_58` 이 Python 3.14.10 에서 실패한다(`W1HV05-P2-01` · 비차단; 서버 Python 3.10.20 에는 무영향).

---

## 5. 닫힌 항목 · 닫지 않은 것 · 제한 자료 미열람 · 돌린 명령

- **닫힌 항목**: 지난 회차 agy 지적 4건(`W1HV04-P2-01` · `P2-02` · `P3-01` · `P3-02`), `SELF-244` 경계 48+7 셈 정정, 잠긴 생산자 9개 관문 자릿수 대조, 봉인·생산자 JSON 133건 무거부, 동결 1G `20/20`, 레거시 Codex `verify.py` `27/27`, `W1H_HEAVY=1` 무거운 14c 시험 `test_16`/`test_16b` 통과, `preregistration_draft.md` A-8 (`+2/-0`), Q1–Q4 (운영 요구 기준), 도구 v0.5 14c 본 평가 진입(`GO`).
- **닫지 않은 것 (알려진 한계 · 범위 밖)**:
  - 비차단 알려진 한계: `W1HV05-P2-01` (실제 Python 3.14.10 `HelpFormatter` 색 감지로 인한 `test_52` · `test_58` `'CLI' != 'EVAL_W1H'` 실패 — `W1HV04-P2-03` 잔여), `W1HV05-P3-01` (`--help` 깨진 파이프 `rc=120`).
  - 범위 밖 `[미확인]`: 이번 회차 Codex 판정문, 서버 블록 v0.5(리포 밖), 실제 GPU 2팔(`H1` · `H2`) CUDA 커널 실행 및 실제 14c `.npz` 상태 파일, 계산 서버 Python 3.10.20 실행.
- **제한 자료 미열람 확인**: Rint ② σ `verdict_results.json`, W_ad 23런 ③ 판정, `docs/data/req03_trackb_pellet_20261207/`, Stage 2B 결과, `docs/reviews/w_ad_req04_order_estimate_20261208.md`, Wave 1H 14c 결과(리포에 없음), 이번 회차 Codex 판정문 — 모두 0회 열람.
- **돌린 명령 (CPU 읽기·시험·합성 반례만, GPU/서버/새 MPM 런 0)**:
  1. `git fetch origin claude/stoic-knuth-NObVQ-backup` · `git checkout -b agy/review-w1h-v05-recheck-1216 c969bc0b7a827cd9e7a1365291a8457fb2020ead`
  2. `git diff --stat 516f5b264 c969bc0b7 -- scripts docs/data` · `git diff e61f54f08 c969bc0b7 -- docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md`
  3. `python3 -I scripts/suyoung_3d_wave1h.py --check-w1h` (`CHECK_W1H_OK`, `v0.5`, `plan_sha256 54b21c27bc3f…`)
  4. `python3 -I scripts/test_suyoung_3d_wave1h.py` (실제 Python 3.14.10: `60 OK + 2 skipped + 2 FAIL: test_52, test_58`)
  5. `W1H_HEAVY=1 python3 -I -W default scripts/test_suyoung_3d_wave1h.py` (실제 Python 3.14.10: `62/64 OK`, `test_16`/`test_16b` 통과, `2 FAIL: test_52, test_58`, `171.0 s`)
  6. `python3 -I scripts/test_suyoung_3d_wave1g.py` (`20/20 OK`)
  7. `python3 -B docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries.py` · `trace_gate_reads.py` (저장본과 100% 바이트 일치)
  8. `python3 -B -W default docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py` (`27/27` `posix/legacy.stdout` 바이트 일치)
  9. `python3 -u docs/reviews/agy_w1h_v05_recheck_evidence_20261216/verify_w1h_v05_recheck.py` (2회 연속 실행 `RUN1 == RUN2` 바이트 일치, `1,458 B`, stderr `0 B`, 내부 `check_doc_refs.py --quiet rc=0` 포함)
