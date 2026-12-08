C4-A c (구현 → 정적 자체 검토 → GREEN 1 회) — 요청서 v4 §7 c · 원장 §156 · §157

구현 · 검토
  IMPL_FINAL.json        GREEN 대상의 확정 신원 (커밋 1896b42 의 파일 여섯 sha256 · bytes · b0 sha · 고친 것 목록 · 검토 판정)
  notes/                 구현 노트 셋 · 독립 정적 검토 넷 (+ 차이 검토) · 조정자 작업 상태 — notes/README.txt
  review_tools/          검토자의 stdlib · AST 전용 도구

GREEN (1 회 · 재시도 0)
  run_c.py               GREEN 실행기 (b1 과 같은 13 파일 · 같은 순서 · 상한 1,800 s · 띄우기 전 확인 다섯)
  run.json               명령 · env · 시작 / 끝 · rc 0 · 120.638 s · git HEAD f2bcc7f · 구현 파일 여섯 sha · b0 봉인 파일 대조 · 산출 sha
  stdout.log stderr.log  pytest 출력 그대로 (끝줄 "352 passed, 1 skipped in 118.51s" · 건너뜀 = runner 모듈 · stderr = 계수기 GREEN ok 한 줄)
  calls/                 계수기 산출 — CALLS_GREEN_A.json (stage GREEN · ok true) · ledger/*.jsonl
  ../fix_outcome/        회귀 시험 test_out_the_synthetic_nsga2_outcome_is_kept_as_evidence 의 기록 (v4 459–460 의 env)

판정 (GREEN 은 다시 돌리지 않는다 — 위 기록만 읽는다)
  judge_c.py  -> judge.json                    ok true · 문제 0 · 352/352 passed (setup · call · teardown) · 자체 검증 42 계수 = 기대표 ·
                                               차단 0 · 예약 ≤ 상한 · 건너뜀 = runner 모듈만 · v4 §7 d 의 sha 사슬 일치
  mutation_judge_c.py  -> mutation_judge_c.json   판정 도구의 변이 검사 — 진짜 입력 문제 0 · 변이 16 모두 잡힘
