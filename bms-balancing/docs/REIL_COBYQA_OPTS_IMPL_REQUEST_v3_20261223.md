# REIL COBYQA 옵션 v2 구현 요청서 v3 (순서의 2b) — `initial_tr_radius` 0.1 · 실제 시작점 기록 · 무자료 시험 · 2026-12-23

> **상태: 문서만.** 이 문서를 쓰는 동안 구현 · 시험 (수집 포함) · `emit` / `check` · 재구축 venv 의 파이썬 · 환경 게이트의 호출은 0 이다. 한 일은 셋이다 — 커밋된 파일과 재구축 venv 안의 COBYQA · SciPy 원문을 읽은 것, 커밋된 파일만 읽는 순수 파이썬 계산 (§3-2 – §3-4), 이 문서의 인용을 바이트와 대조한 것 (근거 폴더의 `check_request.py`).
> **요청 ID:** `REIL-COBYQA-OPTS-IMPL-v3`. 요청서 v2 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md` · `de3c74f3…`) 를 대신한다. v1 (`c0e90317…`) 과 v2 는 고치지 않고 이력으로 둔다. 이 문서만으로 읽히게 썼다.
> **왜 새 판인가:** 두 창 회신의 대조 (원장 §215 의 표 18 줄) 와 1저자 결정 AF1–AF4 (§216).
> **이번에 볼 곳 (좁은 재검토):** v2 에서 바뀐 자리 (§0 의 표) 와 `CJ-` · `CK-` 지적의 닫힘 (§11). 절 번호는 v2 와 같고 §3-4 하나가 늘었다. 바뀐 줄은 근거 폴더의 `REQUEST_v2_to_v3.diff` 에 그대로 있다.
> **앞 문서:** 옵션 요청서 v2 `docs/REIL_COBYQA_OPTIONS_AMENDMENT_REQUEST_v2_20261215.md` (`4c87812c…` · 아래에서 '옵션 v2 문서') 의 §6 순서 2b.
> **승인되면** §7 의 절차로 구현과 무자료 시험만 한다. 최종 봉인 (순서 3) · Phase A v2 (순서 4) · C4-B (순서 5) 는 따로 요청한다.
> **줄 번호의 기준:** 커밋 `272b4f7eb2fbdffcf3f265b229af4d629b835c37` 의 바이트 (v1 · v2 와 같다 · 그 뒤로 이 파일들은 바뀌지 않았다). 경로는 `bms-balancing/` 기준이고, `NS` · `R` · `SP₀` 는 원장 §208 의 뜻 그대로다.
> 지적은 [A] = agy (대조 중) · [C] = Codex 로 나눠 적는다. v1 에 대한 지적의 ID 는 `CJ-`, v2 에 대한 지적은 `CK-`, 이 판에 대한 새 지적은 `CL-` 다. '표 n' 은 원장 §215 표의 n 번째 줄이다.

## §0 쉬운 요약

- COBYQA 는 준 시작점을 그대로 쓰지 않는다. 첫 걸음 크기 (`initial_tr_radius`) 를 보고 경계에 가까운 좌표를 먼저 옮긴다. 지금 값 1.0 에서는 시작점 128 개가 59 개로 뭉쳤다. 그래서 0.1 로 바꾸기로 정했다 (원장 §182).
- 이 문서는 그 결정을 코드에 넣는 설계다. 바뀌는 것은 셋이다 — ① 옵션 값과 그 봉인, ② 행마다 '실제로 어디서 시작했나' 를 적는 칸, ③ 그 기록이 맞는지 두 번 확인하는 검사 (실행기 한 번 · 판정기 한 번).
- v2 에서 달라진 것은 값이 아니라 **판정 규칙과 시험의 빈틈** 이다. 0.1 의 결정, 시작점의 식, 사전 등록한 봉인 바이트, 환경 재결속, 실제 최적화 호출의 상한 371 은 그대로다.
- 이번에는 빈틈을 우리가 먼저 세었다. 판정기가 여는 기록의 칸을 하나씩 바꿔 어느 확인이 보는지 표로 만들고, 확인을 하나씩 빼도 시험이 알아채는지 계산했다. 무작위로 만든 실행 기록 1,000 개로 정상을 거부하지 않는지, 변조를 놓치지 않는지도 보았다 (§3-4).
- 시험은 가짜 자료로만 한다. REIL 원자료와 `util_LFP.py` 원본은 열지 않는다. 승인 전에는 아무것도 구현하거나 돌리지 않는다.

**v2 에서 바뀐 곳**

| 무엇 | v2 | v3 | 자리 |
|---|---|---|---|
| 판정기의 확인 | 규칙을 글로만 적음 | 확인마다 번호와 이름을 붙이고, 어느 칸을 어느 확인이 보는지 표로 등록 (AF4) | §3-4 · §4-7 |
| 첫 wave 에서 평가 전에 멈춘 실행 | 거부 | 돌려받은 부분 기록을 견주었으면 유효 · 인계는 0 (AF2) | §4-7 의 8 · §9 의 6 |
| 부분 기록의 안쪽 | 시작점과 옵션만 봄 | 신원 아홉 칸과 평가 수의 하한까지, 실행기와 판정기가 모두 | §4-5 · §4-7 의 7 |
| 돈 ρ | 안 돈 ρ 의 까닭만 봄 | 돈 ρ 의 앞 조건 · 적힌 분모 · ρ 행의 값까지 | §4-7 의 2 |
| 감시 줄 | 계획의 일곱 칸 | 부른 줄과 부르지 않은 줄의 꼴 · 부른 수 · 중지의 까닭까지 | §4-7 의 2 · 4 |
| 비용 규칙의 `maxfev` | HEADER 의 칸을 빼고 견줌 | HEADER 의 두 칸과 규칙 기록의 모든 줄이 2000 | §4-7 의 옵션 3 |
| 사본을 견주는 법 | '같은 내용' | 정본 글자 (형까지 · NaN 은 NaN 과 같음) | §4-5 · §4-7 |
| 판정기가 읽은 기록의 바이트 | 보지 않음 | 끝 기록에 적힌 sha256 과 견줌 | §4-7 의 1 · 옵션 1 |
| 변조 시험 | '한 군데' 바꿈 · 번호만 단언 | 함께 바꾸는 파일을 경우마다 적음 · 확인의 이름까지 단언 | §6-1 |
| 칸 하나만 바꾼 기록 | 시험 없음 | 확인 함수를 바로 불러 거부 89 경우와 등록한 칸 표 전체를 견줌 | §6-1 |
| 계획의 시험 | unit 이름 77 만 | 줄이지 않은 계획 전체 (wave 12 · 작업 7,040) | `test_f8` |
| 구현 요청서를 거부하는 시험 | 다른 까닭의 거부에 가려짐 | 다른 문제를 0 으로 만든 뒤 그 까닭 하나만 남는지 봄 | `test_f6` |
| C5 급종료 시험 | SIGKILL 한 줄 | 두 자식의 시작을 확인한 뒤에 멈춤을 줌 (AF3) | §6-2 |
| RED 의 비교 | 예외형 · 파일 · 함수 | 단계 · 줄 번호 · 없는 칸의 이름까지 | §7-1 |
| GREEN 의 완전성 | 돈 이름의 목록 | 이름마다 준비 · 실행 · 정리 셋이 모두 통과 · 중단 없음 · 종료 값 0 | §7-2 · §8 의 6 |
| 개발 실행 | 폴더 수로 다시 셈 | 게이트 원문과 번호로 묶음 · 마감 시각 하나 · 글꼴 캐시의 사본 · 격리 자식을 넣는 때 (AF3). 판정기만 시스템 파이썬으로 따로 돌려 볼 수 있음 | §7-3 |

## §1 요청하는 것

1. 옵션 세대 둘 (옛 1.0 · 새 0.1) 을 이름으로 나누고, C4-A 의 모든 경로가 새 세대를 가리키게 한다 (§4-1 · §4-6 · §5).
2. 새 옵션으로 만든 C6 봉인을 **후보** 로 하나 만든다. 바이트는 미리 정해 둔 값과 같아야 한다 (§4-2).
3. 행마다 실제 시작점의 예측과 관측을 적고, 실행기와 판정기가 따로 대조한다 (§4-3 – §4-5 · §4-7).
4. 무자료 시험 T1–T8 과 기존 시험의 수정 (§6), 재결속한 환경에서의 실행 (§7).

## §2 근거와 고정 식별

| 무엇 | 값 |
|---|---|
| 정한 것 | `initial_tr_radius` 1.0 → 0.1 과 부속 A 의 정정 효력 (원장 §182) · W1–W5 (§177) · Y1–Y3 (§181) · 결과 보고서 정정 기록의 효력 (§207) · 재결속 (§208) · AE1–AE4 (§212) · AF1–AF4 (§216) |
| 결과 보고서 정정 기록 | `docs/REIL_C4_ENV_REBUILD_RESULT_CORRECTION_20261223.md` · 13,926 B · `a5bc81b6aed584eb154eb78a603ba24b0a3ebb90945e2d6946702fb96951ce36` |
| 환경 | 재구축 venv (`R/venv` · `R/pytest_t`) + 옛 봉인 `NS` — 2b 한정 · 순서 3 전까지 (§208) |
| **실행 직전에 확인하는 네 식별** (고치지 않는다) | 게이트 `scripts/reil_c4a_env_gate.py` 21,268 B `ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9` · 대조기 `scripts/reil_c4_env_reseal_check.py` 35,438 B `b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787` · `degradation-degeneracy/tools/env_profile.py` 22,333 B `83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563` · 옛 봉인 `NS` 의 `MANIFEST.json` (아래) |
| 옛 봉인 `NS` | `reil_c6_rebuild_20261124/` · `MANIFEST.json` `44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e` · `COBYQA_OPTIONS.json` 2,823 B `0317d11b240a948f86b75f049a75cef59a6673a7585fb32f8257901d99b9ee14` · `SOBOL_PHASE_A.json` 2,641 B `887654728fc3d58c4a7c596e3254560a2d48a07dca0e1a50d7d4da007e18cc52` |
| Phase A 배열 (실행기가 실제로 읽는 것) | `reil_c4_arrays_20261013/` · `MANIFEST.json` `861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c` — npy 넷은 `NS` 의 것과 같은 sha256 |
| COBYQA 원문 (SciPy 1.17.1 · 재구축 venv) | 봉인에 적는 다섯: `main.py` `c33d0cda…` · `problem.py` `4a23e09a…` · `framework.py` `94878a0a…` · `settings.py` `a207e24a…` · `models.py` 50,694 B `2c63e4d2d7a8541b1edb96e421e3e494580e507a3add59db28b5e1e20c598520`. 더 읽은 것: `utils/math.py` `6de4fe4e…` · `optimize/_cobyqa_py.py` `ff37a382…` · `optimize/_minimize.py` `5afd3ecb…` — 이 셋의 바이트는 앞단 식별의 lock 이 설치 기록 (RECORD) 과의 대조로 지킨다 |
| 판정 규칙의 모형과 칸 표 (이 판의 근거 · 시험이 이 바이트를 맞춘 뒤 쓴다) | `evidence/reil_opts2_impl_request_v3_20261223/` 의 `judge_model_v3.py` 62,319 B `c73841d92f39ce7404e894e1af52d177157bb4771400982b8fb28adf0c2d7657` · `field_table_v3.py` 24,482 B `195b755c5bec59fa4784959ea97f7e580d287424b41e8391187381fda8d0cff8` · `FIELD_TABLE_v3.json` 98,486 B `fa67a98e52cf7689caca0d8ebeb14b55211939975feb07cc7905de05ad7b637a` |
| 이력으로 두는 초안 | 판정기 v3 46,813 B `7ba6551e…` · 외곽 v3 42,583 B `609dbc46…` · 끝 기록기 v3 11,793 B `bfe8c3f3…` |

지금 바이트 (바꿀 실행 파일): `scripts/reil_c6_profile.py` 15,915 `408afc4b…` · `scripts/reil_c5_pilot.py` 47,164 `73bee8dc…` · `scripts/reil_c4_e3a.py` 32,311 `33b85537…` · `scripts/reil_c4_h.py` 72,864 `7c614cd1…` · `scripts/reil_c4_hb.py` 85,307 `8b847723…` · `scripts/reil_c4a_run.py` 137,867 `90319a15…` · `scripts/reil_c4a_launch.py` 74,614 `69f996ae…`.

지금 바이트 (바꿀 시험 파일): `tests/test_c4a_callcount.py` 55,035 `22dc3fd9…` · `tests/test_reil_c4a.py` 99,114 `1612e0bd…` · `tests/test_reil_c4_0b2.py` 55,375 `5bee843f…` · `tests/test_reil_c5_pilot.py` 24,574 `2375c41d…` · `tests/test_reil_c6_profile.py` 8,776 `628dc455…`.

## §3 지금 상태

### 3-1. 코드

- 옵션 상수는 `scripts/reil_c6_profile.py:32` 하나에서 나와 `reil_c5_pilot.py:54` → `reil_c4_h.py:74` 로 복사된다. 값만 바꾸면 옛 봉인을 쓰는 C5 · C4-E 경로까지 함께 바뀐다 — W2 (옛 세대 보존) 에 어긋난다.
- 실행기의 앞단 확인 (`reil_c4a_run.py:1730` → `reil_c4_e3a.py:431` → `reil_c5_pilot.py:658`) 은 옵션을 넘기지 않아 기본값 1.0 으로 봉인 표를 본다. 뒤쪽 대조 (`reil_c4a_run.py:1765–1771`) 만 바꾸면 새 봉인이 앞단에서 거부된다 (옵션 v2 문서 §5-1).
- 행에는 준 시작점 (`x0`) 만 있고 실제로 평가를 시작한 점은 없다. `STORE_A` · `END_RECORD` 에는 옵션이 적히지 않는다.
- 판정기 v3 는 실행기가 적은 셈 · 무결성 · 해시를 확인할 뿐, 행을 계획과 견주지 않는다.

### 3-2. 시작점의 계산 (v1 에서 한 것 · 그대로 유효)

`evidence/reil_opts2_impl_request_20261223/design_calc.py` 가 커밋된 파일만 읽어 §4-3 의 식을 계산한다 (표준 라이브러리 · venv 0). 출력은 같은 폴더의 `design_calc.out.txt` 다.

| 본 것 | 결과 |
|---|---|
| 봉인 시작점 (영역 상자마다 128) | r 1.0 → 서로 다른 시작점 59 · 안 옮긴 행 0 · 두 seed 에 같이 있는 점 23. **r 0.1 → 128 · 88 · 0** (두 상자 모두 — 옵션 v2 문서 §1 의 표와 같다) |
| r 0.1 에서 옮긴 좌표 | 상자마다 512 가운데 49 · 옮긴 거리 (정규화) 0.0011 – 0.0499 |
| 원 단위로 견주면 생기는 오탐 | 안 옮긴 좌표 926 (463 + 463) 가운데 21 (16 + 5) 이 되돌림 반올림으로 달라 보인다 (최대 5.55e-17) → 정규화 좌표에서 정한다 |
| 1 차원 정확한 유리수 격자 201 점 | r 0.1 에서 서로 다른 상 183 (r 1.0 이면 3) |
| 새 봉인의 바이트 | §4-2 의 사전 등록 값 |
| 행이 커지는 양 | `STORE_A` 약 2.94 MB · `ROWS_A` 약 2.79 MB (7,040 행) — `LIMITS_A` 의 새 산출 상한은 1 GiB |

### 3-3. v2 에서 더한 계산

`evidence/reil_opts2_impl_request_v2_20261223/design_calc_v2.py` · 출력 `design_calc_v2.out.txt` (같은 방식 · 커밋된 파일만 읽는다). 둘 다 COBYQA 를 부르지 않았다. 식이 실제 COBYQA 와 같은지는 T2 가 처음 확인한다.

| 본 것 | 결과 | 쓰는 곳 |
|---|---|---|
| 판정기의 계획 규칙 (§4-7) 을 2026-12-08 의 실제 실행 기록에 | unit 77 · wave 12 · 행 7,040 → 어긋남 0 | §4-7 |
| 그 기록을 일곱 가지로 바꿔 봄 | 새 규칙은 일곱 모두 거부 · v1 의 행 규칙은 다섯을 받아들임 (두 작업 · 두 unit · 두 행의 맞바꿈 등) | §4-7 |
| 두 파일의 행을 적힌 순서대로 견주면 | 정상 기록에서도 7,040 행 가운데 6,656 이 다름 — `STORE_A` 는 unit 의 이름순, `ROWS_A` 는 실행 순서다 | §4-7 |
| 그 실행에서 돌지 않은 unit 22 | J_Vs 전부이고 까닭은 모두 끝점 관문 · J_D 와 ρ 는 11 씩 모두 돎 · 행에서 다시 구한 `J0` 이 적힌 값과 22 모두 같음 | §4-7 의 2 |
| unit 을 '미실행' 으로 옮기고 나머지를 앞뒤가 맞게 다시 만든 기록 여섯 | 계획 규칙만으로는 여섯 모두 통과 · 미실행 규칙을 더하면 다섯을 거부 · 없던 전역 중지를 적고 그 뒤의 ρ 를 숨긴 것은 못 잡음 | §4-7 의 2 · §9 의 7 |
| 갈래 문턱 넷과 그 양옆 · 고정 폭 | 기대값 12 개 · 폭이 `tol` 과 같으면 고정이 아님 | T3 |
| `test_b0_1` 의 시작점 | `x_base` 의 넷째 값 0.09999999999999998 · 그 시험의 가짜 호출이 넘기는 값은 0.1 | §6-2 |
| `tests/test_c4a_callcount.py` 를 고친 뒤의 바이트 | 55,095 B · 고정 스크립트 204 B | §6-2 · §6-3 |
| 정확히 경계에 놓은 시작점 16 | '옮김' 0 · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷은 서로 다른 집합 | §4-3 · §9 의 4 |
| 시험용 작은 unit 표 11 | 정상 실행 wave 4 · 행 1,280 (실행 순서 ≠ 이름순) · 둘째 ρ 에서 끊긴 실행 wave 3 · 행 1,152. 분모가 없어 ρ 하나를 건너뛴 정상 실행과 시간이 모자라 마지막 wave 를 시작하지 않은 정상 실행도 미실행 규칙이 받아들임 | T5 |
| 시험 이름 수 | 2026-12-08 의 목록 352 · C5 · C6 파일을 더해 415 · M3 에 쓰는 옛 파일 다섯 239 | §6-3 · §7-1 |

### 3-4. v3 에서 더한 계산 — 빠진 확인을 스스로 센 것 (AF4)

근거 폴더 `evidence/reil_opts2_impl_request_v3_20261223/` 의 세 도구다 (표준 라이브러리 · 커밋된 파일만 읽음). §4-7 의 규칙을 그대로 옮긴 **모형** 이고 판정기 v4 가 아니다. 기록의 꼴은 2026-12-08 실행 기록의 것이고, 값은 봉인 시작점으로 만든 가짜다. 출력은 `judge_model_v3.out.txt` · `field_table_v3.out.txt` · `random_runs_v3.out.txt` 다.

| 본 것 | 결과 | 쓰는 곳 |
|---|---|---|
| 정상 기록 17 (드물지만 정상인 중지까지) | 두 항목 모두 참 | §6-1 |
| 거부 경우 89 (폴더로도 보는 41 · 함수를 바로 부르는 48) | 모두 적힌 항목 · 번호 · 이름에서 걸림. v2 의 규칙이 받아들이던 반례 (표 3 · 7 · 8 · 10) 가 들어 있다 | §6-1 |
| 2026-12-08 실행 기록 전체에 새 칸만 계산해 채운 것 | 행 7,040 을 모두 대조 · 관측 7,040 → 두 항목 모두 참 | §4-7 |
| 여섯 기록 파일의 칸 981 가지를 하나씩 바꿈 (값 · 형 · 빠짐 · 처음과 마지막 자리 · 바꾼 기록 4,100) | 거부 1,281. 칸으로 세면 셋 다 거부 297 · 일부만 거부 22 · 보지 않음 662. 보지 않는 칸은 까닭 33 가지로 모두 설명된다 | §4-7 · §6-1 · §9 의 7 |
| 확인 141 을 하나씩 뺀 모형 | 거부 89 가 알아채는 것 71 · 칸 표까지 더하면 136. 남은 5 는 고정 바이트에 묶여 다른 확인과 겹친다 | §6-1 · §9 의 13 |
| 무작위로 만든 정상 실행 1,000 (멈춘 꼴 다섯 · 작업자마다 다른 진도 · 평가가 없거나 오류로 끝난 행 · 건너뛴 ρ — 행 1,098,880) | 두 항목 모두 참 · 잘못 거부 0 | §4-7 · §9 의 6 |
| 그 실행마다 변조 하나 (기록의 사본끼리 맞춰 바꾼 35 종류) | 적힌 항목이 모두 거짓 · 놓침 0 | §4-7 · §9 의 15 |

## §4 설계

### 4-1. 옵션 세대

`scripts/reil_c6_profile.py` 에 이름과 표를 더한다. 지금의 `COBYQA_OPTIONS` (1.0) 는 글자까지 그대로 두고 옛 세대로 쓴다.

```python
OPTS_V1, OPTS_V2 = "cobyqa-opts-v1", "cobyqa-opts-v2"
GENERATIONS = {
    OPTS_V1: {"options": COBYQA_OPTIONS, "impl": ("main.py", "problem.py", "framework.py", "settings.py")},
    OPTS_V2: {"options": dict(COBYQA_OPTIONS, initial_tr_radius=0.1),
              "impl": ("main.py", "problem.py", "framework.py", "settings.py", "models.py")},
}
```

- `cobyqa_options(gen=OPTS_V1)` · `emit(out, gen=OPTS_V1)` · `check(sealed, gen=OPTS_V1)`. 모르는 이름은 거부한다. `cobyqa_options` 의 합성 호출 (:171) 에도 그 세대의 옵션을 넘긴다 — 이 호출의 옵션은 봉인 파일에 적히지 않으므로 옛 값이 남아도 봉인 바이트로는 드러나지 않는다. 그래서 시험이 넘긴 인자를 가로채 본다 (T6).
- 명령줄: `emit` · `check` 는 지금처럼 옛 세대다. `emit-v2` · `check-v2` 를 더한다. 세대를 잘못 고르면 바이트가 달라져 `check` 가 실패한다.
- 세대 이름은 봉인 파일 안에 적지 않는다. 적으면 W1 (나) 의 '의도한 차이' 가 하나 더 생긴다. 봉인이 어느 세대인지는 봉인 표의 `initial_tr_radius` 와 구현 파일 이름 (4 · 5) 으로 정해진다.

### 4-2. 후보 봉인과 사전 등록

- 폴더 `reil_c6_opts2_20261223/` — 파일 11 (MANIFEST 와 그 항목 10). README 는 넣지 않는다. `emit-v2` 가 한 번에 만들고, 그 뒤 고치지 않는다. 이름의 날짜는 요청서 v1 · v2 의 날짜다 (실제로 만든 때는 기록에 적는다). 새 파일 이름은 모두 이 규칙이고, 요청서의 판이 올라가도 그대로 쓴다.
- **사전 등록한 바이트** (옛 봉인에서 의도한 차이만 바꿔 만든 것 · 원문은 `evidence/reil_opts2_impl_request_20261223/expected_v2_*.json` · v1 과 같은 값이고 두 창이 따로 만들어 같은 바이트를 얻었다):

  | 파일 | 크기 | sha256 |
  |---|---|---|
  | `COBYQA_OPTIONS.json` | 2,924 B | `c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff` |
  | `MANIFEST.json` | 954 B | `dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473` |
  | 나머지 9 | — | `NS` 와 같은 바이트 |

- `emit-v2` 가 낸 바이트가 하나라도 다르면 멈춘다. 등록 값을 결과에 맞춰 고치지 않는다. 이 값은 합성 호출의 기록 칸 (`synthetic_call` — 성공 여부 · 0.3 에서 1e-6 안인지 · 경고) 이 옛 봉인과 같다는 **예상** 위에 있다. 실제로 불러 본 적은 없다.
- **차이표 (W1 (나)):** `W1_DIFF.json` 에 11 파일의 두 sha256 과, 다른 두 파일의 칸별 차이를 적는다. 있어도 되는 차이는 셋뿐이다 — `options.initial_tr_radius.planned` ("1.0" → "0.1") · 구현 파일 `scipy/_lib/cobyqa/models.py` 한 줄 추가 · MANIFEST 의 `COBYQA_OPTIONS.json` 항목.
- '후보' 의 뜻: 순서 3 에서 새 `check` · 새 이름의 게이트 · 소스 목록 봉인을 거쳐 최종 봉인으로 받아들이기 전까지는 Phase A v2 에 쓰지 않는다. 같은 폴더를 받아들이므로, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고칠 필요가 없다 (`AD1`).

### 4-3. 실제 시작점의 예측

`scripts/reil_c4_h.py` 에 순수 파이썬 함수 둘을 더한다. COBYQA 는 아래 계산을 넘파이의 따로 떨어진 원소별 연산으로 하므로, 같은 순서의 파이썬 `float` 계산이 같은 값을 낸다. 두 창이 식과 연산 순서를 원문과 대조해 맞다고 했다 (표 2). 실제 실행에서 같은지는 T2 가 본다.

| 순서 | COBYQA 원문 | 식 (좌표마다) |
|---|---|---|
| ① 고정 좌표 | `problem.py` :689–701 · `utils/math.py` :28–33 | `tol = 10.0 * EPS * max(n, 1.0) * max(1, 경계의 최대 절댓값)` (`EPS` = 2⁻⁵²) · 폭이 `tol` 보다 **작으면** 고정 · 값 = 중앙을 경계 안으로 자른 것 |
| ② 투영 | :703–710 | `x = min(max(x0, lo), hi)` |
| ③ 정규화 | :728–760 | `f = 0.5*(hi-lo)` · `s = 0.5*(hi+lo)` · `z0 = (x-s)/f` · 경계는 정확히 ∓1 |
| ④ 반경 자르기 | `models.py` :33–43 | `r = min(initial_tr_radius, 1.0)` |
| ⑤ 옮김 | :45–67 | 아래 `shift_one` — 네 갈래를 위에서부터 차례로 |
| ⑥ 되돌림 | `problem.py` :1144–1150 | `x_base = min(max((zb + 0.0)*f + s, lo), hi)` |

```python
def shift_one(z, r, low=-1, high=1):          # float 와 Fraction 에 같은 식
    h = r / 2
    if z <= low + h:
        z = low
    if low + h < z <= low + r:
        z = min(low + r, high)
    if z >= high - h:
        z = high
    if high - r <= z < high - h:
        z = max(high - r, low)
    return z
