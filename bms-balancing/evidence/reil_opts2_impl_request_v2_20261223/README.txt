COBYQA 옵션 v2 구현 요청서 v2 (순서의 2b) 의 계산 근거와 인용 확인 — `docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v2_20261223.md` §3-3 · §6 · §11

이 폴더를 만드는 동안 구현 · 시험 (수집 포함) · emit / check · 재구축 venv 의 파이썬 · 환경 게이트의 호출은 0 이다. 두 도구 모두 표준 라이브러리만 쓰고 저장소 코드를 가져다 쓰지 않는다.

  design_calc_v2.py        v2 에서 더한 계산 (요청서 §3-3) — 커밋된 봉인 · 배열 · 시험 파일의 글자와 2026-12-08 실행 기록 넷
                           (evidence/reil_c4a_20261208/run/ 의 HEADER · STORE_A · ROWS_A · SUPERVISOR_A) 을 읽기만 한다
  design_calc_v2.out.txt   위의 출력 (시스템 파이썬 /usr/bin/python3.11 -I -B · 저장소 뿌리에서)
  check_request.py         요청서의 sha256 · 크기 · 줄 번호 · 숫자 · 시험 수 · 경우 이름 · 닫힘 대조표를 바이트와 대조한다
  check_request.out.txt    위의 출력 (COBYQA 원문 확인 포함)

v1 때의 계산 (design_calc.py — 요청서 §4-3 의 식 전체) 과 사전 등록한 봉인 바이트 둘 (expected_v2_*.json) 은 v1 의 폴더 `../reil_opts2_impl_request_20261223/` 에 그대로 있다.

다시 돌리기 (저장소 뿌리에서):
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v2_20261223/design_calc_v2.py
  python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v2_20261223/check_request.py

두 도구 모두 COBYQA 를 부르지 않는다. 식이 실제 COBYQA 와 같은지는 승인 뒤의 시험 T2 가 처음 확인한다.
check_request.py 가 틀린 요청서를 잡는지는, 한 군데씩 일부러 틀리게 바꾼 사본 23 개로 확인했다 (모두 rc 1). 그 사본은 남기지 않았다.
