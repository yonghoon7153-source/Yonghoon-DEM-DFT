REIL C4-ENV 재구축 (REIL-C4ENV-REBUILD · 2a) — CE 정정 세대 (요청서 v3 의 대상) 의 합성 시험 근거 폴더 (2026-12-16 · 원장 §188 · §189 Y1–Y4 ·
검토 reviews/review_reil_c4_env_rebuild_20261215/ 의 Codex REVISION_REQUIRED · agy ACCEPT_IF [agy · 대조 중])
(evidence/reil_c4_env_rebuild_selftest_20261216/ — §189 의 이름. 하위 작업이 세션 스크래치에서 만들고 (1–14) 주 세션이 기록 실행 (15) 뒤 요청 커밋에 옮겼다 (원장 §190) ·
 주 세션이 이 README 에서 고친 곳 = 이 머리말 · 아래 '대상 코드' 의 주 세션 줄 · 6-2 의 명령 꼴 덧줄과 결과 표 · 14 의 주 세션 파일 · 15 — 나머지는 하위 작업의 글 그대로)

이 폴더의 시험은 모두 합성이다: 임시 git 저장소 (샌드박스) · 가짜 단계 명령 (/usr/bin/python3.11 -I -c …) · 가짜 11 월 RECORD · 가짜 설치 영역 · 저장소 밖 임시 폴더.
venv · pip · 내려받기 · 설치 · emit · check · 게이트 실행 · precheck · 재구축 실행 · 네트워크 · REIL 자료 · util_LFP · COMSOL 은 0 이다.
진짜 SP₀ (/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad) 는 만들지 않았다 — 하네스는 늘 샌드박스 cfg 로만 불렀고
(sandbox_lib.harness 가 cfg 의 sp · outer 를 글자로도 실제 경로로도 샌드박스 뿌리 아래인지 · SP₀ 가 아닌지 확인), 실행기는 샌드박스 plan 을 품은 래퍼
(run_wrapper.py · main(argv, plan=…)) 로만 불렀다. 모든 시험 함수 · 하네스 · 실행기 직접 호출 앞뒤로 SP₀ 가 없는지 보고 생기면 즉시 멈추게 했다
(os._exit 99 · 한 번도 없었음). 이 작업의 끝에도 SP₀ 없음을 확인했다 (아래 13).
저장소는 읽기만 했다 (거울 사본 · 고정값 대조 · HEAD · git show f66aa5dd · 이 작업이 저장소에 부른 git 읽기는 모두 --no-optional-locks). 저장소에서 바꾼 것은
실행기 · 하네스 두 파일뿐이다 (작업트리 · 미커밋 · git add · commit · stash · reset 0 · .gitattributes 0). 샌드박스 git 은 로컬 commit.gpgsign=false 다 (T9c 만
샌드박스 저장소 설정에 가짜 ssh 서명기를 둔다 — 전역 서명 도구를 부르지 않음). 진짜 환경 변수 값은 파일에 옮기지 않았다 (자식 env = PATH · HOME · LANG +
가짜 시험 값 · meta 에는 이름만 · TMPDIR 은 표지만).
해석기: /usr/bin/python3.11 (CPython 3.11.18 · -I -B · 시험 출력 머리줄에 isolated 1 · dont_write_bytecode True). S0 의 읽기 대조 (interpreter · dpkg-query ·
dpkg -V · ensurepip 묶음 · 소스 sha) 와 대조기 bundled 모드는 앞 세대처럼 진짜 시스템을 읽기만 한다 — 이 컨테이너 값이 운영 고정값과 같아 샌드박스 precheck 가 통과한다.

이 폴더는 세 차례 작업이다: 1 차 (CE 정정 · 1–9) · 2 차 (본 세션 검토 S10-P2 · P2b · P3 · P4 · PC-1 · 4-2) · 3 차 (주 세션 결정 D-a · D-b · D-c · 4-3).
지금 남은 기록은 모두 3 차 최종 코드 · 3 차 시험 기준이다 (앞 차례에 그때 코드 · 시험으로 만든 기록은 _superseded/ 로 옮김 · 4-2 · 4-3 · red_repro_v2 ·
red_repro_v2_final 은 v2 대상이고 부르는 스크립트 (repro_ce_findings · sandbox_lib) 가 그대로라 그대로).

대상 코드 (3 차 최종 · 이 시험의 3 차 기록 실행은 모두 HEAD 39c3ef9dcefe885cbbd467ac249d841fc0ff8b5c 에서 · 그때 실행기는 미커밋 작업트리 파일):
  bms-balancing/scripts/reil_c4_env_rebuild_run.py      sha256 81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3 (116,307 B · 1,583 줄)
  bms-balancing/scripts/reil_c4_env_rebuild_harness.py  sha256 55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e (23,819 B · 410 줄 · 1 차 그대로)
  (보존 커밋 둘 — 모두 주 세션이 만듦 · 실행 승인 아님 · 이 시험 기록 밖 (이 작업은 커밋 · push 0):
   aefc9cc2c7cee7d89af1357daf089006d6d8b870 = Stop 훅 보존용 · 부모 0353801 · 1 차 최종 두 파일 (실행기 3c6c583d… · 하네스 55e48f5c…) — 2 차의 시작점.
   39c3ef9dcefe885cbbd467ac249d841fc0ff8b5c = 부모 aefc9cc2 · 2 차 최종 실행기 (f637b8d1… · blob c2957559…) 한 파일 · push 됨 — 3 차의 시작점 (Stop 훅 보존용 ·
   실행 승인 아님). 1 차 기록 실행은 HEAD 0353801456d4906ecafb734bda8e27c16ac3fa08 · 2 차는 aefc9cc2 에서였다.)
  (주 세션 줄: 하위 작업이 끝난 뒤 주 세션이 보존 커밋 7689ffb3f0386e240f57396c1d793fc6206eabd8 (부모 39c3ef9d · 3 차 최종 실행기 81b8c414… 한 파일 · 주 세션 기록 실행 전
   보존 · 요청 커밋 아님 · 실행 승인 아님) 을 만들었다. 주 세션 기록 (15) 은 모두 이 HEAD 에서 · 그때 두 파일은 커밋된 바이트 (작업트리 = HEAD blob · meta 에 잰 값).)
바탕 (고치기 전 = 요청서 v2 의 대상 · 요청 커밋 f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9 의 blob · 앞 세대 근거 …_selftest_20261215/ 의 대상과 같은 바이트):
  실행기 8f8262b7e928a092dbcd3410970cd231f1fa23150418f82249a671fde615e8f5 (69,412 B · 954 줄) · 하네스 19c3e75233fdeec8ffbfa124dbde3c34e892339af3f662dd24b9d0147f868ee8 (13,951 B · 243 줄)
부르는 고정 도구 (고치지 않음 · 각 meta 에 전체 sha · 끝에 다시 확인): K b7458055… · Pf 408afc4b… · G ad0e38d5… · env_profile 83b0d836…
고친 내용의 원문 diff (3 차 최종 · v2 대비): rebuild_run_vs_v2.diff (+827 −198 · 99,880 B · sha256 e76e035e…) · rebuild_harness_vs_v2.diff (+201 −34 · 19,396 B · sha256 47be128a… — 하네스가 그대로라 1 차 · 2 차 것과 바이트가 같다) — 각 .meta.txt 에 두 입력 · 출력 sha.
(+ · − 수는 머리 두 줄 포함. 3 차가 2 차 최종 (39c3ef9d 의 blob) 에서 바꾼 것은 실행기 +26 −14 줄 — git diff 39c3ef9d -- <실행기> 로 볼 수 있다 · 따로 파일로 두지 않음.)
(개발 점검: patch 로 v2 바이트에 diff 를 대면 작업트리 바이트와 같다 — 두 파일 모두 · 기록 밖 · 3 차 최종 diff 로 한 번 더 · 같음 · _devtmp/patchcheck3.)

1. RED — 재현 시험을 먼저 쓰고 고치기 전 코드 (v2 실행기 · 하네스 — git show f66aa5dd 바이트의 샌드박스 사본) 로 돌림 (CLAUDE.md 규율 2 · /finding)
   - red_repro_v2.*       : repro_ce_findings.py 첫 판 (1d453edb… = red_repro_v2_repro_ce_findings.py · 그때의 sandbox_lib = red_repro_v2_sandbox_lib.py 2f3f238a… =
                            지금 판과 같음) --target v2 → 0 / 49 PASS (rc 1 · stderr 0 B · 01:51:02Z → 01:51:58Z) — 49 모두 이름 붙은 FAIL.
   - red_repro_v2_final.* : 지금 판 (ad2eb06f…) --target v2 → 0 / 49 PASS (rc 1 · stderr 0 B · 03:14:53Z → 03:15:51Z) — 49 모두 이름 붙은 FAIL (UNREACHED · 예외 0).
                            첫 RED 뒤 시험을 바꿔서 (아래 7 의 '시험 고침') 지금 판으로 다시 기록했다 — 두 기록 다 둔다.
   - v2 가 틀린 모습 (red_repro_v2_final 각 줄 끝):
     R-B1a · b   남의 E2 (이미 있음 · 생성 충돌) 에 STOP.json · 10_end · 10_porcelain_end 를 쓰고 커밋 (new_commits=1)
     R-B1c · d   만든 뒤 E2 · R 을 바꿔치기해도 바꿔 넣은 폴더에 쓰고 커밋 (rc 0)
     R-B2a · b · e · g · i   링크 · 저장소 안 · '..' · 경쟁 대상 쪽에 sp 를 만듦 (rc 0)
     R-B2c · d · f · h       precheck 뒤 부모가 링크 · 저장소 안 · '..' 여도 그대로 진행 (rc 0)
     R-B2j       R 을 만드는 순간의 링크 대상에 R 을 만듦 (P2/sp = ['reil_env18']) · E2 생김 · 실행기는 FileNotFoundError 예외로 끝남 (통제된 rc 아님)
     R-B3a–h · j precheck 폴더의 남는 파일 · 빠진 파일 · 링크 · 바뀐 stdout · 하네스 sha · identity 위조 · 하드링크 · argv · FIFO 를 모두 받아들임 (rc 0 · R-B3j 는 rc 1) ·
                 E2 · R 생김 · 이름 붙은 사유 없음
     R-B3i       사본 = 대조 뒤 바뀐 바이트 (copy 7663d258… ≠ 바깥 반환 501064c8…)
     R-B4a–i     해시 없는 RECORD 줄 (끊긴 링크 · 같은 바이트 링크 · 폴더 · 없음 · 시험 도구 영역 · RECORD 링크 · '..' · 중간 링크 · 자기 줄) 을 보지 않음 (09e 없음 · rc 0)
     R-B5a       남은 시간 < 5 s 인데 git add 를 함 · 실제 index 에 스테이지가 남음
     R-B5b       커밋 직전 남이 스테이지한 범위 밖 파일이 커밋에 듦 (61 ≠ 60)
     R-B5c · d   게시 직전 · 직후 HEAD 이동을 잡지 못함 (rc 0)
     R-IF1a · b · d · e   git diff · 전체 git status · dpkg-query · dpkg -V 의 rc ≠ 0 에도 precheck rc 0
     R-IF1c · f  S10 의 전체 git status 실패 · du 부분 합 (rc 1) 에도 rc 0
     R-IF1g      실행기 git 56 회 가운데 --no-optional-locks 없는 호출이 있음 (출력은 앞 3 줄만 적는다)
     R-IF2a      하네스 준비 4 s 지연 (상한 5 s) → 시작부터 반환까지 9.06 s
     R-IF2b      첫 표본 뒤에만 보인 자손 → rc 0
     R-IF2c      자식 Popen 3 s 지연 (배정 5 s) → 시작 기록부터 끝까지 8.05 s
     R-N1b       하네스 mkdir OSError → PermissionError traceback
     R-N1c       RECORD 밖 수 False · 0.0 을 0 으로 통과 (rc 0)
   - (기록 밖 개발 실행: --target v2 전체 1 회 (dev1 · 0 / 49 · 같은 이름 붙은 FAIL) · 바꾼 시험 3 의 v2 확인 1 회 (dev6 · R-B5b · R-B2a · R-B3a → 0 / 3) — 원문은 두지 않았다.)

