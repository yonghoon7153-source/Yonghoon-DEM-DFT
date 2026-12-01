# REIL C4-ENV 새 환경 세대 (CPython 3.11.18) 재봉인 — 결과 보고서 (old→new 차이표 · 새 MANIFEST) · 2026-12-01

> 요청서 v3 (`docs/REIL_C4_ENV_RESEAL_REQUEST_v3_20261130.md` · `d5e2c18b…`) §4 · §6 의 "old→new 차이표와 새 MANIFEST 를 제출하고 멈춘다" 에 따른 제출물이다.
> 승인 = 원장 §145 (사용자 원문 "요청서 v3 §6 대로 실행 승인" · 승인 블록 커밋 `0e0e914`) · 실행 기록 = 원장 §146 · 이 제출 = 원장 §147.
> 이 문서의 수는 사본이다 — 정본은 아래 경로의 기록 (실행기가 S10 에서 커밋한 `1b0ce10` · 커밋 뒤 관측 문서 커밋 `1b5865d`) 이다.
> 이 문서의 수는 기록 파일에서 계산해 넣었고, 계산 때 기록끼리의 결속 (sha · tree · 수) 을 확인했다 (손으로 옮긴 수 없음).
> **새 봉인은 아직 채택하지 않았다.** 이 결과 검토가 수용되고 1저자가 확인한 뒤에만 C4 환경으로 연결한다 (요청서 v3 §4).
> 결과 검토는 1저자 결정으로 agy 한 창이다 (원장 §147 · Codex 창을 쓸 수 없음).
> E = `bms-balancing/evidence/reil_c4_env_20261124/` · `…_after/` = `bms-balancing/evidence/reil_c4_env_20261124_after/` · `SP` = 요청서 v3 §1-3 의 세션 스크래치.

## §0 한눈에

