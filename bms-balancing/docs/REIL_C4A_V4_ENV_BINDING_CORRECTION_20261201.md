# REIL C4-A 구현 요청서 v4 — 환경 결속 정정 기록 (C4-ENV 새 세대) · 2026-12-01

> 요청서 v4 (`docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` · `85e148b41840a0d3d98eb08ec0adae7e8b39f64bc5d3c44d2165723b9da74db2` · 563 줄) 는 고치지 않는다. 이 기록이 그 두 자리의 정정이다.
> 근거 (C4-ENV 재봉인 요청서 v3 원문):
> - §6 문안 — "C4-A 요청서 v4 (`85e148b4…`) 의 환경 결속 두 자리 — §4-3 (318 행) 의 C6 봉인 · §6-2 (458 행) 의 봉인 venv — 를 새 세대로 바꾸는 정정은 결과 검토에서 따로 확인받습니다."
> - §7 Q1 의 우리 안 — "결과 검토 발송문에 "v4 결속 정정 2 줄" (옛 값 → 새 값 · 그 밖 v4 바이트 그대로) 을 붙여 같은 회신에서 확인받는다. v5 를 따로 쓰지 않는다."
>
> v4 의 그 밖 바이트는 그대로다. `SP` = 요청서 v3 §1-3 의 세션 스크래치.

