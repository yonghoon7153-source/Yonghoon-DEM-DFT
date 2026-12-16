# W1H-V06-RECHECK-1216 두 창 처분표 — Codex HOLD (P1 1) · agy GO (P1 0) (2026-12-16)

- 요청서 = `docs/reviews/rebuttal_w1h_v06_recheck_request_20261216.md` · 리뷰 핀 = `3dcd5d45f` (가지 `claude/stoic-knuth-NObVQ-backup`) · 대상 = 수영 3D Wave 1H 도구 v0.6 (`scripts/suyoung_3d_wave1h.py` · 시험 먼저 `a748e9e70` · 도구 `cefa148dd` · 등록 §8-A A-9 `9c0b7bf48`).
- 판정문: Codex `docs/reviews/codex_review_w1h_v06_recheck_20261216.md` (증거 `docs/reviews/codex_w1h_v06_recheck_evidence_20261216/`) · agy `docs/reviews/agy_review_w1h_v06_recheck_20261216.md` (증거 `docs/reviews/agy_w1h_v06_recheck_evidence_20261216/` · Antigravity 표지 · Codex verified 아님).
- ⚠ 이 파일의 첫 판 (`9169e3ff7`) 은 agy 판정이 오지 않는 것으로 보고 한 창 처분표로 썼다 (1저자 12-16 *"agy 토큰이 없어서 다음부터는 codex만 반박할거야"*) — 그 뒤 agy 판정이 와서 두 창 처분표로 고쳤다 (원장 메모도 같은 커밋에서 바로잡음).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · 14c 결과 = 열지 않음 (§8-A).
- 쓴 사람 = 본 세션.

## 0. 반입 · 재현

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | HOLD (지난 7 = 닫힘 3 · 부분 4 · 새 P1 1 · P2 2 · P3 1) | `fd73965bc185…` (34 멤버) | 33/33 | `714174f343d8…` = 쪽지 | `922a74e4a` | 29/29 같음 |
| agy | GO (지난 agy 2 + 전 회차 잔여 1 = 닫힘 3 · 새 P1 0 · P2 2 · P3 1) | `dcbb42e26893…` (8 멤버) | 7/7 | `131660477bd5…` = 쪽지 | `2da18d927` | 3/3 같음 |

- 바탕 = `498197712` (리뷰 핀 `3dcd5d45f` 의 자손 · 그 사이 커밋 = ep04 영상 기록 · 반박 편성 기록 — Wave 1H 도구 · 시험 · 등록 무변경) · `git am --3way` 두 번 모두 충돌 없음.
- 우리 트리 재현 (이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · 판정문 명령록의 환경 변수 그대로 · `PYTHONUNBUFFERED` · `W1H_HEAVY` 뺌):
  - Codex `api.py` = rc 0 · 23 줄 가운데 21 줄 같음 · 다른 2 줄 = 1 행 판본 줄 (Python · NumPy 판) · 11 행 `status-array` 의 추적 목록에 도구 2774 행이 한 번 더 (3.11 은 내포식이 따로 틀을 만든다 · 3.12 는 그 틀을 없앰 = 환경 차 · 오류 종류 · 자리 같음). **P1 재현** = `named-neg` (KE `Reading("-1e-400")`) GO/GO · `named-round` GO/GO · `printed-4.5900000000000001` GO/GO ↔ `decimal-4.5900000000000001` TECH.
  - Codex `cli.py` · `audit.py` = rc 0 · 각 출력과 **바이트 같음** (H6-P202 의 rc 120 / 2 포함).
  - agy `verify_w1h_v06_recheck.py` = rc 0 · stderr 0 · 30 줄 출력이 `verify_w1h_v06_recheck_output.txt` 와 **바이트 같음**.
  - 그 밖의 명령록 (빠른 · 무거운 시험 · 동결 1G · `--check-w1h` · 지난 회차 증거) 은 v0.6 반입 때 본 가지에서 돌린 결과 (빠른 시험 70 OK · 2 skip · `CHECK_W1H_OK`) 와 두 창 보고 (Codex 3.12.3 = 70/70 · 1G 20/20 · agy 실제 Python 3.14.10 · NumPy 2.5.4 = 빠른 70 OK (2 skip) · 무거운 70 OK · 1G 20/20) 가 맞아 다시 돌리지 않았다.

## 1. 지난 회차 항목

