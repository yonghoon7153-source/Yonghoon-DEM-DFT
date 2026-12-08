REIL C4-A 실행 요청서 v2 의 정적 검사 기록 — 2026-12-08 · 실행 0

무엇
- docs/REIL_C4A_EXEC_REQUEST_v2_20261208.md (115,589 B · sha256 cb13b1e589a4da33e5220d300d1e51eb5a28bb9dcd1cacbe2e7014dbce216fce) — v1 (825171b2…) 의 검토
  (REIL-C4A-EXEC-v1 · agy [agy · 대조 중] ACCEPT_IF · 원장 §166) 의 조건 EXR-IF1 과 비차단 EXR-N1–N3 을 반영한 판. 바뀐 곳 = 요청서 §13 · REVIEW_DIFF_v1_v2.txt.
- 결속 블록 (c4a-binding) 의 바이트는 v1 과 같다.

파일
- check_request_v2.py   — 위 폴더 tools/check_request.py (v1 판) 의 사본을 v2 에 맞춘 것: 고정 명령 다섯 · <무자격 git> 과 <git 사전 확인> 의 env 조각 대조 · 둔 설정 일곱의 값 ·
                          <git 사전 확인> 합성 저장소 시험 (진짜 git · 원격 접속 0 · 사용자 / XDG 설정 격리 · 어긋남 여섯) · <비밀 검사> URL 계정 · API_KEY · 넓은 집합 ·
                          h1 의 STORE_A 없음 · 시계 역행 · 인용 표본에 E1 launcher 의 fetch 규칙 · 마지막 § 를 원장에서 찾는 절단 시험 (v1 판은 §163 고정이라 §164 · §165 뒤에 거짓이 됨)
- check_run.txt         — 최종 v2 바이트에서 57 / 57 OK
- check_results.json    — 같은 실행의 항목별 결과
- binding_check.txt     — 위 폴더 tools/binding.py check (v2 바이트) · 결과 OK
- mutate_binding.txt    — 위 폴더 tools/mutate_binding.py (v2 바이트) · 변이 12 · 잡힘 12
- REVIEW_DIFF_v1_v2.txt — docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md → v2 의 diff -u

한 것 · 하지 않은 것
- 실행한 것: 시스템 /usr/bin/python3.11 -I 로 검사 도구 · 요청서 §8 고정 명령의 합성 사본 · 고정 명령 <무자격 git> · <git 사전 확인> 자체 (스크래치 폴더의 합성 git 저장소에서만 —
  init · remote add · config --list · ls-remote --get-url · 원격 접속 0) · bash -n (구문만).
- 하지 않은 것: 저장소 코드 (외곽 · 판정기 · 끝 기록 작성기 v3 · launcher_a · run-a · RES-IF1 도구 · 시험 · venv python) 의 import · 실행 0 · 네트워크 0 · add_repo 0 · 실자료 0 ·
  검토자가 준 코드 실행 0 (회신 ZIP 에 코드 없음).
- 합성 시험 파일 (SP/c4a_exec/fixture/) 은 보존하지 않는다.
- 정적 검사 통과는 동작 보장이 아니다.
