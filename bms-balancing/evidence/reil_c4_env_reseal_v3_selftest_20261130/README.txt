REIL C4-ENV 재봉인 요청 v3 의 근거 폴더 — 기록 순서 (2026-11-30 · 원장 §142 · §143)

이 폴더의 시험은 모두 합성이다 (임시 git 저장소 · 가짜 명령 · 저장소 밖 임시 폴더 · 진짜 환경 변수 값을 파일에 옮기지 않음).
venv · pip · 내려받기 · 설치 · emit · check · precheck · 재봉인 · 검토자 코드 실행은 0 이다.
고치기 전 코드 = v2 (커밋 ca81e0e57320d19d9457bd0fe6c9272fcf4f69ce) — 실행기 bf47d9f7… · 하네스 f4afd4b6… · 대조기 0049e7e9….
최종 코드 = 실행기 5641fb00… · 하네스 40936220… · 대조기 b7458055… (각 기록의 meta 에 전체 sha).

1. RED — 재현 시험을 먼저 쓰고 고치기 전 코드로 돌림 (CLAUDE.md 규율 2 · /finding)
   - red_checker.*  : selftest.py (3c2e1b45… — 최종 판과 같은 바이트) 를 v2 대조기로 → 62 / 63 (R24 만 FAIL · rc 1).
   - red_runner.*   : selftest_runner.py 첫 판 (3edb96af… = red_runner_selftest_runner.py) 를 v2 실행기 · 하네스로 → 21 / 34 (rc 1).
                      T18 이 이름 붙은 FAIL 이 아니라 "t_request_str 예외 — JSONDecodeError" 로 나왔다 (실행기가 죽어 precheck stdout 이 JSON 이 아님).
   - red_runner_b.* : T18 이 그 경우도 FAIL 로 세게 고친 판 (7f2ce65e… = red_runner_b_selftest_runner.py) → 21 / 34 (rc 1) · 이름 붙은 FAIL 13
                      (T1f · T9b · T25 · T25b · T11b · T11c · T16 · T18 · T19 · T20 · T21 · T23 · T24).
   - red_runner_selftest_runner.py · red_runner_b_selftest_runner.py 는 그 뒤 판에서 편집을 거꾸로 되살린 사본이다. 각 meta 의
     selftest_runner_sha256 과 바이트까지 같을 때만 썼다 (되살린 스크립트는 세션 스크래치 · 저장소 밖).

2. 고침 — 실행기 · 하네스 · 대조기 (v2 대비: runner_vs_v2.diff · harness_vs_v2.diff · checker_vs_v2.diff · 10월 실행기 대비: runner_vs_oct.diff).

3. GREEN 단계에서 시험을 더함 — 변이를 설계하며 살아남을 자리를 분석으로 찾음:
   T18b (블록 JSON 이 배열) · T26 (pre-commit hook 이 범위 밖 파일을 끼워 넣음 → 변경 집합) · T27 (운영 계획 고정) · T25b 강화 (index 가 사용자 스테이지 하나뿐인지).
   이 판들의 RED 는 mutation_proof_runner.* 의 RMv2 (고치기 전 v2 코드 전체를 git show 로 읽어 sha 대조 뒤 같은 시험 파일로 돌림) 다.

4. 개발 실행 1 차 (저장소 밖 · 원문과 입력 보존):
   - dev1_mutation_proof_runner.* : 30 / 30 기대대로 (rc 0) 였지만 변이끼리 독립이 아니었다 — RM10 (정리가 실행기 하나만 침) 에서 T11 의 sleep (41 s) 이
     정리되지 않고 남아 같은 실행의 뒤 시험 (17 FAIL) 과 다음 변이 RM11 의 T11 까지 번졌다.
   - dev1_rm11_isolated.* : 깨끗한 상태 (남은 표지 0 확인) 에서 같은 입력 바이트로 RM11 만 → T11 통과 · T11c 만 FAIL (번짐 확인).
   - 그때의 입력: dev1_reil_c4_env_reseal_run.py (9f8282af…) · dev1_selftest_runner.py (6573aab7…) · dev1_mutation_proof_runner.py (f6c6db9e…) ·
     하네스 40936220… · 대조기 b7458055… (뒤의 둘은 최종 판과 같은 바이트라 사본을 두지 않았다).
   - 그 뒤: 시험 T7 · T8 · T11 이 판정 뒤 표지 프로세스를 정리하고 (판정 그대로), 변이 증명이 변이마다 앞뒤로 표지를 정리 · 기록하게 했다 · RM10 기대에 T11.
     같은 때 실행기의 운영 계획에서 v2 근거 폴더를 tree 6b29febe… 로 고정했다 (요청서 §1-1 표와 같게 · T27).