| 항목 | 결과 | 기록 |
|---|---|---|
| 승인 · 결속 | 원장의 승인 블록 1 개 (도입 커밋 `0e0e914`) · 요청서 v3 sha · 요청 커밋 `6b86fd4` · 실행기 · 하네스 · 대조기 sha 가 지금 저장소 파일 · E 의 사본 · 하네스가 띄운 실행기 sha 와 같다 | `E/00_approval.json` · `E/00_s0_precheck.json` · `…_after/harness_run/outer_return.json` |
| precheck (1 회) | 하네스 rc 0 · 문제 0 · 1.628 s | `…_after/harness_precheck/` · S0 이 복사한 원문 `E/00_precheck_before_t0/` |
| run (1 회 · 재시도 0) | 하네스 rc 0 (실행기 rc 0) · 38.776 s · 남은 자손 0 · 상한 정지 없음 · stderr 0 B. 단계 13 개 모두 rc 0 · timeout 0 · 단계 정리 0 · 종료 미확인 0 · `08_check` = `check OK` | `…_after/harness_run/` · `E/*.meta.json` · `E/10_end.json` |
| 대조 다섯 (요청서 §1-8) | ensurepip 묶음 2 (S0) · 과학 wheel 28 (S4a) · 시험 wheel 4 (S4b) · RECORD 30 + 4 (S9a) · 봉인 11 (S9b) — **모두 `allowed_only` · 문제 0** | `E/00_bundled_check.json` · `E/04a_*.json` · `E/04b_*.json` · `E/09a_records.json` · `E/09b_seal.json` |
| 채택 보류 표지 | 없음 (RECORD 밖 파일 과학 0 · 시험 0) | `E/09a_records.json` `observations` |
| 한도 | 전체 38.668 s / 1,800 s · S10 0.309 s / 90 s · 디스크 556,220,297 B / 2,000,000,000 B (표본 최대) | `…_after/11_after_commit.json` |
| 커밋 | 실행기 커밋 `1b0ce10` (부모 = 승인 커밋) · 97 파일 = 새 봉인 11 + 기록 86 · 그 밖 0 · 스테이지 집합 = 커밋 변경 집합 · 비밀값 검사 0 건 (커밋 본문). 커밋 뒤 관측은 문서 커밋 `1b5865d` (재실행 없음) | 커밋 본문 · `…_after/11_after_commit.json` |
| 보호 대상 | S0 이 잰 보호 tree 14 · 파일 7 이 S10 과 지금 HEAD 에서 같다 (옛 봉인 tree `f4384bb265cc…` 포함) · 보호 경로의 작업트리 변경 0 | `E/00_s0_precheck.json` · `E/10_end.json` |
| 새 봉인 | `bms-balancing/reil_c6_rebuild_20261124/` (tree `26ddf79ad449…`) · **MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e`** | §4 |

## §1 조건 1 — 승인 · 고정 표 · 명령 · cwd · 원점 · 시작 / 끝 HEAD · 작업트리

- **승인 블록** — 원장 §145 에 하나뿐이다 (도입 커밋 `0e0e914`). 사본은 `E/00_approval.json` (블록 · 블록 커밋 · t0 2026-12-01T00:29:30.268Z).
  블록의 요청서 경로 · sha = 요청서 v3 (`d5e2c18b5c04…`) · 요청 커밋 `6b86fd4` · 실행기 `5641fb002492…` · 하네스 `4093622047c8…` · 대조기 `b7458055261f…`.
- **실행기 · 하네스 사본** — `E/00_runner.py` = 고정 실행기 · `E/00_harness.py` = 고정 하네스. 10월 대비 diff 는 `E/00_runner_vs_oct.diff` (`c382ee7a83c3…`).
  이 diff 는 요청 커밋 근거 폴더의 `runner_vs_oct.diff` 와 바이트가 같다. precheck 원문은 S0 이 `E/00_precheck_before_t0/` 로 복사했다.
- **S0 이 잰 것** (`E/00_s0_precheck.json`):
  - interpreter `/usr/bin/python3.11` — 6,644,312 B · `ca969be9adfb…` · CPython 3.11.18 · 빌드 main · Oct 26 2026 15:28:55 · GCC 13.3.0 · glibc 2.39 · x86_64 · 링크 아님.
  - deb 3 (`libpython3.11-stdlib 3.11.18-1+noble1` · `python3.11-minimal 3.11.18-1+noble1` · `python3.11-venv 3.11.18-1+noble1`). `dpkg --verify` 는 ensurepip pip wheel 한 줄뿐이다 (`??5??????` — 요청서 §0 의 알려진 변경).
  - ensurepip · venv 소스 sha · `PIP_CERT` 파일 (크기 · sha 만 · 경로는 적지 않음) · `~/.netrc` 없음 · 빈 디스크 25,768,771,584 B · 보호 tree 14 · 보호 파일 7.
  - 스테이지된 것 0 · porcelain 0 줄.
- **단계마다** `E/<단계>.meta.json` — argv · cwd · env (넘긴 이름 · 뺀 이름 넷 갈래 · 실행기가 넣은 값) · 시각 (UTC · 원점 상대) · rc · timeout · 정리 표지 (`group_survivors_killed` · `kill_unconfirmed`). stdout / stderr 원문은 같은 이름의 `.log`.
- **HEAD** — 시작 = 승인 커밋 `0e0e914` (S0) · S10 의 커밋 전 HEAD 같음 (`10_end.json` `head_before_commit`) · 끝 = 실행기 커밋 `1b0ce10` (부모 = 승인 커밋).
- **작업트리** — 시작 `E/00_porcelain_start.txt` (0 줄) · 끝 `E/10_porcelain_end.txt` (69 줄 · S10 의 커밋 전).
  - 끝 목록 69 줄은 모두 추적 안 된 (`??`) 새 봉인 · E 파일이다. 커밋 97 파일에서 `.gitignore` 에 걸리는 `*.log` 26 개 (커밋은 `-f`) 와
    그 뒤에 쓴 `10_porcelain_end.txt` · `10_end.json` 을 뺀 집합과 정확히 같다.

## §2 조건 2 — 환경 · 배포판 · RECORD · 충돌 (old = 2026-10-13 수용 세대 · new = 이번)

| 항목 | old | new | 판정 |
|---|---|---|---|
| Python 판 | 3.11.17 | 3.11.18 | 선언된 차이 (§1-2) |
| Python 빌드 | main · Oct  1 2026 15:41:07 | main · Oct 26 2026 15:28:55 | 선언된 차이 (§1-2) |
| 구현 · 플랫폼 · libc | CPython · Linux x86_64 · glibc 2.39 | 같음 | 같음 |
| BLAS · LAPACK (PROFILE `build_dependencies`) | numpy: BLAS scipy-openblas 0.3.31.188.0 · LAPACK scipy-openblas 0.3.31.188.0 / scipy: BLAS scipy-openblas 0.3.30 · LAPACK scipy-openblas 0.3.30 | 같음 | 같음 (값 전체가 같다) |
| PROFILE 의 그 밖 값 (패키지 · COBYQA 구현) | — | — | 같음 (바뀐 키는 위 둘뿐) |
| ensurepip 묶음 2 (S0) | pip 24.0 · setuptools 79.0.1 | setuptools = 10월 sha · pip = §1-2 의 새 크기 · sha | 허용 (`bundled`) |
| 과학 wheel 28 · 시험 wheel 4 (S4a · S4b) | 10월 `04_artifacts_science.json` · `04_artifacts_test.json` | 이름 · 크기 · sha256 정확 집합 | 같음 (차이 0) |
| 과학 배포판 (lock) | 30 = wheel 28 + ensurepip 의 pip · setuptools | 같은 30 (이름 · 판) | 같음 |

- **lock 머리줄 `#@` 9 줄** — 바뀐 것은 `#@ python "3.11.17"` → `#@ python "3.11.18"` 한 줄뿐이다. 그 밖 8 줄 (`profile` · `implementation` · `system` · `machine` · `libc` · `files` · `collision` · `dists_without_record`) 은 바이트가 같다.
  - `#@ files {"verified": 7187, "unhashed": 5301, "mismatches": 1, "explained_collisions": 1}` (옛 · 새 같음).
  - `#@ collision` — `claimed_by` = about-time · alive-progress (옛 · 새 같음).
