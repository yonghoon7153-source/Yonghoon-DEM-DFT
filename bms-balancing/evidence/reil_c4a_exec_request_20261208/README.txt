REIL C4-A 실행 요청서 v1 의 정적 검사 기록 — 2026-12-08 · 실행 0

무엇
- docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md (102,308 B · sha256 825171b28662fef167e12402ef1421c746678ab1a6f16f44db2dc6ca902bf8f5) 를 쓰며 돌린
  정적 검사의 도구 · 결과 · 설계 메모 (요청서 §1-7 이 가리키는 근거).
- 초안은 하위 에이전트가 썼고 (SP/c4a_exec/ · 초안 바이트는 보존하지 않음 — 차이는 REVIEW_DIFF.txt), 주 세션이 코드와 따로 대조해 일곱 곳을 고쳤다 (DRAFT_NOTES.md §6).

한 것 · 하지 않은 것
- 실행한 것: 시스템 /usr/bin/python3.11 -I 로 이 폴더의 tools/ 넷 (사본의 원본은 SP/c4a_exec/tools/) · 요청서 §8 고정 명령의 합성 사본 (스크래치 파일에만) · bash -n (구문만).
- 하지 않은 것: 저장소 코드 (외곽 · 판정기 · 끝 기록 작성기 v3 · launcher_a · run-a · RES-IF1 도구 · 시험 · venv python) 의 import · 실행 0 · 네트워크 0 · add_repo 0 ·
  실자료 0 (SP/c4e1 없음) · git 쓰기 0 (이 기록의 커밋 밖).
- 합성 시험 파일 (SP/c4a_exec/fixture/) 은 보존하지 않는다 — 비밀 검사 시험용 합성 토큰 꼴 문자열이 들어 있다.

파일
- tools/consts.py          — 다섯 프로그램 (run-a · launcher_a · 외곽 · 판정기 · 작성기) + RES-IF1 도구 · E run · p0 의 최상위 상수를 AST 로만 읽는다 → consts.json
- tools/binding.py         — 결속 블록 값 계산 (values) · 요청서 블록과 두 프로그램 소비값 재구성의 _canon 대조 (check) → binding_block.json · binding_block_compact.txt · binding_check.txt
- tools/mutate_binding.py  — 그 대조의 변이 시험 12 → mutate_binding.txt (12 / 12 잡힘)
- tools/check_request.py   — 물리 줄 · AST · bash -n · 고정 명령 합성 시험 · 파일 집합 · 상수 · 인용 표본 · § 절단 → check_run.txt (최종 판 39 / 39) · check_results.json
- check_run_draft.txt      — 초안에 돌린 첫 판 (38 / 38 — h1 의 추정 전용 묶음 시험을 더하기 전)
- DRAFT_NOTES.md           — 결속 값의 근거표 · 설계 결정 D1–D17 · 못 정한 것 · §6 주 세션 검토 메모
- REVIEW_DIFF.txt          — 초안 → 요청서 v1 의 diff -u

다시 돌리기 (검토자는 돌리지 않는다 — 읽기 근거)
- cwd = 이 폴더 · /usr/bin/python3.11 -I tools/check_request.py consts.json <요청서> /home/user/Yonghoon-DEM-DFT/bms-balancing/docs/REIL_C4E_E1_1_3_APPROVAL_REQUEST_v3_20261104.md
  (합성 시험 파일은 도구 안의 상수 FIX = SP/c4a_exec/fixture 아래에 쓴다) · binding.py check consts.json <요청서> · mutate_binding.py consts.json <요청서>.
- 정적 검사 통과는 동작 보장이 아니다.
