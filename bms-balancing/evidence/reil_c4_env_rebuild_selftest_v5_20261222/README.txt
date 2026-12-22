REIL C4-ENV 재구축 (REIL-C4ENV-REBUILD · 2a) — CG 정정 세대 (요청서 v5 의 대상) 의 합성 시험 근거 폴더
2026-12-22 · 원장 §197 (두 창의 v4 회신 · 대조표) · §198 (1저자 결정 AA1–AA5) · §199 (이 폴더를 넣은 요청 커밋)
경로: bms-balancing/evidence/reil_c4_env_rebuild_selftest_v5_20261222/

이 폴더의 시험은 모두 합성이다 — 임시 git 저장소 (샌드박스) · 가짜 단계 명령 · 가짜 11 월 RECORD. venv · pip · 내려받기 · 설치 · emit · check · 게이트 · precheck · 재구축 실행 · 네트워크 ·
REIL 자료 · util_LFP · COMSOL 은 0 이다. 이 문서는 어떤 실행의 승인도 아니다.
- 진짜 SP₀ (옛 경로) 는 만들지 않았다. 하네스는 늘 샌드박스 cfg 로만 불렀고, 시험 틀이 부르기 앞뒤로 SP₀ 가 없는지 보고 생기면 즉시 멈춘다 (한 번도 없었음).
- 진짜 저장소는 읽기만 했다 — 기록마다 meta 에 시작 · 끝의 HEAD · .git/index sha256 · status 줄 수 · 두 코드 파일의 sha 를 적었다 (시작 = 끝).
- 진짜 환경 변수의 값은 어디에도 옮기지 않았다 (이름만). 시험이 심는 값 · 서명 도구는 가짜다. 진짜 서명 도구는 git 사실 탐침 (§7) 에서만, 임시 저장소에 썼다 (키 · 값은 적지 않음).
- 개발과 기록 모두 주 세션이 했다 (이번 판은 하위 작업 없음). 리뷰어가 준 코드는 돌리지 않았다 — 재현 시험은 두 회신의 글을 읽고 새로 썼다.
- 해석기 /usr/bin/python3.11 (CPython 3.11.18 · -I -B) · git 2.43.0.

대상 코드 (보존 커밋 넷째 d867abdd06d5bb4d4d1ef02a1902fffaae1c4e3b 의 blob · '실행 승인 아님' · 앞의 셋은 §6 의 '버린 고정'):
  bms-balancing/scripts/reil_c4_env_rebuild_run.py      sha256 d3366812723a2d86cda4b3ee9cd6c11ad515fa51b2accccdcab23ae5cf65825a (165,034 B · 2,034 줄)
  bms-balancing/scripts/reil_c4_env_rebuild_harness.py  sha256 6e811441b6b5ef1bc3426c62887228d863b08b314d585854bd4b7da660a063ae (30,982 B · 475 줄)
고치기 전 (v4 의 요청 커밋 90a915c87419289774d5a79e3773c11f6db5f4b6 의 blob · RED 의 대상):
  실행기 e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4 (152,222 B · 1,934 줄) · 하네스 c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528 (27,297 B · 435 줄)
v4 대비 원문 diff: rebuild_run_vs_v4.diff (+150 −50 · 49,856 B) · rebuild_harness_vs_v4.diff (+58 −18 · 12,520 B) — 줄 수는 머리 두 줄을 뺌 · 각 .meta.txt 에 두 입력 · 출력의 sha.
부르는 고정 도구 넷 (대조기 b7458055… · 프로필 408afc4b… · 게이트 ad0e38d5… · env_profile 83b0d836…) 은 고치지 않았다 (기록마다 meta 에 전체 sha).