5. 최종 기록 1 차 뒤 자체 검토 (run1_* · run1_README.txt):
   - 실행기 _kill_group 끝의 p.wait() 에 timeout 이 없었다 (v1 · v2 부터 · 지난 회차 V2-N2 가 하네스에서 지적한 꼴). 돌던 최종 기록을 멈추고 앞 최종 기록 ·
     그때의 사본을 run1_* 로 보존했다.
   - red_t28.* : 최종 시험 파일 (636991e1…) 을 고치기 전 실행기 (b8644be2… = run1_reil_c4_env_reseal_run.py) 로 → 37 / 38 (T28 만 FAIL · rc 124 ·
     STOP · 단계 meta · 11_after_commit 없음 — 실행기가 그 wait 에 매였다).
   - 고침: KILL 뒤 대기를 5 s 로 묶고, 그래도 끝나지 않으면 '종료 미확인' (kill_unconfirmed) 으로 멈춰 S10 기록까지 간다 · 변이 RM27.

6. 최종 기록 (이 폴더의 *.meta.txt 에 argv · cwd · 시작 / 끝 · rc · 도구 sha):
   - selftest.*              : 대조기 자체 시험 63 / 63 (rc 0) — 자체 검토의 고침 전에 돌았지만 대조기 · selftest.py 는 그 뒤 안 바뀌었다 (이 시험은 실행기를 쓰지 않는다)
   - mutation_proof.*        : 대조기 변이 증명 19 / 19 (rc 0) — 같은 까닭으로 그대로 유효
   - selftest_runner.*       : 실행기 · 하네스 샌드박스 38 / 38 (rc 0 · stderr 는 T14 의 의도된 거부 한 줄)
   - mutation_proof_runner.* : 실행기 · 하네스 변이 증명 31 / 31 (rc 0 · RM1–RM27 · RM6b · RM15b · RMv2 · 대조군 · 변이마다 앞뒤로 남은 표지 0)
   - *.diff · 그 *.meta.txt  : 호출 · 입력 sha · 출력 sha · 줄 수 (harness_vs_v2 · checker_vs_v2 는 자체 검토 뒤 다시 계산해 바이트가 같음을 확인)
   - 기대보다 더 잡힌 사례 (모두 설명됨): RM1 (-B 를 빼면 보호 경로가 더러워져 run 이 줄줄이 멈춤) · RM3 → T8 · T28 (os.kill 로 바꾸면 그룹이 남고, 시험의
     KILL 버리기 흉내 (os.killpg) 를 비켜 가 '종료 미확인' 이 안 생김) · RM6b → T24 · RM10 · RM11 · RM12 → T28 (T28 은 실행기가 끝난 뒤 남은 단계를 하네스가
     정리해야 rc 126) · RM18 → T9b (갱신 줄을 통째로 끄면 예외 경로의 stopped 도 잃음).

변이로 끌 수 없는 자리 (시험 없음 · 요청서 v3 §9-v3 에 밝힘): 블록 커밋 ≠ 요청 커밋 (도달 불가) · add 뒤 스테이지 집합 대조 (경쟁 대비) ·
ok 판정의 changed_files_match 항 (앞 raise 가 먼저 막음) · pidfd 시작 시각 재대조 (PID 재사용) · precheck 단계 배정 · 호출별 timeout · S10 의 du 순서.
