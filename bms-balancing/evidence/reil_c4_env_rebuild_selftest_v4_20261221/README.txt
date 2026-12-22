REIL C4-ENV 재구축 (REIL-C4ENV-REBUILD · 2a) — CF 정정 세대 (요청서 v4 의 대상) 의 합성 시험 근거 폴더 (2026-12-21 · 원장 §193 · §194 Z1–Z5 ·
검토 reviews/review_reil_c4_env_rebuild_v3_20261216/codex/ 의 Codex REVISION_REQUIRED (대상 b447eb7e) · agy 는 그 회차에 발송 안 함 (§192))
(evidence/reil_c4_env_rebuild_selftest_v4_20261221/ — §194 의 이름. 하위 작업이 세션 스크래치 (/tmp/claude-0/s/949229781174/scratchpad/c4env_rebuild_v4_selftest/)
 에서 만들었다 (1–15). 변이 증명의 기록 실행 · 보존 커밋 · 요청서 v4 · 발송 · 근거 폴더로 옮기기는 주 세션 몫이다 (16 은 주 세션이 채우는 자리).
 2 차 (2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 + 시험 빈틈 둘 — 검토 발견 아님 · 요청 전 · Codex 지적 아님 · 위임문
 /tmp/claude-0/s/949229781174/scratchpad/brief_v4_ms_review.md) 도 같은 하위 작업이 같은 폴더에서 했다. 3 차 (2026-12-21 · 주 세션 검토 MS-4 — 검토 발견
 아님 · 요청 전 · Codex 지적 아님 · 위임문 /tmp/claude-0/s/949229781174/scratchpad/brief_v4_ms4.md) 도 같다 — 3 차 판이 이 세대의 최종이다.
 주 세션이 이 README 에서 고친 곳 = 이 줄 · 아래 '대상 코드' 의 주 세션 줄 · 6-2 끝의 결과 표 · 15 끝의 주 세션 파일 · 16 — 나머지는 하위 작업의 글 그대로다. 근거 폴더로는
 요청 커밋 (원장 §195) 에서 옮겼다.)

이 폴더의 시험은 모두 합성이다: 임시 git 저장소 (샌드박스) · 가짜 단계 명령 (/usr/bin/python3.11 -I -c …) · 가짜 11 월 RECORD · 가짜 설치 영역 · 저장소 밖 임시 폴더.
venv · pip · 내려받기 · 설치 · emit · check · 게이트 실행 · precheck · 재구축 실행 · 네트워크 · REIL 자료 (LFP_Data.xlsx) · util_LFP · COMSOL 은 0 이다.
진짜 SP₀ (/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad) 는 만들지 않았다 — 하네스는 늘 샌드박스 cfg 로만 불렀고
(sandbox_lib.harness 가 cfg 의 sp · outer 를 글자로도 실제 경로로도 샌드박스 뿌리 아래인지 · SP₀ 가 아닌지 확인), 실행기는 샌드박스 plan 을 품은 래퍼
(run_wrapper.py · main(argv, plan=…)) 또는 run_direct (샌드박스 plan · 종료 시각 env 를 줌) 로만 불렀다. 모든 시험 함수 · 하네스 · 실행기 호출 앞뒤로 SP₀ 가
없는지 보고 생기면 즉시 멈추게 했다 (os._exit 99 · 한 번도 없었음). 개발 · 기록 실행마다 앞뒤로 `ls` 로 SP₀ 없음을 다시 봤다 (14).
저장소는 읽기만 했다 (거울 사본 · 고정값 대조 · HEAD · git show b447eb7e · d738c91b · c8ad40c9 · 이 작업이 저장소에 부른 git 읽기는 모두 --no-optional-locks).
저장소에서 바꾼 것은 두 파일의 작업트리뿐이다 — 1 차는 실행기 · 하네스 · 2 차 · 3 차는 실행기 하나 (하네스 그대로). 이 작업의 git add · commit · stash · reset ·
checkout · switch · push · config 는 0 이다 (1 차의 두 파일은 주 세션이 보존 커밋 d738c91b 로 · 2 차의 실행기는 보존 커밋 c8ad40c9 로 커밋 · push 했다 —
3 차 시작 때 HEAD = origin = c8ad40c9 · tree clean · 2026-12-21T23:13:05Z 의 읽기). 진짜 환경 변수 값은 파일에 옮기지
않았다 (이 컨테이너의 GIT_* 는 이름만 봤다: GIT_ASKPASS · GIT_CONFIG_COUNT · GIT_CONFIG_KEY_0–2 · GIT_CONFIG_VALUE_0–2 · GIT_EDITOR · GIT_SSL_CAINFO ·
GIT_TERMINAL_PROMPT — 재지정 변수 7 은 없음 · 시험이 심는 재지정 값은 모두 샌드박스 경로).
해석기: /usr/bin/python3.11 (CPython 3.11.18 · -I -B · 시험 출력 머리줄에 isolated 1 · dont_write_bytecode True).

대상 코드 (이 세대 최종 = 3 차 판):
  bms-balancing/scripts/reil_c4_env_rebuild_run.py      sha256 e6a43431959192dd02c75ef14caac45d5ea5816646b2a289110230fcf5da87a4 (152,222 B · 1,934 줄 · 미커밋 작업트리)
  bms-balancing/scripts/reil_c4_env_rebuild_harness.py  sha256 c9e7219eafce5a86438995e531ed07f3db2266ef072994624dfac2487499a528 (27,297 B · 435 줄 · = c8ad40c9 의 blob)
  (주 세션 줄: 하위 작업이 끝난 뒤 주 세션이 3 차 판 실행기를 보존 커밋 bd7bb83971e4f75627bafb0161229fd8c8864469 (부모 c8ad40c9 · 실행기 한 파일 · 실행 승인 아님)
   로 커밋 · push 했다 — 16 의 주 세션 기록은 모두 그 커밋에서 · 두 파일 모두 '커밋됨'.)
  맨 위 기록 (1 · 1-2 · 1-3 · 3 · diff) 은 모두 3 차에 실행기를 고친 뒤 HEAD c8ad40c9fd7b8c72a91a1e4f9122cdcf99784508 (= origin) 에서 다시 만들었다 (위임문 4 —
  sandbox_lib.py 가 바뀜) — status 1 줄 (' M' 실행기) · .git/index 1d046248… 는 기록마다 시작 = 끝 (meta). 실행기를 고치기 전의 3 차 RED (status 0 줄) 는
  _dev/red_ms4_before_runner_edit/ (1-3 · 13).
2 차 판 (보존 커밋 c8ad40c9 의 blob · 3 차 RED 의 대상): 실행기 e35725d91cc55f177c34a9558bf7ab8b453012c141c5359d95662467ef3289e2 (150,074 B · 1,920 줄) · 하네스
  c9e7219e… (위와 같음). 그 판 때의 맨 위 기록 (RED 셋 · GREEN · selftest · diff) 은 대체됨 → _dev/superseded_e35725d9/ (13).
  3 차의 차이 (보존 커밋 대비): `git --no-optional-locks diff c8ad40c9 -- bms-balancing/scripts/reil_c4_env_rebuild_run.py` (numstat +15 −1).
1 차 판 (보존 커밋 d738c91b 의 blob · 2 차 RED 의 대상): 실행기 270e721d9edac96d8745d8e8fb6dffe118e970b87460cbc6e67269b983108ee4 (141,627 B · 1,849 줄) · 하네스
  c9e7219e… (위와 같음). 그 판의 GREEN · selftest · diff 기록은 대체됨 → _dev/superseded_270e721d/ (13). 2 차의 차이 (d738c91b 대비): numstat +122 −51.
바탕 (고치기 전 = 요청서 v3 의 대상 · 요청 커밋 b447eb7e9afb394f672f0fb4dc238a246459e83a 의 blob · v3 근거 폴더 …_selftest_20261216/ 의 대상과 같은 바이트):
  실행기 81b8c4147fd9f49d3fa0aa63614db4226c3f4709497e318f4b10f648009aa1d3 (116,307 B · 1,583 줄) · 하네스 55e48f5ca147ee3e3f083c6567bbc1bf71a72fa881a8c0c4f1c15c6c9c1f0c2e (23,819 B · 410 줄)
부르는 고정 도구 (고치지 않음 · 각 meta 에 전체 sha · 끝에 다시 확인 · 넷 모두 os.environ 을 읽지 않음 — grep): K b7458055… · Pf 408afc4b… · G ad0e38d5… · env_profile 83b0d836…
고친 내용의 원문 diff (v3 대비 · make_diffs.py · 2026-12-22T00:03:25Z · 3 차 판): rebuild_run_vs_v3.diff (78,702 B · 861 줄 · +478 −127 · sha256 d6494e20…) ·
  rebuild_harness_vs_v3.diff (8,890 B · 93 줄 · +30 −5 · sha256 ec135cb2… — 1 차 · 2 차와 같은 바이트) — 각 .meta.txt 에 두 입력 · 출력 sha · 작업트리가 HEAD blob 과
  같은지 (실행기 '미커밋' · 하네스 '커밋됨' — 그때 잰 값) (+ · − 수는 머리 두 줄 포함). meta 의 kind 글은 '… 2 차 주 세션 검토 MS-1–3' 까지만 적는다 —
  make_diffs.py 의 고정 글자 (2 차 판 · 도구를 얼린 뒤 알아챔). 그 글자 하나로 모든 기록을 다시 만들지 않았다: 입력 sha · in_b (e6a43431… · 미커밋) · diff
  내용은 3 차 판이다.

1. RED — 재현 시험을 먼저 쓰고 고치기 전 코드 (v3 실행기 · 하네스 — git show b447eb7e 바이트의 샌드박스 사본 · 고정 sha 대조) 로 돌림 (CLAUDE.md 규율 2 · /finding)
   - red_repro_v3.* : repro_v4_findings.py --target v3 → 0 / 25 PASS (rc 1 · stderr 0 B · 2026-12-21T23:56:08Z → 23:57:05Z · 시험 출력의 56.2 s) — 25 모두 이름
     붙은 FAIL (UNREACHED · 예외 0). 3 차에 run_logged_main.py 로 다시 기록 (HEAD c8ad40c9 · 대상은 늘 git show b447eb7e 바이트 — 사례 25 줄의 앞 60 자가 1 차
     기록과 같다). 그때의 판 = red_repro_v3_repro_v4_findings.py (2c037caf… = 지금 판) · red_repro_v3_sandbox_lib.py (a05edb10… = 지금 판 · 3 차 sandbox_lib) —
     기록 바로 뒤 `cp -n` 으로 남김 · meta 의 LOCAL 줄과 같은 sha. 1 차 기록 (19:38:33Z · run_logged.py · HEAD d0551ab8) 은 _dev/superseded_e35725d9/ (13).
   - v3 가 틀린 모습 (red_repro_v3.stdout.log 각 줄 끝):
     R4-B1a   S0 뒤 같은 H 의 다른 가지 sideB 로 전환 → v3 는 S10 에서 가지를 새로 읽어 sideB 에 게시 (rc 0 · new_commit 참 · 기본 index 바뀜 · 첫 원인 없음)
     R4-B1b   S0 뒤 같은 보호 tree 의 새 커밋 H2 로 HEAD 이동 → v3 는 H2 위에 커밋 · 게시 (rc 0 · 가지 = 새 커밋)
     R4-B1c   update-ref 직후 sideB 로 전환 → v3 는 index 맞춤 (reset) 을 HEAD 확인보다 먼저 해 sideB 기준 'A' 스테이지 4+ 가 남음 · rc 1
     R4-B1d · e  precheck 와 run 사이 가지 전환 · HEAD 이동 → S0 가 거부하지 않음 (rc 0 · R · E2 생김 · 게시)
     R4-B2a   상속한 GIT_INDEX_FILE (대체 index) → 하네스 · 실행기가 거부하지 않음 (rc 0 · SP₀ 생김 · 게시 · 기본 index 에 E2 'D' 스테이지 · 대체 index 바뀜)
     R4-B2b   하네스가 재지정 env 7 이름 모두 받아들임 (rc 0 · SP₀ 생김) · R4-B2c 실행기도 7 이름 모두 받아들임 (precheck rc 0 · 문제 0 · run 도)
     R4-B2d · e  core.worktree 재지정 · .git = gitfile (다른 git 폴더) → precheck rc 0 · 문제 0 (실제 대상을 보지 않음)
     R4-IF2a  하네스 + 실행기 시작 지연 δ → v3 는 하네스 남은 몫 4.05 s 에서 update-ref 를 부르고 하네스가 끊음 (rc 124 · 게시됨 · 기본 index 에 E2 'D' · STOP 없음)
     R4-IF2b  종료 시각 env 가 없음 · 글자 · nan · inf · 지남 · 너무 멂 → 여섯 모두 precheck rc 0 (v3 에는 그 장치가 없음)
     R4-IF2c  run 의 실행기가 상한에서 끊김 (rc 124) → 바깥 반환 · stderr 에 손 확인 안내 없음
     R4-IF2d  게시 뒤 마지막 du 가 느림 → 하네스가 끊음 (rc 124 · 11_after_commit.json 없음 · 게시됨)
     R4-IF3a  update-ref 가 가지를 옮기고 해석할 수 없는 stderr · rc 1 → text 해석 예외 (UnicodeDecodeError) 가 첫 원인 · publish_check 없음 · new_commit 거짓 ·
              기본 index 에 E2 'D' (맞추지 않음)
     R4-IF3b  update-ref 뒤 가지 읽기가 해석할 수 없는 바이트 → 같은 UnicodeDecodeError 첫 원인 · publish_state 없음 · new_commit 거짓 (미상이 아님)
     R4-IF3c  update-ref rc 1 뒤 가지 = 제3의 값 → '알 수 없음' 문구는 있으나 new_commit 거짓 (null 이 아님) · publish_state 없음
     R4-IF3d  update-ref 가 가지를 옮기고 해석 불가 stderr + E2 바꿔치기 → rc 3 stderr 가 '가지에 게시한 커밋 0 (게시 전)' (실제로는 게시됨)
     R4-IF4a · b  S0 뒤 outer 이름 바뀜 · 링크로 바뀜 → du 가 없는 경로를 빼고 (링크는 따라가) 합계 · 마지막 du within 참 · rc 0 · ok
     R4-N2a–e 승인 블록의 겹친 키 (앞 REJECTED · 뒤 APPROVED) · 모르는 칸 · request 의 남는 칸 · 공백뿐 user_text · 수인 user_text → 다섯 모두 precheck rc 0 · 문제 0
   - (기록 밖 개발 실행 · 13: dev01 --target v3 전체 0 / 25 · dev02 R4-B2c · R4-IF2b (SP₀ 를 먼저 만든 꼴로 고친 뒤) 0 / 2 — 원문은 _dev/ 에만.)
   - 새 합성 사례 (7) 의 v3 확인 (기록 밖 · 13): dev06 — 새 사례 + 기대를 바꾼 T27 (39 ID) 을 v3 거울에서 → PASS 4 (T81d · T86 · T96a · T103b — v3 도 맞는 대조) ·
     FAIL 27 · UNREACHED 8 (T91a · T91b · T92 · T93 · T94 · T95b–d — v3 에 없는 함수의 단위 시험) · dev11 — T104 · T105 · T106 을 v3 거울에서 → T104 PASS
     (대조 — v3 도 그 길에서 가지 값을 rc 3 줄에 적는다) · T105 · T106 FAIL.
   1-2. 2 차 RED (주 세션 검토 MS-1 · MS-2 · MS-3 + 시험 빈틈 둘 — 사례를 먼저 쓰고 1 차 판 (보존 커밋 d738c91b 의 blob · 실행기 270e721d… · 하네스
        c9e7219e…) 으로 돌림 · 실행기를 고치기 전):
   - red_ms_prev_mirror.* : make_prefix_mirror.py <저장소> _pm/ms_prev ms_prev → rc 0 (stderr 0 B · 2026-12-21T23:57:14Z → 23:57:14Z · stdout 524 B = 2 차 기록과
     같은 바이트) — 거울 (sandbox_lib.make_mirror) 의 두 파일을 `git show d738c91b:<경로>` 바이트로 바꿈 · 쓰기 전에 두 sha 를 고정값과 대조 ('같음' 두 줄).
     거울 _pm/ms_prev 는 다시 만들 수 있는 사본 (근거 아님).
   - red_ms_prev.* : selftest_runner.py --code-root _pm/ms_prev --only T94,T107,T108,T109,T110,T111,T112,T113,T114 → 2 / 9 PASS (rc 1 · stderr 0 B ·
     2026-12-21T23:57:14Z → 23:57:24Z · 9.6 s) — FAIL 7 모두 이름 붙은 FAIL (UNREACHED · 예외 0) · PASS 2 = 대조 (T113 · T114 — 시험 빈틈 · 코드 고침 없음 ·
     1 차 판도 맞게 동작). 3 차에 다시 기록 (HEAD c8ad40c9 · 실행기 미커밋 · .git/index 1d046248… · status 1 줄 · 시작 = 끝 · meta — 대상은 거울의 d738c91b 바이트라
     작업트리와 무관). d738c91b 바이트는 새 계획 칸 approved_target 을 읽지 않아 결과가 2 차 기록 (22:08:25Z · 2 / 9) 과 같다 — 같은 7 FAIL · 2 PASS · 사례 줄의
     다른 곳은 임시 경로 · 샌드박스 커밋 sha 뿐 (dev42 · 위임문의 확인 요청: 바뀌지 않음). T94 도 그때처럼 판정 FAIL (예외 아님).
     그때의 판 = 지금 판 (selftest_runner 50605a08… · sandbox_lib a05edb10… · make_prefix_mirror 30883a59… · run_logged_main 6c3c88a8… — meta 의 LOCAL 줄 열 모두).
   - 1 차 판이 틀린 모습 (red_ms_prev.stdout.log 각 줄 끝):
     T107  rc 0 · real_index_staged_after = [남의 경로만] — E2 삭제가 이름 바꿈 뒤에 숨어 '정상' (MS-1).
     T108  rc 0 · update-ref 를 부름 · 기본 index 바뀜 — 게시 직전 읽기가 작업트리를 보지 않음 (MS-2 a).
     T109  rc 0 · reset 을 부름 · 기본 index 바뀜 — 게시 뒤 작업트리를 보지 않음 (MS-2 b).
     T110  rc 0 · 게시됨 (publish_check.published 참) · 다른 저장소 (사본) 에서 reset (사본 index 바뀜 · 원래 index 그대로) (MS-2 c).
     T111 · T112  rc 1 · traceback 만 · 게시 상태 줄 없음 (MS-3).
     T94   일곱 줄 읽기를 해석하지 못함 · worktree 없음 · TARGET_ARGS 없음 (MS-2 단위).
   - (기록 밖 개발 실행 · 13: dev15 — 같은 9 ID 를 _dev/tmp/pm_ms_prev 거울에서 → 2 / 9 · FAIL 7 · 같은 이름.)
   1-3. 3 차 RED (주 세션 검토 MS-4 — 사례를 먼저 쓰고 2 차 판 (보존 커밋 c8ad40c9 의 blob · 실행기 e35725d9… · 하네스 c9e7219e…) 으로 돌림):
   - 실행기를 고치기 전 (차례의 근거): red_ms4_prev_mirror (2026-12-21T23:25:26Z · rc 0 · 같음 둘) · red_ms4_prev (23:25:30Z → 23:25:34Z · --only T1a,T27,T115,T116
     → 1 / 4 · FAIL T27 · T115 · T116 · UNREACHED 0) — HEAD c8ad40c9 · status 0 줄 · .git/index 1d046248… (시작 = 끝 · meta). 실행기는 그 뒤에 고쳤다 (23:27:04Z 의
     dev27b 가 고친 판을 돌림 · 13). 이 두 기록은 시험 도구를 더 고쳐 (4 aa) _dev/red_ms4_before_runner_edit/ 로 내렸다 (바이트 그대로).
   - red_ms4_prev_mirror.* : make_prefix_mirror.py <저장소> _pm/ms4_prev ms4_prev → rc 0 (stderr 0 B · 2026-12-21T23:57:40Z → 23:57:40Z · stdout 527 B — 앞 기록과
     같은 바이트) — 거울의 두 파일을 `git show c8ad40c9:<경로>` 바이트로 (e35725d9… · c9e7219e… 와 '같음' 두 줄 · 쓰기 전 대조).
   - red_ms4_prev.* : selftest_runner.py --code-root _pm/ms4_prev --only T1a,T27,T115,T116,T117,T118 → 2 / 6 PASS (rc 1 · stderr 0 B · 2026-12-21T23:57:40Z →
     23:57:44Z · 3.4 s) — FAIL 4 모두 이름 붙은 FAIL (UNREACHED · 예외 0) · PASS 2 = 대조 (T1a 정상 run · T118 앞 판에도 있던 identity 대조 · 4 v · T1a 의 함수가
     T1b–T1i · T71 · T14 줄도 찍는다 — ID 수는 고른 여섯만). 기록 때 HEAD c8ad40c9 · 실행기 미커밋 (대상은 거울의 c8ad40c9 바이트라 작업트리와 무관) ·
     .git/index 1d046248… · status 1 줄 (시작 = 끝 · meta).
   - 2 차 판이 틀린 모습 (red_ms4_prev.stdout.log 각 줄 끝):
     T27   {"approved_target": null} — 운영 계획에 승인된 대상이 없다.
     T115  precheck rc 0 · 문제 0 (sideB 를 그대로 묶음) → run rc 0 · R · E2 생김 · sideB 가 새 커밋으로 (게시 — 처음 가지는 그대로).
     T116  precheck rc 0 · 문제 0 · info.approved_target 없음 (계획의 다른 작업트리를 보지 않음).
     T117  precheck rc 2 이지만 문제는 CF-B1 ('refs/heads/ 가지를 가리키지 않는다') 하나뿐 — MS-4 문제 없음.
   - (기록 밖 개발 실행 · 13: dev25 — 20 ID 를 c8ad40c9 바이트에서 → 17 / 20 · FAIL T27 · T115 · T116 · 감싼 단위 사례 모두 PASS · dev30 — T1a · T27 · T115–T117 →
     1 / 5 · dev35 — T118 · R4-B1d → 2 / 2 (대조).)