1. RED — 재현 시험을 먼저 쓰고 v4 코드에서 실패를 봄
   red_repro_v4.* : repro_v5_findings.py --target v4 → 2 / 33 PASS (rc 1 · stderr 0 B · 2026-12-22T10:04:33Z → 10:05:17Z · 44 s). 시험은 v4 의 바이트를 git show 로 꺼낸 샌드박스 사본에서 돈다.
   PASS 둘 (R5-B1e · R5-B2e) 은 대조군이라 처음부터 통과해야 맞다. 나머지 31 은 모두 이름 붙은 FAIL 이다 (예외로 끝난 것 0). v4 가 틀린 모습:

   R5-B1a  추적 env 가 있어도 하네스 precheck 가 rc 0 · SP₀ 를 만듦 · 진단 파일에 씀 (GIT_TRACE 3,041 B · GIT_TRACE_SETUP 9,795 B · GIT_TRACE2_EVENT 63,775 B)
   R5-B1b  실행기를 바로 불러도 같음 (rc 0 · 3,041 · 9,795 · 63,982 B)
   R5-B1c  정상 precheck 뒤 run 에만 GIT_TRACE → run 이 끝까지 가서 게시하고 진단 파일에 6,150 B
   R5-B1d  허용 밖 설정 키 일곱을 하나도 시작 검사에서 막지 않음 (다섯은 rc 0 · 줄바꿈 · 빈 키는 SP₀ 를 만든 뒤 git 이 실패해서야 rc 2)
   R5-B1f  훅 둘 (reference-transaction · post-index-change) 이 돎 — 저장소의 .git/hooks 와 사용자 설정 core.hooksPath 둘 다
   R5-B1g  core.fsmonitor 프로그램이 32 번 돎 (저장소 설정 · 사용자 설정 각각)
   R5-B1h  사용자 무시 목록이 보호 경로의 새 파일을 가려 precheck rc 0
   R5-B1i  사용자 설정에 켠 것이 모두 돎 (필터 · textconv · fsmonitor · 훅 · 서명 확인 · 추적 파일 셋)
   R5-B1j  precheck 가 승인 밖 파일을 만듦 (심은 프로그램의 표지 넷) · run 이 추적 파일을 바꿈
   R5-B2a  대체 ref 가 원장 한 줄을 바꿔 보이게 하면 precheck · run 모두 rc 0 이고, 게시한 커밋이 원래 부모 대비 E2 밖의 파일 (원장) 을 바꿈
   R5-B2b  정상 precheck 뒤에 생긴 대체 ref 도 거부하지 않고 게시
   R5-B2c  실행 중에 생긴 대체 ref + 그 내용의 스테이지 → ok 참 · rc 0 으로 게시했는데 원래 부모 대비 E2 밖의 파일이 바뀜
   R5-B2d  실행 중에 생긴 대체 ref 만 있을 때는 거꾸로 멀쩡한 실행을 '범위 밖 스테이지' 로 멈춤
   R5-B2f · g  묶인 (packed-refs) 대체 ref · 접붙임 파일을 보지 않음 (precheck rc 0 · 문제 0)
   R5-IF1a · b  관측 실패 · E2 차이 잔류 + 최종 기록 쓰기 실패 → stderr 줄이 '실제 index 의 E2 맞춤 끝남' 이라 적음
   R5-IF1c  맞춤 명령의 결과와 관측한 차이 수를 따로 적는 칸이 없음
   R5-IF1d · e  바깥 기록 (outer_return.json) 쓰기 실패 → 하네스가 예외 (OSError) 로 끝나고 손 확인 안내가 없음
   R5-IF1f · g  로그 해시를 얻지 못해도 rc 0 · 안내 없음
   R5-X1   SSLKEYLOGFILE 이 자식 (pip 자리) 에 넘어감
   R5-X2   서명 임시 파일이 물려받은 TMPDIR 에 생김
   R5-X3   저장소 자신의 필터 · textconv 설정이 있어도 거부하지 않고 그 프로그램이 돎
   R5-X4   서브모듈 (gitlink) 이 있으면 status 가 안쪽 저장소의 git 을 부르고 그쪽 필터가 돎 (rc 0 · 문제 0)
   R5-X5   보호 폴더의 파일이 바뀌었는데 index 의 숨김 표시 때문에 '변경 0' 으로 보고 rc 0 (assume-unchanged · skip-worktree 둘 다)
   R5-X6   위 셋이 실행 중에 생기면: 필터 → 돌고 게시 · 서브모듈 → 안쪽 필터가 돎 · 숨김 표시 + 바뀐 보호 파일 → ok 참 · rc 0 으로 게시
   R5-X7   저장소 자신의 설정 셋 (core.ignoreCase=true · fileMode=false · symlinks=false) 각각에서 보호 폴더의 바뀐 것 (대소문자만 다른 새 파일 · 실행 권한 · 링크가 파일로) 을 '변경 0' 으로 보고 rc 0
   R5-X8   출력 자리가 꽉 차 precheck 의 JSON (6,736 B) 을 하나도 쓰지 못했는데 rc 0 · stderr 0 B — 파이썬 3.11 은 스크립트 본문이 끝날 때 난 출력 실패를 지운다 (출력 4,097–8,191 B 이면 rc 도 그대로 · 개발 때 크기를 바꿔 가며 잼)
   R5-X9   물려받은 PYTHONPYCACHEPREFIX · PYTHONOPTIMIZE · PYTHONWARNINGS · _PYTHON_HOST_PLATFORM 이 단계에 넘어가, 격리 (-I) 없이 도는 안쪽 파이썬이 컴파일 결과 (.pyc) 여덟을 R · E2 밖에 쓰고도
           precheck · run 모두 rc 0 (뺀 이름의 기록에도 없음). S1 의 venv 가 안쪽에서 ensurepip 을 -I 없이 부르는 꼴을 가짜 S1 로 흉내 낸 것이다


