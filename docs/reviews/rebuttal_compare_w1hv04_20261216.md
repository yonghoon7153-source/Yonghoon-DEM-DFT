# W1H-V04-RECHECK-1216 두 창 대조표 — Codex HOLD (P1 1) · agy 조건부 GO (P1 0) (2026-12-16)

- 요청서 = `docs/reviews/rebuttal_w1h_v04_recheck_request_20261216.md` · 리뷰 핀 = `e61f54f08` (가지 `claude/stoic-knuth-NObVQ-backup`) · 대상 = 수영 3D Wave 1H 도구 v0.4 (`4511291f2` · 시험 먼저 `0013569cb`) · 등록 §8-A A-7 (`fce8e0ec1`) · 증거 README `docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v04_fix_evidence_20261216/README.md`.
- 판정문: Codex `docs/reviews/codex_review_w1h_v04_recheck_20261216.md` (증거 `docs/reviews/codex_w1h_v04_recheck_evidence_20261216/`) · agy `docs/reviews/agy_review_w1h_v04_recheck_20261216.md` (증거 `docs/reviews/agy_w1h_v04_recheck_evidence_20261216/` · Antigravity 표지 · Codex verified 아님).
- 표지 그대로: `DEVELOPMENT_DATA_ONLY` · `physics_result=false` · `stage3_go=false` · `three_dimensional_go=false` · 14c 결과 = 열지 않음 (§8-A).

## 0. 반입 (본 세션 · 우리 확인)

| 창 | 판정 | ZIP sha256 | 해시 목록 | stable patch-id | 반입 커밋 | 파일 바이트 |
|---|---|---|---|---|---|---|
| Codex | HOLD (P1 1 · P2 1 · P3 1) | `6e4b8cc4…` | 29/29 | `80c87b474a30…` = 쪽지 | `7f4e90fda` | 25/25 같음 |
| agy | 조건부 GO (P1 0 · P2 3 · P3 2) | `6064f8ff04a1…` | 7/7 | `8a9d275337fd…` = 쪽지 | `d28c7a06e` | 3/3 같음 |

우리 트리 재현 (이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · `python3 -I`):
- agy `verify_w1h_v04_recheck.py` = rc 0 · 출력 63 줄 가운데 62 줄 같음.  다른 1 줄 = `W1HV04_P2_03_CLOSED_STRINGIO` — Python 3.14 전용 지적이라 여기서는 `py314=False rc=2 escaped=None` (기대대로).
- Codex `boundary` · `integer_check` · `probe` · `sweep` · `audit` = 모두 rc 0 · 넷은 출력 바이트 같음 · `probe` 113 줄 가운데 1 줄 다름 = `pipe` (Codex Python 3.12.3 = 종료 단계 예외 · rc 120 / 여기 3.11 = rc 2 · 종료 단계 예외 없음) → 파이프 rc 120 은 판 의존 [우리 확인].  ⛔ 정정 12-16 (v0.5 조수 · `SELF-245`) — 원인은 Python 판이 아니라 `PYTHONUNBUFFERED` 다 (이 컨테이너가 켜 둠 · 빼면 v0.4 가 3.11 · 3.13 에서도 rc 120).  위 "판 의존" 은 틀렸다.

## 1. 지난 회차 항목 (v0.4 가 닫았다고 적은 6)

| 원장 | 지적 (창 · 등급) | Codex | agy | 처분 |
|---|---|---|---|---|
| `W1HGC-P101` | H2F-P101 (Codex · P1) — 수송 행 원문 자릿수 | 닫힘 (Q1 · `source_row` 30/30 양쪽 TECH · rc 2) | 닫힘 (G1 · 지정 행 범위) | **verified** (Codex · 범위 = 수송 행 · 기계 칸 = 새 `W1HHC-P101`) |
| `W1HFC-P101` · `W1HPC-P101` | HF-P101 · H-P101 잔여 (Codex · P1) — 요청서 §1 같은 행 | 같은 행으로 닫힘 (Q1) | (G1 과 같음) | **verified** (같은 범위) |
| `W1HGC-P201` | H2F-P201 (Codex · P2) — 쓰기 실패 traceback | 원 반례 닫힘 · 전체 쓰기 규약 부분 (새 H4-P201) | 핵심 경로 닫힘 · 잔여 (P2-02) | **verified** (범위 = 상위 경로가 일반 파일 · 상세 폴더 · 닫힌 stdout) · 잔여 = `W1HHC-P201` · `W1HHA-P202` |
| `W1HGA-P201` | W1HFX2-P2-01 (agy · P2) — API 채택 도구 해시 | (판정 밖) | 닫힘 (G3) | claimed_fixed 유지 (agy 판정 · Codex verified 아님) |
| `W1HGA-P301` | W1HFX2-P3-01 (agy · P3) — 14c 창 규칙 이름 | (판정 밖) | 닫힘 (G4 · 12c 쪽 = P3-02) | claimed_fixed 유지 |

