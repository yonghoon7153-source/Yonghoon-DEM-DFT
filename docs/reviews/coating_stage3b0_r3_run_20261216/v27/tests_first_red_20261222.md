# 코팅 3B-0 r3 도구 v2.7 — 시험 먼저 적색 기록 (2026-12-22 · DEVELOPMENT_DATA_ONLY · 판정 아님 · 등록 런 0)

- 근거: 두 창 판정 COAT3B0R3-TOOL-V26-1221 (Codex HOLD · Antigravity HOLD) 대조표 `docs/reviews/rebuttal_compare_coat3b0r3v26_20261222.md` §2 · §4 — 새 P1 12 · P2 5 · P3 3 (원장 `R3V6C-*` = Codex · `R3V6A-*` = Antigravity).  1저자 12-22 "권고대로 진행" (Q1 (가) · Q2 채택).
- 이 기록은 **시험 파일만 바꾼 커밋** `84bb88fde` (도구 · 생성기 · 실행기 · 블록 · 등록 0 줄) 에서 v2.6 도구로 시험 전부를 돌린 결과다.
- 지문 (v2.6 · 바꾸지 않음): 도구 sha256 `cd40cfbb2a60…5b27` (5,599 줄) · 실행기 `0f6c693d2e64…1bee` (md5 `7467fae4…`) · 블록 `09b728b0b045…428c` · 생성기 `0899f7bcb2d5…55fe`.  시험: 바꾸기 전 `e69fb6dab460…7eda` (8,370 줄) → 바꾼 뒤 `f1729395d7b9…dc4d` (9,832 줄).
- 환경: 이 컨테이너 Python 3.11.18 · NumPy 2.4.6 · 서버 접속 0 · 실제 제출 0 (가짜 Slurm) · MPM 적분 = 비등록 짧은 12c 시험 (test_132) 뿐.  (⚠ 정정 12-22: 묶음 전체를 돌렸으므로 다른 짧은 연기 시험들과 test_51b (36c · 5 걸음 · 대조 시드 두 팔) 도 적분했다 · s404 는 없음)
- 돌린 자리: 작업 트리 밖 사본 (`git archive 84bb88fde`).