- **lock 의 배포판 줄** — 바뀐 줄은 record-sha 칸뿐인 넷이다: cffi==2.1.1 · fonttools==4.66.1 · numpy==2.4.6 · pip==24.0. 기대 목록 (cffi · fonttools · numpy · pip) 그대로이고, 새 값은 보존된 새 RECORD 원문에서 계산했다 (S9b).
- **RECORD 대조 (S9a)** — 34 원문 · 행 13,398 · 원문 바이트가 옛것과 같은 RECORD 28 (다른 것 6: cffi-2.1.1 · fonttools-4.66.1 · numpy-2.4.6 · pip-24.0 · pygments-2.21.0 · pytest-9.1.1).
  - 해시 있는 행 7,657 행을 실제 설치 바이트 · 크기와 대조했고 모두 같다.
  - 값이 달라진 행은 두 갈래뿐이다.
    - **wrapper 13 행** — cffi-2.1.1 1 · fonttools-4.66.1 4 · numpy-2.4.6 2 · pip-24.0 3 (과학 10) / pygments-2.21.0 1 · pytest-9.1.1 2 (시험 3). 첫 줄만 옛 venv 경로로 되돌린 바이트가 옛 행의 해시 · 크기와 같다.
    - **선언 1 행** — `pip-24.0.RECORD` 의 `pip/_vendor/certifi/cacert.pem` : `sha256=eU0Dn_3y…` · 281,617 B → `sha256=EtCzPV1H…` · 273,525 B (§1-8 의 값 그대로).
  - 설명된 충돌 1 건 — `../../../LICENSE` (about-time ↔ alive-progress) · 디스크 바이트 = 주인 (alive-progress) 행.
  - 보존 — 새 RECORD 원문 30 + 4 을 `E/09_records/` · `E/09_test_tool_records/` 에 바이트 그대로 두었다 (보존본 sha = S9a 보고의 `new_raw_sha256`).
  - RECORD 밖 파일 과학 0 · 시험 0 → 채택 보류 표지 없음.
  - 이것은 "전체 환경의 모든 바이트 동일" 이 아니다 (pyc 내용 · venv 의 interpreter 링크는 대조 밖 · 요청서 §8-3 규칙 3).