2. 고침 (자세한 자리 · 줄 번호는 요청서 v5 §A · 두 코드 파일의 docstring '(v5 판 …)' 단락)
   CG-B1  시작 검사 foreign_git_env (실행기 · 하네스에 같은 함수): 이름이 GIT_ 로 시작하면 아는 이름 · 아는 설정 키만 통과 · 나머지는 이름만 적고 rc 2. 하네스는 첫 쓰기 전 · 실행기는 첫 git 전.
          Run.git: 물려받은 GIT_* 를 모두 빼고, 호출마다 고정 인자 (GIT_FLAGS) 와 고정 env (GIT_ENV) 를 붙인다. 시스템 · 사용자 설정은 닫는다 (GIT_ENV_CLOSED) —
          commit.gpgsign 읽기 · commit-tree · update-ref 셋만 사용자 설정을 연다 (서명 · 이름).
   CG-B2  고정 인자에 --no-replace-objects · checks 가 대체 ref (목록을 못 읽어도) · 접붙임 파일을 문제로 적는다.
   CG-IF1 실행기: Run.index_reset (맞춤 명령) · Run.index_e2_left (관측한 차이 수) 를 따로 둔다. publish_text 는 참 + 0 일 때만 '끝남'. 게시됨 · 미상인데 정상이 아닌 문장마다 PUSH_HOLD.
          하네스: 안내를 바깥 기록보다 먼저 stderr 에 · run 의 rc 0 · 2 밖 모든 끝에 · 바깥 기록 · 로그 해시가 빠지면 rc 0 이 아니다 · stderr 가 끊겨도 예외로 끝나지 않는다 (say).
   더한 것 (검토 지적이 아님 · 주 세션): SSLKEYLOGFILE 을 자식 env 에서 뺌 · 사용자 설정을 여는 셋의 TMPDIR = R/tmp · 훅 설명 바로잡음 · status 의 비교 규칙 다섯 (core.checkStat · trustctime · ignoreCase · fileMode · symlinks) 고정 ·
          precheck 의 JSON 을 그 자리에서 내보냄 (flush — 쓰지 못하면 예외 · rc 0 이 아니다) ·
          child_env — 물려받은 PYTHON* · _PYTHON* 은 PYTHONUNBUFFERED 하나 (PY_KEEP) 말고 모두 뺌 (v3 · v4 는 이름 넷만 · 뺀 이름은 removed_py_names) ·
          require_plain_repo — status 가 남의 프로그램을 돌리거나 변경을 말하지 않게 하는 저장소 상태 셋 (저장소 자신의 필터 · textconv 칸 / 서브모듈 / index 의 숨김 표시) 이 있으면 첫 status 앞에서 멈춤
          (precheck · S0 · S10).
   운영 고정값: request_rel = 요청서 v5 · 보호 파일 + 요청서 v4 · 감시 경로 + 이 폴더.
   개발 중 잰 것 (기록 밖): 사용자 설정을 닫으면 상태 비교에 쓰던 두 값도 사라져 진짜 저장소의 전체 status 한 번이 51 s 걸렸다. 두 값을 고정 인자로 옮긴 뒤에는 0.1 s · 0 줄이다
   (비교 규칙은 v4 때와 같다).


3. GREEN · 합성 시험 전체
   green_repro_new.* : repro_v5_findings.py --target new → 33 / 33 PASS (rc 0 · stderr 0 B · 2026-12-22T10:04:33Z → 10:05:10Z · 37 s)
   selftest_runner.* : run_parallel.py → 279 / 279 PASS · FAIL 0 · UNREACHED 0 · 예외 0 (rc 0 · stderr 0 B · 2026-12-22T10:05:17Z → 10:06:27Z · 70 s)
   - 279 = 앞 세대 228 (하나도 빼지 않음) + 재현 33 + 새 사례 18 (§5).
   - 시험 함수 단위로 16 조각을 만들어 여섯씩 함께 돌린다. 사례마다 자기 샌드박스를 쓰므로 서로 기대지 않는다. 사례 · 판정식은 한 줄로 돌릴 때와 같고, 합칠 때 '조각의 합 = 전체 ID · 겹침 0 ·
     조각 rc 0' 을 확인한다. 변이 증명의 대조군 (§6) 은 같은 279 를 프로세스 하나로 돌린 것이라, 나누지 않은 결과도 같이 남는다 (모두 PASS).


4. 바뀐 기대 (앞 세대 사례 · 약하게 한 판정 0)
   T27     운영 계획 고정값 — 요청서 v4 → v5 · 보호 파일에 요청서 v4 · 감시 경로에 v5 근거 폴더
   T27d    막는 목록 (재지정 일곱 이름) → 허용 목록 · 고정 인자 · 고정 env · 두 파일의 같은 함수 · 안내 문장 · 자식에 남기는 PYTHON* 은 PYTHONUNBUFFERED 하나
   T29b    하네스가 종료 시각 env 를 넘기는 글자 꼴 (재지정만 거르던 줄이 없어짐)
   T103a   거부 JSON 의 칸 이름 redirect_vars_present → git_env_refused
   T103b   GIT_PAGER 는 이제 거부 (AA2) — 허용된 GIT_TERMINAL_PROMPT 만 있으면 통과
   R-N2b · R-N2d  index 를 읽을 수 없음 → 두 갈래를 다 본다: ① 깨진 index 는 이제 첫 읽기 (ls-files) 의 실패가 첫 원인 (status · diff --cached 를 부르기 전) · ② status · diff --cached 만 실패하면
           (가짜 git) 앞 판의 판정식 그대로
   T91a · b 는 이름표의 글만 바꿨다 (판정 그대로). 감시 (spy_pre) 는 하위 명령의 자리를 고정 인자를 건너뛰어 찾는다.
   강해진 판정: T77a–e · T78 · T79a · b · T84 · T85 · T104 · T105 · T107 · T109–T114 에 'push 하지 않는다' · T77a–c · T79a · b · T81b · T84 · T85 · T105 · T107 · T114 에
   real_index_reset · real_index_e2_left. (줄은 selftest_runner.py 에서 HOLD · real_index_ 로 찾는다.)
   시험 프로세스의 GIT_* 가운데 허용 밖의 이름은 시작할 때 뺀다 — 부른 셸에 따라 판정이 달라지지 않게.