명령 (사본 루트 · 스레드 1):

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 S3R3_SKIP_HEAVY=1 python3 -B -m unittest scripts.test_coating_mpm_stage3b0_r3
```

결과: **143 개 돌림** = v2.6 의 127 + 새 16 (test_127 – test_142) · 건너뜀 1 (무거운 test_39) · **실패 시험 함수 17 개** (새 16 + 기대를 바꾼 옛 test_102) · 하위 실패 119 · 오류 3 · 222 s.  나머지 125 는 모두 통과.  오류 셋은 지적 그 자체다 (읽을 수 없는 영수증에서 추적 출력 1 · `R3V6C-P201` 의 `TypeError: unhashable type` 2).  실패 줄 전부 = `evidence/tests_first_red_failures_v26.txt`.

## 1. 새 시험 — v2.6 도구에서 실패한 이유

| 시험 | 지적 | 하위 실패 · 오류 | v2.6 실제 (단언이 본 값) | 기대 (v2.7) |
|---|---|---:|---|---|
| test_127 | `R3V6C-P102` 핀 경계 | 5 | 옛 핀 (환경 A) 표지 결함 → 새 핀 (환경 B) = `OK` · 닫힌 이력 (A 비유한 → B FAIL) 뒤 새 핀 = `OK` · 시간 만료 → 같은 핀 표지 결함 (둘째 TECH) 뒤 새 핀 = `OK` · 아홉 팔 모두 도구 고침으로 B 로 옮김 = `3B0_R3_PASS` | 일 앞 거부와 같은 사유로 `TECH_TOOL` · `3B0_R3_TECH_HOLD` |
| test_128 | 같음 (짧은 이력 전수) | 1 | 허가하지 않은 다음 판을 평가가 받아들인 이력 목록이 비지 않음 | 빈 목록 (허가 ⇔ 평가) |
| test_129 | `R3V6C-P107` 다음 조회 | 6 | 모르는 낱말 · rc 1 · 대기열 RUNNING · 빈 답 · 두 줄 뒤에도 `{'999123': 'TIMEOUT'}` · 바뀐 상태의 사본 없음 | 그 회차의 답만 남음 (빈 회차 포함) · 옛 글 = `job_accounting_history.txt` |
| test_130 | 같음 (재실행이 스스로 물음) | 5 | 겹친 두 status 가 답을 섞음 · 다시 도는 잡인데 재실행 1 건 제출 (`(0, 1)`) · 지금 TIMEOUT 인데 거부 (`(2, 1)`) · 아홉 팔 교체도 같음 | 묻고 나서 허가 · 제출 0 / 1 |
| test_131 | 같음 (허가를 준 상태) | 3 | 나중 조회에 그 잡이 없거나 COMPLETED 이면 끝난 재실행이 `TECH_TOOL` · 아홉 팔 교체 `3B0_R3_TECH_HOLD` | 끝난 판정 그대로 · 새 허가만 없음 |
| test_132 | `R3V6C-P108` DWELL 표본 | 3 | 표본 1 · 10 = `(TECH_TOOL, FIX_TOOL_NEW_PIN)` · 11 = 잃은 표본 뒤의 줄이 남의 시간 칸에 | 넷 모두 `(TECH_RESOURCE, RERUN_ONCE)` |
| test_133 | 쓴 뒤 고친 아홉 (`R3V6C-P101` · `P103`–`P106` · `R3V6A-P101`–`P104`) 32 꼴 | 32 | 판정문의 반례 그대로 `3B0_R3_PASS` 또는 `3B0_R3_HOLD` (결정론적 FAIL) | 모든 길에서 `TECH_TOOL` · `3B0_R3_TECH_HOLD` · `--verify-out` rc 2 |
| test_134 | 쓴 뒤 바뀐 아무 바이트 · 지운 기록 · 해시 (+ `R3V6A-P201` · `P202` 꼴) | 13 + 오류 1 | `OK` · `TECH_ARM` · 사유 없음 · 읽을 수 없는 영수증 = `PermissionError` 추적 출력 | `RECORD_HASH_MISMATCH` · `RECORD_MISSING_AFTER_WRITE` · `RECORD_HASH_ABSENT` · `RECORD_HASHES_INVALID` = `TECH_TOOL` |
| test_135 | 반대 방향: 일꾼을 이름 바꾸기마다 끊음 | 4 | 영수증이 온전한데 실행 기록이 STARTED 이면 `TECH_TOOL` (`RUN_RECORD_RECEIPT_CONTRADICTION`) · 아홉 팔 = `3B0_R3_TECH_HOLD` | 영수증대로 `OK` · `3B0_R3_PASS` (끊김을 표시) |
| test_136 | 반대 방향: 메모리 부족 · 저장 거부 · 디스크 꽉 참 | 6 | 영수증을 못 쓰면 일꾼이 죽고 `TECH_TOOL` · 끝 기록만 못 써도 `TECH_TOOL` | 영수증 없음 = `TECH_RESOURCE` · 끝 기록만 없음 = 영수증대로 |
| test_137 | 반대 방향: 팔이 끝난 뒤의 SIGTERM | 6 | 온전한 영수증 옆 원인 SIGNAL · STARTED = `TECH_TOOL` | 끝 기록까지 쓰고 `OK` · `NORMAL` |
| test_138 | 동시 일꾼 · 끝난 묶음 · 재실행 | 2 | 해시 파일 없음 · 폴더 없는 옛 해시 파일 위에 씀 | 시도마다 해시 파일 하나 · 덮어쓰기 거부 |
| test_139 | 회수 묶음 | 7 | 고친 기록으로 정식 묶음 PASS · 묶음 안 해시 없음 · 도중에 바뀐 파일을 받음 | 정식 거부 · 부분 묶음은 결함 수 표시 · 묶음 안 바이트 대조 |
| test_140 | `R3V6C-P201` | 2 + 오류 2 | `TypeError: unhashable type: 'list'` · `'dict'` · 새 실행 기록 칸을 모름 | `PINS_DIFFER` · `3B0_R3_TECH_HOLD` |
| test_141 | `R3V6C-P202` | 10 | 숫자 0 표지 · 다른 도구 해시 · 빠진 칸 · 실수 셈 = 검증 통과 | 검증 거부 |
| test_142 | `R3V6A-P203` · `R3V6C-P301` · `R3V6A-P301` | 12 | `__annotate__` 모름 (주석 달린 잠긴 파일 7) · 예약어 · 비 ASCII 이름 받음 | 어느 판에서 읽어도 같은 답 |

(하위 실패 119 = 5 + 1 + 6 + 5 + 3 + 3 + 32 + 13 + 4 + 6 + 6 + 2 + 7 + 2 + 10 + 12 + test_102 의 2 · 오류 3 = 1 + 2.)

## 2. v2.6 에서 이미 통과한 것 (정직한 대조 — 고친 뒤에도 그대로여야 하는 것) — 하위 70

test_127 1 (같은 환경의 새 핀 = PASS) · test_129 7 · test_130 1 · test_131 3 (새 허가 없음 둘 · 허가 때 상태 그대로인 교체 하나) · test_132 3 (잃은 표본 없음 · 표본 20 · 앞쪽 손실 옆의 별도 불일치는 `TECH_TOOL` 그대로) · test_135 7 (시작 전 끊김 = 출처 불명 · 도는 중 끊김 = `TECH_RESOURCE` · 끝까지 쓴 뒤 = `OK` · 영수증 뒤에 쓴 시작 기록 = 모순) · test_137 15 (끝난 뒤 신호 · 계산 중 신호 = SIGNAL) · test_138 2 · test_139 1 · test_140 8 · test_141 4 · test_142 18.

## 3. 바꾼 옛 시험 (기록을 도구의 쓰개 없이 쓴 자리 + 하나의 예외)

| 자리 | 바꾼 것 | 까닭 |
|---|---|---|
| test_35 (첫 쓰기 · 바꿔 넣는 R1) · test_46 · test_47 · test_61 · 도우미 `_v2_write` · 도우미 `_status` (test_100 · test_101) | `write_text(json.dumps(…))` → 새 도우미 `_tool_write` (도구의 `AttemptWriter`) | 해시 없는 기록 = v2.7 에서 기록 훼손.  그 쓰개가 없는 도구 (v2.6) 에서는 도우미가 예전 글 그대로 쓴다 |
| test_102 '요약의 런 칸 셋이 없음' 기대 통과 → 거부 | **예외** — 기록 쓰기와 무관 | `R3V6C-P202` 자체가 '도구 해시를 통째로 빼도 검증 통과' 를 막으라는 지적이다 (v2.4–v2.6 = '없으면 허용') |