## §3 조건 3 — COBYQA 옵션 · 구현 · Sobol 6 (`.npy` sha · raw sha 각각)

| 배열 | shape | `.npy` sha256 | raw float64 LE sha256 | old · new |
|---|---|---|---|---|
| `A0_their_box_seed0` | 64 × 4 | `916ac3733713bc49…` | `6b9d62ada1cf8a11…` | 같음 · 같음 |
| `A0_their_box_seed1` | 64 × 4 | `0e8daccaf05476af…` | `569ecedbb2404e8f…` | 같음 · 같음 |
| `A1_A2_wide_box_seed0` | 64 × 4 | `2e7ba141ddf09bac…` | `597d508bfd674976…` | 같음 · 같음 |
| `A1_A2_wide_box_seed1` | 64 × 4 | `72a3372631a51496…` | `8f45db97c6ef4335…` | 같음 · 같음 |
| `unit_seed0` | 64 × 4 | `e8ca4cc02dfc2f8c…` | `61cc7df6394db515…` | 같음 · 같음 |
| `unit_seed1` | 64 × 4 | `870eec2c46821e15…` | `2dc1036459e806cb…` | 같음 · 같음 |

- raw sha 는 봉인의 `SOBOL_PHASE_A.json` 값이다. 이 보고서를 만들 때 stdlib 로 `.npy` 머리 (`<f8` · C 순서 · (64, 4)) 뒤의 바이트를 따로 해시해 같음을 확인했다 (numpy 를 쓰지 않음).
- `COBYQA_OPTIONS.json` 은 옛 봉인과 **바이트가 같다** — 옵션 8 (disp · f_target · feasibility_tol · final_tr_radius · initial_tr_radius · maxfev · maxiter · scale) · 구현 파일 4 의 sha · 합성 호출 결과 · `accepted` true.
- `SOBOL_PHASE_A.json` 도 바이트가 같다.

## §4 조건 4 — 새 봉인 · 옛 봉인 (각각 독립 식별)

| 파일 | old (`reil_c6_rebuild_20261013/`) | new (`reil_c6_rebuild_20261124/`) | old→new | S9b |
|---|---|---|---|---|
| `COBYQA_OPTIONS.json` | 2,823 · `0317d11b240a948f…` | 2,823 · `0317d11b240a948f…` | 바이트 같음 | 기대 바이트와 같음 |
| `MANIFEST.json` | 954 · `4f12094897b53463…` | 954 · `44e7900e5ab280b9…` | 정해진 자리만 다름 | 기대 바이트와 같음 |
| `PROFILE.json` | 2,728 · `50f2c7fb176910da…` | 2,728 · `4fd9d29e5ec6a3f6…` | 정해진 자리만 다름 | 기대 바이트와 같음 |
| `REIL_C6.lock.txt` | 4,117 · `ea91156cac99fac1…` | 4,117 · `d550457a0bfb782e…` | 정해진 자리만 다름 | 기대 바이트와 같음 |
| `SOBOL_PHASE_A.json` | 2,641 · `887654728fc3d58c…` | 2,641 · `887654728fc3d58c…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_A0_their_box_seed0.npy` | 2,176 · `916ac3733713bc49…` | 2,176 · `916ac3733713bc49…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_A0_their_box_seed1.npy` | 2,176 · `0e8daccaf05476af…` | 2,176 · `0e8daccaf05476af…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_A1_A2_wide_box_seed0.npy` | 2,176 · `2e7ba141ddf09bac…` | 2,176 · `2e7ba141ddf09bac…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_A1_A2_wide_box_seed1.npy` | 2,176 · `72a3372631a51496…` | 2,176 · `72a3372631a51496…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_unit_seed0.npy` | 2,176 · `e8ca4cc02dfc2f8c…` | 2,176 · `e8ca4cc02dfc2f8c…` | 바이트 같음 | 기대 바이트와 같음 |
| `sobol_unit_seed1.npy` | 2,176 · `870eec2c46821e15…` | 2,176 · `870eec2c46821e15…` | 바이트 같음 | 기대 바이트와 같음 |