| # | 좌표 | old (v4 바이트) | new | 새 식별 |
|---|---|---|---|---|
| 1 | §4-3 입력 · 318 행 | "C6 봉인 (`4f120948…`)" | "C6 봉인 (`44e7900e…` — `bms-balancing/reil_c6_rebuild_20261124/` · C4-ENV 새 세대 CPython 3.11.18)" | MANIFEST `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · tree `26ddf79ad449eb0906cb38fd42e157d812d578df` |
| 2 | §6-2 환경 · 458 행 | "봉인된 venv (C4-ENV identity)" | "봉인된 venv (C4-ENV identity = 새 세대 — `SP/reil_env18/venv` · 시험 도구 `SP/reil_env18/pytest_t` · 봉인 MANIFEST `44e7900e…`)" | 실행 기록 `evidence/reil_c4_env_20261124/` (tree `c3360890de50ab257e081bbc31256e87fef33b18`) · 원장 §146 |

- 318 행 원문 — 그 행 안의 다른 항목 (`LFP_Data.xlsx` · `util_LFP.py` · `P0_RESULT.json` · 줄 끝의 "·") 은 바뀌지 않는다:

```text
`LFP_Data.xlsx` (10,841,377 B · `fd50e095…`) · `util_LFP.py` (33,754 B · `3c19e45e…`) · `P0_RESULT.json` (`reil_c4e_run.py` 63–64 의 고정 sha) · C6 봉인 (`4f120948…`) ·
```

- 458 행 원문 — 그 행 안의 다른 항목 (cwd · `tmp_path` · 네트워크 · 실자료 경로) 은 바뀌지 않는다:

```text
- **환경 (v2 그대로 + nodeid 표시):** 봉인된 venv (C4-ENV identity) · cwd `bms-balancing` · `tmp_path` · 네트워크 불요 (Git 은 로컬만) · 실자료 경로 없음.
```

- **바꾸지 않는 것:** 319 행의 Phase A 배열 MANIFEST (`861c33ac…`) 는 C6 봉인이 아니다 (E3a 배열) — 그대로다. H 배열 (`d122117f…`) 도 그대로다.
- **효력 조건:** 재봉인 결과 검토 (`docs/REIL_C4_ENV_RESEAL_RESULT_20261201.md` §9 R2 · R3) 가 수용되고 1저자가 확인한 뒤에만 효력이 있다.
  - 그 전에는 C4-A 가 새 봉인 · venv 를 쓰지 않는다.
  - 환경이 다시 바뀌면 (interpreter · venv · 봉인 바이트) 이 결속은 무효이고, 새 C4-ENV 승인이 필요하다 (원장 §38 의 경계).
- C4-A 구현 · 무자료 시험 승인 (원장 §135) 은 그대로 살아 있다. 이 정정이 효력을 얻으면 그 승인 범위 안에서 새 환경으로 시작한다. 실자료 실행 승인은 0 이다.

## 덧붙임 (2026-12-07) — 결과 검토 `ACCEPT_IF` 의 조건 RES-IF1 · 선택 RES-N1 반영 (원장 §148 · §149)

> 위 본문 (3,114 B · `a143d790…` — agy 가 결과 검토에서 본 판) 은 한 바이트도 바꾸지 않았다. 이 절이 C4 연결 전의 유일한 문서 정정 (1 회) 이다.
> 근거: `reviews/review_reil_c4_env_reseal_result_20261201/agy/originals/REVIEW.md` ② `RES-IF1` · ③ `RES-N1`.

### C4-A 착수 전 필수 읽기 전용 확인 (RES-IF1 · fail-closed)

- **언제:** C4-A 의 `b1` · `b2` · `c` 를 실행하기 직전마다 1 회 (세션 기계가 다시 켜진 경우 포함).
- **어떻게:** 시스템 `/usr/bin/python3.11 -I -B` 와 stdlib 만으로 읽는다. venv 의 python · pip 실행 0 · emit · check 0. 확인 원문 출력은 C4-A 의 기록에만 남긴다.
- **확인 대상 다섯** (기대값은 커밋된 기록에서 읽는다 — 손으로 옮긴 값을 쓰지 않는다):
  1. **interpreter** — `/usr/bin/python3.11` 6,644,312 B · sha256 `ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4` · deb 3 (`libpython3.11-stdlib` · `python3.11-minimal` · `python3.11-venv` = `3.11.18-1+noble1`) · `glibc 2.39` ·
     `SP/reil_env18/venv/bin/python` 의 실제 경로 = `/usr/bin/python3.11`. 기대값 = `evidence/reil_c4_env_20261124/00_s0_precheck.json`.
     그때의 `uname -r` · 부팅 시각도 적는다 (판정에는 쓰지 않는다 — 커널 표기는 재시작마다 바뀐다).
  2. **RECORD 원문** — 커밋 `1b0ce10` 에 보존된 `evidence/reil_c4_env_20261124/09_records/` 30 · `09_test_tool_records/` 4 와, 지금 디스크의 `SP/reil_env18/venv` ·
     `SP/reil_env18/pytest_t` 안 같은 RECORD 34 가 바이트로 같다. 디스크 RECORD 만으로 판정하지 않는다.
  3. **설치 바이트** — 보존 RECORD 의 해시 있는 행 7,657 이 모두 지금 설치 바이트 · 크기와 같다. 경로 규칙은 요청서 v3 §1-8 의 RECORD 대조 규칙 그대로다
     (venv 는 site-packages 기준 · `pytest_t` 는 `../../bin/X` → `pytest_t/bin/X`). 설명된 충돌 `../../../LICENSE` 는 디스크 바이트 = 주인 (alive-progress) 행.
  4. **RECORD 밖 파일** — site-packages · `pytest_t` 에서 어느 RECORD 에도 없는 파일 = 0 · 0 (이번 세대의 기준선).
  5. **봉인** — `bms-balancing/reil_c6_rebuild_20261124/` 11 파일의 sha256 = `MANIFEST.json` 의 값이고, `MANIFEST.json` sha256 = `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` (tree `26ddf79ad449eb0906cb38fd42e157d812d578df`).
- **중지 규칙:** 하나라도 다르거나 없으면 그 단계 (`b1` · `b2` · `c`) 에 들어가지 않고 멈춰 보고한다.
  - 이때 이 기록의 결속과 결과 보고서 R4 의 check 1 회 인정은 무효이고, 새 C4-ENV 승인이 필요하다.
  - 통과시키려고 다시 설치 · 고치기 · 다른 경로로 바꾸는 일은 하지 않는다.
- **기록:** 확인마다 원문 출력 (대상별 결과 · 불일치 수 · rc · 그때의 `uname -r` · 부팅 시각) 을 C4-A 의 기록에 남기고, C4-A 결과 검토 묶음에 붙인다 (RES-IF1 의 종결 조건 2).
- **확인 도구:** 이 확인 스크립트는 C4-A 구현의 첫 부분으로 만든다 (원장 §135 범위 · 일부러 어긋나게 만든 합성 사본에서 걸리는지 재현 시험 먼저). 그 sha 를 C4-A 기록에 고정한다.
- **주의:** C4-A 가 venv · `pytest_t` 를 쓸 때는 바이트코드를 쓰지 않게 돌린다 (`-B` 또는 `PYTHONDONTWRITEBYTECODE=1`). 환경 안에 새 파일이 생기면 다음 확인의 4 가 걸린다 — 그것은 맞는 동작이다.

### 식별 병기 (RES-N1 · 선택 반영)

- `SP` = `/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad` (요청서 v3 §1-3 과 같은 문자열).
- `/usr/bin/python3.11` sha256 = `ca969be9adfbddc0a593745da84da0348a4c2baf849daae18806a344708934c4` (6,644,312 B).

### 효력 (위 "효력 조건" 의 갱신)

- 이 정정은 재봉인 결과 검토의 수용 (agy `ACCEPT_IF` `[agy · 대조 중]` · 원장 §148) · 이 덧붙임 커밋 · 1저자 확인 (원장 §149) 뒤에 효력이 있다.
- 효력이 생긴 뒤에도 C4-A 의 `b1` · `b2` · `c` 는 위 확인을 통과한 때에만 들어간다.
