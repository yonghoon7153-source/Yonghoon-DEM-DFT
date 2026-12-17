판정 (README §15 · v23/ 폴더 (paths.txt 빼고) · 커밋 본문을 읽기 전) — UTC 2026-12-17T14:00:10Z 작성 (파일 mtime) · 14:02Z 에 이 첫 줄의 시각만 고침 (README §15 · v23/ · 커밋 본문은 아직 안 읽음)
대상: 117be3532 (도구 sha256 376d6dc4…26a3 확인) ↔ 기준 v2.2 2c36dde3c (1ba3292b…).  사본 copies/v22 · copies/v23.

알림 (읽기 순서): 13:59Z 무렵 동결 blob 비교를 하면서 `git diff --name-only 2c36dde3c 117be3532` 를 돌렸고, 그 목록에
v23/ 아래 파일 이름 (예: recheck_rerun/probe/p5_pinch_lists_cut.py · p6_worker_record_after_report_error.py) 이 찍혔다.
내용은 열지 않았다.  내 PINCH 두 목록 탐침 (scripts/cx_v23_pinch_pair.py 13:52:51Z · 출력 13:52:55Z) 은 그 목록보다 먼저다.

RC2-01 (R3R2-P201) = 닫힘 (정직 꼴) · 면제가 넓다 (새 P3 · RC3-01)
- 이름 붙은 꼴 S3 · S4 · S5 · S8 (실제 12 칸 연기) · R7 예외 영수증 두 꼴 · 묶음 두 꼴 = v2.2 TECH_TOOL / FIX_TOOL_NEW_PIN / rc 2
  / 다시 거부 → v2.3 TECH_RESOURCE / RERUN_ONCE / rc 0 / 다시 허락 (시도 2).  대조 S0 (FAIL) · S1 · S2 · S7 그대로.
- 내 정직 꼴 (cx_v23_attack): A0 (IN_STEP · steps_done = calls) · A7 (KeyboardInterrupt) · C2 (외톨이 w_blade +inf + 유한 합)
  · D0 (끊긴 최대 갱신의 ULP 비) · E3 (PINCH 외톨이 j_bn + null I_pinch) = v2.2 TECH_TOOL → v2.3 TECH_RESOURCE.
- 그대로 TECH_TOOL (두 판): 앞 걸음 결함 (A5 · C4) · 신호 아닌 예외 SystemExit · GeneratorExit · ArithmeticError · 워커
  MemoryError (A6) · calls 가 훨씬 뒤 (B5) · PINCH / DWELL 충격 규칙 (E1 · E2) · calls 형 틀림 (B3 = OBSERVER_INT_TYPE).
- 넓음 (RC3-01 · P3): 정직 실행이 만들 수 없는 신호 영수증이 v2.2 TECH_TOOL → v2.3 TECH_RESOURCE / RERUN_ONCE:
  A1 timing PRE_STEP (루프 전 · v2.3 시험 자신의 신호 기록 꼴) + 61645 기록 · A2 POST_LOOP · A3 steps_done = calls + 1 ·
  A4 phase 어긋남 · B1 calls 없음 · B2 calls −1 · 10^13 (_counter → None · 어디서도 안 걸림 → 뒤 걸음 대체) · B4 calls 를
  결함 걸음으로 위조 (calls_by_phase 합 · RELEASE calls · 예외 steps_done 와 어긋남) · C1 외톨이 w_blade NaN + 유한 관측 합 ·
  D1 PINCH max_at_step = RELEASE 걸음 · D2 두 단계 동시 · D3 max_at_phase_step 어긋남 · F1 · F2 core_result_raw = 문자열 / 빈 목록.
  뒤 경로 G: 그 시도 1 + 깨끗한 시도 2 (같은 핀) → v2.2 TECH_TOOL (TECH_TOOL_RERUN_IN_SAME_PIN) · v2.3 팔 OK.
  손상 · 모순 기록이 TECH-도구 (§6-4) 로 남지 않고 다시 돌리기로 씻긴다.  틀린 숫자가 통과하지는 않는다 (시도 2 는 제 영수증으로
  따로 판정).  등급 P3 (손상 영수증이 있어야 함).  고침 방향 [제안]: 예외 기록의 자리 (timing IN_STEP ∧ steps_done = calls ∧
  phase · phase_step = 그 걸음) 와 calls 의 실재 (키 있음 · 음수 아님 · calls_by_phase 합 = calls) 를 면제 조건에 넣고, 끊긴
  최대는 max_at_step = 단계 시작 + max_at_phase_step − 1 ∧ 단계 범위 안 일 때만.