5. 새 사례 (재현 33 밖의 18)
   T119a · b  허용 목록 단위 (실행기 · 하네스 각각) — 막아야 할 이름 51 · 통과해야 할 설정 키 꼴 4 · 막아야 할 키 16
   T120a · b  precheck + run 의 모든 git 호출 (60 넘게) 이 같은 고정 인자로 시작하는지 · 받은 GIT_* 와 TMPDIR 이 고정 표와 같은지
   T121       게시 상태 문구 36 조합 — '맞춤 끝남' 은 한 자리 (게시됨 · 명령 rc 0 · 관측 0) 에서만
   T122a–e    하네스의 끝: 안내가 기록 쓰기보다 먼저 · precheck 의 기록 쓰기 실패 · 실행기 rc 2 를 덮지 않음 · 끊긴 stderr · rc 1 · 3 · 120 에 안내, rc 2 에는 없음
   T123a · b  include 로 끌어온 필터도 거부 · 실행기의 git 이 부르지 않는 설정만 있으면 정상 (대조)
   T124a–c    저장소 설정 · 대체 ref 목록 · index 목록을 읽지 못하면 거부 (없는 것으로 보지 않음)
   T125       실행 · 출력 설정을 모두 켠 사용자 설정 + 서명 켬 → 돈 바깥 프로그램 = 서명 도구 한 번
   T126       실행 중 접붙임 파일이 생겨도 게시 = 원래 부모 대비 정확히 E2 (대조)
   T127       맞춤 실패 + 최종 기록 쓰기 실패 → stderr 줄에 '맞춤 실패' · 손 맞춤 명령 · push 보류