```

- `predict_start(x0, lo, hi, *, radius, scale)` 는 `x_base` · `start_moved` · `start_moved_any` · `start_fixed` · `start_projected` 를 돌려준다. 전체 식은 `design_calc.py` 의 같은 이름 함수다.
- **전제:** SciPy 는 두 반경을 함께 받아 첫 반경이 마지막 반경보다 작으면 거부한다 (`main.py` :983–988). 두 세대 모두 첫 반경 (1.0 · 0.1) 이 마지막 반경 (1e-6) 보다 크므로 걸리지 않는다. 함수의 설명 글에 이 전제를 적는다.
- **'옮김' 의 뜻:** 정규화 좌표에서 `zb != z0` 이면 옮김이다. **한 가지만 예외다** — 투영한 시작점이 원 단위로 정확히 경계값이고 COBYQA 도 그 경계로 놓은 좌표는 옮김이 아니다. 옵션 v2 문서 §3-2 의 글자 그대로면 경계점 16 가운데 넷이 옮김으로 적혀 같은 문서 §7 T8 (정확 경계는 False) 과 어긋난다. 새 허용 오차는 두지 않는다 (`AD3`).
- **경계 바로 옆의 값:** A0 의 첫 좌표 0.6000000000000001 은 정규화 값이 −0.9999999999999998 이라 '옮김' 으로 적히지만 되돌린 값은 준 값 그대로다. 넷째 좌표 5e-324 는 정규화 값이 이미 −1.0 이라 '옮김' 이 아니고 되돌린 값은 0.0 이다. 어느 쪽도 규칙을 바꿀 까닭이 아니다 — '옮김' 은 원 단위 값이 아니라 정규화 좌표로 정한다.
- **미지원으로 멈추는 것** (`ValueError` → 구조 중지 · 값을 바꿔 계속하지 않는다): 모든 좌표가 고정 · `scale` 이 True 가 아님 · 경계나 시작점이 유한하지 않거나 뒤집힘 · 반경이 유한한 양의 실수가 아님 · 차원 불일치. 일부 좌표만 고정인 경우는 위 식으로 정확히 다룬다. 지금 Phase A 에는 고정 좌표가 없다.

### 4-4. 행에 더하는 칸

`_run_local` (`reil_c4_h.py:807` — Phase A · B 공통) 이 모든 행에 적는다. 좌표의 순서와 단위는 `fun` 이 받는 자유 변수 벡터와 같다 (원 단위). 앞의 둘이 관측이고 뒤의 다섯이 예측이다.

| 칸 | 값 |
|---|---|
| `x_first` | `fun` 의 첫 호출 인자의 복사. 한 번도 불리지 않으면 `null` |
| `x_first_note` | 관측했으면 `null` · 아니면 까닭 (문자열) |
| `x_base` | 실행 전 예측 (§4-3) |
| `start_moved` · `start_moved_any` | 좌표마다의 참 / 거짓 · 하나라도 참인가 |
| `start_fixed` | COBYQA 가 고정으로 빼는 좌표의 번호 |
| `start_projected` | 경계 밖이라 투영된 좌표의 번호 |

적는 순서를 코드로 정한다 (지금의 :820–:833 자리 — `...` 과 "지금 그대로" 는 바꾸지 않는 부분이다).

```python
acc["row"] = row
row.update(x_first=None, x_first_note="fun 이 한 번도 불리지 않았다")
opts = dict(ctx["options"])                       # 예측보다 먼저 읽는다
row["options_received"] = {k: repr(v) for k, v in sorted(opts.items())}
row.update(predict_start(prob["x0"], prob["lo"], prob["hi"], radius=opts["initial_tr_radius"], scale=opts["scale"]))
...
seen = {"first": False}                           # 첫 호출의 전용 표지 — 평가 수와 따로 둔다

def fun(x):
    if not seen["first"]:
        seen["first"] = True
        row["x_first"] = [float(v) for v in x]    # 복사 — 뒤에 같은 버퍼가 바뀌어도 그대로다
        row["x_first_note"] = None
    count["n"] += 1                               # 여기부터 지금 그대로
