REIL C4-ENV 새 세대 (3.11.18) 재봉인 — 커밋 뒤 관측 (2026-12-01 · 요청서 v3 §1-9 '커밋 뒤 관측' · 원장 §146)

재실행 없이 붙인 사본이다 — 실행 (승인 = 원장 §145 · 커밋 0e0e914) 이 저장소 밖에 남긴 파일을 바이트 그대로 옮겼다.
실행 기록 · 새 봉인은 실행기가 S10 에서 커밋했다 (커밋 1b0ce10433bd64e59e42fd6050cbc90ca8beb43c · 97 파일). 이 폴더는 그 커밋 밖의 것이다.

  11_after_commit.json        = <세션 스크래치>/reil_env18/11_after_commit.json (실행기 · 커밋 밖 · 커밋 rc · 새 커밋 · 변경 집합 · S10 · 전체 · 디스크 판정)
  harness_precheck/*           = <세션 스크래치>/c4env18_outer/precheck/ (하네스 precheck 1 회 · stdout = 실행기 precheck JSON)
                                 (같은 원문의 사본이 실행 기록 E/00_precheck_before_t0/ 에도 있다 — S0 가 복사)
  harness_run/*                = <세션 스크래치>/c4env18_outer/run/ (하네스 run 1 회 · stdout = 실행기 진행 기록)
  bash_tool_run_output.txt     = 하네스 run 을 부른 Claude Code Bash 도구의 배경 출력 파일 (시작 · 끝 시각 · 하네스 한 줄 · exit 0)
                                 precheck 를 부른 Bash 도구 (전경) 의 반환은 대화 기록뿐이다 — 그 줄:
                                 "harness precheck: rc=0 runner_rc=0 killed_at_limit=False sweep_complete=True found=0 elapsed=1.628s" · "harness exit=0"

파일 (크기 · sha256):
  11_after_commit.json                    957 B · 24f27ba8e6451d79a8441aee34b5a1d643ca0bf0401ebd84ef2f6902a2c8967a
  bash_tool_run_output.txt                287 B · 144c3edaeb4f2dc33b677c81e27f60c2a68b6dcb4854b7bccf363c715b2044f0
  harness_precheck/outer_return.json     5700 B · 6716f61a0c8372a351d111885a089ce9b607990ded1543b486be7f873a8b50c7
  harness_precheck/stderr.log               0 B · e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  harness_precheck/stdout.log            5774 B · fc685cf668227dcee758ffbff1e543b521d42bfd031cbcc8db294d6c62ac7544
  harness_run/outer_return.json          5693 B · 7e2b6508cf2e02551cc9dd021ce0ac8a9b284d47ef4122b289d506c128760434
  harness_run/stderr.log                    0 B · e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  harness_run/stdout.log                 2430 B · c6c42a564ca86780f1790294dba23ef41d376d6ea1a75f9e9a514977a4a261cb

한계 (요청서 §1-9 그대로): 각 파일은 자기 뒤의 쓰기 · 반환을 증명하지 않는다. 11_after_commit.json 의 끝 시각 · 판정은 마지막 du 뒤의 값이다
(snapshot_note). 디스크 값은 표본 최대이고 연속 peak 가 아니다. 이 사본을 만든 뒤 재실행은 없다.