- **새 MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e`** (옛 `4f12094897b53463097e78dafc0bfe5f37c1d76bb1a6266c0a907d755fb2ebdc`).
  - 바뀐 항목은 `PROFILE.json` · `REIL_C6.lock.txt` 둘뿐이고, 그 밖 8 항목은 sha 가 같다. 10 항목 모두 새 파일의 sha 와 맞는다.
- 새 lock `d550457a0bfb782e278200b957f39e6ef9daac8fd48680e2e1888b4caff7de59` · 새 PROFILE `4fd9d29e5ec6a3f600b5506ac3a0b374c78f94478b5ce74cc1555f79aca08f52` · 새 봉인 tree `26ddf79ad449eb0906cb38fd42e157d812d578df`.
- 옛 봉인 (tree `f4384bb265ccd73ffc39cd4a43d7507014234bde`) · 그 기록 · C4-0 · C4-E 기록은 바이트가 그대로다 (S0 의 보호 tree = S10 = 지금 HEAD).
- 새 lock 을 과거 실행이 썼다고 소급 기록하지 않는다. C4-E 결과 (3.11.17 세대) 의 이월도 주장하지 않는다 (요청서 v3 §7 Q2).

## §5 조건 5 — 시간 · 디스크 · 최종 기록의 관측 경계

| 단계 | 그룹 | 시작 s | 끝 s | 걸린 s | timeout s | rc |
|---|---|---|---|---|---|---|
| S0-checks | S0 | 0.000 | 0.444 | 0.293 | 60.0 | 0 |
| 00_bundled_check | S0 | 0.444 | 0.659 | 0.215 | 59.556 | 0 |
| 01_venv | S1 | 0.661 | 4.040 | 3.379 | 120.0 | 0 |
| 02_download_science | S2 | 4.041 | 17.805 | 13.764 | 480.0 | 0 |
| 03_download_test | S3 | 17.816 | 19.186 | 1.37 | 120.0 | 0 |
| 04a_wheels_science | S4 | 19.196 | 19.411 | 0.216 | 30.0 | 0 |
| 04b_wheels_test | S4 | 19.412 | 19.477 | 0.065 | 29.784 | 0 |
| 05_install_science | S5 | 19.478 | 32.342 | 12.864 | 300.0 | 0 |
| 06_install_test | S6 | 32.373 | 34.044 | 1.671 | 120.0 | 0 |
| 07_emit | S7 | 34.071 | 35.544 | 1.472 | 180.0 | 0 |
| 08_check | S8 | 35.545 | 36.714 | 1.169 | 180.0 | 0 |
| 09a_records | S9 | 36.740 | 38.060 | 1.32 | 120.0 | 0 |
| 09b_seal | S9 | 38.061 | 38.326 | 0.265 | 118.679 | 0 |

- **원점** t0 = 2026-12-01T00:29:30.268Z (monotonic 기준 · S0 첫 명령 직전).
  - `S0-checks` 의 걸린 s 는 S0 점검의 측정값 (`00_s0_precheck.json` `elapsed_s`) 이다. 끝 s 는 기록 폴더 · 사본 · S0 기록을 쓴 뒤의 시각이다.
- **커밋 전 기록** `10_end.json` = +38.475 s (`PRE_COMMIT` · S10 `PENDING`).
- **커밋 밖** `11_after_commit.json` = S10 38.359–38.668 s · 전체 끝 38.668 s.
  - 이 값은 마지막 du 뒤의 값이다. 그 파일 쓰기와 그 뒤 반환은 담지 않는다.
- **하네스 바깥 반환** = 38.776 s (2026-12-01T00:29:30.227Z → 2026-12-01T00:30:09.004Z · 하네스 시작 원점 · 실행기 종료와 정리 뒤).
  - 바깥 상한은 1,860 s 로, 종료 시도 시작 시각이다 (정리 예산 20 s 는 그 뒤).
  - 하네스를 부른 Bash 도구의 반환은 `…_after/bash_tool_run_output.txt` (배경 출력 파일).
- **디스크 표본** (B · `du -sb` 합 · 표본 최대 · 연속 peak 아님 · 메모리 한도 아님): S2 120,139,635 · S3 121,812,021 · S5 543,040,925 · S6 555,058,649 · S8 555,096,625 · S9 556,207,034 · S10-pre-commit 556,207,089 · 커밋 뒤 556,220,297.
- 내부 snapshot 과 외부 wall 은 더하지 않았다.
- 하네스 출력 원문 (`SP/c4env18_outer/precheck/` · `run/`) 과 `SP/reil_env18/11_after_commit.json` 은 `…_after/` 의 사본과 바이트가 같다.

## §6 조건 6 · 7 — C4 연결 제안 (이 검토가 수용되고 1저자가 확인한 뒤에만 효력)

- **연결할 것**
  - 봉인 `bms-balancing/reil_c6_rebuild_20261124/` · 기대 MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e`.
  - venv `SP/reil_env18/venv` (interpreter `/usr/bin/python3.11` · `ca969be9adfb…`) · 시험 도구 `SP/reil_env18/pytest_t`.
  - 옛 `reil_c6_rebuild_20261013` · `SP/reil_c4env` 는 암묵적으로 쓰지 않는다 (C4-0 · C4-E 기록의 `SP/reil_c4env/venv` 는 3.11.17 세대).