2. 고침 (§194 Z1–Z5 의 코드 몫 · 함수 이름은 실행기 run / 하네스 HAR · 두 파일의 docstring '(v4 판 …)' 단락에 같은 내용)
   - CF-B1 묶음 (Z2):
     · run checks — `rev-parse HEAD` 가 40 자 소문자 hex 가 아니면 문제 ('HEAD 가 40 자 sha 가 아님') · git_target (아래 CF-B2) · bound_branch
       (`symbolic-ref -q HEAD` 바이트 · rc 0 · `refs/heads/<이름>\n` 한 줄일 때만 · 떨어진 HEAD · refs/tags · 두 줄 · 빈칸 · utf-8 아님 → 문제 'refs/heads/ 가지를
       가리키지 않는다'). identity 에 worktree {toplevel · git_dir · common_dir · index} · branch (전체 이름) · head (40 자 · 아니면 null) 를 더함.
     · run precheck_record_problems (v3 그대로) 의 strict_same(precheck identity, 지금 identity) 가 이제 작업트리 · 가지 · HEAD 를 본다 → precheck 뒤 하나라도
       바뀌면 S0 거부 (rc 2 · R · E2 없음). run s0 — Run.bound = identity 의 {branch, head} (없으면 문제 '묶을 가지 · HEAD 가 없다') — 2 차 MS-2 부터
       {worktree, branch, head} (셋 중 하나라도 없으면 '묶을 작업트리 · 가지 · HEAD 가 없다' · 아래 2 차).
     · run commit_e2 — (1) 묶은 가지 · HEAD 가 없으면 게시 0 (2) S10 시작 HEAD (`rev-parse HEAD`) ≠ 묶은 HEAD → 커밋 · 게시 0 (index 그대로) (3) 격리 index 단계는
       read-tree · commit-tree -p 모두 묶은 HEAD (4) guard('게시 직전 확인', 5 s · 정체 대조) 뒤 read_refs 한 번 (`rev-parse <묶은 가지> HEAD --symbolic-full-name
       HEAD` · 바이트) — 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은 가지가 아니면 게시 0 (5) guard('update-ref', 10 s) → deadline_guard (CF-IF2) → 미상 (CF-IF3) →
       `update-ref -m … <묶은 가지> <새> <묶은 HEAD>` (가지를 다시 읽지 않음 · HEAD 가 아니라 가지 이름) (6) 게시 뒤 읽기 한 번 (같은 read_refs ·
       post_publish_timeout_s): 가지 = 새 커밋 → 게시됨 · = 묶은 HEAD 이고 update-ref 가 성공을 알리지 않음 → 게시 0 · 그 밖 (못 읽음 · 제3의 값 · 성공인데
       옛 값) → 미상 (7) 게시됨이어도 HEAD ≠ 새 커밋 또는 HEAD 의 가지 ≠ 묶은 가지 → reset 0 · 첫 원인에 sha · 가지 · 손 확인 안내 (자동 복구 없음) (8) 그때만
       `reset -q <새> -- E2` (바이트 · 15 s) (9) 관측 `diff --cached --name-only -z` (2 차 MS-1 부터 `--no-renames` · 기본 index · 바이트 · 15 s): E2 아래 경로가 하나라도 있으면 정상 아님 (첫 원인
       '게시 뒤 기본 index 에 E2 차이' · commit.real_index_e2_after) · 남의 스테이지는 commit.real_index_staged_after 에 기록만 · 관측 실패 (rc ≠ 0 · 끊김 · 예외) 도
       정상 아님 (real_index_staged_after null · 첫 원인 '관측하지 못함').
     · 게시 뒤 git (update-ref 뒤) 은 어느 길에서도 셋 이하: 게시 0 · 미상 · 게시됨 + HEAD 움직임 = 읽기 1 · reset 실패 = 읽기 · reset 2 · 정상 = 읽기 · reset · 관측 3
       (T76a · T77a · T77b 가 정확히 셋 · T77d 가 정확히 하나를 감시 log 로 셈 · T9b · T106 이 단계 기록의 끝 [update-ref, …] · [rev-parse (게시 뒤), 0]).
   - CF-B2 재지정 (Z3):
     · run · HAR REDIRECT_VARS = (GIT_DIR · GIT_WORK_TREE · GIT_INDEX_FILE · GIT_COMMON_DIR · GIT_OBJECT_DIRECTORY · GIT_ALTERNATE_OBJECT_DIRECTORIES · GIT_NAMESPACE)
       — 두 파일이 같은 차례 (T27d 가 고정).
     · HAR main — argv 확인 바로 뒤 · cfg · refusal() · 어떤 쓰기보다 먼저 거부 (stderr 한 줄에 이름만 · 값 0 · rc 2 · SP₀ · 출력 폴더 쓰기 0).
     · run main — argv 확인 바로 뒤 · git 호출 · 쓰기 전 거부: 두 모드 같은 꼴 · stdout 에 JSON 하나 {mode · stage "start" · problems · redirect_vars_present (이름) ·
       info null · runner_sha256 · identity null · t0_utc} · rc 2. 프로세스 env 와 계획의 자식 env (plan environ) 둘 다 본다 (T103a).
     · 다른 GIT_* 는 거부하지 않는다 (T103b — GIT_TERMINAL_PROMPT · GIT_PAGER 를 심어도 precheck rc 0). 값은 어디에도 적지 않는다.
     · run Run.git — env 를 늘 밝혀 준다 (프로세스 env − REDIRECT_VARS) · index= 를 준 단계 (격리 index 의 read-tree · add · ls-files · diff --cached · write-tree)
       만 GIT_INDEX_FILE 을 더한다 (T91a · T91b). HAR Popen 도 env 를 밝혀 넘긴다 (하네스 env − REDIRECT_VARS + 종료 시각 env).
     · run git_target — `rev-parse --show-toplevel --absolute-git-dir --path-format=absolute --git-common-dir --git-path index` (바이트 · 정확히 네 줄) =
       (저장소 · 저장소/.git · 저장소/.git · 저장소/.git/index) 이고 realpath(저장소) = 저장소 문자열일 때만 문제 0. core.worktree · gitfile · 연결 작업트리 ·
       다른 index 를 여기서 잡는다 (문제 'git 대상이 이 저장소가 아니다' · want · got 기록).
   - CF-IF2 공통 종료 시각:
     · HAR main — deadline = t_start (하네스 main 첫 줄의 monotonic) + 상한 → 실행기 env REIL_C4ENV_HARNESS_DEADLINE_MONO = repr(deadline) · 바깥 반환 deadline
       {env · monotonic · meaning} · env_names = 넘긴 env 의 이름.
     · run harness_deadline — 그 env 를 요구 (없음 · 수로 못 읽음 · 유한 아님 (nan · inf) · 이미 지남 · 지금부터 harness_limits[mode] 보다 멂 → 이름 붙은 문제 ·
       precheck rc 2 · S0 거부 rc 2). checks 가 Run.deadline 에 둔다 · info.deadline {env · left_s}.
     · run commit_e2 deadline_guard — update-ref 바로 앞: 하네스 남은 몫 ≥ need = update_ref_timeout_s (10) + 3 × post_publish_timeout_s (15) + du_reserve_s (3) +
       write_reserve_s (2) = 60 s 일 때만 게시 (아니면 게시 0 · 이름 붙은 사유 '하네스 종료 시각까지 …' · commit.deadline_check {harness_left_s · need_s}).
       실행기 예산 대조 (guard 10 s) 도 그대로. update-ref 의 timeout = update_ref_timeout_s (고정 · Run.left() 아님).
     · run Run.du — 하나하나의 timeout = min(max(1, min(60, Run.left())), deadline − write_reserve_s − 지금) · 그것이 0 이하면 부르지 않고 CmdFailed · 종료 시각을 모르면
       부르지 않음 → 마지막 du 가 하네스 종료 시각 − 쓰기 몫을 넘지 않는다 (넘으면 끊김 → 미관측 · within null · ok 아님 · rc 1 — 하네스가 끊지 않음 · R4-IF2d).
     · 상수를 늘리는 것으로 대신하지 않았다 — 하네스 run 상한 1,860 s · total_s 1,800 s · post_publish_timeout_s 15 s 는 v3 그대로 (need 60 = 하네스 여유 60 · T27c).
     · HAR main — run 에서 실행기가 정상으로 끝나지 않았으면 (rc 124 · 125 · 126 · 실행기 returncode None · 신호로 죽음 (< 0)) 바깥 반환 manual_check =
       MANUAL_CHECK (게시 상태 · 가지 · HEAD · 기본 index · E2 를 손으로 확인 · 명령 예 · 자동 정리 · 복구 없음) · stderr 에도 같은 줄. precheck 는 적지 않는다 (T97d).
   - CF-IF3 미상 · 바이트:
     · run read_refs — 바이트 · 예외를 올리지 않는다 (끊김 · 부르지 못함 · 해석 실패 = 못 읽음 · read 칸에 꼴) · read ok = rc 0 · 정확히 세 줄 + 끝 빈 조각 ·
       앞 둘 = SHA40 (rb"[0-9a-f]{40}" fullmatch · ASCII 소문자만) · 셋째 = refs/… 또는 HEAD (utf-8). 2 차 MS-2 부터 일곱 줄 (앞의 넷 = 작업트리 경로 ·
       utf-8 엄격 · 다섯째 · 여섯째 = SHA40 · 일곱째 = refs/… 또는 HEAD) · 돌려줌에 worktree (못 읽으면 None · 아래 2 차).
     · run commit_e2 — update-ref 를 부르기 바로 앞 Run.published = {미상 · sha · 가지} · commit {publish_state 미상 · new_commit null}. update-ref 는 바이트 ·
       TimeoutExpired · 그 밖 예외 (부르지 못함 등) 모두 잡아 ur_detail 에 적고 게시 뒤 읽기로 정한다 (빠져나가지 않음 · T106). 정해질 때만 바꾼다 (게시됨 → 참 ·
       게시 0 → 거짓 · 미상 → null 그대로 + Run.published.branch_value). reset · 관측도 바이트 (stderr 는 errors=replace · T79c).
     · run rc3_message — 넷: None (update-ref 를 부르지 않음 · '게시 전') · 게시 0 ('update-ref 실패 · 가지 = 기대 HEAD · 새 커밋 … 은 가지에 없다') · 미상
       ('게시 여부를 알 수 없다 (미상 · 새 커밋 … · 가지 … = <읽은 값>)' · '맞추지 않았다 (reset 0)') · 게시됨 (sha · 가지 · 맞춤 끝남 / 실패 + 안내 / 하지 않음).
       update-ref 를 시도한 뒤에는 '게시 전' 이라 적지 않는다 (T77e · T87 · T104 · R4-IF3d). 2 차 MS-3 부터 네 꼴은 publish_text 한 곳에서 만들고 rc3_message 는
       앞머리 + publish_text + ': 예외' (바이트는 1 차 판과 같음 — 13 의 개발 점검).
   - CF-IF4 du:
     · run Run.du — R · E2 를 소유하기 전 표본 없음 (CmdFailed) · 필수 세 경로 (R · E2 · outer) 를 먼저 lstat — 하나라도 없음 · 못 읽음 · 링크 아닌 폴더가 아님 →
       아무것도 재지 않고 CmdFailed ('du 필수 경로 …'). 표본 (disk_sample) = 그 자리에서 멈춤 · 마지막 du (s10) = 미관측 (after_commit null · within null ·
       disk.error) → ok 아님.
   - CF-N2 승인 블록 (Z4):
     · run find_approval — json.loads(object_pairs_hook) 로 어느 깊이든 겹친 키를 모아 거부 (어느 값도 쓰지 않음) · 최상위 칸 = 정확히 BLOCK_KEYS 11 (모르는 칸 ·
       빠진 칸 각각 이름) · request = 정확히 {path, sha256} 객체 · path · sha256 = 비어 있지 않은 문자열 · 다른 값 = 비어 있지 않은 문자열 (형 이름) · user_text.strip()
       비어 있지 않음 · sha 칸 여섯 + request.sha256 = 64 자 소문자 hex · request_commit = 40 자 소문자 hex. 문제마다 이름.
   - §194 이름 · 계획 (production_plan): request_rel = bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md (아직 없는 파일) · guarded 에
     bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221 더함 (…_20261215 · …_20261216 유지) · 보호 파일에 재구축 요청서 v3
     (c4581723faca5cce6a5a3ff8df74126867c29d95f784e885966dae51d5f9b6c2) 더함 · 새 계획 키 update_ref_timeout_s 10.0 · du_reserve_s 3.0 · write_reserve_s 2.0 ·
     harness_limits {precheck 90.0 · run 1860.0} (= 하네스 production · T27c). 실행 출력 E2 이름 · 경로 (R · PR · SP₀ · E2 · …_after) · 고정 도구 sha · 울타리 ·
     kind · BLOCK_SHA_KEYS · interpreter 는 그대로.
   - v3 3 차 D-a 의 길 B 표지 OBS_SKIPPED_PATH_B (관측 생략) 는 뺐다 — 이제 모든 게시됨 길에서 관측이 정상 판정의 일부다 (게시 뒤 git 셋 = 읽기 · reset · 관측 —
     v3 의 길 A '가지 읽기 없이 reset · rev-parse HEAD · 관측' 과 길 B '가지 읽기 · reset · rev-parse HEAD' 가 한 길로 합쳐짐 · 그래도 셋).
   - 검토 발견이 아닌 것 — TRAILER (2026-12-21 · 세션의 커밋 귀속 규칙이 바뀜 · 주 세션 지시 · 검토 발견 아님): S10 커밋 메시지 끝 두 줄의 첫 줄을
     `Co-Authored-By: Claude Code <noreply@anthropic.com>` 로 (v3: `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`). 둘째 줄 `Claude-Session:
     https://claude.ai/code/session_0157zrP6GFu6cJF5x8CwZaEm` 은 b447eb7e 의 바이트 그대로. TRAILER sha256 2fefdda0… → ef5050210b595c7fbe202524da3443b1e3744b115ad3a8f8712436b9e2c3a2fb.
     하네스는 이 일로 바꾸지 않았다. 시험: T27 (sha 고정 · 7) · 새 T81e (S10 커밋의 날 메시지 끝 = "\n\n" + 그 두 줄) · 변이 F68 (첫 줄을 v3 로 되돌림 → T27 · T81e) ·
     F69 (메시지에서 TRAILER 뺌 → T81e).
   - 2 차 (2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 + 시험 빈틈 둘 — 검토 발견 아님 · 요청 전 · Codex 지적 아님 · 위임문
     brief_v4_ms_review.md · 실행기만 · 하네스는 c9e7219e… 그대로). 1 차 판 = 보존 커밋 d738c91b 의 blob (실행기 270e721d…) 에서 고쳤다:
     · MS-1 관측 (run commit_e2): 게시 뒤 기본 index 관측을 `diff --cached --name-only --no-renames -z` 로. git 기본의 이름 바꿈 찾기가 켜져 있으면, 맞춤 뒤
       남이 E2 파일 하나를 기본 index 에서 빼고 같은 바이트의 남의 파일을 스테이지했을 때 git 이 둘을 이름 바꿈 하나로 보고 남의 이름만 낸다 → E2 삭제가 숨어
       'E2 차이' 를 못 봄 (red_ms_prev T107 · 2 차 탐침 13). precheck · S0 (checks) · S10 시작의 `diff --cached` (범위 밖 스테이지 거부) 는 그대로 (위임문).
     · MS-2 작업트리 (run TARGET_ARGS · TARGET_KEYS · git_target · read_refs · wt_diff · s0 · commit_e2):
       - 두 읽기 (게시 직전 · 게시 뒤) 가 한 번의 `rev-parse --show-toplevel --absolute-git-dir --path-format=absolute --git-common-dir --git-path index <묶은 가지>
         HEAD --symbolic-full-name HEAD` (바이트 · 정확히 일곱 줄 · 떨어진 HEAD 는 일곱째 줄 `HEAD`) — 옵션 튜플 TARGET_ARGS 를 git_target (precheck · S0) 과
         함께 써서 둘이 어긋나지 않는다. 돌려줌에 worktree {toplevel · git_dir · common_dir · index}. 못 읽으면 (rc ≠ 0 · 줄 수 · sha 꼴 · ref 꼴 · utf-8 아님 ·
         끊김 · 예외) worktree 까지 모두 None.
       - Run.bound = {worktree, branch, head} (S0 · identity 의 값 · 하나라도 없으면 S0 거부 · commit_e2 도 같은 셋을 요구 — 작업트리는 비어 있지 않은 dict).
       - 게시 직전: read ok · 작업트리 = 묶은 것 · 가지 = HEAD = 묶은 HEAD · HEAD 의 가지 = 묶은 가지일 때만 게시. 아니면 게시 0 (update-ref 0 · index 그대로) ·
         사유 '게시 직전 확인: <다른 칸> — 묶은 것과 다르다 · 게시하지 않는다 (게시 0 · index 그대로 · CF-B1 · MS-2) · 읽은 값 … · 묶은 값 …' — 다른 칸은
         '읽지 못함 (…)' 또는 '작업트리 (<다른 키>)' · '가지' · 'HEAD' · 'HEAD 의 가지' 를 모두 적는다.
       - 게시 뒤: read ok 인데 git 폴더 · 공통 폴더가 묶은 것과 다름 (store_moved) → 미상 (다른 저장소의 가지 값은 이 저장소의 게시 근거가 아니다 · reset 0 ·
         new_commit null · Run.published.branch_value = None · 사유 '게시 여부를 알 수 없다 (미상) — 게시 뒤 읽기가 다른 git 저장소를 가리킨다 …'). 같은
         저장소에서 toplevel · index 경로만 다름 → 세 갈래 판정은 그대로 (게시됨이면 new_commit 참) 이지만 reset 0 · 손 확인 — 'HEAD 가 움직임' 과 같은 길
         (`if hv != new or hs != branch or wt_moved` · 사유 '게시됐지만 <HEAD 가 새 커밋이 아니다 · HEAD 의 가지가 묶은 가지가 아니다 · 작업트리 (<키>) 가 묶은
         것과 다르다> — 커밋 <sha> 은 가지 <가지> 에 게시됐고 실제 index 는 맞추지 않는다 (reset 0 · 자동 복구 없음) · 손으로 확인 …'). 게시 뒤 git 은 그대로
         셋 이하.
       - 11_after_commit.json: commit.pre_publish_check · commit.publish_check 에 읽은 worktree.
     · MS-3 기록 쓰기 예외 (run publish_text · rc3_message · s10_write_message · main): main 의 `return s10(run, stopped)` 를 `except Exception` 으로 감쌌다 —
       traceback 을 그대로 남기고 stderr 에 한 줄 'S10 의 기록 쓰기가 예외로 끝났다 — 11_after_commit.json 이 없거나 불완전할 수 있다 (STOP.json 도 · 다시 쓰지
       않는다 · rc 1) · <게시 상태> : <예외 형> : <예외>' 를 내고 rc 1. 게시 상태는 rc 3 줄과 같은 네 꼴 (publish_text 한 곳 · sha · 가지 · 맞춤 여부 · 미상이면
       '미상 · 새 커밋 … · 가지 … = <읽은 값>'). 예외 글의 줄바꿈은 빈칸으로 (한 줄). IdentityLost (BaseException) 는 이 except 에 닿지 않아 그대로 rc 3 ·
       rc 3 줄 바이트는 1 차 판과 같다. E2 · R 에 새 파일 0 · 다시 쓰기 0.
     · 시험 빈틈 둘 (코드 고침 없음 · 새 사례만): 게시됨 · HEAD = 새 커밋인데 HEAD 의 가지 ≠ 묶은 가지 (T113 · 1 차 9 의 '시험 없는 방어' 였음) · 관측의
       TimeoutExpired (T114 · 1 차 9).
     · docstring: 모듈 '(v4 판 2 차 · 2026-12-21 · 주 세션 검토 MS-1 · MS-2 · MS-3 — 검토 발견 아님 · 요청 전 · Codex 지적 아님)' 단락 · CF-B1 단락의 읽기 ·
       관측 꼴 · read_refs · wt_diff · commit_e2 · publish_text · rc3_message · s10_write_message · main.
   - 3 차 (2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · 요청 전 · Codex 지적 아님 · 위임문 brief_v4_ms4.md · 실행기만 · 하네스는 c9e7219e… 그대로).
     2 차 판 = 보존 커밋 c8ad40c9 의 blob (실행기 e35725d9…) 에서 고쳤다 (numstat +15 −1):
     · MS-4 승인된 대상 (run production_plan · checks): precheck · S0 이 묶는 작업트리 · 가지는 지금까지 '실행기가 놓인 저장소 (plan["repo"] — 실행기 위치에서
       끌어냄) 의 지금 값' 이었다 — 다른 클론 · 다른 가지에서 부르면 그 값을 그대로 묶었다 (2 차 판: 같은 커밋의 가지 sideB 에서 precheck rc 0 · run 이 sideB 에
       게시 — red_ms4_prev 의 T115 · 1-3). 이제 계획에 글자로 고정한 승인된 대상 approved_target = {"toplevel": "/home/user/Yonghoon-DEM-DFT", "branch":
       "refs/heads/claude/14-gate-code-review-9qkx05"} (repo 에서 끌어내지 않는다 — 두 값은 주 세션이 이 컨테이너에서 맞춤을 확인 · 위임문) 과 checks 가 읽은
       {toplevel (git_target 의 worktree.toplevel) · branch (bound_branch 의 전체 이름)} 을 dict 로 견준다. 하나라도 못 읽었거나 (None) 다르면 (계획에 없거나
       꼴이 틀려도 다름) 문제 하나 {"묶을 작업트리 · 가지가 승인된 대상이 아니다 (계획 approved_target · MS-4 — 못 읽음도 다름)": {"want": <계획 값>,
       "got": <읽은 값>}}. 자리 = git_target · bound_branch 바로 뒤 (같은 checks → precheck rc 2 · run 은 S0 에서 rc 2 · 만들기 0).
     · 승인된 대상은 info.approved_target 에 적고 identity 에는 넣지 않는다 (identity 는 precheck ↔ S0 의 같음 대조 — 계획 글자는 실행기 sha 가 이미 묶는다 ·
       T115 가 identity 에 없음을 본다). S10 은 그대로 (S0 이 묶은 Run.bound 만 쓴다).
     · docstring: 모듈 '(v4 판 3 차 · 2026-12-21 · 주 세션 검토 MS-4 — 검토 발견 아님 · 요청 전 · Codex 지적 아님)' 단락 · production_plan 의 주석 · checks.
   - 이 작업 밖 (요청서 v4 문안 · 주 세션): CF-IF1 §E-1 wheel 기준 문안 · CF-N1 rc 문안 (재료 = 12) · CF-N2 의 사람이 보는 것 / 도구가 보는 것 문안.

