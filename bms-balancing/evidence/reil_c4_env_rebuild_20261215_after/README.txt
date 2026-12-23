REIL C4-ENV 재구축 (2a) — 커밋 뒤 관측 (2026-12-23 · 요청서 v1 §3-1 의 '커밋 뒤 관측' · 원장 §204)

다시 실행하지 않고 붙인 것이다. 실행 (승인 = 원장 §203 · 커밋 1b9d75b420c923a01559f36da5caa3ef4eeb7928) 이 저장소 밖에 남긴 파일의 사본과, 주 세션이 읽기만 해서 확인한 출력이다.
실행 기록 (E2 = ../reil_c4_env_rebuild_20261215/ · 93 파일) 은 실행기가 S10 에서 직접 커밋했다 (1f8921ff58a78c23675d80686fa9bcf582996ae7 · 부모 = 승인 커밋). 이 폴더는 그 커밋 밖의 것이다.

실행이 남긴 것 (바이트 그대로 · cmp 로 확인 · <SP0> = 승인 문안의 옛 경로 문자열)
  11_after_commit.json      = <SP0>/reil_env18/11_after_commit.json (실행기 · 커밋 rc · 새 커밋 · 상태 칸 · S10 · 전체 · 디스크 판정)
  harness_precheck/*        = <SP0>/c4env18r_outer/precheck/ (하네스 precheck 1 회 · stdout = 실행기의 사전 대조 JSON · 같은 원문의 사본이 E2/00_precheck_before_t0/ 에도 있다)
  harness_run/*             = <SP0>/c4env18r_outer/run/ (하네스 run 1 회 · stdout = 실행기의 진행 기록)

주 세션이 만든 것 (main_session/ · 정본 기록이 아니라 확인 출력)
  approval_commit.txt                          승인 커밋 (다른 확인이 견주는 값)
  before_precheck.py · .out.txt                precheck 직전 확인 15 칸 (요청서 v5 §E-3 4 + 정정 기록 §2 · 2026-12-23T01:48:28Z)
                                               '다른 프로세스' 넉 줄은 공개 저장소에 올리지 않을 경로 · 번호를 빼고 이름만 남겼다 (확인 15 칸의 줄은 그대로)
  precheck.start / .end / .exit.txt            precheck 를 부른 시각 (UTC) 과 하네스 프로세스의 종료 상태
  precheck.harness.stdout / .stderr.txt        그 하네스 자신의 출력
  after_precheck.py · .out.txt                 precheck 뒤 · run 전 확인 14 칸 (⑥ identity.head 포함). 그때는 같은 내용을 셸에 바로 넣어 불렀고, 보존하려고 파일로 옮긴 뒤
                                               같은 기록에 다시 불러 같은 출력임을 확인했다 (첫 줄 '폴더 …' 한 줄만 그때 출력에 더 있다)
  run.start / .end / .exit.txt                 run 을 부른 시각 (UTC) 과 하네스 프로세스의 종료 상태
  run.harness.stdout / .stderr.txt             그 하네스 자신의 출력
  bash_tool_run_output.txt                     run 을 부른 배경 명령의 출력 파일 (종료 상태 0)
  after_run.py · .out.txt                      run 뒤 · push 전 확인 26 칸 (요청서 v5 §E-3 6 의 '정상' + 정정 기록의 종료 상태)
  after_run.first_wrong_keys.py · .out.txt     그 확인의 첫 판 — commit 아래의 칸 다섯을 맨 위에서 찾아 BAD 다섯이 나왔다. 확인 도구의 잘못이고 기록의 잘못이 아니다.
                                               고친 판은 자리를 바로잡고 칸 둘 (commit 칸 묶음 · 멈춤/보류 묶음) 을 더했다. 실행을 다시 부르지 않았다
  compare_nov_new.py · .out.txt                11 월 기록 → 이번 기록 차이표 (요청서 v1 §4-2 의 17 행) 를 저장소의 기록에서 계산한 것. 행 16 의 CPU 이름만 그때 기계에서 읽었다
                                               다시 돌리기: python3 -I compare_nov_new.py <저장소 폴더>
  probe_vs_seal_diff.out.txt                   비교용으로 만든 11 파일과 옛 봉인 11 파일을 시스템 diff 로 따로 견준 출력 (run 뒤 · 읽기만 · 실행기의 09c 와 별개)
  make_result_report.py                        결과 보고서 (docs/REIL_C4_ENV_REBUILD_RESULT_20261223.md) 를 기록에서 계산해 쓰는 도구. 기록끼리 어긋나면 쓰지 않는다
                                               다시 돌리기: python3 -I make_result_report.py <저장소 폴더> <쓸 파일> (git 객체를 읽는다 · 재구축 venv 는 보지 않는다)

이 폴더의 before_precheck.py · after_precheck.py · after_run.py 는 세션 스크래치와 <SP0> 를 읽으므로 저장소만으로는 다시 돌지 않는다 (출력이 기록이다).