6. 변이 증명 (mutation_proof_runner.py · 변이 323 · 기대 사례 (변이 × 사례) 590)
   판정식은 앞 세대와 같다: 장치 하나를 끈 사본에서 279 사례 전체를 돌려, rc 1 이고 기대 사례가 모두 PASS 가 아니면 '잡힘'. 조각마다 변이보다 먼저 변이 없는 대조군 (모두 PASS · 예외 0) 을 돌린다.
   - 323 = 앞 세대 232 − 은퇴 2 + 새 93.
     · 원문 · 기대 그대로 213.
     · 자리 옮김 17 (원문이 바뀐 자리를 같은 장치의 새 자리로): M20 · N28 · N29 · X38 · X41 · X73 · F12 · F17 · F18 · F19 · F20 · F23 · F35 · F37 · F38 · F39 · F63.
       그 가운데 열은 기대 사례를 **더했다** (뺀 것 0): M20 + R5-X9 / N28 + T120a · T27d / X41 + T120b / X73 + R5-IF1c · T81b / F17 + R5-B1a · T103b / F18 + R5-B1b / F20 + T120b / F23 + T29b / F35 + T122a · T122e / F37 + T122e.
     · 은퇴 2: F21 · F22 (막는 목록 REDIRECT_VARS 의 변이 — 그 목록이 없어졌다 · 허용 목록 쪽은 H01–H18).
     · 새 H01–H93: 허용 목록 H01–H18 · git 의 고정 env · 설정 닫기 H19–H31 · 고정 인자 H32–H39 · 저장소 자신의 설정 H40–H43 · H47 · 대체 ref · 접붙임 H44–H46 · 맞춤 두 칸 H48–H54 ·
       push 보류 H55–H63 · SSLKEYLOGFILE H64 · H65 · 하네스의 끝 H66–H77 · 고정값 H78 · H79 · 서브모듈 · 숨김 표시 · S10 에서 다시 봄 H80–H85 · status 의 비교 규칙 H86–H88 · precheck 출력 H89 · 자식에 남기는 PYTHON* H90–H93.
   - 네 조각으로 나눠 (목록을 하나씩 돌아가며 나눔 — k 번째 조각 = k 번째 · k+4 번째 · …) 차례로 돌렸다. 조각 안에서는 여러 변이가 함께 돈다 (표의 '함께' 칸) — 변이마다 자기 거울 · 임시 폴더 · 표지를
     쓴다. 그 사이 컨테이너가 두 번 다시 시작됐다 (12:13Z · 14:34Z 무렵). 다시 시작할 때마다 저장소 · 기록 폴더 · 실행기의 고정값이 그대로인지 먼저 봤다 (어긋남 0).
     첫 번은 조각 1 이 끝난 뒤라 조각 2 를 그 뒤에 시작했다. 두 번째는 조각 3 의 첫 시도 (13:16:45Z 시작 · 대조군 279 / 279 + 변이 80 모두 잡힘 · 하나 남음) 와 조각 4 의 첫 시도 (14:27:57Z 시작 · 대조군 도중) 를
     끊어 요약이 남지 않았다 — 둘 다 버리고 (이 폴더에 넣지 않고 세지 않음) 처음부터 다시 돌렸다. 시간을 줄이려고 조각 4 의 대조군 (한 벌) 은 조각 3 의 마지막 변이들과 겹쳐 시작했다 (조각 3 의 끝보다 5 분 앞) —
     그 대조군도 모두 통과했다. 덤 (기대 밖에서 함께 실패한 사례) 이 있는 변이는 앞 세대 기록과 하나씩 견줬다 — 앞 세대에서도 난 덤 · 끈 장치를 함께 보는 새 사례 · v5 에서 바뀐 코드 (목록을 읽지 못하면 이제 거부 · 실행기가 rc 0 · 2 밖으로 끝나면 하네스가 손 확인 안내) 로 모두 설명되고, 부하 때문으로 보이는 실패는 없었다. 거의 모든 사례가 함께 실패한 H26 · H27 은 닫혀 있던 시스템 설정 (git-lfs 필터) 이 보이게 돼 v5 의 새 점검이 시나리오마다 거부한 것이다. 조각 인자 = 이 폴더의 mutation_part_{1..4}.txt.
     | 조각 | 변이 | 함께 | 시각 (UTC) · 걸린 시간 | rc · stderr | 대조군 | 잡힘 | 기대 사례 = 실행된 FAIL + UNREACHED | 덤이 있는 변이 (사례) |
     | 1 | 81 | 8 | 2026-12-22T10:06:37Z → 2026-12-22T11:22:25Z · 4,548 s | 0 · 0 B | 279 / 279 (379.8 s) | 81 / 81 | 147 = 147 + 0 | 19 (602) |
     | 2 | 81 | 8 | 2026-12-22T12:13:41Z → 2026-12-22T13:23:36Z · 4,195 s | 0 · 0 B | 279 / 279 (316.2 s) | 81 / 81 | 156 = 156 + 0 | 23 (650) |
     | 3 | 81 | 8 | 2026-12-22T14:35:26Z → 2026-12-22T15:52:25Z · 4,619 s | 0 · 0 B | 279 / 279 (335.4 s) | 81 / 81 | 146 = 146 + 0 | 27 (183) |
     | 4 | 80 | 8 | 2026-12-22T15:47:16Z → 2026-12-22T16:59:00Z · 4,304 s | 0 · 0 B | 279 / 279 (309.9 s) | 80 / 80 | 141 = 141 + 0 | 20 (449) |
     | 합 | 323 | 많아야 9 | 2026-12-22T10:06:37Z → 2026-12-22T16:59:00Z (조각 4 의 시작이 앞 조각의 끝과 겹침) | 모두 0 · 0 B | 4 / 4 | 323 / 323 | 590 = 590 + 0 | 89 (1884) |
     (함께 = 그 조각이 동시에 돌린 변이 수 · 합 줄은 겹친 조각까지 더한 위 끝 — 조각의 끝에서는 남은 변이만 돈다 (4 코어). 덤 = 기대 밖에서 PASS 가 아니게 된 사례 — 판정에 세지 않는다. 기대 사례가 PASS 로 남은 것 · 설정 실패 · 예외 · 표지 · 이름의 겹침과 빠짐은 0 — mutation_aggregate.txt.)
   - 개발 점검에서 드러난 것 (기록 밖 · 기대 사례만 · 2026-12-22T07:31Z–07:35Z): 처음 적은 기대가 틀렸거나 시험이 못 가른 변이 여덟을 고쳤다.
     · 시험이 못 가름 → 시험을 강하게: H09 (T119a 가 설정 칸 이름의 꼴만으로 막는지 보지 않았음 → 내용이 허용된 키를 넣어 이름만으로 막는지 보게) · H53 (맞춤 실패 + 기록 쓰기 실패를 함께 보는 사례가
       없었음 → T127 을 더함).
     · 판정 전에 예외로 끝남 → 이름 붙은 FAIL 로: X41 (T120b).
     · 기대 사례를 잘못 적음 → 그 자리를 실제로 지나는 사례로: H52 · H54 · H56 · H61 · H75.
     고친 뒤 모두 기대 사례가 PASS 아님. 뒤의 세 고정에서 더한 열넷 (H80–H93) 과 자리를 옮긴 것까지 323 모두 다시 봄 (넷째 고정의 바이트 · 2026-12-22T10:00:50Z–10:03:45Z · 174.0 s · 문제 0).
   - 버린 고정 셋 (밝힘 · 이 폴더에 넣지 않고 위의 어느 수에도 세지 않음). 멈춘 까닭은 셋 다 시험 결과가 아니라, 보내기 전에 주 세션이 찾은 코드의 빈틈이다:
     · 첫 보존 커밋 a0829cb24b119dae95c6a660f349832eeec5f681 (실행기 88731adf…): RED 2 / 27 · GREEN 27 / 27 · 합성 272 / 272 · 탐침 · diff 를 기록하고, 변이 조각 1 (07:41:23Z 시작 · 대조군 272 / 272 + 변이 13 모두 잡힘) 과
       조각 2 (07:58:22Z 시작 · 대조군 272 / 272 까지) 를 돌리다 08:05Z 무렵 멈춤 — 본문을 다시 읽다가 서브모듈 · 숨김 표시 · 실행 중에 생긴 필터 설정 (R5-X4–X6) 을 찾음. 고치면서 비교 규칙 (R5-X7) 도 찾음.
     · 둘째 보존 커밋 5670a703329760a236ae53645de4bf1ee96e9a42 (실행기 650bb3a4…): RED 2 / 31 · GREEN 31 / 31 · 합성 277 / 277 · 탐침 · diff 를 기록하고, 변이 조각 1 (08:36:55Z 시작 · 대조군 도중) 을 돌리다 08:41Z 무렵 멈춤 —
       요청서의 rc 표를 한 줄씩 샌드박스에서 만들어 보다가 R5-X8 을 찾음.
     · 셋째 보존 커밋 7b96bad0e1a64c076f14213ce8c1ec2a062bbbe9 (실행기 12ec1d29…): RED 2 / 32 · GREEN 32 / 32 · 합성 278 / 278 · 탐침 · diff 를 기록하고, 변이 조각 1 (08:57:49Z 시작 · 대조군 278 / 278 + 변이 49 모두 잡힘) 을
       돌리다 09:50Z 무렵 멈춤 — 단계의 자식이 물려받는 env 를 다시 읽다가 R5-X9 를 찾음.
     이 폴더의 기록은 모두 넷째 보존 커밋의 바이트에서 처음부터 다시 돌린 것이다.