```

- 첫 인자는 평가 수 세기 · 진행 통지 · 변수 복원 · 평가보다 먼저 적는다. 그래서 첫 호출이 오류로 끝난 행, 첫 진행 통지가 실패한 경우, 구조 중지의 부분 기록 (`_partial`) 에도 남는다.
- `predict_start` 의 `ValueError` 를 감싸는 코드는 더하지 않는다. 바깥의 `run_local` (:881) 이 이미 우리 코드의 예외를 구조 중지로 바꾼다. 그 동작을 시험으로 고정한다 (T7).
- `_run_local` 은 **적기만 한다.** 예측과 관측이 달라도 그 자리에서 멈추지 않는다 (판정은 §4-5 · §4-7).
- Phase B 의 증인 자르기 (`clip`) · 중복 대체 (`replaced`) 는 지금처럼 `reil_c4_hb.py` 의 자기 칸에 남고, 위 칸과 섞지 않는다.

### 4-5. 실행기 `reil_c4a_run.py`

- **봉인:** `SEAL` · `SEAL_MANIFEST_SHA256` (:83–84) 을 §4-2 의 폴더와 등록 값으로 바꾼다. 세대를 고르는 인자는 두지 않는다. v1 의 재현은 v1 의 커밋에서 한다.
- **옵션 확인을 함수로:** 지금 `prepare_a` 안에 있는 뒤쪽 대조 (:1764–1774) 를 `options_meta_a(seal, options, gen)` 로 떼어 낸다. 아래가 모두 맞으면 `{"generation", "sealed_sha256", "seal_manifest_sha256", "passed"}` 를 돌려주고, 하나라도 아니면 `C4AStop` 이다 (시작 전이면 시작하지 않는다).
  - `gen` 이 등록된 세대이고 `options` 가 그 세대의 표와 같다 (이름 여덟 · `repr` 값).
  - 봉인 표의 `accepted` 와 `all_documented` 가 True 이고 `c5.check_options` 의 문제가 0 이다.
  - 구현 파일 이름 집합이 그 세대의 것과 같다.
  - 읽은 `COBYQA_OPTIONS.json` 의 sha256 이 그 봉인 MANIFEST 의 항목과 같다.
- **적는 곳 셋:** `HEADER.options` (+ `maxfev`) · `STORE_A` 맨 위의 `options` · `END_RECORD.options`. `prepare_a` 는 준비 결과에 시작 값 (`options_meta`) 과, 끝에서 봉인 파일과 실제 옵션으로 다시 만드는 함수 (`options_now`) 를 넣는다. 스키마 이름은 `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` 로 바꾼다. `STORE_A_KEYS` (:113) 는 그대로다 — `options` 는 `row_integrity` 처럼 게시할 때 더하는 칸이다. `HEADER.implementation_basis` 는 지금의 `path` · `note` 를 두고 `opts_path` (승인된 판의 이 요청서) 를 더한다.
- **끝의 다시 읽기 (`_finish_a` :1813–):** `options_now()` 를 바로 위의 `rehash` (:1834–1837) 처럼 예외를 잡아 부른다. 읽지 못했거나 · 시작 값과 다르거나 · 시작 값이 없으면 `pre_v` (:1844) 가 false 이고 까닭을 적는다. `STORE_A.options` 에는 시작 값, `END_RECORD.options` 에는 다시 만든 값 (못 읽었으면 `null`), `END_RECORD.options_error` 에는 오류 글 (없으면 `null`) 을 적는다. 예외가 기록 자체를 막지 않는다.
- `publish_store_a(..., options=...)` 는 필수 인자다. `load_store_a` 는 sha256 이 맞아도 스키마가 v2 가 아니면 거부한다 (v1 `STORE_A` `9d05499e…` 포함).
- **감시 반환의 확인 (P3 · :1197–) 에 넷을 더함:** 감시가 돌려준 `structural[]` 와 행의 `structural_partial` 을 양쪽에서 맞춘다. 하나라도 걸리면 P3 실패다 (지금 규칙대로 유효성 false).

  | 항목 이름 | 조건 |
  |---|---|
  | `partial_entry` | 항목의 작업 번호가 `bool` 이 아닌 `int` 도 `null` 도 아님 · 그 wave 의 계획에 없는 작업 · 번호가 있는데 `partial` 이 dict 가 아님 · 번호가 `null` 인데 `partial` 이 있음 |
  | `partial_pair` | 그 작업의 행이 `STARTED_INTERRUPTED` 가 아님 · 행의 `structural_partial` 이 없거나 정본 글자가 다름 · 부분 기록이 있는 행에 항목이 정확히 하나가 아님 (없음 · 겹침) |
  | `partial_identity` | 부분 기록 안쪽의 신원 아홉 (`task_id` · `run_id` · `unit` · `objective` · `region` · `row` · `seed` · `x0` · `worker`) 이 그 작업의 계획과 다름 |
  | `partial_eval_bound` | 부분 기록의 `n_eval` (없으면 0) 이 그 행의 `n_eval_observed` ("≥ N · 미확인") 의 N 보다 작음 |

  - 번호가 `null` 인 항목은 작업에 매이지 않은 사건 (중지 규칙이나 작업자 자체의 오류 — `reil_c4_monitor.py` :188 · :232) 이다. 그 꼴만으로는 P3 실패로 적지 않는다. 0 은 작업 번호다 — '번호 없음' 과 가른다.
  - 평가 수는 하한 이상이면 된다. 같기를 요구하지 않는다 — 첫 통지가 실패하면 감시가 본 하한이 실제보다 작다.
  - **정본 글자** = `json.dumps(값, ensure_ascii=False, sort_keys=True)` (실행기의 `_canon` :248). 1 과 true, 1 과 1.0 을 가르고 NaN 은 NaN 과 같다. 사본끼리의 비교는 여기와 판정기 모두 이것으로 한다. 예측과 첫 인자의 값 비교만 `==` 다.
- **행 무결성** (`_completed_errors` :1327 · `row_integrity_a` :1367) 에 아래를 더한다. 하나라도 걸리면 지금 규칙대로 실행 전체의 유효성이 false 다 (W3). 보는 대상은 완료 행 (`COMPLETED`) 과, 작업자가 돌려준 부분 기록 (`structural_partial`) 이다.

  | 종류 | 조건 |
  |---|---|
  | `start_mismatch` | 다섯 칸 가운데 없는 것 · 형이 다른 것이 있음 · 계획의 `x0` 와 영역 상자로 다시 계산한 값과 다름 · `x_first` ≠ `x_base` (정확 일치) |
  | `start_unobserved` | 평가 수 1 이상인데 `x_first` 가 없음 · 길이가 다름 · 유한하지 않음 · 까닭이 `null` 이 아님 / 평가 수 0 (또는 없음) 인데 `x_first` 가 있거나 비어 있지 않은 까닭 문자열이 없음 |
  | `options_mismatch` | `options_received` ≠ 세대의 옵션 값 |

  - **형:** 좌표 값은 `float`, 이동 표지는 `bool`, 좌표 번호는 `bool` 이 아닌 `int` 여야 한다. `True` 를 1.0 으로, 1 을 참으로 받지 않는다. 부분 기록이 dict 가 아니어도 거부한다. 값의 비교는 `==` 다 (0.0 과 −0.0 은 같게 본다).
  - **세는 수:** unit 마다 대조한 완료 행 · 관측 일치 · 미관측 · 부분 기록 (그 가운데 미관측) · 돌려받지 못한 행을 따로 적는다. 정당한 미관측 (평가 수 0) 은 오류가 아니지만 일치로 세지 않는다. 127 행이 일치하고 한 행이 미관측인 unit 은 지금처럼 인계할 수 있다.
  - **예외는 하나다 (`AD5`):** 시작했지만 부분 기록이 돌아오지 않은 중단 행은 볼 값이 없으므로 '돌려받지 못함' 으로 센다. 그 unit 은 미완이라 인계되지 않는다.
  - 옵션 v2 문서 §3-3 의 '정확 일치할 수 없는 곳만 1e-12' 는 쓰지 않는다. 같은 연산 순서로 계산하므로 그런 곳이 없다고 본다. T2 가 하나라도 다르면 오차를 두지 않고 멈춰 알린다.

### 4-6. 앞단 식별

- `c5.env_identity(*, venv, options, sealed=SEALED, impl=None, impl_root=None)` — `options` 의 기본값을 없앤다. 빠뜨리면 `TypeError` 다. `impl` 이 오면 봉인에 적힌 구현 파일 이름 집합이 그것과 같은지도 본다. 봉인 표의 `accepted` 가 True 가 아니면 문제로 적는다 (지금 대조는 이 표지를 보지 않는다 · 커밋된 C6 봉인 넷은 모두 True 다).
- `e3a.identity(*, venv, seal, manifest_sha256, gen=None, env_identity=None)`
  - `gen` 이 없으면 옛 세대의 옵션 (`c5.OPTIONS`) 을 **적어서** 넘긴다. 지금 기본값으로 들어가던 것과 같은 값이고, C4-E 실행기 (`reil_c4e_run.py`) 의 바이트를 고치지 않아도 된다. 식별 함수를 가짜로 바꾸는 기존 시험은 모두 `**kw` 로 받으므로 인자가 하나 늘어도 그대로다.
  - `gen` 이 오면 그 세대의 옵션과 구현 파일 이름을 넘기고, 결과에 `options_generation` 을 적는다. 이 경우 `full_c6_check` 는 "CREDITED…" 가 아니라 `NOT_RUN` 이다 — 옛 봉인의 `check` 인정을 새 옵션으로 옮기지 않는다 (§208).
  - 모르는 `gen` 은 `env_identity` 를 부르기 전에 거부한다 (`ok` false 와 까닭).
- `prepare_a` (:1730) · `h.dryrun` (:1144) · `hb.dryrun_b` (:1422) 는 `gen=h.OPTIONS_GEN` 을 넘긴다. 빠뜨리면 새 봉인이 거부된다 (T6).

### 4-7. 판정기 v4

`docs/REIL_C4A_JUDGE_DRAFT_v4_20261223.py.txt` — v3 초안에 항목 둘을 더한 새 파일이다. `PHASE_A_ITEMS` 의 목록은 14 → 16 이다. 실제로 내는 `phase_a.` 항목은 목록 밖의 `phase_a.frame` (v3 :323 — 소스 목록과 사본의 확인) 을 더해 15 → 17 이다. 새 둘도 `execution_validity` 에 들어간다. 표준 라이브러리만 쓰고, 실행기의 함수를 가져다 쓰지 않는다 (npy 읽기 · 계획 · §4-3 의 식을 따로 쓴다). v3 는 이력으로 남긴다.

- **자신의 파일 이름 목록:** `FRAME_RELPATHS` · `FRAME_COPIES` (v3 :94–98) 의 외곽과 판정기 이름을 v4 로 바꾼다. 끝 기록기는 v3 그대로다. v3 이름이 남으면 정상 실행에서 `phase_a.frame` 이 거짓이 된다.
- **판정기에 글자로 적어 두는 것** (실행기나 기록에서 가져오지 않는다): 후보 봉인의 경로 · MANIFEST sha256 · 옵션 표 sha256, 배열 폴더의 경로 · MANIFEST sha256, unit 이름 77 과 그 순서, 옵션 여덟의 `repr` 값 (`initial_tr_radius` "0.1"), 비용 규칙의 `maxfev` 2000, 구현 파일 이름 다섯, 시작점 계산에 쓸 반경 0.1 과 `scale` True.
- **읽기와 확인을 나눈다.** 확인은 파일을 열지 않는 함수 둘 — `check_start_match(rec)` · `check_options_binding(rec)` — 이 한다. `rec` 은 읽어 둔 것의 dict 다: 여섯 기록 (`STORE_A` · `ROWS_A` · `SUPERVISOR_A` (줄의 목록) · `HEADER` · `END_RECORD` · `RULE_A`) 과 재료 `mat` (`seal_sha` · `seal` · `opt_sha` · `opt` · `box_sha` · `box` · `arr_sha` · `arr` · `npy_sha` · `npy` · `rec_sha`).
  - 돌려주는 것은 `{"ok", "failed_rule", "failed_check", "reason", "counts"}` 다. 확인마다 아래의 번호와 이름이 있다. 번호 순서로 보고, 같은 번호 안에서는 적은 차례로 본다. 처음 어긋난 확인의 번호 · 이름 · 까닭 한 줄을 적고, 모두 맞으면 셋은 `null` 이다.
  - 확인 도중의 예외도 그 번호의 거짓이다 (이름 `unreadable`). 파일이 없거나 읽히지 않으면 그 파일을 쓰는 항목이 번호 1 의 `unreadable` 이다. 예외는 하나다 — wave 가 0 인 실행에서는 실행기가 `SUPERVISOR_A.jsonl` 을 만들지 않는다 (`reil_c4a_run.py:1891`). 그래서 `END_RECORD.waves` 가 0 일 때 그 파일이 없으면 빈 목록으로 읽는다 (v3 :477–488 이 이미 그렇게 읽는다). 어떤 기록에서도 판정기가 예외로 끝나지 않는다.
  - 이름과 차례의 정본은 근거 폴더의 `judge_model_v3.py` 의 두 함수 `start_match` · `options_binding` 이다 (§2 의 바이트).

**`phase_a.start_match`** — 아래 여덟이 모두 맞아야 참이다.

1. **재료의 바이트.**
   - `seal_manifest` · `arrays_manifest` — 후보 봉인과 배열 폴더의 `MANIFEST.json` 이 적어 둔 sha256 과 같다.
   - `box_file` — `SOBOL_PHASE_A.json` 이 봉인 MANIFEST 의 항목과 같다. `npy_files` — npy 넷이 두 MANIFEST 의 항목, `SOBOL_PHASE_A.json` 의 `npy_sha256` 과 같다. 상자는 그 파일에서, 시작점은 배열 폴더의 npy 에서 읽는다.
   - `record_files` — 지금 읽은 `STORE_A.json` · `ROWS_A.json` 의 sha256 이 `END_RECORD.records_before_end.files` 에 적힌 값과 같다 (2026-12-08 실행에서는 거기 적힌 열 파일이 모두 같다).
2. **미실행 규칙 · 중지 · ρ.** 계획은 돌지 않은 unit 을 빼고 만들어지므로 그것부터 본다. 이 단계의 입력은 바이트가 고정되어 있어 자료 관문의 결과도 정해져 있다 (§3-3).
   - `waves_zero` — `END_RECORD.waves` 가 0 이면 `prep_exceeded` 가 true 이고 (준비가 마감을 넘김) `planned_units` · `not_run` · 행 · 분모 · `next_task_id` · 감시 줄 · 인계가 모두 비어 있어야 한다. 그러면 뒤를 보지 않고 `counts` 에 '볼 행 없음' 을 적어 이 항목을 참으로 둔다 — 그 실행은 계획 unit 이 빠져 있어 `phase_a.counts` 가 이미 거짓이다. 0 이 아니면 `prep_exceeded` 는 false 다.
   - `planned_units` — `STORE_A.planned_units` 가 판정기에 적힌 77 이름과 순서까지 같다.
   - `stop` — 전역 중지 (`global_stop_returned`) 는 마지막 감시 줄에만 있다 (중지 뒤에는 wave 를 더 부르지 않는다 — `reil_c4_hb.py` 의 `stage_a` · `rho_wave`). 마지막 줄의 값은 `END_RECORD.runner.persistent_stop` 과 같다. 부른 줄에서는 감시 자신의 중지 (`global_stop`) 가 있으면 그것과 같고, 그것도 없고 사후 검사 (`post_checks`) 도 비었을 때만 `null` 이다.
   - `not_run_reason` — 미실행 목록의 이름은 모두 표 안에 있다. J_Vs 는 모두 미실행이고 까닭은 `NOT_RUN:ENDPOINT_GATE` 다. J_V 와 J_D 는 미실행일 수 없다. ρ 의 까닭은 `NOT_RUN:RHO_PRECONDITION` 뿐이다.
   - `rho_not_run_without_cause` · `rho_run_without_precondition` — ρ 마다 앞 조건을 다시 본다. 막는 것은 셋이다: 그 ρ 보다 앞 차례의 wave 가 전역 중지로 끝남 · 같은 행의 J_V A0 나 J_D A0 가 128 행 완료가 아님 · 그 둘의 행에서 다시 구한 `J0` (증인이 `valid` 인 행의 `value` 최소) 가 없거나 유한한 양수가 아님. 안 돈 ρ 에는 이 가운데 하나가 있어야 하고, 돈 ρ 에는 하나도 없어야 한다.
   - `rho_denominators` — `STORE_A.rho_denominators` 의 이름은 돈 ρ 와 같고, 값은 다시 구한 `J0` 둘과 정본 글자까지 같다. C4-B 의 코드는 적힌 분모를 그대로 읽는다 (`reil_c4_hb.py:959` · `:1217`).
   - `rho_value` — 돈 ρ 의 완료 행 가운데 증인이 `valid` 인 행은 `value` = max(`components.J_V` ÷ 분모, `components.J_D` ÷ 분모) 다 (정확히 같음 — 2026-12-08 의 1,408 행이 모두 그렇다).
3. **계획.** 첫 wave 는 ρ 밖의 unit 가운데 미실행이 아닌 것 (표의 순서) 이고, 그 뒤 ρ unit 마다 wave 하나다. unit 마다 `run_id` 0–127 (seed × 64 + 번호), 작업 번호는 0 부터 이어서, 작업자는 번호 % 4, `x0` 는 배열에서 온다. `next_task_id` — 계획한 작업의 수와 같다.
4. **감시 기록.** `SUPERVISOR_A` 를 계획 · 행과 견준다.
   - `line_count` — 줄 수가 계획의 wave 수와 같다. `line_plan` — 줄마다 일곱 칸 (`wave` · `n_tasks` · `first_unit` · `task_ids` · `task_unit` · `task_run_x0` · `worker_assignment`) 이 계획과 같다.
   - `called_line` — **부른 줄** (`supervise_called` true) 에는 `structural` 목록이 있고 `reason` 은 `null` 이다.
   - `uncalled_line` — **부르지 않은 줄** (false — 남은 시간이 모자란 wave) 은 `reason` 이 비어 있지 않은 글자이고 `global_stop_returned` 와 같다. `structural` 칸이 없고, 그 wave 의 행이 모두 `NOT_STARTED` 다. 표지가 둘 다 아니면 거짓이다.
   - `missing_stop` — 끝나지 않은 행이나 구조 사건이 있는 줄에는 중지의 까닭이 있다.
   - `unit_verdict` — 줄의 `units` 이름이 그 wave 의 unit 과 같고, `p5` 가 `INCOMPLETE` 인 것은 128 행을 다 끝내지 못한 unit 과 정확히 같다.
   - `call_counts` — `END_RECORD.waves` · `runner.calls` · `runner.supervisor_lines` 가 줄 수와 같고, `runner.supervise_calls` 가 부른 줄의 수와 같다.
5. **행의 신원과 순서.**
   - `unit_set` — `STORE_A.phase_a` 의 unit 집합이 계획과 같다. `task_order` — unit 마다 행의 작업 번호가 계획의 순서와 같다 (빠짐 · 더함 · 겹침 없음).
   - `row_state` — 행의 상태는 셋 (`COMPLETED` · `STARTED_INTERRUPTED` · `NOT_STARTED`) 가운데 하나다. `row_identity` — 완료 행의 `run_id` · unit · 목적함수 · 영역 · 행 번호 · seed · `x0` · 작업자가 계획과 같다 (끝나지 않은 행에는 작업자만 있다).
   - `rows_copy` — `ROWS_A.rows` 는 `STORE_A` 의 행을 **계획의 순서로** 이어 붙인 것과 정본 글자가 같다. 두 파일에 적힌 unit 의 순서끼리는 견주지 않는다 (§3-3 의 셋째 줄).
6. **완료 행의 시작점.** 계획의 `x0` 와 상자, 판정기에 적힌 반경과 `scale` 로 §4-3 의 식을 다시 계산한다.
   - `start_type` · `start_value` — 예측 다섯 칸의 형과 값. `eval_count` — 평가 수는 `bool` 이 아닌 0 이상의 `int` 다.
   - 1 이상이면 `first_call` — `x_first` 가 `float` 의 목록이고 `x_base` 와 같다 · `first_call_note` — 까닭은 `null` 이다.
   - 0 이면 `no_call_termination` — `termination` 이 `solver_error` 다 (실행기의 지금 규칙 `_completed_errors` 와 같다) · `no_call_value` — `x_first` 는 `null` 이다 · `no_call_note` — 비어 있지 않은 까닭 글자가 있다 (미관측).
7. **구조 중지의 부분 기록.** §4-5 의 P3 와 같은 규칙으로 감시 줄의 `structural[]` 와 행의 `structural_partial` 을 양쪽에서 맞춰 본다.
   - `entry_task` · `entry_partial` — 항목의 번호와 `partial` 의 꼴 (P3 의 `partial_entry`). `pair` — 행의 상태 · 두 사본의 정본 글자 · 부분 기록이 있는 행마다 항목 하나 (`partial_pair`). `partial_identity` · `partial_eval_bound` — P3 의 같은 이름과 같다.
   - 부분 기록에도 6 의 확인을 쓴다. 이름은 앞에 `partial_` 을 붙인다 (평가 수가 없으면 0 으로 보고, `termination` 은 보지 않는다).
   - `structural_missing` — 전역 중지의 까닭이 '구조 오류' 로 시작하면 그 줄의 `structural` 이 비어 있지 않다. 항목도 부분 기록도 없는 중단 행은 '돌려받지 못함' 으로 센다 (까닭은 그 행의 `interrupt_reason` 에 있다).
8. **인계와 셈.**
   - `handoff_list` — 인계할 unit 을 판정기가 다시 구한다 (128 행 완료 · 감시 줄의 `p4_ok` true · `p5` 가 `WITHIN_900`). `END_RECORD.validity.valid` 가 true 면 `handoff.units` 가 그 이름순 목록과 같고, 아니면 비어 있다. `handoff.excluded` 의 이름은 계획한 unit 가운데 나머지다.
   - `handoff_unobserved` — 인계하는 unit 마다 관측 일치가 하나 이상이다. `nothing_checked` — 대조한 완료 행과 부분 기록이 합쳐서 하나 이상이다.
   - **첫 wave 에서 평가 전에 멈춘 실행은 유효다 (AF2).** 돌려받은 부분 기록이 평가 수 0 이라도 예측 · 신원 · 까닭을 견주었으면 대조한 것으로 센다. '관측 하나 이상' 은 인계할 unit 마다만 요구하고, 이 실행의 인계는 0 이다. 대조한 것이 하나도 없는 실행은 거짓이다 (§9 의 6).

   관측 칸 (`counts`) 에는 대조한 완료 행 · 관측 일치 · 미관측 · 부분 기록 (그 가운데 미관측) · 돌려받지 못함 · 시작 안 함의 수를 따로 적는다.

**`phase_a.options_binding`** — 아래 여섯이 모두 맞아야 참이다. 세 파일이 서로 같은 것만으로는 참이 되지 않는다.

| 번호 | 확인의 이름 | 맞아야 하는 것 |
|---|---|---|
| 1 | `seal_manifest` · `options_file` · `record_files` | 후보 봉인의 `MANIFEST.json` = 적어 둔 sha256 · `COBYQA_OPTIONS.json` = 적어 둔 sha256 이고 MANIFEST 의 항목과도 같음 · 지금 읽은 `HEADER.json` · `STORE_A.json` · `RULE_A.json` 의 sha256 = `END_RECORD.records_before_end.files` 의 값 |
| 2 | `planned` · `documented` · `all_documented` · `accepted` · `implementation` | 그 안의 표 — 옵션 이름 여덟 정확히 · `planned` = 글자로 적은 값 · 여덟 모두 `documented` true · `all_documented` true · `accepted` true · 구현 파일 이름 다섯 정확히 |
| 3 | `meta` · `options_error` · `maxfev` | `HEADER.options` (`maxfev` 를 뺀 것) · `STORE_A.options` · `END_RECORD.options` 가 셋 모두 네 칸 정확히: `generation` "cobyqa-opts-v2" · `sealed_sha256` · `seal_manifest_sha256` = 적어 둔 값 · `passed` = 글자로 적은 여덟. `END_RECORD.options_error` 는 **칸이 있고** `null`. `maxfev` 는 정수 2000 (`bool` 이나 2000.0 은 아님): `HEADER.options` · `HEADER` · `RULE_A.rules` 의 모든 줄 · `RULE_A.waves` 의 부른 wave 모두. 규칙 기록의 수 = 부른 wave 의 수 = `runner.supervise_calls` · `RULE_A.waves` 의 수 = `END_RECORD.waves` · 부르지 않은 wave 의 `stop_rule` 은 `null` |
| 4 | `identity` | `HEADER.identity` 의 `options_generation` "cobyqa-opts-v2" · `manifest_sha256_actual` 과 `manifest_sha256_expected` = 적어 둔 값 · `ok` true · `problems` 빈 목록 |
| 5 | `schema` | `reil-c4a-store-a-v2` · `reil-c4a-end-record-v2` |
| 6 | `row_options` · `partial_options` | 모든 완료 행 · 모든 부분 기록의 `options_received` = 글자로 적은 여덟 |

- **두 항목은 서로의 일을 대신하지 않는다.** 시작점 항목은 반경을 봉인이나 행이 아니라 판정기에 적힌 값에서 얻는다. 그래서 옵션만 바꾼 기록은 `options_binding` 만 거짓이고, `x_base` 와 `x_first` 를 함께 바꾼 기록은 `start_match` 만 거짓이다. 후보 봉인의 MANIFEST 자체가 다르면 둘 다 거짓이다. 어느 쪽이든 `execution_validity` 가 거짓이 되고 인계 목록은 빈다.
- **보지 않는 칸도 적어 둔다.** 여섯 기록의 칸 981 가지 가운데 662 는 두 항목이 보지 않는다 (§3-4). 실험 값 · 최적화기의 보고 · 감시의 시각과 표본처럼 다시 계산해야 아는 것과, 현행 항목이 원본을 보는 사본이 대부분이다. 칸과 까닭은 `field_table_v3.out.txt` 의 3 과 `FIELD_TABLE_v3.json` 에 있다.
- 계획 · npy 읽기 · 시작점 계산 · 한 행의 시작점 확인도 각각 인자만 받는 함수로 나눈다. unit 표와 두 sha256 은 모듈의 상수로 둔다. 시험이 그 함수를 바로 부르고 그 상수만 바꿀 수 있게 하기 위해서다 (§6-1).

### 4-8. launcher · 외곽 · 끝 기록기

| 파일 | 바꾸는 것 |
|---|---|
| `scripts/reil_c4a_launch.py` (같은 이름) | 봉인 둘 (:51–52) · `EXTRA_EXECUTED` 의 `reil_c6_profile.py` 바이트 · sha256 (:57–58 — 그 파일을 다 고친 뒤 적는다) · 이 요청서도 실행 요청으로 받지 않음 (:66 · :963 — `IMPL_REQUEST_OPTS` 를 더함) · `FRAME_RELPATHS` (:77–78). lock 의 고정값 (:54) 은 바뀌지 않는다 |
| 외곽 v4 `docs/REIL_C4A_OUTER_DRAFT_v4_20261223.py.txt` (새 파일) | v3 와 같은 코드에서 `FRAME_RELPATHS` · `FRAME_COPIES` (v3 :82–86) 의 이름만 v4 로. 증거 폴더 이름의 꼴 (:50) 은 v2 의 새 폴더에도 맞아 그대로다 |
| 끝 기록기 v3 (`bfe8c3f3…`) | **그대로 쓴다** — 바뀌는 이름을 담고 있지 않다 |

launcher · 외곽 · 판정기의 파일 이름 목록은 시험이 서로 견준다 (`test_f2_frame_lists_agree`).

### 4-9. 바꾸지 않는 것

환경 게이트 · 대조기 · `degradation-degeneracy/` 전부 · `scripts/reil_c4_monitor.py` · `scripts/reil_c4e_run.py` · `scripts/reil_c4e1_launch.py` · `scripts/reil_c4_env_*` · `scripts/reil_c6_mutation_proof.py` (옛 C6 봉인의 변이 증명 도구 — `check` 를 기본값인 옛 세대로 부른다 · 2b 에서 돌리지 않는다) · 호출 계수기 `tests/c4a_callcount.py` · 옛 봉인과 배열 · v3 초안 셋 · 요청서 v1 과 v2 · 부속 A · 시작점 배열 · seed · 상자 · 제약 · 수용 · 문턱 · 인계 조건 · 다른 옵션 7.

## §5 바꿀 자리

옵션 v2 문서 §5-2 의 표를 줄까지 정한 것이다. 이 표와 §6 의 시험, §7 의 근거 폴더 밖을 고쳐야 하면 멈추고 알린다.

| 파일 | 자리 | 바꾸는 것 |
|---|---|---|
| `scripts/reil_c6_profile.py` | :32–33 뒤 | 세대 이름 둘 · `GENERATIONS` 를 더함 |
| | :149 · :156 · :167 · :171 | `cobyqa_options` 가 그 세대의 옵션 · 구현 파일을 씀 (합성 호출 포함) |
| | :222–228 · :237–242 · :254–260 · 머리 글 | `emit` · `check` 의 세대 인자 · `emit-v2` · `check-v2` |
| `scripts/reil_c5_pilot.py` | :658 · :688–697 · :845 | `options` 필수 · `impl` · `accepted` · `cmd_identity` 가 옵션을 적어 넘김 |
| `scripts/reil_c4_e3a.py` | :427–443 | `gen` 인자 (§4-6) |
| `scripts/reil_c4_h.py` | :74–75 | `OPTIONS_GEN` · `OPTIONS` · `DRY_OPTIONS` (0.1 · maxfev 50 · maxiter 100) 를 새 세대에서 |
| | :751 앞 | `shift_one` · `predict_start` 를 더함 |
| | :820–833 | §4-4 의 순서 — 옵션 읽기 · 예측 · `fun` 의 첫 문장에서 `x_first` |
| | :1144 | 세대를 넘김 |
| `scripts/reil_c4_hb.py` | :1422 | 세대를 넘김 (한 줄) |
| `scripts/reil_c4a_run.py` | :12–13 · :83–84 · :104 | 머리 글 · 봉인 · 승인된 판의 이 요청서 이름 (`IMPL_REQUEST_OPTS`) 을 더함 |
| | :114 · :123 · :1480–1490 · :1511 | 스키마 v2 · 옵션 메타 · v1 거부 |
| | :1197– | P3 에 부분 기록의 확인 넷 (§4-5) |
| | :1327–1364 · :1367–1427 | 행 무결성 셋 · 세는 수 |
| | :1730 · :1764–1774 · :1788 · :1795 · :1802–1803 | 세대 · `options_meta_a` · HEADER · 준비 결과 |
| | :1834–1844 · :1849 · :1901– | `_finish_a` — 끝의 옵션 다시 읽기 · 게시와 끝 기록의 옵션 메타 |
| `scripts/reil_c4a_launch.py` | :9 · :51–52 · :57–58 · :66 · :77–78 · :963–964 | §4-8 |
| 판정기 v4 (새 파일) | v3 의 :55 · :94–98 · :250– 에 해당하는 곳 | 항목 이름 둘 · 파일 이름 목록 둘 · 새 항목과 상수 (§4-7) |
| 외곽 v4 (새 파일) | v3 의 :82–86 | 파일 이름 목록 둘 (§4-8) |
| `.gitattributes` | 끝 | 후보 봉인 · 2b 근거 폴더를 바이트 그대로 두는 규칙 두 줄 |

- 옵션 v2 문서 §5-2 에 있던 경로 갱신 셋 (launcher :46 · 게이트 :31 · 외곽 :35) 은 할 일이 없어졌다. 순서 2a 가 같은 경로 문자열에 환경을 다시 만들었다 (원장 §208).
- 같은 표의 게이트 갱신은 **순서 3 으로 미룬다** (결과 보고서 정정 기록 §5). 그때도 지금 게이트를 고치지 않고 새 이름의 파일로 만든다. 지금 게이트는 위 표의 파일을 하나도 읽지 않으므로, 구현 뒤에도 그대로 쓸 수 있다.

## §6 시험

### 6-1. 새 시험 `tests/test_reil_c4a_opts2.py`

자료는 모두 가짜다. 실제 COBYQA 를 부르는 것은 T2 의 둘과 T7 의 셋뿐이고, 그때도 목적함수는 가짜 util 이다. K1 = `scipy.optimize.minimize` 의 실제 호출 상한 (매개변수마다). 산술만 하는 시험과, `minimize` 를 통째로 가짜로 바꾼 시험은 0 이다. 표에 없는 종류의 호출은 모두 0 이다. 마지막 칸은 구현 전 코드에서 날 실패의 종류를 소스로 짚은 **예상**이다. 구속력 있는 목록은 M1 에서 시험 이름마다 단계 · 예외형 · 난 자리까지 적어 커밋한다 (§7-1).

| 시험 | 매개변수 | 보는 것 | K1 | 구현 전 (RED) |
|---|---|---|---|---|
| `test_t01_sealed_starts_have_the_registered_counts` | 상자 2 | 배열 폴더의 MANIFEST 와 상자 (`h.region_bounds` = 봉인의 상자) 를 먼저 맞춘 뒤, r 0.1 에서 서로 다른 시작점 128 · 안 옮긴 행 88 · 두 seed 에 같이 있는 점 0. 대조로 r 1.0 에서 59 · 0 · 23 | 0 | AttributeError |
| `test_t02_the_first_fun_argument_equals_the_prediction` | 상자 2 × seed 2 | `h.run_phase_a` 로 봉인 시작점 64 씩. 가짜 util 이 첫 평가에서 오류를 내 한 번만 부른다. 시험이 `minimize` 바깥에서 `fun` 을 감싸 **첫 인자를 따로 복사**하고, 그 복사 = 행의 `x_first` = 행의 `x_base` = 시험의 참조 계산 (모두 정확히 같음) | 64 | KeyError |
| `test_t02_branch_values_and_their_neighbours` | 상자 2 | 정규화 ±0.95 · ±0.9 에 해당하는 원 단위 값과 그 양옆 표현 가능 값 (좌표 4 × 4 × 3 = 48) + 정확 경계 8. 같은 대조를 하고, 되돌린 뒤 어느 갈래로 갔는지도 기록 | 56 | KeyError |
| `test_t02_a_reused_buffer_and_later_calls_keep_the_first_point` | — | 가짜 `minimize` 가 예측과 다른 점 A 를 넘기고, 같은 버퍼를 B 로 바꿔 다시 부른다 → `x_first` 는 A. 덮어쓰기 · 버퍼 보관 · 예측 베끼기를 잡는다 | 0 | KeyError |
| `test_t02_a_failed_first_progress_notice_keeps_x_first` | — | 첫 진행 통지가 실패해 멈춘 부분 기록에도 첫 인자가 남음 | 0 | KeyError |
| `test_t03_one_dimension_keeps_more_than_three_images` | — | 유리수 격자 201 점 → 상 183 (r 1.0 이면 3) · 양 끝 · 중앙 · 내부점 | 0 | AttributeError |
| `test_t03_thresholds_and_their_neighbours` | 문턱 4 | 정규화 값 ±0.95 · ±0.9 와 그 양옆 (모두 12 값) 이 §3-3 의 기대값으로 감 | 0 | AttributeError |
| `test_t03_fixed_width_is_strict` | 폭 3 | 2 차원 상자에서 폭이 `tol` 바로 아래면 고정, 같거나 바로 위면 고정이 아님 | 0 | AttributeError |
| `test_t04_three_and_four_dimensions` | 차원 2 | −0.37 · 0.23 그대로 · −0.99 와 −0.96 은 모두 −1 이 되고 두 행이 남음 | 0 | AttributeError |
| `test_t04_clip_replacement_projection_and_fixed_stay_apart` | — | `hb.profile_starts` · `hb.seal_starts` 의 자르기 · 대체 기록과 새 칸이 섞이지 않음 | 0 | AttributeError |
| `test_t05_row_integrity` | 경우 26 | 실행기의 행 무결성. 받아들이는 7 은 세는 수까지, 거부하는 19 는 오류의 종류까지 | 0 | 받아들이는 7 KeyError (세는 수) · 거부하는 19 AssertionError |
| `test_t05_structural_partials_are_mapped` | 경우 14 | 감시 반환의 `structural[]` ↔ 행의 부분 기록 (P3). 거부하는 10 은 걸린 항목 이름까지 | 0 | 받아들이는 4 통과 · 거부하는 10 AssertionError |
| `test_t05_judge_accepts_normal_folders` | 경우 7 | 온전한 실행 폴더에서 `phase_a.` 항목 17 (목록의 16 과 `phase_a.frame`) 을 이름으로 하나씩 참이라고 단언하고, 공통 항목 · `execution_validity` · 인계 목록 · 세는 수까지 본다 | 0 | FileNotFoundError |
| `test_t05_judge_start_match_refuses` | 경우 26 | 그 폴더의 사본에서 아래 표의 파일을 함께 바꾸고 해시를 모두 다시 적은 뒤, **`start_match` 만 거짓**이고 걸린 번호와 확인 이름이 표와 같음 · 나머지 항목은 모두 참 · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t05_judge_reads_a_run_without_waves` | — | 준비가 마감을 넘겨 wave 없이 끝난 실행 폴더 (`SUPERVISOR_A.jsonl` 이 없다) → 새 두 항목은 참이고 `counts` 에 '볼 행 없음' · `phase_a.counts` 와 `execution_validity` 는 거짓 · 인계 0. 정상 실행 폴더의 사본에서 그 파일만 지우면 `start_match` 가 1 `unreadable` 로 거짓 | 0 | FileNotFoundError |
| `test_t05_judge_direct_cases` | 경우 2 | 판정기의 두 확인 함수를 바로 부른다 (폴더를 만들지 않는다). 정상 기록 17 을 모두 받아들이고, 거부 경우 89 에서 두 항목의 참 · 거짓 · 번호 · 이름이 모두 등록한 것과 같음. 먼저 경우의 수를 단언하고, 어긋난 것을 모두 모아 한 번에 견준다 | 0 | FileNotFoundError |
| `test_t05_judge_one_field_changes` | 파일 6 | 등록한 칸 표 (`FIELD_TABLE_v3.json`) 의 '본다' 와 '일부만 본다' 를 파일마다 모두 바꿔 넣어 본다 (모두 1,320 — 거부 1,281 · 받아들임 39). 항목 · 번호 · 이름이 표와 같음 ('읽지 못함' 은 거짓이기만 하면 된다) | 0 | FileNotFoundError |
| `test_t05_judge_center_row_needs_the_options_item` | — | 정확히 중앙에서 시작하는 합성 행에서 반경만 옛 값 → 시작점 확인은 참 · 옵션 확인은 거짓. 봉인 행에는 정확한 중앙이 없어 따로 본다 | 0 | FileNotFoundError |
| `test_t06_front_identity` | 경우 9 | 앞단 식별 (`e3a.identity` → `c5.env_identity`) — 받아들이는 2 · 거부하는 7 | 0 | AttributeError |
| `test_t06_c5_identity_needs_explicit_options` | — | `options` 에 기본값이 없음 (서명을 먼저 본다) · 빠뜨려 부르면 `TypeError` | 0 | AssertionError |
| `test_t06_back_check` | 경우 8 | `options_meta_a` — 받아들이는 1 · 거부하는 7 | 0 | AttributeError |
| `test_t06_prepare_a_passes_the_generation` | — | `prepare_a` 가 앞단 식별에 세대를 넘김 (앞 단계는 가짜 · 가짜는 받은 인자만 모으고 단언은 바깥에서 한다 — `prepare_a` 는 안에서 난 예외를 모두 바꿔 버린다 · 이름은 시험에 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_dry_entries_pass_the_generation` | 진입점 2 | `h.dryrun` · `hb.dryrun_b` 가 식별 함수에 새 옵션 여덟과 구현 파일 이름 다섯 (`models.py` 포함) 을 넘기고, 결과의 `full_c6_check` 가 `NOT_RUN` 임 | 0 | AssertionError |
| `test_t06_the_synthetic_call_uses_the_generation` | 세대 2 | `cobyqa_options` 의 합성 호출을 가로채 넘긴 옵션 여덟을 시험에 글자로 적은 표와 견줌 (세대는 위치 인자로 준다) | 0 | TypeError |
| `test_t06_dry_options_are_fixed` | — | `h.DRY_OPTIONS` 의 여덟 — 반경 0.1 · maxfev 50 · maxiter 100 과 나머지 다섯 | 0 | AssertionError |
| `test_t06_minimize_receives_the_recorded_options` | — | `minimize` 를 가로채 받은 옵션 = `options_received` = 새 세대 (0.1 을 글자로 적어 견준다) | 0 | AssertionError |
| `test_t06_judge_options_binding_refuses` | 경우 15 | T5 의 폴더에서 옵션 쪽을 아래 표대로 바꿈 → **`options_binding` 만 거짓**이고 걸린 번호와 확인 이름이 표와 같음 (`seal_manifest` 만 두 항목 모두 거짓 · 둘 다 1) · `execution_validity` 거짓 · 인계 0 | 0 | FileNotFoundError |
| `test_t07_first_call_error_keeps_x_first` | — | 평가 수 1 의 `solver_error` 행 | 1 | KeyError |
| `test_t07_no_call_is_recorded_as_unobserved` | — | 가짜 `minimize` 가 `fun` 전에 최적화기 쪽 오류 → `x_first` null + 까닭 · 평가 수 0 의 행. 오류의 출처가 SciPy 로 분류되도록 가짜 함수를 SciPy 경로의 파일 이름으로 만든다 | 0 | KeyError |
| `test_t07_a_structural_error_before_any_call` | — | `fun` 전에 구조 오류 → 부분 기록에 예측 다섯 칸 · `x_first` null + 까닭 | 0 | KeyError |
| `test_t07_structural_partial_keeps_x_first` | — | 첫 평가에서 우리 코드 오류로 멈춘 부분 기록 | 1 | KeyError |
| `test_t07_a_partly_fixed_box` | — | 한 좌표의 폭 0 — 첫 인자 = 예측 · `start_fixed` | 1 | KeyError |
| `test_t07_unsupported_inputs_are_refused` | 입력 6 | 모두 고정 · `scale` False · 반경 0 · 비유한 · 차원 · 뒤집힌 경계 → `ValueError` | 0 | AttributeError |
| `test_t07_an_unsupported_input_stops_with_a_partial` | — | 그런 입력을 받은 `run_local` 이 `minimize` 를 부르지 않고 (가짜 `minimize` 가 부른 횟수를 세고, 0 인 것을 바깥에서 먼저 단언) 구조 중지 · 부분 기록에 준 시작점과 받은 옵션이 남음 | 0 | AssertionError |
| `test_t08_exact_bounds_and_round_trips_are_not_moves` | — | 경계점 16 = 모두 False · 정규화 값이 바뀌는 넷과 원 단위 값이 달라지는 넷이 §3-3 의 두 집합 그대로 · G 를 어긴 시작점을 고치지 않음 | 0 | AttributeError |
| `test_f1_the_candidate_seal_is_the_registered_one` | — | 후보 봉인 폴더의 파일 11 · 등록 sha256 둘 · 나머지 9 = `NS` | 0 | FileNotFoundError |
| `test_f2_pinned_constants_match_the_committed_files` | — | 실행기의 봉인 상수 = 등록 값 (먼저 본다) · launcher · 판정기의 상수도 같음 · launcher 의 `EXTRA_EXECUTED` = 지금의 `reil_c6_profile.py` | 0 | AssertionError |
| `test_f2_frame_lists_agree` | — | launcher · 외곽 v4 · 판정기 v4 의 파일 이름 목록이 서로 같고, 증거 폴더에 두는 사본의 목록 (외곽 · 판정기) 도 같음. 그 이름의 파일이 모두 있고 v3 는 끝 기록기 하나뿐 | 0 | FileNotFoundError |
| `test_f3_outer_v4_is_outer_v3_except_for_names` | — | 머리 글과 이름 상수를 뺀 AST 가 v3 와 같음 | 0 | FileNotFoundError |
| `test_f4_judge_v4_keeps_the_old_items` | — | E 단계 결과 = v3 · 목록의 옛 항목 14 와 `phase_a.frame` 그대로 + 둘 · 빈 폴더에서 새 둘 다 거짓 | 0 | FileNotFoundError |
| `test_f5_the_old_generation_is_kept` | — | `COBYQA_OPTIONS` 의 값 8 · `c5.OPTIONS` = 옛 세대 · `gen` 없는 `e3a.identity` 가 옛 세대의 옵션을 적어 넘기고 `full_c6_check` 는 지금처럼 "CREDITED…" | 0 | AttributeError |
| `test_f6_implementation_requests_are_not_execution_requests` | — | launcher 의 사전 점검에서 승인 문제와 환경 탐침을 문제 없음으로 바꿔 둔다. 보통 경로에서는 문제 목록이 비고, 두 구현 요청서 (C4-A 의 것과 이 요청서) 의 경로에서는 저마다 그 경로의 문제 **하나만** 남음. 자식 실행 0 | 0 | AttributeError |
| `test_f7_store_and_end_record_carry_the_options` | — | 세 곳의 메타가 같음 (`STORE_A` 를 먼저 본다) · v1 스키마 거부 | 0 | KeyError |
| `test_f7_options_read_again_at_the_end` | 경우 2 | 끝에서 옵션이 바뀜 · 봉인을 읽지 못함 → 예외 없이 끝 기록이 써지고, 까닭이 적히고, 유효성 false (`END_RECORD.options_error` 를 먼저 본다) | 0 | KeyError |
| `test_f8_the_judge_unit_table_matches_the_plan` | — | 판정기에 적힌 unit 이름 77 = `h.units()` (순서까지). 판정기의 계획 함수에 그 표와 미실행 22 를 준 **줄이지 않은 계획** (wave 12 · 작업 7,040) 이 시험이 따로 만든 계획과 작업마다 같음 — wave · 신원 아홉 · `x0` | 0 | FileNotFoundError |

- 함수는 45, 시험 이름 (매개변수마다) 은 모두 168 이다. 실제 COBYQA 호출의 합 상한: 4 × 64 + 2 × 56 + 3 = **371** (v1 · v2 와 같다).
- **거부를 보는 시험은 까닭까지 단언한다.** 행 무결성은 오류의 종류, P3 은 항목 이름, 판정기의 두 항목은 걸린 번호와 확인 이름, 앞단 식별과 뒤쪽 확인은 문제 글이나 예외 글에 든 이름 (옵션 · 파일 · 세대 · 표지) 을 본다. 다른 까닭으로 우연히 거부된 것을 통과로 세지 않기 위해서다.
- 시험이 쓰는 기대값은 시험 파일 안의 **따로 쓴 참조 계산**으로 만든다 (구현 함수로 기대값을 만들지 않는다). 매개변수 목록은 구현에 기대지 않는다 — 수집은 구현 전에도 된다.
- **가짜로 바꾼 함수 안에서는 단언하지 않는다.** 받은 인자만 모으고 바깥에서 견준다. 구현이 예외를 잡아 바꾸는 자리에서 단언이 묻히지 않게 하기 위해서다.
- 옵션 세대를 받는 시험은 새 이름 (`prof.OPTS_V1` · `prof.OPTS_V2`) 을 첫 줄에서 읽는다 → 옛 코드에서는 `AttributeError`. 합성 호출의 시험만 세대를 글자로 적어 위치 인자로 준다 → `TypeError`.
- **판정기를 바로 부르는 두 시험만 예외다.** 합성 기록 · 거부 경우 · 칸 표는 시험 파일이 아니라 근거 폴더의 세 파일 (§2) 에서 가져온다. 시험은 먼저 그 sha256 을 맞춘다. 가져오는 것은 기록과, 구현 전에 등록해 둔 기대값이다. 모형의 판정 함수를 판정기 대신 쓰지 않는다.
- 옵션 봉인이 필요한 시험은 `NS` 의 바이트와 §4-2 의 등록 바이트로 임시 폴더에 만든 봉인을 쓴다. 저장소의 후보 봉인 폴더에 기대는 시험은 `test_f1` 하나다.
- T2 의 점 기록 (원 단위 값 · 정규화 값 · 갈래 · 예측 · 행의 관측 · 시험의 관측) 은 `REIL_OPTS2_EVIDENCE` 를 준 실행에서만 근거 폴더에 쓴다.
- T3 의 183 을 좁은 float 구간에 강제하지 않고, 실제 다듬기 횟수를 늘리지 않는다 (옵션 v2 문서 §7).

**경우의 이름** (표에 '경우' 로 적은 것)

- `test_t05_row_integrity` — 받아들임 7: `normal` · `first_call_error` · `no_call` (평가 수 0 · 까닭 있음) · `partial_normal` · `partial_no_call` · `interrupted_not_returned` (부분 기록이 돌아오지 않은 중단 행) · `not_started`.
- `test_t05_row_integrity` — 거부 19: `x_first_length` · `x_first_nonfinite` · `x_first_changed` · `x_base_and_x_first_changed` · `moved_flag_changed` · `center_options_only` (중앙 시작점 · 옵션만 다름) · `no_call_with_value` · `no_call_without_note` · `evaluated_without_value` · `evaluated_with_note` · `bool_in_x_base` · `bool_in_x_first` (예측이 정확히 1.0 인 좌표에 True) · `moved_flag_as_int` · `prediction_missing` (다섯 칸이 없는 옛 꼴의 행) · `partial_not_dict` · `partial_x_base_and_x_first_changed` · `partial_options_changed` · `partial_no_call_with_value` · `partial_prediction_missing` (시작점을 적기 전에 멈춤).
- `test_t05_structural_partials_are_mapped` — 받아들임 4: `normal` · `event_without_a_number` (번호 없는 중지 규칙의 사건) · `first_notice_failed` (감시의 하한 0 · 평가 수 1) · `partial_with_nan` / 거부 10: `entry_without_partial` · `row_without_partial` · `row_differs_from_entry` · `entry_for_an_unplanned_task` · `row_partial_without_entry` · `identity_changed` (아홉 칸을 하나씩 바꿔 모두 모은 뒤 견준다) · `fewer_evaluations_than_observed` · `boolean_task_number` · `entry_twice` · `copies_differ_in_type` (한 사본의 1 을 true 로).
  걸리는 항목은 `entry_without_partial` · `entry_for_an_unplanned_task` · `boolean_task_number` 가 `partial_entry`, `identity_changed` 가 `partial_identity`, `fewer_evaluations_than_observed` 가 `partial_eval_bound`, 나머지 다섯이 `partial_pair` 다.
- `test_t05_judge_accepts_normal_folders` — 받아들임 7: `complete` (wave 4 · unit 10 인계) · `stopped` (둘째 ρ wave 의 구조 중지 · 끝난 unit 8 만 인계 · 돌려받은 부분 기록 하나와 돌려받지 못한 행 하나 · 셋째 ρ 는 미실행) · `no_call_row` (한 unit 이 일치 127 + 미관측 1 이고 그대로 인계) · `stopped_no_call_partial` (부분 기록의 평가 수 0) · `rho_precondition` (한 행의 J_D 에 유효한 증인이 없어 그 ρ 만 건너뜀 · wave 3 · unit 9 인계) · `last_wave_not_started` (남은 시간이 모자라 마지막 ρ 의 wave 를 시작하지 않음 · wave 4 · unit 9 인계) · `first_wave_stop_no_call` (첫 wave 에서 한 작업이 평가 전에 구조 중지 · 부분 기록 하나를 돌려받음 · 인계 0 — AF2).
- `test_t05_judge_direct_cases` — 받아들임 1: `accepts` (정상 기록 17) / 거부 1: `refuses` (거부 경우 89).
- `test_t06_front_identity` — 받아들임 2: `new_options_new_seal` · `old_options_old_seal` / 거부 7: `new_options_old_seal` · `old_options_new_seal` · `models_file_changed` · `impl_name_missing` · `gen_omitted` · `unknown_gen` · `accepted_false`.
- `test_t06_back_check` — 받아들임 1: `match` / 거부 7: `old_seal` · `impl_name_missing` · `unknown_gen` · `accepted_false` · `all_documented_false` · `non_radius_option_differs` · `manifest_entry_differs`.
- `test_f7_options_read_again_at_the_end` — 거부 2: `changed` · `unreadable`.

**판정기의 거부 경우 — 폴더로도 보는 41.** '함께 바꾸는 것' 을 모두 바꾼 뒤 해시를 다시 적는다: `END_RECORD.records_before_end.files` 의 그 파일 · `STORE_A` 를 바꿨으면 `END_RECORD.store_publish` 의 sha256 과 크기도. 한쪽만 바꾸면 사본 확인이 먼저 걸려 보려던 확인을 보지 못한다. 짝이 빠진 것을 보는 경우만 한쪽을 바꾼다.

`test_t05_judge_start_match_refuses` (26)

| 걸리는 확인 | 경우 | 함께 바꾸는 것 |
|---|---|---|
| 1 `box_file` | `box_file` (MANIFEST 는 그대로 두고 상자 파일만) | 재료 |
| 1 `npy_files` | `npy_file` | 재료 |
| 1 `arrays_manifest` | `arrays_manifest` | 재료 |
| 2 `not_run_reason` | `unit_hidden_wrong_reason` (J_V 를 끝점 관문으로) · `unit_hidden_data_gate` (같은 행의 J_D 와 ρ 를 함께 자료 관문으로) | 기록을 다시 만듦 |
| 2 `rho_not_run_without_cause` | `rho_hidden` · `rho_hidden_before_the_stop` (둘째 ρ 에서 중지된 실행에서 끝난 첫 ρ 를) | 기록을 다시 만듦 |
| 4 `line_plan` | `supervisor_x0` | `SUPERVISOR_A` |
| 5 `row_identity` | `pair_swap` (두 작업의 번호와 시작점을 맞바꿈) | `STORE_A` · `ROWS_A` |
| 5 `task_order` | `unit_swap` · `row_order_in_unit` · `duplicate_row` · `missing_row` | `STORE_A` · `ROWS_A` |
| 5 `rows_copy` | `rows_a_only` | `ROWS_A` |
| 6 `start_value` | `x_base_and_x_first_changed` · `moved_flag_only` | `STORE_A` · `ROWS_A` |
| 6 `first_call` | `x_first_only` · `evaluated_without_value` | `STORE_A` · `ROWS_A` |
| 6 `no_call_value` | `no_call_with_value` | `STORE_A` · `ROWS_A` |
| 6 `no_call_note` | `no_call_without_note` | `STORE_A` · `ROWS_A` |
| 6 `no_call_termination` | `no_call_but_converged` (평가 수 0 인데 `termination` 은 수렴) | `STORE_A` · `ROWS_A` |
| 7 `partial_start_value` | `partial_x_base_and_x_first_changed` | `STORE_A` · `ROWS_A` · `SUPERVISOR_A` |
| 7 `partial_no_call_value` | `partial_no_call_with_value` | `STORE_A` · `ROWS_A` · `SUPERVISOR_A` |
| 7 `pair` | `partial_missing_in_row` | `STORE_A` · `ROWS_A` |
| 7 `pair` | `partial_missing_in_line` | `SUPERVISOR_A` |
| 8 `handoff_unobserved` | `unit_never_observed` (`J_V\|A1\|0` 의 128 행이 모두 미관측인데 인계 목록에 있음) | 기록을 다시 만듦 |

`test_t06_judge_options_binding_refuses` (15)

| 걸리는 확인 | 경우 | 함께 바꾸는 것 |
|---|---|---|
| 1 `seal_manifest` | `seal_manifest` (두 항목 모두) | 재료 |
| 1 `options_file` | `options_file` (MANIFEST 는 그대로) | 재료 |
| 2 `planned` | `planned_value` | `STORE_A` · `HEADER` · `END_RECORD` · 재료 · 고정값 둘 |
| 2 `documented` | `documented_false` | `STORE_A` · `HEADER` · `END_RECORD` · 재료 · 고정값 둘 |
| 2 `accepted` | `accepted_false` | `STORE_A` · `HEADER` · `END_RECORD` · 재료 · 고정값 둘 |
| 2 `implementation` | `implementation_names` | `STORE_A` · `HEADER` · `END_RECORD` · 재료 · 고정값 둘 |
| 3 `meta` | `header_options` | `HEADER` |
| 3 `meta` | `store_options` | `STORE_A` |
| 3 `meta` | `end_options` | `END_RECORD` |
| 3 `meta` | `one_value_everywhere` (`final_tr_radius` 를 세 파일과 모든 행에서) | `STORE_A` · `ROWS_A` · `HEADER` · `END_RECORD` |
| 4 `identity` | `header_generation` | `HEADER` |
| 5 `schema` | `store_schema_v1` | `STORE_A` |
| 5 `schema` | `end_schema_v1` | `END_RECORD` |
| 6 `row_options` | `one_row` | `STORE_A` · `ROWS_A` |
| 6 `partial_options` | `one_partial` | `STORE_A` · `ROWS_A` · `SUPERVISOR_A` |

- '재료' 는 봉인과 배열의 파일이고 '고정값 둘' 은 판정기에 적힌 두 sha256 이다. 2 의 넷은 바꾼 봉인에 그 두 값과 기록에 적힌 sha256 (옵션 칸 셋 · `HEADER.identity` 의 둘) 을 모두 맞춘 뒤 본다 — 그래야 바이트가 아니라 칸의 확인이 걸린다.
- '기록을 다시 만듦' 은 나머지 파일 (작업 번호 · 감시 줄 · 셈 · 무결성 · 규칙 기록 · 인계) 까지 앞뒤가 맞게 다시 만든 것이다. 그래야 다른 항목이 먼저 거짓이 되지 않는다.

**함수를 바로 불러서만 보는 48** (`test_t05_judge_direct_cases` 의 `refuses` 는 위의 41 과 이 48 을 함께 본다). 바꾸는 파일은 `judge_model_v3.out.txt` 의 B 에 있다.

| 걸리는 확인 | 경우 |
|---|---|
| 시작점 1 `record_files` · 옵션 1 `record_files` | `record_file_changed_later` |
| 시작점 2 `waves_zero` | `waves_zero_without_the_deadline` · `waves_zero_with_leftovers` · `deadline_flag_with_waves` |
| 시작점 2 `stop` | `stop_only_in_the_last_line` · `stop_in_an_earlier_line` · `stop_without_a_cause` · `stop_seen_by_the_monitor_only` |
| 시작점 2 `not_run_reason` | `data_unit_hidden_alone` · `unknown_name_among_the_not_run` · `rho_hidden_as_a_gate` |
| 시작점 2 `rho_run_without_precondition` | `rho_run_on_a_zero_denominator` |
| 시작점 2 `rho_denominators` | `denominator_changed` · `denominator_for_a_rho_that_did_not_run` |
| 시작점 2 `rho_value` | `rho_value_does_not_follow_the_denominators` |
| 시작점 3 `next_task_id` | `next_task_id_is_short` |
| 시작점 4 `line_count` | `one_line_missing` |
| 시작점 4 `called_line` | `uncalled_wave_marked_as_called` |
| 시작점 4 `uncalled_line` | `call_flag_only` · `call_flag_and_count` · `uncalled_line_with_a_structural_list` · `finished_rows_in_an_uncalled_wave` |
| 시작점 4 `missing_stop` | `unfinished_rows_without_a_stop` · `entry_moved_to_an_earlier_line` |
| 시작점 4 `unit_verdict` | `finished_unit_marked_incomplete` |
| 시작점 4 `call_counts` · 옵션 3 `maxfev` | `call_count_only` |
| 시작점 5 `unit_set` | `rows_of_a_unit_that_did_not_run` |
| 시작점 6 `start_type` | `true_in_x_base` |
| 시작점 6 `first_call` | `true_in_x_first` |
| 시작점 7 `entry_task` | `entry_number_is_true` · `entry_for_a_task_of_an_earlier_wave` · `returned_partial_without_a_number` |
| 시작점 7 `entry_partial` | `entry_without_partial` |
| 시작점 7 `pair` | `partial_copies_differ_in_type` · `entry_twice` · `partial_on_a_finished_row` |
| 시작점 7 `partial_identity` | `partial_task_id_changed` · `partial_x0_changed` |
| 시작점 7 `partial_eval_bound` | `partial_count_erased` |
| 시작점 7 `structural_missing` | `returned_partial_erased_everywhere` |
| 시작점 8 `handoff_list` | `finished_unit_dropped_from_the_handoff` · `unfinished_unit_in_the_handoff` |
| 시작점 8 `nothing_checked` | `nothing_checked` · `first_wave_not_started` |
| 옵션 2 `all_documented` | `all_documented_false` |
| 옵션 3 `options_error` | `options_error_without_a_field` |
| 옵션 3 `maxfev` | `rule_maxfev` |
| 옵션 4 `identity` | `identity_with_problems` |

**정상 기록 17** (`accepts`) = 폴더로도 보는 일곱 · `waves_zero` (폴더로는 `test_t05_judge_reads_a_run_without_waves` 가 본다) · `zero_denominator_rho_not_run` (분모가 0 이라 ρ 를 건너뜀) · `first_wave_stop_midway` · `stopped_after_all_rows_finished` (행은 다 끝났지만 unit 이 900 s 를 넘어 사후 검사로 멈춤) · `measurement_deadline` · `late_structural_after_the_deadline` (마감으로 멈춘 뒤 구조 중지의 부분 기록이 도착) · `partial_with_nan` · `first_notice_failed` · `stop_rule_event` · `two_partials`.

**판정기 시험의 바탕 폴더.** 실제 봉인 시작점으로 만든 온전한 실행 폴더 여섯 — 정상 실행 · 둘째 ρ 에서 구조 중지 · 분모가 없어 ρ 하나를 건너뜀 · 마지막 wave 를 시작하지 않음 · 첫 wave 에서 평가 전에 구조 중지 · 준비가 마감을 넘겨 wave 0 — 을 한 번 만들어 경우마다 복사해 쓴다. 바꿔 보는 시험은 앞의 둘에 한다.

- 시험은 판정기 v4 파일을 가장 먼저 불러온다. 그래서 구현 전의 실패는 '그 파일이 없다' 하나다.
- `run/` 의 파일은 `c4a.execute_a` 가 가짜 감시로 만들고, 외곽 · launcher · 감시 조각 · 사전 점검 · 승인 블록의 기록은 시험이 합성한다. 저장소 · 봉인 · 배열 · 원장 · launcher 의 경로를 담은 판정기 상수는 불러온 모듈 위에서 임시 폴더로 돌린다.
- 77 unit 을 모두 쓰면 폴더마다 7,040 행이라 느리다. 그래서 불러온 판정기 모듈의 unit 표만 열하나로 줄인다: `J_V|A0|0` · `J_V|A1|0` · `J_D|A0|0` · `rho|A0|0` · `J_Vs|A0|0` · `J_V|A0|1` · `J_D|A0|1` · `rho|A0|1` · `J_V|A0|2` · `J_D|A0|2` · `rho|A0|2` (J_Vs 하나는 미실행). 영역 상자 둘 · 뒤 wave 셋 · 이름순과 다른 실행 순서 · 중지 앞뒤의 ρ 가 들어 있다.
- 줄인 표에서는 드러나지 않는 잘못이 있다 — A2 에 A0 의 배열을 쓰거나 행 번호를 마지막 글자로 읽는 판정기가 그렇다 (작은 표에서는 어긋난 작업 0, 전체에서는 1,408 과 640). 줄이지 않은 계획은 `test_f8` 이 견준다. 77 unit · 7,040 행 전체에서 두 항목이 정상 기록을 거부하지 않는다는 것은 §3-4 의 계산이 실제 기록으로 보였다 (새 칸만 계산해 채웠다).

### 6-2. 기존 시험의 수정

기존 단언을 지우거나 느슨하게 하지 않는다. 줄어드는 것은 하나이고 아래에 적는다.

| 파일 | 자리 | 고치는 것 | 구현 전 |
|---|---|---|---|
| `tests/test_reil_c4_0b2.py` | `test_b0_1` :201–236 | 행 전체를 견주는 세 기대값에 §4-4 의 칸 일곱을 더함. 그 시험의 시작점에서 `x_base` 의 넷째 값은 0.09999999999999998, `x_first` 의 넷째 값은 0.1 이다 (가짜 호출이 준 값을 그대로 넘긴다) | AssertionError |
| `tests/test_reil_c4a.py` | `_done` :75 | 완료 행에 일곱 칸과 `options_received`. 예측은 시험 파일 안의 따로 쓴 계산 (반경 0.1) 으로 만들고 구현 함수를 부르지 않는다 | 통과 (옛 코드는 보지 않음) |
| | :1462 (T17 의 평가 수 0 인 행) | `x_first=None` · `x_first_note="평가 0 회 (solver_error)"` 를 같이 적음. 시험의 기대 (오류 아님 · 인계 그대로) 는 그대로 | 통과 |
| | `_prep` :184 | `options_meta` · `options_now` | 통과 |
| | :909 · :918 · :926 | `options=` 를 넘김 | TypeError (그 두 시험) |
| `tests/test_reil_c5_pilot.py` | :46 | `os._exit(7)` → `os.kill(os.getpid(), 9)` (AE2) | 통과 |
| | `FAKE_UTIL` :24– · `test_05_global_stops` :277– | 두 자식의 시작을 확인한 뒤에 멈춘다 (AF3). 자식마다 첫 목적함수 평가에서 표지 파일을 하나씩 쓴다. 일곱 경우 모두, 멈춤을 일으키는 쪽 (가짜 목적함수의 급종료와 구조 오류 · 가짜 메모리와 디스크 표본 함수) 이 두 표지가 다 있을 때까지 많아야 10 s 기다린 뒤에 일으킨다. 모이지 않으면 '두 자식의 시작을 확인하지 못함' 이라는 따로 된 까닭으로 떨어진다. 한도 · 신호 · 기대하는 중지 사유 · 계수기의 상한은 그대로다 | 통과 |
| | :301–305 | `worker_exit` 일 때 `"exitcode -9"` 가 중지 사유에 있음 · 사유에 적힌 작업자의 끝 기록이 `worker_end` 에 없음을 더 봄 | 통과 |
| | `_sealed` :312 · :342 | 합성 봉인에 `accepted` · `all_documented` true · `options=dict(pl.OPTIONS)` 를 적어 넘김 | 통과 |
| `tests/test_reil_c6_profile.py` | :108 · :151 | 가짜 `emit` · `cobyqa_options` 가 세대 인자를 받음 | 통과 |
| `tests/test_c4a_callcount.py` | :38 · :44 · :179 · :197 · :256 · :275 · :541 · :599 · :643 · :729 | 격리한 자식을 띄우는 열 줄에 `-B` 를 더함 (AE3). 고친 뒤의 바이트는 미리 정한다: 55,095 B `60b3e4aa60b7ae1f3a07d6ef6ea7588d56b5fa60a841f5661089e1ca820643da` | 통과 |

- **AE2 로 줄어드는 것:** 종료 코드 7 처럼 양수로 끝난 작업자를 이 시험이 더는 만들지 않는다. C5 의 감시는 종료 코드의 부호를 가리지 않고 끝 기록의 유무를 본다 (`reil_c5_pilot.py:478–481`). 호출 계수기가 '신호 없이 끝 기록 없이 죽은 자식' 을 문제로 적는 규칙은 그대로다.
- 급종료 시험의 종료 신호는 많아야 4 번이다 (작업자 둘이 스스로에게 하나씩 · 부모의 종료 신호 하나 · 소유하지 않은 프로세스의 정리 하나 — 소스로 셈). 상한 5 는 그대로다.
- **AF3 의 까닭 (급종료 시험):** 계수기는 fork 한 자식마다 시작 기록이 정확히 하나이기를 요구한다 (`tests/c4a_callcount.py:959`). C5 의 부모는 자식을 띄운 바로 다음 바퀴에 멈출 수 있어서, 자식이 시작 기록을 쓰기 전에 종료 신호를 받을 수 있다. 표지는 목적함수 안에서 쓰므로 계수기의 시작 기록보다 늦다. 얼마나 잦은 일인지는 재지 않았다.
- **AE3 의 까닭:** 격리 모드 (`-I`) 의 자식은 `PYTHONDONTWRITEBYTECODE` 를 무시한다. §208 은 이 환경을 쓰는 실행을 모두 `-B` 또는 그 변수로 부르라고 했다. 실행 목록의 다른 시험 파일에는 `-B` 없이 격리 자식을 띄우는 줄이 없다.

### 6-3. 실행 목록과 호출 상한

- **실행 목록 16 파일 (순서까지 고정)** = 2026-12-08 GREEN 의 13 을 그때의 순서로 — `test_c4a_callcount.py` · `test_reil_c4_0a.py` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` · `_0b2_fix` · `test_reil_c4e.py` · `test_reil_c4e1_launch.py` · `test_reil_c4e1_runner.py` · `test_reil_c4e_fix.py` · `test_reil_c4a.py` — 그 뒤에 `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py`.
  수집되는 이름은 352 + 168 + 43 + 20 = **583** 이고, 앞의 352 는 2026-12-08 의 목록 (`fe85bd73…`) 과 같아야 한다.
- **RED 여섯** = 같은 순서에서 `test_c4a_callcount.py` · `test_reil_c4_0b2.py` · `test_reil_c4a.py` · `test_reil_c4a_opts2.py` · `test_reil_c5_pilot.py` · `test_reil_c6_profile.py` — 이름 239 + 168 = **407**.
- 호출 계수기 `tests/c4a_callcount.py` (`d8916091…`) 는 고치지 않고 쓴다. 허용표는 2026-12-08 의 78 행 (`evidence/reil_c4a_impl_20261208/b0/ALLOW_A_TABLE.json` `dd58887f…`) 의 상한을 그대로 두고 새 파일로 만든다. 다른 것은 셋이다 — 위 표의 K1 행과 아래 C5 시험의 행을 더함 · 고정 스크립트 (`selfcheck_script_d`) 의 바이트를 198 B 에서 204 B `9937e96f14c16f182833e4cb9878030347754f7566e66b4d499f20f5436ca99c` 로 · `sources` 의 고친 시험 파일을 새 바이트로. 상한은 실행을 본 뒤 올리지 않는다.
- **`test_reil_c5_pilot.py` 의 상한** (처음 계수기에 들어간다 · 시험마다 · 매개변수마다):

  | 시험 (앞머리) | minimize | 새 프로세스 · git | 종료 신호 | fork |
  |---|---|---|---|---|
  | `test_02_` 의 여섯 (`util_error` · `an_error_inside_scipy` · `structural_errors` · `an_error_in_our_own_wrapper` · `a_reeval_error` · `unknown_option_warning`) 과 `test_03_nonfinite` | 1 | 0 | 0 | 0 |
  | `test_04_all_runs_complete` · `test_04_a_stop_before_start` · `test_04_the_measurement_boundary` | 4 · 3 · 6 | 0 | 4 | 2 |
  | `test_05_global_stops` | 4 | 1 (python `-c` 한 줄 — 코드 sha256 고정) | 5 | 2 |
  | `test_07_git_state` | 0 | 2 (git) | 0 | 0 |
  | `test_08_runs_and_reeval` | 2 | 0 | 0 | 0 |
  | 그 밖 | 0 | 0 | 0 | 0 |

- **보존된 util 사본:** 위 목록에는 `reviews/prereview_pybamm_reil_20261003/external/util_LFP.py.txt` (32,909 B · `bdf78273…`) 를 합성 곡선으로 부르는 시험이 있다 (`_0a` · `_0a_fix` · `_0b1` · `_0b1_fix` · `_0b2` · `test_reil_c5_pilot.py` :478). REIL 원자료와 `util_LFP.py` 원본은 읽지 않는다. 앞 다섯 파일은 2026-12-08 구현 때와 같고, `test_reil_c5_pilot.py` 의 적재 시험 하나가 더해진다. 이번에 다시 묻는다 (`AD2`).
- 실제 COBYQA 를 부르는 기존 시험 (`_0b1` · `_0b1_fix` · `_0b1_fix2` · `_0b2` 의 일부) 은 `h.DRY_OPTIONS` 를 쓰므로 0.1 에서 다른 길로 푼다. 반경에 매인 기대값은 소스에서 찾지 못했고 통과할 것으로 보지만, 확인한 적은 없다. 떨어지면 기대값을 맞추지 않고 알린다.

## §7 절차

### 7-1. 순서

시작 조건: 두 창이 이 요청서를 수용하고, 1저자가 승인하고, 그 승인을 원장에 적은 뒤.

| 단계 | 하는 일 | 무엇의 확인인가 | 시간 상한 |
|---|---|---|---|
| M0 준비 | 단계 실행기와 기록 확인 도구를 만들어 시스템 파이썬으로 자가 시험 (§7-2) 을 통과시키고 커밋한다. 그 실행기로 matplotlib 글꼴 캐시를 새 폴더에 한 번 만든다 (**기록 실행 1**) | 준비 | 120 s |
| M1 시험 고정 | 새 시험 · 고친 시험 · 허용표 · 기대 이름 목록 583 · RED 기대 목록을 커밋한다. **여기서 그 바이트를 고정한다** | — | — |
| M2 수집 | 16 파일을 수집해 시험 이름마다의 허용표를 만든다 (**2**). 수집한 이름이 기대 목록과 순서까지 같아야 한다 | 시험 준비 | 120 s |
| M3 RED | 구현 전 코드에서 여섯 파일을 돌려 기대 목록과 견준다 (**3**) | 시험이 빠진 기능을 잡는지 | 600 s |
| M4 구현 | §5 의 표대로 고치고 커밋한다. 시험 파일은 고치지 않는다 | — | — |
| M5 `emit-v2` | 후보 봉인을 만들고 (**4**) 등록 값과 견준 뒤 `W1_DIFF.json` 과 함께 커밋한다 | 새 옵션의 봉인 | 180 s |
| M6 `check-v2` | 다시 만들어 그 폴더와 바이트로 견준다 (**5**) | 새 옵션의 봉인 | 180 s |
| M7 `check NS` | 고친 스크립트의 옛 세대 경로가 옛 봉인과 같은 바이트를 내는지 본다 (**6**) | 고친 코드가 옛 세대를 보존하는지 — §208 의 `check` 인정과 무관 | 180 s |
| M8 GREEN | 깨끗한 커밋에서 16 파일을 한 번 돌린다 (**7**) | 고친 코드의 시험 | 1,800 s |
| M9 마무리 | 끝 게이트 1 회 → 결과 보고서 · 원장 · 두 창 결과 검토 준비 | 환경이 그대로인지 | — |

- **M1 에서 정하는 것:** ① 기대 이름 목록 — 수집하지 않고 시험 파일의 글자에서 만든다 (2026-12-08 의 352 + 새 168 + C5 43 + C6 20). ② RED 기대 목록 — 이름마다 단계 (준비 · 실행 · 정리) · 결과 · 예외형 · 예외가 난 자리 (계수기가 적는 마지막 프레임의 파일 · 줄 번호 · 함수). 한 줄이 여러 칸을 읽는 자리의 `KeyError` 는 pytest 출력에 적힌 칸의 이름까지. ③ 허용표와 고친 시험 다섯의 sha256. `tests/test_c4a_callcount.py` 는 §6-2 에 미리 적은 바이트여야 한다.
- **M1 에서 시험을 더할 수는 있다.** 까닭을 적고, K1 의 합 371 을 올리지 않고, 위의 수를 새 수로 다시 적는다. §6 에 적은 시험을 빼거나 · 줄이거나 · 뜻을 바꿔야 하면 멈추고 알린다.
- **M3 의 비교:** 이름마다 단계 · 결과 · 예외형 · 자리 · 칸의 이름이 기대 목록과 같아야 한다. 종류가 같아도 자리나 줄이 다르면 다른 까닭으로 떨어진 것이므로 멈춘다.

### 7-2. 모든 실행에 공통

- **범위.** 2026-12-01 정정 기록은 실행 직전 확인을 C4-A 의 실행에만 적었다. 여기서는 **2b 의 모든 실행** (위의 기록 실행 일곱과 §7-3 의 개발 실행) 으로 넓힌다.
- **실행 하나의 순서** — 단계 실행기가 매번 이 순서로 한다.
  1. 멈춤 표지가 있거나 같은 이름의 기록이 이미 있으면 거부한다.
  2. §2 의 **네 식별** (게이트 · 대조기 · `env_profile.py` · `NS` 의 MANIFEST) 의 바이트를 확인한다.
  3. 저장소 뿌리에서 고치지 않은 게이트를 새 보고서 파일로 한 번 부른다: `/usr/bin/python3.11 -I -B bms-balancing/scripts/reil_c4a_env_gate.py --out <새 파일>`
  4. **통과의 뜻:** rc 0 · 보고서의 `kind` 가 `C4A_ENV_GATE` · `ok` true · `tool_sha256` = 게이트의 고정값 · 검사가 정확히 여덟 (`pins` · `interpreter` · `deb` · `libc` · `records` · `installed` · `unlisted` · `seal`) 이고 저마다 `ok` true · `n_problems` 0 · `problems` 가 빈 목록 · `tool_error` 없음. 이때만 명령을 띄운다.
  5. 명령이 끝나면 남은 자손 프로세스를 확인하고 끝 기록을 쓴다.
- **통과가 아닐 때** — §208 의 문안대로 나눈다. rc 2 는 보고서가 없는 것이 보통이므로 먼저 가른다. 셋 모두 멈춤 표지를 남기고, 표지가 있으면 그 뒤의 어떤 실행도 (기록 · 개발) 시작하지 않는다.

  | 경우 | 처리 |
  |---|---|
  | 네 식별 가운데 하나라도 다르거나 없음 · 보고서에 `TOOL_ERROR` 밖의 문제가 하나라도 있음 (rc 1 이든 3 이든) | **무효** — 결속과 `check` 인정이 함께 끝난다. 다시 설치하거나 고치지 않는다. 새 C4-ENV 승인이 필요하다 |
  | 문제가 모두 `TOOL_ERROR` · 게이트 자신의 예외 · 시간 초과 · 신호 종료 · 보고서가 없거나 꼴이 다름 | **보류** — 까닭을 보고하고 1저자가 정할 때까지 결속을 쓰지 않는다 |
  | rc 2 (사용법 · 보고서 파일이 이미 있음) | 무효가 아니다. 그 실행을 멈추고 알린다 |

- **두 가지를 나눠 적는다.** 게이트는 **옛 기준** (고치지 않은 게이트와 `NS`) 의 환경 확인이다. 고친 옵션 코드가 맞다는 근거는 M5 – M8 이고, 게이트 통과를 그 근거로 쓰지 않는다.
- **단계 실행기와 기록 확인 도구** (`evidence/reil_opts2_impl_20261223/tools/` 의 `run_stage.py` · `check_records.py` · 표준 라이브러리만): 명령 · 환경 · 시간 상한은 파일 안에 고정한다. M0 의 자가 시험은 가짜 게이트와 가짜 명령으로 아래를 하나씩 본다 — 게이트 rc 0 · 1 · 2 · 3 (도구 오류만 · 다른 문제가 섞임) · rc 0 인데 문제 목록이 비어 있지 않음 · 보고서 없음 · 네 식별 가운데 하나가 다름 · 멈춤 표지 · 같은 이름의 기록 · `-B` 를 더하기 전의 계수기 시험 파일이 든 실행 · 시간 상한을 넘긴 명령 · 개발 실행 21 번째 · 누적 60 분 초과 · 끝 기록이 없는 개발 폴더 · 시작 기록조차 없는 폴더 · 지우거나 건너뛴 개발 번호 · `gates/` 에만 남은 20 번째 개발 실행 · 게이트가 남은 시간을 다 쓴 실행 (명령의 시작 0) · 음수나 유한하지 않은 시간 · 이름 하나가 빠진 GREEN · 이름 중복 · 마지막 이름의 실행 단계가 빠진 GREEN · 정리 단계가 빠진 GREEN · 중단 까닭이 적힌 GREEN · 종료 값이 0 이 아닌 GREEN · RED 의 결과를 GREEN 으로 다시 쓴 것 · 개발 기록을 기록 실행으로 바꿔친 것.
- **원문을 두는 곳:** `evidence/reil_opts2_impl_20261223/` — 게이트의 보고서 원문과 종료 상태는 `gates/`, 단계의 기록은 단계 이름의 폴더, 개발 실행은 `dev/`.
- **환경 변수:** `HOME` `/root` · `PATH` `/usr/bin:/bin` · `LANG` `C.UTF-8` · `PYTHONDONTWRITEBYTECODE` `1` · pytest 단계만 `PYTHONPATH` = `R/pytest_t` · `TMPDIR` 과 `MPLCONFIGDIR` = `SP₀` 와 `R` **밖의 새 폴더** (경로를 기록). 기록 실행의 `MPLCONFIGDIR` 은 M0 에서 만든 글꼴 캐시 폴더이고, 실행 앞뒤로 그 파일들의 sha256 이 M0 에 적은 것과 같은지 본다. 파이썬 명령에는 모두 `-B` 를 붙이고, pytest 는 `-B -m pytest -p no:cacheprovider` 로 부른다. 네트워크는 쓰지 않는다. `site-packages` 와 `pytest_t` 안에는 쓰지 않는다.
- 기록 위치를 받는 시험이 있어 환경 변수를 더 준다: M8 에 `REIL_C4_FIX_EVIDENCE` (근거 폴더의 `fix_outcome/`) 와 `REIL_C4_FIX_STEP` (`opts2_green`) — 없으면 `test_reil_c4_0a_fix.py` 의 기록용 시험이 실패한다 — 와 `REIL_OPTS2_EVIDENCE` (`t2_points/`). 개발 실행에서는 `dev/` 아래의 그 번호 폴더를 준다.
- **실행마다 적는 것:** 띄우기 전에 명령 · 환경 · 시간 상한 · HEAD · 작업트리 상태 · 시작 시각. 끝난 뒤에 끝 시각 · rc · 표준 출력과 오류의 크기와 sha256 · 만들어진 파일의 목록과 sha256 · 남은 자손 프로세스 · 인덱스에 올라간 파일의 목록.
- **확인 도구** ([A]`CI-N1`): 위 값은 목록이 비었는지 · 크기와 sha256 이 맞는지를 칸으로 직접 본다. 결과 보고서의 숫자는 기록에서 읽어 넣고, 기록에 없는 값을 손으로 적지 않는다.

### 7-3. 개발 실행 (AE4 · AF3 으로 정함)

- 시험과 구현을 쓰는 동안 같은 환경에서 돌려 보는 실행이다. **판정에 쓰지 않는다.** 판정은 기록 실행 한 번씩만으로 한다.
- **상한:** 합쳐서 20 번 · 게이트를 넣은 실행 시간의 합 60 분.
- **다시 세기:** 실행마다 `dev/01/` – `dev/20/` 의 새 폴더를 쓰고, 시작하기 전에 `dev/INDEX.jsonl` 에 번호와 시각을 한 줄 먼저 적는다 (디스크까지 쓴다). 단계 실행기는 새 실행을 시작할 때마다 횟수와 걸린 시간을 기록에서 다시 센다.
  - **번호는 셋이 같아야 한다:** 색인의 번호 · `dev/` 의 폴더 · `gates/` 에 남은 개발 실행의 게이트 원문. 1 부터 빈 곳 없이 서로 같지 않으면 거부한다 (폴더를 지웠거나 · 번호를 건너뛰었거나 · 게이트만 부른 것).
  - **마감은 하나이고 게이트를 부르기 전에 정한다:** 60 분에서 그때까지의 합을 뺀 값과 그 단계의 상한 가운데 작은 쪽. 게이트도 그 시간을 쓴다. 게이트가 끝났을 때 남은 시간이 없으면 명령을 띄우지 않는다.
  - 끝 기록이 없는 폴더는 그 실행의 상한을 모두 쓴 것으로, 시작 기록조차 없으면 1,800 s 로 센다. 시간은 단조 시계로 재고, 음수이거나 유한하지 않은 값이 적혀 있으면 거부한다. 21 번째와 60 분을 넘는 시작은 거부한다.
- **나누기:** `TMPDIR` · `MPLCONFIGDIR` 도 기록 실행과 다른 폴더를 쓴다. 게이트는 똑같이 매번 부르고, 실패한 실행도 모두 남긴다. `emit-v2` 를 해 볼 때는 저장소 밖에 쓴다.
- **글꼴 캐시 (AF3):** M0 에서 만든 캐시를 번호 폴더로 복사해 쓰고, 복사한 파일의 sha256 을 적는다. 한 방향이다 — 개발 실행의 캐시를 되돌려 쓰지 않는다. 캐시가 비어 있으면 가짜 util 을 부르는 시험이 글꼴 목록을 만들려고 새 프로세스를 띄우고, 계수기가 그것을 막는다 (원장 §153 – §154).
- **격리 자식이 든 시험 (AF3):** `tests/test_c4a_callcount.py` 는 `-B` 를 더한 열 줄 (AE3) 과 새 허용표를 갖춘 뒤에만 개발 실행에 넣는다. 단계 실행기는 이 파일이 든 명령을 띄우기 전에 그 sha256 이 §6-2 에 적은 값과 같은지 보고, 다르면 거부한다 (기록 실행도 같다).
- **때는 둘이다.** M0 과 M1 사이에는 옛 코드에서 시험을 돌려 보고, M4 동안에는 구현을 돌려 본다. M1 뒤에는 시험 · 허용표 · 기대 목록을 고치지 않는다. 고쳐야 하면 멈추고 알린다.
- **판정기만 따로 돌려 보기 (이 판에서 새로 더한 것):** M4 동안 판정기 v4 의 확인 함수를 시스템 파이썬 (`/usr/bin/python3.11 -I -B`) 으로 근거 폴더의 합성 기록과 칸 표에 돌려 볼 수 있다. 재구축한 환경을 쓰지 않으므로 게이트를 부르지 않고 개발 실행의 수에 넣지 않는다. 판정에 쓰지 않고, 몇 번 했는지를 결과 보고서에 적는다.

### 7-4. 멈춤

- 기록 실행은 일곱이고 단계마다 **한 번**이다. 재시도하지 않는다.
- 아래 가운데 하나라도 나오면 그 자리에서 멈추고 1저자에게 알린다: 게이트가 통과가 아님 (§7-2) · 수집한 이름이나 시험 결과가 기대와 다름 · 등록 값과 다른 봉인 바이트 · 설명 안 된 차이 · 호출 상한이나 시간 상한을 넘음 · 남은 자손 프로세스 · §5 에 적은 범위 밖을 고쳐야 함 · 허용 오차가 필요해 보임.
- 게이트가 환경의 차이를 알리면 §208 의 규칙이 앞선다.

## §8 통과 조건

1. 기록 실행 일곱마다 직전 게이트가 §7-2 의 뜻으로 통과한 원문이 있고, 끝 게이트도 같다.
2. M2 에서 수집한 이름 583 이 M1 의 기대 목록과 순서까지 같다.
3. RED 의 결과가 기대 목록과 이름마다 같다 (단계 · 결과 · 예외형 · 난 자리와 줄 · 칸의 이름).
4. 후보 봉인의 sha256 이 등록 값과 같고, 나머지 아홉 파일이 `NS` 와 같다. 차이표에 설명 안 된 차이가 0 이다.
5. `check-v2` 와 옛 세대 `check NS` 가 모두 `check OK` · rc 0 이다.
6. GREEN 이 **전체를 끝까지** 돌았다. 계수기의 기록에서 칸으로 본다: `items` = M2 의 583 (순서까지 · 중복 0) · `results` 의 이름이 `items` 와 빠짐없이 같음 (차례는 보지 않는다 — 파일에는 이름순으로 적힌다) · **이름마다 준비 · 실행 · 정리 셋이 모두 있고 모두 `passed`** · 단계 이름 `GREEN` · `not_run` 0 · `problems` 0 · `stopped` 가 `null` · 적힌 `exitstatus` 와 실제 종료 값이 모두 0. 건너뜀은 수집 때의 허용된 하나 (`test_reil_c4e1_runner.py` 모듈) 뿐이고, 호출 상한을 넘은 것이 0 이다. M3 이나 개발 실행의 결과를 대신 쓰지 않는다.
7. T2 의 368 점에서 시험이 따로 본 첫 인자 · `x_first` · `x_base` · 참조 계산이 모두 정확히 같고, 점 기록의 수가 368 이다. 계수기에 적힌 실제 `minimize` 호출 수도 이름마다 64 · 64 · 64 · 64 · 56 · 56 이다.
8. §4-9 의 파일과 §5 에 적은 범위 밖의 파일의 바이트가 그대로다. 시험 파일의 바이트가 M1 때와 같다.
9. 개발 실행이 20 번 이하 · 합 60 분 이하이고 (§7-3 대로 다시 센 값 · 게이트 원문과 번호가 맞음), 그 기록이 판정에 쓰이지 않았다. 모든 실행의 남은 자손 프로세스가 0 이고, 원문의 크기와 sha256 이 기록과 맞는다.

## §9 밝힐 것

1. **E1 launcher 는 이 뒤로 이 브랜치의 끝 코드에서 돌지 않는다.** `scripts/reil_c4e1_launch.py:93–94` 가 고치기 전 프로필 스크립트의 sha256 을 고정해 두었기 때문이다. E1 은 끝났고 (원장 §122), 재현은 그 커밋에서 한다. 봉인 · 재구축 실행기 (`reil_c4_env_reseal_run.py` · `reil_c4_env_rebuild_run.py`) 도 옛 스크립트의 sha256 을 고정해 같은 처지다. 환경이 무효가 되면 재구축 실행기도 새로 승인받아 고쳐야 한다.
2. **건조 실행 (`h.dryrun` · `hb.dryrun_b`) 은 C4-B 구현 요청까지 쓰지 못한다.** 배열 기록 `ARRAYS.json` 이 적은 옛 봉인 (`reil_c6_rebuild_20261013` · `4f120948…`) 은 옵션이 달라 거부되고, 새 봉인은 그 기록과 달라 거부된다. 가짜 식별을 쓰는 시험은 영향이 없다.
3. **작업자가 돌려주지 못하고 끊긴 행의 시작점은 남지 않는다.** 시간 · 비용 · 자원 때문의 중지, 다른 작업의 구조 오류, 작업자의 비정상 종료가 그렇다. 감시 모듈은 그 행의 부분 기록을 받지 못한다. 그 행은 '돌려받지 못함' 으로 세고, 그 unit 은 미완이라 인계되지 않는다 (`AD5`). 스스로 구조 중지한 작업의 부분 기록은 여기에 들지 않는다 — 그것은 돌아오고, 두 검사가 모두 본다.
4. **정확한 경계에 놓은 시작점 16 은 모두 '안 옮김' 이다.** 다만 두 가지가 서로 다른 점에서 일어난다. 정규화 값이 ±1 에서 반올림만큼 벗어났다가 ±1 로 바뀌는 점이 넷 (A0 첫 좌표의 0.6 과 1.1 · 넓은 상자 첫째와 둘째 좌표의 0.3) 이고, 되돌린 원 단위 값이 준 값과 달라지는 점도 넷이다 — 1 ULP 셋 (0.6 → 0.6000000000000001 · 0.3 → 0.30000000000000004 둘) 과 5 ULP 하나 (A0 셋째 좌표의 0.005 → 0.0050000000000000044). COBYQA 의 되돌림 계산이 그렇고, `x_base` 는 이 값까지 맞춘다.
5. 판정기 v4 는 v1 의 기록에 쓰지 않는다. v1 기록에는 새 칸이 없어 거짓이 된다. v1 의 판정과 인계는 그대로다.
6. **더 엄격해지는 자리 다섯.** ① 시작점을 적기 전에 난 구조 중지 (예: 작업의 설정 오류) 는 부분 기록에 예측 칸이 없어 실행 전체가 유효하지 않게 된다. ② wave 가 있는데 완료 행도 돌려받은 부분 기록도 하나도 없는 실행 (남은 시간이 모자라 첫 wave 를 시작하지 않은 것 포함) 과 ③ 인계할 unit 의 128 행이 모두 평가 전에 끝난 실행을 판정기가 유효하지 않다고 본다. ④ 자료 관문의 결과가 2026-12-08 실행과 다르면 판정기가 거부한다 — 입력이 같으므로 달라졌다면 원인을 먼저 봐야 한다. 이 판정기는 그 고정된 입력에만 쓴다. ⑤ 기록 안의 셈 · 표지 · 분모 · 인계 목록 · 비용 규칙의 `maxfev` 가 서로 맞지 않아도 거부한다. 맞아야 할 꼴은 소스와 2026-12-08 기록에서 가져왔다.
   첫 wave 에서 평가 전에 멈췄지만 부분 기록을 돌려받은 실행은 여기에 들지 않는다. 유효이고 인계가 0 이다 (AF2).
7. **판정기가 못 잡는 것 넷.** ① 구현이 `fun` 의 첫 인자 대신 예측을 베껴 적은 것 — 기록만 보면 정상과 같다. T2 와 버퍼 시험의 몫이다. ② 실제로 평가했는데 평가 수 0 · `solver_error` · 까닭까지 앞뒤가 맞게 바꿔 미관측으로 꾸민 행. ③ 기록 전체를 앞뒤가 맞게 다시 만든 것 — 예를 들어 마지막 감시 줄에 없던 전역 중지를 적고 그 뒤의 ρ 를 미실행으로 옮긴 기록 (§3-3). 숨긴 unit 은 인계되지 않는다. ④ 보지 않는 칸 662 의 변경 (§3-4) — 실험 값이 대표다. 판정기는 목적함수를 다시 계산하지 않는다.
   판정기는 실수와 부분적인 변조를 잡는 것이지, 모든 파일을 고쳐 쓸 수 있는 사람을 막는 것이 아니다. 끝 기록이 해시를 적는 파일은 열이고 `SUPERVISOR_A.jsonl` 과 `END_RECORD.json` 은 거기 없다. 앞의 것은 내용을 계획 · 행과 견주고 (시각과 표본은 보지 않는다), 둘의 sha256 은 지금처럼 판정기가 자기 보고서에 적는다.
8. 이 요청은 0.1 이 더 나은 값인지 시험하지 않는다. 그 결정은 §182 에서 끝났고, 여기서는 정한 값이 그대로 전달되고 기록되는지만 본다.
9. Phase B 행의 시작점을 판정기 쪽에서 다시 계산하는 일은 C4-B 구현 요청에서 정한다. 이번에는 행의 칸과 예측 함수만 공통으로 쓴다.
10. W2 의 옛 세대 보존을 이렇게 읽었다: 옛 상수 · 옛 봉인 · C5 와 C4-E 의 경로는 그대로 두고, C4-A 실행기와 launcher 는 새 세대만 가리킨다. 두 세대를 고르는 스위치를 두면 잘못 고를 자리가 생긴다.
11. 옵션 v2 문서 T5 는 정상 기록까지 한 줄에 적고 "각각 거부" 로 끝난다. 이렇게 읽었다: 바르게 적힌 경우는 받아들이고 나머지를 거부한다. 무호출은 '미관측' 으로 적히고 일치로 세지 않는다.
12. 호출 계수기는 시작할 때 정해 둔 모듈에서만 `minimize` 의 별칭을 찾는다 (`tests/c4a_callcount.py:84`). C5 · C6 시험 모듈은 그 목록에 없다. 두 모듈이 부르는 `minimize` 는 원래 이름을 거치므로 세어지지만, 별칭 검사의 보호는 받지 않는다.
13. **확인을 하나씩 빼 보는 계산은 모형에서만 했다** (§3-4). 확인 141 가운데 136 은 빼면 등록한 기대값과 달라진다. 나머지 5 (`options_file` 둘 · `npy_files` 셋) 는 고정 바이트에 묶여 있어, 빼도 다른 확인이 같은 것을 본다. 만든 판정기의 코드를 일부러 망가뜨려 보는 일은 하지 않는다 — 같은 기록과 같은 기대값을 판정기에 그대로 넣는 시험이 그 몫을 한다.
14. **재구축한 환경은 지금 컨테이너 안에만 있다.** 2b 를 끝내기 전에 컨테이너가 바뀌면 환경이 사라지고, 게이트가 그것을 알린다. 그때는 §208 대로 결속이 무효가 되고 새 C4-ENV 승인이 필요하다.
15. **칸 표가 다루지 않는 것.** 표는 2026-12-08 기록에 있던 칸과 이번에 더하는 칸만 다룬다. 그 실행에서 나오지 않은 칸 (예: 감시가 예외로 끝난 줄의 오류 글) 은 없다. 칸마다 처음 자리와 마지막 자리만 바꿨고, 여러 칸을 함께 바꾼 기록은 거부 경우 89 와 무작위 변조 35 종류 (§3-4) 에 있는 것만 보았다. 모형은 읽어 둔 기록에서 시작하므로, 파일을 읽는 단계 (없는 파일 · 깨진 JSON) 는 폴더 시험이 본다.
16. **모형과 판정기 v4 는 같은 사람이 쓴다.** 규칙을 잘못 읽었으면 둘이 같이 틀릴 수 있다. 그래서 시작점의 값은 T2 와 시험의 참조 계산이, 계획은 `test_f8` 이 따로 만든 계획이, 정상 기록의 꼴은 실행기가 만든 폴더 (`test_t05_judge_accepts_normal_folders`) 가 따로 본다. 규칙 자체가 맞는지는 이 검토의 몫이다.

## §10 하지 않는 것

자료 복원 · REIL 원자료 · `util_LFP.py` 원본 읽기 · 설치 · 재구축 · 환경의 수리 · 정리 · 환경 게이트의 수정 · C4-ENV 최종 봉인 · 소스 목록 봉인 · Phase A v2 실행 · C4-A v1 의 재판정 · C4-B · C5 재실행 · 네트워크 조회 · COMSOL (1저자가 다시 쓸 수 있다고 알릴 때까지 보류).

## §11 닫힘 대조표

**(가) v2 회신의 지적** — 원장 §215 의 표 18 줄.

| 표 | 지적 | 이 판에서 닫은 자리 |
|---|---|---|
| 1 | 판정 엇갈림 | AF1 — 이 문서 |
| 2 | 설계의 뼈대 (둘 다 맞음) | 그대로 (§4-1 – §4-4 · §4-6 · AE3 의 바이트) |
| 3 | [C]`CJ-B2` · [A]`CK-IF2` ③ 부분 기록 속의 신원과 평가 수 | §4-5 의 P3 넷 · §4-7 의 7 · P3 의 경우 14 · 바로 부르는 경우 (시작점 7) |
| 4 | [C]`CJ-B3` · [A]`CK-IF1` 함께 바꿔야 할 파일 | §6-1 의 두 표 (41 경우) · 번호와 확인 이름을 함께 단언 |
| 5 | [C]`CJ-B8` · [A]`CK-N3` GREEN 의 완전성 · 개발 실행 | §8 의 6 · 9 · §7-2 의 '통과의 뜻' 과 자가 시험 · §7-3 의 다시 세기 |
| 6 | [C]`CK-B1` 평가 전에 멈춘 정상 중지 | AF2 — §4-7 의 8 · `first_wave_stop_no_call` · §9 의 6 |
| 7 | [C]`CK-B2` 돈 ρ 의 앞 조건과 분모 | §4-7 의 2 (`rho_run_without_precondition` · `rho_denominators` · `rho_value`) |
| 8 | [C]`CK-B3` · [A]`CK-IF2` ② 부른 줄의 표지 | §4-7 의 4 (`called_line` · `uncalled_line` · `call_counts`) · 2 의 `stop` |
| 9 | [C]`CK-B4` 줄이지 않은 계획 | `test_f8` |
| 10 | [C]`CK-B5` · [A]`CK-N1` (b) 비용 규칙의 `maxfev` | §4-7 의 옵션 3 · `rule_maxfev` · 칸 표 |
| 11 | [C]`CK-B6` 구현 요청서의 거부 | `test_f6` |
| 12 | [C]`CK-IF1` 급종료 시험의 시작 기록 | AF3 — §6-2 |
| 13 | [C]`CJ-IF2` · [A]`CK-N2` RED 를 가르기 | §7-1 의 M1 ② 와 M3 의 비교 · §6-1 의 '가짜로 바꾼 함수 안에서는 단언하지 않는다' · 세대를 받는 시험 · `bool_in_x_base` 와 `bool_in_x_first` |
| 14 | [C]`CK-IF2` 글꼴 캐시 · `-B` 의 순서 | AF3 — §7-3 |
| 15 | [A]`CK-IF2` ① 사본을 견주는 방법 | §4-5 의 '정본 글자' · `partial_with_nan` · `copies_differ_in_type` |
| 16 | [A]`CK-N1` (a) · (b) wave 0 의 예외 · 오류 칸의 유무 | §4-7 의 읽기 예외 · 2 `waves_zero` · 옵션 3 `options_error` · `test_t05_judge_reads_a_run_without_waves` |
| 17 | v1 지적의 닫힘 (갈림) | [C] 가 일부만 닫혔다고 본 넷 = 이 표의 3 · 4 · 5 · 13 |
| 18 | [우리] 확인을 하나씩 빼 보기 | AF4 — §3-4 · `test_t05_judge_direct_cases` · `test_t05_judge_one_field_changes` |

**(나) v1 회신의 지적** — 원장 §211 의 표 28 줄. v2 의 표와 같고, 이 판에서 달라진 자리는 (가) 에 있다.

| 표 | 지적 | 이 판에서 닫은 자리 |
|---|---|---|
| 1 | 판정 엇갈림 | AE1 — 이 문서 |
| 2 | 설계의 뼈대 (둘 다 맞음) | 그대로 (§4-1 – §4-3) |
| 3 | [C]`CJ-IF1` · [A]`CJ-IF1` C5 급종료 | AE2 — §6-2 의 두 줄 · 줄어드는 것과 신호 수를 적음 |
| 4 | [C]`CJ-B6` · [A]`CJ-IF2` ① 평가 0 인 행 | §6-2 의 T17 줄 · §4-5 의 '세는 수' |
| 5 | [C]`CJ-B3` · [A]`CJ-IF3` 판정기의 이름 목록 | §4-7 첫 항목 · §5 · `test_f2_frame_lists_agree` |
| 6 | [C]`CJ-B1` 두 작업의 맞바꿈 | §4-7 의 3–5 · T5 `pair_swap` 등 · §3-3 의 실제 기록 대조 |
| 7 | [C]`CJ-B1` · [A]`CJ-IF3` 봉인 안쪽의 바이트 | §4-7 의 1 과 옵션 표 · `box_file` · `npy_file` · `options_file` |
| 8 | [C]`CJ-B2` · [A]`CJ-IF3` 부분 기록 | §4-5 의 P3 · §4-7 의 7 · T5 의 부분 기록 경우 |
| 9 | [C]`CJ-B6` · [A]`CJ-IF3` 평가 0 의 갈래 · 나눠 세기 | §4-5 의 표와 '세는 수' · §4-7 의 6 · 8 |
| 10 | [C]`CJ-B3` 행의 순서 | §4-7 의 5 · `complete` (뒤 wave 가 있는 정상 폴더) · `row_order_in_unit` |
| 11 | [C]`CJ-B3` 정상 기준 · 중앙 | §6-1 '바탕 폴더' · 항목 17 을 이름으로 단언 · 거부는 걸린 번호와 이름까지 단언 · 중앙은 따로 |
| 12 | [A]`CJ-IF3` 옵션 항목이 견줄 칸 | §4-7 의 옵션 표 · `one_value_everywhere` 등 15 경우 |
| 13 | [C]`CJ-B4` · [A]`CJ-IF4` 첫 호출의 기록 | §4-4 의 코드 · T2 의 네 시험 |
| 14 | [C]`CJ-B4` 문턱과 고정 폭 | T3 의 두 시험 (기대값은 §3-3) |
| 15 | [C]`CJ-B5` 합성 호출의 옵션 | §4-1 · `test_t06_the_synthetic_call_uses_the_generation` |
| 16 | [C]`CJ-B5` 건조 진입점 · `DRY_OPTIONS` | §4-6 · T6 의 두 시험 |
| 17 | [C]`CJ-IF2` RED 의 예외형과 자리 | §7-1 의 M1 ② 와 M3 의 비교 · T7 의 출처 고정 |
| 18 | [A]`CJ-IF4` 끝의 옵션 다시 읽기 | §4-5 '끝의 다시 읽기' · §5 · `test_f7_options_read_again_at_the_end` |
| 19 | [A]`CJ-IF4` 옵션 메타 · 식별의 거부 조건 | §4-5 의 네 조건 · §4-6 · T6 의 두 시험 |
| 20 | [A]`CJ-IF4` `_run_local` 의 순서 | §4-4 의 코드 · 감싸기는 시험으로 고정 |
| 21 | [A]`CJ-IF4` · `CJ-IF2` ② ③ 형 검사 등 | §4-5 '형' · §6-2 의 `_done` · `test_b0_1` · T5 는 `x_first` · `x_base` 를 바꾼다 |
| 22 | [C]`CJ-B7` 격리 자식의 `-B` | AE3 — §6-2 · §6-3 의 허용표 |
| 23 | [C]`CJ-B7` · [A]`CJ-N1` 게이트의 앞뒤 | §7-2 의 순서와 분류 표 |
| 24 | [C]`CJ-B8` GREEN 의 완전성 | §7-1 의 M1 ① · M2 · §8 의 2 · 6 · 7 |
| 25 | [C]`CJ-B8` · [A]`CJ-N1` 개발 실행 | AE4 — §7-3 · §8 의 9 |
| 26 | [C]`CJ-N1` 1 ULP | §9 의 4 · T8 |
| 27 | [A]`CJ-N3` 반경의 전제 · 이웃 값 | §4-3 의 두 항목 |
| 28 | [A]`CJ-N2` · `CJ-N4` 계수기 별칭 등 | §9 의 12 · §4-5 의 `opts_path` · §12 의 `AD2` |

**(다) 옵션 v2 문서와 앞 기록에서 넘어온 것**

| 닫을 것 | 닫힘 조건 | 이 요청서의 자리 |
|---|---|---|
| [C]`CO-IF1` | 정정 문안 · 충돌 · 임계값 · 고정 변수 분기 · 차원별 기대 | §4-3 · §6-1 T3 · T4 · T7 · T8 |
| [C]`CO-IF2` · [A]`CO-IF2` | 진입 즉시 복사 · 무호출 · 독립 재계산 · 정규화 공간 · 허용 오차 · 이중 확인 | §4-3 – §4-5 · §4-7 · T2 · T5 · T7 · T8 |
| [C]`CO-IF3` · [A]`CO-IF1` | 결속표 · 두 대조 · 옵션 직접 대조 · 두 단 차이표 · 시험 순서 | §4-1 · §4-2 · §4-6 · §5 · T6 · §7 |
| [C]`CI-N3` (결과 정정 기록 §5) | 직전 확인을 2b 로 넓힘 · 옛 기준 확인과 고친 코드 시험의 구분 · 원문 폴더 · 게이트 갱신은 뒤로 | §7-2 · §5 의 둘째 항목 |
| [A]`CI-N1` | 확인 도구가 칸을 직접 봄 · 손으로 적은 값 0 | §7-2 |
| [A]`CO-IF3` | 폴백 없음 · v1 `STORE_A` 거부 · v2 폴더 분리 | 일부만 (§4-5 의 `load_store_a`) — 나머지는 Phase A v2 실행 요청과 C4-B 구현 요청 |

## §12 1저자가 확정할 것

`AD4` (개발 실행) 는 AE4 로 정했다. 나머지 넷은 두 창이 v1 과 v2 에서 모두 지지했고, 단서를 붙여 권고로 적는다 (v2 와 같은 글). 구현 승인 때 함께 확정한다.

| # | 정할 것 | 권고와 까닭 | 붙는 단서 | 다른 길 |
|---|---|---|---|---|
| `AD1` | 후보 봉인 폴더를 언제 저장소에 만드나 | **2b 에서 만든다.** 바이트를 미리 등록해 두었고, 시험을 통과한 코드의 상수를 순서 3 에서 다시 고치지 않아도 된다 | **후보로만.** 순서 3 의 새 `check` · 새 게이트 · 소스 봉인 전에는 Phase A v2 에 쓰지 않는다 | 2b 에서는 저장소 밖에만 만들고 순서 3 에서 폴더를 만든다 |
| `AD2` | 보존된 util 사본을 합성 곡선으로 부르는 기존 시험 | **돌린다.** 합성 곡선만 쓰고 (원자료 0), 빼면 고친 공통 함수의 회귀를 덜 본다 | §6-3 에 적은 그 사본 하나 (32,909 B · `bdf78273…`) 와 합성 입력에만. 구현 승인 글에 이 항목을 따로 적는다. 파일 목록은 §6-3 이고 새로 더해지는 것은 `tests/test_reil_c5_pilot.py:478` 의 시험 하나다 | 그 시험을 빼고 돌린다 |
| `AD3` | 정확히 경계에 놓인 시작점의 '옮김' 표시 | **'안 옮김' 으로 적는다** (§4-3). 옵션 v2 문서의 T8 과 맞고 새 허용 오차가 필요 없다 | 원 단위 값이 정확히 경계값일 때만. 바로 옆 값에는 쓰지 않는다 | 정규화 값의 글자 그대로 비교 — 경계점 16 가운데 넷이 '옮김' 이 된다 |
| `AD5` | 끊긴 실행의 시작점 | **남기지 않는다.** 감시 모듈을 고치지 않는다. 그 unit 은 어차피 인계되지 않는다 | 강제로 끊겨 **실제로 돌려받지 못한** 행에만. 돌려받은 부분 기록은 평가 수 0 이라도 확인한다 | 감시 모듈을 고쳐 남긴다 (시험 범위가 커진다) |

## §13 두 창에 묻는 것

좁은 재검토다. v2 에서 바뀐 자리와 `CJ-` · `CK-` 의 닫힘만 본다. 이미 정한 것 (0.1 · 사전 등록 값 · 재결속 · AE1–AE4 · AF1–AF4) 은 다시 묻지 않는다.

1. §11 (가) 의 18 줄 가운데 이 판에서 닫히지 않은 것이 있는가 — 특히 답이 갈렸던 다섯 줄 (표 5 · 6 · 7 · 12 · 17).
2. §4-7 의 규칙이 **정상 실행을 거부할 자리**가 남았는가. §6-1 의 정상 기록 17 에 없는 꼴을 실행기가 낼 수 있으면 그 꼴을 적어 달라.
3. 칸 표 (§3-4) 에서 '보지 않는다' 의 까닭이 틀렸거나, 봐야 하는데 보지 않는 칸이 있는가. §9 의 7 에 적은 것은 뺀다.
4. §4-5 의 P3 넷과 §4-7 의 7 이 감시 모듈 (`reil_c4_monitor.py`) 이 실제로 돌려주는 꼴과 맞는가.
5. §6-1 의 두 표대로 바꿨을 때 '그 항목만 거짓' 이 되는가. 함께 바꾸는 파일에 빠진 것이 있는가.
6. AF3 의 셋 (§6-2 · §7-3) 과 §7-2 · §7-3 · §8 의 6 에 빠져나갈 자리가 남았는가.
7. 이 판의 고친 글이 새로 만든 문제가 있는가.