- 남은 정직 칸 (RC3-02 · P3 · v2.1 부터 · v2.3 이 만든 것 아님): on_step 의 pinch_dts.append 와 pinch_ps.append 사이에 신호 →
  run_r3_arm 이 try 밖에서 obs.report() → ValueError (모양 (2,) (3,)) → 워커 except Exception → 코어 · 관측 없는 EXCEPTION 영수증
  → TECH_TOOL (EXCEPTION:ValueError:PRE_STEP · OBSERVER_MISSING) / FIX_TOOL_NEW_PIN · 실행 기록 cause EXCEPTION (신호 사라짐).
  대조 = pinch_ps.append 뒤 신호 → TECH_RESOURCE.  두 판 같음.  닿는지는 인터프리터 의존 [추정: list.append 뒤에 eval-breaker 를
  보는 판 (3.10 CALL_METHOD) 에서는 닿고, 3.13 은 특수화 (CALL_LIST_APPEND) 뒤에는 안 닿음 · 서버 Python 판 미확인].

RC2-02 (R3R2-P202) = 닫힘 (정직 회귀 0)
- C1 · C2 (cx_v22_chain): ATTACHED 원판 separation_ke = TECH_TOOL RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF · separation_time =
  RETURN_RECORD_AT_FINITE_ONLY_LEAF · 두 판 → FIX_TOOL_NEW_PIN · 묶음 3B0_R3_HOLD rc 0 → 3B0_R3_TECH_HOLD rc 2.
- 정직 대조: SEPARATED separation_ke NaN · separation_com_v[0] · [1] NaN · separation_ke +inf = TECH_ARM → 두 판 결정론 FAIL
  (두 판 같음) · r2_return 꼴 단위 = [].  커널 읽기: separation_time = float(sim_time) (L1613) · sim_time 은 0.0 에서 dt_ph 만
  더함 (L1005 · L1236 · L1269) · 사건이 없는 범주는 모두 리터럴 None (L1748–L1784; SEPARATED 이면서 사건 없음도 None) · r2 는
  per_disk_separation 을 안 바꿈.  정직 경로로 규칙에 걸리는 꼴 못 찾음.
- 경계 (알려진 한계로 둠): 코어 결과 없는 영수증의 separation_ke 기록 = TECH_ARM (범주 모름).  정직하게 생길 수 있다 —
  코어가 돌아온 뒤 r2 후처리에서 예외가 나면 san.records 에 core_return 기록이 남고 core 는 None (run_r3_arm L1594–L1603).

RC2-03 (R3R2-P203) = 변화 없음 (알려진 한계 그대로): cx_v22_chain F3–F6 · F4s · B6 줄 두 판 바이트 같음.
  덧붙임: 신호 영수증에서는 C1 (끊긴 걸음 외톨이 w_blade NaN + 유한 합) 도 이제 받는다 (RC3-01 에 넣음).

RC2-04 (R3R2-P301) = 닫힘: M14 · M15 · M17 = test_94 가 잡음 (옳은 이유: M14 control 의 ratio_max_b 잎 판정 · M15 HOLD_FREE
  max_jbn · M17 DWELL calls 3339).  내 변이 M01–M34 = 33/34 잡힘 (M20 = v2.2 와 같은 동작 · 남음) · 내 v2.3 변이 M35–M54 = 20/20.
  시험 먼저: 새 시험 6 개를 v2.2 도구 사본에서 돌림 = 하위 실패 24 · 실패 함수 5 (test_89–93) · test_94 통과 (v2.2 동작 지킴이라 맞음).

바이트 · 동결: 하네스 13 개 두 판 rc 0 · .err 0 B · 바뀐 줄은 의도 줄뿐 (cx_v22_chain C1 · C2 · cx_v22_smoke S3 · S4 · S5 · S8 · R7 두 꼴
  · cx_v22_rc01_suite 두 꼴 · VER 줄).  --plan 3,067 B (de21184e…) · --check 3,437 B (54ef8bb3…) 두 판 바이트 같음 · rc 0 · stderr 0 B.
  동결 16 + 등록 초안 = 17/17 git blob 같음.  가벼운 시험 v23 사본 95 · OK · 건너뜀 1 · 74.0 s.
  관찰: 가벼운 시험이 사본 안에 __pycache__ 둘을 만들었다 (하위 프로세스 추정 · 내 사본만 · 지움 · 작업 트리 0).

새 지적 요약: P1 0 · P2 0 · P3 2 (RC3-01 v2.3 이 만듦 · RC3-02 v2.1 부터 = RC2-01 부류의 남은 정직 칸).
  관찰: v2.3 시험의 신호 예외 기록 (_v23_signal_ex) 은 시험 함수 안에서 raise 해 timing PRE_STEP · steps_done None 이다 — 61645 걸음
  기록과 짝지으면 정직 실행이 낼 수 없는 영수증이다 (정직 꼴 = IN_STEP · steps_done = calls).  시험이 RC3-01 의 넓음을 입력으로 쓰고 있다.