2. 고침 (Y2 의 '고침' 가운데 코드 몫 · 함수 이름은 실행기 run / 하네스 HAR · 두 파일의 docstring '(v3 판 …)' 단락에 같은 내용)
   - CE-B1 소유: R · E2 는 이번 호출의 배타적 mkdir 로만 만들고 (Run.own — 이미 있으면 소유 아님) 직후 lstat 정체 (st_dev, st_ino) 를 적는다. 그 뒤 쓰기 · STOP.json ·
     자식 시작 · S10 진입 · git 단계마다 정체를 다시 본다 (Run.require_owned). 소유 전 실패 → R · E2 · 저장소 쓰기 0 · stderr 만 · rc 2 (NotOwned) · 소유 뒤 정체를
     잃음 → 더 쓰지 않고 S10 없이 rc 3 (IdentityLost — BaseException 이라 중간의 except Exception 이 삼키지 않는다).
   - CE-B2 조상: 하네스 (ancestor_problem · refusal · open_dir · make_out) 와 실행기 (sp_parent_problem) 가 '/' 부터 SP₀ 의 부모까지 조상마다 lstat (링크 아닌 폴더) ·
     realpath(부모) = 고정 문자열 · 부모가 저장소 밖을 본다. 하네스 출력 폴더와 실행기의 R 은 '/' 부터 O_NOFOLLOW | O_DIRECTORY 로 연 부모 fd 기준으로 만든다
     (mkdir(dir_fd) · 확인 뒤 조상이 링크로 바뀌면 열기가 실패 → rc 2 · 실행기는 경로 정체 대조 → rc 3).
   - CE-B3 precheck 사본: read_precheck · precheck_record_problems · s0. 폴더 = 정확히 셋 · 각각 lstat 일반 파일 · 링크 수 1 · O_NOFOLLOW | O_NONBLOCK 로 연 fd 의
     fstat = lstat · 바깥 반환의 kind · mode · rc (형까지 · strict_same) · argv · cwd · 시작 스크립트 sha · 하네스 sha · 로그 크기 · sha · precheck stdout 의 identity
     (요청서 경로 · sha · 요청 커밋 · 승인 커밋 · 승인 블록 sha · 실행기 sha) 를 대조한 뒤에만 E2 를 만들고, 사본 = 대조한 그 바이트 (x 모드 · 다시 읽어 sha).
     하네스는 바깥 반환에 argv · cwd · runner_sha256_at_launch · harness_sha256 · 로그 크기 · sha (로그를 닫은 뒤 fd 기준으로 다시 읽음) 를 적는다.
   - CE-B4 해시 없는 RECORD 줄: 새 단계 S9e (hashless_rows · hashless_problem · 표 E2/09e_hashless_rows.json · 계획의 install_areas = 과학 site-packages · 시험 도구
     --target). RECORD 마다 해시가 빈 줄 (pyc · 자기 줄 포함 · 건너뛰는 줄 없음) 이 영역 안 ('..' · 절대 경로 · 빈 조각 없음) 의 링크 아닌 일반 파일인지
     (중간 폴더도 O_NOFOLLOW) · RECORD 자체도 O_NOFOLLOW 로 읽는다. 어긋나면 09e 에서 첫 원인.
   - CE-B5 S10 (commit_e2): index 를 바꾸는 단계와 그 앞 조회마다 바로 앞에서 남은 시간을 다시 잰다 (guard). 커밋 = 격리 index (R/tmp/s10_index ·
     read-tree <기대 HEAD>) 에 add -f -- E2 → 스테이지 = E2 · blob = 디스크 → write-tree → commit-tree -p <기대 HEAD> (commit.gpgsign 이 true 면 -S) → 게시 전 대조
     (변경 집합 = E2 · blob = 스테이지) → update-ref <가지> <새> <기대 HEAD> (CAS) → 실제 index 는 E2 경로만 reset -q <새> -- E2 → HEAD = 새 커밋 확인.
     남의 스테이지는 커밋에 들지 않고 그대로 남는다. plumbing 이라 commit 훅은 돌지 않는다 (T26c).
   - CE-IF1: checks 의 need() — rev-parse · 원장 git show · 보호 경로 git diff --name-only (요청 커밋 → HEAD) · 전체 git status · log -S 는 rc 0 이어야 한다
     (실패를 '바뀐 경로 0' · '변경 0' 으로 보지 않음) · git diff --cached -z · 보호 경로 git status 의 rc 확인 (V3-N2 그대로) · dpkg-query · dpkg -V 는 rc 0 과 기대
     출력 둘 다 (dpkg -V 는 11 월 기록 rc 0) · du 는 rc 와 엄격한 꼴 · 승인 sha 대조의 git show 도 Run.git (--no-optional-locks · rc 0 일 때만 sha). S10 의 전체
     git status 도 rc 를 본다. 실패는 precheck · S0 에서 문제로, 그 뒤에는 첫 원인으로.
   - CE-IF2: 하네스 main 의 첫 줄에서 t_start 를 잡고 (준비 시간이 상한에서 빠짐) 실행기 대기 = Popen 바로 뒤 다시 잰 남은 몫 (없으면 시작하지 않고 rc 2) ·
     바깥 반환 t_rel 여섯 (준비 끝 · 실행기 시작 · 종료 시도 · 실행기 끝남 · 정리 끝 · 반환 직전) · 정리의 모든 표본에서 본 자손을 모음 (sweep.seen → 126).
     실행기 child 도 자식 대기를 Popen 뒤에 다시 잰다.
   - agy CE-N1 ②: 하네스가 SP₀ · 출력 폴더 · run/ 을 만들다 OSError → 사유 한 줄 · rc 2 (traceback 아님).
   - agy CE-N1 ③: K records 보고의 RECORD 밖 수는 type(k) is int and k == 0 일 때만 0.
   - Codex CE-N1 (변이 증명 판정식): 아래 6 — 사례 ID 마다 PASS · FAIL · UNREACHED · '잡힘' = rc 1 이고 기대 사례가 모두 PASS 아님 · 실행된 FAIL 과 UNREACHED 를 따로 ·
     없는 경로를 겨눈 변이 (N35) 를 있는 파일로 다시 겨눔.
   - Codex CE-N2 (문구): 실행기 docstring 의 x 모드 범위를 '이 실행기가 직접 만드는 기록 파일' 로 좁혀 적음 (위임 도구 · 자식 단계가 경로로 쓰는 것은 x 모드
     아님 — 그 바이트는 S9 · S10 대조가 본다). 동작 변화 없음 (시험 없음 — 9).
   - §189 이름 · 계획: request_rel = docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md (아직 없는 파일) · guarded 에 …_selftest_20261216 더함 (…_20261215 유지) ·
     보호 파일에 재구축 요청서 v1 (eff01804…) · v2 (5ac9a109…) 더함. TRAILER · BLOCK_SHA_KEYS (6) · 경로 (R · PR · SP₀ · E2 · …_after) · 고정 도구 sha 는 그대로.
   - 고치지 않음: agy CE-N1 ④ (TRAILER 의 세션 URL — 재현 안 됨 · §189 Y2).
   - 이 작업 밖 (요청서 v3 문서 몫 · 주 세션): agy CE-IF1 [A] 승인 문안 확정 · CE-IF2 ① [A] 울타리 문자열 0 → 1 확인 절차 · Codex CE-N2 의 수집 주체 문구.

3. GREEN (최종 코드 = 3 차 · 실행기 81b8c414… · 하네스 55e48f5c… · HEAD 39c3ef9d · 2026-12-16)
   - green_repro_new.* : repro_ce_findings.py --target new → 49 / 49 PASS (rc 0 · stderr 0 B · 09:26:10Z → 09:26:58Z).
   - selftest_runner.* : 샌드박스 자체 시험 150 / 150 PASS (FAIL 0 · UNREACHED 0 · 예외 0 · rc 0 · stderr 0 B · 184.1 s · 09:27:02Z → 09:30:11Z) —
     앞 세대 74 사례 모두 (재현 시험 R-N1 · R-N2a–d · R-N3a–b · R-W1 포함) + 이 세대의 재현 시험 49 (새 대상) + 1 차 새 사례 14 + 2 차 새 사례 11 +
     3 차 새 사례 2 (아래 7).
   - (1 차 최종 코드 3c6c583d… 의 GREEN 기록 — 49 / 49 · 137 / 137 (165.1 s) — 은 _superseded/r1_3c6c583d_* 로, 2 차 최종 코드 f637b8d1… 의 GREEN 기록 —
     49 / 49 · 148 / 148 (182.7 s) — 은 _superseded/r2_f637b8d1_* 로 옮겼다 · 4-2 · 4-3.)
   - (기록 밖 개발 실행은 12.)

4. 자체 검토가 찾은 것 — 목록 밖 새 발견 (S10-P1 · 이 작업의 고친 코드에서 · v2 에는 이 꼴이 없다)
   - 증상: 고친 첫 판 (실행기 831ed5ce… · 1,459 줄) 은 게시 (update-ref) 뒤의 두 단계 — 실제 index 의 E2 맞춤 (reset) 과 HEAD 확인 — 에도 '5 s 미만이면 시작하지
     않음' 을 걸었다. update-ref 와 reset 사이에 남은 몫이 5 s 아래로 내려가면 가지에는 E2 가 있는데 실제 index 에는 없어 'E2 삭제' 가 스테이지된 채 남는다
     (다음에 누가 평범하게 git commit 하면 E2 가 지워진다). v2 는 git commit 한 번이라 이 틈이 없었다 — 그래서 v2 에서 RED 가 아니라 고치기 전 판에서 RED.
   - RED: red_t75_prefix.* — selftest_runner.py --code-root <거울> --only T75a,T75b → 0 / 2 PASS (FAIL 2 · UNREACHED 0 · rc 1 · stderr 0 B · 09:23:26Z → 09:23:41Z ·
     3 차의 selftest_runner 로 다시 기록 — 1 차 기록 (04:19:12Z) · 2 차 기록 (08:19:51Z) 도 같은 0 / 2 · 각각 _superseded/r1_3c6c583d_red_t75_prefix.* ·
     _superseded/r2_f637b8d1_red_t75_prefix.*).
     T75a: 남은 몫 5–10 s 에서 게시함 (update-ref · reset 이 돌고 rc 0). T75b: 게시 (update-ref rc 0) 뒤 'S10 또는 전체 배정이 5 s 미만 남음 (4.41 s · git reset 앞)'
     으로 reset 을 건너뜀 → 실제 index 에 E2 파일마다 'D ' (git status) · rc 1.
     (그 실행기 = make_prefix_mirror.py t75 가 보존 커밋 aefc9cc2 의 실행기 (= 1 차 최종 3c6c583d…) 에서 자체 검토 고침 7 곳만 거꾸로 되돌린 거울 (이 폴더 밖 ·
     다시 만들 수 있음) · sha 831ed5ce… 와 바이트까지 같을 때만 씀 — 같음 · stdout 머리줄의 실행기 sha 가 831ed5ce… · meta 의 'in 실행기' 줄은 저장소 작업트리
     (기록 때의 고친 판 — 3 차 81b8c414…) 의 sha 다. 1 차 때는 작업트리에서 되돌렸고, 따로 v2 바이트 + 옛 diff 로 다시 만든 것과도 바이트가 같았다 (기록 밖).)
     (기록 밖 개발 실행 dev11 — 같은 두 사례를 고치기 전 작업트리 실행기로: 0 / 2 · T75a rc 0 게시함 · T75b reset 건너뜀 (4.43 s) → 실제 index 에 E2 의 'D ' 줄.)
   - 고침: guard(name, need) — 게시 (update-ref) 는 게시 뒤 두 단계 몫까지 10 s 가 남았을 때만 · 게시한 뒤의 reset · rev-parse 는 시간으로 건너뛰지 않음
     (need=None · 정체 확인 CE-B1 은 그대로). 시험 T75a · T75b · 변이 X59 · X60 · X61 (+ M05 · X36 · X42 의 기대에 T75a · T75b 더함).
   - 이 발견 때문에 기록 한 벌을 다시 만들었다: 고치기 전 판으로 만든 기록 (red_repro_v2_final · green_repro_new · selftest_runner · 두 diff · 중단한 변이 A
     (RM0 135 / 135 · M01 · M02 까지)) 은 기록 밖 (_superseded/ · 이 폴더 밖) 으로 옮기고, 고친 판으로 처음부터 다시 기록했다.

4-2. 2 차 — 본 세션 검토 (S10-P2 · P2b · P3 · P4 · PC-1 · 2026-12-16): RED → 고침 → GREEN → 변이
   - 바탕 (고치기 전 판): 1 차 최종 코드 = 실행기 3c6c583d… · 하네스 55e48f5c… = 보존 커밋 aefc9cc2c7cee7d89af1357daf089006d6d8b870 (부모 0353801 · 두 파일만) 의
     blob. 이 커밋은 주 세션이 Stop 훅 때문에 만든 보존용 커밋이다 — 실행 승인 아님 · 이 시험 기록 밖 (이 작업은 커밋 · push 0). 2 차의 HEAD · index 대조는 이
     커밋을 시작점으로 한다.
   - 항목 (본 세션 검토 원문의 이름):
     S10-P2  게시 뒤 git 의 timeout 이 Run.left() (배정 끝이면 최소 1 s) 였다 → 계획 post_publish_timeout_s = 15.0 · 게시 뒤 git 넷 (가지 읽기 · reset ·
             rev-parse HEAD · 관측 diff --cached) 에 그 timeout · 시간으로 건너뛰지 않음 · 고정 관계 60 ≥ 2 × 15 + 10 (T27c).
     S10-P2b update-ref 가 끊기거나 rc ≠ 0 이면 '게시 0' 으로 보았다 (가지는 옮겨졌을 수 있다) → 가지 값 (rev-parse --verify -q · 고정 timeout) 으로 판정:
             = 새 커밋 → 게시됨 (new_commit 참 · publish_check) → 실제 index 맞춤 · HEAD 확인 → 첫 원인 (fail-closed · 10 의 설계 선택) · = 기대 HEAD → 게시 0 (앞과
             같음) · 그 밖 · 못 읽음 → '가지가 움직였거나 알 수 없음' 으로 멈춤 · reset 0.
     S10-P3  게시 뒤 단계가 require_owned 로 막혀, 게시 직후 정체를 잃으면 실제 index 를 맞추지 않고 rc 3 · stderr 는 '커밋 없이' (틀린 말) → 게시 뒤 단계는
             소유 정체로 막지 않음 (쓰기만 막음) · Run.published · Run.index_aligned · rc 3 의 stderr (rc3_message) = 게시 여부 · sha · 가지 · 맞춤 여부.
     S10-P4  게시 뒤 reset 실패 · 끊김의 첫 원인에 '게시됐다' 도 손 맞춤도 없었다 → 첫 원인과 stderr 에 '커밋 <sha> 은 가지 … 에 게시됐다 · 손으로: git reset -q
             HEAD -- <E2>' (reset 의 어떤 예외든).
     PC-1    precheck 의 대조 중 예외 (예: source_sha 의 파일이 없음) 가 traceback · rc 1 · stdout 빈 채였다 → JSON 하나 (mode precheck · '사전 대조 중 예외 —
             <이름>: <내용> (통제된 거부 · 쓰기 0)') · rc 2. run 의 같은 예외 (S0 · E2 소유 전) 는 전처럼 rc 2 이고, 그 stderr 줄에 '· 원인: <예외 이름 · 내용>'.
   - RED (기록 · 고치기 전 판 = aefc9cc2 blob 의 거울 · make_prefix_mirror.py s10p2 — 실행기 3c6c583d… · 하네스 55e48f5c… 와 바이트까지 같을 때만 씀 · 3 차의
     selftest_runner 로 다시 기록 — 2 차 기록 (08:19:40Z · 08:19:50Z · 같은 0 / 11 · 0 / 2) 은 _superseded/r2_f637b8d1_red_{s10p2_prefix,pc1_v2}.*):
     red_s10p2_prefix.* : selftest_runner.py --code-root <거울> --only T27c,T76a,T76b,T77a,T77b,T77c,T78,T79a,T79b,T80a,T80b → 0 / 11 PASS (FAIL 11 · UNREACHED 0 · 예외 0 · rc 1 · stderr 0 B · 10.0 s · 09:23:14Z → 09:23:25Z). stdout 머리줄의 실행기 sha = 3c6c583d… ·
                          하네스 55e48f5c… (거울 = 보존 커밋 바이트). 이름 붙은 사유 (FAIL 줄 끝): T27c post_publish_timeout_s=None · T76a update-ref 뒤 git =
                          [('reset', 1.0)] (Run.left() 의 최소 1 s) · rc 126 · T76b 첫 원인 'git reset timeout — 끊음' (실제 index 에 'D ') · T77a 'git commit
                          게시 실패 (update-ref rc 1 …) — 새 커밋은 가지에 없다' · T77b 'git update-ref timeout — 끊음' — 둘 다 가지는 새 커밋인데 맞춤 0 (diff
                          --cached 에 E2 경로 = 실제 index 에 E2 삭제가 스테이지됨 · update-ref 뒤 git 0 · 2 차 README 는 T77b 사유를 T77a 와 같다고 적었다 —
                          고쳐 씀) · T77c 같은 '게시 실패' ('알 수 없다' 아님) · T78 rc 3 ·
                          실제 index 에 E2 'D ' · stderr '… S10 · 커밋 없이 멈춘다 (rc 3): S10 git reset 앞 …' · T79a 'CmdFailed: git reset 실패 (rc 1)' (안내 0) ·
                          T79b 'git reset timeout — 끊음' (안내 0) — 둘 다 'D ' 61 줄 · 안내대로 하면 깨끗 · T80a rc 1 · stdout 빈 · traceback
                          (FileNotFoundError) · T80b rc 2 줄에 원인 없음.
     red_pc1_v2.*       : 같은 두 PC-1 사례를 v2 (f66aa5dd) 거울에서 → 0 / 2 PASS (FAIL 2 · rc 1 · stderr 0 B · 0.8 s · 09:23:25Z → 09:23:26Z) — PC-1 은 v2 에도
                          있다: T80a precheck rc 1 · stdout 빈 · traceback · T80b run rc 2 이지만 stderr 는 traceback 뿐 (이름 붙은 rc 2 줄 0 — v2 에는 소유 줄이 없다).
   - 고침: 실행기만 (하네스 55e48f5c… 그대로). 2 의 표와 같은 꼴로:
     | 항목 | 고친 자리 (실행기) |
     | S10-P2 | production_plan "post_publish_timeout_s": 15.0 · commit_e2 의 step(…, post=True) (게시 뒤: guard 없음 · timeout = 15 s) · branch_value (timeout = 15 s) ·
                관측 run.git(…, timeout=15 s) · s10 의 after.commit.post_publish_timeout_s |
     | S10-P2b | commit_e2 update-ref 의 CmdFailed · GitTimeout (새 예외 · RuntimeError 아래) → branch_value → publish_check · 세 갈래 · 길 B 의 마지막 첫 원인 |
     | S10-P3 | step(post=True) 는 require_owned 를 부르지 않음 · Run.published · Run.index_aligned · rc3_message · main 의 IdentityLost 가지 · 클래스 · s10 · main docstring |
     | S10-P4 | reset 의 except Exception → index_aligned False · 안내 문구 (sha · 안내를 앞에 — 첫 원인은 300 자에서 자른다) · stderr print · raise |
     | PC-1 | main precheck: checks(run) 를 try/except Exception → JSON (info · identity null · runner_sha256 · t0_utc) · rc 2 · run: cause = 예외 원문 → rc 2 줄 끝 |
     실행기 3c6c583d… (103,720 B · 1,465 줄) → f637b8d1… (114,445 B · 1,571 줄). diff 는 v2 대비만 만든다 (rebuild_run_vs_v2.diff) — 1 차 대비는 git diff aefc9cc2 -- <실행기> 로 볼 수 있다.
   - GREEN (2 차 최종 코드 f637b8d1… 의 기록 · 3 차에서 _superseded/r2_f637b8d1_* 로 옮김): green_repro_new 49 / 49 PASS (rc 0 · stderr 0 B · 08:20:15Z → 08:21:04Z) ·
     selftest_runner 148 / 148 PASS (FAIL 0 · UNREACHED 0 · 예외 0 · rc 0 · stderr 0 B · 182.7 s · 08:21:04Z → 08:24:11Z) · 두 diff (실행기 +815 −198 · 98,006 B ·
     24d3b580… · 하네스 47be128a…). 지금 남은 GREEN 기록은 3 차 최종 코드의 것 (3 · 4-3).
   - 1 차 기록 가운데 1 차 최종 코드 (3c6c583d…) 로 만든 것은 _superseded/ 로 옮겼다 (r1_3c6c583d_ 접두 · 이 폴더 밖): green_repro_new · selftest_runner ·
     mutation_proof_A · B · C (+ _summary.json) · 두 diff (+ meta) · red_t75_prefix (그때의 selftest_runner 로 만든 것 — 2 차 판으로 다시 기록 · 3 차에 또 다시 · 4). 남긴 1 차
     기록: red_repro_v2.* · red_repro_v2_final.* (repro_ce_findings.py · sandbox_lib.py 가 그대로라 다시 만들지 않음 — 그 meta 의 selftest_runner ·
     mutation_proof_runner · run_logged sha 는 1 차 판이고, 그 기록은 그 셋을 부르지 않는다).
   - 시험 (새 사례 11 · 7 에 목록): T27c · T76a · T76b · T77a · T77b · T77c · T78 · T79a · T79b · T80a · T80b. 기록 전 개발 중 시험 고침 (12): T78 의 'D ' 세기를
     git status 앞 글자 대신 diff --cached --diff-filter=D 로 (L.git 이 출력 앞 공백을 지워 첫 줄 ' D' (작업트리에서만 지움) 가 'D ' 로 보였다 — 고친 코드에서
     T78 이 시험 쪽 잘못으로 FAIL · dev15) · T77a · T77b 에 감시 log 판정 (update-ref 뒤 git 넷의 차례 · timeout 15 s — X64 가 잡히게) 을 더함.
   - 변이 (X62–X78 · 자리 옮김 M19 · X42 · X60 · X61 · 6): 전체 기록 실행은 주 세션 몫 (6 의 자리) · 이 작업은 개발 점검만 (12 · dev23 · dev24 · dev25 — 변이 실행 70 번 (서로 다른 변이 60 = 2 차 17 + 1 차 43) · 잡힘 70 / 70 · 기대 사례 (실행 × 사례) 124 = 실행된 FAIL 124 +
     UNREACHED 0 · 3 차에서 X63–X67 · X69 · X71 의 기대를 고침 — 4-3).