## 2. 새 지적 — 합집합

| # | Codex | agy | 요지 | 우리 등급 · 원장 |
|---|---|---|---|---|
| A | H4-P101 (P1) | W1HV04-P2-01 (P2) | **같은 뿌리**: 수송 행 밖의 판정 입력 수가 float 로 먼저 바뀐다.  Codex = 기계 8 칸 (`ke_am_over_wext_target = -1e-324` → `-0.0` → 두 시드 `GO/GO` · 다음 단계 지시까지 바뀜 · 반대 방향 16 건).  agy = KE 포괄 하한 (`-1e-400` · CLI · API `Decimal` 모두 `GO/GO`) · `r_gb = 1e-400` · c1r_roll `rel_tau2_raw = 1e-400` · `0.00000100000000000000005` (> 1e-6 인 23 자리 일반 양수) → 원문으로는 `TECH_ERROR` 인데 `GO/GO`.  두 창 모두 정상 생산자 float64 출력에서는 나지 않는다고 봄 [추론] | **P1** (엄격한 쪽 · 손상 입력을 `FULL` 과학 판정으로 채택하고 다음 단계를 바꿈) · `W1HHC-P101` · `W1HHA-P201` |
| B | H4-P201 (P2) | W1HV04-P2-02 (P2) | 이름 없는 출력 경로 (`--out .` · `/` · 빈 인자) → rc 1 · traceback · 도구 경로 노출 (`with_name` 이 쓰기 보호 함수 밖) · (Codex 만) `--check-w1h` stdout 파이프가 먼저 닫히면 rc 120 (3.12) | P2 · `W1HHC-P201` · `W1HHA-P202` |
| C | — | W1HV04-P2-03 (P2) | Python 3.14 에서 공식 시험 test_52 실패 (`argparse` 가 `main()` 의 try 전에 닫힌 `StringIO.isatty()` 를 부름) · 실제 POSIX `1>&-` 는 rc 2 정상 · 서버 Python 3.10 [미확인] | P2 · `W1HHA-P203` |
| D | H4-P301 (P3) | — | 요청서 §2 의 `PARTIAL_NPZ_NOT_CHECKED` 설명에 예외 (12c 재계산 t16 만 불량 = `FULL` · 결속 TECH) — 처분은 수용 · 문장만 | P3 · `W1HHC-P301` |
| E | — | W1HV04-P3-01 (P3) | `_json_safe(Decimal("4.59"))` → 문자열 `"Decimal"` | P3 · `W1HHA-P301` |
| F | — | W1HV04-P3-02 (P3) | `check_reuse_binding_w1h` 가 12c `recomputed_t16` 의 `w1h_window.rule` 을 검사하지 않음 (`"intersect"` 통과 · 봉인 t16 핀 대조로 수치 영향 없음) | P3 · `W1HHA-P302` |

**우리 기록 결함** (`SELF-244`): v0.4 증거 README §5 와 요청서 §3 의 *"기계 관문 경계 44 곳 … float `GO` · 원문 `HOLD` 0"* 은 엄격 `<` 경계만 셌다 (포괄 하한 `0 ≤ KE/W_ext` 4 곳 누락 · 셈 스크립트 = 리포 밖).  그 0 을 Q2 (기계 칸에는 원문 검사가 필요 없다) 의 근거로 썼다 — 규율 ⑤ (후보를 고르는 코드가 사각지대) 와 같은 부류.  두 파일의 그 줄에 정정 표지를 달았다 (이 반입 커밋).

## 3. 판정