7. 탐침
   7-1. probe_git_facts.* (--sign · rc 0 · 2026-12-22T10:04:33Z → 10:04:34Z · 1 s) — 고정 인자 · env 가 이 git 에서 실제로 하는 일 34 가지를 임시 저장소에서 봄 · 기대와 다른 것 0. 설계를 정한 사실:
        · 사용자 설정의 trace2 세 파일은 env 셋을 모두 0 으로 두어야 다 꺼진다 (하나를 빼면 그 하나가 쓴다).
        · 설정을 닫아도 ~/.config/git/ignore · attributes 는 기본 자리라 읽힌다 → core.excludesFile · core.attributesFile 을 /dev/null 로.
        · 저장소 자신의 .git/info/attributes + 필터는 v5 의 인자 · env 전부로도 돈다 → 그런 설정이 있으면 거부.
        · 서브모듈이 있으면 status 가 안쪽 저장소의 필터를 돌리고, 숨김 표시가 있는 파일의 변경은 status 에 나오지 않는다 (둘 다 v5 의 인자 · env 전부로도) → 있으면 거부.
        · 저장소 설정 셋 (core.ignoreCase · fileMode · symlinks) 은 바뀐 것을 status 에서 숨기지만 고정 인자가 되살린다. 줄바꿈 변환 (autocrlf · text 속성) 과 새 파일 캐시는 숨기지 못한다.
        · update-ref · reset · add 는 reference-transaction · post-index-change 훅을 부른다 ('plumbing 이라 훅이 없다' 는 틀림) → core.hooksPath=/dev/null.
        · 접붙임 파일은 --no-replace-objects 로도 부모를 바꿔 읽게 한다 → 파일이 있으면 거부. 묶인 대체 ref 도 for-each-ref 에 보인다.
        · 부분 복제에서 없는 객체를 읽으면 내려받아 객체를 더한다 → GIT_NO_LAZY_FETCH=1 이면 실패 (rc 128).
        · 진짜 서명 도구로 commit-tree -S 한 번 (임시 저장소): 임시 파일은 정한 TMPDIR 에만 생기고 끝나면 없다.
   7-2. probe_own_config.* (rc 0 · 2026-12-22T10:04:33Z → 10:04:35Z · 2 s) — 저장소 **자신의** 설정으로 켤 수 있는 다른 프로그램 (훅 · fsmonitor · 바깥 diff 셋 · smudge · 편집기 …) 을 모두 켜고, 그것이 살아
        있음을 보통 git 으로 확인한 샌드박스에서 하네스 precheck + run → precheck 가 돌린 프로그램 0 · SP₀ 밖의 바뀐 파일 0 · run 이 돌린 것 = 서명 도구 한 번 · 커밋 = 원래 부모 대비 정확히 E2.
   7-3. 이 컨테이너 (이름만 읽음 · 기록 파일 없음): 있는 GIT_* 11 이 모두 허용 안 · 저장소 설정에 필터 · textconv 칸 0 · 서브모듈 0 · 숨김 표시 0 (index 18,169 항목) · 대체 ref 0 · 접붙임 파일 없음 · .git/info/exclude 의 규칙 0 · PYTHON* 은 PYTHONUNBUFFERED 하나 (11 월에도 넘어갔다) · LD_* 없음 · v5 의 인자 · env 로
        부른 status 0 줄 (0.1 s).
        시스템 설정에는 git-lfs 필터가 있으나 v5 의 git 은 읽지 않는다 (filter= 속성을 쓰는 파일도 저장소에 없다).