- **C4-A v4 의 환경 결속 두 자리** — 별도 정정 기록 `docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (정확 좌표 · old → new · 새 식별 · 효력 조건 · v4 의 그 밖 바이트 그대로 · v5 는 쓰지 않음 — 요청서 v3 §7 Q1).
- **check 1 회의 인정 (조건 7)** — 10월 판정처럼, 같은 코드 · 환경 · 봉인 식별이 유지될 때만 이번 `08_check` 1 회 (`check OK`) 를 C4 의 전체 환경 자기점검 1 회분으로 인정하자는 안이다.
  환경이 다시 바뀌면 그 결속은 무효다.
- **C4-A 실자료 실행 전 E3a 재확인** 여부는 그 실행 요청서에서 정한다 (요청서 v3 §7 Q2 그대로). 이 제출은 그것을 주장하지 않는다.

## §7 복원 규칙 6 항 (검토자 §5 · 요청서 v3 §8-3) ↔ 이번 증거

| 규칙 | 내용 (요약) | 이번 증거 |
|---|---|---|
| 1 | interpreter 파일 SHA · 판 · 빌드 · deb · 절대 경로 · OS / libc / 수치 라이브러리 profile · source · 도구 SHA · argv / cwd · 유효 환경 고정 (경로 · 계수가 다르면 같은 복원이 아님) | §1 의 S0 값 (interpreter · deb · 소스 sha · 도구 sha) · §2 표 (BLAS / LAPACK 값 같음) · 단계 meta (argv · cwd · env). 경로 · interpreter 가 달라 **같은 복원이 아니라 새 세대** 다 |
| 2 | 설치 전 wheel 32 + ensurepip 2 를 이름 · 크기 · SHA 로 대조 · 출처 설정 제한 | S4a / S4b = 28 + 4 정확 집합 (10월 기록 · 차이 0) · S0 `bundled` (선언 1 행) · 출처: S2 · S3 argv 의 `--index-url https://pypi.org/simple` · extra index / find-links 0 · 설치는 `--no-index --find-links` · 자식 env 의 `PIP_*` = `PIP_CERT` + 실행기의 `PIP_CONFIG_FILE=/dev/null` · CA 이름 3 뺌 (CURL_CA_BUNDLE · REQUESTS_CA_BUNDLE · SSL_CERT_FILE) · `Downloading` 줄 꼴 (§8) |
| 3 | RECORD 30 + 4 원문 비교 · 해시 있는 행 = 설치 바이트 · 해시 없는 행 · wrapper · 충돌의 허용 집합 · `pytest_t` 별도 결속 · "전체 환경 바이트 동일" 이라 부르지 않음 | §2 의 RECORD 대조 (원문 같음 28 · wrapper 13 · 선언 1 · 해시 행 7,657 · 충돌 1 · 밖 파일 0 · 0) · 보존 원문 30 + 4 · 그 이름을 쓰지 않음 |
| 4 | emit 1 + check 1 · 봉인 11 정확 바이트 · 합성 COBYQA 2 · Sobol 2 · 과거 check 대체 금지 · 수용 봉인 불변 · 새 출력 위치 | 단계 표에 `07_emit` 1 · `08_check` 1 뿐 (check 안의 emit 포함 합성 COBYQA 2 · Sobol 2 — 승인 범위) · S9b 11 파일 기대 바이트 · 옛 봉인 tree 그대로 · 새 위치 `reil_c6_rebuild_20261124/` |
| 5 | 지정 경로 · 1 회 · 1,800 s · 2,000,000,000 B · S10 포함 단일 원점 · 단계별 상한 · 실패 시 중지 · 원본 보존 · fallback 금지 · 기존 경로 삭제 / 덮어쓰기 금지 | precheck 1 · run 1 · 재시도 0 · 38.668 s · 556,220,297 B · 단일 원점 t0 · 단계 timeout 표 (§5) · 정지 없음 (`stopped` null) · 보호 tree 14 · 파일 7 그대로 · 새 경로만 씀 (S0 에서 없음을 확인) |
| 6 | 별도 사용자 승인 뒤에만 · 어느 식별이든 다르면 설치 전 / 발견 즉시 중지 · 새 세대인지 재검토 | 원장 §145 의 승인 뒤 · precheck · S0 · S4 의 식별 대조 통과 뒤 설치 · 새 세대 재검토 = 요청서 v1–v3 와 그 검토 (§137 · §141 · §144) |