- 두 창 결론이 갈렸다: Codex = HOLD (A = P1) · agy = 조건부 GO (A = P2 · 정상 생산 출력에서 발동 안 함).
- 우리 처분 (권고): **HOLD 유지 — CPU 재실행 전에 v0.5**.  HOLD 규칙 (P1 = 판정 · 다음 단계가 바뀌는 지적) 에 A 가 들어맞고, 고침은 입구 검사뿐이다 (문턱 · 정의 · 판정표 · 동결 함수 무변경).

## 4. v0.5 고침 계획 (시험 먼저 · 문턱 · 정의 · 판정표 · 동결 함수 · 잠긴 생산자 무변경)

| FIX | 닫는 것 | 내용 |
|---|---|---|
| FIX-1 | A (`W1HHC-P101` · `W1HHA-P201`) | 판정에 들어가는 수송 행 밖의 수를 **전수** 목록으로 고정 (판정 함수 입력을 코드에서 따라가 만든다 · 기계 8 칸 = Φ · 압력 넷 5 자리 · f_AM 4 자리 · KE 둘 6 자리 (생산자 `scripts/suyoung_3d_am_benchmark.py` 5266–5274 · 5295–5296 · 5349–5350) + agy 가 찾은 `r_gb` · c1r_roll `rel_tau2_raw` 등) · 동결 함수 호출 전에 원문 십진으로 생산자 저장 자릿수 검사 · 저장 자릿수 규약이 없는 칸은 범위 밖 지수 · float64 왕복 불일치 · 0 아닌 원문의 ±0.0 언더플로를 거부 · 어긋나면 고정 코드 + 양쪽 `TECH_ERROR` · API `Decimal` 같은 규칙 · 말단 0 · 같은 값의 지수 표기 · 정확한 0 보존 · 시험 = Codex `probe` 70 행 + agy 반례 (−1e-400 · `r_gb` · `rel_tau2_raw` 둘) + 정상 경계 924 대조 |
| FIX-2 | B (`W1HHC-P201` · `W1HHA-P202`) | 출력 이름을 경로 연산 전에 검사 (`.` · `/` · 빈 값 · 이름 없는 경로) → 고정 코드 · rc 2 · `--check-w1h` 파이프 닫힘 = 종료 단계 flush 예외까지 막아 rc 2 (프로세스 단위 시험) |
| FIX-3 | C (`W1HHA-P203`) | 인자 해석기를 `main()` 의 try 안에서 만들거나 `isatty` 예외를 고정 코드로 · test_52 를 Python 판 무관하게 |
| FIX-4 | D · E · F | `PARTIAL_NPZ` 설명 = Codex 문안 그대로 · `_json_safe` 가 `Decimal` 을 원문 문자열로 · 12c `recomputed_t16` 창 규칙 (`"intersect"`) 검사 |
| FIX-5 | `SELF-244` | 증거 README 의 경계 셈을 포괄 경계까지 다시 (셈 스크립트를 리포 도구로) |

순서 = 1저자 결정 → 조수 (시험 먼저 · 변이 시험) → 두 창 좁은 재확인 (W1H-V05) → 두 창 새 P1 0 → CPU 재실행 블록.

## 5. 1저자 결정 (본 세션 보고에 같은 질문)

| Q | 질문 | 권고 | 틀리면 |
|---|---|---|---|
| Q1 | v0.5 (FIX-1–5) 를 만들고 두 창 좁은 재확인 뒤 CPU 재실행 | 예 | 안 고치고 가면 손상 · 합성 입력을 과학 판정으로 받는 도구로 판정한다 (정상 출력에서 안 난다는 것은 두 창의 추론일 뿐) |
| Q2 | FIX-1 범위 = 기계 8 칸 (Codex 최소안) 이 아니라 판정 입력 수 전수 | 전수 | 8 칸만 고치면 `r_gb` · `rel_tau2_raw` 같은 같은 부류로 다음 회차에 다시 HOLD |
| Q3 | C (Python 3.14 test_52) · 파이프 rc 120 (3.12) 도 고침 | 고침 (작음) | 알려진 한계로 두면 다른 판 Python 에서 공식 시험이 빨간불 · 종료 코드가 달라짐 (판정은 안 바뀜) |
