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