3. GREEN (최종 코드 = 3 차 판 · 실행기 e6a43431… · 하네스 c9e7219e… · HEAD c8ad40c9 · 2026-12-21 → 22 · run_logged_main.py 기록)
   - green_repro_new.* : repro_v4_findings.py --target new → 25 / 25 PASS (rc 0 · stderr 0 B · stdout 5,816 B · 2026-12-21T23:57:57Z → 23:58:42Z · 시험 출력의
     44.7 s) — 1 의 RED (red_repro_v3) 와 같은 시험 바이트 (repro_v4_findings 2c037caf… · sandbox_lib a05edb10… — 두 meta 가 같은 sha) · 대상 = 실행기
     e6a43431… (meta: '미커밋 (작업트리 e6a434319591 ≠ HEAD blob e35725d91cc5)') · 하네스 c9e7219e… ('커밋됨').
   - selftest_runner.* : selftest_runner.py → 228 / 228 PASS · FAIL 0 · UNREACHED 0 · 예외 0 (rc 0 · stderr 0 B · stdout 49,225 B · 2026-12-21T23:58:47Z →
     2026-12-22T00:03:19Z · 시험 출력의 268.3 s) — 혼자 돌림 (시간에 민감한 사례가 있어 다른 시험 · 변이 점검과 겹치지 않게 · 앞뒤 ps 로 다른 시험 0 확인).
     사례 228 = 7 의 150 (v3) + 25 (repro_v4) + 53 (v4 새 · 2 차 T107–T114 · 3 차 T115–T118 포함). 1-2 · 1-3 의 RED 사례가 모두 PASS (T94 · T107–T114 · T27 ·
     T115–T117 · 대조 T1a · T113 · T114 · T118).
   - 맨 위 기록 모두의 meta LOCAL 줄 = 지금 이 폴더의 시험 도구 바이트 (mutation_proof_runner 625e1c43… · make_diffs b42de787… 포함 — 변이 목록을 기록 앞에 얼림 ·
     4 o) · code 줄 여덟 = 지금 저장소 바이트 (2026-12-22T00:04Z 에 대조 · 다른 줄 0).
   - 2 차 판 (e35725d9…) 때의 맨 위 기록 (GREEN 25 / 25 · selftest 224 / 224 · diff · RED 셋) 은 대체됨 → _dev/superseded_e35725d9/ · 1 차 판 (270e721d…) 의 것은
     _dev/superseded_270e721d/ (13 · 맨 위에는 최종 바이트 기록과 RED 만).
   - (기록 밖 개발 실행은 13.)

4. 설계 (주 세션 · §194) 보다 더 fail-closed 로 간 곳 · 자체 검토로 더한 것 (밝힘 — 설계에서 벗어난 곳은 모두 더 닫힌 쪽)
   a. 실행기의 재지정 거부가 프로세스 env 만이 아니라 계획의 자식 env (plan["environ"] — 시험만 주는 칸 · 운영 None) 도 본다 (T103a · F19).
   b. harness_deadline 이 '지금부터 하네스 상한 (harness_limits[mode]) 보다 먼 종료 시각' 도 거부한다 (요구는 '있어야 함' — 멀리 위조한 값으로 게시 앞 몫 대조를
      통과하지 못하게 · R4-IF2b '너무 멂' · F28). 그래서 실행기가 하네스 상한을 안다 (harness_limits · T27c 가 하네스 production 과 같음을 고정 · F67).
   c. Run.du 가 종료 시각을 모르면 부르지 않는다 (T95a · F33) · R · E2 소유 전 표본을 거부한다 (T95a · F52).
   d. git_target 이 네 값에 더해 realpath(저장소) = 저장소 문자열을 본다 (got/want 대조와 겹치는 줄 · 9 의 같은 값 변이).
   e. 게시 뒤 읽기에서 '게시 0' 은 update-ref 가 성공을 알리지 않았을 때만 — update-ref rc 0 인데 가지 = 옛 값이면 게시 0 이 아니라 미상 (T83 · F43).
   f. 관측 (diff --cached) 실패도 정상 아님 (요구는 'E2 스테이지 = 정상 아님 · 남의 스테이지 = 기록만') — 못 본 것을 깨끗하다고 보지 않는다 (T84 · F13 · F15).
   g. update-ref 를 부르지 못한 예외 (OSError 등) 도 잡아 게시 뒤 읽기로 정한다 (빠져나가 publish_check 없이 끝나지 않게 · T106 · F40) · read_refs 는 어떤 예외도
      올리지 않는다 (X80 · T94).
   h. 게시 직전 읽기를 guard('게시 직전 확인', 5 s) 안에서 한다 — 그 읽기 앞에서도 시간 · 소유 정체를 본다.
   i. 하네스의 '비정상' 에 rc 124 · 125 · 126 말고 실행기 returncode None · < 0 (신호) 도 넣었다 (T97b · F37).
   j. S0 이 묶을 가지 · HEAD 가 비면 거부한다 (precheck 가 먼저 거부하므로 닿지 않는 줄 · 9).
   자체 검토로 더한 사례 (개발 중 · 기록 전): T104 (미상 + E2 바꿔치기 → rc 3 줄에 가지 = 제3의 값 · v3 도 PASS 하는 대조) · T105 (게시 직전 확인 뒤 · update-ref
   직전에 같은 H 의 다른 가지로 전환 → update-ref 는 묶은 가지에만 · 다른 가지 그대로 · reset 0 — F12 'update-ref 를 HEAD 에' 를 잡으려고) · T106 (위 g).
   2 차 (위임문 brief_v4_ms_review.md 보다 더 닫힌 쪽 · 위임문과 다르게 한 것 — 모두 밝힘):
   k. 게시 직전 사유가 다른 칸을 하나가 아니라 모두 적는다 ('작업트리 (<키>)' · '가지' · 'HEAD' · 'HEAD 의 가지' · 못 읽었으면 '읽지 못함 (<꼴>)') + 읽은 값 ·
      묶은 값 (위임문: '어느 칸이 다른지').
   l. 게시 뒤 다른 git 저장소 (store_moved) 의 미상에서 Run.published.branch_value = None — 그 저장소의 가지 값을 rc 3 · MS-3 줄의 '가지 … = <읽은 값>' 에
      적지 않는다 (이 저장소의 근거가 아님 · 그 값은 첫 원인 · publish_check 에만). 그래서 그 길의 줄은 '가지 <가지> = None'.
   m. commit_e2 의 묶은 작업트리 요구는 '있음' 이 아니라 '비어 있지 않은 dict' (isinstance) — S0 가 묶은 꼴이 아니면 만들지 않는다 (같은 값 · 9).
   n. MS-3 줄의 예외 글은 줄바꿈을 빈칸으로 바꾼다 (위임문: '한 줄') — 예외 글이 여러 줄이어도 그 줄 하나로 게시 상태와 예외를 읽게. rc 3 줄은 바이트를
      바꾸지 말라는 위임문대로 그대로 둔다 (예외 글을 다루는 법도 1 차 그대로).
   o. 변이 목록을 기록 실행 (GREEN · selftest · diff) 앞에 얼렸다 (위임문 차례: 기록 → 변이). 기록 meta 의 LOCAL 줄 (mutation_proof_runner.py · make_diffs.py
      포함) 이 마지막 바이트와 같게 — 1 차와 같은 차례.
   p. 위임문이 고르지 않은 변이 둘을 더함: G08 (경로 줄 utf-8 엄격 · T94) · G09 (publish_check 의 worktree · T81b · T109 · T110).
   q. make_diffs.py 가 '미커밋' 을 고정 글자로 적지 않고 그때 HEAD blob 과 견주어 적는다 (보존 커밋 뒤 하네스는 커밋됨 · 실행기만 미커밋 — 고정 글자면 틀린
      meta 가 된다). diff 의 내용 · 이름 · 기준 (v3 b447eb7e) 은 그대로.
   r. make_prefix_mirror.py 는 2 차 판으로 다시 씀 (모드 하나 ms_prev = git show d738c91b · 고정 sha 대조 뒤에만 씀) · 그 거울 만들기도 run_logged_main.py
      로 기록 (red_ms_prev_mirror · 위임문은 red_ms_prev 만 이름 붙임).
   s. rc 3 줄의 '맞춤 하지 않음' 문구 (HEAD 가 움직였거나 가지가 바뀜 · …) 는 작업트리가 바뀐 길에도 그대로 쓴다 — rc 3 줄 바이트를 바꾸지 말라는 위임문
      때문 (작업트리라는 사유는 STOP.json 의 첫 원인에 있다).
   3 차 (위임문 brief_v4_ms4.md 보다 더 닫힌 쪽 · 위임문과 다르게 한 것 — 모두 밝힘):
   t. 새 사례 T117 (못 읽은 가지 — 같은 커밋 · 떨어진 HEAD → precheck 문제 둘 = CF-B1 + MS-4 · got.branch null) — 위임문의 '못 읽음도 다름' 을 직접 본다.
      G10 의 기대에 T117 을 더했다 (위임문: G10 → T115 · T116).
   u. 새 변이 넷 (위임문은 G10–G12): G13 (못 읽은 값 None 을 건너뛰고 견줌 — 못 읽음 = 같음 · fail-open → T117) · G14 (info.approved_target 을 안 적음 →
      T115 · T116) · G15 (가지만 견줌 → T116) · G16 (작업트리만 견줌 → T115 · T117).
   v. F02 의 기대를 R4-B1d → 새 사례 T118 (시험 빈틈 · 코드 고침 없음). 개발 점검 dev32 (--quick 전체 230 · 5) 에서 229 / 230 · 놓침 F02 — F02 (S0 의 identity
      대조가 가지를 안 봄) 를 켜도 R4-B1d 의 가지 전환은 이제 S0 의 MS-4 가 먼저 거부해 PASS 한다. 위임문은 '기대 목록은 필요할 때만 고침' — F02 를 빼거나
      같은 값 변이 (9) 로 돌리지 않고 그 층을 홀로 보는 사례를 더했다: T118 = 저장소는 승인된 가지 그대로 (MS-4 통과) · precheck 기록 stdout.log 의
      identity.branch 만 다른 이름 · 바깥 반환의 stdout 크기 · sha 를 새 바이트에 맞춤 (T73 의 꼴 — CE-B3 의 다른 대조는 통과) → run S0 rc 2 · 문제 하나 =
      'precheck 의 요청 · 승인 identity 가 지금과 다르다' · MS-4 문제 0 · 게시 0. 운영에서는 precheck rc 0 ⇒ 가지 = 승인된 가지 · S0 의 MS-4 통과 ⇒ 가지 =
      승인된 가지라 이 층은 겹친 방어다 (기록이 바뀌었거나 남의 기록일 때만 홀로 보인다). 앞 판 (c8ad40c9) 에도 있던 대조라 거기서도 PASS (대조 · 1-3).
      R4-B1d 는 사례로 남고 새 판에서도 PASS (이제 MS-4 · identity 두 겹이 거부).
   w. 시험 도구의 예외 잡기 (_try) 는 BaseException 까지 (KeyboardInterrupt 만 다시 올림 — SystemExit · IdentityLost 도 이름 붙은 FAIL). 넓힌 단위 사례 =
      T27 · T27b · T27c · T29 · T91 · T92 · T93 · T94 · T95 · T96a–d (위임문: T94 · T96c · T96d 와 다른 단위 사례). PASS 조건은 그대로 (예외면 늘 FAIL).
   x. T116 의 계획 고침은 plan_over 가 아니라 edit_plan (plan.json) — sandbox() 가 넣은 가지 값 (그 샌드박스의 지금 가지) 은 그대로 두고 작업트리만 바꾸려고.
   y. G11 의 바꾼 가지 글자 = refs/heads/main · G12 의 작업트리 글자 = /home/user/Yonghoon-DEM-DFT-copy (위임문: 가지 글자 · 작업트리 글자).
   z. 3 차 RED (red_ms4_prev) 의 ID = T1a · T27 · T115 · T116 · T117 · T118 — 대조 둘 (T1a 정상 run · T118 위 v). 위임문의 RED 사례는 T115 · T116 · T27.
   aa. 실행기를 고치기 전 (2026-12-21T23:25Z) 에 기록한 3 차 RED (red_ms4_prev_mirror · red_ms4_prev — 그때 ID 넷 T1a · T27 · T115 · T116 → 1 / 4) 는 그 뒤
      시험 도구를 더 고쳐 (T117 · T118 · G13–G16) 위임문 4 대로 맨 위를 다시 기록했다. 앞 기록은 차례 (RED 가 실행기 고침보다 먼저) 의 근거로
      _dev/red_ms4_before_runner_edit/ 에 바이트 그대로 둔다 (13).
   bb. make_diffs.py 의 meta kind 글 (고정 글자) 은 '2 차 주 세션 검토 MS-1–3' 까지만 적는다 — 도구를 얼리고 맨 위 기록을 만든 뒤 알아챘다. 그 글자 하나로
      make_diffs.py 를 고치면 모든 맨 위 기록 (meta 의 LOCAL 줄) 을 다시 만들어야 해서 고치지 않고 밝힌다 (머리 · diff 의 입력 sha · in_b · 내용은 3 차 판).

5. 개발 변이 점검 (기록 밖 · --quick) 이 찾은 것 — 변이의 기대 사례 목록 고침 (코드 · 사례 판정은 그대로)
   - dev08 (변이 216 · 기대 사례만 · 2026-12-21T20:40:18Z → 20:48:35Z · rc 1): 대조군 RM0 216 / 216 (291.7 s) · 214 / 216 잡힘 · 놓침 F38 · F39 — 둘 다 기대 사례
     하나는 실행된 FAIL 이고 다른 하나가 PASS 로 남음:
     F38 (update-ref 의 timeout 을 Run.left() 로): T76a FAIL · T76b PASS — T76b 는 update-ref 가 바로 끝나 timeout 값이 결과에 닿지 않는다 → 기대 = [T76a].
     F39 (update-ref 를 text 로): T101 FAIL · R4-IF3a PASS — 해석 예외를 F40 의 자리 (except Exception) 가 잡아 같은 '게시됨 · 성공을 알리지 않았다' 로 끝난다 (두 겹
     방어 · R4-IF3a 는 두 겹이 다 꺼진 v3 에서 FAIL) → 기대 = [T101] (단계 rc 를 잃는 것은 T101 만 본다).
     기대 사례가 UNREACHED 로 잡힌 변이 넷 (판정식에서 잡힘 · 6): M15 → T96d · X80 → T94 · F45 → T94 · F58 → T96c (단위 시험이 바뀐 함수의 예외로 판정 전에 끝남).
   - dev09 (--quick F38,F39 · 20:49:41Z → 20:54:36Z · rc 0): 대조군 PASS · 2 / 2.
   - dev10 (전체 사례 표본 — 변이 6 (M03 · M27 · X42 · F29 · F31 · F53) · 변이마다 selftest 216 전체 · --jobs 3 · 20:55:17Z → 21:10:02Z · rc 0 · 885.2 s):
     대조군 RM0 216 / 216 (selftest 280.1 s · 칸 284.8 s) · 6 / 6 잡힘 · 기대 18 = 실행된 FAIL 18 + UNREACHED 0 · 변이 칸 270.2 · 290.0 · 295.0 · 299.0 · 299.3 ·
     305.0 s. 덤 (기대 밖 PASS 아닌 사례): M03 → T28 · T8 (v3 기록 조각 1 과 같은 덤) · X42 → 15 사례 (v3 기록 0 → v4 에서 넓어짐: reset 을 빼면 기본 index
     의 E2 차이가 이제 관측에서 '정상 아님' 이라 정상 길 사례들이 함께 FAIL — R-B3i · R-IF1g · R4-IF3a · T1b · T1d · T1e · T26c · T7 · T79c · T81e · T84 · T85 ·
     T86 · T88 · T9c) · F29 → T81b · F31 → T95b · F53 → R4-IF4b.
     뒤 셋은 이 세대 변이의 결정적 덤이라 기대에 더했다 (그 사례가 바로 그 장치를 본다): F29 + T81b (정상 run 의 commit.deadline_check 기록이 없어짐) ·
     F31 + T95b (timeout 을 종료 시각에 묶지 않으면 t ≥ 1 이라 '남은 시간이 없다' 에서도 du 를 부름) · F53 + R4-IF4b (같은 within 참 — 링크로 바뀐 outer 의
     마지막 du 미관측이 한도 안으로).
   - dev12 (--quick F29,F31,F53 · 기대를 넓힌 뒤 · 21:11:04Z → 21:16:15Z · rc 0 · 310.5 s): 대조군 216 / 216 (277.9 s) · 3 / 3 잡힘 · 기대 9 = 실행된 FAIL 9.
     → 기대 사례 합 362 → 365. 변이 목록 (mutation_proof_runner.py 2d5ef21a…) 은 여기서 얼렸다 (그 뒤 GREEN · selftest 기록 · 바꾸지 않음).
   - 2 차 (실행기를 고친 뒤 · 원문 자리가 깨진 9 변이를 새 자리로 옮기고 (6-1) G01–G09 를 더한 목록 bd5ccaa6… 으로):
     dev19 (--quick 전체 225 · --jobs 4 · 2026-12-21T22:21:47Z → 22:29:26Z · rc 0 · 458.4 s): 대조군 RM0 224 / 224 (287.7 s) · 225 / 225 잡힘 · 놓침 0 ·
     기대 377 = 실행된 FAIL 373 + UNREACHED 4 (1 차와 같은 넷: M15 → T96d · X80 → T94 · F45 → T94 · F58 → T96c) · 덤 0 → 기대 목록 고침 0.
     변이 목록 (mutation_proof_runner.py bd5ccaa6…) 은 여기서 얼렸다 (2026-12-21T22:31:31Z · 그 뒤 GREEN · selftest · diff 기록 · 바꾸지 않음).
   - 3 차 (실행기 MS-4 를 고치고 G10–G14 를 더한 목록 · 단위 사례의 예외 잡기 뒤):
     dev32 (--quick 전체 230 · --jobs 4 · 2026-12-21T23:32:39Z → 23:39:37Z · rc 1 · 417.5 s): 대조군 PASS · 229 / 230 잡힘 · 놓침 F02 · 기대 385 = 실행된 FAIL 384 +
     UNREACHED 0 + 그 밖 1 (F02 의 R4-B1d PASS). UNREACHED 0 = 앞 판의 넷 (M15 · X80 · F45 · F58) 이 이제 실행된 FAIL (위임문의 목표). F02 는 MS-4 에 가려짐 →
     새 시험 빈틈 사례 T118 로 기대를 옮김 (4 v · dev34–36: T118 이 새 판 PASS · c8ad40c9 바이트 PASS · F02 거울에서 판정 FAIL (rc_r 0 · R · E2 생김 · 문제 [])).
     같은 때 G15 · G16 을 더함 (4 u · dev40 — 기대 사례가 판정 FAIL).
     dev38 (--quick 전체 232 · 얼린 목록 · --jobs 4 · 2026-12-21T23:47:32Z → 23:54:43Z · rc 0 · 430.6 s): 대조군 RM0 228 / 228 (278.1 s) · 232 / 232 잡힘 · 놓침 0 ·
     기대 388 = 실행된 FAIL 388 + UNREACHED 0 · 덤 0 → 기대 목록 고침 0. 변이 목록 (mutation_proof_runner.py 625e1c43…) 은 여기서 얼렸다 (2026-12-21T23:55:45Z ·
     그 뒤 맨 위 기록 · 바꾸지 않음).

