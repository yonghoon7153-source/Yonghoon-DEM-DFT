COBYQA 옵션 v2 구현 요청서 v6 (순서의 2b) 의 정정 기록 2 — 계산 근거 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION2_20261231.md` (원장 §240 · §241 · AM1)

이 폴더를 만드는 동안 구현 · 시험 · emit / check · 재구축 venv 의 파이썬 · 네트워크 조회는 0 이다. 최적화기 (COBYQA) 도 부르지 않았다 — 설치본의 글만 읽었다 (`checks_table_v6.py --cobyqa`).
도구는 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다. 앞 폴더 (`../reil_opts2_impl_correction_v6_20261230/` — 정정 기록 1) 의 바이트는 그대로다.
시험 `tests/test_reil_c4a_opts2.py` 는 이 폴더의 파일을 sha256 을 맞춘 뒤 쓴다.

새로 만든 것
  edits2_v6.py · .out.txt        앞 폴더의 도구에서 이 폴더의 도구로 가는 바꾸기 모두 — 바뀐 자리의 정본. 돌리면 이 폴더의 파일이 그 바꾸기로 나온 것과 바이트까지 같은지 본다
  difference_v6.py · .out.txt    등록한 기록 모두를 두 모형으로 지어 견준다 — 내용이 다른 것 · 답이 다른 것 · 새 기록을 앞의 규칙에 넣은 답 · 옛 기록을 새 규칙에 넣은 답

바뀐 도구
  judge_model_v6.py · .out.txt   판정기의 새 항목 둘을 옮긴 모형. 끝내지 못한 행에 사유가 없으면 무결성 오류로 세고, 정상 기록 하나가 무효인 실행으로 옮겨 갔다. **판정기 v4 가 아니다**

앞 폴더와 바이트까지 같은 도구로 다시 돌린 것 (무엇을 하는 도구인지는 앞 폴더의 README 와 같다)
  loop_v6.py · checks_table_v6.py · CHECKS_v6.json · field_table_v6.py · FIELD_TABLE_v6.json (출력 셋) · copies_v6.py · COPIES_v6.json · facts_v6.py · FACTS_v6.json (출력 둘) · replay_v6.py · filter_v6.py · random_runs_v6.py · cases_v6.py

옮기지 않은 것: red_green_v6.py · against_v6.py · possible_v6.py · edits_v6.py · check_correction.py (정정 기록 1 자신을 보는 것) · cost_v6.py (시간 — 더해진 기록이 없어 다시 재지 않았다)

다시 돌리기 (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction2_v6_20261231/<도구> — 인자와 걸리는 시간은 앞 폴더의 README 와 같다. --write 가 붙은 것만 이 폴더의 JSON 을 다시 적는다.