| 원장 | 지적 | Codex | agy | 처분 |
|---|---|---|---|---|
| `W1HIC-P101` | H5-P101 · JSON 정수 ↔ 소수 · 지수 표기 기준 | **닫힘** (두 세쌍 · 10^23 · 2^53+1 · 독립 대조 16,191 건 불일치 0) | (판정 밖 · Q1 닫힘) | verified |
| `W1HIC-P201` | H5-P201 · `--out marker/` · `marker/.` | **닫힘** (24 건 rc 2 · 변경 파일 없음) | (판정 밖) | verified |
| `W1HIC-P301` | H5-P301 · "동결 호출 0 회" 설명 | **닫힘** (A-9 · s101 / s202 호출 구별) | (Q4 받아들임) | verified |
| `W1HIC-P102` | H5-P102 · API longdouble · 0 차원 배열 | **부분** (원 반례 TECH · 숫자 흉내 튜플 하위 형 남음) | (Q2 닫힘 · 튜플 하위 형은 보지 않음) | 재개방 → 새 `W1HJC-P101` |
| `W1HIC-P202` | H5-P202 · 도움말 파이프 rc 120 | **부분** (stdout 쪽 닫힘 · 사용법 오류의 stderr 남음) | (같은 잔여 = W1HV06-P2-01) | 재개방 → `W1HJC-P202` · `W1HJA-P201` |
| `W1HHC-P101` | H4-P101 · 기계 관문 원문 → float | **부분** (JSON 원문 · 정수 · 확장형 닫힘 · API 경계 남음) | — | 재개방 → `W1HJC-P101` |
| `W1HHC-P201` | H4-P201 · 이름 없는 출력 · 파이프 | **부분** (출력명 · stdout 닫힘 · stderr 남음) | — | 재개방 → `W1HJC-P202` |
| `W1HIA-P201` | W1HV05-P2-01 (agy) · 3.14 형식기 색 | (test_52 · 58 · 65 통과 · 실제 3.14 [미확인]) | **닫힘** (실제 3.14.10 test_52 · 58 · 65 · `FORCE_COLOR=1` 무색) | claimed_fixed 유지 (agy 닫힘 · Codex verified 아님) |
| `W1HIA-P301` | W1HV05-P3-01 (agy) · `--help` 닫힌 stdout rc 120 | (stdout 쪽 닫힘) | **닫힘** (깨진 stdout 12/12 rc 2) | claimed_fixed 유지 (agy 닫힘) |
| `W1HHA-P203` | W1HV04-P2-03 (agy) · 3.14 test_52 | — | **잔여 닫힘** | claimed_fixed 유지 (agy 닫힘) |

## 2. 새 항목 — 두 창 대조

| 원장 | 등급 | 창 · 번호 | 요지 | 같은 뿌리 | 처분 |
|---|---|---|---|---|---|
| `W1HJC-P101` | P1 | Codex H6-P101 | 숫자 칸의 튜플 하위 형 (NamedTuple + `__float__`) 을 컨테이너로 검사한 뒤 숫자로 씀 — API 에서 음수 KE 가 GO/GO · 수송 동률이 뒤집힘. 공식 CLI (JSON) 의 대응 반례는 모두 rc 2 | (agy 는 이 입력을 보지 않음) | **받아들임** — v0.7 FIX-1 |
| `W1HJC-P201` | P2 | Codex H6-P201 | 거부한 형을 다시 읽어 예외 (float 하위 형 호출 · object 배열 넘침 · status · pack_sha256 문자열 배열) | = `W1HJA-P301` | 받아들임 — FIX-2 |
| `W1HJA-P301` | P3 | agy W1HV06-P3-01 | API `status = np.array([1, 2])` → 완료 분류에서 잡히지 않은 ValueError | = `W1HJC-P201` (Codex 는 P2) | 받아들임 — FIX-2 (등급은 높은 쪽 P2 로 다룸) |
| `W1HJC-P202` | P2 | Codex H6-P202 | 사용법 오류에서 stderr 만 끊기면 rc 120 (버퍼) / 2 (비버퍼) | = `W1HJA-P201` | 받아들임 — FIX-3 |
| `W1HJA-P201` | P2 | agy W1HV06-P2-01 | 같은 증상 (버퍼 · 비버퍼 모두 6/6 rc 120 으로 보고 — Codex 는 비버퍼 rc 2) | = `W1HJC-P202` | 받아들임 — FIX-3 (두 창 rc 차이는 실행 환경 차로 보고 FIX-3 시험에서 두 꼴 모두 rc 2 를 단언) |
| `W1HJA-P202` | P2 | agy W1HV06-P2-02 | 표준 스트림이 아예 닫힌 경우 (`1>&-` → `sys.stdout is None` 에서 도움말이 stderr 로 · rc 0 / `2>&-` → 사용법 글과 JSON 이 stdout 에 섞여 `json.loads` 불가) | (Codex 는 보지 않음) | 받아들임 — 새 FIX-5 |
| `W1HJC-P301` | P3 | Codex H6-P301 | 요청서 §3 "scripts/ 변경 = 도구 · 시험뿐" 이 넓음 (같은 범위에 코팅 파일 추가 셋) | agy 도 같은 관찰 (주석 · 지적 아님) | 받아들임 — 문장 좁힘 (FIX-4) |

