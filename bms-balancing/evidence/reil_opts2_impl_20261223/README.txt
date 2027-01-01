COBYQA 옵션 v2 의 구현 (순서의 2b) 의 기록 — 요청서 v6 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md`) §7 · 정정 기록 (`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md`) · 승인은 원장 §239.
폴더 이름의 날짜는 요청서 v1 · v2 의 날짜다 (§4-2). 실제로 만든 때는 기록마다 적혀 있다.

tools/   run_stage.py (단계 실행기) · run_m8.py (M8 의 시간 상한만 28,800 s 로 바꿔 그것을 부른다 — 1저자 결정 AO1 · 원장 §246) · check_records.py (기록 확인 도구) · selftest.py (자가 시험 — 가짜 게이트와 가짜 명령) · mutate_tools.py (변이 증명) 와 뒤 둘의 출력
gates/   실행마다 직전에 부른 게이트의 보고서 원문 · 출력 · 종료 상태
m0/ m2/ m3/ m5/ m6/ m7/ m8/   기록 실행 일곱 — 저마다 한 번. start.json (띄우기 전) · stdout.log · stderr.log · end.json (끝난 뒤)
m1/      고정한 허용표 · 기대 이름 목록 · RED 기대 목록 · 시험의 바이트 (M1_before_AN1.json = 한 줄의 두 수를 고치기 앞의 것 · 원장 §244)
m4/      구현하는 동안의 개발 실행에 쓴 도구와, 판정기 v4 와 모형을 견준 것 · GREEN 앞에 잰 기계의 속도
m9/      결과 보고서를 기록에서 만드는 도구와 바뀐 코드의 차이
dev/     개발 실행 (20 번 · 60 분까지) — 판정에 쓰지 않는다. 시작하기 전에 INDEX.jsonl 에 번호를 먼저 적는다
fix_outcome/ · t2_points/   GREEN 이 남기는 기록
STOP.json   있으면 멈춘 것이다 — 그 뒤의 어떤 실행도 시작하지 않는다

자가 시험과 변이 증명은 2b 의 코드 · 재구축한 환경 · 진짜 게이트를 부르지 않는다. 다시 돌리기: /usr/bin/python3.11 -I -B bms-balancing/evidence/reil_opts2_impl_20261223/tools/selftest.py (30 s 쯤) · … mutate_tools.py (2 분쯤)