4-3. 3 차 — 주 세션 결정 D-a · D-b · D-c (2026-12-16 · 2 차 보고 뒤): RED → 고침 → GREEN → 변이
   - 바탕 (고치기 전 판): 2 차 최종 코드 = 실행기 f637b8d1… (114,445 B · 1,571 줄) · 하네스 55e48f5c… = 보존 커밋 39c3ef9dcefe885cbbd467ac249d841fc0ff8b5c
     (부모 aefc9cc2 · 실행기 한 파일 · blob c2957559… · push 됨) 의 바이트. 이 커밋도 주 세션이 Stop 훅 때문에 만든 보존용이다 — 실행 승인 아님 · 이 시험
     기록 밖 (이 작업은 커밋 · push 0). 3 차의 HEAD · index 대조는 이 커밋을 시작점으로 한다 (08:35:11Z: HEAD = origin = 39c3ef9d · 작업트리 깨끗 ·
     .git/index 3,077,886 B · sha256 016d7cbc6f21f1d6… · mtime 08:34:24.869Z).
   - 결정 (주 세션 · 요지):
     D-a  길 B (update-ref 가 rc ≠ 0 · 끊김 · 그리고 가지 = 새 커밋) 는 관측 diff --cached 를 부르지 않고 commit.real_index_staged_after = 표지
          '생략 — 길 B (게시 뒤 git 셋 이내 · T27c)'. 불변식: 게시 뒤 git 은 어느 길에서도 셋 이하 (A: reset · rev-parse HEAD · 관측 / B: 가지 읽기 · reset ·
          rev-parse HEAD / 알 수 없음 · 게시 0: 가지 읽기 하나 / reset 실패: reset 에서 멈춤) → 하네스 여유 60 ≥ 3 × 15 + 10 = 55 (T27c). T = 15.0 ·
          하네스 상한 1,860 그대로 (하네스 바이트 그대로). '≥ 2 × 15 + 10 … 4 × 15 — 그 최악은 README §10' 문구를 고쳐 씀 (10 도 고쳐 씀).
     D-b  길 B 는 rc 1 fail-closed 그대로 (X68 · T77a · T77b 의 그 판정 그대로 · 10).
     D-c  branch_value 가 run.git 의 OSError 도 잡아 (None, 'OSError …') → '알 수 없음' 길 · Run.published 를 둠. 앞 판은 OSError 가 Run.published None 인 채
          올라가, 정체를 잃은 rc 3 이면 rc3_message 가 '게시 전' 이라고 잘못 적었다.
   - RED (기록 · 고치기 전 판 = 39c3ef9d blob 의 거울 · make_prefix_mirror.py s10p2c — 실행기 f637b8d1… · 하네스 55e48f5c… 와 바이트까지 같을 때만 씀):
     red_s10p2c_prefix.* : selftest_runner.py --code-root <거울> --only T77a,T77b,T77d,T77e → 0 / 4 PASS (FAIL 4 · UNREACHED 0 · 예외 0 · rc 1 · stderr 0 B ·
                           4.7 s · 09:23:09Z → 09:23:14Z). stdout 머리줄의 실행기 sha = f637b8d1… · 하네스 55e48f5c…. 이름 붙은 사유 (FAIL 줄 끝):
                           T77a · T77b post=[('rev-parse', 15.0), ('reset', 15.0), ('rev-parse', 15.0), ('diff', 15.0)] (게시 뒤 git 넷 · 관측을 부름) ·
                           real_index_staged_after=[] (표지 아님) · T77d 첫 원인 'OSError: [Errno 5] simulated I/O error (spy)' ('게시 여부를 알 수 없다'
                           아님 · publish_check None — 가지 읽기 하나 · reset 0 · 실제 index 그대로, 이 셋은 앞 판도 맞음) · T77e rc 3 의 stderr '… 가지에 게시한 커밋 0
                           (게시 전) …' (새 커밋 sha 없음 · '알 수 없다' 아님).
     (기록 전 개발 실행 dev26 — 같은 거울에 T77c · T27c 를 더한 6 사례 → 2 / 6: 위 넷 FAIL · T77c · T27c PASS. 둘은 RED 대상이 아니다 — T27c 는 고정값
     (계획 15.0 · 하네스 상한) 만 보므로 2 차 코드도 3 × 판정을 만족하고, 길마다 게시 뒤 git 의 수는 T76a · T77a · T77b · T77d 가 센다 (9).)
   - 고침: 실행기만 (하네스 55e48f5c… 그대로).
     | 결정 | 고친 자리 (실행기) |
     | D-a | 상수 OBS_SKIPPED_PATH_B · commit_e2 끝: 길 B 의 마지막 첫 원인 (표지를 적고 raise) 을 관측 앞으로 → 관측 diff --cached 는 길 A 에서만 · 문구:
             모듈 docstring (S10-P2 · S10-P2b) · 계획 post_publish_timeout_s 주석 · commit_e2 docstring · update-ref 옆 주석 |
     | D-b | 바꾸지 않음 |
     | D-c | commit_e2 의 branch_value: except OSError → (None, 'OSError — <이름>: <내용>' · 200 자) · docstring (모듈 S10-P2b · commit_e2 · branch_value) |
     실행기 f637b8d1… (114,445 B · 1,571 줄) → 81b8c414… (116,307 B · 1,583 줄) · git diff 39c3ef9d -- <실행기> = +26 −14 줄.
   - GREEN (기록 · 최종 코드): green_repro_new.* 49 / 49 · selftest_runner.* 150 / 150 (184.1 s) · 두 diff (3 · 머리 · 14).
   - 2 차 기록 가운데 2 차 최종 코드 (f637b8d1…) 나 2 차 selftest_runner (8cddb451…) 로 만든 것은 _superseded/ 로 옮겼다 (r2_f637b8d1_ 접두 · 이 폴더 밖 ·
     19 파일): green_repro_new · selftest_runner · red_s10p2_prefix · red_pc1_v2 · red_t75_prefix (각 셋) · 두 diff (+ meta). RED 셋은 3 차 selftest_runner 로
     같은 거울 · 같은 사례로 다시 기록했다 (같은 0 / 11 · 0 / 2 · 0 / 2 — 4 · 4-2). red_repro_v2.* · red_repro_v2_final.* 은 그대로 (4-2 와 같은 까닭).
   - 시험 (7): 기대를 바꾼 사례 T77a · T77b (D-a) · 새 사례 T77d (D-c · 결정 목록의 것) · T77e (D-c 의 까닭 — rc 3 stderr 의 '게시 전' — 를 고정하려고 더함 ·
     결정 목록 밖) · T27c 이름 · 주 판정을 3 × 로 · 감시 spy_pre 에 oserror_args. 사례 ID 148 → 150.
   - 변이 (6-2): 새 X79 (길 B 의 관측 생략 끔 → T77a · T77b) · X80 (branch_value 의 OSError 잡기 끔 → T77d · T77e) · X81 (결정 목록 밖 · '알 수 없음' 길에서
     Run.published 를 두지 않음 → T77e). 기대를 고친 2 차 변이: X63 (관측 timeout — 관측이 길 A 만이라 [T76a] · 앞: T76a · T77a · T77b) · X64 (+ T77d) ·
     X65 (+ T77d) · X66 (+ T77d · T77e) · X67 (+ T77d · T77e) · X69 (+ T77d) · X71 (+ T77e — dev29 의 덤 · 결정적). 변이 146 (1 차 126 + 2 차 17 + 3 차 3) ·
     원문 자리 점검 0 문제. 개발 점검 dev29 (기록 밖 · 12): M19 · X42 · X60–X81 (24) → 잡힘 24 / 24 · 기대 65 = 실행된 FAIL 65 + UNREACHED 0.

5. 개발 변이 점검 (기록 밖 · --quick) 이 찾은 시험 약점 — 판정 강화 (약화 아님)
   - dev8 (변이 123 · 기대 사례만): 121 / 123 잡힘 · 놓침 N22 · X33.
     N22 (precheck · S0 의 보호 경로 git status rc 확인 끔): R-N2b 의 'git status' 조각을 CE-IF1 로 더한 전체 git status 문제도 내서 가려졌다 → R-N2b 가
       '보호 경로 작업트리를 확인하지 못함' 을 따로 요구 (repro_v3_findings.py).
     X33 (RECORD 를 링크 따라 읽음): R-B4f 의 'RECORD' 조각을 자기 줄의 lstat 문제도 내서 가려졌다 → 'RECORD 를 열지 못함' 을 요구 (repro_ce_findings.py).
   - dev9 (두 사례 · 새 대상): 2 / 2 · dev10 (--quick N22 · X33): 대조군 PASS · 2 / 2 잡힘.