## §8 관측 (판정 밖 · 읽기만)

- **run 뒤 기계 재시작.**
  - 세션 기계가 run (t0 2026-12-01T00:29:30.268Z) 과 커밋 뒤 관측 커밋 (2026-12-01T00:31:45+00:00) 뒤에 다시 켜졌다 — 지금 부팅 시각 (`uptime -s` · UTC) 2026-12-01 10:50:58 · 커널 `6.18.44-fc-v1045`.
  - 2026-11-30 세션 환경 정보의 커널 표기는 `6.18.44-fc-v880` 이었다 (기록 파일이 아니라 세션 관측).
  - 남은 것: `SP/reil_env18/` 에 venv · `pytest_t` · wheel 두 폴더 · `tmp` · `11_after_commit.json` 이 있다.
  - 지금 읽기로 본 값은 S0 기록과 같다: `/usr/bin/python3.11` (6,644,312 B · `ca969be9adfb…`) · deb 3 판 · `glibc 2.39` · venv `python` 의 실제 경로.
  - 이 관측은 sha256 · 판 · 목록 읽기뿐이다 (venv · pip 실행 0). venv 안 파일 바이트는 다시 보지 않았다 → 질문 R5.
- **파일 호스트 (간접 · 요청서 §1-5)** — `Downloading` 줄은 S2 56 (메타데이터 28 · wheel 28) · S3 8 (메타데이터 4 · wheel 4) 이다.
  - 전부 파일 이름 꼴이고 URL 꼴은 0 이다.
  - 그래서 **pip 이 처리한 Link 의** 호스트가 `files.pythonhosted.org` 다. redirect 뒤의 최종 응답 호스트도, 프록시의 실제 접속도 아니다 — 독립 네트워크 감사가 아니다.
