# REIL-C4ENV-REBUILD-v2 정적 대조 · 코드 감사 기록 (`REBUILD_CROSSCHECK.md`)

- 대상 커밋: `f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9` (`claude/14-gate-code-review-9qkx05`)
- 대상 문서 · 코드:
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v2_20261215.md`: `8,072` B · sha256 `5ac9a109141053bfcaa6fc480edce322328d6f030cfba6592a58e0119d894640`
  - `docs/REIL_C4_ENV_REBUILD_REQUEST_v1_20261215.md`: `61,931` B · sha256 `eff01804d9f069e62e3e5e476f47e45bceb1e0439efb8b39ade548cd3a477de7`
  - `scripts/reil_c4_env_rebuild_run.py`: `69,412` B · sha256 `8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5`
  - `scripts/reil_c4_env_rebuild_harness.py`: `13,951` B · sha256 `19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8`
- 방법: 저장소 스크립트 · 시험 · 도구 실행/import 0, 네트워크 0, 작업 트리 변경 0 (`git archive` 읽기 전용 스냅샷 + 순수 stdlib 대조).

## 1. 고정 해시 · 보호 목록 · Diff · 근거 폴더 전수 대조 (원자료 대조)

| 검증 항목 | 결과 | 근거 |
|---|---|---|
| `protected_trees` (19개) vs 커밋 `f66aa5dd` git tree SHA | **19 / 19 일치** | `scripts/reil_c4_env_rebuild_run.py:102–123` |
| `protected_files` (15개) vs 커밋 `f66aa5dd` blob SHA-256 | **15 / 15 일치** | `scripts/reil_c4_env_rebuild_run.py:124–141` |
| 기존 보호 경로(`NS` · `NE` · `K` · `Pf` · `G` · v3 · C4-A 스크립트) diff (`cebca656..f66aa5dd`) | **변경 0** | `git diff --name-status` 빈 출력 |
| `rebuild_run_vs_v3.diff` / `rebuild_harness_vs_v3.diff` vs 실제 diff | **바이트 일치 (2 / 2)** | `difflib.unified_diff` 재계산 |
| `options.sha256` vs `NS/COBYQA_OPTIONS.json` | **일치 (`0317d11b...`)** | `reil_c4_env_rebuild_run.py:187` |
| A13: 원장(`REIL_PREREQUISITES_STATUS_20261004.md`) 내 승인 울타리 문자열 출현 | **0건 (`git log -S` 빈 목록)** | 커밋 `f66aa5dd` 기준 |
| 근거 폴더 추적 파일 수 · `.gitattributes` `-text` 규칙 | **41 / 41 추적 · 4규칙 존재** | `git ls-tree` · `.gitattributes` |
| 주 세션 재실행 로그 (`rerun_main_session/`) | 재현 v3 `0/8` → 새 `8/8` · 합성 `74/74` · 변이 `66/66` (`rc 0`, stderr `0 B`) | `RERUN_META.txt` · `MUTATION_RERUN_META.txt` |
| 비밀 토큰 · 이메일 패턴 스캔 (문서 2 · 코드 2) | **0건** | regex 스캔 |

## 2. S0–S10 실제 도구(`K` · `Pf` · `G`) CLI · 출력 스키마 정적 일치 대조 (Q2 · Q10 · Q11)

합성 시험에서 실행하지 못한 실제 도구 호출 경계(`v2 §B` '시험하지 못한 것')를 정적으로 전수 대조했다.

| 단계 | 실행기 호출 (`reil_c4_env_rebuild_run.py`) | 실제 도구 인터페이스 | 일치 여부 |
|---|---|---|---|
| S0 `00_bundled_check` | `:153` `P + [K, "bundled", "--bundled", ..., "--out", ...]` | `K:532–533,547` (`--bundled`, `--out`), `rc 0 ⇔ allowed_only` | **일치** |
| S4 `04a/04b_wheels_*` | `:161–164` `P + [K, "wheels", "--wheels", ..., "--expect", ..., "--out", ...]` | `K:534–536,547` (`--wheels`, `--expect`, `--out`) | **일치** |
| S7 `07_emit` | `:169` `[V, Pf, "emit", str(PR)]`, `PYTHONDONTWRITEBYTECODE=1`, `TMPDIR=R/tmp`, 사전 `Pf` sha 대조 | `Pf:222–234,254–258` (빈 폴더만 · 11파일 · `NS` 미접근) | **일치** |
| S8 `08_check` | `:170` `[V, Pf, "check", NS]`, `b"check OK"` 확인, 실패 시 `07_probe_diff` | `Pf:237–250` (`TemporaryDirectory` 사용 · `NS` 읽기만 · `check OK`) | **일치** |
| S9a `09a_records` + `records_vs_nov` | `:171–173, :669–697` `K records --venv R/venv --target R/pytest_t`, `observations.{science,test_tools}.files_not_in_any_record == 0`, 34 RECORD ↔ `NE` 바이트 대조 | `K:559–563` (`NEW_VENV`/`NEW_TARGET` 정확 일치) · `NE/09a_records.json:648–661` (키 이름 정확 일치) | **일치** (단 `:690` `k != 0`은 Python `False == 0` 미세 주의) |
| S9b `09b_seal` | `:174–175` `K seal --new PR --new-records E/09_records --records-report E/09a_records.json` | `K:542–545,565` (`OLD_SEAL` → `PR` 기대 바이트 대조) | **일치** |
| S9c `probe_vs_seal` | `:732–748` `PR ↔ NS` 11파일 바이트 + `options_problems` (`0317d11b...`, `"1.0"`, 4 구현 파일) | `NS/COBYQA_OPTIONS.json` 11파일 · 4 구현 파일 구조와 정확 일치 | **일치** |
| S9d `09d_env_gate` + `gate_report` | `:176, :191, :751–764` `P + [G, "--out", ...]`, `ok is True` + 8항목 이름 집합(`pins`..`seal`) | `G:17,369–370,411` (`CHECKS` 8항목 이름 · `ok` 키 · `os.walk(followlinks=False)` 링크 포함 탐지) | **일치** |

## 3. 정적 감사에서 발견한 틈 · 불일치 (요약)

1. **`CE-IF1` (`v1 §3-7` 승인 문안 ↔ `v2 §A` A1–A4 불일치)**: `v2:3–4`는 `v1 §3-7` 문안으로 실행 승인을 받는다고 적었으나, `v1 §3-7` (`L244–260`)은 자리표시자(`<요청서 v<k> 경로>`, `<64 hex>`, `<D1>`, `<sha>`)가 미충족이고, `A3`가 필수로 추가한 4번째 도구 `degradation-degeneracy/tools/env_profile.py`(`83b0d836...`)가 누락되었으며, `A1`–`A2`(하네스 `precheck`가 `SP₀`/`c4env18r_outer/precheck/` 첫 쓰기이며 실패 시 `SP₀`가 남아 별도 승인 없이 재시도 불가)가 반영되지 않았다(`v1 §3-1 P5:164` · `§7 D8:398`은 여전히 "precheck 쓰기 0" 서술).
2. **`CE-IF2` (`A13` 원장 운용 규칙 및 `sp.parent` 심볼릭 링크 사전 확인)**: `f66aa5dd` 시점 원장에 승인 울타리 문자열은 0건이나, 향후 검토 반입(§187–§188)에 해당 울타리 문자열이 들어가면 `git log -S`가 2건 이상을 반환해 실행이 구조적으로 막힌다(차단 기준 (d)). 또한 `harness.py:77` / `run.py:519`는 `sp.parent.is_dir()`만 보며 심볼릭 링크 여부를 검사하지 않으므로 승인 전 `sp.parent` 실제 디렉터리 확인이 필요하다.
3. **`CE-N1` (코드 미세 보강 — 비차단)**:
   - `reil_c4_env_rebuild_run.py:469`: `git diff --name-only rc HEAD -- *guarded *protected_trees`가 `returncode != 0`을 검사하지 않음(V3-N2와 같은 패턴; 단 `:451` `merge-base`, `:444–447` 도구 sha, `:486–489` 보호 tree/파일, `:481` `status rc` 이중 방어로 이번 실행 차단 수준 아님). `:472, :805` `porcelain` rc 미검사 및 `:438, :465` `--no-optional-locks` 누락도 동일 계열.
   - `reil_c4_env_rebuild_harness.py:77,199`: `sp.parent` 심볼릭 링크 검사 부재 및 `cfg["sp"].mkdir()`의 `OSError` 미포착(샌드박스 차단 시 통제된 `rc 2` 대신 `PermissionError` traceback `rc 1` — 여전히 쓰기 0·fail-closed).
   - `reil_c4_env_rebuild_run.py:690`: `if k != 0:` (`False == 0` 미세 주의 → `type(k) is not int or k != 0` 권장) 및 `rr.get("allowed_only") is True` 병행 확인.
   - `reil_c4_env_rebuild_run.py:65–66`: `TRAILER`에 11월 세션 URL(`session_0157zrP6GFu6cJF5x8CwZaEm`) 잔존.