6. 변이 증명
   6-2. 3 차 (최종 코드) — 기록 실행은 주 세션이 돌린다 (이 작업은 기록 실행 0 · 개발 점검만 · 12 의 dev23 · dev24 · dev25 · dev29). 아래 자리는 주 세션이 채운다.
        (2 차 판의 이 자리 — 변이 143 · 사례 148 · mutation_proof_r2_* — 는 2 차 코드가 3 차 코드로 바뀌어 이 판으로 바꿨다. 2 차 판 조각으로 돌린 기록이
        있다면 그것은 2 차 코드 (f637b8d1…) 의 증명이지 3 차 코드의 증명이 아니다.)
   - 변이 146 = 1 차 126 (은퇴 0 · 자리 옮김 M19 · X42 · X60 · X61 — 기대 사례도 고침) + 2 차 17 (X62–X78 · 3 차에서 X63–X67 · X69 · X71 의 기대를 고침 · 4-3)
     + 3 차 3 (X79–X81). 사례 ID 150. 기대 사례 (변이 × 사례) 249. 판정식은 아래 1 차와 같다.
   - 조각 (--only · 조각마다 RM0 대조군 먼저 · 조각의 합 = 전체 146 · 겹침 0 · 목록 차례로 이어 자름): --jobs 3 (이 컨테이너 4 코어 · 변이 한 칸 = dev29 실측
     189–196 s · 대조군 RM0 한 칸 190 s). 추정 = 변이마다 시간 (1 차 기록의 selftest 시간 × 계수 · 2 차 · 3 차 변이와 dev25 의 여섯 · dev29 의 넷은 dev23 ·
     dev25 · dev29 실측) 을 목록 차례로 빈 칸에 배정하는 모의 (mutation_proof_runner 와 같은 차례 — RM0 혼자 먼저 · 그 뒤 ThreadPoolExecutor) 의 끝 시각.
     계수 (사례 수 · 칸 부담 보정): 1.14 (2 차의 1.12 × 150 / 148 · 올림) 이면 조각 1 · 2 · 3 = 55.1 · 52.9 · 54.7 min · 1.17 (dev25 · dev29 에서 같은 변이의
     실측 / 1 차 기록 — 10 개 평균 1.163 을 올림) 이면 56.3 · 54.2 · 55.4 min · 1.21 (그 비의 최대) 이면 57.9 · 56.0 · 56.5 min. 경계는 1.14 · 1.17 두 계수 모두에서 모의
     최댓값이 가장 작은 곳 (_devtmp/plan_chunks_sim.py · sim_split.py · chunks_r3.txt — 합만 고르게 자른 … X34 | X35 … 는 조각 2 의 모의가 55.7 min (1.14)).
     --jobs 2 면 조각마다 약 81 min (1.17) — 권하지 않는다.
     조각 1 (50 · M01…N23 · 기대 사례 66): --jobs 3 --only M01,M02,M03,M04,M05,M06,M07,M08,M09,M10,M11,M12,M13,M14,M15,M15b,M16,M17,M18,M19,M20,M21,M22,M23,M24,M25,M27,N01,N02,N03,N04,N05,N06,N07,N08,N09,N10,N11,N12,N13,N14,N15,N16,N17,N18,N19,N20,N21,N22,N23
     조각 2 (48 · N24…X33 · 기대 사례 90): --jobs 3 --only N24,N25,N26,N27,N28,N29,N30,N31,N32,N33,N34,N35,N36,N37,N38,X01,X02,X03,X04,X05,X06,X07,X08,X09,X10,X11,X12,X13,X14,X15,X16,X17,X18,X19,X20,X21,X22,X23,X24,X25,X26,X27,X28,X29,X30,X31,X32,X33
     조각 3 (48 · X34…X81 · 기대 사례 93): --jobs 3 --only X34,X35,X36,X37,X38,X39,X40,X41,X42,X43,X44,X45,X46,X47,X48,X49,X50,X51,X52,X53,X54,X55,X56,X57,X58,X59,X60,X61,X62,X63,X64,X65,X66,X67,X68,X69,X70,X71,X72,X73,X74,X75,X76,X77,X78,X79,X80,X81
     명령 꼴 (이 폴더에서 · 조각마다 · 기록 = x 모드):
       /usr/bin/python3.11 -I -B run_logged.py mutation_proof_r3_<N> mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 3 --only <위 목록>
         --summary-out mutation_proof_r3_<N>_summary.json
       (주 세션은 run_logged.py 대신 run_logged_main.py 로 감쌌다 — 나머지 인자는 위와 같음 · 다른 점은 15.)
   - 결과 (주 세션이 채움 · 15 · 기록 mutation_proof_r3_{1,2,3}.* · 합계 main_mutation_aggregate.txt):
     | 조각 | 변이 | 시각 (UTC) · 걸린 시간 | rc · stderr | 대조군 RM0 | 잡힘 | 기대 사례 = 실행된 FAIL + UNREACHED | 덤이 있는 변이 |
     | 1 | 50 | 09:49:29 → 10:45:33 · 3364.0 s | 0 · 0 B | 150 / 150 (186.7 s) | 50 / 50 | 66 = 66 + 0 | 11 (덤 사례 228 · 모두 실행된 FAIL · UNREACHED 0) |
     | 2 | 48 | 10:45:42 → 11:37:49 · 3126.3 s | 0 · 0 B | 150 / 150 (177.6 s) | 48 / 48 | 90 = 90 + 0 | 5 (덤 사례 56 · 모두 실행된 FAIL · UNREACHED 0) |
     | 3 | 48 | 11:37:57 → 12:28:45 · 3048.4 s | 0 · 0 B | 150 / 150 (170.6 s) | 48 / 48 | 93 = 93 + 0 | 2 (덤 사례 25 · 모두 실행된 FAIL · UNREACHED 0) |
     | 합 | 146 | — | 셋 모두 0 · 0 B | 3 / 3 | 146 / 146 | 249 = 249 + 0 | 18 (덤 사례 309 · 모두 실행된 FAIL · UNREACHED 0) |
     (그 밖 (기대 사례가 PASS 로 남음 · 없음) 0 · 표지 0 · 시험 틀 예외 0 · 변이 이름 146 · 조각 사이 겹침 0 — main_mutation_aggregate.txt (aggregate_mutation_r3.py 가 세 요약 JSON 을
      읽기만 해서 셈 · 입력마다 sha256). 셋 모두 HEAD 7689ffb3 · 실제 저장소 .git/index · status 줄 수 시작 = 끝 · SP₀ 없음 (15).)
   - 기록 이름 (제안): mutation_proof_r3_1.* · _r3_2.* · _r3_3.* (run_logged.py · --summary-out mutation_proof_r3_N_summary.json · x 모드).

   6-1. 1 차 기록 (1 차 최종 코드 3c6c583d… · 126 변이 · _superseded/r1_3c6c583d_mutation_proof_{A,B,C}.* 로 옮김 — 2 차 · 3 차 코드의 증명이 아니다 · 역사로만)
   | 조각 | 변이 | 시각 (UTC) · 걸린 시간 | rc · stderr | 대조군 RM0 | 잡힘 | 기대 사례 (변이 × 사례) = 실행된 FAIL + UNREACHED | 덤이 있는 변이 |
   | A | M01…N15 · 42 | 03:19:38 → 04:18:34 · 3536.2 s | 0 · 0 B | 137 / 137 (169.7 s) | 42 / 42 | 54 = 54 + 0 | 11 |
   | B | N16…X19 · 42 | 04:19:35 → 05:17:41 · 3486.2 s | 0 · 0 B | 137 / 137 (154.9 s) | 42 / 42 | 65 = 65 + 0 | 2 |
   | C | X20…X61 · 42 | 05:37:07 → 06:39:57 · 3770.1 s | 0 · 0 B | 137 / 137 (166.5 s) | 42 / 42 | 70 = 70 + 0 | 3 |
   | 합 | 126 | — | 셋 모두 0 · 0 B | 3 / 3 | 126 / 126 | 189 = 189 + 0 | 16 (덤 사례 263 · 모두 실행된 FAIL · UNREACHED 0) |
   (조각 C 는 첫 시도가 컨테이너 재시작으로 끊겨 처음부터 다시 기록했다 — 12. 은퇴한 변이 0 · 설정 실패 0 · 시험 틀 예외 0.)
   - 판정식 (Codex CE-N1): 변이마다 selftest_runner 전체 (137) 를 --status-out 으로 돌려 ID 마다 PASS · FAIL (판정을 돌렸고 거짓) · UNREACHED (판정 전 예외).
     잡힘 = rc 1 이고 기대 사례가 모두 PASS 아님. 기대 사례마다 실행된 FAIL 인지 UNREACHED 인지 따로 세고, 기대 밖에서 PASS 아닌 사례 (덤) 도 적는다.
     대조군 RM0 = rc 0 · 모두 PASS · 예외 0 (조각마다 맨 앞에 혼자).
   - 2 h 안에 끝나게 --only 로 세 조각 (A = M01…N15 · B = N16…X19 · C = X20…X61 · 각 42) · --jobs 2 · 조각마다 대조군 먼저 · 조각마다 기록.
   - 변이 126 = 앞 세대 65 를 모두 다시 댐 (은퇴 0) + 이 세대 61 (X01–X58 · 자체 검토 X59–X61).
     앞 세대 변이 가운데 원문이 바뀐 자리로 옮긴 것 (자리 옮김 · 같은 장치): M05 · M06 · M08 · M10 · M17 · M19 · M23 · M24 · M25 · N05 · N06 · N07 · N09 · N16 ·
     N19 · N20 · N23 · N27 · N38 — 각 변이 설명에 '자리 옮김' 으로 적음. 다시 겨눈 것: N35 (앞 세대는 샌드박스에 없는 10 월 실행기 경로 → 예외로 잡힘 ·
     이번은 있는 파일 = 대조기 K · 기대 T27 · T1g 가 실행된 FAIL 이어야) · N23 → T74 (S10 의 diff --cached 만 실패) · N22 → R-N2b.
   - 표지: 변이마다 표지 프로세스 이름에 세 자리 salt (변이 번호) · 앞뒤로 자기 표지를 찾아 끝냄 — 세 조각 129 실행 모두 앞 [] · 뒤 [] (남은 표지 0).
   - N35 (Codex CE-N1 이 짚은 변이): 다시 겨눈 뒤 기대 T27 · T1g 둘 다 실행된 FAIL · 덤 0 (앞 세대는 없는 경로의 예외로 T1a–T1h 가 묶여 펼쳐졌다).
   - 덤 (기대 밖 PASS 아닌 사례 · 모두 설명됨 · 잡힘 판정에는 세지 않음):
     M01 (91) — -B 를 빼면 샌드박스 scripts 에 pyc → 보호 경로 더러움 → 줄줄이 멈춤 (앞 세대 · v3 RM1 과 같음) · N01 (104) — 승인 울타리를 11 월 것으로 → 모든 실행이
     승인 블록 대조에서 거부 · N32 (38) — 계획의 planned 를 0.1 로 → 끝까지 가는 실행은 모두 옵션 장치에서 멈춤 (모든 실행 경로가 지나는 자리) ·
     M03 → T8 · T28 · M10 → R-IF2b · R-N3a · T28 · M11 → T28 · M12 → R-IF2b · T28 (정리 장치 변이 → 다른 정리 사례: 남은 자식 · KILL 안 듣는 자식 · 늦게 보인 자손 ·
     pid 재사용 — 앞 세대의 M03 → T8 · T28 · M10 → R-N3a · M11 · M12 → T28 에 이 세대 사례 R-IF2b 가 더해짐) · M07 · N04 → T51 (T51 은 승인 블록의 profile_sha256
     문제를 요구) · M16 · N36 → R-N2a (R-N2a 의 전제 — 작업트리 변경 · 비밀값 멈춤 — 가 사라짐) · M18 → T9b (T9b 는 11_after_commit 의 stopped = S10 을 요구) ·
     N03 → T27 (T27 이 블록 칸을 본다) — 여기까지 앞 세대 README 6 의 설명과 같은 꼴.
     이 세대 변이: X37 → T26 · T75a (격리 index 를 끄면 T26 의 끼워 넣기 (격리 index 에서만) 가 없어 그대로 게시 · T75a 는 게시를 건너뛰어도 실제 index 에 E2 가
     스테이지된 채 남음) · X41 (13) → R-B3i · R-B5b · R-B5c · R-IF1g · T1b · T1d · T1e · T26 · T7 · T75a · T75b · T9b · T9c (git commit 이 가지를 먼저 옮겨 뒤의
     update-ref 기대 HEAD 대조가 늘 실패 — 게시가 성공해야 하는 사례가 모두 FAIL) · X50 → T1i (원점을 다시 잡으면 '준비 끝' 은 옛 원점 · '실행기 시작' 은 새 원점
     기준이 되어, 준비가 그 뒤 Popen 보다 오래 걸리면 차례가 뒤집힌다 — 부하에 따라 갈린다: 기록 밖 개발 점검 (--only T1i · 다른 부하 없음) 에서는 PASS).
     (개발 점검 · 기록 밖 _devtmp/why_extra.py 로 사유를 눈으로 확인한 것: M01 → T1a 의 문제 = '?? bms-balancing/scripts/__pycache__/…pyc' · N01 → '승인 블록이
     정확히 하나가 아님 (0)' · N32 → R-B4a 첫 원인 'S9c: 옵션 변경 0 장치 … planned '1.0' ≠ '0.1'' · X37 → T26 rc 0 게시 · T75a 실제 index 에 E2 · X41 → T1b ·
     T7 의 'update-ref rc 128 · is at … but expected …' · X50 → T1i PASS.)