6. 변이 증명
   6-1. 목록 (mutation_proof_runner.py 625e1c43… · 변이 232 · 사례 ID 228 · 기대 사례 (변이 × 사례) 388 — 2 차 판 bd5ccaa6… 은 225 · 224 · 377 · 1 차 판 2d5ef21a…
        은 216 · 216 · 365)
   - 232 = v3 146 − 은퇴 1 (X79) + 1 차 F01–F71 (71) + 2 차 G01–G09 (9) + 3 차 G10–G16 (7). 판정식은 v3 와 같다 (Codex CE-N1): 변이마다 selftest_runner 전체 (228) 를
     --status-out 으로 돌려 ID 마다
     PASS · FAIL · UNREACHED → 잡힘 = rc 1 이고 기대 사례가 모두 PASS 아님 (실행된 FAIL · UNREACHED 를 따로 셈 · 기대 밖 PASS 아닌 사례 = 덤) · 대조군 RM0 = rc 0 ·
     모두 PASS · 예외 0 (조각마다 맨 앞에 혼자).
   - v4 자리 옮김 23 (원문이 바뀐 자리를 같은 장치의 새 자리로 · 변이 이름에 'v4 자리 옮김'): M15 (find_approval 의 칸별 대조 · 기대 + T96d) · M19 (세 갈래 판정의
     게시 0 가지) · N19 (격리 index 의 add · index=) · N29 (요청서 경로 v4 → v3) · N38 (guarded 의 _20261216 가운데 줄) · X37 (Run.git 의 GIT_INDEX_FILE · 기대 + T91b) ·
     X38 (날 update-ref 의 CAS) · X39 (게시됨 뒤 HEAD · HEAD 의 가지 판정 · 기대 R4-B1c · T105) · X41 (commit-tree → git commit · 묶은 HEAD) · X42 (reset 뺌 · 기대 +
     T81b) · X48 (du rc 확인 · 들여쓰기) · X59 (guard('update-ref', 10.0)) · X60 (게시 뒤 reset 을 게시 전 단계처럼) · X61 (게시 뒤 읽기 앞에 guard) · X63 (관측 timeout) ·
     X64 (게시 뒤 읽기 timeout) · X66 · X67 (세 갈래 판정 줄 · 기대 + T83 · T104) · X68 (길 B 첫 원인) · X69 (publish_check) · X74 (손 맞춤 안내 · 기대 + T79c) · X80
     (read_refs 의 except · 기대 T77d · T94) · X81 (update-ref 바로 앞의 미상 · 기대 T88).
   - 은퇴 1: X79 (v3 3 차 D-a 의 길 B 관측 생략 표지를 끔) — v4 에서 그 표지 (OBS_SKIPPED_PATH_B) 와 관측 생략이 없어졌다 (2). 반대 방향 '관측 끔' 은 F13.
   - 새 F01–F71 (장치마다 하나 이상 · 기대 사례 · mutation_proof_runner.py 의 설명):
     CF-B1  F01 identity 에서 작업트리 뺌 · F02 / F03 S0 대조가 가지 / HEAD 를 안 봄 · F04 HEAD 40 자 확인 끔 · F05 git 대상 문제 안 올림 · F06 git 대상이 toplevel 만 ·
            F07 묶을 가지 문제 안 올림 · F08 refs/heads/ 아니어도 받음 · F09 S10 시작 HEAD 대조 끔 · F10 게시 직전 확인 끔 · F11 게시 직전 확인이 HEAD 의 가지를 안 봄 ·
            F12 update-ref 를 HEAD 에 · F13 관측 끔 · F14 E2 차이 정상으로 · F15 관측 실패 정상으로 · F16 남의 스테이지도 실패로
     CF-B2  F17 하네스 재지정 거부 끔 · F18 실행기 재지정 거부 끔 · F19 계획 env 안 봄 · F20 Run.git 이 env 를 밝히지 않음 · F21 / F22 실행기 / 하네스 목록에서 GIT_NAMESPACE 뺌
     CF-IF2 F23 종료 시각 env 안 넘김 · F24 종료 시각을 실행기 시작 때 다시 잼 · F25 종료 시각 문제 안 올림 · F26 유한 확인 끔 · F27 지남 확인 끔 · F28 너무 멂 확인 끔 ·
            F29 게시 앞 하네스 몫 대조 끔 · F30 몫에서 du · 쓰기 뺌 · F31 du timeout 을 종료 시각으로 묶지 않음 · F32 남은 시간 0 이어도 du · F33 종료 시각 몰라도 du ·
            F34 / F35 manual_check 를 안 남김 / stderr 에 안 적음 · F36 precheck 에도 안내 · F37 신호로 죽음을 비정상으로 안 봄
     CF-IF3 F38 update-ref timeout = Run.left() · F39 update-ref text · F40 update-ref 예외를 안 잡음 · F41 update-ref 끊김을 따로 안 적음 · F42 new_commit 거짓 (null 아님) ·
            F43 성공 + 옛 값을 게시 0 으로 · F44 SHA40 대문자 받음 · F45 셋째 줄 꼴 확인 끔 · F46 / F47 rc 3 줄이 게시 0 / 미상을 '게시 전' 으로 · F48 미상 길의 가지 값
            안 둠 · F49 reset text
     CF-IF4 F50 필수 경로 확인 끔 · F51 링크 받음 · F52 소유 전 표본 · F53 마지막 du 미관측을 한도 안으로
     CF-N2  F54 겹친 키 받음 · F55 모르는 칸 받음 · F56 request 남는 칸 받음 · F57 공백 user_text 받음 · F58 형 확인 끔 · F59 / F60 / F61 sha 칸 · request.sha256 ·
            request_commit hex 확인 약화 · F62 BLOCK_KEYS 에서 user_text 뺌
     고정값 F63 guarded v4 줄 뺌 · F64 보호 파일에서 요청서 v3 뺌 · F65 update_ref_timeout 20 · F66 du_reserve 0 · F67 하네스 run 상한 1900 · F68 TRAILER 첫 줄을 v3 로 ·
            F69 메시지에서 TRAILER 뺌 · F70 env_names 를 하네스 env 로 · F71 바깥 반환 deadline 칸 뺌
   - 2 차 자리 옮김 9 (2 차 실행기 고침이 원문을 바꾼 자리를 같은 장치의 새 자리로 · 기대 사례 그대로 · 변이 이름에 '2 차 자리 옮김'): X39 (게시됨 뒤 조건 —
     이제 작업트리 wt_moved 가 든 줄) · X63 (관측 timeout — --no-renames 관측) · X66 · X67 (세 갈래 판정 — store_moved 뒤의 안쪽 토막) · F10 (게시 직전 판정 =
     differs 의 if) · F11 (다른 칸 목록에서 'HEAD 의 가지' 뺌) · F13 (관측 끔 — --no-renames 관측) · F45 (일곱 줄 읽기의 일곱째 줄 꼴) · F48 (미상 길의 가지 값 —
     다른 저장소면 None 인 꼴).
   - 2 차 새 G01–G09 (주 세션 검토 MS-1–3 · 시험 빈틈 — 8 의 2 차 표 · [기대]):
     G01 관측에서 --no-renames 뺌 [T107] · G02 게시 직전 작업트리 비교 끔 [T108] · G03 게시 뒤 작업트리 (toplevel · index) 비교 끔 [T109] · G04 게시 뒤 다른 git
     저장소를 미상으로 안 봄 (store_moved = False) [T110] · G05 S10 예외 잡기 끔 (except ZeroDivisionError · traceback 만) [T111 · T112] · G06 게시 뒤 HEAD 의 가지
     비교 끔 [T113] · G07 관측 끊김을 빈 관측으로 [T114] · G08 경로 줄을 errors=replace 로 [T94] · G09 publish_check 의 worktree 뺌 [T81b · T109 · T110] —
     기대 12 → 365 + 12 = 377 (1 차 216 변이의 기대는 그대로 · 자리 옮김 9 도 기대 그대로).
   - 3 차 새 G10–G16 (주 세션 검토 MS-4 — 8 의 3 차 표 · [기대]): G10 승인된 대상 대조 끔 (if False) [T115 · T116 · T117] · G11 운영 계획의 승인된 가지 글자를
     refs/heads/main 으로 [T27] · G12 운영 계획의 승인된 작업트리 글자를 /home/user/Yonghoon-DEM-DFT-copy 로 [T27] · G13 못 읽은 값 (None) 을 건너뛰고 견줌
     (fail-open) [T117] · G14 info.approved_target 안 적음 [T115 · T116] · G15 가지만 견줌 [T116] · G16 작업트리만 견줌 [T115 · T117] (G13–G16 은 하위 작업이 더함 ·
     4 u) — 기대 11. 기대를 고친 변이 하나: F02 [R4-B1d → T118] (4 v · 원문 · 바꿀 내용 그대로). 앞 225 변이의 원문은 모두 그대로 한 번씩 (3 차 자리 옮김 0) →
     기대 377 + 11 = 388.
   - 원문 자리 점검 (_dev/check_mut.py · 기록 밖): 변이 모두 바꿀 원문이 대상 파일에 정확히 한 번 · 바꾼 사본이 문법상 맞음 · 원문 ≠ 바꿀 내용 · 기대 사례가
     모두 사례 ID 에 있음 · 겹친 ID 0 → 문제 0 (1 차: F38 · F39 · F29 · F31 · F53 의 기대를 고친 뒤에도 0 · dev14. 2 차: 실행기를 고친 뒤 9 자리가 '한 번' 이
     아니게 됨 → 위 자리 옮김 → 225 변이 · 문제 0 · 사례 ID 224 — 얼린 바이트로 다시 dev22. 3 차: 실행기를 고친 뒤에도 앞 225 원문은 모두 한 번 (자리 옮김 0) →
     232 변이 · 문제 0 · 사례 ID 228 — dev29 · dev39 · 13).
   - 개발 점검 (기록 밖 · 5 · 13): 1 차 — --quick 전체 216 (dev08) + 고친 둘 (dev09) → 216 / 216 잡힘. 전체 사례 표본 (dev10 · 변이 6) → 6 / 6 잡힘 · 덤에서
     F29 · F31 · F53 의 기대를 넓힘 → dev12 (--quick 그 셋) 3 / 3. 2 차 — --quick 전체 225 (dev19 · 얼린 목록) → 225 / 225 잡힘 · 기대 고침 0. 3 차 — --quick
     전체 230 (dev32) → 229 / 230 (F02 → T118 · 4 v) → 얼린 232 (dev38) → 232 / 232 · UNREACHED 0 (5).
     변이마다 228 사례 전체로 판정하는 것은 기록 실행 (6-2) 이 처음이다 (1 차 dev10 의 6 개 · 216 사례 말고는 · 2 차 · 3 차는 전체 사례 표본을 돌리지 않았다).

   6-2. 기록 실행 — 주 세션이 돌린다 (이 작업은 기록 실행 0). 조각 (3 차 · 주 세션 지시: --jobs 6 · 거의 같은 세 조각 · 변이마다 selftest 전체):
   - 3 조각 = 78 · 78 · 76 변이 (목록 차례 그대로 · 조각마다 맨 앞에 대조군 RM0 혼자 · 그 뒤 변이 6 개씩 함께 · 변이마다 --salt 세 자리 = 변이 번호) — 조각별 기대
     사례 110 · 161 · 117 = 388 (_dev/chunks.py 3 이 mutation_proof_runner.py 625e1c43… 에서 셈 · 조각 1 = M01…X13 · 2 = X14…F11 · 3 = F12…G16 · 합 232 · 겹침 0 ·
     세 명령의 --only 를 이으면 목록 차례 그대로 — 확인).
   - 6 개 동시 (기록 밖 · 13):
     주 세션 개발 점검 (위임문에서 옮겨 적음 · 1 차 판 · 216 사례): selftest 하나 = CPU 148 s · 벽시계 296 s · 6 개 동시 (2026-12-21T21:44:53Z → 21:50:48Z) =
     6 × 216 / 216 PASS · stderr 0 B · 각 336–344 s.
     이 작업의 다시 잼 (2 차 판 · 224 사례 · 얼린 바이트): dev24 — selftest_runner.py --salt 901 … 906 여섯을 함께 (2026-12-21T22:47:30Z → 22:53:13Z · 343 s) →
     6 × 224 / 224 PASS · rc 0 · stderr 0 B · 시험 출력의 332.4–334.1 s. (dev23 — 같은 여섯을 --salt 없이 → 각 220–223 / 224 (R-IF2c 6 · T28 3 · T8 · T11 · T11c):
     salt 가 없으면 여섯이 같은 표지 이름을 써서 한 사본의 표지 정리가 다른 사본의 자식을 끝낸다 (R-IF2c: 자식이 SIGKILL · stop 'rc -9') — 시험 틀의 겹침이지
     코드 발견이 아니다. 변이 증명은 변이마다 다른 --salt 를 준다 (mutation_proof_runner.py · 앞 세대 그대로) · 개발 실행으로 selftest 를 겹쳐 돌릴 때도 salt 를
     달리 줄 것.) 3 차는 6 개 동시를 다시 재지 않았다 (사례 224 → 228 · 늘어난 넷은 각 1 s 안팎).
   - 시간 (추정 — 위 잰 값에서 셈 · 잰 시간 아님): 대조군 혼자 ≈ 270–290 s (3 차 기록 selftest 268.3 s · dev38 RM0 278.1 s) + 78 ÷ 6 = 13 바퀴 (76 ÷ 6 도 13) × 6 개
     동시 칸 ≈ 340–350 s (2 차 dev24 의 343 s + 변이 칸 준비 ≈ 5 s) → 조각 ≈ 4,700–4,850 s (≈ 78–81 분) · 3 조각 ≈ 4 시간 + 조각 사이. 4 코어 · 6 개 동시라 칸은
     혼자 돌 때보다 ≈ 16 % 길다 (2 차: 286.6 → 333 s). (변이마다의 --salt = 목록 번호 001–232 · 대조군 000 — 한 조각 안에서 겹치지 않는다.)
   - 틀: run_logged_main.py (repo_head 주석 · status · .git/index 를 그 자리에서 잼 · meta 의 LOCAL 줄 = 시험 도구 sha — 합계가 지금 바이트와 대조). 기록 meta 의
     대상은 실행기 e6a43431… (미커밋 작업트리 · HEAD c8ad40c9 의 blob 은 e35725d9) · 하네스 c9e7219e… (커밋됨) 여야 한다 — 그 사이 실행기를 커밋하면 meta 의
     repo_head 주석만 '커밋됨' 으로 바뀌고 sha 는 같다 (합계는 sha 를 본다).
   - 명령 (이 폴더에서 · 한 번에 한 조각 · 다른 시험 · 개발 실행과 겹치지 않게 · 앞뒤에 `date -u` 와 SP₀ 없음 확인 · x 모드라 같은 이름이 있으면 시작하지 않음 ·
     맨 위에 mutation_proof_r4_* 없음 — 주 세션이 멈춘 2 차 판 조각 1 은 _dev/aborted_r4_1_main/ · 13):
     1  /usr/bin/python3.11 -I -B run_logged_main.py mutation_proof_r4_1 mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 6 --only M01,M02,M03,M04,M05,M06,M07,M08,M09,M10,M11,M12,M13,M14,M15,M15b,M16,M17,M18,M19,M20,M21,M22,M23,M24,M25,M27,N01,N02,N03,N04,N05,N06,N07,N08,N09,N10,N11,N12,N13,N14,N15,N16,N17,N18,N19,N20,N21,N22,N23,N24,N25,N26,N27,N28,N29,N30,N31,N32,N33,N34,N35,N36,N37,N38,X01,X02,X03,X04,X05,X06,X07,X08,X09,X10,X11,X12,X13 --summary-out mutation_proof_r4_1_summary.json
     2  /usr/bin/python3.11 -I -B run_logged_main.py mutation_proof_r4_2 mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 6 --only X14,X15,X16,X17,X18,X19,X20,X21,X22,X23,X24,X25,X26,X27,X28,X29,X30,X31,X32,X33,X34,X35,X36,X37,X38,X39,X40,X41,X42,X43,X44,X45,X46,X47,X48,X49,X50,X51,X52,X53,X54,X55,X56,X57,X58,X59,X60,X61,X62,X63,X64,X65,X66,X67,X68,X69,X70,X71,X72,X73,X74,X75,X76,X77,X78,X80,X81,F01,F02,F03,F04,F05,F06,F07,F08,F09,F10,F11 --summary-out mutation_proof_r4_2_summary.json
     3  /usr/bin/python3.11 -I -B run_logged_main.py mutation_proof_r4_3 mutation_proof_runner.py --repo /home/user/Yonghoon-DEM-DFT --jobs 6 --only F12,F13,F14,F15,F16,F17,F18,F19,F20,F21,F22,F23,F24,F25,F26,F27,F28,F29,F30,F31,F32,F33,F34,F35,F36,F37,F38,F39,F40,F41,F42,F43,F44,F45,F46,F47,F48,F49,F50,F51,F52,F53,F54,F55,F56,F57,F58,F59,F60,F61,F62,F63,F64,F65,F66,F67,F68,F69,F70,F71,G01,G02,G03,G04,G05,G06,G07,G08,G09,G10,G11,G12,G13,G14,G15,G16 --summary-out mutation_proof_r4_3_summary.json
   - 합계 (모든 조각 뒤): /usr/bin/python3.11 -I -B aggregate_mutation_r4.py . 3 (stdout 만 · 기본 조각 수도 3 · v3 의 main_mutation_aggregate.txt 꼴로 남기면 됨).
     rc 0 의 조건 = 조각 3 모두 · 변이 이름 = 목록 232 (겹침 · 빠짐 · 목록 밖 0) · 모두 잡힘 · 대조군 3 / 3 이 228 / 228 · 표지 · stderr · 예외 · 설정 실패 · '그 밖' 0 ·
     quick 아님 · 조각마다 meta 의 rc 0 · stderr 0 B · 그때 시험 도구 (meta 의 LOCAL 줄) sha = 지금 이 폴더 · 실행기 · 하네스 sha = e6a43431… · c9e7219e… ·
     변이마다 요약의 기대 = 지금 목록의 기대 · 기대 합 388. 합계 도구는 3 차에서 고정값 (실행기 e6a43431…) · 사례 228 · docstring 의 수 (232 · 228 · 388) 만
     바꿨다 (판정 그대로 · 지금 판 cdcfb043… · 앞 판 사본 _dev/aggregate_mutation_r4.before_ms4.py = 45076afc… · 그 앞 _dev/aggregate_mutation_r4.before_ms2.py =
     edc39dcd…). 합성 요약 · meta 로 한 개발 점검: 좋은 묶음 rc 0 · 하나씩 망가뜨린 10 꼴 rc 1 — 1 차 dev13 (8 조각 · 216) · 2 차 dev20 (3 × 75 · 224) · 3 차 dev41
     (78 · 78 · 76 · 228 · 새 고정값) · 13.
   - --quick (dev38 · 5) 에서 기대 388 = 실행된 FAIL 388 + UNREACHED 0 였다 (2 차 dev19 의 UNREACHED 넷은 3 차 시험 도구에서 실행된 FAIL). 기록의 합계가 이와
     다르면 그 변이를 따로 볼 것 (판정은 둘 다 '잡힘' 이지만 수가 달라진 까닭은 밝혀야 한다). 덤 (기대 밖 PASS 아닌 사례) 은 판정에 들지 않는다 (1 차 dev10:
     X42 → 15 사례 등).
   - 결과 (주 세션이 채움 · 16 · 기록 mutation_proof_r4_{1,2,3}.* · 합계 main_mutation_aggregate.txt):
     | 조각 | 변이 | 시각 (UTC) · 걸린 시간 | rc · stderr | 대조군 RM0 | 잡힘 | 기대 사례 = 실행된 FAIL + UNREACHED | 덤이 있는 변이 |
     | 1 | 78 (M01…X13) | 2026-12-22T00:17:38Z → 2026-12-22T01:22:24Z · 3885.9 s | 0 · 0 B | 228 / 228 (266.1 s) | 78 / 78 | 110 = 110 + 0 | 17 (덤 사례 574 · UNREACHED 0) |
     | 2 | 78 (X14…F11) | 2026-12-22T01:22:37Z → 2026-12-22T02:30:06Z · 4048.4 s | 0 · 0 B | 228 / 228 (259.8 s) | 78 / 78 | 161 = 161 + 0 | 20 (덤 사례 253 · UNREACHED 0) |
     | 3 | 76 (F12…G16) | 2026-12-22T03:07:46Z → 2026-12-22T04:28:33Z · 4847.2 s | 0 · 0 B | 228 / 228 (270.3 s) | 76 / 76 | 117 = 117 + 0 | 14 (덤 사례 328 · UNREACHED 0) |
     | 합 | 232 | — | 셋 모두 0 · 0 B | 3 / 3 | 232 / 232 | 388 = 388 + 0 | 51 (덤 사례 1155 · UNREACHED 0) |
     (그 밖 (기대 사례가 PASS 로 남음 · 없음) 0 · 표지 0 · 시험 틀 예외 0 · 설정 실패 0 · 변이 이름 = 목록 232 · 겹침 0 — aggregate_mutation_r4.py 가 세 요약 JSON 과 meta 를 읽기만
      해서 셈. 셋 모두 HEAD bd7bb839 · 진짜 저장소의 .git/index · status 줄 수 시작 = 끝 · SP₀ 없음 (16).)
     덤 (기대 밖 PASS 아닌 사례 — 잡힘 판정에는 세지 않는다 · 변이 → 사례 수 · 처음 몇): M01 145 (R-B1a, R-B1b, R-B1c, R-B1d …) · M03 2 (T28, T8) · M07 1 (T51) · M10 4 (R-IF2b, R-N3a, T28, T97a) · M11 2 (T28, T97a) · M12 3 (R-IF2b, T28, T97a) · M16 1 (R-N2a) · M18 1 (T9b) · M19 1 (T106) · N01 167 (R-B1a, R-B1b, R-B1c, R-B1d …) · N03 155 (R-B1a, R-B1b, R-B1c, R-B1d …) · N04 1 (T51) · N28 10 (T106, T114, T76a, T76b …) · N32 74 (R-B3i, R-B4a, R-B4b, R-B4c …) · N36 1 (R-N2a) · X02 1 (T80b) · X03 5 (R4-IF3d, T104, T77e, T78 …) · X25 2 (R4-B1e, T118) · X37 25 (R4-B1a, R4-B1c, R4-IF2a, R4-IF3b …) · X38 1 (T104) · X39 2 (T109, T113) · X41 54 (R-B3i, R-B5b, R-B5c, R-IF1g …) · X42 18 (R-B3i, R-IF1g, R4-IF3a, T107 …) · X50 1 (T1i) · X61 3 (R4-IF3d, T104, T87) · X63 2 (T77a, T77b) · X65 2 (T27, T81b) · X66 8 (R-B5c, R4-IF3a, R4-IF3b, R4-IF3c …) · X67 4 (R4-IF3b, R4-IF3c, T112, T83) · X68 1 (R4-IF3a) · X69 9 (R4-B1c, R4-IF3a, T101, T105 …) · X71 3 (R4-IF3d, T104, T87) · X72 2 (R4-IF3d, T111) · X73 1 (T111) · F01 113 (R-B1b, R-B1c, R-B1d, R-B2j …) · F07 1 (T117) · F10 1 (T108) · F13 5 (T107, T114, T76a, T77a …) · F14 1 (T107) · F15 1 (T114) · F16 1 (T107) · F20 1 (T91b) · F23 146 (R-B1a, R-B1b, R-B1c, R-B1d …) · F42 6 (R-B5c, R4-IF3b, R4-IF3c, T110 …) · F43 1 (T112) · F47 1 (T112) · F48 1 (T112) · F62 158 (R-B1a, R-B1b, R-B1c, R-B1d …) · F65 2 (T76a, T81b) · F66 1 (T81b) · G01 3 (T76a, T77a, T77b)

