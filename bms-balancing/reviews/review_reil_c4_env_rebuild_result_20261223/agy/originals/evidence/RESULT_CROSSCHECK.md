# REIL-C4ENV-REBUILD-RESULT 독립 정적 검증 요약

- **대상 커밋:** `a2acdba5f128d922ad7031bdced1eeeec151c316` (`claude/14-gate-code-review-9qkx05`)
- **검증 방법:** 순수 Python 3 표준 라이브러리 읽기 전용 스크립트 2 종(저장소 스크립트 실행·import 0 · 네트워크 0 · 작업트리 변경 0)
- **자동 검증 결과:** **51 / 51 통과** (실패 0 · 비밀값 누출 스캔 0 건)

## 1. 커밋 사슬 및 변경 집합 검증

| 구분 | 커밋 SHA | 부모 | `gpgsig` 헤더 | 변경 파일 |
|---|---|---|---|---|
| 승인 커밋 | `1b9d75b420c923a01559f36da5caa3ef4eeb7928` | `594d5f94…` | 있음 | 원장 1 파일만 (덧붙임 +23 줄, 삭제 0, 울타리 0 → 1, `git log -S` 도입 커밋 1 건) |
| 실행기 결과 커밋 | `1f8921ff58a78c23675d80686fa9bcf582996ae7` | `1b9d75b4…` | 있음 | 정확히 `E2` 93 파일뿐 (blob SHA-1 전수 일치, 실행 전 부재, 이후 불변) |
| 커밋 뒤 관측 | `2b6cd0e0de97acd82bcdbcf0b9cde8b7364ed514` | `1f8921ff…` | 있음 | `E2_after` 30 파일 |
| 대상 커밋 | `a2acdba5f128d922ad7031bdced1eeeec151c316` | `2b6cd0e0…` | 있음 | 결과 보고서 · 원장 §204 · `E2_after` 2 파일 추가 + `README.txt` · `.gitattributes` |

- 보호 tree **19 / 19** 및 보호 파일 **18 / 18**: `8857ebcd` · `1b9d75b4` · `00_s0_precheck.json` · `10_end.json` · `1f8921ff` · `a2acdba5` 전수 불변.
- `.gitattributes`: 승인 커밋(`1b9d75b4`) 시점에 `evidence/reil_c4_env_rebuild_20261215/** -text` 및 `_after/** -text` 규칙이 이미 선행 커밋되어 있었음.
- `E2/00_runner_vs_v3.diff` (`146,633` 문자): `scripts/reil_c4_env_reseal_run.py` ↔ `scripts/reil_c4_env_rebuild_run.py` 의 실제 unified diff 와 바이트 일치.

## 2. 11 월 (`NE` · `NS`) ↔ 이번 (`E2`) 17 행 독립 대조

- **행 1 (interpreter 11 칸):** `NE` = `E2` 전수 일치 (`3.11.18`, GCC 13.3.0, glibc 2.39, `6,644,312 B`, `ca969be9…`, `is_symlink=false`).
- **행 2 (deb 3 · `dpkg -V` · source sha 2):** `3.11.18-1+noble1` 셋, `dpkg -V` 1 줄, `ensurepip/__init__.py` (`0f4e3b95…`) · `venv/__init__.py` (`8671bc58…`) 전수 일치.
- **행 3 (ensurepip 묶음 2):** `allowed_only=true`, `problems=[]`, `E2/00_bundled_check.json` ↔ `NE` 바이트 동일(`c74c312f…`).
- **행 4 (wheel 28 + 4):** `E2` = `NE` = `OE` `(name, size, sha256)` 정확 집합 일치 (과학 28 · 시험 4).
- **행 5–7 (RECORD 34 · 설치 바이트 · RECORD 밖 파일):**
  - `E2/09_records/`(30) + `09_test_tool_records/`(4) ↔ `NE`: **34 / 34 바이트 동일**.
  - 보존된 34 RECORD 원문 직접 CSV 파싱 결과: 총 **13,398 행** (`12,489` 과학 + `909` 시험) = 해시 있는 행 **7,657** + 해시 없는 행 **5,741** (`5,707` `.pyc` + `34` 자기 `RECORD` + `0` 기타).
  - `E2/09a_records.json` ↔ `NE` 바이트 동일(`73fad19d…`), 10 월 대비 변경 14 행(wrapper 13 + 선언된 `cacert.pem` 1), 원문 동일 28 파일.
  - `E2/09d_env_gate.json`: `7,657` 해시 행 일치(`334,320,440 B`), `5,707` 해시 없는 행 확인, 설명된 충돌 1 (`about-time-4.2.1.RECORD ../../../LICENSE`), `unlisted` 과학 `0` · 시험 `0`.