7. 시험 사례 · 바뀐 기대
   - 앞 세대 74 사례는 모두 옮겼다 (판정 약화 0). 함수 단위 대조 (앞 세대 selftest_runner.py ↔ 지금 판):
     a. 예외에 안전한 읽기만 바꿈 (판정 같음): t_happy (T1a–h) · t_no_precheck_runner · t_timeout_group · t_first_failure · t_total · t_s10_small · t_request_str ·
        t_secret_values · t_broken_precheck · t_block_list · t_sp_present · t_sp_symlink · t_sp_extra_entry · t_s8_fail (is_file 확인 더함) · t_s8_no_ok —
        dict 사슬 → g() · read_text() → L.read_text · os.listdir → ls() · 없는 파일 sha → sha_or_none (판정 전에 KeyError · FileNotFoundError 로 묶여 끝나지 않게 —
        Codex CE-N1 의 '묶음 예외' 대응 · 값은 같은 것을 요구).
     b. 바뀐 기대 (고친 동작 때문 · 사유):
        T9b  — 커밋 실패를 pre-commit 훅 대신 가지 ref 잠금 (`<가지>.lock` · 단계 06 이 만듦) 으로 낸다: S10 은 plumbing 이라 훅이 돌지 않는다 (T26c). 앞 판정
               (시도함 · 새 커밋 없음 · ok 아님 · 실행기 rc 1 · 첫 원인 S10 · 'commit') 은 그대로 · 실패 rc 의 기대값만 1 (훅의 exit) → 128 (update-ref) 로 바뀜 ·
               더해서 마지막 단계 [update-ref, 128] · 첫 원인에 'update-ref' · HEAD 그대로 · new_sha 있음 · head_after None (강화).
        T26  — 훅 대신 가짜 git 이 격리 index 의 write-tree 바로 앞에 범위 밖 파일을 끼워 넣는다. 앞 판정 (변경 집합 ≠ 기록 → 첫 원인 S10 · changed_files_match
               거짓 · ok 아님 · rc 1) 은 그대로 · 앞 세대의 '커밋은 가지에 남음' 은 '게시하지 않음 (HEAD 그대로 · 실제 index 그대로)' 으로 바뀜.
        T27  — 운영 고정값: 요청서 v3 경로 · 보호 파일 + 재구축 요청서 v1 · v2 · guarded + …_20261216 · install_areas (S9e). 더해서 TRAILER 의 sha (2fefdda0…) 가
               v2 와 같은지 (강화 · §189 '바꾸지 않음').
        R-N2d (repro_v3_findings) — 첫 원인이 'git diff --cached 실패' → '전체 git status 실패 (rc 128)' (CE-IF1 의 S10 전체 status 가 rc 를 보게 되어 더 앞에서
               잡힘). 원래 뜻 (add 전에 멈춤 · 커밋 시도 0 · protected_changed 에 git status 실패) 은 그대로 + index 를 바꾸는 git 0 · HEAD 그대로 (강화).
               옛 첫 원인 (S10 의 diff --cached 만 실패) 은 새 사례 T74 로 옮김.
     c. 시험 고침 (강화): R-N2b · R-B4f (5) · repro_ce_findings 의 이름 붙은 사유 조각 16 사례 (R-B2a · b · d · e · g · i · R-B3a–h · j · R-N1b — '그 장치가 첫 거부'
        임을 봄 · dev5 16 / 16) · R-B2j 의 순서 (CE-B3 이 시작 스크립트 sha 를 precheck · run 에서 같게 요구 → 래퍼를 precheck 전에 씀) · R-B5b 의 끼워 넣는 자리
        (새 대상 = 격리 index 의 write-tree 앞 · v2 = git commit 앞 — '격리 index 끔' 변이 X37 이 잡히게).
   - 새 사례 14: T1i (바깥 반환 · precheck 사본 · 서명 꺼짐) · T71 (S9e 정상 표) · T26c (훅 안 돎) · T9c (서명 짝 — 가짜 ssh 서명기) · T72 (lstat 뒤 FIFO 바꿔치기 →
     fstat ≠ lstat) · T73a–f (바깥 반환 kind · mode · rc 형 · cwd · 시작 스크립트 sha · stderr 크기 sha) · T74 (S10 의 diff --cached 만 실패) · T75a · T75b (4).
   - 2 차 새 사례 11 (4-2): T27c (고정값 15.0 · 60 ≥ 2 × 15 + 10 · 60 ≥ 3 × 15 + 10) · T76a (실행기 안 감시: update-ref 뒤 실행기 시계를 그 호출의 timeout + 1 s 앞으로
     → 게시 뒤 git 셋 (reset · rev-parse HEAD · 관측 diff) 이 받은 timeout = 15.0) · T76b (같은 실행 · 가짜 git 의 reset 3 s 지연 → 끝까지 감 · 실제 index = 새 HEAD ·
     첫 원인 없음 · total.within 거짓 → rc 1) · T77a (update-ref 가 가지를 옮긴 뒤 rc 1) · T77b (… 옮긴 뒤 실행기에 TimeoutExpired) → 둘 다 가지 값 = 새 커밋 →
     게시됨 · 맞춤 · 첫 원인 S10 · update-ref 뒤 git 넷 (가지 읽기 · reset · rev-parse HEAD · 관측) 의 차례와 timeout 15.0 · T77c (update-ref rc 1 · 그 사이 남이
     가지를 다른 커밋으로 → '알 수 없음' · reset 0) · T78 (update-ref 직후 E2 바꿔치기 → 맞춤은 함 · 쓰기 0 · rc 3 · stderr 에 sha · '게시됐다' · '맞춤 끝') ·
     T79a (게시 뒤 reset rc 1) · T79b (게시 뒤 reset 에 TimeoutExpired · 부작용 0) → 첫 원인 · stderr 에 '게시됐다' + 안내 · 안내대로 하면 깨끗 · T80a (precheck
     의 source_sha 파일 없음 → JSON 하나 · rc 2 · traceback 0) · T80b (precheck 뒤 같은 고침 → run 의 S0 예외 → rc 2 줄에 원인).
     감시 (spy_pre): 실행기 프로세스 (래퍼 안) 의 subprocess.run 만 감싼다 — git 하위 명령 · 인자 · timeout 을 적고, 고른 하위 명령에서만 시계 앞당김 · 끊김을 낸다
     (진짜 시간은 흐르지 않는다 · subprocess 의 timeout 은 진짜 시계 · 시험 프로세스와 하네스는 그대로).
   - 2 차에서 기대가 바뀐 옛 사례 0. 첫 원인 문구가 바뀐 것 하나: R-B5c (CAS 거부 → 이제 '알 수 없음' 길 · 판정 조건 ('update-ref' · new_commit 거짓 · HEAD = 남의
     커밋 · rc 1) 은 그대로 PASS).
   - 3 차 (4-3 · 주 세션 결정 D-a · D-c): 기대를 바꾼 사례 T77a · T77b — update-ref 뒤 git 은 정확히 셋 (가지 읽기 rev-parse --verify -q · reset · rev-parse
     HEAD · 모두 timeout 15.0) · 관측 diff --cached 0 · commit.real_index_staged_after = '생략 — 길 B (게시 뒤 git 셋 이내 · T27c)' (2 차의 기대는 넷 · 관측
     포함 · 관측 칸 [] 이었다 — 결정 D-a 가 바꿈 · 판정 약화 아님: 나머지 조건은 그대로). T27c 는 이름과 주 판정을 60 ≥ 3 × 15 + 10 으로 (판정식은 2 차에도
     3 × 와 2 × 를 함께 봄 · 그대로).
     새 사례 2: T77d (가짜 git 의 update-ref = 진짜 git 을 부르지 않고 rc 1 · 감시가 가지 읽기 rev-parse --verify 를 돌리지 않고 OSError → 첫 원인 S10 '게시
     여부를 알 수 없다' · publish_check {update_ref 'rc 1' · branch_value null · read 에 'OSError' · published null} · update-ref 뒤 git = 가지 읽기 하나 (15.0) ·
     reset 0 · 실제 index 바이트 그대로 (sha256 앞뒤 같음) · HEAD 그대로 · new_commit 거짓 · rc 1) · T77e (같은 OSError + update-ref 때 E2 바꿔치기 → STOP.json
     쓰기 앞 정체 대조에서 rc 3 · stderr = '게시 여부를 알 수 없다 (새 커밋 <sha> …)' (그 sha 가 저장소의 commit 객체) · '게시 전' 아님 · '맞추지 않았다' ·
     HEAD · 실제 index 그대로 · 11_after_commit · STOP.json 없음). T77e 는 결정 D-c 의 까닭 (rc 3 의 stderr 가 '게시 전' 이라 잘못 적음) 을 그대로 고정하려고
     더했다 (결정 목록에는 T77d 만).
     감시 (spy_pre) 에 oserror_args 를 더함 — 인자 앞부분이 같은 git 은 돌리지 않고 OSError(5) (부작용 0).
   - 사례 ID 150 = 74 + 49 + 14 + 11 + 2. 시험 함수가 판정 전에 예외로 끝나면 그 함수의 ID 는 UNREACHED (FAIL 로 세지 않음 · 판정식에서 따로).

8. 발견 → 고침 → 시험 → 변이
   | 발견 | 고친 자리 (run / HAR) | 시험 (RED = v2) | 변이 |
   | CE-B1 [C] 소유 | run Run.own · require_owned · NotOwned · IdentityLost · main (rc 2 · 3) | R-B1a–d · R-B2j | X01–X04 |
   | CE-B2 [C] = CE-IF2 ② [A] 조상 링크 | HAR ancestor_problem · refusal · open_dir · make_out · run sp_parent_problem · R 은 fd 기준 | R-B2a–j · T40–T45 | X05–X12 · N05 · N09 (자리 옮김) |
   | CE-B3 [C] precheck 사본 | run read_precheck · precheck_record_problems · s0 · identity · HAR 바깥 반환 칸 | R-B3a–j · T72 · T73a–f · T1i | X13–X26 · M06 · M24 (자리 옮김) |
   | CE-B4 [C] 해시 없는 줄 | run hashless_rows · hashless_problem (S9e) · install_areas | R-B4a–i · T71 | X27–X35 |
   | CE-B5 [C] S10 | run commit_e2 (guard · 격리 index · commit-tree · CAS · reset · 게시 전후 대조 · -S) | R-B5a–d · T9b · T9c · T26 · T26c · T74 · T12 · T25b | X36–X42 · M05 · M19 · M23 · M25 · N19 · N23 |
   | 자체 검토 S10-P1 (4) | run commit_e2 guard(name, need) · update-ref 10 s · 게시 뒤 단계는 시간으로 건너뛰지 않음 (2 차: post=True) | T75a · T75b (RED = 고치기 전 판) | X59–X61 (+ M05 · X36 · X42) |
   | 2 차 S10-P2 (4-2) | run production_plan post_publish_timeout_s 15.0 · commit_e2 step(post=True) · branch_value · 관측 timeout | T27c · T76a · T76b · T77a · T77b (RED = aefc9cc2) | X62–X65 · X60 · X61 (자리 옮김) |
   | 2 차 S10-P2b (4-2) | run commit_e2 update-ref 실패 · 끊김 → 가지 값 (publish_check) · 게시됨 → 맞춤 뒤 첫 원인 · 알 수 없음 → reset 0 | T77a–c · T9b · R-B5c | X66–X69 · M19 (자리 옮김) |
   | 2 차 S10-P3 (4-2) | run commit_e2 게시 뒤 소유 대조 0 · Run.published · Run.index_aligned · rc3_message · main | T78 | X70–X73 |
   | 2 차 S10-P4 (4-2) | run commit_e2 reset except Exception → 첫 원인 · stderr 에 '게시됐다' + 손 맞춤 안내 | T79a · T79b | X74–X76 · X42 (자리 옮김) |
   | 2 차 PC-1 (4-2) | run main precheck try/except → JSON 하나 · rc 2 · run 의 rc 2 줄에 원인 | T80a · T80b (RED = aefc9cc2 · v2) | X77 · X78 |
   | 3 차 D-a (4-3) | run 상수 OBS_SKIPPED_PATH_B · commit_e2 길 B 의 첫 원인 (표지 + raise) 을 관측 앞으로 · docstring · 계획 주석 | T77a · T77b (기대 바꿈) · T27c (RED = 39c3ef9d) | X79 · X63 (기대 고침) |
   | 3 차 D-b (4-3) | 바꾸지 않음 (길 B = rc 1 fail-closed) | T77a · T77b | X68 |
   | 3 차 D-c (4-3) | run commit_e2 branch_value except OSError → (None, 'OSError — …') → '알 수 없음' · Run.published | T77d · T77e (RED = 39c3ef9d) | X80 · X81 |
   | CE-IF1 [C] (+ CE-N1 ① [A]) | run checks need() · du · dpkg · Run.git | R-IF1a–g · R-N2b · R-N2d · T74 | X43–X49 · N21 · N22 · N24 · N28 |
   | CE-IF2 [C] | HAR main (t_start · 대기 몫 · t_rel · sweep.seen) · run child (Popen 뒤) | R-IF2a–c · T1i | X50–X53 |
   | agy CE-N1 ② | HAR main (OSError → rc 2) | R-N1b | X54 |
   | agy CE-N1 ③ | run records_vs_nov (정수 0) | R-N1c · T63 · T64 | X55 · N16 |
   | Codex CE-N1 판정식 | mutation_proof_runner.py · selftest_runner --status-out | (판정 틀 자체) | N35 다시 겨눔 |
   | Codex CE-N2 문구 | run docstring (x 모드 범위) | 없음 (동작 없음) | 없음 |
   | §189 이름 · 계획 | run production_plan | T27 | N29 · N38 · X56–X58 |
   | agy CE-N1 ④ | 고치지 않음 (Y2) | — | — |