7. 시험 사례 · 바뀐 기대
   - v3 150 사례는 모두 옮겼다 (판정 약화 0). 바뀐 기대 (고친 동작 때문 · 사유 · selftest_runner.py 의 'v4 바뀐 기대' 주석에 같은 내용):
     T9b   — update-ref 뒤에는 결과가 무엇이든 게시 뒤 읽기 한 번 → 단계 기록 끝 둘 = [update-ref, 128] · [rev-parse (게시 뒤), 0] (v3: 끝 하나 [update-ref, 128]) ·
             가지 = 기대 HEAD 라 게시 0 (publish_state 게시 0 · publish_check.published 거짓) 을 더 봄. 앞 판정 (시도함 · rc 128 · 새 커밋 없음 · HEAD 그대로 · rc 1 ·
             첫 원인 S10 'commit' · 'update-ref') 은 그대로.
     T27   — 운영 고정값: 요청서 v4 경로 · 보호 파일 + 재구축 요청서 v3 · guarded + …_selftest_v4_20261221 · 새 계획 키 넷 (update_ref_timeout_s · du_reserve_s ·
             write_reserve_s · harness_limits) 의 값 · TRAILER sha 2fefdda0… → ef505021… (2026-12-21 커밋 귀속 규칙 — 검토 발견 아님 · 2). 나머지 v3 값은 그대로 같음을 본다.
     T27c  — 고정 관계에 v4 몫을 더함: (post 15 · update-ref 10 · du 3 · 쓰기 2) 의 값 · 형 float · need = 10 + 3 × 15 + 3 + 2 = 60 = 하네스 run 상한 − total_s ·
             harness_limits = 하네스 production. v3 의 60 ≥ 3 × 15 + 10 · 60 ≥ 2 × 15 + 10 도 그대로.
     T75b  — update-ref 의 timeout 이 고정 10 s 라 9 s 지연은 여유 1 s → 8 s 지연 · S10 배정 12.5 s 로 같은 목적 (reset 앞 남은 몫 < 5 s · update-ref 앞 ≥ 10 s) ·
             게시 뒤 단계의 차례 = [rev-parse (게시 직전), 0] · [update-ref, 0] · [rev-parse (게시 뒤), 0] · [reset, 0] · [diff --cached (관측), 0] (v3: reset · rev-parse HEAD ·
             관측). 판정 (게시 뒤 단계를 건너뛰지 않음 · 실제 index = 새 HEAD · E2 삭제 스테이지 0 · rc 0 · ok) 은 그대로.
     T76a  — update-ref 의 timeout = 10 s 고정 (v3: Run.left()) → 감시의 시계 앞당김 몫을 v3 의 실제 몫과 같은 150 s 로 고정 (jump_s) · 게시 뒤 git 의 차례 =
             rev-parse <가지> HEAD --symbolic-full-name HEAD · reset · diff (모두 15 s) · update-ref 의 timeout = 10.0 을 더 봄.
     T76b  — 같은 실행 (앞당김 150 s 고정) · 판정 그대로.
     T77a · T77b — update-ref 뒤 git 은 정확히 셋 = 읽기 (HEAD 확인 포함) · reset · 관측 (v3 3 차: 가지 읽기 · reset · rev-parse HEAD · 관측 생략 표지) ·
             real_index_staged_after = [] (표지 아님) — 길 B 도 관측한다.
     T77c  — 이름이 '미상' · new_commit null (v3: 거짓) · publish_state 미상.
     T77d  — 감시의 OSError 를 v4 읽기 꼴 · update-ref 를 본 뒤에만 (oserror_after) · new_commit null · publish_state 미상.
     T77e  — 감시의 꼴을 T77d 와 같이 · 판정 그대로.
     R-B5c (repro_ce_findings) — 가짜 git 이 update-ref 를 부르는 순간 (게시 직전 확인 뒤) 남의 커밋으로 가지를 옮김 → CAS 거부 · 가지 = 남의 커밋 (새 커밋도
             기대 HEAD 도 아님) → v4 는 미상 (new_commit null · publish_state 미상 · 첫 원인에 '미상') — v3: 문구 '알 수 없음' · new_commit 거짓. 나머지 판정 (옮긴
             커밋이 있음 · HEAD = 남의 커밋 · 처음 HEAD 뒤 커밋 수 1 (남의 커밋뿐) · rc 1 · 첫 원인 S10 · 'update-ref') 은 그대로.
     (T79a · T79b 는 기대를 바꾸지 않았다 — 손 맞춤 안내 `git reset -q HEAD -- <E2>` 를 v3 문구 그대로 두었다 (dev04 에서 한때 다른 문구로 FAIL → 실행기를 되돌림).)
   - 같은 함수의 판정 보강 (기대 변경 아님): T11c 의 함수 (t_leftover_after_exit) 에 T97a (manual_check) 를 더함 · T27 에 TRAILER sha 를 v4 값으로.
   - 새 사례 66 = 재현 시험 25 (repro_v4_findings · 새 대상 · RED 1) + 합성 41:
     T27d (상수: REDIRECT_VARS 일곱 · 두 파일 같은 차례 · 종료 시각 env 이름 · 블록 칸 11 · SHA40 꼴 · 길 B 표지 없음) · T29b (실행기가 읽는 REIL_* env 는 종료 시각
     하나 · 하네스가 t_start + 상한으로 줌) · T81a (precheck identity 의 작업트리 넷 · 가지 · HEAD · info.deadline) · T81b (정상 run 의 게시 직전 확인 · 하네스 몫
     60 · 게시됨 · 관측 []) · T81c (넘긴 env 이름 · 재지정 0 · deadline 기록 · manual_check 없음) · T81d (S0 identity = precheck identity) · T81e (TRAILER 끝 두 줄) ·
     T82 (S10 시작 대조 뒤 남이 가지를 옮김 → 게시 직전 확인이 게시 0 · update-ref 0) · T83 (update-ref rc 0 + 옛 값 → 미상) · T84 (관측 실패 → 정상 아님) ·
     T85 (맞춤 뒤 E2 아래 스테이지 → 정상 아님) · T86 (남의 스테이지는 기록만 · rc 0) · T87 (게시 0 + E2 바꿔치기 → rc 3 '게시 0' 줄) · T88 (부르는 순간 미상) ·
     T89 (떨어진 HEAD → precheck 거부) · T90 (HEAD 출력이 40 자 아님 → 거부) · T91a · T91b (Run.git env 단위) · T92 (git_target 단위) · T93 (bound_branch 단위) ·
     T94 (read_refs 단위 · 꼴 13) · T95a–d (du 단위: 소유 전 · 종료 시각 모름 · 남은 시간 0 · timeout 상한 · 필수 경로 없음 · 링크) · T96a–d (승인 블록 단위: 맞음 ·
     hex · 형 · 꼴) · T97a–d (manual_check: rc 126 · 신호 −9 · rc 125 · precheck rc 124 는 없음) · T100 (게시 앞 몫 24 s 계획 · 남은 몫 4–24 s → 게시 0) ·
     T101 (update-ref stderr utf-8 아님 → rc 그대로) · T79c (reset stderr utf-8 아님 → 단계 rc · 안내) · T103a (계획 env 의 GIT_DIR → 시작 거부) · T103b (재지정 아닌
     GIT_* 는 통과) · T104 · T105 · T106 (4).
   - 사례 ID 216 = 150 + 25 + 41. 시험 함수가 판정 전에 예외로 끝나면 그 함수의 ID 는 UNREACHED (FAIL 로 세지 않음 · 판정식에서 따로).
   - 2 차 (주 세션 검토 MS-1 · MS-2 · MS-3 · 시험 빈틈 — selftest_runner.py 를 실행기보다 먼저 고침 · RED = red_ms_prev 1-2):
     바뀐 기대 (판정 약화 0 · 읽기 꼴이 바뀐 것 · 기록 칸이 는 것):
     T94   — read_refs 단위: 좋은 읽기가 일곱 줄 (작업트리 넷 + sha 둘 + HEAD 의 가지) · 돌려줌에 worktree · 떨어진 HEAD (일곱째 줄 `HEAD`) 도 ok · 다른 toplevel
             (r_other) 도 읽기는 ok (비교는 commit_e2 몫). 못 읽는 꼴 13 (대문자 hex · 39 자 · 여덟째 줄 · 여섯 줄 (경로 셋) · 앞 판 세 줄 꼴 · 끝 줄바꿈 없음 ·
             rc 128 · 빈칸 ref · 마지막 줄 utf-8 아님 · 경로 줄 utf-8 아님 · refs 아님 · 끊김 · OSError) 은 worktree 까지 모두 None. argv: read_refs = `rev-parse
             <TARGET_ARGS> refs/heads/main HEAD --symbolic-full-name HEAD` · git_target = `rev-parse <TARGET_ARGS>` · rmod.TARGET_ARGS = 그 여섯 옵션.
     T76a · T77a · T77b — 게시 뒤 git 셋의 첫째 = 일곱 줄 읽기 argv (read_args) · 셋째 = `diff --cached --name-only --no-renames -z` (OBS_ARGS).
     T77d · T77e — 감시의 OSError 대상 argv = 일곱 줄 읽기 (T77d 는 게시 뒤 첫 git = 그 argv 도 봄).
     T81b  — 정상 run 의 pre_publish_check · publish_check dict 에 "worktree": {저장소 · 저장소/.git · 저장소/.git · 저장소/.git/index}.
     T84   — 가짜 git 의 관측 꼴을 두 꼴 모두 (`diff --cached --name-only -z` | `… --no-renames -z`) — 관측을 rc 1 로 (판정 그대로).
     새 사례 8 (T107–T114):
     T107  (MS-1) 맞춤 뒤 남이 `rm --cached E2/10_end.json` + 같은 바이트 사본 notes_copy_of_10_end.json 을 add → 첫 원인 '게시 뒤 기본 index 에 E2 차이' ·
           real_index_e2_after = [그 경로] · real_index_staged_after 에 남의 경로도 · 게시됨 · rc 1.
     T108  (MS-2 a) S10 의 ls-tree 뒤 (게시 직전 읽기 앞) core.worktree 를 다른 폴더로 → 게시 0 (update-ref 0 · 가지 · 기본 index 바이트 그대로) ·
           pre_publish_check.worktree.toplevel = 그 폴더 · 첫 원인 '게시 직전 확인' · '작업트리' · '게시 0' · rc 1 (판정 전에 core.worktree 되돌림).
     T109  (MS-2 b) update-ref (진짜) 바로 뒤 core.worktree 를 다른 폴더로 → 게시됨 (가지 = 새 커밋 · new_commit 참) · reset 0 · 기본 index 그대로 ·
           publish_check.worktree.toplevel = 그 폴더 · 첫 원인 '게시됐지만' · '작업트리' · 새 sha · rc 1.
     T110  (MS-2 c) update-ref (진짜) 바로 뒤 .git 을 다른 git 폴더 (그 순간의 사본 — 가지 = 새 커밋) 를 가리키는 gitfile 로 → 미상 (new_commit null ·
           publish_check.published null · 읽은 git 폴더 = 사본) · reset 0 · 원래 index · 사본 index 바이트 그대로 · 첫 원인 '미상' · '다른 git 저장소' · rc 1
           (판정 전에 .git 되돌림).
     T111  (MS-3) 정상 게시 · 맞춤 · 관측 뒤 11_after_commit.json 을 여는 순간 OSError(28) → rc 1 · stderr 한 줄 (11_after_commit.json · 새 sha · 가지 ·
           '게시됐다' · '맞춤 끝남' · OSError · Errno 28) · 11_after_commit · STOP.json 없음 · git 정상 (HEAD = 새 커밋 · 스테이지 0).
     T112  (MS-3) update-ref rc 0 인데 가지 = 기대 HEAD (T83 꼴 · 미상) → 첫 원인 STOP.json 을 여는 순간 OSError(28) → rc 1 · 그 줄이 미상 꼴 ('(미상 · 새 커밋
           <만든 커밋> · 가지 <가지> = <기대 HEAD>)' · '맞추지 않았다' · OSError) · STOP.json · 11_after_commit 없음 · reset 0 · 가지 · 기본 index 그대로.
     T113  (빈틈 · 대조) update-ref (진짜) 바로 뒤 새 커밋에 가지 sideY 를 만들고 HEAD 를 그리로 → 게시됨 · HEAD = 새 커밋 · HEAD 의 가지 = sideY → reset 0 ·
           첫 원인 '게시됐지만' · 'HEAD 의 가지' · 'reset 0' · rc 1.
     T114  (빈틈 · 대조) 맞춤 뒤 관측이 TimeoutExpired (감시가 reset 을 본 뒤의 diff --cached 를 돌리지 않고 · 부작용 0) → 정상 아님 · real_index_staged_after
           null · 마지막 단계 [diff --cached (관측), null] · 첫 원인 '관측하지 못함' · 'timeout' · rc 1.
     틀 (selftest_runner.py 안): spy_pre 에 args_exc ('oserror' | 'timeout' · 그 밖 ValueError) · _FakeGit.calls · read_args · OBS_ARGS · open_fail_pre (실행기
     프로세스의 os.open 을 그 이름일 때만 OSError(28)) · ms3_line · _gp. sandbox_lib.py · repro_*.py 는 바꾸지 않았다.
   - 사례 ID 224 = 150 + 25 + 49 (1 차 41 + 2 차 8).
   - 3 차 (주 세션 검토 MS-4 — selftest_runner.py · sandbox_lib.py 를 실행기보다 먼저 고침 · RED = red_ms4_prev 1-3):
     틀: sandbox_lib.sandbox() 가 계획에 approved_target = {이 샌드박스 저장소 경로 · 지금 가지 (symbolic-ref HEAD) 의 전체 이름} 을 넣는다 (plan_over 앞 —
     덮을 수 있게 · 옛 대상 (v2 · v3 · ms_prev · ms4_prev 거울) 의 실행기는 모르는 칸을 읽지 않는다).
     바뀐 기대: T27 — 운영 계획의 approved_target 두 값 (글자) 을 더 고정 (나머지 그대로).
     새 사례 4 (T115–T118):
     T115  (MS-4) precheck 앞에 같은 커밋의 새 가지 sideB 로 checkout → 하네스 precheck rc 2 · 문제 하나 = MS-4 {want: {저장소 · 처음 가지}, got: {저장소 ·
           refs/heads/sideB}} · info.approved_target = 계획 값 · identity 에 없음 · 두 가지 값 그대로 · R · E2 0 → 하네스 run 도 rc 2 (S0 · 같은 MS-4 문제) ·
           게시 0 (두 가지 값 · HEAD 의 가지 · 기본 index 그대로 · R · E2 0).
     T116  (MS-4) 계획의 approved_target.toplevel = 다른 경로 (샌드박스 뿌리/approved_clone) → precheck rc 2 · 문제 하나 = MS-4 (want 작업트리 = 그 경로 ·
           got = 저장소 · 가지 같음) · info.approved_target = 계획 값 · 가지 그대로 · R · E2 0.
     T117  (MS-4 · 하위 작업이 더함 · 4 t) 같은 커밋에서 HEAD 를 떨어뜨림 → precheck rc 2 · 문제 둘 = CF-B1 ('refs/heads/ 가지를 가리키지 않는다') + MS-4
           (got 가지 null · 작업트리 같음) · 가지 · HEAD 그대로 · R · E2 0.
     T118  (시험 빈틈 · 하위 작업이 더함 · 4 v) 저장소는 승인된 가지 · precheck 기록 stdout.log 의 identity.branch 만 refs/heads/sideB 로 (바깥 반환의 stdout
           크기 · sha 맞춤) → run rc 2 (S0) · 문제 하나 = identity 다름 (precheck = 바꾼 값 · now = 바꾸기 전 값) · MS-4 문제 0 · 게시 0 (가지 · HEAD · 기본
           index 그대로 · R · E2 0).
     시험 도구 (판정 그대로 · 4 w): 단위 사례가 시험 대상 함수 (rmod · hmod 를 이 프로세스에서 부름) 의 예외를 _try 로 잡아 이름 붙은 FAIL ('예외 (시험 대상 ·
     판정 전) <형>: <글>' 또는 칸별 errs) 로 적는다 — 앞 판 quick 의 UNREACHED 넷 (M15 → T96d · X80 → T94 · F45 → T94 · F58 → T96c) 이 이제 실행된 FAIL
     (dev26 · 5). T115 · T118 의 run stdout 은 앞 JSON 만 읽는다 (_lead_json — S0 거부의 JSON 뒤에 로그 한 줄이 붙는다).
   - 사례 ID 228 = 150 + 25 + 53 (1 차 41 + 2 차 8 + 3 차 4).
   - 감시 (spy_pre) 에 더한 것: jump_s (앞당김 몫 고정) · oserror_after (그 하위 명령을 본 뒤에만 OSError) · snap_at (그 명령 때 스냅숏). 틀 (sandbox_lib) 에 더한 것:
     대상 "v3" (git show b447eb7e · 고정 sha) · plan_over · harness(env=) · run_direct(deadline=, env=) · 승인 블록 변형 (겹친 키 · 모르는 칸 · request 남는 칸 ·
     공백 user_text · 수 user_text · 대문자 sha · 대문자 request sha · kind 목록).