8. 남는 위험 · 시험하지 않은 것 (밝힘)
   - v4 README §9 · §10 의 목록은 그대로 유효하다 (묶음의 남은 틈 · 게시 앞 몫 60 s · 끊긴 git 의 잠금 파일 · 마지막 du 의 쓰기 몫 2 s · 승인된 대상은 글자). 바뀐 것은 셋이다: '재지정이 아닌 GIT_* 는 그대로
     넘어간다' → 이제 git 에는 하나도 넘기지 않는다 · 'update-ref 는 훅을 부른다' → 이제 끈다 · '바깥 기록 쓰기 실패 = traceback' → 이제 사유 한 줄 + rc 1.
   - 하네스 자신의 stdout 이 끊긴 채 끝나면 (예: 닫힌 파이프) 마지막 요약 줄에서 예외가 나 프로세스 rc 가 120 이다. outer_return.json 은 그 앞에 쓰였고 그 안의 rc 가 참값이다. 실행기도 stdout 에 남은 출력을 끝내 못
     내보내면 파이썬이 rc 를 120 으로 바꾼다 (run 의 출력 자리가 처음부터 꽉 찬 경우: 첫 로그에서 예외 → STOP.json · ok 거짓 · 게시 0 · rc 120). 둘 다 개발 때 샌드박스에서 잼 (기록 밖).
   - 요청서 rc 표의 드문 줄 — 첫 원인으로 멈출 때 STOP.json 쓰기 실패 (S10 은 그대로 가고 멈춤을 게시) · 예상 밖 예외 + STOP.json 쓰기 실패 (S10 · 커밋 0) · R 이나 E2 를 만들고 소유로 적기 전에 실패 (빈 폴더가 남음 · rc 2) — 은
     개발 때 샌드박스에서 만들어 글과 같음을 봤다 (기록 밖 · 합성 사례는 아니다).
   - 고정 인자 · env 의 효과는 이 컨테이너의 git 2.43.0 에서 잰 것이다 (§7-1). 다른 판에서는 모자랄 수 있다 — 요청서 §E-3 4 에서 사람이 판을 본다 (도구는 보지 않는다).
   - 객체 파일이나 commit-graph 를 손으로 위조한 저장소 (내용이 이름과 다름) 는 따로 보지 않는다. 지금 이 저장소에 commit-graph 파일은 없다.
   - 필터 · textconv 칸 · 서브모듈 · 숨김 표시는 precheck · S0 · S10 의 첫 status 앞에서 본다. 그 확인과 바로 뒤의 git 사이에 생기는 것은 단독 사용이 막는다. 대체 ref · 접붙임 파일은 precheck 와 S0 에서만 본다 —
     훅 · fsmonitor · 추적 · 대체 객체는 호출마다 꺼져 있어 그 뒤에 켜도 듣지 않고, 실행 중 생긴 접붙임은 게시 범위를 바꾸지 않는다 (T126).
   - 그 밖의 env 는 거르지 않는다: PATH (어느 git 이 불리는지) · HOME · 로더의 LD_* 등. 단계의 자식에서 빼는 것은 비밀 형태의 이름 · PIP_* · CA 넷 · PYTHON* · SSLKEYLOGFILE 이다 (남기는 것은 PIP_CERT ·
     PYTHONUNBUFFERED). LD_* 는 우리 코드보다 먼저 듣는 것이라 도구가 막지 못한다 — 요청서 §E-3 4 에서 사람이 이름을 본다.
   - S7 · S8 의 프로필 스크립트 (고정 도구 · 고치지 않음) 는 env_profile.py 를 파이썬의 불러오기로 읽는다. 같은 폴더의 __pycache__ 에 원본과 크기 · 수정 시각이 맞는 컴파일 사본이 있으면 파이썬은 원본 대신 그것을 쓰고,
     무시 규칙에 걸려 status 에도 나오지 않는다. 지금은 없다 — §E-3 4 에서 없음을 본다.
   - S1–S6 의 파이썬은 -B 없이 돈다 (11 월과 같은 명령). 시스템 모듈에 유효한 컴파일 사본이 없으면 /usr/lib/python3.11 아래에 만들 수 있다. 지금은 672 모듈 가운데 distutils (47) · lib2to3 (73) ·
     config-3.11-x86_64-linux-gnu (1) 만 없고, venv 도 pip 24.0 도 그것을 불러오지 않는다 (pip 의 원문을 읽어 확인 — 3.10 부터 sysconfig · 돌려 보지는 않음).
   - 서명 도구와 그 설정 (gpg.* · user.signingkey) 이 부르는 것은 1저자의 설정이다. 실행기는 임시 파일의 자리만 정한다.
   - 허용된 이름 가운데 GIT_CONFIG_* 밖의 넷 (ASKPASS · EDITOR · SSL_CAINFO · TERMINAL_PROMPT) 은 단계의 자식 (pip 등) 에 그대로 넘어간다. 자식은 git 을 부르지 않는다 (단계 argv 는 pip · python · 고정 도구).
   - status 는 저장소 자신의 무시 규칙 (.gitignore · .git/info/exclude) 에 걸린 새 파일을 보이지 않고, 크기와 수정 시각이 그대로인 채 내용만 바뀐 파일을 보지 못한다 (v4 와 같음). 실행기 · 하네스 · 고정 도구 넷 ·
     요청서 · 보호 파일은 sha 로 따로 본다.
   - 설정을 닫으므로 safe.directory 도 듣지 않는다 — 저장소의 소유자가 다르면 git 이 거부하고 precheck 가 rc 2 다 (닫힌 쪽).
   - 하네스의 안내는 stderr 와 바깥 기록 둘에 남는다. 둘 다 잃으면 (T122d + 쓰기 실패) rc 만 남는다 — rc 는 0 이 아니다.
   - 시험 · 탐침이 없는 자리: 시스템 속성 파일 (/etc/gitattributes) 끄기의 실제 효과 (이 컨테이너에 그 파일이 없고 /etc 는 고치지 않음 — 넘긴 값만 T27d · T120b 로 봄) · 시스템 설정 닫기도 넘긴 값만 봄 ·
     core.checkStat · trustctime 의 효과는 개발 때 잰 시간뿐 (§2) · 두 로그의 해시가 함께 빠지는 꼴 (하나씩만 봄) · 안내 쓰기가 BrokenPipeError 밖의 예외로 실패하는 꼴.