9. 변이로 끄지 않은 자리 · 시험 없는 방어 (밝힘)
   - precheck 기록 열기의 O_NONBLOCK · O_NOFOLLOW: lstat + fstat = lstat (T72 · X16) 이 같은 경우를 잡는다 · O_NONBLOCK 을 빼면 FIFO 시험이 매인다 (끝나지 않음).
   - 사본을 쓴 뒤 다시 읽어 sha 대조: 쓰기와 다시 읽기 사이를 경쟁시킬 시험이 없다.
   - precheck 폴더 대조의 첫 층 (outer_return.json 이 이름에 있는지): 정확히 셋 대조 (X13) 와 겹침.
   - S10 의 '격리 index 의 스테이지 집합 (diff --cached) = 기록 파일' 대조와 '새 커밋 tree 의 blob = 스테이지' 대조: 변이를 두지 않음 — 이 둘만 어긋나게 만드는
     시험 장치가 없다 (격리 index 에 남이 끼워 넣는 경우는 게시 전 변경 집합 대조 (M25 · T26) 가 본다 · 방어 겹침).
   - IdentityLost 가 BaseException 인 것: 시험 안에서 Exception 과 결과가 같다 (중간 except 가 없는 경로).
   - S9e 의 'RECORD 0 개 영역' 문제: 시험 없음 (가짜 영역은 늘 RECORD 1).
   - 실행기 open_dir(sp): 앞 검사에 가려짐 — 같은 경쟁은 R-B2j (X04) 가 본다.
   - hash-object 로 본 '스테이지 blob = 디스크 바이트' 대조: add 와 hash-object 사이에 바이트를 바꾸는 시험 없음 (변이 없음).
   - Codex CE-N2 docstring 문구: 동작 없음.
   - (2 차 · 3 차에 고쳐 씀) 시험 없는 조각: 가지 값을 '못 읽음' 가운데 rev-parse --verify rc ≠ 0 · 끊김 (timeout) 인 길 — OSError 와 같은 가지 (None → '알 수
     없음') 이고 3 차의 T77d · T77e 는 OSError 만 낸다 (T77c 는 '다른 커밋') · 게시 뒤 rev-parse HEAD 의 실패 · 끊김 (첫 원인 문구만 다름) · 관측 diff (길 A) 의
     실패 · 끊김 (관측 칸에 'rc …' · 'timeout …' 으로 적음 · 첫 원인 아님) · reset 의 git 밖 예외 (OSError 등 — except Exception 으로 같은 안내 · T79a 는 rc 1 ·
     T79b 는 끊김만) · rc 3 의 '맞춤 실패' 꼴 (T78 은 '게시됨 · 맞춤 끝남' · T77e 는 '알 수 없음') · 길 B 에서 게시 뒤 HEAD 가 새 커밋이 아님 (그때는 관측 칸
     real_index_staged_after 가 없다 — 표지는 길 B 의 마지막 첫 원인 바로 앞에서만 적는다 · 길 A 의 R-B5d 와 같은 꼴) · PC-1 거부 JSON 의 runner_sha256 이 None 인 길 (실행기 파일을 못 읽음). 변이 X66–X81 은 시험이 있는
     조각만 끈다.
   - (3 차) 게시 뒤 git 수 (D-a 불변식 '셋 이하') 를 시험이 세는 길: A (T76a · 정확히 셋) · B (T77a · T77b · 정확히 셋) · 알 수 없음 중 OSError (T77d ·
     정확히 하나). 세지 않는 길: 알 수 없음 중 다른 커밋 (T77c) · 게시 0 (T9b) · reset 실패 · 끊김 (T79a · T79b) — 모두 그 git 바로 뒤가 raise 라 코드
     구조로 둘 이하 (길 B 의 reset 실패 = 가지 읽기 · reset) · 이 넷에 수를 세는 판정 · 변이는 없다.
   - (3 차) branch_value 는 결정 D-c 대로 OSError 만 더 잡는다 — 그 밖 예외 (예: git 출력을 글자로 풀다 UnicodeDecodeError) 는 그대로 올라가 Run.published 가
     None 으로 남는다 (rc 3 이면 '게시 전' 이라고 적음 · rc 1 이면 첫 원인에 예외 원문 · reset 0 은 같음). 넓히려면 except Exception (주 세션 판단 · 시험 없음).

10. 남는 위험 · 운영 메모 (밝힘 · 요청서 v3 에서 판단)
   - 경쟁: git add 는 E2 를 경로로 읽는다 · check OK 읽기 · secret_scan · on_disk 목록도 경로로 읽는다 (소유 정체는 단계마다 보지만 소유한 폴더 안 파일을 같은 사용자가
     동시에 바꾸는 것은 막지 않는다 — blob = 디스크 · 게시 전 대조가 일부를 잡는다).
   - (2 차로 다시 씀 · 3 차 D-a 로 고쳐 씀) 게시 뒤 시간 — 게시 뒤 git 은 timeout 이 고정 15 s (post_publish_timeout_s) 이고 시간으로 건너뛰지 않으며 소유
     정체로 막지 않는다 (S10-P2 · P3). update-ref 는 10 s 가 남았을 때만 시작하고 그 timeout 은 Run.left() 라, 게시 뒤 단계는 늦어도 실행기 시각 total_s
     (1,800 s) 에 시작한다. 하네스 run 상한 1,860 s 까지 여유 60 s (하네스가 재는 원점은 실행기 시작보다 조금 앞이라 실제 여유는 그보다 조금 작다).
     3 차 (주 세션 결정 D-a) 부터 게시 뒤 git 은 어느 길에서도 셋 이하다:
       길 A (update-ref rc 0 · 보통): reset · rev-parse HEAD · 관측 diff --cached (T76a 가 셋 · timeout 15.0 을 고정).
       길 B (update-ref 가 끊기거나 rc ≠ 0 인데 가지 = 새 커밋 · S10-P2b): 가지 읽기 · reset · rev-parse HEAD — 관측은 생략하고 commit.real_index_staged_after =
         '생략 — 길 B (게시 뒤 git 셋 이내 · T27c)' (T77a · T77b 가 정확히 셋 · 표지를 고정 · 변이 X79). 2 차 판은 이 길이 넷 (4 × 15 = 60 s + du) 이라 최악에
         하네스가 관측 또는 du 중에 끊을 수 있었다 (rc 124) — 3 차에서 그 길이 없어졌다.
       알 수 없음 · 게시 0: 가지 읽기 하나 (T77d 가 OSError 길에서 정확히 하나를 고정 · T77c (다른 커밋) · T9b (게시 0) 는 수를 세지 않는다) ·
       reset 실패 · 끊김: reset 에서 멈춤 (바로 raise — T79a · T79b 는 첫 원인 · 안내를 보고 그 뒤 git 수는 세지 않는다 · 9).
     그래서 최악 = 3 × 15 = 45 s + 마지막 du (R · E2 · outer 셋 · 각 timeout = max(1, Run.left()) → 배정을 넘긴 뒤에는 각 1 s · 최대 3 s) + 기록 쓰기 → 여유 60 s
     안. T27c 가 60 ≥ 3 × 15 + 10 = 55 (주 판정) 와 60 ≥ 2 × 15 + 10 (2 차에 요청된 꼴) 을 고정한다. T = 15.0 · 하네스 상한 1,860 s 그대로 (하네스 바이트 그대로).
     진짜 저장소 index = 17,961 항목 · 3,077,886 B · 읽기 (ls-files -s) 약 0.01 s (읽기만 잰 값 · 2026-12-16) — 15 s 는 멈춘 git (잠금 · 파일 시스템 지연) 의 상한이다.
     전체 배정을 넘기면 전처럼 total.within 거짓 → ok 아님 → rc 1 (11_after_commit.json 에 남는다 · T76b).
   - (2 차) update-ref 가 timeout 으로 끊기면 refs/heads/<가지>.lock 이 남을 수 있다 (다음 git commit 이 실패 — 사람이 확인 뒤 지운다). 게시 여부는 가지 값으로 정하므로
     잠금이 남아도 판정은 맞다 (가지 = 기대 HEAD → 게시 0 · = 새 커밋 → 게시됨).
   - (2 차 · 3 차 D-b 로 정함) 길 B 에서 가지 = 새 커밋이면 실제 index 를 맞추고 HEAD 를 확인한 뒤에도 첫 원인 S10 (rc 1 · 'update-ref 가 성공을 알리지
     않았다 … 게시됨 · 맞춤 끝 · 검토') 으로 멈춘다 (fail-closed). 커밋은 가지에 남는다. 주 세션 결정 D-b (2026-12-16): 이대로 둔다 (X68 · T77a · T77b 의 그
     판정 그대로).
   - (2 차) '알 수 없음' (가지가 기대 HEAD 도 새 커밋도 아님 · 못 읽음) 이면 실제 index 를 맞추지 않고 멈춘다 — 새 커밋 객체는 저장소에 있지만 가지가 가리키지
     않을 수 있다 (11_after_commit.json 의 commit.publish_check · STOP.json 첫 원인에 update-ref 결과 · 가지 값). 사람이 가지 기록 (reflog) 을 보고 판단한다.
     3 차 (D-c): 가지 읽기를 부르지 못함 (OSError) 도 '못 읽음' 으로 이 길이다 — publish_check.read 에 'OSError — <이름>: <내용>' · Run.published = 알 수 없음 →
     정체를 잃은 rc 3 이어도 stderr 가 '게시 여부를 알 수 없다 (새 커밋 <sha> …)' (앞 판: '가지에 게시한 커밋 0 (게시 전)' — T77d · T77e). 그 밖 예외는 9.
     R-B5c (게시 직전 남이 HEAD 를 옮김 → CAS 거부) 도 이제 이 길이다 (첫 원인 문구가 '게시 실패' 에서 '게시 여부를 알 수 없다' 로 · 판정은 그대로 PASS).
   - (2 차) 게시 뒤 실제 index 맞춤 (reset) 이 실패 · 끊김 · 그 밖 예외면 첫 원인과 실행기 stderr (하네스 run/stderr.log) 에 '커밋 … 은 가지 … 에 게시됐다 · 손으로:
     git reset -q HEAD -- <E2>' 가 남는다 — 그 안내를 사람이 따라야 실제 index 의 E2 'D ' 줄이 사라진다 (T79a · T79b 가 안내대로 하면 깨끗함을 확인). reset 이
     timeout 으로 끊기면 .git/index.lock 이 남을 수 있다 (안내 전에 확인).
   - (2 차) 게시 뒤 소유 정체를 잃으면 (rc 3) 실제 index 맞춤 · HEAD 확인 · 관측 (길 A 만 · 3 차) 은 하지만 그 뒤 쓰기 (STOP.json · 11_after_commit.json) 는 하지 않는다 — S10 결과는
     실행기 stderr 한 줄 (게시 여부 · sha · 맞춤 여부 · 정체 대조 원문) 에만 남는다 (T78).
   - 훅: plumbing 이라 pre-commit · commit-msg · prepare-commit-msg · post-commit 은 돌지 않는다 (T26c · v2 의 git commit 과 다른 점). update-ref 는
     reference-transaction 훅을 부른다 (git 2.43.0 · 임시 저장소 탐침에서 prepared · committed 두 번 불림 · 기록 밖). 진짜 저장소의 .git/hooks 는 *.sample 뿐 ·
     core.hooksPath 없음 (읽기만 확인 · 2026-12-16).
   - 서명: commit-tree 는 commit.gpgsign 을 스스로 따르지 않는다 (가짜 서명기 시험 · 기록 밖 _probe_git) → 실행기가 git config --bool commit.gpgsign 이 true 면 -S.
     진짜 전역 설정은 commit.gpgsign=true · gpg.format=ssh — 진짜 실행은 git commit 과 같은 서명 도구로 서명한다 (실패하면 commit-tree rc ≠ 0 → 첫 원인 S10 ·
     게시 0).

11. 요청서 v2 와 다른 점 (요청서 v3 에 적을 것)
   a. request_rel = docs/REIL_C4_ENV_REBUILD_REQUEST_v3_20261216.md (아직 없는 파일).
   b. rc: 0 · 1 (STOP.json + S10 — 2 차: 게시한 뒤의 멈춤도 여기 · 커밋은 가지에 남고 첫 원인에 sha · 필요하면 손 맞춤 안내) · 2 (거부 · E2 를 소유하지 못함 —
      stderr 한 줄에 원인 (2 차 PC-1: 대조 중 예외의 이름 · 내용) · precheck 의 대조 중 예외는 stdout JSON 하나 (mode precheck · 이름 붙은 문제) + rc 2 — 앞 판은
      traceback · rc 1) · 3 (소유 뒤 R · E2 정체를 잃음 — 그 뒤 쓰기 0 · stderr 만 · 2 차 S10-P3: 게시 전이면 '가지에 게시한 커밋 0', 게시 뒤면 게시 단계는
      정체와 무관하게 끝까지 하고 stderr 에 게시한 sha · 가지 · 실제 index 맞춤 여부 (끝남 · 실패 + 안내 · 하지 않음) · '알 수 없음' 이면 그 가지 값).
   c. precheck stdout 에 identity 블록 (요청서 경로 · sha · 요청 커밋 · 승인 커밋 · 승인 블록 sha · 실행기 sha) · run 의 S0 가 지금 값과 대조.
   d. 바깥 반환 (outer_return.json) 새 칸: argv · cwd · runner_sha256_at_launch (시작한 스크립트 — 운영은 실행기 파일 · 샌드박스는 run_wrapper.py) · harness_sha256 ·
      stdout / stderr 크기 · sha · t_rel 여섯 · sweep.seen.
   e. CE-B3 받아들이는 규칙 (2 의 CE-B3) · 사본 = 대조한 바이트.
   f. 새 단계 S9e · 기록 E2/09e_hashless_rows.json · 계획 install_areas.
   g. S10 구조: 격리 index R/tmp/s10_index · commit-tree (-S 짝) · update-ref CAS · 실제 index 는 E2 경로만 reset · 훅 안 돎 · 게시는 10 s 몫 · 게시 뒤 단계는
      시간으로 건너뛰지 않음.
      (2 차) 게시 뒤 git (가지 읽기 · reset · rev-parse HEAD · 관측 diff --cached) 의 timeout = 계획 post_publish_timeout_s = 15 s (새 계획 키 · Run.left() 아님) ·
      게시 뒤 단계는 소유 정체로 막지 않음 (쓰기만 막음).
      (3 차 D-a) 게시 뒤 git 은 길마다 셋 이하 (A: reset · rev-parse HEAD · 관측 / B: 가지 읽기 · reset · rev-parse HEAD — 관측 생략 / 알 수 없음 · 게시 0: 가지
      읽기 / reset 실패: 거기서 멈춤) → 고정 관계 하네스 run 상한 − total_s = 60 ≥ 3 × 15 + 10 = 55 (T27c). 길 B 의 11_after_commit.json 은
      commit.real_index_staged_after = '생략 — 길 B (게시 뒤 git 셋 이내 · T27c)' (길 A 는 전처럼 남은 스테이지 목록).
      (2 차) 게시 판정 = 가지 값: update-ref 가 끊기거나 rc ≠ 0 이면 rev-parse --verify -q <가지> — = 새 커밋 → 게시됨 (맞춤 · HEAD 확인 뒤 첫 원인 · rc 1) ·
      = 기대 HEAD → 게시 0 (멈춤) · 그 밖 · 못 읽음 (rc ≠ 0 · 끊김 · 3 차 D-c: OSError) → '알 수 없음' (reset 0 · 멈춤 · rc 3 이면 stderr 에 '게시 여부를 알 수
      없다'). 길 B 는 rc 1 fail-closed (3 차 D-b). 11_after_commit.json 새 칸: commit.post_publish_timeout_s · commit.publish_check {update_ref · branch_value ·
      read · published}.
      (2 차) 게시 뒤 reset 실패 · 끊김 → 첫 원인 · stderr 에 '게시됐다' + git reset -q HEAD -- <E2>.
   h. dpkg -V 는 rc 0 이어야 (11 월 기록 rc 0) · 필수 명령의 rc 와 출력 둘 다.
   i. guarded + …_selftest_20261216 · 보호 파일 + 재구축 요청서 v1 · v2.
   j. CE-N2 문구 (x 모드 범위) · 하네스 거부 사유 (조상 링크 · 실제 경로 · 저장소 안 · 만들지 못함) · OSError → rc 2.

12. 기록 밖 개발 실행 (원문은 두지 않았다 · 수만 · 모두 SP₀ 없음 · stderr 0 B)
   - repro_ce_findings: dev1 v2 전체 0 / 49 · dev2 새 대상 전체 48 / 49 (R-B5c 의 new_commit None → 커밋 시작 전에 attempted · new_commit 을 적게 고침) ·
     dev3 R-B5b–d 3 / 3 · dev5 사유 조각 강화 16 사례 16 / 16 · dev6 R-B5b 새 대상 1 / 1 · v2 R-B5b · R-B2a · R-B3a 0 / 3.
   - selftest_runner: dev4 전체 (그때 134 사례) 134 / 134 (146.9 s) · dev7 T74 1 / 1 · dev9 R-N2b · R-B4f 2 / 2 · dev11 T75a · T75b (고치기 전 실행기) 0 / 2 ·
     dev12 자체 검토 고침 뒤 12 사례 12 / 12 (31.3 s).
   - mutation_proof_runner --quick (기대 사례만): dev8 변이 123 · 대조군 135 / 135 (141.7 s) · 121 / 123 (N22 · X33 놓침 → 5) · dev10 N22 · X33 2 / 2 ·
     dev13 M05 · X36 · X38 · X42 · X59–X61 7 / 7 (대조군 137 / 137 · 159.8 s · 덤 0).
   - 고치기 전 판으로 만든 기록 한 벌 (4 · _superseded/): red_repro_v2_final 0 / 49 · green_repro_new 49 / 49 · selftest_runner 135 / 135 (141.3 s) · 변이 A 중단
     (RM0 135 / 135 · M01 · M02 잡힘).
   - 변이 조각 C 첫 시도 (최종 코드 · 05:17:57Z 시작): 05:35:56Z 에 컨테이너가 다시 시작되어 끊김 (그때까지 RM0 137 / 137 · X20–X31 12 개 잡힘 · meta 없음 ·
     _superseded/aborted_mutation_proof_C.*). 저장소 (HEAD · 두 파일 sha · 고정 도구 sha) · SP₀ 없음 · 해석기 sha · dpkg -V rc 0 을 다시 확인한 뒤 같은 명령으로
     조각 C 전체를 처음부터 다시 기록했다 (mutation_proof_C.*).
   - 덤 사유 개발 점검 (_devtmp/why_extra.py · 변이 거울 + selftest --only · 조각 C 가 끝난 뒤): X41 (T1b · T7) · X37 (T26 · T75a) · X50 (T1i → PASS) ·
     N32 (R-B4a) · N01 (T1b) · M01 (R-B1a) · M01 (T1a) — 7 회 (selftest stderr 0 B · SP₀ 없음).
   - (2 차) selftest_runner 개발 실행 (모두 TMPDIR = _tmp/devNN · stderr 0 B · SP₀ 없음):
     dev14 고치기 전 판 (aefc9cc2 거울) --only 새 11 → 0 / 11 (FAIL 11 · UNREACHED 0 · 10.0 s) — RED 를 기록 전에 눈으로 봄 ·
     dev15 고친 판 --only 새 11 + 이웃 16 (T9b · T12 · T26 · T26c · T9c · T74 · T75a · T75b · R-B1a–d · R-B5a–d) → 26 / 27 (T78 만 FAIL — 시험 쪽 잘못 · 4-2) ·
     dev16 T78 조건을 하나씩 찍는 탐침 (_devtmp/probe_t78.py · 'D ' 세기만 거짓) · dev17 고친 판 T76a–T79b 7 / 7 · dev18 고치기 전 판 같은 7 → 0 / 7 ·
     dev19 고친 판 전체 148 / 148 (181.1 s · 실행기 abf413b9… — 그 뒤 reset · HEAD 확인의 except 를 Exception 으로 넓히고 docstring 을 고쳐 2 차 최종 f637b8d1… — 그 판 전체는 2 차 기록 selftest_runner (지금 _superseded/r2_f637b8d1_*) 와 dev23 · dev24 · dev25 의 대조군 넷) ·
     dev20 v2 거울 T80a · T80b → 0 / 2 (precheck: traceback · rc 1 · stdout 빈 · run: rc 2 이지만 traceback 만 · 이름 붙은 줄 0) ·
     dev21 T77a · T77b (감시 log 판정 더함) · T77c → 3 / 3 · dev22 고치기 전 판 T77a · T77b → 0 / 2.
   - (2 차) 변이 개발 점검 (기록 밖 · --jobs 2):
     dev23 (전체 사례 · --jobs 2 · 08:01Z 끝): 대조군 RM0 148 / 148 (selftest 176.9 s) · 2 차 새 변이 17 (X62–X78) + 자리 옮긴 4 (M19 · X42 · X60 · X61)
       → 잡힘 21 / 21 · 기대 사례 47 = 실행된 FAIL 47 + UNREACHED 0 · 덤이 있는 변이 4 (X60 · X61 · X62 · X63 → T77a · T77b — 감시 log 의 timeout 판정이
       잡음 · 그래서 이 넷의 기대에 T77a · T77b 를 더했다 (기대를 넓힘 · 판정 강화)) · 2239.9 s (변이 한 칸 약 196 s) · 표지 남음 0 · stderr 0 B.
     dev24 (--quick · 기대 사례만 · --jobs 2 · 08:05Z 끝): 대조군 148 / 148 (182.5 s) · commit_e2 · s10 · main · checks · Run.git 을 건드리는 1 차 변이 39 (M01 · M04 ·
       M05 · M07 · M09 · M13 · M14 · M16 · M17 · M18 · M22 · M23 · M25 · N04 · N08 · N09 · N19 · N20 · N21 · N22 · N23 · N24 · N27 · N28 · X02 · X03 · X36–X41 ·
       X43–X47 · X49 · X59) + 기대를 고친 X60–X63 → 잡힘 43 / 43 · 기대 사례 71 = 실행된 FAIL 71 + UNREACHED 0 · 249.7 s.
     dev25 (전체 사례 · --jobs 3 · 시간 탐침 · 08:18Z 끝): 대조군 148 / 148 (180.6 s) · M04 · M16 · M17 · M18 · M23 · M25 → 6 / 6 · 기대 6 = FAIL 6 + 0 ·
       덤 M16 → R-N2a · M18 → T9b (1 차와 같은 사유) · 573.9 s (변이 한 칸 약 194 s — --jobs 3 에서도 느려지지 않음 → 6-2 의 조각 계획).
     합: 변이 실행 70 번 (서로 다른 변이 60 = 2 차 17 + 1 차 43 — X60–X63 · M04 · M16 · M17 · M18 · M23 · M25 는 두 번) · 잡힘 70 / 70 · 놓침 0 ·
       기대 사례 (실행 × 사례) 124 = 실행된 FAIL 124 + UNREACHED 0. 기록 실행이 아니다 — 판정 근거는 주 세션의 기록 (6-2).
   - (3 차) selftest_runner 개발 실행 (모두 TMPDIR = _tmp/devNN · stderr 0 B · SP₀ 없음 · 시험 판 eb066f0b… = 기록 판):
     dev26 고치기 전 판 (39c3ef9d 거울 _devtmp/pm_s10p2c) --only T77a,T77b,T77d,T77e,T77c,T27c → 2 / 6 (6.0 s · T77a · T77b · T77d · T77e FAIL — 4-3 의
     사유와 같음 · T77c · T27c PASS — RED 대상 아님 · 4-3) — RED 를 기록 전에 눈으로 봄 ·
     dev27 고친 판 S10 관련 25 사례 (T9b · T12 · T26 · R-B5a–d · T26c · T9c · T74 · T75a · T75b · T27c · T76a · T76b · T77a–e · T78 · T79a · T79b · T80a · T80b)
     → 25 / 25 (46.0 s) · dev28 고친 판 전체 150 / 150 (186.4 s · 실행기 81b8c414… = 최종).
   - (3 차) 변이 개발 점검 (기록 밖 · 전체 사례 · --jobs 3):
     dev29 (08:47Z → 09:16Z · 실행기 81b8c414… · mutation_proof_runner 0ccf0245… = 지금 판에서 X71 의 기대 목록 한 줄만 다름): 대조군 RM0 150 / 150
       (selftest 185.2 s · 한 칸 190.0 s) · 3 차 새 변이 3 (X79–X81) + 기대를 고친 2 차 변이 7 (X63–X67 · X69 · X71) + 나머지 2 차 변이 10 (X62 · X68 ·
       X70 · X72–X78) + S10 의 자리 옮긴 1 차 변이 4 (M19 · X42 · X60 · X61) = 24 → 잡힘 24 / 24 · 기대 사례 65 = 실행된 FAIL 65 + UNREACHED 0 ·
       덤이 있는 변이 1 (X71 → T77e: 앞 꼴 rc 3 stderr 에 '게시 여부를 알 수 없다' 가 없다 — 결정적이라 X71 의 기대에 T77e 를 더함 · 지금 판의 이 24 의
       기대 = 66) · 1734.1 s (한 칸 189.4–195.6 s — --jobs 3 에서 느려지지 않음) · 표지 남음 0 (25 실행 모두 앞 [] · 뒤 []).
     원문 자리 점검 (_devtmp/check_anchors.py) 146 변이 · 0 문제 (X79–X81 더한 뒤 · X71 고친 뒤 다시). 조각 계획 (6-2 · _devtmp/plan_chunks_sim.py ·
     sim_split.py · chunks_r3.txt · 1 차 기록 · dev23 · dev25 · dev29 의 변이별 시간).
     합 (3 차): 변이 실행 24 번 · 잡힘 24 / 24 · 놓침 0. 2 차의 dev23 · dev24 · dev25 는 2 차 코드 · 2 차 시험 판이다 (3 차 코드의 판정 근거 아님).
     기록 실행이 아니다 — 판정 근거는 주 세션의 기록 (6-2).
   - 그 밖: 변이 원문 자리 점검 (_devtmp/check_anchors.py · 변이마다 원문 정확히 한 번 · 바꾼 사본 문법 — 마지막 0 문제) · diff 되대기 점검 (patch) 3 회 (1 차 · 2 차 · 3 차 최종 diff — _devtmp/patchcheck · patchcheck2 · patchcheck3) ·
     git 동작 탐침 (_probe_git · 임시 저장소 — commit-tree 와 서명 · update-ref 잠금 · 기대 old 틀림 rc 128 · reset -q N -- E 가 남의 스테이지를 남김 ·
     update-ref 가 reference-transaction 훅을 부름) · 고치기 전 실행기를 v2 + 옛 diff 로 다시 만들어 거울과 바이트 대조 (같음).

13. 끝 상태 (3 차 작업의 끝 · 2026-12-16T09:37:25Z 에 확인 · README 마무리 뒤 09:39:52Z 에 다시 확인 — 아래 모두 같음 · 읽기만)
   - 진짜 SP₀ 없음 (이 작업 중 한 번도 생기지 않음 — 모든 기록 · 개발 실행의 앞뒤 · 시험 함수마다 감시).
   - HEAD = origin = 39c3ef9dcefe885cbbd467ac249d841fc0ff8b5c 그대로 (3 차 시작 때 = 주 세션의 2 차 보존 커밋 · 부모 aefc9cc2 · Stop 훅 보존용 · 실행 승인
     아님) · git status --short (--ignored 를 더해도 같음) = ' M bms-balancing/scripts/reil_c4_env_rebuild_run.py' 한 줄뿐 (하네스는 보존 커밋 바이트
     그대로라 변경 없음 · 앞 세대 근거 폴더 …_selftest_20261215/ 변경 0 · 이 폴더의 제안 자리 …_selftest_20261216/ 없음 · 요청서 v3 파일 없음) ·
     .git/index = mtime 2026-12-16 08:34:24.869Z · 3,077,886 B · sha256 016d7cbc6f21f1d671c05003ab9701ac4e05ec1dbcb1c835c4f02297444df44c — 3 차 시작
     (08:35:11Z) · 기록 전 (09:22:57Z) · 끝 (09:37:25Z · 09:39:52Z) 모두 같음 (이 작업은 index 를 쓰지 않음 · git add · commit · stash · reset · checkout 0 ·
     저장소 git 읽기는 --no-optional-locks). (2 차 끝의 index ca2f9f71… 과 다른 것은 주 세션이 3 차 앞에 39c3ef9d 를 만들었기 때문이다 — 이 작업 밖.)
   - 고정 도구 그대로 (HEAD 와 같음): K b7458055261fe0f67df9a95957dc30c85264abe73465f7bb027f57e59735e787 · Pf 408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d ·
     G ad0e38d5678067f71c7f3d9db4347ed9ecdc626483e4ba6a3686f3f1d4caa4f9 · env_profile 83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563.
   - 대상 두 파일 = 위 '대상 코드' 의 sha · 크기 · 줄 수 (3 차 기록 실행의 meta 와 같음 · HEAD 의 실행기 blob 은 2 차 f637b8d1… · 하네스 blob = 작업트리 55e48f5c…).
   - 진짜 저장소 .git/hooks 는 *.sample 뿐 · core.hooksPath 없음 · 남은 시험 프로세스 (표지 · rebuild_selftest_ · rebuild_mut_) 0.

14. 파일 (이 폴더 75 = 하위 작업 38 + 주 세션 36 + README.txt — 하위 작업이 적은 '둘 것 39 = 38 + README.txt' 에 주 세션 몫을 아래 '주 세션 파일' 로 더함)
   - sandbox_lib.py          : 공통 틀 (코드 거울 · 샌드박스 · WRAPPER · 가짜 git / du · mkdir · Popen 지연 주입 · harness() · run_direct() · 스냅숏 · SP₀ 감시) — 1 차 그대로
   - repro_ce_findings.py    : 이 세대 재현 시험 49 (--target v2 | new) · red_repro_v2_repro_ce_findings.py = 첫 RED 때의 판 · red_repro_v2_sandbox_lib.py = 그때의 틀 — 1 차 그대로
   - repro_v3_findings.py    : 앞 세대 재현 시험 8 (새 대상만 · R-N2d 바뀐 기대 · R-N2b 강화) — 1 차 그대로
   - selftest_runner.py      : 샌드박스 자체 시험 150 (--status-out · --only · --code-root · 2 차: T27c · T76a–T80b · 감시 spy_pre · 3 차: T77a · T77b 기대 (D-a) ·
                               T77d · T77e (D-c) · spy_pre 의 oserror_args · T27c 주 판정 3 ×)
   - mutation_proof_runner.py: 변이 증명 (대조군 + 변이 146 · --only (조각) · --jobs · --quick (개발 점검) · --summary-out (x 모드) · 3 차: X79–X81 · 기대 고침 7)
   - make_prefix_mirror.py   : 고치기 전 판 거울 — s10p2c (보존 커밋 39c3ef9d 바이트 · 4-3 의 RED) · s10p2 (보존 커밋 aefc9cc2 바이트 · 4-2 의 RED) · t75 (aefc9cc2
                               실행기에서 자체 검토 고침 7 곳 되돌림 · 4 의 RED) · v2 (f66aa5dd · PC-1 의 v2 RED) — 되살린 sha 가 기대와 같을 때만 rc 0
   - make_diffs.py           : rebuild_*_vs_v2.diff 를 만든 스크립트 (v2 = git show f66aa5dd28cc65ffd2f33aa764bcca3f01771bf9:<경로>) — 1 차 그대로
   - run_logged.py           : 기록 틀 (*.stdout.log · *.stderr.log · *.meta.txt — argv · cwd · TMPDIR 표지 · 시각 · HEAD · 입력 sha (끝난 뒤 잼) · rc) — 2 차 판 그대로
   - 기록 (3 차 · 모두 HEAD 39c3ef9d · 작업트리 실행기 81b8c414… · selftest_runner 를 부른 기록은 시험 판 eb066f0b…): red_s10p2c_prefix.* · red_s10p2_prefix.* · red_pc1_v2.* · red_t75_prefix.* ·
     green_repro_new.* · selftest_runner.* · rebuild_{run,harness}_vs_v2.{diff,meta.txt}
     기록 (1 차 · v2 대상이라 그대로): red_repro_v2.* · red_repro_v2_final.*
     변이 증명 기록: 주 세션이 6-2 의 조각으로 만들었다 (mutation_proof_r3_{1,2,3}.* + _summary.json — 아래 '주 세션 파일' · 15).
   - sha256 · 크기 (README.txt 는 자기 sha 를 담을 수 없어 빼고 · 보고에 따로):
     9e0a549cc258f091db9dd72a3a664250e8cd039d7ab6b6410d2da9fa32f41132     2821 B  green_repro_new.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  green_repro_new.stderr.log
     ca145abda2c2bbaa22bc436d58050e2bdc550312e1fe56332c17c84799fefacc     7802 B  green_repro_new.stdout.log
     3752de8494a3406b9da7c5efc3b82d0fa567bdfdbd732d504ca22874980457c3     4055 B  make_diffs.py
     0fa9d191c1588b4bf0466056b6fe0f70749970db1253048e3a20ad46f23e4244     8466 B  make_prefix_mirror.py
     4414687557c98c51a08e3459802a47bc568f9af0df5c6df03a1f5ff9ca2ef9fa    54639 B  mutation_proof_runner.py
     47be128aee9fcd7aafb7c32c4ed58e3847914c9ea71051982709121bdac63acf    19396 B  rebuild_harness_vs_v2.diff
     ee58af30bce7905725f5d20a208e6c19183d4dcdd3f21307fb63f6a877a109b7     1181 B  rebuild_harness_vs_v2.meta.txt
     e76e035e9315f7520c91726a2d1bde1ff553260439bbdff6b5310ad82be4ffb2    99880 B  rebuild_run_vs_v2.diff
     08917ebbd631068d0d47677702375547b6b79552f8f0a08ffbb8050d467dc935     1169 B  rebuild_run_vs_v2.meta.txt
     b09562d5b01247da9aa9768bab2adf058b2d1a5bab5debda73c8cd14dfba0e22     2814 B  red_pc1_v2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_pc1_v2.stderr.log
     b039e41ac51cf0a83b47a80aa31ab008c9741ae79fd02e56370d13d6376f7318     2471 B  red_pc1_v2.stdout.log
     1e079d646784008ea29329cae569ce985371611b18c61ba7292a05789031a9d8     2239 B  red_repro_v2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_repro_v2.stderr.log
     917710468db807bbf34dd0a3ee255ed8b27f1494fe4f062003822ce4b56eedb7    13896 B  red_repro_v2.stdout.log
     dc186576fa14ff44051fb5736a2647264fcf296f893f9b302e89a5a6783ed3cb     2357 B  red_repro_v2_final.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_repro_v2_final.stderr.log
     059e942a7c5660a55d5a2fe99bdeef3ae014c0df2f783d99ad6f2815e2d237e5    15175 B  red_repro_v2_final.stdout.log
     1d453edb2963774b670d5f604547906997454c3a59b306f27ecb87490c871713    40176 B  red_repro_v2_repro_ce_findings.py
     2f3f238a4f3a4b7ae2d8ce91086ec6da24e9914f741e5802feaba23be0ae9e44    34591 B  red_repro_v2_sandbox_lib.py
     ff9e652fcf5d60366f28e40879b6c7416fa890bd54b323c07ec92c63f7c64754     2867 B  red_s10p2_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_s10p2_prefix.stderr.log
     1acd871b777ab614252464cb51ad83cdf0f2c3c60b8e6175afad0e17c056584d     9737 B  red_s10p2_prefix.stdout.log
     9f458d193de27aacaae62467504c1a589e7ed32806d3cc34166e4951ed2eb513     2835 B  red_s10p2c_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_s10p2c_prefix.stderr.log
     48a261b4eff7d6daa06606317f93a88d5058de94ed854ff24ea6b5b55c4eb81d     6246 B  red_s10p2c_prefix.stdout.log
     7690cee770021a963f8572f87dc177089de83bf608c4bed137b6f17b466440b5     2819 B  red_t75_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  red_t75_prefix.stderr.log
     6e4d318203c0a2ff27c7e52be43ff524055b6a886583ac97ae7908ee25f1bd94     3766 B  red_t75_prefix.stdout.log
     ad2eb06f2c8b6eb0dedae9691ecf86077ae792481b5d98b788cff658c141ade9    44385 B  repro_ce_findings.py
     a19d2935f7a455e6b82e9bb5634757a8e7114657124784d765d5b5573cab904e    15151 B  repro_v3_findings.py
     c7cf5ba17cdee52ba6c303591c0fe7adfe96bdcb8ecbf6f0a33ecf574a321074     4166 B  run_logged.py
     2f3f238a4f3a4b7ae2d8ce91086ec6da24e9914f741e5802feaba23be0ae9e44    34591 B  sandbox_lib.py
     bf49e90ec401e88ec4957f9890ac09dadd87eadecd8de9c195fb2ee1ca00432a     2807 B  selftest_runner.meta.txt
     eb066f0b680cf1ea782806b7b4afa79569e90ef66195deeb147214e8cbd5e0a3   103786 B  selftest_runner.py
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  selftest_runner.stderr.log
     018e2e0a17bcc794c648557411ddffedd3c46f867b604ecf553742814155470f    27296 B  selftest_runner.stdout.log
   - 주 세션 파일 (36 · 15 · 모두 HEAD 7689ffb3 · 위 38 은 바꾸지 않음 — 주 세션이 위 표의 sha · 크기를 디스크와 다시 대조해 38 / 38 같음):
     run_logged_main.py        : 주 세션의 기록 틀 (run_logged.py 와 다른 점 셋 · 15)
     aggregate_mutation_r3.py  : 세 조각 요약 JSON 을 읽기만 해서 합계를 냄 (입력마다 sha256) → main_mutation_aggregate.txt
     main_red_repro_v2.* · main_green_repro_new.* · main_red_s10p2c_prefix.* · main_red_s10p2_prefix.* · main_red_pc1_v2.* · main_red_t75_prefix.* · main_selftest_runner.*
                               : 하위 작업의 같은 이름 (main_ 뺀) 기록을 주 세션이 다시 돌린 것 (red_repro_v2 ↔ main_red_repro_v2 · 거울은 _main_pm/)
     mutation_proof_r3_{1,2,3}.{meta.txt,stdout.log,stderr.log} · mutation_proof_r3_{1,2,3}_summary.json : 변이 증명 세 조각 (6-2)
     af262c5de2677139ffabb459b574ecf9eddb6ece1d15bd195de230419aee9d3a     3500 B  aggregate_mutation_r3.py
     35ef0d1521442441ee19678a2b335b3fd2f728ecb63eab3f6d203e39e222609c     3338 B  main_green_repro_new.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_green_repro_new.stderr.log
     ca145abda2c2bbaa22bc436d58050e2bdc550312e1fe56332c17c84799fefacc     7802 B  main_green_repro_new.stdout.log
     918f64cd9f7bd932bfcfdd9fdd6c483ebdeab98cd80cec2428421c3aa3160cce     1471 B  main_mutation_aggregate.txt
     1275f55b95d0961cef4899eb399ef20ffb3531cf17074b21d556f1ab25de72c9     3324 B  main_red_pc1_v2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_pc1_v2.stderr.log
     87a59048b75176a8cee0804bbb0a90f2b980c3666c99fb82bccffbe7073b08e1     2471 B  main_red_pc1_v2.stdout.log
     c31daed1d42335b70023d697fa9592b6dd7c3a972a40fb991c4df4acb30334d9     3335 B  main_red_repro_v2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_repro_v2.stderr.log
     6aff33adc7aa69baebf203ea59954a93c9f9c8662ab95e49537ec872c0d705fe    15174 B  main_red_repro_v2.stdout.log
     03c52cee13f66b6190818639a62e82e49e80f45e6bc7203925bf68c4b092dcdd     3377 B  main_red_s10p2_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_s10p2_prefix.stderr.log
     783dbf85d427243347063891e93756a40ed91ff73f0f3a2e22695355d3fd2595     9741 B  main_red_s10p2_prefix.stdout.log
     20da493023d87d2e57d93b959985ea27cb4c89da2ddb1af158e90c4db4d6f0d5     3345 B  main_red_s10p2c_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_s10p2c_prefix.stderr.log
     e4a4711d76bb52b07437e43dfc642eca6b6315946caacd93a364e4d9d9082f15     6251 B  main_red_s10p2c_prefix.stdout.log
     34439c8558af9bc855a088beaafc44d7fd8cd28929f81a9c5b00e6b5ea4370e9     3329 B  main_red_t75_prefix.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_t75_prefix.stderr.log
     3836156983a16a6d5c1cc5dcc087a0ee462d36aaceee9e621ef8bdd5eb30fcce     3777 B  main_red_t75_prefix.stdout.log
     3b01ddc686fd21596539525beda1e5e5a6b75def55d5b9651e2693f716ebf704     3324 B  main_selftest_runner.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_selftest_runner.stderr.log
     e032cc88135739aa9a651e8866ef34a0fe25924f4564aa8f805191b511687783    27296 B  main_selftest_runner.stdout.log
     9b0e13c25c917e8a6e45501a540735f3d03726e23e880f1abab38213a8d5828a     3593 B  mutation_proof_r3_1.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r3_1.stderr.log
     64b85a417c52592529ff8ee001143759f59fcacf938a612900ad48fdef0e002d    20175 B  mutation_proof_r3_1.stdout.log
     5e0f543c2e633e45db80adfc6231c7224892cda0ac61b0d2200eb40014dcffcf    37523 B  mutation_proof_r3_1_summary.json
     6fbe3321677fef1109a1f09270b0845c1e0c6bca78faae75235f5a355bb7ad56     3584 B  mutation_proof_r3_2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r3_2.stderr.log
     dab4bccd47e16111019bc9ebc5e8f81df6114c5a641c2187f66754d33a4f745d    19465 B  mutation_proof_r3_2.stdout.log
     33290004510b5220fd36e5feebcfb456afbeeb3d22e1dadbd823871cbcbe0b96    34907 B  mutation_proof_r3_2_summary.json
     e82c90b99bfea31390b42fa4573dfd1a0e400b9be96300fe81196a043118a3a9     3584 B  mutation_proof_r3_3.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r3_3.stderr.log
     3c33f6fd9a9726c74e0c6af619d7f7054ed223ef90451bbbdbed77c3660423f5    21441 B  mutation_proof_r3_3.stdout.log
     9fb9d06984ffb7cff2b502404ef5391e974a217f74621a9d212e02d6cccb5fe7    35607 B  mutation_proof_r3_3_summary.json
     0d705b98940160a63e37fc07345980c0a45e5ae2b2cf1726cd3e363f4decf26b     5768 B  run_logged_main.py
   - 이 폴더에 두지 않음 (기록 밖): WORKING_STATE.md (작업 메모) · _dev* · _devtmp/ (거울 rec3_pm_* · rec_pm_* · pm_* · 개발 요약 JSON · 조각 계획 · 탐침) ·
     _probe_git/ · _superseded/ (1 차 기록 r1_3c6c583d_* · 2 차 기록 r2_f637b8d1_* · 1 차 전 pre_selfreview_* · 끊긴 aborted_*) · _tmp/ ·
     _main_pm/ (주 세션의 고치기 전 판 거울 — make_prefix_mirror.py 가 git show 로 다시 만든다 · 15)
   실행 (이 폴더에서): /usr/bin/python3.11 -I -B repro_ce_findings.py --target v2|new --repo /home/user/Yonghoon-DEM-DFT
                       /usr/bin/python3.11 -I -B selftest_runner.py --repo /home/user/Yonghoon-DEM-DFT
                       /usr/bin/python3.11 -I -B mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 3 --only <6-2 의 조각> [--summary-out F]
                       /usr/bin/python3.11 -I -B make_prefix_mirror.py /home/user/Yonghoon-DEM-DFT <빈 폴더> s10p2c|s10p2|t75|v2  →
                         selftest_runner.py --code-root <폴더> --only <4-3 · 4-2 · 4 의 RED 사례>
   (저장소의 근거 폴더로 옮긴 뒤에도 --repo 로 저장소 뿌리를 주면 같다 — 시험은 저장소를 읽기만 하고 사본으로 돈다.)

15. 주 세션 기록 (2026-12-16 · 주 세션 · 원장 §190 · 규율 1 — 하위 작업 (1–14) 과 따로 같은 시험을 다시 돌려 같은 수를 얻었는지 본다 · 변이 증명의 기록 실행은 주 세션만)
   - 대상 코드: 확정 실행기 81b8c414… · 하네스 55e48f5c… — 주 세션의 보존 커밋 7689ffb3f0386e240f57396c1d793fc6206eabd8 (부모 39c3ef9d · 실행기 한 파일 · 실행 승인 아님) 에
     커밋된 바이트 (기록마다 meta 의 repo_head 주석이 '커밋됨 (작업트리 = HEAD blob)' 을 잰 값으로 적는다). 시험 파일은 하위 작업 3 차 최종 그대로 (14 의 sha).
   - 기록 틀: run_logged_main.py (sha256 0d705b98940160a63e37fc07345980c0a45e5ae2b2cf1726cd3e363f4decf26b · 주 세션이 씀) — run_logged.py 와 같고 다른 점 셋 (그 docstring):
     ① repo_head 주석 = 잰 값 (실행기 · 하네스마다 작업트리 sha 와 git show HEAD:<경로> sha 를 견줌 — run_logged.py 의 고정 문구 '작업트리의 미커밋 파일' 은 하위 작업 때
     사실이었고 주 세션 때는 아니어서) ② 실제 저장소의 .git/index sha256 · git status 줄 수 (--no-optional-locks · --ignored 포함) 를 시작 · 끝에 (repo_start · repo_end) ·
     끝의 HEAD (repo_head_end) ③ LOCAL 에 자기 자신. 기록 도중 이 폴더의 LOCAL 파일 · 실행기 · 하네스를 바꾸지 않았다 (meta 의 sha 는 끝난 뒤 잼).
   - 고치기 전 판 거울: make_prefix_mirror.py 로 _main_pm/{s10p2c,s10p2,t75,v2} (git show 로 다시 만드는 사본 — 근거에 넣지 않음 · 각 기록 stdout 머리줄에 거울의 실행기 sha).
   - 기록 (모두 이 폴더에서 · -I -B · 저장소는 읽기만 · stderr 0 B · repo_start = repo_end = HEAD 7689ffb3 · .git/index fe136f28… · status 줄 0 · SP₀ 없음):
     | 기록 | 부름 | 결과 | 시각 (UTC) | rc | stdout |
     | main_red_repro_v2 | repro_ce_findings.py --target v2 | 0 / 49 PASS (49 모두 이름 붙은 FAIL) | 09:43:19 → 09:44:22 | 1 | 15,174 B · 6aff33ad… |
     | main_green_repro_new | repro_ce_findings.py --target new | 49 / 49 PASS | 09:44:22 → 09:45:12 | 0 | 7,802 B · ca145abd… (하위 작업 green_repro_new 와 바이트까지 같음) |
     | main_red_s10p2c_prefix | selftest_runner.py --code-root _main_pm/s10p2c --only T77a,T77b,T77d,T77e (실행기 f637b8d1…) | 0 / 4 (FAIL 4 · UNREACHED 0) | 09:45:27 → 09:45:33 | 1 | 6,251 B · e4a4711d… |
     | main_red_s10p2_prefix | … --code-root _main_pm/s10p2 --only T27c,T76a,T76b,T77a,T77b,T77c,T78,T79a,T79b,T80a,T80b (3c6c583d…) | 0 / 11 (FAIL 11 · UNREACHED 0) | 09:45:33 → 09:45:46 | 1 | 9,741 B · 783dbf85… |
     | main_red_pc1_v2 | … --code-root _main_pm/v2 --only T80a,T80b (v2 8f8262b7…) | 0 / 2 (FAIL 2 · UNREACHED 0) | 09:45:46 → 09:45:47 | 1 | 2,471 B · 87a59048… |
     | main_red_t75_prefix | … --code-root _main_pm/t75 --only T75a,T75b (831ed5ce…) | 0 / 2 (FAIL 2 · UNREACHED 0) | 09:45:47 → 09:46:02 | 1 | 3,777 B · 38361569… |
     | main_selftest_runner | selftest_runner.py --repo /home/user/Yonghoon-DEM-DFT | 150 / 150 PASS (FAIL 0 · UNREACHED 0 · 예외 0 · 188.0 s) | 09:46:08 → 09:49:23 | 0 | 27,296 B · e032cc88… |
     | mutation_proof_r3_1 | mutation_proof_runner.py --jobs 3 --only <6-2 조각 1> --summary-out mutation_proof_r3_1_summary.json | 6-2 표 | 09:49:29 → 10:45:33 | 0 | 20,175 B · 64b85a41… |
     | mutation_proof_r3_2 | … <조각 2> | 6-2 표 | 10:45:42 → 11:37:49 | 0 | 19,465 B · dab4bccd… |
     | mutation_proof_r3_3 | … <조각 3> | 6-2 표 | 11:37:57 → 12:28:45 | 0 | 21,441 B · 3c33f6fd… |
   - 합계 (aggregate_mutation_r3.py sha256 af262c5de2677139ffabb459b574ecf9eddb6ece1d15bd195de230419aee9d3a — 세 요약 JSON 을 읽기만 · 주 세션이 씀 ·
     /usr/bin/python3.11 -I -B aggregate_mutation_r3.py . > main_mutation_aggregate.txt · rc 0 · 1,471 B · sha256 918f64cd9f7bd932bfcfdd9fdd6c483ebdeab98cd80cec2428421c3aa3160cce):
     변이 146 · 잡힘 146 · 기대 사례 249 = 실행된 FAIL 249 + UNREACHED 0 (+ 그 밖 0) · 덤 변이 18 (사례 309 · 그중 UNREACHED 0) · 대조군 3 / 3 (150 / 150 · 186.7 · 177.6 · 170.6 s) ·
     표지 0 · stderr 0 B · 시험 틀 예외 0 · 변이 이름 146 · 겹침 0. 입력: mutation_proof_r3_1_summary.json 37,523 B · 5e0f543c… · _2 34,907 B · 33290004… · _3 35,607 B · 9fb9d069….
   - 기록 열 개의 meta 를 서로 견줌 (주 세션 · 읽기만): 입력 sha (대상 두 파일 · 고정 도구 넷 · 재봉인 v3 실행기 · 하네스 · 시험 폴더 LOCAL 9) 가 열 개 모두 같고 · repo_head = repo_head_end =
     7689ffb3 · repo_start = repo_end (.git/index fe136f281b00bfd1a403c8eafc68b14f221873e1666cffea0ba8291ba77692d9 · status 줄 0) · rc 는 RED 다섯 1 · 나머지 다섯 0 · stderr 모두 0 B.
     마지막 기록 뒤 (12:28:50Z) 다시 봄: HEAD = origin = 7689ffb3 · status 줄 0 · .git/index 같음 · SP₀ 없음.
   - 하위 작업의 같은 기록과 견줌: 재현 v2 0 / 49 · 새 49 / 49 · RED 0 / 4 · 0 / 11 · 0 / 2 · 0 / 2 · 합성 150 / 150 — 수가 모두 같다 (시간만 다름).
   - 이 폴더를 저장소 근거 폴더로 옮길 때 파일마다 sha256 을 대조한다 (주 세션 · 새 폴더 · x 모드 · 링크 거부 — 결과는 원장 §190).