8. 발견 → 고침 → 시험 → 변이
   | 발견 | 고친 자리 (run / HAR) | 시험 (RED = v3 b447eb7e) | 변이 |
   | CF-B1 (P1) 묶음 | run checks (head · git_target · bound_branch · identity) · s0 (Run.bound) · commit_e2 (S10 시작 HEAD · 게시 직전 read_refs · 묶은 가지 update-ref · 게시 뒤 read_refs · reset 조건 · 관측) | R4-B1a–e · T81a · T81b · T81d · T82 · T84–T86 · T89 · T90 · T92–T94 · T105 (+ T75b · T76a · T77a · T77b 기대) | F01–F16 · X39 · X42 · X61 · X63 · X64 (자리 옮김) |
   | CF-B2 (P1) 재지정 | run · HAR REDIRECT_VARS · HAR main 거부 · run main 시작 거부 · Run.git env · HAR Popen env · git_target | R4-B2a–e · T27d · T91a · T91b · T92 · T103a · T103b | F05 · F06 · F17–F22 · X37 (자리 옮김) |
   | CF-IF2 (P2) 시계 원점 δ | HAR deadline env · 바깥 반환 deadline · manual_check · run harness_deadline · deadline_guard · du 상한 · update-ref timeout 고정 · 계획 키 | R4-IF2a–d · T27c · T29b · T81a–c · T95b · T95c · T97a–d · T100 (+ T75b · T76a 기대) | F23–F37 · F65–F67 · F70 · F71 · X59 (자리 옮김) |
   | CF-IF3 (P2) 미상 | run read_refs · commit_e2 (바이트 · 미상 먼저 · 예외 잡음 · 세 갈래) · rc3_message · SHA40 | R4-IF3a–d · T77c–e · T79c · T83 · T87 · T88 · T94 · T101 · T104 · T106 · R-B5c (기대) | F38–F49 · M19 · X38 · X66 · X67 · X68 · X69 · X80 · X81 (자리 옮김) |
   | CF-IF4 (P2) du | run Run.du (필수 세 경로 · 소유 뒤) · s10 마지막 du | R4-IF4a · R4-IF4b · R4-IF2d · T95a · T95d | F50–F53 · X48 (자리 옮김) |
   | CF-N2 (P3) 승인 블록 | run find_approval · BLOCK_KEYS | R4-N2a–e · T96a–d · T27d | F54–F62 · M15 (자리 옮김) |
   | CF-IF1 · CF-N1 (문안) | 코드 없음 (요청서 v4 · 주 세션) | — (12 가 CF-N1 의 재료) | — |
   | §194 이름 · 계획 | run production_plan | T27 · T27c | N29 · N38 (자리 옮김) · F63 · F64 |
   | TRAILER (검토 발견 아님) | run TRAILER | T27 · T81e | F68 · F69 |
   2 차 (주 세션 검토 — 검토 발견 아님 · 요청 전 · Codex 지적 아님 · RED = 1 차 판 d738c91b · red_ms_prev):
   | 항목 | 고친 자리 (run) | 시험 | 변이 |
   | MS-1 관측의 이름 바꿈 숨김 (주 세션 검토) | commit_e2 관측 `--no-renames` | T107 (+ T76a · T77a · T77b · T84 기대) | G01 · X63 · F13 (2 차 자리 옮김) |
   | MS-2 작업트리 다시 대조 (주 세션 검토) | TARGET_ARGS · TARGET_KEYS · git_target · read_refs (일곱 줄) · wt_diff · s0 (Run.bound) · commit_e2 (게시 직전 differs · 게시 뒤 store_moved · wt_moved · 기록) | T108 · T109 · T110 · T94 (+ T76a · T77a · T77b · T77d · T77e · T81b 기대) | G02 · G03 · G04 · G08 · G09 · X39 · X66 · X67 · F10 · F11 · F45 · F48 (2 차 자리 옮김) |
   | MS-3 기록 쓰기 예외의 게시 상태 (주 세션 검토) | publish_text · rc3_message (바이트 같음) · s10_write_message · main | T111 · T112 | G05 |
   | 시험 빈틈: 게시 뒤 HEAD 의 가지 (주 세션 검토) | 코드 없음 | T113 | G06 |
   | 시험 빈틈: 관측 끊김 (주 세션 검토) | 코드 없음 | T114 | G07 |
   3 차 (주 세션 검토 — 검토 발견 아님 · 요청 전 · Codex 지적 아님 · RED = 2 차 판 c8ad40c9 · red_ms4_prev):
   | 항목 | 고친 자리 (run) | 시험 | 변이 |
   | MS-4 승인된 대상 (주 세션 검토) | production_plan approved_target (글자) · checks (읽은 작업트리 · 가지 ↔ 계획 · 못 읽음도 다름 · info.approved_target) | T115 · T116 · T117 (+ T27 기대) | G10–G16 |
   | 시험 빈틈: S0 identity 의 가지 몫을 홀로 (MS-4 가 R4-B1d 를 가림 · 하위 작업이 더함) | 코드 없음 | T118 | F02 (기대 R4-B1d → T118) |

9. 변이로 끄지 않은 자리 · 시험 없는 방어 (밝힘)
   - 같은 값 변이 (끄면 결과가 같아 어떤 시험도 가를 수 없는 자리 — 변이 목록에 넣지 않음):
     · s0 의 '묶을 가지 · HEAD 가 없다' · commit_e2 의 '묶은 가지 · HEAD 가 없다' — precheck · S0 의 checks 가 같은 조건 (bound_branch · head 40 자) 을 먼저 문제로 거부해
       닿지 않는다 (fail-closed 겹침). 2 차의 작업트리 몫 ('묶을 작업트리 · 가지 · HEAD 가 없다' · commit_e2 의 bwt 요구) 도 같다 — git_target 이 못 읽으면
       (worktree None) 그 문제 (wtp) 로 S0 가 먼저 거부한다.
     · 2 차 MS-2 의 store_moved 판정 줄을 '모든 칸 비교' 로 넓히는 변이 — toplevel · index 만 다른 길 (T109) 이 미상으로 바뀌어 T109 가 잡지만, 그것은 '끔'
       이 아니라 반대 방향 (더 닫힘) 이라 목록에 넣지 않았다.
     · HAR Popen 의 REDIRECT 거르기 — 하네스 main 이 재지정 env 가 있으면 먼저 거부하므로 Popen 에 닿는 env 에는 늘 재지정이 없다 (같은 결과).
     · git_target 의 realpath(저장소) = 저장소 문자열 줄 — got / want 대조가 toplevel = 저장소 문자열을 보고, git 의 --show-toplevel 은 실제 경로라 같은 경우를 잡는다.
     · commit-tree 의 부모 bhead ↔ head_before — 대조 (head_before = bhead) 를 지난 뒤에는 같은 값.
   - 시험 없는 방어 (코드 읽기로만):
     · (1 차의 read_refs UnicodeDecodeError 가지 — 2 차 T94 의 '마지막 줄 utf-8 아님' · '경로 줄 utf-8 아님' 이 본다 · G08 이 경로 줄 쪽을 끈다.)
     · (1 차의 '게시됨 + HEAD = 새 커밋인데 HEAD 의 가지만 다른 꼴' — 2 차 T113 · G06.)
     · 관측 diff 의 그 밖 예외 가지 (OSError 등) — T84 는 rc 1 · T114 (2 차) 는 끊김을 낸다 (같은 why 가지로 정상 아님 · 그 밖 예외 꼴만 시험 없음).
     · update-ref 의 rc ≠ 0 + stderr 가 bytes 가 아닌 꼴 (isinstance 의 else 가지 — 바이트 모드에서는 닿지 않음).
     · 하네스 manual_check 의 p.returncode None 가지 (정리 뒤에도 끝나지 않은 실행기 — T97c 는 rc 125 를 정리 표본 바꿈으로 낸다).
     · 11_after_commit.json 쓰기의 FileExistsError (소유한 R 안에 남이 파일을 미리 두는 경쟁) — 시험 없음. 같은 except (2 차 MS-3) 를 지나 traceback · 게시
       상태 줄 · rc 1 이 된다 (OSError(28) 쪽은 T111 · STOP.json 쓰기는 T112 · 12).
     · 2 차 MS-3 의 예외 글 줄바꿈 → 빈칸 (한 줄) — 시험의 예외 (OSError(28)) 는 줄바꿈이 없다 · 개발 점검 (13 · check_rc3_identity) 만 본다.
     · 2 차 MS-2 의 게시 직전 '읽지 못함' 가지 · 게시 뒤 index 경로만 다른 꼴 — 시험 없음 (T108 · T109 는 toplevel 을 바꾼다 · 같은 wt_diff · 같은 판정 줄).
   - 3 차 MS-4:
     · 계획에 approved_target 이 없거나 꼴이 틀린 길 (None · dict 아님 · 키가 다름) → '다름' 으로 문제 하나 — 시험 없음 (운영 계획은 T27 이 고정 · 샌드박스는
       늘 넣는다).
     · 작업트리를 못 읽은 길 (git_target 실패 · toplevel None) → git 대상 문제 (wtp) 와 MS-4 가 함께 — MS-4 쪽만 따로 보는 사례 없음 (T117 은 가지 쪽 ·
       G13 이 None 건너뛰기를 끈다).
     · S0 identity 대조의 가지 몫 (F02) 은 MS-4 와 겹친 방어가 됐다 — R4-B1d 는 두 겹이 다 거부 · 홀로 보는 사례는 T118 (기록을 바꾼 꼴 · 4 v).
   - (v3 9 의 목록은 그대로 유효 — 이 세대가 그 자리를 바꾸지 않음.)

10. 남는 위험 · 운영 메모 (밝힘 · 요청서 v4 에서 판단)
   - 묶음의 남은 틈 (Z2 의 운용 조건이 막는 것): 게시 직전 읽기와 update-ref 사이 · 게시 뒤 읽기와 reset 사이에 남이 checkout · commit 하면 읽기가 못 본다 (git 이 둘을
     원자적으로 하지 않는다). update-ref 는 묶은 가지 이름 + 기대 HEAD 로 CAS 라 가지 쪽은 막히고, HEAD 를 옮긴 경우는 게시됨이어도 다음 쓰기 (STOP.json 등) 의
     정체 대조 · 관측 (E2 차이 → 정상 아님) 이 일부를 잡는다. run 1 회 동안 그 작업트리에서 다른 checkout · commit · E2 편집 0 (주 세션 포함 · 커밋은 run 이 끝난 뒤 ·
     §194 Z2) 이 전제다.
   - 하네스 남은 몫과 실행기 예산: 게시는 (실행기 남은 몫 ≥ 10 s) 이고 (하네스 남은 몫 ≥ 60 s) 일 때만. 하네스 여유 = run 상한 − total_s = 60 s 와 need 60 이 같아,
     실행기가 total_s 근처까지 쓰면 시작 지연 δ 만큼 게시 앞 몫이 모자라 '게시 0' 으로 멈춘다 (늦게 게시해 하네스가 끊는 것보다 닫힌 쪽 · rc 1 · 기록 남음). δ 는
     샌드박스에서 하네스 → 실행기 시작이 1 s 미만 (sandbox timing — run ≈ 0.93 s 전체). 운영 δ 는 재지 않았다 (인터프리터 시작 · import · checks 의 git 몇 번).
   - 마지막 du 는 종료 시각 − 쓰기 몫 2 s 안에서만 — 쓰기 (11_after_commit.json · 로그) 가 2 s 를 넘기면 하네스가 끊을 수 있다 (rc 124 → manual_check). 정상 run 의
     11_after_commit.json 쓰기는 샌드박스에서 수 ms.
   - 하네스가 끊거나 (124) 정리를 확인하지 못하거나 (125) 자손이 남거나 (126) 실행기가 신호로 죽으면 게시 상태를 알 수 없다 — manual_check 대로 사람이 가지 · HEAD ·
     기본 index · E2 를 본다 (자동 정리 · 복구 없음). update-ref 가 끊기면 refs/heads/<가지>.lock 이 남을 수 있다 (v3 10 과 같음) · 게시 뒤 reset 이
     끊기면 .git/index.lock 이 남을 수 있다 (2 차 위임문 — 손 맞춤 `git reset -q HEAD -- <E2>` 앞에 그 잠금을 먼저 본다 · 자동으로 지우지 않는다).
   - 2 차 MS-2 의 남은 틈: 두 읽기는 작업트리 넷을 같은 호출로 보지만, 게시 뒤 읽기와 reset 사이 · reset 과 관측 사이에 남이 core.worktree · gitfile 을
     바꾸면 못 본다 (위 묶음의 틈과 같은 꼴 · run 1 회 동안 그 저장소 설정 · .git 을 바꾸지 않는 것이 전제 · §194 Z2).
   - 2 차 MS-3: 11_after_commit.json 이 없거나 불완전하면 게시 상태의 근거는 stderr 한 줄 (하네스의 run/stderr.log) 과 git 자체다 — 요청서의 '기록 읽는 법'
     에 그 줄을 먼저 보라고 적을 것 (문안은 주 세션 · 12).
   - 자식 env 에 종료 시각 env (REIL_C4ENV_HARNESS_DEADLINE_MONO · monotonic 수) 가 들어간다: 하네스 → 실행기 → 실행기의 자식 단계 (S1–S9 · 고정 도구 K · Pf · G ·
     env_profile) 로 이어진다 (실행기의 자식 env 정리는 그 이름을 빼지 않는다 — 비밀 형태 이름 · CA · PY 이름만 뺀다). 고정 도구 넷은 os.environ 을 읽지 않는다
     (grep — 이 작업에서 확인) · 단계 명령은 pip · python · 고정 도구라 이 이름을 쓰지 않는다. 값은 하네스 시계의 수 하나 (비밀 아님). 실행기의 자식 env 기록
     (이름만) 에 이 이름이 보인다.
   - 재지정이 아닌 GIT_* (GIT_CONFIG_COUNT · KEY_n · VALUE_n — 이 컨테이너는 credential.interactive · url.…insteadOf 둘) 는 그대로 넘어간다 (§194 Z3) — 그
     설정은 실행기의 git (읽기 · 격리 index · update-ref · reset) 에도 걸린다. 대상 · index 는 git_target 대조가 본다.
   - 훅: update-ref 는 reference-transaction 훅을 부른다 (v3 10) — 진짜 저장소 .git/hooks 는 *.sample 뿐 · core.hooksPath 없음 (v3 때 확인 · 이 작업은 다시 보지
     않음 — 14 에서 읽기만 다시 확인).
   - 게시됨인데 update-ref 가 성공을 알리지 않은 길은 맞춤 · 관측 뒤에도 rc 1 (v3 3 차 D-b 그대로 · X68).
   - 3 차 MS-4: 승인된 대상은 실행기의 글자다 — 저장소 경로가 바뀌거나 (다른 경로 · 다른 클론) 가지 이름이 바뀌면 (CLAUDE.md 하드룰 1: 세션 하네스가 다른
     이름을 지정하면 하네스가 우선) precheck 가 rc 2 로 거부한다 (fail-closed · 만들기 0). 그때는 실행기 글자를 고쳐 새 sha · 새 승인 블록이 필요하다 (자동으로
     따라가지 않는다). toplevel 은 git 의 --show-toplevel (실제 경로) 과 글자로 견준다 — 저장소 경로에 링크가 끼면 실제 경로를 적어야 한다.

11. 요청서 v3 와 다른 점 (요청서 v4 에 적을 것)
   a. request_rel = docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md (아직 없는 파일) · 보호 파일 + 재구축 요청서 v3 (c4581723…) · guarded + …_selftest_v4_20261221.
   b. 시작 거부 (CF-B2): 재지정 env 7 이름 중 하나라도 있으면 하네스 (stderr 한 줄 · 쓰기 0 · rc 2) · 실행기 (두 모드 stdout JSON 하나 · stage "start" ·
      redirect_vars_present · git 호출 0 · rc 2) 가 시작하지 않는다. 다른 GIT_* 는 통과.
   c. 하네스 → 실행기 env: 하네스 env − REDIRECT_VARS + REIL_C4ENV_HARNESS_DEADLINE_MONO (t_start + 상한). 실행기는 그 env 가 없거나 깨졌으면 precheck · run 모두
      거부 — 하네스 밖에서 실행기를 직접 부를 수 없다 (손으로 precheck 할 때도 하네스로).
   d. precheck stdout · S0 identity 새 칸: worktree {toplevel · git_dir · common_dir · index} · branch (refs/heads/…) · head (40 자) · info.deadline {env · left_s}.
      precheck 거부 새 문제: 'HEAD 가 40 자 sha 가 아님' · 'refs/heads/ 가지를 가리키지 않는다' (떨어진 HEAD) · 'git 대상이 이 저장소가 아니다' · '하네스 종료
      시각 env …' (여섯 꼴) · 승인 블록 (겹친 키 · 모르는 칸 · request 꼴 · 형 · 공백 user_text · hex).
   e. 바깥 반환 (outer_return.json) 새 칸: deadline {env · monotonic · meaning} · manual_check (run 이 비정상이면 안내 문자열 · 아니면 null) · env_names = 넘긴 env.
      하네스 stderr: 재지정 거부 줄 · 비정상 run 의 MANUAL_CHECK 줄.
   f. S10 (2 의 CF-B1 · IF2 · IF3): 묶은 가지 · HEAD 만 · 게시 직전 확인 · 하네스 몫 대조 (need 60) · update-ref timeout 10 s 고정 · 미상 먼저 · 게시 뒤 읽기 한 번
      (셋 판정) · 게시됨 + HEAD = 새 커밋 + HEAD 의 가지 = 묶은 가지일 때만 reset · 관측 (E2 차이 · 관측 실패 = 정상 아님 · 남의 스테이지 기록). 게시 뒤 git ≤ 3.
      11_after_commit.json 의 commit 새 칸: head_at_s10_start · publish_state (미상 · 게시 0 · 게시됨) · update_ref_timeout_s · pre_publish_check {rc · branch_value ·
      head_value · head_symbolic · read} · deadline_check {harness_left_s · need_s} · publish_check 에 head_value · head_symbolic (가지 읽기가 셋을 함께) ·
      real_index_e2_after (E2 차이일 때). new_commit: 시도 전 null → 커밋 시작에 거짓 → update-ref 앞 null (미상) → 게시됨 참 · 게시 0 거짓 · 미상 null.
      real_index_staged_after: 길 B 표지 문자열 없음 (늘 목록 · 관측 실패면 null).
      2 차 (주 세션 검토): 관측 = `diff --cached --name-only --no-renames -z` (MS-1) · pre_publish_check · publish_check 에 worktree {toplevel · git_dir ·
      common_dir · index} (MS-2) · 게시 직전 작업트리 ≠ 묶은 것 → 게시 0 · 게시 뒤 다른 git 저장소 → 미상 · toplevel · index 경로만 다름 → 게시됨이지만
      reset 0 (MS-2).
   g. rc 3 stderr (rc3_message) 네 꼴 (2 의 CF-IF3) — update-ref 를 시도한 뒤에는 '게시 전' 0. 2 차 MS-3: S10 이 IdentityLost 밖의 예외로 끝나면 (기록 쓰기
      실패) traceback + 한 줄 'S10 의 기록 쓰기가 예외로 끝났다 …' (같은 네 꼴의 게시 상태 · 예외) · rc 1 (12).
   h. du (CF-IF4): 필수 세 경로 · 소유 뒤에만 · 종료 시각 상한 · 마지막 du 미관측 = ok 아님.
   i. TRAILER 첫 줄 (2 · 2026-12-21 세션의 커밋 귀속 규칙 — 검토 발견 아님): `Co-Authored-By: Claude Code <noreply@anthropic.com>` · `Claude-Session:` 줄 그대로 ·
      sha256 ef505021…. 요청서 v3 에 TRAILER 원문 · sha 를 적은 자리가 있으면 v4 에서 바꾼다 (요청서 문안은 주 세션).
   j. 변이 증명 규모: 변이 232 · 사례 228 · 기대 388 (6-1) (v3: 146 · 150 · 249 · 1 차 판: 216 · 216 · 365 · 2 차 판: 225 · 224 · 377) — 조각 수와 시간 (6-2 ·
      3 조각 · --jobs 6 · 추정).
   k. 3 차 (주 세션 검토 MS-4): 계획 새 키 approved_target = {"toplevel": "/home/user/Yonghoon-DEM-DFT", "branch": "refs/heads/claude/14-gate-code-review-9qkx05"}
      (글자 고정 · 실행기 위치에서 끌어내지 않음 · T27). precheck · S0 새 문제 {"묶을 작업트리 · 가지가 승인된 대상이 아니다 (계획 approved_target · MS-4 —
      못 읽음도 다름)": {"want": <계획 값>, "got": {"toplevel": <읽은 값 · 못 읽음 null>, "branch": <읽은 전체 이름 · 못 읽음 null>}}} · precheck stdout 과
      S0 거부 JSON 의 info.approved_target (= 계획 값 · identity 에는 없음). 운영 뜻: 실행기는 이 작업트리 · 이 가지에서만 precheck · run 을 지난다 (다른
      클론 · 다른 가지 · 떨어진 HEAD → rc 2 · 만들기 0).