9. 파일 (sha256 앞 12 자리 · 크기 · 전체 sha 는 git 과 요청 커밋이 고정)
   405781d1d225      8,083 B  aggregate_mutation_r5.py  — 변이 조각의 합계 · 대조
   3a7b749f0268      3,559 B  green_repro_new.meta.txt
   e3b0c44298fc          0 B  green_repro_new.stderr.log
   cbe8340298cc      8,336 B  green_repro_new.stdout.log
   3c34f0c61125      3,341 B  make_diffs.py  — v4 대비 diff
   338429fa3c69      2,308 B  mutation_aggregate.txt  — aggregate_mutation_r5.py 의 출력
   9caf6835d1c6        324 B  mutation_part_1.txt  — 변이 조각의 이름 목록
   9f6952b04b0a        324 B  mutation_part_2.txt  — 변이 조각의 이름 목록
   6936988f471d        324 B  mutation_part_3.txt  — 변이 조각의 이름 목록
   913f71554632        321 B  mutation_part_4.txt  — 변이 조각의 이름 목록
   e9fc1f5d7059      3,958 B  mutation_proof_r5_1.meta.txt
   e3b0c44298fc          0 B  mutation_proof_r5_1.stderr.log
   4b97eb98a1da     34,311 B  mutation_proof_r5_1.stdout.log
   051e893c7ac5     66,018 B  mutation_proof_r5_1_summary.json  — 변이마다의 결과
   31bf3f43146a      3,958 B  mutation_proof_r5_2.meta.txt
   e3b0c44298fc          0 B  mutation_proof_r5_2.stderr.log
   66db86b76229     35,521 B  mutation_proof_r5_2.stdout.log
   1f6730c7834e     67,629 B  mutation_proof_r5_2_summary.json  — 변이마다의 결과
   181b293fa1a8      3,958 B  mutation_proof_r5_3.meta.txt
   e3b0c44298fc          0 B  mutation_proof_r5_3.stderr.log
   d1ce7f243b39     34,458 B  mutation_proof_r5_3.stdout.log
   74c461cad4c5     60,951 B  mutation_proof_r5_3_summary.json  — 변이마다의 결과
   6bf8afa1339e      3,955 B  mutation_proof_r5_4.meta.txt
   e3b0c44298fc          0 B  mutation_proof_r5_4.stderr.log
   6c05a515d961     33,731 B  mutation_proof_r5_4.stdout.log
   7f86a9d86481     63,360 B  mutation_proof_r5_4_summary.json  — 변이마다의 결과
   a7cf51aa3abe    100,452 B  mutation_proof_runner.py  — 변이 목록 · 판정 (§6)
   e2c96a95841e      3,516 B  probe_git_facts.meta.txt
   a8da8b92b00f     17,299 B  probe_git_facts.py  — git 사실 탐침 (§7-1)
   e3b0c44298fc          0 B  probe_git_facts.stderr.log
   825f947b17b0      3,239 B  probe_git_facts.stdout.log
   eb2f8d700397      3,538 B  probe_own_config.meta.txt
   bb22f59f7db6      6,986 B  probe_own_config.py  — 저장소 자신의 설정 탐침 (§7-2)
   e3b0c44298fc          0 B  probe_own_config.stderr.log
   c238cf151295        623 B  probe_own_config.stdout.log
   867fb9cd371c     12,520 B  rebuild_harness_vs_v4.diff  — 원문 diff
   f42e1d95d7d0        785 B  rebuild_harness_vs_v4.meta.txt
   84f6ef7e0d15     49,856 B  rebuild_run_vs_v4.diff  — 원문 diff
   34daa8d88bc5        782 B  rebuild_run_vs_v4.meta.txt
   7697faeb6e40      3,556 B  red_repro_v4.meta.txt
   e3b0c44298fc          0 B  red_repro_v4.stderr.log
   6c4ef9f4c23b     13,974 B  red_repro_v4.stdout.log
   a264e1e665d3     45,535 B  repro_ce_findings.py  — 앞 세대 재현 시험 (CE)
   631e6fee1930     17,125 B  repro_v3_findings.py  — 앞 세대 재현 시험 (CD)
   2c037caf63ae     37,578 B  repro_v4_findings.py  — 앞 세대 재현 시험 (CF)
   742d8f9c48d3     55,144 B  repro_v5_findings.py  — 이 세대 재현 시험 33 (§1 · §3)
   fa370a117080      5,158 B  run_logged.py  — 기록 틀 (meta · stdout · stderr)
   c5f021a8d785      4,701 B  run_parallel.py  — 합성 사례를 조각으로 나눠 함께 돌리고 합침
   f3454d909f24     43,794 B  sandbox_lib.py  — 시험 틀 (샌드박스 저장소 · 가짜 단계 · SP₀ 감시)
   36c4b95bffca      3,542 B  selftest_runner.meta.txt
   85950033e4a6    235,864 B  selftest_runner.py  — 합성 사례 전체 (§3–§5)
   e3b0c44298fc          0 B  selftest_runner.stderr.log
   ba7492b32047     88,986 B  selftest_runner.stdout.log

   이 폴더에 넣지 않은 것: 개발 도구와 그 출력 (변이 자리 점검 · 기대 사례만의 빠른 점검 · 보낼 때 쓰는 틀) — 위에 적은 수 · 시각만 남긴다.


10. 다시 돌리기 (이 폴더의 사본에서 · 저장소는 읽기만 · 쓰는 것은 임시 폴더와 기록 파일뿐 · 진짜 SP₀ 를 만들지 않는다)
   REPO=<저장소>    (커밋 d867abdd 또는 요청 커밋 — 두 코드 파일이 위의 sha 와 같아야 한다)
   /usr/bin/python3.11 -I -B repro_v5_findings.py --target v4  --repo $REPO      → 2 / 33 (rc 1 · 약 40 s)
   /usr/bin/python3.11 -I -B repro_v5_findings.py --target new --repo $REPO      → 33 / 33 (rc 0 · 약 35 s)
   /usr/bin/python3.11 -I -B run_parallel.py --repo $REPO                        → 279 / 279 (rc 0 · 약 75 s · 4 코어)
   /usr/bin/python3.11 -I -B probe_git_facts.py                                  → 다른 것 0 (--sign 을 주면 그 기계의 진짜 서명 설정으로 임시 저장소에 한 번 서명한다)
   /usr/bin/python3.11 -I -B probe_own_config.py $REPO                           → 기대대로 (서명 도구 한 번만)
   /usr/bin/python3.11 -I -B mutation_proof_runner.py --repo $REPO --jobs 8 --only "$(cat mutation_part_1.txt)" --summary-out <새 파일>     (조각 2 · 3 · 4 도 같음 · --jobs 8 이면 조각 하나 약 74 분 · 4 코어)
   /usr/bin/python3.11 -I -B aggregate_mutation_r5.py .                          → 모두 잡힘 (rc 0)