- **행 8–12 (옛 봉인 `NS` 11 파일 · Sobol 6 · COBYQA 옵션):**
  - `09c_probe_vs_seal.json` 11 / 11 `same=true`, `NS` 디스크 실파일 크기·sha256 및 `MANIFEST.json` (`44e7900e…`, 10 항목) 과 전수 일치.
  - Sobol `.npy` 6 파일: 헤더(`descr='<f8'`, `fortran_order=False`, `shape=(64, 4)`) 제거 뒤 2,048 B 원시 바이트 sha256 독립 재계산 결과 `SOBOL_PHASE_A.json` 및 보고서 §3 과 6 / 6 일치.
  - `COBYQA_OPTIONS.json`: 옵션 8 개, `initial_tr_radius` planned `"1.0"`, 구현 파일 4 개(`models.py` 없음), `options_guard.problems=[]`.
- **행 13–14 (`08_check` · `09d_env_gate`):** `08_check.stdout.log` = `"check OK\n"` (`rc=0`, stderr `0 B`), `09d_env_gate.json` 8 / 8 `ok=true` (`n_problems=0`, `rc=0`, `1.264 s`).
- **행 15–17 (경로 · 호스트 · 한도):**
  - 경로 문자열 일치(`SP₀/reil_env18/venv` — 재구축 폴더).
  - 호스트: `PIP_CERT` `186,636 B` → `184,024 B`, 여유 `25,768,771,584 B` → `59,480,334,336 B`, 커널 `6.18.44-fc-v4990`, 부팅 `2026-12-23T01:37:51Z`, `env_names` 4 갈래 차이는 `secret_shaped_present` 에서 `MAX_THINKING_TOKENS` 1 건 감소뿐.
  - 한도: 총 `37.008 s / 1,800 s`, S10 `0.596 s / 90 s`, 하네스 `37.099 s / 1,860 s`, 디스크 커밋 뒤 `559,654,053 B / 2,000,000,000 B`.

## 3. 단계 `*.meta.json` (13 개) · 로그 (28 개) · porcelain 감사

- 13 개 자식 프로세스 단계 모두 `rc=0`, `timed_out=false`, `group_survivors_killed=false`, `kill_unconfirmed=false`, 모든 `*.stderr.log` **0 B**.
- `network`: `02_download_science` · `03_download_test` 둘만 `"PyPI"`, 나머지 11 개는 `"0"`. `Downloading` 줄 S2 `56` / S3 `8` 모두 파일명 꼴(URL 꼴 `0`).
- 자식 환경 변수(`names_passed` 및 `removed_*`): 13 개 단계 모두 제거 목록 동일(`removed_secret_names` 14 · `removed_ca_names` 3 · `removed_pip_names` `["PIP_CONFIG_FILE"]` · `removed_py_names` 0 · `removed_log_names` 0). 넘긴 변수 중 `LD_*` 0, `SSLKEYLOGFILE` 없음, `PIP_*` 는 `PIP_CERT` (+ pip 4 단계 `PIP_CONFIG_FILE=/dev/null`), `PYTHON*` 는 `PYTHONUNBUFFERED` (+ S7/S8 `PYTHONDONTWRITEBYTECODE=1`), `GIT_*` 는 허용 비설정 4 이름(`GIT_ASKPASS`, `GIT_EDITOR`, `GIT_SSL_CAINFO`, `GIT_TERMINAL_PROMPT`).
- `00_porcelain_start.txt`: `0 B`. `10_porcelain_end.txt`: `63` 줄 = 커밋 `93` 파일 − `.log` `28` 개 − `10_porcelain_end.txt` − `10_end.json` 정확 일치.
- `E2/00_precheck_before_t0/*` ↔ `E2_after/harness_precheck/*`: 3 파일 바이트 동일.
- 시각 연대기: 부팅 `01:37:51Z` → 승인 커밋 `01:48:06Z` → precheck 직전 확인 `01:48:28Z` → precheck `01:48:33.557Z–01:48:34.286Z` → run `01:48:49.443Z–01:49:26.542Z` (`t0 = 01:48:49.502Z`, 결과 커밋 `01:49:26Z`) → run 뒤 확인 1 판 `01:49:48Z` / 수정 판 `01:49:59Z` → after 커밋 `01:53:17Z` → system `diff` `01:58:34Z` → 대상 커밋 `02:00:00Z`.