- **처분 = HOLD** — Codex 의 P1 이 우리 트리에서 재현된다. agy 의 GO 는 그 입력 (숫자 칸의 튜플 하위 형) 을 보지 않은 범위의 판정이다.
- Codex Q2 의 덧말 (`np.str_` = 문자열 하위 형이라 여분 글 칸에서 통과 · 공개 결과에 시험 표식 없음) = 숫자 칸에서 FIX-1 이 막으면 A-9 보장이 선다 · A-9 의 "다른 NumPy 스칼라" 표현은 v0.7 개정 줄에서 "숫자 칸의 NumPy 스칼라" 로 좁힌다.

## 3. v0.7 고침 계획 (1저자 결정 전 · 시험 먼저)

- **FIX-1 (W1HJC-P101)** — 숫자로 쓰는 자리 (기계 관문 8 칸 · 수송 행) 에서 컨테이너 순회보다 **먼저** A-9 의 정확한 숫자 형 (`Decimal` · `int` · `float` 정확히 그 형 · 그 글이 그 값인 NumPy float64 · JSON 원문 글) 인지 본다. 아니면 변환 · 비교 전에 `raw_number_type` → TECH. 보통 튜플 · 목록 등 일반 컨테이너의 기존 필수값 오류 코드는 그대로. 시험 = Codex 의 두 형 (`Reading` · `Printed`) × KE · 수송 행 + 정상 0 + 정확한 수송 동률 (4.59 / 5.10) + 지난 회차 반례 전부 (회귀).
- **FIX-2 (W1HJC-P201 · W1HJA-P301)** — 형이 거부된 칸은 추가 자릿수 검사 · 변환을 건너뛴다 · 완료 분류와 시드 교차 비교는 안전한 값에만 · 분류 입력 자체가 깨지면 그 분류도 TECH (예외로 끝나지 않음). 시험 = float 하위 형 호출 수 0 · object 배열 10**400 · 문자열 배열 status · pack_sha256 · agy 의 `np.array([1, 2])` status 가 모두 판정 객체 (TECH) 를 돌려줌.
- **FIX-3 (W1HJC-P202 · W1HJA-P201)** — 처음 실패한 스트림 (stderr 포함) 을 기억해 종료 때 다시 쓰지 않음 · 사용법 오류 세 경로 rc 2 (버퍼 · 비버퍼 모두).
- **FIX-4 (W1HJC-P301)** — 문장 = "Wave 1H 관련 변경은 도구와 시험뿐이며 잠긴 생산자와 동결 1G 는 동일하다" (다음 요청서 · 증거 README).
- **FIX-5 (W1HJA-P202)** — 표준 스트림이 `None` 인 경우: 도움말 · 사용법 · 오류 글은 열린 스트림으로만 · stdout 이 JSON 기록을 받는 경로에서는 사용법 글을 stdout 에 섞지 않음 · 둘 다 없으면 고정 rc 2. 시험 = `1>&-` · `2>&-` 에서 `--help` · `-h` · `EVAL_W1H -h` · 무인자 · 사용법 오류 세 경로.
- 바꾸지 않는 것 = A 머리의 고정 목록 그대로 (문턱 · `τ²_geom16` 정의 · 판정표 · 우선순위) · 동결 1G 의 수식 · 문턱 (Codex: 바꿀 필요 없음) · 생산자 셋.
- 확인 = 빠른 · 무거운 시험 · 동결 1G 20/20 · `--check-w1h` · 두 창 증거 (`api.py` · `cli.py` · `verify_w1h_v06_recheck.py`) 를 v0.7 로 다시 돌려 튜플 · 닫힌 스트림 행이 TECH / rc 2 로 바뀌고 나머지 행이 그대로인지 · 지난 회차 증거 (`numeric_cases` · `streams` · `binding` · `compare` · 경계 225,016) 그대로 · 등록 §8-A A-10 한 줄.

## 4. 사용자가 정할 것 — [DEM 우선 (수영) · Wave 1H]

- **Q1 v0.7 범위** — 권고: FIX-1–5 모두 (P2 · P3 는 같은 자리의 작은 고침). 틀리면: P2 를 빼도 판정은 안 바뀌지만, API 가 예외로 끝나는 경로 · 사용법 오류 rc 120 · 닫힌 스트림의 섞인 출력이 알려진 한계로 남는다.
- **Q2 CPU 재실행 시점** (A-9 "재개 = 별도 1저자 결정") — 권고: (가) v0.7 을 시험 먼저로 만든 뒤 Codex 좁은 재확인 (새 항목만) 을 보내고, **같은 때** CPU 재실행 블록도 드린다. 14c 결과는 Codex GO 뒤에만 연다 (§8-A 그대로). 대안: (나) GO 를 기다린 뒤 재실행 (지금까지 방식 · 하루 늦음) · (다) 재확인 없이 재실행. 틀리면: (가) 에서 Codex 가 CLI 경로에 닿는 새 P1 을 내면 그 재실행 산출은 채택하지 않고 고친 판으로 다시 돌린다 (v0.3–v0.5 와 같은 처리 · CPU 시간만 잃음).