12. rc · STOP.json · stdout · R / R-tmp — 코드가 지키는 것 (CF-N1 문안의 재료 · 문안 자체는 주 세션 · 코드 읽기 + 시험 · '시험 없음' 은 9)
   실행기 (run = reil_c4_env_rebuild_run.py · R = SP₀/reil_env18 · R/tmp · E2 = 기록 폴더):
   | 길 | rc | stdout | stderr | R · R/tmp | E2 · STOP.json | 11_after_commit.json | 시험 |
   | argv 틀림 (두 모드) | 2 | 없음 | docstring | 만들지 않음 | 없음 | 없음 | (v3) |
   | 재지정 env (두 모드 · git 0) | 2 | JSON 하나 (stage start) | 없음 | 만들지 않음 | 없음 | 없음 | R4-B2c · T103a |
   | precheck 문제 · 대조 중 예외 | 2 | JSON 하나 (mode precheck) | 없음 | precheck 는 늘 만들지 않음 | 없음 | 없음 | R4-IF2b · R4-N2* · T80a · T89 · T90 · T115–T117 (3 차 MS-4) |
   | precheck 정상 | 0 | JSON 하나 (problems []) | 없음 | 만들지 않음 | 없음 | 없음 | T81a |
   | run S0 문제 (precheck 대조 · identity · 묶음 · 종료 시각 · 3 차 승인된 대상 등) | 2 | JSON 하나 (stage S0) + 로그 한 줄 '[utc +s] S0 사전 조건 실패 …' | 없음 | 만들지 않음 | 없음 | 없음 | R4-B1d · R4-B1e · T115 (MS-4) · T118 (identity) |
   | run S0 의 그 밖 예외 · R 생성 충돌 (R 이 이미 있음 = 남의 것) | 2 | 없음 | traceback + 한 줄 '기록 폴더 E2 를 이 호출이 소유하지 못했다 … (R 소유 False) · 원인' | 이 호출이 만든 것 없음 | 없음 | 없음 | R-B1* (v3) · T80b |
   | R 을 만든 뒤 R/tmp · E2 생성 실패 (E2 생성 충돌 등) | 2 | 'S0 ok' 전이라 로그 없음 | traceback + 같은 한 줄 (R 소유 True) | **R · R/tmp 남음** (빈 폴더 · 자동 삭제 없음 · R/tmp 실패면 R 만) | 남의 E2 는 건드리지 않음 · STOP.json 없음 | 없음 | R-B1a · b (v3) |
   | R 소유 뒤 (S0 정체 대조 · 쓰기 · 단계 · S10) 정체를 잃음 | 3 | 그때까지 로그 | 한 줄 rc3_message (게시 전 · 게시 0 · 미상 · 게시됨 넷) | **남음** | 남음 (그때까지 쓴 것 · STOP.json 은 앞서 썼으면 남음) · 그 뒤 쓰기 0 | 없음 | T78 · T77e · T87 · T104 · R4-IF3d |
   | E2 소유 뒤 멈춤 (첫 원인) → S10 | 1 | 로그 ('STOP …' · 'S10 done ok=False …') | 단계 · 예외면 traceback · 게시 뒤 reset 실패면 안내 줄 | 남음 (R/tmp/s10_index 포함) | **STOP.json 있음** (첫 원인 · 한 번) | 있음 | 다수 |
   | 첫 원인 없이 ok 아님 | 1 | 로그 | 없음 | 남음 | **STOP.json 없음** | 있음 (ok false · 사유 = 아래 칸) | T76b · R4-IF2d · R4-IF4a (마지막 du) |
   |   · 배정 넘김 (s10.within · total.within 거짓) · 마지막 du 미관측 · 한도 넘김 (disk.within null · 거짓) · 보호 경로 변경만 (protected_changed — 커밋은 '정지 기록' 제목으로 게시) | | | | | | | |
   | S10 앞 단계의 예외 + 그 첫 원인 STOP.json 쓰기도 예외 (3 차 · 주 세션 개발 점검 (a) — 시험 없음) | 1 (잡히지 않은 예외) | 로그 (그때까지) | traceback 만 (MS-3 줄 없음 — main 의 except 는 S10 만 감싼다) | 남음 | STOP.json 없음 | 없음 (S10 없음 · 커밋 0) | 주 세션 개발 점검 (a) · 시험 없음 |
   | S10 의 기록 쓰기가 예외 (11_after_commit.json · 첫 원인 STOP.json — OSError · FileExistsError 등 · 2 차 MS-3) | 1 (main 이 잡음) | 로그 (그때까지) | traceback + 한 줄 'S10 의 기록 쓰기가 예외로 끝났다 — 11_after_commit.json 이 없거나 불완전할 수 있다 (STOP.json 도 · 다시 쓰지 않는다 · rc 1) · <게시 상태 — rc 3 줄과 같은 네 꼴> : <예외 형> : <예외>' | 남음 | STOP.json 은 앞서 썼으면 있음 (첫 원인 쓰기가 실패면 없음) · 새 파일 0 | **없음 또는 불완전** | T111 (11_after · 게시됨 · 맞춤 끝남) · T112 (STOP.json · 미상) · FileExistsError 는 시험 없음 (9) |
   | 정상 | 0 | 로그 | 없음 | 남음 | STOP.json 없음 | 있음 (ok true) | T1* · T81b |
   (게시: rc 0 = 게시됨 · rc 1 = 게시 0 · 미상 · 게시됨 (첫 원인에 sha) 중 하나 — 11_after_commit.json 의 commit.publish_state · STOP.json 의 첫 원인이 정한다 ·
    2 차 MS-3: 그 기록 쓰기가 예외로 끝난 rc 1 은 stderr 의 'S10 의 기록 쓰기가 예외로 끝났다' 줄의 네 꼴 중 하나가 정한다 ·
    rc 2 = 커밋 시도 0 · rc 3 = stderr 의 넷 중 하나.)
   주 세션 개발 점검 (3 차 위임문에서 옮겨 적음 · 이 작업의 바이트에서 주 세션이 잼 · 기록 아님 · 이 작업이 다시 재지 않음):
   (a) S10 앞 단계의 예외인데 그 첫 원인 STOP.json 쓰기도 실패하면 → traceback 만 · rc 1 · S10 없음 · 커밋 0 · MS-3 줄 없음 (위 표의 줄).
   (b) 게시 뒤 멈춤 (첫 원인이 게시 뒤) → E2/STOP.json 은 게시한 커밋 밖에 남는다 (추적 안 된 파일 · untracked — 커밋은 그 앞에 만들어졌다).
   하네스 (HAR · outer = SP₀/c4env18r_outer · precheck 는 SP₀ 를 만든다):
   | 길 | rc | stdout | stderr | 쓰기 |
   | argv 틀림 | 2 | 없음 | docstring | 0 |
   | 재지정 env (v4) | 2 | 없음 | 한 줄 (이름만) | 0 (SP₀ · outer 없음) |
   | 경로 거부 (refusal · 조상 · 이미 있음 등 · v3) | 2 | 없음 | 사유 | 0 |
   | SP₀ · outer · run/ 만들기 OSError (v3) | 2 | 없음 | 사유 한 줄 | 그때까지 만든 폴더 |
   | 실행기 시작 실패 (Popen OSError) | 2 | 요약 한 줄 | 사유 | outer/<mode>/ · 로그 · outer_return.json |
   | 실행기 끝남 · 정리 끝 | 실행기 rc (0 · 1 · 2 · 3) | 요약 한 줄 | 없음 | outer/<mode>/ · stdout.log · stderr.log · outer_return.json (manual_check null) |
   | 상한에서 끊음 · 정리 미완 · 자손 남음 · (run) 신호로 죽음 | 124 · 125 · 126 · 실행기의 음수 rc | 요약 한 줄 | (run) MANUAL_CHECK 줄 | 같음 + (run) manual_check 문자열 |