- **자식 env** — 비밀 형태 이름은 이름만 기록하고 뺐다 (단계당 최대 15). PIP 이름 중 뺀 것: PIP_CONFIG_FILE (실행기가 `/dev/null` 로 다시 넣음). PYTHON* 넷은 원래 없었다 (뺀 이름 0).
- **남는 위험 (원장 §138 수용 그대로)** — ensurepip pip wheel 을 바꾼 주체 · 원래 출처는 확인하지 못했다.
- **지난 회차 비차단 셋 (ENV18-V3-N1–N3 · 원장 §144 · 다음 세대 정정)** — 이번 run 에서 드러난 영향은 없다.
  - N2 (S10 조기 중단 때의 기록) — 조기 중단이 없었고, `11_after_commit.json` 에 `protected_changed` 가 있다 ([]).
  - N3 (sweep 의 pid 키) — 남은 자손이 없었다 (`sweep.found` []).
  - N1 은 주석 · 문구다.

## §9 질문 (결과 검토 · 요청 ID `REIL-C4ENV-RESEAL-RESULT`)

| # | 질문 | 우리 안 |
|---|---|---|
| R1 | §0–§5 의 old→new 표 · 수가 기록 (경로 · tree) 과 맞는가 | 맞다고 본다 (보고서 생성 때 기록끼리의 결속을 확인) |
| R2 | 그 차이가 요청서 v3 §1-8 의 허용 목록 안에 있는가 → 새 봉인 `reil_c6_rebuild_20261124` (MANIFEST `44e7900e5ab2…`) 를 수용해 C4 환경으로 연결해도 되는가 | 된다고 본다 (대조 다섯 모두 허용만 · 채택 보류 없음 · 보호 대상 그대로) |
| R3 | C4-A v4 결속 정정 2 줄 (정정 기록) 이 맞는가 · v5 없이 정정 기록으로 충분한가 | 맞다고 본다 — 효력은 R2 수용 · 1저자 확인 뒤 |
| R4 | 이번 check 1 회를 C4 의 전체 환경 자기점검 1 회분으로 인정하는가 (10월 판정과 같은 조건) | 인정을 청한다 |
| R5 | run 뒤 기계 재시작 (§8) — C4 연결 전에 따로 확인이 필요한가 | C4-A 시작 때 읽기 전용 확인 (interpreter sha · venv 의 RECORD 해시 행 = 설치 바이트 · 봉인 11 sha) 을 첫 단계로 넣자는 안 — 설치 · pip · emit · check 는 하지 않는다 |
| R6 | RECORD 밖 파일 관측 (과학 0 · 시험 0) 을 다음 세대의 기준으로 삼는가 (요청서 v3 §7 Q4) | 삼자는 안 — 다음 세대 요청서에서 판정 기준으로 쓸지 정한다 |
| R7 | 남는 지적이 작은 것뿐이면 조건부 수용 (`ACCEPT_IF`) 으로 답해 줄 수 있는가 | 조건은 C4 연결 전에 문서 정정 1 회로 반영한다 |
