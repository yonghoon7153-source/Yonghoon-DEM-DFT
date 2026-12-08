C4-A b2 (RED 1 회) — 요청서 v4 §7 b2 · 원장 §155 · §156

실행 (1 회 · 재시도 0)
  run_b2.py              고정 명령으로 b2 를 1 회 돌린 스크립트 (상한 600 s · 직전 RES-IF1 확인 gates/pre_b2.json 이 ok 일 때만)
  run.json               명령 · env · 시작 / 끝 · rc 1 (기대: 대상 91 이 골격의 NotImplementedError 로 실패) · 61.505 s · 산출 sha
  stdout.log stderr.log  pytest 출력 그대로 (끝줄 "91 failed, 42 passed in 60.47s")
  calls/                 계수기 산출 — CALLS_RED_A.json (stage RED · ok true) · ledger/*.jsonl

판정 (b2 는 다시 돌리지 않는다 — 위 기록만 읽는다)
  judge_b2_try1.py  ->  judge_try1_fnmatch_bug.json
      1 차 판정 ok false · 문제 2. 원인은 판정 도구의 결함이다 (b2 결과가 아니다): 자체 검증의 매개 꼴
      "…fail_closed[*]" 를 fnmatch 로 맞췄는데 fnmatch 는 "[*]" 를 '문자 * 하나' 의 집합으로 읽는다 → 매개 nodeid 21 개를 하나도 못 찾았다.
      도구가 쓴 이름은 judge.json · 스크립트 이름은 judge_b2.py 였다 — 판을 가리려고 둘 다 이름만 바꿨다 (바이트 그대로 ·
      judge_try1_fnmatch_bug.json 의 tool_sha256 = judge_b2_try1.py 의 sha256).
  judge_b2_try2.py  ->  judge_try2.json
      2 차 판정 ok true · 문제 0: 자체 검증 42/42 (exact 21 · 매개 21 · 계수 = 기대표) · 대상 91/91.
      기대표의 명시 목록 (nodeids · counts_each) 을 쓰고, 대상의 '일어난 곳' 을 기대표 규칙 그대로 qualname 까지 본다
      (b0 봉인 바이트의 AST 로 기록된 줄을 품은 함수의 qualname · 그 줄이 raise NotImplementedError("<기대 메시지>")) — 1 차보다 엄격하다.
  mutation_judge_try2.py  ->  mutation_judge_try2.json
      2 차 판정 도구의 변이 검사: 진짜 입력 (M00) 문제 0 · 하나씩 고친 입력 16 개 (M01–M16) 모두 문제로 잡힘.
      M08 = 1 차의 검사 (파일 · 이름 끝) 로는 통과하는 꼴 — 2 차의 qualname 검사가 잡는다.