13. 기록 밖 개발 실행 (원문은 _dev/ 에만 · 수만 · 모두 SP₀ 없음 · stderr 0 B · 시각은 그 명령 앞뒤의 `date -u` 출력이 있는 것만)
   - dev01 repro_v4 --target v3 전체 → 0 / 25 (58.1 s) · dev02 R4-B2c · R4-IF2b 를 고친 뒤 v3 → 0 / 2 (5.0 s — 첫 판은 SP₀ 를 먼저 만들지 않아 엉뚱한 이유 (rc 2) 로
     FAIL 이었다 · 하네스 precheck 를 먼저 부르게 고침).
   - dev03 repro_v4 --target new (그때 실행기 873b55ad… — 그 뒤 TRAILER 첫 줄 · 손 맞춤 안내 문구를 v3 로 되돌려 270e721d…) → 25 / 25 (49.2 s).
   - dev04 v3 의 selftest 150 사례 (기대 고치기 전 · 실행기 873b55ad…) → 137 / 150 (190.7 s · FAIL 13: T9b · T27 · R-B5c · T75b · T76a · T76b · T77a–e · T79a · T79b) →
     11 은 7 의 바뀐 기대 · T79a · T79b 는 실행기의 안내 문구를 v3 로 되돌려 PASS.
   - dev05 selftest 전체 (실행기 270e721d… = 1 차 판의 최종) → 213 / 213 (2026-12-21T20:19:36Z → 20:24:21Z · 280.5 s) — T104–T106 을 더하기 전.
   - dev06 새 사례 + T27 (39 ID) 을 v3 거울에서 → 4 / 39 (20:24:46Z → 20:25:15Z · 28.7 s · 1 의 끝).
   - dev07 T104 · T105 · T106 새 대상 → 3 / 3 (4.1 s) · dev11 같은 셋 v3 거울 → 1 / 3 (20:55:56Z → 20:56:00Z · 3.8 s · T104 PASS = 대조).
   - dev08 · dev09 · dev12 변이 --quick · dev10 전체 사례 표본 — 수 · 시각은 5.
   - dev13 aggregate_mutation_r4.py 개발 점검 (_dev/agg_selftest.py — 합성 요약 · meta 를 _dev/tmp/aggt/ 에 만들어 돌리고 확인 뒤 지움 · 변이 증명 수가 아님) →
     11 / 11 (좋은 묶음 rc 0 · 하나씩 망가뜨린 10 꼴 rc 1: meta rc 1 · meta stderr · meta 없음 · 기록 뒤 시험 도구 바뀜 · 대상 sha 다름 · 요약의 must 어긋남 ·
     기대 모자람 · quick · 놓침 · runner 줄 없음 · 2026-12-21T21:30:09Z → 21:30:10Z).
   - dev14 변이 원문 자리 점검 (_dev/check_mut.py · mutation_proof_runner 2d5ef21a…) → 216 변이 · 문제 0 · 사례 ID 216 (21:31:21Z → 21:31:25Z).
   - run_logged_main.py v4 판 점검 (_dev/tmp/wrapcheck/ 에 사본 · 한 줄 출력 스크립트 · 21:28:14Z → 21:28:15Z · rc 0): meta 의 cwd = 그 폴더 · 두 파일을 '미커밋
     (작업트리 ≠ HEAD blob)' 으로 잼 · .git/index sha 앞뒤 같음 (ac8cd69a…) · status 줄 2 — 출력은 확인 뒤 지움 (기록 아님).
   - 그 밖: 조각 셈 (_dev/chunks.py · 6-2) · git 동작 탐침 (_probe/ · 임시 저장소 — 읽기 세 줄 꼴 · 떨어진 HEAD · core.worktree · GIT_INDEX_FILE 이
     --git-path index 를 바꿈).
   2 차 (실행기 2 차 고침 · 주 세션 검토 MS-1–3 · 같은 규칙):
   - git 탐침 (_dev/tmp/p7 · git 2.43 · 임시 저장소): `rev-parse <TARGET_ARGS> <가지> HEAD --symbolic-full-name HEAD` = 정확히 일곱 줄 (경로 넷 · sha 둘 · HEAD 의
     가지) · 떨어진 HEAD → 일곱째 줄 'HEAD' · core.worktree → 첫 줄만 바뀜 · gitfile → 둘째–넷째 줄 바뀜 · 없는 가지 → rc 128. 이름 바꿈 숨김 재현: E2 파일 하나를
     index 에서 빼고 같은 바이트의 남의 파일을 스테이지 → `diff --cached --name-only -z` 는 남의 이름만 · `--no-renames` 를 더하면 둘 다.
   - dev15 2 차 RED 9 ID 를 _dev/tmp/pm_ms_prev 거울 (git show d738c91b) 에서 → 2 / 9 · FAIL 7 (1-2 의 기록과 같은 이름 · 2026-12-21T22:07:48Z → 22:07:58Z).
   - _dev/check_rc3_identity.py (1 차 판 270e721d 거울과 2 차 판을 불러 함수만 부름 · 쓰기 0): rc3_message 54 조합 (Run.published 여섯 꼴 × index_aligned 참 · 거짓 ·
     None × 예외 셋 — 여러 줄 예외 포함) 이 바이트로 같음 (다름 0) · 같은 조합에서 MS-3 줄 (s10_write_message) 이 한 줄 · publish_text 를 품음 · rc 0.
   - dev16 2 차 GREEN 부분 (T94 · T107–T114 + 기대를 바꾼 T76a/b · T77a–e · T81a–e · T82 · T84–T86 · T105 · T78 · T87 · T104 · T106 · T83 — 31 ID) → 31 / 31
     (22:14:34Z → 22:15:11Z).
   - dev17 selftest 전체 (실행기 e35725d9…) → 224 / 224 (22:15:18Z → 22:20:06Z · 283.5 s) · dev18 repro_v4 --target new → 25 / 25 (22:20:56Z → 22:21:43Z · 47.0 s).
   - dev19 변이 --quick 전체 225 — 수 · 시각은 5. dev20 합계 개발 점검 (_dev/agg_selftest.py 를 3 조각 × 75 · 사례 224 · 새 고정값으로 고침 · 앞 판 사본
     _dev/agg_selftest.before_ms2.py) → 11 / 11 (22:26:53Z → 22:26:54Z · _dev/tmp/aggt 는 확인 뒤 지움). dev22 변이 원문 자리 점검 (얼린 바이트) → 225 변이 ·
     문제 0 · 사례 ID 224 (22:39:42Z → 22:39:46Z).
   - make_diffs.py 2 차 판 점검 (_dev/tmp/mdcheck 에 사본 · 확인 뒤 지움): 실행기 '미커밋' · 하네스 '커밋됨' · diff 수는 뒤의 기록과 같음. dev21 = 그 기록
     실행 (make_diffs.py 는 meta 를 스스로 씀 · 22:37:40Z) 의 stdout · stderr 사본.
   - dev23 (--salt 없이 6 개 동시 · 표지가 겹친 잘못된 꼴 · 22:40:00Z → 22:45:34Z) · dev24 (--salt 901–906 · 6 × 224 / 224 · 22:47:30Z → 22:53:13Z) — 수 · 까닭은
     6-2. 두 번 다 앞뒤 SP₀ 없음 · stderr 0 B · 끝난 뒤 남은 표지 프로세스 0 (ps) · 임시 폴더 (_dev/tmp/par1–6 · ps1–6) 는 빈 것을 확인하고 지움.
   - 주 세션 개발 점검 (기록 밖 · 주 세션이 잼 · 위임문에서 옮겨 적음 · 이 작업이 잰 값 아님): selftest 하나 = CPU 148 s · 벽시계 296 s · 6 개 동시
     (2026-12-21T21:44:53Z → 21:50:48Z) = 6 × 216 / 216 PASS · stderr 0 B · 각 336–344 s (1 차 판 · 216 사례). 주 세션의 탐침 파일
     (/tmp/claude-0/s/949229781174/scratchpad/probe_v4_main/) 은 근거가 아니고 이 작업은 건드리지 않았다.
   대체된 기록 (_dev/superseded_270e721d/ — 1 차 판 실행기 270e721d… 의 기록 · 2 차 판으로 다시 기록해 맨 위에서 내림 · `mv -n` · 바이트 그대로 · 근거 폴더로
   옮길 것 아님 · 그 기록들의 대상 · 수는 그때 맞았다 — 대체된 까닭은 실행기 바이트가 바뀐 것뿐):
   - green_repro_new.{meta.txt e1c339b9… · stdout.log bdac52b1… · stderr.log 0 B} — 25 / 25 (2026-12-21T21:19:07Z → 21:19:56Z · HEAD d0551ab8).
   - selftest_runner.{meta.txt 4a84d32c… · stdout.log 57faa07d… · stderr.log 0 B} — 216 / 216 (21:20:02Z → 21:24:52Z · HEAD d0551ab8).
   - rebuild_run_vs_v3.{diff 5b768a08… 66,719 B · meta.txt 1641ef40…} · rebuild_harness_vs_v3.{diff ec135cb2… 8,890 B · meta.txt 77499f53…} (21:24:58Z) — 하네스 diff 는
     2 차 기록과 같은 바이트 · 그 meta 의 '미커밋' 은 보존 커밋 뒤에는 틀린 글자 (그래서 make_diffs.py 가 그때 잰다 · 4 q).

   3 차 (실행기 3 차 고침 · 주 세션 검토 MS-4 · 같은 규칙):
   - 시작 확인 (2026-12-21T23:13:05Z · 읽기만): HEAD = origin = c8ad40c9 · tree clean · .git/index 1d046248… · 실행기 e35725d9… · 하네스 c9e7219e…. 시험 도구 앞 판 사본
     _dev/*.before_ms4.* (23:18:13Z).
   - dev25 (23:23:56Z · c8ad40c9 바이트 · 20 ID — 새 사례 + 감싼 단위 사례) → 17 / 20 · FAIL T27 · T115 (precheck rc 0 · sideB 에 게시) · T116 (rc 0) · 감싼 단위
     사례 모두 PASS · UNREACHED 0.
   - dev26 · 26b · 26c (_dev/unit_unreached_check.py — 앞 판 quick 의 UNREACHED 넷 (M15 · X80 · F45 · F58) 의 변이 거울 (그때 작업트리 = 2 차 판) 에서 기대 사례) →
     모두 이름 붙은 FAIL (T96d 'request 문자열: TypeError …' · T94 (X80) 'OSError: [Errno 5] unit' · T94 (F45) UnicodeDecodeError · T96c (F58) TypeError) · 나쁨 0.
   - 실행기를 고치기 전 3 차 RED 기록 (23:25:26Z · 23:25:30Z → 23:25:34Z · 1-3) → 그 뒤 실행기 고침.
   - dev27 (새 판 · 20 ID) → T115 FAIL — 시험 틀의 잘못 (run stdout = S0 JSON + 로그 한 줄 → jload 가 None) → _lead_json · dev27b (23:27:04Z) → 20 / 20.
   - dev28 selftest 전체 (226 ID · T117 앞 · 23:27:13Z → 23:31:55Z · 278.7 s) → 226 / 226.
   - dev29 · dev39 변이 원문 자리 점검 (_dev/check_mut.py) → 230 · 232 변이 · 문제 0 · 사례 ID 227 · 228 (23:28:26Z · 23:44:28Z).
   - dev30 (23:28:42Z · c8ad40c9 바이트 · T1a · T27 · T115–T117) → 1 / 5 · dev31 (23:28:50Z · 새 판 · T115–T117) → 3 / 3.
   - dev32 · dev38 변이 --quick 전체 — 수 · 시각은 5. dev33 · dev41 합계 개발 점검 (_dev/agg_selftest.py — 230 → 232 변이 · 227 → 228 사례 · 새 고정값 · 앞 판 사본
     _dev/agg_selftest.before_ms4.py) → 11 / 11 (23:33:07Z · 23:44:58Z · _dev/tmp/aggt 는 확인 뒤 지움).
   - dev34 (23:42:13Z · 새 판 · T118 · R4-B1d · T115) → 3 / 3 · dev35 (c8ad40c9 바이트 · T118 · R4-B1d) → 2 / 2 · dev36 (F02 거울 · T118) → 판정 FAIL (rc_r 0 · R · E2 생김
     · 문제 []) · dev40 (G15 · G16 거울) → 기대 사례 모두 판정 FAIL (23:44:38Z 앞).
   - dev37 selftest 전체 (228 · 23:42:50Z → 23:47:32Z · 276.8 s) → 228 / 228.
   - 얼림 (2026-12-21T23:55:45Z · _dev/freeze_ms4.sha) → 맨 위 기록 (23:56:01Z 옮김 → 23:56:08Z – 2026-12-22T00:03:25Z · 1 · 1-2 · 1-3 · 3).
   - dev42 red_ms_prev 의 사례 줄을 2 차 기록과 견줌 (다른 곳 = 임시 경로 · 샌드박스 커밋 sha 뿐). dev43 = make_diffs.py 기록 실행 (2026-12-22T00:03:25Z) 의 stdout ·
     stderr 사본.
   대체된 기록 (_dev/superseded_e35725d9/ — 2 차 판 실행기 e35725d9… 때의 맨 위 기록 · 3 차 판으로 다시 기록해 맨 위에서 내림 (2026-12-21T23:56:01Z · `mv -n` ·
   sha256sum -c 로 바이트 그대로 확인 · _dev/premove_ms4.sha) · 근거 폴더로 옮길 것 아님 · 대체된 까닭 = 실행기 · sandbox_lib.py · selftest_runner.py 등 시험 도구
   바이트가 바뀐 것 (meta 의 LOCAL 줄 · 대상 sha) — 그 기록들의 대상 · 수는 그때 맞았다):
   - red_repro_v3.{meta.txt fc5ab603… · stdout.log 8d7b039b… · stderr.log 0 B} + red_repro_v3_repro_v4_findings.py 2c037caf… · red_repro_v3_sandbox_lib.py b2cae7ee… —
     0 / 25 (1 차 기록 · 2026-12-21T19:38:33Z · run_logged.py · HEAD d0551ab8).
   - red_ms_prev_mirror.{meta.txt 1055e181… · stdout.log 555c4897…} · red_ms_prev.{meta.txt 5ceeedea… · stdout.log 15abdce1…} — 2 / 9 (22:08:25Z · HEAD d738c91b).
   - green_repro_new.{meta.txt 593b9a6b… · stdout.log b0537e11…} — 25 / 25 (22:31:40Z) · selftest_runner.{meta.txt 35d35914… · stdout.log c3fb3085…} — 224 / 224
     (22:32:35Z) · rebuild_run_vs_v3.{diff b3324dd0… · meta.txt 777cf22e…} · rebuild_harness_vs_v3.{diff ec135cb2… · meta.txt 899aee0e…} (22:37:40Z) · 각 stderr.log 0 B.
   - pm_ms_prev/ (2 차 red_ms_prev 의 거울 · 다시 만들 수 있는 사본 · 읽기용 링크 둘).
   실행기를 고치기 전의 3 차 RED (_dev/red_ms4_before_runner_edit/ · 차례의 근거 · 바이트 그대로 · 4 aa · 1-3): red_ms4_prev_mirror.{meta.txt 15d7dc2a… · stdout.log
   01ce099e…} · red_ms4_prev.{meta.txt 8622353c… · stdout.log ab39206d…} · 각 stderr.log 0 B · pm_ms4_prev/ (그 거울).
   주 세션 몫 (이 작업은 만들지도 고치지도 옮기지도 않음 · 근거 아님 · 위임문): _dev/superseded_e35725d9_main/ (주 세션이 2 차 판 e35725d9… 에서 만든 main_red_repro_v3 ·
   main_red_ms_prev_mirror · main_red_ms_prev · main_green_repro_new · main_selftest_runner 의 meta · stdout · stderr) · _dev/aborted_r4_1_main/ (주 세션이 멈춘 2 차 판
   변이 증명 조각 1 — mutation_proof_r4_1.stdout.log 871 B · stderr.log 0 B · meta 없음) · 맨 위 _main_pm/ · …/scratchpad/probe_v4_main/.

14. 끝 상태 (3 차 · 2026-12-22T00:06:25Z → 00:06:26Z 의 읽기 · `date -u` 앞뒤 · 읽기만 · git 은 --no-optional-locks)
   - HEAD c8ad40c9fd7b8c72a91a1e4f9122cdcf99784508 = origin/claude/14-gate-code-review-9qkx05 · HEAD → refs/heads/claude/14-gate-code-review-9qkx05 (보존 커밋 ·
     주 세션 · 3 차 시작 때와 같음).
   - status (--porcelain=v1 --untracked-files=all): ' M bms-balancing/scripts/reil_c4_env_rebuild_run.py' 하나뿐 (--ignored 를 더해도 1 줄) · stash 0 ·
     .git/index sha256 1d0462488302b472d8c5b521a8e0efb5e0dd763872c77b7976553e876a6095ea (3 차 시작 · 모든 3 차 기록 meta 의 시작 · 끝과 같음).
   - 실행기 e6a43431… (152,222 B · 1,934 줄 · git blob 572fcb40… ≠ HEAD 의 53ee9283… = 2 차 판 e35725d9…) · `diff --numstat c8ad40c9` = 실행기 +15 −1 하나 ·
     하네스 c9e7219e… (27,297 B · 435 줄 · blob d7bf0cc3… = HEAD 의 blob) = 3 의 GREEN · selftest meta 의 sha.
   - 고정 도구 그대로: K reil_c4_env_reseal_check.py b7458055… · Pf reil_c6_profile.py 408afc4b… · G reil_c4a_env_gate.py ad0e38d5… ·
     degradation-degeneracy/tools/env_profile.py 83b0d836… (그 밖 입력: reseal_run 5641fb00… · reseal_harness 40936220…) — 모든 3 차 기록 meta 의 code 줄 여덟과 같음.
   - SP₀ 없음 (ls: No such file or directory). 요청서 v4 (bms-balancing/docs/REIL_C4_ENV_REBUILD_REQUEST_v4_20261221.md) · 근거 폴더
     (bms-balancing/evidence/reil_c4_env_rebuild_selftest_v4_20261221) 는 아직 없다 (주 세션 몫).
   - .git/hooks = *.sample 14 뿐 (그 밖 0) · core.hooksPath 없음 (git config rc 1).
   - 이 작업이 돌린 시험 프로세스 0 (ps).
   (2 차 끝 상태 — 2026-12-21T22:54:39Z · HEAD d738c91b · status 1 줄 · .git/index aeee920b… · 실행기 e35725d9… — 는 보존 커밋 c8ad40c9 로 바뀌었다. 1 차 끝 상태
   — 21:33:17Z · HEAD d0551ab8 · .git/index ac8cd69a… · 실행기 270e721d… — 는 보존 커밋 d738c91b 로.)

15. 파일 (3 차 · sha256 앞 8 자 · 바이트 — 기록은 2026-12-22T00:04:03Z (_dev/records_ms4.sha) · 도구는 2026-12-21T23:55:45Z (_dev/freeze_ms4.sha) 의 sha256sum ·
    stat 출력 · `date -u` 앞뒤 같은 초)
   근거 폴더로 옮길 것 (v3 근거 폴더와 같은 꼴 — 맨 위 파일만 · 맨 위 기록은 모두 최종 바이트의 기록 또는 그 앞 판을 대상으로 한 RED · 모두 3 차에
   run_logged_main.py 로 · HEAD c8ad40c9 — make_diffs.py 만 스스로 meta 를 씀):
   - README.txt (이 파일 · sha 는 하위 작업 보고에)
   - 기록 — 1 RED (대상 = v3 b447eb7e 바이트):
     red_repro_v3.meta.txt f2238b7e… 3,673 · red_repro_v3.stdout.log 623a55ae… 10,266 · red_repro_v3.stderr.log (0 B) ·
     red_repro_v3_repro_v4_findings.py 2c037caf… 37,578 · red_repro_v3_sandbox_lib.py a05edb10… 40,387 (RED 때의 판 = 지금 판)
   - 기록 — 1-2 RED (대상 = 1 차 판 d738c91b 의 blob):
     red_ms_prev_mirror.meta.txt aaa76503… 3,679 · red_ms_prev_mirror.stdout.log 555c4897… 524 · red_ms_prev_mirror.stderr.log (0 B) ·
     red_ms_prev.meta.txt 20f94bef… 3,697 · red_ms_prev.stdout.log 5d4fb5c5… 9,832 · red_ms_prev.stderr.log (0 B)
   - 기록 — 1-3 RED (대상 = 2 차 판 c8ad40c9 의 blob):
     red_ms4_prev_mirror.meta.txt 023ef2bf… 3,682 · red_ms4_prev_mirror.stdout.log 01ce099e… 527 · red_ms4_prev_mirror.stderr.log (0 B) ·
     red_ms4_prev.meta.txt 07fd6c65… 3,683 · red_ms4_prev.stdout.log 2953a65c… 6,300 · red_ms4_prev.stderr.log (0 B)
   - 기록 — 최종 (3 · 대상 = 실행기 e6a43431… · 하네스 c9e7219e…):
     green_repro_new.meta.txt 0ea6d4c3… 3,676 · green_repro_new.stdout.log 98c4464e… 5,816 · green_repro_new.stderr.log (0 B) ·
     selftest_runner.meta.txt 83cee802… 3,662 · selftest_runner.stdout.log 6d26244f… 49,225 · selftest_runner.stderr.log (0 B) ·
     rebuild_run_vs_v3.diff d6494e20… 78,702 · rebuild_run_vs_v3.meta.txt 40c933d1… 1,285 · rebuild_harness_vs_v3.diff ec135cb2… 8,890 ·
     rebuild_harness_vs_v3.meta.txt 5dfffaca… 1,288
   - 시험 도구 (맨 위 기록 meta 의 LOCAL 줄 열과 같은 바이트 — 2026-12-22T00:04Z 에 대조 · 다른 줄 0):
     sandbox_lib.py a05edb10… 40,387 · repro_v4_findings.py 2c037caf… 37,578 · repro_ce_findings.py a264e1e6… 45,535 · repro_v3_findings.py a19d2935… 15,151 ·
     selftest_runner.py 50605a08… 203,110 · mutation_proof_runner.py 625e1c43… 80,139 · make_prefix_mirror.py 30883a59… 5,222 · make_diffs.py b42de787… 4,858 ·
     run_logged.py 62f28922… 4,031 · run_logged_main.py 6c3c88a8… 7,522
     (run_logged.py 는 이제 어느 맨 위 기록도 부르지 않는다 — 1 차의 red_repro_v3 기록만 그것으로 만들었고 그 기록은 대체됨 · LOCAL 줄에는 남는다.)
   - 주 세션 합계용: aggregate_mutation_r4.py cdcfb043… 8,577 — 6-2 의 합계 (3 차 판 · 고정값 e6a43431… · 사례 228 · 기본 조각 3) · 13 의 dev41.
   옮기지 않을 것 (개발용 · v3 근거 폴더에도 없던 꼴):
   - WORKING_STATE.md (하위 작업 진행 메모 · 이 표 뒤에도 적음 — sha 는 보고에) · _tmp/ (run_logged_main 의 임시 부모 · 비어 있음).
   - _dev/ (개발 실행 원문 dev01–dev43 · 패치 스크립트 · check_mut.py · chunks.py · chunks_ms4.txt · chunk_cmds_ms4.txt · agg_selftest.py · check_rc3_identity.py ·
     unit_unreached_check.py · dbg_t115.py · 앞 판 사본 *.before_ms2.* · *.before_ms4.* · freeze_ms4.sha · premove_ms4.sha · records_ms4.sha · f_mutants.txt · v3mirror/ ·
     superseded_270e721d/ · superseded_e35725d9/ · red_ms4_before_runner_edit/ (13) · tmp/p7 (git 탐침) · tmp/pm_ms_prev (dev15 거울) — 그리고 주 세션 몫
     superseded_e35725d9_main/ · aborted_r4_1_main/) — v3mirror/ · tmp/pm_ms_prev · superseded_e35725d9/pm_ms_prev · red_ms4_before_runner_edit/pm_ms4_prev 에는
     진짜 저장소의 기록 폴더를 가리키는 읽기용 링크가 있다 (저장소 안으로 옮기면 링크가 따라 들어감).
   - _pm/ (red_ms_prev · red_ms4_prev 의 거울 ms_prev · ms4_prev · 다시 만들 수 있는 사본 · 같은 읽기용 링크 둘 — bms-balancing/evidence/reil_c4_env_20261013/09_records ·
     10_test_tool_records).
   - _probe/ — git 동작 탐침의 임시 저장소 (_probe/r/.git) 를 품는다 → 저장소 안으로 옮기면 안에 다른 저장소가 생긴다.
   - aggregate_mutation_r3.py (af262c5d… = v3 판 사본) — 이 세대에서 쓰지 않음.
   - _main_pm/ (주 세션 몫 · 이 작업은 건드리지 않음).

   주 세션 파일 (16 · 근거 폴더로 옮김 · sha256 · 바이트):
     0dc8ad25463ff4b3aed1d754993eccba38d71162bcbbb00dcffa17da54f56d86     3653 B  main_green_repro_new.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_green_repro_new.stderr.log
     067e8873f7e078a1a32f555dd77a99b32c53e4890c61173fe000f233f6e95df3     5816 B  main_green_repro_new.stdout.log
     d69fa28192978db22343b4c3abecc2a3b30d0676cc3529d365e5303c8247596f     1905 B  main_mutation_aggregate.txt
     1d972f1fdada6ed72f2f42be157798bd5482d405ff1e44c39f826cb183d045e6     3599 B  main_probe_git_env.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_probe_git_env.stderr.log
     c395bececc8e2592e7dd068e983e84c4aaaa230f7dde28f16af856bf20ab5722     2433 B  main_probe_git_env.stdout.log
     6be9d211f5b94e0e692dd3234a1e83d43f2d4c857c33713f4b0465ca0ffc4088     3665 B  main_red_ms4_prev.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_ms4_prev.stderr.log
     3d256a24e5ea570cbe56c1c60e2e9b512c761edd82f2eb0ff5530ba07e803805     6300 B  main_red_ms4_prev.stdout.log
     689298ecb5337eb8dbe8768c463051a33f8f7c15d7b69035922332bc74dd4594     3664 B  main_red_ms4_prev_mirror.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_ms4_prev_mirror.stderr.log
     54392cf802a9cbeb8307d9d5ecb8574f13f9735a062238a88b6344778fd5dae3      532 B  main_red_ms4_prev_mirror.stdout.log
     5b86d76ef498d06ed37c996c871ef2144500150802ee2331467cd6cee4ddfade     3679 B  main_red_ms_prev.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_ms_prev.stderr.log
     b31784e95bdab6ffb55a6aa8a607bd877382d76333d6d09a33d9d378eb42a7ad     9847 B  main_red_ms_prev.stdout.log
     47edcce3ab79511e3104defc5d2533b62eb065ea868b2b8f0b9d3d0686e572ef     3661 B  main_red_ms_prev_mirror.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_ms_prev_mirror.stderr.log
     2dcd25f1c801b41eaf5f6a99284ddc4e51728ecb69f932d1c5e43c1510ab3b95      529 B  main_red_ms_prev_mirror.stdout.log
     bd4af9082693b2cfd8c28c8dfe1265db684ec3dd0b62879c61acec37e12f61ad     3650 B  main_red_repro_v3.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_red_repro_v3.stderr.log
     aa37f33fe4969959c0fb378963b12d90defa7fb0ad8f49b921ccd9a6d182316c    10267 B  main_red_repro_v3.stdout.log
     40546fdbcca5d5f794da72678f85891973d1b531460e3088594dabcbf3d74cce     3639 B  main_selftest_runner.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  main_selftest_runner.stderr.log
     fecb39d793e4a07909a3cfbde4da22368630a2f350c90fddf4a33dc914c3e248    49225 B  main_selftest_runner.stdout.log
     9feb4cff22de7da1abacedf1f98b1d6348b75e35bd56a2537f89cbef20644d1e     4020 B  mutation_proof_r4_1.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r4_1.stderr.log
     887e1202d8917a771c6a9cd1ace0cbd0d5c10085882c3db40377fa9bd6fb147b    31313 B  mutation_proof_r4_1.stdout.log
     52aee941f93b351b92f249379bb9f6b06d67f3ceadfbab363b999788039ddd8a    61364 B  mutation_proof_r4_1_summary.json
     d3c2627ce948253c767001f857e3692f41f76a147fd3946ab938fccf75ff451d     4019 B  mutation_proof_r4_2.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r4_2.stderr.log
     aed531c5f2d3b68e466df0e10a46ef4e9cf1cf37ee7c17d8aa9aed694eaf705d    35282 B  mutation_proof_r4_2.stdout.log
     490c3e23239facda83a3595ede260dbd84cd74e8b4f61e63b93d8101d13250e7    61679 B  mutation_proof_r4_2_summary.json
     0090ce67a3a25bc909bce689c59e2ccc4a82be1aef3d6568bf73b1b8edb9b2cd     4011 B  mutation_proof_r4_3.meta.txt
     e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855        0 B  mutation_proof_r4_3.stderr.log
     fb52b8a25a0ead99826e4da5973f1899708ea3c31dd649d5e44e0de59091491d    32725 B  mutation_proof_r4_3.stdout.log
     6c57a25c688383e49d079069cb118a3739732dc015b74ceb9e9f362f2ab18cbe    58402 B  mutation_proof_r4_3_summary.json
     1136d2eabf567a7c5b0e7aceff230020b812ed51e61de2f2b74b2a1020bce175     6852 B  probe_git_env.py

16. 주 세션 기록 (2026-12-22 · 주 세션 · 원장 §195 · 규율 1 — 하위 작업 (1–15) 과 따로 같은 시험을 다시 돌려 같은 결과를 얻었는지 본다 · 변이 증명의 기록 실행은 주 세션만)
   - 대상 코드: 확정 실행기 e6a43431… · 하네스 c9e7219e… — 보존 커밋 bd7bb83971e4f75627bafb0161229fd8c8864469 에 커밋된 바이트 (기록마다 meta 의 repo_head 주석이 두 파일 모두
     '커밋됨 (작업트리 = HEAD blob)' 을 잰 값으로 적는다). 시험 도구는 하위 작업 3 차 최종 그대로 (15 의 sha · meta 의 LOCAL 줄).
   - 보존 커밋 셋 (모두 주 세션 · 실행 승인 아님 · 저장소에서 바꾼 것은 실행기 · 하네스뿐): d738c91b (1 차 판) · c8ad40c9 (2 차 판) · bd7bb839 (3 차 판).
   - 기록 틀: run_logged_main.py (15 의 sha). 고치기 전 판 거울은 make_prefix_mirror.py 로 _main_pm/{ms_prev, ms4_prev} 에 만들었다 (git show 로 다시 만드는 사본 — 근거에 넣지 않음).
   - 기록 (모두 이 폴더에서 · -I -B · 저장소는 읽기만 · stderr 0 B · repo_start = repo_end = HEAD bd7bb839 · .git/index sha256 9158929df8ee5fc19a69a985036045bd87aefb2f5522b14f5cd3223e5cf9dd78 · status 줄 0 · SP₀ 없음):
     | 기록 | 부름 | 결과 | 시각 (UTC) | rc | stdout |
     | main_red_repro_v3 | repro_v4_findings.py --target v3 | 0 / 25 PASS (25 모두 이름 붙은 FAIL) | 2026-12-22T00:11:02Z → 00:11:59 | 1 | 10,267 B · aa37f33f… |
     | main_red_ms_prev_mirror | make_prefix_mirror.py … ms_prev | 거울 = d738c91b 바이트 (고정 sha 같음) | 2026-12-22T00:11:59Z → 00:11:59 | 0 | 529 B · 2dcd25f1… |
     | main_red_ms_prev | selftest_runner.py --code-root _main_pm/ms_prev --only T94,T107–T114 | 2 / 9 (FAIL 7 · 대조 T113 · T114 PASS · UNREACHED 0) | 2026-12-22T00:12:00Z → 00:12:09 | 1 | 9,847 B · b31784e9… |
     | main_red_ms4_prev_mirror | make_prefix_mirror.py … ms4_prev | 거울 = c8ad40c9 바이트 (고정 sha 같음) | 2026-12-22T00:12:09Z → 00:12:09 | 0 | 532 B · 54392cf8… |
     | main_red_ms4_prev | selftest_runner.py --code-root _main_pm/ms4_prev --only T1a,T27,T115–T118 | 2 / 6 (FAIL 4 · 대조 T1a · T118 PASS · UNREACHED 0) | 2026-12-22T00:12:09Z → 00:12:13 | 1 | 6,300 B · 3d256a24… |
     | main_green_repro_new | repro_v4_findings.py --target new | 25 / 25 PASS | 2026-12-22T00:12:13Z → 00:12:57 | 0 | 5,816 B · 067e8873… |
     | main_selftest_runner | selftest_runner.py --repo … (혼자) | 228 / 228 PASS (FAIL 0 · UNREACHED 0 · 예외 0 · 265.9 s) | 2026-12-22T00:13:02Z → 00:17:32 | 0 | 49,225 B · fecb39d7… |
     | main_probe_git_env | probe_git_env.py (임시 저장소만) | 거부 목록 밖 9 이름 — 읽기 · 관측을 바꾼 것 0 · 조상 판정만 바꾼 것 GIT_GRAFT_FILE · GIT_SHALLOW_FILE | 2026-12-22T00:18:38Z → 00:18:39 | 0 | 2,433 B · c395bece… |
     | mutation_proof_r4_1 | mutation_proof_runner.py --jobs 6 --only <6-2 조각 1> | 6-2 표 | 2026-12-22T00:17:38Z → 01:22:24 | 0 | 31,313 B · 887e1202… |
     | mutation_proof_r4_2 | mutation_proof_runner.py --jobs 6 --only <6-2 조각 2> | 6-2 표 | 2026-12-22T01:22:37Z → 02:30:06 | 0 | 35,282 B · aed531c5… |
     | mutation_proof_r4_3 | mutation_proof_runner.py --jobs 6 --only <6-2 조각 3> | 6-2 표 | 2026-12-22T03:07:46Z → 04:28:33 | 0 | 32,725 B · fb52b8a2… |
   - 합계 (aggregate_mutation_r4.py . 3 > main_mutation_aggregate.txt · rc 0 · 1,905 B · sha256 d69fa28192978db22343b4c3abecc2a3b30d0676cc3529d365e5303c8247596f):
     변이 232 · 잡힘 232 · 기대 사례 388 = 실행된 FAIL 388 + UNREACHED 0 (+ 그 밖 0) · 덤 변이 51 (사례 1155) · 대조군 3 / 3 (228 / 228 · 266.1 · 259.8 · 270.3 s).
   - 하위 작업의 같은 기록과 견줌: red_repro_v3 · red_ms_prev · red_ms4_prev · green_repro_new · selftest_runner 의 사례마다 판정이 주 세션 기록과 모두 같다 (시간 · 임시 경로만 다름).
   - 기록 열하나의 meta 를 서로 견줌: 입력 sha (대상 두 파일 · 고정 도구 · 재봉인 실행기 · 하네스 · 시험 도구 열) 가 모두 같고 지금 이 폴더의 바이트와 같다.
   - 버린 시도 (근거에 넣지 않음 · 13): 2 차 판 (c8ad40c9) 에서 같은 주 세션 기록 다섯을 먼저 만들고 (23:00Z – 23:07Z) 변이 조각 1 을 시작했다가 약 3 분 뒤 멈췄다 — 요청서를 쓰다가 MS-4 를 찾았다.
     3 차 판 (확정) 의 변이 조각 3 은 첫 시도 (2026-12-22T02:30Z 시작) 가 36 / 76 까지 모두 잡힌 상태에서 컨테이너가 다시 시작되며 끊겼다 (03:06Z 쯤 · 요약 JSON · meta 없음) — 같은 명령으로 처음부터 다시 돌린 것이
     위 표의 기록이다. 다시 올라온 컨테이너는 커널 판이 달랐고 (6.18.44-fc-v3140 → v4990), 실행기의 고정값 (보호 tree · 보호 파일 · interpreter · deb 판 · dpkg -V · 소스 · ensurepip wheel) · git · python 판은 같았다 (읽기만 대조).
   - 개발 점검 (기록 밖 · 12 의 (a) · (b)): S10 앞 단계의 예외 + STOP.json 쓰기 실패 → rc 1 · traceback 만 · 커밋 0 / 게시 뒤 멈춤 → E2/STOP.json 이 커밋 밖 (미추적) 에 남음 — 샌드박스에서 직접 봄.
     (주 세션이 하나 더 봄): 이름 붙은 멈춤 (자식 rc 1) + STOP.json 쓰기 실패 → rc 1 · S10 은 감 (게시됨) · 커밋에 STOP.json 없음 · 첫 원인은 11_after_commit.json 의 stopped 칸 · stderr 는 traceback
     (요청서 v4 §B rc 표 둘째 줄) / 인자가 틀린 실행기 · 하네스 → rc 2 · stdout 0 B · stderr 에 쓰는 법.
   - 정정 (10 의 '하네스 남은 몫과 실행기 예산'): 게시 앞에는 실행기의 '남은 배정 10 s' 확인도 있다 — 시작 지연 δ ≤ 10 s 면 하네스 몫이 모자랄 일이 없다
     (가장 늦은 게시 시각에 하네스 남은 몫 = 1,860 − (1,790 + δ) = 70 − δ ≥ 60). 모자라 '게시 0' 이 되는 것은 δ > 10 s 이고 실행기가 전체 배정을 거의 다 썼을 때다 (요청서 v4 §C ②).
   - 이 폴더를 저장소 근거 폴더로 옮길 때 파일마다 sha256 을 대조했다 (새 폴더 · x 모드 · 링크 거부 — 결과는 원장 §195).
